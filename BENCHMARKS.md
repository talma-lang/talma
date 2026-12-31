# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1949604 bytes, sha256 `18e9c3359124aa4b1b4af4cb2287280653767936817789eb7dc5cefc174f6c96`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.228555 s (min 0.226237 s, max 0.233595 s, population variance 5.757e-06), peak RSS 161308 KiB, interposer malloc/free/live/requested bytes 3571593/41450/3530143/126078088. Scaling medians: single-file single M=250=0.004997 s, single M=500=0.009313 s, single M=1000=0.018607 s; modules modules K=10 per=25=0.004558 s, modules K=20 per=25=0.008591 s, modules K=40 per=25=0.018233 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.228555 |
| self-compile peak RSS (KiB) | 161308 |
| self-compile malloc count | 3571593 |
| self-compile free count | 41450 |
| self-compile live count | 3530143 |
| self-compile requested bytes | 126078088 |
| single M=250 median (s) | 0.004997 |
| single M=500 median (s) | 0.009313 |
| single M=1000 median (s) | 0.018607 |
| modules K=10 per=25 median (s) | 0.004558 |
| modules K=20 per=25 median (s) | 0.008591 |
| modules K=40 per=25 median (s) | 0.018233 |
| seed | `current/frozen.clif` (1949604 bytes, sha256 `18e9c3359124aa4b1b4af4cb2287280653767936817789eb7dc5cefc174f6c96`) |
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
| parent assembler | `assembler/target/release/talma_assembler` |
| seed path | `current/frozen.clif` |
| seed size | 1949604 bytes |
| seed sha256 | `18e9c3359124aa4b1b4af4cb2287280653767936817789eb7dc5cefc174f6c96` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.67 0.65 0.95 2/1937 845 |
| cpu frequency | 5455.655 MHz |
| empty-process floor | 0.000588 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/mdp/parent/current/frozen.clif` |
| parent source | /tmp/mdp/parent/current/src/compiler.talma |
| parent lib | /tmp/mdp/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-4ms7pmhy/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3444958731 | 3434596135 | -10362596 | -0.3008% | `18e9c3359124aa4b1b4af4cb2287280653767936817789eb7dc5cefc174f6c96` | `18e9c3359124aa4b1b4af4cb2287280653767936817789eb7dc5cefc174f6c96` |
| single M=250 | 69418777 | 69053088 | -365689 | -0.5268% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 143492953 | 142790014 | -702939 | -0.4899% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 304769154 | 303391715 | -1377439 | -0.4520% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 62313869 | 61940494 | -373375 | -0.5992% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 131486000 | 130767395 | -718605 | -0.5465% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 280043713 | 278634648 | -1409065 | -0.5032% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.226237 | 0.228555 | 0.233595 | 5.757e-06 | 1949604 | `18e9c3359124aa4b1b4af4cb2287280653767936817789eb7dc5cefc174f6c96` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 161308 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3571593 free=41450 live=3530143 requested_bytes=126078088`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 161308 |
| malloc count | 3571593 |
| free count | 41450 |
| live count | 3530143 |
| requested bytes | 126078088 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004616 | 0.004997 | 0.005349 | 5.093e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008617 | 0.009313 | 0.009663 | 1.143e-07 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.86x |
| single M=1000 | 1000 | 0.017861 | 0.018607 | 0.020044 | 4.889e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.00x |

