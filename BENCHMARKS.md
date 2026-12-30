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
| record | `/tmp/h2-parser-1798622163-68/compiler.md` |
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
| literal_search | 256000000 (buffer bytes) | 0.096428 | 0.230378 | 0.091750 | 0.198906 | 0.42x | 1.05x | 0.48x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.009972 | 0.009878 | 0.009616 | 0.011195 | 1.01x | 1.04x | 0.89x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051255 | 0.241556 | 0.070763 | 0.050349 | 0.21x | 0.72x | 1.02x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.087253 | 0.166753 | 0.091448 | 0.098113 | 0.52x | 0.95x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.195279 | 0.409591 | 0.268680 | 0.259286 | 0.48x | 0.73x | 0.75x | byte-equal (`cmp` exit 0) |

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
| instrument floor | 0.000825 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/h2-parser-1798622163-68/parent/current/frozen.clif` (1700235 bytes, sha256 `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/h2-parser-1798622163-68/parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent workload root | `/tmp/h2-parser-1798622163-68/parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/h2-parser-1798622163-68/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/h2-parser-1798622163-68/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/h2-parser-1798622163-68/parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/h2-parser-1798622163-68/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/h2-parser-1798622163-68/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006448 | 0.006647 | 0.007080 | 4.112e-08 | 0.014646 | 0.015336 | 0.016210 | 2.439e-07 | 0.006414 | 0.006622 | 0.007078 | 6.292e-08 | 0.013322 | 0.013732 | 0.014232 | 9.791e-08 | 0.43x | 1.00x | 0.48x |
| 64000000 | 0.023288 | 0.025049 | 0.026040 | 5.468e-07 | 0.056206 | 0.056840 | 0.060447 | 1.732e-06 | 0.023794 | 0.024509 | 0.025719 | 3.357e-07 | 0.049814 | 0.051113 | 0.051774 | 5.473e-07 | 0.44x | 1.02x | 0.49x |
| 256000000 | 0.095325 | 0.096428 | 0.099788 | 2.162e-06 | 0.221277 | 0.230378 | 0.236136 | 2.362e-05 | 0.090732 | 0.091750 | 0.094174 | 1.305e-06 | 0.197692 | 0.198906 | 0.199497 | 3.615e-07 | 0.42x | 1.05x | 0.48x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001237 | 0.001458 | 0.001953 | 4.811e-08 | 0.001406 | 0.001488 | 0.001747 | 8.259e-09 | 0.001439 | 0.001477 | 0.001821 | 1.222e-08 | 0.001615 | 0.001640 | 0.002084 | 1.963e-08 | 0.98x | 0.99x | 0.89x |
| 4096 | 0.003037 | 0.003178 | 0.004344 | 1.571e-07 | 0.003060 | 0.003160 | 0.003709 | 3.351e-08 | 0.003089 | 0.003109 | 0.003202 | 1.037e-09 | 0.003538 | 0.003556 | 0.003807 | 7.938e-09 | 1.01x | 1.02x | 0.89x |
| 16384 | 0.009634 | 0.009972 | 0.011408 | 2.500e-07 | 0.009687 | 0.009878 | 0.012778 | 8.975e-07 | 0.009423 | 0.009616 | 0.010465 | 1.008e-07 | 0.010907 | 0.011195 | 0.011636 | 6.257e-08 | 1.01x | 1.04x | 0.89x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003741 | 0.003801 | 0.004062 | 1.186e-08 | 0.015638 | 0.015909 | 0.016175 | 2.176e-08 | 0.004901 | 0.005259 | 0.005763 | 7.134e-08 | 0.003783 | 0.004033 | 0.004212 | 2.835e-08 | 0.24x | 0.72x | 0.94x |
| 400000 | 0.012692 | 0.013302 | 0.014148 | 3.003e-07 | 0.060181 | 0.060746 | 0.062285 | 4.790e-07 | 0.017698 | 0.018283 | 0.018968 | 1.976e-07 | 0.012874 | 0.013076 | 0.014178 | 2.092e-07 | 0.22x | 0.73x | 1.02x |
| 1600000 | 0.050548 | 0.051255 | 0.051886 | 1.534e-07 | 0.240807 | 0.241556 | 0.247595 | 4.296e-06 | 0.069791 | 0.070763 | 0.071885 | 4.507e-07 | 0.049751 | 0.050349 | 0.052035 | 6.295e-07 | 0.21x | 0.72x | 1.02x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005751 | 0.006638 | 0.007299 | 3.974e-07 | 0.011009 | 0.011275 | 0.011883 | 9.816e-08 | 0.005731 | 0.006062 | 0.006498 | 6.440e-08 | 0.006419 | 0.006599 | 0.008378 | 3.764e-07 | 0.59x | 1.10x | 1.01x |
| 2000000 | 0.021379 | 0.022600 | 0.024813 | 9.914e-07 | 0.041232 | 0.042232 | 0.043687 | 5.229e-07 | 0.022291 | 0.023758 | 0.026288 | 1.068e-06 | 0.024039 | 0.025428 | 0.027967 | 1.423e-06 | 0.54x | 0.95x | 0.89x |
| 8000000 | 0.086074 | 0.087253 | 0.088751 | 9.536e-07 | 0.166096 | 0.166753 | 0.168093 | 4.303e-07 | 0.089103 | 0.091448 | 0.094139 | 2.020e-06 | 0.097023 | 0.098113 | 0.099704 | 8.407e-07 | 0.52x | 0.95x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008149 | 0.008385 | 0.009295 | 1.616e-07 | 0.019877 | 0.020558 | 0.021142 | 1.080e-07 | 0.013288 | 0.013529 | 0.014263 | 6.666e-08 | 0.013126 | 0.013448 | 0.013632 | 1.849e-08 | 0.41x | 0.62x | 0.62x |
| 800000 | 0.036207 | 0.039185 | 0.040443 | 1.218e-06 | 0.086700 | 0.089046 | 0.091023 | 2.200e-06 | 0.054432 | 0.055759 | 0.057833 | 8.933e-07 | 0.055194 | 0.056463 | 0.058009 | 9.532e-07 | 0.44x | 0.70x | 0.69x |
| 3200000 | 0.178990 | 0.195279 | 0.217602 | 1.229e-04 | 0.402348 | 0.409591 | 0.465202 | 3.273e-04 | 0.261078 | 0.268680 | 0.278156 | 3.628e-05 | 0.254271 | 0.259286 | 0.272195 | 4.096e-05 | 0.48x | 0.73x | 0.75x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000876, 0.000853, 0.000854, 0.000841, 0.000834, 0.000849, 0.000825, 0.000825, 0.000839 | 0.000825 | 0.000841 | 0.000876 | 2.318e-10 |
| literal_search | 16000000 | talma | 0.006452, 0.006629, 0.006587, 0.007080, 0.006684, 0.006448, 0.006647, 0.006839, 0.006946 | 0.006448 | 0.006647 | 0.007080 | 4.112e-08 |
| literal_search | 16000000 | talma-parent | 0.007163, 0.007371, 0.007080, 0.007015, 0.006481, 0.006508, 0.006579, 0.006575, 0.007319 | 0.006481 | 0.007015 | 0.007371 | 1.167e-07 |
| literal_search | 16000000 | c0 | 0.015281, 0.015836, 0.016116, 0.015083, 0.015826, 0.015162, 0.014646, 0.016210, 0.015336 | 0.014646 | 0.015336 | 0.016210 | 2.439e-07 |
| literal_search | 16000000 | c2 | 0.006478, 0.006453, 0.006427, 0.006952, 0.007001, 0.007078, 0.006414, 0.006657, 0.006622 | 0.006414 | 0.006622 | 0.007078 | 6.292e-08 |
| literal_search | 16000000 | rust | 0.014232, 0.014192, 0.013505, 0.014027, 0.013582, 0.013761, 0.013322, 0.013732, 0.013426 | 0.013322 | 0.013732 | 0.014232 | 9.791e-08 |
| literal_search | 64000000 | talma | 0.026040, 0.023288, 0.025049, 0.025042, 0.024545, 0.024555, 0.025559, 0.025328, 0.025299 | 0.023288 | 0.025049 | 0.026040 | 5.468e-07 |
| literal_search | 64000000 | talma-parent | 0.025567, 0.025435, 0.023874, 0.026034, 0.025137, 0.024021, 0.026561, 0.025169, 0.025638 | 0.023874 | 0.025435 | 0.026561 | 6.709e-07 |
| literal_search | 64000000 | c0 | 0.056466, 0.056206, 0.058366, 0.056918, 0.058374, 0.060447, 0.056840, 0.056508, 0.056516 | 0.056206 | 0.056840 | 0.060447 | 1.732e-06 |
| literal_search | 64000000 | c2 | 0.024850, 0.024509, 0.023794, 0.025046, 0.024228, 0.024905, 0.023835, 0.025719, 0.024414 | 0.023794 | 0.024509 | 0.025719 | 3.357e-07 |
| literal_search | 64000000 | rust | 0.051774, 0.050139, 0.050152, 0.051631, 0.049814, 0.051749, 0.051113, 0.050196, 0.051153 | 0.049814 | 0.051113 | 0.051774 | 5.473e-07 |
| literal_search | 256000000 | talma | 0.095325, 0.098630, 0.099788, 0.095505, 0.095581, 0.098062, 0.096307, 0.096711, 0.096428 | 0.095325 | 0.096428 | 0.099788 | 2.162e-06 |
| literal_search | 256000000 | talma-parent | 0.096178, 0.098785, 0.097424, 0.096899, 0.095469, 0.099724, 0.096297, 0.097038, 0.096192 | 0.095469 | 0.096899 | 0.099724 | 1.650e-06 |
| literal_search | 256000000 | c0 | 0.231707, 0.221277, 0.231753, 0.230378, 0.236136, 0.230449, 0.226276, 0.222706, 0.222447 | 0.221277 | 0.230378 | 0.236136 | 2.362e-05 |
| literal_search | 256000000 | c2 | 0.092769, 0.093275, 0.091219, 0.090732, 0.093300, 0.094174, 0.091011, 0.091547, 0.091750 | 0.090732 | 0.091750 | 0.094174 | 1.305e-06 |
| literal_search | 256000000 | rust | 0.198628, 0.197692, 0.199497, 0.197819, 0.199322, 0.199070, 0.198906, 0.199227, 0.198636 | 0.197692 | 0.198906 | 0.199497 | 3.615e-07 |
| dir_walk | 1024 | talma | 0.001641, 0.001758, 0.001953, 0.001458, 0.001237, 0.001699, 0.001395, 0.001371, 0.001363 | 0.001237 | 0.001458 | 0.001953 | 4.811e-08 |
| dir_walk | 1024 | talma-parent | 0.001508, 0.001596, 0.001495, 0.001504, 0.001478, 0.001485, 0.001484, 0.001499, 0.001813 | 0.001478 | 0.001499 | 0.001813 | 1.041e-08 |
| dir_walk | 1024 | c0 | 0.001747, 0.001406, 0.001481, 0.001488, 0.001477, 0.001480, 0.001581, 0.001524, 0.001536 | 0.001406 | 0.001488 | 0.001747 | 8.259e-09 |
| dir_walk | 1024 | c2 | 0.001478, 0.001477, 0.001471, 0.001474, 0.001821, 0.001439, 0.001542, 0.001479, 0.001469 | 0.001439 | 0.001477 | 0.001821 | 1.222e-08 |
| dir_walk | 1024 | rust | 0.001648, 0.001632, 0.001635, 0.002084, 0.001615, 0.001636, 0.001640, 0.001698, 0.001643 | 0.001615 | 0.001640 | 0.002084 | 1.963e-08 |
| dir_walk | 4096 | talma | 0.003109, 0.004344, 0.003688, 0.003037, 0.003120, 0.003178, 0.003139, 0.003462, 0.003216 | 0.003037 | 0.003178 | 0.004344 | 1.571e-07 |
| dir_walk | 4096 | talma-parent | 0.003103, 0.003020, 0.003090, 0.003109, 0.003087, 0.002979, 0.003092, 0.003141, 0.003146 | 0.002979 | 0.003092 | 0.003146 | 2.588e-09 |
| dir_walk | 4096 | c0 | 0.003198, 0.003709, 0.003060, 0.003144, 0.003160, 0.003147, 0.003200, 0.003153, 0.003359 | 0.003060 | 0.003160 | 0.003709 | 3.351e-08 |
| dir_walk | 4096 | c2 | 0.003109, 0.003091, 0.003202, 0.003118, 0.003089, 0.003106, 0.003111, 0.003135, 0.003106 | 0.003089 | 0.003109 | 0.003202 | 1.037e-09 |
| dir_walk | 4096 | rust | 0.003547, 0.003539, 0.003556, 0.003807, 0.003538, 0.003553, 0.003709, 0.003558, 0.003623 | 0.003538 | 0.003556 | 0.003807 | 7.938e-09 |
| dir_walk | 16384 | talma | 0.010349, 0.011408, 0.009972, 0.009948, 0.010066, 0.009634, 0.010036, 0.009741, 0.009806 | 0.009634 | 0.009972 | 0.011408 | 2.500e-07 |
| dir_walk | 16384 | talma-parent | 0.009804, 0.009805, 0.010345, 0.010526, 0.010182, 0.009617, 0.010535, 0.009576, 0.010195 | 0.009576 | 0.010182 | 0.010535 | 1.242e-07 |
| dir_walk | 16384 | c0 | 0.009878, 0.009887, 0.009687, 0.010759, 0.010054, 0.009708, 0.009709, 0.012778, 0.009786 | 0.009687 | 0.009878 | 0.012778 | 8.975e-07 |
| dir_walk | 16384 | c2 | 0.010029, 0.009571, 0.009928, 0.009528, 0.009841, 0.009616, 0.009479, 0.009423, 0.010465 | 0.009423 | 0.009616 | 0.010465 | 1.008e-07 |
| dir_walk | 16384 | rust | 0.011136, 0.011252, 0.011011, 0.011195, 0.011636, 0.010937, 0.011347, 0.011599, 0.010907 | 0.010907 | 0.011195 | 0.011636 | 6.257e-08 |
| json_filter | 100000 | talma | 0.003851, 0.003877, 0.003778, 0.003801, 0.004062, 0.003781, 0.004010, 0.003741, 0.003744 | 0.003741 | 0.003801 | 0.004062 | 1.186e-08 |
| json_filter | 100000 | talma-parent | 0.003902, 0.004153, 0.003887, 0.003983, 0.003943, 0.003820, 0.003990, 0.003942, 0.003933 | 0.003820 | 0.003942 | 0.004153 | 7.497e-09 |
| json_filter | 100000 | c0 | 0.015959, 0.015638, 0.015909, 0.015872, 0.015860, 0.015803, 0.015989, 0.016175, 0.016079 | 0.015638 | 0.015909 | 0.016175 | 2.176e-08 |
| json_filter | 100000 | c2 | 0.005471, 0.005259, 0.004901, 0.005335, 0.005021, 0.005271, 0.004963, 0.004976, 0.005763 | 0.004901 | 0.005259 | 0.005763 | 7.134e-08 |
| json_filter | 100000 | rust | 0.003989, 0.003836, 0.003787, 0.004196, 0.004033, 0.004212, 0.004190, 0.004134, 0.003783 | 0.003783 | 0.004033 | 0.004212 | 2.835e-08 |
| json_filter | 400000 | talma | 0.012703, 0.014058, 0.014148, 0.013302, 0.012741, 0.013497, 0.013520, 0.012760, 0.012692 | 0.012692 | 0.013302 | 0.014148 | 3.003e-07 |
| json_filter | 400000 | talma-parent | 0.013382, 0.013305, 0.014038, 0.013755, 0.013585, 0.013230, 0.013090, 0.013346, 0.014128 | 0.013090 | 0.013382 | 0.014128 | 1.176e-07 |
| json_filter | 400000 | c0 | 0.061590, 0.061036, 0.062285, 0.060746, 0.060723, 0.062133, 0.060614, 0.060603, 0.060181 | 0.060181 | 0.060746 | 0.062285 | 4.790e-07 |
| json_filter | 400000 | c2 | 0.018925, 0.018968, 0.018219, 0.018283, 0.017711, 0.017927, 0.017698, 0.018580, 0.018390 | 0.017698 | 0.018283 | 0.018968 | 1.976e-07 |
| json_filter | 400000 | rust | 0.014178, 0.012962, 0.013684, 0.012874, 0.013076, 0.013019, 0.012956, 0.013836, 0.013717 | 0.012874 | 0.013076 | 0.014178 | 2.092e-07 |
| json_filter | 1600000 | talma | 0.050835, 0.051255, 0.051175, 0.051540, 0.051886, 0.051672, 0.051483, 0.051203, 0.050548 | 0.050548 | 0.051255 | 0.051886 | 1.534e-07 |
| json_filter | 1600000 | talma-parent | 0.052025, 0.052024, 0.051967, 0.050998, 0.052589, 0.050807, 0.050589, 0.051867, 0.051771 | 0.050589 | 0.051867 | 0.052589 | 3.979e-07 |
| json_filter | 1600000 | c0 | 0.241556, 0.244503, 0.241546, 0.247595, 0.241734, 0.240921, 0.240807, 0.242492, 0.241525 | 0.240807 | 0.241556 | 0.247595 | 4.296e-06 |
| json_filter | 1600000 | c2 | 0.070812, 0.070235, 0.071523, 0.070763, 0.069791, 0.071447, 0.071885, 0.070165, 0.070351 | 0.069791 | 0.070763 | 0.071885 | 4.507e-07 |
| json_filter | 1600000 | rust | 0.052035, 0.052027, 0.051139, 0.049751, 0.050681, 0.050167, 0.050248, 0.050052, 0.050349 | 0.049751 | 0.050349 | 0.052035 | 6.295e-07 |
| expr_interp | 500000 | talma | 0.005807, 0.005804, 0.005760, 0.007299, 0.006687, 0.005751, 0.007174, 0.007117, 0.006638 | 0.005751 | 0.006638 | 0.007299 | 3.974e-07 |
| expr_interp | 500000 | talma-parent | 0.006895, 0.007134, 0.006041, 0.005804, 0.005704, 0.005668, 0.005710, 0.005758, 0.006659 | 0.005668 | 0.005804 | 0.007134 | 2.992e-07 |
| expr_interp | 500000 | c0 | 0.011085, 0.011778, 0.011120, 0.011275, 0.011034, 0.011009, 0.011495, 0.011883, 0.011577 | 0.011009 | 0.011275 | 0.011883 | 9.816e-08 |
| expr_interp | 500000 | c2 | 0.005999, 0.006129, 0.006062, 0.006498, 0.005811, 0.005773, 0.005731, 0.006397, 0.006175 | 0.005731 | 0.006062 | 0.006498 | 6.440e-08 |
| expr_interp | 500000 | rust | 0.006613, 0.006658, 0.008378, 0.007328, 0.006419, 0.006420, 0.006495, 0.006422, 0.006599 | 0.006419 | 0.006599 | 0.008378 | 3.764e-07 |
| expr_interp | 2000000 | talma | 0.022207, 0.024813, 0.021720, 0.022223, 0.022600, 0.023816, 0.022855, 0.022757, 0.021379 | 0.021379 | 0.022600 | 0.024813 | 9.914e-07 |
| expr_interp | 2000000 | talma-parent | 0.022562, 0.022577, 0.021752, 0.022705, 0.022593, 0.021500, 0.021494, 0.022242, 0.021659 | 0.021494 | 0.022242 | 0.022705 | 2.344e-07 |
| expr_interp | 2000000 | c0 | 0.041232, 0.042232, 0.042284, 0.042149, 0.042092, 0.043687, 0.041487, 0.043079, 0.042867 | 0.041232 | 0.042232 | 0.043687 | 5.229e-07 |
| expr_interp | 2000000 | c2 | 0.023907, 0.023758, 0.023122, 0.022291, 0.023903, 0.023391, 0.026288, 0.024476, 0.023546 | 0.022291 | 0.023758 | 0.026288 | 1.068e-06 |
| expr_interp | 2000000 | rust | 0.027967, 0.025428, 0.024039, 0.025475, 0.024311, 0.026322, 0.024812, 0.024090, 0.025915 | 0.024039 | 0.025428 | 0.027967 | 1.423e-06 |
| expr_interp | 8000000 | talma | 0.088426, 0.086160, 0.087086, 0.088066, 0.086539, 0.087253, 0.086074, 0.088751, 0.088453 | 0.086074 | 0.087253 | 0.088751 | 9.536e-07 |
| expr_interp | 8000000 | talma-parent | 0.088348, 0.087672, 0.087002, 0.087020, 0.087664, 0.087558, 0.087579, 0.086795, 0.087357 | 0.086795 | 0.087558 | 0.088348 | 1.947e-07 |
| expr_interp | 8000000 | c0 | 0.167208, 0.166096, 0.166532, 0.168093, 0.166329, 0.166525, 0.166888, 0.166753, 0.167945 | 0.166096 | 0.166753 | 0.168093 | 4.303e-07 |
| expr_interp | 8000000 | c2 | 0.094139, 0.089103, 0.091448, 0.092578, 0.091125, 0.092054, 0.090628, 0.091210, 0.093381 | 0.089103 | 0.091448 | 0.094139 | 2.020e-06 |
| expr_interp | 8000000 | rust | 0.099461, 0.098014, 0.097023, 0.099704, 0.097077, 0.098113, 0.097740, 0.099057, 0.098645 | 0.097023 | 0.098113 | 0.099704 | 8.407e-07 |
| sort_map | 200000 | talma | 0.008730, 0.008385, 0.009155, 0.008428, 0.008149, 0.008173, 0.009295, 0.008369, 0.008198 | 0.008149 | 0.008385 | 0.009295 | 1.616e-07 |
| sort_map | 200000 | talma-parent | 0.008269, 0.008635, 0.009099, 0.008238, 0.008241, 0.008117, 0.008276, 0.008157, 0.008139 | 0.008117 | 0.008241 | 0.009099 | 9.052e-08 |
| sort_map | 200000 | c0 | 0.020303, 0.020558, 0.020511, 0.020668, 0.021142, 0.020758, 0.020555, 0.019877, 0.020782 | 0.019877 | 0.020558 | 0.021142 | 1.080e-07 |
| sort_map | 200000 | c2 | 0.013503, 0.014263, 0.013650, 0.013761, 0.013669, 0.013529, 0.013485, 0.013504, 0.013288 | 0.013288 | 0.013529 | 0.014263 | 6.666e-08 |
| sort_map | 200000 | rust | 0.013422, 0.013126, 0.013632, 0.013544, 0.013550, 0.013404, 0.013375, 0.013448, 0.013487 | 0.013126 | 0.013448 | 0.013632 | 1.849e-08 |
| sort_map | 800000 | talma | 0.039413, 0.040443, 0.039465, 0.036207, 0.038595, 0.039291, 0.039127, 0.039185, 0.038291 | 0.036207 | 0.039185 | 0.040443 | 1.218e-06 |
| sort_map | 800000 | talma-parent | 0.035816, 0.038562, 0.036887, 0.039340, 0.038333, 0.039527, 0.039463, 0.035959, 0.036036 | 0.035816 | 0.038333 | 0.039527 | 2.250e-06 |
| sort_map | 800000 | c0 | 0.089428, 0.089676, 0.086700, 0.087013, 0.086778, 0.089046, 0.091023, 0.087438, 0.089664 | 0.086700 | 0.089046 | 0.091023 | 2.200e-06 |
| sort_map | 800000 | c2 | 0.055904, 0.056829, 0.055360, 0.054432, 0.055526, 0.055759, 0.055812, 0.054963, 0.057833 | 0.054432 | 0.055759 | 0.057833 | 8.933e-07 |
| sort_map | 800000 | rust | 0.055201, 0.058009, 0.055194, 0.055303, 0.057416, 0.056463, 0.056721, 0.055555, 0.056779 | 0.055194 | 0.056463 | 0.058009 | 9.532e-07 |
| sort_map | 3200000 | talma | 0.192934, 0.178990, 0.207008, 0.199483, 0.217602, 0.195279, 0.185285, 0.205763, 0.192759 | 0.178990 | 0.195279 | 0.217602 | 1.229e-04 |
| sort_map | 3200000 | talma-parent | 0.203252, 0.194800, 0.177309, 0.182156, 0.182806, 0.184007, 0.198793, 0.226715, 0.204057 | 0.177309 | 0.194800 | 0.226715 | 2.131e-04 |
| sort_map | 3200000 | c0 | 0.465202, 0.411375, 0.414372, 0.409591, 0.406694, 0.402348, 0.406429, 0.413158, 0.406221 | 0.402348 | 0.409591 | 0.465202 | 3.273e-04 |
| sort_map | 3200000 | c2 | 0.276927, 0.271200, 0.278156, 0.262550, 0.268680, 0.271924, 0.263250, 0.263478, 0.261078 | 0.261078 | 0.268680 | 0.278156 | 3.628e-05 |
| sort_map | 3200000 | rust | 0.268582, 0.257335, 0.272195, 0.259286, 0.254271, 0.268908, 0.264766, 0.256992, 0.254779 | 0.254271 | 0.259286 | 0.272195 | 4.096e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007015 | 0.006647 | -0.000368 | -5.25% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025435 | 0.025049 | -0.000386 | -1.52% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.096899 | 0.096428 | -0.000471 | -0.49% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001499 | 0.001458 | -0.000041 | -2.74% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003092 | 0.003178 | 0.000086 | +2.78% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010182 | 0.009972 | -0.000210 | -2.06% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003942 | 0.003801 | -0.000141 | -3.58% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013382 | 0.013302 | -0.000080 | -0.60% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051867 | 0.051255 | -0.000612 | -1.18% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005804 | 0.006638 | 0.000834 | +14.37% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022242 | 0.022600 | 0.000358 | +1.61% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087558 | 0.087253 | -0.000305 | -0.35% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008241 | 0.008385 | 0.000144 | +1.75% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038333 | 0.039185 | 0.000852 | +2.22% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.194800 | 0.195279 | 0.000479 | +0.25% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.77x; 64000000->256000000: 3.85x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.18x; 4096->16384: 3.14x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.50x; 400000->1600000: 3.85x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.40x; 2000000->8000000: 3.86x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.67x; 800000->3200000: 4.98x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251508 | 251764 | 251760 | 252348 |
| dir_walk | 16384 | 19024 | 19024 | 19024 | 19024 | 19028 |
| json_filter | 1600000 | 107300 | 107288 | 107860 | 107792 | 108164 |
| expr_interp | 8000000 | 501508 | 501508 | 501760 | 501764 | 502064 |
| sort_map | 3200000 | 26508 | 26504 | 26756 | 27008 | 27416 |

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
| T-W1 | semi-met | literal_search, 256000000 buffer bytes | 0.096428 | 1.05x | 0.48x |
| T-W2 | semi-met | dir_walk, 16384 generated files | 0.009972 | 1.04x | 0.89x |
| T-W3 | semi-met | json_filter, 1600000 JSON records | 0.051255 | 0.72x | 1.02x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.087253 | 0.95x | 0.89x |
| T-W5 | beat both | sort_map, 3200000 i64 elements | 0.195279 | 0.73x | 0.75x |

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
