#!/usr/bin/env bash
# Pre-bake local Go / Python / Rust / JDK standard library images into
# <cache_root>/stdlib/<lang>-<toolchain_hash>.lsim.
#
# Usage:
#   tools/bake_stdlib.sh [--cache-root DIR] [--langs go,python,rust,java] [--dry-run]
#
# Environment:
#   LANGSERVE_CACHE  Override cache root (default: ${XDG_CACHE_HOME:-$HOME/.cache}/langserve)
#   LANGSERVE_BIN    Path to langserve binary (optional; auto-detected if present)

set -euo pipefail

CACHE_ROOT="${LANGSERVE_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/langserve}"
STDLIB_DIR="$CACHE_ROOT/stdlib"
LANGS="go,python,rust,java"
DRY_RUN=0

while [[ $# -gt 0 ]]; do
    case "$1" in
        --cache-root)
            CACHE_ROOT="$2"
            STDLIB_DIR="$CACHE_ROOT/stdlib"
            shift 2
            ;;
        --langs)
            LANGS="$2"
            shift 2
            ;;
        --dry-run)
            DRY_RUN=1
            shift
            ;;
        -h|--help)
            sed -n '2,10p' "$0"
            exit 0
            ;;
        *)
            echo "bake_stdlib.sh: unknown option: $1" >&2
            exit 2
            ;;
    esac
done

mkdir -p "$STDLIB_DIR"

detect_go() {
    command -v go >/dev/null 2>&1 || return 1
    local goroot ver
    goroot="$(go env GOROOT 2>/dev/null || true)"
    ver="$(go version 2>/dev/null || true)"
    [[ -n "$goroot" && -d "$goroot/src" ]] || return 1
    printf '%s\t%s\n' "go:${ver}:${goroot}" "$goroot/src"
}

detect_python() {
    command -v python3 >/dev/null 2>&1 || return 1
    local stdlib ver
    stdlib="$(python3 -c 'import sysconfig; print(sysconfig.get_paths()["stdlib"])' 2>/dev/null || true)"
    ver="$(python3 --version 2>/dev/null || true)"
    [[ -n "$stdlib" && -d "$stdlib" ]] || return 1
    printf '%s\t%s\n' "python:${ver}:${stdlib}" "$stdlib"
}

detect_rust() {
    command -v rustc >/dev/null 2>&1 || return 1
    local sysroot ver src
    sysroot="$(rustc --print sysroot 2>/dev/null || true)"
    ver="$(rustc --version 2>/dev/null || true)"
    src="$sysroot/lib/rustlib/src/rust/library"
    [[ -d "$src" ]] || return 1
    printf '%s\t%s\n' "rust:${ver}:${src}" "$src"
}

detect_java() {
    command -v java >/dev/null 2>&1 || return 1
    local java_home ver
    java_home="${JAVA_HOME:-}"
    if [[ -z "$java_home" && -x /usr/libexec/java_home ]]; then
        java_home="$(/usr/libexec/java_home 2>/dev/null || true)"
    fi
    ver="$(java -version 2>&1 | head -n 1 || true)"
    [[ -n "$java_home" && -d "$java_home" ]] || return 1
    printf '%s\t%s\n' "java:${ver}:${java_home}" "$java_home"
}

bake_one() {
    local lang="$1"
    local info=""
    case "$lang" in
        go)     info="$(detect_go || true)" ;;
        python) info="$(detect_python || true)" ;;
        rust)   info="$(detect_rust || true)" ;;
        java)   info="$(detect_java || true)" ;;
        *)
            echo "bake_stdlib.sh: unsupported language '$lang'" >&2
            return 1
            ;;
    esac

    if [[ -z "$info" ]]; then
        echo "[skip] $lang: local toolchain/stdlib not found"
        return 0
    fi

    local fingerprint_str root_dir
    IFS=$'\t' read -r fingerprint_str root_dir <<<"$info"
    echo "[found] $lang -> $root_dir ($fingerprint_str)"

    if [[ "$DRY_RUN" -eq 1 ]]; then
        echo "  [dry-run] would bake into $STDLIB_DIR/${lang}-<hash>.lsim"
        return 0
    fi

    local bin="${LANGSERVE_BIN:-}"
    if [[ -z "$bin" ]]; then
        for cand in "./target/release/langserve" "./target/debug/langserve" "$(command -v langserve 2>/dev/null || true)"; do
            if [[ -n "$cand" && -x "$cand" ]]; then
                bin="$cand"
                break
            fi
        done
    fi

    if [[ -n "$bin" ]]; then
        "$bin" bake-stdlib --lang "$lang" --root "$root_dir" --fingerprint "$fingerprint_str" --out-dir "$STDLIB_DIR"
    else
        echo "  [note] langserve binary not built yet; set LANGSERVE_BIN or build langserve to emit $STDLIB_DIR/${lang}-<hash>.lsim"
    fi
}

IFS=',' read -ra LANG_LIST <<<"$LANGS"
for lang in "${LANG_LIST[@]}"; do
    bake_one "$lang"
done
