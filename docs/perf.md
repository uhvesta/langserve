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
| aws-sdk-go-v2 (Go) | 34.4k | 20.7 | 45 | 1.28 | 2.2 |
| aws-emulator (Rust) | 91.5k | 32.6 | over 2,116, stopped at 900 s | 1.66 | over 65 |
For comparison: kubernetes 1.6 CPU s per M lines, guava 9, commons-lang 5, tokio 19, ruff 25.

- **Grows faster than the repository**: Java (item 2: netbeans costs 5-10x more per line than guava or
  commons-lang) and Rust (items 1 and 5: aws-emulator at least 2.6x more per line than ruff).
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

## Against the floor: reading the files

The yardstick: a whole run near 2x the time of only reading the files. The floor is `scratchpad/readbench/r`
with 10 threads, files cached (read only, best of 3 by CPU; hashing every word adds up to 45%), over the
files of the repository's main language. Opening is `status` with nothing cached; the check is the table above
(load 4-15) and the baseline results for the giants. **The floors and `status` were measured at load 180-250**,
so wall ratios are rough; CPU ratios are the better guide. "-" where the floor is under 30 ms.

| repository | files / GB | floor wall / CPU s | open wall / CPU s | open over floor wall / CPU | check wall / CPU s | check over floor wall / CPU |
|---|---|---|---|---|---|---|
| cpython | 2387 / 0.04 | 0.08 / 0.11 | 0.89 / 0.77 | 11 / 7.0 | 1.49 / 7.92 | 19 / 72 |
| django | 2943 / 0.02 | 0.10 / 0.09 | 1.26 / 0.52 | 13 / 5.8 | 1.13 / 3.70 | 11 / 41 |
| requests | 37 / 0.00 | 0.01 / 0.00 | 0.05 / 0.02 | - / - | 0.16 / 0.17 | - / - |
| hugo | 966 / 0.01 | 0.04 / 0.03 | 0.30 / 0.23 | 7.4 / 7.7 | 0.30 / 0.88 | 7.5 / 29 |
| kubernetes | 18397 / 0.20 | 0.80 / 0.92 | 4.14 / 3.46 | 5.2 / 3.8 | 3.14 / 9.41 | 3.9 / 10 |
| lo | 106 / 0.00 | 0.00 / 0.01 | 0.10 / 0.06 | - / - | 0.11 / 0.32 | - / - |
| prometheus | 790 / 0.01 | 0.01 / 0.05 | 0.29 / 0.18 | - / 3.7 | 0.25 / 0.99 | - / 20 |
| scion | 14577 / 0.25 | 0.33 / 0.70 | 1.28 / 2.13 | 3.9 / 3.0 | 14.50 / 24.80 | 44 / 35 |
| google-cloud-go | 23829 / 0.38 | 0.36 / 1.27 | 2.14 / 3.56 | 6.0 / 2.8 | 6.50 / 17.20 | 18 / 14 |
| azure-sdk-for-go | 16891 / 0.29 | 0.58 / 0.93 | 1.03 / 1.99 | 1.8 / 2.1 | 5.50 / 11.00 | 9.5 / 12 |
| aws-sdk-go-v2 | 34400 / 0.70 | 0.62 / 2.02 | 5.57 / 8.21 | 9.0 / 4.1 | 19.20 / 45.40 | 31 / 22 |
| commons-lang | 666 / 0.01 | 0.04 / 0.03 | 0.06 / 0.09 | 1.4 / 3.1 | 0.60 / 1.24 | 15 / 41 |
| gson | 271 / 0.00 | 0.01 / 0.01 | 0.07 / 0.05 | - / - | 0.10 / 0.22 | - / - |
| guava | 3198 / 0.03 | 0.13 / 0.21 | 0.38 / 0.41 | 3.0 / 2.0 | 1.47 / 5.59 | 11 / 27 |
| netbeans | 39123 / 0.31 | 1.31 / 2.52 | 2.99 / 5.45 | 2.3 / 2.2 | 244.90 / 408.80 | 187 / 162 |
| diesel | 995 / 0.01 | 0.04 / 0.05 | 0.38 / 0.23 | 9.5 / 4.7 | 4.58 / 10.64 | 114 / 213 |
| regex | 227 / 0.01 | 0.00 / 0.01 | 0.14 / 0.08 | - / - | 0.40 / 0.72 | - / - |
| ripgrep | 105 / 0.00 | 0.01 / 0.01 | 0.15 / 0.07 | - / - | 0.42 / 0.63 | - / - |
| ruff | 2064 / 0.03 | 0.04 / 0.11 | 0.62 / 0.77 | 15 / 7.0 | 5.53 / 23.99 | 138 / 218 |
| rust-analyzer | 1521 / 0.02 | 0.02 / 0.07 | 0.26 / 0.25 | - / 3.6 | 4.54 / 12.46 | - / 178 |
| serde | 208 / 0.00 | 0.00 / 0.01 | 0.11 / 0.06 | - / - | 0.39 / 0.54 | - / - |
| tokio | 824 / 0.01 | 0.04 / 0.05 | 0.18 / 0.13 | 4.5 / 2.7 | 1.78 / 3.68 | 44 / 74 |
| aws-emulator | 91456 / 1.41 | 2.78 / 4.92 | 12.22 / 15.50 | 4.4 / 3.2 | >900.00 / >2116.00 | >324 / >430 |
| skylib | 95 / 0.00 | 0.01 / 0.01 | 0.03 / 0.03 | - / - | 0.08 / 0.12 | - / - |
| pytorch | 5070 / 0.13 | 0.16 / 0.25 | 1.13 / 1.88 | 7.0 / 7.5 | 35.20 / 51.00 | 220 / 204 |

