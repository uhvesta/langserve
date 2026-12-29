"""Results kept on disk must never be used once anything they rest on is different.

    python3 tests/kept.py build/langserve [OTHER-BUILD]

Small projects in every language, each with something that changes between two runs of `check`: a file,
a build file, a library, a setting, a variable of the environment, the program itself. After each change
`check` with what is kept must say what `check` without it says, and what has nothing to do with the
change must still be reused. Needs no toolchain: the libraries are made here."""
import concurrent.futures, os, re, shutil, subprocess, sys, tempfile, time

tool = os.path.abspath(sys.argv[1])
work = os.path.realpath(tempfile.mkdtemp(prefix="langserve-kept-"))
bad = n = 0


def write(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(t)


def run(root, env, cache=True, exe=tool, args=(), cwd=None):
    e = {k: v for k, v in os.environ.items() if k not in ("GOROOT", "GOPATH", "GOMODCACHE", "GOFLAGS", "VIRTUAL_ENV", "PYTHONPATH", "JAVA_HOME")}
    e.update(HOME=work + "/home", LANGSERVE_CACHE=work + "/cache", PATH="/usr/bin:/bin", **env)
    if not cache: e["LANGSERVE_NO_CACHE"] = "1"
    r = subprocess.run([exe, "--time", "check", "--root", root, *args], capture_output=True, text=True, env=e, cwd=cwd)
    if r.returncode not in (0, 1): sys.exit("exit %d in %s\n%s" % (r.returncode, root, r.stderr[-2000:]))
    k = re.search(r"(\d+) files as before", r.stderr)
    return sorted(l for l in r.stdout.split("\n") if re.match(r"\S+:\d+:\d+: ", l)), int(k[1])


class Case:
    def __init__(s, name, files, env={}, args=()):
        s.name, s.root, s.env, s.args = name, "%s/%s/p" % (work, name), dict(env), args
        for p, t in files.items(): write(s.path(p), t)
        run(s.root, s.env, args=args)
        s.step("nothing changed", reuse=True)

    def path(s, p): return os.path.normpath(os.path.join(s.root, p))

    def step(s, what, files={}, gone=(), env=None, reuse=None, differs=None, **more):
        """`differs`: a text that the reports have after the step and had not before, or the other way
        round, so that the case is known to tell a stale answer from a fresh one."""
        global bad, n
        n += 1
        more = {"args": s.args, **more}
        before = getattr(s, "last", None)
        for p, t in files.items(): write(s.path(p), t)
        for p in gone: (shutil.rmtree if os.path.isdir(s.path(p)) else os.remove)(s.path(p))
        if env is not None: s.env = dict(env)
        a, k = run(s.root, s.env, **more)
        b, _ = run(s.root, s.env, cache=False, **more)
        s.last = b
        why = ""
        if a != b: why = "stale:\n  kept  %s\n  fresh %s" % ([l for l in a if l not in b], [l for l in b if l not in a])
        elif reuse is True and k == 0: why = "nothing was reused"
        elif reuse is False and k: why = "%d files were reused" % k
        elif differs and (any(differs in l for l in b) == any(differs in l for l in before or [])): why = "the case proves nothing: %r is in both or in neither:\n  %s" % (differs, b)
        if why: bad += 1; print("%s, %s: %s" % (s.name, what, why))


# ---- Go: files, build files, GOROOT, modules in the module cache.
def goroot(d, extra=""):
    write(d + "/VERSION", "go1.22.0\n")
    write(d + "/src/fmt/print.go", "package fmt\n\nfunc Println(a ...any) (n int, err error) { return 0, nil }\n" + extra)
    write(d + "/src/io/io.go", "package io\n\ntype Reader interface {\n\tRead(p []byte) (n int, err error)\n}\n\nfunc ReadAll(r Reader) ([]byte, error) { return nil, nil }\n")
    return d


g1, g2 = goroot(work + "/go1"), goroot(work + "/go2", "\nfunc Extra() {}\n")
GO = {"go.mod": "module example.com/m\n\ngo 1.22\n\nrequire example.com/lib v1.0.0\n",
      "a.go": "package m\n\nimport \"fmt\"\n\nfunc A() { fmt.Println(1) }\n", "t.go": "package m\n\ntype T struct{}\n\nfunc (T) Read(p []byte) (int, error) { return 0, nil }\n\nfunc get() T { return T{} }\n",
      "u.go": "package m\n\nimport \"io\"\n\nfunc U() { io.ReadAll(get()) }\n", "x.go": "package m\n\nimport \"fmt\"\n\nfunc X() { fmt.Extra() }\n",
      "l.go": "package m\n\nimport \"example.com/lib\"\n\nfunc L() { lib.F() }\n", "z.go": "package m\n\nfunc z() {}\n"}
mod = work + "/gopath/pkg/mod/example.com/lib@v1.0.0"
write(mod + "/go.mod", "module example.com/lib\n\ngo 1.22\n")
write(mod + "/lib.go", "package lib\n\nfunc F() {}\n")
ge = {"GOROOT": g1, "GOPATH": work + "/gopath", "GOMODCACHE": work + "/gopath/pkg/mod"}
c = Case("go", GO, ge)
c.step("a body", {"z.go": "package m\n\nfunc z() { nope() }\n"}, reuse=True, differs="nope")
c.step("other GOROOT", env={**ge, "GOROOT": g2}, differs="Extra")
c.step("first GOROOT again", env=ge, differs="Extra")
c.step("GOROOT edited in place", {g1 + "/src/fmt/print.go": open(g2 + "/src/fmt/print.go").read()}, differs="Extra")
# The interface is outside, and the file that converts to it names neither the type nor the method.
c.step("a method goes that a library's interface asks for", {"t.go": GO["t.go"].replace("Read(p", "Reed(p")}, differs="u.go")
c.step("only one file checked again, so the others' libraries are not read", {"z.go": "package m\n\nfunc z() { }\n"}, differs="nope")
c.step("a library changes that only files taken over use", {mod + "/lib.go": "package lib\n\nfunc G() {}\n"}, differs="lib.F")
c.step("a file is added to a library", {mod + "/more.go": "package lib\n\nfunc F() {}\n"}, differs="lib.F")
c.step("a file goes from a library", gone=[mod + "/more.go"], differs="lib.F")
c.step("a file is added", {"y.go": "package m\n\nfunc z() {}\n"})
c.step("and goes", gone=["y.go"])
c.step("build file", {"go.mod": GO["go.mod"].replace("example.com/m\n", "example.com/other\n")}, reuse=False)
c.step("other languages", {"langserve.toml": 'languages = ["go", "python"]\n'}, reuse=False)

# ---- Python: a virtual environment, files that are not indexed, the setting for checks.
def venv(d, body):
    write(d + "/pyvenv.cfg", "home = /nowhere\nversion = 3.12.0\n")
    write(d + "/lib/python3.12/site-packages/lib/__init__.py", body)
    write(d + "/lib/python3.12/site-packages/lib/sub.py", "x = 1\n")
    return d


v1, v2 = venv(work + "/v1", "def f() -> int: ...\n"), venv(work + "/v2", "def g() -> int: ...\n")
PY = {"pyproject.toml": "[project]\nname = \"p\"\nversion = \"1\"\n", ".gitignore": "gen/\n", "a.py": "import lib\n\nlib.f()\n", "b.py": "from lib.late import x\n\nprint(x)\n",
      "c.py": "from gen.made import one\n\nprint(one)\n", "gen/made.py": "one = 1\n", "gen/__init__.py": "", "d.py": "def d(): return ''\n", "e.py": "from d import d\n\nd().upper()\n", "z.py": "def z(): return 1\n"}
pe = {"VIRTUAL_ENV": v1}
c = Case("python", PY, pe, args=("--checks", "all"))
c.step("a body", {"z.py": "def z(): return nope\n"}, reuse=True, differs="nope")
c.step("other environment", env={"VIRTUAL_ENV": v2}, differs="a.py")
c.step("first environment again", env=pe, differs="a.py")
c.step("a module comes that was missing", {v1 + "/lib/python3.12/site-packages/lib/late.py": "x = 1\n"}, differs="late")
c.step("one file edited", {"z.py": "def z(): return 2\n"}, reuse=True, differs="nope")
c.step("a library changes that only files taken over use", {v1 + "/lib/python3.12/site-packages/lib/__init__.py": "def g() -> int: ...\n"}, differs="a.py")
c.step("a file changes that git ignores", {"gen/made.py": "two = 1\n"}, differs="c.py")
c.step("and goes", gone=["gen"])
c.step("what an unannotated function returns", {"d.py": "def d(): return 1\n"}, differs="e.py")
c.step("a module goes", gone=["d.py"], differs="e.py")
c.step("checks", args=(), reuse=False)

# ---- Rust: a path dependency outside the root, and Cargo.toml.
RS = {"Cargo.toml": "[package]\nname = \"p\"\nversion = \"0.1.0\"\nedition = \"2021\"\n\n[dependencies]\ndep = { path = \"../dep\" }\n", "src/lib.rs": "pub mod a;\npub mod b;\n",
      "src/a.rs": "pub fn a() { dep::f(); }\n", "src/b.rs": "pub fn b() -> u8 { 1 }\n", "../dep/Cargo.toml": "[package]\nname = \"dep\"\nversion = \"0.1.0\"\nedition = \"2021\"\n", "../dep/src/lib.rs": "pub fn f() {}\n"}
c = Case("rust", RS)
c.step("a body", {"src/b.rs": "pub fn b() -> u8 { 2 }\n"}, reuse=True)
c.step("a library changes", {"../dep/src/lib.rs": "pub fn g() {}\n"}, differs="a.rs")
c.step("and back", {"../dep/src/lib.rs": "pub fn f() {}\n"}, differs="a.rs")
c.step("edition", {"Cargo.toml": RS["Cargo.toml"].replace("2021", "2018")}, reuse=False)

# ---- Java: JAVA_HOME. Jars cannot be made without a JDK, so an empty one stands for each.
JV = {"pom.xml": "<project><modelVersion>4.0.0</modelVersion><groupId>g</groupId><artifactId>p</artifactId><version>1</version></project>\n",
      "src/main/java/p/A.java": "package p;\n\nclass A { int a() { int i = new B().b(); return i; } }\n", "src/main/java/p/B.java": "package p;\n\nclass B { int b() { return 1; } }\n",
      "src/main/java/p/C.java": "package p;\n\nclass C { }\n"}
for h in ("j1", "j2"): write("%s/%s/release" % (work, h), 'JAVA_VERSION="21"\n')
je = {"JAVA_HOME": work + "/j1"}
c = Case("java", JV, je)
c.step("a body", {"src/main/java/p/C.java": "package p;\n\nclass C { int c; }\n"}, reuse=True)
c.step("a method returns something else", {"src/main/java/p/B.java": "package p;\n\nclass B { C b() { return null; } }\n"}, differs="A.java")
c.step("other JAVA_HOME", env={"JAVA_HOME": work + "/j2"})
c.step("the JDK gets an image that cannot be read", {work + "/j2/lib/modules": "x"}, reuse=False)
c.step("a module of the JDK comes", {work + "/j2/jmods/java.base.jmod": ""}, reuse=False)

# ---- The program: found from anywhere, and another build of it never takes over.
c = Case("program", {"go.mod": "module m\n\ngo 1.22\n", "a.go": "package m\n\nfunc a() { nope() }\n", "b.go": "package m\n"}, ge)
os.makedirs(work + "/bin")
shutil.copy(tool, work + "/bin/langserve")
c.step("a copy of it", exe=work + "/bin/langserve", reuse=True)
c.step("by a relative path", exe="./langserve", cwd=work + "/bin", reuse=True)
os.symlink("langserve", work + "/bin/ls2")
c.step("by a link", exe=work + "/bin/ls2", reuse=True)
if len(sys.argv) > 2:
    shutil.copy(sys.argv[2], work + "/bin/new")
    os.replace(work + "/bin/new", work + "/bin/langserve")
    c.step("upgraded in place", exe=work + "/bin/langserve", reuse=False)
    c.step("the old one still has its own", reuse=True)

# ---- .proto: what an import leads to, and what it declares.
PB = {"a.proto": 'syntax = "proto3";\npackage p;\nimport "b.proto";\nmessage A { B b = 1; C c = 2; }\n', "b.proto": 'syntax = "proto3";\npackage p;\nmessage B {}\nmessage C {}\n', "z.proto": 'syntax = "proto3";\nmessage Z { int32 a = 1; }\n', "n.go": "package n\n"}
c = Case("proto", PB)
c.step("a message goes", {"b.proto": PB["b.proto"].replace("message C {}\n", "")}, differs="`C`")
c.step("and is back", {"b.proto": PB["b.proto"]}, differs="`C`")
c.step("its package is another", {"b.proto": PB["b.proto"].replace("package p", "package q")}, differs="`B`")
c.step("an import that is not there", {"a.proto": PB["a.proto"].replace("b.proto", "c.proto")}, differs="`B`")
c.step("a file for it that declares nothing", {"c.proto": 'syntax = "proto3";\n'}, differs="`B`")
c.step("the file goes to another place", {"d/c.proto": 'syntax = "proto3";\n'}, gone=["c.proto"])
c.step("the file goes", gone=["d/c.proto"], differs="`B`")
c.step("an edit elsewhere", {"n.go": "package n\n\nvar X int\n"}, reuse=True)

# ---- Several at once, while files change.
files = {"go.mod": "module m\n\ngo 1.22\n", **{"f%d.go" % i: "package m\n\nfunc f%d() { f%d() }\n" % (i, (i + 1) % 60) for i in range(60)}}
c = Case("together", files, ge)
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    for k in range(12):
        js = [pool.submit(run, c.root, c.env) for _ in range(4)]
        time.sleep(0.01 * (k % 4))
        for i in (k, k + 20): write(c.path("f%d.go" % i), files["f%d.go" % i] if k % 3 == 2 else "package m\n\nfunc g%d() { f%d() }\n" % (i, k))
        for j in js: j.result()
        c.step("round %d" % k)

print("%d steps, %d wrong" % (n, bad))
if bad: sys.exit("projects in " + work)
shutil.rmtree(work)
