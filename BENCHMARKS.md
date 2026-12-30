# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.197644 s (min 0.196362 s, max 0.202560 s, population variance 2.903e-06), peak RSS 147060 KiB, interposer malloc/free/live/requested bytes 3249872/39051/3210821/115466312. Scaling medians: single-file single M=250=0.005103 s, single M=500=0.009560 s, single M=1000=0.018535 s; modules modules K=10 per=25=0.004728 s, modules K=20 per=25=0.009231 s, modules K=40 per=25=0.018013 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.197644 |
| self-compile peak RSS (KiB) | 147060 |
| self-compile malloc count | 3249872 |
| self-compile free count | 39051 |
| self-compile live count | 3210821 |
| self-compile requested bytes | 115466312 |
| single M=250 median (s) | 0.005103 |
| single M=500 median (s) | 0.009560 |
| single M=1000 median (s) | 0.018535 |
| modules K=10 per=25 median (s) | 0.004728 |
| modules K=20 per=25 median (s) | 0.009231 |
| modules K=40 per=25 median (s) | 0.018013 |
| seed | `current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) |
| source | `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) |
| record | `/tmp/talma-inline-multi-exp-ggRmY7/BENCHMARKS.md` |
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
| parent assembler | `/tmp/talma-inline-multi-exp-ggRmY7/parent/assembler/target/release/talma_assembler` |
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
| host loadavg | 1.33 1.84 1.52 1/4606 3416 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000829 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-inline-multi-exp-ggRmY7/parent/current/frozen.clif` |
| parent source | /tmp/talma-inline-multi-exp-ggRmY7/parent/current/src/compiler.talma |
| parent lib | /tmp/talma-inline-multi-exp-ggRmY7/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-h9t_k3h7/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3151929247 | 3099780034 | -52149213 | -1.6545% | `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4` | `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4` |
| single M=250 | 71101858 | 69384023 | -1717835 | -2.4160% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 146891240 | 143428881 | -3462359 | -2.3571% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 311741054 | 304646128 | -7094926 | -2.2759% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 64014828 | 62278647 | -1736181 | -2.7122% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 134925127 | 131420481 | -3504646 | -2.5975% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 287115413 | 279918704 | -7196709 | -2.5066% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.196362 | 0.197644 | 0.202560 | 2.903e-06 | 1759195 | `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 147060 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3249872 free=39051 live=3210821 requested_bytes=115466312`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 147060 |
| malloc count | 3249872 |
| free count | 39051 |
| live count | 3210821 |
| requested bytes | 115466312 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004888 | 0.005103 | 0.005408 | 2.644e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008674 | 0.009560 | 0.010281 | 1.864e-07 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.87x |
| single M=1000 | 1000 | 0.017772 | 0.018535 | 0.020496 | 6.563e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 1.94x |

Step median ratios: single M=250->single M=500: 1.87x; single M=500->single M=1000: 1.94x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004692 | 0.004728 | 0.005073 | 1.646e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008741 | 0.009231 | 0.009617 | 6.192e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.95x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017371 | 0.018013 | 0.018967 | 2.875e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 1.95x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.95x; modules K=20 per=25->modules K=40 per=25: 1.95x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-inline-multi-exp-ggRmY7/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000972, 0.000919, 0.000923, 0.000971, 0.000829, 0.000860, 0.000951, 0.000948, 0.000884 | 0.000829 | 0.000923 | 0.000972 | 2.242e-09 |
| self-compile | child | 0.196970, 0.198571, 0.197644, 0.198684, 0.197187, 0.197524, 0.196362, 0.197913, 0.202560 | 0.196362 | 0.197644 | 0.202560 | 2.903e-06 |
| self-compile | parent | 0.202417, 0.201530, 0.201181, 0.201686, 0.201744, 0.203486, 0.200492, 0.200841, 0.202958 | 0.200492 | 0.201686 | 0.203486 | 8.517e-07 |
| controlled-input self-compile | child | 0.196970, 0.198571, 0.197644, 0.198684, 0.197187, 0.197524, 0.196362, 0.197913, 0.202560 | 0.196362 | 0.197644 | 0.202560 | 2.903e-06 |
| controlled-input self-compile | parent | 0.202310, 0.203119, 0.209016, 0.203434, 0.204288, 0.205506, 0.199968, 0.203723, 0.204466 | 0.199968 | 0.203723 | 0.209016 | 5.335e-06 |
| single M=250 | child | 0.004983, 0.005042, 0.004888, 0.005326, 0.005408, 0.005249, 0.004990, 0.005103, 0.005136 | 0.004888 | 0.005103 | 0.005408 | 2.644e-08 |
| single M=250 | parent | 0.005583, 0.005079, 0.005115, 0.004961, 0.005076, 0.005182, 0.005226, 0.005095, 0.005106 | 0.004961 | 0.005106 | 0.005583 | 2.735e-08 |
| single M=500 | child | 0.008674, 0.009493, 0.009934, 0.009684, 0.009402, 0.009184, 0.009777, 0.009560, 0.010281 | 0.008674 | 0.009560 | 0.010281 | 1.864e-07 |
| single M=500 | parent | 0.009495, 0.009380, 0.009226, 0.009263, 0.009082, 0.009084, 0.009257, 0.009791, 0.009438 | 0.009082 | 0.009263 | 0.009791 | 4.404e-08 |
| single M=1000 | child | 0.018486, 0.017772, 0.019685, 0.018961, 0.020496, 0.019033, 0.017880, 0.018535, 0.018489 | 0.017772 | 0.018535 | 0.020496 | 6.563e-07 |
| single M=1000 | parent | 0.019016, 0.019227, 0.018858, 0.018586, 0.018308, 0.018561, 0.018894, 0.019193, 0.019425 | 0.018308 | 0.018894 | 0.019425 | 1.164e-07 |
| modules K=10 per=25 | child | 0.005073, 0.004692, 0.004737, 0.004720, 0.004746, 0.004728, 0.004974, 0.004725, 0.004707 | 0.004692 | 0.004728 | 0.005073 | 1.646e-08 |
| modules K=10 per=25 | parent | 0.005211, 0.005082, 0.004853, 0.005164, 0.004829, 0.004813, 0.004888, 0.005023, 0.005021 | 0.004813 | 0.005021 | 0.005211 | 1.955e-08 |
| modules K=20 per=25 | child | 0.009090, 0.009343, 0.009380, 0.009231, 0.008741, 0.009043, 0.009027, 0.009431, 0.009617 | 0.008741 | 0.009231 | 0.009617 | 6.192e-08 |
| modules K=20 per=25 | parent | 0.009122, 0.009581, 0.009705, 0.009081, 0.009742, 0.009498, 0.009344, 0.009031, 0.009439 | 0.009031 | 0.009439 | 0.009742 | 6.354e-08 |
| modules K=40 per=25 | child | 0.017371, 0.018967, 0.018133, 0.017801, 0.017697, 0.017483, 0.018927, 0.018063, 0.018013 | 0.017371 | 0.018013 | 0.018967 | 2.875e-07 |
| modules K=40 per=25 | parent | 0.018252, 0.018076, 0.018192, 0.019015, 0.019542, 0.018073, 0.018780, 0.019456, 0.019257 | 0.018073 | 0.018780 | 0.019542 | 3.250e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-inline-multi-exp-ggRmY7/parent/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`), parent source `/tmp/talma-inline-multi-exp-ggRmY7/parent/current/src/compiler.talma`, parent lib `/tmp/talma-inline-multi-exp-ggRmY7/parent/current/lib`, and parent assembler `/tmp/talma-inline-multi-exp-ggRmY7/parent/assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.201686 | 0.197644 | -0.004042 | -2.00% |
| controlled-input self-compile median wall time (s) | 0.203723 | 0.197644 | -0.006079 | -2.98% |
| self-compile peak RSS (KiB) | 146864 | 147060 | 196 | +0.13% |
| own-source compiler source bytes | 879850 | 879850 | 0 | +0.00% |
| own-source CLIF bytes | 1759195 | 1759195 | 0 | +0.00% |
| compiler .text bytes | 371799 | 369111 | -2688 | -0.72% |
| self-compile malloc | 3249906 | 3249872 | -34 | -0.00% |
| self-compile free | 39085 | 39051 | -34 | -0.09% |
| self-compile live | 3210821 | 3210821 | 0 | +0.00% |
| self-compile requested_bytes | 115470664 | 115466312 | -4352 | -0.00% |
| single M=250 median (s) | 0.005106 | 0.005103 | -0.000003 | -0.06% |
| single M=500 median (s) | 0.009263 | 0.009560 | 0.000297 | +3.21% |
| single M=1000 median (s) | 0.018894 | 0.018535 | -0.000359 | -1.90% |
| modules K=10 per=25 median (s) | 0.005021 | 0.004728 | -0.000293 | -5.84% |
| modules K=20 per=25 median (s) | 0.009439 | 0.009231 | -0.000208 | -2.20% |
| modules K=40 per=25 median (s) | 0.018780 | 0.018013 | -0.000767 | -4.08% |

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
| literal_search | 256000000 (buffer bytes) | 0.097125 | 0.231090 | 0.092432 | 0.069517 | 0.069411 | 0.42x | 1.05x | 1.40x | 1.40x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010030 | 0.009952 | 0.009712 | 0.009924 | 0.011227 | 1.01x | 1.03x | 1.01x | 0.89x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050944 | 0.242158 | 0.070551 | 0.045414 | 0.044015 | 0.21x | 0.72x | 1.12x | 1.16x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.081631 | 0.167328 | 0.091532 | 0.090669 | 0.091452 | 0.49x | 0.89x | 0.90x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.174626 | 0.404777 | 0.256204 | 0.234786 | 0.167845 | 0.43x | 0.68x | 0.74x | 1.04x | byte-equal (`cmp` exit 0) |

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
| host loadavg | 1.09 1.71 1.49 1/4623 3722 |
| cpu frequency | 5536.648 MHz |
| instrument floor | 0.000836 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-inline-multi-exp-ggRmY7/parent/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) |
| parent assembler | `/tmp/talma-inline-multi-exp-ggRmY7/parent/assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-inline-multi-exp-ggRmY7/parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent collections root | `/tmp/talma-inline-multi-exp-ggRmY7/parent/collections/lib` |
| parent collections tree sha256 | `d4fd54a16395b84ed63e3d8b06718d3ad5ef1f8779fe40ef62705dec5a5c8790` |
| parent workload root | `/tmp/talma-inline-multi-exp-ggRmY7/parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-inline-multi-exp-ggRmY7/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-inline-multi-exp-ggRmY7/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-inline-multi-exp-ggRmY7/parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-inline-multi-exp-ggRmY7/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-inline-multi-exp-ggRmY7/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006682 | 0.007074 | 0.007800 | 1.119e-07 | 0.014901 | 0.015217 | 0.015977 | 1.143e-07 | 0.006480 | 0.006655 | 0.007041 | 2.906e-08 | 0.004843 | 0.004899 | 0.005276 | 2.633e-08 | 0.005091 | 0.005123 | 0.005792 | 4.817e-08 | 0.46x | 1.06x | 1.44x | 1.38x |
| 64000000 | 0.023893 | 0.024681 | 0.026343 | 6.026e-07 | 0.056089 | 0.057395 | 0.058002 | 4.900e-07 | 0.023429 | 0.024216 | 0.026800 | 1.310e-06 | 0.016191 | 0.017158 | 0.019953 | 1.288e-06 | 0.016921 | 0.018110 | 0.020911 | 1.396e-06 | 0.43x | 1.02x | 1.44x | 1.36x |
| 256000000 | 0.095804 | 0.097125 | 0.100816 | 1.913e-06 | 0.223222 | 0.231090 | 0.236204 | 1.692e-05 | 0.089823 | 0.092432 | 0.094344 | 1.887e-06 | 0.063982 | 0.069517 | 0.075203 | 1.307e-05 | 0.068215 | 0.069411 | 0.072116 | 1.448e-06 | 0.42x | 1.05x | 1.40x | 1.40x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001584 | 0.001599 | 0.002308 | 4.852e-08 | 0.001585 | 0.001593 | 0.001608 | 8.240e-11 | 0.001548 | 0.001606 | 0.001845 | 6.929e-09 | 0.001565 | 0.001570 | 0.001636 | 6.646e-10 | 0.001741 | 0.001758 | 0.001795 | 2.411e-10 | 1.00x | 1.00x | 1.02x | 0.91x |
| 4096 | 0.003230 | 0.003267 | 0.003594 | 1.130e-08 | 0.003125 | 0.003220 | 0.003416 | 6.534e-09 | 0.003182 | 0.003202 | 0.003234 | 2.218e-10 | 0.003195 | 0.003230 | 0.003442 | 1.024e-08 | 0.003630 | 0.003654 | 0.003733 | 9.792e-10 | 1.01x | 1.02x | 1.01x | 0.89x |
| 16384 | 0.009908 | 0.010030 | 0.012282 | 6.361e-07 | 0.009664 | 0.009952 | 0.010978 | 1.557e-07 | 0.009620 | 0.009712 | 0.012426 | 1.049e-06 | 0.009772 | 0.009924 | 0.010742 | 7.874e-08 | 0.011057 | 0.011227 | 0.011392 | 1.066e-08 | 1.01x | 1.03x | 1.01x | 0.89x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003815 | 0.003927 | 0.004090 | 7.927e-09 | 0.015757 | 0.016092 | 0.016596 | 5.464e-08 | 0.005050 | 0.005077 | 0.005450 | 1.656e-08 | 0.003469 | 0.003547 | 0.003691 | 4.332e-09 | 0.003472 | 0.003503 | 0.003749 | 8.292e-09 | 0.24x | 0.77x | 1.11x | 1.12x |
| 400000 | 0.012837 | 0.013254 | 0.014212 | 1.444e-07 | 0.060336 | 0.061253 | 0.062309 | 4.942e-07 | 0.018023 | 0.018409 | 0.018679 | 4.475e-08 | 0.011367 | 0.011697 | 0.011999 | 4.547e-08 | 0.011251 | 0.011387 | 0.011732 | 1.981e-08 | 0.22x | 0.72x | 1.13x | 1.16x |
| 1600000 | 0.050405 | 0.050944 | 0.051581 | 1.027e-07 | 0.241019 | 0.242158 | 0.245656 | 1.677e-06 | 0.069852 | 0.070551 | 0.072022 | 5.185e-07 | 0.044655 | 0.045414 | 0.046111 | 2.075e-07 | 0.043448 | 0.044015 | 0.046682 | 8.313e-07 | 0.21x | 0.72x | 1.12x | 1.16x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005358 | 0.005770 | 0.006657 | 1.785e-07 | 0.010920 | 0.011293 | 0.011615 | 5.443e-08 | 0.005864 | 0.006129 | 0.006637 | 7.542e-08 | 0.005882 | 0.006508 | 0.007212 | 1.575e-07 | 0.005975 | 0.006388 | 0.007139 | 1.545e-07 | 0.51x | 0.94x | 0.89x | 0.90x |
| 2000000 | 0.019481 | 0.020221 | 0.020995 | 2.058e-07 | 0.041841 | 0.042466 | 0.043660 | 3.949e-07 | 0.021747 | 0.022199 | 0.024392 | 6.018e-07 | 0.021478 | 0.022457 | 0.023320 | 3.722e-07 | 0.021478 | 0.023329 | 0.023991 | 6.528e-07 | 0.48x | 0.91x | 0.90x | 0.87x |
| 8000000 | 0.079706 | 0.081631 | 0.082087 | 5.570e-07 | 0.166392 | 0.167328 | 0.167665 | 1.662e-07 | 0.089885 | 0.091532 | 0.094912 | 1.813e-06 | 0.089386 | 0.090669 | 0.092357 | 7.403e-07 | 0.090930 | 0.091452 | 0.092255 | 2.290e-07 | 0.49x | 0.89x | 0.90x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008113 | 0.008399 | 0.009878 | 3.356e-07 | 0.020458 | 0.020582 | 0.020824 | 1.188e-08 | 0.012993 | 0.013456 | 0.013879 | 6.041e-08 | 0.012280 | 0.012769 | 0.012867 | 3.491e-08 | 0.006801 | 0.007182 | 0.007630 | 4.756e-08 | 0.41x | 0.62x | 0.66x | 1.17x |
| 800000 | 0.034960 | 0.037540 | 0.039459 | 1.574e-06 | 0.086202 | 0.086700 | 0.089766 | 2.319e-06 | 0.055840 | 0.056038 | 0.056210 | 1.059e-08 | 0.051225 | 0.052961 | 0.053491 | 6.129e-07 | 0.030842 | 0.032857 | 0.033557 | 9.182e-07 | 0.43x | 0.67x | 0.71x | 1.14x |
| 3200000 | 0.173782 | 0.174626 | 0.191916 | 2.958e-05 | 0.393391 | 0.404777 | 0.410294 | 3.715e-05 | 0.250548 | 0.256204 | 0.257998 | 4.637e-06 | 0.232803 | 0.234786 | 0.244984 | 2.358e-05 | 0.157662 | 0.167845 | 0.202820 | 1.768e-04 | 0.43x | 0.68x | 0.74x | 1.04x |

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
| empty-process floor | control | control | 0.001209, 0.000988, 0.000934, 0.000836, 0.000957, 0.000953, 0.000940, 0.000933, 0.000943 | 0.000836 | 0.000943 | 0.001209 | 8.889e-09 |
| literal_search | 16000000 | talma | 0.006779, 0.007230, 0.007317, 0.006682, 0.006876, 0.007074, 0.007800, 0.007165, 0.006744 | 0.006682 | 0.007074 | 0.007800 | 1.119e-07 |
| literal_search | 16000000 | talma-parent | 0.007056, 0.006672, 0.007202, 0.007018, 0.007717, 0.006866, 0.007198, 0.007374, 0.007419 | 0.006672 | 0.007198 | 0.007717 | 8.679e-08 |
| literal_search | 16000000 | c0 | 0.015217, 0.015036, 0.015715, 0.015294, 0.015214, 0.015248, 0.014905, 0.015977, 0.014901 | 0.014901 | 0.015217 | 0.015977 | 1.143e-07 |
| literal_search | 16000000 | c2 | 0.006655, 0.006498, 0.006511, 0.006480, 0.006709, 0.006678, 0.006498, 0.006750, 0.007041 | 0.006480 | 0.006655 | 0.007041 | 2.906e-08 |
| literal_search | 16000000 | clang | 0.004949, 0.004899, 0.004896, 0.004862, 0.005276, 0.005094, 0.004856, 0.004843, 0.005254 | 0.004843 | 0.004899 | 0.005276 | 2.633e-08 |
| literal_search | 16000000 | rust | 0.005401, 0.005093, 0.005091, 0.005098, 0.005123, 0.005118, 0.005792, 0.005149, 0.005286 | 0.005091 | 0.005123 | 0.005792 | 4.817e-08 |
| literal_search | 64000000 | talma | 0.024701, 0.023901, 0.024463, 0.023893, 0.025677, 0.024134, 0.026343, 0.024681, 0.025072 | 0.023893 | 0.024681 | 0.026343 | 6.026e-07 |
| literal_search | 64000000 | talma-parent | 0.024120, 0.029420, 0.023845, 0.023153, 0.023796, 0.024749, 0.024754, 0.024665, 0.023772 | 0.023153 | 0.024120 | 0.029420 | 3.047e-06 |
| literal_search | 64000000 | c0 | 0.057258, 0.056089, 0.057803, 0.056318, 0.057395, 0.056324, 0.057677, 0.058002, 0.057797 | 0.056089 | 0.057395 | 0.058002 | 4.900e-07 |
| literal_search | 64000000 | c2 | 0.024226, 0.026800, 0.024615, 0.023687, 0.023540, 0.026295, 0.024216, 0.023429, 0.023882 | 0.023429 | 0.024216 | 0.026800 | 1.310e-06 |
| literal_search | 64000000 | clang | 0.017383, 0.016693, 0.016191, 0.016215, 0.018175, 0.017390, 0.016308, 0.017158, 0.019953 | 0.016191 | 0.017158 | 0.019953 | 1.288e-06 |
| literal_search | 64000000 | rust | 0.017481, 0.019414, 0.017517, 0.020911, 0.018366, 0.019245, 0.017611, 0.016921, 0.018110 | 0.016921 | 0.018110 | 0.020911 | 1.396e-06 |
| literal_search | 256000000 | talma | 0.096939, 0.098720, 0.096699, 0.097781, 0.097125, 0.095804, 0.098336, 0.100816, 0.096957 | 0.095804 | 0.097125 | 0.100816 | 1.913e-06 |
| literal_search | 256000000 | talma-parent | 0.094535, 0.095928, 0.094845, 0.096795, 0.094941, 0.094015, 0.096952, 0.099510, 0.095715 | 0.094015 | 0.095715 | 0.099510 | 2.491e-06 |
| literal_search | 256000000 | c0 | 0.231751, 0.223222, 0.236204, 0.228914, 0.231090, 0.232867, 0.233017, 0.223327, 0.230873 | 0.223222 | 0.231090 | 0.236204 | 1.692e-05 |
| literal_search | 256000000 | c2 | 0.094344, 0.091279, 0.091836, 0.089823, 0.092651, 0.091439, 0.093893, 0.093732, 0.092432 | 0.089823 | 0.092432 | 0.094344 | 1.887e-06 |
| literal_search | 256000000 | clang | 0.066683, 0.069517, 0.072175, 0.073549, 0.069036, 0.071257, 0.063982, 0.065030, 0.075203 | 0.063982 | 0.069517 | 0.075203 | 1.307e-05 |
| literal_search | 256000000 | rust | 0.068531, 0.069411, 0.068467, 0.068215, 0.068824, 0.069586, 0.072116, 0.069423, 0.070933 | 0.068215 | 0.069411 | 0.072116 | 1.448e-06 |
| dir_walk | 1024 | talma | 0.002308, 0.001698, 0.001656, 0.001611, 0.001597, 0.001592, 0.001584, 0.001599, 0.001592 | 0.001584 | 0.001599 | 0.002308 | 4.852e-08 |
| dir_walk | 1024 | talma-parent | 0.001594, 0.001592, 0.001620, 0.001597, 0.001586, 0.001600, 0.001597, 0.001714, 0.001837 | 0.001586 | 0.001597 | 0.001837 | 6.362e-09 |
| dir_walk | 1024 | c0 | 0.001605, 0.001585, 0.001602, 0.001587, 0.001589, 0.001593, 0.001586, 0.001608, 0.001607 | 0.001585 | 0.001593 | 0.001608 | 8.240e-11 |
| dir_walk | 1024 | c2 | 0.001584, 0.001607, 0.001606, 0.001587, 0.001582, 0.001845, 0.001674, 0.001640, 0.001548 | 0.001548 | 0.001606 | 0.001845 | 6.929e-09 |
| dir_walk | 1024 | clang | 0.001636, 0.001625, 0.001572, 0.001567, 0.001566, 0.001565, 0.001570, 0.001574, 0.001570 | 0.001565 | 0.001570 | 0.001636 | 6.646e-10 |
| dir_walk | 1024 | rust | 0.001753, 0.001772, 0.001741, 0.001750, 0.001795, 0.001771, 0.001772, 0.001758, 0.001751 | 0.001741 | 0.001758 | 0.001795 | 2.411e-10 |
| dir_walk | 4096 | talma | 0.003230, 0.003259, 0.003594, 0.003274, 0.003269, 0.003252, 0.003242, 0.003267, 0.003279 | 0.003230 | 0.003267 | 0.003594 | 1.130e-08 |
| dir_walk | 4096 | talma-parent | 0.004238, 0.003334, 0.003276, 0.003303, 0.003259, 0.003211, 0.003240, 0.003255, 0.003209 | 0.003209 | 0.003259 | 0.004238 | 9.574e-08 |
| dir_walk | 4096 | c0 | 0.003309, 0.003209, 0.003171, 0.003125, 0.003287, 0.003220, 0.003204, 0.003225, 0.003416 | 0.003125 | 0.003220 | 0.003416 | 6.534e-09 |
| dir_walk | 4096 | c2 | 0.003192, 0.003191, 0.003234, 0.003182, 0.003187, 0.003209, 0.003202, 0.003206, 0.003210 | 0.003182 | 0.003202 | 0.003234 | 2.218e-10 |
| dir_walk | 4096 | clang | 0.003408, 0.003210, 0.003195, 0.003429, 0.003230, 0.003203, 0.003213, 0.003442, 0.003230 | 0.003195 | 0.003230 | 0.003442 | 1.024e-08 |
| dir_walk | 4096 | rust | 0.003654, 0.003667, 0.003647, 0.003636, 0.003733, 0.003696, 0.003630, 0.003647, 0.003685 | 0.003630 | 0.003654 | 0.003733 | 9.792e-10 |
| dir_walk | 16384 | talma | 0.011320, 0.012282, 0.009937, 0.009950, 0.010071, 0.009908, 0.009986, 0.010988, 0.010030 | 0.009908 | 0.010030 | 0.012282 | 6.361e-07 |
| dir_walk | 16384 | talma-parent | 0.010269, 0.010124, 0.010030, 0.009726, 0.009934, 0.010629, 0.011038, 0.010030, 0.010012 | 0.009726 | 0.010030 | 0.011038 | 1.428e-07 |
| dir_walk | 16384 | c0 | 0.009954, 0.009877, 0.010519, 0.009732, 0.009952, 0.009904, 0.010005, 0.009664, 0.010978 | 0.009664 | 0.009952 | 0.010978 | 1.557e-07 |
| dir_walk | 16384 | c2 | 0.012426, 0.011928, 0.009620, 0.009882, 0.009705, 0.009896, 0.009692, 0.009712, 0.009661 | 0.009620 | 0.009712 | 0.012426 | 1.049e-06 |
| dir_walk | 16384 | clang | 0.010742, 0.009890, 0.009772, 0.009922, 0.010059, 0.009932, 0.009924, 0.010297, 0.009910 | 0.009772 | 0.009924 | 0.010742 | 7.874e-08 |
| dir_walk | 16384 | rust | 0.011227, 0.011350, 0.011057, 0.011118, 0.011217, 0.011242, 0.011392, 0.011280, 0.011128 | 0.011057 | 0.011227 | 0.011392 | 1.066e-08 |
| json_filter | 100000 | talma | 0.004011, 0.004085, 0.003942, 0.003906, 0.003897, 0.003871, 0.003927, 0.004090, 0.003815 | 0.003815 | 0.003927 | 0.004090 | 7.927e-09 |
| json_filter | 100000 | talma-parent | 0.003881, 0.003952, 0.003864, 0.003941, 0.004381, 0.004169, 0.003939, 0.004426, 0.004093 | 0.003864 | 0.003952 | 0.004426 | 3.996e-08 |
| json_filter | 100000 | c0 | 0.016092, 0.015982, 0.016596, 0.016271, 0.016267, 0.016175, 0.016035, 0.015757, 0.015877 | 0.015757 | 0.016092 | 0.016596 | 5.464e-08 |
| json_filter | 100000 | c2 | 0.005077, 0.005069, 0.005058, 0.005274, 0.005230, 0.005050, 0.005068, 0.005450, 0.005128 | 0.005050 | 0.005077 | 0.005450 | 1.656e-08 |
| json_filter | 100000 | clang | 0.003691, 0.003597, 0.003551, 0.003501, 0.003469, 0.003493, 0.003479, 0.003547, 0.003559 | 0.003469 | 0.003547 | 0.003691 | 4.332e-09 |
| json_filter | 100000 | rust | 0.003472, 0.003581, 0.003491, 0.003749, 0.003495, 0.003503, 0.003475, 0.003667, 0.003544 | 0.003472 | 0.003503 | 0.003749 | 8.292e-09 |
| json_filter | 400000 | talma | 0.012890, 0.013177, 0.013278, 0.013349, 0.013254, 0.014212, 0.013091, 0.012837, 0.013456 | 0.012837 | 0.013254 | 0.014212 | 1.444e-07 |
| json_filter | 400000 | talma-parent | 0.012909, 0.013324, 0.013291, 0.013654, 0.013268, 0.012904, 0.012950, 0.013813, 0.012903 | 0.012903 | 0.013268 | 0.013813 | 1.031e-07 |
| json_filter | 400000 | c0 | 0.061093, 0.060336, 0.060401, 0.061922, 0.060902, 0.061780, 0.061253, 0.062309, 0.062251 | 0.060336 | 0.061253 | 0.062309 | 4.942e-07 |
| json_filter | 400000 | c2 | 0.018641, 0.018451, 0.018679, 0.018023, 0.018235, 0.018409, 0.018409, 0.018081, 0.018316 | 0.018023 | 0.018409 | 0.018679 | 4.475e-08 |
| json_filter | 400000 | clang | 0.011512, 0.011697, 0.011999, 0.011611, 0.011996, 0.011818, 0.011804, 0.011367, 0.011469 | 0.011367 | 0.011697 | 0.011999 | 4.547e-08 |
| json_filter | 400000 | rust | 0.011415, 0.011273, 0.011308, 0.011387, 0.011441, 0.011251, 0.011259, 0.011425, 0.011732 | 0.011251 | 0.011387 | 0.011732 | 1.981e-08 |
| json_filter | 1600000 | talma | 0.051101, 0.051135, 0.050638, 0.050757, 0.051132, 0.051581, 0.050405, 0.050944, 0.050881 | 0.050405 | 0.050944 | 0.051581 | 1.027e-07 |
| json_filter | 1600000 | talma-parent | 0.050946, 0.050955, 0.051567, 0.052507, 0.051160, 0.051460, 0.051051, 0.051434, 0.050601 | 0.050601 | 0.051160 | 0.052507 | 2.651e-07 |
| json_filter | 1600000 | c0 | 0.241620, 0.242158, 0.245656, 0.241386, 0.242802, 0.242796, 0.241019, 0.241754, 0.242811 | 0.241019 | 0.242158 | 0.245656 | 1.677e-06 |
| json_filter | 1600000 | c2 | 0.069852, 0.070551, 0.071630, 0.072022, 0.070661, 0.071390, 0.070417, 0.070164, 0.070004 | 0.069852 | 0.070551 | 0.072022 | 5.185e-07 |
| json_filter | 1600000 | clang | 0.045399, 0.044655, 0.045581, 0.046007, 0.044904, 0.045007, 0.045474, 0.046111, 0.045414 | 0.044655 | 0.045414 | 0.046111 | 2.075e-07 |
| json_filter | 1600000 | rust | 0.046682, 0.044356, 0.044059, 0.043879, 0.043448, 0.043768, 0.043634, 0.044015, 0.044520 | 0.043448 | 0.044015 | 0.046682 | 8.313e-07 |
| expr_interp | 500000 | talma | 0.005487, 0.005658, 0.005770, 0.006657, 0.006010, 0.006527, 0.005358, 0.005618, 0.005994 | 0.005358 | 0.005770 | 0.006657 | 1.785e-07 |
| expr_interp | 500000 | talma-parent | 0.005801, 0.006018, 0.006470, 0.005963, 0.006408, 0.006035, 0.006079, 0.006238, 0.006351 | 0.005801 | 0.006079 | 0.006470 | 4.551e-08 |
| expr_interp | 500000 | c0 | 0.011530, 0.011414, 0.011293, 0.011065, 0.010920, 0.011152, 0.011615, 0.011306, 0.010944 | 0.010920 | 0.011293 | 0.011615 | 5.443e-08 |
| expr_interp | 500000 | c2 | 0.005984, 0.006129, 0.006583, 0.006279, 0.006317, 0.005885, 0.005864, 0.005954, 0.006637 | 0.005864 | 0.006129 | 0.006637 | 7.542e-08 |
| expr_interp | 500000 | clang | 0.005882, 0.006216, 0.006667, 0.007212, 0.006522, 0.005900, 0.006211, 0.006677, 0.006508 | 0.005882 | 0.006508 | 0.007212 | 1.575e-07 |
| expr_interp | 500000 | rust | 0.006264, 0.006314, 0.006388, 0.007139, 0.007091, 0.006618, 0.006490, 0.005975, 0.006004 | 0.005975 | 0.006388 | 0.007139 | 1.545e-07 |
| expr_interp | 2000000 | talma | 0.020995, 0.020272, 0.020191, 0.020177, 0.020260, 0.019607, 0.019481, 0.020788, 0.020221 | 0.019481 | 0.020221 | 0.020995 | 2.058e-07 |
| expr_interp | 2000000 | talma-parent | 0.021213, 0.022911, 0.022182, 0.022407, 0.022997, 0.021503, 0.023554, 0.021689, 0.020465 | 0.020465 | 0.022182 | 0.023554 | 8.514e-07 |
| expr_interp | 2000000 | c0 | 0.043660, 0.042104, 0.041841, 0.043632, 0.041904, 0.042599, 0.042466, 0.042397, 0.042501 | 0.041841 | 0.042466 | 0.043660 | 3.949e-07 |
| expr_interp | 2000000 | c2 | 0.022563, 0.024392, 0.022199, 0.022039, 0.021747, 0.022840, 0.022086, 0.023066, 0.021894 | 0.021747 | 0.022199 | 0.024392 | 6.018e-07 |
| expr_interp | 2000000 | clang | 0.021706, 0.023320, 0.023173, 0.021478, 0.022597, 0.022203, 0.022841, 0.021853, 0.022457 | 0.021478 | 0.022457 | 0.023320 | 3.722e-07 |
| expr_interp | 2000000 | rust | 0.023565, 0.022348, 0.023592, 0.022323, 0.023329, 0.022158, 0.021478, 0.023991, 0.023511 | 0.021478 | 0.023329 | 0.023991 | 6.528e-07 |
| expr_interp | 8000000 | talma | 0.082087, 0.081177, 0.081912, 0.081210, 0.079706, 0.082025, 0.080551, 0.081828, 0.081631 | 0.079706 | 0.081631 | 0.082087 | 5.570e-07 |
| expr_interp | 8000000 | talma-parent | 0.088824, 0.086345, 0.086948, 0.087166, 0.087058, 0.087678, 0.086511, 0.087978, 0.088168 | 0.086345 | 0.087166 | 0.088824 | 5.897e-07 |
| expr_interp | 8000000 | c0 | 0.167605, 0.167653, 0.167665, 0.167328, 0.166392, 0.167050, 0.167321, 0.166873, 0.167584 | 0.166392 | 0.167328 | 0.167665 | 1.662e-07 |
| expr_interp | 8000000 | c2 | 0.089885, 0.090236, 0.091353, 0.092047, 0.092142, 0.091532, 0.091426, 0.091839, 0.094912 | 0.089885 | 0.091532 | 0.094912 | 1.813e-06 |
| expr_interp | 8000000 | clang | 0.089429, 0.090671, 0.090677, 0.089812, 0.090265, 0.090669, 0.092357, 0.090965, 0.089386 | 0.089386 | 0.090669 | 0.092357 | 7.403e-07 |
| expr_interp | 8000000 | rust | 0.090971, 0.092171, 0.090930, 0.091073, 0.091614, 0.092255, 0.091292, 0.091947, 0.091452 | 0.090930 | 0.091452 | 0.092255 | 2.290e-07 |
| sort_map | 200000 | talma | 0.008113, 0.008159, 0.008329, 0.008713, 0.009472, 0.008317, 0.009878, 0.008487, 0.008399 | 0.008113 | 0.008399 | 0.009878 | 3.356e-07 |
| sort_map | 200000 | talma-parent | 0.008077, 0.008204, 0.008114, 0.008128, 0.008079, 0.008293, 0.008286, 0.008238, 0.008568 | 0.008077 | 0.008204 | 0.008568 | 2.127e-08 |
| sort_map | 200000 | c0 | 0.020458, 0.020718, 0.020493, 0.020581, 0.020680, 0.020582, 0.020532, 0.020600, 0.020824 | 0.020458 | 0.020582 | 0.020824 | 1.188e-08 |
| sort_map | 200000 | c2 | 0.013464, 0.013412, 0.013600, 0.013456, 0.013550, 0.013443, 0.013105, 0.012993, 0.013879 | 0.012993 | 0.013456 | 0.013879 | 6.041e-08 |
| sort_map | 200000 | clang | 0.012867, 0.012280, 0.012560, 0.012622, 0.012867, 0.012788, 0.012810, 0.012506, 0.012769 | 0.012280 | 0.012769 | 0.012867 | 3.491e-08 |
| sort_map | 200000 | rust | 0.007630, 0.007182, 0.007197, 0.007184, 0.007020, 0.006994, 0.006801, 0.006969, 0.007186 | 0.006801 | 0.007182 | 0.007630 | 4.756e-08 |
| sort_map | 800000 | talma | 0.036679, 0.037230, 0.037540, 0.038561, 0.038656, 0.038433, 0.039459, 0.034960, 0.037390 | 0.034960 | 0.037540 | 0.039459 | 1.574e-06 |
| sort_map | 800000 | talma-parent | 0.040340, 0.037282, 0.035810, 0.036846, 0.038799, 0.035688, 0.039308, 0.039337, 0.035922 | 0.035688 | 0.037282 | 0.040340 | 2.792e-06 |
| sort_map | 800000 | c0 | 0.086519, 0.086700, 0.086478, 0.088840, 0.086600, 0.086202, 0.089766, 0.089671, 0.089761 | 0.086202 | 0.086700 | 0.089766 | 2.319e-06 |
| sort_map | 800000 | c2 | 0.056038, 0.056065, 0.056210, 0.055907, 0.055840, 0.055977, 0.056075, 0.056057, 0.055943 | 0.055840 | 0.056038 | 0.056210 | 1.059e-08 |
| sort_map | 800000 | clang | 0.051225, 0.051356, 0.053491, 0.053207, 0.052961, 0.053362, 0.052825, 0.052679, 0.053062 | 0.051225 | 0.052961 | 0.053491 | 6.129e-07 |
| sort_map | 800000 | rust | 0.033277, 0.031076, 0.031354, 0.030842, 0.032921, 0.033557, 0.032167, 0.033015, 0.032857 | 0.030842 | 0.032857 | 0.033557 | 9.182e-07 |
| sort_map | 3200000 | talma | 0.174600, 0.174626, 0.173782, 0.176699, 0.175057, 0.175313, 0.173838, 0.174540, 0.191916 | 0.173782 | 0.174626 | 0.191916 | 2.958e-05 |
| sort_map | 3200000 | talma-parent | 0.196484, 0.177876, 0.196266, 0.179311, 0.178229, 0.178491, 0.196644, 0.177758, 0.196703 | 0.177758 | 0.179311 | 0.196703 | 8.189e-05 |
| sort_map | 3200000 | c0 | 0.404777, 0.393391, 0.393954, 0.410294, 0.395311, 0.405378, 0.406235, 0.397825, 0.407370 | 0.393391 | 0.404777 | 0.410294 | 3.715e-05 |
| sort_map | 3200000 | c2 | 0.250548, 0.253393, 0.257037, 0.256204, 0.257998, 0.256386, 0.255624, 0.256157, 0.257093 | 0.250548 | 0.256204 | 0.257998 | 4.637e-06 |
| sort_map | 3200000 | clang | 0.235843, 0.244984, 0.243351, 0.233896, 0.233704, 0.234786, 0.233046, 0.232803, 0.244031 | 0.232803 | 0.234786 | 0.244984 | 2.358e-05 |
| sort_map | 3200000 | rust | 0.161187, 0.158593, 0.167915, 0.169405, 0.158248, 0.202820, 0.174692, 0.157662, 0.167845 | 0.157662 | 0.167845 | 0.202820 | 1.768e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007198 | 0.007074 | -0.000124 | -1.72% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024120 | 0.024681 | 0.000561 | +2.33% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.095715 | 0.097125 | 0.001410 | +1.47% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001597 | 0.001599 | 0.000002 | +0.13% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003259 | 0.003267 | 0.000008 | +0.25% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010030 | 0.010030 | 0.000000 | +0.00% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003952 | 0.003927 | -0.000025 | -0.63% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013268 | 0.013254 | -0.000014 | -0.11% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051160 | 0.050944 | -0.000216 | -0.42% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006079 | 0.005770 | -0.000309 | -5.08% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022182 | 0.020221 | -0.001961 | -8.84% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087166 | 0.081631 | -0.005535 | -6.35% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008204 | 0.008399 | 0.000195 | +2.38% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.037282 | 0.037540 | 0.000258 | +0.69% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.179311 | 0.174626 | -0.004685 | -2.61% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.49x; 64000000->256000000: 3.94x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.04x; 4096->16384: 3.07x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.38x; 400000->1600000: 3.84x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.50x; 2000000->8000000: 4.04x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.47x; 800000->3200000: 4.65x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251504 | 251428 | 252000 | 251760 | 252060 | 252332 |
| dir_walk | 16384 | 20752 | 20752 | 20488 | 20752 | 20756 | 20760 |
| json_filter | 1600000 | 107296 | 107300 | 107528 | 107552 | 107556 | 108160 |
| expr_interp | 8000000 | 501496 | 501212 | 502000 | 501760 | 502064 | 502344 |
| sort_map | 3200000 | 26436 | 26440 | 27064 | 27056 | 27004 | 27340 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23744 | 23728 | -16 | 50792 | 50792 | 0 |
| dir_walk | 321920 | 321912 | -8 | 78288 | 78280 | -8 |
| json_filter | 28712 | 28704 | -8 | 50960 | 50952 | -8 |
| expr_interp | 23576 | 23568 | -8 | 46424 | 46408 | -16 |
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

The parent tree contains all ten safe Talma and safe Rust sources, and none of those sources changed in this tier. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.353866 | 0.086402 | 0.092432 | 0.069517 | 3.83x | 5.09x | 4.10x | 3.64x | 1.24x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010872 | 0.011589 | 0.009712 | 0.009924 | 1.12x | 1.10x | 0.94x | 1.08x | 1.03x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.928832 | 0.053794 | 0.070551 | 0.045414 | 13.17x | 20.45x | 17.27x | 18.23x | 1.22x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.775277 | 0.098136 | 0.091532 | 0.090669 | 8.47x | 8.55x | 7.90x | 9.50x | 1.07x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.872168 | 0.259956 | 0.256204 | 0.234786 | 3.40x | 3.71x | 3.36x | 4.99x | 1.55x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.023330 | 0.024032 | 0.024748 | 1.706e-07 | 0.005992 | 0.006510 | 0.007669 | 3.518e-07 | 3.61x | 4.91x | 3.69x | 3.40x | 1.27x |
| 64000000 | 0.088559 | 0.090306 | 0.092149 | 1.234e-06 | 0.020458 | 0.021884 | 0.025946 | 3.259e-06 | 3.73x | 5.26x | 4.13x | 3.66x | 1.21x |
| 256000000 | 0.351200 | 0.353866 | 0.362614 | 9.777e-06 | 0.083026 | 0.086402 | 0.102037 | 3.095e-05 | 3.83x | 5.09x | 4.10x | 3.64x | 1.24x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001528 | 0.001647 | 0.001978 | 1.474e-08 | 0.001725 | 0.001743 | 0.001844 | 1.745e-09 | 1.03x | 1.05x | 0.94x | 1.03x | 0.99x |
| 4096 | 0.003438 | 0.003460 | 0.003488 | 2.345e-10 | 0.003579 | 0.003662 | 0.003728 | 1.627e-09 | 1.08x | 1.07x | 0.94x | 1.06x | 1.00x |
| 16384 | 0.010513 | 0.010872 | 0.015095 | 2.290e-06 | 0.011186 | 0.011589 | 0.014138 | 7.967e-07 | 1.12x | 1.10x | 0.94x | 1.08x | 1.03x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.057623 | 0.058113 | 0.059297 | 3.445e-07 | 0.004028 | 0.004132 | 0.004231 | 2.527e-09 | 11.45x | 16.38x | 14.06x | 14.80x | 1.18x |
| 400000 | 0.229952 | 0.231479 | 0.234418 | 1.959e-06 | 0.013894 | 0.014250 | 0.014900 | 1.167e-07 | 12.57x | 19.79x | 16.24x | 17.46x | 1.25x |
| 1600000 | 0.926204 | 0.928832 | 0.951296 | 5.300e-05 | 0.053425 | 0.053794 | 0.054360 | 1.122e-07 | 13.17x | 20.45x | 17.27x | 18.23x | 1.22x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.049216 | 0.049933 | 0.051736 | 6.022e-07 | 0.006458 | 0.006905 | 0.007649 | 2.259e-07 | 8.15x | 7.67x | 7.23x | 8.65x | 1.08x |
| 2000000 | 0.194270 | 0.195178 | 0.196412 | 5.493e-07 | 0.024259 | 0.025204 | 0.028042 | 9.862e-07 | 8.79x | 8.69x | 7.74x | 9.65x | 1.08x |
| 8000000 | 0.770339 | 0.775277 | 0.778348 | 4.323e-06 | 0.096751 | 0.098136 | 0.101494 | 1.794e-06 | 8.47x | 8.55x | 7.90x | 9.50x | 1.07x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.041991 | 0.042626 | 0.044393 | 6.355e-07 | 0.013427 | 0.013717 | 0.014625 | 1.179e-07 | 3.17x | 3.34x | 3.11x | 5.08x | 1.91x |
| 800000 | 0.185543 | 0.190035 | 0.205089 | 2.658e-05 | 0.055349 | 0.057094 | 0.059000 | 1.352e-06 | 3.39x | 3.59x | 3.33x | 5.06x | 1.74x |
| 3200000 | 0.843436 | 0.872168 | 0.897194 | 2.437e-04 | 0.256832 | 0.259956 | 0.267231 | 9.988e-06 | 3.40x | 3.71x | 3.36x | 4.99x | 1.55x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.023722, 0.024028, 0.023330, 0.024265, 0.024748, 0.024283, 0.023577, 0.024032, 0.024363 | 0.023330 | 0.024032 | 0.024748 | 1.706e-07 |
| literal_search | 16000000 | rust-safe | 0.006012, 0.007485, 0.006174, 0.006510, 0.005992, 0.007669, 0.006591, 0.006732, 0.006032 | 0.005992 | 0.006510 | 0.007669 | 3.518e-07 |
| literal_search | 64000000 | talma-safe | 0.090614, 0.089419, 0.088559, 0.092149, 0.090517, 0.091484, 0.089837, 0.090306, 0.088805 | 0.088559 | 0.090306 | 0.092149 | 1.234e-06 |
| literal_search | 64000000 | rust-safe | 0.025946, 0.022963, 0.020852, 0.020458, 0.024423, 0.024356, 0.020951, 0.021884, 0.021748 | 0.020458 | 0.021884 | 0.025946 | 3.259e-06 |
| literal_search | 256000000 | talma-safe | 0.354907, 0.353808, 0.352962, 0.353866, 0.362614, 0.354177, 0.355603, 0.351200, 0.351936 | 0.351200 | 0.353866 | 0.362614 | 9.777e-06 |
| literal_search | 256000000 | rust-safe | 0.102037, 0.091914, 0.089169, 0.083026, 0.085639, 0.083187, 0.089627, 0.086402, 0.085153 | 0.083026 | 0.086402 | 0.102037 | 3.095e-05 |
| dir_walk | 1024 | talma-safe | 0.001978, 0.001528, 0.001647, 0.001636, 0.001648, 0.001683, 0.001601, 0.001564, 0.001655 | 0.001528 | 0.001647 | 0.001978 | 1.474e-08 |
| dir_walk | 1024 | rust-safe | 0.001734, 0.001741, 0.001730, 0.001743, 0.001725, 0.001774, 0.001844, 0.001832, 0.001773 | 0.001725 | 0.001743 | 0.001844 | 1.745e-09 |
| dir_walk | 4096 | talma-safe | 0.003460, 0.003461, 0.003438, 0.003450, 0.003466, 0.003447, 0.003440, 0.003488, 0.003473 | 0.003438 | 0.003460 | 0.003488 | 2.345e-10 |
| dir_walk | 4096 | rust-safe | 0.003579, 0.003683, 0.003684, 0.003645, 0.003662, 0.003657, 0.003671, 0.003728, 0.003615 | 0.003579 | 0.003662 | 0.003728 | 1.627e-09 |
| dir_walk | 16384 | talma-safe | 0.010872, 0.010778, 0.010581, 0.010878, 0.012229, 0.013371, 0.015095, 0.010627, 0.010513 | 0.010513 | 0.010872 | 0.015095 | 2.290e-06 |
| dir_walk | 16384 | rust-safe | 0.011589, 0.012665, 0.011359, 0.011186, 0.014138, 0.011711, 0.011540, 0.011192, 0.011792 | 0.011186 | 0.011589 | 0.014138 | 7.967e-07 |
| json_filter | 100000 | talma-safe | 0.059297, 0.058331, 0.058495, 0.058113, 0.057901, 0.057696, 0.057642, 0.059103, 0.057623 | 0.057623 | 0.058113 | 0.059297 | 3.445e-07 |
| json_filter | 100000 | rust-safe | 0.004128, 0.004154, 0.004231, 0.004028, 0.004162, 0.004168, 0.004132, 0.004129, 0.004129 | 0.004028 | 0.004132 | 0.004231 | 2.527e-09 |
| json_filter | 400000 | talma-safe | 0.231985, 0.231479, 0.230565, 0.230382, 0.232780, 0.234418, 0.232385, 0.229952, 0.230095 | 0.229952 | 0.231479 | 0.234418 | 1.959e-06 |
| json_filter | 400000 | rust-safe | 0.013894, 0.014765, 0.014250, 0.014213, 0.013953, 0.014563, 0.014478, 0.014001, 0.014900 | 0.013894 | 0.014250 | 0.014900 | 1.167e-07 |
| json_filter | 1600000 | talma-safe | 0.926318, 0.926204, 0.951296, 0.928777, 0.928533, 0.929156, 0.931593, 0.930013, 0.928832 | 0.926204 | 0.928832 | 0.951296 | 5.300e-05 |
| json_filter | 1600000 | rust-safe | 0.053425, 0.053927, 0.053622, 0.054271, 0.053458, 0.054039, 0.053462, 0.053794, 0.054360 | 0.053425 | 0.053794 | 0.054360 | 1.122e-07 |
| expr_interp | 500000 | talma-safe | 0.051736, 0.049933, 0.050780, 0.049616, 0.049436, 0.049850, 0.050986, 0.049216, 0.050342 | 0.049216 | 0.049933 | 0.051736 | 6.022e-07 |
| expr_interp | 500000 | rust-safe | 0.007649, 0.006498, 0.006458, 0.006905, 0.007635, 0.007250, 0.006477, 0.006493, 0.007274 | 0.006458 | 0.006905 | 0.007649 | 2.259e-07 |
| expr_interp | 2000000 | talma-safe | 0.194270, 0.194881, 0.195178, 0.194285, 0.195266, 0.194590, 0.196412, 0.195581, 0.196272 | 0.194270 | 0.195178 | 0.196412 | 5.493e-07 |
| expr_interp | 2000000 | rust-safe | 0.025139, 0.025204, 0.028042, 0.025578, 0.025421, 0.025258, 0.024892, 0.024259, 0.024976 | 0.024259 | 0.025204 | 0.028042 | 9.862e-07 |
| expr_interp | 8000000 | talma-safe | 0.775719, 0.778348, 0.776918, 0.770339, 0.774544, 0.774085, 0.775277, 0.775561, 0.774409 | 0.770339 | 0.775277 | 0.778348 | 4.323e-06 |
| expr_interp | 8000000 | rust-safe | 0.098505, 0.101494, 0.097608, 0.097043, 0.096751, 0.098491, 0.098136, 0.098677, 0.097153 | 0.096751 | 0.098136 | 0.101494 | 1.794e-06 |
| sort_map | 200000 | talma-safe | 0.044393, 0.041991, 0.044136, 0.043418, 0.042919, 0.042374, 0.042430, 0.042330, 0.042626 | 0.041991 | 0.042626 | 0.044393 | 6.355e-07 |
| sort_map | 200000 | rust-safe | 0.013908, 0.013879, 0.014625, 0.013713, 0.013626, 0.013491, 0.013717, 0.014105, 0.013427 | 0.013427 | 0.013717 | 0.014625 | 1.179e-07 |
| sort_map | 800000 | talma-safe | 0.192931, 0.191346, 0.189451, 0.190014, 0.185543, 0.193898, 0.205089, 0.190035, 0.189348 | 0.185543 | 0.190035 | 0.205089 | 2.658e-05 |
| sort_map | 800000 | rust-safe | 0.058456, 0.056850, 0.055741, 0.057094, 0.055777, 0.057354, 0.059000, 0.057298, 0.055349 | 0.055349 | 0.057094 | 0.059000 | 1.352e-06 |
| sort_map | 3200000 | talma-safe | 0.858095, 0.854936, 0.843436, 0.897194, 0.880345, 0.878938, 0.855351, 0.872369, 0.872168 | 0.843436 | 0.872168 | 0.897194 | 2.437e-04 |
| sort_map | 3200000 | rust-safe | 0.259885, 0.267231, 0.264793, 0.256832, 0.259515, 0.257758, 0.262473, 0.262597, 0.259956 | 0.256832 | 0.259956 | 0.267231 | 9.988e-06 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 265624 | 252280 | 252000 | 251760 | 252060 | 251504 | 252332 |
| dir_walk | 16384 | 20764 | 20764 | 20488 | 20752 | 20756 | 20752 | 20760 |
| json_filter | 1600000 | 107240 | 108168 | 107528 | 107552 | 107556 | 107296 | 108160 |
| expr_interp | 8000000 | 501516 | 501996 | 502000 | 501760 | 502064 | 501496 | 502344 |
| sort_map | 3200000 | 26448 | 27372 | 27064 | 27056 | 27004 | 26436 | 27340 |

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
| T-W1 | not met | raw | literal_search, 256000000 buffer bytes | 0.097125 | 0.092432 | 0.069517 | 0.069411 (raw Rust) | 1.05x | 1.40x | 1.40x | - |
| T-W2 | not met | raw | dir_walk, 16384 generated files | 0.010030 | 0.009712 | 0.009924 | 0.011227 (raw Rust) | 1.03x | 1.01x | 0.89x | - |
| T-W3 | not met | raw | json_filter, 1600000 JSON records | 0.050944 | 0.070551 | 0.045414 | 0.044015 (raw Rust) | 0.72x | 1.12x | 1.16x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 8-instruction groups | 0.081631 | 0.091532 | 0.090669 | 0.091452 (raw Rust) | 0.89x | 0.90x | 0.89x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 i64 elements | 0.174626 | 0.256204 | 0.234786 | 0.167845 (raw Rust) | 0.68x | 0.74x | 1.04x | - |
| S-W1 | not met | safe | literal_search, 256000000 buffer bytes | 0.353866 | 0.092432 | 0.069517 | 0.086402 (safe Rust) | 3.83x | 5.09x | 4.10x | Safe Talma/raw Talma 3.64x; Safe Rust/raw Rust 1.24x |
| S-W2 | not met | safe | dir_walk, 16384 generated files | 0.010872 | 0.009712 | 0.009924 | 0.011589 (safe Rust) | 1.12x | 1.10x | 0.94x | Safe Talma/raw Talma 1.08x; Safe Rust/raw Rust 1.03x |
| S-W3 | not met | safe | json_filter, 1600000 JSON records | 0.928832 | 0.070551 | 0.045414 | 0.053794 (safe Rust) | 13.17x | 20.45x | 17.27x | Safe Talma/raw Talma 18.23x; Safe Rust/raw Rust 1.22x |
| S-W4 | not met | safe | expr_interp, 8000000 8-instruction groups | 0.775277 | 0.091532 | 0.090669 | 0.098136 (safe Rust) | 8.47x | 8.55x | 7.90x | Safe Talma/raw Talma 9.50x; Safe Rust/raw Rust 1.07x |
| S-W5 | not met | safe | sort_map, 3200000 i64 elements | 0.872168 | 0.256204 | 0.234786 | 0.259956 (safe Rust) | 3.40x | 3.71x | 3.36x | Safe Talma/raw Talma 4.99x; Safe Rust/raw Rust 1.55x |

## Workload Callgrind preflight

Ten deterministic safe/raw workload Callgrind `Ir` rows at the smallest workload sizes, measured on one normalized executable pathname one side at a time. Parent is the compiler and assembler built from `tier/f080-lambda-call`; child is the working tree compiler and assembler. Each side ran twice and the two `Ir` totals and output sha256 values were identical; parent and child outputs are byte-equal.

Command per row: `( ulimit -v 31250000; timeout 120 valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/talma-inline-multi-exp-ggRmY7/preflight/norm/workload <args> )`; total from `callgrind_annotate --threshold=100` `PROGRAM TOTALS`. Parent and child binaries were copied one at a time to `/tmp/talma-inline-multi-exp-ggRmY7/preflight/norm/workload`. Args: `literal_search 16000000`, `dir_walk /tmp/talma-inline-multi-exp-ggRmY7/preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Compiler and workload builds used `RLIMIT_AS=4000000000` bytes and a 60 s wall timeout; Callgrind runs used `RLIMIT_AS=32000000000` bytes (`ulimit -v 31250000` KiB), a 120 s wall timeout, and no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. The raw `literal_search` child row is `+999970` `Ir` (`+0.5064%`); no timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 197463951 | 197463951 | 198463921 | 198463921 | 999970 | +0.5064% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 1165649845 | 1165649845 | 504838908 | 504838908 | -660810937 | -56.6903% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 827513 | 827513 | 827513 | 827513 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 2464327 | 2464327 | 1979984 | 1979984 | -484343 | -19.6542% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69659473 | 69659473 | 69659473 | 69659473 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 3271588363 | 3271588363 | 1873072390 | 1873072390 | -1398515973 | -42.7473% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 145647185 | 145647185 | 127647185 | 127647185 | -18000000 | -12.3586% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 3024826809 | 3024826809 | 1834657495 | 1834657495 | -1190169314 | -39.3467% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 65233983 | 65233983 | 63530820 | 63530820 | -1703163 | -2.6109% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 2757659072 | 2757659072 | 1522035263 | 1522035263 | -1235623809 | -44.8070% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

