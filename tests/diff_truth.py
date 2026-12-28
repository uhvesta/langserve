"""`langserve diff` against the truth: the difference of two full checks, each on a checkout of its own.

    python3 tests/diff_truth.py build/langserve REPO [COMMITS [LANG...]]

REPO is a git clone with history; it is only read. For the last COMMITS (default 25) commits of its first-parent
line that touch a source file (of the extensions LANG, when given) three things are asked, all without anything kept:
`check` of the commit, `check` of its parent, and `diff PARENT` in the commit's checkout. What must hold, with the
renames that git tells:
 1 every error told as new is one of now, at that place; every one told as gone is one of the base, at that place;
 2 what is left of the two lists after taking those away is the same: each error of now that was not told has its
   partner in the base, by file, code and message, and the other way round;
 3 nothing is told twice: no pair of a new and a gone error with the same code and message on a line that git calls unchanged.
Exits 1 when one does not. `DIFF_KEEP=1` leaves what is kept on, so that `diff` starts from the results of the check before.
`DIFF_RANGE=1` asks for `PARENT..COMMIT` from a third checkout, which stands at the oldest of the commits."""
import collections, json, os, re, shutil, subprocess, sys, tempfile, time

tool, repo = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
most = int(sys.argv[3]) if len(sys.argv) > 3 else 25
exts = tuple("." + e.lstrip(".") for e in sys.argv[4:]) or (".go", ".java", ".py", ".pyi", ".rs", ".bzl", ".bazel")
work = os.path.realpath(tempfile.mkdtemp(prefix="langserve-truth-", dir=os.environ.get("DIFF_WORK")))
LINE = re.compile(r"^\s*(\S.*?):(\d+):(\d+): (error|warning|info|hint): (.*) \[([^\]]*)\]$")
keep, ranged = os.environ.get("DIFF_KEEP") == "1", os.environ.get("DIFF_RANGE") == "1"


def git(*a, at=repo): return subprocess.run(["git", "-C", at, *a], capture_output=True, text=True, errors="replace", check=True).stdout


def run(root, *a, cache=False):
    env = {**os.environ, "LANGSERVE_CACHE": work + "/cache"}
    if not cache: env["LANGSERVE_NO_CACHE"] = "1"
    t = os.times(); w = time.time()
    r = subprocess.run([tool, *a, "--root", root], capture_output=True, text=True, errors="replace", env=env)
    u = os.times()
    if r.returncode not in (0, 1) or r.returncode and a[0] == "diff": sys.exit("exit %d of %s in %s: %s %s" % (r.returncode, a, root, r.stdout[-500:], r.stderr[-2000:]))
    return r.stdout, (u.children_user + u.children_system) - (t.children_user + t.children_system), time.time() - w


def errors(text): return [(m[1], int(m[2]), int(m[3]), m[6], m[5]) for l in text.split("\n") if (m := LINE.match(l))]


