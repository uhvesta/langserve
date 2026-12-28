"""What `diff` answers about small changes, each in a git repository made for it. Expected answers are written by hand.

    python3 tests/diff.py TOOL [part of a case's name]

A case: files before, files after (`None`: removed), and what has to be told, by part. Parts not named are not looked at.
`new`, `gone`: `path:line code`. `changes`: `change name` with `: how` for a signature. `breaks`: `name level`.
`fails`: `+name failure` or `-name failure`. `reach`: `name <- user`. `tests`: `name <- test`. `unused`: names.
`cause`: `path:line name`, of the new errors. GOROOT and JAVA_HOME have to be set, or errors that rest on them are not told.
"""
import json, os, shutil, subprocess, sys, tempfile

GOMOD = {"go.mod": "module m\n\ngo 1.22\n"}
CARGO = {"Cargo.toml": '[package]\nname = "m"\nversion = "0.1.0"\nedition = "2021"\n'}
CASES = []


def case(name, was, now, git=None, args=(), **want): CASES.append((name, was, now, git, args, want))


# Errors.
case("go: a call in an unedited file breaks", {**GOMOD, "f.go": "package m\n\nfunc F(a int) int { return a }\n", "u.go": "package m\n\nfunc U() int { return F(1) }\n"},
     {"f.go": "package m\n\nfunc F(a, b int) int { return a + b }\n"},
     new=["u.go:3 arity"], gone=[], cause=["u.go:3 F"], changes=["signature changed F: parameter added: b int"], breaks=["F certain"], reach=["F <- U"])
case("go: an error that moves with its lines is not new", {**GOMOD, "f.go": "package m\n\nfunc F() int { return missing }\n"},
     {"f.go": "package m\n\n// One.\n// Two.\nfunc G() int { return 1 }\n\nfunc F() int { return missing }\n"}, new=[], gone=[], changes=["added G"])
case("go: a second error like the first is new", {**GOMOD, "f.go": "package m\n\nfunc F() int { return missing }\n"},
     {"f.go": "package m\n\nfunc F() int { return missing }\n\nfunc G() int { return missing }\n"}, new=["f.go:5 undefined"], gone=[])
case("go: an error is mended by an edit elsewhere", {**GOMOD, "a.go": "package m\n\nfunc A() int { return B() }\n", "b.go": "package m\n"},
     {"b.go": "package m\n\nfunc B() int { return 1 }\n"}, new=[], gone=["a.go:3 undefined"])
case("python: a function that is gone", {"a.py": "def f():\n    return 1\n\n\ndef g():\n    return 2\n", "b.py": "from a import f, g\n\nprint(f(), g())\n"},
     {"a.py": "def g():\n    return 2\n"}, new=["b.py:1 unresolved-import"], gone=[], cause=["b.py:1 f"], changes=["removed f"], breaks=["f certain"])
case("java: a method that is gone", {"A.java": "class A {\n    int f() { return 1; }\n}\n", "B.java": "class B {\n    int g(A a) { return a.f(); }\n}\n"},
     {"A.java": "class A {\n}\n"}, new=["B.java:2 unknown-member"], gone=[], cause=["B.java:2 A.f"], breaks=[])
case("rust: a method that is gone", {**CARGO, "src/lib.rs": "pub mod a;\npub mod b;\n", "src/a.rs": "pub struct A;\nimpl A {\n    pub fn f(&self) -> u32 { 1 }\n}\n", "src/b.rs": "use crate::a::A;\npub fn g(a: &A) -> u32 { a.f() }\n"},
     {"src/a.rs": "pub struct A;\nimpl A {}\n"}, new=["src/b.rs:2 E0599"], gone=[], cause=["src/b.rs:2 A.f"], breaks=["A.f certain"])
case("nothing but blanks and a comment", {**GOMOD, "f.go": "package m\n\nfunc F(a int) int { return a }\n"},
     {"f.go": "package m\n\nfunc F(a int) int {\n\t// It is a.\n\treturn a\n}\n"}, new=[], gone=[], changes=["only layout or comments F"], breaks=[], fails=[], reach=[])
