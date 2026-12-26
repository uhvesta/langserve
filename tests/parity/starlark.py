"""How close langserve comes to Bazel, on real rule sets with mistakes put into them.

    starlark.py record REPO --bazel "CMD..." [--count N] [--seed N] [--prepare CMD] [--work DIR] [--flags "..."]
        puts N mistakes, one after the other, into a copy of the checkout REPO and keeps what
        `bazel build --nobuild -k //...` says about each beyond what it says without. --prepare is run in the
        copy first, for what a machine lacks. An interrupted run goes on where it stopped.
    starlark.py compare BINARY [-v | -m] [--oss DIR] [--jobs N] [SNAPSHOT...]
        makes each mistake again and compares. No Bazel needed. -v shows samples, -m all of it.

    starlark.py collect DIR             keeps the scripts with which Bazel tests its own interpreter
    starlark.py scripts BINARY [-m]     runs them: `### text` marks a line that fails, and everything else
        has to work, what `assert_eq` compares included

Every mistake is alone, as Bazel stops at the first thing it cannot load. It counts as
  found      reported on a line that Bazel names, also as a caller, or on the line of the mistake itself
  elsewhere  Bazel refuses it, and it is reported, but on another line
  missed     Bazel refuses it and nothing is reported
  silent     Bazel says nothing: the mistake changes nothing, or is in code that the build does not run.
             What is reported there is either true of code that is never run, or false: look at it with -m.
The file a mistake is put into is one that the build loads; the kinds of mistakes are chosen evenly.
"""
import ast, collections, concurrent.futures, gzip, json, os, random, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = {".git", "node_modules"}


def mistakes(path, src):
    """Every (kind, start, end, text) that could be done to a file, by byte offsets."""
    tree = ast.parse(src)
    starts = [0]
    for l in src.split(b"\n"): starts.append(starts[-1] + len(l) + 1)
    pos = lambda n: (starts[n.lineno - 1] + n.col_offset, starts[n.end_lineno - 1] + n.end_col_offset)
    build = os.path.basename(path) in ("BUILD", "BUILD.bazel")
    out = []
    def put(kind, a, b, new): out.append((kind, a, b, new if isinstance(new, str) else new.decode()))
    def swap(w): return w[:-1] + ("x" if w[-1] != "x" else "z") if len(w) > 1 else w + "x"
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            a, b = pos(n); put("name", a, b, swap(n.id))
        if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load):
            _, b = pos(n); a = b - len(n.attr.encode())
            of = ast.unparse(n.value)
            put("member of ctx" if of.startswith("ctx") else "member", a, b, swap(n.attr))
        if isinstance(n, ast.Call):
            fn = ast.unparse(n.func)
            a, b = pos(n)
            if fn == "load":
                if n.args and isinstance(n.args[0], ast.Constant):
                    x, y = pos(n.args[0]); put("load of a file", x, y, src[x:y].replace(b".bzl", b"_x.bzl"))
                for v in [*n.args[1:], *[k.value for k in n.keywords]]:
                    if isinstance(v, ast.Constant): x, y = pos(v); put("load of a name", x, y, json.dumps(swap(v.value)))
                put("load removed", a, b, b"pass" if not build else b"0")
                continue
            for k in n.keywords:
                if k.arg is None: continue
                x, _ = pos(k); v, w = pos(k.value)
                put("argument name", x, x + len(k.arg.encode()), swap(k.arg))
                end = w
                while end < len(src) and src[end:end + 1] in b" \n\t": end += 1
                if src[end:end + 1] == b",": put("argument left out", x, end + 1, b"")
                if isinstance(k.value, ast.Constant) and isinstance(k.value.value, bool): put("argument type", v, w, b"[\"x\"]")
                elif isinstance(k.value, ast.Constant) and isinstance(k.value.value, str): put("argument type", v, w, b"7" if k.arg != "name" else b"[\"x\"]")
                elif isinstance(k.value, (ast.List, ast.Dict)): put("argument type", v, w, b"5")
                if k.arg == "visibility" and isinstance(k.value, ast.List): put("visibility", v, w, b"[\"//visibility:private\"]")
                if build and k.arg == "name" and isinstance(k.value, ast.Constant): put("target name", v, w, json.dumps(swap(str(k.value.value))))
            if n.args and not n.keywords and isinstance(n.func, ast.Name): put("argument too many", b - 1, b - 1, ", 1" if src[b - 2:b - 1] != b"," else " 1")
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and re.match(r"^(@[\w.+-]*)?(//[\w./+-]*)?:[\w./+-]+$", n.value) and not n.value.endswith(".bzl"):
            a, b = pos(n); put("label", a, b, json.dumps(swap(n.value)))
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Mod)):
            a, b = pos(n.right); put("operand", a, b, b"None")
        if isinstance(n, ast.FunctionDef):
            for x in n.args.args:
                a, b = pos(x); put("parameter", a, b, swap(x.arg))
            r = n.body[-1]
            if isinstance(r, ast.Return) and r.value: a, b = pos(r.value); put("result", a, b, b"[1]")
        if isinstance(n, ast.Subscript) and isinstance(n.slice, (ast.Name, ast.Attribute, ast.Constant)):
            a, b = pos(n.slice); put("index", a, b, b"None" if not isinstance(n.slice, ast.Constant) else b"99")
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name): a, b = pos(n.targets[0]); put("variable", a, b, swap(n.targets[0].id))
    for m in re.finditer(rb"[)\]}:]\n", src): put("syntax", m.start(), m.start() + 1, b"")
    return out


