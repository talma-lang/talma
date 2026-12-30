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
| literal_search | 256000000 (buffer bytes) | 0.098640 | 0.230357 | 0.091520 | 0.066327 | 0.068583 | 0.43x | 1.08x | 1.49x | 1.44x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010221 | 0.009867 | 0.009787 | 0.010067 | 0.011416 | 1.04x | 1.04x | 1.02x | 0.90x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050797 | 0.243441 | 0.070646 | 0.045073 | 0.043983 | 0.21x | 0.72x | 1.13x | 1.15x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.080681 | 0.167432 | 0.090164 | 0.090798 | 0.091456 | 0.48x | 0.89x | 0.89x | 0.88x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.174712 | 0.395785 | 0.254644 | 0.235227 | 0.162815 | 0.44x | 0.69x | 0.74x | 1.07x | byte-equal (`cmp` exit 0) |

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
| collections tree sha256 | `096013b97b06d9bd439fd47c3f3c5d972172c2c086d7ea41f095b0b6a3b8b092` |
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
| host loadavg | 2.59 1.32 1.56 1/4580 2098 |
| cpu frequency | 5506.132 MHz |
| instrument floor | 0.000932 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-borrow-rc-parent-UkXGNm/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) |
| parent assembler | `/tmp/talma-borrow-rc-parent-UkXGNm/assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-borrow-rc-parent-UkXGNm/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent collections root | `/tmp/talma-borrow-rc-parent-UkXGNm/collections/lib` |
| parent collections tree sha256 | `d4fd54a16395b84ed63e3d8b06718d3ad5ef1f8779fe40ef62705dec5a5c8790` |
| parent workload root | `/tmp/talma-borrow-rc-parent-UkXGNm/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-borrow-rc-parent-UkXGNm/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-borrow-rc-parent-UkXGNm/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-borrow-rc-parent-UkXGNm/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-borrow-rc-parent-UkXGNm/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-borrow-rc-parent-UkXGNm/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006530 | 0.006922 | 0.007784 | 1.612e-07 | 0.015136 | 0.015548 | 0.016455 | 1.445e-07 | 0.006494 | 0.006611 | 0.007300 | 6.458e-08 | 0.004853 | 0.004864 | 0.005532 | 6.582e-08 | 0.005066 | 0.005123 | 0.005602 | 3.686e-08 | 0.45x | 1.05x | 1.42x | 1.35x |
| 64000000 | 0.024658 | 0.024944 | 0.026494 | 2.606e-07 | 0.056220 | 0.056850 | 0.060202 | 2.204e-06 | 0.023037 | 0.023944 | 0.024329 | 1.449e-07 | 0.016195 | 0.016749 | 0.017607 | 2.687e-07 | 0.017019 | 0.017481 | 0.019421 | 5.301e-07 | 0.44x | 1.04x | 1.49x | 1.43x |
| 256000000 | 0.095909 | 0.098640 | 0.099751 | 1.389e-06 | 0.221741 | 0.230357 | 0.234805 | 1.735e-05 | 0.090413 | 0.091520 | 0.092138 | 2.501e-07 | 0.065126 | 0.066327 | 0.073312 | 7.109e-06 | 0.068144 | 0.068583 | 0.076606 | 8.549e-06 | 0.43x | 1.08x | 1.49x | 1.44x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001609 | 0.001619 | 0.001967 | 1.173e-08 | 0.001588 | 0.001646 | 0.001759 | 3.960e-09 | 0.001474 | 0.001578 | 0.001595 | 1.270e-09 | 0.001562 | 0.001583 | 0.001856 | 1.230e-08 | 0.001743 | 0.001768 | 0.001868 | 1.777e-09 | 0.98x | 1.03x | 1.02x | 0.92x |
| 4096 | 0.003219 | 0.003258 | 0.003529 | 8.601e-09 | 0.003155 | 0.003214 | 0.003327 | 1.871e-09 | 0.003198 | 0.003218 | 0.003281 | 7.232e-10 | 0.003127 | 0.003270 | 0.003509 | 1.683e-08 | 0.003526 | 0.003665 | 0.003973 | 2.091e-08 | 1.01x | 1.01x | 1.00x | 0.89x |
| 16384 | 0.009868 | 0.010221 | 0.012146 | 4.481e-07 | 0.009759 | 0.009867 | 0.010879 | 1.056e-07 | 0.009670 | 0.009787 | 0.010198 | 3.015e-08 | 0.009910 | 0.010067 | 0.010408 | 2.299e-08 | 0.011204 | 0.011416 | 0.011725 | 3.509e-08 | 1.04x | 1.04x | 1.02x | 0.90x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003885 | 0.003932 | 0.004221 | 1.109e-08 | 0.015838 | 0.016019 | 0.016314 | 2.241e-08 | 0.005065 | 0.005124 | 0.005421 | 1.056e-08 | 0.003497 | 0.003519 | 0.003796 | 7.673e-09 | 0.003449 | 0.003498 | 0.003877 | 1.493e-08 | 0.25x | 0.77x | 1.12x | 1.12x |
| 400000 | 0.012884 | 0.013220 | 0.013947 | 1.174e-07 | 0.060615 | 0.061720 | 0.062812 | 5.061e-07 | 0.018056 | 0.018200 | 0.019095 | 9.346e-08 | 0.011369 | 0.011820 | 0.012023 | 4.307e-08 | 0.011054 | 0.011472 | 0.012532 | 2.381e-07 | 0.21x | 0.73x | 1.12x | 1.15x |
| 1600000 | 0.050344 | 0.050797 | 0.052202 | 2.979e-07 | 0.241342 | 0.243441 | 0.246084 | 2.734e-06 | 0.070202 | 0.070646 | 0.072538 | 4.366e-07 | 0.044883 | 0.045073 | 0.046496 | 3.724e-07 | 0.043419 | 0.043983 | 0.044380 | 6.834e-08 | 0.21x | 0.72x | 1.13x | 1.15x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005339 | 0.005367 | 0.006106 | 7.642e-08 | 0.010953 | 0.011159 | 0.011918 | 8.252e-08 | 0.005872 | 0.006064 | 0.007712 | 4.745e-07 | 0.005891 | 0.005923 | 0.006559 | 6.362e-08 | 0.005976 | 0.006194 | 0.007207 | 1.484e-07 | 0.48x | 0.89x | 0.91x | 0.87x |
| 2000000 | 0.019199 | 0.020222 | 0.020921 | 3.095e-07 | 0.041512 | 0.042616 | 0.043883 | 6.688e-07 | 0.021809 | 0.022548 | 0.023721 | 4.112e-07 | 0.021428 | 0.022549 | 0.023128 | 3.314e-07 | 0.021514 | 0.022586 | 0.024141 | 4.869e-07 | 0.47x | 0.90x | 0.90x | 0.90x |
| 8000000 | 0.080019 | 0.080681 | 0.082307 | 6.895e-07 | 0.166550 | 0.167432 | 0.168276 | 2.303e-07 | 0.088777 | 0.090164 | 0.092216 | 1.177e-06 | 0.089347 | 0.090798 | 0.092109 | 6.766e-07 | 0.090302 | 0.091456 | 0.093941 | 1.163e-06 | 0.48x | 0.89x | 0.89x | 0.88x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008088 | 0.008552 | 0.009251 | 1.392e-07 | 0.020064 | 0.020652 | 0.020754 | 3.985e-08 | 0.013389 | 0.013635 | 0.014092 | 4.428e-08 | 0.012246 | 0.012544 | 0.012691 | 2.109e-08 | 0.007181 | 0.007306 | 0.007855 | 5.566e-08 | 0.41x | 0.63x | 0.68x | 1.17x |
| 800000 | 0.035022 | 0.037709 | 0.038657 | 1.648e-06 | 0.086216 | 0.087140 | 0.089900 | 1.814e-06 | 0.055144 | 0.056410 | 0.057868 | 7.610e-07 | 0.052135 | 0.053331 | 0.054188 | 2.771e-07 | 0.031010 | 0.032490 | 0.033552 | 6.362e-07 | 0.43x | 0.67x | 0.71x | 1.16x |
| 3200000 | 0.173173 | 0.174712 | 0.193984 | 7.647e-05 | 0.393547 | 0.395785 | 0.406359 | 2.567e-05 | 0.250863 | 0.254644 | 0.259327 | 5.390e-06 | 0.233758 | 0.235227 | 0.246097 | 2.570e-05 | 0.157632 | 0.162815 | 0.169281 | 2.063e-05 | 0.44x | 0.69x | 0.74x | 1.07x |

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
| empty-process floor | control | control | 0.001036, 0.000982, 0.000976, 0.000948, 0.000942, 0.000937, 0.000936, 0.000932, 0.000998 | 0.000932 | 0.000948 | 0.001036 | 1.119e-09 |
| literal_search | 16000000 | talma | 0.006922, 0.007784, 0.006747, 0.006750, 0.006530, 0.006855, 0.007299, 0.007616, 0.007229 | 0.006530 | 0.006922 | 0.007784 | 1.612e-07 |
| literal_search | 16000000 | talma-parent | 0.007271, 0.007265, 0.007262, 0.006560, 0.007107, 0.007185, 0.007097, 0.006891, 0.006792 | 0.006560 | 0.007107 | 0.007271 | 5.507e-08 |
| literal_search | 16000000 | c0 | 0.015266, 0.015582, 0.015674, 0.015136, 0.015174, 0.015548, 0.015332, 0.016455, 0.015706 | 0.015136 | 0.015548 | 0.016455 | 1.445e-07 |
| literal_search | 16000000 | c2 | 0.006508, 0.006494, 0.006611, 0.007300, 0.006525, 0.006764, 0.006688, 0.006559, 0.006985 | 0.006494 | 0.006611 | 0.007300 | 6.458e-08 |
| literal_search | 16000000 | clang | 0.004871, 0.004864, 0.005418, 0.005532, 0.004853, 0.004865, 0.004856, 0.004862, 0.004859 | 0.004853 | 0.004864 | 0.005532 | 6.582e-08 |
| literal_search | 16000000 | rust | 0.005066, 0.005602, 0.005462, 0.005400, 0.005123, 0.005084, 0.005105, 0.005075, 0.005356 | 0.005066 | 0.005123 | 0.005602 | 3.686e-08 |
| literal_search | 64000000 | talma | 0.024658, 0.025299, 0.024873, 0.024925, 0.026494, 0.024849, 0.025086, 0.024944, 0.025029 | 0.024658 | 0.024944 | 0.026494 | 2.606e-07 |
| literal_search | 64000000 | talma-parent | 0.025376, 0.024495, 0.024258, 0.024784, 0.024986, 0.025252, 0.024829, 0.024292, 0.025090 | 0.024258 | 0.024829 | 0.025376 | 1.442e-07 |
| literal_search | 64000000 | c0 | 0.056977, 0.060202, 0.056850, 0.060158, 0.056301, 0.056805, 0.056439, 0.056220, 0.057171 | 0.056220 | 0.056850 | 0.060202 | 2.204e-06 |
| literal_search | 64000000 | c2 | 0.023720, 0.023944, 0.024012, 0.024329, 0.024186, 0.023037, 0.023881, 0.023368, 0.023988 | 0.023037 | 0.023944 | 0.024329 | 1.449e-07 |
| literal_search | 64000000 | clang | 0.017607, 0.016982, 0.016371, 0.017457, 0.016749, 0.016336, 0.016195, 0.016734, 0.017576 | 0.016195 | 0.016749 | 0.017607 | 2.687e-07 |
| literal_search | 64000000 | rust | 0.017481, 0.017618, 0.017112, 0.017113, 0.018025, 0.019421, 0.018181, 0.017019, 0.017185 | 0.017019 | 0.017481 | 0.019421 | 5.301e-07 |
| literal_search | 256000000 | talma | 0.098694, 0.098687, 0.095909, 0.098640, 0.099751, 0.098045, 0.097579, 0.099715, 0.096986 | 0.095909 | 0.098640 | 0.099751 | 1.389e-06 |
| literal_search | 256000000 | talma-parent | 0.099365, 0.094423, 0.098050, 0.100360, 0.096792, 0.100622, 0.100174, 0.099286, 0.100555 | 0.094423 | 0.099365 | 0.100622 | 3.890e-06 |
| literal_search | 256000000 | c0 | 0.234805, 0.227096, 0.230855, 0.230357, 0.221741, 0.222517, 0.230943, 0.229967, 0.232762 | 0.221741 | 0.230357 | 0.234805 | 1.735e-05 |
| literal_search | 256000000 | c2 | 0.091594, 0.090413, 0.091597, 0.092074, 0.091427, 0.091164, 0.091021, 0.091520, 0.092138 | 0.090413 | 0.091520 | 0.092138 | 2.501e-07 |
| literal_search | 256000000 | clang | 0.068143, 0.070857, 0.068485, 0.065316, 0.066327, 0.065863, 0.065664, 0.065126, 0.073312 | 0.065126 | 0.066327 | 0.073312 | 7.109e-06 |
| literal_search | 256000000 | rust | 0.076606, 0.068578, 0.074552, 0.071673, 0.068144, 0.068583, 0.068325, 0.068425, 0.070566 | 0.068144 | 0.068583 | 0.076606 | 8.549e-06 |
| dir_walk | 1024 | talma | 0.001967, 0.001664, 0.001659, 0.001668, 0.001619, 0.001611, 0.001609, 0.001609, 0.001609 | 0.001609 | 0.001619 | 0.001967 | 1.173e-08 |
| dir_walk | 1024 | talma-parent | 0.001615, 0.001584, 0.001584, 0.001711, 0.001982, 0.001939, 0.001932, 0.001637, 0.001603 | 0.001584 | 0.001637 | 0.001982 | 2.544e-08 |
| dir_walk | 1024 | c0 | 0.001592, 0.001646, 0.001759, 0.001632, 0.001732, 0.001749, 0.001632, 0.001707, 0.001588 | 0.001588 | 0.001646 | 0.001759 | 3.960e-09 |
| dir_walk | 1024 | c2 | 0.001595, 0.001576, 0.001583, 0.001553, 0.001474, 0.001593, 0.001578, 0.001593, 0.001569 | 0.001474 | 0.001578 | 0.001595 | 1.270e-09 |
| dir_walk | 1024 | clang | 0.001570, 0.001579, 0.001842, 0.001624, 0.001583, 0.001562, 0.001570, 0.001856, 0.001620 | 0.001562 | 0.001583 | 0.001856 | 1.230e-08 |
| dir_walk | 1024 | rust | 0.001856, 0.001868, 0.001759, 0.001743, 0.001768, 0.001760, 0.001769, 0.001764, 0.001790 | 0.001743 | 0.001768 | 0.001868 | 1.777e-09 |
| dir_walk | 4096 | talma | 0.003309, 0.003272, 0.003239, 0.003230, 0.003219, 0.003529, 0.003246, 0.003258, 0.003366 | 0.003219 | 0.003258 | 0.003529 | 8.601e-09 |
| dir_walk | 4096 | talma-parent | 0.003230, 0.003246, 0.003209, 0.004331, 0.003310, 0.003241, 0.003230, 0.003505, 0.003287 | 0.003209 | 0.003246 | 0.004331 | 1.158e-07 |
| dir_walk | 4096 | c0 | 0.003327, 0.003225, 0.003232, 0.003208, 0.003211, 0.003217, 0.003193, 0.003214, 0.003155 | 0.003155 | 0.003214 | 0.003327 | 1.871e-09 |
| dir_walk | 4096 | c2 | 0.003208, 0.003198, 0.003202, 0.003210, 0.003281, 0.003258, 0.003218, 0.003228, 0.003248 | 0.003198 | 0.003218 | 0.003281 | 7.232e-10 |
| dir_walk | 4096 | clang | 0.003245, 0.003234, 0.003506, 0.003270, 0.003278, 0.003509, 0.003460, 0.003127, 0.003236 | 0.003127 | 0.003270 | 0.003509 | 1.683e-08 |
| dir_walk | 4096 | rust | 0.003646, 0.003628, 0.003665, 0.003924, 0.003973, 0.003832, 0.003646, 0.003840, 0.003526 | 0.003526 | 0.003665 | 0.003973 | 2.091e-08 |
| dir_walk | 16384 | talma | 0.012146, 0.010791, 0.010221, 0.010130, 0.010890, 0.009998, 0.010031, 0.009868, 0.010470 | 0.009868 | 0.010221 | 0.012146 | 4.481e-07 |
| dir_walk | 16384 | talma-parent | 0.009999, 0.010218, 0.009913, 0.009893, 0.009834, 0.010062, 0.009941, 0.009845, 0.009826 | 0.009826 | 0.009913 | 0.010218 | 1.459e-08 |
| dir_walk | 16384 | c0 | 0.009950, 0.010085, 0.010879, 0.009858, 0.010110, 0.009759, 0.009867, 0.009865, 0.009788 | 0.009759 | 0.009867 | 0.010879 | 1.056e-07 |
| dir_walk | 16384 | c2 | 0.009747, 0.010003, 0.010022, 0.009787, 0.009877, 0.010198, 0.009684, 0.009701, 0.009670 | 0.009670 | 0.009787 | 0.010198 | 3.015e-08 |
| dir_walk | 16384 | clang | 0.009910, 0.010041, 0.010067, 0.010166, 0.010408, 0.009989, 0.010075, 0.010239, 0.009911 | 0.009910 | 0.010067 | 0.010408 | 2.299e-08 |
| dir_walk | 16384 | rust | 0.011695, 0.011725, 0.011625, 0.011233, 0.011416, 0.011204, 0.011266, 0.011467, 0.011367 | 0.011204 | 0.011416 | 0.011725 | 3.509e-08 |
| json_filter | 100000 | talma | 0.003932, 0.003891, 0.003885, 0.004085, 0.003932, 0.003894, 0.004003, 0.003943, 0.004221 | 0.003885 | 0.003932 | 0.004221 | 1.109e-08 |
| json_filter | 100000 | talma-parent | 0.003805, 0.004080, 0.003920, 0.003973, 0.003990, 0.003955, 0.003927, 0.004053, 0.003995 | 0.003805 | 0.003973 | 0.004080 | 5.745e-09 |
| json_filter | 100000 | c0 | 0.015960, 0.015862, 0.016074, 0.015850, 0.016169, 0.015838, 0.016314, 0.016019, 0.016028 | 0.015838 | 0.016019 | 0.016314 | 2.241e-08 |
| json_filter | 100000 | c2 | 0.005421, 0.005072, 0.005129, 0.005124, 0.005152, 0.005076, 0.005125, 0.005065, 0.005108 | 0.005065 | 0.005124 | 0.005421 | 1.056e-08 |
| json_filter | 100000 | clang | 0.003551, 0.003536, 0.003512, 0.003519, 0.003506, 0.003497, 0.003517, 0.003571, 0.003796 | 0.003497 | 0.003519 | 0.003796 | 7.673e-09 |
| json_filter | 100000 | rust | 0.003512, 0.003498, 0.003877, 0.003576, 0.003498, 0.003564, 0.003474, 0.003489, 0.003449 | 0.003449 | 0.003498 | 0.003877 | 1.493e-08 |
| json_filter | 400000 | talma | 0.012920, 0.013579, 0.013255, 0.012994, 0.013220, 0.012912, 0.013449, 0.013947, 0.012884 | 0.012884 | 0.013220 | 0.013947 | 1.174e-07 |
| json_filter | 400000 | talma-parent | 0.013019, 0.012990, 0.013108, 0.013031, 0.014045, 0.013329, 0.013071, 0.013468, 0.013101 | 0.012990 | 0.013101 | 0.014045 | 1.031e-07 |
| json_filter | 400000 | c0 | 0.062812, 0.061720, 0.062052, 0.061865, 0.060651, 0.062205, 0.060853, 0.061543, 0.060615 | 0.060615 | 0.061720 | 0.062812 | 5.061e-07 |
| json_filter | 400000 | c2 | 0.018447, 0.018107, 0.018200, 0.019095, 0.018161, 0.018087, 0.018056, 0.018444, 0.018337 | 0.018056 | 0.018200 | 0.019095 | 9.346e-08 |
| json_filter | 400000 | clang | 0.011820, 0.011867, 0.012023, 0.011835, 0.011636, 0.011369, 0.011466, 0.011866, 0.011532 | 0.011369 | 0.011820 | 0.012023 | 4.307e-08 |
| json_filter | 400000 | rust | 0.011232, 0.011054, 0.012532, 0.012264, 0.011863, 0.011723, 0.011197, 0.011226, 0.011472 | 0.011054 | 0.011472 | 0.012532 | 2.381e-07 |
| json_filter | 1600000 | talma | 0.050491, 0.051016, 0.051410, 0.050530, 0.052202, 0.050344, 0.050898, 0.050797, 0.050597 | 0.050344 | 0.050797 | 0.052202 | 2.979e-07 |
| json_filter | 1600000 | talma-parent | 0.051355, 0.051156, 0.051063, 0.051194, 0.051302, 0.053135, 0.051317, 0.050688, 0.051164 | 0.050688 | 0.051194 | 0.053135 | 4.224e-07 |
| json_filter | 1600000 | c0 | 0.244307, 0.244908, 0.242162, 0.246084, 0.241586, 0.241685, 0.241342, 0.243441, 0.244918 | 0.241342 | 0.243441 | 0.246084 | 2.734e-06 |
| json_filter | 1600000 | c2 | 0.071195, 0.070818, 0.071260, 0.070358, 0.070646, 0.070202, 0.070621, 0.072538, 0.070582 | 0.070202 | 0.070646 | 0.072538 | 4.366e-07 |
| json_filter | 1600000 | clang | 0.045573, 0.045057, 0.046470, 0.045823, 0.045032, 0.046496, 0.044922, 0.045073, 0.044883 | 0.044883 | 0.045073 | 0.046496 | 3.724e-07 |
| json_filter | 1600000 | rust | 0.043983, 0.044034, 0.043787, 0.044185, 0.044150, 0.043419, 0.043806, 0.043977, 0.044380 | 0.043419 | 0.043983 | 0.044380 | 6.834e-08 |
| expr_interp | 500000 | talma | 0.005934, 0.005367, 0.005348, 0.005339, 0.005626, 0.006106, 0.005725, 0.005359, 0.005341 | 0.005339 | 0.005367 | 0.006106 | 7.642e-08 |
| expr_interp | 500000 | talma-parent | 0.006075, 0.005812, 0.005410, 0.005343, 0.005478, 0.005941, 0.006323, 0.006290, 0.005347 | 0.005343 | 0.005812 | 0.006323 | 1.417e-07 |
| expr_interp | 500000 | c0 | 0.011130, 0.010967, 0.011440, 0.011100, 0.011361, 0.011451, 0.010953, 0.011159, 0.011918 | 0.010953 | 0.011159 | 0.011918 | 8.252e-08 |
| expr_interp | 500000 | c2 | 0.006064, 0.005897, 0.005877, 0.006223, 0.006944, 0.007712, 0.007431, 0.005898, 0.005872 | 0.005872 | 0.006064 | 0.007712 | 4.745e-07 |
| expr_interp | 500000 | clang | 0.006037, 0.005898, 0.005923, 0.006559, 0.006413, 0.006351, 0.005903, 0.005891, 0.005894 | 0.005891 | 0.005923 | 0.006559 | 6.362e-08 |
| expr_interp | 500000 | rust | 0.005976, 0.006011, 0.005986, 0.006067, 0.006647, 0.006194, 0.006395, 0.007207, 0.006499 | 0.005976 | 0.006194 | 0.007207 | 1.484e-07 |
| expr_interp | 2000000 | talma | 0.020256, 0.020222, 0.020921, 0.019680, 0.019912, 0.019199, 0.020836, 0.020827, 0.019869 | 0.019199 | 0.020222 | 0.020921 | 3.095e-07 |
| expr_interp | 2000000 | talma-parent | 0.019601, 0.020032, 0.018918, 0.021050, 0.020260, 0.020891, 0.022276, 0.021184, 0.020437 | 0.018918 | 0.020437 | 0.022276 | 8.518e-07 |
| expr_interp | 2000000 | c0 | 0.041542, 0.042964, 0.041512, 0.043641, 0.043166, 0.043883, 0.041946, 0.042272, 0.042616 | 0.041512 | 0.042616 | 0.043883 | 6.688e-07 |
| expr_interp | 2000000 | c2 | 0.023721, 0.023146, 0.021809, 0.022548, 0.022364, 0.023651, 0.022260, 0.022599, 0.022049 | 0.021809 | 0.022548 | 0.023721 | 4.112e-07 |
| expr_interp | 2000000 | clang | 0.022943, 0.021745, 0.021893, 0.022615, 0.023128, 0.021662, 0.022589, 0.022549, 0.021428 | 0.021428 | 0.022549 | 0.023128 | 3.314e-07 |
| expr_interp | 2000000 | rust | 0.024141, 0.022586, 0.022160, 0.023075, 0.022330, 0.023185, 0.022457, 0.021514, 0.022850 | 0.021514 | 0.022586 | 0.024141 | 4.869e-07 |
| expr_interp | 8000000 | talma | 0.080019, 0.082307, 0.080162, 0.081540, 0.081912, 0.081734, 0.080639, 0.080681, 0.080031 | 0.080019 | 0.080681 | 0.082307 | 6.895e-07 |
| expr_interp | 8000000 | talma-parent | 0.080581, 0.081658, 0.081881, 0.081016, 0.080313, 0.080241, 0.081628, 0.081671, 0.078634 | 0.078634 | 0.081016 | 0.081881 | 9.628e-07 |
| expr_interp | 8000000 | c0 | 0.167052, 0.167432, 0.167385, 0.167917, 0.167871, 0.167346, 0.168276, 0.166550, 0.167621 | 0.166550 | 0.167432 | 0.168276 | 2.303e-07 |
| expr_interp | 8000000 | c2 | 0.092206, 0.090164, 0.090607, 0.091415, 0.088777, 0.089906, 0.090018, 0.089964, 0.092216 | 0.088777 | 0.090164 | 0.092216 | 1.177e-06 |
| expr_interp | 8000000 | clang | 0.091016, 0.089347, 0.092109, 0.090798, 0.090039, 0.090425, 0.089771, 0.091544, 0.090990 | 0.089347 | 0.090798 | 0.092109 | 6.766e-07 |
| expr_interp | 8000000 | rust | 0.092774, 0.093941, 0.091169, 0.091390, 0.090458, 0.090302, 0.091456, 0.092118, 0.092151 | 0.090302 | 0.091456 | 0.093941 | 1.163e-06 |
| sort_map | 200000 | talma | 0.008687, 0.008088, 0.008825, 0.009251, 0.008214, 0.008515, 0.008208, 0.008552, 0.009043 | 0.008088 | 0.008552 | 0.009251 | 1.392e-07 |
| sort_map | 200000 | talma-parent | 0.008107, 0.008160, 0.008854, 0.008295, 0.008309, 0.008071, 0.009296, 0.008018, 0.008030 | 0.008018 | 0.008160 | 0.009296 | 1.710e-07 |
| sort_map | 200000 | c0 | 0.020681, 0.020710, 0.020573, 0.020520, 0.020512, 0.020754, 0.020727, 0.020064, 0.020652 | 0.020064 | 0.020652 | 0.020754 | 3.985e-08 |
| sort_map | 200000 | c2 | 0.014092, 0.013389, 0.013399, 0.013808, 0.013446, 0.013567, 0.013658, 0.013635, 0.013688 | 0.013389 | 0.013635 | 0.014092 | 4.428e-08 |
| sort_map | 200000 | clang | 0.012665, 0.012544, 0.012246, 0.012370, 0.012691, 0.012647, 0.012472, 0.012457, 0.012660 | 0.012246 | 0.012544 | 0.012691 | 2.109e-08 |
| sort_map | 200000 | rust | 0.007260, 0.007195, 0.007855, 0.007405, 0.007306, 0.007203, 0.007181, 0.007498, 0.007757 | 0.007181 | 0.007306 | 0.007855 | 5.566e-08 |
| sort_map | 800000 | talma | 0.038216, 0.038657, 0.037466, 0.037324, 0.037709, 0.038468, 0.038543, 0.035308, 0.035022 | 0.035022 | 0.037709 | 0.038657 | 1.648e-06 |
| sort_map | 800000 | talma-parent | 0.037542, 0.037324, 0.037819, 0.035129, 0.036000, 0.038407, 0.034851, 0.034761, 0.035977 | 0.034761 | 0.036000 | 0.038407 | 1.693e-06 |
| sort_map | 800000 | c0 | 0.086674, 0.086771, 0.089208, 0.089052, 0.086764, 0.086216, 0.087140, 0.089246, 0.089900 | 0.086216 | 0.087140 | 0.089900 | 1.814e-06 |
| sort_map | 800000 | c2 | 0.055949, 0.056410, 0.057868, 0.057431, 0.057799, 0.056124, 0.056915, 0.056128, 0.055144 | 0.055144 | 0.056410 | 0.057868 | 7.610e-07 |
| sort_map | 800000 | clang | 0.053210, 0.054188, 0.053621, 0.053612, 0.053284, 0.053739, 0.053280, 0.052135, 0.053331 | 0.052135 | 0.053331 | 0.054188 | 2.771e-07 |
| sort_map | 800000 | rust | 0.032170, 0.031010, 0.033552, 0.031438, 0.033268, 0.032884, 0.032151, 0.033072, 0.032490 | 0.031010 | 0.032490 | 0.033552 | 6.362e-07 |
| sort_map | 3200000 | talma | 0.193984, 0.187637, 0.193395, 0.189923, 0.173916, 0.174020, 0.174712, 0.173173, 0.174176 | 0.173173 | 0.174712 | 0.193984 | 7.647e-05 |
| sort_map | 3200000 | talma-parent | 0.191918, 0.173891, 0.173371, 0.174354, 0.194913, 0.174436, 0.174055, 0.174268, 0.175081 | 0.173371 | 0.174354 | 0.194913 | 6.445e-05 |
| sort_map | 3200000 | c0 | 0.395785, 0.404674, 0.394298, 0.393967, 0.405068, 0.393547, 0.398861, 0.406359, 0.394288 | 0.393547 | 0.395785 | 0.406359 | 2.567e-05 |
| sort_map | 3200000 | c2 | 0.253410, 0.254644, 0.256949, 0.250863, 0.254029, 0.254334, 0.259327, 0.257080, 0.255870 | 0.250863 | 0.254644 | 0.259327 | 5.390e-06 |
| sort_map | 3200000 | clang | 0.244094, 0.245490, 0.233973, 0.233858, 0.235227, 0.236189, 0.233758, 0.234773, 0.246097 | 0.233758 | 0.235227 | 0.246097 | 2.570e-05 |
| sort_map | 3200000 | rust | 0.159182, 0.157632, 0.158051, 0.162513, 0.169048, 0.167847, 0.169281, 0.167886, 0.162815 | 0.157632 | 0.162815 | 0.169281 | 2.063e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007107 | 0.006922 | -0.000185 | -2.60% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024829 | 0.024944 | 0.000115 | +0.46% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.099365 | 0.098640 | -0.000725 | -0.73% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001637 | 0.001619 | -0.000018 | -1.10% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003246 | 0.003258 | 0.000012 | +0.37% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009913 | 0.010221 | 0.000308 | +3.11% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003973 | 0.003932 | -0.000041 | -1.03% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013101 | 0.013220 | 0.000119 | +0.91% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051194 | 0.050797 | -0.000397 | -0.78% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005812 | 0.005367 | -0.000445 | -7.66% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020437 | 0.020222 | -0.000215 | -1.05% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081016 | 0.080681 | -0.000335 | -0.41% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008160 | 0.008552 | 0.000392 | +4.80% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.036000 | 0.037709 | 0.001709 | +4.75% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.174354 | 0.174712 | 0.000358 | +0.21% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.60x; 64000000->256000000: 3.95x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.01x; 4096->16384: 3.14x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.36x; 400000->1600000: 3.84x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.77x; 2000000->8000000: 3.99x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.41x; 800000->3200000: 4.63x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251444 | 251504 | 251760 | 251764 | 251768 | 252304 |
| dir_walk | 16384 | 21212 | 21212 | 21212 | 21212 | 21212 | 21220 |
| json_filter | 1600000 | 107296 | 107300 | 107556 | 107556 | 107556 | 108168 |
| expr_interp | 8000000 | 501508 | 501508 | 501744 | 502004 | 502060 | 502372 |
| sort_map | 3200000 | 26500 | 26504 | 26760 | 26760 | 27060 | 27368 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 50792 | 50888 | 96 |
| dir_walk | 321920 | 321912 | -8 | 78288 | 78384 | 96 |
| json_filter | 28712 | 28704 | -8 | 50960 | 51048 | 88 |
| expr_interp | 23576 | 23568 | -8 | 46416 | 46520 | 104 |
| sort_map | 23592 | 23584 | -8 | 46688 | 46784 | 96 |

