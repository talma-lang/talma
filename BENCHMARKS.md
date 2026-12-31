# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (2328069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`). Self-compile median wall time 0.266028 s (min 0.261979 s, max 0.271419 s, population variance 9.432e-06), peak RSS 190508 KiB, interposer malloc/free/live/requested bytes 4206641/46141/4160500/151237208. Scaling medians: single-file single M=250=0.005122 s, single M=500=0.008992 s, single M=1000=0.018610 s; modules modules K=10 per=25=0.004823 s, modules K=20 per=25=0.008913 s, modules K=40 per=25=0.017549 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.266028 |
| self-compile peak RSS (KiB) | 190508 |
| self-compile malloc count | 4206641 |
| self-compile free count | 46141 |
| self-compile live count | 4160500 |
| self-compile requested bytes | 151237208 |
| single M=250 median (s) | 0.005122 |
| single M=500 median (s) | 0.008992 |
| single M=1000 median (s) | 0.018610 |
| modules K=10 per=25 median (s) | 0.004823 |
| modules K=20 per=25 median (s) | 0.008913 |
| modules K=40 per=25 median (s) | 0.017549 |
| seed | `current/frozen.clif` (2328069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`) |
| source | `current/src/compiler.talma` (sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`) |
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
| seed size | 2328069 bytes |
| seed sha256 | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` |
| source path | `current/src/compiler.talma` |
| source sha256 | `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.05 0.35 0.19 1/2003 4763 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000944 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-bulk-slice-parent/current/frozen.clif` |
| parent source | /tmp/talma-bulk-slice-parent/current/src/compiler.talma |
| parent lib | /tmp/talma-bulk-slice-parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-pc_njew5/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 4138046596 | 4138046596 | 0 | +0.0000% | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` |
| single M=250 | 69137267 | 69137267 | 0 | +0.0000% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 142952943 | 142952943 | 0 | +0.0000% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 303712144 | 303712144 | 0 | +0.0000% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 62024673 | 62024673 | 0 | +0.0000% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 130930324 | 130930324 | 0 | +0.0000% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 278955077 | 278955077 | 0 | +0.0000% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.261979 | 0.266028 | 0.271419 | 9.432e-06 | 2328069 | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 190508 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=4206641 free=46141 live=4160500 requested_bytes=151237208`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 190508 |
| malloc count | 4206641 |
| free count | 46141 |
| live count | 4160500 |
| requested bytes | 151237208 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004902 | 0.005122 | 0.005364 | 1.906e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008739 | 0.008992 | 0.009294 | 4.895e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.76x |
| single M=1000 | 1000 | 0.018112 | 0.018610 | 0.018991 | 7.623e-08 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.07x |

Step median ratios: single M=250->single M=500: 1.76x; single M=500->single M=1000: 2.07x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004743 | 0.004823 | 0.005321 | 2.997e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008681 | 0.008913 | 0.009378 | 5.658e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.85x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.016951 | 0.017549 | 0.018508 | 3.276e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 1.97x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.85x; modules K=20 per=25->modules K=40 per=25: 1.97x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 2328069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-bulk-slice-parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000985, 0.000944, 0.001022, 0.001174, 0.000978, 0.000974, 0.000978, 0.000949, 0.000962 | 0.000944 | 0.000978 | 0.001174 | 4.409e-09 |
| self-compile | child | 0.263402, 0.266137, 0.271419, 0.270921, 0.266028, 0.267050, 0.264243, 0.263924, 0.261979 | 0.261979 | 0.266028 | 0.271419 | 9.432e-06 |
| self-compile | parent | 0.260400, 0.260477, 0.259223, 0.259359, 0.260336, 0.259641, 0.266729, 0.258536, 0.259186 | 0.258536 | 0.259641 | 0.266729 | 5.339e-06 |
| controlled-input self-compile | child | 0.263402, 0.266137, 0.271419, 0.270921, 0.266028, 0.267050, 0.264243, 0.263924, 0.261979 | 0.261979 | 0.266028 | 0.271419 | 9.432e-06 |
| controlled-input self-compile | parent | 0.262714, 0.261710, 0.263747, 0.261846, 0.267116, 0.264287, 0.263651, 0.263943, 0.268463 | 0.261710 | 0.263747 | 0.268463 | 4.577e-06 |
| single M=250 | child | 0.004984, 0.005364, 0.005153, 0.005190, 0.005122, 0.004902, 0.004915, 0.005158, 0.005115 | 0.004902 | 0.005122 | 0.005364 | 1.906e-08 |
| single M=250 | parent | 0.005036, 0.005082, 0.004923, 0.004933, 0.004928, 0.004935, 0.004953, 0.004912, 0.004923 | 0.004912 | 0.004933 | 0.005082 | 3.123e-09 |
| single M=500 | child | 0.008773, 0.009206, 0.008739, 0.009252, 0.008836, 0.008797, 0.009250, 0.008992, 0.009294 | 0.008739 | 0.008992 | 0.009294 | 4.895e-08 |
| single M=500 | parent | 0.009081, 0.009749, 0.009303, 0.009281, 0.009002, 0.009390, 0.009169, 0.009409, 0.009541 | 0.009002 | 0.009303 | 0.009749 | 4.759e-08 |
| single M=1000 | child | 0.018610, 0.018693, 0.018164, 0.018112, 0.018811, 0.018991, 0.018559, 0.018431, 0.018770 | 0.018112 | 0.018610 | 0.018991 | 7.623e-08 |
| single M=1000 | parent | 0.018390, 0.018493, 0.018395, 0.018231, 0.019185, 0.018216, 0.018629, 0.018369, 0.018561 | 0.018216 | 0.018395 | 0.019185 | 7.587e-08 |
| modules K=10 per=25 | child | 0.004774, 0.004743, 0.005321, 0.004895, 0.004984, 0.004823, 0.005036, 0.004793, 0.004802 | 0.004743 | 0.004823 | 0.005321 | 2.997e-08 |
| modules K=10 per=25 | parent | 0.004843, 0.004953, 0.004782, 0.004771, 0.004741, 0.004774, 0.005179, 0.004756, 0.005231 | 0.004741 | 0.004782 | 0.005231 | 3.171e-08 |
| modules K=20 per=25 | child | 0.009082, 0.009193, 0.008681, 0.008714, 0.008702, 0.008913, 0.009140, 0.008799, 0.009378 | 0.008681 | 0.008913 | 0.009378 | 5.658e-08 |
| modules K=20 per=25 | parent | 0.009104, 0.009452, 0.009119, 0.009144, 0.008716, 0.008661, 0.008767, 0.009294, 0.009008 | 0.008661 | 0.009104 | 0.009452 | 6.429e-08 |
| modules K=40 per=25 | child | 0.017234, 0.016951, 0.017104, 0.017025, 0.017798, 0.018508, 0.018170, 0.018399, 0.017549 | 0.016951 | 0.017549 | 0.018508 | 3.276e-07 |
| modules K=40 per=25 | parent | 0.018358, 0.018720, 0.017947, 0.018535, 0.018769, 0.017901, 0.019091, 0.018516, 0.018274 | 0.017901 | 0.018516 | 0.019091 | 1.323e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-bulk-slice-parent/current/frozen.clif` (2287169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`), parent source `/tmp/talma-bulk-slice-parent/current/src/compiler.talma`, parent lib `/tmp/talma-bulk-slice-parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.259641 | 0.266028 | 0.006387 | +2.46% |
| controlled-input self-compile median wall time (s) | 0.263747 | 0.266028 | 0.002281 | +0.86% |
| self-compile peak RSS (KiB) | 187776 | 190508 | 2732 | +1.45% |
| own-source compiler source bytes | 1069374 | 1082634 | 13260 | +1.24% |
| own-source CLIF bytes | 2287169 | 2328069 | 40900 | +1.79% |
| compiler .text bytes | 490575 | 500655 | 10080 | +2.05% |
| self-compile malloc | 4140516 | 4206641 | 66125 | +1.60% |
| self-compile free | 45729 | 46141 | 412 | +0.90% |
| self-compile live | 4094787 | 4160500 | 65713 | +1.60% |
| self-compile requested_bytes | 148905032 | 151237208 | 2332176 | +1.57% |
| single M=250 median (s) | 0.004933 | 0.005122 | 0.000189 | +3.83% |
| single M=500 median (s) | 0.009303 | 0.008992 | -0.000311 | -3.34% |
| single M=1000 median (s) | 0.018395 | 0.018610 | 0.000215 | +1.17% |
| modules K=10 per=25 median (s) | 0.004782 | 0.004823 | 0.000041 | +0.86% |
| modules K=20 per=25 median (s) | 0.009104 | 0.008913 | -0.000191 | -2.10% |
| modules K=40 per=25 median (s) | 0.018516 | 0.017549 | -0.000967 | -5.22% |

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

| workload | largest size | Talma med (s) | C-O0 med (s) | C-O2 gcc med (s) | C-O2 clang med (s) | Rust med (s) | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.096715 | 0.228704 | 0.091041 | 0.066247 | 0.068227 | 0.42x | 1.06x | 1.46x | 1.42x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010266 | 0.009745 | 0.009417 | 0.009889 | 0.011331 | 1.05x | 1.09x | 1.04x | 0.91x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050697 | 0.242092 | 0.069959 | 0.045088 | 0.043604 | 0.21x | 0.72x | 1.12x | 1.16x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.081032 | 0.165745 | 0.090775 | 0.089771 | 0.090623 | 0.49x | 0.89x | 0.90x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.174652 | 0.393422 | 0.255941 | 0.240423 | 0.157769 | 0.44x | 0.68x | 0.73x | 1.11x | byte-equal (`cmp` exit 0) |

## Conditions

| item | value |
|---|---|
| host | hakim-linux |
| cpu | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| kernel | Linux 7.3.8-378.current |
| distro | Solus 4.9 Serenity |
| gcc | gcc (Solus) 15.2.1 20260604 |
| clang | clang version 22.1.8 (Solus 22.1.8-141) |
| rustc | rustc 1.99.1 (58cf8f9c3 2026-10-13) |
| python | 3.14.11 |
| seed | `current/frozen.clif` (2328069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27` |
| collections root | `collections/lib` |
| collections tree sha256 | `83d7735b80b09023ad25ab9a3985952d4ba08238f7fe2c13346d1832d5914530` |
| compiler build | `assembler/target/release/talma_assembler <seed> child.o; cc -o child_compiler child.o` |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| C flags | `gcc -O0`, `gcc -O2` |
| clang flags | `clang -O2` |
| Rust flags | `-O` |
| benchmark run cap | 32 GB vmem (`RLIMIT_AS`, 32000000000 bytes) |
| compile cap | 4 GB vmem (`RLIMIT_AS`, 4000000000 bytes) |
| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling; one warm-up and N=9 timed runs |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.00 0.47 0.24 1/2001 5959 |
| cpu frequency | 4083.419 MHz |
| instrument floor | 0.000953 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-bulk-slice-parent/current/frozen.clif` (2287169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-bulk-slice-parent/stdlib/lib` |
| parent stdlib tree sha256 | `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27` |
| parent collections root | `/tmp/talma-bulk-slice-parent/collections/lib` |
| parent collections tree sha256 | `23b283c1629e6817ab9926213c7d379448e4b51da262c9a86efe2691a3c47df3` |
| parent workload root | `/tmp/talma-bulk-slice-parent/benchmarks/workloads` |

Workload sizes:

| workload | sizes | unit |
|---|---|---|
| literal_search | 16000000, 64000000, 256000000 | buffer bytes |
| dir_walk | 1024, 4096, 16384 | generated files |
| json_filter | 100000, 400000, 1600000 | JSON records |
| expr_interp | 500000, 2000000, 8000000 | 8-instruction groups |
| sort_map | 200000, 800000, 3200000 | i64 elements |

Source paths:

| workload | Talma | C (gcc -O2 and clang -O2) | Rust |
|---|---|---|---|
| literal_search | `benchmarks/workloads/literal_search/literal_search.talma` | `benchmarks/workloads/literal_search/literal_search.c` | `benchmarks/workloads/literal_search/literal_search.rs` |
| dir_walk | `benchmarks/workloads/dir_walk/dir_walk.talma` | `benchmarks/workloads/dir_walk/dir_walk.c` | `benchmarks/workloads/dir_walk/dir_walk.rs` |
| json_filter | `benchmarks/workloads/json_filter/json_filter.talma` | `benchmarks/workloads/json_filter/json_filter.c` | `benchmarks/workloads/json_filter/json_filter.rs` |
| expr_interp | `benchmarks/workloads/expr_interp/expr_interp.talma` | `benchmarks/workloads/expr_interp/expr_interp.c` | `benchmarks/workloads/expr_interp/expr_interp.rs` |
| sort_map | `benchmarks/workloads/sort_map/sort_map.talma` | `benchmarks/workloads/sort_map/sort_map.c` | `benchmarks/workloads/sort_map/sort_map.rs` |

## Source identity

| workload | side | source | sha256 |
|---|---|---|---|
| literal_search | parent | `/tmp/talma-bulk-slice-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-bulk-slice-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-bulk-slice-parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-bulk-slice-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-bulk-slice-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006831 | 0.007250 | 0.007599 | 6.349e-08 | 0.014922 | 0.015564 | 0.016082 | 1.452e-07 | 0.006513 | 0.006627 | 0.007041 | 2.822e-08 | 0.004859 | 0.005160 | 0.005318 | 2.588e-08 | 0.005105 | 0.005180 | 0.005813 | 4.966e-08 | 0.47x | 1.09x | 1.41x | 1.40x |
| 64000000 | 0.024248 | 0.025351 | 0.026560 | 6.959e-07 | 0.055808 | 0.058046 | 0.059413 | 1.855e-06 | 0.022979 | 0.023903 | 0.025609 | 5.779e-07 | 0.016425 | 0.017405 | 0.018883 | 6.084e-07 | 0.017148 | 0.017897 | 0.018333 | 1.568e-07 | 0.44x | 1.06x | 1.46x | 1.42x |
| 256000000 | 0.094468 | 0.096715 | 0.100356 | 4.209e-06 | 0.220242 | 0.228704 | 0.229863 | 1.634e-05 | 0.090519 | 0.091041 | 0.094690 | 1.429e-06 | 0.063927 | 0.066247 | 0.077514 | 2.562e-05 | 0.067777 | 0.068227 | 0.077312 | 1.111e-05 | 0.42x | 1.06x | 1.46x | 1.42x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001625 | 0.001651 | 0.001950 | 2.053e-08 | 0.001497 | 0.001617 | 0.001897 | 1.533e-08 | 0.001586 | 0.001597 | 0.001641 | 3.090e-10 | 0.001593 | 0.001597 | 0.001666 | 4.811e-10 | 0.001659 | 0.001776 | 0.001805 | 1.960e-09 | 1.02x | 1.03x | 1.03x | 0.93x |
| 4096 | 0.003216 | 0.003239 | 0.004150 | 1.001e-07 | 0.003211 | 0.003265 | 0.003340 | 1.871e-09 | 0.003090 | 0.003196 | 0.003230 | 2.464e-09 | 0.003117 | 0.003243 | 0.003328 | 2.560e-09 | 0.003531 | 0.003671 | 0.003801 | 4.953e-09 | 0.99x | 1.01x | 1.00x | 0.88x |
| 16384 | 0.009796 | 0.010266 | 0.015263 | 3.567e-06 | 0.009664 | 0.009745 | 0.010077 | 2.337e-08 | 0.009349 | 0.009417 | 0.009696 | 1.901e-08 | 0.009716 | 0.009889 | 0.010206 | 2.416e-08 | 0.011099 | 0.011331 | 0.011497 | 2.055e-08 | 1.05x | 1.09x | 1.04x | 0.91x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003820 | 0.003924 | 0.004142 | 8.635e-09 | 0.015903 | 0.016036 | 0.016328 | 1.402e-08 | 0.005073 | 0.005183 | 0.005466 | 2.041e-08 | 0.003506 | 0.003529 | 0.003854 | 1.083e-08 | 0.003467 | 0.003563 | 0.004415 | 7.479e-08 | 0.24x | 0.76x | 1.11x | 1.10x |
| 400000 | 0.013023 | 0.013322 | 0.013999 | 1.051e-07 | 0.059634 | 0.060258 | 0.061782 | 6.749e-07 | 0.017939 | 0.018187 | 0.018703 | 6.574e-08 | 0.011265 | 0.011617 | 0.012454 | 9.538e-08 | 0.011133 | 0.011468 | 0.011847 | 4.619e-08 | 0.22x | 0.73x | 1.15x | 1.16x |
| 1600000 | 0.049802 | 0.050697 | 0.051554 | 2.961e-07 | 0.238960 | 0.242092 | 0.246926 | 5.827e-06 | 0.069132 | 0.069959 | 0.071446 | 3.775e-07 | 0.043563 | 0.045088 | 0.045665 | 3.310e-07 | 0.043013 | 0.043604 | 0.045059 | 4.573e-07 | 0.21x | 0.72x | 1.12x | 1.16x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005315 | 0.005495 | 0.005818 | 2.520e-08 | 0.010922 | 0.011245 | 0.011693 | 5.799e-08 | 0.005843 | 0.006124 | 0.007467 | 2.743e-07 | 0.005891 | 0.005991 | 0.006730 | 6.145e-08 | 0.005972 | 0.006288 | 0.006690 | 4.187e-08 | 0.49x | 0.90x | 0.92x | 0.87x |
| 2000000 | 0.019512 | 0.020805 | 0.022885 | 1.143e-06 | 0.041097 | 0.042295 | 0.043555 | 4.954e-07 | 0.021937 | 0.022526 | 0.026216 | 1.536e-06 | 0.021781 | 0.022793 | 0.024766 | 6.626e-07 | 0.022015 | 0.023333 | 0.025587 | 9.320e-07 | 0.49x | 0.92x | 0.91x | 0.89x |
| 8000000 | 0.079291 | 0.081032 | 0.081810 | 5.645e-07 | 0.164820 | 0.165745 | 0.168173 | 1.089e-06 | 0.088946 | 0.090775 | 0.092646 | 1.163e-06 | 0.088404 | 0.089771 | 0.092342 | 1.073e-06 | 0.089985 | 0.090623 | 0.092060 | 5.098e-07 | 0.49x | 0.89x | 0.90x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008017 | 0.008349 | 0.009198 | 1.318e-07 | 0.020439 | 0.020745 | 0.021083 | 5.528e-08 | 0.013149 | 0.013496 | 0.013785 | 2.967e-08 | 0.012279 | 0.012505 | 0.012708 | 1.953e-08 | 0.007194 | 0.007262 | 0.007802 | 4.148e-08 | 0.40x | 0.62x | 0.67x | 1.15x |
| 800000 | 0.034680 | 0.038063 | 0.039095 | 2.295e-06 | 0.085873 | 0.087451 | 0.090238 | 2.990e-06 | 0.055541 | 0.055803 | 0.057686 | 5.339e-07 | 0.050936 | 0.052831 | 0.053173 | 7.628e-07 | 0.030914 | 0.030985 | 0.033333 | 1.305e-06 | 0.44x | 0.68x | 0.72x | 1.23x |
| 3200000 | 0.172460 | 0.174652 | 0.195001 | 8.423e-05 | 0.391733 | 0.393422 | 0.404335 | 2.249e-05 | 0.249929 | 0.255941 | 0.259178 | 8.995e-06 | 0.231564 | 0.240423 | 0.246332 | 2.648e-05 | 0.156895 | 0.157769 | 0.167759 | 1.756e-05 | 0.44x | 0.68x | 0.73x | 1.11x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Recognizer fires

Textual occurrences in the emitted child CLIF for each workload; the same child CLIF serves all three sizes. Counts are nonnegative integers.

| workload | tw3-static-app | tw3-static-expect | store.i8x16 | vconst.i8x16 | splat.i8x16 | iadd.i8x16 |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 0 | 0 | 2 | 3 | 1 | 4 |
| dir_walk | 0 | 0 | 0 | 0 | 0 | 0 |
| json_filter | 7 | 7 | 0 | 0 | 0 | 0 |
| expr_interp | 0 | 0 | 0 | 0 | 0 | 0 |
| sort_map | 0 | 0 | 0 | 0 | 0 | 0 |

Instrument limits: these are emitted-CLIF marker and op occurrence counts only; a zero count does not establish zero fires for recognizers without dedicated CLIF markers. The uncounted recognizer set is K44 scalar fallback, K46, K47, K49a/K49n shape specialization, range-check/ule lowering, digit-fuse, wordlit, and onepass shapes. Owner: `next compiler architecture/waist tier or benchmark runner tier`. Trigger: `a recognizer-removal inventory or a named need for per-recognizer fire counts`. No compiler counter is added and compiler source and seed are unchanged.

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.001040, 0.001007, 0.000980, 0.000973, 0.000987, 0.000974, 0.000975, 0.000954, 0.000953 | 0.000953 | 0.000975 | 0.001040 | 6.482e-10 |
| literal_search | 16000000 | talma | 0.006885, 0.006844, 0.006831, 0.007339, 0.007599, 0.007330, 0.007050, 0.007278, 0.007250 | 0.006831 | 0.007250 | 0.007599 | 6.349e-08 |
| literal_search | 16000000 | talma-parent | 0.006963, 0.007607, 0.007302, 0.007720, 0.007111, 0.006824, 0.007587, 0.007454, 0.007163 | 0.006824 | 0.007302 | 0.007720 | 8.570e-08 |
| literal_search | 16000000 | c0 | 0.015410, 0.015057, 0.014922, 0.015910, 0.015564, 0.015735, 0.016082, 0.015392, 0.015973 | 0.014922 | 0.015564 | 0.016082 | 1.452e-07 |
| literal_search | 16000000 | c2 | 0.006811, 0.006600, 0.006835, 0.006557, 0.006774, 0.007041, 0.006627, 0.006524, 0.006513 | 0.006513 | 0.006627 | 0.007041 | 2.822e-08 |
| literal_search | 16000000 | clang | 0.005170, 0.005216, 0.005318, 0.005001, 0.005280, 0.004880, 0.004859, 0.004978, 0.005160 | 0.004859 | 0.005160 | 0.005318 | 2.588e-08 |
| literal_search | 16000000 | rust | 0.005139, 0.005105, 0.005111, 0.005180, 0.005245, 0.005107, 0.005813, 0.005260, 0.005487 | 0.005105 | 0.005180 | 0.005813 | 4.966e-08 |
| literal_search | 64000000 | talma | 0.024457, 0.024248, 0.026560, 0.025770, 0.026466, 0.025351, 0.024425, 0.025916, 0.024915 | 0.024248 | 0.025351 | 0.026560 | 6.959e-07 |
| literal_search | 64000000 | talma-parent | 0.024882, 0.024480, 0.025615, 0.025513, 0.023959, 0.024353, 0.023070, 0.024140, 0.024427 | 0.023070 | 0.024427 | 0.025615 | 5.455e-07 |
| literal_search | 64000000 | c0 | 0.055884, 0.055917, 0.058331, 0.058782, 0.055808, 0.056113, 0.058270, 0.059413, 0.058046 | 0.055808 | 0.058046 | 0.059413 | 1.855e-06 |
| literal_search | 64000000 | c2 | 0.024408, 0.022979, 0.023378, 0.023683, 0.025609, 0.023903, 0.023703, 0.024493, 0.024826 | 0.022979 | 0.023903 | 0.025609 | 5.779e-07 |
| literal_search | 64000000 | clang | 0.017192, 0.016711, 0.017884, 0.016425, 0.018280, 0.016558, 0.018883, 0.017405, 0.017740 | 0.016425 | 0.017405 | 0.018883 | 6.084e-07 |
| literal_search | 64000000 | rust | 0.017981, 0.017249, 0.017148, 0.017984, 0.018333, 0.018169, 0.017562, 0.017408, 0.017897 | 0.017148 | 0.017897 | 0.018333 | 1.568e-07 |
| literal_search | 256000000 | talma | 0.094468, 0.100356, 0.098898, 0.095950, 0.094927, 0.096715, 0.097787, 0.099932, 0.095525 | 0.094468 | 0.096715 | 0.100356 | 4.209e-06 |
| literal_search | 256000000 | talma-parent | 0.099965, 0.096071, 0.099216, 0.094443, 0.097667, 0.097817, 0.094992, 0.099543, 0.096675 | 0.094443 | 0.097667 | 0.099965 | 3.505e-06 |
| literal_search | 256000000 | c0 | 0.229313, 0.229405, 0.221761, 0.228704, 0.229863, 0.228938, 0.220951, 0.221747, 0.220242 | 0.220242 | 0.228704 | 0.229863 | 1.634e-05 |
| literal_search | 256000000 | c2 | 0.091108, 0.091015, 0.091117, 0.091041, 0.090925, 0.090519, 0.090629, 0.091313, 0.094690 | 0.090519 | 0.091041 | 0.094690 | 1.429e-06 |
| literal_search | 256000000 | clang | 0.072230, 0.077514, 0.063927, 0.065349, 0.065635, 0.065055, 0.074706, 0.066247, 0.075691 | 0.063927 | 0.066247 | 0.077514 | 2.562e-05 |
| literal_search | 256000000 | rust | 0.068227, 0.068042, 0.067777, 0.068066, 0.069669, 0.077312, 0.069068, 0.068096, 0.075149 | 0.067777 | 0.068227 | 0.077312 | 1.111e-05 |
| dir_walk | 1024 | talma | 0.001950, 0.001943, 0.001902, 0.001878, 0.001651, 0.001631, 0.001633, 0.001625, 0.001625 | 0.001625 | 0.001651 | 0.001950 | 2.053e-08 |
| dir_walk | 1024 | talma-parent | 0.001760, 0.001988, 0.001643, 0.001608, 0.001602, 0.001610, 0.001569, 0.001480, 0.001606 | 0.001480 | 0.001608 | 0.001988 | 1.883e-08 |
| dir_walk | 1024 | c0 | 0.001897, 0.001839, 0.001661, 0.001617, 0.001609, 0.001598, 0.001620, 0.001543, 0.001497 | 0.001497 | 0.001617 | 0.001897 | 1.533e-08 |
| dir_walk | 1024 | c2 | 0.001597, 0.001594, 0.001589, 0.001641, 0.001620, 0.001604, 0.001587, 0.001586, 0.001617 | 0.001586 | 0.001597 | 0.001641 | 3.090e-10 |
| dir_walk | 1024 | clang | 0.001600, 0.001602, 0.001614, 0.001593, 0.001595, 0.001594, 0.001596, 0.001666, 0.001597 | 0.001593 | 0.001597 | 0.001666 | 4.811e-10 |
| dir_walk | 1024 | rust | 0.001780, 0.001699, 0.001659, 0.001781, 0.001779, 0.001805, 0.001775, 0.001767, 0.001776 | 0.001659 | 0.001776 | 0.001805 | 1.960e-09 |
| dir_walk | 4096 | talma | 0.003232, 0.004150, 0.003234, 0.003239, 0.003814, 0.003506, 0.003227, 0.003261, 0.003216 | 0.003216 | 0.003239 | 0.004150 | 1.001e-07 |
| dir_walk | 4096 | talma-parent | 0.003232, 0.003470, 0.003291, 0.003280, 0.003525, 0.003247, 0.003211, 0.003223, 0.003245 | 0.003211 | 0.003247 | 0.003525 | 1.158e-08 |
| dir_walk | 4096 | c0 | 0.003242, 0.003235, 0.003294, 0.003236, 0.003211, 0.003279, 0.003338, 0.003265, 0.003340 | 0.003211 | 0.003265 | 0.003340 | 1.871e-09 |
| dir_walk | 4096 | c2 | 0.003208, 0.003176, 0.003190, 0.003230, 0.003204, 0.003196, 0.003224, 0.003090, 0.003091 | 0.003090 | 0.003196 | 0.003230 | 2.464e-09 |
| dir_walk | 4096 | clang | 0.003231, 0.003243, 0.003246, 0.003230, 0.003235, 0.003248, 0.003328, 0.003117, 0.003244 | 0.003117 | 0.003243 | 0.003328 | 2.560e-09 |
| dir_walk | 4096 | rust | 0.003708, 0.003801, 0.003735, 0.003671, 0.003641, 0.003531, 0.003650, 0.003655, 0.003709 | 0.003531 | 0.003671 | 0.003801 | 4.953e-09 |
| dir_walk | 16384 | talma | 0.013713, 0.012482, 0.010327, 0.009963, 0.010051, 0.009796, 0.010266, 0.010051, 0.015263 | 0.009796 | 0.010266 | 0.015263 | 3.567e-06 |
| dir_walk | 16384 | talma-parent | 0.009652, 0.009987, 0.009679, 0.010198, 0.009880, 0.010129, 0.010070, 0.009746, 0.009986 | 0.009652 | 0.009986 | 0.010198 | 3.487e-08 |
| dir_walk | 16384 | c0 | 0.010077, 0.009745, 0.009728, 0.010055, 0.009929, 0.009737, 0.009693, 0.009664, 0.009964 | 0.009664 | 0.009745 | 0.010077 | 2.337e-08 |
| dir_walk | 16384 | c2 | 0.009681, 0.009696, 0.009658, 0.009524, 0.009417, 0.009349, 0.009389, 0.009362, 0.009384 | 0.009349 | 0.009417 | 0.009696 | 1.901e-08 |
| dir_walk | 16384 | clang | 0.009852, 0.009796, 0.009716, 0.009889, 0.010048, 0.010105, 0.009777, 0.009972, 0.010206 | 0.009716 | 0.009889 | 0.010206 | 2.416e-08 |
| dir_walk | 16384 | rust | 0.011436, 0.011186, 0.011176, 0.011337, 0.011486, 0.011331, 0.011152, 0.011497, 0.011099 | 0.011099 | 0.011331 | 0.011497 | 2.055e-08 |
| json_filter | 100000 | talma | 0.004142, 0.004005, 0.003890, 0.003912, 0.003899, 0.004064, 0.003956, 0.003924, 0.003820 | 0.003820 | 0.003924 | 0.004142 | 8.635e-09 |
| json_filter | 100000 | talma-parent | 0.004035, 0.004192, 0.004011, 0.004097, 0.004206, 0.004098, 0.004030, 0.003872, 0.004030 | 0.003872 | 0.004035 | 0.004206 | 9.068e-09 |
| json_filter | 100000 | c0 | 0.015974, 0.016328, 0.016036, 0.015903, 0.016081, 0.016099, 0.016204, 0.016035, 0.016030 | 0.015903 | 0.016036 | 0.016328 | 1.402e-08 |
| json_filter | 100000 | c2 | 0.005176, 0.005371, 0.005144, 0.005412, 0.005384, 0.005183, 0.005089, 0.005073, 0.005466 | 0.005073 | 0.005183 | 0.005466 | 2.041e-08 |
| json_filter | 100000 | clang | 0.003529, 0.003513, 0.003509, 0.003506, 0.003527, 0.003533, 0.003535, 0.003854, 0.003566 | 0.003506 | 0.003529 | 0.003854 | 1.083e-08 |
| json_filter | 100000 | rust | 0.003541, 0.003505, 0.004415, 0.003467, 0.003534, 0.003676, 0.003677, 0.003614, 0.003563 | 0.003467 | 0.003563 | 0.004415 | 7.479e-08 |
| json_filter | 400000 | talma | 0.013494, 0.013200, 0.013523, 0.013999, 0.013023, 0.013089, 0.013105, 0.013322, 0.013837 | 0.013023 | 0.013322 | 0.013999 | 1.051e-07 |
| json_filter | 400000 | talma-parent | 0.013286, 0.013159, 0.013688, 0.014097, 0.013387, 0.013209, 0.013406, 0.013269, 0.013634 | 0.013159 | 0.013387 | 0.014097 | 7.963e-08 |
| json_filter | 400000 | c0 | 0.061782, 0.060258, 0.061664, 0.060067, 0.061590, 0.059935, 0.059634, 0.061289, 0.059980 | 0.059634 | 0.060258 | 0.061782 | 6.749e-07 |
| json_filter | 400000 | c2 | 0.018703, 0.018016, 0.017964, 0.017939, 0.018496, 0.018186, 0.018257, 0.018541, 0.018187 | 0.017939 | 0.018187 | 0.018703 | 6.574e-08 |
| json_filter | 400000 | clang | 0.011265, 0.011613, 0.011741, 0.011617, 0.011677, 0.011417, 0.012454, 0.011615, 0.011630 | 0.011265 | 0.011617 | 0.012454 | 9.538e-08 |
| json_filter | 400000 | rust | 0.011133, 0.011378, 0.011235, 0.011504, 0.011468, 0.011429, 0.011847, 0.011773, 0.011514 | 0.011133 | 0.011468 | 0.011847 | 4.619e-08 |
| json_filter | 1600000 | talma | 0.050825, 0.050697, 0.050792, 0.050266, 0.050243, 0.050346, 0.051470, 0.049802, 0.051554 | 0.049802 | 0.050697 | 0.051554 | 2.961e-07 |
| json_filter | 1600000 | talma-parent | 0.050618, 0.052006, 0.050837, 0.051053, 0.052522, 0.051146, 0.051364, 0.051908, 0.051308 | 0.050618 | 0.051308 | 0.052522 | 3.338e-07 |
| json_filter | 1600000 | c0 | 0.243311, 0.240020, 0.239795, 0.244747, 0.243059, 0.246926, 0.241405, 0.242092, 0.238960 | 0.238960 | 0.242092 | 0.246926 | 5.827e-06 |
| json_filter | 1600000 | c2 | 0.069769, 0.069959, 0.069622, 0.070392, 0.069906, 0.071446, 0.070014, 0.069132, 0.070504 | 0.069132 | 0.069959 | 0.071446 | 3.775e-07 |
| json_filter | 1600000 | clang | 0.044676, 0.043563, 0.045088, 0.044940, 0.045111, 0.045665, 0.044629, 0.045194, 0.045466 | 0.043563 | 0.045088 | 0.045665 | 3.310e-07 |
| json_filter | 1600000 | rust | 0.043087, 0.045059, 0.043804, 0.044710, 0.043513, 0.043604, 0.043013, 0.043328, 0.044286 | 0.043013 | 0.043604 | 0.045059 | 4.573e-07 |
| expr_interp | 500000 | talma | 0.005678, 0.005495, 0.005551, 0.005818, 0.005360, 0.005315, 0.005455, 0.005591, 0.005332 | 0.005315 | 0.005495 | 0.005818 | 2.520e-08 |
| expr_interp | 500000 | talma-parent | 0.005481, 0.006106, 0.005661, 0.005612, 0.005378, 0.005322, 0.005321, 0.005357, 0.006202 | 0.005321 | 0.005481 | 0.006202 | 9.997e-08 |
| expr_interp | 500000 | c0 | 0.011030, 0.011245, 0.010922, 0.011218, 0.011693, 0.010930, 0.011477, 0.011336, 0.011338 | 0.010922 | 0.011245 | 0.011693 | 5.799e-08 |
| expr_interp | 500000 | c2 | 0.005863, 0.006124, 0.006583, 0.006794, 0.006156, 0.005923, 0.005864, 0.005843, 0.007467 | 0.005843 | 0.006124 | 0.007467 | 2.743e-07 |
| expr_interp | 500000 | clang | 0.005902, 0.005891, 0.006060, 0.005991, 0.006159, 0.006020, 0.005901, 0.005961, 0.006730 | 0.005891 | 0.005991 | 0.006730 | 6.145e-08 |
| expr_interp | 500000 | rust | 0.005972, 0.006047, 0.006288, 0.006236, 0.006218, 0.006306, 0.006452, 0.006690, 0.006439 | 0.005972 | 0.006288 | 0.006690 | 4.187e-08 |
| expr_interp | 2000000 | talma | 0.022885, 0.019723, 0.020334, 0.021313, 0.022090, 0.021111, 0.019850, 0.020805, 0.019512 | 0.019512 | 0.020805 | 0.022885 | 1.143e-06 |
| expr_interp | 2000000 | talma-parent | 0.020644, 0.021249, 0.018956, 0.019927, 0.018708, 0.020194, 0.020538, 0.019145, 0.020511 | 0.018708 | 0.020194 | 0.021249 | 6.730e-07 |
| expr_interp | 2000000 | c0 | 0.042247, 0.042235, 0.041691, 0.043555, 0.042872, 0.042295, 0.043199, 0.042431, 0.041097 | 0.041097 | 0.042295 | 0.043555 | 4.954e-07 |
| expr_interp | 2000000 | c2 | 0.022526, 0.021986, 0.022143, 0.021937, 0.022402, 0.026216, 0.022700, 0.022798, 0.022535 | 0.021937 | 0.022526 | 0.026216 | 1.536e-06 |
| expr_interp | 2000000 | clang | 0.022746, 0.022793, 0.021781, 0.022082, 0.024766, 0.023298, 0.023064, 0.022974, 0.022314 | 0.021781 | 0.022793 | 0.024766 | 6.626e-07 |
| expr_interp | 2000000 | rust | 0.022015, 0.023265, 0.023159, 0.025587, 0.023765, 0.023548, 0.023333, 0.023391, 0.022190 | 0.022015 | 0.023333 | 0.025587 | 9.320e-07 |
| expr_interp | 8000000 | talma | 0.081214, 0.079978, 0.081500, 0.081032, 0.080699, 0.081810, 0.080291, 0.081159, 0.079291 | 0.079291 | 0.081032 | 0.081810 | 5.645e-07 |
| expr_interp | 8000000 | talma-parent | 0.083106, 0.081270, 0.078384, 0.081087, 0.081292, 0.081691, 0.081389, 0.080923, 0.078957 | 0.078384 | 0.081270 | 0.083106 | 1.796e-06 |
| expr_interp | 8000000 | c0 | 0.166343, 0.166359, 0.164892, 0.165219, 0.165277, 0.164820, 0.168173, 0.167010, 0.165745 | 0.164820 | 0.165745 | 0.168173 | 1.089e-06 |
| expr_interp | 8000000 | c2 | 0.091430, 0.091504, 0.090775, 0.092646, 0.090728, 0.091028, 0.088946, 0.089769, 0.089500 | 0.088946 | 0.090775 | 0.092646 | 1.163e-06 |
| expr_interp | 8000000 | clang | 0.088404, 0.089603, 0.089999, 0.089218, 0.089163, 0.089771, 0.090316, 0.092342, 0.090300 | 0.088404 | 0.089771 | 0.092342 | 1.073e-06 |
| expr_interp | 8000000 | rust | 0.089985, 0.091140, 0.090259, 0.090623, 0.091918, 0.092060, 0.090362, 0.090796, 0.090125 | 0.089985 | 0.090623 | 0.092060 | 5.098e-07 |
| sort_map | 200000 | talma | 0.008681, 0.008296, 0.008449, 0.008150, 0.008849, 0.008017, 0.009198, 0.008349, 0.008129 | 0.008017 | 0.008349 | 0.009198 | 1.318e-07 |
| sort_map | 200000 | talma-parent | 0.008657, 0.008476, 0.008737, 0.008940, 0.008669, 0.008145, 0.008385, 0.008470, 0.008165 | 0.008145 | 0.008476 | 0.008940 | 6.151e-08 |
| sort_map | 200000 | c0 | 0.020745, 0.020657, 0.020462, 0.020515, 0.021079, 0.020439, 0.021083, 0.020910, 0.020846 | 0.020439 | 0.020745 | 0.021083 | 5.528e-08 |
| sort_map | 200000 | c2 | 0.013477, 0.013563, 0.013600, 0.013587, 0.013785, 0.013496, 0.013149, 0.013298, 0.013494 | 0.013149 | 0.013496 | 0.013785 | 2.967e-08 |
| sort_map | 200000 | clang | 0.012393, 0.012279, 0.012643, 0.012393, 0.012548, 0.012315, 0.012577, 0.012708, 0.012505 | 0.012279 | 0.012505 | 0.012708 | 1.953e-08 |
| sort_map | 200000 | rust | 0.007403, 0.007202, 0.007231, 0.007802, 0.007262, 0.007204, 0.007194, 0.007624, 0.007428 | 0.007194 | 0.007262 | 0.007802 | 4.148e-08 |
| sort_map | 800000 | talma | 0.038645, 0.037390, 0.037445, 0.038063, 0.038248, 0.038441, 0.034831, 0.034680, 0.039095 | 0.034680 | 0.038063 | 0.039095 | 2.295e-06 |
| sort_map | 800000 | talma-parent | 0.036260, 0.037904, 0.038702, 0.034808, 0.037374, 0.037398, 0.037740, 0.038497, 0.036668 | 0.034808 | 0.037398 | 0.038702 | 1.294e-06 |
| sort_map | 800000 | c0 | 0.085914, 0.085934, 0.085873, 0.090238, 0.089440, 0.089804, 0.088521, 0.086077, 0.087451 | 0.085873 | 0.087451 | 0.090238 | 2.990e-06 |
| sort_map | 800000 | c2 | 0.056232, 0.056748, 0.055791, 0.055541, 0.055803, 0.057235, 0.055749, 0.057686, 0.055647 | 0.055541 | 0.055803 | 0.057686 | 5.339e-07 |
| sort_map | 800000 | clang | 0.052069, 0.051192, 0.051243, 0.050936, 0.052976, 0.053173, 0.052831, 0.052940, 0.053137 | 0.050936 | 0.052831 | 0.053173 | 7.628e-07 |
| sort_map | 800000 | rust | 0.033281, 0.030949, 0.030935, 0.033333, 0.030914, 0.033241, 0.030985, 0.033088, 0.030921 | 0.030914 | 0.030985 | 0.033333 | 1.305e-06 |
| sort_map | 3200000 | talma | 0.174184, 0.172460, 0.191683, 0.177272, 0.195001, 0.174652, 0.173180, 0.174114, 0.193904 | 0.172460 | 0.174652 | 0.195001 | 8.423e-05 |
| sort_map | 3200000 | talma-parent | 0.195163, 0.173950, 0.174098, 0.173504, 0.194073, 0.193644, 0.173780, 0.173797, 0.173988 | 0.173504 | 0.173988 | 0.195163 | 9.301e-05 |
| sort_map | 3200000 | c0 | 0.394643, 0.392239, 0.393844, 0.392728, 0.391939, 0.404335, 0.393422, 0.403950, 0.391733 | 0.391733 | 0.393422 | 0.404335 | 2.249e-05 |
| sort_map | 3200000 | c2 | 0.256860, 0.258838, 0.258261, 0.259178, 0.249929, 0.255941, 0.252241, 0.255226, 0.253288 | 0.249929 | 0.255941 | 0.259178 | 8.995e-06 |
| sort_map | 3200000 | clang | 0.246332, 0.231564, 0.241396, 0.238715, 0.237023, 0.231892, 0.243424, 0.246164, 0.240423 | 0.231564 | 0.240423 | 0.246332 | 2.648e-05 |
| sort_map | 3200000 | rust | 0.157345, 0.156895, 0.157769, 0.157877, 0.167576, 0.167759, 0.157471, 0.158569, 0.157556 | 0.156895 | 0.157769 | 0.167759 | 1.756e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007302 | 0.007250 | -0.000052 | -0.71% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024427 | 0.025351 | 0.000924 | +3.78% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.097667 | 0.096715 | -0.000952 | -0.97% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001608 | 0.001651 | 0.000043 | +2.67% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003247 | 0.003239 | -0.000008 | -0.25% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009986 | 0.010266 | 0.000280 | +2.80% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.004035 | 0.003924 | -0.000111 | -2.75% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013387 | 0.013322 | -0.000065 | -0.49% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051308 | 0.050697 | -0.000611 | -1.19% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005481 | 0.005495 | 0.000014 | +0.26% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020194 | 0.020805 | 0.000611 | +3.03% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081270 | 0.081032 | -0.000238 | -0.29% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008476 | 0.008349 | -0.000127 | -1.50% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.037398 | 0.038063 | 0.000665 | +1.78% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.173988 | 0.174652 | 0.000664 | +0.38% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.50x; 64000000->256000000: 3.82x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.96x; 4096->16384: 3.17x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.40x; 400000->1600000: 3.81x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.79x; 2000000->8000000: 3.89x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.56x; 800000->3200000: 4.59x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251508 | 252008 | 252000 | 252004 | 252368 |
| dir_walk | 16384 | 22300 | 22300 | 22300 | 22300 | 22300 | 22304 |
| json_filter | 1600000 | 107228 | 107296 | 107552 | 107552 | 107552 | 108136 |
| expr_interp | 8000000 | 501508 | 501504 | 501760 | 502068 | 501744 | 502360 |
| sort_map | 3200000 | 26508 | 26440 | 26740 | 26760 | 27060 | 27348 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 55296 | 55288 | -8 |
| dir_walk | 321920 | 321912 | -8 | 82720 | 78608 | -4112 |
| json_filter | 28712 | 28704 | -8 | 55256 | 51160 | -4096 |
| expr_interp | 23576 | 23568 | -8 | 50784 | 50776 | -8 |
| sort_map | 23592 | 23584 | -8 | 51072 | 51064 | -8 |

## Safe peers

Separate production safe-peer profile for the same five workloads and deterministic inputs: safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic Rust using `Vec`, slices, iterators, and standard collections with `#![forbid(unsafe_code)]`. C peers are unchanged and shared with the raw profile. The raw profile remains the compiler diagnostic; the safe profile is the product target.

## Safe peer conditions

| item | value |
|---|---|
| collections root | `collections/lib` |
| collections tree sha256 | `83d7735b80b09023ad25ab9a3985952d4ba08238f7fe2c13346d1832d5914530` |
| safe Talma include roots | `-I stdlib/lib -I collections/lib` |
| safe Rust flags | `-O` |
| safe output equality | raw stdout of talma-safe, rust-safe, talma, talma-parent, c0, c2, clang, and rust compared with `cmp` before timing (eight-way byte-equal) |
| profile contract | raw profile = raw unchecked kernels (gcc -O2, clang -O2, raw Rust rustc -O, raw Talma) is the compiler diagnostic; safe profile = safe idiomatic Talma and safe idiomatic Rust with C peers unchanged is the product target; safety tax = safe/raw median ratios |

## Safe source identity

| workload | language | source | sha256 |
|---|---|---|---|
| literal_search | talma-safe | `benchmarks/workloads/literal_search/safe/literal_search.talma` | `3888d939c885a062a464febed6636c0b2c587a2edeae228fd352cc0c35c612ca` |
| literal_search | rust-safe | `benchmarks/workloads/literal_search/safe/literal_search.rs` | `4f6b33c3bf07dae8dc458113ab1bbfc267e2168f907ac992a08c9caea593924c` |
| literal_search | c-shared | `benchmarks/workloads/literal_search/literal_search.c` | `084c5c316bdf15ef3f0b84298be1b3ec91d2cb55b552a1ee2d1506ebf2ca2de9` |
| dir_walk | talma-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.talma` | `8912a041f775c086d92f2e40bf2843d88893fe119ed5978993b5ed8a57f28f14` |
| dir_walk | rust-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.rs` | `75bdabafc865fdb7e65a7097629cdbac68b2f87a824edb05b36ac6f0969b7db6` |
| dir_walk | c-shared | `benchmarks/workloads/dir_walk/dir_walk.c` | `ed74f71ee4537ed5aeb66c057c260832f2e708b0ab2b7ee535c658d957e2c8f2` |
| json_filter | talma-safe | `benchmarks/workloads/json_filter/safe/json_filter.talma` | `a806a361249925fd7407dd2c88d4616c030d1502276872863d0f9e55fa401ea7` |
| json_filter | rust-safe | `benchmarks/workloads/json_filter/safe/json_filter.rs` | `5d7532dfb88edd2e39e3ebdf30565bfb5d6ba989ed02cea2b1319337adc16d8d` |
| json_filter | c-shared | `benchmarks/workloads/json_filter/json_filter.c` | `eb935560503fe948a259214abd2e327c408fa60fdac69efcf13799f2fdcbaa07` |
| expr_interp | talma-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.talma` | `7c42ff6a9066d458b5a3f92d78a6138e63e0659372e585385d4dcdd7bb78fddc` |
| expr_interp | rust-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.rs` | `2b6749a50821309abeaa55d619d75e84ee7f5ee14da6f6afd2c7c5baa8cdb187` |
| expr_interp | c-shared | `benchmarks/workloads/expr_interp/expr_interp.c` | `14708439d23245dec00b1bae7433e8787000775cc38757edf3441c76d9500669` |
| sort_map | talma-safe | `benchmarks/workloads/sort_map/safe/sort_map.talma` | `f0c1fb9175aa5829317bed6e4cfdc0c8335c846b36b5f0c62d0dd3c1affd66b7` |
| sort_map | rust-safe | `benchmarks/workloads/sort_map/safe/sort_map.rs` | `f0642c9ada6a25eb3ccbfd01081f9c87404451b2b633e256d393e1d3804bccff` |
| sort_map | c-shared | `benchmarks/workloads/sort_map/sort_map.c` | `8bb010d47dae978ea1b6a2733141045b084c1895afe7b8c586e38c9ded83a442` |

The parent tree contains all ten safe Talma and safe Rust sources, and none of those sources changed in this tier. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.037789 | 0.089296 | 0.091041 | 0.066247 | 0.42x | 0.57x | 0.42x | 0.39x | 1.31x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010527 | 0.011244 | 0.009417 | 0.009889 | 1.12x | 1.06x | 0.94x | 1.03x | 0.99x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.125199 | 0.053416 | 0.069959 | 0.045088 | 1.79x | 2.78x | 2.34x | 2.47x | 1.23x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.098204 | 0.097574 | 0.090775 | 0.089771 | 1.08x | 1.09x | 1.01x | 1.21x | 1.08x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.311703 | 0.261284 | 0.255941 | 0.240423 | 1.22x | 1.30x | 1.19x | 1.78x | 1.66x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.003224 | 0.003522 | 0.004178 | 9.414e-08 | 0.006078 | 0.006828 | 0.008742 | 6.109e-07 | 0.53x | 0.68x | 0.52x | 0.49x | 1.32x |
| 64000000 | 0.007605 | 0.007859 | 0.011418 | 1.961e-06 | 0.020713 | 0.021760 | 0.024756 | 1.358e-06 | 0.33x | 0.45x | 0.36x | 0.31x | 1.22x |
| 256000000 | 0.036386 | 0.037789 | 0.041860 | 2.422e-06 | 0.084324 | 0.089296 | 0.100171 | 2.542e-05 | 0.42x | 0.57x | 0.42x | 0.39x | 1.31x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001530 | 0.001644 | 0.001660 | 1.416e-09 | 0.001687 | 0.001775 | 0.001832 | 1.339e-09 | 1.03x | 1.03x | 0.93x | 1.00x | 1.00x |
| 4096 | 0.003383 | 0.003391 | 0.003641 | 6.534e-09 | 0.003636 | 0.003702 | 0.003906 | 6.419e-09 | 1.06x | 1.05x | 0.92x | 1.05x | 1.01x |
| 16384 | 0.010230 | 0.010527 | 0.010707 | 2.200e-08 | 0.011002 | 0.011244 | 0.011677 | 4.010e-08 | 1.12x | 1.06x | 0.94x | 1.03x | 0.99x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.008575 | 0.008807 | 0.009144 | 2.826e-08 | 0.004131 | 0.004142 | 0.004459 | 1.091e-08 | 1.70x | 2.50x | 2.13x | 2.24x | 1.16x |
| 400000 | 0.032315 | 0.032567 | 0.032895 | 3.029e-08 | 0.013785 | 0.014170 | 0.014914 | 1.401e-07 | 1.79x | 2.80x | 2.30x | 2.44x | 1.24x |
| 1600000 | 0.123851 | 0.125199 | 0.125977 | 4.437e-07 | 0.052610 | 0.053416 | 0.053845 | 1.269e-07 | 1.79x | 2.78x | 2.34x | 2.47x | 1.23x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.006403 | 0.006661 | 0.008178 | 3.065e-07 | 0.006454 | 0.006569 | 0.007473 | 1.409e-07 | 1.09x | 1.11x | 1.01x | 1.21x | 1.04x |
| 2000000 | 0.023718 | 0.024963 | 0.025581 | 4.019e-07 | 0.023246 | 0.024599 | 0.025851 | 5.498e-07 | 1.11x | 1.10x | 1.01x | 1.20x | 1.05x |
| 8000000 | 0.096985 | 0.098204 | 0.100174 | 9.304e-07 | 0.096522 | 0.097574 | 0.098388 | 3.964e-07 | 1.08x | 1.09x | 1.01x | 1.21x | 1.08x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.010055 | 0.011803 | 0.012905 | 6.852e-07 | 0.013022 | 0.013567 | 0.013869 | 4.739e-08 | 0.87x | 0.94x | 0.87x | 1.41x | 1.87x |
| 800000 | 0.047889 | 0.049206 | 0.055604 | 8.734e-06 | 0.054587 | 0.055775 | 0.060427 | 2.823e-06 | 0.88x | 0.93x | 0.88x | 1.29x | 1.80x |
| 3200000 | 0.266381 | 0.311703 | 0.329575 | 6.496e-04 | 0.257685 | 0.261284 | 0.264397 | 5.019e-06 | 1.22x | 1.30x | 1.19x | 1.78x | 1.66x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.003508, 0.004145, 0.003702, 0.003403, 0.003522, 0.003523, 0.003481, 0.004178, 0.003224 | 0.003224 | 0.003522 | 0.004178 | 9.414e-08 |
| literal_search | 16000000 | rust-safe | 0.006078, 0.006246, 0.006600, 0.006998, 0.008742, 0.007424, 0.007005, 0.006828, 0.006118 | 0.006078 | 0.006828 | 0.008742 | 6.109e-07 |
| literal_search | 64000000 | talma-safe | 0.008371, 0.007986, 0.007826, 0.007789, 0.007859, 0.007810, 0.011022, 0.007605, 0.011418 | 0.007605 | 0.007859 | 0.011418 | 1.961e-06 |
| literal_search | 64000000 | rust-safe | 0.020713, 0.021993, 0.020896, 0.020768, 0.021760, 0.024756, 0.021963, 0.021685, 0.022439 | 0.020713 | 0.021760 | 0.024756 | 1.358e-06 |
| literal_search | 256000000 | talma-safe | 0.041860, 0.036588, 0.037671, 0.037789, 0.039509, 0.038139, 0.037613, 0.036386, 0.038181 | 0.036386 | 0.037789 | 0.041860 | 2.422e-06 |
| literal_search | 256000000 | rust-safe | 0.098283, 0.087697, 0.089159, 0.088533, 0.091607, 0.089296, 0.100171, 0.084324, 0.096281 | 0.084324 | 0.089296 | 0.100171 | 2.542e-05 |
| dir_walk | 1024 | talma-safe | 0.001530, 0.001660, 0.001652, 0.001644, 0.001637, 0.001636, 0.001660, 0.001646, 0.001635 | 0.001530 | 0.001644 | 0.001660 | 1.416e-09 |
| dir_walk | 1024 | rust-safe | 0.001687, 0.001832, 0.001775, 0.001775, 0.001803, 0.001779, 0.001771, 0.001759, 0.001767 | 0.001687 | 0.001775 | 0.001832 | 1.339e-09 |
| dir_walk | 4096 | talma-safe | 0.003413, 0.003389, 0.003488, 0.003485, 0.003641, 0.003388, 0.003391, 0.003383, 0.003391 | 0.003383 | 0.003391 | 0.003641 | 6.534e-09 |
| dir_walk | 4096 | rust-safe | 0.003906, 0.003702, 0.003654, 0.003703, 0.003701, 0.003708, 0.003636, 0.003673, 0.003812 | 0.003636 | 0.003702 | 0.003906 | 6.419e-09 |
| dir_walk | 16384 | talma-safe | 0.010561, 0.010707, 0.010532, 0.010303, 0.010527, 0.010230, 0.010304, 0.010495, 0.010583 | 0.010230 | 0.010527 | 0.010707 | 2.200e-08 |
| dir_walk | 16384 | rust-safe | 0.011154, 0.011381, 0.011548, 0.011188, 0.011002, 0.011244, 0.011677, 0.011402, 0.011177 | 0.011002 | 0.011244 | 0.011677 | 4.010e-08 |
| json_filter | 100000 | talma-safe | 0.008896, 0.008807, 0.008625, 0.008597, 0.008810, 0.008708, 0.008575, 0.008826, 0.009144 | 0.008575 | 0.008807 | 0.009144 | 2.826e-08 |
| json_filter | 100000 | rust-safe | 0.004140, 0.004459, 0.004281, 0.004142, 0.004131, 0.004131, 0.004134, 0.004158, 0.004149 | 0.004131 | 0.004142 | 0.004459 | 1.091e-08 |
| json_filter | 400000 | talma-safe | 0.032656, 0.032514, 0.032356, 0.032401, 0.032595, 0.032567, 0.032895, 0.032315, 0.032705 | 0.032315 | 0.032567 | 0.032895 | 3.029e-08 |
| json_filter | 400000 | rust-safe | 0.014170, 0.014531, 0.013980, 0.014110, 0.013785, 0.014591, 0.013925, 0.014914, 0.014730 | 0.013785 | 0.014170 | 0.014914 | 1.401e-07 |
| json_filter | 1600000 | talma-safe | 0.124363, 0.125803, 0.125199, 0.125490, 0.124639, 0.124670, 0.125977, 0.125408, 0.123851 | 0.123851 | 0.125199 | 0.125977 | 4.437e-07 |
| json_filter | 1600000 | rust-safe | 0.053845, 0.053755, 0.053219, 0.053735, 0.052610, 0.053382, 0.053416, 0.053635, 0.053329 | 0.052610 | 0.053416 | 0.053845 | 1.269e-07 |
| expr_interp | 500000 | talma-safe | 0.006641, 0.006765, 0.006464, 0.006414, 0.006403, 0.006661, 0.007214, 0.007359, 0.008178 | 0.006403 | 0.006661 | 0.008178 | 3.065e-07 |
| expr_interp | 500000 | rust-safe | 0.007473, 0.007037, 0.006483, 0.006464, 0.006454, 0.006454, 0.007306, 0.006778, 0.006569 | 0.006454 | 0.006569 | 0.007473 | 1.409e-07 |
| expr_interp | 2000000 | talma-safe | 0.023935, 0.024292, 0.024963, 0.025171, 0.024699, 0.023718, 0.025063, 0.025581, 0.025569 | 0.023718 | 0.024963 | 0.025581 | 4.019e-07 |
| expr_interp | 2000000 | rust-safe | 0.025074, 0.023942, 0.023625, 0.024599, 0.024596, 0.025851, 0.023246, 0.024798, 0.024693 | 0.023246 | 0.024599 | 0.025851 | 5.498e-07 |
| expr_interp | 8000000 | talma-safe | 0.097887, 0.098204, 0.098412, 0.098431, 0.097852, 0.099391, 0.096985, 0.100174, 0.097058 | 0.096985 | 0.098204 | 0.100174 | 9.304e-07 |
| expr_interp | 8000000 | rust-safe | 0.096811, 0.097574, 0.098388, 0.097974, 0.096522, 0.098238, 0.098362, 0.097524, 0.097390 | 0.096522 | 0.097574 | 0.098388 | 3.964e-07 |
| sort_map | 200000 | talma-safe | 0.012905, 0.011803, 0.011950, 0.010055, 0.011363, 0.011631, 0.011604, 0.012718, 0.012699 | 0.010055 | 0.011803 | 0.012905 | 6.852e-07 |
| sort_map | 200000 | rust-safe | 0.013022, 0.013725, 0.013869, 0.013638, 0.013531, 0.013567, 0.013474, 0.013559, 0.013583 | 0.013022 | 0.013567 | 0.013869 | 4.739e-08 |
| sort_map | 800000 | talma-safe | 0.049206, 0.047889, 0.048155, 0.051950, 0.048553, 0.053516, 0.055604, 0.055470, 0.049198 | 0.047889 | 0.049206 | 0.055604 | 8.734e-06 |
| sort_map | 800000 | rust-safe | 0.055775, 0.055264, 0.055713, 0.055027, 0.055999, 0.054587, 0.060427, 0.056331, 0.057728 | 0.054587 | 0.055775 | 0.060427 | 2.823e-06 |
| sort_map | 3200000 | talma-safe | 0.266381, 0.267220, 0.304428, 0.326078, 0.317255, 0.268816, 0.326380, 0.311703, 0.329575 | 0.266381 | 0.311703 | 0.329575 | 6.496e-04 |
| sort_map | 3200000 | rust-safe | 0.257685, 0.261603, 0.258409, 0.259800, 0.262303, 0.263740, 0.258774, 0.261284, 0.264397 | 0.257685 | 0.261284 | 0.264397 | 5.019e-06 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 268508 | 252300 | 252008 | 252000 | 252004 | 251508 | 252368 |
| dir_walk | 16384 | 22308 | 22116 | 22300 | 22300 | 22300 | 22300 | 22304 |
| json_filter | 1600000 | 107308 | 108120 | 107552 | 107552 | 107552 | 107228 | 108136 |
| expr_interp | 8000000 | 501512 | 502344 | 501760 | 502068 | 501744 | 501508 | 502360 |
| sort_map | 3200000 | 26448 | 27280 | 26740 | 26760 | 27060 | 26508 | 27348 |

## Safe recognizer fires

Textual occurrences in the emitted child CLIF for each safe Talma workload; the same child CLIF serves all three sizes. Counts are nonnegative integers.

| workload | tw3-static-app | tw3-static-expect | store.i8x16 | vconst.i8x16 | splat.i8x16 | iadd.i8x16 |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 0 | 0 | 0 | 0 | 0 | 0 |
| dir_walk | 0 | 0 | 0 | 0 | 0 | 0 |
| json_filter | 0 | 0 | 0 | 0 | 0 | 0 |
| expr_interp | 0 | 0 | 0 | 0 | 0 | 0 |
| sort_map | 0 | 0 | 0 | 0 | 0 | 0 |

Instrument limits: these are emitted-CLIF marker and op occurrence counts only; a zero count does not establish zero fires for recognizers without dedicated CLIF markers. The uncounted recognizer set is K44 scalar fallback, K46, K47, K49a/K49n shape specialization, range-check/ule lowering, digit-fuse, wordlit, and onepass shapes. Owner: `next compiler architecture/waist tier or benchmark runner tier`. Trigger: `a recognizer-removal inventory or a named need for per-recognizer fire counts`. No compiler counter is added and compiler source and seed are unchanged.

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
- Safe peers use public stdlib/collections APIs for safe Talma and safe Rust uses `#![forbid(unsafe_code)]`; the C peers are unchanged and shared with the raw profile. Safe timings are child-only in parent mode; the parent safe Talma binary is built for the Binary sizes table only and is not run in parity or timing.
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

## waist-bulk-slice tier record

Tier `waist-bulk-slice` is a compiler/waist and runtime tier on parent `tier/waist-checked-range` at commit `0367fe361e921c28230de5dd38e41f7dd1232cc4`. The tier lands one bounded checked slice/range and bulk-operation contract in the typed core-IR pass above `cmp/emit` (`current/lib/cmp/bounds.talma`, applied after `irbLowerTrapChains` inside the existing top-level-guard activation branch) and implements structural rewrites for checked copy and checked compare only through the pass and existing `current/lib/cmp/emit.talma` lowering; checked scan, fold, and sort remain existing one-guard-per-range stdlib shapes preserved by the contract with no pass rewrite or firing claim. It generalizes the `views-bulk-api` library model into one range contract with one bounds check per range consumed through the existing public stdlib signatures. The pass matches extern bulk symbols `memcpy` and `memcmp` by extern symbol identity (`memchr` is declared but unused), has no user function, module, or path recognizer, and adds no new primitive, intrinsic, recognizer, or workload-specific helper. It removes the interim library-only guard-per-call numeric formatting path in `collections/lib/std/num.talma` by selecting the sign path first, validating the destination width once, reading the buffer data once, and writing the sign and digits with `storeI8` inside the validated range; `collections/lib/std/buffer.talma`, `stdlib/lib/std/view.talma`, and `collections/lib/std/scan.talma` keep their one-check-per-range guards, and the pass lowers the checked copy overlap condition structurally (hoisting base identity so the different-base path skips overlap arithmetic while preserving the equal-base trap, zero-length branch, and `memcpy` order) and lowers the checked-range compare result to a direct equality return while keeping the zero-length branch before `memcmp`; checked scan keeps its existing one-guard-per-range, zero-length branch, and guard-before-bulk shape in `collections/lib/std/scan.talma` without a pass rewrite or firing claim. Named cleanup follow-up F096 records removal of the unused `wbsBiMemchr` constant and scan-recognition header comment in `current/lib/cmp/bounds.talma`. The remaining interim pieces are the Term-IR pass implementation in `current/lib/cmp/bounds.talma` until the typed waist/core-IR extraction tier in Next work item 5; F095 `irbAnyTopGuard` guard-lowering bounded class stays open with owner the next waist core-IR or guard-lowering tier (this tier does not edit `irbAnyTopGuard`); `waist-general-inline` and the assembler `MAX_CALLEE_INSTRUCTIONS = 64` cap remain blocked pending the explicit human bootstrap/self-hosting decision; and recognizers (`K44`, `K46`, `K47`, `K49a`, `K49n`, static-bytes/static-app, range-check/ule, digit-fuse, wordlit, onepass, vector fill) remain with their named one-at-a-time removal tiers. The accepted confirmation gate is the predeclared 24% threshold of baseline combined B self `Ir` (25,653,003 Ir). The actual safe smallest-size preflight reduces combined B self `Ir` from 106,887,512 to 80,823,397 Ir (-26,064,115 Ir, 24.3846%), above the threshold, with `json_filter` the largest row contributor (-26,063,687 Ir); `bufRangeEq` self `Ir` is unchanged at 21,000,035 Ir (0 Ir reduction measured; no compare reduction is claimed); the checked compare lowering fires direct-return CLIF in `bufRangeEq` and the checked compare fixture with 0 Ir reduction measured, accepted as measured, and a future compare-specific tier must show a counterfactual reduction before claiming one; L libc workload-call rows are unchanged (`__memcpy_avx_unaligned_erms` 10,200,059 and `__memcmp_avx2_movbe` 12,175,248 in safe `json_filter`, 0 in the other two safe rows). No target is marked `met`.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,328,069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`). Parent compiler from `/tmp/talma-bulk-slice-parent/current/frozen.clif` (2,287,169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`) and child compiler from `current/frozen.clif` both emit the child seed; the seven-row deterministic Callgrind engine gate passes `delta * 1000 <= parent` with delta 0 on every row and equal parent/child output hashes (controlled-input 4,138,046,596 child output equal to the child seed).

| clif_A sha256 | clif_B sha256 | clif_C sha256 | seed sha256 |
|---|---|---|---|
| `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` |

| metric | parent | child | delta | relative |
|---|---:|---:|---:|---:|
| compiler .text bytes | 490575 | 500655 | 10080 | +2.05% |
| own-source compiler source bytes | 1069374 | 1082634 | 13260 | +1.24% |
| own-source CLIF bytes | 2287169 | 2328069 | 40900 | +1.79% |
| self-compile median wall time (s) | 0.259641 | 0.266028 | 0.006387 | +2.46% |
| self-compile peak RSS (KiB) | 187776 | 190508 | 2732 | +1.45% |
| controlled-input self-compile Ir | 4138046596 | 4138046596 | 0 | +0.0000% |

B-row self `Ir` at the smallest sizes (safe `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`), two-run identical per side:

| row | component | parent self Ir | child self Ir | reduction Ir |
|---|---|---:|---:|---:|
| `safe json_filter` | `bufSetRangeFrom` | 31,500,000 | 24,500,000 | 7,000,000 |
| `safe json_filter` | `bufRangeEq` | 21,000,035 | 21,000,035 | 0 |
| `safe json_filter` | `bufFindByte` | 0 | 0 | 0 |
| `safe json_filter` | `numFormatI64` | 25,047,637 | 18,547,611 | 6,500,026 |
| `safe json_filter` | `numPutDigitsBack` | 29,338,071 | 16,774,410 | 12,563,661 |
| `safe json_filter` | `numParseMagGo` | 164 | 164 | 0 |
| `safe json_filter` | `numParseI64Trap` | 35 | 35 | 0 |
| `safe expr_interp` | `numFormatI64` | 116 | 90 | 26 |
| `safe expr_interp` | `numPutDigitsBack` | 318 | 186 | 132 |
| `safe expr_interp` | `numParseMagGo` | 164 | 164 | 0 |
| `safe expr_interp` | `numParseI64Trap` | 35 | 35 | 0 |
| `safe sort_map` | `numFormatI64` | 180 | 141 | 39 |
| `safe sort_map` | `numPutDigitsBack` | 558 | 327 | 231 |
| `safe sort_map` | `numParseMagGo` | 164 | 164 | 0 |
| `safe sort_map` | `numParseI64Trap` | 35 | 35 | 0 |
| **combined** | | **106,887,512** | **80,823,397** | **26,064,115** |

The `waist-bulk-slice` suite adds positive and fire-on-fault arms for arbitrary-name checked copy/compare fixtures and a preserved scan fixture plus a guard-page canary: guard-before-bulk CLIF block-graph checks with two copy paths `[7, 8]`, compare `[7]`, scan `[6]`, zero-length branch before each bulk call, exit-136 traps, object relocations for `memcpy`/`memcmp`/`memchr`/`exit`, interposer balance (`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`), Valgrind `--leak-check=full --error-exitcode=99 --quiet` clean positive fixtures, and mutation/reorder/guard-removal fire-on-fault arms (copy overlap guard removal, copy return, compare return, scan return, scan reorder, and a compiler-pass short-circuit mutant) whose mutants compile, assemble, link, run, and fail on observed behavior. Existing `views-bulk`, `checked-bulk`, `waist-checked-range`, `ir-bounds`, and legacy arms are preserved; the checked-bulk copy guard path count is updated to `[7, 8]` for the lowered base-identity short-circuit. F094 remains open with the measured safe preflight evidence updated; F095 is unchanged. No timing threshold or CI timing assertion is added.

## Workload Callgrind preflight

Tier `waist-bulk-slice` preflight at the smallest workload sizes with parent `tier/waist-checked-range` at commit `0367fe361e921c28230de5dd38e41f7dd1232cc4`. Parent materialized at `/tmp/talma-bulk-slice-parent` from `git archive tier/waist-checked-range current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-bulk-slice-parent`; both sides use `assembler/target/release/talma_assembler` (7,367,112 bytes, sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223`). Parent compiler was built from `/tmp/talma-bulk-slice-parent/current/frozen.clif` (2,287,169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`) to `/tmp/wbs/preflight/compiler-parent` (645,848 bytes, sha256 `42a682418a4184d200b9b5ad42c7e4179c32ff33217959bd4101291513db047c`); child compiler was built from `current/frozen.clif` (2,328,069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`) to `/tmp/wbs/preflight/compiler-child` (659,384 bytes, sha256 `de9528e73a08fce362d08b98de431b36cd896d137520edc3b3da76e75cbf1e64`). Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled with `assembler/target/release/talma_assembler` and linked with `cc`. Parent used `/tmp/talma-bulk-slice-parent/stdlib/lib`, `/tmp/talma-bulk-slice-parent/collections/lib`, and `/tmp/talma-bulk-slice-parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/wbs/preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/wbs/preflight/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/wbs/preflight/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/wbs/preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes via `ulimit -v 31250000` KiB, 120 s wall cap via `timeout 120`, no CPU cap; compiles use `RLIMIT_AS=4000000000` bytes via `ulimit -v 3906250` KiB and 60 s wall cap. Host/session: `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores; valgrind-3.28.1, callgrind_annotate-3.28.1, rustc 1.99.1, cc 15.2.1; session 2026-12-31 UTC. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| literal_search | raw | 16,000,000 buffer bytes | 198,463,925 | 198,463,925 | 198,463,925 | 198,463,925 | +0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16,000,000 buffer bytes | 19,800,283 | 19,800,283 | 19,799,945 | 19,799,945 | -338 | -0.0017% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 811,506 | 811,506 | 811,506 | 811,506 | +0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,458,809 | 1,458,809 | 1,458,649 | 1,458,649 | -160 | -0.0110% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100,000 JSON records | 69,659,458 | 69,659,458 | 69,659,458 | 69,659,458 | +0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100,000 JSON records | 209,791,724 | 209,791,724 | 183,728,037 | 183,728,037 | -26,063,687 | -12.4236% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500,000 8-instruction groups | 127,647,170 | 127,647,170 | 127,647,170 | 127,647,170 | +0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500,000 8-instruction groups | 209,154,681 | 209,154,681 | 209,154,523 | 209,154,523 | -158 | -0.0001% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200,000 i64 elements | 63,530,805 | 63,530,805 | 63,530,805 | 63,530,805 | +0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200,000 i64 elements | 171,620,361 | 171,620,361 | 171,620,091 | 171,620,091 | -270 | -0.0002% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

## Historical waist-checked-range tier record

Tier `waist-checked-range` is a compiler core-IR tier on parent `tier/views-bulk-api` at commit `46cc986797c51cbf11926aa57a243f53bb9880a4`. It changes `current/lib/cmp/bounds.talma` and `current/lib/cmp/emit.talma`: lowering activates only when some definition body is itself a literal-136 guard `TIf` (`irbAnyTopGuard`). Under that bounded activation class, a guard `TIf` whose trap-in-then arm is a literal-136 noreturn extern exit and whose condition is an `ior` tree of two or more pure nontrapping comparison builtins is lowered in place to an ordered chain of primitive comparison trap branches; `emit` emits the reused trap arm as one shared trap block. A literal-136 disjunction guard nested under a `TLet` or other term in a program with no top-level guard `TIf` is not lowered and keeps the combined `bor` guard with behavior and trap semantics unchanged. No function, module, or path name is consulted, and conjunctions (`iand`), non-136 trap arms, non-pure conditions with calls/loads/stores, and value-position `ior`/`iand` expressions are unchanged. Existing guard lifting, fact propagation, `TLet` reassociation, cost-model inlining, and `;@noinline` behavior are preserved; the pass remains a structural no-op on compiler source and raw workload CLIF.

Destination and interim debt: `irbAnyTopGuard` is a program-shape proxy driven by the +0.10% engine allowance and passes the gate partly by not lowering programs without a top-level guard, including compiler source; do not widen the class without engine-gate evidence. The typed waist core-IR pass owns guard lowering without per-program activation walks. Owner: next waist core-IR / `waist-bulk-slice` or next safe-gap tier touching guard lowering. Trigger: next tier touching guard lowering or a named consumer needing nested guard lowering. Closure criterion: either the waist pass owns guard lowering without the per-program activation walk, or the bounded class is retired with recorded evidence, with nested lowering preserving negative/upper exit-136, in-range behavior, evaluation/store order, fixed point, byte-equal parity, and all seven engine rows `delta * 1000 <= parent`. This tier does not shrink the interim inventory: it adds one bounded activation class on top of the assembler-inlined guard-top class, and compiler source grows 1,056,331 -> 1,069,374 bytes and `.text` 483,263 -> 490,575 bytes. Measured tradeoff: four general nested-activation candidates converged at fixed point (best seed 2,297,207 bytes `e6f42186...`) but all seven engine rows failed the exact allowance (best controlled-input +7,086,782 Ir / +0.1733%, minimum row +0.1284%). The bounded activation class is open debt F095.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,287,169 bytes). Parent compiler built from `/tmp/talma-wcr-parent/current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`): object `3bce2fe95ba2b67372b16af1037fb0d9c1d803657c7f5b819d1c248e9cd163ac`, binary 640,904 bytes sha256 `d78ae7e139a7ad5597c7dab468defc2c0859c04eb97fa56dd81e150afe8ea7ac`. Child compiler built from `current/frozen.clif` with the same assembler (`assembler/target/release/talma_assembler`, 7,367,112 bytes, sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223`): object `83c814210e2413d33ee4bc5376282549b23e2b6cee1f2e43eaad40b8b5f89cec`, binary 645,848 bytes sha256 `42a682418a4184d200b9b5ad42c7e4179c32ff33217959bd4101291513db047c`.

| clif_A sha256 | clif_B sha256 | clif_C sha256 | seed sha256 |
|---|---|---|---|
| `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` | `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` | `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` | `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` |

The deterministic seven-row Callgrind engine gate passes `delta * 1000 <= parent` with equal parent/child output hashes and controlled-input output equal to the child seed: controlled-input self-compile 4,073,402,250 -> 4,073,832,891 (+430,641, +0.0106%), single M=250 69,136,097 -> 69,137,267 (+1,170, +0.0017%), single M=500 142,951,773 -> 142,952,943 (+1,170, +0.0008%), single M=1000 303,710,974 -> 303,712,144 (+1,170, +0.0004%), modules K=10 62,023,503 -> 62,024,673 (+1,170, +0.0019%), K=20 130,929,154 -> 130,930,324 (+1,170, +0.0009%), K=40 278,953,907 -> 278,955,077 (+1,170, +0.0004%). Own-source cost: `.text` 483,263 -> 490,575 bytes, own-source source 1,056,331 -> 1,069,374 bytes, own-source CLIF 2,257,284 -> 2,287,169 bytes, self-compile median wall 0.257560 -> 0.262418 s, peak RSS 184,500 -> 187,072 KiB, child interposer malloc/free/live/requested 4,140,518/45,731/4,094,787/148,905,288.

| metric | parent | child | delta | relative |
|---|---:|---:|---:|---:|
| compiler .text bytes | 483263 | 490575 | 7312 | +1.51% |
| own-source compiler source bytes | 1056331 | 1069374 | 13043 | +1.23% |
| own-source CLIF bytes | 2257284 | 2287169 | 29885 | +1.32% |
| self-compile median wall time (s) | 0.257560 | 0.262418 | 0.004858 | +1.89% |
| self-compile peak RSS (KiB) | 184500 | 187072 | 2572 | +1.39% |
| controlled-input self-compile Ir | 4073402250 | 4073832891 | 430641 | +0.0106% |

Smallest-size deterministic Callgrind preflight has two-run identity per side, byte-equal parent/child outputs, and raw rows delta 0; safe rows are `literal_search` 20,887,611 -> 19,800,283 (-1,087,328, -5.2056%), `dir_walk` 1,459,382 -> 1,458,809 (-573, -0.0393%), `json_filter` 239,271,125 -> 209,791,724 (-29,479,401, -12.3205%), `expr_interp` 252,154,819 -> 209,154,681 (-43,000,138, -17.0531%), and `sort_map` 212,541,240 -> 171,620,361 (-40,920,879, -19.2531%); see `## Historical waist-checked-range workload preflight`. The quiet-host parent-mode N=9 workload session records raw largest-size medians `literal_search` 0.098745 s, `dir_walk` 0.013086 s, `json_filter` 0.052248 s, `expr_interp` 0.091781 s, `sort_map` 0.180259 s and safe medians 0.041091 s, 0.010509 s, 0.118152 s, 0.102159 s, 0.349602 s. `Goal outcomes` report safe Talma vs safe Rust product outcomes S-W1 ahead 0.46x, S-W2 ahead 0.81x, S-W3 behind 1.99x, S-W4 parity 1.00x (0.102159 s vs 0.102637 s), S-W5 behind 1.29x; the secondary C-reference rule (gcc/clang/profile Rust) gives T-W1 not met, T-W2 not met, T-W3 not met, T-W4 beat both, T-W5 semi-met (provisional pending a quiet-host confirmation), S-W1 beat both, S-W2 not met, S-W3 not met, S-W4 not met, S-W5 not met; no target is marked `met`. Session conditions: loadavg 1.33 1.88 1.41. Raw T-W5 is not accepted as `beat both` from this wall session because its raw Talma/raw Rust ratio 0.180259 s vs 0.180510 s rounds to 1.00x at recorded two-decimal precision (0.14% margin), not a strict lead; prior quiet records measured raw sort_map 1.16x and 1.05x raw Rust (both semi-met), raw preflight delta is 0, and raw sources are unchanged. Raw `dir_walk` wall is 0.013086 s against 0.009868 s in the fresh `46cc986` record with raw Ir delta 0, so it is not an improvement. The tier's mechanism evidence is deterministic safe preflight. Binary sizes raw deltas are -8 bytes on all five workloads and safe deltas are 0, -8, -8, -8, -8 bytes for `literal_search`, `dir_walk`, `json_filter`, `expr_interp`, `sort_map`. The `waist-checked-range` suite adds 22 positive and 6 fire-on-fault arms covering arbitrary module/function names, 2-, 3-, and 4-term top-level `ior` disjunctions, exit-136 negative/upper/trap ordering, store-before-trap and store positive ordering, no-fire shapes for `iand`, non-136 trap, call/load/store conditions, value-position `iand` band and `ior`, nested-only bounded-class positive/no-fire and structural fault arms (remove guard, changed trap code, changed class shape), CLIF ordered-chain and disassembly checks, and mutants that compile, assemble, link, run, and are rejected (split disabled by the CLIF arm; trap/continuation reorder and `iand` split by observed behavior). Existing `proven_range` and `facts_shadow` guard counts are preserved via the shared trap block. F049/F070/T-C3 remain carried/not met, F083 and F090 remain open; `waist-general-inline` remains blocked on the bootstrap/self-hosting decision. No timing threshold or CI timing assertion is added.

### Assertion-correction provenance

Architect direction on `waist-checked-range` authorized bounded assertion corrections because the injected string-prelude `talmaStrCopy` is itself a top-level literal-136 guard `TIf`, so its guard falls inside the bounded activation class (`(ior (icmpLt len 0) (icmpGt len 4294967287)) (exit 136)`). `tests/parent.py` pure_fallback and the `tests/restored.py` h2-digit-fuse/h2-wordlit-length/h2-digit-onepass provenance loops keep marker assertions (0/0) and output parity, keep function-level CLIF byte equality for every function except `talmaStrCopy`, and inside `talmaStrCopy` require the parent single `bor` + `brif` guard to become the child ordered primitive signed-comparison trap chain with identical comparison terms and the same shared exit-136 trap block (no other instruction difference). Positive and fire-on-fault arms reject a difference in another function, changed trap code, a removed comparison term, and a retained `bor` combined guard; the remaining seven pure_fallback fixtures keep byte equality.

The checked-bulk `bufSetRangeFrom` bulk-path guard count changed from 4 to 8 (positive per-path count `[8]`; the guard-removal mutant removes the entire first source guard chain and has mutant count `[5]`), and the views-bulk `bufFindByte` bulk-path guard count changed from 4 to 6 (positive `[6]`; mutant `[4]`). Both tests assert the mutant count is strictly below the positive count and below the updated threshold, retain the zero-length-branch check, and still reject the mutant through the CLIF block-graph arm.

A second bounded amendment adds `tests/legacy.py` and `tests/behavior.py`: the prelude transition check is factored into one shared helper in `tests/behavior.py` and called from `tests/parent.py`, `tests/restored.py`, and `tests/legacy.py`. `tests/legacy.py` U9 uses it for `view_only.talma` while keeping behavior/output checks, prelude function assertions, `view_nontrigger.talma` byte equality, and the existing U9 injection fire-on-fault arm.

The label/validator amendment leaves measured artifacts unchanged. Full `bash tests/check.sh` passes in 160 s: behavior 52 positive / 112 fault, legacy 28/31, parent 83/140 (including the prelude transition positive and four fault arms), restored 624/174 (including `waist-checked-range` 22/6), strings-model 6/3, structural 18/97, total 811 positive and 557 fault. Goal-outcomes validator arms reject wrong safe product status, wrong safe C-reference status, T-W5 `beat both`, `met`, and wrong ratios.

## Historical waist-checked-range workload preflight

Tier `waist-checked-range` preflight at the smallest workload sizes with parent `tier/views-bulk-api` at commit `46cc986797c51cbf11926aa57a243f53bb9880a4`. Parent materialized at `/tmp/talma-wcr-parent` from `git archive 46cc986797c51cbf11926aa57a243f53bb9880a4 current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-wcr-parent`; both sides use `assembler/target/release/talma_assembler` (7,367,112 bytes, sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223`). Parent compiler built from `/tmp/talma-wcr-parent/current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) to `/tmp/talma-wcr-pre/compiler-parent` (640,904 bytes, sha256 `d78ae7e139a7ad5597c7dab468defc2c0859c04eb97fa56dd81e150afe8ea7ac`); child compiler built from `current/frozen.clif` (2,287,169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`) to `/tmp/talma-wcr-pre/compiler-child` (645,848 bytes, sha256 `42a682418a4184d200b9b5ad42c7e4179c32ff33217959bd4101291513db047c`). Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-wcr-parent/stdlib/lib`, `/tmp/talma-wcr-parent/collections/lib`, and `/tmp/talma-wcr-parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/talma-wcr-pre/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/talma-wcr-pre/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/talma-wcr-pre/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/talma-wcr-pre/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes via `ulimit -v 31250000` KiB, 120 s wall cap via `timeout 120`, no CPU cap; compiles use `RLIMIT_AS=4000000000` bytes via `ulimit -v 3906250` KiB and 60 s wall cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| literal_search | raw | 16000000 buffer bytes | 198,463,925 | 198,463,925 | 198,463,925 | 198,463,925 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 20,887,611 | 20,887,611 | 19,800,283 | 19,800,283 | -1,087,328 | -5.2056% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 811,506 | 811,506 | 811,506 | 811,506 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,459,382 | 1,459,382 | 1,458,809 | 1,458,809 | -573 | -0.0393% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69,659,458 | 69,659,458 | 69,659,458 | 69,659,458 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 239,271,125 | 239,271,125 | 209,791,724 | 209,791,724 | -29,479,401 | -12.3205% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127,647,170 | 127,647,170 | 127,647,170 | 127,647,170 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 252,154,819 | 252,154,819 | 209,154,681 | 209,154,681 | -43,000,138 | -17.0531% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63,530,805 | 63,530,805 | 63,530,805 | 63,530,805 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 212,541,240 | 212,541,240 | 171,620,361 | 171,620,361 | -40,920,879 | -19.2531% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

## Goal outcomes

Safe Talma vs safe Rust is the primary product outcome; status is derived mechanically from the Talma/Rust ratio at recorded two-decimal precision (`<1.00x` ahead, `=1.00x` parity, `>1.00x` behind). `gcc -O2` and `clang -O2` remain the secondary unsafe reference. The three-way rule against `gcc -O2`, `clang -O2`, and the profile Rust median is the secondary C-reference rule; a two-decimal ratio of 1.00x is not a strict lead. No target is marked `met`.

| target | product outcome (safe Talma vs safe Rust) | safe Talma/safe Rust | C-reference rule (secondary: gcc/clang/Rust) | profile | workload and largest size | Talma median (s) | C-O2 gcc med (s) | C-O2 clang med (s) | Rust peer median (s) | T/C-O2 gcc | T/C-O2 clang | T/Rust | safety tax |
|---|---:|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| T-W1 | - | - | not met | raw | literal_search, 256000000 (buffer bytes) | 0.096715 | 0.091041 | 0.066247 | 0.068227 (raw Rust) | 1.06x | 1.46x | 1.42x | - |
| T-W2 | - | - | not met | raw | dir_walk, 16384 (generated files) | 0.010266 | 0.009417 | 0.009889 | 0.011331 (raw Rust) | 1.09x | 1.04x | 0.91x | - |
| T-W3 | - | - | not met | raw | json_filter, 1600000 (JSON records) | 0.050697 | 0.069959 | 0.045088 | 0.043604 (raw Rust) | 0.72x | 1.12x | 1.16x | - |
| T-W4 | - | - | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.081032 | 0.090775 | 0.089771 | 0.090623 (raw Rust) | 0.89x | 0.90x | 0.89x | - |
| T-W5 | - | - | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.174652 | 0.255941 | 0.240423 | 0.157769 (raw Rust) | 0.68x | 0.73x | 1.11x | - |
| S-W1 | ahead | 0.42x | beat both | safe | literal_search, 256000000 (buffer bytes) | 0.037789 | 0.091041 | 0.066247 | 0.089296 (safe Rust) | 0.42x | 0.57x | 0.42x | Safe Talma/raw Talma 0.39x; Safe Rust/raw Rust 1.31x |
| S-W2 | ahead | 0.94x | not met | safe | dir_walk, 16384 (generated files) | 0.010527 | 0.009417 | 0.009889 | 0.011244 (safe Rust) | 1.12x | 1.06x | 0.94x | Safe Talma/raw Talma 1.03x; Safe Rust/raw Rust 0.99x |
| S-W3 | behind | 2.34x | not met | safe | json_filter, 1600000 (JSON records) | 0.125199 | 0.069959 | 0.045088 | 0.053416 (safe Rust) | 1.79x | 2.78x | 2.34x | Safe Talma/raw Talma 2.47x; Safe Rust/raw Rust 1.23x |
| S-W4 | behind | 1.01x | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.098204 | 0.090775 | 0.089771 | 0.097574 (safe Rust) | 1.08x | 1.09x | 1.01x | Safe Talma/raw Talma 1.21x; Safe Rust/raw Rust 1.08x |
| S-W5 | behind | 1.19x | not met | safe | sort_map, 3200000 (i64 elements) | 0.311703 | 0.255941 | 0.240423 | 0.261284 (safe Rust) | 1.22x | 1.30x | 1.19x | Safe Talma/raw Talma 1.78x; Safe Rust/raw Rust 1.66x |

## Historical views-bulk-api tier record

Tier `views-bulk-api` is a runtime-only stdlib/workload tier on parent `tier/waist-checked-inline` at commit `339c24c0db6d755e3e5e26d5ca246956d3dd2661`. Compiler source under `current/src/compiler.talma` and `current/lib/cmp/`, assembler source under `assembler/src/`, and seed `current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) are byte-identical to parent; no compiler-engine benchmark run applies and no new compiler `.text` record is generated. The fixed-point comparison `clif_A == clif_B == clif_C == current/frozen.clif` holds by source and seed identity.

The library model adds `stdlib/lib/std/view.talma` with `viewBoundaryAt`, `viewBoundaryScan`, and `viewBoundarySlice` over existing `viewValid`/`viewLen`/`viewDecodeAt`/`viewSlice` builtins, preserving the flat 40-byte view cell, owner retention, no-copy slices, `exit 136` range/boundary traps, `exit 137` invalid-UTF-8 traps, RFC 3629 noncharacters, and no normalization or collation. `collections/lib/std/scan.talma` adds checked `bufFindByte` using `memchr` only after guards, `collections/lib/std/num.talma` adds `numParseI64` (Result), `numParseI64Trap` (exit 136 on invalid/overflow/trailing input), and `numFormatI64` (signed i64 minimum/maximum/negative/zero, width guard before writes), and `collections/lib/std/buffer.talma` retains `bufSetRangeFrom` and `bufRangeEq`. No new `CoreType`/`Type`, data tag, cell layout, owner rule, primitive, intrinsic, or compiler builtin is added. The recorded plan and post-measurement scope note are in `docs/ARCHITECTURE.md`; `bufFindByte` moved to `std/scan.talma` and `numParseI64Trap` was added after measured smallest-size preflight showed that importing `memchr` through `std/buffer` or allocating `Result` cells in `parseSize` raised non-targeted safe rows.

All five safe workloads replace local digit/format duplication with `numFormatI64`; `literal_search`, `json_filter`, `expr_interp`, and `sort_map` parse through `numParseI64Trap`; safe `literal_search` uses `bufFindByte` and `bufRangeEq` in its match/scan path; safe `json_filter` uses `bufSetRangeFrom`, `bufRangeEq`, and `numFormatI64` for generation and literal matching. Raw workloads and C/Rust peers are byte-identical to parent, and safe outputs are byte-equal with parent-mode eight-way parity at all three sizes before timing.

Smallest-size deterministic Callgrind preflight has two-run identity per side, byte-equal parent/child outputs, raw rows delta 0, every safe row non-increasing, and targeted safe `literal_search` -322,837,909 Ir (-93.9232%) and safe `json_filter` -1,300,313 Ir (-0.5405%); see `## Historical views-bulk-api workload preflight`. The quiet-host parent-mode N=9 workload session (loadavg 0.64 1.05 1.58 1/2068 6498, CPU frequency 624.194 MHz, empty-process floor 0.000959 s) gives largest-size raw medians `literal_search` 0.097448 s, `dir_walk` 0.010251 s, `json_filter` 0.050994 s, `expr_interp` 0.080918 s, `sort_map` 0.173920 s and safe medians 0.038018 s, 0.010529 s, 0.124869 s, 0.119673 s, 0.290570 s. `Goal outcomes` are T-W1 not met, T-W2 not met, T-W3 not met, T-W4 beat both, T-W5 semi-met, S-W1 beat both, S-W2 not met, S-W3 not met, S-W4 not met, S-W5 not met; no target is marked `met`. Binary sizes raw deltas are -8 bytes on all five workloads and safe deltas are +4,336, +4,264, +4,128, +4,192, +4,208 bytes for `literal_search`, `dir_walk`, `json_filter`, `expr_interp`, `sort_map`. Child stdlib tree sha256 is `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27`, child collections tree sha256 is `23b283c1629e6817ab9926213c7d379448e4b51da262c9a86efe2691a3c47df3`, and parent roots and safe source hashes are recorded in the generated `Conditions` and `Safe source identity` tables. The `views-bulk` suite adds 61 positive and 15 fire-on-fault arms covering view boundaries/traps/nested lifetime/allocation and Valgrind, checked scan/copy/compare positives/traps/guard-before-bulk CLIF/relocations/behavioral mutants, and numeric parse/format range/trap/width/round-trip/mutant arms with every behavioral mutant compiling, assembling, linking, running, and failing on observed behavior; existing legacy view/string and checked-bulk arms are preserved. `waist-general-inline` remains blocked pending an explicit human bootstrap/self-hosting decision because it changes compiler-source CLIF and breaks `clif_A == clif_B == clif_C == current/frozen.clif`. No timing threshold or CI timing assertion is added.

## Historical views-bulk-api workload preflight

Tier `views-bulk-api` preflight at the smallest workload sizes with parent `tier/waist-checked-inline` at commit `339c24c0db6d755e3e5e26d5ca246956d3dd2661`. Parent materialized at `/tmp/views-bulk-parent` from `git archive tier/waist-checked-inline current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/views-bulk-parent`; both sides use `assembler/target/release/talma_assembler` (7,367,112 bytes, sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223`). Parent compiler was built from `/tmp/views-bulk-parent/current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) to `/tmp/views-bulk-preflight/compiler-parent` (640,904 bytes, sha256 `d78ae7e139a7ad5597c7dab468defc2c0859c04eb97fa56dd81e150afe8ea7ac`); child compiler was built from `current/frozen.clif` to `/tmp/views-bulk-preflight/compiler-child` (640,904 bytes, same sha256 `d78ae7e139a7ad5597c7dab468defc2c0859c04eb97fa56dd81e150afe8ea7ac`). Compiler source and seed are byte-identical to parent; no engine benchmark run applies. Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/views-bulk-parent/stdlib/lib` (tree sha256 `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da`), `/tmp/views-bulk-parent/collections/lib` (tree sha256 `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99`), and `/tmp/views-bulk-parent/benchmarks/workloads`; child used `stdlib/lib` (tree sha256 `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27`), `collections/lib` (tree sha256 `23b283c1629e6817ab9926213c7d379448e4b51da262c9a86efe2691a3c47df3`), and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/views-bulk-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/views-bulk-preflight/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/views-bulk-preflight/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/views-bulk-preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes, 120 s wall cap, no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 198,463,911 | 198,463,911 | 198,463,911 | 198,463,911 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 343,725,506 | 343,725,506 | 20,887,597 | 20,887,597 | -322,837,909 | -93.9232% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 811,877 | 811,877 | 811,877 | 811,877 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,459,806 | 1,459,806 | 1,459,754 | 1,459,754 | -52 | -0.0036% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69,659,468 | 69,659,468 | 69,659,468 | 69,659,468 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 240,571,448 | 240,571,448 | 239,271,135 | 239,271,135 | -1,300,313 | -0.5405% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127,647,180 | 127,647,180 | 127,647,180 | 127,647,180 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 252,154,856 | 252,154,856 | 252,154,829 | 252,154,829 | -27 | -0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63,530,815 | 63,530,815 | 63,530,815 | 63,530,815 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 212,541,353 | 212,541,353 | 212,541,250 | 212,541,250 | -103 | -0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

## Historical waist-checked-inline tier record

Tier `waist-checked-inline` is a compiler tier on parent `tier/ir-bounds-inline` at commit `8651c4cd7f15610eda2516b4fd91bec6f57b816b`. It extends the typed core-IR checked call-graph pass in `current/lib/cmp/bounds.talma` to structurally checked call graphs without the `irbCompilerMinExpandedNodes = 64` minimum expanded-size exclusion, keeps the deterministic cost model bounds (`MAX_CALLEE_NODES = 256`, `MAX_CALLEE_REPLICATION_NODES = 2048`, `MAX_TOTAL_SITES = 256`, `MAX_TOTAL_NODES = 8192`, `MAX_FUNCTION_NODES = 4096`, `MAX_PROGRESS_ROUNDS = 32`), adds guard lifting/fact propagation and TLet reassociation so small checked accessors such as `arrGet`, `arrPut`, `bufByte`, and `bufPutByte` inline with evaluation order, store/load order, trap/exit 136, and out-of-line definitions preserved, and fixes nested TLet binder shadowing in `irbFactsAfterTerm` so facts about an inner shadowed binder cannot remove an outer parameter guard (positive fixture `facts_shadow` exits 136 on parent and child; mutant reverting the shadow filter prints `bad` with exit 0). Guard-top callees are rewritten only at a direct TLet value in a tail-emitted position so their guard lifts to a terminating tail branch; other checked callees are rewritten at ordinary `TCall` sites. Simple pure arguments are alpha-substituted recursively; complex arguments remain once-evaluated fresh `TLet` bindings. The pass remains structurally a no-op on programs with no top-level guard `TIf` whose branch is a literal-136 noreturn extern call, so compiler source and all raw workload CLIF stay neutral. Cost-model rejected checked defns emit the structural `;@noinline` directive through `current/lib/cmp/emit.talma` and are skipped by `assembler/src/main.rs`/`inline_pass.rs`, preventing the assembler from overriding the compiler cost model. `clif_A == clif_B == clif_C == current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`). Seven engine rows all within the +0.10% allowance (`delta * 1000 <= parent`) with equal parent/child output hashes and controlled-input output equal to the child seed (max +0.0457%, modules K=10; controlled-input +226,725 Ir / +0.0057%). Compiler cost fields: `.text` 473,639 -> 483,263 bytes (+9,624, +2.03%), own-source source 1,037,934 -> 1,056,331 bytes, own-source CLIF 2,213,833 -> 2,257,284 bytes, own-source self-compile median wall 0.259858 -> 0.261491 s, peak RSS 182,832 -> 185,840 KiB, interposer child malloc/free/live/requested 4,086,956/45,438/4,041,518/147,209,824. Ten-row preflight two-run identical with byte-equal outputs: raw rows delta 0; safe `literal_search` -15,625 Ir (-0.0045%), `dir_walk` -2,087 Ir (-0.1427%), `json_filter` 0, `expr_interp` -12,499,994 Ir (-4.7231%, F091 closed), `sort_map` 0. Five-workload raw/safe output parity passes at all three sizes before timing. Quiet-host parent-mode workload session passed (machine quiet at start, loadavg 1.43 1.14 1.07, CPU 5344.962 MHz) with one warm-up and N=9; Binary sizes raw deltas all -8 bytes, safe deltas -8, +8, -8, -8, -8 bytes for `literal_search`, `dir_walk`, `json_filter`, `expr_interp`, `sort_map`. Pass-specific suite records 21 positive and 8 fire-on-fault arms (previous 18/6 preserved plus `facts_shadow`, cost-rejected output/boundary positives, and facts-shadow/no-inline-marker fault arms): small-accessor positive loop, exit-136 trap, guard-page canary, and store-before-trap ordering; nested shadowed-binder guard preservation; cost-rejected checked callee marker/assembler/relocation boundary; fire-on-fault arms for restoring a 64-node exclusion (probeSlot calls=1), swapping lifted guard success/trap arms (rc=136 on in-bounds positive), reverting nested fact shadow filtering (`bad` rc0), and removing the no-inline marker (`aliasSlot_relocs=0`), with all behavioral mutants compiling, assembling, linking, and running. F090 remains open with owner `compiler/emission or waist-inliner follow-up`, trigger `next emit/core-IR tier`, closure criterion `emit uses a typed i64 placeholder or trap-terminated branch shape so a checked trap-bearing callee can inline into a narrow-first-parameter caller and assemble, run with matching output, and pass positive and fire-on-fault arms`, and falsifier unchanged; F091 target callers `execGo`, `genGo`, `scanGo`, and `jRec` have long/ptr/data first parameters and are not skipped by `irbCallerFirstParamOk`, and this tier's safe `expr_interp` reduction is obtained without inlining into a narrow-first-parameter caller. Follow-on `waist-general-inline` is not implemented; moving general CLIF inlining into the compiler pass and removing the assembler inliner and `MAX_CALLEE_INSTRUCTIONS = 64` requires a separate bootstrap/self-hosting decision because a general inliner changes compiler-source CLIF. No timing threshold or CI timing assertion is added.

## Historical waist-checked-inline workload preflight

Tier `waist-checked-inline` preflight at the smallest workload sizes with parent `tier/ir-bounds-inline` at commit `8651c4cd7f15610eda2516b4fd91bec6f57b816b`. Parent materialized at `/tmp/talma-waist-checked-parent` from `git archive tier/ir-bounds-inline current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-waist-checked-parent`; both sides use `assembler/target/release/talma_assembler` (7,364,064 bytes at the original record; assembler source changed in this correction, recorded in `## Historical waist-checked-inline assembler boundary and provenance`). Parent compiler was built from `/tmp/talma-waist-checked-parent/current/frozen.clif` (2,213,833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`) to `/tmp/talma-waist-checked-preflight/compiler-parent` (626,992 bytes, sha256 `fbf1295025953bb0c9be98ec58ed60cee58b3ace3bc61ffedcf4d4e8017df6b4`); child compiler was built from `current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) to `/tmp/talma-waist-checked-preflight/compiler-child` (640,904 bytes, sha256 `d78ae7e139a7ad5597c7dab468defc2c0859c04eb97fa56dd81e150afe8ea7ac`). Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-waist-checked-parent/stdlib/lib`, `/tmp/talma-waist-checked-parent/collections/lib`, and `/tmp/talma-waist-checked-parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/talma-waist-checked-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/talma-waist-checked-preflight/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/talma-waist-checked-preflight/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/talma-waist-checked-preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes, 120 s wall cap, no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 198,463,930 | 198,463,930 | 198,463,930 | 198,463,930 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 343,741,150 | 343,741,150 | 343,725,525 | 343,725,525 | -15,625 | -0.0045% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 810,999 | 810,999 | 810,999 | 810,999 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,462,217 | 1,462,217 | 1,460,130 | 1,460,130 | -2,087 | -0.1427% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69,659,454 | 69,659,454 | 69,659,454 | 69,659,454 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 240,571,434 | 240,571,434 | 240,571,434 | 240,571,434 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127,647,166 | 127,647,166 | 127,647,166 | 127,647,166 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 264,654,836 | 264,654,836 | 252,154,842 | 252,154,842 | -12,499,994 | -4.7231% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63,530,801 | 63,530,801 | 63,530,801 | 63,530,801 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 212,541,339 | 212,541,339 | 212,541,339 | 212,541,339 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

Safe `expr_interp` closes F091: the compiler checked call-graph pass inlines the small checked accessors `arrGet` and `arrPut` into `execGo` and `genGo` and eliminates dominated repeated-index guards. Parent `execGo` CLIF has 8 `arrGet` and 7 `arrPut` calls and `genGo` has 8 `arrPut` calls; child `execGo` and `genGo` have 0 `arrGet` and 0 `arrPut` calls with the out-of-line definitions and symbols preserved. Callgrind self `Ir`: `execGo` 200,000,036 -> 187,500,038 (-12,499,998), `genGo` 64,500,009 -> 64,500,013 (+4), total 264,654,836 -> 252,154,842 (-12,499,994, -4.7231%), outputs byte-equal (`0daab982...`), fixed point preserved.

## Assembler boundary and provenance

`assembler/src/inline_pass.rs` (changed) and `assembler/src/main.rs` (changed) add the structural `;@noinline` boundary: the compiler pass wraps a checked cost-rejected defn with an internal marker TLet; emit writes `;@noinline <name>` before the CLIF function and strips the marker; the assembler scans the directive and skips that local callee while preserving all unmarked/unguarded fixtures. `MAX_CALLEE_INSTRUCTIONS = 64` and the assembler inliner remain. `TALMA_ASM_INLINE_STATS=1` on the affected safe outputs: `expr_interp` parent functions=139 eligible_callees=23 inlined_call_sites=104 inlined_instructions=1594 rounds=2, child functions=139 eligible_callees=17 inlined_call_sites=124 inlined_instructions=831 rounds=2; `literal_search` parent 22/109/1813 rounds=2, child 18/126/1069 rounds=2; `dir_walk` parent 31/106/1650 rounds=2, child 26/115/1130 rounds=2; `json_filter` parent 24/99/1663 rounds=3, child 22/108/1220 rounds=2; `sort_map` parent 26/105/1796 rounds=3, child 21/114/1306 rounds=3; raw rows unchanged (`literal_search` 6/7/230, `dir_walk` 8/14/357, `json_filter` 6/7/166, `expr_interp` 6/8/135, `sort_map` 9/11/351, all rounds=2). Cost-rejected checked-callee regression `tests/fixtures/ir-bounds/cost_rejected_checked.talma`: child CLIF has `;@noinline D$$cost_5frejected_5fchecked$$aliasSlot` and 20 `aliasSlot` calls in `runRejected`; child assembler stats `eligible_callees=3 inlined_call_sites=4 inlined_instructions=113 rounds=2 cost_rejected_callees=0` and `objdump -r` reports 20 `$$aliasSlot` relocations; removing the marker (fire-on-fault mutant) makes the assembler report `inlined_call_sites=24 inlined_instructions=433` and 0 `$$aliasSlot` relocations while output remains byte-equal. Guard-top checked accessors at value-position condition/argument/branch sites skipped by compiler direct-tail shape eligibility remain the recorded bounded assembler-inlined class; cost-model rejections are now separated and cannot be overridden by the assembler. Narrow-first-parameter callers remain skipped by `irbCallerFirstParamOk` (F090). The general inliner move, assembler inliner removal, and removal of `MAX_CALLEE_INSTRUCTIONS = 64` remain the follow-on `waist-general-inline` tier and require a separate bootstrap/self-hosting decision because a general inliner changes compiler-source CLIF and breaks the fixed-point protocol.



## Historical tier records

## Borrow cleanup tier record

Tier `borrow-cleanup` is a stdlib/workload tier on parent `tier/match-drop-placement` at commit `8c7435b611231aecf16abc29b7a18f49a4445829`. Compiler source, assembler source, seed `current/frozen.clif` (1,951,735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`), `stdlib/lib` tree sha256 `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da`, raw workload sources, and C/Rust peers are byte-identical to the parent; no compiler-engine benchmark run applies. The tier removed 252 identity-drop bindings from live collections stdlib and the five safe Talma workloads (map 85, set 69, sort 17, fallible 2; json_filter 32, dir_walk 16, literal_search 12, expr_interp 11, sort_map 8) and 10 local `putB`/`putA` wrapper definitions with 72 call sites (putB 39, putA 33) rewritten to direct `bufPutByte`/`arrPut` calls; zero remain in live scope, and the 1,298 occurrences in `arcs/prereqs/lib/std/pre/*.talma` prototypes are untouched. The borrow-mutator convention is documented in `docs/ARCHITECTURE.md` and the bounded safe source audit is synchronized in `benchmarks/workloads/README.md`.

Child `collections/lib` tree sha256 is `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99`; safe source hashes are in `## Safe source identity`. Parent and child raw and safe outputs are byte-equal at all three sizes for all five workloads before timing. The quiet-host parent-mode session with one warm-up and N=9 timed runs gives largest-size raw medians literal_search 0.097283 s, dir_walk 0.009966 s, json_filter 0.050983 s, expr_interp 0.081439 s, sort_map 0.191644 s and safe medians 0.359072 s, 0.010186 s, 0.140055 s, 0.123372 s, 0.289940 s; Binary sizes raw deltas are -8 bytes on all five and safe deltas are -120, -96, -96, -104, -88 bytes.

Ownership checks at the smallest sizes under the heap interposer report `MFB 3935 3935 0 33711472` for literal_search, `MFB 2650 2650 0 1596536` for dir_walk, `MFB 16 16 0 12800824` for json_filter, `MFB 13 13 0 32000672` for expr_interp, and `MFB 10 10 0 1600456` for sort_map (`malloc == free`, `live == 0`, `malloc > 0`); Valgrind `--leak-check=full --error-exitcode=99 --quiet` exits 0 with empty stderr for all five, and the non-quiet summaries report `in use at exit: 0 bytes in 0 blocks` and `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`. Committed identity-free `r4/fallible_stat` balances with `MFB 37 37 0 4952` and is Valgrind clean under the fixed compiler; the adapted `borrow-rc-fallible-noident` positive arm compiles committed collections and the parent-leak arm still fires. The interposer observes libc `malloc`/`free` counts and requested bytes only; Valgrind observes executed heap accesses and leaks under its own execution environment and cannot see compile-time or unreachable code paths.



## ir-bounds-inline tier record

Tier `ir-bounds-inline` is a compiler tier on parent `tier/borrow-cleanup` at commit `799af19986e97d900b5995a2db81b9e00e0e855d`. It adds the typed core-IR bounds-check and checked call-graph pass in `current/lib/cmp/bounds.talma`, called between `typeCheck` and `emitProgram` in `current/src/compiler.talma`, and records the destination for the typed core-IR/waist optimization pass above `cmp/emit`. `irbIsGuardIf` matches any `TIf` with one literal-136 noreturn extern trap arm and a comparison condition; dominating memory access and exact bounds are checked in the later guard-elimination path. `irbBodyIsChecked` recurses to depth 3, and `irbCompilerMinExpandedNodes = 64` keeps small accessors at or below 64 Term nodes with the unchanged assembler 64-instruction inliner. Hoisting requires a non-invalidating eager subterm and at least two valid uses in the non-invalidating region (`irbCountOccValid`); stores, non-accessor calls, unknown builtins, and shadowing binders invalidate the binding. The pass is structurally a no-op on programs with no top-level guard `TIf` whose branch is a noreturn extern call with literal 136; compiler source and raw workloads keep fixed point and raw CLIF byte identity. The compiler record above records the seven-row deterministic Callgrind Ir engine gate (`delta * 1000 <= parent`, maximum +0.0484%; controlled-input self-compile 3,919,950,472 to 3,920,290,909, +340,437, +0.0087%), compiler cost fields (.text 414,631 to 473,639 bytes, own-source source 946,927 to 1,037,934 bytes, own-source CLIF 1,951,735 to 2,213,833 bytes, self-compile median wall 0.224180 to 0.255255 s, peak RSS 160,628 to 180,528 KiB, interposer malloc/free/live/requested 4,008,774/44,879/3,963,895/144,752,040), and equal parent/child output hashes with controlled-input output equal to the child seed sha256. The workload record above records two-run-identical ten-row preflight (safe literal_search 16M -160,011,685 Ir / -31.7639%, safe json_filter 100000 -24,653,278 Ir / -9.2952%, all other eight rows delta 0, outputs byte-equal), five-workload raw/safe parity at all three sizes before timing, a quiet-host parent-mode N=9 session, and Binary sizes raw deltas -8 bytes on all five and safe deltas 0, 0, -8, -8, -8 bytes for literal_search, dir_walk, json_filter, expr_interp, sort_map. Safe `expr_interp` child CLIF differs from parent only in `std/buffer` `bufSetRangeFrom` and `bufRangeEq`; `execGo`/`genGo` inlined `arrGet`/`arrPut` guards are unchanged because `arrGet`/`arrPut` expanded size is at or below `irbCompilerMinExpandedNodes = 64` and `execGo`/`genGo` are not inlinable candidates, so safe-expr preflight delta is 0 and the remaining residual is deferred as F091 to the follow-on `waist-inliner` or next bounds tier (owner `follow-on waist-inliner or next bounds tier`, trigger `waist-inliner moves general checked-accessor inlining above the assembler or the next bounds tier takes small-accessor guards`, closure criterion `safe expr_interp preflight Ir strictly below parent and execGo/genGo inlined arrGet/arrPut guard cost reduced with byte-equal output, fixed point, and engine allowance preserved`); this tier does not claim to address the safe-expr residual. The pass-specific fixture suite records 11 positive and 4 fire-on-fault arms (restored suite totals 531 positive and 149 fault; full gate totals 714 positive and 513 fault): proven-range guard elimination (2 to 1 exit-136 guard in an arbitrary module/function), cost-model acceptance and rejection preserving out-of-line definitions, exit-136 trap behavior, guard-page canary boundary behavior, store-before-trap ordering, direct hoisting of repeated pure field-accessor length reads (3 to 1 calls) with exit-136 preservation, binder-shadow invalidation preserving the fresh inner length read (3 to 2 calls), and behavioral fire-on-fault mutant arms for unproven guard removal (rc0), over-budget acceptance (overBudget calls 0), swapped guard success/trap arms (rc0 stored4660), and disabled binder-shadow invalidation (rc1), with compile/link success required for all behavioral arms. The follow-on `waist-inliner` boundary is not implemented here: the assembler inliner and its 64-instruction cap remain unchanged for unguarded call sites.


## Historical ir-bounds-inline workload preflight

Tier `ir-bounds-inline` preflight at the smallest workload sizes with parent `tier/borrow-cleanup` at commit `799af19986e97d900b5995a2db81b9e00e0e855d`. Parent materialized at `/tmp/talma-ir-bounds-parent` from `git archive tier/borrow-cleanup current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-ir-bounds-parent`; both sides use `assembler/target/release/talma_assembler` (7,364,064 bytes, sha256 `4ca3657a4c8034092c80ca3dafe9ff5073dd6e9911aea19e4c4983239e215f55`; assembler source unchanged from parent). Parent compiler was built from `/tmp/talma-ir-bounds-parent/current/frozen.clif` (1,951,735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836`) to `/tmp/talma-ir-bounds-preflight/compiler-parent` (559,056 bytes, sha256 `ae0f7c5d109c9dad52ce30327d265691e1e7673d3364534eb32a923e8d0e1cf0`); child compiler was built from `current/frozen.clif` (2,213,833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`) to `/tmp/talma-ir-bounds-preflight/compiler-child` (626,992 bytes, sha256 `fbf1295025953bb0c9be98ec58ed60cee58b3ace3bc61ffedcf4d4e8017df6b4`). Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-ir-bounds-parent/stdlib/lib`, `/tmp/talma-ir-bounds-parent/collections/lib`, and `/tmp/talma-ir-bounds-parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/talma-ir-bounds-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/talma-ir-bounds-preflight/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/talma-ir-bounds-preflight/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/talma-ir-bounds-preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes, 120 s wall cap, no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 198,463,925 | 198,463,925 | 198,463,925 | 198,463,925 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 503,752,830 | 503,752,830 | 343,741,145 | 343,741,145 | -160,011,685 | -31.7639% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 816,712 | 816,712 | 816,712 | 816,712 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,472,668 | 1,472,668 | 1,472,668 | 1,472,668 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69,659,454 | 69,659,454 | 69,659,454 | 69,659,454 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 265,224,712 | 265,224,712 | 240,571,434 | 240,571,434 | -24,653,278 | -9.2952% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127,647,166 | 127,647,166 | 127,647,166 | 127,647,166 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 264,654,836 | 264,654,836 | 264,654,836 | 264,654,836 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63,530,801 | 63,530,801 | 63,530,801 | 63,530,801 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 212,541,339 | 212,541,339 | 212,541,339 | 212,541,339 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

Safe `expr_interp` child CLIF differs from parent only in `std/buffer` `bufSetRangeFrom` and `bufRangeEq` (hoisted length reads); `execGo`, `genGo`, and their assembler-inlined `arrGet`/`arrPut` guards are unchanged. `arrGet`/`arrPut` expanded size is at or below `irbCompilerMinExpandedNodes = 64` and `execGo`/`genGo` are not inlinable candidates (tail calls and non-inlined bodies), so this tier leaves the guarded small accessors to the unchanged assembler inliner and records the remaining safe-expr guard residual as deferred F091 to the follow-on `waist-inliner` or next bounds tier (owner `follow-on waist-inliner or next bounds tier`; trigger `waist-inliner moves general checked-accessor inlining above the assembler or the next bounds tier addresses small-accessor guards`; closure criterion `safe expr_interp preflight Ir strictly below parent and execGo/genGo inlined arrGet/arrPut guard cost reduced with byte-equal output, fixed point, and engine allowance preserved`). This tier does not claim to address the safe-expr residual.

## Safe-sort ownership breakdown

Self `Ir` and shares come from `callgrind_annotate --threshold=100 --inclusive=no` on the normalized-pathname safe `sort_map 200000` parent and child runs above. Parent total `Ir` is 214,541,765; child total `Ir` is 212,541,344 (`-2,000,421`, `-0.9324%`). Both sides execute `sortI64Sift` with the `Array` drop row at 108 self Ir (0.00%); `talmaIncRc` and `sortSetSlot` have no executed self row. The annotated self deltas are `D$$std_2farray$$arrPut` 3,200,000 -> 0, `D$$sort_5fmap$$putA` 1,200,000 -> 0, `D$$sort_5fmap$$runAll` 7,000,046 -> 9,400,045, `D$$sort_5fmap$$putB` 144 -> 0, and `D$$std_2fbuffer$$bufPutByte` 552 -> 0, matching the removed local `putA`/`putB` wrapper calls and identity-drop bindings.

| symbol | parent self Ir | parent share | child self Ir | child share |
|---|---:|---:|---:|---:|
| `talmaDropT$$std_2farray$$Array` | 108 | 0.00% | 108 | 0.00% |
| `talmaIncRc` | 0 | 0.00% | 0 | 0.00% |
| `D$$std_2fsort$$sortSetSlot` | 0 | 0.00% | 0 | 0.00% |
| `D$$std_2fsort$$sortI64Sift` | 194,886,839 | 90.84% | 194,886,839 | 91.69% |



The historical `safe-peers` quiet-host parent-mode session re-measured both profiles
with both C toolchains and the new safe peers. At 16384 files, raw `dir_walk`
`talma` trials span 0.009721-0.013434 s (population variance 1.353e-06), gcc C-O2
trials span 0.009586-0.010009 s (variance 1.532e-08), clang C-O2 trials span
0.009539-0.010148 s (variance 3.949e-08), and raw Rust trials span
0.011036-0.011418 s (variance 1.382e-08); safe Talma trials span
0.011063-0.011386 s (variance 1.105e-08) and safe Rust trials span
0.011149-0.011721 s (variance 3.156e-08). T-W2 is `not met` (raw Talma median
0.009946 s trails gcc C-O2 0.009727 s by 1.02x and clang C-O2 0.009915 s by
1.00x) and S-W2 is `not met` (safe Talma median 0.011125 s trails gcc C-O2 by
1.14x and clang C-O2 by 1.12x). For `sort_map` at 3200000 elements, raw T-W5
`semi-met` rests on the recorded median 0.238338 s being below gcc C-O2
0.265486 s (0.90x) and clang C-O2 0.252190 s (0.95x) but above raw Rust
0.168336 s (1.42x), not on a stable C-O2 or Rust margin; safe S-W5 is `not met`
(safe Talma median 2.838587 s against gcc 0.265486 s, clang 0.252190 s, and safe
Rust 0.262864 s). Safety tax is visible in the safe tables: safe Talma/raw Talma
ratios range 1.12x to 56.53x and safe Rust/raw Rust ratios range 1.01x to 1.56x.
No target is marked `met`.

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
