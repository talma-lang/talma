# Compiler-performance baseline

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1359982 bytes, sha256 `7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`). Self-compile median wall time 0.171655 s (min 0.170952 s, max 0.172859 s, population variance 4.144e-07), peak RSS 114972 KiB, interposer malloc/free/live/requested bytes 2486446/11738/2474708/89470584. Scaling medians: single-file single M=250=0.005088 s, single M=500=0.011657 s, single M=1000=0.032184 s; modules modules K=10 per=25=0.004950 s, modules K=20 per=25=0.010084 s, modules K=40 per=25=0.024896 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session best-of-9 measurements; no timing pass/fail threshold is asserted and no performance claim is made beyond the recorded measurements.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.171655 |
| self-compile peak RSS (KiB) | 114972 |
| self-compile malloc count | 2486446 |
| self-compile free count | 11738 |
| self-compile live count | 2474708 |
| self-compile requested bytes | 89470584 |
| single M=250 median (s) | 0.005088 |
| single M=500 median (s) | 0.011657 |
| single M=1000 median (s) | 0.032184 |
| modules K=10 per=25 median (s) | 0.004950 |
| modules K=20 per=25 median (s) | 0.010084 |
| modules K=40 per=25 median (s) | 0.024896 |
| seed | `current/frozen.clif` (1359982 bytes, sha256 `7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`) |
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
| seed size | 1359982 bytes |
| seed sha256 | `7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c` |
| source path | `current/src/compiler.talma` |
| source sha256 | `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| best-of | N=9 |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.79 1.66 1.41 2/4824 90677 |
| cpu frequency | 5355.275 MHz |
| empty-process floor | 0.000554 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `tiers/talma_k14/frozen.clif` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.170952 | 0.171655 | 0.172859 | 4.144e-07 | 1359982 | `7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 114972 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2486446 free=11738 live=2474708 requested_bytes=89470584`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 114972 |
| malloc count | 2486446 |
| free count | 11738 |
| live count | 2474708 |
| requested bytes | 89470584 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004933 | 0.005088 | 0.005406 | 2.529e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011226 | 0.011657 | 0.012091 | 5.600e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.29x |
| single M=1000 | 1000 | 0.031600 | 0.032184 | 0.033060 | 2.647e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.76x |

Step median ratios: single M=250->single M=500: 2.29x; single M=500->single M=1000: 2.76x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004799 | 0.004950 | 0.005149 | 1.432e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.009890 | 0.010084 | 0.010292 | 1.975e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.04x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024184 | 0.024896 | 0.025677 | 2.565e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.47x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.04x; modules K=20 per=25->modules K=40 per=25: 2.47x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1359982 bytes, sha256 `7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`).
Scaling: each of the six generated fixtures was compiled twice before timing and the two CLIF outputs are byte-identical (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Parent-versus-child delta

Parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) and child seed `current/frozen.clif` (1359982 bytes, sha256 `7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`) were built and measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The pre-stated regression margin is 10%: a relative increase above 10% in any matched metric is a regression to fix or record as an accepted measured tradeoff. This record asserts no timing pass/fail threshold.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.189790 | 0.171655 | -0.018136 | -9.56% |
| self-compile peak RSS (KiB) | 119764 | 114972 | -4792 | -4.00% |
| self-compile malloc | 2497257 | 2486446 | -10811 | -0.43% |
| self-compile free | 55 | 11738 | 11683 | +21241.82% |
| self-compile live | 2497202 | 2474708 | -22494 | -0.90% |
| self-compile requested_bytes | 89515384 | 89470584 | -44800 | -0.05% |
| single M=250 median (s) | 0.005114 | 0.005088 | -0.000026 | -0.51% |
| single M=500 median (s) | 0.012226 | 0.011657 | -0.000569 | -4.65% |
| single M=1000 median (s) | 0.036496 | 0.032184 | -0.004311 | -11.81% |
| modules K=10 per=25 median (s) | 0.005272 | 0.004950 | -0.000322 | -6.12% |
| modules K=20 per=25 median (s) | 0.010303 | 0.010084 | -0.000219 | -2.12% |
| modules K=40 per=25 median (s) | 0.026365 | 0.024896 | -0.001469 | -5.57% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.

