# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1951735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.219891 s (min 0.216485 s, max 0.221400 s, population variance 2.920e-06), peak RSS 161332 KiB, interposer malloc/free/live/requested bytes 3573732/41494/3532238/126144584. Scaling medians: single-file single M=250=0.005142 s, single M=500=0.009105 s, single M=1000=0.018205 s; modules modules K=10 per=25=0.004838 s, modules K=20 per=25=0.008853 s, modules K=40 per=25=0.018354 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

For `borrow-cleanup`, the compiler source, assembler source, seed `current/frozen.clif` (1951735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`), `stdlib/lib`, raw workload sources, and C/Rust peers are byte-identical to `tier/match-drop-placement` at commit `8c7435b611231aecf16abc29b7a18f49a4445829`; no new compiler-engine benchmark run applies and the compiler record below is unchanged from that parent.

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
| literal_search | 256000000 (buffer bytes) | 0.097283 | 0.226822 | 0.092364 | 0.066780 | 0.068832 | 0.43x | 1.05x | 1.46x | 1.41x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.009966 | 0.009724 | 0.009691 | 0.009663 | 0.011340 | 1.02x | 1.03x | 1.03x | 0.88x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050983 | 0.241890 | 0.071382 | 0.045305 | 0.044200 | 0.21x | 0.71x | 1.13x | 1.15x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.081439 | 0.167259 | 0.090376 | 0.090690 | 0.091710 | 0.49x | 0.90x | 0.90x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.191644 | 0.404149 | 0.256389 | 0.238162 | 0.167902 | 0.47x | 0.75x | 0.80x | 1.14x | byte-equal (`cmp` exit 0) |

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
| host loadavg | 1.08 0.66 0.93 1/1959 6001 |
| cpu frequency | 624.194 MHz |
| instrument floor | 0.000623 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-borrow-cleanup-run/parent/current/frozen.clif` (1951735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-borrow-cleanup-run/parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent collections root | `/tmp/talma-borrow-cleanup-run/parent/collections/lib` |
| parent collections tree sha256 | `76c4558e4fc86fe8b4003faebb56812421ee2372a6e58c8c603d9d0f5694f2ac` |
| parent workload root | `/tmp/talma-borrow-cleanup-run/parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-borrow-cleanup-run/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-borrow-cleanup-run/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-borrow-cleanup-run/parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-borrow-cleanup-run/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-borrow-cleanup-run/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006635 | 0.007101 | 0.007657 | 8.294e-08 | 0.014463 | 0.014752 | 0.014957 | 2.621e-08 | 0.006401 | 0.006708 | 0.006946 | 2.593e-08 | 0.004787 | 0.005644 | 0.006277 | 2.285e-07 | 0.005091 | 0.005423 | 0.005914 | 5.696e-08 | 0.48x | 1.06x | 1.26x | 1.31x |
| 64000000 | 0.024117 | 0.025479 | 0.028363 | 1.286e-06 | 0.056213 | 0.056879 | 0.059028 | 6.233e-07 | 0.023837 | 0.024220 | 0.027353 | 1.102e-06 | 0.016958 | 0.018178 | 0.019803 | 1.077e-06 | 0.017988 | 0.018431 | 0.021439 | 1.263e-06 | 0.45x | 1.05x | 1.40x | 1.38x |
| 256000000 | 0.094270 | 0.097283 | 0.099025 | 1.739e-06 | 0.222465 | 0.226822 | 0.232139 | 1.768e-05 | 0.091205 | 0.092364 | 0.100576 | 7.363e-06 | 0.066271 | 0.066780 | 0.078312 | 1.564e-05 | 0.067801 | 0.068832 | 0.077210 | 7.191e-06 | 0.43x | 1.05x | 1.46x | 1.41x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001604 | 0.001808 | 0.001869 | 1.074e-08 | 0.001430 | 0.001584 | 0.002495 | 8.773e-08 | 0.001430 | 0.001573 | 0.001650 | 3.492e-09 | 0.001518 | 0.001595 | 0.001707 | 3.634e-09 | 0.001437 | 0.001517 | 0.001824 | 2.057e-08 | 1.14x | 1.15x | 1.13x | 1.19x |
| 4096 | 0.003227 | 0.003287 | 0.004216 | 9.551e-08 | 0.003180 | 0.003236 | 0.003922 | 5.580e-08 | 0.003199 | 0.003261 | 0.003782 | 3.010e-08 | 0.003199 | 0.003239 | 0.003751 | 3.192e-08 | 0.003631 | 0.003699 | 0.004947 | 1.589e-07 | 1.02x | 1.01x | 1.01x | 0.89x |
| 16384 | 0.009754 | 0.009966 | 0.012378 | 8.367e-07 | 0.009617 | 0.009724 | 0.010250 | 4.107e-08 | 0.009535 | 0.009691 | 0.009831 | 9.704e-09 | 0.009590 | 0.009663 | 0.009881 | 6.694e-09 | 0.011121 | 0.011340 | 0.011875 | 6.910e-08 | 1.02x | 1.03x | 1.03x | 0.88x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003889 | 0.003954 | 0.004504 | 4.499e-08 | 0.015794 | 0.016254 | 0.016469 | 5.535e-08 | 0.004924 | 0.005082 | 0.005391 | 2.519e-08 | 0.003488 | 0.003514 | 0.003569 | 7.388e-10 | 0.003474 | 0.003486 | 0.003872 | 2.314e-08 | 0.24x | 0.78x | 1.13x | 1.13x |
| 400000 | 0.012965 | 0.013281 | 0.014032 | 1.030e-07 | 0.060466 | 0.060891 | 0.062553 | 4.599e-07 | 0.017669 | 0.018195 | 0.019087 | 1.862e-07 | 0.011296 | 0.011812 | 0.012114 | 5.446e-08 | 0.011334 | 0.011715 | 0.012075 | 5.245e-08 | 0.22x | 0.73x | 1.12x | 1.13x |
| 1600000 | 0.050525 | 0.050983 | 0.051783 | 1.934e-07 | 0.240809 | 0.241890 | 0.243786 | 1.448e-06 | 0.070048 | 0.071382 | 0.072525 | 5.307e-07 | 0.044514 | 0.045305 | 0.046500 | 4.130e-07 | 0.043440 | 0.044200 | 0.045231 | 3.054e-07 | 0.21x | 0.71x | 1.13x | 1.15x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005330 | 0.005814 | 0.006062 | 6.808e-08 | 0.010894 | 0.011020 | 0.011763 | 7.681e-08 | 0.005857 | 0.005940 | 0.007086 | 1.370e-07 | 0.005899 | 0.006311 | 0.007423 | 2.172e-07 | 0.005965 | 0.006425 | 0.007234 | 1.568e-07 | 0.53x | 0.98x | 0.92x | 0.90x |
| 2000000 | 0.019536 | 0.020379 | 0.021109 | 3.379e-07 | 0.041411 | 0.042251 | 0.042371 | 1.042e-07 | 0.021894 | 0.022408 | 0.023052 | 1.395e-07 | 0.021733 | 0.022676 | 0.025499 | 1.191e-06 | 0.021645 | 0.022871 | 0.023634 | 4.321e-07 | 0.48x | 0.91x | 0.90x | 0.89x |
| 8000000 | 0.079406 | 0.081439 | 0.084672 | 2.017e-06 | 0.166097 | 0.167259 | 0.169137 | 5.730e-07 | 0.089921 | 0.090376 | 0.092787 | 8.313e-07 | 0.089317 | 0.090690 | 0.092698 | 9.118e-07 | 0.090628 | 0.091710 | 0.092845 | 5.729e-07 | 0.49x | 0.90x | 0.90x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008031 | 0.008571 | 0.008991 | 9.310e-08 | 0.019554 | 0.020520 | 0.020971 | 1.392e-07 | 0.013191 | 0.013417 | 0.013668 | 2.537e-08 | 0.012218 | 0.012369 | 0.012816 | 4.522e-08 | 0.007145 | 0.007170 | 0.007859 | 4.614e-08 | 0.42x | 0.64x | 0.69x | 1.20x |
| 800000 | 0.035095 | 0.038197 | 0.039049 | 1.483e-06 | 0.086573 | 0.089498 | 0.091358 | 2.400e-06 | 0.055612 | 0.056016 | 0.057693 | 5.847e-07 | 0.051203 | 0.051674 | 0.054201 | 1.248e-06 | 0.030887 | 0.031458 | 0.033257 | 8.951e-07 | 0.43x | 0.68x | 0.74x | 1.21x |
| 3200000 | 0.173457 | 0.191644 | 0.199088 | 6.670e-05 | 0.393333 | 0.404149 | 0.406939 | 3.287e-05 | 0.252004 | 0.256389 | 0.264211 | 1.057e-05 | 0.234558 | 0.238162 | 0.247537 | 2.950e-05 | 0.157793 | 0.167902 | 0.168363 | 2.147e-05 | 0.47x | 0.75x | 0.80x | 1.14x |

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
| empty-process floor | control | control | 0.000698, 0.000725, 0.000692, 0.000665, 0.000661, 0.000657, 0.000623, 0.000663, 0.000668 | 0.000623 | 0.000665 | 0.000725 | 7.529e-10 |
| literal_search | 16000000 | talma | 0.007101, 0.007657, 0.006899, 0.006635, 0.007266, 0.007244, 0.006967, 0.007303, 0.006831 | 0.006635 | 0.007101 | 0.007657 | 8.294e-08 |
| literal_search | 16000000 | talma-parent | 0.007679, 0.006980, 0.006523, 0.006943, 0.006764, 0.007032, 0.007014, 0.007260, 0.007880 | 0.006523 | 0.007014 | 0.007880 | 1.625e-07 |
| literal_search | 16000000 | c0 | 0.014760, 0.014483, 0.014602, 0.014899, 0.014463, 0.014752, 0.014957, 0.014780, 0.014631 | 0.014463 | 0.014752 | 0.014957 | 2.621e-08 |
| literal_search | 16000000 | c2 | 0.006532, 0.006401, 0.006708, 0.006740, 0.006643, 0.006946, 0.006923, 0.006701, 0.006725 | 0.006401 | 0.006708 | 0.006946 | 2.593e-08 |
| literal_search | 16000000 | clang | 0.005661, 0.004787, 0.006040, 0.006277, 0.004891, 0.005560, 0.005904, 0.005644, 0.005197 | 0.004787 | 0.005644 | 0.006277 | 2.285e-07 |
| literal_search | 16000000 | rust | 0.005290, 0.005297, 0.005700, 0.005091, 0.005914, 0.005641, 0.005380, 0.005423, 0.005606 | 0.005091 | 0.005423 | 0.005914 | 5.696e-08 |
| literal_search | 64000000 | talma | 0.025908, 0.025479, 0.024775, 0.024117, 0.026447, 0.025174, 0.028363, 0.025262, 0.025689 | 0.024117 | 0.025479 | 0.028363 | 1.286e-06 |
| literal_search | 64000000 | talma-parent | 0.025489, 0.026315, 0.024640, 0.025332, 0.025579, 0.024413, 0.027535, 0.025496, 0.025398 | 0.024413 | 0.025489 | 0.027535 | 7.464e-07 |
| literal_search | 64000000 | c0 | 0.056831, 0.057593, 0.056580, 0.056881, 0.057178, 0.059028, 0.056448, 0.056879, 0.056213 | 0.056213 | 0.056879 | 0.059028 | 6.233e-07 |
| literal_search | 64000000 | c2 | 0.024145, 0.027353, 0.023837, 0.024220, 0.024270, 0.025415, 0.024321, 0.024038, 0.024098 | 0.023837 | 0.024220 | 0.027353 | 1.102e-06 |
| literal_search | 64000000 | clang | 0.017436, 0.018178, 0.017508, 0.017348, 0.019262, 0.018999, 0.019697, 0.016958, 0.019803 | 0.016958 | 0.018178 | 0.019803 | 1.077e-06 |
| literal_search | 64000000 | rust | 0.017988, 0.018431, 0.018828, 0.021439, 0.018144, 0.020251, 0.018120, 0.019520, 0.018164 | 0.017988 | 0.018431 | 0.021439 | 1.263e-06 |
| literal_search | 256000000 | talma | 0.096975, 0.094270, 0.097215, 0.099025, 0.098710, 0.098129, 0.097283, 0.097285, 0.096450 | 0.094270 | 0.097283 | 0.099025 | 1.739e-06 |
| literal_search | 256000000 | talma-parent | 0.098199, 0.096506, 0.101459, 0.097335, 0.099441, 0.099286, 0.097454, 0.096129, 0.097244 | 0.096129 | 0.097454 | 0.101459 | 2.517e-06 |
| literal_search | 256000000 | c0 | 0.222781, 0.223191, 0.223013, 0.232139, 0.231675, 0.226822, 0.231404, 0.222465, 0.231820 | 0.222465 | 0.226822 | 0.232139 | 1.768e-05 |
| literal_search | 256000000 | c2 | 0.092773, 0.092606, 0.092195, 0.091794, 0.092364, 0.100576, 0.091327, 0.092599, 0.091205 | 0.091205 | 0.092364 | 0.100576 | 7.363e-06 |
| literal_search | 256000000 | clang | 0.066662, 0.066762, 0.066647, 0.066780, 0.066271, 0.067535, 0.073111, 0.071742, 0.078312 | 0.066271 | 0.066780 | 0.078312 | 1.564e-05 |
| literal_search | 256000000 | rust | 0.069572, 0.068268, 0.069825, 0.068753, 0.077210, 0.070289, 0.068832, 0.067801, 0.068678 | 0.067801 | 0.068832 | 0.077210 | 7.191e-06 |
| dir_walk | 1024 | talma | 0.001647, 0.001604, 0.001615, 0.001869, 0.001852, 0.001819, 0.001825, 0.001658, 0.001808 | 0.001604 | 0.001808 | 0.001869 | 1.074e-08 |
| dir_walk | 1024 | talma-parent | 0.001588, 0.001597, 0.001598, 0.001610, 0.001905, 0.001499, 0.001736, 0.001836, 0.001845 | 0.001499 | 0.001610 | 0.001905 | 1.823e-08 |
| dir_walk | 1024 | c0 | 0.001733, 0.001552, 0.001580, 0.001572, 0.001584, 0.001602, 0.001789, 0.001430, 0.002495 | 0.001430 | 0.001584 | 0.002495 | 8.773e-08 |
| dir_walk | 1024 | c2 | 0.001558, 0.001430, 0.001650, 0.001543, 0.001573, 0.001583, 0.001582, 0.001565, 0.001635 | 0.001430 | 0.001573 | 0.001650 | 3.492e-09 |
| dir_walk | 1024 | clang | 0.001583, 0.001579, 0.001589, 0.001680, 0.001630, 0.001700, 0.001707, 0.001595, 0.001518 | 0.001518 | 0.001595 | 0.001707 | 3.634e-09 |
| dir_walk | 1024 | rust | 0.001680, 0.001824, 0.001480, 0.001437, 0.001457, 0.001660, 0.001791, 0.001517, 0.001454 | 0.001437 | 0.001517 | 0.001824 | 2.057e-08 |
| dir_walk | 4096 | talma | 0.003660, 0.003393, 0.003262, 0.003288, 0.003227, 0.003228, 0.003237, 0.004216, 0.003287 | 0.003227 | 0.003287 | 0.004216 | 9.551e-08 |
| dir_walk | 4096 | talma-parent | 0.003100, 0.003202, 0.003234, 0.003208, 0.003246, 0.003364, 0.003236, 0.003219, 0.003208 | 0.003100 | 0.003219 | 0.003364 | 4.081e-09 |
| dir_walk | 4096 | c0 | 0.003419, 0.003199, 0.003180, 0.003182, 0.003922, 0.003236, 0.003401, 0.003603, 0.003224 | 0.003180 | 0.003236 | 0.003922 | 5.580e-08 |
| dir_walk | 4096 | c2 | 0.003245, 0.003462, 0.003261, 0.003258, 0.003782, 0.003342, 0.003199, 0.003435, 0.003229 | 0.003199 | 0.003261 | 0.003782 | 3.010e-08 |
| dir_walk | 4096 | clang | 0.003273, 0.003209, 0.003751, 0.003234, 0.003522, 0.003199, 0.003212, 0.003239, 0.003243 | 0.003199 | 0.003239 | 0.003751 | 3.192e-08 |
| dir_walk | 4096 | rust | 0.004039, 0.003699, 0.004052, 0.003651, 0.003631, 0.003673, 0.003662, 0.004947, 0.003804 | 0.003631 | 0.003699 | 0.004947 | 1.589e-07 |
| dir_walk | 16384 | talma | 0.012378, 0.009966, 0.010240, 0.009818, 0.009799, 0.009769, 0.009987, 0.011712, 0.009754 | 0.009754 | 0.009966 | 0.012378 | 8.367e-07 |
| dir_walk | 16384 | talma-parent | 0.010185, 0.009744, 0.010131, 0.009843, 0.009837, 0.010055, 0.009858, 0.009808, 0.010139 | 0.009744 | 0.009858 | 0.010185 | 2.553e-08 |
| dir_walk | 16384 | c0 | 0.009950, 0.009940, 0.009724, 0.009629, 0.009871, 0.009642, 0.009617, 0.009636, 0.010250 | 0.009617 | 0.009724 | 0.010250 | 4.107e-08 |
| dir_walk | 16384 | c2 | 0.009756, 0.009590, 0.009831, 0.009766, 0.009827, 0.009652, 0.009535, 0.009630, 0.009691 | 0.009535 | 0.009691 | 0.009831 | 9.704e-09 |
| dir_walk | 16384 | clang | 0.009641, 0.009590, 0.009639, 0.009742, 0.009663, 0.009881, 0.009627, 0.009727, 0.009686 | 0.009590 | 0.009663 | 0.009881 | 6.694e-09 |
| dir_walk | 16384 | rust | 0.011545, 0.011472, 0.011232, 0.011340, 0.011828, 0.011121, 0.011150, 0.011258, 0.011875 | 0.011121 | 0.011340 | 0.011875 | 6.910e-08 |
| json_filter | 100000 | talma | 0.003891, 0.003909, 0.003889, 0.004144, 0.004351, 0.004504, 0.003988, 0.003922, 0.003954 | 0.003889 | 0.003954 | 0.004504 | 4.499e-08 |
| json_filter | 100000 | talma-parent | 0.003993, 0.003907, 0.003945, 0.003885, 0.003871, 0.003901, 0.003964, 0.004290, 0.004190 | 0.003871 | 0.003945 | 0.004290 | 1.917e-08 |
| json_filter | 100000 | c0 | 0.016342, 0.015960, 0.016469, 0.016283, 0.016427, 0.016251, 0.015794, 0.015850, 0.016254 | 0.015794 | 0.016254 | 0.016469 | 5.535e-08 |
| json_filter | 100000 | c2 | 0.005082, 0.005385, 0.005391, 0.004924, 0.004928, 0.005076, 0.005077, 0.005109, 0.005174 | 0.004924 | 0.005082 | 0.005391 | 2.519e-08 |
| json_filter | 100000 | clang | 0.003535, 0.003514, 0.003488, 0.003553, 0.003559, 0.003569, 0.003505, 0.003500, 0.003512 | 0.003488 | 0.003514 | 0.003569 | 7.388e-10 |
| json_filter | 100000 | rust | 0.003834, 0.003686, 0.003606, 0.003872, 0.003485, 0.003480, 0.003474, 0.003475, 0.003486 | 0.003474 | 0.003486 | 0.003872 | 2.314e-08 |
| json_filter | 400000 | talma | 0.013425, 0.014032, 0.013563, 0.012965, 0.013408, 0.013281, 0.013093, 0.013051, 0.013019 | 0.012965 | 0.013281 | 0.014032 | 1.030e-07 |
| json_filter | 400000 | talma-parent | 0.013451, 0.013322, 0.013833, 0.013148, 0.013973, 0.013537, 0.013031, 0.013232, 0.013152 | 0.013031 | 0.013322 | 0.013973 | 9.244e-08 |
| json_filter | 400000 | c0 | 0.060891, 0.061366, 0.061234, 0.062553, 0.060466, 0.062049, 0.060709, 0.060695, 0.060538 | 0.060466 | 0.060891 | 0.062553 | 4.599e-07 |
| json_filter | 400000 | c2 | 0.018604, 0.019087, 0.018141, 0.018688, 0.018195, 0.018054, 0.017669, 0.017939, 0.018757 | 0.017669 | 0.018195 | 0.019087 | 1.862e-07 |
| json_filter | 400000 | clang | 0.011296, 0.012114, 0.011606, 0.011995, 0.011812, 0.011574, 0.011751, 0.011849, 0.011921 | 0.011296 | 0.011812 | 0.012114 | 5.446e-08 |
| json_filter | 400000 | rust | 0.012064, 0.011748, 0.011670, 0.011715, 0.011559, 0.011715, 0.012075, 0.011334, 0.011495 | 0.011334 | 0.011715 | 0.012075 | 5.245e-08 |
| json_filter | 1600000 | talma | 0.051689, 0.050525, 0.050812, 0.051482, 0.050983, 0.051371, 0.051783, 0.050657, 0.050802 | 0.050525 | 0.050983 | 0.051783 | 1.934e-07 |
| json_filter | 1600000 | talma-parent | 0.051089, 0.051057, 0.052467, 0.052232, 0.053457, 0.052159, 0.051115, 0.051473, 0.050739 | 0.050739 | 0.051473 | 0.053457 | 6.941e-07 |
| json_filter | 1600000 | c0 | 0.241173, 0.243768, 0.240809, 0.241015, 0.241113, 0.243786, 0.242138, 0.243747, 0.241890 | 0.240809 | 0.241890 | 0.243786 | 1.448e-06 |
| json_filter | 1600000 | c2 | 0.072525, 0.071172, 0.071336, 0.071866, 0.071872, 0.070048, 0.070311, 0.071573, 0.071382 | 0.070048 | 0.071382 | 0.072525 | 5.307e-07 |
| json_filter | 1600000 | clang | 0.046226, 0.044514, 0.046500, 0.044565, 0.045816, 0.045305, 0.045274, 0.045247, 0.045812 | 0.044514 | 0.045305 | 0.046500 | 4.130e-07 |
| json_filter | 1600000 | rust | 0.043555, 0.044200, 0.045231, 0.044302, 0.044615, 0.044327, 0.043764, 0.043592, 0.043440 | 0.043440 | 0.044200 | 0.045231 | 3.054e-07 |
| expr_interp | 500000 | talma | 0.005814, 0.006062, 0.005606, 0.005412, 0.005430, 0.005917, 0.005824, 0.006026, 0.005330 | 0.005330 | 0.005814 | 0.006062 | 6.808e-08 |
| expr_interp | 500000 | talma-parent | 0.006098, 0.005801, 0.005957, 0.005324, 0.005304, 0.006217, 0.005646, 0.005615, 0.005316 | 0.005304 | 0.005646 | 0.006217 | 1.064e-07 |
| expr_interp | 500000 | c0 | 0.010894, 0.011020, 0.010935, 0.011116, 0.011763, 0.011386, 0.011338, 0.010942, 0.010923 | 0.010894 | 0.011020 | 0.011763 | 7.681e-08 |
| expr_interp | 500000 | c2 | 0.005928, 0.005906, 0.006339, 0.007086, 0.005940, 0.006101, 0.006266, 0.005892, 0.005857 | 0.005857 | 0.005940 | 0.007086 | 1.370e-07 |
| expr_interp | 500000 | clang | 0.005916, 0.005899, 0.006378, 0.006906, 0.007423, 0.006481, 0.006120, 0.006129, 0.006311 | 0.005899 | 0.006311 | 0.007423 | 2.172e-07 |
| expr_interp | 500000 | rust | 0.006646, 0.006413, 0.006813, 0.007234, 0.006687, 0.006425, 0.006101, 0.005965, 0.005985 | 0.005965 | 0.006425 | 0.007234 | 1.568e-07 |
| expr_interp | 2000000 | talma | 0.020379, 0.019596, 0.020757, 0.020978, 0.019539, 0.021109, 0.019536, 0.020330, 0.020530 | 0.019536 | 0.020379 | 0.021109 | 3.379e-07 |
| expr_interp | 2000000 | talma-parent | 0.020748, 0.020358, 0.019703, 0.021224, 0.020378, 0.020317, 0.021330, 0.019793, 0.020593 | 0.019703 | 0.020378 | 0.021330 | 2.763e-07 |
| expr_interp | 2000000 | c0 | 0.042328, 0.042051, 0.042251, 0.041620, 0.042292, 0.042371, 0.041411, 0.042285, 0.041944 | 0.041411 | 0.042251 | 0.042371 | 1.042e-07 |
| expr_interp | 2000000 | c2 | 0.022616, 0.022408, 0.023040, 0.022261, 0.022365, 0.023052, 0.022193, 0.021894, 0.022821 | 0.021894 | 0.022408 | 0.023052 | 1.395e-07 |
| expr_interp | 2000000 | clang | 0.025499, 0.022688, 0.022073, 0.023902, 0.023106, 0.022556, 0.022676, 0.022086, 0.021733 | 0.021733 | 0.022676 | 0.025499 | 1.191e-06 |
| expr_interp | 2000000 | rust | 0.021645, 0.023197, 0.022214, 0.023634, 0.022148, 0.022871, 0.022880, 0.022053, 0.023499 | 0.021645 | 0.022871 | 0.023634 | 4.321e-07 |
| expr_interp | 8000000 | talma | 0.081523, 0.081439, 0.081284, 0.084672, 0.081121, 0.079406, 0.081819, 0.081377, 0.083550 | 0.079406 | 0.081439 | 0.084672 | 2.017e-06 |
| expr_interp | 8000000 | talma-parent | 0.079244, 0.080772, 0.081503, 0.083149, 0.081789, 0.084681, 0.080721, 0.080635, 0.081642 | 0.079244 | 0.081503 | 0.084681 | 2.208e-06 |
| expr_interp | 8000000 | c0 | 0.167177, 0.167616, 0.166097, 0.167192, 0.169137, 0.167583, 0.167259, 0.166899, 0.167446 | 0.166097 | 0.167259 | 0.169137 | 5.730e-07 |
| expr_interp | 8000000 | c2 | 0.089921, 0.090026, 0.090116, 0.089978, 0.090376, 0.091002, 0.091058, 0.091660, 0.092787 | 0.089921 | 0.090376 | 0.092787 | 8.313e-07 |
| expr_interp | 8000000 | clang | 0.091395, 0.090476, 0.090746, 0.092698, 0.089317, 0.090589, 0.091503, 0.089619, 0.090690 | 0.089317 | 0.090690 | 0.092698 | 9.118e-07 |
| expr_interp | 8000000 | rust | 0.091710, 0.092845, 0.091120, 0.090628, 0.091359, 0.091962, 0.092428, 0.090704, 0.092508 | 0.090628 | 0.091710 | 0.092845 | 5.729e-07 |
| sort_map | 200000 | talma | 0.008571, 0.008162, 0.008887, 0.008991, 0.008491, 0.008873, 0.008634, 0.008534, 0.008031 | 0.008031 | 0.008571 | 0.008991 | 9.310e-08 |
| sort_map | 200000 | talma-parent | 0.008000, 0.008595, 0.009068, 0.009223, 0.008706, 0.008815, 0.008219, 0.007852, 0.008761 | 0.007852 | 0.008706 | 0.009223 | 1.947e-07 |
| sort_map | 200000 | c0 | 0.019554, 0.020626, 0.020352, 0.020520, 0.020419, 0.020768, 0.020971, 0.020464, 0.020647 | 0.019554 | 0.020520 | 0.020971 | 1.392e-07 |
| sort_map | 200000 | c2 | 0.013668, 0.013653, 0.013417, 0.013540, 0.013468, 0.013213, 0.013389, 0.013191, 0.013379 | 0.013191 | 0.013417 | 0.013668 | 2.537e-08 |
| sort_map | 200000 | clang | 0.012369, 0.012282, 0.012407, 0.012337, 0.012218, 0.012358, 0.012689, 0.012780, 0.012816 | 0.012218 | 0.012369 | 0.012816 | 4.522e-08 |
| sort_map | 200000 | rust | 0.007170, 0.007299, 0.007228, 0.007163, 0.007151, 0.007145, 0.007158, 0.007859, 0.007225 | 0.007145 | 0.007170 | 0.007859 | 4.614e-08 |
| sort_map | 800000 | talma | 0.036413, 0.037947, 0.039049, 0.035095, 0.036772, 0.038592, 0.038388, 0.038513, 0.038197 | 0.035095 | 0.038197 | 0.039049 | 1.483e-06 |
| sort_map | 800000 | talma-parent | 0.038214, 0.035046, 0.038541, 0.037658, 0.038068, 0.038477, 0.038258, 0.035440, 0.034456 | 0.034456 | 0.038068 | 0.038541 | 2.418e-06 |
| sort_map | 800000 | c0 | 0.089288, 0.086573, 0.089829, 0.091171, 0.089498, 0.091358, 0.086943, 0.088923, 0.089946 | 0.086573 | 0.089498 | 0.091358 | 2.400e-06 |
| sort_map | 800000 | c2 | 0.056016, 0.055681, 0.057036, 0.055864, 0.055830, 0.055612, 0.057693, 0.056721, 0.057495 | 0.055612 | 0.056016 | 0.057693 | 5.847e-07 |
| sort_map | 800000 | clang | 0.052971, 0.051213, 0.051203, 0.051524, 0.054201, 0.053094, 0.051674, 0.051511, 0.053904 | 0.051203 | 0.051674 | 0.054201 | 1.248e-06 |
| sort_map | 800000 | rust | 0.033021, 0.030899, 0.032485, 0.031302, 0.033257, 0.030887, 0.033235, 0.031458, 0.031335 | 0.030887 | 0.031458 | 0.033257 | 8.951e-07 |
| sort_map | 3200000 | talma | 0.193136, 0.191644, 0.199088, 0.193831, 0.191760, 0.175310, 0.173457, 0.185404, 0.191359 | 0.173457 | 0.191644 | 0.199088 | 6.670e-05 |
| sort_map | 3200000 | talma-parent | 0.174706, 0.173072, 0.172783, 0.173967, 0.172673, 0.197215, 0.195292, 0.174400, 0.193738 | 0.172673 | 0.174400 | 0.197215 | 1.068e-04 |
| sort_map | 3200000 | c0 | 0.394297, 0.406146, 0.405875, 0.396371, 0.393333, 0.406939, 0.405651, 0.393623, 0.404149 | 0.393333 | 0.404149 | 0.406939 | 3.287e-05 |
| sort_map | 3200000 | c2 | 0.264211, 0.255226, 0.254778, 0.257114, 0.256389, 0.252004, 0.254368, 0.257464, 0.258832 | 0.252004 | 0.256389 | 0.264211 | 1.057e-05 |
| sort_map | 3200000 | clang | 0.247082, 0.238162, 0.234993, 0.247537, 0.246614, 0.234766, 0.236988, 0.234558, 0.244870 | 0.234558 | 0.238162 | 0.247537 | 2.950e-05 |
| sort_map | 3200000 | rust | 0.167958, 0.167973, 0.168363, 0.158133, 0.158524, 0.168331, 0.157793, 0.167160, 0.167902 | 0.157793 | 0.167902 | 0.168363 | 2.147e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007014 | 0.007101 | 0.000087 | +1.24% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025489 | 0.025479 | -0.000010 | -0.04% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.097454 | 0.097283 | -0.000171 | -0.18% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001610 | 0.001808 | 0.000198 | +12.30% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003219 | 0.003287 | 0.000068 | +2.11% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009858 | 0.009966 | 0.000108 | +1.10% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003945 | 0.003954 | 0.000009 | +0.23% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013322 | 0.013281 | -0.000041 | -0.31% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051473 | 0.050983 | -0.000490 | -0.95% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005646 | 0.005814 | 0.000168 | +2.98% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020378 | 0.020379 | 0.000001 | +0.00% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081503 | 0.081439 | -0.000064 | -0.08% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008706 | 0.008571 | -0.000135 | -1.55% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038068 | 0.038197 | 0.000129 | +0.34% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.174400 | 0.191644 | 0.017244 | +9.89% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.59x; 64000000->256000000: 3.82x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.82x; 4096->16384: 3.03x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.36x; 400000->1600000: 3.84x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.51x; 2000000->8000000: 4.00x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.46x; 800000->3200000: 5.02x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251436 | 251504 | 251984 | 251764 | 252000 | 252296 |
| dir_walk | 16384 | 21008 | 21008 | 21008 | 21008 | 21008 | 20752 |
| json_filter | 1600000 | 107300 | 107300 | 107556 | 107556 | 107800 | 108084 |
| expr_interp | 8000000 | 501508 | 501508 | 501764 | 501996 | 501764 | 502360 |
| sort_map | 3200000 | 26508 | 26504 | 26764 | 26764 | 27000 | 27360 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 51048 | 50928 | -120 |
| dir_walk | 321920 | 321912 | -8 | 78536 | 78440 | -96 |
| json_filter | 28712 | 28704 | -8 | 51208 | 51112 | -96 |
| expr_interp | 23576 | 23568 | -8 | 46680 | 46576 | -104 |
| sort_map | 23592 | 23584 | -8 | 46936 | 46848 | -88 |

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

The parent tree contains all ten safe Talma and safe Rust sources, and 5 of those sources changed in this tier. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.359072 | 0.094658 | 0.092364 | 0.066780 | 3.89x | 5.38x | 3.79x | 3.69x | 1.38x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010186 | 0.011087 | 0.009691 | 0.009663 | 1.05x | 1.05x | 0.92x | 1.02x | 0.98x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.140055 | 0.053602 | 0.071382 | 0.045305 | 1.96x | 3.09x | 2.61x | 2.75x | 1.21x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.123372 | 0.098084 | 0.090376 | 0.090690 | 1.37x | 1.36x | 1.26x | 1.51x | 1.07x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.289940 | 0.260820 | 0.256389 | 0.238162 | 1.13x | 1.22x | 1.11x | 1.51x | 1.55x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.023534 | 0.024153 | 0.024517 | 8.454e-08 | 0.006486 | 0.006724 | 0.008144 | 2.804e-07 | 3.60x | 4.28x | 3.59x | 3.40x | 1.24x |
| 64000000 | 0.089727 | 0.091751 | 0.094223 | 2.120e-06 | 0.021750 | 0.023030 | 0.025332 | 1.225e-06 | 3.79x | 5.05x | 3.98x | 3.60x | 1.25x |
| 256000000 | 0.353502 | 0.359072 | 0.368284 | 2.955e-05 | 0.082583 | 0.094658 | 0.099200 | 3.805e-05 | 3.89x | 5.38x | 3.79x | 3.69x | 1.38x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001256 | 0.001302 | 0.001674 | 1.958e-08 | 0.001637 | 0.001782 | 0.001908 | 4.177e-09 | 0.83x | 0.82x | 0.73x | 0.72x | 1.17x |
| 4096 | 0.003330 | 0.003363 | 0.003565 | 4.902e-09 | 0.003646 | 0.003696 | 0.004775 | 1.742e-07 | 1.03x | 1.04x | 0.91x | 1.02x | 1.00x |
| 16384 | 0.010019 | 0.010186 | 0.010537 | 1.962e-08 | 0.010922 | 0.011087 | 0.011386 | 1.557e-08 | 1.05x | 1.05x | 0.92x | 1.02x | 0.98x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.009081 | 0.009461 | 0.009861 | 4.121e-08 | 0.004111 | 0.004141 | 0.004792 | 5.589e-08 | 1.86x | 2.69x | 2.28x | 2.39x | 1.19x |
| 400000 | 0.035064 | 0.035758 | 0.036445 | 2.256e-07 | 0.013902 | 0.014328 | 0.014705 | 8.482e-08 | 1.97x | 3.03x | 2.50x | 2.69x | 1.22x |
| 1600000 | 0.139024 | 0.140055 | 0.144210 | 1.971e-06 | 0.052572 | 0.053602 | 0.054308 | 2.454e-07 | 1.96x | 3.09x | 2.61x | 2.75x | 1.21x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.008062 | 0.008522 | 0.008924 | 9.801e-08 | 0.006450 | 0.006677 | 0.008262 | 2.871e-07 | 1.43x | 1.35x | 1.28x | 1.47x | 1.04x |
| 2000000 | 0.030060 | 0.030471 | 0.031446 | 2.384e-07 | 0.023167 | 0.025040 | 0.027445 | 1.240e-06 | 1.36x | 1.34x | 1.22x | 1.50x | 1.09x |
| 8000000 | 0.122152 | 0.123372 | 0.125966 | 1.067e-06 | 0.097308 | 0.098084 | 0.101349 | 2.110e-06 | 1.37x | 1.36x | 1.26x | 1.51x | 1.07x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.010601 | 0.011030 | 0.012092 | 2.504e-07 | 0.013312 | 0.013562 | 0.013864 | 2.697e-08 | 0.82x | 0.89x | 0.81x | 1.29x | 1.89x |
| 800000 | 0.051696 | 0.056074 | 0.057069 | 3.066e-06 | 0.055238 | 0.056217 | 0.060092 | 2.761e-06 | 1.00x | 1.09x | 1.00x | 1.47x | 1.79x |
| 3200000 | 0.284286 | 0.289940 | 0.309866 | 1.047e-04 | 0.255356 | 0.260820 | 0.264486 | 6.680e-06 | 1.13x | 1.22x | 1.11x | 1.51x | 1.55x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.024153, 0.024223, 0.024304, 0.024020, 0.023693, 0.024517, 0.024243, 0.023534, 0.023951 | 0.023534 | 0.024153 | 0.024517 | 8.454e-08 |
| literal_search | 16000000 | rust-safe | 0.008144, 0.006551, 0.006486, 0.006786, 0.006978, 0.006570, 0.006724, 0.007594, 0.006656 | 0.006486 | 0.006724 | 0.008144 | 2.804e-07 |
| literal_search | 64000000 | talma-safe | 0.092822, 0.093501, 0.090069, 0.091933, 0.089727, 0.094223, 0.090876, 0.090734, 0.091751 | 0.089727 | 0.091751 | 0.094223 | 2.120e-06 |
| literal_search | 64000000 | rust-safe | 0.024302, 0.021750, 0.022991, 0.023681, 0.025332, 0.023030, 0.023899, 0.021768, 0.022607 | 0.021750 | 0.023030 | 0.025332 | 1.225e-06 |
| literal_search | 256000000 | talma-safe | 0.368284, 0.359072, 0.359488, 0.355404, 0.353502, 0.353741, 0.355984, 0.366357, 0.366132 | 0.353502 | 0.359072 | 0.368284 | 2.955e-05 |
| literal_search | 256000000 | rust-safe | 0.094658, 0.099200, 0.095301, 0.082927, 0.086595, 0.092795, 0.096992, 0.098880, 0.082583 | 0.082583 | 0.094658 | 0.099200 | 3.805e-05 |
| dir_walk | 1024 | talma-safe | 0.001302, 0.001258, 0.001273, 0.001256, 0.001483, 0.001497, 0.001291, 0.001484, 0.001674 | 0.001256 | 0.001302 | 0.001674 | 1.958e-08 |
| dir_walk | 1024 | rust-safe | 0.001774, 0.001782, 0.001783, 0.001785, 0.001756, 0.001787, 0.001908, 0.001637, 0.001763 | 0.001637 | 0.001782 | 0.001908 | 4.177e-09 |
| dir_walk | 4096 | talma-safe | 0.003431, 0.003365, 0.003349, 0.003565, 0.003372, 0.003341, 0.003337, 0.003330, 0.003363 | 0.003330 | 0.003363 | 0.003565 | 4.902e-09 |
| dir_walk | 4096 | rust-safe | 0.003696, 0.003663, 0.003685, 0.003722, 0.003646, 0.003679, 0.003709, 0.004775, 0.004591 | 0.003646 | 0.003696 | 0.004775 | 1.742e-07 |
| dir_walk | 16384 | talma-safe | 0.010142, 0.010537, 0.010121, 0.010186, 0.010289, 0.010019, 0.010218, 0.010172, 0.010328 | 0.010019 | 0.010186 | 0.010537 | 1.962e-08 |
| dir_walk | 16384 | rust-safe | 0.011068, 0.011044, 0.011080, 0.010922, 0.011230, 0.011167, 0.011196, 0.011386, 0.011087 | 0.010922 | 0.011087 | 0.011386 | 1.557e-08 |
| json_filter | 100000 | talma-safe | 0.009494, 0.009081, 0.009358, 0.009500, 0.009377, 0.009461, 0.009861, 0.009257, 0.009557 | 0.009081 | 0.009461 | 0.009861 | 4.121e-08 |
| json_filter | 100000 | rust-safe | 0.004133, 0.004208, 0.004435, 0.004792, 0.004601, 0.004133, 0.004136, 0.004111, 0.004141 | 0.004111 | 0.004141 | 0.004792 | 5.589e-08 |
| json_filter | 400000 | talma-safe | 0.035302, 0.036109, 0.036445, 0.035758, 0.036174, 0.035970, 0.035098, 0.035064, 0.035413 | 0.035064 | 0.035758 | 0.036445 | 2.256e-07 |
| json_filter | 400000 | rust-safe | 0.014328, 0.014705, 0.014549, 0.013902, 0.014062, 0.014190, 0.014003, 0.014633, 0.014649 | 0.013902 | 0.014328 | 0.014705 | 8.482e-08 |
| json_filter | 1600000 | talma-safe | 0.139941, 0.140187, 0.140055, 0.139748, 0.139024, 0.140580, 0.139722, 0.144210, 0.140670 | 0.139024 | 0.140055 | 0.144210 | 1.971e-06 |
| json_filter | 1600000 | rust-safe | 0.053477, 0.053602, 0.054010, 0.054308, 0.053968, 0.053120, 0.052572, 0.053510, 0.053907 | 0.052572 | 0.053602 | 0.054308 | 2.454e-07 |
| expr_interp | 500000 | talma-safe | 0.008107, 0.008062, 0.008924, 0.008219, 0.008332, 0.008522, 0.008834, 0.008743, 0.008779 | 0.008062 | 0.008522 | 0.008924 | 9.801e-08 |
| expr_interp | 500000 | rust-safe | 0.007085, 0.006972, 0.006524, 0.006971, 0.006550, 0.006488, 0.006450, 0.006677, 0.008262 | 0.006450 | 0.006677 | 0.008262 | 2.871e-07 |
| expr_interp | 2000000 | talma-safe | 0.031446, 0.030883, 0.030452, 0.030163, 0.030060, 0.030413, 0.031283, 0.031269, 0.030471 | 0.030060 | 0.030471 | 0.031446 | 2.384e-07 |
| expr_interp | 2000000 | rust-safe | 0.026134, 0.027445, 0.025133, 0.024419, 0.024965, 0.025040, 0.025802, 0.023167, 0.024948 | 0.023167 | 0.025040 | 0.027445 | 1.240e-06 |
| expr_interp | 8000000 | talma-safe | 0.125966, 0.122416, 0.122951, 0.122972, 0.123372, 0.122152, 0.123649, 0.123518, 0.123577 | 0.122152 | 0.123372 | 0.125966 | 1.067e-06 |
| expr_interp | 8000000 | rust-safe | 0.097373, 0.098478, 0.098084, 0.097325, 0.101016, 0.097308, 0.097885, 0.101349, 0.098624 | 0.097308 | 0.098084 | 0.101349 | 2.110e-06 |
| sort_map | 200000 | talma-safe | 0.012092, 0.011734, 0.011888, 0.011087, 0.011030, 0.010601, 0.010787, 0.011005, 0.010883 | 0.010601 | 0.011030 | 0.012092 | 2.504e-07 |
| sort_map | 200000 | rust-safe | 0.013753, 0.013720, 0.013312, 0.013458, 0.013437, 0.013510, 0.013562, 0.013594, 0.013864 | 0.013312 | 0.013562 | 0.013864 | 2.697e-08 |
| sort_map | 800000 | talma-safe | 0.056056, 0.056681, 0.056722, 0.052977, 0.057069, 0.056355, 0.055201, 0.056074, 0.051696 | 0.051696 | 0.056074 | 0.057069 | 3.066e-06 |
| sort_map | 800000 | rust-safe | 0.059697, 0.055919, 0.057260, 0.055721, 0.056234, 0.055238, 0.056217, 0.060092, 0.056066 | 0.055238 | 0.056217 | 0.060092 | 2.761e-06 |
| sort_map | 3200000 | talma-safe | 0.289940, 0.304900, 0.305408, 0.285127, 0.309866, 0.306963, 0.284286, 0.289574, 0.284612 | 0.284286 | 0.289940 | 0.309866 | 1.047e-04 |
| sort_map | 3200000 | rust-safe | 0.262929, 0.258760, 0.263629, 0.260642, 0.255356, 0.260820, 0.261030, 0.264486, 0.260361 | 0.255356 | 0.260820 | 0.264486 | 6.680e-06 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267540 | 252340 | 251984 | 251764 | 252000 | 251436 | 252296 |
| dir_walk | 16384 | 21008 | 21012 | 21008 | 21008 | 21008 | 21008 | 20752 |
| json_filter | 1600000 | 107300 | 108164 | 107556 | 107556 | 107800 | 107300 | 108084 |
| expr_interp | 8000000 | 501516 | 502372 | 501764 | 501996 | 501764 | 501508 | 502360 |
| sort_map | 3200000 | 26516 | 27428 | 26764 | 26764 | 27000 | 26508 | 27360 |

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

## Goal outcomes

| target | outcome | profile | workload and largest size | Talma median (s) | C-O2 gcc med (s) | C-O2 clang med (s) | peer median (s) | T/C-O2 gcc | T/C-O2 clang | T/peer | safety tax |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.097283 | 0.092364 | 0.066780 | 0.068832 (raw Rust) | 1.05x | 1.46x | 1.41x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.009966 | 0.009691 | 0.009663 | 0.011340 (raw Rust) | 1.03x | 1.03x | 0.88x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.050983 | 0.071382 | 0.045305 | 0.044200 (raw Rust) | 0.71x | 1.13x | 1.15x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.081439 | 0.090376 | 0.090690 | 0.091710 (raw Rust) | 0.90x | 0.90x | 0.89x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.191644 | 0.256389 | 0.238162 | 0.167902 (raw Rust) | 0.75x | 0.80x | 1.14x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.359072 | 0.092364 | 0.066780 | 0.094658 (safe Rust) | 3.89x | 5.38x | 3.79x | Safe Talma/raw Talma 3.69x; Safe Rust/raw Rust 1.38x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.010186 | 0.009691 | 0.009663 | 0.011087 (safe Rust) | 1.05x | 1.05x | 0.92x | Safe Talma/raw Talma 1.02x; Safe Rust/raw Rust 0.98x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.140055 | 0.071382 | 0.045305 | 0.053602 (safe Rust) | 1.96x | 3.09x | 2.61x | Safe Talma/raw Talma 2.75x; Safe Rust/raw Rust 1.21x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.123372 | 0.090376 | 0.090690 | 0.098084 (safe Rust) | 1.37x | 1.36x | 1.26x | Safe Talma/raw Talma 1.51x; Safe Rust/raw Rust 1.07x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.289940 | 0.256389 | 0.238162 | 0.260820 (safe Rust) | 1.13x | 1.22x | 1.11x | Safe Talma/raw Talma 1.51x; Safe Rust/raw Rust 1.55x |

## Workload Callgrind preflight

Tier `borrow-cleanup` preflight at the smallest workload sizes with parent `tier/match-drop-placement` at commit `8c7435b611231aecf16abc29b7a18f49a4445829` (tag object `1347207f0296b93a7cbd1ae2907b3348f15a7704`) and the child working tree. Parent materialized at `/tmp/talma-borrow-cleanup-run/parent` from `git archive tier/match-drop-placement current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-borrow-cleanup-run/parent`; both sides use `assembler/target/release/talma_assembler` (assembler source byte-identical to parent). Parent compiler was built from `/tmp/talma-borrow-cleanup-run/parent/current/frozen.clif` (1,951,735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`) to `/tmp/talma-borrow-cleanup-run/bin/talma-compiler-parent`; child compiler was built from `current/frozen.clif` (1,951,735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`) to `/tmp/talma-borrow-cleanup-run/bin/talma-compiler-child`; the two compiler binaries and objects are byte-identical (binary 559,056 bytes, sha256 `ae0f7c5d109c9dad52ce30327d265691e1e7673d3364534eb32a923e8d0e1cf0`; object 811,208 bytes, sha256 `65d3cde019ae6d0d3574f64a588a064efce8949389d6595f2f8b149c3050d2dc`). Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-borrow-cleanup-run/parent/stdlib/lib`, `/tmp/talma-borrow-cleanup-run/parent/collections/lib`, and `/tmp/talma-borrow-cleanup-run/parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/talma-borrow-cleanup-run/preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/talma-borrow-cleanup-run/preflight/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/talma-borrow-cleanup-run/preflight/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/talma-borrow-cleanup-run/preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes, 120 s wall cap, no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 198,463,930 | 198,463,930 | 198,463,930 | 198,463,930 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 503,978,788 | 503,978,788 | 503,752,835 | 503,752,835 | -225,953 | -0.0448% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 827,449 | 827,449 | 827,449 | 827,449 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,530,141 | 1,530,141 | 1,478,669 | 1,478,669 | -51,472 | -3.3639% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69,659,459 | 69,659,459 | 69,659,459 | 69,659,459 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 291,042,952 | 291,042,952 | 265,224,717 | 265,224,717 | -25,818,235 | -8.8709% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127,647,171 | 127,647,171 | 127,647,171 | 127,647,171 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 445,655,166 | 445,655,166 | 264,654,841 | 264,654,841 | -181,000,325 | -40.6144% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63,530,806 | 63,530,806 | 63,530,806 | 63,530,806 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 214,541,765 | 214,541,765 | 212,541,344 | 212,541,344 | -2,000,421 | -0.9324% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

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
