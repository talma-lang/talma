# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1700235 bytes, sha256 `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.249582 s (min 0.237102 s, max 0.252269 s, population variance 3.516e-05), peak RSS 141560 KiB, interposer malloc/free/live/requested bytes 3135609/38104/3097505/110953920. Scaling medians: single-file single M=250=0.005437 s, single M=500=0.012073 s, single M=1000=0.032979 s; modules modules K=10 per=25=0.005235 s, modules K=20 per=25=0.010887 s, modules K=40 per=25=0.025476 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.249582 |
| self-compile peak RSS (KiB) | 141560 |
| self-compile malloc count | 3135609 |
| self-compile free count | 38104 |
| self-compile live count | 3097505 |
| self-compile requested bytes | 110953920 |
| single M=250 median (s) | 0.005437 |
| single M=500 median (s) | 0.012073 |
| single M=1000 median (s) | 0.032979 |
| modules K=10 per=25 median (s) | 0.005235 |
| modules K=20 per=25 median (s) | 0.010887 |
| modules K=40 per=25 median (s) | 0.025476 |
| seed | `current/frozen.clif` (1700235 bytes, sha256 `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d`) |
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
| seed size | 1700235 bytes |
| seed sha256 | `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 4.25 3.38 2.26 2/5321 5402 |
| cpu frequency | 5432.094 MHz |
| empty-process floor | 0.000615 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/h2-digit-onepass-parent/current/frozen.clif` |
| parent source | /tmp/h2-digit-onepass-parent/current/src/compiler.talma |
| parent lib | /tmp/h2-digit-onepass-parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-o08r5x8a/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3887693346 | 3887693346 | 0 | +0.0000% | `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d` | `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d` |
| single M=250 | 86548141 | 86548141 | 0 | +0.0000% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 244008746 | 244008746 | 0 | +0.0000% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 797103997 | 797103997 | 0 | +0.0000% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 79967644 | 79967644 | 0 | +0.0000% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 183591334 | 183591334 | 0 | +0.0000% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 526786369 | 526786369 | 0 | +0.0000% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.237102 | 0.249582 | 0.252269 | 3.516e-05 | 1700235 | `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 141560 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3135609 free=38104 live=3097505 requested_bytes=110953920`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 141560 |
| malloc count | 3135609 |
| free count | 38104 |
| live count | 3097505 |
| requested bytes | 110953920 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005393 | 0.005437 | 0.005954 | 3.033e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011776 | 0.012073 | 0.012475 | 6.461e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.22x |
| single M=1000 | 1000 | 0.032373 | 0.032979 | 0.034798 | 5.784e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.73x |

