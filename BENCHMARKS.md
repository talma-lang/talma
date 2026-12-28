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

<!-- benchmark-section:maintenance -->
## Maintenance

## Conditions

| item | value |
|---|---|
| tier | cranelift-0.138.2 |
| parent | json-filter-profile |
| outcome | maintenance; no performance claim; measured effects recorded |
| seed | `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) |
| assembler | `assembler/target/release/talma_assembler` |
| parent assembler | `parent/assembler/target/release/talma_assembler` |
| fixed point | clif_A == clif_B == clif_C == current/frozen.clif; sha256=e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641 |
| output parity | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with cmp before timing |
| wall time | not measured; host limitation stated |
| host limitation | No valid quiet-host session was established; wall time was not measured. Callgrind instrumentation overhead; host scheduling and I/O are outside this record |
| sort_map/sift regression | absent |
| caps | Callgrind `RLIMIT_AS=32000000000` and 120 s wall cap; compiles use 4000000000 bytes and 60 s |
| instrument | `valgrind --tool=callgrind` and `callgrind_annotate --threshold=100` |
| host | hakim-linux |

## Callgrind

Dynamic instruction counts include process startup under Valgrind instrumentation. They are not production wall-time or cycle measurements. Row order does not imply acceptance.

| workload | size | parent total Ir | child total Ir | delta Ir | child/parent | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 256000000 | 4613210811 | 4613210811 | 0 | 1.000000x | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 16384 | 47932004 | 47931990 | -14 | 1.000000x | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 1600000 | 2672369319 | 2672369305 | -14 | 1.000000x | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 8000000 | 2328148008 | 2328147994 | -14 | 1.000000x | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 3200000 | 1259209220 | 1259209230 | 10 | 1.000000x | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |
| sort_map | 800000 | 287715356 | 287715352 | -4 | 1.000000x | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |

## sort_map sift

The sift rows use the threshold-100 function annotation. The regression state is derived only from these two recorded measurements; it is not a performance threshold.

| size | parent sift Ir | child sift Ir | delta sift Ir |
|---:|---:|---:|---:|
| 800000 | 255167164 | 255167164 | 0 |
| 3200000 | 1129460938 | 1129460938 | 0 |
<!-- endbenchmark-section:maintenance -->
