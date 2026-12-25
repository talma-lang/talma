# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1358090 bytes, sha256 `7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`). Self-compile median wall time 0.192230 s (min 0.182180 s, max 0.348135 s, population variance 2.454e-03), peak RSS 113992 KiB, interposer malloc/free/live/requested bytes 2480936/9354/2471582/89288864. Scaling medians: single-file single M=250=0.020694 s, single M=500=0.047608 s, single M=1000=0.133954 s; modules modules K=10 per=25=0.018802 s, modules K=20 per=25=0.038797 s, modules K=40 per=25=0.095726 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.192230 |
| self-compile peak RSS (KiB) | 113992 |
| self-compile malloc count | 2480936 |
| self-compile free count | 9354 |
| self-compile live count | 2471582 |
| self-compile requested bytes | 89288864 |
| single M=250 median (s) | 0.020694 |
| single M=500 median (s) | 0.047608 |
| single M=1000 median (s) | 0.133954 |
| modules K=10 per=25 median (s) | 0.018802 |
| modules K=20 per=25 median (s) | 0.038797 |
| modules K=40 per=25 median (s) | 0.095726 |
| seed | `current/frozen.clif` (1358090 bytes, sha256 `7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`) |
| source | `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) |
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
| seed size | 1358090 bytes |
| seed sha256 | `7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1` |
| source path | `current/src/compiler.talma` |
| source sha256 | `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| empty-process floor | 0.002226 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k14/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.182180 | 0.192230 | 0.348135 | 2.454e-03 | 1358090 | `7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 113992 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2480936 free=9354 live=2471582 requested_bytes=89288864`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 113992 |
| malloc count | 2480936 |
| free count | 9354 |
| live count | 2471582 |
| requested bytes | 89288864 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.017351 | 0.020694 | 0.022539 | 1.730e-06 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.043890 | 0.047608 | 0.050025 | 3.146e-06 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.30x |
| single M=1000 | 1000 | 0.074685 | 0.133954 | 0.141890 | 4.026e-04 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.81x |

Step median ratios: single M=250->single M=500: 2.30x; single M=500->single M=1000: 2.81x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.014395 | 0.018802 | 0.020538 | 2.946e-06 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.021764 | 0.038797 | 0.043528 | 3.878e-05 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.06x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.066672 | 0.095726 | 0.102324 | 1.241e-04 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.47x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.06x; modules K=20 per=25->modules K=40 per=25: 2.47x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1358090 bytes, sha256 `7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) and child seed `current/frozen.clif` (1358090 bytes, sha256 `7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.417961 | 0.192230 | -0.225730 | -54.01% |
| self-compile peak RSS (KiB) | 118896 | 113992 | -4904 | -4.12% |
| self-compile malloc | 2491728 | 2480936 | -10792 | -0.43% |
| self-compile free | 55 | 9354 | 9299 | +16907.27% |
| self-compile live | 2491673 | 2471582 | -20091 | -0.81% |
| self-compile requested_bytes | 89333648 | 89288864 | -44784 | -0.05% |
| single M=250 median (s) | 0.020365 | 0.020694 | 0.000328 | +1.61% |
| single M=500 median (s) | 0.048594 | 0.047608 | -0.000986 | -2.03% |
| single M=1000 median (s) | 0.144347 | 0.133954 | -0.010393 | -7.20% |
| modules K=10 per=25 median (s) | 0.020083 | 0.018802 | -0.001281 | -6.38% |
| modules K=20 per=25 median (s) | 0.040731 | 0.038797 | -0.001934 | -4.75% |
| modules K=40 per=25 median (s) | 0.094715 | 0.095726 | 0.001011 | +1.07% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

