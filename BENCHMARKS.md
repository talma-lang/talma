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
| literal_search | 256000000 (buffer bytes) | 0.098242 | 0.231170 | 0.091433 | 0.065673 | 0.068840 | 0.42x | 1.07x | 1.50x | 1.43x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.009946 | 0.009830 | 0.009727 | 0.009915 | 0.011221 | 1.01x | 1.02x | 1.00x | 0.89x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050974 | 0.242144 | 0.070091 | 0.045081 | 0.044078 | 0.21x | 0.73x | 1.13x | 1.16x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.087167 | 0.166911 | 0.090712 | 0.091112 | 0.092255 | 0.52x | 0.96x | 0.96x | 0.94x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.238338 | 0.441689 | 0.265486 | 0.252190 | 0.168336 | 0.54x | 0.90x | 0.95x | 1.42x | byte-equal (`cmp` exit 0) |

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
| collections root | `collections/lib` |
| collections tree sha256 | `d4fd54a16395b84ed63e3d8b06718d3ad5ef1f8779fe40ef62705dec5a5c8790` |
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
| host loadavg | 0.22 0.42 0.79 1/4560 2834 |
| cpu frequency | 624.194 MHz |
| instrument floor | 0.000914 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-safe-peers-parent-MNicYJ/current/frozen.clif` (1752724 bytes, sha256 `ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-safe-peers-parent-MNicYJ/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent collections root | `/tmp/talma-safe-peers-parent-MNicYJ/collections/lib` |
| parent collections tree sha256 | `d4fd54a16395b84ed63e3d8b06718d3ad5ef1f8779fe40ef62705dec5a5c8790` |
| parent workload root | `/tmp/talma-safe-peers-parent-MNicYJ/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-safe-peers-parent-MNicYJ/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-safe-peers-parent-MNicYJ/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-safe-peers-parent-MNicYJ/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-safe-peers-parent-MNicYJ/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-safe-peers-parent-MNicYJ/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006556 | 0.006964 | 0.008067 | 1.689e-07 | 0.015196 | 0.015408 | 0.015941 | 4.237e-08 | 0.006503 | 0.006636 | 0.007153 | 5.357e-08 | 0.004864 | 0.005131 | 0.005683 | 5.197e-08 | 0.005067 | 0.005213 | 0.005919 | 1.052e-07 | 0.45x | 1.05x | 1.36x | 1.34x |
| 64000000 | 0.023456 | 0.024690 | 0.025883 | 3.936e-07 | 0.056211 | 0.057544 | 0.059488 | 1.225e-06 | 0.023384 | 0.024053 | 0.027225 | 1.704e-06 | 0.016384 | 0.017266 | 0.019321 | 7.766e-07 | 0.016914 | 0.017635 | 0.018800 | 4.435e-07 | 0.43x | 1.03x | 1.43x | 1.40x |
| 256000000 | 0.094841 | 0.098242 | 0.100091 | 2.782e-06 | 0.221277 | 0.231170 | 0.231744 | 1.369e-05 | 0.091131 | 0.091433 | 0.092082 | 1.038e-07 | 0.064989 | 0.065673 | 0.075393 | 9.725e-06 | 0.068427 | 0.068840 | 0.070904 | 7.754e-07 | 0.42x | 1.07x | 1.50x | 1.43x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001559 | 0.001600 | 0.001849 | 1.228e-08 | 0.001560 | 0.001567 | 0.001576 | 2.114e-11 | 0.001531 | 0.001564 | 0.001691 | 1.860e-09 | 0.001558 | 0.001596 | 0.001634 | 8.063e-10 | 0.001727 | 0.001740 | 0.001759 | 1.314e-10 | 1.02x | 1.02x | 1.00x | 0.92x |
| 4096 | 0.003210 | 0.003239 | 0.003827 | 4.589e-08 | 0.003024 | 0.003191 | 0.003229 | 4.193e-09 | 0.003055 | 0.003182 | 0.003380 | 9.643e-09 | 0.003167 | 0.003201 | 0.003548 | 1.271e-08 | 0.003584 | 0.003648 | 0.003878 | 1.379e-08 | 1.02x | 1.02x | 1.01x | 0.89x |
| 16384 | 0.009721 | 0.009946 | 0.013434 | 1.353e-06 | 0.009648 | 0.009830 | 0.010330 | 4.198e-08 | 0.009586 | 0.009727 | 0.010009 | 1.532e-08 | 0.009539 | 0.009915 | 0.010148 | 3.949e-08 | 0.011036 | 0.011221 | 0.011418 | 1.382e-08 | 1.01x | 1.02x | 1.00x | 0.89x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003856 | 0.003954 | 0.004088 | 4.505e-09 | 0.015562 | 0.015793 | 0.016215 | 4.950e-08 | 0.005024 | 0.005124 | 0.005392 | 1.320e-08 | 0.003502 | 0.003514 | 0.004186 | 4.417e-08 | 0.003483 | 0.003533 | 0.003939 | 2.348e-08 | 0.25x | 0.77x | 1.13x | 1.12x |
| 400000 | 0.012990 | 0.013243 | 0.013915 | 9.006e-08 | 0.060358 | 0.060823 | 0.062315 | 4.608e-07 | 0.017838 | 0.018534 | 0.018857 | 8.286e-08 | 0.011419 | 0.011795 | 0.012234 | 5.460e-08 | 0.011034 | 0.011352 | 0.012074 | 9.220e-08 | 0.22x | 0.71x | 1.12x | 1.17x |
| 1600000 | 0.050372 | 0.050974 | 0.051669 | 2.759e-07 | 0.241017 | 0.242144 | 0.244900 | 1.493e-06 | 0.069806 | 0.070091 | 0.071324 | 3.262e-07 | 0.044478 | 0.045081 | 0.047535 | 7.667e-07 | 0.043353 | 0.044078 | 0.044715 | 1.401e-07 | 0.21x | 0.73x | 1.13x | 1.16x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005819 | 0.006054 | 0.007634 | 3.365e-07 | 0.010946 | 0.011357 | 0.012114 | 1.681e-07 | 0.005865 | 0.006220 | 0.007430 | 2.036e-07 | 0.005885 | 0.006261 | 0.007086 | 1.277e-07 | 0.005967 | 0.006418 | 0.006952 | 1.173e-07 | 0.53x | 0.97x | 0.97x | 0.94x |
| 2000000 | 0.021173 | 0.022254 | 0.022790 | 2.650e-07 | 0.041859 | 0.042826 | 0.043859 | 3.790e-07 | 0.022116 | 0.023272 | 0.023791 | 2.767e-07 | 0.021746 | 0.022873 | 0.023735 | 4.304e-07 | 0.022095 | 0.023162 | 0.024141 | 4.956e-07 | 0.52x | 0.96x | 0.97x | 0.96x |
| 8000000 | 0.086228 | 0.087167 | 0.089267 | 9.587e-07 | 0.166311 | 0.166911 | 0.168266 | 3.875e-07 | 0.089257 | 0.090712 | 0.093194 | 1.504e-06 | 0.090064 | 0.091112 | 0.093114 | 6.723e-07 | 0.090575 | 0.092255 | 0.092871 | 6.353e-07 | 0.52x | 0.96x | 0.96x | 0.94x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008258 | 0.008578 | 0.009068 | 6.910e-08 | 0.020445 | 0.020851 | 0.021383 | 7.311e-08 | 0.013183 | 0.013885 | 0.014277 | 1.035e-07 | 0.012357 | 0.012725 | 0.013038 | 4.760e-08 | 0.007237 | 0.007529 | 0.008060 | 6.984e-08 | 0.41x | 0.62x | 0.67x | 1.14x |
| 800000 | 0.035759 | 0.038957 | 0.039895 | 1.925e-06 | 0.087598 | 0.089936 | 0.091113 | 1.138e-06 | 0.055784 | 0.056305 | 0.057508 | 2.905e-07 | 0.051676 | 0.053444 | 0.054894 | 1.075e-06 | 0.031078 | 0.031541 | 0.033593 | 8.816e-07 | 0.43x | 0.69x | 0.73x | 1.24x |
| 3200000 | 0.218883 | 0.238338 | 0.252709 | 9.532e-05 | 0.425832 | 0.441689 | 0.448540 | 6.399e-05 | 0.260559 | 0.265486 | 0.270704 | 1.048e-05 | 0.243919 | 0.252190 | 0.260451 | 3.265e-05 | 0.159806 | 0.168336 | 0.176451 | 4.286e-05 | 0.54x | 0.90x | 0.95x | 1.42x |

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
| empty-process floor | control | control | 0.000968, 0.000944, 0.000994, 0.000942, 0.000923, 0.000915, 0.000927, 0.000914, 0.000921 | 0.000914 | 0.000927 | 0.000994 | 6.471e-10 |
| literal_search | 16000000 | talma | 0.008067, 0.007494, 0.006556, 0.006937, 0.006964, 0.007219, 0.007196, 0.006913, 0.006893 | 0.006556 | 0.006964 | 0.008067 | 1.689e-07 |
| literal_search | 16000000 | talma-parent | 0.006977, 0.006814, 0.007324, 0.007944, 0.007505, 0.006824, 0.006520, 0.006949, 0.006987 | 0.006520 | 0.006977 | 0.007944 | 1.635e-07 |
| literal_search | 16000000 | c0 | 0.015486, 0.015408, 0.015352, 0.015497, 0.015941, 0.015325, 0.015565, 0.015196, 0.015271 | 0.015196 | 0.015408 | 0.015941 | 4.237e-08 |
| literal_search | 16000000 | c2 | 0.006504, 0.007086, 0.006538, 0.006503, 0.006830, 0.006636, 0.006829, 0.007153, 0.006628 | 0.006503 | 0.006636 | 0.007153 | 5.357e-08 |
| literal_search | 16000000 | clang | 0.005329, 0.005103, 0.005157, 0.005022, 0.004926, 0.004864, 0.005179, 0.005683, 0.005131 | 0.004864 | 0.005131 | 0.005683 | 5.197e-08 |
| literal_search | 16000000 | rust | 0.005418, 0.005213, 0.005078, 0.005067, 0.005911, 0.005120, 0.005919, 0.005225, 0.005099 | 0.005067 | 0.005213 | 0.005919 | 1.052e-07 |
| literal_search | 64000000 | talma | 0.025883, 0.023456, 0.024982, 0.024690, 0.024332, 0.024892, 0.024787, 0.024106, 0.024532 | 0.023456 | 0.024690 | 0.025883 | 3.936e-07 |
| literal_search | 64000000 | talma-parent | 0.024626, 0.025168, 0.024758, 0.025010, 0.023580, 0.025325, 0.024458, 0.026812, 0.024830 | 0.023580 | 0.024830 | 0.026812 | 6.593e-07 |
| literal_search | 64000000 | c0 | 0.059488, 0.058084, 0.056946, 0.057544, 0.056211, 0.059173, 0.056457, 0.058756, 0.057386 | 0.056211 | 0.057544 | 0.059488 | 1.225e-06 |
| literal_search | 64000000 | c2 | 0.024268, 0.026190, 0.025898, 0.027225, 0.023977, 0.023390, 0.024053, 0.023846, 0.023384 | 0.023384 | 0.024053 | 0.027225 | 1.704e-06 |
| literal_search | 64000000 | clang | 0.017178, 0.019321, 0.017655, 0.018126, 0.017266, 0.018089, 0.016384, 0.016588, 0.016675 | 0.016384 | 0.017266 | 0.019321 | 7.766e-07 |
| literal_search | 64000000 | rust | 0.018800, 0.017323, 0.018628, 0.018731, 0.017635, 0.017338, 0.018215, 0.017487, 0.016914 | 0.016914 | 0.017635 | 0.018800 | 4.435e-07 |
| literal_search | 256000000 | talma | 0.095141, 0.096462, 0.098242, 0.100091, 0.097683, 0.098902, 0.094841, 0.098674, 0.098382 | 0.094841 | 0.098242 | 0.100091 | 2.782e-06 |
| literal_search | 256000000 | talma-parent | 0.095127, 0.098444, 0.097296, 0.098092, 0.097056, 0.095015, 0.096420, 0.093143, 0.096702 | 0.093143 | 0.096702 | 0.098444 | 2.500e-06 |
| literal_search | 256000000 | c0 | 0.230062, 0.230250, 0.231314, 0.231170, 0.231231, 0.221277, 0.231744, 0.231194, 0.223214 | 0.221277 | 0.231170 | 0.231744 | 1.369e-05 |
| literal_search | 256000000 | c2 | 0.091364, 0.091406, 0.092082, 0.091368, 0.091820, 0.092082, 0.091433, 0.091131, 0.091762 | 0.091131 | 0.091433 | 0.092082 | 1.038e-07 |
| literal_search | 256000000 | clang | 0.067421, 0.065483, 0.065673, 0.064989, 0.065629, 0.065673, 0.065013, 0.075393, 0.065711 | 0.064989 | 0.065673 | 0.075393 | 9.725e-06 |
| literal_search | 256000000 | rust | 0.068840, 0.068840, 0.070904, 0.070619, 0.069282, 0.068427, 0.068714, 0.070303, 0.068801 | 0.068427 | 0.068840 | 0.070904 | 7.754e-07 |
| dir_walk | 1024 | talma | 0.001733, 0.001720, 0.001849, 0.001847, 0.001600, 0.001594, 0.001582, 0.001570, 0.001559 | 0.001559 | 0.001600 | 0.001849 | 1.228e-08 |
| dir_walk | 1024 | talma-parent | 0.001562, 0.001570, 0.001917, 0.001570, 0.001708, 0.001607, 0.001706, 0.001610, 0.001581 | 0.001562 | 0.001607 | 0.001917 | 1.183e-08 |
| dir_walk | 1024 | c0 | 0.001565, 0.001571, 0.001564, 0.001570, 0.001571, 0.001564, 0.001576, 0.001567, 0.001560 | 0.001560 | 0.001567 | 0.001576 | 2.114e-11 |
| dir_walk | 1024 | c2 | 0.001589, 0.001583, 0.001564, 0.001561, 0.001561, 0.001691, 0.001595, 0.001553, 0.001531 | 0.001531 | 0.001564 | 0.001691 | 1.860e-09 |
| dir_walk | 1024 | clang | 0.001634, 0.001603, 0.001560, 0.001566, 0.001563, 0.001558, 0.001596, 0.001627, 0.001613 | 0.001558 | 0.001596 | 0.001634 | 8.063e-10 |
| dir_walk | 1024 | rust | 0.001730, 0.001759, 0.001738, 0.001745, 0.001735, 0.001727, 0.001759, 0.001755, 0.001740 | 0.001727 | 0.001740 | 0.001759 | 1.314e-10 |
| dir_walk | 4096 | talma | 0.003827, 0.003253, 0.003215, 0.003638, 0.003239, 0.003231, 0.003210, 0.003215, 0.003244 | 0.003210 | 0.003239 | 0.003827 | 4.589e-08 |
| dir_walk | 4096 | talma-parent | 0.003111, 0.003245, 0.003360, 0.003095, 0.003212, 0.003182, 0.003191, 0.003222, 0.003226 | 0.003095 | 0.003212 | 0.003360 | 5.341e-09 |
| dir_walk | 4096 | c0 | 0.003184, 0.003199, 0.003184, 0.003191, 0.003213, 0.003024, 0.003084, 0.003229, 0.003215 | 0.003024 | 0.003191 | 0.003229 | 4.193e-09 |
| dir_walk | 4096 | c2 | 0.003060, 0.003055, 0.003184, 0.003206, 0.003171, 0.003380, 0.003061, 0.003232, 0.003182 | 0.003055 | 0.003182 | 0.003380 | 9.643e-09 |
| dir_walk | 4096 | clang | 0.003167, 0.003319, 0.003227, 0.003192, 0.003192, 0.003199, 0.003209, 0.003201, 0.003548 | 0.003167 | 0.003201 | 0.003548 | 1.271e-08 |
| dir_walk | 4096 | rust | 0.003600, 0.003584, 0.003648, 0.003878, 0.003865, 0.003626, 0.003870, 0.003664, 0.003637 | 0.003584 | 0.003648 | 0.003878 | 1.379e-08 |
| dir_walk | 16384 | talma | 0.013434, 0.010202, 0.010058, 0.009897, 0.011613, 0.009721, 0.009892, 0.009870, 0.009946 | 0.009721 | 0.009946 | 0.013434 | 1.353e-06 |
| dir_walk | 16384 | talma-parent | 0.010007, 0.009893, 0.010003, 0.010069, 0.009851, 0.010074, 0.009909, 0.009827, 0.009821 | 0.009821 | 0.009909 | 0.010074 | 9.008e-09 |
| dir_walk | 16384 | c0 | 0.009993, 0.009648, 0.010330, 0.009782, 0.009712, 0.009830, 0.009727, 0.009951, 0.010085 | 0.009648 | 0.009830 | 0.010330 | 4.198e-08 |
| dir_walk | 16384 | c2 | 0.010009, 0.009727, 0.009688, 0.009828, 0.009765, 0.009660, 0.009886, 0.009666, 0.009586 | 0.009586 | 0.009727 | 0.010009 | 1.532e-08 |
| dir_walk | 16384 | clang | 0.010032, 0.009988, 0.009915, 0.009685, 0.009683, 0.009977, 0.010148, 0.009539, 0.009644 | 0.009539 | 0.009915 | 0.010148 | 3.949e-08 |
| dir_walk | 16384 | rust | 0.011307, 0.011418, 0.011391, 0.011221, 0.011036, 0.011214, 0.011183, 0.011307, 0.011117 | 0.011036 | 0.011221 | 0.011418 | 1.382e-08 |
| json_filter | 100000 | talma | 0.003880, 0.003954, 0.004088, 0.003979, 0.003965, 0.003961, 0.003856, 0.003922, 0.003870 | 0.003856 | 0.003954 | 0.004088 | 4.505e-09 |
| json_filter | 100000 | talma-parent | 0.003934, 0.003884, 0.003883, 0.003922, 0.003935, 0.003908, 0.004095, 0.004142, 0.004132 | 0.003883 | 0.003934 | 0.004142 | 1.043e-08 |
| json_filter | 100000 | c0 | 0.015981, 0.015934, 0.015793, 0.015778, 0.015562, 0.016215, 0.015774, 0.016197, 0.015579 | 0.015562 | 0.015793 | 0.016215 | 4.950e-08 |
| json_filter | 100000 | c2 | 0.005090, 0.005081, 0.005279, 0.005115, 0.005124, 0.005024, 0.005392, 0.005300, 0.005192 | 0.005024 | 0.005124 | 0.005392 | 1.320e-08 |
| json_filter | 100000 | clang | 0.003514, 0.003686, 0.003502, 0.003536, 0.003512, 0.003509, 0.003506, 0.004186, 0.003555 | 0.003502 | 0.003514 | 0.004186 | 4.417e-08 |
| json_filter | 100000 | rust | 0.003803, 0.003545, 0.003542, 0.003519, 0.003483, 0.003489, 0.003939, 0.003533, 0.003490 | 0.003483 | 0.003533 | 0.003939 | 2.348e-08 |
| json_filter | 400000 | talma | 0.013915, 0.013274, 0.013082, 0.013753, 0.013273, 0.012990, 0.013243, 0.013171, 0.013050 | 0.012990 | 0.013243 | 0.013915 | 9.006e-08 |
| json_filter | 400000 | talma-parent | 0.013167, 0.013293, 0.013203, 0.012908, 0.012916, 0.013173, 0.013617, 0.013942, 0.013036 | 0.012908 | 0.013173 | 0.013942 | 1.005e-07 |
| json_filter | 400000 | c0 | 0.060665, 0.062156, 0.060885, 0.061494, 0.060823, 0.060358, 0.062315, 0.060647, 0.060523 | 0.060358 | 0.060823 | 0.062315 | 4.608e-07 |
| json_filter | 400000 | c2 | 0.018534, 0.018320, 0.018857, 0.018060, 0.017838, 0.018353, 0.018564, 0.018555, 0.018568 | 0.017838 | 0.018534 | 0.018857 | 8.286e-08 |
| json_filter | 400000 | clang | 0.011545, 0.011795, 0.011675, 0.011879, 0.011842, 0.011419, 0.011516, 0.011885, 0.012234 | 0.011419 | 0.011795 | 0.012234 | 5.460e-08 |
| json_filter | 400000 | rust | 0.011174, 0.011034, 0.011549, 0.012074, 0.011283, 0.011088, 0.011352, 0.011626, 0.011464 | 0.011034 | 0.011352 | 0.012074 | 9.220e-08 |
| json_filter | 1600000 | talma | 0.050537, 0.051669, 0.051658, 0.051324, 0.050974, 0.051634, 0.050457, 0.050558, 0.050372 | 0.050372 | 0.050974 | 0.051669 | 2.759e-07 |
| json_filter | 1600000 | talma-parent | 0.050848, 0.051531, 0.052850, 0.051045, 0.050637, 0.050963, 0.050568, 0.050545, 0.051700 | 0.050545 | 0.050963 | 0.052850 | 4.922e-07 |
| json_filter | 1600000 | c0 | 0.243365, 0.241150, 0.241017, 0.241883, 0.242194, 0.242144, 0.241614, 0.243743, 0.244900 | 0.241017 | 0.242144 | 0.244900 | 1.493e-06 |
| json_filter | 1600000 | c2 | 0.070991, 0.069953, 0.069806, 0.071324, 0.070091, 0.070152, 0.069932, 0.069837, 0.071111 | 0.069806 | 0.070091 | 0.071324 | 3.262e-07 |
| json_filter | 1600000 | clang | 0.045718, 0.044571, 0.045039, 0.045544, 0.047535, 0.045948, 0.045081, 0.044998, 0.044478 | 0.044478 | 0.045081 | 0.047535 | 7.667e-07 |
| json_filter | 1600000 | rust | 0.043765, 0.044122, 0.044715, 0.044112, 0.043353, 0.044326, 0.044078, 0.043708, 0.043774 | 0.043353 | 0.044078 | 0.044715 | 1.401e-07 |
| expr_interp | 500000 | talma | 0.006435, 0.007634, 0.007102, 0.006269, 0.006054, 0.006048, 0.006032, 0.005819, 0.005860 | 0.005819 | 0.006054 | 0.007634 | 3.365e-07 |
| expr_interp | 500000 | talma-parent | 0.006135, 0.005776, 0.005818, 0.005736, 0.005846, 0.006380, 0.005765, 0.005780, 0.005790 | 0.005736 | 0.005790 | 0.006380 | 4.241e-08 |
| expr_interp | 500000 | c0 | 0.011150, 0.011607, 0.011357, 0.010946, 0.011679, 0.012114, 0.011053, 0.011139, 0.012073 | 0.010946 | 0.011357 | 0.012114 | 1.681e-07 |
| expr_interp | 500000 | c2 | 0.007430, 0.006228, 0.005874, 0.006197, 0.006698, 0.006433, 0.006220, 0.006204, 0.005865 | 0.005865 | 0.006220 | 0.007430 | 2.036e-07 |
| expr_interp | 500000 | clang | 0.007086, 0.005887, 0.006262, 0.006261, 0.006378, 0.006310, 0.005903, 0.005885, 0.006021 | 0.005885 | 0.006261 | 0.007086 | 1.277e-07 |
| expr_interp | 500000 | rust | 0.005967, 0.005995, 0.006506, 0.006829, 0.006418, 0.006007, 0.006202, 0.006952, 0.006522 | 0.005967 | 0.006418 | 0.006952 | 1.173e-07 |
| expr_interp | 2000000 | talma | 0.022042, 0.022652, 0.021548, 0.022520, 0.021671, 0.021173, 0.022332, 0.022254, 0.022790 | 0.021173 | 0.022254 | 0.022790 | 2.650e-07 |
| expr_interp | 2000000 | talma-parent | 0.022347, 0.021859, 0.020760, 0.022739, 0.023157, 0.023178, 0.022379, 0.022059, 0.021745 | 0.020760 | 0.022347 | 0.023178 | 5.126e-07 |
| expr_interp | 2000000 | c0 | 0.043735, 0.042535, 0.043362, 0.043030, 0.042448, 0.042826, 0.041859, 0.042529, 0.043859 | 0.041859 | 0.042826 | 0.043859 | 3.790e-07 |
| expr_interp | 2000000 | c2 | 0.023481, 0.022859, 0.023316, 0.023202, 0.022276, 0.023791, 0.023272, 0.023384, 0.022116 | 0.022116 | 0.023272 | 0.023791 | 2.767e-07 |
| expr_interp | 2000000 | clang | 0.023064, 0.023735, 0.023051, 0.022873, 0.022221, 0.023462, 0.021902, 0.022300, 0.021746 | 0.021746 | 0.022873 | 0.023735 | 4.304e-07 |
| expr_interp | 2000000 | rust | 0.022161, 0.023989, 0.023162, 0.022095, 0.022637, 0.022987, 0.024141, 0.023379, 0.023734 | 0.022095 | 0.023162 | 0.024141 | 4.956e-07 |
| expr_interp | 8000000 | talma | 0.087907, 0.086228, 0.086777, 0.086765, 0.086898, 0.089267, 0.087545, 0.087167, 0.088978 | 0.086228 | 0.087167 | 0.089267 | 9.587e-07 |
| expr_interp | 8000000 | talma-parent | 0.087094, 0.086426, 0.086336, 0.087624, 0.086840, 0.088848, 0.086373, 0.088190, 0.085785 | 0.085785 | 0.086840 | 0.088848 | 8.739e-07 |
| expr_interp | 8000000 | c0 | 0.167156, 0.167625, 0.166311, 0.166589, 0.166692, 0.168266, 0.166911, 0.167865, 0.166673 | 0.166311 | 0.166911 | 0.168266 | 3.875e-07 |
| expr_interp | 8000000 | c2 | 0.090150, 0.092604, 0.089257, 0.090080, 0.090618, 0.093194, 0.091953, 0.090712, 0.091779 | 0.089257 | 0.090712 | 0.093194 | 1.504e-06 |
| expr_interp | 8000000 | clang | 0.091349, 0.091209, 0.090726, 0.090064, 0.091559, 0.090397, 0.090913, 0.093114, 0.091112 | 0.090064 | 0.091112 | 0.093114 | 6.723e-07 |
| expr_interp | 8000000 | rust | 0.092019, 0.092871, 0.092463, 0.091204, 0.090575, 0.092450, 0.092429, 0.090676, 0.092255 | 0.090575 | 0.092255 | 0.092871 | 6.353e-07 |
| sort_map | 200000 | talma | 0.009068, 0.008960, 0.008578, 0.008595, 0.008258, 0.008378, 0.008517, 0.008500, 0.008925 | 0.008258 | 0.008578 | 0.009068 | 6.910e-08 |
| sort_map | 200000 | talma-parent | 0.008453, 0.008162, 0.009021, 0.008804, 0.008567, 0.008495, 0.008664, 0.008163, 0.008003 | 0.008003 | 0.008495 | 0.009021 | 9.657e-08 |
| sort_map | 200000 | c0 | 0.020615, 0.020701, 0.020445, 0.021383, 0.021008, 0.020702, 0.020942, 0.021131, 0.020851 | 0.020445 | 0.020851 | 0.021383 | 7.311e-08 |
| sort_map | 200000 | c2 | 0.014277, 0.013930, 0.013372, 0.013740, 0.013183, 0.013594, 0.013898, 0.014061, 0.013885 | 0.013183 | 0.013885 | 0.014277 | 1.035e-07 |
| sort_map | 200000 | clang | 0.012357, 0.013038, 0.012812, 0.012725, 0.012879, 0.012620, 0.012515, 0.013018, 0.012574 | 0.012357 | 0.012725 | 0.013038 | 4.760e-08 |
| sort_map | 200000 | rust | 0.008060, 0.007337, 0.007368, 0.007850, 0.007529, 0.007464, 0.007763, 0.007823, 0.007237 | 0.007237 | 0.007529 | 0.008060 | 6.984e-08 |
| sort_map | 800000 | talma | 0.035759, 0.038956, 0.038965, 0.039324, 0.039895, 0.038957, 0.036134, 0.039384, 0.038926 | 0.035759 | 0.038957 | 0.039895 | 1.925e-06 |
| sort_map | 800000 | talma-parent | 0.037785, 0.040114, 0.039581, 0.037705, 0.039879, 0.040158, 0.038139, 0.039903, 0.039099 | 0.037705 | 0.039581 | 0.040158 | 9.117e-07 |
| sort_map | 800000 | c0 | 0.089598, 0.091113, 0.089839, 0.090964, 0.090431, 0.088631, 0.087598, 0.090511, 0.089936 | 0.087598 | 0.089936 | 0.091113 | 1.138e-06 |
| sort_map | 800000 | c2 | 0.055860, 0.056702, 0.057049, 0.056732, 0.056305, 0.056116, 0.055784, 0.056180, 0.057508 | 0.055784 | 0.056305 | 0.057508 | 2.905e-07 |
| sort_map | 800000 | clang | 0.054113, 0.052173, 0.051925, 0.051676, 0.053677, 0.053732, 0.054894, 0.052532, 0.053444 | 0.051676 | 0.053444 | 0.054894 | 1.075e-06 |
| sort_map | 800000 | rust | 0.031521, 0.031771, 0.031301, 0.033592, 0.031078, 0.032578, 0.031164, 0.033593, 0.031541 | 0.031078 | 0.031541 | 0.033593 | 8.816e-07 |
| sort_map | 3200000 | talma | 0.252709, 0.227657, 0.246003, 0.235282, 0.238338, 0.238512, 0.226435, 0.239506, 0.218883 | 0.218883 | 0.238338 | 0.252709 | 9.532e-05 |
| sort_map | 3200000 | talma-parent | 0.231377, 0.228342, 0.228556, 0.256704, 0.234452, 0.251648, 0.220903, 0.225527, 0.234524 | 0.220903 | 0.231377 | 0.256704 | 1.261e-04 |
| sort_map | 3200000 | c0 | 0.441689, 0.440758, 0.441976, 0.442521, 0.445614, 0.448540, 0.428255, 0.427683, 0.425832 | 0.425832 | 0.441689 | 0.448540 | 6.399e-05 |
| sort_map | 3200000 | c2 | 0.261870, 0.260559, 0.264052, 0.268218, 0.270704, 0.265529, 0.270039, 0.265486, 0.265177 | 0.260559 | 0.265486 | 0.270704 | 1.048e-05 |
| sort_map | 3200000 | clang | 0.252190, 0.247864, 0.251344, 0.259459, 0.247090, 0.257746, 0.258203, 0.260451, 0.243919 | 0.243919 | 0.252190 | 0.260451 | 3.265e-05 |
| sort_map | 3200000 | rust | 0.174912, 0.176451, 0.172347, 0.172244, 0.160855, 0.160069, 0.159806, 0.160737, 0.168336 | 0.159806 | 0.168336 | 0.176451 | 4.286e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.006977 | 0.006964 | -0.000013 | -0.19% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024830 | 0.024690 | -0.000140 | -0.56% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.096702 | 0.098242 | 0.001540 | +1.59% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001607 | 0.001600 | -0.000007 | -0.44% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003212 | 0.003239 | 0.000027 | +0.84% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009909 | 0.009946 | 0.000037 | +0.37% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003934 | 0.003954 | 0.000020 | +0.51% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013173 | 0.013243 | 0.000070 | +0.53% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.050963 | 0.050974 | 0.000011 | +0.02% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005790 | 0.006054 | 0.000264 | +4.56% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022347 | 0.022254 | -0.000093 | -0.42% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.086840 | 0.087167 | 0.000327 | +0.38% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008495 | 0.008578 | 0.000083 | +0.98% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.039581 | 0.038957 | -0.000624 | -1.58% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.231377 | 0.238338 | 0.006961 | +3.01% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.55x; 64000000->256000000: 3.98x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.02x; 4096->16384: 3.07x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.35x; 400000->1600000: 3.85x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.68x; 2000000->8000000: 3.92x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.54x; 800000->3200000: 6.12x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251508 | 251764 | 252068 | 251764 | 252348 |
| dir_walk | 16384 | 20560 | 20560 | 20560 | 20560 | 20560 | 20560 |
| json_filter | 1600000 | 107236 | 107288 | 107556 | 107792 | 107796 | 108164 |
| expr_interp | 8000000 | 501508 | 501504 | 501756 | 502008 | 501752 | 502308 |
| sort_map | 3200000 | 26504 | 26508 | 26764 | 27004 | 26764 | 27372 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Safe peers

Separate production safe-peer profile for the same five workloads and deterministic inputs: safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic Rust using `Vec`, slices, iterators, and standard collections with `#![forbid(unsafe_code)]`. C peers are unchanged and shared with the raw profile. The raw profile remains the compiler diagnostic; the safe profile is the product target.

