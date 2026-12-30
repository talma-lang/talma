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
| literal_search | 256000000 (buffer bytes) | 0.098314 | 0.232476 | 0.093091 | 0.067151 | 0.070176 | 0.42x | 1.06x | 1.46x | 1.40x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010092 | 0.009891 | 0.009895 | 0.010084 | 0.011236 | 1.02x | 1.02x | 1.00x | 0.90x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051180 | 0.242246 | 0.070336 | 0.045006 | 0.043886 | 0.21x | 0.73x | 1.14x | 1.17x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.082166 | 0.167713 | 0.091586 | 0.090889 | 0.092097 | 0.49x | 0.90x | 0.90x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.213454 | 0.419312 | 0.257533 | 0.242122 | 0.163590 | 0.51x | 0.83x | 0.88x | 1.30x | byte-equal (`cmp` exit 0) |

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
| host loadavg | 0.71 0.45 0.59 2/4598 1830 |
| cpu frequency | 5491.025 MHz |
| instrument floor | 0.000943 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-checked-bulk-parent-9T8lCS/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) |
| parent assembler | `/tmp/talma-checked-bulk-parent-9T8lCS/assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-checked-bulk-parent-9T8lCS/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent collections root | `/tmp/talma-checked-bulk-parent-9T8lCS/collections/lib` |
| parent collections tree sha256 | `096013b97b06d9bd439fd47c3f3c5d972172c2c086d7ea41f095b0b6a3b8b092` |
| parent workload root | `/tmp/talma-checked-bulk-parent-9T8lCS/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-checked-bulk-parent-9T8lCS/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-checked-bulk-parent-9T8lCS/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-checked-bulk-parent-9T8lCS/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-checked-bulk-parent-9T8lCS/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-checked-bulk-parent-9T8lCS/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006611 | 0.007129 | 0.007355 | 6.790e-08 | 0.014862 | 0.015290 | 0.015653 | 4.705e-08 | 0.006548 | 0.006874 | 0.007350 | 6.150e-08 | 0.004905 | 0.005122 | 0.005373 | 2.220e-08 | 0.005136 | 0.005380 | 0.006394 | 1.961e-07 | 0.47x | 1.04x | 1.39x | 1.33x |
| 64000000 | 0.023557 | 0.025062 | 0.026815 | 7.459e-07 | 0.056479 | 0.057526 | 0.059698 | 8.404e-07 | 0.023345 | 0.024000 | 0.024818 | 1.880e-07 | 0.016684 | 0.016872 | 0.018757 | 3.652e-07 | 0.017129 | 0.017934 | 0.019317 | 5.184e-07 | 0.44x | 1.04x | 1.49x | 1.40x |
| 256000000 | 0.097091 | 0.098314 | 0.100930 | 1.618e-06 | 0.223030 | 0.232476 | 0.236995 | 1.424e-05 | 0.092169 | 0.093091 | 0.104472 | 2.293e-05 | 0.064961 | 0.067151 | 0.072593 | 5.085e-06 | 0.068664 | 0.070176 | 0.079582 | 1.250e-05 | 0.42x | 1.06x | 1.46x | 1.40x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001603 | 0.001825 | 0.001983 | 2.280e-08 | 0.001475 | 0.001576 | 0.001640 | 1.887e-09 | 0.001561 | 0.001580 | 0.001599 | 1.166e-10 | 0.001534 | 0.001570 | 0.001578 | 1.433e-10 | 0.001643 | 0.001785 | 0.001936 | 6.617e-09 | 1.16x | 1.16x | 1.16x | 1.02x |
| 4096 | 0.003149 | 0.003234 | 0.004194 | 9.373e-08 | 0.003224 | 0.003272 | 0.003537 | 9.902e-09 | 0.003080 | 0.003213 | 0.003286 | 4.969e-09 | 0.003078 | 0.003242 | 0.003343 | 5.126e-09 | 0.003556 | 0.003654 | 0.003986 | 1.356e-08 | 0.99x | 1.01x | 1.00x | 0.89x |
| 16384 | 0.009908 | 0.010092 | 0.013832 | 1.400e-06 | 0.009762 | 0.009891 | 0.010030 | 9.166e-09 | 0.009586 | 0.009895 | 0.011052 | 1.919e-07 | 0.009670 | 0.010084 | 0.014767 | 2.317e-06 | 0.011159 | 0.011236 | 0.011900 | 8.222e-08 | 1.02x | 1.02x | 1.00x | 0.90x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003878 | 0.003925 | 0.004149 | 1.169e-08 | 0.015645 | 0.015835 | 0.016134 | 2.785e-08 | 0.005073 | 0.005197 | 0.005438 | 1.334e-08 | 0.003379 | 0.003531 | 0.003763 | 9.127e-09 | 0.003361 | 0.003479 | 0.003964 | 3.456e-08 | 0.25x | 0.76x | 1.11x | 1.13x |
| 400000 | 0.013104 | 0.013499 | 0.014010 | 8.843e-08 | 0.060386 | 0.061606 | 0.062186 | 4.624e-07 | 0.017754 | 0.018292 | 0.018769 | 8.530e-08 | 0.011364 | 0.011772 | 0.012034 | 5.700e-08 | 0.011122 | 0.011555 | 0.011834 | 3.867e-08 | 0.22x | 0.74x | 1.15x | 1.17x |
| 1600000 | 0.049721 | 0.051180 | 0.053006 | 8.297e-07 | 0.241157 | 0.242246 | 0.245963 | 1.760e-06 | 0.069730 | 0.070336 | 0.071565 | 3.481e-07 | 0.044590 | 0.045006 | 0.046367 | 2.683e-07 | 0.043730 | 0.043886 | 0.044455 | 4.410e-08 | 0.21x | 0.73x | 1.14x | 1.17x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005846 | 0.006040 | 0.006481 | 2.930e-08 | 0.011086 | 0.011560 | 0.011749 | 4.461e-08 | 0.006216 | 0.006690 | 0.006849 | 3.671e-08 | 0.006095 | 0.006701 | 0.007316 | 9.554e-08 | 0.006452 | 0.006847 | 0.007219 | 4.412e-08 | 0.52x | 0.90x | 0.90x | 0.88x |
| 2000000 | 0.020499 | 0.021082 | 0.021515 | 9.556e-08 | 0.042615 | 0.042785 | 0.042989 | 1.285e-08 | 0.023047 | 0.023147 | 0.023842 | 6.068e-08 | 0.022419 | 0.023208 | 0.024015 | 1.688e-07 | 0.022803 | 0.023649 | 0.024331 | 1.804e-07 | 0.49x | 0.91x | 0.91x | 0.89x |
| 8000000 | 0.081204 | 0.082166 | 0.082671 | 1.955e-07 | 0.165985 | 0.167713 | 0.168289 | 7.116e-07 | 0.088538 | 0.091586 | 0.093288 | 2.493e-06 | 0.089074 | 0.090889 | 0.093647 | 1.852e-06 | 0.089318 | 0.092097 | 0.092862 | 1.213e-06 | 0.49x | 0.90x | 0.90x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008038 | 0.008432 | 0.009087 | 1.091e-07 | 0.019764 | 0.020737 | 0.021179 | 1.963e-07 | 0.012948 | 0.013479 | 0.013634 | 4.668e-08 | 0.012590 | 0.012849 | 0.013041 | 1.898e-08 | 0.007191 | 0.007303 | 0.007797 | 5.138e-08 | 0.41x | 0.63x | 0.66x | 1.15x |
| 800000 | 0.034647 | 0.037624 | 0.038408 | 1.460e-06 | 0.086452 | 0.086929 | 0.090573 | 3.139e-06 | 0.054990 | 0.055906 | 0.058298 | 7.183e-07 | 0.051372 | 0.052187 | 0.054095 | 7.066e-07 | 0.031215 | 0.033426 | 0.034239 | 1.194e-06 | 0.43x | 0.67x | 0.72x | 1.13x |
| 3200000 | 0.197810 | 0.213454 | 0.236174 | 1.499e-04 | 0.412729 | 0.419312 | 0.425091 | 1.775e-05 | 0.251767 | 0.257533 | 0.266047 | 1.470e-05 | 0.233579 | 0.242122 | 0.255917 | 6.827e-05 | 0.158775 | 0.163590 | 0.169284 | 1.443e-05 | 0.51x | 0.83x | 0.88x | 1.30x |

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
| empty-process floor | control | control | 0.000988, 0.000968, 0.000962, 0.000960, 0.000956, 0.000953, 0.000943, 0.000965, 0.000950 | 0.000943 | 0.000960 | 0.000988 | 1.476e-10 |
| literal_search | 16000000 | talma | 0.006876, 0.007129, 0.006644, 0.006830, 0.007269, 0.007211, 0.007355, 0.006611, 0.007174 | 0.006611 | 0.007129 | 0.007355 | 6.790e-08 |
| literal_search | 16000000 | talma-parent | 0.007362, 0.007060, 0.007169, 0.007627, 0.007477, 0.007680, 0.007427, 0.006565, 0.006764 | 0.006565 | 0.007362 | 0.007680 | 1.299e-07 |
| literal_search | 16000000 | c0 | 0.015429, 0.015473, 0.015058, 0.015653, 0.014862, 0.015262, 0.015320, 0.015290, 0.015276 | 0.014862 | 0.015290 | 0.015653 | 4.705e-08 |
| literal_search | 16000000 | c2 | 0.006874, 0.006875, 0.007350, 0.007209, 0.006858, 0.007004, 0.006868, 0.006548, 0.006558 | 0.006548 | 0.006874 | 0.007350 | 6.150e-08 |
| literal_search | 16000000 | clang | 0.005198, 0.005170, 0.005373, 0.004997, 0.004952, 0.005122, 0.005160, 0.004906, 0.004905 | 0.004905 | 0.005122 | 0.005373 | 2.220e-08 |
| literal_search | 16000000 | rust | 0.005815, 0.005380, 0.005153, 0.005149, 0.005136, 0.006091, 0.006394, 0.005669, 0.005154 | 0.005136 | 0.005380 | 0.006394 | 1.961e-07 |
| literal_search | 64000000 | talma | 0.025698, 0.024608, 0.026815, 0.025349, 0.023557, 0.024906, 0.024433, 0.025062, 0.025597 | 0.023557 | 0.025062 | 0.026815 | 7.459e-07 |
| literal_search | 64000000 | talma-parent | 0.025784, 0.025811, 0.025175, 0.024030, 0.024708, 0.025757, 0.024747, 0.025977, 0.025862 | 0.024030 | 0.025757 | 0.025977 | 4.179e-07 |
| literal_search | 64000000 | c0 | 0.057615, 0.056992, 0.057526, 0.056479, 0.058153, 0.056608, 0.057546, 0.057056, 0.059698 | 0.056479 | 0.057526 | 0.059698 | 8.404e-07 |
| literal_search | 64000000 | c2 | 0.024106, 0.023902, 0.023484, 0.024818, 0.023816, 0.024475, 0.023345, 0.024225, 0.024000 | 0.023345 | 0.024000 | 0.024818 | 1.880e-07 |
| literal_search | 64000000 | clang | 0.016868, 0.016819, 0.018757, 0.017337, 0.016684, 0.016742, 0.016872, 0.017075, 0.017270 | 0.016684 | 0.016872 | 0.018757 | 3.652e-07 |
| literal_search | 64000000 | rust | 0.017934, 0.019317, 0.017129, 0.017650, 0.018608, 0.018693, 0.017450, 0.017380, 0.018779 | 0.017129 | 0.017934 | 0.019317 | 5.184e-07 |
| literal_search | 256000000 | talma | 0.098647, 0.098289, 0.100930, 0.098314, 0.097352, 0.099801, 0.100594, 0.098280, 0.097091 | 0.097091 | 0.098314 | 0.100930 | 1.618e-06 |
| literal_search | 256000000 | talma-parent | 0.097653, 0.098166, 0.097718, 0.099366, 0.099745, 0.100750, 0.100663, 0.099776, 0.099904 | 0.097653 | 0.099745 | 0.100750 | 1.251e-06 |
| literal_search | 256000000 | c0 | 0.231440, 0.236995, 0.236524, 0.223030, 0.231484, 0.232181, 0.232933, 0.233005, 0.232476 | 0.223030 | 0.232476 | 0.236995 | 1.424e-05 |
| literal_search | 256000000 | c2 | 0.104472, 0.093590, 0.093091, 0.093317, 0.092892, 0.092169, 0.092786, 0.104230, 0.092301 | 0.092169 | 0.093091 | 0.104472 | 2.293e-05 |
| literal_search | 256000000 | clang | 0.064961, 0.070082, 0.066914, 0.067151, 0.067541, 0.066744, 0.070144, 0.072593, 0.066316 | 0.064961 | 0.067151 | 0.072593 | 5.085e-06 |
| literal_search | 256000000 | rust | 0.069932, 0.070612, 0.076885, 0.079582, 0.069716, 0.069929, 0.070863, 0.068664, 0.070176 | 0.068664 | 0.070176 | 0.079582 | 1.250e-05 |
| dir_walk | 1024 | talma | 0.001970, 0.001911, 0.001868, 0.001825, 0.001636, 0.001603, 0.001983, 0.001626, 0.001621 | 0.001603 | 0.001825 | 0.001983 | 2.280e-08 |
| dir_walk | 1024 | talma-parent | 0.001633, 0.001773, 0.001738, 0.001660, 0.001593, 0.001587, 0.001593, 0.001590, 0.001593 | 0.001587 | 0.001593 | 0.001773 | 4.409e-09 |
| dir_walk | 1024 | c0 | 0.001593, 0.001575, 0.001475, 0.001576, 0.001640, 0.001618, 0.001560, 0.001593, 0.001566 | 0.001475 | 0.001576 | 0.001640 | 1.887e-09 |
| dir_walk | 1024 | c2 | 0.001588, 0.001599, 0.001581, 0.001583, 0.001580, 0.001573, 0.001572, 0.001561, 0.001567 | 0.001561 | 0.001580 | 0.001599 | 1.166e-10 |
| dir_walk | 1024 | clang | 0.001578, 0.001566, 0.001571, 0.001570, 0.001572, 0.001572, 0.001565, 0.001569, 0.001534 | 0.001534 | 0.001570 | 0.001578 | 1.433e-10 |
| dir_walk | 1024 | rust | 0.001733, 0.001735, 0.001837, 0.001829, 0.001936, 0.001643, 0.001855, 0.001785, 0.001741 | 0.001643 | 0.001785 | 0.001936 | 6.617e-09 |
| dir_walk | 4096 | talma | 0.003234, 0.003220, 0.004194, 0.003149, 0.003407, 0.003253, 0.003314, 0.003199, 0.003196 | 0.003149 | 0.003234 | 0.004194 | 9.373e-08 |
| dir_walk | 4096 | talma-parent | 0.003331, 0.003245, 0.003238, 0.003229, 0.003234, 0.003236, 0.003241, 0.003244, 0.003243 | 0.003229 | 0.003241 | 0.003331 | 8.644e-10 |
| dir_walk | 4096 | c0 | 0.003537, 0.003419, 0.003250, 0.003280, 0.003224, 0.003229, 0.003272, 0.003312, 0.003233 | 0.003224 | 0.003272 | 0.003537 | 9.902e-09 |
| dir_walk | 4096 | c2 | 0.003085, 0.003080, 0.003208, 0.003226, 0.003213, 0.003212, 0.003265, 0.003286, 0.003268 | 0.003080 | 0.003213 | 0.003286 | 4.969e-09 |
| dir_walk | 4096 | clang | 0.003215, 0.003285, 0.003078, 0.003170, 0.003343, 0.003228, 0.003242, 0.003243, 0.003286 | 0.003078 | 0.003242 | 0.003343 | 5.126e-09 |
| dir_walk | 4096 | rust | 0.003642, 0.003709, 0.003650, 0.003654, 0.003663, 0.003586, 0.003556, 0.003986, 0.003672 | 0.003556 | 0.003654 | 0.003986 | 1.356e-08 |
| dir_walk | 16384 | talma | 0.013832, 0.010153, 0.010092, 0.010395, 0.010007, 0.010058, 0.009908, 0.009928, 0.010879 | 0.009908 | 0.010092 | 0.013832 | 1.400e-06 |
| dir_walk | 16384 | talma-parent | 0.009971, 0.009890, 0.010254, 0.010908, 0.009917, 0.009890, 0.009879, 0.009962, 0.009874 | 0.009874 | 0.009917 | 0.010908 | 1.022e-07 |
| dir_walk | 16384 | c0 | 0.009783, 0.009762, 0.009913, 0.010016, 0.010030, 0.009799, 0.009963, 0.009891, 0.009818 | 0.009762 | 0.009891 | 0.010030 | 9.166e-09 |
| dir_walk | 16384 | c2 | 0.009952, 0.009895, 0.010378, 0.009669, 0.009720, 0.009678, 0.011052, 0.009586, 0.009943 | 0.009586 | 0.009895 | 0.011052 | 1.919e-07 |
| dir_walk | 16384 | clang | 0.009670, 0.009992, 0.010016, 0.011601, 0.014767, 0.011531, 0.010084, 0.010149, 0.010082 | 0.009670 | 0.010084 | 0.014767 | 2.317e-06 |
| dir_walk | 16384 | rust | 0.011494, 0.011192, 0.011891, 0.011900, 0.011432, 0.011236, 0.011159, 0.011167, 0.011162 | 0.011159 | 0.011236 | 0.011900 | 8.222e-08 |
| json_filter | 100000 | talma | 0.004135, 0.004149, 0.003923, 0.003893, 0.003907, 0.003878, 0.003944, 0.003925, 0.004129 | 0.003878 | 0.003925 | 0.004149 | 1.169e-08 |
| json_filter | 100000 | talma-parent | 0.003945, 0.004118, 0.004095, 0.004025, 0.003819, 0.003837, 0.004206, 0.004067, 0.003881 | 0.003819 | 0.004025 | 0.004206 | 1.633e-08 |
| json_filter | 100000 | c0 | 0.015645, 0.016090, 0.015723, 0.016078, 0.015780, 0.015870, 0.015776, 0.016134, 0.015835 | 0.015645 | 0.015835 | 0.016134 | 2.785e-08 |
| json_filter | 100000 | c2 | 0.005438, 0.005197, 0.005355, 0.005170, 0.005297, 0.005322, 0.005166, 0.005073, 0.005107 | 0.005073 | 0.005197 | 0.005438 | 1.334e-08 |
| json_filter | 100000 | clang | 0.003531, 0.003763, 0.003379, 0.003534, 0.003528, 0.003599, 0.003596, 0.003531, 0.003510 | 0.003379 | 0.003531 | 0.003763 | 9.127e-09 |
| json_filter | 100000 | rust | 0.003361, 0.003754, 0.003964, 0.003745, 0.003476, 0.003478, 0.003504, 0.003479, 0.003435 | 0.003361 | 0.003479 | 0.003964 | 3.456e-08 |
| json_filter | 400000 | talma | 0.013677, 0.014010, 0.013104, 0.013169, 0.013336, 0.013690, 0.013499, 0.013749, 0.013162 | 0.013104 | 0.013499 | 0.014010 | 8.843e-08 |
| json_filter | 400000 | talma-parent | 0.013117, 0.012940, 0.013578, 0.013086, 0.013026, 0.013472, 0.013482, 0.013148, 0.012897 | 0.012897 | 0.013117 | 0.013578 | 5.648e-08 |
| json_filter | 400000 | c0 | 0.060513, 0.061992, 0.061606, 0.061967, 0.061423, 0.061940, 0.060550, 0.060386, 0.062186 | 0.060386 | 0.061606 | 0.062186 | 4.624e-07 |
| json_filter | 400000 | c2 | 0.018266, 0.018442, 0.018292, 0.017754, 0.018514, 0.018769, 0.018029, 0.018593, 0.018144 | 0.017754 | 0.018292 | 0.018769 | 8.530e-08 |
| json_filter | 400000 | clang | 0.012004, 0.011914, 0.012034, 0.011603, 0.011626, 0.011958, 0.011364, 0.011416, 0.011772 | 0.011364 | 0.011772 | 0.012034 | 5.700e-08 |
| json_filter | 400000 | rust | 0.011555, 0.011390, 0.011645, 0.011122, 0.011341, 0.011637, 0.011834, 0.011408, 0.011570 | 0.011122 | 0.011555 | 0.011834 | 3.867e-08 |
| json_filter | 1600000 | talma | 0.053006, 0.050343, 0.051184, 0.052029, 0.051180, 0.049721, 0.050459, 0.051408, 0.051046 | 0.049721 | 0.051180 | 0.053006 | 8.297e-07 |
| json_filter | 1600000 | talma-parent | 0.051058, 0.050914, 0.051989, 0.050802, 0.050909, 0.051840, 0.051503, 0.050289, 0.050455 | 0.050289 | 0.050914 | 0.051989 | 3.037e-07 |
| json_filter | 1600000 | c0 | 0.243102, 0.245963, 0.242409, 0.242185, 0.242246, 0.242074, 0.241393, 0.242958, 0.241157 | 0.241157 | 0.242246 | 0.245963 | 1.760e-06 |
| json_filter | 1600000 | c2 | 0.070084, 0.070152, 0.071565, 0.069730, 0.070140, 0.071458, 0.070336, 0.070690, 0.070586 | 0.069730 | 0.070336 | 0.071565 | 3.481e-07 |
| json_filter | 1600000 | clang | 0.044590, 0.045006, 0.044819, 0.044888, 0.044949, 0.045343, 0.045428, 0.045726, 0.046367 | 0.044590 | 0.045006 | 0.046367 | 2.683e-07 |
| json_filter | 1600000 | rust | 0.043815, 0.044034, 0.043872, 0.043903, 0.044455, 0.043824, 0.043730, 0.044154, 0.043886 | 0.043730 | 0.043886 | 0.044455 | 4.410e-08 |
| expr_interp | 500000 | talma | 0.006481, 0.006002, 0.006040, 0.006058, 0.006045, 0.006088, 0.005846, 0.005890, 0.005967 | 0.005846 | 0.006040 | 0.006481 | 2.930e-08 |
| expr_interp | 500000 | talma-parent | 0.006328, 0.006271, 0.005746, 0.005929, 0.005807, 0.006206, 0.006165, 0.006052, 0.005725 | 0.005725 | 0.006052 | 0.006328 | 4.778e-08 |
| expr_interp | 500000 | c0 | 0.011496, 0.011206, 0.011679, 0.011086, 0.011669, 0.011635, 0.011560, 0.011749, 0.011506 | 0.011086 | 0.011560 | 0.011749 | 4.461e-08 |
| expr_interp | 500000 | c2 | 0.006547, 0.006849, 0.006520, 0.006527, 0.006216, 0.006784, 0.006806, 0.006690, 0.006783 | 0.006216 | 0.006690 | 0.006849 | 3.671e-08 |
| expr_interp | 500000 | clang | 0.006095, 0.006701, 0.006902, 0.006553, 0.006577, 0.007316, 0.006795, 0.006752, 0.006540 | 0.006095 | 0.006701 | 0.007316 | 9.554e-08 |
| expr_interp | 500000 | rust | 0.006828, 0.006452, 0.007029, 0.007019, 0.006847, 0.007219, 0.006787, 0.006660, 0.006897 | 0.006452 | 0.006847 | 0.007219 | 4.412e-08 |
| expr_interp | 2000000 | talma | 0.021094, 0.020776, 0.021040, 0.020499, 0.021082, 0.021244, 0.021515, 0.021420, 0.020754 | 0.020499 | 0.021082 | 0.021515 | 9.556e-08 |
| expr_interp | 2000000 | talma-parent | 0.020719, 0.021385, 0.021273, 0.021474, 0.020961, 0.021365, 0.020930, 0.021260, 0.020941 | 0.020719 | 0.021260 | 0.021474 | 6.078e-08 |
| expr_interp | 2000000 | c0 | 0.042669, 0.042989, 0.042785, 0.042716, 0.042615, 0.042835, 0.042747, 0.042849, 0.042924 | 0.042615 | 0.042785 | 0.042989 | 1.285e-08 |
| expr_interp | 2000000 | c2 | 0.023842, 0.023147, 0.023059, 0.023047, 0.023054, 0.023049, 0.023147, 0.023386, 0.023314 | 0.023047 | 0.023147 | 0.023842 | 6.068e-08 |
| expr_interp | 2000000 | clang | 0.022982, 0.024015, 0.023129, 0.023583, 0.023292, 0.023125, 0.022419, 0.023415, 0.023208 | 0.022419 | 0.023208 | 0.024015 | 1.688e-07 |
| expr_interp | 2000000 | rust | 0.023618, 0.022803, 0.023930, 0.023506, 0.023649, 0.023456, 0.024212, 0.023695, 0.024331 | 0.022803 | 0.023649 | 0.024331 | 1.804e-07 |
| expr_interp | 8000000 | talma | 0.081545, 0.081204, 0.082184, 0.081852, 0.082671, 0.082304, 0.082166, 0.082176, 0.081469 | 0.081204 | 0.082166 | 0.082671 | 1.955e-07 |
| expr_interp | 8000000 | talma-parent | 0.083562, 0.083726, 0.080908, 0.081187, 0.083195, 0.082387, 0.082171, 0.082201, 0.082111 | 0.080908 | 0.082201 | 0.083726 | 8.457e-07 |
| expr_interp | 8000000 | c0 | 0.167713, 0.166602, 0.165985, 0.167996, 0.168280, 0.168245, 0.168289, 0.166734, 0.166631 | 0.165985 | 0.167713 | 0.168289 | 7.116e-07 |
| expr_interp | 8000000 | c2 | 0.088538, 0.090415, 0.091586, 0.093263, 0.092263, 0.091967, 0.091217, 0.089118, 0.093288 | 0.088538 | 0.091586 | 0.093288 | 2.493e-06 |
| expr_interp | 8000000 | clang | 0.090535, 0.092745, 0.090290, 0.093647, 0.089074, 0.091005, 0.089522, 0.091037, 0.090889 | 0.089074 | 0.090889 | 0.093647 | 1.852e-06 |
| expr_interp | 8000000 | rust | 0.090397, 0.092862, 0.092097, 0.089318, 0.092121, 0.091501, 0.091120, 0.092849, 0.092194 | 0.089318 | 0.092097 | 0.092862 | 1.213e-06 |
| sort_map | 200000 | talma | 0.008143, 0.008403, 0.008432, 0.008529, 0.008038, 0.009087, 0.008905, 0.008155, 0.008570 | 0.008038 | 0.008432 | 0.009087 | 1.091e-07 |
| sort_map | 200000 | talma-parent | 0.008475, 0.008711, 0.008710, 0.008313, 0.008331, 0.008346, 0.009166, 0.008398, 0.008844 | 0.008313 | 0.008475 | 0.009166 | 7.542e-08 |
| sort_map | 200000 | c0 | 0.021179, 0.020955, 0.020737, 0.021102, 0.020680, 0.020117, 0.019764, 0.020564, 0.020982 | 0.019764 | 0.020737 | 0.021179 | 1.963e-07 |
| sort_map | 200000 | c2 | 0.013170, 0.012948, 0.013204, 0.013503, 0.013634, 0.013479, 0.013544, 0.013560, 0.013276 | 0.012948 | 0.013479 | 0.013634 | 4.668e-08 |
| sort_map | 200000 | clang | 0.013041, 0.012982, 0.012849, 0.012959, 0.012590, 0.012695, 0.012822, 0.012960, 0.012818 | 0.012590 | 0.012849 | 0.013041 | 1.898e-08 |
| sort_map | 200000 | rust | 0.007193, 0.007233, 0.007303, 0.007797, 0.007487, 0.007776, 0.007366, 0.007224, 0.007191 | 0.007191 | 0.007303 | 0.007797 | 5.138e-08 |
| sort_map | 800000 | talma | 0.036344, 0.038408, 0.038329, 0.034647, 0.038368, 0.037624, 0.037833, 0.036384, 0.036447 | 0.034647 | 0.037624 | 0.038408 | 1.460e-06 |
| sort_map | 800000 | talma-parent | 0.038057, 0.039027, 0.038545, 0.038177, 0.034975, 0.034837, 0.034685, 0.034455, 0.034621 | 0.034455 | 0.034975 | 0.039027 | 3.529e-06 |
| sort_map | 800000 | c0 | 0.086589, 0.086751, 0.090287, 0.086766, 0.090573, 0.089611, 0.086929, 0.086452, 0.090410 | 0.086452 | 0.086929 | 0.090573 | 3.139e-06 |
| sort_map | 800000 | c2 | 0.056098, 0.055721, 0.055874, 0.055704, 0.058298, 0.054990, 0.055961, 0.056087, 0.055906 | 0.054990 | 0.055906 | 0.058298 | 7.183e-07 |
| sort_map | 800000 | clang | 0.052148, 0.051671, 0.054095, 0.052845, 0.052602, 0.052187, 0.051534, 0.051372, 0.053296 | 0.051372 | 0.052187 | 0.054095 | 7.066e-07 |
| sort_map | 800000 | rust | 0.033426, 0.034059, 0.033566, 0.031215, 0.033579, 0.031641, 0.031667, 0.032181, 0.034239 | 0.031215 | 0.033426 | 0.034239 | 1.194e-06 |
| sort_map | 3200000 | talma | 0.197810, 0.220078, 0.198085, 0.213454, 0.221249, 0.201137, 0.236174, 0.205212, 0.219405 | 0.197810 | 0.213454 | 0.236174 | 1.499e-04 |
| sort_map | 3200000 | talma-parent | 0.213330, 0.224930, 0.215495, 0.199226, 0.208813, 0.220736, 0.226788, 0.235302, 0.226744 | 0.199226 | 0.220736 | 0.235302 | 1.071e-04 |
| sort_map | 3200000 | c0 | 0.416971, 0.412729, 0.419312, 0.420598, 0.424373, 0.417123, 0.414495, 0.425091, 0.424041 | 0.412729 | 0.419312 | 0.425091 | 1.775e-05 |
| sort_map | 3200000 | c2 | 0.259462, 0.266047, 0.251767, 0.258514, 0.256949, 0.257533, 0.256148, 0.260245, 0.253909 | 0.251767 | 0.257533 | 0.266047 | 1.470e-05 |
| sort_map | 3200000 | clang | 0.255917, 0.255090, 0.246255, 0.235009, 0.233579, 0.234510, 0.235637, 0.246435, 0.242122 | 0.233579 | 0.242122 | 0.255917 | 6.827e-05 |
| sort_map | 3200000 | rust | 0.163590, 0.167191, 0.167795, 0.162913, 0.169284, 0.168621, 0.158775, 0.161845, 0.159118 | 0.158775 | 0.163590 | 0.169284 | 1.443e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007362 | 0.007129 | -0.000233 | -3.16% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025757 | 0.025062 | -0.000695 | -2.70% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.099745 | 0.098314 | -0.001431 | -1.43% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001593 | 0.001825 | 0.000232 | +14.56% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003241 | 0.003234 | -0.000007 | -0.22% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009917 | 0.010092 | 0.000175 | +1.76% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.004025 | 0.003925 | -0.000100 | -2.48% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013117 | 0.013499 | 0.000382 | +2.91% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.050914 | 0.051180 | 0.000266 | +0.52% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006052 | 0.006040 | -0.000012 | -0.20% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.021260 | 0.021082 | -0.000178 | -0.84% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.082201 | 0.082166 | -0.000035 | -0.04% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008475 | 0.008432 | -0.000043 | -0.51% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.034975 | 0.037624 | 0.002649 | +7.57% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.220736 | 0.213454 | -0.007282 | -3.30% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.52x; 64000000->256000000: 3.92x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.77x; 4096->16384: 3.12x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.44x; 400000->1600000: 3.79x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.49x; 2000000->8000000: 3.90x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.46x; 800000->3200000: 5.67x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251504 | 251760 | 251760 | 252004 | 252292 |
| dir_walk | 16384 | 20832 | 20832 | 20832 | 20832 | 20832 | 20840 |
| json_filter | 1600000 | 107296 | 107296 | 107556 | 107860 | 107856 | 108092 |
| expr_interp | 8000000 | 501496 | 501508 | 502064 | 501764 | 502072 | 502304 |
| sort_map | 3200000 | 26508 | 26508 | 26764 | 26760 | 26760 | 27368 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 50896 | 51040 | 144 |
| dir_walk | 321920 | 321912 | -8 | 78384 | 78536 | 152 |
| json_filter | 28712 | 28704 | -8 | 51056 | 51200 | 144 |
| expr_interp | 23576 | 23568 | -8 | 46528 | 46664 | 136 |
| sort_map | 23592 | 23584 | -8 | 46792 | 46936 | 144 |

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

