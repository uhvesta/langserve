---
name: fast-tests
description: How to write and run tests in langserve so that an edit gets its verdict in seconds. Use BEFORE writing, changing or running any test, spec case or reproduction of a bug, and before fixing any wrong answer or false error in the engine.
---

# Fast tests

The loop is one bug, one small native test, one command:

```sh
blood test engine -k "langserve.<lang>/<name>"
```

About 1–3 s after an edit the test reaches, 0.3 s after one it does not (and `0.02 s` to repeat an unchanged broken check on `blood-fast`). With `blood-fast`, switching `-k A → -k B → -k A` reuses cached memos/providers without recompiling. If yours takes longer, mend the test or the code it reaches before you go on: every later loop pays for it.

## Steps
1. **Reduce the bug** to the fewest lines that show it, and say what is right: from the language's compiler or its specification, not from our output.
2. **Write the test first**, in `engine/spec/<lang>_<topic>_tests.blood`:
   ```
   test "go/assign_nil_to_struct" {
       assert go_case([("go.mod", "module m\n\ngo 1.24\n"), ("a.go", r#"package m
   type T struct{}
   var x T = nil // ERROR cannot use nil
   var y *T = nil
   "#)]) == ""
   }
   ```
   Runners: `go_case java_case py_case rust_case star_case c_case cpp_case objc_case swift_case` (look in `engine/spec/spec_tests.blood`). Markers: `// ERROR text`, `//  ^ type: T`, `//  ^ def: LINE`, with `#` in Python and Starlark, the caret under the name.
3. **Watch it fail** for the reason you expect. A test that never failed proves nothing.
4. **Add the twin**: the nearest valid code, in the same test, that must stay silent. Valid code called broken is the worst mistake we can make.
5. Mend the engine; run the same command, nothing else, until it passes.
6. Then once: `blood test engine -k "langserve.<lang>/"` and `python3 tests/fast_tests.py`.

score.py, parity, sweep, good and builds belong before a submission, not after each edit.

## What makes a test fast
A result is kept until code that the test reaches changes. So a test should reach little, and nothing outside the program.
- **Call the layer that has the bug.** A parser bug: the parser. A type relation: the relation. Only what needs a project uses `*_case`. Never `Workspace.open`.
- **No outside world**: no files on disk, processes, clock, environment, network, random numbers or threads. Files are texts in the test, passed as values. `std.sys.MemFs` does not help: a test that can reach it is HostEffectful, and its result is kept only when the patched compiler is told so (`BLOOD_CACHE_HERMETIC`, for tests that read nothing real).

Why a result is not kept, and the other traps: `.claude/skills/fast-iteration/SKILL.md`.
- **Library parts are stubs** of the few declarations used (`go_std`, `java_std`), not a JDK or GOROOT.
- **One thing each.** Ten small tests beat one large: only what an edit touches runs again, and a failure names its cause.
- **Expect a value**: `== ""` or `== "..."`, so that a failure prints both sides.

## What makes engine code fast to test
- Decide in functions of plain values; read and write at the edges. If a rule cannot be tested without a workspace, take the rule out into a function first.
- Pass what is used (`World`, `Doc`, a slice), not `Workspace`.
- Effects are asked for by `needs { ... }` and given only at entry points. Below them ask `Stop.rung()`, never `q.bell`. A `Q.*` function never writes `provide { Never }`: it would switch off the caller's stop.
- A runner calls the engine's own code. Do not copy a part of the scan into a runner: the copy grows stale and the test then checks the copy.

## When a case must stay on disk
Only when it is about what the disk holds: pom or Gradle files, jars, a real JDK, crates, Bazel module graphs. Put it under `tests/spec/<lang>/<name>` and add a line `<lang>/<name>: reason` to `tests/spec/ON_DISK.txt`.

## The check
`python3 tests/fast_tests.py [BASE]` looks at what was added since BASE (default `origin/main`) and refuses:
- a new case under `tests/spec` with neither a native test of the same name nor a line in `ON_DISK.txt`;
- a new test that opens a workspace, touches the system, or has no expectation;
- a new test whose result is not kept: each runs twice, and the second time must not run it.

Do not get round it. If a test truly has to do one of these things, write `// slow: reason` in its first line; it is listed for the reviewer.