## Safe peers

Separate production safe-peer profile for the same five workloads and deterministic inputs: safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic Rust using `Vec`, slices, iterators, and standard collections with `#![forbid(unsafe_code)]`. C peers are unchanged and shared with the raw profile. The raw profile remains the compiler diagnostic; the safe profile is the product target.

## Safe peer conditions

| item | value |
|---|---|
| collections root | `collections/lib` |
| collections tree sha256 | `096013b97b06d9bd439fd47c3f3c5d972172c2c086d7ea41f095b0b6a3b8b092` |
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
| json_filter | talma-safe | `benchmarks/workloads/json_filter/safe/json_filter.talma` | `7cc56f83f4f9a081ebbd1ade070796fef8530dd20b11365d21e531eee8670a97` |
| json_filter | rust-safe | `benchmarks/workloads/json_filter/safe/json_filter.rs` | `5d7532dfb88edd2e39e3ebdf30565bfb5d6ba989ed02cea2b1319337adc16d8d` |
| json_filter | c-shared | `benchmarks/workloads/json_filter/json_filter.c` | `eb935560503fe948a259214abd2e327c408fa60fdac69efcf13799f2fdcbaa07` |
| expr_interp | talma-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.talma` | `4890a73bb4f767b09cf78006cbff9fcf86d7a6e43b1a611c115af21ab21cc2ec` |
| expr_interp | rust-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.rs` | `2b6749a50821309abeaa55d619d75e84ee7f5ee14da6f6afd2c7c5baa8cdb187` |
| expr_interp | c-shared | `benchmarks/workloads/expr_interp/expr_interp.c` | `14708439d23245dec00b1bae7433e8787000775cc38757edf3441c76d9500669` |
| sort_map | talma-safe | `benchmarks/workloads/sort_map/safe/sort_map.talma` | `662188df8e811bac8781f9ba4d33bb64dc214cb445c213afc54eabbdd7cd62cc` |
| sort_map | rust-safe | `benchmarks/workloads/sort_map/safe/sort_map.rs` | `f0642c9ada6a25eb3ccbfd01081f9c87404451b2b633e256d393e1d3804bccff` |
| sort_map | c-shared | `benchmarks/workloads/sort_map/sort_map.c` | `8bb010d47dae978ea1b6a2733141045b084c1895afe7b8c586e38c9ded83a442` |

