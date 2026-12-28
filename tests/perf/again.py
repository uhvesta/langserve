"""What checking again costs after a small edit, against a first check.

    python3 tests/perf/again.py build/langserve OSS-DIR [--runs N] [--only cpython,...] [--serve]

For each project one row per edit: nothing changed; a body changed in a file that many use (a function, and a method); a
signature changed there; a body changed in a file that nobody uses. Millions of cycles and seconds (medians), the share of a
first check, how many files were as before and how many were not. Works on a copy; every edit is taken back."""
import argparse, os, re, shutil, statistics, subprocess, sys, tempfile

PY, JV, GO, RS = "%s_zz = 1", "%sint zz = 1;", "%s_ = 1", "%slet _zz = 1;"
# project: the statement, then (file, the line with the declaration) for a function, a method, a leaf; and the changed signature.
CASES = {
    "cpython": (PY, ("Lib/posixpath.py", "def split(p, /):"), ("Lib/argparse.py", "    def parse_args(self, args=None, namespace=None):"), ("Lib/idlelib/pathbrowser.py", "    def settitle(self):"), ("p, /", "p, /, zz=1")),
    "django": (PY, ("django/utils/text.py", "def capfirst(x):"), ("django/db/models/query.py", "    def exists(self):"), ("django/core/management/commands/migrate.py", "    def add_arguments(self, parser):"), ("(x)", "(x, zz=1)")),
    "guava": (JV, ("guava/src/com/google/common/base/Preconditions.java", "  public static void checkArgument(boolean expression) {"), ("guava/src/com/google/common/base/Splitter.java", "  public Splitter omitEmptyStrings() {"), ("guava-tests/test/com/google/common/base/StringsTest.java", "  public void testNullToEmpty() {"), ("(boolean expression)", "(boolean expression, int zz)")),
    "kubernetes": (GO, ("staging/src/k8s.io/apimachinery/pkg/api/errors/errors.go", "func IsNotFound(err error) bool {"), ("staging/src/k8s.io/apimachinery/pkg/util/sets/set.go", "func (s Set[T]) Has(item T) bool {"), ("pkg/kubelet/util/pod_startup_latency_tracker.go", "func hasPodStartedSLO(pod *v1.Pod) bool {"), ("(err error)", "(err error, zz int)")),
    "tokio": (RS, ("tokio/src/runtime/context.rs", "pub(crate) fn thread_id() -> Result<ThreadId, AccessError> {"), ("tokio/src/sync/notify.rs", "    pub fn notify_waiters(&self) {"), ("tokio/tests/sync_notify.rs", "fn notify_notified_one() {"), ("thread_id()", "thread_id(zz: i32)")),
    "ruff": (RS, ("crates/ruff_python_ast/src/helpers.rs", "pub fn is_dunder(id: &str) -> bool {"), ("crates/ruff_text_size/src/range.rs", "    pub const fn start(self) -> TextSize {"), ("crates/ruff_linter/src/rules/ruff/rules/assignment_in_assert.rs", "pub(crate) fn assignment_in_assert(checker: &Checker, binding: &Binding) {"), ("(id: &str)", "(id: &str, zz: i32)")),
}
ap = argparse.ArgumentParser(); ap.add_argument("tool"); ap.add_argument("oss"); ap.add_argument("--runs", type=int, default=3); ap.add_argument("--only", default=""); o = ap.parse_args()
tool = os.path.abspath(o.tool)
print("%-11s %-10s %8s %7s %7s %7s %7s  %s" % ("", "", "Mcycles", "s", "of 1st", "before", "again", "rounds"))
for name, (stmt, fn, method, leaf, sig) in CASES.items():
    if o.only and name not in o.only.split(","): continue
    work = tempfile.mkdtemp(prefix="langserve-again-"); root = work + "/a/b/c/d/e/f/p"; os.makedirs(os.path.dirname(root))  # ruff's fixtures look several levels above it
    if subprocess.run(["cp", "-Rc", os.path.join(o.oss, name), root], stderr=subprocess.DEVNULL).returncode: shutil.copytree(os.path.join(o.oss, name), root, symlinks=True, dirs_exist_ok=True)

    def run(cache):
        r = subprocess.run(["/usr/bin/time", "-l", tool, "--time", "check", "--root", root], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, env={**os.environ, "LC_ALL": "C", "LANGSERVE_CACHE": cache}).stderr
        g = lambda p, d="0": (re.search(p, r) or [0, d])[1]
        return int(g(r"(\d+)\s+cycles elapsed")) / 1e6, float(g(r"([\d.]+) real")), int(g(r"(\d+) files as before")), g(r"rounds \[([\d,]*)\]", ""), int(g(r"checked again, (\d+) files"))

    def body(p, at, how=None):
        with open(p, encoding="utf-8") as f: t = f.read()
        i = t.index(at + "\n")
        if how: n = t[:i] + at.replace(*how) + t[i + len(at):]
        else:
            pad = " " * (len(at) - len(at.lstrip()) + (8 if name == "guava" and False else 4 if name != "guava" else 2))
            n = t[:i] + at + "\n" + (stmt % ("\t" if name == "kubernetes" else pad)) + t[i + len(at):]
        with open(p, "w", encoding="utf-8") as f: f.write(n)
        return t

    first = [run(tempfile.mkdtemp(dir=work)) for _ in range(o.runs)]
    base = statistics.median(x[0] for x in first)
    cache = work + "/cache"; run(cache)
    def row(what, rs): print("%-11s %-10s %8.0f %7.2f %6.1f%% %7d %7s  %s" % (name, what, statistics.median(x[0] for x in rs), statistics.median(x[1] for x in rs), 100 * statistics.median(x[0] for x in rs) / base, rs[0][2], sum(int(z) for z in rs[0][3].split(",") if z) if rs[0][3] else 0, rs[0][3][:60])); sys.stdout.flush()
    row("first", first)
    run(cache); row("nothing", [run(cache) for _ in range(o.runs)])
    for what, (f, at), how in (("function", fn, None), ("method", method, None), ("signature", fn, sig), ("leaf", leaf, None)):
        p = os.path.join(root, f); rs = []
        for _ in range(o.runs):
            # Kept results know the cache's own path, so it is put back in place.
            keep = work + "/k"; shutil.copytree(cache, keep)
            t = body(p, at, how); rs.append(run(cache))
            with open(p, "w", encoding="utf-8") as g: g.write(t)
            shutil.rmtree(cache); os.rename(keep, cache); run(cache)
        row(what, rs)
    shutil.rmtree(work, ignore_errors=True)
