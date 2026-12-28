#!/usr/bin/env python3
"""Deeply nested and very long code: nothing may stop the server or take long.

    run.py BIN [LANG[/FORM]...] [--depths 50,1000,...] [--slow SECONDS] [--jobs N] [--ways check,serve]

Each form is checked, and asked about through the server (hover and completion at the start, the middle
and the end, hints, symbols, tokens, folding, selection), at every depth. A line for each that died,
hung or was slow (processor time); at depth 50, where the code is fine, also for one that was found fault with."""
import concurrent.futures, json, os, re, resource, shutil, signal, subprocess, sys, tempfile, time

def nest(a, x, b, n): return a * n + x + b * n
def many(f, n): return "".join(f(i) for i in range(n))
def lines(f, n, sep="\n"): return sep.join(f(i) for i in range(n))
def tabs(n): return "    " * n
def py_blocks(head, n, last="pass"): return "".join(" " * i + head + "\n" for i in range(n)) + " " * n + last + "\n"

PY = {
    "parens": lambda n: "a = " + nest("(", "1", ")", n) + "\n",
    "calls": lambda n: "def f(x): return x\na = " + nest("f(", "1", ")", n) + "\n",
    "lists": lambda n: "a = " + nest("[", "1", "]", n) + "\n",
    "dicts": lambda n: "a = " + nest("{1: ", "1", "}", n) + "\n",
    "tuples": lambda n: "a = " + nest("(", "1", ",)", n) + "\n",
    "sum": lambda n: "a = 1" + " + 1" * n + "\n",
    "strsum": lambda n: "a = ''" + " + 'x'" * n + "\n",
    "power": lambda n: "a = 1" + " ** 1" * n + "\n",
    "and": lambda n: "x = 1\na = x" + " and x" * n + "\n",
    "compare": lambda n: "a = 1" + " < 1" * n + "\n",
    "not": lambda n: "a = " + "not " * n + "1\n",
    "minus": lambda n: "a = " + "-" * n + "1\n",
    "chain": lambda n: "class C:\n    def m(self): return self\na = C()" + ".m()" * n + "\n",
    "attrs": lambda n: "class C:\n    c: 'C'\na = C()" + ".c" * n + "\n",
    "subscripts": lambda n: "a = {}\nb = a" + "[0]" * n + "\n",
    "ternary": lambda n: "x = 1\na = " + "1 if x else " * n + "2\n",
    "lambda": lambda n: "a = " + "lambda: " * n + "1\n",
    "ifs": lambda n: "x = 1\n" + py_blocks("if x:", n),
    "fors": lambda n: "x = [1]\n" + py_blocks("for i in x:", n),
    "tries": lambda n: "".join(" " * i + "try:\n" for i in range(n)) + " " * n + "pass\n" + "".join(" " * i + "finally: pass\n" for i in reversed(range(n))),
    "withs": lambda n: "x = open('a')\n" + py_blocks("with x:", n),
    "defs": lambda n: py_blocks("def f():", n),
    "classes": lambda n: py_blocks("class C:", n),
    "elifs": lambda n: "x = 1\nif x: pass\n" + many(lambda i: "elif x == %d: y = %d\n" % (i, i), n) + "else: pass\n",
    "types": lambda n: "a: " + nest("list[", "int", "]", n) + " = []\n",
    "union": lambda n: "def f(a: int" + " | int" * n + "): return a\n",
    "fstrings": lambda n: "x = 1\na = " + nest('f"{', "x", '}"', n) + "\n",
    "comprehensions": lambda n: "x = []\na = " + nest("[", "1", " for i in x]", n) + "\n",
    "statements": lambda n: "x0 = 1\n" + many(lambda i: "x%d = x%d + 1\n" % (i + 1, i), n),
    "same": lambda n: "x = 1\n" + "x = x + 1\n" * n,
    "functions": lambda n: "def f0(x): return x\n" + many(lambda i: "def f%d(x): return f%d(x)\n" % (i + 1, i), n),
    "bases": lambda n: "class C0:\n    a = 1\n" + many(lambda i: "class C%d(C%d): pass\n" % (i + 1, i), n) + "b = C%d().a\n" % n,
    "patterns": lambda n: "x = 1\nmatch x:\n    case " + nest("[", "y", "]", n) + ":\n        pass\n",
    "decorators": lambda n: "def d(f): return f\n" + "@d\n" * n + "def g(): pass\n",
    "args": lambda n: "def f(*a): return a\nx = f(" + "1, " * n + ")\n",
    "strings": lambda n: "a = (" + "'a' " * n + ")\n",
    "open": lambda n: "a = " + "(" * n + "\n",
    "openlist": lambda n: "a = " + "[" * n + "\n",
    "opencall": lambda n: "a = " + "f(" * n + "\n",
}
STAR = {k: PY[k] for k in "parens calls lists dicts tuples sum strsum and not minus subscripts ternary lambda comprehensions elifs statements same functions args open openlist opencall".split()}
STAR["subscripts"] = lambda n: "a = {}\nb = [a" + "[0]" * n + " for i in []]\n"
STAR["elifs"] = lambda n: "def f(x):\n    if x: pass\n" + many(lambda i: "    elif x == %d: y = %d\n" % (i, i), n) + "    else: pass\n"
STAR["same"] = lambda n: "def f(x):\n" + "    x = x + 1\n" * n + "    return x\n"
STAR["ifs"] = lambda n: "def f(x):\n" + "".join(" " * (i + 1) + "if x:\n" for i in range(n)) + " " * (n + 1) + "pass\n"
STAR["fors"] = lambda n: "def f(x):\n" + "".join(" " * (i + 1) + "for i in x:\n" for i in range(n)) + " " * (n + 1) + "pass\n"
STAR["chain"] = lambda n: "a = 'x'" + ".strip()" * n + "\n"
STAR["select"] = lambda n: "a = select({'//c:d': []})" + " + select({'//c:d': []})" * n + "\n"

