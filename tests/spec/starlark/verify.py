#!/usr/bin/env python3
"""Checks every case under tests/spec/starlark against a real Bazel (written for 9.1.0).

usage: verify.py [case ...]
environment:
  BAZEL             bazel binary (default: bazel)
  BCR               local copy of the Bazel Central Registry, needed for Bazel's own modules
  REPOSITORY_CACHE  repository cache holding the archives of those modules (offline use)
  VERIFY_TMP        scratch directory (default: a fresh temporary one, removed afterwards)

Markers, in comments:
  # ERROR reason                      an error must be located on this line
  # ERROR reason (unlocated: "text")  Bazel gives no location; an error must contain text
  #^ type: T                          type() of the name above the caret, on the line above
  #^ def: [file:]line                 where the name (or label) above the caret leads
A case may hold expected_graph.json (from `bazel mod graph --output=json`).
"""
import functools, http.server, json, os, re, shutil, subprocess, sys, tempfile, threading

HERE = os.path.dirname(os.path.abspath(__file__))
BAZEL = os.environ.get('BAZEL', 'bazel')
BCR = os.environ.get('BCR')
REPO_CACHE = os.environ.get('REPOSITORY_CACHE')
CERTS = '/etc/ssl/certs/java/cacerts'

BOILERPLATE = re.compile(
    r'^ERROR: (Build did NOT complete|command succeeded, but (not all targets|there were (errors|loading phase errors))|'
    r'.*target depends on an already-reported cycle|Errors encountered while applying Starlark transition|Analysis of target .* failed|Analysis of aspect .* failed|Build failed|'
    r'Couldn\'t complete|Evaluation of query|Analysis failed|cycles detected during target parsing)')

# summaries Bazel prints next to an error it has already located
SUMMARY = re.compile(r'^ERROR: (package contains errors|error loading package \'[^\']*\': malformed load statements|'
                     r'error loading package \'[^\']*\': (compilation|initialization) of module|error loading package \'[^\']*\': module \'[^\']*\' has invalid load statements|error evaluating REPO.bazel file|Skipping |Error computing the main repository mapping: error executing MODULE|Error computing the main repository mapping: syntax error in MODULE|error evaluating module extension |'
                     r'error loading package \'[^\']*\': file \S+ contains \.bzl load visibility violations|/\S+/BUILD(\.bazel)?: no such target |no such package )')


def is_source(name):
    b = os.path.basename(name)
    return b in ('BUILD', 'BUILD.bazel', 'MODULE.bazel', 'REPO.bazel') or name.endswith(('.bzl', '.scl', '.MODULE.bazel'))


def sources(root):
    for d, dirs, files in os.walk(root):
        for f in files:
            if is_source(f):
                yield os.path.relpath(os.path.join(d, f), root)


def read_markers(case):
    errors, unlocated, types, defs = set(), [], [], []
    for rel in sources(case):
        lines = open(os.path.join(case, rel), encoding='utf-8').read().split('\n')
        for i, line in enumerate(lines):
            m = re.match(r'#( *)\^ (type|def): (.+)$', line.lstrip())
            if m:
                col = line.index('^')
                code = lines[i - 1]
                if m.group(2) == 'type':
                    name = re.match(r'\w+', code[col:]).group(0)
                    types.append((rel, i, name, m.group(3).strip()))
                else:
                    defs.append((rel, i, col, m.group(3).strip()))
                continue
            m = re.search(r'#\s*ERROR\b(.*)$', line)
            if m:
                u = re.search(r'\(unlocated: "(.*)"\)', m.group(1))
                if u:
                    unlocated.append((rel, i + 1, u.group(1)))
                else:
                    errors.add((rel, i + 1))
    return errors, unlocated, types, defs


def instrument(ws, types):
    for n, (rel, lineno, name, _) in enumerate(types):
        p = os.path.join(ws, rel)
        lines = open(p, encoding='utf-8').read().split('\n')
        code = lines[lineno - 1]
        probe = 'print("@T%d@", type(%s))' % (n, name)
        ind = code[:len(code) - len(code.lstrip())]
        body = code.strip()
        if re.match(r'[\w\s,()\[\]]*?(?<!\w)%s(?!\w)[\w\s,()\[\]]*=[^=]' % name, body):
            hash_at = body.find('  #')
            if hash_at >= 0:
                body = body[:hash_at]
            lines[lineno - 1] = ind + body + '; ' + probe
        else:
            lines[lineno - 1] = ind + probe + '; ' + body
        open(p, 'w', encoding='utf-8').write('\n'.join(lines))


