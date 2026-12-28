"""How long the editor waits while the whole workspace is checked in the background.

    python3 tests/latency.py PROJECT FILE:LINE:COLUMN BINARY [BINARY ...] [--every MS] [--runs N] [--level LEVEL] [--edits]

Starts `serve` with an empty cache, asks for hover at the place (all counted from 1) every MS milliseconds
(default 150) from the first answer until everything is checked, and prints for each binary: the
times to the file's outline and to the first hover, the median, the 95th of a hundred and the longest wait after it, and when
everything was checked with how much processor time. With --edits a line is
added to or taken from the end of the file before each question. The binaries take turns. All must publish the
same diagnostics and answer every question alike, or it exits 1."""
import argparse, json, os, resource, shutil, statistics, subprocess, sys, tempfile, threading, time

ap = argparse.ArgumentParser()
ap.add_argument("project"); ap.add_argument("place"); ap.add_argument("tools", nargs="+")
ap.add_argument("--every", type=float, default=150); ap.add_argument("--runs", type=int, default=2); ap.add_argument("--level", default="balanced"); ap.add_argument("--edits", action="store_true")
o = ap.parse_args()
root = os.path.realpath(o.project)
rel, line, col = o.place.rsplit(":", 2)
path = os.path.join(root, rel)


def once(tool):
    cache = tempfile.mkdtemp(prefix="langserve-latency-")
    t0 = time.perf_counter()
    p = subprocess.Popen([os.path.abspath(tool), "serve", "--root", root, "--mode", "source", "--performance", o.level], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env={**os.environ, "LANGSERVE_CACHE": cache})
    asked, waits, answers, shown, end, outline = {}, [], [], {}, {}, []
    got = threading.Condition()

    def send(m):
        b = json.dumps({"jsonrpc": "2.0", **m}).encode()
        p.stdin.write(b"Content-Length: %d\r\n\r\n" % len(b) + b); p.stdin.flush()

    def read():
        while h := p.stdout.readline():
            size = int(h.split(b":")[1]); p.stdout.readline()
            m = json.loads(p.stdout.read(size)); t = time.perf_counter()
            with got:
                if m.get("method") == "textDocument/publishDiagnostics": shown[m["params"]["uri"]] = m["params"]["diagnostics"]
                elif m.get("method") == "$/langserve/checked": end["t"] = t - t0
                elif "method" not in m and m["id"] in asked: 
                    r = json.dumps(m.get("result"), sort_keys=True)
                    if m["id"] == 2: outline.extend((t - asked.pop(2), r))
                    else: waits.append(t - asked.pop(m["id"])); answers.append(r)
                got.notify_all()
        with got: end.setdefault("t", None); got.notify_all()

    threading.Thread(target=read, daemon=True).start()
    uri = "file://" + path
    with open(path, encoding="utf-8") as f: text = f.read()
    send({"id": 1, "method": "initialize", "params": {"processId": None, "rootUri": "file://" + root, "capabilities": {}}})
    send({"method": "initialized", "params": {}})
    send({"method": "textDocument/didOpen", "params": {"textDocument": {"uri": uri, "languageId": "x", "version": 1, "text": text}}})
    n = 2
    with got: asked[2] = t0
    send({"id": 2, "method": "textDocument/documentSymbol", "params": {"textDocument": {"uri": uri}}})
    while "t" not in end:
        n += 1
        if o.edits and n > 3: send({"method": "textDocument/didChange", "params": {"textDocument": {"uri": uri, "version": n}, "contentChanges": [{"text": text + "\n" * (n % 2)}]}})
        with got: asked[n] = time.perf_counter() if n > 3 else t0
        send({"id": n, "method": "textDocument/hover", "params": {"textDocument": {"uri": uri}, "position": {"line": int(line) - 1, "character": int(col) - 1}}})
        with got:
            got.wait_for(lambda: n not in asked or end.get("t", 1) is None, 120)
            got.wait_for(lambda: "t" in end, o.every / 1000)
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    p.kill(); p.wait()
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    shutil.rmtree(cache, ignore_errors=True)
    if end["t"] is None: sys.exit(tool + " stopped by itself")
    cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    return waits, answers, {k: sorted(json.dumps(d, sort_keys=True) for d in v) for k, v in shown.items() if v}, end["t"], cpu, outline


rows, first, bad = {t: [] for t in o.tools}, None, 0
for _ in range(o.runs):
    for t in o.tools:
        r = once(t)
        rows[t].append(r)
        if len(set(r[1])) > 1: bad = 1; print("%s took an answer back: %s" % (t, sorted(set(r[1]))[:3]))
        what = (r[1][-1], r[2], r[5][1])
        if first is None: first = what
        elif first != what:
            bad = 1
            ds = [k for k in {*first[1], *r[2]} if first[1].get(k) != r[2].get(k)]
            print("%s says something else: hover %s, outline %s, diagnostics of %d files, such as %s" % (t, "the same" if first[0] == what[0] else "differs", "the same" if first[2] == what[2] else "differs", len(ds), ds[:2]))
print("%-24s %10s %9s %9s %9s %9s %6s %10s %8s" % ("", "outline ms", "first ms", "median ms", "95% ms", "most ms", "asked", "checked s", "CPU s"))
for t in o.tools:
    rs = rows[t]
    w = sorted(x * 1000 for r in rs for x in r[0][1:]) or [0]
    print("%-24s %10.0f %9.0f %9.1f %9.1f %9.1f %6d %10.2f %8.2f" % (os.path.basename(t), statistics.median(r[5][0] for r in rs) * 1000, statistics.median(r[0][0] for r in rs) * 1000, statistics.median(w), w[int(len(w) * .95)], w[-1], len(w), statistics.median(r[3] for r in rs), statistics.median(r[4] for r in rs)))
sys.exit(bad)
