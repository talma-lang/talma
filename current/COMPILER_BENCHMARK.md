# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1281727 bytes, sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`). Self-compile median wall time 0.214759 s (min 0.214512 s, max 0.214906 s, population variance 1.127e-08), peak RSS 110696 KiB, interposer malloc/free/live/requested bytes 2320927/55/2320872/83488752. Scaling medians: single-file single M=250=0.008018 s, single M=500=0.016108 s, single M=1000=0.064460 s; modules modules K=10 per=25=0.008065 s, modules K=20 per=25=0.016128 s, modules K=40 per=25=0.032342 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.214759 |
| self-compile peak RSS (KiB) | 110696 |
| self-compile malloc count | 2320927 |
| self-compile free count | 55 |
| self-compile live count | 2320872 |
| self-compile requested bytes | 83488752 |
| single M=250 median (s) | 0.008018 |
| single M=500 median (s) | 0.016108 |
| single M=1000 median (s) | 0.064460 |
| modules K=10 per=25 median (s) | 0.008065 |
| modules K=20 per=25 median (s) | 0.016128 |
| modules K=40 per=25 median (s) | 0.032342 |
| seed | `current/frozen.clif` (1281727 bytes, sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`) |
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
| seed size | 1281727 bytes |
| seed sha256 | `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e` |
| source path | `current/src/compiler.talma` |
| source sha256 | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process exec |
| quiet check | machine quiet at start (no process above 5% CPU) |
| empty-process floor | 0.001781 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k8/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.214512 | 0.214759 | 0.214906 | 1.127e-08 | 1281727 | `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 110696 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2320927 free=55 live=2320872 requested_bytes=83488752`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 110696 |
| malloc count | 2320927 |
| free count | 55 |
| live count | 2320872 |
| requested bytes | 83488752 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.007901 | 0.008018 | 0.008182 | 6.030e-09 | 55464 | `c51a9e85d80c6e4cd9718870c3ab96c0098d651d77f97af38b255851a4e714f3` | base |
| single M=500 | 500 | 0.016064 | 0.016108 | 0.016209 | 1.984e-09 | 106714 | `f853d5035307464391a6286911323b0436ae66114adf1a7877face938e17c873` | 2.01x |
| single M=1000 | 1000 | 0.064408 | 0.064460 | 0.064573 | 1.980e-09 | 211214 | `02855487eecec396db457cbe018082de120aa373abc6471e1c9a22059845d5b8` | 4.00x |

Step median ratios: single M=250->single M=500: 2.01x; single M=500->single M=1000: 4.00x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.007878 | 0.008065 | 0.008213 | 8.475e-09 | 52037 | `b14e30381849891fe78cb1844559672040e666b8d48d8871c0e591d495aa1374` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.015971 | 0.016128 | 0.016251 | 7.430e-09 | 100757 | `13ea45e89e32e593479e5c49249c7565244df3a9dc1bb6f9538f2e32c300ea5e` | 2.00x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.032293 | 0.032342 | 0.032522 | 5.843e-09 | 198250 | `ef9c6a113b80cc839c0bc4509b6f28b22d2e6c64bf8e29989f6ff27afb6f0bb4` | 2.01x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.00x; modules K=20 per=25->modules K=40 per=25: 2.01x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1281727 bytes, sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k8/frozen.clif` (1278610 bytes, sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`) and child seed `current/frozen.clif` (1281727 bytes, sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.615349 | 0.214759 | -0.400590 | -65.10% |
| self-compile peak RSS (KiB) | 110716 | 110696 | -20 | -0.02% |
| self-compile malloc | 2320927 | 2320927 | 0 | +0.00% |
| self-compile free | 55 | 55 | 0 | +0.00% |
| self-compile live | 2320872 | 2320872 | 0 | +0.00% |
| self-compile requested_bytes | 83488752 | 83488752 | 0 | +0.00% |
| single M=250 median (s) | 0.016097 | 0.008018 | -0.008079 | -50.19% |
| single M=500 median (s) | 0.032186 | 0.016108 | -0.016078 | -49.95% |
| single M=1000 median (s) | 0.114527 | 0.064460 | -0.050067 | -43.72% |
| modules K=10 per=25 median (s) | 0.016218 | 0.008065 | -0.008153 | -50.27% |
| modules K=20 per=25 median (s) | 0.032292 | 0.016128 | -0.016164 | -50.06% |
| modules K=40 per=25 median (s) | 0.114572 | 0.032342 | -0.082230 | -71.77% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

