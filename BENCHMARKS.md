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
| literal_search | 256000000 (buffer bytes) | 0.140664 | 0.273061 | 0.134719 | 0.221270 | 0.52x | 1.04x | 0.64x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.013111 | 0.012485 | 0.010083 | 0.013383 | 1.05x | 1.30x | 0.98x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.052162 | 0.247353 | 0.071139 | 0.050962 | 0.21x | 0.73x | 1.02x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.151336 | 0.240083 | 0.167542 | 0.181178 | 0.63x | 0.90x | 0.84x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.216538 | 0.623281 | 0.296131 | 0.363477 | 0.35x | 0.73x | 0.60x | byte-equal (`cmp` exit 0) |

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
| instrument floor | 0.000590 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/h2-digit-onepass-parent/current/frozen.clif` (1686125 bytes, sha256 `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/h2-digit-onepass-parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent workload root | `/tmp/h2-digit-onepass-parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/h2-digit-onepass-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/h2-digit-onepass-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/h2-digit-onepass-parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/h2-digit-onepass-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/h2-digit-onepass-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.007161 | 0.008032 | 0.008764 | 3.521e-07 | 0.015522 | 0.015993 | 0.016544 | 7.066e-08 | 0.007340 | 0.007917 | 0.011363 | 1.270e-06 | 0.013487 | 0.014701 | 0.015645 | 4.351e-07 | 0.50x | 1.01x | 0.55x |
| 64000000 | 0.030214 | 0.032711 | 0.034287 | 1.488e-06 | 0.064460 | 0.067837 | 0.070779 | 4.273e-06 | 0.029725 | 0.031189 | 0.033330 | 1.262e-06 | 0.055655 | 0.057532 | 0.060692 | 2.582e-06 | 0.48x | 1.05x | 0.57x |
| 256000000 | 0.137429 | 0.140664 | 0.142340 | 2.158e-06 | 0.266015 | 0.273061 | 0.276789 | 1.760e-05 | 0.133744 | 0.134719 | 0.140991 | 8.503e-06 | 0.204425 | 0.221270 | 0.245106 | 3.055e-04 | 0.52x | 1.04x | 0.64x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001579 | 0.001769 | 0.002101 | 2.478e-08 | 0.001529 | 0.001563 | 0.001631 | 8.167e-10 | 0.001586 | 0.001800 | 0.002064 | 2.271e-08 | 0.001787 | 0.002004 | 0.002285 | 2.047e-08 | 1.13x | 0.98x | 0.88x |
| 4096 | 0.003184 | 0.003251 | 0.004681 | 3.127e-07 | 0.003107 | 0.003204 | 0.004475 | 1.644e-07 | 0.002779 | 0.002834 | 0.004718 | 3.964e-07 | 0.003577 | 0.003764 | 0.004014 | 1.535e-08 | 1.01x | 1.15x | 0.86x |
| 16384 | 0.011691 | 0.013111 | 0.014784 | 1.092e-06 | 0.011518 | 0.012485 | 0.016012 | 2.555e-06 | 0.009439 | 0.010083 | 0.014155 | 3.133e-06 | 0.011065 | 0.013383 | 0.016398 | 3.361e-06 | 1.05x | 1.30x | 0.98x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003855 | 0.003958 | 0.004233 | 1.315e-08 | 0.015752 | 0.015873 | 0.016132 | 1.738e-08 | 0.004924 | 0.005123 | 0.005209 | 6.691e-09 | 0.003945 | 0.004088 | 0.004308 | 1.510e-08 | 0.25x | 0.77x | 0.97x |
| 400000 | 0.013392 | 0.013498 | 0.013925 | 3.527e-08 | 0.060862 | 0.061338 | 0.062634 | 2.736e-07 | 0.018012 | 0.018654 | 0.020883 | 6.298e-07 | 0.012816 | 0.013234 | 0.013368 | 2.558e-08 | 0.22x | 0.72x | 1.02x |
| 1600000 | 0.051547 | 0.052162 | 0.052618 | 7.472e-08 | 0.243121 | 0.247353 | 0.257732 | 2.652e-05 | 0.070470 | 0.071139 | 0.071863 | 1.772e-07 | 0.050244 | 0.050962 | 0.051393 | 1.445e-07 | 0.21x | 0.73x | 1.02x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005921 | 0.006143 | 0.006533 | 5.810e-08 | 0.014533 | 0.016232 | 0.017594 | 1.060e-06 | 0.006551 | 0.010134 | 0.014573 | 7.332e-06 | 0.006571 | 0.006903 | 0.011892 | 5.271e-06 | 0.38x | 0.61x | 0.89x |
| 2000000 | 0.043359 | 0.050584 | 0.051971 | 7.400e-06 | 0.062293 | 0.064596 | 0.068022 | 2.907e-06 | 0.042121 | 0.044126 | 0.046422 | 1.307e-06 | 0.044471 | 0.049177 | 0.052015 | 3.891e-06 | 0.78x | 1.15x | 1.03x |
| 8000000 | 0.139215 | 0.151336 | 0.205380 | 5.985e-04 | 0.235383 | 0.240083 | 0.258611 | 6.294e-05 | 0.165599 | 0.167542 | 0.176242 | 9.923e-06 | 0.178985 | 0.181178 | 0.186217 | 4.679e-06 | 0.63x | 0.90x | 0.84x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008174 | 0.008908 | 0.009544 | 2.304e-07 | 0.020129 | 0.020739 | 0.020992 | 8.651e-08 | 0.013206 | 0.013537 | 0.013587 | 2.025e-08 | 0.013494 | 0.013701 | 0.014166 | 5.845e-08 | 0.43x | 0.66x | 0.65x |
| 800000 | 0.035816 | 0.037243 | 0.041032 | 2.843e-06 | 0.086800 | 0.089335 | 0.089984 | 1.362e-06 | 0.056014 | 0.057041 | 0.057420 | 1.848e-07 | 0.055828 | 0.056888 | 0.057692 | 4.499e-07 | 0.42x | 0.65x | 0.65x |
| 3200000 | 0.192072 | 0.216538 | 0.235762 | 2.010e-04 | 0.590336 | 0.623281 | 0.651212 | 4.165e-04 | 0.261718 | 0.296131 | 0.359443 | 8.860e-04 | 0.304288 | 0.363477 | 0.413762 | 9.841e-04 | 0.35x | 0.73x | 0.60x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000825, 0.000714, 0.000590, 0.000885, 0.001040, 0.001034, 0.000822, 0.000904, 0.000904 | 0.000590 | 0.000885 | 0.001040 | 1.822e-08 |
| literal_search | 16000000 | talma | 0.007425, 0.007161, 0.008610, 0.008517, 0.008764, 0.007281, 0.008032, 0.007319, 0.008068 | 0.007161 | 0.008032 | 0.008764 | 3.521e-07 |
| literal_search | 16000000 | talma-parent | 0.008105, 0.008187, 0.008742, 0.008352, 0.008298, 0.007983, 0.008543, 0.008596, 0.007269 | 0.007269 | 0.008298 | 0.008742 | 1.684e-07 |
| literal_search | 16000000 | c0 | 0.016544, 0.015993, 0.015938, 0.016158, 0.015931, 0.015880, 0.016061, 0.016263, 0.015522 | 0.015522 | 0.015993 | 0.016544 | 7.066e-08 |
| literal_search | 16000000 | c2 | 0.007756, 0.011363, 0.008775, 0.008576, 0.007917, 0.007751, 0.008394, 0.007340, 0.007863 | 0.007340 | 0.007917 | 0.011363 | 1.270e-06 |
| literal_search | 16000000 | rust | 0.013487, 0.014068, 0.014701, 0.015230, 0.014426, 0.015645, 0.015530, 0.014940, 0.014468 | 0.013487 | 0.014701 | 0.015645 | 4.351e-07 |
| literal_search | 64000000 | talma | 0.033149, 0.032671, 0.034287, 0.033408, 0.033810, 0.032711, 0.031260, 0.030214, 0.031811 | 0.030214 | 0.032711 | 0.034287 | 1.488e-06 |
| literal_search | 64000000 | talma-parent | 0.031018, 0.029787, 0.031709, 0.031372, 0.031297, 0.037834, 0.032526, 0.031993, 0.033088 | 0.029787 | 0.031709 | 0.037834 | 4.618e-06 |
| literal_search | 64000000 | c0 | 0.067837, 0.064460, 0.065385, 0.068592, 0.065843, 0.070036, 0.069318, 0.070779, 0.066812 | 0.064460 | 0.067837 | 0.070779 | 4.273e-06 |
| literal_search | 64000000 | c2 | 0.030940, 0.033330, 0.031189, 0.032852, 0.031957, 0.031194, 0.030041, 0.029725, 0.030858 | 0.029725 | 0.031189 | 0.033330 | 1.262e-06 |
| literal_search | 64000000 | rust | 0.057532, 0.058769, 0.060692, 0.060113, 0.058467, 0.056237, 0.057356, 0.055655, 0.056778 | 0.055655 | 0.057532 | 0.060692 | 2.582e-06 |
| literal_search | 256000000 | talma | 0.141676, 0.141659, 0.139443, 0.137429, 0.139794, 0.142340, 0.142031, 0.140454, 0.140664 | 0.137429 | 0.140664 | 0.142340 | 2.158e-06 |
| literal_search | 256000000 | talma-parent | 0.142868, 0.137708, 0.140121, 0.138440, 0.141472, 0.136388, 0.137038, 0.138638, 0.141087 | 0.136388 | 0.138638 | 0.142868 | 4.292e-06 |
| literal_search | 256000000 | c0 | 0.274670, 0.266649, 0.269955, 0.276538, 0.266015, 0.267193, 0.275878, 0.276789, 0.273061 | 0.266015 | 0.273061 | 0.276789 | 1.760e-05 |
| literal_search | 256000000 | c2 | 0.140986, 0.134520, 0.134552, 0.134719, 0.139483, 0.140991, 0.135050, 0.133895, 0.133744 | 0.133744 | 0.134719 | 0.140991 | 8.503e-06 |
| literal_search | 256000000 | rust | 0.241679, 0.244154, 0.243848, 0.245106, 0.221270, 0.204425, 0.205930, 0.210076, 0.207066 | 0.204425 | 0.221270 | 0.245106 | 3.055e-04 |
| dir_walk | 1024 | talma | 0.002101, 0.001769, 0.001869, 0.001635, 0.001860, 0.001780, 0.001579, 0.001682, 0.001587 | 0.001579 | 0.001769 | 0.002101 | 2.478e-08 |
| dir_walk | 1024 | talma-parent | 0.001657, 0.001681, 0.001584, 0.001610, 0.001689, 0.001585, 0.001566, 0.001646, 0.001578 | 0.001566 | 0.001610 | 0.001689 | 1.978e-09 |
| dir_walk | 1024 | c0 | 0.001565, 0.001571, 0.001536, 0.001631, 0.001563, 0.001571, 0.001540, 0.001549, 0.001529 | 0.001529 | 0.001563 | 0.001631 | 8.167e-10 |
| dir_walk | 1024 | c2 | 0.001586, 0.002064, 0.001770, 0.001954, 0.001800, 0.001657, 0.001715, 0.001941, 0.001952 | 0.001586 | 0.001800 | 0.002064 | 2.271e-08 |
| dir_walk | 1024 | rust | 0.002004, 0.001787, 0.001799, 0.001919, 0.002080, 0.001962, 0.002055, 0.002285, 0.002024 | 0.001787 | 0.002004 | 0.002285 | 2.047e-08 |
| dir_walk | 4096 | talma | 0.004509, 0.003443, 0.003251, 0.003291, 0.003247, 0.003199, 0.003234, 0.003184, 0.004681 | 0.003184 | 0.003251 | 0.004681 | 3.127e-07 |
| dir_walk | 4096 | talma-parent | 0.003318, 0.003249, 0.004461, 0.003470, 0.003434, 0.003460, 0.003216, 0.004052, 0.003959 | 0.003216 | 0.003460 | 0.004461 | 1.648e-07 |
| dir_walk | 4096 | c0 | 0.003187, 0.003204, 0.003204, 0.003238, 0.003203, 0.004475, 0.003399, 0.003128, 0.003107 | 0.003107 | 0.003204 | 0.004475 | 1.644e-07 |
| dir_walk | 4096 | c2 | 0.002834, 0.002811, 0.002812, 0.002810, 0.002779, 0.002868, 0.004718, 0.003821, 0.003257 | 0.002779 | 0.002834 | 0.004718 | 3.964e-07 |
| dir_walk | 4096 | rust | 0.004014, 0.003577, 0.003741, 0.003798, 0.003764, 0.003661, 0.003894, 0.003844, 0.003685 | 0.003577 | 0.003764 | 0.004014 | 1.535e-08 |
| dir_walk | 16384 | talma | 0.012340, 0.011691, 0.013804, 0.014784, 0.014316, 0.014183, 0.012946, 0.011911, 0.013111 | 0.011691 | 0.013111 | 0.014784 | 1.092e-06 |
| dir_walk | 16384 | talma-parent | 0.009715, 0.013671, 0.009723, 0.010048, 0.013627, 0.009847, 0.010301, 0.012799, 0.014786 | 0.009715 | 0.010301 | 0.014786 | 3.803e-06 |
| dir_walk | 16384 | c0 | 0.012557, 0.011518, 0.012485, 0.012229, 0.012102, 0.012292, 0.016011, 0.016012, 0.013886 | 0.011518 | 0.012485 | 0.016012 | 2.555e-06 |
| dir_walk | 16384 | c2 | 0.009539, 0.013179, 0.013585, 0.014155, 0.010059, 0.010034, 0.010083, 0.009439, 0.010896 | 0.009439 | 0.010083 | 0.014155 | 3.133e-06 |
| dir_walk | 16384 | rust | 0.011065, 0.014265, 0.016398, 0.011475, 0.013852, 0.011170, 0.015108, 0.011417, 0.013383 | 0.011065 | 0.013383 | 0.016398 | 3.361e-06 |
| json_filter | 100000 | talma | 0.004093, 0.004233, 0.003860, 0.003855, 0.004051, 0.004009, 0.003958, 0.003927, 0.003923 | 0.003855 | 0.003958 | 0.004233 | 1.315e-08 |
| json_filter | 100000 | talma-parent | 0.004299, 0.004254, 0.004437, 0.004568, 0.004365, 0.004305, 0.004197, 0.004507, 0.004437 | 0.004197 | 0.004365 | 0.004568 | 1.327e-08 |
| json_filter | 100000 | c0 | 0.015873, 0.015752, 0.016108, 0.015966, 0.015825, 0.016132, 0.015817, 0.015883, 0.015760 | 0.015752 | 0.015873 | 0.016132 | 1.738e-08 |
| json_filter | 100000 | c2 | 0.005131, 0.005205, 0.005209, 0.005123, 0.005075, 0.004924, 0.005144, 0.005120, 0.005049 | 0.004924 | 0.005123 | 0.005209 | 6.691e-09 |
| json_filter | 100000 | rust | 0.004308, 0.004095, 0.004088, 0.004308, 0.004072, 0.004163, 0.003945, 0.004026, 0.003975 | 0.003945 | 0.004088 | 0.004308 | 1.510e-08 |
| json_filter | 400000 | talma | 0.013925, 0.013480, 0.013733, 0.013498, 0.013443, 0.013880, 0.013392, 0.013472, 0.013516 | 0.013392 | 0.013498 | 0.013925 | 3.527e-08 |
| json_filter | 400000 | talma-parent | 0.014807, 0.015093, 0.015448, 0.015112, 0.014944, 0.015377, 0.015574, 0.015243, 0.014724 | 0.014724 | 0.015112 | 0.015574 | 7.499e-08 |
| json_filter | 400000 | c0 | 0.062027, 0.060862, 0.061265, 0.060941, 0.061338, 0.062634, 0.061304, 0.061686, 0.061676 | 0.060862 | 0.061338 | 0.062634 | 2.736e-07 |
| json_filter | 400000 | c2 | 0.018522, 0.020883, 0.018012, 0.018396, 0.019476, 0.018698, 0.018654, 0.018563, 0.018966 | 0.018012 | 0.018654 | 0.020883 | 6.298e-07 |
| json_filter | 400000 | rust | 0.013368, 0.012816, 0.013182, 0.013192, 0.013351, 0.013336, 0.013150, 0.013234, 0.013306 | 0.012816 | 0.013234 | 0.013368 | 2.558e-08 |
| json_filter | 1600000 | talma | 0.051959, 0.051547, 0.052162, 0.052618, 0.052081, 0.052215, 0.052200, 0.052262, 0.051940 | 0.051547 | 0.052162 | 0.052618 | 7.472e-08 |
| json_filter | 1600000 | talma-parent | 0.057126, 0.057623, 0.057927, 0.057210, 0.058291, 0.057794, 0.057621, 0.058163, 0.059212 | 0.057126 | 0.057794 | 0.059212 | 3.537e-07 |
| json_filter | 1600000 | c0 | 0.246157, 0.243345, 0.245871, 0.247353, 0.250101, 0.257732, 0.255989, 0.254108, 0.243121 | 0.243121 | 0.247353 | 0.257732 | 2.652e-05 |
| json_filter | 1600000 | c2 | 0.071139, 0.071178, 0.070470, 0.071863, 0.070867, 0.071140, 0.070817, 0.070763, 0.071699 | 0.070470 | 0.071139 | 0.071863 | 1.772e-07 |
| json_filter | 1600000 | rust | 0.050962, 0.050965, 0.050515, 0.051084, 0.051379, 0.050244, 0.051393, 0.050920, 0.050440 | 0.050244 | 0.050962 | 0.051393 | 1.445e-07 |
| expr_interp | 500000 | talma | 0.006533, 0.006479, 0.006143, 0.005921, 0.006529, 0.006374, 0.005983, 0.005943, 0.006117 | 0.005921 | 0.006143 | 0.006533 | 5.810e-08 |
| expr_interp | 500000 | talma-parent | 0.005907, 0.006438, 0.007236, 0.006051, 0.006034, 0.010310, 0.009279, 0.009435, 0.009678 | 0.005907 | 0.007236 | 0.010310 | 2.958e-06 |
| expr_interp | 500000 | c0 | 0.016232, 0.016986, 0.016783, 0.015627, 0.014781, 0.014888, 0.014533, 0.017594, 0.016588 | 0.014533 | 0.016232 | 0.017594 | 1.060e-06 |
| expr_interp | 500000 | c2 | 0.013583, 0.012476, 0.014573, 0.010605, 0.010134, 0.009169, 0.008443, 0.006647, 0.006551 | 0.006551 | 0.010134 | 0.014573 | 7.332e-06 |
| expr_interp | 500000 | rust | 0.006633, 0.006571, 0.006791, 0.006814, 0.006903, 0.011780, 0.011294, 0.010048, 0.011892 | 0.006571 | 0.006903 | 0.011892 | 5.271e-06 |
| expr_interp | 2000000 | talma | 0.050300, 0.050495, 0.050584, 0.051129, 0.051971, 0.051436, 0.046453, 0.043359, 0.051666 | 0.043359 | 0.050584 | 0.051971 | 7.400e-06 |
| expr_interp | 2000000 | talma-parent | 0.053143, 0.049905, 0.050937, 0.050773, 0.052170, 0.049454, 0.049523, 0.050093, 0.051499 | 0.049454 | 0.050773 | 0.053143 | 1.401e-06 |
| expr_interp | 2000000 | c0 | 0.062293, 0.062838, 0.064596, 0.064261, 0.065324, 0.068022, 0.066624, 0.065145, 0.063523 | 0.062293 | 0.064596 | 0.068022 | 2.907e-06 |
| expr_interp | 2000000 | c2 | 0.044126, 0.042121, 0.043180, 0.043899, 0.044966, 0.044757, 0.043858, 0.044806, 0.046422 | 0.042121 | 0.044126 | 0.046422 | 1.307e-06 |
| expr_interp | 2000000 | rust | 0.048808, 0.049541, 0.044471, 0.049469, 0.048782, 0.049177, 0.052015, 0.050153, 0.047073 | 0.044471 | 0.049177 | 0.052015 | 3.891e-06 |
| expr_interp | 8000000 | talma | 0.203772, 0.205380, 0.188443, 0.151336, 0.139215, 0.150677, 0.145603, 0.156469, 0.150763 | 0.139215 | 0.151336 | 0.205380 | 5.985e-04 |
| expr_interp | 8000000 | talma-parent | 0.151147, 0.153324, 0.155309, 0.155491, 0.159487, 0.161279, 0.164228, 0.163475, 0.165929 | 0.151147 | 0.159487 | 0.165929 | 2.449e-05 |
| expr_interp | 8000000 | c0 | 0.235383, 0.237775, 0.240724, 0.258611, 0.253366, 0.252820, 0.238960, 0.240083, 0.239193 | 0.235383 | 0.240083 | 0.258611 | 6.294e-05 |
| expr_interp | 8000000 | c2 | 0.176242, 0.168977, 0.165832, 0.167542, 0.166261, 0.168027, 0.165599, 0.167305, 0.170956 | 0.165599 | 0.167542 | 0.176242 | 9.923e-06 |
| expr_interp | 8000000 | rust | 0.179884, 0.181178, 0.179081, 0.181411, 0.178985, 0.182516, 0.186217, 0.179818, 0.182693 | 0.178985 | 0.181178 | 0.186217 | 4.679e-06 |
| sort_map | 200000 | talma | 0.008992, 0.008573, 0.008236, 0.008908, 0.008279, 0.008174, 0.009544, 0.009235, 0.009300 | 0.008174 | 0.008908 | 0.009544 | 2.304e-07 |
| sort_map | 200000 | talma-parent | 0.008322, 0.008304, 0.008859, 0.008459, 0.008904, 0.008222, 0.009241, 0.008228, 0.008105 | 0.008105 | 0.008322 | 0.009241 | 1.353e-07 |
| sort_map | 200000 | c0 | 0.020759, 0.020871, 0.020934, 0.020992, 0.020209, 0.020129, 0.020716, 0.020444, 0.020739 | 0.020129 | 0.020739 | 0.020992 | 8.651e-08 |
| sort_map | 200000 | c2 | 0.013214, 0.013206, 0.013537, 0.013546, 0.013460, 0.013571, 0.013437, 0.013587, 0.013582 | 0.013206 | 0.013537 | 0.013587 | 2.025e-08 |
| sort_map | 200000 | rust | 0.013605, 0.014166, 0.013563, 0.013748, 0.013701, 0.014036, 0.013646, 0.013494, 0.014137 | 0.013494 | 0.013701 | 0.014166 | 5.845e-08 |
| sort_map | 800000 | talma | 0.036987, 0.036593, 0.035816, 0.036814, 0.037793, 0.037243, 0.039957, 0.039664, 0.041032 | 0.035816 | 0.037243 | 0.041032 | 2.843e-06 |
| sort_map | 800000 | talma-parent | 0.040133, 0.041301, 0.037667, 0.038792, 0.038309, 0.042218, 0.038654, 0.037598, 0.035835 | 0.035835 | 0.038654 | 0.042218 | 3.479e-06 |
| sort_map | 800000 | c0 | 0.089638, 0.086800, 0.086840, 0.089984, 0.089335, 0.089226, 0.089798, 0.089709, 0.089297 | 0.086800 | 0.089335 | 0.089984 | 1.362e-06 |
| sort_map | 800000 | c2 | 0.057420, 0.056014, 0.057258, 0.057283, 0.057004, 0.056520, 0.057339, 0.057041, 0.056826 | 0.056014 | 0.057041 | 0.057420 | 1.848e-07 |
| sort_map | 800000 | rust | 0.057070, 0.056561, 0.056053, 0.057692, 0.057351, 0.057647, 0.056030, 0.055828, 0.056888 | 0.055828 | 0.056888 | 0.057692 | 4.499e-07 |
| sort_map | 3200000 | talma | 0.201760, 0.192072, 0.216538, 0.235762, 0.224448, 0.197531, 0.231194, 0.211836, 0.218344 | 0.192072 | 0.216538 | 0.235762 | 2.010e-04 |
| sort_map | 3200000 | talma-parent | 0.220254, 0.250256, 0.241229, 0.259732, 0.213975, 0.222910, 0.213443, 0.236999, 0.230163 | 0.213443 | 0.230163 | 0.259732 | 2.340e-04 |
| sort_map | 3200000 | c0 | 0.623213, 0.651212, 0.647260, 0.623281, 0.641794, 0.598687, 0.613115, 0.590336, 0.640635 | 0.590336 | 0.623281 | 0.651212 | 4.165e-04 |
| sort_map | 3200000 | c2 | 0.359443, 0.296131, 0.309598, 0.296762, 0.261718, 0.263972, 0.267770, 0.264273, 0.297521 | 0.261718 | 0.296131 | 0.359443 | 8.860e-04 |
| sort_map | 3200000 | rust | 0.396134, 0.363477, 0.367483, 0.340072, 0.413762, 0.396415, 0.350420, 0.362756, 0.304288 | 0.304288 | 0.363477 | 0.413762 | 9.841e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.008298 | 0.008032 | -0.000266 | -3.21% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.031709 | 0.032711 | 0.001002 | +3.16% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.138638 | 0.140664 | 0.002026 | +1.46% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001610 | 0.001769 | 0.000159 | +9.88% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003460 | 0.003251 | -0.000209 | -6.04% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010301 | 0.013111 | 0.002810 | +27.28% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.004365 | 0.003958 | -0.000407 | -9.32% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.015112 | 0.013498 | -0.001614 | -10.68% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.057794 | 0.052162 | -0.005632 | -9.74% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.007236 | 0.006143 | -0.001093 | -15.11% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.050773 | 0.050584 | -0.000189 | -0.37% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.159487 | 0.151336 | -0.008151 | -5.11% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008322 | 0.008908 | 0.000586 | +7.04% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038654 | 0.037243 | -0.001411 | -3.65% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.230163 | 0.216538 | -0.013625 | -5.92% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 4.07x; 64000000->256000000: 4.30x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.84x; 4096->16384: 4.03x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.41x; 400000->1600000: 3.86x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 8.23x; 2000000->8000000: 2.99x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.18x; 800000->3200000: 5.81x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 250740 | 250996 | 251740 | 251244 | 252356 |
| dir_walk | 16384 | 19696 | 19696 | 19696 | 19696 | 19700 |
| json_filter | 1600000 | 107152 | 107292 | 107796 | 107788 | 108168 |
| expr_interp | 8000000 | 501192 | 501248 | 501736 | 501488 | 501852 |
| sort_map | 3200000 | 26508 | 26508 | 26760 | 26752 | 27264 |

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
| T-W1 | semi-met | literal_search, 256000000 buffer bytes | 0.140664 | 1.04x | 0.64x |
| T-W2 | semi-met | dir_walk, 16384 generated files | 0.013111 | 1.30x | 0.98x |
| T-W3 | semi-met | json_filter, 1600000 JSON records | 0.052162 | 0.73x | 1.02x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.151336 | 0.90x | 0.84x |
| T-W5 | beat both | sort_map, 3200000 i64 elements | 0.216538 | 0.73x | 0.60x |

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
