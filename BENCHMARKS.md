# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (2213833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`). Self-compile median wall time 0.255255 s (min 0.252393 s, max 0.318746 s, population variance 5.962e-04), peak RSS 180528 KiB, interposer malloc/free/live/requested bytes 4008774/44879/3963895/144752040. Scaling medians: single-file single M=250=0.004800 s, single M=500=0.009528 s, single M=1000=0.018732 s; modules modules K=10 per=25=0.004877 s, modules K=20 per=25=0.008799 s, modules K=40 per=25=0.018427 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.255255 |
| self-compile peak RSS (KiB) | 180528 |
| self-compile malloc count | 4008774 |
| self-compile free count | 44879 |
| self-compile live count | 3963895 |
| self-compile requested bytes | 144752040 |
| single M=250 median (s) | 0.004800 |
| single M=500 median (s) | 0.009528 |
| single M=1000 median (s) | 0.018732 |
| modules K=10 per=25 median (s) | 0.004877 |
| modules K=20 per=25 median (s) | 0.008799 |
| modules K=40 per=25 median (s) | 0.018427 |
| seed | `current/frozen.clif` (2213833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`) |
| source | `current/src/compiler.talma` (sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`) |
| record | `/tmp/talma-ir-bounds-compiler2.md` |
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
| seed size | 2213833 bytes |
| seed sha256 | `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688` |
| source path | `current/src/compiler.talma` |
| source sha256 | `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.35 0.38 0.66 1/2010 1088 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000897 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-ir-bounds-parent/current/frozen.clif` |
| parent source | /tmp/talma-ir-bounds-parent/current/src/compiler.talma |
| parent lib | /tmp/talma-ir-bounds-parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-gs1q8qje/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3919950472 | 3920290909 | 340437 | +0.0087% | `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688` | `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688` |
| single M=250 | 69077739 | 69107746 | 30007 | +0.0434% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 142838415 | 142896172 | 57757 | +0.0404% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 303487616 | 303600873 | 113257 | +0.0373% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 61965145 | 61995152 | 30007 | +0.0484% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 130815796 | 130873553 | 57757 | +0.0442% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 278730549 | 278843806 | 113257 | +0.0406% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.252393 | 0.255255 | 0.318746 | 5.962e-04 | 2213833 | `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 180528 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=4008774 free=44879 live=3963895 requested_bytes=144752040`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 180528 |
| malloc count | 4008774 |
| free count | 44879 |
| live count | 3963895 |
| requested bytes | 144752040 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004664 | 0.004800 | 0.005119 | 1.988e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.009159 | 0.009528 | 0.010010 | 5.712e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.99x |
| single M=1000 | 1000 | 0.018272 | 0.018732 | 0.019497 | 1.229e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 1.97x |

