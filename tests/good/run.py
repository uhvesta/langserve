#!/usr/bin/env python3
"""Good code that langserve once called broken: `run.py BINARY [LANG...]`.

Every directory LANG/NAME holds code its compiler accepts, reduced from a released project, so any
error in it is a false one. `known.txt` lists the cases not mended yet; one that is listed and clean
is told too, so that the list shrinks. Fails on an error in a case that is not listed."""
import os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
exe, langs = os.path.abspath(sys.argv[1]), sys.argv[2:]
known = {l.split()[0] for l in open(here + "/known.txt") if l.strip() and l[0] != "#"}
bad = left = mended = n = 0
for lang in sorted(os.listdir(here)):
    if not os.path.isdir(f"{here}/{lang}") or langs and lang not in langs:
        continue
    for name in sorted(os.listdir(f"{here}/{lang}")):
        case = f"{lang}/{name}"
        n += 1
        env = dict(os.environ, LANGSERVE_NO_CACHE="1")
        try:
            r = subprocess.run([exe, "check", "--root", f"{here}/{case}"], capture_output=True, text=True, env=env, timeout=120)
            errors = [l for l in r.stdout.splitlines() if ": error: " in l]
            if r.returncode not in (0, 1):
                errors.append(f"exit {r.returncode}: {r.stderr.strip()[-200:]}")
        except subprocess.TimeoutExpired:
            errors = ["no answer in 120 s"]
        if errors and case in known:
            left += 1
        elif errors:
            bad += 1
            print(f"FALSE {case}")
            print("".join(f"    {e}\n" for e in errors[:5]), end="")
        elif case in known:
            mended += 1
            print(f"mended, take it off known.txt: {case}")
print(f"{n} cases of good code: {n - bad - left} accepted, {left} known to be rejected, {bad} newly rejected, {mended} mended")
sys.exit(bad > 0)