The parent tree contains all ten safe Talma and safe Rust sources, and 5 of those sources changed in this tier. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.354446 | 0.086736 | 0.091520 | 0.066327 | 3.87x | 5.34x | 4.09x | 3.59x | 1.26x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010519 | 0.011352 | 0.009787 | 0.010067 | 1.07x | 1.04x | 0.93x | 1.03x | 0.99x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.353842 | 0.054366 | 0.070646 | 0.045073 | 5.01x | 7.85x | 6.51x | 6.97x | 1.24x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.362560 | 0.098298 | 0.090164 | 0.090798 | 4.02x | 3.99x | 3.69x | 4.49x | 1.07x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.824329 | 0.264049 | 0.254644 | 0.235227 | 3.24x | 3.50x | 3.12x | 4.72x | 1.62x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.023703 | 0.024068 | 0.024276 | 3.751e-08 | 0.005917 | 0.006069 | 0.008676 | 7.240e-07 | 3.64x | 4.95x | 3.97x | 3.48x | 1.18x |
| 64000000 | 0.088378 | 0.089710 | 0.090645 | 5.023e-07 | 0.021024 | 0.022188 | 0.025434 | 1.556e-06 | 3.75x | 5.36x | 4.04x | 3.60x | 1.27x |
| 256000000 | 0.351253 | 0.354446 | 0.355672 | 1.696e-06 | 0.082842 | 0.086736 | 0.097348 | 2.593e-05 | 3.87x | 5.34x | 4.09x | 3.59x | 1.26x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001601 | 0.001645 | 0.001767 | 2.925e-09 | 0.001748 | 0.001773 | 0.001873 | 1.368e-09 | 1.04x | 1.04x | 0.93x | 1.02x | 1.00x |
| 4096 | 0.003412 | 0.003498 | 0.003523 | 1.683e-09 | 0.003630 | 0.003672 | 0.003824 | 2.968e-09 | 1.09x | 1.07x | 0.95x | 1.07x | 1.00x |
| 16384 | 0.010422 | 0.010519 | 0.011177 | 5.091e-08 | 0.010993 | 0.011352 | 0.011744 | 3.824e-08 | 1.07x | 1.04x | 0.93x | 1.03x | 0.99x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.022897 | 0.023322 | 0.023620 | 5.937e-08 | 0.004125 | 0.004247 | 0.004749 | 5.254e-08 | 4.55x | 6.63x | 5.49x | 5.93x | 1.21x |
| 400000 | 0.088288 | 0.089626 | 0.091207 | 8.263e-07 | 0.013751 | 0.014268 | 0.014660 | 9.504e-08 | 4.92x | 7.58x | 6.28x | 6.78x | 1.24x |
| 1600000 | 0.349745 | 0.353842 | 0.355035 | 3.552e-06 | 0.053329 | 0.054366 | 0.055227 | 2.943e-07 | 5.01x | 7.85x | 6.51x | 6.97x | 1.24x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.023315 | 0.023986 | 0.025382 | 3.262e-07 | 0.006530 | 0.006789 | 0.007238 | 7.117e-08 | 3.96x | 4.05x | 3.53x | 4.47x | 1.10x |
| 2000000 | 0.091149 | 0.091466 | 0.092323 | 1.911e-07 | 0.023652 | 0.024373 | 0.026101 | 8.682e-07 | 4.06x | 4.06x | 3.75x | 4.52x | 1.08x |
| 8000000 | 0.361970 | 0.362560 | 0.363330 | 1.612e-07 | 0.095980 | 0.098298 | 0.099123 | 8.461e-07 | 4.02x | 3.99x | 3.69x | 4.49x | 1.07x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.040527 | 0.040911 | 0.042329 | 4.967e-07 | 0.013306 | 0.013490 | 0.014027 | 5.456e-08 | 3.00x | 3.26x | 3.03x | 4.78x | 1.85x |
| 800000 | 0.177783 | 0.181612 | 0.185444 | 6.869e-06 | 0.055560 | 0.055903 | 0.057872 | 7.286e-07 | 3.22x | 3.41x | 3.25x | 4.82x | 1.72x |
| 3200000 | 0.807408 | 0.824329 | 0.856848 | 2.655e-04 | 0.261910 | 0.264049 | 0.267929 | 3.087e-06 | 3.24x | 3.50x | 3.12x | 4.72x | 1.62x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.024068, 0.023946, 0.024276, 0.023933, 0.023703, 0.024217, 0.023800, 0.024246, 0.024166 | 0.023703 | 0.024068 | 0.024276 | 3.751e-08 |
| literal_search | 16000000 | rust-safe | 0.006069, 0.006029, 0.007159, 0.008676, 0.005917, 0.006043, 0.006013, 0.006170, 0.006734 | 0.005917 | 0.006069 | 0.008676 | 7.240e-07 |
| literal_search | 64000000 | talma-safe | 0.089710, 0.089614, 0.089942, 0.090002, 0.088378, 0.088976, 0.088463, 0.090645, 0.089811 | 0.088378 | 0.089710 | 0.090645 | 5.023e-07 |
| literal_search | 64000000 | rust-safe | 0.021024, 0.021220, 0.022188, 0.022292, 0.022550, 0.022181, 0.021492, 0.023152, 0.025434 | 0.021024 | 0.022188 | 0.025434 | 1.556e-06 |
| literal_search | 256000000 | talma-safe | 0.354428, 0.352876, 0.354446, 0.351253, 0.354708, 0.355672, 0.352998, 0.355026, 0.354854 | 0.351253 | 0.354446 | 0.355672 | 1.696e-06 |
| literal_search | 256000000 | rust-safe | 0.084850, 0.082842, 0.088429, 0.097348, 0.084695, 0.086736, 0.083036, 0.092535, 0.095286 | 0.082842 | 0.086736 | 0.097348 | 2.593e-05 |
| dir_walk | 1024 | talma-safe | 0.001767, 0.001743, 0.001728, 0.001695, 0.001635, 0.001644, 0.001641, 0.001645, 0.001601 | 0.001601 | 0.001645 | 0.001767 | 2.925e-09 |
| dir_walk | 1024 | rust-safe | 0.001765, 0.001755, 0.001815, 0.001773, 0.001759, 0.001797, 0.001748, 0.001873, 0.001792 | 0.001748 | 0.001773 | 0.001873 | 1.368e-09 |
| dir_walk | 4096 | talma-safe | 0.003512, 0.003511, 0.003412, 0.003522, 0.003419, 0.003523, 0.003498, 0.003474, 0.003451 | 0.003412 | 0.003498 | 0.003523 | 1.683e-09 |
| dir_walk | 4096 | rust-safe | 0.003670, 0.003630, 0.003824, 0.003672, 0.003679, 0.003674, 0.003698, 0.003656, 0.003631 | 0.003630 | 0.003672 | 0.003824 | 2.968e-09 |
| dir_walk | 16384 | talma-safe | 0.010671, 0.010726, 0.010463, 0.010422, 0.010812, 0.010519, 0.010492, 0.011177, 0.010511 | 0.010422 | 0.010519 | 0.011177 | 5.091e-08 |
| dir_walk | 16384 | rust-safe | 0.011309, 0.010993, 0.011554, 0.011407, 0.011744, 0.011350, 0.011352, 0.011356, 0.011220 | 0.010993 | 0.011352 | 0.011744 | 3.824e-08 |
| json_filter | 100000 | talma-safe | 0.023480, 0.023412, 0.023322, 0.023041, 0.022897, 0.023001, 0.023181, 0.023541, 0.023620 | 0.022897 | 0.023322 | 0.023620 | 5.937e-08 |
| json_filter | 100000 | rust-safe | 0.004143, 0.004170, 0.004524, 0.004247, 0.004136, 0.004125, 0.004657, 0.004254, 0.004749 | 0.004125 | 0.004247 | 0.004749 | 5.254e-08 |
| json_filter | 400000 | talma-safe | 0.088288, 0.090823, 0.088872, 0.089100, 0.090613, 0.089850, 0.089499, 0.091207, 0.089626 | 0.088288 | 0.089626 | 0.091207 | 8.263e-07 |
| json_filter | 400000 | rust-safe | 0.014191, 0.013757, 0.014183, 0.013751, 0.014660, 0.014636, 0.014357, 0.014413, 0.014268 | 0.013751 | 0.014268 | 0.014660 | 9.504e-08 |
| json_filter | 1600000 | talma-safe | 0.349745, 0.354607, 0.354728, 0.353842, 0.350831, 0.355035, 0.351967, 0.351524, 0.354732 | 0.349745 | 0.353842 | 0.355035 | 3.552e-06 |
| json_filter | 1600000 | rust-safe | 0.053876, 0.054419, 0.055011, 0.053329, 0.054366, 0.054081, 0.055227, 0.054141, 0.054586 | 0.053329 | 0.054366 | 0.055227 | 2.943e-07 |
| expr_interp | 500000 | talma-safe | 0.023673, 0.023601, 0.023315, 0.024000, 0.025382, 0.023986, 0.023708, 0.024290, 0.024364 | 0.023315 | 0.023986 | 0.025382 | 3.262e-07 |
| expr_interp | 500000 | rust-safe | 0.006530, 0.007147, 0.006718, 0.006548, 0.007238, 0.007040, 0.007079, 0.006536, 0.006789 | 0.006530 | 0.006789 | 0.007238 | 7.117e-08 |
| expr_interp | 2000000 | talma-safe | 0.091330, 0.091161, 0.092072, 0.091287, 0.091149, 0.092323, 0.091991, 0.092113, 0.091466 | 0.091149 | 0.091466 | 0.092323 | 1.911e-07 |
| expr_interp | 2000000 | rust-safe | 0.023686, 0.025637, 0.023930, 0.025959, 0.024157, 0.023652, 0.025236, 0.024373, 0.026101 | 0.023652 | 0.024373 | 0.026101 | 8.682e-07 |
| expr_interp | 8000000 | talma-safe | 0.362653, 0.362738, 0.361983, 0.362560, 0.362878, 0.361970, 0.362473, 0.362391, 0.363330 | 0.361970 | 0.362560 | 0.363330 | 1.612e-07 |
| expr_interp | 8000000 | rust-safe | 0.098298, 0.098531, 0.097843, 0.097759, 0.099123, 0.095980, 0.099059, 0.097230, 0.098329 | 0.095980 | 0.098298 | 0.099123 | 8.461e-07 |
| sort_map | 200000 | talma-safe | 0.040744, 0.040527, 0.040654, 0.041923, 0.041978, 0.042329, 0.040667, 0.040911, 0.042131 | 0.040527 | 0.040911 | 0.042329 | 4.967e-07 |
| sort_map | 200000 | rust-safe | 0.013455, 0.013306, 0.014027, 0.013884, 0.013669, 0.013583, 0.013336, 0.013398, 0.013490 | 0.013306 | 0.013490 | 0.014027 | 5.456e-08 |
| sort_map | 800000 | talma-safe | 0.183954, 0.185090, 0.185444, 0.181612, 0.180432, 0.178640, 0.183627, 0.177783, 0.180462 | 0.177783 | 0.181612 | 0.185444 | 6.869e-06 |
| sort_map | 800000 | rust-safe | 0.055560, 0.055670, 0.057872, 0.057860, 0.055729, 0.055903, 0.056234, 0.056156, 0.055851 | 0.055560 | 0.055903 | 0.057872 | 7.286e-07 |
| sort_map | 3200000 | talma-safe | 0.848678, 0.830776, 0.824329, 0.829423, 0.856848, 0.812274, 0.807408, 0.813432, 0.812040 | 0.807408 | 0.824329 | 0.856848 | 2.655e-04 |
| sort_map | 3200000 | rust-safe | 0.266473, 0.264049, 0.264332, 0.262763, 0.263877, 0.267929, 0.261910, 0.265042, 0.263245 | 0.261910 | 0.264049 | 0.267929 | 3.087e-06 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 265620 | 252360 | 251760 | 251764 | 251768 | 251444 | 252304 |
| dir_walk | 16384 | 21220 | 21220 | 21212 | 21212 | 21212 | 21212 | 21220 |
| json_filter | 1600000 | 107296 | 108160 | 107556 | 107556 | 107556 | 107296 | 108168 |
| expr_interp | 8000000 | 501516 | 502372 | 501744 | 502004 | 502060 | 501508 | 502372 |
| sort_map | 3200000 | 26508 | 27064 | 26760 | 26760 | 27060 | 26500 | 27368 |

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
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.098640 | 0.091520 | 0.066327 | 0.068583 (raw Rust) | 1.08x | 1.49x | 1.44x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.010221 | 0.009787 | 0.010067 | 0.011416 (raw Rust) | 1.04x | 1.02x | 0.90x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.050797 | 0.070646 | 0.045073 | 0.043983 (raw Rust) | 0.72x | 1.13x | 1.15x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.080681 | 0.090164 | 0.090798 | 0.091456 (raw Rust) | 0.89x | 0.89x | 0.88x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.174712 | 0.254644 | 0.235227 | 0.162815 (raw Rust) | 0.69x | 0.74x | 1.07x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.354446 | 0.091520 | 0.066327 | 0.086736 (safe Rust) | 3.87x | 5.34x | 4.09x | Safe Talma/raw Talma 3.59x; Safe Rust/raw Rust 1.26x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.010519 | 0.009787 | 0.010067 | 0.011352 (safe Rust) | 1.07x | 1.04x | 0.93x | Safe Talma/raw Talma 1.03x; Safe Rust/raw Rust 0.99x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.353842 | 0.070646 | 0.045073 | 0.054366 (safe Rust) | 5.01x | 7.85x | 6.51x | Safe Talma/raw Talma 6.97x; Safe Rust/raw Rust 1.24x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.362560 | 0.090164 | 0.090798 | 0.098298 (safe Rust) | 4.02x | 3.99x | 3.69x | Safe Talma/raw Talma 4.49x; Safe Rust/raw Rust 1.07x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.824329 | 0.254644 | 0.235227 | 0.264049 (safe Rust) | 3.24x | 3.50x | 3.12x | Safe Talma/raw Talma 4.72x; Safe Rust/raw Rust 1.62x |


