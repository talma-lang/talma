# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (2205936 bytes, sha256 `6e22bd85751d0d671cc18eabee9a961afd51b5d56d9faa24b8476f4686deba5f`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`). Self-compile median wall time 0.248862 s (min 0.248132 s, max 0.255149 s, population variance 5.048e-06), peak RSS 180360 KiB, interposer malloc/free/live/requested bytes 3993523/44787/3948736/144263264. Scaling medians: single-file single M=250=0.004968 s, single M=500=0.008962 s, single M=1000=0.018548 s; modules modules K=10 per=25=0.004688 s, modules K=20 per=25=0.009084 s, modules K=40 per=25=0.018381 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.248862 |
| self-compile peak RSS (KiB) | 180360 |
| self-compile malloc count | 3993523 |
| self-compile free count | 44787 |
| self-compile live count | 3948736 |
| self-compile requested bytes | 144263264 |
| single M=250 median (s) | 0.004968 |
| single M=500 median (s) | 0.008962 |
| single M=1000 median (s) | 0.018548 |
| modules K=10 per=25 median (s) | 0.004688 |
| modules K=20 per=25 median (s) | 0.009084 |
| modules K=40 per=25 median (s) | 0.018381 |
| seed | `current/frozen.clif` (2205936 bytes, sha256 `6e22bd85751d0d671cc18eabee9a961afd51b5d56d9faa24b8476f4686deba5f`) |
| source | `current/src/compiler.talma` (sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`) |
| record | `/tmp/talma-ir-bounds-compiler.md` |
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
| seed size | 2205936 bytes |
| seed sha256 | `6e22bd85751d0d671cc18eabee9a961afd51b5d56d9faa24b8476f4686deba5f` |
| source path | `current/src/compiler.talma` |
| source sha256 | `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 3.21 2.79 1.93 1/2006 15409 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000915 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-ir-bounds-parent/current/frozen.clif` |
| parent source | /tmp/talma-ir-bounds-parent/current/src/compiler.talma |
| parent lib | /tmp/talma-ir-bounds-parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-n79dt6aa/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3903581893 | 3903921334 | 339441 | +0.0087% | `6e22bd85751d0d671cc18eabee9a961afd51b5d56d9faa24b8476f4686deba5f` | `6e22bd85751d0d671cc18eabee9a961afd51b5d56d9faa24b8476f4686deba5f` |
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
| self-compile | 0.248132 | 0.248862 | 0.255149 | 5.048e-06 | 2205936 | `6e22bd85751d0d671cc18eabee9a961afd51b5d56d9faa24b8476f4686deba5f` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 180360 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3993523 free=44787 live=3948736 requested_bytes=144263264`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 180360 |
| malloc count | 3993523 |
| free count | 44787 |
| live count | 3948736 |
| requested bytes | 144263264 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004940 | 0.004968 | 0.005494 | 2.820e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008743 | 0.008962 | 0.009459 | 4.528e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.80x |
| single M=1000 | 1000 | 0.017939 | 0.018548 | 0.019079 | 1.125e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.07x |

Step median ratios: single M=250->single M=500: 1.80x; single M=500->single M=1000: 2.07x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004635 | 0.004688 | 0.004748 | 1.144e-09 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008723 | 0.009084 | 0.009326 | 4.914e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.94x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017689 | 0.018381 | 0.019557 | 2.944e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.02x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.94x; modules K=20 per=25->modules K=40 per=25: 2.02x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 2205936 bytes, sha256 `6e22bd85751d0d671cc18eabee9a961afd51b5d56d9faa24b8476f4686deba5f`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-ir-bounds-parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000949, 0.000969, 0.001022, 0.000937, 0.000915, 0.000921, 0.000942, 0.000924, 0.000926 | 0.000915 | 0.000937 | 0.001022 | 9.858e-10 |
| self-compile | child | 0.250983, 0.248136, 0.248520, 0.252286, 0.255149, 0.249903, 0.248487, 0.248132, 0.248862 | 0.248132 | 0.248862 | 0.255149 | 5.048e-06 |
| self-compile | parent | 0.219802, 0.216582, 0.223146, 0.217252, 0.216799, 0.219565, 0.222063, 0.216589, 0.220457 | 0.216582 | 0.219565 | 0.223146 | 5.449e-06 |
| controlled-input self-compile | child | 0.250983, 0.248136, 0.248520, 0.252286, 0.255149, 0.249903, 0.248487, 0.248132, 0.248862 | 0.248132 | 0.248862 | 0.255149 | 5.048e-06 |
| controlled-input self-compile | parent | 0.248805, 0.246798, 0.253293, 0.250710, 0.251403, 0.248462, 0.248239, 0.246709, 0.245778 | 0.245778 | 0.248462 | 0.253293 | 5.382e-06 |
| single M=250 | child | 0.004965, 0.005149, 0.004954, 0.004968, 0.005107, 0.005096, 0.004952, 0.004940, 0.005494 | 0.004940 | 0.004968 | 0.005494 | 2.820e-08 |
| single M=250 | parent | 0.004981, 0.005009, 0.005010, 0.004986, 0.005350, 0.005043, 0.005013, 0.005188, 0.004951 | 0.004951 | 0.005010 | 0.005350 | 1.463e-08 |
| single M=500 | child | 0.008779, 0.008743, 0.009048, 0.008962, 0.009061, 0.008755, 0.009459, 0.009042, 0.008849 | 0.008743 | 0.008962 | 0.009459 | 4.528e-08 |
| single M=500 | parent | 0.008839, 0.008820, 0.008852, 0.008774, 0.009472, 0.009349, 0.008978, 0.009296, 0.009602 | 0.008774 | 0.008978 | 0.009602 | 9.103e-08 |
| single M=1000 | child | 0.018548, 0.018557, 0.017939, 0.019079, 0.018689, 0.018556, 0.018297, 0.018319, 0.017974 | 0.017939 | 0.018548 | 0.019079 | 1.125e-07 |
| single M=1000 | parent | 0.017725, 0.019433, 0.018557, 0.018198, 0.018137, 0.018042, 0.018756, 0.018669, 0.018644 | 0.017725 | 0.018557 | 0.019433 | 2.232e-07 |
| modules K=10 per=25 | child | 0.004733, 0.004705, 0.004748, 0.004685, 0.004722, 0.004674, 0.004635, 0.004688, 0.004663 | 0.004635 | 0.004688 | 0.004748 | 1.144e-09 |
| modules K=10 per=25 | parent | 0.004825, 0.004909, 0.004890, 0.004817, 0.004801, 0.004845, 0.004859, 0.004827, 0.004793 | 0.004793 | 0.004827 | 0.004909 | 1.366e-09 |
| modules K=20 per=25 | child | 0.008741, 0.009279, 0.008834, 0.008723, 0.009280, 0.009038, 0.009084, 0.009152, 0.009326 | 0.008723 | 0.009084 | 0.009326 | 4.914e-08 |
| modules K=20 per=25 | parent | 0.008821, 0.008783, 0.009336, 0.008901, 0.008764, 0.008771, 0.009171, 0.009078, 0.009119 | 0.008764 | 0.008901 | 0.009336 | 3.913e-08 |
| modules K=40 per=25 | child | 0.018357, 0.018674, 0.018513, 0.017933, 0.018381, 0.019557, 0.018576, 0.017714, 0.017689 | 0.017689 | 0.018381 | 0.019557 | 2.944e-07 |
| modules K=40 per=25 | parent | 0.017823, 0.017679, 0.018533, 0.018794, 0.018442, 0.018494, 0.017977, 0.017960, 0.018402 | 0.017679 | 0.018402 | 0.018794 | 1.289e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-ir-bounds-parent/current/frozen.clif` (1951735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`), parent source `/tmp/talma-ir-bounds-parent/current/src/compiler.talma`, parent lib `/tmp/talma-ir-bounds-parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.219565 | 0.248862 | 0.029297 | +13.34% |
| controlled-input self-compile median wall time (s) | 0.248462 | 0.248862 | 0.000400 | +0.16% |
| self-compile peak RSS (KiB) | 161852 | 180360 | 18508 | +11.44% |
| own-source compiler source bytes | 946927 | 1033471 | 86544 | +9.14% |
| own-source CLIF bytes | 1951735 | 2205936 | 254201 | +13.02% |
| compiler .text bytes | 414631 | 471479 | 56848 | +13.71% |
| self-compile malloc | 3573730 | 3993523 | 419793 | +11.75% |
| self-compile free | 41492 | 44787 | 3295 | +7.94% |
| self-compile live | 3532238 | 3948736 | 416498 | +11.79% |
| self-compile requested_bytes | 126144328 | 144263264 | 18118936 | +14.36% |
| single M=250 median (s) | 0.005010 | 0.004968 | -0.000042 | -0.84% |
| single M=500 median (s) | 0.008978 | 0.008962 | -0.000016 | -0.18% |
| single M=1000 median (s) | 0.018557 | 0.018548 | -0.000009 | -0.05% |
| modules K=10 per=25 median (s) | 0.004827 | 0.004688 | -0.000139 | -2.88% |
| modules K=20 per=25 median (s) | 0.008901 | 0.009084 | 0.000183 | +2.06% |
| modules K=40 per=25 median (s) | 0.018402 | 0.018381 | -0.000021 | -0.11% |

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
| literal_search | 256000000 (buffer bytes) | 0.097070 | 0.230310 | 0.092425 | 0.066224 | 0.069741 | 0.42x | 1.05x | 1.47x | 1.39x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010002 | 0.009648 | 0.009661 | 0.009651 | 0.011112 | 1.04x | 1.04x | 1.04x | 0.90x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050852 | 0.242130 | 0.070496 | 0.045216 | 0.043592 | 0.21x | 0.72x | 1.12x | 1.17x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.081503 | 0.167264 | 0.090374 | 0.090380 | 0.091394 | 0.49x | 0.90x | 0.90x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.180706 | 0.397395 | 0.257752 | 0.235167 | 0.157798 | 0.45x | 0.70x | 0.77x | 1.15x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (2205936 bytes, sha256 `6e22bd85751d0d671cc18eabee9a961afd51b5d56d9faa24b8476f4686deba5f`) |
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
| host loadavg | 2.05 2.55 1.89 1/2010 15714 |
| cpu frequency | 5527.787 MHz |
| instrument floor | 0.000934 s (empty C process, best of 9) |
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
| 16000000 | 0.006600 | 0.007045 | 0.007686 | 8.927e-08 | 0.014856 | 0.015307 | 0.015882 | 1.041e-07 | 0.006504 | 0.006547 | 0.008058 | 2.764e-07 | 0.004880 | 0.005058 | 0.006032 | 1.125e-07 | 0.005070 | 0.005129 | 0.005325 | 8.457e-09 | 0.46x | 1.08x | 1.39x | 1.37x |
| 64000000 | 0.024695 | 0.025328 | 0.025781 | 8.732e-08 | 0.056271 | 0.057186 | 0.062321 | 3.987e-06 | 0.023092 | 0.023833 | 0.026977 | 1.649e-06 | 0.016579 | 0.017775 | 0.020334 | 1.675e-06 | 0.017279 | 0.018032 | 0.020232 | 7.343e-07 | 0.44x | 1.06x | 1.42x | 1.40x |
| 256000000 | 0.095090 | 0.097070 | 0.099288 | 1.742e-06 | 0.221826 | 0.230310 | 0.231552 | 1.604e-05 | 0.090529 | 0.092425 | 0.094135 | 1.680e-06 | 0.064938 | 0.066224 | 0.076075 | 1.504e-05 | 0.067066 | 0.069741 | 0.073837 | 3.454e-06 | 0.42x | 1.05x | 1.47x | 1.39x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001601 | 0.001628 | 0.002071 | 1.945e-08 | 0.001571 | 0.001585 | 0.001787 | 4.145e-09 | 0.001558 | 0.001592 | 0.001774 | 5.696e-09 | 0.001566 | 0.001638 | 0.001817 | 7.907e-09 | 0.001749 | 0.001759 | 0.001831 | 8.413e-10 | 1.03x | 1.02x | 0.99x | 0.93x |
| 4096 | 0.003157 | 0.003182 | 0.003686 | 2.555e-08 | 0.003160 | 0.003186 | 0.003559 | 1.438e-08 | 0.003142 | 0.003182 | 0.003324 | 2.767e-09 | 0.003097 | 0.003186 | 0.003563 | 1.573e-08 | 0.003589 | 0.003635 | 0.003712 | 1.464e-09 | 1.00x | 1.00x | 1.00x | 0.88x |
| 16384 | 0.009810 | 0.010002 | 0.013477 | 1.322e-06 | 0.009514 | 0.009648 | 0.009817 | 9.839e-09 | 0.009566 | 0.009661 | 0.009895 | 1.283e-08 | 0.009535 | 0.009651 | 0.009772 | 5.148e-09 | 0.010741 | 0.011112 | 0.011413 | 2.833e-08 | 1.04x | 1.04x | 1.04x | 0.90x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003871 | 0.003920 | 0.004343 | 1.969e-08 | 0.015583 | 0.015749 | 0.015954 | 1.436e-08 | 0.005132 | 0.005279 | 0.005478 | 1.227e-08 | 0.003503 | 0.003543 | 0.003783 | 1.216e-08 | 0.003484 | 0.003546 | 0.003715 | 6.059e-09 | 0.25x | 0.74x | 1.11x | 1.11x |
| 400000 | 0.013017 | 0.013417 | 0.013992 | 1.271e-07 | 0.060449 | 0.060821 | 0.062018 | 3.265e-07 | 0.017761 | 0.018060 | 0.019394 | 2.651e-07 | 0.011400 | 0.011698 | 0.011994 | 3.188e-08 | 0.011159 | 0.011563 | 0.012838 | 2.200e-07 | 0.22x | 0.74x | 1.15x | 1.16x |
| 1600000 | 0.050262 | 0.050852 | 0.051500 | 1.378e-07 | 0.239938 | 0.242130 | 0.245485 | 1.996e-06 | 0.069868 | 0.070496 | 0.071538 | 3.123e-07 | 0.043943 | 0.045216 | 0.046091 | 3.983e-07 | 0.042722 | 0.043592 | 0.044449 | 3.239e-07 | 0.21x | 0.72x | 1.12x | 1.17x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005357 | 0.005443 | 0.006530 | 1.318e-07 | 0.010932 | 0.011088 | 0.012206 | 1.668e-07 | 0.005695 | 0.006317 | 0.006767 | 1.117e-07 | 0.005904 | 0.005964 | 0.006597 | 6.620e-08 | 0.006012 | 0.006052 | 0.007048 | 1.042e-07 | 0.49x | 0.86x | 0.91x | 0.90x |
| 2000000 | 0.019203 | 0.020092 | 0.020908 | 3.760e-07 | 0.042009 | 0.042387 | 0.043191 | 1.174e-07 | 0.021866 | 0.022954 | 0.023827 | 4.626e-07 | 0.022602 | 0.023249 | 0.024264 | 4.090e-07 | 0.022200 | 0.023102 | 0.024909 | 7.067e-07 | 0.47x | 0.88x | 0.86x | 0.87x |
| 8000000 | 0.079906 | 0.081503 | 0.082664 | 6.760e-07 | 0.166185 | 0.167264 | 0.167942 | 3.102e-07 | 0.089977 | 0.090374 | 0.093144 | 1.325e-06 | 0.088223 | 0.090380 | 0.092221 | 9.987e-07 | 0.089979 | 0.091394 | 0.092543 | 5.668e-07 | 0.49x | 0.90x | 0.90x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008063 | 0.008623 | 0.009308 | 1.123e-07 | 0.019929 | 0.020585 | 0.020787 | 6.068e-08 | 0.012935 | 0.013466 | 0.013625 | 4.025e-08 | 0.012296 | 0.012557 | 0.012702 | 1.545e-08 | 0.007157 | 0.007279 | 0.007800 | 4.757e-08 | 0.42x | 0.64x | 0.69x | 1.18x |
| 800000 | 0.034721 | 0.037032 | 0.038888 | 3.301e-06 | 0.086235 | 0.086328 | 0.089528 | 1.000e-06 | 0.055028 | 0.056003 | 0.056327 | 1.265e-07 | 0.051582 | 0.053185 | 0.053799 | 5.324e-07 | 0.030870 | 0.032730 | 0.033682 | 1.280e-06 | 0.43x | 0.66x | 0.70x | 1.13x |
| 3200000 | 0.173692 | 0.180706 | 0.193551 | 6.117e-05 | 0.393871 | 0.397395 | 0.406562 | 2.637e-05 | 0.252839 | 0.257752 | 0.262446 | 8.450e-06 | 0.234148 | 0.235167 | 0.242242 | 6.141e-06 | 0.157014 | 0.157798 | 0.173983 | 3.989e-05 | 0.45x | 0.70x | 0.77x | 1.15x |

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
| empty-process floor | control | control | 0.000982, 0.000968, 0.000949, 0.000953, 0.000952, 0.000947, 0.000953, 0.000934, 0.000938 | 0.000934 | 0.000952 | 0.000982 | 1.894e-10 |
| literal_search | 16000000 | talma | 0.007180, 0.007045, 0.006600, 0.006742, 0.007124, 0.007686, 0.007356, 0.007041, 0.007039 | 0.006600 | 0.007045 | 0.007686 | 8.927e-08 |
| literal_search | 16000000 | talma-parent | 0.007033, 0.007331, 0.007342, 0.006988, 0.006771, 0.006531, 0.007189, 0.007338, 0.007443 | 0.006531 | 0.007189 | 0.007443 | 8.252e-08 |
| literal_search | 16000000 | c0 | 0.014856, 0.015307, 0.015165, 0.015425, 0.015459, 0.015877, 0.015214, 0.015882, 0.015101 | 0.014856 | 0.015307 | 0.015882 | 1.041e-07 |
| literal_search | 16000000 | c2 | 0.008058, 0.006552, 0.006528, 0.007479, 0.006927, 0.006529, 0.006547, 0.006504, 0.006504 | 0.006504 | 0.006547 | 0.008058 | 2.764e-07 |
| literal_search | 16000000 | clang | 0.005122, 0.005103, 0.006032, 0.005058, 0.004900, 0.004880, 0.004886, 0.005211, 0.005022 | 0.004880 | 0.005058 | 0.006032 | 1.125e-07 |
| literal_search | 16000000 | rust | 0.005325, 0.005070, 0.005257, 0.005129, 0.005097, 0.005094, 0.005105, 0.005132, 0.005297 | 0.005070 | 0.005129 | 0.005325 | 8.457e-09 |
| literal_search | 64000000 | talma | 0.025328, 0.024916, 0.025397, 0.025201, 0.024695, 0.025435, 0.025781, 0.025378, 0.025186 | 0.024695 | 0.025328 | 0.025781 | 8.732e-08 |
| literal_search | 64000000 | talma-parent | 0.026195, 0.025852, 0.025629, 0.025524, 0.025697, 0.025661, 0.024293, 0.025221, 0.024386 | 0.024293 | 0.025629 | 0.026195 | 3.715e-07 |
| literal_search | 64000000 | c0 | 0.062321, 0.056364, 0.060536, 0.056465, 0.057820, 0.057186, 0.058093, 0.056561, 0.056271 | 0.056271 | 0.057186 | 0.062321 | 3.987e-06 |
| literal_search | 64000000 | c2 | 0.023829, 0.023833, 0.023401, 0.023092, 0.026977, 0.024129, 0.023992, 0.023799, 0.026459 | 0.023092 | 0.023833 | 0.026977 | 1.649e-06 |
| literal_search | 64000000 | clang | 0.018902, 0.016579, 0.017589, 0.018397, 0.017775, 0.020334, 0.016955, 0.019863, 0.016599 | 0.016579 | 0.017775 | 0.020334 | 1.675e-06 |
| literal_search | 64000000 | rust | 0.018938, 0.018018, 0.017519, 0.018390, 0.017279, 0.018924, 0.018032, 0.020232, 0.017766 | 0.017279 | 0.018032 | 0.020232 | 7.343e-07 |
| literal_search | 256000000 | talma | 0.098193, 0.097987, 0.099288, 0.097070, 0.095090, 0.098775, 0.096328, 0.095792, 0.096938 | 0.095090 | 0.097070 | 0.099288 | 1.742e-06 |
| literal_search | 256000000 | talma-parent | 0.096901, 0.096323, 0.095780, 0.097758, 0.100372, 0.097914, 0.096307, 0.098538, 0.099445 | 0.095780 | 0.097758 | 0.100372 | 2.122e-06 |
| literal_search | 256000000 | c0 | 0.223407, 0.230310, 0.231168, 0.223726, 0.221826, 0.231187, 0.223811, 0.231538, 0.231552 | 0.221826 | 0.230310 | 0.231552 | 1.604e-05 |
| literal_search | 256000000 | c2 | 0.094135, 0.091086, 0.091165, 0.090822, 0.092425, 0.092483, 0.090529, 0.092953, 0.094118 | 0.090529 | 0.092425 | 0.094135 | 1.680e-06 |
| literal_search | 256000000 | clang | 0.064938, 0.066716, 0.076075, 0.067645, 0.073999, 0.065248, 0.065414, 0.066224, 0.065626 | 0.064938 | 0.066224 | 0.076075 | 1.504e-05 |
| literal_search | 256000000 | rust | 0.067066, 0.069805, 0.068040, 0.070232, 0.068409, 0.073837, 0.069741, 0.069263, 0.071160 | 0.067066 | 0.069741 | 0.073837 | 3.454e-06 |
| dir_walk | 1024 | talma | 0.002071, 0.001708, 0.001668, 0.001628, 0.001624, 0.001601, 0.001618, 0.001694, 0.001602 | 0.001601 | 0.001628 | 0.002071 | 1.945e-08 |
| dir_walk | 1024 | talma-parent | 0.001576, 0.001578, 0.001567, 0.001596, 0.001569, 0.001562, 0.001579, 0.001848, 0.001455 | 0.001455 | 0.001576 | 0.001848 | 9.666e-09 |
| dir_walk | 1024 | c0 | 0.001787, 0.001612, 0.001585, 0.001585, 0.001583, 0.001571, 0.001654, 0.001599, 0.001580 | 0.001571 | 0.001585 | 0.001787 | 4.145e-09 |
| dir_walk | 1024 | c2 | 0.001592, 0.001566, 0.001603, 0.001585, 0.001751, 0.001774, 0.001591, 0.001558, 0.001595 | 0.001558 | 0.001592 | 0.001774 | 5.696e-09 |
| dir_walk | 1024 | clang | 0.001576, 0.001566, 0.001584, 0.001802, 0.001817, 0.001635, 0.001638, 0.001695, 0.001717 | 0.001566 | 0.001638 | 0.001817 | 7.907e-09 |
| dir_walk | 1024 | rust | 0.001788, 0.001781, 0.001831, 0.001820, 0.001752, 0.001758, 0.001749, 0.001753, 0.001759 | 0.001749 | 0.001759 | 0.001831 | 8.413e-10 |
| dir_walk | 4096 | talma | 0.003192, 0.003177, 0.003686, 0.003195, 0.003182, 0.003177, 0.003194, 0.003157, 0.003159 | 0.003157 | 0.003182 | 0.003686 | 2.555e-08 |
| dir_walk | 4096 | talma-parent | 0.003357, 0.003491, 0.003169, 0.003157, 0.003178, 0.003343, 0.003476, 0.003039, 0.003385 | 0.003039 | 0.003343 | 0.003491 | 2.213e-08 |
| dir_walk | 4096 | c0 | 0.003186, 0.003192, 0.003559, 0.003181, 0.003162, 0.003168, 0.003249, 0.003276, 0.003160 | 0.003160 | 0.003186 | 0.003559 | 1.438e-08 |
| dir_walk | 4096 | c2 | 0.003142, 0.003324, 0.003209, 0.003196, 0.003166, 0.003182, 0.003161, 0.003158, 0.003237 | 0.003142 | 0.003182 | 0.003324 | 2.767e-09 |
| dir_walk | 4096 | clang | 0.003186, 0.003271, 0.003177, 0.003172, 0.003213, 0.003176, 0.003229, 0.003563, 0.003097 | 0.003097 | 0.003186 | 0.003563 | 1.573e-08 |
| dir_walk | 4096 | rust | 0.003608, 0.003630, 0.003599, 0.003649, 0.003680, 0.003635, 0.003589, 0.003712, 0.003670 | 0.003589 | 0.003635 | 0.003712 | 1.464e-09 |
| dir_walk | 16384 | talma | 0.011473, 0.013477, 0.010110, 0.009835, 0.009810, 0.009971, 0.010822, 0.009820, 0.010002 | 0.009810 | 0.010002 | 0.013477 | 1.322e-06 |
| dir_walk | 16384 | talma-parent | 0.009946, 0.009809, 0.009800, 0.009910, 0.010023, 0.009775, 0.009754, 0.009834, 0.009667 | 0.009667 | 0.009809 | 0.010023 | 1.040e-08 |
| dir_walk | 16384 | c0 | 0.009699, 0.009648, 0.009528, 0.009514, 0.009817, 0.009795, 0.009679, 0.009620, 0.009601 | 0.009514 | 0.009648 | 0.009817 | 9.839e-09 |
| dir_walk | 16384 | c2 | 0.009617, 0.009721, 0.009588, 0.009588, 0.009704, 0.009863, 0.009895, 0.009661, 0.009566 | 0.009566 | 0.009661 | 0.009895 | 1.283e-08 |
| dir_walk | 16384 | clang | 0.009535, 0.009674, 0.009620, 0.009564, 0.009651, 0.009772, 0.009598, 0.009714, 0.009701 | 0.009535 | 0.009651 | 0.009772 | 5.148e-09 |
| dir_walk | 16384 | rust | 0.011129, 0.011169, 0.011112, 0.011256, 0.010741, 0.011413, 0.011056, 0.011104, 0.011111 | 0.010741 | 0.011112 | 0.011413 | 2.833e-08 |
| json_filter | 100000 | talma | 0.004343, 0.003912, 0.003990, 0.003920, 0.003947, 0.003899, 0.003871, 0.003893, 0.004081 | 0.003871 | 0.003920 | 0.004343 | 1.969e-08 |
| json_filter | 100000 | talma-parent | 0.003916, 0.004094, 0.004168, 0.003755, 0.003897, 0.004036, 0.003997, 0.004032, 0.003972 | 0.003755 | 0.003997 | 0.004168 | 1.288e-08 |
| json_filter | 100000 | c0 | 0.015665, 0.015583, 0.015647, 0.015834, 0.015749, 0.015884, 0.015855, 0.015954, 0.015668 | 0.015583 | 0.015749 | 0.015954 | 1.436e-08 |
| json_filter | 100000 | c2 | 0.005462, 0.005279, 0.005242, 0.005304, 0.005245, 0.005478, 0.005168, 0.005323, 0.005132 | 0.005132 | 0.005279 | 0.005478 | 1.227e-08 |
| json_filter | 100000 | clang | 0.003543, 0.003763, 0.003520, 0.003631, 0.003783, 0.003732, 0.003525, 0.003503, 0.003512 | 0.003503 | 0.003543 | 0.003783 | 1.216e-08 |
| json_filter | 100000 | rust | 0.003546, 0.003503, 0.003658, 0.003715, 0.003553, 0.003484, 0.003503, 0.003490, 0.003620 | 0.003484 | 0.003546 | 0.003715 | 6.059e-09 |
| json_filter | 400000 | talma | 0.013992, 0.013017, 0.013112, 0.013806, 0.013808, 0.013621, 0.013088, 0.013417, 0.013085 | 0.013017 | 0.013417 | 0.013992 | 1.271e-07 |
| json_filter | 400000 | talma-parent | 0.013223, 0.013172, 0.013023, 0.013448, 0.013045, 0.013073, 0.013301, 0.012868, 0.013273 | 0.012868 | 0.013172 | 0.013448 | 2.717e-08 |
| json_filter | 400000 | c0 | 0.061629, 0.060821, 0.060449, 0.061681, 0.060515, 0.061292, 0.060489, 0.062018, 0.060608 | 0.060449 | 0.060821 | 0.062018 | 3.265e-07 |
| json_filter | 400000 | c2 | 0.018445, 0.018053, 0.017869, 0.018060, 0.017761, 0.018470, 0.018862, 0.019394, 0.017822 | 0.017761 | 0.018060 | 0.019394 | 2.651e-07 |
| json_filter | 400000 | clang | 0.011735, 0.011698, 0.011470, 0.011994, 0.011904, 0.011400, 0.011695, 0.011826, 0.011688 | 0.011400 | 0.011698 | 0.011994 | 3.188e-08 |
| json_filter | 400000 | rust | 0.011227, 0.011760, 0.012838, 0.011441, 0.011563, 0.011159, 0.011376, 0.011669, 0.011753 | 0.011159 | 0.011563 | 0.012838 | 2.200e-07 |
| json_filter | 1600000 | talma | 0.050852, 0.050964, 0.051500, 0.050401, 0.050577, 0.050262, 0.051193, 0.051106, 0.050841 | 0.050262 | 0.050852 | 0.051500 | 1.378e-07 |
| json_filter | 1600000 | talma-parent | 0.050382, 0.050862, 0.050782, 0.050490, 0.051257, 0.052835, 0.049964, 0.050631, 0.050963 | 0.049964 | 0.050782 | 0.052835 | 5.862e-07 |
| json_filter | 1600000 | c0 | 0.241948, 0.242130, 0.242805, 0.239938, 0.242857, 0.243601, 0.241814, 0.245485, 0.242118 | 0.239938 | 0.242130 | 0.245485 | 1.996e-06 |
| json_filter | 1600000 | c2 | 0.070815, 0.071014, 0.071030, 0.071538, 0.069868, 0.069953, 0.069955, 0.070174, 0.070496 | 0.069868 | 0.070496 | 0.071538 | 3.123e-07 |
| json_filter | 1600000 | clang | 0.043943, 0.045253, 0.045018, 0.046091, 0.046071, 0.045458, 0.044609, 0.045183, 0.045216 | 0.043943 | 0.045216 | 0.046091 | 3.983e-07 |
| json_filter | 1600000 | rust | 0.043986, 0.043572, 0.044437, 0.042722, 0.043267, 0.043592, 0.044449, 0.042962, 0.043881 | 0.042722 | 0.043592 | 0.044449 | 3.239e-07 |
| expr_interp | 500000 | talma | 0.005443, 0.005702, 0.005414, 0.005365, 0.005957, 0.006530, 0.005625, 0.005429, 0.005357 | 0.005357 | 0.005443 | 0.006530 | 1.318e-07 |
| expr_interp | 500000 | talma-parent | 0.006104, 0.006120, 0.006626, 0.005526, 0.005631, 0.005591, 0.005472, 0.006320, 0.007108 | 0.005472 | 0.006104 | 0.007108 | 2.807e-07 |
| expr_interp | 500000 | c0 | 0.011141, 0.010991, 0.011231, 0.011756, 0.012206, 0.011088, 0.010998, 0.010932, 0.011001 | 0.010932 | 0.011088 | 0.012206 | 1.668e-07 |
| expr_interp | 500000 | c2 | 0.005695, 0.006352, 0.006603, 0.006338, 0.005896, 0.005909, 0.006317, 0.006767, 0.006014 | 0.005695 | 0.006317 | 0.006767 | 1.117e-07 |
| expr_interp | 500000 | clang | 0.005964, 0.006597, 0.006401, 0.005911, 0.005905, 0.006257, 0.006388, 0.005918, 0.005904 | 0.005904 | 0.005964 | 0.006597 | 6.620e-08 |
| expr_interp | 500000 | rust | 0.006031, 0.006012, 0.006056, 0.006397, 0.006028, 0.007048, 0.006321, 0.006052, 0.006021 | 0.006012 | 0.006052 | 0.007048 | 1.042e-07 |
| expr_interp | 2000000 | talma | 0.019203, 0.020113, 0.019299, 0.020908, 0.020092, 0.019679, 0.020790, 0.020449, 0.019303 | 0.019203 | 0.020092 | 0.020908 | 3.760e-07 |
| expr_interp | 2000000 | talma-parent | 0.020168, 0.021940, 0.020850, 0.019860, 0.020320, 0.020377, 0.020059, 0.019587, 0.019852 | 0.019587 | 0.020168 | 0.021940 | 4.406e-07 |
| expr_interp | 2000000 | c0 | 0.042703, 0.043191, 0.042805, 0.042009, 0.042368, 0.042416, 0.042253, 0.042387, 0.042168 | 0.042009 | 0.042387 | 0.043191 | 1.174e-07 |
| expr_interp | 2000000 | c2 | 0.023438, 0.022167, 0.022291, 0.022954, 0.022278, 0.021866, 0.023005, 0.023827, 0.023719 | 0.021866 | 0.022954 | 0.023827 | 4.626e-07 |
| expr_interp | 2000000 | clang | 0.023249, 0.024140, 0.023072, 0.023031, 0.022602, 0.022611, 0.024139, 0.024264, 0.023985 | 0.022602 | 0.023249 | 0.024264 | 4.090e-07 |
| expr_interp | 2000000 | rust | 0.022227, 0.022200, 0.024909, 0.022576, 0.023755, 0.023566, 0.023462, 0.022411, 0.023102 | 0.022200 | 0.023102 | 0.024909 | 7.067e-07 |
| expr_interp | 8000000 | talma | 0.082664, 0.081803, 0.081503, 0.081151, 0.081674, 0.082169, 0.079906, 0.081040, 0.080286 | 0.079906 | 0.081503 | 0.082664 | 6.760e-07 |
| expr_interp | 8000000 | talma-parent | 0.081705, 0.081867, 0.079719, 0.081834, 0.079039, 0.082142, 0.079362, 0.080985, 0.081570 | 0.079039 | 0.081570 | 0.082142 | 1.297e-06 |
| expr_interp | 8000000 | c0 | 0.167093, 0.167942, 0.167264, 0.167274, 0.166185, 0.167539, 0.166565, 0.167780, 0.166591 | 0.166185 | 0.167264 | 0.167942 | 3.102e-07 |
| expr_interp | 8000000 | c2 | 0.090374, 0.093144, 0.090295, 0.090144, 0.090100, 0.089977, 0.090835, 0.091304, 0.092932 | 0.089977 | 0.090374 | 0.093144 | 1.325e-06 |
| expr_interp | 8000000 | clang | 0.088223, 0.090831, 0.089787, 0.092221, 0.090373, 0.089814, 0.090426, 0.090380, 0.090719 | 0.088223 | 0.090380 | 0.092221 | 9.987e-07 |
| expr_interp | 8000000 | rust | 0.091516, 0.091952, 0.090342, 0.089979, 0.091975, 0.091394, 0.091289, 0.092543, 0.091350 | 0.089979 | 0.091394 | 0.092543 | 5.668e-07 |
| sort_map | 200000 | talma | 0.008728, 0.009308, 0.008637, 0.008290, 0.008760, 0.008063, 0.008481, 0.008334, 0.008623 | 0.008063 | 0.008623 | 0.009308 | 1.123e-07 |
| sort_map | 200000 | talma-parent | 0.008627, 0.008352, 0.008368, 0.009019, 0.009110, 0.008454, 0.008006, 0.008896, 0.008472 | 0.008006 | 0.008472 | 0.009110 | 1.143e-07 |
| sort_map | 200000 | c0 | 0.020746, 0.020723, 0.020547, 0.019929, 0.020650, 0.020787, 0.020585, 0.020469, 0.020411 | 0.019929 | 0.020585 | 0.020787 | 6.068e-08 |
| sort_map | 200000 | c2 | 0.013466, 0.013571, 0.013610, 0.013294, 0.013452, 0.012935, 0.013625, 0.013512, 0.013434 | 0.012935 | 0.013466 | 0.013625 | 4.025e-08 |
| sort_map | 200000 | clang | 0.012557, 0.012622, 0.012343, 0.012702, 0.012580, 0.012499, 0.012296, 0.012457, 0.012589 | 0.012296 | 0.012557 | 0.012702 | 1.545e-08 |
| sort_map | 200000 | rust | 0.007157, 0.007514, 0.007800, 0.007279, 0.007159, 0.007195, 0.007215, 0.007417, 0.007630 | 0.007157 | 0.007279 | 0.007800 | 4.757e-08 |
| sort_map | 800000 | talma | 0.038826, 0.038478, 0.034901, 0.034721, 0.038343, 0.038888, 0.034748, 0.034831, 0.037032 | 0.034721 | 0.037032 | 0.038888 | 3.301e-06 |
| sort_map | 800000 | talma-parent | 0.034481, 0.036155, 0.038343, 0.036294, 0.038473, 0.036270, 0.038082, 0.034649, 0.034686 | 0.034481 | 0.036270 | 0.038473 | 2.297e-06 |
| sort_map | 800000 | c0 | 0.087075, 0.086235, 0.086413, 0.086326, 0.086567, 0.086317, 0.086328, 0.086270, 0.089528 | 0.086235 | 0.086328 | 0.089528 | 1.000e-06 |
| sort_map | 800000 | c2 | 0.055714, 0.056327, 0.055610, 0.055028, 0.056016, 0.056037, 0.056003, 0.056097, 0.055970 | 0.055028 | 0.056003 | 0.056327 | 1.265e-07 |
| sort_map | 800000 | clang | 0.052706, 0.051582, 0.053288, 0.053799, 0.053197, 0.052643, 0.051689, 0.053519, 0.053185 | 0.051582 | 0.053185 | 0.053799 | 5.324e-07 |
| sort_map | 800000 | rust | 0.033682, 0.033212, 0.030943, 0.032730, 0.031083, 0.033008, 0.030870, 0.033288, 0.030940 | 0.030870 | 0.032730 | 0.033682 | 1.280e-06 |
| sort_map | 3200000 | talma | 0.193329, 0.173916, 0.189581, 0.173692, 0.175752, 0.182591, 0.180706, 0.193551, 0.174527 | 0.173692 | 0.180706 | 0.193551 | 6.117e-05 |
| sort_map | 3200000 | talma-parent | 0.191807, 0.196214, 0.193967, 0.196261, 0.194613, 0.192336, 0.193165, 0.173473, 0.175105 | 0.173473 | 0.193165 | 0.196261 | 6.973e-05 |
| sort_map | 3200000 | c0 | 0.406198, 0.405486, 0.395095, 0.406562, 0.393976, 0.401577, 0.397395, 0.395447, 0.393871 | 0.393871 | 0.397395 | 0.406562 | 2.637e-05 |
| sort_map | 3200000 | c2 | 0.256229, 0.253141, 0.262446, 0.252839, 0.257752, 0.258700, 0.257046, 0.259564, 0.259316 | 0.252839 | 0.257752 | 0.262446 | 8.450e-06 |
| sort_map | 3200000 | clang | 0.235011, 0.234148, 0.234298, 0.238310, 0.235387, 0.235167, 0.234432, 0.242242, 0.236666 | 0.234148 | 0.235167 | 0.242242 | 6.141e-06 |
| sort_map | 3200000 | rust | 0.157014, 0.157465, 0.157268, 0.157798, 0.173983, 0.168475, 0.157462, 0.167915, 0.168235 | 0.157014 | 0.157798 | 0.173983 | 3.989e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007189 | 0.007045 | -0.000144 | -2.00% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025629 | 0.025328 | -0.000301 | -1.17% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.097758 | 0.097070 | -0.000688 | -0.70% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001576 | 0.001628 | 0.000052 | +3.30% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003343 | 0.003182 | -0.000161 | -4.82% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009809 | 0.010002 | 0.000193 | +1.97% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003997 | 0.003920 | -0.000077 | -1.93% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013172 | 0.013417 | 0.000245 | +1.86% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.050782 | 0.050852 | 0.000070 | +0.14% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006104 | 0.005443 | -0.000661 | -10.83% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020168 | 0.020092 | -0.000076 | -0.38% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081570 | 0.081503 | -0.000067 | -0.08% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008472 | 0.008623 | 0.000151 | +1.78% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.036270 | 0.037032 | 0.000762 | +2.10% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.193165 | 0.180706 | -0.012459 | -6.45% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.60x; 64000000->256000000: 3.83x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.95x; 4096->16384: 3.14x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.42x; 400000->1600000: 3.79x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.69x; 2000000->8000000: 4.06x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.29x; 800000->3200000: 4.88x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251504 | 251508 | 252004 | 251764 | 252008 | 252064 |
| dir_walk | 16384 | 21244 | 21244 | 21244 | 21244 | 21244 | 21248 |
| json_filter | 1600000 | 107232 | 107296 | 107556 | 107856 | 107556 | 108136 |
| expr_interp | 8000000 | 501440 | 501508 | 501760 | 501764 | 501764 | 502348 |
| sort_map | 3200000 | 26448 | 26440 | 27060 | 27000 | 26764 | 27276 |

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
| literal_search | 256000000 (buffer bytes) | 0.140570 | 0.083024 | 0.092425 | 0.066224 | 1.52x | 2.12x | 1.69x | 1.45x | 1.19x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010302 | 0.011290 | 0.009661 | 0.009651 | 1.07x | 1.07x | 0.91x | 1.03x | 1.02x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.126768 | 0.054297 | 0.070496 | 0.045216 | 1.80x | 2.80x | 2.33x | 2.49x | 1.25x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.123771 | 0.098261 | 0.090374 | 0.090380 | 1.37x | 1.37x | 1.26x | 1.52x | 1.08x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.289880 | 0.259958 | 0.257752 | 0.235167 | 1.12x | 1.23x | 1.12x | 1.60x | 1.65x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.010045 | 0.010326 | 0.010708 | 4.066e-08 | 0.005993 | 0.006123 | 0.007113 | 1.092e-07 | 1.58x | 2.04x | 1.69x | 1.47x | 1.19x |
| 64000000 | 0.034358 | 0.035057 | 0.038175 | 1.644e-06 | 0.020879 | 0.023883 | 0.027043 | 5.166e-06 | 1.47x | 1.97x | 1.47x | 1.38x | 1.32x |
| 256000000 | 0.138756 | 0.140570 | 0.148312 | 9.299e-06 | 0.082307 | 0.083024 | 0.094737 | 1.882e-05 | 1.52x | 2.12x | 1.69x | 1.45x | 1.19x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001628 | 0.001632 | 0.001670 | 1.816e-10 | 0.001738 | 0.001752 | 0.001828 | 6.318e-10 | 1.03x | 1.00x | 0.93x | 1.00x | 1.00x |
| 4096 | 0.003327 | 0.003341 | 0.003621 | 9.422e-09 | 0.003615 | 0.003642 | 0.003778 | 2.629e-09 | 1.05x | 1.05x | 0.92x | 1.05x | 1.00x |
| 16384 | 0.010101 | 0.010302 | 0.010480 | 1.087e-08 | 0.011103 | 0.011290 | 0.011667 | 2.811e-08 | 1.07x | 1.07x | 0.91x | 1.03x | 1.02x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.008541 | 0.008632 | 0.008837 | 8.980e-09 | 0.004166 | 0.004185 | 0.004340 | 2.672e-09 | 1.64x | 2.44x | 2.06x | 2.20x | 1.18x |
| 400000 | 0.032185 | 0.032386 | 0.032937 | 6.745e-08 | 0.014001 | 0.014115 | 0.014720 | 6.039e-08 | 1.79x | 2.77x | 2.29x | 2.41x | 1.22x |
| 1600000 | 0.126104 | 0.126768 | 0.127225 | 1.349e-07 | 0.053581 | 0.054297 | 0.055525 | 2.976e-07 | 1.80x | 2.80x | 2.33x | 2.49x | 1.25x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.008084 | 0.008424 | 0.009092 | 1.005e-07 | 0.006474 | 0.006871 | 0.007769 | 1.780e-07 | 1.33x | 1.41x | 1.23x | 1.55x | 1.14x |
| 2000000 | 0.031167 | 0.032014 | 0.033808 | 6.330e-07 | 0.023831 | 0.024748 | 0.025695 | 2.879e-07 | 1.39x | 1.38x | 1.29x | 1.59x | 1.07x |
| 8000000 | 0.121952 | 0.123771 | 0.124586 | 8.123e-07 | 0.097099 | 0.098261 | 0.098905 | 3.351e-07 | 1.37x | 1.37x | 1.26x | 1.52x | 1.08x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.010726 | 0.011160 | 0.011912 | 1.047e-07 | 0.013295 | 0.013624 | 0.014001 | 4.424e-08 | 0.83x | 0.89x | 0.82x | 1.29x | 1.87x |
| 800000 | 0.051235 | 0.055054 | 0.057188 | 4.600e-06 | 0.055764 | 0.057897 | 0.059038 | 1.460e-06 | 0.98x | 1.04x | 0.95x | 1.49x | 1.77x |
| 3200000 | 0.282729 | 0.289880 | 0.308833 | 7.139e-05 | 0.256943 | 0.259958 | 0.266167 | 8.238e-06 | 1.12x | 1.23x | 1.12x | 1.60x | 1.65x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.010326, 0.010240, 0.010045, 0.010491, 0.010508, 0.010364, 0.010708, 0.010244, 0.010070 | 0.010045 | 0.010326 | 0.010708 | 4.066e-08 |
| literal_search | 16000000 | rust-safe | 0.006123, 0.006347, 0.006117, 0.006117, 0.006517, 0.006035, 0.005993, 0.007113, 0.006191 | 0.005993 | 0.006123 | 0.007113 | 1.092e-07 |
| literal_search | 64000000 | talma-safe | 0.034796, 0.035057, 0.036651, 0.037461, 0.034812, 0.038175, 0.035605, 0.034775, 0.034358 | 0.034358 | 0.035057 | 0.038175 | 1.644e-06 |
| literal_search | 64000000 | rust-safe | 0.024463, 0.026900, 0.024102, 0.027043, 0.021195, 0.021151, 0.021699, 0.023883, 0.020879 | 0.020879 | 0.023883 | 0.027043 | 5.166e-06 |
| literal_search | 256000000 | talma-safe | 0.139306, 0.148312, 0.139844, 0.138756, 0.143560, 0.140570, 0.145036, 0.139666, 0.143521 | 0.138756 | 0.140570 | 0.148312 | 9.299e-06 |
| literal_search | 256000000 | rust-safe | 0.083024, 0.082511, 0.085356, 0.082394, 0.082394, 0.089120, 0.094737, 0.082307, 0.090736 | 0.082307 | 0.083024 | 0.094737 | 1.882e-05 |
| dir_walk | 1024 | talma-safe | 0.001670, 0.001639, 0.001628, 0.001654, 0.001631, 0.001632, 0.001643, 0.001629, 0.001629 | 0.001628 | 0.001632 | 0.001670 | 1.816e-10 |
| dir_walk | 1024 | rust-safe | 0.001828, 0.001749, 0.001765, 0.001762, 0.001752, 0.001748, 0.001767, 0.001746, 0.001738 | 0.001738 | 0.001752 | 0.001828 | 6.318e-10 |
| dir_walk | 4096 | talma-safe | 0.003347, 0.003336, 0.003333, 0.003503, 0.003341, 0.003327, 0.003621, 0.003350, 0.003338 | 0.003327 | 0.003341 | 0.003621 | 9.422e-09 |
| dir_walk | 4096 | rust-safe | 0.003615, 0.003630, 0.003642, 0.003674, 0.003778, 0.003735, 0.003689, 0.003641, 0.003636 | 0.003615 | 0.003642 | 0.003778 | 2.629e-09 |
| dir_walk | 16384 | talma-safe | 0.010480, 0.010212, 0.010309, 0.010343, 0.010173, 0.010230, 0.010326, 0.010302, 0.010101 | 0.010101 | 0.010302 | 0.010480 | 1.087e-08 |
| dir_walk | 16384 | rust-safe | 0.011277, 0.011298, 0.011135, 0.011290, 0.011667, 0.011103, 0.011106, 0.011422, 0.011308 | 0.011103 | 0.011290 | 0.011667 | 2.811e-08 |
| json_filter | 100000 | talma-safe | 0.008614, 0.008541, 0.008707, 0.008641, 0.008837, 0.008778, 0.008632, 0.008567, 0.008573 | 0.008541 | 0.008632 | 0.008837 | 8.980e-09 |
| json_filter | 100000 | rust-safe | 0.004185, 0.004188, 0.004174, 0.004174, 0.004166, 0.004340, 0.004208, 0.004233, 0.004175 | 0.004166 | 0.004185 | 0.004340 | 2.672e-09 |
| json_filter | 400000 | talma-safe | 0.032782, 0.032185, 0.032277, 0.032703, 0.032386, 0.032937, 0.032393, 0.032271, 0.032211 | 0.032185 | 0.032386 | 0.032937 | 6.745e-08 |
| json_filter | 400000 | rust-safe | 0.014056, 0.014105, 0.014436, 0.014251, 0.014720, 0.014001, 0.014008, 0.014115, 0.014551 | 0.014001 | 0.014115 | 0.014720 | 6.039e-08 |
| json_filter | 1600000 | talma-safe | 0.126271, 0.126559, 0.126820, 0.126104, 0.126356, 0.127225, 0.126768, 0.127179, 0.126829 | 0.126104 | 0.126768 | 0.127225 | 1.349e-07 |
| json_filter | 1600000 | rust-safe | 0.054297, 0.054330, 0.053962, 0.054007, 0.053680, 0.053581, 0.054577, 0.055525, 0.054406 | 0.053581 | 0.054297 | 0.055525 | 2.976e-07 |
| expr_interp | 500000 | talma-safe | 0.009092, 0.008375, 0.008084, 0.008188, 0.008439, 0.008154, 0.008428, 0.008892, 0.008424 | 0.008084 | 0.008424 | 0.009092 | 1.005e-07 |
| expr_interp | 500000 | rust-safe | 0.006570, 0.007129, 0.006501, 0.006474, 0.006781, 0.007490, 0.006929, 0.007769, 0.006871 | 0.006474 | 0.006871 | 0.007769 | 1.780e-07 |
| expr_interp | 2000000 | talma-safe | 0.031256, 0.033808, 0.032235, 0.032014, 0.031167, 0.031326, 0.032016, 0.031309, 0.032460 | 0.031167 | 0.032014 | 0.033808 | 6.330e-07 |
| expr_interp | 2000000 | rust-safe | 0.024208, 0.023831, 0.025695, 0.024854, 0.024633, 0.024748, 0.025206, 0.025156, 0.024346 | 0.023831 | 0.024748 | 0.025695 | 2.879e-07 |
| expr_interp | 8000000 | talma-safe | 0.124219, 0.124586, 0.121952, 0.124125, 0.122946, 0.123771, 0.123292, 0.122354, 0.124549 | 0.121952 | 0.123771 | 0.124586 | 8.123e-07 |
| expr_interp | 8000000 | rust-safe | 0.098261, 0.098261, 0.098494, 0.098905, 0.097161, 0.098561, 0.097099, 0.098378, 0.098154 | 0.097099 | 0.098261 | 0.098905 | 3.351e-07 |
| sort_map | 200000 | talma-safe | 0.011912, 0.011264, 0.010817, 0.010726, 0.011215, 0.010988, 0.011160, 0.011327, 0.011139 | 0.010726 | 0.011160 | 0.011912 | 1.047e-07 |
| sort_map | 200000 | rust-safe | 0.013835, 0.013654, 0.013500, 0.013409, 0.013463, 0.013295, 0.013624, 0.013749, 0.014001 | 0.013295 | 0.013624 | 0.014001 | 4.424e-08 |
| sort_map | 800000 | talma-safe | 0.051405, 0.051235, 0.055054, 0.056540, 0.052903, 0.056223, 0.057188, 0.055002, 0.056490 | 0.051235 | 0.055054 | 0.057188 | 4.600e-06 |
| sort_map | 800000 | rust-safe | 0.056162, 0.058156, 0.059038, 0.057897, 0.058167, 0.055764, 0.058699, 0.056131, 0.056151 | 0.055764 | 0.057897 | 0.059038 | 1.460e-06 |
| sort_map | 3200000 | talma-safe | 0.305287, 0.290234, 0.286721, 0.292298, 0.308833, 0.289880, 0.284885, 0.282729, 0.288723 | 0.282729 | 0.289880 | 0.308833 | 7.139e-05 |
| sort_map | 3200000 | rust-safe | 0.258555, 0.262585, 0.266167, 0.259626, 0.263409, 0.259958, 0.256943, 0.258137, 0.263352 | 0.256943 | 0.259958 | 0.266167 | 8.238e-06 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267788 | 252344 | 252004 | 251764 | 252008 | 251504 | 252064 |
| dir_walk | 16384 | 21248 | 21256 | 21244 | 21244 | 21244 | 21244 | 21248 |
| json_filter | 1600000 | 107244 | 108156 | 107556 | 107856 | 107556 | 107232 | 108136 |
| expr_interp | 8000000 | 501516 | 502324 | 501760 | 501764 | 501764 | 501440 | 502348 |
| sort_map | 3200000 | 26500 | 27372 | 27060 | 27000 | 26764 | 26448 | 27276 |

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

Tier `ir-bounds-inline` is a compiler tier on parent `tier/borrow-cleanup` at commit `799af19986e97d900b5995a2db81b9e00e0e855d`. It adds the typed core-IR bounds-check and checked call-graph pass in `current/lib/cmp/bounds.talma`, called between `typeCheck` and `emitProgram` in `current/src/compiler.talma`, and records the destination for the typed core-IR/waist optimization pass above `cmp/emit`. The pass is structurally a no-op on programs with no top-level range guard whose branch is a noreturn extern call with literal 136; compiler source and raw workloads keep fixed point and raw CLIF byte identity. The compiler record above records the seven-row deterministic Callgrind Ir engine gate (`delta * 1000 <= parent`, maximum +0.0484%), compiler cost fields (.text 414,631 to 471,479 bytes, own-source source 946,927 to 1,033,471 bytes, own-source CLIF 1,951,735 to 2,205,936 bytes, self-compile median wall 0.219565 to 0.248862 s, peak RSS 161,852 to 180,360 KiB), and equal parent/child output hashes with controlled-input output equal to the child seed sha256. The workload record above records two-run-identical ten-row preflight (safe literal_search 16M -160,011,685 Ir / -31.7639%, safe json_filter 100000 -24,653,278 Ir / -9.2952%, all other eight rows delta 0, outputs byte-equal), five-workload raw/safe parity at all three sizes before timing, a quiet-host parent-mode N=9 session, and Binary sizes raw deltas -8 bytes on all five and safe deltas 0, -8, -8, -8 bytes for literal_search, dir_walk, json_filter, expr_interp, sort_map. The pass-specific fixture suite records proven-range guard elimination (2 to 1 exit-136 guard in an arbitrary module/function), cost-model acceptance and rejection preserving out-of-line definitions, exit-136 trap behavior, guard-page canary boundary behavior, store-before-trap ordering, and three fire-on-fault mutant arms. The follow-on `waist-inliner` boundary is not implemented here: the assembler inliner and its 64-instruction cap remain unchanged for unguarded call sites.

## Goal outcomes

| target | outcome | profile | workload and largest size | Talma median (s) | C-O2 gcc med (s) | C-O2 clang med (s) | peer median (s) | T/C-O2 gcc | T/C-O2 clang | T/peer | safety tax |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.097070 | 0.092425 | 0.066224 | 0.069741 (raw Rust) | 1.05x | 1.47x | 1.39x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.010002 | 0.009661 | 0.009651 | 0.011112 (raw Rust) | 1.04x | 1.04x | 0.90x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.050852 | 0.070496 | 0.045216 | 0.043592 (raw Rust) | 0.72x | 1.12x | 1.17x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.081503 | 0.090374 | 0.090380 | 0.091394 (raw Rust) | 0.90x | 0.90x | 0.89x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.180706 | 0.257752 | 0.235167 | 0.157798 (raw Rust) | 0.70x | 0.77x | 1.15x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.140570 | 0.092425 | 0.066224 | 0.083024 (safe Rust) | 1.52x | 2.12x | 1.69x | Safe Talma/raw Talma 1.45x; Safe Rust/raw Rust 1.19x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.010302 | 0.009661 | 0.009651 | 0.011290 (safe Rust) | 1.07x | 1.07x | 0.91x | Safe Talma/raw Talma 1.03x; Safe Rust/raw Rust 1.02x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.126768 | 0.070496 | 0.045216 | 0.054297 (safe Rust) | 1.80x | 2.80x | 2.33x | Safe Talma/raw Talma 2.49x; Safe Rust/raw Rust 1.25x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.123771 | 0.090374 | 0.090380 | 0.098261 (safe Rust) | 1.37x | 1.37x | 1.26x | Safe Talma/raw Talma 1.52x; Safe Rust/raw Rust 1.08x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.289880 | 0.257752 | 0.235167 | 0.259958 (safe Rust) | 1.12x | 1.23x | 1.12x | Safe Talma/raw Talma 1.60x; Safe Rust/raw Rust 1.65x |


## Workload Callgrind preflight

Tier `ir-bounds-inline` preflight at the smallest workload sizes with parent `tier/borrow-cleanup` at commit `799af19986e97d900b5995a2db81b9e00e0e855d`. Parent materialized at `/tmp/talma-ir-bounds-parent` from `git archive tier/borrow-cleanup current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-ir-bounds-parent`; both sides use `assembler/target/release/talma_assembler` (7,364,064 bytes, sha256 `4ca3657a4c8034092c80ca3dafe9ff5073dd6e9911aea19e4c4983239e215f55`; assembler source unchanged from parent). Parent compiler was built from `/tmp/talma-ir-bounds-parent/current/frozen.clif` (1,951,735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`) to `/tmp/talma-ir-bounds-preflight/compiler-parent` (559,056 bytes, sha256 `ae0f7c5d109c9dad52ce30327d265691e1e7673d3364534eb32a923e8d0e1cf0`); child compiler was built from `current/frozen.clif` (2,205,936 bytes, sha256 `6e22bd85751d0d671cc18eabee9a961afd51b5d56d9faa24b8476f4686deba5f`) to `/tmp/talma-ir-bounds-preflight/compiler-child` (626,816 bytes, sha256 `56b3aad801944ec66ce0ac8bfddd3a0247c0973cd9dd058dacc72dbe5546d6b2`). Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-ir-bounds-parent/stdlib/lib`, `/tmp/talma-ir-bounds-parent/collections/lib`, and `/tmp/talma-ir-bounds-parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/talma-ir-bounds-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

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
