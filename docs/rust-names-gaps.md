# Rust Names, Types, and Trait Impl Parity Report

Measured with `rustc 1.100.0 (0ef1bc386 2026-11-09)` (`tests/parity/parity.py names rust`) and `build/langserve-opt` (release build, `--mode source`, `LANGSERVE_NO_CACHE=1`) on four Rust workspaces cloned shallowly to `/home/antigravity/oss-rust/`.

## Per-Crate Results

| Crate | Files | Names checked | Defs same | Defs unknown | Defs different | Defs diff breakdown (`std.rs`/ext/`type parameter`/repo) | Types checked | Types same | Types unknown | Types different | Time | Peak RSS |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `regex` | 128 | 51,270 | 43,739 (85.31%) | 124 (0.24%) | 7,407 (14.45%) | 7,396 / 2 / 0 / 9 | 38,938 | 37,812 (97.11%) | 330 (0.85%) | 796 (2.04%) | 4.29s | 46.4 MB |
| `rayon` | 136 | 37,921 | 30,290 (79.88%) | 448 (1.18%) | 7,183 (18.94%) | 7,125 / 4 / 6 / 48 | 25,129 | 19,835 (78.93%) | 2,541 (10.11%) | 2,753 (10.96%) | 2.87s | 60.1 MB |
| `hyper` | 82 | 40,230 | 30,607 (76.08%) | 217 (0.54%) | 9,406 (23.38%) | 9,379 / 6 / 19 / 2 | 30,819 | 28,194 (91.48%) | 1,081 (3.51%) | 1,544 (5.01%) | 4.64s | 54.1 MB |
| `axum` | 38 | 12,655 | 9,769 (77.19%) | 204 (1.61%) | 2,682 (21.19%) | 2,612 / 41 / 2 / 27 | 8,099 | 7,219 (89.13%) | 273 (3.37%) | 607 (7.49%) | 4.32s | 53.2 MB |

Saved snapshots:
- `tests/parity/snapshots/names-rust-regex-1.json.gz` (383 KB)
- `tests/parity/snapshots/names-rust-rayon-1.json.gz` (282 KB)
- `tests/parity/snapshots/names-rust-hyper-1.json.gz` (329 KB, recorded with `--features full`)
- `tests/parity/snapshots/names-rust-axum-1.json.gz` (109 KB)

## Trait Implementation Resolution

Tested via LSP `textDocument/implementation` and `textDocument/definition`:

- **`regex` `Automaton` trait** (`regex-automata/src/dfa/automaton.rs:108`): **3 of 3** impls found (`&'a A`, `dense::DFA<T>`, `sparse::DFA<T>`).
- **`regex` `Automaton::pattern_len`** (`regex-automata/src/dfa/automaton.rs:827`): **3 of 3** impl methods found (`automaton.rs:1909`, `dense.rs:3225`, `sparse.rs:1173`).
- **`regex` trait method call `dfa.pattern_len()`** (`regex-cli/cmd/debug/dfa.rs:78`): resolves to `dense.rs:3021` (`pub(crate) fn pattern_len` inherent method, inaccessible from `regex-cli`) instead of `Automaton::pattern_len` (`automaton.rs:827` / impl `dense.rs:3225`). Spec test: `tests/spec/rust/names_visibility_inherent_vs_trait`.
- **`rayon` `ParallelIterator` trait** (`src/iter/mod.rs:359`): **146** impls returned — **95 of 95** non-macro direct `ParallelIterator` impls plus **51** `IndexedParallelIterator` subtrait impls (0 false positives). Only the 2 `macro_rules!` template lines (`src/delegate.rs:15`, `src/iter/multizip.rs:183`) are absent.
- **`hyper` `struct Body`** (`examples/single_threaded.rs:35`): **Before fix**, returned **4 bogus** `impl http_body::Body` blocks because `engine/sem/relate.blood` matched any `K_IMPL` whose trait text contained `"Body"` as a word without checking `K_INTERFACE` or `q.rust_impl_trait(r) == t`. **After fix**, returns **`[]`**.

## Fixes Made

1. **`tests/parity/parity.py` (`names_rust`)**: Moved `shutil.rmtree(top, ignore_errors=True)` into a `finally:` block after iterating `got`. Previously it deleted the temporary compiled checkout before calling `text(path).count(b"\n", 0, off) + 1`, turning all in-repo definition line numbers into `1`.
2. **`engine/sem/relate.blood` + 1-word export in `engine/sem/rust_ty.blood` (`pub fn Q.rust_supers`)**:
   - In `Q.implementations`: return early for non-`K_INTERFACE` Rust types (prevents `struct Body` from returning `impl http_body::Body` blocks).
   - In `Q.subtypes`: for Rust `K_IMPL`, verify `q.rust_impl_trait(r) == t` instead of accepting any word match in `z.ty`.
   - In `Q.subtypes`: for Rust `K_INTERFACE`, check `q.rust_supers(is)` instead of calling `q.py_bases(is)`.

