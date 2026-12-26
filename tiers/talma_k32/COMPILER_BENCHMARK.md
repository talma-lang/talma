# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1360608 bytes, sha256 `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`). Self-compile median wall time 0.171405 s (min 0.169074 s, max 0.174598 s, population variance 2.942e-06), peak RSS 114916 KiB, interposer malloc/free/live/requested bytes 2491833/13219/2478614/89667112. Scaling medians: single-file single M=250=0.005398 s, single M=500=0.012010 s, single M=1000=0.034221 s; modules modules K=10 per=25=0.005365 s, modules K=20 per=25=0.010114 s, modules K=40 per=25=0.025681 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.171405 |
| self-compile peak RSS (KiB) | 114916 |
| self-compile malloc count | 2491833 |
| self-compile free count | 13219 |
| self-compile live count | 2478614 |
| self-compile requested bytes | 89667112 |
| single M=250 median (s) | 0.005398 |
| single M=500 median (s) | 0.012010 |
| single M=1000 median (s) | 0.034221 |
| modules K=10 per=25 median (s) | 0.005365 |
| modules K=20 per=25 median (s) | 0.010114 |
| modules K=40 per=25 median (s) | 0.025681 |
| seed | `current/frozen.clif` (1360608 bytes, sha256 `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559`) |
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
| seed size | 1360608 bytes |
| seed sha256 | `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559` |
| source path | `current/src/compiler.talma` |
| source sha256 | `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 2.62 2.30 1.53 1/4199 182841 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000852 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k14/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.169074 | 0.171405 | 0.174598 | 2.942e-06 | 1360608 | `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 114916 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 114916 |
| malloc count | 2491833 |
| free count | 13219 |
| live count | 2478614 |
| requested bytes | 89667112 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005271 | 0.005398 | 0.005705 | 1.802e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011602 | 0.012010 | 0.012750 | 1.739e-07 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.22x |
| single M=1000 | 1000 | 0.032953 | 0.034221 | 0.036401 | 1.148e-06 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.85x |

Step median ratios: single M=250->single M=500: 2.22x; single M=500->single M=1000: 2.85x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005105 | 0.005365 | 0.005633 | 2.942e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.009827 | 0.010114 | 0.011090 | 1.935e-07 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.89x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024989 | 0.025681 | 0.026588 | 2.245e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.54x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.89x; modules K=20 per=25->modules K=40 per=25: 2.54x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1360608 bytes, sha256 `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) and child seed `current/frozen.clif` (1360608 bytes, sha256 `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.188742 | 0.171405 | -0.017337 | -9.19% |
| self-compile peak RSS (KiB) | 119404 | 114916 | -4488 | -3.76% |
| self-compile malloc | 2502654 | 2491833 | -10821 | -0.43% |
| self-compile free | 55 | 13219 | 13164 | +23934.55% |
| self-compile live | 2502599 | 2478614 | -23985 | -0.96% |
| self-compile requested_bytes | 89711912 | 89667112 | -44800 | -0.05% |
| single M=250 median (s) | 0.005366 | 0.005398 | 0.000032 | +0.59% |
| single M=500 median (s) | 0.012952 | 0.012010 | -0.000942 | -7.27% |
| single M=1000 median (s) | 0.036166 | 0.034221 | -0.001946 | -5.38% |
| modules K=10 per=25 median (s) | 0.005400 | 0.005365 | -0.000035 | -0.65% |
| modules K=20 per=25 median (s) | 0.010577 | 0.010114 | -0.000463 | -4.38% |
| modules K=40 per=25 median (s) | 0.027314 | 0.025681 | -0.001633 | -5.98% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

