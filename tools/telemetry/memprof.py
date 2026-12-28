#!/usr/bin/env python3
"""Allocation profiles of Blood runs: where the live heap near the peak was allocated.

  memprof.py run [--at MB] [--cache DIR] [--force] [--keep-raw] -- BLOOD-ARGS...
  memprof.py build [--source DIR] [--queue CMD]     refresh the symbol build profiles run with
  memprof.py adopt BINARY STD-STORE                 use an existing symbol build and its std store
  memprof.py render MALLOC_HISTORY.txt OUT-DIR      graphs from a saved `malloc_history PID -allBySize`

`BLOOD_MEMPROFILE=1` on any run through blood_telemetry.py does what `run` does (BLOOD_MEMPROFILE_AT=MB,
BLOOD_MEMPROFILE_CACHE=DIR). macOS only. Everything stays in files under the telemetry directory.
"""
import argparse
import colorsys
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zlib

import blood_telemetry as bt

FIRST_MB, KEEP = 32, 20
CALLS = re.compile(r"(\d+) calls? for (\d+) bytes: (.*)")
RUNTIME = re.compile(r"(std\.|blood\$std|blood_rt|__blood|_{0,2}(malloc|calloc|realloc|posix_memalign|memalign)|_?xzm|"
                     r"blood_alloc|blood_realloc|blood_heap|thread_start|_pthread|mmap|mach_vm|vm_allocate|main$|start$)")


def home():
    return os.path.join(bt.directory(), "memprof")


def symbols():
    """(binary, std store) of the symbol build."""
    d = os.path.join(bt.directory(), "symbols")
    return (os.environ.get("BLOOD_MEMPROFILE_BIN") or os.path.join(d, "blood"),
            os.environ.get("BLOOD_MEMPROFILE_STD") or os.path.join(d, "std"))


def free_percent():
    import ctypes
    v, n = ctypes.c_int(100), ctypes.c_size_t(4)
    ctypes.CDLL(None).sysctlbyname(b"kern.memorystatus_level", ctypes.byref(v), ctypes.byref(n), None, 0)
    return v.value


# -- reading malloc_history and vmmap

def clean(frame):
    """A frame's function name without address, image, hashes and the compiler's own package prefix."""
    f = re.sub(r"^0x[0-9a-f]+ \([^)]*\) ", "", frame.strip())
    f = re.sub(r"(\s+\+ \d+)?(\s+\S+:\d+)?$", "", f)
    f = re.sub(r"\$[0-9a-f]{32}.*$", "", f)
    f = re.sub(r"_(?=[0-9a-f]*\d)[0-9a-f]{16,}", "", f)
    f = f.replace("blood$blood_blood.", "").replace("blood$std.", "std.")
    return f.replace(";", ":") or "?"


def fold(frames):
    """A stack with each recursion folded into its first entry: a function occurs once."""
    out, at = [], {}
    for f in frames:
        if f in at:
            del out[at[f] + 1:]
            at = {g: i for i, g in enumerate(out)}
        else:
            at[f] = len(out)
            out.append(f)
    return tuple(out)


def parse(lines):
    """{stack (root first): [bytes, allocations]} of `malloc_history -allBySize`, recursions folded."""
    stacks, names = {}, {}
    for line in lines:
        m = CALLS.match(line)
        if not m:
            continue
        frames = []
        for raw in m[3].split(" | "):
            name = names.get(raw)
            if name is None:
                name = names[raw] = clean(raw)
            frames.append(name)
        got = stacks.setdefault(fold(frames), [0, 0])
        got[0] += int(m[2])
        got[1] += int(m[1])
    return stacks


def size(text):
    m = re.match(r"([\d.]+)([KMG]?)", text)
    return int(float(m[1]) * {"": 1, "K": 1 << 10, "M": 1 << 20, "G": 1 << 30}[m[2]]) if m else 0


