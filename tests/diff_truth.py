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
`DIFF_HALF=N` puts a random half of the files that the last N commits up to each one changed into the checkout of the commit
before those, which leaves uses without what they use: real errors, which finished commits hardly have. `DIFF_HINTS=1`
compares hints too.
`DIFF_FULL=1` asks for `full`; without it a diff that says so may leave out errors that are gone, and how many is told.
`DIFF_RANGE=1` asks for `PARENT..COMMIT` from a third checkout, which stands at the oldest of the commits."""
import collections, os, random, re, shutil, subprocess, sys, tempfile, time

tool, repo = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
most = int(sys.argv[3]) if len(sys.argv) > 3 else 25
exts = tuple("." + e.lstrip(".") for e in sys.argv[4:]) or (".go", ".java", ".py", ".pyi", ".rs", ".bzl", ".bazel")
work = os.path.realpath(tempfile.mkdtemp(prefix="langserve-truth-", dir=os.environ.get("DIFF_WORK")))
LINE = re.compile(r"^\s*(\S.*?):(\d+):(\d+): (error|warning|info|hint): (.*) \[([^\]]*)\]$")
half, hints = int(os.environ.get("DIFF_HALF", 0)), os.environ.get("DIFF_HINTS") == "1"
full = os.environ.get("DIFF_FULL") == "1"
keep, ranged = os.environ.get("DIFF_KEEP") == "1", os.environ.get("DIFF_RANGE") == "1"


def git(*a, at=repo): return subprocess.run(["git", "-C", at, *a], capture_output=True, text=True, errors="replace", check=True).stdout


def run(root, *a, cache=False):
    env = {**os.environ, "LANGSERVE_CACHE": work + "/cache"}
    if not cache: env["LANGSERVE_NO_CACHE"] = "1"
    t = os.times(); w = time.time()
    r = subprocess.run([tool, *a, "--root", root], capture_output=True, text=True, errors="replace", env=env)
    u = os.times()
    if r.returncode not in (0, 1) or r.returncode and "diff" in a: sys.exit("exit %d of %s in %s: %s %s" % (r.returncode, a, root, r.stdout[-500:], r.stderr[-2000:]))
    return r.stdout, (u.children_user + u.children_system) - (t.children_user + t.children_system), time.time() - w


def check(root): return run(root, *(("ask", "diagnostics", "hints=true", "limit=1000000") if hints else ("check",)))
def diff(root, base, **o): return run(root, *(("ask", "diff", "what=errors", *(["hints=true"] if hints else []), *(["full=true"] if full else []), "limit=1000000", "base=" + base) if hints or full else ("ask", "diff", "what=errors", "limit=1000000", "base=" + base)), **o)


def errors(text): return [(m[1], int(m[2]), int(m[3]), m[6], m[5]) for l in text.split("\n") if (m := LINE.match(l))]


def lines_of(a, b, was, now, at):
    """Which line of `was` in commit a is which of `now` in b, for lines git calls the same."""
    hunks = [tuple(int(x) if x else 1 for x in m) for m in re.findall(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", git("diff", "--no-ext-diff", "-U0", "-M50%", a, *b, "--", was, now, at=at), re.M)]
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
    bad = said = there = open_ = parts = 0; cpu = [0.0, 0.0]; walls = [0.0, 0.0]; last = (None, None)
    for c in todo:
        p = git("rev-parse", c + ("~%d" % half if half else "^")).strip()
        why = []; to = [] if half else [c]
        git("checkout", "-q", "--detach", "-f", p if half else c, at=work + "/b"); git("clean", "-qfdx", at=work + "/b")
        if half:
            rnd = random.Random(c)
            for l in git("diff", "--name-status", "--no-renames", p, c).split("\n"):
                f = l.split("\t")
                if len(f) < 2 or rnd.random() < .5: continue
                if f[0] == "D": os.remove(work + "/b/" + f[1])
                else: git("checkout", c, "--", f[1], at=work + "/b"); rnd.random() < .5 and git("reset", "-q", "--", f[1], at=work + "/b")
        if last[0] == c: now = last[1]
        else:
            o, t, w = check(work + "/b"); cpu[0] += t; walls[0] += w; now = errors(o)
        git("checkout", "-q", "--detach", "-f", p, at=work + "/a"); git("clean", "-qfdx", at=work + "/a")
        o, t, w = check(work + "/a"); cpu[0] += t; walls[0] += w; was = errors(o); last = (None if half else p, was)
        o, t, w = diff(work + "/r", p + ".." + c) if ranged else diff(work + "/b", p, cache=keep); cpu[1] += t; walls[1] += w
        head, _, rest = o.partition("\n")
        new, _, gone = rest.partition("\ngone\n") if not rest.startswith("gone\n") else ("", "", rest)
        fresh, gone = errors(new), errors(gone)
        names = {}
        for l in git("diff", "--name-status", "-M50%", p, *to, at=work + "/b").split("\n"):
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
        part = rest.startswith("the change reaches everything"); parts += part
        if part: open_ += sum((ma - mb).values())
        else:
          for k in (ma - mb): why.append("gone, but not told: %s" % ([x for x in xa if x[1:] == k][:3],))
        there += sum(kb.values()); said += len(fresh) + len(gone)
        by = collections.defaultdict(list)
        for e in fresh: by[key(e, {})].append(e)
        for e in gone:
            for f in by.get(key(e, names), []):
                if lines_of(p, to, e[0], f[0], work + "/b")(e[1]) == f[1]: why.append("told as new and as gone: %s %s" % (e, f))
        if why:
            bad += 1
            print("%s %s" % (c[:12], git("log", "-1", "--format=%s", c).strip()[:80])); [print("   " + x) for x in why[:8]]
        elif os.environ.get("DIFF_SHOW"): print("%s ok  %s" % (c[:12], head))
        sys.stdout.flush()
    print("%s: %d commits, %d not as the truth; %d errors told as new or gone, %d there before, %d gone and not told in %d that reach everything; CPU of one check %.2f s, of a diff %.2f s; wall %.2f, %.2f" % (
        os.path.basename(repo), len(todo), bad, said, there, open_, parts, cpu[0] / (len(todo) + 1), cpu[1] / max(1, len(todo)), walls[0] / (len(todo) + 1), walls[1] / max(1, len(todo))))
    return bad


try: r = main()
finally: shutil.rmtree(work, ignore_errors=True)
sys.exit(1 if r else 0)
