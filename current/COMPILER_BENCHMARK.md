# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`). Self-compile median wall time 0.665385 s (min 0.665184 s, max 0.665442 s, population variance 5.791e-09), peak RSS 158076 KiB, interposer malloc/free/live/requested bytes 3849383/55/3849328/119980344. Scaling medians: single-file single M=250=0.016225 s, single M=500=0.032316 s, single M=1000=0.114601 s; modules modules K=10 per=25=0.015838 s, modules K=20 per=25=0.032387 s, modules K=40 per=25=0.114589 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.665385 |
| self-compile peak RSS (KiB) | 158076 |
| self-compile malloc count | 3849383 |
| self-compile free count | 55 |
| self-compile live count | 3849328 |
| self-compile requested bytes | 119980344 |
| single M=250 median (s) | 0.016225 |
| single M=500 median (s) | 0.032316 |
| single M=1000 median (s) | 0.114601 |
| modules K=10 per=25 median (s) | 0.015838 |
| modules K=20 per=25 median (s) | 0.032387 |
| modules K=40 per=25 median (s) | 0.114589 |
| seed | `current/frozen.clif` (1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`) |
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
| seed size | 1277522 bytes |
| seed sha256 | `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8` |
| source path | `current/src/compiler.talma` |
| source sha256 | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process exec |
| quiet check | machine quiet at start (no process above 5% CPU) |
| empty-process floor | 0.001837 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k4/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.665184 | 0.665385 | 0.665442 | 5.791e-09 | 1277522 | `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 158076 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3849383 free=55 live=3849328 requested_bytes=119980344`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 158076 |
| malloc count | 3849383 |
| free count | 55 |
| live count | 3849328 |
| requested bytes | 119980344 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.016134 | 0.016225 | 0.016297 | 3.833e-09 | 55464 | `c51a9e85d80c6e4cd9718870c3ab96c0098d651d77f97af38b255851a4e714f3` | base |
| single M=500 | 500 | 0.032212 | 0.032316 | 0.032402 | 3.111e-09 | 106714 | `f853d5035307464391a6286911323b0436ae66114adf1a7877face938e17c873` | 1.99x |
| single M=1000 | 1000 | 0.114417 | 0.114601 | 0.114688 | 5.922e-09 | 211214 | `02855487eecec396db457cbe018082de120aa373abc6471e1c9a22059845d5b8` | 3.55x |

Step median ratios: single M=250->single M=500: 1.99x; single M=500->single M=1000: 3.55x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.015818 | 0.015838 | 0.016012 | 4.945e-09 | 52037 | `b14e30381849891fe78cb1844559672040e666b8d48d8871c0e591d495aa1374` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.032314 | 0.032387 | 0.032692 | 1.076e-08 | 100757 | `13ea45e89e32e593479e5c49249c7565244df3a9dc1bb6f9538f2e32c300ea5e` | 2.04x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.114408 | 0.114589 | 0.114712 | 9.184e-09 | 198250 | `ef9c6a113b80cc839c0bc4509b6f28b22d2e6c64bf8e29989f6ff27afb6f0bb4` | 3.54x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.04x; modules K=20 per=25->modules K=40 per=25: 3.54x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k4/frozen.clif` (1275431 bytes, sha256 `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`) and child seed `current/frozen.clif` (1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.665533 | 0.665385 | -0.000148 | -0.02% |
| self-compile peak RSS (KiB) | 158076 | 158076 | 0 | +0.00% |
| self-compile malloc | 3849383 | 3849383 | 0 | +0.00% |
| self-compile free | 55 | 55 | 0 | +0.00% |
| self-compile live | 3849328 | 3849328 | 0 | +0.00% |
| self-compile requested_bytes | 119980344 | 119980344 | 0 | +0.00% |
| single M=250 median (s) | 0.015909 | 0.016225 | 0.000317 | +1.99% |
| single M=500 median (s) | 0.032319 | 0.032316 | -0.000004 | -0.01% |
| single M=1000 median (s) | 0.114589 | 0.114601 | 0.000012 | +0.01% |
| modules K=10 per=25 median (s) | 0.016204 | 0.015838 | -0.000366 | -2.26% |
| modules K=20 per=25 median (s) | 0.032407 | 0.032387 | -0.000020 | -0.06% |
| modules K=40 per=25 median (s) | 0.114522 | 0.114589 | 0.000067 | +0.06% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