## Definition Gaps (Ordered by Frequency, Combined Across 4 Crates)

| Count | Category | Breakdown (`regex`/`rayon`/`hyper`/`axum`) | Notes |
|---:|---|---|---|
| 26,512 | Synthetic stdlib path (`langserve:/std.rs`, `langserve:/prelude.rs`) | 7,396 / 7,125 / 9,379 / 2,612 | Expected in source mode without stdlib source paths; accounts for 99.4% of all "different" definitions. |
| 563 | Unknown repo item | 53 / 315 / 58 / 137 | Macro-generated items (e.g. `axum::routing::get` via recursive `top_level_handler_fn!`: 61x), `rayon` macro/trait chains (`collect`, `map`, `len`, `T`/`K`/`V`), `pin-project` fields (`this`: 21x). |
| 430 | Unknown external/stdlib/test item | 71 / 133 / 159 / 67 | Nightly `test::Bencher` (76x+), `proc_macro::TokenStream` (24x), `serde` traits (`DeserializeOwned`, `Serialize`), stdlib methods (`ready`, `poll`, `unwrap`). |
| 86 | Real repo definition mismatch | 9 / 48 / 2 / 27 | `rayon` macro-arg generic param scope leakage (`K`/`V`/`T` pointing to previous macro call: 32x), `rayon` `f32` in `FnOnce(&[f32], &[f32], &mut [f32])` parsed as local variable (5x), `axum` `TypedPath` derive vs trait (22x), `regex` `pub(crate)` inherent method chosen over trait method (`pattern_len`: 4x). |
| 53 | External crate / re-export path diff | 2 / 4 / 6 / 41 | `axum_core::extract::Request` / `Response` type aliases resolved through to `http-1.5.0` instead of the alias (`26x`); `serde` derive vs trait (`11x`); `futures_util` `poll` (`5x`); `syn::Ident` (`5x`). |
| 27 | Type parameter returns builtin `type parameter:1` | 0 / 6 / 19 / 2 | `engine/sem/rust.blood:1059` returns `Hit.builtin("type parameter", ...)` because `Sym.tparams` stores hashes without byte offsets (`hyper` `type Result<T>` / `Dispatcher<T, B>`). |

## Type Gaps (Ordered by Frequency, Combined Across 4 Crates)

| Count | Category | Breakdown (`regex`/`rayon`/`hyper`/`axum`) | Semantic vs Formatting |
|---:|---|---|---|
| 2,256 | Unresolved type (external dep / macro / cascade) | 142 / 1,122 / 785 / 207 | Semantic (missing external deps in source mode such as `cgmath`, `num`, `http`, `tower`, `hyper` errors, macro expansions). |
| 1,290 | Other type difference | 128 / 473 / 527 / 162 | Mixed (e.g. match ergonomics `&NFA` vs `NFA`, alias vs underlying, `Infallible` vs `!`). |
| 1,201 | Closure repr (`{closure@...}` vs `closure fn(...)`) | 325 / 451 / 298 / 127 | Formatting (`parity.py` `plain()` only normalizes bare `{closure@...}`). |
| 995 | Partial generic hole (`Vec<_>`, `Router<_>`, `Result<T, _>`) | 27 / 732 / 107 / 129 | Semantic (inference leaves a type argument as `_`). |
| 793 | Bare generic name on type annotation (`Vec`, `Arc`, `Option`, `Request`) | 108 / 505 / 130 / 50 | Trace/formatting (`rustc` prints instantiated type on the type path segment; `rust_bare` misses or prints bare name). |
| 604 | `rayon` `Range` / `ParallelIterator` chain (`into_par_iter`) | 0 / 604 / 0 / 0 | Semantic (cascades `_` through `.fold_chunks()`, `.map()`, `.collect()`). |
| 328 | Associated projection drops trait args (`<C as Consumer>::Result`) | 1 / 312 / 9 / 6 | Semantic (`<C as Consumer<<I as ParallelIterator>::Item>>::Result` drops trait type args). |
| 235 | Async block repr (`{async block@...}` vs `impl Future`) | 0 / 0 / 206 / 29 | Formatting. |
| 228 | HRTB `for<'a>` repr dropped | 83 / 77 / 53 / 15 | Formatting / signature fidelity. |
| 219 | Fn item `{...}` vs fn ptr/sig | 2 / 49 / 89 / 79 | Formatting / representation. |
| 169 | Nightly `test::Bencher` | 14 / 92 / 63 / 0 | Missing nightly `test` crate in source mode. |
| 99 | `pin-project` generated `Projection` type | 0 / 0 / 99 / 0 | Proc-macro generated type not expanded in source mode. |
| 88 | `dyn` trait object auto-traits/repr diff | 58 / 0 / 26 / 4 | Formatting (`Send + Sync + UnwindSafe + RefUnwindSafe`). |
| 73 | Reference to unknown (`&_` / `&mut _`) | 23 / 40 / 4 / 6 | Semantic (inner type unresolved). |
| 53 | Array const length dropped (`[u8; _]` vs `[u8; 4]`) | 18 / 3 / 32 / 0 | Semantic (`slice[..4].try_into().unwrap()` loses const length `4`). |
| 34 | Custom `Index<SmallIndex/StateID>` / builder types | 34 / 0 / 0 / 0 | Semantic (indexing `Vec<StateID>` by `StateID` yields `_`). |
| 31 | `proc_macro::TokenStream` | 0 / 0 / 0 / 31 | Missing `proc_macro` crate in source mode. |
| 28 | Int literal fallback `i32` vs `usize` | 9 / 19 / 0 / 0 | Semantic (`Match::must(0, 0..4)` infers `Range<i32>` instead of `Range<usize>`). |

