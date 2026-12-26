# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1369806 bytes, sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.175919 s (min 0.172265 s, max 0.179369 s, population variance 4.363e-06), peak RSS 114564 KiB, interposer malloc/free/live/requested bytes 2527392/33603/2493789/90909336. Scaling medians: single-file single M=250=0.005468 s, single M=500=0.012297 s, single M=1000=0.033191 s; modules modules K=10 per=25=0.005096 s, modules K=20 per=25=0.010510 s, modules K=40 per=25=0.025315 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.175919 |
| self-compile peak RSS (KiB) | 114564 |
| self-compile malloc count | 2527392 |
| self-compile free count | 33603 |
| self-compile live count | 2493789 |
| self-compile requested bytes | 90909336 |
| single M=250 median (s) | 0.005468 |
| single M=500 median (s) | 0.012297 |
| single M=1000 median (s) | 0.033191 |
| modules K=10 per=25 median (s) | 0.005096 |
| modules K=20 per=25 median (s) | 0.010510 |
| modules K=40 per=25 median (s) | 0.025315 |
| seed | `current/frozen.clif` (1369806 bytes, sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`) |
| source | `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) |
| record | `current/COMPILER_BENCHMARK.md` |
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
| seed path | `current/frozen.clif` |
| seed size | 1369806 bytes |
| seed sha256 | `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.29 1.50 1.43 2/4797 4270 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000763 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k14/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.172265 | 0.175919 | 0.179369 | 4.363e-06 | 1369806 | `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 114564 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2527392 free=33603 live=2493789 requested_bytes=90909336`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 114564 |
| malloc count | 2527392 |
| free count | 33603 |
| live count | 2493789 |
| requested bytes | 90909336 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005259 | 0.005468 | 0.005758 | 1.685e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011816 | 0.012297 | 0.012823 | 1.126e-07 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.25x |
| single M=1000 | 1000 | 0.031901 | 0.033191 | 0.034181 | 4.366e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.70x |

Step median ratios: single M=250->single M=500: 2.25x; single M=500->single M=1000: 2.70x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004937 | 0.005096 | 0.005420 | 3.184e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010166 | 0.010510 | 0.010688 | 3.642e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.06x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024922 | 0.025315 | 0.025677 | 6.402e-08 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.41x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.06x; modules K=20 per=25->modules K=40 per=25: 2.41x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1369806 bytes, sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) and child seed `current/frozen.clif` (1369806 bytes, sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.192757 | 0.175919 | -0.016838 | -8.74% |
| self-compile peak RSS (KiB) | 120968 | 114564 | -6404 | -5.29% |
| self-compile malloc | 2538298 | 2527392 | -10906 | -0.43% |
| self-compile free | 55 | 33603 | 33548 | +60996.36% |
| self-compile live | 2538243 | 2493789 | -44454 | -1.75% |
| self-compile requested_bytes | 90954320 | 90909336 | -44984 | -0.05% |
| single M=250 median (s) | 0.005260 | 0.005468 | 0.000208 | +3.96% |
| single M=500 median (s) | 0.012725 | 0.012297 | -0.000428 | -3.36% |
| single M=1000 median (s) | 0.036854 | 0.033191 | -0.003663 | -9.94% |
| modules K=10 per=25 median (s) | 0.005518 | 0.005096 | -0.000422 | -7.65% |
| modules K=20 per=25 median (s) | 0.011052 | 0.010510 | -0.000542 | -4.90% |
| modules K=40 per=25 median (s) | 0.027094 | 0.025315 | -0.001779 | -6.57% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

