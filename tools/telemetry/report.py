#!/usr/bin/env python3
"""report.py [--since WHEN] [--until WHEN] [--compare A..B C..D] [--top N] [--dir DIR]
report.py --profiles            the memory profiles kept
report.py --diff ID ID          two of them side by side (an ID may be its start or its end, or `last`)

WHEN is an age (90m, 6h, 3d) or a local date/time (2026-12-28, 2026-12-28T13:00). A range for
--compare is FROM..TO; either side may be empty.
"""
import argparse
import datetime
import glob
import json
import os
import sys
import time
from collections import defaultdict

import blood_telemetry


def value(v):
    if "intValue" in v:
        return int(v["intValue"])
    if "arrayValue" in v:
        return [value(x) for x in v["arrayValue"].get("values", [])]
    return next(iter(v.values()))


def attrs(s):
    return {a["key"]: value(a["value"]) for a in s.get("attributes", [])}


def load(directory):
    """One dict per run: the root span's attributes, its time, its phases (seconds) and slow items."""
    runs = []
    for path in sorted(glob.glob(os.path.join(directory, "spans*.jsonl"))):
        with open(path, errors="replace") as f:
            for line in f:
                try:
                    spans = [s for r in json.loads(line)["resourceSpans"] for c in r["scopeSpans"] for s in c["spans"]]
                    root = next(s for s in spans if "parentSpanId" not in s)
                    run = attrs(root)
                    run["start"] = int(root["startTimeUnixNano"]) / 1e9
                    phases, intervals = defaultdict(float), []
                    for s in spans:
                        if s is not root:
                            a, b = int(s["startTimeUnixNano"]), int(s["endTimeUnixNano"])
                            phases[s["name"]] += (b - a) / 1e9
                            intervals.append((a, b))
                    covered, end = 0, 0
                    for a, b in sorted(intervals):
                        covered += max(0, b - max(a, end))
                        end = max(end, b)
                    if intervals:
                        phases["(outside any stage)"] = max(0.0, run["blood.wall_s"] - covered / 1e9)
                    run["phases"] = dict(phases)
                    run["slow"] = [attrs(e) for e in root.get("events", []) if e["name"] == "blood.slow"]
                    runs.append(run)
                except (ValueError, KeyError, StopIteration):
                    continue  # a line cut short
    return runs


def when(text, default):
    if not text:
        return default
    unit = {"s": 1, "m": 60, "h": 3600, "d": 86400}.get(text[-1])
    if unit and text[:-1].replace(".", "", 1).isdigit():
        return time.time() - float(text[:-1]) * unit
    return datetime.datetime.fromisoformat(text).timestamp()


def between(runs, since, until):
    a, b = when(since, 0), when(until, float("inf"))
    return [r for r in runs if a <= r["start"] <= b]