Step median ratios: single M=250->single M=500: 1.86x; single M=500->single M=1000: 2.00x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004475 | 0.004558 | 0.004939 | 2.601e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008331 | 0.008591 | 0.009876 | 2.241e-07 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.88x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017405 | 0.018233 | 0.018845 | 2.180e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.12x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.88x; modules K=20 per=25->modules K=40 per=25: 2.12x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1949604 bytes, sha256 `18e9c3359124aa4b1b4af4cb2287280653767936817789eb7dc5cefc174f6c96`).
Controlled-input self-compile: parent compiler built from `/tmp/mdp/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.001202, 0.001000, 0.001014, 0.000956, 0.000971, 0.000631, 0.000649, 0.000685, 0.000588 | 0.000588 | 0.000956 | 0.001202 | 4.257e-08 |
| self-compile | child | 0.230103, 0.232624, 0.228555, 0.226237, 0.226979, 0.227703, 0.233595, 0.227762, 0.230504 | 0.226237 | 0.228555 | 0.233595 | 5.757e-06 |
| self-compile | parent | 0.233053, 0.231480, 0.234959, 0.234440, 0.232598, 0.229199, 0.230830, 0.233572, 0.229964 | 0.229199 | 0.232598 | 0.234959 | 3.532e-06 |
| controlled-input self-compile | child | 0.230103, 0.232624, 0.228555, 0.226237, 0.226979, 0.227703, 0.233595, 0.227762, 0.230504 | 0.226237 | 0.228555 | 0.233595 | 5.757e-06 |
| controlled-input self-compile | parent | 0.229291, 0.229059, 0.229725, 0.228261, 0.225512, 0.228876, 0.227908, 0.227061, 0.228542 | 0.225512 | 0.228542 | 0.229725 | 1.491e-06 |
| single M=250 | child | 0.005195, 0.005023, 0.004757, 0.004616, 0.005110, 0.004828, 0.004743, 0.005349, 0.004997 | 0.004616 | 0.004997 | 0.005349 | 5.093e-08 |
| single M=250 | parent | 0.004592, 0.005354, 0.005137, 0.005269, 0.004897, 0.004631, 0.004712, 0.005159, 0.004852 | 0.004592 | 0.004897 | 0.005354 | 7.137e-08 |
| single M=500 | child | 0.009545, 0.009148, 0.008617, 0.009379, 0.009621, 0.008941, 0.009313, 0.009663, 0.008922 | 0.008617 | 0.009313 | 0.009663 | 1.143e-07 |
| single M=500 | parent | 0.009529, 0.009628, 0.009075, 0.008953, 0.008704, 0.009683, 0.009449, 0.008923, 0.009041 | 0.008704 | 0.009075 | 0.009683 | 1.120e-07 |
| single M=1000 | child | 0.018865, 0.020044, 0.019611, 0.018242, 0.018696, 0.018274, 0.017861, 0.017902, 0.018607 | 0.017861 | 0.018607 | 0.020044 | 4.889e-07 |
| single M=1000 | parent | 0.018298, 0.018718, 0.018879, 0.018395, 0.018584, 0.018510, 0.018935, 0.018733, 0.018327 | 0.018298 | 0.018584 | 0.018935 | 4.864e-08 |
| modules K=10 per=25 | child | 0.004939, 0.004649, 0.004513, 0.004558, 0.004498, 0.004762, 0.004850, 0.004516, 0.004475 | 0.004475 | 0.004558 | 0.004939 | 2.601e-08 |
| modules K=10 per=25 | parent | 0.004466, 0.004688, 0.004961, 0.004752, 0.005000, 0.004754, 0.004553, 0.004804, 0.004931 | 0.004466 | 0.004754 | 0.005000 | 2.925e-08 |
| modules K=20 per=25 | child | 0.008941, 0.008587, 0.008331, 0.008447, 0.009876, 0.009366, 0.008591, 0.008997, 0.008533 | 0.008331 | 0.008591 | 0.009876 | 2.241e-07 |
| modules K=20 per=25 | parent | 0.008781, 0.008446, 0.008527, 0.009015, 0.009674, 0.009043, 0.008557, 0.008917, 0.009011 | 0.008446 | 0.008917 | 0.009674 | 1.245e-07 |
| modules K=40 per=25 | child | 0.018389, 0.018845, 0.018659, 0.018233, 0.018463, 0.018184, 0.017781, 0.017543, 0.017405 | 0.017405 | 0.018233 | 0.018845 | 2.180e-07 |
| modules K=40 per=25 | parent | 0.017590, 0.017390, 0.017382, 0.017501, 0.018199, 0.018343, 0.018071, 0.018607, 0.018186 | 0.017382 | 0.018071 | 0.018607 | 1.863e-07 |

## Parent-versus-child delta

Parent seed `/tmp/mdp/parent/current/frozen.clif` (1948549 bytes, sha256 `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab`), parent source `/tmp/mdp/parent/current/src/compiler.talma`, parent lib `/tmp/mdp/parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.232598 | 0.228555 | -0.004043 | -1.74% |
| controlled-input self-compile median wall time (s) | 0.228542 | 0.228555 | 0.000013 | +0.01% |
| self-compile peak RSS (KiB) | 161120 | 161308 | 188 | +0.12% |
| own-source compiler source bytes | 943251 | 947318 | 4067 | +0.43% |
| own-source CLIF bytes | 1948549 | 1949604 | 1055 | +0.05% |
| compiler .text bytes | 414247 | 414303 | 56 | +0.01% |
| self-compile malloc | 3564132 | 3571593 | 7461 | +0.21% |
| self-compile free | 41462 | 41450 | -12 | -0.03% |
| self-compile live | 3522670 | 3530143 | 7473 | +0.21% |
| self-compile requested_bytes | 125555200 | 126078088 | 522888 | +0.42% |
| single M=250 median (s) | 0.004897 | 0.004997 | 0.000100 | +2.04% |
| single M=500 median (s) | 0.009075 | 0.009313 | 0.000238 | +2.62% |
| single M=1000 median (s) | 0.018584 | 0.018607 | 0.000023 | +0.12% |
| modules K=10 per=25 median (s) | 0.004754 | 0.004558 | -0.000196 | -4.12% |
| modules K=20 per=25 median (s) | 0.008917 | 0.008591 | -0.000326 | -3.66% |
| modules K=40 per=25 median (s) | 0.018071 | 0.018233 | 0.000162 | +0.90% |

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
| literal_search | 256000000 (buffer bytes) | 0.099787 | 0.233063 | 0.092635 | 0.066996 | 0.070059 | 0.43x | 1.08x | 1.49x | 1.42x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010616 | 0.010350 | 0.011253 | 0.009906 | 0.012164 | 1.03x | 0.94x | 1.07x | 0.87x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051242 | 0.244796 | 0.071699 | 0.045195 | 0.044140 | 0.21x | 0.71x | 1.13x | 1.16x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.082086 | 0.169874 | 0.094784 | 0.097045 | 0.098521 | 0.48x | 0.87x | 0.85x | 0.83x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.231929 | 0.447399 | 0.262668 | 0.246524 | 0.168031 | 0.52x | 0.88x | 0.94x | 1.38x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1949604 bytes, sha256 `18e9c3359124aa4b1b4af4cb2287280653767936817789eb7dc5cefc174f6c96`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| collections root | `collections/lib` |
| collections tree sha256 | `76c4558e4fc86fe8b4003faebb56812421ee2372a6e58c8c603d9d0f5694f2ac` |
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
| host loadavg | 2.11 1.70 1.33 4/1960 4993 |
| cpu frequency | 5456.294 MHz |
| instrument floor | 0.000607 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/mdp/parent/current/frozen.clif` (1948549 bytes, sha256 `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/mdp/parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent collections root | `/tmp/mdp/parent/collections/lib` |
| parent collections tree sha256 | `76c4558e4fc86fe8b4003faebb56812421ee2372a6e58c8c603d9d0f5694f2ac` |
| parent workload root | `/tmp/mdp/parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/mdp/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/mdp/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/mdp/parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/mdp/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/mdp/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.007020 | 0.007447 | 0.009204 | 6.434e-07 | 0.015632 | 0.016462 | 0.021816 | 3.221e-06 | 0.006561 | 0.006803 | 0.007822 | 1.515e-07 | 0.005028 | 0.005654 | 0.005905 | 6.041e-08 | 0.005599 | 0.006013 | 0.006541 | 8.460e-08 | 0.45x | 1.09x | 1.32x | 1.24x |
| 64000000 | 0.026434 | 0.027441 | 0.029486 | 7.945e-07 | 0.058212 | 0.059701 | 0.061054 | 7.894e-07 | 0.024152 | 0.024710 | 0.026076 | 3.634e-07 | 0.017229 | 0.017949 | 0.022592 | 2.368e-06 | 0.018299 | 0.018935 | 0.021238 | 7.833e-07 | 0.46x | 1.11x | 1.53x | 1.45x |
| 256000000 | 0.096076 | 0.099787 | 0.103620 | 5.626e-06 | 0.224437 | 0.233063 | 0.234938 | 1.471e-05 | 0.092464 | 0.092635 | 0.094597 | 3.898e-07 | 0.066530 | 0.066996 | 0.073486 | 4.260e-06 | 0.069602 | 0.070059 | 0.081835 | 1.346e-05 | 0.43x | 1.08x | 1.49x | 1.42x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001599 | 0.001673 | 0.001989 | 1.657e-08 | 0.001580 | 0.001589 | 0.001699 | 1.267e-09 | 0.001570 | 0.001588 | 0.002004 | 1.970e-08 | 0.001474 | 0.001607 | 0.001932 | 1.983e-08 | 0.001757 | 0.001781 | 0.001872 | 1.101e-09 | 1.05x | 1.05x | 1.04x | 0.94x |
| 4096 | 0.003241 | 0.003309 | 0.004628 | 1.937e-07 | 0.003216 | 0.003267 | 0.003651 | 2.210e-08 | 0.003189 | 0.003233 | 0.003498 | 7.694e-09 | 0.002920 | 0.003255 | 0.003729 | 4.291e-08 | 0.003548 | 0.003693 | 0.004059 | 2.086e-08 | 1.01x | 1.02x | 1.02x | 0.90x |
| 16384 | 0.009808 | 0.010616 | 0.014071 | 2.047e-06 | 0.009792 | 0.010350 | 0.015002 | 3.400e-06 | 0.009801 | 0.011253 | 0.014118 | 2.211e-06 | 0.009805 | 0.009906 | 0.012686 | 7.492e-07 | 0.011136 | 0.012164 | 0.015828 | 2.361e-06 | 1.03x | 0.94x | 1.07x | 0.87x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003884 | 0.003911 | 0.004108 | 7.028e-09 | 0.015741 | 0.016011 | 0.016188 | 1.547e-08 | 0.005108 | 0.005211 | 0.005955 | 7.709e-08 | 0.003432 | 0.003558 | 0.003967 | 2.196e-08 | 0.003391 | 0.003629 | 0.003977 | 2.653e-08 | 0.24x | 0.75x | 1.10x | 1.08x |
| 400000 | 0.012715 | 0.013063 | 0.013449 | 4.111e-08 | 0.061006 | 0.061972 | 0.063421 | 5.192e-07 | 0.018142 | 0.018371 | 0.019137 | 9.909e-08 | 0.011854 | 0.012112 | 0.012643 | 5.904e-08 | 0.011201 | 0.011791 | 0.012192 | 1.163e-07 | 0.21x | 0.71x | 1.08x | 1.11x |
| 1600000 | 0.050709 | 0.051242 | 0.052066 | 1.303e-07 | 0.243034 | 0.244796 | 0.248705 | 3.749e-06 | 0.070509 | 0.071699 | 0.073065 | 6.355e-07 | 0.044713 | 0.045195 | 0.045872 | 1.214e-07 | 0.043828 | 0.044140 | 0.046390 | 7.783e-07 | 0.21x | 0.71x | 1.13x | 1.16x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005342 | 0.005443 | 0.006972 | 2.507e-07 | 0.011021 | 0.011419 | 0.011758 | 6.101e-08 | 0.005906 | 0.006207 | 0.007369 | 1.898e-07 | 0.005950 | 0.006161 | 0.006681 | 5.667e-08 | 0.006001 | 0.006261 | 0.006975 | 1.125e-07 | 0.48x | 0.88x | 0.88x | 0.87x |
| 2000000 | 0.019358 | 0.020160 | 0.022010 | 4.982e-07 | 0.042156 | 0.043036 | 0.044641 | 6.483e-07 | 0.022286 | 0.022952 | 0.026663 | 1.628e-06 | 0.021927 | 0.022570 | 0.023922 | 3.510e-07 | 0.022686 | 0.023627 | 0.025932 | 7.656e-07 | 0.47x | 0.88x | 0.89x | 0.85x |
| 8000000 | 0.079994 | 0.082086 | 0.083793 | 1.321e-06 | 0.169155 | 0.169874 | 0.170813 | 3.237e-07 | 0.092354 | 0.094784 | 0.098562 | 4.037e-06 | 0.095601 | 0.097045 | 0.100561 | 2.186e-06 | 0.095287 | 0.098521 | 0.103401 | 6.099e-06 | 0.48x | 0.87x | 0.85x | 0.83x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008212 | 0.009225 | 0.010249 | 3.688e-07 | 0.020321 | 0.020970 | 0.022521 | 4.179e-07 | 0.013293 | 0.013545 | 0.013769 | 2.209e-08 | 0.012451 | 0.012566 | 0.013384 | 8.403e-08 | 0.007020 | 0.008041 | 0.009227 | 4.480e-07 | 0.44x | 0.68x | 0.73x | 1.15x |
| 800000 | 0.036080 | 0.038691 | 0.046529 | 1.324e-05 | 0.087851 | 0.088850 | 0.094088 | 4.182e-06 | 0.056488 | 0.057234 | 0.058595 | 3.813e-07 | 0.052554 | 0.053778 | 0.055908 | 1.051e-06 | 0.031408 | 0.031794 | 0.032826 | 2.058e-07 | 0.44x | 0.68x | 0.72x | 1.22x |
| 3200000 | 0.217616 | 0.231929 | 0.408732 | 3.151e-03 | 0.445662 | 0.447399 | 0.467949 | 5.178e-05 | 0.256563 | 0.262668 | 0.269032 | 2.342e-05 | 0.235779 | 0.246524 | 0.253130 | 3.780e-05 | 0.158323 | 0.168031 | 0.170470 | 1.541e-05 | 0.52x | 0.88x | 0.94x | 1.38x |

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
| empty-process floor | control | control | 0.000841, 0.000664, 0.000607, 0.000622, 0.000865, 0.001153, 0.000860, 0.000825, 0.000658 | 0.000607 | 0.000825 | 0.001153 | 2.679e-08 |
| literal_search | 16000000 | talma | 0.007020, 0.007202, 0.007447, 0.007055, 0.007333, 0.008278, 0.007931, 0.009204, 0.009114 | 0.007020 | 0.007447 | 0.009204 | 6.434e-07 |
| literal_search | 16000000 | talma-parent | 0.007024, 0.006915, 0.007933, 0.007148, 0.006688, 0.007102, 0.007606, 0.006996, 0.008969 | 0.006688 | 0.007102 | 0.008969 | 4.424e-07 |
| literal_search | 16000000 | c0 | 0.015632, 0.015635, 0.016282, 0.017514, 0.016462, 0.021816, 0.017104, 0.016577, 0.016103 | 0.015632 | 0.016462 | 0.021816 | 3.221e-06 |
| literal_search | 16000000 | c2 | 0.007822, 0.006607, 0.006700, 0.006609, 0.006561, 0.007309, 0.006803, 0.006828, 0.006822 | 0.006561 | 0.006803 | 0.007822 | 1.515e-07 |
| literal_search | 16000000 | clang | 0.005654, 0.005028, 0.005827, 0.005740, 0.005601, 0.005628, 0.005409, 0.005716, 0.005905 | 0.005028 | 0.005654 | 0.005905 | 6.041e-08 |
| literal_search | 16000000 | rust | 0.006013, 0.005599, 0.005766, 0.005803, 0.006216, 0.005748, 0.006202, 0.006541, 0.006256 | 0.005599 | 0.006013 | 0.006541 | 8.460e-08 |
| literal_search | 64000000 | talma | 0.027380, 0.029486, 0.027751, 0.026968, 0.027441, 0.027889, 0.027019, 0.026434, 0.028774 | 0.026434 | 0.027441 | 0.029486 | 7.945e-07 |
| literal_search | 64000000 | talma-parent | 0.027747, 0.028468, 0.026966, 0.025430, 0.026308, 0.025879, 0.033974, 0.027159, 0.028347 | 0.025430 | 0.027159 | 0.033974 | 5.723e-06 |
| literal_search | 64000000 | c0 | 0.058849, 0.060528, 0.059701, 0.058212, 0.058921, 0.061054, 0.059607, 0.059739, 0.060715 | 0.058212 | 0.059701 | 0.061054 | 7.894e-07 |
| literal_search | 64000000 | c2 | 0.025366, 0.025215, 0.026076, 0.025023, 0.024152, 0.024437, 0.024179, 0.024390, 0.024710 | 0.024152 | 0.024710 | 0.026076 | 3.634e-07 |
| literal_search | 64000000 | clang | 0.017229, 0.017725, 0.018129, 0.022592, 0.018365, 0.017250, 0.017949, 0.017906, 0.018669 | 0.017229 | 0.017949 | 0.022592 | 2.368e-06 |
| literal_search | 64000000 | rust | 0.018719, 0.019913, 0.018935, 0.019129, 0.019663, 0.018359, 0.018299, 0.018610, 0.021238 | 0.018299 | 0.018935 | 0.021238 | 7.833e-07 |
| literal_search | 256000000 | talma | 0.103620, 0.099787, 0.098802, 0.098864, 0.102220, 0.096889, 0.100889, 0.102010, 0.096076 | 0.096076 | 0.099787 | 0.103620 | 5.626e-06 |
| literal_search | 256000000 | talma-parent | 0.097479, 0.097815, 0.097730, 0.099681, 0.097915, 0.098575, 0.099862, 0.098391, 0.099124 | 0.097479 | 0.098391 | 0.099862 | 6.781e-07 |
| literal_search | 256000000 | c0 | 0.233610, 0.233063, 0.224437, 0.232009, 0.226327, 0.234938, 0.234693, 0.227551, 0.234879 | 0.224437 | 0.233063 | 0.234938 | 1.471e-05 |
| literal_search | 256000000 | c2 | 0.092610, 0.092585, 0.092772, 0.092561, 0.092635, 0.092464, 0.092671, 0.092742, 0.094597 | 0.092464 | 0.092635 | 0.094597 | 3.898e-07 |
| literal_search | 256000000 | clang | 0.067865, 0.066530, 0.066719, 0.073486, 0.067583, 0.066920, 0.066996, 0.066636, 0.067158 | 0.066530 | 0.066996 | 0.073486 | 4.260e-06 |
| literal_search | 256000000 | rust | 0.081835, 0.071258, 0.071059, 0.069602, 0.070059, 0.070043, 0.069822, 0.069721, 0.070886 | 0.069602 | 0.070059 | 0.081835 | 1.346e-05 |
| dir_walk | 1024 | talma | 0.001712, 0.001673, 0.001646, 0.001614, 0.001989, 0.001860, 0.001825, 0.001607, 0.001599 | 0.001599 | 0.001673 | 0.001989 | 1.657e-08 |
| dir_walk | 1024 | talma-parent | 0.001583, 0.001586, 0.002056, 0.001678, 0.001798, 0.001599, 0.001585, 0.001586, 0.001573 | 0.001573 | 0.001586 | 0.002056 | 2.320e-08 |
| dir_walk | 1024 | c0 | 0.001588, 0.001580, 0.001626, 0.001586, 0.001588, 0.001589, 0.001620, 0.001699, 0.001626 | 0.001580 | 0.001589 | 0.001699 | 1.267e-09 |
| dir_walk | 1024 | c2 | 0.001612, 0.001588, 0.001581, 0.001570, 0.001588, 0.002004, 0.001583, 0.001821, 0.001695 | 0.001570 | 0.001588 | 0.002004 | 1.970e-08 |
| dir_walk | 1024 | clang | 0.001578, 0.001577, 0.001607, 0.001613, 0.001474, 0.001577, 0.001871, 0.001667, 0.001932 | 0.001474 | 0.001607 | 0.001932 | 1.983e-08 |
| dir_walk | 1024 | rust | 0.001772, 0.001781, 0.001774, 0.001764, 0.001810, 0.001872, 0.001757, 0.001807, 0.001781 | 0.001757 | 0.001781 | 0.001872 | 1.101e-09 |
| dir_walk | 4096 | talma | 0.003314, 0.003257, 0.004628, 0.003309, 0.003251, 0.003241, 0.003573, 0.003896, 0.003264 | 0.003241 | 0.003309 | 0.004628 | 1.937e-07 |
| dir_walk | 4096 | talma-parent | 0.003245, 0.003231, 0.003246, 0.003264, 0.003256, 0.003237, 0.004398, 0.003187, 0.003239 | 0.003187 | 0.003245 | 0.004398 | 1.333e-07 |
| dir_walk | 4096 | c0 | 0.003269, 0.003218, 0.003216, 0.003241, 0.003545, 0.003247, 0.003651, 0.003289, 0.003267 | 0.003216 | 0.003267 | 0.003651 | 2.210e-08 |
| dir_walk | 4096 | c2 | 0.003233, 0.003213, 0.003189, 0.003286, 0.003235, 0.003216, 0.003498, 0.003268, 0.003223 | 0.003189 | 0.003233 | 0.003498 | 7.694e-09 |
| dir_walk | 4096 | clang | 0.003511, 0.003272, 0.003255, 0.003246, 0.003729, 0.002920, 0.003247, 0.003263, 0.003242 | 0.002920 | 0.003255 | 0.003729 | 4.291e-08 |
| dir_walk | 4096 | rust | 0.003833, 0.004059, 0.003548, 0.003889, 0.003725, 0.003693, 0.003662, 0.003670, 0.003665 | 0.003548 | 0.003693 | 0.004059 | 2.086e-08 |
| dir_walk | 16384 | talma | 0.011190, 0.010088, 0.010616, 0.012322, 0.010013, 0.014071, 0.012996, 0.009808, 0.010301 | 0.009808 | 0.010616 | 0.014071 | 2.047e-06 |
| dir_walk | 16384 | talma-parent | 0.009928, 0.009922, 0.012329, 0.010084, 0.015343, 0.010006, 0.010404, 0.010797, 0.010141 | 0.009922 | 0.010141 | 0.015343 | 2.878e-06 |
| dir_walk | 16384 | c0 | 0.010350, 0.010189, 0.012830, 0.015002, 0.013656, 0.009823, 0.009792, 0.012264, 0.009896 | 0.009792 | 0.010350 | 0.015002 | 3.400e-06 |
| dir_walk | 16384 | c2 | 0.009959, 0.009801, 0.013187, 0.011374, 0.010462, 0.012960, 0.014118, 0.011253, 0.010213 | 0.009801 | 0.011253 | 0.014118 | 2.211e-06 |
| dir_walk | 16384 | clang | 0.009906, 0.009858, 0.010321, 0.009851, 0.009805, 0.010116, 0.009863, 0.012686, 0.010476 | 0.009805 | 0.009906 | 0.012686 | 7.492e-07 |
| dir_walk | 16384 | rust | 0.012970, 0.015828, 0.012164, 0.011400, 0.011136, 0.011878, 0.014078, 0.011285, 0.014265 | 0.011136 | 0.012164 | 0.015828 | 2.361e-06 |
| json_filter | 100000 | talma | 0.004078, 0.004037, 0.003893, 0.003911, 0.003894, 0.003925, 0.003884, 0.003903, 0.004108 | 0.003884 | 0.003911 | 0.004108 | 7.028e-09 |
| json_filter | 100000 | talma-parent | 0.003917, 0.003976, 0.003871, 0.003996, 0.003954, 0.003941, 0.003919, 0.003887, 0.003899 | 0.003871 | 0.003919 | 0.003996 | 1.527e-09 |
| json_filter | 100000 | c0 | 0.016011, 0.015741, 0.016188, 0.016011, 0.015991, 0.016014, 0.016166, 0.016011, 0.016127 | 0.015741 | 0.016011 | 0.016188 | 1.547e-08 |
| json_filter | 100000 | c2 | 0.005108, 0.005151, 0.005211, 0.005173, 0.005177, 0.005955, 0.005469, 0.005616, 0.005627 | 0.005108 | 0.005211 | 0.005955 | 7.709e-08 |
| json_filter | 100000 | clang | 0.003558, 0.003550, 0.003726, 0.003531, 0.003525, 0.003567, 0.003670, 0.003967, 0.003432 | 0.003432 | 0.003558 | 0.003967 | 2.196e-08 |
| json_filter | 100000 | rust | 0.003391, 0.003602, 0.003583, 0.003629, 0.003977, 0.003672, 0.003517, 0.003843, 0.003701 | 0.003391 | 0.003629 | 0.003977 | 2.653e-08 |
| json_filter | 400000 | talma | 0.013288, 0.012921, 0.012715, 0.013063, 0.012971, 0.013059, 0.013118, 0.013449, 0.013217 | 0.012715 | 0.013063 | 0.013449 | 4.111e-08 |
| json_filter | 400000 | talma-parent | 0.012902, 0.014155, 0.013626, 0.012846, 0.013604, 0.012919, 0.013225, 0.013148, 0.013121 | 0.012846 | 0.013148 | 0.014155 | 1.664e-07 |
| json_filter | 400000 | c0 | 0.061972, 0.061096, 0.061006, 0.061842, 0.063421, 0.061644, 0.062102, 0.062694, 0.062458 | 0.061006 | 0.061972 | 0.063421 | 5.192e-07 |
| json_filter | 400000 | c2 | 0.019137, 0.018453, 0.018142, 0.018371, 0.018215, 0.018260, 0.018915, 0.018357, 0.018589 | 0.018142 | 0.018371 | 0.019137 | 9.909e-08 |
| json_filter | 400000 | clang | 0.011998, 0.012401, 0.011854, 0.012203, 0.011997, 0.012643, 0.012397, 0.011972, 0.012112 | 0.011854 | 0.012112 | 0.012643 | 5.904e-08 |
| json_filter | 400000 | rust | 0.011896, 0.012183, 0.011791, 0.011201, 0.011534, 0.012140, 0.012192, 0.011557, 0.011423 | 0.011201 | 0.011791 | 0.012192 | 1.163e-07 |
| json_filter | 1600000 | talma | 0.051208, 0.050709, 0.051339, 0.051098, 0.051266, 0.052066, 0.051395, 0.051242, 0.050849 | 0.050709 | 0.051242 | 0.052066 | 1.303e-07 |
| json_filter | 1600000 | talma-parent | 0.050713, 0.050971, 0.051439, 0.054951, 0.054521, 0.051438, 0.051637, 0.050988, 0.051323 | 0.050713 | 0.051438 | 0.054951 | 2.225e-06 |
| json_filter | 1600000 | c0 | 0.245026, 0.247602, 0.248705, 0.244796, 0.247504, 0.244438, 0.244031, 0.243244, 0.243034 | 0.243034 | 0.244796 | 0.248705 | 3.749e-06 |
| json_filter | 1600000 | c2 | 0.071295, 0.070509, 0.070983, 0.072094, 0.071196, 0.071699, 0.073065, 0.071831, 0.072857 | 0.070509 | 0.071699 | 0.073065 | 6.355e-07 |
| json_filter | 1600000 | clang | 0.045624, 0.044922, 0.045872, 0.044713, 0.045328, 0.045337, 0.044866, 0.045137, 0.045195 | 0.044713 | 0.045195 | 0.045872 | 1.214e-07 |
| json_filter | 1600000 | rust | 0.045137, 0.043828, 0.044140, 0.043871, 0.043865, 0.044113, 0.045761, 0.044380, 0.046390 | 0.043828 | 0.044140 | 0.046390 | 7.783e-07 |
| expr_interp | 500000 | talma | 0.005556, 0.005443, 0.005380, 0.006972, 0.005993, 0.005507, 0.005377, 0.005371, 0.005342 | 0.005342 | 0.005443 | 0.006972 | 2.507e-07 |
| expr_interp | 500000 | talma-parent | 0.005467, 0.005365, 0.005362, 0.005360, 0.005354, 0.005356, 0.005559, 0.005967, 0.005447 | 0.005354 | 0.005365 | 0.005967 | 3.519e-08 |
| expr_interp | 500000 | c0 | 0.011758, 0.011069, 0.011021, 0.011582, 0.011419, 0.011143, 0.011554, 0.011605, 0.011338 | 0.011021 | 0.011419 | 0.011758 | 6.101e-08 |
| expr_interp | 500000 | c2 | 0.005937, 0.005906, 0.005909, 0.006529, 0.006524, 0.007369, 0.006207, 0.006390, 0.006183 | 0.005906 | 0.006207 | 0.007369 | 1.898e-07 |
| expr_interp | 500000 | clang | 0.006643, 0.006161, 0.006152, 0.006142, 0.006291, 0.006032, 0.006301, 0.005950, 0.006681 | 0.005950 | 0.006161 | 0.006681 | 5.667e-08 |
| expr_interp | 500000 | rust | 0.006169, 0.006042, 0.006001, 0.006013, 0.006261, 0.006845, 0.006419, 0.006384, 0.006975 | 0.006001 | 0.006261 | 0.006975 | 1.125e-07 |
| expr_interp | 2000000 | talma | 0.020513, 0.019720, 0.020369, 0.020024, 0.022010, 0.020160, 0.019867, 0.019358, 0.020405 | 0.019358 | 0.020160 | 0.022010 | 4.982e-07 |
| expr_interp | 2000000 | talma-parent | 0.020149, 0.020023, 0.020215, 0.019833, 0.019306, 0.020572, 0.019785, 0.019504, 0.020148 | 0.019306 | 0.020023 | 0.020572 | 1.329e-07 |
| expr_interp | 2000000 | c0 | 0.042156, 0.042411, 0.043036, 0.044641, 0.043535, 0.042806, 0.042946, 0.043729, 0.044422 | 0.042156 | 0.043036 | 0.044641 | 6.483e-07 |
| expr_interp | 2000000 | c2 | 0.022952, 0.022456, 0.026663, 0.022533, 0.022999, 0.022286, 0.022656, 0.023899, 0.023483 | 0.022286 | 0.022952 | 0.026663 | 1.628e-06 |
| expr_interp | 2000000 | clang | 0.021927, 0.022570, 0.023922, 0.023467, 0.022260, 0.022585, 0.022252, 0.022563, 0.022898 | 0.021927 | 0.022570 | 0.023922 | 3.510e-07 |
| expr_interp | 2000000 | rust | 0.023981, 0.022939, 0.025932, 0.023627, 0.023663, 0.024156, 0.023593, 0.023462, 0.022686 | 0.022686 | 0.023627 | 0.025932 | 7.656e-07 |
| expr_interp | 8000000 | talma | 0.083793, 0.079994, 0.082231, 0.082086, 0.081768, 0.080347, 0.082110, 0.082885, 0.080798 | 0.079994 | 0.082086 | 0.083793 | 1.321e-06 |
| expr_interp | 8000000 | talma-parent | 0.082785, 0.083771, 0.083602, 0.082850, 0.082381, 0.082926, 0.083963, 0.083023, 0.083398 | 0.082381 | 0.083023 | 0.083963 | 2.422e-07 |
| expr_interp | 8000000 | c0 | 0.169602, 0.169344, 0.170712, 0.169990, 0.169874, 0.169219, 0.170813, 0.169155, 0.170007 | 0.169155 | 0.169874 | 0.170813 | 3.237e-07 |
| expr_interp | 8000000 | c2 | 0.093533, 0.094784, 0.095840, 0.095231, 0.092354, 0.093422, 0.093670, 0.098074, 0.098562 | 0.092354 | 0.094784 | 0.098562 | 4.037e-06 |
| expr_interp | 8000000 | clang | 0.098083, 0.096391, 0.097045, 0.095897, 0.095601, 0.100561, 0.096433, 0.097902, 0.098578 | 0.095601 | 0.097045 | 0.100561 | 2.186e-06 |
| expr_interp | 8000000 | rust | 0.095457, 0.095287, 0.096163, 0.098160, 0.099008, 0.098521, 0.100852, 0.103401, 0.098661 | 0.095287 | 0.098521 | 0.103401 | 6.099e-06 |
| sort_map | 200000 | talma | 0.009634, 0.009108, 0.009159, 0.010228, 0.009241, 0.009225, 0.010249, 0.008852, 0.008212 | 0.008212 | 0.009225 | 0.010249 | 3.688e-07 |
| sort_map | 200000 | talma-parent | 0.008802, 0.008741, 0.009790, 0.008955, 0.009509, 0.009154, 0.009480, 0.008884, 0.009210 | 0.008741 | 0.009154 | 0.009790 | 1.161e-07 |
| sort_map | 200000 | c0 | 0.020970, 0.021070, 0.021687, 0.020613, 0.020633, 0.020537, 0.020321, 0.022521, 0.021213 | 0.020321 | 0.020970 | 0.022521 | 4.179e-07 |
| sort_map | 200000 | c2 | 0.013517, 0.013769, 0.013519, 0.013700, 0.013293, 0.013604, 0.013665, 0.013545, 0.013340 | 0.013293 | 0.013545 | 0.013769 | 2.209e-08 |
| sort_map | 200000 | clang | 0.012460, 0.012575, 0.012566, 0.012451, 0.013384, 0.012633, 0.012464, 0.012532, 0.012938 | 0.012451 | 0.012566 | 0.013384 | 8.403e-08 |
| sort_map | 200000 | rust | 0.007513, 0.007845, 0.007020, 0.008156, 0.007596, 0.009227, 0.008082, 0.009069, 0.008041 | 0.007020 | 0.008041 | 0.009227 | 4.480e-07 |
| sort_map | 800000 | talma | 0.044721, 0.036698, 0.043049, 0.046529, 0.038691, 0.038130, 0.037625, 0.036080, 0.043219 | 0.036080 | 0.038691 | 0.046529 | 1.324e-05 |
| sort_map | 800000 | talma-parent | 0.043325, 0.036177, 0.035974, 0.035685, 0.036069, 0.037049, 0.038651, 0.035838, 0.035358 | 0.035358 | 0.036069 | 0.043325 | 5.663e-06 |
| sort_map | 800000 | c0 | 0.089051, 0.088850, 0.088642, 0.092493, 0.088261, 0.088185, 0.088899, 0.087851, 0.094088 | 0.087851 | 0.088850 | 0.094088 | 4.182e-06 |
| sort_map | 800000 | c2 | 0.057234, 0.057652, 0.056579, 0.056488, 0.057408, 0.058595, 0.056663, 0.056966, 0.057241 | 0.056488 | 0.057234 | 0.058595 | 3.813e-07 |
| sort_map | 800000 | clang | 0.052773, 0.054546, 0.054389, 0.053778, 0.055908, 0.054067, 0.052554, 0.052681, 0.053378 | 0.052554 | 0.053778 | 0.055908 | 1.051e-06 |
| sort_map | 800000 | rust | 0.031656, 0.031664, 0.031962, 0.031408, 0.032826, 0.031794, 0.031867, 0.031484, 0.032571 | 0.031408 | 0.031794 | 0.032826 | 2.058e-07 |
| sort_map | 3200000 | talma | 0.231929, 0.217616, 0.230181, 0.266572, 0.408732, 0.221917, 0.252332, 0.224286, 0.262136 | 0.217616 | 0.231929 | 0.408732 | 3.151e-03 |
| sort_map | 3200000 | talma-parent | 0.237405, 0.241372, 0.265061, 0.272149, 0.258490, 0.257104, 0.241316, 0.237678, 0.229411 | 0.229411 | 0.241372 | 0.272149 | 1.903e-04 |
| sort_map | 3200000 | c0 | 0.445662, 0.446656, 0.446956, 0.455272, 0.451491, 0.447399, 0.446562, 0.459468, 0.467949 | 0.445662 | 0.447399 | 0.467949 | 5.178e-05 |
| sort_map | 3200000 | c2 | 0.257036, 0.258936, 0.263644, 0.262668, 0.256563, 0.256642, 0.267644, 0.267871, 0.269032 | 0.256563 | 0.262668 | 0.269032 | 2.342e-05 |
| sort_map | 3200000 | clang | 0.246524, 0.253130, 0.235779, 0.252875, 0.239758, 0.248535, 0.240977, 0.249730, 0.238201 | 0.235779 | 0.246524 | 0.253130 | 3.780e-05 |
| sort_map | 3200000 | rust | 0.168974, 0.168031, 0.168208, 0.158323, 0.170470, 0.163116, 0.161080, 0.167067, 0.168878 | 0.158323 | 0.168031 | 0.170470 | 1.541e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007102 | 0.007447 | 0.000345 | +4.86% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.027159 | 0.027441 | 0.000282 | +1.04% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.098391 | 0.099787 | 0.001396 | +1.42% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001586 | 0.001673 | 0.000087 | +5.49% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003245 | 0.003309 | 0.000064 | +1.97% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010141 | 0.010616 | 0.000475 | +4.68% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003919 | 0.003911 | -0.000008 | -0.20% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013148 | 0.013063 | -0.000085 | -0.65% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051438 | 0.051242 | -0.000196 | -0.38% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005365 | 0.005443 | 0.000078 | +1.45% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020023 | 0.020160 | 0.000137 | +0.68% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.083023 | 0.082086 | -0.000937 | -1.13% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.009154 | 0.009225 | 0.000071 | +0.78% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.036069 | 0.038691 | 0.002622 | +7.27% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.241372 | 0.231929 | -0.009443 | -3.91% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.68x; 64000000->256000000: 3.64x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.98x; 4096->16384: 3.21x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.34x; 400000->1600000: 3.92x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.70x; 2000000->8000000: 4.07x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.19x; 800000->3200000: 5.99x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251504 | 251444 | 251752 | 252064 | 251752 | 252340 |
| dir_walk | 16384 | 20996 | 20996 | 20996 | 20996 | 20996 | 21000 |
| json_filter | 1600000 | 107300 | 107228 | 107556 | 107556 | 107556 | 108144 |
| expr_interp | 8000000 | 501504 | 501500 | 501760 | 501996 | 502064 | 502276 |
| sort_map | 3200000 | 26508 | 26352 | 26764 | 26992 | 26688 | 27360 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 51048 | 51040 | -8 |
| dir_walk | 321920 | 321912 | -8 | 78536 | 78536 | 0 |
| json_filter | 28712 | 28704 | -8 | 51208 | 51200 | -8 |
| expr_interp | 23576 | 23568 | -8 | 46680 | 46672 | -8 |
| sort_map | 23592 | 23584 | -8 | 46936 | 46928 | -8 |

## Safe peers

Separate production safe-peer profile for the same five workloads and deterministic inputs: safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic Rust using `Vec`, slices, iterators, and standard collections with `#![forbid(unsafe_code)]`. C peers are unchanged and shared with the raw profile. The raw profile remains the compiler diagnostic; the safe profile is the product target.

