#!/usr/bin/env bash
# Build an LTO + PGO optimized langserve release binary.
#
# Usage:
#   tools/build_pgo.sh [options]
#
# Options:
#   -o, --out PATH        Output binary path (default: build/langserve-pgo)
#   --lto MODE            LTO mode: thin | full | off (default: thin)
#   --ci                  Train on built-in multi-language spec corpus + engine/ (no OSS repos needed)
#   --oss-dir DIR         Directory containing OSS training repos (default: $LANGSERVE_OSS or ~/oss-parity)
#   --repos LIST          Comma-separated training repos (default: kubernetes,guava,tokio,django)
#   --keep-prof DIR       Keep profile artifacts in DIR instead of a temp directory
#   -h, --help            Show this help
#
# Environment:
#   BLOOD_CMD             Command prefix to invoke blood (default: blood)
#                         Example: BLOOD_CMD="HEAVY_SLOTS=3 $S/heavy $S/b"
#   LLVM_PROFDATA         Path to llvm-profdata (auto-detected via PATH or xcrun)
#                         If unavailable, falls back to --release --lto=<mode> without PGO.

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$ROOT_DIR/build/langserve-pgo"
LTO="thin"
CI_MODE=0
OSS_DIR="${LANGSERVE_OSS:-$HOME/oss-parity}"
REPOS_CSV="kubernetes,guava,tokio,django"
KEEP_PROF=""
BLOOD_CMD="${BLOOD_CMD:-blood}"

usage() {
  sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -o|--out) OUT="$2"; shift 2 ;;
    --lto) LTO="$2"; shift 2 ;;
    --ci) CI_MODE=1; shift ;;
    --oss-dir) OSS_DIR="$2"; shift 2 ;;
    --repos) REPOS_CSV="$2"; shift 2 ;;
    --keep-prof) KEEP_PROF="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "error: unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

run_blood() {
  # shellcheck disable=SC2086
  eval "$BLOOD_CMD" '"$@"'
}

# Resolve llvm-profdata (PATH, versioned llvm-profdata-*, or macOS xcrun)
if [[ -z "${LLVM_PROFDATA:-}" ]]; then
  if command -v llvm-profdata >/dev/null 2>&1; then
    LLVM_PROFDATA="$(command -v llvm-profdata)"
  elif command -v xcrun >/dev/null 2>&1 && xcrun --find llvm-profdata >/dev/null 2>&1; then
    LLVM_PROFDATA="$(xcrun --find llvm-profdata)"
  else
    for cand in llvm-profdata-20 llvm-profdata-19 llvm-profdata-18 llvm-profdata-17 llvm-profdata-16 llvm-profdata-15 llvm-profdata-14; do
      if command -v "$cand" >/dev/null 2>&1; then
        LLVM_PROFDATA="$(command -v "$cand")"
        break
      fi
    done
  fi
fi

mkdir -p "$(dirname "$OUT")"
cd "$ROOT_DIR"

if [[ -z "${LLVM_PROFDATA:-}" ]]; then
  echo "warning: llvm-profdata not found in PATH or via xcrun; falling back to --release --lto=$LTO without PGO" >&2
  run_blood build app.main --release --lto="$LTO" -o "$OUT"
  echo "==> Done (LTO fallback): $OUT"
  ls -lh "$OUT"
  exit 0
fi

# Workspace for profile artifacts
if [[ -n "$KEEP_PROF" ]]; then
  PROF_DIR="$KEEP_PROF"
  mkdir -p "$PROF_DIR"
else
  PROF_DIR="$(mktemp -d "${TMPDIR:-/tmp}/langserve-pgo.XXXXXX")"
  trap 'rm -rf "$PROF_DIR"' EXIT
fi

PROFRAW_DIR="$PROF_DIR/profraw"
PROFDATA="$PROF_DIR/langserve.profdata"
INSTR_BIN="$PROF_DIR/langserve-pgo-gen"
mkdir -p "$PROFRAW_DIR"

echo "==> [1/4] Building instrumented binary (--release --lto=$LTO --pgo=generate=$PROFRAW_DIR)"
run_blood build app.main --release --lto="$LTO" --pgo="generate=$PROFRAW_DIR" -o "$INSTR_BIN"

echo "==> [2/4] Running PGO training workload"
TRAIN_REPOS=()
if [[ "$CI_MODE" -eq 0 ]]; then
  IFS=',' read -r -a REQUESTED_REPOS <<< "$REPOS_CSV"
  for r in "${REQUESTED_REPOS[@]}"; do
    if [[ -d "$OSS_DIR/$r" ]]; then
      TRAIN_REPOS+=("$OSS_DIR/$r")
    fi
  done
fi

if [[ ${#TRAIN_REPOS[@]} -eq 0 ]]; then
  if [[ "$CI_MODE" -eq 1 ]]; then
    echo "    (--ci mode: training on built-in multi-language spec corpus + engine/)"
  else
    echo "    (no OSS repos found in $OSS_DIR; falling back to built-in multi-language spec corpus + engine/)"
  fi
  for d in tests/spec/go tests/spec/java tests/spec/rust tests/spec/python tests/spec/starlark engine; do
    if [[ -d "$ROOT_DIR/$d" ]]; then
      TRAIN_REPOS+=("$ROOT_DIR/$d")
    fi
  done
fi

if [[ ${#TRAIN_REPOS[@]} -eq 0 ]]; then
  echo "error: no training workloads found" >&2
  exit 1
fi

for repo in "${TRAIN_REPOS[@]}"; do
  echo "    training on $(basename "$repo") ($repo)..."
  LLVM_PROFILE_FILE="$PROFRAW_DIR/langserve-%p-%m.profraw" \
    LANGSERVE_NO_CACHE=1 \
    "$INSTR_BIN" check --root "$repo" >/dev/null 2>&1 || true
done

shopt -s nullglob
PROFRAWS=("$PROFRAW_DIR"/*.profraw)
shopt -u nullglob
if [[ ${#PROFRAWS[@]} -eq 0 ]]; then
  echo "error: no .profraw files generated in $PROFRAW_DIR" >&2
  exit 1
fi

echo "==> [3/4] Merging ${#PROFRAWS[@]} raw profile(s) with $LLVM_PROFDATA"
"$LLVM_PROFDATA" merge -output="$PROFDATA" "${PROFRAWS[@]}"
ls -lh "$PROFDATA"

echo "==> [4/4] Building final PGO+LTO binary (--release --lto=$LTO --pgo=use=$PROFDATA)"
run_blood build app.main --release --lto="$LTO" --pgo="use=$PROFDATA" -o "$OUT"

echo "==> Done: $OUT"
ls -lh "$OUT"
