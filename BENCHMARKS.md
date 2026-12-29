# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1686125 bytes, sha256 `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.222275 s (min 0.218382 s, max 0.226900 s, population variance 5.205e-06), peak RSS 141052 KiB, interposer malloc/free/live/requested bytes 3109425/37923/3071502/110119872. Scaling medians: single-file single M=250=0.005439 s, single M=500=0.011921 s, single M=1000=0.034027 s; modules modules K=10 per=25=0.005195 s, modules K=20 per=25=0.010523 s, modules K=40 per=25=0.025257 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.222275 |
| self-compile peak RSS (KiB) | 141052 |
| self-compile malloc count | 3109425 |
| self-compile free count | 37923 |
| self-compile live count | 3071502 |
| self-compile requested bytes | 110119872 |
| single M=250 median (s) | 0.005439 |
| single M=500 median (s) | 0.011921 |
| single M=1000 median (s) | 0.034027 |
| modules K=10 per=25 median (s) | 0.005195 |
| modules K=20 per=25 median (s) | 0.010523 |
| modules K=40 per=25 median (s) | 0.025257 |
| seed | `current/frozen.clif` (1686125 bytes, sha256 `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a`) |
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
| seed size | 1686125 bytes |
| seed sha256 | `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.49 1.89 1.74 1/4744 4864 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000889 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/h2-wordlit-parent/current/frozen.clif` |
| parent source | /tmp/h2-wordlit-parent/current/src/compiler.talma |
| parent lib | /tmp/h2-wordlit-parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-ielvagz_/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3858004895 | 3860122697 | 2117802 | +0.0549% | `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a` | `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a` |
| single M=250 | 86548121 | 86548141 | 20 | +0.0000% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 244008726 | 244008746 | 20 | +0.0000% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 797103977 | 797103997 | 20 | +0.0000% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 79967606 | 79967644 | 38 | +0.0000% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 183591276 | 183591334 | 58 | +0.0000% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 526786271 | 526786369 | 98 | +0.0000% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.218382 | 0.222275 | 0.226900 | 5.205e-06 | 1686125 | `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 141052 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3109425 free=37923 live=3071502 requested_bytes=110119872`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 141052 |
| malloc count | 3109425 |
| free count | 37923 |
| live count | 3071502 |
| requested bytes | 110119872 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005329 | 0.005439 | 0.005804 | 2.088e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011421 | 0.011921 | 0.012293 | 7.170e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.19x |
| single M=1000 | 1000 | 0.031998 | 0.034027 | 0.034265 | 6.656e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.85x |