## Safe peer conditions

| item | value |
|---|---|
| collections root | `collections/lib` |
| collections tree sha256 | `d4fd54a16395b84ed63e3d8b06718d3ad5ef1f8779fe40ef62705dec5a5c8790` |
| safe Talma include roots | `-I stdlib/lib -I collections/lib` |
| safe Rust flags | `-O` |
| safe output equality | raw stdout of talma-safe, rust-safe, talma, talma-parent, c0, c2, clang, and rust compared with `cmp` before timing (eight-way byte-equal) |
| profile contract | raw profile = raw unchecked kernels (gcc -O2, clang -O2, raw Rust rustc -O, raw Talma) is the compiler diagnostic; safe profile = safe idiomatic Talma and safe idiomatic Rust with C peers unchanged is the product target; safety tax = safe/raw median ratios |

## Safe source identity

| workload | language | source | sha256 |
|---|---|---|---|
| literal_search | talma-safe | `benchmarks/workloads/literal_search/safe/literal_search.talma` | `4f4b8e17787c278e3f8f6a8aa3ebf561f6e1a75459c29ec82fdfefa880caf1ee` |
| literal_search | rust-safe | `benchmarks/workloads/literal_search/safe/literal_search.rs` | `4f6b33c3bf07dae8dc458113ab1bbfc267e2168f907ac992a08c9caea593924c` |
| literal_search | c-shared | `benchmarks/workloads/literal_search/literal_search.c` | `084c5c316bdf15ef3f0b84298be1b3ec91d2cb55b552a1ee2d1506ebf2ca2de9` |
| dir_walk | talma-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.talma` | `fd07033033fe293ed03181016cec36ba8024177bfcb3eb25f54591c1102a1ae7` |
| dir_walk | rust-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.rs` | `75bdabafc865fdb7e65a7097629cdbac68b2f87a824edb05b36ac6f0969b7db6` |
| dir_walk | c-shared | `benchmarks/workloads/dir_walk/dir_walk.c` | `ed74f71ee4537ed5aeb66c057c260832f2e708b0ab2b7ee535c658d957e2c8f2` |
| json_filter | talma-safe | `benchmarks/workloads/json_filter/safe/json_filter.talma` | `3f11078946ee6d814b4c473f74e865f710d949505ede4ab88b1501369db7e90c` |
| json_filter | rust-safe | `benchmarks/workloads/json_filter/safe/json_filter.rs` | `5d7532dfb88edd2e39e3ebdf30565bfb5d6ba989ed02cea2b1319337adc16d8d` |
| json_filter | c-shared | `benchmarks/workloads/json_filter/json_filter.c` | `eb935560503fe948a259214abd2e327c408fa60fdac69efcf13799f2fdcbaa07` |
| expr_interp | talma-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.talma` | `5923431b9a80ad30b633d4b52f76eeb4ab020be43bacb0ba78ff1b6276599a1e` |
| expr_interp | rust-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.rs` | `2b6749a50821309abeaa55d619d75e84ee7f5ee14da6f6afd2c7c5baa8cdb187` |
| expr_interp | c-shared | `benchmarks/workloads/expr_interp/expr_interp.c` | `14708439d23245dec00b1bae7433e8787000775cc38757edf3441c76d9500669` |
| sort_map | talma-safe | `benchmarks/workloads/sort_map/safe/sort_map.talma` | `d57e49a72f7735502607296d7f35b1b15ec822114072259acc17495592c8d734` |
| sort_map | rust-safe | `benchmarks/workloads/sort_map/safe/sort_map.rs` | `f0642c9ada6a25eb3ccbfd01081f9c87404451b2b633e256d393e1d3804bccff` |
| sort_map | c-shared | `benchmarks/workloads/sort_map/sort_map.c` | `8bb010d47dae978ea1b6a2733141045b084c1895afe7b8c586e38c9ded83a442` |

