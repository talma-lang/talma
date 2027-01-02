# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (2674546 bytes, sha256 `8c4bce7a430900034a1df9eb1431904fc4427f3724ae406eb4f428273c0799a7`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`). Self-compile median wall time 0.223101 s (min 0.221023 s, max 0.235109 s, population variance 1.748e-05), peak RSS 76276 KiB, interposer malloc/free/live/requested bytes 1516376/136482/1379894/72718440. Scaling medians: single-file single M=250=0.004063 s, single M=500=0.007119 s, single M=1000=0.013582 s; modules modules K=10 per=25=0.003821 s, modules K=20 per=25=0.006737 s, modules K=40 per=25=0.012886 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.223101 |
| self-compile peak RSS (KiB) | 76276 |
| self-compile malloc count | 1516376 |
| self-compile free count | 136482 |
| self-compile live count | 1379894 |
| self-compile requested bytes | 72718440 |
| single M=250 median (s) | 0.004063 |
| single M=500 median (s) | 0.007119 |
| single M=1000 median (s) | 0.013582 |
| modules K=10 per=25 median (s) | 0.003821 |
| modules K=20 per=25 median (s) | 0.006737 |
| modules K=40 per=25 median (s) | 0.012886 |
| seed | `current/frozen.clif` (2674546 bytes, sha256 `8c4bce7a430900034a1df9eb1431904fc4427f3724ae406eb4f428273c0799a7`) |
| source | `current/src/compiler.talma` (sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`) |
| record | `/tmp/tb-final-record.md` |
| performance claim | no performance claim beyond these measured conditions |

## Conditions

| item | value |
|---|---|
| host | hakim-linux |
| kernel | Linux 7.3.8-378.current |
| cpu | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| distro | Solus 4.9 Serenity |
| python | 3.14.11 |
| compiler toolchain | cc (Solus) 15.2.1 20260604; gcc (Solus) 15.2.1 20260604 |
| assembler | `assembler/target/release/talma_assembler` |
| parent assembler | `assembler/target/release/talma_assembler` |
| seed path | `current/frozen.clif` |
| seed size | 2674546 bytes |
| seed sha256 | `8c4bce7a430900034a1df9eb1431904fc4427f3724ae406eb4f428273c0799a7` |
| source path | `current/src/compiler.talma` |
| source sha256 | `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.48 0.62 0.61 2/2402 13967 |
| cpu frequency | 5536.593 MHz |
| empty-process floor | 0.000933 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-parent-baseline/current/frozen.clif` |
| parent source | /tmp/talma-parent-baseline/current/src/compiler.talma |
| parent lib | /tmp/talma-parent-baseline/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-d6a98rl9/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3943006159 | 3943848874 | 842715 | +0.0214% | `8c4bce7a430900034a1df9eb1431904fc4427f3724ae406eb4f428273c0799a7` | `8c4bce7a430900034a1df9eb1431904fc4427f3724ae406eb4f428273c0799a7` |
| single M=250 | 56200164 | 56224492 | 24328 | +0.0433% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 116893105 | 116939732 | 46627 | +0.0399% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 248059065 | 248150218 | 91153 | +0.0367% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 48564757 | 48610132 | 45375 | +0.0934% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 103718472 | 103807798 | 89326 | +0.0861% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 220865348 | 221042543 | 177195 | +0.0802% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.221023 | 0.223101 | 0.235109 | 1.748e-05 | 2674546 | `8c4bce7a430900034a1df9eb1431904fc4427f3724ae406eb4f428273c0799a7` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 76276 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=1516376 free=136482 live=1379894 requested_bytes=72718440`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 76276 |
| malloc count | 1516376 |
| free count | 136482 |
| live count | 1379894 |
| requested bytes | 72718440 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004051 | 0.004063 | 0.004316 | 9.667e-09 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.007026 | 0.007119 | 0.007581 | 2.795e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.75x |
| single M=1000 | 1000 | 0.013181 | 0.013582 | 0.014591 | 1.733e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 1.91x |

Step median ratios: single M=250->single M=500: 1.75x; single M=500->single M=1000: 1.91x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.003753 | 0.003821 | 0.004356 | 3.610e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.006467 | 0.006737 | 0.007226 | 7.162e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.76x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.012727 | 0.012886 | 0.013660 | 9.483e-08 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 1.91x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.76x; modules K=20 per=25->modules K=40 per=25: 1.91x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 2674546 bytes, sha256 `8c4bce7a430900034a1df9eb1431904fc4427f3724ae406eb4f428273c0799a7`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-parent-baseline/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000971, 0.000951, 0.000940, 0.000942, 0.000972, 0.000953, 0.000937, 0.000933, 0.000933 | 0.000933 | 0.000942 | 0.000972 | 2.011e-10 |
| self-compile | child | 0.228030, 0.235109, 0.224543, 0.224620, 0.221023, 0.221422, 0.222314, 0.223101, 0.222388 | 0.221023 | 0.223101 | 0.235109 | 1.748e-05 |
| self-compile | parent | 0.214295, 0.210245, 0.209651, 0.208494, 0.214347, 0.210196, 0.209373, 0.210390, 0.208621 | 0.208494 | 0.210196 | 0.214347 | 4.309e-06 |
| controlled-input self-compile | child | 0.228030, 0.235109, 0.224543, 0.224620, 0.221023, 0.221422, 0.222314, 0.223101, 0.222388 | 0.221023 | 0.223101 | 0.235109 | 1.748e-05 |
| controlled-input self-compile | parent | 0.221168, 0.220744, 0.223973, 0.222015, 0.222501, 0.221663, 0.222782, 0.222203, 0.223041 | 0.220744 | 0.222203 | 0.223973 | 8.643e-07 |
| single M=250 | child | 0.004093, 0.004051, 0.004316, 0.004063, 0.004247, 0.004233, 0.004058, 0.004060, 0.004053 | 0.004051 | 0.004063 | 0.004316 | 9.667e-09 |
| single M=250 | parent | 0.004054, 0.004074, 0.004030, 0.004017, 0.004307, 0.004028, 0.004066, 0.004073, 0.004263 | 0.004017 | 0.004066 | 0.004307 | 1.012e-08 |
| single M=500 | child | 0.007260, 0.007026, 0.007149, 0.007119, 0.007109, 0.007057, 0.007581, 0.007094, 0.007354 | 0.007026 | 0.007119 | 0.007581 | 2.795e-08 |
| single M=500 | parent | 0.007294, 0.006921, 0.006863, 0.007016, 0.007009, 0.007039, 0.007025, 0.006985, 0.007417 | 0.006863 | 0.007016 | 0.007417 | 2.801e-08 |
| single M=1000 | child | 0.013418, 0.013582, 0.013242, 0.013188, 0.013181, 0.013586, 0.013855, 0.013679, 0.014591 | 0.013181 | 0.013582 | 0.014591 | 1.733e-07 |
| single M=1000 | parent | 0.013799, 0.013878, 0.013808, 0.014282, 0.014418, 0.014048, 0.014377, 0.013807, 0.013772 | 0.013772 | 0.013878 | 0.014418 | 6.401e-08 |
| modules K=10 per=25 | child | 0.003821, 0.003845, 0.003762, 0.003846, 0.004091, 0.003785, 0.003778, 0.003753, 0.004356 | 0.003753 | 0.003821 | 0.004356 | 3.610e-08 |
| modules K=10 per=25 | parent | 0.003790, 0.003809, 0.003694, 0.003852, 0.003808, 0.003853, 0.004046, 0.004069, 0.003820 | 0.003694 | 0.003820 | 0.004069 | 1.308e-08 |
| modules K=20 per=25 | child | 0.007105, 0.006522, 0.006467, 0.006705, 0.007166, 0.007226, 0.006932, 0.006737, 0.006635 | 0.006467 | 0.006737 | 0.007226 | 7.162e-08 |
| modules K=20 per=25 | parent | 0.006674, 0.007033, 0.006975, 0.006886, 0.006756, 0.006732, 0.007047, 0.006903, 0.006691 | 0.006674 | 0.006886 | 0.007047 | 1.898e-08 |
| modules K=40 per=25 | child | 0.013499, 0.012727, 0.012868, 0.012895, 0.012886, 0.012858, 0.013660, 0.012937, 0.012823 | 0.012727 | 0.012886 | 0.013660 | 9.483e-08 |
| modules K=40 per=25 | parent | 0.012856, 0.012884, 0.012535, 0.016122, 0.013202, 0.012824, 0.012487, 0.012466, 0.012621 | 0.012466 | 0.012824 | 0.016122 | 1.183e-06 |

## Parent-versus-child delta

Parent seed `/tmp/talma-parent-baseline/current/frozen.clif` (2517853 bytes, sha256 `0c27e679f9207f69430dd6343d1d7263dbece0cf2f958ceed4685012bc399eca`), parent source `/tmp/talma-parent-baseline/current/src/compiler.talma`, parent lib `/tmp/talma-parent-baseline/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.210196 | 0.223101 | 0.012905 | +6.14% |
| controlled-input self-compile median wall time (s) | 0.222203 | 0.223101 | 0.000898 | +0.40% |
| self-compile peak RSS (KiB) | 73280 | 76276 | 2996 | +4.09% |
| own-source compiler source bytes | 1173135 | 1247988 | 74853 | +6.38% |
| own-source CLIF bytes | 2517853 | 2674546 | 156693 | +6.22% |
| compiler .text bytes | 554535 | 577959 | 23424 | +4.22% |
| self-compile malloc | 1449222 | 1516376 | 67154 | +4.63% |
| self-compile free | 131541 | 136482 | 4941 | +3.76% |
| self-compile live | 1317681 | 1379894 | 62213 | +4.72% |
| self-compile requested_bytes | 69993560 | 72718440 | 2724880 | +3.89% |
| single M=250 median (s) | 0.004066 | 0.004063 | -0.000003 | -0.07% |
| single M=500 median (s) | 0.007016 | 0.007119 | 0.000103 | +1.47% |
| single M=1000 median (s) | 0.013878 | 0.013582 | -0.000296 | -2.13% |
| modules K=10 per=25 median (s) | 0.003820 | 0.003821 | 0.000001 | +0.03% |
| modules K=20 per=25 median (s) | 0.006886 | 0.006737 | -0.000149 | -2.16% |
| modules K=40 per=25 median (s) | 0.012824 | 0.012886 | 0.000062 | +0.48% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Compiler `.text` is the compiler object `.text` section size from `size -A`; it excludes data, loader, and runtime.
- Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.
- Controlled-input self-compile child statistics equal the child own-source self-compile statistics because the command is identical; the parent uses the selected child source and include root.
- Callgrind measures guest `Ir` on one normalized compiler copy; guest `Ir` includes process startup, Valgrind changes the execution environment, and the result is not a wall-time, cache, or RSS measurement. One Callgrind pass per input is deterministic at the same normalized pathname.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.
<!-- endbenchmark-section:compiler -->

<!-- benchmark-section:workloads -->
## Workloads

## At a glance

Single-host, single-session measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians; output equality was checked byte-for-byte with `cmp` before timing. No timing threshold is asserted and no phase-2 tool claim is made.

| workload | largest size | Talma med (s) | C-O0 med (s) | C-O2 gcc med (s) | C-O2 clang med (s) | Rust med (s) | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.096936 | 0.228796 | 0.091410 | 0.065902 | 0.073195 | 0.42x | 1.06x | 1.47x | 1.32x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.011057 | 0.009966 | 0.009819 | 0.009985 | 0.011470 | 1.11x | 1.13x | 1.11x | 0.96x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050904 | 0.241806 | 0.070241 | 0.044893 | 0.044414 | 0.21x | 0.72x | 1.13x | 1.15x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.080840 | 0.165876 | 0.090856 | 0.090779 | 0.091689 | 0.49x | 0.89x | 0.89x | 0.88x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.208649 | 0.416504 | 0.256198 | 0.235245 | 0.160090 | 0.50x | 0.81x | 0.89x | 1.30x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (2535248 bytes, sha256 `c03eb7b5630392590bceab3236c73030d77e4121c14b89f04c5d5f97af1003b1`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27` |
| collections root | `collections/lib` |
| collections tree sha256 | `83d7735b80b09023ad25ab9a3985952d4ba08238f7fe2c13346d1832d5914530` |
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
| host loadavg | 1.41 0.86 0.80 1/2043 20849 |
| cpu frequency | 624.194 MHz |
| instrument floor | 0.000974 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/tbs-parent/current/frozen.clif` (2483027 bytes, sha256 `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/tbs-parent/stdlib/lib` |
| parent stdlib tree sha256 | `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27` |
| parent collections root | `/tmp/tbs-parent/collections/lib` |
| parent collections tree sha256 | `83d7735b80b09023ad25ab9a3985952d4ba08238f7fe2c13346d1832d5914530` |
| parent workload root | `/tmp/tbs-parent/benchmarks/workloads` |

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

## Source identity

| workload | side | source | sha256 |
|---|---|---|---|
| literal_search | parent | `/tmp/tbs-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/tbs-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/tbs-parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/tbs-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/tbs-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006645 | 0.007146 | 0.007528 | 6.191e-08 | 0.015133 | 0.015255 | 0.015943 | 9.531e-08 | 0.006519 | 0.006646 | 0.006894 | 2.218e-08 | 0.004870 | 0.004883 | 0.005504 | 3.870e-08 | 0.005106 | 0.005131 | 0.005576 | 2.691e-08 | 0.47x | 1.08x | 1.46x | 1.39x |
| 64000000 | 0.024109 | 0.024886 | 0.025592 | 2.373e-07 | 0.055924 | 0.056126 | 0.059381 | 1.757e-06 | 0.022981 | 0.024159 | 0.026734 | 1.450e-06 | 0.016115 | 0.016379 | 0.017964 | 3.541e-07 | 0.017011 | 0.018021 | 0.020775 | 1.660e-06 | 0.44x | 1.03x | 1.52x | 1.38x |
| 256000000 | 0.095189 | 0.096936 | 0.098085 | 7.539e-07 | 0.221387 | 0.228796 | 0.230871 | 1.689e-05 | 0.090646 | 0.091410 | 0.092968 | 3.559e-07 | 0.064688 | 0.065902 | 0.073025 | 5.584e-06 | 0.068266 | 0.073195 | 0.079293 | 2.186e-05 | 0.42x | 1.06x | 1.47x | 1.32x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001616 | 0.001634 | 0.002033 | 1.588e-08 | 0.001622 | 0.001642 | 0.001771 | 3.219e-09 | 0.001591 | 0.001598 | 0.001608 | 3.462e-11 | 0.001591 | 0.001614 | 0.001908 | 8.797e-09 | 0.001758 | 0.001773 | 0.001940 | 3.001e-09 | 1.00x | 1.02x | 1.01x | 0.92x |
| 4096 | 0.003243 | 0.003274 | 0.003479 | 4.924e-09 | 0.003229 | 0.003265 | 0.003770 | 3.466e-08 | 0.003222 | 0.003251 | 0.003345 | 1.884e-09 | 0.003223 | 0.003240 | 0.003383 | 2.295e-09 | 0.003654 | 0.003694 | 0.004399 | 6.225e-08 | 1.00x | 1.01x | 1.01x | 0.89x |
| 16384 | 0.009871 | 0.011057 | 0.013304 | 1.638e-06 | 0.009737 | 0.009966 | 0.010798 | 1.582e-07 | 0.009664 | 0.009819 | 0.012930 | 1.451e-06 | 0.009688 | 0.009985 | 0.011700 | 5.159e-07 | 0.011050 | 0.011470 | 0.013125 | 3.527e-07 | 1.11x | 1.13x | 1.11x | 0.96x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003888 | 0.003912 | 0.004037 | 2.087e-09 | 0.015760 | 0.015995 | 0.016440 | 4.894e-08 | 0.005089 | 0.005151 | 0.005459 | 1.180e-08 | 0.003514 | 0.003560 | 0.003651 | 1.302e-09 | 0.003350 | 0.003509 | 0.003896 | 2.044e-08 | 0.24x | 0.76x | 1.10x | 1.11x |
| 400000 | 0.013005 | 0.013462 | 0.014256 | 1.197e-07 | 0.060694 | 0.061316 | 0.061920 | 1.818e-07 | 0.017995 | 0.018342 | 0.019036 | 9.617e-08 | 0.011341 | 0.011803 | 0.012842 | 2.326e-07 | 0.011115 | 0.011495 | 0.011932 | 6.405e-08 | 0.22x | 0.73x | 1.14x | 1.17x |
| 1600000 | 0.049922 | 0.050904 | 0.051111 | 1.658e-07 | 0.240782 | 0.241806 | 0.244132 | 1.255e-06 | 0.069893 | 0.070241 | 0.070862 | 1.114e-07 | 0.044616 | 0.044893 | 0.045276 | 4.194e-08 | 0.043407 | 0.044414 | 0.049067 | 2.663e-06 | 0.21x | 0.72x | 1.13x | 1.15x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005384 | 0.005641 | 0.005971 | 2.500e-08 | 0.010802 | 0.011228 | 0.011623 | 5.409e-08 | 0.005903 | 0.006238 | 0.007400 | 1.639e-07 | 0.005894 | 0.005946 | 0.006824 | 9.873e-08 | 0.006040 | 0.006156 | 0.006914 | 7.947e-08 | 0.50x | 0.90x | 0.95x | 0.92x |
| 2000000 | 0.019236 | 0.020034 | 0.020596 | 1.447e-07 | 0.041614 | 0.042190 | 0.043089 | 1.985e-07 | 0.022187 | 0.022908 | 0.024804 | 5.933e-07 | 0.021887 | 0.022590 | 0.023365 | 2.134e-07 | 0.022136 | 0.023099 | 0.023681 | 2.320e-07 | 0.47x | 0.87x | 0.89x | 0.87x |
| 8000000 | 0.080188 | 0.080840 | 0.083583 | 9.464e-07 | 0.165020 | 0.165876 | 0.168054 | 6.948e-07 | 0.087954 | 0.090856 | 0.093381 | 3.058e-06 | 0.089654 | 0.090779 | 0.092131 | 5.618e-07 | 0.089693 | 0.091689 | 0.092707 | 7.045e-07 | 0.49x | 0.89x | 0.89x | 0.88x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008167 | 0.008518 | 0.009394 | 1.526e-07 | 0.019864 | 0.020520 | 0.020738 | 5.385e-08 | 0.013086 | 0.013674 | 0.013868 | 6.351e-08 | 0.012270 | 0.012393 | 0.012873 | 4.900e-08 | 0.007175 | 0.007368 | 0.007877 | 5.779e-08 | 0.42x | 0.62x | 0.69x | 1.16x |
| 800000 | 0.035208 | 0.038354 | 0.038928 | 2.264e-06 | 0.086560 | 0.088977 | 0.090597 | 1.881e-06 | 0.055897 | 0.056569 | 0.057179 | 1.187e-07 | 0.051529 | 0.052732 | 0.054486 | 8.487e-07 | 0.031120 | 0.031570 | 0.033762 | 8.452e-07 | 0.43x | 0.68x | 0.73x | 1.21x |
| 3200000 | 0.178145 | 0.208649 | 0.228315 | 2.061e-04 | 0.403030 | 0.416504 | 0.429820 | 6.927e-05 | 0.254085 | 0.256198 | 0.264082 | 7.956e-06 | 0.232756 | 0.235245 | 0.242004 | 7.368e-06 | 0.157687 | 0.160090 | 0.172165 | 2.900e-05 | 0.50x | 0.81x | 0.89x | 1.30x |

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
| empty-process floor | control | control | 0.001017, 0.000995, 0.000992, 0.000980, 0.000999, 0.001004, 0.000978, 0.000975, 0.000974 | 0.000974 | 0.000992 | 0.001017 | 1.954e-10 |
| literal_search | 16000000 | talma | 0.007528, 0.006999, 0.007341, 0.006645, 0.007146, 0.006902, 0.007254, 0.007097, 0.007313 | 0.006645 | 0.007146 | 0.007528 | 6.191e-08 |
| literal_search | 16000000 | talma-parent | 0.007336, 0.007474, 0.006816, 0.007240, 0.006928, 0.007237, 0.007408, 0.006692, 0.006723 | 0.006692 | 0.007237 | 0.007474 | 8.304e-08 |
| literal_search | 16000000 | c0 | 0.015176, 0.015943, 0.015870, 0.015227, 0.015349, 0.015255, 0.015247, 0.015802, 0.015133 | 0.015133 | 0.015255 | 0.015943 | 9.531e-08 |
| literal_search | 16000000 | c2 | 0.006532, 0.006522, 0.006519, 0.006772, 0.006646, 0.006890, 0.006894, 0.006747, 0.006527 | 0.006519 | 0.006646 | 0.006894 | 2.218e-08 |
| literal_search | 16000000 | clang | 0.005504, 0.005047, 0.004887, 0.004891, 0.004877, 0.004883, 0.004873, 0.004878, 0.004870 | 0.004870 | 0.004883 | 0.005504 | 3.870e-08 |
| literal_search | 16000000 | rust | 0.005131, 0.005106, 0.005119, 0.005132, 0.005454, 0.005225, 0.005116, 0.005115, 0.005576 | 0.005106 | 0.005131 | 0.005576 | 2.691e-08 |
| literal_search | 64000000 | talma | 0.024306, 0.025139, 0.024642, 0.025058, 0.025239, 0.024109, 0.025592, 0.024183, 0.024886 | 0.024109 | 0.024886 | 0.025592 | 2.373e-07 |
| literal_search | 64000000 | talma-parent | 0.024105, 0.024148, 0.026102, 0.024399, 0.025081, 0.024064, 0.023808, 0.025487, 0.023309 | 0.023309 | 0.024148 | 0.026102 | 6.951e-07 |
| literal_search | 64000000 | c0 | 0.059032, 0.056981, 0.058161, 0.056063, 0.059381, 0.056044, 0.055995, 0.056126, 0.055924 | 0.055924 | 0.056126 | 0.059381 | 1.757e-06 |
| literal_search | 64000000 | c2 | 0.026734, 0.024238, 0.025914, 0.022981, 0.023873, 0.023704, 0.024159, 0.025760, 0.023517 | 0.022981 | 0.024159 | 0.026734 | 1.450e-06 |
| literal_search | 64000000 | clang | 0.017964, 0.016464, 0.017415, 0.016115, 0.016678, 0.016379, 0.016257, 0.016219, 0.016275 | 0.016115 | 0.016379 | 0.017964 | 3.541e-07 |
| literal_search | 64000000 | rust | 0.019215, 0.017960, 0.018207, 0.017824, 0.020666, 0.020775, 0.017354, 0.017011, 0.018021 | 0.017011 | 0.018021 | 0.020775 | 1.660e-06 |
| literal_search | 256000000 | talma | 0.096777, 0.098034, 0.097346, 0.096936, 0.095189, 0.096114, 0.097202, 0.096407, 0.098085 | 0.095189 | 0.096936 | 0.098085 | 7.539e-07 |
| literal_search | 256000000 | talma-parent | 0.097102, 0.098799, 0.099455, 0.101025, 0.097265, 0.098915, 0.096149, 0.099411, 0.096518 | 0.096149 | 0.098799 | 0.101025 | 2.326e-06 |
| literal_search | 256000000 | c0 | 0.230871, 0.230355, 0.230297, 0.229594, 0.221387, 0.221631, 0.222339, 0.221827, 0.228796 | 0.221387 | 0.228796 | 0.230871 | 1.689e-05 |
| literal_search | 256000000 | c2 | 0.091670, 0.090646, 0.091224, 0.091325, 0.091410, 0.091646, 0.091675, 0.091142, 0.092968 | 0.090646 | 0.091410 | 0.092968 | 3.559e-07 |
| literal_search | 256000000 | clang | 0.065266, 0.067123, 0.065462, 0.065544, 0.064688, 0.066077, 0.065902, 0.066974, 0.073025 | 0.064688 | 0.065902 | 0.073025 | 5.584e-06 |
| literal_search | 256000000 | rust | 0.073195, 0.077826, 0.079080, 0.079293, 0.078761, 0.068701, 0.068266, 0.069707, 0.068887 | 0.068266 | 0.073195 | 0.079293 | 2.186e-05 |
| dir_walk | 1024 | talma | 0.002033, 0.001700, 0.001692, 0.001634, 0.001617, 0.001634, 0.001616, 0.001623, 0.001629 | 0.001616 | 0.001634 | 0.002033 | 1.588e-08 |
| dir_walk | 1024 | talma-parent | 0.001636, 0.001613, 0.001618, 0.001649, 0.001656, 0.001604, 0.001607, 0.001598, 0.001606 | 0.001598 | 0.001613 | 0.001656 | 3.940e-10 |
| dir_walk | 1024 | c0 | 0.001771, 0.001700, 0.001628, 0.001622, 0.001633, 0.001631, 0.001769, 0.001651, 0.001642 | 0.001622 | 0.001642 | 0.001771 | 3.219e-09 |
| dir_walk | 1024 | c2 | 0.001608, 0.001608, 0.001599, 0.001598, 0.001599, 0.001592, 0.001591, 0.001595, 0.001594 | 0.001591 | 0.001598 | 0.001608 | 3.462e-11 |
| dir_walk | 1024 | clang | 0.001612, 0.001605, 0.001908, 0.001668, 0.001688, 0.001636, 0.001614, 0.001596, 0.001591 | 0.001591 | 0.001614 | 0.001908 | 8.797e-09 |
| dir_walk | 1024 | rust | 0.001783, 0.001773, 0.001758, 0.001765, 0.001764, 0.001940, 0.001832, 0.001773, 0.001778 | 0.001758 | 0.001773 | 0.001940 | 3.001e-09 |
| dir_walk | 4096 | talma | 0.003243, 0.003250, 0.003279, 0.003258, 0.003298, 0.003347, 0.003262, 0.003274, 0.003479 | 0.003243 | 0.003274 | 0.003479 | 4.924e-09 |
| dir_walk | 4096 | talma-parent | 0.003252, 0.003256, 0.003417, 0.003255, 0.003276, 0.003550, 0.003354, 0.003497, 0.003304 | 0.003252 | 0.003304 | 0.003550 | 1.124e-08 |
| dir_walk | 4096 | c0 | 0.003239, 0.003239, 0.003229, 0.003244, 0.003770, 0.003370, 0.003636, 0.003265, 0.003360 | 0.003229 | 0.003265 | 0.003770 | 3.466e-08 |
| dir_walk | 4096 | c2 | 0.003222, 0.003345, 0.003251, 0.003225, 0.003229, 0.003224, 0.003305, 0.003313, 0.003258 | 0.003222 | 0.003251 | 0.003345 | 1.884e-09 |
| dir_walk | 4096 | clang | 0.003223, 0.003244, 0.003235, 0.003225, 0.003383, 0.003285, 0.003230, 0.003245, 0.003240 | 0.003223 | 0.003240 | 0.003383 | 2.295e-09 |
| dir_walk | 4096 | rust | 0.004399, 0.003779, 0.003682, 0.003668, 0.003701, 0.003654, 0.003664, 0.003694, 0.004135 | 0.003654 | 0.003694 | 0.004399 | 6.225e-08 |
| dir_walk | 16384 | talma | 0.013304, 0.010177, 0.011057, 0.010062, 0.013209, 0.012298, 0.010348, 0.009871, 0.011855 | 0.009871 | 0.011057 | 0.013304 | 1.638e-06 |
| dir_walk | 16384 | talma-parent | 0.011815, 0.009783, 0.011995, 0.010518, 0.010709, 0.009867, 0.009862, 0.010818, 0.010095 | 0.009783 | 0.010518 | 0.011995 | 6.103e-07 |
| dir_walk | 16384 | c0 | 0.009737, 0.010775, 0.010798, 0.009785, 0.009793, 0.009966, 0.010040, 0.010271, 0.009776 | 0.009737 | 0.009966 | 0.010798 | 1.582e-07 |
| dir_walk | 16384 | c2 | 0.009743, 0.009664, 0.009710, 0.012930, 0.010505, 0.009819, 0.012573, 0.010778, 0.009770 | 0.009664 | 0.009819 | 0.012930 | 1.451e-06 |
| dir_walk | 16384 | clang | 0.009897, 0.009688, 0.010093, 0.010047, 0.011700, 0.009738, 0.009704, 0.011435, 0.009985 | 0.009688 | 0.009985 | 0.011700 | 5.159e-07 |
| dir_walk | 16384 | rust | 0.011222, 0.011170, 0.013125, 0.011843, 0.011659, 0.011227, 0.011050, 0.011470, 0.011611 | 0.011050 | 0.011470 | 0.013125 | 3.527e-07 |
| json_filter | 100000 | talma | 0.003956, 0.003921, 0.003963, 0.004037, 0.003896, 0.003888, 0.003912, 0.003896, 0.003897 | 0.003888 | 0.003912 | 0.004037 | 2.087e-09 |
| json_filter | 100000 | talma-parent | 0.004160, 0.003984, 0.003963, 0.003908, 0.003895, 0.003863, 0.003886, 0.003994, 0.004323 | 0.003863 | 0.003963 | 0.004323 | 2.031e-08 |
| json_filter | 100000 | c0 | 0.015995, 0.015949, 0.016440, 0.015760, 0.016040, 0.016376, 0.015854, 0.016213, 0.015907 | 0.015760 | 0.015995 | 0.016440 | 4.894e-08 |
| json_filter | 100000 | c2 | 0.005249, 0.005151, 0.005122, 0.005089, 0.005159, 0.005459, 0.005134, 0.005284, 0.005147 | 0.005089 | 0.005151 | 0.005459 | 1.180e-08 |
| json_filter | 100000 | clang | 0.003560, 0.003545, 0.003651, 0.003560, 0.003567, 0.003574, 0.003554, 0.003514, 0.003531 | 0.003514 | 0.003560 | 0.003651 | 1.302e-09 |
| json_filter | 100000 | rust | 0.003570, 0.003509, 0.003896, 0.003545, 0.003506, 0.003493, 0.003671, 0.003350, 0.003494 | 0.003350 | 0.003509 | 0.003896 | 2.044e-08 |
| json_filter | 400000 | talma | 0.013734, 0.014256, 0.013410, 0.013462, 0.013800, 0.013005, 0.013352, 0.013682, 0.013232 | 0.013005 | 0.013462 | 0.014256 | 1.197e-07 |
| json_filter | 400000 | talma-parent | 0.013079, 0.013147, 0.012922, 0.013541, 0.013397, 0.013796, 0.013399, 0.013079, 0.013407 | 0.012922 | 0.013397 | 0.013796 | 6.647e-08 |
| json_filter | 400000 | c0 | 0.061614, 0.061672, 0.060694, 0.060858, 0.061920, 0.061316, 0.060810, 0.061450, 0.060829 | 0.060694 | 0.061316 | 0.061920 | 1.818e-07 |
| json_filter | 400000 | c2 | 0.019036, 0.018532, 0.018647, 0.018078, 0.018138, 0.017995, 0.018342, 0.018206, 0.018486 | 0.017995 | 0.018342 | 0.019036 | 9.617e-08 |
| json_filter | 400000 | clang | 0.011341, 0.011803, 0.011477, 0.011638, 0.012842, 0.012175, 0.011645, 0.011873, 0.012611 | 0.011341 | 0.011803 | 0.012842 | 2.326e-07 |
| json_filter | 400000 | rust | 0.011489, 0.011898, 0.011932, 0.011495, 0.011654, 0.011482, 0.011564, 0.011236, 0.011115 | 0.011115 | 0.011495 | 0.011932 | 6.405e-08 |
| json_filter | 1600000 | talma | 0.050889, 0.050946, 0.050920, 0.049922, 0.050934, 0.051111, 0.050904, 0.050452, 0.050053 | 0.049922 | 0.050904 | 0.051111 | 1.658e-07 |
| json_filter | 1600000 | talma-parent | 0.050302, 0.051996, 0.050599, 0.050672, 0.051350, 0.051190, 0.050993, 0.051477, 0.051251 | 0.050302 | 0.051190 | 0.051996 | 2.356e-07 |
| json_filter | 1600000 | c0 | 0.241806, 0.242517, 0.244132, 0.240782, 0.243286, 0.241053, 0.242258, 0.240986, 0.240847 | 0.240782 | 0.241806 | 0.244132 | 1.255e-06 |
| json_filter | 1600000 | c2 | 0.070862, 0.070224, 0.070396, 0.069893, 0.070528, 0.070097, 0.070241, 0.069903, 0.070809 | 0.069893 | 0.070241 | 0.070862 | 1.114e-07 |
| json_filter | 1600000 | clang | 0.044893, 0.044777, 0.044616, 0.045212, 0.044758, 0.045276, 0.044830, 0.045018, 0.045017 | 0.044616 | 0.044893 | 0.045276 | 4.194e-08 |
| json_filter | 1600000 | rust | 0.044535, 0.043636, 0.044600, 0.045289, 0.043955, 0.049067, 0.043407, 0.043663, 0.044414 | 0.043407 | 0.044414 | 0.049067 | 2.663e-06 |
| expr_interp | 500000 | talma | 0.005646, 0.005384, 0.005721, 0.005641, 0.005971, 0.005527, 0.005594, 0.005470, 0.005677 | 0.005384 | 0.005641 | 0.005971 | 2.500e-08 |
| expr_interp | 500000 | talma-parent | 0.005548, 0.005640, 0.005612, 0.005747, 0.005406, 0.006350, 0.006289, 0.005663, 0.005383 | 0.005383 | 0.005640 | 0.006350 | 1.091e-07 |
| expr_interp | 500000 | c0 | 0.011623, 0.011323, 0.010802, 0.011335, 0.011324, 0.010976, 0.011228, 0.010979, 0.011166 | 0.010802 | 0.011228 | 0.011623 | 5.409e-08 |
| expr_interp | 500000 | c2 | 0.006238, 0.006067, 0.006340, 0.006474, 0.006239, 0.007400, 0.006233, 0.006151, 0.005903 | 0.005903 | 0.006238 | 0.007400 | 1.639e-07 |
| expr_interp | 500000 | clang | 0.005993, 0.005946, 0.005919, 0.005894, 0.006464, 0.006824, 0.006364, 0.005930, 0.005910 | 0.005894 | 0.005946 | 0.006824 | 9.873e-08 |
| expr_interp | 500000 | rust | 0.006226, 0.006156, 0.006050, 0.006311, 0.006106, 0.006914, 0.006597, 0.006049, 0.006040 | 0.006040 | 0.006156 | 0.006914 | 7.947e-08 |
| expr_interp | 2000000 | talma | 0.020386, 0.019918, 0.020319, 0.020034, 0.019735, 0.019923, 0.019236, 0.020596, 0.020205 | 0.019236 | 0.020034 | 0.020596 | 1.447e-07 |
| expr_interp | 2000000 | talma-parent | 0.020560, 0.019579, 0.020700, 0.019237, 0.020644, 0.020012, 0.019524, 0.020931, 0.022065 | 0.019237 | 0.020560 | 0.022065 | 6.845e-07 |
| expr_interp | 2000000 | c0 | 0.041614, 0.041781, 0.042013, 0.042158, 0.042190, 0.043089, 0.042273, 0.042798, 0.042558 | 0.041614 | 0.042190 | 0.043089 | 1.985e-07 |
| expr_interp | 2000000 | c2 | 0.022908, 0.022978, 0.022199, 0.022187, 0.023369, 0.022948, 0.022220, 0.024804, 0.022727 | 0.022187 | 0.022908 | 0.024804 | 5.933e-07 |
| expr_interp | 2000000 | clang | 0.022850, 0.022397, 0.022043, 0.022475, 0.023092, 0.023365, 0.021887, 0.023007, 0.022590 | 0.021887 | 0.022590 | 0.023365 | 2.134e-07 |
| expr_interp | 2000000 | rust | 0.023184, 0.023099, 0.022479, 0.023432, 0.022451, 0.022136, 0.023681, 0.022733, 0.023207 | 0.022136 | 0.023099 | 0.023681 | 2.320e-07 |
| expr_interp | 8000000 | talma | 0.083583, 0.080188, 0.081745, 0.081597, 0.080668, 0.080840, 0.080644, 0.081287, 0.080404 | 0.080188 | 0.080840 | 0.083583 | 9.464e-07 |
| expr_interp | 8000000 | talma-parent | 0.080677, 0.081488, 0.081893, 0.082312, 0.081116, 0.080428, 0.080480, 0.081695, 0.080117 | 0.080117 | 0.081116 | 0.082312 | 5.082e-07 |
| expr_interp | 8000000 | c0 | 0.168054, 0.165020, 0.166789, 0.165620, 0.165876, 0.166743, 0.165853, 0.166144, 0.165734 | 0.165020 | 0.165876 | 0.168054 | 6.948e-07 |
| expr_interp | 8000000 | c2 | 0.091959, 0.093381, 0.089368, 0.089691, 0.090856, 0.087954, 0.092421, 0.092698, 0.089409 | 0.087954 | 0.090856 | 0.093381 | 3.058e-06 |
| expr_interp | 8000000 | clang | 0.089654, 0.089682, 0.090863, 0.090779, 0.090975, 0.092131, 0.090946, 0.089818, 0.090656 | 0.089654 | 0.090779 | 0.092131 | 5.618e-07 |
| expr_interp | 8000000 | rust | 0.090976, 0.091826, 0.091701, 0.089693, 0.092527, 0.091310, 0.091229, 0.092707, 0.091689 | 0.089693 | 0.091689 | 0.092707 | 7.045e-07 |
| sort_map | 200000 | talma | 0.008597, 0.008382, 0.009183, 0.009394, 0.008667, 0.008495, 0.008212, 0.008167, 0.008518 | 0.008167 | 0.008518 | 0.009394 | 1.526e-07 |
| sort_map | 200000 | talma-parent | 0.008306, 0.008451, 0.009219, 0.008160, 0.008062, 0.009216, 0.008601, 0.008451, 0.008661 | 0.008062 | 0.008451 | 0.009219 | 1.524e-07 |
| sort_map | 200000 | c0 | 0.020548, 0.019864, 0.020469, 0.020738, 0.020396, 0.020609, 0.020581, 0.020471, 0.020520 | 0.019864 | 0.020520 | 0.020738 | 5.385e-08 |
| sort_map | 200000 | c2 | 0.013086, 0.013431, 0.013836, 0.013797, 0.013410, 0.013868, 0.013862, 0.013674, 0.013541 | 0.013086 | 0.013674 | 0.013868 | 6.351e-08 |
| sort_map | 200000 | clang | 0.012835, 0.012393, 0.012462, 0.012270, 0.012283, 0.012873, 0.012622, 0.012379, 0.012280 | 0.012270 | 0.012393 | 0.012873 | 4.900e-08 |
| sort_map | 200000 | rust | 0.007258, 0.007877, 0.007388, 0.007414, 0.007248, 0.007266, 0.007830, 0.007368, 0.007175 | 0.007175 | 0.007368 | 0.007877 | 5.779e-08 |
| sort_map | 800000 | talma | 0.038667, 0.038736, 0.037793, 0.038354, 0.038634, 0.038928, 0.035208, 0.035502, 0.035473 | 0.035208 | 0.038354 | 0.038928 | 2.264e-06 |
| sort_map | 800000 | talma-parent | 0.035465, 0.035069, 0.038722, 0.038891, 0.035635, 0.034769, 0.038489, 0.034779, 0.035903 | 0.034769 | 0.035635 | 0.038891 | 2.747e-06 |
| sort_map | 800000 | c0 | 0.086560, 0.088381, 0.087197, 0.090021, 0.090597, 0.089253, 0.089470, 0.088977, 0.086749 | 0.086560 | 0.088977 | 0.090597 | 1.881e-06 |
| sort_map | 800000 | c2 | 0.056474, 0.056770, 0.056555, 0.056569, 0.056600, 0.055897, 0.057179, 0.056997, 0.056415 | 0.055897 | 0.056569 | 0.057179 | 1.187e-07 |
| sort_map | 800000 | clang | 0.053168, 0.052732, 0.053091, 0.053286, 0.051529, 0.054486, 0.051969, 0.051914, 0.051586 | 0.051529 | 0.052732 | 0.054486 | 8.487e-07 |
| sort_map | 800000 | rust | 0.033473, 0.033762, 0.031472, 0.031120, 0.031181, 0.031482, 0.032194, 0.031656, 0.031570 | 0.031120 | 0.031570 | 0.033762 | 8.452e-07 |
| sort_map | 3200000 | talma | 0.208649, 0.212312, 0.202969, 0.228315, 0.178145, 0.224988, 0.204592, 0.196712, 0.216884 | 0.178145 | 0.208649 | 0.228315 | 2.061e-04 |
| sort_map | 3200000 | talma-parent | 0.185372, 0.197434, 0.231251, 0.183607, 0.197562, 0.203589, 0.180356, 0.237859, 0.184446 | 0.180356 | 0.197434 | 0.237859 | 3.940e-04 |
| sort_map | 3200000 | c0 | 0.424503, 0.416504, 0.429820, 0.417495, 0.418057, 0.413655, 0.403030, 0.405941, 0.406722 | 0.403030 | 0.416504 | 0.429820 | 6.927e-05 |
| sort_map | 3200000 | c2 | 0.254438, 0.264082, 0.255943, 0.256198, 0.256208, 0.255451, 0.256829, 0.254085, 0.258341 | 0.254085 | 0.256198 | 0.264082 | 7.956e-06 |
| sort_map | 3200000 | clang | 0.235483, 0.238728, 0.234739, 0.232756, 0.236178, 0.234207, 0.233392, 0.242004, 0.235245 | 0.232756 | 0.235245 | 0.242004 | 7.368e-06 |
| sort_map | 3200000 | rust | 0.167681, 0.158089, 0.157802, 0.157724, 0.157687, 0.160090, 0.166983, 0.167864, 0.172165 | 0.157687 | 0.160090 | 0.172165 | 2.900e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007237 | 0.007146 | -0.000091 | -1.26% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024148 | 0.024886 | 0.000738 | +3.06% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.098799 | 0.096936 | -0.001863 | -1.89% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001613 | 0.001634 | 0.000021 | +1.30% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003304 | 0.003274 | -0.000030 | -0.91% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010518 | 0.011057 | 0.000539 | +5.12% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003963 | 0.003912 | -0.000051 | -1.29% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013397 | 0.013462 | 0.000065 | +0.49% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051190 | 0.050904 | -0.000286 | -0.56% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005640 | 0.005641 | 0.000001 | +0.02% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020560 | 0.020034 | -0.000526 | -2.56% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081116 | 0.080840 | -0.000276 | -0.34% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008451 | 0.008518 | 0.000067 | +0.79% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.035635 | 0.038354 | 0.002719 | +7.63% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.197434 | 0.208649 | 0.011215 | +5.68% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.48x; 64000000->256000000: 3.90x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.00x; 4096->16384: 3.38x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.44x; 400000->1600000: 3.78x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.55x; 2000000->8000000: 4.04x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.50x; 800000->3200000: 5.44x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251504 | 251436 | 251760 | 251760 | 252068 | 252348 |
| dir_walk | 16384 | 22392 | 22392 | 22392 | 22396 | 22396 | 22400 |
| json_filter | 1600000 | 107236 | 107224 | 107792 | 107544 | 107548 | 108160 |
| expr_interp | 8000000 | 501500 | 501504 | 501756 | 501756 | 501760 | 502368 |
| sort_map | 3200000 | 26508 | 26508 | 27064 | 27060 | 26760 | 27304 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 55296 | 55288 | -8 |
| dir_walk | 321920 | 321912 | -8 | 82712 | 82704 | -8 |
| json_filter | 28712 | 28704 | -8 | 51168 | 55248 | 4080 |
| expr_interp | 23576 | 23568 | -8 | 50784 | 50776 | -8 |
| sort_map | 23592 | 23584 | -8 | 51072 | 51064 | -8 |

## Safe peers

Separate production safe-peer profile for the same five workloads and deterministic inputs: safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic Rust using `Vec`, slices, iterators, and standard collections with `#![forbid(unsafe_code)]`. C peers are unchanged and shared with the raw profile. The raw profile remains the compiler diagnostic; the safe profile is the product target.

## Safe peer conditions

| item | value |
|---|---|
| collections root | `collections/lib` |
| collections tree sha256 | `83d7735b80b09023ad25ab9a3985952d4ba08238f7fe2c13346d1832d5914530` |
| safe Talma include roots | `-I stdlib/lib -I collections/lib` |
| safe Rust flags | `-O` |
| safe output equality | raw stdout of talma-safe, rust-safe, talma, talma-parent, c0, c2, clang, and rust compared with `cmp` before timing (eight-way byte-equal) |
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

The parent tree contains all ten safe Talma and safe Rust sources, and none of those sources changed in this tier. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.039166 | 0.085104 | 0.091410 | 0.065902 | 0.43x | 0.59x | 0.46x | 0.40x | 1.16x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010665 | 0.012452 | 0.009819 | 0.009985 | 1.09x | 1.07x | 0.86x | 0.96x | 1.09x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.116927 | 0.053942 | 0.070241 | 0.044893 | 1.66x | 2.60x | 2.17x | 2.30x | 1.21x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.093719 | 0.097880 | 0.090856 | 0.090779 | 1.03x | 1.03x | 0.96x | 1.16x | 1.07x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.281421 | 0.262264 | 0.256198 | 0.235245 | 1.10x | 1.20x | 1.07x | 1.35x | 1.64x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.003474 | 0.003601 | 0.004592 | 1.604e-07 | 0.006173 | 0.006540 | 0.008639 | 5.097e-07 | 0.54x | 0.74x | 0.55x | 0.50x | 1.27x |
| 64000000 | 0.007632 | 0.007883 | 0.008534 | 8.801e-08 | 0.021009 | 0.023989 | 0.027467 | 4.171e-06 | 0.33x | 0.48x | 0.33x | 0.32x | 1.33x |
| 256000000 | 0.037148 | 0.039166 | 0.041432 | 2.122e-06 | 0.082597 | 0.085104 | 0.099004 | 2.158e-05 | 0.43x | 0.59x | 0.46x | 0.40x | 1.16x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001635 | 0.001668 | 0.001760 | 1.532e-09 | 0.001651 | 0.001800 | 0.002056 | 1.362e-08 | 1.04x | 1.03x | 0.93x | 1.02x | 1.02x |
| 4096 | 0.003398 | 0.003419 | 0.003751 | 1.239e-08 | 0.003320 | 0.003713 | 0.003934 | 4.071e-08 | 1.05x | 1.06x | 0.92x | 1.04x | 1.01x |
| 16384 | 0.010243 | 0.010665 | 0.011551 | 2.646e-07 | 0.011416 | 0.012452 | 0.014730 | 9.876e-07 | 1.09x | 1.07x | 0.86x | 0.96x | 1.09x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.007799 | 0.007923 | 0.008241 | 1.978e-08 | 0.004136 | 0.004150 | 0.004428 | 9.987e-09 | 1.54x | 2.23x | 1.91x | 2.03x | 1.18x |
| 400000 | 0.029328 | 0.029716 | 0.029902 | 4.000e-08 | 0.013722 | 0.013957 | 0.014980 | 1.416e-07 | 1.62x | 2.52x | 2.13x | 2.21x | 1.21x |
| 1600000 | 0.116639 | 0.116927 | 0.118858 | 4.545e-07 | 0.053547 | 0.053942 | 0.054190 | 4.833e-08 | 1.66x | 2.60x | 2.17x | 2.30x | 1.21x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.006193 | 0.006662 | 0.006752 | 5.463e-08 | 0.006501 | 0.006651 | 0.007408 | 8.161e-08 | 1.07x | 1.12x | 1.00x | 1.18x | 1.08x |
| 2000000 | 0.023433 | 0.023893 | 0.027180 | 1.193e-06 | 0.024000 | 0.024532 | 0.025184 | 1.471e-07 | 1.04x | 1.06x | 0.97x | 1.19x | 1.06x |
| 8000000 | 0.092838 | 0.093719 | 0.095691 | 1.146e-06 | 0.097022 | 0.097880 | 0.098654 | 2.054e-07 | 1.03x | 1.03x | 0.96x | 1.16x | 1.07x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.009480 | 0.010260 | 0.012227 | 8.669e-07 | 0.013330 | 0.013897 | 0.014087 | 5.058e-08 | 0.75x | 0.83x | 0.74x | 1.20x | 1.89x |
| 800000 | 0.044252 | 0.050042 | 0.053941 | 9.663e-06 | 0.056443 | 0.056976 | 0.058052 | 1.929e-07 | 0.88x | 0.95x | 0.88x | 1.30x | 1.80x |
| 3200000 | 0.248761 | 0.281421 | 0.313322 | 3.927e-04 | 0.259001 | 0.262264 | 0.275169 | 2.289e-05 | 1.10x | 1.20x | 1.07x | 1.35x | 1.64x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.004159, 0.003938, 0.004592, 0.003474, 0.004425, 0.003578, 0.003540, 0.003549, 0.003601 | 0.003474 | 0.003601 | 0.004592 | 1.604e-07 |
| literal_search | 16000000 | rust-safe | 0.006741, 0.006540, 0.006954, 0.007377, 0.006173, 0.006539, 0.006266, 0.006540, 0.008639 | 0.006173 | 0.006540 | 0.008639 | 5.097e-07 |
| literal_search | 64000000 | talma-safe | 0.007937, 0.007883, 0.007833, 0.007808, 0.008351, 0.008534, 0.007653, 0.007632, 0.008219 | 0.007632 | 0.007883 | 0.008534 | 8.801e-08 |
| literal_search | 64000000 | rust-safe | 0.025342, 0.021679, 0.021921, 0.021009, 0.027467, 0.025064, 0.022219, 0.023989, 0.025135 | 0.021009 | 0.023989 | 0.027467 | 4.171e-06 |
| literal_search | 256000000 | talma-safe | 0.041432, 0.039430, 0.037148, 0.037803, 0.038151, 0.040094, 0.040684, 0.037168, 0.039166 | 0.037148 | 0.039166 | 0.041432 | 2.122e-06 |
| literal_search | 256000000 | rust-safe | 0.099004, 0.084082, 0.086675, 0.084031, 0.086577, 0.085535, 0.085104, 0.083686, 0.082597 | 0.082597 | 0.085104 | 0.099004 | 2.158e-05 |
| dir_walk | 1024 | talma-safe | 0.001720, 0.001685, 0.001659, 0.001668, 0.001643, 0.001646, 0.001760, 0.001705, 0.001635 | 0.001635 | 0.001668 | 0.001760 | 1.532e-09 |
| dir_walk | 1024 | rust-safe | 0.001837, 0.001836, 0.002012, 0.001800, 0.001791, 0.001785, 0.001780, 0.002056, 0.001651 | 0.001651 | 0.001800 | 0.002056 | 1.362e-08 |
| dir_walk | 4096 | talma-safe | 0.003409, 0.003412, 0.003401, 0.003431, 0.003398, 0.003751, 0.003565, 0.003421, 0.003419 | 0.003398 | 0.003419 | 0.003751 | 1.239e-08 |
| dir_walk | 4096 | rust-safe | 0.003572, 0.003808, 0.003789, 0.003934, 0.003537, 0.003320, 0.003340, 0.003713, 0.003769 | 0.003320 | 0.003713 | 0.003934 | 4.071e-08 |
| dir_walk | 16384 | talma-safe | 0.010665, 0.010347, 0.011551, 0.010243, 0.010302, 0.011525, 0.011438, 0.010493, 0.010704 | 0.010243 | 0.010665 | 0.011551 | 2.646e-07 |
| dir_walk | 16384 | rust-safe | 0.012452, 0.011575, 0.011429, 0.014730, 0.012653, 0.011761, 0.012568, 0.013004, 0.011416 | 0.011416 | 0.012452 | 0.014730 | 9.876e-07 |
| json_filter | 100000 | talma-safe | 0.007799, 0.007975, 0.007976, 0.008241, 0.007845, 0.007923, 0.007819, 0.007834, 0.008114 | 0.007799 | 0.007923 | 0.008241 | 1.978e-08 |
| json_filter | 100000 | rust-safe | 0.004141, 0.004150, 0.004137, 0.004150, 0.004136, 0.004170, 0.004150, 0.004428, 0.004334 | 0.004136 | 0.004150 | 0.004428 | 9.987e-09 |
| json_filter | 400000 | talma-safe | 0.029883, 0.029716, 0.029543, 0.029328, 0.029813, 0.029902, 0.029370, 0.029737, 0.029549 | 0.029328 | 0.029716 | 0.029902 | 4.000e-08 |
| json_filter | 400000 | rust-safe | 0.013768, 0.013957, 0.014187, 0.014980, 0.014215, 0.013775, 0.013722, 0.013767, 0.014162 | 0.013722 | 0.013957 | 0.014980 | 1.416e-07 |
| json_filter | 1600000 | talma-safe | 0.117126, 0.116639, 0.116924, 0.117948, 0.118858, 0.116747, 0.116845, 0.116927, 0.117210 | 0.116639 | 0.116927 | 0.118858 | 4.545e-07 |
| json_filter | 1600000 | rust-safe | 0.053942, 0.054089, 0.053547, 0.053606, 0.053768, 0.053927, 0.054052, 0.054154, 0.054190 | 0.053547 | 0.053942 | 0.054190 | 4.833e-08 |
| expr_interp | 500000 | talma-safe | 0.006726, 0.006193, 0.006194, 0.006662, 0.006752, 0.006749, 0.006690, 0.006251, 0.006428 | 0.006193 | 0.006662 | 0.006752 | 5.463e-08 |
| expr_interp | 500000 | rust-safe | 0.006532, 0.006501, 0.006808, 0.006849, 0.007408, 0.006651, 0.006510, 0.006510, 0.006982 | 0.006501 | 0.006651 | 0.007408 | 8.161e-08 |
| expr_interp | 2000000 | talma-safe | 0.024530, 0.023984, 0.023893, 0.023949, 0.023661, 0.023433, 0.023508, 0.023767, 0.027180 | 0.023433 | 0.023893 | 0.027180 | 1.193e-06 |
| expr_interp | 2000000 | rust-safe | 0.024801, 0.024112, 0.024799, 0.024229, 0.024483, 0.024996, 0.025184, 0.024000, 0.024532 | 0.024000 | 0.024532 | 0.025184 | 1.471e-07 |
| expr_interp | 8000000 | talma-safe | 0.095691, 0.093719, 0.093126, 0.095568, 0.095217, 0.093465, 0.093431, 0.095108, 0.092838 | 0.092838 | 0.093719 | 0.095691 | 1.146e-06 |
| expr_interp | 8000000 | rust-safe | 0.098166, 0.097737, 0.098455, 0.097022, 0.097802, 0.097886, 0.097592, 0.098654, 0.097880 | 0.097022 | 0.097880 | 0.098654 | 2.054e-07 |
| sort_map | 200000 | talma-safe | 0.010135, 0.012227, 0.009498, 0.011858, 0.011145, 0.009480, 0.010107, 0.010260, 0.011100 | 0.009480 | 0.010260 | 0.012227 | 8.669e-07 |
| sort_map | 200000 | rust-safe | 0.013977, 0.013841, 0.014087, 0.013901, 0.013897, 0.013569, 0.013330, 0.013921, 0.013622 | 0.013330 | 0.013897 | 0.014087 | 5.058e-08 |
| sort_map | 800000 | talma-safe | 0.053941, 0.045404, 0.044428, 0.050714, 0.050169, 0.050042, 0.048739, 0.050310, 0.044252 | 0.044252 | 0.050042 | 0.053941 | 9.663e-06 |
| sort_map | 800000 | rust-safe | 0.056443, 0.056976, 0.056895, 0.056964, 0.058052, 0.057279, 0.057566, 0.057002, 0.056845 | 0.056443 | 0.056976 | 0.058052 | 1.929e-07 |
| sort_map | 3200000 | talma-safe | 0.254643, 0.248761, 0.278086, 0.293720, 0.280031, 0.313322, 0.304428, 0.281421, 0.288523 | 0.248761 | 0.281421 | 0.313322 | 3.927e-04 |
| sort_map | 3200000 | rust-safe | 0.264080, 0.262264, 0.261594, 0.261021, 0.260470, 0.275169, 0.268938, 0.259001, 0.262663 | 0.259001 | 0.262264 | 0.275169 | 2.289e-05 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 268564 | 252372 | 251760 | 251760 | 252068 | 251504 | 252348 |
| dir_walk | 16384 | 22400 | 22404 | 22392 | 22396 | 22396 | 22392 | 22400 |
| json_filter | 1600000 | 107288 | 108068 | 107792 | 107544 | 107548 | 107236 | 108160 |
| expr_interp | 8000000 | 501452 | 502060 | 501756 | 501756 | 501760 | 501500 | 502368 |
| sort_map | 3200000 | 26516 | 27344 | 27064 | 27060 | 26760 | 26508 | 27304 |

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

## compiler-lifetime tier record

Tier `compiler-lifetime` is a compiler/source tier on parent `tier/waist-bulk-specialize` at commit `e51451dbe0493575f5468f22ed8ca21fa08426b5`. It changes `current/lib/cmp/lexer.talma`, `current/lib/cmp/parser.talma`, and `current/frozen.clif`; `current/src/compiler.talma`, `cmp/bounds.talma`, `cmp/rc.talma`, `cmp/emit.talma`, `cmp/base.talma`, `assembler/**`, `stdlib/**`, `collections/**`, and `benchmarks/workloads/**` are unchanged. The lexer replaces its transient immutable state tuple and returned `(state, token)` pairs with one single-owner mutable 40-byte state cell per `tokenize`: `lsMake` allocates with `malloc 40` and stores `(src, len, 0, 1, 1)` at byte offsets 0, 8, 16, 24, 32; `lsAdvance` updates the same cell in place; `lsSkipTrivia`, `lsSkipLineComment`, and every token-producing function mutate that cell and return only the Token handle; `tokenize` frees the cell once after `tokenizeGo` returns on the normal path. The parser replaces `pp`/`ppNext`/`ppNode` and `(next, node)` pairs with one single-owner mutable 8-byte cursor cell per `parseUnit`: `parseUnit` allocates `malloc 8`, initializes index 0, and frees once after `parseUnitGo`; `parseExpr`, `parseList`, `parseByteList`, and their Go loops read and advance the cursor cell and return Surface nodes only. Public `tokenize` and `parseUnit` signatures are unchanged. Trap arms call `lexDie` (noreturn) and require no phase-cell drop per the trap-path ownership policy; `lsAdvanceNoop` is removed. Token cells owned by the token list, Surface nodes owned by the parse result, TString buffer state/backing, source buffers, and the `tokAt` borrow/inc contract are unchanged. The tier adds no primitive, intrinsic, tag, type, compiler pass, or per-call-site special case. Destination is source in `cmp/lexer` and `cmp/parser`; the general destination for a compiler-owned form remains the typed core-IR ownership/borrow analysis pass between elaboration and RC/drop insertion consumed before `cmp/emit`, which this tier does not touch. Boundary covers single-owner threaded state/cursor tuples and `(state-or-cursor, result)` pairs that are not stored in a Token, Surface, Term, Type, list, buffer, or other retained structure; candidates 2 through 7 remain recorded follow-up with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,534,444 bytes, sha256 `95844f67a9bf7df3fff2e42c483204117a306c71e3222489e7dc8f7c57f2b79e`). Parent compiler built from parent seed 2,535,248 bytes sha256 `c03eb7b5630392590bceab3236c73030d77e4121c14b89f04c5d5f97af1003b1` emits `current/frozen.clif`; child compiler built from the new seed emits the same seed in two runs (clif_B and clif_C). Seven engine rows pass `delta * 1000 <= parent` (+0.10%) with negative deltas and equal parent/child output hashes: controlled-input self-compile 4,541,778,472 to 4,098,493,563 (-443,284,909, -9.7602%), single M=250 69,137,268 to 63,262,120 (-5,875,148, -8.4978%), M=500 142,952,944 to 131,663,919 (-11,289,025, -7.8970%), M=1000 303,712,145 to 281,612,133 (-22,100,012, -7.2766%), modules K=10 62,024,674 to 55,690,627 (-6,334,047, -10.2121%), K=20 130,930,325 to 118,624,495 (-12,305,830, -9.3988%), K=40 278,955,078 to 254,718,532 (-24,236,546, -8.6883%); controlled-input output equals the child seed. The recorded compiler section above was regenerated on a quiet host with `bash benchmarks/compiler/run.sh --seed current/frozen.clif --src current/src/compiler.talma --lib current/lib --parent-seed /tmp/talma-cl-lifetime/parent/current/frozen.clif --parent-src /tmp/talma-cl-lifetime/parent/current/src/compiler.talma --parent-lib /tmp/talma-cl-lifetime/parent/current/lib --out BENCHMARKS.md`; `--check` passed with and without the parent inputs.

