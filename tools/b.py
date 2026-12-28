#!/usr/bin/env python3
"""b ARGS...: `blood ARGS...`, queued so that all the worktrees together do not overload the Mac.

Places
  0 1 2  runs that cost something. 0 and 1 are meant for dev work, 2 for optimised builds; either kind takes a free place of
         the other when nobody of that kind waits.
  3      work of seconds only (under 10 s of CPU the last time, or a check/build of a tree that has not changed).
No build or test starts while less than 20% of memory is free, and one compiler self-build runs at a time.
Among those that wait, work that will be short goes first; after 3 minutes, whoever came first. The merge gate (HEAVY_LANE=gate)
goes before others, B_LOW=1 after all. A second run of the same worktree and lane waits for the first without holding a place:
it then finds the results and costs seconds. --version, help, guide, show, doc are not queued at all.

It also gives a new worktree the kept results of work/landed (warm.py) before its first check, build or test.
b.log: a line for each run: when, worktree, kind, seconds waited, seconds run, seconds of CPU, MiB at most."""
import ctypes, fcntl, hashlib, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.realpath(__file__)); LOG = os.environ.get("B_LOG") or os.path.join(HERE, "b.log")
BASE = os.environ.get("B_QUEUE", "/tmp/langserve-blood"); Q = BASE + ".queue"; OLD = 180
NCPU = os.cpu_count() or 4
HEAVY = (0, 1, 2)

def memory_free():
    """Percent of memory the kernel calls free."""
    v, n = ctypes.c_int(0), ctypes.c_size_t(4)
    return v.value if ctypes.CDLL(None).sysctlbyname(b"kern.memorystatus_level", ctypes.byref(v), ctypes.byref(n), None, 0) == 0 else 100

def self_build_going():
    """A compiler building itself, whoever started it."""
    for l in subprocess.run(["ps", "-axo", "command="], capture_output=True, text=True, errors="replace").stdout.split("\n"):
        w = l.split()
        if w and "blood" in os.path.basename(w[0]) and "blood.drive.main" in w and "build" in w: return True
    return False

def only_self_build():
    """A compiler self-build takes 9 GB: waits, outside the line, until no other one runs; returns the lock it then holds."""
    f = lockfile(BASE + ".selfbuild.lock"); said = False
    while True:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if not self_build_going(): return f
            fcntl.flock(f, fcntl.LOCK_UN)
        except OSError: pass
        if not said: print("(one compiler self-build at a time: waiting)", file=sys.stderr, flush=True); said = True
        time.sleep(2)

def history(cwd, kind):
    """CPU seconds of the last run of this kind here, None when there was none."""
    try:
        with open(LOG, "rb") as f:
            f.seek(max(0, os.path.getsize(LOG) - 400000)); rows = f.read().decode(errors="replace").split("\n")
    except OSError: return None
    for r in reversed(rows):
        c = r.split("\t")
        if len(c) == 7 and c[1] == cwd and c[2] == kind:
            try: cpu, run = float(c[5]), float(c[4])
            except ValueError: continue
            if cpu <= run * NCPU + 5: return cpu  # (a process that ends says nonsense)
    return None

def worktree(d):
    while d != "/" and not os.path.exists(d + "/workspace.blood"): d = os.path.dirname(d)
    return d if d != "/" else None

def fingerprint(wt, exe):
    """Changes when the sources or the compiler do; None when it cannot be told."""
    def git(*a): return subprocess.run(["git", "-C", wt, *a], capture_output=True, timeout=20).stdout
    try:
        h = hashlib.sha1(git("rev-parse", "HEAD") + exe.encode() + str(os.stat(exe).st_mtime_ns).encode())
        for n in git("diff", "--name-only", "-z", "HEAD").split(b"\0") + git("ls-files", "-o", "--exclude-standard", "-z").split(b"\0"):
            if not n: continue
            try: s = os.stat(os.path.join(os.fsencode(wt), n)); h.update(b"%s %d %d\n" % (n, s.st_size, s.st_mtime_ns))
            except OSError: h.update(n + b" gone\n")
        return h.hexdigest()
    except (OSError, subprocess.SubprocessError): return None

def fps():
    try: return json.load(open(LOG + ".fp"))
    except (OSError, ValueError): return {}

def remember(key, fp):
    d = fps(); d.pop(key, None); d[key] = fp; d = dict(list(d.items())[-500:])
    t = "%s.fp.%d" % (LOG, os.getpid()); json.dump(d, open(t, "w")); os.replace(t, LOG + ".fp")

def alive(n):
    try: os.kill(int(n.rsplit(".", 1)[1]), 0); return True
    except ProcessLookupError: return False
    except PermissionError: return True

def lockfile(path):
    return os.open(path, os.O_RDWR | os.O_CREAT, 0o666)

def busy(i):
    """Whether place `i` is taken."""
    f = lockfile("%s.%d.lock" % (BASE, i))
    try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); return False
    except OSError: return True
    finally: os.close(f)

