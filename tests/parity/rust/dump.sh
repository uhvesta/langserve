#!/bin/bash
# dump.sh REPO [cargo args]: what rustc resolves every name to and the type it gives it, for the
# copy of a repository in $PARITY/o/REPO, as small files in $PARITY/tsv/REPO. Then
# `cmp.sh REPO [N] [no|ty]` compares any build of langserve with them, without rustc.
# Needs: rustup component add rustc-dev llvm-tools rust-src; and PARITY, a scratch directory.
set -e
here=$(cd "$(dirname "$0")" && pwd); r=$1; shift
export RUSTC_BOOTSTRAP=1 DRV_SYSROOT=$(rustc --print sysroot) DRV_OUT=$PARITY/tsv/$r
export LD_LIBRARY_PATH=$DRV_SYSROOT/lib CARGO_TARGET_DIR=$PARITY/target
cargo build --manifest-path "$here/drv/Cargo.toml"
export RUSTC_WORKSPACE_WRAPPER=$PARITY/target/debug/drv CARGO_TARGET_DIR=$PARITY/tgt-$r
rm -rf "$DRV_OUT"; mkdir -p "$DRV_OUT"
cd "$PARITY/o/$r"; find . -name '*.rs' -exec touch {} +
cargo check --keep-going --workspace --all-targets "$@" || true
gzip -f "$DRV_OUT"/*
rm -rf "$PARITY/tgt-$r"
