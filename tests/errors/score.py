"""How langserve does on projects whose right answers are written in their comments.

    python3 tests/errors/score.py build/langserve [-v] [DIR...]

A DIR is one project or a tree of them (default: every one next to this file and in ../spec).
- `// ERROR reason` at the end of a line: it must be reported, and lines without it must not be.
- Python: what only a type checker finds fault with is asked for with `--checks all`. By default only
  what cannot work is reported: the lines marked `# ERROR!`, and no line without a mark.
  `# ERROR~` marks what checkers find fault with and Python runs: never reported by default.
- `//^ type: T` below a line: the type shown for what the caret points at.
In Markdown the comments are `<!-- ERROR reason -->` and `<!-- ^ type: T -->`.
- `expected_graph.json`: the Bazel module graph, counted as a definition.
- `//^ def: 12` or `//^ def: other.go:12`: where its definition is.
../spec/bcr.txt has what the Bazel Central Registry says about the modules that Bazel itself needs,
without what does not matter here, and names of files it does not have, so that nothing is downloaded.
"""
import atexit, collections, concurrent.futures, json, os, re, shutil, subprocess, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if a != "-v"]
loud = "-v" in sys.argv
tool = os.path.abspath(args[0])
ENDS = (".go", ".py", ".pyi", ".rs", ".java", ".c", ".h", ".cpp", ".hpp", ".m", ".mm", ".swift", ".proto", ".bzl", ".scl", ".bazel", ".tf", ".tofu", ".tfvars", ".hcl", ".md", ".yaml", ".yml", ".tpl", ".json", ".jsonc", ".toml", ".sh", ".bash", ".bats", "BUILD", "WORKSPACE")

# A case says itself what environment it has; one that happens to be active around the run is not it.
for name in ("VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT", "CONDA_PREFIX"): os.environ.pop(name, None)

CACHE = tempfile.mkdtemp(prefix="langserve-score-")
atexit.register(shutil.rmtree, CACHE, True)
registry = os.path.join(here, "..", "spec", "bcr.txt")
if os.path.exists(registry):
    for part in ("\n" + open(registry).read()).split("\n== ")[1:]:
        name, _, text = part.partition("\n")
        f = os.path.join(CACHE, "registry", name)
        os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, "w") as out: out.write(text)


def java_package(top, d):
    """Whether the directory `d` is a Java package counted from `top`, which is then one project of several packages."""
    for base, _, files in os.walk(d):
        for f in files:
            if f.endswith(".java"):
                m = re.search(r"^package ([\w.]+);", open(os.path.join(base, f), encoding="utf-8", errors="replace").read(), re.M)
                return bool(m) and os.path.relpath(base, top).replace(os.sep, ".") == m[1]
    return False


# SPEC_DISK_ONLY=1 leaves out the cases that a native test in engine/spec holds too: the merge gate runs those there.
NATIVE = set()
if os.environ.get("SPEC_DISK_ONLY") == "1":
    spec_dir = os.path.join(here, "..", "..", "engine", "spec")
    for f in os.listdir(spec_dir):
        if f.endswith("_tests.blood"): NATIVE |= set(re.findall(r'^test "([^"]+)"', open(os.path.join(spec_dir, f)).read(), re.M))


def has_twin(top, d): return bool(NATIVE) and os.path.basename(top) + "/" + os.path.relpath(d, top) in NATIVE


def projects(top):
    names = sorted(os.listdir(top))
    if any(n.endswith(ENDS) or n in ("Cargo.toml", "go.mod", "src") for n in names if n != "score.py" and n != "verify.py"):
        return [top]
    if any(java_package(top, os.path.join(top, n)) for n in names if os.path.isdir(os.path.join(top, n))): return [top]
    return [p for n in names if os.path.isdir(os.path.join(top, n)) for p in projects(os.path.join(top, n))]


