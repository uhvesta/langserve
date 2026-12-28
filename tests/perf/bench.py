#!/usr/bin/env python3
"""What langserve costs on real repositories.

    bench.py BINARY REPO... [--against OLD] [--runs N] [--phases full,cold,edit,warm] [-o OUT.json]
    bench.py --table OUT.json...          the table of saved results

  full  `check`, nothing cached
  cold  `serve` in a project never opened: hover at once, then again until the background check is
        done. When the first answer came, when the first right one (the one still given at the end),
        and whether an answer was ever taken back.
  edit  `check` again after one file of a copy got one more declaration
  warm  a second start with the cache there: `check`, and the first hover through `serve`

Release builds only. One measured process at a time; it is stopped when its resident memory passes
--max-rss or the machine runs short (--min-free). Each number has the load average beside it: on a
busy machine trust CPU seconds and memory, not wall time. Everything is written under --work (caches,
copies of repositories); the repositories themselves are only read. `serve` runs in mode `source`,
so that no build tool is started in them.

The answers, and so the cost, depend on what is found of the toolchains: set GOROOT, JAVA_HOME and
VIRTUAL_ENV (or have go and java on PATH) as a user of those languages would; they are saved.

The hover position of each repository is chosen once (a call in a source file of its main language
whose definition is in another file) and kept in --positions, so that later runs and other binaries
ask the same question."""
import argparse, json, os, queue, re, shutil, signal, statistics, subprocess, sys, tempfile, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
EXT = {".go": "go", ".py": "python", ".rs": "rust", ".java": "java", ".bzl": "starlark"}
SKIP = {".git", "target", "node_modules", "vendor", "testdata", "third_party", "__pycache__"}
GiB = 1 << 30


# ---------------------------------------------------------------- one measured process

def free_gib():
    v = subprocess.check_output(["vm_stat"], text=True)
    page = int(re.search(r"page size of (\d+)", v)[1])
    return sum(int(re.search(k + r":\s+(\d+)", v)[1]) for k in
               ("Pages free", "Pages inactive", "Pages speculative", "Pages purgeable")) * page / GiB


class Proc:
    """A child that is watched while it runs and measured when it ends."""
    def __init__(self, cmd, env, opt, limit, **kw):
        self.opt, self.why, self.over = opt, None, threading.Event()
        self.load = os.getloadavg()[0]
        self.start = time.perf_counter()
        self.p = subprocess.Popen(cmd, env=env, **kw)
        self.dog = threading.Thread(target=self.watch, args=(limit,), daemon=True)
        self.dog.start()

    def watch(self, limit):
        n = 0
        while not self.over.wait(0.25):
            why = None
            if time.perf_counter() - self.start > limit: why = "time limit %ds" % limit
            r = subprocess.run(["ps", "-o", "rss=", "-p", str(self.p.pid)], capture_output=True, text=True).stdout.strip()
            if r and int(r) * 1024 > self.opt.max_rss * GiB: why = "RSS over %g GiB" % self.opt.max_rss
            if n % 8 == 0 and free_gib() < self.opt.min_free: why = "machine short of memory (%.1f GiB free)" % free_gib()
            n += 1
            if why and not self.over.is_set():
                self.why = why
                try: os.kill(self.p.pid, signal.SIGKILL)
                except ProcessLookupError: pass
                return

    def wait(self):
        _, status, u = os.wait4(self.p.pid, 0)
        wall = time.perf_counter() - self.start
        self.over.set()
        self.p.returncode = os.waitstatus_to_exitcode(status)
        m = {"wall": wall, "cpu": u.ru_utime + u.ru_stime, "rss": u.ru_maxrss / (1 << 20), "exit": self.p.returncode,
             "load": self.load}
        if self.why: m["stopped"] = self.why
        elif self.p.returncode < 0: m["crashed"] = signal.Signals(-self.p.returncode).name
        return m