## Safe peer conditions

| item | value |
|---|---|
| collections root | `collections/lib` |
| collections tree sha256 | `76c4558e4fc86fe8b4003faebb56812421ee2372a6e58c8c603d9d0f5694f2ac` |
| safe Talma include roots | `-I stdlib/lib -I collections/lib` |
| safe Rust flags | `-O` |
| safe output equality | raw stdout of talma-safe, rust-safe, talma, talma-parent, c0, c2, clang, and rust compared with `cmp` before timing (eight-way byte-equal) |
| profile contract | raw profile = raw unchecked kernels (gcc -O2, clang -O2, raw Rust rustc -O, raw Talma) is the compiler diagnostic; safe profile = safe idiomatic Talma and safe idiomatic Rust with C peers unchanged is the product target; safety tax = safe/raw median ratios |

## Safe source identity

| workload | language | source | sha256 |
|---|---|---|---|
| literal_search | talma-safe | `benchmarks/workloads/literal_search/safe/literal_search.talma` | `4d0aa238a20141bd5735b7f0a4637308c9f070b3c2db502ccd0a19f2573d656c` |
| literal_search | rust-safe | `benchmarks/workloads/literal_search/safe/literal_search.rs` | `4f6b33c3bf07dae8dc458113ab1bbfc267e2168f907ac992a08c9caea593924c` |
| literal_search | c-shared | `benchmarks/workloads/literal_search/literal_search.c` | `084c5c316bdf15ef3f0b84298be1b3ec91d2cb55b552a1ee2d1506ebf2ca2de9` |
| dir_walk | talma-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.talma` | `7cdaa040a86bdb95508c038b2e116ec915ff2851f75e1e18324a7343ebb4f202` |
| dir_walk | rust-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.rs` | `75bdabafc865fdb7e65a7097629cdbac68b2f87a824edb05b36ac6f0969b7db6` |
| dir_walk | c-shared | `benchmarks/workloads/dir_walk/dir_walk.c` | `ed74f71ee4537ed5aeb66c057c260832f2e708b0ab2b7ee535c658d957e2c8f2` |
| json_filter | talma-safe | `benchmarks/workloads/json_filter/safe/json_filter.talma` | `ae1ed429cabf25990c3f281cd3205a002703f4daf46341d685972864894f6800` |
| json_filter | rust-safe | `benchmarks/workloads/json_filter/safe/json_filter.rs` | `5d7532dfb88edd2e39e3ebdf30565bfb5d6ba989ed02cea2b1319337adc16d8d` |
| json_filter | c-shared | `benchmarks/workloads/json_filter/json_filter.c` | `eb935560503fe948a259214abd2e327c408fa60fdac69efcf13799f2fdcbaa07` |
| expr_interp | talma-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.talma` | `4890a73bb4f767b09cf78006cbff9fcf86d7a6e43b1a611c115af21ab21cc2ec` |
| expr_interp | rust-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.rs` | `2b6749a50821309abeaa55d619d75e84ee7f5ee14da6f6afd2c7c5baa8cdb187` |
| expr_interp | c-shared | `benchmarks/workloads/expr_interp/expr_interp.c` | `14708439d23245dec00b1bae7433e8787000775cc38757edf3441c76d9500669` |
| sort_map | talma-safe | `benchmarks/workloads/sort_map/safe/sort_map.talma` | `662188df8e811bac8781f9ba4d33bb64dc214cb445c213afc54eabbdd7cd62cc` |
| sort_map | rust-safe | `benchmarks/workloads/sort_map/safe/sort_map.rs` | `f0642c9ada6a25eb3ccbfd01081f9c87404451b2b633e256d393e1d3804bccff` |
| sort_map | c-shared | `benchmarks/workloads/sort_map/sort_map.c` | `8bb010d47dae978ea1b6a2733141045b084c1895afe7b8c586e38c9ded83a442` |