The parent tree contains all ten safe Talma and safe Rust sources, and 1 of those sources changed in this tier. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.356548 | 0.084698 | 0.093091 | 0.067151 | 3.83x | 5.31x | 4.21x | 3.63x | 1.21x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010437 | 0.011472 | 0.009895 | 0.010084 | 1.05x | 1.04x | 0.91x | 1.03x | 1.02x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.242340 | 0.053947 | 0.070336 | 0.045006 | 3.45x | 5.38x | 4.49x | 4.74x | 1.23x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.361708 | 0.097907 | 0.091586 | 0.090889 | 3.95x | 3.98x | 3.69x | 4.40x | 1.06x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.815948 | 0.261737 | 0.257533 | 0.242122 | 3.17x | 3.37x | 3.12x | 3.82x | 1.60x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.024108 | 0.024436 | 0.025073 | 9.270e-08 | 0.006037 | 0.006334 | 0.006991 | 9.719e-08 | 3.55x | 4.77x | 3.86x | 3.43x | 1.18x |
| 64000000 | 0.088480 | 0.089617 | 0.092500 | 1.557e-06 | 0.021276 | 0.022703 | 0.025795 | 2.055e-06 | 3.73x | 5.31x | 3.95x | 3.58x | 1.27x |
| 256000000 | 0.352505 | 0.356548 | 0.361071 | 6.526e-06 | 0.082336 | 0.084698 | 0.108201 | 6.097e-05 | 3.83x | 5.31x | 4.21x | 3.63x | 1.21x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001620 | 0.001632 | 0.001704 | 7.120e-10 | 0.001749 | 0.001766 | 0.001839 | 7.489e-10 | 1.03x | 1.04x | 0.92x | 0.89x | 0.99x |
| 4096 | 0.003386 | 0.003398 | 0.003575 | 3.148e-09 | 0.003684 | 0.003796 | 0.003873 | 4.521e-09 | 1.06x | 1.05x | 0.90x | 1.05x | 1.04x |
| 16384 | 0.010327 | 0.010437 | 0.010657 | 8.063e-09 | 0.011103 | 0.011472 | 0.011764 | 3.451e-08 | 1.05x | 1.04x | 0.91x | 1.03x | 1.02x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.015891 | 0.016228 | 0.017373 | 1.756e-07 | 0.004136 | 0.004211 | 0.004440 | 7.661e-09 | 3.12x | 4.60x | 3.85x | 4.13x | 1.21x |
| 400000 | 0.060035 | 0.061167 | 0.064585 | 1.823e-06 | 0.013851 | 0.014091 | 0.015178 | 1.322e-07 | 3.34x | 5.20x | 4.34x | 4.53x | 1.22x |
| 1600000 | 0.239033 | 0.242340 | 0.246463 | 6.600e-06 | 0.053622 | 0.053947 | 0.054290 | 3.770e-08 | 3.45x | 5.38x | 4.49x | 4.74x | 1.23x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.023414 | 0.023729 | 0.024498 | 1.317e-07 | 0.007121 | 0.007391 | 0.007559 | 2.119e-08 | 3.55x | 3.54x | 3.21x | 3.93x | 1.08x |
| 2000000 | 0.091769 | 0.091951 | 0.092919 | 1.097e-07 | 0.024611 | 0.025204 | 0.026017 | 1.369e-07 | 3.97x | 3.96x | 3.65x | 4.36x | 1.07x |
| 8000000 | 0.360779 | 0.361708 | 0.362378 | 1.697e-07 | 0.096779 | 0.097907 | 0.098933 | 4.839e-07 | 3.95x | 3.98x | 3.69x | 4.40x | 1.06x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.039996 | 0.040540 | 0.041368 | 2.196e-07 | 0.013267 | 0.013590 | 0.014209 | 8.978e-08 | 3.01x | 3.16x | 2.98x | 4.81x | 1.86x |
| 800000 | 0.178561 | 0.180074 | 0.186588 | 5.284e-06 | 0.056179 | 0.056700 | 0.057665 | 2.009e-07 | 3.22x | 3.45x | 3.18x | 4.79x | 1.70x |
| 3200000 | 0.802261 | 0.815948 | 0.853690 | 2.224e-04 | 0.256118 | 0.261737 | 0.265925 | 9.664e-06 | 3.17x | 3.37x | 3.12x | 3.82x | 1.60x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.024394, 0.024358, 0.024609, 0.024217, 0.024436, 0.024969, 0.024617, 0.024108, 0.025073 | 0.024108 | 0.024436 | 0.025073 | 9.270e-08 |
| literal_search | 16000000 | rust-safe | 0.006712, 0.006334, 0.006991, 0.006661, 0.006141, 0.006382, 0.006066, 0.006037, 0.006186 | 0.006037 | 0.006334 | 0.006991 | 9.719e-08 |
| literal_search | 64000000 | talma-safe | 0.090931, 0.091262, 0.089114, 0.089617, 0.089307, 0.088480, 0.092500, 0.090225, 0.088760 | 0.088480 | 0.089617 | 0.092500 | 1.557e-06 |
| literal_search | 64000000 | rust-safe | 0.024683, 0.022703, 0.023336, 0.022361, 0.024075, 0.022170, 0.021276, 0.021418, 0.025795 | 0.021276 | 0.022703 | 0.025795 | 2.055e-06 |
| literal_search | 256000000 | talma-safe | 0.353226, 0.361071, 0.356453, 0.357611, 0.355374, 0.357153, 0.356548, 0.359381, 0.352505 | 0.352505 | 0.356548 | 0.361071 | 6.526e-06 |
| literal_search | 256000000 | rust-safe | 0.082917, 0.083226, 0.092849, 0.084698, 0.082336, 0.108201, 0.089554, 0.083084, 0.088410 | 0.082336 | 0.084698 | 0.108201 | 6.097e-05 |
| dir_walk | 1024 | talma-safe | 0.001631, 0.001620, 0.001704, 0.001663, 0.001672, 0.001635, 0.001622, 0.001632, 0.001629 | 0.001620 | 0.001632 | 0.001704 | 7.120e-10 |
| dir_walk | 1024 | rust-safe | 0.001772, 0.001753, 0.001766, 0.001761, 0.001757, 0.001839, 0.001804, 0.001769, 0.001749 | 0.001749 | 0.001766 | 0.001839 | 7.489e-10 |
| dir_walk | 4096 | talma-safe | 0.003416, 0.003396, 0.003398, 0.003399, 0.003418, 0.003575, 0.003394, 0.003386, 0.003389 | 0.003386 | 0.003398 | 0.003575 | 3.148e-09 |
| dir_walk | 4096 | rust-safe | 0.003699, 0.003847, 0.003684, 0.003850, 0.003766, 0.003714, 0.003796, 0.003873, 0.003827 | 0.003684 | 0.003796 | 0.003873 | 4.521e-09 |
| dir_walk | 16384 | talma-safe | 0.010657, 0.010466, 0.010427, 0.010437, 0.010500, 0.010375, 0.010377, 0.010465, 0.010327 | 0.010327 | 0.010437 | 0.010657 | 8.063e-09 |
| dir_walk | 16384 | rust-safe | 0.011103, 0.011349, 0.011387, 0.011527, 0.011472, 0.011764, 0.011371, 0.011699, 0.011521 | 0.011103 | 0.011472 | 0.011764 | 3.451e-08 |
| json_filter | 100000 | talma-safe | 0.016146, 0.015891, 0.016088, 0.015950, 0.017373, 0.016228, 0.016544, 0.016268, 0.016228 | 0.015891 | 0.016228 | 0.017373 | 1.756e-07 |
| json_filter | 100000 | rust-safe | 0.004136, 0.004162, 0.004143, 0.004440, 0.004243, 0.004227, 0.004218, 0.004159, 0.004211 | 0.004136 | 0.004211 | 0.004440 | 7.661e-09 |
| json_filter | 400000 | talma-safe | 0.060035, 0.064585, 0.062289, 0.060952, 0.060310, 0.061852, 0.061841, 0.061167, 0.060062 | 0.060035 | 0.061167 | 0.064585 | 1.823e-06 |
| json_filter | 400000 | rust-safe | 0.015178, 0.013851, 0.014069, 0.014091, 0.014377, 0.014246, 0.014104, 0.014055, 0.014045 | 0.013851 | 0.014091 | 0.015178 | 1.322e-07 |
| json_filter | 1600000 | talma-safe | 0.246463, 0.242340, 0.245714, 0.239033, 0.239321, 0.244777, 0.244903, 0.241906, 0.241420 | 0.239033 | 0.242340 | 0.246463 | 6.600e-06 |
| json_filter | 1600000 | rust-safe | 0.054029, 0.053947, 0.053811, 0.054155, 0.053892, 0.053854, 0.054290, 0.054151, 0.053622 | 0.053622 | 0.053947 | 0.054290 | 3.770e-08 |
| expr_interp | 500000 | talma-safe | 0.023456, 0.023414, 0.024333, 0.023536, 0.024498, 0.024069, 0.023729, 0.023689, 0.023854 | 0.023414 | 0.023729 | 0.024498 | 1.317e-07 |
| expr_interp | 500000 | rust-safe | 0.007402, 0.007559, 0.007121, 0.007267, 0.007403, 0.007504, 0.007245, 0.007132, 0.007391 | 0.007121 | 0.007391 | 0.007559 | 2.119e-08 |
| expr_interp | 2000000 | talma-safe | 0.092324, 0.091769, 0.091951, 0.091886, 0.091976, 0.091889, 0.092919, 0.092038, 0.091925 | 0.091769 | 0.091951 | 0.092919 | 1.097e-07 |
| expr_interp | 2000000 | rust-safe | 0.024992, 0.024611, 0.025322, 0.024996, 0.025508, 0.026017, 0.025204, 0.025360, 0.025108 | 0.024611 | 0.025204 | 0.026017 | 1.369e-07 |
| expr_interp | 8000000 | talma-safe | 0.362378, 0.361342, 0.361568, 0.361708, 0.361595, 0.360779, 0.361857, 0.361882, 0.361837 | 0.360779 | 0.361708 | 0.362378 | 1.697e-07 |
| expr_interp | 8000000 | rust-safe | 0.097907, 0.098933, 0.097328, 0.096779, 0.097586, 0.098816, 0.097606, 0.098028, 0.098741 | 0.096779 | 0.097907 | 0.098933 | 4.839e-07 |
| sort_map | 200000 | talma-safe | 0.040540, 0.040574, 0.041161, 0.041368, 0.040329, 0.040107, 0.039996, 0.040154, 0.041035 | 0.039996 | 0.040540 | 0.041368 | 2.196e-07 |
| sort_map | 200000 | rust-safe | 0.013590, 0.014117, 0.013924, 0.013577, 0.013444, 0.013736, 0.014209, 0.013267, 0.013491 | 0.013267 | 0.013590 | 0.014209 | 8.978e-08 |
| sort_map | 800000 | talma-safe | 0.180074, 0.180570, 0.179808, 0.178561, 0.178577, 0.181726, 0.181408, 0.186588, 0.179654 | 0.178561 | 0.180074 | 0.186588 | 5.284e-06 |
| sort_map | 800000 | rust-safe | 0.057476, 0.056601, 0.056907, 0.056179, 0.057665, 0.056677, 0.056724, 0.056700, 0.056428 | 0.056179 | 0.056700 | 0.057665 | 2.009e-07 |
| sort_map | 3200000 | talma-safe | 0.805276, 0.817987, 0.815948, 0.853690, 0.802261, 0.810443, 0.829365, 0.825216, 0.808969 | 0.802261 | 0.815948 | 0.853690 | 2.224e-04 |
| sort_map | 3200000 | rust-safe | 0.258720, 0.259548, 0.264026, 0.265925, 0.259031, 0.261737, 0.256118, 0.262390, 0.265193 | 0.256118 | 0.261737 | 0.265925 | 9.664e-06 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 264832 | 252352 | 251760 | 251760 | 252004 | 251508 | 252292 |
| dir_walk | 16384 | 20644 | 20840 | 20832 | 20832 | 20832 | 20832 | 20840 |
| json_filter | 1600000 | 107232 | 108168 | 107556 | 107860 | 107856 | 107296 | 108092 |
| expr_interp | 8000000 | 501512 | 502312 | 502064 | 501764 | 502072 | 501496 | 502304 |
| sort_map | 3200000 | 26432 | 27060 | 26764 | 26760 | 26760 | 26508 | 27368 |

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
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.098314 | 0.093091 | 0.067151 | 0.070176 (raw Rust) | 1.06x | 1.46x | 1.40x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.010092 | 0.009895 | 0.010084 | 0.011236 (raw Rust) | 1.02x | 1.00x | 0.90x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.051180 | 0.070336 | 0.045006 | 0.043886 (raw Rust) | 0.73x | 1.14x | 1.17x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.082166 | 0.091586 | 0.090889 | 0.092097 (raw Rust) | 0.90x | 0.90x | 0.89x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.213454 | 0.257533 | 0.242122 | 0.163590 (raw Rust) | 0.83x | 0.88x | 1.30x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.356548 | 0.093091 | 0.067151 | 0.084698 (safe Rust) | 3.83x | 5.31x | 4.21x | Safe Talma/raw Talma 3.63x; Safe Rust/raw Rust 1.21x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.010437 | 0.009895 | 0.010084 | 0.011472 (safe Rust) | 1.05x | 1.04x | 0.91x | Safe Talma/raw Talma 1.03x; Safe Rust/raw Rust 1.02x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.242340 | 0.070336 | 0.045006 | 0.053947 (safe Rust) | 3.45x | 5.38x | 4.49x | Safe Talma/raw Talma 4.74x; Safe Rust/raw Rust 1.23x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.361708 | 0.091586 | 0.090889 | 0.097907 (safe Rust) | 3.95x | 3.98x | 3.69x | Safe Talma/raw Talma 4.40x; Safe Rust/raw Rust 1.06x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.815948 | 0.257533 | 0.242122 | 0.261737 (safe Rust) | 3.17x | 3.37x | 3.12x | Safe Talma/raw Talma 3.82x; Safe Rust/raw Rust 1.60x |