case("markdown: a broken link that was there before", {**GOMOD, "a.go": "package m\n\nfunc A() {}\n", "R.md": "# R\n\n[x](gone.go) [y](#nowhere)\n"},
     {"a.go": "package m\n\nfunc A() {}\n\nfunc B() {}\n", "n.go": "package m\n"}, new=[], gone=[])
# States of git.
PAIR = ({**GOMOD, "f.go": "package m\n\nfunc F() int { return 1 }\n", "u.go": "package m\n\nfunc U() int { return F() }\n"}, {"f.go": "package m\n"})
LOST = dict(new=["u.go:3 undefined"], gone=[], changes=["removed F"])
case("git: staged only", *PAIR, git=["add -A"], **LOST)
case("git: packed refs", *PAIR, git=["pack-refs --all --prune", "gc -q"], **LOST)
case("git: committed on a branch", *PAIR, git=["checkout -q -b work", "commit -q -a -m two"], args=["base=main"], **LOST)
case("git: the base went on since", *PAIR, git=["checkout -q -b work", "commit -q -a -m two", "checkout -q main", "commit -q --allow-empty -m three", "checkout -q work"], args=["base=main"], **LOST)
case("git: two commits", *PAIR, git=["commit -q -a -m two", "checkout -q HEAD~1"], args=["base=main~1..main"], **LOST)
case("git: a new file that git does not know", {**GOMOD, "f.go": "package m\n"}, {"n.go": "package m\n\nfunc N() int { return missing }\n"}, new=["n.go:3 undefined"], gone=[], changes=["added N"])
case("git: a file that is ignored", {**GOMOD, "f.go": "package m\n", ".gitignore": "n.go\n"}, {"n.go": "package m\n\nfunc N() int { return missing }\n"}, changes=[])
case("git: a file is renamed", {**GOMOD, "f.go": "package m\n\nfunc F() int { return missing }\n\nfunc G() int { return 1 }\n"},
     {"f.go": None, "g.go": "package m\n\nfunc F() int { return missing }\n\nfunc G() int { return 1 }\n"}, git=["add -A"], new=[], gone=[], changes=[])
case("git: a directory goes", {**GOMOD, "p/p.go": "package p\n\nfunc P() int { return 1 }\n", "u.go": "package m\n\nimport \"m/p\"\n\nvar X = p.P()\n"}, {"p/p.go": None}, new=["u.go:3 unresolved-import"], gone=[])
# Meaning.
case("a function goes to another file", {**GOMOD, "a.go": "package m\n\nfunc A() int { return 1 }\n\nfunc Moves(a int) int { return a * 2 }\n", "b.go": "package m\n"},
     {"a.go": "package m\n\nfunc A() int { return 1 }\n", "b.go": "package m\n\nfunc Moves(a int) int { return a * 2 }\n"}, changes=["moved Moves"], breaks=[], new=[], gone=[])
case("a function gets another name", {**GOMOD, "a.go": "package m\n\nfunc Before(a int, b int) int { return a*2 + b*3 }\n"},
     {"a.go": "package m\n\nfunc After(a int, b int) int { return a*2 + b*3 }\n"}, changes=["renamed After"], breaks=["Before certain"])
case("java: visibility and a result", {"A.java": "public class A {\n    public int f(int a) { return a; }\n    public int g(int a) { return a; }\n}\n"},
     {"A.java": "public class A {\n    private int f(int a) { return a; }\n    public long g(int a) { return a; }\n}\n"},
     changes=["signature changed A.f: visibility: public -> private", "signature changed A.g: result: int -> long"], breaks=["A.f certain"])
case("java: overloads keep apart", {"A.java": "public class A {\n    void f(int a) { g(); }\n    void f(long a) { g(); }\n    void g() {}\n}\n"},
     {"A.java": "public class A {\n    void f(int a) { g(); }\n    void f(long a) { g(); g(); }\n    void g() {}\n}\n"}, changes=["body changed A.f"])
