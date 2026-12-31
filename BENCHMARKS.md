# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1954295 bytes, sha256 `3f51c5979ad7b31947df482932d401e1d64dee1afb315ec63a636b52942365d2`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.232212 s (min 0.229622 s, max 0.242991 s, population variance 1.449e-05), peak RSS 161076 KiB, interposer malloc/free/live/requested bytes 3572949/41516/3531433/125828608. Scaling medians: single-file single M=250=0.004710 s, single M=500=0.009159 s, single M=1000=0.018506 s; modules modules K=10 per=25=0.005045 s, modules K=20 per=25=0.008462 s, modules K=40 per=25=0.018562 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.232212 |
| self-compile peak RSS (KiB) | 161076 |
| self-compile malloc count | 3572949 |
| self-compile free count | 41516 |
| self-compile live count | 3531433 |
| self-compile requested bytes | 125828608 |
| single M=250 median (s) | 0.004710 |
| single M=500 median (s) | 0.009159 |
| single M=1000 median (s) | 0.018506 |
| modules K=10 per=25 median (s) | 0.005045 |
| modules K=20 per=25 median (s) | 0.008462 |
| modules K=40 per=25 median (s) | 0.018562 |
| seed | `current/frozen.clif` (1954295 bytes, sha256 `3f51c5979ad7b31947df482932d401e1d64dee1afb315ec63a636b52942365d2`) |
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
| seed size | 1954295 bytes |
| seed sha256 | `3f51c5979ad7b31947df482932d401e1d64dee1afb315ec63a636b52942365d2` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.34 3.14 2.90 2/1979 179 |
| cpu frequency | 5494.497 MHz |
| empty-process floor | 0.000564 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/mdp/parent/current/frozen.clif` |
| parent source | /tmp/mdp/parent/current/src/compiler.talma |
| parent lib | /tmp/mdp/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-y3ac3wiv/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3446975330 | 3436301660 | -10673670 | -0.3097% | `3f51c5979ad7b31947df482932d401e1d64dee1afb315ec63a636b52942365d2` | `3f51c5979ad7b31947df482932d401e1d64dee1afb315ec63a636b52942365d2` |
| single M=250 | 69418777 | 69054385 | -364392 | -0.5249% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 143492953 | 142792561 | -700392 | -0.4881% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 304769154 | 303396762 | -1372392 | -0.4503% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 62313869 | 61941791 | -372078 | -0.5971% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 131486000 | 130769942 | -716058 | -0.5446% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 280043713 | 278639695 | -1404018 | -0.5014% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.229622 | 0.232212 | 0.242991 | 1.449e-05 | 1954295 | `3f51c5979ad7b31947df482932d401e1d64dee1afb315ec63a636b52942365d2` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 161076 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3572949 free=41516 live=3531433 requested_bytes=125828608`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 161076 |
| malloc count | 3572949 |
| free count | 41516 |
| live count | 3531433 |
| requested bytes | 125828608 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004555 | 0.004710 | 0.004973 | 1.410e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008821 | 0.009159 | 0.009874 | 9.863e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.94x |
| single M=1000 | 1000 | 0.018193 | 0.018506 | 0.019508 | 2.201e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.02x |

