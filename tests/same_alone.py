"""What is reported about a file must not depend on what was checked with it.

    python3 tests/same_alone.py build/langserve PROJECT [FILES [SEED [WHAT]]]

Checks PROJECT as a whole and then some of its Python files one by one, in random order, and
compares the reports letter by letter. WHAT is `all` (default) or `certain`. Reads PROJECT only."""
import os, random, re, subprocess, sys

tool, root = os.path.abspath(sys.argv[1]), os.path.realpath(sys.argv[2])
many = int(sys.argv[3]) if len(sys.argv) > 3 else 40
rnd = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
what = sys.argv[5] if len(sys.argv) > 5 else "all"


def check(*path):
    r = subprocess.run([tool, "check", *path, "--checks", what, "--root", root], capture_output=True, text=True, env={**os.environ, "LANGSERVE_NO_CACHE": "1"})
    by = {}
    for l in r.stdout.split("\n"):
        m = re.match(r"(.+?):\d+:\d+: ", l)
        if m: by.setdefault(os.path.join(root, m[1]), []).append(l)
    return by


whole = check()
names = sorted(p for p in whole if p.endswith(".py"))
bad = lines = 0
for p in rnd.sample(names, min(many, len(names))):
    alone = check(p).get(p, [])
    lines += len(alone)
    if sorted(alone) == sorted(whole[p]): continue
    bad += 1
    for l in sorted(set(alone) ^ set(whole[p]))[:4]: print("alone" if l in alone else "whole", l[len(root) + 1:] if l.startswith(root) else l)
print("%d files, %d reports, %d files reported on otherwise" % (min(many, len(names)), lines, bad))
sys.exit(bad > 0)
