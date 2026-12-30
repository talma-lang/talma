# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1922265 bytes, sha256 `36adfc3e2c5290a9169b6027dbb4e9ed509409a85b96ed47b7af7e7c7c6631b7`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.221505 s (min 0.216718 s, max 0.232971 s, population variance 3.079e-05), peak RSS 159284 KiB, interposer malloc/free/live/requested bytes 3518580/41181/3477399/124126872. Scaling medians: single-file single M=250=0.004756 s, single M=500=0.009075 s, single M=1000=0.018535 s; modules modules K=10 per=25=0.004657 s, modules K=20 per=25=0.008558 s, modules K=40 per=25=0.018140 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.221505 |
| self-compile peak RSS (KiB) | 159284 |
| self-compile malloc count | 3518580 |
| self-compile free count | 41181 |
| self-compile live count | 3477399 |
| self-compile requested bytes | 124126872 |
| single M=250 median (s) | 0.004756 |
| single M=500 median (s) | 0.009075 |
| single M=1000 median (s) | 0.018535 |
| modules K=10 per=25 median (s) | 0.004657 |
| modules K=20 per=25 median (s) | 0.008558 |
| modules K=40 per=25 median (s) | 0.018140 |
| seed | `current/frozen.clif` (1922265 bytes, sha256 `36adfc3e2c5290a9169b6027dbb4e9ed509409a85b96ed47b7af7e7c7c6631b7`) |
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
| seed size | 1922265 bytes |
| seed sha256 | `36adfc3e2c5290a9169b6027dbb4e9ed509409a85b96ed47b7af7e7c7c6631b7` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.88 1.57 1.72 2/4654 46529 |
| cpu frequency | 5461.778 MHz |
| empty-process floor | 0.000563 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` |
| parent source | /tmp/talma-borrowiYrVrS/parent/current/src/compiler.talma |
| parent lib | /tmp/talma-borrowiYrVrS/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-a2xxi574/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3385463989 | 3388272961 | 2808972 | +0.0830% | `36adfc3e2c5290a9169b6027dbb4e9ed509409a85b96ed47b7af7e7c7c6631b7` | `36adfc3e2c5290a9169b6027dbb4e9ed509409a85b96ed47b7af7e7c7c6631b7` |
| single M=250 | 69384023 | 69416525 | 32502 | +0.0468% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 143428881 | 143488701 | 59820 | +0.0417% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 304646128 | 304760902 | 114774 | +0.0377% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 62278647 | 62311545 | 32898 | +0.0528% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 131420481 | 131481596 | 61115 | +0.0465% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 279918704 | 280035149 | 116445 | +0.0416% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.216718 | 0.221505 | 0.232971 | 3.079e-05 | 1922265 | `36adfc3e2c5290a9169b6027dbb4e9ed509409a85b96ed47b7af7e7c7c6631b7` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 159284 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3518580 free=41181 live=3477399 requested_bytes=124126872`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 159284 |
| malloc count | 3518580 |
| free count | 41181 |
| live count | 3477399 |
| requested bytes | 124126872 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004558 | 0.004756 | 0.005012 | 2.610e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008861 | 0.009075 | 0.009355 | 2.758e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.91x |
| single M=1000 | 1000 | 0.017702 | 0.018535 | 0.018770 | 1.064e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.04x |