Safe sources are new in this tier and absent from the `tier/clang-peer` parent tree. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 1.288644 | 0.088246 | 0.091433 | 0.065673 | 14.09x | 19.62x | 14.60x | 13.12x | 1.28x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.011125 | 0.011286 | 0.009727 | 0.009915 | 1.14x | 1.12x | 0.99x | 1.12x | 1.01x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 2.881428 | 0.054499 | 0.070091 | 0.045081 | 41.11x | 63.92x | 52.87x | 56.53x | 1.24x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 2.101238 | 0.098771 | 0.090712 | 0.091112 | 23.16x | 23.06x | 21.27x | 24.11x | 1.07x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 2.838587 | 0.262864 | 0.265486 | 0.252190 | 10.69x | 11.26x | 10.80x | 11.91x | 1.56x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.081616 | 0.082343 | 0.083590 | 4.110e-07 | 0.006123 | 0.006912 | 0.007941 | 3.542e-07 | 12.41x | 16.05x | 11.91x | 11.82x | 1.33x |
| 64000000 | 0.322444 | 0.323492 | 0.325632 | 8.800e-07 | 0.020602 | 0.022314 | 0.024456 | 1.658e-06 | 13.45x | 18.74x | 14.50x | 13.10x | 1.27x |
| 256000000 | 1.284189 | 1.288644 | 1.291094 | 5.650e-06 | 0.081133 | 0.088246 | 0.105302 | 5.791e-05 | 14.09x | 19.62x | 14.60x | 13.12x | 1.28x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001558 | 0.001666 | 0.001690 | 1.354e-09 | 0.001651 | 0.001747 | 0.001857 | 2.776e-09 | 1.07x | 1.04x | 0.95x | 1.04x | 1.00x |
| 4096 | 0.003446 | 0.003572 | 0.003747 | 9.104e-09 | 0.003534 | 0.003658 | 0.003816 | 4.850e-09 | 1.12x | 1.12x | 0.98x | 1.10x | 1.00x |
| 16384 | 0.011063 | 0.011125 | 0.011386 | 1.105e-08 | 0.011149 | 0.011286 | 0.011721 | 3.156e-08 | 1.14x | 1.12x | 0.99x | 1.12x | 1.01x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.177650 | 0.178749 | 0.180430 | 1.059e-06 | 0.004114 | 0.004155 | 0.004362 | 8.697e-09 | 34.88x | 50.87x | 43.02x | 45.21x | 1.18x |
| 400000 | 0.712786 | 0.715445 | 0.719161 | 3.664e-06 | 0.013938 | 0.014410 | 0.014593 | 6.222e-08 | 38.60x | 60.66x | 49.65x | 54.02x | 1.27x |
| 1600000 | 2.874915 | 2.881428 | 2.898256 | 6.850e-05 | 0.053616 | 0.054499 | 0.055039 | 3.010e-07 | 41.11x | 63.92x | 52.87x | 56.53x | 1.24x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.130755 | 0.133283 | 0.134339 | 1.294e-06 | 0.006525 | 0.007020 | 0.007475 | 6.355e-08 | 21.43x | 21.29x | 18.99x | 22.02x | 1.09x |
| 2000000 | 0.521100 | 0.528351 | 0.613508 | 7.586e-04 | 0.024240 | 0.025500 | 0.027100 | 6.528e-07 | 22.70x | 23.10x | 20.72x | 23.74x | 1.10x |
| 8000000 | 2.089633 | 2.101238 | 2.417442 | 9.977e-03 | 0.096750 | 0.098771 | 0.099647 | 1.021e-06 | 23.16x | 23.06x | 21.27x | 24.11x | 1.07x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.130845 | 0.131732 | 0.133663 | 9.732e-07 | 0.013419 | 0.013712 | 0.014021 | 3.929e-08 | 9.49x | 10.35x | 9.61x | 15.36x | 1.82x |
| 800000 | 0.580355 | 0.591957 | 0.604610 | 6.139e-05 | 0.056283 | 0.057266 | 0.058206 | 4.640e-07 | 10.51x | 11.08x | 10.34x | 15.20x | 1.82x |
| 3200000 | 2.666026 | 2.838587 | 3.123739 | 1.954e-02 | 0.259196 | 0.262864 | 0.267540 | 5.903e-06 | 10.69x | 11.26x | 10.80x | 11.91x | 1.56x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.082386, 0.082343, 0.081802, 0.081771, 0.081616, 0.083246, 0.082706, 0.082079, 0.083590 | 0.081616 | 0.082343 | 0.083590 | 4.110e-07 |
| literal_search | 16000000 | rust-safe | 0.007941, 0.007271, 0.006986, 0.006912, 0.006299, 0.007290, 0.006303, 0.006123, 0.006151 | 0.006123 | 0.006912 | 0.007941 | 3.542e-07 |
| literal_search | 64000000 | talma-safe | 0.324180, 0.322962, 0.323573, 0.322659, 0.325632, 0.324504, 0.323447, 0.323492, 0.322444 | 0.322444 | 0.323492 | 0.325632 | 8.800e-07 |
| literal_search | 64000000 | rust-safe | 0.022065, 0.022438, 0.023541, 0.020615, 0.020602, 0.024456, 0.022094, 0.024074, 0.022314 | 0.020602 | 0.022314 | 0.024456 | 1.658e-06 |
| literal_search | 256000000 | talma-safe | 1.288527, 1.291094, 1.290556, 1.289934, 1.284189, 1.288644, 1.288003, 1.284293, 1.289741 | 1.284189 | 1.288644 | 1.291094 | 5.650e-06 |
| literal_search | 256000000 | rust-safe | 0.084648, 0.085345, 0.090065, 0.105302, 0.089848, 0.081133, 0.088246, 0.082000, 0.099624 | 0.081133 | 0.088246 | 0.105302 | 5.791e-05 |
| dir_walk | 1024 | talma-safe | 0.001690, 0.001666, 0.001674, 0.001684, 0.001667, 0.001660, 0.001666, 0.001558, 0.001663 | 0.001558 | 0.001666 | 0.001690 | 1.354e-09 |
| dir_walk | 1024 | rust-safe | 0.001775, 0.001710, 0.001651, 0.001746, 0.001743, 0.001747, 0.001857, 0.001788, 0.001758 | 0.001651 | 0.001747 | 0.001857 | 2.776e-09 |
| dir_walk | 4096 | talma-safe | 0.003747, 0.003746, 0.003691, 0.003446, 0.003561, 0.003564, 0.003540, 0.003629, 0.003572 | 0.003446 | 0.003572 | 0.003747 | 9.104e-09 |
| dir_walk | 4096 | rust-safe | 0.003716, 0.003534, 0.003660, 0.003665, 0.003654, 0.003639, 0.003658, 0.003650, 0.003816 | 0.003534 | 0.003658 | 0.003816 | 4.850e-09 |
| dir_walk | 16384 | talma-safe | 0.011386, 0.011071, 0.011063, 0.011322, 0.011116, 0.011125, 0.011145, 0.011118, 0.011154 | 0.011063 | 0.011125 | 0.011386 | 1.105e-08 |
| dir_walk | 16384 | rust-safe | 0.011286, 0.011193, 0.011435, 0.011149, 0.011535, 0.011229, 0.011245, 0.011721, 0.011456 | 0.011149 | 0.011286 | 0.011721 | 3.156e-08 |
| json_filter | 100000 | talma-safe | 0.177661, 0.177650, 0.177858, 0.178749, 0.179339, 0.180430, 0.179923, 0.179584, 0.177700 | 0.177650 | 0.178749 | 0.180430 | 1.059e-06 |
| json_filter | 100000 | rust-safe | 0.004362, 0.004155, 0.004117, 0.004115, 0.004114, 0.004356, 0.004214, 0.004141, 0.004222 | 0.004114 | 0.004155 | 0.004362 | 8.697e-09 |
| json_filter | 400000 | talma-safe | 0.717582, 0.718086, 0.715445, 0.714916, 0.719161, 0.715144, 0.712786, 0.714836, 0.717577 | 0.712786 | 0.715445 | 0.719161 | 3.664e-06 |
| json_filter | 400000 | rust-safe | 0.014416, 0.014593, 0.013938, 0.013996, 0.014583, 0.014239, 0.014410, 0.014050, 0.014583 | 0.013938 | 0.014410 | 0.014593 | 6.222e-08 |
| json_filter | 1600000 | talma-safe | 2.879828, 2.874915, 2.878797, 2.898119, 2.882999, 2.881428, 2.875048, 2.883801, 2.898256 | 2.874915 | 2.881428 | 2.898256 | 6.850e-05 |
| json_filter | 1600000 | rust-safe | 0.053616, 0.054499, 0.054997, 0.055039, 0.054997, 0.054781, 0.053937, 0.053617, 0.054471 | 0.053616 | 0.054499 | 0.055039 | 3.010e-07 |
| expr_interp | 500000 | talma-safe | 0.133462, 0.133919, 0.133283, 0.130755, 0.132334, 0.131217, 0.133028, 0.134339, 0.133460 | 0.130755 | 0.133283 | 0.134339 | 1.294e-06 |
| expr_interp | 500000 | rust-safe | 0.007475, 0.006525, 0.006989, 0.007201, 0.006854, 0.007258, 0.007020, 0.006995, 0.007110 | 0.006525 | 0.007020 | 0.007475 | 6.355e-08 |
| expr_interp | 2000000 | talma-safe | 0.529626, 0.529828, 0.521100, 0.521971, 0.528743, 0.613508, 0.526737, 0.528351, 0.524781 | 0.521100 | 0.528351 | 0.613508 | 7.586e-04 |
| expr_interp | 2000000 | rust-safe | 0.026323, 0.025910, 0.024949, 0.024240, 0.025500, 0.025421, 0.026245, 0.027100, 0.025063 | 0.024240 | 0.025500 | 0.027100 | 6.528e-07 |
| expr_interp | 8000000 | talma-safe | 2.110132, 2.417442, 2.112819, 2.104146, 2.092267, 2.095732, 2.089633, 2.101238, 2.097596 | 2.089633 | 2.101238 | 2.417442 | 9.977e-03 |
| expr_interp | 8000000 | rust-safe | 0.099647, 0.099007, 0.099475, 0.099040, 0.098435, 0.098771, 0.096903, 0.096750, 0.097629 | 0.096750 | 0.098771 | 0.099647 | 1.021e-06 |
| sort_map | 200000 | talma-safe | 0.131622, 0.131680, 0.133369, 0.130845, 0.131732, 0.133421, 0.131589, 0.133153, 0.133663 | 0.130845 | 0.131732 | 0.133663 | 9.732e-07 |
| sort_map | 200000 | rust-safe | 0.013838, 0.013923, 0.013419, 0.013712, 0.014021, 0.013938, 0.013527, 0.013643, 0.013554 | 0.013419 | 0.013712 | 0.014021 | 3.929e-08 |
| sort_map | 800000 | talma-safe | 0.591037, 0.582159, 0.580355, 0.590050, 0.592281, 0.591957, 0.604610, 0.601755, 0.600089 | 0.580355 | 0.591957 | 0.604610 | 6.139e-05 |
| sort_map | 800000 | rust-safe | 0.058206, 0.056346, 0.057531, 0.057266, 0.056477, 0.056474, 0.057784, 0.057606, 0.056283 | 0.056283 | 0.057266 | 0.058206 | 4.640e-07 |
| sort_map | 3200000 | talma-safe | 3.123739, 2.900578, 3.081703, 2.838587, 2.970678, 2.769975, 2.666026, 2.822056, 2.812015 | 2.666026 | 2.838587 | 3.123739 | 1.954e-02 |
| sort_map | 3200000 | rust-safe | 0.259196, 0.262864, 0.261952, 0.267540, 0.262766, 0.266308, 0.260596, 0.263447, 0.262986 | 0.259196 | 0.262864 | 0.267540 | 5.903e-06 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 265624 | 252360 | 251764 | 252068 | 251764 | 251508 | 252348 |
| dir_walk | 16384 | 20560 | 20560 | 20560 | 20560 | 20560 | 20560 | 20560 |
| json_filter | 1600000 | 107304 | 108132 | 107556 | 107792 | 107796 | 107236 | 108164 |
| expr_interp | 8000000 | 501508 | 502060 | 501756 | 502008 | 501752 | 501508 | 502308 |
| sort_map | 3200000 | 26516 | 27372 | 26764 | 27004 | 26764 | 26504 | 27372 |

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
- Safe peers use public stdlib/collections APIs for safe Talma and safe Rust uses `#![forbid(unsafe_code)]`; the C peers are unchanged and shared with the raw profile. Safe timings are child-only in parent mode.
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