## Workload Callgrind preflight

Tier `checked-bulk-api` preflight at the smallest workload sizes with parent `tier/borrow-rc-mutators` and the child working tree. Parent materialized at `/tmp/talma-checked-bulk-parent-9T8lCS` from `git archive tier/borrow-rc-mutators current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-checked-bulk-parent-9T8lCS`; parent assembler built with `CARGO_TARGET_DIR=/tmp/talma-checked-bulk-parent-9T8lCS/assembler/target cargo build --release --locked --manifest-path /tmp/talma-checked-bulk-parent-9T8lCS/assembler/Cargo.toml`; child assembler built with `cargo build --release --locked --manifest-path assembler/Cargo.toml`. Both assembler sources and `current/frozen.clif` are byte-identical to the parent; the compiler source and seed are unchanged.

Compilers were built with `/tmp/talma-checked-bulk-preflight-OTtq8M/child_compiler` from `current/frozen.clif` and `/tmp/talma-checked-bulk-preflight-OTtq8M/parent_compiler` from `/tmp/talma-checked-bulk-parent-9T8lCS/current/frozen.clif` using the 4 GB vmem (`ulimit -v 3906250`) and 60 s wall compile caps. Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled with `<side-assembler>` and linked with `cc`. Parent used `/tmp/talma-checked-bulk-parent-9T8lCS/stdlib/lib`, `/tmp/talma-checked-bulk-parent-9T8lCS/collections/lib`, and `/tmp/talma-checked-bulk-parent-9T8lCS/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/talma-checked-bulk-preflight-OTtq8M/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/talma-checked-bulk-preflight-OTtq8M/norm/workload` one side at a time. Each row ran twice with `( ulimit -v 31250000; timeout 120 valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/talma-checked-bulk-preflight-OTtq8M/norm/workload <args> )`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/talma-checked-bulk-preflight-OTtq8M/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes (`ulimit -v 31250000` KiB), 120 s wall cap, no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 198463916 | 198463916 | 198463916 | 198463916 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 502906813 | 502906813 | 502907663 | 502907663 | 850 | +0.0002% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 827474 | 827474 | 827474 | 827474 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1629292 | 1629292 | 1630466 | 1630466 | 1174 | +0.0721% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69659473 | 69659473 | 69659473 | 69659473 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 813885618 | 813885618 | 494172045 | 494172045 | -319713573 | -39.2824% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127647185 | 127647185 | 127647185 | 127647185 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 435154828 | 435154828 | 435155678 | 435155678 | 850 | +0.0002% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63530820 | 63530820 | 63530820 | 63530820 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 1489631369 | 1489631369 | 1489632219 | 1489632219 | 850 | +0.0001% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |


