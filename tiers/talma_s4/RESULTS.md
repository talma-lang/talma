# talma_s4 results

## Summary

Measured with the `talma_s4` compiler built from `<repo>/talma_s4/frozen.clif`
(`916453` bytes, sha256 `bfe002c852cf4773b8167d823833f01aeadd4da5c33de1e1600571032e6d248b`): `format_ops` and
`build_fmt_s4` at 200000, 2000000, and 20000000 records, plus the
`format_ops_raw` pattern-specific raw control, against C (`-O0`, `-O2`)
and Rust (`-O`) peers. Full tables, conditions, and limits are below.

| workload | size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| format_ops | 20000000 | 2.667599 | 2.367450 | 1.716490 | 1.015554 | 1.13x | 1.55x | 2.63x |
| build_fmt_s4 | 20000000 | 1.165459 | 0.965514 | 0.664894 | 0.614839 | 1.21x | 1.75x | 1.90x |

At 20000000 records, `format_ops` is 1.13x C-O0, 1.55x C-O2, and 2.63x Rust; `build_fmt_s4` is 1.21x C-O0, 1.75x C-O2, and 1.90x Rust. The raw control records a constant 1725.000 instructions/record delta and a 0.66x raw/helper wall ratio at 20000000 records.

Caveats: the smallest rows can be floor-influenced; compare each median
with the reported instrument floor (0.001591 s). Timing includes process
start; the table is best-of-9 on one machine in one session; ratios use
medians; peak RSS, interposer, perf, and Valgrind runs are separate passes;
and Valgrind cannot see RC imbalance.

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
| seed | `<repo>/talma_s4/frozen.clif` (916453 bytes, sha256 `bfe002c852cf4773b8167d823833f01aeadd4da5c33de1e1600571032e6d248b`) |
| compiler build | `talma_assembler <repo>/talma_s4/frozen.clif S4.o; cc -o S4 S4.o` |
| best-of | 9 |
| C flags | `-O0`, `-O2` |
| Rust flags | `-O` |
| benchmark run cap | 32000000000 bytes vmem (`RLIMIT_AS`, 32 GB) |
| compile cap | 4000000000 bytes vmem (`ulimit -v`, 4 GB) |
| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timing instrument | `python3 time.perf_counter` around one exec, best of 9 |
| quiet check | `machine quiet at start (no process above 5% CPU)` |
| instrument floor | 0.001591 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |

The timing instrument sees process start plus run and cannot separate user
from system time. Peak RSS is the kernel's maximum resident set including
loader/runtime and does not attribute RSS to a phase. The interposer counts
malloc/free calls and requested bytes; it cannot attribute a missing free to
a site or see an overread inside an allocation. Valgrind cannot see RC
imbalance; its slowdown bars timing claims. perf stat counts retired user
instructions; perf record samples hot sites and misses short phases.
Smallest-size rows can be floor-influenced: compare each median with the
reported instrument floor (0.001591 s) before reading ratios.

## Results (format_ops)

Sizes are record counts; each record is 59 bytes (6 scalars + 5 signed
integers, including runtime-constructed i64 min). Times in seconds; min,
median, population variance over 9 runs; ratios use medians.

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.031918 | 0.031943 | 2.044e-09 | 0.031838 | 0.031955 | 7.382e-09 | 0.031898 | 0.031944 | 8.259e-10 | 0.015806 | 0.015858 | 1.320e-09 | 1.00x | 1.00x | 2.01x |
| 2000000 | 0.264239 | 0.264470 | 2.475e-04 | 0.264359 | 0.264469 | 3.902e-09 | 0.214318 | 0.214425 | 2.341e-09 | 0.114190 | 0.114249 | 5.374e-09 | 1.00x | 1.23x | 2.31x |
| 20000000 | 2.666915 | 2.667599 | 2.503e-04 | 2.367259 | 2.367450 | 2.741e-08 | 1.716290 | 1.716490 | 3.608e-08 | 1.015370 | 1.015554 | 2.483e-04 | 1.13x | 1.55x | 2.63x |

## Results (build_fmt_s4)

Sizes are record counts. The unchanged baseline source
`build_fmt/build_fmt.talma` uses the raw `appNum` loop; this source uses
`formatInt`. Times in seconds; min, median, population variance over 9
runs; ratios use medians.

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.015771 | 0.015884 | 2.815e-09 | 0.015747 | 0.015891 | 4.407e-09 | 0.007691 | 0.007795 | 5.164e-09 | 0.007713 | 0.007749 | 4.363e-09 | 1.00x | 2.04x | 2.05x |
| 2000000 | 0.114096 | 0.114235 | 5.379e-09 | 0.114111 | 0.114232 | 4.941e-09 | 0.064017 | 0.064123 | 2.109e-09 | 0.064093 | 0.064156 | 2.512e-09 | 1.00x | 1.78x | 1.78x |
| 20000000 | 1.165200 | 1.165459 | 4.330e-04 | 0.965320 | 0.965514 | 1.435e-08 | 0.664649 | 0.664894 | 1.236e-08 | 0.614506 | 0.614839 | 1.660e-08 | 1.21x | 1.75x | 1.90x |