## Workload Callgrind preflight

Tier `borrow-rc-mutators` preflight at the smallest workload sizes with parent `tier/assembler-inline-multi` and the child working tree. Parent materialized at `/tmp/talma-borrow-rc-parent-UkXGNm` from `git archive tier/assembler-inline-multi current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-borrow-rc-parent-UkXGNm`; parent assembler built with `CARGO_TARGET_DIR=/tmp/talma-borrow-rc-parent-UkXGNm/assembler/target cargo build --release --locked --manifest-path /tmp/talma-borrow-rc-parent-UkXGNm/assembler/Cargo.toml`; child assembler built with `cargo build --release --locked --manifest-path assembler/Cargo.toml`. Both assembler sources and `current/frozen.clif` are byte-identical to the parent; the compiler source and seed are unchanged.

Compilers were built with `/tmp/talma-borrow-rc-preflight-iqQWL8/child_compiler` from `current/frozen.clif` and `/tmp/talma-borrow-rc-preflight-iqQWL8/parent_compiler` from `/tmp/talma-borrow-rc-parent-UkXGNm/current/frozen.clif` using the 4 GB vmem (`ulimit -v 3906250`) and 60 s wall compile caps. Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled with `<side-assembler>` and linked with `cc`. Parent used `/tmp/talma-borrow-rc-parent-UkXGNm/stdlib/lib`, `/tmp/talma-borrow-rc-parent-UkXGNm/collections/lib`, and `/tmp/talma-borrow-rc-parent-UkXGNm/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/talma-borrow-rc-preflight-iqQWL8/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/talma-borrow-rc-preflight-iqQWL8/norm/workload` one side at a time. Each row ran twice with `( ulimit -v 31250000; timeout 120 valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/talma-borrow-rc-preflight-iqQWL8/norm/workload <args> )`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/talma-borrow-rc-preflight-iqQWL8/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes (`ulimit -v 31250000` KiB), 120 s wall cap, no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 198463916 | 198463916 | 198463916 | 198463916 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 504838903 | 504838903 | 502906813 | 502906813 | -1932090 | -0.3827% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 827407 | 827407 | 827407 | 827407 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1979893 | 1979893 | 1629240 | 1629240 | -350653 | -17.7107% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69659473 | 69659473 | 69659473 | 69659473 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 1873072390 | 1873072390 | 813885618 | 813885618 | -1059186772 | -56.5481% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127647185 | 127647185 | 127647185 | 127647185 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 1834657495 | 1834657495 | 435154828 | 435154828 | -1399502667 | -76.2814% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63530820 | 63530820 | 63530820 | 63530820 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 1522035263 | 1522035263 | 1489631369 | 1489631369 | -32403894 | -2.1290% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |


