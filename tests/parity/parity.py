"""How close langserve comes to the compilers, on real repositories with mistakes put into them.

    parity.py record LANG REPO [--count N] [--seed N] [--only PREFIX] [--classpath FILE] [--release N]
        copies the checkout REPO, puts N mistakes into it (0: as it is), asks the compiler, and keeps
        the mistakes and the compiler's answers in snapshots/. Needs the compiler; done once.
    parity.py compare BINARY [-v | -m] [--oss DIR] [SNAPSHOT...]
        makes the same tree again and compares langserve with the snapshot. No compiler needed.
        -v shows samples of what differs, -m all of it.
    parity.py names LANG REPO [--files N] [--seed N] [--only PREFIX] ...
        asks the compiler for the definition and type of every name in N files (default 150), and
        keeps them as a snapshot, for `compare` like the others.
    parity.py show SNAPSHOT DIR
        makes the tree of a snapshot in DIR.

Lines are compared, not messages. For Python the answer is a vote of four type checkers: what three
report is wrong, what none reports is right, and the rest is left out.
"""
import collections, concurrent.futures, gzip, json, os, random, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
EXT = {"go": (".go",), "java": (".java",), "python": (".py",), "rust": (".rs",)}
SKIP = {".git", "node_modules", "testdata", "target", "__pycache__", "third_party", "vendor"}
KEYWORDS = {
    "go": "break case chan const continue default defer else fallthrough for func go goto if import interface map package range return select struct switch type var nil true false iota _ append len cap make new panic",
    "java": "abstract assert boolean break byte case catch char class const continue default do double else enum extends final finally float for goto if implements import instanceof int interface long native new package private protected public return short static strictfp super switch synchronized this throw throws transient try void volatile while true false null var yield record sealed permits when",
    "python": "False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield self cls match case _ print",
    "rust": "as async await break const continue crate dyn else enum extern false fn for if impl in let loop match mod move mut pub ref return self Self static struct super trait true type unsafe use where while yield macro_rules _ derive cfg test",
}
KEYWORDS = {k: set(v.split()) for k, v in KEYWORDS.items()}
STRINGS = {
    "go": r'//[^\n]*|/\*.*?\*/|`[^`]*`|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])+\'',
    "java": r'//[^\n]*|/\*.*?\*/|"""(?:\\.|.)*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])+\'',
    "python": r'#[^\n]*|(?i:[rbfut]{0,2})(?:"""(?:\\.|.)*?"""|\'\'\'(?:\\.|.)*?\'\'\'|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\')',
    "rust": r'//[^\n]*|/\*.*?\*/|b?r(?P<h>#*)".*?"(?P=h)|b?"(?:\\.|[^"\\])*"|b?\'(?:\\[^\n\']+|[^\'\\\n])\'|\'\w+',
}
TOKEN = {k: re.compile("(?P<s>" + v + r")|(?P<w>[A-Za-z_]\w*!?)|(?P<n>\d[\w.]*)|(?P<ws>\s+)|(?P<p>->|=>|::|:=|==|!=|<=|>=|&&|\|\||[+\-*/%]=|\.\.\.?|.)", re.S) for k, v in STRINGS.items()}


def lines_of(lang, text):
    """Tokens of code on each line: (kind, start, end, text)."""
    out, line, bol = collections.defaultdict(list), 1, 0
    for m in TOKEN[lang].finditer(text):
        t = m.group()
        if m.lastgroup != "ws" and "\n" not in t and not t.startswith(("//", "/*")) and not (lang == "python" and t[0] == "#"):
            out[line].append((m.lastgroup if m.lastgroup != None and m.group("s") is None else "s", m.start() - bol, m.end() - bol, t))
        n = t.count("\n")
        if n: line += n; bol = m.start() + t.rfind("\n") + 1
    return out


def mistakes(lang, row, toks, words, rnd):
    """Every way one line can be broken that keeps its brackets in balance: (kind, new line)."""
    kw, out = KEYWORDS[lang], []
    def put(kind, a, b, new): out.append((kind, row[:a] + new + row[b:]))
    if not toks or row.lstrip().startswith(("import", "package", "from ", "use ", "#", "@", "mod ", "extern")): return out
    text = [t[3] for t in toks]
    for i, (k, a, b, t) in enumerate(toks):
        before, after = text[i - 1] if i else "", text[i + 1] if i + 1 < len(toks) else ""
        if k == "w" and t not in kw and not t.endswith("!"):
            member = before in (".", "::")
            put("misspelt member" if member else "misspelt name", a, b, t + "Zq")
            # Another name of this file, which exists and mostly has another type.
            other = rnd.choice(words)
            if other != t: put("other member" if member else "other name", a, b, other)
        elif k == "s" and t[0] in "\"'" and (lang != "rust" or t[0] == '"') and lang != "java" or k == "s" and t[0] == '"': put("number for string", a, b, "42")
        elif k == "n": put("string for number", a, b, '"zq"')
        elif k == "p":
            if t in ("&&", "||"): put("operator", a, b, "+")
            elif t in ("==", "!=", "<", ">") and before != "" and after not in ("", ">", ","): put("operator", a, b, "&&" if lang != "python" else "+")
            elif t in ("+", "-", "*") and i and toks[i - 1][0] in "wn" and before not in kw: put("operator", a, b, "&&" if lang != "python" else "@")
            elif t == "(" and i and toks[i - 1][0] == "w" and before not in kw:
                # The arguments of a call on one line.
                depth, commas, j = 1, [], i + 1
                while j < len(toks) and depth:
                    x = toks[j][3]
                    if x in "([{": depth += 1
                    elif x in ")]}": depth -= 1
                    elif x == "," and depth == 1: commas.append(j)
                    j += 1
                if depth: continue
                end = toks[j - 1][1]
                if j - 1 == i + 1: put("argument too many", b, b, "42"); continue
                put("argument too many", end, end, ", 42")
                last = commas[-1] if commas else i
                put("argument missing", toks[last][1] if commas else b, end, "")
                if len(commas) == 1:
                    c = toks[commas[0]]
                    x, y = row[b:c[1]].strip(), row[c[2]:end].strip()
                    if x != y and y: put("arguments swapped", b, end, y + ", " + x)
    balanced = all(text.count(a) == text.count(b) for a, b in ("()", "[]", "{}"))
    end = text[-1]
    if balanced and end not in (",", "{", "(", "\\", ":", "&&", "||", "+", ".", "=", "|") and text[0] not in ("}", ")", "]", ".", "case", "default", "type", "func", "fn", "def", "class", "->", "else", "&&", "||", "+", "?", ":", "|", "where"):
        if lang in ("java", "rust") and end == ";" or lang == "go" or lang == "python" and text[0] not in ("elif", "except", "pass", "and", "or", "for", "if", "in", "is", "not"):
            pad = row[:len(row) - len(row.lstrip())]
            put("statement gone", 0, len(row), pad + ("pass" if lang == "python" else ""))
    if text[0] == "return" and len(toks) > 1 and balanced:
        tail = toks[-1][1] if end == ";" else len(row)
        put("returns nothing", toks[0][2], tail, "")
        put("returns another", toks[1][1], tail, "42" if text[1][0] in "\"'`" else '"zq"')
    return out


def sources(lang, root, only):
    out = []
    for base, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not d.startswith("."))
        for n in sorted(names):
            p = os.path.relpath(os.path.join(base, n), root)
            if n.endswith(EXT[lang]) and p.startswith(only) and not os.path.islink(os.path.join(root, p)): out.append(p)
    return out