def rs(b): return "pub fn go(x: i32, v: Vec<i32>) {\n" + b + "\n}\n"
RUST = {
    "parens": lambda n: rs("let a = " + nest("(", "1", ")", n) + ";"),
    "calls": lambda n: "fn f(x: i32) -> i32 { x }\n" + rs("let a = " + nest("f(", "1", ")", n) + ";"),
    "somes": lambda n: rs("let a = " + nest("Some(", "1", ")", n) + ";"),
    "arrays": lambda n: rs("let a = " + nest("[", "1", "]", n) + ";"),
    "tuples": lambda n: rs("let a = " + nest("(", "1", ",)", n) + ";"),
    "sum": lambda n: rs("let a = x" + " + 1" * n + ";"),
    "and": lambda n: rs("let a = true" + " && true" * n + ";"),
    "not": lambda n: rs("let a = " + "!" * n + "x;"),
    "minus": lambda n: rs("let a = " + "- " * n + "x;"),
    "refs": lambda n: rs("let a = " + "& " * n + "x;"),
    "derefs": lambda n: rs("let a = " + "*&" * n + "x;"),
    "chain": lambda n: "struct C; impl C { fn m(self) -> C { self } }\n" + rs("let a = C" + ".m()" * n + ";"),
    "iters": lambda n: rs("let a = v.iter()" + ".map(|x| x)" * n + ";"),
    "question": lambda n: "fn g(x: Option<i32>) { x" + "?" * n + "; }\n",
    "index": lambda n: rs("let a = v" + "[0]" * n + ";"),
    "casts": lambda n: rs("let a = x" + " as i32" * n + ";"),
    "blocks": lambda n: rs(nest("{", "", "}", n)),
    "blockexpr": lambda n: rs("let a = " + nest("{", "1", "}", n) + ";"),
    "ifs": lambda n: rs(nest("if x == 1 {", "", "}", n)),
    "elseifs": lambda n: rs("if x == 0 {}" + many(lambda i: " else if x == %d {}\n" % i, n)),
    "loops": lambda n: rs(nest("loop {", "", "}", n)),
    "matches": lambda n: rs(nest("match x { _ => ", "{}", "}", n)),
    "arms": lambda n: rs("match x {" + many(lambda i: "%d => {}\n" % i, n) + "_ => {} }"),
    "closures": lambda n: rs("let a = " + "|| " * n + "1;"),
    "types": lambda n: "pub fn t(a: " + nest("Vec<", "i32", ">", n) + ") { let b = a; }\n",
    "reftypes": lambda n: "pub fn t(a: " + "& " * n + "i32) { let b = a; }\n",
    "tupletypes": lambda n: "pub fn t(a: " + nest("(", "i32", ",)", n) + ") { let b = a; }\n",
    "fntypes": lambda n: "pub fn t(a: " + nest("fn(", "i32", ")", n) + ") { let b = a; }\n",
    "bounds": lambda n: "pub fn t<T: Clone" + " + Clone" * n + ">(a: T) { let b = a; }\n",
    "patterns": lambda n: rs("let " + nest("(", "a", ",)", n) + " = x;"),
    "orpatterns": lambda n: rs("match x { 0" + " | 1" * n + " => {} _ => {} }"),
    "mods": lambda n: nest("mod m {", "", "}", n) + "\n",
    "fns": lambda n: nest("fn f() {", "", "}", n) + "\n",
    "statements": lambda n: rs("let x0 = 1;" + many(lambda i: "let x%d = x%d + 1;\n" % (i + 1, i), n)),
    "functions": lambda n: "fn f0(x: i32) -> i32 { x }\n" + many(lambda i: "fn f%d(x: i32) -> i32 { f%d(x) }\n" % (i + 1, i), n),
    "macros": lambda n: rs(nest("vec![", "1", "]", n) + ";"),
    "bangs": lambda n: rs(nest("assert!(", "true", ")", n) + ";"),
    "recmacro": lambda n: "macro_rules! m { () => {}; (a $($t:tt)*) => { m!($($t)*); } }\n" + rs("m!(" + "a " * n + ");"),
    "useparts": lambda n: "use " + nest("a::{", "b", "}", n) + ";\n",
    "paths": lambda n: rs("let a = a" + "::a" * n + ";"),
    "comments": lambda n: nest("/*", "", "*/", n) + "\nfn f() {}\n",
    "open": lambda n: "fn f() { let a = " + "(" * n + "\n",
    "openblock": lambda n: "fn f() " + "{" * n + "\n",
    "openangle": lambda n: "fn f(a: " + "Vec<" * n + "\n",
}

