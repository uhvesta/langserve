#!/usr/bin/env python3
"""Checks real repositories, which build, so nearly every report on them is a mistake of ours.

    sweep.py BINARY DIR [REPO...]     compare with known.json; exits 1 when a new report appears
    sweep.py BINARY DIR --clone       fetch the repositories that DIR lacks, at the commits in known.json

known.json holds, by repository, the reports somebody has looked at and found to be true. Add one only
after checking it with the language's own compiler."""
import json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
KNOWN = json.load(open(os.path.join(HERE, "known.json")))


def clone(top):
    for name, r in KNOWN.items():
        d = os.path.join(top, name)
        if os.path.exists(d): continue
        os.makedirs(d)
        for c in (["init", "-q"], ["fetch", "-q", "--depth", "1", r["url"], r["commit"]], ["checkout", "-q", "FETCH_HEAD"]):
            subprocess.run(["git", "-C", d, *c], check=True)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) < 2: sys.exit(__doc__)
    binary, top, only = os.path.abspath(args[0]), args[1], args[2:]
    if "--clone" in sys.argv: clone(top)
    bad = 0
    for name, r in KNOWN.items():
        d = os.path.join(top, name)
        if only and name not in only: continue
        if not os.path.isdir(d): print("%-14s not there" % name); continue
        t = time.time()
        out = subprocess.run([binary, "check", "--root", d], capture_output=True, text=True, errors="replace", env={**os.environ, "LANGSERVE_NO_CACHE": "1"})
        # Lines without their column: a better place in the same line is not a new report.
        got = [re.sub(r"^(.*?:\d+):\d+: ", r"\1: ", l) for l in out.stdout.splitlines() if re.match(r".*?:\d+:\d+: (error|warning)", l)]
        new, gone = [l for l in got if l not in r["true"]], [l for l in r["true"] if l not in got]
        print("%-14s %5d reports, %d new, %d missing  %.1f s%s" % (name, len(got), len(new), len(gone), time.time() - t, "" if out.returncode in (0, 1) else "  exit %d" % out.returncode))
        for l in new[:20]: print("    new      " + l[:220])
        for l in gone[:20]: print("    missing  " + l[:220])
        bad += len(new) + (out.returncode not in (0, 1))
    sys.exit(1 if bad else 0)


main()
