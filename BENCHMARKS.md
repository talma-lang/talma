# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1569191 bytes, sha256 `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.208184 s (min 0.204563 s, max 0.209008 s, population variance 2.929e-06), peak RSS 130748 KiB, interposer malloc/free/live/requested bytes 2884624/36345/2848279/102422528. Scaling medians: single-file single M=250=0.005404 s, single M=500=0.012603 s, single M=1000=0.033482 s; modules modules K=10 per=25=0.005139 s, modules K=20 per=25=0.010621 s, modules K=40 per=25=0.025985 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.208184 |
| self-compile peak RSS (KiB) | 130748 |
| self-compile malloc count | 2884624 |
| self-compile free count | 36345 |
| self-compile live count | 2848279 |
| self-compile requested bytes | 102422528 |
| single M=250 median (s) | 0.005404 |
| single M=500 median (s) | 0.012603 |
| single M=1000 median (s) | 0.033482 |
| modules K=10 per=25 median (s) | 0.005139 |
| modules K=20 per=25 median (s) | 0.010621 |
| modules K=40 per=25 median (s) | 0.025985 |
| seed | `current/frozen.clif` (1569191 bytes, sha256 `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`) |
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
| parent assembler | `/tmp/tw3-assembler-parent/assembler/target/release/talma_assembler` |
| seed path | `current/frozen.clif` |
| seed size | 1569191 bytes |
| seed sha256 | `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.95 2.24 1.83 2/4713 7279 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000582 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/tw3-assembler-parent/current/frozen.clif` |
| parent source | /tmp/tw3-assembler-parent/current/src/compiler.talma |
| parent lib | /tmp/tw3-assembler-parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-q38cui4p/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3518896251 | 3516004292 | -2891959 | -0.0822% | `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce` | `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce` |
| single M=250 | 86575239 | 86481544 | -93695 | -0.1082% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 244060063 | 243879871 | -180192 | -0.0738% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 797203681 | 796850489 | -353192 | -0.0443% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 79992387 | 79896200 | -96187 | -0.1202% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 183643506 | 183458182 | -185324 | -0.1009% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 526893335 | 526529731 | -363604 | -0.0690% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.204563 | 0.208184 | 0.209008 | 2.929e-06 | 1569191 | `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 130748 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2884624 free=36345 live=2848279 requested_bytes=102422528`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 130748 |
| malloc count | 2884624 |
| free count | 36345 |
| live count | 2848279 |
| requested bytes | 102422528 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005341 | 0.005404 | 0.005829 | 2.021e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.012178 | 0.012603 | 0.012814 | 4.784e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.33x |
| single M=1000 | 1000 | 0.031726 | 0.033482 | 0.035096 | 1.282e-06 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.66x |

