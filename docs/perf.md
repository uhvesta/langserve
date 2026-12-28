# Performance: where it stands and what is worth mending

Measured 2026-12-27 on the branch point (`0f53bc9`), Apple arm64, 10 cores, 16 GB, Blood 0.0.25. Other agents
were using the machine (load 4 to 139): **wall times are provisional**; CPU seconds, peak RSS and samples are
what to trust, and CPU seconds too rise under load. Times come from the release build `build/old`, profiles
from the same sources built with `--symbols` and `sample`d. Nothing under `engine/`, `adapters/` or `cli/`
was changed.

## Repeat it

```sh
blood build app.main -o build/langserve
export GOROOT=... JAVA_HOME=... VIRTUAL_ENV=...      # what a user of those languages has
python3 tests/perf/bench.py build/langserve ~/oss-parity/{tokio,ruff} --work /tmp/bench -o a.json
python3 tests/perf/bench.py build/langserve REPO... --against OLD        # alternates the two
python3 tests/perf/bench.py build/langserve REPO... --kept-shim --phases warm,edit   # see item 1
python3 tests/perf/bench.py --table a.json b.json
```

Profiles: `blood build app.main --symbols -o build/sym`, start `check`, then `sample <pid> 400 1 -mayDie -file out`;
`blood` allocates through its own runtime, so read allocation cost from the samples, not from a `malloc` count.

`tests/perf/positions.json` holds the hover position of each repository. One process is measured at a
time and stopped above 5 GiB RSS or when the machine runs short. `serve` is asked for mode `source`
(the default, `auto`, would run build tools in the read-only checkouts).

