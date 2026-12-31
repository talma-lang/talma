# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1951735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.219891 s (min 0.216485 s, max 0.221400 s, population variance 2.920e-06), peak RSS 161332 KiB, interposer malloc/free/live/requested bytes 3573732/41494/3532238/126144584. Scaling medians: single-file single M=250=0.005142 s, single M=500=0.009105 s, single M=1000=0.018205 s; modules modules K=10 per=25=0.004838 s, modules K=20 per=25=0.008853 s, modules K=40 per=25=0.018354 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.219891 |
| self-compile peak RSS (KiB) | 161332 |
| self-compile malloc count | 3573732 |
| self-compile free count | 41494 |
| self-compile live count | 3532238 |
| self-compile requested bytes | 126144584 |
| single M=250 median (s) | 0.005142 |
| single M=500 median (s) | 0.009105 |
| single M=1000 median (s) | 0.018205 |
| modules K=10 per=25 median (s) | 0.004838 |
| modules K=20 per=25 median (s) | 0.008853 |
| modules K=40 per=25 median (s) | 0.018354 |
| seed | `current/frozen.clif` (1951735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`) |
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
| seed size | 1951735 bytes |
| seed sha256 | `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.23 1.65 2.19 2/1953 89 |
| cpu frequency | 5514.929 MHz |
| empty-process floor | 0.000912 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/mdp/parent/current/frozen.clif` |
| parent source | /tmp/mdp/parent/current/src/compiler.talma |
| parent lib | /tmp/mdp/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-79pqvp8b/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3446501214 | 3435966328 | -10534886 | -0.3057% | `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836` | `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836` |
| single M=250 | 69418777 | 69077739 | -341038 | -0.4913% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 143492953 | 142838415 | -654538 | -0.4561% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 304769154 | 303487616 | -1281538 | -0.4205% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 62313869 | 61965145 | -348724 | -0.5596% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 131486000 | 130815796 | -670204 | -0.5097% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 280043713 | 278730549 | -1313164 | -0.4689% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.216485 | 0.219891 | 0.221400 | 2.920e-06 | 1951735 | `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 161332 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3573732 free=41494 live=3532238 requested_bytes=126144584`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 161332 |
| malloc count | 3573732 |
| free count | 41494 |
| live count | 3532238 |
| requested bytes | 126144584 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004955 | 0.005142 | 0.005373 | 2.279e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008989 | 0.009105 | 0.009599 | 3.726e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.77x |
| single M=1000 | 1000 | 0.017414 | 0.018205 | 0.018654 | 2.359e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.00x |

Step median ratios: single M=250->single M=500: 1.77x; single M=500->single M=1000: 2.00x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004801 | 0.004838 | 0.005129 | 1.036e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008676 | 0.008853 | 0.009650 | 7.954e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.83x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017661 | 0.018354 | 0.018647 | 1.035e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.07x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.83x; modules K=20 per=25->modules K=40 per=25: 2.07x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1951735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`).
Controlled-input self-compile: parent compiler built from `/tmp/mdp/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000953, 0.000957, 0.000930, 0.000918, 0.000917, 0.000916, 0.000917, 0.000912, 0.000916 | 0.000912 | 0.000917 | 0.000957 | 2.586e-10 |
| self-compile | child | 0.221400, 0.219425, 0.216597, 0.220493, 0.218960, 0.220998, 0.216485, 0.219891, 0.220727 | 0.216485 | 0.219891 | 0.221400 | 2.920e-06 |
| self-compile | parent | 0.218204, 0.219644, 0.218560, 0.219951, 0.224293, 0.220783, 0.216792, 0.221984, 0.216796 | 0.216792 | 0.219644 | 0.224293 | 5.330e-06 |
| controlled-input self-compile | child | 0.221400, 0.219425, 0.216597, 0.220493, 0.218960, 0.220998, 0.216485, 0.219891, 0.220727 | 0.216485 | 0.219891 | 0.221400 | 2.920e-06 |
| controlled-input self-compile | parent | 0.220540, 0.219601, 0.219441, 0.217632, 0.222339, 0.220401, 0.219691, 0.218622, 0.220344 | 0.217632 | 0.219691 | 0.222339 | 1.545e-06 |
| single M=250 | child | 0.005153, 0.005350, 0.005107, 0.004963, 0.005142, 0.005373, 0.004955, 0.004987, 0.005269 | 0.004955 | 0.005142 | 0.005373 | 2.279e-08 |
| single M=250 | parent | 0.004981, 0.005354, 0.005324, 0.005206, 0.005146, 0.005170, 0.004962, 0.004976, 0.004921 | 0.004921 | 0.005146 | 0.005354 | 2.349e-08 |
| single M=500 | child | 0.009010, 0.009032, 0.009322, 0.009105, 0.009281, 0.009599, 0.008989, 0.009358, 0.009091 | 0.008989 | 0.009105 | 0.009599 | 3.726e-08 |
| single M=500 | parent | 0.008991, 0.009062, 0.009600, 0.009130, 0.008967, 0.009077, 0.009599, 0.009711, 0.009442 | 0.008967 | 0.009130 | 0.009711 | 7.872e-08 |
| single M=1000 | child | 0.017540, 0.017483, 0.017414, 0.018577, 0.018205, 0.017830, 0.018654, 0.018370, 0.018621 | 0.017414 | 0.018205 | 0.018654 | 2.359e-07 |
| single M=1000 | parent | 0.018721, 0.018496, 0.017906, 0.017951, 0.018471, 0.019189, 0.019116, 0.018533, 0.017923 | 0.017906 | 0.018496 | 0.019189 | 2.098e-07 |
| modules K=10 per=25 | child | 0.004936, 0.004813, 0.004801, 0.004803, 0.004952, 0.005129, 0.004862, 0.004838, 0.004815 | 0.004801 | 0.004838 | 0.005129 | 1.036e-08 |
| modules K=10 per=25 | parent | 0.004775, 0.005335, 0.004769, 0.004781, 0.004796, 0.004786, 0.004944, 0.004830, 0.004796 | 0.004769 | 0.004796 | 0.005335 | 2.982e-08 |
| modules K=20 per=25 | child | 0.008811, 0.008805, 0.008676, 0.008944, 0.009650, 0.009175, 0.008853, 0.008792, 0.009137 | 0.008676 | 0.008853 | 0.009650 | 7.954e-08 |
| modules K=20 per=25 | parent | 0.009222, 0.009078, 0.009189, 0.009151, 0.009110, 0.009577, 0.009129, 0.008806, 0.009348 | 0.008806 | 0.009151 | 0.009577 | 3.848e-08 |
| modules K=40 per=25 | child | 0.017661, 0.018481, 0.017981, 0.017800, 0.018515, 0.018354, 0.018647, 0.018327, 0.018365 | 0.017661 | 0.018354 | 0.018647 | 1.035e-07 |
| modules K=40 per=25 | parent | 0.017920, 0.018544, 0.017933, 0.017745, 0.018329, 0.018352, 0.018459, 0.018002, 0.018512 | 0.017745 | 0.018329 | 0.018544 | 7.982e-08 |

## Parent-versus-child delta

Parent seed `/tmp/mdp/parent/current/frozen.clif` (1948549 bytes, sha256 `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab`), parent source `/tmp/mdp/parent/current/src/compiler.talma`, parent lib `/tmp/mdp/parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.219644 | 0.219891 | 0.000247 | +0.11% |
| controlled-input self-compile median wall time (s) | 0.219691 | 0.219891 | 0.000200 | +0.09% |
| self-compile peak RSS (KiB) | 161676 | 161332 | -344 | -0.21% |
| own-source compiler source bytes | 943251 | 946927 | 3676 | +0.39% |
| own-source CLIF bytes | 1948549 | 1951735 | 3186 | +0.16% |
| compiler .text bytes | 414247 | 414631 | 384 | +0.09% |
| self-compile malloc | 3564132 | 3573732 | 9600 | +0.27% |
| self-compile free | 41462 | 41494 | 32 | +0.08% |
| self-compile live | 3522670 | 3532238 | 9568 | +0.27% |
| self-compile requested_bytes | 125555200 | 126144584 | 589384 | +0.47% |
| single M=250 median (s) | 0.005146 | 0.005142 | -0.000004 | -0.08% |
| single M=500 median (s) | 0.009130 | 0.009105 | -0.000025 | -0.27% |
| single M=1000 median (s) | 0.018496 | 0.018205 | -0.000291 | -1.57% |
| modules K=10 per=25 median (s) | 0.004796 | 0.004838 | 0.000042 | +0.88% |
| modules K=20 per=25 median (s) | 0.009151 | 0.008853 | -0.000298 | -3.26% |
| modules K=40 per=25 median (s) | 0.018329 | 0.018354 | 0.000025 | +0.14% |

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
| literal_search | 256000000 (buffer bytes) | 0.098713 | 0.223518 | 0.091257 | 0.065696 | 0.069161 | 0.44x | 1.08x | 1.50x | 1.43x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.009828 | 0.009573 | 0.009719 | 0.009792 | 0.011233 | 1.03x | 1.01x | 1.00x | 0.87x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050749 | 0.241927 | 0.070002 | 0.044619 | 0.043663 | 0.21x | 0.72x | 1.14x | 1.16x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.081490 | 0.166807 | 0.089864 | 0.090605 | 0.091067 | 0.49x | 0.91x | 0.90x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.176086 | 0.395430 | 0.257753 | 0.242169 | 0.161903 | 0.45x | 0.68x | 0.73x | 1.09x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1951735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`) |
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
| host loadavg | 1.01 1.50 2.10 1/1938 646 |
| cpu frequency | 3439.764 MHz |
| instrument floor | 0.000750 s (empty C process, best of 9) |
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
| 16000000 | 0.006287 | 0.006422 | 0.006960 | 6.212e-08 | 0.014830 | 0.015068 | 0.015481 | 6.545e-08 | 0.006323 | 0.006575 | 0.007016 | 5.771e-08 | 0.004659 | 0.004872 | 0.005617 | 1.132e-07 | 0.004886 | 0.005178 | 0.005497 | 5.172e-08 | 0.43x | 0.98x | 1.32x | 1.24x |
| 64000000 | 0.023270 | 0.024656 | 0.026790 | 1.134e-06 | 0.055757 | 0.056225 | 0.057884 | 4.934e-07 | 0.023044 | 0.023934 | 0.026535 | 1.214e-06 | 0.015996 | 0.017340 | 0.019660 | 1.341e-06 | 0.016784 | 0.017857 | 0.019748 | 7.774e-07 | 0.44x | 1.03x | 1.42x | 1.38x |
| 256000000 | 0.095210 | 0.098713 | 0.101329 | 3.290e-06 | 0.220996 | 0.223518 | 0.232030 | 1.660e-05 | 0.089958 | 0.091257 | 0.097768 | 4.782e-06 | 0.064303 | 0.065696 | 0.075150 | 1.407e-05 | 0.067599 | 0.069161 | 0.077053 | 1.320e-05 | 0.44x | 1.08x | 1.50x | 1.43x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001421 | 0.001475 | 0.001777 | 1.285e-08 | 0.001332 | 0.001373 | 0.001398 | 4.017e-10 | 0.001374 | 0.001388 | 0.001439 | 4.133e-10 | 0.001376 | 0.001392 | 0.001488 | 1.283e-09 | 0.001538 | 0.001553 | 0.001649 | 9.969e-10 | 1.07x | 1.06x | 1.06x | 0.95x |
| 4096 | 0.003008 | 0.003036 | 0.003828 | 6.179e-08 | 0.003039 | 0.003145 | 0.003246 | 4.864e-09 | 0.002957 | 0.002967 | 0.003018 | 3.862e-10 | 0.002976 | 0.003000 | 0.003159 | 3.640e-09 | 0.003451 | 0.003479 | 0.003553 | 1.060e-09 | 0.97x | 1.02x | 1.01x | 0.87x |
| 16384 | 0.009671 | 0.009828 | 0.012437 | 1.167e-06 | 0.009420 | 0.009573 | 0.010188 | 4.649e-08 | 0.009602 | 0.009719 | 0.009956 | 9.350e-09 | 0.009620 | 0.009792 | 0.010304 | 3.893e-08 | 0.010892 | 0.011233 | 0.012164 | 1.286e-07 | 1.03x | 1.01x | 1.00x | 0.87x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003669 | 0.003794 | 0.004117 | 1.999e-08 | 0.015701 | 0.015835 | 0.016114 | 2.627e-08 | 0.004857 | 0.004886 | 0.005215 | 1.217e-08 | 0.003280 | 0.003315 | 0.003461 | 3.906e-09 | 0.003264 | 0.003298 | 0.003760 | 2.965e-08 | 0.24x | 0.78x | 1.14x | 1.15x |
| 400000 | 0.012784 | 0.012977 | 0.013561 | 6.372e-08 | 0.059909 | 0.060279 | 0.060957 | 1.093e-07 | 0.017723 | 0.018192 | 0.018922 | 1.766e-07 | 0.011126 | 0.011431 | 0.011873 | 5.766e-08 | 0.011168 | 0.011467 | 0.011937 | 8.191e-08 | 0.22x | 0.71x | 1.14x | 1.13x |
| 1600000 | 0.050396 | 0.050749 | 0.052418 | 3.542e-07 | 0.240469 | 0.241927 | 0.244683 | 1.590e-06 | 0.069648 | 0.070002 | 0.071325 | 3.717e-07 | 0.043561 | 0.044619 | 0.046051 | 4.700e-07 | 0.042909 | 0.043663 | 0.045175 | 4.398e-07 | 0.21x | 0.72x | 1.14x | 1.16x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005176 | 0.005460 | 0.006562 | 2.535e-07 | 0.010771 | 0.011121 | 0.012248 | 2.173e-07 | 0.005667 | 0.006037 | 0.006800 | 1.537e-07 | 0.005737 | 0.006072 | 0.007024 | 2.382e-07 | 0.005756 | 0.005842 | 0.006859 | 1.423e-07 | 0.49x | 0.90x | 0.90x | 0.93x |
| 2000000 | 0.018979 | 0.020401 | 0.020803 | 3.588e-07 | 0.041593 | 0.042247 | 0.042904 | 1.529e-07 | 0.021970 | 0.022601 | 0.023720 | 3.334e-07 | 0.021611 | 0.022623 | 0.024736 | 8.626e-07 | 0.021708 | 0.022989 | 0.024403 | 5.702e-07 | 0.48x | 0.90x | 0.90x | 0.89x |
| 8000000 | 0.079827 | 0.081490 | 0.081839 | 3.577e-07 | 0.165439 | 0.166807 | 0.167146 | 3.017e-07 | 0.088030 | 0.089864 | 0.091771 | 9.837e-07 | 0.089205 | 0.090605 | 0.093786 | 1.721e-06 | 0.090040 | 0.091067 | 0.093831 | 1.268e-06 | 0.49x | 0.91x | 0.90x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.007812 | 0.008293 | 0.009103 | 2.409e-07 | 0.019559 | 0.020391 | 0.020841 | 1.168e-07 | 0.013172 | 0.013386 | 0.014257 | 1.086e-07 | 0.011939 | 0.012208 | 0.012763 | 5.744e-08 | 0.006877 | 0.007039 | 0.007571 | 6.617e-08 | 0.41x | 0.62x | 0.68x | 1.18x |
| 800000 | 0.034366 | 0.037294 | 0.038811 | 2.843e-06 | 0.086481 | 0.087900 | 0.090169 | 1.649e-06 | 0.055712 | 0.055905 | 0.056667 | 1.023e-07 | 0.050940 | 0.053384 | 0.053867 | 9.664e-07 | 0.030824 | 0.032932 | 0.034307 | 1.121e-06 | 0.42x | 0.67x | 0.70x | 1.13x |
| 3200000 | 0.173002 | 0.176086 | 0.203529 | 1.121e-04 | 0.393110 | 0.395430 | 0.415264 | 6.526e-05 | 0.251128 | 0.257753 | 0.260568 | 6.751e-06 | 0.234152 | 0.242169 | 0.253276 | 2.408e-05 | 0.157628 | 0.161903 | 0.168985 | 2.150e-05 | 0.45x | 0.68x | 0.73x | 1.09x |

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
| empty-process floor | control | control | 0.000780, 0.000752, 0.000772, 0.000905, 0.000937, 0.000826, 0.000775, 0.000757, 0.000750 | 0.000750 | 0.000775 | 0.000937 | 4.290e-09 |
| literal_search | 16000000 | talma | 0.006412, 0.006422, 0.006287, 0.006960, 0.006321, 0.006438, 0.006952, 0.006754, 0.006415 | 0.006287 | 0.006422 | 0.006960 | 6.212e-08 |
| literal_search | 16000000 | talma-parent | 0.006524, 0.006949, 0.006480, 0.006536, 0.006753, 0.006539, 0.007115, 0.006689, 0.006706 | 0.006480 | 0.006689 | 0.007115 | 4.104e-08 |
| literal_search | 16000000 | c0 | 0.015360, 0.014830, 0.015068, 0.015422, 0.014902, 0.014899, 0.015428, 0.015481, 0.014925 | 0.014830 | 0.015068 | 0.015481 | 6.545e-08 |
| literal_search | 16000000 | c2 | 0.006931, 0.006575, 0.006341, 0.006323, 0.006352, 0.006744, 0.007016, 0.006526, 0.006673 | 0.006323 | 0.006575 | 0.007016 | 5.771e-08 |
| literal_search | 16000000 | clang | 0.004666, 0.004761, 0.004901, 0.004708, 0.005617, 0.005504, 0.004960, 0.004659, 0.004872 | 0.004659 | 0.004872 | 0.005617 | 1.132e-07 |
| literal_search | 16000000 | rust | 0.005252, 0.004894, 0.004899, 0.005497, 0.005416, 0.005238, 0.005178, 0.004903, 0.004886 | 0.004886 | 0.005178 | 0.005497 | 5.172e-08 |
| literal_search | 64000000 | talma | 0.023927, 0.026102, 0.026790, 0.025153, 0.024112, 0.024656, 0.023270, 0.024424, 0.025682 | 0.023270 | 0.024656 | 0.026790 | 1.134e-06 |
| literal_search | 64000000 | talma-parent | 0.026313, 0.027183, 0.025093, 0.025017, 0.025635, 0.023959, 0.024932, 0.026051, 0.024299 | 0.023959 | 0.025093 | 0.027183 | 9.154e-07 |
| literal_search | 64000000 | c0 | 0.057884, 0.055757, 0.056140, 0.056530, 0.057475, 0.055949, 0.056069, 0.056225, 0.057110 | 0.055757 | 0.056225 | 0.057884 | 4.934e-07 |
| literal_search | 64000000 | c2 | 0.023342, 0.023578, 0.023775, 0.025478, 0.023044, 0.025383, 0.023934, 0.024386, 0.026535 | 0.023044 | 0.023934 | 0.026535 | 1.214e-06 |
| literal_search | 64000000 | clang | 0.017329, 0.016477, 0.018520, 0.016393, 0.017915, 0.017340, 0.019660, 0.015996, 0.018802 | 0.015996 | 0.017340 | 0.019660 | 1.341e-06 |
| literal_search | 64000000 | rust | 0.016784, 0.019748, 0.018857, 0.017857, 0.018160, 0.018412, 0.017317, 0.017169, 0.017396 | 0.016784 | 0.017857 | 0.019748 | 7.774e-07 |
| literal_search | 256000000 | talma | 0.097048, 0.098007, 0.098713, 0.095210, 0.099448, 0.099731, 0.096049, 0.099095, 0.101329 | 0.095210 | 0.098713 | 0.101329 | 3.290e-06 |
| literal_search | 256000000 | talma-parent | 0.095589, 0.099284, 0.095141, 0.098773, 0.095388, 0.102702, 0.096748, 0.098191, 0.095653 | 0.095141 | 0.096748 | 0.102702 | 5.555e-06 |
| literal_search | 256000000 | c0 | 0.223518, 0.224058, 0.222492, 0.230815, 0.232030, 0.228835, 0.220996, 0.221359, 0.221419 | 0.220996 | 0.223518 | 0.232030 | 1.660e-05 |
| literal_search | 256000000 | c2 | 0.092741, 0.090965, 0.091298, 0.091257, 0.091163, 0.097768, 0.089958, 0.091656, 0.090528 | 0.089958 | 0.091257 | 0.097768 | 4.782e-06 |
| literal_search | 256000000 | clang | 0.073661, 0.066674, 0.065529, 0.065229, 0.075150, 0.064303, 0.065824, 0.065696, 0.065472 | 0.064303 | 0.065696 | 0.075150 | 1.407e-05 |
| literal_search | 256000000 | rust | 0.067599, 0.068532, 0.068977, 0.076892, 0.072424, 0.068651, 0.069161, 0.077053, 0.075265 | 0.067599 | 0.069161 | 0.077053 | 1.320e-05 |
| dir_walk | 1024 | talma | 0.001777, 0.001556, 0.001475, 0.001462, 0.001429, 0.001421, 0.001452, 0.001664, 0.001544 | 0.001421 | 0.001475 | 0.001777 | 1.285e-08 |
| dir_walk | 1024 | talma-parent | 0.001468, 0.001414, 0.001411, 0.001790, 0.001446, 0.001542, 0.001343, 0.001468, 0.001419 | 0.001343 | 0.001446 | 0.001790 | 1.477e-08 |
| dir_walk | 1024 | c0 | 0.001392, 0.001398, 0.001397, 0.001371, 0.001332, 0.001361, 0.001373, 0.001373, 0.001358 | 0.001332 | 0.001373 | 0.001398 | 4.017e-10 |
| dir_walk | 1024 | c2 | 0.001381, 0.001420, 0.001383, 0.001374, 0.001377, 0.001439, 0.001396, 0.001397, 0.001388 | 0.001374 | 0.001388 | 0.001439 | 4.133e-10 |
| dir_walk | 1024 | clang | 0.001421, 0.001392, 0.001376, 0.001376, 0.001378, 0.001378, 0.001488, 0.001403, 0.001438 | 0.001376 | 0.001392 | 0.001488 | 1.283e-09 |
| dir_walk | 1024 | rust | 0.001559, 0.001572, 0.001553, 0.001549, 0.001544, 0.001538, 0.001571, 0.001550, 0.001649 | 0.001538 | 0.001553 | 0.001649 | 9.969e-10 |
| dir_walk | 4096 | talma | 0.003073, 0.003036, 0.003067, 0.003028, 0.003058, 0.003034, 0.003008, 0.003015, 0.003828 | 0.003008 | 0.003036 | 0.003828 | 6.179e-08 |
| dir_walk | 4096 | talma-parent | 0.003224, 0.003051, 0.003028, 0.003317, 0.003236, 0.003195, 0.003189, 0.003282, 0.003169 | 0.003028 | 0.003195 | 0.003317 | 8.206e-09 |
| dir_walk | 4096 | c0 | 0.003145, 0.003039, 0.003104, 0.003246, 0.003050, 0.003080, 0.003224, 0.003180, 0.003167 | 0.003039 | 0.003145 | 0.003246 | 4.864e-09 |
| dir_walk | 4096 | c2 | 0.002967, 0.002984, 0.002993, 0.002957, 0.002965, 0.002991, 0.002960, 0.002958, 0.003018 | 0.002957 | 0.002967 | 0.003018 | 3.862e-10 |
| dir_walk | 4096 | clang | 0.003000, 0.002976, 0.003159, 0.002996, 0.002997, 0.002981, 0.003036, 0.003115, 0.003010 | 0.002976 | 0.003000 | 0.003159 | 3.640e-09 |
| dir_walk | 4096 | rust | 0.003451, 0.003453, 0.003553, 0.003500, 0.003479, 0.003536, 0.003476, 0.003487, 0.003478 | 0.003451 | 0.003479 | 0.003553 | 1.060e-09 |
| dir_walk | 16384 | talma | 0.012385, 0.009766, 0.012437, 0.010835, 0.010005, 0.009682, 0.009671, 0.009796, 0.009828 | 0.009671 | 0.009828 | 0.012437 | 1.167e-06 |
| dir_walk | 16384 | talma-parent | 0.009593, 0.009651, 0.009589, 0.009724, 0.009974, 0.009642, 0.009606, 0.009713, 0.009699 | 0.009589 | 0.009651 | 0.009974 | 1.254e-08 |
| dir_walk | 16384 | c0 | 0.010188, 0.009490, 0.009603, 0.009573, 0.009499, 0.009640, 0.009676, 0.009485, 0.009420 | 0.009420 | 0.009573 | 0.010188 | 4.649e-08 |
| dir_walk | 16384 | c2 | 0.009719, 0.009679, 0.009602, 0.009815, 0.009774, 0.009956, 0.009669, 0.009693, 0.009756 | 0.009602 | 0.009719 | 0.009956 | 9.350e-09 |
| dir_walk | 16384 | clang | 0.009841, 0.009698, 0.009620, 0.009849, 0.009664, 0.009625, 0.009792, 0.010304, 0.009818 | 0.009620 | 0.009792 | 0.010304 | 3.893e-08 |
| dir_walk | 16384 | rust | 0.011147, 0.011225, 0.011332, 0.011318, 0.011575, 0.011233, 0.010932, 0.010892, 0.012164 | 0.010892 | 0.011233 | 0.012164 | 1.286e-07 |
| json_filter | 100000 | talma | 0.003702, 0.003929, 0.003820, 0.004117, 0.003915, 0.003794, 0.003705, 0.003669, 0.003677 | 0.003669 | 0.003794 | 0.004117 | 1.999e-08 |
| json_filter | 100000 | talma-parent | 0.003668, 0.003714, 0.003672, 0.003698, 0.003740, 0.003887, 0.003813, 0.003664, 0.003689 | 0.003664 | 0.003698 | 0.003887 | 5.122e-09 |
| json_filter | 100000 | c0 | 0.015703, 0.016114, 0.015714, 0.015835, 0.016036, 0.015816, 0.016036, 0.015701, 0.016073 | 0.015701 | 0.015835 | 0.016114 | 2.627e-08 |
| json_filter | 100000 | c2 | 0.004886, 0.004878, 0.004857, 0.004933, 0.005033, 0.004857, 0.004947, 0.004872, 0.005215 | 0.004857 | 0.004886 | 0.005215 | 1.217e-08 |
| json_filter | 100000 | clang | 0.003461, 0.003450, 0.003332, 0.003318, 0.003315, 0.003304, 0.003311, 0.003301, 0.003280 | 0.003280 | 0.003315 | 0.003461 | 3.906e-09 |
| json_filter | 100000 | rust | 0.003760, 0.003355, 0.003298, 0.003277, 0.003265, 0.003632, 0.003301, 0.003290, 0.003264 | 0.003264 | 0.003298 | 0.003760 | 2.965e-08 |
| json_filter | 400000 | talma | 0.012947, 0.012977, 0.013561, 0.013424, 0.013070, 0.012784, 0.013180, 0.012968, 0.012788 | 0.012784 | 0.012977 | 0.013561 | 6.372e-08 |
| json_filter | 400000 | talma-parent | 0.013824, 0.013317, 0.013317, 0.013937, 0.013188, 0.013222, 0.013798, 0.013029, 0.013168 | 0.013029 | 0.013317 | 0.013937 | 1.004e-07 |
| json_filter | 400000 | c0 | 0.060179, 0.060957, 0.060804, 0.060478, 0.060134, 0.060030, 0.059909, 0.060279, 0.060476 | 0.059909 | 0.060279 | 0.060957 | 1.093e-07 |
| json_filter | 400000 | c2 | 0.017963, 0.018192, 0.018745, 0.017746, 0.018725, 0.017723, 0.018361, 0.018048, 0.018922 | 0.017723 | 0.018192 | 0.018922 | 1.766e-07 |
| json_filter | 400000 | clang | 0.011431, 0.011700, 0.011137, 0.011208, 0.011511, 0.011126, 0.011461, 0.011873, 0.011302 | 0.011126 | 0.011431 | 0.011873 | 5.766e-08 |
| json_filter | 400000 | rust | 0.011467, 0.011213, 0.011664, 0.011912, 0.011801, 0.011355, 0.011269, 0.011937, 0.011168 | 0.011168 | 0.011467 | 0.011937 | 8.191e-08 |
| json_filter | 1600000 | talma | 0.050812, 0.051185, 0.052418, 0.051057, 0.050428, 0.050396, 0.050472, 0.050749, 0.050605 | 0.050396 | 0.050749 | 0.052418 | 3.542e-07 |
| json_filter | 1600000 | talma-parent | 0.050715, 0.051332, 0.049888, 0.050006, 0.050832, 0.050380, 0.050397, 0.050714, 0.050641 | 0.049888 | 0.050641 | 0.051332 | 1.711e-07 |
| json_filter | 1600000 | c0 | 0.240901, 0.241687, 0.240469, 0.242045, 0.244683, 0.242972, 0.243677, 0.241632, 0.241927 | 0.240469 | 0.241927 | 0.244683 | 1.590e-06 |
| json_filter | 1600000 | c2 | 0.069648, 0.069947, 0.071325, 0.070092, 0.070002, 0.070488, 0.069706, 0.069752, 0.071274 | 0.069648 | 0.070002 | 0.071325 | 3.717e-07 |
| json_filter | 1600000 | clang | 0.043561, 0.044262, 0.044653, 0.045631, 0.044619, 0.044546, 0.046051, 0.044714, 0.044542 | 0.043561 | 0.044619 | 0.046051 | 4.700e-07 |
| json_filter | 1600000 | rust | 0.043935, 0.042909, 0.043590, 0.043663, 0.044632, 0.044350, 0.043358, 0.043494, 0.045175 | 0.042909 | 0.043663 | 0.045175 | 4.398e-07 |
| expr_interp | 500000 | talma | 0.005878, 0.005299, 0.005254, 0.006057, 0.006471, 0.005176, 0.005384, 0.005460, 0.006562 | 0.005176 | 0.005460 | 0.006562 | 2.535e-07 |
| expr_interp | 500000 | talma-parent | 0.005132, 0.005758, 0.005546, 0.005757, 0.005172, 0.005147, 0.005495, 0.005188, 0.005169 | 0.005132 | 0.005188 | 0.005758 | 6.288e-08 |
| expr_interp | 500000 | c0 | 0.011537, 0.011855, 0.011091, 0.012248, 0.011121, 0.011539, 0.010771, 0.010808, 0.011073 | 0.010771 | 0.011121 | 0.012248 | 2.173e-07 |
| expr_interp | 500000 | c2 | 0.006587, 0.006304, 0.006800, 0.005909, 0.005691, 0.005667, 0.006538, 0.005865, 0.006037 | 0.005667 | 0.006037 | 0.006800 | 1.537e-07 |
| expr_interp | 500000 | clang | 0.005762, 0.006274, 0.006558, 0.006948, 0.007024, 0.005737, 0.005743, 0.006072, 0.005823 | 0.005737 | 0.006072 | 0.007024 | 2.382e-07 |
| expr_interp | 500000 | rust | 0.006859, 0.006158, 0.005842, 0.005792, 0.005756, 0.005833, 0.006598, 0.006148, 0.005781 | 0.005756 | 0.005842 | 0.006859 | 1.423e-07 |
| expr_interp | 2000000 | talma | 0.020748, 0.020401, 0.019427, 0.020786, 0.020803, 0.020377, 0.020272, 0.018979, 0.020487 | 0.018979 | 0.020401 | 0.020803 | 3.588e-07 |
| expr_interp | 2000000 | talma-parent | 0.020140, 0.020324, 0.019335, 0.019938, 0.018919, 0.020239, 0.019588, 0.019297, 0.020857 | 0.018919 | 0.019938 | 0.020857 | 3.320e-07 |
| expr_interp | 2000000 | c0 | 0.042380, 0.041926, 0.041816, 0.042213, 0.042904, 0.042675, 0.042410, 0.041593, 0.042247 | 0.041593 | 0.042247 | 0.042904 | 1.529e-07 |
| expr_interp | 2000000 | c2 | 0.022601, 0.022292, 0.023577, 0.022501, 0.023720, 0.022620, 0.022667, 0.021970, 0.022032 | 0.021970 | 0.022601 | 0.023720 | 3.334e-07 |
| expr_interp | 2000000 | clang | 0.021611, 0.021972, 0.024736, 0.023072, 0.022653, 0.022623, 0.022140, 0.021772, 0.023467 | 0.021611 | 0.022623 | 0.024736 | 8.626e-07 |
| expr_interp | 2000000 | rust | 0.023345, 0.022641, 0.021708, 0.022989, 0.021989, 0.022581, 0.024403, 0.023076, 0.023365 | 0.021708 | 0.022989 | 0.024403 | 5.702e-07 |
| expr_interp | 8000000 | talma | 0.080973, 0.081839, 0.079827, 0.081457, 0.080882, 0.081815, 0.081552, 0.081608, 0.081490 | 0.079827 | 0.081490 | 0.081839 | 3.577e-07 |
| expr_interp | 8000000 | talma-parent | 0.081479, 0.081593, 0.080175, 0.081571, 0.079108, 0.080679, 0.081124, 0.078549, 0.081066 | 0.078549 | 0.081066 | 0.081593 | 1.090e-06 |
| expr_interp | 8000000 | c0 | 0.166939, 0.166949, 0.166807, 0.165439, 0.166876, 0.166087, 0.166370, 0.167146, 0.165904 | 0.165439 | 0.166807 | 0.167146 | 3.017e-07 |
| expr_interp | 8000000 | c2 | 0.091771, 0.089484, 0.089754, 0.089864, 0.089934, 0.089800, 0.091202, 0.088030, 0.089905 | 0.088030 | 0.089864 | 0.091771 | 9.837e-07 |
| expr_interp | 8000000 | clang | 0.090605, 0.090808, 0.089205, 0.093786, 0.091776, 0.090812, 0.089957, 0.089869, 0.089559 | 0.089205 | 0.090605 | 0.093786 | 1.721e-06 |
| expr_interp | 8000000 | rust | 0.091329, 0.092091, 0.090680, 0.093831, 0.090040, 0.090891, 0.091067, 0.090602, 0.092700 | 0.090040 | 0.091067 | 0.093831 | 1.268e-06 |
| sort_map | 200000 | talma | 0.008293, 0.008090, 0.009036, 0.008023, 0.007812, 0.009001, 0.008079, 0.009103, 0.008923 | 0.007812 | 0.008293 | 0.009103 | 2.409e-07 |
| sort_map | 200000 | talma-parent | 0.008321, 0.008122, 0.008546, 0.008342, 0.008188, 0.008313, 0.008577, 0.008823, 0.008456 | 0.008122 | 0.008342 | 0.008823 | 4.147e-08 |
| sort_map | 200000 | c0 | 0.020405, 0.020391, 0.020388, 0.020841, 0.020419, 0.020439, 0.020382, 0.019923, 0.019559 | 0.019559 | 0.020391 | 0.020841 | 1.168e-07 |
| sort_map | 200000 | c2 | 0.013312, 0.014257, 0.013516, 0.013555, 0.013343, 0.013949, 0.013326, 0.013172, 0.013386 | 0.013172 | 0.013386 | 0.014257 | 1.086e-07 |
| sort_map | 200000 | clang | 0.011939, 0.012174, 0.012482, 0.012198, 0.012082, 0.012361, 0.012763, 0.012531, 0.012208 | 0.011939 | 0.012208 | 0.012763 | 5.744e-08 |
| sort_map | 200000 | rust | 0.007039, 0.006877, 0.006949, 0.006949, 0.007497, 0.007447, 0.007064, 0.006964, 0.007571 | 0.006877 | 0.007039 | 0.007571 | 6.617e-08 |
| sort_map | 800000 | talma | 0.038811, 0.037294, 0.037844, 0.038196, 0.038147, 0.036599, 0.034366, 0.034551, 0.034450 | 0.034366 | 0.037294 | 0.038811 | 2.843e-06 |
| sort_map | 800000 | talma-parent | 0.037396, 0.037477, 0.038015, 0.038102, 0.038444, 0.034433, 0.034540, 0.034302, 0.037493 | 0.034302 | 0.037477 | 0.038444 | 2.668e-06 |
| sort_map | 800000 | c0 | 0.086962, 0.087900, 0.089368, 0.086481, 0.088721, 0.088868, 0.086821, 0.086513, 0.090169 | 0.086481 | 0.087900 | 0.090169 | 1.649e-06 |
| sort_map | 800000 | c2 | 0.056222, 0.056504, 0.055903, 0.055714, 0.055905, 0.056065, 0.055862, 0.055712, 0.056667 | 0.055712 | 0.055905 | 0.056667 | 1.023e-07 |
| sort_map | 800000 | clang | 0.053696, 0.053384, 0.053412, 0.052684, 0.053413, 0.053867, 0.051318, 0.050940, 0.052745 | 0.050940 | 0.053384 | 0.053867 | 9.664e-07 |
| sort_map | 800000 | rust | 0.032899, 0.032932, 0.034307, 0.031980, 0.033022, 0.030913, 0.033088, 0.030824, 0.033041 | 0.030824 | 0.032932 | 0.034307 | 1.121e-06 |
| sort_map | 3200000 | talma | 0.192359, 0.203529, 0.173983, 0.173002, 0.193932, 0.176086, 0.184429, 0.174599, 0.174106 | 0.173002 | 0.176086 | 0.203529 | 1.121e-04 |
| sort_map | 3200000 | talma-parent | 0.176135, 0.176803, 0.195781, 0.196276, 0.176528, 0.179143, 0.179892, 0.198419, 0.176864 | 0.176135 | 0.179143 | 0.198419 | 8.425e-05 |
| sort_map | 3200000 | c0 | 0.393110, 0.415264, 0.395600, 0.394108, 0.393424, 0.411294, 0.406247, 0.395430, 0.395300 | 0.393110 | 0.395430 | 0.415264 | 6.526e-05 |
| sort_map | 3200000 | c2 | 0.257505, 0.256576, 0.258973, 0.259741, 0.260568, 0.258190, 0.257753, 0.255988, 0.251128 | 0.251128 | 0.257753 | 0.260568 | 6.751e-06 |
| sort_map | 3200000 | clang | 0.240887, 0.253276, 0.241618, 0.246524, 0.234152, 0.240948, 0.242169, 0.243273, 0.246082 | 0.234152 | 0.242169 | 0.253276 | 2.408e-05 |
| sort_map | 3200000 | rust | 0.167888, 0.167760, 0.158236, 0.168985, 0.161903, 0.158115, 0.157628, 0.166553, 0.158289 | 0.157628 | 0.161903 | 0.168985 | 2.150e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.006689 | 0.006422 | -0.000267 | -3.99% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025093 | 0.024656 | -0.000437 | -1.74% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.096748 | 0.098713 | 0.001965 | +2.03% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001446 | 0.001475 | 0.000029 | +2.01% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003195 | 0.003036 | -0.000159 | -4.98% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009651 | 0.009828 | 0.000177 | +1.83% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003698 | 0.003794 | 0.000096 | +2.60% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013317 | 0.012977 | -0.000340 | -2.55% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.050641 | 0.050749 | 0.000108 | +0.21% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005188 | 0.005460 | 0.000272 | +5.24% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.019938 | 0.020401 | 0.000463 | +2.32% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081066 | 0.081490 | 0.000424 | +0.52% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008342 | 0.008293 | -0.000049 | -0.59% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.037477 | 0.037294 | -0.000183 | -0.49% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.179143 | 0.176086 | -0.003057 | -1.71% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.84x; 64000000->256000000: 4.00x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.06x; 4096->16384: 3.24x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.42x; 400000->1600000: 3.91x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.74x; 2000000->8000000: 3.99x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.50x; 800000->3200000: 4.72x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251444 | 252068 | 251728 | 252000 | 252332 |
| dir_walk | 16384 | 21300 | 21300 | 21300 | 21300 | 21304 | 21304 |
| json_filter | 1600000 | 107236 | 107300 | 107848 | 107552 | 107852 | 107856 |
| expr_interp | 8000000 | 501504 | 501508 | 501760 | 502056 | 502004 | 502308 |
| sort_map | 3200000 | 26504 | 26504 | 27008 | 26988 | 27004 | 27320 |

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
| literal_search | 256000000 (buffer bytes) | 0.356655 | 0.088836 | 0.091257 | 0.065696 | 3.91x | 5.43x | 4.01x | 3.61x | 1.28x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010415 | 0.011122 | 0.009719 | 0.009792 | 1.07x | 1.06x | 0.94x | 1.06x | 0.99x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.154166 | 0.054166 | 0.070002 | 0.044619 | 2.20x | 3.46x | 2.85x | 3.04x | 1.24x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.362023 | 0.097448 | 0.089864 | 0.090605 | 4.03x | 4.00x | 3.72x | 4.44x | 1.07x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.309050 | 0.263485 | 0.257753 | 0.242169 | 1.20x | 1.28x | 1.17x | 1.76x | 1.63x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.023364 | 0.023934 | 0.024453 | 1.118e-07 | 0.005856 | 0.006222 | 0.006882 | 8.975e-08 | 3.64x | 4.91x | 3.85x | 3.73x | 1.20x |
| 64000000 | 0.089861 | 0.090143 | 0.091699 | 4.521e-07 | 0.020387 | 0.022355 | 0.025316 | 2.596e-06 | 3.77x | 5.20x | 4.03x | 3.66x | 1.25x |
| 256000000 | 0.353156 | 0.356655 | 0.366432 | 1.254e-05 | 0.082233 | 0.088836 | 0.100082 | 4.090e-05 | 3.91x | 5.43x | 4.01x | 3.61x | 1.28x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001425 | 0.001432 | 0.001497 | 5.058e-10 | 0.001552 | 0.001560 | 0.001685 | 1.628e-09 | 1.03x | 1.03x | 0.92x | 0.97x | 1.00x |
| 4096 | 0.003200 | 0.003244 | 0.003332 | 1.460e-09 | 0.003433 | 0.003485 | 0.003518 | 6.793e-10 | 1.09x | 1.08x | 0.93x | 1.07x | 1.00x |
| 16384 | 0.010232 | 0.010415 | 0.010529 | 9.776e-09 | 0.011026 | 0.011122 | 0.011356 | 1.094e-08 | 1.07x | 1.06x | 0.94x | 1.06x | 0.99x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.009949 | 0.010097 | 0.010391 | 1.891e-08 | 0.003929 | 0.004033 | 0.004299 | 1.521e-08 | 2.07x | 3.05x | 2.50x | 2.66x | 1.22x |
| 400000 | 0.038233 | 0.038757 | 0.039622 | 2.318e-07 | 0.013654 | 0.013905 | 0.014275 | 3.672e-08 | 2.13x | 3.39x | 2.79x | 2.99x | 1.21x |
| 1600000 | 0.153322 | 0.154166 | 0.155110 | 2.323e-07 | 0.053290 | 0.054166 | 0.054849 | 2.082e-07 | 2.20x | 3.46x | 2.85x | 3.04x | 1.24x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.023148 | 0.023725 | 0.024434 | 1.536e-07 | 0.006331 | 0.006672 | 0.007612 | 2.234e-07 | 3.93x | 3.91x | 3.56x | 4.35x | 1.14x |
| 2000000 | 0.090540 | 0.091025 | 0.092518 | 4.129e-07 | 0.023233 | 0.024447 | 0.024918 | 2.347e-07 | 4.03x | 4.02x | 3.72x | 4.46x | 1.06x |
| 8000000 | 0.361358 | 0.362023 | 0.362858 | 2.617e-07 | 0.097034 | 0.097448 | 0.100418 | 1.272e-06 | 4.03x | 4.00x | 3.72x | 4.44x | 1.07x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.010688 | 0.011234 | 0.012292 | 2.592e-07 | 0.012766 | 0.013222 | 0.013781 | 8.500e-08 | 0.84x | 0.92x | 0.85x | 1.35x | 1.88x |
| 800000 | 0.055927 | 0.057246 | 0.058683 | 6.708e-07 | 0.055324 | 0.056471 | 0.058280 | 7.643e-07 | 1.02x | 1.07x | 1.01x | 1.53x | 1.71x |
| 3200000 | 0.289523 | 0.309050 | 0.319482 | 1.039e-04 | 0.256672 | 0.263485 | 0.267720 | 1.145e-05 | 1.20x | 1.28x | 1.17x | 1.76x | 1.63x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.024308, 0.023865, 0.023828, 0.023934, 0.024453, 0.023743, 0.023364, 0.024187, 0.024386 | 0.023364 | 0.023934 | 0.024453 | 1.118e-07 |
| literal_search | 16000000 | rust-safe | 0.006124, 0.006882, 0.006467, 0.006161, 0.006399, 0.006370, 0.006222, 0.005868, 0.005856 | 0.005856 | 0.006222 | 0.006882 | 8.975e-08 |
| literal_search | 64000000 | talma-safe | 0.089923, 0.090123, 0.091056, 0.091699, 0.090045, 0.090143, 0.089861, 0.091386, 0.091135 | 0.089861 | 0.090143 | 0.091699 | 4.521e-07 |
| literal_search | 64000000 | rust-safe | 0.022326, 0.025192, 0.023321, 0.021111, 0.025316, 0.023425, 0.020387, 0.022355, 0.021553 | 0.020387 | 0.022355 | 0.025316 | 2.596e-06 |
| literal_search | 256000000 | talma-safe | 0.355491, 0.354793, 0.355815, 0.357181, 0.356666, 0.356655, 0.353156, 0.357601, 0.366432 | 0.353156 | 0.356655 | 0.366432 | 1.254e-05 |
| literal_search | 256000000 | rust-safe | 0.100082, 0.082233, 0.098900, 0.091167, 0.082598, 0.083228, 0.092763, 0.085743, 0.088836 | 0.082233 | 0.088836 | 0.100082 | 4.090e-05 |
| dir_walk | 1024 | talma-safe | 0.001497, 0.001434, 0.001462, 0.001432, 0.001459, 0.001431, 0.001429, 0.001430, 0.001425 | 0.001425 | 0.001432 | 0.001497 | 5.058e-10 |
| dir_walk | 1024 | rust-safe | 0.001578, 0.001560, 0.001554, 0.001585, 0.001560, 0.001553, 0.001552, 0.001685, 0.001605 | 0.001552 | 0.001560 | 0.001685 | 1.628e-09 |
| dir_walk | 4096 | talma-safe | 0.003244, 0.003228, 0.003215, 0.003238, 0.003274, 0.003288, 0.003332, 0.003200, 0.003260 | 0.003200 | 0.003244 | 0.003332 | 1.460e-09 |
| dir_walk | 4096 | rust-safe | 0.003472, 0.003485, 0.003433, 0.003505, 0.003467, 0.003475, 0.003506, 0.003518, 0.003515 | 0.003433 | 0.003485 | 0.003518 | 6.793e-10 |
| dir_walk | 16384 | talma-safe | 0.010232, 0.010281, 0.010307, 0.010427, 0.010462, 0.010415, 0.010382, 0.010524, 0.010529 | 0.010232 | 0.010415 | 0.010529 | 9.776e-09 |
| dir_walk | 16384 | rust-safe | 0.011026, 0.011124, 0.011356, 0.011169, 0.011075, 0.011122, 0.011308, 0.011077, 0.011096 | 0.011026 | 0.011122 | 0.011356 | 1.094e-08 |
| json_filter | 100000 | talma-safe | 0.010271, 0.010097, 0.010197, 0.009949, 0.010045, 0.009994, 0.010391, 0.010170, 0.010000 | 0.009949 | 0.010097 | 0.010391 | 1.891e-08 |
| json_filter | 100000 | rust-safe | 0.003929, 0.003935, 0.004133, 0.004192, 0.004051, 0.004299, 0.004033, 0.003965, 0.003938 | 0.003929 | 0.004033 | 0.004299 | 1.521e-08 |
| json_filter | 400000 | talma-safe | 0.039622, 0.038701, 0.038312, 0.038233, 0.039562, 0.038806, 0.038757, 0.039389, 0.038732 | 0.038233 | 0.038757 | 0.039622 | 2.318e-07 |
| json_filter | 400000 | rust-safe | 0.013865, 0.014196, 0.013730, 0.014275, 0.013970, 0.013654, 0.013821, 0.013905, 0.014011 | 0.013654 | 0.013905 | 0.014275 | 3.672e-08 |
| json_filter | 1600000 | talma-safe | 0.154166, 0.154638, 0.154208, 0.153876, 0.154418, 0.154054, 0.155110, 0.153842, 0.153322 | 0.153322 | 0.154166 | 0.155110 | 2.323e-07 |
| json_filter | 1600000 | rust-safe | 0.053593, 0.053855, 0.054849, 0.054272, 0.054118, 0.054645, 0.054166, 0.054193, 0.053290 | 0.053290 | 0.054166 | 0.054849 | 2.082e-07 |
| expr_interp | 500000 | talma-safe | 0.023148, 0.023992, 0.024100, 0.023941, 0.023217, 0.023571, 0.024434, 0.023615, 0.023725 | 0.023148 | 0.023725 | 0.024434 | 1.536e-07 |
| expr_interp | 500000 | rust-safe | 0.006345, 0.006672, 0.006967, 0.006331, 0.006335, 0.006650, 0.007109, 0.007612, 0.007549 | 0.006331 | 0.006672 | 0.007612 | 2.234e-07 |
| expr_interp | 2000000 | talma-safe | 0.090625, 0.091527, 0.090921, 0.091025, 0.090706, 0.091119, 0.090540, 0.092068, 0.092518 | 0.090540 | 0.091025 | 0.092518 | 4.129e-07 |
| expr_interp | 2000000 | rust-safe | 0.024010, 0.024695, 0.024231, 0.024918, 0.024455, 0.024866, 0.024447, 0.024444, 0.023233 | 0.023233 | 0.024447 | 0.024918 | 2.347e-07 |
| expr_interp | 8000000 | talma-safe | 0.362023, 0.361368, 0.361358, 0.362422, 0.362733, 0.362858, 0.362142, 0.361910, 0.361696 | 0.361358 | 0.362023 | 0.362858 | 2.617e-07 |
| expr_interp | 8000000 | rust-safe | 0.097432, 0.098409, 0.098429, 0.097120, 0.097448, 0.099524, 0.097034, 0.097162, 0.100418 | 0.097034 | 0.097448 | 0.100418 | 1.272e-06 |
| sort_map | 200000 | talma-safe | 0.010688, 0.011026, 0.011234, 0.012067, 0.011993, 0.011262, 0.011232, 0.012292, 0.011208 | 0.010688 | 0.011234 | 0.012292 | 2.592e-07 |
| sort_map | 200000 | rust-safe | 0.013781, 0.012928, 0.013480, 0.013384, 0.013222, 0.013365, 0.013197, 0.012766, 0.013007 | 0.012766 | 0.013222 | 0.013781 | 8.500e-08 |
| sort_map | 800000 | talma-safe | 0.057317, 0.057051, 0.057246, 0.058683, 0.055927, 0.056653, 0.056713, 0.058003, 0.058259 | 0.055927 | 0.057246 | 0.058683 | 6.708e-07 |
| sort_map | 800000 | rust-safe | 0.055324, 0.056280, 0.056471, 0.057455, 0.056151, 0.055500, 0.058280, 0.056724, 0.056996 | 0.055324 | 0.056471 | 0.058280 | 7.643e-07 |
| sort_map | 3200000 | talma-safe | 0.317776, 0.309050, 0.319482, 0.289523, 0.299391, 0.318945, 0.315033, 0.299909, 0.300452 | 0.289523 | 0.309050 | 0.319482 | 1.039e-04 |
| sort_map | 3200000 | rust-safe | 0.258647, 0.267088, 0.263485, 0.256672, 0.264753, 0.262052, 0.263076, 0.263948, 0.267720 | 0.256672 | 0.263485 | 0.267720 | 1.145e-05 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 266688 | 252368 | 252068 | 251728 | 252000 | 251508 | 252332 |
| dir_walk | 16384 | 21308 | 21312 | 21300 | 21300 | 21304 | 21300 | 21304 |
| json_filter | 1600000 | 107240 | 107792 | 107848 | 107552 | 107852 | 107236 | 107856 |
| expr_interp | 8000000 | 501516 | 502372 | 501760 | 502056 | 502004 | 501504 | 502308 |
| sort_map | 3200000 | 26516 | 27368 | 27008 | 26988 | 27004 | 26504 | 27320 |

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
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.098713 | 0.091257 | 0.065696 | 0.069161 (raw Rust) | 1.08x | 1.50x | 1.43x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.009828 | 0.009719 | 0.009792 | 0.011233 (raw Rust) | 1.01x | 1.00x | 0.87x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.050749 | 0.070002 | 0.044619 | 0.043663 (raw Rust) | 0.72x | 1.14x | 1.16x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.081490 | 0.089864 | 0.090605 | 0.091067 (raw Rust) | 0.91x | 0.90x | 0.89x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.176086 | 0.257753 | 0.242169 | 0.161903 (raw Rust) | 0.68x | 0.73x | 1.09x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.356655 | 0.091257 | 0.065696 | 0.088836 (safe Rust) | 3.91x | 5.43x | 4.01x | Safe Talma/raw Talma 3.61x; Safe Rust/raw Rust 1.28x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.010415 | 0.009719 | 0.009792 | 0.011122 (safe Rust) | 1.07x | 1.06x | 0.94x | Safe Talma/raw Talma 1.06x; Safe Rust/raw Rust 0.99x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.154166 | 0.070002 | 0.044619 | 0.054166 (safe Rust) | 2.20x | 3.46x | 2.85x | Safe Talma/raw Talma 3.04x; Safe Rust/raw Rust 1.24x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.362023 | 0.089864 | 0.090605 | 0.097448 (safe Rust) | 4.03x | 4.00x | 3.72x | Safe Talma/raw Talma 4.44x; Safe Rust/raw Rust 1.07x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.309050 | 0.257753 | 0.242169 | 0.263485 (safe Rust) | 1.20x | 1.28x | 1.17x | Safe Talma/raw Talma 1.76x; Safe Rust/raw Rust 1.63x |

## Workload Callgrind preflight

Tier `match-drop-placement` preflight at the smallest workload sizes with parent `tier/borrow-alias-rule` and the child working tree. Parent materialized at `/tmp/mdp/parent` from `git archive tier/borrow-alias-rule current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/mdp/parent`; both sides use `assembler/target/release/talma_assembler` (assembler source unchanged).

Parent compiler was built from `/tmp/mdp/parent/current/frozen.clif` (1,948,549 bytes, sha256 `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab`); child compiler was built from `current/frozen.clif` (1,951,735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`) using the assembler binary above. Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/mdp/parent/stdlib/lib`, `/tmp/mdp/parent/collections/lib`, and `/tmp/mdp/parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/mdp/preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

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