Step median ratios: single M=250->single M=500: 1.94x; single M=500->single M=1000: 2.02x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004801 | 0.005045 | 0.005306 | 2.333e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008293 | 0.008462 | 0.008833 | 2.934e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.68x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017657 | 0.018562 | 0.018895 | 1.810e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.19x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.68x; modules K=20 per=25->modules K=40 per=25: 2.19x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1954295 bytes, sha256 `3f51c5979ad7b31947df482932d401e1d64dee1afb315ec63a636b52942365d2`).
Controlled-input self-compile: parent compiler built from `/tmp/mdp/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000774, 0.000607, 0.000594, 0.000606, 0.000581, 0.000569, 0.000572, 0.000722, 0.000564 | 0.000564 | 0.000594 | 0.000774 | 4.968e-09 |
| self-compile | child | 0.232864, 0.231905, 0.229622, 0.242991, 0.232362, 0.230642, 0.232212, 0.235066, 0.230311 | 0.229622 | 0.232212 | 0.242991 | 1.449e-05 |
| self-compile | parent | 0.241273, 0.237192, 0.229015, 0.240855, 0.232877, 0.229336, 0.229547, 0.234673, 0.229113 | 0.229015 | 0.232877 | 0.241273 | 2.240e-05 |
| controlled-input self-compile | child | 0.232864, 0.231905, 0.229622, 0.242991, 0.232362, 0.230642, 0.232212, 0.235066, 0.230311 | 0.229622 | 0.232212 | 0.242991 | 1.449e-05 |
| controlled-input self-compile | parent | 0.227882, 0.236619, 0.230939, 0.234481, 0.239967, 0.237634, 0.228999, 0.244042, 0.232205 | 0.227882 | 0.234481 | 0.244042 | 2.519e-05 |
| single M=250 | child | 0.004684, 0.004720, 0.004710, 0.004813, 0.004555, 0.004762, 0.004627, 0.004596, 0.004973 | 0.004555 | 0.004710 | 0.004973 | 1.410e-08 |
| single M=250 | parent | 0.004856, 0.004975, 0.005137, 0.004863, 0.004984, 0.005410, 0.005008, 0.005319, 0.004908 | 0.004856 | 0.004984 | 0.005410 | 3.489e-08 |
| single M=500 | child | 0.009095, 0.008821, 0.009280, 0.009012, 0.009159, 0.009592, 0.009874, 0.009541, 0.009084 | 0.008821 | 0.009159 | 0.009874 | 9.863e-08 |
| single M=500 | parent | 0.008640, 0.008897, 0.008947, 0.008858, 0.008724, 0.009439, 0.009670, 0.009510, 0.009160 | 0.008640 | 0.008947 | 0.009670 | 1.208e-07 |
| single M=1000 | child | 0.018294, 0.018398, 0.019508, 0.018506, 0.018811, 0.018234, 0.018193, 0.019378, 0.018997 | 0.018193 | 0.018506 | 0.019508 | 2.201e-07 |
| single M=1000 | parent | 0.018751, 0.018517, 0.018979, 0.018820, 0.018703, 0.019295, 0.018588, 0.017968, 0.018067 | 0.017968 | 0.018703 | 0.019295 | 1.544e-07 |
| modules K=10 per=25 | child | 0.004801, 0.005209, 0.005045, 0.005217, 0.005209, 0.005002, 0.005306, 0.004964, 0.004989 | 0.004801 | 0.005045 | 0.005306 | 2.333e-08 |
| modules K=10 per=25 | parent | 0.004661, 0.004531, 0.004424, 0.004686, 0.004366, 0.004354, 0.004436, 0.004828, 0.004382 | 0.004354 | 0.004436 | 0.004828 | 2.544e-08 |
| modules K=20 per=25 | child | 0.008833, 0.008462, 0.008771, 0.008399, 0.008457, 0.008293, 0.008396, 0.008637, 0.008490 | 0.008293 | 0.008462 | 0.008833 | 2.934e-08 |
| modules K=20 per=25 | parent | 0.009391, 0.009236, 0.008928, 0.008719, 0.008838, 0.009390, 0.009208, 0.009897, 0.009363 | 0.008719 | 0.009236 | 0.009897 | 1.133e-07 |
| modules K=40 per=25 | child | 0.018009, 0.018562, 0.018442, 0.017842, 0.018759, 0.017657, 0.018645, 0.018788, 0.018895 | 0.017657 | 0.018562 | 0.018895 | 1.810e-07 |
| modules K=40 per=25 | parent | 0.018076, 0.018630, 0.018104, 0.017813, 0.017647, 0.018950, 0.018939, 0.018878, 0.018774 | 0.017647 | 0.018630 | 0.018950 | 2.348e-07 |

## Parent-versus-child delta

Parent seed `/tmp/mdp/parent/current/frozen.clif` (1948549 bytes, sha256 `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab`), parent source `/tmp/mdp/parent/current/src/compiler.talma`, parent lib `/tmp/mdp/parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.232877 | 0.232212 | -0.000665 | -0.29% |
| controlled-input self-compile median wall time (s) | 0.234481 | 0.232212 | -0.002269 | -0.97% |
| self-compile peak RSS (KiB) | 160692 | 161076 | 384 | +0.24% |
| own-source compiler source bytes | 943251 | 944569 | 1318 | +0.14% |
| own-source CLIF bytes | 1948549 | 1954295 | 5746 | +0.29% |
| compiler .text bytes | 414247 | 415335 | 1088 | +0.26% |
| self-compile malloc | 3564132 | 3572949 | 8817 | +0.25% |
| self-compile free | 41462 | 41516 | 54 | +0.13% |
| self-compile live | 3522670 | 3531433 | 8763 | +0.25% |
| self-compile requested_bytes | 125555200 | 125828608 | 273408 | +0.22% |
| single M=250 median (s) | 0.004984 | 0.004710 | -0.000274 | -5.50% |
| single M=500 median (s) | 0.008947 | 0.009159 | 0.000212 | +2.37% |
| single M=1000 median (s) | 0.018703 | 0.018506 | -0.000197 | -1.05% |
| modules K=10 per=25 median (s) | 0.004436 | 0.005045 | 0.000609 | +13.73% |
| modules K=20 per=25 median (s) | 0.009236 | 0.008462 | -0.000774 | -8.38% |
| modules K=40 per=25 median (s) | 0.018630 | 0.018562 | -0.000068 | -0.37% |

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
| literal_search | 256000000 (buffer bytes) | 0.098833 | 0.231449 | 0.091929 | 0.067240 | 0.069121 | 0.43x | 1.08x | 1.47x | 1.43x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010465 | 0.010132 | 0.009879 | 0.009971 | 0.011565 | 1.03x | 1.06x | 1.05x | 0.90x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050895 | 0.243470 | 0.070897 | 0.045676 | 0.044435 | 0.21x | 0.72x | 1.11x | 1.15x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.082028 | 0.168274 | 0.091147 | 0.091457 | 0.092797 | 0.49x | 0.90x | 0.90x | 0.88x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.199650 | 0.425763 | 0.272805 | 0.254442 | 0.185892 | 0.47x | 0.73x | 0.78x | 1.07x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1954295 bytes, sha256 `3f51c5979ad7b31947df482932d401e1d64dee1afb315ec63a636b52942365d2`) |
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
| host loadavg | 1.93 2.95 2.84 2/1994 735 |
| cpu frequency | 5447.284 MHz |
| instrument floor | 0.000829 s (empty C process, best of 9) |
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
| 16000000 | 0.006682 | 0.007005 | 0.007756 | 8.830e-08 | 0.014868 | 0.015458 | 0.015816 | 8.640e-08 | 0.006686 | 0.006860 | 0.007374 | 3.412e-08 | 0.004864 | 0.004938 | 0.005726 | 6.581e-08 | 0.005218 | 0.005419 | 0.006129 | 9.728e-08 | 0.45x | 1.02x | 1.42x | 1.29x |
| 64000000 | 0.024643 | 0.025433 | 0.025529 | 1.178e-07 | 0.056641 | 0.057037 | 0.058239 | 3.214e-07 | 0.023630 | 0.024231 | 0.024619 | 1.214e-07 | 0.016042 | 0.017490 | 0.019459 | 1.138e-06 | 0.016848 | 0.018420 | 0.019524 | 7.109e-07 | 0.45x | 1.05x | 1.45x | 1.38x |
| 256000000 | 0.098109 | 0.098833 | 0.099892 | 3.495e-07 | 0.222845 | 0.231449 | 0.232793 | 1.145e-05 | 0.091349 | 0.091929 | 0.094294 | 8.735e-07 | 0.065929 | 0.067240 | 0.079090 | 1.717e-05 | 0.068560 | 0.069121 | 0.070614 | 4.306e-07 | 0.43x | 1.08x | 1.47x | 1.43x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001603 | 0.001680 | 0.002132 | 2.830e-08 | 0.001430 | 0.001585 | 0.001857 | 1.721e-08 | 0.001567 | 0.001576 | 0.001603 | 1.145e-10 | 0.001468 | 0.001573 | 0.001706 | 4.393e-09 | 0.001634 | 0.001755 | 0.001901 | 4.388e-09 | 1.06x | 1.07x | 1.07x | 0.96x |
| 4096 | 0.003375 | 0.003461 | 0.003883 | 3.501e-08 | 0.003236 | 0.003291 | 0.003519 | 6.328e-09 | 0.003129 | 0.003297 | 0.003454 | 8.735e-09 | 0.003149 | 0.003252 | 0.003334 | 3.951e-09 | 0.003597 | 0.003697 | 0.003782 | 4.216e-09 | 1.05x | 1.05x | 1.06x | 0.94x |
| 16384 | 0.010119 | 0.010465 | 0.012205 | 6.667e-07 | 0.009796 | 0.010132 | 0.011128 | 1.542e-07 | 0.009770 | 0.009879 | 0.013706 | 2.158e-06 | 0.009828 | 0.009971 | 0.015574 | 4.606e-06 | 0.011352 | 0.011565 | 0.017131 | 4.145e-06 | 1.03x | 1.06x | 1.05x | 0.90x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003899 | 0.004091 | 0.004293 | 2.111e-08 | 0.015882 | 0.016041 | 0.016141 | 5.506e-09 | 0.004978 | 0.005174 | 0.005339 | 9.214e-09 | 0.003279 | 0.003532 | 0.003811 | 1.671e-08 | 0.003486 | 0.003695 | 0.003996 | 2.734e-08 | 0.26x | 0.79x | 1.16x | 1.11x |
| 400000 | 0.012970 | 0.013243 | 0.014084 | 1.022e-07 | 0.060953 | 0.061559 | 0.062518 | 1.655e-07 | 0.018177 | 0.018533 | 0.019790 | 1.876e-07 | 0.011419 | 0.011701 | 0.012905 | 2.605e-07 | 0.011218 | 0.011666 | 0.012253 | 1.431e-07 | 0.22x | 0.71x | 1.13x | 1.14x |
| 1600000 | 0.050550 | 0.050895 | 0.051964 | 2.336e-07 | 0.242569 | 0.243470 | 0.244340 | 3.014e-07 | 0.070223 | 0.070897 | 0.072178 | 4.937e-07 | 0.044931 | 0.045676 | 0.048323 | 9.317e-07 | 0.043475 | 0.044435 | 0.045394 | 2.449e-07 | 0.21x | 0.72x | 1.11x | 1.15x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005335 | 0.005484 | 0.005870 | 4.022e-08 | 0.011084 | 0.011422 | 0.012042 | 1.033e-07 | 0.005876 | 0.005987 | 0.007323 | 2.612e-07 | 0.006060 | 0.006292 | 0.006747 | 5.581e-08 | 0.005998 | 0.006080 | 0.006692 | 5.255e-08 | 0.48x | 0.92x | 0.87x | 0.90x |
| 2000000 | 0.020160 | 0.021321 | 0.022863 | 5.188e-07 | 0.041915 | 0.042090 | 0.043154 | 2.229e-07 | 0.022726 | 0.023411 | 0.025379 | 9.925e-07 | 0.022580 | 0.023146 | 0.023999 | 1.980e-07 | 0.022190 | 0.023035 | 0.024402 | 5.127e-07 | 0.51x | 0.91x | 0.92x | 0.93x |
| 8000000 | 0.080137 | 0.082028 | 0.082485 | 5.262e-07 | 0.166863 | 0.168274 | 0.168963 | 4.382e-07 | 0.089376 | 0.091147 | 0.094092 | 2.552e-06 | 0.090165 | 0.091457 | 0.092338 | 4.362e-07 | 0.090696 | 0.092797 | 0.093693 | 9.377e-07 | 0.49x | 0.90x | 0.90x | 0.88x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008288 | 0.009002 | 0.009342 | 1.057e-07 | 0.020126 | 0.020764 | 0.021159 | 9.420e-08 | 0.013480 | 0.013618 | 0.013844 | 1.273e-08 | 0.012473 | 0.012700 | 0.013009 | 3.008e-08 | 0.007250 | 0.007352 | 0.008015 | 5.017e-08 | 0.43x | 0.66x | 0.71x | 1.22x |
| 800000 | 0.035989 | 0.039029 | 0.039943 | 1.459e-06 | 0.087259 | 0.090288 | 0.090731 | 1.631e-06 | 0.056526 | 0.057397 | 0.058377 | 2.818e-07 | 0.052014 | 0.053839 | 0.054381 | 8.804e-07 | 0.032695 | 0.033838 | 0.034283 | 2.588e-07 | 0.43x | 0.68x | 0.72x | 1.15x |
| 3200000 | 0.187287 | 0.199650 | 0.214430 | 8.273e-05 | 0.411450 | 0.425763 | 0.457725 | 2.505e-04 | 0.263396 | 0.272805 | 0.287977 | 5.843e-05 | 0.244952 | 0.254442 | 0.270943 | 4.186e-05 | 0.168860 | 0.185892 | 0.225857 | 2.744e-04 | 0.47x | 0.73x | 0.78x | 1.07x |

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
| empty-process floor | control | control | 0.000874, 0.000900, 0.000961, 0.001186, 0.001117, 0.000872, 0.000971, 0.000829, 0.001020 | 0.000829 | 0.000961 | 0.001186 | 1.272e-08 |
| literal_search | 16000000 | talma | 0.007005, 0.006934, 0.007060, 0.007756, 0.006845, 0.007174, 0.007304, 0.006884, 0.006682 | 0.006682 | 0.007005 | 0.007756 | 8.830e-08 |
| literal_search | 16000000 | talma-parent | 0.006772, 0.006439, 0.006642, 0.006840, 0.006424, 0.006542, 0.006462, 0.007340, 0.006444 | 0.006424 | 0.006542 | 0.007340 | 7.909e-08 |
| literal_search | 16000000 | c0 | 0.015765, 0.015408, 0.015458, 0.015577, 0.015021, 0.015816, 0.015410, 0.015530, 0.014868 | 0.014868 | 0.015458 | 0.015816 | 8.640e-08 |
| literal_search | 16000000 | c2 | 0.006860, 0.006802, 0.006686, 0.007374, 0.006911, 0.006966, 0.006928, 0.006790, 0.006810 | 0.006686 | 0.006860 | 0.007374 | 3.412e-08 |
| literal_search | 16000000 | clang | 0.004969, 0.005726, 0.004938, 0.004915, 0.004995, 0.005118, 0.004864, 0.004885, 0.004872 | 0.004864 | 0.004938 | 0.005726 | 6.581e-08 |
| literal_search | 16000000 | rust | 0.006038, 0.005218, 0.005240, 0.005419, 0.005406, 0.005703, 0.005425, 0.005412, 0.006129 | 0.005218 | 0.005419 | 0.006129 | 9.728e-08 |
| literal_search | 64000000 | talma | 0.025529, 0.025433, 0.025440, 0.025054, 0.024801, 0.024643, 0.024807, 0.025505, 0.025520 | 0.024643 | 0.025433 | 0.025529 | 1.178e-07 |
| literal_search | 64000000 | talma-parent | 0.024480, 0.023943, 0.025165, 0.024350, 0.024329, 0.025133, 0.025256, 0.025933, 0.025385 | 0.023943 | 0.025133 | 0.025933 | 3.636e-07 |
| literal_search | 64000000 | c0 | 0.057520, 0.056866, 0.056982, 0.058239, 0.056641, 0.058149, 0.057037, 0.057863, 0.056901 | 0.056641 | 0.057037 | 0.058239 | 3.214e-07 |
| literal_search | 64000000 | c2 | 0.024401, 0.023630, 0.023901, 0.024231, 0.024386, 0.023665, 0.024619, 0.023837, 0.024447 | 0.023630 | 0.024231 | 0.024619 | 1.214e-07 |
| literal_search | 64000000 | clang | 0.016082, 0.016042, 0.019459, 0.017490, 0.018017, 0.016652, 0.018439, 0.016922, 0.017820 | 0.016042 | 0.017490 | 0.019459 | 1.138e-06 |
| literal_search | 64000000 | rust | 0.018420, 0.017673, 0.018206, 0.017204, 0.016848, 0.018531, 0.019329, 0.019524, 0.018580 | 0.016848 | 0.018420 | 0.019524 | 7.109e-07 |
| literal_search | 256000000 | talma | 0.099578, 0.099061, 0.098680, 0.099557, 0.098199, 0.098109, 0.099892, 0.098833, 0.098596 | 0.098109 | 0.098833 | 0.099892 | 3.495e-07 |
| literal_search | 256000000 | talma-parent | 0.098677, 0.096014, 0.096906, 0.099840, 0.100156, 0.099669, 0.098275, 0.098247, 0.097163 | 0.096014 | 0.098275 | 0.100156 | 1.810e-06 |
| literal_search | 256000000 | c0 | 0.232793, 0.231123, 0.231430, 0.225113, 0.231449, 0.232128, 0.232674, 0.222845, 0.231825 | 0.222845 | 0.231449 | 0.232793 | 1.145e-05 |
| literal_search | 256000000 | c2 | 0.091450, 0.092839, 0.094294, 0.091929, 0.091734, 0.091349, 0.092776, 0.093057, 0.091455 | 0.091349 | 0.091929 | 0.094294 | 8.735e-07 |
| literal_search | 256000000 | clang | 0.073484, 0.067240, 0.069448, 0.068756, 0.079090, 0.066187, 0.066469, 0.066552, 0.065929 | 0.065929 | 0.067240 | 0.079090 | 1.717e-05 |
| literal_search | 256000000 | rust | 0.069117, 0.068860, 0.069121, 0.068560, 0.069407, 0.070614, 0.068728, 0.069535, 0.070290 | 0.068560 | 0.069121 | 0.070614 | 4.306e-07 |
| dir_walk | 1024 | talma | 0.001873, 0.001680, 0.001761, 0.001674, 0.002132, 0.001941, 0.001641, 0.001622, 0.001603 | 0.001603 | 0.001680 | 0.002132 | 2.830e-08 |
| dir_walk | 1024 | talma-parent | 0.001673, 0.001620, 0.001586, 0.001647, 0.001592, 0.001587, 0.001589, 0.001676, 0.001589 | 0.001586 | 0.001592 | 0.001676 | 1.286e-09 |
| dir_walk | 1024 | c0 | 0.001584, 0.001857, 0.001430, 0.001463, 0.001614, 0.001586, 0.001585, 0.001583, 0.001803 | 0.001430 | 0.001585 | 0.001857 | 1.721e-08 |
| dir_walk | 1024 | c2 | 0.001573, 0.001589, 0.001569, 0.001603, 0.001583, 0.001572, 0.001567, 0.001576, 0.001580 | 0.001567 | 0.001576 | 0.001603 | 1.145e-10 |
| dir_walk | 1024 | clang | 0.001587, 0.001706, 0.001468, 0.001566, 0.001573, 0.001592, 0.001471, 0.001567, 0.001579 | 0.001468 | 0.001573 | 0.001706 | 4.393e-09 |
| dir_walk | 1024 | rust | 0.001755, 0.001901, 0.001729, 0.001634, 0.001758, 0.001785, 0.001743, 0.001754, 0.001803 | 0.001634 | 0.001755 | 0.001901 | 4.388e-09 |
| dir_walk | 4096 | talma | 0.003676, 0.003883, 0.003461, 0.003442, 0.003390, 0.003846, 0.003481, 0.003375, 0.003408 | 0.003375 | 0.003461 | 0.003883 | 3.501e-08 |
| dir_walk | 4096 | talma-parent | 0.003415, 0.003406, 0.003346, 0.003288, 0.003521, 0.003115, 0.003148, 0.003282, 0.003257 | 0.003115 | 0.003288 | 0.003521 | 1.493e-08 |
| dir_walk | 4096 | c0 | 0.003276, 0.003284, 0.003236, 0.003303, 0.003250, 0.003293, 0.003519, 0.003291, 0.003351 | 0.003236 | 0.003291 | 0.003519 | 6.328e-09 |
| dir_walk | 4096 | c2 | 0.003332, 0.003240, 0.003454, 0.003280, 0.003297, 0.003355, 0.003129, 0.003260, 0.003429 | 0.003129 | 0.003297 | 0.003454 | 8.735e-09 |
| dir_walk | 4096 | clang | 0.003252, 0.003331, 0.003149, 0.003334, 0.003272, 0.003206, 0.003163, 0.003271, 0.003208 | 0.003149 | 0.003252 | 0.003334 | 3.951e-09 |
| dir_walk | 4096 | rust | 0.003628, 0.003701, 0.003728, 0.003782, 0.003597, 0.003606, 0.003684, 0.003697, 0.003781 | 0.003597 | 0.003697 | 0.003782 | 4.216e-09 |
| dir_walk | 16384 | talma | 0.011627, 0.010465, 0.012205, 0.010264, 0.010119, 0.011996, 0.010206, 0.010133, 0.011456 | 0.010119 | 0.010465 | 0.012205 | 6.667e-07 |
| dir_walk | 16384 | talma-parent | 0.011100, 0.010353, 0.009978, 0.010503, 0.010028, 0.009963, 0.010620, 0.010078, 0.010314 | 0.009963 | 0.010314 | 0.011100 | 1.245e-07 |
| dir_walk | 16384 | c0 | 0.009796, 0.009971, 0.009931, 0.009942, 0.011128, 0.010132, 0.010163, 0.010456, 0.010528 | 0.009796 | 0.010132 | 0.011128 | 1.542e-07 |
| dir_walk | 16384 | c2 | 0.013076, 0.011640, 0.010224, 0.009802, 0.009817, 0.013706, 0.009879, 0.009841, 0.009770 | 0.009770 | 0.009879 | 0.013706 | 2.158e-06 |
| dir_walk | 16384 | clang | 0.010250, 0.009971, 0.009967, 0.009828, 0.010356, 0.009962, 0.009914, 0.015574, 0.014751 | 0.009828 | 0.009971 | 0.015574 | 4.606e-06 |
| dir_walk | 16384 | rust | 0.011565, 0.011352, 0.014507, 0.011493, 0.011807, 0.011415, 0.017131, 0.015180, 0.011461 | 0.011352 | 0.011565 | 0.017131 | 4.145e-06 |
| json_filter | 100000 | talma | 0.003899, 0.003945, 0.004293, 0.004214, 0.004091, 0.004184, 0.003906, 0.003943, 0.004206 | 0.003899 | 0.004091 | 0.004293 | 2.111e-08 |
| json_filter | 100000 | talma-parent | 0.003998, 0.003978, 0.003967, 0.004063, 0.004075, 0.003785, 0.004059, 0.004115, 0.004022 | 0.003785 | 0.004022 | 0.004115 | 8.240e-09 |
| json_filter | 100000 | c0 | 0.015882, 0.015985, 0.016041, 0.015939, 0.016059, 0.016073, 0.015978, 0.016060, 0.016141 | 0.015882 | 0.016041 | 0.016141 | 5.506e-09 |
| json_filter | 100000 | c2 | 0.005245, 0.005195, 0.005073, 0.005165, 0.005174, 0.005137, 0.005339, 0.004978, 0.005198 | 0.004978 | 0.005174 | 0.005339 | 9.214e-09 |
| json_filter | 100000 | clang | 0.003532, 0.003508, 0.003526, 0.003596, 0.003600, 0.003279, 0.003575, 0.003811, 0.003519 | 0.003279 | 0.003532 | 0.003811 | 1.671e-08 |
| json_filter | 100000 | rust | 0.003695, 0.003583, 0.003907, 0.003996, 0.003571, 0.003750, 0.003516, 0.003757, 0.003486 | 0.003486 | 0.003695 | 0.003996 | 2.734e-08 |
| json_filter | 400000 | talma | 0.013418, 0.012970, 0.013114, 0.013405, 0.014084, 0.013154, 0.013453, 0.012999, 0.013243 | 0.012970 | 0.013243 | 0.014084 | 1.022e-07 |
| json_filter | 400000 | talma-parent | 0.013745, 0.013387, 0.013629, 0.013497, 0.013529, 0.013420, 0.014105, 0.013236, 0.013352 | 0.013236 | 0.013497 | 0.014105 | 5.961e-08 |
| json_filter | 400000 | c0 | 0.061502, 0.061559, 0.062518, 0.061331, 0.061471, 0.060953, 0.061910, 0.061654, 0.061795 | 0.060953 | 0.061559 | 0.062518 | 1.655e-07 |
| json_filter | 400000 | c2 | 0.018177, 0.018524, 0.019790, 0.018831, 0.018561, 0.018471, 0.018828, 0.018445, 0.018533 | 0.018177 | 0.018533 | 0.019790 | 1.876e-07 |
| json_filter | 400000 | clang | 0.012086, 0.011419, 0.011665, 0.011496, 0.012905, 0.012692, 0.011956, 0.011465, 0.011701 | 0.011419 | 0.011701 | 0.012905 | 2.605e-07 |
| json_filter | 400000 | rust | 0.011296, 0.011978, 0.012087, 0.011666, 0.011514, 0.012253, 0.011218, 0.011433, 0.012217 | 0.011218 | 0.011666 | 0.012253 | 1.431e-07 |
| json_filter | 1600000 | talma | 0.050873, 0.051772, 0.050678, 0.051353, 0.050832, 0.050895, 0.050550, 0.051584, 0.051964 | 0.050550 | 0.050895 | 0.051964 | 2.336e-07 |
| json_filter | 1600000 | talma-parent | 0.050554, 0.051079, 0.050824, 0.050725, 0.051097, 0.050448, 0.049975, 0.051214, 0.050140 | 0.049975 | 0.050725 | 0.051214 | 1.665e-07 |
| json_filter | 1600000 | c0 | 0.243177, 0.243732, 0.243869, 0.244340, 0.243691, 0.242579, 0.243470, 0.243467, 0.242569 | 0.242569 | 0.243470 | 0.244340 | 3.014e-07 |
| json_filter | 1600000 | c2 | 0.070910, 0.070223, 0.070440, 0.071840, 0.071861, 0.072178, 0.070897, 0.070529, 0.070325 | 0.070223 | 0.070897 | 0.072178 | 4.937e-07 |
| json_filter | 1600000 | clang | 0.045554, 0.045686, 0.048323, 0.045676, 0.045638, 0.045304, 0.046484, 0.046781, 0.044931 | 0.044931 | 0.045676 | 0.048323 | 9.317e-07 |
| json_filter | 1600000 | rust | 0.045394, 0.044550, 0.044270, 0.043475, 0.044502, 0.044435, 0.044200, 0.044081, 0.044811 | 0.043475 | 0.044435 | 0.045394 | 2.449e-07 |
| expr_interp | 500000 | talma | 0.005504, 0.005849, 0.005870, 0.005367, 0.005343, 0.005374, 0.005484, 0.005664, 0.005335 | 0.005335 | 0.005484 | 0.005870 | 4.022e-08 |
| expr_interp | 500000 | talma-parent | 0.005341, 0.005815, 0.005866, 0.005919, 0.005613, 0.005336, 0.005690, 0.005709, 0.006139 | 0.005336 | 0.005709 | 0.006139 | 6.097e-08 |
| expr_interp | 500000 | c0 | 0.011422, 0.011831, 0.012042, 0.011198, 0.011298, 0.011742, 0.011727, 0.011084, 0.011176 | 0.011084 | 0.011422 | 0.012042 | 1.033e-07 |
| expr_interp | 500000 | c2 | 0.005887, 0.005876, 0.007323, 0.006161, 0.005931, 0.005912, 0.006481, 0.007020, 0.005987 | 0.005876 | 0.005987 | 0.007323 | 2.612e-07 |
| expr_interp | 500000 | clang | 0.006060, 0.006068, 0.006302, 0.006292, 0.006747, 0.006079, 0.006404, 0.006650, 0.006200 | 0.006060 | 0.006292 | 0.006747 | 5.581e-08 |
| expr_interp | 500000 | rust | 0.005998, 0.006080, 0.006061, 0.006108, 0.006001, 0.006692, 0.006291, 0.006065, 0.006486 | 0.005998 | 0.006080 | 0.006692 | 5.255e-08 |
| expr_interp | 2000000 | talma | 0.020657, 0.020711, 0.021392, 0.021321, 0.021441, 0.020798, 0.020160, 0.021337, 0.022863 | 0.020160 | 0.021321 | 0.022863 | 5.188e-07 |
| expr_interp | 2000000 | talma-parent | 0.020948, 0.021292, 0.020755, 0.022240, 0.020317, 0.020785, 0.020465, 0.021812, 0.021027 | 0.020317 | 0.020948 | 0.022240 | 3.443e-07 |
| expr_interp | 2000000 | c0 | 0.043154, 0.042069, 0.041972, 0.042082, 0.043089, 0.041915, 0.042649, 0.042090, 0.042827 | 0.041915 | 0.042090 | 0.043154 | 2.229e-07 |
| expr_interp | 2000000 | c2 | 0.023411, 0.022726, 0.023010, 0.025379, 0.025273, 0.023536, 0.024873, 0.023009, 0.023096 | 0.022726 | 0.023411 | 0.025379 | 9.925e-07 |
| expr_interp | 2000000 | clang | 0.023146, 0.023465, 0.022646, 0.023457, 0.022580, 0.022625, 0.023999, 0.023209, 0.023033 | 0.022580 | 0.023146 | 0.023999 | 1.980e-07 |
| expr_interp | 2000000 | rust | 0.023035, 0.024133, 0.024402, 0.023311, 0.022213, 0.023085, 0.023012, 0.022190, 0.022672 | 0.022190 | 0.023035 | 0.024402 | 5.127e-07 |
| expr_interp | 8000000 | talma | 0.082174, 0.082204, 0.082080, 0.081274, 0.082028, 0.081272, 0.080137, 0.082485, 0.080898 | 0.080137 | 0.082028 | 0.082485 | 5.262e-07 |
| expr_interp | 8000000 | talma-parent | 0.082912, 0.081953, 0.082421, 0.081704, 0.081315, 0.081775, 0.082607, 0.082279, 0.083050 | 0.081315 | 0.082279 | 0.083050 | 3.018e-07 |
| expr_interp | 8000000 | c0 | 0.168274, 0.168503, 0.167482, 0.168646, 0.168963, 0.167869, 0.168647, 0.167430, 0.166863 | 0.166863 | 0.168274 | 0.168963 | 4.382e-07 |
| expr_interp | 8000000 | c2 | 0.090399, 0.090772, 0.092989, 0.092970, 0.089504, 0.094092, 0.091147, 0.089376, 0.092741 | 0.089376 | 0.091147 | 0.094092 | 2.552e-06 |
| expr_interp | 8000000 | clang | 0.091157, 0.091491, 0.092338, 0.091066, 0.090165, 0.092151, 0.091769, 0.090589, 0.091457 | 0.090165 | 0.091457 | 0.092338 | 4.362e-07 |
| expr_interp | 8000000 | rust | 0.090696, 0.092797, 0.091412, 0.093334, 0.091841, 0.091485, 0.092927, 0.093066, 0.093693 | 0.090696 | 0.092797 | 0.093693 | 9.377e-07 |
| sort_map | 200000 | talma | 0.008383, 0.009002, 0.009075, 0.009342, 0.008848, 0.008907, 0.009116, 0.009055, 0.008288 | 0.008288 | 0.009002 | 0.009342 | 1.057e-07 |
| sort_map | 200000 | talma-parent | 0.009135, 0.009706, 0.008489, 0.008315, 0.009145, 0.008847, 0.009665, 0.008269, 0.008222 | 0.008222 | 0.008847 | 0.009706 | 3.013e-07 |
| sort_map | 200000 | c0 | 0.020739, 0.021159, 0.021106, 0.020764, 0.020811, 0.020840, 0.020126, 0.020366, 0.020658 | 0.020126 | 0.020764 | 0.021159 | 9.420e-08 |
| sort_map | 200000 | c2 | 0.013633, 0.013730, 0.013618, 0.013484, 0.013480, 0.013607, 0.013599, 0.013748, 0.013844 | 0.013480 | 0.013618 | 0.013844 | 1.273e-08 |
| sort_map | 200000 | clang | 0.012902, 0.012549, 0.013009, 0.012695, 0.012492, 0.012700, 0.012473, 0.012823, 0.012752 | 0.012473 | 0.012700 | 0.013009 | 3.008e-08 |
| sort_map | 200000 | rust | 0.007352, 0.007306, 0.007351, 0.007370, 0.007411, 0.007250, 0.007258, 0.007555, 0.008015 | 0.007250 | 0.007352 | 0.008015 | 5.017e-08 |
| sort_map | 800000 | talma | 0.039377, 0.037205, 0.038891, 0.035989, 0.038721, 0.039943, 0.039029, 0.039567, 0.039505 | 0.035989 | 0.039029 | 0.039943 | 1.459e-06 |
| sort_map | 800000 | talma-parent | 0.038552, 0.039544, 0.037767, 0.039673, 0.035594, 0.038876, 0.038112, 0.038731, 0.038944 | 0.035594 | 0.038731 | 0.039673 | 1.326e-06 |
| sort_map | 800000 | c0 | 0.089498, 0.087259, 0.090595, 0.090402, 0.090731, 0.090249, 0.087427, 0.090288, 0.090425 | 0.087259 | 0.090288 | 0.090731 | 1.631e-06 |
| sort_map | 800000 | c2 | 0.057397, 0.058377, 0.057376, 0.057894, 0.056767, 0.057636, 0.056526, 0.057304, 0.057759 | 0.056526 | 0.057397 | 0.058377 | 2.818e-07 |
| sort_map | 800000 | clang | 0.053839, 0.054237, 0.054218, 0.052014, 0.052538, 0.054069, 0.054381, 0.052177, 0.052485 | 0.052014 | 0.053839 | 0.054381 | 8.804e-07 |
| sort_map | 800000 | rust | 0.033900, 0.034191, 0.034059, 0.034283, 0.032695, 0.033838, 0.033326, 0.033196, 0.033264 | 0.032695 | 0.033838 | 0.034283 | 2.588e-07 |
| sort_map | 3200000 | talma | 0.208712, 0.214097, 0.189932, 0.198367, 0.187287, 0.203269, 0.199650, 0.214430, 0.197694 | 0.187287 | 0.199650 | 0.214430 | 8.273e-05 |
| sort_map | 3200000 | talma-parent | 0.182019, 0.199358, 0.180811, 0.199086, 0.195474, 0.213524, 0.198877, 0.196449, 0.205960 | 0.180811 | 0.198877 | 0.213524 | 9.507e-05 |
| sort_map | 3200000 | c0 | 0.417314, 0.425763, 0.431743, 0.411450, 0.457725, 0.448927, 0.424913, 0.421229, 0.453568 | 0.411450 | 0.425763 | 0.457725 | 2.505e-04 |
| sort_map | 3200000 | c2 | 0.269291, 0.287977, 0.279913, 0.269263, 0.271662, 0.272805, 0.263396, 0.282743, 0.282730 | 0.263396 | 0.272805 | 0.287977 | 5.843e-05 |
| sort_map | 3200000 | clang | 0.270943, 0.251677, 0.256301, 0.255432, 0.244952, 0.253957, 0.253285, 0.257368, 0.254442 | 0.244952 | 0.254442 | 0.270943 | 4.186e-05 |
| sort_map | 3200000 | rust | 0.190646, 0.168860, 0.191809, 0.225857, 0.188904, 0.185892, 0.173036, 0.174161, 0.171267 | 0.168860 | 0.185892 | 0.225857 | 2.744e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.006542 | 0.007005 | 0.000463 | +7.08% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025133 | 0.025433 | 0.000300 | +1.19% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.098275 | 0.098833 | 0.000558 | +0.57% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001592 | 0.001680 | 0.000088 | +5.53% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003288 | 0.003461 | 0.000173 | +5.26% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010314 | 0.010465 | 0.000151 | +1.46% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.004022 | 0.004091 | 0.000069 | +1.72% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013497 | 0.013243 | -0.000254 | -1.88% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.050725 | 0.050895 | 0.000170 | +0.34% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005709 | 0.005484 | -0.000225 | -3.94% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020948 | 0.021321 | 0.000373 | +1.78% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.082279 | 0.082028 | -0.000251 | -0.31% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008847 | 0.009002 | 0.000155 | +1.75% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038731 | 0.039029 | 0.000298 | +0.77% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.198877 | 0.199650 | 0.000773 | +0.39% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.63x; 64000000->256000000: 3.89x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.06x; 4096->16384: 3.02x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.24x; 400000->1600000: 3.84x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.89x; 2000000->8000000: 3.85x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.34x; 800000->3200000: 5.12x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251436 | 251444 | 251764 | 252000 | 252004 | 252296 |
| dir_walk | 16384 | 21172 | 21172 | 21172 | 21172 | 21172 | 21176 |
| json_filter | 1600000 | 107300 | 107296 | 107552 | 107556 | 107556 | 108168 |
| expr_interp | 8000000 | 501508 | 501448 | 501764 | 501760 | 502000 | 502360 |
| sort_map | 3200000 | 26432 | 26500 | 27068 | 26764 | 26764 | 27376 |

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
| literal_search | 256000000 (buffer bytes) | 0.361420 | 0.085549 | 0.091929 | 0.067240 | 3.93x | 5.38x | 4.22x | 3.66x | 1.24x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010902 | 0.011306 | 0.009879 | 0.009971 | 1.10x | 1.09x | 0.96x | 1.04x | 0.98x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.154750 | 0.054107 | 0.070897 | 0.045676 | 2.18x | 3.39x | 2.86x | 3.04x | 1.22x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.366826 | 0.098465 | 0.091147 | 0.091457 | 4.02x | 4.01x | 3.73x | 4.47x | 1.06x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.381852 | 0.283424 | 0.272805 | 0.254442 | 1.40x | 1.50x | 1.35x | 1.91x | 1.52x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.024154 | 0.024564 | 0.025322 | 1.284e-07 | 0.006113 | 0.006349 | 0.006543 | 2.211e-08 | 3.58x | 4.97x | 3.87x | 3.51x | 1.17x |
| 64000000 | 0.089222 | 0.091732 | 0.093227 | 2.148e-06 | 0.020721 | 0.021864 | 0.024958 | 1.801e-06 | 3.79x | 5.24x | 4.20x | 3.61x | 1.19x |
| 256000000 | 0.358580 | 0.361420 | 0.369084 | 1.338e-05 | 0.083245 | 0.085549 | 0.087597 | 2.465e-06 | 3.93x | 5.38x | 4.22x | 3.66x | 1.24x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001634 | 0.001660 | 0.001942 | 1.124e-08 | 0.001559 | 0.001773 | 0.001861 | 9.767e-09 | 1.05x | 1.06x | 0.94x | 0.99x | 1.01x |
| 4096 | 0.003341 | 0.003442 | 0.003759 | 1.181e-08 | 0.003632 | 0.003704 | 0.003773 | 2.542e-09 | 1.04x | 1.06x | 0.93x | 0.99x | 1.00x |
| 16384 | 0.010520 | 0.010902 | 0.015329 | 2.905e-06 | 0.011201 | 0.011306 | 0.017120 | 4.200e-06 | 1.10x | 1.09x | 0.96x | 1.04x | 0.98x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.010061 | 0.010256 | 0.010342 | 9.035e-09 | 0.004137 | 0.004200 | 0.004377 | 6.122e-09 | 1.98x | 2.90x | 2.44x | 2.51x | 1.14x |
| 400000 | 0.038807 | 0.039098 | 0.039764 | 9.191e-08 | 0.013729 | 0.014162 | 0.015069 | 1.329e-07 | 2.11x | 3.34x | 2.76x | 2.95x | 1.21x |
| 1600000 | 0.153765 | 0.154750 | 0.155605 | 4.010e-07 | 0.053477 | 0.054107 | 0.054895 | 2.012e-07 | 2.18x | 3.39x | 2.86x | 3.04x | 1.22x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.023518 | 0.023841 | 0.024991 | 2.128e-07 | 0.006512 | 0.006556 | 0.006815 | 1.436e-08 | 3.98x | 3.79x | 3.64x | 4.35x | 1.08x |
| 2000000 | 0.091835 | 0.092332 | 0.093965 | 4.647e-07 | 0.024599 | 0.025468 | 0.026476 | 3.502e-07 | 3.94x | 3.99x | 3.63x | 4.33x | 1.11x |
| 8000000 | 0.364598 | 0.366826 | 0.367809 | 7.119e-07 | 0.096408 | 0.098465 | 0.099477 | 6.978e-07 | 4.02x | 4.01x | 3.73x | 4.47x | 1.06x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.011422 | 0.011598 | 0.012612 | 1.271e-07 | 0.013531 | 0.013755 | 0.013903 | 2.034e-08 | 0.85x | 0.91x | 0.84x | 1.29x | 1.87x |
| 800000 | 0.054646 | 0.055899 | 0.059834 | 4.723e-06 | 0.056602 | 0.057691 | 0.058332 | 3.206e-07 | 0.97x | 1.04x | 0.97x | 1.43x | 1.70x |
| 3200000 | 0.352899 | 0.381852 | 0.456146 | 1.054e-03 | 0.274468 | 0.283424 | 0.312368 | 1.086e-04 | 1.40x | 1.50x | 1.35x | 1.91x | 1.52x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.024375, 0.024654, 0.025147, 0.024564, 0.024503, 0.024154, 0.024686, 0.025322, 0.024324 | 0.024154 | 0.024564 | 0.025322 | 1.284e-07 |
| literal_search | 16000000 | rust-safe | 0.006225, 0.006528, 0.006294, 0.006113, 0.006541, 0.006521, 0.006543, 0.006345, 0.006349 | 0.006113 | 0.006349 | 0.006543 | 2.211e-08 |
| literal_search | 64000000 | talma-safe | 0.089222, 0.091732, 0.093227, 0.092819, 0.090919, 0.089591, 0.092535, 0.092634, 0.089723 | 0.089222 | 0.091732 | 0.093227 | 2.148e-06 |
| literal_search | 64000000 | rust-safe | 0.020721, 0.021421, 0.024958, 0.021864, 0.022575, 0.023391, 0.024316, 0.021743, 0.021626 | 0.020721 | 0.021864 | 0.024958 | 1.801e-06 |
| literal_search | 256000000 | talma-safe | 0.360717, 0.361420, 0.367862, 0.369084, 0.359382, 0.360832, 0.358580, 0.362052, 0.366716 | 0.358580 | 0.361420 | 0.369084 | 1.338e-05 |
| literal_search | 256000000 | rust-safe | 0.084898, 0.087457, 0.086179, 0.085549, 0.083342, 0.084838, 0.083245, 0.087597, 0.087240 | 0.083245 | 0.085549 | 0.087597 | 2.465e-06 |
| dir_walk | 1024 | talma-safe | 0.001646, 0.001643, 0.001634, 0.001660, 0.001761, 0.001644, 0.001942, 0.001795, 0.001852 | 0.001634 | 0.001660 | 0.001942 | 1.124e-08 |
| dir_walk | 1024 | rust-safe | 0.001828, 0.001774, 0.001757, 0.001773, 0.001861, 0.001584, 0.001559, 0.001678, 0.001789 | 0.001559 | 0.001773 | 0.001861 | 9.767e-09 |
| dir_walk | 4096 | talma-safe | 0.003759, 0.003476, 0.003435, 0.003442, 0.003341, 0.003423, 0.003480, 0.003443, 0.003438 | 0.003341 | 0.003442 | 0.003759 | 1.181e-08 |
| dir_walk | 4096 | rust-safe | 0.003745, 0.003646, 0.003632, 0.003663, 0.003640, 0.003739, 0.003773, 0.003739, 0.003704 | 0.003632 | 0.003704 | 0.003773 | 2.542e-09 |
| dir_walk | 16384 | talma-safe | 0.010902, 0.012846, 0.010520, 0.011324, 0.014480, 0.010858, 0.010769, 0.015329, 0.010763 | 0.010520 | 0.010902 | 0.015329 | 2.905e-06 |
| dir_walk | 16384 | rust-safe | 0.011288, 0.017120, 0.011306, 0.011201, 0.011244, 0.011240, 0.015332, 0.012057, 0.011795 | 0.011201 | 0.011306 | 0.017120 | 4.200e-06 |
| json_filter | 100000 | talma-safe | 0.010122, 0.010273, 0.010157, 0.010342, 0.010338, 0.010325, 0.010247, 0.010256, 0.010061 | 0.010061 | 0.010256 | 0.010342 | 9.035e-09 |
| json_filter | 100000 | rust-safe | 0.004140, 0.004137, 0.004210, 0.004266, 0.004377, 0.004288, 0.004200, 0.004144, 0.004152 | 0.004137 | 0.004200 | 0.004377 | 6.122e-09 |
| json_filter | 400000 | talma-safe | 0.038976, 0.039026, 0.039042, 0.038807, 0.039270, 0.039535, 0.039764, 0.039561, 0.039098 | 0.038807 | 0.039098 | 0.039764 | 9.191e-08 |
| json_filter | 400000 | rust-safe | 0.014181, 0.014323, 0.013729, 0.013826, 0.015069, 0.014162, 0.014202, 0.013947, 0.014140 | 0.013729 | 0.014162 | 0.015069 | 1.329e-07 |
| json_filter | 1600000 | talma-safe | 0.154136, 0.155605, 0.154173, 0.154862, 0.155528, 0.154384, 0.155419, 0.153765, 0.154750 | 0.153765 | 0.154750 | 0.155605 | 4.010e-07 |
| json_filter | 1600000 | rust-safe | 0.054257, 0.054768, 0.054107, 0.053477, 0.053839, 0.054544, 0.054895, 0.054014, 0.053765 | 0.053477 | 0.054107 | 0.054895 | 2.012e-07 |
| expr_interp | 500000 | talma-safe | 0.023788, 0.023566, 0.023992, 0.023518, 0.024991, 0.024273, 0.023809, 0.023841, 0.024588 | 0.023518 | 0.023841 | 0.024991 | 2.128e-07 |
| expr_interp | 500000 | rust-safe | 0.006607, 0.006556, 0.006534, 0.006778, 0.006815, 0.006540, 0.006512, 0.006514, 0.006780 | 0.006512 | 0.006556 | 0.006815 | 1.436e-08 |
| expr_interp | 2000000 | talma-safe | 0.093602, 0.093965, 0.092128, 0.092332, 0.092925, 0.091835, 0.092560, 0.092209, 0.092168 | 0.091835 | 0.092332 | 0.093965 | 4.647e-07 |
| expr_interp | 2000000 | rust-safe | 0.025944, 0.026476, 0.026213, 0.024599, 0.025970, 0.024936, 0.025468, 0.025331, 0.025116 | 0.024599 | 0.025468 | 0.026476 | 3.502e-07 |
| expr_interp | 8000000 | talma-safe | 0.366916, 0.366826, 0.367809, 0.367039, 0.364598, 0.367053, 0.366824, 0.366283, 0.366112 | 0.364598 | 0.366826 | 0.367809 | 7.119e-07 |
| expr_interp | 8000000 | rust-safe | 0.099056, 0.099067, 0.099477, 0.096408, 0.098399, 0.098240, 0.098324, 0.098465, 0.098958 | 0.096408 | 0.098465 | 0.099477 | 6.978e-07 |
| sort_map | 200000 | talma-safe | 0.011799, 0.011544, 0.011501, 0.012612, 0.011621, 0.011422, 0.011477, 0.011598, 0.012024 | 0.011422 | 0.011598 | 0.012612 | 1.271e-07 |
| sort_map | 200000 | rust-safe | 0.013755, 0.013829, 0.013901, 0.013790, 0.013531, 0.013540, 0.013903, 0.013565, 0.013638 | 0.013531 | 0.013755 | 0.013903 | 2.034e-08 |
| sort_map | 800000 | talma-safe | 0.059834, 0.055899, 0.059254, 0.059274, 0.055162, 0.054646, 0.055091, 0.054683, 0.059254 | 0.054646 | 0.055899 | 0.059834 | 4.723e-06 |
| sort_map | 800000 | rust-safe | 0.057413, 0.058232, 0.056850, 0.057691, 0.058332, 0.058034, 0.057280, 0.056602, 0.057843 | 0.056602 | 0.057691 | 0.058332 | 3.206e-07 |
| sort_map | 3200000 | talma-safe | 0.456146, 0.352899, 0.381852, 0.355557, 0.419764, 0.366048, 0.411300, 0.374075, 0.408593 | 0.352899 | 0.381852 | 0.456146 | 1.054e-03 |
| sort_map | 3200000 | rust-safe | 0.280458, 0.283424, 0.280698, 0.285663, 0.291885, 0.312368, 0.284561, 0.274468, 0.279114 | 0.274468 | 0.283424 | 0.312368 | 1.086e-04 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267776 | 252284 | 251764 | 252000 | 252004 | 251436 | 252296 |
| dir_walk | 16384 | 21176 | 21180 | 21172 | 21172 | 21172 | 21172 | 21176 |
| json_filter | 1600000 | 107308 | 108216 | 107552 | 107556 | 107556 | 107300 | 108168 |
| expr_interp | 8000000 | 501516 | 502064 | 501764 | 501760 | 502000 | 501508 | 502360 |
| sort_map | 3200000 | 26512 | 27372 | 27068 | 26764 | 26764 | 26432 | 27376 |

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
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.098833 | 0.091929 | 0.067240 | 0.069121 (raw Rust) | 1.08x | 1.47x | 1.43x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.010465 | 0.009879 | 0.009971 | 0.011565 (raw Rust) | 1.06x | 1.05x | 0.90x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.050895 | 0.070897 | 0.045676 | 0.044435 (raw Rust) | 0.72x | 1.11x | 1.15x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.082028 | 0.091147 | 0.091457 | 0.092797 (raw Rust) | 0.90x | 0.90x | 0.88x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.199650 | 0.272805 | 0.254442 | 0.185892 (raw Rust) | 0.73x | 0.78x | 1.07x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.361420 | 0.091929 | 0.067240 | 0.085549 (safe Rust) | 3.93x | 5.38x | 4.22x | Safe Talma/raw Talma 3.66x; Safe Rust/raw Rust 1.24x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.010902 | 0.009879 | 0.009971 | 0.011306 (safe Rust) | 1.10x | 1.09x | 0.96x | Safe Talma/raw Talma 1.04x; Safe Rust/raw Rust 0.98x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.154750 | 0.070897 | 0.045676 | 0.054107 (safe Rust) | 2.18x | 3.39x | 2.86x | Safe Talma/raw Talma 3.04x; Safe Rust/raw Rust 1.22x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.366826 | 0.091147 | 0.091457 | 0.098465 (safe Rust) | 4.02x | 4.01x | 3.73x | Safe Talma/raw Talma 4.47x; Safe Rust/raw Rust 1.06x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.381852 | 0.272805 | 0.254442 | 0.283424 (safe Rust) | 1.40x | 1.50x | 1.35x | Safe Talma/raw Talma 1.91x; Safe Rust/raw Rust 1.52x |

## Workload Callgrind preflight

Tier `match-drop-placement` preflight at the smallest workload sizes with parent `tier/borrow-alias-rule` and the child working tree. Parent materialized at `/tmp/mdp/parent` from `git archive tier/borrow-alias-rule current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/mdp/parent`; both sides use `assembler/target/release/talma_assembler` (assembler source unchanged).

Parent compiler was built from `/tmp/mdp/parent/current/frozen.clif` (1,948,549 bytes, sha256 `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab`); child compiler was built from `current/frozen.clif` (1,954,295 bytes, sha256 `3f51c5979ad7b31947df482932d401e1d64dee1afb315ec63a636b52942365d2`) using the assembler binary above. Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/mdp/parent/stdlib/lib`, `/tmp/mdp/parent/collections/lib`, and `/tmp/mdp/parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/mdp/preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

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