def ja(b): return "class A {\n    A m() { return this; }\n    static int f(int x) { return x; }\n    A c;\n    void go(int x, int[] v, Object o) {\n" + b + "\n    }\n}\n"
JAVA = {
    "parens": lambda n: ja("var a = " + nest("(", "1", ")", n) + ";"),
    "calls": lambda n: ja("var a = " + nest("f(", "1", ")", n) + ";"),
    "sum": lambda n: ja("var a = x" + " + 1" * n + ";"),
    "strsum": lambda n: ja('var a = ""' + ' + "x"' * n + ";"),
    "and": lambda n: ja("var a = true" + " && true" * n + ";"),
    "not": lambda n: ja("var a = " + "!" * n + "true;"),
    "minus": lambda n: ja("var a = " + "- " * n + "x;"),
    "casts": lambda n: ja("var a = " + "(int) " * n + "x;"),
    "chain": lambda n: ja("var a = this" + ".m()" * n + ";"),
    "builder": lambda n: ja("var a = new StringBuilder()" + ".append(1)" * n + ";"),
    "fields": lambda n: ja("var a = this" + ".c" * n + ";"),
    "ternary": lambda n: ja("var a = " + "x == 1 ? 1 : " * n + "2;"),
    "lambda": lambda n: "class A { static void f(Runnable r) {} void go() {" + nest("f(() -> {", "", "});", n) + "} }\n",
    "lambdaexpr": lambda n: "interface F { F a(int x); }\nclass A { F a = " + many(lambda i: "y%d -> " % i, n) + "null; }\n",
    "blocks": lambda n: ja(nest("{", "", "}", n)),
    "ifs": lambda n: ja(nest("if (x == 1) {", "", "}", n)),
    "elseifs": lambda n: ja("if (x == 0) {}" + many(lambda i: " else if (x == %d) {}\n" % i, n)),
    "fors": lambda n: ja(nest("for (;;) {", "", "}", n)),
    "bareifs": lambda n: ja("if (x == 1) " * n + ";"),
    "tries": lambda n: ja(nest("try {", "", "} finally {}", n)),
    "switches": lambda n: ja(nest("switch (x) { default: ", "", "}", n)),
    "cases": lambda n: ja("switch (x) {" + many(lambda i: "case %d: break;\n" % i, n) + "}"),
    "arrays": lambda n: ja("Object a = new int" + "[]" * n + nest("{", "", "}", n) + ";"),
    "types": lambda n: "import java.util.List;\n" + ja(nest("List<", "String", ">", n) + " a = null; var b = a;"),
    "wildcards": lambda n: "import java.util.List;\n" + ja(nest("List<? extends ", "String", ">", n) + " a = null; var b = a;"),
    "classes": lambda n: nest("class B {", "", "}", n) + "\n",
    "anonymous": lambda n: ja("Object a = " + nest("new Object() { Object b = ", "null", "; }", n) + ";"),
    "statements": lambda n: ja("int x0 = 1;" + many(lambda i: "int x%d = x%d + 1;\n" % (i + 1, i), n)),
    "vars": lambda n: ja("var x0 = 1;" + many(lambda i: "var x%d = x%d;\n" % (i + 1, i), n)),
    "methods": lambda n: "class A { static int f0(int x) { return x; }\n" + many(lambda i: "static int f%d(int x) { return f%d(x); }\n" % (i + 1, i), n) + "}\n",
    "supers": lambda n: "class C0 { int a; }\n" + many(lambda i: "class C%d extends C%d {}\n" % (i + 1, i), n) + "class D { int b = new C%d().a; }\n" % n,
    "annotations": lambda n: nest("@A(", "1", ")", n) + " class B {}\n",
    "patterns": lambda n: ja("if (o instanceof " + nest("R(", "var y", ")", n) + ") {}"),
    "open": lambda n: "class A { int a = " + "(" * n + "\n",
    "openblock": lambda n: "class A { void f() " + "{" * n + "\n",
    "openangle": lambda n: "class A { " + "List<" * n + "\n",
}

