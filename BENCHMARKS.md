# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

| item | value |
|---|---|
| reset source/seed identity | `current/src/compiler.talma`, all 18 `current/lib/cmp/*.talma` modules, and `current/frozen.clif` are byte-identical to ledger parent `c5f915c81126188a84303373c5c797fa6c8ef648` |
| seed | `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) |
| source | `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) |
| benchmark | reset identity; no new timing run |
| preserved self-compile record | median 0.197631 s; min 0.196299 s; max 0.199787 s; population variance 9.121e-07 s²; peak RSS 127872 KiB |
| preserved record conditions | hakim-linux, Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D, 32 cores, Solus 4.9 Serenity, Python 3.14.11; one warm-up and nine timed trials |

The preserved self-compile record is historical provenance, not a reset timing
measurement. Its source and seed are the reset source and seed. The runner
reports each timed trial with minimum, median, maximum, and population variance;
wall time includes process startup. Peak RSS uses a separate
`os.fork`/`os.wait4` `ru_maxrss` pass. The interposer reports libc malloc/free
calls and requested bytes. No timing threshold or CI timing assertion is added.

<!-- endbenchmark-section:compiler -->

<!-- benchmark-section:workloads -->
## Workloads

The workload outcomes below are preserved measurements from the pre-reset
record available at `pre-cleanup`. They predate the reset and are not a reset
rerun. The preserved record identifies the source tree and seed (1360293
bytes, sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`)
used for these measurements. No later workload timing rerun is claimed. The
reset runs output checks but adds no timing rows.

These are single-host, single-session historical measurements with one warm-up
and nine timed runs per workload, size, and implementation. Ratios use medians;
raw stdout was compared byte-for-byte with `cmp` before timing. The recorded
conditions are hakim-linux, AMD Ryzen 9 9950X3D, 32 cores, Linux
7.3.8-378.current, Solus 4.9 Serenity, gcc 15.2.1, rustc 1.99.1, and Python
3.14.11. C peers use `-O0` and `-O2`; Rust uses `-O`. Benchmark and compile caps
are 32 GB and 4 GB `RLIMIT_AS`, respectively, with a 60 s per-process cap. The
timing instrument is `python3 time.perf_counter` around a process lifecycle;
peak RSS is a separate `ru_maxrss` pass. Output parity does not establish a
performance result.

<!-- endbenchmark-section:workloads -->

## Goal outcomes

| target | outcome | workload and largest size | Talma median (s) | T/C-O2 | T/Rust |
|---|---|---|---:|---:|---:|
| T-W1 | semi-met | literal_search, 256000000 buffer bytes | 0.163000 | 1.77x | 0.82x |
| T-W2 | semi-met | dir_walk, 16384 generated files | 0.011635 | 1.22x | 1.04x |
| T-W3 | not met | json_filter, 1600000 JSON records | 0.140291 | 1.98x | 2.81x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.087715 | 0.96x | 0.89x |
| T-W5 | beat both | sort_map, 3200000 i64 elements | 0.192703 | 0.75x | 0.74x |

## Measurement provenance and instrument limits

The reset parent is named by `TIERS.md` and materialized from git. The preserved
pre-reset working tree is available at `pre-cleanup`. Label and fixture tables
in the pull-request evidence are historical acceptance records; earlier
working-tree snapshots are not gate inputs.
Timing includes process start and cannot separate generation,
parsing, scanning, transformation, user time, or system time. Peak RSS includes
the loader and runtime and has no phase attribution. The interposer cannot
attribute allocation sites, detect overreads, or establish leak cleanliness.
Directory-walk measurements are filesystem and page-cache sensitive. The JSON,
bytecode, and buffer generators are included in workload timing. No performance,
memory-safety, bounded-memory, ownership, or reusable-process cleanup claim is
made beyond the recorded measurements and their limits.