The regenerated compiler section records the cost table below. Per-tier growth is +0.15% source and -0.03% CLIF over parent, inside the 10% per-tier review trigger, and cumulative growth over baseline `e51451d` is +0.15% source and -0.03% CLIF, inside the 20% cumulative review trigger, so no approval decision under `/home/hakim/Projects/talma-compiler-cost-review-2027-01-01.md` is triggered. Compile rate child is 4.3962 MB/s source (1,161,783 bytes / 0.264271 s) and 9.5903 MB/s CLIF (2,534,444 bytes / 0.264271 s); parent is 3.7949 MB/s source and 8.2938 MB/s CLIF (1,160,006 and 2,535,248 bytes / 0.305679 s). Cumulative deltas against #114 (`946,927` source, `1,951,735` CLIF, `414,631` `.text`, `0.219891` s wall, `161,332` KiB RSS; `/home/hakim/Projects/talma-compiler-cost-review-2027-01-01.md`) are +214,856 source (+22.69%), +582,709 CLIF (+29.86%), +136,952 `.text` (+33.03%), +0.044380 s wall (+20.18%), -19,112 KiB RSS (-11.85%); against #110 (`879,850`, `1,759,195`, `369,111`, `0.197644`, `147,060`) are +281,933 source (+32.04%), +775,249 CLIF (+44.07%), +182,472 `.text` (+49.44%), +0.066627 s wall (+33.71%), -4,840 KiB RSS (-3.29%).

| metric | parent | child | delta | relative |
|---|---:|---:|---:|---:|
| compiler `.text` bytes | 552,399 | 551,583 | -816 | -0.15% |
| own-source compiler source bytes | 1,160,006 | 1,161,783 | +1,777 | +0.15% |
| own-source CLIF bytes | 2,535,248 | 2,534,444 | -804 | -0.03% |
| self-compile median wall time (s) | 0.305679 | 0.264271 | -0.041408 | -13.55% |
| self-compile peak RSS (KiB) | 205,620 | 142,220 | -63,400 | -30.83% |
| self-compile malloc | 4,557,976 | 3,075,259 | -1,482,717 | -32.53% |
| self-compile free | 48,765 | 48,811 | +46 | +0.09% |
| self-compile live | 4,509,211 | 3,026,448 | -1,482,763 | -32.88% |
| self-compile requested bytes | 162,857,816 | 111,304,840 | -51,552,976 | -31.66% |

