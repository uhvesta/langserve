"""How many errors of Go's own test suites langserve finds, and what it reports that is no error.

    errors.py BINARY [types|compiler]... [-k] [-f] [-m REGEX] [-n N] [--goroot DIR]

    types     internal/types/testdata: what go/types and the compiler's checker are tested with
    compiler  test/: the compiler's files marked `errorcheck`, and all its valid programs

The expected errors are the ERROR comments in the files themselves, which come with every Go
installation: no compiler runs. Lines are compared, not messages.
    -k by kind of error, -f lists false reports, -m lists errors not found whose message matches.
"""
import argparse, collections, os, re, shutil, subprocess, sys, tempfile

TOK = re.compile(r'\s+|//[^\n]*|/\*.*?\*/|`[^`]*`|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|\w+|.', re.S)
KINDS = ['syntax error', 'undefined', 'imported and not used', 'declared and not used', 'redeclared', 'missing return', 'not enough arguments', 'too many arguments', 'cannot use generic', 'cannot use', 'mismatched types', 'assignment mismatch', 'not enough return', 'too many return', 'missing method', 'no field or method', 'is not a type', 'not an expression', 'used as value', 'is not used', 'not constant', 'cannot convert', 'overflows', 'truncated', 'recursive', 'initialization cycle', 'duplicate', 'ambiguous', 'unknown field', 'cannot infer', 'does not satisfy', 'missing type', 'goto', 'label', 'integer', 'cannot assign', 'not defined', 'division by zero', 'missing init', 'extra init', 'cannot index', 'cannot indirect', 'cannot call', 'break', 'continue', 'iota', 'requires go']
# Flags that make the compiler say more than what is wrong: the files themselves are right.
TALK = re.compile(r'(^| )-(0|m|live|S|json|d=(?!panic)\S*)')


def kind(m):
    m = re.sub(r'\\.', ' ', m)
    return next((k for k in KINDS if k in m), 'other')


def read(p):
    with open(p, encoding='utf-8', errors='replace') as f: return f.read()


def put(to, name, text):
    os.makedirs(to, exist_ok=True)
    with open(os.path.join(to, name), 'w', encoding='utf-8') as f: f.write(text)


def types_suite(root, out, want):
    """The comment `ERROR "pattern"` stands after the token the error is at."""
    top = os.path.join(root, 'src/internal/types/testdata')
    for d, _, fs in os.walk(top):
        rel = os.path.relpath(d, top)
        for f in sorted(fs):
            if not f.endswith('.go'): continue
            text = read(os.path.join(d, f))
            to = os.path.join(out, rel if '/' in rel else os.path.join(rel, f[:-3]))
            put(to, f, text)
            h = re.match(r'// .*-lang=go(1\.\d+)', text)
            if h: put(to, 'go.mod', 'module m\n\ngo %s\n' % h.group(1))
            line = last = 1
            for m in TOK.finditer(text):
                t = m.group()
                if t[:2] in ('//', '/*'):
                    e = re.match(r'(?://|/\*)\s*ERRORx?\s+(["`])(.*)\1', t, re.S)
                    if e: want[(os.path.join(to, f), last)].append(e.group(2))
                elif not t.isspace(): last = line
                line += t.count('\n')


def errors_of(text):
    for i, l in enumerate(text.split('\n'), 1):
        if l.startswith('////'): continue
        m = re.search(r'// (?:GC_)?ERROR (.*)', l)
        if m:
            for q in re.findall(r'"([^"]*)"|`([^`]*)`', m.group(1)): yield i, q[0] or q[1]


