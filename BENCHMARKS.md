# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1741476 bytes, sha256 `ebfe9fcb2d98f61840df5da80145b1b2a5c0d17af4c6c07b91243376598ce04d`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.209163 s (min 0.207066 s, max 0.214613 s, population variance 6.847e-06), peak RSS 145916 KiB, interposer malloc/free/live/requested bytes 3214500/38630/3175870/114091056. Scaling medians: single-file single M=250=0.005503 s, single M=500=0.009993 s, single M=1000=0.021312 s; modules modules K=10 per=25=0.004909 s, modules K=20 per=25=0.009345 s, modules K=40 per=25=0.018762 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.209163 |
| self-compile peak RSS (KiB) | 145916 |
| self-compile malloc count | 3214500 |
| self-compile free count | 38630 |
| self-compile live count | 3175870 |
| self-compile requested bytes | 114091056 |
| single M=250 median (s) | 0.005503 |
| single M=500 median (s) | 0.009993 |
| single M=1000 median (s) | 0.021312 |
| modules K=10 per=25 median (s) | 0.004909 |
| modules K=20 per=25 median (s) | 0.009345 |
| modules K=40 per=25 median (s) | 0.018762 |
| seed | `current/frozen.clif` (1741476 bytes, sha256 `ebfe9fcb2d98f61840df5da80145b1b2a5c0d17af4c6c07b91243376598ce04d`) |
| source | `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) |
| record | `BENCHMARKS.md` |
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
| parent assembler | `assembler/target/release/talma_assembler` |
| seed path | `current/frozen.clif` |
| seed size | 1741476 bytes |
| seed sha256 | `ebfe9fcb2d98f61840df5da80145b1b2a5c0d17af4c6c07b91243376598ce04d` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.36 0.36 0.62 1/4593 483 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000786 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-fnfind-20261230-a/parent/current/frozen.clif` |
| parent source | /tmp/talma-fnfind-20261230-a/parent/current/src/compiler.talma |
| parent lib | /tmp/talma-fnfind-20261230-a/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-9r80m8ig/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 4016981081 | 3326692618 | -690288463 | -17.1843% | `ebfe9fcb2d98f61840df5da80145b1b2a5c0d17af4c6c07b91243376598ce04d` | `ebfe9fcb2d98f61840df5da80145b1b2a5c0d17af4c6c07b91243376598ce04d` |
| single M=250 | 86548251 | 74392623 | -12155628 | -14.0449% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 244008856 | 163734219 | -80274637 | -32.8982% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 797104107 | 390055000 | -407049107 | -51.0660% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 79967853 | 63911512 | -16056341 | -20.0785% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 183591653 | 134683340 | -48908313 | -26.6397% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 526786908 | 286645214 | -240141694 | -45.5861% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.207066 | 0.209163 | 0.214613 | 6.847e-06 | 1741476 | `ebfe9fcb2d98f61840df5da80145b1b2a5c0d17af4c6c07b91243376598ce04d` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 145916 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3214500 free=38630 live=3175870 requested_bytes=114091056`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 145916 |
| malloc count | 3214500 |
| free count | 38630 |
| live count | 3175870 |
| requested bytes | 114091056 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005158 | 0.005503 | 0.005772 | 4.995e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.009757 | 0.009993 | 0.010498 | 6.503e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.82x |
| single M=1000 | 1000 | 0.020946 | 0.021312 | 0.022505 | 2.743e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.13x |

Step median ratios: single M=250->single M=500: 1.82x; single M=500->single M=1000: 2.13x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004762 | 0.004909 | 0.004963 | 3.979e-09 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008948 | 0.009345 | 0.010010 | 1.035e-07 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.90x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.018008 | 0.018762 | 0.019376 | 3.006e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.01x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.90x; modules K=20 per=25->modules K=40 per=25: 2.01x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1741476 bytes, sha256 `ebfe9fcb2d98f61840df5da80145b1b2a5c0d17af4c6c07b91243376598ce04d`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-fnfind-20261230-a/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000966, 0.000814, 0.000786, 0.000899, 0.001067, 0.000909, 0.000950, 0.000894, 0.000920 | 0.000786 | 0.000909 | 0.001067 | 6.048e-09 |
| self-compile | child | 0.209057, 0.207066, 0.207980, 0.209391, 0.214235, 0.214613, 0.209163, 0.212195, 0.208175 | 0.207066 | 0.209163 | 0.214613 | 6.847e-06 |
| self-compile | parent | 0.236062, 0.232858, 0.233830, 0.236035, 0.235271, 0.232135, 0.236491, 0.232433, 0.233648 | 0.232135 | 0.233830 | 0.236491 | 2.528e-06 |
| controlled-input self-compile | child | 0.209057, 0.207066, 0.207980, 0.209391, 0.214235, 0.214613, 0.209163, 0.212195, 0.208175 | 0.207066 | 0.209163 | 0.214613 | 6.847e-06 |
| controlled-input self-compile | parent | 0.233120, 0.232332, 0.233644, 0.237183, 0.235169, 0.239365, 0.236531, 0.231463, 0.234357 | 0.231463 | 0.234357 | 0.239365 | 5.692e-06 |
| single M=250 | child | 0.005158, 0.005563, 0.005178, 0.005772, 0.005206, 0.005652, 0.005181, 0.005503, 0.005540 | 0.005158 | 0.005503 | 0.005772 | 4.995e-08 |
| single M=250 | parent | 0.005394, 0.005521, 0.005721, 0.005451, 0.005588, 0.005660, 0.005352, 0.005389, 0.005399 | 0.005352 | 0.005451 | 0.005721 | 1.562e-08 |
| single M=500 | child | 0.010453, 0.009825, 0.009984, 0.010233, 0.009757, 0.010197, 0.010498, 0.009993, 0.009859 | 0.009757 | 0.009993 | 0.010498 | 6.503e-08 |
| single M=500 | parent | 0.012550, 0.012376, 0.012351, 0.011904, 0.012404, 0.012411, 0.012232, 0.011914, 0.012621 | 0.011904 | 0.012376 | 0.012621 | 5.634e-08 |
| single M=1000 | child | 0.021852, 0.021034, 0.021026, 0.020946, 0.021191, 0.021312, 0.021998, 0.021969, 0.022505 | 0.020946 | 0.021312 | 0.022505 | 2.743e-07 |
| single M=1000 | parent | 0.032910, 0.032800, 0.032907, 0.032538, 0.032805, 0.032214, 0.032153, 0.032054, 0.032022 | 0.032022 | 0.032538 | 0.032910 | 1.274e-07 |
| modules K=10 per=25 | child | 0.004914, 0.004812, 0.004811, 0.004963, 0.004909, 0.004927, 0.004904, 0.004909, 0.004762 | 0.004762 | 0.004909 | 0.004963 | 3.979e-09 |
| modules K=10 per=25 | parent | 0.005076, 0.005149, 0.005148, 0.005185, 0.005318, 0.005305, 0.005266, 0.005294, 0.005431 | 0.005076 | 0.005266 | 0.005431 | 1.078e-08 |
| modules K=20 per=25 | child | 0.009045, 0.009034, 0.010010, 0.009345, 0.009559, 0.009441, 0.009392, 0.009033, 0.008948 | 0.008948 | 0.009345 | 0.010010 | 1.035e-07 |
| modules K=20 per=25 | parent | 0.010792, 0.010543, 0.010373, 0.010101, 0.010237, 0.010576, 0.010387, 0.010315, 0.010660 | 0.010101 | 0.010387 | 0.010792 | 4.227e-08 |
| modules K=40 per=25 | child | 0.019158, 0.018054, 0.018031, 0.019147, 0.018762, 0.018075, 0.018008, 0.019376, 0.019077 | 0.018008 | 0.018762 | 0.019376 | 3.006e-07 |
| modules K=40 per=25 | parent | 0.026010, 0.026082, 0.026603, 0.025668, 0.024988, 0.026016, 0.024873, 0.025360, 0.025600 | 0.024873 | 0.025668 | 0.026603 | 2.749e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-fnfind-20261230-a/parent/current/frozen.clif` (1733982 bytes, sha256 `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8`), parent source `/tmp/talma-fnfind-20261230-a/parent/current/src/compiler.talma`, parent lib `/tmp/talma-fnfind-20261230-a/parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.233830 | 0.209163 | -0.024667 | -10.55% |
| controlled-input self-compile median wall time (s) | 0.234357 | 0.209163 | -0.025194 | -10.75% |
| self-compile peak RSS (KiB) | 144704 | 145916 | 1212 | +0.84% |
| own-source compiler source bytes | 865857 | 870298 | 4441 | +0.51% |
| own-source CLIF bytes | 1733982 | 1741476 | 7494 | +0.43% |
| compiler .text bytes | 367399 | 368543 | 1144 | +0.31% |
| self-compile malloc | 3198700 | 3214500 | 15800 | +0.49% |
| self-compile free | 38464 | 38630 | 166 | +0.43% |
| self-compile live | 3160236 | 3175870 | 15634 | +0.49% |
| self-compile requested_bytes | 113489568 | 114091056 | 601488 | +0.53% |
| single M=250 median (s) | 0.005451 | 0.005503 | 0.000052 | +0.95% |
| single M=500 median (s) | 0.012376 | 0.009993 | -0.002383 | -19.26% |
| single M=1000 median (s) | 0.032538 | 0.021312 | -0.011226 | -34.50% |
| modules K=10 per=25 median (s) | 0.005266 | 0.004909 | -0.000357 | -6.78% |
| modules K=20 per=25 median (s) | 0.010387 | 0.009345 | -0.001042 | -10.03% |
| modules K=40 per=25 median (s) | 0.025668 | 0.018762 | -0.006906 | -26.91% |

## Instrument limits

- Timing includes process start and cannot separate read, load, parse, typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot attribute allocation sites, see overreads, or detect reference-count imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime correctness.
- Compiler `.text` is the compiler object `.text` section size from `size -A`; it excludes data, loader, and runtime.
- Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.
- Controlled-input self-compile child statistics equal the child own-source self-compile statistics because the command is identical; the parent uses the selected child source and include root.
- Callgrind measures guest `Ir` on one normalized compiler copy; guest `Ir` includes process startup, Valgrind changes the execution environment, and the result is not a wall-time, cache, or RSS measurement. One Callgrind pass per input is deterministic at the same normalized pathname.
- Three sizes per shape support an observation of scaling, not an isolated loader bound.
<!-- endbenchmark-section:compiler -->

<!-- benchmark-section:workloads -->
## Workloads

## At a glance

Single-host, single-session measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians; output equality was checked byte-for-byte with `cmp` before timing. No timing threshold is asserted and no phase-2 tool claim is made.

| workload | largest size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.097869 | 0.232539 | 0.095901 | 0.071842 | 0.42x | 1.02x | 1.36x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010001 | 0.009879 | 0.011738 | 0.011339 | 1.01x | 0.85x | 0.88x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051129 | 0.243497 | 0.071225 | 0.044632 | 0.21x | 0.72x | 1.15x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.087578 | 0.167734 | 0.091007 | 0.091845 | 0.52x | 0.96x | 0.95x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.220076 | 0.424333 | 0.275090 | 0.184144 | 0.52x | 0.80x | 1.20x | byte-equal (`cmp` exit 0) |

## Conditions

| item | value |
|---|---|
| host | hakim-linux |
| cpu | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| kernel | Linux 7.3.8-378.current |
| distro | Solus 4.9 Serenity |
| gcc | gcc (Solus) 15.2.1 20260604 |
| rustc | rustc 1.99.1 (58cf8f9c3 2026-10-13) |
| python | 3.14.11 |
| seed | `current/frozen.clif` (1733982 bytes, sha256 `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| compiler build | `assembler/target/release/talma_assembler <seed> child.o; cc -o child_compiler child.o` |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| C flags | `-O0`, `-O2` |
| Rust flags | `-O` |
| benchmark run cap | 32 GB vmem (`RLIMIT_AS`, 32000000000 bytes) |
| compile cap | 4 GB vmem (`RLIMIT_AS`, 4000000000 bytes) |
| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling; one warm-up and N=9 timed runs |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.48 1.54 1.59 3/4773 45 |
| cpu frequency | 5454.033 MHz |
| instrument floor | 0.000919 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/peer-fairness-audit/parent/current/frozen.clif` (1733982 bytes, sha256 `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/peer-fairness-audit/parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent workload root | `/tmp/peer-fairness-audit/parent/benchmarks/workloads` |