## RC symbol breakdown (safe json_filter 100000)

Parent total `1,873,072,390` `Ir`; child total `813,885,618` `Ir`. Self `Ir` and share come from `callgrind_annotate --threshold=100 --inclusive=no` on the same normalized-pathname parent and child runs above. The `talmaRcGuard` and `talmaDecRc` rows are absent (recorded as 0) because assembler inlining merges or renames those symbol rows; the drop symbols retain the inlined decrement and guard cost. Expected mechanism: per-call `talmaIncRc`/`talmaRcGuard` at the new `bufPutByte`/`arrPut` call sites drop while escaping and drop paths remain. The advisor expected safe `json_filter` `Ir` near `-48%` and RC share near `8%`; the measured child is `813,885,618` `Ir` (`-1,059,186,772`, `-56.5481%` from the immediate parent) and the recorded RC symbol sum share is `22.12%` (parent `60.05%`). The remaining child RC rows are outside `putB`/`putA`: the emitted child `putB` and `putA` functions call only `bufPutByte` and `arrPut`, while other unchanged safe-workload call sites still emit `talmaIncRc` and drops. No timing threshold is added.

| symbol | parent self Ir | parent share | child self Ir | child share |
|---|---:|---:|---:|---:|
| `talmaIncRc` | 390517975 | 20.85% | 62500175 | 7.68% |
| `talmaRcGuard` | 0 | 0.00% | 0 | 0.00% |
| `talmaDecRc` | 0 | 0.00% | 0 | 0.00% |
| `talmaDropT$$std_2fbuffer$$Buffer` | 727763190 | 38.85% | 112800714 | 13.86% |
| `talmaDropT$$std_2farray$$Array` | 6411143 | 0.34% | 4700155 | 0.58% |
| `D$$json_5ffilter$$putB` | 287854776 | 15.37% | 39252924 | 4.82% |
| `D$$std_2fbuffer$$bufPutByte` | 0 | 0.00% | 150469542 | 18.49% |
| `D$$json_5ffilter$$putA` | 673474 | 0.04% | 109212 | 0.01% |
| `D$$std_2farray$$arrPut` | 0 | 0.00% | 291232 | 0.04% |
| RC symbol sum (`talmaIncRc` + `talmaRcGuard` + `talmaDecRc` + `Buffer` drop + `Array` drop) | 1124692308 | 60.05% | 180001044 | 22.12% |


