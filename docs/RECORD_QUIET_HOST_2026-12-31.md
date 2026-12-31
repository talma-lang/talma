# Quiet-host workload benchmark record (2026-12-31, 46cc986)

Advisor quiet-host two-profile record on `main` at
`46cc986797c51cbf11926aa57a243f53bb9880a4`, timed about 13:59Z on
2026-12-31. Command: `bash benchmarks/workloads/run.sh --out <path>` with
defaults (seed `current/frozen.clif`, both profiles, five workloads, all
three sizes, one warm-up, N=9 timed runs, byte-equal output check). The
quiet check passed (no process above 5% CPU at start, loadavg 0.33 0.34
0.45). This is a child-only current record: it has no parent tree and makes
no parent-relative comparison. `BENCHMARKS.md` still carries the #117
parent-mode record; the reader-facing layout in Next work item 6 folds
this record in.

<!-- benchmark-section:workloads -->
## Workloads

## At a glance

Single-host, single-session measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians; output equality was checked byte-for-byte with `cmp` before timing. No timing threshold is asserted and no phase-2 tool claim is made.

| workload | largest size | Talma med (s) | C-O0 med (s) | C-O2 gcc med (s) | C-O2 clang med (s) | Rust med (s) | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.097184 | 0.231104 | 0.091156 | 0.065863 | 0.068401 | 0.42x | 1.07x | 1.48x | 1.42x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.009868 | 0.009681 | 0.009664 | 0.009763 | 0.011110 | 1.02x | 1.02x | 1.01x | 0.89x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050709 | 0.241113 | 0.070001 | 0.045148 | 0.044106 | 0.21x | 0.72x | 1.12x | 1.15x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.081281 | 0.166585 | 0.089871 | 0.090307 | 0.092071 | 0.49x | 0.90x | 0.90x | 0.88x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.192859 | 0.417368 | 0.259006 | 0.240162 | 0.166691 | 0.46x | 0.74x | 0.80x | 1.16x | byte-equal (`cmp` exit 0) |

## Conditions