The parent tree contains all ten safe Talma and safe Rust sources, and none of those sources changed in this tier. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.367470 | 0.086126 | 0.092635 | 0.066996 | 3.97x | 5.48x | 4.27x | 3.68x | 1.23x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.011208 | 0.011530 | 0.011253 | 0.009906 | 1.00x | 1.13x | 0.97x | 1.06x | 0.95x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.154815 | 0.054096 | 0.071699 | 0.045195 | 2.16x | 3.43x | 2.86x | 3.02x | 1.23x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.375406 | 0.102198 | 0.094784 | 0.097045 | 3.96x | 3.87x | 3.67x | 4.57x | 1.04x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.329288 | 0.269910 | 0.262668 | 0.246524 | 1.25x | 1.34x | 1.22x | 1.42x | 1.61x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.025284 | 0.025672 | 0.026735 | 2.108e-07 | 0.007048 | 0.007723 | 0.008419 | 1.428e-07 | 3.77x | 4.54x | 3.32x | 3.45x | 1.28x |
| 64000000 | 0.093848 | 0.095546 | 0.097955 | 2.121e-06 | 0.022832 | 0.024440 | 0.027767 | 2.294e-06 | 3.87x | 5.32x | 3.91x | 3.48x | 1.29x |
| 256000000 | 0.358081 | 0.367470 | 0.374322 | 2.887e-05 | 0.083526 | 0.086126 | 0.106161 | 4.619e-05 | 3.97x | 5.48x | 4.27x | 3.68x | 1.23x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001624 | 0.001664 | 0.001909 | 6.900e-09 | 0.001751 | 0.001762 | 0.001967 | 4.303e-09 | 1.05x | 1.04x | 0.94x | 0.99x | 0.99x |
| 4096 | 0.003282 | 0.003388 | 0.004084 | 8.121e-08 | 0.003651 | 0.003700 | 0.003995 | 1.048e-08 | 1.05x | 1.04x | 0.92x | 1.02x | 1.00x |
| 16384 | 0.010317 | 0.011208 | 0.015396 | 2.593e-06 | 0.011132 | 0.011530 | 0.017400 | 3.473e-06 | 1.00x | 1.13x | 0.97x | 1.06x | 0.95x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.010386 | 0.010535 | 0.010857 | 2.619e-08 | 0.003993 | 0.004192 | 0.004560 | 2.381e-08 | 2.02x | 2.96x | 2.51x | 2.69x | 1.16x |
| 400000 | 0.039155 | 0.039432 | 0.039679 | 3.047e-08 | 0.013822 | 0.014049 | 0.014524 | 4.125e-08 | 2.15x | 3.26x | 2.81x | 3.02x | 1.19x |
| 1600000 | 0.154564 | 0.154815 | 0.156490 | 3.484e-07 | 0.053633 | 0.054096 | 0.054925 | 1.575e-07 | 2.16x | 3.43x | 2.86x | 3.02x | 1.23x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.023485 | 0.024013 | 0.024642 | 9.471e-08 | 0.006476 | 0.006515 | 0.007340 | 1.072e-07 | 3.87x | 3.90x | 3.69x | 4.41x | 1.04x |
| 2000000 | 0.091703 | 0.092342 | 0.093742 | 3.806e-07 | 0.024563 | 0.024682 | 0.025499 | 1.256e-07 | 4.02x | 4.09x | 3.74x | 4.58x | 1.04x |
| 8000000 | 0.370677 | 0.375406 | 0.382732 | 1.143e-05 | 0.100448 | 0.102198 | 0.104858 | 1.864e-06 | 3.96x | 3.87x | 3.67x | 4.57x | 1.04x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.011980 | 0.012581 | 0.013737 | 2.704e-07 | 0.013379 | 0.013681 | 0.013931 | 3.604e-08 | 0.93x | 1.00x | 0.92x | 1.36x | 1.70x |
| 800000 | 0.053630 | 0.054460 | 0.060462 | 4.745e-06 | 0.056375 | 0.057055 | 0.058467 | 5.536e-07 | 0.95x | 1.01x | 0.95x | 1.41x | 1.79x |
| 3200000 | 0.310016 | 0.329288 | 0.526579 | 4.042e-03 | 0.263103 | 0.269910 | 0.276559 | 1.882e-05 | 1.25x | 1.34x | 1.22x | 1.42x | 1.61x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.025350, 0.025672, 0.026264, 0.025589, 0.025284, 0.026027, 0.026735, 0.026139, 0.025450 | 0.025284 | 0.025672 | 0.026735 | 2.108e-07 |
| literal_search | 16000000 | rust-safe | 0.007889, 0.007550, 0.007555, 0.007723, 0.008419, 0.007826, 0.007223, 0.007048, 0.007857 | 0.007048 | 0.007723 | 0.008419 | 1.428e-07 |
| literal_search | 64000000 | talma-safe | 0.094272, 0.097955, 0.093848, 0.094222, 0.095506, 0.097134, 0.097554, 0.095546, 0.096717 | 0.093848 | 0.095546 | 0.097955 | 2.121e-06 |
| literal_search | 64000000 | rust-safe | 0.024440, 0.025909, 0.023695, 0.022887, 0.027767, 0.024471, 0.023472, 0.025456, 0.022832 | 0.022832 | 0.024440 | 0.027767 | 2.294e-06 |
| literal_search | 256000000 | talma-safe | 0.372702, 0.363973, 0.369952, 0.367470, 0.367864, 0.374322, 0.363505, 0.358781, 0.358081 | 0.358081 | 0.367470 | 0.374322 | 2.887e-05 |
| literal_search | 256000000 | rust-safe | 0.083526, 0.106161, 0.088879, 0.086126, 0.087176, 0.092636, 0.083819, 0.084866, 0.084094 | 0.083526 | 0.086126 | 0.106161 | 4.619e-05 |
| dir_walk | 1024 | talma-safe | 0.001645, 0.001624, 0.001695, 0.001664, 0.001633, 0.001909, 0.001672, 0.001670, 0.001630 | 0.001624 | 0.001664 | 0.001909 | 6.900e-09 |
| dir_walk | 1024 | rust-safe | 0.001762, 0.001759, 0.001818, 0.001754, 0.001756, 0.001751, 0.001766, 0.001772, 0.001967 | 0.001751 | 0.001762 | 0.001967 | 4.303e-09 |
| dir_walk | 4096 | talma-safe | 0.003382, 0.003387, 0.003887, 0.004084, 0.003290, 0.003391, 0.003844, 0.003282, 0.003388 | 0.003282 | 0.003388 | 0.004084 | 8.121e-08 |
| dir_walk | 4096 | rust-safe | 0.003695, 0.003826, 0.003700, 0.003995, 0.003722, 0.003671, 0.003732, 0.003668, 0.003651 | 0.003651 | 0.003700 | 0.003995 | 1.048e-08 |
| dir_walk | 16384 | talma-safe | 0.011855, 0.010317, 0.012230, 0.011208, 0.010399, 0.013601, 0.015396, 0.010849, 0.010551 | 0.010317 | 0.011208 | 0.015396 | 2.593e-06 |
| dir_walk | 16384 | rust-safe | 0.011343, 0.011387, 0.013042, 0.017400, 0.011835, 0.011398, 0.011132, 0.012503, 0.011530 | 0.011132 | 0.011530 | 0.017400 | 3.473e-06 |
| json_filter | 100000 | talma-safe | 0.010857, 0.010429, 0.010524, 0.010617, 0.010535, 0.010424, 0.010786, 0.010741, 0.010386 | 0.010386 | 0.010535 | 0.010857 | 2.619e-08 |
| json_filter | 100000 | rust-safe | 0.004182, 0.004206, 0.004560, 0.004244, 0.004192, 0.004364, 0.004094, 0.004133, 0.003993 | 0.003993 | 0.004192 | 0.004560 | 2.381e-08 |
| json_filter | 400000 | talma-safe | 0.039349, 0.039365, 0.039567, 0.039668, 0.039155, 0.039662, 0.039333, 0.039679, 0.039432 | 0.039155 | 0.039432 | 0.039679 | 3.047e-08 |
| json_filter | 400000 | rust-safe | 0.014524, 0.013822, 0.014324, 0.014080, 0.014243, 0.014011, 0.013933, 0.014022, 0.014049 | 0.013822 | 0.014049 | 0.014524 | 4.125e-08 |
| json_filter | 1600000 | talma-safe | 0.154815, 0.155771, 0.155041, 0.154806, 0.154652, 0.154564, 0.155168, 0.156490, 0.154793 | 0.154564 | 0.154815 | 0.156490 | 3.484e-07 |
| json_filter | 1600000 | rust-safe | 0.054096, 0.053741, 0.054106, 0.054091, 0.054564, 0.054925, 0.054194, 0.053690, 0.053633 | 0.053633 | 0.054096 | 0.054925 | 1.575e-07 |
| expr_interp | 500000 | talma-safe | 0.024059, 0.024642, 0.024192, 0.023683, 0.023814, 0.023485, 0.024017, 0.024013, 0.023973 | 0.023485 | 0.024013 | 0.024642 | 9.471e-08 |
| expr_interp | 500000 | rust-safe | 0.006657, 0.006540, 0.006505, 0.006476, 0.006511, 0.006515, 0.006511, 0.007340, 0.007278 | 0.006476 | 0.006515 | 0.007340 | 1.072e-07 |
| expr_interp | 2000000 | talma-safe | 0.092210, 0.092609, 0.092186, 0.093175, 0.093742, 0.091742, 0.092342, 0.092367, 0.091703 | 0.091703 | 0.092342 | 0.093742 | 3.806e-07 |
| expr_interp | 2000000 | rust-safe | 0.024563, 0.024833, 0.025499, 0.024610, 0.025148, 0.025438, 0.024631, 0.024584, 0.024682 | 0.024563 | 0.024682 | 0.025499 | 1.256e-07 |
| expr_interp | 8000000 | talma-safe | 0.376536, 0.375406, 0.371649, 0.370677, 0.375354, 0.375571, 0.373535, 0.378248, 0.382732 | 0.370677 | 0.375406 | 0.382732 | 1.143e-05 |
| expr_interp | 8000000 | rust-safe | 0.104858, 0.102762, 0.101702, 0.102198, 0.100448, 0.100817, 0.100634, 0.103051, 0.103193 | 0.100448 | 0.102198 | 0.104858 | 1.864e-06 |
| sort_map | 200000 | talma-safe | 0.012338, 0.013737, 0.012848, 0.012186, 0.013005, 0.011980, 0.012638, 0.012581, 0.012062 | 0.011980 | 0.012581 | 0.013737 | 2.704e-07 |
| sort_map | 200000 | rust-safe | 0.013749, 0.013409, 0.013379, 0.013493, 0.013931, 0.013681, 0.013920, 0.013594, 0.013699 | 0.013379 | 0.013681 | 0.013931 | 3.604e-08 |
| sort_map | 800000 | talma-safe | 0.054336, 0.054460, 0.060462, 0.053630, 0.058375, 0.053956, 0.055480, 0.055509, 0.054234 | 0.053630 | 0.054460 | 0.060462 | 4.745e-06 |
| sort_map | 800000 | rust-safe | 0.057198, 0.058467, 0.056854, 0.056457, 0.056375, 0.056524, 0.057055, 0.058336, 0.057710 | 0.056375 | 0.057055 | 0.058467 | 5.536e-07 |
| sort_map | 3200000 | talma-safe | 0.310016, 0.341436, 0.336713, 0.526579, 0.321044, 0.315880, 0.334217, 0.329288, 0.323932 | 0.310016 | 0.329288 | 0.526579 | 4.042e-03 |
| sort_map | 3200000 | rust-safe | 0.267625, 0.272118, 0.276152, 0.265381, 0.269910, 0.269664, 0.273315, 0.263103, 0.276559 | 0.263103 | 0.269910 | 0.276559 | 1.882e-05 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267696 | 252356 | 251752 | 252064 | 251752 | 251504 | 252340 |
| dir_walk | 16384 | 21000 | 21008 | 20996 | 20996 | 20996 | 20996 | 21000 |
| json_filter | 1600000 | 107240 | 108168 | 107556 | 107556 | 107556 | 107300 | 108144 |
| expr_interp | 8000000 | 501512 | 502372 | 501760 | 501996 | 502064 | 501504 | 502276 |
| sort_map | 3200000 | 26444 | 27304 | 26764 | 26992 | 26688 | 26508 | 27360 |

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
## Goal outcomes

