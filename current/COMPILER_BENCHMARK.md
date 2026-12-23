# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1351823 bytes, sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`). Self-compile median wall time 0.177639 s (min 0.171998 s, max 0.200534 s, population variance 8.597e-05), peak RSS 117884 KiB, interposer malloc/free/live/requested bytes 2468649/56/2468593/88864584. Scaling medians: single-file single M=250=0.005291 s, single M=500=0.012302 s, single M=1000=0.034138 s; modules modules K=10 per=25=0.005216 s, modules K=20 per=25=0.010158 s, modules K=40 per=25=0.025041 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.177639 |
| self-compile peak RSS (KiB) | 117884 |
| self-compile malloc count | 2468649 |
| self-compile free count | 56 |
| self-compile live count | 2468593 |
| self-compile requested bytes | 88864584 |
| single M=250 median (s) | 0.005291 |
| single M=500 median (s) | 0.012302 |
| single M=1000 median (s) | 0.034138 |
| modules K=10 per=25 median (s) | 0.005216 |
| modules K=20 per=25 median (s) | 0.010158 |
| modules K=40 per=25 median (s) | 0.025041 |
| seed | `current/frozen.clif` (1351823 bytes, sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`) |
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
| seed size | 1351823 bytes |
| seed sha256 | `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` |
| source path | `current/src/compiler.talma` |
| source sha256 | `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| empty-process floor | 0.000760 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k14/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.171998 | 0.177639 | 0.200534 | 8.597e-05 | 1351823 | `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 117884 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2468649 free=56 live=2468593 requested_bytes=88864584`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 117884 |
| malloc count | 2468649 |
| free count | 56 |
| live count | 2468593 |
| requested bytes | 88864584 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005126 | 0.005291 | 0.005633 | 2.984e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011853 | 0.012302 | 0.013458 | 1.791e-07 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.33x |
| single M=1000 | 1000 | 0.032885 | 0.034138 | 0.034651 | 3.767e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.77x |

Step median ratios: single M=250->single M=500: 2.33x; single M=500->single M=1000: 2.77x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004968 | 0.005216 | 0.005444 | 1.896e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.009929 | 0.010158 | 0.010492 | 4.444e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.95x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024304 | 0.025041 | 0.026208 | 4.487e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.47x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.95x; modules K=20 per=25->modules K=40 per=25: 2.47x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1351823 bytes, sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) and child seed `current/frozen.clif` (1351823 bytes, sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.193249 | 0.177639 | -0.015611 | -8.08% |
| self-compile peak RSS (KiB) | 118140 | 117884 | -256 | -0.22% |
| self-compile malloc | 2479408 | 2468649 | -10759 | -0.43% |
| self-compile free | 55 | 56 | 1 | +1.82% |
| self-compile live | 2479353 | 2468593 | -10760 | -0.43% |
| self-compile requested_bytes | 88909720 | 88864584 | -45136 | -0.05% |
| single M=250 median (s) | 0.005464 | 0.005291 | -0.000173 | -3.16% |
| single M=500 median (s) | 0.013012 | 0.012302 | -0.000710 | -5.46% |
| single M=1000 median (s) | 0.036918 | 0.034138 | -0.002780 | -7.53% |
| modules K=10 per=25 median (s) | 0.005326 | 0.005216 | -0.000110 | -2.07% |
| modules K=20 per=25 median (s) | 0.010593 | 0.010158 | -0.000435 | -4.10% |
| modules K=40 per=25 median (s) | 0.027835 | 0.025041 | -0.002794 | -10.04% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

