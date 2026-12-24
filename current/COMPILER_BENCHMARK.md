# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1354548 bytes, sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`). Self-compile median wall time 0.171022 s (min 0.169355 s, max 0.173863 s, population variance 1.437e-06), peak RSS 114680 KiB, interposer malloc/free/live/requested bytes 2474395/9276/2465119/89077216. Scaling medians: single-file single M=250=0.005518 s, single M=500=0.011707 s, single M=1000=0.033691 s; modules modules K=10 per=25=0.005158 s, modules K=20 per=25=0.010318 s, modules K=40 per=25=0.025133 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.171022 |
| self-compile peak RSS (KiB) | 114680 |
| self-compile malloc count | 2474395 |
| self-compile free count | 9276 |
| self-compile live count | 2465119 |
| self-compile requested bytes | 89077216 |
| single M=250 median (s) | 0.005518 |
| single M=500 median (s) | 0.011707 |
| single M=1000 median (s) | 0.033691 |
| modules K=10 per=25 median (s) | 0.005158 |
| modules K=20 per=25 median (s) | 0.010318 |
| modules K=40 per=25 median (s) | 0.025133 |
| seed | `current/frozen.clif` (1354548 bytes, sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`) |
| source | `current/src/compiler.talma` (sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`) |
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
| seed size | 1354548 bytes |
| seed sha256 | `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3` |
| source path | `current/src/compiler.talma` |
| source sha256 | `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| empty-process floor | 0.000847 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k14/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.169355 | 0.171022 | 0.173863 | 1.437e-06 | 1354548 | `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 114680 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2474395 free=9276 live=2465119 requested_bytes=89077216`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 114680 |
| malloc count | 2474395 |
| free count | 9276 |
| live count | 2465119 |
| requested bytes | 89077216 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005253 | 0.005518 | 0.006033 | 5.333e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011408 | 0.011707 | 0.012329 | 7.824e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.12x |
| single M=1000 | 1000 | 0.032764 | 0.033691 | 0.034196 | 2.541e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.88x |

Step median ratios: single M=250->single M=500: 2.12x; single M=500->single M=1000: 2.88x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005097 | 0.005158 | 0.005673 | 4.112e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010034 | 0.010318 | 0.010727 | 6.015e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.00x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024422 | 0.025133 | 0.025900 | 2.209e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.44x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.00x; modules K=20 per=25->modules K=40 per=25: 2.44x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1354548 bytes, sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) and child seed `current/frozen.clif` (1354548 bytes, sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.185792 | 0.171022 | -0.014771 | -7.95% |
| self-compile peak RSS (KiB) | 118372 | 114680 | -3692 | -3.12% |
| self-compile malloc | 2485184 | 2474395 | -10789 | -0.43% |
| self-compile free | 55 | 9276 | 9221 | +16765.45% |
| self-compile live | 2485129 | 2465119 | -20010 | -0.81% |
| self-compile requested_bytes | 89122040 | 89077216 | -44824 | -0.05% |
| single M=250 median (s) | 0.005461 | 0.005518 | 0.000058 | +1.05% |
| single M=500 median (s) | 0.012411 | 0.011707 | -0.000703 | -5.67% |
| single M=1000 median (s) | 0.036617 | 0.033691 | -0.002926 | -7.99% |
| modules K=10 per=25 median (s) | 0.005293 | 0.005158 | -0.000136 | -2.56% |
| modules K=20 per=25 median (s) | 0.010618 | 0.010318 | -0.000300 | -2.82% |
| modules K=40 per=25 median (s) | 0.026212 | 0.025133 | -0.001079 | -4.12% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

