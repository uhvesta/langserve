#!/usr/bin/env python3
"""Specs and parity, several at a time. Run from the root of a worktree. LS_JOBS: how many at once.

    measure.py specs BIN [LANG...]
    measure.py parity BIN TAG [PREFIX...]   PREFIX of a names- snapshot: rust, python-attrs, ...
Everything that differs goes to build/parity/TAG-<snapshot>.txt; a line each here: same/unknown/different."""
import concurrent.futures, glob, os, re, subprocess, sys
JOBS = int(os.environ.get("LS_JOBS") or max(2, (os.cpu_count() or 4) - 2))
OSS = os.environ.get("LANGSERVE_OSS") or os.path.expanduser("~/oss-parity")

def run(cmd, limit=590):
    try: r = subprocess.run(cmd, capture_output=True, text=True, timeout=limit); return r.stdout + r.stderr
    except subprocess.TimeoutExpired: return "TIMEOUT after %ds" % limit

def spec(b, l):
    if l == "good": return run([sys.executable, "tests/good/run.py", b]).strip().split("\n")[-1]
    out = run([sys.executable, "tests/errors/score.py", b, "tests/spec/" + l])
    return "\n".join(x for x in out.split("\n") if x.startswith("spec/")) or l + " " + out[-300:]

def parity(b, tag, p):
    n = os.path.basename(p)[:-8]
    t = run([sys.executable, "tests/parity/parity.py", "compare", b, "-m", "--oss", OSS, os.path.basename(p)])
    open("build/parity/%s-%s.txt" % (tag, n), "w").write(t)
    g, w = re.findall(r"same +([\d.]+)%  unknown +([\d.]+)%  different +([\d.]+)%", t), re.search(r"\(([\d.]+s, [\d.]+ MiB)", t)
    return "%-52s defs %s  types %s  %s" % (n[6:], "/".join(g[0]), "/".join(g[1]), w and w[1]) if len(g) > 1 else n + " " + t[-200:]

a = sys.argv[1:]
if len(a) < 2 or a[0] not in ("specs", "parity"): sys.exit(__doc__)
b = os.path.abspath(a[1])
if a[0] == "specs": work = [(spec, (b, l)) for l in a[2:] or ["good"] + "python rust java starlark go c cpp objc swift".split()]
else:
    os.makedirs("build/parity", exist_ok=True)
    work = [(parity, (b, a[2], p)) for pre in a[3:] or [""] for p in sorted(glob.glob("tests/parity/snapshots/names-%s*.json.gz" % pre), key=os.path.getsize, reverse=True)]
with concurrent.futures.ThreadPoolExecutor(JOBS) as ex:
    for r in ex.map(lambda w: w[0](*w[1]), work): print(r, flush=True)