def lsp(root, asks):
    """Hover and definition through the language server, in one session."""
    out = []
    def put(m):
        b = json.dumps({"jsonrpc": "2.0", **m}).encode()
        out.append(b"Content-Length: %d\r\n\r\n" % len(b) + b)
    put({"id": "i", "method": "initialize", "params": {"rootUri": "file://" + root, "capabilities": {}}})
    put({"method": "initialized", "params": {}})
    for i, (path, line, col, kind, _) in enumerate(asks):
        m = "hover" if kind == "type" else "definition"
        put({"id": i, "method": "textDocument/" + m, "params": {"textDocument": {"uri": "file://" + path}, "position": {"line": line, "character": col}}})
    put({"id": "s", "method": "shutdown"})
    put({"method": "exit"})
    env = {**os.environ, "LANGSERVE_NO_CACHE": "1", "LANGSERVE_CACHE": CACHE}
    try:
        raw = subprocess.run([tool, "serve", "--root", root, "--mode", "source"], input=b"".join(out), capture_output=True, timeout=60, env=env).stdout
    except subprocess.TimeoutExpired:
        return {}
    got = {}
    while raw:
        head, _, rest = raw.partition(b"\r\n\r\n")
        n = int(re.search(rb"(?i)content-length: (\d+)", head)[1])
        m = json.loads(rest[:n])
        raw = rest[n:]
        if isinstance(m.get("id"), int): got[m["id"]] = m.get("result")
    return got


def module_graph(root, want, env):
    """Which Bazel module depends on which, as `bazel mod graph` says and as we do, without bazel_tools."""
    edges = set()
    def walk(n):
        for x in n.get("dependencies", []):
            edges.add((n["key"], x["key"]))
            walk(x)
    walk(want)
    # Bazel shows a cycle once, without the edge that closes it.
    out = subprocess.run([tool, "bazel", "--root", root], capture_output=True, text=True, env=env, timeout=60).stdout
    key, deps, now = {}, {}, None
    for l in out.split("\n"):
        if l.startswith("    @"):
            if now: deps[now].append(l.split(" -> @@")[1])
        elif l.startswith("1 "):
            _, now, version = l.split(" ")[:3]
            deps[now] = []
            key[now] = "<root>" if now == "<root>" else "%s@%s" % (now.split("+")[0], "_" if version == "-" else version)
        else: now = None  # a workspace inside this one
    got, todo, seen = set(), [("<root>", ())], set()
    while todo:
        m, above = todo.pop()
        for x in deps.get(m, []):
            if x in ("", m, "bazel_tools") or x not in key or x in above: continue
            got.add((key[m], key[x]))
            if x not in seen: seen.add(x); todo.append((x, above + (m,)))
    return edges, got


def squash(t): return re.sub(r"\s+", "", t)