def go(b): return "package p\n\ntype C struct{ c *C }\n\nfunc (c *C) m() *C { return c }\n\nfunc f(x int) int { return x }\n\nfunc run(x int, v []int, c *C) {\n" + b + "\n}\n"
GO = {
    "parens": lambda n: go("a := " + nest("(", "1", ")", n) + "\n_ = a"),
    "calls": lambda n: go("a := " + nest("f(", "1", ")", n) + "\n_ = a"),
    "sum": lambda n: go("a := x" + " + 1" * n + "\n_ = a"),
    "constsum": lambda n: go("a := 1" + " + 1" * n + "\n_ = a"),
    "strsum": lambda n: go('a := ""' + ' + "x"' * n + "\n_ = a"),
    "and": lambda n: go("a := true" + " && true" * n + "\n_ = a"),
    "not": lambda n: go("a := " + "!" * n + "true\n_ = a"),
    "minus": lambda n: go("a := " + "- " * n + "x\n_ = a"),
    "chain": lambda n: go("a := c" + ".m()" * n + "\n_ = a"),
    "fields": lambda n: go("a := c" + ".c" * n + "\n_ = a"),
    "index": lambda n: go("a := v" + "[0]" * n + "\n_ = a"),
    "blocks": lambda n: go(nest("{", "", "}", n)),
    "ifs": lambda n: go(nest("if x == 1 {\n", "", "}\n", n)),
    "elseifs": lambda n: go("if x == 0 {\n}" + many(lambda i: " else if x == %d {\n}" % i, n)),
    "fors": lambda n: go(nest("for {\n", "", "}\n", n)),
    "switches": lambda n: go(nest("switch x {\ndefault:\n", "", "}\n", n)),
    "cases": lambda n: go("switch x {\n" + many(lambda i: "case %d:\n" % i, n) + "}"),
    "closures": lambda n: go(nest("func() {", "", "}()\n", n)),
    "slices": lambda n: go("a := " + "[]" * n + "int{}\n_ = a"),
    "lits": lambda n: go("a := " + "[]" * n + "int" + nest("{", "", "}", n) + "\n_ = a"),
    "pointers": lambda n: "package p\n\nvar a " + "*" * n + "int\n\nvar b = a\n",
    "maps": lambda n: "package p\n\nvar a " + "map[int]" * n + "int\n\nvar b = a\n",
    "structs": lambda n: "package p\n\nvar a " + nest("struct{ x ", "int", " }", n) + "\n\nvar b = a\n",
    "functypes": lambda n: "package p\n\nvar a " + nest("func(", "int", ")", n) + "\n\nvar b = a\n",
    "generics": lambda n: "package p\n\ntype G[T any] struct{ x T }\n\nvar a " + nest("G[", "int", "]", n) + "\n\nvar b = a\n",
    "embeds": lambda n: "package p\n\ntype C0 struct{ a int }\n" + many(lambda i: "type C%d struct{ C%d }\n" % (i + 1, i), n) + "var b = C%d{}.a\n" % n,
    "statements": lambda n: go("x0 := 1\n" + many(lambda i: "x%d := x%d + 1\n" % (i + 1, i), n) + "_ = x%d" % n),
    "globals": lambda n: "package p\n\nvar x0 = 1\n" + many(lambda i: "var x%d = x%d\n" % (i + 1, i), n),
    "aliases": lambda n: "package p\n\ntype T0 int\n" + many(lambda i: "type T%d T%d\n" % (i + 1, i), n) + "var a T%d\nvar b = a\n" % n,
    "functions": lambda n: "package p\n\nfunc f0(x int) int { return x }\n" + many(lambda i: "func f%d(x int) int { return f%d(x) }\n" % (i + 1, i), n),
    "errors": lambda n: "package p\n\nimport \"errors\"\n\nfunc f0() error { return errors.New(\"a\") }\n" + many(lambda i: "func f%d() error { return f%d() }\n" % (i + 1, i), n),
    "open": lambda n: "package p\n\nvar a = " + "(" * n + "\n",
    "openblock": lambda n: "package p\n\nfunc f() " + "{" * n + "\n",
    "openlit": lambda n: "package p\n\nvar a = " + "[]int{" * n + "\n",
}

