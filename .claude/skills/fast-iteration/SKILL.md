---
name: fast-iteration
description: How to make and keep the edit, build, test loop fast in any Blood codebase. Use when writing or changing tests, adding effects (needs/provide, services, layers), structuring modules or test helpers, or when blood build, check or test feels slow or tests re-run with nothing changed.
---

# Fast iteration in a Blood codebase

Blood keeps each test's result, keyed by the compiler, the settings and the code that test reaches (its cone). The work is to make results keepable and cones small. Measured on Blood `0.0.25` / `dev` with the `uhvesta/blood` fast-iteration patches (`blood-fast`, ThinLTO+PGO), macOS arm64; tiers may differ elsewhere, so measure.

## Diagnose a slow codebase

1. **One compiler, cache big enough.** Two compilers on one worktree throw away each other's stores. The cache (`~/.cache/blood`) is global with a 10 GiB default cap, so busy worktrees evict each other: set `BLOOD_CACHE_MAX_GB` (we use 80). Size: `blood cache prune --dry-run`.
2. **Run the same tests twice**, no edit between: `blood test TARGET`. The last line should show `executed=0` and everything `cached`.
3. **Name the ones that ran**, with their tier:
   ```sh
   blood test TARGET --json | python3 -c 'import json,sys
   for c in json.load(sys.stdin)["choices"]: print(c["tier"], c["cached"], c["name"])' | sort
   ```
4. **Find the cause** of each `HostEffectful` (tables below). The output gives no reason: read the test and its helpers, then remove providers and calls from a copy until the tier changes. All code it can reach counts, taken or not.
5. **Mend the shared cause first**: a runner or helper that many tests call.
6. **Edit one function body and time the run.** If tests you did not expect run again, their cones are too wide.
7. **Then the builds**: check the std proofs (below), and time cold and warm separately.

## Tiers

| tier | result kept | seen to cause it |
|---|---|---|
| Pure | yes | plain code, `Vec.sort`, `Map`, own stateless service, layer with no or integer state |
| Sandboxed | yes | `provide { std.sys.Clock.Fixed }` |
| RunDependent | only patched compiler + `BLOOD_CACHE_RUN_DEPENDENT=1` | `Vec.sort_unstable`, raw loads and stores |
| HostEffectful | only patched compiler + `BLOOD_CACHE_HERMETIC` | the effect traps below |

`BLOOD_CACHE_HERMETIC` is a comma-separated list of parts of test names (ours: `python/,starlark/`). Their results are kept although HostEffectful: 468 python tests took 0.3 s when unchanged. List only tests that read nothing from the real machine; a result is keyed on code, so one that reads files, clock or environment can keep an outdated pass.

## Effect traps: symptom, cause, fix

| symptom | cause | fix |
|---|---|---|
| test with files "in memory" always runs | `std.sys.MemFs` is HostEffectful | pass texts as values, or, if it reads nothing real, list it in `BLOOD_CACHE_HERMETIC` |
| fixed environment or deterministic tasks, still runs | `std.sys.Env.Fixed`, `std.tasks.Tasks.Deterministic` are HostEffectful | pass the values; test the per-item function, not the parallel driver |
| your own fake layer, still runs | layer state is `str`, `[u8]` or `Vec` (integer state is fine) | stateless layer (constants, or `match` on the argument), or pass data as parameters |
| a path the test never takes uses the disk, test always runs | the cone is static: `if has_x { run_in_memfs() }` counts | two helpers; the pure one must not mention the other |
| every test of one runner runs | the runner's cone holds the effect | fix the runner; check one test with `--json` |
| runs despite no effect in sight | allocator counts (`std.perf`), `Clock.Live`, atomics | keep measuring and cancelling behind a narrow service |
| everything runs under `--show-output` or `--trace` | captured or traced runs are not replayed | drop the flag except while reading output |
| kept on your machine, not elsewhere | RunDependent without the patch or the variable | set both, or remove the raw operation from the cone |

Failed tests are never kept.

## Structure traps: symptom, cause, fix

| symptom | cause | fix |
|---|---|---|
| any edit re-runs most tests; none are kept | tests go through the application entry point, with `MemFs`, `Env`, `Tasks`, `Clock` | a direct runner per component that calls its parser and checker on values |
| one component's tests are never kept, its runner looks clean | a broad `needs { std.sys.Fs }` threaded through it, to read files lazily | load at the edge and pass the texts, or ask for what is missing through a narrow service of your own |
| code that only wants to know "should I stop?" spoils its callers | a broad capability (bell, clock, task handle) used for cancellation | a one-method service, below |
| every case of a suite runs every time, also with nothing changed | cases are files on disk run through the built binary: no per-case result | make them native tests; keep on disk only what is about the disk, with the reason written down |
| each case is slow, or one stub edit re-runs all | one large fixture given to every case | give it only to cases that name it (saves run time). The cone is static, so to save re-runs use separate helpers for the tests that need it |
| merging takes as long as a cold run | the gate runs every case through the binary | gate on `blood test` (kept results); run through the binary only what has no native test |
| builds crawl on an idle machine | a wrapper or script pins the job count (`BLOOD_JOBS`) low | cap only while other builds run; alone, use all cores |

## Restructure for small cones

