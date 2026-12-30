# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1752724 bytes, sha256 `ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.198490 s (min 0.196816 s, max 0.200832 s, population variance 1.990e-06), peak RSS 146016 KiB, interposer malloc/free/live/requested bytes 3237891/38967/3198924/115106128. Scaling medians: single-file single M=250=0.005079 s, single M=500=0.009319 s, single M=1000=0.019014 s; modules modules K=10 per=25=0.004896 s, modules K=20 per=25=0.009288 s, modules K=40 per=25=0.018580 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.198490 |
| self-compile peak RSS (KiB) | 146016 |
| self-compile malloc count | 3237891 |
| self-compile free count | 38967 |
| self-compile live count | 3198924 |
| self-compile requested bytes | 115106128 |
| single M=250 median (s) | 0.005079 |
| single M=500 median (s) | 0.009319 |
| single M=1000 median (s) | 0.019014 |
| modules K=10 per=25 median (s) | 0.004896 |
| modules K=20 per=25 median (s) | 0.009288 |
| modules K=40 per=25 median (s) | 0.018580 |
| seed | `current/frozen.clif` (1752724 bytes, sha256 `ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f`) |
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
| seed size | 1752724 bytes |
| seed sha256 | `ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.46 0.35 0.36 1/4575 1340 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000912 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-nsfind-parent-Rqmhx8/current/frozen.clif` |
| parent source | /tmp/talma-nsfind-parent-Rqmhx8/current/src/compiler.talma |
| parent lib | /tmp/talma-nsfind-parent-Rqmhx8/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-g9m9dzx2/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3351022469 | 3146221785 | -204800684 | -6.1116% | `ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f` | `ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f` |
| single M=250 | 74392623 | 71044699 | -3347924 | -4.5003% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 163734219 | 146780718 | -16953501 | -10.3543% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 390055000 | 311523637 | -78531363 | -20.1334% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 63911512 | 63957371 | 45859 | +0.0718% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 134683340 | 134814143 | 130803 | +0.0971% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 286645214 | 286897650 | 252436 | +0.0881% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.196816 | 0.198490 | 0.200832 | 1.990e-06 | 1752724 | `ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 146016 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3237891 free=38967 live=3198924 requested_bytes=115106128`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 146016 |
| malloc count | 3237891 |
| free count | 38967 |
| live count | 3198924 |
| requested bytes | 115106128 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004916 | 0.005079 | 0.005293 | 1.292e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.009038 | 0.009319 | 0.009701 | 4.653e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.83x |
| single M=1000 | 1000 | 0.018426 | 0.019014 | 0.019700 | 1.111e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.04x |

