#!/usr/bin/env bash
set -euo pipefail

# Builds a minimal jlink JVM runtime + langserve-java-rpc.jar for release
# distribution (or local testing via LANGSERVE_JAVA_RPC_DIR).
# Usage: tools/java-rpc/build_runtime.sh <output-dir> [--tarball <path.tar.gz>]

if [ "$#" -lt 1 ]; then
    echo "usage: $0 <output-dir> [--tarball <path.tar.gz>]" >&2
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
OUT="$1"
shift
TARBALL=""
while [ "$#" -gt 0 ]; do
    case "$1" in
        --tarball)
            TARBALL="${2:-}"
            shift 2
            ;;
        *)
            echo "unknown arg: $1" >&2
            exit 1
            ;;
    esac
done

# Locate gradle-tooling-api and slf4j-api jars.
GRADLE_LIB="${GRADLE_LIB_DIR:-}"
if [ -z "$GRADLE_LIB" ]; then
    for d in "${GRADLE_HOME:-}/lib" /usr/share/gradle/lib /opt/gradle/lib /usr/local/opt/gradle/libexec/lib; do
        if [ -n "$d" ] && ls "$d"/gradle-tooling-api-*.jar >/dev/null 2>&1; then
            GRADLE_LIB="$d"
            break
        fi
    done
fi
if [ -z "$GRADLE_LIB" ]; then
    echo "error: could not find gradle-tooling-api-*.jar (set GRADLE_LIB_DIR)" >&2
    exit 1
fi

TOOLING_JAR="$(ls "$GRADLE_LIB"/gradle-tooling-api-*.jar | head -n 1)"
SLF4J_JAR="$(ls "$GRADLE_LIB"/slf4j-api-*.jar | head -n 1)"

rm -rf "$OUT"
mkdir -p "$OUT/lib" "$OUT/classes"

javac -nowarn -proc:none -cp "$TOOLING_JAR:$SLF4J_JAR" -d "$OUT/classes" "$SCRIPT_DIR/RpcServer.java"
jar cf "$OUT/lib/langserve-java-rpc.jar" -C "$OUT/classes" .
rm -rf "$OUT/classes"
cp "$TOOLING_JAR" "$SLF4J_JAR" "$OUT/lib/"
echo "1" > "$OUT/version.txt"

# Build minimal stripped JVM runtime with jlink.
jlink \
    --add-modules java.base,java.compiler,java.desktop,java.logging,java.xml,java.naming,java.management,java.instrument,jdk.compiler,jdk.jdi,jdk.unsupported \
    --strip-debug --no-man-pages --no-header-files --compress=zip-6 \
    --output "$OUT/runtime"

CP="$OUT/lib/langserve-java-rpc.jar:$OUT/lib/$(basename "$TOOLING_JAR"):$OUT/lib/$(basename "$SLF4J_JAR")"
FLAGS=(
    -Xms8m -Xmx192m
    -XX:+UseSerialGC
    -XX:TieredStopAtLevel=1
    -XX:+TieredCompilation
    -XX:CICompilerCount=1
    -Djava.awt.headless=true
)

START_NS="$(date +%s%N)"
RESP="$(printf '%s\n%s\n%s\n' \
    '{"id":1,"method":"ping","params":{}}' \
    '{"id":2,"method":"jdi.info","params":{}}' \
    '{"id":3,"method":"shutdown","params":{}}' \
    | "$OUT/runtime/bin/java" "${FLAGS[@]}" -cp "$CP" langserve.RpcServer)"
END_NS="$(date +%s%N)"
MS="$(( (END_NS - START_NS) / 1000000 ))"

echo "$RESP" | grep -q '"pong":true' || { echo "smoke test failed (ping): $RESP" >&2; exit 1; }
echo "$RESP" | grep -q '"available":true' || { echo "smoke test failed (jdi.info): $RESP" >&2; exit 1; }
echo "$RESP" | grep -q '"bye":true' || { echo "smoke test failed (shutdown): $RESP" >&2; exit 1; }

SIZE="$(du -sh "$OUT" | cut -f1)"
echo "ok: built minimal Java RPC runtime at $OUT ($SIZE unpacked, smoke test ${MS} ms)"

if [ -n "$TARBALL" ]; then
    tar -C "$(dirname "$OUT")" -czf "$TARBALL" "$(basename "$OUT")"
    TSIZE="$(du -sh "$TARBALL" | cut -f1)"
    echo "ok: packaged $TARBALL ($TSIZE compressed)"
fi