## RC symbol breakdown (safe json_filter 100000)

Parent total `813,885,618` `Ir`; child total `494,172,045` `Ir`. Self `Ir` and share come from `callgrind_annotate --threshold=100 --inclusive=no` on the same normalized-pathname parent and child runs above. The `talmaRcGuard` and `talmaDecRc` rows are absent (recorded as 0) because assembler inlining merges or renames those symbol rows; the drop symbols retain the inlined decrement and guard cost. Expected mechanism: replacing the `appFragGo` byte-copy loop with `bufSetRangeFrom` and the `jExpect` byte-by-byte literal comparison with `bufRangeEq` removes per-byte `bufByte`/`putB` work and call overhead while leaving the unchanged `oldJ`/`oldF` drop idiom and other call sites; the new bulk calls keep `memcpy`/`memcmp` behind bounds guards. The RC row values are unchanged absolute `Ir`, while total `Ir` falls, so the recorded RC symbol sum share rises from `22.12%` to `36.42%`. The advisor experiment 3 at `8fe70f6` reported scratch stdlib checked bulk APIs at `610,909,503` `Ir` standard (`-81.3%` from `3,271,588,363`) and `350,590,160` `Ir` with the inliner (`-89.3%`). The measured child is `494,172,045` `Ir` (`-319,713,573`, `-39.2824%` from the immediate parent `813,885,618`), which is `-84.90%` from the `3,271,588,363` baseline and lies below the standard experiment value and above the with-inliner value. The residual gap to the with-inliner value is explained by the current assembler inliner rule: it accepts callees with no local or indirect calls and calls only to imported noreturn externs, so `bufSetRangeFrom` and `bufRangeEq` (which call imported `memcpy`/`memcmp`) stay out-of-line; their self `Ir` is `37,800,000` and `27,000,045`. No compiler or inliner change is made. No timing threshold is added.

