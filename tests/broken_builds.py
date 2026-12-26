#!/usr/bin/env python3
"""A build tool that fails must take nothing away: `broken_builds.py BINARY [SYSTEM...]`.

For each build system a small project with a few mistakes, and tools that are missing, print rubbish,
stop half way, fail or hang, or build files that the real tool rejects. What langserve finds in the
sources has to be the same as without a build, `status` has to say what was not to be had, and no run
may take longer than the time a tool is given. Real tools are used where they are installed."""
import os, re, shutil, stat, subprocess, sys, tempfile, time

exe, only = os.path.abspath(sys.argv[1]), sys.argv[2:]
work = os.path.realpath(tempfile.mkdtemp(prefix="langserve-builds-"))
LIMIT = 3

PROJECTS = {
    "bazel": ({
        "MODULE.bazel": 'module(name = "m")\n',
        "r.bzl": 'def f(name):\n    native.filegroup(name = name)\n\nX = len(1, 2)\n',
        "a/BUILD": 'load("//:r.bzl", "f")\n\nf(name = "a")\n\nfilegroup(name = "b", srcs = [":gone"])\n',
        "BUILD": "",
    }, ["bazel", "bazelisk"], ("r.bzl", 1, 5), {"MODULE.bazel": 'module(name = "m")\nbazel_dep(name = "no_such_module", version = "1.0")\n', "BUILD": "filegroup(name = \n"}),
    "cargo": ({
        "Cargo.toml": '[workspace]\nmembers = ["a", "b"]\nresolver = "2"\n',
        "a/Cargo.toml": '[package]\nname = "a"\nversion = "0.1.0"\nedition = "2021"\n[dependencies]\nb = { path = "../b" }\n',
        "a/src/lib.rs": "pub fn a() -> i32 { b::nope(); b::two() }\n",
        "b/Cargo.toml": '[package]\nname = "b"\nversion = "0.1.0"\nedition = "2021"\n',
        "b/src/lib.rs": "pub fn two() -> i32 { 2 }\n",
    }, ["cargo", "rustc", "rustup"], ("b/src/lib.rs", 1, 8), {"b/Cargo.toml": '[package]\nname = "b"\nversion = "0.1.0"\nedition = 2021\n[dependencies\n'}),
    "go": ({
        "go.mod": "module ex.com/m\n\ngo 1.21\n",
        "a/a.go": 'package a\n\nimport "ex.com/m/b"\n\nfunc A() int { return b.B() + b.None() }\n',
        "b/b.go": "package b\n\nfunc B() int { return 1 }\n",
    }, ["go"], ("b/b.go", 3, 6), {"go.mod": "module ex.com/m\n\ngo 1.21\n\nrequire (\n"}),
    "python": ({
        "pyproject.toml": '[project]\nname = "app"\nversion = "1"\ndependencies = ["six"]\n',
        "src/app/__init__.py": "def one() -> int:\n    return 1\n",
        "src/app/use.py": "import os\nfrom app import one, two\n\none().nope\nos.nothing\n",
    }, ["python3", "python", "uv", "poetry", "pdm", "hatch", "conda"], ("src/app/__init__.py", 1, 5), {"pyproject.toml": '[project\nname = "app"\ndependencies = ["six"\n'}),
}

# What `$here` is the directory of the tool.
TOOLS = {
    "rubbish": "#!/bin/sh\nprintf '\\377\\376{\"Path\": [[[ \\033[31m not json\\n\\0 }}\\n'\nexit 0\n",
    "cut off": "#!/bin/sh\nprintf '{\"reason\":\"compiler-message\",\"packages\":[{\"name\":\"a'\nprintf '{\"ImportPath\":\"ex.com/m/a\",\"Mod' \nkill -9 $$\n",
    "fails": "#!/bin/sh\necho 'panic: internal error' >&2\nexit 3\n",
    "silent": "#!/bin/sh\nexit 0\n",
    "hangs": "#!/bin/sh\nexec sleep 1000\n",
    # Says who it is, then nothing sensible: later steps have to cope as well.
    "half": "#!/bin/sh\ncase \"$*\" in\n--version) case $0 in *bazel*) echo 'bazel 8.4.2';; *) echo 'cargo 1.99.0 (x)';; esac;;\n'env GOFLAGS') echo;;\n*) echo '[]'; echo '{\"id\": 7}'; echo 'error: out of luck' >&2; exit 1;;\nesac\n",
}
BASIC = ["sh", "sleep", "kill", "cat", "env", "dirname", "sed"]


