#!/usr/bin/env python3
"""Check every case under tests/spec/rust against rustc.

Error lines must equal the ERROR markers exactly. In projects without errors, `//^ type:` markers are
compared with the local types in rustc's MIR, and `//^ def:` markers with HIR resolution (locals) or with
a `#[deprecated]` probe added at the definition (items). Everything is built in a temporary directory.
Usage: verify.py [project ...]
"""
import glob, json, os, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))


# Before what the compiler has no answer to, as against what it answers otherwise.
UNASKED = 'not asked: '


def run(cmd, cwd, env=None):
    # A stable compiler takes `#![feature(..)]` only when told to.
    if any('#![feature(' in open(f).read() for f in glob.glob(os.path.join(cwd, '**', '*.rs'), recursive=True)): env = dict(env or {}, RUSTC_BOOTSTRAP='1')
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=300,
                          env=dict(os.environ, **(env or {})))


def sources(d):
    for base, _, files in os.walk(d):
        for f in sorted(files):
            if f.endswith('.rs'):
                yield os.path.relpath(os.path.join(base, f), d)


def config(d):
    toml = open(os.path.join(d, 'Cargo.toml')).read()
    workspace = '[workspace]' in toml
    m = re.search(r'edition = "(\d+)"', toml)
    return workspace, m.group(1) if m else '2021'


def externs(d):
    """Builds the crates that Cargo.toml names by path, and gives the options that make them known."""
    out = []
    for name, path in re.findall(r'^(\w+) = \{ path = "([^"]+)"', open(os.path.join(d, 'Cargo.toml')).read(), re.M):
        lib = 'lib%s.rlib' % name
        if not os.path.exists(os.path.join(d, lib)):
            p = run(['rustc', '--edition', config(os.path.join(d, path))[1], '--crate-type', 'lib', '--crate-name', name,
                     '-o', lib, os.path.join(path, 'src/lib.rs')], d)
            if p.returncode:
                raise SystemExit('%s: %s' % (path, p.stderr[-1000:]))
        out += ['--extern', '%s=%s' % (name, lib)]
    return out


def rustc(d, edition, extra):
    tests = any('#[cfg(test)]' in open(os.path.join(d, f)).read() for f in sources(d))
    return run(['rustc', '--edition', edition, '--crate-type', 'lib', '--crate-name', 'case'] + ['--test'] * tests + externs(d) + extra +
               ['src/lib.rs'], d)


def diagnostics(d):
    workspace, edition = config(d)
    more = any(os.path.exists(os.path.join(d, x)) for x in ('src/main.rs', 'tests'))
    if workspace or more:
        p = run(['cargo', 'check', '--offline', '--quiet', '--keep-going', '--message-format=json'] + ['--all-targets'] * more, d,
                {'CARGO_TARGET_DIR': os.path.join(d, '.target')})
        out = []
        for line in p.stdout.splitlines():
            m = json.loads(line)
            if m.get('reason') == 'compiler-message':
                base = os.path.dirname(m['manifest_path'])
                out.append((m['message'], base))
        return out, p.returncode, p.stderr
    p = rustc(d, edition, ['--emit=metadata', '--error-format=json', '-o', 'case.rmeta'])
    return [(json.loads(l), d) for l in p.stderr.splitlines() if l.startswith('{')], p.returncode, p.stderr


def error_lines(d):
    diags, code, stderr = diagnostics(d)
    found, problems = {}, []
    files = set(sources(d))
    for m, base in diags:
        if m['level'] not in ('error', 'error: internal compiler error'):
            continue
        c = (m.get('code') or {}).get('code')
        if c and not c.startswith('E'):
            continue  # deny-by-default lint
        for s in m['spans']:
            if not s['is_primary']:
                continue
            while s['expansion'] and (s['file_name'].startswith('<') or s['file_name'].startswith('/')):
                s = s['expansion']['span']
            path = os.path.normpath(s['file_name'])
            if path not in files:
                path = os.path.relpath(os.path.join(base, s['file_name']), d)
            found.setdefault((path, s['line_start']), []).append('%s %s' % (c or '', m['message']))
        if not m['spans'] and not m['message'].startswith(('aborting', 'could not compile')):
            problems.append('error without a span: ' + m['message'])
    if code != 0 and not found:
        problems.append('compiler failed: ' + stderr[-2000:])
    return found, problems