def copy(src, dst): shutil.copytree(src, dst, symlinks=True, ignore=lambda d, ns: [n for n in ns if n in SKIP])


def hollow(src, dst):
    """A copy where sources in other languages are there but empty: only that they exist matters."""
    other = (".go", ".py", ".java", ".rs", ".sh", ".cc", ".c", ".h", ".md", ".yaml", ".yml", ".proto")
    def one(a, b, **_): open(b, "wb").close() if a.endswith(other) else shutil.copy2(a, b)
    shutil.copytree(src, dst, symlinks=True, copy_function=one, ignore=lambda d, ns: [n for n in ns if n in SKIP])


def replaced(root, e):
    p = os.path.join(root, e["file"])
    b = open(p, "rb").read()
    return p, b, b[:e["at"]] + e["new"].encode() + b[e["end"]:]


def answers(text, root):
    """What Bazel says: for each error the lines it names, in the order named, and its message."""
    out, now = [], None
    where = lambda p: os.path.relpath(p, root) if p.startswith(root + "/") else None
    for l in text.split("\n"):
        l = l.replace("(Exit 1) ", "")
        m = re.match(r"(?:ERROR|WARNING): (?:Traceback|(\S+?):(\d+):(\d+): (.*)|(.*))", l)
        if m:
            if l.startswith("WARNING"): now = None; continue
            now = {"at": [], "msg": (m[4] or m[5] or "")[:300]}
            out.append(now)
            if m[1] and where(m[1]): now["at"].append([where(m[1]), int(m[2])])
            continue
        if now is None: continue
        m = re.match(r'\s+File "(.*?)", line (\d+), column \d+, in (.*)', l)
        if m:
            if where(m[1]): now["at"].append([where(m[1]), int(m[2])])
        elif re.match(r"Error(?: in \w+)?: ", l) or not now["msg"]: now["msg"] = l[:300]
        elif re.match(r"INFO|DEBUG|Loading|Analyzing|\S+ checking", l): now = None
    return [x for x in out if x["msg"] and not re.match(r"command succeeded|Build did NOT|Analysis of target|Error evaluating '//|package contains errors", x["msg"])]


def slim(said, root, most=10):
    """What is kept of it: also the lines within a message, and no path of this machine."""
    out = []
    for x in said:
        at = [a for a in x["at"]]
        for m in re.finditer(r"at (\S+?):(\d+):\d+:", x["msg"]):
            if m[1].startswith(root + "/"): at.append([m[1][len(root) + 1:], int(m[2])])
        y = {"at": at, "msg": re.sub(r"/(?:tmp|home|root)/\S*", "...", re.sub(r"/\S*/external/", "external/", x["msg"].replace(root + "/", "")))[:200]}
        if y not in out: out.append(y)
    # A target that needs a broken package is broken as well.
    own = [x for x in out if "contains an error and its package is in error" not in x["msg"]]
    return (own or out)[:most]