def cc(b): return "int f(int x);\nvoid run(int x, int *v) {\n" + b + "\n}\n"
C = {
    "parens": lambda n: cc("int a = " + nest("(", "1", ")", n) + ";"),
    "calls": lambda n: cc("int a = " + nest("f(", "1", ")", n) + ";"),
    "sum": lambda n: cc("int a = x" + " + 1" * n + ";"),
    "minus": lambda n: cc("int a = " + "- " * n + "x;"),
    "casts": lambda n: cc("int a = " + "(int)" * n + "x;"),
    "ternary": lambda n: cc("int a = " + "x ? 1 : " * n + "2;"),
    "index": lambda n: cc("int a = v" + "[0]" * n + ";"),
    "fields": lambda n: "struct C { struct C *c; };\nvoid g(struct C *p) { struct C *a = p" + "->c" * n + "; }\n",
    "blocks": lambda n: cc(nest("{", "", "}", n)),
    "ifs": lambda n: cc(nest("if (x) {", "", "}", n)),
    "elseifs": lambda n: cc("if (x == 0) {}" + many(lambda i: " else if (x == %d) {}\n" % i, n)),
    "structs": lambda n: nest("struct {", "int a;", "} b;", n) + "\n",
    "pointers": lambda n: "int " + "*" * n + "a;\n",
    "declarators": lambda n: "int " + nest("(", "a", ")", n) + ";\n",
    "inits": lambda n: "int a[] = " + nest("{", "1", "}", n) + ";\n",
    "defines": lambda n: "#define A0 1\n" + many(lambda i: "#define A%d A%d\n" % (i + 1, i), n) + "int a = A%d;\n" % n,
    "conditions": lambda n: "#if 1\n" * n + "int a;\n" + "#endif\n" * n,
    "ifexpr": lambda n: "#if " + nest("(", "1", ")", n) + "\nint a;\n#endif\n",
    "ifsum": lambda n: "#if 1" + " + 1" * n + "\nint a;\n#endif\n",
    "macrocalls": lambda n: "#define M(x) x\nint a = " + nest("M(", "1", ")", n) + ";\n",
    "statements": lambda n: cc("int x0 = 1;" + many(lambda i: "int x%d = x%d + 1;\n" % (i + 1, i), n)),
    "typedefs": lambda n: "typedef int T0;\n" + many(lambda i: "typedef T%d T%d;\n" % (i, i + 1), n) + "T%d a;\n" % n,
    "functions": lambda n: "int f0(int x) { return x; }\n" + many(lambda i: "int f%d(int x) { return f%d(x); }\n" % (i + 1, i), n),
    "open": lambda n: "int a = " + "(" * n + "\n",
    "openblock": lambda n: "void f() " + "{" * n + "\n",
}
CPP = {**C,
    "types": lambda n: "template<class T> struct V { T t; };\n" + nest("V<", "int", ">", n) + " a;\nauto b = a;\n",
    "namespaces": lambda n: nest("namespace n {", "", "}", n) + "\n",
    "classes": lambda n: nest("class B {", "", "};", n) + "\n",
    "chain": lambda n: "struct C { C& m(); };\nvoid g(C& c) { auto& a = c" + ".m()" * n + "; }\n",
    "shifts": lambda n: "struct O { O& operator<<(int); };\nvoid g(O& o) { o" + " << 1" * n + "; }\n",
    "lambda": lambda n: cc("auto a = " + nest("[] {", "", "}", n) + ";"),
    "bases": lambda n: "struct C0 { int a; };\n" + many(lambda i: "struct C%d : C%d {};\n" % (i + 1, i), n) + "int b = C%d().a;\n" % n,
    "throws": lambda n: "void f0() { throw 1; }\n" + many(lambda i: "void f%d() { f%d(); }\n" % (i + 1, i), n),
    "openangle": lambda n: "V<" * n + "\n",
}
OBJC = {
    "messages": lambda n: "@interface A\n- (A *)m;\n@end\nvoid g(A *a) { A *b = " + nest("[", "a", " m]", n) + "; }\n",
    "blocks": lambda n: "void g() { id a = " + nest("^{", "", "}", n) + "; }\n",
    "arrays": lambda n: "void g() { id a = " + nest("@[", "@1", "]", n) + "; }\n",
    "parens": C["parens"], "ifs": C["ifs"], "sum": C["sum"], "open": C["open"], "openmessage": lambda n: "void g() { id a = " + "[" * n + "\n",
}
SWIFT = {
    "parens": lambda n: "let a = " + nest("(", "1", ")", n) + "\n",
    "calls": lambda n: "func f(_ x: Int) -> Int { return x }\nlet a = " + nest("f(", "1", ")", n) + "\n",
    "arrays": lambda n: "let a = " + nest("[", "1", "]", n) + "\n",
    "sum": lambda n: "let a = 1" + " + 1" * n + "\n",
    "minus": lambda n: "let a = " + "-(" * n + "1" + ")" * n + "\n",
    "chain": lambda n: "class C { func m() -> C { return self } }\nlet a = C()" + ".m()" * n + "\n",
    "optional": lambda n: "class C { var c: C? }\nlet a = C()" + ".c?" * n + ".c\n",
    "ternary": lambda n: "let x = true\nlet a = " + "x ? 1 : " * n + "2\n",
    "closures": lambda n: "let a = " + nest("{", "", "}", n) + "\n",
    "ifs": lambda n: "func g(x: Bool) {\n" + nest("if x {\n", "", "}\n", n) + "}\n",
    "elseifs": lambda n: "func g(x: Int) {\nif x == 0 {}" + many(lambda i: " else if x == %d {}" % i, n) + "\n}\n",
    "types": lambda n: "let a: " + nest("[", "Int", "]", n) + " = []\nlet b = a\n",
    "generics": lambda n: "let a: " + nest("Array<", "Int", ">", n) + " = []\nlet b = a\n",
    "optionals": lambda n: "let a: Int" + "?" * n + " = nil\nlet b = a\n",
    "classes": lambda n: nest("class B {", "", "}", n) + "\n",
    "strings": lambda n: "let a = " + nest('"\\(', "1", ')"', n) + "\n",
    "comments": lambda n: nest("/*", "", "*/", n) + "\nlet a = 1\n",
    "statements": lambda n: "let x0 = 1\n" + many(lambda i: "let x%d = x%d\n" % (i + 1, i), n),
    "open": lambda n: "let a = " + "(" * n + "\n",
    "openblock": lambda n: "func f() " + "{" * n + "\n",
}
SHELL = {
    "subst": lambda n: "a=" + nest("$(echo ", "x", ")", n) + "\n",
    "quoted": lambda n: "a=" + nest('"$(echo ', "x", ')"', n) + "\n",
    "params": lambda n: "a=" + nest("${a:-", "x", "}", n) + "\n",
    "arith": lambda n: "a=$((" + nest("(", "1", ")", n) + "))\n",
    "arithsum": lambda n: "a=$((1" + " + 1" * n + "))\n",
    "subshells": lambda n: nest("( ", "echo", " )", n) + "\n",
    "groups": lambda n: nest("{ ", "echo; ", "}; ", n) + "\n",
    "ifs": lambda n: nest("if true; then\n", "echo\n", "fi\n", n),
    "elifs": lambda n: "if true; then echo\n" + "elif true; then echo\n" * n + "fi\n",
    "whiles": lambda n: nest("while true; do\n", "echo\n", "done\n", n),
    "cases": lambda n: nest("case x in\n*)\n", "echo\n", ";;\nesac\n", n),
    "functions": lambda n: nest("f() {\n", "echo\n", "}\n", n),
    "pipes": lambda n: "echo" + " | cat" * n + "\n",
    "ands": lambda n: "echo" + " && echo" * n + "\n",
    "nots": lambda n: "! " * n + "true\n",
    "backticks": lambda n: "`" * n + "\n",
    "conds": lambda n: "[[ " + nest("( ", "-n x", " )", n) + " ]]\n",
    "vars": lambda n: "x0=1\n" + many(lambda i: "x%d=$x%d\n" % (i + 1, i), n),
    "heredocs": lambda n: many(lambda i: "cat <<A%d\n$(\n" % i, n),
    "open": lambda n: "a=" + "$(" * n + "\n",
}
TF = {
    "parens": lambda n: "locals {\n  a = " + nest("(", "1", ")", n) + "\n}\n",
    "calls": lambda n: "locals {\n  a = " + nest("max(", "1", ")", n) + "\n}\n",
    "lists": lambda n: "locals {\n  a = " + nest("[", "1", "]", n) + "\n}\n",
    "objects": lambda n: "locals {\n  a = " + nest("{ b = ", "1", " }", n) + "\n}\n",
    "sum": lambda n: "locals {\n  a = 1" + " + 1" * n + "\n}\n",
    "not": lambda n: "locals {\n  a = " + "!" * n + "true\n}\n",
    "ternary": lambda n: "locals {\n  a = " + "true ? 1 : " * n + "2\n}\n",
    "templates": lambda n: "locals {\n  a = " + nest('"${', "1", '}"', n) + "\n}\n",
    "fors": lambda n: "locals {\n  a = " + nest("[for x in [] : ", "1", "]", n) + "\n}\n",
    "blocks": lambda n: nest('b "x" {\n', "", "}\n", n),
    "index": lambda n: "locals {\n  b = []\n  a = local.b" + "[0]" * n + "\n}\n",
    "attrs": lambda n: "locals {\n  b = {}\n  a = local.b" + ".c" * n + "\n}\n",
    "locals": lambda n: "locals {\n  x0 = 1\n" + many(lambda i: "  x%d = local.x%d\n" % (i + 1, i), n) + "}\n",
    "types": lambda n: 'variable "a" {\n  type = ' + nest("list(", "string", ")", n) + "\n}\n",
    "open": lambda n: "locals {\n  a = " + "(" * n + "\n",
    "openblock": lambda n: "b {\n" * n,
}
JSON = {
    "arrays": lambda n: nest("[", "1", "]", n) + "\n",
    "objects": lambda n: nest('{"a": ', "1", "}", n) + "\n",
    "wide": lambda n: "[" + "1, " * n + "1]\n",
    "keys": lambda n: "{" + many(lambda i: '"k%d": %d,\n' % (i, i), n) + '"z": 1}\n',
    "open": lambda n: "[" * n + "\n",
    "openobject": lambda n: '{"a": ' * n + "\n",
}
YAML = {
    "flow": lambda n: "a: " + nest("[", "1", "]", n) + "\n",
    "flowmap": lambda n: "a: " + nest("{b: ", "1", "}", n) + "\n",
    "maps": lambda n: "".join(" " * i + "a:\n" for i in range(n)) + " " * n + "b: 1\n",
    "seqs": lambda n: "- " * n + "1\n",
    "wide": lambda n: many(lambda i: "k%d: %d\n" % (i, i), n),
    "anchors": lambda n: "a0: &a0 [1]\n" + many(lambda i: "a%d: &a%d [*a%d, *a%d]\n" % (i + 1, i + 1, i, i), n),
    "tags": lambda n: "a: " + "!a " * n + "1\n",
    "open": lambda n: "a: " + "[" * n + "\n",
}
TOML = {
    "arrays": lambda n: "a = " + nest("[", "1", "]", n) + "\n",
    "tables": lambda n: "a = " + nest("{ b = ", "1", " }", n) + "\n",
    "dots": lambda n: "a" + ".a" * n + " = 1\n",
    "headers": lambda n: "[a" + ".a" * n + "]\nb = 1\n",
    "wide": lambda n: many(lambda i: "k%d = %d\n" % (i, i), n),
    "sections": lambda n: many(lambda i: "[s%d]\na = 1\n" % i, n),
    "open": lambda n: "a = " + "[" * n + "\n",
}
MD = {
    "quotes": lambda n: "> " * n + "a\n",
    "lists": lambda n: "- " * n + "a\n",
    "nested": lambda n: "".join("  " * i + "- a\n" for i in range(n)),
    "links": lambda n: nest("[", "a", "](b)", n) + "\n",
    "brackets": lambda n: "[" * n + "\n",
    "images": lambda n: "![" * n + "a" + "](b)" * n + "\n",
    "emphasis": lambda n: nest("*", "a", "*", n) + "\n",
    "mixed": lambda n: "*a _b " * n + "\n",
    "closers": lambda n: "a* b_ " * n + "\n",
    "ticks": lambda n: many(lambda i: "`" * (i % 200 + 1) + " ", n) + "\n",
    "angles": lambda n: "<" * n + "\n",
    "headings": lambda n: many(lambda i: "# a\n\n", n),
    "refs": lambda n: many(lambda i: "[a%d]: b\n" % i, n) + "[a0]\n",
    "tables": lambda n: "|a" * n + "|\n" + "|-" * n + "|\n" + "|b" * n + "|\n",
}
HELM = {
    "ifs": lambda n: nest("{{ if .Values.a }}\n", "a: 1\n", "{{ end }}\n", n),
    "elseifs": lambda n: "{{ if .Values.a }}\n" + "{{ else if .Values.a }}\n" * n + "{{ end }}\n",
    "ranges": lambda n: nest("{{ range .Values.a }}\n", "a: 1\n", "{{ end }}\n", n),
    "parens": lambda n: "a: {{ " + nest("(", "print 1", ")", n) + " }}\n",
    "pipes": lambda n: "a: {{ 1" + " | quote" * n + " }}\n",
    "fields": lambda n: "a: {{ .Values" + ".a" * n + " }}\n",
    "open": lambda n: "a: {{ " + "(" * n + "\n",
    "openif": lambda n: "{{ if .Values.a }}\n" * n,
}