Parent/child lifetime evidence under the recorded scratch interposer (parent and child compilers on the same child source `current/src/compiler.talma` with `-I current/lib`; fixed probe `k14_select_probe.talma`; caps recorded in `docs/PROFILE_COMPILER_LIFETIME.md`): self-compile live blocks 4,513,960 and live requested bytes 146,495,048 for parent versus 3,026,448 blocks and 94,785,880 bytes for child, with parent candidate-1 attribution bucket 1,487,512 blocks / 51,709,168 bytes and child 0; fixed probe live blocks 26,888 and live requested bytes 838,864 for parent versus 19,440 blocks and 598,616 bytes for child (reduction 7,448 blocks / 240,248 bytes, exactly the candidate-1 bucket; both outputs 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`). Multi-compile N=6 with the updated driver (sha256 `187a1698f1c5a6dbafbba40a808dcd573f9be4e4d3f97f1d4b097b3f8fe7862d`) at the fixed 33-character root records positive per-cycle growth 26,887 blocks / 838,832 bytes for parent versus 19,439 blocks / 598,584 bytes for child, a reduction of 7,448 blocks / 240,248 bytes; every cycle output equals direct compile, cycle 6 live is 136,078 blocks / 4,288,504 bytes child versus 188,214 / 5,970,240 parent, run-to-run stable fields are identical, and child live blocks/bytes and peaks still rise every cycle, so T-C3 remains `not met`. Valgrind `--leak-check=no --error-exitcode=99` reports exit 0 and `ERROR SUMMARY: 0 errors from 0 contexts` for child fixed-probe compile and child driver two cycles. Valgrind `--leak-check=full --show-leak-kinds=all` summaries report parent fixed probe in use at exit 838,864 bytes / 26,888 blocks, definitely lost 488,200 bytes / 18,015 blocks, indirectly lost 350,664 bytes / 8,873 blocks; child fixed probe in use at exit 598,616 bytes / 19,440 blocks, definitely lost 302,712 bytes / 11,936 blocks, indirectly lost 295,904 bytes / 7,504 blocks; child driver two cycles in use at exit 1,795,752 bytes / 58,317 blocks, definitely lost 908,040 bytes / 35,805 blocks, indirectly lost 887,712 bytes / 22,512 blocks. Valgrind changes execution and timing; candidates 2 through 7 remain retained, trap paths are outside leak closure, and no whole-compiler leak-cleanliness claim is made. No source or seed for candidates 2 through 7 changed. `benchmarks/workloads/run.sh --check` passed with five-workload raw/safe outputs byte-equal at all three sizes; runtime sources and workload CLIF are unchanged, so the `## Workloads` section remains the last measured parent-tier workload record and no workload timing rows were regenerated. The `compiler-lifetime` suite adds 6 positive and 6 fire-on-fault arms in `tests/fixtures/compiler-lifetime/` covering lexical/parser positive output and parent/child CLIF equality, parent/child error diagnostic position parity, fixed-probe parent/child interposer counts and output equality, one-versus-two-cycle multi-compile growth and direct-compile output equality, Valgrind invalid-access probe and driver arms, removed lexer state free, removed parser cursor free, `lsAdvance` reallocation regression, double free, stale reference after free, and wrong decimal lexer value; every behavioral mutant compiles, assembles, links, runs where runtime is expected, and fails its observed expectation. Full local gate counts are 913 positive / 592 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 723/205, strings-model 6/3). F049 and F070 remain `carried`; T-C3 remains `not met`; no target is marked `met`. CI cost and F072 reopen-trigger status: PR #123 CI run `53176626482` `check` job ran 17:55:54Z to 18:14:29Z = 1,115 s (18m35s) against `timeout-minutes: 20` (1,200 s), 92.9% of timeout with 85 s (1m25s) margin, crossing the F072 14m00s warning reference and the 16-minute 80% ceiling; baseline post-merge main CI at `e51451d` run `53080381574` `check` job ran 03:10:27Z to 03:20:38Z = 611 s (10m11s), run duration 10m14s. Step breakdown: external `Install Valgrind for retained legacy arms` 444 s (7m24s) versus 12 s baseline (+432 s of the +504 s job increase); `Behavioral gate` 473 s versus 427 s (+46 s, consistent with bounded local `tests/check.sh` growth of +9-16 s on the slower CI runner and the new `compiler-lifetime` arms); `Assembler gate` 132 s versus 115 s (+17 s); `Build assembler` 45 s versus 38 s (+7 s); rust toolchain 9 s versus 8 s (+1 s); remaining steps differ by about 1 s. `platform-arm64` ran 157 s (2m37s) against the 15-minute timeout (17.4%, 743 s / 12m23s margin). Reopen-trigger status: triggered by the external Valgrind-install step, 80% ceiling crossed, not a code-gate regression, no CI timeout or configuration change. Recorded PR run `53176626482` is for head `2fda2600133ab24368787735b7c7e1709be3d504` (check 1,115 s, 18m35s; platform-arm64 157 s, 2m37s). Normal rerun run `53180346308` at follow-up head `af56cf044cbaf592014ad1962aee7d81b510d9bb` passed `check` in 562 s (9m22s, 18:26:02Z to 18:35:24Z) and `platform-arm64` in 152 s (2m32s, 18:26:04Z to 18:28:36Z), run duration 9m26s, below the 14m00s warning reference and 16-minute 80% ceiling. Falsifier: a repeat at the recorded conditions showing fixed-point divergence, parent/child output or CLIF inequality, an engine row over `delta * 1000 <= parent`, a fixed-probe or per-cycle live reduction differing from the candidate-1 bucket, a leak or semantic fire-on-fault mutant accepted, or Valgrind invalid access in the child.

## compiler-lifetime-emit tier record

Tier `compiler-lifetime-emit` is a compiler/source tier on parent `tier/compiler-lifetime` at commit `c82bffa1a51b6bb2e678eedb80224c63c3fddab8`. It changes `current/lib/cmp/emit.talma` and `current/src/compiler.talma` in the compiler source map, updates `tests/fixtures/current/multi_compile_driver.talma` for the matching root `cwRelease` call, and emits `current/frozen.clif`. It replaces the emitter code-writer thread tuples with one single-owner mutable 32-byte state cell allocated by `cwMake` (`malloc 32`, fields `nv`/`nb`/`conv`/`buf` at byte offsets 0, 8, 16, 24), mutated in place by `cwWithBuf`/`cwReset`/`cwFreshV`/`cwFreshB`, read with `loadI64` by `cwNv`/`cwNb`/`cwConv`/`cwBuf`, and released once on the normal root completion path by exported `cwRelease` after `mlFreeOutputBuffer` in `current/src/compiler.talma` and `tests/fixtures/current/multi_compile_driver.talma`. Public `cwMake`/`cwWithBuf`/`cwBuf`/`emitProgram`/`emitTargetMarker` signatures are unchanged; the output buffer state and backing remain owned and released by `mlFreeOutputBuffer`. This is an honest candidate-2 subset: only the code-writer thread state tuples are covered; the `(cw, n)` result pairs still returned by `cwFreshV`/`cwFreshB`, per-node emit result pairs (`emitValue`, `emitTail`, `cwiIconst`, `cwiBinop`, `cwiUnop`, `cwiIcmp`, `cwiLoadOff`, `cwiStoreOff`, `cwiCoerceFromI64`, `emitTVarValue`, `emitCallArgs`, `emitCallArgsGo`, `emitCallValueGeneric`, `emitValueList`, `cwiSelect`, `cwc*`, remaining emit pair sites), `emitCtx`/`feenv`/`eenv`, `collectRefs` pairs, `allocParamVids` buffers, `nameref` tuples, Token/Surface/Term/Type ADT cells, and candidates 3 through 7 remain follow-up with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`. No new primitive, intrinsic, tag, type, compiler pass, core-IR change, or per-call-site special case is added; destination is source in `cmp/emit` with the general destination recorded as typed core-IR ownership/borrow analysis above `cmp/emit`. Trap paths are noreturn and require no cw drop.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,533,926 bytes, sha256 `71797d8cf33b4acd350c8480c33e64e9b45ad0b6b9a82668441f3ae57f05615e`). Parent seed 2,534,444 bytes sha256 `95844f67a9bf7df3fff2e42c483204117a306c71e3222489e7dc8f7c57f2b79e`; child source `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`, `current/lib/cmp/emit.talma` sha256 `ccb1de039e757091d63620e84114d58b9242ff0e3683b59b4390293a50a7609a`. Parent and child emitted identical CLIF for the fixed probe and all five workloads, and for `tests/fixtures/emit-lifetime/emit_positive.talma` (9,266 bytes sha256 `a456f58bf1467deffcdf603c3fe9cda7c5959e3d6f7dd2b3c8c694b28a446ac9`; stdout `emit lifetime ok\n`, exit 0). Seven engine rows pass `delta * 1000 <= parent` with negative deltas and equal output hashes: controlled-input self-compile 4,096,926,793 -> 3,799,186,837 (-297,739,956, -7.2674%), single M=250 63,262,120 -> 58,807,197 (-4,454,923, -7.0420%), M=500 131,663,919 -> 121,956,631 (-9,707,288, -7.3728%), M=1000 281,612,133 -> 258,027,265 (-23,584,868, -8.3749%), modules K=10 55,690,627 -> 51,188,259 (-4,502,368, -8.0846%), K=20 118,624,495 -> 108,816,872 (-9,807,623, -8.2678%), K=40 254,718,532 -> 230,927,819 (-23,790,713, -9.3400%); controlled-input output equals the child seed.

Compiler cost (parent `compiler-lifetime` on parent source vs child `compiler-lifetime-emit`; `#114` = 946,927 source / 1,951,735 CLIF / 414,631 `.text` / 0.219891 s / 161,332 KiB, `#110` = 879,850 / 1,759,195 / 369,111 / 0.197644 / 147,060, `e51451d` = 1,160,006 / 2,535,248 / 552,399 / 0.289794 / 206,792):

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall (s) | 0.280901 | 0.271987 | -0.008914 | -3.17% |
| peak RSS (KiB) | 141,492 | 93,100 | -48,392 | -34.20% |
| own-source source bytes | 1,161,783 | 1,162,860 | +1,077 | +0.09% |
| own-source CLIF bytes | 2,534,444 | 2,533,926 | -518 | -0.02% |
| compiler `.text` bytes | 551,583 | 551,119 | -464 | -0.08% |
| source compile rate (bytes/s) | 4,135,916 | 4,275,425 | +139,509 | +3.37% |
| CLIF compile rate (bytes/s) | 9,022,552 | 9,316,350 | +293,798 | +3.26% |

Cumulative deltas child vs `#114` / `#110` / `e51451d`: source +22.80% / +32.17% / +0.25%; CLIF +29.83% / +44.04% / -0.05%; `.text` +32.92% / +49.31% / -0.23%; wall +23.69% / +37.61% / -6.14%; peak RSS -42.29% / -36.69% / -54.98%. Per-tier source +0.09% and CLIF -0.02% growth and `e51451d`-relative source +0.25% and CLIF -0.05% growth stay inside the 10% per-tier and 20% cumulative cost-review triggers; no approval decision is triggered. Compile rates are derived from own-source source/CLIF bytes and median wall (parent source 1,161,783 / 0.280901 = 4,135,916 bytes/s and 2,534,444 / 0.280901 = 9,022,552 bytes/s; child rates are 1,162,860 / 0.271987 = 4,275,425 and 2,533,926 / 0.271987 = 9,316,350).

Parent/child lifetime evidence under the recorded prep interposer (`b83f5c70...`), caps, normalized compiler path, and relative `-I current/lib` paths (full tables in `docs/PROFILE_COMPILER_LIFETIME.md`): fresh parent-on-child-source self-compile live 3,027,859 blocks / 94,826,504 bytes -> child 1,991,753 blocks / 61,671,112 bytes (delta -1,036,106 blocks / -33,155,392 bytes; parent cw attribution bucket `cwWithBuf` 973,264 / 31,144,448, `cwReset` 1,903 / 60,896, `cwMake` 1 / 32, `cwFreshV` inner half 50,111 / 1,603,552, `cwFreshB` inner half 10,827 / 346,464 = 1,036,106 / 33,155,392; child residual cw result pairs 60,938 / 975,008 and remaining emit residual 254,806 / 4,667,936; parent emit module total 1,351,850 / 38,798,336; child emit module total 315,744 / 5,642,944). Fixed probe: parent live 19,440 blocks / 598,616 bytes -> child 12,880 / 388,696 (delta -6,560 / -209,920, exactly the cw subset; parent cw bucket `cwWithBuf` 6,025 / 192,800, `cwReset` 29 / 928, `cwMake` 1 / 32, `cwFreshV` inner 422 / 13,504, `cwFreshB` inner 83 / 2,656; both output 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`). Multi-compile N=6 driver sources: parent 4,043 bytes sha256 `187a1698f1c5a6dbafbba40a808dcd573f9be4e4d3f97f1d4b097b3f8fe7862d` (CLIF 2,534,705 bytes sha256 `73e10142d5b2a1ff365a395176268d5234d5c3c1074b5374e1b3294e83d89c32`) and child 4,129 bytes sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` (CLIF 2,534,185 bytes sha256 `8f99cca4dcfb81caa983c1e2c58877724b84c0a1e997d53c4b68280750aa8055`); per-cycle growth drops from 19,439 blocks / 598,584 bytes to 12,879 / 388,664 (delta -6,560 / -209,920), every cycle output equals direct compile, two runs identical on allocation/output fields, and child live blocks/bytes and peaks still rise every cycle, so T-C3 remains `not met`. Valgrind `--leak-check=no --error-exitcode=99` reports exit 0 and `ERROR SUMMARY: 0 errors from 0 contexts` for child fixed probe and child driver two cycles; `--leak-check=full --show-leak-kinds=all` summaries report parent fixed probe in use 598,616 bytes / 19,440 blocks, definitely lost 302,712 / 11,936, indirectly lost 295,904 / 7,504; child fixed probe in use 388,696 / 12,880, definitely lost 122,328 / 6,299, indirectly lost 266,368 / 6,581; child driver two cycles in use 1,165,992 / 38,637, definitely lost 366,888 / 18,894, indirectly lost 799,104 / 19,743; definite+indirect reduction parent->child fixed probe is 209,920 bytes / 6,560 blocks; remaining candidates 2b through 7 stay retained, trap paths are outside leak closure, and no whole-compiler leak-cleanliness claim is made. `benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal output at all three sizes; runtime sources and workload CLIF are unchanged, so `## Workloads` remains the last measured parent-tier workload record. `emit-lifetime` suite adds 6 positive and 5 fire-on-fault arms (`tests/fixtures/emit-lifetime/`) covering positive emitter fixture parent/child CLIF and output, error diagnostic parity, fixed-probe interposer counts, parent/child-driver multi-compile one/two-cycle growth, Valgrind invalid-access probe and driver, no-free leak, `cwWithBuf` reallocation regression, duplicated `cwRelease` invalid free, stale use after free, and wrong `cwFreshV` counter stride CLIF; `compiler-lifetime` keeps 6 positive and 6 fire-on-fault arms with updated current-child exact counts. Full local gate counts are 919 positive / 597 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 729/210, strings-model 6/3); local gate wall 220 s. F049 and F070 remain `carried`; T-C3 remains `not met`; no target is marked `met`. CI cost note: prior normal PR `check` runs at `compiler-lifetime` were 9m22s-9m41s (562-581 s) against the 14m00s warning reference and 16m00s 80% ceiling; expected growth from the bounded new suite is +10-30 s local and +30-60 s CI, keeping `check` below 14m00s, and no new CI job, timeout, or timing assertion is added. Falsifier: fixed-point divergence, parent/child output or CLIF difference, any engine row over `delta * 1000 <= parent`, fixed-probe or per-cycle live reduction differing from the cw thread subset, Valgrind invalid access in the child, or a fire-on-fault mutant accepted.

## compiler-lifetime-emit-pairs tier record

Tier `compiler-lifetime-emit-pairs` is a compiler/source tier on parent `tier/compiler-lifetime-emit` at commit `f6644dbfae1ed2b68f22949d4f004eed15729d74`. It changes `current/lib/cmp/emit.talma` and emits `current/frozen.clif`; `current/src/compiler.talma` and `tests/fixtures/current/multi_compile_driver.talma` stay byte-identical. It collapses the transient returned `(cw, result)` and `(mutable-handle, result)` pairs in the emitter writer/counter/accumulator chain to scalar or void returns: `cwFreshV`/`cwFreshB` mutate the existing cw cell and return the fresh id; writer primitives return the produced vid/buf/handle or void; `collectRefs`/`collectRefsArgs`/`collectRefsCases` mutate the stable `fns`/`data` list handles in place and return 0; `collectParamSigs`/`collectParamSigsGo` mutate the `paramSigs` list and return the `feenv` head; `emitFunction` allocates `rawBuf`/`widBuf` and passes them to `allocParamVids`, which returns `envFull` directly without the nested pair; trap arms preserve `cwcTrap` emission and return 0. `defnTakesClosureByNameGo` reads `getField de 0`/`getField de 1` directly so the assembler bounded inliner (256-site cap) keeps its previous hot accessor inlining set after `cwFreshV`/`cwFreshB` became inline-eligible; without that change the engine gate failed on five rows and all seven rows now pass with negative deltas. Without-adjustment counterfactual warrant (measured on the pre-adjustment source/seed before the `defnTakesClosureByNameGo` edit; parent binary `a8ee2998...`, pre-adjustment seed sha256 `f59d6423...`): controlled-input self-compile parent 3,754,579,048 -> child 3,817,145,742, delta +62,566,694 Ir (+1.6664%, FAIL); single M=250 58,807,197 -> 58,494,700, -312,497 (-0.5314%, pass); single M=500 121,956,631 -> 122,533,320, +576,689 (+0.4729%, FAIL); single M=1000 258,027,265 -> 263,757,281, +5,730,016 (+2.2207%, FAIL); modules K=10 per=25 51,188,259 -> 50,863,250, -325,009 (-0.6349%, pass); modules K=20 per=25 108,816,872 -> 109,367,339, +550,467 (+0.5059%, FAIL); modules K=40 per=25 230,927,819 -> 236,604,704, +5,676,885 (+2.4583%, FAIL). Thus the two smaller rows passed and the other five rows failed the +0.10% allowance (`delta * 1000 <= parent`). The exact adjustment made was limited to `defnTakesClosureByNameGo` reading `(getField de 0)` and `(getField de 1)` directly in place of the synthesized accessors `(defnEntryNp de)` and `(defnEntryNl de)`; the accessors themselves and all other emitter code are unchanged. Public `cwMake`/`cwWithBuf`/`cwBuf`/`cwRelease`/`emitProgram`/`emitTargetMarker` signatures, cw cell layout, and root release order are unchanged; no new primitive, intrinsic, tag, type, compiler pass, core-IR change, recognizer, or per-call-site ownership special case is added. Destination is source in `cmp/emit`; the general destination remains typed core-IR ownership/borrow analysis above `cmp/emit`. Boundary: retained `nameref` list elements, `eenvExtend`/`feenvExtend`/`emitCtx` cells, transient array buffers (including the moved `rawBuf`/`widBuf`), tiny lookup pairs (`feenvLookup`, `recoverIndirectCallSig`, `feenvNameSig`), structural analysis tuples, the 4-tuple `k49aEmitFastRoot`, and Token/Surface/Term/Type ADT cells stay unchanged and are recorded follow-up with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,505,962 bytes, sha256 `4b01aa50ac8920f0978c500fdc7044881bd963b86d63d158fed309d521d6cf93`). Parent seed 2,533,926 bytes sha256 `71797d8cf33b4acd350c8480c33e64e9b45ad0b6b9a82668441f3ae57f05615e`; child source `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`; child `current/lib/cmp/emit.talma` sha256 `6d855fe71d3e97870d1114e2e6883f760f994617459aa55da7809815e09e1ef9`. Parent and child emitted identical CLIF for the fixed probe (16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`), `tests/fixtures/emit-lifetime/emit_pair_positive.talma` (14,547 bytes sha256 `fa37933df04fb0f62a66fe1ebbb56d9917287479954469825a4095a5052e9d40`; stdout `emit pair ok\n`, exit 0), `tests/fixtures/emit-lifetime/emit_positive.talma`, and all five workloads. Seven engine rows pass `delta * 1000 <= parent` with negative deltas and equal output hashes: controlled-input self-compile 3,754,515,607 -> 3,710,143,226 (-44,372,381, -1.1818%), single M=250 58,807,197 -> 57,883,726 (-923,471, -1.5703%), M=500 121,956,631 -> 120,187,596 (-1,769,035, -1.4505%), M=1000 258,027,265 -> 254,567,057 (-3,460,208, -1.3410%), modules K=10 51,188,259 -> 50,252,276 (-935,983, -1.8285%), K=20 108,816,872 -> 107,021,615 (-1,795,257, -1.6498%), K=40 230,927,819 -> 227,414,480 (-3,513,339, -1.5214%); controlled-input output equals the child seed.

Compiler cost (parent `compiler-lifetime-emit` on the same child source vs child `compiler-lifetime-emit-pairs`; `#114` = 946,927 source / 1,951,735 CLIF / 414,631 `.text` / 0.219891 s / 161,332 KiB, `#110` = 879,850 / 1,759,195 / 369,111 / 0.197644 / 147,060, `e51451d` = 1,160,006 / 2,535,248 / 552,399 / 0.289794 / 206,792):

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall (s) | 0.231015 | 0.229397 | -0.001618 | -0.70% |
| controlled-input self-compile median wall (s) | 0.228969 | 0.229397 | +0.000428 | +0.19% |
| peak RSS (KiB) | 93,024 | 84,560 | -8,464 | -9.10% |
| own-source source bytes | 1,162,860 | 1,159,079 | -3,781 | -0.33% |
| own-source CLIF bytes | 2,533,926 | 2,505,962 | -27,964 | -1.10% |
| compiler `.text` bytes | 551,119 | 550,031 | -1,088 | -0.20% |
| source compile rate (bytes/s) | 5,033,699 | 5,052,721 | +19,022 | +0.38% |
| CLIF compile rate (bytes/s) | 10,968,664 | 10,924,127 | -44,537 | -0.41% |

Cumulative deltas child vs `#114` / `#110` / `e51451d`: source +22.40% / +31.74% / -0.08%; CLIF +28.40% / +42.45% / -1.16%; `.text` +32.66% / +49.02% / -0.43%; wall +4.32% / +16.07% / -20.84%; peak RSS -47.59% / -42.50% / -59.11%. Per-tier source -0.33% and CLIF -1.10% growth and `e51451d`-relative source -0.08% and CLIF -1.16% growth stay inside the 10% per-tier and 20% cumulative cost-review triggers; no approval decision is triggered. Compile rates are derived from own-source source/CLIF bytes and median wall (parent 1,162,860 / 0.231015 = 5,033,699 bytes/s and 2,533,926 / 0.231015 = 10,968,664 bytes/s; child 1,159,079 / 0.229397 = 5,052,721 and 2,505,962 / 0.229397 = 10,924,127).

Parent/child lifetime evidence under the recorded prep interposer (`b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`), `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`, one normalized compiler path (`/tmp/talma-epl/normalized/compiler`), relative `-I current/lib` paths, and two runs per side (full tables in `docs/PROFILE_COMPILER_LIFETIME.md`): fresh parent-on-child-source self-compile live 1,964,011 blocks / 60,867,344 bytes (malloc 2,012,833, free 48,822, peak RSS 320,992 KiB run1 / 321,520 KiB run2, wall 0.392307 s / 0.387441 s) -> child 1,702,429 blocks / 56,682,032 bytes (malloc 1,751,251, free 48,822, peak RSS 314,536 KiB / 315,144 KiB, wall 0.363733 s / 0.356263 s), delta -261,582 blocks / -4,185,312 bytes; both runs per side recorded identical allocation totals and output sha256 `4b01aa50...`. Full attribution emits parent 311,011 blocks / 5,554,824 bytes -> child 49,429 blocks / 1,369,512 bytes, delta -261,582 / -4,185,312, exact; the measured collapsed pair subset is 261,582 blocks / 4,185,312 bytes (`cwFreshV`/`cwFreshB`, `collectRefs` family, `collectParamSigsGo`, the `emitFunction` pair, `allocParamVids` nested pairs, and writer/trap pairs; `emitFunction` buffer bytes +1,903 blocks / +79,024 bytes and `emitTuple` buffer residual -189 / -3,024 are netted in the measured totals). Child residual emit classes: retained env/ctx 19,901 blocks / 792,048 bytes (`eenvExtend` 17,474 / 559,168, `feenvExtend` 2 / 80, `emitCtx` 2,425 / 232,800); retained `nameref` list elements 10,775 / 172,400; transient array buffers 18,749 / 405,000 (`emitCallArgs` 13,199 / 235,792, `emitFunction` 3,806 / 109,472, `emitSelfJumpArgs` 730 / 30,360, `allocLoopVids` 522 / 22,032, `emitValueList` 244 / 5,344, `emitTuple` 244 / 1,952, `prependVidToList` 2 / 32, `emitCaptureValueList` 1 / 8, `emitClosurePtr` 1 / 8); tiny lookup pairs 4 / 64 (`recoverIndirectCallSig` 2 / 32, `feenvLookup` 2 / 32). Fixed probe: parent live 12,880 blocks / 388,696 bytes (malloc 13,209, free 329, run1 peak RSS 231,896 KiB, wall 0.015226 s) -> child 11,187 / 361,608 (malloc 11,516, free 329, run1 peak RSS 231,900 KiB, wall 0.015865 s), delta -1,693 / -27,088 exactly the probe pair subset; both output 16,491 bytes sha256 `3093e6d8...`. Probe child emit residual is 247 blocks / 7,056 bytes: retained env/ctx 108 / 5,376, `nameref` 37 / 592, transient array buffers 102 / 1,088, tiny lookup pairs 0 / 0; parent emit residual was 1,940 / 34,144. Multi-compile N=6 driver sources both 4,129 bytes sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046`: parent driver CLIF 2,534,185 bytes sha256 `8f99cca4dcfb81caa983c1e2c58877724b84c0a1e997d53c4b68280750aa8055`, child driver CLIF 2,506,221 bytes sha256 `950c24162e852c8f58b746f6101627af6288e7bb6cc4cd28d977d855ce63505d`; per-cycle growth drops from 12,879 blocks / 388,664 bytes to 11,186 / 361,576 (delta -1,693 / -27,088), every cycle output equals direct compile sha256 `3093e6d8...`, two runs identical on allocation/output/requested fields with peak RSS variation at most 248 KiB parent and 240 KiB child, and child live blocks/bytes and peaks still rise every cycle (cycle 0 live 11,192 blocks / 460,024 bytes, cycle 6 live 78,308 / 2,629,480; cycle 6 peak RSS 234,936 KiB), so T-C3 remains `not met`. Valgrind `--leak-check=no --error-exitcode=99` (32 GB AS cap) reports exit 0 and `ERROR SUMMARY: 0 errors from 0 contexts` for child fixed probe and child driver two cycles (three cycle outputs sha256 `3093e6d8...`). `--leak-check=full --show-leak-kinds=all` summaries (32 GB AS cap): parent fixed probe in use 388,696 bytes / 12,880 blocks, definitely lost 122,328 / 6,299, indirectly lost 266,368 / 6,581; child fixed probe in use 361,608 / 11,187, definitely lost 97,288 / 4,767, indirectly lost 264,320 / 6,420; child driver two cycles in use 1,084,728 / 33,558, definitely lost 291,768 / 14,298, indirectly lost 792,960 / 19,260; possibly lost 0, still reachable 0, suppressed 0 on all three; definite+indirect reduction parent->child fixed probe is 27,088 bytes / 1,693 blocks matching the probe pair subset; remaining P7 classes stay retained, trap paths are outside leak closure, and no whole-compiler leak-cleanliness claim is made. `benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal output at all three sizes in 11.2 s; runtime sources and workload CLIF are unchanged, so `## Workloads` remains the last measured parent-tier workload record. `emit-pair-lifetime` suite adds 6 positive and 5 fire-on-fault arms (`tests/fixtures/emit-lifetime/`) covering new positive emitter fixture parent/child CLIF and output, error diagnostic parity, fixed-probe interposer counts, parent/child-driver multi-compile one/two-cycle growth, Valgrind invalid-access probe and driver, `cwFreshV` 422 / 6,752 and `collectRefs` 248 / 3,968 dead-pair leak mutants rejected exact, preserved `cwRelease` double-free `Invalid free` and `cwWithBuf` stale `Invalid read/write` arms, and a wrong `cwFreshV` counter-stride CLIF mutant. Full local gate passed in 218 s with 925 positive / 602 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 735/215, strings-model 6/3; section durations structural 0 s, parent 12 s, legacy 62 s, behavior 23 s, restored 121 s, strings-model 0 s); existing `compiler-lifetime` and `emit-lifetime` suites keep their arms with updated current-child counts (fixed probe 11,187 / 361,608, per-cycle growth 11,186 / 361,576, fault deltas +2/+80, +2/+16, +5,043/+201,720, +1/+32, +6,025/+192,800 preserved). F049 and F070 remain `carried`; T-C3 remains `not met`; candidate-2b is measured only for the collapsed returned-pair subset and the full candidate-2 bucket is not claimed. CI cost note: prior normal PR `check` runs were 9m22s-9m41s (562-581 s) against the 14m00s warning reference and 16m00s 80% ceiling; the bounded new suite measured 5.2 s isolated local, so local gate growth is expected to stay well below the +10-30 s estimate and CI growth below the +30-60 s estimate, keeping `check` below 14m00s. PR #125 CI runs (all green, all `check` durations below the 14m00s F072 warning reference and 16m00s ceiling): earlier run `53192846891` (head `3cff000a...`): `check` 532 s (8m52s, 20:09:50Z to 20:18:42Z; Build assembler 37 s, Assembler gate 109 s, Install Valgrind 20 s, Behavioral gate 344 s, other steps 22 s), `platform-arm64` 151 s (2m31s, 20:09:35Z to 20:12:06Z); prior-head run `53194053767` at head `b88c3ef12ccc587138b414e615486c589ca61667`: `check` 20:19:34Z to 20:31:03Z = 689 s (11m29s; Build assembler 46 s, Assembler gate 134 s, Install Valgrind 14 s, Behavioral gate 472 s, other steps 23 s), `platform-arm64` 20:19:37Z to 20:22:10Z = 153 s (2m33s); current-head run `53195730161` at head `5801c0c8e048b5f0275bf76e93296b28ec7143bf`: `check` 20:33:32Z to 20:42:48Z = 556 s (9m16s; Build assembler 39 s, Assembler gate 118 s, Install Valgrind 24 s, Behavioral gate 353 s, other steps 22 s), `platform-arm64` 20:33:22Z to 20:35:55Z = 153 s (2m33s). No new CI job, timeout, or timing assertion is added. Falsifier: fixed-point divergence, parent/child output or CLIF difference, any engine row over `delta * 1000 <= parent`, fixed-probe or per-cycle live reduction differing from the measured pair subset, Valgrind invalid access in the child, or a fire-on-fault mutant accepted.

## compiler-lifetime-raw-scratch tier record

Tier `compiler-lifetime-raw-scratch` is a compiler/source tier on parent `tier/compiler-lifetime-emit-pairs` at commit `3e1b3ca63f4d6be5c4185e9d756d8ad39010073b`. It changes `current/lib/cmp/rc.talma`, `current/lib/cmp/prelude.talma`, `current/lib/cmp/unroll.talma`, and `current/lib/cmp/elab.talma`, emits `current/frozen.clif`, and keeps `current/src/compiler.talma` and `tests/fixtures/current/multi_compile_driver.talma` byte-identical; it adds no new primitive, intrinsic, tag, type, compiler pass, core-IR change, recognizer, or per-call-site ownership special case. This is an honest candidate-3 subset: prelude replaces the raw 4-tuple literal-lowering state with one single-owner mutable 32-byte cell (`out-forms` +0, flag +8, counter +16, data-tbl +24) allocated by `lowerStringLits`, mutated in place by `lowerStringLitsGo`/`lowerExpr`/`lowerExprList`/`lowerStrNode`/`lslFreshName`, and freed once after reading output/flag; `externName` returns the `SString` handle or 0 and its callers guard the handle before reading `sStringPtr`/`sStringLen`. RC widens the existing single-owner `activeCell` from 8 to 16 bytes (`aliasMode` at +0 unchanged, pass-local scratch slot at +8, existing single free at pass end); `crwTerm`/`crwLetNormal` write result type into the scratch slot and return the rewritten Term scalar, `m2Decide` writes the alias-safe flag into the scratch slot and returns the new value scalar, every site loads the slot immediately before any later writer, `collectLambdas`/`collectLambdasArgs`/`collectLambdasCases`/`liftWalkDefns` mutate stable handles and return 0, `litCollect` mutates `outArgs` in place and returns entries, and `wrapLitCall` returns the wrapped Term scalar. Unroll `inlineLeafCalls` frees the `leafTableBuild` table once on both empty and non-empty return paths. Elab `collectHeader`/`collectHeaderGo`/`elaboratePass1` mutate stable `fnTbl`/`dataTbl` handles and return 0, `elaborate` uses its `fnTableNew`/`listNew 16` handles directly, `elabMatchArms` returns the default body scalar and mutates `cases` in place, and `gensymName`/`lambdaName` return the name buffer handle with callers reading `bufData`/`bufLen`. Boundary: retained arrays and cells owned by Term/Type/Program graphs, lexical scope/env/borrow-env chains, synthesized-name pairs, tiny literal-temp/data-expansion pairs, `cmp/names.talma`, `cmp/types.talma`, `cmp/data.talma`, `cmp/loader.talma`, `cmp/mono.talma`, `cmp/reuse.talma`, and `cmp/bounds.talma` are unchanged; trap paths (`lexDie`/fatal exits) require no owned drop; leak closure is claimed only for normal-completing paths. Destination is source in those four modules; the general destination remains typed core-IR ownership/borrow analysis between elaboration and RC/drop insertion above `cmp/emit`.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,501,041 bytes, sha256 `fa89062b703dcfaa5658bd5d505cd44efaf4e11f7445d30c894359be536892a3`). Parent seed 2,505,962 bytes sha256 `4b01aa50ac8920f0978c500fdc7044881bd963b86d63d158fed309d521d6cf93`; child source hashes: `cmp/rc.talma` `bd232a85d6dfe710c345373be7196ae72f85b893b435b6820fc46b45b421b8ba`, `cmp/prelude.talma` `3e26d44a541222c9de59fbdc972decb0e9ec0d6dc9f54d2c539175b0e6b14bef`, `cmp/unroll.talma` `f5ebe7b46039aad51e34fe2e85a0296eb8e7bb0717c28163f988265b1f334382`, `cmp/elab.talma` `066b6dcba52770cdab1a44c2727da5b616640a9ad727c508bfd864c6a5d301a7`; `current/src/compiler.talma` `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`, `cmp/emit.talma` `6d855fe71d3e97870d1114e2e6883f760f994617459aa55da7809815e09e1ef9`, and driver source `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` are unchanged. Parent compiler binary sha256 `724b2bc9527c894abd0102c6ad100d600320d67047116a2858d1b9a95eb72564`; child compiler binary sha256 `275ccf02eafa5b857a8135eb3abf97d5bb34df42abe7017cb91e942ecba27a7a`, object `.text` 548,975 bytes; assembler sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223`. Parent and child emitted identical CLIF for `tests/fixtures/raw-scratch/positive.talma` (stdout `raw-scratch ok\n`, exit 0), `tests/fixtures/raw-scratch/no_leaf.talma` (stdout `no leaf ok\n`, exit 0), emit-lifetime positive fixtures, and the fixed probe; error diagnostic parity passed for ill-formed UTF-8 literal, missing match default, malformed extern name, and duplicate defn name. The unused `(extern "free" ((p ptr)) ptr)` declaration formerly at `current/lib/cmp/elab.talma` line 9 was removed; the parent compiler re-emitted `clif_A` byte-identical to `current/frozen.clif`, no engine/lifetime/Valgrind/fixture measurement changed, `cmp/elab.talma` sha256 changed from `56a2d492...` to `066b6dcb...`, own-source source bytes 1,161,409 -> 1,161,356 (-53), and source rate 5,582,060 -> 5,581,805 bytes/s.

Engine gate: seven rows pass `delta * 1000 <= parent` with equal parent/child output hashes and controlled-input output equal to the child seed: controlled-input self-compile 3,723,817,415 -> 3,664,371,610 (-59,445,805, -1.5964%); single M=250 57,883,726 -> 56,115,486 (-1,768,240, -3.0548%); M=500 120,187,596 -> 116,734,273 (-3,453,323, -2.8733%); M=1000 254,567,057 -> 247,752,581 (-6,814,476, -2.6769%); modules K=10 50,252,276 -> 48,466,462 (-1,785,814, -3.5537%); K=20 107,021,615 -> 103,530,130 (-3,491,485, -3.2624%); K=40 227,414,480 -> 220,522,732 (-6,891,748, -3.0305%). Compiler cost (parent `compiler-lifetime-emit-pairs` on the same child source vs child `compiler-lifetime-raw-scratch`; `#114` = 946,927 source / 1,951,735 CLIF / 414,631 `.text` / 0.219891 s / 161,332 KiB, `#110` = 879,850 / 1,759,195 / 369,111 / 0.197644 / 147,060, `e51451d` = 1,160,006 / 2,535,248 / 552,399 / 0.289794 / 206,792): `.text` 550,031 -> 548,975 bytes (-1,056, -0.19%), own-source source 1,159,079 -> 1,161,356 bytes (+2,277, +0.20%), own-source CLIF 2,505,962 -> 2,501,041 bytes (-4,921, -0.20%), self-compile median wall 0.214020 -> 0.208061 s (-2.78%), controlled-input self-compile median wall 0.215074 -> 0.208061 s (-3.26%), peak RSS 85,308 -> 75,988 KiB (-10.93%), source rate 5,415,750 -> 5,581,805 bytes/s, CLIF rate 11,709,008 -> 12,020,710 bytes/s. Cumulative deltas child vs `#114` / `#110` / `e51451d`: source +22.64% / +31.99% / +0.12%; CLIF +28.14% / +42.17% / -1.35%; `.text` +32.40% / +48.73% / -0.62%; wall -5.38% / +5.27% / -28.20%; peak RSS -52.90% / -48.33% / -63.25%. Per-tier source +0.20% and CLIF -0.20% growth and `e51451d`-relative source +0.12% and CLIF -1.35% growth stay inside the 10% per-tier and 20% cumulative cost-review triggers. `bash benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal output at all three sizes in 13.06 s; runtime sources and workload CLIF are unchanged, so the `## Workloads` section remains the last measured parent-tier workload record and no workload timing rows were regenerated.

