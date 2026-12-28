# Performance: where it stands and what is worth mending

Measured 2026-12-27 on the branch point (`0f53bc9`, release build `build/old`), Apple arm64, 10 cores, 16 GB,
Blood 0.0.25. Other agents were using the machine: **wall times are provisional** and have to be repeated on
a quiet one; CPU seconds and peak RSS are the numbers to trust. **No sampling profile has been taken yet**:
the release binary is stripped, and the build with `--symbols` waited behind the shared build gate. So the
order below rests on measurements of whole runs, on file sizes and on reading the code, and every item
says which of these it has. Nothing under `engine/`, `adapters/` or `cli/` was changed.

## Repeat it

```sh
blood build app.main -o build/langserve
export GOROOT=... JAVA_HOME=... VIRTUAL_ENV=...      # what a user of those languages has
python3 tests/perf/bench.py build/langserve ~/oss-parity/{tokio,ruff} --work /tmp/bench -o a.json
python3 tests/perf/bench.py build/langserve REPO... --against OLD        # alternates the two
python3 tests/perf/bench.py build/langserve REPO... --kept-shim --phases warm,edit   # see item 1
python3 tests/perf/bench.py --table a.json b.json
```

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

No run crashed, hung, passed 5 GiB or ran out of memory. The largest peak was 575 MB (cpython). No hover
answer was taken back, and in every cold and warm hover the first answer was already the final one. That
is one position per repository, so it says little about answers in general.

## What is worth mending, in order

"Answers" says whether the change could change what is reported.

### 1. On macOS nothing that checking found is ever kept (measured)
- `engine/idx/kept.blood:21` `own_stamp`. There is no `/proc/self/exe`, so it takes `std.os.args()[0]` for the
  program. That list has no program name (`cli/app/main.blood:4`): it starts with `check`, `--time`, `serve`...
  The stamp is 0, `world_base` (`:35`) returns 0, and `keep` (`:134`) writes nothing.
- Proof: on the same binary, putting an empty executable named `--time` on `PATH` makes a `.kept` file appear
  and the second run report "N files as before" (`--kept-shim` does this).
- Worth, check after one edit, CPU: ruff 24.3 -> 0.59 s, tokio 3.66 -> 0.10, django 3.68 -> 0.46, prometheus
  0.89 -> 0.08, commons-lang 1.17 -> 0.04; wall 14x on ruff. RSS 517 -> 108 MB (ruff). Also every
  second start of an editor.
- Change: get the path of the running program from the system (`_NSGetExecutablePath` by FFI, or what std
  offers), not from the arguments. Category: removing duplicated work.
- Answers: yes, in the sense that kept results become live on macOS. `tests/same_after_edits.py` must pass there
  first (it exits at once today with "nothing is kept"). A file that happens to have the name of the first
  argument is stamped today in place of the program, so results would survive an upgrade.
- **Still open**: cpython reuses nothing even with the shim, although `.kept` is written and its `base` and
  declared names are the same from run to run. Either a stamp among its 620 outside files or `reach` (`:91`)
  gives up. Not diagnosed.

### 2. `serve` checks the workspace on one core (measured)
- `cli/app/lsp.blood:453` `sweep`: `share` is 1 unless `performance = instant` (`:476`), and one run goes through
  `check_run` on the main thread.
- All checked, `serve` against `check`, wall: ruff 17.3 / 5.5 s, rust-analyzer 13.0 / 4.5, kubernetes 11.1 /
  3.1, diesel 9.1 / 4.6, cpython 6.3 / 1.5, guava 4.9 / 1.5.
- But it costs less CPU where workers repeat each other's work (ruff 17.8 against 24.0, cpython 6.8 against
  7.9) and much less memory (cpython 147 against 566 MB), and it keeps the editor responsive. kubernetes is
  the other way round: 20.3 against 9.4 CPU s with GOROOT, 15.1 against 8.9 without. **Why the sweep costs
  twice as much there is the first thing to profile.**
- Change: in `balanced`, a `share` of 2 to 4. Category: parallelism; answers: should not change, but order of
  checking does, which `tests/same_answers.py` and `same_alone.py` are for.

### 3. Rust checking is most of a Rust check, and costs most per file (measured, not profiled)
- Time outside `open` in `check`: ruff 5.1 of 5.5 s, diesel 4.4 of 4.6, rust-analyzer 4.4 of 4.5, tokio 1.7 of
  1.8. CPU: ruff 24 s, rust-analyzer 12.5, diesel 10.6.
- Where to look, from the code only: each batch in `engine/api.blood:1462` `batches` and each run of
  `rust_prepare` (`:687`) starts its own `Q`, so what the library declares is worked out again by every
  worker (`check_run`, `:1504`); files that miss something are checked again (`--time` says how many).
- No suggestion before a profile. Candidates: removing duplicated work (share the lowered std and dependency
  declarations between workers), then arenas for per-body inference tables. Answers: a shared table can, if
  what is in it depends on who asked first.

### 4. Opening a large project parses everything before the first answer (measured)
- `engine/api.blood:411` `Workspace.open`: walk, parse all, index, `rescan`; `engine/idx/load.blood:46`.
- `open` in `check`: kubernetes 1.9 s (first cold hover 2.0 s), django 0.47 (0.65), ruff 0.40 (0.53). With the
  parse snapshot it is 0.32, 0.07 and 0.10 s. So parsing is about 80% of kubernetes' cold first hover.
- Change: answer a first request from the opened file and what it imports before the rest is parsed (README
  says "first answers before the project is read"). Category: removing work from the path to the first answer.
  Answers: yes, early answers can differ; `bench.py` reports one taken back.
