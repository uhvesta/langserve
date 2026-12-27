# Rust Names, Types, and Trait Impl Parity Report

Measured with `rustc 1.100.0 (0ef1bc386 2026-11-09)` (`tests/parity/parity.py names rust`) and `build/langserve-opt` (release build, `--mode source`, `LANGSERVE_NO_CACHE=1`) on six Rust repositories (seven snapshots) cloned shallowly to `/home/antigravity/oss-rust/`.

## Per-Crate Results (After Wave 4)

| Crate | Files | Names checked | Defs same | Defs unknown | Defs different | Defs diff (`std.rs` / ext / `tp` / repo) | Types checked | Types same | Types unknown | Types different | Time | Peak RSS |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `regex` | 128 | 51,270 | 43,755 (85.34%) | 111 (0.22%) | 7,404 (14.44%) | 7,397 / 2 / 0 / 5 | 38,938 | 38,279 (98.31%) | 309 (0.79%) | 350 (0.90%) | 7.13s | 44.8 MB |
| `rayon` | 136 | 37,921 | 30,431 (80.25%) | 305 (0.80%) | 7,185 (18.95%) | 7,139 / 4 / 0 / 42 | 25,129 | 21,722 (86.44%) | 1,453 (5.78%) | 1,954 (7.78%) | 5.31s | 54.4 MB |
| `hyper` | 82 | 40,230 | 30,628 (76.13%) | 215 (0.53%) | 9,387 (23.33%) | 9,384 / 1 / 0 / 2 | 30,819 | 28,911 (93.81%) | 1,071 (3.48%) | 837 (2.72%) | 6.92s | 53.6 MB |
| `axum` | 38 | 12,655 | 9,848 (77.82%) | 128 (1.01%) | 2,679 (21.17%) | 2,611 / 41 / 0 / 27 | 8,099 | 7,419 (91.60%) | 204 (2.52%) | 476 (5.88%) | 5.86s | 62.2 MB |
| `diesel/diesel_src` | 119 | 28,516 | 24,981 (87.60%) | 257 (0.90%) | 3,278 (11.50%) | 3,157 / 0 / 0 / 121 | 10,272 | 8,953 (87.16%) | 506 (4.93%) | 813 (7.91%) | 6.56s | 44.9 MB |
| `ra/hir-def` | 44 | 52,347 | 45,122 (86.20%) | 554 (1.06%) | 6,671 (12.74%) | 6,071 / 22 / 0 / 578 | 40,220 | 37,637 (93.58%) | 1,563 (3.89%) | 1,020 (2.54%) | 6.06s | 72.4 MB |
| `ra/syntax` | 34 | 45,784 | 36,076 (78.80%) | 46 (0.10%) | 9,662 (21.10%) | 9,357 / 7 / 0 / 298 | 29,091 | 28,601 (98.32%) | 300 (1.03%) | 190 (0.65%) | 2.55s | 68.9 MB |

Notes:
- `std.rs` = synthetic `langserve:/std.rs` / `langserve:/prelude.rs` path diffs (expected in `--mode source`).
- `ra/hir-def` (578) and `ra/syntax` (298) `repo` def diffs are predominantly vendored crates (`la-arena`, `text-size`, `smol_str`) resolved to `rust-analyzer/lib/...` while `rustc` pointed to `/opt/cargo/registry/src/...`.
- `tp` (`type parameter:1` builtin diffs) dropped from 27 (W1) to **0** across all 7 snapshots.

## Progression (Wave 1 → Wave 4)

