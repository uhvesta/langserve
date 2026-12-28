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
