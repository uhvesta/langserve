#!/usr/bin/env python3
"""Refuses slow tests among those added since BASE (default origin/main). The rules: .claude/skills/fast-tests/SKILL.md
usage: fast_tests.py [BASE] [--no-run | --results FILE]; FILE: what `blood test engine --json` said, then nothing is run again
BLOOD=the compiler to run (default ~/.local/share/blood-fast/blood, else blood)"""
import json, os, re, subprocess, sys
argv = sys.argv[1:]; results = None
if "--results" in argv: i = argv.index("--results"); results = os.path.abspath(argv[i + 1]); del argv[i:i + 2]
# Tests of these names reach only a file system in memory and the like, and Blood is told to keep their results all the same.
os.environ.setdefault("BLOOD_CACHE_HERMETIC", "python/,starlark/")
args = [a for a in argv if not a.startswith("--")]; base = args[0] if args else "origin/main"
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
def git(*a): return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout
fork = git("merge-base", base, "HEAD").strip(); bad, slow = [], []
START = re.compile(r'^test "([^"]+)"(.*)$', re.M)
def tests(text):
    """name -> text, for each `test` of a file."""
    ms = list(START.finditer(text)); return {m[1]: text[m.start():re.compile(r"^\}[^\n]*$", re.M).search(text, m.end() - 1).end() if not m[2].rstrip().endswith("}") else m.end()] for m in ms}
def code(t):
    """A test without the sources it holds as strings, and without comments."""
    return re.sub(r"//[^\n]*", "", re.sub(r'r(#+)".*?"\1|"(?:[^"\\]|\\.)*"', '""', t, flags=re.S))
new = {}; native = set()
files = git("diff", "--name-only", "--diff-filter=AMR", fork, "--", "*_tests.blood").split() + git("ls-files", "-o", "--exclude-standard", "--", "*_tests.blood").split()
for f in git("ls-files", "engine/spec").split() + files:
    if f.endswith("_tests.blood") and os.path.exists(f): native |= set(START.findall(open(f).read()) and [m[0] for m in START.findall(open(f).read())])
before = set(re.findall(r'^[^:]*:[^:]*:test "([^"]+)"', subprocess.run(["git", "grep", "-e", '^test "', fork, "--", "*_tests.blood"], capture_output=True, text=True).stdout, re.M))
for f in sorted(set(files)):
    for n, t in tests(open(f).read()).items():
        if n not in before: new[n] = (f, t)
OUT = [(r"Workspace\.open", "opens a workspace; call a `*_case` or the function itself"), (r"System(Fs|Process|Env|Clock|Random|Net)\b|std\.sys\.Command|\btmp_?dir\b|/tmp/", "touches the system; pass file texts as values (a `std.sys.MemFs` test is never kept)"), (r"\bsleep\(|monotonic", "depends on time")]
for n, (f, t) in new.items():
    m = re.search(r"// slow: (\S.*)", "\n".join(t.split("\n")[:2])); c = code(t)
    if m: slow.append("%s: %s" % (n, m[1])); continue
    for rx, why in OUT:
        if re.search(rx, c): bad.append("%s (%s): %s" % (n, f, why))
    if "assert" not in c: bad.append("%s (%s): expects nothing" % (n, f))
have = set(re.findall(r"^([^:#\s]+):\s*\S", open("tests/spec/ON_DISK.txt").read(), re.M)) if os.path.exists("tests/spec/ON_DISK.txt") else set()
old = {"/".join(p.split("/")[2:4]) for p in git("ls-tree", "-r", "--name-only", fork, "tests/spec").split("\n")}
now = {"/".join(p.split("/")[2:4]) for p in (git("ls-files", "tests/spec") + git("ls-files", "-o", "--exclude-standard", "tests/spec")).split("\n") if p.count("/") >= 3}
for c in sorted(now - old):
    n = re.sub(r"\.\w+$", "", c)
    if n not in native and n not in have: bad.append("tests/spec/%s: write it as a native test, or say in tests/spec/ON_DISK.txt why it needs the disk" % c)
run = sorted(n for n in new if new[n][0].startswith("engine/") and not any(s.startswith(n + ": ") for s in slow))
def said(path):
    """Passed and kept, from one run of the whole suite: a result is kept unless its tier is HostEffectful and its name is not one Blood was told about."""
    d = json.loads(next(l for l in open(path) if l.startswith('{"route"'))); by = {c["name"].removeprefix("langserve."): c for c in d["choices"]}
    told = tuple(x for x in os.environ["BLOOD_CACHE_HERMETIC"].split(",") if x)
    gone = [n for n in run if n not in by]; wrong = [n for n in run if n in by and (by[n]["refusal"] or (by[n]["observation"] or {}).get("stop") != "Complete")]
    lost = [n for n in run if n in by and by[n]["tier"] == "HostEffectful" and not by[n]["cached"] and not n.startswith(told)]
    if gone or wrong: bad.append("new tests that did not run or did not pass: " + ", ".join(gone + wrong)[:1500])
    if lost: bad.append("%d would run again though nothing changed, so they reach the system, a clock, a lock or the environment: %s" % (len(lost), ", ".join(lost)[:1500]))
if run and not bad and results: said(results)
elif run and not bad and "--no-run" not in argv:
    fast = os.path.expanduser("~/.local/share/blood-fast/blood"); exe = os.environ.get("BLOOD") or (fast if os.path.exists(fast) else "blood")
    def go():
        ks = [x for n in run for x in ("-k", "langserve." + n)]
        r = subprocess.run([exe, "test", "engine", *ks, "--exact", "--timeout", "150"], capture_output=True, text=True, env={**os.environ, "BLOOD_CACHE_RUN_DEPENDENT": "1"}); o = r.stdout + r.stderr
        return {k: int(v) for k, v in re.findall(r"(\w+)=(\d+)", next((l for l in reversed(o.split("\n")) if "picked=" in l), ""))}, o
    c, o = go()
    if c.get("picked", 0) < len(run) or c.get("failed") or c.get("refused"): bad.append("the new tests do not all pass\n" + o[-1500:])
    else:
        c, o = go()  # nothing changed: every result must be a kept one
        ran = [n for n in run if re.search(r"^langserve\.%s \((?![^\n]*cached)" % re.escape(n), o, re.M)]
        if c.get("executed"): bad.append("%d ran again though nothing changed, so they reach the system, a clock, a lock or the environment: %s" % (c["executed"], ", ".join(ran) or o[-800:]))
for s in slow: print("slow by its own word:", s)
for b in bad: print("refused:", b)
print("%d new tests, %d refused" % (len(new), len(bad))); sys.exit(1 if bad else 0)