Workload sizes:

| workload | sizes | unit |
|---|---|---|
| literal_search | 16000000, 64000000, 256000000 | buffer bytes |
| dir_walk | 1024, 4096, 16384 | generated files |
| json_filter | 100000, 400000, 1600000 | JSON records |
| expr_interp | 500000, 2000000, 8000000 | 8-instruction groups |
| sort_map | 200000, 800000, 3200000 | i64 elements |

Source paths:

| workload | Talma | C | Rust |
|---|---|---|---|
| literal_search | `benchmarks/workloads/literal_search/literal_search.talma` | `benchmarks/workloads/literal_search/literal_search.c` | `benchmarks/workloads/literal_search/literal_search.rs` |
| dir_walk | `benchmarks/workloads/dir_walk/dir_walk.talma` | `benchmarks/workloads/dir_walk/dir_walk.c` | `benchmarks/workloads/dir_walk/dir_walk.rs` |
| json_filter | `benchmarks/workloads/json_filter/json_filter.talma` | `benchmarks/workloads/json_filter/json_filter.c` | `benchmarks/workloads/json_filter/json_filter.rs` |
| expr_interp | `benchmarks/workloads/expr_interp/expr_interp.talma` | `benchmarks/workloads/expr_interp/expr_interp.c` | `benchmarks/workloads/expr_interp/expr_interp.rs` |
| sort_map | `benchmarks/workloads/sort_map/sort_map.talma` | `benchmarks/workloads/sort_map/sort_map.c` | `benchmarks/workloads/sort_map/sort_map.rs` |