Step median ratios: single M=250->single M=500: 2.22x; single M=500->single M=1000: 2.73x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005059 | 0.005235 | 0.005374 | 1.689e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010188 | 0.010887 | 0.012022 | 2.351e-07 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.08x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.025358 | 0.025476 | 0.026179 | 7.643e-08 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.34x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.08x; modules K=20 per=25->modules K=40 per=25: 2.34x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1700235 bytes, sha256 `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d`).
Controlled-input self-compile: parent compiler built from `/tmp/h2-digit-onepass-parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000657, 0.000730, 0.000669, 0.000615, 0.001159, 0.001198, 0.000920, 0.000982, 0.000756 | 0.000615 | 0.000756 | 0.001198 | 4.303e-08 |
| self-compile | child | 0.250610, 0.250116, 0.249582, 0.250565, 0.238243, 0.237102, 0.252269, 0.243591, 0.238145 | 0.237102 | 0.249582 | 0.252269 | 3.516e-05 |
| self-compile | parent | 0.239933, 0.240781, 0.245214, 0.230021, 0.225849, 0.235842, 0.228446, 0.227957, 0.252818 | 0.225849 | 0.235842 | 0.252818 | 7.397e-05 |
| controlled-input self-compile | child | 0.250610, 0.250116, 0.249582, 0.250565, 0.238243, 0.237102, 0.252269, 0.243591, 0.238145 | 0.237102 | 0.249582 | 0.252269 | 3.516e-05 |
| controlled-input self-compile | parent | 0.236517, 0.236543, 0.251930, 0.223765, 0.255806, 0.239352, 0.237083, 0.238324, 0.245683 | 0.223765 | 0.238324 | 0.255806 | 8.012e-05 |
| single M=250 | child | 0.005954, 0.005597, 0.005420, 0.005437, 0.005398, 0.005393, 0.005641, 0.005492, 0.005395 | 0.005393 | 0.005437 | 0.005954 | 3.033e-08 |
| single M=250 | parent | 0.004975, 0.005115, 0.004926, 0.005149, 0.004907, 0.005050, 0.005673, 0.005619, 0.005584 | 0.004907 | 0.005115 | 0.005673 | 8.736e-08 |
| single M=500 | child | 0.012159, 0.011776, 0.012475, 0.011798, 0.012458, 0.012215, 0.011998, 0.012073, 0.011798 | 0.011776 | 0.012073 | 0.012475 | 6.461e-08 |
| single M=500 | parent | 0.011893, 0.012549, 0.012481, 0.012803, 0.012268, 0.012300, 0.011950, 0.012369, 0.012558 | 0.011893 | 0.012369 | 0.012803 | 7.596e-08 |
| single M=1000 | child | 0.033199, 0.034149, 0.034798, 0.032735, 0.032979, 0.032373, 0.032806, 0.033958, 0.032778 | 0.032373 | 0.032979 | 0.034798 | 5.784e-07 |
| single M=1000 | parent | 0.035306, 0.033825, 0.033724, 0.034308, 0.034493, 0.034145, 0.035735, 0.034554, 0.033015 | 0.033015 | 0.034308 | 0.035735 | 5.986e-07 |
| modules K=10 per=25 | child | 0.005059, 0.005374, 0.005357, 0.005095, 0.005135, 0.005235, 0.005348, 0.005374, 0.005075 | 0.005059 | 0.005235 | 0.005374 | 1.689e-08 |
| modules K=10 per=25 | parent | 0.004807, 0.005086, 0.005214, 0.005120, 0.005228, 0.005207, 0.005174, 0.005132, 0.006052 | 0.004807 | 0.005174 | 0.006052 | 1.001e-07 |
| modules K=20 per=25 | child | 0.012022, 0.010963, 0.010631, 0.010188, 0.010514, 0.010693, 0.010887, 0.011064, 0.011135 | 0.010188 | 0.010887 | 0.012022 | 2.351e-07 |
| modules K=20 per=25 | parent | 0.010700, 0.011043, 0.011234, 0.011392, 0.010782, 0.010424, 0.010574, 0.010615, 0.010204 | 0.010204 | 0.010700 | 0.011392 | 1.316e-07 |
| modules K=40 per=25 | child | 0.025476, 0.025826, 0.025693, 0.025358, 0.026009, 0.025455, 0.026179, 0.025416, 0.025455 | 0.025358 | 0.025476 | 0.026179 | 7.643e-08 |
| modules K=40 per=25 | parent | 0.026005, 0.026281, 0.025421, 0.025375, 0.025538, 0.025987, 0.025452, 0.025421, 0.025198 | 0.025198 | 0.025452 | 0.026281 | 1.190e-07 |

## Parent-versus-child delta

Parent seed `/tmp/h2-digit-onepass-parent/current/frozen.clif` (1686125 bytes, sha256 `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a`), parent source `/tmp/h2-digit-onepass-parent/current/src/compiler.talma`, parent lib `/tmp/h2-digit-onepass-parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.235842 | 0.249582 | 0.013740 | +5.83% |
| controlled-input self-compile median wall time (s) | 0.238324 | 0.249582 | 0.011258 | +4.72% |
| self-compile peak RSS (KiB) | 140512 | 141560 | 1048 | +0.75% |
| own-source compiler source bytes | 843353 | 850359 | 7006 | +0.83% |
| own-source CLIF bytes | 1686125 | 1700235 | 14110 | +0.84% |
| compiler .text bytes | 356967 | 359103 | 2136 | +0.60% |
| self-compile malloc | 3109423 | 3135609 | 26186 | +0.84% |
| self-compile free | 37921 | 38104 | 183 | +0.48% |
| self-compile live | 3071502 | 3097505 | 26003 | +0.85% |
| self-compile requested_bytes | 110119616 | 110953920 | 834304 | +0.76% |
| single M=250 median (s) | 0.005115 | 0.005437 | 0.000322 | +6.30% |
| single M=500 median (s) | 0.012369 | 0.012073 | -0.000296 | -2.39% |
| single M=1000 median (s) | 0.034308 | 0.032979 | -0.001329 | -3.87% |
| modules K=10 per=25 median (s) | 0.005174 | 0.005235 | 0.000061 | +1.18% |
| modules K=20 per=25 median (s) | 0.010700 | 0.010887 | 0.000187 | +1.75% |
| modules K=40 per=25 median (s) | 0.025452 | 0.025476 | 0.000024 | +0.09% |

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
| literal_search | 256000000 (buffer bytes) | 0.096981 | 0.227823 | 0.091093 | 0.198213 | 0.43x | 1.06x | 0.49x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.009826 | 0.009687 | 0.009660 | 0.011179 | 1.01x | 1.02x | 0.88x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051568 | 0.241192 | 0.070761 | 0.049792 | 0.21x | 0.73x | 1.04x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.087275 | 0.166094 | 0.089724 | 0.097881 | 0.53x | 0.97x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.177617 | 0.395086 | 0.254407 | 0.256730 | 0.45x | 0.70x | 0.69x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1700235 bytes, sha256 `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d`) |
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
| instrument floor | 0.000909 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-quiet-refresh-DD2fXt/parent/current/frozen.clif` (1686125 bytes, sha256 `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-quiet-refresh-DD2fXt/parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent workload root | `/tmp/talma-quiet-refresh-DD2fXt/parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-quiet-refresh-DD2fXt/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-quiet-refresh-DD2fXt/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-quiet-refresh-DD2fXt/parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-quiet-refresh-DD2fXt/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-quiet-refresh-DD2fXt/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006580 | 0.007039 | 0.007295 | 5.100e-08 | 0.015150 | 0.015287 | 0.015717 | 3.463e-08 | 0.006455 | 0.006639 | 0.007046 | 4.793e-08 | 0.013343 | 0.013691 | 0.013883 | 3.440e-08 | 0.46x | 1.06x | 0.51x |
| 64000000 | 0.023560 | 0.025197 | 0.026572 | 6.394e-07 | 0.055907 | 0.057166 | 0.058857 | 8.602e-07 | 0.023124 | 0.023586 | 0.026238 | 7.867e-07 | 0.050276 | 0.050596 | 0.051504 | 1.301e-07 | 0.44x | 1.07x | 0.50x |
| 256000000 | 0.093526 | 0.096981 | 0.100435 | 3.283e-06 | 0.220858 | 0.227823 | 0.230198 | 1.691e-05 | 0.090420 | 0.091093 | 0.096680 | 3.297e-06 | 0.197400 | 0.198213 | 0.199540 | 4.731e-07 | 0.43x | 1.06x | 0.49x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001603 | 0.001633 | 0.001900 | 1.037e-08 | 0.001541 | 0.001563 | 0.001620 | 6.042e-10 | 0.001497 | 0.001530 | 0.001545 | 1.529e-10 | 0.001611 | 0.001711 | 0.001971 | 1.016e-08 | 1.04x | 1.07x | 0.95x |
| 4096 | 0.003086 | 0.003186 | 0.004386 | 1.449e-07 | 0.003194 | 0.003217 | 0.003295 | 8.347e-10 | 0.003185 | 0.003193 | 0.003240 | 3.737e-10 | 0.003594 | 0.003606 | 0.003895 | 1.358e-08 | 0.99x | 1.00x | 0.88x |
| 16384 | 0.009754 | 0.009826 | 0.012310 | 6.954e-07 | 0.009568 | 0.009687 | 0.009975 | 1.585e-08 | 0.009552 | 0.009660 | 0.010293 | 4.917e-08 | 0.011043 | 0.011179 | 0.011337 | 1.134e-08 | 1.01x | 1.02x | 0.88x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003861 | 0.003943 | 0.004103 | 5.078e-09 | 0.015777 | 0.015877 | 0.016048 | 7.417e-09 | 0.004999 | 0.005089 | 0.005281 | 8.585e-09 | 0.003847 | 0.004014 | 0.004942 | 1.088e-07 | 0.25x | 0.77x | 0.98x |
| 400000 | 0.013218 | 0.013374 | 0.014444 | 1.688e-07 | 0.060452 | 0.060971 | 0.062038 | 3.576e-07 | 0.017888 | 0.018161 | 0.019073 | 1.290e-07 | 0.012650 | 0.012996 | 0.013527 | 6.965e-08 | 0.22x | 0.74x | 1.03x |
| 1600000 | 0.050888 | 0.051568 | 0.052474 | 2.083e-07 | 0.240393 | 0.241192 | 0.244292 | 1.903e-06 | 0.069316 | 0.070761 | 0.072100 | 8.267e-07 | 0.049529 | 0.049792 | 0.050475 | 7.274e-08 | 0.21x | 0.73x | 1.04x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005741 | 0.005874 | 0.006475 | 5.588e-08 | 0.010776 | 0.011185 | 0.011812 | 8.617e-08 | 0.005791 | 0.005862 | 0.006833 | 1.737e-07 | 0.006407 | 0.006620 | 0.007522 | 1.339e-07 | 0.53x | 1.00x | 0.89x |
| 2000000 | 0.020695 | 0.021838 | 0.022857 | 4.775e-07 | 0.041503 | 0.042107 | 0.043158 | 2.012e-07 | 0.021855 | 0.022253 | 0.023363 | 1.948e-07 | 0.023218 | 0.024480 | 0.025148 | 3.956e-07 | 0.52x | 0.98x | 0.89x |
| 8000000 | 0.086106 | 0.087275 | 0.087549 | 1.755e-07 | 0.164682 | 0.166094 | 0.166746 | 3.498e-07 | 0.087850 | 0.089724 | 0.091133 | 1.168e-06 | 0.096907 | 0.097881 | 0.101068 | 1.220e-06 | 0.53x | 0.97x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008136 | 0.008401 | 0.009592 | 2.724e-07 | 0.019614 | 0.020336 | 0.020634 | 7.662e-08 | 0.013243 | 0.013389 | 0.013595 | 8.901e-09 | 0.013147 | 0.013248 | 0.013417 | 7.466e-09 | 0.41x | 0.63x | 0.63x |
| 800000 | 0.035672 | 0.039238 | 0.041561 | 2.202e-06 | 0.085872 | 0.085978 | 0.086133 | 6.720e-09 | 0.055279 | 0.055540 | 0.057357 | 3.848e-07 | 0.055101 | 0.056683 | 0.057386 | 5.754e-07 | 0.46x | 0.71x | 0.69x |
| 3200000 | 0.175693 | 0.177617 | 0.195878 | 7.206e-05 | 0.391311 | 0.395086 | 0.404728 | 3.233e-05 | 0.249924 | 0.254407 | 0.259133 | 7.960e-06 | 0.253126 | 0.256730 | 0.262945 | 1.095e-05 | 0.45x | 0.70x | 0.69x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000939, 0.000936, 0.000963, 0.000909, 0.000946, 0.000925, 0.000931, 0.000931, 0.000939 | 0.000909 | 0.000936 | 0.000963 | 1.938e-10 |
| literal_search | 16000000 | talma | 0.007039, 0.006699, 0.007158, 0.007085, 0.007295, 0.006580, 0.007270, 0.007015, 0.006991 | 0.006580 | 0.007039 | 0.007295 | 5.100e-08 |
| literal_search | 16000000 | talma-parent | 0.006851, 0.007008, 0.006802, 0.007184, 0.007351, 0.007132, 0.007299, 0.007081, 0.007112 | 0.006802 | 0.007112 | 0.007351 | 2.997e-08 |
| literal_search | 16000000 | c0 | 0.015474, 0.015717, 0.015603, 0.015237, 0.015382, 0.015260, 0.015287, 0.015150, 0.015167 | 0.015150 | 0.015287 | 0.015717 | 3.463e-08 |
| literal_search | 16000000 | c2 | 0.006476, 0.006902, 0.006930, 0.007046, 0.006705, 0.006472, 0.006455, 0.006461, 0.006639 | 0.006455 | 0.006639 | 0.007046 | 4.793e-08 |
| literal_search | 16000000 | rust | 0.013690, 0.013826, 0.013507, 0.013883, 0.013343, 0.013362, 0.013758, 0.013691, 0.013759 | 0.013343 | 0.013691 | 0.013883 | 3.440e-08 |
| literal_search | 64000000 | talma | 0.023560, 0.024526, 0.025633, 0.026572, 0.025288, 0.025345, 0.025197, 0.024953, 0.024395 | 0.023560 | 0.025197 | 0.026572 | 6.394e-07 |
| literal_search | 64000000 | talma-parent | 0.024739, 0.024462, 0.024334, 0.024636, 0.025354, 0.024067, 0.025256, 0.024192, 0.025054 | 0.024067 | 0.024636 | 0.025354 | 1.903e-07 |
| literal_search | 64000000 | c0 | 0.056078, 0.057166, 0.056858, 0.058857, 0.056048, 0.057790, 0.057319, 0.057803, 0.055907 | 0.055907 | 0.057166 | 0.058857 | 8.602e-07 |
| literal_search | 64000000 | c2 | 0.023407, 0.024220, 0.023810, 0.023586, 0.026238, 0.023650, 0.023479, 0.023328, 0.023124 | 0.023124 | 0.023586 | 0.026238 | 7.867e-07 |
| literal_search | 64000000 | rust | 0.051504, 0.050492, 0.050791, 0.050410, 0.050666, 0.050392, 0.051024, 0.050596, 0.050276 | 0.050276 | 0.050596 | 0.051504 | 1.301e-07 |
| literal_search | 256000000 | talma | 0.095775, 0.093526, 0.097506, 0.096981, 0.095761, 0.098058, 0.095647, 0.100435, 0.097052 | 0.093526 | 0.096981 | 0.100435 | 3.283e-06 |
| literal_search | 256000000 | talma-parent | 0.095901, 0.094464, 0.096961, 0.096757, 0.098757, 0.096666, 0.096557, 0.096468, 0.093269 | 0.093269 | 0.096557 | 0.098757 | 2.171e-06 |
| literal_search | 256000000 | c0 | 0.230198, 0.229693, 0.230140, 0.221282, 0.229721, 0.220858, 0.227823, 0.221268, 0.222050 | 0.220858 | 0.227823 | 0.230198 | 1.691e-05 |
| literal_search | 256000000 | c2 | 0.091436, 0.090981, 0.091093, 0.090496, 0.091330, 0.090881, 0.096680, 0.090420, 0.091465 | 0.090420 | 0.091093 | 0.096680 | 3.297e-06 |
| literal_search | 256000000 | rust | 0.197414, 0.197400, 0.198114, 0.198273, 0.199540, 0.198682, 0.197459, 0.198213, 0.198842 | 0.197400 | 0.198213 | 0.199540 | 4.731e-07 |
| dir_walk | 1024 | talma | 0.001650, 0.001632, 0.001633, 0.001618, 0.001604, 0.001603, 0.001736, 0.001900, 0.001827 | 0.001603 | 0.001633 | 0.001900 | 1.037e-08 |
| dir_walk | 1024 | talma-parent | 0.001549, 0.001573, 0.001754, 0.001620, 0.001823, 0.001660, 0.001612, 0.001558, 0.001557 | 0.001549 | 0.001612 | 0.001823 | 8.236e-09 |
| dir_walk | 1024 | c0 | 0.001620, 0.001591, 0.001563, 0.001570, 0.001546, 0.001565, 0.001541, 0.001551, 0.001541 | 0.001541 | 0.001563 | 0.001620 | 6.042e-10 |
| dir_walk | 1024 | c2 | 0.001527, 0.001530, 0.001527, 0.001533, 0.001533, 0.001545, 0.001534, 0.001522, 0.001497 | 0.001497 | 0.001530 | 0.001545 | 1.529e-10 |
| dir_walk | 1024 | rust | 0.001834, 0.001757, 0.001711, 0.001844, 0.001971, 0.001611, 0.001706, 0.001705, 0.001698 | 0.001611 | 0.001711 | 0.001971 | 1.016e-08 |
| dir_walk | 4096 | talma | 0.003333, 0.003175, 0.004386, 0.003086, 0.003186, 0.003200, 0.003195, 0.003169, 0.003176 | 0.003086 | 0.003186 | 0.004386 | 1.449e-07 |
| dir_walk | 4096 | talma-parent | 0.003251, 0.003202, 0.003440, 0.003413, 0.003221, 0.003273, 0.003347, 0.003261, 0.003230 | 0.003202 | 0.003261 | 0.003440 | 6.616e-09 |
| dir_walk | 4096 | c0 | 0.003205, 0.003224, 0.003229, 0.003240, 0.003194, 0.003204, 0.003217, 0.003202, 0.003295 | 0.003194 | 0.003217 | 0.003295 | 8.347e-10 |
| dir_walk | 4096 | c2 | 0.003215, 0.003193, 0.003229, 0.003240, 0.003189, 0.003185, 0.003187, 0.003210, 0.003187 | 0.003185 | 0.003193 | 0.003240 | 3.737e-10 |
| dir_walk | 4096 | rust | 0.003604, 0.003598, 0.003895, 0.003641, 0.003632, 0.003606, 0.003594, 0.003605, 0.003884 | 0.003594 | 0.003606 | 0.003895 | 1.358e-08 |
| dir_walk | 16384 | talma | 0.011075, 0.012310, 0.009754, 0.009826, 0.009778, 0.009787, 0.009766, 0.010742, 0.009998 | 0.009754 | 0.009826 | 0.012310 | 6.954e-07 |
| dir_walk | 16384 | talma-parent | 0.010039, 0.009679, 0.010031, 0.010291, 0.009862, 0.010049, 0.009788, 0.009747, 0.010139 | 0.009679 | 0.010031 | 0.010291 | 3.603e-08 |
| dir_walk | 16384 | c0 | 0.009687, 0.009616, 0.009568, 0.009788, 0.009862, 0.009661, 0.009626, 0.009975, 0.009802 | 0.009568 | 0.009687 | 0.009975 | 1.585e-08 |
| dir_walk | 16384 | c2 | 0.010293, 0.009863, 0.009565, 0.009668, 0.009637, 0.009596, 0.009853, 0.009552, 0.009660 | 0.009552 | 0.009660 | 0.010293 | 4.917e-08 |
| dir_walk | 16384 | rust | 0.011337, 0.011094, 0.011043, 0.011070, 0.011275, 0.011305, 0.011179, 0.011291, 0.011123 | 0.011043 | 0.011179 | 0.011337 | 1.134e-08 |
| json_filter | 100000 | talma | 0.003943, 0.004103, 0.003978, 0.004025, 0.003965, 0.003861, 0.003910, 0.003883, 0.003909 | 0.003861 | 0.003943 | 0.004103 | 5.078e-09 |
| json_filter | 100000 | talma-parent | 0.004212, 0.004419, 0.004263, 0.004247, 0.004483, 0.004348, 0.004565, 0.004313, 0.004248 | 0.004212 | 0.004313 | 0.004565 | 1.304e-08 |
| json_filter | 100000 | c0 | 0.015908, 0.015779, 0.015970, 0.015877, 0.016048, 0.015822, 0.015810, 0.015777, 0.015905 | 0.015777 | 0.015877 | 0.016048 | 7.417e-09 |
| json_filter | 100000 | c2 | 0.005068, 0.005030, 0.005126, 0.005089, 0.005281, 0.005042, 0.005257, 0.005138, 0.004999 | 0.004999 | 0.005089 | 0.005281 | 8.585e-09 |
| json_filter | 100000 | rust | 0.004942, 0.004112, 0.003864, 0.003859, 0.003850, 0.003847, 0.004014, 0.004241, 0.004035 | 0.003847 | 0.004014 | 0.004942 | 1.088e-07 |
| json_filter | 400000 | talma | 0.013237, 0.013948, 0.014444, 0.013374, 0.013333, 0.014008, 0.013218, 0.013316, 0.013399 | 0.013218 | 0.013374 | 0.014444 | 1.688e-07 |
| json_filter | 400000 | talma-parent | 0.014812, 0.015745, 0.014711, 0.015257, 0.014522, 0.014743, 0.015210, 0.014795, 0.015356 | 0.014522 | 0.014812 | 0.015745 | 1.383e-07 |
| json_filter | 400000 | c0 | 0.061923, 0.060521, 0.061790, 0.060971, 0.060627, 0.061024, 0.060670, 0.062038, 0.060452 | 0.060452 | 0.060971 | 0.062038 | 3.576e-07 |
| json_filter | 400000 | c2 | 0.018400, 0.018161, 0.017900, 0.018425, 0.018044, 0.018400, 0.017927, 0.019073, 0.017888 | 0.017888 | 0.018161 | 0.019073 | 1.290e-07 |
| json_filter | 400000 | rust | 0.012753, 0.013072, 0.012797, 0.012996, 0.013527, 0.013106, 0.013116, 0.012650, 0.012676 | 0.012650 | 0.012996 | 0.013527 | 6.965e-08 |
| json_filter | 1600000 | talma | 0.051568, 0.051285, 0.052131, 0.051788, 0.051383, 0.050888, 0.051270, 0.051783, 0.052474 | 0.050888 | 0.051568 | 0.052474 | 2.083e-07 |
| json_filter | 1600000 | talma-parent | 0.056986, 0.057056, 0.056656, 0.057854, 0.062290, 0.056634, 0.056943, 0.056455, 0.056804 | 0.056455 | 0.056943 | 0.062290 | 2.986e-06 |
| json_filter | 1600000 | c0 | 0.240868, 0.241192, 0.243858, 0.244292, 0.243085, 0.240393, 0.240616, 0.241123, 0.241614 | 0.240393 | 0.241192 | 0.244292 | 1.903e-06 |
| json_filter | 1600000 | c2 | 0.071217, 0.070447, 0.069890, 0.069760, 0.069316, 0.071475, 0.072100, 0.070761, 0.071753 | 0.069316 | 0.070761 | 0.072100 | 8.267e-07 |
| json_filter | 1600000 | rust | 0.049996, 0.049676, 0.049529, 0.049558, 0.050475, 0.049921, 0.049724, 0.049881, 0.049792 | 0.049529 | 0.049792 | 0.050475 | 7.274e-08 |
| expr_interp | 500000 | talma | 0.006070, 0.006283, 0.005874, 0.005806, 0.005769, 0.006475, 0.005949, 0.005862, 0.005741 | 0.005741 | 0.005874 | 0.006475 | 5.588e-08 |
| expr_interp | 500000 | talma-parent | 0.005738, 0.005811, 0.005828, 0.005728, 0.006400, 0.006092, 0.006269, 0.005915, 0.005729 | 0.005728 | 0.005828 | 0.006400 | 5.586e-08 |
| expr_interp | 500000 | c0 | 0.011339, 0.011185, 0.011253, 0.011008, 0.011208, 0.011812, 0.010776, 0.011021, 0.010818 | 0.010776 | 0.011185 | 0.011812 | 8.617e-08 |
| expr_interp | 500000 | c2 | 0.005819, 0.005806, 0.006809, 0.006833, 0.005862, 0.005824, 0.005791, 0.006164, 0.006491 | 0.005791 | 0.005862 | 0.006833 | 1.737e-07 |
| expr_interp | 500000 | rust | 0.006407, 0.006620, 0.007095, 0.007522, 0.006465, 0.006518, 0.007099, 0.006788, 0.006432 | 0.006407 | 0.006620 | 0.007522 | 1.339e-07 |
| expr_interp | 2000000 | talma | 0.022514, 0.022857, 0.020742, 0.021838, 0.021591, 0.022283, 0.021600, 0.021921, 0.020695 | 0.020695 | 0.021838 | 0.022857 | 4.775e-07 |
| expr_interp | 2000000 | talma-parent | 0.020817, 0.021907, 0.021483, 0.021123, 0.022318, 0.022101, 0.022881, 0.021762, 0.021872 | 0.020817 | 0.021872 | 0.022881 | 3.411e-07 |
| expr_interp | 2000000 | c0 | 0.042004, 0.042179, 0.042107, 0.042517, 0.041920, 0.043158, 0.042035, 0.041503, 0.042599 | 0.041503 | 0.042107 | 0.043158 | 2.012e-07 |
| expr_interp | 2000000 | c2 | 0.022132, 0.022640, 0.022248, 0.021944, 0.021855, 0.022253, 0.022583, 0.023363, 0.022741 | 0.021855 | 0.022253 | 0.023363 | 1.948e-07 |
| expr_interp | 2000000 | rust | 0.023545, 0.025148, 0.024411, 0.024480, 0.023562, 0.024886, 0.024524, 0.024655, 0.023218 | 0.023218 | 0.024480 | 0.025148 | 3.956e-07 |
| expr_interp | 8000000 | talma | 0.087549, 0.087275, 0.086856, 0.087096, 0.087314, 0.087396, 0.086106, 0.087039, 0.087511 | 0.086106 | 0.087275 | 0.087549 | 1.755e-07 |
| expr_interp | 8000000 | talma-parent | 0.086636, 0.087311, 0.087990, 0.087457, 0.087887, 0.086237, 0.087900, 0.088129, 0.087892 | 0.086237 | 0.087887 | 0.088129 | 3.864e-07 |
| expr_interp | 8000000 | c0 | 0.166746, 0.165961, 0.165312, 0.166094, 0.164682, 0.166429, 0.166164, 0.166386, 0.165832 | 0.164682 | 0.166094 | 0.166746 | 3.498e-07 |
| expr_interp | 8000000 | c2 | 0.089464, 0.090974, 0.087850, 0.090921, 0.088901, 0.089215, 0.089724, 0.090851, 0.091133 | 0.087850 | 0.089724 | 0.091133 | 1.168e-06 |
| expr_interp | 8000000 | rust | 0.097937, 0.097743, 0.097881, 0.101068, 0.097575, 0.097973, 0.097624, 0.098268, 0.096907 | 0.096907 | 0.097881 | 0.101068 | 1.220e-06 |
| sort_map | 200000 | talma | 0.008282, 0.008410, 0.008401, 0.009592, 0.008153, 0.008167, 0.009270, 0.009090, 0.008136 | 0.008136 | 0.008401 | 0.009592 | 2.724e-07 |
| sort_map | 200000 | talma-parent | 0.008786, 0.007847, 0.007991, 0.009213, 0.008569, 0.008455, 0.008094, 0.008248, 0.008736 | 0.007847 | 0.008455 | 0.009213 | 1.702e-07 |
| sort_map | 200000 | c0 | 0.019614, 0.020390, 0.020182, 0.020327, 0.020415, 0.020336, 0.020634, 0.020236, 0.020557 | 0.019614 | 0.020336 | 0.020634 | 7.662e-08 |
| sort_map | 200000 | c2 | 0.013595, 0.013334, 0.013428, 0.013330, 0.013357, 0.013389, 0.013243, 0.013419, 0.013472 | 0.013243 | 0.013389 | 0.013595 | 8.901e-09 |
| sort_map | 200000 | rust | 0.013181, 0.013147, 0.013211, 0.013174, 0.013372, 0.013284, 0.013248, 0.013283, 0.013417 | 0.013147 | 0.013248 | 0.013417 | 7.466e-09 |
| sort_map | 800000 | talma | 0.037920, 0.039362, 0.039470, 0.039292, 0.041561, 0.035672, 0.038177, 0.039089, 0.039238 | 0.035672 | 0.039238 | 0.041561 | 2.202e-06 |
| sort_map | 800000 | talma-parent | 0.038796, 0.035481, 0.036772, 0.039272, 0.036865, 0.039110, 0.038816, 0.035587, 0.035258 | 0.035258 | 0.036865 | 0.039272 | 2.508e-06 |
| sort_map | 800000 | c0 | 0.086012, 0.085872, 0.085927, 0.086064, 0.086133, 0.086033, 0.085872, 0.085978, 0.085966 | 0.085872 | 0.085978 | 0.086133 | 6.720e-09 |
| sort_map | 800000 | c2 | 0.055617, 0.055540, 0.057357, 0.056178, 0.055521, 0.055279, 0.055283, 0.055429, 0.055548 | 0.055279 | 0.055540 | 0.057357 | 3.848e-07 |
| sort_map | 800000 | rust | 0.056560, 0.057014, 0.055101, 0.056844, 0.056975, 0.055158, 0.056481, 0.056683, 0.057386 | 0.055101 | 0.056683 | 0.057386 | 5.754e-07 |
| sort_map | 3200000 | talma | 0.195878, 0.177617, 0.192740, 0.177079, 0.176788, 0.177731, 0.195450, 0.175964, 0.175693 | 0.175693 | 0.177617 | 0.195878 | 7.206e-05 |
| sort_map | 3200000 | talma-parent | 0.175991, 0.193656, 0.195218, 0.176835, 0.177525, 0.193141, 0.176551, 0.176753, 0.176436 | 0.175991 | 0.176835 | 0.195218 | 6.709e-05 |
| sort_map | 3200000 | c0 | 0.391366, 0.402688, 0.402922, 0.391311, 0.391507, 0.391483, 0.404728, 0.395086, 0.402967 | 0.391311 | 0.395086 | 0.404728 | 3.233e-05 |
| sort_map | 3200000 | c2 | 0.255088, 0.249924, 0.253739, 0.254887, 0.259133, 0.250360, 0.256273, 0.254407, 0.251140 | 0.249924 | 0.254407 | 0.259133 | 7.960e-06 |
| sort_map | 3200000 | rust | 0.254774, 0.256730, 0.258596, 0.253126, 0.262078, 0.256082, 0.262945, 0.253221, 0.257407 | 0.253126 | 0.256730 | 0.262945 | 1.095e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007112 | 0.007039 | -0.000073 | -1.03% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024636 | 0.025197 | 0.000561 | +2.28% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.096557 | 0.096981 | 0.000424 | +0.44% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001612 | 0.001633 | 0.000021 | +1.30% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003261 | 0.003186 | -0.000075 | -2.30% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010031 | 0.009826 | -0.000205 | -2.04% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.004313 | 0.003943 | -0.000370 | -8.58% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.014812 | 0.013374 | -0.001438 | -9.71% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.056943 | 0.051568 | -0.005375 | -9.44% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005828 | 0.005874 | 0.000046 | +0.79% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.021872 | 0.021838 | -0.000034 | -0.16% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087887 | 0.087275 | -0.000612 | -0.70% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008455 | 0.008401 | -0.000054 | -0.64% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.036865 | 0.039238 | 0.002373 | +6.44% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.176835 | 0.177617 | 0.000782 | +0.44% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.58x; 64000000->256000000: 3.85x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.95x; 4096->16384: 3.08x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.39x; 400000->1600000: 3.86x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.72x; 2000000->8000000: 4.00x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.67x; 800000->3200000: 4.53x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251508 | 252068 | 252000 | 252368 |
| dir_walk | 16384 | 19616 | 19616 | 19616 | 19616 | 19620 |
| json_filter | 1600000 | 107296 | 107296 | 107552 | 107792 | 108080 |
| expr_interp | 8000000 | 501504 | 501504 | 501764 | 501996 | 502360 |
| sort_map | 3200000 | 26500 | 26436 | 26760 | 26768 | 27004 |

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
| T-W1 | semi-met | literal_search, 256000000 buffer bytes | 0.096981 | 1.06x | 0.49x |
| T-W2 | semi-met | dir_walk, 16384 generated files | 0.009826 | 1.02x | 0.88x |
| T-W3 | semi-met | json_filter, 1600000 JSON records | 0.051568 | 0.73x | 1.04x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.087275 | 0.97x | 0.89x |
| T-W5 | beat both | sort_map, 3200000 i64 elements | 0.177617 | 0.70x | 0.69x |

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