def parse_vmmap(text):
    """Footprint and the malloc zones' fragmentation from `vmmap -summary`."""
    out = {}
    m = re.search(r"^Physical footprint:\s+(\S+)", text, re.M)
    if m:
        out["footprint_bytes"] = size(m[1])
    at = text.find("MALLOC ZONE")
    if at < 0:
        return out
    zones = []
    for line in text[at:].splitlines():
        c = line.split()
        if len(c) >= 10 and c[-2].endswith("%"):
            z = {"zone": re.sub(r"_0x[0-9a-f]+$", "", " ".join(c[:-9])), "resident_bytes": size(c[-8]),
                 "dirty_bytes": size(c[-7]), "swapped_bytes": size(c[-6]), "allocations": int(size(c[-5])),
                 "allocated_bytes": size(c[-4]), "frag_bytes": size(c[-3]), "frag_percent": float(c[-2][:-1])}
            if z["zone"] == "TOTAL":
                out["malloc_total"] = z
            elif z["allocated_bytes"]:
                zones.append(z)
    out["malloc_zones"] = zones
    return out


def owner(stack):
    """The deepest frame that is not the runtime's or std's: who asked for the memory."""
    for f in reversed(stack):
        if not (RUNTIME.match(f) or "blood_rt" in f or "clone" in f.rsplit(".", 1)[-1]):
            return f
    return stack[-1]


def top_functions(stacks, n=40):
    own, total = {}, {}
    for stack, (b, c) in stacks.items():
        got = own.setdefault(owner(stack), [0, 0])
        got[0] += b
        got[1] += c
        for f in set(stack):
            total[f] = total.get(f, 0) + b
    return ([{"function": f, "bytes": b, "allocations": c} for f, (b, c) in
             sorted(own.items(), key=lambda p: -p[1][0])[:n]],
            [{"function": f, "bytes": b} for f, b in sorted(total.items(), key=lambda p: -p[1])[:n]])


# -- drawing

def tree(stacks, least=0.001):
    """[name, bytes, children] without the nodes under `least` of the whole."""
    root = ["all", 0, {}]
    for stack, (b, _) in stacks.items():
        node = root
        node[1] += b
        for f in stack:
            kid = node[2].get(f)
            if kid is None:
                kid = node[2][f] = [f, 0, {}]
            kid[1] += b
            node = kid
    floor = root[1] * least
    out = [root[0], root[1], []]
    todo = [(root, out)]  # no recursion: the compiler's stacks are deep
    while todo:
        src, dst = todo.pop()
        for name in sorted(src[2]):
            kid = src[2][name]
            if kid[1] >= floor:
                new = [name, kid[1], []]
                dst[2].append(new)
                todo.append((kid, new))
    return out


def human(b):
    for unit, n in (("GB", 1 << 30), ("MB", 1 << 20), ("KB", 1 << 10)):
        if b >= n:
            return "%.2f %s" % (b / n, unit) if unit == "GB" else "%.1f %s" % (b / n, unit)
    return "%d B" % b


def color(name):
    h = zlib.crc32(name.split(".")[0].encode())
    j = zlib.crc32(name.encode())
    r, g, b = colorsys.hls_to_rgb((h % 55 + (j % 9)) / 360, 0.55 + (j >> 8) % 15 / 100, 0.75)
    return "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))


def svg(root, title, icicle, width=1200, row=16):
    total = root[1] or 1
    boxes, todo, deepest = [], [(root, 0.0, 0)], 0
    while todo:
        node, x, depth = todo.pop()
        w = node[1] / total * width
        boxes.append((node[0], node[1], x, depth, w))
        deepest = max(deepest, depth)
        for kid in node[2]:
            todo.append((kid, x, depth + 1))
            x += kid[1] / total * width
    height = (deepest + 1) * row + 30
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="monospace" font-size="11">'
           % (width, height), '<rect width="100%" height="100%" fill="#fff"/>',
           '<text x="4" y="18" font-size="13">%s</text>' % html.escape(title)]
    for name, b, x, depth, w in boxes:
        y = 30 + (depth if icicle else deepest - depth) * row
        label = html.escape(name)
        out.append('<g><title>%s: %s (%.1f%%)</title><rect x="%.2f" y="%d" width="%.2f" height="%d" fill="%s"/>'
                   % (label, human(b), 100 * b / total, x, y, max(0.3, w - 0.5), row - 1, color(name)))
        chars = int((w - 6) / 6.7)
        if chars >= 3:
            short = name if len(name) <= chars else name[: chars - 2] + ".."
            out.append('<text x="%.2f" y="%d">%s</text>' % (x + 3, y + 11, html.escape(short)))
        out.append("</g>")
    out.append("</svg>")
    return "\n".join(out)