| symbol | parent self Ir | parent share | child self Ir | child share |
|---|---:|---:|---:|---:|
| `talmaIncRc` | 62500175 | 7.68% | 62500175 | 12.65% |
| `talmaRcGuard` | 0 | 0.00% | 0 | 0.00% |
| `talmaDecRc` | 0 | 0.00% | 0 | 0.00% |
| `talmaDropT$$std_2fbuffer$$Buffer` | 112800714 | 13.86% | 112800714 | 22.83% |
| `talmaDropT$$std_2farray$$Array` | 4700155 | 0.58% | 4700155 | 0.95% |
| `D$$json_5ffilter$$putB` | 39252924 | 4.82% | 7452924 | 1.51% |
| `D$$std_2fbuffer$$bufPutByte` | 150469542 | 18.49% | 28569542 | 5.78% |
| `D$$json_5ffilter$$putA` | 109212 | 0.01% | 109212 | 0.02% |
| `D$$std_2farray$$arrPut` | 291232 | 0.04% | 291232 | 0.06% |
| `D$$std_2fbuffer$$bufSetRangeFrom` | 0 | 0.00% | 37800000 | 7.65% |
| `D$$std_2fbuffer$$bufRangeEq` | 0 | 0.00% | 27000045 | 5.46% |
| RC symbol sum (`talmaIncRc` + `talmaRcGuard` + `talmaDecRc` + `Buffer` drop + `Array` drop) | 180001044 | 22.12% | 180001044 | 36.42% |


