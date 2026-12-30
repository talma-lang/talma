# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.187837 s (min 0.185780 s, max 0.196218 s, population variance 1.015e-05), peak RSS 147468 KiB, interposer malloc/free/live/requested bytes 3249872/39051/3210821/115466312. Scaling medians: single-file single M=250=0.004951 s, single M=500=0.008564 s, single M=1000=0.017727 s; modules modules K=10 per=25=0.004856 s, modules K=20 per=25=0.008388 s, modules K=40 per=25=0.016491 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.187837 |
| self-compile peak RSS (KiB) | 147468 |
| self-compile malloc count | 3249872 |
| self-compile free count | 39051 |
| self-compile live count | 3210821 |
| self-compile requested bytes | 115466312 |
| single M=250 median (s) | 0.004951 |
| single M=500 median (s) | 0.008564 |
| single M=1000 median (s) | 0.017727 |
| modules K=10 per=25 median (s) | 0.004856 |
| modules K=20 per=25 median (s) | 0.008388 |
| modules K=40 per=25 median (s) | 0.016491 |
| seed | `current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) |
| source | `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) |
| record | `BENCHMARKS.md` |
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
| parent assembler | `/tmp/talma-inline-multi-parent-pAF0pW/assembler/target/release/talma_assembler` |
| seed path | `current/frozen.clif` |
| seed size | 1759195 bytes |
| seed sha256 | `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.07 1.12 1.02 1/4594 7040 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000892 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-inline-multi-parent-pAF0pW/current/frozen.clif` |
| parent source | /tmp/talma-inline-multi-parent-pAF0pW/current/src/compiler.talma |
| parent lib | /tmp/talma-inline-multi-parent-pAF0pW/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-m48qsllu/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3151929247 | 3036859312 | -115069935 | -3.6508% | `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4` | `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4` |
| single M=250 | 71101858 | 68902997 | -2198861 | -3.0926% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 146891240 | 141334605 | -5556635 | -3.7828% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 311741054 | 295950352 | -15790702 | -5.0653% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 64014828 | 61798773 | -2216055 | -3.4618% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 134925127 | 129328637 | -5596490 | -4.1478% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 287115413 | 271227920 | -15887493 | -5.5335% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.185780 | 0.187837 | 0.196218 | 1.015e-05 | 1759195 | `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 147468 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3249872 free=39051 live=3210821 requested_bytes=115466312`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 147468 |
| malloc count | 3249872 |
| free count | 39051 |
| live count | 3210821 |
| requested bytes | 115466312 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004852 | 0.004951 | 0.005405 | 3.489e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008523 | 0.008564 | 0.008670 | 1.954e-09 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.73x |
| single M=1000 | 1000 | 0.017401 | 0.017727 | 0.018249 | 7.568e-08 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.07x |