def lines_of(a, b, was, now):
    """Which line of `was` in commit a is which of `now` in b, for lines git calls the same."""
    if was == now and not git("diff", "--no-ext-diff", "--name-only", a, b, "--", now): return lambda l: l
    hunks = [tuple(int(x) if x else 1 for x in m) for m in re.findall(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", git("diff", "--no-ext-diff", "-U0", "-M50%", a, b, "--", was, now), re.M)]
    def to(l):
        off = 0
        for (o, n, p, m) in hunks:
            if n == 0: o += 1
            if m == 0: p += 1
            if l < o: break
            if l < o + n: return None
            off = (p + m) - (o + n)
        return l + off
    return to


def main():
    cs = [c for c in git("log", "--first-parent", "--format=%H", "-n", str(most * 6)).split() if git("rev-list", "--parents", "-n1", c).count(" ")]
    todo = []
    for c in cs:
        if len(todo) == most: break
        if any(p.endswith(exts) for p in git("diff", "--name-only", c + "^", c).split("\n")): todo.append(c)
    for d in ("a", "b") + (("r",) if ranged else ()): git("worktree", "prune"); subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", repo, work + "/" + d], check=True)
    if ranged: git("checkout", "-q", "--detach", todo[-1], at=work + "/r")
    bad = said = there = 0; cpu = [0.0, 0.0]; walls = [0.0, 0.0]; last = (None, None)
    for c in todo:
        p = git("rev-parse", c + "^").strip()
        why = []
        git("checkout", "-q", "--detach", "-f", c, at=work + "/b"); git("clean", "-qfdx", at=work + "/b")
        if last[0] == c: now = last[1]
        else:
            o, t, w = run(work + "/b", "check"); cpu[0] += t; walls[0] += w; now = errors(o)
        git("checkout", "-q", "--detach", "-f", p, at=work + "/a"); git("clean", "-qfdx", at=work + "/a")
        o, t, w = run(work + "/a", "check"); cpu[0] += t; walls[0] += w; was = errors(o); last = (p, was)
        o, t, w = run(work + "/r", "diff", p + ".." + c) if ranged else run(work + "/b", "diff", p, cache=keep); cpu[1] += t; walls[1] += w
        head, _, rest = o.partition("\n")
        new, _, gone = rest.partition("\ngone\n") if not rest.startswith("gone\n") else ("", "", rest)
        fresh, gone = errors(new), errors(gone)
        names = {}
        for l in git("diff", "--name-status", "-M50%", p, c).split("\n"):
            f = l.split("\t")
            if f[0].startswith("R"): names[f[1]] = f[2]
        n, a = collections.Counter(now), collections.Counter(was)
        for e in fresh:
            if n[e] <= 0: why.append("told as new, but not there: %s" % (e,))
            n[e] -= 1
        for e in gone:
            if a[e] <= 0: why.append("told as gone, but was not there: %s" % (e,))
            a[e] -= 1
        key = lambda e, m: (m.get(e[0], e[0]), e[3], e[4])
        ka, kb = collections.Counter(), collections.Counter()
        for e, k in a.items(): ka[key(e, names)] += k
        for e, k in n.items(): kb[key(e, {})] += k
        # What went to another file with its declaration keeps its code and message.
        xa, xb = ka - kb, kb - ka
        ma, mb = collections.Counter(), collections.Counter()
        for k, v in xa.items(): ma[k[1:]] += v
        for k, v in xb.items(): mb[k[1:]] += v
        for k in (mb - ma): why.append("new, but not told: %s" % ([x for x in xb if x[1:] == k][:3],))
        for k in (ma - mb): why.append("gone, but not told: %s" % ([x for x in xa if x[1:] == k][:3],))
        there += sum(kb.values()); said += len(fresh) + len(gone)
        by = collections.defaultdict(list)
        for e in fresh: by[key(e, {})].append(e)
        for e in gone:
            for f in by.get(key(e, names), []):
                if lines_of(p, c, e[0], f[0])(e[1]) == f[1]: why.append("told as new and as gone: %s %s" % (e, f))
        if why:
            bad += 1
            print("%s %s" % (c[:12], git("log", "-1", "--format=%s", c).strip()[:80])); [print("   " + x) for x in why[:8]]
        elif os.environ.get("DIFF_SHOW"): print("%s ok  %s" % (c[:12], head))
        sys.stdout.flush()
    print("%s: %d commits, %d not as the truth; %d errors told as new or gone, %d there before; CPU of one check %.2f s, of a diff %.2f s; wall %.2f, %.2f" % (
        os.path.basename(repo), len(todo), bad, said, there, cpu[0] / (len(todo) + 1), cpu[1] / max(1, len(todo)), walls[0] / (len(todo) + 1), walls[1] / max(1, len(todo))))
    return bad


try: r = main()
finally: shutil.rmtree(work, ignore_errors=True)
sys.exit(1 if r else 0)