Parent/child lifetime evidence under the recorded prep interposer (`b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`), `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`, one normalized compiler path (`/tmp/talma-rawscratch/normalized/compiler`), relative `-I current/lib` paths, and two runs per side (full tables in `docs/PROFILE_COMPILER_LIFETIME.md`): fresh parent-on-child-source self-compile live 1,705,903 blocks / 56,801,632 bytes (malloc 1,754,754, free 48,851, peak RSS 314,888 KiB run1 / 316,168 KiB run2, wall 0.360046 s / 0.358303 s) -> child 1,381,005 blocks / 51,274,392 bytes (malloc 1,429,859, free 48,854, peak RSS 304,584 KiB / 304,248 KiB, wall 0.388750 s / 0.395566 s), delta -324,898 blocks / -5,527,240 bytes; both runs per side recorded identical allocation totals and output sha256 `fa89062b...`. Attribution emits the four admitted mechanisms for 324,897 blocks / 5,527,200 bytes (prelude 130,704/2,128,112, rc 191,428/3,223,776, elab 2,764/44,224, unroll 1/131,088) plus one compiler-inserted RC drop of the consumed input `Program` in `inlineLeafCalls` 1/40 (`talmaDropT$$cmp_2ftypes$$Program` in child seed block2 after new `Program` construction plus `free tbl`; fifth automatic release, not one of the four mechanisms or a hand-written free; input `Program` not reused by main/driver, Valgrind zero invalid accesses), exactly matching the 324,898/5,527,240 live delta. Fixed probe: parent live 11,187 blocks / 361,608 bytes (malloc 11,516, free 329, run1 peak RSS 232,200 KiB, wall 0.014856 s) -> child 9,096 / 322,392 (malloc 9,428, free 332, run1 peak RSS 232,348 KiB, wall 0.016880 s), delta -2,091 / -39,216; the four mechanisms account for 2,090 / 39,176 (prelude 849/14,000, rc 1,205/20,504, elab 35/560, unroll 1/4,112) plus 1/40 compiler-inserted RC drop of the consumed input `Program` in `inlineLeafCalls`; both output 16,491 bytes sha256 `3093e6d8...`. Multi-compile N=6 driver sources both 4,129 bytes sha256 `6501b294...`: parent driver CLIF 2,506,221 bytes sha256 `950c2416...`, child driver CLIF 2,501,300 bytes sha256 `0625d021...`; per-cycle growth drops from 11,186 blocks / 361,576 bytes to 9,095 / 322,360 (delta -2,091 / -39,216), every cycle output equals direct compile sha256 `3093e6d8...`, two runs per side identical on allocation/output fields with peak RSS variation at most 244 KiB parent and 268 KiB child, and child live blocks/bytes and peaks still rise every cycle (cycle 0 live 9,101 / 420,808, cycle 6 live 63,671 / 2,354,968; cycle 6 peak RSS 234,184 KiB), so T-C3 remains `not met`. Valgrind `--leak-check=no --error-exitcode=99` (32 GB AS cap) reports exit 0 and `ERROR SUMMARY: 0 errors from 0 contexts` for child fixed probe and child driver two cycles; full-leak summaries: parent fixed probe in use 361,608/11,187, definitely lost 97,288/4,767, indirectly lost 264,320/6,420; child fixed probe in use 322,392/9,096, definitely lost 66,640/3,026, indirectly lost 255,752/6,070; child driver two cycles in use 967,080/27,285, definitely lost 199,824/9,075, indirectly lost 767,256/18,210; definite+indirect reduction 39,216 bytes / 2,091 blocks matches the live delta; remaining follow-up classes and trap exits stay retained and no whole-compiler leak-cleanliness claim is made. The `raw-scratch-lifetime` suite adds 9 positive and 13 fire-on-fault arms (`tests/fixtures/raw-scratch/`); isolated suite runtime 10.42 s; the empty-path leaf-table arms force the empty predicate on `no_leaf.talma` because the unmodified compile takes the non-empty path from injected rc prelude (unmodified empty-only free removal unchanged at 2,448/89,408; forced-empty control 2,424/87,920, no-free mutant 2,425/89,984 = +1/+2,064, duplicated empty free Valgrind `Invalid free`); existing `compiler-lifetime`, `emit-lifetime`, and `emit-pair-lifetime` suites keep 6/6, 6/5, and 6/5 arms with provenance-only child count updates and preserved fault deltas. Local `bash tests/check.sh` passed in 221 s with 934 positive / 615 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 744/228, strings-model 6/3; section durations structural 0 s, child-compiler-build 0 s, parent 11 s, legacy 61 s, behavior 23 s, restored 125 s, strings-model 1 s). PR CI runs: PR #126 CI run `53203505021` at head `8ef8d4f7cc36a001ca1111ee68a356c3d81e8f22` (all green): `check` 21:38:16Z to 21:46:18Z = 482 s (8m2s; Build assembler 29 s, Assembler gate 90 s, Install Valgrind 9 s, Behavioral gate 339 s, other steps 15 s), `platform-arm64` 21:38:21Z to 21:39:58Z = 97 s (1m37s); both below the 14m00s F072 warning reference and 16m00s ceiling. PR #126 CI run `53204553934` at head `d51d4c43813709e378e1025c9fcb4d9826173303` (all green): `check` 21:47:13Z to 21:59:05Z = 712 s (11m52s; Build assembler 41 s, Assembler gate 133 s, Install Valgrind 13 s, Behavioral gate 506 s, other steps 19 s), `platform-arm64` 21:47:18Z to 21:49:50Z = 152 s (2m32s); both below the 14m00s F072 warning reference and 16m00s ceiling. PR #126 CI run `53205956331` at head `4bc6cad6821e0436f085e6c7487d89b26083f027` (all green, latest reviewed head): `check` 21:59:34Z to 22:11:18Z = 704 s (11m44s; Build assembler 41 s, Assembler gate 133 s, Install Valgrind 13 s, Behavioral gate 499 s, other steps 18 s), `platform-arm64` 21:59:36Z to 22:01:04Z = 88 s (1m28s); both below the 14m00s F072 warning reference and 16m00s ceiling. The follow-up commit's own CI run is verified on the forge. F049 and F070 remain `carried`; T-C3 remains `not met`; candidate 3 is measured only for this four-mechanism raw-scratch subset (70.80% / 64.62% of the recorded pre-edit candidate-3 self bucket and 82.32% / 77.83% of its probe bucket); no target is marked `met`. Falsifier: fixed-point divergence, parent/child output or CLIF difference, any engine row over `delta * 1000 <= parent`, fixed-probe or per-cycle live reduction differing from the attributed four mechanisms plus the measured compiler-inserted RC drop of the consumed input Program in inlineLeafCalls, Valgrind invalid access/double free or leak-arm failure, a wrong-CLIF mutant accepted, or a fire-on-fault arm failing.

## compiler-lifetime-loader-pairs tier record

Tier `compiler-lifetime-loader-pairs` is compiler/source stage 1 on parent `tier/compiler-lifetime-raw-scratch` at commit `a989c8d1bcdf778486118ff3a7ba567ee844dac4`. It changes `current/lib/cmp/loader.talma` only and emits `current/frozen.clif`; `current/src/compiler.talma` and `tests/fixtures/current/multi_compile_driver.talma` stay byte-identical. It adds a phase-local module-rewrite pair owner registry created in `mlLoadProgram` before `mlCollectExternsAll` and threaded through extern and module rewriting; `mlEnvAddPair` records each fresh pair from `mlEnvAdd` and `mlTypeParamEnvGo` once in a `listNew 16` registry, copied env lists hold borrowed pair handles, and `mlFreeEnvPairsList` frees each recorded pair cell once by index without reading pair fields or walking copied env lists after `mlRewriteAllModules` and before `mlValidateRootMain` and `mlLoadProgram` return, then frees the registry final backing block and state cell. Pair fields and source slices, env list state/backing (owned only by stage 7), loader records, and CLI/root/localAll pairs are unchanged; public `mlLoadProgram`/`mlFreeOutputBuffer`/`mlFreeSourceBuffers` exports are unchanged; trap paths (`mlDie`/`lexDie` noreturn) require no drop; no new primitive, intrinsic, tag, type, pass, recognizer, or per-call-site ownership special case is added. Destination is source in `current/lib/cmp/loader.talma`; the general destination remains typed core-IR ownership/borrow analysis above `cmp/emit`.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,504,144 bytes, sha256 `92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6`). Parent seed 2,501,041 bytes sha256 `fa89062b703dcfaa5658bd5d505cd44efaf4e11f7445d30c894359be536892a3`; child `current/lib/cmp/loader.talma` sha256 `6a0817f621320f88a63334257951c25b3d6f360617d735bb6a371f3f21d71d11` (113,397 bytes); `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2` and driver source sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` unchanged. Parent compiler built from the materialized `tier/compiler-lifetime-raw-scratch` seed with `assembler/target/release/talma_assembler` and `cc` (binary sha256 `cab88eebd65b000ff1824cfcd69e39b9e38f718f57482e5059d99f582ff84df2`, object `.text` 548,975 bytes) emitted `clif_A` to `current/frozen.clif`; child compiler assembled and linked from that seed (binary sha256 `5870b21d806f59efa1b48351b75b60443757827edb612c49dd158654863f024c`, object `.text` 549,975 bytes) emitted `clif_B` and `clif_C` equal to `clif_A`.

Engine gate: `bash benchmarks/compiler/run.sh --seed current/frozen.clif --src current/src/compiler.talma --lib current/lib --parent-seed /tmp/talma-loaderpairs/rs-parent/current/frozen.clif --parent-src /tmp/talma-loaderpairs/rs-parent/current/src/compiler.talma --parent-lib /tmp/talma-loaderpairs/rs-parent/current/lib --out /tmp/talma-loaderpairs/compiler-run.md` passed all seven rows with `delta * 1000 <= parent`, equal parent/child output hashes, and controlled-input output equal to the child seed. No allowance was pre-declared or added after measurement.

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3684248607 | 3686050891 | 1802284 | +0.0489% | `92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6` | `92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6` |
| single M=250 | 56115486 | 56150455 | 34969 | +0.0623% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 116734273 | 116802440 | 68167 | +0.0584% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 247752581 | 247885924 | 133343 | +0.0538% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 48466462 | 48510690 | 44228 | +0.0913% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 103530130 | 103614210 | 84080 | +0.0812% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 220522732 | 220660641 | 137909 | +0.0625% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

Compiler cost (parent `compiler-lifetime-raw-scratch` on the same child source vs child `compiler-lifetime-loader-pairs`; `#114` = 946,927 source / 1,951,735 CLIF / 414,631 `.text` / 0.219891 s / 161,332 KiB, `#110` = 879,850 / 1,759,195 / 369,111 / 0.197644 / 147,060, `e51451d` = 1,160,006 / 2,535,248 / 552,399 / 0.289794 / 206,792):

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall (s) | 0.207102 | 0.207126 | +0.000024 | +0.01% |
| controlled-input self-compile median wall (s) | 0.208110 | 0.207126 | -0.000984 | -0.47% |
| peak RSS (KiB) | 75,704 | 74,648 | -1,056 | -1.39% |
| own-source source bytes | 1,161,356 | 1,164,922 | +3,566 | +0.31% |
| own-source CLIF bytes | 2,501,041 | 2,504,144 | +3,103 | +0.12% |
| compiler `.text` bytes | 548,975 | 549,975 | +1,000 | +0.18% |
| source compile rate (bytes/s) | 5,581,805 | 5,624,219 | +42,414 | +0.76% |
| CLIF compile rate (bytes/s) | 12,020,710 | 12,089,955 | +69,245 | +0.58% |
| self-compile malloc | 1,429,810 | 1,432,254 | +2,444 | +0.17% |
| self-compile free | 48,850 | 61,597 | +12,747 | +26.09% |
| self-compile live | 1,380,960 | 1,370,657 | -10,303 | -0.75% |
| self-compile requested bytes | 67,925,112 | 68,279,856 | +354,744 | +0.52% |

Cumulative deltas child vs `#114` / `#110` / `e51451d`: source +23.02% / +32.40% / +0.42%; CLIF +28.30% / +42.35% / -1.23%; `.text` +32.64% / +49.00% / -0.44%; wall -5.81% / +4.80% / -28.53%; peak RSS -53.73% / -49.24% / -63.90%. Per-tier source +0.31% and CLIF +0.12% growth and `e51451d`-relative source +0.42% and CLIF -1.23% growth stay inside the 10% per-tier and 20% cumulative review triggers; no approval decision is triggered. Rates are derived from own-source source/CLIF bytes and median wall: child 1,164,922 / 0.207126 = 5,624,219 bytes/s and 2,504,144 / 0.207126 = 12,089,955 bytes/s; parent 1,161,356 / 0.208110 = 5,581,805 and 2,501,041 / 0.208110 = 12,020,710. No benchmark timing threshold or CI timing assertion is introduced.

