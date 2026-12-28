# Resuming the work

State of 2026-12-28, on top of `746235e` (`SNAP_VERSION` 82). Still Phase 1. Delete this directory when its patches have landed.
Numbers are same/unknown/different in percent.

## On this branch already
- Python: special methods are never looked up through `__getattr__` (`Ck.inst_member`). `cpython/Lib/unittest/mock.py` never
  finished before. `cpython-Lib` can now be measured: defs 99.87/0.05/0.08, types 98.57/0.36/1.07. Case: `getattr_special_methods`.
- `docs/working.md`: a freshly opened repository counts as much as a diff.

Not done for it: `blood test`, `sweep.py`, `validate.py`. Run the full gate before this goes to `main`.

## Patches to finish, in `patches/` (each directory: `git am handoff/patches/NAME/*.patch` on its own branch)
Everything marked WIP is untested as a whole. Do not merge it before the specs show 0 false and 0 crashes.

### python
1. `0001` a lambda decorator keeps the function's type; `0002` `sys.version_info` follows the environment's Python instead of 3.15.
   Measured types: attrs 99.06/0.30/0.64, black 99.84/0/0.16, flask 98.58/0.13/1.30, requests 99.63/0.07/0.30 (was 98.84); aiohttp
   98.63, django 99.38, httpx 99.77 unchanged. Full specs not run. So `ParseResult[str]` was mostly our mistake, not drift.
2. `0003` WIP: `type[T]` solved by an unknown. Untested. Run `spec call_type_of_unknown` and attrs.
- Left: aiohttp `payload.py` `guesser` and TypeVars in dead branches (new with 0002); httpx `seen_status`: `flow.blood`
  `Ck.def_stmt` widens nonlocals on purpose; gunicorn is absent, so aiohttp `worker.py` cannot be right.
- Venv: Python 3.12 with the projects' dependencies plus pytest, trustme, pygments, cryptography.

### rust-solve
1. `0001` a trait with fitting impls beats one that only may have some. axum 97.07/0.49/2.43 -> 97.12/0.42/2.46. Case passes.
   Other repositories not measured.
2. `0002` WIP: impls inside `const _: () = { .. }` seen from other files (`Index.add_rows`, `Q.rs_impls`). Checks, never built. This is
   the real cause of axum's `Serve<.., _, _>`, not the HRTB; without it `gap_infer_serve` gets a **false E0277**. Expect 3/3, 0 false.
   Find out whether snapshots store the member rows: then `SNAP_VERSION` goes up.
- Seen, cause unknown: `Self::Response` in such an impl resolves to the type's other impl of the trait (axum `routing/mod.rs:656`).
- Suspected: `Q.rs_opaque_bounds` normalises `<T as Tr>::Rejection`, which rustc keeps.
- Not started: `map_request`, `HandlerService<.., _, ()>`, `Router<_>`; tokio, hyper, diesel.

### rust-src
1. `0001` WIP, to be split up: published crate over the workspace's own of that name (`scan_rust`, needs a case), `Token![,]` as a type,
   `Enum::V::<T>`, `impl Trait` names, `.0` and derive definitions, `snapbox::file!`.
   Types: serde 98.06 -> 98.94, clap 98.61 -> 98.84, hir_def 95.36 -> 95.64 (defs 97.06 -> 97.99), syntax defs 98.76 -> 99.41, regex and
   ripgrep the same or slightly up. axum, diesel, hyper, rayon, tokio not measured.
   Failing: `macro_named_as_library`, 2 of 4 types. The full Rust specs were never run on it.
- Left: clap's unknowns are mostly `#[arg(long)]`/`#[command(..)]`; hir_def's are accessors made by salsa attributes (`rust_made.blood` has
  the pattern). 382 definition diffs in rayon are std's `iterator.rs` 14 lines off: another std than the snapshot's.
- `parity.py` `plain` does not strip `<impl ..>::f::Field`.

### hints
1. `0001` WIP: `engine/sem/inlay.blood` instead of the code in `feat.blood`; `hints.closures` and `hints.chains`. Never passed
   `blood check`, no tests written. Next: check, build, `tools/hint_probe.py` per language, tests in `cli/app/lsp_tests.blood`
   (no-hint cases, utf-16, a range, a fresh project).
- Main has these mistakes, which it is meant to mend: the first request in a fresh Rust project drops `&` (`Point` for `&Point`); a
  `Self:` hint on closure arguments; a type hint where `Vec<_>` is written.

## Tools
- `tools/b ARGS`: `blood`, at most `LS_BLOOD_SLOTS` (2) at a time over all worktrees.
- `tools/measure.py specs BIN [LANG..]`, `tools/measure.py parity BIN TAG [PREFIX..]`: in parallel (`LS_JOBS`).
- `tools/clone.py`: the parity repositories at their commits, into `~/oss-parity`; leaves existing ones alone.
- `tools/reduce_hang.py FILE.py SECONDS`: makes a Python file on which `build/old` hangs small.
- Real numbers need `rustup component add rust-src`, `cargo fetch` in each Rust repository, `VIRTUAL_ENV`, and the jars in `~/.m2`.

## Open Python finding
With `--checks all`, what `__getattr__` is inferred to give loses its unknown part when it calls itself: `self.child(..)` was reported as
"'Spec' is not callable" and `self.kids[k] = v` as not assignable, on good code. Not by default. It needs its own case.