Step median ratios: single M=250->single M=500: 1.99x; single M=500->single M=1000: 1.97x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004593 | 0.004877 | 0.005321 | 3.517e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008701 | 0.008799 | 0.009375 | 5.930e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.80x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017973 | 0.018427 | 0.019024 | 1.312e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.09x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.80x; modules K=20 per=25->modules K=40 per=25: 2.09x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 2213833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-ir-bounds-parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000940, 0.000925, 0.000919, 0.000927, 0.000908, 0.000910, 0.000952, 0.000908, 0.000897 | 0.000897 | 0.000919 | 0.000952 | 2.680e-10 |
| self-compile | child | 0.252580, 0.318746, 0.269641, 0.307554, 0.255255, 0.252470, 0.256293, 0.252393, 0.253648 | 0.252393 | 0.255255 | 0.318746 | 5.962e-04 |
| self-compile | parent | 0.223585, 0.219369, 0.223489, 0.233671, 0.225010, 0.224180, 0.220998, 0.227601, 0.267670 | 0.219369 | 0.224180 | 0.267670 | 1.969e-04 |
| controlled-input self-compile | child | 0.252580, 0.318746, 0.269641, 0.307554, 0.255255, 0.252470, 0.256293, 0.252393, 0.253648 | 0.252393 | 0.255255 | 0.318746 | 5.962e-04 |
| controlled-input self-compile | parent | 0.259632, 0.256915, 0.253718, 0.299716, 0.268310, 0.304843, 0.275246, 0.256188, 0.279449 | 0.253718 | 0.268310 | 0.304843 | 3.208e-04 |
| single M=250 | child | 0.005119, 0.004748, 0.004945, 0.004800, 0.004664, 0.004833, 0.004681, 0.004697, 0.004917 | 0.004664 | 0.004800 | 0.005119 | 1.988e-08 |
| single M=250 | parent | 0.005203, 0.005626, 0.005322, 0.005120, 0.005418, 0.005344, 0.004927, 0.005477, 0.005409 | 0.004927 | 0.005344 | 0.005626 | 3.827e-08 |
| single M=500 | child | 0.009665, 0.009159, 0.009384, 0.010010, 0.009481, 0.009598, 0.009804, 0.009358, 0.009528 | 0.009159 | 0.009528 | 0.010010 | 5.712e-08 |
| single M=500 | parent | 0.009091, 0.009517, 0.009710, 0.009504, 0.009380, 0.008994, 0.009506, 0.009432, 0.009180 | 0.008994 | 0.009432 | 0.009710 | 4.810e-08 |
| single M=1000 | child | 0.019497, 0.018805, 0.018993, 0.018732, 0.018617, 0.018272, 0.018300, 0.018540, 0.018740 | 0.018272 | 0.018732 | 0.019497 | 1.229e-07 |
| single M=1000 | parent | 0.018470, 0.018614, 0.018731, 0.018350, 0.018823, 0.018825, 0.019450, 0.019691, 0.019205 | 0.018350 | 0.018823 | 0.019691 | 1.811e-07 |
| modules K=10 per=25 | child | 0.004877, 0.004841, 0.005321, 0.004976, 0.004946, 0.004593, 0.004826, 0.004810, 0.005047 | 0.004593 | 0.004877 | 0.005321 | 3.517e-08 |
| modules K=10 per=25 | parent | 0.004802, 0.004788, 0.005372, 0.005111, 0.004870, 0.004968, 0.004818, 0.004796, 0.004960 | 0.004788 | 0.004870 | 0.005372 | 3.329e-08 |
| modules K=20 per=25 | child | 0.008888, 0.008769, 0.008701, 0.009375, 0.008792, 0.008789, 0.008799, 0.008866, 0.009372 | 0.008701 | 0.008799 | 0.009375 | 5.930e-08 |
| modules K=20 per=25 | parent | 0.009051, 0.009477, 0.009009, 0.008734, 0.009116, 0.009604, 0.009042, 0.009142, 0.009270 | 0.008734 | 0.009116 | 0.009604 | 6.023e-08 |
| modules K=40 per=25 | child | 0.018427, 0.017973, 0.017984, 0.017986, 0.018587, 0.018529, 0.018187, 0.018810, 0.019024 | 0.017973 | 0.018427 | 0.019024 | 1.312e-07 |
| modules K=40 per=25 | parent | 0.017621, 0.017372, 0.018221, 0.018269, 0.019406, 0.017489, 0.017548, 0.018320, 0.018737 | 0.017372 | 0.018221 | 0.019406 | 4.044e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-ir-bounds-parent/current/frozen.clif` (1951735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`), parent source `/tmp/talma-ir-bounds-parent/current/src/compiler.talma`, parent lib `/tmp/talma-ir-bounds-parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.224180 | 0.255255 | 0.031075 | +13.86% |
| controlled-input self-compile median wall time (s) | 0.268310 | 0.255255 | -0.013055 | -4.87% |
| self-compile peak RSS (KiB) | 160628 | 180528 | 19900 | +12.39% |
| own-source compiler source bytes | 946927 | 1037934 | 91007 | +9.61% |
| own-source CLIF bytes | 1951735 | 2213833 | 262098 | +13.43% |
| compiler .text bytes | 414631 | 473639 | 59008 | +14.23% |
| self-compile malloc | 3573730 | 4008774 | 435044 | +12.17% |
| self-compile free | 41492 | 44879 | 3387 | +8.16% |
| self-compile live | 3532238 | 3963895 | 431657 | +12.22% |
| self-compile requested_bytes | 126144328 | 144752040 | 18607712 | +14.75% |
| single M=250 median (s) | 0.005344 | 0.004800 | -0.000544 | -10.18% |
| single M=500 median (s) | 0.009432 | 0.009528 | 0.000096 | +1.02% |
| single M=1000 median (s) | 0.018823 | 0.018732 | -0.000091 | -0.48% |
| modules K=10 per=25 median (s) | 0.004870 | 0.004877 | 0.000007 | +0.14% |
| modules K=20 per=25 median (s) | 0.009116 | 0.008799 | -0.000317 | -3.48% |
| modules K=40 per=25 median (s) | 0.018221 | 0.018427 | 0.000206 | +1.13% |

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
| literal_search | 256000000 (buffer bytes) | 0.097213 | 0.230036 | 0.091749 | 0.066026 | 0.069670 | 0.42x | 1.06x | 1.47x | 1.40x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010258 | 0.009683 | 0.009852 | 0.009897 | 0.011823 | 1.06x | 1.04x | 1.04x | 0.87x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050948 | 0.242945 | 0.070877 | 0.044957 | 0.044387 | 0.21x | 0.72x | 1.13x | 1.15x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.080409 | 0.167076 | 0.090697 | 0.090365 | 0.091205 | 0.48x | 0.89x | 0.89x | 0.88x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.180088 | 0.405678 | 0.258009 | 0.242816 | 0.164641 | 0.44x | 0.70x | 0.74x | 1.09x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (2213833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| collections root | `collections/lib` |
| collections tree sha256 | `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99` |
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
| host loadavg | 1.12 0.59 0.72 1/2030 1397 |
| cpu frequency | 624.194 MHz |
| instrument floor | 0.000941 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-ir-bounds-parent/current/frozen.clif` (1951735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-ir-bounds-parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent collections root | `/tmp/talma-ir-bounds-parent/collections/lib` |
| parent collections tree sha256 | `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99` |
| parent workload root | `/tmp/talma-ir-bounds-parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-ir-bounds-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-ir-bounds-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-ir-bounds-parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-ir-bounds-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-ir-bounds-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006762 | 0.007248 | 0.007457 | 5.887e-08 | 0.015089 | 0.015270 | 0.015822 | 6.136e-08 | 0.006505 | 0.006757 | 0.006921 | 1.760e-08 | 0.004853 | 0.004920 | 0.005728 | 1.029e-07 | 0.005090 | 0.005758 | 0.006083 | 1.561e-07 | 0.47x | 1.07x | 1.47x | 1.26x |
| 64000000 | 0.024715 | 0.025255 | 0.026006 | 1.246e-07 | 0.056062 | 0.057004 | 0.060517 | 1.670e-06 | 0.022661 | 0.023907 | 0.024819 | 4.824e-07 | 0.016045 | 0.016875 | 0.018277 | 5.285e-07 | 0.017056 | 0.018622 | 0.021247 | 1.824e-06 | 0.44x | 1.06x | 1.50x | 1.36x |
| 256000000 | 0.095185 | 0.097213 | 0.101846 | 4.734e-06 | 0.222554 | 0.230036 | 0.235012 | 2.440e-05 | 0.090592 | 0.091749 | 0.101551 | 1.007e-05 | 0.064010 | 0.066026 | 0.078042 | 1.950e-05 | 0.067743 | 0.069670 | 0.080093 | 1.953e-05 | 0.42x | 1.06x | 1.47x | 1.40x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001577 | 0.001653 | 0.002217 | 3.904e-08 | 0.001570 | 0.001631 | 0.001807 | 5.609e-09 | 0.001564 | 0.001580 | 0.001724 | 2.630e-09 | 0.001556 | 0.001631 | 0.001857 | 6.925e-09 | 0.001736 | 0.001761 | 0.001820 | 6.660e-10 | 1.01x | 1.05x | 1.01x | 0.94x |
| 4096 | 0.003086 | 0.003250 | 0.004086 | 8.118e-08 | 0.003171 | 0.003223 | 0.003279 | 1.582e-09 | 0.003193 | 0.003217 | 0.003714 | 2.479e-08 | 0.002882 | 0.003234 | 0.004947 | 3.636e-07 | 0.003560 | 0.003573 | 0.003961 | 1.484e-08 | 1.01x | 1.01x | 1.00x | 0.91x |
| 16384 | 0.009755 | 0.010258 | 0.011711 | 3.991e-07 | 0.009544 | 0.009683 | 0.011542 | 3.602e-07 | 0.009618 | 0.009852 | 0.010894 | 1.311e-07 | 0.009754 | 0.009897 | 0.011653 | 3.234e-07 | 0.011135 | 0.011823 | 0.013705 | 7.150e-07 | 1.06x | 1.04x | 1.04x | 0.87x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003867 | 0.003949 | 0.004145 | 6.846e-09 | 0.015560 | 0.015747 | 0.016123 | 2.672e-08 | 0.004936 | 0.005262 | 0.005549 | 2.972e-08 | 0.003484 | 0.003506 | 0.003655 | 3.354e-09 | 0.003417 | 0.003480 | 0.003684 | 1.005e-08 | 0.25x | 0.75x | 1.13x | 1.13x |
| 400000 | 0.012872 | 0.013282 | 0.013574 | 5.522e-08 | 0.060882 | 0.061521 | 0.062485 | 2.199e-07 | 0.017832 | 0.018263 | 0.018941 | 1.189e-07 | 0.011423 | 0.011812 | 0.012222 | 5.444e-08 | 0.011122 | 0.011333 | 0.012276 | 1.024e-07 | 0.22x | 0.73x | 1.12x | 1.17x |
| 1600000 | 0.050700 | 0.050948 | 0.051986 | 2.172e-07 | 0.241262 | 0.242945 | 0.245074 | 1.205e-06 | 0.069604 | 0.070877 | 0.072199 | 6.259e-07 | 0.044663 | 0.044957 | 0.045806 | 9.957e-08 | 0.043690 | 0.044387 | 0.045711 | 3.592e-07 | 0.21x | 0.72x | 1.13x | 1.15x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005338 | 0.005458 | 0.006878 | 2.513e-07 | 0.010891 | 0.011300 | 0.011614 | 6.163e-08 | 0.005837 | 0.006394 | 0.006877 | 1.109e-07 | 0.005903 | 0.005998 | 0.007187 | 1.857e-07 | 0.006031 | 0.006573 | 0.006883 | 8.087e-08 | 0.48x | 0.85x | 0.91x | 0.83x |
| 2000000 | 0.019363 | 0.020696 | 0.021389 | 5.396e-07 | 0.041720 | 0.042149 | 0.043373 | 1.848e-07 | 0.021879 | 0.022911 | 0.024188 | 5.263e-07 | 0.021517 | 0.022901 | 0.023531 | 4.912e-07 | 0.021727 | 0.023111 | 0.025170 | 9.828e-07 | 0.49x | 0.90x | 0.90x | 0.90x |
| 8000000 | 0.079553 | 0.080409 | 0.081828 | 3.784e-07 | 0.165651 | 0.167076 | 0.167693 | 5.519e-07 | 0.088810 | 0.090697 | 0.092205 | 1.439e-06 | 0.089007 | 0.090365 | 0.093427 | 1.396e-06 | 0.090236 | 0.091205 | 0.092329 | 5.839e-07 | 0.48x | 0.89x | 0.89x | 0.88x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008209 | 0.008508 | 0.009590 | 1.912e-07 | 0.020166 | 0.020709 | 0.020877 | 5.047e-08 | 0.012920 | 0.013512 | 0.013797 | 7.135e-08 | 0.012047 | 0.012519 | 0.012971 | 5.666e-08 | 0.007168 | 0.007212 | 0.008314 | 1.218e-07 | 0.41x | 0.63x | 0.68x | 1.18x |
| 800000 | 0.034456 | 0.035192 | 0.039406 | 3.589e-06 | 0.087044 | 0.089007 | 0.090964 | 1.395e-06 | 0.054780 | 0.056331 | 0.057866 | 7.476e-07 | 0.051483 | 0.053659 | 0.054590 | 9.818e-07 | 0.030917 | 0.033281 | 0.033572 | 9.908e-07 | 0.40x | 0.62x | 0.66x | 1.06x |
| 3200000 | 0.174350 | 0.180088 | 0.228382 | 2.781e-04 | 0.395097 | 0.405678 | 0.407249 | 2.363e-05 | 0.255217 | 0.258009 | 0.263284 | 5.086e-06 | 0.234226 | 0.242816 | 0.247745 | 2.649e-05 | 0.158604 | 0.164641 | 0.169481 | 1.969e-05 | 0.44x | 0.70x | 0.74x | 1.09x |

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
| empty-process floor | control | control | 0.000974, 0.000994, 0.000954, 0.000952, 0.000944, 0.000942, 0.000941, 0.000943, 0.000944 | 0.000941 | 0.000944 | 0.000994 | 2.931e-10 |
| literal_search | 16000000 | talma | 0.007248, 0.007287, 0.007394, 0.007457, 0.007442, 0.007123, 0.006995, 0.006762, 0.006847 | 0.006762 | 0.007248 | 0.007457 | 5.887e-08 |
| literal_search | 16000000 | talma-parent | 0.007209, 0.006819, 0.006580, 0.006840, 0.007318, 0.007183, 0.007036, 0.006742, 0.007062 | 0.006580 | 0.007036 | 0.007318 | 5.331e-08 |
| literal_search | 16000000 | c0 | 0.015822, 0.015270, 0.015089, 0.015157, 0.015108, 0.015441, 0.015379, 0.015686, 0.015157 | 0.015089 | 0.015270 | 0.015822 | 6.136e-08 |
| literal_search | 16000000 | c2 | 0.006736, 0.006682, 0.006757, 0.006899, 0.006849, 0.006885, 0.006921, 0.006505, 0.006626 | 0.006505 | 0.006757 | 0.006921 | 1.760e-08 |
| literal_search | 16000000 | clang | 0.004891, 0.004880, 0.005728, 0.005637, 0.005084, 0.004865, 0.004853, 0.004920, 0.005051 | 0.004853 | 0.004920 | 0.005728 | 1.029e-07 |
| literal_search | 16000000 | rust | 0.005760, 0.005090, 0.005121, 0.005971, 0.006083, 0.005758, 0.005847, 0.005128, 0.005108 | 0.005090 | 0.005758 | 0.006083 | 1.561e-07 |
| literal_search | 64000000 | talma | 0.025255, 0.024956, 0.025386, 0.025533, 0.025274, 0.026006, 0.024715, 0.025140, 0.024993 | 0.024715 | 0.025255 | 0.026006 | 1.246e-07 |
| literal_search | 64000000 | talma-parent | 0.024127, 0.025904, 0.024770, 0.023743, 0.025488, 0.024940, 0.025198, 0.025283, 0.024367 | 0.023743 | 0.024940 | 0.025904 | 4.244e-07 |
| literal_search | 64000000 | c0 | 0.056599, 0.057605, 0.056062, 0.056161, 0.057004, 0.056560, 0.060517, 0.057492, 0.058081 | 0.056062 | 0.057004 | 0.060517 | 1.670e-06 |
| literal_search | 64000000 | c2 | 0.023880, 0.024194, 0.022932, 0.024282, 0.022661, 0.022884, 0.024025, 0.024819, 0.023907 | 0.022661 | 0.023907 | 0.024819 | 4.824e-07 |
| literal_search | 64000000 | clang | 0.016875, 0.017277, 0.018277, 0.016485, 0.016045, 0.017175, 0.018034, 0.016681, 0.016191 | 0.016045 | 0.016875 | 0.018277 | 5.285e-07 |
| literal_search | 64000000 | rust | 0.018939, 0.017797, 0.018060, 0.017056, 0.018804, 0.021247, 0.020840, 0.018622, 0.017522 | 0.017056 | 0.018622 | 0.021247 | 1.824e-06 |
| literal_search | 256000000 | talma | 0.097154, 0.095185, 0.097884, 0.095198, 0.096716, 0.101846, 0.097972, 0.101064, 0.097213 | 0.095185 | 0.097213 | 0.101846 | 4.734e-06 |
| literal_search | 256000000 | talma-parent | 0.098092, 0.096716, 0.096771, 0.097173, 0.096971, 0.098569, 0.099578, 0.094445, 0.096276 | 0.094445 | 0.096971 | 0.099578 | 1.915e-06 |
| literal_search | 256000000 | c0 | 0.232267, 0.222554, 0.223614, 0.231346, 0.233787, 0.235012, 0.222565, 0.222956, 0.230036 | 0.222554 | 0.230036 | 0.235012 | 2.440e-05 |
| literal_search | 256000000 | c2 | 0.093927, 0.092323, 0.092622, 0.090592, 0.091155, 0.091192, 0.091749, 0.101551, 0.091582 | 0.090592 | 0.091749 | 0.101551 | 1.007e-05 |
| literal_search | 256000000 | clang | 0.064010, 0.065970, 0.066213, 0.066455, 0.065589, 0.066026, 0.066014, 0.073947, 0.078042 | 0.064010 | 0.066026 | 0.078042 | 1.950e-05 |
| literal_search | 256000000 | rust | 0.067743, 0.068606, 0.068556, 0.076248, 0.069670, 0.077945, 0.069976, 0.080093, 0.069570 | 0.067743 | 0.069670 | 0.080093 | 1.953e-05 |
| dir_walk | 1024 | talma | 0.002217, 0.001831, 0.001853, 0.001653, 0.001589, 0.001602, 0.001588, 0.001577, 0.001674 | 0.001577 | 0.001653 | 0.002217 | 3.904e-08 |
| dir_walk | 1024 | talma-parent | 0.001583, 0.001576, 0.001574, 0.001574, 0.001616, 0.001613, 0.001608, 0.001611, 0.001605 | 0.001574 | 0.001605 | 0.001616 | 2.971e-10 |
| dir_walk | 1024 | c0 | 0.001631, 0.001578, 0.001570, 0.001807, 0.001715, 0.001637, 0.001595, 0.001582, 0.001695 | 0.001570 | 0.001631 | 0.001807 | 5.609e-09 |
| dir_walk | 1024 | c2 | 0.001580, 0.001577, 0.001668, 0.001602, 0.001626, 0.001724, 0.001571, 0.001564, 0.001573 | 0.001564 | 0.001580 | 0.001724 | 2.630e-09 |
| dir_walk | 1024 | clang | 0.001659, 0.001631, 0.001590, 0.001556, 0.001582, 0.001634, 0.001857, 0.001635, 0.001597 | 0.001556 | 0.001631 | 0.001857 | 6.925e-09 |
| dir_walk | 1024 | rust | 0.001763, 0.001820, 0.001801, 0.001742, 0.001761, 0.001769, 0.001749, 0.001736, 0.001759 | 0.001736 | 0.001761 | 0.001820 | 6.660e-10 |
| dir_walk | 4096 | talma | 0.003506, 0.003283, 0.004086, 0.003141, 0.003250, 0.003086, 0.003227, 0.003298, 0.003211 | 0.003086 | 0.003250 | 0.004086 | 8.118e-08 |
| dir_walk | 4096 | talma-parent | 0.003379, 0.004517, 0.003291, 0.003259, 0.003254, 0.003672, 0.003243, 0.003522, 0.003201 | 0.003201 | 0.003291 | 0.004517 | 1.549e-07 |
| dir_walk | 4096 | c0 | 0.003176, 0.003173, 0.003171, 0.003279, 0.003270, 0.003261, 0.003229, 0.003222, 0.003223 | 0.003171 | 0.003223 | 0.003279 | 1.582e-09 |
| dir_walk | 4096 | c2 | 0.003714, 0.003265, 0.003217, 0.003208, 0.003193, 0.003365, 0.003205, 0.003206, 0.003340 | 0.003193 | 0.003217 | 0.003714 | 2.479e-08 |
| dir_walk | 4096 | clang | 0.003609, 0.003234, 0.003277, 0.003004, 0.002976, 0.002882, 0.002952, 0.004947, 0.003340 | 0.002882 | 0.003234 | 0.004947 | 3.636e-07 |
| dir_walk | 4096 | rust | 0.003961, 0.003633, 0.003561, 0.003569, 0.003563, 0.003560, 0.003573, 0.003578, 0.003604 | 0.003560 | 0.003573 | 0.003961 | 1.484e-08 |
| dir_walk | 16384 | talma | 0.011711, 0.010258, 0.009932, 0.009926, 0.010797, 0.011052, 0.009755, 0.009768, 0.010510 | 0.009755 | 0.010258 | 0.011711 | 3.991e-07 |
| dir_walk | 16384 | talma-parent | 0.011240, 0.009995, 0.009727, 0.010158, 0.010167, 0.009847, 0.009767, 0.009709, 0.009707 | 0.009707 | 0.009847 | 0.011240 | 2.113e-07 |
| dir_walk | 16384 | c0 | 0.009554, 0.010082, 0.009756, 0.009683, 0.009544, 0.009636, 0.010230, 0.011542, 0.009659 | 0.009544 | 0.009683 | 0.011542 | 3.602e-07 |
| dir_walk | 16384 | c2 | 0.009751, 0.009862, 0.009800, 0.009852, 0.010894, 0.009884, 0.009640, 0.010017, 0.009618 | 0.009618 | 0.009852 | 0.010894 | 1.311e-07 |
| dir_walk | 16384 | clang | 0.009766, 0.009754, 0.009962, 0.011653, 0.009897, 0.009949, 0.009850, 0.009805, 0.010288 | 0.009754 | 0.009897 | 0.011653 | 3.234e-07 |
| dir_walk | 16384 | rust | 0.011196, 0.011135, 0.011823, 0.013705, 0.012637, 0.012618, 0.011887, 0.011160, 0.011199 | 0.011135 | 0.011823 | 0.013705 | 7.150e-07 |
| json_filter | 100000 | talma | 0.003884, 0.003901, 0.003867, 0.003949, 0.004000, 0.004008, 0.004145, 0.004020, 0.003914 | 0.003867 | 0.003949 | 0.004145 | 6.846e-09 |
| json_filter | 100000 | talma-parent | 0.004080, 0.003902, 0.003923, 0.004080, 0.003991, 0.003895, 0.003904, 0.003916, 0.003952 | 0.003895 | 0.003923 | 0.004080 | 4.873e-09 |
| json_filter | 100000 | c0 | 0.016123, 0.015747, 0.015988, 0.015737, 0.015950, 0.015560, 0.015696, 0.015744, 0.015764 | 0.015560 | 0.015747 | 0.016123 | 2.672e-08 |
| json_filter | 100000 | c2 | 0.005053, 0.005114, 0.005086, 0.005322, 0.004936, 0.005288, 0.005293, 0.005549, 0.005262 | 0.004936 | 0.005262 | 0.005549 | 2.972e-08 |
| json_filter | 100000 | clang | 0.003491, 0.003517, 0.003484, 0.003506, 0.003492, 0.003486, 0.003591, 0.003655, 0.003587 | 0.003484 | 0.003506 | 0.003655 | 3.354e-09 |
| json_filter | 100000 | rust | 0.003493, 0.003579, 0.003674, 0.003480, 0.003417, 0.003684, 0.003456, 0.003424, 0.003418 | 0.003417 | 0.003480 | 0.003684 | 1.005e-08 |
| json_filter | 400000 | talma | 0.013574, 0.013173, 0.012902, 0.013228, 0.013365, 0.013282, 0.012872, 0.013529, 0.013425 | 0.012872 | 0.013282 | 0.013574 | 5.522e-08 |
| json_filter | 400000 | talma-parent | 0.013033, 0.013324, 0.013005, 0.013076, 0.013230, 0.013551, 0.012964, 0.012853, 0.013439 | 0.012853 | 0.013076 | 0.013551 | 4.914e-08 |
| json_filter | 400000 | c0 | 0.060882, 0.061338, 0.061820, 0.061381, 0.061521, 0.062104, 0.061498, 0.062485, 0.062160 | 0.060882 | 0.061521 | 0.062485 | 2.199e-07 |
| json_filter | 400000 | c2 | 0.018056, 0.018941, 0.018686, 0.018021, 0.018263, 0.018577, 0.018035, 0.018382, 0.017832 | 0.017832 | 0.018263 | 0.018941 | 1.189e-07 |
| json_filter | 400000 | clang | 0.011677, 0.011488, 0.011812, 0.011904, 0.011891, 0.012222, 0.011988, 0.011746, 0.011423 | 0.011423 | 0.011812 | 0.012222 | 5.444e-08 |
| json_filter | 400000 | rust | 0.011333, 0.011501, 0.011443, 0.011293, 0.011264, 0.011545, 0.011122, 0.011232, 0.012276 | 0.011122 | 0.011333 | 0.012276 | 1.024e-07 |
| json_filter | 1600000 | talma | 0.050921, 0.051986, 0.051093, 0.050715, 0.051076, 0.050700, 0.050948, 0.051923, 0.050735 | 0.050700 | 0.050948 | 0.051986 | 2.172e-07 |
| json_filter | 1600000 | talma-parent | 0.051424, 0.052137, 0.052440, 0.050652, 0.051284, 0.053284, 0.050956, 0.051254, 0.050686 | 0.050652 | 0.051284 | 0.053284 | 6.911e-07 |
| json_filter | 1600000 | c0 | 0.243441, 0.242945, 0.241262, 0.245074, 0.242745, 0.244367, 0.243767, 0.242804, 0.242008 | 0.241262 | 0.242945 | 0.245074 | 1.205e-06 |
| json_filter | 1600000 | c2 | 0.069901, 0.070438, 0.069604, 0.071533, 0.071255, 0.070483, 0.072199, 0.070877, 0.071503 | 0.069604 | 0.070877 | 0.072199 | 6.259e-07 |
| json_filter | 1600000 | clang | 0.045806, 0.044663, 0.045040, 0.044957, 0.044990, 0.044905, 0.045020, 0.044824, 0.044700 | 0.044663 | 0.044957 | 0.045806 | 9.957e-08 |
| json_filter | 1600000 | rust | 0.043855, 0.044891, 0.043764, 0.044407, 0.044198, 0.044387, 0.043690, 0.044568, 0.045711 | 0.043690 | 0.044387 | 0.045711 | 3.592e-07 |
| expr_interp | 500000 | talma | 0.006878, 0.005404, 0.005419, 0.005743, 0.006342, 0.005793, 0.005359, 0.005338, 0.005458 | 0.005338 | 0.005458 | 0.006878 | 2.513e-07 |
| expr_interp | 500000 | talma-parent | 0.006120, 0.006396, 0.005406, 0.005352, 0.005425, 0.005837, 0.006179, 0.005444, 0.005591 | 0.005352 | 0.005591 | 0.006396 | 1.386e-07 |
| expr_interp | 500000 | c0 | 0.011614, 0.011393, 0.010891, 0.010973, 0.011095, 0.011555, 0.011227, 0.011300, 0.011549 | 0.010891 | 0.011300 | 0.011614 | 6.163e-08 |
| expr_interp | 500000 | c2 | 0.006800, 0.006877, 0.006592, 0.006072, 0.006020, 0.006394, 0.006271, 0.006404, 0.005837 | 0.005837 | 0.006394 | 0.006877 | 1.109e-07 |
| expr_interp | 500000 | clang | 0.005907, 0.006783, 0.006205, 0.005998, 0.007187, 0.005945, 0.005909, 0.005903, 0.006235 | 0.005903 | 0.005998 | 0.007187 | 1.857e-07 |
| expr_interp | 500000 | rust | 0.006801, 0.006031, 0.006193, 0.006379, 0.006759, 0.006593, 0.006573, 0.006215, 0.006883 | 0.006031 | 0.006573 | 0.006883 | 8.087e-08 |
| expr_interp | 2000000 | talma | 0.020696, 0.019865, 0.020661, 0.021208, 0.019363, 0.021389, 0.021247, 0.020798, 0.019423 | 0.019363 | 0.020696 | 0.021389 | 5.396e-07 |
| expr_interp | 2000000 | talma-parent | 0.020497, 0.021699, 0.021338, 0.020646, 0.021656, 0.019799, 0.020038, 0.020875, 0.020515 | 0.019799 | 0.020646 | 0.021699 | 4.015e-07 |
| expr_interp | 2000000 | c0 | 0.042149, 0.042223, 0.042145, 0.041720, 0.042438, 0.042022, 0.043373, 0.042144, 0.042194 | 0.041720 | 0.042149 | 0.043373 | 1.848e-07 |
| expr_interp | 2000000 | c2 | 0.023604, 0.022409, 0.023863, 0.021879, 0.022326, 0.023231, 0.022911, 0.022691, 0.024188 | 0.021879 | 0.022911 | 0.024188 | 5.263e-07 |
| expr_interp | 2000000 | clang | 0.022201, 0.021530, 0.022997, 0.022911, 0.021517, 0.022901, 0.023531, 0.021765, 0.022997 | 0.021517 | 0.022901 | 0.023531 | 4.912e-07 |
| expr_interp | 2000000 | rust | 0.021727, 0.023111, 0.023468, 0.021915, 0.024010, 0.022606, 0.025170, 0.022862, 0.023199 | 0.021727 | 0.023111 | 0.025170 | 9.828e-07 |
| expr_interp | 8000000 | talma | 0.079553, 0.080180, 0.080409, 0.080137, 0.080951, 0.081828, 0.079935, 0.080558, 0.080492 | 0.079553 | 0.080409 | 0.081828 | 3.784e-07 |
| expr_interp | 8000000 | talma-parent | 0.080114, 0.081689, 0.080861, 0.081423, 0.080544, 0.081319, 0.082473, 0.080246, 0.081621 | 0.080114 | 0.081319 | 0.082473 | 5.230e-07 |
| expr_interp | 8000000 | c0 | 0.165651, 0.166020, 0.167076, 0.166724, 0.167311, 0.167453, 0.167630, 0.165911, 0.167693 | 0.165651 | 0.167076 | 0.167693 | 5.519e-07 |
| expr_interp | 8000000 | c2 | 0.088810, 0.091293, 0.090697, 0.089039, 0.092149, 0.092205, 0.089734, 0.091114, 0.089661 | 0.088810 | 0.090697 | 0.092205 | 1.439e-06 |
| expr_interp | 8000000 | clang | 0.090249, 0.089007, 0.090916, 0.090365, 0.090234, 0.089559, 0.091074, 0.093427, 0.091197 | 0.089007 | 0.090365 | 0.093427 | 1.396e-06 |
| expr_interp | 8000000 | rust | 0.092329, 0.092323, 0.090963, 0.092240, 0.090808, 0.090236, 0.091936, 0.090617, 0.091205 | 0.090236 | 0.091205 | 0.092329 | 5.839e-07 |
| sort_map | 200000 | talma | 0.009590, 0.008508, 0.009264, 0.008268, 0.008715, 0.008448, 0.008209, 0.008739, 0.008411 | 0.008209 | 0.008508 | 0.009590 | 1.912e-07 |
| sort_map | 200000 | talma-parent | 0.008520, 0.008484, 0.009120, 0.008639, 0.008365, 0.008597, 0.008669, 0.009257, 0.008437 | 0.008365 | 0.008597 | 0.009257 | 8.416e-08 |
| sort_map | 200000 | c0 | 0.020521, 0.020865, 0.020780, 0.020709, 0.020166, 0.020591, 0.020382, 0.020768, 0.020877 | 0.020166 | 0.020709 | 0.020877 | 5.047e-08 |
| sort_map | 200000 | c2 | 0.013512, 0.013715, 0.013635, 0.013622, 0.013126, 0.013797, 0.013425, 0.012920, 0.013453 | 0.012920 | 0.013512 | 0.013797 | 7.135e-08 |
| sort_map | 200000 | clang | 0.012971, 0.012519, 0.012699, 0.012682, 0.012478, 0.012564, 0.012047, 0.012408, 0.012422 | 0.012047 | 0.012519 | 0.012971 | 5.666e-08 |
| sort_map | 200000 | rust | 0.007185, 0.008314, 0.007189, 0.007212, 0.007212, 0.007433, 0.007258, 0.007185, 0.007168 | 0.007168 | 0.007212 | 0.008314 | 1.218e-07 |
| sort_map | 800000 | talma | 0.039268, 0.039406, 0.038102, 0.034975, 0.035118, 0.034456, 0.035203, 0.035192, 0.035030 | 0.034456 | 0.035192 | 0.039406 | 3.589e-06 |
| sort_map | 800000 | talma-parent | 0.034795, 0.036462, 0.038731, 0.034912, 0.036444, 0.038787, 0.034738, 0.034739, 0.038589 | 0.034738 | 0.036444 | 0.038787 | 2.911e-06 |
| sort_map | 800000 | c0 | 0.087044, 0.089007, 0.090033, 0.087118, 0.088884, 0.089472, 0.088962, 0.090964, 0.089196 | 0.087044 | 0.089007 | 0.090964 | 1.395e-06 |
| sort_map | 800000 | c2 | 0.057866, 0.056072, 0.057040, 0.056331, 0.056918, 0.057372, 0.055998, 0.054780, 0.056037 | 0.054780 | 0.056331 | 0.057866 | 7.476e-07 |
| sort_map | 800000 | clang | 0.051483, 0.054144, 0.053978, 0.051985, 0.054195, 0.054590, 0.053092, 0.053659, 0.053655 | 0.051483 | 0.053659 | 0.054590 | 9.818e-07 |
| sort_map | 800000 | rust | 0.033400, 0.033517, 0.033281, 0.033421, 0.033572, 0.033252, 0.030917, 0.033164, 0.031078 | 0.030917 | 0.033281 | 0.033572 | 9.908e-07 |
| sort_map | 3200000 | talma | 0.176996, 0.174350, 0.180088, 0.228382, 0.193570, 0.196749, 0.174745, 0.174788, 0.194692 | 0.174350 | 0.180088 | 0.228382 | 2.781e-04 |
| sort_map | 3200000 | talma-parent | 0.185344, 0.174358, 0.197262, 0.200780, 0.177209, 0.197572, 0.196103, 0.206389, 0.190516 | 0.174358 | 0.196103 | 0.206389 | 1.039e-04 |
| sort_map | 3200000 | c0 | 0.401387, 0.407249, 0.395660, 0.406222, 0.395097, 0.397024, 0.405678, 0.405879, 0.407198 | 0.395097 | 0.405678 | 0.407249 | 2.363e-05 |
| sort_map | 3200000 | c2 | 0.257949, 0.260901, 0.256734, 0.259804, 0.258452, 0.263284, 0.257424, 0.255217, 0.258009 | 0.255217 | 0.258009 | 0.263284 | 5.086e-06 |
| sort_map | 3200000 | clang | 0.247745, 0.238198, 0.247282, 0.237303, 0.234226, 0.234260, 0.242816, 0.243642, 0.246600 | 0.234226 | 0.242816 | 0.247745 | 2.649e-05 |
| sort_map | 3200000 | rust | 0.168978, 0.158604, 0.159930, 0.168982, 0.164641, 0.169481, 0.162356, 0.159233, 0.169441 | 0.158604 | 0.164641 | 0.169481 | 1.969e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007036 | 0.007248 | 0.000212 | +3.01% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024940 | 0.025255 | 0.000315 | +1.26% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.096971 | 0.097213 | 0.000242 | +0.25% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001605 | 0.001653 | 0.000048 | +2.99% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003291 | 0.003250 | -0.000041 | -1.25% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009847 | 0.010258 | 0.000411 | +4.17% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003923 | 0.003949 | 0.000026 | +0.66% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013076 | 0.013282 | 0.000206 | +1.58% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051284 | 0.050948 | -0.000336 | -0.66% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005591 | 0.005458 | -0.000133 | -2.38% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020646 | 0.020696 | 0.000050 | +0.24% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081319 | 0.080409 | -0.000910 | -1.12% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008597 | 0.008508 | -0.000089 | -1.04% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.036444 | 0.035192 | -0.001252 | -3.44% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.196103 | 0.180088 | -0.016015 | -8.17% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.48x; 64000000->256000000: 3.85x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.97x; 4096->16384: 3.16x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.36x; 400000->1600000: 3.84x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.79x; 2000000->8000000: 3.89x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.14x; 800000->3200000: 5.12x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251500 | 252008 | 251992 | 252064 | 252280 |
| dir_walk | 16384 | 21288 | 21288 | 21288 | 21288 | 21288 | 21292 |
| json_filter | 1600000 | 107300 | 107296 | 107552 | 107792 | 107556 | 108104 |
| expr_interp | 8000000 | 501444 | 501444 | 502068 | 501764 | 501764 | 502060 |
| sort_map | 3200000 | 26508 | 26436 | 27000 | 26996 | 27056 | 27368 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 50936 | 50936 | 0 |
| dir_walk | 321920 | 321912 | -8 | 78440 | 78440 | 0 |
| json_filter | 28712 | 28704 | -8 | 51120 | 51112 | -8 |
| expr_interp | 23576 | 23568 | -8 | 46584 | 46576 | -8 |
| sort_map | 23592 | 23584 | -8 | 46856 | 46848 | -8 |

## Safe peers

Separate production safe-peer profile for the same five workloads and deterministic inputs: safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic Rust using `Vec`, slices, iterators, and standard collections with `#![forbid(unsafe_code)]`. C peers are unchanged and shared with the raw profile. The raw profile remains the compiler diagnostic; the safe profile is the product target.

## Safe peer conditions

| item | value |
|---|---|
| collections root | `collections/lib` |
| collections tree sha256 | `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99` |
| safe Talma include roots | `-I stdlib/lib -I collections/lib` |
| safe Rust flags | `-O` |
| safe output equality | raw stdout of talma-safe, rust-safe, talma, talma-parent, c0, c2, clang, and rust compared with `cmp` before timing (eight-way byte-equal) |
| profile contract | raw profile = raw unchecked kernels (gcc -O2, clang -O2, raw Rust rustc -O, raw Talma) is the compiler diagnostic; safe profile = safe idiomatic Talma and safe idiomatic Rust with C peers unchanged is the product target; safety tax = safe/raw median ratios |

## Safe source identity

| workload | language | source | sha256 |
|---|---|---|---|
| literal_search | talma-safe | `benchmarks/workloads/literal_search/safe/literal_search.talma` | `4011f9845b6da3b494411f51263664de5d7751898bf8345771a13411e4c6ed5d` |
| literal_search | rust-safe | `benchmarks/workloads/literal_search/safe/literal_search.rs` | `4f6b33c3bf07dae8dc458113ab1bbfc267e2168f907ac992a08c9caea593924c` |
| literal_search | c-shared | `benchmarks/workloads/literal_search/literal_search.c` | `084c5c316bdf15ef3f0b84298be1b3ec91d2cb55b552a1ee2d1506ebf2ca2de9` |
| dir_walk | talma-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.talma` | `421f74374c085144591210479738c19565ac419326cf540b3d770733e6401374` |
| dir_walk | rust-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.rs` | `75bdabafc865fdb7e65a7097629cdbac68b2f87a824edb05b36ac6f0969b7db6` |
| dir_walk | c-shared | `benchmarks/workloads/dir_walk/dir_walk.c` | `ed74f71ee4537ed5aeb66c057c260832f2e708b0ab2b7ee535c658d957e2c8f2` |
| json_filter | talma-safe | `benchmarks/workloads/json_filter/safe/json_filter.talma` | `5babfdfdb62276fe8b9c18a66ef3db635c1d27f010086747f032a57b5a512dc5` |
| json_filter | rust-safe | `benchmarks/workloads/json_filter/safe/json_filter.rs` | `5d7532dfb88edd2e39e3ebdf30565bfb5d6ba989ed02cea2b1319337adc16d8d` |
| json_filter | c-shared | `benchmarks/workloads/json_filter/json_filter.c` | `eb935560503fe948a259214abd2e327c408fa60fdac69efcf13799f2fdcbaa07` |
| expr_interp | talma-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.talma` | `0806f85527eb5e8380373f843e5066325b6a121bd34c67c03a674aab6e695eb8` |
| expr_interp | rust-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.rs` | `2b6749a50821309abeaa55d619d75e84ee7f5ee14da6f6afd2c7c5baa8cdb187` |
| expr_interp | c-shared | `benchmarks/workloads/expr_interp/expr_interp.c` | `14708439d23245dec00b1bae7433e8787000775cc38757edf3441c76d9500669` |
| sort_map | talma-safe | `benchmarks/workloads/sort_map/safe/sort_map.talma` | `d1b4fb62d257921dc475a0b662aff18c4ada6cb7f98eac08913ba708d13734f9` |
| sort_map | rust-safe | `benchmarks/workloads/sort_map/safe/sort_map.rs` | `f0642c9ada6a25eb3ccbfd01081f9c87404451b2b633e256d393e1d3804bccff` |
| sort_map | c-shared | `benchmarks/workloads/sort_map/sort_map.c` | `8bb010d47dae978ea1b6a2733141045b084c1895afe7b8c586e38c9ded83a442` |

The parent tree contains all ten safe Talma and safe Rust sources, and none of those sources changed in this tier. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.141628 | 0.084952 | 0.091749 | 0.066026 | 1.54x | 2.15x | 1.67x | 1.46x | 1.22x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010314 | 0.011326 | 0.009852 | 0.009897 | 1.05x | 1.04x | 0.91x | 1.01x | 0.96x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.126982 | 0.054672 | 0.070877 | 0.044957 | 1.79x | 2.82x | 2.32x | 2.49x | 1.23x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.123804 | 0.098575 | 0.090697 | 0.090365 | 1.37x | 1.37x | 1.26x | 1.54x | 1.08x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.309664 | 0.260706 | 0.258009 | 0.242816 | 1.20x | 1.28x | 1.19x | 1.72x | 1.58x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.009992 | 0.010369 | 0.011029 | 1.191e-07 | 0.006357 | 0.006999 | 0.007789 | 1.937e-07 | 1.53x | 2.11x | 1.48x | 1.43x | 1.22x |
| 64000000 | 0.033069 | 0.036221 | 0.039536 | 2.901e-06 | 0.021200 | 0.022489 | 0.026571 | 3.369e-06 | 1.52x | 2.15x | 1.61x | 1.43x | 1.21x |
| 256000000 | 0.137979 | 0.141628 | 0.148352 | 1.116e-05 | 0.082919 | 0.084952 | 0.096927 | 1.808e-05 | 1.54x | 2.15x | 1.67x | 1.46x | 1.22x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001599 | 0.001604 | 0.001680 | 6.527e-10 | 0.001665 | 0.001750 | 0.001790 | 1.322e-09 | 1.02x | 0.98x | 0.92x | 0.97x | 0.99x |
| 4096 | 0.003276 | 0.003334 | 0.003485 | 3.991e-09 | 0.003527 | 0.003684 | 0.003986 | 1.470e-08 | 1.04x | 1.03x | 0.90x | 1.03x | 1.03x |
| 16384 | 0.010103 | 0.010314 | 0.011147 | 9.090e-08 | 0.011299 | 0.011326 | 0.011693 | 1.901e-08 | 1.05x | 1.04x | 0.91x | 1.01x | 0.96x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.008387 | 0.008541 | 0.008670 | 5.223e-09 | 0.004105 | 0.004148 | 0.004295 | 2.741e-09 | 1.62x | 2.44x | 2.06x | 2.16x | 1.19x |
| 400000 | 0.031784 | 0.032250 | 0.032486 | 5.738e-08 | 0.013720 | 0.014109 | 0.014431 | 4.175e-08 | 1.77x | 2.73x | 2.29x | 2.43x | 1.24x |
| 1600000 | 0.126441 | 0.126982 | 0.128171 | 2.756e-07 | 0.053380 | 0.054672 | 0.055600 | 5.328e-07 | 1.79x | 2.82x | 2.32x | 2.49x | 1.23x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.008100 | 0.008215 | 0.008863 | 6.229e-08 | 0.006490 | 0.007048 | 0.007918 | 2.393e-07 | 1.28x | 1.37x | 1.17x | 1.51x | 1.07x |
| 2000000 | 0.030846 | 0.031379 | 0.031670 | 5.760e-08 | 0.023366 | 0.024842 | 0.025349 | 4.739e-07 | 1.37x | 1.37x | 1.26x | 1.52x | 1.07x |
| 8000000 | 0.122995 | 0.123804 | 0.125177 | 4.452e-07 | 0.096205 | 0.098575 | 0.100920 | 1.578e-06 | 1.37x | 1.37x | 1.26x | 1.54x | 1.08x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.010544 | 0.011105 | 0.011978 | 1.468e-07 | 0.012693 | 0.013677 | 0.013898 | 1.159e-07 | 0.82x | 0.89x | 0.81x | 1.31x | 1.90x |
| 800000 | 0.051210 | 0.052487 | 0.057562 | 4.304e-06 | 0.055784 | 0.056470 | 0.058709 | 7.296e-07 | 0.93x | 0.98x | 0.93x | 1.49x | 1.70x |
| 3200000 | 0.297813 | 0.309664 | 0.320726 | 6.108e-05 | 0.258512 | 0.260706 | 0.265319 | 4.575e-06 | 1.20x | 1.28x | 1.19x | 1.72x | 1.58x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.010369, 0.010023, 0.009992, 0.010341, 0.010836, 0.011029, 0.010617, 0.010510, 0.010057 | 0.009992 | 0.010369 | 0.011029 | 1.191e-07 |
| literal_search | 16000000 | rust-safe | 0.006948, 0.007498, 0.006999, 0.006417, 0.006357, 0.006941, 0.007789, 0.007033, 0.007353 | 0.006357 | 0.006999 | 0.007789 | 1.937e-07 |
| literal_search | 64000000 | talma-safe | 0.035790, 0.037990, 0.035355, 0.033069, 0.036258, 0.036289, 0.035161, 0.039536, 0.036221 | 0.033069 | 0.036221 | 0.039536 | 2.901e-06 |
| literal_search | 64000000 | rust-safe | 0.021341, 0.026571, 0.021788, 0.021691, 0.022577, 0.025807, 0.023285, 0.021200, 0.022489 | 0.021200 | 0.022489 | 0.026571 | 3.369e-06 |
| literal_search | 256000000 | talma-safe | 0.144471, 0.137979, 0.141628, 0.144587, 0.138085, 0.138840, 0.148352, 0.140174, 0.143539 | 0.137979 | 0.141628 | 0.148352 | 1.116e-05 |
| literal_search | 256000000 | rust-safe | 0.084685, 0.087382, 0.096927, 0.084952, 0.090911, 0.087287, 0.083188, 0.082919, 0.084189 | 0.082919 | 0.084952 | 0.096927 | 1.808e-05 |
| dir_walk | 1024 | talma-safe | 0.001680, 0.001623, 0.001613, 0.001602, 0.001643, 0.001601, 0.001602, 0.001599, 0.001604 | 0.001599 | 0.001604 | 0.001680 | 6.527e-10 |
| dir_walk | 1024 | rust-safe | 0.001740, 0.001746, 0.001773, 0.001790, 0.001784, 0.001732, 0.001750, 0.001781, 0.001665 | 0.001665 | 0.001750 | 0.001790 | 1.322e-09 |
| dir_walk | 4096 | talma-safe | 0.003334, 0.003310, 0.003330, 0.003447, 0.003327, 0.003485, 0.003276, 0.003362, 0.003335 | 0.003276 | 0.003334 | 0.003485 | 3.991e-09 |
| dir_walk | 4096 | rust-safe | 0.003527, 0.003986, 0.003684, 0.003636, 0.003795, 0.003652, 0.003726, 0.003719, 0.003635 | 0.003527 | 0.003684 | 0.003986 | 1.470e-08 |
| dir_walk | 16384 | talma-safe | 0.010314, 0.010105, 0.010397, 0.011147, 0.010103, 0.010138, 0.010375, 0.010440, 0.010268 | 0.010103 | 0.010314 | 0.011147 | 9.090e-08 |
| dir_walk | 16384 | rust-safe | 0.011307, 0.011693, 0.011556, 0.011457, 0.011326, 0.011311, 0.011299, 0.011305, 0.011544 | 0.011299 | 0.011326 | 0.011693 | 1.901e-08 |
| json_filter | 100000 | talma-safe | 0.008387, 0.008497, 0.008670, 0.008541, 0.008538, 0.008579, 0.008537, 0.008560, 0.008596 | 0.008387 | 0.008541 | 0.008670 | 5.223e-09 |
| json_filter | 100000 | rust-safe | 0.004173, 0.004135, 0.004130, 0.004295, 0.004160, 0.004149, 0.004121, 0.004105, 0.004148 | 0.004105 | 0.004148 | 0.004295 | 2.741e-09 |
| json_filter | 400000 | talma-safe | 0.031784, 0.032450, 0.031860, 0.032081, 0.032486, 0.032374, 0.032250, 0.032092, 0.032359 | 0.031784 | 0.032250 | 0.032486 | 5.738e-08 |
| json_filter | 400000 | rust-safe | 0.014222, 0.014078, 0.014109, 0.014079, 0.014431, 0.013810, 0.014248, 0.014124, 0.013720 | 0.013720 | 0.014109 | 0.014431 | 4.175e-08 |
| json_filter | 1600000 | talma-safe | 0.126462, 0.127384, 0.127065, 0.126982, 0.126618, 0.128171, 0.126441, 0.127258, 0.126622 | 0.126441 | 0.126982 | 0.128171 | 2.756e-07 |
| json_filter | 1600000 | rust-safe | 0.055600, 0.053380, 0.053700, 0.054353, 0.055298, 0.054845, 0.054672, 0.054504, 0.055550 | 0.053380 | 0.054672 | 0.055600 | 5.328e-07 |
| expr_interp | 500000 | talma-safe | 0.008661, 0.008863, 0.008215, 0.008134, 0.008100, 0.008267, 0.008170, 0.008159, 0.008390 | 0.008100 | 0.008215 | 0.008863 | 6.229e-08 |
| expr_interp | 500000 | rust-safe | 0.007918, 0.006985, 0.006559, 0.007700, 0.006490, 0.006494, 0.007263, 0.007327, 0.007048 | 0.006490 | 0.007048 | 0.007918 | 2.393e-07 |
| expr_interp | 2000000 | talma-safe | 0.031457, 0.031670, 0.031191, 0.031379, 0.031193, 0.031457, 0.031403, 0.031005, 0.030846 | 0.030846 | 0.031379 | 0.031670 | 5.760e-08 |
| expr_interp | 2000000 | rust-safe | 0.023859, 0.025088, 0.025349, 0.023527, 0.024842, 0.025037, 0.024382, 0.023366, 0.024873 | 0.023366 | 0.024842 | 0.025349 | 4.739e-07 |
| expr_interp | 8000000 | talma-safe | 0.123804, 0.124618, 0.124195, 0.123746, 0.125177, 0.122995, 0.124225, 0.123560, 0.123058 | 0.122995 | 0.123804 | 0.125177 | 4.452e-07 |
| expr_interp | 8000000 | rust-safe | 0.100920, 0.098218, 0.098149, 0.099532, 0.098575, 0.098994, 0.096205, 0.097472, 0.099261 | 0.096205 | 0.098575 | 0.100920 | 1.578e-06 |
| sort_map | 200000 | talma-safe | 0.011048, 0.011541, 0.011117, 0.011978, 0.010544, 0.011161, 0.011105, 0.010863, 0.011010 | 0.010544 | 0.011105 | 0.011978 | 1.468e-07 |
| sort_map | 200000 | rust-safe | 0.012693, 0.013539, 0.013288, 0.013898, 0.013763, 0.013559, 0.013745, 0.013692, 0.013677 | 0.012693 | 0.013677 | 0.013898 | 1.159e-07 |
| sort_map | 800000 | talma-safe | 0.052468, 0.052962, 0.051210, 0.052487, 0.052888, 0.051587, 0.052210, 0.057562, 0.056532 | 0.051210 | 0.052487 | 0.057562 | 4.304e-06 |
| sort_map | 800000 | rust-safe | 0.057377, 0.056470, 0.056175, 0.056072, 0.055784, 0.057416, 0.056962, 0.058709, 0.056444 | 0.055784 | 0.056470 | 0.058709 | 7.296e-07 |
| sort_map | 3200000 | talma-safe | 0.319384, 0.297813, 0.313517, 0.309664, 0.305399, 0.300411, 0.317281, 0.305591, 0.320726 | 0.297813 | 0.309664 | 0.320726 | 6.108e-05 |
| sort_map | 3200000 | rust-safe | 0.262396, 0.259070, 0.259743, 0.260706, 0.258512, 0.265319, 0.262489, 0.263483, 0.259842 | 0.258512 | 0.260706 | 0.265319 | 4.575e-06 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 268236 | 252316 | 252008 | 251992 | 252064 | 251508 | 252280 |
| dir_walk | 16384 | 21292 | 21296 | 21288 | 21288 | 21288 | 21288 | 21292 |
| json_filter | 1600000 | 107244 | 108164 | 107552 | 107792 | 107556 | 107300 | 108104 |
| expr_interp | 8000000 | 501444 | 502376 | 502068 | 501764 | 501764 | 501444 | 502060 |
| sort_map | 3200000 | 26452 | 26920 | 27000 | 26996 | 27056 | 26508 | 27368 |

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

## Borrow cleanup tier record

Tier `borrow-cleanup` is a stdlib/workload tier on parent `tier/match-drop-placement` at commit `8c7435b611231aecf16abc29b7a18f49a4445829`. Compiler source, assembler source, seed `current/frozen.clif` (1,951,735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`), `stdlib/lib` tree sha256 `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da`, raw workload sources, and C/Rust peers are byte-identical to the parent; no compiler-engine benchmark run applies. The tier removed 252 identity-drop bindings from live collections stdlib and the five safe Talma workloads (map 85, set 69, sort 17, fallible 2; json_filter 32, dir_walk 16, literal_search 12, expr_interp 11, sort_map 8) and 10 local `putB`/`putA` wrapper definitions with 72 call sites (putB 39, putA 33) rewritten to direct `bufPutByte`/`arrPut` calls; zero remain in live scope, and the 1,298 occurrences in `arcs/prereqs/lib/std/pre/*.talma` prototypes are untouched. The borrow-mutator convention is documented in `docs/ARCHITECTURE.md` and the bounded safe source audit is synchronized in `benchmarks/workloads/README.md`.

Child `collections/lib` tree sha256 is `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99`; safe source hashes are in `## Safe source identity`. Parent and child raw and safe outputs are byte-equal at all three sizes for all five workloads before timing. The quiet-host parent-mode session with one warm-up and N=9 timed runs gives largest-size raw medians literal_search 0.097283 s, dir_walk 0.009966 s, json_filter 0.050983 s, expr_interp 0.081439 s, sort_map 0.191644 s and safe medians 0.359072 s, 0.010186 s, 0.140055 s, 0.123372 s, 0.289940 s; Binary sizes raw deltas are -8 bytes on all five and safe deltas are -120, -96, -96, -104, -88 bytes.

Ownership checks at the smallest sizes under the heap interposer report `MFB 3935 3935 0 33711472` for literal_search, `MFB 2650 2650 0 1596536` for dir_walk, `MFB 16 16 0 12800824` for json_filter, `MFB 13 13 0 32000672` for expr_interp, and `MFB 10 10 0 1600456` for sort_map (`malloc == free`, `live == 0`, `malloc > 0`); Valgrind `--leak-check=full --error-exitcode=99 --quiet` exits 0 with empty stderr for all five, and the non-quiet summaries report `in use at exit: 0 bytes in 0 blocks` and `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`. Committed identity-free `r4/fallible_stat` balances with `MFB 37 37 0 4952` and is Valgrind clean under the fixed compiler; the adapted `borrow-rc-fallible-noident` positive arm compiles committed collections and the parent-leak arm still fires. The interposer observes libc `malloc`/`free` counts and requested bytes only; Valgrind observes executed heap accesses and leaks under its own execution environment and cannot see compile-time or unreachable code paths.



## ir-bounds-inline tier record

Tier `ir-bounds-inline` is a compiler tier on parent `tier/borrow-cleanup` at commit `799af19986e97d900b5995a2db81b9e00e0e855d`. It adds the typed core-IR bounds-check and checked call-graph pass in `current/lib/cmp/bounds.talma`, called between `typeCheck` and `emitProgram` in `current/src/compiler.talma`, and records the destination for the typed core-IR/waist optimization pass above `cmp/emit`. `irbIsGuardIf` matches any `TIf` with one literal-136 noreturn extern trap arm and a comparison condition; dominating memory access and exact bounds are checked in the later guard-elimination path. `irbBodyIsChecked` recurses to depth 3, and `irbCompilerMinExpandedNodes = 64` keeps small accessors at or below 64 Term nodes with the unchanged assembler 64-instruction inliner. Hoisting requires a non-invalidating eager subterm and at least two valid uses in the non-invalidating region (`irbCountOccValid`); stores, non-accessor calls, unknown builtins, and shadowing binders invalidate the binding. The pass is structurally a no-op on programs with no top-level guard `TIf` whose branch is a noreturn extern call with literal 136; compiler source and raw workloads keep fixed point and raw CLIF byte identity. The compiler record above records the seven-row deterministic Callgrind Ir engine gate (`delta * 1000 <= parent`, maximum +0.0484%; controlled-input self-compile 3,919,950,472 to 3,920,290,909, +340,437, +0.0087%), compiler cost fields (.text 414,631 to 473,639 bytes, own-source source 946,927 to 1,037,934 bytes, own-source CLIF 1,951,735 to 2,213,833 bytes, self-compile median wall 0.224180 to 0.255255 s, peak RSS 160,628 to 180,528 KiB, interposer malloc/free/live/requested 4,008,774/44,879/3,963,895/144,752,040), and equal parent/child output hashes with controlled-input output equal to the child seed sha256. The workload record above records two-run-identical ten-row preflight (safe literal_search 16M -160,011,685 Ir / -31.7639%, safe json_filter 100000 -24,653,278 Ir / -9.2952%, all other eight rows delta 0, outputs byte-equal), five-workload raw/safe parity at all three sizes before timing, a quiet-host parent-mode N=9 session, and Binary sizes raw deltas -8 bytes on all five and safe deltas 0, 0, -8, -8, -8 bytes for literal_search, dir_walk, json_filter, expr_interp, sort_map. Safe `expr_interp` child CLIF differs from parent only in `std/buffer` `bufSetRangeFrom` and `bufRangeEq`; `execGo`/`genGo` inlined `arrGet`/`arrPut` guards are unchanged because `arrGet`/`arrPut` expanded size is at or below `irbCompilerMinExpandedNodes = 64` and `execGo`/`genGo` are not inlinable candidates, so safe-expr preflight delta is 0 and the remaining residual is deferred as F091 to the follow-on `waist-inliner` or next bounds tier (owner `follow-on waist-inliner or next bounds tier`, trigger `waist-inliner moves general checked-accessor inlining above the assembler or the next bounds tier takes small-accessor guards`, closure criterion `safe expr_interp preflight Ir strictly below parent and execGo/genGo inlined arrGet/arrPut guard cost reduced with byte-equal output, fixed point, and engine allowance preserved`); this tier does not claim to address the safe-expr residual. The pass-specific fixture suite records 11 positive and 4 fire-on-fault arms (restored suite totals 531 positive and 149 fault; full gate totals 714 positive and 513 fault): proven-range guard elimination (2 to 1 exit-136 guard in an arbitrary module/function), cost-model acceptance and rejection preserving out-of-line definitions, exit-136 trap behavior, guard-page canary boundary behavior, store-before-trap ordering, direct hoisting of repeated pure field-accessor length reads (3 to 1 calls) with exit-136 preservation, binder-shadow invalidation preserving the fresh inner length read (3 to 2 calls), and behavioral fire-on-fault mutant arms for unproven guard removal (rc0), over-budget acceptance (overBudget calls 0), swapped guard success/trap arms (rc0 stored4660), and disabled binder-shadow invalidation (rc1), with compile/link success required for all behavioral arms. The follow-on `waist-inliner` boundary is not implemented here: the assembler inliner and its 64-instruction cap remain unchanged for unguarded call sites.


## Goal outcomes

| target | outcome | profile | workload and largest size | Talma median (s) | C-O2 gcc med (s) | C-O2 clang med (s) | peer median (s) | T/C-O2 gcc | T/C-O2 clang | T/peer | safety tax |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.097213 | 0.091749 | 0.066026 | 0.069670 (raw Rust) | 1.06x | 1.47x | 1.40x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.010258 | 0.009852 | 0.009897 | 0.011823 (raw Rust) | 1.04x | 1.04x | 0.87x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.050948 | 0.070877 | 0.044957 | 0.044387 (raw Rust) | 0.72x | 1.13x | 1.15x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.080409 | 0.090697 | 0.090365 | 0.091205 (raw Rust) | 0.89x | 0.89x | 0.88x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.180088 | 0.258009 | 0.242816 | 0.164641 (raw Rust) | 0.70x | 0.74x | 1.09x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.141628 | 0.091749 | 0.066026 | 0.084952 (safe Rust) | 1.54x | 2.15x | 1.67x | Safe Talma/raw Talma 1.46x; Safe Rust/raw Rust 1.22x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.010314 | 0.009852 | 0.009897 | 0.011326 (safe Rust) | 1.05x | 1.04x | 0.91x | Safe Talma/raw Talma 1.01x; Safe Rust/raw Rust 0.96x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.126982 | 0.070877 | 0.044957 | 0.054672 (safe Rust) | 1.79x | 2.82x | 2.32x | Safe Talma/raw Talma 2.49x; Safe Rust/raw Rust 1.23x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.123804 | 0.090697 | 0.090365 | 0.098575 (safe Rust) | 1.37x | 1.37x | 1.26x | Safe Talma/raw Talma 1.54x; Safe Rust/raw Rust 1.08x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.309664 | 0.258009 | 0.242816 | 0.260706 (safe Rust) | 1.20x | 1.28x | 1.19x | Safe Talma/raw Talma 1.72x; Safe Rust/raw Rust 1.58x |


## Workload Callgrind preflight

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