Step median ratios: single M=250->single M=500: 1.73x; single M=500->single M=1000: 2.07x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004674 | 0.004856 | 0.005232 | 4.971e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008200 | 0.008388 | 0.009210 | 1.065e-07 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.73x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.016174 | 0.016491 | 0.017669 | 2.210e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 1.97x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.73x; modules K=20 per=25->modules K=40 per=25: 1.97x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-inline-multi-parent-pAF0pW/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000950, 0.000937, 0.000923, 0.001269, 0.000994, 0.000919, 0.000892, 0.000897, 0.000894 | 0.000892 | 0.000923 | 0.001269 | 1.257e-08 |
| self-compile | child | 0.187837, 0.188578, 0.196218, 0.190891, 0.187209, 0.185826, 0.191018, 0.186430, 0.185780 | 0.185780 | 0.187837 | 0.196218 | 1.015e-05 |
| self-compile | parent | 0.201115, 0.200974, 0.198905, 0.201061, 0.201193, 0.202362, 0.201532, 0.198731, 0.198845 | 0.198731 | 0.201061 | 0.202362 | 1.593e-06 |
| controlled-input self-compile | child | 0.187837, 0.188578, 0.196218, 0.190891, 0.187209, 0.185826, 0.191018, 0.186430, 0.185780 | 0.185780 | 0.187837 | 0.196218 | 1.015e-05 |
| controlled-input self-compile | parent | 0.197856, 0.197099, 0.200729, 0.199039, 0.198253, 0.199280, 0.201707, 0.202212, 0.201452 | 0.197099 | 0.199280 | 0.202212 | 3.036e-06 |
| single M=250 | child | 0.004951, 0.004959, 0.004923, 0.004852, 0.004881, 0.004854, 0.005092, 0.005280, 0.005405 | 0.004852 | 0.004951 | 0.005405 | 3.489e-08 |
| single M=250 | parent | 0.004988, 0.005453, 0.005004, 0.005019, 0.005012, 0.004998, 0.005312, 0.005363, 0.005222 | 0.004988 | 0.005019 | 0.005453 | 3.060e-08 |
| single M=500 | child | 0.008585, 0.008539, 0.008670, 0.008630, 0.008606, 0.008562, 0.008552, 0.008564, 0.008523 | 0.008523 | 0.008564 | 0.008670 | 1.954e-09 |
| single M=500 | parent | 0.009314, 0.009563, 0.009101, 0.009012, 0.009026, 0.009030, 0.009024, 0.009049, 0.009233 | 0.009012 | 0.009049 | 0.009563 | 3.129e-08 |
| single M=1000 | child | 0.017596, 0.018104, 0.018249, 0.018076, 0.017758, 0.017401, 0.017727, 0.017613, 0.017535 | 0.017401 | 0.017727 | 0.018249 | 7.568e-08 |
| single M=1000 | parent | 0.018105, 0.017885, 0.017889, 0.018158, 0.019341, 0.019106, 0.018394, 0.018981, 0.018924 | 0.017885 | 0.018394 | 0.019341 | 2.792e-07 |
| modules K=10 per=25 | child | 0.004683, 0.004856, 0.004724, 0.004674, 0.004872, 0.005232, 0.005151, 0.005226, 0.004710 | 0.004674 | 0.004856 | 0.005232 | 4.971e-08 |
| modules K=10 per=25 | parent | 0.005542, 0.004896, 0.005296, 0.004867, 0.004896, 0.005248, 0.005123, 0.005034, 0.005327 | 0.004867 | 0.005123 | 0.005542 | 4.862e-08 |
| modules K=20 per=25 | child | 0.008200, 0.008299, 0.008388, 0.009022, 0.008398, 0.008379, 0.008363, 0.009210, 0.008598 | 0.008200 | 0.008388 | 0.009210 | 1.065e-07 |
| modules K=20 per=25 | parent | 0.008937, 0.009687, 0.009011, 0.009038, 0.009093, 0.010584, 0.009625, 0.009322, 0.009701 | 0.008937 | 0.009322 | 0.010584 | 2.450e-07 |
| modules K=40 per=25 | child | 0.017669, 0.016957, 0.017053, 0.016491, 0.016259, 0.016264, 0.016174, 0.016279, 0.016587 | 0.016174 | 0.016491 | 0.017669 | 2.210e-07 |
| modules K=40 per=25 | parent | 0.018514, 0.019391, 0.018428, 0.019263, 0.020004, 0.018304, 0.018301, 0.018878, 0.018583 | 0.018301 | 0.018583 | 0.020004 | 3.064e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-inline-multi-parent-pAF0pW/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`), parent source `/tmp/talma-inline-multi-parent-pAF0pW/current/src/compiler.talma`, parent lib `/tmp/talma-inline-multi-parent-pAF0pW/current/lib`, and parent assembler `/tmp/talma-inline-multi-parent-pAF0pW/assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.201061 | 0.187837 | -0.013224 | -6.58% |
| controlled-input self-compile median wall time (s) | 0.199280 | 0.187837 | -0.011443 | -5.74% |
| self-compile peak RSS (KiB) | 147056 | 147468 | 412 | +0.28% |
| own-source compiler source bytes | 879850 | 879850 | 0 | +0.00% |
| own-source CLIF bytes | 1759195 | 1759195 | 0 | +0.00% |
| compiler .text bytes | 371799 | 368943 | -2856 | -0.77% |
| self-compile malloc | 3249904 | 3249872 | -32 | -0.00% |
| self-compile free | 39083 | 39051 | -32 | -0.08% |
| self-compile live | 3210821 | 3210821 | 0 | +0.00% |
| self-compile requested_bytes | 115470408 | 115466312 | -4096 | -0.00% |
| single M=250 median (s) | 0.005019 | 0.004951 | -0.000068 | -1.35% |
| single M=500 median (s) | 0.009049 | 0.008564 | -0.000485 | -5.36% |
| single M=1000 median (s) | 0.018394 | 0.017727 | -0.000667 | -3.63% |
| modules K=10 per=25 median (s) | 0.005123 | 0.004856 | -0.000267 | -5.21% |
| modules K=20 per=25 median (s) | 0.009322 | 0.008388 | -0.000934 | -10.02% |
| modules K=40 per=25 median (s) | 0.018583 | 0.016491 | -0.002092 | -11.26% |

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
| literal_search | 256000000 (buffer bytes) | 0.099151 | 0.230143 | 0.092408 | 0.065872 | 0.069010 | 0.43x | 1.07x | 1.51x | 1.44x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010093 | 0.010242 | 0.009883 | 0.009960 | 0.011401 | 0.99x | 1.02x | 1.01x | 0.89x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051315 | 0.243416 | 0.070753 | 0.045461 | 0.044860 | 0.21x | 0.73x | 1.13x | 1.14x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.081250 | 0.167632 | 0.092069 | 0.090808 | 0.091952 | 0.48x | 0.88x | 0.89x | 0.88x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.192272 | 0.406505 | 0.328269 | 0.362722 | 0.240815 | 0.47x | 0.59x | 0.53x | 0.80x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| collections root | `collections/lib` |
| collections tree sha256 | `d4fd54a16395b84ed63e3d8b06718d3ad5ef1f8779fe40ef62705dec5a5c8790` |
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
| host loadavg | 0.75 1.04 1.00 1/4594 7352 |
| cpu frequency | 5475.517 MHz |
| instrument floor | 0.000925 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-inline-multi-parent-pAF0pW/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) |
| parent assembler | `/tmp/talma-inline-multi-parent-pAF0pW/assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-inline-multi-parent-pAF0pW/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent collections root | `/tmp/talma-inline-multi-parent-pAF0pW/collections/lib` |
| parent collections tree sha256 | `d4fd54a16395b84ed63e3d8b06718d3ad5ef1f8779fe40ef62705dec5a5c8790` |
| parent workload root | `/tmp/talma-inline-multi-parent-pAF0pW/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-inline-multi-parent-pAF0pW/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-inline-multi-parent-pAF0pW/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-inline-multi-parent-pAF0pW/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-inline-multi-parent-pAF0pW/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-inline-multi-parent-pAF0pW/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006664 | 0.006967 | 0.007555 | 8.477e-08 | 0.014952 | 0.015571 | 0.015890 | 8.826e-08 | 0.006486 | 0.006581 | 0.006953 | 2.347e-08 | 0.004849 | 0.004869 | 0.005808 | 9.437e-08 | 0.004984 | 0.005327 | 0.006370 | 1.526e-07 | 0.45x | 1.06x | 1.43x | 1.31x |
| 64000000 | 0.024210 | 0.025047 | 0.025810 | 2.491e-07 | 0.056346 | 0.057230 | 0.059934 | 1.871e-06 | 0.022870 | 0.024192 | 0.026838 | 1.258e-06 | 0.016811 | 0.017737 | 0.019501 | 1.082e-06 | 0.016924 | 0.017784 | 0.020316 | 9.974e-07 | 0.44x | 1.04x | 1.41x | 1.41x |
| 256000000 | 0.095632 | 0.099151 | 0.100358 | 2.452e-06 | 0.221689 | 0.230143 | 0.231638 | 1.527e-05 | 0.090309 | 0.092408 | 0.097722 | 4.811e-06 | 0.065010 | 0.065872 | 0.075600 | 9.795e-06 | 0.067456 | 0.069010 | 0.078113 | 9.057e-06 | 0.43x | 1.07x | 1.51x | 1.44x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001569 | 0.001626 | 0.002145 | 2.875e-08 | 0.001554 | 0.001568 | 0.001764 | 3.984e-09 | 0.001535 | 0.001561 | 0.001606 | 4.631e-10 | 0.001459 | 0.001567 | 0.001753 | 5.870e-09 | 0.001732 | 0.001785 | 0.001948 | 5.500e-09 | 1.04x | 1.04x | 1.04x | 0.91x |
| 4096 | 0.003193 | 0.003223 | 0.003944 | 5.987e-08 | 0.003211 | 0.003240 | 0.003273 | 3.907e-10 | 0.003177 | 0.003216 | 0.003381 | 3.203e-09 | 0.003100 | 0.003230 | 0.003509 | 1.248e-08 | 0.003631 | 0.003649 | 0.003933 | 8.544e-09 | 0.99x | 1.00x | 1.00x | 0.88x |
| 16384 | 0.009857 | 0.010093 | 0.012166 | 6.305e-07 | 0.009743 | 0.010242 | 0.011712 | 3.020e-07 | 0.009679 | 0.009883 | 0.010956 | 1.372e-07 | 0.009735 | 0.009960 | 0.012043 | 5.208e-07 | 0.011166 | 0.011401 | 0.011988 | 5.591e-08 | 0.99x | 1.02x | 1.01x | 0.89x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003867 | 0.003901 | 0.004150 | 1.103e-08 | 0.015747 | 0.015922 | 0.016239 | 2.332e-08 | 0.005115 | 0.005210 | 0.005535 | 1.839e-08 | 0.003521 | 0.003620 | 0.003966 | 2.045e-08 | 0.003443 | 0.003467 | 0.003648 | 3.532e-09 | 0.25x | 0.75x | 1.08x | 1.13x |
| 400000 | 0.013061 | 0.013535 | 0.014222 | 1.299e-07 | 0.060500 | 0.061061 | 0.062288 | 3.257e-07 | 0.017857 | 0.018466 | 0.019445 | 2.498e-07 | 0.011317 | 0.011605 | 0.012263 | 7.826e-08 | 0.011018 | 0.011490 | 0.012653 | 2.319e-07 | 0.22x | 0.73x | 1.17x | 1.18x |
| 1600000 | 0.050639 | 0.051315 | 0.052787 | 3.872e-07 | 0.240694 | 0.243416 | 0.246457 | 2.386e-06 | 0.070082 | 0.070753 | 0.072390 | 5.290e-07 | 0.044762 | 0.045461 | 0.046790 | 2.877e-07 | 0.043584 | 0.044860 | 0.046278 | 8.405e-07 | 0.21x | 0.73x | 1.13x | 1.14x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005335 | 0.005601 | 0.006088 | 5.777e-08 | 0.010967 | 0.011436 | 0.012527 | 2.312e-07 | 0.005859 | 0.006154 | 0.007317 | 2.427e-07 | 0.005921 | 0.006223 | 0.007780 | 3.006e-07 | 0.006055 | 0.006269 | 0.007150 | 1.112e-07 | 0.49x | 0.91x | 0.90x | 0.89x |
| 2000000 | 0.019881 | 0.020666 | 0.023211 | 9.165e-07 | 0.041622 | 0.042782 | 0.043743 | 4.845e-07 | 0.022205 | 0.023281 | 0.024542 | 4.325e-07 | 0.021710 | 0.022992 | 0.023280 | 2.926e-07 | 0.021767 | 0.024016 | 0.025700 | 1.327e-06 | 0.48x | 0.89x | 0.90x | 0.86x |
| 8000000 | 0.079652 | 0.081250 | 0.082404 | 6.417e-07 | 0.166446 | 0.167632 | 0.169979 | 8.975e-07 | 0.088803 | 0.092069 | 0.094460 | 2.591e-06 | 0.088770 | 0.090808 | 0.092706 | 1.316e-06 | 0.090896 | 0.091952 | 0.094326 | 8.630e-07 | 0.48x | 0.88x | 0.89x | 0.88x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008021 | 0.008475 | 0.009284 | 1.444e-07 | 0.020633 | 0.020831 | 0.021000 | 1.675e-08 | 0.013417 | 0.013826 | 0.014078 | 6.038e-08 | 0.012040 | 0.012504 | 0.012963 | 6.715e-08 | 0.007092 | 0.007246 | 0.008017 | 9.840e-08 | 0.41x | 0.61x | 0.68x | 1.17x |
| 800000 | 0.036198 | 0.038094 | 0.038469 | 9.361e-07 | 0.086633 | 0.089514 | 0.090122 | 1.616e-06 | 0.055754 | 0.056929 | 0.057413 | 2.957e-07 | 0.051287 | 0.052736 | 0.053739 | 1.029e-06 | 0.031775 | 0.032966 | 0.033428 | 2.993e-07 | 0.43x | 0.67x | 0.72x | 1.16x |
| 3200000 | 0.173903 | 0.192272 | 0.205734 | 1.263e-04 | 0.394367 | 0.406505 | 0.411242 | 4.303e-05 | 0.255518 | 0.328269 | 0.372412 | 2.057e-03 | 0.301081 | 0.362722 | 0.428210 | 1.808e-03 | 0.158146 | 0.240815 | 0.442959 | 1.305e-02 | 0.47x | 0.59x | 0.53x | 0.80x |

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
| empty-process floor | control | control | 0.000986, 0.000949, 0.000983, 0.000953, 0.000937, 0.000934, 0.000935, 0.000925, 0.000937 | 0.000925 | 0.000937 | 0.000986 | 4.251e-10 |
| literal_search | 16000000 | talma | 0.006894, 0.006942, 0.006840, 0.006664, 0.007411, 0.007023, 0.007437, 0.006967, 0.007555 | 0.006664 | 0.006967 | 0.007555 | 8.477e-08 |
| literal_search | 16000000 | talma-parent | 0.006772, 0.006827, 0.007382, 0.006545, 0.006974, 0.007285, 0.007202, 0.007053, 0.007317 | 0.006545 | 0.007053 | 0.007382 | 7.186e-08 |
| literal_search | 16000000 | c0 | 0.015840, 0.015652, 0.015462, 0.015202, 0.014952, 0.015738, 0.015272, 0.015571, 0.015890 | 0.014952 | 0.015571 | 0.015890 | 8.826e-08 |
| literal_search | 16000000 | c2 | 0.006508, 0.006580, 0.006581, 0.006726, 0.006818, 0.006585, 0.006488, 0.006486, 0.006953 | 0.006486 | 0.006581 | 0.006953 | 2.347e-08 |
| literal_search | 16000000 | clang | 0.004864, 0.004891, 0.005084, 0.005303, 0.004853, 0.004869, 0.004854, 0.004849, 0.005808 | 0.004849 | 0.004869 | 0.005808 | 9.437e-08 |
| literal_search | 16000000 | rust | 0.005107, 0.006370, 0.005327, 0.005354, 0.005394, 0.004984, 0.005430, 0.005091, 0.005097 | 0.004984 | 0.005327 | 0.006370 | 1.526e-07 |
| literal_search | 64000000 | talma | 0.025810, 0.024554, 0.024630, 0.025485, 0.025047, 0.025380, 0.025283, 0.024595, 0.024210 | 0.024210 | 0.025047 | 0.025810 | 2.491e-07 |
| literal_search | 64000000 | talma-parent | 0.024131, 0.024790, 0.026382, 0.024891, 0.024919, 0.024196, 0.025404, 0.025100, 0.024844 | 0.024131 | 0.024891 | 0.026382 | 3.954e-07 |
| literal_search | 64000000 | c0 | 0.057230, 0.059213, 0.056488, 0.058449, 0.059934, 0.056520, 0.056346, 0.059702, 0.057080 | 0.056346 | 0.057230 | 0.059934 | 1.871e-06 |
| literal_search | 64000000 | c2 | 0.025302, 0.024345, 0.023868, 0.023438, 0.022870, 0.023631, 0.024192, 0.025014, 0.026838 | 0.022870 | 0.024192 | 0.026838 | 1.258e-06 |
| literal_search | 64000000 | clang | 0.016811, 0.019501, 0.017626, 0.017737, 0.019092, 0.019384, 0.016956, 0.018622, 0.016854 | 0.016811 | 0.017737 | 0.019501 | 1.082e-06 |
| literal_search | 64000000 | rust | 0.016924, 0.017241, 0.017784, 0.018689, 0.018653, 0.017140, 0.017556, 0.020316, 0.018121 | 0.016924 | 0.017784 | 0.020316 | 9.974e-07 |
| literal_search | 256000000 | talma | 0.099151, 0.099855, 0.099335, 0.097978, 0.096219, 0.099904, 0.098642, 0.095632, 0.100358 | 0.095632 | 0.099151 | 0.100358 | 2.452e-06 |
| literal_search | 256000000 | talma-parent | 0.094849, 0.095901, 0.094609, 0.097733, 0.098002, 0.098440, 0.097433, 0.097707, 0.099631 | 0.094609 | 0.097707 | 0.099631 | 2.510e-06 |
| literal_search | 256000000 | c0 | 0.222903, 0.231638, 0.230143, 0.222896, 0.230514, 0.231347, 0.231006, 0.221689, 0.229124 | 0.221689 | 0.230143 | 0.231638 | 1.527e-05 |
| literal_search | 256000000 | c2 | 0.091466, 0.095024, 0.093998, 0.092408, 0.093377, 0.097722, 0.090309, 0.091464, 0.091139 | 0.090309 | 0.092408 | 0.097722 | 4.811e-06 |
| literal_search | 256000000 | clang | 0.065534, 0.065106, 0.066169, 0.075600, 0.067982, 0.065728, 0.065872, 0.065010, 0.066827 | 0.065010 | 0.065872 | 0.075600 | 9.795e-06 |
| literal_search | 256000000 | rust | 0.068374, 0.069010, 0.068965, 0.067456, 0.070551, 0.078113, 0.071687, 0.071364, 0.068757 | 0.067456 | 0.069010 | 0.078113 | 9.057e-06 |
| dir_walk | 1024 | talma | 0.002145, 0.001701, 0.001603, 0.001603, 0.001635, 0.001635, 0.001626, 0.001575, 0.001569 | 0.001569 | 0.001626 | 0.002145 | 2.875e-08 |
| dir_walk | 1024 | talma-parent | 0.001591, 0.001622, 0.001574, 0.001569, 0.001567, 0.001590, 0.001566, 0.001563, 0.001641 | 0.001563 | 0.001574 | 0.001641 | 6.751e-10 |
| dir_walk | 1024 | c0 | 0.001572, 0.001562, 0.001609, 0.001764, 0.001568, 0.001568, 0.001555, 0.001565, 0.001554 | 0.001554 | 0.001568 | 0.001764 | 3.984e-09 |
| dir_walk | 1024 | c2 | 0.001578, 0.001535, 0.001596, 0.001560, 0.001545, 0.001558, 0.001606, 0.001571, 0.001561 | 0.001535 | 0.001561 | 0.001606 | 4.631e-10 |
| dir_walk | 1024 | clang | 0.001662, 0.001753, 0.001585, 0.001572, 0.001567, 0.001554, 0.001459, 0.001558, 0.001560 | 0.001459 | 0.001567 | 0.001753 | 5.870e-09 |
| dir_walk | 1024 | rust | 0.001919, 0.001825, 0.001948, 0.001785, 0.001753, 0.001746, 0.001745, 0.001732, 0.001820 | 0.001732 | 0.001785 | 0.001948 | 5.500e-09 |
| dir_walk | 4096 | talma | 0.003209, 0.003626, 0.003251, 0.003223, 0.003202, 0.003219, 0.003390, 0.003944, 0.003193 | 0.003193 | 0.003223 | 0.003944 | 5.987e-08 |
| dir_walk | 4096 | talma-parent | 0.003414, 0.003281, 0.003233, 0.003235, 0.003227, 0.003317, 0.003435, 0.003252, 0.003221 | 0.003221 | 0.003252 | 0.003435 | 5.962e-09 |
| dir_walk | 4096 | c0 | 0.003240, 0.003240, 0.003223, 0.003211, 0.003260, 0.003248, 0.003223, 0.003215, 0.003273 | 0.003211 | 0.003240 | 0.003273 | 3.907e-10 |
| dir_walk | 4096 | c2 | 0.003218, 0.003208, 0.003195, 0.003381, 0.003238, 0.003216, 0.003219, 0.003177, 0.003198 | 0.003177 | 0.003216 | 0.003381 | 3.203e-09 |
| dir_walk | 4096 | clang | 0.003211, 0.003214, 0.003339, 0.003100, 0.003217, 0.003230, 0.003509, 0.003372, 0.003289 | 0.003100 | 0.003230 | 0.003509 | 1.248e-08 |
| dir_walk | 4096 | rust | 0.003654, 0.003650, 0.003631, 0.003641, 0.003632, 0.003649, 0.003635, 0.003727, 0.003933 | 0.003631 | 0.003649 | 0.003933 | 8.544e-09 |
| dir_walk | 16384 | talma | 0.010366, 0.009905, 0.011770, 0.010093, 0.010086, 0.012166, 0.010080, 0.009857, 0.010521 | 0.009857 | 0.010093 | 0.012166 | 6.305e-07 |
| dir_walk | 16384 | talma-parent | 0.009821, 0.010041, 0.009821, 0.009894, 0.010047, 0.009864, 0.009873, 0.009910, 0.009880 | 0.009821 | 0.009880 | 0.010047 | 6.249e-09 |
| dir_walk | 16384 | c0 | 0.010321, 0.010242, 0.011712, 0.010167, 0.009892, 0.010605, 0.010259, 0.009743, 0.009933 | 0.009743 | 0.010242 | 0.011712 | 3.020e-07 |
| dir_walk | 16384 | c2 | 0.009679, 0.009985, 0.009707, 0.009906, 0.009826, 0.009883, 0.010956, 0.010004, 0.009695 | 0.009679 | 0.009883 | 0.010956 | 1.372e-07 |
| dir_walk | 16384 | clang | 0.009848, 0.009735, 0.009960, 0.010031, 0.009886, 0.010956, 0.012043, 0.010456, 0.009742 | 0.009735 | 0.009960 | 0.012043 | 5.208e-07 |
| dir_walk | 16384 | rust | 0.011988, 0.011540, 0.011306, 0.011570, 0.011166, 0.011463, 0.011339, 0.011174, 0.011401 | 0.011166 | 0.011401 | 0.011988 | 5.591e-08 |
| json_filter | 100000 | talma | 0.004028, 0.003899, 0.003901, 0.003884, 0.003875, 0.003901, 0.004150, 0.004122, 0.003867 | 0.003867 | 0.003901 | 0.004150 | 1.103e-08 |
| json_filter | 100000 | talma-parent | 0.004009, 0.003928, 0.003889, 0.004133, 0.003990, 0.003871, 0.004139, 0.003942, 0.003974 | 0.003871 | 0.003974 | 0.004139 | 8.182e-09 |
| json_filter | 100000 | c0 | 0.016171, 0.015922, 0.016239, 0.015830, 0.016079, 0.015872, 0.015988, 0.015747, 0.015909 | 0.015747 | 0.015922 | 0.016239 | 2.332e-08 |
| json_filter | 100000 | c2 | 0.005322, 0.005535, 0.005161, 0.005210, 0.005344, 0.005415, 0.005180, 0.005134, 0.005115 | 0.005115 | 0.005210 | 0.005535 | 1.839e-08 |
| json_filter | 100000 | clang | 0.003643, 0.003620, 0.003753, 0.003521, 0.003525, 0.003548, 0.003555, 0.003966, 0.003797 | 0.003521 | 0.003620 | 0.003966 | 2.045e-08 |
| json_filter | 100000 | rust | 0.003463, 0.003451, 0.003453, 0.003469, 0.003443, 0.003648, 0.003497, 0.003496, 0.003467 | 0.003443 | 0.003467 | 0.003648 | 3.532e-09 |
| json_filter | 400000 | talma | 0.013542, 0.013491, 0.013653, 0.013061, 0.014222, 0.014180, 0.013535, 0.013477, 0.013256 | 0.013061 | 0.013535 | 0.014222 | 1.299e-07 |
| json_filter | 400000 | talma-parent | 0.013638, 0.013213, 0.013247, 0.013616, 0.013217, 0.012963, 0.012861, 0.014422, 0.013362 | 0.012861 | 0.013247 | 0.014422 | 1.914e-07 |
| json_filter | 400000 | c0 | 0.060500, 0.060883, 0.061061, 0.062288, 0.061234, 0.060742, 0.060640, 0.061987, 0.061112 | 0.060500 | 0.061061 | 0.062288 | 3.257e-07 |
| json_filter | 400000 | c2 | 0.018686, 0.019303, 0.018077, 0.018466, 0.018184, 0.018432, 0.017857, 0.018498, 0.019445 | 0.017857 | 0.018466 | 0.019445 | 2.498e-07 |
| json_filter | 400000 | clang | 0.011694, 0.011681, 0.011466, 0.011605, 0.011398, 0.011317, 0.011882, 0.012263, 0.011397 | 0.011317 | 0.011605 | 0.012263 | 7.826e-08 |
| json_filter | 400000 | rust | 0.011095, 0.011018, 0.011187, 0.011522, 0.011551, 0.012653, 0.011490, 0.011162, 0.011883 | 0.011018 | 0.011490 | 0.012653 | 2.319e-07 |
| json_filter | 1600000 | talma | 0.052787, 0.051944, 0.051315, 0.050639, 0.051028, 0.051511, 0.051034, 0.051111, 0.052016 | 0.050639 | 0.051315 | 0.052787 | 3.872e-07 |
| json_filter | 1600000 | talma-parent | 0.050844, 0.052785, 0.052355, 0.053041, 0.052160, 0.051223, 0.052491, 0.051681, 0.051256 | 0.050844 | 0.052160 | 0.053041 | 5.206e-07 |
| json_filter | 1600000 | c0 | 0.243438, 0.243416, 0.244626, 0.244433, 0.242135, 0.240694, 0.243104, 0.246457, 0.242652 | 0.240694 | 0.243416 | 0.246457 | 2.386e-06 |
| json_filter | 1600000 | c2 | 0.070915, 0.070938, 0.072390, 0.070082, 0.070563, 0.072075, 0.070467, 0.070454, 0.070753 | 0.070082 | 0.070753 | 0.072390 | 5.290e-07 |
| json_filter | 1600000 | clang | 0.045665, 0.044762, 0.045810, 0.045512, 0.045227, 0.045169, 0.045229, 0.045461, 0.046790 | 0.044762 | 0.045461 | 0.046790 | 2.877e-07 |
| json_filter | 1600000 | rust | 0.044859, 0.045355, 0.043584, 0.046278, 0.043736, 0.043666, 0.045398, 0.044860, 0.045704 | 0.043584 | 0.044860 | 0.046278 | 8.405e-07 |
| expr_interp | 500000 | talma | 0.005645, 0.005601, 0.005377, 0.005366, 0.005715, 0.006088, 0.005773, 0.005335, 0.005346 | 0.005335 | 0.005601 | 0.006088 | 5.777e-08 |
| expr_interp | 500000 | talma-parent | 0.006393, 0.006348, 0.005778, 0.005806, 0.005860, 0.006567, 0.007080, 0.006096, 0.006246 | 0.005778 | 0.006246 | 0.007080 | 1.572e-07 |
| expr_interp | 500000 | c0 | 0.010967, 0.011436, 0.012527, 0.011626, 0.011587, 0.012093, 0.011184, 0.011358, 0.010999 | 0.010967 | 0.011436 | 0.012527 | 2.312e-07 |
| expr_interp | 500000 | c2 | 0.005892, 0.005881, 0.005859, 0.007317, 0.006948, 0.006612, 0.006164, 0.006055, 0.006154 | 0.005859 | 0.006154 | 0.007317 | 2.427e-07 |
| expr_interp | 500000 | clang | 0.005921, 0.006650, 0.006255, 0.006223, 0.005999, 0.005960, 0.006185, 0.006636, 0.007780 | 0.005921 | 0.006223 | 0.007780 | 3.006e-07 |
| expr_interp | 500000 | rust | 0.006135, 0.006269, 0.006701, 0.006590, 0.006121, 0.006325, 0.006055, 0.007150, 0.006252 | 0.006055 | 0.006269 | 0.007150 | 1.112e-07 |
| expr_interp | 2000000 | talma | 0.021452, 0.020152, 0.021715, 0.019881, 0.020337, 0.021005, 0.020666, 0.020650, 0.023211 | 0.019881 | 0.020666 | 0.023211 | 9.165e-07 |
| expr_interp | 2000000 | talma-parent | 0.024062, 0.022420, 0.022507, 0.022417, 0.023057, 0.021787, 0.022332, 0.024884, 0.022227 | 0.021787 | 0.022420 | 0.024884 | 8.806e-07 |
| expr_interp | 2000000 | c0 | 0.043743, 0.043440, 0.042782, 0.042138, 0.042161, 0.041622, 0.042674, 0.043689, 0.042946 | 0.041622 | 0.042782 | 0.043743 | 4.845e-07 |
| expr_interp | 2000000 | c2 | 0.023555, 0.023281, 0.023443, 0.022205, 0.022445, 0.023284, 0.024542, 0.022690, 0.022889 | 0.022205 | 0.023281 | 0.024542 | 4.325e-07 |
| expr_interp | 2000000 | clang | 0.023074, 0.021826, 0.023132, 0.023076, 0.021710, 0.022992, 0.023280, 0.022731, 0.022802 | 0.021710 | 0.022992 | 0.023280 | 2.926e-07 |
| expr_interp | 2000000 | rust | 0.024075, 0.024572, 0.022314, 0.024450, 0.022862, 0.023876, 0.025700, 0.024016, 0.021767 | 0.021767 | 0.024016 | 0.025700 | 1.327e-06 |
| expr_interp | 8000000 | talma | 0.081537, 0.082404, 0.080427, 0.081250, 0.082230, 0.079652, 0.080851, 0.081386, 0.081192 | 0.079652 | 0.081250 | 0.082404 | 6.417e-07 |
| expr_interp | 8000000 | talma-parent | 0.087053, 0.087902, 0.087199, 0.087527, 0.088458, 0.088197, 0.086882, 0.086374, 0.086792 | 0.086374 | 0.087199 | 0.088458 | 4.299e-07 |
| expr_interp | 8000000 | c0 | 0.166854, 0.166446, 0.167941, 0.167446, 0.167900, 0.167632, 0.167792, 0.167046, 0.169979 | 0.166446 | 0.167632 | 0.169979 | 8.975e-07 |
| expr_interp | 8000000 | c2 | 0.092069, 0.092461, 0.094460, 0.090114, 0.090035, 0.090393, 0.092183, 0.092105, 0.088803 | 0.088803 | 0.092069 | 0.094460 | 2.591e-06 |
| expr_interp | 8000000 | clang | 0.090808, 0.090787, 0.092706, 0.091709, 0.090185, 0.091006, 0.088770, 0.092491, 0.090296 | 0.088770 | 0.090808 | 0.092706 | 1.316e-06 |
| expr_interp | 8000000 | rust | 0.090896, 0.092661, 0.091679, 0.092609, 0.092425, 0.094326, 0.091544, 0.091605, 0.091952 | 0.090896 | 0.091952 | 0.094326 | 8.630e-07 |
| sort_map | 200000 | talma | 0.008180, 0.008146, 0.008857, 0.009284, 0.008437, 0.008021, 0.008808, 0.008613, 0.008475 | 0.008021 | 0.008475 | 0.009284 | 1.444e-07 |
| sort_map | 200000 | talma-parent | 0.008200, 0.008219, 0.008129, 0.009379, 0.008335, 0.008245, 0.008309, 0.009024, 0.008955 | 0.008129 | 0.008309 | 0.009379 | 1.867e-07 |
| sort_map | 200000 | c0 | 0.020664, 0.020633, 0.020658, 0.020831, 0.020920, 0.020937, 0.021000, 0.020899, 0.020762 | 0.020633 | 0.020831 | 0.021000 | 1.675e-08 |
| sort_map | 200000 | c2 | 0.014015, 0.013417, 0.014012, 0.013935, 0.013826, 0.014078, 0.013537, 0.013581, 0.013478 | 0.013417 | 0.013826 | 0.014078 | 6.038e-08 |
| sort_map | 200000 | clang | 0.012313, 0.012504, 0.012613, 0.012306, 0.012688, 0.012340, 0.012680, 0.012040, 0.012963 | 0.012040 | 0.012504 | 0.012963 | 6.715e-08 |
| sort_map | 200000 | rust | 0.007189, 0.007115, 0.007173, 0.008017, 0.007092, 0.007815, 0.007246, 0.007540, 0.007259 | 0.007092 | 0.007246 | 0.008017 | 9.840e-08 |
| sort_map | 800000 | talma | 0.038371, 0.036210, 0.038469, 0.036242, 0.038094, 0.038460, 0.037588, 0.038219, 0.036198 | 0.036198 | 0.038094 | 0.038469 | 9.361e-07 |
| sort_map | 800000 | talma-parent | 0.039064, 0.038744, 0.036796, 0.039422, 0.035989, 0.037531, 0.035344, 0.035066, 0.034979 | 0.034979 | 0.036796 | 0.039422 | 2.787e-06 |
| sort_map | 800000 | c0 | 0.086828, 0.086633, 0.089514, 0.089663, 0.089552, 0.089571, 0.087447, 0.090122, 0.089013 | 0.086633 | 0.089514 | 0.090122 | 1.616e-06 |
| sort_map | 800000 | c2 | 0.055754, 0.057413, 0.057207, 0.057149, 0.056143, 0.056929, 0.056458, 0.056240, 0.057109 | 0.055754 | 0.056929 | 0.057413 | 2.957e-07 |
| sort_map | 800000 | clang | 0.053695, 0.052736, 0.051416, 0.053652, 0.053739, 0.053428, 0.051836, 0.051482, 0.051287 | 0.051287 | 0.052736 | 0.053739 | 1.029e-06 |
| sort_map | 800000 | rust | 0.031775, 0.033428, 0.032347, 0.033400, 0.032558, 0.032966, 0.033142, 0.032321, 0.033301 | 0.031775 | 0.032966 | 0.033428 | 2.993e-07 |
| sort_map | 3200000 | talma | 0.192272, 0.173903, 0.205734, 0.193156, 0.175025, 0.175547, 0.193641, 0.195924, 0.174708 | 0.173903 | 0.192272 | 0.205734 | 1.263e-04 |
| sort_map | 3200000 | talma-parent | 0.195904, 0.195926, 0.203318, 0.183660, 0.197252, 0.177642, 0.198872, 0.191333, 0.197398 | 0.177642 | 0.195926 | 0.203318 | 5.769e-05 |
| sort_map | 3200000 | c0 | 0.406505, 0.411242, 0.400619, 0.406933, 0.409937, 0.408322, 0.395140, 0.394367, 0.394446 | 0.394367 | 0.406505 | 0.411242 | 4.303e-05 |
| sort_map | 3200000 | c2 | 0.259349, 0.255518, 0.260195, 0.269018, 0.355343, 0.348740, 0.342107, 0.328269, 0.372412 | 0.255518 | 0.328269 | 0.372412 | 2.057e-03 |
| sort_map | 3200000 | clang | 0.301081, 0.422450, 0.428210, 0.362722, 0.314683, 0.328928, 0.380966, 0.392019, 0.356779 | 0.301081 | 0.362722 | 0.428210 | 1.808e-03 |
| sort_map | 3200000 | rust | 0.416923, 0.442959, 0.410217, 0.286246, 0.240815, 0.158223, 0.158146, 0.169409, 0.169470 | 0.158146 | 0.240815 | 0.442959 | 1.305e-02 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007053 | 0.006967 | -0.000086 | -1.22% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024891 | 0.025047 | 0.000156 | +0.63% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.097707 | 0.099151 | 0.001444 | +1.48% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001574 | 0.001626 | 0.000052 | +3.30% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003252 | 0.003223 | -0.000029 | -0.89% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009880 | 0.010093 | 0.000213 | +2.16% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003974 | 0.003901 | -0.000073 | -1.84% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013247 | 0.013535 | 0.000288 | +2.17% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.052160 | 0.051315 | -0.000845 | -1.62% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006246 | 0.005601 | -0.000645 | -10.33% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022420 | 0.020666 | -0.001754 | -7.82% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087199 | 0.081250 | -0.005949 | -6.82% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008309 | 0.008475 | 0.000166 | +2.00% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.036796 | 0.038094 | 0.001298 | +3.53% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.195926 | 0.192272 | -0.003654 | -1.86% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.60x; 64000000->256000000: 3.96x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.98x; 4096->16384: 3.13x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.47x; 400000->1600000: 3.79x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.69x; 2000000->8000000: 3.93x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.49x; 800000->3200000: 5.05x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251504 | 251504 | 251992 | 252004 | 251996 | 252252 |
| dir_walk | 16384 | 20532 | 20532 | 20532 | 20532 | 20532 | 20536 |
| json_filter | 1600000 | 107300 | 107296 | 107796 | 107552 | 107860 | 108168 |
| expr_interp | 8000000 | 501508 | 501508 | 501768 | 502000 | 501704 | 502320 |
| sort_map | 3200000 | 26440 | 26444 | 27068 | 26764 | 26760 | 27364 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23744 | 23736 | -8 | 50792 | 50792 | 0 |
| dir_walk | 321920 | 321912 | -8 | 78288 | 78280 | -8 |
| json_filter | 28712 | 28704 | -8 | 50960 | 50952 | -8 |
| expr_interp | 23576 | 23560 | -16 | 46424 | 46416 | -8 |
| sort_map | 23592 | 23584 | -8 | 46696 | 46680 | -16 |

