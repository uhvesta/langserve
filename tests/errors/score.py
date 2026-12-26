"""How langserve does on projects whose right answers are written in their comments.

    python3 tests/errors/score.py build/langserve [-v] [DIR...]

A DIR is one project or a tree of them (default: every one next to this file and in ../spec).
- `// ERROR reason` at the end of a line: it must be reported, and lines without it must not be.
- `//^ type: T` below a line: the type shown for what the caret points at.
In Markdown the comments are `<!-- ERROR reason -->` and `<!-- ^ type: T -->`.
- `//^ def: 12` or `//^ def: other.go:12`: where its definition is.
"""
import collections, concurrent.futures, json, os, re, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if a != "-v"]
loud = "-v" in sys.argv
tool = os.path.abspath(args[0])
ENDS = (".go", ".py", ".pyi", ".rs", ".java", ".bzl", ".bazel", ".tf", ".tofu", ".tfvars", ".hcl", ".md", ".yaml", ".yml", ".tpl", ".json", ".jsonc", ".toml", ".sh", ".bash", ".bats", "BUILD", "WORKSPACE")


def projects(top):
    names = sorted(os.listdir(top))
    if any(n.endswith(ENDS) or n in ("Cargo.toml", "go.mod", "src") for n in names if n != "score.py" and n != "verify.py"):
        return [top]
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
    env = {**os.environ, "LANGSERVE_NO_CACHE": "1"}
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


def squash(t): return re.sub(r"\s+", "", t)


def judge(d):
    want, asks = {}, []
    for base, _, files in os.walk(d):
        for f in files:
            if not f.endswith(ENDS) or f == "verify.py": continue
            p = os.path.join(base, f)
            lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
            code = 0
            for i, l in enumerate(lines):
                if m := re.search(r"(?://|#|<!--) ERROR\b *(.*)", l): want[(os.path.relpath(p, d), i + 1)] = m[1]
                m = re.match(r"\s*(?://|#|<!--)\s*\^+ *(type|def): *(.+?)\s*(?:-->)?$", l)
                if m: asks.append((p, code, l.index("^"), m[1], m[2]))
                else: code = i
    env = {**os.environ, "LANGSERVE_NO_CACHE": "1"}
    r = collections.Counter(projects=1, want=len(want))
    notes = []
    try:
        run = subprocess.run([tool, "check", "--root", d], capture_output=True, text=True, env=env, timeout=60)
    except subprocess.TimeoutExpired:
        return d, collections.Counter(projects=1, want=len(want), crashed=1), ["timed out"]
    if run.returncode not in (0, 1): r["crashed"] += 1; notes.append("exit %d: %s" % (run.returncode, run.stderr[-200:]))
    got = {(m[1], int(m[2])): m[3] for m in re.finditer(r"^(\S+?):(\d+):\d+: (?:error|warning): (.*)", run.stdout, re.M)}
    r["caught"] = len(want.keys() & got.keys())
    r["false"] = len(got.keys() - want.keys())
    for k in sorted(got.keys() - want.keys()): notes.append("false   %s:%d %s" % (*k, got[k]))
    for k in sorted(want.keys() - got.keys()): notes.append("missed  %s:%d %s" % (*k, want[k]))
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
            for d, r, n in pool.map(judge, projects(top)):
                total += r
                notes += ["  %s: %s" % (os.path.relpath(d, top), x) for x in n]
            name = "/".join(top.split("/")[-2:])
            print("%-18s %8d %6d of %4d %6d %5d of %3d %5d of %3d %7d" % (name, total["projects"], total["caught"], total["want"], total["false"], total["type_ok"], total["type"], total["def_ok"], total["def"], total["crashed"]))
            if loud: print("\n".join(notes))
            bad += total["false"] + total["crashed"]
    sys.exit(bad > 0)


main()
