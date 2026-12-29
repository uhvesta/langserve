#!/usr/bin/env python3
"""The inner loop in one command: build, then only the cases named.

    it.py [CASE...] [-k TEXT]... [--no-build] [-o BIN] [-q]
A CASE is a directory below tests/spec or a part of its path: rust/closures, tests/spec/go/generics/order, python.
-k TEXT runs the engine tests whose name holds TEXT. Prints the seconds spent waiting for a place, building and testing,
then what was right, wrong (a false error, a wrong type or definition, a crash) and unknown (nothing said). Exits 1 when anything
was not right, 2 when it did not build. BLOOD: the command to build with (default: blood)."""
import os, re, subprocess, sys, time
ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip() or os.getcwd()
BLOOD = os.environ.get("BLOOD") or "blood"
a, cases, texts, out, build, quiet = sys.argv[1:], [], [], "build/dev", True, False
while a:
    x = a.pop(0)
    if x in ("-h", "--help"): sys.exit(__doc__)
    elif x == "-k": texts.append(a.pop(0))
    elif x == "-o": out = a.pop(0)
    elif x == "--no-build": build = False
    elif x == "-q": quiet = True
    else: cases.append(x)
os.chdir(ROOT)

def where(c):
    for d in (c, "tests/spec/" + c):
        if os.path.isdir(d): return [d]
    hit = sorted(b for b, ds, _ in os.walk("tests/spec") if c in b)
    hit = [h for h in hit if not any(h != o and h.startswith(o + "/") for o in hit)]
    return hit or sys.exit("no case under tests/spec holds: " + c)

def blood(*c):
    """Runs Blood; gives its exit, what it said, the seconds waited for a place and those of work."""
    t = time.time(); r = subprocess.run([BLOOD, *c], capture_output=True, text=True); o = r.stdout + r.stderr
    w = sum(int(x) for x in re.findall(r"\(waited (\d+) s for a place\)\n?", o)); return r.returncode, re.sub(r"\(waited .*\)\n?", "", o), w, time.time() - t - w

tops = [d for c in cases for d in where(c)]; waited = built = tested = 0.0; right = wrong = unknown = 0; bad = False
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
if build:
    c, o, waited, built = blood("build", "app.main", "--dev", "-o", out)
    if c: print(o[-6000:]); print("it: waited %.0f s, build FAILED after %.1f s" % (waited, built)); sys.exit(2)
if tops:
    t = time.time(); r = subprocess.run([sys.executable, "tests/errors/score.py", out, "-v", *tops], capture_output=True, text=True); tested += time.time() - t
    rows = re.findall(r"^\S+ +(\d+) +(\d+) of +(\d+) +(\d+) +(\d+) of +(\d+) +(\d+) of +(\d+) +(\d+)$", r.stdout, re.M)
    if len(rows) != len(tops): print(r.stdout[-3000:] + r.stderr[-3000:]); sys.exit("it: the cases did not run")
    n = [sum(int(x[i]) for x in rows) for i in range(9)]
    silent = len(re.findall(r"^  \S+: (?:type|def) .*, got nothing$", r.stdout, re.M)); lost = n[5] - n[4] + n[7] - n[6]
    right += n[1] + n[4] + n[6]; unknown += n[2] - n[1] + silent; wrong += n[3] + n[8] + lost - silent
    notes = [l for l in r.stdout.split("\n") if l.startswith("  ") and not l.startswith("  by default")]
    if notes and not quiet: print("\n".join(notes))
if texts:
    c, o, w, s = blood("test", "engine", *[y for x in texts for y in ("-k", x)], "--timeout", "120"); waited += w; tested += s; bad = c != 0
    print(o.strip()[-4000:] if c else o.strip().split("\n")[-1])
print("it: waited %.0f s, built %.1f s, tested %.1f s | cases: right %d, wrong %d, unknown %d%s" % (waited, built, tested, right, wrong, unknown, "" if not texts else ", engine tests FAILED" if bad else ", engine tests pass"))
sys.exit(1 if bad or wrong or unknown else 0)
