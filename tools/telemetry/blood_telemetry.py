#!/usr/bin/env -S python3 -S
"""blood_telemetry.py ARGS...: runs `blood ARGS...` and appends OTLP/JSON spans for the run to a local directory.

Files only: nothing is sent anywhere. blood's stdout, stderr and exit status are passed through.
Environment: BLOOD_BIN (compiler; default: `blood` on PATH), BLOOD_TELEMETRY=0 (off),
BLOOD_TELEMETRY_DIR, BLOOD_TELEMETRY_MAX_MB (default 200), BLOOD_TELEMETRY_PHASES=0 (no per-stage spans),
BLOOD_TELEMETRY_QUEUE_WAIT (seconds the caller waited before starting, recorded as is),
BLOOD_TELEMETRY_MEMORY=0 (no memory samples), BLOOD_MEMPROFILE=1 (allocation-stack profile, see memprof.py).
"""
import os
import re
import sys
import time

PHASE_VERBS = ("check", "test", "build", "lint")
SKIP_VERBS = ("lsp", "daemon")  # long-lived servers: left alone
VALUE_FLAGS = ("--db", "--slot", "--store-branch", "--color", "--format", "--self-profile-trace")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def directory():
    return os.environ.get("BLOOD_TELEMETRY_DIR") or os.path.expanduser("~/.cache/blood-telemetry")


def verb_at(args):
    """Index of the verb in blood's argv, or None."""
    i = 0
    while i < len(args):
        if not args[i].startswith("-"):
            return i
        i += 2 if args[i] in VALUE_FLAGS else 1
    return None


def verb_of(args):
    i = verb_at(args)
    return "none" if i is None else args[i]


def enabled(args):
    return os.environ.get("BLOOD_TELEMETRY", "1") != "0" and verb_of(args) not in SKIP_VERBS


def redact(text):
    home = os.path.expanduser("~")
    if len(home) > 1:
        text = text.replace(home, "~")
        user = os.path.basename(home)
        if len(user) >= 3:
            text = text.replace(user, "<user>")
    return EMAIL.sub("<email>", text)


def safe_args(args):
    """The arguments to keep: none of those that go to the program being run."""
    keep, hidden = list(args), 0
    if "--" in keep:
        i = keep.index("--")
        keep, hidden = keep[:i], len(keep) - i - 1
    v = verb_at(keep)
    if v is not None and keep[v] == "run":
        for i in range(v + 1, len(keep)):
            if not keep[i].startswith("-") and keep[i - 1] not in VALUE_FLAGS + ("--target",):
                keep, hidden = keep[: i + 1], hidden + len(keep) - i - 1
                break
    out = [redact(a)[:200] for a in keep[:40]]
    return out + (["<%d more>" % hidden] if hidden else [])


def worktree():
    d = os.getcwd()
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            break
        up = os.path.dirname(d)
        if up == d:
            d = os.getcwd()
            break
        d = up
    return redact(os.path.basename(d) or "/")