Step median ratios: single M=250->single M=500: 1.83x; single M=500->single M=1000: 2.04x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004853 | 0.004896 | 0.005125 | 6.642e-09 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008947 | 0.009288 | 0.009541 | 3.916e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.90x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.018238 | 0.018580 | 0.019512 | 2.057e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.00x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.90x; modules K=20 per=25->modules K=40 per=25: 2.00x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1752724 bytes, sha256 `ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-nsfind-parent-Rqmhx8/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000960, 0.001121, 0.000976, 0.000942, 0.000928, 0.000916, 0.000912, 0.001007, 0.000921 | 0.000912 | 0.000942 | 0.001121 | 3.921e-09 |
| self-compile | child | 0.196816, 0.199442, 0.200832, 0.200317, 0.197295, 0.200362, 0.198159, 0.198490, 0.197415 | 0.196816 | 0.198490 | 0.200832 | 1.990e-06 |
| self-compile | parent | 0.207394, 0.206404, 0.206713, 0.213764, 0.207644, 0.206560, 0.205249, 0.208074, 0.209973 | 0.205249 | 0.207394 | 0.213764 | 5.717e-06 |
| controlled-input self-compile | child | 0.196816, 0.199442, 0.200832, 0.200317, 0.197295, 0.200362, 0.198159, 0.198490, 0.197415 | 0.196816 | 0.198490 | 0.200832 | 1.990e-06 |
| controlled-input self-compile | parent | 0.213439, 0.211485, 0.213216, 0.215857, 0.207573, 0.208698, 0.208225, 0.207331, 0.209522 | 0.207331 | 0.209522 | 0.215857 | 8.177e-06 |
| single M=250 | child | 0.004930, 0.004916, 0.004916, 0.005106, 0.005293, 0.005084, 0.005079, 0.005024, 0.005084 | 0.004916 | 0.005079 | 0.005293 | 1.292e-08 |
| single M=250 | parent | 0.004996, 0.005005, 0.005034, 0.005155, 0.005115, 0.005130, 0.005118, 0.005359, 0.005128 | 0.004996 | 0.005118 | 0.005359 | 1.048e-08 |
| single M=500 | child | 0.009229, 0.009443, 0.009038, 0.009319, 0.009198, 0.009700, 0.009701, 0.009364, 0.009182 | 0.009038 | 0.009319 | 0.009701 | 4.653e-08 |
| single M=500 | parent | 0.010051, 0.009918, 0.010099, 0.009911, 0.010123, 0.010243, 0.010057, 0.010308, 0.010227 | 0.009911 | 0.010099 | 0.010308 | 1.703e-08 |
| single M=1000 | child | 0.019105, 0.018693, 0.018735, 0.019700, 0.019080, 0.018911, 0.018426, 0.019014, 0.019029 | 0.018426 | 0.019014 | 0.019700 | 1.111e-07 |
| single M=1000 | parent | 0.020477, 0.020340, 0.020341, 0.020362, 0.020494, 0.020571, 0.020520, 0.020694, 0.020822 | 0.020340 | 0.020494 | 0.020822 | 2.396e-08 |
| modules K=10 per=25 | child | 0.004863, 0.004853, 0.004989, 0.004866, 0.005125, 0.004907, 0.004896, 0.004905, 0.004883 | 0.004853 | 0.004896 | 0.005125 | 6.642e-09 |
| modules K=10 per=25 | parent | 0.004862, 0.004866, 0.005105, 0.004934, 0.004880, 0.004889, 0.004869, 0.004872, 0.004880 | 0.004862 | 0.004880 | 0.005105 | 5.343e-09 |
| modules K=20 per=25 | child | 0.008961, 0.009288, 0.009459, 0.009541, 0.009288, 0.008947, 0.009390, 0.009168, 0.009106 | 0.008947 | 0.009288 | 0.009541 | 3.916e-08 |
| modules K=20 per=25 | parent | 0.009440, 0.009240, 0.009127, 0.009465, 0.009268, 0.009285, 0.009081, 0.009753, 0.009365 | 0.009081 | 0.009285 | 0.009753 | 3.637e-08 |
| modules K=40 per=25 | child | 0.018811, 0.018557, 0.018243, 0.019021, 0.019443, 0.019512, 0.018392, 0.018580, 0.018238 | 0.018238 | 0.018580 | 0.019512 | 2.057e-07 |
| modules K=40 per=25 | parent | 0.017673, 0.017681, 0.017490, 0.017484, 0.017567, 0.017538, 0.018476, 0.019055, 0.018623 | 0.017484 | 0.017673 | 0.019055 | 3.161e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-nsfind-parent-Rqmhx8/current/frozen.clif` (1741476 bytes, sha256 `ebfe9fcb2d98f61840df5da80145b1b2a5c0d17af4c6c07b91243376598ce04d`), parent source `/tmp/talma-nsfind-parent-Rqmhx8/current/src/compiler.talma`, parent lib `/tmp/talma-nsfind-parent-Rqmhx8/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.207394 | 0.198490 | -0.008904 | -4.29% |
| controlled-input self-compile median wall time (s) | 0.209522 | 0.198490 | -0.011032 | -5.27% |
| self-compile peak RSS (KiB) | 146024 | 146016 | -8 | -0.01% |
| own-source compiler source bytes | 870298 | 876975 | 6677 | +0.77% |
| own-source CLIF bytes | 1741476 | 1752724 | 11248 | +0.65% |
| compiler .text bytes | 368543 | 370239 | 1696 | +0.46% |
| self-compile malloc | 3214498 | 3237891 | 23393 | +0.73% |
| self-compile free | 38628 | 38967 | 339 | +0.88% |
| self-compile live | 3175870 | 3198924 | 23054 | +0.73% |
| self-compile requested_bytes | 114090800 | 115106128 | 1015328 | +0.89% |
| single M=250 median (s) | 0.005118 | 0.005079 | -0.000039 | -0.76% |
| single M=500 median (s) | 0.010099 | 0.009319 | -0.000780 | -7.72% |
| single M=1000 median (s) | 0.020494 | 0.019014 | -0.001480 | -7.22% |
| modules K=10 per=25 median (s) | 0.004880 | 0.004896 | 0.000016 | +0.33% |
| modules K=20 per=25 median (s) | 0.009285 | 0.009288 | 0.000003 | +0.03% |
| modules K=40 per=25 median (s) | 0.017673 | 0.018580 | 0.000907 | +5.13% |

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
| literal_search | 256000000 (buffer bytes) | 0.099103 | 0.242098 | 0.092861 | 0.066676 | 0.069490 | 0.41x | 1.07x | 1.49x | 1.43x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.014012 | 0.011861 | 0.012154 | 0.010615 | 0.012570 | 1.18x | 1.15x | 1.32x | 1.11x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051379 | 0.246328 | 0.071615 | 0.045479 | 0.044582 | 0.21x | 0.72x | 1.13x | 1.15x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.089812 | 0.169638 | 0.091892 | 0.093187 | 0.093727 | 0.53x | 0.98x | 0.96x | 0.96x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.231211 | 0.467708 | 0.281053 | 0.264505 | 0.188283 | 0.49x | 0.82x | 0.87x | 1.23x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1752724 bytes, sha256 `ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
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
| host loadavg | 0.79 0.69 0.47 4/4763 590 |
| cpu frequency | 5364.908 MHz |
| instrument floor | 0.000591 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-clang-peer-parent-7bKHgM/current/frozen.clif` (1752724 bytes, sha256 `ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-clang-peer-parent-7bKHgM/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent workload root | `/tmp/talma-clang-peer-parent-7bKHgM/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-clang-peer-parent-7bKHgM/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-clang-peer-parent-7bKHgM/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-clang-peer-parent-7bKHgM/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-clang-peer-parent-7bKHgM/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-clang-peer-parent-7bKHgM/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006769 | 0.007090 | 0.007332 | 4.133e-08 | 0.015674 | 0.016304 | 0.020167 | 1.700e-06 | 0.006871 | 0.007523 | 0.008013 | 1.654e-07 | 0.005535 | 0.005935 | 0.006456 | 7.664e-08 | 0.005522 | 0.006067 | 0.006937 | 1.643e-07 | 0.43x | 0.94x | 1.19x | 1.17x |
| 64000000 | 0.026159 | 0.027691 | 0.030426 | 1.728e-06 | 0.056770 | 0.057695 | 0.058926 | 5.300e-07 | 0.023606 | 0.024521 | 0.027056 | 8.111e-07 | 0.016374 | 0.017399 | 0.020865 | 1.438e-06 | 0.017054 | 0.018135 | 0.019088 | 5.027e-07 | 0.48x | 1.13x | 1.59x | 1.53x |
| 256000000 | 0.097419 | 0.099103 | 0.113134 | 3.087e-05 | 0.232603 | 0.242098 | 0.270987 | 1.150e-04 | 0.091931 | 0.092861 | 0.093878 | 3.776e-07 | 0.066207 | 0.066676 | 0.067175 | 9.007e-08 | 0.068559 | 0.069490 | 0.071310 | 4.788e-07 | 0.41x | 1.07x | 1.49x | 1.43x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001285 | 0.001416 | 0.001805 | 2.694e-08 | 0.001249 | 0.001407 | 0.001703 | 2.378e-08 | 0.001275 | 0.001518 | 0.001629 | 1.938e-08 | 0.001240 | 0.001387 | 0.001628 | 1.278e-08 | 0.001420 | 0.001688 | 0.001869 | 2.455e-08 | 1.01x | 0.93x | 1.02x | 0.84x |
| 4096 | 0.002899 | 0.003183 | 0.004099 | 1.237e-07 | 0.002967 | 0.003245 | 0.003420 | 1.848e-08 | 0.002918 | 0.003203 | 0.003316 | 1.794e-08 | 0.002912 | 0.003217 | 0.003580 | 3.422e-08 | 0.003413 | 0.003581 | 0.003883 | 3.772e-08 | 0.98x | 0.99x | 0.99x | 0.89x |
| 16384 | 0.012823 | 0.014012 | 0.015309 | 6.160e-07 | 0.011085 | 0.011861 | 0.014473 | 1.104e-06 | 0.010259 | 0.012154 | 0.014414 | 1.900e-06 | 0.010270 | 0.010615 | 0.011913 | 2.219e-07 | 0.012076 | 0.012570 | 0.013357 | 1.353e-07 | 1.18x | 1.15x | 1.32x | 1.11x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003780 | 0.004008 | 0.004336 | 2.414e-08 | 0.015592 | 0.015854 | 0.016020 | 2.173e-08 | 0.004960 | 0.005116 | 0.005316 | 1.809e-08 | 0.003582 | 0.003646 | 0.003886 | 7.095e-09 | 0.003418 | 0.003708 | 0.003937 | 2.225e-08 | 0.25x | 0.78x | 1.10x | 1.08x |
| 400000 | 0.013410 | 0.013529 | 0.014874 | 1.897e-07 | 0.061587 | 0.061761 | 0.064023 | 5.167e-07 | 0.017968 | 0.018184 | 0.018408 | 2.452e-08 | 0.011624 | 0.012001 | 0.012303 | 3.528e-08 | 0.011412 | 0.011713 | 0.012043 | 3.099e-08 | 0.22x | 0.74x | 1.13x | 1.16x |
| 1600000 | 0.051163 | 0.051379 | 0.052198 | 1.010e-07 | 0.244076 | 0.246328 | 0.248013 | 2.076e-06 | 0.070657 | 0.071615 | 0.072262 | 2.634e-07 | 0.045252 | 0.045479 | 0.046463 | 1.482e-07 | 0.043877 | 0.044582 | 0.045253 | 1.682e-07 | 0.21x | 0.72x | 1.13x | 1.15x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005818 | 0.006078 | 0.006790 | 1.237e-07 | 0.011062 | 0.011518 | 0.012473 | 1.790e-07 | 0.006008 | 0.006715 | 0.007042 | 1.084e-07 | 0.006168 | 0.006629 | 0.006952 | 5.820e-08 | 0.006092 | 0.006293 | 0.007174 | 1.638e-07 | 0.53x | 0.91x | 0.92x | 0.97x |
| 2000000 | 0.021458 | 0.022499 | 0.024780 | 8.631e-07 | 0.041811 | 0.043058 | 0.044737 | 6.367e-07 | 0.021651 | 0.023066 | 0.024908 | 1.040e-06 | 0.022972 | 0.023543 | 0.026184 | 1.252e-06 | 0.023646 | 0.024058 | 0.024849 | 1.283e-07 | 0.52x | 0.98x | 0.96x | 0.94x |
| 8000000 | 0.088169 | 0.089812 | 0.091340 | 1.164e-06 | 0.168890 | 0.169638 | 0.175434 | 5.900e-06 | 0.088494 | 0.091892 | 0.093546 | 1.728e-06 | 0.091936 | 0.093187 | 0.094498 | 4.896e-07 | 0.092585 | 0.093727 | 0.098844 | 4.125e-06 | 0.53x | 0.98x | 0.96x | 0.96x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008485 | 0.008971 | 0.010116 | 2.455e-07 | 0.020507 | 0.020710 | 0.021745 | 2.248e-07 | 0.013490 | 0.013891 | 0.014899 | 2.112e-07 | 0.013327 | 0.013783 | 0.014518 | 1.696e-07 | 0.007479 | 0.007974 | 0.008544 | 1.668e-07 | 0.43x | 0.65x | 0.65x | 1.13x |
| 800000 | 0.038765 | 0.043105 | 0.051623 | 1.558e-05 | 0.089299 | 0.092857 | 0.108660 | 3.126e-05 | 0.057409 | 0.058468 | 0.059713 | 5.486e-07 | 0.053103 | 0.053977 | 0.055904 | 1.323e-06 | 0.032239 | 0.035238 | 0.040035 | 6.209e-06 | 0.46x | 0.74x | 0.80x | 1.22x |
| 3200000 | 0.201353 | 0.231211 | 0.542286 | 1.638e-02 | 0.437555 | 0.467708 | 0.472205 | 1.288e-04 | 0.272820 | 0.281053 | 0.362710 | 7.004e-04 | 0.256139 | 0.264505 | 0.342205 | 6.506e-04 | 0.176217 | 0.188283 | 0.203530 | 1.253e-04 | 0.49x | 0.82x | 0.87x | 1.23x |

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
| empty-process floor | control | control | 0.000694, 0.000807, 0.000613, 0.000661, 0.000595, 0.000599, 0.000617, 0.000657, 0.000591 | 0.000591 | 0.000617 | 0.000807 | 4.255e-09 |
| literal_search | 16000000 | talma | 0.007317, 0.007113, 0.007126, 0.006801, 0.006769, 0.007332, 0.007090, 0.007014, 0.006788 | 0.006769 | 0.007090 | 0.007332 | 4.133e-08 |
| literal_search | 16000000 | talma-parent | 0.007168, 0.006904, 0.007534, 0.006945, 0.007052, 0.007834, 0.007893, 0.007225, 0.008489 | 0.006904 | 0.007225 | 0.008489 | 2.524e-07 |
| literal_search | 16000000 | c0 | 0.015832, 0.016506, 0.016304, 0.015816, 0.016332, 0.016945, 0.015674, 0.016110, 0.020167 | 0.015674 | 0.016304 | 0.020167 | 1.700e-06 |
| literal_search | 16000000 | c2 | 0.006933, 0.006871, 0.007248, 0.007523, 0.008013, 0.007784, 0.007730, 0.007271, 0.008010 | 0.006871 | 0.007523 | 0.008013 | 1.654e-07 |
| literal_search | 16000000 | clang | 0.006456, 0.006132, 0.005933, 0.005665, 0.006027, 0.005561, 0.005982, 0.005935, 0.005535 | 0.005535 | 0.005935 | 0.006456 | 7.664e-08 |
| literal_search | 16000000 | rust | 0.005677, 0.005853, 0.006309, 0.006135, 0.005522, 0.006234, 0.005694, 0.006937, 0.006067 | 0.005522 | 0.006067 | 0.006937 | 1.643e-07 |
| literal_search | 64000000 | talma | 0.027691, 0.030426, 0.026159, 0.028083, 0.027416, 0.026951, 0.028745, 0.029642, 0.026782 | 0.026159 | 0.027691 | 0.030426 | 1.728e-06 |
| literal_search | 64000000 | talma-parent | 0.025394, 0.024576, 0.024663, 0.025580, 0.025167, 0.024562, 0.024860, 0.024481, 0.026417 | 0.024481 | 0.024860 | 0.026417 | 3.608e-07 |
| literal_search | 64000000 | c0 | 0.056933, 0.057695, 0.057104, 0.058014, 0.057400, 0.057859, 0.056770, 0.058818, 0.058926 | 0.056770 | 0.057695 | 0.058926 | 5.300e-07 |
| literal_search | 64000000 | c2 | 0.024357, 0.024869, 0.027056, 0.024935, 0.024148, 0.024713, 0.024521, 0.024517, 0.023606 | 0.023606 | 0.024521 | 0.027056 | 8.111e-07 |
| literal_search | 64000000 | clang | 0.017187, 0.017909, 0.017325, 0.018050, 0.018015, 0.020865, 0.017399, 0.016374, 0.017005 | 0.016374 | 0.017399 | 0.020865 | 1.438e-06 |
| literal_search | 64000000 | rust | 0.017054, 0.018427, 0.019088, 0.018135, 0.018707, 0.018958, 0.017900, 0.017182, 0.017501 | 0.017054 | 0.018135 | 0.019088 | 5.027e-07 |
| literal_search | 256000000 | talma | 0.099103, 0.099310, 0.098528, 0.106653, 0.097419, 0.110086, 0.113134, 0.098681, 0.099017 | 0.097419 | 0.099103 | 0.113134 | 3.087e-05 |
| literal_search | 256000000 | talma-parent | 0.098975, 0.105455, 0.111850, 0.104461, 0.103956, 0.106593, 0.107364, 0.107438, 0.102356 | 0.098975 | 0.105455 | 0.111850 | 1.162e-05 |
| literal_search | 256000000 | c0 | 0.253458, 0.239167, 0.252112, 0.244149, 0.270987, 0.240846, 0.232603, 0.242098, 0.239219 | 0.232603 | 0.242098 | 0.270987 | 1.150e-04 |
| literal_search | 256000000 | c2 | 0.093081, 0.092509, 0.093878, 0.093039, 0.093678, 0.091931, 0.092583, 0.092861, 0.092119 | 0.091931 | 0.092861 | 0.093878 | 3.776e-07 |
| literal_search | 256000000 | clang | 0.067175, 0.066888, 0.067123, 0.066678, 0.066571, 0.066514, 0.066425, 0.066207, 0.066676 | 0.066207 | 0.066676 | 0.067175 | 9.007e-08 |
| literal_search | 256000000 | rust | 0.069747, 0.069490, 0.068559, 0.069391, 0.069328, 0.069377, 0.069806, 0.071310, 0.069892 | 0.068559 | 0.069490 | 0.071310 | 4.788e-07 |
| dir_walk | 1024 | talma | 0.001805, 0.001517, 0.001382, 0.001373, 0.001285, 0.001641, 0.001648, 0.001416, 0.001342 | 0.001285 | 0.001416 | 0.001805 | 2.694e-08 |
| dir_walk | 1024 | talma-parent | 0.001642, 0.001287, 0.001301, 0.001521, 0.001348, 0.001525, 0.001660, 0.001689, 0.001291 | 0.001287 | 0.001521 | 0.001689 | 2.535e-08 |
| dir_walk | 1024 | c0 | 0.001287, 0.001249, 0.001512, 0.001703, 0.001559, 0.001657, 0.001359, 0.001330, 0.001407 | 0.001249 | 0.001407 | 0.001703 | 2.378e-08 |
| dir_walk | 1024 | c2 | 0.001286, 0.001352, 0.001578, 0.001327, 0.001275, 0.001569, 0.001518, 0.001611, 0.001629 | 0.001275 | 0.001518 | 0.001629 | 1.938e-08 |
| dir_walk | 1024 | clang | 0.001628, 0.001341, 0.001533, 0.001408, 0.001311, 0.001389, 0.001387, 0.001240, 0.001309 | 0.001240 | 0.001387 | 0.001628 | 1.278e-08 |
| dir_walk | 1024 | rust | 0.001420, 0.001761, 0.001688, 0.001458, 0.001761, 0.001869, 0.001804, 0.001625, 0.001469 | 0.001420 | 0.001688 | 0.001869 | 2.455e-08 |
| dir_walk | 4096 | talma | 0.003441, 0.002980, 0.004099, 0.003183, 0.003031, 0.002979, 0.002899, 0.003422, 0.003329 | 0.002899 | 0.003183 | 0.004099 | 1.237e-07 |
| dir_walk | 4096 | talma-parent | 0.003295, 0.003302, 0.002905, 0.003124, 0.002977, 0.003349, 0.003247, 0.003186, 0.002913 | 0.002905 | 0.003186 | 0.003349 | 2.677e-08 |
| dir_walk | 4096 | c0 | 0.003175, 0.003118, 0.003196, 0.003394, 0.003245, 0.003354, 0.003280, 0.003420, 0.002967 | 0.002967 | 0.003245 | 0.003420 | 1.848e-08 |
| dir_walk | 4096 | c2 | 0.003228, 0.003313, 0.003114, 0.003203, 0.003316, 0.002982, 0.003260, 0.003090, 0.002918 | 0.002918 | 0.003203 | 0.003316 | 1.794e-08 |
| dir_walk | 4096 | clang | 0.003217, 0.002912, 0.003190, 0.003289, 0.003371, 0.003272, 0.003580, 0.003006, 0.003139 | 0.002912 | 0.003217 | 0.003580 | 3.422e-08 |
| dir_walk | 4096 | rust | 0.003581, 0.003429, 0.003418, 0.003413, 0.003430, 0.003854, 0.003883, 0.003739, 0.003829 | 0.003413 | 0.003581 | 0.003883 | 3.772e-08 |
| dir_walk | 16384 | talma | 0.015309, 0.012917, 0.013401, 0.012823, 0.014014, 0.014591, 0.014012, 0.013398, 0.014555 | 0.012823 | 0.014012 | 0.015309 | 6.160e-07 |
| dir_walk | 16384 | talma-parent | 0.012709, 0.011389, 0.014203, 0.014791, 0.014141, 0.012961, 0.011340, 0.013758, 0.014356 | 0.011340 | 0.013758 | 0.014791 | 1.448e-06 |
| dir_walk | 16384 | c0 | 0.012289, 0.012118, 0.011085, 0.011861, 0.011430, 0.011271, 0.011151, 0.014473, 0.013169 | 0.011085 | 0.011861 | 0.014473 | 1.104e-06 |
| dir_walk | 16384 | c2 | 0.010795, 0.012154, 0.013915, 0.014414, 0.012427, 0.012202, 0.011227, 0.010259, 0.010491 | 0.010259 | 0.012154 | 0.014414 | 1.900e-06 |
| dir_walk | 16384 | clang | 0.011025, 0.010581, 0.010270, 0.010615, 0.010634, 0.010499, 0.010283, 0.010765, 0.011913 | 0.010270 | 0.010615 | 0.011913 | 2.219e-07 |
| dir_walk | 16384 | rust | 0.013357, 0.012507, 0.012284, 0.012627, 0.012076, 0.012380, 0.013032, 0.012570, 0.012771 | 0.012076 | 0.012570 | 0.013357 | 1.353e-07 |
| json_filter | 100000 | talma | 0.004008, 0.003790, 0.003971, 0.004336, 0.004050, 0.003965, 0.004012, 0.003780, 0.004084 | 0.003780 | 0.004008 | 0.004336 | 2.414e-08 |
| json_filter | 100000 | talma-parent | 0.003922, 0.003964, 0.004126, 0.004065, 0.004217, 0.003940, 0.004052, 0.004276, 0.003744 | 0.003744 | 0.004052 | 0.004276 | 2.358e-08 |
| json_filter | 100000 | c0 | 0.015854, 0.015959, 0.015592, 0.015610, 0.015731, 0.015883, 0.015759, 0.015973, 0.016020 | 0.015592 | 0.015854 | 0.016020 | 2.173e-08 |
| json_filter | 100000 | c2 | 0.005116, 0.005316, 0.005238, 0.005281, 0.004960, 0.005251, 0.005108, 0.004982, 0.004963 | 0.004960 | 0.005116 | 0.005316 | 1.809e-08 |
| json_filter | 100000 | clang | 0.003618, 0.003729, 0.003886, 0.003634, 0.003664, 0.003635, 0.003646, 0.003582, 0.003692 | 0.003582 | 0.003646 | 0.003886 | 7.095e-09 |
| json_filter | 100000 | rust | 0.003847, 0.003708, 0.003729, 0.003769, 0.003418, 0.003560, 0.003632, 0.003937, 0.003579 | 0.003418 | 0.003708 | 0.003937 | 2.225e-08 |
| json_filter | 400000 | talma | 0.014874, 0.013529, 0.013570, 0.013513, 0.013532, 0.013410, 0.013455, 0.013506, 0.013894 | 0.013410 | 0.013529 | 0.014874 | 1.897e-07 |
| json_filter | 400000 | talma-parent | 0.013947, 0.013811, 0.013691, 0.013107, 0.013701, 0.013239, 0.013363, 0.013841, 0.013381 | 0.013107 | 0.013691 | 0.013947 | 7.863e-08 |
| json_filter | 400000 | c0 | 0.061939, 0.062126, 0.061587, 0.062253, 0.061761, 0.061730, 0.061646, 0.064023, 0.061671 | 0.061587 | 0.061761 | 0.064023 | 5.167e-07 |
| json_filter | 400000 | c2 | 0.017992, 0.017968, 0.018296, 0.018202, 0.018378, 0.018184, 0.018102, 0.018408, 0.018007 | 0.017968 | 0.018184 | 0.018408 | 2.452e-08 |
| json_filter | 400000 | clang | 0.012037, 0.012093, 0.011732, 0.012001, 0.012004, 0.012303, 0.011874, 0.011624, 0.011938 | 0.011624 | 0.012001 | 0.012303 | 3.528e-08 |
| json_filter | 400000 | rust | 0.011899, 0.011713, 0.011699, 0.011800, 0.011696, 0.012043, 0.011412, 0.011874, 0.011571 | 0.011412 | 0.011713 | 0.012043 | 3.099e-08 |
| json_filter | 1600000 | talma | 0.051321, 0.051833, 0.051333, 0.051198, 0.051678, 0.051470, 0.051379, 0.052198, 0.051163 | 0.051163 | 0.051379 | 0.052198 | 1.010e-07 |
| json_filter | 1600000 | talma-parent | 0.052047, 0.051561, 0.051145, 0.053147, 0.051682, 0.051286, 0.051062, 0.050854, 0.051604 | 0.050854 | 0.051561 | 0.053147 | 4.170e-07 |
| json_filter | 1600000 | c0 | 0.248013, 0.247055, 0.244171, 0.244076, 0.247689, 0.244417, 0.246328, 0.246834, 0.245444 | 0.244076 | 0.246328 | 0.248013 | 2.076e-06 |
| json_filter | 1600000 | c2 | 0.070657, 0.072262, 0.071371, 0.070978, 0.071008, 0.071648, 0.071615, 0.072155, 0.071790 | 0.070657 | 0.071615 | 0.072262 | 2.634e-07 |
| json_filter | 1600000 | clang | 0.046067, 0.045543, 0.045413, 0.046463, 0.045252, 0.045308, 0.045266, 0.045581, 0.045479 | 0.045252 | 0.045479 | 0.046463 | 1.482e-07 |
| json_filter | 1600000 | rust | 0.044500, 0.044250, 0.045121, 0.043877, 0.044582, 0.044698, 0.044580, 0.045253, 0.045020 | 0.043877 | 0.044582 | 0.045253 | 1.682e-07 |
| expr_interp | 500000 | talma | 0.006019, 0.006790, 0.006482, 0.006748, 0.006536, 0.005921, 0.006000, 0.006078, 0.005818 | 0.005818 | 0.006078 | 0.006790 | 1.237e-07 |
| expr_interp | 500000 | talma-parent | 0.005905, 0.006391, 0.005960, 0.006503, 0.006561, 0.006007, 0.006221, 0.006321, 0.006435 | 0.005905 | 0.006321 | 0.006561 | 5.362e-08 |
| expr_interp | 500000 | c0 | 0.011954, 0.011691, 0.011062, 0.011374, 0.011775, 0.011518, 0.011170, 0.011205, 0.012473 | 0.011062 | 0.011518 | 0.012473 | 1.790e-07 |
| expr_interp | 500000 | c2 | 0.006008, 0.006297, 0.007013, 0.006675, 0.006374, 0.007042, 0.006715, 0.006843, 0.006839 | 0.006008 | 0.006715 | 0.007042 | 1.084e-07 |
| expr_interp | 500000 | clang | 0.006803, 0.006925, 0.006952, 0.006414, 0.006501, 0.006168, 0.006740, 0.006510, 0.006629 | 0.006168 | 0.006629 | 0.006952 | 5.820e-08 |
| expr_interp | 500000 | rust | 0.006710, 0.006112, 0.006092, 0.006188, 0.007074, 0.007174, 0.006293, 0.006136, 0.006738 | 0.006092 | 0.006293 | 0.007174 | 1.638e-07 |
| expr_interp | 2000000 | talma | 0.024780, 0.022091, 0.021458, 0.023798, 0.022759, 0.022499, 0.022345, 0.022286, 0.022808 | 0.021458 | 0.022499 | 0.024780 | 8.631e-07 |
| expr_interp | 2000000 | talma-parent | 0.022623, 0.022967, 0.022613, 0.021700, 0.022828, 0.022935, 0.023561, 0.022971, 0.024548 | 0.021700 | 0.022935 | 0.024548 | 5.246e-07 |
| expr_interp | 2000000 | c0 | 0.041811, 0.042307, 0.043273, 0.042978, 0.042913, 0.043849, 0.043482, 0.044737, 0.043058 | 0.041811 | 0.043058 | 0.044737 | 6.367e-07 |
| expr_interp | 2000000 | c2 | 0.024908, 0.023910, 0.024311, 0.022603, 0.022120, 0.024055, 0.022899, 0.021651, 0.023066 | 0.021651 | 0.023066 | 0.024908 | 1.040e-06 |
| expr_interp | 2000000 | clang | 0.023543, 0.023359, 0.023548, 0.026184, 0.023102, 0.023383, 0.022972, 0.025836, 0.023736 | 0.022972 | 0.023543 | 0.026184 | 1.252e-06 |
| expr_interp | 2000000 | rust | 0.023799, 0.023986, 0.024058, 0.024374, 0.023873, 0.024849, 0.024119, 0.024508, 0.023646 | 0.023646 | 0.024058 | 0.024849 | 1.283e-07 |
| expr_interp | 8000000 | talma | 0.090285, 0.090259, 0.088721, 0.088703, 0.088522, 0.090912, 0.091340, 0.088169, 0.089812 | 0.088169 | 0.089812 | 0.091340 | 1.164e-06 |
| expr_interp | 8000000 | talma-parent | 0.091269, 0.091728, 0.088358, 0.088690, 0.090293, 0.090801, 0.089500, 0.090097, 0.088302 | 0.088302 | 0.090097 | 0.091728 | 1.420e-06 |
| expr_interp | 8000000 | c0 | 0.169638, 0.169122, 0.172599, 0.170622, 0.169379, 0.168928, 0.168890, 0.175434, 0.174741 | 0.168890 | 0.169638 | 0.175434 | 5.900e-06 |
| expr_interp | 8000000 | c2 | 0.091535, 0.092161, 0.091892, 0.091319, 0.090946, 0.093546, 0.092633, 0.088494, 0.091976 | 0.088494 | 0.091892 | 0.093546 | 1.728e-06 |
| expr_interp | 8000000 | clang | 0.093187, 0.093296, 0.092525, 0.094498, 0.092503, 0.092959, 0.091936, 0.093655, 0.093291 | 0.091936 | 0.093187 | 0.094498 | 4.896e-07 |
| expr_interp | 8000000 | rust | 0.092585, 0.093292, 0.093595, 0.093573, 0.096282, 0.093727, 0.097110, 0.098844, 0.096376 | 0.092585 | 0.093727 | 0.098844 | 4.125e-06 |
| sort_map | 200000 | talma | 0.009637, 0.010116, 0.008971, 0.008852, 0.008485, 0.008636, 0.009154, 0.008651, 0.009226 | 0.008485 | 0.008971 | 0.010116 | 2.455e-07 |
| sort_map | 200000 | talma-parent | 0.008614, 0.008351, 0.009277, 0.008517, 0.009180, 0.009775, 0.009321, 0.008499, 0.008758 | 0.008351 | 0.008758 | 0.009775 | 2.078e-07 |
| sort_map | 200000 | c0 | 0.020650, 0.020635, 0.020710, 0.020507, 0.020527, 0.021428, 0.021667, 0.021185, 0.021745 | 0.020507 | 0.020710 | 0.021745 | 2.248e-07 |
| sort_map | 200000 | c2 | 0.014444, 0.013891, 0.014899, 0.014321, 0.013882, 0.013538, 0.013490, 0.013728, 0.014526 | 0.013490 | 0.013891 | 0.014899 | 2.112e-07 |
| sort_map | 200000 | clang | 0.014337, 0.013783, 0.013327, 0.013899, 0.013380, 0.013634, 0.013713, 0.014387, 0.014518 | 0.013327 | 0.013783 | 0.014518 | 1.696e-07 |
| sort_map | 200000 | rust | 0.007557, 0.007554, 0.007974, 0.007479, 0.008355, 0.008544, 0.008506, 0.008407, 0.007951 | 0.007479 | 0.007974 | 0.008544 | 1.668e-07 |
| sort_map | 800000 | talma | 0.051623, 0.043105, 0.038765, 0.046570, 0.044015, 0.039364, 0.040597, 0.041888, 0.047268 | 0.038765 | 0.043105 | 0.051623 | 1.558e-05 |
| sort_map | 800000 | talma-parent | 0.046156, 0.036812, 0.037008, 0.036871, 0.036905, 0.058544, 0.048898, 0.042909, 0.039489 | 0.036812 | 0.039489 | 0.058544 | 4.959e-05 |
| sort_map | 800000 | c0 | 0.096618, 0.108660, 0.095609, 0.090717, 0.089299, 0.092857, 0.092944, 0.089405, 0.092783 | 0.089299 | 0.092857 | 0.108660 | 3.126e-05 |
| sort_map | 800000 | c2 | 0.058468, 0.058673, 0.059325, 0.057409, 0.059713, 0.059320, 0.058045, 0.058123, 0.057755 | 0.057409 | 0.058468 | 0.059713 | 5.486e-07 |
| sort_map | 800000 | clang | 0.053931, 0.055869, 0.055414, 0.055859, 0.053245, 0.055904, 0.053977, 0.053103, 0.053376 | 0.053103 | 0.053977 | 0.055904 | 1.323e-06 |
| sort_map | 800000 | rust | 0.035238, 0.032678, 0.032241, 0.032239, 0.035817, 0.037896, 0.040035, 0.034224, 0.035524 | 0.032239 | 0.035238 | 0.040035 | 6.209e-06 |
| sort_map | 3200000 | talma | 0.542286, 0.515404, 0.364610, 0.231211, 0.211620, 0.201353, 0.204953, 0.256183, 0.227626 | 0.201353 | 0.231211 | 0.542286 | 1.638e-02 |
| sort_map | 3200000 | talma-parent | 0.298429, 0.325444, 0.350790, 0.297280, 0.282864, 0.226709, 0.339396, 0.286640, 0.289008 | 0.226709 | 0.297280 | 0.350790 | 1.195e-03 |
| sort_map | 3200000 | c0 | 0.469466, 0.468796, 0.468566, 0.472205, 0.453419, 0.450023, 0.451990, 0.467708, 0.437555 | 0.437555 | 0.467708 | 0.472205 | 1.288e-04 |
| sort_map | 3200000 | c2 | 0.275515, 0.279102, 0.293270, 0.281053, 0.272820, 0.296701, 0.274191, 0.362710, 0.298353 | 0.272820 | 0.281053 | 0.362710 | 7.004e-04 |
| sort_map | 3200000 | clang | 0.342205, 0.279766, 0.257160, 0.259005, 0.264698, 0.264505, 0.267172, 0.262207, 0.256139 | 0.256139 | 0.264505 | 0.342205 | 6.506e-04 |
| sort_map | 3200000 | rust | 0.176217, 0.200076, 0.176748, 0.177895, 0.188283, 0.203530, 0.201646, 0.180593, 0.200319 | 0.176217 | 0.188283 | 0.203530 | 1.253e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007225 | 0.007090 | -0.000135 | -1.87% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024860 | 0.027691 | 0.002831 | +11.39% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.105455 | 0.099103 | -0.006352 | -6.02% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001521 | 0.001416 | -0.000105 | -6.90% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003186 | 0.003183 | -0.000003 | -0.09% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.013758 | 0.014012 | 0.000254 | +1.85% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.004052 | 0.004008 | -0.000044 | -1.09% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013691 | 0.013529 | -0.000162 | -1.18% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051561 | 0.051379 | -0.000182 | -0.35% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006321 | 0.006078 | -0.000243 | -3.84% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022935 | 0.022499 | -0.000436 | -1.90% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.090097 | 0.089812 | -0.000285 | -0.32% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008758 | 0.008971 | 0.000213 | +2.43% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.039489 | 0.043105 | 0.003616 | +9.16% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.297280 | 0.231211 | -0.066069 | -22.22% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.91x; 64000000->256000000: 3.58x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.25x; 4096->16384: 4.40x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.38x; 400000->1600000: 3.80x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.70x; 2000000->8000000: 3.99x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.80x; 800000->3200000: 5.36x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251504 | 252008 | 252008 | 252004 | 252372 |
| dir_walk | 16384 | 19512 | 19512 | 19256 | 19208 | 19512 | 19512 |
| json_filter | 1600000 | 107292 | 107232 | 107556 | 107552 | 107556 | 108160 |
| expr_interp | 8000000 | 501512 | 501508 | 501684 | 502068 | 501996 | 502344 |
| sort_map | 3200000 | 26436 | 26508 | 26764 | 26764 | 26756 | 27340 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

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

| target | outcome | workload and largest size | Talma median (s) | C-O2 gcc med (s) | C-O2 clang med (s) | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|---|---|---|---:|---:|---:|---:|---:|---:|
| T-W1 | not met | literal_search, 256000000 buffer bytes | 0.099103 | 0.092861 | 0.066676 | 1.07x | 1.49x | 1.43x |
| T-W2 | not met | dir_walk, 16384 generated files | 0.014012 | 0.012154 | 0.010615 | 1.15x | 1.32x | 1.11x |
| T-W3 | not met | json_filter, 1600000 JSON records | 0.051379 | 0.071615 | 0.045479 | 0.72x | 1.13x | 1.15x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.089812 | 0.091892 | 0.093187 | 0.98x | 0.96x | 0.96x |
| T-W5 | semi-met | sort_map, 3200000 i64 elements | 0.231211 | 0.281053 | 0.264505 | 0.82x | 0.87x | 1.23x |

No target is marked `met`. Labels follow the three-way rule: `beat both`
when the Talma median is strictly below both C toolchain medians (`gcc -O2`
and `clang -O2`) and the Rust median; `semi-met` when it is strictly below both
C toolchain medians but not below Rust; `not met` otherwise. The five workloads
are raw unchecked kernels with generation included in timing; the raw profile
is the compiler diagnostic, and the production safe-peer profile is a separate
later tier.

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

The fresh `clang-peer` quiet-host session re-measured all five workloads with
both C toolchains. At 16384 files, `dir_walk` gcc C-O2 trials span
0.010259-0.014414 s (population variance 1.900e-06) and clang C-O2 trials span
0.010270-0.011913 s (population variance 2.219e-07); the Talma median 0.014012 s
trails gcc C-O2 0.012154 s (1.15x), clang C-O2 0.010615 s (1.32x), and Rust
0.012570 s (1.11x), so T-W2 is `not met` in this record. The previous
`peer-fairness` T-W2 `beat both` label rested on noisy gcc C-O2 trials and is
superseded by this clean re-measure. For `sort_map` at 3200000 elements, Talma
trials span 0.201353-0.542286 s (population variance 1.638e-02); T-W5 `semi-met`
rests on the recorded median 0.231211 s being below gcc C-O2 0.281053 s
(0.82x) and clang C-O2 0.264505 s (0.87x) but above Rust 0.188283 s (1.23x),
not on a stable C-O2 or Rust margin. No target is marked `met`.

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