def write(root, files):
    for name, text in files.items():
        path = os.path.join(root, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").write(text)


def tools_dir(name, tools, script):
    d = os.path.join(work, "bin-" + re.sub(r"\W", "-", name))
    if not os.path.isdir(d):
        os.makedirs(d)
        for b in BASIC:
            if shutil.which(b):
                os.symlink(shutil.which(b), os.path.join(d, b))
        for t in tools if script else []:
            path = os.path.join(d, t)
            open(path, "w").write(script)
            os.chmod(path, 0o755)
    return d


def run(root, path, cache, *args):
    env = {k: v for k, v in os.environ.items() if k not in ("LANGSERVE_BAZEL", "VIRTUAL_ENV", "CONDA_PREFIX")}
    env.update(PATH=path, LANGSERVE_NO_CACHE="1", LANGSERVE_CACHE=os.path.join(work, cache))
    r = subprocess.run([exe, *args, "--root", root], capture_output=True, text=True, errors="replace", env=env, timeout=600)
    if r.returncode not in (0, 1):
        return f"exit {r.returncode}: {r.stderr[-300:]}"
    return r.stdout


def answers(root, path, cache, at, mode):
    """What was found in the sources, and what the build added."""
    out = run(root, path, cache, "check", "--mode", mode)
    lines = [l for l in out.splitlines() if not re.match(r"\d+ problems|no problems", l)]
    say = run(root, path, cache, "ask", "describe", "file=" + at[0], f"line={at[1]}", f"column={at[2]}", "--mode", mode)
    return [l for l in lines if not l.endswith("[build]")] + [say], {l.split(": ")[0] for l in lines if l.endswith("[build]")}


bad = n = 0
for system, (files, tools, at, broken) in PROJECTS.items():
    if only and system not in only:
        continue
    root = os.path.join(work, system)
    write(root, {**files, "langserve.toml": f"timeout = {LIMIT}\n"})
    none = tools_dir(system + " none", tools, "")
    cases = [("missing", root, none)] + [(k, root, tools_dir(f"{system} {k}", tools, v)) for k, v in TOOLS.items()]
    if any(shutil.which(t) for t in tools):
        for name, text in broken.items():
            other = os.path.join(work, system + "-" + re.sub(r"\W", "-", name))
            write(other, {**files, name: text, "langserve.toml": "timeout = 60\n"})
            cases.append((f"broken {name}, real tool", other, os.environ["PATH"]))
    for name, text in broken.items():
        other = os.path.join(work, system + "-none-" + re.sub(r"\W", "-", name))
        write(other, {**files, name: text, "langserve.toml": f"timeout = {LIMIT}\n"})
        cases.append((f"broken {name}, no tool", other, none))
    for name, where, path in cases:
        n += 1
        cache = f"cache-{n}"
        want, _ = answers(where, path, cache, at, "source")
        start = time.time()
        got, built = answers(where, path, cache, at, "build")
        # A mistake that the compiler reports at the same place is shown once, in its words.
        want = [l for l in want if l.split(": ")[0] not in built]
        took = (time.time() - start) / 2
        said = [l for l in run(where, path, cache, "status", "--mode", "build").splitlines() if l.startswith(system + ": partial")]
        wrong = []
        if len(want) + len(built) < 2 and "broken" not in name:
            wrong.append("the source check itself found nothing")
        if got != want:
            wrong += ["lost: " + l for l in want if l not in got] + ["came: " + l for l in got if l not in want]
        # What tools print for people is no reason; there has to be one, on one line.
        if "real" not in name and not said:
            wrong.append("status does not say that something was missing")
        if "real" not in name and took > LIMIT * 4 + 4:
            wrong.append(f"took {took:.1f} s with a limit of {LIMIT}")
        bad += bool(wrong)
        print(f"{'FAILED' if wrong else 'ok':6} {system}: {name} ({took:.1f} s) {re.sub(r'^.*?, .*?: ', '', said[-1])[:170] if said else ''}")
        for w in wrong:
            print("       " + w[:400])
shutil.rmtree(work, ignore_errors=True)
print(f"{n} broken builds, {bad} that changed an answer or kept silent")
sys.exit(1 if bad else 0)
