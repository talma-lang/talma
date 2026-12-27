# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1370177 bytes, sha256 `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.178312 s (min 0.175827 s, max 0.179833 s, population variance 1.562e-06), peak RSS 114852 KiB, interposer malloc/free/live/requested bytes 2530478/33611/2496867/91021960. Scaling medians: single-file single M=250=0.005180 s, single M=500=0.011953 s, single M=1000=0.032629 s; modules modules K=10 per=25=0.004928 s, modules K=20 per=25=0.010091 s, modules K=40 per=25=0.024621 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.178312 |
| self-compile peak RSS (KiB) | 114852 |
| self-compile malloc count | 2530478 |
| self-compile free count | 33611 |
| self-compile live count | 2496867 |
| self-compile requested bytes | 91021960 |
| single M=250 median (s) | 0.005180 |
| single M=500 median (s) | 0.011953 |
| single M=1000 median (s) | 0.032629 |
| modules K=10 per=25 median (s) | 0.004928 |
| modules K=20 per=25 median (s) | 0.010091 |
| modules K=40 per=25 median (s) | 0.024621 |
| seed | `current/frozen.clif` (1370177 bytes, sha256 `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef`) |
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
| seed size | 1370177 bytes |
| seed sha256 | `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.51 2.35 2.25 2/4929 9594 |
| cpu frequency | 5305.350 MHz |
| empty-process floor | 0.000577 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k14/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.175827 | 0.178312 | 0.179833 | 1.562e-06 | 1370177 | `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 114852 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2530478 free=33611 live=2496867 requested_bytes=91021960`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 114852 |
| malloc count | 2530478 |
| free count | 33611 |
| live count | 2496867 |
| requested bytes | 91021960 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005084 | 0.005180 | 0.005354 | 6.773e-09 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011669 | 0.011953 | 0.012405 | 4.825e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.31x |
| single M=1000 | 1000 | 0.031736 | 0.032629 | 0.033530 | 3.400e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.73x |

Step median ratios: single M=250->single M=500: 2.31x; single M=500->single M=1000: 2.73x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004809 | 0.004928 | 0.005223 | 1.711e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.009874 | 0.010091 | 0.010410 | 2.821e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.05x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024224 | 0.024621 | 0.025405 | 1.340e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.44x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.05x; modules K=20 per=25->modules K=40 per=25: 2.44x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1370177 bytes, sha256 `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) and child seed `current/frozen.clif` (1370177 bytes, sha256 `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.192666 | 0.178312 | -0.014354 | -7.45% |
| self-compile peak RSS (KiB) | 121748 | 114852 | -6896 | -5.66% |
| self-compile malloc | 2541396 | 2530478 | -10918 | -0.43% |
| self-compile free | 55 | 33611 | 33556 | +61010.91% |
| self-compile live | 2541341 | 2496867 | -44474 | -1.75% |
| self-compile requested_bytes | 91067040 | 91021960 | -45080 | -0.05% |
| single M=250 median (s) | 0.005317 | 0.005180 | -0.000137 | -2.58% |
| single M=500 median (s) | 0.012382 | 0.011953 | -0.000429 | -3.47% |
| single M=1000 median (s) | 0.036398 | 0.032629 | -0.003769 | -10.36% |
| modules K=10 per=25 median (s) | 0.005119 | 0.004928 | -0.000190 | -3.72% |
| modules K=20 per=25 median (s) | 0.010418 | 0.010091 | -0.000327 | -3.14% |
| modules K=40 per=25 median (s) | 0.026371 | 0.024621 | -0.001751 | -6.64% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