case("python: a parameter with a default asks nothing", {"a.py": "def f(a):\n    return a\n\n\ndef g(a):\n    return a\n"},
     {"a.py": "def f(a, b=1):\n    return a\n\n\ndef g(a, b):\n    return a\n"}, changes=["signature changed f: parameter added: b=1", "signature changed g: parameter added: b"], breaks=["g certain"])
case("go: a parameter's name is nobody's business", {**GOMOD, "a.go": "package m\n\nfunc F(a int) int { return a }\n"}, {"a.go": "package m\n\nfunc F(b int) int { return b }\n"}, breaks=[])
case("go: internal and lower case are not for others", {**GOMOD, "internal/a.go": "package internal\n\nfunc F() {}\n", "b.go": "package m\n\nfunc f() {}\n"},
     {"internal/a.go": "package internal\n", "b.go": "package m\n"}, changes=["removed F", "removed f"], breaks=[])
case("go: an interface asks for more", {**GOMOD, "a.go": "package m\n\ntype I interface {\n\tA()\n}\n"}, {"a.go": "package m\n\ntype I interface {\n\tA()\n\tB()\n}\n"}, breaks=["I.B certain"])
# Reach.
case("go: which tests come to it", {**GOMOD, "a.go": "package m\n\nfunc a() int { return 1 }\n\nfunc B() int { return a() }\n\nfunc C() int { return 3 }\n",
      "a_test.go": "package m\n\nimport \"testing\"\n\nfunc TestB(t *testing.T) { B() }\n\nfunc TestC(t *testing.T) { C() }\n"},
     {"a.go": "package m\n\nfunc a() int { return 2 }\n\nfunc B() int { return a() }\n\nfunc C() int { return 3 }\n"}, changes=["body changed a"], reach=["a <- B"], tests=["a <- TestB"])
# Ways to fail.
case("python: raises something new", {"a.py": "def f(a):\n    return a\n"}, {"a.py": "def f(a):\n    if a < 0:\n        raise ValueError(\"no\")\n    return a\n"}, fails=["+f ValueError"])
case("java: throws through a call", {"A.java": "class A {\n    void f() { g(); }\n    void g() {}\n}\n"},
     {"A.java": "class A {\n    void f() { g(); }\n    void g() { throw new IllegalStateException(\"no\"); }\n}\n"}, fails=["+A.g IllegalStateException"])
case("python: no longer raises", {"a.py": "def f(a):\n    if a < 0:\n        raise ValueError(\"no\")\n    return a\n"}, {"a.py": "def f(a):\n    return a\n"}, fails=["-f ValueError"])
case("python: what was there further down is not new", {"a.py": "def f():\n    a()\n\n\ndef a():\n    b()\n\n\ndef b():\n    c()\n\n\ndef c():\n    d()\n\n\ndef d():\n    e()\n\n\ndef e():\n    raise ValueError(1)\n"},
     {"a.py": "def f():\n    c()\n\n\ndef a():\n    b()\n\n\ndef b():\n    c()\n\n\ndef c():\n    d()\n\n\ndef d():\n    e()\n\n\ndef e():\n    raise ValueError(1)\n"}, changes=["body changed f"], fails=[])
case("rust: a method gets a result", {**CARGO, "src/lib.rs": "pub struct A;\nimpl A {\n    pub fn f(&self) { }\n}\n"}, {"src/lib.rs": "pub struct A;\nimpl A {\n    pub fn f(&self) -> u32 { 1 }\n}\n"},
     changes=["signature changed A.f: result: none -> u32"], breaks=[])