## Measurement provenance and instrument limits

The immediate parent is `tier/f080-lambda-call` (commit `1ffd8cb`, seed
`current/frozen.clif` 1,759,195 bytes, sha256
`7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`)
materialized from git at the `/tmp` paths recorded in the Conditions tables.
The ledger row `assembler-inline-multi` lists the changed source files
`assembler/src/inline_pass.rs` and `assembler/src/main.rs`; compiler source,
seed, stdlib, collections, and workload `.talma`/`.c`/`.rs` sources are
byte-identical to the parent. The compiler record replaces the compiler section
from the immediate-parent run; the workload record regenerates the workloads
section with parent-relative `Safe source identity`, the `Goal outcomes` table
matches the recorded medians and derived labels, and `Workload Callgrind
preflight` records the ten raw/safe smallest-size rows with two-run identity.
Earlier session paragraphs below are historical recorded evidence, not current
gate inputs.
Timing includes process start and cannot separate generation,
parsing, scanning, transformation, user time, or system time. Peak RSS includes
the loader and runtime and has no phase attribution. The interposer cannot
attribute allocation sites, detect overreads, or establish leak cleanliness.
Directory-walk measurements are filesystem and page-cache sensitive. The JSON,
bytecode, and buffer generators are included in workload timing. No performance,
memory-safety, bounded-memory, ownership, or reusable-process cleanup claim is
made beyond the recorded measurements and their limits.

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
