# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1733982 bytes, sha256 `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.232287 s (min 0.231205 s, max 0.259345 s, population variance 7.165e-05), peak RSS 144088 KiB, interposer malloc/free/live/requested bytes 3198690/38454/3160236/113488288. Scaling medians: single-file single M=250=0.006079 s, single M=500=0.013771 s, single M=1000=0.036797 s; modules modules K=10 per=25=0.005198 s, modules K=20 per=25=0.011356 s, modules K=40 per=25=0.026123 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.232287 |
| self-compile peak RSS (KiB) | 144088 |
| self-compile malloc count | 3198690 |
| self-compile free count | 38454 |
| self-compile live count | 3160236 |
| self-compile requested bytes | 113488288 |
| single M=250 median (s) | 0.006079 |
| single M=500 median (s) | 0.013771 |
| single M=1000 median (s) | 0.036797 |
| modules K=10 per=25 median (s) | 0.005198 |
| modules K=20 per=25 median (s) | 0.011356 |
| modules K=40 per=25 median (s) | 0.026123 |
| seed | `current/frozen.clif` (1733982 bytes, sha256 `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8`) |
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
| seed size | 1733982 bytes |
| seed sha256 | `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.67 2.06 1.24 1/4656 1004 |
| cpu frequency | 5460.320 MHz |
| empty-process floor | 0.000901 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/h2-parser-1798622163-68/parent/current/frozen.clif` |
| parent source | /tmp/h2-parser-1798622163-68/parent/current/src/compiler.talma |
| parent lib | /tmp/h2-parser-1798622163-68/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-5apxszxs/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3986332228 | 3986530251 | 198023 | +0.0050% | `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8` | `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8` |
| single M=250 | 86548141 | 86548251 | 110 | +0.0001% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 244008746 | 244008856 | 110 | +0.0000% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 797103997 | 797104107 | 110 | +0.0000% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 79967644 | 79967853 | 209 | +0.0003% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 183591334 | 183591653 | 319 | +0.0002% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 526786369 | 526786908 | 539 | +0.0001% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.231205 | 0.232287 | 0.259345 | 7.165e-05 | 1733982 | `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 144088 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3198690 free=38454 live=3160236 requested_bytes=113488288`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 144088 |
| malloc count | 3198690 |
| free count | 38454 |
| live count | 3160236 |
| requested bytes | 113488288 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.005491 | 0.006079 | 0.006553 | 1.696e-07 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.012899 | 0.013771 | 0.015402 | 6.236e-07 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.27x |
| single M=1000 | 1000 | 0.033863 | 0.036797 | 0.068265 | 1.333e-04 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.67x |