def judge(d):
    want, asks, sure, runs = {}, [], set(), set()
    python = False
    for base, _, files in os.walk(d):
        for f in files:
            if not f.endswith(ENDS) or f == "verify.py": continue
            p = os.path.join(base, f)
            python = python or f.endswith((".py", ".pyi"))
            lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
            code = 0
            for i, l in enumerate(lines):
                if m := re.search(r"(?://|#|<!--) ERROR\b([!~]?) *(.*)", l):
                    want[(os.path.relpath(p, d), i + 1)] = m[2]
                    if m[1]: (sure if m[1] == "!" else runs).add((os.path.relpath(p, d), i + 1))
                m = re.match(r"\s*(?://|#|<!--)\s*\^+ *(type|def): *(.+?)\s*(?:-->)?$", l)
                if m: asks.append((p, code, l.index("^"), m[1], m[2]))
                else: code = i
    env = {**os.environ, "LANGSERVE_NO_CACHE": "1", "LANGSERVE_CACHE": CACHE}
    if os.path.exists(os.path.join(d, "no-jdk.txt")): env.pop("JAVA_HOME", None); env["PATH"] = "/usr/bin:/bin"
    r = collections.Counter(projects=1, want=len(want))
    notes = []
    def check(*more): return subprocess.run([tool, "check", "--root", d, *more], capture_output=True, text=True, env=env, timeout=60)
    def lines_of(run): return {(m[1], int(m[2])): m[3] for m in re.finditer(r"^(\S+?):(\d+):\d+: (?:error|warning): (.*)", run.stdout, re.M)}
    try:
        run = check("--checks", "all") if python else check()
        if python:
            plain = lines_of(check())
            r["sure"], r["sure_ok"] = len(sure), len(sure & plain.keys())
            wrong = plain.keys() - (want.keys() - runs)
            r["false"] += len(wrong)
            for k in sorted(wrong): notes.append("false   %s:%d %s (by default)" % (*k, plain[k]))
            for k in sorted((plain.keys() & want.keys()) - sure - runs): notes.append("unmarked %s:%d %s" % (*k, plain[k]))
            for k in sorted(sure - plain.keys()): notes.append("missed  %s:%d %s (by default)" % (*k, want[k]))
    except subprocess.TimeoutExpired:
        return d, collections.Counter(projects=1, want=len(want), crashed=1), ["timed out"]
    if run.returncode not in (0, 1): r["crashed"] += 1; notes.append("exit %d: %s" % (run.returncode, run.stderr[-200:]))
    got = lines_of(run)
    r["caught"] = len(want.keys() & got.keys())
    r["false"] += len(got.keys() - want.keys())
    for k in sorted(got.keys() - want.keys()): notes.append("false   %s:%d %s" % (*k, got[k]))
    for k in sorted(want.keys() - got.keys()): notes.append("missed  %s:%d %s" % (*k, want[k]))
    graph = os.path.join(d, "expected_graph.json")
    if os.path.exists(graph):
        r["def"] += 1
        want_edges, got_edges = module_graph(d, json.load(open(graph)), env)
        if want_edges == got_edges: r["def_ok"] += 1
        else: notes.append("graph   missing %s, extra %s" % (sorted(want_edges - got_edges), sorted(got_edges - want_edges)))
    answers = lsp(d, asks) if asks else {}
    for i, (p, line, col, kind, right) in enumerate(asks):
        a = answers.get(i)
        where = "%s:%d:%d" % (os.path.relpath(p, d), line + 1, col + 1)
        r[kind] += 1
        if kind == "type":
            text = json.dumps(a, ensure_ascii=False) if a else ""
            ok = squash(json.dumps(right, ensure_ascii=False)[1:-1]) in squash(text)
        else:
            f, _, n = right.rpartition(":")
            f = os.path.join(d, f) if f and os.path.exists(os.path.join(d, f)) else os.path.join(os.path.dirname(p), f) if f else p
            locs = a if isinstance(a, list) else [a] if a else []
            ok = any(x["uri"] == "file://" + os.path.normpath(f) and x["range"]["start"]["line"] + 1 == int(n) for x in locs)
            text = json.dumps(locs)
        if ok: r[kind + "_ok"] += 1
        elif not a: r[kind + "_silent"] += 1
        if not ok: notes.append("%s     %s want %s, got %s" % (kind, where, right, text[:160] or "nothing"))
    return d, r, notes


def main():
    tops = [os.path.abspath(a) for a in args[1:]]
    if not tops:
        tops = [os.path.join(here, d) for d in sorted(os.listdir(here)) if os.path.isdir(os.path.join(here, d))]
        spec = os.path.join(here, "..", "spec")
        if os.path.isdir(spec): tops += [os.path.normpath(os.path.join(spec, d)) for d in sorted(os.listdir(spec)) if os.path.isdir(os.path.join(spec, d))]
    bad = 0
    print("%-18s %8s %14s %6s %12s %12s %7s" % ("", "projects", "errors caught", "false", "types", "definitions", "crashes"))
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for top in tops:
            total, notes = collections.Counter(), []
            for d, r, n in pool.map(judge, [d for d in projects(top) if not has_twin(top, d)]):
                total += r
                notes += ["  %s: %s" % (os.path.relpath(d, top), x) for x in n]
                # For the merge gate, which compares case by case: cases move to native tests, so sums over a language fall.
                if os.environ.get("SPEC_PER_CASE") == "1": print("spec/case %s/%s %d %d %d" % (os.path.basename(top), os.path.relpath(d, top), r["caught"], r["type_ok"], r["def_ok"]))
            name = "/".join(top.split("/")[-2:])
            print("%-18s %8d %6d of %4d %6d %5d of %3d %5d of %3d %7d" % (name, total["projects"], total["caught"], total["want"], total["false"], total["type_ok"], total["type"], total["def_ok"], total["def"], total["crashed"]))
            if total["sure"]: print("%-18s %8s %6d of %4d" % ("  by default", "", total["sure_ok"], total["sure"]))
            if loud: print("\n".join(notes))
            bad += total["false"] + total["crashed"]
    sys.exit(bad > 0)


main()