## Scaling

format_ops Talma median ratio per size step: 200000->2000000: 8.28x; 2000000->20000000: 10.09x
build_fmt_s4 Talma median ratio per size step: 200000->2000000: 7.19x; 2000000->20000000: 10.20x

## Raw control vs helper (A6/A7-style)

`format_ops` formats the corpus with `formatScalar` and `formatInt`
(direct helper calls); `format_ops_raw` writes the same fixed scalar
pattern bytes and decimal digits with inline `storeI8`/`idiv`/`irem`
code. The raw control is pattern-specific, not a general formatter.
`perf stat -e instructions:u` is min of 3; wall is best-of-9. Output
equality is checked with `cmp` before timing. Falsifier: delta per record
varying with record count. Instrument limits: perf stat counts the full
process including loader startup; wall time includes process start; neither
isolates microarchitecture effects.

| records | format_ops instr | raw instr | delta instr | delta/record | format_ops wall med (s) | raw wall med (s) | raw/helper wall |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 603735416 | 258734645 | 345000771 | 1725.004 | 0.031965 | 0.031978 | 1.00x |
| 2000000 | 6036135818 | 2586134897 | 3450000921 | 1725.000 | 0.264507 | 0.214449 | 0.81x |
| 20000000 | 60360141020 | 25860138464 | 34500002556 | 1725.000 | 2.667591 | 1.766530 | 0.66x |

perf stat at largest format_ops size: `perf stat -e cycles,instructions,cache-misses,branch-misses -x, -o out -- format_ops` succeeded:

- cycles:u 14516606709
- instructions:u 60360141082
- cache-misses:u 23056
- branch-misses:u 36956

perf record at largest size: unavailable on this host (Failure to open event 'cpu/cycles/Pu' on PMU 'cpu' which will be removed.)
Limits: perf stat counts the full process including loader startup; neither
perf instrument sees RC or heap correctness. perf record samples hot sites
and misses short phases.

## Peak RSS (KiB)

| workload | size | talma | c0 | c2 | rust |
|---|--:|--:|--:|--:|--:|
| build_fmt_s4 | 200000 | 6772 | 7528 | 7600 | 8080 |
| build_fmt_s4 | 2000000 | 48040 | 49164 | 49168 | 49548 |
| build_fmt_s4 | 20000000 | 496572 | 496288 | 496292 | 496780 |
| format_ops | 200000 | 13448 | 13776 | 14080 | 13996 |
| format_ops | 2000000 | 117548 | 117812 | 118044 | 118368 |
| format_ops | 20000000 | 1155848 | 1156104 | 1156340 | 1156596 |

## Allocation observables (interposer)

`LD_PRELOAD` interposer reports `M F LIVE BYTES` (malloc count, free count,
live count, requested bytes). Expected: w8_format_pure 0 0 0 0 (format
helpers allocate nothing); w8_conv 1 1 0 26 (one 24+2 String cell);
w4_bjq 1 1 0 48 (one 24+24 String cell); format_ops and format_ops_raw
2 2 0 14400128 at 200000 records (buffer 14400064 + output 64);
build_fmt_s4 2 2 0 9600128 at 200000 records (buffer 9600064 + output 64).

| fixture | M F LIVE BYTES |
|---|---|
| w8_format_pure | 0 0 0 0 |
| w8_conv | 1 1 0 26 |
| w4_bjq | 1 1 0 48 |
| format_ops_200000 | 2 2 0 14400128 |
| build_fmt_s4_200000 | 2 2 0 9600128 |
| format_ops_raw_200000 | 2 2 0 14400128 |

## Valgrind memcheck

Command: `valgrind --leak-check=full --error-exitcode=99 <fixture>`.
Version: `valgrind-3.25.0`. Fixture set: w1_scalar, w2_int, w3_nontrap, w8_conv,
w4_bjq (spliced), format_ops at 200000 records, build_fmt_s4 at 200000
records.

- w1_scalar: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- w2_int: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- w3_nontrap: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- w8_conv: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- w4_bjq: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- fo_200000: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- bf_200000: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)

Valgrind cannot see RC imbalance (the interposer and dec-below-zero traps
cover that) and its slowdown bars timing claims.

## Output equality

Every format_ops and build_fmt_s4 size was checked before timing: raw
stdout of Talma, C -O0, C -O2, and Rust compared byte-for-byte with `cmp`.
The raw control output matched format_ops at each size before timing.