def compiler_suite(root, out, want):
    top = os.path.join(root, 'test')
    for d, ds, fs in os.walk(top):
        ds[:] = [x for x in ds if not x.endswith('.dir') and x not in ('testdata',)]
        rel = os.path.relpath(d, top)
        for f in sorted(fs):
            if not f.endswith('.go'): continue
            text = read(os.path.join(d, f))
            head = re.search(r'^// ?(errorcheck\w*|run\w*|compile\w*|build\w*|asmcheck|skip)\b(.*)$', text, re.M)
            if not head or head.group(1) == 'skip' or 'runoutput' == head.group(1): continue
            what, flags = head.groups()
            if re.search(r'-\+|goexperiment|-tags|-complete', flags): continue
            cond = re.search(r'^//go:build (.*)$', text, re.M)
            if cond and re.search(r'ignore|gccgo|!linux|!amd64|!cgo|goexperiment|^(arm|386|wasm|windows|darwin|race|js)|faketime|purego', cond.group(1)): continue
            # Positions named by `//line` are not places in the file.
            if re.search(r'^//line |/\*line ', text, re.M): continue
            if not what.endswith('dir') and re.search(r'"internal/', text): continue
            errs = what.startswith('errorcheck') and what != 'errorcheckoutput' and not TALK.search(flags) and 'withauto' not in what and 'rundiag' not in what
            lang = re.search(r'-lang=go(1\.\d+)', flags)
            to = os.path.normpath(os.path.join(out, rel, f[:-3]))
            mod = 'module m\n\ngo %s\n' % lang.group(1) if lang else None
            if what.endswith('indir') or what == 'buildrundir': continue
            if not what.endswith('dir'):
                put(to, 'x.go', text)
                for g in re.findall(r'^\s*(\w+\.go)\b', flags): put(to, g, read(os.path.join(d, g)))
                if mod: put(to, 'go.mod', mod)
                if errs:
                    for l, m in errors_of(text): want[(os.path.join(to, 'x.go'), l)].append(m)
                continue
            # Files of one package go together; `./a` is the package of file a.go.
            src = os.path.join(d, f[:-3] + '.dir')
            if not os.path.isdir(src): continue
            # What only the standard library may import.
            files = {g: read(os.path.join(src, g)) for g in sorted(os.listdir(src)) if g.endswith('.go')}
            if any(re.search(r'^\s*(import )?(\w+ )?"internal/', t, re.M) for t in files.values()): continue
            home, pkgs = {}, {}
            for g, t in files.items():
                p = re.search(r'^package (\w+)', t, re.M)
                p = p.group(1) if p else '_'
                home[g[:-3]] = g[:-3] if '-s' in flags.split() else pkgs.setdefault(p, g[:-3])
            base = os.path.relpath(to, out)
            for g, t in files.items():
                t2 = re.sub(r'"(?:\./|test/)(\w+)"', lambda m: '"t/%s/%s"' % (base, home.get(m.group(1), m.group(1))), t)
                put(os.path.join(to, home[g[:-3]]), g, t2)
                if errs:
                    for l, m in errors_of(t): want[(os.path.join(to, home[g[:-3]], g), l)].append(m)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('binary'); a.add_argument('suites', nargs='*', default=[])
    a.add_argument('-k', action='store_true'); a.add_argument('-f', action='store_true')
    a.add_argument('-m'); a.add_argument('-n', type=int, default=40); a.add_argument('--goroot')
    a.add_argument('--keep', help='a directory to leave the files in')
    o = a.parse_args()
    root = o.goroot or subprocess.run(['go', 'env', 'GOROOT'], capture_output=True, text=True).stdout.strip()
    print(read(os.path.join(root, 'VERSION')).split('\n')[0], root)
    for name in o.suites or ['types', 'compiler']:
        out = os.path.join(o.keep, name) if o.keep else tempfile.mkdtemp()
        shutil.rmtree(out, ignore_errors=True)
        want = collections.defaultdict(list)
        put(out, 'go.mod', 'module t\n\ngo 1.%s\n' % re.search(r'go1\.(\d+)', read(os.path.join(root, 'VERSION'))).group(1))
        (types_suite if name == 'types' else compiler_suite)(root, out, want)
        r = subprocess.run([o.binary, 'check', '--root', out], capture_output=True, text=True, env=dict(os.environ, LANGSERVE_NO_CACHE='1'))
        got = collections.defaultdict(list)
        for l in r.stdout.splitlines():
            m = re.match(r'\s*(\S+?\.go):(\d+):(\d+):? (.*)', l)
            # Circles of interfaces without names are the compiler's to reject, not the checker's.
            if m and name == 'types' and '[anonymous-cycle]' in m.group(4): continue
            # The checker's own tests declare these two.
            if m and not (name == 'types' and re.search(r'undefined: (assert|trace)\b', m.group(4))): got[(os.path.join(out, m.group(1)), int(m.group(2)))].append(m.group(4))
        total, hit = collections.Counter(), collections.Counter()
        for k, ms in want.items():
            for m in ms: total[kind(m)] += 1; hit[kind(m)] += k in got
        false = [(k, g) for k, v in got.items() if k not in want for g in v]
        n, h = sum(total.values()), sum(hit.values())
        print('%-9s expected %d, found %d (%.1f%%), false %d%s' % (name, n, h, 100 * h / max(n, 1), len(false), '' if r.returncode in (0, 1) else ', exit %d' % r.returncode))
        if o.k:
            for k, c in total.most_common(): print('  %-24s%5d/%d' % (k, hit[k], c))
        line = lambda p, l: (read(p).split('\n') + [''] * l)[l - 1].strip()[:150]
        if o.f:
            for (p, l), g in false[:o.n]: print('FALSE %s:%d: %s\n      %s' % (os.path.relpath(p, out), l, g, line(p, l)))
        if o.m is not None:
            some = [(k, m) for k, ms in want.items() if k not in got for m in ms if re.search(o.m, kind(m) + '|' + m)]
            for (p, l), m in some[:o.n]: print('MISS %s:%d: %s\n      %s' % (os.path.relpath(p, out), l, line(p, l), m))
        if not o.keep: shutil.rmtree(out)


main()