## Measurement provenance and instrument limits

The immediate parent is `tier/assembler-inline-multi` (commit `b0703cb62c8d8c3e9ca686a31a67eefc288ba55c`, seed `current/frozen.clif` 1,759,195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) materialized from git at the `/tmp` paths recorded in the Conditions tables. The ledger row `borrow-rc-mutators` lists the changed source files `collections/lib/std/array.talma`, `collections/lib/std/buffer.talma`, and the five `benchmarks/workloads/*/safe/*.talma` files. Compiler source, assembler source, `current/frozen.clif`, stdlib, raw workload sources, and safe Rust and C peers are byte-identical to the parent; no compiler-engine benchmark run applies and no new seed or compiler `.text` record is generated. The compiler section above remains the unchanged parent-record identity. The workload record regenerates the workloads section with parent-relative `Safe source identity`, updated safe source and collections tree hashes, the `Goal outcomes` table matching the recorded medians and derived labels, and the ten raw/safe smallest-size `Workload Callgrind preflight` rows with two-run identity and the bounded RC symbol breakdown. The historical session paragraphs below are recorded history, not current gate inputs.

Timing includes process start and cannot separate generation, parsing, scanning, transformation, user time, or system time. Peak RSS includes the loader and runtime and has no phase attribution. The interposer cannot attribute allocation sites, detect overreads, or establish leak cleanliness. Directory-walk measurements are filesystem and page-cache sensitive. The JSON, bytecode, and buffer generators are included in workload timing. Safe timings are child-only in parent mode. No performance, memory-safety, bounded-memory, ownership, or reusable-process cleanup claim is made beyond the recorded measurements and their limits.

Safe peer ownership evidence for this tier is recorded by the `borrow-rc` suite in `tests/restored.py`: `bufPutByte`/`arrPut` positive behavior, exit-136 trap and mutation arms, zero `talmaIncRc`/`talmaRcGuard` calls in the non-escaping calling functions with an alias-returning negative control, escaping/returned-handle interposer `malloc == free`, `live == 0`, Valgrind `--leak-check=full` zero errors and no definite leak, constant allocation counts across 1 and 64 mutator-loop iterations, and free-removal and double-free fire-on-fault arms. The interposer sees libc `malloc`/`free` calls and requested bytes only; it cannot attribute allocation sites or see non-libc storage. Valgrind sees executed-fixture invalid access and definite leaks, not every RC imbalance or timing.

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