| target | outcome | profile | workload and largest size | Talma median (s) | C-O2 gcc med (s) | C-O2 clang med (s) | peer median (s) | T/C-O2 gcc | T/C-O2 clang | T/peer | safety tax |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.099787 | 0.092635 | 0.066996 | 0.070059 (raw Rust) | 1.08x | 1.49x | 1.42x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.010616 | 0.011253 | 0.009906 | 0.012164 (raw Rust) | 0.94x | 1.07x | 0.87x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.051242 | 0.071699 | 0.045195 | 0.044140 (raw Rust) | 0.71x | 1.13x | 1.16x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.082086 | 0.094784 | 0.097045 | 0.098521 (raw Rust) | 0.87x | 0.85x | 0.83x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.231929 | 0.262668 | 0.246524 | 0.168031 (raw Rust) | 0.88x | 0.94x | 1.38x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.367470 | 0.092635 | 0.066996 | 0.086126 (safe Rust) | 3.97x | 5.48x | 4.27x | Safe Talma/raw Talma 3.68x; Safe Rust/raw Rust 1.23x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.011208 | 0.011253 | 0.009906 | 0.011530 (safe Rust) | 1.00x | 1.13x | 0.97x | Safe Talma/raw Talma 1.06x; Safe Rust/raw Rust 0.95x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.154815 | 0.071699 | 0.045195 | 0.054096 (safe Rust) | 2.16x | 3.43x | 2.86x | Safe Talma/raw Talma 3.02x; Safe Rust/raw Rust 1.23x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.375406 | 0.094784 | 0.097045 | 0.102198 (safe Rust) | 3.96x | 3.87x | 3.67x | Safe Talma/raw Talma 4.57x; Safe Rust/raw Rust 1.04x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.329288 | 0.262668 | 0.246524 | 0.269910 (safe Rust) | 1.25x | 1.34x | 1.22x | Safe Talma/raw Talma 1.42x; Safe Rust/raw Rust 1.61x |

