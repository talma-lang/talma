# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1560078 bytes, sha256 `13d35ae31ef8d825c044f9e90c9df486d28fa473f77198cbee9948629a833372`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.227361 s (min 0.216864 s, max 0.236729 s, population variance 4.097e-05), peak RSS 130232 KiB, interposer malloc/free/live/requested bytes 2878534/36201/2842333/102286464. Scaling medians: single-file single M=250=0.005099 s, single M=500=0.012501 s, single M=1000=0.034688 s; modules modules K=10 per=25=0.004962 s, modules K=20 per=25=0.010822 s, modules K=40 per=25=0.026244 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.227361 |
| self-compile peak RSS (KiB) | 130232 |
| self-compile malloc count | 2878534 |
| self-compile free count | 36201 |
| self-compile live count | 2842333 |
| self-compile requested bytes | 102286464 |
| single M=250 median (s) | 0.005099 |
| single M=500 median (s) | 0.012501 |
| single M=1000 median (s) | 0.034688 |
| modules K=10 per=25 median (s) | 0.004962 |
| modules K=20 per=25 median (s) | 0.010822 |
| modules K=40 per=25 median (s) | 0.026244 |
| seed | `current/frozen.clif` (1560078 bytes, sha256 `13d35ae31ef8d825c044f9e90c9df486d28fa473f77198cbee9948629a833372`) |
| source | `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) |
| record | `current/COMPILER_BENCHMARK_PARENT.md` |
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
| seed size | 1560078 bytes |
| seed sha256 | `13d35ae31ef8d825c044f9e90c9df486d28fa473f77198cbee9948629a833372` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.93 2.34 2.66 3/5176 69352 |
| cpu frequency | 5384.246 MHz |
| empty-process floor | 0.000750 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k53/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.216864 | 0.227361 | 0.236729 | 4.097e-05 | 1560078 | `13d35ae31ef8d825c044f9e90c9df486d28fa473f77198cbee9948629a833372` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 130232 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2878534 free=36201 live=2842333 requested_bytes=102286464`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 130232 |
| malloc count | 2878534 |
| free count | 36201 |
| live count | 2842333 |
| requested bytes | 102286464 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004905 | 0.005099 | 0.005567 | 4.700e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011886 | 0.012501 | 0.013482 | 2.102e-07 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.45x |
| single M=1000 | 1000 | 0.032442 | 0.034688 | 0.041151 | 6.485e-06 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.77x |

Step median ratios: single M=250->single M=500: 2.45x; single M=500->single M=1000: 2.77x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004752 | 0.004962 | 0.005205 | 1.683e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010433 | 0.010822 | 0.011066 | 4.003e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.18x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.025509 | 0.026244 | 0.027071 | 2.464e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.42x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.18x; modules K=20 per=25->modules K=40 per=25: 2.42x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1560078 bytes, sha256 `13d35ae31ef8d825c044f9e90c9df486d28fa473f77198cbee9948629a833372`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k53/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) and child seed `current/frozen.clif` (1560078 bytes, sha256 `13d35ae31ef8d825c044f9e90c9df486d28fa473f77198cbee9948629a833372`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.238658 | 0.227361 | -0.011297 | -4.73% |
| self-compile peak RSS (KiB) | 130072 | 130232 | 160 | +0.12% |
| self-compile malloc | 2878534 | 2878534 | 0 | +0.00% |
| self-compile free | 36201 | 36201 | 0 | +0.00% |
| self-compile live | 2842333 | 2842333 | 0 | +0.00% |
| self-compile requested_bytes | 102286464 | 102286464 | 0 | +0.00% |
| single M=250 median (s) | 0.005577 | 0.005099 | -0.000478 | -8.57% |
| single M=500 median (s) | 0.012216 | 0.012501 | 0.000285 | +2.33% |
| single M=1000 median (s) | 0.034178 | 0.034688 | 0.000511 | +1.49% |
| modules K=10 per=25 median (s) | 0.005327 | 0.004962 | -0.000365 | -6.85% |
| modules K=20 per=25 median (s) | 0.010775 | 0.010822 | 0.000048 | +0.44% |
| modules K=40 per=25 median (s) | 0.026444 | 0.026244 | -0.000201 | -0.76% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