## Minimal Spec Tests Added (`tests/spec/rust/`)

1. `names_fnonce_slice_prim` — `FnOnce(&[f32], &[f32], &mut [f32])` binds 2nd `f32` as a local variable and points 3rd `f32` to it (from `rayon/rayon-demo/src/matmul/mod.rs:375`).
2. `names_macro_arg_generic_scope` — adjacent `macro_rules!` calls sharing generic names `K, V` (from `rayon/src/collections/btree_map.rs:24`).
3. `names_visibility_inherent_vs_trait` — workspace call skips `pub(crate)` inherent method for visible trait method (from `regex/regex-cli/cmd/debug/dfa.rs:78`). **Currently fails `score.py` (reproduces bug).**
4. `names_alias_def_vs_target` — constructor call through type alias points to alias declaration (from `axum/axum-core/src/ext_traits/request.rs:297`).
5. `names_index_custom_type` — indexing `Vec<T>` with custom `Index<Id>` impl (from `regex/regex-automata/src/dfa/onepass.rs:626`).
6. `names_range_trait_method` — trait method on `Range<i32>` via bounded impl (from `rayon/src/iter/fold_chunks.rs:169`).
7. `names_try_into_array_len` — array length propagation into `slice[..4].try_into().unwrap()` (from `regex/regex-automata/src/util/look.rs:459`). **Currently fails `score.py` (reproduces bug).**
8. `names_assoc_proj_trait_args` — associated type projection preserves generic trait args (from `rayon/src/iter/blocks.rs:84`). **Currently fails `score.py` (reproduces bug).**
9. `names_macro_generated_item` — recursive `macro_rules!` generating top-level `pub fn` (from `axum/axum/src/routing/method_routing.rs:105,442`). **Currently fails `score.py` (`variable r: _`, reproduces bug).**
10. `names_int_fallback_range_arg` — integer literals in `Range` argument infer `usize` from callee (from `regex/regex-automata/tests/gen/sparse/mod.rs:9`).
11. `names_type_alias_param_def` — type parameter use in `type Alias<T, B> = Wrap<T, B>` points to declaration (from `hyper/src/client/conn/http1.rs:20`). **Currently fails `score.py` (`[]`, reproduces bug).**

## Verification

- `blood check`: `ok: check`
- `python3 tests/good/run.py build/langserve-opt`: `78 cases of good code: 77 accepted, 1 known to be rejected, 0 newly rejected, 20 mended`
- `python3 tests/errors/score.py build/langserve-opt tests/spec/rust`: `238 projects, 119 of 290 errors caught, 0 false, 240 of 255 types, 20 of 22 definitions, 0 crashes` (up from 227 projects, 236 of 248 types, 18 of 18 definitions)
- `python3 tests/oss/sweep.py build/langserve-opt /home/antigravity/oss`: `guava` 6/0/0 (4.5s), `ripgrep` 0/0/0 (1.3s), `tokio` 0/0/0 (20.2s), `serde` 0/0/0 (3.4s)

## Not Tested

- `diesel` (skipped to keep snapshot recording and analysis bounded within time).
- `axum` examples/tests not covered by the 38 files compiled and sampled in `names-rust-axum-1.json.gz`.
- `build` / `auto` modes with cargo metadata and external crates loaded (all measurements used `--mode source`).
- `regex`, `rayon`, `hyper`, and `axum` with `LANGSERVE_NO_CACHE=0` (warm cache behavior) or `efficient`/`instant` performance modes.
- Diagnostics parity (planted-mistake snapshots), borrow checking, exhaustiveness, const eval, and item rules (out of scope per priority order).
- `verify.py` cannot verify `//^ def:` inside workspaces (`names_visibility_inherent_vs_trait`) or on type parameters / macro-arg tokens (`names_macro_arg_generic_scope`, `names_type_alias_param_def`), nor `//^ type:` on type-position primitives (`names_fnonce_slice_prim`). All 11 projects compile with `rustc 1.100.0`.
