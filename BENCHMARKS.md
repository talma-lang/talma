# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (2483027 bytes, sha256 `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`). Self-compile median wall time 0.285115 s (min 0.282209 s, max 0.289313 s, population variance 5.054e-06), peak RSS 202420 KiB, interposer malloc/free/live/requested bytes 4474739/48357/4426382/160250544. Scaling medians: single-file single M=250=0.004897 s, single M=500=0.009128 s, single M=1000=0.018421 s; modules modules K=10 per=25=0.004882 s, modules K=20 per=25=0.008807 s, modules K=40 per=25=0.018048 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.285115 |
| self-compile peak RSS (KiB) | 202420 |
| self-compile malloc count | 4474739 |
| self-compile free count | 48357 |
| self-compile live count | 4426382 |
| self-compile requested bytes | 160250544 |
| single M=250 median (s) | 0.004897 |
| single M=500 median (s) | 0.009128 |
| single M=1000 median (s) | 0.018421 |
| modules K=10 per=25 median (s) | 0.004882 |
| modules K=20 per=25 median (s) | 0.008807 |
| modules K=40 per=25 median (s) | 0.018048 |
| seed | `current/frozen.clif` (2483027 bytes, sha256 `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358`) |
| source | `current/src/compiler.talma` (sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`) |
| record | `/tmp/wfh-BENCHMARKS-final6.md` |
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
| seed size | 2483027 bytes |
| seed sha256 | `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358` |
| source path | `current/src/compiler.talma` |
| source sha256 | `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.22 0.65 0.80 1/2010 3891 |
| cpu frequency | 5509.677 MHz |
| empty-process floor | 0.000914 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/wfh-parent/current/frozen.clif` |
| parent source | /tmp/wfh-parent/current/src/compiler.talma |
| parent lib | /tmp/wfh-parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-zwwn7ctb/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 4453368080 | 4453368081 | 1 | +0.0000% | `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358` | `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358` |
| single M=250 | 69137267 | 69137268 | 1 | +0.0000% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 142952943 | 142952944 | 1 | +0.0000% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 303712144 | 303712145 | 1 | +0.0000% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 62024673 | 62024674 | 1 | +0.0000% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 130930324 | 130930325 | 1 | +0.0000% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 278955077 | 278955078 | 1 | +0.0000% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.282209 | 0.285115 | 0.289313 | 5.054e-06 | 2483027 | `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 202420 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=4474739 free=48357 live=4426382 requested_bytes=160250544`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 202420 |
| malloc count | 4474739 |
| free count | 48357 |
| live count | 4426382 |
| requested bytes | 160250544 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004737 | 0.004897 | 0.005185 | 1.477e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.009003 | 0.009128 | 0.009758 | 4.964e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.86x |
| single M=1000 | 1000 | 0.017476 | 0.018421 | 0.019001 | 2.630e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.02x |

Step median ratios: single M=250->single M=500: 1.86x; single M=500->single M=1000: 2.02x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004732 | 0.004882 | 0.005167 | 2.695e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008532 | 0.008807 | 0.009062 | 3.278e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.80x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017482 | 0.018048 | 0.018730 | 1.497e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.05x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.80x; modules K=20 per=25->modules K=40 per=25: 2.05x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 2483027 bytes, sha256 `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358`).
Controlled-input self-compile: parent compiler built from `/tmp/wfh-parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000958, 0.000961, 0.000928, 0.000932, 0.000924, 0.000915, 0.000914, 0.000916, 0.000922 | 0.000914 | 0.000924 | 0.000961 | 2.811e-10 |
| self-compile | child | 0.289313, 0.286129, 0.283747, 0.285532, 0.283300, 0.287795, 0.282692, 0.285115, 0.282209 | 0.282209 | 0.285115 | 0.289313 | 5.054e-06 |
| self-compile | parent | 0.261694, 0.263308, 0.272285, 0.265516, 0.262632, 0.268606, 0.268951, 0.271868, 0.264008 | 0.261694 | 0.265516 | 0.272285 | 1.424e-05 |
| controlled-input self-compile | child | 0.289313, 0.286129, 0.283747, 0.285532, 0.283300, 0.287795, 0.282692, 0.285115, 0.282209 | 0.282209 | 0.285115 | 0.289313 | 5.054e-06 |
| controlled-input self-compile | parent | 0.285407, 0.285016, 0.292011, 0.288308, 0.282854, 0.281034, 0.285760, 0.282166, 0.282899 | 0.281034 | 0.285016 | 0.292011 | 1.040e-05 |
| single M=250 | child | 0.004855, 0.004844, 0.005029, 0.004900, 0.004836, 0.004899, 0.004737, 0.005185, 0.004897 | 0.004737 | 0.004897 | 0.005185 | 1.477e-08 |
| single M=250 | parent | 0.005082, 0.005173, 0.004955, 0.005143, 0.005061, 0.005078, 0.004968, 0.005234, 0.005526 | 0.004955 | 0.005082 | 0.005526 | 2.622e-08 |
| single M=500 | child | 0.009128, 0.009278, 0.009319, 0.009076, 0.009006, 0.009321, 0.009003, 0.009758, 0.009111 | 0.009003 | 0.009128 | 0.009758 | 4.964e-08 |
| single M=500 | parent | 0.008734, 0.008667, 0.008755, 0.008904, 0.008941, 0.009158, 0.009446, 0.009280, 0.008979 | 0.008667 | 0.008941 | 0.009446 | 6.167e-08 |
| single M=1000 | child | 0.017476, 0.017515, 0.018374, 0.018514, 0.018443, 0.018730, 0.019001, 0.018421, 0.017719 | 0.017476 | 0.018421 | 0.019001 | 2.630e-07 |
| single M=1000 | parent | 0.018288, 0.017989, 0.018385, 0.018253, 0.018282, 0.018722, 0.018685, 0.018581, 0.017868 | 0.017868 | 0.018288 | 0.018722 | 7.607e-08 |
| modules K=10 per=25 | child | 0.004882, 0.004753, 0.005098, 0.005117, 0.004953, 0.004785, 0.004755, 0.005167, 0.004732 | 0.004732 | 0.004882 | 0.005167 | 2.695e-08 |
| modules K=10 per=25 | parent | 0.004705, 0.004650, 0.004671, 0.004703, 0.004717, 0.004779, 0.004800, 0.004799, 0.005060 | 0.004650 | 0.004717 | 0.005060 | 1.349e-08 |
| modules K=20 per=25 | child | 0.008851, 0.008898, 0.008922, 0.008555, 0.008532, 0.008537, 0.009062, 0.008694, 0.008807 | 0.008532 | 0.008807 | 0.009062 | 3.278e-08 |
| modules K=20 per=25 | parent | 0.008869, 0.009433, 0.008886, 0.008782, 0.009242, 0.008618, 0.009089, 0.008981, 0.008752 | 0.008618 | 0.008886 | 0.009433 | 5.844e-08 |
| modules K=40 per=25 | child | 0.017482, 0.018048, 0.017742, 0.018037, 0.018125, 0.017714, 0.018641, 0.018099, 0.018730 | 0.017482 | 0.018048 | 0.018730 | 1.497e-07 |
| modules K=40 per=25 | parent | 0.017979, 0.018960, 0.018242, 0.017813, 0.017764, 0.017928, 0.017413, 0.017763, 0.017727 | 0.017413 | 0.017813 | 0.018960 | 1.703e-07 |

## Parent-versus-child delta

Parent seed `/tmp/wfh-parent/current/frozen.clif` (2328069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`), parent source `/tmp/wfh-parent/current/src/compiler.talma`, parent lib `/tmp/wfh-parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.265516 | 0.285115 | 0.019599 | +7.38% |
| controlled-input self-compile median wall time (s) | 0.285016 | 0.285115 | 0.000099 | +0.03% |
| self-compile peak RSS (KiB) | 190188 | 202420 | 12232 | +6.43% |
| own-source compiler source bytes | 1082634 | 1142759 | 60125 | +5.55% |
| own-source CLIF bytes | 2328069 | 2483027 | 154958 | +6.66% |
| compiler .text bytes | 500655 | 539111 | 38456 | +7.68% |
| self-compile malloc | 4206639 | 4474739 | 268100 | +6.37% |
| self-compile free | 46139 | 48357 | 2218 | +4.81% |
| self-compile live | 4160500 | 4426382 | 265882 | +6.39% |
| self-compile requested_bytes | 151236952 | 160250544 | 9013592 | +5.96% |
| single M=250 median (s) | 0.005082 | 0.004897 | -0.000185 | -3.64% |
| single M=500 median (s) | 0.008941 | 0.009128 | 0.000187 | +2.09% |
| single M=1000 median (s) | 0.018288 | 0.018421 | 0.000133 | +0.73% |
| modules K=10 per=25 median (s) | 0.004717 | 0.004882 | 0.000165 | +3.50% |
| modules K=20 per=25 median (s) | 0.008886 | 0.008807 | -0.000079 | -0.89% |
| modules K=40 per=25 median (s) | 0.017813 | 0.018048 | 0.000235 | +1.32% |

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
| literal_search | 256000000 (buffer bytes) | 0.096482 | 0.229661 | 0.091077 | 0.065604 | 0.068398 | 0.42x | 1.06x | 1.47x | 1.41x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010373 | 0.009812 | 0.009786 | 0.009831 | 0.011157 | 1.06x | 1.06x | 1.06x | 0.93x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050921 | 0.242168 | 0.069991 | 0.044909 | 0.044201 | 0.21x | 0.73x | 1.13x | 1.15x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.081124 | 0.165911 | 0.090683 | 0.090218 | 0.090707 | 0.49x | 0.89x | 0.90x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.173975 | 0.392623 | 0.256124 | 0.234390 | 0.161160 | 0.44x | 0.68x | 0.74x | 1.08x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (2483027 bytes, sha256 `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358`) |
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
| host loadavg | 0.60 0.84 0.87 1/2021 1255 |
| cpu frequency | 624.194 MHz |
| instrument floor | 0.000946 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/wfh-parent/current/frozen.clif` (2328069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/wfh-parent/stdlib/lib` |
| parent stdlib tree sha256 | `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27` |
| parent collections root | `/tmp/wfh-parent/collections/lib` |
| parent collections tree sha256 | `83d7735b80b09023ad25ab9a3985952d4ba08238f7fe2c13346d1832d5914530` |
| parent workload root | `/tmp/wfh-parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/wfh-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/wfh-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/wfh-parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/wfh-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/wfh-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006959 | 0.007257 | 0.007493 | 2.491e-08 | 0.015152 | 0.015444 | 0.015906 | 7.446e-08 | 0.006511 | 0.006834 | 0.007514 | 1.388e-07 | 0.004886 | 0.005336 | 0.005811 | 1.167e-07 | 0.005099 | 0.005197 | 0.006062 | 9.798e-08 | 0.47x | 1.06x | 1.36x | 1.40x |
| 64000000 | 0.023853 | 0.024916 | 0.026173 | 4.144e-07 | 0.055777 | 0.056437 | 0.057856 | 5.907e-07 | 0.022624 | 0.023386 | 0.024176 | 2.236e-07 | 0.016277 | 0.017699 | 0.017921 | 4.103e-07 | 0.017304 | 0.018912 | 0.019438 | 4.802e-07 | 0.44x | 1.07x | 1.41x | 1.32x |
| 256000000 | 0.095421 | 0.096482 | 0.099999 | 3.151e-06 | 0.221180 | 0.229661 | 0.230897 | 7.723e-06 | 0.090646 | 0.091077 | 0.097498 | 4.921e-06 | 0.064621 | 0.065604 | 0.075184 | 9.457e-06 | 0.067019 | 0.068398 | 0.077490 | 8.896e-06 | 0.42x | 1.06x | 1.47x | 1.41x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001610 | 0.001742 | 0.001969 | 2.098e-08 | 0.001557 | 0.001589 | 0.001628 | 3.717e-10 | 0.001582 | 0.001589 | 0.001609 | 5.444e-11 | 0.001474 | 0.001598 | 0.001688 | 3.619e-09 | 0.001769 | 0.001782 | 0.001970 | 3.709e-09 | 1.10x | 1.10x | 1.09x | 0.98x |
| 4096 | 0.003248 | 0.003355 | 0.004388 | 1.151e-07 | 0.003221 | 0.003255 | 0.003308 | 8.294e-10 | 0.003227 | 0.003275 | 0.003460 | 4.482e-09 | 0.003096 | 0.003249 | 0.003385 | 5.457e-09 | 0.003588 | 0.003674 | 0.003781 | 4.078e-09 | 1.03x | 1.02x | 1.03x | 0.91x |
| 16384 | 0.009912 | 0.010373 | 0.011687 | 4.269e-07 | 0.009740 | 0.009812 | 0.010195 | 2.160e-08 | 0.009687 | 0.009786 | 0.010001 | 1.267e-08 | 0.009600 | 0.009831 | 0.010047 | 1.642e-08 | 0.010951 | 0.011157 | 0.011723 | 6.712e-08 | 1.06x | 1.06x | 1.06x | 0.93x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003864 | 0.003897 | 0.004222 | 1.118e-08 | 0.015646 | 0.015880 | 0.016269 | 4.746e-08 | 0.005067 | 0.005150 | 0.005351 | 9.343e-09 | 0.003518 | 0.003541 | 0.003737 | 7.043e-09 | 0.003491 | 0.003497 | 0.003746 | 1.127e-08 | 0.25x | 0.76x | 1.10x | 1.11x |
| 400000 | 0.012958 | 0.013294 | 0.013720 | 6.431e-08 | 0.060031 | 0.060443 | 0.061848 | 3.859e-07 | 0.017873 | 0.018380 | 0.018880 | 9.058e-08 | 0.011238 | 0.011587 | 0.012577 | 2.115e-07 | 0.011198 | 0.011605 | 0.012008 | 6.552e-08 | 0.22x | 0.72x | 1.15x | 1.15x |
| 1600000 | 0.049858 | 0.050921 | 0.051979 | 3.803e-07 | 0.240410 | 0.242168 | 0.243461 | 1.232e-06 | 0.069694 | 0.069991 | 0.070317 | 5.082e-08 | 0.044325 | 0.044909 | 0.045279 | 6.404e-08 | 0.043422 | 0.044201 | 0.044552 | 1.361e-07 | 0.21x | 0.73x | 1.13x | 1.15x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005316 | 0.005732 | 0.006876 | 3.264e-07 | 0.010947 | 0.011278 | 0.011634 | 4.908e-08 | 0.005855 | 0.006264 | 0.006585 | 6.825e-08 | 0.005909 | 0.006086 | 0.007112 | 1.289e-07 | 0.005988 | 0.006466 | 0.007562 | 2.894e-07 | 0.51x | 0.92x | 0.94x | 0.89x |
| 2000000 | 0.019474 | 0.020154 | 0.021042 | 2.693e-07 | 0.041699 | 0.042193 | 0.043836 | 5.197e-07 | 0.022052 | 0.022662 | 0.024849 | 7.260e-07 | 0.021939 | 0.022843 | 0.025281 | 7.799e-07 | 0.021992 | 0.022991 | 0.023803 | 2.628e-07 | 0.48x | 0.89x | 0.88x | 0.88x |
| 8000000 | 0.079457 | 0.081124 | 0.081593 | 3.439e-07 | 0.165073 | 0.165911 | 0.166782 | 3.035e-07 | 0.088158 | 0.090683 | 0.091928 | 1.655e-06 | 0.088510 | 0.090218 | 0.092917 | 1.327e-06 | 0.088960 | 0.090707 | 0.091403 | 4.213e-07 | 0.49x | 0.89x | 0.90x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.007936 | 0.008420 | 0.009512 | 1.968e-07 | 0.020510 | 0.020755 | 0.020837 | 1.006e-08 | 0.013314 | 0.013415 | 0.013729 | 1.353e-08 | 0.012392 | 0.012572 | 0.012752 | 1.343e-08 | 0.007216 | 0.007281 | 0.007852 | 5.959e-08 | 0.41x | 0.63x | 0.67x | 1.16x |
| 800000 | 0.034545 | 0.035686 | 0.038916 | 3.110e-06 | 0.085715 | 0.088743 | 0.089030 | 2.164e-06 | 0.055571 | 0.056276 | 0.057319 | 3.629e-07 | 0.051010 | 0.051743 | 0.053009 | 7.204e-07 | 0.031915 | 0.033020 | 0.034026 | 4.430e-07 | 0.40x | 0.63x | 0.69x | 1.08x |
| 3200000 | 0.172265 | 0.173975 | 0.194409 | 8.383e-05 | 0.391000 | 0.392623 | 0.404101 | 2.134e-05 | 0.251393 | 0.256124 | 0.261626 | 9.485e-06 | 0.232957 | 0.234390 | 0.245514 | 1.459e-05 | 0.157566 | 0.161160 | 0.168981 | 1.828e-05 | 0.44x | 0.68x | 0.74x | 1.08x |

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
| empty-process floor | control | control | 0.001032, 0.000981, 0.000978, 0.001001, 0.000979, 0.000973, 0.000964, 0.000949, 0.000946 | 0.000946 | 0.000978 | 0.001032 | 6.157e-10 |
| literal_search | 16000000 | talma | 0.007197, 0.007376, 0.007114, 0.007493, 0.007276, 0.006959, 0.007075, 0.007257, 0.007368 | 0.006959 | 0.007257 | 0.007493 | 2.491e-08 |
| literal_search | 16000000 | talma-parent | 0.007237, 0.006938, 0.006572, 0.006924, 0.006627, 0.006800, 0.006957, 0.007083, 0.007584 | 0.006572 | 0.006938 | 0.007584 | 8.548e-08 |
| literal_search | 16000000 | c0 | 0.015906, 0.015813, 0.015784, 0.015844, 0.015444, 0.015186, 0.015423, 0.015428, 0.015152 | 0.015152 | 0.015444 | 0.015906 | 7.446e-08 |
| literal_search | 16000000 | c2 | 0.006834, 0.007514, 0.007301, 0.006989, 0.007304, 0.006531, 0.006520, 0.006511, 0.006577 | 0.006511 | 0.006834 | 0.007514 | 1.388e-07 |
| literal_search | 16000000 | clang | 0.004933, 0.004924, 0.005591, 0.005811, 0.004886, 0.005336, 0.005639, 0.005693, 0.005260 | 0.004886 | 0.005336 | 0.005811 | 1.167e-07 |
| literal_search | 16000000 | rust | 0.005646, 0.005115, 0.005122, 0.006062, 0.005547, 0.005415, 0.005118, 0.005197, 0.005099 | 0.005099 | 0.005197 | 0.006062 | 9.798e-08 |
| literal_search | 64000000 | talma | 0.024653, 0.025716, 0.024606, 0.025278, 0.024916, 0.024866, 0.026173, 0.025416, 0.023853 | 0.023853 | 0.024916 | 0.026173 | 4.144e-07 |
| literal_search | 64000000 | talma-parent | 0.025666, 0.025958, 0.024834, 0.024391, 0.026402, 0.024467, 0.023878, 0.025592, 0.025621 | 0.023878 | 0.025592 | 0.026402 | 6.268e-07 |
| literal_search | 64000000 | c0 | 0.057289, 0.055896, 0.055777, 0.057856, 0.055919, 0.057361, 0.055877, 0.057315, 0.056437 | 0.055777 | 0.056437 | 0.057856 | 5.907e-07 |
| literal_search | 64000000 | c2 | 0.024176, 0.023516, 0.023708, 0.022889, 0.023260, 0.023386, 0.023278, 0.022624, 0.024042 | 0.022624 | 0.023386 | 0.024176 | 2.236e-07 |
| literal_search | 64000000 | clang | 0.017843, 0.016313, 0.017738, 0.017921, 0.017544, 0.017699, 0.016277, 0.016788, 0.017873 | 0.016277 | 0.017699 | 0.017921 | 4.103e-07 |
| literal_search | 64000000 | rust | 0.018939, 0.018912, 0.017304, 0.017948, 0.017887, 0.019192, 0.018158, 0.019125, 0.019438 | 0.017304 | 0.018912 | 0.019438 | 4.802e-07 |
| literal_search | 256000000 | talma | 0.095700, 0.095605, 0.095421, 0.096227, 0.099653, 0.096826, 0.099432, 0.099999, 0.096482 | 0.095421 | 0.096482 | 0.099999 | 3.151e-06 |
| literal_search | 256000000 | talma-parent | 0.100155, 0.096236, 0.097403, 0.096082, 0.099364, 0.092836, 0.097912, 0.097092, 0.093729 | 0.092836 | 0.097092 | 0.100155 | 5.053e-06 |
| literal_search | 256000000 | c0 | 0.229476, 0.229742, 0.221180, 0.230700, 0.230897, 0.229826, 0.229661, 0.228870, 0.229364 | 0.221180 | 0.229661 | 0.230897 | 7.723e-06 |
| literal_search | 256000000 | c2 | 0.090646, 0.090960, 0.091093, 0.091087, 0.091077, 0.097498, 0.090712, 0.094432, 0.090957 | 0.090646 | 0.091077 | 0.097498 | 4.921e-06 |
| literal_search | 256000000 | clang | 0.065280, 0.065604, 0.065447, 0.065671, 0.065646, 0.065356, 0.064621, 0.066227, 0.075184 | 0.064621 | 0.065604 | 0.075184 | 9.457e-06 |
| literal_search | 256000000 | rust | 0.067295, 0.067019, 0.068393, 0.068323, 0.069646, 0.077490, 0.068673, 0.068488, 0.068398 | 0.067019 | 0.068398 | 0.077490 | 8.896e-06 |
| dir_walk | 1024 | talma | 0.001950, 0.001969, 0.001888, 0.001894, 0.001742, 0.001653, 0.001621, 0.001611, 0.001610 | 0.001610 | 0.001742 | 0.001969 | 2.098e-08 |
| dir_walk | 1024 | talma-parent | 0.001616, 0.001593, 0.001595, 0.001588, 0.001590, 0.001593, 0.001584, 0.001811, 0.001618 | 0.001584 | 0.001593 | 0.001811 | 4.644e-09 |
| dir_walk | 1024 | c0 | 0.001557, 0.001628, 0.001605, 0.001589, 0.001577, 0.001595, 0.001587, 0.001577, 0.001605 | 0.001557 | 0.001589 | 0.001628 | 3.717e-10 |
| dir_walk | 1024 | c2 | 0.001609, 0.001589, 0.001594, 0.001590, 0.001594, 0.001589, 0.001584, 0.001582, 0.001588 | 0.001582 | 0.001589 | 0.001609 | 5.444e-11 |
| dir_walk | 1024 | clang | 0.001598, 0.001607, 0.001594, 0.001598, 0.001628, 0.001688, 0.001647, 0.001522, 0.001474 | 0.001474 | 0.001598 | 0.001688 | 3.619e-09 |
| dir_walk | 1024 | rust | 0.001839, 0.001782, 0.001777, 0.001770, 0.001789, 0.001769, 0.001777, 0.001970, 0.001792 | 0.001769 | 0.001782 | 0.001970 | 3.709e-09 |
| dir_walk | 4096 | talma | 0.003355, 0.003275, 0.004388, 0.003580, 0.003423, 0.003274, 0.003438, 0.003273, 0.003248 | 0.003248 | 0.003355 | 0.004388 | 1.151e-07 |
| dir_walk | 4096 | talma-parent | 0.003247, 0.003239, 0.003247, 0.003393, 0.003099, 0.003228, 0.003256, 0.003174, 0.003145 | 0.003099 | 0.003239 | 0.003393 | 6.137e-09 |
| dir_walk | 4096 | c0 | 0.003257, 0.003301, 0.003255, 0.003256, 0.003224, 0.003221, 0.003308, 0.003239, 0.003242 | 0.003221 | 0.003255 | 0.003308 | 8.294e-10 |
| dir_walk | 4096 | c2 | 0.003460, 0.003275, 0.003243, 0.003240, 0.003227, 0.003237, 0.003292, 0.003283, 0.003296 | 0.003227 | 0.003275 | 0.003460 | 4.482e-09 |
| dir_walk | 4096 | clang | 0.003096, 0.003385, 0.003292, 0.003234, 0.003212, 0.003281, 0.003285, 0.003211, 0.003249 | 0.003096 | 0.003249 | 0.003385 | 5.457e-09 |
| dir_walk | 4096 | rust | 0.003768, 0.003704, 0.003773, 0.003674, 0.003666, 0.003644, 0.003781, 0.003645, 0.003588 | 0.003588 | 0.003674 | 0.003781 | 4.078e-09 |
| dir_walk | 16384 | talma | 0.011360, 0.011580, 0.011687, 0.010373, 0.010257, 0.011287, 0.010229, 0.010241, 0.009912 | 0.009912 | 0.010373 | 0.011687 | 4.269e-07 |
| dir_walk | 16384 | talma-parent | 0.010734, 0.009925, 0.009863, 0.009934, 0.009910, 0.009936, 0.010234, 0.010002, 0.009906 | 0.009863 | 0.009934 | 0.010734 | 6.904e-08 |
| dir_walk | 16384 | c0 | 0.009850, 0.010195, 0.009986, 0.009812, 0.010035, 0.009788, 0.009780, 0.009740, 0.009752 | 0.009740 | 0.009812 | 0.010195 | 2.160e-08 |
| dir_walk | 16384 | c2 | 0.009786, 0.009690, 0.009687, 0.009918, 0.010001, 0.009725, 0.009913, 0.009939, 0.009755 | 0.009687 | 0.009786 | 0.010001 | 1.267e-08 |
| dir_walk | 16384 | clang | 0.010047, 0.009600, 0.009779, 0.009831, 0.009823, 0.009924, 0.009957, 0.009832, 0.009688 | 0.009600 | 0.009831 | 0.010047 | 1.642e-08 |
| dir_walk | 16384 | rust | 0.010951, 0.011335, 0.011108, 0.011045, 0.011590, 0.011041, 0.011490, 0.011723, 0.011157 | 0.010951 | 0.011157 | 0.011723 | 6.712e-08 |
| json_filter | 100000 | talma | 0.003937, 0.003884, 0.003897, 0.003871, 0.003864, 0.004222, 0.003937, 0.003864, 0.003934 | 0.003864 | 0.003897 | 0.004222 | 1.118e-08 |
| json_filter | 100000 | talma-parent | 0.003912, 0.003921, 0.004099, 0.004071, 0.003909, 0.003891, 0.003915, 0.003896, 0.003968 | 0.003891 | 0.003915 | 0.004099 | 5.404e-09 |
| json_filter | 100000 | c0 | 0.015904, 0.015977, 0.016226, 0.015670, 0.016269, 0.015670, 0.015880, 0.015646, 0.015809 | 0.015646 | 0.015880 | 0.016269 | 4.746e-08 |
| json_filter | 100000 | c2 | 0.005351, 0.005113, 0.005067, 0.005240, 0.005277, 0.005150, 0.005112, 0.005091, 0.005288 | 0.005067 | 0.005150 | 0.005351 | 9.343e-09 |
| json_filter | 100000 | clang | 0.003542, 0.003518, 0.003541, 0.003523, 0.003518, 0.003539, 0.003731, 0.003561, 0.003737 | 0.003518 | 0.003541 | 0.003737 | 7.043e-09 |
| json_filter | 100000 | rust | 0.003746, 0.003647, 0.003492, 0.003502, 0.003497, 0.003494, 0.003491, 0.003491, 0.003744 | 0.003491 | 0.003497 | 0.003746 | 1.127e-08 |
| json_filter | 400000 | talma | 0.013507, 0.013664, 0.013294, 0.013234, 0.013120, 0.013093, 0.013720, 0.013522, 0.012958 | 0.012958 | 0.013294 | 0.013720 | 6.431e-08 |
| json_filter | 400000 | talma-parent | 0.013709, 0.013882, 0.012881, 0.013274, 0.013159, 0.012973, 0.013186, 0.013127, 0.012878 | 0.012878 | 0.013159 | 0.013882 | 1.095e-07 |
| json_filter | 400000 | c0 | 0.061848, 0.060031, 0.061240, 0.060443, 0.060315, 0.060284, 0.061014, 0.060413, 0.061675 | 0.060031 | 0.060443 | 0.061848 | 3.859e-07 |
| json_filter | 400000 | c2 | 0.017873, 0.018402, 0.018880, 0.018380, 0.017902, 0.018350, 0.018196, 0.018620, 0.018435 | 0.017873 | 0.018380 | 0.018880 | 9.058e-08 |
| json_filter | 400000 | clang | 0.011594, 0.011496, 0.011332, 0.011586, 0.012550, 0.011238, 0.011723, 0.012577, 0.011587 | 0.011238 | 0.011587 | 0.012577 | 2.115e-07 |
| json_filter | 400000 | rust | 0.011272, 0.011605, 0.011703, 0.011198, 0.012008, 0.011553, 0.011266, 0.011782, 0.011690 | 0.011198 | 0.011605 | 0.012008 | 6.552e-08 |
| json_filter | 1600000 | talma | 0.051979, 0.050921, 0.051616, 0.051375, 0.050905, 0.050581, 0.050314, 0.051011, 0.049858 | 0.049858 | 0.050921 | 0.051979 | 3.803e-07 |
| json_filter | 1600000 | talma-parent | 0.050844, 0.049646, 0.049897, 0.051555, 0.050865, 0.051152, 0.051180, 0.050658, 0.050792 | 0.049646 | 0.050844 | 0.051555 | 3.300e-07 |
| json_filter | 1600000 | c0 | 0.242168, 0.243461, 0.243161, 0.243349, 0.243013, 0.240410, 0.240808, 0.241267, 0.241396 | 0.240410 | 0.242168 | 0.243461 | 1.232e-06 |
| json_filter | 1600000 | c2 | 0.070317, 0.069862, 0.070263, 0.069897, 0.070305, 0.069735, 0.069694, 0.069991, 0.070051 | 0.069694 | 0.069991 | 0.070317 | 5.082e-08 |
| json_filter | 1600000 | clang | 0.044965, 0.044670, 0.045071, 0.044325, 0.044765, 0.044910, 0.045279, 0.044909, 0.044761 | 0.044325 | 0.044909 | 0.045279 | 6.404e-08 |
| json_filter | 1600000 | rust | 0.043422, 0.044201, 0.043731, 0.044431, 0.044552, 0.043727, 0.044305, 0.043773, 0.044300 | 0.043422 | 0.044201 | 0.044552 | 1.361e-07 |
| expr_interp | 500000 | talma | 0.005732, 0.005886, 0.005352, 0.005329, 0.005316, 0.005631, 0.005763, 0.006855, 0.006876 | 0.005316 | 0.005732 | 0.006876 | 3.264e-07 |
| expr_interp | 500000 | talma-parent | 0.005606, 0.005538, 0.005341, 0.005318, 0.005388, 0.005908, 0.006039, 0.005563, 0.005328 | 0.005318 | 0.005538 | 0.006039 | 6.034e-08 |
| expr_interp | 500000 | c0 | 0.011237, 0.011391, 0.011278, 0.011423, 0.010947, 0.011634, 0.011429, 0.010948, 0.011077 | 0.010947 | 0.011278 | 0.011634 | 4.908e-08 |
| expr_interp | 500000 | c2 | 0.005894, 0.006288, 0.006308, 0.006400, 0.005867, 0.005855, 0.006264, 0.006585, 0.005880 | 0.005855 | 0.006264 | 0.006585 | 6.825e-08 |
| expr_interp | 500000 | clang | 0.007112, 0.006146, 0.005917, 0.006262, 0.006086, 0.005909, 0.005909, 0.005941, 0.006236 | 0.005909 | 0.006086 | 0.007112 | 1.289e-07 |
| expr_interp | 500000 | rust | 0.007562, 0.006466, 0.005988, 0.006030, 0.006335, 0.006878, 0.006363, 0.007375, 0.007052 | 0.005988 | 0.006466 | 0.007562 | 2.894e-07 |
| expr_interp | 2000000 | talma | 0.020323, 0.019860, 0.019506, 0.019778, 0.019474, 0.020656, 0.020649, 0.020154, 0.021042 | 0.019474 | 0.020154 | 0.021042 | 2.693e-07 |
| expr_interp | 2000000 | talma-parent | 0.020019, 0.020969, 0.019541, 0.019453, 0.019119, 0.020401, 0.019757, 0.020734, 0.021409 | 0.019119 | 0.020019 | 0.021409 | 5.279e-07 |
| expr_interp | 2000000 | c0 | 0.042774, 0.043491, 0.041882, 0.043836, 0.041882, 0.042193, 0.041699, 0.042214, 0.041962 | 0.041699 | 0.042193 | 0.043836 | 5.197e-07 |
| expr_interp | 2000000 | c2 | 0.022983, 0.022505, 0.022662, 0.022052, 0.022060, 0.023115, 0.022532, 0.024849, 0.023870 | 0.022052 | 0.022662 | 0.024849 | 7.260e-07 |
| expr_interp | 2000000 | clang | 0.022843, 0.022546, 0.022682, 0.022869, 0.021939, 0.023365, 0.022561, 0.025281, 0.023146 | 0.021939 | 0.022843 | 0.025281 | 7.799e-07 |
| expr_interp | 2000000 | rust | 0.022560, 0.023803, 0.023266, 0.022421, 0.022719, 0.023079, 0.022991, 0.021992, 0.023316 | 0.021992 | 0.022991 | 0.023803 | 2.628e-07 |
| expr_interp | 8000000 | talma | 0.080691, 0.081178, 0.081262, 0.081054, 0.081124, 0.079457, 0.080826, 0.081374, 0.081593 | 0.079457 | 0.081124 | 0.081593 | 3.439e-07 |
| expr_interp | 8000000 | talma-parent | 0.084575, 0.081761, 0.081814, 0.081365, 0.081763, 0.079042, 0.080625, 0.081446, 0.081496 | 0.079042 | 0.081496 | 0.084575 | 1.834e-06 |
| expr_interp | 8000000 | c0 | 0.166089, 0.165272, 0.166282, 0.165373, 0.165911, 0.165073, 0.166782, 0.165396, 0.166346 | 0.165073 | 0.165911 | 0.166782 | 3.035e-07 |
| expr_interp | 8000000 | c2 | 0.091506, 0.090760, 0.091120, 0.089570, 0.088197, 0.089720, 0.090683, 0.088158, 0.091928 | 0.088158 | 0.090683 | 0.091928 | 1.655e-06 |
| expr_interp | 8000000 | clang | 0.090314, 0.091346, 0.088510, 0.090368, 0.090069, 0.089423, 0.090195, 0.092917, 0.090218 | 0.088510 | 0.090218 | 0.092917 | 1.327e-06 |
| expr_interp | 8000000 | rust | 0.088960, 0.091009, 0.090829, 0.091403, 0.090690, 0.090159, 0.090707, 0.090702, 0.090735 | 0.088960 | 0.090707 | 0.091403 | 4.213e-07 |
| sort_map | 200000 | talma | 0.008561, 0.008353, 0.008620, 0.008060, 0.008420, 0.007936, 0.009512, 0.008045, 0.008557 | 0.007936 | 0.008420 | 0.009512 | 1.968e-07 |
| sort_map | 200000 | talma-parent | 0.008405, 0.008905, 0.008125, 0.008869, 0.008058, 0.008139, 0.009172, 0.009153, 0.008503 | 0.008058 | 0.008503 | 0.009172 | 1.752e-07 |
| sort_map | 200000 | c0 | 0.020755, 0.020510, 0.020693, 0.020809, 0.020612, 0.020837, 0.020692, 0.020797, 0.020787 | 0.020510 | 0.020755 | 0.020837 | 1.006e-08 |
| sort_map | 200000 | c2 | 0.013532, 0.013314, 0.013504, 0.013484, 0.013357, 0.013398, 0.013729, 0.013415, 0.013397 | 0.013314 | 0.013415 | 0.013729 | 1.353e-08 |
| sort_map | 200000 | clang | 0.012572, 0.012392, 0.012648, 0.012677, 0.012420, 0.012752, 0.012651, 0.012516, 0.012489 | 0.012392 | 0.012572 | 0.012752 | 1.343e-08 |
| sort_map | 200000 | rust | 0.007738, 0.007852, 0.007278, 0.007233, 0.007709, 0.007216, 0.007308, 0.007281, 0.007228 | 0.007216 | 0.007281 | 0.007852 | 5.959e-08 |
| sort_map | 800000 | talma | 0.038380, 0.038916, 0.035686, 0.038443, 0.034701, 0.034545, 0.034611, 0.034606, 0.037006 | 0.034545 | 0.035686 | 0.038916 | 3.110e-06 |
| sort_map | 800000 | talma-parent | 0.038586, 0.038019, 0.038747, 0.036260, 0.038400, 0.034756, 0.034492, 0.035952, 0.038256 | 0.034492 | 0.038019 | 0.038747 | 2.566e-06 |
| sort_map | 800000 | c0 | 0.086223, 0.089030, 0.088743, 0.085715, 0.085804, 0.088911, 0.088922, 0.086114, 0.088933 | 0.085715 | 0.088743 | 0.089030 | 2.164e-06 |
| sort_map | 800000 | c2 | 0.055822, 0.055674, 0.057319, 0.056276, 0.057262, 0.056395, 0.056306, 0.055921, 0.055571 | 0.055571 | 0.056276 | 0.057319 | 3.629e-07 |
| sort_map | 800000 | clang | 0.053009, 0.052986, 0.051010, 0.051241, 0.052878, 0.052635, 0.051021, 0.051743, 0.051133 | 0.051010 | 0.051743 | 0.053009 | 7.204e-07 |
| sort_map | 800000 | rust | 0.031915, 0.033020, 0.034026, 0.033088, 0.033372, 0.032070, 0.032752, 0.032199, 0.033429 | 0.031915 | 0.033020 | 0.034026 | 4.430e-07 |
| sort_map | 3200000 | talma | 0.173975, 0.172413, 0.175270, 0.194409, 0.191355, 0.173513, 0.172356, 0.172265, 0.191918 | 0.172265 | 0.173975 | 0.194409 | 8.383e-05 |
| sort_map | 3200000 | talma-parent | 0.193123, 0.192056, 0.172782, 0.173686, 0.173919, 0.196576, 0.194083, 0.194415, 0.174324 | 0.172782 | 0.192056 | 0.196576 | 1.039e-04 |
| sort_map | 3200000 | c0 | 0.391000, 0.392836, 0.392493, 0.402831, 0.404101, 0.392334, 0.392144, 0.392623, 0.395101 | 0.391000 | 0.392623 | 0.404101 | 2.134e-05 |
| sort_map | 3200000 | c2 | 0.255161, 0.261626, 0.257258, 0.259675, 0.251393, 0.256124, 0.255988, 0.253296, 0.259697 | 0.251393 | 0.256124 | 0.261626 | 9.485e-06 |
| sort_map | 3200000 | clang | 0.235620, 0.245514, 0.234390, 0.232957, 0.239324, 0.233512, 0.233182, 0.235055, 0.234339 | 0.232957 | 0.234390 | 0.245514 | 1.459e-05 |
| sort_map | 3200000 | rust | 0.168981, 0.158187, 0.159035, 0.157566, 0.166740, 0.161160, 0.167830, 0.160486, 0.166653 | 0.157566 | 0.161160 | 0.168981 | 1.828e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.006938 | 0.007257 | 0.000319 | +4.60% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025592 | 0.024916 | -0.000676 | -2.64% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.097092 | 0.096482 | -0.000610 | -0.63% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001593 | 0.001742 | 0.000149 | +9.35% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003239 | 0.003355 | 0.000116 | +3.58% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009934 | 0.010373 | 0.000439 | +4.42% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003915 | 0.003897 | -0.000018 | -0.46% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013159 | 0.013294 | 0.000135 | +1.03% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.050844 | 0.050921 | 0.000077 | +0.15% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005538 | 0.005732 | 0.000194 | +3.50% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020019 | 0.020154 | 0.000135 | +0.67% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081496 | 0.081124 | -0.000372 | -0.46% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008503 | 0.008420 | -0.000083 | -0.98% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038019 | 0.035686 | -0.002333 | -6.14% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.192056 | 0.173975 | -0.018081 | -9.41% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.43x; 64000000->256000000: 3.87x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.93x; 4096->16384: 3.09x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.41x; 400000->1600000: 3.83x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.52x; 2000000->8000000: 4.03x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.24x; 800000->3200000: 4.88x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251440 | 251504 | 251764 | 252068 | 251996 | 252280 |
| dir_walk | 16384 | 22292 | 22292 | 22292 | 22292 | 22292 | 22296 |
| json_filter | 1600000 | 107240 | 107296 | 107556 | 107556 | 107556 | 108152 |
| expr_interp | 8000000 | 501508 | 501508 | 501992 | 501764 | 501760 | 502248 |
| sort_map | 3200000 | 26444 | 26508 | 27008 | 26760 | 26992 | 27280 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 55296 | 55288 | -8 |
| dir_walk | 321920 | 321912 | -8 | 78616 | 82704 | 4088 |
| json_filter | 28712 | 28704 | -8 | 51168 | 51160 | -8 |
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
| literal_search | 256000000 (buffer bytes) | 0.038826 | 0.082607 | 0.091077 | 0.065604 | 0.43x | 0.59x | 0.47x | 0.40x | 1.21x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010719 | 0.011341 | 0.009786 | 0.009831 | 1.10x | 1.09x | 0.95x | 1.03x | 1.02x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.124062 | 0.053530 | 0.069991 | 0.044909 | 1.77x | 2.76x | 2.32x | 2.44x | 1.21x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.093304 | 0.097713 | 0.090683 | 0.090218 | 1.03x | 1.03x | 0.95x | 1.15x | 1.08x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.261045 | 0.260786 | 0.256124 | 0.234390 | 1.02x | 1.11x | 1.00x | 1.50x | 1.62x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.003508 | 0.003626 | 0.004300 | 5.927e-08 | 0.006016 | 0.006592 | 0.008270 | 4.296e-07 | 0.53x | 0.68x | 0.55x | 0.50x | 1.27x |
| 64000000 | 0.007731 | 0.008931 | 0.011416 | 1.572e-06 | 0.020752 | 0.021639 | 0.025883 | 2.239e-06 | 0.38x | 0.50x | 0.41x | 0.36x | 1.14x |
| 256000000 | 0.036813 | 0.038826 | 0.042851 | 3.479e-06 | 0.081552 | 0.082607 | 0.098654 | 4.433e-05 | 0.43x | 0.59x | 0.47x | 0.40x | 1.21x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001639 | 0.001651 | 0.001688 | 2.146e-10 | 0.001776 | 0.001816 | 0.001983 | 5.161e-09 | 1.04x | 1.03x | 0.91x | 0.95x | 1.02x |
| 4096 | 0.003409 | 0.003418 | 0.003594 | 3.016e-09 | 0.003657 | 0.003688 | 0.003740 | 5.734e-10 | 1.04x | 1.05x | 0.93x | 1.02x | 1.00x |
| 16384 | 0.010409 | 0.010719 | 0.011071 | 4.038e-08 | 0.011153 | 0.011341 | 0.011461 | 1.185e-08 | 1.10x | 1.09x | 0.95x | 1.03x | 1.02x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.008476 | 0.008612 | 0.009014 | 3.276e-08 | 0.004160 | 0.004369 | 0.004478 | 1.391e-08 | 1.67x | 2.43x | 1.97x | 2.21x | 1.25x |
| 400000 | 0.031112 | 0.031303 | 0.032391 | 1.618e-07 | 0.013688 | 0.014125 | 0.014833 | 1.054e-07 | 1.70x | 2.70x | 2.22x | 2.35x | 1.22x |
| 1600000 | 0.123590 | 0.124062 | 0.125084 | 2.228e-07 | 0.052936 | 0.053530 | 0.056225 | 9.097e-07 | 1.77x | 2.76x | 2.32x | 2.44x | 1.21x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.006144 | 0.006314 | 0.006921 | 5.771e-08 | 0.006484 | 0.006932 | 0.008089 | 2.295e-07 | 1.01x | 1.04x | 0.91x | 1.10x | 1.07x |
| 2000000 | 0.022636 | 0.023474 | 0.024271 | 2.647e-07 | 0.024013 | 0.025044 | 0.025610 | 1.590e-07 | 1.04x | 1.03x | 0.94x | 1.16x | 1.09x |
| 8000000 | 0.092641 | 0.093304 | 0.094328 | 3.837e-07 | 0.097084 | 0.097713 | 0.101394 | 1.635e-06 | 1.03x | 1.03x | 0.95x | 1.15x | 1.08x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.009492 | 0.010956 | 0.011734 | 5.027e-07 | 0.013313 | 0.013502 | 0.013805 | 1.749e-08 | 0.82x | 0.87x | 0.81x | 1.30x | 1.85x |
| 800000 | 0.044967 | 0.048222 | 0.055367 | 8.158e-06 | 0.055055 | 0.056067 | 0.057547 | 4.293e-07 | 0.86x | 0.93x | 0.86x | 1.35x | 1.70x |
| 3200000 | 0.249238 | 0.261045 | 0.284665 | 1.258e-04 | 0.258234 | 0.260786 | 0.265652 | 7.747e-06 | 1.02x | 1.11x | 1.00x | 1.50x | 1.62x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.003626, 0.003534, 0.003517, 0.003508, 0.004300, 0.003791, 0.003909, 0.003575, 0.003640 | 0.003508 | 0.003626 | 0.004300 | 5.927e-08 |
| literal_search | 16000000 | rust-safe | 0.006181, 0.007326, 0.006743, 0.007187, 0.006016, 0.006518, 0.006592, 0.008270, 0.006406 | 0.006016 | 0.006592 | 0.008270 | 4.296e-07 |
| literal_search | 64000000 | talma-safe | 0.009672, 0.007749, 0.011416, 0.010673, 0.008722, 0.008393, 0.008931, 0.007731, 0.010521 | 0.007731 | 0.008931 | 0.011416 | 1.572e-06 |
| literal_search | 64000000 | rust-safe | 0.020752, 0.020951, 0.021639, 0.022089, 0.023062, 0.025883, 0.021262, 0.022128, 0.021170 | 0.020752 | 0.021639 | 0.025883 | 2.239e-06 |
| literal_search | 256000000 | talma-safe | 0.036813, 0.038826, 0.038832, 0.040737, 0.040515, 0.036869, 0.038116, 0.042851, 0.037980 | 0.036813 | 0.038826 | 0.042851 | 3.479e-06 |
| literal_search | 256000000 | rust-safe | 0.093063, 0.081552, 0.082607, 0.098654, 0.082463, 0.097293, 0.081914, 0.082397, 0.084935 | 0.081552 | 0.082607 | 0.098654 | 4.433e-05 |
| dir_walk | 1024 | talma-safe | 0.001688, 0.001647, 0.001654, 0.001656, 0.001648, 0.001639, 0.001674, 0.001645, 0.001651 | 0.001639 | 0.001651 | 0.001688 | 2.146e-10 |
| dir_walk | 1024 | rust-safe | 0.001776, 0.001879, 0.001816, 0.001952, 0.001811, 0.001778, 0.001785, 0.001983, 0.001849 | 0.001776 | 0.001816 | 0.001983 | 5.161e-09 |
| dir_walk | 4096 | talma-safe | 0.003449, 0.003418, 0.003418, 0.003443, 0.003410, 0.003594, 0.003409, 0.003416, 0.003434 | 0.003409 | 0.003418 | 0.003594 | 3.016e-09 |
| dir_walk | 4096 | rust-safe | 0.003712, 0.003688, 0.003657, 0.003675, 0.003709, 0.003740, 0.003680, 0.003704, 0.003673 | 0.003657 | 0.003688 | 0.003740 | 5.734e-10 |
| dir_walk | 16384 | talma-safe | 0.010775, 0.010739, 0.010561, 0.010813, 0.010409, 0.010419, 0.010719, 0.011071, 0.010525 | 0.010409 | 0.010719 | 0.011071 | 4.038e-08 |
| dir_walk | 16384 | rust-safe | 0.011341, 0.011387, 0.011206, 0.011461, 0.011153, 0.011218, 0.011392, 0.011209, 0.011437 | 0.011153 | 0.011341 | 0.011461 | 1.185e-08 |
| json_filter | 100000 | talma-safe | 0.008691, 0.008476, 0.008565, 0.008963, 0.008714, 0.008612, 0.008491, 0.008598, 0.009014 | 0.008476 | 0.008612 | 0.009014 | 3.276e-08 |
| json_filter | 100000 | rust-safe | 0.004160, 0.004397, 0.004245, 0.004471, 0.004478, 0.004193, 0.004375, 0.004183, 0.004369 | 0.004160 | 0.004369 | 0.004478 | 1.391e-08 |
| json_filter | 400000 | talma-safe | 0.031517, 0.032391, 0.031983, 0.031246, 0.031112, 0.031409, 0.031303, 0.031210, 0.031210 | 0.031112 | 0.031303 | 0.032391 | 1.618e-07 |
| json_filter | 400000 | rust-safe | 0.014833, 0.014125, 0.014031, 0.013884, 0.014518, 0.013688, 0.013945, 0.014153, 0.014227 | 0.013688 | 0.014125 | 0.014833 | 1.054e-07 |
| json_filter | 1600000 | talma-safe | 0.124062, 0.124638, 0.124611, 0.123649, 0.123590, 0.124083, 0.125084, 0.123910, 0.123921 | 0.123590 | 0.124062 | 0.125084 | 2.228e-07 |
| json_filter | 1600000 | rust-safe | 0.056225, 0.053145, 0.053530, 0.053900, 0.054576, 0.052936, 0.053693, 0.053271, 0.053378 | 0.052936 | 0.053530 | 0.056225 | 9.097e-07 |
| expr_interp | 500000 | talma-safe | 0.006155, 0.006145, 0.006322, 0.006420, 0.006314, 0.006144, 0.006147, 0.006503, 0.006921 | 0.006144 | 0.006314 | 0.006921 | 5.771e-08 |
| expr_interp | 500000 | rust-safe | 0.006484, 0.006548, 0.007087, 0.007047, 0.006502, 0.006806, 0.007335, 0.008089, 0.006932 | 0.006484 | 0.006932 | 0.008089 | 2.295e-07 |
| expr_interp | 2000000 | talma-safe | 0.022894, 0.023474, 0.023657, 0.023464, 0.022636, 0.024271, 0.022915, 0.023995, 0.023782 | 0.022636 | 0.023474 | 0.024271 | 2.647e-07 |
| expr_interp | 2000000 | rust-safe | 0.025082, 0.024797, 0.025089, 0.024907, 0.024826, 0.025044, 0.025128, 0.025610, 0.024013 | 0.024013 | 0.025044 | 0.025610 | 1.590e-07 |
| expr_interp | 8000000 | talma-safe | 0.094328, 0.092757, 0.094017, 0.093560, 0.093304, 0.094246, 0.092641, 0.092795, 0.093073 | 0.092641 | 0.093304 | 0.094328 | 3.837e-07 |
| expr_interp | 8000000 | rust-safe | 0.097084, 0.099022, 0.097713, 0.097135, 0.097918, 0.097640, 0.101394, 0.097857, 0.097326 | 0.097084 | 0.097713 | 0.101394 | 1.635e-06 |
| sort_map | 200000 | talma-safe | 0.011688, 0.010359, 0.010956, 0.010078, 0.011734, 0.009492, 0.011318, 0.010558, 0.011094 | 0.009492 | 0.010956 | 0.011734 | 5.027e-07 |
| sort_map | 200000 | rust-safe | 0.013657, 0.013450, 0.013564, 0.013502, 0.013313, 0.013502, 0.013443, 0.013805, 0.013575 | 0.013313 | 0.013502 | 0.013805 | 1.749e-08 |
| sort_map | 800000 | talma-safe | 0.044967, 0.055367, 0.045192, 0.047301, 0.049037, 0.049289, 0.048222, 0.047793, 0.048397 | 0.044967 | 0.048222 | 0.055367 | 8.158e-06 |
| sort_map | 800000 | rust-safe | 0.055427, 0.057547, 0.056378, 0.055957, 0.056425, 0.056067, 0.056104, 0.055958, 0.055055 | 0.055055 | 0.056067 | 0.057547 | 4.293e-07 |
| sort_map | 3200000 | talma-safe | 0.268942, 0.284665, 0.249238, 0.253813, 0.258112, 0.261045, 0.256342, 0.274679, 0.276194 | 0.249238 | 0.261045 | 0.284665 | 1.258e-04 |
| sort_map | 3200000 | rust-safe | 0.262429, 0.265652, 0.260786, 0.260174, 0.258234, 0.258655, 0.263916, 0.258348, 0.265350 | 0.258234 | 0.260786 | 0.265652 | 7.747e-06 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267788 | 252368 | 251764 | 252068 | 251996 | 251440 | 252280 |
| dir_walk | 16384 | 22296 | 22300 | 22292 | 22292 | 22292 | 22292 | 22296 |
| json_filter | 1600000 | 107244 | 107856 | 107556 | 107556 | 107556 | 107240 | 108152 |
| expr_interp | 8000000 | 501516 | 501996 | 501992 | 501764 | 501760 | 501508 | 502248 |
| sort_map | 3200000 | 26516 | 27372 | 27008 | 26760 | 26992 | 26444 | 27280 |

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

Safe Talma vs safe Rust is the primary product outcome; status is derived mechanically from the Talma/Rust ratio at recorded two-decimal precision (`<1.00x` ahead, `=1.00x` parity, `>1.00x` behind). `gcc -O2` and `clang -O2` remain the secondary unsafe reference. The three-way rule against `gcc -O2`, `clang -O2`, and the profile Rust median is the secondary C-reference rule; a two-decimal ratio of 1.00x is not a strict lead. No target is marked `met`.

| target | product outcome (safe Talma vs safe Rust) | safe Talma/safe Rust | C-reference rule (secondary: gcc/clang/Rust) | profile | workload and largest size | Talma median (s) | C-O2 gcc med (s) | C-O2 clang med (s) | Rust peer median (s) | T/C-O2 gcc | T/C-O2 clang | T/Rust | safety tax |
|---|---:|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| T-W1 | - | - | not met | raw | literal_search, 256000000 (buffer bytes) | 0.096482 | 0.091077 | 0.065604 | 0.068398 (raw Rust) | 1.06x | 1.47x | 1.41x | - |
| T-W2 | - | - | not met | raw | dir_walk, 16384 (generated files) | 0.010373 | 0.009786 | 0.009831 | 0.011157 (raw Rust) | 1.06x | 1.06x | 0.93x | - |
| T-W3 | - | - | not met | raw | json_filter, 1600000 (JSON records) | 0.050921 | 0.069991 | 0.044909 | 0.044201 (raw Rust) | 0.73x | 1.13x | 1.15x | - |
| T-W4 | - | - | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.081124 | 0.090683 | 0.090218 | 0.090707 (raw Rust) | 0.89x | 0.90x | 0.89x | - |
| T-W5 | - | - | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.173975 | 0.256124 | 0.234390 | 0.161160 (raw Rust) | 0.68x | 0.74x | 1.08x | - |
| S-W1 | ahead | 0.47x | beat both | safe | literal_search, 256000000 (buffer bytes) | 0.038826 | 0.091077 | 0.065604 | 0.082607 (safe Rust) | 0.43x | 0.59x | 0.47x | Safe Talma/raw Talma 0.40x; Safe Rust/raw Rust 1.21x |
| S-W2 | ahead | 0.95x | not met | safe | dir_walk, 16384 (generated files) | 0.010719 | 0.009786 | 0.009831 | 0.011341 (safe Rust) | 1.10x | 1.09x | 0.95x | Safe Talma/raw Talma 1.03x; Safe Rust/raw Rust 1.02x |
| S-W3 | behind | 2.32x | not met | safe | json_filter, 1600000 (JSON records) | 0.124062 | 0.069991 | 0.044909 | 0.053530 (safe Rust) | 1.77x | 2.76x | 2.32x | Safe Talma/raw Talma 2.44x; Safe Rust/raw Rust 1.21x |
| S-W4 | ahead | 0.95x | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.093304 | 0.090683 | 0.090218 | 0.097713 (safe Rust) | 1.03x | 1.03x | 0.95x | Safe Talma/raw Talma 1.15x; Safe Rust/raw Rust 1.08x |
| S-W5 | behind | 1.00x | not met | safe | sort_map, 3200000 (i64 elements) | 0.261045 | 0.256124 | 0.234390 | 0.260786 (safe Rust) | 1.02x | 1.11x | 1.00x | Safe Talma/raw Talma 1.50x; Safe Rust/raw Rust 1.62x |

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
