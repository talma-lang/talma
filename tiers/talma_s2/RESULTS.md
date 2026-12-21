# talma_s2 view results

## Summary

Measured with the `talma_s2` compiler built from `talma_s2/frozen.clif`
(`878773` bytes, sha256
`947ba71dc86c95963b63444ea18bdb86c8df07c371443aaff5894fad401ad39d`):
`view_ops` at 200000, 2000000, and 20000000, with the no-copy interposer
observable, the `view_ops_raw` control, M9b drop observations, and Valgrind
memcheck; peer implementations are C (`-O0`, `-O2`) and Rust (`-O`). Full
tables and conditions are below.

| workload | size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| view_ops | 20000000 | 0.064193 | 0.063951 | 0.031990 | 0.032033 | 1.00x | 2.01x | 2.00x |

At 20000000 `view_ops` is 1.00x C-O0, 2.01x C-O2, and 2.00x Rust. The
no-copy interposer observable records 80 requested bytes for two view cells
independent of length (`4 3 1 136` at n=16 and `4 3 1 8296` at n=4096), and
the 20000000 peak RSS is 40420 KiB for Talma against 40676, 40904, and
41232 KiB for C-O0, C-O2, and Rust.

Caveats: the 200000 row is floor-influenced (the Talma median 0.001628 s is
1.02x the 0.001592 s empty-process instrument floor; the 2000000 and
20000000 rows are above the floor); timing includes process start; the table
is best-of-9 on one machine in one session; ratios use medians; peak RSS,
interposer, and control passes are separate from timing; and Valgrind cannot
see RC imbalance.

Measured with the `talma_s2` compiler built from `<repo>/talma_s2/frozen.clif`
(`878773` bytes, sha256 `947ba71dc86c95963b63444ea18bdb86c8df07c371443aaff5894fad401ad39d`). `talma_s1/RESULTS.md` and
`talma_benchmarks/strings/RESULTS.md` are unchanged.

## Conditions

| item | value |
|---|---|
| machine | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| kernel | Linux 7.3.8-378.current |
| distro | Solus 4.9 Serenity |
| C compiler | gcc (Solus) 15.2.1 20260604 |
| Rust compiler | rustc 1.93.0 (254b59607 2026-01-19) |
| Valgrind | valgrind-3.25.0 |
| perf | perf version 7.3.8 |
| seed | `<repo>/talma_s2/frozen.clif` (878773 bytes, sha256 `947ba71dc86c95963b63444ea18bdb86c8df07c371443aaff5894fad401ad39d`) |
| compiler build | `talma_assembler <repo>/talma_s2/frozen.clif S2.o; cc -o S2 S2.o` |
| best-of | 9 |
| C flags | `-O0`, `-O2` |
| Rust flags | `-O` |
| benchmark run cap | 32000000000 bytes vmem (`RLIMIT_AS`, 32 GB) |
| compile cap | 4000000000 bytes vmem (`ulimit -v`, 4 GB) |
| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timing instrument | `python3 time.perf_counter` around one exec, best of 9 |
| quiet check | `machine quiet at start (no process above 5% CPU)` |
| instrument floor | 0.001592 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |

The timing instrument sees process start plus run and cannot separate user
from system time. Peak RSS is the kernel's maximum resident set including
loader/runtime and does not attribute RSS to a phase. The interposer counts
malloc/free calls and requested bytes; it cannot attribute a missing free to
a site or see an overread inside an allocation. Valgrind cannot see RC
imbalance; its slowdown bars timing claims. perf stat counts retired user
instructions; perf record samples hot sites and misses short phases.

## Results (view_ops)

Times in seconds; min, median, population variance over 9 runs; ratios use medians.

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.001582 | 0.001628 | 5.073e-09 | 0.001534 | 0.001600 | 1.396e-09 | 0.001571 | 0.001578 | 1.470e-09 | 0.001541 | 0.001610 | 2.588e-09 | 1.02x | 1.03x | 1.01x |
| 2000000 | 0.007702 | 0.007732 | 8.824e-10 | 0.007694 | 0.007801 | 3.821e-09 | 0.003642 | 0.003688 | 4.600e-09 | 0.003659 | 0.003704 | 1.119e-09 | 0.99x | 2.10x | 2.09x |
| 20000000 | 0.064039 | 0.064193 | 1.242e-08 | 0.031906 | 0.063951 | 2.549e-04 | 0.031895 | 0.031990 | 1.143e-09 | 0.031951 | 0.032033 | 2.729e-09 | 1.00x | 2.01x | 2.00x |

The 200000 row is floor-influenced: the Talma median 0.001628 s is 1.02x the
0.001592 s instrument floor, so part of that row's time and ratios is process
startup; the 2000000 and 20000000 rows are above the floor.