Parent/child lifetime evidence under the recorded interposer (`tests/fixtures/raw-scratch/interposer.c` sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`, built `interposer.so` sha256 `9509baedeff0bc140490325bd9308a205a957bd96bee2560716967ced173abf5`), `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`, one normalized compiler path `/tmp/talma-loaderpairs/normalized/compiler`, relative `-I current/lib` paths, and two runs per side (full tables in `docs/PROFILE_COMPILER_LIFETIME.md`):

| measurement | parent | child | delta |
|---|---:|---:|---:|
| fixed-probe live blocks / live requested bytes | 9,096 / 322,392 | 9,044 / 321,560 | -52 / -832 |
| fixed-probe malloc / free | 9,428 / 332 | 9,432 / 388 | +4 / +56 |
| fixed-probe requested / freed requested / peak requested | 477,944 / 155,552 / 437,208 | 478,864 / 157,304 / 436,376 | +920 / +1,752 / -832 |
| self-compile live blocks / live requested bytes | 1,383,295 / 51,361,088 | 1,370,657 / 51,158,880 | -12,638 / -202,208 |
| self-compile malloc / free | 1,432,240 / 48,945 | 1,432,252 / 61,595 | +12 / +12,650 |
| self-compile requested / freed requested / peak requested | 68,017,560 / 16,656,472 / 59,505,904 | 68,279,600 / 17,120,720 / 59,303,696 | +262,040 / +464,248 / -202,208 |
| multi-compile N=6 per-cycle live growth | 9,095 / 322,360 | 9,043 / 321,528 | -52 / -832 |

The fixed-probe reduction is exact: 52 `mlPair` cells / 832 bytes plus zero net registry live; the registry adds 4 mallocs / 920 requested bytes (initial backing 128, state 24, growth backing 256 and 512) and 4 frees included in the child free count (52 pair frees plus 4 registry frees = +56). The self-compile reduction is exact: `nm -n` attributes all 12,638 removed live blocks / 202,208 bytes to `D$$cmp_2floader$$mlPair` (parent 12,638/202,208 to child 0), registry net live 0; output is 2,504,144 bytes sha256 `92be3920...` for both. Self-compile baseline provenance: on the pre-edit current tree the parent compiler measured 1,380,960 / 51,272,856, which is 45 blocks / 1,536 bytes below the recorded #126 self figure 1,381,005 / 51,274,392; restoring the removed `(extern "free" ((p ptr)) ptr)` line in `current/lib/cmp/elab.talma` reproduces 1,381,005 / 51,274,392 exactly with byte-identical seed, so the recorded #126 self figure predates that line removal and is a provenance offset in the historical record, not a measurement failure. Fresh `nm -n` loader pair attribution is 12,592 / 201,472 on the pre-edit current tree and 12,638 / 202,208 on the edited child source, against the design recorded/derived projection 13,046 / 208,736; the gap is labeled derived-bucket vs fresh source-read attribution (the 45 / 1,536 elab extern contribution is a separate self-total provenance offset and the edited loader source adds 46 pair cells), and `docs/OWNERSHIP_ROOT_DROP.md` already labels that self bucket recorded/derived, not freshly measured at `a989c8d`. The design self-bucket correction is tracked for a later docs increment and `docs/OWNERSHIP_ROOT_DROP.md` is not edited.

Multi-compile N=6 parent driver source (4,129 bytes sha256 `6501b294...`) built with parent compiler/lib gives CLIF 2,501,300 bytes sha256 `0625d0216d9f8730f23c367810a6363a6de667dabfb9f239382d105183784575`; child driver source (unchanged 4,129 bytes sha256 `6501b294...`) built with child compiler/lib gives CLIF 2,504,403 bytes sha256 `971b205daa4123ed0ae7bcc8226d97b1b433396bb38748063369c71f05a202b5`. Both ran at the fixed 33-character root `/tmp/talma-loaderpairs/mc33cycles` with `TALMA_MC_MAX_CYCLE=6`; every cycle 0 through 6 emitted 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` equal to direct compile; two runs per side recorded identical allocation and output fields (parent peak RSS varied at most 1,020 KiB, child 548 KiB). Child cycle 0 live 9,049 / 419,976 and cycle 6 live 63,307 / 2,349,144; parent cycle 0 live 9,101 / 420,808 and cycle 6 live 63,671 / 2,354,968. Live blocks, live requested bytes, and peaks rise on every cycle, so T-C3 remains `not met`; no steady-state claim is made.

Valgrind `--leak-check=no --error-exitcode=99` under 32 GB AS cap reports exit 0 and `ERROR SUMMARY: 0 errors from 0 contexts` for child fixed probe (in use at exit 321,560 bytes / 9,044 blocks, output 16,491 bytes sha256 `3093e6d8...`) and child driver two cycles (in use at exit 964,584 bytes / 27,129 blocks, cycles 0..2 equal direct compile). `--leak-check=full --show-leak-kinds=all` summaries: parent fixed probe in use at exit 322,392 / 9,096, definitely lost 66,640 / 3,026, indirectly lost 255,752 / 6,070; child fixed probe in use 321,560 / 9,044, definitely lost 66,640 / 3,026, indirectly lost 254,920 / 6,018; child driver two cycles in use 964,584 / 27,129, definitely lost 199,824 / 9,075, indirectly lost 764,760 / 18,054; possibly lost 0, still reachable 0, suppressed 0. Definite-plus-indirect reduction parent to child fixed probe is 832 bytes / 52 blocks, matching the measured live delta. `--leak-check=no` covers invalid access only; full summaries include remaining follow-up classes and trap exits; no whole-compiler leak claim is made.

`bash benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal outputs at all three sizes in 11 s; runtime sources and workload CLIF are unchanged, so the `## Workloads` section remains the last measured parent-tier workload record. The `loader-pair-lifetime` suite adds 10 positive and 4 fire-on-fault arms in `tests/fixtures/loader-pair/` (positive fixture with let bindings, parameters, `fn-rec`, match/switch binders, and generic data type parameter; positive interposer 7,313/245,384 to 7,286/244,952; error diagnostic parity; ledger/seed/source provenance; parent/child self-compile seed equality; fixed-probe; multi-compile N=6; Valgrind probe/driver2/full summaries; removed pair free 9,096/322,392; duplicated registry free `double_free` 52 plus Valgrind `Invalid free`; early pair free Valgrind `Invalid read`; registry freed before module rewrite Valgrind `Invalid read`/`Invalid write`) and measured 6.23 s isolated local. Existing `compiler-lifetime`, `emit-lifetime`, `emit-pair-lifetime`, and `raw-scratch-lifetime` suites keep 6/6, 6/5, 6/5, and 9/13 arms with provenance-only child-count updates (fixed probe 9,044/321,560, per-cycle growth 9,043/321,528, fault deltas preserved). Local `bash tests/check.sh` passed in 224 s with 944 positive / 619 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 754/232, strings-model 6/3; section durations structural 0 s, child-compiler-build 0 s, parent 12 s, legacy 60 s, behavior 23 s, restored 129 s, strings-model 0 s); `python3 tests/structural.py`, `bash assembler/check-step.sh` (43 s), and `bash platform/check-platform.sh` passed.. PR #129 CI run `53238466494` at head `65d2ff7a63ebe725fcf0c6170190a64946660f85` (all green): `check` 02:53:28Z to 03:05:20Z = 712 s (11m52s; Build assembler 46 s, Assembler gate 140 s, Install Valgrind 12 s, Behavioral gate 492 s, other steps 22 s), `platform-arm64` 02:53:30Z to 02:55:04Z = 94 s (1m34s); both below the 14m00s F072 warning reference and 16m00s 80% ceiling. The follow-up record commit's own CI run is verified on the forge.. F049 and F070 remain `carried`; T-C3 remains `not met`; remaining stages 2 through 7 keep owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`. Falsifier: fixed-point divergence, parent/child output or CLIF difference, any engine row over `delta * 1000 <= parent`, fixed-probe/per-cycle/self reduction differing from loader `mlPair` attribution plus registry/source delta, Valgrind invalid access/double free or leak-arm failure, a whole-compiler leak claim from `--leak-check=no`, or a fire-on-fault arm failing or accepted.

## Historical compiler-lifetime-emit-structures tier record

Tier `compiler-lifetime-emit-structures` is compiler/source stage 2 on parent `tier/compiler-lifetime-loader-pairs` at commit `85ff5aa8891ace3e77955c0602673840c01e0769` (annotated tag `tier/compiler-lifetime-loader-pairs`, tag object `53f4435147a9989836c6772550f3a6c6626740ff`). It changes `current/lib/cmp/emit.talma` only and emits `current/frozen.clif`; `current/src/compiler.talma`, `current/lib/cmp/loader.talma`, and `tests/fixtures/current/multi_compile_driver.talma` stay byte-identical and public exports `cwBuf`, `cwMake`, `cwRelease`, `emitProgram`, and `emitTargetMarker` are unchanged. It adds one per-function emit phase-local owner registry in `emitFunction` (`owner = (listNew 16)` at `emit.talma:5951`): `emitOwnerPush` (`:16`) records each fresh stage 2 cell or array handle once, and `emitFreeOwned` (`:26`) frees each recorded handle once by value without dereferencing the freed cell, then frees the registry final backing block and state cell at the end of `emitFunction` (`:6131`); registry net live is zero. `emitCtx` (`:611`) widens from 12 to 13 fields (96 to 104 bytes) with field 12 `owner` (`ecOwner`, `:641`); `eenvExtend` (`:663`), `feenvExtend` (`:712`), `feenvLookup` (`:721`), `feenvNameSig` (`:733`), `recoverIndirectCallSig` (`:3115`), `namerefAdd` (`:432`), and transient array sites (`emitCallArgs` `:1225`, `emitValueList` `:2371`, `emitSelfJumpArgs` `:2844`, `emitTuple` `argBuf` `:2336`, `emitBuiltinStrCall` `:2476`, `emitClosurePtr` `argBuf` `:2980`, `emitCaptureValueList` `:3063`, `prependVidToList` `:3211`, `allocLoopVids` `:5794`, and `emitFunction` `rawBuf`/`widBuf` `:5952-5957`) record their fresh allocations in the owner registry. Structural analysis tuples are released once at their consumers after field extraction (`staticGuardedCallSpec` `:1585`, `staticCallSpec` `:1931`, `staticNumAccumSpec` `:1835`, `k49nMulOk` `:1688`, `rangeCheckInfo` `:2567`, `emitCallValue` `:2266`, `emitBuiltinDispatch`, `k49nRangeCondOk`, `k44AddInfo`, `k44FillLoopInfoInner` `:3755`, `k44VecEligible` `:3901`, `k46StoreAddrInfo` `:4215`, `k46AppendLetBody` `:4301`, `k47mPairVarsOk` `:4485`, `k49dPairVarsOk` `:4850`, and the `k49aEmitFastRoot` 4-tuple consumer `:5730`). Borrowed `Term`/`Type`/`FnSig`/name slices, per-function `fnRefs`/`dataRefs`/`paramSigs` list state/backing (stage 7 only), graph-owned arrays, `k44AccStepTerm`/`k44AppendArg` rewritten graph arrays, output buffer, source buffers, and cw cell retain their existing owners. No new primitive, intrinsic, tag, type, compiler pass, core-IR change, recognizer, or per-call-site ownership special case is added. Destination is source in `current/lib/cmp/emit.talma`; the general destination remains typed core-IR ownership/borrow analysis above `cmp/emit`. Stages 3 through 7 remain follow-up with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`; trap paths need no drop; leak closure applies to normal-completing paths only.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,512,989 bytes, sha256 `beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75`). Parent seed 2,504,144 bytes sha256 `92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6`; child `current/lib/cmp/emit.talma` sha256 `f31d842242489c1b1930b99d3a29c8b0996a2b1f8be4c51e4b1f8eba1fdedd70` (279,264 bytes), parent emit sha256 `6d855fe71d3e97870d1114e2e6883f760f994617459aa55da7809815e09e1ef9`; `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`, `current/lib/cmp/loader.talma` sha256 `6a0817f621320f88a63334257951c25b3d6f360617d735bb6a371f3f21d71d11`, and driver source sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` are unchanged. Parent compiler binary sha256 `5870b21d806f59efa1b48351b75b60443757827edb612c49dd158654863f024c`, object `.text` 549,975 bytes; child compiler binary sha256 `6f4b0136d99e845e556a56da51735ed6a64229635ba9b0645615142b32a12416`, object `.text` 552,111 bytes. Parent and child emitted identical CLIF for the fixed probe (16,491 bytes sha256 `3093e6d8...`), `tests/fixtures/emit-structure/positive.talma` (stdout `emit structure ok\n`, exit 0), `tests/fixtures/h2-num-inline/num_accum_positive.talma`, `tests/fixtures/vector_fill/vec_c13_k300.talma`, and error fixture `tests/fixtures/emit-structure/error.talma` (exit 1, `duplicate local name` diagnostic parity).

Engine gate: `bash benchmarks/compiler/run.sh --seed current/frozen.clif --src current/src/compiler.talma --lib current/lib --parent-seed /tmp/talma-emitstruct/parent/current/frozen.clif --parent-src current/src/compiler.talma --parent-lib /tmp/talma-emitstruct/parent/current/lib --asm assembler/target/release/talma_assembler --parent-asm assembler/target/release/talma_assembler` passed all seven rows with `delta * 1000 <= parent`, equal parent/child output hashes, and controlled-input output equal to the child seed. No allowance was pre-declared or added after measurement.

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3704166613 | 3707612542 | 3445929 | +0.0930% | `beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75` | `beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75` |
| single M=250 | 56150455 | 56172894 | 22439 | +0.0400% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 116802440 | 116845406 | 42966 | +0.0368% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 247885924 | 247969947 | 84023 | +0.0339% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 48510690 | 48536685 | 25995 | +0.0536% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 103614210 | 103666710 | 52500 | +0.0507% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 220660641 | 220765994 | 105353 | +0.0477% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

Compiler cost (parent `compiler-lifetime-loader-pairs` on the same child source vs child `compiler-lifetime-emit-structures`; `#114` = 946,927 source / 1,951,735 CLIF / 414,631 `.text` / 0.219891 s / 161,332 KiB, `#110` = 879,850 / 1,759,195 / 369,111 / 0.197644 / 147,060, `e51451d` = 1,160,006 / 2,535,248 / 552,399 / 0.289794 / 206,792):

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall (s) | 0.206641 | 0.208871 | +0.002230 | +1.08% |
| controlled-input self-compile median wall (s) | 0.207828 | 0.208871 | +0.001043 | +0.50% |
| peak RSS (KiB) | 74,684 | 74,200 | -484 | -0.65% |
| own-source source bytes | 1,164,922 | 1,169,663 | +4,741 | +0.41% |
| own-source CLIF bytes | 2,504,144 | 2,512,989 | +8,845 | +0.35% |
| compiler `.text` bytes | 549,975 | 552,111 | +2,136 | +0.39% |
| source compile rate (bytes/s) | 5,637,419 | 5,599,930 | -37,489 | -0.67% |
| CLIF compile rate (bytes/s) | 12,118,331 | 12,031,297 | -87,034 | -0.72% |
| self-compile malloc | 1,439,073 | 1,444,926 | +5,853 | +0.41% |
| self-compile free | 61,834 | 116,931 | +55,097 | +89.11% |
| self-compile live | 1,377,239 | 1,327,995 | -49,244 | -3.58% |
| self-compile requested bytes | 68,534,232 | 69,553,632 | +1,019,400 | +1.49% |

Cumulative deltas child vs `#114` / `#110` / `e51451d`: source +23.52% / +32.94% / +0.83%; CLIF +28.76% / +42.85% / -0.88%; `.text` +33.16% / +49.58% / -0.05%; wall -5.01% / +5.68% / -27.92%; peak RSS -54.01% / -49.54% / -64.12%. Per-tier source +0.41% and CLIF +0.35% growth and `e51451d`-relative source +0.83% and CLIF -0.88% growth stay inside the 10% per-tier and 20% cumulative review triggers; no approval decision is triggered. Rates derive from own-source source/CLIF bytes and median wall: parent 1,164,922 / 0.206641 = 5,637,419 bytes/s and 2,504,144 / 0.206641 = 12,118,331 bytes/s; child 1,169,663 / 0.208871 = 5,599,930 and 2,512,989 / 0.208871 = 12,031,297. No benchmark timing threshold or CI timing assertion is introduced.

Parent/child lifetime evidence under the recorded interposer (`tests/fixtures/compiler-lifetime/interposer.c` sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`), `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`, relative `-I current/lib` paths, and two runs per side (full tables in `docs/PROFILE_COMPILER_LIFETIME.md`):

| measurement | parent | child | delta |
|---|---:|---:|---:|
| fixed-probe live blocks / live requested bytes | 9,044 / 321,560 | 8,797 / 314,504 | -247 / -7,056 |
| fixed-probe malloc / free | 9,432 / 388 | 9,491 / 694 | +59 / +306 |
| fixed-probe requested / freed requested / peak requested | 478,864 / 157,304 / 436,376 | 483,768 / 169,264 / 429,712 | +4,904 / +11,960 / -6,664 |
| self-compile live blocks / live requested bytes | 1,377,623 / 51,419,632 | 1,327,995 / 50,040,328 | -49,628 / -1,379,304 |
| self-compile malloc / free | 1,439,461 / 61,838 | 1,444,924 / 116,929 | +5,463 / +55,091 |
| self-compile requested / freed requested / peak requested | 68,548,128 / 17,128,496 / 59,559,560 | 69,553,376 / 19,513,048 / 58,383,264 | +1,005,248 / +2,384,552 / -1,176,296 |
| multi-compile N=6 per-cycle live growth | 9,043 / 321,528 | 8,796 / 314,472 | -247 / -7,056 |

The fixed-probe reduction is exact: 247 stage 2 cells / 7,056 bytes (`emitCtx` 30/2,880, `eenvExtend` 78/2,496, `nameref` 37/592, `emitFunction` 58/544, `emitCallArgs` 42/496, `allocLoopVids` 1/24, `emitSelfJumpArgs` 1/24) plus zero net registry live. The requested delta +4,904 is 59 registry mallocs / 4,664 bytes (29 per-function owner lists: 29 * (128 + 24) = 4,408 plus one 256-byte growth backing) plus 240 bytes from widening the 30 `emitCtx` cells from 96 to 104 bytes; the freed requested delta +11,960 is 7,296 new-size stage 2 frees (7,056 + 240) plus 4,664 registry frees (child free count = 388 + 247 + 59 = 694). The positive-fixture requested delta +5,176 is 45 registry mallocs / 4,984 bytes (21 per-function owner lists: 21 * (128 + 24) = 3,192 plus 256 + 512 + 1,024 growth backings) plus 192 bytes from widening 24 `emitCtx` cells; its freed delta of 11,400 is 6,416 new-size stage 2 frees (6,224 + 192) plus 4,984 registry frees. The self-compile delta is exact fresh parent-on-child-source emit attribution 49,628 blocks / 1,379,304 bytes to child emit live 0 (`eenvExtend` 17,653/564,896, `emitCallArgs` 13,270/238,048, `emitCtx` 2,435/233,760, `nameref` 10,822/173,152, `emitFunction` 3,822/110,704, `emitSelfJumpArgs` 734/30,696, `allocLoopVids` 524/22,224, `emitValueList` 179/4,200, `emitTuple` 179/1,432, `feenvExtend` 2/80, `prependVidToList` 2/32, `feenvLookup` 2/32, `recoverIndirectCallSig` 2/32, `emitClosurePtr` 1/8, `emitCaptureValueList` 1/8), plus registry net live 0. Pre-edit fresh parent-on-current-tree attribution is 49,355 / 1,371,864, differing from recorded #125 emit residual 49,429 / 1,369,512 by -74 / +2,352; source delta from editing `emit.talma` is 6,966 / 260,752 parent total (emit-attributed source delta +273 / +7,440 plus non-emit +6,693 / +253,312); measured child 1,327,995 / 50,040,328 equals 1,370,657 + 6,966 - 49,628 and 51,158,880 + 260,752 - 1,379,304. The design recorded-baseline self projection is 1,318,530 / 49,696,144, refreshed parent arithmetic is 1,321,228 / 49,789,368, and measured child equals refreshed projection plus source delta 6,767 / 250,960; `docs/OWNERSHIP_ROOT_DROP.md` is not edited. The `emitCtx` 12-to-13-field (96-to-104-byte) widening leaves child live unchanged because all ctx cells are freed; it adds 30 * 8 = 240 bytes to the removed-free mutant leak (247 blocks / 7,296 bytes). The frontier residual class after stage 2 leaves 448 blocks / 11,120 bytes for stages 3 and 6; fresh parent probe attribution lists stage 3 sub-buckets 227 / 6,632 (`tEnvExtend` 150/4,800, `scopeExtend` 75/1,800, `lowerStringLits` 1/16, `expandDataDeclsGo` 1/16) and other raw sub-buckets 222 / 4,528 (`crwTermArgs` 143/2,672, `param` 74/1,776, `inlineRewriteArgsScan` 4/64, `fnTableNew` 1/16); the 1 block / 16 bytes `fnTableNew` is not in the design sub-buckets, the recorded 24-byte excess remains unresolved, and neither is assigned to or freed by stage 2 (F099). The regression arm compiles `h2-num-inline/num_accum_positive.talma` with zero live emit symbols and `vector_fill/vec_c13_k300.talma` with only stage 6 graph-owned `k44AccStepTerm` 1/16 and `k44AppendArg` 1/32 live.

Multi-compile N=6: parent driver CLIF 2,504,403 bytes sha256 `971b205daa4123ed0ae7bcc8226d97b1b433396bb38748063369c71f05a202b5`, child driver CLIF 2,513,248 bytes sha256 `156585d5ff75542a0aa455902bfc3ae28520120c169bcf4435a24b28fc164283`; every cycle 0 through 6 emitted 16,491 bytes sha256 `3093e6d8...` equal to direct compile; two runs per side recorded identical allocation and output fields (peak RSS variation at most 4 KiB parent and 436 KiB child). Child cycle 0 live 8,802 / 412,920 and cycle 6 live 61,578 / 2,299,752; parent cycle 0 live 9,049 / 419,976 and cycle 6 live 63,307 / 2,349,144. Per-cycle growth drops from 9,043 / 321,528 to 8,796 / 314,472; live blocks, live requested bytes, and peaks rise every cycle, so T-C3 remains `not met`; no steady-state claim is made.

Valgrind `--leak-check=no --error-exitcode=99` reports exit 0 and `ERROR SUMMARY: 0 errors from 0 contexts` for child fixed probe (in use at exit 314,504 bytes / 8,797 blocks, output 16,491 bytes sha256 `3093e6d8...`) and child driver two cycles (in use 943,416 / 26,388, cycles 0..2 equal direct compile). `--leak-check=full --show-leak-kinds=all` summaries: parent fixed probe in use 321,560 / 9,044, definitely lost 66,640 / 3,026, indirectly lost 254,920 / 6,018; child fixed probe in use 314,504 / 8,797, definitely lost 64,064 / 2,959, indirectly lost 250,440 / 5,838; child driver two cycles in use 943,416 / 26,388, definitely lost 192,096 / 8,874, indirectly lost 751,320 / 17,514; possibly lost 0, still reachable 0, suppressed 0. Definite-plus-indirect reduction parent to child fixed probe is 7,056 bytes / 247 blocks matching the measured live delta. `--leak-check=no` covers invalid access only; full summaries include remaining follow-up classes and trap exits; no whole-compiler leak claim is made.

`bash benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal outputs at all three sizes in 10.8 s; runtime sources and workload CLIF are unchanged, so the `## Workloads` section remains the last measured parent-tier workload record. The `emit-structure-lifetime` suite adds 11 positive and 4 fire-on-fault arms in `tests/fixtures/emit-structure/` (positive fixture exercising nameref tuples, env/ctx extension and shadowing, self-tail loop conversion, transient arrays, closure capture, FnType indirect call and let-bound callable alias tiny lookup pairs, and `jNumGo` range-check structural analysis tuples; structural-consumer regression arm compiling `h2-num-inline/num_accum_positive.talma` and `vector_fill/vec_c13_k300.talma` with parent/child CLIF parity and no live stage 2 structural symbols, allowing recorded stage 6 `k44AccStepTerm` 1/16 and `k44AppendArg` 1/32; positive interposer parent 6,122/222,776 to child 5,903/216,552 with exact 219/6,224 removal and `nm -n` class attribution; error diagnostic parity; ledger/seed/source/export provenance; parent/child self-compile seed equality; fixed-probe 9,044/321,560 to 8,797/314,504 with the split registry/ctx overhead; multi-compile N=6; Valgrind probe/driver2/full summaries; removed registry free leaks 247 cells / 7,296 bytes due to the 104-byte ctx field; duplicated registry free gives `double_free` 247 and Valgrind `Invalid free`; early argBuf free gives Valgrind `Invalid read`; early owner release before block0/body emit gives Valgrind `Invalid read`) and measured 6.36 s isolated local. Existing `compiler-lifetime`, `emit-lifetime`, `emit-pair-lifetime`, `raw-scratch-lifetime`, and `loader-pair-lifetime` suites keep 6/6, 6/5, 6/5, 9/13, and 10/4 arms with provenance-only child-count updates (fixed probe 8,797/314,504, per-cycle growth 8,796/314,472, fault deltas preserved, positive cumulative reductions updated for the stage 2 child baseline). Local `bash tests/check.sh` passed in 231 s with 955 positive / 623 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 765/236, strings-model 6/3; section durations structural 0 s, child-compiler-build 0 s, parent 11 s, legacy 61 s, behavior 23 s, restored 136 s, strings-model 0 s); `python3 tests/structural.py`, `bash assembler/check-step.sh` (43 s), and `bash platform/check-platform.sh` (0.5 s) passed. PR #130 CI run `53248584069` at head `6668a04ebe5dcccc06556589b34f1480a6cfa6bd` (all green): `check` 04:31:57Z to 04:41:30Z = 573 s (9m33s; Build assembler 38 s, Assembler gate 111 s, Install Valgrind 18 s, Behavioral gate 384 s, other steps 22 s), `platform-arm64` 04:31:52Z to 04:34:39Z = 167 s (2m47s; Build assembler 36 s, Assembler gate 112 s, Platform gate 2 s, other steps 17 s); both below the 14m00s F072 warning reference, 16m00s 80% ceiling, and 15-minute platform timeout. The follow-up record commit's own CI run is verified on the forge. Parent tier #129 CI run `53238466494` at head `65d2ff7a63ebe725fcf0c6170190a64946660f85` recorded `check` 712 s (11m52s; Build assembler 46 s, Assembler gate 140 s, Install Valgrind 12 s, Behavioral gate 492 s, other steps 22 s) and `platform-arm64` 94 s (1m34s), both below the 14m00s F072 warning reference, 16m00s 80% ceiling, and 15-minute platform timeout; no CI job, timeout, or assertion is changed. F049 and F070 remain `carried`; T-C3 remains `not met`; F098 remains `open`; F099 records the fresh residual `fnTableNew` 1/16 and the unresolved 24-byte excess. Falsifier: fixed-point divergence, parent/child output or CLIF difference, any engine row over `delta * 1000 <= parent`, fixed-probe/per-cycle/self reduction differing from the attributed stage 2 cells/arrays plus registry/source delta, Valgrind invalid access/double free or leak-arm failure, a whole-compiler leak claim from `--leak-check=no`, or a fire-on-fault arm failing or accepted.


## Historical compiler-lifetime-elab-structures tier record

Tier `compiler-lifetime-elab-structures` is compiler/source stage 3a on parent `tier/compiler-lifetime-emit-structures` at commit `68af2f86b0d035fca3054ca9f8bb1538ab4b6aed` (annotated tag `tier/compiler-lifetime-emit-structures`, seed 2,512,989 bytes sha256 `beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75`). It changes `current/lib/cmp/elab.talma` only and emits `current/frozen.clif`; `current/src/compiler.talma`, `current/lib/cmp/emit.talma`, `current/lib/cmp/loader.talma`, and `tests/fixtures/current/multi_compile_driver.talma` stay byte-identical and public export `elaborate` is unchanged. It adds one per-elaboration phase-local scope owner registry in `elaborate` (`elab.talma:1051`, owner at `:1055`): `scopeExtend` (`:104`) records each fresh 24-byte 3-tuple `(parent, np, nl)` scope cell once in the owner list through `listPush`; `scopeFreeOwnedGo` (`:109`) and `scopeFreeOwned` (`:116`) free each recorded cell once by value without dereferencing it, then free the registry final backing block and state cell before `elaborate` returns; registry net live is zero. The owner handle is threaded only through `elab.talma` scope creators and helpers: `scopeFromParamsGo` (`:308`), `elabExpr` (`:320`), `elabForm` (`:339`), `elabFormGo` (`:348`), `elabLambda` (`:429`), `elabLambdaRec` (`:463`), `elabDestructureLet` (`:498`), `destructScopeExtend` (`:513`), `elabLet` (`:537`), `elabIf` (`:559`), `elabSwitch` (`:568`), `elabCases` (`:582`), `elabCasesGo` (`:586`), `elabOneCase` (`:595`), `matchScopeExtend` (`:669`), `elabMatchArm` (`:732`), `elabMatchArms` (`:774`), `elabMatch` (`:809`), `elabTuple` (`:856`), `elabArgs` (`:863`), `elabGetfield` (`:872`), `elabBuiltin` (`:896`), `elabCall` (`:933`), `elabCallIndirectVar` (`:966`), `elabDefnBody` (`:1021`), and `elaboratePass2` (`:1068`). Parent handles and `np`/`nl` name slices remain borrowed views and are never freed through a scope cell; no scope handle escapes into `Term`, `Surface`, `Program`, `DefnEntry`, or a returned `vt`; trap paths (`lexDie` fatal exits) are noreturn and need no drop. No new primitive, intrinsic, tag, type, compiler pass, core-IR change, recognizer, or per-call-site ownership special case is added. Other stage 3 sites (`types.talma:658 tEnvExtend`, `rc.talma:828 borrowEnvAdd`, `prelude.talma:373 lowerStringLits`, `names.talma:57-104` synthesis tuples, `data.talma:309 expandDataDecls`, `rc.talma:1331-1339` owned-temp tuples) and stages 4 through 7 remain deferred with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`; `docs/OWNERSHIP_ROOT_DROP.md` and `docs/INDEX.md` are not edited. Destination is source in `current/lib/cmp/elab.talma`; the general destination remains typed core-IR ownership/borrow analysis above `cmp/emit`.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,515,482 bytes, sha256 `70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec`). The parent compiler (built from the materialized parent `tier/compiler-lifetime-emit-structures` seed, binary sha256 `6f4b0136d99e845e556a56da51735ed6a64229635ba9b0645615142b32a12416`, object `.text` 552,111 bytes) emitted `clif_A` from the edited `current/src/compiler.talma` with `-I current/lib`; `clif_A` was written to `current/frozen.clif`, assembled and linked to the child compiler (binary sha256 `43936c066355a57584babac8b793d75c8aeacac29b99b016def11a23e5d520f9`, object `.text` 553,263 bytes); the child emitted `clif_B` and `clif_C` from the same source with `-I current/lib`, equal to `clif_A`; both parent and child self-compile on the same child source emit the seed byte-for-byte. Child `current/lib/cmp/elab.talma` sha256 `7de042175474c50ed772ffa27dfe17ddaa0041ed2b472a7e160c54e826608d16` (52,635 bytes); parent elab sha256 `066b6dcba52770cdab1a44c2727da5b616640a9ad727c508bfd864c6a5d301a7`; `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`; `current/lib/cmp/emit.talma` sha256 `f31d842242489c1b1930b99d3a29c8b0996a2b1f8be4c51e4b1f8eba1fdedd70`; `current/lib/cmp/loader.talma` sha256 `6a0817f621320f88a63334257951c25b3d6f360617d735bb6a371f3f21d71d11`; driver source sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046`.

Engine gate: `bash benchmarks/compiler/run.sh --seed current/frozen.clif --src current/src/compiler.talma --lib current/lib --parent-seed /tmp/talma-elabscope/parent/current/frozen.clif --parent-src current/src/compiler.talma --parent-lib /tmp/talma-elabscope/parent/current/lib --asm assembler/target/release/talma_assembler --parent-asm assembler/target/release/talma_assembler --out /tmp/talma-elabscope/BENCHMARKS_gen.md` passed all seven rows with `delta * 1000 <= parent`, equal parent/child output hashes, and controlled-input output equal to the child seed. No allowance was pre-declared or added after measurement.

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3718188445 | 3721106829 | 2918384 | +0.0785% | `70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec` | `70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec` |
| single M=250 | 56172894 | 56182339 | 9445 | +0.0168% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 116845406 | 116860515 | 15109 | +0.0129% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 247969947 | 247996259 | 26312 | +0.0106% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 48536685 | 48545815 | 9130 | +0.0188% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 103666710 | 103681825 | 15115 | +0.0146% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 220765994 | 220790898 | 24904 | +0.0113% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

Compiler cost (parent `compiler-lifetime-emit-structures` on the same child source vs child `compiler-lifetime-elab-structures`; `#114` = 946,927 source / 1,951,735 CLIF / 414,631 `.text` / 0.219891 s / 161,332 KiB, `#110` = 879,850 / 1,759,195 / 369,111 / 0.197644 / 147,060, `e51451d` = 1,160,006 / 2,535,248 / 552,399 / 0.289794 / 206,792):

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall (s) | 0.208969 | 0.208287 | -0.000682 | -0.33% |
| controlled-input self-compile median wall (s) | 0.208880 | 0.208287 | -0.000593 | -0.28% |
| peak RSS (KiB) | 73264 | 73428 | 164 | +0.22% |
| own-source source bytes | 1169663 | 1171401 | 1738 | +0.15% |
| own-source CLIF bytes | 2512989 | 2515482 | 2493 | +0.10% |
| compiler `.text` bytes | 552111 | 553263 | 1152 | +0.21% |
| source compile rate (bytes/s) | 5597304 | 5623976 | 26672 | +0.48% |
| CLIF compile rate (bytes/s) | 12025655 | 12077000 | 51345 | +0.43% |
| self-compile malloc | 1444925 | 1447299 | 2374 | +0.16% |
| self-compile free | 116930 | 130979 | 14049 | +12.01% |
| self-compile live | 1327995 | 1316320 | -11675 | -0.88% |
| self-compile requested bytes | 69553504 | 69910648 | 357144 | +0.51% |

Cumulative deltas child vs `#114` / `#110` / `e51451d`: source +23.71% / +33.14% / +0.98%; CLIF +28.88% / +42.99% / -0.78%; `.text` +33.44% / +49.89% / +0.16%; wall -5.28% / +5.38% / -28.13%; peak RSS -54.49% / -50.07% / -64.49%. Per-tier source +0.15% and CLIF +0.10% growth and `e51451d`-relative source +0.98% and CLIF -0.78% growth stay inside the 10% per-tier and 20% cumulative review triggers; no approval decision is triggered. Rates derive from own-source source/CLIF bytes and median wall: parent 1,169,663 / 0.208969 = 5,597,304 bytes/s and 2,512,989 / 0.208969 = 12,025,655 bytes/s; child 1,171,401 / 0.208287 = 5,623,976 and 2,515,482 / 0.208287 = 12,077,000. No benchmark timing threshold or CI timing assertion is introduced.

Parent/child lifetime evidence under the recorded interposer (`tests/fixtures/compiler-lifetime/interposer.c` sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`, built `interposer.so` sha256 `9509baedeff0bc140490325bd9308a205a957bd96bee2560716967ced173abf5`), normalized compiler path `/tmp/talma-elabscope/normalized/compiler`, `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`, relative `-I current/lib` and source paths, and two runs per side (full tables in `docs/PROFILE_COMPILER_LIFETIME.md`): fixed-probe live blocks / live requested bytes parent 8,797 / 314,504 to child 8,722 / 312,704, exact reduction 75 scope cells / 1,800 bytes; parent scopeExtend 75/1,800, child 0; requested delta +1,944 is 5 registry mallocs (state 24 + backings 128 + 256 + 512 + 1,024), freed delta +3,744 is 1,800 cells plus 1,944 registry, child free count 774 = parent 694 + 75 + 5, peak 427,912 vs 429,712, zero invalid/double free. Same-child-source self-compile fresh parent 1,330,101 / 50,122,056 (scopeExtend 13,781 / 330,744) to child 1,316,320 / 49,791,312, exact live delta 13,781 / 330,744; registry 12 mallocs / 262,040 bytes (state 24 + backings 128 through 131,072) net zero; child request/free deltas +262,040 / +592,784 and peak 58,133,992 vs 58,464,736. Pre-edit parent on current tree 1,327,995 / 50,040,328 with scopeExtend 13,738 / 329,712; source delta editing `elab.talma` is +2,106 / +81,728 (scope-attributed +43 / +1,032, non-scope +2,063 / +80,696); fresh parent scopeExtend 13,738 / 329,712 differs from the recorded design self bucket 13,586 / 326,064 by +152 / +3,648 attribution delta at `68af2f86`; measured child equals 1,327,995 + 2,106 - 13,781 = 1,316,320 and 50,040,328 + 81,728 - 330,744 = 49,791,312. The design projected child 1,314,409 / 49,714,264 differs by +1,911 / +77,048 = source delta 2,106/81,728 minus (fresh scope edited 13,781/330,744 minus recorded bucket 13,586/326,064); neither the design record nor the F099 residual is smoothed.

Multi-compile N=6: parent driver source rebuilt from parent state (`tests/fixtures/current/multi_compile_driver.talma`, sha256 `6501b294...`), parent driver CLIF 2,513,248 bytes sha256 `156585d5...`; child driver CLIF 2,515,741 bytes sha256 `e590386ed9121a798210cd7f7bbec6ab9924706e961469b65bfab1a672e8710c`; every cycle 0 through 6 emitted 16,491 bytes sha256 `3093e6d8...` equal to direct compile; two runs per side recorded identical allocation and output fields (peak RSS varied at most 24 KiB parent and 224 KiB child). Parent cycle 0 live 8,802 / 412,920 and cycle 6 live 61,578 / 2,299,752; child cycle 0 live 8,727 / 411,120 and cycle 6 live 61,053 / 2,287,152; per-cycle growth drops from 8,796 / 314,472 to 8,721 / 312,672, exact 75 / 1,800 removal; live blocks, live requested bytes, and peaks rise every cycle, so T-C3 remains `not met`; no steady-state claim is made.

Valgrind `--leak-check=no --error-exitcode=99` reports exit 0 and `ERROR SUMMARY: 0 errors from 0 contexts` for child fixed probe (in use at exit 312,704 bytes / 8,722 blocks, output 16,491 bytes sha256 `3093e6d8...`) and child driver two cycles (in use at exit 938,016 bytes / 26,163 blocks, cycles 0..2 equal direct compile). `--leak-check=full --show-leak-kinds=all` summaries: parent fixed probe in use 314,504 / 8,797, definitely lost 64,064 / 2,959, indirectly lost 250,440 / 5,838; child fixed probe in use 312,704 / 8,722, definitely lost 63,536 / 2,937, indirectly lost 249,168 / 5,785; child driver two cycles in use 938,016 / 26,163, definitely lost 190,512 / 8,808, indirectly lost 747,504 / 17,355; possibly lost 0, still reachable 0, suppressed 0. Definite-plus-indirect reduction from parent to child fixed probe is 1,800 bytes / 75 blocks matching the measured live delta. `--leak-check=no` covers invalid access only; full summaries include remaining follow-up classes and trap exits; no whole-compiler leak claim is made.

`bash benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal outputs at all three sizes in 11 s; runtime sources and workload CLIF are unchanged, so the `## Workloads` section remains the last measured parent-tier workload record and no workload timing rows were regenerated. The `elab-scope-lifetime` suite adds 11 positive and 4 fire-on-fault arms in `tests/fixtures/elab-scope/` (positive fixture exercising function parameters, single and destructured let binders, lambda parameters, `fn-rec` self binding, match/pattern binders, and nested shadowing; parent interposer 5,553/200,368 to child 5,493/198,928 with exact 60 scope cells / 1,440 bytes removed; `nm -n` parent `scopeExtend` 60/1,440 and child 0; error diagnostic parity; ledger/seed/source/export provenance; parent/child self-compile seed equality; fixed-probe 8,797/314,504 to 8,722/312,704 with exact 75/1,800 removal; self-compile attribution 1,330,101/50,122,056 to 1,316,320/49,791,312 with exact 13,781/330,744 removal; multi-compile N=6; Valgrind probe/driver2/full summaries; removed free leaks 75 cells / 1,800 bytes to 8,797/314,504 with registry net zero and parent attribution 75/1,800; duplicated free yields interposer `double_free` 75 and Valgrind `Invalid free`; stale scope cell yields Valgrind `Invalid read/write`; early registry release yields Valgrind `Invalid read/write`), measured 7 s isolated local. Existing `compiler-lifetime`, `emit-lifetime`, `emit-pair-lifetime`, `raw-scratch-lifetime`, `loader-pair-lifetime`, and `emit-structure-lifetime` suites preserve all 6/6, 6/5, 6/5, 9/13, 10/4, and 11/4 arms with provenance-only child count updates (fixed probe 8,722/312,704, per-cycle growth 8,721/312,672, fault deltas preserved, positive and driver CLIF counts updated for the stage 3a child baseline). Local `bash tests/check.sh` passed in 240 s with 966 positive / 627 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 776/240, strings-model 6/3; section durations structural 1 s, child-compiler-build 0 s, parent 11 s, legacy 61 s, behavior 23 s, restored 144 s, strings-model 0 s); `python3 tests/structural.py`, `bash assembler/check-step.sh` (43 s), and `bash platform/check-platform.sh` passed. PR #131 CI run `53256102809` at implementation head `0724686d28e8afc3f627e622a85bd7c88e24a4dd` (all green): `check` 05:47:23Z to 05:58:06Z = 643 s (10m43s; Build assembler 37 s, Assembler gate 109 s, Install Valgrind 15 s, Behavioral gate 461 s, other steps 21 s), `platform-arm64` 05:47:25Z to 05:49:55Z = 150 s (2m30s; Build assembler 33 s, Assembler gate 99 s, Platform gate 2 s, other steps 16 s); both below the 14m00s F072 warning reference, 16m00s 80% ceiling, and 15-minute platform timeout; check grew +70 s against parent #130 implementation head `53248584069` (573 s -> 643 s), within the expected +30-90 s. The follow-up record commit CI run is verified on the forge.


## compiler-lifetime-rc-scratch tier record

Tier `compiler-lifetime-rc-scratch` is compiler/source stage 3b on parent `tier/compiler-lifetime-elab-structures` at commit `5fe462e30ee8497d203afaced56edb7871a7e4b6` (parent seed 2,515,482 bytes sha256 `70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec`). It changes `current/lib/cmp/rc.talma` only and emits `current/frozen.clif`; `current/src/compiler.talma`, `current/lib/cmp/elab.talma`, `current/lib/cmp/emit.talma`, `current/lib/cmp/loader.talma`, and the multi-compile driver source stay byte-identical, and public exports `captureRewriteDefns` and `liftLambdas` are unchanged. It adds one RC phase-local owner registry in `captureRewriteDefns` (`rc.talma:40`, `owner = (listNew 16)` at `:52`): `rcOwnerPush` (`:20`) records each fresh `borrowEnvAdd` chain cell once (`:857`, callers `seedBorrowEnv` `:575` and `crwLetNormal` `:1532`) and each fresh `ownedTempName` (`:1360`) and `ownedTempEntry` (`:1367`) tuple once through the `litCollect` (`:1405`) and `wrapLitCall` (`:1488`) chain; `rcFreeOwnedGo` (`:24`) frees each recorded cell once by value without dereferencing fields, `rcFreeOwned` (`:31`) frees the registry final backing block and state cell, and `captureRewriteDefns` calls it after `crwDefns` and before returning (`:62`); registry net live is zero. The owner handle is threaded only through `rc.talma` internal functions (`crwDefns`, `crwTerm`, `crwTermArgs`, `crwTermArgsGo`, `crwTermCases`, `crwTermCasesGo`, `crwLetNormal`, `seedBorrowEnv`, `litCollect`, `wrapLitCall`, `ownedTempEntry`, `ownedTempName`); parent handles and name slices remain borrowed; the `entries` list state/backing stays for stage 7; `litTempName`/`litTempEntry` tuples, graph arrays, buffers, and existing owners are not freed. All other stage 3 sites (`types.talma:658 tEnvExtend`, `prelude.talma:373 lowerStringLits`, `names.talma:57-104`, `data.talma:309 expandDataDecls`) and stages 4 through 7 remain deferred with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`. No new primitive, intrinsic, tag, type, pass, core-IR change, recognizer, or per-call-site ownership special case is added. T-C3 remains `not met`; F049 and F070 remain `carried`; F098, F099, and F100 remain `open`. `docs/OWNERSHIP_ROOT_DROP.md` and `docs/INDEX.md` are not edited.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,517,853 bytes, sha256 `0c27e679f9207f69430dd6343d1d7263dbece0cf2f958ceed4685012bc399eca`). Parent seed 2,515,482 bytes sha256 `70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec`; parent compiler built from the materialized `tier/compiler-lifetime-elab-structures` seed has binary sha256 `43936c066355a57584babac8b793d75c8aeacac29b99b016def11a23e5d520f9` and object `.text` 553,263 bytes; it emitted `clif_A` from the edited `current/src/compiler.talma` with relative `-I current/lib`, and `clif_A` was written to `current/frozen.clif`. Child compiler assembled and linked from that seed has binary sha256 `a18048cd227be3f3d7875230cda062ba0f357164913bea031cefdbf9822ec013` and object `.text` 554,535 bytes; it emitted `clif_B` and `clif_C` equal to `clif_A`; parent and child self-compile on the same child source both emit the seed byte-for-byte. Child `current/lib/cmp/rc.talma` sha256 `2dd6f7cc7e5c014794550943e9c0cd2674957522f2415ca43c65f9db25c95b46` (123,703 bytes); parent rc sha256 `bd232a85d6dfe710c345373be7196ae72f85b893b435b6820fc46b45b421b8ba` (121,969 bytes); `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`, `elab.talma` sha256 `7de042175474c50ed772ffa27dfe17ddaa0041ed2b472a7e160c54e826608d16`, `emit.talma` sha256 `f31d842242489c1b1930b99d3a29c8b0996a2b1f8be4c51e4b1f8eba1fdedd70`, `loader.talma` sha256 `6a0817f621320f88a63334257951c25b3d6f360617d735bb6a371f3f21d71d11`, and driver source sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` are unchanged.

Engine gate: `bash benchmarks/compiler/run.sh --seed current/frozen.clif --src current/src/compiler.talma --lib current/lib --parent-seed /tmp/talma-rcscratch/parent/current/frozen.clif --parent-src current/src/compiler.talma --parent-lib /tmp/talma-rcscratch/parent/current/lib --asm assembler/target/release/talma_assembler --parent-asm assembler/target/release/talma_assembler --out /tmp/talma-rcscratch/BENCHMARKS_gen.md` passed all seven rows with `delta * 1000 <= parent`, equal parent/child output hashes, and controlled-input output equal to the child seed. No allowance was pre-declared or added after measurement.

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3730496617 | 3731477616 | 980999 | +0.0263% | `0c27e679f9207f69430dd6343d1d7263dbece0cf2f958ceed4685012bc399eca` | `0c27e679f9207f69430dd6343d1d7263dbece0cf2f958ceed4685012bc399eca` |
| single M=250 | 56182339 | 56199340 | 17001 | +0.0303% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 116860515 | 116892281 | 31766 | +0.0272% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 247996259 | 248058255 | 61996 | +0.0250% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 48545815 | 48563030 | 17215 | +0.0355% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 103681825 | 103714441 | 32616 | +0.0315% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 220790898 | 220854280 | 63382 | +0.0287% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

Compiler cost (parent `compiler-lifetime-elab-structures` on the same child source vs child `compiler-lifetime-rc-scratch`; `#114` = 946,927 source / 1,951,735 CLIF / 414,631 `.text` / 0.219891 s / 161,332 KiB, `#110` = 879,850 / 1,759,195 / 369,111 / 0.197644 / 147,060, `e51451d` = 1,160,006 / 2,535,248 / 552,399 / 0.289794 / 206,792):

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall (s) | 0.210000 | 0.210441 | +0.000441 | +0.21% |
| controlled-input self-compile median wall (s) | 0.209859 | 0.210441 | +0.000582 | +0.28% |
| peak RSS (KiB) | 72,332 | 73,892 | +1,560 | +2.16% |
| own-source source bytes | 1,171,401 | 1,173,135 | +1,734 | +0.15% |
| own-source CLIF bytes | 2,515,482 | 2,517,853 | +2,371 | +0.09% |
| compiler `.text` bytes | 553,263 | 554,535 | +1,272 | +0.23% |
| source compile rate (bytes/s) | 5,578,100 | 5,574,650 | -3,450 | -0.06% |
| CLIF compile rate (bytes/s) | 11,978,486 | 11,964,650 | -13,836 | -0.12% |
| self-compile malloc | 1,447,298 | 1,449,224 | +1,926 | +0.13% |
| self-compile free | 130,978 | 131,543 | +565 | +0.43% |
| self-compile live | 1,316,320 | 1,317,681 | +1,361 | +0.10% |
| self-compile requested bytes | 69,910,520 | 69,993,816 | +83,296 | +0.12% |

Cumulative deltas child vs `#114` / `#110` / `e51451d`: source +23.89% / +33.33% / +1.13%; CLIF +29.01% / +43.13% / -0.69%; `.text` +33.74% / +50.24% / +0.39%; wall -4.30% / +6.47% / -27.38%; peak RSS -54.20% / -49.75% / -64.27%. Per-tier source +0.15% and CLIF +0.09% growth and `e51451d`-relative source +1.13% and CLIF -0.69% growth stay inside the 10% per-tier and 20% cumulative review triggers; no approval decision is triggered. Rates derive from own-source source/CLIF bytes and median wall: parent 1,171,401 / 0.210000 = 5,578,100 bytes/s and 2,515,482 / 0.210000 = 11,978,486 bytes/s; child 1,173,135 / 0.210441 = 5,574,650 and 2,517,853 / 0.210441 = 11,964,650. No benchmark timing threshold or CI timing assertion is introduced.

Parent/child lifetime evidence under the recorded interposer (`tests/fixtures/compiler-lifetime/interposer.c` sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`, built `interposer.so` sha256 `9509baedeff0bc140490325bd9308a205a957bd96bee2560716967ced173abf5`), `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`, one normalized compiler path, relative `-I current/lib` paths, and two runs per side (full tables in `docs/PROFILE_COMPILER_LIFETIME.md`):

| measurement | parent | child | delta |
|---|---:|---:|---:|
| fixed-probe live blocks / live requested bytes | 9,496 / 485,712 requested, live 8,722 / 312,704 | 9,498 / 485,864 requested, live 8,722 / 312,704 | live 0 / 0; malloc/free +2 / +2; requested/freed +152 / +152; peak 0 |
| fixed-probe malloc / free | 9,496 / 774 | 9,498 / 776 | +2 / +2 |
| self-compile live blocks / live requested bytes (edited source) | 1,318,048 / 49,858,056 | 1,317,681 / 49,849,248 | -367 / -8,808 |
| self-compile pre-edit parent baseline | 1,316,320 / 49,791,312 | not applicable | source delta to parent edited +1,728 / +66,744 |
| self-compile malloc / free | 1,449,215 / 131,167 | 1,449,222 / 131,541 | +7 / +374 |
| self-compile requested / freed requested / peak requested | 69,985,472 / 20,127,416 / 58,200,912 | 69,993,560 / 20,144,312 / 58,192,104 | +8,088 / +16,896 / -8,808 |
| multi-compile N=6 per-cycle live growth | 8,721 / 312,672 | 8,721 / 312,672 | 0 / 0 |

Fixed probe: parent and child both emit 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`; parent live 8,722 blocks / 312,704 bytes, child live 8,722 / 312,704, live delta 0 / 0; parent malloc 9,496 free 774 requested 485,712 freed 173,008 peak 427,912, child malloc 9,498 free 776 requested 485,864 freed 173,160 peak 427,912. The +2 mallocs / +2 frees / +152 requested / +152 freed bytes are one `listNew 16` registry (state 24 plus initial backing 128) allocated and freed during the probe compile; no target class cell is live on the probe; two runs per side recorded identical allocation and output fields. `nm -n` attribution on both sides leaves only excluded `D$$cmp_2frc$$crwTermArgs` 143/2,672 and zero live `borrowEnvAdd`, `ownedTempEntry`, or `ownedTempName`.

Positive fixture `tests/fixtures/rc-scratch/positive.talma` exercises borrow-classified tracked `Box` parameters and a `TLet` alias (`borrowEnvAdd` 5/120) plus one fresh owned producer passed to a borrow-classified parameter (`ownedTempEntry` 1/32 and `ownedTempName` 1/16); parent interposer live 3,630 blocks / 133,000 bytes to child 3,623 / 132,832 (exact 7 cells / 168 bytes; child malloc 4,031 free 408 requested 232,840 freed 100,008 live requested 132,832 peak 210,376; parent malloc 4,029 free 399 requested 232,688 freed 99,688 peak 210,544; zero invalid/double free; two runs per side identical). Child CLIF equals parent CLIF (7,704 bytes sha256 `7402fda6d797ba3eddaed38877f75c8b686648cee77eec18348d4243327add81`), expected stdout `rc scratch ok\n`, exit 0; error fixture `tests/fixtures/rc-scratch/error.talma` gives exit 1 and `unbound variable` diagnostic parity.

Self-compile on the same child source (`current/src/compiler.talma`, relative `-I current/lib`): pre-edit parent baseline on the unedited current source is 1,316,320 blocks / 49,791,312 bytes (malloc 1,447,297 free 130,977 requested 69,910,392 freed 20,119,080 peak 58,133,992) with fresh `nm -n` target attribution `borrowEnvAdd` 259/6,216, `ownedTempEntry` 54/1,728, `ownedTempName` 54/864 = 367/8,808, matching the design recorded buckets exactly. Editing `rc.talma` raises the parent-on-edited-source total to 1,318,048 / 49,858,056, a source delta of +1,728 / +66,744 (RC-attributed `crwTermArgs` +16 / +984; non-RC +1,712 / +65,760), with target attribution unchanged. Child measures 1,317,681 / 49,849,248 (malloc 1,449,222 free 131,541 requested 69,993,560 freed 20,144,312 peak 58,192,104), exact live delta -367 / -8,808; child target symbols are zero; registry mallocs +7 / +8,088 requested (state 24 plus initial backing 128 plus growth backings 256, 512, 1,024, 2,048, 4,096) and frees +7 net live zero; child free count +374 = 367 cells plus 7 registry; freed requested +16,896 = 8,808 cells plus 8,088 registry. Measured child equals 1,318,048 - 367 = 1,317,681 and 49,858,056 - 8,808 = 49,849,248; output is 2,517,853 bytes sha256 `0c27e679...` for both.

Multi-compile N=6: parent driver CLIF 2,515,741 bytes sha256 `e590386ed9121a798210cd7f7bbec6ab9924706e961469b65bfab1a672e8710c`, child driver CLIF 2,518,112 bytes sha256 `b9efa23f14f71a938180e792c53028d9ea05ce933dfef5c6cfbb766517cec4c7`; every cycle 0 through 6 emits 16,491 bytes sha256 `3093e6d8...` equal to direct compile; two runs per side recorded identical allocation and output fields. Parent and child per-cycle live growth both 8,721 blocks / 312,672 bytes (delta 0 / 0); child cycle 0 live 8,727 / 411,120 and cycle 6 live 61,053 / 2,287,152, with child malloc/free overhead +2/+2 and requested +152 per cycle from the registry; live blocks, live requested bytes, and peaks rise every cycle, so T-C3 remains `not met`; no steady-state claim is made.

Valgrind: `--leak-check=no --error-exitcode=99` reports exit 0 and `ERROR SUMMARY: 0 errors from 0 contexts` for child fixed probe (in use at exit 312,704 bytes / 8,722 blocks, output 16,491 bytes sha256 `3093e6d8...`) and child driver two cycles (in use at exit 938,016 bytes / 26,163 blocks, cycles 0..2 equal direct compile). `--leak-check=full --show-leak-kinds=all` summaries: parent fixed probe in use 312,704 / 8,722, definitely lost 63,536 / 2,937, indirectly lost 249,168 / 5,785, possibly lost 0, still reachable 0, suppressed 0; child fixed probe identical 312,704 / 8,722, definitely lost 63,536 / 2,937, indirectly lost 249,168 / 5,785; child driver two cycles in use 938,016 / 26,163, definitely lost 190,512 / 8,808, indirectly lost 747,504 / 17,355. Definite-plus-indirect reduction from parent to child fixed probe is 0 bytes / 0 blocks, matching the measured probe live delta 0 / 0. Remaining follow-up classes and trap exits stay retained; no whole-compiler leak claim is made.

`bash benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal outputs at all three sizes in 10.8 s; runtime sources and workload CLIF are unchanged, so the `## Workloads` section remains the last measured parent-tier workload record and no workload timing rows were regenerated. The `rc-scratch-lifetime` suite adds 11 positive and 4 fire-on-fault arms in `tests/fixtures/rc-scratch/` (positive fixture, positive interposer exact 3-class attribution, error diagnostic parity, ledger/seed/source/public-export provenance, parent/child self-compile seed equality, fixed probe 0/0 live delta plus registry overhead, self-compile attribution and source/registry delta, multi-compile N=6, Valgrind probe/driver2/full summaries; fault arms: removed registry free leaks all 7 positive-fixture cells / 168 bytes with interposer exact 3-class attribution, duplicated registry free yields `double_free` 7 and Valgrind `Invalid free`, immediate `borrowEnvAdd` free yields Valgrind `Invalid read`/`Invalid write`, registry freed before `crwDefns` yields Valgrind `Invalid read`/`Invalid write`). Existing `compiler-lifetime`, `emit-lifetime`, `emit-pair-lifetime`, `raw-scratch-lifetime`, `loader-pair-lifetime`, `emit-structure-lifetime`, and `elab-scope-lifetime` suites preserve 6/6, 6/5, 6/5, 9/13, 10/4, 11/4, and 11/4 arms with provenance-only child count updates and preserved fault deltas.

Local gates: `python3 tests/structural.py` passed in 0 s with 21 positive / 101 fault arms; `bash assembler/check-step.sh` passed in 43 s; `bash platform/check-platform.sh` passed in 0.5 s; `bash tests/check.sh` passed in 247 s with 977 positive / 631 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 787/244, strings-model 6/3; section durations structural 0 s, child-compiler-build 0 s, parent 12 s, legacy 61 s, behavior 23 s, restored 151 s, strings-model 0 s); new `rc-scratch-lifetime` suite records 11 positive / 4 fault arms. PR #132 CI run `53261373487` at implementation head `fffda21c14211365f7d06bc6c15566fb744cb17f` (all green): `check` 06:39:58Z to 06:50:20Z = 622 s (10m22s; Build assembler 38 s, Assembler gate 116 s, Install Valgrind 26 s, Behavioral gate 419 s, other steps 23 s), `platform-arm64` 06:39:52Z to 06:41:26Z = 94 s (1m34s; Build assembler 18 s, Assembler gate 59 s, Platform gate 1 s, other steps 16 s); both below the 14m00s F072 warning reference, 16m00s 80% ceiling, and 15-minute platform timeout. No CI job, timeout, or assertion is changed.

## trusted-boundary-stage-a tier record

Tier `trusted-boundary-stage-a` is compiler/source Layer 1 stage a on parent `tier/stage3c-stop-record` at commit `8b9943ccade487a326b7f5515af1e8c5d0ca56ef` (parent seed 2,517,853 bytes sha256 `0c27e679f9207f69430dd6343d1d7263dbece0cf2f958ceed4685012bc399eca`). It changes `current/lib/cmp/loader.talma` and `current/lib/cmp/bytes.talma` and emits `current/frozen.clif` (2,674,546 bytes, sha256 `8c4bce7a430900034a1df9eb1431904fc4427f3724ae406eb4f428273c0799a7`); `current/src/compiler.talma`, `current/lib/cmp/emit.talma`, `current/lib/cmp/elab.talma`, `current/lib/cmp/typecheck.talma`, assembler, libraries, and workload sources stay byte-identical. The loader parses and validates the exact first-form `(trusted)` marker for file and stdin roots, records one boolean trust attribute at module record offset 128 (record widened from 16 to 17 words with the matching release path), and rejects duplicate, non-first, nested, and nonzero-arity markers with `trusted marker must be the first top-level form and appear once`. For unmarked modules outside the temporary source-level allowance it checks the stage-a raw constructs: raw pointer types (`ptr in module <name>`), pointer arithmetic (`<op>`), raw loads and stores (`<op>`), `addrOf`, `extern` declarations and calls (`<name>`), allocator calls `malloc`/`free` (`<name>`), and builtins whose signature takes or returns `ptr` (`<name>`). Pointer provenance for pointer arithmetic follows direct binders, destructuring `let` binders, match variant-field binders, `tuple` construction, and `getField` chains, including nested tuples and merged `if`/`switch`/`match` results; nested `ptr` types inside `FnType` are checked recursively. User calls to compiler-known prelude externs `exit` and `memcpy` reject with `extern call requires trusted module: <name>` (and `malloc`/`free` calls reject through the allocator-call arm); generated prelude and synthesized data forms remain exempt because the check runs on loaded module forms before injection. Root keys match only exact repository-relative paths for the four repository prefixes (`tests/fixtures/`, `benchmarks/workloads/`, `benchmarks/strings/`, `arcs/prereqs/lib/`) or the exact `src/compiler.talma` suffix; unmatched roots use their full path and fail closed with no basename fallback. The allowance is a source-level constant with 59 exact module identities and 577 exact root identities: 536 `tests/fixtures/` fixture paths, 21 `benchmarks/strings/` model paths, 10 `benchmarks/workloads/` paths, 4 `arcs/prereqs/lib/` model paths, `current/src/compiler.talma`, and 9 fixed harness identities (7 compiler-engine generated fixtures and 2 parent-workload generated sources under `tests/fixtures/harness/`). No stdin blanket entry and no scratch-basename entries exist; harness-generated raw stdin and child-only scratch inputs carry the first-form `(trusted)` marker, and raw copies of repository workloads under scratch trees use canonical repository-relative identities. Compiler-injected prelude, synthesized data accessors/walkers, and other generated forms are exempt because the check runs on loaded module forms before injection; unmarked user forms stay checked. Stage-a limits: no existing module is marked trusted; checked-API migration, trusted-set marking, safe-workload migration, allowance shrink, and default enforcement flip are stages b/c; the public-signature rule `raw signature is trusted-only: <name>` is deferred; `loadPtr` is covered by the raw memory-operation arm and no non-memory builtin signature returns `ptr`; there are no surface local type annotations.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,674,546 bytes, sha256 `8c4bce7a430900034a1df9eb1431904fc4427f3724ae406eb4f428273c0799a7`). Parent compiler built from materialized `tier/stage3c-stop-record` seed has binary sha256 `a18048cd227be3f3d7875230cda062ba0f357164913bea031cefdbf9822ec013` and object `.text` 554,535 bytes; child compiler built from the new seed has binary sha256 `0bcc40d9a17a68f3f87e7c51605aa62c9d24cb48aa53a7eb7c92e6ca294eda8e` and object `.text` 577,959 bytes. `current/lib/cmp/loader.talma` sha256 `078617a64ee1421e1f5a171ea4104ed76ff29360a8d71cf777e427ae89744f8b`; `current/lib/cmp/bytes.talma` sha256 `88e7ea47c12650d2cb720d45b46130ed5dca8f0da8935843bf8ce6543fd78721`; `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2` and driver source sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` are unchanged. Parent and child compilers emit byte-identical CLIF for the fixed probe (`k14_select_probe.talma`, 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`) and all five raw and five safe workload sources; raw/safe workload parity `bash benchmarks/workloads/run.sh --check` passed all three sizes for all five workloads in 11 s.