Step median ratios: single M=250->single M=500: 2.33x; single M=500->single M=1000: 2.66x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005006 | 0.005139 | 0.005229 | 5.117e-09 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010065 | 0.010621 | 0.010998 | 6.521e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.07x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024926 | 0.025985 | 0.026810 | 3.477e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.45x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.07x; modules K=20 per=25->modules K=40 per=25: 2.45x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1569191 bytes, sha256 `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`).
Controlled-input self-compile: parent compiler built from `/tmp/tw3-assembler-parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000627, 0.000615, 0.000598, 0.000582, 0.000641, 0.000660, 0.000621, 0.000585, 0.000627 | 0.000582 | 0.000621 | 0.000660 | 5.838e-10 |
| self-compile | child | 0.209008, 0.204563, 0.204614, 0.208184, 0.207384, 0.206152, 0.208985, 0.208463, 0.208872 | 0.204563 | 0.208184 | 0.209008 | 2.929e-06 |
| self-compile | parent | 0.213724, 0.207926, 0.205310, 0.211248, 0.211483, 0.206697, 0.214332, 0.218383, 0.207095 | 0.205310 | 0.211248 | 0.218383 | 1.645e-05 |
| controlled-input self-compile | child | 0.209008, 0.204563, 0.204614, 0.208184, 0.207384, 0.206152, 0.208985, 0.208463, 0.208872 | 0.204563 | 0.208184 | 0.209008 | 2.929e-06 |
| controlled-input self-compile | parent | 0.208047, 0.202328, 0.204588, 0.202620, 0.206367, 0.205111, 0.203387, 0.204276, 0.205074 | 0.202328 | 0.204588 | 0.208047 | 2.903e-06 |
| single M=250 | child | 0.005447, 0.005375, 0.005341, 0.005354, 0.005404, 0.005517, 0.005495, 0.005829, 0.005387 | 0.005341 | 0.005404 | 0.005829 | 2.021e-08 |
| single M=250 | parent | 0.005467, 0.005303, 0.005179, 0.005346, 0.005358, 0.005598, 0.005505, 0.005556, 0.005630 | 0.005179 | 0.005467 | 0.005630 | 2.021e-08 |
| single M=500 | child | 0.012460, 0.012698, 0.012786, 0.012466, 0.012814, 0.012303, 0.012178, 0.012603, 0.012813 | 0.012178 | 0.012603 | 0.012814 | 4.784e-08 |
| single M=500 | parent | 0.012309, 0.012173, 0.011805, 0.012359, 0.012561, 0.012103, 0.012010, 0.012856, 0.012472 | 0.011805 | 0.012309 | 0.012856 | 8.824e-08 |
| single M=1000 | child | 0.034463, 0.035096, 0.033482, 0.034154, 0.034198, 0.031762, 0.033024, 0.031726, 0.032569 | 0.031726 | 0.033482 | 0.035096 | 1.282e-06 |
| single M=1000 | parent | 0.034178, 0.032547, 0.034018, 0.033011, 0.032046, 0.033957, 0.034574, 0.032658, 0.033675 | 0.032046 | 0.033675 | 0.034574 | 6.682e-07 |
| modules K=10 per=25 | child | 0.005127, 0.005139, 0.005109, 0.005091, 0.005006, 0.005201, 0.005229, 0.005224, 0.005222 | 0.005006 | 0.005139 | 0.005229 | 5.117e-09 |
| modules K=10 per=25 | parent | 0.005223, 0.005215, 0.005442, 0.005371, 0.005224, 0.005711, 0.005233, 0.005243, 0.005219 | 0.005215 | 0.005233 | 0.005711 | 2.486e-08 |
| modules K=20 per=25 | child | 0.010998, 0.010621, 0.010065, 0.010432, 0.010757, 0.010787, 0.010758, 0.010434, 0.010561 | 0.010065 | 0.010621 | 0.010998 | 6.521e-08 |
| modules K=20 per=25 | parent | 0.010687, 0.010604, 0.010406, 0.011001, 0.010644, 0.010010, 0.010111, 0.010577, 0.010540 | 0.010010 | 0.010577 | 0.011001 | 8.051e-08 |
| modules K=40 per=25 | child | 0.026059, 0.026810, 0.025985, 0.025375, 0.026450, 0.026504, 0.024926, 0.025898, 0.025283 | 0.024926 | 0.025985 | 0.026810 | 3.477e-07 |
| modules K=40 per=25 | parent | 0.024790, 0.025227, 0.025538, 0.025947, 0.026486, 0.026432, 0.025805, 0.025452, 0.025243 | 0.024790 | 0.025538 | 0.026486 | 2.842e-07 |

## Parent-versus-child delta

Parent seed `/tmp/tw3-assembler-parent/current/frozen.clif` (1569191 bytes, sha256 `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`), parent source `/tmp/tw3-assembler-parent/current/src/compiler.talma`, parent lib `/tmp/tw3-assembler-parent/current/lib`, and parent assembler `/tmp/tw3-assembler-parent/assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.211248 | 0.208184 | -0.003064 | -1.45% |
| controlled-input self-compile median wall time (s) | 0.204588 | 0.208184 | 0.003596 | +1.76% |
| self-compile peak RSS (KiB) | 130248 | 130748 | 500 | +0.38% |
| own-source compiler source bytes | 789500 | 789500 | 0 | +0.00% |
| own-source CLIF bytes | 1569191 | 1569191 | 0 | +0.00% |
| compiler .text bytes | 330287 | 330127 | -160 | -0.05% |
| self-compile malloc | 2884622 | 2884624 | 2 | +0.00% |
| self-compile free | 36343 | 36345 | 2 | +0.01% |
| self-compile live | 2848279 | 2848279 | 0 | +0.00% |
| self-compile requested_bytes | 102422272 | 102422528 | 256 | +0.00% |
| single M=250 median (s) | 0.005467 | 0.005404 | -0.000063 | -1.15% |
| single M=500 median (s) | 0.012309 | 0.012603 | 0.000294 | +2.39% |
| single M=1000 median (s) | 0.033675 | 0.033482 | -0.000193 | -0.57% |
| modules K=10 per=25 median (s) | 0.005233 | 0.005139 | -0.000094 | -1.80% |
| modules K=20 per=25 median (s) | 0.010577 | 0.010621 | 0.000044 | +0.42% |
| modules K=40 per=25 median (s) | 0.025538 | 0.025985 | 0.000447 | +1.75% |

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
| literal_search | 256000000 (buffer bytes) | 0.161384 | 0.230614 | 0.091535 | 0.198615 | 0.70x | 1.76x | 0.81x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010153 | 0.009808 | 0.009592 | 0.011285 | 1.04x | 1.06x | 0.90x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.073406 | 0.242235 | 0.069849 | 0.050293 | 0.30x | 1.05x | 1.46x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.087910 | 0.167176 | 0.092265 | 0.098300 | 0.53x | 0.95x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.179932 | 0.399077 | 0.256926 | 0.258975 | 0.45x | 0.70x | 0.69x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1569191 bytes, sha256 `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `6c285ab9913b2370c0585e2ae489ffa35025b9b39573d7b74c08fff03f490254` |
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
| instrument floor | 0.000833 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/tw3-assembler-parent/current/frozen.clif` (1569191 bytes, sha256 `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`) |
| parent assembler | `/tmp/tw3-assembler-parent/assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/tw3-assembler-parent/stdlib/lib` |
| parent stdlib tree sha256 | `6c285ab9913b2370c0585e2ae489ffa35025b9b39573d7b74c08fff03f490254` |
| parent workload root | `/tmp/tw3-assembler-parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/tw3-assembler-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/tw3-assembler-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `17cef1e03c41c9f91674e5adda140e0054504b9add2567052a3e38f08f6867b2` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `17cef1e03c41c9f91674e5adda140e0054504b9add2567052a3e38f08f6867b2` |
| json_filter | parent | `/tmp/tw3-assembler-parent/benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| expr_interp | parent | `/tmp/tw3-assembler-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/tw3-assembler-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.010851 | 0.011169 | 0.011815 | 8.593e-08 | 0.014810 | 0.015286 | 0.015419 | 3.637e-08 | 0.006499 | 0.006764 | 0.007343 | 7.442e-08 | 0.013585 | 0.013765 | 0.014091 | 2.014e-08 | 0.73x | 1.65x | 0.81x |
| 64000000 | 0.040973 | 0.041825 | 0.044008 | 9.310e-07 | 0.055935 | 0.057617 | 0.058947 | 9.919e-07 | 0.022838 | 0.023715 | 0.025331 | 5.160e-07 | 0.049671 | 0.050846 | 0.051369 | 3.125e-07 | 0.73x | 1.76x | 0.82x |
| 256000000 | 0.160114 | 0.161384 | 0.165495 | 2.805e-06 | 0.221862 | 0.230614 | 0.231444 | 1.361e-05 | 0.090520 | 0.091535 | 0.098168 | 4.861e-06 | 0.197890 | 0.198615 | 0.199929 | 4.773e-07 | 0.70x | 1.76x | 0.81x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001551 | 0.001568 | 0.001814 | 7.051e-09 | 0.001517 | 0.001524 | 0.001968 | 2.999e-08 | 0.001508 | 0.001567 | 0.001779 | 1.065e-08 | 0.001703 | 0.001718 | 0.001828 | 2.386e-09 | 1.03x | 1.00x | 0.91x |
| 4096 | 0.003189 | 0.003202 | 0.003770 | 4.330e-08 | 0.003076 | 0.003116 | 0.003310 | 6.323e-09 | 0.003081 | 0.003115 | 0.003425 | 1.063e-08 | 0.003400 | 0.003582 | 0.003623 | 4.771e-09 | 1.03x | 1.03x | 0.89x |
| 16384 | 0.009791 | 0.010153 | 0.013354 | 1.077e-06 | 0.009588 | 0.009808 | 0.010205 | 3.269e-08 | 0.009459 | 0.009592 | 0.010620 | 1.213e-07 | 0.011180 | 0.011285 | 0.011644 | 2.585e-08 | 1.04x | 1.06x | 0.90x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.005187 | 0.005446 | 0.005917 | 5.889e-08 | 0.015502 | 0.015995 | 0.016341 | 5.820e-08 | 0.004998 | 0.005082 | 0.005406 | 2.628e-08 | 0.003744 | 0.003853 | 0.003973 | 4.331e-09 | 0.34x | 1.07x | 1.41x |
| 400000 | 0.018403 | 0.018916 | 0.019427 | 8.573e-08 | 0.060088 | 0.060472 | 0.062030 | 3.193e-07 | 0.017711 | 0.018084 | 0.019088 | 1.933e-07 | 0.012728 | 0.012897 | 0.013129 | 1.547e-08 | 0.31x | 1.05x | 1.47x |
| 1600000 | 0.072482 | 0.073406 | 0.075225 | 7.235e-07 | 0.241148 | 0.242235 | 0.245042 | 1.855e-06 | 0.069582 | 0.069849 | 0.070261 | 4.924e-08 | 0.049747 | 0.050293 | 0.052119 | 5.290e-07 | 0.30x | 1.05x | 1.46x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005790 | 0.006082 | 0.006435 | 4.925e-08 | 0.010799 | 0.011238 | 0.012135 | 1.549e-07 | 0.005815 | 0.006009 | 0.007118 | 1.646e-07 | 0.006403 | 0.006535 | 0.007689 | 1.775e-07 | 0.54x | 1.01x | 0.93x |
| 2000000 | 0.020737 | 0.021987 | 0.022872 | 5.108e-07 | 0.041558 | 0.042286 | 0.043255 | 2.789e-07 | 0.022027 | 0.022568 | 0.023462 | 1.748e-07 | 0.023481 | 0.024711 | 0.028779 | 2.086e-06 | 0.52x | 0.97x | 0.89x |
| 8000000 | 0.086174 | 0.087910 | 0.090696 | 1.404e-06 | 0.165362 | 0.167176 | 0.168177 | 5.879e-07 | 0.088183 | 0.092265 | 0.093477 | 3.109e-06 | 0.096080 | 0.098300 | 0.101205 | 2.267e-06 | 0.53x | 0.95x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008205 | 0.008489 | 0.009219 | 1.452e-07 | 0.019796 | 0.020420 | 0.020944 | 1.043e-07 | 0.013049 | 0.013360 | 0.013493 | 1.508e-08 | 0.013004 | 0.013393 | 0.013718 | 3.790e-08 | 0.42x | 0.64x | 0.63x |
| 800000 | 0.036990 | 0.038787 | 0.040257 | 9.996e-07 | 0.085933 | 0.086238 | 0.090789 | 2.808e-06 | 0.054596 | 0.055815 | 0.057473 | 5.102e-07 | 0.055285 | 0.056489 | 0.058148 | 7.503e-07 | 0.45x | 0.69x | 0.69x |
| 3200000 | 0.176816 | 0.179932 | 0.212869 | 1.498e-04 | 0.392950 | 0.399077 | 0.419909 | 7.722e-05 | 0.253366 | 0.256926 | 0.260816 | 5.587e-06 | 0.253809 | 0.258975 | 0.261553 | 8.362e-06 | 0.45x | 0.70x | 0.69x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000917, 0.000833, 0.000868, 0.000926, 0.000901, 0.000886, 0.000898, 0.000891, 0.000888 | 0.000833 | 0.000891 | 0.000926 | 6.626e-10 |
| literal_search | 16000000 | talma | 0.011082, 0.011071, 0.010851, 0.011103, 0.011815, 0.011305, 0.011567, 0.011586, 0.011169 | 0.010851 | 0.011169 | 0.011815 | 8.593e-08 |
| literal_search | 16000000 | talma-parent | 0.009293, 0.009304, 0.009819, 0.010453, 0.009879, 0.010229, 0.009478, 0.009679, 0.010865 | 0.009293 | 0.009819 | 0.010865 | 2.557e-07 |
| literal_search | 16000000 | c0 | 0.015286, 0.015306, 0.015082, 0.015387, 0.015040, 0.014810, 0.015302, 0.015040, 0.015419 | 0.014810 | 0.015286 | 0.015419 | 3.637e-08 |
| literal_search | 16000000 | c2 | 0.006764, 0.006521, 0.007186, 0.006789, 0.006625, 0.007343, 0.006499, 0.006652, 0.006861 | 0.006499 | 0.006764 | 0.007343 | 7.442e-08 |
| literal_search | 16000000 | rust | 0.013632, 0.013694, 0.013876, 0.014091, 0.013780, 0.013765, 0.013585, 0.013782, 0.013681 | 0.013585 | 0.013765 | 0.014091 | 2.014e-08 |
| literal_search | 64000000 | talma | 0.041453, 0.041121, 0.044008, 0.042633, 0.041825, 0.041220, 0.040973, 0.042317, 0.043059 | 0.040973 | 0.041825 | 0.044008 | 9.310e-07 |
| literal_search | 64000000 | talma-parent | 0.035089, 0.036594, 0.036582, 0.034354, 0.035062, 0.037830, 0.034880, 0.039116, 0.035723 | 0.034354 | 0.035723 | 0.039116 | 2.148e-06 |
| literal_search | 64000000 | c0 | 0.057617, 0.058252, 0.056662, 0.055935, 0.058211, 0.058947, 0.058666, 0.056933, 0.056539 | 0.055935 | 0.057617 | 0.058947 | 9.919e-07 |
| literal_search | 64000000 | c2 | 0.023382, 0.024271, 0.023715, 0.023767, 0.022847, 0.025331, 0.023865, 0.023461, 0.022838 | 0.022838 | 0.023715 | 0.025331 | 5.160e-07 |
| literal_search | 64000000 | rust | 0.049955, 0.051088, 0.049671, 0.050999, 0.050284, 0.051167, 0.050329, 0.051369, 0.050846 | 0.049671 | 0.050846 | 0.051369 | 3.125e-07 |
| literal_search | 256000000 | talma | 0.164127, 0.162007, 0.165495, 0.161192, 0.160482, 0.160114, 0.160750, 0.161384, 0.161650 | 0.160114 | 0.161384 | 0.165495 | 2.805e-06 |
| literal_search | 256000000 | talma-parent | 0.138695, 0.139215, 0.139070, 0.142903, 0.133688, 0.133728, 0.135625, 0.138077, 0.134130 | 0.133688 | 0.138077 | 0.142903 | 8.819e-06 |
| literal_search | 256000000 | c0 | 0.230859, 0.230846, 0.221862, 0.230614, 0.223709, 0.228877, 0.230829, 0.223234, 0.231444 | 0.221862 | 0.230614 | 0.231444 | 1.361e-05 |
| literal_search | 256000000 | c2 | 0.091574, 0.090520, 0.092720, 0.090845, 0.098168, 0.090950, 0.091535, 0.091820, 0.091381 | 0.090520 | 0.091535 | 0.098168 | 4.861e-06 |
| literal_search | 256000000 | rust | 0.198383, 0.197890, 0.198936, 0.199158, 0.199929, 0.198615, 0.199889, 0.198084, 0.198425 | 0.197890 | 0.198615 | 0.199929 | 4.773e-07 |
| dir_walk | 1024 | talma | 0.001690, 0.001652, 0.001814, 0.001568, 0.001563, 0.001556, 0.001551, 0.001551, 0.001598 | 0.001551 | 0.001568 | 0.001814 | 7.051e-09 |
| dir_walk | 1024 | talma-parent | 0.001588, 0.001543, 0.001541, 0.001584, 0.001534, 0.001549, 0.001569, 0.001771, 0.001561 | 0.001534 | 0.001561 | 0.001771 | 4.774e-09 |
| dir_walk | 1024 | c0 | 0.001524, 0.001517, 0.001522, 0.001520, 0.001518, 0.001934, 0.001968, 0.001671, 0.001584 | 0.001517 | 0.001524 | 0.001968 | 2.999e-08 |
| dir_walk | 1024 | c2 | 0.001513, 0.001508, 0.001567, 0.001527, 0.001527, 0.001779, 0.001571, 0.001772, 0.001676 | 0.001508 | 0.001567 | 0.001779 | 1.065e-08 |
| dir_walk | 1024 | rust | 0.001716, 0.001703, 0.001709, 0.001718, 0.001827, 0.001792, 0.001725, 0.001718, 0.001828 | 0.001703 | 0.001718 | 0.001828 | 2.386e-09 |
| dir_walk | 4096 | talma | 0.003770, 0.003207, 0.003207, 0.003189, 0.003202, 0.003193, 0.003191, 0.003194, 0.003609 | 0.003189 | 0.003202 | 0.003770 | 4.330e-08 |
| dir_walk | 4096 | talma-parent | 0.003318, 0.003171, 0.003279, 0.003373, 0.003154, 0.003251, 0.003172, 0.003200, 0.003149 | 0.003149 | 0.003200 | 0.003373 | 5.680e-09 |
| dir_walk | 4096 | c0 | 0.003116, 0.003199, 0.003310, 0.003121, 0.003103, 0.003076, 0.003078, 0.003088, 0.003251 | 0.003076 | 0.003116 | 0.003310 | 6.323e-09 |
| dir_walk | 4096 | c2 | 0.003156, 0.003081, 0.003250, 0.003425, 0.003140, 0.003098, 0.003107, 0.003113, 0.003115 | 0.003081 | 0.003115 | 0.003425 | 1.063e-08 |
| dir_walk | 4096 | rust | 0.003571, 0.003468, 0.003400, 0.003606, 0.003585, 0.003582, 0.003600, 0.003570, 0.003623 | 0.003400 | 0.003582 | 0.003623 | 4.771e-09 |
| dir_walk | 16384 | talma | 0.013354, 0.011163, 0.010158, 0.010153, 0.010673, 0.010135, 0.010037, 0.010142, 0.009791 | 0.009791 | 0.010153 | 0.013354 | 1.077e-06 |
| dir_walk | 16384 | talma-parent | 0.009869, 0.009868, 0.011410, 0.009821, 0.010091, 0.009817, 0.010229, 0.009870, 0.009997 | 0.009817 | 0.009870 | 0.011410 | 2.290e-07 |
| dir_walk | 16384 | c0 | 0.009808, 0.009732, 0.010205, 0.009960, 0.009738, 0.010032, 0.009801, 0.009588, 0.010023 | 0.009588 | 0.009808 | 0.010205 | 3.269e-08 |
| dir_walk | 16384 | c2 | 0.009488, 0.010620, 0.009459, 0.009540, 0.009743, 0.009532, 0.009592, 0.009994, 0.009825 | 0.009459 | 0.009592 | 0.010620 | 1.213e-07 |
| dir_walk | 16384 | rust | 0.011644, 0.011285, 0.011189, 0.011255, 0.011291, 0.011550, 0.011498, 0.011180, 0.011237 | 0.011180 | 0.011285 | 0.011644 | 2.585e-08 |
| json_filter | 100000 | talma | 0.005442, 0.005259, 0.005738, 0.005446, 0.005621, 0.005917, 0.005677, 0.005198, 0.005187 | 0.005187 | 0.005446 | 0.005917 | 5.889e-08 |
| json_filter | 100000 | talma-parent | 0.005398, 0.005098, 0.005171, 0.005221, 0.005615, 0.005405, 0.005235, 0.005311, 0.005193 | 0.005098 | 0.005235 | 0.005615 | 2.211e-08 |
| json_filter | 100000 | c0 | 0.015995, 0.015982, 0.016161, 0.016033, 0.016341, 0.015502, 0.016153, 0.015668, 0.015933 | 0.015502 | 0.015995 | 0.016341 | 5.820e-08 |
| json_filter | 100000 | c2 | 0.005011, 0.005034, 0.005300, 0.005332, 0.005028, 0.005406, 0.004998, 0.005082, 0.005361 | 0.004998 | 0.005082 | 0.005406 | 2.628e-08 |
| json_filter | 100000 | rust | 0.003952, 0.003917, 0.003973, 0.003744, 0.003837, 0.003853, 0.003889, 0.003833, 0.003848 | 0.003744 | 0.003853 | 0.003973 | 4.331e-09 |
| json_filter | 400000 | talma | 0.019031, 0.018863, 0.018931, 0.018403, 0.019118, 0.019427, 0.018479, 0.018916, 0.018844 | 0.018403 | 0.018916 | 0.019427 | 8.573e-08 |
| json_filter | 400000 | talma-parent | 0.018741, 0.018547, 0.018671, 0.017967, 0.018567, 0.018610, 0.018667, 0.018736, 0.018829 | 0.017967 | 0.018667 | 0.018829 | 5.606e-08 |
| json_filter | 400000 | c0 | 0.060403, 0.060344, 0.061132, 0.060472, 0.060088, 0.060322, 0.061078, 0.062030, 0.060713 | 0.060088 | 0.060472 | 0.062030 | 3.193e-07 |
| json_filter | 400000 | c2 | 0.018197, 0.017955, 0.017791, 0.017711, 0.017788, 0.018084, 0.018187, 0.018755, 0.019088 | 0.017711 | 0.018084 | 0.019088 | 1.933e-07 |
| json_filter | 400000 | rust | 0.012897, 0.012949, 0.013129, 0.012797, 0.012857, 0.012926, 0.012728, 0.013029, 0.012741 | 0.012728 | 0.012897 | 0.013129 | 1.547e-08 |
| json_filter | 1600000 | talma | 0.073204, 0.074141, 0.073904, 0.075225, 0.072615, 0.073031, 0.073406, 0.072482, 0.074465 | 0.072482 | 0.073406 | 0.075225 | 7.235e-07 |
| json_filter | 1600000 | talma-parent | 0.073038, 0.071996, 0.071772, 0.072052, 0.072398, 0.071928, 0.071833, 0.072746, 0.072172 | 0.071772 | 0.072052 | 0.073038 | 1.660e-07 |
| json_filter | 1600000 | c0 | 0.242189, 0.244112, 0.244539, 0.242026, 0.245042, 0.242188, 0.242235, 0.244670, 0.241148 | 0.241148 | 0.242235 | 0.245042 | 1.855e-06 |
| json_filter | 1600000 | c2 | 0.070203, 0.070261, 0.069614, 0.069582, 0.069842, 0.069828, 0.069954, 0.069849, 0.070058 | 0.069582 | 0.069849 | 0.070261 | 4.924e-08 |
| json_filter | 1600000 | rust | 0.051257, 0.050448, 0.052119, 0.049997, 0.049855, 0.049956, 0.049747, 0.050293, 0.050517 | 0.049747 | 0.050293 | 0.052119 | 5.290e-07 |
| expr_interp | 500000 | talma | 0.005841, 0.006278, 0.006082, 0.005790, 0.005798, 0.006006, 0.006177, 0.006286, 0.006435 | 0.005790 | 0.006082 | 0.006435 | 4.925e-08 |
| expr_interp | 500000 | talma-parent | 0.005867, 0.006122, 0.005731, 0.005724, 0.006073, 0.006703, 0.006009, 0.005957, 0.005736 | 0.005724 | 0.005957 | 0.006703 | 8.351e-08 |
| expr_interp | 500000 | c0 | 0.012135, 0.010799, 0.011008, 0.011353, 0.011238, 0.011037, 0.011064, 0.011764, 0.011424 | 0.010799 | 0.011238 | 0.012135 | 1.549e-07 |
| expr_interp | 500000 | c2 | 0.007118, 0.006374, 0.006026, 0.005850, 0.005824, 0.005818, 0.006357, 0.006009, 0.005815 | 0.005815 | 0.006009 | 0.007118 | 1.646e-07 |
| expr_interp | 500000 | rust | 0.006445, 0.007689, 0.006923, 0.007123, 0.006460, 0.006403, 0.006427, 0.007083, 0.006535 | 0.006403 | 0.006535 | 0.007689 | 1.775e-07 |
| expr_interp | 2000000 | talma | 0.021976, 0.022872, 0.020799, 0.022578, 0.022492, 0.020737, 0.022458, 0.021863, 0.021987 | 0.020737 | 0.021987 | 0.022872 | 5.108e-07 |
| expr_interp | 2000000 | talma-parent | 0.022550, 0.021776, 0.022756, 0.024300, 0.022960, 0.022321, 0.022235, 0.022295, 0.022001 | 0.021776 | 0.022321 | 0.024300 | 4.871e-07 |
| expr_interp | 2000000 | c0 | 0.042194, 0.042528, 0.042285, 0.041867, 0.042286, 0.042784, 0.041558, 0.043151, 0.043255 | 0.041558 | 0.042286 | 0.043255 | 2.789e-07 |
| expr_interp | 2000000 | c2 | 0.022568, 0.023462, 0.022878, 0.022987, 0.023211, 0.022488, 0.022412, 0.022027, 0.022536 | 0.022027 | 0.022568 | 0.023462 | 1.748e-07 |
| expr_interp | 2000000 | rust | 0.024900, 0.023714, 0.024704, 0.024708, 0.028779, 0.024932, 0.024711, 0.023481, 0.025531 | 0.023481 | 0.024711 | 0.028779 | 2.086e-06 |
| expr_interp | 8000000 | talma | 0.088287, 0.087148, 0.087887, 0.090696, 0.087910, 0.088414, 0.088781, 0.086174, 0.087321 | 0.086174 | 0.087910 | 0.090696 | 1.404e-06 |
| expr_interp | 8000000 | talma-parent | 0.086669, 0.088050, 0.086847, 0.089087, 0.086134, 0.087645, 0.086757, 0.089391, 0.088646 | 0.086134 | 0.087645 | 0.089391 | 1.215e-06 |
| expr_interp | 8000000 | c0 | 0.165362, 0.168177, 0.166839, 0.167317, 0.167915, 0.166598, 0.167372, 0.167098, 0.167176 | 0.165362 | 0.167176 | 0.168177 | 5.879e-07 |
| expr_interp | 8000000 | c2 | 0.093477, 0.092874, 0.089635, 0.091447, 0.093231, 0.092265, 0.090306, 0.088183, 0.093181 | 0.088183 | 0.092265 | 0.093477 | 3.109e-06 |
| expr_interp | 8000000 | rust | 0.096080, 0.098316, 0.101205, 0.098747, 0.100616, 0.098006, 0.098097, 0.097012, 0.098300 | 0.096080 | 0.098300 | 0.101205 | 2.267e-06 |
| sort_map | 200000 | talma | 0.008309, 0.008251, 0.009067, 0.008205, 0.009219, 0.008489, 0.008213, 0.008541, 0.009022 | 0.008205 | 0.008489 | 0.009219 | 1.452e-07 |
| sort_map | 200000 | talma-parent | 0.008729, 0.009236, 0.009097, 0.008436, 0.008430, 0.008107, 0.009146, 0.009619, 0.008298 | 0.008107 | 0.008729 | 0.009619 | 2.305e-07 |
| sort_map | 200000 | c0 | 0.020401, 0.020399, 0.019796, 0.020420, 0.020944, 0.020225, 0.020543, 0.020873, 0.020610 | 0.019796 | 0.020420 | 0.020944 | 1.043e-07 |
| sort_map | 200000 | c2 | 0.013252, 0.013247, 0.013442, 0.013360, 0.013493, 0.013315, 0.013049, 0.013377, 0.013372 | 0.013049 | 0.013360 | 0.013493 | 1.508e-08 |
| sort_map | 200000 | rust | 0.013718, 0.013470, 0.013342, 0.013409, 0.013420, 0.013227, 0.013135, 0.013004, 0.013393 | 0.013004 | 0.013393 | 0.013718 | 3.790e-08 |
| sort_map | 800000 | talma | 0.040257, 0.038787, 0.039006, 0.036990, 0.037990, 0.038364, 0.039146, 0.037125, 0.039357 | 0.036990 | 0.038787 | 0.040257 | 9.996e-07 |
| sort_map | 800000 | talma-parent | 0.038392, 0.040041, 0.040767, 0.038161, 0.039723, 0.039345, 0.037732, 0.039744, 0.036334 | 0.036334 | 0.039345 | 0.040767 | 1.681e-06 |
| sort_map | 800000 | c0 | 0.089340, 0.086368, 0.086335, 0.086238, 0.090789, 0.086105, 0.085933, 0.085947, 0.086013 | 0.085933 | 0.086238 | 0.090789 | 2.808e-06 |
| sort_map | 800000 | c2 | 0.055815, 0.056173, 0.055747, 0.055767, 0.055700, 0.056432, 0.057473, 0.056020, 0.054596 | 0.054596 | 0.055815 | 0.057473 | 5.102e-07 |
| sort_map | 800000 | rust | 0.055285, 0.055439, 0.056715, 0.056155, 0.058148, 0.056489, 0.055599, 0.057206, 0.056671 | 0.055285 | 0.056489 | 0.058148 | 7.503e-07 |
| sort_map | 3200000 | talma | 0.212869, 0.179133, 0.176816, 0.179932, 0.195128, 0.195097, 0.199900, 0.177244, 0.177878 | 0.176816 | 0.179932 | 0.212869 | 1.498e-04 |
| sort_map | 3200000 | talma-parent | 0.190416, 0.205815, 0.214984, 0.204804, 0.186562, 0.206588, 0.198593, 0.183594, 0.194260 | 0.183594 | 0.198593 | 0.214984 | 9.759e-05 |
| sort_map | 3200000 | c0 | 0.392950, 0.399077, 0.400114, 0.419909, 0.393501, 0.397949, 0.395879, 0.401532, 0.414436 | 0.392950 | 0.399077 | 0.419909 | 7.722e-05 |
| sort_map | 3200000 | c2 | 0.257615, 0.254741, 0.253366, 0.256926, 0.254657, 0.260321, 0.256936, 0.260816, 0.256131 | 0.253366 | 0.256926 | 0.260816 | 5.587e-06 |
| sort_map | 3200000 | rust | 0.253809, 0.257802, 0.259626, 0.260986, 0.261553, 0.254449, 0.258975, 0.261240, 0.254900 | 0.253809 | 0.258975 | 0.261553 | 8.362e-06 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.009819 | 0.011169 | 0.001350 | +13.75% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.035723 | 0.041825 | 0.006102 | +17.08% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.138077 | 0.161384 | 0.023307 | +16.88% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001561 | 0.001568 | 0.000007 | +0.45% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003200 | 0.003202 | 0.000002 | +0.06% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009870 | 0.010153 | 0.000283 | +2.87% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.005235 | 0.005446 | 0.000211 | +4.03% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.018667 | 0.018916 | 0.000249 | +1.33% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.072052 | 0.073406 | 0.001354 | +1.88% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005957 | 0.006082 | 0.000125 | +2.10% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022321 | 0.021987 | -0.000334 | -1.50% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087645 | 0.087910 | 0.000265 | +0.30% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008729 | 0.008489 | -0.000240 | -2.75% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.039345 | 0.038787 | -0.000558 | -1.42% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.198593 | 0.179932 | -0.018661 | -9.40% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.74x; 64000000->256000000: 3.86x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.04x; 4096->16384: 3.17x. Linear in visited directory entries and files: one opendir/readdir/stat pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.47x; 400000->1600000: 3.88x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.62x; 2000000->8000000: 4.00x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.57x; 800000->3200000: 4.64x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251508 | 251764 | 252000 | 251972 |
| dir_walk | 16384 | 18504 | 18504 | 18504 | 18504 | 18508 |
| json_filter | 1600000 | 107296 | 107296 | 107788 | 107556 | 108152 |
| expr_interp | 8000000 | 501444 | 501508 | 501728 | 501764 | 502368 |
| sort_map | 3200000 | 26436 | 26500 | 26764 | 26760 | 27368 |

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
- `dir_walk` is filesystem and page-cache sensitive. Timed runs are warm after the warm-up, and include opendir/readdir/stat calls. The current `benchmarks/workloads/dir_walk/dir_walk.talma` source uses `statPathInto` with a 32-byte caller buffer; the historical `F008`/`F029` observation recorded one 48-byte `Stat` cell per `statPath` call, and this workload does not close `F008` or `F029`.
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
| T-W1 | semi-met | literal_search, 256000000 buffer bytes | 0.163000 | 1.77x | 0.82x |
| T-W2 | semi-met | dir_walk, 16384 generated files | 0.011635 | 1.22x | 1.04x |
| T-W3 | not met | json_filter, 1600000 JSON records | 0.140291 | 1.98x | 2.81x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.087715 | 0.96x | 0.89x |
| T-W5 | beat both | sort_map, 3200000 i64 elements | 0.192703 | 0.75x | 0.74x |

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
