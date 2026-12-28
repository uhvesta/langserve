#!/usr/bin/env python3
"""Every check that a change has to pass, by one command.

    validate.py BINARY [--against OLD] [--quick] [--oss DIR] [--lang LANG]

  good      code that compilers accept: no error may be reported (tests/good)
  score     small cases with their answers: nothing false (tests/errors/score.py)
  sweep     real repositories that build: no new report (tests/oss; fetched into DIR when missing)
  builds    build tools that fail take nothing away (tests/broken_builds.py)
  edits     answers after edits are those of a new start (tests/same_after_edits.py)
  names     definitions and types against saved answers of the compilers (tests/parity)
  cost      CPU seconds and memory of a check of each repository, nothing cached

--against OLD, a build of origin/main, also fails when names, types or small cases got worse, and when
CPU or memory of a repository rose by more than a tenth; it prints both. --quick: good and score, for after every edit. Without
OLD the last two are only printed. Does not run `blood check` and `blood test`: do so first."""
import argparse, json, os, re, resource, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
SMALL = {"go": "hugo", "java": "junit5", "python": "requests", "rust": "ripgrep", "starlark": "skylib"}
OF = {"go": ["hugo"], "java": ["junit5", "guava"], "python": ["requests"], "rust": ["ripgrep", "serde", "clap", "tokio"], "starlark": ["skylib", "rules_go"]}
GOOD = {"starlark": ["bazel", "starlark"]}
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("binary"); ap.add_argument("--against"); ap.add_argument("--quick", action="store_true")
ap.add_argument("--oss", default=os.path.expanduser("~/oss")); ap.add_argument("--lang", choices=sorted(OF))
a = ap.parse_args()
new, old = os.path.abspath(a.binary), a.against and os.path.abspath(a.against)
bad = []


def py(*c, **k): return subprocess.run([sys.executable, *c], capture_output=True, text=True, **k)


def step(name, ok, text):
    print("%-7s %s" % (name, "ok" if ok else "FAILED"), flush=True)
    if text.strip(): print("    " + "\n    ".join(text.strip().split("\n")[-(12 if ok else 60):]), flush=True)
    if not ok: bad.append(name)


def shares(text):
    """(same, different) of definitions and of types."""
    return [(float(m[1]), float(m[2])) for m in re.finditer(r"same\s+([\d.]+)%.*?different\s+([\d.]+)%", text)]


def score(b):
    dirs = [os.path.join(HERE, "spec", a.lang), os.path.join(HERE, "errors", a.lang)] if a.lang else []
    r = py(os.path.join(HERE, "errors", "score.py"), b, *[d for d in dirs if os.path.isdir(d)])
    rows = {}
    for l in r.stdout.split("\n"):
        m = re.match(r"(\S+)\s+\d+\s+(\d+) of\s+\d+\s+(\d+)\s+(\d+) of\s+\d+\s+(\d+) of\s+\d+\s+(\d+)", l)
        if m: rows[m[1]] = [int(x) for x in m.groups()[1:]]
    return rows, r.stdout


r = py(os.path.join(HERE, "good", "run.py"), new, *(GOOD.get(a.lang, [a.lang]) if a.lang else []))
step("good", r.returncode == 0, r.stdout + r.stderr[-500:])
rows, text = score(new)
worse = ["%s: false or crashed" % k for k, v in rows.items() if v[1] or v[4]]
if old:
    for k, v in score(old)[0].items():
        w = rows.get(k)
        if w and (w[2] < v[2] or w[3] < v[3]): worse.append("%s: types %d -> %d, definitions %d -> %d" % (k, v[2], w[2], v[3], w[3]))
step("score", bool(rows) and not worse, text + "\n" + "\n".join(worse))

if not a.quick:
    repos = OF[a.lang] if a.lang else sum(OF.values(), [])
    r = py(os.path.join(HERE, "oss", "sweep.py"), new, a.oss, *repos, "--clone")
    step("sweep", r.returncode == 0, r.stdout + r.stderr[-500:])
    r = py(os.path.join(HERE, "broken_builds.py"), new)
    step("builds", r.returncode == 0, r.stdout[-3000:] + r.stderr[-500:])
    for l in [a.lang] if a.lang else sorted(SMALL):
        d = os.path.join(a.oss, SMALL[l])
        if not os.path.isdir(d): step("edits", False, "no %s: not run" % d); continue
        r = py(os.path.join(HERE, "same_after_edits.py"), new, d, "8")
        step("edits", r.returncode == 0, l + ": " + r.stdout.strip()[-300:] + r.stderr[-300:])

    snaps = sorted(f for f in os.listdir(os.path.join(HERE, "parity", "snapshots")) if f.startswith("names-" + (a.lang or "")))
    lost = []
    for f in snaps:
        def names(b): return py(os.path.join(HERE, "parity", "parity.py"), "compare", b, "--oss", a.oss, os.path.join(HERE, "parity", "snapshots", f)).stdout.strip()
        n = names(new); print("    " + (n[n.find("names-"):].replace("\n", "\n    ") if "names-" in n else f + ": NOT RUN"), flush=True)
        if "names-" not in n: lost.append(f + ": not run")
        elif old:
            o = names(old)
            if any(x[0] < y[0] or x[1] > y[1] for x, y in zip(shares(n), shares(o))): lost.append("got worse; it was\n" + o)
    step("names", not lost, "\n".join(lost))

    def cost(b, d):
        with tempfile.TemporaryFile("w+") as out:
            p = subprocess.Popen([b, "check", "--root", d], stdout=out, stderr=subprocess.DEVNULL, env=dict(os.environ, LANGSERVE_NO_CACHE="1"))
            _, _, u = os.wait4(p.pid, 0); out.seek(0)
            return u.ru_utime, u.ru_maxrss / (1024 * 1024 if sys.platform == "darwin" else 1024)  # macOS counts bytes, Linux KiB
    def costs(d):
        """Medians of five runs each, old and new by turns: one run's memory varies by a tenth."""
        got = [(cost(new, d), cost(old, d) if old else (0, 0)) for _ in range(5)]
        return [sorted(x[i][j] for x in got)[2] for i in (0, 1) for j in (0, 1)]
    heavy, lines = [], []
    for n in repos:
        d = os.path.join(a.oss, n)
        if not os.path.isdir(d): continue
        t, m, u, k = costs(d); l = "%-10s CPU %6.2f s  memory %5.0f MB" % (n, t, m)
        if old:
            l += "   was %6.2f s %5.0f MB" % (u, k)
            if t > u * 1.1 + 0.05 or m > k * 1.1 + 5: heavy.append(n)
        lines.append(l)
    step("cost", not heavy, "\n".join(lines) + ("\ndearer: " + " ".join(heavy) if heavy else ""))
print("\nALL GOOD" if not bad else "\nFAILED: " + " ".join(dict.fromkeys(bad)))
sys.exit(1 if bad else 0)