def waiting():
    """The live ones in line: (name, lane, class, since)."""
    out = []
    for n in os.listdir(Q):
        p = n.split(".")
        if len(p) != 4: continue
        if not alive(n):
            try: os.unlink(os.path.join(Q, n))
            except FileNotFoundError: pass
            continue
        out.append((n, p[0], int(p[1]), int(p[2]) / 1e9))
    return out

def order(w):
    _, _, cls, since = w
    if cls >= 9: return (2, 0, since)
    return (0, 0, since) if time.time() - since > OLD else (1, cls, since)

def may(lane, i, lanes):
    """Whether work of `lane` may have place `i`, given the lanes that wait."""
    if lane == "instant": return True
    if i == 3: return False
    if lane == "slow": return i == 2 or "quick" not in lanes
    return i != 2 or "slow" not in lanes

def pick(me):
    """The place `me` may take now, as an open locked file, or None."""
    line = sorted(waiting(), key=order); lanes = {w[1] for w in line}
    for i in (0, 1, 2, 3):
        first = next((w[0] for w in line if may(w[1], i, lanes)), None)
        if first != me: continue
        f = lockfile("%s.%d.lock" % (BASE, i))
        try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); return f, i
        except OSError: os.close(f)
    return None

def watch(pid, waited, cwd, kind, after):
    """In a process of its own: writes down what the run took. Holds neither the place nor the output of the run."""
    if os.fork(): return
    try:
        os.setsid(); n = os.open(os.devnull, os.O_RDWR)
        for i in range(3): os.dup2(n, i)
        os.closerange(3, 256)
        lib = ctypes.CDLL("/usr/lib/libproc.dylib"); buf = (ctypes.c_uint64 * 64)(); tb = (ctypes.c_uint32 * 2)()
        ctypes.CDLL(None).mach_timebase_info(tb); used = peak = 0; t = time.time()
        while alive("x.%d" % pid):
            # rusage_info_v1: a uuid of two words, user, system, ..., [8] footprint, ..., [11] and [12] the children's times
            if lib.proc_pid_rusage(pid, 1, ctypes.byref(buf)) == 0:
                c = (buf[2] + buf[3] + buf[11] + buf[12]) * tb[0] / tb[1] / 1e9
                if c < 5 + 12 * (time.time() - t): used = max(used, c); peak = max(peak, buf[8] >> 20)
            time.sleep(0.25)
        after()
        with open(LOG, "a") as f: f.write("%s\t%s\t%s\t%.0f\t%.1f\t%.1f\t%d\n" % (time.strftime("%m-%d %H:%M:%S"), cwd, kind, waited, time.time() - t, used, peak))
    finally: os._exit(0)

POOL = os.path.expanduser("~/.cache/langserve-verdicts")
def verdicts(cwd):
    """Where Blood keeps the test results of this worktree. A result is a small file that is never changed, named by a digest of all
    it depends on (the compiler, the code the test reaches, the target), so one worktree's result is as good for another."""
    import glob
    d = worktree(os.path.realpath(cwd))
    for o in glob.glob(os.path.expanduser("~/.cache/blood/v1/ws/*/origin")):
        try: j = json.load(open(o))
        except (OSError, ValueError): continue
        if j.get("physical_path") == d and not j.get("slot"):
            f = sorted(glob.glob(os.path.dirname(o) + "/f*"), key=os.path.getmtime)
            return f[-1] + "/k2-verdicts" if f else None

def names(d): return {e.name + "/" + x.name for e in os.scandir(d) if e.is_dir() and len(e.name) == 2 for x in os.scandir(e.path) if x.is_file() and ".tmp" not in x.name} if os.path.isdir(d) else set()

def give(a, b, ns):
    """Copies whole files, each put in place at once."""
    import shutil
    for n in ns:
        t = "%s/%s" % (b, n); os.makedirs(os.path.dirname(t), exist_ok=True); u = "%s.tmp%d" % (t, os.getpid())
        try: shutil.copy2("%s/%s" % (a, n), u); os.replace(u, t)
        except OSError: pass

def pull(cwd):
    d = verdicts(cwd)
    if not d or not os.path.isdir(os.path.dirname(d)): return None
    have, pool = names(d), names(POOL); give(POOL, d, pool - have); return d, have | pool

def push(p):
    if not p: return
    d, before = p; now = names(d); give(d, POOL, now - names(POOL))
    for n in before - now:  # Blood took it back because the test failed: nobody may have it
        try: os.unlink(POOL + "/" + n)
        except OSError: pass

def warm_up(wt):
    """A worktree without results (or with only those of a replaced compiler) gets the kept ones. Never stops a run."""
    try:
        sys.path.insert(0, HERE); import warm
        cid = warm.compiler_id()
        if not warm.gold(cid): warm.spawn_refresh(wt)
        else:
            need = warm.needs_seed(wt, cid)
            if need: print("(warm start: %s)" % warm.seed(wt, need), file=sys.stderr, flush=True)
    except SystemExit as e: print("(starts cold: %s)" % e, file=sys.stderr, flush=True)
    except Exception as e: print("(warm start failed: %r)" % e, file=sys.stderr, flush=True)