| Crate | Types same W1 → W4 | Defs same W1 → W4 |
|---|---|---|
| `regex` | 97.11% → **98.31%** (+1.20%) | 85.31% → **85.34%** (+0.03%, repo diffs 9 → 5) |
| `rayon` | 78.93% → **86.44%** (+7.51%) | 79.88% → **80.25%** (+0.37%, unk 1.18% → 0.80%) |
| `hyper` | 91.48% → **93.81%** (+2.33%) | 76.08% → **76.13%** (+0.05%, repo diffs 2) |
| `axum` | 89.13% → **91.60%** (+2.47%) | 77.19% → **77.82%** (+0.63%, unk 1.61% → 1.01%) |
| `diesel/diesel_src` | 84.18% (W2) → **87.16%** (+2.98%) | 87.60% → **87.60%** |
| `ra/hir-def` | 93.40% (W2) → **93.58%** (+0.18%) | 86.20% → **86.20%** |
| `ra/syntax` | 97.96% (W2) → **98.32%** (+0.36%) | 78.80% → **78.80%** |

## Fixes Landed (Waves 1–4)

- **Wave 1 (`f4406ad`)**:
  - `tests/parity/parity.py`: move `shutil.rmtree(top)` into `finally:` in `names_rust` so definition line numbers are computed before temp dir deletion.
  - `engine/sem/relate.blood` + `engine/sem/rust_ty.blood` (`pub fn Q.rust_supers`): restrict Rust `implementations` to `K_INTERFACE`, verify `q.rust_impl_trait(r) == t`, and use `q.rust_supers` instead of `q.py_bases`.
- **Wave 2 (`d2f64d8`)**:
  - `engine/syn/rust.blood`: skip bracketed groups (`()`, `[]`, `{}`) in `rust_tparams` (`FnOnce(&[f32], &[f32], &mut [f32])` no longer binds `f32`/`mut` as local type parameters).
  - `engine/sem/rust_tab.blood`: print trait generic arguments (stripping trailing defaults) in `R_PROJ` (`<C as Consumer<<I as ParIter>::Item>>::Result`).
  - `engine/sem/rust.blood`: locate declaring type-parameter token in already-loaded item header (`DEF_AT`) instead of returning `Hit.builtin("type parameter", ...)`.
  - `tests/parity/parity.py`: balanced-delimiter normalization for nested `closure fn(...)`, `for<...>`, lifetime comma cleanup, and `{async block@...}` vs `impl Future<...>`, plus reporting `(N bare generic / fn item)` separately without hiding semantic diffs.
