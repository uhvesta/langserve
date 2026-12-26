"""How many errors langserve reports where the compiler would, and how many it makes up.

    python3 tests/errors/score.py build/langserve [DIR...]

Lines with an `ERROR` comment must be reported and no others. Each directory is a project."""
import os, re, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
tool = os.path.abspath(sys.argv[1])
dirs = sys.argv[2:] or sorted(os.path.join(here, d) for d in os.listdir(here) if os.path.isdir(os.path.join(here, d)))
all_hit = all_want = all_false = 0
for d in dirs:
    want = set()
    for base, _, files in os.walk(d):
        for f in files:
            if f.endswith((".go", ".py", ".rs", ".java", ".bzl", ".bazel")) or f == "BUILD":
                p = os.path.join(base, f)
                for i, l in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
                    if re.search(r"(//|#) ERROR\b", l): want.add((os.path.relpath(p, d), i))
    out = subprocess.run([tool, "check", "--root", d], capture_output=True, text=True, env={**os.environ, "LANGSERVE_NO_CACHE": "1"}).stdout
    got = {(m[1], int(m[2])) for m in re.finditer(r"^(\S+?):(\d+):\d+: (?:error|warning)", out, re.M)}
    hit, extra = want & got, got - want
    all_hit += len(hit); all_want += len(want); all_false += len(extra)
    print(f"{os.path.basename(d):10} {len(hit):4} of {len(want):4} caught, {len(extra)} false")
    for p, i in sorted(extra): print(f"    false: {p}:{i}")
    if "-v" in os.environ.get("SCORE", ""):
        for p, i in sorted(want - got): print(f"    missed: {p}:{i}")
print(f"{'all':10} {all_hit:4} of {all_want:4} caught, {all_false} false")
sys.exit(all_false > 0)