Step median ratios: single M=250->single M=500: 1.91x; single M=500->single M=1000: 2.04x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004608 | 0.004657 | 0.005128 | 2.354e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008283 | 0.008558 | 0.009047 | 8.105e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.84x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017307 | 0.018140 | 0.018977 | 2.079e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.12x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.84x; modules K=20 per=25->modules K=40 per=25: 2.12x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1922265 bytes, sha256 `36adfc3e2c5290a9169b6027dbb4e9ed509409a85b96ed47b7af7e7c7c6631b7`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000986, 0.000716, 0.000603, 0.000599, 0.000904, 0.000745, 0.000568, 0.000563, 0.000594 | 0.000563 | 0.000603 | 0.000986 | 2.141e-08 |
| self-compile | child | 0.217149, 0.232971, 0.221529, 0.230859, 0.221505, 0.216718, 0.219859, 0.220950, 0.227941 | 0.216718 | 0.221505 | 0.232971 | 3.079e-05 |
| self-compile | parent | 0.201607, 0.206265, 0.194493, 0.201616, 0.201202, 0.200766, 0.206016, 0.209443, 0.205959 | 0.194493 | 0.201616 | 0.209443 | 1.716e-05 |
| controlled-input self-compile | child | 0.217149, 0.232971, 0.221529, 0.230859, 0.221505, 0.216718, 0.219859, 0.220950, 0.227941 | 0.216718 | 0.221505 | 0.232971 | 3.079e-05 |
| controlled-input self-compile | parent | 0.233656, 0.234751, 0.224246, 0.226735, 0.211856, 0.216816, 0.212455, 0.211297, 0.215799 | 0.211297 | 0.216816 | 0.234751 | 7.642e-05 |
| single M=250 | child | 0.004756, 0.005012, 0.004561, 0.004796, 0.004558, 0.004927, 0.004936, 0.004617, 0.004658 | 0.004558 | 0.004756 | 0.005012 | 2.610e-08 |
| single M=250 | parent | 0.004606, 0.004486, 0.004548, 0.004914, 0.005038, 0.005031, 0.004829, 0.005082, 0.004948 | 0.004486 | 0.004914 | 0.005082 | 4.624e-08 |
| single M=500 | child | 0.008975, 0.008861, 0.009166, 0.009332, 0.009175, 0.009027, 0.008898, 0.009355, 0.009075 | 0.008861 | 0.009075 | 0.009355 | 2.758e-08 |
| single M=500 | parent | 0.009236, 0.009364, 0.009446, 0.009140, 0.008790, 0.009291, 0.009104, 0.009172, 0.008828 | 0.008790 | 0.009172 | 0.009446 | 4.407e-08 |
| single M=1000 | child | 0.018125, 0.018768, 0.017702, 0.018770, 0.018538, 0.018567, 0.018340, 0.018166, 0.018535 | 0.017702 | 0.018535 | 0.018770 | 1.064e-07 |
| single M=1000 | parent | 0.018137, 0.018341, 0.018110, 0.017685, 0.018003, 0.017996, 0.018432, 0.018147, 0.018303 | 0.017685 | 0.018137 | 0.018432 | 4.427e-08 |
| modules K=10 per=25 | child | 0.004641, 0.004796, 0.004608, 0.004644, 0.004778, 0.004642, 0.004657, 0.004671, 0.005128 | 0.004608 | 0.004657 | 0.005128 | 2.354e-08 |
| modules K=10 per=25 | parent | 0.004643, 0.004583, 0.004450, 0.004379, 0.004670, 0.004434, 0.004358, 0.004474, 0.004769 | 0.004358 | 0.004474 | 0.004769 | 1.816e-08 |
| modules K=20 per=25 | child | 0.008448, 0.009047, 0.009031, 0.008649, 0.008283, 0.008931, 0.008301, 0.008438, 0.008558 | 0.008283 | 0.008558 | 0.009047 | 8.105e-08 |
| modules K=20 per=25 | parent | 0.008626, 0.008594, 0.008644, 0.009053, 0.009095, 0.008692, 0.008728, 0.009113, 0.008888 | 0.008594 | 0.008728 | 0.009113 | 4.051e-08 |
| modules K=40 per=25 | child | 0.018372, 0.017986, 0.018015, 0.018140, 0.018977, 0.018545, 0.017307, 0.018239, 0.017682 | 0.017307 | 0.018140 | 0.018977 | 2.079e-07 |
| modules K=40 per=25 | parent | 0.017716, 0.017536, 0.017287, 0.018556, 0.017278, 0.017768, 0.017575, 0.018173, 0.017731 | 0.017278 | 0.017716 | 0.018556 | 1.491e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`), parent source `/tmp/talma-borrowiYrVrS/parent/current/src/compiler.talma`, parent lib `/tmp/talma-borrowiYrVrS/parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.201616 | 0.221505 | 0.019889 | +9.86% |
| controlled-input self-compile median wall time (s) | 0.216816 | 0.221505 | 0.004689 | +2.16% |
| self-compile peak RSS (KiB) | 146656 | 159284 | 12628 | +8.61% |
| own-source compiler source bytes | 879850 | 933363 | 53513 | +6.08% |
| own-source CLIF bytes | 1759195 | 1922265 | 163070 | +9.27% |
| compiler .text bytes | 369111 | 407215 | 38104 | +10.32% |
| self-compile malloc | 3249870 | 3518580 | 268710 | +8.27% |
| self-compile free | 39049 | 41181 | 2132 | +5.46% |
| self-compile live | 3210821 | 3477399 | 266578 | +8.30% |
| self-compile requested_bytes | 115466056 | 124126872 | 8660816 | +7.50% |
| single M=250 median (s) | 0.004914 | 0.004756 | -0.000158 | -3.22% |
| single M=500 median (s) | 0.009172 | 0.009075 | -0.000097 | -1.06% |
| single M=1000 median (s) | 0.018137 | 0.018535 | 0.000398 | +2.19% |
| modules K=10 per=25 median (s) | 0.004474 | 0.004657 | 0.000183 | +4.09% |
| modules K=20 per=25 median (s) | 0.008728 | 0.008558 | -0.000170 | -1.95% |
| modules K=40 per=25 median (s) | 0.017716 | 0.018140 | 0.000424 | +2.39% |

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
| literal_search | 256000000 (buffer bytes) | 0.097961 | 0.229959 | 0.092174 | 0.067292 | 0.068115 | 0.43x | 1.06x | 1.46x | 1.44x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.011129 | 0.010047 | 0.009835 | 0.009695 | 0.011560 | 1.11x | 1.13x | 1.15x | 0.96x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051421 | 0.244627 | 0.070979 | 0.045976 | 0.044498 | 0.21x | 0.72x | 1.12x | 1.16x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.082642 | 0.168729 | 0.091135 | 0.091264 | 0.092704 | 0.49x | 0.91x | 0.91x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.201611 | 0.427534 | 0.272156 | 0.253927 | 0.176036 | 0.47x | 0.74x | 0.79x | 1.15x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1922265 bytes, sha256 `36adfc3e2c5290a9169b6027dbb4e9ed509409a85b96ed47b7af7e7c7c6631b7`) |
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
| host loadavg | 1.17 1.52 1.70 2/4650 46838 |
| cpu frequency | 5506.852 MHz |
| instrument floor | 0.000592 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-borrowiYrVrS/parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent collections root | `/tmp/talma-borrowiYrVrS/parent/collections/lib` |
| parent collections tree sha256 | `76c4558e4fc86fe8b4003faebb56812421ee2372a6e58c8c603d9d0f5694f2ac` |
| parent workload root | `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006704 | 0.007681 | 0.008120 | 2.645e-07 | 0.015132 | 0.015259 | 0.015726 | 2.938e-08 | 0.006499 | 0.007068 | 0.007599 | 1.046e-07 | 0.004825 | 0.004841 | 0.005228 | 1.801e-08 | 0.005074 | 0.005149 | 0.006516 | 2.814e-07 | 0.50x | 1.09x | 1.59x | 1.49x |
| 64000000 | 0.023897 | 0.025187 | 0.026007 | 4.432e-07 | 0.056654 | 0.058063 | 0.060990 | 1.827e-06 | 0.022994 | 0.024156 | 0.025521 | 7.084e-07 | 0.016334 | 0.017906 | 0.020998 | 1.835e-06 | 0.017185 | 0.018105 | 0.019888 | 5.433e-07 | 0.43x | 1.04x | 1.41x | 1.39x |
| 256000000 | 0.096564 | 0.097961 | 0.102014 | 2.451e-06 | 0.221869 | 0.229959 | 0.232113 | 1.528e-05 | 0.090703 | 0.092174 | 0.097689 | 4.164e-06 | 0.065589 | 0.067292 | 0.071126 | 2.780e-06 | 0.067079 | 0.068115 | 0.072219 | 1.978e-06 | 0.43x | 1.06x | 1.46x | 1.44x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001539 | 0.001634 | 0.001909 | 1.495e-08 | 0.001536 | 0.001589 | 0.001704 | 4.590e-09 | 0.001519 | 0.001528 | 0.001606 | 6.385e-10 | 0.001530 | 0.001538 | 0.001742 | 4.048e-09 | 0.001655 | 0.001734 | 0.002191 | 2.702e-08 | 1.03x | 1.07x | 1.06x | 0.94x |
| 4096 | 0.003161 | 0.003191 | 0.003244 | 5.535e-10 | 0.003115 | 0.003181 | 0.004373 | 1.496e-07 | 0.002783 | 0.002893 | 0.004081 | 1.698e-07 | 0.002817 | 0.003126 | 0.003294 | 3.177e-08 | 0.003584 | 0.003713 | 0.005004 | 2.747e-07 | 1.00x | 1.10x | 1.02x | 0.86x |
| 16384 | 0.009868 | 0.011129 | 0.013438 | 1.289e-06 | 0.009834 | 0.010047 | 0.013494 | 1.840e-06 | 0.009604 | 0.009835 | 0.011323 | 2.455e-07 | 0.009633 | 0.009695 | 0.013149 | 1.206e-06 | 0.011103 | 0.011560 | 0.015140 | 1.651e-06 | 1.11x | 1.13x | 1.15x | 0.96x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003815 | 0.003860 | 0.004233 | 1.813e-08 | 0.015817 | 0.015994 | 0.016188 | 1.328e-08 | 0.005017 | 0.005123 | 0.005289 | 8.536e-09 | 0.003407 | 0.003477 | 0.003654 | 4.366e-09 | 0.003442 | 0.003462 | 0.003650 | 5.791e-09 | 0.24x | 0.75x | 1.11x | 1.11x |
| 400000 | 0.012915 | 0.013377 | 0.013691 | 8.027e-08 | 0.060969 | 0.061827 | 0.062443 | 3.017e-07 | 0.017921 | 0.018345 | 0.018670 | 4.712e-08 | 0.011352 | 0.011723 | 0.011949 | 3.595e-08 | 0.011163 | 0.011556 | 0.011860 | 4.818e-08 | 0.22x | 0.73x | 1.14x | 1.16x |
| 1600000 | 0.050766 | 0.051421 | 0.052136 | 1.491e-07 | 0.243115 | 0.244627 | 0.247198 | 1.388e-06 | 0.070236 | 0.070979 | 0.071807 | 3.232e-07 | 0.044889 | 0.045976 | 0.047045 | 4.907e-07 | 0.043663 | 0.044498 | 0.044864 | 1.932e-07 | 0.21x | 0.72x | 1.12x | 1.16x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005486 | 0.006025 | 0.006337 | 6.436e-08 | 0.011007 | 0.011551 | 0.012500 | 2.408e-07 | 0.006424 | 0.006712 | 0.007685 | 1.218e-07 | 0.006696 | 0.006852 | 0.007409 | 5.095e-08 | 0.006188 | 0.006706 | 0.006875 | 5.886e-08 | 0.52x | 0.90x | 0.88x | 0.90x |
| 2000000 | 0.020594 | 0.020865 | 0.021642 | 8.806e-08 | 0.042323 | 0.042827 | 0.043077 | 5.779e-08 | 0.022632 | 0.023261 | 0.024229 | 2.130e-07 | 0.022817 | 0.023462 | 0.023839 | 7.489e-08 | 0.023361 | 0.023721 | 0.024871 | 1.767e-07 | 0.49x | 0.90x | 0.89x | 0.88x |
| 8000000 | 0.081482 | 0.082642 | 0.083656 | 3.168e-07 | 0.168197 | 0.168729 | 0.169538 | 2.064e-07 | 0.090132 | 0.091135 | 0.091896 | 2.637e-07 | 0.090585 | 0.091264 | 0.092182 | 2.943e-07 | 0.090805 | 0.092704 | 0.093910 | 8.417e-07 | 0.49x | 0.91x | 0.91x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008109 | 0.008396 | 0.009172 | 9.018e-08 | 0.019906 | 0.020665 | 0.021035 | 1.506e-07 | 0.012780 | 0.013481 | 0.014192 | 1.186e-07 | 0.012335 | 0.012484 | 0.012684 | 1.256e-08 | 0.007059 | 0.007163 | 0.007801 | 7.094e-08 | 0.41x | 0.62x | 0.67x | 1.17x |
| 800000 | 0.035463 | 0.037750 | 0.041716 | 3.466e-06 | 0.087506 | 0.090421 | 0.091500 | 1.685e-06 | 0.056121 | 0.057337 | 0.059215 | 6.603e-07 | 0.053225 | 0.054098 | 0.054912 | 3.334e-07 | 0.031687 | 0.032189 | 0.034135 | 8.285e-07 | 0.42x | 0.66x | 0.70x | 1.17x |
| 3200000 | 0.183606 | 0.201611 | 0.215406 | 7.193e-05 | 0.401660 | 0.427534 | 0.440149 | 1.638e-04 | 0.264995 | 0.272156 | 0.289489 | 5.384e-05 | 0.248989 | 0.253927 | 0.280758 | 8.297e-05 | 0.162111 | 0.176036 | 0.187877 | 4.794e-05 | 0.47x | 0.74x | 0.79x | 1.15x |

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
| empty-process floor | control | control | 0.000961, 0.000956, 0.000939, 0.001063, 0.000918, 0.000854, 0.000661, 0.000592, 0.000660 | 0.000592 | 0.000918 | 0.001063 | 2.440e-08 |
| literal_search | 16000000 | talma | 0.008120, 0.007950, 0.007681, 0.007994, 0.007074, 0.007763, 0.006897, 0.006969, 0.006704 | 0.006704 | 0.007681 | 0.008120 | 2.645e-07 |
| literal_search | 16000000 | talma-parent | 0.007059, 0.007558, 0.006842, 0.006566, 0.007526, 0.006990, 0.007348, 0.007298, 0.007522 | 0.006566 | 0.007298 | 0.007558 | 1.070e-07 |
| literal_search | 16000000 | c0 | 0.015132, 0.015216, 0.015384, 0.015172, 0.015726, 0.015446, 0.015355, 0.015259, 0.015237 | 0.015132 | 0.015259 | 0.015726 | 2.938e-08 |
| literal_search | 16000000 | c2 | 0.007154, 0.006737, 0.006499, 0.007599, 0.006630, 0.007069, 0.006763, 0.007068, 0.007211 | 0.006499 | 0.007068 | 0.007599 | 1.046e-07 |
| literal_search | 16000000 | clang | 0.004841, 0.005228, 0.005076, 0.004939, 0.004837, 0.004829, 0.004834, 0.004825, 0.004851 | 0.004825 | 0.004841 | 0.005228 | 1.801e-08 |
| literal_search | 16000000 | rust | 0.005127, 0.005081, 0.006152, 0.005080, 0.005074, 0.006516, 0.005933, 0.005189, 0.005149 | 0.005074 | 0.005149 | 0.006516 | 2.814e-07 |
| literal_search | 64000000 | talma | 0.026007, 0.025291, 0.023897, 0.025204, 0.025476, 0.024817, 0.024044, 0.025187, 0.024300 | 0.023897 | 0.025187 | 0.026007 | 4.432e-07 |
| literal_search | 64000000 | talma-parent | 0.026307, 0.026069, 0.025442, 0.024805, 0.024233, 0.025364, 0.024330, 0.023488, 0.024338 | 0.023488 | 0.024805 | 0.026307 | 7.706e-07 |
| literal_search | 64000000 | c0 | 0.058063, 0.058220, 0.059426, 0.057256, 0.057991, 0.060990, 0.056661, 0.056654, 0.059439 | 0.056654 | 0.058063 | 0.060990 | 1.827e-06 |
| literal_search | 64000000 | c2 | 0.025521, 0.024843, 0.022994, 0.023246, 0.025101, 0.023370, 0.023587, 0.024156, 0.024341 | 0.022994 | 0.024156 | 0.025521 | 7.084e-07 |
| literal_search | 64000000 | clang | 0.017194, 0.017744, 0.019625, 0.019094, 0.020998, 0.018080, 0.017906, 0.017168, 0.016334 | 0.016334 | 0.017906 | 0.020998 | 1.835e-06 |
| literal_search | 64000000 | rust | 0.018105, 0.019888, 0.017878, 0.017940, 0.018487, 0.018469, 0.017185, 0.017743, 0.018937 | 0.017185 | 0.018105 | 0.019888 | 5.433e-07 |
| literal_search | 256000000 | talma | 0.098455, 0.099145, 0.102014, 0.097218, 0.096597, 0.096564, 0.097978, 0.097961, 0.097712 | 0.096564 | 0.097961 | 0.102014 | 2.451e-06 |
| literal_search | 256000000 | talma-parent | 0.099436, 0.100724, 0.097838, 0.098156, 0.097147, 0.097529, 0.098350, 0.097599, 0.098443 | 0.097147 | 0.098156 | 0.100724 | 1.090e-06 |
| literal_search | 256000000 | c0 | 0.229959, 0.232113, 0.231641, 0.221869, 0.230589, 0.223792, 0.230474, 0.224222, 0.223205 | 0.221869 | 0.229959 | 0.232113 | 1.528e-05 |
| literal_search | 256000000 | c2 | 0.090703, 0.091752, 0.093758, 0.093762, 0.097689, 0.091615, 0.092437, 0.092174, 0.090715 | 0.090703 | 0.092174 | 0.097689 | 4.164e-06 |
| literal_search | 256000000 | clang | 0.065622, 0.065932, 0.067292, 0.066983, 0.071126, 0.068859, 0.065589, 0.067456, 0.067879 | 0.065589 | 0.067292 | 0.071126 | 2.780e-06 |
| literal_search | 256000000 | rust | 0.067079, 0.068769, 0.068839, 0.069178, 0.072219, 0.067884, 0.067673, 0.068115, 0.067983 | 0.067079 | 0.068115 | 0.072219 | 1.978e-06 |
| dir_walk | 1024 | talma | 0.001685, 0.001634, 0.001841, 0.001909, 0.001778, 0.001588, 0.001595, 0.001585, 0.001539 | 0.001539 | 0.001634 | 0.001909 | 1.495e-08 |
| dir_walk | 1024 | talma-parent | 0.001556, 0.001564, 0.001544, 0.001544, 0.001538, 0.001539, 0.001527, 0.001531, 0.001528 | 0.001527 | 0.001539 | 0.001564 | 1.388e-10 |
| dir_walk | 1024 | c0 | 0.001547, 0.001697, 0.001593, 0.001536, 0.001691, 0.001541, 0.001704, 0.001589, 0.001550 | 0.001536 | 0.001589 | 0.001704 | 4.590e-09 |
| dir_walk | 1024 | c2 | 0.001536, 0.001606, 0.001547, 0.001524, 0.001527, 0.001528, 0.001519, 0.001530, 0.001524 | 0.001519 | 0.001528 | 0.001606 | 6.385e-10 |
| dir_walk | 1024 | clang | 0.001559, 0.001537, 0.001530, 0.001742, 0.001566, 0.001535, 0.001538, 0.001542, 0.001535 | 0.001530 | 0.001538 | 0.001742 | 4.048e-09 |
| dir_walk | 1024 | rust | 0.001740, 0.001712, 0.001713, 0.001711, 0.002191, 0.001655, 0.001734, 0.001996, 0.001809 | 0.001655 | 0.001734 | 0.002191 | 2.702e-08 |
| dir_walk | 4096 | talma | 0.003166, 0.003189, 0.003244, 0.003161, 0.003191, 0.003201, 0.003193, 0.003213, 0.003181 | 0.003161 | 0.003191 | 0.003244 | 5.535e-10 |
| dir_walk | 4096 | talma-parent | 0.003183, 0.003148, 0.004459, 0.003312, 0.003248, 0.003218, 0.003205, 0.003732, 0.003182 | 0.003148 | 0.003218 | 0.004459 | 1.657e-07 |
| dir_walk | 4096 | c0 | 0.003188, 0.003115, 0.003129, 0.004373, 0.003234, 0.003181, 0.003150, 0.003539, 0.003118 | 0.003115 | 0.003181 | 0.004373 | 1.496e-07 |
| dir_walk | 4096 | c2 | 0.002870, 0.002893, 0.004081, 0.002912, 0.003496, 0.002806, 0.002783, 0.002910, 0.002844 | 0.002783 | 0.002893 | 0.004081 | 1.698e-07 |
| dir_walk | 4096 | clang | 0.002863, 0.003141, 0.002817, 0.003126, 0.002925, 0.002818, 0.003210, 0.003294, 0.003218 | 0.002817 | 0.003126 | 0.003294 | 3.177e-08 |
| dir_walk | 4096 | rust | 0.004838, 0.005004, 0.003713, 0.003639, 0.003584, 0.003600, 0.004258, 0.003612, 0.003941 | 0.003584 | 0.003713 | 0.005004 | 2.747e-07 |
| dir_walk | 16384 | talma | 0.013438, 0.011129, 0.011028, 0.009868, 0.012401, 0.009963, 0.009904, 0.011486, 0.011432 | 0.009868 | 0.011129 | 0.013438 | 1.289e-06 |
| dir_walk | 16384 | talma-parent | 0.012044, 0.011893, 0.010339, 0.012152, 0.009974, 0.009883, 0.014055, 0.009800, 0.009833 | 0.009800 | 0.010339 | 0.014055 | 1.998e-06 |
| dir_walk | 16384 | c0 | 0.010076, 0.010047, 0.009906, 0.009857, 0.013494, 0.009931, 0.009834, 0.012921, 0.010135 | 0.009834 | 0.010047 | 0.013494 | 1.840e-06 |
| dir_walk | 16384 | c2 | 0.009835, 0.009764, 0.009893, 0.009714, 0.011323, 0.009655, 0.009604, 0.010085, 0.010030 | 0.009604 | 0.009835 | 0.011323 | 2.455e-07 |
| dir_walk | 16384 | clang | 0.010729, 0.009633, 0.009651, 0.013149, 0.009652, 0.009637, 0.009837, 0.009698, 0.009695 | 0.009633 | 0.009695 | 0.013149 | 1.206e-06 |
| dir_walk | 16384 | rust | 0.013561, 0.011894, 0.011332, 0.011103, 0.012340, 0.011560, 0.011208, 0.011242, 0.015140 | 0.011103 | 0.011560 | 0.015140 | 1.651e-06 |
| json_filter | 100000 | talma | 0.004061, 0.003964, 0.003860, 0.003830, 0.003822, 0.003815, 0.003815, 0.004233, 0.003909 | 0.003815 | 0.003860 | 0.004233 | 1.813e-08 |
| json_filter | 100000 | talma-parent | 0.003950, 0.003875, 0.003828, 0.004012, 0.003924, 0.004002, 0.003874, 0.003847, 0.003871 | 0.003828 | 0.003875 | 0.004012 | 3.933e-09 |
| json_filter | 100000 | c0 | 0.015994, 0.015817, 0.015927, 0.016003, 0.016096, 0.016188, 0.015959, 0.015908, 0.016162 | 0.015817 | 0.015994 | 0.016188 | 1.328e-08 |
| json_filter | 100000 | c2 | 0.005085, 0.005054, 0.005035, 0.005017, 0.005250, 0.005127, 0.005123, 0.005217, 0.005289 | 0.005017 | 0.005123 | 0.005289 | 8.536e-09 |
| json_filter | 100000 | clang | 0.003654, 0.003407, 0.003539, 0.003513, 0.003500, 0.003465, 0.003449, 0.003477, 0.003469 | 0.003407 | 0.003477 | 0.003654 | 4.366e-09 |
| json_filter | 100000 | rust | 0.003458, 0.003462, 0.003452, 0.003650, 0.003510, 0.003462, 0.003442, 0.003636, 0.003470 | 0.003442 | 0.003462 | 0.003650 | 5.791e-09 |
| json_filter | 400000 | talma | 0.013687, 0.013456, 0.013004, 0.013064, 0.013691, 0.013346, 0.013650, 0.012915, 0.013377 | 0.012915 | 0.013377 | 0.013691 | 8.027e-08 |
| json_filter | 400000 | talma-parent | 0.013344, 0.013258, 0.013075, 0.013009, 0.013271, 0.013000, 0.013129, 0.013284, 0.013081 | 0.013000 | 0.013129 | 0.013344 | 1.489e-08 |
| json_filter | 400000 | c0 | 0.060969, 0.061595, 0.061218, 0.061085, 0.062408, 0.062353, 0.062443, 0.061827, 0.062027 | 0.060969 | 0.061827 | 0.062443 | 3.017e-07 |
| json_filter | 400000 | c2 | 0.017921, 0.018391, 0.018277, 0.018390, 0.017953, 0.018370, 0.018345, 0.018670, 0.018275 | 0.017921 | 0.018345 | 0.018670 | 4.712e-08 |
| json_filter | 400000 | clang | 0.011520, 0.011839, 0.011606, 0.011949, 0.011679, 0.011723, 0.011865, 0.011934, 0.011352 | 0.011352 | 0.011723 | 0.011949 | 3.595e-08 |
| json_filter | 400000 | rust | 0.011489, 0.011860, 0.011556, 0.011337, 0.011559, 0.011828, 0.011787, 0.011471, 0.011163 | 0.011163 | 0.011556 | 0.011860 | 4.818e-08 |
| json_filter | 1600000 | talma | 0.051219, 0.051571, 0.050766, 0.051556, 0.052136, 0.051425, 0.051421, 0.051389, 0.050835 | 0.050766 | 0.051421 | 0.052136 | 1.491e-07 |
| json_filter | 1600000 | talma-parent | 0.050727, 0.051210, 0.051914, 0.050702, 0.050537, 0.051171, 0.051521, 0.050875, 0.052003 | 0.050537 | 0.051171 | 0.052003 | 2.526e-07 |
| json_filter | 1600000 | c0 | 0.244198, 0.243710, 0.247198, 0.244627, 0.245523, 0.246077, 0.244677, 0.243115, 0.244397 | 0.243115 | 0.244627 | 0.247198 | 1.388e-06 |
| json_filter | 1600000 | c2 | 0.070255, 0.071807, 0.071674, 0.071228, 0.070979, 0.070345, 0.071345, 0.070236, 0.070711 | 0.070236 | 0.070979 | 0.071807 | 3.232e-07 |
| json_filter | 1600000 | clang | 0.046621, 0.046323, 0.045234, 0.044889, 0.045609, 0.046917, 0.045805, 0.045976, 0.047045 | 0.044889 | 0.045976 | 0.047045 | 4.907e-07 |
| json_filter | 1600000 | rust | 0.044864, 0.044730, 0.044485, 0.044498, 0.044542, 0.043683, 0.043876, 0.044687, 0.043663 | 0.043663 | 0.044498 | 0.044864 | 1.932e-07 |
| expr_interp | 500000 | talma | 0.006098, 0.005986, 0.006067, 0.005562, 0.006337, 0.005486, 0.006088, 0.006025, 0.006008 | 0.005486 | 0.006025 | 0.006337 | 6.436e-08 |
| expr_interp | 500000 | talma-parent | 0.005648, 0.006119, 0.006427, 0.005940, 0.006048, 0.006172, 0.005870, 0.006169, 0.005752 | 0.005648 | 0.006048 | 0.006427 | 5.117e-08 |
| expr_interp | 500000 | c0 | 0.012500, 0.011449, 0.011635, 0.011495, 0.011026, 0.011007, 0.012403, 0.011691, 0.011551 | 0.011007 | 0.011551 | 0.012500 | 2.408e-07 |
| expr_interp | 500000 | c2 | 0.006537, 0.006832, 0.007685, 0.006830, 0.006565, 0.006712, 0.006595, 0.006424, 0.006731 | 0.006424 | 0.006712 | 0.007685 | 1.218e-07 |
| expr_interp | 500000 | clang | 0.007028, 0.007409, 0.006976, 0.006760, 0.006719, 0.006696, 0.006852, 0.006726, 0.007135 | 0.006696 | 0.006852 | 0.007409 | 5.095e-08 |
| expr_interp | 500000 | rust | 0.006744, 0.006189, 0.006785, 0.006787, 0.006491, 0.006542, 0.006706, 0.006188, 0.006875 | 0.006188 | 0.006706 | 0.006875 | 5.886e-08 |
| expr_interp | 2000000 | talma | 0.020594, 0.020723, 0.020836, 0.020654, 0.021107, 0.020984, 0.020865, 0.021642, 0.021011 | 0.020594 | 0.020865 | 0.021642 | 8.806e-08 |
| expr_interp | 2000000 | talma-parent | 0.020973, 0.020744, 0.021000, 0.020726, 0.021142, 0.021300, 0.021291, 0.021414, 0.021155 | 0.020726 | 0.021142 | 0.021414 | 5.222e-08 |
| expr_interp | 2000000 | c0 | 0.042974, 0.042412, 0.042764, 0.042645, 0.042827, 0.043077, 0.042940, 0.042868, 0.042323 | 0.042323 | 0.042827 | 0.043077 | 5.779e-08 |
| expr_interp | 2000000 | c2 | 0.023868, 0.022632, 0.023096, 0.023432, 0.023225, 0.024229, 0.023906, 0.023261, 0.023226 | 0.022632 | 0.023261 | 0.024229 | 2.130e-07 |
| expr_interp | 2000000 | clang | 0.023462, 0.023553, 0.023230, 0.023510, 0.023376, 0.023839, 0.022817, 0.023593, 0.023212 | 0.022817 | 0.023462 | 0.023839 | 7.489e-08 |
| expr_interp | 2000000 | rust | 0.023361, 0.023630, 0.023983, 0.023753, 0.024871, 0.023478, 0.023721, 0.023636, 0.024039 | 0.023361 | 0.023721 | 0.024871 | 1.767e-07 |
| expr_interp | 8000000 | talma | 0.082424, 0.082647, 0.081482, 0.082423, 0.082642, 0.082302, 0.083656, 0.082838, 0.083126 | 0.081482 | 0.082642 | 0.083656 | 3.168e-07 |
| expr_interp | 8000000 | talma-parent | 0.082979, 0.083505, 0.082478, 0.082493, 0.081968, 0.082854, 0.082485, 0.082449, 0.082021 | 0.081968 | 0.082485 | 0.083505 | 2.023e-07 |
| expr_interp | 8000000 | c0 | 0.169048, 0.168731, 0.168414, 0.168197, 0.168729, 0.169538, 0.168296, 0.168626, 0.169469 | 0.168197 | 0.168729 | 0.169538 | 2.064e-07 |
| expr_interp | 8000000 | c2 | 0.091133, 0.090132, 0.091135, 0.091392, 0.091013, 0.091877, 0.091896, 0.091636, 0.091003 | 0.090132 | 0.091135 | 0.091896 | 2.637e-07 |
| expr_interp | 8000000 | clang | 0.091018, 0.091078, 0.090791, 0.092182, 0.092133, 0.090585, 0.091845, 0.091264, 0.091469 | 0.090585 | 0.091264 | 0.092182 | 2.943e-07 |
| expr_interp | 8000000 | rust | 0.090805, 0.091702, 0.092704, 0.092700, 0.093457, 0.092492, 0.093910, 0.093561, 0.093111 | 0.090805 | 0.092704 | 0.093910 | 8.417e-07 |
| sort_map | 200000 | talma | 0.008391, 0.008500, 0.008658, 0.008396, 0.008116, 0.008438, 0.008109, 0.009172, 0.008346 | 0.008109 | 0.008396 | 0.009172 | 9.018e-08 |
| sort_map | 200000 | talma-parent | 0.008411, 0.008470, 0.008506, 0.009012, 0.009014, 0.008378, 0.009049, 0.008367, 0.008139 | 0.008139 | 0.008470 | 0.009049 | 1.022e-07 |
| sort_map | 200000 | c0 | 0.020706, 0.019906, 0.019976, 0.019978, 0.020753, 0.020698, 0.020552, 0.020665, 0.021035 | 0.019906 | 0.020665 | 0.021035 | 1.506e-07 |
| sort_map | 200000 | c2 | 0.013434, 0.013481, 0.013515, 0.013602, 0.013575, 0.013453, 0.014192, 0.013273, 0.012780 | 0.012780 | 0.013481 | 0.014192 | 1.186e-07 |
| sort_map | 200000 | clang | 0.012388, 0.012435, 0.012484, 0.012417, 0.012659, 0.012335, 0.012504, 0.012554, 0.012684 | 0.012335 | 0.012484 | 0.012684 | 1.256e-08 |
| sort_map | 200000 | rust | 0.007059, 0.007397, 0.007163, 0.007138, 0.007113, 0.007098, 0.007801, 0.007670, 0.007570 | 0.007059 | 0.007163 | 0.007801 | 7.094e-08 |
| sort_map | 800000 | talma | 0.035687, 0.041716, 0.036833, 0.037750, 0.038317, 0.038906, 0.038868, 0.035463, 0.036256 | 0.035463 | 0.037750 | 0.041716 | 3.466e-06 |
| sort_map | 800000 | talma-parent | 0.038362, 0.036435, 0.038689, 0.038483, 0.035109, 0.036411, 0.038190, 0.036540, 0.038665 | 0.035109 | 0.038190 | 0.038689 | 1.541e-06 |
| sort_map | 800000 | c0 | 0.090049, 0.090465, 0.087506, 0.090421, 0.087771, 0.090463, 0.091079, 0.090070, 0.091500 | 0.087506 | 0.090421 | 0.091500 | 1.685e-06 |
| sort_map | 800000 | c2 | 0.057337, 0.057292, 0.058416, 0.057154, 0.057356, 0.057271, 0.059215, 0.057483, 0.056121 | 0.056121 | 0.057337 | 0.059215 | 6.603e-07 |
| sort_map | 800000 | clang | 0.053916, 0.054706, 0.053225, 0.054912, 0.054579, 0.053917, 0.054600, 0.053279, 0.054098 | 0.053225 | 0.054098 | 0.054912 | 3.334e-07 |
| sort_map | 800000 | rust | 0.031804, 0.033342, 0.034135, 0.034095, 0.032189, 0.031970, 0.032283, 0.031687, 0.032165 | 0.031687 | 0.032189 | 0.034135 | 8.285e-07 |
| sort_map | 3200000 | talma | 0.215406, 0.204183, 0.197443, 0.201768, 0.201611, 0.197987, 0.211294, 0.183606, 0.200178 | 0.183606 | 0.201611 | 0.215406 | 7.193e-05 |
| sort_map | 3200000 | talma-parent | 0.192195, 0.204651, 0.181123, 0.191690, 0.186998, 0.207711, 0.181469, 0.238661, 0.224301 | 0.181123 | 0.192195 | 0.238661 | 3.507e-04 |
| sort_map | 3200000 | c0 | 0.401660, 0.432622, 0.440149, 0.416344, 0.430534, 0.404457, 0.427534, 0.433680, 0.415576 | 0.401660 | 0.427534 | 0.440149 | 1.638e-04 |
| sort_map | 3200000 | c2 | 0.264995, 0.272156, 0.271442, 0.268552, 0.274464, 0.274750, 0.289489, 0.284839, 0.270962 | 0.264995 | 0.272156 | 0.289489 | 5.384e-05 |
| sort_map | 3200000 | clang | 0.253927, 0.280758, 0.254404, 0.254342, 0.252237, 0.253824, 0.262898, 0.251773, 0.248989 | 0.248989 | 0.253927 | 0.280758 | 8.297e-05 |
| sort_map | 3200000 | rust | 0.173489, 0.187877, 0.162111, 0.181887, 0.176036, 0.182442, 0.174190, 0.174266, 0.180068 | 0.162111 | 0.176036 | 0.187877 | 4.794e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007298 | 0.007681 | 0.000383 | +5.25% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024805 | 0.025187 | 0.000382 | +1.54% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.098156 | 0.097961 | -0.000195 | -0.20% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001539 | 0.001634 | 0.000095 | +6.17% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003218 | 0.003191 | -0.000027 | -0.84% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010339 | 0.011129 | 0.000790 | +7.64% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003875 | 0.003860 | -0.000015 | -0.39% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013129 | 0.013377 | 0.000248 | +1.89% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051171 | 0.051421 | 0.000250 | +0.49% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006048 | 0.006025 | -0.000023 | -0.38% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.021142 | 0.020865 | -0.000277 | -1.31% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.082485 | 0.082642 | 0.000157 | +0.19% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008470 | 0.008396 | -0.000074 | -0.87% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038190 | 0.037750 | -0.000440 | -1.15% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.192195 | 0.201611 | 0.009416 | +4.90% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.28x; 64000000->256000000: 3.89x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.95x; 4096->16384: 3.49x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.47x; 400000->1600000: 3.84x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.46x; 2000000->8000000: 3.96x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.50x; 800000->3200000: 5.34x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251444 | 251384 | 251728 | 252064 | 251760 | 252300 |
| dir_walk | 16384 | 20776 | 20776 | 20776 | 20776 | 20776 | 20784 |
| json_filter | 1600000 | 107296 | 107224 | 107796 | 107556 | 107552 | 108164 |
| expr_interp | 8000000 | 501508 | 501432 | 501760 | 501760 | 502056 | 502356 |
| sort_map | 3200000 | 26504 | 26508 | 26764 | 26992 | 26760 | 27388 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 51048 | 51040 | -8 |
| dir_walk | 321920 | 321912 | -8 | 78536 | 78536 | 0 |
| json_filter | 28712 | 28704 | -8 | 51208 | 51200 | -8 |
| expr_interp | 23576 | 23568 | -8 | 46672 | 46672 | 0 |
| sort_map | 23592 | 23584 | -8 | 46944 | 46928 | -16 |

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
| literal_search | 256000000 (buffer bytes) | 0.355822 | 0.085060 | 0.092174 | 0.067292 | 3.86x | 5.29x | 4.18x | 3.63x | 1.25x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.011059 | 0.011240 | 0.009835 | 0.009695 | 1.12x | 1.14x | 0.98x | 0.99x | 0.97x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.155979 | 0.054038 | 0.070979 | 0.045976 | 2.20x | 3.39x | 2.89x | 3.03x | 1.21x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.366591 | 0.098980 | 0.091135 | 0.091264 | 4.02x | 4.02x | 3.70x | 4.44x | 1.07x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.355502 | 0.275866 | 0.272156 | 0.253927 | 1.31x | 1.40x | 1.29x | 1.76x | 1.57x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.023722 | 0.024258 | 0.024724 | 9.707e-08 | 0.006008 | 0.006401 | 0.007941 | 4.833e-07 | 3.43x | 5.01x | 3.79x | 3.16x | 1.24x |
| 64000000 | 0.089636 | 0.091628 | 0.093894 | 1.850e-06 | 0.020714 | 0.023239 | 0.025067 | 2.029e-06 | 3.79x | 5.12x | 3.94x | 3.64x | 1.28x |
| 256000000 | 0.354041 | 0.355822 | 0.362520 | 6.385e-06 | 0.083077 | 0.085060 | 0.085808 | 1.191e-06 | 3.86x | 5.29x | 4.18x | 3.63x | 1.25x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001587 | 0.001611 | 0.001831 | 5.111e-09 | 0.001698 | 0.001716 | 0.002324 | 3.691e-08 | 1.05x | 1.05x | 0.94x | 0.99x | 0.99x |
| 4096 | 0.003342 | 0.003381 | 0.004885 | 2.636e-07 | 0.003545 | 0.003694 | 0.005203 | 3.388e-07 | 1.17x | 1.08x | 0.92x | 1.06x | 0.99x |
| 16384 | 0.010543 | 0.011059 | 0.016316 | 2.951e-06 | 0.011107 | 0.011240 | 0.014734 | 1.599e-06 | 1.12x | 1.14x | 0.98x | 0.99x | 0.97x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.010148 | 0.010302 | 0.010479 | 9.076e-09 | 0.004072 | 0.004150 | 0.004295 | 5.599e-09 | 2.01x | 2.96x | 2.48x | 2.67x | 1.20x |
| 400000 | 0.038824 | 0.039658 | 0.040189 | 1.794e-07 | 0.013840 | 0.014143 | 0.014502 | 4.037e-08 | 2.16x | 3.38x | 2.80x | 2.96x | 1.22x |
| 1600000 | 0.154984 | 0.155979 | 0.156181 | 1.572e-07 | 0.053715 | 0.054038 | 0.054246 | 3.434e-08 | 2.20x | 3.39x | 2.89x | 3.03x | 1.21x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.023595 | 0.023923 | 0.023975 | 1.309e-08 | 0.006845 | 0.007255 | 0.007382 | 2.162e-08 | 3.56x | 3.49x | 3.30x | 3.97x | 1.08x |
| 2000000 | 0.092000 | 0.092162 | 0.092719 | 6.255e-08 | 0.024817 | 0.025320 | 0.025974 | 8.952e-08 | 3.96x | 3.93x | 3.64x | 4.42x | 1.07x |
| 8000000 | 0.365512 | 0.366591 | 0.367550 | 3.599e-07 | 0.097280 | 0.098980 | 0.100901 | 1.032e-06 | 4.02x | 4.02x | 3.70x | 4.44x | 1.07x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.011312 | 0.011642 | 0.012503 | 1.581e-07 | 0.013350 | 0.013464 | 0.013784 | 2.104e-08 | 0.86x | 0.93x | 0.86x | 1.39x | 1.88x |
| 800000 | 0.055007 | 0.055329 | 0.060144 | 3.439e-06 | 0.057271 | 0.057769 | 0.058710 | 1.765e-07 | 0.96x | 1.02x | 0.96x | 1.47x | 1.79x |
| 3200000 | 0.324209 | 0.355502 | 0.435967 | 8.772e-04 | 0.266636 | 0.275866 | 0.283167 | 2.725e-05 | 1.31x | 1.40x | 1.29x | 1.76x | 1.57x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.023722, 0.023861, 0.024078, 0.024258, 0.024520, 0.024476, 0.024486, 0.024152, 0.024724 | 0.023722 | 0.024258 | 0.024724 | 9.707e-08 |
| literal_search | 16000000 | rust-safe | 0.006282, 0.006008, 0.006516, 0.006640, 0.006249, 0.007941, 0.007895, 0.006061, 0.006401 | 0.006008 | 0.006401 | 0.007941 | 4.833e-07 |
| literal_search | 64000000 | talma-safe | 0.090665, 0.089636, 0.093894, 0.093848, 0.091628, 0.091481, 0.092189, 0.092992, 0.091054 | 0.089636 | 0.091628 | 0.093894 | 1.850e-06 |
| literal_search | 64000000 | rust-safe | 0.024294, 0.025067, 0.022355, 0.023639, 0.023239, 0.020835, 0.024223, 0.020714, 0.022831 | 0.020714 | 0.023239 | 0.025067 | 2.029e-06 |
| literal_search | 256000000 | talma-safe | 0.355822, 0.354041, 0.354324, 0.358577, 0.355727, 0.358748, 0.362520, 0.356076, 0.355607 | 0.354041 | 0.355822 | 0.362520 | 6.385e-06 |
| literal_search | 256000000 | rust-safe | 0.083263, 0.085523, 0.085807, 0.083077, 0.085060, 0.085712, 0.083914, 0.085808, 0.083631 | 0.083077 | 0.085060 | 0.085808 | 1.191e-06 |
| dir_walk | 1024 | talma-safe | 0.001611, 0.001592, 0.001613, 0.001831, 0.001636, 0.001609, 0.001600, 0.001587, 0.001612 | 0.001587 | 0.001611 | 0.001831 | 5.111e-09 |
| dir_walk | 1024 | rust-safe | 0.001717, 0.001702, 0.001698, 0.001698, 0.002324, 0.001814, 0.001865, 0.001716, 0.001705 | 0.001698 | 0.001716 | 0.002324 | 3.691e-08 |
| dir_walk | 4096 | talma-safe | 0.003641, 0.004270, 0.003405, 0.003360, 0.003369, 0.003375, 0.004885, 0.003381, 0.003342 | 0.003342 | 0.003381 | 0.004885 | 2.636e-07 |
| dir_walk | 4096 | rust-safe | 0.003545, 0.003628, 0.003621, 0.004874, 0.003743, 0.003694, 0.003697, 0.005203, 0.003669 | 0.003545 | 0.003694 | 0.005203 | 3.388e-07 |
| dir_walk | 16384 | talma-safe | 0.010625, 0.016316, 0.010543, 0.011393, 0.010706, 0.011059, 0.011239, 0.012000, 0.010690 | 0.010543 | 0.011059 | 0.016316 | 2.951e-06 |
| dir_walk | 16384 | rust-safe | 0.011146, 0.014734, 0.013710, 0.011240, 0.011395, 0.011113, 0.011107, 0.011989, 0.011130 | 0.011107 | 0.011240 | 0.014734 | 1.599e-06 |
| json_filter | 100000 | talma-safe | 0.010304, 0.010148, 0.010259, 0.010394, 0.010186, 0.010328, 0.010250, 0.010302, 0.010479 | 0.010148 | 0.010302 | 0.010479 | 9.076e-09 |
| json_filter | 100000 | rust-safe | 0.004156, 0.004270, 0.004258, 0.004104, 0.004133, 0.004134, 0.004150, 0.004072, 0.004295 | 0.004072 | 0.004150 | 0.004295 | 5.599e-09 |
| json_filter | 400000 | talma-safe | 0.039676, 0.039796, 0.039178, 0.039526, 0.038824, 0.038956, 0.039658, 0.040189, 0.039878 | 0.038824 | 0.039658 | 0.040189 | 1.794e-07 |
| json_filter | 400000 | rust-safe | 0.014232, 0.014143, 0.014137, 0.014499, 0.013998, 0.014122, 0.014502, 0.014190, 0.013840 | 0.013840 | 0.014143 | 0.014502 | 4.037e-08 |
| json_filter | 1600000 | talma-safe | 0.155346, 0.155552, 0.156145, 0.156181, 0.155979, 0.155640, 0.156137, 0.154984, 0.156025 | 0.154984 | 0.155979 | 0.156181 | 1.572e-07 |
| json_filter | 1600000 | rust-safe | 0.053866, 0.054204, 0.053844, 0.054194, 0.054246, 0.053994, 0.054239, 0.054038, 0.053715 | 0.053715 | 0.054038 | 0.054246 | 3.434e-08 |
| expr_interp | 500000 | talma-safe | 0.023967, 0.023923, 0.023894, 0.023975, 0.023595, 0.023862, 0.023967, 0.023808, 0.023950 | 0.023595 | 0.023923 | 0.023975 | 1.309e-08 |
| expr_interp | 500000 | rust-safe | 0.006845, 0.007223, 0.007260, 0.007317, 0.007255, 0.007382, 0.007159, 0.007147, 0.007305 | 0.006845 | 0.007255 | 0.007382 | 2.162e-08 |
| expr_interp | 2000000 | talma-safe | 0.092162, 0.092103, 0.092639, 0.092000, 0.092193, 0.092008, 0.092719, 0.092347, 0.092081 | 0.092000 | 0.092162 | 0.092719 | 6.255e-08 |
| expr_interp | 2000000 | rust-safe | 0.025523, 0.025974, 0.025471, 0.025304, 0.025440, 0.025257, 0.025320, 0.024817, 0.025089 | 0.024817 | 0.025320 | 0.025974 | 8.952e-08 |
| expr_interp | 8000000 | talma-safe | 0.366572, 0.366950, 0.365757, 0.365512, 0.367550, 0.366981, 0.366591, 0.366551, 0.367015 | 0.365512 | 0.366591 | 0.367550 | 3.599e-07 |
| expr_interp | 8000000 | rust-safe | 0.098340, 0.098980, 0.098518, 0.100214, 0.099633, 0.097280, 0.100901, 0.099416, 0.098677 | 0.097280 | 0.098980 | 0.100901 | 1.032e-06 |
| sort_map | 200000 | talma-safe | 0.011657, 0.011422, 0.012503, 0.011937, 0.011312, 0.011366, 0.011642, 0.011364, 0.012216 | 0.011312 | 0.011642 | 0.012503 | 1.581e-07 |
| sort_map | 200000 | rust-safe | 0.013437, 0.013405, 0.013668, 0.013630, 0.013409, 0.013673, 0.013350, 0.013784, 0.013464 | 0.013350 | 0.013464 | 0.013784 | 2.104e-08 |
| sort_map | 800000 | talma-safe | 0.055849, 0.055267, 0.059320, 0.060144, 0.055329, 0.055007, 0.055884, 0.055147, 0.055007 | 0.055007 | 0.055329 | 0.060144 | 3.439e-06 |
| sort_map | 800000 | rust-safe | 0.058090, 0.057695, 0.058303, 0.058710, 0.057558, 0.057271, 0.057482, 0.057881, 0.057769 | 0.057271 | 0.057769 | 0.058710 | 1.765e-07 |
| sort_map | 3200000 | talma-safe | 0.355287, 0.385955, 0.351934, 0.380506, 0.352332, 0.324209, 0.355502, 0.359604, 0.435967 | 0.324209 | 0.355502 | 0.435967 | 8.772e-04 |
| sort_map | 3200000 | rust-safe | 0.266636, 0.280895, 0.272345, 0.283167, 0.280886, 0.270443, 0.273924, 0.275866, 0.279138 | 0.266636 | 0.275866 | 0.283167 | 2.725e-05 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267712 | 252060 | 251728 | 252064 | 251760 | 251444 | 252300 |
| dir_walk | 16384 | 20788 | 20788 | 20776 | 20776 | 20776 | 20776 | 20784 |
| json_filter | 1600000 | 107300 | 108080 | 107796 | 107556 | 107552 | 107296 | 108164 |
| expr_interp | 8000000 | 501516 | 502268 | 501760 | 501760 | 502056 | 501508 | 502356 |
| sort_map | 3200000 | 26508 | 27368 | 26764 | 26992 | 26760 | 26504 | 27388 |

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
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.097961 | 0.092174 | 0.067292 | 0.068115 (raw Rust) | 1.06x | 1.46x | 1.44x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.011129 | 0.009835 | 0.009695 | 0.011560 (raw Rust) | 1.13x | 1.15x | 0.96x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.051421 | 0.070979 | 0.045976 | 0.044498 (raw Rust) | 0.72x | 1.12x | 1.16x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.082642 | 0.091135 | 0.091264 | 0.092704 (raw Rust) | 0.91x | 0.91x | 0.89x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.201611 | 0.272156 | 0.253927 | 0.176036 (raw Rust) | 0.74x | 0.79x | 1.15x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.355822 | 0.092174 | 0.067292 | 0.085060 (safe Rust) | 3.86x | 5.29x | 4.18x | Safe Talma/raw Talma 3.63x; Safe Rust/raw Rust 1.25x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.011059 | 0.009835 | 0.009695 | 0.011240 (safe Rust) | 1.12x | 1.14x | 0.98x | Safe Talma/raw Talma 0.99x; Safe Rust/raw Rust 0.97x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.155979 | 0.070979 | 0.045976 | 0.054038 (safe Rust) | 2.20x | 3.39x | 2.89x | Safe Talma/raw Talma 3.03x; Safe Rust/raw Rust 1.21x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.366591 | 0.091135 | 0.091264 | 0.098980 (safe Rust) | 4.02x | 4.02x | 3.70x | Safe Talma/raw Talma 4.44x; Safe Rust/raw Rust 1.07x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.355502 | 0.272156 | 0.253927 | 0.275866 (safe Rust) | 1.31x | 1.40x | 1.29x | Safe Talma/raw Talma 1.76x; Safe Rust/raw Rust 1.57x |


## Workload Callgrind preflight

Tier `borrow-alias-rule` preflight at the smallest workload sizes with parent `tier/checked-bulk-api` and the child working tree. Parent materialized at `/tmp/talma-borrowiYrVrS/parent` from `git archive tier/checked-bulk-api current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-borrowiYrVrS/parent`; both sides use `assembler/target/release/talma_assembler` (assembler source unchanged).

Parent compiler was built from `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` (1,759,195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`); child compiler was built from `current/frozen.clif` (1,922,265 bytes, sha256 `36adfc3e2c5290a9169b6027dbb4e9ed509409a85b96ed47b7af7e7c7c6631b7`) using the assembler binary above. Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-borrowiYrVrS/parent/stdlib/lib`, `/tmp/talma-borrowiYrVrS/parent/collections/lib`, and `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/borrow-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/borrow-preflight/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/borrow-preflight/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/borrow-preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes (`ulimit -v 31250000` KiB), 120 s wall cap, no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 198,463,911 | 198,463,911 | 198,463,911 | 198,463,911 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 502,907,658 | 502,907,658 | 503,978,769 | 503,978,769 | 1,071,111 | +0.2130% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 811,781 | 811,781 | 811,781 | 811,781 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,613,568 | 1,613,568 | 1,600,473 | 1,600,473 | -13,095 | -0.8116% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69,659,468 | 69,659,468 | 69,659,468 | 69,659,468 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 494,172,040 | 494,172,040 | 291,042,961 | 291,042,961 | -203,129,079 | -41.1049% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127,647,180 | 127,647,180 | 127,647,180 | 127,647,180 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 435,155,673 | 435,155,673 | 445,655,175 | 445,655,175 | 10,499,502 | +2.4128% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63,530,815 | 63,530,815 | 63,530,815 | 63,530,815 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 1,489,632,214 | 1,489,632,214 | 214,541,774 | 214,541,774 | -1,275,090,440 | -85.5977% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

