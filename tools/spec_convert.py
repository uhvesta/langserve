"""Throwaway, to be deleted when all languages are converted. spec_convert.py LANG OUTDIR, from the top of the repository: once: spec directories to tests (engine/spec/LANG_*_tests.blood), grouped by the first word of the rule. Says what it leaves."""
import collections, json, os, re, sys
lang, out = sys.argv[1], sys.argv[2]; top = "tests/spec/" + lang
FN = {
    "go": "go_case", "starlark": "star_case", "rust": "rust_case",
    "java": "java_case", "python": "py_case",
    "c": "c_case", "cpp": "cpp_case", "objc": "objc_case", "swift": "swift_case",
}[lang]
BCR = {}
for part in ("\n" + open("tests/spec/bcr.txt").read()).split("\n== ")[1:]:
    n, _, t = part.partition("\n"); BCR[n] = t
ENDS = (".go", ".py", ".pyi", ".rs", ".java", ".c", ".h", ".cpp", ".hpp", ".m", ".mm", ".swift", ".bzl", ".scl", ".bazel", ".tf", ".tofu", ".tfvars", ".hcl", ".md", ".yaml", ".yml", ".tpl", ".json", ".jsonc", ".toml", ".sh", ".bash", ".bats", "BUILD", "WORKSPACE")
def java_package(top, d):
    for base, _, files in os.walk(d):
        for f in files:
            if f.endswith(".java"):
                m = re.search(r"^package ([\w.]+);", open(os.path.join(base, f), encoding="utf-8", errors="replace").read(), re.M)
                return bool(m) and os.path.relpath(base, top).replace(os.sep, ".") == m[1]
    return False
def projects(t):
    names = sorted(os.listdir(t))
    if any(n.endswith(ENDS) or n in ("Cargo.toml", "go.mod", "src") for n in names if n != "verify.py"): return [t]
    if any(java_package(t, os.path.join(t, n)) for n in names if os.path.isdir(os.path.join(t, n))): return [t]
    return [p for n in names if os.path.isdir(os.path.join(t, n)) for p in projects(os.path.join(t, n))]
def lit(s):
    if "\n" not in s and '"' not in s and "\\" not in s and "$" not in s: return '"%s"' % s
    h = "#"
    while '"' + h in s: h += "#"
    return "r" + h + '"' + s + '"' + h
def needs(files):
    """Entries of the registry that a module may ask for: all versions of the modules it can reach by name."""
    todo = set(re.findall(r'bazel_dep\([^)]*?name\s*=\s*"([^"]+)"', "\n".join(t for n, t in files if n.endswith("MODULE.bazel")))); 
    if not any(n.endswith("MODULE.bazel") for n, _ in files): return []
    seen = set(); todo |= set(re.findall(r'bazel_dep\([^)]*?name\s*=\s*"([^"]+)"', "")) | {"bazel_tools"}
    keep = {}
    while todo:
        m = todo.pop()
        if m in seen: continue
        seen.add(m)
        for n, t in BCR.items():
            if "/%s/" % m in "/" + n: keep[n] = t; todo |= set(re.findall(r'bazel_dep\([^)]*?name\s*=\s*"([^"]+)"', t))
    return sorted(keep.items())
groups = collections.defaultdict(list); left = []
for d in projects(top):
    files = []; why = None
    for b, _, fs in sorted(os.walk(d)):
        for f in sorted(x for x in fs if x != "verify.py"):
            p = os.path.join(b, f)
            if f == "expected_graph.json": why = "module graph"
            try: files.append((os.path.relpath(p, d), open(p, encoding="utf-8").read()))
            except UnicodeDecodeError: why = "not text: " + f
    if any("\r" in t for _, t in files): why = why or "carriage returns"
    name = os.path.relpath(d, top)
    if why: left.append((name, why)); continue
    files.sort(key=lambda x: x[0])
    k = needs(files) if lang == "starlark" else []
    body = ",\n        ".join("(%s, %s)" % (lit(n), lit(t)) for n, t in files)
    s = 'test "%s/%s" {\n    assert %s([\n        %s,\n    ]%s) == ""\n}\n' % (lang, name, FN, body, (", [%s]" % ", ".join("(%s, %s)" % (lit("registry/" + n), lit(t)) for n, t in k) if k else ""))
    groups[re.split(r"[_/]", name)[0]].append(s)
os.makedirs(out, exist_ok=True)
small = [g for g in groups if len(groups[g]) < 3]
for g in small: groups["more"] += groups.pop(g)
for g, ts in sorted(groups.items()):
    open("%s/%s_%s_tests.blood" % (out, lang, g), "w").write("namespace langserve\n\n" + "\n".join(ts))
print("%d tests in %d files; %d left: %s" % (sum(map(len, groups.values())), len(groups), len(left), collections.Counter(w for _, w in left)))
