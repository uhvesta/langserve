#!/usr/bin/env python3
"""Gives a worktree what the compiler has already worked out for work/landed, so that its first check and test cost what differs.

    warm.py seed DIR             DIR is new: it gets a copy (tools/b.py does this by itself)
    warm.py seed --refresh DIR   DIR has a store of its own; the kept one takes its place
    warm.py seed --save [DIR]    keeps the store of DIR (default: the merge queue's worktree); the gate does this when it passed
    warm.py wt NAME [BASE]       a new worktree ../langserve-NAME on branch work/NAME (BASE: work/landed), seeded
    warm.py refresh              makes the kept store for the compiler installed now (b.py starts this by itself)

The kept store is one per compiler (by the digest of its binary): a new compiler starts its own caches, so another one's store is
no use to it. Copies are copy-on-write clones: seconds, next to no space, never shared."""
import fcntl, glob, hashlib, json, os, shutil, subprocess, sys, time

HOME = os.path.expanduser
CACHE = HOME("~/.cache/blood/v1/ws/")
GOLD = os.environ.get("WARM_GOLD") or HOME("~/.cache/langserve-gold")

def compiler():
    fast = HOME("~/.local/share/blood-fast/blood")
    return os.environ.get("B_EXE") or (fast if os.path.exists(fast) else HOME("~/.blood/bin/blood"))

def compiler_id(exe=None):
    """Digest of the compiler binary, remembered by path, size and times so that it is read once per install."""
    exe = os.path.realpath(exe or compiler()); s = os.stat(exe)
    key = "%s:%d:%d:%d" % (exe, s.st_size, s.st_mtime_ns, s.st_ctime_ns); known = GOLD + "/ids.json"
    try: ids = json.load(open(known))
    except (OSError, ValueError): ids = {}
    if key not in ids:
        h = hashlib.sha256()
        with open(exe, "rb") as f:
            for part in iter(lambda: f.read(1 << 20), b""): h.update(part)
        ids[key] = h.hexdigest()[:16]; os.makedirs(GOLD, exist_ok=True)
        t = "%s.%d" % (known, os.getpid()); json.dump(ids, open(t, "w")); os.replace(t, known)
    return ids[key]

def git(d, *a): return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True).stdout.strip()

def root(d):
    d = os.path.realpath(d)
    while d != "/" and not os.path.exists(d + "/workspace.blood"): d = os.path.dirname(d)
    return d if d != "/" else None

def store(path):
    path = os.path.realpath(path)
    for o in glob.glob(CACHE + "*/origin"):
        try: d = json.load(open(o))
        except (OSError, ValueError): continue
        if d.get("physical_path") == path and not d.get("slot"):
            f = sorted(glob.glob(os.path.dirname(o) + "/f*"), key=os.path.getmtime)
            if f: return f[-1]

def state_time(s):
    """When the store last got results, None when it has none."""
    t = [os.path.getmtime(p) for p in (s + "/k2-cache/memo.pack", s + "/k2-cache/build", s + "/k2-verdicts") if os.path.exists(p)]
    return max(t) if t else None

def gold(cid): return sorted(glob.glob("%s/%s/f*" % (GOLD, cid)))

def needs_seed(wt, cid):
    """'new' for a worktree with no results, 'stale' for one whose results all predate the installed compiler, else None."""
    s = store(wt); t = state_time(s) if s else None
    if t is None: return "new"
    e = os.stat(os.path.realpath(compiler()))
    return "stale" if t < max(e.st_mtime, e.st_ctime) and gold(cid) else None

def hold(d, wait):
    f = open(d + "/.prune.lock", "a+")  # every running blood holds it shared
    for _ in range(wait * 5):
        try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); return f
        except OSError: time.sleep(0.2)
    raise SystemExit("in use: " + d)

def put(a, b):
    """The things of `a` in the place of those of `b`."""
    for n in os.listdir(b):
        if n != ".prune.lock": p = b + "/" + n; shutil.rmtree(p) if os.path.isdir(p) else os.unlink(p)
    for n in os.listdir(a):
        if n != ".prune.lock": subprocess.run(["cp", "-cRp", a + "/" + n, b + "/" + n], check=True)

def gold_lock():
    os.makedirs(GOLD, exist_ok=True); lock = open(GOLD + "/lock", "a+"); fcntl.flock(lock, fcntl.LOCK_EX); return lock

def save(src):
    src = os.path.realpath(src); cid = compiler_id(); lock = gold_lock()
    s = store(src)
    if not s or state_time(s) is None: raise SystemExit("no results to keep in " + src)
    l = hold(s, 60); new = GOLD + "/new"; shutil.rmtree(new, True); f = new + "/" + os.path.basename(s); os.makedirs(f)
    put(s, f); open(new + "/commit", "w").write(git(src, "rev-parse", "HEAD"))
    old = "%s/%s" % (GOLD, cid); shutil.rmtree(old, True); os.rename(new, old)
    for d in glob.glob(GOLD + "/" + "[0-9a-f]" * 16):  # the last two compilers are kept
        if d != old and d not in sorted(glob.glob(GOLD + "/" + "[0-9a-f]" * 16), key=os.path.getmtime)[-2:]: shutil.rmtree(d, True)
    return "kept the store of " + src

