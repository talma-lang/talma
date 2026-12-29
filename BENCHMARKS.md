# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1569191 bytes, sha256 `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.208852 s (min 0.205202 s, max 0.213593 s, population variance 6.028e-06), peak RSS 130392 KiB, interposer malloc/free/live/requested bytes 2884624/36345/2848279/102422528. Scaling medians: single-file single M=250=0.005478 s, single M=500=0.011990 s, single M=1000=0.033112 s; modules modules K=10 per=25=0.005416 s, modules K=20 per=25=0.010304 s, modules K=40 per=25=0.025700 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.208852 |
| self-compile peak RSS (KiB) | 130392 |
| self-compile malloc count | 2884624 |
| self-compile free count | 36345 |
| self-compile live count | 2848279 |
| self-compile requested bytes | 102422528 |
| single M=250 median (s) | 0.005478 |
| single M=500 median (s) | 0.011990 |
| single M=1000 median (s) | 0.033112 |
| modules K=10 per=25 median (s) | 0.005416 |
| modules K=20 per=25 median (s) | 0.010304 |
| modules K=40 per=25 median (s) | 0.025700 |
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
| parent assembler | `assembler/target/release/talma_assembler` |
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
| host loadavg | 1.24 1.00 0.83 1/4634 1159 |
| cpu frequency | 5502.814 MHz |
| empty-process floor | 0.000567 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/tw3-parent/current/frozen.clif` |
| parent source | /tmp/tw3-parent/current/src/compiler.talma |
| parent lib | /tmp/tw3-parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-vf96lvct/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3518085766 | 3518896251 | 810485 | +0.0230% | `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce` | `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce` |
| single M=250 | 86579135 | 86575239 | -3896 | -0.0045% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 244068313 | 244060063 | -8250 | -0.0034% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 797220209 | 797203681 | -16528 | -0.0021% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 79995058 | 79992387 | -2671 | -0.0033% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 183649058 | 183643506 | -5552 | -0.0030% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 526906287 | 526893335 | -12952 | -0.0025% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.205202 | 0.208852 | 0.213593 | 6.028e-06 | 1569191 | `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 130392 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2884624 free=36345 live=2848279 requested_bytes=102422528`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 130392 |
| malloc count | 2884624 |
| free count | 36345 |
| live count | 2848279 |
| requested bytes | 102422528 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005402 | 0.005478 | 0.005805 | 1.808e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011840 | 0.011990 | 0.012578 | 8.985e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.19x |
| single M=1000 | 1000 | 0.032206 | 0.033112 | 0.034701 | 9.185e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.76x |

Step median ratios: single M=250->single M=500: 2.19x; single M=500->single M=1000: 2.76x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005088 | 0.005416 | 0.005769 | 3.637e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.009772 | 0.010304 | 0.010928 | 1.552e-07 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.90x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024701 | 0.025700 | 0.025930 | 1.390e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.49x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.90x; modules K=20 per=25->modules K=40 per=25: 2.49x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1569191 bytes, sha256 `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`).
Controlled-input self-compile: parent compiler built from `/tmp/tw3-parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.001002, 0.000623, 0.000967, 0.000817, 0.000669, 0.000642, 0.000567, 0.000607, 0.000603 | 0.000567 | 0.000642 | 0.001002 | 2.421e-08 |
| self-compile | child | 0.208249, 0.211714, 0.208852, 0.207068, 0.206363, 0.213593, 0.209501, 0.209172, 0.205202 | 0.205202 | 0.208852 | 0.213593 | 6.028e-06 |
| self-compile | parent | 0.202990, 0.199265, 0.199755, 0.201574, 0.202860, 0.199334, 0.203568, 0.204963, 0.199953 | 0.199265 | 0.201574 | 0.204963 | 3.934e-06 |
| controlled-input self-compile | child | 0.208249, 0.211714, 0.208852, 0.207068, 0.206363, 0.213593, 0.209501, 0.209172, 0.205202 | 0.205202 | 0.208852 | 0.213593 | 6.028e-06 |
| controlled-input self-compile | parent | 0.207364, 0.206256, 0.209256, 0.208643, 0.207419, 0.210212, 0.206741, 0.206463, 0.205814 | 0.205814 | 0.207364 | 0.210212 | 1.974e-06 |
| single M=250 | child | 0.005441, 0.005408, 0.005581, 0.005402, 0.005572, 0.005478, 0.005805, 0.005695, 0.005413 | 0.005402 | 0.005478 | 0.005805 | 1.808e-08 |
| single M=250 | parent | 0.005410, 0.005614, 0.005469, 0.005414, 0.005458, 0.005781, 0.005445, 0.005621, 0.005706 | 0.005410 | 0.005469 | 0.005781 | 1.676e-08 |
| single M=500 | child | 0.011845, 0.011840, 0.012578, 0.011990, 0.011866, 0.012303, 0.012462, 0.012555, 0.011937 | 0.011840 | 0.011990 | 0.012578 | 8.985e-08 |
| single M=500 | parent | 0.012240, 0.012478, 0.012594, 0.012726, 0.012252, 0.012585, 0.011874, 0.012016, 0.012054 | 0.011874 | 0.012252 | 0.012726 | 7.864e-08 |
| single M=1000 | child | 0.034535, 0.033112, 0.032206, 0.032224, 0.032945, 0.033486, 0.034462, 0.034701, 0.032357 | 0.032206 | 0.033112 | 0.034701 | 9.185e-07 |
| single M=1000 | parent | 0.033794, 0.033672, 0.033283, 0.034382, 0.032652, 0.033583, 0.032789, 0.034357, 0.033262 | 0.032652 | 0.033583 | 0.034382 | 3.284e-07 |
| modules K=10 per=25 | child | 0.005088, 0.005338, 0.005769, 0.005416, 0.005545, 0.005269, 0.005257, 0.005574, 0.005444 | 0.005088 | 0.005416 | 0.005769 | 3.637e-08 |
| modules K=10 per=25 | parent | 0.005096, 0.004976, 0.004798, 0.005288, 0.005219, 0.005502, 0.005041, 0.005191, 0.005208 | 0.004798 | 0.005191 | 0.005502 | 3.574e-08 |
| modules K=20 per=25 | child | 0.010871, 0.010892, 0.010402, 0.010304, 0.010928, 0.010232, 0.010033, 0.009772, 0.010104 | 0.009772 | 0.010304 | 0.010928 | 1.552e-07 |
| modules K=20 per=25 | parent | 0.010330, 0.010305, 0.010461, 0.011049, 0.010218, 0.010747, 0.010432, 0.010693, 0.009896 | 0.009896 | 0.010432 | 0.011049 | 1.002e-07 |
| modules K=40 per=25 | child | 0.024701, 0.025930, 0.025769, 0.025262, 0.025775, 0.025724, 0.025700, 0.025250, 0.025229 | 0.024701 | 0.025700 | 0.025930 | 1.390e-07 |
| modules K=40 per=25 | parent | 0.025191, 0.025014, 0.024848, 0.025185, 0.025448, 0.025432, 0.025148, 0.025239, 0.025911 | 0.024848 | 0.025191 | 0.025911 | 8.241e-08 |