def read(p): return open(p, encoding="utf-8", errors="surrogateescape").read()


def write(p, text):
    # The copy shares files with the checkout.
    if os.path.lexists(p): os.unlink(p)
    open(p, "w", encoding="utf-8", errors="surrogateescape").write(text)


def copy(src, dst):
    """A copy that shares its larger and its source files with the checkout."""
    code = tuple(e for v in EXT.values() for e in v)
    def one(a, b):
        if not a.endswith(code) and os.path.getsize(a) < 1 << 20: return shutil.copy2(a, b)
        try: os.link(a, b)
        except OSError: shutil.copy2(a, b)
    shutil.copytree(src, dst, symlinks=True, copy_function=one, ignore=shutil.ignore_patterns(".git", "node_modules"))


def apply(root, edits):
    by = collections.defaultdict(list)
    for e in edits: by[e["file"]].append(e)
    for f, es in by.items():
        ls = read(os.path.join(root, f)).split("\n")
        for e in es:
            if ls[e["line"] - 1] != e["old"]: sys.exit("%s:%d is not what the snapshot was made from" % (f, e["line"]))
            ls[e["line"] - 1] = e["new"]
        write(os.path.join(root, f), "\n".join(ls))


def choose(lang, root, files, count, rnd):
    """One mistake in each of `count` files, all kinds alike often."""
    edits, seen = [], collections.Counter()
    files = files[:]
    rnd.shuffle(files)
    while files and len(edits) < count:
        f = files.pop()
        text = read(os.path.join(root, f))
        if "Code generated" in text[:500] or len(text) > 400000: continue
        rows, toks = text.split("\n"), lines_of(lang, text)
        words = sorted({t[3] for l in toks.values() for t in l if t[0] == "w" and t[3] not in KEYWORDS[lang] and not t[3].endswith("!")})
        if len(words) < 8: continue
        ways = collections.defaultdict(list)
        for n in rnd.sample(sorted(toks), min(len(toks), 60)):
            if n <= len(rows) and rows[n - 1].isprintable() or "\t" in rows[n - 1]:
                for kind, new in mistakes(lang, rows[n - 1], toks[n], words, rnd): ways[kind].append((n, new))
        if not ways: continue
        kind = min(sorted(ways), key=lambda k: (seen[k], k))
        seen[kind] += 1
        n, new = rnd.choice(ways[kind])
        edits.append({"file": f, "line": n, "kind": kind, "old": rows[n - 1], "new": new})
    return sorted(edits, key=lambda e: e["file"])


# ---- What the compilers say: (files they checked, {file: {line: [message]}}).

class Answers:
    def __init__(self, root): self.root, self.files, self.at = os.path.realpath(root), set(), collections.defaultdict(lambda: collections.defaultdict(list))
    def rel(self, p):
        p = os.path.normpath(os.path.join(self.root, p))
        return p[len(self.root) + 1:] if p.startswith(self.root + "/") else None
    def checked(self, p):
        p = self.rel(p)
        if p: self.files.add(p)
    def error(self, p, line, msg):
        p = self.rel(p)
        msg = msg.replace(self.root + "/", "")[:200]
        if p and msg not in self.at[p][str(line)]: self.at[p][str(line)].append(msg)


def run(cmd, cwd=None, **kw):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, **kw)
    return r.stdout, r.stderr


def ask_go(root, files, opt):
    exe = os.path.join(tempfile.gettempdir(), "langserve-parity-go")
    if not os.path.exists(exe): subprocess.run(["go", "build", "-o", exe, "."], cwd=os.path.join(HERE, "go"), check=True)
    out, err = run([exe, root, opt.get("only") and "./%s/..." % opt["only"].rstrip("/") or "./..."])
    a = Answers(root)
    for l in out.splitlines():
        r = json.loads(l)
        # The second line of a report, what the loader could not look up in a file with a broken import,
        # and uses of what a package that does not compile exports: the compiler never gets there.
        if re.match(r"\t|.*\((no metadata for |variable with invalid type)", r.get("msg", "")): continue
        if "checked" in r: a.checked(r["checked"])
        elif "line" in r: a.error(r["file"], r["line"], r["msg"])
        else:
            p = r["at"].rsplit(":", 2)
            if len(p) == 3: a.error(p[0], p[1], r["msg"])
    if not a.files: sys.exit("go: %s: %s" % (root, (err or out)[-2000:]))
    return a


def go_apart(a, repo, root, files, edits, opt):
    """The compiler stops at the files it cannot read, where the type checker goes on and reports what
    follows from that. Those lines are kept apart: what the compiler has no word for is `a` less what is
    found when only the other mistakes are made."""
    bad = Answers(root)
    for f in sorted({e["file"] for e in edits}):
        out, err = run(["go", "tool", "compile", "-e", "-o", os.path.join(tempfile.gettempdir(), "parity-go.o"), f], root)
        for m in re.finditer(r"^(.*?\.go):(\d+):\d+: (syntax error: .*)", out + err, re.M): bad.error(*m.groups())
    if not bad.at: return {}
    again = os.path.join(tempfile.mkdtemp(prefix="parity-"), "p")
    try:
        copy(repo, again)
        apply(again, [e for e in edits if e["file"] not in bad.at])
        b = ask_go(again, files, opt)
    finally: shutil.rmtree(os.path.dirname(again), ignore_errors=True)
    for f, v in bad.at.items(): b.at[f] = v
    after = {f: {l: m for l, m in v.items() if l not in b.at.get(f, {})} for f, v in a.at.items()}
    a.at = b.at
    return {f: v for f, v in after.items() if v}


def ask_java(root, files, opt):
    cp = open(opt["classpath"]).read().strip() if opt.get("classpath") else ""
    out, err = run(["java", "-Xmx3g", "--add-exports=jdk.compiler/com.sun.source.util=ALL-UNNAMED", os.path.join(HERE, "java/Check.java"), opt.get("release") or "21", cp], input="\n".join(os.path.join(root, f) for f in files))
    a = Answers(root)
    for f in files: a.checked(f)
    for l in out.splitlines():
        p = l.split("\t", 2)
        if len(p) == 3 and p[0]: a.error(*p)
        else: print("javac:", l[:300])
    if "Exception" in err: sys.exit(err[-3000:])
    return a


JAVA_SYNTAX_CODES = {
    "illegal.start.of.type", "illegal.start.of.expr", "expected", "expected2", "expected4",
    "invalid.meth.decl.ret.type.req", "unnamed.class.should.not.have.package.declaration",
    "unclosed.str.lit", "illegal.char", "premature.eof", "not.stmt", "dot.class.expected",
    "illegal.dot", "illegal.esc.char", "unclosed.char.lit", "unclosed.comment",
}


def java_apart(a, repo, root, files, edits, opt):
    """Files with syntax errors make javac recover and cascade follow-on errors inside the file and
    into subclasses/callers, whereas langserve stops at the syntax error and treats broken supertypes
    as uncertain. Those follow-on lines are kept apart in `after`, like `go_apart`."""
    bad = {}
    for f in sorted({e["file"] for e in edits}):
        syn = {l: m for l, m in a.at.get(f, {}).items() if any(x.split(":")[0] in JAVA_SYNTAX_CODES for x in m)}
        if syn: bad[f] = syn
    if not bad: return {}
    again = os.path.join(tempfile.mkdtemp(prefix="parity-"), "p")
    try:
        copy(repo, again)
        apply(again, [e for e in edits if e["file"] not in bad])
        b = ask_java(again, files, opt)
    finally: shutil.rmtree(os.path.dirname(again), ignore_errors=True)
    for f, v in bad.items(): b.at[f] = v
    after = {f: {l: m for l, m in v.items() if l not in b.at.get(f, {})} for f, v in a.at.items()}
    a.at = b.at
    return {f: v for f, v in after.items() if v}