## Safe peers

Separate production safe-peer profile for the same five workloads and deterministic inputs: safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic Rust using `Vec`, slices, iterators, and standard collections with `#![forbid(unsafe_code)]`. C peers are unchanged and shared with the raw profile. The raw profile remains the compiler diagnostic; the safe profile is the product target.

## Safe peer conditions

| item | value |
|---|---|
| collections root | `collections/lib` |
| collections tree sha256 | `d4fd54a16395b84ed63e3d8b06718d3ad5ef1f8779fe40ef62705dec5a5c8790` |
| safe Talma include roots | `-I stdlib/lib -I collections/lib` |
| safe Rust flags | `-O` |
| safe output equality | raw stdout of talma-safe, rust-safe, talma, talma-parent, c0, c2, clang, and rust compared with `cmp` before timing (eight-way byte-equal) |
| profile contract | raw profile = raw unchecked kernels (gcc -O2, clang -O2, raw Rust rustc -O, raw Talma) is the compiler diagnostic; safe profile = safe idiomatic Talma and safe idiomatic Rust with C peers unchanged is the product target; safety tax = safe/raw median ratios |

## Safe source identity

| workload | language | source | sha256 |
|---|---|---|---|
| literal_search | talma-safe | `benchmarks/workloads/literal_search/safe/literal_search.talma` | `4f4b8e17787c278e3f8f6a8aa3ebf561f6e1a75459c29ec82fdfefa880caf1ee` |
| literal_search | rust-safe | `benchmarks/workloads/literal_search/safe/literal_search.rs` | `4f6b33c3bf07dae8dc458113ab1bbfc267e2168f907ac992a08c9caea593924c` |
| literal_search | c-shared | `benchmarks/workloads/literal_search/literal_search.c` | `084c5c316bdf15ef3f0b84298be1b3ec91d2cb55b552a1ee2d1506ebf2ca2de9` |
| dir_walk | talma-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.talma` | `fd07033033fe293ed03181016cec36ba8024177bfcb3eb25f54591c1102a1ae7` |
| dir_walk | rust-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.rs` | `75bdabafc865fdb7e65a7097629cdbac68b2f87a824edb05b36ac6f0969b7db6` |
| dir_walk | c-shared | `benchmarks/workloads/dir_walk/dir_walk.c` | `ed74f71ee4537ed5aeb66c057c260832f2e708b0ab2b7ee535c658d957e2c8f2` |
| json_filter | talma-safe | `benchmarks/workloads/json_filter/safe/json_filter.talma` | `3f11078946ee6d814b4c473f74e865f710d949505ede4ab88b1501369db7e90c` |
| json_filter | rust-safe | `benchmarks/workloads/json_filter/safe/json_filter.rs` | `5d7532dfb88edd2e39e3ebdf30565bfb5d6ba989ed02cea2b1319337adc16d8d` |
| json_filter | c-shared | `benchmarks/workloads/json_filter/json_filter.c` | `eb935560503fe948a259214abd2e327c408fa60fdac69efcf13799f2fdcbaa07` |
| expr_interp | talma-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.talma` | `5923431b9a80ad30b633d4b52f76eeb4ab020be43bacb0ba78ff1b6276599a1e` |
| expr_interp | rust-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.rs` | `2b6749a50821309abeaa55d619d75e84ee7f5ee14da6f6afd2c7c5baa8cdb187` |
| expr_interp | c-shared | `benchmarks/workloads/expr_interp/expr_interp.c` | `14708439d23245dec00b1bae7433e8787000775cc38757edf3441c76d9500669` |
| sort_map | talma-safe | `benchmarks/workloads/sort_map/safe/sort_map.talma` | `d57e49a72f7735502607296d7f35b1b15ec822114072259acc17495592c8d734` |
| sort_map | rust-safe | `benchmarks/workloads/sort_map/safe/sort_map.rs` | `f0642c9ada6a25eb3ccbfd01081f9c87404451b2b633e256d393e1d3804bccff` |
| sort_map | c-shared | `benchmarks/workloads/sort_map/sort_map.c` | `8bb010d47dae978ea1b6a2733141045b084c1895afe7b8c586e38c9ded83a442` |

