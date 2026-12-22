# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1266105 bytes, sha256 `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`). Self-compile median wall time 0.665425 s (min 0.665224 s, max 0.665629 s, population variance 1.206e-08), peak RSS 156796 KiB, interposer malloc/free/live/requested bytes 3819552/55/3819497/119138056. Scaling medians: single-file single M=250=0.016180 s, single M=500=0.032279 s, single M=1000=0.114593 s; modules modules K=10 per=25=0.016126 s, modules K=20 per=25=0.032278 s, modules K=40 per=25=0.114548 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.665425 |
| self-compile peak RSS (KiB) | 156796 |
| self-compile malloc count | 3819552 |
| self-compile free count | 55 |
| self-compile live count | 3819497 |
| self-compile requested bytes | 119138056 |
| single M=250 median (s) | 0.016180 |
| single M=500 median (s) | 0.032279 |
| single M=1000 median (s) | 0.114593 |
| modules K=10 per=25 median (s) | 0.016126 |
| modules K=20 per=25 median (s) | 0.032278 |
| modules K=40 per=25 median (s) | 0.114548 |
| seed | `current/frozen.clif` (1266105 bytes, sha256 `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`) |
| source | `current/src/compiler.talma` (sha256 `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`) |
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
| seed size | 1266105 bytes |
| seed sha256 | `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27` |
| source path | `current/src/compiler.talma` |
| source sha256 | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process exec |
| quiet check | machine quiet at start (no process above 5% CPU) |
| empty-process floor | 0.001804 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k1/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.665224 | 0.665425 | 0.665629 | 1.206e-08 | 1266105 | `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 156796 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3819552 free=55 live=3819497 requested_bytes=119138056`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 156796 |
| malloc count | 3819552 |
| free count | 55 |
| live count | 3819497 |
| requested bytes | 119138056 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.016077 | 0.016180 | 0.016330 | 4.952e-09 | 55464 | `c51a9e85d80c6e4cd9718870c3ab96c0098d651d77f97af38b255851a4e714f3` | base |
| single M=500 | 500 | 0.032038 | 0.032279 | 0.032405 | 1.041e-08 | 106714 | `f853d5035307464391a6286911323b0436ae66114adf1a7877face938e17c873` | 2.00x |
| single M=1000 | 1000 | 0.114458 | 0.114593 | 0.114670 | 4.790e-09 | 211214 | `02855487eecec396db457cbe018082de120aa373abc6471e1c9a22059845d5b8` | 3.55x |

Step median ratios: single M=250->single M=500: 2.00x; single M=500->single M=1000: 3.55x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.016034 | 0.016126 | 0.016260 | 5.951e-09 | 52037 | `b14e30381849891fe78cb1844559672040e666b8d48d8871c0e591d495aa1374` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.032136 | 0.032278 | 0.032367 | 6.074e-09 | 100757 | `13ea45e89e32e593479e5c49249c7565244df3a9dc1bb6f9538f2e32c300ea5e` | 2.00x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.114433 | 0.114548 | 0.114663 | 5.751e-09 | 198250 | `ef9c6a113b80cc839c0bc4509b6f28b22d2e6c64bf8e29989f6ff27afb6f0bb4` | 3.55x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.00x; modules K=20 per=25->modules K=40 per=25: 3.55x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1266105 bytes, sha256 `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k1/frozen.clif` (1232448 bytes, sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`) and child seed `current/frozen.clif` (1266105 bytes, sha256 `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.665302 | 0.665425 | 0.000123 | +0.02% |
| self-compile peak RSS (KiB) | 155516 | 156796 | 1280 | +0.82% |
| self-compile malloc | 3781568 | 3819552 | 37984 | +1.00% |
| self-compile free | 55 | 55 | 0 | +0.00% |
| self-compile live | 3781513 | 3819497 | 37984 | +1.00% |
| self-compile requested_bytes | 118004696 | 119138056 | 1133360 | +0.96% |
| single M=250 median (s) | 0.016197 | 0.016180 | -0.000018 | -0.11% |
| single M=500 median (s) | 0.064470 | 0.032279 | -0.032191 | -49.93% |
| single M=1000 median (s) | 0.114560 | 0.114593 | 0.000033 | +0.03% |
| modules K=10 per=25 median (s) | 0.016182 | 0.016126 | -0.000056 | -0.35% |
| modules K=20 per=25 median (s) | 0.032307 | 0.032278 | -0.000029 | -0.09% |
| modules K=40 per=25 median (s) | 0.114568 | 0.114548 | -0.000020 | -0.02% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

