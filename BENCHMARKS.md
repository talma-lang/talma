# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1649346 bytes, sha256 `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.214067 s (min 0.211359 s, max 0.256222 s, population variance 3.179e-04), peak RSS 137504 KiB, interposer malloc/free/live/requested bytes 3037733/37378/3000355/107843400. Scaling medians: single-file single M=250=0.005549 s, single M=500=0.012077 s, single M=1000=0.032534 s; modules modules K=10 per=25=0.005429 s, modules K=20 per=25=0.010537 s, modules K=40 per=25=0.025192 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.214067 |
| self-compile peak RSS (KiB) | 137504 |
| self-compile malloc count | 3037733 |
| self-compile free count | 37378 |
| self-compile live count | 3000355 |
| self-compile requested bytes | 107843400 |
| single M=250 median (s) | 0.005549 |
| single M=500 median (s) | 0.012077 |
| single M=1000 median (s) | 0.032534 |
| modules K=10 per=25 median (s) | 0.005429 |
| modules K=20 per=25 median (s) | 0.010537 |
| modules K=40 per=25 median (s) | 0.025192 |
| seed | `current/frozen.clif` (1649346 bytes, sha256 `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa`) |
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
| seed size | 1649346 bytes |
| seed sha256 | `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 3.23 1.74 1.39 5/4770 3490 |
| cpu frequency | 5296.611 MHz |
| empty-process floor | 0.000578 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/h2-digit-fuse-work/parent/current/frozen.clif` |
| parent source | /tmp/h2-digit-fuse-work/parent/current/src/compiler.talma |
| parent lib | /tmp/h2-digit-fuse-work/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-5_rny2lb/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3741205845 | 3741322482 | 116637 | +0.0031% | `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa` | `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa` |
| single M=250 | 86537207 | 86548121 | 10914 | +0.0126% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 243987812 | 244008726 | 20914 | +0.0086% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 797063063 | 797103977 | 40914 | +0.0051% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 79956692 | 79967606 | 10914 | +0.0136% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 183570362 | 183591276 | 20914 | +0.0114% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 526745357 | 526786271 | 40914 | +0.0078% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.211359 | 0.214067 | 0.256222 | 3.179e-04 | 1649346 | `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 137504 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3037733 free=37378 live=3000355 requested_bytes=107843400`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 137504 |
| malloc count | 3037733 |
| free count | 37378 |
| live count | 3000355 |
| requested bytes | 107843400 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005218 | 0.005549 | 0.005665 | 1.974e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011498 | 0.012077 | 0.012681 | 1.372e-07 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.18x |
| single M=1000 | 1000 | 0.031912 | 0.032534 | 0.034471 | 9.198e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.69x |