LANGS = {
    "python": ("a.py", PY, {}), "starlark": ("a.bzl", STAR, {"MODULE.bazel": "module(name = 'm')\n", "BUILD.bazel": ""}),
    "rust": ("src/lib.rs", RUST, {"Cargo.toml": '[package]\nname = "m"\nversion = "0.1.0"\nedition = "2021"\n'}),
    "java": ("A.java", JAVA, {}), "go": ("a.go", GO, {"go.mod": "module m\n\ngo 1.22\n"}), "c": ("a.c", C, {}), "cpp": ("a.cpp", CPP, {}),
    "objc": ("a.m", OBJC, {}), "swift": ("a.swift", SWIFT, {}), "shell": ("a.sh", SHELL, {}), "terraform": ("a.tf", TF, {}),
    "json": ("a.json", JSON, {}), "yaml": ("a.yaml", YAML, {}), "toml": ("a.toml", TOML, {}), "markdown": ("a.md", MD, {}),
    "helm": ("templates/a.yaml", HELM, {"Chart.yaml": "apiVersion: v2\nname: c\nversion: 0.1.0\n", "values.yaml": "a: []\n"}),
}
ASKS = ["hover", "completion", "definition", "signatureHelp", "documentHighlight", "references"]

# Code that is wrong at any depth.
WRONG = set("rust/question rust/index rust/patterns rust/bangs rust/useparts rust/paths go/index shell/heredocs terraform/index terraform/attrs yaml/tags".split())