def record(repo, opt):
    repo, seed, count = os.path.realpath(repo), int(opt.get("seed", 1)), int(opt.get("count", 130))
    name = os.path.basename(repo)
    work = os.path.realpath(opt.get("work") or tempfile.mkdtemp(prefix="starlark-"))
    root, log = os.path.join(work, name), os.path.join(work, name + ".jsonl")
    if os.path.exists(root): shutil.rmtree(root)
    copy(repo, root)
    if opt.get("prepare"): subprocess.run(opt["prepare"], shell=True, cwd=root, check=True)
    flags = ["--curses=no", "--color=no", "--noshow_progress", *opt.get("flags", "").split()]
    def bazel(*a, limit=900): return subprocess.run([*opt["bazel"].split(), *a, *flags], cwd=root, capture_output=True, text=True, errors="replace", timeout=limit)
    ask = lambda: answers(bazel("build", "--nobuild", "-k", "//...").stderr, root)
    # What can be fetched is fetched once; what cannot is not asked for again each time.
    ask()
    flags.append("--repository_disable_download")
    q = bazel("query", "-k", "buildfiles(//...)")
    files = sorted({l[2:].replace(":", "/").lstrip("/") for l in q.stdout.split("\n") if l.startswith("//")})
    files = [f for f in files if os.path.isfile(os.path.join(repo, f)) and f.endswith((".bzl", "BUILD", "BUILD.bazel"))]
    print(name, len(files), "files are loaded")
    # The kinds evenly, whatever the files have most of.
    kinds = collections.defaultdict(list)
    for f in files:
        # What was changed to run it here is not what will be compared.
        src = open(os.path.join(repo, f), "rb").read()
        if src != open(os.path.join(root, f), "rb").read(): continue
        try: found = mistakes(f, src)
        except SyntaxError: continue
        for k, a, b, new in found: kinds[k].append({"file": f, "at": a, "end": b, "new": new, "kind": k, "line": src.count(b"\n", 0, a) + 1, "old": src[a:b].decode()[:200]})
    rnd = random.Random(seed)
    for v in kinds.values(): rnd.shuffle(v)
    order, edits = sorted(kinds), []
    while len(edits) < count and any(kinds.values()):
        for k in order:
            if kinds[k] and len(edits) < count: edits.append(kinds[k].pop())
    clean = {json.dumps(x) for x in ask() + ask()}
    done = {}
    if os.path.exists(log): done = {json.dumps(r["edit"]): r for r in map(json.loads, open(log))}
    with open(log, "a") as out:
        for i, e in enumerate(edits):
            if json.dumps(e) in done: continue
            p, was, new = replaced(root, e)
            open(p, "wb").write(new)
            try: said = [x for x in ask() if json.dumps(x) not in clean]
            finally: open(p, "wb").write(was)
            r = {"edit": e, "said": slim(said, root)}
            done[json.dumps(e)] = r
            out.write(json.dumps(r) + "\n"); out.flush()
            print("%d/%d %s:%d %s: %s" % (i + 1, len(edits), e["file"], e["line"], e["kind"], said[0]["msg"][:100] if said else "-"), flush=True)
    git = lambda *c: subprocess.run(["git", "-C", repo, *c], capture_output=True, text=True).stdout.strip()
    snap = {"url": git("remote", "get-url", "origin"), "commit": git("rev-parse", "HEAD"), "dir": name, "seed": seed, "bazel": opt.get("version", ""),
            "rows": [done[json.dumps(e)] for e in edits]}
    path = os.path.join(HERE, "snapshots", "starlark-%s-%d-%d.json.gz" % (name, len(edits), seed))
    with open(path, "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as z: z.write(json.dumps(snap, separators=(",", ":")).encode())
    print(path, os.path.getsize(path), "bytes")


def compare(tool, names, oss, jobs, loud, everything):
    names = names or sorted(n for n in os.listdir(os.path.join(HERE, "snapshots")) if n.startswith("starlark-") and n.endswith(".json.gz"))
    print("%-34s%8s%11s%8s%22s" % ("", "found", "elsewhere", "missed", "silent, reported"))
    for name in names:
        snap = json.loads(gzip.open(name if os.path.exists(name) else os.path.join(HERE, "snapshots", name)).read())
        repo = os.path.join(oss, snap["dir"])
        have = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        if have != snap["commit"]: print("%s needs %s at %s in %s" % (name, snap["url"], snap["commit"][:12], repo)); continue
        top = os.path.realpath(tempfile.mkdtemp(prefix="starlark-"))
        def check(root):
            r = subprocess.run([tool, "check", "--root", root, "--mode", "source"], capture_output=True, text=True, errors="replace", env={**os.environ, "LANGSERVE_NO_CACHE": "1"})
            if r.returncode not in (0, 1): return {("exit %d" % r.returncode, 0, ""): r.stderr[-200:]}
            return {(m[1].replace(root + "/", ""), int(m[2]), m[4]): m[4] for m in re.finditer(r"^(\S+?):(\d+):(\d+): error: (.*)", r.stdout, re.M)}
        try:
            roots = [os.path.join(top, str(i)) for i in range(jobs)]
            for r in roots: hollow(repo, r)
            before = check(roots[0])
            free = list(roots)
            def judge(row):
                root, e = free.pop(), row["edit"]
                try:
                    p, was, new = replaced(root, e)
                    open(p, "wb").write(new)
                    try: got = check(root)
                    finally: open(p, "wb").write(was)
                finally: free.append(root)
                # The same report on a line that moved is not a new one.
                old = collections.Counter((k[0], k[2]) for k in before)
                ours = []
                for k in got:
                    if k not in before and (old[k[0], k[2]] == 0 or e["file"] != k[0]): ours.append(k)
                lines = {tuple(a) for x in row["said"] for a in x["at"]}
                how = "silent" if not row["said"] else "found" if any(k[:2] in lines or k[:2] == (e["file"], e["line"]) for k in ours) else "elsewhere" if ours else "missed"
                return row, how, ours
            with concurrent.futures.ThreadPoolExecutor(jobs) as pool: rows = list(pool.map(judge, snap["rows"]))
        finally: shutil.rmtree(top, ignore_errors=True)
        n = collections.Counter(h for _, h, _ in rows)
        bad = [r for r in rows if r[1] == "silent" and r[2]]
        real = len(rows) - n["silent"]
        print("%-34s%5d of %3d%7d%8d%12d of %3d" % (os.path.basename(name)[:-8], n["found"], real, n["elsewhere"], n["missed"], len(bad), n["silent"]))
        if not loud: continue
        kinds = collections.defaultdict(collections.Counter)
        for r, h, o in rows: kinds[r["edit"]["kind"]][h if h != "silent" or not o else "silent, reported"] += 1
        for k, c in sorted(kinds.items(), key=lambda x: -x[1]["missed"] - x[1]["elsewhere"]): print("    %-20s %s" % (k, "  ".join("%s %d" % x for x in sorted(c.items()))))
        for what in ("elsewhere", "missed", "silent"):
            some = [r for r in rows if r[1] == what and (what != "silent" or r[2])]
            for r, _, o in some if everything else some[:12]:
                e = r["edit"]
                print("  %s %s:%d %s: %s -> %s" % (what.upper(), e["file"], e["line"], e["kind"], json.dumps(e["old"][:60]), json.dumps(e["new"][:60])))
                for x in r["said"][:2]: print("      bazel %s %s" % (" ".join("%s:%d" % tuple(a) for a in x["at"][-3:]), x["msg"][:200]))
                for k in o[:3]: print("      ours  %s:%d %s" % (k[0], k[1], k[2][:200]))


SCRIPTS = os.path.join(HERE, "snapshots", "starlark-scripts.gz")

# What the scripts are given by the test that runs them. The rest is not known here.
PRELUDE = """def assert_eq(x, y):
    if x != y:
        fail("not equal")
def assert_(c, msg = "wrong"):
    if not c:
        fail(msg)
def assert_fails(f, msg):
    pass
"""


def collect(top):
    """`url`, `commit` and the text of every script under `top`."""
    git = lambda *c: subprocess.run(["git", "-C", top, *c], capture_output=True, text=True).stdout.strip()
    d = {"url": git("remote", "get-url", "origin"), "commit": git("rev-parse", "HEAD"), "files": {}}
    for f in sorted(os.listdir(top)):
        if f.endswith(".star") and not f.startswith("bench"): d["files"][f] = open(os.path.join(top, f), encoding="utf-8", errors="surrogateescape").read()
    with open(SCRIPTS, "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as z: z.write(json.dumps(d).encode())
    print(len(d["files"]), "scripts,", os.path.getsize(SCRIPTS), "bytes")


def scripts(tool, everything):
    d = json.loads(gzip.open(SCRIPTS).read())
    top = os.path.realpath(tempfile.mkdtemp(prefix="starlark-"))
    away = ["freeze", "int_mul_slow", "mutablestruct", "hasfields", "parse_star", "exec", "assert_true", "bytes", "_utf8_byte_strings"]
    want, lines, fails = {}, {}, {}

    def put(name, src, now=None):
        """One part as a file whose code runs when it is loaded; the first line of `src` in it."""
        name = os.path.join(name, name + ".bzl")
        text = "\n".join(src)
        head = PRELUDE + "".join('%s = getattr(native, "%s", None)\n' % (w, w) for w in away if re.search(r"(?<![\w.])%s\b" % w, text))
        if now: head = head.replace("(f, msg):\n    pass", "(f, msg, *args, **kwargs):\n    f(*args, **kwargs)")
        head += "def _t():\n"
        os.makedirs(os.path.dirname(os.path.join(top, name)))
        open(os.path.join(top, name), "w", encoding="utf-8", errors="surrogateescape").write(head + "\n".join("    " + l if l.strip() else l for l in src) + "\n    pass\n_t()\n")
        for j, l in enumerate(src): lines[name, head.count("\n") + 1 + j] = l.strip()
        return name, head.count("\n") + 1

    def end(src, j):
        """The line after a call that begins at `j`."""
        deep = 0
        while j < len(src):
            x = re.sub(r"\"(\\.|[^\"\\])*\"|'(\\.|[^'\\])*'", "", src[j])
            deep += len(re.findall(r"[(\[{]", x)) - len(re.findall(r"[)\]}]", x))
            j += 1
            if deep <= 0: break
        return j

    try:
        open(os.path.join(top, "MODULE.bazel"), "w").write('module(name = "x")\n')
        for f, text in d["files"].items():
            for i, part in enumerate(re.split(r"(?m)^---$\n?", text)):
                src, plain, at = part.split("\n"), [], []
                j = 0
                while j < len(src):
                    if src[j].startswith("assert_fails("):
                        k = end(src, j)
                        at.append((j, k))
                        plain += ["pass"] * (k - j)
                        j = k
                    else: plain.append(src[j]); j += 1
                name, n = put("%s_%d" % (f[:-5], i), plain)
                for j, l in enumerate(src):
                    m = re.search(r"###\s*(.*)", l)
                    if m:
                        # On a line of its own it is about the next.
                        while src[j].strip().startswith("#") and j + 1 < len(src): j += 1
                        want[name, n + j] = m[1]
                # What has to fail stops the run, so each has a file for itself.
                for j, k in at: fails[put("%s_%d_%d" % (f[:-5], i, j), plain[:j] + src[j:k], True)[0]] = " ".join(x.strip() for x in src[j:k])
        r = subprocess.run([tool, "check", "--root", top, "--mode", "source"], capture_output=True, text=True, errors="replace", env={**os.environ, "LANGSERVE_NO_CACHE": "1"})
        got = {(m[1], int(m[2])): m[3] for m in re.finditer(r"^(\S+?):(\d+):\d+: (?:error|warning): (.*)", r.stdout, re.M)}
    finally: shutil.rmtree(top, ignore_errors=True)
    found = [k for k in want if k in got]
    # Bazel stops at the first error; what else is wrong in a part that fails is not known.
    bad, hit = {k[0] for k in want}, {k[0] for k in got}
    false = [k for k in got if k not in want and k[0] not in bad and k[0] not in fails]
    print("scripts: %d of %d errors found, %d of %d calls that fail, %d false reports, exit %d" % (len(found), len(want), len(fails.keys() & hit), len(fails), len(false), r.returncode))
    if everything:
        for k in sorted(false): print("  FALSE %s:%d %s | %s" % (*k, got[k], lines.get(k, "")))
        for k in sorted(want.keys() - got.keys()): print("  MISSED %s:%d %s | %s" % (*k, want[k], lines.get(k, "")[:120]))
        for k in sorted(fails.keys() - hit): print("  MISSED %s %s" % (k, fails[k][:200]))


def main(args):
    flags, rest, opt = {a for a in args if a in ("-v", "-m")}, [], {}
    it = iter(a for a in args if a not in ("-v", "-m"))
    for a in it:
        if a.startswith("--"): opt[a[2:]] = next(it)
        else: rest.append(a)
    if len(rest) < 2: sys.exit(__doc__)
    if rest[0] == "record": return record(rest[1], opt)
    if rest[0] == "collect": return collect(rest[1])
    if rest[0] == "scripts": return scripts(os.path.abspath(rest[1]), bool(flags))
    compare(os.path.abspath(rest[1]), rest[2:], opt.get("oss", "/home/user/oss"), int(opt.get("jobs", 3)), bool(flags), "-m" in flags)


if __name__ == "__main__": main(sys.argv[1:])