def markers(d):
    errors, types, defs = set(), [], []
    for f in sources(d):
        lines = open(os.path.join(d, f)).read().split('\n')
        code = 0
        for i, line in enumerate(lines, 1):
            m = re.match(r'\s*//\s*\^ (type|def): (.*)$', line)
            if m:
                col = line.index('^')
                name = re.match(r"'?\w+!?", lines[code - 1][col:]).group(0).rstrip('!')
                (types if m.group(1) == 'type' else defs).append((f, code, col + 1, name, m.group(2).strip()))
                continue
            code = i
            if re.search(r'// ERROR\b', line):
                errors.add((f, i))
    return errors, types, defs


def plain(ty):
    """A type without paths and lifetimes, as the markers spell it."""
    ty = re.sub(r"\b(?:\w+::)+(?=\w)", '', ty)
    ty = re.sub(r"'\w+,\s*|'\w+\s+|<'\w+>", '', ty)
    # `{f::<u8>}` is the function `f`, and a closure has no name but its place.
    ty = re.sub(r"\{(\w+)::<.*?>\}", r'{\1}', ty)
    ty = re.sub(r"\{closure@[^}]*\}|closure fn\([^()]*\)(?: -> [\w&]+)?", 'closure', ty)
    return ty.replace(' + \'static', '')


def block_end(lines, i):
    """The last line of the braced block that opens at or after line i."""
    depth, opened = 0, False
    for j in range(i, len(lines)):
        code = re.sub(r'"(\\.|[^"\\])*"|//.*', '', lines[j])
        depth += code.count('{') - code.count('}')
        opened = opened or '{' in code
        if opened and depth <= 0:
            return j
        if not opened and code.rstrip().endswith(';'):
            return j
    return len(lines) - 1


def strip_errors(d, errors):
    """Blank the function (else the statement) around each expected error, keeping line numbers."""
    for f in sorted({f for f, _ in errors}):
        path = os.path.join(d, f)
        lines = open(path).read().split('\n')
        for i in sorted(n - 1 for g, n in errors if g == f):
            start, end = i, block_end(lines, i) if lines[i].split('//')[0].rstrip().endswith('{') else i
            for j in range(i, -1, -1):
                if re.match(r'\s*(#\[[^\]]*\] )?(pub(\([^)]*\))? )?(const |async |unsafe )*fn ', lines[j]):
                    last = block_end(lines, j)
                    if last >= i:
                        start, end = j, last
                        break
            lines[start:end + 1] = [''] * (end + 1 - start)
        open(path, 'w').write('\n'.join(lines))


