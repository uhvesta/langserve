#!/usr/bin/env bash
set -eu
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$DIR/lib/log.sh"
. "${DIR}/lib/gone.sh" # ERROR no such file
source "$(dirname "$0")/lib/more.sh"
[ -f "$DIR/local.sh" ] && . "$DIR/local.sh"
. "$DIR/optional.sh" || true
source "$HOME/.config"
source ./unknown.sh

log hello
# ^ def: lib/log.sh:4
echo "$LOG_LEVEL"
#      ^ def: lib/log.sh:2
more
# ^ def: lib/more.sh:3
