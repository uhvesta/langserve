#!/usr/bin/env python3
"""Compare langserve C/C++ definitions, fields, parameters & types against clang/clang++ -ast-dump=json.

Usage:
    python3 tools/cfamily_compare.py <langserve-bin> <repo-root> [max-files] [--lang auto|c|cpp] [--std c++17|c++20] [--files f1,f2,...] [--define NAME[=VAL]]
"""
import argparse
import json
import os
import re
import resource
import subprocess
import sys
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple


C_SRC_EXTS = (".c",)
C_HDR_EXTS = (".h",)
CPP_SRC_EXTS = (".cc", ".cpp", ".cxx")
CPP_HDR_EXTS = (".hh", ".hpp", ".hxx", ".h")

TYPE_KEYWORDS = {
    "void", "char", "short", "int", "long", "float", "double",
    "signed", "unsigned", "bool", "_Bool", "const", "volatile",
    "restrict", "__restrict", "__restrict__", "struct", "union",
    "enum", "class", "typename", "auto", "register", "FAR", "NEAR",
    "z_const", "CJSON_CDECL", "CJSON_STDCALL",
}

DESCRIBE_HDR_RE = re.compile(
    r"^(function|method|constructor|destructor|struct|class|union|enum|"
    r"interface|trait|field|variable|const|type|macro|namespace)\s+(\S+)\s+(\S+):(\d+):(\d+)\s*$"
)


