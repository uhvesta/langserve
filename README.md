# langserve

Language servers for **Go, Java, Python, Rust and Bazel/Starlark**, and for **Bash, Terraform, Helm,
YAML, TOML, JSON, Protocol Buffers and Markdown**, written in [Blood](https://github.com/anomalyco/blood): one binary,
one engine, no language runtime needed.

- **LSP server** for editors and **MCP server** for agents, over the same engine.
- **A library**: open a tree, or hand it sources in memory, and ask.
- **Works without a build.** Sources, the toolchains on the machine and build files read as text
  are enough. The real build tools (go, cargo, maven, gradle, bazel, python) make it exact when
  asked, and whatever part of them fails, the rest is still used.
- **Shows how functions fail** beside what they return: Rust error types and panics, Java checked
  and unchecked exceptions, Python `raise` and what builtins and the library raise (`open`, `int`,
  `json.loads`), Go error values, Starlark `fail`, followed through calls, without what is caught.

```
func (h *HugoSites) Build(config BuildCfg, events ...fsnotify.Event) (err error)
errors:
  error: "failed to acquire a build lock: %w"
  error via writeBuildStats()
  ... and whatever 4 unresolved call(s) raise
may panic:
  panic: "must have deps"
```

## Build and run

```bash
blood build app.main -o build/langserve
```

```bash
build/langserve ask failures symbol=Session.send --root ~/src/requests
```

`langserve tools` lists every question; `langserve check` prints diagnostics and
`langserve status` says what was indexed and what the build files gave.

### Dead code

```
$ langserve dead --root ~/src/hugo
tpl/internal/go_templates/texttemplate/exec.go:772:1: 107 lines, certain: method state.evalCallOld: private, and nothing uses it
    with ...
```

`langserve dead [path]` lists what can be deleted, most lines first: declarations that no entry point,
test or public interface of a library reaches (rings that only name themselves included), with what
goes along when they go, and unused imports, variables, parameters, dependencies and statements that
never run. `certain`: the language lets nobody else use it. `likely`: nothing in the project does, but
reflection or another repository might. `only tests use it`: what it says. In an editor, the certain
ones in open files appear faded.

### Protocol Buffers

A name in a `.proto` file and what `protoc` and its plugins make of it in Go, Java, Python, Rust (prost, tonic,
rust-protobuf) and C++ are one thing. Definition of `order.getItemsCount()` or `Order_KIND_GIFT` gives the `.proto`
declaration first and the generated source second; references give the same list from either side: uses in `.proto` files
and in the source of every language. See `docs/proto.md`.

### Editors

Run `langserve serve` on stdin/stdout. It supports hover, definition, type definition,
implementation, references, highlight, symbols, completion (with the import a name needs), signature
help, rename, call and type hierarchy, semantic tokens, folding, selection, inlay hints (failures a
declaration does not mention), diagnostics, quick fixes and formatting through the usual formatters. `rename` edits only uses it
resolved, and says how many it left alone. The commands `langserve.build` and `langserve.status`
run the build tools and report on them.

### Agents

```json
{ "mcpServers": { "langserve": { "command": "langserve", "args": ["mcp", "--root", "/path/to/repo"] } } }
```

The same server debugs: `debug_launch`, `debug_attach`, breakpoints, stepping, stacks, variables and
evaluation for Go (delve), Python (debugpy), Rust and native programs (gdb or lldb) and Java (built
in, needs only a JDK). Each answer says why the program stopped and shows the source, stack and
locals there. `langserve debug` gives the same tools in a terminal.

- `test` in `debug_launch` runs one test by name: a Go test or subtest, a Rust test (from a Cargo
  directory or a test binary), a pytest or a JUnit test. It also stops where the test fails.
- A single `.c`, `.cpp` or `.rs` file is compiled first; a `.jar` is started as it is.
- A breakpoint with `watch` stops when a variable, field or element is written (gdb, delve, Java,
  and Python 3.12 or later; not lldb).
- `debug_run_to` runs to a line once. `debug_why` tells which statement last wrote a value, by
  running a program started under gdb a second time in the background.
- `debug_attach` takes a process id, or the port of `dlv --headless`, `debugpy --listen`,
  `gdbserver` or a JVM with jdwp.

## Modes

| mode | what it does |
|---|---|
| `index` | search, outline and navigation; no diagnostics, nothing read outside the tree |
| `source` | best effort from sources, installed toolchains and build files, running nothing |
| `build` | asks the build systems for source roots, dependencies and compiler errors |
| `auto` | `source` at once, upgraded in the background as `build` answers arrive |

The language server is progressive in every language. It answers `initialize` before reading
anything, works from the sources as soon as they are indexed, checks open files first and the rest of
the workspace in the background (`background_check = false` turns that off), and takes in each build
tool's answer the moment it arrives: first the project's shape, then what the compilers say. Requests
are never held up by a build.

A diagnostic is reported only when the engine knows everything it depends on. If an import, a base
class or a macro could not be resolved, nothing is claimed about names that might come from it.

## Configuration: `langserve.toml`

Every setting is optional, and a mistake in one table is reported without losing the others.

```toml
mode = "auto"
performance = "balanced"        # or "efficient", "instant"
languages = ["go", "python"]    # default: all
disable = ["gradle"]            # built-in adapters not to run
offline = true                  # do not let build tools download
timeout = 600                   # seconds, for each build tool

# Any build system: a command that prints a project model.
[[build]]
name = "pants"
detect = ["pants.toml"]         # run where this file is; omit to run once at the root
command = ["./tools/langserve-model"]
format = "json"                 # or "paths": one source root a line, with `language`
replaces = ["python"]

[format]                        # default: gofmt, rustfmt, ruff or black, google-java-format, buildifier
python = ["black", "-q", "-"]   # reads standard input; {path} is the file

[schemas]                       # JSON Schemas for YAML, JSON and TOML files, by glob from the root
"deploy/**/*.yaml" = "schemas/deploy.json"

# "certain" (default) reports only what cannot work: code that does not compile, names that nothing
# binds, imports that are not there, calls with the wrong arguments and members that a value
# surely lacks. Python does not enforce annotations, so disagreements with written types (an argument,
# a result, an override, a value that may be None) are reported by "all" only, as type checkers do.
# Also `--checks` on the command line and the LSP option `python.checks`.
[python]
checks = "certain"

# Write into the code what can go wrong, as inlay hints, the way editors show inferred types:
# "functions": after a signature, the errors it does not declare; "calls": after each call as well.
# Default "off". An editor can set it itself: the LSP option `hints.errors`, or a change of settings.
[hints]
errors = "calls"
# Also inferred types of variables and parameter names at calls, and in multi-line method chains
# and on closures (Rust) the types in between. All default false, and are set the same ways.
types = true
parameters = true
closures = false
chains = false

# "certain" (default) reports what the Rust type checker finds; "off" leaves that out, for a check
# that costs less. Hover and definitions are the same. Also the LSP option `rust.checks`.
[rust]
checks = "certain"

# References of a name from a `.proto` file leave out those inside generated files; true includes them. Also the LSP option
# `proto.generated` and the argument `generated` of the tool `references`.
[proto]
generated = false

# What `langserve dead` must take for used, besides what it knows itself.
[dead_code]
library = false                 # public names are nobody else's business; default: seen from the build files
roots = { paths = ["plugins/**"], names = ["handle_*"], annotations = ["Scheduled"] }

[[debugger]]
name = "my-debugger"
languages = ["go"]
command = ["my-dap", "--port", "{port}"]
transport = "tcp"               # or "stdio"
```

The model is JSON; every key is optional and paths are relative to where the command ran:

```json
{
  "source_roots": [{ "language": "python", "dir": "src" }],
  "modules": [{ "language": "rust", "name": "k", "dir": "k", "root": "k/src/lib.rs", "deps": { "serde": "/path/to/serde" } }],
  "classpath": ["lib/a.jar"],
  "complete": ["python"],
  "diagnostics": [{ "path": "src/a.py", "line": 2, "column": 3, "severity": "error", "message": "..." }],
  "errors": ["target //x failed"]
}
```

A language in `complete` has all its dependencies listed, so a missing import is an error. A
command that fails after printing a model still contributes it.

## As a library

```blood
let ws = langserve.Workspace.new()                       // in memory, no disk
ws.put("/m/app.py", source)
let hover = ws.hover("/m/app.py", offset)                // .code, .ty, .fails, .doc

let repo = langserve.Workspace.open(root, .Source, 31, id)     // a tree, with the cache; `id` tells builds of your program apart, as `langserve.program_id()` does
for u in repo.references(path, offset) { ... }
```

`engine` has no dependency on the servers or on any build tool; `adapters` adds the build systems.

## Cache

Parsed files are kept under `$LANGSERVE_CACHE` (default: the user's cache directory), one snapshot
per checkout. Files are matched by content, so a second checkout of the same repository starts from
the first one's snapshot. `LANGSERVE_NO_CACHE=1` turns it off. It is always safe to delete.

`LANGSERVE_RUST_TYPES=0` turns the Rust type checker off, for its reports and for hover and
definitions, and the cache with it.
