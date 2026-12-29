"""Kept results must equal checking everything again.

    python3 tests/same_after_edits.py build/langserve PROJECT [ROUNDS [SEED [values]]]

Works on a copy of PROJECT: edits a random source file, then compares `check` with the cache to
`check` without it. With `values` half of the edits give a name at the top level or an attribute another value,
which others may only see through a third file. Stops at the first difference and says where the copy is."""
import concurrent.futures, os, random, re, shutil, subprocess, sys, tempfile, time

tool, src = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 40
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
values = sys.argv[5:6] == ["values"]
rnd = random.Random(seed)
work = tempfile.mkdtemp(prefix="langserve-edits-")
root = os.path.join(work, "a/b/c/d/e/f/p")  # ruff's own fixtures look several levels above it
shutil.copytree(src, root, symlinks=True, ignore=shutil.ignore_patterns(".git"))
files = [os.path.join(b, f) for b, _, fs in os.walk(root) for f in fs if f.endswith((".go", ".py", ".rs", ".java", ".bzl", ".proto"))]
if not files: files = [os.path.join(b, f) for b, _, fs in os.walk(root) for f in fs if f.endswith((".yaml", ".yml", ".tpl", ".json", ".jsonc", ".toml"))]
VALUE = re.compile(r"^((?:var |const |pub const |\s+static final \w+ |\s+self\.)?[A-Za-z_]\w*(?: *: *[\w&' ]+)? *= *)[^=\n].*$", re.M)
WORD = re.compile(r"[A-Za-z_]\w{2,}")


def check(cache):
    env = {**os.environ, "LANGSERVE_CACHE": os.path.join(work, "cache")}
    if not cache: env["LANGSERVE_NO_CACHE"] = "1"
    t = time.time()
    r = subprocess.run([tool, "check", "--root", root], capture_output=True, text=True, env=env)
    return sorted(l for l in r.stdout.split("\n") if re.match(r"\S+:\d+:\d+: ", l)), time.time() - t, r.returncode


def edit(p):
    t = open(p, encoding="utf-8", errors="surrogateescape").read()
    ls = t.split("\n")
    kind = rnd.randrange(7)
    if values and rnd.random() < .5 and (at := list(VALUE.finditer(t))):
        m = rnd.choice(at)
        new = m[1] + rnd.choice(("1", '"x"', "None", "nope")) + (";" if m[0].endswith(";") else "")
        open(p, "w", encoding="utf-8", errors="surrogateescape").write(t[:m.start()] + new + t[m.end():])
        return "value of " + m[1].strip()
    if kind == 0:  # a line goes
        del ls[rnd.randrange(len(ls))]
    elif kind == 1:  # a line twice
        i = rnd.randrange(len(ls)); ls.insert(i, ls[i])
    elif kind in (2, 3):  # a name changes, everywhere in the file or once
        ws = WORD.findall(t)
        if ws:
            w = rnd.choice(ws)
            t = re.sub(r"\b%s\b" % w, w + "Q", t, count=0 if kind == 2 else 1)
            ls = t.split("\n")
    elif kind == 4:  # the file goes
        os.remove(p); return "removed"
    elif kind == 5:  # a file comes, much like this one
        ws = WORD.findall(t)
        new = os.path.join(os.path.dirname(p), "new%d_%s" % (rnd.randrange(1000), os.path.basename(p)))
        if ws: t = re.sub(r"\b%s\b" % (w := rnd.choice(ws)), w + "Q", t)
        open(new, "w", encoding="utf-8", errors="surrogateescape").write(t)
        files.append(new)
        return "new file"
    else:  # a whole block goes
        i = rnd.randrange(len(ls)); del ls[i:i + rnd.randrange(2, 30)]
    open(p, "w", encoding="utf-8", errors="surrogateescape").write("\n".join(ls))
    return "edit %d" % kind


check(True)
again = subprocess.run([tool, "--time", "check", "--root", root], capture_output=True, text=True, env={**os.environ, "LANGSERVE_CACHE": os.path.join(work, "cache")})
if not re.search(r"[1-9]\d* files as before", again.stderr): sys.exit("nothing is kept from one run to the next: " + again.stderr)
slow = fast = 0.0
with concurrent.futures.ThreadPoolExecutor(2) as pool:
    for n in range(rounds):
        p = rnd.choice([f for f in files if os.path.exists(f)])
        keep = open(p, "rb").read()
        what = edit(p)
        fa = pool.submit(check, True)
        fb = pool.submit(check, False)
        a, ta, ca = fa.result()
        b, tb, cb = fb.result()
        fast += ta; slow += tb
        if a != b or ca not in (0, 1) or cb not in (0, 1):
            print("DIFFERENT after round %d (%s of %s), exits %d %d, seed %d, in %s" % (n, what, os.path.relpath(p, root), ca, cb, seed, work))
            for l in sorted(set(a) ^ set(b))[:12]: print("  %s %s" % ("only kept: " if l in a else "only fresh:", l))
            sys.exit(1)
        # Every other edit is taken back, so that both directions are tried.
        if rnd.random() < 0.6: open(p, "wb").write(keep)
print("same in %d rounds; %.0f ms with kept results, %.0f ms without" % (rounds, 1000 * fast / rounds, 1000 * slow / rounds))
shutil.rmtree(work)
