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

## At a glance

Single-host, single-session measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians; output equality was checked byte-for-byte with `cmp` before timing. No timing threshold is asserted and no phase-2 tool claim is made.

| workload | largest size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.147984 | 0.233386 | 0.094013 | 0.205132 | 0.63x | 1.57x | 0.72x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.009931 | 0.010343 | 0.010035 | 0.012070 | 0.96x | 0.99x | 0.82x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.098121 | 0.246042 | 0.071677 | 0.050970 | 0.40x | 1.37x | 1.93x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.089277 | 0.169836 | 0.094364 | 0.099911 | 0.53x | 0.95x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.324621 | 0.697006 | 0.391311 | 0.438646 | 0.47x | 0.83x | 0.74x | byte-equal (`cmp` exit 0) |

## Conditions

| item | value |
|---|---|
| host | hakim-linux |
| cpu | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| kernel | Linux 7.3.8-378.current |
| distro | Solus 4.9 Serenity |
| gcc | gcc (Solus) 15.2.1 20260604 |
| rustc | rustc 1.99.1 (58cf8f9c3 2026-10-13) |
| python | 3.14.11 |
| seed | `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `6c285ab9913b2370c0585e2ae489ffa35025b9b39573d7b74c08fff03f490254` |
| compiler build | `assembler/target/release/talma_assembler <seed> child.o; cc -o child_compiler child.o` |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| C flags | `-O0`, `-O2` |
| Rust flags | `-O` |
| benchmark run cap | 32 GB vmem (`RLIMIT_AS`, 32000000000 bytes) |
| compile cap | 4 GB vmem (`RLIMIT_AS`, 4000000000 bytes) |
| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling; one warm-up and N=9 timed runs |
| quiet check | machine quiet at start (no process above 5% CPU) |
| instrument floor | 0.000897 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/tw2-parent/current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/tw2-parent/stdlib/lib` |
| parent stdlib tree sha256 | `fb6f1ade74b2a8d5322ff024e6c2050c7efff96dd69ecb50f7ba93705820e322` |
| parent workload root | `/tmp/tw2-parent/benchmarks/workloads` |

Workload sizes:

| workload | sizes | unit |
|---|---|---|
| literal_search | 16000000, 64000000, 256000000 | buffer bytes |
| dir_walk | 1024, 4096, 16384 | generated files |
| json_filter | 100000, 400000, 1600000 | JSON records |
| expr_interp | 500000, 2000000, 8000000 | 8-instruction groups |
| sort_map | 200000, 800000, 3200000 | i64 elements |

Source paths:

| workload | Talma | C | Rust |
|---|---|---|---|
| literal_search | `benchmarks/workloads/literal_search/literal_search.talma` | `benchmarks/workloads/literal_search/literal_search.c` | `benchmarks/workloads/literal_search/literal_search.rs` |
| dir_walk | `benchmarks/workloads/dir_walk/dir_walk.talma` | `benchmarks/workloads/dir_walk/dir_walk.c` | `benchmarks/workloads/dir_walk/dir_walk.rs` |
| json_filter | `benchmarks/workloads/json_filter/json_filter.talma` | `benchmarks/workloads/json_filter/json_filter.c` | `benchmarks/workloads/json_filter/json_filter.rs` |
| expr_interp | `benchmarks/workloads/expr_interp/expr_interp.talma` | `benchmarks/workloads/expr_interp/expr_interp.c` | `benchmarks/workloads/expr_interp/expr_interp.rs` |
| sort_map | `benchmarks/workloads/sort_map/sort_map.talma` | `benchmarks/workloads/sort_map/sort_map.c` | `benchmarks/workloads/sort_map/sort_map.rs` |

## Source identity