Toolchains in the table: Go with GOROOT; Java with JDK 24 only for commons-lang (`java-nojdk`: without);
Python without a virtual environment (Homebrew 3.15's library); Rust with the machine's own.
2 or 3 runs, medians. `check` means `check` with nothing cached. The spread of CPU and RSS between runs
was almost always under 3%.

## The table

| repository | check: wall / CPU / RSS MB | of which open ms | check after one edit, as shipped: wall / CPU | the same with results kept (shim) | cold hover: first right s | cold: all checked s / CPU / RSS | warm hover: s / RSS | load |
|---|---|---|---|---|---|---|---|---|
| requests (py) | 0.16 / 0.17 / 40.38 | 9.00 | 0.11 / 0.16 | - | 0.08 +-0.02 | 0.22 / 0.23 / 59.97 | 0.08 / 35.64 | 12-12 |
| django (py) | 1.13 / 3.70 / 386 | 470 | 0.66 / 3.68 | 0.18 / 0.46 | 0.65 +-0.01 | 3.85 / 3.85 / 115 | 0.21 / 69.05 | 6-7 |
| cpython (py) | 1.49 / 7.92 / 566 | 204 | 1.24 / 7.41 | 1.30 / 7.46 (nothing reused) | 0.25 +-0.01 | 6.27 / 6.83 / 147 | 0.06 / 71.91 | 6-7 |
| lo (go) | 0.11 / 0.32 / 65.03 | 13.00 | 0.10 / 0.30 | - | 0.03 +-0.00 | 0.16 / 0.32 / 53.53 | 0.02 / 17.12 | 4-4 |
| hugo (go) | 0.30 / 0.88 / 97.97 | 91.00 | 0.18 / 0.81 | 0.06 / 0.20 | 0.13 +-0.00 | 0.68 / 1.09 / 83.55 | 0.03 / 26.41 | 4-7 |
| prometheus (go) | 0.25 / 0.99 / 169 | 58.00 | 0.20 / 0.89 | 0.04 / 0.08 | 0.09 +-0.01 | 0.89 / 1.37 / 133 | 0.04 / 27.62 | 4-6 |
| kubernetes (go) | 3.14 / 9.41 / 443 | 1938 | 1.27 / 7.98 | - | 2.00 +-0.02 | 11.07 / 20.27 / 393 | 0.32 / 219 | 4-4 |
| gson (java-nojdk) | 0.10 / 0.22 / 26.41 | 13.00 | 0.10 / 0.20 | - | 0.03 +-0.01 | 0.20 / 0.22 / 25.16 | 0.02 / 17.88 | 12-12 |
| commons-lang (java) | 0.60 / 1.24 / 64.46 | 25.00 | 0.56 / 1.17 | 0.02 / 0.04 | 0.04 +-0.00 | 1.00 / 1.13 / 51.66 | 0.03 / 25.48 | 4-8 |
| guava (java-nojdk) | 1.47 / 5.59 / 97.72 | 135 | 1.39 / 5.27 | 0.08 / 0.24 | 0.17 +-0.01 | 4.93 / 5.27 / 79.89 | 0.04 / 49.00 | 7-21 |
| regex (rs) | 0.40 / 0.72 / 97.25 | 37.00 | 0.38 / 0.68 | 0.07 / 0.09 | 0.07 +-0.00 | 0.71 / 0.80 / 73.47 | 0.06 / 44.11 | 7-13 |
| serde (rs) | 0.39 / 0.54 / 77.36 | 22.00 | 0.39 / 0.53 | - | 0.07 +-0.00 | 0.52 / 0.56 / 71.31 | 0.06 / 43.14 | 15-15 |
| ripgrep (rs) | 0.42 / 0.63 / 87.23 | 30.00 | 0.49 / 0.68 | 0.08 / 0.10 | 0.07 +-0.00 | 0.71 / 0.76 / 74.84 | 0.07 / 42.94 | 8-14 |
| tokio (rs) | 1.78 / 3.68 / 225 | 56.00 | 1.77 / 3.66 | 0.08 / 0.10 | 0.09 +-0.00 | 3.00 / 3.23 / 153 | 0.05 / 47.39 | 6-15 |
| diesel (rs) | 4.58 / 10.64 / 561 | 180 | 4.40 / 10.56 | - | 0.22 +-0.01 | 9.08 / 9.46 / 305 | 0.09 / 53.77 | 8-11 |
| ruff (rs) | 5.53 / 23.99 / 515 | 398 | 5.17 / 24.34 | 0.36 / 0.59 | 0.53 +-0.02 | 17.33 / 17.82 / 359 | 0.19 / 96.88 | 6-8 |
| rust-analyzer (rs) | 4.54 / 12.46 / 445 | 118 | 4.11 / 11.84 | - | 0.25 +-0.00 | 12.97 / 13.39 / 253 | 0.17 / 66.04 | 6-7 |
| skylib (bzl) | 0.08 / 0.12 / 29.08 | 11.00 | 0.07 / 0.10 | - | 0.10 +-0.01 | 0.38 / 0.43 / 29.20 | 0.10 / 19.92 | 12-12 |

guava with the JDK (from the log of a run that did not finish): check 1.89 s wall, 7.9 s CPU, 117 MB;
all checked through `serve` 7.4 s wall, 7.5 s CPU, 96 MB.

Of these repositories no run crashed, hung, passed 5 GiB or ran out of memory. The largest peak was 575 MB (cpython). No hover
answer was taken back, and in every cold and warm hover the first answer was already the final one. That
is one position per repository, so it says little about answers in general.

## The giant repositories

Shallow clones, `check` with nothing cached on the baseline (`scratchpad/mega/run.py`, GOROOT, JDK 24 and a venv
set; load 50-140, so wall times say little). Lines are newline counts of the main language, tests and generated
code included.

| repository | files | M lines | CPU s | peak RSS GiB | CPU s per M lines |
|---|---|---|---|---|---|
| azure-sdk-for-go | 16.9k | 6.7 | 11 | 0.44 | 1.6 |
| google-cloud-go | 23.8k | 9.6 | 17 | 1.69 | 1.8 |
| scion (Go) | 14.6k | 6.5 | 25 | 0.51 | 3.8 |
| netbeans (Java) | 39.1k | 7.9 | 409 (363 again) | 0.47-0.50 | 52 |
| pytorch (Python) | 5.1k | 3.3 | 51 | 1.64 | 15 |
| aws-emulator (Rust) | 91.5k | 32.6 | over 2,116, stopped at 900 s | 1.66 | over 65 |
@@MORE@@
For comparison: kubernetes 1.6 CPU s per M lines, guava 9, commons-lang 5, tokio 19, ruff 25.

- **Grows faster than the repository**: Java (item 2: netbeans costs 5-10x more per line than guava or
  commons-lang) and Rust (items 3 and 4: aws-emulator at least 2.6x more per line than ruff).
- Go grows about linearly in time. google-cloud-go takes 4x the memory of repositories of a like size (1.69 GiB;
  kubernetes 0.44): not diagnosed.
- openjdk-jdk is left out: the baseline crashes on it (exit 101).
- Reports on these trees, not examined, and likely many of them wrong: pytorch 3,930 (3,337 `unknown-member`),
  netbeans 1,009.

First hover in a project never opened, nothing cached (two runs, load about 100):

| repository | first answer s (also the right one as far as asked) | CPU s | RSS MB |
|---|---|---|---|
| scion | 1.7, 1.5 | 2.6 | 220 |
| netbeans | 3.7, 3.5 | 5.7 | 370 |
| google-cloud-go | 2.9, 2.4 | 4.0 | 500 |

The server was stopped after the first answer here, so whether a later one would differ is not known.

## What is worth mending, in order

Shares are of busy samples (idle threads left out) in a `check` with nothing cached, unless said otherwise.
"Answers" says whether the change could change what is reported.

| # | what | measured | category | answers |
|---|---|---|---|---|
| 1 | kept results never written on macOS | 8x to 40x CPU on a re-check | duplicated work | they go live |
| 2 | Java: a scan of all files for every JDK import | 86% of netbeans | duplicated work, allocation | no |
| 3 | Rust: every declaration of a name collected again | 63% of aws-emulator, 19% of ruff | duplicated work, allocation | no, if order is kept |
| 4 | Rust: a scan of all files per type in `rs_impl_doubt` | 20% of ruff; `mentions` 18% of aws-emulator | duplicated work | should not |
| 5 | Python: `Ck.nm` searches the whole AST | 38% of cpython | duplicated work | no |
| 6 | data files: `$ref` checks walk up and search | 30% of the kubernetes check | duplicated work | no |
| 7 | Java: `Vec<Ty>` cloned and dropped | 36% of guava is allocator and refcount | allocation, interning | no |
| 8 | Go in `serve`: follows imports step by step | 39% of `serve` on kubernetes | duplicated work | no |
| 9 | `serve` checks on one core | 3x the wall time of `check` | parallelism | no |
| 10 | Rust: growing and copying vectors and strings | 14-22% of Rust checks | allocation, arenas | no |

### 1. On macOS nothing that checking found is ever kept
- `engine/idx/kept.blood:21` `own_stamp`. There is no `/proc/self/exe`, so it takes `std.os.args()[0]` for the
  program. That list has no program name (`cli/app/main.blood:4`): it starts with `check`, `--time`, `serve`.
  The stamp is 0, `world_base` (`:35`) returns 0, and `keep` (`:134`) writes nothing.
- Proof: with an empty executable named `--time` on `PATH`, the same binary writes a `.kept` file and the second
  run reports "N files as before" (`bench.py --kept-shim`).
- Worth, check after one edit, CPU: ruff 24.3 -> 0.59 s, tokio 3.66 -> 0.10, django 3.68 -> 0.46, prometheus
  0.89 -> 0.08, commons-lang 1.17 -> 0.04. RSS 517 -> 108 MB (ruff).
- Change: ask the system for the path of the running program.
- Answers: kept results become live on macOS, so `tests/same_after_edits.py` must pass there first (today it exits
  at once). A file named like the first argument is stamped in place of the program.
- Open: cpython reuses nothing even with the shim, though `.kept` is written and its `base` and names are stable.

### 2. Java: every JDK import walks all files of the project
- `engine/sem/java_decl.blood:3715` `check_java_module_read`, called for each import (`engine/sem/check.blood:423`).
  For `java.awt`, `javax.swing`, `java.sql`, `javax.xml` and a few more it loops over **all files** (`:3732`) and
  takes `base_of` of each, which clones a string (`engine/idx/index.blood:111`), to find `module-info.java`.
- netbeans (44k files, one `module-info.java`): `base_of` alone 61% of samples, the function 86%. It is O(imports
  x files): commons-lang and guava never show it.
- Change: list the `module-info.java` files once. The same loop is at `:3624` and `:3772`. Lint has nothing here.
- Answers: no.

### 3. Rust: `rs_all_named` collects every declaration of a name each time
- `engine/sem/rust_low.blood:152` over `Index.chain` (`index.blood:357`): a linked list walked into a new `Vec`,
  reversed, filtered through `rs_stray` into a second `Vec`.
- Self time of `chain`: ruff 14.5%, diesel 9.3%, tokio 9.0%. `rs_all_named` inclusive on ruff: 19%. Callers:
  `rs_assoc_fn` 45% (names like `new`), `rs_method` 29%, `rs_plain_name` 27%. A call per use and a list per
  declaration of the name: quadratic in the size of a tree.
- **At scale it is the largest cost**: on aws-emulator (91k files, 33M lines of Rust, over 2,100 CPU s, not finished),
  a 150 s window of samples has `chain` 31% self and `rs_all_named` 63% inclusive (`rs_assoc_fn` 51%), most of the
  rest under it being `rs_stray` -> `rust_rooted_at` for each candidate (35% inclusive).
- Change: index associated functions by (head of the impl's type, name), or keep the filtered list per name in the
  worker and hand out a view. Interning is not the point: names are already 32-bit hashes.
- Answers: no, as long as the order (oldest file first) stays.

### 4. Rust: who may implement a trait is searched in all files, per type
- `engine/sem/rust_solve.blood:697`, in `rs_impl_doubt`: `Index.mentioning` (`index.blood:475`) walks all files,
  externals included, and binary-searches each for the name, then asks which of those have generating macros.
- ruff: `File.mentions` is the largest self time (16%); 70% of it comes through `mentioning` from here and 27% from
  `rust_written` (`rust_check.blood:570`) under the same function.
  `rs_impl_doubt` inclusive: ruff 20%, tokio 9%, diesel 8%. It grows with files x types.
- On aws-emulator `File.mentions` is 18% self.
- `made_near` caches the result per type, but in each worker's own tables.
- Change: walk the files that have generating macros (`facts.makers`, as `rust_written` already does) and test
  those for the name. Answers: should not; what gets asked for while loading could differ, so run
  `tests/same_answers.py`.
- Two more loops over all files to look at: `rust_no_crate` (`rust_check.blood:385`, not cached), `rs_also`
  (`rust_solve.blood:72`, once per worker).

### 5. Python: the text of a name is found by searching every module
- `engine/pyt/ck.blood:368` `Ck.nm`: a map lookup, else all symbols, else **all AST nodes of all modules**
  (`:377-400`). A name that is not found returns "?" and is not remembered.
- cpython: 34% self, 38% inclusive; 89% of it from `Ck.special` (`pyt/class.blood:905`), which `inst_member`
  calls for a missing attribute only to see whether the name is `__x__`.
- Change: remember which hashes are dunder names where texts are known, or cache the miss until a module is added.
- Answers: no, if the cache is dropped when a module is added.

### 6. Data files: `$ref` targets
- `engine/plain/data_known.blood:81` computes `has_inner_id` (`:101`) for every local `$ref`, although it is only
  used when the target is missing. It walks all ancestors and searches each map for `$id` and `id` with
  `DtTree.get_in` (`data_tree.blood:118`, a linear search).
- kubernetes `check` (with GOROOT): `get_in` 42% of samples, 63% of those from `has_inner_id`, 36% from `pointer`
  (`data_schema.blood:140`). Its large OpenAPI files make it quadratic.
- Change: `let sure = to is .None && known && !odd && !has_inner_id(..)`; later a key index for large maps.
- Answers: no.

### 7. Java: types are copied wherever they go
- guava: `_tlv_get_addr` (the runtime's per-thread allocator) 15% self; allocator, copy, drop and refcount 36%
  in all (drops 17%, clones 14%, growth 5%). Own functions above them: `java_choose` 3.8%, `java_params_of`
  3.7% (`sem/java.blood:1450`, `out.clone()` from its cache), `java_binds`, `java_result`, `java_bounds`.
- Change: hand out views from `psigs` and friends, or keep parameter lists as the interned `JTy` ids that
  `sem/java_ty.blood` already has. Answers: no.

### 8. Go in `serve`: the imports are followed again in small steps
- `engine/api.blood:638` `follow` makes a new `Q` for each run of 64 files, and `serve` calls it for each step of at
  most 24. What `go_dir` found (`engine/sem/go.blood:465`, `go.dirs`) is lost with the `Q`.
- `serve` on kubernetes, sampled until all was checked (24 CPU s against 9-10 for `check`): `go_follow` 39%
  inclusive, 8% self; `go_dir` 18%. In the profile of `check` it does not show.
- Change: keep `go_dir`'s answers in the workspace until files or modules change. Category: duplicated work.
  Answers: no, if dropped on changes.
- Seen on the way: `follow` marks a file it only skimmed (`all` false) as followed, so a later step that checks it
  does not follow it in full. `check` asks for all at once. Worth a case in `tests/same_alone.py`.

### 9. `serve` checks the workspace on one core
- `cli/app/lsp.blood:453` `sweep`: `share` is 1 unless `performance = instant` (`:476`).
- All checked, `serve` against `check`, wall: ruff 17.3 / 5.5 s, rust-analyzer 13.0 / 4.5, kubernetes 11.1 / 3.1,
  diesel 9.1 / 4.6, cpython 6.3 / 1.5. It uses less memory (cpython 147 against 566 MB).
- Change: a `share` of 2 to 4 in `balanced`, after items 3, 4 and 8. Answers: should not; the order of checking
  changes, which `tests/same_answers.py` is for.

### 10. Rust: allocation and hashing
- Allocator, copy, drop: ruff 14%, diesel 20%, tokio 22%; of it growth 7-11%, mostly under `rs_try_impl`,
  `RTab.sub_in`, `rs_impls`, `chain` (item 4), `rust_in_now` and `rust_parent_now` (string copies, `Vec<u32>`
  copies). Map probes (`std.seek`) 11-14% more.
- Change: `with_capacity` or a reused buffer in `sub_in` and `rs_try_impl`; `region` arenas for the tables of one
  body would at most save the drop and free share (4-6%). Do 3 and 4 first. Answers: no.

### Arenas, interning, SIMD: the judgement
- **SIMD**: not now. Lexing and parsing are under 1% of a Rust or Java check, 3% of kubernetes', 4% of its `serve`.
  `std.bytes.find_byte` (SIMD) is already used for comments and `go_follow`.
- **Interning**: names are hashes already (`syn/lex.blood:154`), Java types are interned per worker. The one place
  where it pays is item 7.
- **Arenas**: only for the drop and free share of items 7 and 10; std has `region` and `std.arena.Arena`.
- **Duplicated work** is where nearly everything is: items 1 to 6 and 8.

### Smaller, or not seen in any profile
- **Opening** parses all before the first answer (`api.blood:411`): 1.9 s of kubernetes' 2.0 s first cold hover,
  0.32 s with the parse snapshot. On giant trees it is 1.5 to 3.7 s (above).
- `go_kin` O(M*U) (`proj/scan.blood:125`), about 1,400 `go.mod` reads on kubernetes: not in any sample of note.
- `go_config`'s five loops (`sem/go.blood:317`), the `Unit` copy (`goc/decl.blood:375`), `Gc.init_cycles`
  (`:757`), the `c.diags` clone (`:532`): none shows among the top functions of any profile.

## `blood lint` against the profiles

136 findings are about speed (`clone_in_loop` 41, `needless_clone` 60, `while_push_grow` 30, the rest 5). 18 are
in a function with 0.3% of self samples or more in one of the profiles, all of them `while_push_grow` in Java:

| function (`engine/sem/java.blood`) | lines | guava self / inclusive |
|---|---|---|
| `java_binds` | 2018, 2046, 2093, 2106, 2171, 2211, 2214, 2225, 2228 | 1.3% / 41% |
| `java_type_at` | 3834 | 0.9% / 7% |
| `java_want` | 2419-2520 (6 places) | 0.6% / 37% |
| `java_file_has_lombok`, `java_imports` (`java_ty.blood:764`) | 898, 764 | 0.3% |

They are inside item 7's growth share (5% of guava in all), so worth little alone. The other 118 are in functions
that do not show (many in the C, Objective-C and Swift code, which was not profiled). No `clone_in_loop` or
`needless_clone` is in a hot function: **the expensive copies are ones lint does not see** (`Vec<Ty>` out of a
cache, `base_of`, `chain`).

## Allocations

A first count with a `malloc` interposer showed few calls, under a million per repository. **That count was
misleading**: Blood's runtime has its own allocator on top of `malloc` (`std.rt.cache_take`, `slab_holds`), so most
allocations never reach it. The profile shares above are the measure. No count of Blood's own allocations was
taken (`blood profile --alloc` was not tried).

## Still to do
- Repeat the wall times on a quiet machine.
- cpython's missing reuse (item 1), and why kubernetes' `serve` costs twice `check` beyond `follow`.
- openjdk-jdk, once it no longer crashes; the giant trees that were not reached.

## Seen on the way (correctness, not speed)

- **Without a Go toolchain, correct Go is reported broken.** With no `go` and no GOROOT, `check` reports
  "missing return" 32 times in hugo and 10 in prometheus, with GOROOT 2 and 0. The two looked at
  (`hugo/cache/dynacache/dynacache_test.go:173`, `prometheus/promql/engine.go:1183`) end in `panic(...)`.
- Other reports on repositories that build, not examined (some trees hold deliberately broken fixtures):
  ruff 7391 errors, cpython 334, kubernetes 55 (without GOROOT), guava 53, hugo 5 and prometheus 5 (with).
