"""What is reported about a file must not depend on what was checked with it.

    python3 tests/same_alone.py build/langserve PROJECT [FILES [SEED [WHAT]]]

Checks PROJECT as a whole and then some of its Python files one by one, in random order, and
compares the reports letter by letter. WHAT is `all` (default) or `certain`. Reads PROJECT only.

    python3 tests/same_alone.py build/langserve PROJECT FILES SEED names [@LIST | .EXT]

Compares what every name leads to and its type instead, for the files in LIST or with extension EXT
(default `.rs`): asked for in order, in reverse, shuffled, and FILES of them alone."""
import collections, concurrent.futures, os, random, re, subprocess, sys, tempfile

tool, root = os.path.abspath(sys.argv[1]), os.path.realpath(sys.argv[2])
many = int(sys.argv[3]) if len(sys.argv) > 3 else 40
rnd = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
what = sys.argv[5] if len(sys.argv) > 5 else "all"


def trace(paths):
    with tempfile.NamedTemporaryFile("w") as f:
        f.write("\n".join(paths)); f.flush()
        r = subprocess.run([tool, "trace", "@" + f.name, "--root", root, "--mode", "source"], capture_output=True, text=True, env={**os.environ, "LANGSERVE_NO_CACHE": "1"})
    if r.returncode not in (0, 1): sys.exit("trace: exit %d %s" % (r.returncode, r.stderr[-300:]))
    out = collections.defaultdict(dict)
    for l in r.stdout.split("\n"):
        c = l.split("\t")
        if len(c) == 6: out[c[0]][int(c[1])] = tuple(c[2:])
    return out


def names(which):
    if which.startswith("@"): paths = [os.path.join(root, l) for l in open(which[1:]).read().split("\n") if l]
    else: paths = [os.path.join(root, l) for l in subprocess.run(["git", "ls-files", "*" + which], cwd=root, capture_output=True, text=True).stdout.split("\n") if l]
    mixed = rnd.sample(paths, len(paths))
    jobs = [("reverse", paths[::-1]), ("shuffled", mixed)] + [("alone", [p]) for p in sorted(rnd.sample(paths, min(many, len(paths))))]
    base = trace(paths)
    total, bad, short = collections.Counter(), collections.defaultdict(list), lambda x: x.replace(root + "/", "")
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("LS_JOBS", "2"))) as pool:
        for (how, _), got in zip(jobs, pool.map(lambda j: trace(j[1]), jobs)):
            for p in got:
                src = open(p, "rb").read()
                for at in sorted(set(got[p]) | set(base.get(p, {}))):
                    total[how] += 1
                    a, b = base.get(p, {}).get(at), got[p].get(at)
                    if a != b: bad[how].append("%s:%d: in order %s, %s %s" % (short(p), src.count(b"\n", 0, at) + 1, a and short(" ".join(a)), how, b and short(" ".join(b))))
    for how in total:
        for l in bad[how][:int(os.environ.get("SHOW", "8"))]: print(l)
        print("%s: %d of %d names answered otherwise, in %d files" % (how, len(bad[how]), total[how], len({l.split(":")[0] for l in bad[how]})))
    sys.exit(any(bad.values()))


def check(*path):
    r = subprocess.run([tool, "check", *path, "--checks", what, "--root", root], capture_output=True, text=True, env={**os.environ, "LANGSERVE_NO_CACHE": "1"})
    by = {}
    for l in r.stdout.split("\n"):
        m = re.match(r"(.+?):\d+:\d+: ", l)
        if m: by.setdefault(os.path.join(root, m[1]), []).append(l)
    return by


if what == "names": names(sys.argv[6] if len(sys.argv) > 6 else ".rs")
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