- **To read the 91k files of aws-emulator (1.4 GB) takes 2.8 s (4.9 CPU s).** Opening it alone takes 12 s (15.5
  CPU s), and the check was stopped after 900 s.
- **Opening alone is already over 2x** nearly everywhere it can be told (CPU: Go giants 2-4x, netbeans 2.2x,
  aws-emulator 3.2x, pytorch 7.5x, kubernetes 3.8x, ruff 7x). Mending the hotspots cannot bring a full check
  under 2x while every file is parsed first. For that, opening has to get cheaper or parse less, and the parse
  snapshot only helps the second time. Opening was not profiled by itself; this is the next thing to do.
- The check is 10-35x the floor in CPU for Go, over 100x for netbeans, pytorch, ruff and diesel, over 400x for
  aws-emulator.

## Questions asked again after loading a file

A check that finds it lacks a file records a `Want` (`engine/sem/ty.blood:472` `Q.need`), loads it, and asks
again from the start (`Workspace.check_files`, and `settle` / `settle_in` for one question). CPU seconds per
phase, from a throwaway build that logs each round, with `std.perf.now_ns` made to read the process's CPU time
(`DYLD_INSERT_LIBRARIES`, interposing `clock_gettime_nsec_np`). "Again" shares a round's time evenly between its
new and repeated files, so it is an estimate.

