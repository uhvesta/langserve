#!/usr/bin/env python3
"""Checks every case against CPython and four type checkers (majority of three).

Usage: verify.py [case ...]
Tools are found through $ZUBAN, $TY, $PYREFLY, $PYRIGHT, else on PATH.
Syntax and scoping errors: compile(). Other errors: zuban, ty, pyrefly, pyright,
at least three must report an ERROR line and at most one a silent line.
`#^ type:` is confirmed with reveal_type, `#^ def:` with the four language servers.
"""
import concurrent.futures as cf
import json, os, re, select, shutil, subprocess, sys, tempfile, time, warnings

HERE = os.path.dirname(os.path.abspath(__file__))
PYVER = "3.13"
NAMES = ["zuban", "ty", "pyrefly", "pyright"]
BIN = {n: os.environ.get(n.upper()) or shutil.which(n) for n in NAMES}
PYRIGHT_LS = shutil.which("pyright-langserver") or (
    BIN["pyright"] and BIN["pyright"] + "-langserver")


def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=300)
    return p.stdout + p.stderr


def check(tool, root, files):
    """-> (set of (file, line) errors, {(file, line): revealed type})"""
    errs, types = set(), {}
    if tool == "zuban":
        out = run([BIN[tool], "check", "--python-version", PYVER, "."], root)
        for m in re.finditer(r"^(\S+?):(\d+): (error|note): (.*)$", out, re.M):
            f, n, kind, msg = m.group(1), int(m.group(2)), m.group(3), m.group(4)
            if kind == "error":
                errs.add((f, n))
            elif t := re.match(r'Revealed type is "(.*)"', msg):
                types[f, n] = t.group(1)
    elif tool == "ty":
        out = run([BIN[tool], "check", "--python-version", PYVER,
                   "--output-format", "concise", "."], root)
        for m in re.finditer(r"^(\S+?):(\d+):\d+: (error|info)\[([\w-]+)\] (.*)$", out, re.M):
            f, n = m.group(1), int(m.group(2))
            if m.group(3) == "error":
                errs.add((f, n))
            elif m.group(4) == "revealed-type":
                types[f, n] = m.group(5).split("`")[1]
    elif tool == "pyrefly":
        out = run([BIN[tool], "check", "--python-version", PYVER,
                   "--output-format", "full-text"], root)
        head = None
        for line in out.splitlines():
            if m := re.match(r"\s*(ERROR|WARN|INFO) (.*)", line):
                head = m.group(1), m.group(2)
            elif (m := re.match(r"\s*--> (.*?):(\d+):\d+", line)) and head:
                f, n = os.path.relpath(os.path.join(root, m.group(1)), root), int(m.group(2))
                if head[0] == "ERROR":
                    errs.add((f, n))
                elif t := re.match(r"revealed type: (.*) \[reveal-type\]", head[1]):
                    types[f, n] = t.group(1)
                head = None
    else:
        out = run([BIN[tool], "--pythonversion", PYVER, "--outputjson", *files], root)
        for d in json.loads(out[out.index("{"):])["generalDiagnostics"]:
            f = os.path.relpath(d["file"], root)
            n = d["range"]["start"]["line"] + 1
            if d["severity"] == "error":
                errs.add((f, n))
            elif t := re.match(r'Type of ".*" is "(.*)"$', d["message"], re.S):
                types[f, n] = t.group(1)
    return errs, types


def norm(t, modules):
    t = t.replace('"', "'").replace("builtins.", "").replace("?", "")
    for m in sorted(modules | {"typing"}, key=len, reverse=True):
        t = re.sub(r"(?<![\w.'])%s\." % re.escape(m), "", t)
    t = re.sub(r"\bUnion\[(.*)\]$", lambda m: " | ".join(split(m.group(1), ",")), t)
    t = re.sub(r"\bTuple\[", "tuple[", t)
    return " | ".join(sorted(split(t, "|")))


def split(s, sep):
    out, depth, cur = [], 0, ""
    for c in s:
        depth += (c in "[(") - (c in "])")
        if c == sep and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += c
    return out + [cur.strip()]