- **Wave 3 (`03fec76`)**:
  - `engine/syn/file.blood`, `engine/syn/rust.blood`, `engine/idx/cache.blood` (`SNAP_VERSION` 64 → 65), `engine/sem/rust_solve.blood`: record `pub(crate)` (`S_CRATE`) and `pub(self)`/`pub(super)`/`pub(in ...)` (`S_VIS_MOD`), skip inaccessible inherent methods in `Q.rs_own_method` (`shut`) while still checking `Q.rs_trait_method` on the same step, and reject definitely-unsized `R_SLICE`/`R_STR`/`R_DYN` against type parameters without `?Sized` (`Q.rs_sized_ok`).
  - `engine/sem/rust_api.blood`: fix fixed-width integer `{from,to}_{be,le,ne}_bytes` signatures from `[u8; _]` to `[u8; 1/2/4/8/16]` (`[Self; 1]` for `u8`), leaving `isize`/`usize` as `[u8; _]`.
  - `engine/sem/rust_tab.blood`: strip trailing default trait type arguments in `Q.rs_show_bounds` (fixes `dyn QueryFragment<DB, NotSpecialized>` → `dyn QueryFragment<DB>` in `diesel`).
  - `engine/sem/rust_mac.blood`: `rsm_lex` preserves `///`/`//!`/`/**`/`/*!` doc comments inside `macro_rules!` bodies by rewriting them to `#[doc = "..."]` / `#![doc = "..."]` (fixes infinite recursion in `axum`'s `top_level_handler_fn!`).
- **Wave 4**:
  - `engine/sem/rust_solve.blood`:
    - Coherence rule in `Q.rs_by_impls`: when a concrete-head impl matches uniquely and only uncertain blanket impls collide (e.g. `impl<T> IntoParallelIterator for Range<T>` vs `impl<T: ParallelIterator> IntoParallelIterator for T`), select the concrete impl.
    - Associated-type bound lookup for `R_PROJ` (`Q.rs_proj_bounds`, `Q.rs_own_bounds`, `Q.rs_select_now`, and `q.rs_norm(b.1)` in `Q.rs_project`), resolving `<<impl IntoIterator<Item = Attr> as IntoIterator>::IntoIter as Iterator>::Item` → `Attr` (`ra/syntax`) and `BelongsTo::ForeignKey` (`diesel`).
  - Added 4 `rustc`-verified spec tests in `tests/spec/rust/`: `names_where_wrapper_trait`, `names_impl_into_iter_proj`, `names_dyn_default_trait_arg`, `names_str_custom_index`.

## Trait Implementation Resolution

- `regex` `Automaton`: **3 of 3** impls found; `Automaton::pattern_len`: **3 of 3** impl methods found.
- `rayon` `ParallelIterator`: **146** impls returned (**95/95** non-macro direct + **51** `IndexedParallelIterator` subtrait impls; 0 false positives; only 2 macro template lines absent).
- `hyper` `struct Body`: returns `[]` (fixed from 4 bogus `impl http_body::Body` blocks in Wave 1).

## Top Remaining Gaps (After Wave 4)

- **`regex`**: bare generic `Vec` on type annotations (56x), `PoolGuard` `dyn Fn()` auto-trait/fallback `fn()` repr (37x; legacy `rust_ty.blood:305-334`), HRTB `for<'a,...>` / `dyn Configurable` in `regex-cli` (29x), custom `Index<StateID>` (`dfa_id: _`, 25x).
- **`rayon`**: bare generic `Vec` on type annotations (382x), `Vec<_>` / `k: _` in macro-expanded `BTreeMap`/`delegate_iterator!` tests (381x / 164x), nightly `test::Bencher` (92x).
- **`hyper`**: external/async `hyper::Error` & `bytes::Bytes` / `Poll<()>` cascades (88x / 62x / 45x), nightly `test::Bencher` (63x), `pin-project` `Projection` (33x).
- **`axum`**: `Router<_>` vs `Router` default type arg inference (76x), `proc_macro::TokenStream` (31x), `pin-project` `RouterInner` (21x).
- **`diesel/diesel_src`**: `libsqlite3-sys` C FFI types `sqlite3` / `SQLITE_OK` / `sqlite3_result_text` (331x+).
- **`ra/hir-def`**: `bitflags!` generated `AttrFlags` (171x), `base_db::CrateDisplayName` / `triomphe::Arc` external deps (155x+), `impl Display + '_` vs `impl Display` (56x), `Option<&CfgOptions>` vs `Option<CfgOptions>` (47x).
- **`ra/syntax`**: type alias `SyntaxElement` / `SyntaxNode` expansion vs alias name (39x), `&str[TextRange]` via `text-size` `Index<TextRange>` (27x), `rowan::TextSize` (19x).

## Verification (Wave 4)

- `blood check`: `ok: check`
- `blood test rust`: `6/6 passed`
- `python3 tests/good/run.py build/langserve-opt`: `78 cases: 77 accepted, 1 known to be rejected, 0 newly rejected, 20 mended`
- `python3 tests/errors/score.py build/langserve-opt tests/spec/rust`: `242 projects, 119/290 errors caught, 0 false, 248/260 types, 22/22 definitions, 0 crashes` (all 15 `names_*` spec tests pass **100%**)
- `python3 tests/oss/sweep.py build/langserve-opt /home/antigravity/oss`: `guava` 6/0/0, `ripgrep` 0/0/0, `tokio` 0/0/0, `serde` 0/0/0

## Not Tested

- `bevy` (not cloned to avoid heavy disk/build overhead on a shared 4-core VM already at load avg 13+).
- `diesel` workspace crates requiring `libpq` / `libmysqlclient` C headers (snapshotted `diesel/src` with `--features sqlite,postgres_backend,mysql_backend`).
- `build`/`auto` modes with cargo metadata and external crates loaded (all comparisons used `--mode source`).
- Diagnostics parity, borrow checking, exhaustiveness, const eval, and item rules.