PAGE = """<!doctype html>
<meta charset="utf-8"><title>__TITLE__</title>
<style>
body{font:12px monospace;margin:8px}
#graph{position:relative}
#graph div{position:absolute;height:15px;overflow:hidden;white-space:nowrap;cursor:pointer;line-height:15px;text-indent:3px}
#graph div.dim{opacity:.25}
input,button{font:inherit}
</style>
<h3>__TITLE__</h3>
<p><button id="flip">flame / icicle</button> <button id="reset">reset zoom</button>
<input id="find" placeholder="search (regex)"> <span id="found"></span></p>
<p id="info">click a box to zoom</p>
<div id="graph"></div>
<script>
const root = __TREE__;
let zoom = [root], icicle = true;
const graph = document.getElementById("graph"), info = document.getElementById("info");
const size = b => b >= 1<<30 ? (b/(1<<30)).toFixed(2)+" GB" : b >= 1<<20 ? (b/(1<<20)).toFixed(1)+" MB" : (b/1024).toFixed(1)+" KB";
function hue(s){let h=0;for(const c of s.split(".")[0])h=(h*31+c.charCodeAt(0))>>>0;return `hsl(${h%60},75%,${58+s.length%14}%)`}
function draw(){
  const top = zoom[zoom.length-1], width = graph.clientWidth, boxes = [];
  let deepest = 0;
  zoom.slice(0,-1).forEach((n,d) => boxes.push([n, 0, d, width]));
  const todo = [[top, 0, zoom.length-1, width]];
  while (todo.length){
    const [n,x,d,w] = todo.pop();
    boxes.push([n,x,d,w]);
    let at = x;
    for (const k of n[2]){ const kw = w*k[1]/n[1]; if (kw >= .5) todo.push([k,at,d+1,kw]); at += kw; }
  }
  for (const b of boxes) deepest = Math.max(deepest, b[2]);
  let re = null;
  try { const q = document.getElementById("find").value; re = q ? new RegExp(q) : null; } catch (e) {}
  graph.textContent = "";
  graph.style.height = (deepest+1)*16 + "px";
  for (const [n,x,d,w] of boxes){
    const e = document.createElement("div");
    Object.assign(e.style, {left:x+"px", width:Math.max(.5,w-.5)+"px", top:(icicle?d:deepest-d)*16+"px", background:hue(n[0])});
    if (w > 25) e.textContent = n[0];
    e.title = `${n[0]}: ${size(n[1])} (${(100*n[1]/root[1]).toFixed(1)}%)`;
    if (re && !re.test(n[0])) e.className = "dim";
    e.onmouseover = () => info.textContent = e.title;
    e.onclick = () => { const i = zoom.indexOf(n); zoom = i >= 0 ? zoom.slice(0,i+1) : path(n); draw(); };
    graph.appendChild(e);
  }
}
function path(target){
  const todo = [[root,[root]]];
  while (todo.length){ const [n,p] = todo.pop(); if (n === target) return p; for (const k of n[2]) todo.push([k,p.concat([k])]); }
  return [root];
}
document.getElementById("flip").onclick = () => { icicle = !icicle; draw(); };
document.getElementById("reset").onclick = () => { zoom = [root]; draw(); };
document.getElementById("find").oninput = draw;
window.onresize = draw;
draw();
</script>
"""