| repository | total | opening | prepare and follow | first time each file | **again** | loading between | the rest (Python's and data checks) | files asked again / all |
|---|---|---|---|---|---|---|---|---|
| ruff (rs) | 28.0 | 0.8 | 2.4 | 10.9 | **12.6** (45%) | 0.6 | 0.7 | 552 / 10243 |
| diesel (rs) | 13.4 | 0.3 | 0.3 | 5.3 | **6.8** (50%) | 0.8 | 0.0 | 255 / 6202 |
| tokio (rs) | 4.4 | 0.1 | 0.7 | 1.9 | **1.4** (31%) | 0.3 | 0.0 | 126 / 3802 |
| commons-lang (java) | 1.35 | 0.09 | 0.00 | 0.80 | **0.31** (23%) | 0.01 | 0.14 | 85 / 1130 |
| guava (java) | 8.6 | 0.4 | 0.0 | 7.0 | **0.85** (10%) | 0.01 | 0.3 | 401 / 3804 |
| lo, hugo, prometheus (go) | 0.3-1.0 | 0.05-0.2 | 0.15-0.24 | 0.1-0.6 | **0.00-0.04** | 0 | 0.0 | 18-74 / 2141-4358 |
| kubernetes (go) | 10.1 | 3.5 | 0.4 | 6.2 | **0.01** | 0 | 0.0 | 71 / 29977 |
| scion (go) | 22.6 | 2.4 | 0.4 | 19.5 | **0.06** | 0.0 | 0.2 | 145 / 19462 |
| django, cpython (py) | 4.1, 8.4 | 0.6, 0.8 | 0.6, 1.6 | 0.5, 1.0 | **0.00** | 0 | 2.5, 5.0 | 13, 21 |
| pytorch (py) | 51.1 | 2.1 | 6.4 | 3.2 | **0.16** | 0.0 | 39.2 | 114 / 11974 |

(For Go, a round's loading is inside its time. netbeans and aws-emulator were not run with this build.)

- **It is a shared cause for Rust, and much less for the others.** A few percent of the files cost a third to
  half of the CPU of a Rust check: those that lack something are the expensive ones, and each goes through all
  its turns (ruff 64 turns, diesel 26, tokio 22), most of them for a handful of files.
- Java 10-23%. Go and Python: next to nothing.
- What would cut it: ask for more at once before judging (as `rust_ready` does for one file: imports and macros
  first), or keep what a file's questions worked out and go on from the body that lacked something, not from the
  start of the file.

## What is worth mending, in order

Ordered by what each adds to the check's ratio over the floor (its share of CPU samples, times the check's CPU,
over the floor's CPU), on the repository where it is worst. 9 to 11 add nothing to a first `check`: they are
about checking again and about `serve`. "Answers" says whether the change could change what is reported.

| # | what | measured | adds to check / floor | category | answers |
|---|---|---|---|---|---|
| 1 | Rust: every declaration of a name collected again | 63% of aws-emulator, 19% of ruff | +270x or more (aws), +40x (ruff) | duplicated work, allocation | no, if order is kept |
| 2 | Java: a scan of all files for every JDK import | 86% of netbeans | +140x | duplicated work, allocation | no |
| 3 | Rust: files asked again from the start after a load | 45-50% of ruff and diesel | +115x to +135x (overlaps 1, 5, 6) | duplicated work | could |
| 4 | Python: `Ck.nm` searches the whole AST | 55% of pytorch, 38% of cpython | +110x | duplicated work | no |
| 5 | Rust: a scan of all files per type in `rs_impl_doubt` | 20% of ruff; `mentions` 18% of aws-emulator | +40x to +80x | duplicated work | should not |
| 6 | Rust: growing and copying vectors and strings | 14-22% of Rust checks | +30x (ruff) | allocation, arenas | no |
| 7 | Java: `Vec<Ty>` cloned and dropped | 36% of guava is allocator and refcount | +10x | allocation, interning | no |
| 8 | data files: `$ref` checks walk up and search | mended: 3% of kubernetes (not 30%, see below) | small | duplicated work | no |
| 9 | kept results never written on macOS | 8x to 40x CPU on a re-check | re-check of ruff: 220x as shipped, 5x with them | duplicated work | they go live |
| 10 | Go in `serve`: follows imports step by step | 39% of `serve` on kubernetes | `serve` only | duplicated work | no |
| 11 | `serve` checks on one core | mended: all cores while nobody types | `serve` wall only | parallelism | no |

### 1. Rust: `rs_all_named` collects every declaration of a name each time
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

### 2. Java: every JDK import walks all files of the project
- `engine/sem/java_decl.blood:3715` `check_java_module_read`, called for each import (`engine/sem/check.blood:423`).
  For `java.awt`, `javax.swing`, `java.sql`, `javax.xml` and a few more it loops over **all files** (`:3732`) and
  takes `base_of` of each, which clones a string (`engine/idx/index.blood:111`), to find `module-info.java`.
- netbeans (44k files, one `module-info.java`): `base_of` alone 61% of samples, the function 86%. It is O(imports
  x files): commons-lang and guava never show it.
- Change: list the `module-info.java` files once. The same loop is at `:3624` and `:3772`. Lint has nothing here.
- Answers: no.

### 3. Rust (and Java): files asked again from the start
- See "Questions asked again" above: 12.6 CPU s of ruff's 28, 6.8 of diesel's 13.4.
- It multiplies items 1 and 5, so measure it again after those.
- Change: as above. Answers: could differ (the order in which files get loaded decides what is seen), so run
  `tests/same_answers.py` and `tests/same_alone.py`.

### 4. Python: the text of a name is found by searching every module
- `engine/pyt/ck.blood:368` `Ck.nm`: a map lookup, else all symbols, else **all AST nodes of all modules**
  (`:377-400`). A name that is not found returns "?" and is not remembered.
- cpython: 34% self, 38% inclusive; 89% of it from `Ck.special` (`pyt/class.blood:905`), which `inst_member`
  calls for a missing attribute only to see whether the name is `__x__`.
- **pytorch: 55% of all samples** are `Ck.nm` itself (58% called from `Ck.special`); its check takes 51 CPU s,
  200x the floor.
- Change: remember which hashes are dunder names where texts are known, or cache the miss until a module is added.
- Answers: no, if the cache is dropped when a module is added.

### 5. Rust: who may implement a trait is searched in all files, per type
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

### 6. Rust: allocation and hashing
- Allocator, copy, drop: ruff 14%, diesel 20%, tokio 22%; of it growth 7-11%, mostly under `rs_try_impl`,
  `RTab.sub_in`, `rs_impls`, `chain` (item 1), `rust_in_now` and `rust_parent_now` (string copies, `Vec<u32>`
  copies). Map probes (`std.seek`) 11-14% more.
- Change: `with_capacity` or a reused buffer in `sub_in` and `rs_try_impl`; `region` arenas for the tables of one
  body would at most save the drop and free share (4-6%). Do 1, 3 and 5 first. Answers: no.

### 7. Java: types are copied wherever they go
- guava: `_tlv_get_addr` (the runtime's per-thread allocator) 15% self; allocator, copy, drop and refcount 36%
  in all (drops 17%, clones 14%, growth 5%). Own functions above them: `java_choose` 3.8%, `java_params_of`
  3.7% (`sem/java.blood:1450`, `out.clone()` from its cache), `java_binds`, `java_result`, `java_bounds`.
- Change: hand out views from `psigs` and friends, or keep parameter lists as the interned `JTy` ids that
  `sem/java_ty.blood` already has. Answers: no.

### 8. Data files: `$ref` targets (mended; the first figure was wrong)
- `engine/plain/data_known.blood` computed `has_inner_id` for every local `$ref`. It is now asked only about one
  that leads nowhere: kubernetes 76.9 -> 74.5 G instructions, gorm -16%, rules_go -12%, skylib -14%.
- The "30% of the kubernetes check" came from a profile that had caught only the data phase (1,008 samples).
  A whole profile: the check is 2.5x of parsing (30.8 / 12.6 G cycles), `Gc.check_doc` 55%, reading files from
  disk again about 25% (`GoRun.file`/`ws_read` -> `std.os.read_file`), `go_scan`/`lex` again 7%.

### 9. On macOS nothing that checking found is ever kept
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

### 10. Go in `serve`: the imports are followed again in small steps
- `engine/api.blood:638` `follow` makes a new `Q` for each run of 64 files, and `serve` calls it for each step of at
  most 24. What `go_dir` found (`engine/sem/go.blood:465`, `go.dirs`) is lost with the `Q`.
- `serve` on kubernetes, sampled until all was checked (24 CPU s against 9-10 for `check`): `go_follow` 39%
  inclusive, 8% self; `go_dir` 18%. In the profile of `check` it does not show.
- Change: keep `go_dir`'s answers in the workspace until files or modules change. Category: duplicated work.
  Answers: no, if dropped on changes.
- Seen on the way: `follow` marks a file it only skimmed (`all` false) as followed, so a later step that checks it
  does not follow it in full. `check` asks for all at once. Worth a case in `tests/same_alone.py`.

### 11. `serve` checks the workspace on one core
- `cli/app/lsp.blood:453` `sweep`: `share` is 1 unless `performance = instant` (`:476`).
- All checked, `serve` against `check`, wall: ruff 17.3 / 5.5 s, rust-analyzer 13.0 / 4.5, kubernetes 11.1 / 3.1,
  diesel 9.1 / 4.6, cpython 6.3 / 1.5. It uses less memory (cpython 147 against 566 MB).
- Change: a `share` of 2 to 4 in `balanced`, after items 1, 5 and 10. Answers: should not; the order of checking
  changes, which `tests/same_answers.py` is for.

### Arenas, interning, SIMD: the judgement
- **SIMD**: not now. Lexing and parsing are under 1% of a Rust or Java check, 3% of kubernetes', 4% of its `serve`.
  `std.bytes.find_byte` (SIMD) is already used for comments and `go_follow`.
- **Interning**: names are hashes already (`syn/lex.blood:154`), Java types are interned per worker. The one place
  where it pays is item 7.
- **Arenas**: only for the drop and free share of items 6 and 7; std has `region` and `std.arena.Arena`.
- **Duplicated work** is where nearly everything is: items 1 to 5 and 8 to 10.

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
- Profile opening by itself: it is over the 2x yardstick before any checking starts.
- Repeat the wall times on a quiet machine.
- cpython's missing reuse (item 9), and why kubernetes' `serve` costs twice `check` beyond `follow`.
- openjdk-jdk, once it no longer crashes; the giant trees that were not reached.

## Seen on the way (correctness, not speed)

- **Without a Go toolchain, correct Go is reported broken.** With no `go` and no GOROOT, `check` reports
  "missing return" 32 times in hugo and 10 in prometheus, with GOROOT 2 and 0. The two looked at
  (`hugo/cache/dynacache/dynacache_test.go:173`, `prometheus/promql/engine.go:1183`) end in `panic(...)`.
- Other reports on repositories that build, not examined (some trees hold deliberately broken fixtures):
  ruff 7391 errors, cpython 334, kubernetes 55 (without GOROOT), guava 53, hugo 5 and prometheus 5 (with).

## Design: what a kept answer rests on
What checking a file found is kept, in `serve` and from one `check` to the next. It holds as long as the file's text
and everything it asked for are the same. That is told by names, not by files (`engine/api.blood`, `outline_of`, `reach`,
`passes_on`; `engine/syn/file.blood`, `sign`):

- **What others can see of a file** is its outline: for each declared name a digest of its declaration (`Sym.sig`) and how
  far a change of it goes. A changed body is not in it, so it reaches the file itself and nobody else.
- **Who is reached** by a changed name: files that mention it (`File.says`, which also sees annotations in quotes).
  Outside of Python a method also reaches everything if an interface asks for that name, since a conversion names
  neither.
- **What is declared with a name passes its change on.** Whoever uses `W` of `var W = V` names only `W`, though it is
  `V` that changed. `edges_of` lists for a file which declarations take something of which names, and `passes_on` adds
  names along these until there are no more. The text of a declaration does not show all of it: `File.feeds` has the
  rest (an attribute that a body sets, a decorator, the length of an array in a parameter, a renamed import).
- **What changed of a name** says how far that goes. A value or result (`R_PASS`) reaches what is made of it; what can
  stand in a type (`R_TYPED`) also all that is declared with that type; the fields of a type (`R_SHAPE`) those who
  build it; what a Python function takes only those who name it, unless it is handed on as a value (`Edge.handed`).
  Someone who has a value of a class got it by a name that is declared with the class, so a class needs no more
  than this.
- **Python**: a check takes the result of a function without annotations as unknown (`Ck.guess` is off), so its body is
  not in the digest. What does show of a body: the attributes it sets (with the whole function, if they are made of its
  names), whether it is a generator (`async`), and whether it only ever raises. With `checks = "all"` results are
  inferred: there an edit counts as one of every such function in the file, and it passes on (`bodies_of`).
- **Outside the workspace**: each file, listing or tree that was looked at, by its stamp.

A new check that looks at something else of another file has to add it here, with a case in `engine/reach_tests.blood`:
otherwise it is a stale answer. `python3 tests/same_after_edits.py` looks for these; `python3 tests/perf/again.py`
measures.

`check` again with kept results, processor cycles as a share of a first check, before and after (2026-12-28; a body
means a function many files use, a method there, or a leaf file):

| | nothing | a body | a signature |
|---|---|---|---|
| cpython | 4 → 5% | 94-97 → 6% | 97 → 95% |
| django | 12 → 12% | 19-105 → 15-22% | 21 → 107% |
| guava | 2% | 7% | 33% |
| kubernetes | 16% | 19-23 → 19-22% | 31 → 28% |
| tokio | 3% | 6-8% | 9% |
| ruff | 4 → 5% | 6-7% (before: not measured) | 12% |

django's signature got dearer because the old answer could be stale: the function is handed on as a value, and what is
made of it changes too. With nothing changed, what is left is mostly the system: each directory is opened and listed
and each file is looked at once.

In `serve`, after a save (processor seconds): a body costs at most 0.12 s on all six in source mode. Before, it cost
cpython 3.2-7.2 s and django up to 2.7 s. A signature still costs cpython 6.7 s and django 2.9 s, about an open. In
auto mode a body costs django up to 0.1 s and ruff 0.6-2.3 s.

## Design: answers before the project is read
What `serve` does today: `initialize` is answered, then everything is found, parsed and entered into the index, and
only then does the next message get its turn. On kubernetes that is about two seconds.

The rule (docs/working.md): never an answer that is taken back; "not known yet" is allowed. So an answer may be given
early only if nothing that is still unread can change it.

1. **What follows from the text of one file** (done, `cli/app/early.blood`): outline, folding, selection. The project
   is read on the side by one task, and a second, empty server that knows only the open files answers these. All other
   messages wait in their order and are handled as before.
2. **The index is made in parallel** (done, `Index.put_all`): files are entered one after the other, which gives them
   their numbers, and then each table is filled by a task of its own, over all files in order. Rows and chains come
   out as they did one by one.
3. **Hover and definition inside of one file** (not done). A local variable, a parameter, a name that the file itself
   declares: right as soon as the file is parsed in some languages, but not in all. In Go a file of the same package
   can declare the type, in Rust a macro or a glob import from elsewhere can come first, in Python a base class can
   have the attribute. It needs a query that knows what it relied on: every look at the whole index
   (`Index.named`, `mentioning`, loops over all files) would have to count as a gap while files are missing, as
   `Q.want` does for files that can be loaded, and an answer with a gap would wait. About a hundred places do such a look;
   one that is forgotten gives a wrong answer that is later taken back. Until each of them goes through one function
   that notes the gap, hover waits for the project.
4. **Order of reading** (only worth it after 3): the open file, its directory and what it imports first.

## Design: hover while the project is checked (`engine/desk.blood`, `cli/app/beside.blood`)
While the workers of the background check run, nothing they read changes. So one more task answers hover from the same
state, and nobody has to stop: that is what lets the check use all cores. The rules that keep the answers the same:

- Only when every message before it was dealt with, so an edit is never overtaken. The reader hands the question over
  itself, and the check does not go on to publish anything until that answer is written.
- What needs something not loaded yet, Rust (each question reads further) and workflow files (actions may be fetched)
  gets no answer there: the message rings the bell as all others do, and the check stops for it.
- After such a ring one core checks until nothing has rung for half a second. The more files are under way, the longer
  it takes until all have stopped, and who types should not feel that. For the same reason a file gets 10 ms instead
  of 30 after a ring while all work, and Rust is always checked on one core.

One core with a stop for each hover against this (median, slowest twentieth, all checked): cpython 3.2 to 0.6 ms, 17 to
19 ms, 8.8 to 3.6 s; guava 4.6 to 0.3 ms, 36 to 22 ms, 10.8 to 5.3 s; hugo 3.3 to 1.0 ms, 42 to 19 ms, 1.7 to 1.5 s.
Typing without a pause is as before. The first edit after a pause waits longer, 8 to 16 ms in the median on a busy
machine, since all have to stop. Most memory of `serve`: cpython 140 to 277 MiB, guava 108 to 138, hugo 74 to 81.
`tests/latency.py --edits` asks after an edit each time, which always rings.

## Phase 2: current state (`0710d4ba`) and redesign path to <= 2.5x parse

Measured 2026-12-29 on `work/landed` (`0710d4ba`, Apple arm64, 10 cores, load 14–25, with `VIRTUAL_ENV`, `GOROOT`, and JDK 24 set) via `tests/perf/bench.py` (3 runs, medians) and `status` vs `check` with fresh `XDG_CACHE_HOME`.

### Benchmark table (`0710d4ba`)

| repository | first `check`: wall / CPU / RSS MB | `check / status` CPU | re-check after 1 edit: wall / CPU / RSS MB | cold hover: first right s (all checked s / CPU / RSS MB) | warm hover: s / RSS MB |
|---|---|---|---|---|---|
| cpython (py) | 1.46 / 5.56 / 678 | 5.71x (6.9x `hot.py` parse) | 0.15 / 0.30 / 90 | 0.23 (3.06 / 6.88 / 343) | 0.10 / 92 |
| django (py) | 0.49 / 2.74 / 460 | 5.07x | 0.20 / 0.47 / 60 | 0.33 (1.90 / 3.68 / 281) | 0.28 / 87 |
| hugo (go) | 0.28 / 1.27 / 268 | 7.43x | 0.13 / 0.45 / 82 | 0.06 (1.14 / 1.95 / 169) | 0.07 / 34 |
| guava (java+jdk) | 1.46 / 7.67 / 182 | 16.65x | 0.19 / 0.49 / 87 | 0.15 (2.45 / 8.17 / 146) | 0.09 / 67 |
| tokio (rs) | 1.58 / 4.51 / 366 | - | 0.18 / 0.25 / 54 | 0.07 (4.94 / 14.77 / 186) | 0.08 / 54 |
| ripgrep (rs) | 0.42 / 1.12 / 184 | - | 0.27 / 0.56 / 93 | 0.08 (1.17 / 1.88 / 132) | 0.09 / 51 |
| skylib (bzl) | 0.09 / 0.24 / 73 | - | 0.07 / 0.13 / 33 | 0.10 (0.44 / 0.61 / 59) | 0.11 / 26 |

Key wins already landed since the 2026-12-27 baseline:
- **Kept results on macOS** (`8cfae956`): re-check after one edit dropped 8–25x in CPU (`cpython` 7.41 -> 0.30 s, `django` 3.68 -> 0.47 s, `guava` 5.27 -> 0.49 s, `tokio` 3.66 -> 0.25 s).
- **Python**: `Ck.nm` incremental indexing (`9daffce8`), `Ck.swept` module pre-pass, and `PyTrees`/`PyDeal` shared parsed trees + work-stealing cut `cpython` check CPU from 7.92 -> 5.56 s (-30%) and `django` from 3.70 -> 2.74 s (-26%).

### Why first `check` is still above 2.5x parse (profiles on `0710d4ba`)

Both Python and Java profiles are now **flat** — no single language-checker function dominates:
- **Python (`cpython`, `hot.py --sample`, 6.9x parse)**:
  - Hash-map probes/inserts: `std.seek` 10.8% + `std.Map.put` 2.6% = **13.4%**
  - Blood runtime allocator & buffers: `_tlv_get_addr` 7.0% + `buf_free_bytes` 3.3% + `_platform_memmove` 3.1% + `buf_grow_val` 2.1% + `slab_holds` 1.1% + `buf_grow_val_slow` 1.0% = **~17.6%**
  - Type interning: `Pool.mk` 4.0% + `Pool.list` 1.1% + `Pool.union` 0.9% + `Pool.pars` 0.8% = **~6.8%**
  - Highest individual Python functions: `Ck.expr` 2.1%, `Ck.name_spot` + `Ck.named_at` 2.6%, `Ck.in_module` 1.6%, `Ck.bind` 1.4%, `Ck.match_args` / `Ck.swept` / `Ck.chain` 1.0% each.
- **Java (`guava`, `sample`, 16.65x `status`, % of active CPU excluding `__ulock_wait2`)**:
  - Blood runtime allocator, TLS, refcounting & copies: `_tlv_get_addr` 8.8% + `buf_resize_aligned` / `buf_free_bytes` / `memmove` / `cache_take` / `retain` / `drop` (`Buf_Ty`, `Str`, `Vec_JCand`, `Ty`) = **~35%**
  - Hash-map lookups: `std.seek` = **6.2%**
  - Highest individual Java functions: `Q.java_ref_in` 3.6%, `JPool.mk` 2.3%, `Q.java_merge` 2.2%, `Q.jk_fits` 2.0%, `Q.jk_begin` 1.7%.

### Architectural redesigns needed to reach <= 2.5x parse

Because algorithmic hotspots are largely gone, closing the remaining gap (5–16x -> <= 2.5x) requires structural data-layout and runtime changes rather than local micro-optimizations:
1. **Arena-backed per-worker AST/type/env tables**: replace per-node/per-type heap `Vec` and refcounted `Ty`/`Str` allocations with bump-allocated worker arenas (`std.arena.Arena` / `region`) reset between runs, eliminating the ~18–35% allocator, `_tlv_get_addr`, and `retain`/`drop` overhead.
2. **Dense-ID flat arrays instead of `Map<u32, ...>`**: key per-node memos, symbol tables, and type-pool side tables by dense `u32` indices into `Vec`s rather than hash maps, cutting the 6–13% `std.seek`/`Map.put` share.
3. **Shared cross-worker interned type pools for stdlib/typeshed/JDK**: pre-intern `builtins`/`typing`/typeshed (Python) and JDK classes/signatures (Java) once before workers start so each worker's `Pool`/`JPool` only interns project-local types.
4. **Rust**: continue reducing multi-round re-checking (item 3) and per-body vector growth (item 6) alongside the arena/dense-ID layout above.
