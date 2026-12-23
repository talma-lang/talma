# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1278610 bytes, sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`). Self-compile median wall time 0.716012 s (min 0.715829 s, max 0.716514 s, population variance 5.991e-08), peak RSS 109680 KiB, interposer malloc/free/live/requested bytes 2308582/55/2308527/83115760. Scaling medians: single-file single M=250=0.016862 s, single M=500=0.065353 s, single M=1000=0.115288 s; modules modules K=10 per=25=0.016706 s, modules K=20 per=25=0.032480 s, modules K=40 per=25=0.114702 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.716012 |
| self-compile peak RSS (KiB) | 109680 |
| self-compile malloc count | 2308582 |
| self-compile free count | 55 |
| self-compile live count | 2308527 |
| self-compile requested bytes | 83115760 |
| single M=250 median (s) | 0.016862 |
| single M=500 median (s) | 0.065353 |
| single M=1000 median (s) | 0.115288 |
| modules K=10 per=25 median (s) | 0.016706 |
| modules K=20 per=25 median (s) | 0.032480 |
| modules K=40 per=25 median (s) | 0.114702 |
| seed | `current/frozen.clif` (1278610 bytes, sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`) |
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
| seed size | 1278610 bytes |
| seed sha256 | `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c` |
| source path | `current/src/compiler.talma` |
| source sha256 | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process exec |
| quiet check | machine quiet at start (no process above 5% CPU) |
| empty-process floor | 0.001856 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k7/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.715829 | 0.716012 | 0.716514 | 5.991e-08 | 1278610 | `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 109680 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2308582 free=55 live=2308527 requested_bytes=83115760`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 109680 |
| malloc count | 2308582 |
| free count | 55 |
| live count | 2308527 |
| requested bytes | 83115760 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.016629 | 0.016862 | 0.017108 | 1.931e-08 | 55464 | `c51a9e85d80c6e4cd9718870c3ab96c0098d651d77f97af38b255851a4e714f3` | base |
| single M=500 | 500 | 0.032469 | 0.065353 | 0.065930 | 1.067e-04 | 106714 | `f853d5035307464391a6286911323b0436ae66114adf1a7877face938e17c873` | 3.88x |
| single M=1000 | 1000 | 0.114504 | 0.115288 | 0.164843 | 2.441e-04 | 211214 | `02855487eecec396db457cbe018082de120aa373abc6471e1c9a22059845d5b8` | 1.76x |

Step median ratios: single M=250->single M=500: 3.88x; single M=500->single M=1000: 1.76x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.016502 | 0.016706 | 0.017035 | 2.661e-08 | 52037 | `b14e30381849891fe78cb1844559672040e666b8d48d8871c0e591d495aa1374` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.032175 | 0.032480 | 0.065278 | 1.824e-04 | 100757 | `13ea45e89e32e593479e5c49249c7565244df3a9dc1bb6f9538f2e32c300ea5e` | 1.94x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.114247 | 0.114702 | 0.165002 | 2.503e-04 | 198250 | `ef9c6a113b80cc839c0bc4509b6f28b22d2e6c64bf8e29989f6ff27afb6f0bb4` | 3.53x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.94x; modules K=20 per=25->modules K=40 per=25: 3.53x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1278610 bytes, sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k7/frozen.clif` (1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`) and child seed `current/frozen.clif` (1278610 bytes, sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.765946 | 0.716012 | -0.049934 | -6.52% |
| self-compile peak RSS (KiB) | 156992 | 109680 | -47312 | -30.14% |
| self-compile malloc | 3856972 | 2308582 | -1548390 | -40.15% |
| self-compile free | 55 | 55 | 0 | +0.00% |
| self-compile live | 3856917 | 2308527 | -1548390 | -40.15% |
| self-compile requested_bytes | 120198960 | 83115760 | -37083200 | -30.85% |
| single M=250 median (s) | 0.016822 | 0.016862 | 0.000040 | +0.24% |
| single M=500 median (s) | 0.065361 | 0.065353 | -0.000008 | -0.01% |
| single M=1000 median (s) | 0.114838 | 0.115288 | 0.000450 | +0.39% |
| modules K=10 per=25 median (s) | 0.016693 | 0.016706 | 0.000012 | +0.07% |
| modules K=20 per=25 median (s) | 0.064321 | 0.032480 | -0.031841 | -49.50% |
| modules K=40 per=25 median (s) | 0.115197 | 0.114702 | -0.000496 | -0.43% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

