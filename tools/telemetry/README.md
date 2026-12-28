# Local telemetry for Blood

Records where the time of each `blood` run went, as OTLP/JSON spans in files on this machine.
Nothing is sent over the network.

```sh
alias blood="$PWD/tools/telemetry/blood_telemetry.py"   # or put it first on PATH under any other name
export BLOOD_BIN=~/.local/share/blood-fast/blood        # else: `blood` on PATH, then ~/.blood/bin/blood

tools/telemetry/report.py                               # everything recorded
tools/telemetry/report.py --since 2h --top 30
tools/telemetry/report.py --compare 2026-12-27..2026-12-28 2026-12-28..   # FROM..TO FROM..TO
python3 tools/telemetry/test_telemetry.py
```

| Variable | Meaning |
| --- | --- |
| `BLOOD_TELEMETRY=0` | off |
| `BLOOD_TELEMETRY_DIR` | where to write (default `~/.cache/blood-telemetry`) |
| `BLOOD_TELEMETRY_MAX_MB` | size cap, oldest records go first (default 200) |
| `BLOOD_TELEMETRY_PHASES=0` | no per-stage spans |
| `BLOOD_TELEMETRY_MEMORY=0` | no memory samples |
| `BLOOD_MEMPROFILE=1` | allocation profile of this run, see below |
| `BLOOD_TELEMETRY_QUEUE_WAIT` | seconds a caller waited before starting the run |

## What is recorded

One line per run in `spans*.jsonl`: an OTLP `resourceSpans` document.

- Root span `blood <verb>`: arguments, worktree name, exit status, wall and CPU seconds, max RSS,
  queue wait, load average at both ends, core count, `BLOOD_JOBS`, hash of the compiler binary.
  For `test`: picked, executed, cached, passed, failed, skipped, refused.
- Child spans (`check`, `test`, `build`, `lint`): Blood's own stages, from `--self-profile-trace`.
- Events `blood.slow`: the slowest items Blood names (tests, emit units, query waves), with time.

The home directory is written as `~`, the user name as `<user>`, e-mail addresses as `<email>`.
Arguments for the program being run are only counted. No environment or output is stored.
Test and symbol names are stored.

## Memory: always on (macOS)

The root span has `blood.mem.peak_footprint_bytes` (the kernel's own lifetime peak of the blood process,
exact) and `blood.mem.tree_peak_bytes` (with the processes it started, as sampled). `metrics*.jsonl`
holds both over time as OTLP/JSON gauges, one line per run, with the run's `blood.trace_id`: a sample
every 100 ms, thinned to at most 600 points. `report.py` shows peaks by verb and worktree and compares
them. Max RSS misses compressed and swapped memory; the footprint counts it.

## Memory: allocation profiles

```sh
tools/telemetry/memprof.py run -- check              # or: BLOOD_MEMPROFILE=1 <queue wrapper> check
tools/telemetry/memprof.py run --at 2000 -- check    # one snapshot, when the footprint reaches 2000 MB
tools/telemetry/report.py --profiles
tools/telemetry/report.py --diff ID last
```

Each profile is a directory under `~/.cache/blood-telemetry/memprof/runs` (the last 20 are kept):

| File | |
| --- | --- |
| `summary.json` | trace id, peak, footprint at the snapshot, live bytes, vmmap's zones and fragmentation, top functions |
| `stacks.folded` | `root;...;leaf bytes`, the collapsed-stacks format of flamegraph tools (stacks.out) |
| `flamegraph.svg`, `icicle.svg` | the same tree with root at the bottom or at the top; hover for sizes |
| `profile.html` | zoom, search, flip; one file, no network |

It shows the heap that was live at the last snapshot, not every allocation made. Recursions are folded
into their first entry. In the graphs, nodes under 0.1 % are left out; `stacks.folded` has everything.

The run uses a symbol build (`~/.cache/blood-telemetry/symbols`), `MallocStackLogging=lite`,
`BLOOD_RT_NOCACHE=1` (else the runtime's 1 MiB small-block chunks are charged to whoever mapped them)
and a fresh Blood cache that is removed afterwards, so it is a cold run; `--cache DIR` keeps one.
It is slower and uses more memory than a plain run, and `report.py` leaves it out of the timing tables.
`run` refuses when less than 35 % of memory is free or a blood process over 1.5 GB is running.

Refresh the symbol build after the compiler changes, from the compiler's source root (a self-build:
several minutes and about 9 GB, so use the queue):

```sh
tools/telemetry/memprof.py build --queue /path/to/b
```

It runs `blood build blood.drive.main --symbols -o ...` and then, with the result,
`blood build --std-store ...`. `memprof.py adopt BINARY STD-STORE` takes a build that exists.

## Limits

- Stages are asked for only when neither stdout nor stderr is a terminal and `BLOOD_DAEMON` is not 1,
  because `--self-profile-trace` turns off colour, terminal framing and the daemon. `run` writes no
  trace. Test counts are read only when stdout is not a terminal.
- Blood 0.0.25's trace has no `check` stage (its time shows as `(outside any stage)`;
  `blood.check_wave_ms` on the root span gives the query waves among the slowest items), and no
  receipt hit counts or emit cache counts.
- Stages can nest, so their shares may add up to more than 100 %.
- The wrapper adds the start of one Python process (20 to 40 ms), plus about 10 ms where stages are
  asked for. The record is written after the wrapper has returned.