## Source identity

| workload | side | source | sha256 |
|---|---|---|---|
| literal_search | parent | `/tmp/peer-fairness-audit/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/peer-fairness-audit/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/peer-fairness-audit/parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/peer-fairness-audit/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/peer-fairness-audit/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006556 | 0.007108 | 0.009168 | 5.846e-07 | 0.015354 | 0.015721 | 0.016172 | 6.152e-08 | 0.006520 | 0.006681 | 0.007094 | 3.679e-08 | 0.005148 | 0.005413 | 0.005952 | 5.765e-08 | 0.45x | 1.06x | 1.31x |
| 64000000 | 0.023739 | 0.024880 | 0.026062 | 6.999e-07 | 0.056904 | 0.057811 | 0.059610 | 6.812e-07 | 0.023464 | 0.023763 | 0.026872 | 1.011e-06 | 0.017558 | 0.018177 | 0.018731 | 1.727e-07 | 0.43x | 1.05x | 1.37x |
| 256000000 | 0.095769 | 0.097869 | 0.100675 | 2.611e-06 | 0.223750 | 0.232539 | 0.242823 | 2.796e-05 | 0.092509 | 0.095901 | 0.099050 | 3.720e-06 | 0.070438 | 0.071842 | 0.078942 | 7.256e-06 | 0.42x | 1.02x | 1.36x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001565 | 0.001635 | 0.002289 | 4.629e-08 | 0.001549 | 0.001581 | 0.002071 | 2.420e-08 | 0.001540 | 0.001556 | 0.001707 | 3.994e-09 | 0.001716 | 0.001728 | 0.001836 | 1.187e-09 | 1.03x | 1.05x | 0.95x |
| 4096 | 0.003189 | 0.003244 | 0.004132 | 8.869e-08 | 0.003212 | 0.003272 | 0.003975 | 5.289e-08 | 0.003150 | 0.003167 | 0.003683 | 2.651e-08 | 0.003634 | 0.003659 | 0.004089 | 1.944e-08 | 0.99x | 1.02x | 0.89x |
| 16384 | 0.009851 | 0.010001 | 0.013041 | 1.368e-06 | 0.009682 | 0.009879 | 0.014496 | 2.387e-06 | 0.009673 | 0.011738 | 0.018930 | 9.061e-06 | 0.011236 | 0.011339 | 0.011823 | 2.890e-08 | 1.01x | 0.85x | 0.88x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003878 | 0.003907 | 0.004307 | 1.819e-08 | 0.015953 | 0.016024 | 0.016288 | 8.665e-09 | 0.005042 | 0.005082 | 0.005377 | 1.124e-08 | 0.003473 | 0.003520 | 0.003944 | 2.356e-08 | 0.24x | 0.77x | 1.11x |
| 400000 | 0.012970 | 0.013233 | 0.013674 | 5.496e-08 | 0.060851 | 0.061594 | 0.062469 | 3.543e-07 | 0.017979 | 0.018666 | 0.019067 | 1.264e-07 | 0.011200 | 0.011362 | 0.011804 | 3.390e-08 | 0.21x | 0.71x | 1.16x |
| 1600000 | 0.050655 | 0.051129 | 0.052869 | 4.209e-07 | 0.242459 | 0.243497 | 0.245846 | 1.072e-06 | 0.070563 | 0.071225 | 0.072272 | 5.249e-07 | 0.043521 | 0.044632 | 0.045146 | 2.016e-07 | 0.21x | 0.72x | 1.15x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005875 | 0.006167 | 0.006682 | 7.781e-08 | 0.011089 | 0.011447 | 0.012058 | 1.470e-07 | 0.005913 | 0.006013 | 0.006826 | 8.141e-08 | 0.005940 | 0.006268 | 0.007321 | 2.837e-07 | 0.54x | 1.03x | 0.98x |
| 2000000 | 0.021265 | 0.022221 | 0.023199 | 4.357e-07 | 0.042188 | 0.042431 | 0.043500 | 1.762e-07 | 0.022326 | 0.022944 | 0.023407 | 1.424e-07 | 0.022394 | 0.023669 | 0.026364 | 1.256e-06 | 0.52x | 0.97x | 0.94x |
| 8000000 | 0.086617 | 0.087578 | 0.089695 | 8.721e-07 | 0.166491 | 0.167734 | 0.168357 | 3.460e-07 | 0.089391 | 0.091007 | 0.093142 | 1.524e-06 | 0.090610 | 0.091845 | 0.092940 | 6.349e-07 | 0.52x | 0.96x | 0.95x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008111 | 0.008556 | 0.009508 | 1.650e-07 | 0.019897 | 0.020502 | 0.020942 | 1.191e-07 | 0.012766 | 0.013512 | 0.013692 | 7.334e-08 | 0.007163 | 0.007290 | 0.007650 | 2.255e-08 | 0.42x | 0.63x | 1.17x |
| 800000 | 0.036286 | 0.040006 | 0.041256 | 3.925e-06 | 0.087668 | 0.087934 | 0.090907 | 1.518e-06 | 0.055443 | 0.056012 | 0.058006 | 5.215e-07 | 0.030888 | 0.031264 | 0.035388 | 1.773e-06 | 0.45x | 0.71x | 1.28x |
| 3200000 | 0.205233 | 0.220076 | 0.229727 | 4.302e-05 | 0.419540 | 0.424333 | 0.446056 | 6.315e-05 | 0.264111 | 0.275090 | 0.283048 | 2.818e-05 | 0.174009 | 0.184144 | 0.222568 | 2.316e-04 | 0.52x | 0.80x | 1.20x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.001130, 0.000980, 0.000968, 0.000957, 0.000975, 0.000923, 0.000962, 0.000954, 0.000919 | 0.000919 | 0.000962 | 0.001130 | 3.430e-09 |
| literal_search | 16000000 | talma | 0.007510, 0.009168, 0.007359, 0.006639, 0.006556, 0.006586, 0.007108, 0.007647, 0.007040 | 0.006556 | 0.007108 | 0.009168 | 5.846e-07 |
| literal_search | 16000000 | talma-parent | 0.006886, 0.006573, 0.007061, 0.007599, 0.007452, 0.008040, 0.007018, 0.007036, 0.007177 | 0.006573 | 0.007061 | 0.008040 | 1.666e-07 |
| literal_search | 16000000 | c0 | 0.015843, 0.016172, 0.015721, 0.015381, 0.015850, 0.015730, 0.015505, 0.015519, 0.015354 | 0.015354 | 0.015721 | 0.016172 | 6.152e-08 |
| literal_search | 16000000 | c2 | 0.006681, 0.006835, 0.007094, 0.006799, 0.006539, 0.006520, 0.006983, 0.006635, 0.006564 | 0.006520 | 0.006681 | 0.007094 | 3.679e-08 |
| literal_search | 16000000 | rust | 0.005367, 0.005340, 0.005148, 0.005952, 0.005645, 0.005526, 0.005604, 0.005413, 0.005152 | 0.005148 | 0.005413 | 0.005952 | 5.765e-08 |
| literal_search | 64000000 | talma | 0.023846, 0.024036, 0.026062, 0.024880, 0.024100, 0.023739, 0.025052, 0.025942, 0.025280 | 0.023739 | 0.024880 | 0.026062 | 6.999e-07 |
| literal_search | 64000000 | talma-parent | 0.025886, 0.026428, 0.026220, 0.024718, 0.024335, 0.025336, 0.025227, 0.025838, 0.023975 | 0.023975 | 0.025336 | 0.026428 | 6.418e-07 |
| literal_search | 64000000 | c0 | 0.056904, 0.058142, 0.059444, 0.058047, 0.059610, 0.057811, 0.057698, 0.057700, 0.057647 | 0.056904 | 0.057811 | 0.059610 | 6.812e-07 |
| literal_search | 64000000 | c2 | 0.023521, 0.023586, 0.023464, 0.023668, 0.026872, 0.024114, 0.023763, 0.024249, 0.024510 | 0.023464 | 0.023763 | 0.026872 | 1.011e-06 |
| literal_search | 64000000 | rust | 0.018731, 0.017849, 0.017657, 0.017558, 0.018704, 0.018506, 0.018418, 0.018177, 0.017972 | 0.017558 | 0.018177 | 0.018731 | 1.727e-07 |
| literal_search | 256000000 | talma | 0.097869, 0.096869, 0.100147, 0.095769, 0.099570, 0.098623, 0.100675, 0.096619, 0.097070 | 0.095769 | 0.097869 | 0.100675 | 2.611e-06 |
| literal_search | 256000000 | talma-parent | 0.097719, 0.097249, 0.098586, 0.095726, 0.097035, 0.097841, 0.095656, 0.099067, 0.098462 | 0.095656 | 0.097719 | 0.099067 | 1.283e-06 |
| literal_search | 256000000 | c0 | 0.232539, 0.232668, 0.223750, 0.232658, 0.230983, 0.233507, 0.224096, 0.232466, 0.242823 | 0.223750 | 0.232539 | 0.242823 | 2.796e-05 |
| literal_search | 256000000 | c2 | 0.093907, 0.092509, 0.097273, 0.094447, 0.097743, 0.095901, 0.096113, 0.095007, 0.099050 | 0.092509 | 0.095901 | 0.099050 | 3.720e-06 |
| literal_search | 256000000 | rust | 0.071206, 0.078942, 0.072492, 0.072074, 0.070438, 0.076118, 0.071541, 0.071842, 0.070492 | 0.070438 | 0.071842 | 0.078942 | 7.256e-06 |
| dir_walk | 1024 | talma | 0.001860, 0.001825, 0.001617, 0.002289, 0.001723, 0.001633, 0.001565, 0.001580, 0.001635 | 0.001565 | 0.001635 | 0.002289 | 4.629e-08 |
| dir_walk | 1024 | talma-parent | 0.001576, 0.001558, 0.001573, 0.001613, 0.001730, 0.001748, 0.001795, 0.001610, 0.001598 | 0.001558 | 0.001610 | 0.001795 | 6.923e-09 |
| dir_walk | 1024 | c0 | 0.001573, 0.002071, 0.001641, 0.001609, 0.001593, 0.001571, 0.001581, 0.001549, 0.001551 | 0.001549 | 0.001581 | 0.002071 | 2.420e-08 |
| dir_walk | 1024 | c2 | 0.001700, 0.001707, 0.001593, 0.001552, 0.001556, 0.001557, 0.001540, 0.001542, 0.001549 | 0.001540 | 0.001556 | 0.001707 | 3.994e-09 |
| dir_walk | 1024 | rust | 0.001836, 0.001746, 0.001728, 0.001745, 0.001739, 0.001725, 0.001716, 0.001722, 0.001726 | 0.001716 | 0.001728 | 0.001836 | 1.187e-09 |
| dir_walk | 4096 | talma | 0.003260, 0.003189, 0.003204, 0.003244, 0.003225, 0.003645, 0.003540, 0.003239, 0.004132 | 0.003189 | 0.003244 | 0.004132 | 8.869e-08 |
| dir_walk | 4096 | talma-parent | 0.003717, 0.003217, 0.003240, 0.003233, 0.003192, 0.003189, 0.003512, 0.003232, 0.003201 | 0.003189 | 0.003232 | 0.003717 | 3.023e-08 |
| dir_walk | 4096 | c0 | 0.003468, 0.003225, 0.003272, 0.003239, 0.003212, 0.003442, 0.003218, 0.003975, 0.003362 | 0.003212 | 0.003272 | 0.003975 | 5.289e-08 |
| dir_walk | 4096 | c2 | 0.003183, 0.003151, 0.003150, 0.003167, 0.003174, 0.003151, 0.003160, 0.003683, 0.003208 | 0.003150 | 0.003167 | 0.003683 | 2.651e-08 |
| dir_walk | 4096 | rust | 0.003634, 0.004089, 0.003668, 0.003655, 0.003794, 0.003779, 0.003645, 0.003659, 0.003637 | 0.003634 | 0.003659 | 0.004089 | 1.944e-08 |
| dir_walk | 16384 | talma | 0.010071, 0.009851, 0.011798, 0.010001, 0.009864, 0.009877, 0.013041, 0.012093, 0.009859 | 0.009851 | 0.010001 | 0.013041 | 1.368e-06 |
| dir_walk | 16384 | talma-parent | 0.010013, 0.010052, 0.009895, 0.009836, 0.009857, 0.009902, 0.009944, 0.009912, 0.010190 | 0.009836 | 0.009912 | 0.010190 | 1.113e-08 |
| dir_walk | 16384 | c0 | 0.010811, 0.009760, 0.009895, 0.009879, 0.009812, 0.009702, 0.009682, 0.014496, 0.012127 | 0.009682 | 0.009879 | 0.014496 | 2.387e-06 |
| dir_walk | 16384 | c2 | 0.018930, 0.015687, 0.011738, 0.010007, 0.009910, 0.009725, 0.013359, 0.011868, 0.009673 | 0.009673 | 0.011738 | 0.018930 | 9.061e-06 |
| dir_walk | 16384 | rust | 0.011505, 0.011339, 0.011823, 0.011301, 0.011412, 0.011236, 0.011249, 0.011435, 0.011325 | 0.011236 | 0.011339 | 0.011823 | 2.890e-08 |
| json_filter | 100000 | talma | 0.004307, 0.004050, 0.003907, 0.003906, 0.003902, 0.003894, 0.003933, 0.003878, 0.004104 | 0.003878 | 0.003907 | 0.004307 | 1.819e-08 |
| json_filter | 100000 | talma-parent | 0.004186, 0.003947, 0.003910, 0.003880, 0.003897, 0.004149, 0.003979, 0.003882, 0.003878 | 0.003878 | 0.003910 | 0.004186 | 1.250e-08 |
| json_filter | 100000 | c0 | 0.016288, 0.016030, 0.016023, 0.016024, 0.016096, 0.015967, 0.016066, 0.016020, 0.015953 | 0.015953 | 0.016024 | 0.016288 | 8.665e-09 |
| json_filter | 100000 | c2 | 0.005071, 0.005064, 0.005202, 0.005082, 0.005247, 0.005177, 0.005042, 0.005377, 0.005067 | 0.005042 | 0.005082 | 0.005377 | 1.124e-08 |
| json_filter | 100000 | rust | 0.003944, 0.003609, 0.003520, 0.003473, 0.003476, 0.003661, 0.003768, 0.003509, 0.003475 | 0.003473 | 0.003520 | 0.003944 | 2.356e-08 |
| json_filter | 400000 | talma | 0.013543, 0.013233, 0.013228, 0.012997, 0.013674, 0.013559, 0.013178, 0.012970, 0.013360 | 0.012970 | 0.013233 | 0.013674 | 5.496e-08 |
| json_filter | 400000 | talma-parent | 0.013368, 0.013997, 0.013698, 0.012960, 0.013314, 0.013261, 0.013007, 0.013269, 0.013515 | 0.012960 | 0.013314 | 0.013997 | 9.405e-08 |
| json_filter | 400000 | c0 | 0.061579, 0.062075, 0.061002, 0.062469, 0.061981, 0.060851, 0.062462, 0.060941, 0.061594 | 0.060851 | 0.061594 | 0.062469 | 3.543e-07 |
| json_filter | 400000 | c2 | 0.018666, 0.019067, 0.018806, 0.018721, 0.018678, 0.018106, 0.017979, 0.018146, 0.018249 | 0.017979 | 0.018666 | 0.019067 | 1.264e-07 |
| json_filter | 400000 | rust | 0.011237, 0.011446, 0.011328, 0.011362, 0.011556, 0.011804, 0.011606, 0.011316, 0.011200 | 0.011200 | 0.011362 | 0.011804 | 3.390e-08 |
| json_filter | 1600000 | talma | 0.051018, 0.051941, 0.050655, 0.051650, 0.051119, 0.051767, 0.051129, 0.050848, 0.052869 | 0.050655 | 0.051129 | 0.052869 | 4.209e-07 |
| json_filter | 1600000 | talma-parent | 0.050755, 0.051187, 0.050627, 0.052242, 0.050704, 0.051246, 0.050910, 0.051771, 0.050829 | 0.050627 | 0.050910 | 0.052242 | 2.641e-07 |
| json_filter | 1600000 | c0 | 0.243270, 0.243497, 0.242459, 0.244842, 0.245078, 0.245846, 0.244161, 0.243490, 0.243034 | 0.242459 | 0.243497 | 0.245846 | 1.072e-06 |
| json_filter | 1600000 | c2 | 0.070628, 0.070563, 0.072203, 0.070927, 0.072134, 0.072173, 0.070604, 0.072272, 0.071225 | 0.070563 | 0.071225 | 0.072272 | 5.249e-07 |
| json_filter | 1600000 | rust | 0.043521, 0.045146, 0.044608, 0.044829, 0.044696, 0.044587, 0.044530, 0.045142, 0.044632 | 0.043521 | 0.044632 | 0.045146 | 2.016e-07 |
| expr_interp | 500000 | talma | 0.005879, 0.006558, 0.006273, 0.005875, 0.005962, 0.006220, 0.006682, 0.005926, 0.006167 | 0.005875 | 0.006167 | 0.006682 | 7.781e-08 |
| expr_interp | 500000 | talma-parent | 0.006080, 0.006774, 0.006573, 0.005859, 0.006029, 0.005865, 0.005868, 0.005945, 0.006080 | 0.005859 | 0.006029 | 0.006774 | 9.685e-08 |
| expr_interp | 500000 | c0 | 0.011256, 0.011089, 0.011204, 0.011903, 0.011447, 0.012058, 0.011925, 0.011962, 0.011102 | 0.011089 | 0.011447 | 0.012058 | 1.470e-07 |
| expr_interp | 500000 | c2 | 0.006004, 0.006010, 0.006826, 0.005934, 0.006440, 0.006315, 0.005913, 0.006013, 0.006288 | 0.005913 | 0.006013 | 0.006826 | 8.141e-08 |
| expr_interp | 500000 | rust | 0.006268, 0.007321, 0.006885, 0.007285, 0.005959, 0.005940, 0.005977, 0.006755, 0.006159 | 0.005940 | 0.006268 | 0.007321 | 2.837e-07 |
| expr_interp | 2000000 | talma | 0.022221, 0.022021, 0.021906, 0.023065, 0.022789, 0.022790, 0.023199, 0.021265, 0.021441 | 0.021265 | 0.022221 | 0.023199 | 4.357e-07 |
| expr_interp | 2000000 | talma-parent | 0.023558, 0.023070, 0.022736, 0.022641, 0.022931, 0.021375, 0.022319, 0.021897, 0.021414 | 0.021375 | 0.022641 | 0.023558 | 5.014e-07 |
| expr_interp | 2000000 | c0 | 0.042368, 0.042255, 0.042728, 0.042188, 0.042431, 0.042234, 0.042816, 0.043060, 0.043500 | 0.042188 | 0.042431 | 0.043500 | 1.762e-07 |
| expr_interp | 2000000 | c2 | 0.023214, 0.022338, 0.023311, 0.022861, 0.022639, 0.022326, 0.023100, 0.022944, 0.023407 | 0.022326 | 0.022944 | 0.023407 | 1.424e-07 |
| expr_interp | 2000000 | rust | 0.022708, 0.023464, 0.024025, 0.026364, 0.024768, 0.023134, 0.023669, 0.023835, 0.022394 | 0.022394 | 0.023669 | 0.026364 | 1.256e-06 |
| expr_interp | 8000000 | talma | 0.089695, 0.086617, 0.087635, 0.089225, 0.087033, 0.087539, 0.087578, 0.087466, 0.087894 | 0.086617 | 0.087578 | 0.089695 | 8.721e-07 |
| expr_interp | 8000000 | talma-parent | 0.089126, 0.086293, 0.087697, 0.086966, 0.088723, 0.087633, 0.086699, 0.088817, 0.088031 | 0.086293 | 0.087697 | 0.089126 | 8.789e-07 |
| expr_interp | 8000000 | c0 | 0.167734, 0.166826, 0.166491, 0.167798, 0.167696, 0.168357, 0.168355, 0.167744, 0.167366 | 0.166491 | 0.167734 | 0.168357 | 3.460e-07 |
| expr_interp | 8000000 | c2 | 0.090612, 0.091483, 0.089391, 0.093112, 0.091724, 0.089927, 0.093142, 0.090390, 0.091007 | 0.089391 | 0.091007 | 0.093142 | 1.524e-06 |
| expr_interp | 8000000 | rust | 0.091426, 0.092940, 0.092888, 0.091839, 0.090610, 0.091845, 0.092732, 0.092158, 0.090896 | 0.090610 | 0.091845 | 0.092940 | 6.349e-07 |
| sort_map | 200000 | talma | 0.008983, 0.008523, 0.008849, 0.009508, 0.008461, 0.008157, 0.008111, 0.008556, 0.008713 | 0.008111 | 0.008556 | 0.009508 | 1.650e-07 |
| sort_map | 200000 | talma-parent | 0.008551, 0.008539, 0.008078, 0.007799, 0.008339, 0.008683, 0.008064, 0.009353, 0.009281 | 0.007799 | 0.008539 | 0.009353 | 2.508e-07 |
| sort_map | 200000 | c0 | 0.020703, 0.020634, 0.019897, 0.020462, 0.020942, 0.020860, 0.020335, 0.019952, 0.020502 | 0.019897 | 0.020502 | 0.020942 | 1.191e-07 |
| sort_map | 200000 | c2 | 0.013692, 0.013338, 0.013433, 0.013689, 0.013512, 0.013669, 0.013543, 0.013393, 0.012766 | 0.012766 | 0.013512 | 0.013692 | 7.334e-08 |
| sort_map | 200000 | rust | 0.007163, 0.007241, 0.007477, 0.007433, 0.007245, 0.007177, 0.007312, 0.007290, 0.007650 | 0.007163 | 0.007290 | 0.007650 | 2.255e-08 |
| sort_map | 800000 | talma | 0.036286, 0.041222, 0.040185, 0.041256, 0.036550, 0.036327, 0.040006, 0.040483, 0.039488 | 0.036286 | 0.040006 | 0.041256 | 3.925e-06 |
| sort_map | 800000 | talma-parent | 0.037142, 0.039215, 0.035748, 0.038409, 0.039591, 0.035688, 0.035764, 0.039557, 0.041802 | 0.035688 | 0.038409 | 0.041802 | 4.124e-06 |
| sort_map | 800000 | c0 | 0.087808, 0.087668, 0.090907, 0.087878, 0.088139, 0.087934, 0.088254, 0.087851, 0.090834 | 0.087668 | 0.087934 | 0.090907 | 1.518e-06 |
| sort_map | 800000 | c2 | 0.056540, 0.056012, 0.056186, 0.058006, 0.055820, 0.055936, 0.055443, 0.056087, 0.055501 | 0.055443 | 0.056012 | 0.058006 | 5.215e-07 |
| sort_map | 800000 | rust | 0.035388, 0.031264, 0.030888, 0.030979, 0.031069, 0.031429, 0.031334, 0.031208, 0.031305 | 0.030888 | 0.031264 | 0.035388 | 1.773e-06 |
| sort_map | 3200000 | talma | 0.220458, 0.218541, 0.229727, 0.205233, 0.220076, 0.217911, 0.226207, 0.224999, 0.217909 | 0.205233 | 0.220076 | 0.229727 | 4.302e-05 |
| sort_map | 3200000 | talma-parent | 0.219106, 0.217488, 0.224036, 0.213086, 0.211815, 0.215496, 0.221964, 0.206894, 0.211471 | 0.206894 | 0.215496 | 0.224036 | 2.677e-05 |
| sort_map | 3200000 | c0 | 0.421136, 0.446056, 0.432383, 0.424333, 0.423547, 0.422600, 0.433780, 0.424799, 0.419540 | 0.419540 | 0.424333 | 0.446056 | 6.315e-05 |
| sort_map | 3200000 | c2 | 0.266916, 0.272223, 0.264111, 0.272170, 0.275621, 0.276304, 0.275090, 0.277078, 0.283048 | 0.264111 | 0.275090 | 0.283048 | 2.818e-05 |
| sort_map | 3200000 | rust | 0.174009, 0.184144, 0.178279, 0.186232, 0.177683, 0.180045, 0.222568, 0.187223, 0.208390 | 0.174009 | 0.184144 | 0.222568 | 2.316e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007061 | 0.007108 | 0.000047 | +0.67% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025336 | 0.024880 | -0.000456 | -1.80% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.097719 | 0.097869 | 0.000150 | +0.15% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001610 | 0.001635 | 0.000025 | +1.55% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003232 | 0.003244 | 0.000012 | +0.37% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009912 | 0.010001 | 0.000089 | +0.90% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003910 | 0.003907 | -0.000003 | -0.08% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013314 | 0.013233 | -0.000081 | -0.61% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.050910 | 0.051129 | 0.000219 | +0.43% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006029 | 0.006167 | 0.000138 | +2.29% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022641 | 0.022221 | -0.000420 | -1.86% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087697 | 0.087578 | -0.000119 | -0.14% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008539 | 0.008556 | 0.000017 | +0.20% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038409 | 0.040006 | 0.001597 | +4.16% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.215496 | 0.220076 | 0.004580 | +2.13% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.50x; 64000000->256000000: 3.93x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.98x; 4096->16384: 3.08x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.39x; 400000->1600000: 3.86x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.60x; 2000000->8000000: 3.94x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.68x; 800000->3200000: 5.50x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251504 | 251504 | 251740 | 251752 | 252368 |
| dir_walk | 16384 | 19184 | 19184 | 18928 | 19184 | 19184 |
| json_filter | 1600000 | 107300 | 107292 | 107780 | 107552 | 107796 |
| expr_interp | 8000000 | 501504 | 501440 | 501924 | 501760 | 501996 |
| sort_map | 3200000 | 26448 | 26508 | 27008 | 26992 | 27364 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Coverage and no-trigger decisions

| tool-shaped workload | coverage decision |
|---|---|
| Byte or word count over a buffer | Covered by existing `benchmarks/strings/wc_bytes/` (`wc.talma`, `wc.talma` String path `wc_str.talma`); no duplicate created. |
| String building and formatting | Covered by existing `benchmarks/strings/build_fmt/` (baseline and s4) and `benchmarks/strings/format_ops/`; `str_ops/`, `json_escape_ops/`, and `utf8_ops/` provide existing string coverage. No duplicate created. |
| Literal search over a large buffer | New `benchmarks/workloads/literal_search/`. |
| Directory walk with size sum | New `benchmarks/workloads/dir_walk/`. |
| JSON parse and filter | New `benchmarks/workloads/json_filter/`; `benchmarks/strings/json_escape_ops/` covers escape parsing/joining and is not duplicated. |
| Expression interpreter loop | New `benchmarks/workloads/expr_interp/`. |
| Sort and map churn | Covered by `benchmarks/workloads/sort_map/` with deterministic raw-array input. |

The current corpus contains the five workloads in `benchmarks/workloads/`; earlier measurements are available in git history.

No phase-2 tool (`bdu`, `bfd`, `bjq`, `bgrep`) is implemented. These are pre-tool candidate benchmark workloads under the named-tool-need rule, not phase-2 comparison results and not claims of completed tools.

The corpus, protocol, runner, and five workload source directories are the current benchmark record inputs. No finding closure is asserted by this runner.

## Instrument limits

- Timing includes process start and cannot separate generation, parsing, scanning, or transformation phases, nor user from system time.
- The empty-process floor is an empty C process under the same timing instrument; smallest rows can be floor-influenced.
- Peak RSS includes loader/runtime and has no phase attribution.
- `dir_walk` is filesystem and page-cache sensitive. Timed runs are warm after the warm-up, and include raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) and `statPathInto` calls. The current `benchmarks/workloads/dir_walk/dir_walk.talma` source uses `statPathInto` with a 32-byte caller buffer; the historical `F008`/`F029` observation recorded one 48-byte `Stat` cell per `statPath` call, and this workload does not close `F008` or `F029`.
- `perf` and Valgrind are not used for the baseline timing claim in this record; the measurement uses `python3 time.perf_counter` and `os.fork`/`os.wait4` `ru_maxrss` only.
- The JSON, bytecode, and buffer generators run in the measured process and are linear in the input size; the measurement includes generation time.
- `sort_map` at 3200000 elements shows Talma trial variance 4.302e-05 in this session; the T-W5 `semi-met` label rests on trailing the rewritten Rust median 0.184144 s (the previous `c1d5ae1` Talma median 0.195279 s against that Rust median is 1.06x), not on the within-session T/C-O2 ordering or Talma median.
- `dir_walk` at 16384 files shows C-O2 trial variance 9.061e-06 in this session; T-W2 `beat both` follows the recorded medians, while the previous `c1d5ae1` C-O2 median 0.009616 s was below the current Talma median 0.010001 s.
- Single-host, single-session, one warm-up and N=9 timed runs; ratios use medians and are rounded to two decimals.

## Non-claims

- No timing threshold or pass/fail timing rule is asserted in this record, the runner, or CI.
- No performance claim is made beyond the recorded measurements and their conditions.
- No phase-2 tool, general JSON library, or new language/library feature is implemented or claimed.
- No finding closure is claimed by the workload benchmark.
- This is a pre-tool candidate corpus under the named-tool-need rule, not a phase-2 tool comparison result.
<!-- endbenchmark-section:workloads -->

## Goal outcomes

| target | outcome | workload and largest size | Talma median (s) | T/C-O2 | T/Rust |
|---|---|---|---:|---:|---:|
| T-W1 | not met | literal_search, 256000000 buffer bytes | 0.097869 | 1.02x | 1.36x |
| T-W2 | beat both | dir_walk, 16384 generated files | 0.010001 | 0.85x | 0.88x |
| T-W3 | semi-met | json_filter, 1600000 JSON records | 0.051129 | 0.72x | 1.15x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.087578 | 0.96x | 0.95x |
| T-W5 | semi-met | sort_map, 3200000 i64 elements | 0.220076 | 0.80x | 1.20x |

## Measurement provenance and instrument limits

The reset parent is named by `TIERS.md` and materialized from git. The preserved
pre-reset working tree is available at `pre-cleanup`. Label and fixture tables
in the pull-request evidence are historical acceptance records; earlier
working-tree snapshots are not gate inputs.
Timing includes process start and cannot separate generation,
parsing, scanning, transformation, user time, or system time. Peak RSS includes
the loader and runtime and has no phase attribution. The interposer cannot
attribute allocation sites, detect overreads, or establish leak cleanliness.
Directory-walk measurements are filesystem and page-cache sensitive. The JSON,
bytecode, and buffer generators are included in workload timing. No performance,
memory-safety, bounded-memory, ownership, or reusable-process cleanup claim is
made beyond the recorded measurements and their limits.

## Dirraw optimization evidence

This tier optimizes `stdlib/lib/std/dirraw.talma` for the `dir_walk` workload
source that calls `dirOpenRaw`, `dirNextIntoRaw`, and `dirCloseRaw`. The parent
is `tier/dir-raw-iter` at commit
`3cf3d4db97b68256a3b8cfca5becf68e4865ad9e`. Native u32 loads and stores in
`dirraw.talma` assume the supported little-endian targets
`linux-glibc-x86_64` and `linux-glibc-aarch64`, matching `std/stat.talma`.

### Deterministic Callgrind preflight

Parent and child `dir_walk` binaries were built under `/tmp` from the
materialized `tier/dir-raw-iter` tree and the working tree, using each side's
seed, stdlib root, workload source, and byte-identical assembler source. Both
seeds are 1594736 bytes with sha256
`39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`. The
parent inputs were `/tmp/dirraw-fast-parent/parent/current/frozen.clif`,
`/tmp/dirraw-fast-parent/parent/stdlib/lib`,
`/tmp/dirraw-fast-parent/parent/benchmarks/workloads/dir_walk/dir_walk.talma`,
and
`/tmp/dirraw-fast-parent/parent/assembler/target/release/talma_assembler`.
The child inputs were `current/frozen.clif`, `stdlib/lib`,
`benchmarks/workloads/dir_walk/dir_walk.talma`, and
`assembler/target/release/talma_assembler`.

Each side was built with the same commands, substituting the side's seed,
stdlib root, workload source, and assembler:

```sh
<assembler> <seed> <side>_compiler.o
cc -o <side>_compiler <side>_compiler.o
<side>_compiler -I <stdlib-root> <workload-source> > <side>_dir_walk.clif
<assembler> <side>_dir_walk.clif <side>_dir_walk.o
cc -o <side>_dir_walk <side>_dir_walk.o
```

Compiles used `RLIMIT_AS=4000000000` and a 60 s wall cap. Deterministic trees
at 1024, 4096, and 16384 files were generated at
`/tmp/dirraw-fast-preflight/tree_1024`,
`/tmp/dirraw-fast-preflight/tree_4096`, and
`/tmp/dirraw-fast-preflight/tree_16384` with the `benchmarks/workloads/run.sh`
layout outside timing. For each size and side, the binary was copied alone to
the normalized pathname `/tmp/dirraw-fast-work/norm/dir_walk`, then run from
`/home/hakim/Projects/talma-public` with the same environment, tree path, and
caps for both sides, twice per side and size:

```sh
valgrind --tool=callgrind --callgrind-out-file=<path> --quiet \
  /tmp/dirraw-fast-work/norm/dir_walk /tmp/dirraw-fast-preflight/tree_<size>