case("go: a method goes to the pointer", {**GOMOD, "a.go": "package m\n\ntype T struct{}\n\nfunc (t T) F() {}\n"}, {"a.go": "package m\n\ntype T struct{}\n\nfunc (t *T) F() {}\n"}, changes=["signature changed T.F: receiver: value -> pointer"])
# What is left over.
case("go: a helper that nothing calls any more", {**GOMOD, "a.go": "package m\n\nfunc helper() int { return 1 }\n\nfunc F() int { return helper() }\n"}, {"a.go": "package m\n\nfunc helper() int { return 1 }\n\nfunc F() int { return 2 }\n"}, unused=["helper"])
case("python: an import that nothing needs any more", {"a.py": "import os\nimport sys\n\n\ndef f():\n    return os.getcwd()\n"}, {"a.py": "import os\nimport sys\n\n\ndef f():\n    return 1\n"}, unused=["os"])


def main():
    tool, part = os.path.abspath(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else ""
    for v in ("GOROOT", "JAVA_HOME"):
        if not os.environ.get(v): sys.exit(v + " is not set")
    home = tempfile.mkdtemp(prefix="langserve-diff-")
    env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "LANGSERVE_CACHE": home + "/cache", "XDG_CACHE_HOME": home + "/cache"}
    bad = ran = 0
    for n, (name, was, now, steps, args, want) in enumerate(CASES):
        if part not in name: continue
        root = "%s/%d" % (home, n); os.makedirs(root); ran += 1
        git = lambda a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@localhost", "-c", "core.hooksPath=/dev/null", *a.split()], cwd=root, env=env, check=True, capture_output=True, text=True).stdout
        def write(fs):
            for p, t in fs.items():
                f = os.path.join(root, p)
                if t is None: os.remove(f); continue
                os.makedirs(os.path.dirname(f), exist_ok=True)
                with open(f, "w") as o: o.write(t)
        git("init -q -b main"); write(was); git("add -A"); git("commit -q -m one"); write(now)
        for s in steps or []: git(s)
        before = git("status --porcelain"), open(root + "/.git/index", "rb").read()
        r = subprocess.run([tool, "ask", "diff", "what=all", "format=json", *args, "--root", root], capture_output=True, text=True, env=env)
        why = []
        try: d = json.loads(r.stdout)
        except ValueError: why.append("no answer: %s %s" % (r.stdout[:300], r.stderr[:300])); d = None
        if (git("status --porcelain"), open(root + "/.git/index", "rb").read()) != before: why.append("the working tree or the index was touched")
        if d:
            cs = d["changes"]; called = lambda c: c.get("old_name", c["name"])
            err = lambda es: sorted("%s:%d %s" % (e["at"]["path"], e["at"]["line"], e["code"]) for e in es)
            got = {"new": err(d["new_errors"]), "gone": err(d["gone_errors"]),
                   "cause": sorted("%s:%d %s" % (e["at"]["path"], e["at"]["line"], c["name"]) for e in d["new_errors"] for c in e["causes"]),
                   "changes": sorted("%s %s%s" % (c["change"], c["name"], "".join(": " + h for h in c["how"])) for c in cs),
                   "breaks": sorted("%s %s" % (called(cs[b["change"]]), b["level"]) for b in d["breaks"] if b["level"] == "certain"),
                   "fails": sorted("%s%s %s" % ("-" if f["gone"] else "+", cs[f["change"]]["name"], f["name"]) for f in d["fails"]),
                   "reach": sorted("%s <- %s" % (called(cs[x["change"]]), u["name"]) for x in d["reach"] for u in x["direct"]),
                   "tests": sorted("%s <- %s" % (called(cs[x["change"]]), u["name"]) for x in d["reach"] for u in x["tests"]),
                   "unused": sorted(u["name"] for u in d["unused"])}
            for k, w in want.items():
                g = got[k]
                if g != sorted(w): why.append("%s: told %s, expected %s" % (k, g, sorted(w)))
        if why: bad += 1; print("WRONG %s\n  %s" % (name, "\n  ".join(why)))
    shutil.rmtree(home)
    print("%d cases, %d wrong" % (ran, bad))
    sys.exit(bad > 0)


main()