def write(path, text):
    with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
        f.write(text)


def render(alloc_path, out, title="live heap"):
    """stacks.folded, flamegraph.svg, icicle.svg and profile.html from a malloc_history file. Returns the summary part."""
    with open(alloc_path, errors="replace") as f:
        stacks = parse(f)
    if not stacks:
        raise ValueError("no allocation stacks in " + alloc_path)
    stacks = {tuple(bt.redact(f) for f in s): v for s, v in stacks.items()}
    os.makedirs(out, mode=0o700, exist_ok=True)
    live = sum(v[0] for v in stacks.values())
    title = "%s: %s live in %d allocations" % (title, human(live), sum(v[1] for v in stacks.values()))
    write(os.path.join(out, "stacks.folded"),
          "".join("%s %d\n" % (";".join(s), v[0]) for s, v in sorted(stacks.items(), key=lambda p: -p[1][0])))
    root = tree(stacks)
    write(os.path.join(out, "flamegraph.svg"), svg(root, title, False))
    write(os.path.join(out, "icicle.svg"), svg(root, title, True))
    write(os.path.join(out, "profile.html"), PAGE.replace("__TITLE__", html.escape(title)).replace(
        "__TREE__", json.dumps(tree(stacks, 0.0005), separators=(",", ":")).replace("</", "<\\/")))
    own, total = top_functions(stacks)
    return {"live_bytes": live, "allocations": sum(v[1] for v in stacks.values()), "top_self": own, "top_total": total}


# -- profiling a run

def profiles():
    """The summaries of the profiles kept, oldest first."""
    out = []
    root = os.path.join(home(), "runs")
    for name in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        try:
            with open(os.path.join(root, name, "summary.json")) as f:
                out.append(dict(json.load(f), id=name, dir=os.path.join(root, name)))
        except (OSError, ValueError):
            continue
    return out


def share(source, target):
    """Adds the files of directory `source` to directory `target`."""
    try:
        os.makedirs(target, mode=0o700, exist_ok=True)
        for name in os.listdir(source):
            if not os.path.exists(os.path.join(target, name)):
                shutil.copy2(os.path.join(source, name), os.path.join(target, name))
    except OSError:
        pass


