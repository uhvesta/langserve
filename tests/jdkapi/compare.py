#!/usr/bin/env python3
"""Compares what `jdkapi` (java_frontend/tool) reads of a JDK with what the compiler of that JDK says of the same release.

    blood build java_frontend.tool.main -o build/jdkapi
    python3 tests/jdkapi/compare.py build/jdkapi JAVA_HOME [-r 8,11,17,21,24] [-m java.base,...|all] [-v N]

Release 0 is the JDK without `--release`. A class or member counts when it is public or protected, and so is all around it,
in a package that a program without a module can name. Compared are names, erased descriptors, flags (deprecation among them),
supertypes, exceptions, record components and constants, by `javax.lang.model`; and with JDK 24 or later, by
`java.lang.classfile`, bridges and other synthetic methods, and what is preview, restricted, value-based or signature
polymorphic. Exits 1 when something differs."""
import argparse, collections, os, subprocess, sys, tempfile, zipfile

MODULES = "java.base,java.logging,java.sql,java.xml,java.desktop"
HERE = os.path.dirname(os.path.abspath(__file__))
ACC = 0xfff
DEPRECATED = 0x30000
RAW = 0x7c0000


def java(home, name, classes, release, args, text):
    if not os.path.exists(f"{classes}/{name}.class"):
        subprocess.run([home + "/bin/javac", "-d", classes, f"{HERE}/{name}.java"], check=True)
    r = subprocess.run([home + "/bin/java", "-cp", classes, name, str(release), *args], input=text, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr)
    return r.stdout


def packages(home):
    """`module/package` of release 8."""
    out = set()
    for n in zipfile.ZipFile(home + "/lib/ct.sym").namelist():
        w = n.split("/")
        if "8" in w[0] and "-" not in w[0] and n.endswith(".sig"): out.add(w[1] + "/" + ".".join(w[2:-1]))
    return "\n".join(sorted(out))


def read(text):
    """What is there by kind and name, with its flags; the marks apart; and the synthetic methods."""
    model, marks, hidden = {}, {}, {}
    for l in text.splitlines():
        w = l.split(" ")
        if w[0] == "C":
            f = int(w[2])
            # A class file says of an enum, interface, annotation and record what the model says by its kind.
            model[("C", w[1])] = (f & (0x7ff & ~0x220 | DEPRECATED), w[3], w[4], *w[5:])
            marks[(w[1],)] = f & RAW
        elif w[0] == "M":
            f = int(w[4])
            if f & 0x1000: hidden[(w[1], w[2], w[3])] = (f & (0xffff | DEPRECATED), w[5]); continue
            model[("M", w[1], w[2], w[3])] = (f & (ACC | DEPRECATED), w[5])
            marks[tuple(w[1:4])] = f & RAW
        elif w[0] == "F":
            model[("F", w[1], w[2], w[3])] = (int(w[4]) & (ACC | DEPRECATED), " ".join(w[5:]))
            marks[tuple(w[1:4])] = int(w[4]) & RAW
        elif w[0] == "X": marks[tuple(w[1:-1])] = int(w[-1])
        elif w[0] == "H": hidden[tuple(w[1:4])] = (int(w[4]), w[5])
        else: model[("?", l)] = ()
    return model, {k: v for k, v in marks.items() if v}, hidden


def differ(what, want, got, most):
    missing, extra = [k for k in want if k not in got], [k for k in got if k not in want]
    other = [k for k in want if k in got and got[k] != want[k]]
    for name, ks in (("missing", missing), ("not in javac", extra), ("different", other)):
        for k in ks[:most]: print("   ", what, name, *k, want.get(k, ""), got.get(k, ""))
    return f"{what} missing {len(missing)}, extra {len(extra)}, different {len(other)}", len(missing) + len(extra) + len(other)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tool"); p.add_argument("home")
    p.add_argument("-r", default="8,11,17,21,24"); p.add_argument("-m", default=MODULES); p.add_argument("-v", type=int, default=5)
    a = p.parse_args()
    version = int(next(l for l in open(a.home + "/release") if l.startswith("JAVA_VERSION=")).split('"')[1].split(".")[0])
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for r in map(int, a.r.split(",")):
            mods = [] if a.m == "all" else a.m.split(",")
            want, _, _ = read(java(a.home, "JdkApi", tmp, r, mods, packages(a.home) if r == 8 else ""))
            ours = subprocess.run([a.tool, a.home, str(r), *mods], capture_output=True, text=True).stdout
            got, marks, hidden = read(ours)
            n = collections.Counter(k[0] for k in want)
            said, b = differ("api", want, got, a.v)
            bad += b
            line = f"release {r or 'none'}: {n['C']} classes, {n['M']} methods, {n['F']} fields, {sum(1 for k, v in want.items() if k[0] == 'F' and v[1])} constants; {said}"
            if version >= 24:
                _, m, h = read(java(a.home, "RawApi", tmp, r, [], "\n".join(k[1] for k in want if k[0] == "C")))
                # Of members that nobody can use only the class file knows.
                m = {k: v for k, v in m.items() if len(k) == 1 or ("M", *k) in want or ("F", *k) in want}
                s1, b1 = differ("marks", m, marks, a.v); s2, b2 = differ("synthetic", h, hidden, a.v)
                line += f"; {len(m)} {s1}; {len(h)} {s2}"
                bad += b1 + b2
            print(line)
    return bad > 0


sys.exit(main())