## Workload Callgrind preflight

Tier `match-drop-placement` preflight at the smallest workload sizes with parent `tier/borrow-alias-rule` and the child working tree. Parent materialized at `/tmp/mdp/parent` from `git archive tier/borrow-alias-rule current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/mdp/parent`; both sides use `assembler/target/release/talma_assembler` (assembler source unchanged).

Parent compiler was built from `/tmp/mdp/parent/current/frozen.clif` (1,948,549 bytes, sha256 `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab`); child compiler was built from `current/frozen.clif` (1,949,604 bytes, sha256 `18e9c3359124aa4b1b4af4cb2287280653767936817789eb7dc5cefc174f6c96`) using the assembler binary above. Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/mdp/parent/stdlib/lib`, `/tmp/mdp/parent/collections/lib`, and `/tmp/mdp/parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/mdp/preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/mdp/preflight/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/mdp/preflight/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/mdp/preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes, 120 s wall cap, no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 198,463,925 | 198,463,925 | 198,463,925 | 198,463,925 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 503,978,783 | 503,978,783 | 503,978,783 | 503,978,783 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 811,506 | 811,506 | 811,506 | 811,506 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,512,993 | 1,512,993 | 1,512,993 | 1,512,993 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69,659,458 | 69,659,458 | 69,659,458 | 69,659,458 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 291,042,951 | 291,042,951 | 291,042,951 | 291,042,951 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127,647,170 | 127,647,170 | 127,647,170 | 127,647,170 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 445,655,165 | 445,655,165 | 445,655,165 | 445,655,165 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63,530,805 | 63,530,805 | 63,530,805 | 63,530,805 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 214,541,764 | 214,541,764 | 214,541,764 | 214,541,764 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

## Safe-sort ownership breakdown

Self `Ir` and shares come from `callgrind_annotate --threshold=100 --inclusive=no` on the normalized-pathname safe `sort_map 200000` parent and child runs above. Parent total `Ir` is 214,541,764; child total `Ir` is 214,541,764 (`0`, `+0.0000%`). Both sides execute `sortI64Sift` with the `Array` drop row at 108 self Ir (0.00%); `talmaIncRc` and `sortSetSlot` have no executed self row.

| symbol | parent self Ir | parent share | child self Ir | child share |
|---|---:|---:|---:|---:|
| `talmaDropT$$std_2farray$$Array` | 108 | 0.00% | 108 | 0.00% |
| `talmaIncRc` | 0 | 0.00% | 0 | 0.00% |
| `D$$std_2fsort$$sortSetSlot` | 0 | 0.00% | 0 | 0.00% |
| `D$$std_2fsort$$sortI64Sift` | 194,886,839 | 90.84% | 194,886,839 | 90.84% |

<!-- endbenchmark-section:workloads -->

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