callgrind_annotate --threshold=100 <path>
```

Callgrind runs used `RLIMIT_AS=32000000000`, a 120 s wall cap per run, and no
CPU cap. Totals are the `PROGRAM TOTALS` row from the threshold-100
annotation.

| size | parent total Ir | child total Ir | delta Ir | relative | parent runs 1/2 | child runs 1/2 | output sha256 |
|---:|---:|---:|---:|---:|---|---|---|
| 1024 | 831504 | 812075 | -19429 | -2.3366% | 831504/831504 | 812075/812075 | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| 4096 | 2665559 | 2615482 | -50077 | -1.8787% | 2665559/2665559 | 2615482/2615482 | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| 16384 | 10001716 | 9830823 | -170893 | -1.7086% | 10001716/10001716 | 9830823/9830823 | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |

The failed unoptimized raw attempt at 16384 recorded parent total 10001658 Ir
and child total 11232927 Ir, delta +1231269 Ir, relative +12.31%, and output
sha256 `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c`.
The preflight child total 9830823 Ir at 16384 is below both that recorded parent
total and the preflight parent total 10001716 Ir. The preflight parent total
differs by 58 Ir from the failed attempt because the normalized tree paths
were different.

The failed unoptimized child function breakdown at 16384 was
`dirRawNextGo` 1795971 Ir, `dirRawCopyName` 1116252 Ir,
`dirNextIntoRaw` 496290 Ir, and remaining helpers 40216 Ir. The optimized child
function breakdown at 16384 is:

| function | Ir |
|---|---:|
| `dirNextIntoRaw` | 1504733 |
| libc `__memchr_avx2` | 1678546 |
| libc `__memcpy_avx_unaligned_erms` | 823380 |
| `dirOpenRaw` | 2680 |
| `dirRawFindFree` | 2087 |
| `dirRawRefill` | 1904 |
| `dirRawSlotBase` | 1112 |
| `dirCloseRaw` | 920 |
| `dirRawPrime` | 920 |
| `dirRawCopyPath` | 680 |
| `dirRawHasNul` | 560 |

Instrument limits: guest `Ir` includes process startup, Valgrind changes the
execution environment, and the count is not a wall-time, cache, or RSS
measurement.

### Allocation evidence

The temporary interposer was built and run under `/tmp`:

```sh
cc -shared -fPIC -o /tmp/dirraw-fast-work/mfl.so /tmp/dirraw-fast-work/mfl.c -ldl
LD_PRELOAD=/tmp/dirraw-fast-work/mfl.so <parent-or-child-binary> \
  /tmp/dirraw-fast-preflight/tree_<size>
