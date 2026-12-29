# A change against its base

`langserve diff [BASE | A..B]`, the MCP tool `diff`, and `Workspace.diff` in the library say what a change does, by meaning:
what was declared differently, which errors are new, who is reached, what breaks for others, how it can fail now, what
nothing uses any more. The change is the working tree (or commit B) against a base: a commit, or for a branch the
commit where it left the other one. Without BASE that is `HEAD`.

## Two states, one index
There is one workspace. It is **turned** from one state to the other: the files that differ are parsed and entered,
all others stay as they are, with everything that was worked out about them. Nothing is held twice, and turning back costs the
same few files again.

- **What the other state's files are** (`engine/diff/asof.blood`): a layer over the file system. For the paths that
  differ it shows the contents the other state has (written once to `blobs/` in the cache, by git's own name for them), or that nothing
  is there; listings of directories follow. Everything that reads files, the project scan, the checks, what
  kept answers rest on, runs unchanged below that layer, so there is no second way of reading that could be
  forgotten. The working tree and git's index are never written.
- **Which paths differ** (`adapters/git.blood`): git says it. `git diff --raw` against the base, `git ls-files
  --others` for what is not tracked, `git cat-file --batch` for contents: three short processes. Reading packs ourselves would
  save about 20 ms and would have to follow deltas, alternates, worktrees, partial clones and new hash kinds.
  Nothing is fetched: contents that a partial clone lacks are named as missing. Submodules are left
  alone. What git ignores is the same in both states, as an installed library is.
- **What must be checked** is what the difference reaches: `reach` in `engine/api.blood`, by the digests of
  declarations, as after an edit in `serve`. All other files have the same errors in both states, so they are neither
  checked twice nor, if nothing was kept, once. A build file that changes the project model reaches everything.
- **Order**: base first, then now, so that the session ends in the state it was opened in. Results of the
  files that are not reached are taken along both ways; those of now are kept on disk as `check` keeps them.

If the settings (`langserve.toml`) differ, those of now hold for both: a rule that was switched on is not an error that somebody made.

## Matching
**Files**: by path; a file that went and one that came are the same file if git calls it a rename (contents at least half the same).

**Declarations** by kind, owner and name; overloads by equal parameters, then by equal text, then in order. What is
left on both sides: *moved* if name and text are the same elsewhere, *renamed* if owner and text without the name are.
Text is compared by its tokens, so layout and comments are told apart from code. A declaration is said to have changed
only for what is its own: a class whose method changed is not listed itself.

**Errors**, a pair being one error that was there before, in this order: same code and message
1. on a line that the text comparison calls the same line;
2. in the same declaration;
3. on a line that reads the same, in the same file or where its declaration moved to.

What is left is *new* (now) or *gone* (base). A pair on different lines has moved and is not mentioned. In a file that was not
edited each new error names its cause: the changed declaration that the names at the error lead to, in the state
where they lead somewhere, else one that the message names. If neither tells, it says so and lists the candidates.

## Levels
Each finding has a level and says why.
- `certain`: it follows from the language. Errors are the engine's own, which are never told of valid code; a removed name that
  other packages could use; a new exception that was found on the way.
- `likely`: true unless something unseen speaks against it: a parameter that got wider, uses that could not be
  resolved, an unused public function of an application.
- `all`: hints too (unused imports and the like), changes of layout and comments, what could not be told.

## Answers
Text for people, JSON (`format=json`) for programs; both begin with counts, then findings, most important first,
cut off at `limit`, with the number left out. A question may be narrowed with `what`: `summary`, `errors`,
`changes`, `reach`, `breaks`, `failures`, `unused`. Without it: counts of all, new errors in full.

    12 files, base 1a2b3c4 (main): 3 errors new, 1 gone, 14 there before in the 212 files that the change reaches
    new
      app/run.go:31:9: error: too few arguments to `Start` [arguments]
          caused by: function Start  srv/server.go:12, signature changed
    gone
      srv/server.go:40:2: error: undefined: `lgo` [undefined]

## Cost
Nothing when not asked for: no field is filled and no file is read before the first `diff`. With kept results: the
files that differ are parsed twice, and what they reach is checked once more. Without: parsing, and what is reached
twice.

## Diff-aware LSP, noise levels, and performance modes
The language server (`langserve serve` / `langserve lsp`) supports diff-aware diagnostics against a base revision:
- Configure via `--diff-base <rev>` on the command line, `diff_base = "HEAD"` in `langserve.toml`,
  `initializationOptions.diffBase`, `workspace/didChangeConfiguration` (`settings.langserve.diffBase`), or dynamically
  via `workspace/executeCommand` (`langserve.diffBase`).
- Query full diff, failure analysis, broken callers, or dead code from an editor via `workspace/executeCommand`
  (`langserve.diff`).
- **Noise levels** (`--noise minimal|balanced|strict|all`, `noise = "..."` in `langserve.toml`,
  `initializationOptions.noise`, `settings.langserve.noise`, or MCP `diff` `noise` parameter):
  - `minimal`: only certain new errors (in diff mode) or errors (suppressing warnings, hints, and unused).
  - `balanced` (default): standard errors and warnings, plus likely findings in diff mode.
  - `strict`: errors, warnings, breaking changes (`diff-break`), new failure modes (`diff-fail`), and unused/dead code (`unused-diff`).
  - `all`: everything including hints, info, and all diff findings (`certain`, `likely`, and `all`).
- **Performance modes** (`--performance` / `--perf efficient|balanced|instant`, `performance = "..."` in `langserve.toml`,
  or `initializationOptions.performance` / `initializationOptions.perf`):
  - `efficient`: least memory, single-threaded background checks, releases caches when idle.
  - `balanced` (default): parallel checks with moderate memory.
  - `instant`: all cores and look-ahead precomputation for open files.

## Left for later
Three states (both parents of a merge); blame of an error on a commit in between; a hosted review; build tools run on the base.
