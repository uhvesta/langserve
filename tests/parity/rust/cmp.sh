#!/bin/bash
# cmp.sh REPO [N] [no|ty]: same, unknown and different definitions and types against `dump.sh`'s
# answers, with N samples of the different ones, or of the unknown ones or the types.
here=$(cd "$(dirname "$0")" && pwd)
LANGSERVE_NO_CACHE=1 "$here/../../../build/langserve" --root "$PARITY/o/$1" trace > "$PARITY/$1.otr"
python3 -I "$here/cmp.py" "$@" | cut -c1-200