def check_types(d, edition, types):
    p = run(['rustc', '--edition', edition, '--crate-type', 'lib', '--crate-name', 'case'] + externs(d) + [
             '-Zunpretty=mir', '-Zmir-include-spans=on', '-Zmir-opt-level=0', 'src/lib.rs'], d,
            {'RUSTC_BOOTSTRAP': '1'})
    if p.returncode:
        return ['MIR dump failed: ' + p.stderr[-1000:]]
    got = {}
    lines = {(f, i): l for f in sources(d) for i, l in enumerate(open(os.path.join(d, f)).read().split('\n'), 1)}
    for body in re.split(r'^(?=\S.*\{$)', p.stdout, flags=re.M):
        decl = {}
        head = body.split('\n', 1)[0]
        params = re.search(r'\((.*)\) ->', head)
        if params:
            for m in re.finditer(r'(_\d+): (.*?)(?=, _\d+: |$)', params.group(1)):
                decl[m.group(1)] = m.group(2)
        for m in re.finditer(r'^\s*let (?:mut )?(_\d+): (.*?);\s*(?://.*)?$', body, re.M):
            decl[m.group(1)] = m.group(2)
        for m in re.finditer(r'^\s*debug (\w+) => (.*?);\s*// in scope \d+ at (.*?):(\d+):(\d+):', body, re.M):
            name, place, f, line, col = m.groups()
            local = re.fullmatch(r'_\d+', place)
            upvar = re.search(r'\(.*?: (.*)\)\)?$', place)
            ty = decl.get(place) if local else upvar and upvar.group(1)
            # A `mut x` or `ref x` binding's span starts at the keyword.
            text = lines.get((f, int(line)), '')[int(col) - 1:]
            col = int(col) + len(re.match(r'(?:ref )?(?:mut )?', text).group(0))
            if ty:
                got.setdefault((f, int(line), int(col), name), []).append(ty)
    bad = []
    local = hir_locals(d, edition)
    for f, line, col, name, want in types:
        seen = got.get((f, line, col, name))
        if not seen and (f, line, col) in local:  # a use: take the type of the binding it names
            bf, bline = local[(f, line, col)]
            seen = [t for (g, l, _, n), ts in got.items() if (g, l, n) == (bf, bline, name) for t in ts]
        if not seen:
            # The compiler lists types of bindings only, not of a type's name, a variant or a field.
            bad.append(UNASKED + '%s:%d: no compiler type for `%s`' % (f, line, name))
        elif want.startswith('impl ') and not any(t.startswith('impl ') for t in seen):
            bad.append(UNASKED + '%s:%d: MIR shows what is behind the `impl` of `%s`: %s' % (f, line, name, seen))
        elif plain(want) not in [plain(t) for t in seen]:
            bad.append('%s:%d: `%s` is %s, marker says %s' % (f, line, name, seen, want))
    return bad


def hir_locals(d, edition):
    """(use file, line, col) -> (binding file, line)."""
    p = run(['rustc', '--edition', edition, '--crate-type', 'lib', '--crate-name', 'case'] + externs(d) + [
             '-Zunpretty=hir-tree', 'src/lib.rs'], d, {'RUSTC_BOOTSTRAP': '1'})
    text = p.stdout
    binds, uses = {}, {}
    for m in re.finditer(r'kind: Binding\(\s*BindingMode\([^)]*\),\s*HirId\(([^\n]*?)\)\.(\d+)\),', text):
        s = re.compile(r'span: ([^\s:]+):(\d+):(\d+):').search(text, m.end())
        binds[(m.group(1), m.group(2))] = (s.group(1), int(s.group(2)))
    for m in re.finditer(r'span: ([^\s:]+):(\d+):(\d+): \d+:\d+ \(#\d+\),\s*res: Local\(\s*'
                         r'HirId\(([^\n]*?)\)\.(\d+)\),', text):
        uses[(m.group(1), int(m.group(2)), int(m.group(3)))] = (m.group(4), m.group(5))
    return {k: binds.get(v) for k, v in uses.items()}