- **Decide in functions of plain values; read and write at the edges.** If a rule needs a workspace, project or server object to test, take the rule out first.
- **Pass what is used** (a table, a document, a slice), not the top-level object.
- **Call the narrowest entry point**: parser bug, call the parser; relation bug, call the relation.
- **Replace a broad capability with a narrow service of your own** when code below the entry points needs one thing from the host:
  ```
  pub service Stop { fn rung() -> bool }
  pub layer Never: Stop { fn rung() -> bool { false } }                  // tests
  pub layer BellStop(bell: Option<view Bell>): Stop { ... }              // production
  ```
  Code says `needs { Stop }` and calls `Stop.rung()`. Only entry points, workers and tests `provide` it; a `Never` lower down silently switches off the caller's stop. A closure body that must provide becomes a named function. Adding a `needs` spreads up the callers; the compiler names each one.
- **Keep test helpers honest.** A direct runner calls production code; copying a piece of the pipeline into it tests the copy. Cases the direct runner sets up differently stay as integration tests.
- **Small tests**: one behavior each, stubs of the few library declarations used, an expected value.
- **Do not split files for build speed**: an edit to one body recompiled one unit of about 15,800, whatever the file size.

## Authoring fast Blood code (compiler & runtime traps)

These patterns directly affect compile time, borrow-check time, and peak memory in Blood codebases:

- **Break giant mutually-recursive function SCCs.** In cold `blood check`, ownership/borrow-checking (`.Access` / `access ring solve`) is **~55–60% of wall time**. A huge mutually-recursive SCC (e.g., 200–300+ functions calling each other) forces fixpoint re-solving across the whole ring whenever any member changes. Break accidental cycles with iterative worklists, explicit state tables, or narrow service boundaries.
- **Pass by `view` (default) or `move`; avoid `.clone()` on large `Map`/`Vec`/AST structs.** Prefer `std.mem.take` / `std.mem.replace` to transfer ownership instead of cloning, and never clone large tables before a cache/fast-path check that may return early.
- **Pre-size collections and drop dead stages early.** Use `Vec.with_capacity` / `Map.with_capacity` when the size is known, and drop large intermediate tables before starting downstream phases or subprocesses.
- **Keep unit-test cones inside the direct backend.** Blood's direct ARM64/x64 emitter compiles **5–10× faster** than the LLVM fallback and hot-patches edits in **~1–5 s**. Keep `@export`/FFI and host-only code out of pure unit-test helpers so test cohorts don't decline direct emit.
- **Prefer `Vec.sort` over `Vec.sort_unstable` in pure tests** (unless `BLOOD_CACHE_RUN_DEPENDENT=1` is set) so tests stay in the `Pure` cache tier without extra flags.
- **Parallelize independent read-only checks in harnesses.** Running independent cached vs. uncached checks concurrently (e.g., `ThreadPoolExecutor(2)` in `same_after_edits.py`) cuts harness wall time ~2× (`45 s → 23 s`).

## Builds and checks

- **Std proofs reused?** After a fresh `blood check`, look for `memo.pack` in the workspace's store:
  ```sh
  o=$(grep -l "\"physical_path\":\"$(pwd -P)\"" ~/.cache/blood/v1/ws/*/origin | head -1)
  ls "${o%/origin}"/f*/k2-cache/std/
  ```
  Patched `blood-fast` unlocks `std.proof` across whole-workspace checks even when non-`std` packages declare traits (cutting `.Bake` retries `86 → 0` and producers `-34%`).
- **Broken builds repeat in `0.02 s`.** Patched `blood-fast` caches unchanged broken `check`/`build` verdicts (`k2-fail-cache`) and recovers immediately on fix (`~0.29 s`).
- Type-checked project work is per worktree. Branch `work/speedtools` seeds a new one from kept results (`docs/tooling-speed.md`: first `check` 0.5 s instead of 95 s). Without that it starts cold: run `blood check` once first (first test run about 8 s instead of about 20 s).
- A `--dev` build finds type errors itself; `blood check` before optimised builds.
- Do not delete stores to "clean up".
- **Memory & concurrency.** `blood-fast` now auto-sets `MallocLargeCache=0` on macOS for `build`/`test` (no manual env var needed; explicit overrides are respected). Pass `--efficient` (or `BLOOD_EFFICIENT=1`) when running memory-tight or concurrent jobs (~1 GB lower peak at ~17% wall cost). Do not run two heavy cold `blood` builds/tests concurrently without a queue (`b`), and avoid `mimalloc` on macOS (worse `phys_footprint`).

## Measure

- Always report: nothing changed, edit reached by the test, edit not reached, cold worktree. One number hides which cache failed.
- Under load, compare CPU seconds, medians, old and new interleaved. `BLOOD_TEST_PROFILE=1`, `--slowest N` and `--self-profile` show where time goes.
- Reference from our codebase (`blood-fast`): reached edit `~1–5 s` (hot-patch); unchanged broken check `0.02 s`; identical test run `0.3 s`; switching `-k A → -k B → -k A` reuses cached memos/providers without recompiling.

## In langserve

- Binding rules and the gate: `.claude/skills/fast-tests/SKILL.md` and `python3 tests/fast_tests.py`.
- Worked examples: `Stop` in `engine/sem/ty.blood`; direct runners in `engine/spec/*_direct_tests.blood`; the Java stubs given by name (`java_std_named`, branch `work/native-rest`).
- Python tests (`py_direct_tests.blood`, under `MemFs`) and Starlark tests (`star_direct_case` reaches `spec_run`, which provides `MemFs`, `Env.Fixed`, `Tasks.Deterministic`) are HostEffectful. Their results are kept only with the patched compiler and `BLOOD_CACHE_HERMETIC="python/,starlark/"`. `fast_tests.py` still asks a new test to be kept.
- Shared build queue, warm worktrees and tests by what changed (`tools/reaching.py`): `docs/tooling-speed.md` on branch `work/speedtools`.
