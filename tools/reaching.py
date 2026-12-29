#!/usr/bin/env python3
"""reaching.py [BASE] [--dry-run] [-- blood test options]

Runs the tests that reach what changed since BASE (default: where the branch left work/landed, uncommitted and new files
included): `blood test <changed files> --all-reaching`. Falls back to every engine test when the change is one that a
selection by file cannot follow: a file removed or renamed, a manifest, or a file in the source folders that is not .blood.
It is for the loop between edits. Before handing in, run `blood test engine`: the gate does."""
import os, subprocess, sys

SOURCES = ("engine/", "cli/", "adapters/", "debug/")
MANIFESTS = ("workspace.blood", "package.blood", "package.lock")

def git(*a): return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout

def plan(base):
    """(files to select by, or None for every engine test, why)."""
    fields = git("diff", "--name-status", "--no-renames", "-z", base).split("\0")
    changed = [(fields[i], fields[i + 1]) for i in range(0, len(fields) - 1, 2)]
    changed += [("A", p) for p in git("ls-files", "-o", "--exclude-standard", "-z").split("\0") if p]
    files = []
    for how, p in changed:
        if os.path.basename(p) in MANIFESTS and not p.startswith("tests/"): return None, p + " changed"
        if not p.startswith(SOURCES) or p.endswith(".md"): continue
        if not p.endswith(".blood"): return None, p + " is not Blood source"
        if how.startswith("D"): return None, p + " is gone"
        files.append(p)
    return files, ""

def main(a):
    rest = []
    if "--" in a: rest, a = a[a.index("--") + 1:], a[:a.index("--")]
    dry = "--dry-run" in a; a = [x for x in a if x != "--dry-run"]
    if a and a[0].startswith("-"): sys.exit(__doc__)
    os.chdir(git("rev-parse", "--show-toplevel").strip())
    base = a[0] if a else git("merge-base", "HEAD", "work/landed").strip()
    files, why = plan(base)
    if files == []: print("no source changed since " + base[:8] + ": nothing to run"); return
    cmd = ["test", "engine", "--all-reaching"] if files is None else ["test", *files, "--all-reaching"]
    if "--timeout" not in rest: cmd += ["--timeout", "150"]
    here = os.path.dirname(os.path.realpath(__file__))
    b = os.environ.get("BLOOD") or (here + "/b" if os.path.exists(here + "/b") else here + "/b.py")
    print(("all engine tests (%s)" % why) if files is None else "tests reaching %d changed file(s)" % len(files), flush=True)
    print(" ".join([b, *cmd, *rest]), flush=True)
    if not dry: os.execv(b, [b, *cmd, *rest])

if __name__ == "__main__": main(sys.argv[1:])