def seed(to, mode):
    """mode: 'new' refuses a store with results; 'refresh'/'stale' replace it."""
    to = os.path.realpath(to); exe = compiler(); cid = compiler_id(exe); lock = gold_lock(); g = gold(cid)
    if not g: raise SystemExit("nothing kept yet for the compiler %s (warm.py refresh makes it)" % cid)
    # Blood itself makes the store's place and writes down whose it is.
    if not store(to): subprocess.run([exe, "load", "--stage-only", "."], cwd=to, capture_output=True)
    b = store(to)
    if not b: raise SystemExit("blood made no store for " + to)
    if os.path.basename(b) != os.path.basename(g[-1]): raise SystemExit("another version of Blood made the kept store")
    if mode == "new" and state_time(b) is not None: raise SystemExit(to + " has results of its own; --refresh puts the kept ones in their place")
    l = hold(b, 20); put(g[-1], b)
    now = time.time()
    for n in ("/k2-cache/memo.pack", "/k2-cache/build", "/k2-verdicts"):  # copies keep old times; these results are of this compiler
        if os.path.exists(b + n): os.utime(b + n, (now, now))
    return "%s has the results of %s" % (to, open("%s/%s/commit" % (GOLD, cid)).read()[:8])

def spawn_refresh(repo_wt):
    """Starts `refresh` in the background if nobody runs it; returns at once."""
    os.makedirs(GOLD, exist_ok=True)
    with open(GOLD + "/refresh.lock", "a+") as f:
        try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: return
    failed = "%s/refresh.%s.failed" % (GOLD, compiler_id())
    if os.path.exists(failed) and time.time() - os.path.getmtime(failed) < 6 * 3600: return
    log = open(GOLD + "/refresh.log", "a")
    subprocess.Popen([sys.executable, os.path.realpath(__file__), "refresh"], cwd=repo_wt, stdin=subprocess.DEVNULL,
                     stdout=log, stderr=log, start_new_session=True)

def refresh():
    f = open(GOLD + "/refresh.lock", "a+")
    try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: return "another refresh is running"
    cid = compiler_id(); wt = GOLD + "/wt"
    common = git(os.getcwd(), "rev-parse", "--path-format=absolute", "--git-common-dir")
    if not os.path.exists(wt + "/.git"):
        subprocess.run(["git", "--git-dir", common, "worktree", "add", "-f", "--detach", wt, "work/landed"], check=True)
    else: subprocess.run(["git", "-C", wt, "checkout", "-q", "--detach", "work/landed"], check=True)
    here = os.path.dirname(os.path.realpath(__file__))
    b = here + ("/b" if os.path.exists(here + "/b") else "/b.py")
    env = {**os.environ, "B_LOW": "1", "B_NO_WARM": "1"}
    for c in (["check"], ["test", "engine", "--all-reaching", "--timeout", "150"]):
        print(time.strftime("%m-%d %H:%M"), cid, *c, flush=True)
        r = subprocess.run([sys.executable, b, *c], cwd=wt, env=env)
        if r.returncode and c == ["check"]:  # a tree that does not check is not worth keeping
            open("%s/refresh.%s.failed" % (GOLD, cid), "w").close(); return "work/landed does not check; nothing kept"
    if compiler_id() != cid: return "the compiler changed meanwhile; nothing kept"
    return save(wt)

def new_worktree(name, base="work/landed"):
    common = git(os.getcwd(), "rev-parse", "--path-format=absolute", "--git-common-dir")
    main = os.path.dirname(common); to = os.path.dirname(main) + "/langserve-" + name
    subprocess.run(["git", "-C", main, "worktree", "add", to, "-b", "work/" + name, base], check=True)
    try: return seed(to, "new")
    except SystemExit as e: return "(it starts cold: %s)" % e

def main(a):
    if a[:1] == ["refresh"]: print(refresh()); return
    if a[:1] == ["wt"] and len(a) > 1: print(new_worktree(*a[1:3])); return
    if a[:1] == ["seed"]: a = a[1:]
    if not a or a[0] in ("-h", "--help"): sys.exit(__doc__)
    if a[0] == "--save":
        src = a[1] if len(a) > 1 else git(os.getcwd(), "rev-parse", "--path-format=absolute", "--git-common-dir") + "/mq/worktree"
        print(save(src))
    elif a[0] == "--refresh": print(seed(a[-1], "refresh"))
    else: print(seed(a[0], "new"))

if __name__ == "__main__": main(sys.argv[1:])
