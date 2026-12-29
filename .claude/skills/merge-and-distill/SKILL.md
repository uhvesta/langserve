---
name: merge-and-distill
description: Run the langserve merge/push gate dance (fast native gate on merges 1–9, full OSS parity/sweep every 10th merge and before push) and distill any OSS repo failure into a permanent in-memory native test.
---

# Merge, Push & Failure-Distillation Workflow

## 1. Two-Tier Merge Gate Cadence
- **Merges 1–9 (fast gate):**
  - `b check --all-errors`
  - `b build app.main -o build/rel`
  - `b test engine --timeout 150 --json` (with `BLOOD_CACHE_RUN_DEPENDENT=1`, `BLOOD_CACHE_HERMETIC="python/,starlark/"`) + `tests/fast_tests.py --results build/tests.json`
  - 20 disk-only spec cases (`SPEC_DISK_ONLY=1`) against `build/rel` (~4 s)
- **Every 10th merge & Pre-Push (`GATE_FULL=1` / `prepush.sh`):**
  - Everything above, **plus**:
  - 4 language `parity` suites (`python`, `rust`, `java`, `go`)
  - Zero-regression `check` on all 17 OSS repos (`~/oss-parity/`)
  - 4 incremental edit-parity checks (`same_after_edits.py`)
  - Full `validate.py`, `sweep.py`, `good/run.py`, `tests/errors/score.py`, `b test cli`, and Java all-jars parity.

## 2. Pre-Push Dance (`work/landed` -> `work/push` -> `origin/main`)
1. Confirm candidate commits are merged into `work/landed`.
2. In `/Users/avestabarzegar/oss/real/langserve-landed` (`work/push`):
   - `git fetch origin`
   - Merge `work/landed` with `--no-ff --no-commit`, remove `.mq.toml` from the index (`git rm --cached .mq.toml`), commit.
   - Verify `git merge-base --is-ancestor origin/main HEAD`.
3. Run `prepush.sh <commit> [old_bin]` (one heavy gate at a time; never overlap two heavy builds/tests).
4. Only after `prepush.sh` exits 0 with zero regressions, push `work/push:main` (and any tool/skill branches requested).

## 3. Failure-Distillation Dance (OSS Failure -> Native TDD Test)
Whenever the 10th-merge sweep or `prepush.sh` surfaces a new false positive, crash, or parity regression on an OSS repo:
1. **Isolate the minimal repro** from the failing file/symbol in `~/oss-parity/<repo>` (smallest self-contained snippet that reproduces the exact diagnostic, crash, or type/def mismatch).
2. **Add a native in-memory test** in `engine/spec/<lang>_rest_tests.blood` (or `<lang>_direct_tests.blood`) using the language's direct in-memory runner (no disk I/O, no `Workspace.open`).
3. **Verify red -> green (TDD):**
   - Run `b test engine -k "<test name>"` — confirm it fails on the bug.
   - Fix the root cause in `engine/` — confirm the new test passes and stays fast (`tests/fast_tests.py`).
4. **Re-verify on the OSS repo** (`build/rel check --root ~/oss-parity/<repo>` or `parity.py compare`) to confirm the real-world failure is gone, then land through the merge gate.