Step median ratios: single M=250->single M=500: 2.19x; single M=500->single M=1000: 2.85x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005134 | 0.005195 | 0.005915 | 5.196e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010072 | 0.010523 | 0.010800 | 4.691e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.03x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024746 | 0.025257 | 0.025727 | 1.082e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.40x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.03x; modules K=20 per=25->modules K=40 per=25: 2.40x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1686125 bytes, sha256 `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a`).
Controlled-input self-compile: parent compiler built from `/tmp/h2-wordlit-parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000962, 0.000912, 0.000915, 0.000901, 0.000889, 0.000906, 0.000931, 0.000926, 0.000930 | 0.000889 | 0.000915 | 0.000962 | 4.023e-10 |
| self-compile | child | 0.222287, 0.220488, 0.222635, 0.222275, 0.226900, 0.219576, 0.223018, 0.222046, 0.218382 | 0.218382 | 0.222275 | 0.226900 | 5.205e-06 |
| self-compile | parent | 0.214975, 0.214440, 0.217176, 0.217724, 0.218477, 0.214782, 0.215542, 0.215606, 0.215903 | 0.214440 | 0.215606 | 0.218477 | 1.754e-06 |
| controlled-input self-compile | child | 0.222287, 0.220488, 0.222635, 0.222275, 0.226900, 0.219576, 0.223018, 0.222046, 0.218382 | 0.218382 | 0.222275 | 0.226900 | 5.205e-06 |
| controlled-input self-compile | parent | 0.218748, 0.221715, 0.220662, 0.226082, 0.221627, 0.221648, 0.223201, 0.221732, 0.221585 | 0.218748 | 0.221648 | 0.226082 | 3.439e-06 |
| single M=250 | child | 0.005593, 0.005536, 0.005534, 0.005436, 0.005344, 0.005439, 0.005341, 0.005804, 0.005329 | 0.005329 | 0.005439 | 0.005804 | 2.088e-08 |
| single M=250 | parent | 0.005465, 0.005889, 0.005556, 0.005457, 0.005436, 0.005920, 0.005452, 0.006024, 0.005851 | 0.005436 | 0.005556 | 0.006024 | 5.235e-08 |
| single M=500 | child | 0.011837, 0.011644, 0.011421, 0.012146, 0.012264, 0.012293, 0.011870, 0.011976, 0.011921 | 0.011421 | 0.011921 | 0.012293 | 7.170e-08 |
| single M=500 | parent | 0.012578, 0.012241, 0.012548, 0.012607, 0.012876, 0.012608, 0.012285, 0.012964, 0.011873 | 0.011873 | 0.012578 | 0.012964 | 9.932e-08 |
| single M=1000 | child | 0.034053, 0.034027, 0.034089, 0.033479, 0.034265, 0.034194, 0.032223, 0.033174, 0.031998 | 0.031998 | 0.034027 | 0.034265 | 6.656e-07 |
| single M=1000 | parent | 0.033794, 0.034610, 0.033217, 0.035483, 0.034876, 0.035058, 0.032511, 0.032951, 0.033052 | 0.032511 | 0.033794 | 0.035483 | 1.034e-06 |
| modules K=10 per=25 | child | 0.005304, 0.005204, 0.005175, 0.005188, 0.005134, 0.005195, 0.005227, 0.005915, 0.005195 | 0.005134 | 0.005195 | 0.005915 | 5.196e-08 |
| modules K=10 per=25 | parent | 0.005227, 0.005248, 0.005245, 0.005285, 0.005242, 0.005230, 0.005711, 0.005242, 0.005245 | 0.005227 | 0.005245 | 0.005711 | 2.164e-08 |
| modules K=20 per=25 | child | 0.010800, 0.010373, 0.010392, 0.010568, 0.010618, 0.010072, 0.010523, 0.010616, 0.010179 | 0.010072 | 0.010523 | 0.010800 | 4.691e-08 |
| modules K=20 per=25 | parent | 0.010105, 0.010052, 0.010061, 0.010155, 0.010004, 0.009983, 0.010584, 0.010330, 0.010205 | 0.009983 | 0.010105 | 0.010584 | 3.230e-08 |
| modules K=40 per=25 | child | 0.025636, 0.025727, 0.025449, 0.024824, 0.025320, 0.024746, 0.024933, 0.025257, 0.025095 | 0.024746 | 0.025257 | 0.025727 | 1.082e-07 |
| modules K=40 per=25 | parent | 0.024379, 0.024667, 0.024608, 0.025497, 0.025164, 0.025310, 0.025752, 0.025707, 0.024632 | 0.024379 | 0.025164 | 0.025752 | 2.404e-07 |

## Parent-versus-child delta

Parent seed `/tmp/h2-wordlit-parent/current/frozen.clif` (1649346 bytes, sha256 `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa`), parent source `/tmp/h2-wordlit-parent/current/src/compiler.talma`, parent lib `/tmp/h2-wordlit-parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.215606 | 0.222275 | 0.006669 | +3.09% |
| controlled-input self-compile median wall time (s) | 0.221648 | 0.222275 | 0.000627 | +0.28% |
| self-compile peak RSS (KiB) | 137264 | 141052 | 3788 | +2.76% |
| own-source compiler source bytes | 826202 | 843353 | 17151 | +2.08% |
| own-source CLIF bytes | 1649346 | 1686125 | 36779 | +2.23% |
| compiler .text bytes | 347703 | 356967 | 9264 | +2.66% |
| self-compile malloc | 3037731 | 3109425 | 71694 | +2.36% |
| self-compile free | 37376 | 37923 | 547 | +1.46% |
| self-compile live | 3000355 | 3071502 | 71147 | +2.37% |
| self-compile requested_bytes | 107843144 | 110119872 | 2276728 | +2.11% |
| single M=250 median (s) | 0.005556 | 0.005439 | -0.000117 | -2.11% |
| single M=500 median (s) | 0.012578 | 0.011921 | -0.000657 | -5.22% |
| single M=1000 median (s) | 0.033794 | 0.034027 | 0.000233 | +0.69% |
| modules K=10 per=25 median (s) | 0.005245 | 0.005195 | -0.000050 | -0.95% |
| modules K=20 per=25 median (s) | 0.010105 | 0.010523 | 0.000418 | +4.14% |
| modules K=40 per=25 median (s) | 0.025164 | 0.025257 | 0.000093 | +0.37% |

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
| literal_search | 256000000 (buffer bytes) | 0.095761 | 0.229373 | 0.092275 | 0.198410 | 0.42x | 1.04x | 0.48x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010204 | 0.011531 | 0.010694 | 0.011225 | 0.88x | 0.95x | 0.91x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.057373 | 0.241889 | 0.069958 | 0.050175 | 0.24x | 0.82x | 1.14x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.087126 | 0.167076 | 0.091639 | 0.098470 | 0.52x | 0.95x | 0.88x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.202238 | 0.414065 | 0.256460 | 0.261616 | 0.49x | 0.79x | 0.77x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1686125 bytes, sha256 `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a`) |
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
| instrument floor | 0.000832 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/h2-wordlit-parent/current/frozen.clif` (1649346 bytes, sha256 `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/h2-wordlit-parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent workload root | `/tmp/h2-wordlit-parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/h2-wordlit-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/h2-wordlit-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/h2-wordlit-parent/benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/h2-wordlit-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/h2-wordlit-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006355 | 0.006781 | 0.007641 | 1.541e-07 | 0.014752 | 0.015463 | 0.016439 | 2.439e-07 | 0.006552 | 0.006736 | 0.007023 | 1.707e-08 | 0.013410 | 0.013734 | 0.014058 | 3.495e-08 | 0.44x | 1.01x | 0.49x |
| 64000000 | 0.023895 | 0.024530 | 0.025429 | 2.800e-07 | 0.055872 | 0.056778 | 0.059093 | 1.301e-06 | 0.023719 | 0.024791 | 0.026954 | 9.213e-07 | 0.049520 | 0.050738 | 0.051999 | 4.961e-07 | 0.43x | 0.99x | 0.48x |
| 256000000 | 0.093827 | 0.095761 | 0.098284 | 1.845e-06 | 0.221605 | 0.229373 | 0.231645 | 1.222e-05 | 0.091626 | 0.092275 | 0.101699 | 9.269e-06 | 0.196985 | 0.198410 | 0.201354 | 1.468e-06 | 0.42x | 1.04x | 0.48x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001498 | 0.001601 | 0.002139 | 3.171e-08 | 0.001443 | 0.001560 | 0.001646 | 2.866e-09 | 0.001439 | 0.001547 | 0.001874 | 1.738e-08 | 0.001727 | 0.001744 | 0.001824 | 8.297e-10 | 1.03x | 1.03x | 0.92x |
| 4096 | 0.003092 | 0.003221 | 0.004326 | 1.263e-07 | 0.003147 | 0.003207 | 0.003274 | 1.616e-09 | 0.003145 | 0.003169 | 0.003319 | 3.232e-09 | 0.003618 | 0.003648 | 0.004034 | 1.727e-08 | 1.00x | 1.02x | 0.88x |
| 16384 | 0.009796 | 0.010204 | 0.013761 | 1.610e-06 | 0.009594 | 0.011531 | 0.014566 | 3.435e-06 | 0.009587 | 0.010694 | 0.014011 | 2.622e-06 | 0.011022 | 0.011225 | 0.012107 | 9.692e-08 | 0.88x | 0.95x | 0.91x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.004234 | 0.004256 | 0.004706 | 2.274e-08 | 0.015595 | 0.015925 | 0.016052 | 1.479e-08 | 0.005044 | 0.005102 | 0.005623 | 3.137e-08 | 0.003852 | 0.003962 | 0.004226 | 1.147e-08 | 0.27x | 0.83x | 1.07x |
| 400000 | 0.014751 | 0.015062 | 0.015372 | 4.685e-08 | 0.060015 | 0.061236 | 0.062542 | 6.276e-07 | 0.018034 | 0.018233 | 0.018953 | 6.769e-08 | 0.012696 | 0.013103 | 0.013632 | 1.201e-07 | 0.25x | 0.83x | 1.15x |
| 1600000 | 0.056613 | 0.057373 | 0.058304 | 3.082e-07 | 0.241280 | 0.241889 | 0.245434 | 2.553e-06 | 0.069511 | 0.069958 | 0.071552 | 3.144e-07 | 0.049645 | 0.050175 | 0.051555 | 3.880e-07 | 0.24x | 0.82x | 1.14x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005715 | 0.006102 | 0.006307 | 4.868e-08 | 0.010884 | 0.011190 | 0.012073 | 2.098e-07 | 0.005814 | 0.006450 | 0.006863 | 1.684e-07 | 0.006397 | 0.006949 | 0.007529 | 1.402e-07 | 0.55x | 0.95x | 0.88x |
| 2000000 | 0.020879 | 0.021977 | 0.022881 | 4.071e-07 | 0.041624 | 0.042157 | 0.042988 | 1.502e-07 | 0.021793 | 0.023497 | 0.024408 | 6.103e-07 | 0.023782 | 0.025066 | 0.026576 | 7.353e-07 | 0.52x | 0.94x | 0.88x |
| 8000000 | 0.085641 | 0.087126 | 0.088605 | 7.068e-07 | 0.165919 | 0.167076 | 0.168944 | 6.480e-07 | 0.089841 | 0.091639 | 0.093191 | 8.249e-07 | 0.097153 | 0.098470 | 0.098982 | 4.183e-07 | 0.52x | 0.95x | 0.88x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008098 | 0.008304 | 0.009157 | 1.331e-07 | 0.020210 | 0.020765 | 0.021115 | 7.272e-08 | 0.013048 | 0.013375 | 0.013712 | 4.553e-08 | 0.013106 | 0.013382 | 0.013607 | 2.013e-08 | 0.40x | 0.62x | 0.62x |
| 800000 | 0.035121 | 0.035646 | 0.038660 | 1.754e-06 | 0.085894 | 0.087277 | 0.090161 | 2.531e-06 | 0.054864 | 0.055737 | 0.057418 | 7.285e-07 | 0.055375 | 0.057071 | 0.058325 | 1.053e-06 | 0.41x | 0.64x | 0.62x |
| 3200000 | 0.180289 | 0.202238 | 0.232584 | 2.257e-04 | 0.398251 | 0.414065 | 0.435738 | 1.523e-04 | 0.252591 | 0.256460 | 0.261731 | 6.700e-06 | 0.250438 | 0.261616 | 0.268352 | 2.474e-05 | 0.49x | 0.79x | 0.77x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000937, 0.000932, 0.000941, 0.000832, 0.000929, 0.000959, 0.000912, 0.000919, 0.000919 | 0.000832 | 0.000929 | 0.000959 | 1.143e-09 |
| literal_search | 16000000 | talma | 0.006608, 0.006470, 0.006781, 0.006355, 0.006677, 0.007641, 0.007359, 0.006957, 0.006951 | 0.006355 | 0.006781 | 0.007641 | 1.541e-07 |
| literal_search | 16000000 | talma-parent | 0.006999, 0.006969, 0.007396, 0.007092, 0.007117, 0.007256, 0.007153, 0.007063, 0.007031 | 0.006969 | 0.007092 | 0.007396 | 1.613e-08 |
| literal_search | 16000000 | c0 | 0.015930, 0.015463, 0.015043, 0.014752, 0.015498, 0.015069, 0.015800, 0.016439, 0.015194 | 0.014752 | 0.015463 | 0.016439 | 2.439e-07 |
| literal_search | 16000000 | c2 | 0.006552, 0.007023, 0.006821, 0.006864, 0.006634, 0.006736, 0.006730, 0.006700, 0.006838 | 0.006552 | 0.006736 | 0.007023 | 1.707e-08 |
| literal_search | 16000000 | rust | 0.013410, 0.013818, 0.013537, 0.013744, 0.014058, 0.013734, 0.013891, 0.013616, 0.013574 | 0.013410 | 0.013734 | 0.014058 | 3.495e-08 |
| literal_search | 64000000 | talma | 0.024004, 0.024031, 0.025145, 0.024900, 0.024530, 0.024125, 0.023895, 0.024856, 0.025429 | 0.023895 | 0.024530 | 0.025429 | 2.800e-07 |
| literal_search | 64000000 | talma-parent | 0.025162, 0.025188, 0.025138, 0.023143, 0.026432, 0.025300, 0.024553, 0.024260, 0.024539 | 0.023143 | 0.025138 | 0.026432 | 7.162e-07 |
| literal_search | 64000000 | c0 | 0.058527, 0.056508, 0.059093, 0.056778, 0.056620, 0.058625, 0.056087, 0.055872, 0.057908 | 0.055872 | 0.056778 | 0.059093 | 1.301e-06 |
| literal_search | 64000000 | c2 | 0.025166, 0.023891, 0.024791, 0.023719, 0.026954, 0.025286, 0.024319, 0.025539, 0.024065 | 0.023719 | 0.024791 | 0.026954 | 9.213e-07 |
| literal_search | 64000000 | rust | 0.050572, 0.051324, 0.050725, 0.050738, 0.051008, 0.049520, 0.051999, 0.049814, 0.051045 | 0.049520 | 0.050738 | 0.051999 | 4.961e-07 |
| literal_search | 256000000 | talma | 0.093827, 0.097298, 0.095174, 0.095761, 0.095774, 0.095165, 0.097024, 0.094377, 0.098284 | 0.093827 | 0.095761 | 0.098284 | 1.845e-06 |
| literal_search | 256000000 | talma-parent | 0.098298, 0.097858, 0.096162, 0.094944, 0.098367, 0.094413, 0.095590, 0.095747, 0.093922 | 0.093922 | 0.095747 | 0.098367 | 2.484e-06 |
| literal_search | 256000000 | c0 | 0.229852, 0.231645, 0.230081, 0.229289, 0.223232, 0.229373, 0.223596, 0.221605, 0.229904 | 0.221605 | 0.229373 | 0.231645 | 1.222e-05 |
| literal_search | 256000000 | c2 | 0.092275, 0.091905, 0.093631, 0.101699, 0.091723, 0.094591, 0.091626, 0.091688, 0.092501 | 0.091626 | 0.092275 | 0.101699 | 9.269e-06 |
| literal_search | 256000000 | rust | 0.196985, 0.197666, 0.198216, 0.198877, 0.198737, 0.199418, 0.201354, 0.197504, 0.198410 | 0.196985 | 0.198410 | 0.201354 | 1.468e-06 |
| dir_walk | 1024 | talma | 0.002139, 0.001684, 0.001608, 0.001601, 0.001610, 0.001498, 0.001575, 0.001575, 0.001579 | 0.001498 | 0.001601 | 0.002139 | 3.171e-08 |
| dir_walk | 1024 | talma-parent | 0.001512, 0.001440, 0.001554, 0.001628, 0.001626, 0.001572, 0.001563, 0.001582, 0.001573 | 0.001440 | 0.001572 | 0.001628 | 2.946e-09 |
| dir_walk | 1024 | c0 | 0.001560, 0.001564, 0.001561, 0.001482, 0.001443, 0.001550, 0.001555, 0.001562, 0.001646 | 0.001443 | 0.001560 | 0.001646 | 2.866e-09 |
| dir_walk | 1024 | c2 | 0.001439, 0.001546, 0.001744, 0.001573, 0.001547, 0.001874, 0.001444, 0.001547, 0.001542 | 0.001439 | 0.001547 | 0.001874 | 1.738e-08 |
| dir_walk | 1024 | rust | 0.001742, 0.001730, 0.001781, 0.001727, 0.001824, 0.001766, 0.001744, 0.001741, 0.001750 | 0.001727 | 0.001744 | 0.001824 | 8.297e-10 |
| dir_walk | 4096 | talma | 0.004326, 0.003092, 0.003234, 0.003224, 0.003352, 0.003172, 0.003194, 0.003221, 0.003219 | 0.003092 | 0.003221 | 0.004326 | 1.263e-07 |
| dir_walk | 4096 | talma-parent | 0.003178, 0.003188, 0.003212, 0.003202, 0.003198, 0.003197, 0.003195, 0.003183, 0.003256 | 0.003178 | 0.003197 | 0.003256 | 4.700e-10 |
| dir_walk | 4096 | c0 | 0.003223, 0.003270, 0.003207, 0.003210, 0.003181, 0.003184, 0.003147, 0.003274, 0.003175 | 0.003147 | 0.003207 | 0.003274 | 1.616e-09 |
| dir_walk | 4096 | c2 | 0.003271, 0.003163, 0.003160, 0.003145, 0.003169, 0.003147, 0.003212, 0.003319, 0.003198 | 0.003145 | 0.003169 | 0.003319 | 3.232e-09 |
| dir_walk | 4096 | rust | 0.003618, 0.003629, 0.003633, 0.004034, 0.003648, 0.003847, 0.003660, 0.003643, 0.003710 | 0.003618 | 0.003648 | 0.004034 | 1.727e-08 |
| dir_walk | 16384 | talma | 0.013761, 0.010040, 0.009943, 0.011876, 0.011622, 0.010332, 0.010204, 0.009796, 0.009803 | 0.009796 | 0.010204 | 0.013761 | 1.610e-06 |
| dir_walk | 16384 | talma-parent | 0.009816, 0.009802, 0.009804, 0.009736, 0.010520, 0.009802, 0.010146, 0.009634, 0.011325 | 0.009634 | 0.009804 | 0.011325 | 2.626e-07 |
| dir_walk | 16384 | c0 | 0.013453, 0.013162, 0.014566, 0.013758, 0.011531, 0.009780, 0.009594, 0.010336, 0.009881 | 0.009594 | 0.011531 | 0.014566 | 3.435e-06 |
| dir_walk | 16384 | c2 | 0.013460, 0.012287, 0.011948, 0.014011, 0.009819, 0.009791, 0.009587, 0.010694, 0.009740 | 0.009587 | 0.010694 | 0.014011 | 2.622e-06 |
| dir_walk | 16384 | rust | 0.011187, 0.011204, 0.011632, 0.011263, 0.011225, 0.012107, 0.011022, 0.011172, 0.011454 | 0.011022 | 0.011225 | 0.012107 | 9.692e-08 |
| json_filter | 100000 | talma | 0.004479, 0.004373, 0.004234, 0.004240, 0.004256, 0.004240, 0.004236, 0.004306, 0.004706 | 0.004234 | 0.004256 | 0.004706 | 2.274e-08 |
| json_filter | 100000 | talma-parent | 0.004502, 0.004274, 0.004591, 0.004633, 0.004700, 0.004199, 0.004225, 0.004428, 0.004450 | 0.004199 | 0.004450 | 0.004700 | 2.927e-08 |
| json_filter | 100000 | c0 | 0.015939, 0.015595, 0.015852, 0.016052, 0.015812, 0.015880, 0.015934, 0.015973, 0.015925 | 0.015595 | 0.015925 | 0.016052 | 1.479e-08 |
| json_filter | 100000 | c2 | 0.005055, 0.005049, 0.005044, 0.005223, 0.005320, 0.005623, 0.005098, 0.005226, 0.005102 | 0.005044 | 0.005102 | 0.005623 | 3.137e-08 |
| json_filter | 100000 | rust | 0.004005, 0.003877, 0.003978, 0.003922, 0.003852, 0.003974, 0.003962, 0.004226, 0.003860 | 0.003852 | 0.003962 | 0.004226 | 1.147e-08 |
| json_filter | 400000 | talma | 0.014916, 0.014751, 0.014815, 0.015062, 0.015198, 0.015372, 0.014872, 0.015250, 0.015300 | 0.014751 | 0.015062 | 0.015372 | 4.685e-08 |
| json_filter | 400000 | talma-parent | 0.014801, 0.014688, 0.014567, 0.014851, 0.014772, 0.014884, 0.014690, 0.014988, 0.014813 | 0.014567 | 0.014801 | 0.014988 | 1.361e-08 |
| json_filter | 400000 | c0 | 0.062542, 0.062481, 0.062061, 0.061236, 0.061247, 0.060878, 0.060758, 0.061092, 0.060015 | 0.060015 | 0.061236 | 0.062542 | 6.276e-07 |
| json_filter | 400000 | c2 | 0.018953, 0.018375, 0.018233, 0.018337, 0.018077, 0.018127, 0.018034, 0.018153, 0.018317 | 0.018034 | 0.018233 | 0.018953 | 6.769e-08 |
| json_filter | 400000 | rust | 0.012824, 0.013379, 0.013175, 0.013103, 0.012696, 0.012806, 0.012711, 0.013632, 0.013587 | 0.012696 | 0.013103 | 0.013632 | 1.201e-07 |
| json_filter | 1600000 | talma | 0.057825, 0.057373, 0.058304, 0.057213, 0.058048, 0.056821, 0.056613, 0.056911, 0.057767 | 0.056613 | 0.057373 | 0.058304 | 3.082e-07 |
| json_filter | 1600000 | talma-parent | 0.057391, 0.059114, 0.058637, 0.058364, 0.059488, 0.057729, 0.060950, 0.058321, 0.058405 | 0.057391 | 0.058405 | 0.060950 | 9.842e-07 |
| json_filter | 1600000 | c0 | 0.241305, 0.241280, 0.242830, 0.243820, 0.245342, 0.241848, 0.241889, 0.245434, 0.241299 | 0.241280 | 0.241889 | 0.245434 | 2.553e-06 |
| json_filter | 1600000 | c2 | 0.070278, 0.070076, 0.070005, 0.069860, 0.069958, 0.069899, 0.069511, 0.071552, 0.069634 | 0.069511 | 0.069958 | 0.071552 | 3.144e-07 |
| json_filter | 1600000 | rust | 0.049802, 0.049711, 0.049645, 0.050284, 0.050175, 0.050382, 0.049661, 0.050999, 0.051555 | 0.049645 | 0.050175 | 0.051555 | 3.880e-07 |
| expr_interp | 500000 | talma | 0.006307, 0.006280, 0.005828, 0.005771, 0.005767, 0.006102, 0.006152, 0.006121, 0.005715 | 0.005715 | 0.006102 | 0.006307 | 4.868e-08 |
| expr_interp | 500000 | talma-parent | 0.006485, 0.006312, 0.006239, 0.005930, 0.006676, 0.006378, 0.006916, 0.006161, 0.005762 | 0.005762 | 0.006312 | 0.006916 | 1.120e-07 |
| expr_interp | 500000 | c0 | 0.010992, 0.010948, 0.011229, 0.011190, 0.010945, 0.012073, 0.012063, 0.010884, 0.011733 | 0.010884 | 0.011190 | 0.012073 | 2.098e-07 |
| expr_interp | 500000 | c2 | 0.006653, 0.006026, 0.005815, 0.006072, 0.006838, 0.006450, 0.005814, 0.006863, 0.006748 | 0.005814 | 0.006450 | 0.006863 | 1.684e-07 |
| expr_interp | 500000 | rust | 0.006949, 0.007393, 0.006878, 0.006577, 0.007529, 0.006397, 0.006538, 0.006993, 0.007279 | 0.006397 | 0.006949 | 0.007529 | 1.402e-07 |
| expr_interp | 2000000 | talma | 0.022881, 0.022636, 0.022554, 0.022121, 0.021272, 0.021626, 0.021479, 0.020879, 0.021977 | 0.020879 | 0.021977 | 0.022881 | 4.071e-07 |
| expr_interp | 2000000 | talma-parent | 0.021661, 0.021498, 0.020430, 0.021820, 0.021509, 0.020645, 0.021868, 0.021341, 0.020443 | 0.020430 | 0.021498 | 0.021868 | 3.002e-07 |
| expr_interp | 2000000 | c0 | 0.041772, 0.042175, 0.042525, 0.041624, 0.042988, 0.042157, 0.041893, 0.042162, 0.042000 | 0.041624 | 0.042157 | 0.042988 | 1.502e-07 |
| expr_interp | 2000000 | c2 | 0.023497, 0.022684, 0.021793, 0.022174, 0.023590, 0.022722, 0.023686, 0.024408, 0.023502 | 0.021793 | 0.023497 | 0.024408 | 6.103e-07 |
| expr_interp | 2000000 | rust | 0.024773, 0.023782, 0.025066, 0.025025, 0.026576, 0.025876, 0.024683, 0.025112, 0.026540 | 0.023782 | 0.025066 | 0.026576 | 7.353e-07 |
| expr_interp | 8000000 | talma | 0.087747, 0.086722, 0.087832, 0.087434, 0.087126, 0.085641, 0.086657, 0.088605, 0.086347 | 0.085641 | 0.087126 | 0.088605 | 7.068e-07 |
| expr_interp | 8000000 | talma-parent | 0.088499, 0.091291, 0.086678, 0.087584, 0.088742, 0.086917, 0.088544, 0.087890, 0.087590 | 0.086678 | 0.087890 | 0.091291 | 1.652e-06 |
| expr_interp | 8000000 | c0 | 0.165919, 0.166980, 0.166909, 0.167790, 0.167524, 0.167638, 0.168944, 0.167076, 0.166575 | 0.165919 | 0.167076 | 0.168944 | 6.480e-07 |
| expr_interp | 8000000 | c2 | 0.091247, 0.091639, 0.089841, 0.092839, 0.091553, 0.091828, 0.093191, 0.091998, 0.091359 | 0.089841 | 0.091639 | 0.093191 | 8.249e-07 |
| expr_interp | 8000000 | rust | 0.098751, 0.098470, 0.097412, 0.098735, 0.098982, 0.097153, 0.097435, 0.098628, 0.098274 | 0.097153 | 0.098470 | 0.098982 | 4.183e-07 |
| sort_map | 200000 | talma | 0.008532, 0.008233, 0.008989, 0.008897, 0.008304, 0.008250, 0.008098, 0.009157, 0.008296 | 0.008098 | 0.008304 | 0.009157 | 1.331e-07 |
| sort_map | 200000 | talma-parent | 0.009138, 0.008312, 0.008195, 0.008597, 0.008349, 0.008203, 0.008077, 0.008295, 0.009175 | 0.008077 | 0.008312 | 0.009175 | 1.477e-07 |
| sort_map | 200000 | c0 | 0.020732, 0.020664, 0.020580, 0.021030, 0.021115, 0.021013, 0.020993, 0.020210, 0.020765 | 0.020210 | 0.020765 | 0.021115 | 7.272e-08 |
| sort_map | 200000 | c2 | 0.013366, 0.013048, 0.013185, 0.013686, 0.013537, 0.013219, 0.013712, 0.013485, 0.013375 | 0.013048 | 0.013375 | 0.013712 | 4.553e-08 |
| sort_map | 200000 | rust | 0.013382, 0.013403, 0.013607, 0.013198, 0.013324, 0.013106, 0.013442, 0.013501, 0.013374 | 0.013106 | 0.013382 | 0.013607 | 2.013e-08 |
| sort_map | 800000 | talma | 0.035145, 0.035121, 0.035723, 0.038271, 0.038660, 0.035646, 0.035249, 0.035563, 0.037396 | 0.035121 | 0.035646 | 0.038660 | 1.754e-06 |
| sort_map | 800000 | talma-parent | 0.038518, 0.035475, 0.035086, 0.034841, 0.034877, 0.035323, 0.034985, 0.035485, 0.039432 | 0.034841 | 0.035323 | 0.039432 | 2.621e-06 |
| sort_map | 800000 | c0 | 0.089923, 0.087277, 0.090161, 0.089264, 0.087330, 0.086589, 0.085894, 0.086418, 0.085997 | 0.085894 | 0.087277 | 0.090161 | 2.531e-06 |
| sort_map | 800000 | c2 | 0.055211, 0.057418, 0.055250, 0.056309, 0.056472, 0.054864, 0.055434, 0.057168, 0.055737 | 0.054864 | 0.055737 | 0.057418 | 7.285e-07 |
| sort_map | 800000 | rust | 0.057788, 0.058045, 0.055566, 0.055375, 0.057071, 0.058325, 0.055989, 0.056582, 0.057434 | 0.055375 | 0.057071 | 0.058325 | 1.053e-06 |
| sort_map | 3200000 | talma | 0.202551, 0.196535, 0.232584, 0.184526, 0.207293, 0.180289, 0.202238, 0.184974, 0.206299 | 0.180289 | 0.202238 | 0.232584 | 2.257e-04 |
| sort_map | 3200000 | talma-parent | 0.212328, 0.198661, 0.188280, 0.217904, 0.192597, 0.184977, 0.181677, 0.177124, 0.180378 | 0.177124 | 0.188280 | 0.217904 | 1.835e-04 |
| sort_map | 3200000 | c0 | 0.435738, 0.427130, 0.417409, 0.435301, 0.407587, 0.398251, 0.406232, 0.414065, 0.412869 | 0.398251 | 0.414065 | 0.435738 | 1.523e-04 |
| sort_map | 3200000 | c2 | 0.252591, 0.254007, 0.257304, 0.259857, 0.257144, 0.256107, 0.261731, 0.256390, 0.256460 | 0.252591 | 0.256460 | 0.261731 | 6.700e-06 |
| sort_map | 3200000 | rust | 0.263499, 0.261981, 0.261616, 0.250438, 0.259538, 0.263844, 0.259658, 0.254616, 0.268352 | 0.250438 | 0.261616 | 0.268352 | 2.474e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007092 | 0.006781 | -0.000311 | -4.39% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025138 | 0.024530 | -0.000608 | -2.42% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.095747 | 0.095761 | 0.000014 | +0.01% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001572 | 0.001601 | 0.000029 | +1.84% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003197 | 0.003221 | 0.000024 | +0.75% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009804 | 0.010204 | 0.000400 | +4.08% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.004450 | 0.004256 | -0.000194 | -4.36% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.014801 | 0.015062 | 0.000261 | +1.76% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.058405 | 0.057373 | -0.001032 | -1.77% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006312 | 0.006102 | -0.000210 | -3.33% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.021498 | 0.021977 | 0.000479 | +2.23% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087890 | 0.087126 | -0.000764 | -0.87% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008312 | 0.008304 | -0.000008 | -0.10% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.035323 | 0.035646 | 0.000323 | +0.91% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.188280 | 0.202238 | 0.013958 | +7.41% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.62x; 64000000->256000000: 3.90x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.01x; 4096->16384: 3.17x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.54x; 400000->1600000: 3.81x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.60x; 2000000->8000000: 3.96x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.29x; 800000->3200000: 5.67x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251504 | 251504 | 251764 | 251764 | 252288 |
| dir_walk | 16384 | 19500 | 19304 | 19244 | 19500 | 19500 |
| json_filter | 1600000 | 107236 | 107132 | 107548 | 107552 | 108156 |
| expr_interp | 8000000 | 501504 | 501444 | 501764 | 501764 | 502308 |
| sort_map | 3200000 | 26496 | 26504 | 26760 | 26996 | 27292 |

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
| T-W1 | semi-met | literal_search, 256000000 buffer bytes | 0.095761 | 1.04x | 0.48x |
| T-W2 | beat both | dir_walk, 16384 generated files | 0.010204 | 0.95x | 0.91x |
| T-W3 | not met | json_filter, 1600000 JSON records | 0.057373 | 0.82x | 1.14x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.087126 | 0.95x | 0.88x |
| T-W5 | beat both | sort_map, 3200000 i64 elements | 0.202238 | 0.79x | 0.77x |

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