def rust_crates(root):
    m = json.loads(run(["cargo", "metadata", "--format-version", "1", "--no-deps"], root)[0])
    names = {p["name"]: os.path.dirname(p["manifest_path"]) for p in m["packages"]}
    return {n: (os.path.relpath(d, os.path.realpath(root)), {x["name"] for p in m["packages"] if p["name"] == n for x in p["dependencies"]} & set(names)) for n, d in names.items()}


def ask_rust(root, files, opt):
    env = {**os.environ, "CARGO_TARGET_DIR": os.path.join(tempfile.gettempdir(), "langserve-parity-target")}
    out, err = run(["cargo", "check", "--workspace", "--all-targets", "--keep-going", "--message-format=json", *(opt.get("features") or "").split()], root, env=env)
    a = Answers(root)
    done = 0
    for l in out.splitlines():
        r = json.loads(l) if l.startswith("{") else {}
        done += r.get("reason") == "compiler-artifact"
        if r.get("reason") != "compiler-message" or r["message"]["level"] != "error": continue
        m = r["message"]
        for s in m["spans"]:
            if not s["is_primary"]: continue
            # An error inside a macro belongs to where it was used.
            while s.get("expansion") and not (a.rel(s["file_name"]) and os.path.exists(os.path.join(root, s["file_name"]))): s = s["expansion"]["span"]
            a.error(s["file_name"], s["line_start"], "%s%s" % ((m["code"]["code"] + ": ") if m.get("code") else "", m["message"]))
    if not done: sys.exit(err[-3000:])
    # The compiler writes down which files it read.
    for base, _, names in os.walk(env["CARGO_TARGET_DIR"]):
        for n in names:
            if n.endswith(".d"):
                for p in re.split(r"(?<!\\)\s+", read(os.path.join(base, n))):
                    p = p.rstrip(":")
                    if p.endswith(".rs") and os.path.exists(os.path.join(root, p)): a.checked(p)
    shutil.rmtree(env["CARGO_TARGET_DIR"], ignore_errors=True)
    return a


def ask_python(root, files, opt):
    a, votes, said = Answers(root), collections.defaultdict(set), collections.defaultdict(list)
    lst = [os.path.join(root, f) for f in files]
    for f in files: a.checked(f)
    tool = lambda n: os.environ.get(n.upper()) or shutil.which(n) or sys.exit("no " + n)
    def vote(who, p, line, msg):
        p = a.rel(p)
        if p: votes[p, int(line)].add(who); said[p, int(line)].append("%s: %s" % (who, msg.replace("\n", " ")[:120]))
    # The rules of each checker, not those of the project.
    for n in ("pyproject.toml", "setup.cfg", "mypy.ini", ".mypy.ini", "tox.ini", "pyrightconfig.json", "ty.toml", "pyrefly.toml"):
        if os.path.exists(os.path.join(root, n)): os.unlink(os.path.join(root, n))
    write(os.path.join(root, "pyrightconfig.json"), '{"typeCheckingMode": "standard"}')
    for d in json.loads(run([tool("pyright"), "--outputjson", "--level", "error", "."], root)[0])["generalDiagnostics"]:
        if d["severity"] == "error": vote("pyright", d["file"], d["range"]["start"]["line"] + 1, d["message"])
    write(os.path.join(root, "pyrefly.toml"), 'project-includes = ["**/*.py"]\n')
    for d in json.loads(run([tool("pyrefly"), "check", "--output-format", "json"], root)[0])["errors"]:
        if d.get("severity", "error") == "error": vote("pyrefly", d["path"], d["line"], d["description"])
    for l in run([tool("ty"), "check", "--output-format", "concise", "."], root)[0].splitlines():
        m = re.match(r"(.+?):(\d+):\d+: error\[(.*)", l)
        if m: vote("ty", *m.groups())
    for l in run([tool("zuban"), "check", "--check-untyped-defs", "."], root)[0].splitlines():
        m = re.match(r"(.+?):(\d+)(?::\d+)?: error: (.*)", l)
        if m: vote("zuban", *m.groups())
    os.unlink(os.path.join(root, "pyrefly.toml"))
    for (p, line), who in votes.items():
        # One or two of four: nobody is judged on that line.
        # A library that is not installed here says nothing about the code.
        absent = re.search(r"could not be resolved|Cannot find (implementation|module)|unresolved-import|missing-import", " ".join(said[p, line]))
        a.at[p][str(line)] = said[p, line] if len(who) >= 3 and not absent else ["?"]
    return a