| workload | side | source | sha256 |
|---|---|---|---|
| literal_search | parent | `/tmp/tw2-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/tw2-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `17cef1e03c41c9f91674e5adda140e0054504b9add2567052a3e38f08f6867b2` |
| json_filter | parent | `/tmp/tw2-parent/benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| expr_interp | parent | `/tmp/tw2-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/tw2-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.009471 | 0.009765 | 0.010892 | 1.717e-07 | 0.015278 | 0.015450 | 0.015765 | 1.989e-08 | 0.006632 | 0.006838 | 0.006985 | 1.860e-08 | 0.013899 | 0.014161 | 0.014557 | 5.233e-08 | 0.63x | 1.43x | 0.69x |
| 64000000 | 0.034791 | 0.035766 | 0.042245 | 5.228e-06 | 0.057253 | 0.058419 | 0.060439 | 9.532e-07 | 0.023506 | 0.024321 | 0.025652 | 6.342e-07 | 0.051328 | 0.052515 | 0.055807 | 1.293e-06 | 0.61x | 1.47x | 0.68x |
| 256000000 | 0.138152 | 0.147984 | 0.148936 | 1.665e-05 | 0.226284 | 0.233386 | 0.234749 | 6.085e-06 | 0.093286 | 0.094013 | 0.107093 | 1.696e-05 | 0.204268 | 0.205132 | 0.206403 | 4.954e-07 | 0.63x | 1.57x | 0.72x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001545 | 0.001601 | 0.002177 | 3.685e-08 | 0.001514 | 0.001552 | 0.001583 | 3.738e-10 | 0.001516 | 0.001556 | 0.001853 | 1.503e-08 | 0.001678 | 0.001719 | 0.002086 | 1.397e-08 | 1.03x | 1.03x | 0.93x |
| 4096 | 0.003175 | 0.003218 | 0.004621 | 1.919e-07 | 0.003128 | 0.003225 | 0.004561 | 2.439e-07 | 0.003143 | 0.003205 | 0.004029 | 9.564e-08 | 0.003605 | 0.003641 | 0.003926 | 1.095e-08 | 1.00x | 1.00x | 0.88x |
| 16384 | 0.009860 | 0.009931 | 0.014004 | 1.592e-06 | 0.009690 | 0.010343 | 0.015935 | 3.681e-06 | 0.009622 | 0.010035 | 0.016102 | 7.295e-06 | 0.011232 | 0.012070 | 0.016339 | 3.317e-06 | 0.96x | 0.99x | 0.82x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.006578 | 0.006691 | 0.007067 | 2.220e-08 | 0.015884 | 0.016253 | 0.016532 | 4.551e-08 | 0.005076 | 0.005097 | 0.005732 | 5.419e-08 | 0.003875 | 0.003970 | 0.004060 | 4.920e-09 | 0.41x | 1.31x | 1.69x |
| 400000 | 0.024523 | 0.025084 | 0.025330 | 7.677e-08 | 0.062081 | 0.062382 | 0.063465 | 2.210e-07 | 0.018239 | 0.018854 | 0.019327 | 9.397e-08 | 0.013267 | 0.013844 | 0.014182 | 1.050e-07 | 0.40x | 1.33x | 1.81x |
| 1600000 | 0.096916 | 0.098121 | 0.103877 | 3.875e-06 | 0.244232 | 0.246042 | 0.252528 | 5.106e-06 | 0.070633 | 0.071677 | 0.076805 | 3.108e-06 | 0.050183 | 0.050970 | 0.052185 | 2.846e-07 | 0.40x | 1.37x | 1.93x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005740 | 0.005802 | 0.007095 | 2.082e-07 | 0.010949 | 0.011416 | 0.012009 | 1.013e-07 | 0.006033 | 0.006598 | 0.008476 | 5.053e-07 | 0.006520 | 0.006934 | 0.007410 | 7.069e-08 | 0.51x | 0.88x | 0.84x |
| 2000000 | 0.021798 | 0.022780 | 0.023902 | 3.150e-07 | 0.042705 | 0.043166 | 0.044410 | 2.413e-07 | 0.023084 | 0.023460 | 0.024776 | 2.929e-07 | 0.024377 | 0.025339 | 0.026238 | 3.781e-07 | 0.53x | 0.97x | 0.90x |
| 8000000 | 0.088512 | 0.089277 | 0.090470 | 3.781e-07 | 0.168500 | 0.169836 | 0.170738 | 5.360e-07 | 0.090689 | 0.094364 | 0.098273 | 4.987e-06 | 0.097878 | 0.099911 | 0.100554 | 5.160e-07 | 0.53x | 0.95x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008449 | 0.009062 | 0.010101 | 1.837e-07 | 0.020580 | 0.020941 | 0.022238 | 2.174e-07 | 0.013494 | 0.013758 | 0.014203 | 4.037e-08 | 0.013573 | 0.013884 | 0.014174 | 3.550e-08 | 0.43x | 0.66x | 0.65x |
| 800000 | 0.037894 | 0.040840 | 0.042854 | 3.969e-06 | 0.089688 | 0.091518 | 0.096178 | 3.229e-06 | 0.057504 | 0.058433 | 0.058829 | 2.714e-07 | 0.057194 | 0.057974 | 0.059853 | 5.972e-07 | 0.45x | 0.70x | 0.70x |
| 3200000 | 0.216787 | 0.324621 | 0.525367 | 1.175e-02 | 0.586384 | 0.697006 | 0.823944 | 4.297e-03 | 0.350995 | 0.391311 | 0.412658 | 3.381e-04 | 0.403172 | 0.438646 | 0.469946 | 3.638e-04 | 0.47x | 0.83x | 0.74x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000948, 0.000925, 0.000988, 0.001020, 0.000948, 0.000941, 0.000897, 0.000906, 0.000897 | 0.000897 | 0.000941 | 0.001020 | 1.545e-09 |
| literal_search | 16000000 | talma | 0.010892, 0.009898, 0.010048, 0.009755, 0.009471, 0.010260, 0.009506, 0.009765, 0.009711 | 0.009471 | 0.009765 | 0.010892 | 1.717e-07 |
| literal_search | 16000000 | talma-parent | 0.009946, 0.009459, 0.010010, 0.010280, 0.010636, 0.010530, 0.009537, 0.010417, 0.009463 | 0.009459 | 0.010010 | 0.010636 | 1.919e-07 |
| literal_search | 16000000 | c0 | 0.015278, 0.015765, 0.015450, 0.015441, 0.015279, 0.015569, 0.015520, 0.015446, 0.015540 | 0.015278 | 0.015450 | 0.015765 | 1.989e-08 |
| literal_search | 16000000 | c2 | 0.006985, 0.006912, 0.006632, 0.006949, 0.006932, 0.006838, 0.006821, 0.006634, 0.006640 | 0.006632 | 0.006838 | 0.006985 | 1.860e-08 |
| literal_search | 16000000 | rust | 0.014142, 0.014557, 0.013899, 0.013992, 0.014161, 0.014537, 0.014098, 0.014490, 0.014318 | 0.013899 | 0.014161 | 0.014557 | 5.233e-08 |
| literal_search | 64000000 | talma | 0.042245, 0.036279, 0.034791, 0.035730, 0.039035, 0.034827, 0.035823, 0.035732, 0.035766 | 0.034791 | 0.035766 | 0.042245 | 5.228e-06 |
| literal_search | 64000000 | talma-parent | 0.035684, 0.034610, 0.038331, 0.039257, 0.037158, 0.037396, 0.036247, 0.035758, 0.037471 | 0.034610 | 0.037158 | 0.039257 | 1.855e-06 |
| literal_search | 64000000 | c0 | 0.058243, 0.057253, 0.059183, 0.057939, 0.058563, 0.058419, 0.059620, 0.057410, 0.060439 | 0.057253 | 0.058419 | 0.060439 | 9.532e-07 |
| literal_search | 64000000 | c2 | 0.024120, 0.025590, 0.024007, 0.023558, 0.023506, 0.024695, 0.024321, 0.025436, 0.025652 | 0.023506 | 0.024321 | 0.025652 | 6.342e-07 |
| literal_search | 64000000 | rust | 0.052771, 0.055807, 0.052515, 0.051328, 0.052719, 0.052438, 0.052743, 0.052504, 0.052459 | 0.051328 | 0.052515 | 0.055807 | 1.293e-06 |
| literal_search | 256000000 | talma | 0.148936, 0.145060, 0.148696, 0.148367, 0.147984, 0.138645, 0.148500, 0.138152, 0.143621 | 0.138152 | 0.147984 | 0.148936 | 1.665e-05 |
| literal_search | 256000000 | talma-parent | 0.138877, 0.141769, 0.143491, 0.137671, 0.136063, 0.141323, 0.139780, 0.141537, 0.142712 | 0.136063 | 0.141323 | 0.143491 | 5.318e-06 |
| literal_search | 256000000 | c0 | 0.233227, 0.233889, 0.233386, 0.226284, 0.231936, 0.233183, 0.234638, 0.234749, 0.234397 | 0.226284 | 0.233386 | 0.234749 | 6.085e-06 |
| literal_search | 256000000 | c2 | 0.096918, 0.095124, 0.107093, 0.093344, 0.093905, 0.093723, 0.095683, 0.094013, 0.093286 | 0.093286 | 0.094013 | 0.107093 | 1.696e-05 |
| literal_search | 256000000 | rust | 0.205569, 0.204628, 0.204627, 0.206403, 0.204363, 0.205284, 0.206017, 0.204268, 0.205132 | 0.204268 | 0.205132 | 0.206403 | 4.954e-07 |
| dir_walk | 1024 | talma | 0.001803, 0.001609, 0.001772, 0.002177, 0.001599, 0.001601, 0.001577, 0.001554, 0.001545 | 0.001545 | 0.001601 | 0.002177 | 3.685e-08 |
| dir_walk | 1024 | talma-parent | 0.001673, 0.001845, 0.001792, 0.001737, 0.001784, 0.001683, 0.001732, 0.001744, 0.001710 | 0.001673 | 0.001737 | 0.001845 | 2.690e-09 |
| dir_walk | 1024 | c0 | 0.001545, 0.001542, 0.001514, 0.001583, 0.001578, 0.001552, 0.001547, 0.001557, 0.001562 | 0.001514 | 0.001552 | 0.001583 | 3.738e-10 |
| dir_walk | 1024 | c2 | 0.001527, 0.001516, 0.001531, 0.001557, 0.001522, 0.001853, 0.001587, 0.001556, 0.001811 | 0.001516 | 0.001556 | 0.001853 | 1.503e-08 |
| dir_walk | 1024 | rust | 0.001709, 0.001702, 0.001716, 0.002086, 0.001678, 0.001722, 0.001787, 0.001729, 0.001719 | 0.001678 | 0.001719 | 0.002086 | 1.397e-08 |
| dir_walk | 4096 | talma | 0.004621, 0.003343, 0.003209, 0.003192, 0.003175, 0.003218, 0.003454, 0.003222, 0.003213 | 0.003175 | 0.003218 | 0.004621 | 1.919e-07 |
| dir_walk | 4096 | talma-parent | 0.004055, 0.003715, 0.003660, 0.003637, 0.003652, 0.003640, 0.003647, 0.004534, 0.003940 | 0.003637 | 0.003660 | 0.004534 | 8.211e-08 |
| dir_walk | 4096 | c0 | 0.003172, 0.004162, 0.003357, 0.004561, 0.003225, 0.003179, 0.003226, 0.003128, 0.003148 | 0.003128 | 0.003225 | 0.004561 | 2.439e-07 |
| dir_walk | 4096 | c2 | 0.003169, 0.003159, 0.003159, 0.004029, 0.003205, 0.003143, 0.003361, 0.003837, 0.003423 | 0.003143 | 0.003205 | 0.004029 | 9.564e-08 |
| dir_walk | 4096 | rust | 0.003605, 0.003625, 0.003842, 0.003707, 0.003926, 0.003662, 0.003641, 0.003638, 0.003638 | 0.003605 | 0.003641 | 0.003926 | 1.095e-08 |
| dir_walk | 16384 | talma | 0.010067, 0.009865, 0.009919, 0.010726, 0.014004, 0.009931, 0.009860, 0.009912, 0.010490 | 0.009860 | 0.009931 | 0.014004 | 1.592e-06 |
| dir_walk | 16384 | talma-parent | 0.016285, 0.011490, 0.013301, 0.011534, 0.011489, 0.016004, 0.011574, 0.012842, 0.011595 | 0.011489 | 0.011595 | 0.016285 | 3.396e-06 |
| dir_walk | 16384 | c0 | 0.010316, 0.009774, 0.015935, 0.010343, 0.011941, 0.009692, 0.012459, 0.010513, 0.009690 | 0.009690 | 0.010343 | 0.015935 | 3.681e-06 |
| dir_walk | 16384 | c2 | 0.016102, 0.009958, 0.011908, 0.015656, 0.015334, 0.009719, 0.009665, 0.010035, 0.009622 | 0.009622 | 0.010035 | 0.016102 | 7.295e-06 |
| dir_walk | 16384 | rust | 0.013674, 0.011232, 0.012070, 0.016339, 0.011519, 0.011347, 0.012825, 0.011609, 0.015723 | 0.011232 | 0.012070 | 0.016339 | 3.317e-06 |
| json_filter | 100000 | talma | 0.006807, 0.006896, 0.006659, 0.006770, 0.007067, 0.006691, 0.006636, 0.006578, 0.006608 | 0.006578 | 0.006691 | 0.007067 | 2.220e-08 |
| json_filter | 100000 | talma-parent | 0.006735, 0.006846, 0.007124, 0.006826, 0.006625, 0.006789, 0.007106, 0.006722, 0.006770 | 0.006625 | 0.006789 | 0.007124 | 2.559e-08 |
| json_filter | 100000 | c0 | 0.015884, 0.016253, 0.015922, 0.016363, 0.016368, 0.016532, 0.016098, 0.016232, 0.016452 | 0.015884 | 0.016253 | 0.016532 | 4.551e-08 |
| json_filter | 100000 | c2 | 0.005732, 0.005104, 0.005097, 0.005076, 0.005084, 0.005095, 0.005577, 0.005234, 0.005094 | 0.005076 | 0.005097 | 0.005732 | 5.419e-08 |
| json_filter | 100000 | rust | 0.004060, 0.004014, 0.004043, 0.003888, 0.003899, 0.003875, 0.003970, 0.004060, 0.003957 | 0.003875 | 0.003970 | 0.004060 | 4.920e-09 |
| json_filter | 400000 | talma | 0.025084, 0.025056, 0.025330, 0.025239, 0.024815, 0.024645, 0.024523, 0.025257, 0.025256 | 0.024523 | 0.025084 | 0.025330 | 7.677e-08 |
| json_filter | 400000 | talma-parent | 0.024848, 0.025137, 0.024874, 0.026286, 0.024729, 0.024531, 0.025255, 0.025605, 0.025026 | 0.024531 | 0.025026 | 0.026286 | 2.502e-07 |
| json_filter | 400000 | c0 | 0.062201, 0.063465, 0.062175, 0.062737, 0.063053, 0.062382, 0.062926, 0.062087, 0.062081 | 0.062081 | 0.062382 | 0.063465 | 2.210e-07 |
| json_filter | 400000 | c2 | 0.018685, 0.018883, 0.018643, 0.018239, 0.019103, 0.019327, 0.019009, 0.018854, 0.018534 | 0.018239 | 0.018854 | 0.019327 | 9.397e-08 |
| json_filter | 400000 | rust | 0.013638, 0.013844, 0.013402, 0.013267, 0.013485, 0.014182, 0.013917, 0.014127, 0.014136 | 0.013267 | 0.013844 | 0.014182 | 1.050e-07 |
| json_filter | 1600000 | talma | 0.097996, 0.098666, 0.097491, 0.097094, 0.098498, 0.098121, 0.098271, 0.103877, 0.096916 | 0.096916 | 0.098121 | 0.103877 | 3.875e-06 |
| json_filter | 1600000 | talma-parent | 0.096736, 0.098288, 0.096711, 0.098165, 0.098028, 0.097712, 0.098091, 0.097197, 0.097117 | 0.096711 | 0.097712 | 0.098288 | 3.498e-07 |
| json_filter | 1600000 | c0 | 0.246729, 0.245031, 0.246692, 0.245601, 0.245437, 0.246220, 0.246042, 0.244232, 0.252528 | 0.244232 | 0.246042 | 0.252528 | 5.106e-06 |
| json_filter | 1600000 | c2 | 0.071677, 0.071850, 0.071394, 0.073776, 0.071401, 0.072384, 0.076805, 0.071554, 0.070633 | 0.070633 | 0.071677 | 0.076805 | 3.108e-06 |
| json_filter | 1600000 | rust | 0.050843, 0.050993, 0.050970, 0.052185, 0.050852, 0.051183, 0.050721, 0.051602, 0.050183 | 0.050183 | 0.050970 | 0.052185 | 2.846e-07 |
| expr_interp | 500000 | talma | 0.006540, 0.005802, 0.005740, 0.005774, 0.005749, 0.005764, 0.005898, 0.007095, 0.006401 | 0.005740 | 0.005802 | 0.007095 | 2.082e-07 |
| expr_interp | 500000 | talma-parent | 0.006099, 0.006487, 0.005851, 0.006768, 0.006240, 0.006139, 0.006051, 0.007083, 0.006709 | 0.005851 | 0.006240 | 0.007083 | 1.455e-07 |
| expr_interp | 500000 | c0 | 0.010949, 0.011070, 0.011416, 0.011285, 0.011692, 0.012009, 0.011555, 0.011466, 0.011080 | 0.010949 | 0.011416 | 0.012009 | 1.013e-07 |
| expr_interp | 500000 | c2 | 0.006433, 0.006610, 0.006033, 0.008476, 0.006600, 0.006598, 0.006389, 0.006045, 0.007271 | 0.006033 | 0.006598 | 0.008476 | 5.053e-07 |
| expr_interp | 500000 | rust | 0.007027, 0.006522, 0.006662, 0.007001, 0.006520, 0.006934, 0.007410, 0.006973, 0.006931 | 0.006520 | 0.006934 | 0.007410 | 7.069e-08 |
| expr_interp | 2000000 | talma | 0.022780, 0.023075, 0.023079, 0.022152, 0.022846, 0.023902, 0.022712, 0.022599, 0.021798 | 0.021798 | 0.022780 | 0.023902 | 3.150e-07 |
| expr_interp | 2000000 | talma-parent | 0.021960, 0.021858, 0.027284, 0.025758, 0.025046, 0.022492, 0.025877, 0.024100, 0.022978 | 0.021858 | 0.024100 | 0.027284 | 3.374e-06 |
| expr_interp | 2000000 | c0 | 0.042783, 0.043166, 0.042705, 0.043570, 0.043122, 0.042901, 0.044410, 0.043506, 0.043308 | 0.042705 | 0.043166 | 0.044410 | 2.413e-07 |
| expr_interp | 2000000 | c2 | 0.023582, 0.023410, 0.024552, 0.023084, 0.023352, 0.023874, 0.024776, 0.023432, 0.023460 | 0.023084 | 0.023460 | 0.024776 | 2.929e-07 |
| expr_interp | 2000000 | rust | 0.025200, 0.026098, 0.025339, 0.024841, 0.026180, 0.025675, 0.024377, 0.026238, 0.025023 | 0.024377 | 0.025339 | 0.026238 | 3.781e-07 |
| expr_interp | 8000000 | talma | 0.088548, 0.089554, 0.089046, 0.089277, 0.088918, 0.090470, 0.090055, 0.089348, 0.088512 | 0.088512 | 0.089277 | 0.090470 | 3.781e-07 |
| expr_interp | 8000000 | talma-parent | 0.093188, 0.088321, 0.089486, 0.095174, 0.094850, 0.092333, 0.090799, 0.089094, 0.089491 | 0.088321 | 0.090799 | 0.095174 | 5.853e-06 |
| expr_interp | 8000000 | c0 | 0.169836, 0.170250, 0.170388, 0.168500, 0.169715, 0.170738, 0.169167, 0.170291, 0.168756 | 0.168500 | 0.169836 | 0.170738 | 5.360e-07 |
| expr_interp | 8000000 | c2 | 0.092105, 0.095174, 0.094364, 0.090689, 0.091990, 0.098273, 0.094437, 0.095515, 0.091929 | 0.090689 | 0.094364 | 0.098273 | 4.987e-06 |
| expr_interp | 8000000 | rust | 0.100554, 0.099911, 0.097878, 0.100095, 0.099398, 0.099908, 0.099913, 0.099935, 0.099276 | 0.097878 | 0.099911 | 0.100554 | 5.160e-07 |
| sort_map | 200000 | talma | 0.009062, 0.010101, 0.008815, 0.009088, 0.008950, 0.009304, 0.008805, 0.009089, 0.008449 | 0.008449 | 0.009062 | 0.010101 | 1.837e-07 |
| sort_map | 200000 | talma-parent | 0.008711, 0.008646, 0.009711, 0.008504, 0.008357, 0.008835, 0.008541, 0.009124, 0.009136 | 0.008357 | 0.008711 | 0.009711 | 1.574e-07 |
| sort_map | 200000 | c0 | 0.020941, 0.020885, 0.021162, 0.020580, 0.021489, 0.020760, 0.021073, 0.022238, 0.020878 | 0.020580 | 0.020941 | 0.022238 | 2.174e-07 |
| sort_map | 200000 | c2 | 0.013879, 0.013680, 0.013494, 0.013595, 0.014203, 0.013671, 0.013828, 0.013965, 0.013758 | 0.013494 | 0.013758 | 0.014203 | 4.037e-08 |
| sort_map | 200000 | rust | 0.013681, 0.013573, 0.013884, 0.013991, 0.013970, 0.013785, 0.013928, 0.014174, 0.013597 | 0.013573 | 0.013884 | 0.014174 | 3.550e-08 |
| sort_map | 800000 | talma | 0.038667, 0.042613, 0.040840, 0.039172, 0.042612, 0.037894, 0.042344, 0.042854, 0.038080 | 0.037894 | 0.040840 | 0.042854 | 3.969e-06 |
| sort_map | 800000 | talma-parent | 0.040326, 0.039743, 0.040923, 0.042039, 0.040961, 0.042786, 0.042995, 0.047750, 0.045033 | 0.039743 | 0.042039 | 0.047750 | 5.744e-06 |
| sort_map | 800000 | c0 | 0.089688, 0.090945, 0.089866, 0.092603, 0.091555, 0.091518, 0.096178, 0.091838, 0.091327 | 0.089688 | 0.091518 | 0.096178 | 3.229e-06 |
| sort_map | 800000 | c2 | 0.058433, 0.058829, 0.058809, 0.057886, 0.057586, 0.057504, 0.057834, 0.058787, 0.058663 | 0.057504 | 0.058433 | 0.058829 | 2.714e-07 |
| sort_map | 800000 | rust | 0.059853, 0.058977, 0.057649, 0.058796, 0.057905, 0.058779, 0.057194, 0.057933, 0.057974 | 0.057194 | 0.057974 | 0.059853 | 5.972e-07 |
| sort_map | 3200000 | talma | 0.324621, 0.237661, 0.324922, 0.255558, 0.286975, 0.216787, 0.416889, 0.512024, 0.525367 | 0.216787 | 0.324621 | 0.525367 | 1.175e-02 |
| sort_map | 3200000 | talma-parent | 0.483521, 0.560128, 0.561026, 0.463315, 0.391815, 0.402978, 0.362362, 0.763127, 0.841975 | 0.362362 | 0.483521 | 0.841975 | 2.479e-02 |
| sort_map | 3200000 | c0 | 0.762488, 0.697006, 0.586384, 0.704106, 0.823944, 0.782207, 0.687127, 0.693381, 0.671580 | 0.586384 | 0.697006 | 0.823944 | 4.297e-03 |
| sort_map | 3200000 | c2 | 0.350995, 0.374635, 0.382859, 0.401821, 0.410752, 0.412658, 0.402492, 0.391311, 0.390677 | 0.350995 | 0.391311 | 0.412658 | 3.381e-04 |
| sort_map | 3200000 | rust | 0.441420, 0.428377, 0.424653, 0.438646, 0.443163, 0.463281, 0.428396, 0.469946, 0.403172 | 0.403172 | 0.438646 | 0.469946 | 3.638e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.010010 | 0.009765 | -0.000245 | -2.45% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.037158 | 0.035766 | -0.001392 | -3.75% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.141323 | 0.147984 | 0.006661 | +4.71% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001737 | 0.001601 | -0.000136 | -7.83% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003660 | 0.003218 | -0.000442 | -12.08% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.011595 | 0.009931 | -0.001664 | -14.35% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.006789 | 0.006691 | -0.000098 | -1.44% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.025026 | 0.025084 | 0.000058 | +0.23% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.097712 | 0.098121 | 0.000409 | +0.42% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006240 | 0.005802 | -0.000438 | -7.02% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.024100 | 0.022780 | -0.001320 | -5.48% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.090799 | 0.089277 | -0.001522 | -1.68% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008711 | 0.009062 | 0.000351 | +4.03% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.042039 | 0.040840 | -0.001199 | -2.85% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.483521 | 0.324621 | -0.158900 | -32.86% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.66x; 64000000->256000000: 4.14x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.01x; 4096->16384: 3.09x. Linear in visited directory entries and files: one opendir/readdir/stat pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.75x; 400000->1600000: 3.91x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.93x; 2000000->8000000: 3.92x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.51x; 800000->3200000: 7.95x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251496 | 251504 | 251760 | 251752 | 252304 |
| dir_walk | 16384 | 18644 | 18644 | 18644 | 18644 | 18644 |
| json_filter | 1600000 | 107288 | 107132 | 107324 | 107556 | 108100 |
| expr_interp | 8000000 | 501504 | 501508 | 501760 | 502004 | 502372 |
| sort_map | 3200000 | 26508 | 26508 | 26752 | 27004 | 27320 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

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
- `dir_walk` is filesystem and page-cache sensitive. Timed runs are warm after the warm-up, and include opendir/readdir/stat calls. The current `benchmarks/workloads/dir_walk/dir_walk.talma` source uses `statPathInto` with a 32-byte caller buffer; the historical `F008`/`F029` observation recorded one 48-byte `Stat` cell per `statPath` call, and this workload does not close `F008` or `F029`.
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