The recorded compiler protocol command was `bash benchmarks/compiler/run.sh --seed current/frozen.clif --src current/src/compiler.talma --lib current/lib --parent-seed /tmp/talma-parent-baseline/current/frozen.clif --parent-src /tmp/talma-parent-baseline/current/src/compiler.talma --parent-lib /tmp/talma-parent-baseline/current/lib --asm assembler/target/release/talma_assembler --parent-asm assembler/target/release/talma_assembler --out /tmp/tb-final-record.md`. Conditions recorded in the compiler section: host `hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, cc/gcc 15.2.1 20260604, Valgrind 3.28.1, 4 GB virtual-memory and 60 s compile caps (32 GB and 120 s Callgrind), one normalized compiler pathname, N=9 after one warm-up, quiet check passed, loadavg `0.48 0.62 0.61`, CPU frequency 5536.593 MHz, empty-process floor 0.000933 s. Callgrind measures guest `Ir` only and includes process startup; wall medians are recorded cost, not a gate; single-run wall variance applies.

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3943006159 | 3943848874 | 842715 | +0.0214% | `8c4bce7a430900034a1df9eb1431904fc4427f3724ae406eb4f428273c0799a7` | `8c4bce7a430900034a1df9eb1431904fc4427f3724ae406eb4f428273c0799a7` |
| single M=250 | 56200164 | 56224492 | 24328 | +0.0433% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 116893105 | 116939732 | 46627 | +0.0399% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 248059065 | 248150218 | 91153 | +0.0367% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 48564757 | 48610132 | 45375 | +0.0934% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 103718472 | 103807798 | 89326 | +0.0861% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 220865348 | 221042543 | 177195 | +0.0802% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

Engine gate: all seven rows pass exact integer `delta * 1000 <= parent` (+0.10%) with equal parent/child output hashes and controlled-input output equal to the child seed sha256; no allowance was pre-declared or added after measurement.

Compiler cost (parent `stage3c-stop-record` on the same child source vs child `trusted-boundary-stage-a`; `e51451d` = 1,160,006 source / 2,535,248 CLIF / 552,399 `.text` / 0.289794 s / 206,792 KiB):

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall (s) | 0.210196 | 0.223101 | 0.012905 | +6.14% |
| controlled-input self-compile median wall (s) | 0.222203 | 0.223101 | 0.000898 | +0.40% |
| peak RSS (KiB) | 73280 | 76276 | 2996 | +4.09% |
| own-source source bytes | 1173135 | 1247988 | 74853 | +6.38% |
| own-source CLIF bytes | 2517853 | 2674546 | 156693 | +6.22% |
| compiler `.text` bytes | 554535 | 577959 | 23424 | +4.22% |
| source compile rate (bytes/s) | 5581148 | 5593825 | 12677 | +0.23% |
| CLIF compile rate (bytes/s) | 11978596 | 11988050 | 9454 | +0.08% |
| self-compile malloc | 1449222 | 1516376 | 67154 | +4.63% |
| self-compile free | 131541 | 136482 | 4941 | +3.76% |
| self-compile live | 1317681 | 1379894 | 62213 | +4.72% |
| self-compile requested bytes | 69993560 | 72718440 | 2724880 | +3.89% |

Cumulative deltas child vs `e51451d`: source +87,982 bytes (+7.58%), CLIF +139,298 bytes (+5.49%), `.text` +25,560 bytes (+4.63%), wall -0.066693 s (-23.01%), peak RSS -130,516 KiB (-63.11%). Instrument limits: the interposer sees libc `malloc`/`free` requested bytes only, not allocation sites or non-libc storage; Valgrind changes execution and does not measure time; Callgrind measures guest `Ir` only; peak RSS includes loader/runtime without phase attribution. The trusted-boundary suite adds 54 positive and 8 fire-on-fault arms: marked positive run, existing allowance raw fixture, unmarked pointer-free module, unmarked non-pointer paths through match/destructuring/tuple/getField with a string prelude, file marker rejections, stdin marker rejections, raw pointer type arms including nested `FnType` parameter and return positions, pointer arithmetic arms including match binder, destructuring `let`, `getField`, and nested `getField`, 8 load/store arms, `addrOf`, extern declaration/call, prelude `exit`/`memcpy` call arms, allocator calls, 6 raw builtin arms, outside-allowance/allowance contrast, raw and marked stdin arms, outside-allowance uniqueness arms for former scratch names and `mod_10/main.talma`, and 6 compiler mutants (raw pointer type rejection, non-first marker acceptance, raw builtin admission, match-field provenance, tuple provenance, prelude extern call). Local gates: `python3 tests/structural.py` passed with 21 positive / 101 fault arms; `bash assembler/check-step.sh` passed in 43 s; `bash platform/check-platform.sh` passed in 1 s; `bash benchmarks/workloads/run.sh --check` passed five workloads at three sizes raw/safe byte-equal in 11 s; `bash tests/check.sh` passed in 256 s with 1031 positive / 639 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 841/252 including 54/8 trusted-boundary arms, strings-model 6/3; section durations structural 0 s, child-compiler-build 0 s, parent 12 s, legacy 63 s, behavior 23 s, restored 158 s, strings-model 0 s). Falsifiers: any marker accepted non-first/duplicate/nested/nonzero arity; any unmarked outside-allowance raw form accepted through an identifier, destructuring, match binder, tuple/getField, nested `FnType`, prelude extern call, or arbitrary former-scratch root name; any allowance module rejected; any mutant not accepted or unmarked child rejection mismatch; any fixed-point, parity, or engine-gate failure; or any existing module marked trusted.

## ## waist-bulk-specialize tier record

Tier `waist-bulk-specialize` is a compiler/waist tier on parent `tier/waist-field-hoist` at commit `54026ae72d1e1cc077a0b85d47d9b36d553079a9`. It changes `current/lib/cmp/bounds.talma` and `current/frozen.clif` only; `current/lib/cmp/emit.talma`, `current/src/compiler.talma`, `assembler/**`, `stdlib/**`, `collections/**`, and workload peer sources are unchanged. The typed core-IR pass above `cmp/emit` admits structurally checked bulk wrapper definitions whose direct non-noreturn extern calls are exclusively the existing bulk extern symbols `memcpy` and `memcmp`, matched by extern symbol identity, under the existing structural checkedness, nonrecursion, capture/closure, return-type, and cost-model rules. Specialized inlined bodies whose callee makes a direct bulk extern call or directly calls a local definition whose body makes one fold pure builtin comparisons, arithmetic, and sound boolean identities plus literal `TIf` branch selection before existing range facts, field-projection hoisting, trap ordering, and extern calls are lowered. Loads, stores, calls, traps, and side-effecting terms are never dropped; out-of-line definitions/symbols, runtime bounds checks, overlap guards, the runtime-zero zero-length branch, exit-136 traps, projection hoisting, signature extension, and `memcpy`/`memcmp` call order are preserved. The pass stays inside the existing `irbAnyTopGuard` branch and adds no new activation class, primitive, intrinsic, type, tag, recognizer, or workload-specific helper; `irbCallerFirstParamOk` (F090), `irbAnyTopGuard`, `irbLowerTrapChains`, and assembler `MAX_CALLEE_INSTRUCTIONS = 64` are unchanged. F096 cleanup remains resolved; F095 and F090 remain open. Optional dedupe of `irbBiMemcpy`/`irbBiMemcmp` against `wbsBiMemcpy`/`wbsBiMemcmp` is deferred to avoid seed and measurement churn.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,535,248 bytes, sha256 `c03eb7b5630392590bceab3236c73030d77e4121c14b89f04c5d5f97af1003b1`). Seven engine rows pass `delta * 1000 <= parent` (+0.10%) with delta 0 and equal parent/child output hashes (`controlled-input self-compile 4,540,946,030`, `single M=250 69,137,268`, `M=500 142,952,944`, `M=1000 303,712,145`, `modules K=10 62,024,674`, `K=20 130,930,325`, `K=40 278,955,078`; controlled-input output equal to the child seed). Compiler cost fields: `.text` 539,111 -> 552,399 bytes (+13,288, +2.46%), own-source source 1,142,759 -> 1,160,006 bytes (+17,247, +1.51%), own-source CLIF 2,483,027 -> 2,535,248 bytes (+52,221, +2.10%), self-compile median wall 0.287500 -> 0.289794 s (+0.80%), controlled-input self-compile median 0.299377 -> 0.289794 s (-3.20%), peak RSS 203,604 -> 206,792 KiB (+1.57%), child interposer malloc/free/live/requested 4,557,978/48,767/4,509,211/162,858,072 (parent 4,474,737/48,355/4,426,382/160,250,288).

### Ten-row Callgrind preflight

Tier `waist-bulk-specialize` preflight at the smallest workload sizes with parent `tier/waist-field-hoist` at commit `54026ae72d1e1cc077a0b85d47d9b36d553079a9`, parent compiler built from `/tmp/tbs-parent/current/frozen.clif` (2,483,027 bytes, sha256 `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358`), child compiler built from `current/frozen.clif` (2,535,248 bytes, sha256 `c03eb7b5630392590bceab3236c73030d77e4121c14b89f04c5d5f97af1003b1`). One normalized pathname `/tmp/tbs-pre/norm/workload`, two Callgrind runs per side, byte-equal native/run-1/run-2 outputs; compile caps `RLIMIT_AS=4000000000` via `ulimit -v 3906250` KiB and 120 s wall timeout (`timeout 60` for compiles), Callgrind caps `RLIMIT_AS=32000000000` via `ulimit -v 31250000` KiB and 120 s wall timeout, no `RLIMIT_CPU`. Instrument: Callgrind guest `Ir`, `PROGRAM TOTALS` from `callgrind_annotate --threshold=100 --inclusive=no`.

| row | profile | size | parent total Ir | child total Ir | delta Ir | relative | output sha256 |
|---|---|---:|---:|---:|---:|---:|---|
| `literal_search` 16000000 | raw | 16000000 | 198463904 | 198463904 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| `dir_walk` 1024 | raw | 1024 | 795753 | 795753 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| `json_filter` 100000 | raw | 100000 | 69659461 | 69659461 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `expr_interp` 500000 | raw | 500000 | 127647173 | 127647173 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `sort_map` 200000 | raw | 200000 | 63530808 | 63530808 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| `literal_search` 16000000 | safe | 16000000 | 19779997 | 19779997 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| `dir_walk` 1024 | safe | 1024 | 1433197 | 1433197 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| `json_filter` 100000 | safe | 100000 | 180751514 | 165344765 | -15406749 | -8.5237% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `expr_interp` 500000 | safe | 500000 | 182154537 | 182154537 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `sort_map` 200000 | safe | 200000 | 140213847 | 140213847 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

Threshold check: combined three safe rows reduce 15,406,749 Ir against predeclared 12,000,000; safe `json_filter` reduces 15,406,749 Ir against predeclared 10,000,000; safe `expr_interp` and `sort_map` are non-increasing (0); raw rows delta 0; two-run identity and byte-equal outputs on all ten preflight rows.

### B and L rows

B-row self `Ir` at safe `json_filter 100000` (two-run identical per side): `bufSetRangeFrom` 24,500,000 -> 0 (-24,500,000), `bufRangeEq` 21,000,035 -> 0 (-21,000,035), `bufFindByte` 0 -> 0, `numFormatI64` 18,547,611 unchanged, `numPutDigitsBack` 16,774,410 unchanged, `numParseMagGo` 157 unchanged, `numParseI64Trap` 39 unchanged, `numParseI64` 0 unchanged; combined B 80,823,388 -> 35,323,353 (-45,500,035, 56.2956%). Safe `expr_interp 500000` and safe `sort_map 200000` B rows are unchanged (`expr_interp` 472, `sort_map` 664). L rows are disjoint and unchanged: workload-call `__memcpy_avx_unaligned_erms` 10,200,059 (700,000 calls), `__memcmp_avx2_movbe` 12,175,248 (600,001 calls), `memchr` 0 in `safe json_filter`; `safe expr_interp` and `safe sort_map` workload-call libc rows 0; L total 22,375,307. Loader startup rows are excluded from L.

Quiet-host parent-mode N=9 workload record (loadavg 1.41 0.86 0.80 1/2043 20849, quiet check passed, empty-process floor 0.000974 s as recorded in workload Conditions above; pre-run `cpu0/scaling_cur_freq` snapshot 624.194 MHz is an idle scaling sample, not a measured timing frequency) records raw largest-size medians `literal_search` 0.096936 s, `dir_walk` 0.011057 s, `json_filter` 0.050904 s, `expr_interp` 0.080840 s, `sort_map` 0.208649 s and safe medians 0.039166 s, 0.010665 s, 0.116927 s, 0.093719 s, 0.281421 s; strict median outcomes S-W1 ahead 0.46x, S-W2 ahead 0.86x, S-W3 behind 2.17x, S-W4 ahead 0.96x (provisional), S-W5 behind 1.07x (provisional), raw T-W1/T-W2/T-W3 not met, T-W4 beat both, T-W5 semi-met, safe C-reference S-W1 beat both and S-W2/S-W3/S-W4/S-W5 not met; no target marked `met`. Pending normal-frequency quiet-host repeat owner `next quiet-host workload record`, trigger `quiet host with normal CPU frequency`.

The `waist-bulk-specialize` suite adds 46 positive and 10 fire-on-fault arms in `tests/fixtures/waist-bulk-specialize/` covering arbitrary names/modules, literal copy/compare specialization, literal arithmetic/boolean identities, literal `TIf` selection, traps, guard-page canary, store-before-trap, TLet/TLambda shadowing, changed handles, identity setters, Buffer ownership interposer/Valgrind balance, projection hoisting, and fire-on-fault mutants for inlining, literal folding, boolean/guard fold, nonconstant condition, shadowed substitution, trap/zero-length order, projection hoisting, and literal branch selection; every behavioral mutant compiles, assembles, links, runs, and fails the observed expectation. Local `bash tests/check.sh` passed in 211 s at measurement head `8d5229a` and 217 s at `7715a6f` with arms structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 717/199, strings-model 6/3 (total 907 positive, 586 fault). Falsifier: a repeat under the recorded conditions showing any raw delta, any safe regression, any threshold miss, non-identical runs, byte-unequal output, or fixed-point/engine/parity/behavior failure.

## waist-field-hoist tier record

Tier `waist-field-hoist` is a compiler/waist tier on parent `tier/waist-bulk-slice` at commit `d93830f13786ab182c1104c099687a457f29ab10`. It changes `current/lib/cmp/bounds.talma` and `current/frozen.clif` only; `current/lib/cmp/emit.talma`, `current/src/compiler.talma`, `assembler/**`, `stdlib/**`, `collections/**`, and workload peer sources are unchanged. The typed core-IR pass above `cmp/emit` now exposes guard-top checked accessors at value-position `TCall` sites (removing the direct-tail value-position skip class for long/ptr-first callers), hoists pure field projections on stable handle bindings with shadow-aware fresh reads and existing binder reuse, keeps stable projection env bindings across stores and calls, removes compiler-generated fresh-binder `TVar` alias `TLet` bindings (user surface aliases stay, preserving cost-rejected fixture sizes and budgets), admits checked identity-return setters under a shadow-aware structural return-parameter check (`irbReturnsParam` tracks shadowed TLet binders), and extends tail-recursive functions with projection parameters so loop headers carry cached fields unchanged, recomputing self-call extra projection arguments from each self call's actual unshadowed handle arguments and applying the same shadow-aware reuse rule to external call sites; no wrapper or helper symbol, primitive, intrinsic, tag, type, recognizer, or workload-specific helper is added, and `irbCallerFirstParamOk` (F090), `irbAnyTopGuard`, `irbLowerTrapChains`, and assembler `MAX_CALLEE_INSTRUCTIONS = 64` are untouched. F096 cleanup removes the unused `wbsBiMemchr` constant and the scan-recognition header comment. The refreshed `d93830f` attribution and quiet-host child-only confirmation are in `docs/PROFILE_STRUCTURAL.md`.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,483,027 bytes, sha256 `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358`). Seven engine rows pass `delta * 1000 <= parent` with delta +1 Ir and equal parent/child output hashes: controlled-input self-compile 4,453,368,080 -> 4,453,368,081; single M=250 69,137,267 -> 69,137,268; M=500 142,952,943 -> 142,952,944; M=1000 303,712,144 -> 303,712,145; modules K=10 62,024,673 -> 62,024,674; K=20 130,930,324 -> 130,930,325; K=40 278,955,077 -> 278,955,078. Compiler cost fields: `.text` 500,655 -> 539,111 bytes (+38,456, +7.68%), own-source source 1,082,634 -> 1,142,759 bytes, own-source CLIF 2,328,069 -> 2,483,027 bytes, self-compile median wall 0.265516 -> 0.285115 s, controlled-input self-compile median 0.285016 -> 0.285115 s, peak RSS 190,188 -> 202,420 KiB, interposer malloc/free/live/requested 4,474,739/48,357/4,426,382/160,250,544 (parent 4,206,639/46,139/4,160,500/151,236,952). Ten-row smallest-size Callgrind preflight two-run identical with byte-equal outputs: raw rows delta 0, safe `literal_search` -19,927 Ir (-0.1006%), `dir_walk` -9,699 Ir (-0.6722%), `json_filter` -2,976,526 Ir (-1.6201%), `expr_interp` -26,999,989 Ir (-12.9091%), `sort_map` -31,406,247 Ir (-18.2999%); combined three safe rows reduce 61,382,762 Ir (predeclared 40,000,000), with `expr_interp` 26,999,989 >= 15,000,000, `sort_map` 31,406,247 >= 20,000,000, and `json_filter` 2,976,526 >= 1,000,000. Quiet-host parent-mode N=9 workload record (loadavg 0.60 0.84 0.87, pre-run `cpu0/scaling_cur_freq` 624.194 MHz, N=9 after one warm-up) gives raw largest-size medians `literal_search` 0.096482 s, `dir_walk` 0.010373 s, `json_filter` 0.050921 s, `expr_interp` 0.081124 s, `sort_map` 0.173975 s and safe medians 0.038826 s, 0.010719 s, 0.124062 s, 0.093304 s, 0.261045 s; mechanical product outcomes S-W1 ahead 0.47x, S-W2 ahead 0.95x, S-W3 behind 2.32x, S-W4 ahead 0.95x, S-W5 behind 1.00x (strict ratio 1.0010x); raw C-reference T-W1/T-W2/T-W3 not met, T-W4 beat both, T-W5 semi-met, S-W1 beat both, S-W2/S-W3/S-W4/S-W5 not met; no target marked `met`; Binary sizes raw deltas -8 bytes all five and safe deltas -8, +4,088, -8, -8, -8 bytes. Condition note: the recorded 624.194 MHz value is the pre-run idle `cpu0/scaling_cur_freq` snapshot, not a measured timing frequency; the quiet check passed, and the deterministic preflight supports the direction of the `expr_interp` and `sort_map` reductions, but the S-W4 ahead 0.95x and S-W5 behind 1.00x (strict ratio 1.0010x) wall labels are provisional pending a repeat on a quiet host at a normal operating frequency (owner: next quiet-host workload record; trigger: a quiet host with normal CPU frequency). The `waist-field-hoist` suite adds 25 positive and 9 fire-on-fault arms covering value-position inlining, projection hoisting and shadowing, changed-handle recursion, external call inside a shadowed handle binder, identity-return setter admission and shadow rejection, trap/canary ordering, F090 narrow-first skip and F096 cleanup, with every behavioral mutant compiling, assembling, linking, running, and failing the observed expectation; full local gate counts are 861 positive / 576 fault arms (`restored` 671/189, `structural` 21/101). F094 remains open with refreshed attribution and preflight evidence; F095 unchanged; F096 resolved; F090 remains open. No timing threshold or CI timing assertion is added.

## waist-bulk-slice tier record

Tier `waist-bulk-slice` is a compiler/waist and runtime tier on parent `tier/waist-checked-range` at commit `0367fe361e921c28230de5dd38e41f7dd1232cc4`. The tier lands one bounded checked slice/range and bulk-operation contract in the typed core-IR pass above `cmp/emit` (`current/lib/cmp/bounds.talma`, applied after `irbLowerTrapChains` inside the existing top-level-guard activation branch) and implements structural rewrites for checked copy and checked compare only through the pass and existing `current/lib/cmp/emit.talma` lowering; checked scan, fold, and sort remain existing one-guard-per-range stdlib shapes preserved by the contract with no pass rewrite or firing claim. It generalizes the `views-bulk-api` library model into one range contract with one bounds check per range consumed through the existing public stdlib signatures. The pass matches extern bulk symbols `memcpy` and `memcmp` by extern symbol identity (`memchr` is declared but unused), has no user function, module, or path recognizer, and adds no new primitive, intrinsic, recognizer, or workload-specific helper. It removes the interim library-only guard-per-call numeric formatting path in `collections/lib/std/num.talma` by selecting the sign path first, validating the destination width once, reading the buffer data once, and writing the sign and digits with `storeI8` inside the validated range; `collections/lib/std/buffer.talma`, `stdlib/lib/std/view.talma`, and `collections/lib/std/scan.talma` keep their one-check-per-range guards, and the pass lowers the checked copy overlap condition structurally (hoisting base identity so the different-base path skips overlap arithmetic while preserving the equal-base trap, zero-length branch, and `memcpy` order) and lowers the checked-range compare result to a direct equality return while keeping the zero-length branch before `memcmp`; checked scan keeps its existing one-guard-per-range, zero-length branch, and guard-before-bulk shape in `collections/lib/std/scan.talma` without a pass rewrite or firing claim. Named cleanup follow-up F096 records removal of the unused `wbsBiMemchr` constant and scan-recognition header comment in `current/lib/cmp/bounds.talma`. The remaining interim pieces are the Term-IR pass implementation in `current/lib/cmp/bounds.talma` until the typed waist/core-IR extraction tier in Next work item 5; F095 `irbAnyTopGuard` guard-lowering bounded class stays open with owner the next waist core-IR or guard-lowering tier (this tier does not edit `irbAnyTopGuard`); `waist-general-inline` and the assembler `MAX_CALLEE_INSTRUCTIONS = 64` cap remain blocked pending the explicit human bootstrap/self-hosting decision; and recognizers (`K44`, `K46`, `K47`, `K49a`, `K49n`, static-bytes/static-app, range-check/ule, digit-fuse, wordlit, onepass, vector fill) remain with their named one-at-a-time removal tiers. The accepted confirmation gate is the predeclared 24% threshold of baseline combined B self `Ir` (25,653,003 Ir). The actual safe smallest-size preflight reduces combined B self `Ir` from 106,887,512 to 80,823,397 Ir (-26,064,115 Ir, 24.3846%), above the threshold, with `json_filter` the largest row contributor (-26,063,687 Ir); `bufRangeEq` self `Ir` is unchanged at 21,000,035 Ir (0 Ir reduction measured; no compare reduction is claimed); the checked compare lowering fires direct-return CLIF in `bufRangeEq` and the checked compare fixture with 0 Ir reduction measured, accepted as measured, and a future compare-specific tier must show a counterfactual reduction before claiming one; L libc workload-call rows are unchanged (`__memcpy_avx_unaligned_erms` 10,200,059 and `__memcmp_avx2_movbe` 12,175,248 in safe `json_filter`, 0 in the other two safe rows). No target is marked `met`.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,328,069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`). Parent compiler from `/tmp/talma-bulk-slice-parent/current/frozen.clif` (2,287,169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`) and child compiler from `current/frozen.clif` both emit the child seed; the seven-row deterministic Callgrind engine gate passes `delta * 1000 <= parent` with delta 0 on every row and equal parent/child output hashes (controlled-input 4,138,046,596 child output equal to the child seed).

| clif_A sha256 | clif_B sha256 | clif_C sha256 | seed sha256 |
|---|---|---|---|
| `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` |

| metric | parent | child | delta | relative |
|---|---:|---:|---:|---:|
| compiler .text bytes | 490575 | 500655 | 10080 | +2.05% |
| own-source compiler source bytes | 1069374 | 1082634 | 13260 | +1.24% |
| own-source CLIF bytes | 2287169 | 2328069 | 40900 | +1.79% |
| self-compile median wall time (s) | 0.259641 | 0.266028 | 0.006387 | +2.46% |
| self-compile peak RSS (KiB) | 187776 | 190508 | 2732 | +1.45% |
| controlled-input self-compile Ir | 4138046596 | 4138046596 | 0 | +0.0000% |

B-row self `Ir` at the smallest sizes (safe `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`), two-run identical per side:

| row | component | parent self Ir | child self Ir | reduction Ir |
|---|---|---:|---:|---:|
| `safe json_filter` | `bufSetRangeFrom` | 31,500,000 | 24,500,000 | 7,000,000 |
| `safe json_filter` | `bufRangeEq` | 21,000,035 | 21,000,035 | 0 |
| `safe json_filter` | `bufFindByte` | 0 | 0 | 0 |
| `safe json_filter` | `numFormatI64` | 25,047,637 | 18,547,611 | 6,500,026 |
| `safe json_filter` | `numPutDigitsBack` | 29,338,071 | 16,774,410 | 12,563,661 |
| `safe json_filter` | `numParseMagGo` | 164 | 164 | 0 |
| `safe json_filter` | `numParseI64Trap` | 35 | 35 | 0 |
| `safe expr_interp` | `numFormatI64` | 116 | 90 | 26 |
| `safe expr_interp` | `numPutDigitsBack` | 318 | 186 | 132 |
| `safe expr_interp` | `numParseMagGo` | 164 | 164 | 0 |
| `safe expr_interp` | `numParseI64Trap` | 35 | 35 | 0 |
| `safe sort_map` | `numFormatI64` | 180 | 141 | 39 |
| `safe sort_map` | `numPutDigitsBack` | 558 | 327 | 231 |
| `safe sort_map` | `numParseMagGo` | 164 | 164 | 0 |
| `safe sort_map` | `numParseI64Trap` | 35 | 35 | 0 |
| **combined** | | **106,887,512** | **80,823,397** | **26,064,115** |

The `waist-bulk-slice` suite adds positive and fire-on-fault arms for arbitrary-name checked copy/compare fixtures and a preserved scan fixture plus a guard-page canary: guard-before-bulk CLIF block-graph checks with two copy paths `[7, 8]`, compare `[7]`, scan `[6]`, zero-length branch before each bulk call, exit-136 traps, object relocations for `memcpy`/`memcmp`/`memchr`/`exit`, interposer balance (`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`), Valgrind `--leak-check=full --error-exitcode=99 --quiet` clean positive fixtures, and mutation/reorder/guard-removal fire-on-fault arms (copy overlap guard removal, copy return, compare return, scan return, scan reorder, and a compiler-pass short-circuit mutant) whose mutants compile, assemble, link, run, and fail on observed behavior. Existing `views-bulk`, `checked-bulk`, `waist-checked-range`, `ir-bounds`, and legacy arms are preserved; the checked-bulk copy guard path count is updated to `[7, 8]` for the lowered base-identity short-circuit. F094 remains open with the measured safe preflight evidence updated; F095 is unchanged. No timing threshold or CI timing assertion is added.

## Workload Callgrind preflight

Tier `waist-bulk-slice` preflight at the smallest workload sizes with parent `tier/waist-checked-range` at commit `0367fe361e921c28230de5dd38e41f7dd1232cc4`. Parent materialized at `/tmp/talma-bulk-slice-parent` from `git archive tier/waist-checked-range current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-bulk-slice-parent`; both sides use `assembler/target/release/talma_assembler` (7,367,112 bytes, sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223`). Parent compiler was built from `/tmp/talma-bulk-slice-parent/current/frozen.clif` (2,287,169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`) to `/tmp/wbs/preflight/compiler-parent` (645,848 bytes, sha256 `42a682418a4184d200b9b5ad42c7e4179c32ff33217959bd4101291513db047c`); child compiler was built from `current/frozen.clif` (2,328,069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`) to `/tmp/wbs/preflight/compiler-child` (659,384 bytes, sha256 `de9528e73a08fce362d08b98de431b36cd896d137520edc3b3da76e75cbf1e64`). Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled with `assembler/target/release/talma_assembler` and linked with `cc`. Parent used `/tmp/talma-bulk-slice-parent/stdlib/lib`, `/tmp/talma-bulk-slice-parent/collections/lib`, and `/tmp/talma-bulk-slice-parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/wbs/preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/wbs/preflight/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/wbs/preflight/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/wbs/preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes via `ulimit -v 31250000` KiB, 120 s wall cap via `timeout 120`, no CPU cap; compiles use `RLIMIT_AS=4000000000` bytes via `ulimit -v 3906250` KiB and 60 s wall cap. Host/session: `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores; valgrind-3.28.1, callgrind_annotate-3.28.1, rustc 1.99.1, cc 15.2.1; session 2026-12-31 UTC. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| literal_search | raw | 16,000,000 buffer bytes | 198,463,925 | 198,463,925 | 198,463,925 | 198,463,925 | +0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16,000,000 buffer bytes | 19,800,283 | 19,800,283 | 19,799,945 | 19,799,945 | -338 | -0.0017% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 811,506 | 811,506 | 811,506 | 811,506 | +0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,458,809 | 1,458,809 | 1,458,649 | 1,458,649 | -160 | -0.0110% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100,000 JSON records | 69,659,458 | 69,659,458 | 69,659,458 | 69,659,458 | +0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100,000 JSON records | 209,791,724 | 209,791,724 | 183,728,037 | 183,728,037 | -26,063,687 | -12.4236% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500,000 8-instruction groups | 127,647,170 | 127,647,170 | 127,647,170 | 127,647,170 | +0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500,000 8-instruction groups | 209,154,681 | 209,154,681 | 209,154,523 | 209,154,523 | -158 | -0.0001% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200,000 i64 elements | 63,530,805 | 63,530,805 | 63,530,805 | 63,530,805 | +0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200,000 i64 elements | 171,620,361 | 171,620,361 | 171,620,091 | 171,620,091 | -270 | -0.0002% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

## Historical waist-checked-range tier record

Tier `waist-checked-range` is a compiler core-IR tier on parent `tier/views-bulk-api` at commit `46cc986797c51cbf11926aa57a243f53bb9880a4`. It changes `current/lib/cmp/bounds.talma` and `current/lib/cmp/emit.talma`: lowering activates only when some definition body is itself a literal-136 guard `TIf` (`irbAnyTopGuard`). Under that bounded activation class, a guard `TIf` whose trap-in-then arm is a literal-136 noreturn extern exit and whose condition is an `ior` tree of two or more pure nontrapping comparison builtins is lowered in place to an ordered chain of primitive comparison trap branches; `emit` emits the reused trap arm as one shared trap block. A literal-136 disjunction guard nested under a `TLet` or other term in a program with no top-level guard `TIf` is not lowered and keeps the combined `bor` guard with behavior and trap semantics unchanged. No function, module, or path name is consulted, and conjunctions (`iand`), non-136 trap arms, non-pure conditions with calls/loads/stores, and value-position `ior`/`iand` expressions are unchanged. Existing guard lifting, fact propagation, `TLet` reassociation, cost-model inlining, and `;@noinline` behavior are preserved; the pass remains a structural no-op on compiler source and raw workload CLIF.

Destination and interim debt: `irbAnyTopGuard` is a program-shape proxy driven by the +0.10% engine allowance and passes the gate partly by not lowering programs without a top-level guard, including compiler source; do not widen the class without engine-gate evidence. The typed waist core-IR pass owns guard lowering without per-program activation walks. Owner: next waist core-IR / `waist-bulk-slice` or next safe-gap tier touching guard lowering. Trigger: next tier touching guard lowering or a named consumer needing nested guard lowering. Closure criterion: either the waist pass owns guard lowering without the per-program activation walk, or the bounded class is retired with recorded evidence, with nested lowering preserving negative/upper exit-136, in-range behavior, evaluation/store order, fixed point, byte-equal parity, and all seven engine rows `delta * 1000 <= parent`. This tier does not shrink the interim inventory: it adds one bounded activation class on top of the assembler-inlined guard-top class, and compiler source grows 1,056,331 -> 1,069,374 bytes and `.text` 483,263 -> 490,575 bytes. Measured tradeoff: four general nested-activation candidates converged at fixed point (best seed 2,297,207 bytes `e6f42186...`) but all seven engine rows failed the exact allowance (best controlled-input +7,086,782 Ir / +0.1733%, minimum row +0.1284%). The bounded activation class is open debt F095.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,287,169 bytes). Parent compiler built from `/tmp/talma-wcr-parent/current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`): object `3bce2fe95ba2b67372b16af1037fb0d9c1d803657c7f5b819d1c248e9cd163ac`, binary 640,904 bytes sha256 `d78ae7e139a7ad5597c7dab468defc2c0859c04eb97fa56dd81e150afe8ea7ac`. Child compiler built from `current/frozen.clif` with the same assembler (`assembler/target/release/talma_assembler`, 7,367,112 bytes, sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223`): object `83c814210e2413d33ee4bc5376282549b23e2b6cee1f2e43eaad40b8b5f89cec`, binary 645,848 bytes sha256 `42a682418a4184d200b9b5ad42c7e4179c32ff33217959bd4101291513db047c`.

| clif_A sha256 | clif_B sha256 | clif_C sha256 | seed sha256 |
|---|---|---|---|
| `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` | `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` | `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` | `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` |

The deterministic seven-row Callgrind engine gate passes `delta * 1000 <= parent` with equal parent/child output hashes and controlled-input output equal to the child seed: controlled-input self-compile 4,073,402,250 -> 4,073,832,891 (+430,641, +0.0106%), single M=250 69,136,097 -> 69,137,267 (+1,170, +0.0017%), single M=500 142,951,773 -> 142,952,943 (+1,170, +0.0008%), single M=1000 303,710,974 -> 303,712,144 (+1,170, +0.0004%), modules K=10 62,023,503 -> 62,024,673 (+1,170, +0.0019%), K=20 130,929,154 -> 130,930,324 (+1,170, +0.0009%), K=40 278,953,907 -> 278,955,077 (+1,170, +0.0004%). Own-source cost: `.text` 483,263 -> 490,575 bytes, own-source source 1,056,331 -> 1,069,374 bytes, own-source CLIF 2,257,284 -> 2,287,169 bytes, self-compile median wall 0.257560 -> 0.262418 s, peak RSS 184,500 -> 187,072 KiB, child interposer malloc/free/live/requested 4,140,518/45,731/4,094,787/148,905,288.

| metric | parent | child | delta | relative |
|---|---:|---:|---:|---:|
| compiler .text bytes | 483263 | 490575 | 7312 | +1.51% |
| own-source compiler source bytes | 1056331 | 1069374 | 13043 | +1.23% |
| own-source CLIF bytes | 2257284 | 2287169 | 29885 | +1.32% |
| self-compile median wall time (s) | 0.257560 | 0.262418 | 0.004858 | +1.89% |
| self-compile peak RSS (KiB) | 184500 | 187072 | 2572 | +1.39% |
| controlled-input self-compile Ir | 4073402250 | 4073832891 | 430641 | +0.0106% |

Smallest-size deterministic Callgrind preflight has two-run identity per side, byte-equal parent/child outputs, and raw rows delta 0; safe rows are `literal_search` 20,887,611 -> 19,800,283 (-1,087,328, -5.2056%), `dir_walk` 1,459,382 -> 1,458,809 (-573, -0.0393%), `json_filter` 239,271,125 -> 209,791,724 (-29,479,401, -12.3205%), `expr_interp` 252,154,819 -> 209,154,681 (-43,000,138, -17.0531%), and `sort_map` 212,541,240 -> 171,620,361 (-40,920,879, -19.2531%); see `## Historical waist-checked-range workload preflight`. The quiet-host parent-mode N=9 workload session records raw largest-size medians `literal_search` 0.098745 s, `dir_walk` 0.013086 s, `json_filter` 0.052248 s, `expr_interp` 0.091781 s, `sort_map` 0.180259 s and safe medians 0.041091 s, 0.010509 s, 0.118152 s, 0.102159 s, 0.349602 s. `Goal outcomes` report safe Talma vs safe Rust product outcomes S-W1 ahead 0.46x, S-W2 ahead 0.81x, S-W3 behind 1.99x, S-W4 parity 1.00x (0.102159 s vs 0.102637 s), S-W5 behind 1.29x; the secondary C-reference rule (gcc/clang/profile Rust) gives T-W1 not met, T-W2 not met, T-W3 not met, T-W4 beat both, T-W5 semi-met (provisional pending a quiet-host confirmation), S-W1 beat both, S-W2 not met, S-W3 not met, S-W4 not met, S-W5 not met; no target is marked `met`. Session conditions: loadavg 1.33 1.88 1.41. Raw T-W5 is not accepted as `beat both` from this wall session because its raw Talma/raw Rust ratio 0.180259 s vs 0.180510 s rounds to 1.00x at recorded two-decimal precision (0.14% margin), not a strict lead; prior quiet records measured raw sort_map 1.16x and 1.05x raw Rust (both semi-met), raw preflight delta is 0, and raw sources are unchanged. Raw `dir_walk` wall is 0.013086 s against 0.009868 s in the fresh `46cc986` record with raw Ir delta 0, so it is not an improvement. The tier's mechanism evidence is deterministic safe preflight. Binary sizes raw deltas are -8 bytes on all five workloads and safe deltas are 0, -8, -8, -8, -8 bytes for `literal_search`, `dir_walk`, `json_filter`, `expr_interp`, `sort_map`. The `waist-checked-range` suite adds 22 positive and 6 fire-on-fault arms covering arbitrary module/function names, 2-, 3-, and 4-term top-level `ior` disjunctions, exit-136 negative/upper/trap ordering, store-before-trap and store positive ordering, no-fire shapes for `iand`, non-136 trap, call/load/store conditions, value-position `iand` band and `ior`, nested-only bounded-class positive/no-fire and structural fault arms (remove guard, changed trap code, changed class shape), CLIF ordered-chain and disassembly checks, and mutants that compile, assemble, link, run, and are rejected (split disabled by the CLIF arm; trap/continuation reorder and `iand` split by observed behavior). Existing `proven_range` and `facts_shadow` guard counts are preserved via the shared trap block. F049/F070/T-C3 remain carried/not met, F083 and F090 remain open; `waist-general-inline` remains blocked on the bootstrap/self-hosting decision. No timing threshold or CI timing assertion is added.

### Assertion-correction provenance

Architect direction on `waist-checked-range` authorized bounded assertion corrections because the injected string-prelude `talmaStrCopy` is itself a top-level literal-136 guard `TIf`, so its guard falls inside the bounded activation class (`(ior (icmpLt len 0) (icmpGt len 4294967287)) (exit 136)`). `tests/parent.py` pure_fallback and the `tests/restored.py` h2-digit-fuse/h2-wordlit-length/h2-digit-onepass provenance loops keep marker assertions (0/0) and output parity, keep function-level CLIF byte equality for every function except `talmaStrCopy`, and inside `talmaStrCopy` require the parent single `bor` + `brif` guard to become the child ordered primitive signed-comparison trap chain with identical comparison terms and the same shared exit-136 trap block (no other instruction difference). Positive and fire-on-fault arms reject a difference in another function, changed trap code, a removed comparison term, and a retained `bor` combined guard; the remaining seven pure_fallback fixtures keep byte equality.

The checked-bulk `bufSetRangeFrom` bulk-path guard count changed from 4 to 8 (positive per-path count `[8]`; the guard-removal mutant removes the entire first source guard chain and has mutant count `[5]`), and the views-bulk `bufFindByte` bulk-path guard count changed from 4 to 6 (positive `[6]`; mutant `[4]`). Both tests assert the mutant count is strictly below the positive count and below the updated threshold, retain the zero-length-branch check, and still reject the mutant through the CLIF block-graph arm.

A second bounded amendment adds `tests/legacy.py` and `tests/behavior.py`: the prelude transition check is factored into one shared helper in `tests/behavior.py` and called from `tests/parent.py`, `tests/restored.py`, and `tests/legacy.py`. `tests/legacy.py` U9 uses it for `view_only.talma` while keeping behavior/output checks, prelude function assertions, `view_nontrigger.talma` byte equality, and the existing U9 injection fire-on-fault arm.

The label/validator amendment leaves measured artifacts unchanged. Full `bash tests/check.sh` passes in 160 s: behavior 52 positive / 112 fault, legacy 28/31, parent 83/140 (including the prelude transition positive and four fault arms), restored 624/174 (including `waist-checked-range` 22/6), strings-model 6/3, structural 18/97, total 811 positive and 557 fault. Goal-outcomes validator arms reject wrong safe product status, wrong safe C-reference status, T-W5 `beat both`, `met`, and wrong ratios.

## Historical waist-checked-range workload preflight

Tier `waist-checked-range` preflight at the smallest workload sizes with parent `tier/views-bulk-api` at commit `46cc986797c51cbf11926aa57a243f53bb9880a4`. Parent materialized at `/tmp/talma-wcr-parent` from `git archive 46cc986797c51cbf11926aa57a243f53bb9880a4 current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-wcr-parent`; both sides use `assembler/target/release/talma_assembler` (7,367,112 bytes, sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223`). Parent compiler built from `/tmp/talma-wcr-parent/current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) to `/tmp/talma-wcr-pre/compiler-parent` (640,904 bytes, sha256 `d78ae7e139a7ad5597c7dab468defc2c0859c04eb97fa56dd81e150afe8ea7ac`); child compiler built from `current/frozen.clif` (2,287,169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`) to `/tmp/talma-wcr-pre/compiler-child` (645,848 bytes, sha256 `42a682418a4184d200b9b5ad42c7e4179c32ff33217959bd4101291513db047c`). Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-wcr-parent/stdlib/lib`, `/tmp/talma-wcr-parent/collections/lib`, and `/tmp/talma-wcr-parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/talma-wcr-pre/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/talma-wcr-pre/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/talma-wcr-pre/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/talma-wcr-pre/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes via `ulimit -v 31250000` KiB, 120 s wall cap via `timeout 120`, no CPU cap; compiles use `RLIMIT_AS=4000000000` bytes via `ulimit -v 3906250` KiB and 60 s wall cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| literal_search | raw | 16000000 buffer bytes | 198,463,925 | 198,463,925 | 198,463,925 | 198,463,925 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 20,887,611 | 20,887,611 | 19,800,283 | 19,800,283 | -1,087,328 | -5.2056% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 811,506 | 811,506 | 811,506 | 811,506 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,459,382 | 1,459,382 | 1,458,809 | 1,458,809 | -573 | -0.0393% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69,659,458 | 69,659,458 | 69,659,458 | 69,659,458 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 239,271,125 | 239,271,125 | 209,791,724 | 209,791,724 | -29,479,401 | -12.3205% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127,647,170 | 127,647,170 | 127,647,170 | 127,647,170 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 252,154,819 | 252,154,819 | 209,154,681 | 209,154,681 | -43,000,138 | -17.0531% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63,530,805 | 63,530,805 | 63,530,805 | 63,530,805 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 212,541,240 | 212,541,240 | 171,620,361 | 171,620,361 | -40,920,879 | -19.2531% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

## Goal outcomes

Safe Talma vs safe Rust is the primary product outcome; status is derived mechanically from strict median ordering (`<` ahead, `>` behind), with `parity` allowed only when a `parity band` condition is declared in workload Conditions before measurement. `gcc -O2` and `clang -O2` remain the secondary unsafe reference. The three-way rule against `gcc -O2`, `clang -O2`, and the profile Rust median is the secondary C-reference rule; a ratio rounding to 1.00x is not a strict lead. No target is marked `met`.

| target | product outcome (safe Talma vs safe Rust) | safe Talma/safe Rust | C-reference rule (secondary: gcc/clang/Rust) | profile | workload and largest size | Talma median (s) | C-O2 gcc med (s) | C-O2 clang med (s) | Rust peer median (s) | T/C-O2 gcc | T/C-O2 clang | T/Rust | safety tax |
|---|---:|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| T-W1 | - | - | not met | raw | literal_search, 256000000 (buffer bytes) | 0.096936 | 0.091410 | 0.065902 | 0.073195 (raw Rust) | 1.06x | 1.47x | 1.32x | - |
| T-W2 | - | - | not met | raw | dir_walk, 16384 (generated files) | 0.011057 | 0.009819 | 0.009985 | 0.011470 (raw Rust) | 1.13x | 1.11x | 0.96x | - |
| T-W3 | - | - | not met | raw | json_filter, 1600000 (JSON records) | 0.050904 | 0.070241 | 0.044893 | 0.044414 (raw Rust) | 0.72x | 1.13x | 1.15x | - |
| T-W4 | - | - | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.080840 | 0.090856 | 0.090779 | 0.091689 (raw Rust) | 0.89x | 0.89x | 0.88x | - |
| T-W5 | - | - | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.208649 | 0.256198 | 0.235245 | 0.160090 (raw Rust) | 0.81x | 0.89x | 1.30x | - |
| S-W1 | ahead | 0.46x | beat both | safe | literal_search, 256000000 (buffer bytes) | 0.039166 | 0.091410 | 0.065902 | 0.085104 (safe Rust) | 0.43x | 0.59x | 0.46x | Safe Talma/raw Talma 0.40x; Safe Rust/raw Rust 1.16x |
| S-W2 | ahead | 0.86x | not met | safe | dir_walk, 16384 (generated files) | 0.010665 | 0.009819 | 0.009985 | 0.012452 (safe Rust) | 1.09x | 1.07x | 0.86x | Safe Talma/raw Talma 0.96x; Safe Rust/raw Rust 1.09x |
| S-W3 | behind | 2.17x | not met | safe | json_filter, 1600000 (JSON records) | 0.116927 | 0.070241 | 0.044893 | 0.053942 (safe Rust) | 1.66x | 2.60x | 2.17x | Safe Talma/raw Talma 2.30x; Safe Rust/raw Rust 1.21x |
| S-W4 | ahead | 0.96x | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.093719 | 0.090856 | 0.090779 | 0.097880 (safe Rust) | 1.03x | 1.03x | 0.96x | Safe Talma/raw Talma 1.16x; Safe Rust/raw Rust 1.07x |
| S-W5 | behind | 1.07x | not met | safe | sort_map, 3200000 (i64 elements) | 0.281421 | 0.256198 | 0.235245 | 0.262264 (safe Rust) | 1.10x | 1.20x | 1.07x | Safe Talma/raw Talma 1.35x; Safe Rust/raw Rust 1.64x |

## Historical views-bulk-api tier record

Tier `views-bulk-api` is a runtime-only stdlib/workload tier on parent `tier/waist-checked-inline` at commit `339c24c0db6d755e3e5e26d5ca246956d3dd2661`. Compiler source under `current/src/compiler.talma` and `current/lib/cmp/`, assembler source under `assembler/src/`, and seed `current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) are byte-identical to parent; no compiler-engine benchmark run applies and no new compiler `.text` record is generated. The fixed-point comparison `clif_A == clif_B == clif_C == current/frozen.clif` holds by source and seed identity.

The library model adds `stdlib/lib/std/view.talma` with `viewBoundaryAt`, `viewBoundaryScan`, and `viewBoundarySlice` over existing `viewValid`/`viewLen`/`viewDecodeAt`/`viewSlice` builtins, preserving the flat 40-byte view cell, owner retention, no-copy slices, `exit 136` range/boundary traps, `exit 137` invalid-UTF-8 traps, RFC 3629 noncharacters, and no normalization or collation. `collections/lib/std/scan.talma` adds checked `bufFindByte` using `memchr` only after guards, `collections/lib/std/num.talma` adds `numParseI64` (Result), `numParseI64Trap` (exit 136 on invalid/overflow/trailing input), and `numFormatI64` (signed i64 minimum/maximum/negative/zero, width guard before writes), and `collections/lib/std/buffer.talma` retains `bufSetRangeFrom` and `bufRangeEq`. No new `CoreType`/`Type`, data tag, cell layout, owner rule, primitive, intrinsic, or compiler builtin is added. The recorded plan and post-measurement scope note are in `docs/ARCHITECTURE.md`; `bufFindByte` moved to `std/scan.talma` and `numParseI64Trap` was added after measured smallest-size preflight showed that importing `memchr` through `std/buffer` or allocating `Result` cells in `parseSize` raised non-targeted safe rows.

All five safe workloads replace local digit/format duplication with `numFormatI64`; `literal_search`, `json_filter`, `expr_interp`, and `sort_map` parse through `numParseI64Trap`; safe `literal_search` uses `bufFindByte` and `bufRangeEq` in its match/scan path; safe `json_filter` uses `bufSetRangeFrom`, `bufRangeEq`, and `numFormatI64` for generation and literal matching. Raw workloads and C/Rust peers are byte-identical to parent, and safe outputs are byte-equal with parent-mode eight-way parity at all three sizes before timing.

Smallest-size deterministic Callgrind preflight has two-run identity per side, byte-equal parent/child outputs, raw rows delta 0, every safe row non-increasing, and targeted safe `literal_search` -322,837,909 Ir (-93.9232%) and safe `json_filter` -1,300,313 Ir (-0.5405%); see `## Historical views-bulk-api workload preflight`. The quiet-host parent-mode N=9 workload session (loadavg 0.64 1.05 1.58 1/2068 6498, CPU frequency 624.194 MHz, empty-process floor 0.000959 s) gives largest-size raw medians `literal_search` 0.097448 s, `dir_walk` 0.010251 s, `json_filter` 0.050994 s, `expr_interp` 0.080918 s, `sort_map` 0.173920 s and safe medians 0.038018 s, 0.010529 s, 0.124869 s, 0.119673 s, 0.290570 s. `Goal outcomes` are T-W1 not met, T-W2 not met, T-W3 not met, T-W4 beat both, T-W5 semi-met, S-W1 beat both, S-W2 not met, S-W3 not met, S-W4 not met, S-W5 not met; no target is marked `met`. Binary sizes raw deltas are -8 bytes on all five workloads and safe deltas are +4,336, +4,264, +4,128, +4,192, +4,208 bytes for `literal_search`, `dir_walk`, `json_filter`, `expr_interp`, `sort_map`. Child stdlib tree sha256 is `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27`, child collections tree sha256 is `23b283c1629e6817ab9926213c7d379448e4b51da262c9a86efe2691a3c47df3`, and parent roots and safe source hashes are recorded in the generated `Conditions` and `Safe source identity` tables. The `views-bulk` suite adds 61 positive and 15 fire-on-fault arms covering view boundaries/traps/nested lifetime/allocation and Valgrind, checked scan/copy/compare positives/traps/guard-before-bulk CLIF/relocations/behavioral mutants, and numeric parse/format range/trap/width/round-trip/mutant arms with every behavioral mutant compiling, assembling, linking, running, and failing on observed behavior; existing legacy view/string and checked-bulk arms are preserved. `waist-general-inline` remains blocked pending an explicit human bootstrap/self-hosting decision because it changes compiler-source CLIF and breaks `clif_A == clif_B == clif_C == current/frozen.clif`. No timing threshold or CI timing assertion is added.

## Historical views-bulk-api workload preflight

Tier `views-bulk-api` preflight at the smallest workload sizes with parent `tier/waist-checked-inline` at commit `339c24c0db6d755e3e5e26d5ca246956d3dd2661`. Parent materialized at `/tmp/views-bulk-parent` from `git archive tier/waist-checked-inline current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/views-bulk-parent`; both sides use `assembler/target/release/talma_assembler` (7,367,112 bytes, sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223`). Parent compiler was built from `/tmp/views-bulk-parent/current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) to `/tmp/views-bulk-preflight/compiler-parent` (640,904 bytes, sha256 `d78ae7e139a7ad5597c7dab468defc2c0859c04eb97fa56dd81e150afe8ea7ac`); child compiler was built from `current/frozen.clif` to `/tmp/views-bulk-preflight/compiler-child` (640,904 bytes, same sha256 `d78ae7e139a7ad5597c7dab468defc2c0859c04eb97fa56dd81e150afe8ea7ac`). Compiler source and seed are byte-identical to parent; no engine benchmark run applies. Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/views-bulk-parent/stdlib/lib` (tree sha256 `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da`), `/tmp/views-bulk-parent/collections/lib` (tree sha256 `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99`), and `/tmp/views-bulk-parent/benchmarks/workloads`; child used `stdlib/lib` (tree sha256 `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27`), `collections/lib` (tree sha256 `23b283c1629e6817ab9926213c7d379448e4b51da262c9a86efe2691a3c47df3`), and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/views-bulk-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/views-bulk-preflight/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/views-bulk-preflight/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/views-bulk-preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes, 120 s wall cap, no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 198,463,911 | 198,463,911 | 198,463,911 | 198,463,911 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 343,725,506 | 343,725,506 | 20,887,597 | 20,887,597 | -322,837,909 | -93.9232% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 811,877 | 811,877 | 811,877 | 811,877 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,459,806 | 1,459,806 | 1,459,754 | 1,459,754 | -52 | -0.0036% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69,659,468 | 69,659,468 | 69,659,468 | 69,659,468 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 240,571,448 | 240,571,448 | 239,271,135 | 239,271,135 | -1,300,313 | -0.5405% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127,647,180 | 127,647,180 | 127,647,180 | 127,647,180 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 252,154,856 | 252,154,856 | 252,154,829 | 252,154,829 | -27 | -0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63,530,815 | 63,530,815 | 63,530,815 | 63,530,815 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 212,541,353 | 212,541,353 | 212,541,250 | 212,541,250 | -103 | -0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

## Historical waist-checked-inline tier record

Tier `waist-checked-inline` is a compiler tier on parent `tier/ir-bounds-inline` at commit `8651c4cd7f15610eda2516b4fd91bec6f57b816b`. It extends the typed core-IR checked call-graph pass in `current/lib/cmp/bounds.talma` to structurally checked call graphs without the `irbCompilerMinExpandedNodes = 64` minimum expanded-size exclusion, keeps the deterministic cost model bounds (`MAX_CALLEE_NODES = 256`, `MAX_CALLEE_REPLICATION_NODES = 2048`, `MAX_TOTAL_SITES = 256`, `MAX_TOTAL_NODES = 8192`, `MAX_FUNCTION_NODES = 4096`, `MAX_PROGRESS_ROUNDS = 32`), adds guard lifting/fact propagation and TLet reassociation so small checked accessors such as `arrGet`, `arrPut`, `bufByte`, and `bufPutByte` inline with evaluation order, store/load order, trap/exit 136, and out-of-line definitions preserved, and fixes nested TLet binder shadowing in `irbFactsAfterTerm` so facts about an inner shadowed binder cannot remove an outer parameter guard (positive fixture `facts_shadow` exits 136 on parent and child; mutant reverting the shadow filter prints `bad` with exit 0). Guard-top callees are rewritten only at a direct TLet value in a tail-emitted position so their guard lifts to a terminating tail branch; other checked callees are rewritten at ordinary `TCall` sites. Simple pure arguments are alpha-substituted recursively; complex arguments remain once-evaluated fresh `TLet` bindings. The pass remains structurally a no-op on programs with no top-level guard `TIf` whose branch is a literal-136 noreturn extern call, so compiler source and all raw workload CLIF stay neutral. Cost-model rejected checked defns emit the structural `;@noinline` directive through `current/lib/cmp/emit.talma` and are skipped by `assembler/src/main.rs`/`inline_pass.rs`, preventing the assembler from overriding the compiler cost model. `clif_A == clif_B == clif_C == current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`). Seven engine rows all within the +0.10% allowance (`delta * 1000 <= parent`) with equal parent/child output hashes and controlled-input output equal to the child seed (max +0.0457%, modules K=10; controlled-input +226,725 Ir / +0.0057%). Compiler cost fields: `.text` 473,639 -> 483,263 bytes (+9,624, +2.03%), own-source source 1,037,934 -> 1,056,331 bytes, own-source CLIF 2,213,833 -> 2,257,284 bytes, own-source self-compile median wall 0.259858 -> 0.261491 s, peak RSS 182,832 -> 185,840 KiB, interposer child malloc/free/live/requested 4,086,956/45,438/4,041,518/147,209,824. Ten-row preflight two-run identical with byte-equal outputs: raw rows delta 0; safe `literal_search` -15,625 Ir (-0.0045%), `dir_walk` -2,087 Ir (-0.1427%), `json_filter` 0, `expr_interp` -12,499,994 Ir (-4.7231%, F091 closed), `sort_map` 0. Five-workload raw/safe output parity passes at all three sizes before timing. Quiet-host parent-mode workload session passed (machine quiet at start, loadavg 1.43 1.14 1.07, CPU 5344.962 MHz) with one warm-up and N=9; Binary sizes raw deltas all -8 bytes, safe deltas -8, +8, -8, -8, -8 bytes for `literal_search`, `dir_walk`, `json_filter`, `expr_interp`, `sort_map`. Pass-specific suite records 21 positive and 8 fire-on-fault arms (previous 18/6 preserved plus `facts_shadow`, cost-rejected output/boundary positives, and facts-shadow/no-inline-marker fault arms): small-accessor positive loop, exit-136 trap, guard-page canary, and store-before-trap ordering; nested shadowed-binder guard preservation; cost-rejected checked callee marker/assembler/relocation boundary; fire-on-fault arms for restoring a 64-node exclusion (probeSlot calls=1), swapping lifted guard success/trap arms (rc=136 on in-bounds positive), reverting nested fact shadow filtering (`bad` rc0), and removing the no-inline marker (`aliasSlot_relocs=0`), with all behavioral mutants compiling, assembling, linking, and running. F090 remains open with owner `compiler/emission or waist-inliner follow-up`, trigger `next emit/core-IR tier`, closure criterion `emit uses a typed i64 placeholder or trap-terminated branch shape so a checked trap-bearing callee can inline into a narrow-first-parameter caller and assemble, run with matching output, and pass positive and fire-on-fault arms`, and falsifier unchanged; F091 target callers `execGo`, `genGo`, `scanGo`, and `jRec` have long/ptr/data first parameters and are not skipped by `irbCallerFirstParamOk`, and this tier's safe `expr_interp` reduction is obtained without inlining into a narrow-first-parameter caller. Follow-on `waist-general-inline` is not implemented; moving general CLIF inlining into the compiler pass and removing the assembler inliner and `MAX_CALLEE_INSTRUCTIONS = 64` requires a separate bootstrap/self-hosting decision because a general inliner changes compiler-source CLIF. No timing threshold or CI timing assertion is added.

## Historical waist-checked-inline workload preflight

Tier `waist-checked-inline` preflight at the smallest workload sizes with parent `tier/ir-bounds-inline` at commit `8651c4cd7f15610eda2516b4fd91bec6f57b816b`. Parent materialized at `/tmp/talma-waist-checked-parent` from `git archive tier/ir-bounds-inline current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-waist-checked-parent`; both sides use `assembler/target/release/talma_assembler` (7,364,064 bytes at the original record; assembler source changed in this correction, recorded in `## Historical waist-checked-inline assembler boundary and provenance`). Parent compiler was built from `/tmp/talma-waist-checked-parent/current/frozen.clif` (2,213,833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`) to `/tmp/talma-waist-checked-preflight/compiler-parent` (626,992 bytes, sha256 `fbf1295025953bb0c9be98ec58ed60cee58b3ace3bc61ffedcf4d4e8017df6b4`); child compiler was built from `current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) to `/tmp/talma-waist-checked-preflight/compiler-child` (640,904 bytes, sha256 `d78ae7e139a7ad5597c7dab468defc2c0859c04eb97fa56dd81e150afe8ea7ac`). Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-waist-checked-parent/stdlib/lib`, `/tmp/talma-waist-checked-parent/collections/lib`, and `/tmp/talma-waist-checked-parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/talma-waist-checked-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/talma-waist-checked-preflight/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/talma-waist-checked-preflight/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/talma-waist-checked-preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes, 120 s wall cap, no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 198,463,930 | 198,463,930 | 198,463,930 | 198,463,930 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 343,741,150 | 343,741,150 | 343,725,525 | 343,725,525 | -15,625 | -0.0045% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 810,999 | 810,999 | 810,999 | 810,999 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,462,217 | 1,462,217 | 1,460,130 | 1,460,130 | -2,087 | -0.1427% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69,659,454 | 69,659,454 | 69,659,454 | 69,659,454 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 240,571,434 | 240,571,434 | 240,571,434 | 240,571,434 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127,647,166 | 127,647,166 | 127,647,166 | 127,647,166 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 264,654,836 | 264,654,836 | 252,154,842 | 252,154,842 | -12,499,994 | -4.7231% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63,530,801 | 63,530,801 | 63,530,801 | 63,530,801 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 212,541,339 | 212,541,339 | 212,541,339 | 212,541,339 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

Safe `expr_interp` closes F091: the compiler checked call-graph pass inlines the small checked accessors `arrGet` and `arrPut` into `execGo` and `genGo` and eliminates dominated repeated-index guards. Parent `execGo` CLIF has 8 `arrGet` and 7 `arrPut` calls and `genGo` has 8 `arrPut` calls; child `execGo` and `genGo` have 0 `arrGet` and 0 `arrPut` calls with the out-of-line definitions and symbols preserved. Callgrind self `Ir`: `execGo` 200,000,036 -> 187,500,038 (-12,499,998), `genGo` 64,500,009 -> 64,500,013 (+4), total 264,654,836 -> 252,154,842 (-12,499,994, -4.7231%), outputs byte-equal (`0daab982...`), fixed point preserved.

## Assembler boundary and provenance

`assembler/src/inline_pass.rs` (changed) and `assembler/src/main.rs` (changed) add the structural `;@noinline` boundary: the compiler pass wraps a checked cost-rejected defn with an internal marker TLet; emit writes `;@noinline <name>` before the CLIF function and strips the marker; the assembler scans the directive and skips that local callee while preserving all unmarked/unguarded fixtures. `MAX_CALLEE_INSTRUCTIONS = 64` and the assembler inliner remain. `TALMA_ASM_INLINE_STATS=1` on the affected safe outputs: `expr_interp` parent functions=139 eligible_callees=23 inlined_call_sites=104 inlined_instructions=1594 rounds=2, child functions=139 eligible_callees=17 inlined_call_sites=124 inlined_instructions=831 rounds=2; `literal_search` parent 22/109/1813 rounds=2, child 18/126/1069 rounds=2; `dir_walk` parent 31/106/1650 rounds=2, child 26/115/1130 rounds=2; `json_filter` parent 24/99/1663 rounds=3, child 22/108/1220 rounds=2; `sort_map` parent 26/105/1796 rounds=3, child 21/114/1306 rounds=3; raw rows unchanged (`literal_search` 6/7/230, `dir_walk` 8/14/357, `json_filter` 6/7/166, `expr_interp` 6/8/135, `sort_map` 9/11/351, all rounds=2). Cost-rejected checked-callee regression `tests/fixtures/ir-bounds/cost_rejected_checked.talma`: child CLIF has `;@noinline D$$cost_5frejected_5fchecked$$aliasSlot` and 20 `aliasSlot` calls in `runRejected`; child assembler stats `eligible_callees=3 inlined_call_sites=4 inlined_instructions=113 rounds=2 cost_rejected_callees=0` and `objdump -r` reports 20 `$$aliasSlot` relocations; removing the marker (fire-on-fault mutant) makes the assembler report `inlined_call_sites=24 inlined_instructions=433` and 0 `$$aliasSlot` relocations while output remains byte-equal. Guard-top checked accessors at value-position condition/argument/branch sites skipped by compiler direct-tail shape eligibility remain the recorded bounded assembler-inlined class; cost-model rejections are now separated and cannot be overridden by the assembler. Narrow-first-parameter callers remain skipped by `irbCallerFirstParamOk` (F090). The general inliner move, assembler inliner removal, and removal of `MAX_CALLEE_INSTRUCTIONS = 64` remain the follow-on `waist-general-inline` tier and require a separate bootstrap/self-hosting decision because a general inliner changes compiler-source CLIF and breaks the fixed-point protocol.



## Historical tier records

## Borrow cleanup tier record

Tier `borrow-cleanup` is a stdlib/workload tier on parent `tier/match-drop-placement` at commit `8c7435b611231aecf16abc29b7a18f49a4445829`. Compiler source, assembler source, seed `current/frozen.clif` (1,951,735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`), `stdlib/lib` tree sha256 `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da`, raw workload sources, and C/Rust peers are byte-identical to the parent; no compiler-engine benchmark run applies. The tier removed 252 identity-drop bindings from live collections stdlib and the five safe Talma workloads (map 85, set 69, sort 17, fallible 2; json_filter 32, dir_walk 16, literal_search 12, expr_interp 11, sort_map 8) and 10 local `putB`/`putA` wrapper definitions with 72 call sites (putB 39, putA 33) rewritten to direct `bufPutByte`/`arrPut` calls; zero remain in live scope, and the 1,298 occurrences in `arcs/prereqs/lib/std/pre/*.talma` prototypes are untouched. The borrow-mutator convention is documented in `docs/ARCHITECTURE.md` and the bounded safe source audit is synchronized in `benchmarks/workloads/README.md`.

Child `collections/lib` tree sha256 is `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99`; safe source hashes are in `## Safe source identity`. Parent and child raw and safe outputs are byte-equal at all three sizes for all five workloads before timing. The quiet-host parent-mode session with one warm-up and N=9 timed runs gives largest-size raw medians literal_search 0.097283 s, dir_walk 0.009966 s, json_filter 0.050983 s, expr_interp 0.081439 s, sort_map 0.191644 s and safe medians 0.359072 s, 0.010186 s, 0.140055 s, 0.123372 s, 0.289940 s; Binary sizes raw deltas are -8 bytes on all five and safe deltas are -120, -96, -96, -104, -88 bytes.

Ownership checks at the smallest sizes under the heap interposer report `MFB 3935 3935 0 33711472` for literal_search, `MFB 2650 2650 0 1596536` for dir_walk, `MFB 16 16 0 12800824` for json_filter, `MFB 13 13 0 32000672` for expr_interp, and `MFB 10 10 0 1600456` for sort_map (`malloc == free`, `live == 0`, `malloc > 0`); Valgrind `--leak-check=full --error-exitcode=99 --quiet` exits 0 with empty stderr for all five, and the non-quiet summaries report `in use at exit: 0 bytes in 0 blocks` and `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`. Committed identity-free `r4/fallible_stat` balances with `MFB 37 37 0 4952` and is Valgrind clean under the fixed compiler; the adapted `borrow-rc-fallible-noident` positive arm compiles committed collections and the parent-leak arm still fires. The interposer observes libc `malloc`/`free` counts and requested bytes only; Valgrind observes executed heap accesses and leaks under its own execution environment and cannot see compile-time or unreachable code paths.



## ir-bounds-inline tier record

Tier `ir-bounds-inline` is a compiler tier on parent `tier/borrow-cleanup` at commit `799af19986e97d900b5995a2db81b9e00e0e855d`. It adds the typed core-IR bounds-check and checked call-graph pass in `current/lib/cmp/bounds.talma`, called between `typeCheck` and `emitProgram` in `current/src/compiler.talma`, and records the destination for the typed core-IR/waist optimization pass above `cmp/emit`. `irbIsGuardIf` matches any `TIf` with one literal-136 noreturn extern trap arm and a comparison condition; dominating memory access and exact bounds are checked in the later guard-elimination path. `irbBodyIsChecked` recurses to depth 3, and `irbCompilerMinExpandedNodes = 64` keeps small accessors at or below 64 Term nodes with the unchanged assembler 64-instruction inliner. Hoisting requires a non-invalidating eager subterm and at least two valid uses in the non-invalidating region (`irbCountOccValid`); stores, non-accessor calls, unknown builtins, and shadowing binders invalidate the binding. The pass is structurally a no-op on programs with no top-level guard `TIf` whose branch is a noreturn extern call with literal 136; compiler source and raw workloads keep fixed point and raw CLIF byte identity. The compiler record above records the seven-row deterministic Callgrind Ir engine gate (`delta * 1000 <= parent`, maximum +0.0484%; controlled-input self-compile 3,919,950,472 to 3,920,290,909, +340,437, +0.0087%), compiler cost fields (.text 414,631 to 473,639 bytes, own-source source 946,927 to 1,037,934 bytes, own-source CLIF 1,951,735 to 2,213,833 bytes, self-compile median wall 0.224180 to 0.255255 s, peak RSS 160,628 to 180,528 KiB, interposer malloc/free/live/requested 4,008,774/44,879/3,963,895/144,752,040), and equal parent/child output hashes with controlled-input output equal to the child seed sha256. The workload record above records two-run-identical ten-row preflight (safe literal_search 16M -160,011,685 Ir / -31.7639%, safe json_filter 100000 -24,653,278 Ir / -9.2952%, all other eight rows delta 0, outputs byte-equal), five-workload raw/safe parity at all three sizes before timing, a quiet-host parent-mode N=9 session, and Binary sizes raw deltas -8 bytes on all five and safe deltas 0, 0, -8, -8, -8 bytes for literal_search, dir_walk, json_filter, expr_interp, sort_map. Safe `expr_interp` child CLIF differs from parent only in `std/buffer` `bufSetRangeFrom` and `bufRangeEq`; `execGo`/`genGo` inlined `arrGet`/`arrPut` guards are unchanged because `arrGet`/`arrPut` expanded size is at or below `irbCompilerMinExpandedNodes = 64` and `execGo`/`genGo` are not inlinable candidates, so safe-expr preflight delta is 0 and the remaining residual is deferred as F091 to the follow-on `waist-inliner` or next bounds tier (owner `follow-on waist-inliner or next bounds tier`, trigger `waist-inliner moves general checked-accessor inlining above the assembler or the next bounds tier takes small-accessor guards`, closure criterion `safe expr_interp preflight Ir strictly below parent and execGo/genGo inlined arrGet/arrPut guard cost reduced with byte-equal output, fixed point, and engine allowance preserved`); this tier does not claim to address the safe-expr residual. The pass-specific fixture suite records 11 positive and 4 fire-on-fault arms (restored suite totals 531 positive and 149 fault; full gate totals 714 positive and 513 fault): proven-range guard elimination (2 to 1 exit-136 guard in an arbitrary module/function), cost-model acceptance and rejection preserving out-of-line definitions, exit-136 trap behavior, guard-page canary boundary behavior, store-before-trap ordering, direct hoisting of repeated pure field-accessor length reads (3 to 1 calls) with exit-136 preservation, binder-shadow invalidation preserving the fresh inner length read (3 to 2 calls), and behavioral fire-on-fault mutant arms for unproven guard removal (rc0), over-budget acceptance (overBudget calls 0), swapped guard success/trap arms (rc0 stored4660), and disabled binder-shadow invalidation (rc1), with compile/link success required for all behavioral arms. The follow-on `waist-inliner` boundary is not implemented here: the assembler inliner and its 64-instruction cap remain unchanged for unguarded call sites.


## Historical ir-bounds-inline workload preflight

Tier `ir-bounds-inline` preflight at the smallest workload sizes with parent `tier/borrow-cleanup` at commit `799af19986e97d900b5995a2db81b9e00e0e855d`. Parent materialized at `/tmp/talma-ir-bounds-parent` from `git archive tier/borrow-cleanup current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-ir-bounds-parent`; both sides use `assembler/target/release/talma_assembler` (7,364,064 bytes, sha256 `4ca3657a4c8034092c80ca3dafe9ff5073dd6e9911aea19e4c4983239e215f55`; assembler source unchanged from parent). Parent compiler was built from `/tmp/talma-ir-bounds-parent/current/frozen.clif` (1,951,735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`) to `/tmp/talma-ir-bounds-preflight/compiler-parent` (559,056 bytes, sha256 `ae0f7c5d109c9dad52ce30327d265691e1e7673d3364534eb32a923e8d0e1cf0`); child compiler was built from `current/frozen.clif` (2,213,833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`) to `/tmp/talma-ir-bounds-preflight/compiler-child` (626,992 bytes, sha256 `fbf1295025953bb0c9be98ec58ed60cee58b3ace3bc61ffedcf4d4e8017df6b4`). Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-ir-bounds-parent/stdlib/lib`, `/tmp/talma-ir-bounds-parent/collections/lib`, and `/tmp/talma-ir-bounds-parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/talma-ir-bounds-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/talma-ir-bounds-preflight/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/talma-ir-bounds-preflight/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/talma-ir-bounds-preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes, 120 s wall cap, no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 198,463,925 | 198,463,925 | 198,463,925 | 198,463,925 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 503,752,830 | 503,752,830 | 343,741,145 | 343,741,145 | -160,011,685 | -31.7639% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 816,712 | 816,712 | 816,712 | 816,712 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,472,668 | 1,472,668 | 1,472,668 | 1,472,668 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69,659,454 | 69,659,454 | 69,659,454 | 69,659,454 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 265,224,712 | 265,224,712 | 240,571,434 | 240,571,434 | -24,653,278 | -9.2952% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127,647,166 | 127,647,166 | 127,647,166 | 127,647,166 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 264,654,836 | 264,654,836 | 264,654,836 | 264,654,836 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63,530,801 | 63,530,801 | 63,530,801 | 63,530,801 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 212,541,339 | 212,541,339 | 212,541,339 | 212,541,339 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

Safe `expr_interp` child CLIF differs from parent only in `std/buffer` `bufSetRangeFrom` and `bufRangeEq` (hoisted length reads); `execGo`, `genGo`, and their assembler-inlined `arrGet`/`arrPut` guards are unchanged. `arrGet`/`arrPut` expanded size is at or below `irbCompilerMinExpandedNodes = 64` and `execGo`/`genGo` are not inlinable candidates (tail calls and non-inlined bodies), so this tier leaves the guarded small accessors to the unchanged assembler inliner and records the remaining safe-expr guard residual as deferred F091 to the follow-on `waist-inliner` or next bounds tier (owner `follow-on waist-inliner or next bounds tier`; trigger `waist-inliner moves general checked-accessor inlining above the assembler or the next bounds tier addresses small-accessor guards`; closure criterion `safe expr_interp preflight Ir strictly below parent and execGo/genGo inlined arrGet/arrPut guard cost reduced with byte-equal output, fixed point, and engine allowance preserved`). This tier does not claim to address the safe-expr residual.

## Safe-sort ownership breakdown

Self `Ir` and shares come from `callgrind_annotate --threshold=100 --inclusive=no` on the normalized-pathname safe `sort_map 200000` parent and child runs above. Parent total `Ir` is 214,541,765; child total `Ir` is 212,541,344 (`-2,000,421`, `-0.9324%`). Both sides execute `sortI64Sift` with the `Array` drop row at 108 self Ir (0.00%); `talmaIncRc` and `sortSetSlot` have no executed self row. The annotated self deltas are `D$$std_2farray$$arrPut` 3,200,000 -> 0, `D$$sort_5fmap$$putA` 1,200,000 -> 0, `D$$sort_5fmap$$runAll` 7,000,046 -> 9,400,045, `D$$sort_5fmap$$putB` 144 -> 0, and `D$$std_2fbuffer$$bufPutByte` 552 -> 0, matching the removed local `putA`/`putB` wrapper calls and identity-drop bindings.

| symbol | parent self Ir | parent share | child self Ir | child share |
|---|---:|---:|---:|---:|
| `talmaDropT$$std_2farray$$Array` | 108 | 0.00% | 108 | 0.00% |
| `talmaIncRc` | 0 | 0.00% | 0 | 0.00% |
| `D$$std_2fsort$$sortSetSlot` | 0 | 0.00% | 0 | 0.00% |
| `D$$std_2fsort$$sortI64Sift` | 194,886,839 | 90.84% | 194,886,839 | 91.69% |



The historical `safe-peers` quiet-host parent-mode session re-measured both profiles
with both C toolchains and the new safe peers. At 16384 files, raw `dir_walk`
`talma` trials span 0.009721-0.013434 s (population variance 1.353e-06), gcc C-O2
trials span 0.009586-0.010009 s (variance 1.532e-08), clang C-O2 trials span
0.009539-0.010148 s (variance 3.949e-08), and raw Rust trials span
0.011036-0.011418 s (variance 1.382e-08); safe Talma trials span
0.011063-0.011386 s (variance 1.105e-08) and safe Rust trials span
0.011149-0.011721 s (variance 3.156e-08). T-W2 is `not met` (raw Talma median
0.009946 s trails gcc C-O2 0.009727 s by 1.02x and clang C-O2 0.009915 s by
1.00x) and S-W2 is `not met` (safe Talma median 0.011125 s trails gcc C-O2 by
1.14x and clang C-O2 by 1.12x). For `sort_map` at 3200000 elements, raw T-W5
`semi-met` rests on the recorded median 0.238338 s being below gcc C-O2
0.265486 s (0.90x) and clang C-O2 0.252190 s (0.95x) but above raw Rust
0.168336 s (1.42x), not on a stable C-O2 or Rust margin; safe S-W5 is `not met`
(safe Talma median 2.838587 s against gcc 0.265486 s, clang 0.252190 s, and safe
Rust 0.262864 s). Safety tax is visible in the safe tables: safe Talma/raw Talma
ratios range 1.12x to 56.53x and safe Rust/raw Rust ratios range 1.01x to 1.56x.
No target is marked `met`.

## Dirraw optimization evidence

This tier optimizes `stdlib/lib/std/dirraw.talma` for the `dir_walk` workload
source that calls `dirOpenRaw`, `dirNextIntoRaw`, and `dirCloseRaw`. The parent
is `tier/dir-raw-iter` at commit
`3cf3d4db97b68256a3b8cfca5becf68e4865ad9e`. Native u32 loads and stores in
`dirraw.talma` assume the supported little-endian targets
`linux-glibc-x86_64` and `linux-glibc-aarch64`, matching `std/stat.talma`.

### Deterministic Callgrind preflight

Parent and child `dir_walk` binaries were built under `/tmp` from the
materialized `tier/dir-raw-iter` tree and the working tree, using each side's
seed, stdlib root, workload source, and byte-identical assembler source. Both
seeds are 1594736 bytes with sha256
`39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`. The
parent inputs were `/tmp/dirraw-fast-parent/parent/current/frozen.clif`,
`/tmp/dirraw-fast-parent/parent/stdlib/lib`,
`/tmp/dirraw-fast-parent/parent/benchmarks/workloads/dir_walk/dir_walk.talma`,
and
`/tmp/dirraw-fast-parent/parent/assembler/target/release/talma_assembler`.
The child inputs were `current/frozen.clif`, `stdlib/lib`,
`benchmarks/workloads/dir_walk/dir_walk.talma`, and
`assembler/target/release/talma_assembler`.

Each side was built with the same commands, substituting the side's seed,
stdlib root, workload source, and assembler:

```sh
<assembler> <seed> <side>_compiler.o
cc -o <side>_compiler <side>_compiler.o
<side>_compiler -I <stdlib-root> <workload-source> > <side>_dir_walk.clif
<assembler> <side>_dir_walk.clif <side>_dir_walk.o
cc -o <side>_dir_walk <side>_dir_walk.o
```

Compiles used `RLIMIT_AS=4000000000` and a 60 s wall cap. Deterministic trees
at 1024, 4096, and 16384 files were generated at
`/tmp/dirraw-fast-preflight/tree_1024`,
`/tmp/dirraw-fast-preflight/tree_4096`, and
`/tmp/dirraw-fast-preflight/tree_16384` with the `benchmarks/workloads/run.sh`
layout outside timing. For each size and side, the binary was copied alone to
the normalized pathname `/tmp/dirraw-fast-work/norm/dir_walk`, then run from
`/home/hakim/Projects/talma-public` with the same environment, tree path, and
caps for both sides, twice per side and size:

```sh
valgrind --tool=callgrind --callgrind-out-file=<path> --quiet \
  /tmp/dirraw-fast-work/norm/dir_walk /tmp/dirraw-fast-preflight/tree_<size>
callgrind_annotate --threshold=100 <path>
```

Callgrind runs used `RLIMIT_AS=32000000000`, a 120 s wall cap per run, and no
CPU cap. Totals are the `PROGRAM TOTALS` row from the threshold-100
annotation.

| size | parent total Ir | child total Ir | delta Ir | relative | parent runs 1/2 | child runs 1/2 | output sha256 |
|---:|---:|---:|---:|---:|---|---|---|
| 1024 | 831504 | 812075 | -19429 | -2.3366% | 831504/831504 | 812075/812075 | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| 4096 | 2665559 | 2615482 | -50077 | -1.8787% | 2665559/2665559 | 2615482/2615482 | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| 16384 | 10001716 | 9830823 | -170893 | -1.7086% | 10001716/10001716 | 9830823/9830823 | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |

The failed unoptimized raw attempt at 16384 recorded parent total 10001658 Ir
and child total 11232927 Ir, delta +1231269 Ir, relative +12.31%, and output
sha256 `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c`.
The preflight child total 9830823 Ir at 16384 is below both that recorded parent
total and the preflight parent total 10001716 Ir. The preflight parent total
differs by 58 Ir from the failed attempt because the normalized tree paths
were different.

The failed unoptimized child function breakdown at 16384 was
`dirRawNextGo` 1795971 Ir, `dirRawCopyName` 1116252 Ir,
`dirNextIntoRaw` 496290 Ir, and remaining helpers 40216 Ir. The optimized child
function breakdown at 16384 is:

| function | Ir |
|---|---:|
| `dirNextIntoRaw` | 1504733 |
| libc `__memchr_avx2` | 1678546 |
| libc `__memcpy_avx_unaligned_erms` | 823380 |
| `dirOpenRaw` | 2680 |
| `dirRawFindFree` | 2087 |
| `dirRawRefill` | 1904 |
| `dirRawSlotBase` | 1112 |
| `dirCloseRaw` | 920 |
| `dirRawPrime` | 920 |
| `dirRawCopyPath` | 680 |
| `dirRawHasNul` | 560 |

Instrument limits: guest `Ir` includes process startup, Valgrind changes the
execution environment, and the count is not a wall-time, cache, or RSS
measurement.

### Allocation evidence

The temporary interposer was built and run under `/tmp`:

```sh
cc -shared -fPIC -o /tmp/dirraw-fast-work/mfl.so /tmp/dirraw-fast-work/mfl.c -ldl
LD_PRELOAD=/tmp/dirraw-fast-work/mfl.so <parent-or-child-binary> \
  /tmp/dirraw-fast-preflight/tree_<size>
```

Each side and size was run twice under `RLIMIT_AS=32000000000`,
`RLIMIT_CPU=60`, and a 60 s wall timeout. The two passes per side and size
returned identical counts and identical stdout hashes. Counts are
malloc/free/live/requested bytes.

| size | parent malloc/free/live/requested | child malloc/free/live/requested | two passes | output sha256 |
|---:|---|---|---|---|
| 1024 | 45/45/0/1386820 | 5/5/0/74180 | identical | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| 4096 | 45/45/0/1386820 | 5/5/0/74180 | identical | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| 16384 | 45/45/0/1386820 | 5/5/0/74180 | identical | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |

Instrument limits: the interposer sees libc `malloc`/`free` and requested
bytes only. It cannot attribute allocation sites, see non-libc storage,
overreads, or reference-count imbalance. Counts include process startup and
workload buffers.

The current quiet-host workload session is recorded in the marked `## Workloads` section above.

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
