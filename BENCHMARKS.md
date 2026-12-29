# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1600373 bytes, sha256 `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.208859 s (min 0.206252 s, max 0.210990 s, population variance 2.063e-06), peak RSS 133868 KiB, interposer malloc/free/live/requested bytes 2949716/36750/2912966/105053208. Scaling medians: single-file single M=250=0.005427 s, single M=500=0.011935 s, single M=1000=0.032390 s; modules modules K=10 per=25=0.005154 s, modules K=20 per=25=0.010329 s, modules K=40 per=25=0.025860 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.208859 |
| self-compile peak RSS (KiB) | 133868 |
| self-compile malloc count | 2949716 |
| self-compile free count | 36750 |
| self-compile live count | 2912966 |
| self-compile requested bytes | 105053208 |
| single M=250 median (s) | 0.005427 |
| single M=500 median (s) | 0.011935 |
| single M=1000 median (s) | 0.032390 |
| modules K=10 per=25 median (s) | 0.005154 |
| modules K=20 per=25 median (s) | 0.010329 |
| modules K=40 per=25 median (s) | 0.025860 |
| seed | `current/frozen.clif` (1600373 bytes, sha256 `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3`) |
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
| parent assembler | `/tmp/h2-digit-parent/parent/assembler/target/release/talma_assembler` |
| seed path | `current/frozen.clif` |
| seed size | 1600373 bytes |
| seed sha256 | `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.41 0.17 0.23 1/4585 1028 |
| cpu frequency | 3087.436 MHz |
| empty-process floor | 0.000875 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/h2-digit-parent/parent/current/frozen.clif` |
| parent source | /tmp/h2-digit-parent/parent/current/src/compiler.talma |
| parent lib | /tmp/h2-digit-parent/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-0g5bzpa5/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3616162027 | 3616162027 | 0 | +0.0000% | `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3` | `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3` |
| single M=250 | 86481544 | 86481544 | 0 | +0.0000% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 243879871 | 243879871 | 0 | +0.0000% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 796850489 | 796850489 | 0 | +0.0000% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 79896200 | 79896200 | 0 | +0.0000% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 183458182 | 183458182 | 0 | +0.0000% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 526529731 | 526529731 | 0 | +0.0000% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.206252 | 0.208859 | 0.210990 | 2.063e-06 | 1600373 | `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 133868 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2949716 free=36750 live=2912966 requested_bytes=105053208`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 133868 |
| malloc count | 2949716 |
| free count | 36750 |
| live count | 2912966 |
| requested bytes | 105053208 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005168 | 0.005427 | 0.005799 | 3.646e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011777 | 0.011935 | 0.012730 | 1.132e-07 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.20x |
| single M=1000 | 1000 | 0.031091 | 0.032390 | 0.033696 | 7.764e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.71x |