def cpu():
    """What the children of this process took so far: others may be keeping the machine busy."""
    u = resource.getrusage(resource.RUSAGE_CHILDREN); return u.ru_utime + u.ru_stime

def ask(tool, root, path, text, env, limit):
    out = []
    def put(m):
        b = json.dumps({"jsonrpc": "2.0", **m}).encode(); out.append(b"Content-Length: %d\r\n\r\n" % len(b) + b)
    doc = {"textDocument": {"uri": "file://" + path}}
    put({"id": "init", "method": "initialize", "params": {"rootUri": "file://" + root, "capabilities": {"textDocument": {"semanticTokens": {"requests": {"full": True}}}}, "initializationOptions": {"hints": {"types": True, "parameters": True, "closures": True, "chains": True}}}})
    put({"method": "initialized", "params": {}})
    put({"method": "textDocument/didOpen", "params": {"textDocument": {"uri": "file://" + path, "version": 1, "text": text, "languageId": ""}}})
    rows = text.split("\n"); spots = []
    for at in {0, len(text) // 4, len(text) // 2, max(0, len(text) - 2)}:
        m = re.compile(r"\w").search(text, at) or re.compile(r"\w").search(text)
        at = m.start() if m else at
        head = text[:at]; spots.append((head.count("\n"), at - (head.rfind("\n") + 1)))
    names = {}
    def req(what, params): k = len(names); names[k] = what; put({"id": k, "method": "textDocument/" + what, "params": {**doc, **params}})
    whole = {"start": {"line": 0, "character": 0}, "end": {"line": len(rows), "character": 0}}
    req("inlayHint", {"range": whole})
    for l, c in spots:
        for w in ASKS: req(w, {"position": {"line": l, "character": c + (1 if w in ("completion", "signatureHelp") else 0)}, "context": {"includeDeclaration": True}})
    req("selectionRange", {"positions": [{"line": l, "character": c} for l, c in spots]})
    for w in ("documentSymbol", "foldingRange", "semanticTokens/full"): req(w, {})
    put({"id": "bye", "method": "shutdown"}); put({"method": "exit"})
    t = cpu()
    p = subprocess.Popen([tool, "serve", "--root", root, "--mode", "source"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    try: raw, err = p.communicate(b"".join(out), timeout=limit)
    except subprocess.TimeoutExpired: p.kill(); raw, err = p.communicate(); return "hung", limit, last(raw, names)
    if p.returncode != 0: return why(p.returncode, err), cpu() - t, last(raw, names)
    return "", cpu() - t, ""

def last(raw, names):
    ids = [int(x) for x in re.findall(rb'"id":(\d+)', raw)]
    return "at " + names.get(max(ids) + 1 if ids else 0, "the start")

def why(code, err):
    e = err.decode(errors="replace")
    # Development builds name their functions.
    at = list(dict.fromkeys(re.findall(r"#\d+ (?:\w+?\.)?([\w.]+) \(", e)))
    return "%s %s" % (signal.Signals(-code).name if code < 0 else "exit %d" % code, " < ".join(at[:8]) or e.strip().replace("\n", " ")[:200])

def one(job):
    tool, lang, form, n, way, slow, limit = job
    name, forms, more = LANGS[lang]
    text = forms[form](n)
    if len(text) > 60_000_000: return job, "", 0, ""
    root = tempfile.mkdtemp(prefix="deep-", dir=os.environ.get("DEEP_TMP") or None)
    root = os.path.realpath(root)
    try:
        for f, t in {**more, name: text}.items():
            os.makedirs(os.path.dirname(os.path.join(root, f)), exist_ok=True); open(os.path.join(root, f), "w").write(t)
        env = {**os.environ, "LANGSERVE_NO_CACHE": "1", "LANGSERVE_CACHE": os.path.join(root, ".cache")}
        if way == "serve": bad, dt, note = ask(tool, root, os.path.join(root, name), text, env, limit)
        else:
            t0 = cpu(); note = ""
            try:
                r = subprocess.run([tool, "check", "--root", root], capture_output=True, timeout=limit, env=env); dt = cpu() - t0
                bad = why(r.returncode, r.stderr) if r.returncode not in (0, 1) else ""
                if not bad and not form.startswith("open") and lang + "/" + form not in WRONG:
                    e = re.findall(r":\d+:\d+: (?:error|warning): .*", r.stdout.decode(errors="replace"))
                    if e: note = "fault " + e[0][:160]
            except subprocess.TimeoutExpired: bad, dt = "hung", limit
        if not bad and dt > slow: bad = "slow"
        return job, bad, dt, note
    finally: shutil.rmtree(root, ignore_errors=True)

def main():
    a = sys.argv[1:]; opt = {"--depths": "50,1000,10000,100000", "--slow": "1", "--jobs": "2", "--ways": "check,serve", "--limit": "20"}
    rest = []
    while a:
        x = a.pop(0)
        if x in opt: opt[x] = a.pop(0)
        elif x.startswith("--"): sys.exit(__doc__)
        else: rest.append(x)
    if not rest: sys.exit(__doc__)
    tool = os.path.abspath(rest[0]); picks = rest[1:] or list(LANGS)
    jobs = []
    for p in picks:
        l, _, f = p.partition("/")
        for form in LANGS[l][1]:
            if not f or f == form:
                for n in map(int, opt["--depths"].split(",")):
                    for w in opt["--ways"].split(","): jobs.append((tool, l, form, n, w, float(opt["--slow"]), float(opt["--limit"])))
    bad = 0
    with concurrent.futures.ProcessPoolExecutor(int(opt["--jobs"])) as ex:
        for (_, l, form, n, w, *_), what, dt, note in ex.map(one, jobs):
            if what or note: bad += bool(what); print("%-28s %6d %-5s %6.2fs  %s %s" % (l + "/" + form, n, w, dt, what, note), flush=True)
    print("%d asked, %d bad" % (len(jobs), bad)); sys.exit(bad > 0)

if __name__ == "__main__": main()