# ---- minimal LSP client, only for textDocument/definition
class Lsp:
    def __init__(self, cmd, root):
        self.p = subprocess.Popen(cmd, cwd=root, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.id, self.buf = 0, b""

    def send(self, msg):
        b = json.dumps(dict(jsonrpc="2.0", **msg)).encode()
        self.p.stdin.write(b"Content-Length: %d\r\n\r\n" % len(b) + b)
        self.p.stdin.flush()

    def recv(self, deadline):
        while True:
            if (i := self.buf.find(b"\r\n\r\n")) >= 0:
                n = int(re.search(rb"Content-Length: (\d+)", self.buf[:i]).group(1))
                if len(self.buf) >= i + 4 + n:
                    body, self.buf = self.buf[i + 4:i + 4 + n], self.buf[i + 4 + n:]
                    return json.loads(body)
            if not select.select([self.p.stdout], [], [], max(0, deadline - time.time()))[0]:
                raise TimeoutError
            chunk = os.read(self.p.stdout.fileno(), 65536)
            if not chunk:
                raise EOFError
            self.buf += chunk

    def request(self, method, params):
        self.id += 1
        me = self.id
        self.send(dict(id=me, method=method, params=params))
        deadline = time.time() + 30
        while True:
            m = self.recv(deadline)
            if "method" in m and "id" in m:  # server asks us something
                items = (m.get("params") or {}).get("items")
                self.send(dict(id=m["id"], result=[{}] * len(items) if items else None))
            elif m.get("id") == me:
                return m.get("result")


def definitions(tool, root, queries):
    cmd = {"zuban": [BIN["zuban"], "server"], "ty": [BIN["ty"], "server"],
           "pyrefly": [BIN["pyrefly"], "lsp"], "pyright": [PYRIGHT_LS, "--stdio"]}[tool]
    s = Lsp(cmd, root)
    uri = lambda f: "file://" + os.path.join(root, f)
    res = {}
    try:
        s.request("initialize", {"processId": os.getpid(), "rootUri": "file://" + root,
                                 "capabilities": {},
                                 "workspaceFolders": [{"uri": "file://" + root, "name": "r"}]})
        s.send(dict(method="initialized", params={}))
        opened = set()
        for q in queries:
            f, line, col = q
            if f not in opened:
                opened.add(f)
                s.send(dict(method="textDocument/didOpen", params={"textDocument": {
                    "uri": uri(f), "languageId": "python", "version": 1,
                    "text": open(os.path.join(root, f)).read()}}))
            r = s.request("textDocument/definition",
                          {"textDocument": {"uri": uri(f)},
                           "position": {"line": line - 1, "character": col}})
            r = r if isinstance(r, list) else [r] if r else []
            res[q] = {(os.path.relpath(x.get("uri", x.get("targetUri"))[7:], root),
                       x.get("range", x.get("targetSelectionRange"))["start"]["line"] + 1)
                      for x in r}
    except (TimeoutError, EOFError):
        pass
    finally:
        s.p.kill()
        s.p.wait()
    return res


def verify(case):
    src = os.path.join(HERE, case)
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(os.path.realpath(tmp), "p")
        shutil.copytree(src, root, ignore=shutil.ignore_patterns("__pycache__"))
        files = sorted(os.path.relpath(os.path.join(d, f), root)
                       for d, _, fs in os.walk(root) for f in fs if f.endswith((".py", ".pyi")))
        text = {f: open(os.path.join(root, f)).read().split("\n") for f in files}
        want, types, defs = set(), {}, {}
        for f, lines in text.items():
            for i, l in enumerate(lines):
                if re.search(r"# ERROR\b", l):
                    want.add((f, i + 1))
                if m := re.match(r"(\s*)#( *)\^ (type|def): (.*)$", l):
                    col = len(m.group(1)) + 1 + len(m.group(2))
                    if m.group(3) == "def":
                        t = m.group(4).strip()
                        tf, _, tl = t.rpartition(":")
                        tf = os.path.normpath(os.path.join(os.path.dirname(f), tf)) if tf else f
                        defs[f, i, col] = (tf, int(tl))
                    else:
                        types[f, i + 1] = (col, m.group(4).strip())
        if not lines_ok(text):
            problems.append("first line of a file is not a comment")

        syntax = set()
        for f in files:
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    compile("\n".join(text[f]), f, "exec", dont_inherit=True)
            except SyntaxError as e:
                syntax.add((f, e.lineno))
        if syntax:
            for x in sorted(syntax ^ want):
                problems.append(f"syntax: {x} {'unmarked' if x in syntax else 'marked but compiles'}")
            if types or defs:
                problems.append("markers in a syntax error project")
            return case, problems

        # reveal_type replaces the marker comment, so line numbers stay.
        probe = {}
        for (f, ln), (col, _) in types.items():
            prev = text[f][ln - 2]
            m = re.compile(r"[A-Za-z_]\w*").match(prev, col)
            if not m or (col and (prev[col - 1].isalnum() or prev[col - 1] == "_")):
                problems.append(f"{f}:{ln}: no name above caret")
                continue
            start = col
            while start and (pm := re.search(r"[A-Za-z_]\w*\.$", prev[:start])):
                start = pm.start()
            expr = prev[start:m.end()]
            indent = prev[:len(prev) - len(prev.lstrip())]
            if prev.split("#")[0].rstrip().endswith(":"):
                nxt = next((x for x in text[f][ln:] if x.strip() and not x.lstrip().startswith("#")), "")
                indent = nxt[:len(nxt) - len(nxt.lstrip())]
            probe[f, ln] = f"{indent}reveal_type({expr})"

        open(os.path.join(root, "pyrefly.toml"), "w").write(f'python-version = "{PYVER}"\n')
        with cf.ThreadPoolExecutor(4) as ex:
            plain = dict(zip(NAMES, ex.map(lambda t: check(t, root, files)[0], NAMES)))
        for f in files:
            for i in range(1, len(text[f]) + 1):
                who = [t for t in NAMES if (f, i) in plain[t]]
                if (f, i) in want and len(who) < 3:
                    problems.append(f"{f}:{i}: ERROR only from {who}")
                elif (f, i) not in want and len(who) > 1:
                    problems.append(f"{f}:{i}: silent line reported by {who}")

        if probe:
            for f in files:
                new = [probe.get((f, i + 1), l) for i, l in enumerate(text[f])]
                open(os.path.join(root, f), "w").write("\n".join(new))
            with cf.ThreadPoolExecutor(4) as ex:
                got = dict(zip(NAMES, ex.map(lambda t: check(t, root, files)[1], NAMES)))
            mods = {f.rsplit(".", 1)[0].replace("/", ".") for f in files}
            mods |= {m[:-9] for m in mods if m.endswith(".__init__")}
            for (f, ln) in probe:
                exp = norm(types[f, ln][1], mods)
                seen = {t: norm(got[t].get((f, ln), "-"), mods) for t in NAMES}
                if sum(v == exp for v in seen.values()) < 3:
                    problems.append(f"{f}:{ln}: type {types[f, ln][1]!r}, got {seen}")
            for f in files:
                open(os.path.join(root, f), "w").write("\n".join(text[f]))

        if defs:
            qs = [(f, ln, col) for (f, ln, col) in defs]
            with cf.ThreadPoolExecutor(4) as ex:
                got = dict(zip(NAMES, ex.map(lambda t: definitions(t, root, qs), NAMES)))
            for q, exp in defs.items():
                seen = {t: got[t].get(q, set()) for t in NAMES}
                if sum(v == {exp} for v in seen.values()) < 3:
                    problems.append(f"{q[0]}:{q[1]}: def {exp}, got {seen}")
    return case, problems


def lines_ok(text):
    return all(not any(l) or l[0].startswith("#") for f, l in text.items())


def main():
    cases = sys.argv[1:] or sorted(d for d in os.listdir(HERE)
                                   if os.path.isdir(os.path.join(HERE, d)) and d != "__pycache__")
    missing = [n for n in NAMES if not BIN[n]]
    if missing:
        sys.exit(f"missing tools: {missing}")
    bad = 0
    for c in cases:
        name, problems = verify(os.path.basename(c.rstrip("/")))
        if problems:
            bad += 1
            print(name)
            for p in problems:
                print("   ", p)
            sys.stdout.flush()
    print(f"{len(cases) - bad}/{len(cases)} cases pass")
    sys.exit(bad != 0)


if __name__ == "__main__":
    main()
