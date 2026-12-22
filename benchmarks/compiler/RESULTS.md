# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1232448 bytes, sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`). Self-compile median wall time 0.665344 s (min 0.665189 s, max 0.665487 s, population variance 1.071e-08), peak RSS 151192 KiB, interposer malloc/free/live/requested bytes 3668348/55/3668293/114703032. Scaling medians: single-file single M=250=0.016103 s, single M=500=0.064434 s, single M=1000=0.114498 s; modules modules K=10 per=25=0.016136 s, modules K=20 per=25=0.032238 s, modules K=40 per=25=0.114507 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.665344 |
| self-compile peak RSS (KiB) | 151192 |
| self-compile malloc count | 3668348 |
| self-compile free count | 55 |
| self-compile live count | 3668293 |
| self-compile requested bytes | 114703032 |
| single M=250 median (s) | 0.016103 |
| single M=500 median (s) | 0.064434 |
| single M=1000 median (s) | 0.114498 |
| modules K=10 per=25 median (s) | 0.016136 |
| modules K=20 per=25 median (s) | 0.032238 |
| modules K=40 per=25 median (s) | 0.114507 |
| seed | `current/frozen.clif` (1232448 bytes, sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`) |
| source | `current/src/compiler.talma` (sha256 `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`) |
| record | `benchmarks/compiler/RESULTS.md` |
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
| seed size | 1232448 bytes |
| seed sha256 | `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` |
| source path | `current/src/compiler.talma` |
| source sha256 | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process exec |
| quiet check | machine quiet at start (no process above 5% CPU) |
| empty-process floor | 0.001799 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | not supplied |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.665189 | 0.665344 | 0.665487 | 1.071e-08 | 1232448 | `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 151192 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3668348 free=55 live=3668293 requested_bytes=114703032`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 151192 |
| malloc count | 3668348 |
| free count | 55 |
| live count | 3668293 |
| requested bytes | 114703032 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.016028 | 0.016103 | 0.016262 | 4.958e-09 | 55464 | `c51a9e85d80c6e4cd9718870c3ab96c0098d651d77f97af38b255851a4e714f3` | base |
| single M=500 | 500 | 0.031995 | 0.064434 | 0.065732 | 1.825e-04 | 106714 | `f853d5035307464391a6286911323b0436ae66114adf1a7877face938e17c873` | 4.00x |
| single M=1000 | 1000 | 0.114385 | 0.114498 | 0.114558 | 2.690e-09 | 211214 | `02855487eecec396db457cbe018082de120aa373abc6471e1c9a22059845d5b8` | 1.78x |

Step median ratios: single M=250->single M=500: 4.00x; single M=500->single M=1000: 1.78x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.016031 | 0.016136 | 0.016186 | 2.802e-09 | 52037 | `b14e30381849891fe78cb1844559672040e666b8d48d8871c0e591d495aa1374` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.032013 | 0.032238 | 0.064269 | 1.012e-04 | 100757 | `13ea45e89e32e593479e5c49249c7565244df3a9dc1bb6f9538f2e32c300ea5e` | 2.00x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.114358 | 0.114507 | 0.114685 | 7.867e-09 | 198250 | `ef9c6a113b80cc839c0bc4509b6f28b22d2e6c64bf8e29989f6ff27afb6f0bb4` | 3.55x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.00x; modules K=20 per=25->modules K=40 per=25: 3.55x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1232448 bytes, sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed not supplied (`--parent-seed` absent); no parent compiler was built and no parent-versus-child measurement was run for this record. Parent and child runs must use the same host and session; the pre-stated regression margin is 10% for compiler-changing tiers. For a tier whose compiler source and seed are byte-identical to its parent (copy identity 20/20, seed delta 0), the parent-versus-child delta is 0 (derived) by copy identity; falsifier: any source or seed byte difference or any parent-versus-child emitted CLIF sha difference. Measured run variance is recorded in the scaling tables and is not a byte-identity falsifier.

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