- For the parse itself: std has SIMD scanning (`std.bytes.find_byte`, `find_stop_nibble*`, `std.simd`), and the
  lexer already uses `find_byte` for comments (`engine/syn/lex.blood:373,494,684`). `quoted`, `triple` and
  identifier runs are byte loops (`lex.blood` near `:190`). How much lexing takes of `open` is not measured.

### 5. A large part of `open` for Go workspaces may be `go.work` (not measured apart)
- `engine/proj/scan.blood:125` `go_kin`, called for every `go.mod` (`:191`), reads `go.work` and then the
  `go.mod` of every module it uses: O(M*U) file reads and parses.
- kubernetes: 41 `go.mod` files, 35 `use` lines, 115 KB of `go.mod` in all. So about 1,400 reads and roughly 4 MB
  parsed per open. This is an estimate of milliseconds to tens of milliseconds: **likely small** beside 1.9 s.
- Change: read `go.work` and the used modules once per workspace file. Category: duplicated work. Answers: no.

### 6. `check` in parallel repeats work (measured, weakly)
- CPU of parallel `check` over the one-thread sweep: ruff +35%, cpython +16%, tokio +14%; rust-analyzer -7%,
  django -4%. The sweep also polls hovers, and its batches differ, so this is a hint and not a number to
  build on. Compare `--performance efficient` with `balanced` on a quiet machine.
- `engine/pyt/run.blood:5`: every Python batch makes a new `Ck`. Same remedy and caution as item 3.

### 7. `go_config` tries up to some thousands of build configurations (read, not measured)
- `engine/sem/go.blood:317`: five nested loops (odd x tag sets x cgo x OS x arch), each building a `GoCfg`
  with a fresh `tags.clone()` and running `go_builds` over the condition. It returns at once for files with
  neither a `//go:build` line nor a platform suffix, and at the first fit otherwise, so the full product is
  only paid for files that no configuration builds.
- Change: build the `GoCfg` once and overwrite os/arch; keep the result per (suffix, condition). Categories:
  allocations, duplicated work. Answers: no. Worth: unknown, expect little.

### 8. A copy of source and tokens for every Go file checked (read, not measured)
- `engine/goc/decl.blood:375`: `d.src.clone()` and `d.toks[0..d.main].to_vec()` into a `Unit`. It is one
  `memcpy` of each per file, linear in the file, beside a parse of the same file. Likely under 1%.
- Change: let `Unit` hold views, if Blood's regions allow it. Category: allocations. Answers: no.

### 9. Looked at and not worth it
- `Gc.init_cycles` (`engine/goc/decl.blood:757`) is quadratic in package-level variables and constants that
  depend on each other (a search from each, then a scan of all tokens per error). It returns at once without
  such dependencies. Only a generated file with thousands of chained initialisers would feel it.
- Cloning `c.diags` in `Gc.forget` (`decl.blood:532`) happens only when a type is part of a cycle.

## Allocations

Counted with a `malloc` interposer (`DYLD_INSERT_LIBRARIES`) over `check`; the binary uses the system
`malloc`. Bytes are the sum of what was asked for, `realloc` included, without GOROOT or a JDK.

| repository | allocations | of them realloc | bytes asked |
|---|---|---|---|
| requests | 18,701 | 4,811 | 93 MB |
| lo | 8,545 | 2,872 | 105 MB |
| skylib | 58,092 | 5,443 | 67 MB |
| commons-lang | 73,295 | 10,898 | 247 MB |
| hugo | 48,113 | 15,196 | 337 MB |
| prometheus | 51,304 | 15,774 | 675 MB |
| ripgrep | 125,217 | 68,125 | 618 MB |
| guava | 504,416 | 58,047 | 1.1 GB |
| tokio | 467,137 | 292,989 | 2.5 GB |

These are few calls: under a million in runs of seconds of CPU, so the **number** of allocations does not
look like the cost, and arenas or interning should not be started on that ground. tokio and ripgrep stand
out: over half their calls are `realloc`, and tokio asks for 2.5 GB with a peak of 225 MB. Growing vectors
without `with_capacity` (std has it) in Rust checking is the thing to find in a profile.

What is there already: names are 32-bit hashes (`engine/syn/lex.blood:154`, FNV-1a), per-worker `Scratch` for
parsing (`engine/syn/parser.blood:320`), Java types are interned per worker (`engine/sem/java_ty.blood:151`), and
std has `std.arena.Arena`, `region`, SIMD and `memchr`-like scans.

## `blood lint`

No result was available when this was written, so no finding is matched against hot code. To do: run it
once, list what falls in the functions a profile shows, count the rest.

## Next, when the machine is free

1. `blood build app.main --symbols -o build/sym`, then `sample <pid>` on: `check` of ruff, diesel, tokio
   (item 3), `serve` of kubernetes to the end (item 2), `check` of cpython and guava. None has been sampled.
2. Allocation sites of tokio (the interposer can record backtraces; it needs the symbols).
3. Repeat the table with wall times on a quiet machine, all with toolchains set, and guava with the JDK.

## Seen on the way (correctness, not speed)

- **Without a Go toolchain, correct Go is reported broken.** With no `go` and no GOROOT, `check` reports
  "missing return" 32 times in hugo and 10 in prometheus, with GOROOT 2 and 0. The two looked at
  (`hugo/cache/dynacache/dynacache_test.go:173`, `prometheus/promql/engine.go:1183`) end in `panic(...)`.
- Other reports on repositories that build, not examined (some trees hold deliberately broken fixtures):
  ruff 7391 errors, cpython 334, kubernetes 55 (without GOROOT), guava 53, hugo 5 and prometheus 5 (with).