Safe sources are new in this tier and absent from the `tier/clang-peer` parent tree. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.810382 | 0.086861 | 0.092408 | 0.065872 | 8.77x | 12.30x | 9.33x | 8.17x | 1.26x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010865 | 0.011657 | 0.009883 | 0.009960 | 1.10x | 1.09x | 0.93x | 1.08x | 1.02x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 1.693169 | 0.053973 | 0.070753 | 0.045461 | 23.93x | 37.24x | 31.37x | 33.00x | 1.20x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 1.357227 | 0.098696 | 0.092069 | 0.090808 | 14.74x | 14.95x | 13.75x | 16.70x | 1.07x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 1.645390 | 0.350008 | 0.328269 | 0.362722 | 5.01x | 4.54x | 4.70x | 8.56x | 1.45x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.052244 | 0.053035 | 0.053471 | 1.752e-07 | 0.005998 | 0.006290 | 0.008541 | 6.183e-07 | 8.06x | 10.89x | 8.43x | 7.61x | 1.18x |
| 64000000 | 0.202123 | 0.203900 | 0.204997 | 9.773e-07 | 0.021151 | 0.022288 | 0.024793 | 1.022e-06 | 8.43x | 11.50x | 9.15x | 8.14x | 1.25x |
| 256000000 | 0.807058 | 0.810382 | 0.814768 | 4.208e-06 | 0.083174 | 0.086861 | 0.104320 | 3.688e-05 | 8.77x | 12.30x | 9.33x | 8.17x | 1.26x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001642 | 0.001651 | 0.001684 | 2.004e-10 | 0.001641 | 0.001751 | 0.002025 | 1.177e-08 | 1.06x | 1.05x | 0.94x | 1.02x | 0.98x |
| 4096 | 0.003490 | 0.003531 | 0.003679 | 3.109e-09 | 0.003565 | 0.003657 | 0.003879 | 9.378e-09 | 1.10x | 1.09x | 0.97x | 1.10x | 1.00x |
| 16384 | 0.010702 | 0.010865 | 0.011060 | 1.995e-08 | 0.011252 | 0.011657 | 0.014168 | 1.019e-06 | 1.10x | 1.09x | 0.93x | 1.08x | 1.02x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.103411 | 0.104375 | 0.115464 | 1.247e-05 | 0.004112 | 0.004310 | 0.004442 | 1.375e-08 | 20.03x | 28.83x | 24.22x | 26.76x | 1.24x |
| 400000 | 0.414202 | 0.421350 | 0.450895 | 9.950e-05 | 0.013892 | 0.014148 | 0.014466 | 3.777e-08 | 22.82x | 36.31x | 29.78x | 31.13x | 1.23x |
| 1600000 | 1.675547 | 1.693169 | 1.734795 | 3.962e-04 | 0.053373 | 0.053973 | 0.055831 | 4.858e-07 | 23.93x | 37.24x | 31.37x | 33.00x | 1.20x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.085837 | 0.086549 | 0.088705 | 6.195e-07 | 0.006517 | 0.006757 | 0.007450 | 1.118e-07 | 14.06x | 13.91x | 12.81x | 15.45x | 1.08x |
| 2000000 | 0.340254 | 0.343220 | 0.351610 | 1.699e-05 | 0.024122 | 0.025188 | 0.027294 | 7.425e-07 | 14.74x | 14.93x | 13.63x | 16.61x | 1.05x |
| 8000000 | 1.340670 | 1.357227 | 1.397545 | 3.567e-04 | 0.097320 | 0.098696 | 0.100567 | 8.222e-07 | 14.74x | 14.95x | 13.75x | 16.70x | 1.07x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.083048 | 0.084995 | 0.086777 | 1.118e-06 | 0.013381 | 0.013477 | 0.013751 | 1.434e-08 | 6.15x | 6.80x | 6.31x | 10.03x | 1.86x |
| 800000 | 0.366179 | 0.371409 | 0.381307 | 1.535e-05 | 0.055474 | 0.056727 | 0.057835 | 5.126e-07 | 6.52x | 7.04x | 6.55x | 9.75x | 1.72x |
| 3200000 | 1.600503 | 1.645390 | 2.530961 | 7.846e-02 | 0.315774 | 0.350008 | 0.405373 | 9.715e-04 | 5.01x | 4.54x | 4.70x | 8.56x | 1.45x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.052244, 0.053229, 0.053035, 0.053182, 0.053471, 0.052676, 0.053379, 0.052356, 0.052695 | 0.052244 | 0.053035 | 0.053471 | 1.752e-07 |
| literal_search | 16000000 | rust-safe | 0.006290, 0.006056, 0.008541, 0.006244, 0.006526, 0.007339, 0.006290, 0.006082, 0.005998 | 0.005998 | 0.006290 | 0.008541 | 6.183e-07 |
| literal_search | 64000000 | talma-safe | 0.203662, 0.204860, 0.203900, 0.204997, 0.202326, 0.203386, 0.202123, 0.204366, 0.204657 | 0.202123 | 0.203900 | 0.204997 | 9.773e-07 |
| literal_search | 64000000 | rust-safe | 0.022611, 0.022563, 0.022101, 0.021863, 0.024793, 0.021151, 0.022288, 0.021178, 0.022436 | 0.021151 | 0.022288 | 0.024793 | 1.022e-06 |
| literal_search | 256000000 | talma-safe | 0.814768, 0.810382, 0.810157, 0.809960, 0.813222, 0.807058, 0.811579, 0.810161, 0.810683 | 0.807058 | 0.810382 | 0.814768 | 4.208e-06 |
| literal_search | 256000000 | rust-safe | 0.083174, 0.086861, 0.104320, 0.087191, 0.087630, 0.088103, 0.085617, 0.083402, 0.084319 | 0.083174 | 0.086861 | 0.104320 | 3.688e-05 |
| dir_walk | 1024 | talma-safe | 0.001684, 0.001673, 0.001659, 0.001671, 0.001650, 0.001644, 0.001651, 0.001642, 0.001645 | 0.001642 | 0.001651 | 0.001684 | 2.004e-10 |
| dir_walk | 1024 | rust-safe | 0.001760, 0.001755, 0.001871, 0.002025, 0.001669, 0.001751, 0.001738, 0.001724, 0.001641 | 0.001641 | 0.001751 | 0.002025 | 1.177e-08 |
| dir_walk | 4096 | talma-safe | 0.003493, 0.003543, 0.003574, 0.003527, 0.003548, 0.003679, 0.003531, 0.003490, 0.003490 | 0.003490 | 0.003531 | 0.003679 | 3.109e-09 |
| dir_walk | 4096 | rust-safe | 0.003661, 0.003652, 0.003651, 0.003657, 0.003879, 0.003731, 0.003617, 0.003565, 0.003836 | 0.003565 | 0.003657 | 0.003879 | 9.378e-09 |
| dir_walk | 16384 | talma-safe | 0.010804, 0.010725, 0.011037, 0.010702, 0.010714, 0.011019, 0.010998, 0.011060, 0.010865 | 0.010702 | 0.010865 | 0.011060 | 1.995e-08 |
| dir_walk | 16384 | rust-safe | 0.014168, 0.011713, 0.011358, 0.011539, 0.011657, 0.011902, 0.011534, 0.013714, 0.011252 | 0.011252 | 0.011657 | 0.014168 | 1.019e-06 |
| json_filter | 100000 | talma-safe | 0.103494, 0.104353, 0.104375, 0.104163, 0.105346, 0.103411, 0.115464, 0.105833, 0.104876 | 0.103411 | 0.104375 | 0.115464 | 1.247e-05 |
| json_filter | 100000 | rust-safe | 0.004158, 0.004131, 0.004346, 0.004112, 0.004310, 0.004442, 0.004421, 0.004296, 0.004365 | 0.004112 | 0.004310 | 0.004442 | 1.375e-08 |
| json_filter | 400000 | talma-safe | 0.418085, 0.424275, 0.421350, 0.422483, 0.420351, 0.426890, 0.414202, 0.450895, 0.420654 | 0.414202 | 0.421350 | 0.450895 | 9.950e-05 |
| json_filter | 400000 | rust-safe | 0.014373, 0.013952, 0.014019, 0.014466, 0.014155, 0.014148, 0.014082, 0.013892, 0.014405 | 0.013892 | 0.014148 | 0.014466 | 3.777e-08 |
| json_filter | 1600000 | talma-safe | 1.688423, 1.675547, 1.710524, 1.677394, 1.684933, 1.706241, 1.693169, 1.726257, 1.734795 | 1.675547 | 1.693169 | 1.734795 | 3.962e-04 |
| json_filter | 1600000 | rust-safe | 0.053884, 0.054181, 0.054735, 0.055831, 0.053373, 0.053881, 0.054820, 0.053805, 0.053973 | 0.053373 | 0.053973 | 0.055831 | 4.858e-07 |
| expr_interp | 500000 | talma-safe | 0.086253, 0.085837, 0.087320, 0.086461, 0.087017, 0.088705, 0.086549, 0.087243, 0.086513 | 0.085837 | 0.086549 | 0.088705 | 6.195e-07 |
| expr_interp | 500000 | rust-safe | 0.007450, 0.007197, 0.006699, 0.006570, 0.007293, 0.006788, 0.006523, 0.006517, 0.006757 | 0.006517 | 0.006757 | 0.007450 | 1.118e-07 |
| expr_interp | 2000000 | talma-safe | 0.347435, 0.342783, 0.341905, 0.343220, 0.351456, 0.341708, 0.351610, 0.340254, 0.348501 | 0.340254 | 0.343220 | 0.351610 | 1.699e-05 |
| expr_interp | 2000000 | rust-safe | 0.025906, 0.024531, 0.025202, 0.025188, 0.027294, 0.024122, 0.025467, 0.024946, 0.024866 | 0.024122 | 0.025188 | 0.027294 | 7.425e-07 |
| expr_interp | 8000000 | talma-safe | 1.357227, 1.360684, 1.359095, 1.343262, 1.397545, 1.389472, 1.345229, 1.352583, 1.340670 | 1.340670 | 1.357227 | 1.397545 | 3.567e-04 |
| expr_interp | 8000000 | rust-safe | 0.098696, 0.098723, 0.098625, 0.099288, 0.100567, 0.097574, 0.099349, 0.097320, 0.098689 | 0.097320 | 0.098696 | 0.100567 | 8.222e-07 |
| sort_map | 200000 | talma-safe | 0.084822, 0.083048, 0.084995, 0.085106, 0.084658, 0.086544, 0.085058, 0.086777, 0.084254 | 0.083048 | 0.084995 | 0.086777 | 1.118e-06 |
| sort_map | 200000 | rust-safe | 0.013477, 0.013466, 0.013751, 0.013446, 0.013435, 0.013681, 0.013381, 0.013511, 0.013639 | 0.013381 | 0.013477 | 0.013751 | 1.434e-08 |
| sort_map | 800000 | talma-safe | 0.372108, 0.366179, 0.371534, 0.368088, 0.371409, 0.370514, 0.371252, 0.372416, 0.381307 | 0.366179 | 0.371409 | 0.381307 | 1.535e-05 |
| sort_map | 800000 | rust-safe | 0.057326, 0.056758, 0.056323, 0.055474, 0.057400, 0.055811, 0.056640, 0.057835, 0.056727 | 0.055474 | 0.056727 | 0.057835 | 5.126e-07 |
| sort_map | 3200000 | talma-safe | 2.530961, 1.671817, 1.653261, 1.600503, 1.620190, 1.672224, 1.637897, 1.645390, 1.637117 | 1.600503 | 1.645390 | 2.530961 | 7.846e-02 |
| sort_map | 3200000 | rust-safe | 0.315774, 0.405373, 0.377860, 0.322535, 0.398047, 0.343320, 0.350008, 0.322650, 0.360450 | 0.315774 | 0.350008 | 0.405373 | 9.715e-04 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 265764 | 252368 | 251992 | 252004 | 251996 | 251504 | 252252 |
| dir_walk | 16384 | 20536 | 20544 | 20532 | 20532 | 20532 | 20532 | 20536 |
| json_filter | 1600000 | 107232 | 108164 | 107796 | 107552 | 107860 | 107300 | 108168 |
| expr_interp | 8000000 | 501512 | 502300 | 501768 | 502000 | 501704 | 501508 | 502320 |
| sort_map | 3200000 | 26504 | 27280 | 27068 | 26764 | 26760 | 26440 | 27364 |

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