## Parent-versus-child delta

Parent seed `/tmp/tw3-parent/current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`), parent source `/tmp/tw3-parent/current/src/compiler.talma`, parent lib `/tmp/tw3-parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.201574 | 0.208852 | 0.007278 | +3.61% |
| controlled-input self-compile median wall time (s) | 0.207364 | 0.208852 | 0.001488 | +0.72% |
| self-compile peak RSS (KiB) | 128288 | 130392 | 2104 | +1.64% |
| own-source compiler source bytes | 777635 | 789500 | 11865 | +1.53% |
| own-source CLIF bytes | 1535983 | 1569191 | 33208 | +2.16% |
| compiler .text bytes | 323271 | 330287 | 7016 | +2.17% |
| self-compile malloc | 2828225 | 2884624 | 56399 | +1.99% |
| self-compile free | 35879 | 36345 | 466 | +1.30% |
| self-compile live | 2792346 | 2848279 | 55933 | +2.00% |
| self-compile requested_bytes | 100658600 | 102422528 | 1763928 | +1.75% |
| single M=250 median (s) | 0.005469 | 0.005478 | 0.000009 | +0.16% |
| single M=500 median (s) | 0.012252 | 0.011990 | -0.000262 | -2.14% |
| single M=1000 median (s) | 0.033583 | 0.033112 | -0.000471 | -1.40% |
| modules K=10 per=25 median (s) | 0.005191 | 0.005416 | 0.000225 | +4.33% |
| modules K=20 per=25 median (s) | 0.010432 | 0.010304 | -0.000128 | -1.23% |
| modules K=40 per=25 median (s) | 0.025191 | 0.025700 | 0.000509 | +2.02% |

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
| literal_search | 256000000 (buffer bytes) | 0.139331 | 0.231265 | 0.091814 | 0.199334 | 0.60x | 1.52x | 0.70x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010103 | 0.009841 | 0.009743 | 0.011490 | 1.03x | 1.04x | 0.88x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.073063 | 0.244818 | 0.070648 | 0.050090 | 0.30x | 1.03x | 1.46x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.088968 | 0.167505 | 0.091217 | 0.098579 | 0.53x | 0.98x | 0.90x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.200463 | 0.426708 | 0.259611 | 0.262860 | 0.47x | 0.77x | 0.76x | byte-equal (`cmp` exit 0) |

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
| instrument floor | 0.000834 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/tw3-parent/current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/tw3-parent/stdlib/lib` |
| parent stdlib tree sha256 | `6c285ab9913b2370c0585e2ae489ffa35025b9b39573d7b74c08fff03f490254` |
| parent workload root | `/tmp/tw3-parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/tw3-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/tw3-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `17cef1e03c41c9f91674e5adda140e0054504b9add2567052a3e38f08f6867b2` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `17cef1e03c41c9f91674e5adda140e0054504b9add2567052a3e38f08f6867b2` |
| json_filter | parent | `/tmp/tw3-parent/benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| expr_interp | parent | `/tmp/tw3-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/tw3-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.009259 | 0.009648 | 0.010544 | 2.424e-07 | 0.015014 | 0.015319 | 0.015557 | 2.625e-08 | 0.006531 | 0.006686 | 0.006792 | 4.976e-09 | 0.013525 | 0.013775 | 0.014060 | 3.999e-08 | 0.63x | 1.44x | 0.70x |
| 64000000 | 0.034219 | 0.036169 | 0.039210 | 2.130e-06 | 0.056613 | 0.057429 | 0.058761 | 5.500e-07 | 0.022825 | 0.023633 | 0.024562 | 1.910e-07 | 0.050686 | 0.050968 | 0.051372 | 4.878e-08 | 0.63x | 1.53x | 0.71x |
| 256000000 | 0.135747 | 0.139331 | 0.149177 | 2.315e-05 | 0.222691 | 0.231265 | 0.233244 | 1.316e-05 | 0.090309 | 0.091814 | 0.098269 | 5.018e-06 | 0.197724 | 0.199334 | 0.201476 | 9.833e-07 | 0.60x | 1.52x | 0.70x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001547 | 0.001571 | 0.002016 | 1.949e-08 | 0.001516 | 0.001523 | 0.001609 | 8.684e-10 | 0.001452 | 0.001532 | 0.001636 | 2.617e-09 | 0.001608 | 0.001695 | 0.001874 | 6.468e-09 | 1.03x | 1.03x | 0.93x |
| 4096 | 0.003162 | 0.003207 | 0.004295 | 1.162e-07 | 0.003163 | 0.003267 | 0.003554 | 1.741e-08 | 0.003150 | 0.003195 | 0.003475 | 1.035e-08 | 0.003610 | 0.003655 | 0.003793 | 2.581e-09 | 0.98x | 1.00x | 0.88x |
| 16384 | 0.009862 | 0.010103 | 0.012585 | 1.170e-06 | 0.009615 | 0.009841 | 0.011225 | 2.346e-07 | 0.009620 | 0.009743 | 0.017556 | 5.912e-06 | 0.010976 | 0.011490 | 0.014161 | 8.858e-07 | 1.03x | 1.04x | 0.88x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.005319 | 0.005456 | 0.005832 | 2.204e-08 | 0.015748 | 0.015885 | 0.016317 | 2.348e-08 | 0.005028 | 0.005146 | 0.005428 | 2.257e-08 | 0.003820 | 0.003872 | 0.004075 | 6.090e-09 | 0.34x | 1.06x | 1.41x |
| 400000 | 0.018450 | 0.018761 | 0.019182 | 4.809e-08 | 0.060979 | 0.062014 | 0.062571 | 2.466e-07 | 0.017802 | 0.018062 | 0.018797 | 7.856e-08 | 0.012810 | 0.013320 | 0.013977 | 1.058e-07 | 0.30x | 1.04x | 1.41x |
| 1600000 | 0.072238 | 0.073063 | 0.075788 | 8.807e-07 | 0.241534 | 0.244818 | 0.246531 | 2.209e-06 | 0.069861 | 0.070648 | 0.072039 | 5.335e-07 | 0.049788 | 0.050090 | 0.051098 | 1.656e-07 | 0.30x | 1.03x | 1.46x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005807 | 0.006016 | 0.006546 | 5.338e-08 | 0.010911 | 0.011169 | 0.011732 | 7.911e-08 | 0.005816 | 0.005868 | 0.006263 | 2.700e-08 | 0.006490 | 0.006840 | 0.007838 | 2.089e-07 | 0.54x | 1.03x | 0.88x |
| 2000000 | 0.021377 | 0.022255 | 0.023696 | 5.331e-07 | 0.042182 | 0.042574 | 0.043416 | 1.385e-07 | 0.022273 | 0.023082 | 0.024882 | 4.455e-07 | 0.024107 | 0.024847 | 0.025528 | 1.672e-07 | 0.52x | 0.96x | 0.90x |
| 8000000 | 0.087939 | 0.088968 | 0.091619 | 9.846e-07 | 0.166102 | 0.167505 | 0.168245 | 5.581e-07 | 0.089427 | 0.091217 | 0.092750 | 1.136e-06 | 0.096539 | 0.098579 | 0.103349 | 4.097e-06 | 0.53x | 0.98x | 0.90x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008192 | 0.008551 | 0.009451 | 2.420e-07 | 0.019969 | 0.020571 | 0.021324 | 1.516e-07 | 0.013133 | 0.013400 | 0.013604 | 2.861e-08 | 0.013144 | 0.013529 | 0.014225 | 8.418e-08 | 0.42x | 0.64x | 0.63x |
| 800000 | 0.037110 | 0.039531 | 0.041265 | 1.376e-06 | 0.086517 | 0.087168 | 0.089275 | 1.134e-06 | 0.055725 | 0.055997 | 0.056216 | 1.983e-08 | 0.054881 | 0.057217 | 0.058840 | 1.226e-06 | 0.45x | 0.71x | 0.69x |
| 3200000 | 0.179107 | 0.200463 | 0.214209 | 1.190e-04 | 0.403174 | 0.426708 | 0.439291 | 1.951e-04 | 0.257755 | 0.259611 | 0.264972 | 5.897e-06 | 0.258594 | 0.262860 | 0.271159 | 1.141e-05 | 0.47x | 0.77x | 0.76x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000949, 0.000977, 0.000943, 0.000834, 0.000909, 0.000992, 0.000906, 0.000894, 0.000879 | 0.000834 | 0.000909 | 0.000992 | 2.208e-09 |
| literal_search | 16000000 | talma | 0.009448, 0.009259, 0.009294, 0.010329, 0.010544, 0.010056, 0.009355, 0.009648, 0.010426 | 0.009259 | 0.009648 | 0.010544 | 2.424e-07 |
| literal_search | 16000000 | talma-parent | 0.009477, 0.009881, 0.009179, 0.010927, 0.009894, 0.009783, 0.009234, 0.009951, 0.009794 | 0.009179 | 0.009794 | 0.010927 | 2.354e-07 |
| literal_search | 16000000 | c0 | 0.015037, 0.015557, 0.015208, 0.015198, 0.015383, 0.015337, 0.015014, 0.015344, 0.015319 | 0.015014 | 0.015319 | 0.015557 | 2.625e-08 |
| literal_search | 16000000 | c2 | 0.006705, 0.006683, 0.006720, 0.006792, 0.006531, 0.006636, 0.006741, 0.006686, 0.006634 | 0.006531 | 0.006686 | 0.006792 | 4.976e-09 |
| literal_search | 16000000 | rust | 0.013564, 0.014045, 0.013814, 0.014060, 0.013775, 0.013903, 0.013558, 0.013525, 0.013585 | 0.013525 | 0.013775 | 0.014060 | 3.999e-08 |
| literal_search | 64000000 | talma | 0.039210, 0.037424, 0.037492, 0.036169, 0.034906, 0.036879, 0.035133, 0.035997, 0.034219 | 0.034219 | 0.036169 | 0.039210 | 2.130e-06 |
| literal_search | 64000000 | talma-parent | 0.034166, 0.034851, 0.034652, 0.034516, 0.034970, 0.037088, 0.034713, 0.034398, 0.036214 | 0.034166 | 0.034713 | 0.037088 | 8.129e-07 |
| literal_search | 64000000 | c0 | 0.056781, 0.058761, 0.057886, 0.056613, 0.058634, 0.056835, 0.057083, 0.057511, 0.057429 | 0.056613 | 0.057429 | 0.058761 | 5.500e-07 |
| literal_search | 64000000 | c2 | 0.023662, 0.023633, 0.024562, 0.022825, 0.023555, 0.023398, 0.023369, 0.023886, 0.023724 | 0.022825 | 0.023633 | 0.024562 | 1.910e-07 |
| literal_search | 64000000 | rust | 0.051187, 0.051372, 0.050751, 0.051066, 0.050968, 0.050686, 0.050935, 0.050735, 0.051165 | 0.050686 | 0.050968 | 0.051372 | 4.878e-08 |
| literal_search | 256000000 | talma | 0.139331, 0.139646, 0.144226, 0.149177, 0.136355, 0.135747, 0.136563, 0.146944, 0.135989 | 0.135747 | 0.139331 | 0.149177 | 2.315e-05 |
| literal_search | 256000000 | talma-parent | 0.135688, 0.134967, 0.136309, 0.134681, 0.138608, 0.135062, 0.142094, 0.142090, 0.139619 | 0.134681 | 0.136309 | 0.142094 | 8.068e-06 |
| literal_search | 256000000 | c0 | 0.233244, 0.231298, 0.222691, 0.231016, 0.230436, 0.232918, 0.231265, 0.223867, 0.232019 | 0.222691 | 0.231265 | 0.233244 | 1.316e-05 |
| literal_search | 256000000 | c2 | 0.092607, 0.091583, 0.091814, 0.090309, 0.098269, 0.093701, 0.091357, 0.091632, 0.094322 | 0.090309 | 0.091814 | 0.098269 | 5.018e-06 |
| literal_search | 256000000 | rust | 0.198537, 0.199302, 0.199334, 0.199762, 0.201476, 0.197724, 0.199014, 0.199708, 0.200187 | 0.197724 | 0.199334 | 0.201476 | 9.833e-07 |
| dir_walk | 1024 | talma | 0.002016, 0.001601, 0.001591, 0.001565, 0.001571, 0.001561, 0.001547, 0.001597, 0.001567 | 0.001547 | 0.001571 | 0.002016 | 1.949e-08 |
| dir_walk | 1024 | talma-parent | 0.001561, 0.001548, 0.001537, 0.001551, 0.001529, 0.001529, 0.001536, 0.001525, 0.001532 | 0.001525 | 0.001536 | 0.001561 | 1.296e-10 |
| dir_walk | 1024 | c0 | 0.001516, 0.001519, 0.001544, 0.001517, 0.001609, 0.001518, 0.001523, 0.001528, 0.001565 | 0.001516 | 0.001523 | 0.001609 | 8.684e-10 |
| dir_walk | 1024 | c2 | 0.001601, 0.001535, 0.001514, 0.001511, 0.001562, 0.001636, 0.001452, 0.001532, 0.001512 | 0.001452 | 0.001532 | 0.001636 | 2.617e-09 |
| dir_walk | 1024 | rust | 0.001696, 0.001874, 0.001830, 0.001608, 0.001686, 0.001695, 0.001689, 0.001684, 0.001797 | 0.001608 | 0.001695 | 0.001874 | 6.468e-09 |
| dir_walk | 4096 | talma | 0.003241, 0.004295, 0.003269, 0.003205, 0.003162, 0.003430, 0.003207, 0.003177, 0.003203 | 0.003162 | 0.003207 | 0.004295 | 1.162e-07 |
| dir_walk | 4096 | talma-parent | 0.003281, 0.003191, 0.003187, 0.003205, 0.003271, 0.003360, 0.003323, 0.003202, 0.003166 | 0.003166 | 0.003205 | 0.003360 | 4.135e-09 |
| dir_walk | 4096 | c0 | 0.003163, 0.003182, 0.003308, 0.003194, 0.003267, 0.003197, 0.003491, 0.003310, 0.003554 | 0.003163 | 0.003267 | 0.003554 | 1.741e-08 |
| dir_walk | 4096 | c2 | 0.003198, 0.003169, 0.003161, 0.003295, 0.003331, 0.003195, 0.003150, 0.003475, 0.003181 | 0.003150 | 0.003195 | 0.003475 | 1.035e-08 |
| dir_walk | 4096 | rust | 0.003610, 0.003637, 0.003793, 0.003631, 0.003656, 0.003671, 0.003702, 0.003647, 0.003655 | 0.003610 | 0.003655 | 0.003793 | 2.581e-09 |
| dir_walk | 16384 | talma | 0.012302, 0.009869, 0.012585, 0.011865, 0.009862, 0.010246, 0.010041, 0.009874, 0.010103 | 0.009862 | 0.010103 | 0.012585 | 1.170e-06 |
| dir_walk | 16384 | talma-parent | 0.010074, 0.009872, 0.010249, 0.010322, 0.010972, 0.009808, 0.009830, 0.010249, 0.010128 | 0.009808 | 0.010128 | 0.010972 | 1.139e-07 |
| dir_walk | 16384 | c0 | 0.009905, 0.009635, 0.011225, 0.010323, 0.009978, 0.009692, 0.009615, 0.009690, 0.009841 | 0.009615 | 0.009841 | 0.011225 | 2.346e-07 |
| dir_walk | 16384 | c2 | 0.011531, 0.009620, 0.009694, 0.010724, 0.009716, 0.009765, 0.009743, 0.017556, 0.009736 | 0.009620 | 0.009743 | 0.017556 | 5.912e-06 |
| dir_walk | 16384 | rust | 0.012447, 0.011106, 0.014161, 0.012240, 0.011490, 0.010976, 0.011501, 0.011314, 0.011333 | 0.010976 | 0.011490 | 0.014161 | 8.858e-07 |
| json_filter | 100000 | talma | 0.005456, 0.005326, 0.005321, 0.005319, 0.005495, 0.005472, 0.005440, 0.005832, 0.005492 | 0.005319 | 0.005456 | 0.005832 | 2.204e-08 |
| json_filter | 100000 | talma-parent | 0.006693, 0.007006, 0.006730, 0.006694, 0.006721, 0.006755, 0.006963, 0.006791, 0.006746 | 0.006693 | 0.006746 | 0.007006 | 1.186e-08 |
| json_filter | 100000 | c0 | 0.016317, 0.015968, 0.015863, 0.015851, 0.015885, 0.015810, 0.015940, 0.015748, 0.015911 | 0.015748 | 0.015885 | 0.016317 | 2.348e-08 |
| json_filter | 100000 | c2 | 0.005058, 0.005111, 0.005428, 0.005346, 0.005427, 0.005076, 0.005146, 0.005028, 0.005151 | 0.005028 | 0.005146 | 0.005428 | 2.257e-08 |
| json_filter | 100000 | rust | 0.003894, 0.003820, 0.003872, 0.003859, 0.003827, 0.004075, 0.003865, 0.003987, 0.003936 | 0.003820 | 0.003872 | 0.004075 | 6.090e-09 |
| json_filter | 400000 | talma | 0.018582, 0.018450, 0.018761, 0.019182, 0.018791, 0.018742, 0.018791, 0.019046, 0.018552 | 0.018450 | 0.018761 | 0.019182 | 4.809e-08 |
| json_filter | 400000 | talma-parent | 0.024781, 0.024684, 0.025002, 0.024578, 0.025490, 0.024748, 0.024584, 0.024631, 0.024147 | 0.024147 | 0.024684 | 0.025490 | 1.167e-07 |
| json_filter | 400000 | c0 | 0.062128, 0.062143, 0.061414, 0.062014, 0.062140, 0.062571, 0.060979, 0.061679, 0.061167 | 0.060979 | 0.062014 | 0.062571 | 2.466e-07 |
| json_filter | 400000 | c2 | 0.018259, 0.018064, 0.017927, 0.018200, 0.017802, 0.017848, 0.018052, 0.018062, 0.018797 | 0.017802 | 0.018062 | 0.018797 | 7.856e-08 |
| json_filter | 400000 | rust | 0.013320, 0.013731, 0.013331, 0.013094, 0.013248, 0.012810, 0.013252, 0.013546, 0.013977 | 0.012810 | 0.013320 | 0.013977 | 1.058e-07 |
| json_filter | 1600000 | talma | 0.073063, 0.072809, 0.072869, 0.072975, 0.073174, 0.073369, 0.072238, 0.073257, 0.075788 | 0.072238 | 0.073063 | 0.075788 | 8.807e-07 |
| json_filter | 1600000 | talma-parent | 0.095893, 0.097000, 0.096452, 0.096931, 0.098356, 0.096660, 0.095983, 0.097446, 0.096421 | 0.095893 | 0.096660 | 0.098356 | 5.189e-07 |
| json_filter | 1600000 | c0 | 0.241534, 0.244399, 0.246531, 0.244818, 0.242843, 0.244707, 0.246291, 0.244892, 0.245390 | 0.241534 | 0.244818 | 0.246531 | 2.209e-06 |
| json_filter | 1600000 | c2 | 0.070826, 0.070109, 0.072039, 0.070494, 0.071044, 0.070154, 0.070648, 0.071946, 0.069861 | 0.069861 | 0.070648 | 0.072039 | 5.335e-07 |
| json_filter | 1600000 | rust | 0.049967, 0.050049, 0.050662, 0.050016, 0.049788, 0.050659, 0.051098, 0.050486, 0.050090 | 0.049788 | 0.050090 | 0.051098 | 1.656e-07 |
| expr_interp | 500000 | talma | 0.006087, 0.006016, 0.005832, 0.006372, 0.006546, 0.006140, 0.005959, 0.005940, 0.005807 | 0.005807 | 0.006016 | 0.006546 | 5.338e-08 |
| expr_interp | 500000 | talma-parent | 0.005779, 0.005754, 0.006510, 0.006059, 0.006108, 0.005833, 0.005804, 0.005857, 0.005806 | 0.005754 | 0.005833 | 0.006510 | 5.359e-08 |
| expr_interp | 500000 | c0 | 0.011732, 0.010911, 0.011525, 0.011009, 0.010953, 0.011169, 0.011472, 0.010939, 0.011184 | 0.010911 | 0.011169 | 0.011732 | 7.911e-08 |
| expr_interp | 500000 | c2 | 0.005852, 0.005857, 0.005816, 0.005835, 0.006263, 0.005915, 0.006243, 0.005908, 0.005868 | 0.005816 | 0.005868 | 0.006263 | 2.700e-08 |
| expr_interp | 500000 | rust | 0.006493, 0.006490, 0.006840, 0.007838, 0.007556, 0.006999, 0.006507, 0.006692, 0.007113 | 0.006490 | 0.006840 | 0.007838 | 2.089e-07 |
| expr_interp | 2000000 | talma | 0.021377, 0.021742, 0.023302, 0.022076, 0.022921, 0.022565, 0.021766, 0.022255, 0.023696 | 0.021377 | 0.022255 | 0.023696 | 5.331e-07 |
| expr_interp | 2000000 | talma-parent | 0.022685, 0.021684, 0.023486, 0.022661, 0.022629, 0.022292, 0.020930, 0.022366, 0.022922 | 0.020930 | 0.022629 | 0.023486 | 4.822e-07 |
| expr_interp | 2000000 | c0 | 0.042306, 0.042943, 0.042574, 0.042476, 0.042453, 0.043416, 0.043040, 0.042801, 0.042182 | 0.042182 | 0.042574 | 0.043416 | 1.385e-07 |
| expr_interp | 2000000 | c2 | 0.022949, 0.023082, 0.022273, 0.023288, 0.022778, 0.024882, 0.023329, 0.023347, 0.023046 | 0.022273 | 0.023082 | 0.024882 | 4.455e-07 |
| expr_interp | 2000000 | rust | 0.025528, 0.025286, 0.024978, 0.024847, 0.024660, 0.024443, 0.024107, 0.024823, 0.025146 | 0.024107 | 0.024847 | 0.025528 | 1.672e-07 |
| expr_interp | 8000000 | talma | 0.087939, 0.088987, 0.089115, 0.088657, 0.091619, 0.088852, 0.088402, 0.088968, 0.089739 | 0.087939 | 0.088968 | 0.091619 | 9.846e-07 |
| expr_interp | 8000000 | talma-parent | 0.088412, 0.091872, 0.087276, 0.088232, 0.089071, 0.088522, 0.087291, 0.089507, 0.090624 | 0.087276 | 0.088522 | 0.091872 | 2.022e-06 |
| expr_interp | 8000000 | c0 | 0.167963, 0.166102, 0.167007, 0.167020, 0.167792, 0.167505, 0.168245, 0.168141, 0.166246 | 0.166102 | 0.167505 | 0.168245 | 5.581e-07 |
| expr_interp | 8000000 | c2 | 0.091744, 0.091764, 0.090111, 0.091217, 0.089427, 0.090415, 0.092750, 0.092577, 0.090594 | 0.089427 | 0.091217 | 0.092750 | 1.136e-06 |
| expr_interp | 8000000 | rust | 0.103349, 0.097525, 0.096539, 0.098735, 0.098579, 0.097767, 0.097754, 0.099879, 0.101379 | 0.096539 | 0.098579 | 0.103349 | 4.097e-06 |
| sort_map | 200000 | talma | 0.008330, 0.008414, 0.008551, 0.008232, 0.009451, 0.009142, 0.009371, 0.009242, 0.008192 | 0.008192 | 0.008551 | 0.009451 | 2.420e-07 |
| sort_map | 200000 | talma-parent | 0.008024, 0.008125, 0.008634, 0.008227, 0.008946, 0.008315, 0.008469, 0.008198, 0.008545 | 0.008024 | 0.008315 | 0.008946 | 7.468e-08 |
| sort_map | 200000 | c0 | 0.020539, 0.020757, 0.019969, 0.020428, 0.021324, 0.020571, 0.021243, 0.020542, 0.020766 | 0.019969 | 0.020571 | 0.021324 | 1.516e-07 |
| sort_map | 200000 | c2 | 0.013163, 0.013604, 0.013523, 0.013400, 0.013133, 0.013215, 0.013312, 0.013499, 0.013560 | 0.013133 | 0.013400 | 0.013604 | 2.861e-08 |
| sort_map | 200000 | rust | 0.013144, 0.013479, 0.013654, 0.013852, 0.013675, 0.014225, 0.013351, 0.013526, 0.013529 | 0.013144 | 0.013529 | 0.014225 | 8.418e-08 |
| sort_map | 800000 | talma | 0.037110, 0.038571, 0.039531, 0.039815, 0.041265, 0.038365, 0.040295, 0.038519, 0.039939 | 0.037110 | 0.039531 | 0.041265 | 1.376e-06 |
| sort_map | 800000 | talma-parent | 0.037922, 0.040267, 0.040964, 0.040560, 0.037046, 0.039476, 0.039973, 0.041245, 0.037977 | 0.037046 | 0.039973 | 0.041245 | 1.995e-06 |
| sort_map | 800000 | c0 | 0.087168, 0.086517, 0.089240, 0.087097, 0.086682, 0.089275, 0.087083, 0.087184, 0.088976 | 0.086517 | 0.087168 | 0.089275 | 1.134e-06 |
| sort_map | 800000 | c2 | 0.056109, 0.055820, 0.055997, 0.055725, 0.056216, 0.056043, 0.055987, 0.055894, 0.056042 | 0.055725 | 0.055997 | 0.056216 | 1.983e-08 |
| sort_map | 800000 | rust | 0.057226, 0.054881, 0.056466, 0.058140, 0.057006, 0.055879, 0.058840, 0.057474, 0.057217 | 0.054881 | 0.057217 | 0.058840 | 1.226e-06 |
| sort_map | 3200000 | talma | 0.181536, 0.200463, 0.198606, 0.179107, 0.205155, 0.204019, 0.202744, 0.214209, 0.189698 | 0.179107 | 0.200463 | 0.214209 | 1.190e-04 |
| sort_map | 3200000 | talma-parent | 0.194042, 0.178028, 0.202625, 0.206052, 0.202047, 0.217089, 0.198688, 0.201636, 0.204248 | 0.178028 | 0.202047 | 0.217089 | 9.758e-05 |
| sort_map | 3200000 | c0 | 0.407360, 0.426708, 0.436814, 0.439291, 0.437664, 0.434843, 0.418777, 0.406362, 0.403174 | 0.403174 | 0.426708 | 0.439291 | 1.951e-04 |
| sort_map | 3200000 | c2 | 0.258910, 0.262095, 0.257755, 0.264972, 0.259611, 0.264247, 0.262151, 0.258744, 0.259438 | 0.257755 | 0.259611 | 0.264972 | 5.897e-06 |
| sort_map | 3200000 | rust | 0.265461, 0.271159, 0.260891, 0.265178, 0.262860, 0.258594, 0.262540, 0.263206, 0.261253 | 0.258594 | 0.262860 | 0.271159 | 1.141e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.009794 | 0.009648 | -0.000146 | -1.49% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.034713 | 0.036169 | 0.001456 | +4.19% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.136309 | 0.139331 | 0.003022 | +2.22% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001536 | 0.001571 | 0.000035 | +2.28% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003205 | 0.003207 | 0.000002 | +0.06% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010128 | 0.010103 | -0.000025 | -0.25% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.006746 | 0.005456 | -0.001290 | -19.12% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.024684 | 0.018761 | -0.005923 | -24.00% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.096660 | 0.073063 | -0.023597 | -24.41% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005833 | 0.006016 | 0.000183 | +3.14% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022629 | 0.022255 | -0.000374 | -1.65% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.088522 | 0.088968 | 0.000446 | +0.50% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008315 | 0.008551 | 0.000236 | +2.84% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.039973 | 0.039531 | -0.000442 | -1.11% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.202047 | 0.200463 | -0.001584 | -0.78% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.75x; 64000000->256000000: 3.85x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.04x; 4096->16384: 3.15x. Linear in visited directory entries and files: one opendir/readdir/stat pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.44x; 400000->1600000: 3.89x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.70x; 2000000->8000000: 4.00x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.62x; 800000->3200000: 5.07x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251468 | 251508 | 251760 | 251764 | 252336 |
| dir_walk | 16384 | 18692 | 18692 | 18692 | 18692 | 18692 |
| json_filter | 1600000 | 107296 | 107304 | 107356 | 107796 | 108156 |
| expr_interp | 8000000 | 501436 | 501504 | 502004 | 502008 | 502064 |
| sort_map | 3200000 | 26436 | 26448 | 27008 | 27004 | 26996 |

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