def norm_ty(s: str) -> str:
    if not s:
        return ""
    s = s.strip()
    s = re.sub(
        r"\b(const|volatile|restrict|__restrict|__restrict__|z_const|extern|"
        r"static|inline|virtual|explicit|constexpr|mutable|ZEXTERN|ZEXPORT|"
        r"ZEXPORTVA|ZLIB_INTERNAL|local|FAR|NEAR|CJSON_CDECL|CJSON_STDCALL)\b",
        " ",
        s,
    )
    s = re.sub(r"\b(struct|union|enum|class|typename)\s+", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s*\*\s*", " *", s)
    while "* *" in s:
        s = s.replace("* *", "**")
    s = re.sub(r"\(\s*(\*+)\s*\)", r"(\1)", s)
    s = re.sub(r"\(\s*(\*+)", r"(\1", s)
    s = re.sub(r"\*\s+\(\*", "*(", s)
    s = re.sub(r"(\w)\(\*", r"\1 (*", s)
    s = re.sub(r"(\(\*+\))\s+\(", r"\1(", s)
    s = re.sub(r"\s*&\s*", " &", s)
    s = s.replace("& &", "&&")
    s = re.sub(r"\bunsigned long long int\b", "unsigned long long", s)
    s = re.sub(r"\blong long int\b", "long long", s)
    s = re.sub(r"\bunsigned long int\b", "unsigned long", s)
    s = re.sub(r"\bunsigned short int\b", "unsigned short", s)
    s = re.sub(r"\bsigned int\b", "int", s)
    s = re.sub(r"\bsigned long\b", "long", s)
    s = re.sub(r"\bsigned short\b", "short", s)
    s = re.sub(r"\blong int\b", "long", s)
    s = re.sub(r"\bshort int\b", "short", s)
    s = re.sub(r"\bunsigned\b(?!\s+(?:long|short|int|char)\b)", "unsigned int", s)
    s = re.sub(r"\b_Bool\b", "bool", s)
    return re.sub(r"\s+", " ", s).strip()


def expand_typedefs(t: str, typedef_map: Dict[str, str], max_iters: int = 4) -> str:
    t = norm_ty(t)
    if not t or not typedef_map:
        return t
    for _ in range(max_iters):
        changed = False

        def repl(m: re.Match) -> str:
            nonlocal changed
            name = m.group(1)
            rep = typedef_map.get(name)
            if rep and rep != name and not re.search(rf"\b{re.escape(name)}\b", rep):
                changed = True
                return rep
            return name

        nxt = norm_ty(re.sub(r"\b([A-Za-z_]\w*)\b", repl, t))
        if not changed or nxt == t:
            return nxt
        t = nxt
    return t


def types_equal(want: str, got: str, typedef_map: Dict[str, str]) -> bool:
    want_n = norm_ty(want)
    got_n = norm_ty(got)
    if got_n == want_n:
        return True
    if typedef_map and (re.search(r"\(\*+\)", want_n) or re.search(r"\(\*+\)", got_n)):
        return expand_typedefs(want_n, typedef_map) == expand_typedefs(got_n, typedef_map)
    return False


@dataclass
class ClangFunc:
    name: str
    qual_name: str
    ret_ty: str
    raw_ret: str
    params: List[Tuple[str, str]]  # [(param_name, norm_type)]
    line: int
    has_body: bool


@dataclass
class ClangField:
    name: str
    ty: str
    raw_ty: str
    line: int


@dataclass
class ClangRecord:
    name: str
    kind: str  # struct | class | union
    line: int
    fields: List[ClangField] = field(default_factory=list)


@dataclass
class ClangFileData:
    top_defs: List[Tuple[str, str, str, str, int]] = field(default_factory=list)  # (kind, name, norm_ty, raw_ty, line)
    funcs: List[ClangFunc] = field(default_factory=list)
    records: List[ClangRecord] = field(default_factory=list)
    typedefs: Dict[str, str] = field(default_factory=dict)
    local_vars: int = 0
    included_records: Dict[Tuple[str, str], ClangRecord] = field(default_factory=dict)
    included_typedefs: Dict[str, str] = field(default_factory=dict)


def collect_fields_from_record(rec_node: dict) -> List[ClangField]:
    fields: List[ClangField] = []
    for ch in rec_node.get("inner", []):
        k = ch.get("kind", "")
        if k == "FieldDecl" and not ch.get("isImplicit"):
            fname = ch.get("name", "")
            if fname:
                qt = ch.get("type", {}).get("qualType", "")
                line = ch.get("loc", {}).get("line", 0)
                fields.append(ClangField(fname, norm_ty(qt), qt, line))
        elif k == "RecordDecl" and not ch.get("name") and ch.get("inner"):
            # C11 anonymous struct/union member: promote its fields
            fields.extend(collect_fields_from_record(ch))
    return fields


def split_top_level_args(param_str: str) -> List[str]:
    parts: List[str] = []
    cur: List[str] = []
    depth_paren = 0
    depth_angle = 0
    depth_bracket = 0
    for ch in param_str:
        if ch == "(":
            depth_paren += 1
        elif ch == ")":
            depth_paren = max(0, depth_paren - 1)
        elif ch == "<":
            depth_angle += 1
        elif ch == ">":
            depth_angle = max(0, depth_angle - 1)
        elif ch == "[":
            depth_bracket += 1
        elif ch == "]":
            depth_bracket = max(0, depth_bracket - 1)
        elif ch == "," and depth_paren == 0 and depth_angle == 0 and depth_bracket == 0:
            parts.append("".join(cur).strip())
            cur = []
            continue
        cur.append(ch)
    tail = "".join(cur).strip()
    if tail:
        parts.append(tail)
    return parts


def parse_sig_params(sig: str, func_name: str) -> Optional[List[str]]:
    """Extract parameter names from a langserve describe signature string."""
    s = re.sub(r"\s+", " ", sig).strip()
    if not s or "(" not in s:
        return None
    # Locate the function name's parameter list '('
    idx = -1
    if func_name:
        bare = func_name.split("::")[-1].split(".")[-1]
        # Match bare identifier (or operator...) followed by '('
        m = re.search(rf"\b{re.escape(bare)}\s*\(", s)
        if m:
            idx = m.end() - 1
    if idx < 0:
        # Fallback: take first '(' after return type if no macro wrapper
        idx = s.find("(")
    if idx < 0:
        return None
    depth = 0
    end_idx = -1
    for i in range(idx, len(s)):
        if s[i] == "(":
            depth += 1
        elif s[i] == ")":
            depth -= 1
            if depth == 0:
                end_idx = i
                break
    if end_idx < 0:
        return None
    inner = s[idx + 1 : end_idx].strip()
    if not inner or inner == "void":
        return []
    params: List[str] = []
    for raw_p in split_top_level_args(inner):
        p = raw_p.strip()
        if p == "...":
            # Variadic ellipsis is not a Clang ParmVarDecl
            continue
        # Strip default value `= ...` at top level
        eq_pos = -1
        dp = da = db = 0
        for i, ch in enumerate(p):
            if ch == "(":
                dp += 1
            elif ch == ")":
                dp = max(0, dp - 1)
            elif ch == "<":
                da += 1
            elif ch == ">":
                da = max(0, da - 1)
            elif ch == "[":
                db += 1
            elif ch == "]":
                db = max(0, db - 1)
            elif ch == "=" and dp == 0 and da == 0 and db == 0:
                eq_pos = i
                break
        if eq_pos >= 0:
            p = p[:eq_pos].strip()
        # Strip trailing array brackets e.g. `int a[10]`
        p = re.sub(r"(\[[^\]]*\])+\s*$", "", p).strip()
        # Check function pointer parameter: `void (*free_func)(void *)` or `void (CDECL *fn)(...)`
        fp = re.search(r"\(\s*(?:[A-Za-z_]\w*\s+)?\*+\s*([A-Za-z_]\w*)\s*\)", p)
        if fp:
            params.append(fp.group(1))
            continue
        # Check if pointer/ref with no name after trailing `*` / `&`
        p_no_qual = re.sub(r"\b(const|volatile|restrict|__restrict|__restrict__)\b", " ", p).strip()
        if p_no_qual.endswith("*") or p_no_qual.endswith("&"):
            params.append("")
            continue
        # If there's a `*` or `&`, the identifier after the last `*` or `&` is the param name
        star_pos = max(p_no_qual.rfind("*"), p_no_qual.rfind("&"))
        if star_pos >= 0:
            tail = p_no_qual[star_pos + 1 :].strip()
            ids = re.findall(r"[A-Za-z_]\w*", tail)
            params.append(ids[-1] if ids else "")
            continue
        # Otherwise split identifiers; drop type keywords
        ids = re.findall(r"[A-Za-z_]\w*", p_no_qual)
        non_kw = [tok for tok in ids if tok not in TYPE_KEYWORDS]
        if len(non_kw) >= 2:
            params.append(non_kw[-1])
        elif len(non_kw) == 1 and len(ids) >= 2:
            # e.g. `int x` -> ids=['int','x'], non_kw=['x']
            params.append(non_kw[0])
        else:
            # Unnamed prototype param like `z_streamp` or `int` or `unsigned int`
            params.append("")
    return params


def clang_extract(
    path: str,
    root: str,
    inc_args: List[str],
    is_cpp: bool = False,
    cpp_std: str = "c++17",
    def_args: Optional[List[str]] = None,
) -> ClangFileData:
    cmd = ["clang++" if is_cpp else "clang"]
    if is_cpp:
        cmd.append(f"-std={cpp_std}")
    if path.endswith((".h", ".hh", ".hpp", ".hxx")):
        cmd += ["-x", "c++-header" if is_cpp else "c-header"]
    cmd += ["-Xclang", "-ast-dump=json", "-fsyntax-only", *inc_args, *(def_args or []), path]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if not p.stdout.strip().startswith("{"):
        return ClangFileData()
    try:
        ast = json.loads(p.stdout)
    except Exception:
        return ClangFileData()

    abs_path = os.path.realpath(path)
    abs_root = os.path.realpath(root)
    data = ClangFileData()
    cur_file: Optional[str] = None
    pending_anon: Dict[str, ClangRecord] = {}  # cur_file -> pending anonymous RecordDecl
    func_map: Dict[Tuple[str, Tuple[str, ...]], ClangFunc] = {}

    def node_line(n: dict) -> int:
        loc = n.get("loc", {})
        if "line" in loc:
            return int(loc["line"])
        if "expansionLoc" in loc and "line" in loc["expansionLoc"]:
            return int(loc["expansionLoc"]["line"])
        return 0

    def is_project_header(fpath: Optional[str]) -> bool:
        if not fpath or fpath == abs_path:
            return False
        if not fpath.startswith(abs_root + os.sep):
            return False
        rel = os.path.relpath(fpath, abs_root)
        parts = rel.split(os.sep)
        if any(pt in ("test", "tests", "contrib", "examples", "doc") for pt in parts):
            return False
        return rel.endswith((".h", ".hh", ".hpp", ".hxx"))

    def record_func(node: dict, qual_prefix: str):
        name = node.get("name", "")
        if not name or node.get("isImplicit"):
            return
        qt = node.get("type", {}).get("qualType", "")
        ret = qt.split("(", 1)[0].strip() if "(" in qt else qt
        parms: List[Tuple[str, str]] = []
        has_body = False
        for ch in node.get("inner", []):
            ck = ch.get("kind", "")
            if ck == "ParmVarDecl":
                pname = ch.get("name", "") or ""
                pqt = ch.get("type", {}).get("qualType", "")
                parms.append((pname, norm_ty(pqt)))
            elif ck == "CompoundStmt":
                has_body = True
        qual_name = f"{qual_prefix}::{name}" if qual_prefix else name
        sig_key = (qual_name, tuple(pt for _, pt in parms)) if is_cpp else (name, ())
        fn_obj = ClangFunc(
            name=name,
            qual_name=qual_name,
            ret_ty=norm_ty(ret),
            raw_ret=ret,
            params=parms,
            line=node_line(node),
            has_body=has_body,
        )
        prev = func_map.get(sig_key)
        if prev is None or (has_body and not prev.has_body):
            func_map[sig_key] = fn_obj

    def walk(node: dict, top: bool, in_compound: bool, ns_prefix: str, in_class: str):
        nonlocal cur_file
        loc = node.get("loc", {})
        if "file" in loc:
            cur_file = os.path.realpath(loc["file"])
        elif "expansionLoc" in loc and "file" in loc["expansionLoc"]:
            cur_file = os.path.realpath(loc["expansionLoc"]["file"])

        kind = node.get("kind", "")
        now_compound = in_compound or (kind == "CompoundStmt")
        in_target = cur_file == abs_path
        in_hdr = is_project_header(cur_file)

        if in_compound and in_target and kind == "VarDecl" and not node.get("isImplicit") and node.get("name"):
            data.local_vars += 1

        if top and (in_target or in_hdr) and not node.get("isImplicit"):
            name = node.get("name", "")
            line = node_line(node)
            if kind in ("FunctionDecl", "CXXMethodDecl") and in_target:
                record_func(node, ns_prefix)
            elif kind in ("TypedefDecl", "TypeAliasDecl"):
                t = node.get("type", {})
                qt = t.get("desugaredQualType", t.get("qualType", ""))
                nty = norm_ty(qt)
                if name:
                    if in_target:
                        data.typedefs[name] = nty
                        if not in_class:
                            data.top_defs.append(("typedef", name, nty, qt, line))
                    else:
                        data.included_typedefs[name] = nty
                    pend = pending_anon.pop(cur_file, None) if cur_file else None
                    if pend is not None:
                        pend.name = name
                        if in_target:
                            data.records.append(pend)
                        else:
                            rel_h = os.path.relpath(cur_file, abs_root)
                            data.included_records[(rel_h, name)] = pend
            elif kind in ("RecordDecl", "CXXRecordDecl"):
                if node.get("inner"):
                    flds = collect_fields_from_record(node)
                    tag_used = node.get("tagUsed", "struct")
                    rec = ClangRecord(name=name or "", kind=tag_used, line=line, fields=flds)
                    if name:
                        pending_anon.pop(cur_file, None)
                        if in_target:
                            if not in_class:
                                data.top_defs.append(("struct", name, "", "", line))
                            data.records.append(rec)
                        else:
                            rel_h = os.path.relpath(cur_file, abs_root)
                            data.included_records[(rel_h, name)] = rec
                    elif cur_file and flds:
                        pending_anon[cur_file] = rec
            elif kind == "EnumDecl" and node.get("inner") and name and in_target and not in_class:
                data.top_defs.append(("enum", name, "", "", line))
            elif kind == "VarDecl" and in_target and not in_class and not in_compound and name:
                qt = node.get("type", {}).get("qualType", "")
                data.top_defs.append(("var", name, norm_ty(qt), qt, line))

        if kind == "TranslationUnitDecl":
            for ch in node.get("inner", []):
                walk(ch, True, False, "", "")
        elif kind == "NamespaceDecl":
            ns = node.get("name", "")
            next_ns = f"{ns_prefix}::{ns}" if (ns_prefix and ns) else (ns or ns_prefix)
            for ch in node.get("inner", []):
                walk(ch, True, False, next_ns, "")
        elif kind == "LinkageSpecDecl":
            for ch in node.get("inner", []):
                walk(ch, True, False, ns_prefix, "")
        elif kind in ("ClassTemplateDecl", "FunctionTemplateDecl"):
            for ch in node.get("inner", []):
                walk(ch, top, False, ns_prefix, in_class)
        elif kind in ("CXXRecordDecl", "RecordDecl") and top and node.get("inner") and not node.get("isImplicit"):
            cname = node.get("name", "")
            # Walk in-class methods (only if target file) and nested compound stmts
            if in_target and is_cpp and cname:
                for ch in node.get("inner", []):
                    ck = ch.get("kind", "")
                    if ck in ("CXXMethodDecl", "FunctionTemplateDecl"):
                        if ck == "CXXMethodDecl":
                            record_func(ch, f"{ns_prefix}::{cname}" if ns_prefix else cname)
                        else:
                            for sub in ch.get("inner", []):
                                if sub.get("kind") == "CXXMethodDecl":
                                    record_func(sub, f"{ns_prefix}::{cname}" if ns_prefix else cname)
                        walk(ch, False, False, ns_prefix, cname)
            else:
                for ch in node.get("inner", []):
                    walk(ch, False, now_compound, ns_prefix, cname or in_class)
        else:
            for ch in node.get("inner", []):
                walk(ch, False, now_compound, ns_prefix, in_class)

    walk(ast, False, False, "", "")

    # Merge deduplicated functions into top_defs and funcs
    seen_fn_names: Set[str] = set()
    for fn in func_map.values():
        data.funcs.append(fn)
        if fn.qual_name not in seen_fn_names:
            seen_fn_names.add(fn.qual_name)
            data.top_defs.append(("func", fn.name, fn.ret_ty, fn.raw_ret, fn.line))

    return data


_TRAILING_FN_QUALS = {
    "const",
    "volatile",
    "override",
    "final",
    "noexcept",
    "throw",
    "__attribute__",
    "__attribute",
}


def _strip_wrapper_macros(decl: str) -> str:
    s = decl.strip()
    while True:
        m = re.match(r"^([A-Za-z_]\w*)\s*\(", s)
        if not m or m.group(1) in TYPE_KEYWORDS:
            break
        start = m.end() - 1
        depth = 0
        end = -1
        for i in range(start, len(s)):
            if s[i] == "(":
                depth += 1
            elif s[i] == ")":
                depth -= 1
                if depth == 0:
                    end = i
                    break
        if end < 0:
            break
        rest = s[end + 1 :].strip()
        if not rest or rest[0] in (":", "=", "{", ";", ",") or rest.startswith("->"):
            break
        if re.match(r"^\(\s*(?:[A-Za-z_]\w*\s+)?\*+\s*[A-Za-z_]\w*", rest):
            s = rest
            continue
        before_delim = re.split(r"[\(\[=;\{]", rest, maxsplit=1)[0].strip()
        toks = re.findall(r"[A-Za-z_]\w*", before_delim)
        if any(t not in _TRAILING_FN_QUALS for t in toks):
            s = rest
            continue
        break
    return s


def _extract_decl_ident(decl: str, is_field: bool = False) -> Optional[str]:
    if decl.startswith("#define "):
        m = re.match(r"#define\s+([A-Za-z_]\w*)", decl)
        return m.group(1) if m else None
    decl = re.sub(r"\bOF\s*\(\(", "(", decl)
    fp_pat = r"^[^(]*\(\s*(?:[A-Za-z_]\w*\s+)?\*+\s*([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?\s*\)\s*\("
    fp = re.match(fp_pat, decl)
    if fp:
        return fp.group(1)
    decl = _strip_wrapper_macros(decl)
    fp = re.match(fp_pat, decl)
    if fp:
        return fp.group(1)
    if is_field:
        # Bitfields use single `:`; avoid splitting `::`
        head = re.split(r"[\(\[=;\{]|(?<!:):(?!:)", decl, maxsplit=1)[0].strip()
    else:
        head = re.split(r"[\(\[=;\{]", decl, maxsplit=1)[0].strip()
    ids = re.findall(r"[A-Za-z_]\w*", head)
    return ids[-1] if ids else None


def ls_outline(bin_path: str, root: str, rel_file: str) -> Tuple[Dict[str, str], Dict[str, Set[str]]]:
    env = dict(os.environ, LANGSERVE_NO_CACHE="1")
    p = subprocess.run(
        [bin_path, "--root", root, "ask", "outline", f"file={rel_file}"],
        capture_output=True,
        text=True,
        env=env,
    )
    syms: Dict[str, str] = {}
    record_fields: Dict[str, Set[str]] = {}
    # Stack of (indent, scope_kind, scope_name)
    stack: List[Tuple[int, str, str]] = []

    for line in p.stdout.splitlines():
        if ":" not in line:
            continue
        indent = len(line) - len(line.lstrip())
        s = line.strip()
        if ":" not in s:
            continue
        _, decl = s.split(":", 1)
        decl = decl.strip()

        while stack and indent <= stack[-1][0]:
            stack.pop()

        if decl.startswith("#define "):
            m = re.match(r"#define\s+([A-Za-z_]\w*)", decl)
            if m:
                syms[m.group(1)] = "macro"
            continue

        # Check if this line opens a record/class/union/enum/namespace scope
        rec_m = re.search(r"\b(struct|class|union)\s+([A-Za-z_]\w*)\b", decl)
        enum_m = re.search(r"\benum(?:\s+class)?\s+([A-Za-z_]\w*)\b", decl)
        ns_m = re.match(r"^namespace\s+([A-Za-z_]\w*)\b", decl)
        is_func_sig = "(" in decl and not re.match(r"^[^(]*\(\s*(?:[A-Za-z_]\w*\s+)?\*+[^)]*\)\s*\(", decl)

        if ns_m:
            stack.append((indent, "namespace", ns_m.group(1)))
            syms[ns_m.group(1)] = "sym"
            continue

        if rec_m and not is_func_sig and "*" not in decl.split(rec_m.group(2), 1)[0]:
            # Careful: `struct cJSON *next` inside a struct is a field, not a new record!
            # Only treat as record header if `struct X` is not followed by `*` or a field name
            after = decl[rec_m.end() :].strip()
            if not after or after.startswith((":", "final", "{")):
                rname = rec_m.group(2)
                syms[rname] = "sym"
                record_fields.setdefault(rname, set())
                stack.append((indent, "record", rname))
                continue

        if enum_m and not is_func_sig:
            after = decl[enum_m.end() :].strip()
            if not after or after.startswith((":", "{")):
                ename = enum_m.group(1)
                syms[ename] = "sym"
                stack.append((indent, "enum", ename))
                continue

        in_record = stack[-1][1] == "record" if stack else False
        in_enum = stack[-1][1] == "enum" if stack else False

        if in_record:
            if not is_func_sig:
                fname = _extract_decl_ident(decl, is_field=True)
                if fname:
                    record_fields[stack[-1][2]].add(fname)
                    syms[f"{stack[-1][2]}.{fname}"] = "field"
            else:
                mname = _extract_decl_ident(decl, is_field=False)
                if mname:
                    syms[mname] = "sym"
                    syms[f"{stack[-1][2]}.{mname}"] = "sym"
            continue

        if in_enum:
            ename = _extract_decl_ident(decl, is_field=True)
            if ename:
                syms[ename] = "enum_val"
            continue

        ident = _extract_decl_ident(decl, is_field=False)
        if ident:
            syms[ident] = "sym"
            # Also record Class::method if present
            qm = re.search(r"\b([A-Za-z_]\w*::[A-Za-z_]\w*)\s*\(", decl)
            if qm:
                syms[qm.group(1)] = "sym"

    return syms, record_fields


def ls_has_symbol(bin_path: str, root: str, rel_file: str, name: str) -> bool:
    env = dict(os.environ, LANGSERVE_NO_CACHE="1")
    p = subprocess.run(
        [bin_path, "--root", root, "ask", "search_symbols", f"query={name}", f"path={rel_file}", "limit=20"],
        capture_output=True,
        text=True,
        env=env,
    )
    if p.returncode != 0:
        return False
    pat = re.compile(rf"^\S+\s+(?:\S+\.)?{re.escape(name)}\s+{re.escape(rel_file)}:")
    return any(pat.match(line.strip()) for line in p.stdout.splitlines())


@dataclass
class DescribeBlock:
    kind: str
    symbol: str
    file: str
    line: int
    sig: str
    ty: str


def ls_describe(bin_path: str, root: str, rel_file: str, symbol: str) -> List[DescribeBlock]:
    env = dict(os.environ, LANGSERVE_NO_CACHE="1")
    p = subprocess.run(
        [bin_path, "--root", root, "ask", "describe", f"symbol={symbol}", f"file={rel_file}"],
        capture_output=True,
        text=True,
        env=env,
    )
    if p.returncode != 0 or not p.stdout.strip():
        return []
    blocks: List[DescribeBlock] = []
    cur: Optional[DescribeBlock] = None
    in_sig = False
    sig_lines: List[str] = []

    def finish():
        nonlocal cur, in_sig, sig_lines
        if cur is not None:
            cur.sig = re.sub(r"\s+", " ", " ".join(sig_lines)).strip()
            blocks.append(cur)
        cur = None
        in_sig = False
        sig_lines = []

    for line in p.stdout.splitlines():
        hm = DESCRIBE_HDR_RE.match(line.strip())
        if hm:
            finish()
            cur = DescribeBlock(
                kind=hm.group(1),
                symbol=hm.group(2),
                file=hm.group(3),
                line=int(hm.group(4)),
                sig="",
                ty="",
            )
            in_sig = True
            sig_lines = []
            continue
        if cur is None:
            continue
        if line.startswith("type: "):
            cur.ty = norm_ty(line[6:].strip())
            in_sig = False
        elif line.startswith(("doc:", "noexcept", "throws:")):
            in_sig = False
        elif not line.strip():
            in_sig = False
        elif in_sig:
            sig_lines.append(line.strip())
    finish()
    return blocks


def detect_lang(root: str, explicit_files: List[str], requested: str) -> str:
    if requested != "auto":
        return requested
    if explicit_files:
        for f in explicit_files:
            if f.endswith((".cc", ".cpp", ".cxx", ".hh", ".hpp", ".hxx")):
                return "cpp"
        return "c"
    for d in (root, os.path.join(root, "src"), os.path.join(root, "include")):
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            if fn.endswith((".cc", ".cpp", ".cxx", ".hh", ".hpp", ".hxx")):
                return "cpp"
    return "c"


def discover_files(root: str, is_cpp: bool, explicit_files: List[str], limit: Optional[int]) -> List[str]:
    if explicit_files:
        out: List[str] = []
        abs_root = os.path.realpath(root)
        for f in explicit_files:
            f = f.strip()
            if not f:
                continue
            if os.path.isabs(f):
                out.append(os.path.relpath(os.path.realpath(f), abs_root))
            else:
                out.append(f)
        return out

    exts = CPP_SRC_EXTS if is_cpp else C_SRC_EXTS
    found = sorted(
        f for f in os.listdir(root)
        if os.path.isfile(os.path.join(root, f)) and f.endswith(exts) and not f.startswith("test")
    )
    if not found and os.path.isdir(os.path.join(root, "src")):
        found = sorted(
            os.path.join("src", f)
            for f in os.listdir(os.path.join(root, "src"))
            if os.path.isfile(os.path.join(root, "src", f)) and f.endswith(exts) and not f.startswith("test")
        )
    if limit is not None and limit > 0:
        found = found[:limit]
    return found


def build_inc_args(root: str) -> List[str]:
    args: List[str] = []
    seen: Set[str] = set()
    for sub in ("include", "src", "."):
        d = os.path.join(root, sub) if sub != "." else root
        if os.path.isdir(d):
            rp = os.path.realpath(d)
            if rp not in seen:
                seen.add(rp)
                args.append(f"-I{d}")
    return args


def pick_cold_symbol_fast(first_path: str, first_file: str) -> str:
    """Pick a real symbol from first_file without spawning any child process (preserves cold RSS)."""
    if os.path.basename(first_file) == "adler32.c":
        return "adler32"
    try:
        with open(first_path, "r", encoding="utf-8", errors="replace") as f:
            src = f.read()
    except OSError:
        return os.path.splitext(os.path.basename(first_file))[0]
    src = re.sub(r"/\*.*?\*/", " ", src, flags=re.S)
    src = re.sub(r"//[^\n]*", " ", src)
    lines = [ln for ln in src.splitlines() if not ln.lstrip().startswith("#")]
    cleaned = "\n".join(lines)
    skip = {"if", "for", "while", "switch", "return", "sizeof", "catch", "CJSON_PUBLIC", "ZEXTERN", "defined"}
    for m in re.finditer(r"\b([A-Za-z_]\w*)\s*\([^;{}]*\)\s*(?:const\s*)?(?:noexcept\s*)?(?:throw\s*\([^)]*\)\s*)?\{", cleaned):
        name = m.group(1)
        if name not in skip:
            return name
    for m in re.finditer(r"\b(?:struct|class|enum)\s+([A-Za-z_]\w*)\s*\{", cleaned):
        return m.group(1)
    return os.path.splitext(os.path.basename(first_file))[0]


def match_func_block(blocks: List[DescribeBlock], fn: ClangFunc) -> Optional[DescribeBlock]:
    fn_blocks = [b for b in blocks if b.kind in ("function", "method", "constructor", "destructor")]
    if not fn_blocks:
        return None
    if len(fn_blocks) == 1:
        return fn_blocks[0]
    # Exact line match first (disambiguates C++ overloads & #ifdef branches)
    for b in fn_blocks:
        if b.line == fn.line:
            return b
    # Closest line match
    return min(fn_blocks, key=lambda b: abs(b.line - fn.line))


def main():
    parser = argparse.ArgumentParser(description="Compare langserve C/C++ analysis against clang/clang++ AST.")
    parser.add_argument("bin_path", help="Path to langserve binary")
    parser.add_argument("repo_root", help="Path to repository root")
    parser.add_argument("max_files", nargs="?", type=int, default=None, help="Max source files to scan")
    parser.add_argument("--limit", type=int, default=None, help="Max source files to scan (alias)")
    parser.add_argument("--lang", choices=["auto", "c", "cpp"], default="auto", help="Language mode")
    parser.add_argument("--std", choices=["c++17", "c++20"], default="c++17", help="C++ standard for clang++")
    parser.add_argument("--files", default="", help="Comma-separated list of files relative to repo root")
    parser.add_argument(
        "--define", "-D",
        action="append",
        default=[],
        dest="defines",
        help="Macro definition (NAME or NAME=VAL) passed as -D to clang/clang++",
    )
    args = parser.parse_args()

    bin_path = os.path.abspath(args.bin_path)
    root = os.path.abspath(args.repo_root)
    explicit_files = [x.strip() for x in args.files.split(",") if x.strip()] if args.files else []
    limit = args.limit if args.limit is not None else args.max_files
    if limit is None and not explicit_files:
        limit = 12

    lang = detect_lang(root, explicit_files, args.lang)
    is_cpp = lang == "cpp"
    files = discover_files(root, is_cpp, explicit_files, limit)
    inc_args = build_inc_args(root)
    def_args = [d if d.startswith("-D") else f"-D{d}" for d in args.defines]

    if not files:
        print(f"No {lang.upper()} source files found under {root}", file=sys.stderr)
        sys.exit(1)

    # Pick cold symbol without spawning any child process so RUSAGE_CHILDREN measures langserve only
    first_file = files[0]
    cold_sym = pick_cold_symbol_fast(os.path.join(root, first_file), first_file)

    # Measure cold time-to-first-describe + CPU + peak RSS using resource.getrusage
    env = dict(os.environ, LANGSERVE_NO_CACHE="1")
    r_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.monotonic()
    r0 = subprocess.run(
        [bin_path, "--root", root, "--time", "ask", "describe", f"symbol={cold_sym}", f"file={first_file}"],
        capture_output=True,
        text=True,
        env=env,
    )
    cold_ms = (time.monotonic() - t0) * 1000.0
    r_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    user_ms = (r_after.ru_utime - r_before.ru_utime) * 1000.0
    sys_ms = (r_after.ru_stime - r_before.ru_stime) * 1000.0
    rss_kb = r_after.ru_maxrss
    print(f"=== Cold first-describe ({first_file}:{cold_sym}) ===")
    print(
        f"Wall: {cold_ms:.1f} ms | CPU: user={user_ms:.1f} ms sys={sys_ms:.1f} ms | "
        f"Peak RSS: {rss_kb/1024:.1f} MB | rc={r0.returncode}"
    )
    if r0.stderr.strip():
        print(r0.stderr.strip())
    if r0.stdout.strip():
        print(r0.stdout.strip()[:400])

    # Extract clang AST for all target files
    file_asts: Dict[str, ClangFileData] = {}
    for fn in files:
        fp = os.path.join(root, fn)
        file_asts[fn] = clang_extract(fp, root, inc_args, is_cpp=is_cpp, cpp_std=args.std, def_args=def_args)

    # Collect typedef map from headers & TUs for canonical type equivalence
    global_td: Dict[str, str] = {}
    hdr_exts = CPP_HDR_EXTS if is_cpp else C_HDR_EXTS
    for h in sorted(os.listdir(root)):
        hp = os.path.join(root, h)
        if os.path.isfile(hp) and h.endswith(hdr_exts):
            hd = clang_extract(hp, root, inc_args, is_cpp=is_cpp, cpp_std=args.std, def_args=def_args)
            global_td.update(hd.typedefs)
    for d in file_asts.values():
        global_td.update(d.included_typedefs)
        global_td.update(d.typedefs)

    def canon(t: str, extra_td: Optional[Dict[str, str]] = None) -> str:
        td = global_td if not extra_td else {**global_td, **extra_td}
        t = norm_ty(t)
        for _ in range(4):
            toks = t.split()
            changed = False
            for i, tk in enumerate(toks):
                m_tk = re.match(r"^([A-Za-z_]\w*)(.*)$", tk)
                if m_tk:
                    base, suf = m_tk.group(1), m_tk.group(2)
                    if base in td and td[base] != base:
                        toks[i] = td[base] + suf
                        changed = True
            t = norm_ty(" ".join(toks))
            if not changed:
                break
        return t

    # Counters
    def_right = 0
    def_miss = 0
    def_by_kind: Dict[str, List[int]] = {
        "func": [0, 0],
        "struct": [0, 0],
        "enum": [0, 0],
        "typedef": [0, 0],
        "var": [0, 0],
    }
    miss_def_samples: List[str] = []

    field_found = 0
    field_miss = 0
    field_ty_right = 0
    field_ty_wrong = 0
    field_ty_unknown = 0
    miss_field_samples: List[str] = []
    field_ty_mismatches: List[Tuple[str, str, str, str]] = []

    ret_right = 0
    ret_wrong = 0
    ret_unknown = 0
    ret_mismatches: List[Tuple[str, str, str, str]] = []

    param_cnt_right = 0
    param_cnt_wrong = 0
    param_cnt_unknown = 0
    param_name_right = 0
    param_name_wrong = 0
    param_item_total = 0
    param_item_name_right = 0
    param_mismatches: List[Tuple[str, str, List[str], List[str]]] = []

    total_local_vars = 0

    outline_cache: Dict[str, Tuple[Dict[str, str], Dict[str, Set[str]]]] = {}

    def get_outline(rel_f: str) -> Tuple[Dict[str, str], Dict[str, Set[str]]]:
        if rel_f not in outline_cache:
            outline_cache[rel_f] = ls_outline(bin_path, root, rel_f)
        return outline_cache[rel_f]

    # Track records checked across target files + included project headers (deduplicated)
    checked_records: Dict[Tuple[str, str], ClangRecord] = {}

    for fn in files:
        ref = file_asts[fn]
        if not ref.top_defs and not ref.funcs and not ref.records and ref.local_vars == 0:
            continue

        total_local_vars += ref.local_vars
        got_syms, got_rec_fields = get_outline(fn)

        # 1. Top-level definitions
        for kind, name, nty, raw, line in ref.top_defs:
            ok = name in got_syms
            if not ok and kind in ("typedef", "struct", "enum", "var"):
                ok = ls_has_symbol(bin_path, root, fn, name)
            if ok:
                def_right += 1
                def_by_kind[kind][0] += 1
            else:
                def_miss += 1
                def_by_kind[kind][1] += 1
                if len(miss_def_samples) < 12:
                    miss_def_samples.append(f"{fn}:{kind} {name}")

        # Register records from target file & included project headers
        for rec in ref.records:
            if rec.fields:
                checked_records.setdefault((fn, rec.name or f"<anon>@{rec.line}"), rec)
        for (hrel, hname), rec in ref.included_records.items():
            if rec.fields:
                checked_records.setdefault((hrel, hname), rec)

        # 3 & 4. Function return types and parameters
        # Deduplicate describe queries per (fn, lookup_sym)
        describe_cache: Dict[str, List[DescribeBlock]] = {}
        for cf in ref.funcs:
            if cf.name not in got_syms and cf.qual_name not in got_syms:
                continue
            lookup_sym = cf.name
            if "::" in cf.qual_name:
                # Try Class.method for C++ methods if present
                parts = cf.qual_name.split("::")
                if len(parts) >= 2:
                    cand = f"{parts[-2]}.{parts[-1]}"
                    if cand not in describe_cache:
                        describe_cache[cand] = ls_describe(bin_path, root, fn, cand)
                    if describe_cache[cand]:
                        lookup_sym = cand
            if lookup_sym not in describe_cache:
                describe_cache[lookup_sym] = ls_describe(bin_path, root, fn, lookup_sym)
            blocks = describe_cache[lookup_sym]
            blk = match_func_block(blocks, cf)
            if blk is None:
                ret_unknown += 1
                param_cnt_unknown += 1
                continue

            # Return type check
            want_ret = canon(cf.ret_ty, ref.typedefs)
            got_ret = canon(blk.ty, ref.typedefs)
            ret_td = {**global_td, **ref.typedefs} if ref.typedefs else global_td
            if not got_ret or got_ret == "?":
                ret_unknown += 1
            elif types_equal(want_ret, got_ret, ret_td):
                ret_right += 1
            else:
                ret_wrong += 1
                if len(ret_mismatches) < 12:
                    ret_mismatches.append((fn, cf.qual_name, want_ret, got_ret))

            # Parameter count & name check
            want_pnames = [pname for pname, _ in cf.params]
            got_pnames = parse_sig_params(blk.sig, cf.name)
            if got_pnames is None:
                param_cnt_unknown += 1
            else:
                if len(got_pnames) == len(want_pnames):
                    param_cnt_right += 1
                    param_item_total += len(want_pnames)
                    if got_pnames == want_pnames:
                        param_name_right += 1
                        param_item_name_right += len(want_pnames)
                    else:
                        param_name_wrong += 1
                        for wp, gp in zip(want_pnames, got_pnames):
                            if wp == gp:
                                param_item_name_right += 1
                        if len(param_mismatches) < 12:
                            param_mismatches.append((fn, cf.qual_name, want_pnames, got_pnames))
                else:
                    param_cnt_wrong += 1
                    if len(param_mismatches) < 12:
                        param_mismatches.append((fn, cf.qual_name, want_pnames, got_pnames))

    # 2. Struct/class fields across target files + included project headers
    hdr_sources = {f for f, _ in checked_records.keys() if f not in files}
    for (rec_file, rec_name), rec in sorted(checked_records.items()):
        got_syms, got_rec_fields = get_outline(rec_file)
        outline_fset = got_rec_fields.get(rec_name, set())
        for fld in rec.fields:
            in_outline = fld.name in outline_fset
            f_blocks: List[DescribeBlock] = []
            if not rec_name.startswith("<anon>"):
                f_blocks = ls_describe(bin_path, root, rec_file, f"{rec_name}.{fld.name}")
            field_blocks = [b for b in f_blocks if b.kind == "field"]
            if in_outline or field_blocks:
                field_found += 1
                if not field_blocks or not field_blocks[0].ty or field_blocks[0].ty == "?":
                    field_ty_unknown += 1
                else:
                    want_fty = canon(fld.ty)
                    got_fty = canon(field_blocks[0].ty)
                    if types_equal(want_fty, got_fty, global_td):
                        field_ty_right += 1
                    else:
                        field_ty_wrong += 1
                        if len(field_ty_mismatches) < 12:
                            field_ty_mismatches.append((rec_file, f"{rec_name}.{fld.name}", want_fty, got_fty))
            else:
                field_miss += 1
                if len(miss_field_samples) < 12:
                    miss_field_samples.append(f"{rec_file}:{rec_name}.{fld.name}")

    clang_tool = f"clang++ -std={args.std}" if is_cpp else "clang"
    hdr_note = f" + {len(hdr_sources)} included headers" if hdr_sources else ""
    print(f"\n=== {clang_tool} -ast-dump=json comparison ({len(files)} {lang.upper()} files{hdr_note}) ===")
    print(f"Definitions: {def_right} found, {def_miss} missing (total {def_right + def_miss})")
    bk = ", ".join(
        f"{k}={v[0]}/{v[0]+v[1]}"
        for k, v in def_by_kind.items()
        if (v[0] + v[1]) > 0
    )
    if bk:
        print(f"  By kind: {bk}")
    if miss_def_samples:
        print(f"  Sample missing defs: {', '.join(miss_def_samples)}")

    print(
        f"Struct/class fields: {field_found} found, {field_miss} missing "
        f"(total {field_found + field_miss}; {len(checked_records)} records)"
    )
    print(
        f"  Field types: {field_ty_right} right, {field_ty_wrong} wrong, "
        f"{field_ty_unknown} unknown (total {field_ty_right + field_ty_wrong + field_ty_unknown})"
    )
    if miss_field_samples:
        print(f"  Sample missing fields: {', '.join(miss_field_samples)}")
    if field_ty_mismatches:
        print("  Sample field type mismatches:")
        for rf, fk, want, got in field_ty_mismatches:
            print(f"    {rf}:{fk}: clang={want!r}  langserve={got!r}")

    fn_checked = param_cnt_right + param_cnt_wrong + param_cnt_unknown
    print(
        f"Function params (count): {param_cnt_right} right, {param_cnt_wrong} wrong, "
        f"{param_cnt_unknown} unknown (total {fn_checked})"
    )
    print(
        f"Function params (names): {param_name_right} exact funcs, {param_name_wrong} mismatch funcs "
        f"({param_item_name_right}/{param_item_total} params)"
    )
    if param_mismatches:
        print("  Sample param mismatches:")
        for pf, pk, wp, gp in param_mismatches:
            print(f"    {pf}:{pk}: clang={wp!r}  langserve={gp!r}")

    print(
        f"Function return types: {ret_right} right, {ret_wrong} wrong, "
        f"{ret_unknown} unknown (total {ret_right + ret_wrong + ret_unknown})"
    )
    if ret_mismatches:
        print("  Sample return type mismatches:")
        for rf, rk, want, got in ret_mismatches:
            print(f"    {rf}:{rk}: clang={want!r}  langserve={got!r}")

    print(f"Local variables (VarDecl in CompoundStmt): {total_local_vars} in clang AST | status: not_exposed_in_cli")


if __name__ == "__main__":
    main()