| item | value |
|---|---|
| host | hakim-linux |
| cpu | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| kernel | Linux 7.3.8-378.current |
| distro | Solus 4.9 Serenity |
| gcc | gcc (Solus) 15.2.1 20260604 |
| clang | clang version 22.1.8 (Solus 22.1.8-141) |
| rustc | rustc 1.99.1 (58cf8f9c3 2026-10-13) |
| python | 3.14.11 |
| seed | `current/frozen.clif` (2257284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27` |
| collections root | `collections/lib` |
| collections tree sha256 | `23b283c1629e6817ab9926213c7d379448e4b51da262c9a86efe2691a3c47df3` |
| compiler build | `assembler/target/release/talma_assembler <seed> child.o; cc -o child_compiler child.o` |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| C flags | `gcc -O0`, `gcc -O2` |
| clang flags | `clang -O2` |
| Rust flags | `-O` |
| benchmark run cap | 32 GB vmem (`RLIMIT_AS`, 32000000000 bytes) |
| compile cap | 4 GB vmem (`RLIMIT_AS`, 4000000000 bytes) |
| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling; one warm-up and N=9 timed runs |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.33 0.34 0.45 1/2042 2370178 |
| cpu frequency | 5553.590 MHz |
| instrument floor | 0.000927 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |

Workload sizes:

| workload | sizes | unit |
|---|---|---|
| literal_search | 16000000, 64000000, 256000000 | buffer bytes |
| dir_walk | 1024, 4096, 16384 | generated files |
| json_filter | 100000, 400000, 1600000 | JSON records |
| expr_interp | 500000, 2000000, 8000000 | 8-instruction groups |
| sort_map | 200000, 800000, 3200000 | i64 elements |

Source paths:

| workload | Talma | C (gcc -O2 and clang -O2) | Rust |
|---|---|---|---|
| literal_search | `benchmarks/workloads/literal_search/literal_search.talma` | `benchmarks/workloads/literal_search/literal_search.c` | `benchmarks/workloads/literal_search/literal_search.rs` |
| dir_walk | `benchmarks/workloads/dir_walk/dir_walk.talma` | `benchmarks/workloads/dir_walk/dir_walk.c` | `benchmarks/workloads/dir_walk/dir_walk.rs` |
| json_filter | `benchmarks/workloads/json_filter/json_filter.talma` | `benchmarks/workloads/json_filter/json_filter.c` | `benchmarks/workloads/json_filter/json_filter.rs` |
| expr_interp | `benchmarks/workloads/expr_interp/expr_interp.talma` | `benchmarks/workloads/expr_interp/expr_interp.c` | `benchmarks/workloads/expr_interp/expr_interp.rs` |
| sort_map | `benchmarks/workloads/sort_map/sort_map.talma` | `benchmarks/workloads/sort_map/sort_map.c` | `benchmarks/workloads/sort_map/sort_map.rs` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006696 | 0.006927 | 0.007963 | 1.462e-07 | 0.014798 | 0.015339 | 0.015878 | 8.248e-08 | 0.006451 | 0.006956 | 0.007575 | 1.005e-07 | 0.004833 | 0.005064 | 0.006000 | 1.899e-07 | 0.005083 | 0.005152 | 0.005803 | 6.022e-08 | 0.45x | 1.00x | 1.37x | 1.34x |
| 64000000 | 0.024118 | 0.024714 | 0.025033 | 9.766e-08 | 0.056247 | 0.057692 | 0.059823 | 1.575e-06 | 0.022801 | 0.023808 | 0.025762 | 1.319e-06 | 0.016036 | 0.017478 | 0.020619 | 1.617e-06 | 0.016939 | 0.018183 | 0.018770 | 4.429e-07 | 0.43x | 1.04x | 1.41x | 1.36x |
| 256000000 | 0.094875 | 0.097184 | 0.099108 | 1.580e-06 | 0.229443 | 0.231104 | 0.232065 | 6.963e-07 | 0.090602 | 0.091156 | 0.092269 | 2.986e-07 | 0.065062 | 0.065863 | 0.074398 | 7.973e-06 | 0.067267 | 0.068401 | 0.073341 | 2.838e-06 | 0.42x | 1.07x | 1.48x | 1.42x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001551 | 0.001580 | 0.002001 | 2.536e-08 | 0.001553 | 0.001594 | 0.001835 | 6.936e-09 | 0.001509 | 0.001522 | 0.001733 | 7.446e-09 | 0.001526 | 0.001568 | 0.001698 | 2.946e-09 | 0.001702 | 0.001765 | 0.001977 | 1.115e-08 | 0.99x | 1.04x | 1.01x | 0.90x |
| 4096 | 0.003169 | 0.003200 | 0.003932 | 5.620e-08 | 0.003149 | 0.003177 | 0.003352 | 6.496e-09 | 0.003091 | 0.003137 | 0.003443 | 1.364e-08 | 0.003144 | 0.003277 | 0.003469 | 1.610e-08 | 0.003589 | 0.003622 | 0.003740 | 2.066e-09 | 1.01x | 1.02x | 0.98x | 0.88x |
| 16384 | 0.009688 | 0.009868 | 0.011647 | 4.227e-07 | 0.009558 | 0.009681 | 0.013231 | 1.712e-06 | 0.009513 | 0.009664 | 0.010879 | 1.588e-07 | 0.009495 | 0.009763 | 0.012309 | 1.072e-06 | 0.011025 | 0.011110 | 0.013990 | 8.039e-07 | 1.02x | 1.02x | 1.01x | 0.89x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003818 | 0.003899 | 0.004320 | 2.604e-08 | 0.015607 | 0.015768 | 0.016284 | 3.397e-08 | 0.005024 | 0.005116 | 0.005281 | 7.232e-09 | 0.003471 | 0.003540 | 0.003847 | 1.518e-08 | 0.003428 | 0.003514 | 0.004056 | 5.078e-08 | 0.25x | 0.76x | 1.10x | 1.11x |
| 400000 | 0.012879 | 0.013158 | 0.013500 | 3.454e-08 | 0.060471 | 0.061044 | 0.062187 | 3.599e-07 | 0.017755 | 0.018057 | 0.018627 | 8.699e-08 | 0.011311 | 0.011457 | 0.012130 | 5.331e-08 | 0.011057 | 0.011600 | 0.012210 | 1.363e-07 | 0.22x | 0.73x | 1.15x | 1.13x |
| 1600000 | 0.050041 | 0.050709 | 0.051176 | 1.870e-07 | 0.240240 | 0.241113 | 0.243381 | 1.033e-06 | 0.069486 | 0.070001 | 0.071502 | 3.889e-07 | 0.044910 | 0.045148 | 0.045637 | 4.913e-08 | 0.043479 | 0.044106 | 0.045187 | 3.314e-07 | 0.21x | 0.72x | 1.12x | 1.15x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005332 | 0.005646 | 0.006025 | 5.619e-08 | 0.011203 | 0.011258 | 0.011809 | 5.540e-08 | 0.005803 | 0.006117 | 0.006601 | 6.241e-08 | 0.005848 | 0.006091 | 0.006908 | 1.576e-07 | 0.005946 | 0.006464 | 0.007072 | 1.144e-07 | 0.50x | 0.92x | 0.93x | 0.87x |
| 2000000 | 0.019186 | 0.020343 | 0.021649 | 4.904e-07 | 0.041782 | 0.042099 | 0.043023 | 1.462e-07 | 0.022210 | 0.023023 | 0.024923 | 7.819e-07 | 0.021290 | 0.022716 | 0.024897 | 9.078e-07 | 0.022195 | 0.023184 | 0.024599 | 4.879e-07 | 0.48x | 0.88x | 0.90x | 0.88x |
| 8000000 | 0.079675 | 0.081281 | 0.081843 | 6.806e-07 | 0.166206 | 0.166585 | 0.167152 | 9.352e-08 | 0.088469 | 0.089871 | 0.092449 | 1.314e-06 | 0.088835 | 0.090307 | 0.090999 | 4.129e-07 | 0.091380 | 0.092071 | 0.095242 | 1.692e-06 | 0.49x | 0.90x | 0.90x | 0.88x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008164 | 0.008594 | 0.009114 | 8.891e-08 | 0.020238 | 0.020388 | 0.020616 | 1.333e-08 | 0.013035 | 0.013315 | 0.013419 | 1.276e-08 | 0.012276 | 0.012471 | 0.012687 | 1.384e-08 | 0.007101 | 0.007227 | 0.007899 | 9.279e-08 | 0.42x | 0.65x | 0.69x | 1.19x |
| 800000 | 0.034626 | 0.037484 | 0.038708 | 2.448e-06 | 0.086116 | 0.088891 | 0.089993 | 2.115e-06 | 0.055377 | 0.055905 | 0.058062 | 9.743e-07 | 0.051254 | 0.053150 | 0.054792 | 1.015e-06 | 0.030921 | 0.033026 | 0.033418 | 5.569e-07 | 0.42x | 0.67x | 0.71x | 1.13x |
| 3200000 | 0.180541 | 0.192859 | 0.205674 | 6.304e-05 | 0.407890 | 0.417368 | 0.425240 | 2.239e-05 | 0.255968 | 0.259006 | 0.260351 | 1.616e-06 | 0.236977 | 0.240162 | 0.247356 | 1.098e-05 | 0.161599 | 0.166691 | 0.175759 | 2.089e-05 | 0.46x | 0.74x | 0.80x | 1.16x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Recognizer fires

Textual occurrences in the emitted child CLIF for each workload; the same child CLIF serves all three sizes. Counts are nonnegative integers.

| workload | tw3-static-app | tw3-static-expect | store.i8x16 | vconst.i8x16 | splat.i8x16 | iadd.i8x16 |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 0 | 0 | 2 | 3 | 1 | 4 |
| dir_walk | 0 | 0 | 0 | 0 | 0 | 0 |
| json_filter | 7 | 7 | 0 | 0 | 0 | 0 |
| expr_interp | 0 | 0 | 0 | 0 | 0 | 0 |
| sort_map | 0 | 0 | 0 | 0 | 0 | 0 |

Instrument limits: these are emitted-CLIF marker and op occurrence counts only; a zero count does not establish zero fires for recognizers without dedicated CLIF markers. The uncounted recognizer set is K44 scalar fallback, K46, K47, K49a/K49n shape specialization, range-check/ule lowering, digit-fuse, wordlit, and onepass shapes. Owner: `next compiler architecture/waist tier or benchmark runner tier`. Trigger: `a recognizer-removal inventory or a named need for per-recognizer fire counts`. No compiler counter is added and compiler source and seed are unchanged.

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000942, 0.000938, 0.000928, 0.000927, 0.000929, 0.000929, 0.000958, 0.000971, 0.000930 | 0.000927 | 0.000930 | 0.000971 | 2.157e-10 |
| literal_search | 16000000 | talma | 0.007208, 0.007116, 0.006855, 0.006927, 0.006835, 0.006696, 0.006699, 0.007963, 0.007383 | 0.006696 | 0.006927 | 0.007963 | 1.462e-07 |
| literal_search | 16000000 | c0 | 0.015339, 0.015305, 0.015878, 0.015472, 0.015550, 0.015095, 0.014798, 0.015454, 0.015187 | 0.014798 | 0.015339 | 0.015878 | 8.248e-08 |
| literal_search | 16000000 | c2 | 0.007334, 0.007575, 0.006891, 0.006451, 0.006966, 0.006758, 0.006923, 0.006956, 0.007289 | 0.006451 | 0.006956 | 0.007575 | 1.005e-07 |
| literal_search | 16000000 | clang | 0.005910, 0.004954, 0.004833, 0.005475, 0.005064, 0.006000, 0.004845, 0.005681, 0.005032 | 0.004833 | 0.005064 | 0.006000 | 1.899e-07 |
| literal_search | 16000000 | rust | 0.005297, 0.005590, 0.005128, 0.005803, 0.005461, 0.005152, 0.005097, 0.005102, 0.005083 | 0.005083 | 0.005152 | 0.005803 | 6.022e-08 |
| literal_search | 64000000 | talma | 0.024639, 0.024978, 0.024714, 0.024118, 0.024740, 0.025033, 0.024209, 0.024921, 0.024400 | 0.024118 | 0.024714 | 0.025033 | 9.766e-08 |
| literal_search | 64000000 | c0 | 0.057986, 0.056247, 0.056729, 0.056681, 0.059112, 0.056300, 0.059823, 0.058943, 0.057692 | 0.056247 | 0.057692 | 0.059823 | 1.575e-06 |
| literal_search | 64000000 | c2 | 0.023155, 0.022801, 0.025171, 0.023156, 0.025331, 0.023271, 0.023808, 0.025762, 0.025636 | 0.022801 | 0.023808 | 0.025762 | 1.319e-06 |
| literal_search | 64000000 | clang | 0.017600, 0.017269, 0.017137, 0.016945, 0.017653, 0.020619, 0.016036, 0.019172, 0.017478 | 0.016036 | 0.017478 | 0.020619 | 1.617e-06 |
| literal_search | 64000000 | rust | 0.018639, 0.017384, 0.016939, 0.018345, 0.017164, 0.018770, 0.018183, 0.017129, 0.018203 | 0.016939 | 0.018183 | 0.018770 | 4.429e-07 |
| literal_search | 256000000 | talma | 0.097184, 0.098349, 0.096785, 0.098978, 0.099108, 0.097097, 0.096425, 0.094875, 0.097669 | 0.094875 | 0.097184 | 0.099108 | 1.580e-06 |
| literal_search | 256000000 | c0 | 0.232065, 0.230073, 0.231104, 0.230468, 0.229590, 0.231107, 0.229443, 0.231438, 0.231225 | 0.229443 | 0.231104 | 0.232065 | 6.963e-07 |
| literal_search | 256000000 | c2 | 0.090948, 0.091859, 0.091316, 0.092269, 0.091467, 0.090602, 0.090702, 0.090603, 0.091156 | 0.090602 | 0.091156 | 0.092269 | 2.986e-07 |
| literal_search | 256000000 | clang | 0.066187, 0.065062, 0.065863, 0.068381, 0.065285, 0.065346, 0.074398, 0.065313, 0.065978 | 0.065062 | 0.065863 | 0.074398 | 7.973e-06 |
| literal_search | 256000000 | rust | 0.068032, 0.069568, 0.068962, 0.067267, 0.073341, 0.067978, 0.068401, 0.068087, 0.068465 | 0.067267 | 0.068401 | 0.073341 | 2.838e-06 |
| dir_walk | 1024 | talma | 0.002001, 0.001903, 0.001687, 0.001585, 0.001573, 0.001561, 0.001554, 0.001551, 0.001580 | 0.001551 | 0.001580 | 0.002001 | 2.536e-08 |
| dir_walk | 1024 | c0 | 0.001553, 0.001558, 0.001602, 0.001594, 0.001562, 0.001566, 0.001835, 0.001648, 0.001620 | 0.001553 | 0.001594 | 0.001835 | 6.936e-09 |
| dir_walk | 1024 | c2 | 0.001733, 0.001545, 0.001509, 0.001522, 0.001511, 0.001717, 0.001527, 0.001512, 0.001509 | 0.001509 | 0.001522 | 0.001733 | 7.446e-09 |
| dir_walk | 1024 | clang | 0.001528, 0.001626, 0.001568, 0.001556, 0.001698, 0.001526, 0.001613, 0.001568, 0.001526 | 0.001526 | 0.001568 | 0.001698 | 2.946e-09 |
| dir_walk | 1024 | rust | 0.001725, 0.001702, 0.001706, 0.001884, 0.001765, 0.001924, 0.001977, 0.001946, 0.001743 | 0.001702 | 0.001765 | 0.001977 | 1.115e-08 |
| dir_walk | 4096 | talma | 0.003932, 0.003211, 0.003463, 0.003171, 0.003181, 0.003169, 0.003184, 0.003361, 0.003200 | 0.003169 | 0.003200 | 0.003932 | 5.620e-08 |
| dir_walk | 4096 | c0 | 0.003352, 0.003316, 0.003177, 0.003185, 0.003171, 0.003149, 0.003331, 0.003156, 0.003150 | 0.003149 | 0.003177 | 0.003352 | 6.496e-09 |
| dir_walk | 4096 | c2 | 0.003297, 0.003353, 0.003443, 0.003091, 0.003137, 0.003281, 0.003134, 0.003137, 0.003131 | 0.003091 | 0.003137 | 0.003443 | 1.364e-08 |
| dir_walk | 4096 | clang | 0.003169, 0.003153, 0.003153, 0.003144, 0.003432, 0.003469, 0.003277, 0.003417, 0.003346 | 0.003144 | 0.003277 | 0.003469 | 1.610e-08 |
| dir_walk | 4096 | rust | 0.003611, 0.003607, 0.003659, 0.003695, 0.003632, 0.003740, 0.003622, 0.003589, 0.003622 | 0.003589 | 0.003622 | 0.003740 | 2.066e-09 |
| dir_walk | 16384 | talma | 0.011036, 0.009868, 0.009728, 0.011647, 0.009837, 0.010397, 0.010026, 0.009733, 0.009688 | 0.009688 | 0.009868 | 0.011647 | 4.227e-07 |
| dir_walk | 16384 | c0 | 0.011339, 0.009681, 0.009558, 0.009722, 0.009636, 0.013231, 0.012170, 0.009674, 0.009571 | 0.009558 | 0.009681 | 0.013231 | 1.712e-06 |
| dir_walk | 16384 | c2 | 0.010879, 0.009998, 0.009602, 0.009653, 0.009664, 0.009513, 0.009867, 0.009722, 0.009554 | 0.009513 | 0.009664 | 0.010879 | 1.588e-07 |
| dir_walk | 16384 | clang | 0.009559, 0.009971, 0.012309, 0.009495, 0.009636, 0.010389, 0.012077, 0.009763, 0.009653 | 0.009495 | 0.009763 | 0.012309 | 1.072e-06 |
| dir_walk | 16384 | rust | 0.011025, 0.011087, 0.011073, 0.013990, 0.011110, 0.011278, 0.011083, 0.011257, 0.011326 | 0.011025 | 0.011110 | 0.013990 | 8.039e-07 |
| json_filter | 100000 | talma | 0.003818, 0.003865, 0.003899, 0.003943, 0.004128, 0.004320, 0.004073, 0.003847, 0.003824 | 0.003818 | 0.003899 | 0.004320 | 2.604e-08 |
| json_filter | 100000 | c0 | 0.015879, 0.015768, 0.016284, 0.015724, 0.015829, 0.015783, 0.015607, 0.015734, 0.015672 | 0.015607 | 0.015768 | 0.016284 | 3.397e-08 |
| json_filter | 100000 | c2 | 0.005281, 0.005148, 0.005248, 0.005097, 0.005060, 0.005116, 0.005125, 0.005026, 0.005024 | 0.005024 | 0.005116 | 0.005281 | 7.232e-09 |
| json_filter | 100000 | clang | 0.003489, 0.003668, 0.003748, 0.003518, 0.003471, 0.003847, 0.003501, 0.003540, 0.003601 | 0.003471 | 0.003540 | 0.003847 | 1.518e-08 |
| json_filter | 100000 | rust | 0.003526, 0.003439, 0.003428, 0.003430, 0.003961, 0.004056, 0.003514, 0.003461, 0.003652 | 0.003428 | 0.003514 | 0.004056 | 5.078e-08 |
| json_filter | 400000 | talma | 0.012882, 0.013115, 0.012879, 0.013158, 0.013281, 0.013500, 0.013042, 0.013211, 0.013247 | 0.012879 | 0.013158 | 0.013500 | 3.454e-08 |
| json_filter | 400000 | c0 | 0.061658, 0.060498, 0.061657, 0.060471, 0.062187, 0.060576, 0.061528, 0.060621, 0.061044 | 0.060471 | 0.061044 | 0.062187 | 3.599e-07 |
| json_filter | 400000 | c2 | 0.018525, 0.018320, 0.017796, 0.018627, 0.017755, 0.018056, 0.017845, 0.018057, 0.018122 | 0.017755 | 0.018057 | 0.018627 | 8.699e-08 |
| json_filter | 400000 | clang | 0.011544, 0.011704, 0.011415, 0.011448, 0.011446, 0.011311, 0.011457, 0.011686, 0.012130 | 0.011311 | 0.011457 | 0.012130 | 5.331e-08 |
| json_filter | 400000 | rust | 0.012210, 0.011657, 0.011310, 0.011070, 0.011812, 0.011892, 0.011057, 0.011600, 0.011304 | 0.011057 | 0.011600 | 0.012210 | 1.363e-07 |
| json_filter | 1600000 | talma | 0.050709, 0.051159, 0.050279, 0.050041, 0.051073, 0.051109, 0.051176, 0.050190, 0.050436 | 0.050041 | 0.050709 | 0.051176 | 1.870e-07 |
| json_filter | 1600000 | c0 | 0.242189, 0.240240, 0.242743, 0.241113, 0.240747, 0.243381, 0.240651, 0.240669, 0.241288 | 0.240240 | 0.241113 | 0.243381 | 1.033e-06 |
| json_filter | 1600000 | c2 | 0.069632, 0.070001, 0.069881, 0.070094, 0.069575, 0.071502, 0.070868, 0.069486, 0.070289 | 0.069486 | 0.070001 | 0.071502 | 3.889e-07 |
| json_filter | 1600000 | clang | 0.044910, 0.045066, 0.045505, 0.045371, 0.045637, 0.045083, 0.045148, 0.045107, 0.045325 | 0.044910 | 0.045148 | 0.045637 | 4.913e-08 |
| json_filter | 1600000 | rust | 0.045187, 0.044008, 0.043544, 0.044255, 0.043479, 0.043582, 0.044388, 0.044106, 0.044975 | 0.043479 | 0.044106 | 0.045187 | 3.314e-07 |
| expr_interp | 500000 | talma | 0.005370, 0.005332, 0.005526, 0.005415, 0.005881, 0.005660, 0.006025, 0.005900, 0.005646 | 0.005332 | 0.005646 | 0.006025 | 5.619e-08 |
| expr_interp | 500000 | c0 | 0.011790, 0.011809, 0.011574, 0.011206, 0.011258, 0.011203, 0.011394, 0.011252, 0.011222 | 0.011203 | 0.011258 | 0.011809 | 5.540e-08 |
| expr_interp | 500000 | c2 | 0.006601, 0.005831, 0.005814, 0.005803, 0.006184, 0.006306, 0.006166, 0.006117, 0.005976 | 0.005803 | 0.006117 | 0.006601 | 6.241e-08 |
| expr_interp | 500000 | clang | 0.005876, 0.006091, 0.006778, 0.006160, 0.006532, 0.006908, 0.005858, 0.005861, 0.005848 | 0.005848 | 0.006091 | 0.006908 | 1.576e-07 |
| expr_interp | 500000 | rust | 0.006282, 0.007072, 0.006501, 0.006906, 0.006723, 0.006464, 0.006201, 0.005946, 0.006289 | 0.005946 | 0.006464 | 0.007072 | 1.144e-07 |
| expr_interp | 2000000 | talma | 0.020343, 0.019186, 0.020815, 0.021649, 0.020200, 0.020444, 0.020814, 0.019498, 0.019912 | 0.019186 | 0.020343 | 0.021649 | 4.904e-07 |
| expr_interp | 2000000 | c0 | 0.042004, 0.043023, 0.042568, 0.041845, 0.042097, 0.042141, 0.041782, 0.042099, 0.042592 | 0.041782 | 0.042099 | 0.043023 | 1.462e-07 |
| expr_interp | 2000000 | c2 | 0.022306, 0.022210, 0.023023, 0.022957, 0.024062, 0.022320, 0.023582, 0.023953, 0.024923 | 0.022210 | 0.023023 | 0.024923 | 7.819e-07 |
| expr_interp | 2000000 | clang | 0.023251, 0.022333, 0.022942, 0.022716, 0.024897, 0.022374, 0.023249, 0.021985, 0.021290 | 0.021290 | 0.022716 | 0.024897 | 9.078e-07 |
| expr_interp | 2000000 | rust | 0.022903, 0.023694, 0.024599, 0.023184, 0.023365, 0.023917, 0.022617, 0.022195, 0.022723 | 0.022195 | 0.023184 | 0.024599 | 4.879e-07 |
| expr_interp | 8000000 | talma | 0.080901, 0.081393, 0.081843, 0.081281, 0.080025, 0.079675, 0.081558, 0.081843, 0.079776 | 0.079675 | 0.081281 | 0.081843 | 6.806e-07 |
| expr_interp | 8000000 | c0 | 0.166206, 0.167076, 0.166298, 0.167152, 0.166800, 0.166436, 0.166522, 0.166620, 0.166585 | 0.166206 | 0.166585 | 0.167152 | 9.352e-08 |
| expr_interp | 8000000 | c2 | 0.089854, 0.089871, 0.089663, 0.088469, 0.090918, 0.091803, 0.090567, 0.092449, 0.089674 | 0.088469 | 0.089871 | 0.092449 | 1.314e-06 |
| expr_interp | 8000000 | clang | 0.089774, 0.090061, 0.090419, 0.090930, 0.090831, 0.090999, 0.090005, 0.088835, 0.090307 | 0.088835 | 0.090307 | 0.090999 | 4.129e-07 |
| expr_interp | 8000000 | rust | 0.093016, 0.095242, 0.091641, 0.094392, 0.091839, 0.092071, 0.092244, 0.091387, 0.091380 | 0.091380 | 0.092071 | 0.095242 | 1.692e-06 |
| sort_map | 200000 | talma | 0.008780, 0.008164, 0.008718, 0.008386, 0.008594, 0.008282, 0.009114, 0.008366, 0.008914 | 0.008164 | 0.008594 | 0.009114 | 8.891e-08 |
| sort_map | 200000 | c0 | 0.020346, 0.020238, 0.020472, 0.020547, 0.020328, 0.020503, 0.020616, 0.020388, 0.020332 | 0.020238 | 0.020388 | 0.020616 | 1.333e-08 |
| sort_map | 200000 | c2 | 0.013351, 0.013305, 0.013361, 0.013417, 0.013315, 0.013210, 0.013035, 0.013253, 0.013419 | 0.013035 | 0.013315 | 0.013419 | 1.276e-08 |
| sort_map | 200000 | clang | 0.012565, 0.012687, 0.012529, 0.012452, 0.012389, 0.012471, 0.012365, 0.012276, 0.012570 | 0.012276 | 0.012471 | 0.012687 | 1.384e-08 |
| sort_map | 200000 | rust | 0.007824, 0.007213, 0.007101, 0.007672, 0.007899, 0.007227, 0.007143, 0.007140, 0.007626 | 0.007101 | 0.007227 | 0.007899 | 9.279e-08 |
| sort_map | 800000 | talma | 0.034790, 0.034760, 0.037702, 0.037484, 0.037869, 0.038708, 0.036109, 0.038418, 0.034626 | 0.034626 | 0.037484 | 0.038708 | 2.448e-06 |
| sort_map | 800000 | c0 | 0.089062, 0.088899, 0.089347, 0.086544, 0.086116, 0.088891, 0.086686, 0.086231, 0.089993 | 0.086116 | 0.088891 | 0.089993 | 2.115e-06 |
| sort_map | 800000 | c2 | 0.057402, 0.055905, 0.058062, 0.055898, 0.057488, 0.055752, 0.055377, 0.057702, 0.055708 | 0.055377 | 0.055905 | 0.058062 | 9.743e-07 |
| sort_map | 800000 | clang | 0.051323, 0.052912, 0.052935, 0.053195, 0.053255, 0.053191, 0.051254, 0.054792, 0.053150 | 0.051254 | 0.053150 | 0.054792 | 1.015e-06 |
| sort_map | 800000 | rust | 0.032271, 0.032999, 0.033149, 0.033281, 0.033077, 0.033418, 0.030921, 0.032180, 0.033026 | 0.030921 | 0.033026 | 0.033418 | 5.569e-07 |
| sort_map | 3200000 | talma | 0.205674, 0.193960, 0.203324, 0.185077, 0.192698, 0.180541, 0.192859, 0.196955, 0.184899 | 0.180541 | 0.192859 | 0.205674 | 6.304e-05 |
| sort_map | 3200000 | c0 | 0.425240, 0.417855, 0.415588, 0.417502, 0.418124, 0.407890, 0.412008, 0.411279, 0.417368 | 0.407890 | 0.417368 | 0.425240 | 2.239e-05 |
| sort_map | 3200000 | c2 | 0.258660, 0.259630, 0.259334, 0.258728, 0.259006, 0.260351, 0.257627, 0.255968, 0.260107 | 0.255968 | 0.259006 | 0.260351 | 1.616e-06 |
| sort_map | 3200000 | clang | 0.237985, 0.236977, 0.238196, 0.245001, 0.243738, 0.240162, 0.247356, 0.240912, 0.239898 | 0.236977 | 0.240162 | 0.247356 | 1.098e-05 |
| sort_map | 3200000 | rust | 0.168429, 0.166691, 0.175759, 0.169445, 0.161850, 0.161633, 0.170559, 0.161599, 0.164390 | 0.161599 | 0.166691 | 0.175759 | 2.089e-05 |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.57x; 64000000->256000000: 3.93x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.03x; 4096->16384: 3.08x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.37x; 400000->1600000: 3.85x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.60x; 2000000->8000000: 4.00x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.36x; 800000->3200000: 5.15x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251448 | 252072 | 251764 | 252004 | 252064 |
| dir_walk | 16384 | 19700 | 19700 | 19700 | 19700 | 19700 |
| json_filter | 1600000 | 107300 | 107544 | 107860 | 107556 | 108048 |
| expr_interp | 8000000 | 501436 | 501760 | 501760 | 502064 | 502364 |
| sort_map | 3200000 | 26500 | 26996 | 26760 | 27004 | 27324 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp` (Talma vs each of the other peers). A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Safe peers

Separate production safe-peer profile for the same five workloads and deterministic inputs: safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic Rust using `Vec`, slices, iterators, and standard collections with `#![forbid(unsafe_code)]`. C peers are unchanged and shared with the raw profile. The raw profile remains the compiler diagnostic; the safe profile is the product target.

## Safe peer conditions

| item | value |
|---|---|
| collections root | `collections/lib` |
| collections tree sha256 | `23b283c1629e6817ab9926213c7d379448e4b51da262c9a86efe2691a3c47df3` |
| safe Talma include roots | `-I stdlib/lib -I collections/lib` |
| safe Rust flags | `-O` |
| safe output equality | raw stdout of talma-safe, rust-safe, talma, c0, c2, clang, and rust compared with `cmp` before timing (seven-way byte-equal) |
| profile contract | raw profile = raw unchecked kernels (gcc -O2, clang -O2, raw Rust rustc -O, raw Talma) is the compiler diagnostic; safe profile = safe idiomatic Talma and safe idiomatic Rust with C peers unchanged is the product target; safety tax = safe/raw median ratios |

## Safe source identity

| workload | language | source | sha256 |
|---|---|---|---|
| literal_search | talma-safe | `benchmarks/workloads/literal_search/safe/literal_search.talma` | `3888d939c885a062a464febed6636c0b2c587a2edeae228fd352cc0c35c612ca` |
| literal_search | rust-safe | `benchmarks/workloads/literal_search/safe/literal_search.rs` | `4f6b33c3bf07dae8dc458113ab1bbfc267e2168f907ac992a08c9caea593924c` |
| literal_search | c-shared | `benchmarks/workloads/literal_search/literal_search.c` | `084c5c316bdf15ef3f0b84298be1b3ec91d2cb55b552a1ee2d1506ebf2ca2de9` |
| dir_walk | talma-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.talma` | `8912a041f775c086d92f2e40bf2843d88893fe119ed5978993b5ed8a57f28f14` |
| dir_walk | rust-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.rs` | `75bdabafc865fdb7e65a7097629cdbac68b2f87a824edb05b36ac6f0969b7db6` |
| dir_walk | c-shared | `benchmarks/workloads/dir_walk/dir_walk.c` | `ed74f71ee4537ed5aeb66c057c260832f2e708b0ab2b7ee535c658d957e2c8f2` |
| json_filter | talma-safe | `benchmarks/workloads/json_filter/safe/json_filter.talma` | `a806a361249925fd7407dd2c88d4616c030d1502276872863d0f9e55fa401ea7` |
| json_filter | rust-safe | `benchmarks/workloads/json_filter/safe/json_filter.rs` | `5d7532dfb88edd2e39e3ebdf30565bfb5d6ba989ed02cea2b1319337adc16d8d` |
| json_filter | c-shared | `benchmarks/workloads/json_filter/json_filter.c` | `eb935560503fe948a259214abd2e327c408fa60fdac69efcf13799f2fdcbaa07` |
| expr_interp | talma-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.talma` | `7c42ff6a9066d458b5a3f92d78a6138e63e0659372e585385d4dcdd7bb78fddc` |
| expr_interp | rust-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.rs` | `2b6749a50821309abeaa55d619d75e84ee7f5ee14da6f6afd2c7c5baa8cdb187` |
| expr_interp | c-shared | `benchmarks/workloads/expr_interp/expr_interp.c` | `14708439d23245dec00b1bae7433e8787000775cc38757edf3441c76d9500669` |
| sort_map | talma-safe | `benchmarks/workloads/sort_map/safe/sort_map.talma` | `f0c1fb9175aa5829317bed6e4cfdc0c8335c846b36b5f0c62d0dd3c1affd66b7` |
| sort_map | rust-safe | `benchmarks/workloads/sort_map/safe/sort_map.rs` | `f0642c9ada6a25eb3ccbfd01081f9c87404451b2b633e256d393e1d3804bccff` |
| sort_map | c-shared | `benchmarks/workloads/sort_map/sort_map.c` | `8bb010d47dae978ea1b6a2733141045b084c1895afe7b8c586e38c9ded83a442` |

This child-only safe run has no parent tree for a parent-relative comparison; the child tree contains all 10 safe Talma and safe Rust sources. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.039657 | 0.083666 | 0.091156 | 0.065863 | 0.44x | 0.60x | 0.47x | 0.41x | 1.22x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010321 | 0.012009 | 0.009664 | 0.009763 | 1.07x | 1.06x | 0.86x | 1.05x | 1.08x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.123828 | 0.053809 | 0.070001 | 0.045148 | 1.77x | 2.74x | 2.30x | 2.44x | 1.22x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.119138 | 0.098097 | 0.089871 | 0.090307 | 1.33x | 1.32x | 1.21x | 1.47x | 1.07x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.323305 | 0.265384 | 0.259006 | 0.240162 | 1.25x | 1.35x | 1.22x | 1.68x | 1.59x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.003443 | 0.004020 | 0.004692 | 1.710e-07 | 0.005962 | 0.006391 | 0.007869 | 3.186e-07 | 0.58x | 0.79x | 0.63x | 0.58x | 1.24x |
| 64000000 | 0.007547 | 0.008440 | 0.011220 | 1.605e-06 | 0.020963 | 0.021976 | 0.027164 | 3.108e-06 | 0.35x | 0.48x | 0.38x | 0.34x | 1.21x |
| 256000000 | 0.036660 | 0.039657 | 0.041138 | 2.869e-06 | 0.081994 | 0.083666 | 0.096040 | 2.073e-05 | 0.44x | 0.60x | 0.47x | 0.41x | 1.22x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001492 | 0.001622 | 0.001882 | 1.034e-08 | 0.001710 | 0.001722 | 0.001747 | 1.163e-10 | 1.07x | 1.03x | 0.94x | 1.03x | 0.98x |
| 4096 | 0.003285 | 0.003363 | 0.003577 | 6.897e-09 | 0.003575 | 0.003617 | 0.003817 | 9.042e-09 | 1.07x | 1.03x | 0.93x | 1.05x | 1.00x |
| 16384 | 0.010199 | 0.010321 | 0.013692 | 1.355e-06 | 0.011185 | 0.012009 | 0.014278 | 1.122e-06 | 1.07x | 1.06x | 0.86x | 1.05x | 1.08x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.008463 | 0.008627 | 0.008773 | 9.093e-09 | 0.004098 | 0.004153 | 0.004706 | 3.226e-08 | 1.69x | 2.44x | 2.08x | 2.21x | 1.18x |
| 400000 | 0.031153 | 0.031625 | 0.032443 | 1.253e-07 | 0.013785 | 0.014123 | 0.014306 | 3.523e-08 | 1.75x | 2.76x | 2.24x | 2.40x | 1.22x |
| 1600000 | 0.123289 | 0.123828 | 0.125590 | 4.145e-07 | 0.053168 | 0.053809 | 0.055536 | 5.543e-07 | 1.77x | 2.74x | 2.30x | 2.44x | 1.22x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.007738 | 0.007980 | 0.008162 | 2.243e-08 | 0.006433 | 0.006707 | 0.007528 | 8.148e-08 | 1.30x | 1.31x | 1.19x | 1.41x | 1.04x |
| 2000000 | 0.029109 | 0.029846 | 0.031132 | 3.392e-07 | 0.024020 | 0.024835 | 0.026660 | 4.842e-07 | 1.30x | 1.31x | 1.20x | 1.47x | 1.07x |
| 8000000 | 0.117526 | 0.119138 | 0.120409 | 8.914e-07 | 0.096823 | 0.098097 | 0.100065 | 7.156e-07 | 1.33x | 1.32x | 1.21x | 1.47x | 1.07x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.010748 | 0.011147 | 0.011880 | 1.247e-07 | 0.013321 | 0.013556 | 0.014191 | 6.353e-08 | 0.84x | 0.89x | 0.82x | 1.30x | 1.88x |
| 800000 | 0.051564 | 0.055221 | 0.056822 | 3.983e-06 | 0.055588 | 0.056543 | 0.056982 | 2.137e-07 | 0.99x | 1.04x | 0.98x | 1.47x | 1.71x |
| 3200000 | 0.318557 | 0.323305 | 0.330145 | 1.336e-05 | 0.261594 | 0.265384 | 0.271655 | 1.129e-05 | 1.25x | 1.35x | 1.22x | 1.68x | 1.59x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.003748, 0.003443, 0.003499, 0.004421, 0.004059, 0.003561, 0.004692, 0.004267, 0.004020 | 0.003443 | 0.004020 | 0.004692 | 1.710e-07 |
| literal_search | 16000000 | rust-safe | 0.006391, 0.006980, 0.005996, 0.005962, 0.006235, 0.006590, 0.006136, 0.006532, 0.007869 | 0.005962 | 0.006391 | 0.007869 | 3.186e-07 |
| literal_search | 64000000 | talma-safe | 0.007605, 0.008440, 0.009674, 0.008500, 0.007729, 0.010617, 0.008371, 0.007547, 0.011220 | 0.007547 | 0.008440 | 0.011220 | 1.605e-06 |
| literal_search | 64000000 | rust-safe | 0.022113, 0.022365, 0.027164, 0.021489, 0.021085, 0.020963, 0.021893, 0.021995, 0.021976 | 0.020963 | 0.021976 | 0.027164 | 3.108e-06 |
| literal_search | 256000000 | talma-safe | 0.040652, 0.036660, 0.040276, 0.037259, 0.041138, 0.038067, 0.039657, 0.041009, 0.037226 | 0.036660 | 0.039657 | 0.041138 | 2.869e-06 |
| literal_search | 256000000 | rust-safe | 0.083395, 0.083622, 0.085156, 0.092396, 0.084434, 0.083666, 0.096040, 0.083208, 0.081994 | 0.081994 | 0.083666 | 0.096040 | 2.073e-05 |
| dir_walk | 1024 | talma-safe | 0.001492, 0.001882, 0.001702, 0.001681, 0.001608, 0.001622, 0.001636, 0.001593, 0.001580 | 0.001492 | 0.001622 | 0.001882 | 1.034e-08 |
| dir_walk | 1024 | rust-safe | 0.001747, 0.001726, 0.001717, 0.001722, 0.001734, 0.001728, 0.001717, 0.001710, 0.001714 | 0.001710 | 0.001722 | 0.001747 | 1.163e-10 |
| dir_walk | 4096 | talma-safe | 0.003363, 0.003377, 0.003577, 0.003341, 0.003319, 0.003332, 0.003386, 0.003285, 0.003460 | 0.003285 | 0.003363 | 0.003577 | 6.897e-09 |
| dir_walk | 4096 | rust-safe | 0.003595, 0.003575, 0.003817, 0.003672, 0.003597, 0.003617, 0.003588, 0.003776, 0.003808 | 0.003575 | 0.003617 | 0.003817 | 9.042e-09 |
| dir_walk | 16384 | talma-safe | 0.010590, 0.010321, 0.010199, 0.013692, 0.010230, 0.011684, 0.010317, 0.012240, 0.010204 | 0.010199 | 0.010321 | 0.013692 | 1.355e-06 |
| dir_walk | 16384 | rust-safe | 0.011185, 0.012197, 0.012009, 0.011218, 0.013611, 0.011275, 0.011229, 0.012040, 0.014278 | 0.011185 | 0.012009 | 0.014278 | 1.122e-06 |
| json_filter | 100000 | talma-safe | 0.008733, 0.008773, 0.008532, 0.008696, 0.008463, 0.008627, 0.008621, 0.008543, 0.008666 | 0.008463 | 0.008627 | 0.008773 | 9.093e-09 |
| json_filter | 100000 | rust-safe | 0.004706, 0.004153, 0.004135, 0.004290, 0.004227, 0.004287, 0.004143, 0.004098, 0.004098 | 0.004098 | 0.004153 | 0.004706 | 3.226e-08 |
| json_filter | 400000 | talma-safe | 0.031349, 0.031732, 0.031466, 0.031153, 0.031676, 0.032443, 0.031625, 0.031825, 0.031341 | 0.031153 | 0.031625 | 0.032443 | 1.253e-07 |
| json_filter | 400000 | rust-safe | 0.014306, 0.014123, 0.014210, 0.013827, 0.013848, 0.014074, 0.013785, 0.014220, 0.014234 | 0.013785 | 0.014123 | 0.014306 | 3.523e-08 |
| json_filter | 1600000 | talma-safe | 0.123884, 0.123828, 0.123764, 0.123289, 0.123832, 0.123883, 0.123303, 0.123555, 0.125590 | 0.123289 | 0.123828 | 0.125590 | 4.145e-07 |
| json_filter | 1600000 | rust-safe | 0.054550, 0.055536, 0.053809, 0.053383, 0.054474, 0.053265, 0.053306, 0.053168, 0.053996 | 0.053168 | 0.053809 | 0.055536 | 5.543e-07 |
| expr_interp | 500000 | talma-safe | 0.007827, 0.008036, 0.007871, 0.007746, 0.007980, 0.008139, 0.008021, 0.007738, 0.008162 | 0.007738 | 0.007980 | 0.008162 | 2.243e-08 |
| expr_interp | 500000 | rust-safe | 0.006707, 0.006955, 0.006433, 0.006683, 0.006810, 0.006707, 0.007528, 0.006687, 0.006864 | 0.006433 | 0.006707 | 0.007528 | 8.148e-08 |
| expr_interp | 2000000 | talma-safe | 0.030365, 0.029846, 0.029301, 0.029109, 0.029775, 0.030067, 0.030020, 0.031132, 0.029376 | 0.029109 | 0.029846 | 0.031132 | 3.392e-07 |
| expr_interp | 2000000 | rust-safe | 0.025181, 0.024835, 0.024020, 0.024775, 0.026660, 0.024486, 0.025418, 0.024702, 0.025080 | 0.024020 | 0.024835 | 0.026660 | 4.842e-07 |
| expr_interp | 8000000 | talma-safe | 0.118012, 0.119634, 0.119138, 0.118341, 0.119989, 0.117526, 0.120409, 0.118635, 0.119986 | 0.117526 | 0.119138 | 0.120409 | 8.914e-07 |
| expr_interp | 8000000 | rust-safe | 0.097642, 0.097294, 0.098127, 0.096823, 0.098231, 0.097774, 0.100065, 0.098203, 0.098097 | 0.096823 | 0.098097 | 0.100065 | 7.156e-07 |
| sort_map | 200000 | talma-safe | 0.011147, 0.011273, 0.010878, 0.011499, 0.011006, 0.010748, 0.011569, 0.010913, 0.011880 | 0.010748 | 0.011147 | 0.011880 | 1.247e-07 |
| sort_map | 200000 | rust-safe | 0.013618, 0.014191, 0.013321, 0.013358, 0.013395, 0.013403, 0.013585, 0.013704, 0.013556 | 0.013321 | 0.013556 | 0.014191 | 6.353e-08 |
| sort_map | 800000 | talma-safe | 0.055221, 0.055986, 0.051924, 0.056419, 0.052354, 0.056822, 0.054315, 0.056549, 0.051564 | 0.051564 | 0.055221 | 0.056822 | 3.983e-06 |
| sort_map | 800000 | rust-safe | 0.055602, 0.056093, 0.056614, 0.056047, 0.056543, 0.055588, 0.056545, 0.056674, 0.056982 | 0.055588 | 0.056543 | 0.056982 | 2.137e-07 |
| sort_map | 3200000 | talma-safe | 0.319672, 0.327582, 0.323379, 0.323305, 0.330145, 0.318557, 0.321962, 0.319094, 0.323930 | 0.318557 | 0.323305 | 0.330145 | 1.336e-05 |
| sort_map | 3200000 | rust-safe | 0.271655, 0.261594, 0.263760, 0.265384, 0.262298, 0.267238, 0.267473, 0.262227, 0.269731 | 0.261594 | 0.265384 | 0.271655 | 1.129e-05 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267724 | 252352 | 252072 | 251764 | 252004 | 251448 | 252064 |
| dir_walk | 16384 | 19620 | 19700 | 19700 | 19700 | 19700 | 19700 | 19700 |
| json_filter | 1600000 | 107548 | 108108 | 107544 | 107860 | 107556 | 107300 | 108048 |
| expr_interp | 8000000 | 501516 | 502280 | 501760 | 501760 | 502064 | 501436 | 502364 |
| sort_map | 3200000 | 26512 | 27352 | 26996 | 26760 | 27004 | 26500 | 27324 |

## Safe recognizer fires

Textual occurrences in the emitted child CLIF for each safe Talma workload; the same child CLIF serves all three sizes. Counts are nonnegative integers.

| workload | tw3-static-app | tw3-static-expect | store.i8x16 | vconst.i8x16 | splat.i8x16 | iadd.i8x16 |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 0 | 0 | 0 | 0 | 0 | 0 |
| dir_walk | 0 | 0 | 0 | 0 | 0 | 0 |
| json_filter | 0 | 0 | 0 | 0 | 0 | 0 |
| expr_interp | 0 | 0 | 0 | 0 | 0 | 0 |
| sort_map | 0 | 0 | 0 | 0 | 0 | 0 |

Instrument limits: these are emitted-CLIF marker and op occurrence counts only; a zero count does not establish zero fires for recognizers without dedicated CLIF markers. The uncounted recognizer set is K44 scalar fallback, K46, K47, K49a/K49n shape specialization, range-check/ule lowering, digit-fuse, wordlit, and onepass shapes. Owner: `next compiler architecture/waist tier or benchmark runner tier`. Trigger: `a recognizer-removal inventory or a named need for per-recognizer fire counts`. No compiler counter is added and compiler source and seed are unchanged.

## Coverage and no-trigger decisions

| tool-shaped workload | coverage decision |
|---|---|
| Byte or word count over a buffer | Covered by existing `benchmarks/strings/wc_bytes/` (`wc.talma`, `wc.talma` String path `wc_str.talma`); no duplicate created. |
| String building and formatting | Covered by existing `benchmarks/strings/build_fmt/` (baseline and s4) and `benchmarks/strings/format_ops/`; `str_ops/`, `json_escape_ops/`, and `utf8_ops/` provide existing string coverage. No duplicate created. |
| Literal search over a large buffer | New `benchmarks/workloads/literal_search/`. |
| Directory walk with size sum | New `benchmarks/workloads/dir_walk/`. |
| JSON parse and filter | New `benchmarks/workloads/json_filter/`; `benchmarks/strings/json_escape_ops/` covers escape parsing/joining and is not duplicated. |
| Expression interpreter loop | New `benchmarks/workloads/expr_interp/`. |
| Sort and map churn | Covered by `benchmarks/workloads/sort_map/` with deterministic raw-array input. |

The current corpus contains the five workloads in `benchmarks/workloads/`; earlier measurements are available in git history.

No phase-2 tool (`bdu`, `bfd`, `bjq`, `bgrep`) is implemented. These are pre-tool candidate benchmark workloads under the named-tool-need rule, not phase-2 comparison results and not claims of completed tools.

The corpus, protocol, runner, and five workload source directories are the current benchmark record inputs. No finding closure is asserted by this runner.

## Instrument limits

- Timing includes process start and cannot separate generation, parsing, scanning, or transformation phases, nor user from system time.
- The empty-process floor is an empty C process under the same timing instrument; smallest rows can be floor-influenced.
- Peak RSS includes loader/runtime and has no phase attribution.
- `dir_walk` is filesystem and page-cache sensitive. Timed runs are warm after the warm-up, and include raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) and `statPathInto` calls. The current `benchmarks/workloads/dir_walk/dir_walk.talma` source uses `statPathInto` with a 32-byte caller buffer; the historical `F008`/`F029` observation recorded one 48-byte `Stat` cell per `statPath` call, and this workload does not close `F008` or `F029`.
- Safe peers use public stdlib/collections APIs for safe Talma and safe Rust uses `#![forbid(unsafe_code)]`; the C peers are unchanged and shared with the raw profile. Safe timings are child-only in parent mode; the parent safe Talma binary is built for the Binary sizes table only and is not run in parity or timing.
- `perf` and Valgrind are not used for the baseline timing claim in this record; the measurement uses `python3 time.perf_counter` and `os.fork`/`os.wait4` `ru_maxrss` only.
- The JSON, bytecode, and buffer generators run in the measured process and are linear in the input size; the measurement includes generation time.
- Single-host, single-session, one warm-up and N=9 timed runs; ratios use medians and are rounded to two decimals.

## Non-claims

- No timing threshold or pass/fail timing rule is asserted in this record, the runner, or CI.
- No performance claim is made beyond the recorded measurements and their conditions.
- No phase-2 tool, general JSON library, or new language/library feature is implemented or claimed.
- No finding closure is claimed by the workload benchmark.
- This is a pre-tool candidate corpus under the named-tool-need rule, not a phase-2 tool comparison result.
<!-- endbenchmark-section:workloads -->