## Measurement provenance and instrument limits

The immediate parent is `tier/borrow-rc-mutators` (commit `52f9ed03a354baa433bbc01ccb41dfac51a5df1c`, seed `current/frozen.clif` 1,759,195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) materialized from git at `/tmp/talma-checked-bulk-parent-9T8lCS`. The ledger row `checked-bulk-api` lists the changed source files `collections/lib/std/buffer.talma` and `benchmarks/workloads/json_filter/safe/json_filter.talma`. Compiler source, assembler source, `current/frozen.clif`, stdlib, raw workload sources, the other four safe Talma sources, safe Rust sources, and C peers are byte-identical to the parent; no compiler-engine benchmark run applies and no new seed or compiler `.text` record is generated. The compiler section above remains the unchanged parent-record identity. The workload record regenerates the workloads section with parent-relative `Safe source identity`, updated safe source and collections tree hashes, the `Goal outcomes` table matching the recorded medians and derived labels, and the ten raw/safe smallest-size `Workload Callgrind preflight` rows with two-run identity and the bounded RC symbol breakdown.

Timing includes process start and cannot separate generation, parsing, scanning, transformation, user time, or system time. Peak RSS includes the loader and runtime and has no phase attribution. The interposer cannot attribute allocation sites, detect overreads, or establish leak cleanliness. Directory-walk measurements are filesystem and page-cache sensitive. The JSON, bytecode, and buffer generators are included in workload timing. Safe timings are child-only in parent mode. No performance, memory-safety, bounded-memory, ownership, or reusable-process cleanup claim is made beyond the recorded measurements and their limits.

Safe peer ownership and checked-bulk evidence for this tier is recorded by the `borrow-rc` and `checked-bulk` suites in `tests/restored.py`: `bufPutByte`/`arrPut` and `bufSetRangeFrom`/`bufRangeEq` positive behavior, exit-136 trap and mutation arms, guard-before-bulk emitted-CLIF block-graph and object-relocation checks, zero `talmaIncRc`/`talmaRcGuard` calls in non-escaping calling functions with an alias-returning negative control, escaping/returned-handle and positive-fixture interposer `malloc == free`, `live == 0`, Valgrind `--leak-check=full` zero errors and no definite leak, constant allocation counts across 1 and 64 mutator-loop iterations, and free-removal and double-free fire-on-fault arms. Open debt `F088` records the pre-existing alias-returning ownership limitation in `tests/fixtures/borrow-rc/escape_alias.talma`; this tier does not change compiler ownership. The interposer sees libc `malloc`/`free` calls and requested bytes only; it cannot attribute allocation sites or see non-libc storage. Valgrind sees executed-fixture invalid access and definite leaks, not every RC imbalance or timing.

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
