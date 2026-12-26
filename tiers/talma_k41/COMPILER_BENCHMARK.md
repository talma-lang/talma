# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1368403 bytes, sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.211851 s (min 0.201845 s, max 0.231790 s, population variance 8.702e-05), peak RSS 114124 KiB, interposer malloc/free/live/requested bytes 2521020/33577/2487443/90680472. Scaling medians: single-file single M=250=0.005547 s, single M=500=0.012492 s, single M=1000=0.034721 s; modules modules K=10 per=25=0.005639 s, modules K=20 per=25=0.010911 s, modules K=40 per=25=0.027584 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.211851 |
| self-compile peak RSS (KiB) | 114124 |
| self-compile malloc count | 2521020 |
| self-compile free count | 33577 |
| self-compile live count | 2487443 |
| self-compile requested bytes | 90680472 |
| single M=250 median (s) | 0.005547 |
| single M=500 median (s) | 0.012492 |
| single M=1000 median (s) | 0.034721 |
| modules K=10 per=25 median (s) | 0.005639 |
| modules K=20 per=25 median (s) | 0.010911 |
| modules K=40 per=25 median (s) | 0.027584 |
| seed | `current/frozen.clif` (1368403 bytes, sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`) |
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
| seed size | 1368403 bytes |
| seed sha256 | `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 5.45 7.26 5.10 4/4869 5035 |
| cpu frequency | 5279.352 MHz |
| empty-process floor | 0.000632 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k14/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.201845 | 0.211851 | 0.231790 | 8.702e-05 | 1368403 | `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 114124 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2521020 free=33577 live=2487443 requested_bytes=90680472`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 114124 |
| malloc count | 2521020 |
| free count | 33577 |
| live count | 2487443 |
| requested bytes | 90680472 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005492 | 0.005547 | 0.006333 | 7.323e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011513 | 0.012492 | 0.012665 | 1.488e-07 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.25x |
| single M=1000 | 1000 | 0.033225 | 0.034721 | 0.036079 | 6.917e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.78x |

Step median ratios: single M=250->single M=500: 2.25x; single M=500->single M=1000: 2.78x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005331 | 0.005639 | 0.006043 | 5.290e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010635 | 0.010911 | 0.011256 | 4.585e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.93x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.026135 | 0.027584 | 0.030448 | 1.652e-06 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.53x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.93x; modules K=20 per=25->modules K=40 per=25: 2.53x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1368403 bytes, sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) and child seed `current/frozen.clif` (1368403 bytes, sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.224035 | 0.211851 | -0.012184 | -5.44% |
| self-compile peak RSS (KiB) | 120700 | 114124 | -6576 | -5.45% |
| self-compile malloc | 2531914 | 2521020 | -10894 | -0.43% |
| self-compile free | 55 | 33577 | 33522 | +60949.09% |
| self-compile live | 2531859 | 2487443 | -44416 | -1.75% |
| self-compile requested_bytes | 90725448 | 90680472 | -44976 | -0.05% |
| single M=250 median (s) | 0.005247 | 0.005547 | 0.000300 | +5.72% |
| single M=500 median (s) | 0.013273 | 0.012492 | -0.000781 | -5.88% |
| single M=1000 median (s) | 0.038963 | 0.034721 | -0.004242 | -10.89% |
| modules K=10 per=25 median (s) | 0.005927 | 0.005639 | -0.000288 | -4.86% |
| modules K=20 per=25 median (s) | 0.011145 | 0.010911 | -0.000234 | -2.10% |
| modules K=40 per=25 median (s) | 0.029062 | 0.027584 | -0.001478 | -5.09% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