def record(lang, repo, opt):
    repo, seed, count = os.path.abspath(repo), int(opt.get("seed", 1)), int(opt.get("count", 200))
    rnd, only = random.Random(seed), opt.get("only", "")
    root = os.path.join(tempfile.mkdtemp(prefix="parity-"), "p")
    try:
        copy(repo, root)
        files = sources(lang, root, only)
        pool = files
        if lang == "rust" and count:
            # A crate that does not compile hides the ones that depend on it: break none below another.
            crates, broken = rust_crates(root), []
            def needs(n, seen):
                for d in crates[n][1] - seen: seen.add(d); needs(d, seen)
                return seen
            for n in rnd.sample(sorted(crates), len(crates)):
                if all(n not in needs(b, set()) and b not in needs(n, set()) for b in broken): broken.append(n)
            dirs = {crates[n][0] for n in broken}
            inner = {d for d, _ in crates.values()}
            home = lambda f: max((d for d in inner if d == "." or f.startswith(d + "/")), key=lambda d: 0 if d == "." else len(d), default=None)
            pool = [f for f in files if home(f) in dirs]
        edits = choose(lang, root, pool, count, rnd)
        apply(root, edits)
        a = {"go": ask_go, "java": ask_java, "rust": ask_rust, "python": ask_python}[lang](root, files, opt)
        after = go_apart(a, repo, root, files, edits, opt) if lang == "go" else java_apart(a, repo, root, files, edits, opt) if lang == "java" else {}
        git = lambda *c: run(["git", *c], repo)[0].strip()
        snap = {"lang": lang, "url": git("remote", "get-url", "origin"), "commit": git("rev-parse", "HEAD"), "seed": seed, "only": only,
                "edits": edits, "checked": sorted(a.files), "errors": {f: {l: m[:2] for l, m in sorted(v.items(), key=lambda x: int(x[0]))} for f, v in sorted(a.at.items())}}
        if after: snap["after"] = {f: {l: m[:1] for l, m in v.items()} for f, v in sorted(after.items())}
        name = "%s-%s%s-%d-%d.json.gz" % (lang, os.path.basename(repo), "-" + re.sub(r"\W+", "_", only.strip("/")) if only else "", len(edits), seed)
        out = os.path.join(HERE, "snapshots", name)
        with open(out, "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as z: z.write(json.dumps(snap, separators=(",", ":")).encode())
        n = sum(m != ["?"] for v in snap["errors"].values() for m in v.values())
        print("%s: %d mistakes, %d lines with errors, %d files checked, %d bytes" % (name, len(edits), n, len(a.files), os.path.getsize(out)))
    finally:
        shutil.rmtree(os.path.dirname(root), ignore_errors=True)


# ---- Every name: definition and type.

def names_go(root, files, opt):
    exe = os.path.join(tempfile.mkdtemp(), "names")
    subprocess.run(["go", "build", "-o", exe, "."], cwd=os.path.join(HERE, "go"), check=True)
    p = subprocess.Popen([exe, "-names", root, opt.get("only") and "./%s/..." % opt["only"].rstrip("/") or "./..."], stdout=subprocess.PIPE, text=True)
    for l in p.stdout: yield json.loads(l)


def names_rust(root, files, opt):
    """rustc's own answers, from rust/drv as the compiler of the workspace. --dump DIR has those of an
    earlier run, --at the directory that was compiled then. Needs rustc-dev, llvm-tools and rust-src."""
    dump, base = opt.get("dump"), os.path.realpath(opt.get("at") or root)
    if not dump:
        top = tempfile.mkdtemp(prefix="parity-")
        dump, base = os.path.join(top, "dump"), os.path.join(os.path.realpath(top), "p")
        os.mkdir(dump); copy(root, base)
        lib = run(["rustc", "--print", "sysroot"])[0].strip()
        env = {**os.environ, "RUSTC_BOOTSTRAP": "1", "DRV_SYSROOT": lib, "DRV_OUT": dump, "LD_LIBRARY_PATH": lib + "/lib", "CARGO_TARGET_DIR": top + "/drv"}
        subprocess.run(["cargo", "build"], cwd=os.path.join(HERE, "rust/drv"), env=env, check=True)
        env.update(RUSTC_WORKSPACE_WRAPPER=top + "/drv/debug/drv", CARGO_TARGET_DIR=top + "/target")
        subprocess.run(["cargo", "check", "--workspace", "--all-targets", "--keep-going", *(opt.get("features") or "").split()], cwd=base, env=env)
    got, texts, files = collections.defaultdict(set), {}, set(files)
    def text(p):
        if p not in texts:
            try: texts[p] = open(p, "rb").read()
            except OSError: texts[p] = b""
        return texts[p]
    for n in sorted(os.listdir(dump)):
        p = os.path.join(dump, n)
        for l in (gzip.open(p, "rt", errors="replace") if n.endswith(".gz") else open(p, errors="replace")):
            c = l.rstrip("\n").split("\t")
            f = os.path.normpath(c[0])
            if len(c) == 7 and f.startswith(base + "/") and f[len(base) + 1:] in files: got[f[len(base) + 1:], int(c[1])].add((c[2], os.path.normpath(c[3]), int(c[4]), c[5], c[6]))
    try:
        for (f, at), rows in sorted(got.items()):
            # Several targets compile a file; where they disagree nobody is judged.
            kind, path, off, _, name = min(rows)
            kind, _, full = kind.partition("|")
            if len({r[1:3] for r in rows}) > 1 or kind in ("Err", "Other", "SelfTy") or path in ("<macro>",) or name in KEYWORDS["rust"] or " " in name: continue
            if path == "<none>" and kind != "Prim" or text(root + "/" + f)[at:at + len(name.encode())] != name.encode(): continue
            types = {r[3] for r in rows}
            r = {"file": f, "at": at, "name": name, "type": types.pop() if len(types) == 1 else ""}
            if kind != "Prim":
                r["line"] = text(path).count(b"\n", 0, off) + 1 if path.startswith(base) or os.path.exists(path) else 0
                r["def"] = root + path[len(base):] if path.startswith(base + "/") else path
                # The trait or type a member belongs to.
                parts = [x for x in re.split(r"::", re.sub(r"<[^<>]*>", "", re.sub(r"<[^<>]*>", "", re.sub(r"<[^<>]*>", "", full)))) if x]
                if kind == "Mod": r["of"] = "mod"
                if kind.startswith("Assoc") and len(parts) > 1: r["of"] = re.sub(r"\W.*", "", parts[-2])
            yield r
    finally:
        if not opt.get("dump"): shutil.rmtree(top, ignore_errors=True)


def names_java(root, files, opt):
    only = opt.get("only", "")
    all_srcs = [p for p in sources("java", root, only) if os.path.basename(p) != "module-info.java" and "/src/testFixtures/" not in p]
    cp = open(opt["classpath"]).read().strip() if opt.get("classpath") else ""
    rel = opt.get("release") or "21"
    with tempfile.NamedTemporaryFile("w", delete=False) as pick_f:
        for p in files:
            if os.path.basename(p) != "module-info.java":
                pick_f.write(os.path.join(root, p) + "\n")
        pick_path = pick_f.name
    try:
        cmd = [
            "java", "-Xmx3g",
            "--add-exports=jdk.compiler/com.sun.source.util=ALL-UNNAMED",
            "--add-exports=jdk.compiler/com.sun.tools.javac.tree=ALL-UNNAMED",
            "--add-exports=jdk.compiler/com.sun.tools.javac.code=ALL-UNNAMED",
            "--add-exports=jdk.compiler/com.sun.tools.javac.util=ALL-UNNAMED",
            os.path.join(HERE, "java/Names.java"), rel, cp, pick_path,
        ]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        p.stdin.write("\n".join(os.path.join(root, s) for s in all_srcs) + "\n")
        p.stdin.close()
        for l in p.stdout:
            l = l.strip()
            if l: yield json.loads(l)
        rc = p.wait()
        if rc != 0: sys.exit("Names.java exited %d" % rc)
    finally:
        if os.path.exists(pick_path): os.unlink(pick_path)


class Broken(Exception):
    """The language server failed inside; what it says afterwards is worth nothing."""


class Lsp:
    """A language server on stdin and stdout, asked one thing at a time."""
    def __init__(self, cmd, root):
        self.p, self.n = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL), 0
        self.ask("initialize", {"processId": os.getpid(), "rootUri": "file://" + root, "workspaceFolders": [{"uri": "file://" + root, "name": "r"}],
            "capabilities": {"workspace": {"configuration": True}, "textDocument": {"hover": {"contentFormat": ["plaintext"]}, "definition": {"linkSupport": False}}}})
        self.send({"method": "initialized", "params": {}})

    def send(self, m):
        b = json.dumps({**m, "jsonrpc": "2.0"}).encode()
        self.p.stdin.write(b"Content-Length: %d\r\n\r\n" % len(b) + b); self.p.stdin.flush()

    def ask(self, method, params):
        self.n += 1
        self.send({"id": self.n, "method": method, "params": params})
        while True:
            size = 0
            while l := self.p.stdout.readline().strip():
                if l.lower().startswith(b"content-length"): size = int(l.split(b":")[1])
            if not size: sys.exit("the language server ended")
            m = json.loads(self.p.stdout.read(size))
            if "method" in m and "id" in m:
                own = {"analysis": {"diagnosticMode": "openFilesOnly", "autoSearchPaths": True}}
                self.send({"id": m["id"], "result": [own for _ in m["params"]["items"]] if m["method"] == "workspace/configuration" else None})
            elif m.get("id") == self.n:
                if "error" in m: raise Broken(m["error"].get("message", ""))
                return m.get("result")


def aliases(paths):
    """Names of type aliases: a hover shows the name where we show what it stands for."""
    out = set()
    for p in paths:
        for m in re.finditer(r'^\s*(?:type (\w+)|(\w+): (?:\w+\.)?TypeAlias\b|(\w+) *= *(?:"?(?:\w+\.)?(?:Union|Callable|Literal|Optional)\[|[\w.\[\]]+ \| ))', read(p), re.M): out.add(m[1] or m[2] or m[3])
    return out


