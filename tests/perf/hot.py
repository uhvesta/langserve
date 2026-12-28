#!/usr/bin/env python3
"""The speed loop: how far a first check is from just parsing, where the time goes, and whether answers are still the same.

    hot.py BIN [--base OLD] [--lang L,L] [--repo NAME,NAME] [--sample] [--edit] [--note TEXT]

For each repository, nothing cached: PARSE = `status` (read, lex, parse, index), CHECK = `check`, in cycles and instructions of the
whole process, which other programs disturb little. Target: CHECK <= 2.5 x PARSE, with PARSE itself falling towards READ (reading
the files, `cat`). --base compares cycles and the sorted output; exit 1 when an answer changed. --sample (a build with --symbols)
prints the functions with most samples: on top of the stack, and anywhere on it. Each run is a line of $LS_HOT_LOG, default build/hot.tsv."""
import argparse, collections, hashlib, os, re, shutil, subprocess, sys, tempfile, time
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("bin"); ap.add_argument("--base"); ap.add_argument("--lang", default="rust,java,go,python"); ap.add_argument("--repo", default="")
ap.add_argument("--sample", action="store_true"); ap.add_argument("--edit", action="store_true", help="also check again after an edit to one file"); ap.add_argument("--note", default=""); ap.add_argument("--top", type=int, default=22)
a = ap.parse_args()
OSS = os.environ.get("LANGSERVE_OSS") or os.path.expanduser("~/oss-parity"); MEGA = os.environ.get("LANGSERVE_MEGA", "")
SET = {"rust": ["tokio", "diesel", "ruff"], "java": ["guava", "junit-framework"], "go": ["hugo", "kubernetes"], "python": ["django", "cpython"]}
env = {**os.environ, "LANGSERVE_NO_CACHE": "1"}

def run(b, verb, root, keep=False):
    out = tempfile.TemporaryFile()
    p = subprocess.run(["/usr/bin/time", "-l", b, verb, "--root", root], stdout=out, stderr=subprocess.PIPE, text=True, env=env)
    g = lambda k: int((re.search(r"(\d+)\s+" + k, p.stderr) or [0, 0])[1])
    out.seek(0); h = hashlib.md5(b"".join(sorted(out))).hexdigest()[:10] if keep else ""
    return dict(cyc=g("cycles elapsed") / 1e9, ins=g("instructions retired") / 1e9, rss=g("maximum resident") / 2**20, wall=float((re.search(r"([\d.]+) real", p.stderr) or [0, 0])[1]), out=h, code=p.returncode)

def short(n): return re.sub(r"[$_][0-9a-f]{20,}.*$", "", re.sub(r"^(blood\$)?(langserve_)?(langserve\.)?", "", n))

def edited(b, root, lang):
    """Cycles of a check after a comment was added to one file, everything else kept; and whether it equals a new start."""
    t = tempfile.mkdtemp(prefix="hot-"); top = os.path.join(t, os.path.basename(root)); e = {**env, "LANGSERVE_CACHE": t + "/cache"}; e.pop("LANGSERVE_NO_CACHE")
    subprocess.run(["cp", "-Rc", root, top], check=True); global_env = dict(env)
    try:
        ext = {"rust": ".rs", "java": ".java", "go": ".go", "python": ".py"}[lang]
        fs = sorted((os.path.getsize(os.path.join(d, f)), os.path.join(d, f)) for d, ds, x in os.walk(top) if ".git" not in d for f in x if f.endswith(ext) and "test" not in d)
        f = fs[len(fs) * 9 // 10][1]; env.clear(); env.update(e); run(b, "check", top)
        open(f, "a").write("\n%s edited\n" % ("#" if lang == "python" else "//")); c = run(b, "check", top, True)
        env.clear(); env.update(global_env); return c["cyc"], c["out"] == run(b, "check", top, True)["out"]
    finally: env.clear(); env.update(global_env); shutil.rmtree(t, ignore_errors=True)

def hot(b, root):
    p = subprocess.Popen([b, "check", "--root", root], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    f = tempfile.mktemp(); subprocess.run(["sample", str(p.pid), "20", "1", "-mayDie", "-file", f], capture_output=True); p.kill(); p.wait()
    t = open(f, errors="replace").read(); os.unlink(f)
    self_, incl, stack, total = collections.Counter(), collections.Counter(), [], 0
    rows = [(len(m[1]), int(m[2]), short(m[3])) for m in re.finditer(r"^([ +!:|]*)(\d+) (\S+)", t.split("Total number in stack")[0], re.M)]
    for i, (d, n, name) in enumerate(rows):
        while stack and stack[-1][0] >= d: stack.pop()
        kids = 0
        for e, m, _ in rows[i + 1:]:
            if e <= d: break
            if e == rows[i + 1][0]: kids += m
        if not re.search(r"wait|psynch|kevent|semaphore|ulock|Thread_|pool_park", name): self_[name] += max(0, n - kids); total += max(0, n - kids)
        if name not in [s[1] for s in stack]: incl[name] += n
        stack.append((d, name))
    return self_, incl, max(total, 1)

log = os.environ.get("LS_HOT_LOG", "build/hot.tsv"); os.makedirs(os.path.dirname(log) or ".", exist_ok=True)
bad = 0; S, I, T = collections.Counter(), collections.Counter(), 0
print("%-18s %9s %9s %7s %8s %6s  %s" % ("in Gcycles", "parse", "check", "x parse", "Ginstr", "MiB", "against base"))
for l in a.lang.split(","):
    for r in ([x for x in a.repo.split(",")] if a.repo else SET[l]):
        root = next((os.path.join(d, r) for d in (OSS, MEGA) if d and os.path.isdir(os.path.join(d, r))), None)
        if not root: print("%-18s not there" % r); continue
        p, c = run(a.bin, "status", root), run(a.bin, "check", root, True); x = ""
        if c["code"] not in (0, 1) or p["code"]: x = "CRASH exit %d" % c["code"]; bad = 1
        if a.base:
            o = run(a.base, "check", root, True); same = o["out"] == c["out"]; bad |= not same
            x += "%.2fx as fast (%.1f), output %s" % (o["cyc"] / max(c["cyc"], .001), o["cyc"], "same" if same else "CHANGED")
        if a.edit: ec, ok = edited(a.bin, root, l); x += "  edit %.2f (%s)" % (ec, "same as new" if ok else "DIFFERS from a new start"); bad |= not ok
        print("%-18s %9.1f %9.1f %7.1f %8.1f %6.0f  %s" % (r, p["cyc"], c["cyc"], c["cyc"] / max(p["cyc"], .001), c["ins"], c["rss"], x), flush=True)
        open(log, "a").write("\t".join(map(str, (time.strftime("%F %T"), a.note, l, r, "%.2f" % p["cyc"], "%.2f" % c["cyc"], "%.2f" % c["ins"], "%.0f" % c["rss"], c["out"], x))) + "\n")
        if a.sample:
            s, i, t = hot(a.bin, root); T += 1
            for k, v in s.items(): S[k] += v / t
            for k, v in i.items(): I[k] += v / t
    if a.repo: break
if a.sample and T:
    print("\n%-64s | %s" % ("on top of the stack", "anywhere on it"))
    for (k, v), (m, w) in zip(S.most_common(a.top), [z for z in I.most_common(a.top + 80) if not re.search(r"[Tt]hread|start|main|blood_rt|std\.rt|wait|qfnthunk|par_tiles", z[0])][:a.top] + [("", 0)] * a.top): print("%5.1f%% %-57s | %5.1f%% %s" % (100 * v / T, k[:57], 100 * w / T, m[:70]))
sys.exit(bad)