def env_for(cache):
    env = {k: v for k, v in os.environ.items() if not k.startswith("LANGSERVE_")}
    if cache is None: env["LANGSERVE_NO_CACHE"] = "1"
    else: env["LANGSERVE_CACHE"] = cache
    return env


def check(binary, root, cache, opt):
    with tempfile.TemporaryFile("w+") as out, tempfile.TemporaryFile("w+") as err:
        m = Proc([binary, "--time", "--mode", "source", "--root", root, "check"], env_for(cache), opt,
                 opt.timeout, stdout=out, stderr=err, stdin=subprocess.DEVNULL, cwd=opt.work).wait()
        out.seek(0); err.seek(0)
        text, said = out.read(), err.read()
    m["diagnostics"] = sum(1 for l in text.split("\n") if re.match(r"\S+?:\d+:\d+: ", l))
    t = re.search(r"open (\d+) ms, prepare (\d+) ms, answer (\d+) us, (\d+) files as before.*?, (\d+) files\n", said)
    if t: m.update(open_ms=int(t[1]), answer_ms=int(t[3]) / 1000, kept=int(t[4]), files=int(t[5]))
    if m["exit"] not in (0, 1): m["stderr"] = said[-600:]
    return m


# ---------------------------------------------------------------- the language server

class Server:
    def __init__(self, binary, root, cache, opt):
        self.proc = Proc([binary, "serve"], env_for(cache), opt, opt.timeout, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=opt.work)
        self.q, self.n, self.checked, self.root = queue.Queue(), 0, None, root
        threading.Thread(target=self.read, daemon=True).start()
        self.send({"jsonrpc": "2.0", "id": "init", "method": "initialize", "params": {
            "rootUri": "file://" + root, "capabilities": {"general": {"positionEncodings": ["utf-8"]}},
            "initializationOptions": {"mode": "source"}}})
        self.send({"jsonrpc": "2.0", "method": "initialized", "params": {}})

    def read(self):
        f = self.proc.p.stdout
        while True:
            n = 0
            while True:
                l = f.readline()
                if not l: self.q.put((None, time.perf_counter())); return
                if l == b"\r\n": break
                if l.lower().startswith(b"content-length"): n = int(l.split(b":")[1])
            self.q.put((json.loads(f.read(n)), time.perf_counter()))

    def send(self, m):
        b = json.dumps(m).encode()
        try: self.proc.p.stdin.write(b"Content-Length: %d\r\n\r\n" % len(b) + b); self.proc.p.stdin.flush()
        except (BrokenPipeError, ValueError): pass

    def take(self, want=None, wait=None):
        """Reads until the answer to `want` (or for `wait` seconds). (answer, when), or (None, None)."""
        end = None if wait is None else time.perf_counter() + wait
        while True:
            try: m, t = self.q.get(timeout=None if end is None else max(0, end - time.perf_counter()))
            except queue.Empty: return None, None
            if m is None: self.q.put((None, t)); return None, -1
            if m.get("method") == "$/langserve/checked" and self.checked is None: self.checked = t - self.proc.start
            if want is not None and m.get("id") == want and "method" not in m: return m, t

    def ask(self, method, params):
        self.n += 1
        self.send({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params})
        return self.n

    def open(self, rel):
        path = os.path.join(self.root, rel)
        with open(path, encoding="utf-8", errors="replace") as f: text = f.read()
        self.send({"jsonrpc": "2.0", "method": "textDocument/didOpen", "params": {"textDocument": {
            "uri": "file://" + path, "version": 1, "text": text, "languageId": "x"}}})

    def at(self, pos, method="textDocument/hover"):
        return self.ask(method, {"textDocument": {"uri": "file://" + os.path.join(self.root, pos["file"])},
                                 "position": {"line": pos["line"], "character": pos["char"]}})

    def close(self):
        self.send({"jsonrpc": "2.0", "id": "bye", "method": "shutdown"})
        self.send({"jsonrpc": "2.0", "method": "exit"})
        m = self.proc.wait()
        try: self.proc.p.stdin.close()
        except BrokenPipeError: pass
        return m


