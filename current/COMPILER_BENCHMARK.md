# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`). Self-compile median wall time 0.185602 s (min 0.183621 s, max 0.187140 s, population variance 1.406e-06), peak RSS 116836 KiB, interposer malloc/free/live/requested bytes 2456084/55/2456029/88187232. Scaling medians: single-file single M=250=0.005318 s, single M=500=0.012532 s, single M=1000=0.036772 s; modules modules K=10 per=25=0.005260 s, modules K=20 per=25=0.010383 s, modules K=40 per=25=0.027041 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.185602 |
| self-compile peak RSS (KiB) | 116836 |
| self-compile malloc count | 2456084 |
| self-compile free count | 55 |
| self-compile live count | 2456029 |
| self-compile requested bytes | 88187232 |
| single M=250 median (s) | 0.005318 |
| single M=500 median (s) | 0.012532 |
| single M=1000 median (s) | 0.036772 |
| modules K=10 per=25 median (s) | 0.005260 |
| modules K=20 per=25 median (s) | 0.010383 |
| modules K=40 per=25 median (s) | 0.027041 |
| seed | `current/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) |
| source | `current/src/compiler.talma` (sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`) |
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
| seed size | 1338739 bytes |
| seed sha256 | `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337` |
| source path | `current/src/compiler.talma` |
| source sha256 | `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| empty-process floor | 0.000846 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k13/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.183621 | 0.185602 | 0.187140 | 1.406e-06 | 1338739 | `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 116836 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2456084 free=55 live=2456029 requested_bytes=88187232`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 116836 |
| malloc count | 2456084 |
| free count | 55 |
| live count | 2456029 |
| requested bytes | 88187232 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005258 | 0.005318 | 0.005626 | 1.777e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.012313 | 0.012532 | 0.012919 | 4.325e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.36x |
| single M=1000 | 1000 | 0.035116 | 0.036772 | 0.039248 | 1.737e-06 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.93x |

Step median ratios: single M=250->single M=500: 2.36x; single M=500->single M=1000: 2.93x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005175 | 0.005260 | 0.005380 | 3.630e-09 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010133 | 0.010383 | 0.010956 | 6.133e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.97x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.026519 | 0.027041 | 0.028305 | 3.682e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.60x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.97x; modules K=20 per=25->modules K=40 per=25: 2.60x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k13/frozen.clif` (1327650 bytes, sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`) and child seed `current/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.186240 | 0.185602 | -0.000638 | -0.34% |
| self-compile peak RSS (KiB) | 117348 | 116836 | -512 | -0.44% |
| self-compile malloc | 2456524 | 2456084 | -440 | -0.02% |
| self-compile free | 55 | 55 | 0 | +0.00% |
| self-compile live | 2456469 | 2456029 | -440 | -0.02% |
| self-compile requested_bytes | 88200784 | 88187232 | -13552 | -0.02% |
| single M=250 median (s) | 0.005346 | 0.005318 | -0.000028 | -0.52% |
| single M=500 median (s) | 0.012638 | 0.012532 | -0.000106 | -0.84% |
| single M=1000 median (s) | 0.036246 | 0.036772 | 0.000526 | +1.45% |
| modules K=10 per=25 median (s) | 0.005400 | 0.005260 | -0.000141 | -2.60% |
| modules K=20 per=25 median (s) | 0.010094 | 0.010383 | 0.000288 | +2.86% |
| modules K=40 per=25 median (s) | 0.026410 | 0.027041 | 0.000631 | +2.39% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