Step median ratios: single M=250->single M=500: 2.20x; single M=500->single M=1000: 2.71x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005101 | 0.005154 | 0.005470 | 1.142e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010062 | 0.010329 | 0.010929 | 9.250e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.00x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.025104 | 0.025860 | 0.026889 | 2.914e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.50x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.00x; modules K=20 per=25->modules K=40 per=25: 2.50x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1600373 bytes, sha256 `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3`).
Controlled-input self-compile: parent compiler built from `/tmp/h2-digit-parent/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000928, 0.000900, 0.000897, 0.000884, 0.000879, 0.000877, 0.000889, 0.000875, 0.000886 | 0.000875 | 0.000886 | 0.000928 | 2.398e-10 |
| self-compile | child | 0.208512, 0.210990, 0.209893, 0.209298, 0.207087, 0.208859, 0.206932, 0.206252, 0.208900 | 0.206252 | 0.208859 | 0.210990 | 2.063e-06 |
| self-compile | parent | 0.205310, 0.205581, 0.205373, 0.204405, 0.206924, 0.206013, 0.207545, 0.206377, 0.209215 | 0.204405 | 0.206013 | 0.209215 | 1.830e-06 |
| controlled-input self-compile | child | 0.208512, 0.210990, 0.209893, 0.209298, 0.207087, 0.208859, 0.206932, 0.206252, 0.208900 | 0.206252 | 0.208859 | 0.210990 | 2.063e-06 |
| controlled-input self-compile | parent | 0.206400, 0.210750, 0.211230, 0.210121, 0.209985, 0.210944, 0.209466, 0.206669, 0.209786 | 0.206400 | 0.209985 | 0.211230 | 2.774e-06 |
| single M=250 | child | 0.005799, 0.005624, 0.005313, 0.005400, 0.005427, 0.005348, 0.005634, 0.005654, 0.005168 | 0.005168 | 0.005427 | 0.005799 | 3.646e-08 |
| single M=250 | parent | 0.005226, 0.005241, 0.005524, 0.005243, 0.005359, 0.005891, 0.005465, 0.005086, 0.005530 | 0.005086 | 0.005359 | 0.005891 | 5.088e-08 |
| single M=500 | child | 0.011777, 0.011839, 0.011975, 0.011853, 0.012014, 0.012626, 0.012730, 0.011829, 0.011935 | 0.011777 | 0.011935 | 0.012730 | 1.132e-07 |
| single M=500 | parent | 0.012148, 0.012679, 0.011920, 0.011907, 0.012070, 0.012065, 0.012480, 0.012335, 0.012481 | 0.011907 | 0.012148 | 0.012679 | 6.645e-08 |
| single M=1000 | child | 0.031270, 0.032149, 0.031375, 0.032390, 0.033482, 0.033696, 0.032755, 0.032459, 0.031091 | 0.031091 | 0.032390 | 0.033696 | 7.764e-07 |
| single M=1000 | parent | 0.033561, 0.033742, 0.034279, 0.032172, 0.031623, 0.033722, 0.032748, 0.031594, 0.032209 | 0.031594 | 0.032748 | 0.034279 | 8.964e-07 |
| modules K=10 per=25 | child | 0.005104, 0.005101, 0.005116, 0.005198, 0.005151, 0.005201, 0.005159, 0.005154, 0.005470 | 0.005101 | 0.005154 | 0.005470 | 1.142e-08 |
| modules K=10 per=25 | parent | 0.005175, 0.005516, 0.005304, 0.005387, 0.005275, 0.005171, 0.005358, 0.005329, 0.005353 | 0.005171 | 0.005329 | 0.005516 | 1.011e-08 |
| modules K=20 per=25 | child | 0.010123, 0.010062, 0.010584, 0.010825, 0.010929, 0.010146, 0.010154, 0.010534, 0.010329 | 0.010062 | 0.010329 | 0.010929 | 9.250e-08 |
| modules K=20 per=25 | parent | 0.010272, 0.010843, 0.010694, 0.011191, 0.010546, 0.010048, 0.010747, 0.010475, 0.010144 | 0.010048 | 0.010546 | 0.011191 | 1.173e-07 |
| modules K=40 per=25 | child | 0.025516, 0.026062, 0.026889, 0.025608, 0.025203, 0.025104, 0.025873, 0.026444, 0.025860 | 0.025104 | 0.025860 | 0.026889 | 2.914e-07 |
| modules K=40 per=25 | parent | 0.025574, 0.025205, 0.025061, 0.025220, 0.024263, 0.025506, 0.026221, 0.025100, 0.024431 | 0.024263 | 0.025205 | 0.026221 | 3.077e-07 |

## Parent-versus-child delta

Parent seed `/tmp/h2-digit-parent/parent/current/frozen.clif` (1594736 bytes, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`), parent source `/tmp/h2-digit-parent/parent/current/src/compiler.talma`, parent lib `/tmp/h2-digit-parent/parent/current/lib`, and parent assembler `/tmp/h2-digit-parent/parent/assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.206013 | 0.208859 | 0.002846 | +1.38% |
| controlled-input self-compile median wall time (s) | 0.209985 | 0.208859 | -0.001126 | -0.54% |
| self-compile peak RSS (KiB) | 133444 | 133868 | 424 | +0.32% |
| own-source compiler source bytes | 804100 | 806266 | 2166 | +0.27% |
| own-source CLIF bytes | 1594736 | 1600373 | 5637 | +0.35% |
| compiler .text bytes | 335943 | 336799 | 856 | +0.25% |
| self-compile malloc | 2939398 | 2949716 | 10318 | +0.35% |
| self-compile free | 36646 | 36750 | 104 | +0.28% |
| self-compile live | 2902752 | 2912966 | 10214 | +0.35% |
| self-compile requested_bytes | 104734440 | 105053208 | 318768 | +0.30% |
| single M=250 median (s) | 0.005359 | 0.005427 | 0.000068 | +1.27% |
| single M=500 median (s) | 0.012148 | 0.011935 | -0.000213 | -1.75% |
| single M=1000 median (s) | 0.032748 | 0.032390 | -0.000358 | -1.09% |
| modules K=10 per=25 median (s) | 0.005329 | 0.005154 | -0.000175 | -3.28% |
| modules K=20 per=25 median (s) | 0.010546 | 0.010329 | -0.000217 | -2.06% |
| modules K=40 per=25 median (s) | 0.025205 | 0.025860 | 0.000655 | +2.60% |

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

| workload | largest size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.095417 | 0.223598 | 0.090987 | 0.197854 | 0.43x | 1.05x | 0.48x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.009717 | 0.009800 | 0.009555 | 0.011186 | 0.99x | 1.02x | 0.87x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.073261 | 0.241085 | 0.070984 | 0.050591 | 0.30x | 1.03x | 1.45x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.087282 | 0.165615 | 0.089395 | 0.098413 | 0.53x | 0.98x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.176862 | 0.392372 | 0.255133 | 0.259217 | 0.45x | 0.69x | 0.68x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1600373 bytes, sha256 `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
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
| instrument floor | 0.000881 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/h2-digit-parent/parent/current/frozen.clif` (1594736 bytes, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`) |
| parent assembler | `/tmp/h2-digit-parent/parent/assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/h2-digit-parent/parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent workload root | `/tmp/h2-digit-parent/parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/h2-digit-parent/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/h2-digit-parent/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/h2-digit-parent/parent/benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| expr_interp | parent | `/tmp/h2-digit-parent/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/h2-digit-parent/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006517 | 0.006738 | 0.007177 | 3.761e-08 | 0.014891 | 0.015328 | 0.015536 | 4.414e-08 | 0.006410 | 0.006618 | 0.007382 | 8.896e-08 | 0.013237 | 0.013531 | 0.013908 | 4.419e-08 | 0.44x | 1.02x | 0.50x |
| 64000000 | 0.023243 | 0.023822 | 0.025275 | 4.360e-07 | 0.055644 | 0.055892 | 0.058085 | 8.518e-07 | 0.022737 | 0.023245 | 0.024504 | 4.411e-07 | 0.049789 | 0.050208 | 0.050870 | 1.091e-07 | 0.43x | 1.02x | 0.47x |
| 256000000 | 0.092987 | 0.095417 | 0.099615 | 3.254e-06 | 0.221089 | 0.223598 | 0.233074 | 1.776e-05 | 0.090251 | 0.090987 | 0.091322 | 7.575e-08 | 0.196141 | 0.197854 | 0.199025 | 5.492e-07 | 0.43x | 1.05x | 0.48x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001526 | 0.001618 | 0.001907 | 1.909e-08 | 0.001458 | 0.001533 | 0.001933 | 1.698e-08 | 0.001504 | 0.001521 | 0.001632 | 1.328e-09 | 0.001684 | 0.001706 | 0.001784 | 1.209e-09 | 1.06x | 1.06x | 0.95x |
| 4096 | 0.003147 | 0.003235 | 0.003769 | 4.720e-08 | 0.003115 | 0.003168 | 0.003307 | 3.296e-09 | 0.003122 | 0.003141 | 0.003175 | 2.433e-10 | 0.003585 | 0.003641 | 0.003716 | 2.239e-09 | 1.02x | 1.03x | 0.89x |
| 16384 | 0.009613 | 0.009717 | 0.011853 | 4.688e-07 | 0.009615 | 0.009800 | 0.010223 | 3.527e-08 | 0.009420 | 0.009555 | 0.009676 | 5.552e-09 | 0.010951 | 0.011186 | 0.011567 | 3.809e-08 | 0.99x | 1.02x | 0.87x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.005216 | 0.005347 | 0.005603 | 1.378e-08 | 0.015638 | 0.015859 | 0.016178 | 3.269e-08 | 0.004864 | 0.005061 | 0.005459 | 3.499e-08 | 0.003827 | 0.003855 | 0.003917 | 8.652e-10 | 0.34x | 1.06x | 1.39x |
| 400000 | 0.018463 | 0.019022 | 0.019360 | 1.020e-07 | 0.060078 | 0.060424 | 0.061647 | 3.056e-07 | 0.017781 | 0.018085 | 0.018376 | 3.775e-08 | 0.012746 | 0.013142 | 0.013928 | 9.984e-08 | 0.31x | 1.05x | 1.45x |
| 1600000 | 0.073005 | 0.073261 | 0.074193 | 1.091e-07 | 0.238972 | 0.241085 | 0.243167 | 1.344e-06 | 0.069547 | 0.070984 | 0.071716 | 7.172e-07 | 0.049733 | 0.050591 | 0.051191 | 2.198e-07 | 0.30x | 1.03x | 1.45x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005715 | 0.006046 | 0.007370 | 2.352e-07 | 0.010784 | 0.011316 | 0.011431 | 4.967e-08 | 0.005803 | 0.006000 | 0.007537 | 4.003e-07 | 0.006400 | 0.006765 | 0.008080 | 3.140e-07 | 0.53x | 1.01x | 0.89x |
| 2000000 | 0.020592 | 0.022186 | 0.023027 | 6.589e-07 | 0.041314 | 0.042049 | 0.042719 | 2.096e-07 | 0.021725 | 0.022402 | 0.023620 | 2.921e-07 | 0.023697 | 0.024813 | 0.026729 | 8.076e-07 | 0.53x | 0.99x | 0.89x |
| 8000000 | 0.085413 | 0.087282 | 0.088203 | 8.188e-07 | 0.165426 | 0.165615 | 0.166456 | 1.727e-07 | 0.087554 | 0.089395 | 0.092072 | 2.223e-06 | 0.096581 | 0.098413 | 0.100708 | 1.123e-06 | 0.53x | 0.98x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008064 | 0.008264 | 0.009070 | 9.844e-08 | 0.019641 | 0.020433 | 0.020559 | 6.759e-08 | 0.013252 | 0.013381 | 0.013505 | 6.833e-09 | 0.013190 | 0.013423 | 0.013710 | 2.663e-08 | 0.40x | 0.62x | 0.62x |
| 800000 | 0.034875 | 0.035236 | 0.038665 | 2.181e-06 | 0.085842 | 0.086485 | 0.090199 | 3.163e-06 | 0.055712 | 0.057055 | 0.057849 | 6.257e-07 | 0.054719 | 0.055089 | 0.056937 | 6.801e-07 | 0.41x | 0.62x | 0.64x |
| 3200000 | 0.176131 | 0.176862 | 0.179426 | 7.644e-07 | 0.391294 | 0.392372 | 0.405071 | 3.796e-05 | 0.250440 | 0.255133 | 0.263151 | 1.992e-05 | 0.254630 | 0.259217 | 0.263548 | 1.276e-05 | 0.45x | 0.69x | 0.68x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000907, 0.000899, 0.001047, 0.000936, 0.000889, 0.000881, 0.000883, 0.000887, 0.000882 | 0.000881 | 0.000889 | 0.001047 | 2.539e-09 |
| literal_search | 16000000 | talma | 0.006674, 0.007177, 0.006517, 0.006699, 0.006999, 0.006979, 0.006734, 0.006931, 0.006738 | 0.006517 | 0.006738 | 0.007177 | 3.761e-08 |
| literal_search | 16000000 | talma-parent | 0.007037, 0.007155, 0.006681, 0.006535, 0.006659, 0.006874, 0.006892, 0.007006, 0.007442 | 0.006535 | 0.006892 | 0.007442 | 6.946e-08 |
| literal_search | 16000000 | c0 | 0.015375, 0.014891, 0.015362, 0.014990, 0.015536, 0.015007, 0.015413, 0.015328, 0.015257 | 0.014891 | 0.015328 | 0.015536 | 4.414e-08 |
| literal_search | 16000000 | c2 | 0.006467, 0.006618, 0.007113, 0.006784, 0.006580, 0.006410, 0.006773, 0.006589, 0.007382 | 0.006410 | 0.006618 | 0.007382 | 8.896e-08 |
| literal_search | 16000000 | rust | 0.013681, 0.013908, 0.013793, 0.013531, 0.013604, 0.013418, 0.013288, 0.013237, 0.013472 | 0.013237 | 0.013531 | 0.013908 | 4.419e-08 |
| literal_search | 64000000 | talma | 0.023931, 0.024443, 0.023358, 0.025275, 0.023822, 0.023243, 0.024779, 0.023476, 0.023552 | 0.023243 | 0.023822 | 0.025275 | 4.360e-07 |
| literal_search | 64000000 | talma-parent | 0.025586, 0.023964, 0.025312, 0.025038, 0.024025, 0.026734, 0.025284, 0.025459, 0.025495 | 0.023964 | 0.025312 | 0.026734 | 6.233e-07 |
| literal_search | 64000000 | c0 | 0.057321, 0.055806, 0.057639, 0.055644, 0.058085, 0.055892, 0.055821, 0.057378, 0.055823 | 0.055644 | 0.055892 | 0.058085 | 8.518e-07 |
| literal_search | 64000000 | c2 | 0.022751, 0.024251, 0.023245, 0.023067, 0.022977, 0.024101, 0.024112, 0.022737, 0.024504 | 0.022737 | 0.023245 | 0.024504 | 4.411e-07 |
| literal_search | 64000000 | rust | 0.050870, 0.050040, 0.050148, 0.050206, 0.050408, 0.050403, 0.049789, 0.050208, 0.050819 | 0.049789 | 0.050208 | 0.050870 | 1.091e-07 |
| literal_search | 256000000 | talma | 0.096440, 0.099615, 0.095272, 0.096477, 0.095417, 0.094948, 0.098098, 0.092987, 0.095379 | 0.092987 | 0.095417 | 0.099615 | 3.254e-06 |
| literal_search | 256000000 | talma-parent | 0.096924, 0.094732, 0.094066, 0.094679, 0.095122, 0.095386, 0.097090, 0.097139, 0.097204 | 0.094066 | 0.095386 | 0.097204 | 1.414e-06 |
| literal_search | 256000000 | c0 | 0.222782, 0.228731, 0.221848, 0.223598, 0.233074, 0.221089, 0.230362, 0.228552, 0.221529 | 0.221089 | 0.223598 | 0.233074 | 1.776e-05 |
| literal_search | 256000000 | c2 | 0.091322, 0.091098, 0.090251, 0.090979, 0.090889, 0.090987, 0.091018, 0.090987, 0.091097 | 0.090251 | 0.090987 | 0.091322 | 7.575e-08 |
| literal_search | 256000000 | rust | 0.197960, 0.196141, 0.197854, 0.199025, 0.197214, 0.197892, 0.197466, 0.197569, 0.198267 | 0.196141 | 0.197854 | 0.199025 | 5.492e-07 |
| dir_walk | 1024 | talma | 0.001858, 0.001822, 0.001618, 0.001907, 0.001526, 0.001620, 0.001568, 0.001562, 0.001574 | 0.001526 | 0.001618 | 0.001907 | 1.909e-08 |
| dir_walk | 1024 | talma-parent | 0.001536, 0.001563, 0.001532, 0.001605, 0.001533, 0.001543, 0.001731, 0.001654, 0.001636 | 0.001532 | 0.001563 | 0.001731 | 4.303e-09 |
| dir_walk | 1024 | c0 | 0.001570, 0.001585, 0.001546, 0.001521, 0.001527, 0.001520, 0.001933, 0.001458, 0.001533 | 0.001458 | 0.001533 | 0.001933 | 1.698e-08 |
| dir_walk | 1024 | c2 | 0.001530, 0.001518, 0.001521, 0.001518, 0.001512, 0.001632, 0.001550, 0.001530, 0.001504 | 0.001504 | 0.001521 | 0.001632 | 1.328e-09 |
| dir_walk | 1024 | rust | 0.001774, 0.001784, 0.001731, 0.001698, 0.001699, 0.001709, 0.001684, 0.001685, 0.001706 | 0.001684 | 0.001706 | 0.001784 | 1.209e-09 |
| dir_walk | 4096 | talma | 0.003669, 0.003235, 0.003335, 0.003769, 0.003252, 0.003207, 0.003171, 0.003162, 0.003147 | 0.003147 | 0.003235 | 0.003769 | 4.720e-08 |
| dir_walk | 4096 | talma-parent | 0.003144, 0.003238, 0.003222, 0.003155, 0.003281, 0.003217, 0.003162, 0.003095, 0.003058 | 0.003058 | 0.003162 | 0.003281 | 4.533e-09 |
| dir_walk | 4096 | c0 | 0.003187, 0.003307, 0.003115, 0.003225, 0.003170, 0.003124, 0.003168, 0.003150, 0.003123 | 0.003115 | 0.003168 | 0.003307 | 3.296e-09 |
| dir_walk | 4096 | c2 | 0.003149, 0.003139, 0.003123, 0.003149, 0.003122, 0.003141, 0.003175, 0.003135, 0.003156 | 0.003122 | 0.003141 | 0.003175 | 2.433e-10 |
| dir_walk | 4096 | rust | 0.003601, 0.003694, 0.003695, 0.003716, 0.003687, 0.003592, 0.003641, 0.003630, 0.003585 | 0.003585 | 0.003641 | 0.003716 | 2.239e-09 |
| dir_walk | 16384 | talma | 0.010536, 0.010130, 0.009613, 0.009717, 0.011853, 0.009699, 0.010026, 0.009683, 0.009619 | 0.009613 | 0.009717 | 0.011853 | 4.688e-07 |
| dir_walk | 16384 | talma-parent | 0.009728, 0.009678, 0.010239, 0.009779, 0.009672, 0.009637, 0.009645, 0.009844, 0.009842 | 0.009637 | 0.009728 | 0.010239 | 3.132e-08 |
| dir_walk | 16384 | c0 | 0.009844, 0.009678, 0.009701, 0.009903, 0.009991, 0.009616, 0.010223, 0.009615, 0.009800 | 0.009615 | 0.009800 | 0.010223 | 3.527e-08 |
| dir_walk | 16384 | c2 | 0.009543, 0.009676, 0.009420, 0.009492, 0.009569, 0.009555, 0.009610, 0.009506, 0.009641 | 0.009420 | 0.009555 | 0.009676 | 5.552e-09 |
| dir_walk | 16384 | rust | 0.011561, 0.011122, 0.011106, 0.010951, 0.011186, 0.011287, 0.011567, 0.011130, 0.011223 | 0.010951 | 0.011186 | 0.011567 | 3.809e-08 |
| json_filter | 100000 | talma | 0.005373, 0.005298, 0.005516, 0.005408, 0.005321, 0.005247, 0.005603, 0.005347, 0.005216 | 0.005216 | 0.005347 | 0.005603 | 1.378e-08 |
| json_filter | 100000 | talma-parent | 0.005362, 0.005405, 0.005302, 0.005234, 0.005380, 0.005377, 0.005437, 0.005262, 0.005482 | 0.005234 | 0.005377 | 0.005482 | 5.819e-09 |
| json_filter | 100000 | c0 | 0.015921, 0.015812, 0.016178, 0.015638, 0.016116, 0.015859, 0.016010, 0.015745, 0.015658 | 0.015638 | 0.015859 | 0.016178 | 3.269e-08 |
| json_filter | 100000 | c2 | 0.005048, 0.005061, 0.005143, 0.005368, 0.005209, 0.005459, 0.004864, 0.004982, 0.004928 | 0.004864 | 0.005061 | 0.005459 | 3.499e-08 |
| json_filter | 100000 | rust | 0.003835, 0.003917, 0.003868, 0.003860, 0.003851, 0.003827, 0.003833, 0.003904, 0.003855 | 0.003827 | 0.003855 | 0.003917 | 8.652e-10 |
| json_filter | 400000 | talma | 0.018463, 0.019201, 0.019315, 0.018719, 0.018791, 0.019022, 0.019179, 0.018525, 0.019360 | 0.018463 | 0.019022 | 0.019360 | 1.020e-07 |
| json_filter | 400000 | talma-parent | 0.018892, 0.018598, 0.019044, 0.019389, 0.018596, 0.018630, 0.018821, 0.019262, 0.018174 | 0.018174 | 0.018821 | 0.019389 | 1.253e-07 |
| json_filter | 400000 | c0 | 0.060644, 0.061647, 0.060304, 0.060078, 0.060190, 0.060391, 0.061340, 0.060424, 0.061383 | 0.060078 | 0.060424 | 0.061647 | 3.056e-07 |
| json_filter | 400000 | c2 | 0.017781, 0.018085, 0.018058, 0.018376, 0.018026, 0.018270, 0.017819, 0.018317, 0.018090 | 0.017781 | 0.018085 | 0.018376 | 3.775e-08 |
| json_filter | 400000 | rust | 0.012922, 0.013181, 0.013325, 0.013225, 0.013142, 0.013928, 0.013017, 0.012746, 0.012992 | 0.012746 | 0.013142 | 0.013928 | 9.984e-08 |
| json_filter | 1600000 | talma | 0.073261, 0.073446, 0.073005, 0.073493, 0.073406, 0.073244, 0.074193, 0.073184, 0.073075 | 0.073005 | 0.073261 | 0.074193 | 1.091e-07 |
| json_filter | 1600000 | talma-parent | 0.074295, 0.072756, 0.073227, 0.073314, 0.075306, 0.073524, 0.073612, 0.073793, 0.074432 | 0.072756 | 0.073612 | 0.075306 | 5.198e-07 |
| json_filter | 1600000 | c0 | 0.240373, 0.239631, 0.241146, 0.241085, 0.241499, 0.238972, 0.241862, 0.241071, 0.243167 | 0.238972 | 0.241085 | 0.243167 | 1.344e-06 |
| json_filter | 1600000 | c2 | 0.071443, 0.070984, 0.069626, 0.071489, 0.070330, 0.069547, 0.069667, 0.071394, 0.071716 | 0.069547 | 0.070984 | 0.071716 | 7.172e-07 |
| json_filter | 1600000 | rust | 0.050234, 0.050732, 0.050806, 0.050186, 0.051191, 0.049733, 0.049998, 0.051079, 0.050591 | 0.049733 | 0.050591 | 0.051191 | 2.198e-07 |
| expr_interp | 500000 | talma | 0.006125, 0.007370, 0.006294, 0.005896, 0.005735, 0.005715, 0.005725, 0.006046, 0.006121 | 0.005715 | 0.006046 | 0.007370 | 2.352e-07 |
| expr_interp | 500000 | talma-parent | 0.006075, 0.006321, 0.006682, 0.006163, 0.005986, 0.005706, 0.005695, 0.005703, 0.006585 | 0.005695 | 0.006075 | 0.006682 | 1.241e-07 |
| expr_interp | 500000 | c0 | 0.010947, 0.011357, 0.011339, 0.010784, 0.011316, 0.011431, 0.011316, 0.011129, 0.010901 | 0.010784 | 0.011316 | 0.011431 | 4.967e-08 |
| expr_interp | 500000 | c2 | 0.005803, 0.005804, 0.006396, 0.007537, 0.006000, 0.005824, 0.005821, 0.006404, 0.007309 | 0.005803 | 0.006000 | 0.007537 | 4.003e-07 |
| expr_interp | 500000 | rust | 0.006400, 0.006424, 0.006500, 0.008080, 0.007731, 0.006720, 0.007066, 0.007216, 0.006765 | 0.006400 | 0.006765 | 0.008080 | 3.140e-07 |
| expr_interp | 2000000 | talma | 0.023027, 0.021929, 0.022487, 0.021171, 0.022881, 0.020592, 0.022186, 0.022445, 0.021019 | 0.020592 | 0.022186 | 0.023027 | 6.589e-07 |
| expr_interp | 2000000 | talma-parent | 0.021531, 0.022379, 0.021795, 0.020856, 0.021925, 0.022132, 0.022750, 0.021436, 0.020988 | 0.020856 | 0.021795 | 0.022750 | 3.445e-07 |
| expr_interp | 2000000 | c0 | 0.042638, 0.041314, 0.042719, 0.041390, 0.042372, 0.042083, 0.041940, 0.042049, 0.042048 | 0.041314 | 0.042049 | 0.042719 | 2.096e-07 |
| expr_interp | 2000000 | c2 | 0.022465, 0.023620, 0.022292, 0.022402, 0.023097, 0.022396, 0.021725, 0.022301, 0.023141 | 0.021725 | 0.022402 | 0.023620 | 2.921e-07 |
| expr_interp | 2000000 | rust | 0.024494, 0.024813, 0.025917, 0.026729, 0.024861, 0.024222, 0.024134, 0.025373, 0.023697 | 0.023697 | 0.024813 | 0.026729 | 8.076e-07 |
| expr_interp | 8000000 | talma | 0.088087, 0.086736, 0.088126, 0.086315, 0.087282, 0.087146, 0.088203, 0.085413, 0.087934 | 0.085413 | 0.087282 | 0.088203 | 8.188e-07 |
| expr_interp | 8000000 | talma-parent | 0.087957, 0.091245, 0.086423, 0.087231, 0.087170, 0.087319, 0.087386, 0.087932, 0.086618 | 0.086423 | 0.087319 | 0.091245 | 1.804e-06 |
| expr_interp | 8000000 | c0 | 0.165536, 0.165615, 0.165550, 0.165447, 0.166425, 0.166456, 0.165955, 0.166361, 0.165426 | 0.165426 | 0.165615 | 0.166456 | 1.727e-07 |
| expr_interp | 8000000 | c2 | 0.090636, 0.087554, 0.089395, 0.088750, 0.089264, 0.091097, 0.092072, 0.091160, 0.087789 | 0.087554 | 0.089395 | 0.092072 | 2.223e-06 |
| expr_interp | 8000000 | rust | 0.098413, 0.098319, 0.099159, 0.097877, 0.098490, 0.097624, 0.100708, 0.098432, 0.096581 | 0.096581 | 0.098413 | 0.100708 | 1.123e-06 |
| sort_map | 200000 | talma | 0.008264, 0.008200, 0.008306, 0.008398, 0.009070, 0.008184, 0.008834, 0.008252, 0.008064 | 0.008064 | 0.008264 | 0.009070 | 9.844e-08 |
| sort_map | 200000 | talma-parent | 0.008244, 0.008149, 0.008079, 0.008955, 0.009194, 0.009151, 0.008172, 0.009111, 0.009332 | 0.008079 | 0.008955 | 0.009332 | 2.507e-07 |
| sort_map | 200000 | c0 | 0.020508, 0.020477, 0.020376, 0.020559, 0.019641, 0.020280, 0.020361, 0.020433, 0.020444 | 0.019641 | 0.020433 | 0.020559 | 6.759e-08 |
| sort_map | 200000 | c2 | 0.013487, 0.013505, 0.013494, 0.013311, 0.013252, 0.013362, 0.013381, 0.013394, 0.013346 | 0.013252 | 0.013381 | 0.013505 | 6.833e-09 |
| sort_map | 200000 | rust | 0.013190, 0.013423, 0.013533, 0.013710, 0.013573, 0.013340, 0.013564, 0.013283, 0.013272 | 0.013190 | 0.013423 | 0.013710 | 2.663e-08 |
| sort_map | 800000 | talma | 0.038587, 0.037440, 0.035190, 0.038665, 0.035195, 0.035236, 0.034875, 0.035120, 0.035542 | 0.034875 | 0.035236 | 0.038665 | 2.181e-06 |
| sort_map | 800000 | talma-parent | 0.034870, 0.035068, 0.034987, 0.035024, 0.034957, 0.034992, 0.035019, 0.035118, 0.034932 | 0.034870 | 0.034992 | 0.035118 | 4.774e-09 |
| sort_map | 800000 | c0 | 0.086141, 0.085842, 0.085860, 0.086485, 0.088959, 0.085986, 0.089894, 0.089184, 0.090199 | 0.085842 | 0.086485 | 0.090199 | 3.163e-06 |
| sort_map | 800000 | c2 | 0.057341, 0.055721, 0.057849, 0.055975, 0.057055, 0.055712, 0.057146, 0.056148, 0.057604 | 0.055712 | 0.057055 | 0.057849 | 6.257e-07 |
| sort_map | 800000 | rust | 0.055021, 0.055347, 0.054719, 0.054970, 0.055050, 0.055089, 0.056923, 0.056269, 0.056937 | 0.054719 | 0.055089 | 0.056937 | 6.801e-07 |
| sort_map | 3200000 | talma | 0.176862, 0.176840, 0.176592, 0.177221, 0.176131, 0.179426, 0.177059, 0.176943, 0.176772 | 0.176131 | 0.176862 | 0.179426 | 7.644e-07 |
| sort_map | 3200000 | talma-parent | 0.176065, 0.196194, 0.195682, 0.197808, 0.197577, 0.195195, 0.176642, 0.176719, 0.196662 | 0.176065 | 0.195682 | 0.197808 | 8.991e-05 |
| sort_map | 3200000 | c0 | 0.405071, 0.391641, 0.391294, 0.402292, 0.391522, 0.392372, 0.403798, 0.404695, 0.391474 | 0.391294 | 0.392372 | 0.405071 | 3.796e-05 |
| sort_map | 3200000 | c2 | 0.255133, 0.256120, 0.250925, 0.263151, 0.262677, 0.252204, 0.252262, 0.256405, 0.250440 | 0.250440 | 0.255133 | 0.263151 | 1.992e-05 |
| sort_map | 3200000 | rust | 0.261654, 0.255346, 0.259217, 0.254770, 0.257436, 0.254630, 0.262933, 0.263379, 0.263548 | 0.254630 | 0.259217 | 0.263548 | 1.276e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.006892 | 0.006738 | -0.000154 | -2.23% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025312 | 0.023822 | -0.001490 | -5.89% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.095386 | 0.095417 | 0.000031 | +0.03% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001563 | 0.001618 | 0.000055 | +3.52% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003162 | 0.003235 | 0.000073 | +2.31% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009728 | 0.009717 | -0.000011 | -0.11% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.005377 | 0.005347 | -0.000030 | -0.56% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.018821 | 0.019022 | 0.000201 | +1.07% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.073612 | 0.073261 | -0.000351 | -0.48% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006075 | 0.006046 | -0.000029 | -0.48% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.021795 | 0.022186 | 0.000391 | +1.79% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087319 | 0.087282 | -0.000037 | -0.04% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008955 | 0.008264 | -0.000691 | -7.72% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.034992 | 0.035236 | 0.000244 | +0.70% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.195682 | 0.176862 | -0.018820 | -9.62% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.54x; 64000000->256000000: 4.01x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.00x; 4096->16384: 3.00x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.56x; 400000->1600000: 3.85x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.67x; 2000000->8000000: 3.93x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.26x; 800000->3200000: 5.02x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251504 | 251504 | 251760 | 252004 | 252312 |
| dir_walk | 16384 | 18768 | 18768 | 18768 | 18768 | 18768 |
| json_filter | 1600000 | 107296 | 107300 | 107556 | 107556 | 108164 |
| expr_interp | 8000000 | 501200 | 501436 | 502064 | 502004 | 502060 |
| sort_map | 3200000 | 26436 | 26508 | 27004 | 27068 | 27344 |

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
- `dir_walk` is filesystem and page-cache sensitive. Timed runs are warm after the warm-up, and include raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) and `statPathInto` calls. The current `benchmarks/workloads/dir_walk/dir_walk.talma` source uses `statPathInto` with a 32-byte caller buffer; the historical `F008`/`F029` observation recorded one 48-byte `Stat` cell per `statPath` call, and this workload does not close `F008` or `F029`.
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
| T-W1 | semi-met | literal_search, 256000000 buffer bytes | 0.095417 | 1.05x | 0.48x |
| T-W2 | semi-met | dir_walk, 16384 generated files | 0.009717 | 1.02x | 0.87x |
| T-W3 | not met | json_filter, 1600000 JSON records | 0.073261 | 1.03x | 1.45x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.087282 | 0.98x | 0.89x |
| T-W5 | beat both | sort_map, 3200000 i64 elements | 0.176862 | 0.69x | 0.68x |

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

### Quiet-host workload session

The passing quiet-host parent/child session stored in `## Workloads` reports
`dir_walk` at 16384 files with parent median 0.010030 s, child median 0.010020
s, delta -0.000010 s, relative -0.10%, and equal parent/child output sha256
`05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c`. Strict
child-below-parent ordering holds at 16384, so no repeat session was run. The
failed unoptimized session record, preserved at
`/tmp/talma-dir-walk-session1-BENCHMARKS.md`, reported `dir_walk` at 16384 with
parent median 0.009902 s, child median 0.011497 s, delta +0.001595 s, relative
+16.11%, and the same output sha256.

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
