# Working on langserve

Very fast language servers written in [Blood](https://github.com/anomalyco/blood). They answer from the sources alone, better with a build
system, and never fall over on failures. Usable as a library, from an editor (LSP) and by language models (MCP).

## What it is for
Understanding code: what a name is, what type it has, who uses it, what it calls, and how it can fail. Checking types is a
means to that, not the aim. When choosing work, ask whether it makes an answer about real code righter, clearer or faster.

It must serve a repository that was just opened (nothing indexed, no other revision to compare with) as well as a change against
a base: diagnostics, hover, definitions, references, inlay hints and how code fails, all of them, in both. Measure both.

## Order of work
1. **The same index as the compiler.** For every name and expression in valid, real code: the same definition, the same uses and the
   same inferred type. Wrong is worse than unknown, unknown is worse than right.
2. **How code fails**, shown where it is written: for every function and call the errors it can give (exceptions, error values, panics),
   which of them, from where they come, and whether they are handled here. Known, "may also fail otherwise" and "cannot fail"
   are three different answers, and the reader must see which one it is.
3. **At once.** First answers before the project is read, better ones as it goes on, never one that is taken back.
4. **Three modes**: efficient (least memory), balanced, instant (fastest at any cost).
5. **Full type checking**, only once 1 to 4 are fully working. Until then nobody works on finding more mistakes (borrow checker, item
   rules, constants, exhaustiveness, planted mistakes). What there is stays: inference needs it. It never says that good code is broken.

Fully working means, for every language and on real projects:
- definitions, types, uses, implementations and call hierarchy measured against the compiler, and the same;
- how code fails measured, with nothing wrong and what is unknown marked as such;
- the first right hover near instant in a project never opened before, and no answer taken back;
- no false error on good code.

## Checking your own work
`python3 tests/validate.py build/dev --quick` after every edit, `python3 tests/validate.py build/dev --against OLD --oss ~/oss` before a
branch is handed over, OLD being the same kind of build of origin/main. It runs everything below, compares names, types, CPU and
memory with OLD, and exits 1 when anything got worse. `blood check` and `blood test` come before it.

## How it is measured
- `python3 tests/errors/score.py build/langserve tests/spec/<lang>`: small cases; `verify.py` there checks the cases themselves against
  the compiler.
- `python3 tests/parity/parity.py compare build/langserve -v`: real repositories against saved answers of the compilers. `names`
  snapshots hold the definition and type of every name, the others planted mistakes. The compiler runs once, to record; never to compare.
- `python3 tests/same_after_edits.py build/langserve PROJECT`: kept results equal checking everything again.
- `python3 tests/latency.py PROJECT FILE:LINE:COLUMN BINARY...`: how long hover takes while the project is read and checked,
  and that the binaries say the same.
- `python3 tests/kept.py build/langserve [OTHER-BUILD]`: they are dropped when a library, a build file, a setting, the environment or the program changes.
Report both sides always: what is right, and what is wrong or unknown. Everything found on a real repository becomes the smallest
project that shows it, in `tests/spec/<lang>/<rule>/`; a fix without a case is not finished.

## Layout (engine = everything in one flat namespace `langserve`; adapters = `namespace adapters`)
- `engine/syn/*` lexer + resilient hand-written parsers per language (`parse(lang, src, deep, mut Scratch)`), `File/Sym/Imp/Local`.
- `engine/idx/*` index (`Index.named`, `.within(file,h)` = cheap per-file lookup, `.members_of`, `.find(path)`, `.dir_files`), discovery, jars.
- `engine/proj/*` project model; `scan.blood` reads build files as text without running tools; `bzlmod.blood` resolver.
- `engine/sem/*` resolution. A **pure** question `Q` over a `World`; whatever is not loaded is asked for with `q.need(Want)`,
  the `Workspace` loads it and asks again. `ty` types, `scope`, `expr` (expression typing), one file per language, `ask` (what is
  at a position), `check` (diagnostics), `effects` (throws/errors), `feat` (hover, completion, signature, search).
- `engine/api.blood` the `Workspace` library facade. `cli/app/main.blood` command line.
- `adapters/outcome.blood` the interface for running build tools: write `pub fn run_<tool>(ask: Ask) -> Outcome needs {Process, Fs, Env...}`
  in your own `adapters/<tool>.blood`. Missing tool, failure, timeout, garbage output: always a useful partial `Outcome`.

**Diagnostics rule**: report only when every place a name could come from was looked at (`DEF_ABSENT`); `DEF_NONE` or
`q.doubt` = silence. A false positive on code that compiles is a bug; so is silencing a whole class of true ones to get there.
Bound recursion (`q.depth`, `q.burn()`), bounds-check token indexes (fuzz test feeds broken input).
Speed matters: no copying `Vec`s in hot paths where a view will do, no whole-index scans per lookup.

Prefer editing your own language's files. Shared files (`expr, scope, ask, check, effects, feat, ty, api, main`) may be edited
where your language needs it, with small local changes, since others edit them too and we merge.

## Commands (in your worktree)
- `blood check` ; `blood test` ; `blood test NAME --show-output` ; `blood build app.main -o build/langserve`
- `./build/langserve index|check <root> [path-filter]`, `def|refs|hover <root> <file>:<line>:<col>`, `search <root> <query>`
- Tests go beside the code as `*_tests.blood` with `test "..." { ... }` and `assert`. In-memory: `let ws = Workspace.new(); ws.put("a.go", "..."); ws.ask({ q => q.hover(ws.w.x.find("a.go") ?? 0, pos) })`.

## Blood notes (reference: github.com/anomalyco/blood, skills/blood/SKILL.md and its references/{language,traps,errors}.md; std/ and pkg/ there)
- No `let mut`, no `as`; `x.to_u32()`; params are `x: T` (read), `mut x: T`, `move x: T`. Pass `mut x` at call sites for non-receivers.
- `s[a..b]` of a str is a view: `.clone()` into a `let` before storing/returning/passing to a fn whose result is kept (`view_escapes`).
- `??` binds loosest: parenthesize. Two statements on one line need `;` after a block. `if x is .Some(y) { }`, `else { return }` via `?? return`.
- `needs { std.sys.Fs, std.sys.Env, std.sys.Process, std.tasks.Tasks }` rows on functions; tests use `provide { std.sys.SystemProcess, std.sys.OsFs... }` (grep std tests for the provider names).
- Fallible calls: `f() ?? default`, `(try f()).ok()`, `let x: Option<T> = try f()`.
- Closures that capture cannot be stored; pass them directly.
- `blood map --sig 'std.X*'`, `blood show --docs NAME` look things up.


## Building
`blood build app.main --dev -o build/langserve` while working, without `--dev` for timings. `sh tests/perf/release.sh OUT` makes the fastest one:
it counts what the cases do most and builds again with that, 7 to 16% fewer cycles for `check` (macOS; not tried on Linux). `blood check` first: it is quick.
When parser output or the snapshot layout changes, raise `SNAP_VERSION` in `engine/idx/cache.blood`.

## Native spec tests
In-memory spec tests live in `engine/spec/<lang>_*_tests.blood` and call `<lang>_case([(path, text), ...]) == ""`. A gap that is known is written as the string the runner gives; when it closes, the test fails and the string becomes `""`.
Each language's `*_case` calls that language's parser and checker directly (`engine/spec/*_direct_tests.blood`), without `Workspace.open`.
- Add a test: `test "<lang>/<name>" { assert <lang>_case([...]) == "" }` in `engine/spec/<lang>_more_tests.blood` (or the matching group file).
- Run one: `blood test engine -k "langserve.<lang>/<name>"`. All of a language: `-k "langserve.<lang>/"`.
- Use the compiler that keeps the results of these tests: Blood 0.0.25 with the patch of `uhvesta/fast-testing-cache`, and `BLOOD_CACHE_RUN_DEPENDENT=1`. After an edit in the code a test reaches: about 3 s; when it does not reach it: 0.3 s. A plain 0.0.25 runs them too, but every time anew.
- Below the entry points code asks `Stop.rung()` and says `needs { Stop }`; it never reads `q.bell`. A `Q.*` function never provides `Stop`: a `Never` inside would undo the caller's `BellStop`. Only `Workspace.*`, worker functions and tests provide it.
- How to write them so that they stay fast: `.claude/skills/fast-tests/SKILL.md`. `python3 tests/fast_tests.py` refuses new tests that are not; the merge queue runs it.
- Cases that need a real JDK, crates, jars or Bazel module graphs stay in `tests/spec/` and run with `python3 tests/errors/score.py build/langserve`.
- Only under `tests/spec` so far, since the direct runners set up a project otherwise than the tool does: `go/build_tags_future_version`, `go/testpkg_external_test_package`, `java/03_keywords_as_names`, `java/08_ctor_call_not_first`, `python/hover_class_replaced_by_decorator_call`, `python/hover_partly_unknown_alias`, `python/import_name_beside_in_package/pkg`, `python/import_package_that_others_extend`, `python/import_plain_directory_may_be_elsewhere`, `python/loop_apart_foreign_language`, `python/names_inst_attr_unknown_base`, `python/narrow_isinstance_of_unknown`.

## Who works on what
Java: branch `java`. Everything else: the main line. Each side merges the other often.

## Before a push

`python3 tests/oss/sweep.py build/langserve DIR` (with `--clone` the first time) checks real repositories that build. A
report that is not in `tests/oss/known.json` is a mistake of ours until the language's compiler says otherwise; the
script then exits 1. The cases under `tests/spec` do not show these mistakes.