def main(a):
    fast = os.path.expanduser("~/.local/share/blood-fast/blood")  # one compiler for all, two would reset each other's stores
    exe = os.environ.get("B_EXE") or (fast if os.path.exists(fast) else os.path.expanduser("~/.blood/bin/blood"))
    os.environ.setdefault("BLOOD_CACHE_MAX_GB", "80")  # the default, 10, throws away whole stores of our worktrees at each build
    os.environ.setdefault("BLOOD_CACHE_RUN_DEPENDENT", "1")
    os.environ.setdefault("BLOOD_CACHE_HERMETIC", "python/,starlark/")  # MemFs tests: keep their results
    os.environ.setdefault("MallocLargeCache", "0")  # freed large blocks go back to the system: lower peaks
    if not a or a[0] in ("--version", "version", "help", "guide", "show", "doc") or "--help" in a: os.execv(exe, ["blood"] + a)

    slow = a[0] == "build" and ("--dev" not in a or "--symbols" in a) or "--release" in a
    kind = "-".join([a[0]] + [x[2:] for x in a if x in ("--dev", "--release", "--symbols", "--all-errors")])
    cwd = os.getcwd(); wt = worktree(os.path.realpath(cwd)); gate = os.environ.get("HEAVY_LANE") == "gate"; t0 = time.time()
    cpu = history(cwd, kind)
    key = "%s\0%s" % (cwd, "\0".join(a)); fp = fingerprint(wt, exe) if wt and a[0] in ("check", "build", "test") else None
    unchanged = fp is not None and fps().get(key) == fp
    if unchanged and cpu is not None: cpu = min(cpu, 25 if a[0] == "test" else 1)
    lane = "instant" if cpu is not None and cpu < 10 and (not slow or unchanged) else "slow" if slow else "quick"
    cls = 9 if os.environ.get("B_LOW") else 0 if gate else 1 if cpu is not None and cpu < 30 else 2 if cpu is None else 3
    os.makedirs(Q, exist_ok=True)

    same = None
    if lane != "instant" and not gate and wt:  # one costly run of a worktree and lane at a time; the next one finds its results
        same = lockfile("%s.same.%s.lock" % (BASE, hashlib.sha1((wt + lane).encode()).hexdigest()[:16]))
        said = False
        while True:
            try: fcntl.flock(same, fcntl.LOCK_EX | fcntl.LOCK_NB); break
            except OSError:
                if not said: print("(this worktree has such a run going: waiting for it)", file=sys.stderr, flush=True); said = True
                time.sleep(0.5)

    me = "%s.%d.%020d.%d" % (lane, cls, int(t0 * 1e9), os.getpid())
    one = only_self_build() if a[0] == "build" and "blood.drive.main" in a else None
    try:
        low = False
        while True:
            if a[0] in ("build", "test") and memory_free() < 20:  # step out of the line, so that a check behind is not held up
                if not low: print("(memory is short: waiting)", file=sys.stderr, flush=True); low = True
                try: os.unlink(os.path.join(Q, me))
                except FileNotFoundError: pass
                time.sleep(1); continue
            if not os.path.exists(os.path.join(Q, me)): open(os.path.join(Q, me), "w").close()
            got = pick(me)
            if got: break
            time.sleep(0.2)
    finally:
        try: os.unlink(os.path.join(Q, me))
        except FileNotFoundError: pass
    place, i = got; w = time.time() - t0
    if w > 5: print("(waited %.0f s for a place)" % w, file=sys.stderr, flush=True)
    os.set_inheritable(place, True)
    for f in (same, one):
        if f is not None: os.set_inheritable(f, True)
    others = sum(busy(j) for j in HEAVY if j != i)
    os.environ.setdefault("BLOOD_JOBS", str(max(2, NCPU // (others + 1))))
    if wt and a[0] in ("check", "build", "test") and not gate and not os.environ.get("B_EXE") and not os.environ.get("B_NO_WARM") \
            and os.path.exists(wt + "/engine/idx/cache.blood"):
        warm_up(wt)
    kept = pull(cwd) if a[0] == "test" and not os.environ.get("B_EXE") else None

    def after():
        push(kept)
        if fp: remember(key, fp)
    seen = []  # blood's pid once it has started: then it must not be started again
    try:  # telemetry (blood_telemetry.py beside this file or in tools/telemetry; BLOOD_TELEMETRY=0 turns it off)
        sys.path[:0] = [HERE, HERE + "/telemetry"]; import blood_telemetry as bt
        if bt.enabled(a):
            def started(pid): seen.append(pid); watch(pid, w, cwd, kind, after)
            sys.exit(bt.run(exe, a, queue_wait=w, on_spawn=started))
    except Exception:
        if seen: raise
    watch(os.getpid(), w, cwd, kind, after); os.execv(exe, ["blood"] + a)

if __name__ == "__main__": main(sys.argv[1:])
