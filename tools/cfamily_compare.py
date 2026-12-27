#!/usr/bin/env python3
"""Compare langserve C/C++ definitions & inferred types against clang -ast-dump=json.

Usage:
    python3 tools/cfamily_compare.py build/langserve-opt /home/antigravity/oss-c/zlib [--limit N]
"""
import json
import os
import re
import subprocess
import sys
import time
import resource


def norm_ty(s: str) -> str:
    if not s:
        return ""
    s = s.strip()
    # Remove qualifiers / C++ noise / leading struct/union/enum keywords
    s = re.sub(r"\b(const|volatile|restrict|__restrict|__restrict__|z_const|extern|static|inline|ZEXTERN|ZEXPORT|ZEXPORTVA|ZLIB_INTERNAL|local)\b", " ", s)
    s = re.sub(r"\b(struct|union|enum)\s+", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s*\*\s*", " *", s)
    s = re.sub(r"\bunsigned long int\b", "unsigned long", s)
    s = re.sub(r"\bsigned int\b", "int", s)
    s = re.sub(r"\blong int\b", "long", s)
    s = re.sub(r"\bshort int\b", "short", s)
    s = re.sub(r"\b_Bool\b", "bool", s)
    return s.strip()


def clang_extract(path: str, inc_dir: str, is_cpp: bool = False):
    cmd = ["clang++" if is_cpp else "clang", "-Xclang", "-ast-dump=json", "-fsyntax-only", f"-I{inc_dir}", path]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if not p.stdout.strip().startswith("{"):
        return {}
    try:
        ast = json.loads(p.stdout)
    except Exception:
        return {}
    abs_path = os.path.realpath(path)
    out = {}
    cur_file = None

    def walk(node, top: bool):
        nonlocal cur_file
        loc = node.get("loc", {})
        if "file" in loc:
            cur_file = os.path.realpath(loc["file"])
        elif "expansionLoc" in loc and "file" in loc["expansionLoc"]:
            cur_file = os.path.realpath(loc["expansionLoc"]["file"])
        kind = node.get("kind", "")
        if top and cur_file == abs_path:
            name = node.get("name", "")
            if name and not node.get("isImplicit"):
                if kind == "FunctionDecl":
                    qt = node.get("type", {}).get("qualType", "")
                    ret = qt.split("(", 1)[0].strip() if "(" in qt else qt
                    out[name] = ("func", norm_ty(ret), ret)
                elif kind == "TypedefDecl":
                    t = node.get("type", {})
                    qt = t.get("desugaredQualType", t.get("qualType", ""))
                    out[name] = ("typedef", norm_ty(qt), qt)
                elif kind in ("RecordDecl", "CXXRecordDecl", "EnumDecl") and node.get("inner"):
                    out[name] = ("struct", "", "")
                elif kind == "VarDecl":
                    t = node.get("type", {})
                    qt = t.get("qualType", "")
                    out[name] = ("var", norm_ty(qt), qt)
        if kind == "TranslationUnitDecl":
            for ch in node.get("inner", []):
                walk(ch, True)

    walk(ast, False)
    return out


def ls_outline(bin_path: str, root: str, rel_file: str):
    env = dict(os.environ, LANGSERVE_NO_CACHE="1")
    p = subprocess.run([bin_path, "--root", root, "ask", "outline", f"file={rel_file}"], capture_output=True, text=True, env=env)
    syms = {}
    for line in p.stdout.splitlines():
        s = line.strip()
        if ":" not in s:
            continue
        _, decl = s.split(":", 1)
        decl = decl.strip()
        if decl.startswith("#define "):
            m = re.match(r"#define\s+([A-Za-z_]\w*)", decl)
            if m:
                syms[m.group(1)] = "macro"
            continue
        # Function pointer declarators/typedefs: `typedef block_state (*compress_func)(...)`
        fp = re.match(r"^[^(]*\(\s*\*+\s*([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?\s*\)", decl)
        if fp:
            syms[fp.group(1)] = "sym"
            continue
        # Extract declared identifier before `(`, `[`, `=`, `:`, or `;`
        head = re.split(r"[\(\[=;\{]", decl, 1)[0].strip()
        # Drop trailing C/C++ qualifiers after `)` (not present after split)
        ids = re.findall(r"[A-Za-z_]\w*", head)
        if ids:
            syms[ids[-1]] = "sym"
    return syms


def ls_has_symbol(bin_path: str, root: str, rel_file: str, name: str) -> bool:
    """Check if symbol `name` is indexed in `rel_file` via search_symbols (e.g. `typedef struct ... name;`)."""
    env = dict(os.environ, LANGSERVE_NO_CACHE="1")
    p = subprocess.run(
        [bin_path, "--root", root, "ask", "search_symbols", f"query={name}", f"path={rel_file}", "limit=20"],
        capture_output=True, text=True, env=env,
    )
    if p.returncode != 0:
        return False
    pat = re.compile(rf"^\S+\s+{re.escape(name)}\s+{re.escape(rel_file)}:")
    return any(pat.match(line.strip()) for line in p.stdout.splitlines())


def ls_describe_map(bin_path: str, root: str, rel_file: str, names):
    """Query describe for symbols."""
    out = {}
    env = dict(os.environ, LANGSERVE_NO_CACHE="1")
    for name in names:
        p = subprocess.run(
            [bin_path, "--root", root, "ask", "describe", f"symbol={name}", f"file={rel_file}"],
            capture_output=True, text=True, env=env,
        )
        ty = ""
        for line in p.stdout.splitlines():
            if line.startswith("type: "):
                ty = line[6:].strip()
                break
        if p.returncode == 0 and p.stdout.strip():
            out[name] = norm_ty(ty)
    return out


def main():
    if len(sys.argv) < 3:
        print("usage: cfamily_compare.py <langserve-bin> <repo-root> [max-files]")
        sys.exit(2)
    bin_path = os.path.abspath(sys.argv[1])
    root = os.path.abspath(sys.argv[2])
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 12

    files = sorted(f for f in os.listdir(root) if f.endswith(".c") and not f.startswith("test"))
    if limit > 0:
        files = files[:limit]

    # Measure cold time-to-first-describe + CPU + peak RSS using resource.getrusage
    first_file = files[0] if files else "adler32.c"
    env = dict(os.environ, LANGSERVE_NO_CACHE="1")
    r_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.monotonic()
    r0 = subprocess.run(
        [bin_path, "--root", root, "--time", "ask", "describe", "symbol=adler32", f"file={first_file}"],
        capture_output=True, text=True, env=env,
    )
    cold_ms = (time.monotonic() - t0) * 1000.0
    r_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    user_ms = (r_after.ru_utime - r_before.ru_utime) * 1000.0
    sys_ms = (r_after.ru_stime - r_before.ru_stime) * 1000.0
    rss_kb = r_after.ru_maxrss
    print(f"=== Cold first-describe ({first_file}:adler32) ===")
    print(f"Wall: {cold_ms:.1f} ms | CPU: user={user_ms:.1f} ms sys={sys_ms:.1f} ms | Peak RSS: {rss_kb/1024:.1f} MB | rc={r0.returncode}")
    if r0.stderr.strip():
        print(r0.stderr.strip())
    if r0.stdout.strip():
        print(r0.stdout.strip()[:400])

    # Compare definitions & types
    def_right = 0
    def_miss = 0
    ty_right = 0
    ty_wrong = 0
    ty_unknown = 0
    mismatches = []
    # Also collect typedef map from all .h headers for canonical equivalence
    zlib_td = {}
    for h in sorted(f for f in os.listdir(root) if f.endswith(".h")):
        hp = os.path.join(root, h)
        for k, (kind, nty, raw) in clang_extract(hp, root).items():
            if kind == "typedef" and nty:
                zlib_td[k] = nty

    def canon(t: str, extra_td=None) -> str:
        td = zlib_td if not extra_td else {**zlib_td, **extra_td}
        t = norm_ty(t)
        for _ in range(4):
            toks = t.split()
            changed = False
            for i, tk in enumerate(toks):
                base = tk.rstrip("*")
                stars = tk[len(base):]
                if base in td:
                    toks[i] = td[base] + stars
                    changed = True
            t = norm_ty(" ".join(toks))
            if not changed:
                break
        return t

    for fn in files:
        fp = os.path.join(root, fn)
        ref = clang_extract(fp, root)
        if not ref:
            continue
        got_defs = ls_outline(bin_path, root, fn)
        # Check functions/structs/typedefs presence
        func_names = [k for k, v in ref.items() if v[0] == "func"]
        for k, (kind, nty, raw) in ref.items():
            if k in got_defs:
                def_right += 1
            elif kind == "typedef" and ls_has_symbol(bin_path, root, fn, k):
                def_right += 1
            else:
                def_miss += 1
        # Check return types for functions present in both
        check_funcs = [k for k in func_names if k in got_defs]
        got_tys = ls_describe_map(bin_path, root, fn, check_funcs)
        file_td = {k: v[1] for k, v in ref.items() if v[0] == "typedef" and v[1]}
        for k in check_funcs:
            want = canon(ref[k][1], file_td)
            got = canon(got_tys.get(k, ""), file_td)
            if not got or got == "?":
                ty_unknown += 1
            elif got == want:
                ty_right += 1
            else:
                ty_wrong += 1
                if len(mismatches) < 15:
                    mismatches.append((fn, k, want, got))

    print(f"\n=== clang -ast-dump=json comparison ({len(files)} .c files) ===")
    print(f"Definitions: {def_right} found, {def_miss} missing (total {def_right + def_miss})")
    print(f"Function return types: {ty_right} right, {ty_wrong} wrong, {ty_unknown} unknown (total {ty_right + ty_wrong + ty_unknown})")
    if mismatches:
        print("Sample type mismatches:")
        for fn, k, want, got in mismatches:
            print(f"  {fn}:{k}: clang={want!r}  langserve={got!r}")


if __name__ == "__main__":
    main()