| target | outcome | profile | workload and largest size | Talma median (s) | C-O2 gcc med (s) | C-O2 clang med (s) | peer median (s) | T/C-O2 gcc | T/C-O2 clang | T/peer | safety tax |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| T-W1 | not met | raw | literal_search, 256000000 buffer bytes | 0.098242 | 0.091433 | 0.065673 | 0.068840 (raw Rust) | 1.07x | 1.50x | 1.43x | - |
| T-W2 | not met | raw | dir_walk, 16384 generated files | 0.009946 | 0.009727 | 0.009915 | 0.011221 (raw Rust) | 1.02x | 1.00x | 0.89x | - |
| T-W3 | not met | raw | json_filter, 1600000 JSON records | 0.050974 | 0.070091 | 0.045081 | 0.044078 (raw Rust) | 0.73x | 1.13x | 1.16x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 8-instruction groups | 0.087167 | 0.090712 | 0.091112 | 0.092255 (raw Rust) | 0.96x | 0.96x | 0.94x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 i64 elements | 0.238338 | 0.265486 | 0.252190 | 0.168336 (raw Rust) | 0.90x | 0.95x | 1.42x | - |
| S-W1 | not met | safe | literal_search, 256000000 buffer bytes | 1.288644 | 0.091433 | 0.065673 | 0.088246 (safe Rust) | 14.09x | 19.62x | 14.60x | Safe Talma/raw Talma 13.12x; Safe Rust/raw Rust 1.28x |
| S-W2 | not met | safe | dir_walk, 16384 generated files | 0.011125 | 0.009727 | 0.009915 | 0.011286 (safe Rust) | 1.14x | 1.12x | 0.99x | Safe Talma/raw Talma 1.12x; Safe Rust/raw Rust 1.01x |
| S-W3 | not met | safe | json_filter, 1600000 JSON records | 2.881428 | 0.070091 | 0.045081 | 0.054499 (safe Rust) | 41.11x | 63.92x | 52.87x | Safe Talma/raw Talma 56.53x; Safe Rust/raw Rust 1.24x |
| S-W4 | not met | safe | expr_interp, 8000000 8-instruction groups | 2.101238 | 0.090712 | 0.091112 | 0.098771 (safe Rust) | 23.16x | 23.06x | 21.27x | Safe Talma/raw Talma 24.11x; Safe Rust/raw Rust 1.07x |
| S-W5 | not met | safe | sort_map, 3200000 i64 elements | 2.838587 | 0.265486 | 0.252190 | 0.262864 (safe Rust) | 10.69x | 11.26x | 10.80x | Safe Talma/raw Talma 11.91x; Safe Rust/raw Rust 1.56x |

No target is marked `met`. Raw labels `T-W1`..`T-W5` follow the three-way rule:
`beat both` when the raw Talma median is strictly below both C toolchain medians
(`gcc -O2` and `clang -O2`) and the raw Rust median; `semi-met` when it is strictly
below both C toolchain medians but not below raw Rust; `not met` otherwise. Safe
labels `S-W1`..`S-W5` use the same rule with the safe Talma median against `gcc -O2`,
`clang -O2`, and safe Rust medians. Both profiles use the same deterministic inputs
and byte-identical outputs. The raw profile is the compiler diagnostic: raw unchecked
kernels (C `gcc -O2` and `clang -O2`, raw Rust `rustc -O`, raw Talma) with generation
included in timing. The safe profile is the product target: safe idiomatic Talma
using public stdlib/collections APIs and safe idiomatic Rust with
`#![forbid(unsafe_code)]`, with C peers unchanged; safety tax is recorded as
safe/raw median ratios. The peer contract is falsified by a recorded source audit
finding an `unsafe`/raw-pointer/allocator kernel, a hidden slice-compare shortcut,
or an algorithm/output difference.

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

The fresh `safe-peers` quiet-host parent-mode session re-measured both profiles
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