## Safe-sort ownership breakdown

Self `Ir` and shares come from `callgrind_annotate --threshold=100 --inclusive=no` on the normalized-pathname safe `sort_map 200000` parent and child runs above. Parent total `Ir` is 1,489,632,214; child total `Ir` is 214,541,774 (`-1,275,090,440`, `-85.5977%`). The parent rows match the structural profile baseline; the child executed annotation has no `talmaIncRc` or `sortSetSlot` row (0 executed self and 0 calls), `sortSetSlot` is inlined into `sortI64Sift`, and the remaining `Array` drop row is the final source drop.

| symbol | parent self Ir | parent share | child self Ir | child share | parent calls | child calls |
|---|---:|---:|---:|---:|---:|---:|
| `talmaDropT$$std_2farray$$Array` | 644,584,898 | 43.27% | 108 | 0.00% | 13,714,573 | 2 |
| `talmaIncRc` | 342,864,400 | 23.02% | 0 | 0.00% | 13,714,576 | 0 |
| `D$$std_2fsort$$sortSetSlot` | 248,169,508 | 16.66% | 0 | 0.00% | 6,707,284 | 0 (inlined into `sortI64Sift`) |
| `D$$std_2fsort$$sortI64Sift` | 232,258,219 | 15.59% | 194,886,839 | 90.84% | 299,999 | 299,999 |
| Array drop + `talmaIncRc` sum | 987,449,298 | 66.29% | 108 | 0.00% | 27,429,149 | 2 |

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