class Session:
    """One profiled run: what to start, a look at each memory sample, and the files at the end."""

    def __init__(self, trace, args, worktree):
        self.exe, std = symbols()
        if not (os.access(self.exe, os.X_OK) and os.path.isdir(std)):
            raise RuntimeError("no symbol build at %s: memprof.py build (or adopt)" % self.exe)
        self.trace, self.args, self.worktree = trace, bt.safe_args(args), worktree
        self.out = os.path.join(home(), "runs", "%s-%s" % (time.strftime("%Y%m%d-%H%M%S"), trace[:8]))
        os.makedirs(self.out, mode=0o700)
        # A cache of its own: the symbol build must not reset the stores of the everyday compiler.
        given = os.environ.get("BLOOD_MEMPROFILE_CACHE")
        self.cache = given or os.path.join(home(), "cache", trace[:8])
        self.scratch = None if given else self.cache
        os.makedirs(os.path.join(self.cache, "v1"), mode=0o700, exist_ok=True)
        pkgs = os.path.expanduser("~/.cache/blood/v1/pkgs")
        if os.path.isdir(pkgs) and not os.path.exists(os.path.join(self.cache, "v1", "pkgs")):
            subprocess.run(["cp", "-cR", pkgs, os.path.join(self.cache, "v1", "pkgs")], check=False)
        # What Blood keeps about its own binary: without it the first run reads the whole binary into its heap.
        share(os.path.join(home(), "bin-id"), os.path.join(self.cache, "v1", "bin-id"))
        self.env = dict(os.environ, MallocStackLogging="lite", BLOOD_RT_NOCACHE="1", BLOOD_DAEMON="0",
                        BLOOD_CACHE_DIR=self.cache, BLOOD_STD_STORE=std, BLOOD_MEMPROFILE="0")
        self.env.setdefault("MallocLargeCache", "0")
        self.snapping, self.snapped, self.taken, self.skipped, self.seen = None, None, 0, False, 0
        at = os.environ.get("BLOOD_MEMPROFILE_AT")
        before = [p for p in profiles() if p.get("args") == self.args and p.get("worktree") == worktree]
        if at:
            self.next, self.ratio = float(at) * (1 << 20), None
        elif before and before[-1].get("sampled_peak_bytes"):
            # Well below the last peak first, so that a run that now needs less still leaves a snapshot.
            self.next, self.ratio = 0.6 * before[-1]["sampled_peak_bytes"], 1.4
        else:
            self.next, self.ratio = FIRST_MB << 20, 1.2
        sys.stderr.write("(memory profile: %s)\n" % self.out)

    def sample(self, pid, footprint):
        self.seen = max(self.seen, footprint)
        if self.snapping:
            if self.snapping[0].poll() is None:
                return
            self.collect()
        if self.next is None or footprint < self.next:
            return
        if free_percent() < 10:
            self.skipped = True
            return
        cmd = 'vmmap -summary "$1" > "$2/vmmap.new" 2>/dev/null; exec malloc_history "$1" -allBySize > "$2/alloc.new" 2>/dev/null'
        self.snapping = (subprocess.Popen(["/bin/sh", "-c", cmd, "sh", str(pid), self.out]), footprint)
        # Small heaps are cheap to read, so they are read again soon and the last snapshot is near the peak.
        step = max(self.ratio or 1, 1.2 if footprint < 1 << 30 else 1.4) if self.ratio else None
        self.next = footprint * step if step else None

    def collect(self):
        """Keeps the snapshot just taken if it is whole; else the one before stays."""
        proc, footprint = self.snapping
        proc.wait()
        self.snapping = None
        new = os.path.join(self.out, "alloc.new")
        with open(new, "rb") as f:
            whole = any(CALLS.match(line.decode(errors="replace")) for line in f)
        if whole:
            for n in ("alloc", "vmmap"):
                os.replace(os.path.join(self.out, n + ".new"), os.path.join(self.out, n + ".txt"))
            self.snapped, self.taken = footprint, self.taken + 1

    def finish(self, code, peak, wall):
        try:
            if self.snapping:
                self.collect()
            summary = {"trace_id": self.trace, "args": self.args, "worktree": self.worktree, "exit": code,
                       "wall_s": round(wall, 2), "peak_footprint_bytes": peak, "sampled_peak_bytes": self.seen,
                       "snapshots": self.taken,
                       "snapshot_footprint_bytes": self.snapped, "skipped_for_low_memory": self.skipped,
                       "compiler_sha256_16": bt.compiler_hash(self.exe, bt.directory())}
            alloc, vm = os.path.join(self.out, "alloc.txt"), os.path.join(self.out, "vmmap.txt")
            if self.taken:
                with open(vm, errors="replace") as f:
                    summary["vmmap"] = parse_vmmap(f.read())
                summary.update(render(alloc, self.out, "blood " + " ".join(self.args)))
            write(os.path.join(self.out, "summary.json"), json.dumps(summary, indent=1))
            sys.stderr.write("(memory profile: peak %s, %s; %s)\n" % (
                human(peak), "snapshot at " + human(self.snapped) if self.taken else "no snapshot was taken", self.out))
        finally:
            for n in ("alloc.new", "vmmap.new") + (() if os.environ.get("BLOOD_MEMPROFILE_KEEP_RAW") else ("alloc.txt", "vmmap.txt")):
                try:
                    os.unlink(os.path.join(self.out, n))
                except OSError:
                    pass
            share(os.path.join(self.cache, "v1", "bin-id"), os.path.join(home(), "bin-id"))
            if self.scratch:
                shutil.rmtree(self.scratch, ignore_errors=True)
            runs = os.path.join(home(), "runs")
            for old in sorted(os.listdir(runs))[:-KEEP]:
                shutil.rmtree(os.path.join(runs, old), ignore_errors=True)


