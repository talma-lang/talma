# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1608373 bytes, sha256 `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.210410 s (min 0.207089 s, max 0.215907 s, population variance 5.571e-06), peak RSS 134276 KiB, interposer malloc/free/live/requested bytes 2964130/36830/2927300/105527688. Scaling medians: single-file single M=250=0.005408 s, single M=500=0.012190 s, single M=1000=0.033154 s; modules modules K=10 per=25=0.005207 s, modules K=20 per=25=0.010392 s, modules K=40 per=25=0.025590 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.210410 |
| self-compile peak RSS (KiB) | 134276 |
| self-compile malloc count | 2964130 |
| self-compile free count | 36830 |
| self-compile live count | 2927300 |
| self-compile requested bytes | 105527688 |
| single M=250 median (s) | 0.005408 |
| single M=500 median (s) | 0.012190 |
| single M=1000 median (s) | 0.033154 |
| modules K=10 per=25 median (s) | 0.005207 |
| modules K=20 per=25 median (s) | 0.010392 |
| modules K=40 per=25 median (s) | 0.025590 |
| seed | `current/frozen.clif` (1608373 bytes, sha256 `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1`) |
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
| seed size | 1608373 bytes |
| seed sha256 | `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.97 1.11 2.03 1/4632 11174 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000778 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/tier-range-check/parent/current/frozen.clif` |
| parent source | /tmp/tier-range-check/parent/current/src/compiler.talma |
| parent lib | /tmp/tier-range-check/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-hosvfzvh/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3632725705 | 3633747133 | 1021428 | +0.0281% | `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1` | `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1` |
| single M=250 | 86481544 | 86537207 | 55663 | +0.0644% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 243879871 | 243987812 | 107941 | +0.0443% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 796850489 | 797063063 | 212574 | +0.0267% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 79896200 | 79956692 | 60492 | +0.0757% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 183458182 | 183570362 | 112180 | +0.0611% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 526529731 | 526745357 | 215626 | +0.0410% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.207089 | 0.210410 | 0.215907 | 5.571e-06 | 1608373 | `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 134276 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2964130 free=36830 live=2927300 requested_bytes=105527688`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 134276 |
| malloc count | 2964130 |
| free count | 36830 |
| live count | 2927300 |
| requested bytes | 105527688 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005327 | 0.005408 | 0.005879 | 2.703e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011804 | 0.012190 | 0.012562 | 6.041e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.25x |
| single M=1000 | 1000 | 0.032503 | 0.033154 | 0.034336 | 4.930e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.72x |