```

Each side and size was run twice under `RLIMIT_AS=32000000000`,
`RLIMIT_CPU=60`, and a 60 s wall timeout. The two passes per side and size
returned identical counts and identical stdout hashes. Counts are
malloc/free/live/requested bytes.

| size | parent malloc/free/live/requested | child malloc/free/live/requested | two passes | output sha256 |
|---:|---|---|---|---|
| 1024 | 45/45/0/1386820 | 5/5/0/74180 | identical | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| 4096 | 45/45/0/1386820 | 5/5/0/74180 | identical | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| 16384 | 45/45/0/1386820 | 5/5/0/74180 | identical | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |

Instrument limits: the interposer sees libc `malloc`/`free` and requested
bytes only. It cannot attribute allocation sites, see non-libc storage,
overreads, or reference-count imbalance. Counts include process startup and
workload buffers.

The current quiet-host workload session is recorded in the marked `## Workloads` section above.

<!-- benchmark-section:maintenance -->
## Maintenance

## Conditions

| item | value |
|---|---|
| tier | cranelift-0.138.2 |
| parent | json-filter-profile |
| outcome | maintenance; no performance claim; measured effects recorded |
| seed | `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) |
| assembler | `assembler/target/release/talma_assembler` |
| parent assembler | `parent/assembler/target/release/talma_assembler` |
| fixed point | clif_A == clif_B == clif_C == current/frozen.clif; sha256=e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641 |
| output parity | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with cmp before timing |
| wall time | not measured; host limitation stated |
| host limitation | No valid quiet-host session was established; wall time was not measured. Callgrind instrumentation overhead; host scheduling and I/O are outside this record |
| sort_map/sift regression | absent |
| caps | Callgrind `RLIMIT_AS=32000000000` and 120 s wall cap; compiles use 4000000000 bytes and 60 s |
| instrument | `valgrind --tool=callgrind` and `callgrind_annotate --threshold=100` |
| host | hakim-linux |

## Callgrind

Dynamic instruction counts include process startup under Valgrind instrumentation. They are not production wall-time or cycle measurements. Row order does not imply acceptance.

| workload | size | parent total Ir | child total Ir | delta Ir | child/parent | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 256000000 | 4613210811 | 4613210811 | 0 | 1.000000x | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 16384 | 47932004 | 47931990 | -14 | 1.000000x | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 1600000 | 2672369319 | 2672369305 | -14 | 1.000000x | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 8000000 | 2328148008 | 2328147994 | -14 | 1.000000x | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 3200000 | 1259209220 | 1259209230 | 10 | 1.000000x | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |
| sort_map | 800000 | 287715356 | 287715352 | -4 | 1.000000x | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |

## sort_map sift

The sift rows use the threshold-100 function annotation. The regression state is derived only from these two recorded measurements; it is not a performance threshold.

| size | parent sift Ir | child sift Ir | delta sift Ir |
|---:|---:|---:|---:|
| 800000 | 255167164 | 255167164 | 0 |
| 3200000 | 1129460938 | 1129460938 | 0 |
<!-- endbenchmark-section:maintenance -->