def quantile(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else 0.0


def table(title, rows, head):
    print("\n## " + title)
    if not rows:
        print("(no data)")
        return
    rows = [head] + [[("%.2f" % c) if isinstance(c, float) else str(c) for c in r] for r in rows]
    widths = [max(len(r[i]) for r in rows) for i in range(len(head))]
    for r in rows:
        print("  ".join(c.ljust(w) if i == 0 else c.rjust(w) for i, (c, w) in enumerate(zip(r, widths))).rstrip())


def grouped(runs, key):
    groups = defaultdict(list)
    for r in runs:
        groups[r.get(key, "?")].append(r)
    rows = []
    for name, g in groups.items():
        walls = [r["blood.wall_s"] for r in g]
        rows.append([name, len(g), sum(walls), quantile(walls, 0.5), quantile(walls, 0.9), max(walls),
                     sum(r.get("blood.cpu_s", 0.0) for r in g), sum(r.get("blood.queue_wait_s", 0.0) for r in g),
                     sum(1 for r in g if r.get("process.exit.code"))])
    return sorted(rows, key=lambda r: -r[2])


GROUP_HEAD = ["", "runs", "total s", "p50 s", "p90 s", "max s", "cpu s", "queued s", "nonzero"]


def phase_totals(runs):
    total = defaultdict(float)
    for r in runs:
        for name, s in r["phases"].items():
            total[name] += s
    return total


def reuse(runs):
    tests = [r for r in runs if "blood.tests.executed" in r]
    ran = sum(r["blood.tests.executed"] for r in tests)
    cached = sum(r.get("blood.tests.cached", 0) for r in tests)
    return {"test runs with counts": len(tests), "tests executed": ran, "tests cached": cached,
            "test reuse %": 100.0 * cached / (ran + cached) if ran + cached else 0.0,
            "test runs that executed nothing": sum(1 for r in tests if not r["blood.tests.executed"])}


def peak_mb(r):
    """Peak footprint; max RSS for runs recorded without it."""
    return (r.get("blood.mem.peak_footprint_bytes") or r.get("blood.max_rss_bytes", 0)) // 1000000


def memory_by(runs, key):
    groups = defaultdict(list)
    for r in runs:
        if r.get("blood.mem.peak_footprint_bytes"):
            groups[r.get(key, "?")].append(r)
    rows = [[n, len(g), quantile([peak_mb(r) for r in g], 0.5), quantile([peak_mb(r) for r in g], 0.9),
             max(peak_mb(r) for r in g), max(r.get("blood.mem.tree_peak_bytes", 0) for r in g) // 1000000]
            for n, g in groups.items()]
    return sorted(rows, key=lambda r: -r[4])


MEMORY_HEAD = ["", "runs", "p50 MB", "p90 MB", "max MB", "max tree MB"]


def profile_named(found, name):
    if name == "last" and found:
        return found[-1]
    got = [p for p in found if p["id"].startswith(name) or p["id"].endswith(name)]
    if len(got) != 1:
        sys.exit("%s profiles match %r" % (len(got), name))
    return got[0]


def list_profiles(found):
    table("Memory profiles", [[
        p["id"], p.get("peak_footprint_bytes", 0) // 1000000, (p.get("snapshot_footprint_bytes") or 0) // 1000000,
        p.get("live_bytes", 0) // 1000000, p.get("vmmap", {}).get("malloc_total", {}).get("frag_percent", "-"),
        p.get("worktree", "?"), " ".join(p.get("args", []))[:50]] for p in found],
        ["id", "peak MB", "snap MB", "live MB", "frag %", "worktree", "args"])
    if found:
        print("\nfiles in " + os.path.dirname(found[0]["dir"]))


def diff_profiles(a, b):
    print("A: %s (%s)\nB: %s (%s)" % (a["id"], " ".join(a.get("args", [])), b["id"], " ".join(b.get("args", []))))
    rows = [[k, a.get(k, 0) / 1e6, b.get(k, 0) / 1e6, (b.get(k, 0) - a.get(k, 0)) / 1e6]
            for k in ("peak_footprint_bytes", "live_bytes")]
    table("Totals (MB)", rows, ["", "A", "B", "B - A"])
    for title, key in (("Allocated by (MB)", "top_self"), ("Including callees (MB)", "top_total")):
        x = {f["function"]: f["bytes"] / 1e6 for f in a.get(key, [])}
        y = {f["function"]: f["bytes"] / 1e6 for f in b.get(key, [])}
        rows = [[n[-90:], x.get(n, 0.0), y.get(n, 0.0), y.get(n, 0.0) - x.get(n, 0.0)] for n in set(x) | set(y)]
        table(title, sorted(rows, key=lambda r: (-abs(r[3]), -r[1]))[:20], ["function", "A", "B", "B - A"])


def report(runs, top):
    print("%d runs, %.1f s of wall time, %.1f s of CPU, %.1f s queued" % (
        len(runs), sum(r["blood.wall_s"] for r in runs), sum(r.get("blood.cpu_s", 0) for r in runs),
        sum(r.get("blood.queue_wait_s", 0) for r in runs)))
    slow = sorted(runs, key=lambda r: -r["blood.wall_s"])[:top]
    table("Slowest runs", [[
        "%s %s" % (time.strftime("%m-%d %H:%M:%S", time.localtime(r["start"])), r.get("blood.worktree", "?")),
        r["blood.wall_s"], r.get("blood.cpu_s", 0.0), peak_mb(r), r.get("process.exit.code", 0),
        ",".join("%s=%.1f" % p for p in sorted(r["phases"].items(), key=lambda p: -p[1])[:3]) or "-",
        " ".join(r.get("blood.args", []))[:70]] for r in slow],
        ["when, worktree", "wall s", "cpu s", "peak MB", "exit", "top stages", "args"])
    table("By verb", grouped(runs, "blood.verb"), GROUP_HEAD)
    table("By worktree", grouped(runs, "blood.worktree"), GROUP_HEAD)
    table("By compiler", grouped(runs, "blood.compiler.sha256_16"), GROUP_HEAD)
    table("Peak memory by verb", memory_by(runs, "blood.verb"), MEMORY_HEAD)
    table("Peak memory by worktree", memory_by(runs, "blood.worktree"), MEMORY_HEAD)
    traced = [r for r in runs if r["phases"]]
    total = phase_totals(traced)
    whole = sum(r["blood.wall_s"] for r in traced)
    table("By stage (%d of %d runs have stages)" % (len(traced), len(runs)),
          [[n, s, 100 * s / whole if whole else 0.0] for n, s in sorted(total.items(), key=lambda p: -p[1])],
          ["stage", "total s", "% of wall"])
    items = sorted(((i.get("blood.ms", 0.0) / 1000, i.get("blood.phase", ""), i.get("blood.item", ""), r.get("blood.worktree", ""))
                    for r in runs for i in r["slow"]), reverse=True)[:top]
    table("Slowest items Blood named", [["%s %s" % (p, n), s, w] for s, p, n, w in items], ["item", "s", "worktree"])
    table("Reuse", [[k, v] for k, v in reuse(runs).items()], ["measure", "value"])


def compare(a, b):
    print("A: %d runs    B: %d runs" % (len(a), len(b)))
    for title, key in (("By verb (seconds per run)", "blood.verb"), ("By worktree (seconds per run)", "blood.worktree")):
        ga = {r[0]: r for r in grouped(a, key)}
        gb = {r[0]: r for r in grouped(b, key)}
        rows = []
        for n in sorted(set(ga) | set(gb)):
            x, y = ga.get(n), gb.get(n)
            mx, my = (x[2] / x[1] if x else 0.0), (y[2] / y[1] if y else 0.0)
            rows.append([n, x[1] if x else 0, y[1] if y else 0, mx, my, x[3] if x else 0.0, y[3] if y else 0.0,
                         "%+.0f%%" % (100 * (my - mx) / mx) if x and y and mx else "-"])
        table(title, rows, ["", "runs A", "runs B", "mean A", "mean B", "p50 A", "p50 B", "mean B vs A"])
    for title, key in (("Peak memory by verb (MB)", "blood.verb"), ("Peak memory by worktree (MB)", "blood.worktree")):
        ma = {r[0]: r for r in memory_by(a, key)}
        mb = {r[0]: r for r in memory_by(b, key)}
        table(title, [[n, ma[n][2], mb[n][2], ma[n][4], mb[n][4], "%+.0f%%" % (100 * (mb[n][2] - ma[n][2]) / max(1, ma[n][2]))]
                      for n in sorted(set(ma) & set(mb))], ["", "p50 A", "p50 B", "max A", "max B", "p50 B vs A"])
    ta, tb = [r for r in a if r["phases"]], [r for r in b if r["phases"]]
    pa, pb = phase_totals(ta), phase_totals(tb)
    rows = [[n, pa.get(n, 0.0) / max(1, len(ta)), pb.get(n, 0.0) / max(1, len(tb))] for n in set(pa) | set(pb)]
    table("Stages (seconds per run that has stages)", sorted(rows, key=lambda r: -max(r[1], r[2])), ["stage", "A", "B"])
    ra, rb = reuse(a), reuse(b)
    table("Reuse", [[k, ra[k], rb[k]] for k in ra], ["measure", "A", "B"])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--since")
    p.add_argument("--until")
    p.add_argument("--compare", nargs=2, metavar="FROM..TO")
    p.add_argument("--top", type=int, default=15)
    p.add_argument("--dir", default=blood_telemetry.directory())
    p.add_argument("--profiles", action="store_true")
    p.add_argument("--diff", nargs=2, metavar="ID")
    o = p.parse_args()
    if o.profiles or o.diff:
        os.environ["BLOOD_TELEMETRY_DIR"] = o.dir
        import memprof
        found = memprof.profiles()
        if o.diff:
            diff_profiles(*[profile_named(found, n) for n in o.diff])
        else:
            list_profiles(found)
        return
    every = load(o.dir)
    runs = [r for r in every if not r.get("blood.memprofile")]  # profiled runs are slower and cold
    if o.compare:
        sides = []
        for r in o.compare:
            if ".." not in r:
                p.error("a range is FROM..TO")
            sides.append(between(runs, *r.split("..", 1)))
        compare(*sides)
    else:
        runs = between(runs, o.since, o.until)
        if not runs:
            sys.exit("no runs in " + o.dir)
        report(runs, o.top)


if __name__ == "__main__":
    main()