def check_defs(d, edition, defs):
    bad = []
    # In a workspace only the probe answers.
    local = {} if config(d)[0] else hir_locals(d, edition)
    for f, line, col, name, want in defs:
        wf, _, wl = want.rpartition(':')
        # As score.py reads it: from the case's directory, else from the file's own.
        wf = f if not wf else os.path.normpath(wf) if os.path.isfile(os.path.join(d, wf)) else os.path.normpath(os.path.join(os.path.dirname(f), wf))
        wl = int(wl)
        if not os.path.isfile(os.path.join(d, wf)):
            bad.append('%s:%d: marker for `%s` names %s, which is not there' % (f, line, name, wf))
            continue
        if (f, line, col) in local:
            at = local[(f, line, col)]
            # `let mut $x` in a macro: the name itself was written in the call.
            text = lambda g, n: open(os.path.join(d, g)).read().split('\n')[n - 1]
            if at and re.search(r'\$\w', text(*at)) and re.search(r'\w+!.*\b%s\b' % name, text(wf, wl)):
                continue
            if at != (wf, wl):
                bad.append('%s:%d: `%s` is bound at %s, marker says %s' % (f, line, name, local[(f, line, col)], want))
            continue
        # A use of the item warns when it is deprecated; in what a macro writes, only that it is gone, or has
        # another name, shows.
        for probe, code in (('#[deprecated(note = "probe")] ', 'deprecated'), ('#[cfg(any())] ', 'E'), (None, 'E')):
            with tempfile.TemporaryDirectory() as t:
                c = os.path.join(t, 'c')
                shutil.copytree(d, c)
                path = os.path.join(c, wf)
                lines = open(path).read().split('\n')
                lines[wl - 1] = probe + lines[wl - 1].lstrip() if probe else re.sub(r'\b%s\b' % re.escape(name), name + '_probe', lines[wl - 1], count=1)
                open(path, 'w').write('\n'.join(lines))
                diags, _, _ = diagnostics(c)
                # What the probe puts before the use on the same line moves it.
                moved = len(lines[wl - 1]) - len(open(os.path.join(d, wf)).read().split('\n')[wl - 1]) if (wf, wl) == (f, line) else 0
                hit = any(s['is_primary'] and s['line_start'] == line and os.path.normpath(s['file_name']) == f
                          and s['column_start'] <= col + moved < max(s['column_end'], s['column_start'] + 1)
                          for m, _ in diags if ((m.get('code') or {}).get('code') or '').startswith(code) for s in m['spans'])
            if hit:
                break
        if not hit:
            bad.append('%s:%d: cannot confirm `%s` leads to %s' % (f, line, name, want))
    return bad


def verify(name):
    with tempfile.TemporaryDirectory() as t:
        d = os.path.join(t, name)
        shutil.copytree(os.path.join(HERE, name), d)
        errors, types, defs = markers(d)
        target = re.search(r'^// target: (\w+)', ''.join(open(os.path.join(d, f)).read() for f in sources(d)), re.M)
        if target and not sys.platform.startswith(target.group(1)):
            return [UNASKED + 'it is for %s, whose library is not here' % target.group(1)], (len(errors), len(types), len(defs))
        found, bad = error_lines(d)
        for f, line in sorted(set(found) - errors):
            bad.append('%s:%d: compiler error without marker: %s' % (f, line, found[(f, line)]))
        for f, line in sorted(errors - set(found)):
            bad.append('%s:%d: marker without compiler error' % (f, line))
        if types or defs:
            workspace, edition = config(d)
            if found:
                # Markers are checked on what is left once the code with expected errors is blanked.
                strip_errors(d, errors)
                left, _ = error_lines(d)
                if left:  # What used the blanked code.
                    strip_errors(d, set(left))
                    left, _ = error_lines(d)
            if found and left:
                bad.append('type/def markers: errors remain after blanking: %s' % sorted(left))
            elif workspace:
                if types:
                    bad.append(UNASKED + 'type markers in a workspace cannot be verified')
                bad += check_defs(d, edition, defs)
            else:
                bad += check_types(d, edition, types) if types else []
                bad += check_defs(d, edition, defs) if defs else []
        return bad, (len(errors), len(types), len(defs))


def main():
    names = sys.argv[1:] or sorted(n for n in os.listdir(HERE) if os.path.isfile(os.path.join(HERE, n, 'Cargo.toml')))
    failed, unasked, total = 0, 0, [0, 0, 0]
    for n in names:
        bad, counts = verify(n)
        total = [a + b for a, b in zip(total, counts)]
        if bad:
            wrong = any(not b.startswith(UNASKED) for b in bad)
            failed, unasked = failed + wrong, unasked + (not wrong)
            print('FAIL' if wrong else 'part', n)
            for b in bad:
                print('    ' + b)
    print('%d projects, %d failed, %d confirmed in part; %d error lines, %d type markers, %d def markers' % (len(names), failed, unasked, *total))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