def compiler_hash(exe, root):
    """sha256 of the compiler binary, remembered by path, size and time of change."""
    s = os.stat(exe)
    key = "%d-%d-%d" % (s.st_ino, s.st_size, s.st_mtime_ns)
    memo = os.path.join(root, "compilers", key)
    try:
        with open(memo) as f:
            got = f.read()
        if len(got) == 16:
            return got
    except OSError:
        pass
    import hashlib
    h = hashlib.sha256()
    with open(exe, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    got = h.hexdigest()[:16]
    os.makedirs(os.path.dirname(memo), exist_ok=True)
    tmp = "%s.%d" % (memo, os.getpid())
    with open(tmp, "w") as f:
        f.write(got)
    os.replace(tmp, memo)
    return got


def test_counts(text):
    """The counts of blood test's summary, from its text or --json form."""
    names = ("picked", "executed", "cached", "passed", "failed", "skipped", "refused")
    lines = re.findall(r"listed=\d+ picked=\d+ [^\n]*", text)
    if lines:
        got = {k: int(v) for k, v in re.findall(r"(\w+)=(\d+)", lines[-1]) if k in names}
    else:
        at = text.rfind('"listed":')
        if at < 0:
            return {}
        got = {k: int(v) for k, v in re.findall(r'"(\w+)":(\d+)', text[at:]) if k in names}
    got.setdefault("cached", 0)
    return got


def wants_phases(args):
    """Whether to ask blood for a trace file. It turns stderr colour and terminal framing off and the
    daemon off, so it is only asked for when nobody would see the difference."""
    if os.environ.get("BLOOD_TELEMETRY_PHASES") == "0" or verb_of(args) not in PHASE_VERBS:
        return False
    if os.environ.get("BLOOD_DAEMON") == "1" or os.isatty(1) or os.isatty(2):
        return False
    before = args[: args.index("--")] if "--" in args else args
    return not any(a in ("-h", "--help") or a.startswith("--self-profile") for a in before)


class Sampler:
    """The physical footprint of the child (and of what it starts) over time, on macOS: a system call or a few
    per sample. The child's own peak is the kernel's figure, read before the child is reaped, so it is exact."""
    MAX_POINTS = 600

    def __init__(self, child, interval=0.1, listener=None):
        import ctypes
        import select
        self.ctypes, self.child, self.interval, self.listener = ctypes, child, interval, listener
        self.lib = ctypes.CDLL("/usr/lib/libproc.dylib")
        self.usage = (ctypes.c_uint64 * 64)()
        self.kids = (ctypes.c_int * 256)()
        self.points, self.peak, self.tree_peak, self.due = [], 0, 0, 0.0
        self.exit = select.kqueue()  # readable the moment the child ends
        try:
            self.exit.control([select.kevent(child, select.KQ_FILTER_PROC, select.KQ_EV_ADD, select.KQ_NOTE_EXIT)], 0)
        except OSError:
            self.exit.close()
            raise

    def read(self, pid):
        """(footprint, lifetime peak footprint) in bytes: rusage_info_v4 as 64-bit words."""
        if self.lib.proc_pid_rusage(pid, 4, self.ctypes.byref(self.usage)):
            return 0, 0
        return self.usage[9], self.usage[30]

    def descendants(self, pid, depth=0):
        self.ctypes.memset(self.kids, 0, self.ctypes.sizeof(self.kids))
        self.lib.proc_listchildpids(pid, self.kids, self.ctypes.sizeof(self.kids))
        found = [k for k in self.kids if k > 0]
        if depth < 4:
            for k in list(found):
                found += self.descendants(k, depth + 1)
        return found

    def tick(self):
        now = time.monotonic()
        if now < self.due:
            return
        self.due = now + self.interval
        own, peak = self.read(self.child)
        tree = own + sum(self.read(p)[0] for p in self.descendants(self.child))
        self.peak, self.tree_peak = max(self.peak, peak, own), max(self.tree_peak, tree)
        self.points.append((time.time_ns(), own, tree))
        if len(self.points) > self.MAX_POINTS:
            del self.points[1::2]
            self.interval *= 2
        if self.listener:
            self.listener(self.child, own)

    def last(self):
        """At the child's end, while it can still be asked."""
        self.peak = max(self.peak, self.read(self.child)[1])
        self.exit.close()


def relay(pipes, child, sampler=None):
    """Copies the child's output through as it comes. Returns (tail, wait4 result)."""
    import select
    tail, done = bytearray(), None
    while pipes or (sampler and not done):
        watched = list(pipes)
        if sampler and not done:
            sampler.tick()
            watched.append(sampler.exit)
            wait = max(0.005, min(sampler.interval, sampler.due - time.monotonic()))
        else:
            wait = 0 if done else 0.05
        ready = select.select(watched, [], [], wait)[0]
        if sampler and not done and sampler.exit in ready:
            ready.remove(sampler.exit)
            sampler.last()
            done = os.wait4(child, 0)[1:]
        elif not ready:
            if done:
                break  # the child has ended and nothing is left; something it started may hold the pipe
            if not sampler:
                pid, status, usage = os.wait4(child, os.WNOHANG)
                if pid:
                    done = (status, usage)
            continue
        for r in ready:
            data = os.read(r, 65536)
            out, view = pipes[r], memoryview(data)
            try:
                while view:
                    try:
                        view = view[os.write(out, view):]
                    except BlockingIOError:
                        select.select([], [out], [])
            except OSError:
                data = b""  # the reader is gone: closing our end lets blood find out
            if not data:
                os.close(r)
                del pipes[r]
                continue
            tail += data
            del tail[:-65536]
    for r in pipes:
        os.close(r)
    if not done:
        done = os.wait4(child, 0)[1:]
    return bytes(tail), done


def attribute(key, value):
    if isinstance(value, bool):
        v = {"boolValue": value}
    elif isinstance(value, int):
        v = {"intValue": str(value)}
    elif isinstance(value, float):
        v = {"doubleValue": round(value, 4)}
    elif isinstance(value, list):
        v = {"arrayValue": {"values": [{"stringValue": str(x)} for x in value]}}
    else:
        v = {"stringValue": str(value)}
    return {"key": key, "value": v}


def span(trace, parent, name, start, end, attrs, events=()):
    s = {"traceId": trace, "spanId": os.urandom(8).hex(), "name": name, "kind": 1,
         "startTimeUnixNano": str(start), "endTimeUnixNano": str(end),
         "attributes": [attribute(k, v) for k, v in attrs.items()]}
    if parent:
        s["parentSpanId"] = parent
    if events:
        s["events"] = list(events)
    return s


def phase_spans(path, root, start):
    """Child spans and root additions from blood's --self-profile-trace file."""
    import json
    with open(path) as f:
        doc = json.load(f)
    spans, events, attrs = [], [], {}
    for e in doc.get("traceEvents", []):
        if e.get("ph") != "X":
            continue
        a = start + int(e["ts"]) * 1000
        extra = {"blood.phase": e["name"]}
        args = e.get("args", {})
        if "rss_peak_bytes" in args:
            extra["blood.rss_peak_bytes"] = int(args["rss_peak_bytes"])
        spans.append(span(root["traceId"], root["spanId"], e["name"], a, a + int(e["dur"]) * 1000, extra))
    meta = doc.get("metadata", {})
    check = 0
    for item in meta.get("slowest", [])[:16]:
        if item.get("name") == "query wave":
            check += item.get("ns", 0)
        events.append({"name": "blood.slow", "timeUnixNano": str(start), "attributes": [
            attribute("blood.phase", item.get("stage", "")), attribute("blood.item", redact(str(item.get("name", "")))),
            attribute("blood.ms", item.get("ns", 0) / 1e6), attribute("blood.detail", redact(str(item.get("detail", ""))))]})
    if check:
        attrs["blood.check_wave_ms"] = check / 1e6
    if "wall_ns" in meta:
        attrs["blood.reported_wall_ms"] = meta["wall_ns"] / 1e6
    return spans, events, attrs


SCOPE = {"name": "blood-telemetry", "version": "1"}


def store(root_dir, spans):
    """One line of OTLP/JSON per run; the oldest files go when the directory outgrows its cap."""
    append(root_dir, "spans", {"resourceSpans": [{
        "resource": {"attributes": [attribute("service.name", "blood")]},
        "scopeSpans": [{"scope": SCOPE, "spans": spans}]}]})


def store_memory(root_dir, root, verb, points):
    """The run's footprint over time as OTLP/JSON gauges, tied to its trace."""
    metrics = []
    for at, name in ((1, "blood.process.memory.footprint"), (2, "blood.process_tree.memory.footprint")):
        metrics.append({"name": name, "unit": "By", "gauge": {"dataPoints": [
            {"timeUnixNano": str(p[0]), "asInt": str(p[at])} for p in points]}})
    append(root_dir, "metrics", {"resourceMetrics": [{
        "resource": {"attributes": [attribute("service.name", "blood"), attribute("blood.trace_id", root["traceId"]),
                                    attribute("blood.verb", verb)]},
        "scopeMetrics": [{"scope": SCOPE, "metrics": metrics}]}]})


def append(root_dir, stem, doc):
    import json
    line = (json.dumps(doc, separators=(",", ":")) + "\n").encode()
    os.makedirs(root_dir, mode=0o700, exist_ok=True)
    current = os.path.join(root_dir, stem + ".jsonl")
    fd = os.open(current, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(fd, line)
        size = os.fstat(fd).st_size
    finally:
        os.close(fd)
    cap = float(os.environ.get("BLOOD_TELEMETRY_MAX_MB") or 200) * 1e6
    if size <= cap / 8:
        return
    try:
        os.rename(current, os.path.join(root_dir, "%s-%020d.jsonl" % (stem, time.time_ns())))
    except OSError:
        return  # another run did it
    old = sorted(n for n in os.listdir(root_dir) if n.startswith(stem + "-") and n.endswith(".jsonl"))
    sizes = [os.path.getsize(os.path.join(root_dir, n)) for n in old]
    total = sum(sizes)
    for name, n in zip(old, sizes):
        if total <= cap:
            break
        os.unlink(os.path.join(root_dir, name))
        total -= n
    tmp = os.path.join(root_dir, "tmp")
    for name in os.listdir(tmp) if os.path.isdir(tmp) else []:
        p = os.path.join(tmp, name)
        if time.time() - os.path.getmtime(p) > 86400:
            os.unlink(p)


def in_background(work):
    """Runs work() in a process of its own that holds none of the caller's files, so nobody waits for it."""
    if os.fork():
        return
    try:
        os.setsid()
        null = os.open(os.devnull, os.O_RDWR)
        for i in range(3):
            os.dup2(null, i)
        os.closerange(3, 256)
        work()
    except BaseException:
        pass  # telemetry must never be seen
    finally:
        os._exit(0)


def record(root_dir, exe, args, seen):
    verb = verb_of(args)
    status, usage, start, wall = seen["code"], seen["usage"], seen["start"], seen["wall"]
    root = span(seen["trace"], None, "blood " + redact(verb)[:40], start, start + wall, {})
    attrs = {
        "blood.verb": redact(verb)[:40], "blood.args": safe_args(args), "blood.worktree": worktree(),
        "process.exit.code": status if status >= 0 else 128 - status,
        "blood.wall_s": wall / 1e9, "blood.cpu_s": usage.ru_utime + usage.ru_stime,
        "blood.max_rss_bytes": int(usage.ru_maxrss * (1 if sys.platform == "darwin" else 1024)),
        "system.load_1m.start": seen["load"][0], "system.load_1m.end": seen["load"][1],
        "system.cpu.count": os.cpu_count() or 0,
    }
    sampler = seen["sampler"]
    if sampler and sampler.peak:
        attrs["blood.mem.peak_footprint_bytes"] = sampler.peak
        attrs["blood.mem.tree_peak_bytes"] = max(sampler.peak, sampler.tree_peak)
    if seen["profiled"]:
        attrs["blood.memprofile"] = True
    queue_wait = seen["queue_wait"]
    if queue_wait is None:
        queue_wait = os.environ.get("BLOOD_TELEMETRY_QUEUE_WAIT") or None
    if queue_wait is not None:
        attrs["blood.queue_wait_s"] = float(queue_wait)
    if os.environ.get("BLOOD_JOBS", "").isdigit():
        attrs["blood.jobs"] = int(os.environ["BLOOD_JOBS"])
    try:
        attrs["blood.compiler.sha256_16"] = compiler_hash(exe, root_dir)
    except OSError:
        pass
    if verb == "test":
        for k, v in test_counts(seen["tail"].decode(errors="replace")).items():
            attrs["blood.tests." + k] = v
    children, events, trace_file = [], [], seen["trace_file"]
    if trace_file and os.path.exists(trace_file):
        try:
            children, events, more = phase_spans(trace_file, root, start)
            attrs.update(more)
        except (ValueError, KeyError, TypeError):
            pass  # a trace of a shape we do not know: keep the run without stages
        finally:
            os.unlink(trace_file)
    root["attributes"] = [attribute(k, v) for k, v in attrs.items()]
    if events:
        root["events"] = events
    store(root_dir, [root] + children)
    if sampler and len(sampler.points) > 1:
        store_memory(root_dir, root, redact(verb)[:40], sampler.points)


def run(exe, args, queue_wait=None, on_spawn=None):
    """Runs blood, has the run recorded, and returns its exit status (ends by the same signal if blood did).
    Raises only if blood was not started. blood inherits the caller's inheritable files."""
    import select  # noqa: F401  (imported before blood starts, so that nothing can fail to import after)
    import signal
    root_dir = directory()
    verb = verb_of(args)
    trace_file, argv = None, list(args)
    trace, profile, env = os.urandom(16).hex(), None, os.environ
    if os.environ.get("BLOOD_MEMPROFILE", "0") not in ("", "0") and verb in PHASE_VERBS + ("run",):
        try:
            import memprof
            profile = memprof.Session(trace, args, worktree())
            exe, env = profile.exe, profile.env
        except Exception as e:
            sys.stderr.write("(no memory profile: %s)\n" % e)
    try:
        if wants_phases(args):
            tmp = os.path.join(root_dir, "tmp")
            os.makedirs(tmp, mode=0o700, exist_ok=True)
            trace_file = os.path.join(tmp, "%d-%d.json" % (os.getpid(), time.time_ns()))
            argv = ["--self-profile-trace=" + trace_file] + argv
    except OSError:
        trace_file = None
    pipes, actions = {}, []
    if verb == "test" and not os.isatty(1):  # the only verb whose output holds counts
        r, w = os.pipe()  # both ends close on exec; the copies made for the child do not
        pipes[r] = 1
        actions.append((os.POSIX_SPAWN_DUP2, w, 1))
        one, two = os.fstat(1), os.fstat(2)
        if (one.st_dev, one.st_ino) == (two.st_dev, two.st_ino):
            actions.append((os.POSIX_SPAWN_DUP2, w, 2))  # one stream for the reader: one pipe keeps the order
        elif not os.isatty(2):
            r2, w2 = os.pipe()
            pipes[r2] = 2
            actions.append((os.POSIX_SPAWN_DUP2, w2, 2))
    load = os.getloadavg()[0]
    start, t0 = time.time_ns(), time.monotonic_ns()
    # Python ignores these; blood gets them as a shell would give them.
    child = os.posix_spawn(exe, ["blood"] + argv, env, file_actions=actions,
                           setsigdef=[signal.SIGPIPE, getattr(signal, "SIGXFSZ", signal.SIGPIPE)])
    for fd in {a[1] for a in actions}:
        os.close(fd)

    def forward(number, _frame):
        if number == signal.SIGINT and os.isatty(0):
            return  # the terminal has sent it to blood as well
        try:
            os.kill(child, number)
        except ProcessLookupError:
            pass

    for number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGQUIT):
        if signal.getsignal(number) != signal.SIG_IGN:
            signal.signal(number, forward)
    if on_spawn:
        try:
            on_spawn(child)
        except Exception:
            pass
    sampler = None
    if os.environ.get("BLOOD_TELEMETRY_MEMORY") != "0" or profile:
        try:
            sampler = Sampler(child, 0.05 if profile else 0.1, profile and profile.sample)
        except Exception:
            pass  # not macOS, or the child is gone already
    tail, (status, usage) = relay(pipes, child, sampler)
    wall = time.monotonic_ns() - t0
    code = os.waitstatus_to_exitcode(status)
    if profile:
        try:
            profile.finish(code, sampler.peak if sampler else 0, wall / 1e9)
        except Exception as e:
            sys.stderr.write("(memory profile failed: %s)\n" % e)
    try:
        seen = {"trace": trace, "sampler": sampler, "profiled": profile is not None, "code": code, "usage": usage, "start": start, "wall": wall, "tail": tail, "trace_file": trace_file,
                "queue_wait": queue_wait, "load": (load, os.getloadavg()[0])}
        in_background(lambda: record(root_dir, exe, args, seen))
    except Exception:
        pass
    if code < 0:
        signal.signal(-code, signal.SIG_DFL)
        os.kill(os.getpid(), -code)
        return 128 - code
    return code


def find_blood():
    on_path = (os.path.join(d or ".", "blood") for d in os.environ.get("PATH", "").split(os.pathsep))
    found = next((p for p in on_path if os.path.isfile(p) and os.access(p, os.X_OK)), None)
    exe = os.environ.get("BLOOD_BIN") or found or os.path.expanduser("~/.blood/bin/blood")
    if os.path.realpath(exe) == os.path.realpath(__file__):
        sys.exit("blood_telemetry: `blood` on PATH is this wrapper; set BLOOD_BIN to the compiler")
    return exe


def main():
    args, exe = sys.argv[1:], find_blood()
    if enabled(args):
        try:
            code = run(exe, args)
            os._exit(code)  # nothing is buffered here, and ending the interpreter takes time
        except OSError as e:
            sys.exit("blood_telemetry: cannot run %s: %s" % (exe, e.strerror))
    os.execvp(exe, ["blood"] + args)


if __name__ == "__main__":
    main()