## Scaling

Talma median ratio per size step: 200000->2000000: 4.75x; 2000000->20000000: 8.30x

## Peak RSS (KiB)

| workload | size | talma | c0 | c2 | rust |
|---|--:|--:|--:|--:|--:|
| view_ops | 200000 | 5516 | 5508 | 5516 | 5532 |
| view_ops | 2000000 | 5516 | 5736 | 5804 | 6028 |
| view_ops | 20000000 | 40420 | 40676 | 40904 | 41232 |

## No-copy observable (interposer)

`view_nocopy` over lengths 16/256/4096: view constructions add exactly 80
requested bytes (2 view cells x 40) on top of `2*n+24` for base and
stringCopy. The `view_ops` interposer run at n=200000 records `5 5 0 400168`
(`M F LIVE BYTES`; expected M=5, view delta = BYTES - 2*n - 24 - 64 = 80).

| n | M F LIVE BYTES | view bytes delta |
|--:|--:|--:|
| 16 | 4 3 1 136 | 80 |
| 256 | 4 3 1 616 | 80 |
| 4096 | 4 3 1 8296 | 80 |

## View byte access vs raw-load control (A6/A7-style)

`view_ops` uses the `talmaViewByte` helper call per byte and inherits the
s1 A7 qualification; `view_ops_raw` reads the view `bytes` field with raw
`loadI8` via `rawV`. `perf stat -e instructions:u` is min of 3 runs; wall
is best-of-9 `time.perf_counter`. Output equality checked with `cmp`.
Falsifier: per-access instruction delta varying with view length, or view
requested bytes growing with `n`. The raw-load control is expected to be
faster on longer views (0.50x raw/view wall at 20M); that is the A7
qualification, while the no-copy view allocation advantage is asserted
separately above.

| size | view_ops instr | raw instr | delta instr | delta/byte | view_ops wall med (s) | raw wall med (s) | raw/view wall |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 7895972 | 3545464 | 4350508 | 21.753 | 0.001574 | 0.001610 | 1.02x |
| 2000000 | 77731249 | 34230738 | 43500511 | 21.750 | 0.007740 | 0.007719 | 1.00x |
| 20000000 | 776074668 | 341074140 | 435000528 | 21.750 | 0.064124 | 0.031977 | 0.50x |

perf stat at largest size: `perf stat -e cycles,instructions,cache-misses,branch-misses -x, -o out -- view_ops` succeeded:

- cycles:u 175574082
- instructions:u 776074663
- cache-misses:u 175975
- branch-misses:u 3317

perf record at largest size: unavailable on this host (Failure to open event 'cpu/cycles/Pu' on PMU 'cpu' which will be removed.)
Limits: perf stat counts the full process including loader startup; perf record failed under the host's perf_event restrictions, so sampled hot sites were not recorded, and neither instrument sees RC or heap correctness.

## M9b drop observations

Talma fixed-k loops at owner lengths 16/256/4096 (best-of-9 wall medians):
`view_drop_live` keeps the owner live while constructing/dropping views
(view own drop O(1)); `view_drop_last` drops the last owner reference each
iteration (includes an O(n) stringCopy plus the shipped O(24+n) poison
free, so it does not isolate poison from copy).

At n=16 and n=256 the drop_last medians are at or near the 0.001592 s instrument floor; n=4096 is the above-floor row.
| n | drop_live min | drop_live med | drop_live var | drop_last min | drop_last med | drop_last var |
|--:|--:|--:|--:|--:|--:|--:|
| 16 | 0.003629 | 0.003685 | 1.342712e-09 | 0.001569 | 0.001580 | 1.544427e-09 |
| 256 | 0.003638 | 0.003678 | 1.204356e-09 | 0.001579 | 0.001591 | 1.828148e-09 |
| 4096 | 0.003629 | 0.003678 | 2.914301e-09 | 0.007739 | 0.007778 | 1.349989e-09 |

## Valgrind memcheck

Command: `valgrind --leak-check=full --error-exitcode=99 <fixture>`.
Version: `valgrind-3.25.0`. Fixture set: `view_owner_live`, `view_nested_owner`,
`view_field` from `talma_s2/test`, and `view_ops` at n=200000.

- view_owner_live: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- view_nested_owner: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- view_field: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- view_ops: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)

Valgrind cannot see RC imbalance (the interposer and dec-below-zero traps
cover that) and its slowdown bars timing claims.

## Output equality

Every view_ops (size) triple was checked before timing: raw stdout of
Talma, C -O0, C -O2, and Rust compared byte-for-byte with `cmp`. The raw
control output matched view_ops at each size before timing.
