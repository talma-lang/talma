# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1359822 bytes, sha256 `eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`). Self-compile median wall time 0.177332 s (min 0.171005 s, max 0.183828 s, population variance 1.099e-05), peak RSS 113676 KiB, interposer malloc/free/live/requested bytes 2485215/11718/2473497/89426544. Scaling medians: single-file single M=250=0.005246 s, single M=500=0.012034 s, single M=1000=0.033052 s; modules modules K=10 per=25=0.005108 s, modules K=20 per=25=0.010307 s, modules K=40 per=25=0.025355 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.177332 |
| self-compile peak RSS (KiB) | 113676 |
| self-compile malloc count | 2485215 |
| self-compile free count | 11718 |
| self-compile live count | 2473497 |
| self-compile requested bytes | 89426544 |
| single M=250 median (s) | 0.005246 |
| single M=500 median (s) | 0.012034 |
| single M=1000 median (s) | 0.033052 |
| modules K=10 per=25 median (s) | 0.005108 |
| modules K=20 per=25 median (s) | 0.010307 |
| modules K=40 per=25 median (s) | 0.025355 |
| seed | `current/frozen.clif` (1359822 bytes, sha256 `eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`) |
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
| seed size | 1359822 bytes |
| seed sha256 | `eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed` |
| source path | `current/src/compiler.talma` |
| source sha256 | `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.36 1.12 1.38 2/4871 88841 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000545 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k14/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.171005 | 0.177332 | 0.183828 | 1.099e-05 | 1359822 | `eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 113676 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2485215 free=11718 live=2473497 requested_bytes=89426544`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 113676 |
| malloc count | 2485215 |
| free count | 11718 |
| live count | 2473497 |
| requested bytes | 89426544 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005154 | 0.005246 | 0.005785 | 3.884e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011656 | 0.012034 | 0.012360 | 4.552e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.29x |
| single M=1000 | 1000 | 0.032577 | 0.033052 | 0.034966 | 5.139e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.75x |

Step median ratios: single M=250->single M=500: 2.29x; single M=500->single M=1000: 2.75x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005063 | 0.005108 | 0.005477 | 1.403e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.009961 | 0.010307 | 0.010851 | 8.799e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.02x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024181 | 0.025355 | 0.025998 | 2.691e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.46x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.02x; modules K=20 per=25->modules K=40 per=25: 2.46x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1359822 bytes, sha256 `eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) and child seed `current/frozen.clif` (1359822 bytes, sha256 `eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.193663 | 0.177332 | -0.016331 | -8.43% |
| self-compile peak RSS (KiB) | 118652 | 113676 | -4976 | -4.19% |
| self-compile malloc | 2496024 | 2485215 | -10809 | -0.43% |
| self-compile free | 55 | 11718 | 11663 | +21205.45% |
| self-compile live | 2495969 | 2473497 | -22472 | -0.90% |
| self-compile requested_bytes | 89471344 | 89426544 | -44800 | -0.05% |
| single M=250 median (s) | 0.005276 | 0.005246 | -0.000030 | -0.57% |
| single M=500 median (s) | 0.012709 | 0.012034 | -0.000675 | -5.31% |
| single M=1000 median (s) | 0.035999 | 0.033052 | -0.002948 | -8.19% |
| modules K=10 per=25 median (s) | 0.005342 | 0.005108 | -0.000234 | -4.37% |
| modules K=20 per=25 median (s) | 0.010583 | 0.010307 | -0.000277 | -2.61% |
| modules K=40 per=25 median (s) | 0.027305 | 0.025355 | -0.001949 | -7.14% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

