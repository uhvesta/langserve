#!/usr/bin/env python3
"""Compare langserve C/C++/Swift definitions, fields/properties, parameters & types against clang/clang++/swiftc AST.

Usage:
    python3 tools/cfamily_compare.py <langserve-bin> <repo-root> [max-files] [--lang auto|c|cpp|swift] [--std c++17|c++20] [--files f1,f2,...] [--define NAME[=VAL]]
"""
import argparse
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple


C_SRC_EXTS = (".c",)
C_HDR_EXTS = (".h",)
CPP_SRC_EXTS = (".cc", ".cpp", ".cxx")
CPP_HDR_EXTS = (".hh", ".hpp", ".hxx", ".h")

SWIFT_EXTS = (".swift",)

TYPE_KEYWORDS = {
    "void", "char", "short", "int", "long", "float", "double",
    "signed", "unsigned", "bool", "_Bool", "const", "volatile",
    "restrict", "__restrict", "__restrict__", "struct", "union",
    "enum", "class", "typename", "auto", "register", "FAR", "NEAR",
    "z_const", "CJSON_CDECL", "CJSON_STDCALL",
}

DESCRIBE_HDR_RE = re.compile(
    r"^(function|method|constructor|destructor|struct|class|union|enum|"
    r"interface|trait|impl|variant|field|variable|constant|const|type|macro|namespace|module)\s+(\S+)\s+(.+?):(\d+):(\d+)\s*$"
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
    s = re.sub(r"\(\s+", "(", s)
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
    s = re.sub(r"\b(\d+)([uUlL]+)\b", lambda m: m.group(1) + m.group(2).lower(), s)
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


_STDINT_BASE = {
    "uint8_t": "unsigned char",
    "int8_t": "signed char",
    "uint16_t": "unsigned short",
    "int16_t": "short",
    "uint32_t": "unsigned int",
    "int32_t": "int",
    "size_t": "unsigned long",
}

_STDINT_MAPS = (
    {**_STDINT_BASE, "uint64_t": "unsigned long", "int64_t": "long"},
    {**_STDINT_BASE, "uint64_t": "unsigned long long", "int64_t": "long long"},
)

_STDINT_RE = re.compile(r"\b(" + "|".join(sorted({k for m in _STDINT_MAPS for k in m})) + r")\b")


def norm_swift_ty(s: str) -> str:
    if not s:
        return ""
    s = re.sub(r"\s+", " ", s.strip())
    s = re.sub(r"\bSwift\.", "", s)
    s = re.sub(r"\s+([?!])", r"\1", s)
    s = re.sub(r"\s*<\s*", "<", s)
    s = re.sub(r"(?<!-)\s*>", ">", s)
    s = re.sub(r"\s*->\s*", " -> ", s)
    s = re.sub(r"\[\s+", "[", s)
    s = re.sub(r"\s+\]", "]", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    s = re.sub(r"\s*,\s*", ", ", s)
    s = re.sub(r"\s*:\s*", ": ", s)
    s = re.sub(r"\s*\.\s*", ".", s)
    s = re.sub(r"\b(some|any)\s+", r"\1 ", s)
    s = re.sub(r"\)\s*throws\s*\(\s*", ") throws(", s)
    s = re.sub(r"\)\s*throws\s*->", ") throws ->", s)
    s = re.sub(r"\s+", " ", s).strip()
    if s == "()":
        return "Void"
    s = re.sub(r"->\s*\(\)\s*$", "-> Void", s)
    s = re.sub(r"([A-Za-z0-9_>\]\)])!(?=$|[\s,\)\]>])", r"\1?", s)
    return s


_CPP_TY_TOK_RE = re.compile(
    r"::|&&|\.\.\.|->|[A-Za-z_]\w*|\d+(?:[uUlLfF]+)?|'(?:\\.|[^'])*'|\"(?:\\.|[^\"])*\"|\S"
)
_CPP_IDENT_RE = re.compile(r"^[A-Za-z_]\w*$")
_CPP_VER_NS_RE = re.compile(r"^v\d+$")


def _parse_cpp_type(s: str) -> Optional[list]:
    toks = _CPP_TY_TOK_RE.findall(s)
    if not toks:
        return None
    n = len(toks)

    def parse_seq(pos: int, stops: Set[str]) -> Tuple[Optional[list], int]:
        items: list = []
        while pos < n and toks[pos] not in stops:
            tk = toks[pos]
            if tk == "::" and pos + 1 < n and _CPP_IDENT_RE.match(toks[pos + 1]):
                pos += 1
                tk = toks[pos]
            if _CPP_IDENT_RE.match(tk):
                segs = []
                while True:
                    ident = toks[pos]
                    pos += 1
                    targs = None
                    if pos < n and toks[pos] == "<":
                        saved = pos
                        parsed_args, after_ang = parse_angle(pos + 1)
                        if parsed_args is not None:
                            targs = parsed_args
                            pos = after_ang
                        else:
                            pos = saved
                    segs.append((ident, targs))
                    if pos + 1 < n and toks[pos] == "::" and _CPP_IDENT_RE.match(toks[pos + 1]):
                        pos += 1
                    else:
                        break
                items.append(("QNAME", segs))
            elif tk in ("(", "["):
                close = ")" if tk == "(" else "]"
                grp_args, pos = parse_delim(pos + 1, close)
                if grp_args is None:
                    return None, pos
                items.append(("GROUP", tk, grp_args))
            elif tk in (")", "]", ">"):
                return None, pos
            elif tk in ("*", "&", "&&", "...", "->", "::"):
                items.append(("OP", tk))
                pos += 1
            else:
                items.append(("ATOM", tk))
                pos += 1
        return items, pos

    def parse_angle(pos: int) -> Tuple[Optional[list], int]:
        args: list = []
        while True:
            arg, pos = parse_seq(pos, {",", ">"})
            if arg is None or pos >= n:
                return None, pos
            args.append(arg)
            if toks[pos] == ">":
                return args, pos + 1
            if toks[pos] == ",":
                pos += 1
            else:
                return None, pos

    def parse_delim(pos: int, close: str) -> Tuple[Optional[list], int]:
        args: list = []
        while True:
            arg, pos = parse_seq(pos, {",", close})
            if arg is None or pos >= n:
                return None, pos
            if arg or args or toks[pos] == ",":
                args.append(arg)
            if toks[pos] == close:
                return args, pos + 1
            pos += 1

    res, end_pos = parse_seq(0, set())
    if res is None or end_pos != n:
        return None
    return res


def _qname_segs_equiv(segs_a: list, segs_b: list) -> bool:
    def strip_ver(segs: list) -> list:
        if len(segs) <= 1:
            return segs
        out = [sg for sg in segs[:-1] if not (sg[1] is None and _CPP_VER_NS_RE.match(sg[0]))]
        out.append(segs[-1])
        return out

    sa = strip_ver(segs_a)
    sb = strip_ver(segs_b)
    if not sa or not sb:
        return False
    if sa[-1][0] in ("auto", "?") or sb[-1][0] in ("auto", "?"):
        return False
    if len(sa) < len(sb):
        sa, sb = sb, sa
    tail = sa[-len(sb) :]
    for (id_a, ta_a), (id_b, ta_b) in zip(tail, sb):
        if id_a != id_b:
            return False
        if (ta_a is None) != (ta_b is None):
            return False
        if ta_a is not None:
            if len(ta_a) != len(ta_b):
                return False
            for arg_a, arg_b in zip(ta_a, ta_b):
                if not _cpp_items_equiv(arg_a, arg_b):
                    return False
    return True


def _cpp_items_equiv(a_items: list, b_items: list) -> bool:
    if len(a_items) != len(b_items):
        return False
    for it_a, it_b in zip(a_items, b_items):
        if it_a[0] != it_b[0]:
            return False
        kind = it_a[0]
        if kind == "QNAME":
            if not _qname_segs_equiv(it_a[1], it_b[1]):
                return False
        elif kind == "GROUP":
            if it_a[1] != it_b[1] or len(it_a[2]) != len(it_b[2]):
                return False
            for ga, gb in zip(it_a[2], it_b[2]):
                if not _cpp_items_equiv(ga, gb):
                    return False
        else:
            if it_a != it_b:
                return False
    return True


def _cpp_types_ns_equiv(want_n: str, got_n: str) -> bool:
    if "::" not in want_n and "::" not in got_n:
        return False
    pa = _parse_cpp_type(want_n)
    pb = _parse_cpp_type(got_n)
    if pa is None or pb is None:
        return False
    return _cpp_items_equiv(pa, pb)


def types_equal(want: str, got: str, typedef_map: Dict[str, str], lang: str = "c") -> bool:
    if lang == "swift":
        want_n = norm_swift_ty(want)
        got_n = norm_swift_ty(got)
        return want_n == got_n

    want_n = norm_ty(want)
    got_n = norm_ty(got)
    if got_n == want_n:
        return True
    if not want_n or not got_n or want_n in ("auto", "?") or got_n in ("auto", "?"):
        return False
    if typedef_map and (re.search(r"\(\*+\)", want_n) or re.search(r"\(\*+\)", got_n)):
        w_exp = expand_typedefs(want_n, typedef_map)
        g_exp = expand_typedefs(got_n, typedef_map)
        if w_exp == g_exp:
            return True
    else:
        w_exp = want_n
        g_exp = got_n

    if _cpp_types_ns_equiv(w_exp, g_exp):
        return True

    if _STDINT_RE.search(w_exp) or _STDINT_RE.search(g_exp):
        for m in _STDINT_MAPS:
            w2 = norm_ty(_STDINT_RE.sub(lambda mo: m[mo.group(1)], w_exp))
            g2 = norm_ty(_STDINT_RE.sub(lambda mo: m[mo.group(1)], g_exp))
            if w2 == g2:
                return True
            if _cpp_types_ns_equiv(w2, g2):
                return True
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
    depth_brace = 0
    in_str = False
    escaped = False
    prev = ""
    for ch in param_str:
        if in_str:
            cur.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_str = False
            prev = ch
            continue
        if ch == '"':
            in_str = True
        elif ch == "(":
            depth_paren += 1
        elif ch == ")":
            depth_paren = max(0, depth_paren - 1)
        elif ch == "<":
            depth_angle += 1
        elif ch == ">" and prev != "-":
            depth_angle = max(0, depth_angle - 1)
        elif ch == "[":
            depth_bracket += 1
        elif ch == "]":
            depth_bracket = max(0, depth_bracket - 1)
        elif ch == "{":
            depth_brace += 1
        elif ch == "}":
            depth_brace = max(0, depth_brace - 1)
        elif (
            ch == ","
            and depth_paren == 0
            and depth_angle == 0
            and depth_bracket == 0
            and depth_brace == 0
        ):
            parts.append("".join(cur).strip())
            cur = []
            prev = ch
            continue
        cur.append(ch)
        prev = ch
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
        if not m and bare.startswith("operator"):
            if bare == "operator()":
                m = re.search(r"\boperator\s*\(\s*\)\s*\(", s)
            elif bare.startswith('operator""'):
                m = re.search(rf'\boperator\s*""\s*{re.escape(bare[10:])}\s*\(', s)
            else:
                m = re.search(rf"\boperator\s*{re.escape(bare[8:].strip())}\s*\(", s)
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
        if ret == "auto" and "->" in qt:
            pd = 0
            for idx_c, ch_c in enumerate(qt):
                if ch_c == "(":
                    pd += 1
                elif ch_c == ")":
                    pd -= 1
                    if pd == 0:
                        tail = qt[idx_c + 1 :]
                        tm = re.search(r"->\s*(.+?)(?:\s+(?:noexcept\b|throw\b|override\b|final\b).*)?$", tail)
                        if tm:
                            ret = tm.group(1).strip()
                        break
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


_SWIFT_DECL_PREFIX_RE = re.compile(
    r"^(?:@[A-Za-z_]\w*(?:\([^)]*\))?\s*|"
    r"(?:public|private|internal|fileprivate|open|package|static|class|final|override|"
    r"mutating|nonmutating|weak|unowned(?:\([^)]*\))?|lazy|required|convenience|"
    r"indirect|nonisolated|isolated|distributed|consuming|borrowing|async|reasync|"
    r"prefix|postfix|infix|optional|dynamic)\s+)*"
)


def _strip_swift_prefixes(decl: str) -> str:
    return _SWIFT_DECL_PREFIX_RE.sub("", decl.strip(), count=1).strip()


_CPP_OPERATOR_RE = re.compile(
    r'\boperator\s*(?:'
    r'""\s*([A-Za-z_]\w*)'
    r'|(new\s*\[\s*\]|delete\s*\[\s*\]|(?:new|delete|co_await)\b)'
    r'|(<<=|>>=|<=>|->\*|<<|>>|==|!=|<=|>=|&&|\|\||\+\+|--|->|\+=|-=|\*=|/=|%=|&=|\|=|\^=|\(\s*\)|\[\s*\]|[+\-*/%^&|~!=<>,])'
    r')'
)


def _extract_cpp_operator(decl: str) -> Optional[str]:
    m = _CPP_OPERATOR_RE.search(decl)
    if not m:
        return None
    dp = db = dc = da = 0
    in_str = False
    in_chr = False
    esc = False
    for ch in decl[: m.start()]:
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if in_chr:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == "'":
                in_chr = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "'":
            in_chr = True
        elif ch == "(":
            dp += 1
        elif ch == ")":
            dp = max(0, dp - 1)
        elif ch == "[":
            db += 1
        elif ch == "]":
            db = max(0, db - 1)
        elif ch == "{":
            dc += 1
        elif ch == "}":
            dc = max(0, dc - 1)
        elif ch == "<" and dp == 0 and db == 0 and dc == 0:
            da += 1
        elif ch == ">" and dp == 0 and db == 0 and dc == 0 and da > 0:
            da -= 1
        elif ch in ("=", ";") and dp == 0 and db == 0 and dc == 0 and da == 0:
            return None
    if dp != 0 or db != 0 or dc != 0:
        return None
    if m.group(1):
        return f'operator""{m.group(1)}'
    if m.group(2):
        kw = re.sub(r"\s+", "", m.group(2))
        return f"operator {kw}"
    sym = re.sub(r"\s+", "", m.group(3))
    return f"operator{sym}"


def _extract_decl_ident(decl: str, is_field: bool = False, is_swift: bool = False) -> Optional[str]:
    if decl.startswith("#define "):
        m = re.match(r"#define\s+([A-Za-z_]\w*)", decl)
        return m.group(1) if m else None
    if is_swift:
        s = _strip_swift_prefixes(decl)
        m_init = re.match(r"^(init|deinit|subscript)\b", s)
        if m_init:
            return m_init.group(1)
        m_kw = re.match(r"^(?:func|let|var|typealias|associatedtype|case)\s+`?([A-Za-z_]\w*)`?", s)
        if m_kw:
            return m_kw.group(1)
        m_op = re.match(r"^func\s+([/=+\-!*\%<>&|^~?.]+)(?=\s*[(<])", s)
        if m_op:
            return m_op.group(1)
        m_op2 = re.match(r"^func\s+([^\s(`\"]+?)(?=\s*[(<])", s)
        if m_op2:
            return m_op2.group(1)
    decl = re.sub(r"\bOF\s*\(\(", "(", decl)
    fp_pat = r"^[^(]*\(\s*(?:[A-Za-z_]\w*\s+)?\*+\s*([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?\s*\)\s*\("
    fp = re.match(fp_pat, decl)
    if fp:
        return fp.group(1)
    decl = _strip_wrapper_macros(decl)
    fp = re.match(fp_pat, decl)
    if fp:
        return fp.group(1)
    if not is_field and not is_swift:
        op_name = _extract_cpp_operator(decl)
        if op_name:
            return op_name
    if is_field or is_swift:
        # Bitfields / Swift annotations use single `:`; avoid splitting `::`
        head = re.split(r"[\(\[=;\{<]|(?<!:):(?!:)", decl, maxsplit=1)[0].strip()
    else:
        head = re.split(r"[\(\[=;\{]", decl, maxsplit=1)[0].strip()
    ids = re.findall(r"[A-Za-z_]\w*", head)
    return ids[-1] if ids else None


def _has_top_level_paren_before_eq(decl: str) -> bool:
    dp = da = db = 0
    for ch in decl:
        if ch == "<":
            da += 1
        elif ch == ">" and da > 0:
            da -= 1
        elif ch == "[":
            db += 1
        elif ch == "]" and db > 0:
            db -= 1
        elif ch == "=" and dp == 0 and da == 0 and db == 0:
            return False
        elif ch == ":" and dp == 0 and da == 0 and db == 0:
            return False
        elif ch == "(":
            return True
    return False


def ls_outline(bin_path: str, root: str, rel_file: str, is_swift: bool = False) -> Tuple[Dict[str, str], Dict[str, Set[str]]]:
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

        # Check if this line opens a record/class/union/enum/namespace/protocol/actor/extension scope
        rec_pat = (
            r"\b(struct|class|union|protocol|actor|extension)\s+([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*)\b"
            if is_swift
            else r"\b(struct|class|union)\s+([A-Za-z_]\w*)\b"
        )
        rec_m = re.search(rec_pat, decl)
        enum_m = re.search(r"\benum(?:\s+class)?\s+([A-Za-z_]\w*)\b", decl)
        ns_m = re.match(r"^namespace\s+([A-Za-z_]\w*)\b", decl)
        swift_non_type_decl = False
        if is_swift:
            s_clean = _strip_swift_prefixes(decl)
            if re.match(r"^(?:let|var|typealias|associatedtype|case)\b", s_clean):
                is_func_sig = False
                swift_non_type_decl = True
            elif re.match(r"^(?:func|init|deinit|subscript)\b", s_clean):
                is_func_sig = True
                swift_non_type_decl = True
            else:
                is_func_sig = _has_top_level_paren_before_eq(decl)
        else:
            is_func_sig = "(" in decl and not re.match(r"^[^(]*\(\s*(?:[A-Za-z_]\w*\s+)?\*+[^)]*\)\s*\(", decl)

        if ns_m:
            stack.append((indent, "namespace", ns_m.group(1)))
            syms[ns_m.group(1)] = "sym"
            continue

        if rec_m and not is_func_sig and not swift_non_type_decl and "*" not in decl.split(rec_m.group(2), 1)[0]:
            # Careful: `struct cJSON *next` inside a struct is a field, not a new record!
            # Only treat as record header if `struct X` is not followed by `*` or a field name
            after = decl[rec_m.end() :].strip()
            valid_after = (":", "<", "{", "final", "where") if is_swift else (":", "final", "{")
            if not after or after.startswith(valid_after):
                rname = rec_m.group(2)
                syms[rname] = "sym"
                if stack and stack[-1][1] == "record":
                    syms[f"{stack[-1][2]}.{rname}"] = "sym"
                record_fields.setdefault(rname, set())
                stack.append((indent, "record", rname))
                continue

        if enum_m and not is_func_sig and not swift_non_type_decl:
            after = decl[enum_m.end() :].strip()
            valid_enum_after = (":", "<", "{", "where") if is_swift else (":", "{")
            if not after or after.startswith(valid_enum_after):
                ename = enum_m.group(1)
                syms[ename] = "sym"
                if stack and stack[-1][1] in ("record", "enum"):
                    syms[f"{stack[-1][2]}.{ename}"] = "sym"
                record_fields.setdefault(ename, set())
                stack.append((indent, "enum", ename))
                continue

        in_record = stack[-1][1] == "record" if stack else False
        in_enum = stack[-1][1] == "enum" if stack else False

        if in_record:
            if not is_func_sig:
                fname = _extract_decl_ident(decl, is_field=True, is_swift=is_swift)
                if fname:
                    record_fields[stack[-1][2]].add(fname)
                    syms[f"{stack[-1][2]}.{fname}"] = "field"
                    if is_swift:
                        syms[fname] = syms.get(fname, "field")
            else:
                mname = _extract_decl_ident(decl, is_field=False, is_swift=is_swift)
                if mname:
                    syms[mname] = "sym"
                    syms[f"{stack[-1][2]}.{mname}"] = "sym"
            continue

        if in_enum:
            if is_swift and is_func_sig:
                mname = _extract_decl_ident(decl, is_field=False, is_swift=True)
                if mname:
                    syms[mname] = "sym"
                    syms[f"{stack[-1][2]}.{mname}"] = "sym"
            elif is_swift and re.match(r"^(?:let|var|typealias)\b", _strip_swift_prefixes(decl)):
                fname = _extract_decl_ident(decl, is_field=True, is_swift=True)
                if fname:
                    record_fields[stack[-1][2]].add(fname)
                    syms[f"{stack[-1][2]}.{fname}"] = "field"
                    syms[fname] = syms.get(fname, "field")
            else:
                ename = _extract_decl_ident(decl, is_field=True, is_swift=is_swift)
                if ename:
                    syms[ename] = "enum_val"
                    if is_swift:
                        syms[f"{stack[-1][2]}.{ename}"] = "enum_val"
            continue

        ident = _extract_decl_ident(decl, is_field=False, is_swift=is_swift)
        if ident:
            syms[ident] = "sym"
            # Also record Class::method if present
            qm = re.search(r"\b([A-Za-z_]\w*::[A-Za-z_]\w*)\s*\(", decl)
            if qm:
                syms[qm.group(1)] = "sym"
            elif not is_swift and ident.startswith("operator"):
                qm_op = re.search(r"\b([A-Za-z_]\w*)::\s*operator\b", decl)
                if qm_op:
                    syms[f"{qm_op.group(1)}::{ident}"] = "sym"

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


def _parse_describe_output(stdout: str, lang: str) -> Tuple[List[DescribeBlock], bool]:
    blocks: List[DescribeBlock] = []
    cur: Optional[DescribeBlock] = None
    in_sig = False
    in_ty = False
    sig_lines: List[str] = []
    ty_lines: List[str] = []
    truncated = False

    def finish():
        nonlocal cur, in_sig, in_ty, sig_lines, ty_lines
        if cur is not None:
            cur.sig = re.sub(r"\s+", " ", " ".join(sig_lines)).strip()
            if ty_lines:
                raw_t = re.sub(r"\s+", " ", " ".join(ty_lines)).strip()
                cur.ty = norm_swift_ty(raw_t) if lang == "swift" else norm_ty(raw_t)
            blocks.append(cur)
        cur = None
        in_sig = False
        in_ty = False
        sig_lines = []
        ty_lines = []

    for line in stdout.splitlines():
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
            in_ty = False
            sig_lines = []
            ty_lines = []
            continue
        if cur is None:
            continue
        if line.startswith("type: "):
            ty_lines = [line[6:].strip()]
            in_sig = False
            in_ty = True
        elif line.startswith(("doc:", "noexcept", "throws:")):
            in_sig = False
            in_ty = False
        elif re.match(r"^\(\d+ more declarations share the name", line.strip()):
            truncated = True
            in_sig = False
            in_ty = False
        elif not line.strip():
            in_sig = False
            in_ty = False
        elif in_ty:
            ty_lines.append(line.strip())
        elif in_sig:
            sig_lines.append(line.strip())
    finish()
    return blocks, truncated


def ls_describe(bin_path: str, root: str, rel_file: str, symbol: str, lang: str = "c") -> List[DescribeBlock]:
    env = dict(os.environ, LANGSERVE_NO_CACHE="1")
    p = subprocess.run(
        [bin_path, "--root", root, "ask", "describe", f"symbol={symbol}", f"file={rel_file}"],
        capture_output=True,
        text=True,
        env=env,
    )
    if p.returncode != 0 or not p.stdout.strip():
        return []
    blocks, truncated = _parse_describe_output(p.stdout, lang)
    if truncated:
        sp = subprocess.run(
            [bin_path, "--root", root, "ask", "search_symbols", f"query={symbol}", f"path={rel_file}", "limit=200"],
            capture_output=True,
            text=True,
            env=env,
        )
        if sp.returncode == 0 and sp.stdout.strip():
            seen_lines = {b.line for b in blocks}
            norm_rel = os.path.normpath(rel_file)
            is_qual = ("." in symbol) or ("::" in symbol)
            for sline in sp.stdout.splitlines():
                sm = re.match(r"^\S+\s+(\S+)\s+(.+?):(\d+):(\d+):", sline.strip())
                if not sm:
                    continue
                sym_name, mfile, ln_s, col_s = sm.group(1), sm.group(2), sm.group(3), sm.group(4)
                if os.path.normpath(mfile) != norm_rel:
                    continue
                if is_qual:
                    if sym_name != symbol:
                        continue
                else:
                    if sym_name.split(".")[-1].split("::")[-1] != symbol:
                        continue
                ln = int(ln_s)
                if ln in seen_lines:
                    continue
                seen_lines.add(ln)
                lp = subprocess.run(
                    [bin_path, "--root", root, "ask", "describe", f"file={rel_file}", f"line={ln}", f"column={col_s}"],
                    capture_output=True,
                    text=True,
                    env=env,
                )
                if lp.returncode == 0 and lp.stdout.strip():
                    extra, _ = _parse_describe_output(lp.stdout, lang)
                    blocks.extend(extra)
    return blocks


def detect_lang(root: str, explicit_files: List[str], requested: str) -> str:
    if requested != "auto":
        return requested
    if explicit_files:
        if all(f.strip().endswith(".swift") for f in explicit_files if f.strip()):
            return "swift"
        for f in explicit_files:
            if f.endswith((".cc", ".cpp", ".cxx", ".hh", ".hpp", ".hxx")):
                return "cpp"
        return "c"
    has_c = False
    has_swift = False
    for d in (root, os.path.join(root, "src"), os.path.join(root, "include")):
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            if fn.endswith((".cc", ".cpp", ".cxx", ".hh", ".hpp", ".hxx")):
                return "cpp"
            if fn.endswith((".c", ".h")):
                has_c = True
            if fn.endswith(".swift"):
                has_swift = True
    if has_c:
        return "c"
    if has_swift:
        return "swift"
    # Check recursively for .swift files (e.g. Sources/ArgumentParser subdirectories)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".build", ".git", "DerivedData", "Pods")]
        if any(fn.endswith(".swift") for fn in filenames):
            return "swift"
    return "c"


def discover_files(root: str, lang: str, explicit_files: List[str], limit: Optional[int]) -> List[str]:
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

    if lang == "swift":
        in_tests = os.path.basename(os.path.realpath(root)) == "Tests" or "/Tests/" in os.path.realpath(root)
        found_sw: List[str] = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(
                d for d in dirnames
                if d not in (".build", ".git", "DerivedData", "Pods")
                and (in_tests or d != "Tests")
            )
            for f in sorted(filenames):
                if f.endswith(".swift") and f != "Package.swift":
                    rel = os.path.relpath(os.path.join(dirpath, f), root)
                    found_sw.append(rel)
        found_sw.sort()
        if limit is not None and limit > 0:
            found_sw = found_sw[:limit]
        return found_sw

    exts = CPP_SRC_EXTS if lang == "cpp" else C_SRC_EXTS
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
    if first_file.endswith(".swift"):
        for pat in (
            r"\b(?:protocol|struct|class|enum|actor)\s+([A-Za-z_]\w*)",
            r"\bfunc\s+([A-Za-z_]\w*)",
            r"\bextension\s+([A-Za-z_]\w*)",
            r"\b(?:let|var|typealias)\s+([A-Za-z_]\w*)",
        ):
            m = re.search(pat, src)
            if m:
                return m.group(1)
        return os.path.splitext(os.path.basename(first_file))[0]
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


def _strip_swift_param_attrs(head: str) -> str:
    s = head.strip()
    while s.startswith("@"):
        m = re.match(r"^@[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*\s*", s)
        if not m:
            break
        pos = m.end()
        if pos < len(s) and s[pos] == "(":
            dp = 0
            in_str = False
            escaped = False
            while pos < len(s):
                ch = s[pos]
                if in_str:
                    if escaped:
                        escaped = False
                    elif ch == "\\":
                        escaped = True
                    elif ch == '"':
                        in_str = False
                elif ch == '"':
                    in_str = True
                elif ch == "(":
                    dp += 1
                elif ch == ")":
                    dp -= 1
                    if dp == 0:
                        pos += 1
                        break
                pos += 1
        s = s[pos:].strip()
    return s


def parse_swift_sig_params(sig: str, func_name: str) -> Optional[List[str]]:
    """Extract Swift parameter label/name strings from a langserve describe signature."""
    s = re.sub(r"\s+", " ", sig).strip()
    if not s or "(" not in s:
        return None
    idx = -1
    bare = func_name.split(".")[-1] if func_name else ""
    is_operator = bool(bare and bare != "init" and not re.match(r"^[A-Za-z_]\w*$", bare))
    if bare == "init":
        m = re.search(r"\binit[?!]?\s*(?=[<(])", s)
    elif bare:
        if is_operator:
            m = re.search(rf"\bfunc\s+{re.escape(bare)}(?=\s*[(<])\s*", s)
        else:
            m = re.search(rf"\bfunc\s+{re.escape(bare)}\b\s*", s)
    else:
        m = None
    if m:
        pos = m.end()
        if pos < len(s) and s[pos] == "<":
            da = 0
            while pos < len(s):
                if s[pos] == "<":
                    da += 1
                elif s[pos] == ">" and (pos == 0 or s[pos - 1] != "-"):
                    da -= 1
                    if da == 0:
                        pos += 1
                        break
                pos += 1
            while pos < len(s) and s[pos] == " ":
                pos += 1
        if pos < len(s) and s[pos] == "(":
            idx = pos
    if idx < 0:
        idx = s.find("(")
    if idx < 0:
        return None
    depth = 0
    end_idx = -1
    in_str = False
    escaped = False
    for i in range(idx, len(s)):
        ch = s[i]
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                end_idx = i
                break
    if end_idx < 0:
        return None
    inner = s[idx + 1 : end_idx].strip()
    if not inner:
        return []
    params: List[str] = []
    for raw_p in split_top_level_args(inner):
        p = raw_p.strip()
        if not p:
            continue
        # Strip top-level `= default`
        dp = da = db = dc = 0
        eq_pos = -1
        in_str = False
        escaped = False
        for i, ch in enumerate(p):
            if in_str:
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "(":
                dp += 1
            elif ch == ")":
                dp = max(0, dp - 1)
            elif ch == "<":
                da += 1
            elif ch == ">" and (i == 0 or p[i - 1] != "-"):
                da = max(0, da - 1)
            elif ch == "[":
                db += 1
            elif ch == "]":
                db = max(0, db - 1)
            elif ch == "{":
                dc += 1
            elif ch == "}":
                dc = max(0, dc - 1)
            elif ch == "=" and dp == 0 and da == 0 and db == 0 and dc == 0:
                eq_pos = i
                break
        if eq_pos >= 0:
            p = p[:eq_pos].strip()
        # Find top-level `:` separating label(s) from parameter type
        dp = da = db = dc = 0
        colon_pos = -1
        in_str = False
        escaped = False
        for i, ch in enumerate(p):
            if in_str:
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "(":
                dp += 1
            elif ch == ")":
                dp = max(0, dp - 1)
            elif ch == "<":
                da += 1
            elif ch == ">" and (i == 0 or p[i - 1] != "-"):
                da = max(0, da - 1)
            elif ch == "[":
                db += 1
            elif ch == "]":
                db = max(0, db - 1)
            elif ch == "{":
                dc += 1
            elif ch == "}":
                dc = max(0, dc - 1)
            elif ch == ":" and dp == 0 and da == 0 and db == 0 and dc == 0:
                colon_pos = i
                break
        head = _strip_swift_param_attrs(p[:colon_pos].strip() if colon_pos >= 0 else p)
        toks = re.findall(r"[A-Za-z_]\w*", head)
        if len(toks) >= 2:
            ext, internal = toks[-2], toks[-1]
            params.append(internal if ext == internal else f"{ext} {internal}")
        elif len(toks) == 1:
            if is_operator and toks[0] != "_":
                params.append(f"_ {toks[0]}")
            else:
                params.append(toks[0])
        else:
            params.append("")
    return params


_SWIFT_SEXPR_TOK_RE = re.compile(
    r"\(|\)"
    r"|([A-Za-z_][A-Za-z0-9_]*)=(\"(?:[^\"\\]*(?:\\.[^\"\\]*)*)\"|\[[^\]\n]*\]|\(|[^\s()\"\[\]]*)"
    r"|\"([^\"\\]*(?:\\.[^\"\\]*)*)\""
    r"|\[[^\]\n]*\]"
    r"|[^\s()\"\[\]]+"
)


def parse_swift_ast_sexprs(text: str, target_paths: Optional[Set[str]] = None) -> List[list]:
    """Balanced-parenthesis S-expression parser for `swiftc -dump-ast` output."""
    chunks = re.split(r"(?=^\(source_file\s)", text, flags=re.M)
    roots: List[list] = []
    for chunk in chunks:
        if not chunk.startswith("(source_file"):
            continue
        if target_paths is not None:
            m_sf = re.match(r'^\(source_file\s+"([^"]+)"', chunk)
            if m_sf and os.path.realpath(m_sf.group(1)) not in target_paths:
                continue
        stack: List[list] = []
        chunk_roots: List[list] = []
        for m in _SWIFT_SEXPR_TOK_RE.finditer(chunk):
            s = m.group(0)
            if s == "(":
                node: list = []
                if stack:
                    stack[-1].append(node)
                else:
                    chunk_roots.append(node)
                stack.append(node)
            elif s == ")":
                if stack:
                    stack.pop()
            elif not stack:
                continue
            elif m.group(1) is not None:
                k = m.group(1)
                v = m.group(2)
                if v == "(":
                    stack[-1].append(("K_OPEN", k))
                    node = []
                    stack[-1].append(node)
                    stack.append(node)
                else:
                    if len(v) >= 2 and v[0] == '"' and v[-1] == '"':
                        v = v[1:-1]
                    stack[-1].append(("KV", k, v))
            elif m.group(3) is not None:
                stack[-1].append(("STR", m.group(3)))
            else:
                stack[-1].append(("ATOM", s))
        roots.extend(chunk_roots)
    return roots


def _sw_tag(node: list) -> str:
    if node and isinstance(node[0], tuple) and node[0][0] == "ATOM":
        return node[0][1]
    return ""


def _sw_has_atom(node: list, atom: str) -> bool:
    return any(isinstance(x, tuple) and x[0] == "ATOM" and x[1] == atom for x in node[1:])


def _sw_strs(node: list) -> List[str]:
    return [x[1] for x in node[1:] if isinstance(x, tuple) and x[0] == "STR"]


def _sw_kv(node: list, key: str) -> Optional[str]:
    for x in node[1:]:
        if isinstance(x, tuple) and x[0] == "KV" and x[1] == key:
            return x[2]
    return None


def _sw_children(node: list) -> List[list]:
    return [x for x in node[1:] if isinstance(x, list)]


def _sw_line(node: list) -> int:
    rng = _sw_kv(node, "range")
    if rng:
        m = re.search(r":(\d+):(\d+)\s*-", rng)
        if m:
            return int(m.group(1))
    loc = _sw_kv(node, "location")
    if loc:
        m = re.search(r":(\d+):(\d+)$", loc)
        if m:
            return int(m.group(1))
    return 0


def _sw_strip_fn_layer(s: str) -> Optional[str]:
    s = s.strip()
    if not s.startswith("("):
        return None
    depth = 0
    end = -1
    for i, ch in enumerate(s):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                end = i
                break
    if end < 0:
        return None
    rest = s[end + 1 :].strip()
    # Skip effects (`async`, `throws`, `throws(...)`, `rethrows`) at top level before `->`
    dp = da = 0
    for i in range(len(rest) - 1):
        ch = rest[i]
        if ch == "(":
            dp += 1
        elif ch == ")":
            dp = max(0, dp - 1)
        elif ch == "<":
            da += 1
        elif ch == ">" and not (i > 0 and rest[i - 1] == "-"):
            da = max(0, da - 1)
        if ch == "-" and rest[i + 1] == ">" and dp == 0 and da == 0:
            return rest[i + 2 :].strip()
    return None


def _sw_ret_from_interface_type(ity: str, has_self: bool) -> str:
    s = ity.strip()
    if not s:
        return ""
    # Strip generic `<...>` prefix
    if s.startswith("<"):
        da = 0
        for i, ch in enumerate(s):
            if ch == "<":
                da += 1
            elif ch == ">" and not (i > 0 and s[i - 1] == "-"):
                da -= 1
                if da == 0:
                    s = s[i + 1 :].strip()
                    break
    if has_self:
        s1 = _sw_strip_fn_layer(s)
        if s1 is None:
            return ""
        s = s1
    s2 = _sw_strip_fn_layer(s)
    return norm_swift_ty(s2) if s2 is not None else ""


def _find_swiftc() -> Optional[str]:
    sc = shutil.which("swiftc")
    if sc:
        return sc
    for cand in (
        os.path.expanduser("~/.toolchains/swift/usr/bin/swiftc"),
        "/home/antigravity/.toolchains/swift/usr/bin/swiftc",
    ):
        if os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    return None


def _collect_swift_dir_files(d: str) -> List[str]:
    in_tests = os.path.basename(os.path.realpath(d)) == "Tests" or "/Tests/" in os.path.realpath(d)
    out: List[str] = []
    for dirpath, dirnames, filenames in os.walk(d):
        dirnames[:] = sorted(
            sub for sub in dirnames
            if sub not in (".build", ".git", "DerivedData", "Pods")
            and (in_tests or sub != "Tests")
        )
        for fn in sorted(filenames):
            if fn.endswith(".swift") and fn != "Package.swift":
                out.append(os.path.join(dirpath, fn))
    out.sort()
    return out


def _extract_swift_ast_tree(sf_node: list) -> ClangFileData:
    data = ClangFileData()
    func_seen: Set[Tuple[str, int, Tuple[str, ...]]] = set()

    def count_locals(node: list):
        tag = _sw_tag(node)
        if tag == "var_decl" and not _sw_has_atom(node, "implicit"):
            strs = _sw_strs(node)
            vname = strs[0] if strs else ""
            if vname and not vname.startswith("$") and vname != "_":
                data.local_vars += 1
        for ch in _sw_children(node):
            count_locals(ch)

    def walk_decl(node: list, type_stack: List[str], cur_rec: Optional[ClangRecord]):
        tag = _sw_tag(node)
        if not tag:
            return
        if tag in ("brace_stmt", "accessor_decl", "pattern_binding_decl"):
            if tag == "brace_stmt":
                count_locals(node)
                return
            for ch in _sw_children(node):
                if tag == "accessor_decl" and _sw_tag(ch) == "brace_stmt":
                    count_locals(ch)
                elif tag == "pattern_binding_decl":
                    walk_decl(ch, type_stack, cur_rec)
            return

        if _sw_has_atom(node, "implicit"):
            return

        strs = _sw_strs(node)
        line = _sw_line(node)

        if tag in ("protocol", "struct_decl", "class_decl", "enum_decl", "actor_decl", "extension_decl"):
            tname = strs[0] if strs else ""
            if not tname or tname == "_":
                return
            kind_map = {
                "protocol": "protocol",
                "struct_decl": "struct",
                "class_decl": "class",
                "enum_decl": "enum",
                "actor_decl": "actor",
                "extension_decl": "extension",
            }
            tkind = kind_map[tag]
            qual_tname = ".".join([*type_stack, tname]) if (type_stack and tag != "extension_decl") else tname
            data.top_defs.append((tkind, tname, "", "", line))
            rec = ClangRecord(name=qual_tname, kind=tkind, line=line, fields=[])
            data.records.append(rec)
            for ch in _sw_children(node):
                walk_decl(ch, [*type_stack, tname] if tag != "extension_decl" else [tname], rec)
            return

        if tag in ("typealias", "associated_type_decl"):
            aname = strs[0] if strs else ""
            if not aname:
                return
            raw_t = _sw_kv(node, "type") or _sw_kv(node, "default") or ""
            if raw_t == "<null>":
                raw_t = ""
            nty = norm_swift_ty(raw_t)
            dkind = "associatedtype" if tag == "associated_type_decl" else "typedef"
            if not type_stack and nty and nty != aname:
                data.typedefs[aname] = nty
            data.top_defs.append((dkind, aname, nty, raw_t, line))
            return

        if tag == "var_decl":
            vname = strs[0] if strs else ""
            if not vname or vname.startswith("$") or vname == "_":
                return
            # Skip `_`-prefixed synthesized storage if marked with property wrapper / lazy storage attrs
            if vname.startswith("_") and any(_sw_tag(ch) == "lazy_storage_property" for ch in _sw_children(node)):
                return
            ity = _sw_kv(node, "interface_type") or ""
            nty = norm_swift_ty(ity)
            if cur_rec is not None:
                cur_rec.fields.append(ClangField(vname, nty, ity, line))
            else:
                data.top_defs.append(("var", vname, nty, ity, line))
            for ch in _sw_children(node):
                if _sw_tag(ch) == "accessor_decl":
                    for sub in _sw_children(ch):
                        if _sw_tag(sub) == "brace_stmt":
                            count_locals(sub)
            return

        if tag in ("func_decl", "constructor_decl"):
            raw_name = strs[0] if strs else ""
            if not raw_name:
                return
            bare_name = "init" if tag == "constructor_decl" else raw_name.split("(", 1)[0]
            if not bare_name:
                return
            children = _sw_children(node)
            has_self = any(
                _sw_tag(ch) == "parameter" and _sw_strs(ch) == ["self"]
                for ch in children
            )
            params: List[Tuple[str, str]] = []
            for ch in children:
                if _sw_tag(ch) == "parameter_list":
                    for pnode in _sw_children(ch):
                        if _sw_tag(pnode) != "parameter":
                            continue
                        pstrs = _sw_strs(pnode)
                        internal_name = pstrs[0] if pstrs else ""
                        if internal_name == "self":
                            continue
                        api_name = _sw_kv(pnode, "apiName")
                        if api_name and internal_name:
                            pname = internal_name if api_name == internal_name else f"{api_name} {internal_name}"
                        elif api_name:
                            pname = f"{api_name} _"
                        elif internal_name:
                            pname = f"_ {internal_name}"
                        else:
                            pname = "_"
                        pty = norm_swift_ty(_sw_kv(pnode, "interface_type") or "")
                        params.append((pname, pty))
                    break
            res_attr = _sw_kv(node, "result")
            ity = _sw_kv(node, "interface_type") or ""
            if res_attr is not None and res_attr != "<null>":
                raw_ret = res_attr
                ret_ty = norm_swift_ty(res_attr)
            else:
                ret_ty = _sw_ret_from_interface_type(ity, has_self=has_self)
                raw_ret = ret_ty
            qual_name = ".".join([*type_stack, bare_name]) if type_stack else bare_name
            has_body = any(_sw_tag(ch) == "brace_stmt" for ch in children)
            sig_key = (qual_name, line, tuple(pt for _, pt in params))
            if sig_key not in func_seen:
                func_seen.add(sig_key)
                fn_obj = ClangFunc(
                    name=bare_name,
                    qual_name=qual_name,
                    ret_ty=ret_ty,
                    raw_ret=raw_ret,
                    params=params,
                    line=line,
                    has_body=has_body,
                )
                data.funcs.append(fn_obj)
                data.top_defs.append(("func", bare_name, ret_ty, raw_ret, line))
            for ch in children:
                if _sw_tag(ch) == "brace_stmt":
                    count_locals(ch)
            return

        for ch in _sw_children(node):
            walk_decl(ch, type_stack, cur_rec)

    for top_ch in _sw_children(sf_node):
        walk_decl(top_ch, [], None)
    return data


def _run_swiftc_dump_ast(swiftc: str, target_dir: str, rel_files: List[str], root: str) -> Dict[str, ClangFileData]:
    abs_root = os.path.realpath(root)
    abs_dir = os.path.realpath(target_dir)
    all_files = _collect_swift_dir_files(abs_dir)
    target_map = {os.path.realpath(os.path.join(abs_root, rf)): rf for rf in rel_files}
    if not all_files:
        all_files = sorted(target_map.keys())

    is_single_standalone = len(all_files) == 1 and len(rel_files) == 1 and not os.path.isfile(
        os.path.join(os.path.dirname(abs_dir), "Package.swift")
    )

    out_asts: Dict[str, ClangFileData] = {}
    with tempfile.TemporaryDirectory(prefix="cfamily_swift_") as tmpdir:
        inc_args: List[str] = []
        if not is_single_standalone and os.path.basename(os.path.dirname(abs_dir)) == "Sources":
            sources_dir = os.path.dirname(abs_dir)
            mod_name = os.path.basename(abs_dir)
            imported_mods: Set[str] = set()
            imp_re = re.compile(
                r"^\s*(?:(?:public|internal|private|fileprivate|package)\s+)?import\s+([A-Za-z_]\w*)",
                re.M,
            )
            for af in all_files:
                try:
                    with open(af, "r", encoding="utf-8", errors="replace") as fobj:
                        for m in imp_re.finditer(fobj.read()):
                            imported_mods.add(m.group(1))
                except OSError:
                    pass
            for imod in sorted(imported_mods):
                if imod == mod_name:
                    continue
                sib_dir = os.path.join(sources_dir, imod)
                if os.path.isdir(sib_dir):
                    sib_files = _collect_swift_dir_files(sib_dir)
                    if sib_files:
                        mod_out = os.path.join(tmpdir, f"{imod}.swiftmodule")
                        try:
                            mp = subprocess.run(
                                [swiftc, "-emit-module", "-module-name", imod, "-parse-as-library", *sib_files, "-o", mod_out],
                                capture_output=True,
                                text=True,
                                timeout=60,
                            )
                            if mp.returncode == 0 and os.path.isfile(mod_out):
                                if "-I" not in inc_args:
                                    inc_args.extend(["-I", tmpdir])
                        except subprocess.TimeoutExpired:
                            print(f"swiftc -emit-module timed out for sibling module {imod}", file=sys.stderr)

        if is_single_standalone:
            cmd = [swiftc, "-dump-ast", all_files[0]]
        else:
            mod_name = os.path.basename(abs_dir) or "Target"
            cmd = [swiftc, "-dump-ast", "-module-name", mod_name, "-parse-as-library", *inc_args, *all_files]

        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
        except subprocess.TimeoutExpired:
            print(f"swiftc -dump-ast timed out after 240s on {target_dir}", file=sys.stderr)
            return {}

    diag_errs: List[str] = []
    diag_warns: List[str] = []
    for ln in (p.stderr or "").splitlines():
        if re.match(r"^(?:.*:\d+:\d+:\s+)?error:", ln):
            diag_errs.append(ln)
        elif re.match(r"^(?:.*:\d+:\d+:\s+)?warning:", ln):
            diag_warns.append(ln)

    if p.returncode != 0:
        msg = "; ".join(diag_errs[:3]) if diag_errs else f"exit code {p.returncode}"
        print(f"swiftc -dump-ast failed ({msg})", file=sys.stderr)
    elif diag_warns:
        print(f"swiftc -dump-ast emitted {len(diag_warns)} warning(s) (first: {diag_warns[0]})", file=sys.stderr)

    combined = (p.stdout or "") + "\n" + (p.stderr or "")
    sf_nodes = parse_swift_ast_sexprs(combined, target_paths=set(target_map.keys()))
    for sf in sf_nodes:
        strs = _sw_strs(sf)
        if not strs:
            continue
        sf_real = os.path.realpath(strs[0])
        rf = target_map.get(sf_real)
        if rf is not None:
            out_asts[rf] = _extract_swift_ast_tree(sf)
    return out_asts


def swift_extract_all(root: str, rel_files: List[str]) -> Dict[str, ClangFileData]:
    swiftc = _find_swiftc()
    if not swiftc:
        print("swiftc not found on PATH or ~/.toolchains/swift/usr/bin/swiftc", file=sys.stderr)
        return {}
    abs_root = os.path.realpath(root)
    # If root is a SwiftPM package root with Sources/<Mod>/..., group files by target directory
    if os.path.isdir(os.path.join(abs_root, "Sources")):
        groups: Dict[str, List[str]] = {}
        for rf in rel_files:
            parts = rf.split(os.sep)
            if len(parts) >= 2 and parts[0] == "Sources":
                tdir = os.path.join(abs_root, "Sources", parts[1])
            else:
                tdir = abs_root
            groups.setdefault(tdir, []).append(rf)
        out: Dict[str, ClangFileData] = {}
        for tdir, rfs in groups.items():
            out.update(_run_swiftc_dump_ast(swiftc, tdir, rfs, root))
        return out
    return _run_swiftc_dump_ast(swiftc, abs_root, rel_files, root)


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
    parser = argparse.ArgumentParser(description="Compare langserve C/C++/Swift analysis against clang/clang++/swiftc AST.")
    parser.add_argument("bin_path", help="Path to langserve binary")
    parser.add_argument("repo_root", help="Path to repository root")
    parser.add_argument("max_files", nargs="?", type=int, default=None, help="Max source files to scan")
    parser.add_argument("--limit", type=int, default=None, help="Max source files to scan (alias)")
    parser.add_argument("--lang", choices=["auto", "c", "cpp", "swift"], default="auto", help="Language mode")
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
    is_swift = lang == "swift"
    files = discover_files(root, lang, explicit_files, limit)
    inc_args = build_inc_args(root) if not is_swift else []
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

    # Extract AST for all target files
    file_asts: Dict[str, ClangFileData] = {}
    if is_swift:
        file_asts = swift_extract_all(root, files)
        for fn in files:
            file_asts.setdefault(fn, ClangFileData())
    else:
        for fn in files:
            fp = os.path.join(root, fn)
            file_asts[fn] = clang_extract(fp, root, inc_args, is_cpp=is_cpp, cpp_std=args.std, def_args=def_args)

    # Collect typedef map from headers & TUs for canonical type equivalence
    global_td: Dict[str, str] = {}
    if not is_swift:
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
        norm_fn = norm_swift_ty if is_swift else norm_ty
        t = norm_fn(t)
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
            t = norm_fn(" ".join(toks))
            if not changed:
                break
        return t

    # Counters
    def_right = 0
    def_miss = 0
    def_by_kind: Dict[str, List[int]] = {
        "func": [0, 0],
        "struct": [0, 0],
        "class": [0, 0],
        "protocol": [0, 0],
        "actor": [0, 0],
        "extension": [0, 0],
        "enum": [0, 0],
        "typedef": [0, 0],
        "associatedtype": [0, 0],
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
            outline_cache[rel_f] = ls_outline(bin_path, root, rel_f, is_swift=is_swift)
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
            if not ok and kind in ("typedef", "struct", "class", "protocol", "actor", "extension", "enum", "associatedtype", "var"):
                ok = ls_has_symbol(bin_path, root, fn, name)
            if ok:
                def_right += 1
                def_by_kind.setdefault(kind, [0, 0])[0] += 1
            else:
                def_miss += 1
                def_by_kind.setdefault(kind, [0, 0])[1] += 1
                if len(miss_def_samples) < 12:
                    miss_def_samples.append(f"{fn}:{kind} {name}")

        # Register records from target file & included project headers
        for rec in ref.records:
            if rec.fields:
                key = (fn, rec.name or f"<anon>@{rec.line}")
                if key in checked_records:
                    existing_names = {f.name for f in checked_records[key].fields}
                    for fld in rec.fields:
                        if fld.name not in existing_names:
                            checked_records[key].fields.append(fld)
                            existing_names.add(fld.name)
                else:
                    checked_records[key] = rec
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
            if is_swift and "." in cf.qual_name:
                parts = cf.qual_name.split(".")
                cands = [cf.qual_name]
                if len(parts) >= 2:
                    cands.append(f"{parts[-2]}.{parts[-1]}")
                for cand in cands:
                    if cand not in describe_cache:
                        describe_cache[cand] = ls_describe(bin_path, root, fn, cand, lang=lang)
                    if describe_cache[cand]:
                        lookup_sym = cand
                        break
            elif "::" in cf.qual_name:
                # Try Class.method for C++ methods if present
                parts = cf.qual_name.split("::")
                if len(parts) >= 2:
                    cand = f"{parts[-2]}.{parts[-1]}"
                    if cand not in describe_cache:
                        describe_cache[cand] = ls_describe(bin_path, root, fn, cand, lang=lang)
                    if describe_cache[cand]:
                        lookup_sym = cand
            if lookup_sym not in describe_cache:
                describe_cache[lookup_sym] = ls_describe(bin_path, root, fn, lookup_sym, lang=lang)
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
            elif types_equal(want_ret, got_ret, ret_td, lang=lang):
                ret_right += 1
            else:
                ret_wrong += 1
                if len(ret_mismatches) < 12:
                    ret_mismatches.append((fn, cf.qual_name, want_ret, got_ret))

            # Parameter count & name check
            want_pnames = [pname for pname, _ in cf.params]
            got_pnames = (
                parse_swift_sig_params(blk.sig, cf.name)
                if is_swift
                else parse_sig_params(blk.sig, cf.name)
            )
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

    # 2. Struct/class fields & Swift properties across target files + included project headers
    hdr_sources = {f for f, _ in checked_records.keys() if f not in files}
    for (rec_file, rec_name), rec in sorted(checked_records.items()):
        got_syms, got_rec_fields = get_outline(rec_file)
        short_rec = rec_name.split(".")[-1] if is_swift else rec_name
        outline_fset = got_rec_fields.get(rec_name, set()) | got_rec_fields.get(short_rec, set())
        for fld in rec.fields:
            in_outline = fld.name in outline_fset
            f_blocks: List[DescribeBlock] = []
            if not rec_name.startswith("<anon>"):
                f_blocks = ls_describe(bin_path, root, rec_file, f"{rec_name}.{fld.name}", lang=lang)
                if not f_blocks and short_rec != rec_name:
                    f_blocks = ls_describe(bin_path, root, rec_file, f"{short_rec}.{fld.name}", lang=lang)
            field_blocks = [b for b in f_blocks if b.kind == "field"]
            if in_outline or field_blocks:
                field_found += 1
                if not field_blocks or not field_blocks[0].ty or field_blocks[0].ty == "?":
                    field_ty_unknown += 1
                else:
                    want_fty = canon(fld.ty)
                    got_fty = canon(field_blocks[0].ty)
                    if types_equal(want_fty, got_fty, global_td, lang=lang):
                        field_ty_right += 1
                    else:
                        field_ty_wrong += 1
                        if len(field_ty_mismatches) < 12:
                            field_ty_mismatches.append((rec_file, f"{rec_name}.{fld.name}", want_fty, got_fty))
            else:
                field_miss += 1
                if len(miss_field_samples) < 12:
                    miss_field_samples.append(f"{rec_file}:{rec_name}.{fld.name}")

    if is_swift:
        oracle_tool = "swiftc -dump-ast"
        oracle_tag = "swiftc"
    else:
        clang_tool = f"clang++ -std={args.std}" if is_cpp else "clang"
        oracle_tool = f"{clang_tool} -ast-dump=json"
        oracle_tag = "clang"
    hdr_note = f" + {len(hdr_sources)} included headers" if hdr_sources else ""
    print(f"\n=== {oracle_tool} comparison ({len(files)} {lang.upper()} files{hdr_note}) ===")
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

    field_label = "Properties/members" if is_swift else "Struct/class fields"
    print(
        f"{field_label}: {field_found} found, {field_miss} missing "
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
            print(f"    {rf}:{fk}: {oracle_tag}={want!r}  langserve={got!r}")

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
            print(f"    {pf}:{pk}: {oracle_tag}={wp!r}  langserve={gp!r}")

    print(
        f"Function return types: {ret_right} right, {ret_wrong} wrong, "
        f"{ret_unknown} unknown (total {ret_right + ret_wrong + ret_unknown})"
    )
    if ret_mismatches:
        print("  Sample return type mismatches:")
        for rf, rk, want, got in ret_mismatches:
            print(f"    {rf}:{rk}: {oracle_tag}={want!r}  langserve={got!r}")

    loc_note = "var_decl in brace_stmt" if is_swift else "VarDecl in CompoundStmt"
    print(f"Local variables ({loc_note}): {total_local_vars} in {oracle_tag} AST | status: not_exposed_in_cli")


if __name__ == "__main__":
    main()
