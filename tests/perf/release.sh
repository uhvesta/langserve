#!/bin/sh
# The fastest binary: optimised for what checking the cases in tests/ does most.
#
#   sh tests/perf/release.sh [OUT [PROJECT...]]
#
# Builds langserve with counters, checks the cases (and the PROJECTs, which make it better) with it,
# and builds it again with what was counted. Needs llvm-profdata of the compiler's LLVM; without it
# the binary is only optimised in the usual way. `blood` can be replaced: BLOOD="...".
set -eu
cd "$(dirname "$0")/../.."
out=${1:-build/langserve}; [ $# -gt 0 ] && shift
blood=${BLOOD:-blood}
flags="--opt 3 --lto thin"
merge="${PROFDATA:-llvm-profdata}"
[ -z "${PROFDATA:-}" ] && command -v xcrun > /dev/null && merge="xcrun llvm-profdata"
dir="$PWD/build/pgo"; rm -rf "$dir"; mkdir -p "$dir"
$blood build app.main $flags --pgo generate="$dir/raw" -o "$dir/counting"
export LANGSERVE_NO_CACHE=1
for p in tests/good/*/*/ tests/spec/*/*/ "$@"; do "$dir/counting" check --root "$p" > /dev/null 2>&1 || true; done
if $merge merge -o "$dir/counts" "$dir"/raw/*.profraw; then $blood build app.main $flags --pgo use="$dir/counts" -o "$out"
else echo "release.sh: no counts could be used" >&2; $blood build app.main $flags -o "$out"; fi