# -- command line

def busy_machine():
    """Why a profile should not start now, or None."""
    if free_percent() < 35:
        return "only %d%% of memory is free" % free_percent()
    for line in subprocess.run(["ps", "-axo", "pid=,rss=,comm="], capture_output=True, text=True).stdout.splitlines():
        c = line.split(None, 2)
        if len(c) == 3 and "blood" in os.path.basename(c[2]) and int(c[1]) > 1500000:
            return "process %s (%s) uses %s" % (c[0], os.path.basename(c[2]), human(int(c[1]) * 1024))
    return None


def build(source, queue):
    binary, std = symbols()
    os.makedirs(os.path.dirname(binary), mode=0o700, exist_ok=True)
    new = binary + ".new"
    command = [queue] if queue else [bt.find_blood()]
    subprocess.run(command + ["build", "blood.drive.main", "--symbols", "-o", new], cwd=source, check=True)
    shutil.rmtree(std + ".new", ignore_errors=True)
    second = [queue] if queue else [new]
    subprocess.run(second + ["build", "--std-store", std + ".new"], cwd=source, check=True, env=dict(os.environ, B_EXE=new))
    shutil.rmtree(std, ignore_errors=True)
    os.rename(std + ".new", std)
    os.replace(new, binary)
    print("symbol build: %s\nstd store:    %s" % (binary, std))


def adopt(source, source_std):
    binary, std = symbols()
    os.makedirs(os.path.dirname(binary), mode=0o700, exist_ok=True)
    subprocess.run(["cp", "-c", source, binary], check=True)
    shutil.rmtree(std, ignore_errors=True)
    subprocess.run(["cp", "-cR", source_std, std], check=True)
    print("symbol build: %s\nstd store:    %s" % (binary, std))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="what", required=True)
    r = sub.add_parser("run")
    r.add_argument("--at", type=float, metavar="MB", help="one snapshot, when the footprint reaches this")
    r.add_argument("--cache", help="keep the profile's Blood cache here (default: a fresh one, removed after)")
    r.add_argument("--force", action="store_true", help="even if memory is short or a large blood process runs")
    r.add_argument("--keep-raw", action="store_true", help="keep alloc.txt (hundreds of MB) and vmmap.txt")
    r.add_argument("args", nargs=argparse.REMAINDER)
    b = sub.add_parser("build")
    b.add_argument("--source", default=".")
    b.add_argument("--queue", help="a `blood` stand-in that queues, such as the b wrapper")
    a = sub.add_parser("adopt")
    a.add_argument("binary")
    a.add_argument("std")
    d = sub.add_parser("render")
    d.add_argument("alloc")
    d.add_argument("out")
    o = p.parse_args()
    if o.what == "build":
        build(o.source, o.queue and os.path.abspath(o.queue))
    elif o.what == "adopt":
        adopt(o.binary, o.std)
    elif o.what == "render":
        got = render(o.alloc, o.out)
        write(os.path.join(o.out, "summary.json"), json.dumps(got, indent=1))
        print("%s live; %s" % (human(got["live_bytes"]), o.out))
    else:
        args = o.args[1:] if o.args[:1] == ["--"] else o.args
        if not args:
            p.error("run -- BLOOD-ARGS")
        why = None if o.force else busy_machine()
        if why:
            sys.exit("memprof: not now, %s (--force to do it all the same)" % why)
        os.environ.update(BLOOD_MEMPROFILE="1", BLOOD_TELEMETRY="1")
        for name, v in (("AT", o.at), ("CACHE", o.cache), ("KEEP_RAW", "1" if o.keep_raw else None)):
            if v:
                os.environ["BLOOD_MEMPROFILE_" + name] = str(v)
        sys.exit(bt.run(bt.find_blood() if "BLOOD_BIN" in os.environ else symbols()[0], args))


if __name__ == "__main__":
    main()