def names_python(root, files, opt):
    import io, keyword, tokenize
    exe = shutil.which("pyright-langserver") or os.path.expanduser("~/.local/bin/pyright-langserver")
    start = lambda: Lsp([exe, "--stdio"], root)
    asked, failed = 0, 0
    lsp, stubs, alias = start(), None, aliases(os.path.join(root, f) for f in sources("python", root, opt.get("only", "")))
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, encoding="utf-8", newline="") as h: text = h.read()
            toks = list(tokenize.generate_tokens(io.StringIO(text).readline))
        except (SyntaxError, UnicodeDecodeError, tokenize.TokenError): continue
        doc = {"uri": "file://" + path}
        opened = {"method": "textDocument/didOpen", "params": {"textDocument": {**doc, "languageId": "python", "version": 1, "text": text}}}
        lsp.send(opened)
        lines = text.split("\n")
        starts = [0]
        for l in lines: starts.append(starts[-1] + len(l.encode()) + 1)
        for t in toks:
            if t.type != tokenize.NAME or keyword.iskeyword(t.string): continue
            row, col = t.start
            before = lines[row - 1][:col]
            q = {"textDocument": doc, "position": {"line": row - 1, "character": len(before.encode("utf-16-le")) // 2}}
            defs, hover, asked = [], None, asked + 1
            for again in range(2):
                try:
                    defs, hover = lsp.ask("textDocument/definition", q) or [], lsp.ask("textDocument/hover", q)
                    break
                except Broken:
                    # pyright 1.1.414 loses its way after some files and answers nothing from then on.
                    lsp.p.kill(); lsp = start(); lsp.send(opened)
            else: failed += 1
            if isinstance(defs, dict): defs = [defs]
            where = [(d["uri"][7:], d["range"]["start"]["line"] + 1) for d in defs]
            if stubs is None:
                home = next((p.split("/stdlib/")[0] for p, _ in where if "/typeshed-fallback/stdlib/" in p), None)
                if home: stubs = True; alias |= aliases(os.path.join(b, n) for b, _, ns in os.walk(home + "/stdlib") for n in ns if n.endswith(".pyi"))
            own = [w for w in where if w[0].startswith(root + "/")]
            m = re.match(r"\((?:variable|parameter|constant|property)\) \w+: (.*)", hover["contents"]["value"] if hover else "", re.S)
            ty = re.sub(r"\s+", " ", m[1].split("\n\n")[0]) if m else ""
            # What it does not know itself, or tells by an alias, says nothing about us.
            if plain("python", ty) in ("", "Unknown") or ty.startswith("Module(") or alias & set(re.findall(r"\w+", ty)): ty = ""
            d, line = (own or where or [("?", 0)])[0]
            out = {"file": f, "at": starts[row - 1] + len(before.encode()), "name": t.string, "def": d, "line": line if own else 0, "type": ty}
            if len(own) > 1: out["of"] = sorted({n for p, n in own if p == d})
            yield out
        lsp.send({"method": "textDocument/didClose", "params": {"textDocument": doc}})
    lsp.p.kill()
    print("%d names asked, %d without an answer" % (asked, failed), file=sys.stderr)


# Each yields {"file", "at" (byte offset), "name", "def" (path), "line", "type"}; no "def" for what is built in.
NAMES = {"go": names_go, "rust": names_rust, "java": names_java, "python": names_python}


def place(p, root):
    """A file as both sides write it: from the root, or the last parts of a library's path."""
    if p.startswith(root + "/"): return p[len(root) + 1:]
    return "/" + "/".join(p.split("/")[-2:])


def record_names(lang, repo, opt):
    # On the checkout itself: nothing is changed.
    repo = os.path.realpath(repo)
    files = sources(lang, repo, opt.get("only", ""))
    if lang == "java":
        files = [p for p in files if os.path.basename(p) != "module-info.java" and "/src/testFixtures/" not in p]
    rnd = random.Random(int(opt.get("seed", 1)))
    pick = set(rnd.sample(files, min(len(files), int(opt.get("files", 150)))))
    out, types = collections.defaultdict(list), {}
    for r in NAMES[lang](repo, sorted(pick), opt):
        f = place(r["file"] if r["file"].startswith("/") else repo + "/" + r["file"], repo)
        if f not in pick: continue
        d = r.get("def", "")
        t = r.get("type", "")
        d_out = d if d == "?" or d.startswith(("package ", "class ")) else place(d, repo) if d else ""
        out[f].append([r["at"], r["name"], d_out, r.get("line", 0), types.setdefault(t, len(types))] + ([r["of"]] if r.get("of") else []))
    git = lambda *c: run(["git", *c], repo)[0].strip()
    snap = {"lang": lang, "url": git("remote", "get-url", "origin"), "commit": git("rev-parse", "HEAD"), "edits": [], "types": list(types), "names": {f: sorted(v) for f, v in sorted(out.items())}}
    name = "names-%s-%s%s-%s.json.gz" % (lang, os.path.basename(repo), "-" + re.sub(r"\W+", "_", opt["only"].strip("/")) if opt.get("only") else "", opt.get("seed", 1))
    path = os.path.join(HERE, "snapshots", name)
    with open(path, "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as z: z.write(json.dumps(snap, separators=(",", ":")).encode())
    rows = [r for v in out.values() for r in v]
    print("%s: %d names in %d files, %d with a definition, %d with a type, %d bytes" % (name, len(rows), len(out), sum(r[2] != "?" for r in rows), sum(r[4] != types.get("") for r in rows), os.path.getsize(path)))


def _rust_strip_for(s):
    out, i = [], 0
    while i < len(s):
        if s.startswith("for<", i) and (i == 0 or not (s[i - 1].isalnum() or s[i - 1] == "_")):
            j, d = i + 4, 1
            while j < len(s) and d > 0:
                if s[j] == "<": d += 1
                elif s[j] == ">": d -= 1
                j += 1
            if j < len(s) and s[j] == " ": j += 1
            i = j
        else:
            out.append(s[i]); i += 1
    return "".join(out)


def _rust_strip_closures(s):
    out, i = [], 0
    while i < len(s):
        if s.startswith("closure fn(", i) and (i == 0 or not (s[i - 1].isalnum() or s[i - 1] == "_")):
            j, d = i + 11, 1
            while j < len(s) and d > 0:
                if s[j] == "(": d += 1
                elif s[j] == ")": d -= 1
                j += 1
            k = j
            while k < len(s) and s[k].isspace(): k += 1
            if s.startswith("->", k):
                j, d = k + 2, 0
                while j < len(s):
                    if s.startswith("->", j): j += 2; continue
                    ch = s[j]
                    if ch in "([{<": d += 1
                    elif ch in ")]}>":
                        if d == 0: break
                        d -= 1
                    elif ch in ",;" and d == 0: break
                    j += 1
            out.append("closure"); i = j
        else:
            out.append(s[i]); i += 1
    return "".join(out)


def _rust_strip_futures(s, anywhere=False):
    out, i, fn_stack, d = [], 0, [], 0
    while i < len(s):
        if s.startswith("fn(", i) and (i == 0 or not (s[i - 1].isalnum() or s[i - 1] == "_")):
            fn_stack.append(d); out.append("fn("); d += 1; i += 3; continue
        if (anywhere or fn_stack) and s.startswith("impl Future<", i) and (i == 0 or not (s[i - 1].isalnum() or s[i - 1] == "_")):
            j, fd = i + 12, 1
            while j < len(s) and fd > 0:
                if s[j] == "<": fd += 1
                elif s[j] == ">": fd -= 1
                j += 1
            out.append("async"); i = j; continue
        ch = s[i]
        if ch == "(": d += 1
        elif ch == ")":
            d = max(0, d - 1)
            if fn_stack and d == fn_stack[-1]: fn_stack.pop()
        out.append(ch); i += 1
    return "".join(out)


def _rust_strip_owners(s):
    """`a::<impl Tr for X>::f::Field` and `<X as Tr>::f::Field`, an item in a method's body, as `f::Field`. `<X as Tr>::Out` stays."""
    out, i = [], 0
    while i < len(s):
        if s[i] == "<" and (i == 0 or not s[i - 1].isalnum() and s[i - 1] != "_"):
            j, d = i + 1, 1
            while j < len(s) and d > 0:
                if s.startswith("->", j): j += 2; continue
                d += (s[j] == "<") - (s[j] == ">"); j += 1
            if s.startswith("::", j) and (s.startswith("<impl ", i) or re.match(r"::\w+::\w", s[j:])): i = j + 2; continue
        # `Collector::<'db>::run::State`: the same in a type's own impl.
        if s.startswith("::<", i):
            j, d = i + 3, 1
            while j < len(s) and d > 0:
                if s.startswith("->", j): j += 2; continue
                d += (s[j] == "<") - (s[j] == ">"); j += 1
            m = re.match(r"(?:::\w+)+::(?=\w)", s[j:])
            if m:
                while out and (out[-1].isalnum() or out[-1] in "_:"): out.pop()
                i = j + m.end(); continue
        out.append(s[i]); i += 1
    return "".join(out)


def _rust_item_names(s):
    """`fn(i32) -> Option<i32> {Option::<i32>::Some}` with the item by its own name: `{Some}`. What it takes and gives stays."""
    out, i = [], 0
    while i < len(s):
        if s[i] != "{" or s.startswith(("{closure", "{async"), i): out.append(s[i]); i += 1; continue
        j, d = i + 1, 1
        while j < len(s) and d > 0: d += (s[j] == "{") - (s[j] == "}"); j += 1
        if d: out.append(s[i:]); break
        inner, name, d, k = s[i + 1:j - 1], "", 0, 0
        while k < len(inner):
            if inner.startswith("->", k): k += 2; continue
            d += (inner[k] == "<") - (inner[k] == ">")
            if d == 0 and inner[k] != ">": name += inner[k]
            k += 1
        name = name.rstrip(": ").rsplit("::", 1)[-1].strip()
        out.append("{%s}" % name if re.fullmatch(r"(r#)?\w+", name) else s[i:j]); i = j
    return "".join(out)


def _rust_dyn_parens(s):
    """`Box<(dyn A + B)>` is `Box<dyn A + B>`; a tuple of one has a comma."""
    at = s.find("(dyn ")
    while at >= 0:
        j, d, sep = at + 1, 1, False
        while j < len(s) and d > 0:
            if s[j] == ">" and s[j - 1] == "-": j += 1; continue
            d += (s[j] in "([<") - (s[j] in ")]>"); sep |= d == 1 and s[j] == ","; j += 1
        # Not the arguments of a function.
        if d == 0 and not sep and not (at and (s[at - 1].isalnum() or s[at - 1] == "_")): s = s[:at] + s[at + 1:j - 1] + s[j:]; at -= 1
        at = s.find("(dyn ", at + 1)
    return s


def plain(lang, t, collapse_async=False):
    """A type as both sides write it: no package paths, no spaces, one spelling for each thing."""
    if lang == "python": return plain_python(t)
    if lang == "java":
        t = re.sub(r"@[\w.]+(?:\([^)]*\))?\s*", "", t)
        t = re.sub(r"capture#\d+ of ", "capture of ", t)
        t = re.sub(r"\.\s+", ".", t)
    if lang == "rust":
        t = _rust_item_names(t)
        t = _rust_strip_owners(re.sub(r"\{closure#\d+\}::", "", t))
    t = re.sub(r"\b(?:\w+(?:\.|::))+(?=\w)", "", t)
    if lang == "rust":
        t = _rust_strip_for(t)
        t = re.sub(r"\{closure@[^}]*\}", "closure", re.sub(r"\{async block@[^}]*\}", "async", t))
        t = _rust_strip_futures(_rust_strip_closures(t), collapse_async)
        t = re.sub(r"\+\s*'(?:\w+|\{[^}]*\})\s*", "", t)
        t = re.sub(r"'(?:\w+|\{[^}]*\})\s*", "", t)
        t = _rust_dyn_parens(t)
        t = re.sub(r"\s*\{[^{}]*\}$", "", t)
        t = re.sub(r",\s*(?=[,>])", "", re.sub(r"<[\s,]+", "<", t)).replace("<>", "")
    if lang == "go": t = re.sub(r"\binterface ?\{\}", "any", re.sub(r"^untyped ", "", t))
    return re.sub(r"\s+", "", t)


def parts(t, sep):
    """`t` cut at `sep` outside of brackets and quotes."""
    out, depth, quote, cur = [], 0, "", ""
    for ch in t:
        if quote: quote = "" if ch == quote else quote
        elif ch in "'\"": quote = ch
        elif ch in "[(": depth += 1
        elif ch in "])": depth -= 1
        elif ch == sep and depth == 0: out.append(cur.strip()); cur = ""; continue
        cur += ch
    return out + [cur.strip()]


def plain_python(t):
    """Literals as their classes, no defaults, and the members of a union in one order."""
    def literal(m):
        kind = lambda a: "bytes" if re.match(r"b['\"]", a) else "str" if a[0] in "'\"" else "bool" if a in ("True", "False") else "int" if re.match(r"-?\d", a) else a.split(".")[0]
        return " | ".join(sorted({kind(a) for a in parts(m[1], ",") if a}))
    def ordered(t):
        out = set()
        for p in parts(t, "|"):
            m = re.match(r"^([\w.]*)\[(.*)\]$", p, re.S)
            if m: p = m[1] + "[" + ", ".join(ordered(a) for a in parts(m[2], ",")) + "]"
            elif p.startswith("((") and p.endswith(")"): p = p[1:-1]
            out.add(p)
        # What else it may be is unknown: the rest is what there is to compare.
        return " | ".join(sorted(out - {"Unknown", "Unbound"}) or ["Unknown"])
    t = re.sub(r"Literal\[((?:'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\"|[^\]\[])*)\]", literal, t.strip())
    t = re.sub(r" = (?:\"[^\"]*\"|'[^']*'|[^,()]|\([^)]*\))+", "", t)
    # `?` is how the server says that it does not know a part.
    t = t.replace("?", "Unknown")
    for a, b in ((r"\bLiteralString\b", "str"), (r"\bAny\b", "Unknown"), (r"@[\w.]+", ""), (r"\*(?=\w)", ""), (r"\bCoroutineType\b", "Coroutine"), (r"\bNoReturn\b", "Never")): t = re.sub(a, b, t)
    # `typing.List[int]` is `list[int]`, whatever name it was written by.
    t = re.sub(r"\b(List|Dict|Set|Tuple|Type)\[", lambda m: m[0].lower(), t)
    t = re.sub(r"\b(FrozenSet|DefaultDict|Deque)\[", lambda m: m[0].lower(), t)
    # A parameter without a type is told as `a` here and as `a: Unknown` there.
    t = re.sub(r"(\w): Unknown\b", r"\1", re.sub(r"\bSelf\[[^\]]*\]", "Self", t))
    return re.sub(r"\btype\[Unknown\]", "type", re.sub(r"\s+", "", ordered(t)))


def renamed(repo, file, want, told={}):
    """`want` with each name replaced that `file` gives a class by a plain `name = Class`, or that the
    files of the same top directory give one and the same class."""
    if repo not in told:
        told[repo] = {}
        for p in sources("python", repo, ""):
            named = told[repo][p] = collections.defaultdict(set)
            with open(os.path.join(repo, p), encoding="utf-8", errors="replace") as h:
                for n, c in re.findall(r"^[ \t]*(\w+) = (?:\w+\.)*([A-Z]\w*)[ \t]*(?:#.*)?$", h.read(), re.M):
                    if n != c and c not in ("None", "True", "False"): named[n].add(c)
    out = set()
    for n in set(re.findall(r"\w+", want)):
        cs = told[repo].get(file, {}).get(n, ())
        if not cs:
            cs = set().union(*(m[n] for p, m in told[repo].items() if n in m and p.split("/")[0] == file.split("/")[0]))
            if len(cs) > 1: continue
        for c in cs: out.add(plain_python(re.sub(r"\b%s\b" % n, c, want).replace("|", " | ")))
    return out


def heads(t):
    """The parts of a union without what they hold: `dict[string, list[int] | None] | int` is dict and int."""
    while "[" in t:
        u = re.sub(r"\[[^][]*\]", "", t)
        if u == t: break
        t = u
    return t.split(" | ")


def in_impl(text, at, trait):
    """Whether `at` lies in an implementation of `trait`: rustc names the trait's declaration, we
    show what the receiver runs."""
    a = max(text.rfind(b"\nimpl", 0, at), text.rfind(b" impl", 0, at))
    head = text[a:a + 600].split(b"{")[0].decode("utf8", "replace")
    return a >= 0 and re.search(r"\b" + trait + r"\b[^{]*\bfor\b", head) is not None


def run_timed(cmd, env):
    import time
    with tempfile.TemporaryFile("w+") as out_f, tempfile.TemporaryFile("w+") as err_f:
        t0 = time.perf_counter()
        p = subprocess.Popen(cmd, stdout=out_f, stderr=err_f, env=env)
        _, status, ru = os.wait4(p.pid, 0)
        elapsed = time.perf_counter() - t0
        p.returncode = os.waitstatus_to_exitcode(status)
        # macOS reports bytes. Linux reports KiB.
        rss_mib = ru.ru_maxrss / (1024.0 ** (2 if sys.platform == "darwin" else 1))
        out_f.seek(0)
        err_f.seek(0)
        return out_f.read(), err_f.read(), p.returncode, elapsed, rss_mib


# Snapshots taken with another library than the released one, by the toolchain that has it. These four
# were recorded with a Rust 1.100.0 whose core/src/iter/traits/iterator.rs is that of rust-lang/rust commit
# 31922ed41: all 1649 rows that lead into the file fit it, and lie up to 14 lines further on in the release.
# `1.100.0-parity` is the library of 1.100.0 with that one file; its sources are all that is needed.
RUSTUP = os.path.expanduser("~/.cache/langserve-tools/rustup")
RUST_LIBRARY = {"names-rust-%s-1.json.gz" % s: "1.100.0-parity" for s in ("clap", "ripgrep", "serde", "tokio")}


def library_of(name):
    """What to set for the server to read the library that snapshot `name` was recorded with."""
    tc = RUST_LIBRARY.get(name)
    if not tc: return {}
    if os.path.isdir(os.path.join(RUSTUP, "toolchains", tc, "lib/rustlib/src/rust/library")): return {"RUSTUP_HOME": RUSTUP, "RUSTUP_TOOLCHAIN": tc}
    print("%s: recorded with the library %s, which is not in %s: definitions in iterator.rs will differ" % (name, tc, RUSTUP))
    return {}


def compare_names(tool, name, snap, oss, loud, everything):
    repo = os.path.realpath(os.path.join(oss, snap.get("dir") or os.path.basename(snap["url"]).removesuffix(".git")))
    if run(["git", "rev-parse", "HEAD"], repo)[0].strip() != snap["commit"]: print("%s needs %s at %s" % (name, repo, snap["commit"][:10])); return
    with tempfile.NamedTemporaryFile("w") as f:
        f.write("\n".join(repo + "/" + p for p in snap["names"])); f.flush()
        stdout, stderr, rc, elapsed, rss_mb = run_timed([tool, "trace", "@" + f.name, "--root", repo, "--mode", "source"], {**os.environ, **library_of(name), "LANGSERVE_NO_CACHE": "1"})
    if rc not in (0, 1): print("%s exit %d %s" % (name, rc, stderr[-200:])); return
    ours, texts = {}, {}
    def line(p, at):
        if p not in texts:
            try: texts[p] = open(p, "rb").read()
            except OSError: texts[p] = b""
        return texts[p].count(b"\n", 0, at) + 1
    for l in stdout.splitlines():
        c = l.split("\t")
        if len(c) == 6: ours[place(c[0] if c[0][0] == "/" else repo + "/" + c[0], repo), int(c[1])] = c
    defs, tys, show, left, bare_or_fn = collections.Counter(), collections.Counter(), collections.defaultdict(list), 0, 0
    for f, rows in snap["names"].items():
        for at, word, d, n, t, *of in rows:
            want, c = snap["types"][t], ours.get((f, at))
            path = c[3] if c else ""
            # Bazel tells where functions come from, and nothing about other names.
            if d == "" and snap["lang"] == "starlark": k = ""
            elif d == "?": k = ""
            elif snap["lang"] == "python" and n == 0:
                # They go to a stub and we to the source: the same module is as close as it gets,
                # and another one may be where the stub's name really lives.
                stem = lambda p: re.sub(r"(/__init__)?\.pyi?$", "", p).rsplit("/", 1)[-1]
                k = "unknown" if not path else "same" if "langserve:" in path or stem(path) == stem(d) else ""
            elif d == "": k = "same" if "/" not in path or "langserve:" in path else "different"
            elif d.startswith("package "): d = re.sub(r"/v\d+$", "", d); k = "unknown" if not path else "same" if d[8:].rsplit("/", 1)[-1].split(".")[0] in path or d[8:] in path else "different"
            elif d.startswith("class "):
                want_cls = d[6:]
                k = "unknown" if not path else "same" if path.endswith("/" + want_cls + ".java") or path == want_cls + ".java" else "different"
            elif not path: k = "unknown"
            else:
                p = path if path[0] == "/" else os.path.join(repo, path)
                k = "same" if place(p, repo) == d and (n == 0 or line(p, int(c[4])) in (of[0] if of and snap["lang"] == "python" else [n])) or snap["lang"] != "python" and (of == ["mod"] and re.search(r"/%s(/mod)?\.rs$" % word, p) or of and line(p, 0) and in_impl(texts[p], int(c[4]), of[0])) else "different"
            if k: defs[k] += 1
            at_ = "%s:%d %s" % (f, line(repo + "/" + f, at), word)
            if k not in ("", "same"): show["definition " + k].append("%s  want %s:%d  got %s" % (at_, d, n, path and "%s:%d" % (path.replace(repo + "/", ""), line(path if path[0] == "/" else os.path.join(repo, path), int(c[4])))))
            if want in ("", "invalid type"): continue
            have = c[5] if c else ""
            same = snap["lang"] == "starlark" and set(want.split("|")) <= set(heads(have)) or plain(snap["lang"], have) == plain(snap["lang"], want)
            if not same and snap["lang"] == "rust" and "{async block@" in want:
                same = plain("rust", have, True) == plain("rust", want, True)
            # pyright names what `response_class = HTTPResponse` makes by the left name, we by the class.
            if not same and snap["lang"] == "python" and have not in ("", "?"): same = plain("python", have) in renamed(repo, f, plain("python", want))
            k = "unknown" if have in ("", "?", "_") else "same" if same else "different"
            # A Go type with a part that is not known (`*?` for want of a module) claims nothing wrong
            # as long as the rest is right.
            if k == "different" and snap["lang"] == "go" and "?" in have and re.fullmatch(".+".join(re.escape(x) for x in plain("go", have).split("?")), plain("go", want)): k = "unknown"
            # Where pyright itself does not know a part, a difference tells nothing.
            if k != "same" and snap["lang"] == "python" and "Unknown" in plain("python", want): left += 1; continue
            if k == "different" and snap["lang"] == "rust":
                ph, pw = plain("rust", have), plain("rust", want)
                if ph.isidentifier() and pw.startswith(ph + "<") or re.sub(r"\{[^{}]*\}", "", pw) == re.sub(r"\{[^{}]*\}", "", ph): bare_or_fn += 1
            tys[k] += 1
            if k != "same": show["type " + k].append("%s  want %s  got %s" % (at_, want[:110], have[:110]))
    share = lambda c: "same %6.2f%%  unknown %6.2f%%  different %6.2f%%" % tuple(100 * c[k] / max(1, sum(c.values())) for k in ("same", "unknown", "different"))
    print("%s: %d names  (%.2fs, %.1f MiB RSS)\n    definitions  %s\n    types        %s" % (name.replace(".json.gz", ""), sum(defs.values()), elapsed, rss_mb, share(defs), share(tys)) + ("  (%d left out: partly unknown to pyright)" % left if left else "") + ("  (%d bare generic / fn item)" % bare_or_fn if bare_or_fn else ""))
    rnd = random.Random(1)
    if loud:
        for k, v in sorted(show.items()):
            for l in v if everything else rnd.sample(v, min(len(v), 20)): print("  %s: %s" % (k, l))


def load(p):
    if not os.path.exists(p): p = os.path.join(HERE, "snapshots", p)
    return json.loads(gzip.open(p).read())


def tree(snap, oss, dst):
    repo = os.path.join(oss, os.path.basename(snap["url"]).removesuffix(".git"))
    if not os.path.isdir(repo): return "no checkout: git clone %s %s" % (snap["url"], repo)
    head = run(["git", "rev-parse", "HEAD"], repo)[0].strip()
    if head != snap["commit"]: return "%s is at %s, the snapshot needs %s" % (repo, head[:10], snap["commit"][:10])
    copy(repo, dst)
    apply(dst, snap["edits"])


# What a message is about, for counting.
def kind_of(m):
    m = re.sub(r"^(pyright|ty|zuban|pyrefly): ", "", m)
    c = re.match(r"E\d{4}|[a-z]+(?:\.[a-z]+)+(?=: )", m)
    if c and c[0][0] != "E": return c[0]
    m = re.sub(r"\"[^\"]*\"|`[^`]*`|'[^']*'|\([^)]*\)|\[[^\]]*\]", "_", m)
    m = re.sub(r"\b[\w./*]*[./*\d][\w./*]*\b", "_", m)
    return re.sub(r"\s+", " ", m)[:64].strip()


def compare(tool, names, oss, loud, everything):
    print("%-44s%18s%9s%10s" % ("", "errors caught", "false", "seconds"))
    for name in names:
        snap = load(name)
        if "names" in snap: compare_names(tool, os.path.basename(name), snap, oss, loud, everything); continue
        top = tempfile.mkdtemp(prefix="parity-")
        root = os.path.join(os.path.realpath(top), "p")
        try:
            why = tree(snap, oss, root)
            if why: print("%-44s%s" % (os.path.basename(name)[:-8], why)); continue
            import time
            t = time.time()
            r = subprocess.run([tool, "check", "--root", root, "--mode", "source"], capture_output=True, text=True, env={**os.environ, "LANGSERVE_NO_CACHE": "1"})
            t = time.time() - t
            if r.returncode not in (0, 1): print("%-44sexit %d %s" % (name, r.returncode, r.stderr[-200:])); continue
            checked, want, unsure = set(snap["checked"]), {}, set()
            for f, v in snap["errors"].items():
                for l, m in v.items():
                    if m == ["?"]: unsure.add((f, int(l)))
                    elif f in checked: want[f, int(l)] = m[0]
            got = {}
            for l in r.stdout.splitlines():
                m = re.match(r"\s*(\S.*?):(\d+):(\d+): error: (.*)", l)
                if m:
                    p = m[1].replace(root + "/", "")
                    if p in checked and (p, int(m[2])) not in unsure: got[p, int(m[2])] = m[4]
            # What only follows from a file the compiler cannot read, and what it says nothing about.
            after = {(f, int(l)): m[0] for f, v in snap.get("after", {}).items() for l, m in v.items()}
            missed, false = sorted(k for k in want if k not in got), sorted(k for k in got if k not in want and k not in after)
            print("%-44s%8d of %6d%9d%10.1f%s" % (os.path.basename(name).replace(".json.gz", ""), len(want) - len(missed), len(want), len(false), t, "   follow-on %d of %d" % (sum(k in got for k in after), len(after)) if after else ""))
            if not loud: continue
            made = {(e["file"], e["line"]): e for e in snap["edits"]}
            total, hit = collections.Counter(), collections.Counter()
            for k, m in want.items(): total[kind_of(m)] += 1; hit[kind_of(m)] += k in got
            for k, n in total.most_common(None if everything else 25): print("    %4d of %4d  %s" % (hit[k], n, k))
            rnd = random.Random(1)
            some = lambda ks: ks if everything else sorted(rnd.sample(ks, min(len(ks), 15)))
            row = lambda k: read(os.path.join(root, k[0])).split("\n")[k[1] - 1].strip()[:140]
            for k in some(false): print("  FALSE  %s:%d %s\n           %s" % (*k, got[k][:160], row(k)))
            for k in some(missed): print("  missed %s:%d %s%s\n           %s" % (*k, want[k][:160], "  (was: %s)" % made[k]["old"].strip()[:100] if k in made else "", row(k)))
        finally:
            shutil.rmtree(top, ignore_errors=True)


def main(args):
    flags, opt, rest = set(), {}, []
    it = iter(args)
    for a in it:
        if a in ("-v", "-m"): flags.add(a)
        elif a.startswith("--"): opt[a[2:]] = next(it)
        else: rest.append(a)
    oss = opt.get("oss") or os.environ.get("LANGSERVE_OSS") or "/home/user/oss"
    if rest[:1] == ["record"] and len(rest) == 3: record(rest[1], rest[2], opt)
    elif rest[:1] == ["names"] and len(rest) == 3: record_names(rest[1], rest[2], opt)
    elif rest[:1] == ["compare"] and len(rest) > 1:
        names = rest[2:] or sorted(n for n in os.listdir(os.path.join(HERE, "snapshots")) if n.endswith(".gz"))
        compare(os.path.abspath(rest[1]), names, oss, bool(flags), "-m" in flags)
    elif rest[:1] == ["show"] and len(rest) == 3: sys.exit(tree(load(rest[1]), oss, rest[2]))
    else: sys.exit(__doc__)


main(sys.argv[1:])