Step median ratios: single M=250->single M=500: 2.25x; single M=500->single M=1000: 2.72x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005074 | 0.005207 | 0.005495 | 2.142e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.009881 | 0.010392 | 0.010652 | 5.659e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.00x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024321 | 0.025590 | 0.026228 | 3.449e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.46x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.00x; modules K=20 per=25->modules K=40 per=25: 2.46x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1608373 bytes, sha256 `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1`).
Controlled-input self-compile: parent compiler built from `/tmp/tier-range-check/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000932, 0.000947, 0.000911, 0.000980, 0.000778, 0.000938, 0.000945, 0.000907, 0.000961 | 0.000778 | 0.000938 | 0.000980 | 3.053e-09 |
| self-compile | child | 0.207089, 0.209633, 0.215907, 0.211524, 0.211853, 0.209222, 0.212257, 0.209210, 0.210410 | 0.207089 | 0.210410 | 0.215907 | 5.571e-06 |
| self-compile | parent | 0.210185, 0.208799, 0.209153, 0.213814, 0.211385, 0.205814, 0.211239, 0.210546, 0.207167 | 0.205814 | 0.210185 | 0.213814 | 5.071e-06 |
| controlled-input self-compile | child | 0.207089, 0.209633, 0.215907, 0.211524, 0.211853, 0.209222, 0.212257, 0.209210, 0.210410 | 0.207089 | 0.210410 | 0.215907 | 5.571e-06 |
| controlled-input self-compile | parent | 0.212070, 0.212174, 0.210830, 0.211281, 0.210629, 0.209211, 0.210751, 0.211032, 0.209635 | 0.209211 | 0.210830 | 0.212174 | 8.535e-07 |
| single M=250 | child | 0.005398, 0.005385, 0.005472, 0.005879, 0.005327, 0.005408, 0.005332, 0.005548, 0.005595 | 0.005327 | 0.005408 | 0.005879 | 2.703e-08 |
| single M=250 | parent | 0.005383, 0.005396, 0.005384, 0.005260, 0.005294, 0.005238, 0.005114, 0.005250, 0.005344 | 0.005114 | 0.005294 | 0.005396 | 7.502e-09 |
| single M=500 | child | 0.012209, 0.011804, 0.012235, 0.012562, 0.012153, 0.011917, 0.012190, 0.012556, 0.011977 | 0.011804 | 0.012190 | 0.012562 | 6.041e-08 |
| single M=500 | parent | 0.011822, 0.012520, 0.012868, 0.012130, 0.012247, 0.012596, 0.012301, 0.012016, 0.012564 | 0.011822 | 0.012301 | 0.012868 | 9.494e-08 |
| single M=1000 | child | 0.034210, 0.032503, 0.034336, 0.032593, 0.033896, 0.032977, 0.034151, 0.032768, 0.033154 | 0.032503 | 0.033154 | 0.034336 | 4.930e-07 |
| single M=1000 | parent | 0.032597, 0.032882, 0.034281, 0.033271, 0.036313, 0.034185, 0.033909, 0.033648, 0.033000 | 0.032597 | 0.033648 | 0.036313 | 1.104e-06 |
| modules K=10 per=25 | child | 0.005092, 0.005097, 0.005154, 0.005074, 0.005207, 0.005417, 0.005495, 0.005311, 0.005355 | 0.005074 | 0.005207 | 0.005495 | 2.142e-08 |
| modules K=10 per=25 | parent | 0.005291, 0.005200, 0.005253, 0.005787, 0.005226, 0.005530, 0.005195, 0.005532, 0.005276 | 0.005195 | 0.005276 | 0.005787 | 3.718e-08 |
| modules K=20 per=25 | child | 0.010187, 0.009881, 0.010505, 0.010564, 0.010643, 0.010392, 0.010268, 0.010652, 0.010244 | 0.009881 | 0.010392 | 0.010652 | 5.659e-08 |
| modules K=20 per=25 | parent | 0.010982, 0.010776, 0.010324, 0.010108, 0.010137, 0.010284, 0.010532, 0.010301, 0.010101 | 0.010101 | 0.010301 | 0.010982 | 8.556e-08 |
| modules K=40 per=25 | child | 0.024452, 0.024321, 0.025429, 0.026228, 0.025312, 0.025689, 0.025687, 0.025783, 0.025590 | 0.024321 | 0.025590 | 0.026228 | 3.449e-07 |
| modules K=40 per=25 | parent | 0.024008, 0.024262, 0.024675, 0.024792, 0.024935, 0.025723, 0.025965, 0.025886, 0.024760 | 0.024008 | 0.024792 | 0.025965 | 4.420e-07 |

## Parent-versus-child delta

Parent seed `/tmp/tier-range-check/parent/current/frozen.clif` (1600373 bytes, sha256 `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3`), parent source `/tmp/tier-range-check/parent/current/src/compiler.talma`, parent lib `/tmp/tier-range-check/parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.210185 | 0.210410 | 0.000225 | +0.11% |
| controlled-input self-compile median wall time (s) | 0.210830 | 0.210410 | -0.000420 | -0.20% |
| self-compile peak RSS (KiB) | 133144 | 134276 | 1132 | +0.85% |
| own-source compiler source bytes | 806266 | 810320 | 4054 | +0.50% |
| own-source CLIF bytes | 1600373 | 1608373 | 8000 | +0.50% |
| compiler .text bytes | 336799 | 338463 | 1664 | +0.49% |
| self-compile malloc | 2949714 | 2964130 | 14416 | +0.49% |
| self-compile free | 36748 | 36830 | 82 | +0.22% |
| self-compile live | 2912966 | 2927300 | 14334 | +0.49% |
| self-compile requested_bytes | 105052952 | 105527688 | 474736 | +0.45% |
| single M=250 median (s) | 0.005294 | 0.005408 | 0.000114 | +2.15% |
| single M=500 median (s) | 0.012301 | 0.012190 | -0.000111 | -0.90% |
| single M=1000 median (s) | 0.033648 | 0.033154 | -0.000494 | -1.47% |
| modules K=10 per=25 median (s) | 0.005276 | 0.005207 | -0.000069 | -1.31% |
| modules K=20 per=25 median (s) | 0.010301 | 0.010392 | 0.000091 | +0.88% |
| modules K=40 per=25 median (s) | 0.024792 | 0.025590 | 0.000798 | +3.22% |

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
| literal_search | 256000000 (buffer bytes) | 0.096510 | 0.230487 | 0.091743 | 0.199604 | 0.42x | 1.05x | 0.48x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.009837 | 0.009685 | 0.009607 | 0.011129 | 1.02x | 1.02x | 0.88x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.071503 | 0.241947 | 0.070080 | 0.050403 | 0.30x | 1.02x | 1.42x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.087453 | 0.166778 | 0.089991 | 0.098277 | 0.52x | 0.97x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.186112 | 0.394428 | 0.255120 | 0.259502 | 0.47x | 0.73x | 0.72x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1608373 bytes, sha256 `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1`) |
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
| instrument floor | 0.000897 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/tier-range-check/parent/current/frozen.clif` (1600373 bytes, sha256 `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent workload root | `benchmarks/workloads` |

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
| literal_search | parent | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| expr_interp | parent | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006476 | 0.007049 | 0.007477 | 9.484e-08 | 0.015018 | 0.015335 | 0.016641 | 1.970e-07 | 0.006463 | 0.006647 | 0.006978 | 1.886e-08 | 0.013461 | 0.013698 | 0.013949 | 2.911e-08 | 0.46x | 1.06x | 0.51x |
| 64000000 | 0.023819 | 0.025109 | 0.027125 | 1.368e-06 | 0.056197 | 0.056824 | 0.058730 | 8.055e-07 | 0.022892 | 0.023486 | 0.025287 | 4.565e-07 | 0.049527 | 0.050692 | 0.051480 | 4.923e-07 | 0.44x | 1.07x | 0.50x |
| 256000000 | 0.094077 | 0.096510 | 0.103022 | 6.436e-06 | 0.222585 | 0.230487 | 0.231712 | 1.126e-05 | 0.090752 | 0.091743 | 0.102926 | 1.280e-05 | 0.198162 | 0.199604 | 0.200547 | 7.363e-07 | 0.42x | 1.05x | 0.48x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001537 | 0.001581 | 0.002230 | 4.326e-08 | 0.001516 | 0.001527 | 0.001626 | 1.040e-09 | 0.001505 | 0.001527 | 0.001700 | 6.463e-09 | 0.001690 | 0.001705 | 0.001728 | 1.260e-10 | 1.04x | 1.04x | 0.93x |
| 4096 | 0.003088 | 0.003232 | 0.003743 | 3.487e-08 | 0.003118 | 0.003191 | 0.003646 | 2.365e-08 | 0.003032 | 0.003122 | 0.003357 | 7.502e-09 | 0.003569 | 0.003600 | 0.003860 | 7.089e-09 | 1.01x | 1.04x | 0.90x |
| 16384 | 0.009697 | 0.009837 | 0.012512 | 1.161e-06 | 0.009491 | 0.009685 | 0.009920 | 1.879e-08 | 0.009518 | 0.009607 | 0.009774 | 4.863e-09 | 0.010985 | 0.011129 | 0.011452 | 2.893e-08 | 1.02x | 1.02x | 0.88x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.005103 | 0.005252 | 0.005528 | 1.786e-08 | 0.015783 | 0.015964 | 0.016072 | 7.353e-09 | 0.005102 | 0.005200 | 0.005308 | 3.961e-09 | 0.003798 | 0.003856 | 0.004198 | 1.991e-08 | 0.33x | 1.01x | 1.36x |
| 400000 | 0.018098 | 0.018368 | 0.019019 | 9.800e-08 | 0.060121 | 0.060659 | 0.061972 | 3.320e-07 | 0.017882 | 0.018141 | 0.018809 | 9.704e-08 | 0.012896 | 0.013045 | 0.013910 | 1.334e-07 | 0.30x | 1.01x | 1.41x |
| 1600000 | 0.070197 | 0.071503 | 0.072643 | 5.587e-07 | 0.240532 | 0.241947 | 0.243554 | 6.655e-07 | 0.069786 | 0.070080 | 0.071457 | 2.278e-07 | 0.049634 | 0.050403 | 0.051105 | 2.518e-07 | 0.30x | 1.02x | 1.42x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005739 | 0.006045 | 0.006715 | 9.661e-08 | 0.010846 | 0.011301 | 0.012131 | 2.512e-07 | 0.005784 | 0.006142 | 0.007040 | 1.866e-07 | 0.006416 | 0.006691 | 0.007030 | 5.709e-08 | 0.53x | 0.98x | 0.90x |
| 2000000 | 0.020565 | 0.022222 | 0.022873 | 7.033e-07 | 0.041387 | 0.042367 | 0.042936 | 1.528e-07 | 0.022205 | 0.022700 | 0.023673 | 1.499e-07 | 0.023910 | 0.024832 | 0.026631 | 5.282e-07 | 0.52x | 0.98x | 0.89x |
| 8000000 | 0.086547 | 0.087453 | 0.087938 | 2.531e-07 | 0.164609 | 0.166778 | 0.170930 | 2.528e-06 | 0.087359 | 0.089991 | 0.092539 | 2.012e-06 | 0.096791 | 0.098277 | 0.099861 | 1.064e-06 | 0.52x | 0.97x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008097 | 0.008667 | 0.009361 | 1.667e-07 | 0.019671 | 0.020517 | 0.020959 | 1.218e-07 | 0.012955 | 0.013418 | 0.013993 | 7.400e-08 | 0.013039 | 0.013463 | 0.013714 | 4.781e-08 | 0.42x | 0.65x | 0.64x |
| 800000 | 0.035030 | 0.035378 | 0.039197 | 3.592e-06 | 0.086031 | 0.087355 | 0.090755 | 2.907e-06 | 0.055512 | 0.055824 | 0.057842 | 7.095e-07 | 0.055182 | 0.056188 | 0.060517 | 2.574e-06 | 0.40x | 0.63x | 0.63x |
| 3200000 | 0.176762 | 0.186112 | 0.199414 | 8.037e-05 | 0.393686 | 0.394428 | 0.407231 | 2.793e-05 | 0.251313 | 0.255120 | 0.266090 | 2.497e-05 | 0.253350 | 0.259502 | 0.265346 | 1.389e-05 | 0.47x | 0.73x | 0.72x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000948, 0.000911, 0.000906, 0.000942, 0.000899, 0.000954, 0.000921, 0.000906, 0.000897 | 0.000897 | 0.000911 | 0.000954 | 4.296e-10 |
| literal_search | 16000000 | talma | 0.007199, 0.006476, 0.006617, 0.007201, 0.007049, 0.006724, 0.007207, 0.007477, 0.006930 | 0.006476 | 0.007049 | 0.007477 | 9.484e-08 |
| literal_search | 16000000 | talma-parent | 0.006951, 0.006786, 0.007429, 0.006519, 0.007154, 0.006725, 0.007355, 0.007091, 0.008168 | 0.006519 | 0.007091 | 0.008168 | 2.119e-07 |
| literal_search | 16000000 | c0 | 0.016641, 0.015470, 0.015265, 0.015425, 0.015224, 0.015354, 0.015335, 0.015203, 0.015018 | 0.015018 | 0.015335 | 0.016641 | 1.970e-07 |
| literal_search | 16000000 | c2 | 0.006647, 0.006576, 0.006978, 0.006553, 0.006659, 0.006602, 0.006726, 0.006719, 0.006463 | 0.006463 | 0.006647 | 0.006978 | 1.886e-08 |
| literal_search | 16000000 | rust | 0.013918, 0.013675, 0.013579, 0.013936, 0.013949, 0.013642, 0.013461, 0.013698, 0.013914 | 0.013461 | 0.013698 | 0.013949 | 2.911e-08 |
| literal_search | 64000000 | talma | 0.024292, 0.023819, 0.026813, 0.025109, 0.025474, 0.027125, 0.024049, 0.024640, 0.026491 | 0.023819 | 0.025109 | 0.027125 | 1.368e-06 |
| literal_search | 64000000 | talma-parent | 0.024828, 0.024914, 0.024911, 0.023675, 0.025054, 0.025208, 0.025142, 0.024025, 0.025153 | 0.023675 | 0.024914 | 0.025208 | 2.617e-07 |
| literal_search | 64000000 | c0 | 0.058355, 0.056824, 0.056197, 0.058730, 0.056224, 0.056753, 0.056566, 0.058123, 0.057055 | 0.056197 | 0.056824 | 0.058730 | 8.055e-07 |
| literal_search | 64000000 | c2 | 0.022892, 0.025287, 0.023126, 0.023903, 0.023486, 0.023535, 0.023079, 0.023518, 0.023193 | 0.022892 | 0.023486 | 0.025287 | 4.565e-07 |
| literal_search | 64000000 | rust | 0.051389, 0.049612, 0.050692, 0.049982, 0.050441, 0.051286, 0.051480, 0.050761, 0.049527 | 0.049527 | 0.050692 | 0.051480 | 4.923e-07 |
| literal_search | 256000000 | talma | 0.095568, 0.097081, 0.094657, 0.094077, 0.096647, 0.095411, 0.096510, 0.098695, 0.103022 | 0.094077 | 0.096510 | 0.103022 | 6.436e-06 |
| literal_search | 256000000 | talma-parent | 0.097202, 0.097205, 0.096392, 0.096363, 0.094897, 0.098270, 0.097086, 0.095983, 0.092120 | 0.092120 | 0.096392 | 0.098270 | 2.837e-06 |
| literal_search | 256000000 | c0 | 0.230487, 0.223198, 0.229249, 0.230143, 0.231299, 0.231712, 0.231364, 0.231172, 0.222585 | 0.222585 | 0.230487 | 0.231712 | 1.126e-05 |
| literal_search | 256000000 | c2 | 0.091824, 0.102926, 0.091743, 0.091371, 0.091567, 0.093433, 0.094818, 0.090752, 0.091743 | 0.090752 | 0.091743 | 0.102926 | 1.280e-05 |
| literal_search | 256000000 | rust | 0.199604, 0.198162, 0.198191, 0.198785, 0.199852, 0.198472, 0.200076, 0.200547, 0.200073 | 0.198162 | 0.199604 | 0.200547 | 7.363e-07 |
| dir_walk | 1024 | talma | 0.002230, 0.001622, 0.001588, 0.001581, 0.001600, 0.001549, 0.001568, 0.001543, 0.001537 | 0.001537 | 0.001581 | 0.002230 | 4.326e-08 |
| dir_walk | 1024 | talma-parent | 0.001561, 0.001568, 0.001528, 0.001522, 0.001523, 0.001524, 0.001540, 0.001612, 0.001560 | 0.001522 | 0.001540 | 0.001612 | 7.940e-10 |
| dir_walk | 1024 | c0 | 0.001520, 0.001523, 0.001535, 0.001540, 0.001516, 0.001517, 0.001527, 0.001626, 0.001540 | 0.001516 | 0.001527 | 0.001626 | 1.040e-09 |
| dir_walk | 1024 | c2 | 0.001505, 0.001508, 0.001512, 0.001512, 0.001698, 0.001700, 0.001659, 0.001548, 0.001527 | 0.001505 | 0.001527 | 0.001700 | 6.463e-09 |
| dir_walk | 1024 | rust | 0.001705, 0.001722, 0.001728, 0.001697, 0.001704, 0.001708, 0.001700, 0.001690, 0.001711 | 0.001690 | 0.001705 | 0.001728 | 1.260e-10 |
| dir_walk | 4096 | talma | 0.003474, 0.003743, 0.003248, 0.003232, 0.003160, 0.003283, 0.003088, 0.003203, 0.003223 | 0.003088 | 0.003232 | 0.003743 | 3.487e-08 |
| dir_walk | 4096 | talma-parent | 0.003197, 0.003194, 0.003255, 0.003250, 0.003260, 0.003192, 0.003620, 0.003208, 0.003185 | 0.003185 | 0.003208 | 0.003620 | 1.677e-08 |
| dir_walk | 4096 | c0 | 0.003156, 0.003646, 0.003254, 0.003201, 0.003191, 0.003118, 0.003131, 0.003244, 0.003136 | 0.003118 | 0.003191 | 0.003646 | 2.365e-08 |
| dir_walk | 4096 | c2 | 0.003123, 0.003108, 0.003111, 0.003122, 0.003113, 0.003357, 0.003032, 0.003214, 0.003172 | 0.003032 | 0.003122 | 0.003357 | 7.502e-09 |
| dir_walk | 4096 | rust | 0.003579, 0.003589, 0.003595, 0.003607, 0.003569, 0.003600, 0.003860, 0.003617, 0.003614 | 0.003569 | 0.003600 | 0.003860 | 7.089e-09 |
| dir_walk | 16384 | talma | 0.012512, 0.012338, 0.009776, 0.010510, 0.009838, 0.009761, 0.009697, 0.009837, 0.009833 | 0.009697 | 0.009837 | 0.012512 | 1.161e-06 |
| dir_walk | 16384 | talma-parent | 0.009652, 0.009936, 0.009612, 0.009676, 0.009726, 0.009858, 0.009815, 0.009759, 0.009735 | 0.009612 | 0.009735 | 0.009936 | 9.495e-09 |
| dir_walk | 16384 | c0 | 0.009491, 0.009685, 0.009920, 0.009618, 0.009905, 0.009699, 0.009633, 0.009542, 0.009686 | 0.009491 | 0.009685 | 0.009920 | 1.879e-08 |
| dir_walk | 16384 | c2 | 0.009584, 0.009774, 0.009581, 0.009544, 0.009628, 0.009607, 0.009654, 0.009629, 0.009518 | 0.009518 | 0.009607 | 0.009774 | 4.863e-09 |
| dir_walk | 16384 | rust | 0.011047, 0.011383, 0.011056, 0.010985, 0.011418, 0.011171, 0.011129, 0.011452, 0.011056 | 0.010985 | 0.011129 | 0.011452 | 2.893e-08 |
| json_filter | 100000 | talma | 0.005103, 0.005216, 0.005112, 0.005348, 0.005278, 0.005442, 0.005528, 0.005252, 0.005217 | 0.005103 | 0.005252 | 0.005528 | 1.786e-08 |
| json_filter | 100000 | talma-parent | 0.005446, 0.005388, 0.005292, 0.005354, 0.005216, 0.005212, 0.005241, 0.005284, 0.005467 | 0.005212 | 0.005292 | 0.005467 | 8.225e-09 |
| json_filter | 100000 | c0 | 0.015986, 0.015986, 0.015806, 0.015964, 0.015919, 0.015958, 0.015783, 0.016072, 0.015965 | 0.015783 | 0.015964 | 0.016072 | 7.353e-09 |
| json_filter | 100000 | c2 | 0.005270, 0.005152, 0.005183, 0.005168, 0.005274, 0.005308, 0.005200, 0.005102, 0.005237 | 0.005102 | 0.005200 | 0.005308 | 3.961e-09 |
| json_filter | 100000 | rust | 0.003856, 0.004120, 0.004198, 0.003828, 0.004003, 0.004008, 0.003798, 0.003824, 0.003804 | 0.003798 | 0.003856 | 0.004198 | 1.991e-08 |
| json_filter | 400000 | talma | 0.019019, 0.018393, 0.018221, 0.019004, 0.018626, 0.018098, 0.018349, 0.018267, 0.018368 | 0.018098 | 0.018368 | 0.019019 | 9.800e-08 |
| json_filter | 400000 | talma-parent | 0.019010, 0.019283, 0.020089, 0.018608, 0.019540, 0.018650, 0.019247, 0.018502, 0.019169 | 0.018502 | 0.019169 | 0.020089 | 2.264e-07 |
| json_filter | 400000 | c0 | 0.060393, 0.061489, 0.060929, 0.061201, 0.060291, 0.061972, 0.060659, 0.060121, 0.060530 | 0.060121 | 0.060659 | 0.061972 | 3.320e-07 |
| json_filter | 400000 | c2 | 0.018809, 0.017994, 0.018031, 0.018141, 0.017888, 0.018173, 0.017882, 0.018588, 0.018487 | 0.017882 | 0.018141 | 0.018809 | 9.704e-08 |
| json_filter | 400000 | rust | 0.013044, 0.013697, 0.013045, 0.013610, 0.013910, 0.013093, 0.012896, 0.012932, 0.012932 | 0.012896 | 0.013045 | 0.013910 | 1.334e-07 |
| json_filter | 1600000 | talma | 0.070599, 0.071787, 0.071541, 0.071503, 0.070197, 0.070615, 0.072166, 0.071258, 0.072643 | 0.070197 | 0.071503 | 0.072643 | 5.587e-07 |
| json_filter | 1600000 | talma-parent | 0.073471, 0.074353, 0.073734, 0.073724, 0.074056, 0.072429, 0.073295, 0.073656, 0.073072 | 0.072429 | 0.073656 | 0.074353 | 2.811e-07 |
| json_filter | 1600000 | c0 | 0.242291, 0.241947, 0.241921, 0.242304, 0.241502, 0.241494, 0.243554, 0.240532, 0.242865 | 0.240532 | 0.241947 | 0.243554 | 6.655e-07 |
| json_filter | 1600000 | c2 | 0.069890, 0.070328, 0.070155, 0.070080, 0.071457, 0.070197, 0.069786, 0.070015, 0.069831 | 0.069786 | 0.070080 | 0.071457 | 2.278e-07 |
| json_filter | 1600000 | rust | 0.050403, 0.050126, 0.050587, 0.049742, 0.050280, 0.049634, 0.051011, 0.051105, 0.050906 | 0.049634 | 0.050403 | 0.051105 | 2.518e-07 |
| expr_interp | 500000 | talma | 0.005861, 0.005815, 0.005739, 0.006165, 0.006120, 0.006045, 0.006501, 0.005866, 0.006715 | 0.005739 | 0.006045 | 0.006715 | 9.661e-08 |
| expr_interp | 500000 | talma-parent | 0.006110, 0.006036, 0.006713, 0.005943, 0.006212, 0.006180, 0.005937, 0.006379, 0.005719 | 0.005719 | 0.006110 | 0.006713 | 7.346e-08 |
| expr_interp | 500000 | c0 | 0.012075, 0.011107, 0.011301, 0.012075, 0.011035, 0.011422, 0.012131, 0.010865, 0.010846 | 0.010846 | 0.011301 | 0.012131 | 2.512e-07 |
| expr_interp | 500000 | c2 | 0.006472, 0.005819, 0.005800, 0.005784, 0.006123, 0.007040, 0.006801, 0.006526, 0.006142 | 0.005784 | 0.006142 | 0.007040 | 1.866e-07 |
| expr_interp | 500000 | rust | 0.006747, 0.006469, 0.006911, 0.006992, 0.007030, 0.006444, 0.006423, 0.006416, 0.006691 | 0.006416 | 0.006691 | 0.007030 | 5.709e-08 |
| expr_interp | 2000000 | talma | 0.022873, 0.021228, 0.022655, 0.021395, 0.020565, 0.022867, 0.022222, 0.020896, 0.022427 | 0.020565 | 0.022222 | 0.022873 | 7.033e-07 |
| expr_interp | 2000000 | talma-parent | 0.022784, 0.022240, 0.022391, 0.022243, 0.022157, 0.021333, 0.022182, 0.021466, 0.021238 | 0.021238 | 0.022182 | 0.022784 | 2.503e-07 |
| expr_interp | 2000000 | c0 | 0.042292, 0.042538, 0.042367, 0.042232, 0.042250, 0.042498, 0.041387, 0.042499, 0.042936 | 0.041387 | 0.042367 | 0.042936 | 1.528e-07 |
| expr_interp | 2000000 | c2 | 0.022658, 0.023673, 0.022764, 0.022205, 0.023033, 0.022700, 0.022881, 0.022456, 0.022637 | 0.022205 | 0.022700 | 0.023673 | 1.499e-07 |
| expr_interp | 2000000 | rust | 0.025555, 0.024610, 0.023910, 0.025324, 0.024832, 0.024659, 0.025064, 0.026631, 0.024559 | 0.023910 | 0.024832 | 0.026631 | 5.282e-07 |
| expr_interp | 8000000 | talma | 0.087384, 0.087597, 0.086548, 0.086547, 0.086796, 0.087516, 0.087938, 0.087453, 0.087865 | 0.086547 | 0.087453 | 0.087938 | 2.531e-07 |
| expr_interp | 8000000 | talma-parent | 0.089711, 0.087714, 0.086997, 0.090072, 0.087198, 0.087742, 0.087144, 0.090570, 0.087579 | 0.086997 | 0.087714 | 0.090570 | 1.745e-06 |
| expr_interp | 8000000 | c0 | 0.167285, 0.167273, 0.170930, 0.164609, 0.166263, 0.166268, 0.166778, 0.167302, 0.166534 | 0.164609 | 0.166778 | 0.170930 | 2.528e-06 |
| expr_interp | 8000000 | c2 | 0.092141, 0.090662, 0.090797, 0.087359, 0.089961, 0.092539, 0.089899, 0.089732, 0.089991 | 0.087359 | 0.089991 | 0.092539 | 2.012e-06 |
| expr_interp | 8000000 | rust | 0.096791, 0.098941, 0.097072, 0.099861, 0.098546, 0.099119, 0.096799, 0.098277, 0.097871 | 0.096791 | 0.098277 | 0.099861 | 1.064e-06 |
| sort_map | 200000 | talma | 0.008813, 0.008667, 0.008834, 0.008166, 0.008097, 0.008618, 0.009361, 0.008174, 0.009058 | 0.008097 | 0.008667 | 0.009361 | 1.667e-07 |
| sort_map | 200000 | talma-parent | 0.008151, 0.008095, 0.008087, 0.008940, 0.009194, 0.008723, 0.008402, 0.008048, 0.009069 | 0.008048 | 0.008402 | 0.009194 | 1.905e-07 |
| sort_map | 200000 | c0 | 0.020494, 0.020867, 0.020603, 0.020959, 0.020456, 0.020517, 0.019671, 0.020270, 0.020517 | 0.019671 | 0.020517 | 0.020959 | 1.218e-07 |
| sort_map | 200000 | c2 | 0.013312, 0.013257, 0.013481, 0.013534, 0.013208, 0.012955, 0.013993, 0.013568, 0.013418 | 0.012955 | 0.013418 | 0.013993 | 7.400e-08 |
| sort_map | 200000 | rust | 0.013302, 0.013378, 0.013039, 0.013692, 0.013463, 0.013622, 0.013714, 0.013168, 0.013479 | 0.013039 | 0.013463 | 0.013714 | 4.781e-08 |
| sort_map | 800000 | talma | 0.038622, 0.038865, 0.039163, 0.039197, 0.035378, 0.035173, 0.035148, 0.035030, 0.035094 | 0.035030 | 0.035378 | 0.039197 | 3.592e-06 |
| sort_map | 800000 | talma-parent | 0.037832, 0.038852, 0.035521, 0.035111, 0.034936, 0.034985, 0.035004, 0.035039, 0.035186 | 0.034936 | 0.035111 | 0.038852 | 1.888e-06 |
| sort_map | 800000 | c0 | 0.086626, 0.086309, 0.086031, 0.086836, 0.087355, 0.087780, 0.090755, 0.090228, 0.089781 | 0.086031 | 0.087355 | 0.090755 | 2.907e-06 |
| sort_map | 800000 | c2 | 0.055531, 0.057535, 0.055824, 0.055557, 0.057842, 0.055597, 0.056067, 0.055940, 0.055512 | 0.055512 | 0.055824 | 0.057842 | 7.095e-07 |
| sort_map | 800000 | rust | 0.056188, 0.057887, 0.055341, 0.060517, 0.055824, 0.055546, 0.055182, 0.057415, 0.056296 | 0.055182 | 0.056188 | 0.060517 | 2.574e-06 |
| sort_map | 3200000 | talma | 0.197607, 0.196043, 0.177957, 0.196250, 0.177266, 0.176762, 0.183284, 0.186112, 0.199414 | 0.176762 | 0.186112 | 0.199414 | 8.037e-05 |
| sort_map | 3200000 | talma-parent | 0.178008, 0.178622, 0.177249, 0.194435, 0.177203, 0.176587, 0.194537, 0.196277, 0.177407 | 0.176587 | 0.178008 | 0.196277 | 6.912e-05 |
| sort_map | 3200000 | c0 | 0.393939, 0.394379, 0.406881, 0.399040, 0.394496, 0.394428, 0.407231, 0.394190, 0.393686 | 0.393686 | 0.394428 | 0.407231 | 2.793e-05 |
| sort_map | 3200000 | c2 | 0.253899, 0.266090, 0.255868, 0.255120, 0.253146, 0.255968, 0.251313, 0.265686, 0.254997 | 0.251313 | 0.255120 | 0.266090 | 2.497e-05 |
| sort_map | 3200000 | rust | 0.262411, 0.265346, 0.253350, 0.258583, 0.260723, 0.259502, 0.261751, 0.259060, 0.253404 | 0.253350 | 0.259502 | 0.265346 | 1.389e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007091 | 0.007049 | -0.000042 | -0.59% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024914 | 0.025109 | 0.000195 | +0.78% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.096392 | 0.096510 | 0.000118 | +0.12% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001540 | 0.001581 | 0.000041 | +2.66% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003208 | 0.003232 | 0.000024 | +0.75% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009735 | 0.009837 | 0.000102 | +1.05% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.005292 | 0.005252 | -0.000040 | -0.76% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.019169 | 0.018368 | -0.000801 | -4.18% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.073656 | 0.071503 | -0.002153 | -2.92% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006110 | 0.006045 | -0.000065 | -1.06% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022182 | 0.022222 | 0.000040 | +0.18% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087714 | 0.087453 | -0.000261 | -0.30% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008402 | 0.008667 | 0.000265 | +3.15% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.035111 | 0.035378 | 0.000267 | +0.76% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.178008 | 0.186112 | 0.008104 | +4.55% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.56x; 64000000->256000000: 3.84x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.04x; 4096->16384: 3.04x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.50x; 400000->1600000: 3.89x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.68x; 2000000->8000000: 3.94x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.08x; 800000->3200000: 5.26x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251504 | 251764 | 251760 | 252368 |
| dir_walk | 16384 | 18808 | 18808 | 18808 | 18808 | 18812 |
| json_filter | 1600000 | 107300 | 107300 | 107784 | 107848 | 108168 |
| expr_interp | 8000000 | 501508 | 501444 | 501628 | 502068 | 502372 |
| sort_map | 3200000 | 26428 | 26500 | 27068 | 27004 | 27376 |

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
| T-W1 | semi-met | literal_search, 256000000 buffer bytes | 0.096510 | 1.05x | 0.48x |
| T-W2 | semi-met | dir_walk, 16384 generated files | 0.009837 | 1.02x | 0.88x |
| T-W3 | not met | json_filter, 1600000 JSON records | 0.071503 | 1.02x | 1.42x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.087453 | 0.97x | 0.89x |
| T-W5 | beat both | sort_map, 3200000 i64 elements | 0.186112 | 0.73x | 0.72x |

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