def hover_text(answer):
    c = ((answer or {}).get("result") or {}).get("contents")
    if isinstance(c, dict): c = c.get("value")
    return c or ""


def head(text):
    """The first code block: the signature or type, without what is said about failures."""
    m = re.search(r"```\w*\n(.*?)```", text, re.S)
    return (m[1] if m else text).split("\nerrors:")[0].split("\nmay panic")[0].strip()


def session(binary, root, cache, pos, opt, until_checked=True):
    s = Server(binary, root, cache, opt)
    s.open(pos["file"])
    answers, gap = [], 0.05
    while True:
        done = s.checked is not None
        want = s.at(pos)
        m, t = s.take(want)
        if m is None: break
        answers.append((t - s.proc.start, hover_text(m)))
        if done or not until_checked: break
        if s.take(wait=gap)[1] == -1: break
        gap = min(gap * 2, 2.0)
    m = s.close()
    m["answers"] = len(answers)
    m["checked"] = s.checked
    if answers:
        final = answers[-1][1]
        seen = [head(a) for _, a in answers]
        m["first"] = next((t for t, a in answers if a), None)
        m["right"] = next((t for t, a in answers if a and head(a) == head(final)), None)
        m["right_all"] = next((t for t, a in answers if a and a == final), None)
        m["taken_back"] = any(a and a != b for a, b in zip(seen, seen[1:]))
        m["text_changed"] = any(a and a != b for (_, a), (_, b) in zip(answers, answers[1:]))
        m["final"] = final[:600]
    return m


# ---------------------------------------------------------------- the question to ask

def sources(root):
    for d, ds, fs in os.walk(root):
        ds[:] = sorted(x for x in ds if x not in SKIP and not x.startswith("."))
        for f in sorted(fs):
            lang = EXT.get(os.path.splitext(f)[1])
            if lang: yield lang, os.path.relpath(os.path.join(d, f), root)


def plain_files(root):
    """The files of the repository's main language that are not tests, of an ordinary size."""
    by = {}
    for lang, rel in sources(root): by.setdefault(lang, []).append(rel)
    lang = max(by, key=lambda k: len(by[k]))
    out = [f for f in by[lang] if not re.search(r"(^|/)(tests?|benches|examples|docs|hack)/|_test\.|/test_|Test\.java", f)
           and 3000 < os.path.getsize(os.path.join(root, f)) < 60000]
    return lang, out or by[lang]