class Files(http.server.SimpleHTTPRequestHandler):
    """/bcr/... is the Central Registry copy, /case/... the registry of the case being checked."""

    def __init__(self, *args, roots, **kwargs):
        self.roots = roots
        super().__init__(*args, **kwargs)

    def translate_path(self, path):
        parts = [p for p in path.split('?')[0].split('/') if p not in ('', '.', '..')]
        if parts and parts[0].startswith('case-'):
            parts[0] = 'case'
        if not parts or parts[0] not in self.roots:
            return '/nonexistent'
        return os.path.join(self.roots[parts[0]], *parts[1:])

    def log_message(self, *args):
        pass


class Runner:
    def __init__(self, tmp):
        self.tmp = os.path.realpath(tmp)
        self.ws = os.path.join(self.tmp, 'ws')
        self.run_id = os.urandom(6).hex()
        # Registries are served over HTTP: Bazel 9.1 crashes (URI.getHost() is null) when a read
        # from a file:// registry is slow enough to report progress, as on a busy machine.
        self.url = None
        if BCR:
            roots = {'bcr': BCR, 'case': os.path.join(self.ws, 'registry')}
            server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Files, roots=roots))
            threading.Thread(target=server.serve_forever, daemon=True).start()
            self.url = 'http://127.0.0.1:%d' % server.server_address[1]

    def bazel(self, args, registry_flags=True):
        cmd = [BAZEL, '--nohome_rc', '--nosystem_rc', '--output_user_root=' + os.path.join(self.tmp, 'out'),
               '--max_idle_secs=60', '--host_jvm_args=-Xmx2g']
        if os.path.exists(CERTS):
            cmd.append('--host_jvm_args=-Djavax.net.ssl.trustStore=' + CERTS)
        cmd += args
        if registry_flags and args[0] != 'shutdown':
            cmd.append('--lockfile_mode=off')
            if self.url:
                if os.path.isdir(os.path.join(self.ws, 'registry')):
                    # a URL of its own per run: the server remembers registry files by URL
                    cmd.append('--registry=%s/case-%s' % (self.url, self.case_id))
                cmd.append('--registry=' + self.url + '/bcr')
            if REPO_CACHE:
                cmd.append('--repository_cache=' + REPO_CACHE)
        # offline: no proxy, and no JVM options of the surrounding machine
        env = {k: v for k, v in os.environ.items()
               if not k.lower().endswith('_proxy') and k not in ('JAVA_TOOL_OPTIONS', '_JAVA_OPTIONS')}
        return subprocess.run(cmd, env=env, cwd=self.ws if os.path.isdir(self.ws) else self.tmp,
                              capture_output=True, text=True, timeout=600)

    def setup(self, case, nonce):
        # the directory itself stays: a Bazel server exits when its workspace directory is removed
        os.makedirs(self.ws, exist_ok=True)
        for entry in os.scandir(self.ws):
            if entry.is_dir(follow_symlinks=False):
                shutil.rmtree(entry.path, ignore_errors=True)
            else:
                os.remove(entry.path)
        shutil.copytree(case, self.ws, symlinks=True, dirs_exist_ok=True)
        self.case_id = '%s-%s' % (nonce, self.run_id)
        # the flags of this script name the registries instead; local_path sources need an
        # absolute base path when the registry is not a file:// one
        conf = os.path.join(self.ws, 'registry', 'bazel_registry.json')
        if self.url and os.path.exists(conf):
            rc = os.path.join(self.ws, '.bazelrc')
            if os.path.exists(rc):
                os.remove(rc)
            data = json.load(open(conf))
            data['module_base_path'] = os.path.normpath(
                os.path.join(self.ws, 'registry', data.get('module_base_path', '.')))
            json.dump(data, open(conf, 'w'))
        # a different trailing comment per case, so no cached evaluation is reused between cases
        for rel in sources(self.ws):
            with open(os.path.join(self.ws, rel), 'a', encoding='utf-8') as f:
                f.write('\n# %s %s\n' % (nonce, self.run_id))

    def locate(self, path, line):
        p = os.path.realpath(path)
        if p.startswith(self.ws + os.sep):
            return os.path.relpath(p, self.ws), int(line)
        return None

    def blocks(self, stderr):
        out, cur = [], None
        for line in stderr.split('\n'):
            if re.match(r'(ERROR|WARNING|DEBUG|INFO): ', line):
                cur = [line]
                out.append(cur)
            elif re.match(r'(Loading|Analyzing|Computing|Fetching)', line):
                cur = None
            elif cur is not None:
                cur.append(line)
        return ['\n'.join(b) for b in out]

    def where(self, block):
        found = re.findall(r'File "([^"]+)", line (\d+).*(?:\n\t\t(.*))?', block)
        # a symbolic macro adds a frame at its own definition: the mistake is the call of the macro
        if len(found) > 1 and re.search(r'= macro\($', found[-1][2].rstrip()):
            found.pop()
        frames = [self.locate(f, n) for f, n, _ in found]
        frames = [f for i, f in enumerate(frames) if f and f not in frames[:i]]
        # for a call that does not fit, Bazel adds a frame for the callee: the mistake is the call
        if len(frames) > 1 and re.search(r'^Error: (\w+\(\) (missing|accepts|got|does not)|function \S+ called recursively|got unexpected field .* in call to instantiate provider|\w+: unexpected positional arguments)', block, re.M):
            frames.pop()
        if frames:
            return frames[-1]
        # "... is attempted at FILE" names the use; an earlier position in the text is the definition
        for f, n in re.findall(r' at (/[^\s:"\']+):(\d+):\d+', block)[::-1] + re.findall(r'(/[^\s:"\']+):(\d+):\d+', block):
            at = self.locate(f, n)
            if at:
                return at
        return None

    def check(self, case):
        name = os.path.basename(case)
        errors, unlocated, types, defs = read_markers(case)
        self.setup(case, name)
        instrument(self.ws, types)
        r = self.bazel(['build', '--nobuild', '--keep_going', '--color=no', '--curses=no', '//...'])
        problems = []
        got, loose, seen_types = {}, [], {}
        for b in self.blocks(r.stderr):
            if b.startswith('DEBUG: '):
                m = re.search(r'@T(\d+)@ (\S+)', b)
                if m:
                    seen_types[int(m.group(1))] = m.group(2)
            # some errors of an analysis only come as the detail of a warning
            b = re.sub(r'^WARNING: errors encountered while analyzing target .*\n(?=\S)', 'ERROR: ', b)
            if not b.startswith('ERROR: ') or re.search(r'previously declared[\w -]* here$', b.rstrip()):
                continue
            if BOILERPLATE.match(re.sub(r'^ERROR: /\S+:\d+:\d+: ', 'ERROR: ', b)):
                continue
            at = self.where(b)
            # Bazel does not move the position to a call of a non-callable value: it shows the
            # enclosing def, and the marker stands on the call below it
            if at and at not in errors and re.search(r"^Error: '\w+' object is not callable", b, re.M):
                below = sorted(e for e in errors if e[0] == at[0] and e[1] > at[1])
                at = below[0] if below else at
            if at:
                got.setdefault(at, b)
            else:
                loose.append(b)
        for at in sorted(set(got) - errors):
            problems.append('unexpected error at %s:%d\n    %s' % (at[0], at[1], got[at][:900].replace('\n', '\n    ')))
        for at in sorted(errors - set(got)):
            problems.append('no error at %s:%d' % at)
        for rel, line, text in unlocated:
            if not any(text in b for b in loose):
                problems.append('no unlocated error containing %r (%s:%d)' % (text, rel, line))
        for b in loose:
            explained = any(text in b for _, _, text in unlocated)
            if not explained and not ((got or unlocated) and SUMMARY.match(b)):
                problems.append('unexplained error: ' + b[:600])
        if 'bazel crashed due to' in r.stderr or r.returncode < 0:
            problems.append('bazel stopped with status %d: %s' % (r.returncode, r.stderr[:2000]))
        elif r.returncode != 0 and not (errors or unlocated):
            problems.append('bazel failed (%d): %s' % (r.returncode, r.stderr[-900:]))
        for n, (rel, line, nm, want) in enumerate(types):
            if seen_types.get(n) != want:
                problems.append('%s:%d: type of %s is %s, marker says %s' % (rel, line, nm, seen_types.get(n), want))
        graph = os.path.join(case, 'expected_graph.json')
        if os.path.exists(graph):
            problems += self.check_graph(case, graph, name)
        for d in defs:
            problems += self.check_def(case, name, *d)
        return problems, len(errors) + len(unlocated), len(types) + len(defs)

    def check_graph(self, case, path, name):
        self.setup(case, name)
        r = self.bazel(['mod', 'graph', '--output=json', '--color=no'])
        try:
            got = trim(json.loads(r.stdout))
        except ValueError:
            return ['mod graph failed: ' + r.stderr[-900:]]
        if got != json.load(open(path)):
            return ['module graph differs: ' + json.dumps(got)]
        return []

    def check_def(self, case, name, rel, line, col, target):
        """line is the 1-based line of the code above the caret."""
        f, _, n = target.rpartition(':')
        f, n = f or rel, int(n)
        self.setup(case, name)
        code = open(os.path.join(case, rel), encoding='utf-8').read().split('\n')[line - 1]
        quoted = [m for m in re.finditer(r'"([^"]*)"', code) if m.start() < col < m.end()]
        if quoted:
            label = quoted[0].group(1)
            pkg = os.path.dirname(rel)
            if not label.startswith(('//', '@')):
                label = '//%s:%s' % (pkg, label.lstrip(':'))
            r = self.bazel(['query', label, '--output=location', '--color=no'])
            m = re.match(r'(.*?):(\d+):\d+: ', r.stdout)
            at = m and self.locate(m.group(1), m.group(2))
            if at != (f, n):
                return ['%s:%d: %s is at %s, marker says %s:%d' % (rel, line, label, at, f, n)]
            return []
        # rename the name where the marker says it is bound: the use must then be rejected
        ident = re.match(r'\w+', code[col:]).group(0)
        p = os.path.join(self.ws, f)
        lines = open(p, encoding='utf-8').read().split('\n')
        new, count = re.subn(r'(?<![\w.])%s(?![\w])' % ident, ident + '_renamed', lines[n - 1], count=1)
        if not count:
            return ['%s:%d: %s is not on %s:%d' % (rel, line, ident, f, n)]
        lines[n - 1] = new
        open(p, 'w', encoding='utf-8').write('\n'.join(lines))
        r = self.bazel(['build', '--nobuild', '--keep_going', '--color=no', '--curses=no', '//...'])
        about = [b for b in self.blocks(r.stderr) if b.startswith('ERROR: ') and re.search(r'(?<![\w])%s(?![\w])' % ident, b)]
        if not about:
            return ['%s:%d: renaming %s on %s:%d breaks nothing' % (rel, line, ident, f, n)]
        return []