Step median ratios: single M=250->single M=500: 2.18x; single M=500->single M=1000: 2.69x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005160 | 0.005429 | 0.005960 | 7.144e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010360 | 0.010537 | 0.010967 | 4.674e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.94x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.023842 | 0.025192 | 0.026417 | 8.244e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.39x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.94x; modules K=20 per=25->modules K=40 per=25: 2.39x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1649346 bytes, sha256 `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa`).
Controlled-input self-compile: parent compiler built from `/tmp/h2-digit-fuse-work/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.001192, 0.000711, 0.000633, 0.000807, 0.000591, 0.000630, 0.000587, 0.000733, 0.000578 | 0.000578 | 0.000633 | 0.001192 | 3.341e-08 |
| self-compile | child | 0.256222, 0.254287, 0.232308, 0.243345, 0.213994, 0.214067, 0.213434, 0.212504, 0.211359 | 0.211359 | 0.214067 | 0.256222 | 3.179e-04 |
| self-compile | parent | 0.205647, 0.205852, 0.205846, 0.207643, 0.207774, 0.208515, 0.204009, 0.208972, 0.208673 | 0.204009 | 0.207643 | 0.208972 | 2.602e-06 |
| controlled-input self-compile | child | 0.256222, 0.254287, 0.232308, 0.243345, 0.213994, 0.214067, 0.213434, 0.212504, 0.211359 | 0.211359 | 0.214067 | 0.256222 | 3.179e-04 |
| controlled-input self-compile | parent | 0.216004, 0.212673, 0.213241, 0.212510, 0.211957, 0.214350, 0.213445, 0.212582, 0.215368 | 0.211957 | 0.213241 | 0.216004 | 1.711e-06 |
| single M=250 | child | 0.005372, 0.005218, 0.005665, 0.005590, 0.005369, 0.005599, 0.005408, 0.005602, 0.005549 | 0.005218 | 0.005549 | 0.005665 | 1.974e-08 |
| single M=250 | parent | 0.005685, 0.005406, 0.005344, 0.005679, 0.005283, 0.005139, 0.005805, 0.005417, 0.005267 | 0.005139 | 0.005406 | 0.005805 | 4.511e-08 |
| single M=500 | child | 0.011498, 0.011822, 0.011602, 0.012017, 0.012555, 0.012198, 0.012077, 0.012082, 0.012681 | 0.011498 | 0.012077 | 0.012681 | 1.372e-07 |
| single M=500 | parent | 0.012284, 0.012222, 0.012039, 0.012352, 0.012413, 0.012790, 0.011869, 0.011754, 0.012112 | 0.011754 | 0.012222 | 0.012790 | 8.512e-08 |
| single M=1000 | child | 0.032626, 0.032227, 0.032458, 0.032005, 0.031912, 0.034471, 0.034107, 0.032534, 0.034220 | 0.031912 | 0.032534 | 0.034471 | 9.198e-07 |
| single M=1000 | parent | 0.031788, 0.032585, 0.031386, 0.032250, 0.033050, 0.032095, 0.033565, 0.032784, 0.034173 | 0.031386 | 0.032585 | 0.034173 | 6.827e-07 |
| modules K=10 per=25 | child | 0.005176, 0.005960, 0.005233, 0.005160, 0.005845, 0.005475, 0.005311, 0.005429, 0.005464 | 0.005160 | 0.005429 | 0.005960 | 7.144e-08 |
| modules K=10 per=25 | parent | 0.004744, 0.004972, 0.005115, 0.005131, 0.005157, 0.005140, 0.005469, 0.005178, 0.005190 | 0.004744 | 0.005140 | 0.005469 | 3.280e-08 |
| modules K=20 per=25 | child | 0.010497, 0.010381, 0.010731, 0.010952, 0.010613, 0.010537, 0.010360, 0.010441, 0.010967 | 0.010360 | 0.010537 | 0.010967 | 4.674e-08 |
| modules K=20 per=25 | parent | 0.010686, 0.010606, 0.010721, 0.010942, 0.010588, 0.010296, 0.010594, 0.010881, 0.010234 | 0.010234 | 0.010606 | 0.010942 | 4.912e-08 |
| modules K=40 per=25 | child | 0.025036, 0.024092, 0.023842, 0.024695, 0.025875, 0.026417, 0.025192, 0.026238, 0.026264 | 0.023842 | 0.025192 | 0.026417 | 8.244e-07 |
| modules K=40 per=25 | parent | 0.025898, 0.024735, 0.026766, 0.024987, 0.025496, 0.025161, 0.024702, 0.025328, 0.025712 | 0.024702 | 0.025328 | 0.026766 | 3.754e-07 |

## Parent-versus-child delta

Parent seed `/tmp/h2-digit-fuse-work/parent/current/frozen.clif` (1608373 bytes, sha256 `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1`), parent source `/tmp/h2-digit-fuse-work/parent/current/src/compiler.talma`, parent lib `/tmp/h2-digit-fuse-work/parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.207643 | 0.214067 | 0.006424 | +3.09% |
| controlled-input self-compile median wall time (s) | 0.213241 | 0.214067 | 0.000826 | +0.39% |
| self-compile peak RSS (KiB) | 134864 | 137504 | 2640 | +1.96% |
| own-source compiler source bytes | 810320 | 826202 | 15882 | +1.96% |
| own-source CLIF bytes | 1608373 | 1649346 | 40973 | +2.55% |
| compiler .text bytes | 338463 | 347703 | 9240 | +2.73% |
| self-compile malloc | 2964128 | 3037733 | 73605 | +2.48% |
| self-compile free | 36828 | 37378 | 550 | +1.49% |
| self-compile live | 2927300 | 3000355 | 73055 | +2.50% |
| self-compile requested_bytes | 105527432 | 107843400 | 2315968 | +2.19% |
| single M=250 median (s) | 0.005406 | 0.005549 | 0.000143 | +2.65% |
| single M=500 median (s) | 0.012222 | 0.012077 | -0.000145 | -1.19% |
| single M=1000 median (s) | 0.032585 | 0.032534 | -0.000051 | -0.16% |
| modules K=10 per=25 median (s) | 0.005140 | 0.005429 | 0.000289 | +5.62% |
| modules K=20 per=25 median (s) | 0.010606 | 0.010537 | -0.000069 | -0.65% |
| modules K=40 per=25 median (s) | 0.025328 | 0.025192 | -0.000136 | -0.54% |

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
| literal_search | 256000000 (buffer bytes) | 0.098743 | 0.231586 | 0.092990 | 0.200796 | 0.43x | 1.06x | 0.49x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.009952 | 0.009718 | 0.009762 | 0.014720 | 1.02x | 1.02x | 0.68x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.061189 | 0.251527 | 0.070393 | 0.050650 | 0.24x | 0.87x | 1.21x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.087361 | 0.166788 | 0.091237 | 0.098536 | 0.52x | 0.96x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.178143 | 0.393970 | 0.255533 | 0.257867 | 0.45x | 0.70x | 0.69x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1649346 bytes, sha256 `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa`) |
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
| instrument floor | 0.000574 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/h2-digit-fuse-work/parent/current/frozen.clif` (1608373 bytes, sha256 `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/h2-digit-fuse-work/parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent workload root | `/tmp/h2-digit-fuse-work/parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/h2-digit-fuse-work/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/h2-digit-fuse-work/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/h2-digit-fuse-work/parent/benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| expr_interp | parent | `/tmp/h2-digit-fuse-work/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/h2-digit-fuse-work/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006796 | 0.007160 | 0.007644 | 1.012e-07 | 0.015095 | 0.015537 | 0.017499 | 5.648e-07 | 0.006412 | 0.006726 | 0.008101 | 2.533e-07 | 0.013816 | 0.014105 | 0.016069 | 4.942e-07 | 0.46x | 1.06x | 0.51x |
| 64000000 | 0.024395 | 0.025647 | 0.027406 | 7.365e-07 | 0.056917 | 0.058299 | 0.062154 | 2.940e-06 | 0.023718 | 0.024582 | 0.026420 | 6.526e-07 | 0.050962 | 0.051616 | 0.053140 | 5.020e-07 | 0.44x | 1.04x | 0.50x |
| 256000000 | 0.095544 | 0.098743 | 0.102174 | 4.072e-06 | 0.223439 | 0.231586 | 0.237710 | 2.227e-05 | 0.091713 | 0.092990 | 0.094671 | 1.005e-06 | 0.198513 | 0.200796 | 0.206371 | 6.502e-06 | 0.43x | 1.06x | 0.49x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001469 | 0.001524 | 0.001893 | 2.012e-08 | 0.001394 | 0.001439 | 0.001596 | 2.815e-09 | 0.001363 | 0.001443 | 0.001528 | 2.164e-09 | 0.001602 | 0.001645 | 0.001844 | 4.844e-09 | 1.06x | 1.06x | 0.93x |
| 4096 | 0.003086 | 0.003116 | 0.004105 | 9.716e-08 | 0.002820 | 0.002999 | 0.003145 | 7.615e-09 | 0.002927 | 0.003066 | 0.003195 | 4.651e-09 | 0.003504 | 0.003527 | 0.003582 | 6.444e-10 | 1.04x | 1.02x | 0.88x |
| 16384 | 0.009684 | 0.009952 | 0.013966 | 1.652e-06 | 0.009494 | 0.009718 | 0.009812 | 1.100e-08 | 0.009410 | 0.009762 | 0.011053 | 3.125e-07 | 0.012297 | 0.014720 | 0.016807 | 2.261e-06 | 1.02x | 1.02x | 0.68x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003927 | 0.004144 | 0.004385 | 1.871e-08 | 0.015669 | 0.016999 | 0.019926 | 1.949e-06 | 0.005439 | 0.006077 | 0.007222 | 4.370e-07 | 0.004116 | 0.004304 | 0.004780 | 3.055e-08 | 0.24x | 0.68x | 0.96x |
| 400000 | 0.015662 | 0.016016 | 0.017553 | 3.284e-07 | 0.063516 | 0.065614 | 0.068299 | 2.914e-06 | 0.018256 | 0.019637 | 0.032049 | 2.886e-05 | 0.013213 | 0.014198 | 0.016629 | 1.024e-06 | 0.24x | 0.82x | 1.13x |
| 1600000 | 0.060008 | 0.061189 | 0.067511 | 6.544e-06 | 0.242763 | 0.251527 | 0.263680 | 3.576e-05 | 0.070093 | 0.070393 | 0.071001 | 8.576e-08 | 0.049664 | 0.050650 | 0.053288 | 1.175e-06 | 0.24x | 0.87x | 1.21x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005687 | 0.006220 | 0.007157 | 2.114e-07 | 0.010856 | 0.011518 | 0.011856 | 9.127e-08 | 0.006121 | 0.006703 | 0.008117 | 2.646e-07 | 0.006803 | 0.007145 | 0.007696 | 7.415e-08 | 0.54x | 0.93x | 0.87x |
| 2000000 | 0.021576 | 0.022728 | 0.025228 | 9.691e-07 | 0.041534 | 0.042559 | 0.043686 | 4.984e-07 | 0.021776 | 0.023258 | 0.023736 | 3.884e-07 | 0.024181 | 0.024959 | 0.025878 | 2.343e-07 | 0.53x | 0.98x | 0.91x |
| 8000000 | 0.085506 | 0.087361 | 0.092640 | 3.757e-06 | 0.165930 | 0.166788 | 0.167096 | 1.359e-07 | 0.089615 | 0.091237 | 0.092987 | 1.426e-06 | 0.096139 | 0.098536 | 0.100873 | 1.374e-06 | 0.52x | 0.96x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008045 | 0.008402 | 0.009158 | 1.223e-07 | 0.019609 | 0.020598 | 0.020769 | 1.168e-07 | 0.013269 | 0.013320 | 0.013886 | 5.155e-08 | 0.013030 | 0.013685 | 0.013987 | 1.197e-07 | 0.41x | 0.63x | 0.61x |
| 800000 | 0.035497 | 0.037663 | 0.039108 | 1.143e-06 | 0.085982 | 0.088479 | 0.091415 | 3.139e-06 | 0.055353 | 0.056203 | 0.058262 | 1.263e-06 | 0.055109 | 0.055992 | 0.057534 | 9.821e-07 | 0.43x | 0.67x | 0.67x |
| 3200000 | 0.177490 | 0.178143 | 0.196403 | 3.278e-05 | 0.392170 | 0.393970 | 0.405471 | 2.281e-05 | 0.249763 | 0.255533 | 0.263538 | 1.306e-05 | 0.254009 | 0.257867 | 0.265031 | 9.925e-06 | 0.45x | 0.70x | 0.69x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000772, 0.000888, 0.000744, 0.000574, 0.000622, 0.000615, 0.000577, 0.000619, 0.000575 | 0.000574 | 0.000619 | 0.000888 | 1.089e-08 |
| literal_search | 16000000 | talma | 0.006829, 0.006963, 0.007460, 0.007630, 0.007145, 0.007644, 0.006796, 0.007538, 0.007160 | 0.006796 | 0.007160 | 0.007644 | 1.012e-07 |
| literal_search | 16000000 | talma-parent | 0.006862, 0.007765, 0.007139, 0.007157, 0.007585, 0.007567, 0.007019, 0.007118, 0.007059 | 0.006862 | 0.007139 | 0.007765 | 8.407e-08 |
| literal_search | 16000000 | c0 | 0.015342, 0.015095, 0.016838, 0.015653, 0.017499, 0.015497, 0.015589, 0.015364, 0.015537 | 0.015095 | 0.015537 | 0.017499 | 5.648e-07 |
| literal_search | 16000000 | c2 | 0.006790, 0.006452, 0.006412, 0.006442, 0.006822, 0.006581, 0.008101, 0.006726, 0.007179 | 0.006412 | 0.006726 | 0.008101 | 2.533e-07 |
| literal_search | 16000000 | rust | 0.013816, 0.013946, 0.014105, 0.013896, 0.013819, 0.014684, 0.016069, 0.014998, 0.014399 | 0.013816 | 0.014105 | 0.016069 | 4.942e-07 |
| literal_search | 64000000 | talma | 0.024811, 0.026499, 0.025306, 0.027406, 0.025994, 0.025647, 0.026245, 0.024395, 0.025441 | 0.024395 | 0.025647 | 0.027406 | 7.365e-07 |
| literal_search | 64000000 | talma-parent | 0.026097, 0.024584, 0.025848, 0.024676, 0.025478, 0.025561, 0.026259, 0.025352, 0.024216 | 0.024216 | 0.025478 | 0.026259 | 4.466e-07 |
| literal_search | 64000000 | c0 | 0.058299, 0.057802, 0.058801, 0.056917, 0.057056, 0.061110, 0.058265, 0.060207, 0.062154 | 0.056917 | 0.058299 | 0.062154 | 2.940e-06 |
| literal_search | 64000000 | c2 | 0.025246, 0.024582, 0.024664, 0.023990, 0.023791, 0.026420, 0.024049, 0.023718, 0.024783 | 0.023718 | 0.024582 | 0.026420 | 6.526e-07 |
| literal_search | 64000000 | rust | 0.052340, 0.050962, 0.051259, 0.051616, 0.052814, 0.053140, 0.051232, 0.051588, 0.052093 | 0.050962 | 0.051616 | 0.053140 | 5.020e-07 |
| literal_search | 256000000 | talma | 0.098856, 0.100537, 0.100923, 0.096482, 0.098427, 0.095544, 0.102174, 0.098743, 0.097529 | 0.095544 | 0.098743 | 0.102174 | 4.072e-06 |
| literal_search | 256000000 | talma-parent | 0.097002, 0.100444, 0.098842, 0.096798, 0.104374, 0.098792, 0.107631, 0.101543, 0.103082 | 0.096798 | 0.100444 | 0.107631 | 1.149e-05 |
| literal_search | 256000000 | c0 | 0.237710, 0.237217, 0.228302, 0.224741, 0.232774, 0.231586, 0.232127, 0.227925, 0.223439 | 0.223439 | 0.231586 | 0.237710 | 2.227e-05 |
| literal_search | 256000000 | c2 | 0.092711, 0.092858, 0.094153, 0.094671, 0.091713, 0.092990, 0.094329, 0.093602, 0.091813 | 0.091713 | 0.092990 | 0.094671 | 1.005e-06 |
| literal_search | 256000000 | rust | 0.201444, 0.206371, 0.203897, 0.203374, 0.200796, 0.199163, 0.198561, 0.200008, 0.198513 | 0.198513 | 0.200796 | 0.206371 | 6.502e-06 |
| dir_walk | 1024 | talma | 0.001777, 0.001554, 0.001492, 0.001476, 0.001469, 0.001893, 0.001635, 0.001524, 0.001493 | 0.001469 | 0.001524 | 0.001893 | 2.012e-08 |
| dir_walk | 1024 | talma-parent | 0.001471, 0.001441, 0.001456, 0.001422, 0.001424, 0.001426, 0.001577, 0.001428, 0.001407 | 0.001407 | 0.001428 | 0.001577 | 2.340e-09 |
| dir_walk | 1024 | c0 | 0.001439, 0.001461, 0.001435, 0.001394, 0.001445, 0.001596, 0.001447, 0.001433, 0.001435 | 0.001394 | 0.001439 | 0.001596 | 2.815e-09 |
| dir_walk | 1024 | c2 | 0.001443, 0.001514, 0.001467, 0.001427, 0.001528, 0.001363, 0.001435, 0.001453, 0.001425 | 0.001363 | 0.001443 | 0.001528 | 2.164e-09 |
| dir_walk | 1024 | rust | 0.001622, 0.001654, 0.001689, 0.001649, 0.001844, 0.001645, 0.001602, 0.001636, 0.001604 | 0.001602 | 0.001645 | 0.001844 | 4.844e-09 |
| dir_walk | 4096 | talma | 0.004105, 0.003124, 0.003121, 0.003086, 0.003099, 0.003169, 0.003108, 0.003116, 0.003102 | 0.003086 | 0.003116 | 0.004105 | 9.716e-08 |
| dir_walk | 4096 | talma-parent | 0.003098, 0.003106, 0.003267, 0.003127, 0.003101, 0.003155, 0.003132, 0.003091, 0.003445 | 0.003091 | 0.003127 | 0.003445 | 1.209e-08 |
| dir_walk | 4096 | c0 | 0.002999, 0.003075, 0.003072, 0.002973, 0.003145, 0.002966, 0.002820, 0.002992, 0.003059 | 0.002820 | 0.002999 | 0.003145 | 7.615e-09 |
| dir_walk | 4096 | c2 | 0.003066, 0.003070, 0.003095, 0.003061, 0.003072, 0.003195, 0.003028, 0.002927, 0.003001 | 0.002927 | 0.003066 | 0.003195 | 4.651e-09 |
| dir_walk | 4096 | rust | 0.003517, 0.003527, 0.003504, 0.003543, 0.003568, 0.003582, 0.003540, 0.003518, 0.003507 | 0.003504 | 0.003527 | 0.003582 | 6.444e-10 |
| dir_walk | 16384 | talma | 0.013966, 0.010081, 0.009763, 0.009712, 0.010535, 0.010072, 0.009952, 0.009824, 0.009684 | 0.009684 | 0.009952 | 0.013966 | 1.652e-06 |
| dir_walk | 16384 | talma-parent | 0.009792, 0.009722, 0.009745, 0.009931, 0.009692, 0.009678, 0.009602, 0.009709, 0.009689 | 0.009602 | 0.009709 | 0.009931 | 7.464e-09 |
| dir_walk | 16384 | c0 | 0.009494, 0.009642, 0.009812, 0.009718, 0.009740, 0.009595, 0.009787, 0.009552, 0.009754 | 0.009494 | 0.009718 | 0.009812 | 1.100e-08 |
| dir_walk | 16384 | c2 | 0.009941, 0.009410, 0.009439, 0.010005, 0.011053, 0.009762, 0.010814, 0.009762, 0.009476 | 0.009410 | 0.009762 | 0.011053 | 3.125e-07 |
| dir_walk | 16384 | rust | 0.012297, 0.016807, 0.016635, 0.016539, 0.013627, 0.014882, 0.014720, 0.014603, 0.013303 | 0.012297 | 0.014720 | 0.016807 | 2.261e-06 |
| json_filter | 100000 | talma | 0.004144, 0.004281, 0.004385, 0.004079, 0.004064, 0.004228, 0.004165, 0.003927, 0.003981 | 0.003927 | 0.004144 | 0.004385 | 1.871e-08 |
| json_filter | 100000 | talma-parent | 0.004922, 0.004928, 0.004976, 0.004878, 0.005127, 0.005261, 0.004899, 0.005173, 0.005389 | 0.004878 | 0.004976 | 0.005389 | 2.983e-08 |
| json_filter | 100000 | c0 | 0.015669, 0.016426, 0.019926, 0.018289, 0.019034, 0.016498, 0.018771, 0.016999, 0.016347 | 0.015669 | 0.016999 | 0.019926 | 1.949e-06 |
| json_filter | 100000 | c2 | 0.005456, 0.006077, 0.005534, 0.005439, 0.005580, 0.006365, 0.007120, 0.007222, 0.006468 | 0.005439 | 0.006077 | 0.007222 | 4.370e-07 |
| json_filter | 100000 | rust | 0.004386, 0.004116, 0.004281, 0.004354, 0.004242, 0.004780, 0.004304, 0.004219, 0.004338 | 0.004116 | 0.004304 | 0.004780 | 3.055e-08 |
| json_filter | 400000 | talma | 0.016522, 0.017553, 0.016268, 0.015675, 0.015765, 0.016402, 0.015763, 0.016016, 0.015662 | 0.015662 | 0.016016 | 0.017553 | 3.284e-07 |
| json_filter | 400000 | talma-parent | 0.020670, 0.019219, 0.022841, 0.025264, 0.021693, 0.021326, 0.021960, 0.019634, 0.020210 | 0.019219 | 0.021326 | 0.025264 | 3.026e-06 |
| json_filter | 400000 | c0 | 0.065614, 0.064436, 0.063682, 0.066189, 0.067991, 0.068299, 0.064086, 0.063516, 0.066701 | 0.063516 | 0.065614 | 0.068299 | 2.914e-06 |
| json_filter | 400000 | c2 | 0.026144, 0.029227, 0.029127, 0.032049, 0.019637, 0.018740, 0.018256, 0.018598, 0.018375 | 0.018256 | 0.019637 | 0.032049 | 2.886e-05 |
| json_filter | 400000 | rust | 0.013213, 0.013598, 0.015523, 0.013902, 0.013865, 0.014198, 0.015059, 0.014461, 0.016629 | 0.013213 | 0.014198 | 0.016629 | 1.024e-06 |
| json_filter | 1600000 | talma | 0.063609, 0.063845, 0.061189, 0.065021, 0.067511, 0.060008, 0.060205, 0.060012, 0.060245 | 0.060008 | 0.061189 | 0.067511 | 6.544e-06 |
| json_filter | 1600000 | talma-parent | 0.078554, 0.084091, 0.074701, 0.081356, 0.074248, 0.073478, 0.073508, 0.076907, 0.071327 | 0.071327 | 0.074701 | 0.084091 | 1.541e-05 |
| json_filter | 1600000 | c0 | 0.253689, 0.251527, 0.253107, 0.249528, 0.254808, 0.248363, 0.242763, 0.243382, 0.263680 | 0.242763 | 0.251527 | 0.263680 | 3.576e-05 |
| json_filter | 1600000 | c2 | 0.070688, 0.070100, 0.070393, 0.070321, 0.071001, 0.070556, 0.070706, 0.070093, 0.070195 | 0.070093 | 0.070393 | 0.071001 | 8.576e-08 |
| json_filter | 1600000 | rust | 0.050650, 0.050084, 0.051597, 0.051019, 0.049664, 0.050518, 0.053288, 0.052358, 0.050537 | 0.049664 | 0.050650 | 0.053288 | 1.175e-06 |
| expr_interp | 500000 | talma | 0.006449, 0.005958, 0.007157, 0.006463, 0.006220, 0.005718, 0.006513, 0.005748, 0.005687 | 0.005687 | 0.006220 | 0.007157 | 2.114e-07 |
| expr_interp | 500000 | talma-parent | 0.006337, 0.005785, 0.006379, 0.005990, 0.006003, 0.005921, 0.007123, 0.006978, 0.007165 | 0.005785 | 0.006337 | 0.007165 | 2.643e-07 |
| expr_interp | 500000 | c0 | 0.011856, 0.011820, 0.011447, 0.010856, 0.011223, 0.011742, 0.011309, 0.011518, 0.011573 | 0.010856 | 0.011518 | 0.011856 | 9.127e-08 |
| expr_interp | 500000 | c2 | 0.006623, 0.006669, 0.007034, 0.008117, 0.007024, 0.006607, 0.006121, 0.006703, 0.006725 | 0.006121 | 0.006703 | 0.008117 | 2.646e-07 |
| expr_interp | 500000 | rust | 0.007506, 0.007145, 0.007696, 0.007250, 0.007017, 0.006970, 0.007302, 0.006933, 0.006803 | 0.006803 | 0.007145 | 0.007696 | 7.415e-08 |
| expr_interp | 2000000 | talma | 0.023408, 0.021576, 0.022784, 0.022135, 0.022521, 0.022728, 0.022263, 0.025228, 0.023245 | 0.021576 | 0.022728 | 0.025228 | 9.691e-07 |
| expr_interp | 2000000 | talma-parent | 0.022882, 0.022577, 0.021769, 0.022327, 0.022224, 0.023339, 0.021743, 0.021140, 0.022316 | 0.021140 | 0.022316 | 0.023339 | 3.804e-07 |
| expr_interp | 2000000 | c0 | 0.042559, 0.043602, 0.041534, 0.042799, 0.042258, 0.042797, 0.041797, 0.042019, 0.043686 | 0.041534 | 0.042559 | 0.043686 | 4.984e-07 |
| expr_interp | 2000000 | c2 | 0.023258, 0.022207, 0.022696, 0.021776, 0.023483, 0.023572, 0.023736, 0.022981, 0.023328 | 0.021776 | 0.023258 | 0.023736 | 3.884e-07 |
| expr_interp | 2000000 | rust | 0.025280, 0.024959, 0.024322, 0.025168, 0.025260, 0.024820, 0.024946, 0.025878, 0.024181 | 0.024181 | 0.024959 | 0.025878 | 2.343e-07 |
| expr_interp | 8000000 | talma | 0.087361, 0.092640, 0.085914, 0.087947, 0.086980, 0.087945, 0.085506, 0.086915, 0.087906 | 0.085506 | 0.087361 | 0.092640 | 3.757e-06 |
| expr_interp | 8000000 | talma-parent | 0.089309, 0.086740, 0.087554, 0.086358, 0.087383, 0.088315, 0.086361, 0.087553, 0.086601 | 0.086358 | 0.087383 | 0.089309 | 8.609e-07 |
| expr_interp | 8000000 | c0 | 0.166426, 0.167096, 0.166912, 0.166788, 0.166412, 0.165930, 0.166180, 0.166910, 0.166841 | 0.165930 | 0.166788 | 0.167096 | 1.359e-07 |
| expr_interp | 8000000 | c2 | 0.092987, 0.091237, 0.089970, 0.091071, 0.090127, 0.089615, 0.092672, 0.092208, 0.092432 | 0.089615 | 0.091237 | 0.092987 | 1.426e-06 |
| expr_interp | 8000000 | rust | 0.098592, 0.098536, 0.098485, 0.099176, 0.098297, 0.100873, 0.098895, 0.097791, 0.096139 | 0.096139 | 0.098536 | 0.100873 | 1.374e-06 |
| sort_map | 200000 | talma | 0.008402, 0.008490, 0.008260, 0.008477, 0.008969, 0.008045, 0.009158, 0.008370, 0.008097 | 0.008045 | 0.008402 | 0.009158 | 1.223e-07 |
| sort_map | 200000 | talma-parent | 0.008075, 0.007975, 0.007987, 0.008123, 0.008034, 0.008955, 0.008141, 0.008339, 0.008114 | 0.007975 | 0.008114 | 0.008955 | 8.277e-08 |
| sort_map | 200000 | c0 | 0.020598, 0.020646, 0.019609, 0.020291, 0.020769, 0.020656, 0.020265, 0.020497, 0.020729 | 0.019609 | 0.020598 | 0.020769 | 1.168e-07 |
| sort_map | 200000 | c2 | 0.013830, 0.013288, 0.013481, 0.013551, 0.013886, 0.013293, 0.013320, 0.013269, 0.013305 | 0.013269 | 0.013320 | 0.013886 | 5.155e-08 |
| sort_map | 200000 | rust | 0.013987, 0.013979, 0.013913, 0.013030, 0.013221, 0.013385, 0.013685, 0.013765, 0.013223 | 0.013030 | 0.013685 | 0.013987 | 1.197e-07 |
| sort_map | 800000 | talma | 0.037663, 0.038737, 0.037017, 0.039108, 0.037107, 0.035497, 0.037021, 0.038290, 0.038570 | 0.035497 | 0.037663 | 0.039108 | 1.143e-06 |
| sort_map | 800000 | talma-parent | 0.035654, 0.037374, 0.038427, 0.038825, 0.038704, 0.038870, 0.035408, 0.035270, 0.037050 | 0.035270 | 0.037374 | 0.038870 | 2.056e-06 |
| sort_map | 800000 | c0 | 0.091415, 0.088788, 0.089188, 0.089350, 0.085982, 0.086075, 0.088479, 0.086411, 0.086514 | 0.085982 | 0.088479 | 0.091415 | 3.139e-06 |
| sort_map | 800000 | c2 | 0.058162, 0.055903, 0.058252, 0.055644, 0.055353, 0.055951, 0.056609, 0.058262, 0.056203 | 0.055353 | 0.056203 | 0.058262 | 1.263e-06 |
| sort_map | 800000 | rust | 0.055262, 0.057520, 0.055992, 0.055365, 0.055139, 0.057534, 0.056381, 0.057362, 0.055109 | 0.055109 | 0.055992 | 0.057534 | 9.821e-07 |
| sort_map | 3200000 | talma | 0.178253, 0.177950, 0.181660, 0.196403, 0.177765, 0.177490, 0.180208, 0.178143, 0.177810 | 0.177490 | 0.178143 | 0.196403 | 3.278e-05 |
| sort_map | 3200000 | talma-parent | 0.178530, 0.221909, 0.177099, 0.196050, 0.195211, 0.197597, 0.199997, 0.176944, 0.188313 | 0.176944 | 0.195211 | 0.221909 | 1.843e-04 |
| sort_map | 3200000 | c0 | 0.393592, 0.392170, 0.404750, 0.395516, 0.394046, 0.393945, 0.393346, 0.405471, 0.393970 | 0.392170 | 0.393970 | 0.405471 | 2.281e-05 |
| sort_map | 3200000 | c2 | 0.249763, 0.255541, 0.255533, 0.255804, 0.253045, 0.263538, 0.255943, 0.251631, 0.255199 | 0.249763 | 0.255533 | 0.263538 | 1.306e-05 |
| sort_map | 3200000 | rust | 0.255616, 0.257867, 0.255583, 0.257812, 0.261159, 0.254009, 0.258907, 0.265031, 0.259774 | 0.254009 | 0.257867 | 0.265031 | 9.925e-06 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007139 | 0.007160 | 0.000021 | +0.29% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025478 | 0.025647 | 0.000169 | +0.66% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.100444 | 0.098743 | -0.001701 | -1.69% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001428 | 0.001524 | 0.000096 | +6.72% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003127 | 0.003116 | -0.000011 | -0.35% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009709 | 0.009952 | 0.000243 | +2.50% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.004976 | 0.004144 | -0.000832 | -16.72% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.021326 | 0.016016 | -0.005310 | -24.90% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.074701 | 0.061189 | -0.013512 | -18.09% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006337 | 0.006220 | -0.000117 | -1.85% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022316 | 0.022728 | 0.000412 | +1.85% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087383 | 0.087361 | -0.000022 | -0.03% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008114 | 0.008402 | 0.000288 | +3.55% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.037374 | 0.037663 | 0.000289 | +0.77% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.195211 | 0.178143 | -0.017068 | -8.74% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.58x; 64000000->256000000: 3.85x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.04x; 4096->16384: 3.19x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.86x; 400000->1600000: 3.82x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.65x; 2000000->8000000: 3.84x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.48x; 800000->3200000: 4.73x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251180 | 251508 | 251764 | 252000 | 252340 |
| dir_walk | 16384 | 19440 | 19440 | 19184 | 19440 | 19184 |
| json_filter | 1600000 | 107112 | 107296 | 107688 | 107788 | 108060 |
| expr_interp | 8000000 | 501508 | 501432 | 501764 | 501820 | 502376 |
| sort_map | 3200000 | 26440 | 26444 | 27064 | 26764 | 27348 |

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
| T-W1 | semi-met | literal_search, 256000000 buffer bytes | 0.098743 | 1.06x | 0.49x |
| T-W2 | semi-met | dir_walk, 16384 generated files | 0.009952 | 1.02x | 0.68x |
| T-W3 | not met | json_filter, 1600000 JSON records | 0.061189 | 0.87x | 1.21x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.087361 | 0.96x | 0.89x |
| T-W5 | beat both | sort_map, 3200000 i64 elements | 0.178143 | 0.70x | 0.69x |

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
