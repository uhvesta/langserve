#!/bin/bash
# std.sh: writes engine/sem/rust_api.blood, the standard library's public interface, from rustc's
# own metadata. Needs the components `dump.sh` names, and PARITY.
set -e
here=$(cd "$(dirname "$0")" && pwd)
export RUSTC_BOOTSTRAP=1 DRV_SYSROOT=$(rustc --print sysroot) CARGO_TARGET_DIR=$PARITY/target
export LD_LIBRARY_PATH=$DRV_SYSROOT/lib
cargo build --manifest-path "$here/stddump/Cargo.toml"
OUT=$PARITY/std.rs "$PARITY/target/debug/stddump" "$here/stddump/e.rs" --edition 2021
python3 - "$PARITY/std.rs" "$here/../../../engine/sem/rust_api.blood" <<'PY'
import sys
new, path = open(sys.argv[1]).read().replace("$", "$$"), sys.argv[2]
old = open(path).read()
cut = old.index('= """\n') + 6
end = old.rindex('"""')
open(path, "w").write(old[:cut - 1] + "\n" + new.rstrip("\n") + "\n" + old[end:])
PY