def trim(node):
    out = {'key': node['key'], 'name': node.get('name', ''), 'version': node.get('version', '')}
    deps = [trim(d) for d in node.get('dependencies', [])]
    deps += [{'key': d['key'], 'unexpanded': True} if 'name' not in d else trim(d)
             for d in node.get('indirectDependencies', [])]
    if deps:
        out['dependencies'] = deps
    return out


def main():
    names = sys.argv[1:] or sorted(d for d in os.listdir(HERE) if os.path.isdir(os.path.join(HERE, d)) and d != '__pycache__')
    tmp = os.environ.get('VERIFY_TMP') or tempfile.mkdtemp(prefix='verify-starlark-')
    os.makedirs(tmp, exist_ok=True)
    runner = Runner(tmp)
    failed, nerr, nmark = 0, 0, 0
    try:
        for name in names:
            name = os.path.basename(name.rstrip('/'))
            problems, e, m = runner.check(os.path.join(HERE, name))
            nerr += e
            nmark += m
            if problems:
                failed += 1
                print('FAIL', name)
                for p in problems:
                    print('  ' + p)
                sys.stdout.flush()
    finally:
        runner.bazel(['shutdown'], registry_flags=False)
        if not os.environ.get('VERIFY_TMP'):
            subprocess.run(['chmod', '-R', 'u+w', tmp])
            shutil.rmtree(tmp, ignore_errors=True)
    print('%d cases, %d failed, %d expected errors, %d type and definition markers' % (len(names), failed, nerr, nmark))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