## Goal outcomes

| target | outcome | profile | workload and largest size | Talma median (s) | C-O2 gcc med (s) | C-O2 clang med (s) | peer median (s) | T/C-O2 gcc | T/C-O2 clang | T/peer | safety tax |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| T-W1 | not met | raw | literal_search, 256000000 buffer bytes | 0.098242 | 0.091433 | 0.065673 | 0.068840 (raw Rust) | 1.07x | 1.50x | 1.43x | - |
| T-W2 | not met | raw | dir_walk, 16384 generated files | 0.009946 | 0.009727 | 0.009915 | 0.011221 (raw Rust) | 1.02x | 1.00x | 0.89x | - |
| T-W3 | not met | raw | json_filter, 1600000 JSON records | 0.050974 | 0.070091 | 0.045081 | 0.044078 (raw Rust) | 0.73x | 1.13x | 1.16x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 8-instruction groups | 0.087167 | 0.090712 | 0.091112 | 0.092255 (raw Rust) | 0.96x | 0.96x | 0.94x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 i64 elements | 0.238338 | 0.265486 | 0.252190 | 0.168336 (raw Rust) | 0.90x | 0.95x | 1.42x | - |
| S-W1 | not met | safe | literal_search, 256000000 buffer bytes | 1.288644 | 0.091433 | 0.065673 | 0.088246 (safe Rust) | 14.09x | 19.62x | 14.60x | Safe Talma/raw Talma 13.12x; Safe Rust/raw Rust 1.28x |
| S-W2 | not met | safe | dir_walk, 16384 generated files | 0.011125 | 0.009727 | 0.009915 | 0.011286 (safe Rust) | 1.14x | 1.12x | 0.99x | Safe Talma/raw Talma 1.12x; Safe Rust/raw Rust 1.01x |
| S-W3 | not met | safe | json_filter, 1600000 JSON records | 2.881428 | 0.070091 | 0.045081 | 0.054499 (safe Rust) | 41.11x | 63.92x | 52.87x | Safe Talma/raw Talma 56.53x; Safe Rust/raw Rust 1.24x |
| S-W4 | not met | safe | expr_interp, 8000000 8-instruction groups | 2.101238 | 0.090712 | 0.091112 | 0.098771 (safe Rust) | 23.16x | 23.06x | 21.27x | Safe Talma/raw Talma 24.11x; Safe Rust/raw Rust 1.07x |
| S-W5 | not met | safe | sort_map, 3200000 i64 elements | 2.838587 | 0.265486 | 0.252190 | 0.262864 (safe Rust) | 10.69x | 11.26x | 10.80x | Safe Talma/raw Talma 11.91x; Safe Rust/raw Rust 1.56x |

No target is marked `met`. Raw labels `T-W1`..`T-W5` follow the three-way rule:
`beat both` when the raw Talma median is strictly below both C toolchain medians
(`gcc -O2` and `clang -O2`) and the raw Rust median; `semi-met` when it is strictly
below both C toolchain medians but not below raw Rust; `not met` otherwise. Safe
labels `S-W1`..`S-W5` use the same rule with the safe Talma median against `gcc -O2`,
`clang -O2`, and safe Rust medians. Both profiles use the same deterministic inputs
and byte-identical outputs. The raw profile is the compiler diagnostic: raw unchecked
kernels (C `gcc -O2` and `clang -O2`, raw Rust `rustc -O`, raw Talma) with generation
included in timing. The safe profile is the product target: safe idiomatic Talma
using public stdlib/collections APIs and safe idiomatic Rust with
`#![forbid(unsafe_code)]`, with C peers unchanged; safety tax is recorded as
safe/raw median ratios. The peer contract is falsified by a recorded source audit
finding an `unsafe`/raw-pointer/allocator kernel, a hidden slice-compare shortcut,
or an algorithm/output difference.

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

The fresh `safe-peers` quiet-host parent-mode session re-measured both profiles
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