def calibrate(binary, root, opt):
    lang, files = plain_files(root)
    mid = len(files) // 2
    cache = tempfile.mkdtemp(dir=opt.work, prefix="cal-")
    s = Server(binary, root, cache, opt)
    best = None
    for rel in files[mid:mid + 12]:
        with open(os.path.join(root, rel), "rb") as f: lines = f.read().split(b"\n")
        cands = [(n, m.start(1)) for n, l in enumerate(lines) if not l.lstrip().startswith((b"//", b"#", b"*", b"use ", b"import", b"from "))
                 for m in [re.search(rb"[\w\)\]]\.([A-Za-z_]\w{3,})\(", l)] if m]
        if not cands: continue
        s.open(rel)
        for n, c in cands[len(cands) // 3:][:8]:
            pos = {"file": rel, "line": n, "char": c, "lang": lang, "text": lines[n].decode("utf-8", "replace").strip()[:120]}
            h, _ = s.take(s.at(pos))
            d, _ = s.take(s.at(pos, "textDocument/definition"))
            if h is None or d is None: break
            r = d.get("result")
            r = r[0] if isinstance(r, list) and r else r
            uri = (r or {}).get("uri", "") if isinstance(r, dict) else ""
            if hover_text(h) and uri:
                best = best or pos
                if not uri.endswith("/" + rel) and uri.startswith("file://" + root + "/"):
                    s.close(); shutil.rmtree(cache, ignore_errors=True); return pos
        if s.proc.over.is_set() or s.proc.why: break
    s.close(); shutil.rmtree(cache, ignore_errors=True)
    return best


# ---------------------------------------------------------------- the phases

def add_declaration(path, lang, n):
    with open(path, encoding="utf-8", errors="surrogateescape") as f: t = f.read()
    name = "zzBench%d" % n
    if lang == "go": t += "\nfunc %s() {}\n" % name
    elif lang == "rust": t += "\npub fn %s() {}\n" % name
    elif lang == "java":
        i = t.rindex("}"); t = t[:i] + "    static void %s() {}\n" % name + t[i:]
    else: t += "\ndef %s():\n    pass\n" % name
    with open(path, "w", encoding="utf-8", errors="surrogateescape") as f: f.write(t)


def bench(repo, bins, opt, positions):
    root = os.path.realpath(os.path.expanduser(repo))
    name = os.path.basename(root)
    pos = positions.get(name)
    if pos is None and {"cold", "warm", "edit"} & set(opt.phases):
        pos = calibrate(bins["new"], root, opt)
        if pos:
            positions[name] = pos
            with open(opt.positions, "w") as f: json.dump(positions, f, indent=1, sort_keys=True)
    r = {"repo": name, "root": root, "position": pos, "bins": {k: {} for k in bins}}
    own = {k: tempfile.mkdtemp(dir=opt.work, prefix="%s-%s-" % (name, k)) for k in bins}
    dead = set()

    def take(k, phase, m):
        r["bins"][k].setdefault(phase, []).append(m)
        bad = m.get("stopped") or m.get("crashed")
        if bad: dead.add((k, phase))
        print("%-14s %-4s %-6s wall %7.2f  cpu %7.2f  rss %6.0f MB  load %5.1f %s" % (
            name, k, phase, m["wall"], m["cpu"], m["rss"], m["load"], bad or ""), flush=True)

    def rounds(phase, one):
        for i in range(opt.runs):
            for k in (list(bins) if i % 2 == 0 else list(bins)[::-1]):
                if (k, phase) not in dead: one(k, i)

    try:
        if "full" in opt.phases: rounds("full", lambda k, i: take(k, "full", check(bins[k], root, None, opt)))
        if "cold" in opt.phases and pos:
            def cold(k, i):
                c = tempfile.mkdtemp(dir=own[k])
                take(k, "cold", session(bins[k], root, c, pos, opt))
                shutil.rmtree(c, ignore_errors=True)
            rounds("cold", cold)
        if {"edit", "warm"} & set(opt.phases) and pos:
            # A copy that shares its blocks with the original (APFS), one for each binary.
            copies, caches = {}, {}
            for k in bins:
                copies[k], caches[k] = os.path.join(own[k], "repo"), os.path.join(own[k], "cache")
                subprocess.run(["cp", "-Rc", root, copies[k]], check=True)
                take(k, "first", check(bins[k], copies[k], caches[k], opt))
            if "warm" in opt.phases:
                rounds("warm", lambda k, i: take(k, "warm", check(bins[k], copies[k], caches[k], opt)))
                rounds("whover", lambda k, i: take(k, "whover", session(bins[k], copies[k], caches[k], pos, opt, False)))
            if "edit" in opt.phases:
                def edit(k, i):
                    add_declaration(os.path.join(copies[k], pos["file"]), pos["lang"], i)
                    take(k, "edit", check(bins[k], copies[k], caches[k], opt))
                rounds("edit", edit)
    finally:
        for d in own.values(): shutil.rmtree(d, ignore_errors=True)
    return r


# ---------------------------------------------------------------- the table

def med(ms, key):
    v = [m[key] for m in ms if m.get(key) is not None and not m.get("stopped") and not m.get("crashed")]
    if not v: return "-"
    x = statistics.median(v)
    s = "%.0f" % x if x >= 100 else "%.2f" % x
    if len(v) > 1:
        d = max(v) - min(v)
        s += " +-%s" % ("%.0f" % (d / 2) if x >= 100 else "%.2f" % (d / 2))
    return s


def table(results):
    out = ["| repository | binary | phase | runs | wall s (provisional) | CPU s | peak RSS MB | load | notes |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        for k, phases in r["bins"].items():
            for phase, ms in phases.items():
                notes = []
                for key in ("stopped", "crashed"):
                    notes += sorted({"%s: %s" % (key, m[key]) for m in ms if m.get(key)})
                if phase in ("cold", "whover"):
                    notes.append("first %s s, right %s s, all of it %s s" % (med(ms, "first"), med(ms, "right"), med(ms, "right_all")))
                    if phase == "cold": notes.append("checked %s s" % med(ms, "checked"))
                    if any(m.get("taken_back") for m in ms): notes.append("**answer taken back**")
                    elif any(m.get("text_changed") for m in ms): notes.append("failure text grew or changed")
                elif any("diagnostics" in m for m in ms):
                    notes.append("%d diagnostics" % ms[-1].get("diagnostics", 0))
                    if phase in ("edit", "warm"): notes.append("%s files as before of %s" % (ms[-1].get("kept", "?"), ms[-1].get("files", "?")))
                out.append("| %s | %s | %s | %d | %s | %s | %s | %.0f | %s |" % (
                    r["repo"], k, {"whover": "warm hover", "first": "check, writes cache"}.get(phase, phase), len(ms),
                    med(ms, "wall"), med(ms, "cpu"), med(ms, "rss"), statistics.median(m["load"] for m in ms), "; ".join(notes)))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("args", nargs="+")
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--against")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--phases", default="full,cold,warm,edit", type=lambda s: s.split(","))
    ap.add_argument("--work", default=os.path.join(tempfile.gettempdir(), "langserve-bench"))
    ap.add_argument("--positions", default=os.path.join(HERE, "positions.json"))
    ap.add_argument("--max-rss", type=float, default=5.0, help="GiB")
    ap.add_argument("--min-free", type=float, default=1.0, help="GiB")
    ap.add_argument("--timeout", type=int, default=600, help="seconds for one process")
    ap.add_argument("-o", "--out")
    ap.add_argument("--kept-shim", action="store_true",
                    help="let check results be kept where the binary cannot find itself (see docs/perf.md)")
    opt = ap.parse_args()
    if opt.table:
        results = []
        for f in opt.args:
            with open(f) as h: saved = json.load(h)
            if saved.get("kept_shim"):
                for r in saved["results"]:
                    r["bins"] = {k + " (shim)": v for k, v in r["bins"].items()}
            results += saved["results"]
        print(table(results)); return
    if len(opt.args) < 2: ap.error("BINARY and at least one REPO")
    bins = {"new": os.path.abspath(opt.args[0])}
    if opt.against: bins["old"] = os.path.abspath(opt.against)
    opt.work = os.path.realpath(opt.work)
    os.makedirs(opt.work, exist_ok=True)
    if opt.kept_shim:
        # The binary takes its first argument for its own name; a file of that name on PATH stands in.
        shim = tempfile.mkdtemp(dir=opt.work, prefix="shim-")
        for n in ("--time", "serve"):
            open(os.path.join(shim, n), "w").close(); os.chmod(os.path.join(shim, n), 0o755)
        os.environ["PATH"] = shim + os.pathsep + os.environ["PATH"]
    positions = {}
    if os.path.exists(opt.positions):
        with open(opt.positions) as f: positions = json.load(f)
    out = opt.out or os.path.join(opt.work, "bench.json")
    results = []
    for repo in opt.args[1:]:
        results.append(bench(repo, bins, opt, positions))
        with open(out, "w") as f: json.dump({"binaries": bins, "kept_shim": opt.kept_shim,
                                 "env": {k: os.environ.get(k) for k in ("GOROOT", "JAVA_HOME", "VIRTUAL_ENV")}, "results": results}, f, indent=1)
    print("\n" + table(results) + "\n\nwritten to " + out)


if __name__ == "__main__":
    main()
