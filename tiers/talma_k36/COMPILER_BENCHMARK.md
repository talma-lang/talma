# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1361698 bytes, sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`). Self-compile median wall time 0.174895 s (min 0.171410 s, max 0.180215 s, population variance 8.397e-06), peak RSS 113872 KiB, interposer malloc/free/live/requested bytes 2503394/18512/2484882/90085344. Scaling medians: single-file single M=250=0.005468 s, single M=500=0.012570 s, single M=1000=0.032332 s; modules modules K=10 per=25=0.005410 s, modules K=20 per=25=0.010510 s, modules K=40 per=25=0.025766 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.174895 |
| self-compile peak RSS (KiB) | 113872 |
| self-compile malloc count | 2503394 |
| self-compile free count | 18512 |
| self-compile live count | 2484882 |
| self-compile requested bytes | 90085344 |
| single M=250 median (s) | 0.005468 |
| single M=500 median (s) | 0.012570 |
| single M=1000 median (s) | 0.032332 |
| modules K=10 per=25 median (s) | 0.005410 |
| modules K=20 per=25 median (s) | 0.010510 |
| modules K=40 per=25 median (s) | 0.025766 |
| seed | `current/frozen.clif` (1361698 bytes, sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`) |
| source | `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) |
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
| seed size | 1361698 bytes |
| seed sha256 | `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd` |
| source path | `current/src/compiler.talma` |
| source sha256 | `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.09 1.04 1.22 2/4453 2168 |
| cpu frequency | 4015.431 MHz |
| empty-process floor | 0.000773 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k14/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.171410 | 0.174895 | 0.180215 | 8.397e-06 | 1361698 | `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 113872 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 113872 |
| malloc count | 2503394 |
| free count | 18512 |
| live count | 2484882 |
| requested bytes | 90085344 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005198 | 0.005468 | 0.005585 | 1.104e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011972 | 0.012570 | 0.012960 | 1.236e-07 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.30x |
| single M=1000 | 1000 | 0.032158 | 0.032332 | 0.034163 | 3.871e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.57x |

Step median ratios: single M=250->single M=500: 2.30x; single M=500->single M=1000: 2.57x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005129 | 0.005410 | 0.005838 | 6.407e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010102 | 0.010510 | 0.010982 | 9.377e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.94x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024719 | 0.025766 | 0.025867 | 1.636e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.45x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.94x; modules K=20 per=25->modules K=40 per=25: 2.45x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1361698 bytes, sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) and child seed `current/frozen.clif` (1361698 bytes, sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.194651 | 0.174895 | -0.019756 | -10.15% |
| self-compile peak RSS (KiB) | 119680 | 113872 | -5808 | -4.85% |
| self-compile malloc | 2514232 | 2503394 | -10838 | -0.43% |
| self-compile free | 55 | 18512 | 18457 | +33558.18% |
| self-compile live | 2514177 | 2484882 | -29295 | -1.17% |
| self-compile requested_bytes | 90130144 | 90085344 | -44800 | -0.05% |
| single M=250 median (s) | 0.005330 | 0.005468 | 0.000138 | +2.59% |
| single M=500 median (s) | 0.013060 | 0.012570 | -0.000491 | -3.76% |
| single M=1000 median (s) | 0.037490 | 0.032332 | -0.005158 | -13.76% |
| modules K=10 per=25 median (s) | 0.005302 | 0.005410 | 0.000108 | +2.04% |
| modules K=20 per=25 median (s) | 0.010774 | 0.010510 | -0.000264 | -2.45% |
| modules K=40 per=25 median (s) | 0.026884 | 0.025766 | -0.001118 | -4.16% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