Step median ratios: single M=250->single M=500: 2.27x; single M=500->single M=1000: 2.67x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004853 | 0.005198 | 0.006417 | 1.948e-07 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010831 | 0.011356 | 0.011585 | 3.880e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.18x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024781 | 0.026123 | 0.028866 | 1.322e-06 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.30x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.18x; modules K=20 per=25->modules K=40 per=25: 2.30x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1733982 bytes, sha256 `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8`).
Controlled-input self-compile: parent compiler built from `/tmp/h2-parser-1798622163-68/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000942, 0.000923, 0.000930, 0.000909, 0.000920, 0.000901, 0.000912, 0.000908, 0.000902 | 0.000901 | 0.000912 | 0.000942 | 1.651e-10 |
| self-compile | child | 0.232591, 0.232174, 0.232287, 0.231995, 0.231205, 0.234882, 0.233406, 0.232191, 0.259345 | 0.231205 | 0.232287 | 0.259345 | 7.165e-05 |
| self-compile | parent | 0.333911, 0.280664, 0.267480, 0.279264, 0.298243, 0.297885, 0.260785, 0.250444, 0.227644 | 0.227644 | 0.279264 | 0.333911 | 8.487e-04 |
| controlled-input self-compile | child | 0.232591, 0.232174, 0.232287, 0.231995, 0.231205, 0.234882, 0.233406, 0.232191, 0.259345 | 0.231205 | 0.232287 | 0.259345 | 7.165e-05 |
| controlled-input self-compile | parent | 0.226424, 0.222893, 0.230051, 0.230269, 0.233467, 0.240822, 0.291431, 0.267309, 0.306378 | 0.222893 | 0.233467 | 0.306378 | 8.478e-04 |
| single M=250 | child | 0.005580, 0.005516, 0.005491, 0.006381, 0.006432, 0.006553, 0.006079, 0.006016, 0.006495 | 0.005491 | 0.006079 | 0.006553 | 1.696e-07 |
| single M=250 | parent | 0.006014, 0.005874, 0.005735, 0.005751, 0.006055, 0.005969, 0.006373, 0.006885, 0.008772 | 0.005735 | 0.006014 | 0.008772 | 8.281e-07 |
| single M=500 | child | 0.013122, 0.014633, 0.015402, 0.013836, 0.013771, 0.013351, 0.013167, 0.012899, 0.014509 | 0.012899 | 0.013771 | 0.015402 | 6.236e-07 |
| single M=500 | parent | 0.013669, 0.013304, 0.012622, 0.013474, 0.013972, 0.013534, 0.016964, 0.012332, 0.013285 | 0.012332 | 0.013474 | 0.016964 | 1.574e-06 |
| single M=1000 | child | 0.068265, 0.058444, 0.036066, 0.035428, 0.034636, 0.033863, 0.038145, 0.036797, 0.041118 | 0.033863 | 0.036797 | 0.068265 | 1.333e-04 |
| single M=1000 | parent | 0.039849, 0.035877, 0.034122, 0.035059, 0.044695, 0.040695, 0.035060, 0.033726, 0.034210 | 0.033726 | 0.035060 | 0.044695 | 1.295e-05 |
| modules K=10 per=25 | child | 0.005074, 0.004992, 0.005101, 0.004853, 0.005198, 0.006417, 0.005374, 0.005600, 0.005474 | 0.004853 | 0.005198 | 0.006417 | 1.948e-07 |
| modules K=10 per=25 | parent | 0.004980, 0.005534, 0.004853, 0.005070, 0.005294, 0.005236, 0.005282, 0.005125, 0.005579 | 0.004853 | 0.005236 | 0.005579 | 5.120e-08 |
| modules K=20 per=25 | child | 0.011326, 0.011261, 0.010831, 0.011585, 0.011380, 0.011213, 0.011458, 0.011366, 0.011356 | 0.010831 | 0.011356 | 0.011585 | 3.880e-08 |
| modules K=20 per=25 | parent | 0.011456, 0.011271, 0.012934, 0.012669, 0.012319, 0.011475, 0.011014, 0.012531, 0.012291 | 0.011014 | 0.012291 | 0.012934 | 4.293e-07 |
| modules K=40 per=25 | child | 0.028866, 0.026297, 0.026805, 0.026123, 0.026220, 0.025566, 0.025525, 0.024940, 0.024781 | 0.024781 | 0.026123 | 0.028866 | 1.322e-06 |
| modules K=40 per=25 | parent | 0.026237, 0.025934, 0.025267, 0.026261, 0.025437, 0.025258, 0.025596, 0.024780, 0.024796 | 0.024780 | 0.025437 | 0.026261 | 2.722e-07 |

## Parent-versus-child delta

Parent seed `/tmp/h2-parser-1798622163-68/parent/current/frozen.clif` (1700235 bytes, sha256 `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d`), parent source `/tmp/h2-parser-1798622163-68/parent/current/src/compiler.talma`, parent lib `/tmp/h2-parser-1798622163-68/parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.279264 | 0.232287 | -0.046977 | -16.82% |
| controlled-input self-compile median wall time (s) | 0.233467 | 0.232287 | -0.001180 | -0.51% |
| self-compile peak RSS (KiB) | 142220 | 144088 | 1868 | +1.31% |
| own-source compiler source bytes | 850359 | 865857 | 15498 | +1.82% |
| own-source CLIF bytes | 1700235 | 1733982 | 33747 | +1.98% |
| compiler .text bytes | 359103 | 367399 | 8296 | +2.31% |
| self-compile malloc | 3135619 | 3198690 | 63071 | +2.01% |
| self-compile free | 38114 | 38454 | 340 | +0.89% |
| self-compile live | 3097505 | 3160236 | 62731 | +2.03% |
| self-compile requested_bytes | 110955200 | 113488288 | 2533088 | +2.28% |
| single M=250 median (s) | 0.006014 | 0.006079 | 0.000065 | +1.08% |
| single M=500 median (s) | 0.013474 | 0.013771 | 0.000297 | +2.20% |
| single M=1000 median (s) | 0.035060 | 0.036797 | 0.001737 | +4.95% |
| modules K=10 per=25 median (s) | 0.005236 | 0.005198 | -0.000038 | -0.73% |
| modules K=20 per=25 median (s) | 0.012291 | 0.011356 | -0.000935 | -7.61% |
| modules K=40 per=25 median (s) | 0.025437 | 0.026123 | 0.000686 | +2.70% |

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
| literal_search | 256000000 (buffer bytes) | 0.097525 | 0.229315 | 0.091740 | 0.071240 | 0.43x | 1.06x | 1.37x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010054 | 0.009805 | 0.009955 | 0.011342 | 1.03x | 1.01x | 0.89x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051001 | 0.243846 | 0.070496 | 0.044152 | 0.21x | 0.72x | 1.16x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.088005 | 0.167076 | 0.091276 | 0.092057 | 0.53x | 0.96x | 0.96x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.274377 | 0.461459 | 0.275529 | 0.185338 | 0.59x | 1.00x | 1.48x | byte-equal (`cmp` exit 0) |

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
| instrument floor | 0.000563 s (empty C process, best of 9) |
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
| 16000000 | 0.006372 | 0.006902 | 0.007561 | 1.235e-07 | 0.014910 | 0.015030 | 0.015561 | 4.511e-08 | 0.006539 | 0.006658 | 0.006941 | 1.763e-08 | 0.005090 | 0.005337 | 0.006104 | 1.042e-07 | 0.46x | 1.04x | 1.29x |
| 64000000 | 0.023599 | 0.024854 | 0.025761 | 5.154e-07 | 0.056585 | 0.057535 | 0.058836 | 5.119e-07 | 0.022943 | 0.025040 | 0.026847 | 1.721e-06 | 0.016892 | 0.017957 | 0.019683 | 6.555e-07 | 0.43x | 0.99x | 1.38x |
| 256000000 | 0.095880 | 0.097525 | 0.099488 | 1.057e-06 | 0.222603 | 0.229315 | 0.231719 | 1.420e-05 | 0.090411 | 0.091740 | 0.096352 | 2.747e-06 | 0.068851 | 0.071240 | 0.077048 | 1.034e-05 | 0.43x | 1.06x | 1.37x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001532 | 0.001562 | 0.001917 | 1.939e-08 | 0.001410 | 0.001530 | 0.001684 | 4.243e-09 | 0.001433 | 0.001538 | 0.001716 | 5.810e-09 | 0.001719 | 0.001734 | 0.001753 | 1.231e-10 | 1.02x | 1.02x | 0.90x |
| 4096 | 0.003171 | 0.003250 | 0.004302 | 1.125e-07 | 0.003079 | 0.003224 | 0.003382 | 9.350e-09 | 0.003177 | 0.003219 | 0.003425 | 7.072e-09 | 0.003610 | 0.003659 | 0.003730 | 1.051e-09 | 1.01x | 1.01x | 0.89x |
| 16384 | 0.009860 | 0.010054 | 0.012823 | 9.809e-07 | 0.009691 | 0.009805 | 0.010027 | 1.332e-08 | 0.009619 | 0.009955 | 0.011358 | 2.596e-07 | 0.011036 | 0.011342 | 0.011514 | 2.490e-08 | 1.03x | 1.01x | 0.89x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003832 | 0.004035 | 0.004330 | 3.542e-08 | 0.015564 | 0.015961 | 0.016105 | 3.150e-08 | 0.005052 | 0.005104 | 0.005228 | 5.414e-09 | 0.003374 | 0.003459 | 0.003787 | 1.235e-08 | 0.25x | 0.79x | 1.17x |
| 400000 | 0.012786 | 0.013115 | 0.013707 | 9.265e-08 | 0.060572 | 0.061038 | 0.063033 | 6.817e-07 | 0.017850 | 0.018171 | 0.019024 | 1.022e-07 | 0.011190 | 0.011591 | 0.012048 | 5.568e-08 | 0.21x | 0.72x | 1.13x |
| 1600000 | 0.050274 | 0.051001 | 0.051663 | 1.480e-07 | 0.242029 | 0.243846 | 0.246338 | 1.899e-06 | 0.069735 | 0.070496 | 0.071070 | 1.823e-07 | 0.043550 | 0.044152 | 0.045326 | 2.543e-07 | 0.21x | 0.72x | 1.16x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005689 | 0.006004 | 0.006701 | 7.222e-08 | 0.010866 | 0.011355 | 0.012953 | 3.884e-07 | 0.005822 | 0.005900 | 0.006438 | 3.482e-08 | 0.005955 | 0.006203 | 0.006823 | 6.599e-08 | 0.53x | 1.02x | 0.97x |
| 2000000 | 0.021973 | 0.022391 | 0.023174 | 1.856e-07 | 0.042049 | 0.042883 | 0.043901 | 2.638e-07 | 0.021412 | 0.022726 | 0.023339 | 2.884e-07 | 0.022444 | 0.023453 | 0.023987 | 3.882e-07 | 0.52x | 0.99x | 0.95x |
| 8000000 | 0.086840 | 0.088005 | 0.089052 | 4.938e-07 | 0.166054 | 0.167076 | 0.168632 | 4.789e-07 | 0.089688 | 0.091276 | 0.093368 | 1.431e-06 | 0.090828 | 0.092057 | 0.092753 | 3.927e-07 | 0.53x | 0.96x | 0.96x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008189 | 0.008305 | 0.008801 | 3.437e-08 | 0.020155 | 0.020847 | 0.021452 | 1.302e-07 | 0.013173 | 0.013399 | 0.013686 | 2.953e-08 | 0.007196 | 0.007405 | 0.007985 | 6.568e-08 | 0.40x | 0.62x | 1.12x |
| 800000 | 0.035772 | 0.038881 | 0.040827 | 3.681e-06 | 0.087178 | 0.087955 | 0.091168 | 2.038e-06 | 0.056471 | 0.057367 | 0.057738 | 1.804e-07 | 0.031213 | 0.031918 | 0.034612 | 1.448e-06 | 0.44x | 0.68x | 1.22x |
| 3200000 | 0.217272 | 0.274377 | 0.292896 | 8.994e-04 | 0.455531 | 0.461459 | 0.474936 | 2.923e-05 | 0.268653 | 0.275529 | 0.282402 | 2.256e-05 | 0.171862 | 0.185338 | 0.211557 | 1.349e-04 | 0.59x | 1.00x | 1.48x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000621, 0.000591, 0.000596, 0.000563, 0.000618, 0.000863, 0.000583, 0.000572, 0.000579 | 0.000563 | 0.000591 | 0.000863 | 7.674e-09 |
| literal_search | 16000000 | talma | 0.007561, 0.006729, 0.006902, 0.007246, 0.006950, 0.006850, 0.006410, 0.006960, 0.006372 | 0.006372 | 0.006902 | 0.007561 | 1.235e-07 |
| literal_search | 16000000 | talma-parent | 0.006562, 0.006941, 0.006945, 0.006616, 0.006850, 0.006288, 0.006933, 0.006991, 0.006922 | 0.006288 | 0.006922 | 0.006991 | 5.139e-08 |
| literal_search | 16000000 | c0 | 0.014986, 0.015360, 0.015561, 0.015109, 0.015283, 0.014929, 0.015030, 0.014910, 0.014975 | 0.014910 | 0.015030 | 0.015561 | 4.511e-08 |
| literal_search | 16000000 | c2 | 0.006670, 0.006822, 0.006573, 0.006563, 0.006548, 0.006767, 0.006941, 0.006658, 0.006539 | 0.006539 | 0.006658 | 0.006941 | 1.763e-08 |
| literal_search | 16000000 | rust | 0.005100, 0.005090, 0.005402, 0.006104, 0.005337, 0.005274, 0.005090, 0.005774, 0.005416 | 0.005090 | 0.005337 | 0.006104 | 1.042e-07 |
| literal_search | 64000000 | talma | 0.025170, 0.024433, 0.024255, 0.023599, 0.025263, 0.025707, 0.025761, 0.023983, 0.024854 | 0.023599 | 0.024854 | 0.025761 | 5.154e-07 |
| literal_search | 64000000 | talma-parent | 0.025615, 0.025819, 0.023739, 0.024308, 0.024654, 0.023349, 0.024437, 0.026191, 0.024952 | 0.023349 | 0.024654 | 0.026191 | 8.094e-07 |
| literal_search | 64000000 | c0 | 0.057535, 0.057866, 0.056585, 0.058835, 0.058836, 0.057201, 0.057358, 0.057122, 0.057876 | 0.056585 | 0.057535 | 0.058836 | 5.119e-07 |
| literal_search | 64000000 | c2 | 0.023271, 0.022943, 0.025085, 0.025040, 0.025751, 0.023851, 0.025957, 0.026847, 0.023254 | 0.022943 | 0.025040 | 0.026847 | 1.721e-06 |
| literal_search | 64000000 | rust | 0.016892, 0.019683, 0.018621, 0.017078, 0.018459, 0.018472, 0.017797, 0.017957, 0.017598 | 0.016892 | 0.017957 | 0.019683 | 6.555e-07 |
| literal_search | 256000000 | talma | 0.098631, 0.097590, 0.097525, 0.097942, 0.096534, 0.097427, 0.095880, 0.099488, 0.096773 | 0.095880 | 0.097525 | 0.099488 | 1.057e-06 |
| literal_search | 256000000 | talma-parent | 0.098583, 0.098752, 0.098915, 0.096969, 0.098853, 0.099860, 0.097707, 0.097868, 0.098669 | 0.096969 | 0.098669 | 0.099860 | 6.229e-07 |
| literal_search | 256000000 | c0 | 0.231719, 0.223993, 0.222823, 0.229315, 0.230329, 0.230208, 0.222603, 0.231635, 0.223454 | 0.222603 | 0.229315 | 0.231719 | 1.420e-05 |
| literal_search | 256000000 | c2 | 0.090411, 0.091621, 0.096352, 0.090700, 0.092608, 0.091583, 0.093107, 0.091857, 0.091740 | 0.090411 | 0.091740 | 0.096352 | 2.747e-06 |
| literal_search | 256000000 | rust | 0.077048, 0.069444, 0.069999, 0.073807, 0.076707, 0.071240, 0.075612, 0.068851, 0.068906 | 0.068851 | 0.071240 | 0.077048 | 1.034e-05 |
| dir_walk | 1024 | talma | 0.001917, 0.001854, 0.001561, 0.001562, 0.001564, 0.001564, 0.001552, 0.001539, 0.001532 | 0.001532 | 0.001562 | 0.001917 | 1.939e-08 |
| dir_walk | 1024 | talma-parent | 0.001547, 0.001549, 0.001545, 0.002118, 0.001436, 0.001534, 0.001575, 0.001513, 0.001625 | 0.001436 | 0.001547 | 0.002118 | 3.518e-08 |
| dir_walk | 1024 | c0 | 0.001531, 0.001684, 0.001410, 0.001531, 0.001524, 0.001530, 0.001524, 0.001524, 0.001530 | 0.001410 | 0.001530 | 0.001684 | 4.243e-09 |
| dir_walk | 1024 | c2 | 0.001433, 0.001529, 0.001538, 0.001542, 0.001532, 0.001536, 0.001716, 0.001576, 0.001652 | 0.001433 | 0.001538 | 0.001716 | 5.810e-09 |
| dir_walk | 1024 | rust | 0.001739, 0.001720, 0.001738, 0.001734, 0.001753, 0.001747, 0.001724, 0.001719, 0.001730 | 0.001719 | 0.001734 | 0.001753 | 1.231e-10 |
| dir_walk | 4096 | talma | 0.003171, 0.004302, 0.003274, 0.003274, 0.003200, 0.003250, 0.003267, 0.003237, 0.003246 | 0.003171 | 0.003250 | 0.004302 | 1.125e-07 |
| dir_walk | 4096 | talma-parent | 0.003236, 0.003300, 0.003439, 0.003330, 0.003295, 0.003429, 0.003220, 0.003201, 0.003241 | 0.003201 | 0.003295 | 0.003439 | 6.740e-09 |
| dir_walk | 4096 | c0 | 0.003079, 0.003341, 0.003224, 0.003191, 0.003382, 0.003091, 0.003191, 0.003235, 0.003291 | 0.003079 | 0.003224 | 0.003382 | 9.350e-09 |
| dir_walk | 4096 | c2 | 0.003225, 0.003177, 0.003181, 0.003226, 0.003217, 0.003182, 0.003219, 0.003373, 0.003425 | 0.003177 | 0.003219 | 0.003425 | 7.072e-09 |
| dir_walk | 4096 | rust | 0.003610, 0.003667, 0.003645, 0.003637, 0.003659, 0.003644, 0.003691, 0.003730, 0.003667 | 0.003610 | 0.003659 | 0.003730 | 1.051e-09 |
| dir_walk | 16384 | talma | 0.012823, 0.010583, 0.010054, 0.011664, 0.011520, 0.009935, 0.010027, 0.009961, 0.009860 | 0.009860 | 0.010054 | 0.012823 | 9.809e-07 |
| dir_walk | 16384 | talma-parent | 0.009769, 0.009915, 0.009902, 0.010109, 0.010184, 0.010533, 0.010387, 0.010094, 0.010088 | 0.009769 | 0.010094 | 0.010533 | 5.105e-08 |
| dir_walk | 16384 | c0 | 0.009770, 0.009805, 0.009816, 0.009966, 0.009695, 0.009722, 0.010027, 0.009926, 0.009691 | 0.009691 | 0.009805 | 0.010027 | 1.332e-08 |
| dir_walk | 16384 | c2 | 0.009723, 0.009687, 0.009619, 0.009969, 0.009981, 0.009955, 0.010171, 0.009625, 0.011358 | 0.009619 | 0.009955 | 0.011358 | 2.596e-07 |
| dir_walk | 16384 | rust | 0.011514, 0.011421, 0.011182, 0.011342, 0.011442, 0.011165, 0.011349, 0.011100, 0.011036 | 0.011036 | 0.011342 | 0.011514 | 2.490e-08 |
| json_filter | 100000 | talma | 0.003919, 0.003860, 0.004263, 0.004330, 0.004249, 0.004138, 0.004035, 0.003834, 0.003832 | 0.003832 | 0.004035 | 0.004330 | 3.542e-08 |
| json_filter | 100000 | talma-parent | 0.004040, 0.004046, 0.003938, 0.003821, 0.003845, 0.003839, 0.003822, 0.003837, 0.003833 | 0.003821 | 0.003839 | 0.004046 | 7.688e-09 |
| json_filter | 100000 | c0 | 0.016105, 0.015997, 0.015961, 0.015961, 0.015917, 0.015564, 0.016019, 0.015599, 0.015982 | 0.015564 | 0.015961 | 0.016105 | 3.150e-08 |
| json_filter | 100000 | c2 | 0.005052, 0.005104, 0.005197, 0.005226, 0.005228, 0.005084, 0.005063, 0.005059, 0.005216 | 0.005052 | 0.005104 | 0.005228 | 5.414e-09 |
| json_filter | 100000 | rust | 0.003442, 0.003468, 0.003471, 0.003459, 0.003465, 0.003435, 0.003787, 0.003374, 0.003443 | 0.003374 | 0.003459 | 0.003787 | 1.235e-08 |
| json_filter | 400000 | talma | 0.013707, 0.012956, 0.012904, 0.012786, 0.013090, 0.013527, 0.013305, 0.013551, 0.013115 | 0.012786 | 0.013115 | 0.013707 | 9.265e-08 |
| json_filter | 400000 | talma-parent | 0.013399, 0.013106, 0.013390, 0.013127, 0.013519, 0.012912, 0.013688, 0.013341, 0.013738 | 0.012912 | 0.013390 | 0.013738 | 6.644e-08 |
| json_filter | 400000 | c0 | 0.063033, 0.060694, 0.060994, 0.061125, 0.062421, 0.060572, 0.060968, 0.061038, 0.062243 | 0.060572 | 0.061038 | 0.063033 | 6.817e-07 |
| json_filter | 400000 | c2 | 0.018131, 0.018436, 0.018171, 0.019024, 0.018421, 0.018045, 0.018072, 0.018345, 0.017850 | 0.017850 | 0.018171 | 0.019024 | 1.022e-07 |
| json_filter | 400000 | rust | 0.011190, 0.012048, 0.011664, 0.011411, 0.011314, 0.011568, 0.011632, 0.011726, 0.011591 | 0.011190 | 0.011591 | 0.012048 | 5.568e-08 |
| json_filter | 1600000 | talma | 0.050982, 0.050658, 0.051367, 0.050798, 0.051121, 0.050274, 0.051001, 0.051244, 0.051663 | 0.050274 | 0.051001 | 0.051663 | 1.480e-07 |
| json_filter | 1600000 | talma-parent | 0.050608, 0.051276, 0.050631, 0.050080, 0.050424, 0.050685, 0.050953, 0.051171, 0.050958 | 0.050080 | 0.050685 | 0.051276 | 1.258e-07 |
| json_filter | 1600000 | c0 | 0.246338, 0.242043, 0.243367, 0.243846, 0.245655, 0.243919, 0.243705, 0.244811, 0.242029 | 0.242029 | 0.243846 | 0.246338 | 1.899e-06 |
| json_filter | 1600000 | c2 | 0.070496, 0.070442, 0.070701, 0.070134, 0.069735, 0.069807, 0.070743, 0.070740, 0.071070 | 0.069735 | 0.070496 | 0.071070 | 1.823e-07 |
| json_filter | 1600000 | rust | 0.043550, 0.044443, 0.044385, 0.044152, 0.045326, 0.044192, 0.043760, 0.043649, 0.044089 | 0.043550 | 0.044152 | 0.045326 | 2.543e-07 |
| expr_interp | 500000 | talma | 0.006008, 0.006004, 0.005977, 0.006176, 0.006701, 0.005689, 0.005895, 0.005843, 0.006114 | 0.005689 | 0.006004 | 0.006701 | 7.222e-08 |
| expr_interp | 500000 | talma-parent | 0.006700, 0.005787, 0.005775, 0.005788, 0.005916, 0.005758, 0.005844, 0.005799, 0.005774 | 0.005758 | 0.005788 | 0.006700 | 8.115e-08 |
| expr_interp | 500000 | c0 | 0.011355, 0.011494, 0.012953, 0.012289, 0.011294, 0.011266, 0.010987, 0.010866, 0.011455 | 0.010866 | 0.011355 | 0.012953 | 3.884e-07 |
| expr_interp | 500000 | c2 | 0.006438, 0.005900, 0.005876, 0.006004, 0.005854, 0.006091, 0.005822, 0.006148, 0.005886 | 0.005822 | 0.005900 | 0.006438 | 3.482e-08 |
| expr_interp | 500000 | rust | 0.006409, 0.005989, 0.006036, 0.006823, 0.006203, 0.006034, 0.005955, 0.006257, 0.006251 | 0.005955 | 0.006203 | 0.006823 | 6.599e-08 |
| expr_interp | 2000000 | talma | 0.022639, 0.023174, 0.022029, 0.023165, 0.021973, 0.022199, 0.022391, 0.022189, 0.022737 | 0.021973 | 0.022391 | 0.023174 | 1.856e-07 |
| expr_interp | 2000000 | talma-parent | 0.022283, 0.022510, 0.022085, 0.022853, 0.023314, 0.022540, 0.021721, 0.023048, 0.023010 | 0.021721 | 0.022540 | 0.023314 | 2.325e-07 |
| expr_interp | 2000000 | c0 | 0.042986, 0.042049, 0.042883, 0.042324, 0.043901, 0.042965, 0.043073, 0.042344, 0.042657 | 0.042049 | 0.042883 | 0.043901 | 2.638e-07 |
| expr_interp | 2000000 | c2 | 0.022670, 0.022221, 0.022726, 0.022971, 0.022910, 0.021412, 0.023131, 0.023339, 0.022649 | 0.021412 | 0.022726 | 0.023339 | 2.884e-07 |
| expr_interp | 2000000 | rust | 0.022444, 0.022587, 0.023987, 0.023972, 0.023720, 0.023453, 0.023684, 0.022450, 0.022746 | 0.022444 | 0.023453 | 0.023987 | 3.882e-07 |
| expr_interp | 8000000 | talma | 0.089052, 0.086840, 0.087216, 0.088005, 0.088291, 0.087616, 0.088595, 0.087004, 0.088033 | 0.086840 | 0.088005 | 0.089052 | 4.938e-07 |
| expr_interp | 8000000 | talma-parent | 0.087584, 0.088027, 0.087625, 0.088620, 0.086612, 0.087133, 0.089820, 0.086935, 0.088541 | 0.086612 | 0.087625 | 0.089820 | 8.868e-07 |
| expr_interp | 8000000 | c0 | 0.166620, 0.167407, 0.167545, 0.166054, 0.166861, 0.167076, 0.166752, 0.167556, 0.168632 | 0.166054 | 0.167076 | 0.168632 | 4.789e-07 |
| expr_interp | 8000000 | c2 | 0.093368, 0.089688, 0.091239, 0.091276, 0.092577, 0.092536, 0.092374, 0.089875, 0.090899 | 0.089688 | 0.091276 | 0.093368 | 1.431e-06 |
| expr_interp | 8000000 | rust | 0.092384, 0.092057, 0.091976, 0.092306, 0.090991, 0.092344, 0.092753, 0.090828, 0.091448 | 0.090828 | 0.092057 | 0.092753 | 3.927e-07 |
| sort_map | 200000 | talma | 0.008276, 0.008313, 0.008373, 0.008305, 0.008191, 0.008195, 0.008801, 0.008496, 0.008189 | 0.008189 | 0.008305 | 0.008801 | 3.437e-08 |
| sort_map | 200000 | talma-parent | 0.009076, 0.009661, 0.008867, 0.008687, 0.008468, 0.008254, 0.008702, 0.008948, 0.009288 | 0.008254 | 0.008867 | 0.009661 | 1.611e-07 |
| sort_map | 200000 | c0 | 0.020155, 0.020847, 0.021252, 0.020844, 0.020659, 0.020610, 0.021119, 0.020886, 0.021452 | 0.020155 | 0.020847 | 0.021452 | 1.302e-07 |
| sort_map | 200000 | c2 | 0.013686, 0.013607, 0.013676, 0.013173, 0.013505, 0.013329, 0.013296, 0.013399, 0.013332 | 0.013173 | 0.013399 | 0.013686 | 2.953e-08 |
| sort_map | 200000 | rust | 0.007409, 0.007196, 0.007405, 0.007304, 0.007217, 0.007779, 0.007643, 0.007985, 0.007309 | 0.007196 | 0.007405 | 0.007985 | 6.568e-08 |
| sort_map | 800000 | talma | 0.036043, 0.035939, 0.035772, 0.040730, 0.039925, 0.040827, 0.038881, 0.039180, 0.038788 | 0.035772 | 0.038881 | 0.040827 | 3.681e-06 |
| sort_map | 800000 | talma-parent | 0.041439, 0.036393, 0.038190, 0.038514, 0.040160, 0.037774, 0.039080, 0.040378, 0.037394 | 0.036393 | 0.038514 | 0.041439 | 2.295e-06 |
| sort_map | 800000 | c0 | 0.090305, 0.087955, 0.088951, 0.087178, 0.087460, 0.087638, 0.090461, 0.087698, 0.091168 | 0.087178 | 0.087955 | 0.091168 | 2.038e-06 |
| sort_map | 800000 | c2 | 0.057738, 0.056751, 0.057370, 0.057510, 0.056471, 0.057367, 0.056759, 0.056687, 0.057422 | 0.056471 | 0.057367 | 0.057738 | 1.804e-07 |
| sort_map | 800000 | rust | 0.031213, 0.031918, 0.031523, 0.031587, 0.034612, 0.031707, 0.032335, 0.033578, 0.034224 | 0.031213 | 0.031918 | 0.034612 | 1.448e-06 |
| sort_map | 3200000 | talma | 0.278989, 0.274377, 0.292896, 0.290752, 0.259980, 0.217272, 0.221521, 0.219424, 0.283396 | 0.217272 | 0.274377 | 0.292896 | 8.994e-04 |
| sort_map | 3200000 | talma-parent | 0.292917, 0.243663, 0.280453, 0.230435, 0.231517, 0.272606, 0.284795, 0.271299, 0.274452 | 0.230435 | 0.272606 | 0.292917 | 4.852e-04 |
| sort_map | 3200000 | c0 | 0.459827, 0.467345, 0.474936, 0.464062, 0.458176, 0.460148, 0.455531, 0.464082, 0.461459 | 0.455531 | 0.461459 | 0.474936 | 2.923e-05 |
| sort_map | 3200000 | c2 | 0.269720, 0.268653, 0.275529, 0.272197, 0.272484, 0.280767, 0.280740, 0.275750, 0.282402 | 0.268653 | 0.275529 | 0.282402 | 2.256e-05 |
| sort_map | 3200000 | rust | 0.194005, 0.194836, 0.171862, 0.185338, 0.174481, 0.184832, 0.211557, 0.185712, 0.176667 | 0.171862 | 0.185338 | 0.211557 | 1.349e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.006922 | 0.006902 | -0.000020 | -0.29% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024654 | 0.024854 | 0.000200 | +0.81% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.098669 | 0.097525 | -0.001144 | -1.16% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001547 | 0.001562 | 0.000015 | +0.97% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003295 | 0.003250 | -0.000045 | -1.37% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010094 | 0.010054 | -0.000040 | -0.40% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003839 | 0.004035 | 0.000196 | +5.11% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013390 | 0.013115 | -0.000275 | -2.05% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.050685 | 0.051001 | 0.000316 | +0.62% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005788 | 0.006004 | 0.000216 | +3.73% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022540 | 0.022391 | -0.000149 | -0.66% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087625 | 0.088005 | 0.000380 | +0.43% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008867 | 0.008305 | -0.000562 | -6.34% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038514 | 0.038881 | 0.000367 | +0.95% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.272606 | 0.274377 | 0.001771 | +0.65% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.60x; 64000000->256000000: 3.92x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.08x; 4096->16384: 3.09x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.25x; 400000->1600000: 3.89x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.73x; 2000000->8000000: 3.93x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.68x; 800000->3200000: 7.06x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251444 | 251508 | 251996 | 251764 | 252124 |
| dir_walk | 16384 | 19200 | 19200 | 19200 | 19200 | 19200 |
| json_filter | 1600000 | 107320 | 107300 | 107536 | 107552 | 108164 |
| expr_interp | 8000000 | 501504 | 501504 | 501764 | 501744 | 502368 |
| sort_map | 3200000 | 26508 | 26440 | 27000 | 26768 | 27320 |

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
| T-W1 | not met | literal_search, 256000000 buffer bytes | 0.097525 | 1.06x | 1.37x |
| T-W2 | semi-met | dir_walk, 16384 generated files | 0.010054 | 1.01x | 0.89x |
| T-W3 | semi-met | json_filter, 1600000 JSON records | 0.051001 | 0.72x | 1.16x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.088005 | 0.96x | 0.96x |
| T-W5 | semi-met | sort_map, 3200000 i64 elements | 0.274377 | 1.00x | 1.48x |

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
