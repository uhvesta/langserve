# LTO + PGO Release Build Pipeline

`tools/build_pgo.sh` automates a Profile-Guided Optimization (PGO) + Link-Time Optimization (LTO) release build of `langserve` using `blood build`'s native `--pgo` and `--lto` flags.

## Quickstart

```bash
# Default: ThinLTO + PGO trained on ~/oss-parity/{kubernetes,guava,tokio,django}
./tools/build_pgo.sh

# Custom output path, LTO mode, or blood wrapper
BLOOD_CMD="blood" ./tools/build_pgo.sh --lto thin -o build/langserve-pgo

# CI mode: train on built-in multi-language spec corpus + engine/ (no OSS repos needed)
./tools/build_pgo.sh --lto thin --ci -o build/langserve
```

### Options & Environment

| Flag / Env | Default | Description |
| --- | --- | --- |
| `-o, --out PATH` | `build/langserve-pgo` | Output path for the final optimized binary |
| `--lto MODE` | `thin` | LTO mode passed to `blood build --lto=` (`thin`, `full`, or `off`) |
| `--ci` | *(off)* | Train on built-in `tests/spec/{go,java,rust,python,starlark}` + `engine/` without OSS repos |
| `--oss-dir DIR` | `$LANGSERVE_OSS` or `~/oss-parity` | Directory containing OSS training repositories |
| `--repos LIST` | `kubernetes,guava,tokio,django` | Comma-separated training repository names |
| `--keep-prof DIR` | *(temp dir, cleaned on exit)* | Preserve raw/merged profiles and instrumented binary in `DIR` |
| `BLOOD_CMD` | `blood` | Command prefix used to invoke `blood` |
| `LLVM_PROFDATA` | auto (`PATH`, `llvm-profdata-*`, or `xcrun`) | Path to `llvm-profdata`; if unavailable, falls back to `--release --lto=<mode>` |

## How It Works

1. **Instrumented build**: Compiles `app.main` with `--release --pgo=generate=<profraw_dir>`.
2. **Multi-language training**: Runs `check --root <repo>` with `LANGSERVE_NO_CACHE=1` across available OSS repositories (`kubernetes`, `guava`, `tokio`, `django`). In `--ci` mode (or when none are present in `--oss-dir`), the script trains on the repository's built-in multi-language spec corpus (`tests/spec/{go,java,rust,python,starlark}`) plus `engine/`.
3. **Profile merge**: Merges all generated `.profraw` files into a single `langserve.profdata` using `llvm-profdata merge`. If `llvm-profdata` is unavailable on a runner, the script gracefully falls back to `--release --lto=<mode>` without failing the build.
4. **Optimized build**: Compiles the final binary with `--release --lto=<mode> --pgo=use=<profdata>`.

## CI Release Workflow

`.github/workflows/release.yml` builds every native-architecture release target (`linux_amd64`, `linux_arm64`, `darwin_arm64`) using `tools/build_pgo.sh --lto thin --ci -o build/langserve`. Each runner executes the PGO training pass natively when `llvm-profdata` is available and falls back cleanly to ThinLTO otherwise.

## Benchmark Results

Measured on macOS comparing standard `--release` (`main-5e6f35ef`, 23 MiB) against `--release --lto=thin --pgo=use=...` (`langserve-pgo-thin`, 25 MiB) with `LANGSERVE_NO_CACHE=1` on `check --root <repo>`:

| Repository | Language | Base CPU | PGO+LTO CPU | CPU Speedup | Base Wall | PGO+LTO Wall | Wall Speedup | Base / PGO RSS | Output Match |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `kubernetes` | Go | 8.94 s | 7.57 s | **+15.4%** | 3.35 s | 2.51 s | **+24.9%** | 778 / 793 MiB | **100% EXACT** |
| `guava` | Java | 5.84 s | 4.64 s | **+20.5%** | 1.68 s | 1.41 s | **+15.8%** | 166 / 173 MiB | **100% EXACT** |
| `tokio` | Rust | 3.94 s | 3.68 s | **+6.6%** | 1.87 s | 1.62 s | **+13.3%** | 357 / 352 MiB | **100% EXACT** |
| `django` | Python | 2.46 s | 2.21 s | **+9.8%** | 0.76 s | 0.52 s | **+31.0%** | 412 / 435 MiB | **100% EXACT** |

- **Correctness**: All 4 repositories produced 100% byte-identical stdout (identical SHA-256) and identical exit codes (`0`).
- **Profile size**: 4 `.profraw` files merged to a `7.2 MiB` `langserve.profdata`.
- **Binary size**: `23 MiB` (standard `--release`) vs `25 MiB` (`--release --lto=thin --pgo=use`).

## Notes

- **Stale function warnings**: When `--pgo=generate` is built without `--lto=thin` and `--pgo=use` is built with `--lto=thin`, `blood build` may report stale/unprofiled functions where cross-module inlining alters CFG hashes; the remaining profile data still delivers 7–21% CPU and 13–31% wall-clock speedups.
- **macOS toolchain**: On macOS, `llvm-profdata` is not on the default `PATH` and is resolved automatically via `xcrun --find llvm-profdata`.
