# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (2479319 bytes, sha256 `14150a2d4a651445f353078fc19a695f223e86422aecd6241d43b60b5dbc5402`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`). Self-compile median wall time 0.282747 s (min 0.280580 s, max 0.288459 s, population variance 5.964e-06), peak RSS 201644 KiB, interposer malloc/free/live/requested bytes 4467617/48285/4419332/160022728. Scaling medians: single-file single M=250=0.005108 s, single M=500=0.008923 s, single M=1000=0.017608 s; modules modules K=10 per=25=0.004796 s, modules K=20 per=25=0.009127 s, modules K=40 per=25=0.017877 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.282747 |
| self-compile peak RSS (KiB) | 201644 |
| self-compile malloc count | 4467617 |
| self-compile free count | 48285 |
| self-compile live count | 4419332 |
| self-compile requested bytes | 160022728 |
| single M=250 median (s) | 0.005108 |
| single M=500 median (s) | 0.008923 |
| single M=1000 median (s) | 0.017608 |
| modules K=10 per=25 median (s) | 0.004796 |
| modules K=20 per=25 median (s) | 0.009127 |
| modules K=40 per=25 median (s) | 0.017877 |
| seed | `current/frozen.clif` (2479319 bytes, sha256 `14150a2d4a651445f353078fc19a695f223e86422aecd6241d43b60b5dbc5402`) |
| source | `current/src/compiler.talma` (sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`) |
| record | `/tmp/wfh-BENCHMARKS-fix.md` |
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
| seed size | 2479319 bytes |
| seed sha256 | `14150a2d4a651445f353078fc19a695f223e86422aecd6241d43b60b5dbc5402` |
| source path | `current/src/compiler.talma` |
| source sha256 | `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.22 0.23 0.44 1/2027 2392 |
| cpu frequency | 5486.880 MHz |
| empty-process floor | 0.000886 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/wfh-parent/current/frozen.clif` |
| parent source | /tmp/wfh-parent/current/src/compiler.talma |
| parent lib | /tmp/wfh-parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-38_6exaw/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 4442100095 | 4442100096 | 1 | +0.0000% | `14150a2d4a651445f353078fc19a695f223e86422aecd6241d43b60b5dbc5402` | `14150a2d4a651445f353078fc19a695f223e86422aecd6241d43b60b5dbc5402` |
| single M=250 | 69137267 | 69137268 | 1 | +0.0000% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 142952943 | 142952944 | 1 | +0.0000% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 303712144 | 303712145 | 1 | +0.0000% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 62024673 | 62024674 | 1 | +0.0000% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 130930324 | 130930325 | 1 | +0.0000% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 278955077 | 278955078 | 1 | +0.0000% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.280580 | 0.282747 | 0.288459 | 5.964e-06 | 2479319 | `14150a2d4a651445f353078fc19a695f223e86422aecd6241d43b60b5dbc5402` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 201644 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=4467617 free=48285 live=4419332 requested_bytes=160022728`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 201644 |
| malloc count | 4467617 |
| free count | 48285 |
| live count | 4419332 |
| requested bytes | 160022728 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004931 | 0.005108 | 0.005542 | 4.252e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008683 | 0.008923 | 0.009172 | 1.763e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.75x |
| single M=1000 | 1000 | 0.017407 | 0.017608 | 0.018701 | 2.250e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 1.97x |

Step median ratios: single M=250->single M=500: 1.75x; single M=500->single M=1000: 1.97x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004743 | 0.004796 | 0.005256 | 3.638e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008801 | 0.009127 | 0.009617 | 8.457e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.90x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017016 | 0.017877 | 0.018591 | 2.387e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 1.96x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.90x; modules K=20 per=25->modules K=40 per=25: 1.96x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 2479319 bytes, sha256 `14150a2d4a651445f353078fc19a695f223e86422aecd6241d43b60b5dbc5402`).
Controlled-input self-compile: parent compiler built from `/tmp/wfh-parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.001001, 0.000969, 0.000957, 0.000940, 0.000898, 0.000886, 0.001162, 0.001002, 0.000984 | 0.000886 | 0.000969 | 0.001162 | 5.758e-09 |
| self-compile | child | 0.288459, 0.282747, 0.280580, 0.281230, 0.281850, 0.280698, 0.282757, 0.285815, 0.283511 | 0.280580 | 0.282747 | 0.288459 | 5.964e-06 |
| self-compile | parent | 0.266765, 0.262676, 0.262228, 0.263017, 0.262549, 0.266442, 0.261044, 0.260816, 0.263667 | 0.260816 | 0.262676 | 0.266765 | 3.936e-06 |
| controlled-input self-compile | child | 0.288459, 0.282747, 0.280580, 0.281230, 0.281850, 0.280698, 0.282757, 0.285815, 0.283511 | 0.280580 | 0.282747 | 0.288459 | 5.964e-06 |
| controlled-input self-compile | parent | 0.282647, 0.283908, 0.280833, 0.280547, 0.279805, 0.285449, 0.283735, 0.282246, 0.281288 | 0.279805 | 0.282246 | 0.285449 | 3.017e-06 |
| single M=250 | child | 0.005254, 0.005108, 0.004958, 0.005413, 0.005042, 0.004935, 0.004931, 0.005220, 0.005542 | 0.004931 | 0.005108 | 0.005542 | 4.252e-08 |
| single M=250 | parent | 0.004915, 0.005066, 0.004769, 0.004747, 0.004984, 0.004917, 0.004934, 0.005175, 0.004936 | 0.004747 | 0.004934 | 0.005175 | 1.563e-08 |
| single M=500 | child | 0.008954, 0.008956, 0.008923, 0.008757, 0.008683, 0.008842, 0.008975, 0.008860, 0.009172 | 0.008683 | 0.008923 | 0.009172 | 1.763e-08 |
| single M=500 | parent | 0.009129, 0.008681, 0.008656, 0.008658, 0.008696, 0.008901, 0.008643, 0.009116, 0.009168 | 0.008643 | 0.008696 | 0.009168 | 4.688e-08 |
| single M=1000 | child | 0.017453, 0.017618, 0.017770, 0.017424, 0.017608, 0.017407, 0.017586, 0.018625, 0.018701 | 0.017407 | 0.017608 | 0.018701 | 2.250e-07 |
| single M=1000 | parent | 0.018297, 0.018636, 0.018042, 0.017804, 0.018810, 0.018413, 0.018083, 0.017846, 0.019456 | 0.017804 | 0.018297 | 0.019456 | 2.484e-07 |
| modules K=10 per=25 | child | 0.004771, 0.005256, 0.004972, 0.004815, 0.004743, 0.004796, 0.004760, 0.005220, 0.004781 | 0.004743 | 0.004796 | 0.005256 | 3.638e-08 |
| modules K=10 per=25 | parent | 0.004996, 0.004847, 0.004819, 0.004783, 0.004774, 0.004785, 0.004786, 0.005075, 0.004755 | 0.004755 | 0.004786 | 0.005075 | 1.116e-08 |
| modules K=20 per=25 | child | 0.009127, 0.008801, 0.009374, 0.009583, 0.008810, 0.009617, 0.009180, 0.008950, 0.008985 | 0.008801 | 0.009127 | 0.009617 | 8.457e-08 |
| modules K=20 per=25 | parent | 0.008546, 0.008419, 0.008502, 0.008625, 0.008673, 0.008640, 0.008674, 0.008956, 0.008833 | 0.008419 | 0.008640 | 0.008956 | 2.389e-08 |
| modules K=40 per=25 | child | 0.017016, 0.017447, 0.018312, 0.018024, 0.017877, 0.017335, 0.018080, 0.018591, 0.017385 | 0.017016 | 0.017877 | 0.018591 | 2.387e-07 |
| modules K=40 per=25 | parent | 0.017203, 0.017083, 0.017175, 0.017132, 0.016937, 0.017005, 0.016902, 0.016851, 0.016976 | 0.016851 | 0.017005 | 0.017203 | 1.386e-08 |

## Parent-versus-child delta

Parent seed `/tmp/wfh-parent/current/frozen.clif` (2328069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`), parent source `/tmp/wfh-parent/current/src/compiler.talma`, parent lib `/tmp/wfh-parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.262676 | 0.282747 | 0.020071 | +7.64% |
| controlled-input self-compile median wall time (s) | 0.282246 | 0.282747 | 0.000501 | +0.18% |
| self-compile peak RSS (KiB) | 191336 | 201644 | 10308 | +5.39% |
| own-source compiler source bytes | 1082634 | 1140931 | 58297 | +5.38% |
| own-source CLIF bytes | 2328069 | 2479319 | 151250 | +6.50% |
| compiler .text bytes | 500655 | 538031 | 37376 | +7.47% |
| self-compile malloc | 4206639 | 4467617 | 260978 | +6.20% |
| self-compile free | 46139 | 48285 | 2146 | +4.65% |
| self-compile live | 4160500 | 4419332 | 258832 | +6.22% |
| self-compile requested_bytes | 151236952 | 160022728 | 8785776 | +5.81% |
| single M=250 median (s) | 0.004934 | 0.005108 | 0.000174 | +3.53% |
| single M=500 median (s) | 0.008696 | 0.008923 | 0.000227 | +2.61% |
| single M=1000 median (s) | 0.018297 | 0.017608 | -0.000689 | -3.77% |
| modules K=10 per=25 median (s) | 0.004786 | 0.004796 | 0.000010 | +0.21% |
| modules K=20 per=25 median (s) | 0.008640 | 0.009127 | 0.000487 | +5.64% |
| modules K=40 per=25 median (s) | 0.017005 | 0.017877 | 0.000872 | +5.13% |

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
| literal_search | 256000000 (buffer bytes) | 0.097046 | 0.223151 | 0.091585 | 0.065829 | 0.069074 | 0.43x | 1.06x | 1.47x | 1.40x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010134 | 0.010102 | 0.009839 | 0.009847 | 0.011296 | 1.00x | 1.03x | 1.03x | 0.90x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050785 | 0.241094 | 0.070053 | 0.045017 | 0.043544 | 0.21x | 0.72x | 1.13x | 1.17x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.081142 | 0.183634 | 0.101462 | 0.098070 | 0.092602 | 0.44x | 0.80x | 0.83x | 0.88x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.175839 | 0.398985 | 0.254582 | 0.237000 | 0.165229 | 0.44x | 0.69x | 0.74x | 1.06x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (2479319 bytes, sha256 `14150a2d4a651445f353078fc19a695f223e86422aecd6241d43b60b5dbc5402`) |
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
| host loadavg | 0.64 0.35 0.47 1/2010 2706 |
| cpu frequency | 624.194 MHz |
| instrument floor | 0.000971 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/wfh-parent/current/frozen.clif` (2328069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/wfh-parent/stdlib/lib` |
| parent stdlib tree sha256 | `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27` |
| parent collections root | `/tmp/wfh-parent/collections/lib` |
| parent collections tree sha256 | `83d7735b80b09023ad25ab9a3985952d4ba08238f7fe2c13346d1832d5914530` |
| parent workload root | `/tmp/wfh-parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/wfh-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/wfh-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/wfh-parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/wfh-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/wfh-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006733 | 0.007167 | 0.007702 | 8.118e-08 | 0.014761 | 0.015260 | 0.015501 | 6.094e-08 | 0.006346 | 0.006524 | 0.007264 | 7.579e-08 | 0.004866 | 0.004886 | 0.005283 | 1.571e-08 | 0.005008 | 0.005212 | 0.005596 | 3.862e-08 | 0.47x | 1.10x | 1.47x | 1.38x |
| 64000000 | 0.024563 | 0.024801 | 0.025724 | 1.436e-07 | 0.055992 | 0.056823 | 0.058356 | 5.902e-07 | 0.022876 | 0.023857 | 0.025332 | 6.007e-07 | 0.016125 | 0.017713 | 0.018273 | 7.292e-07 | 0.017010 | 0.017545 | 0.018738 | 3.615e-07 | 0.44x | 1.04x | 1.40x | 1.41x |
| 256000000 | 0.095608 | 0.097046 | 0.099268 | 1.253e-06 | 0.221365 | 0.223151 | 0.230996 | 1.958e-05 | 0.090597 | 0.091585 | 0.094451 | 1.279e-06 | 0.064372 | 0.065829 | 0.067919 | 9.767e-07 | 0.067813 | 0.069074 | 0.078433 | 1.029e-05 | 0.43x | 1.06x | 1.47x | 1.40x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001607 | 0.001643 | 0.002260 | 3.811e-08 | 0.001491 | 0.001605 | 0.001696 | 2.823e-09 | 0.001573 | 0.001628 | 0.001860 | 6.478e-09 | 0.001581 | 0.001594 | 0.001604 | 5.800e-11 | 0.001644 | 0.001762 | 0.001773 | 2.140e-09 | 1.02x | 1.01x | 1.03x | 0.93x |
| 4096 | 0.003223 | 0.003245 | 0.003817 | 5.122e-08 | 0.003226 | 0.003322 | 0.003528 | 8.342e-09 | 0.002838 | 0.003264 | 0.003569 | 3.391e-08 | 0.003229 | 0.003241 | 0.003542 | 9.057e-09 | 0.003623 | 0.003667 | 0.003931 | 7.363e-09 | 0.98x | 0.99x | 1.00x | 0.88x |
| 16384 | 0.009911 | 0.010134 | 0.013114 | 1.686e-06 | 0.009843 | 0.010102 | 0.015593 | 5.242e-06 | 0.009584 | 0.009839 | 0.010322 | 3.750e-08 | 0.009738 | 0.009847 | 0.010173 | 1.828e-08 | 0.011081 | 0.011296 | 0.011878 | 5.567e-08 | 1.00x | 1.03x | 1.03x | 0.90x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003885 | 0.003942 | 0.004251 | 1.214e-08 | 0.015650 | 0.015768 | 0.015985 | 9.209e-09 | 0.005044 | 0.005259 | 0.005472 | 2.316e-08 | 0.003344 | 0.003514 | 0.003800 | 1.448e-08 | 0.003342 | 0.003698 | 0.004284 | 8.074e-08 | 0.25x | 0.75x | 1.12x | 1.07x |
| 400000 | 0.012940 | 0.013266 | 0.014102 | 1.021e-07 | 0.059912 | 0.060848 | 0.062081 | 4.494e-07 | 0.017774 | 0.018016 | 0.019639 | 2.919e-07 | 0.011361 | 0.011702 | 0.012377 | 1.017e-07 | 0.011228 | 0.011646 | 0.012167 | 7.093e-08 | 0.22x | 0.74x | 1.13x | 1.14x |
| 1600000 | 0.050450 | 0.050785 | 0.052388 | 4.128e-07 | 0.239760 | 0.241094 | 0.244251 | 3.073e-06 | 0.069644 | 0.070053 | 0.071994 | 6.078e-07 | 0.043558 | 0.045017 | 0.046389 | 7.089e-07 | 0.043103 | 0.043544 | 0.044689 | 2.996e-07 | 0.21x | 0.72x | 1.13x | 1.17x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005425 | 0.005581 | 0.005988 | 3.950e-08 | 0.011059 | 0.011227 | 0.012355 | 1.841e-07 | 0.005853 | 0.006002 | 0.006847 | 1.363e-07 | 0.005906 | 0.005939 | 0.007149 | 1.965e-07 | 0.005992 | 0.006092 | 0.006655 | 4.353e-08 | 0.50x | 0.93x | 0.94x | 0.92x |
| 2000000 | 0.019336 | 0.020301 | 0.021582 | 6.879e-07 | 0.041121 | 0.041949 | 0.043058 | 3.369e-07 | 0.021570 | 0.023115 | 0.023481 | 3.074e-07 | 0.021472 | 0.022793 | 0.023392 | 2.958e-07 | 0.022317 | 0.022930 | 0.025209 | 1.007e-06 | 0.48x | 0.88x | 0.89x | 0.89x |
| 8000000 | 0.079623 | 0.081142 | 0.081536 | 4.244e-07 | 0.171167 | 0.183634 | 0.257913 | 6.147e-04 | 0.091460 | 0.101462 | 0.115545 | 6.272e-05 | 0.092210 | 0.098070 | 0.116941 | 5.590e-05 | 0.090597 | 0.092602 | 0.102726 | 1.709e-05 | 0.44x | 0.80x | 0.83x | 0.88x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008114 | 0.008385 | 0.009574 | 1.686e-07 | 0.019729 | 0.020662 | 0.021639 | 2.581e-07 | 0.013230 | 0.013711 | 0.013919 | 4.363e-08 | 0.012344 | 0.012638 | 0.013016 | 3.687e-08 | 0.007141 | 0.007419 | 0.007851 | 5.747e-08 | 0.41x | 0.61x | 0.66x | 1.13x |
| 800000 | 0.034613 | 0.037864 | 0.039150 | 3.333e-06 | 0.086095 | 0.089476 | 0.090413 | 3.156e-06 | 0.055384 | 0.056116 | 0.057018 | 2.656e-07 | 0.051049 | 0.052660 | 0.054578 | 1.231e-06 | 0.030888 | 0.031992 | 0.033472 | 7.332e-07 | 0.42x | 0.67x | 0.72x | 1.18x |
| 3200000 | 0.173974 | 0.175839 | 0.194841 | 7.935e-05 | 0.392734 | 0.398985 | 0.406574 | 2.754e-05 | 0.250365 | 0.254582 | 0.270430 | 3.540e-05 | 0.232929 | 0.237000 | 0.245108 | 2.007e-05 | 0.157248 | 0.165229 | 0.177718 | 4.525e-05 | 0.44x | 0.69x | 0.74x | 1.06x |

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
| empty-process floor | control | control | 0.000999, 0.000997, 0.000977, 0.000971, 0.000988, 0.000984, 0.000975, 0.000979, 0.000983 | 0.000971 | 0.000983 | 0.000999 | 8.156e-11 |
| literal_search | 16000000 | talma | 0.007043, 0.007615, 0.007232, 0.007112, 0.007702, 0.007364, 0.006733, 0.007024, 0.007167 | 0.006733 | 0.007167 | 0.007702 | 8.118e-08 |
| literal_search | 16000000 | talma-parent | 0.007155, 0.007334, 0.007550, 0.007021, 0.007033, 0.006562, 0.006859, 0.006912, 0.006995 | 0.006562 | 0.007021 | 0.007550 | 7.105e-08 |
| literal_search | 16000000 | c0 | 0.014761, 0.015501, 0.014933, 0.015488, 0.015086, 0.015443, 0.015069, 0.015260, 0.015337 | 0.014761 | 0.015260 | 0.015501 | 6.094e-08 |
| literal_search | 16000000 | c2 | 0.006832, 0.006524, 0.006542, 0.006516, 0.006797, 0.006346, 0.006346, 0.006495, 0.007264 | 0.006346 | 0.006524 | 0.007264 | 7.579e-08 |
| literal_search | 16000000 | clang | 0.004886, 0.004866, 0.004870, 0.004878, 0.004883, 0.005283, 0.004961, 0.004899, 0.004903 | 0.004866 | 0.004886 | 0.005283 | 1.571e-08 |
| literal_search | 16000000 | rust | 0.005596, 0.005008, 0.005441, 0.005491, 0.005212, 0.005166, 0.005483, 0.005154, 0.005105 | 0.005008 | 0.005212 | 0.005596 | 3.862e-08 |
| literal_search | 64000000 | talma | 0.025100, 0.024660, 0.024891, 0.025442, 0.024801, 0.024646, 0.025724, 0.024672, 0.024563 | 0.024563 | 0.024801 | 0.025724 | 1.436e-07 |
| literal_search | 64000000 | talma-parent | 0.025026, 0.026125, 0.023954, 0.025033, 0.024770, 0.025036, 0.025248, 0.024284, 0.025296 | 0.023954 | 0.025033 | 0.026125 | 3.413e-07 |
| literal_search | 64000000 | c0 | 0.056050, 0.056434, 0.057997, 0.056692, 0.057334, 0.056828, 0.058356, 0.056823, 0.055992 | 0.055992 | 0.056823 | 0.058356 | 5.902e-07 |
| literal_search | 64000000 | c2 | 0.024071, 0.024517, 0.023573, 0.023857, 0.023362, 0.024951, 0.022876, 0.025332, 0.023233 | 0.022876 | 0.023857 | 0.025332 | 6.007e-07 |
| literal_search | 64000000 | clang | 0.016350, 0.016635, 0.016364, 0.018273, 0.017713, 0.018209, 0.016125, 0.017717, 0.018219 | 0.016125 | 0.017713 | 0.018273 | 7.292e-07 |
| literal_search | 64000000 | rust | 0.017545, 0.017720, 0.018738, 0.017930, 0.017010, 0.017318, 0.018647, 0.017078, 0.017260 | 0.017010 | 0.017545 | 0.018738 | 3.615e-07 |
| literal_search | 256000000 | talma | 0.097046, 0.095977, 0.096493, 0.095608, 0.097549, 0.099268, 0.096709, 0.097972, 0.098424 | 0.095608 | 0.097046 | 0.099268 | 1.253e-06 |
| literal_search | 256000000 | talma-parent | 0.095111, 0.098080, 0.095277, 0.097375, 0.099822, 0.095757, 0.096948, 0.095771, 0.099767 | 0.095111 | 0.096948 | 0.099822 | 2.937e-06 |
| literal_search | 256000000 | c0 | 0.221928, 0.221365, 0.230760, 0.223151, 0.230856, 0.221451, 0.221889, 0.230996, 0.230625 | 0.221365 | 0.223151 | 0.230996 | 1.958e-05 |
| literal_search | 256000000 | c2 | 0.092504, 0.090597, 0.090735, 0.091585, 0.091317, 0.090770, 0.091961, 0.094451, 0.092024 | 0.090597 | 0.091585 | 0.094451 | 1.279e-06 |
| literal_search | 256000000 | clang | 0.067919, 0.066988, 0.065901, 0.065364, 0.064372, 0.065829, 0.065767, 0.065006, 0.066205 | 0.064372 | 0.065829 | 0.067919 | 9.767e-07 |
| literal_search | 256000000 | rust | 0.068624, 0.069670, 0.070429, 0.068297, 0.073140, 0.068387, 0.078433, 0.069074, 0.067813 | 0.067813 | 0.069074 | 0.078433 | 1.029e-05 |
| dir_walk | 1024 | talma | 0.002260, 0.001746, 0.001691, 0.001678, 0.001633, 0.001643, 0.001612, 0.001607, 0.001619 | 0.001607 | 0.001643 | 0.002260 | 3.811e-08 |
| dir_walk | 1024 | talma-parent | 0.001772, 0.001770, 0.001634, 0.001601, 0.001598, 0.001596, 0.003827, 0.001678, 0.001598 | 0.001596 | 0.001634 | 0.003827 | 4.701e-07 |
| dir_walk | 1024 | c0 | 0.001607, 0.001602, 0.001638, 0.001491, 0.001605, 0.001598, 0.001587, 0.001696, 0.001658 | 0.001491 | 0.001605 | 0.001696 | 2.823e-09 |
| dir_walk | 1024 | c2 | 0.001594, 0.001599, 0.001644, 0.001669, 0.001628, 0.001860, 0.001573, 0.001667, 0.001613 | 0.001573 | 0.001628 | 0.001860 | 6.478e-09 |
| dir_walk | 1024 | clang | 0.001604, 0.001594, 0.001597, 0.001587, 0.001601, 0.001589, 0.001598, 0.001581, 0.001583 | 0.001581 | 0.001594 | 0.001604 | 5.800e-11 |
| dir_walk | 1024 | rust | 0.001769, 0.001644, 0.001763, 0.001762, 0.001773, 0.001759, 0.001766, 0.001757, 0.001664 | 0.001644 | 0.001762 | 0.001773 | 2.140e-09 |
| dir_walk | 4096 | talma | 0.003229, 0.003817, 0.003760, 0.003276, 0.003245, 0.003276, 0.003233, 0.003245, 0.003223 | 0.003223 | 0.003245 | 0.003817 | 5.122e-08 |
| dir_walk | 4096 | talma-parent | 0.003249, 0.003249, 0.003772, 0.003344, 0.003304, 0.003264, 0.003264, 0.003258, 0.003245 | 0.003245 | 0.003264 | 0.003772 | 2.560e-08 |
| dir_walk | 4096 | c0 | 0.003528, 0.003374, 0.003242, 0.003226, 0.003238, 0.003381, 0.003384, 0.003322, 0.003293 | 0.003226 | 0.003322 | 0.003528 | 8.342e-09 |
| dir_walk | 4096 | c2 | 0.003264, 0.003569, 0.003265, 0.003228, 0.003227, 0.003370, 0.003282, 0.003117, 0.002838 | 0.002838 | 0.003264 | 0.003569 | 3.391e-08 |
| dir_walk | 4096 | clang | 0.003542, 0.003259, 0.003229, 0.003249, 0.003303, 0.003233, 0.003241, 0.003231, 0.003233 | 0.003229 | 0.003241 | 0.003542 | 9.057e-09 |
| dir_walk | 4096 | rust | 0.003652, 0.003623, 0.003703, 0.003667, 0.003668, 0.003662, 0.003666, 0.003931, 0.003704 | 0.003623 | 0.003667 | 0.003931 | 7.363e-09 |
| dir_walk | 16384 | talma | 0.012027, 0.013008, 0.010134, 0.013114, 0.009911, 0.009931, 0.012030, 0.010075, 0.010094 | 0.009911 | 0.010134 | 0.013114 | 1.686e-06 |
| dir_walk | 16384 | talma-parent | 0.009925, 0.010111, 0.010023, 0.010059, 0.010006, 0.009844, 0.009922, 0.009914, 0.009879 | 0.009844 | 0.009925 | 0.010111 | 7.032e-09 |
| dir_walk | 16384 | c0 | 0.015546, 0.015593, 0.010001, 0.009843, 0.009895, 0.010495, 0.010102, 0.012479, 0.009894 | 0.009843 | 0.010102 | 0.015593 | 5.242e-06 |
| dir_walk | 16384 | c2 | 0.009719, 0.009958, 0.009584, 0.009830, 0.009813, 0.010322, 0.009866, 0.009839, 0.009997 | 0.009584 | 0.009839 | 0.010322 | 3.750e-08 |
| dir_walk | 16384 | clang | 0.010173, 0.009847, 0.009761, 0.009772, 0.009898, 0.010030, 0.009738, 0.009924, 0.009797 | 0.009738 | 0.009847 | 0.010173 | 1.828e-08 |
| dir_walk | 16384 | rust | 0.011606, 0.011296, 0.011219, 0.011878, 0.011311, 0.011293, 0.011485, 0.011140, 0.011081 | 0.011081 | 0.011296 | 0.011878 | 5.567e-08 |
| json_filter | 100000 | talma | 0.004053, 0.003908, 0.003959, 0.003898, 0.003885, 0.004251, 0.003965, 0.003942, 0.003891 | 0.003885 | 0.003942 | 0.004251 | 1.214e-08 |
| json_filter | 100000 | talma-parent | 0.003888, 0.003912, 0.004214, 0.004391, 0.003996, 0.003891, 0.003900, 0.003883, 0.003877 | 0.003877 | 0.003900 | 0.004391 | 2.994e-08 |
| json_filter | 100000 | c0 | 0.015744, 0.015671, 0.015822, 0.015833, 0.015737, 0.015768, 0.015846, 0.015650, 0.015985 | 0.015650 | 0.015768 | 0.015985 | 9.209e-09 |
| json_filter | 100000 | c2 | 0.005044, 0.005055, 0.005326, 0.005255, 0.005467, 0.005090, 0.005264, 0.005472, 0.005259 | 0.005044 | 0.005259 | 0.005472 | 2.316e-08 |
| json_filter | 100000 | clang | 0.003610, 0.003509, 0.003514, 0.003497, 0.003800, 0.003409, 0.003344, 0.003532, 0.003516 | 0.003344 | 0.003514 | 0.003800 | 1.448e-08 |
| json_filter | 100000 | rust | 0.003502, 0.003491, 0.003995, 0.003417, 0.003342, 0.003776, 0.003698, 0.004284, 0.003744 | 0.003342 | 0.003698 | 0.004284 | 8.074e-08 |
| json_filter | 400000 | talma | 0.013339, 0.013343, 0.012940, 0.013547, 0.013175, 0.013266, 0.014102, 0.013241, 0.013035 | 0.012940 | 0.013266 | 0.014102 | 1.021e-07 |
| json_filter | 400000 | talma-parent | 0.013276, 0.013000, 0.013255, 0.013015, 0.012742, 0.013664, 0.012982, 0.013193, 0.013128 | 0.012742 | 0.013128 | 0.013664 | 5.865e-08 |
| json_filter | 400000 | c0 | 0.062081, 0.060848, 0.061821, 0.061022, 0.060273, 0.061145, 0.060834, 0.060306, 0.059912 | 0.059912 | 0.060848 | 0.062081 | 4.494e-07 |
| json_filter | 400000 | c2 | 0.017774, 0.018035, 0.018154, 0.017996, 0.017778, 0.017881, 0.019639, 0.018016, 0.018099 | 0.017774 | 0.018016 | 0.019639 | 2.919e-07 |
| json_filter | 400000 | clang | 0.011805, 0.011702, 0.011361, 0.011661, 0.012362, 0.012377, 0.011626, 0.011742, 0.011685 | 0.011361 | 0.011702 | 0.012377 | 1.017e-07 |
| json_filter | 400000 | rust | 0.011966, 0.011646, 0.011228, 0.011627, 0.011752, 0.011733, 0.012167, 0.011377, 0.011572 | 0.011228 | 0.011646 | 0.012167 | 7.093e-08 |
| json_filter | 1600000 | talma | 0.051339, 0.051512, 0.051868, 0.052388, 0.050638, 0.050785, 0.050450, 0.050635, 0.050556 | 0.050450 | 0.050785 | 0.052388 | 4.128e-07 |
| json_filter | 1600000 | talma-parent | 0.051651, 0.050697, 0.051563, 0.050506, 0.050351, 0.050777, 0.050864, 0.050386, 0.051276 | 0.050351 | 0.050777 | 0.051651 | 2.137e-07 |
| json_filter | 1600000 | c0 | 0.244251, 0.240975, 0.243968, 0.239880, 0.239939, 0.241094, 0.243856, 0.239760, 0.242284 | 0.239760 | 0.241094 | 0.244251 | 3.073e-06 |
| json_filter | 1600000 | c2 | 0.071994, 0.071541, 0.070680, 0.070208, 0.069932, 0.070053, 0.069768, 0.069947, 0.069644 | 0.069644 | 0.070053 | 0.071994 | 6.078e-07 |
| json_filter | 1600000 | clang | 0.045599, 0.045017, 0.044890, 0.046389, 0.043570, 0.044773, 0.045048, 0.043558, 0.045133 | 0.043558 | 0.045017 | 0.046389 | 7.089e-07 |
| json_filter | 1600000 | rust | 0.044689, 0.043103, 0.044265, 0.044608, 0.043544, 0.044156, 0.043520, 0.043484, 0.043342 | 0.043103 | 0.043544 | 0.044689 | 2.996e-07 |
| expr_interp | 500000 | talma | 0.005568, 0.005988, 0.005491, 0.005833, 0.005928, 0.005594, 0.005425, 0.005450, 0.005581 | 0.005425 | 0.005581 | 0.005988 | 3.950e-08 |
| expr_interp | 500000 | talma-parent | 0.005460, 0.006020, 0.005838, 0.005417, 0.005540, 0.005734, 0.005365, 0.005713, 0.005780 | 0.005365 | 0.005713 | 0.006020 | 4.265e-08 |
| expr_interp | 500000 | c0 | 0.011217, 0.011184, 0.011621, 0.012355, 0.011227, 0.011871, 0.011937, 0.011059, 0.011133 | 0.011059 | 0.011227 | 0.012355 | 1.841e-07 |
| expr_interp | 500000 | c2 | 0.006688, 0.005978, 0.005878, 0.006016, 0.006847, 0.006547, 0.005877, 0.005853, 0.006002 | 0.005853 | 0.006002 | 0.006847 | 1.363e-07 |
| expr_interp | 500000 | clang | 0.005939, 0.005920, 0.005931, 0.006096, 0.006677, 0.007149, 0.006727, 0.005906, 0.005932 | 0.005906 | 0.005939 | 0.007149 | 1.965e-07 |
| expr_interp | 500000 | rust | 0.006655, 0.006092, 0.006027, 0.006115, 0.006437, 0.006062, 0.005992, 0.006070, 0.006243 | 0.005992 | 0.006092 | 0.006655 | 4.353e-08 |
| expr_interp | 2000000 | talma | 0.020107, 0.021540, 0.019336, 0.021582, 0.021095, 0.019873, 0.021418, 0.020301, 0.019598 | 0.019336 | 0.020301 | 0.021582 | 6.879e-07 |
| expr_interp | 2000000 | talma-parent | 0.020569, 0.019811, 0.020791, 0.019889, 0.020662, 0.020753, 0.020035, 0.019536, 0.020864 | 0.019536 | 0.020569 | 0.020864 | 2.250e-07 |
| expr_interp | 2000000 | c0 | 0.041858, 0.042537, 0.041121, 0.043058, 0.041246, 0.041949, 0.042232, 0.041800, 0.042414 | 0.041121 | 0.041949 | 0.043058 | 3.369e-07 |
| expr_interp | 2000000 | c2 | 0.022938, 0.023099, 0.022282, 0.021570, 0.023206, 0.023115, 0.023481, 0.023120, 0.023127 | 0.021570 | 0.023115 | 0.023481 | 3.074e-07 |
| expr_interp | 2000000 | clang | 0.022793, 0.022436, 0.022417, 0.023166, 0.023130, 0.023392, 0.021472, 0.023019, 0.022581 | 0.021472 | 0.022793 | 0.023392 | 2.958e-07 |
| expr_interp | 2000000 | rust | 0.022930, 0.022317, 0.022475, 0.024575, 0.022344, 0.025209, 0.023833, 0.023228, 0.022390 | 0.022317 | 0.022930 | 0.025209 | 1.007e-06 |
| expr_interp | 8000000 | talma | 0.081179, 0.081257, 0.081536, 0.080864, 0.081255, 0.081142, 0.079623, 0.081041, 0.079717 | 0.079623 | 0.081142 | 0.081536 | 4.244e-07 |
| expr_interp | 8000000 | talma-parent | 0.080904, 0.081450, 0.081290, 0.082589, 0.081986, 0.081199, 0.081440, 0.080278, 0.088239 | 0.080278 | 0.081440 | 0.088239 | 4.999e-06 |
| expr_interp | 8000000 | c0 | 0.171745, 0.187445, 0.183634, 0.186015, 0.179189, 0.189201, 0.257913, 0.171167, 0.182778 | 0.171167 | 0.183634 | 0.257913 | 6.147e-04 |
| expr_interp | 8000000 | c2 | 0.091460, 0.097933, 0.094896, 0.095348, 0.102028, 0.103079, 0.101462, 0.115545, 0.114552 | 0.091460 | 0.101462 | 0.115545 | 6.272e-05 |
| expr_interp | 8000000 | clang | 0.116941, 0.096206, 0.096334, 0.098070, 0.092210, 0.108482, 0.102735, 0.105407, 0.094641 | 0.092210 | 0.098070 | 0.116941 | 5.590e-05 |
| expr_interp | 8000000 | rust | 0.102726, 0.099234, 0.097304, 0.098113, 0.092602, 0.092531, 0.090597, 0.090820, 0.091469 | 0.090597 | 0.092602 | 0.102726 | 1.709e-05 |
| sort_map | 200000 | talma | 0.008593, 0.008559, 0.008385, 0.008114, 0.008402, 0.008251, 0.009574, 0.008203, 0.008324 | 0.008114 | 0.008385 | 0.009574 | 1.686e-07 |
| sort_map | 200000 | talma-parent | 0.008622, 0.008011, 0.008910, 0.008521, 0.008313, 0.009060, 0.008023, 0.008036, 0.008191 | 0.008011 | 0.008313 | 0.009060 | 1.373e-07 |
| sort_map | 200000 | c0 | 0.020549, 0.020606, 0.019729, 0.020540, 0.021071, 0.020662, 0.021639, 0.021195, 0.021042 | 0.019729 | 0.020662 | 0.021639 | 2.581e-07 |
| sort_map | 200000 | c2 | 0.013616, 0.013441, 0.013778, 0.013230, 0.013711, 0.013711, 0.013919, 0.013801, 0.013408 | 0.013230 | 0.013711 | 0.013919 | 4.363e-08 |
| sort_map | 200000 | clang | 0.012574, 0.013016, 0.012794, 0.012551, 0.012816, 0.012521, 0.012821, 0.012344, 0.012638 | 0.012344 | 0.012638 | 0.013016 | 3.687e-08 |
| sort_map | 200000 | rust | 0.007771, 0.007419, 0.007851, 0.007254, 0.007212, 0.007555, 0.007567, 0.007141, 0.007257 | 0.007141 | 0.007419 | 0.007851 | 5.747e-08 |
| sort_map | 800000 | talma | 0.034773, 0.034613, 0.039137, 0.039150, 0.037587, 0.037864, 0.038694, 0.034823, 0.038379 | 0.034613 | 0.037864 | 0.039150 | 3.333e-06 |
| sort_map | 800000 | talma-parent | 0.036739, 0.038370, 0.038484, 0.038295, 0.036381, 0.037772, 0.038821, 0.038547, 0.035104 | 0.035104 | 0.038295 | 0.038821 | 1.414e-06 |
| sort_map | 800000 | c0 | 0.086124, 0.086100, 0.086095, 0.090413, 0.089476, 0.088630, 0.089599, 0.089838, 0.090396 | 0.086095 | 0.089476 | 0.090413 | 3.156e-06 |
| sort_map | 800000 | c2 | 0.055471, 0.056116, 0.057018, 0.056821, 0.056262, 0.056343, 0.056033, 0.055878, 0.055384 | 0.055384 | 0.056116 | 0.057018 | 2.656e-07 |
| sort_map | 800000 | clang | 0.052660, 0.054578, 0.053144, 0.051276, 0.051794, 0.051049, 0.053194, 0.051706, 0.053563 | 0.051049 | 0.052660 | 0.054578 | 1.231e-06 |
| sort_map | 800000 | rust | 0.030888, 0.033472, 0.030988, 0.031992, 0.032863, 0.031054, 0.032298, 0.031595, 0.032538 | 0.030888 | 0.031992 | 0.033472 | 7.332e-07 |
| sort_map | 3200000 | talma | 0.174798, 0.194841, 0.193421, 0.193699, 0.175839, 0.174246, 0.175245, 0.173974, 0.177041 | 0.173974 | 0.175839 | 0.194841 | 7.935e-05 |
| sort_map | 3200000 | talma-parent | 0.174090, 0.174262, 0.188333, 0.175186, 0.173905, 0.175789, 0.193458, 0.173837, 0.179703 | 0.173837 | 0.175186 | 0.193458 | 4.667e-05 |
| sort_map | 3200000 | c0 | 0.403929, 0.402248, 0.404671, 0.392734, 0.406574, 0.398985, 0.393120, 0.393936, 0.394093 | 0.392734 | 0.398985 | 0.406574 | 2.754e-05 |
| sort_map | 3200000 | c2 | 0.270430, 0.252990, 0.262776, 0.257678, 0.256662, 0.250365, 0.251973, 0.254582, 0.253313 | 0.250365 | 0.254582 | 0.270430 | 3.540e-05 |
| sort_map | 3200000 | clang | 0.245108, 0.234203, 0.232929, 0.237487, 0.241979, 0.243521, 0.233266, 0.237000, 0.233408 | 0.232929 | 0.237000 | 0.245108 | 2.007e-05 |
| sort_map | 3200000 | rust | 0.157613, 0.167737, 0.165229, 0.167321, 0.177718, 0.157248, 0.157277, 0.157506, 0.168334 | 0.157248 | 0.165229 | 0.177718 | 4.525e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007021 | 0.007167 | 0.000146 | +2.08% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025033 | 0.024801 | -0.000232 | -0.93% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.096948 | 0.097046 | 0.000098 | +0.10% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001634 | 0.001643 | 0.000009 | +0.55% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003264 | 0.003245 | -0.000019 | -0.58% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009925 | 0.010134 | 0.000209 | +2.11% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003900 | 0.003942 | 0.000042 | +1.08% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013128 | 0.013266 | 0.000138 | +1.05% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.050777 | 0.050785 | 0.000008 | +0.02% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005713 | 0.005581 | -0.000132 | -2.31% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020569 | 0.020301 | -0.000268 | -1.30% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081440 | 0.081142 | -0.000298 | -0.37% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008313 | 0.008385 | 0.000072 | +0.87% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038295 | 0.037864 | -0.000431 | -1.13% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.175186 | 0.175839 | 0.000653 | +0.37% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.46x; 64000000->256000000: 3.91x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.98x; 4096->16384: 3.12x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.37x; 400000->1600000: 3.83x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.64x; 2000000->8000000: 4.00x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.52x; 800000->3200000: 4.64x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251512 | 251444 | 252068 | 251760 | 252000 | 252304 |
| dir_walk | 16384 | 22248 | 22248 | 22248 | 22248 | 22248 | 22252 |
| json_filter | 1600000 | 107236 | 107300 | 107552 | 107552 | 107556 | 108168 |
| expr_interp | 8000000 | 501512 | 501432 | 501760 | 501760 | 501992 | 502372 |
| sort_map | 3200000 | 26444 | 26508 | 26760 | 26996 | 26764 | 27300 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 55296 | 55288 | -8 |
| dir_walk | 321920 | 321912 | -8 | 78616 | 82704 | 4088 |
| json_filter | 28712 | 28704 | -8 | 51168 | 51160 | -8 |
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
| literal_search | 256000000 (buffer bytes) | 0.037675 | 0.091855 | 0.091585 | 0.065829 | 0.41x | 0.57x | 0.41x | 0.39x | 1.33x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010387 | 0.011457 | 0.009839 | 0.009847 | 1.06x | 1.05x | 0.91x | 1.02x | 1.01x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.123939 | 0.053464 | 0.070053 | 0.045017 | 1.77x | 2.75x | 2.32x | 2.44x | 1.23x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.094445 | 0.097982 | 0.101462 | 0.098070 | 0.93x | 0.96x | 0.96x | 1.16x | 1.06x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.250780 | 0.262410 | 0.254582 | 0.237000 | 0.99x | 1.06x | 0.96x | 1.43x | 1.59x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.003467 | 0.003528 | 0.003746 | 6.906e-09 | 0.006021 | 0.006479 | 0.007505 | 1.592e-07 | 0.54x | 0.72x | 0.54x | 0.49x | 1.24x |
| 64000000 | 0.007778 | 0.007875 | 0.011819 | 1.811e-06 | 0.020894 | 0.021500 | 0.024908 | 1.451e-06 | 0.33x | 0.44x | 0.37x | 0.32x | 1.23x |
| 256000000 | 0.037100 | 0.037675 | 0.042086 | 2.795e-06 | 0.084042 | 0.091855 | 0.101995 | 4.193e-05 | 0.41x | 0.57x | 0.41x | 0.39x | 1.33x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001502 | 0.001638 | 0.001750 | 5.939e-09 | 0.001765 | 0.001774 | 0.001863 | 9.878e-10 | 1.01x | 1.03x | 0.92x | 1.00x | 1.01x |
| 4096 | 0.003397 | 0.003445 | 0.003690 | 7.065e-09 | 0.003701 | 0.003803 | 0.003966 | 7.511e-09 | 1.06x | 1.06x | 0.91x | 1.06x | 1.04x |
| 16384 | 0.010212 | 0.010387 | 0.010548 | 1.153e-08 | 0.011265 | 0.011457 | 0.011803 | 2.939e-08 | 1.06x | 1.05x | 0.91x | 1.02x | 1.01x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.008308 | 0.008680 | 0.008912 | 5.554e-08 | 0.004156 | 0.004200 | 0.004512 | 1.688e-08 | 1.65x | 2.47x | 2.07x | 2.20x | 1.14x |
| 400000 | 0.031165 | 0.031530 | 0.032005 | 6.492e-08 | 0.013799 | 0.014148 | 0.014754 | 9.434e-08 | 1.75x | 2.69x | 2.23x | 2.38x | 1.21x |
| 1600000 | 0.123084 | 0.123939 | 0.125198 | 3.868e-07 | 0.053266 | 0.053464 | 0.054516 | 1.568e-07 | 1.77x | 2.75x | 2.32x | 2.44x | 1.23x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.006124 | 0.006264 | 0.007753 | 3.075e-07 | 0.006471 | 0.006514 | 0.008268 | 3.486e-07 | 1.04x | 1.05x | 0.96x | 1.12x | 1.07x |
| 2000000 | 0.022400 | 0.023432 | 0.024832 | 4.792e-07 | 0.023445 | 0.024624 | 0.025446 | 3.837e-07 | 1.01x | 1.03x | 0.95x | 1.15x | 1.07x |
| 8000000 | 0.093029 | 0.094445 | 0.096826 | 1.092e-06 | 0.096683 | 0.097982 | 0.100827 | 1.319e-06 | 0.93x | 0.96x | 0.96x | 1.16x | 1.06x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.009027 | 0.011026 | 0.011501 | 6.853e-07 | 0.012952 | 0.013451 | 0.013836 | 6.527e-08 | 0.80x | 0.87x | 0.82x | 1.31x | 1.81x |
| 800000 | 0.044326 | 0.045799 | 0.050164 | 4.203e-06 | 0.056124 | 0.057319 | 0.061339 | 2.591e-06 | 0.82x | 0.87x | 0.80x | 1.21x | 1.79x |
| 3200000 | 0.248594 | 0.250780 | 0.290690 | 2.468e-04 | 0.258374 | 0.262410 | 0.282844 | 4.848e-05 | 0.99x | 1.06x | 0.96x | 1.43x | 1.59x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.003533, 0.003498, 0.003633, 0.003539, 0.003476, 0.003746, 0.003520, 0.003528, 0.003467 | 0.003467 | 0.003528 | 0.003746 | 6.906e-09 |
| literal_search | 16000000 | rust-safe | 0.006437, 0.006744, 0.006310, 0.007505, 0.006021, 0.006870, 0.006362, 0.006529, 0.006479 | 0.006021 | 0.006479 | 0.007505 | 1.592e-07 |
| literal_search | 64000000 | talma-safe | 0.007862, 0.007875, 0.009950, 0.009506, 0.007858, 0.011819, 0.007778, 0.007892, 0.007825 | 0.007778 | 0.007875 | 0.011819 | 1.811e-06 |
| literal_search | 64000000 | rust-safe | 0.020894, 0.024908, 0.022547, 0.020954, 0.021500, 0.020969, 0.021106, 0.021670, 0.022010 | 0.020894 | 0.021500 | 0.024908 | 1.451e-06 |
| literal_search | 256000000 | talma-safe | 0.037401, 0.038888, 0.037431, 0.040032, 0.037100, 0.037369, 0.040491, 0.037675, 0.042086 | 0.037100 | 0.037675 | 0.042086 | 2.795e-06 |
| literal_search | 256000000 | rust-safe | 0.098011, 0.099086, 0.090448, 0.101995, 0.097891, 0.084177, 0.086244, 0.091855, 0.084042 | 0.084042 | 0.091855 | 0.101995 | 4.193e-05 |
| dir_walk | 1024 | talma-safe | 0.001750, 0.001652, 0.001516, 0.001567, 0.001502, 0.001658, 0.001638, 0.001637, 0.001698 | 0.001502 | 0.001638 | 0.001750 | 5.939e-09 |
| dir_walk | 1024 | rust-safe | 0.001823, 0.001804, 0.001776, 0.001769, 0.001765, 0.001770, 0.001774, 0.001771, 0.001863 | 0.001765 | 0.001774 | 0.001863 | 9.878e-10 |
| dir_walk | 4096 | talma-safe | 0.003690, 0.003486, 0.003413, 0.003445, 0.003406, 0.003433, 0.003463, 0.003397, 0.003485 | 0.003397 | 0.003445 | 0.003690 | 7.065e-09 |
| dir_walk | 4096 | rust-safe | 0.003803, 0.003966, 0.003817, 0.003701, 0.003710, 0.003879, 0.003722, 0.003859, 0.003722 | 0.003701 | 0.003803 | 0.003966 | 7.511e-09 |
| dir_walk | 16384 | talma-safe | 0.010239, 0.010487, 0.010402, 0.010483, 0.010548, 0.010370, 0.010387, 0.010311, 0.010212 | 0.010212 | 0.010387 | 0.010548 | 1.153e-08 |
| dir_walk | 16384 | rust-safe | 0.011265, 0.011448, 0.011473, 0.011679, 0.011270, 0.011803, 0.011368, 0.011608, 0.011457 | 0.011265 | 0.011457 | 0.011803 | 2.939e-08 |
| json_filter | 100000 | talma-safe | 0.008912, 0.008902, 0.008860, 0.008439, 0.008373, 0.008308, 0.008352, 0.008680, 0.008725 | 0.008308 | 0.008680 | 0.008912 | 5.554e-08 |
| json_filter | 100000 | rust-safe | 0.004452, 0.004366, 0.004200, 0.004160, 0.004239, 0.004174, 0.004166, 0.004156, 0.004512 | 0.004156 | 0.004200 | 0.004512 | 1.688e-08 |
| json_filter | 400000 | talma-safe | 0.031714, 0.031530, 0.031493, 0.031165, 0.031230, 0.031375, 0.031802, 0.032005, 0.031596 | 0.031165 | 0.031530 | 0.032005 | 6.492e-08 |
| json_filter | 400000 | rust-safe | 0.014297, 0.014118, 0.014645, 0.014754, 0.014148, 0.013883, 0.014232, 0.013799, 0.013949 | 0.013799 | 0.014148 | 0.014754 | 9.434e-08 |
| json_filter | 1600000 | talma-safe | 0.124299, 0.125198, 0.124296, 0.123801, 0.124986, 0.123616, 0.123939, 0.123908, 0.123084 | 0.123084 | 0.123939 | 0.125198 | 3.868e-07 |
| json_filter | 1600000 | rust-safe | 0.053344, 0.053905, 0.053411, 0.053611, 0.054133, 0.054516, 0.053461, 0.053464, 0.053266 | 0.053266 | 0.053464 | 0.054516 | 1.568e-07 |
| expr_interp | 500000 | talma-safe | 0.006310, 0.007753, 0.007268, 0.006126, 0.006124, 0.006138, 0.006264, 0.006233, 0.006320 | 0.006124 | 0.006264 | 0.007753 | 3.075e-07 |
| expr_interp | 500000 | rust-safe | 0.006473, 0.006471, 0.007439, 0.008268, 0.006708, 0.006518, 0.006497, 0.006514, 0.006483 | 0.006471 | 0.006514 | 0.008268 | 3.486e-07 |
| expr_interp | 2000000 | talma-safe | 0.023794, 0.023278, 0.022400, 0.023939, 0.023675, 0.024832, 0.023027, 0.023432, 0.022623 | 0.022400 | 0.023432 | 0.024832 | 4.792e-07 |
| expr_interp | 2000000 | rust-safe | 0.025266, 0.023859, 0.024624, 0.024226, 0.024731, 0.025446, 0.024048, 0.023445, 0.024816 | 0.023445 | 0.024624 | 0.025446 | 3.837e-07 |
| expr_interp | 8000000 | talma-safe | 0.093953, 0.095195, 0.095099, 0.094445, 0.096826, 0.093495, 0.094206, 0.093029, 0.094672 | 0.093029 | 0.094445 | 0.096826 | 1.092e-06 |
| expr_interp | 8000000 | rust-safe | 0.099334, 0.098023, 0.097210, 0.096683, 0.097775, 0.097886, 0.100827, 0.097982, 0.097988 | 0.096683 | 0.097982 | 0.100827 | 1.319e-06 |
| sort_map | 200000 | talma-safe | 0.011026, 0.011107, 0.011210, 0.009910, 0.010861, 0.011501, 0.009440, 0.009027, 0.011036 | 0.009027 | 0.011026 | 0.011501 | 6.853e-07 |
| sort_map | 200000 | rust-safe | 0.013559, 0.013451, 0.013399, 0.013315, 0.012952, 0.013501, 0.013125, 0.013836, 0.013685 | 0.012952 | 0.013451 | 0.013836 | 6.527e-08 |
| sort_map | 800000 | talma-safe | 0.044326, 0.045210, 0.045799, 0.044693, 0.044517, 0.050164, 0.046446, 0.048864, 0.048677 | 0.044326 | 0.045799 | 0.050164 | 4.203e-06 |
| sort_map | 800000 | rust-safe | 0.058951, 0.058086, 0.058346, 0.056559, 0.061339, 0.056124, 0.056322, 0.056247, 0.057319 | 0.056124 | 0.057319 | 0.061339 | 2.591e-06 |
| sort_map | 3200000 | talma-safe | 0.248594, 0.250780, 0.249812, 0.290690, 0.267931, 0.285668, 0.249298, 0.267765, 0.249577 | 0.248594 | 0.250780 | 0.290690 | 2.468e-04 |
| sort_map | 3200000 | rust-safe | 0.258374, 0.264421, 0.262516, 0.265876, 0.261136, 0.260300, 0.259583, 0.282844, 0.262410 | 0.258374 | 0.262410 | 0.282844 | 4.848e-05 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267788 | 252324 | 252068 | 251760 | 252000 | 251512 | 252304 |
| dir_walk | 16384 | 22252 | 22256 | 22248 | 22248 | 22248 | 22248 | 22252 |
| json_filter | 1600000 | 107304 | 108164 | 107552 | 107552 | 107556 | 107236 | 108168 |
| expr_interp | 8000000 | 501448 | 502272 | 501760 | 501760 | 501992 | 501512 | 502372 |
| sort_map | 3200000 | 26516 | 27368 | 26760 | 26996 | 26764 | 26444 | 27300 |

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

## waist-field-hoist tier record

Tier `waist-field-hoist` is a compiler/waist tier on parent `tier/waist-bulk-slice` at commit `d93830f13786ab182c1104c099687a457f29ab10`. It changes `current/lib/cmp/bounds.talma` and `current/frozen.clif` only; `current/lib/cmp/emit.talma`, `current/src/compiler.talma`, `assembler/**`, `stdlib/**`, `collections/**`, and workload peer sources are unchanged. The typed core-IR pass above `cmp/emit` now exposes guard-top checked accessors at value-position `TCall` sites (removing the direct-tail value-position skip class for long/ptr-first callers), hoists pure field projections on stable handle bindings with shadow-aware fresh reads and existing binder reuse, keeps stable projection env bindings across stores and calls, removes compiler-generated fresh-binder `TVar` alias `TLet` bindings (user surface aliases stay, preserving cost-rejected fixture sizes and budgets), admits checked identity-return setters under a shadow-aware structural return-parameter check (`irbReturnsParam` tracks shadowed TLet binders), and extends tail-recursive functions with projection parameters so loop headers carry cached fields unchanged, recomputing self-call extra projection arguments from each self call's actual unshadowed handle arguments; no wrapper or helper symbol, primitive, intrinsic, tag, type, recognizer, or workload-specific helper is added, and `irbCallerFirstParamOk` (F090), `irbAnyTopGuard`, `irbLowerTrapChains`, and assembler `MAX_CALLEE_INSTRUCTIONS = 64` are untouched. F096 cleanup removes the unused `wbsBiMemchr` constant and the scan-recognition header comment. The refreshed `d93830f` attribution and quiet-host child-only confirmation are in `docs/PROFILE_STRUCTURAL.md`.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,479,319 bytes, sha256 `14150a2d4a651445f353078fc19a695f223e86422aecd6241d43b60b5dbc5402`). Seven engine rows pass `delta * 1000 <= parent` with delta +1 Ir and equal parent/child output hashes: controlled-input self-compile 4,442,100,095 -> 4,442,100,096; single M=250 69,137,267 -> 69,137,268; M=500 142,952,943 -> 142,952,944; M=1000 303,712,144 -> 303,712,145; modules K=10 62,024,673 -> 62,024,674; K=20 130,930,324 -> 130,930,325; K=40 278,955,077 -> 278,955,078. Compiler cost fields: `.text` 500,655 -> 538,031 bytes (+37,376, +7.47%), own-source source 1,082,634 -> 1,140,931 bytes, own-source CLIF 2,328,069 -> 2,479,319 bytes, self-compile median wall 0.262676 -> 0.282747 s, controlled-input self-compile median 0.282246 -> 0.282747 s, peak RSS 191,336 -> 201,644 KiB, interposer malloc/free/live/requested 4,467,617/48,285/4,419,332/160,022,728 (parent 4,206,639/46,139/4,160,500/151,236,952). Ten-row smallest-size Callgrind preflight two-run identical with byte-equal outputs: raw rows delta 0, safe `literal_search` -19,927 Ir (-0.1006%), `dir_walk` -9,699 Ir (-0.6722%), `json_filter` -2,976,526 Ir (-1.6201%), `expr_interp` -26,999,989 Ir (-12.9091%), `sort_map` -31,406,247 Ir (-18.2999%); combined three safe rows reduce 61,382,762 Ir (predeclared 40,000,000), with `expr_interp` 26,999,989 >= 15,000,000, `sort_map` 31,406,247 >= 20,000,000, and `json_filter` 2,976,526 >= 1,000,000. Quiet-host parent-mode N=9 workload record (loadavg 0.64 0.35 0.47, CPU 624.194 MHz, N=9 after one warm-up) gives raw largest-size medians `literal_search` 0.097046 s, `dir_walk` 0.010134 s, `json_filter` 0.050785 s, `expr_interp` 0.081142 s, `sort_map` 0.175839 s and safe medians 0.037675 s, 0.010387 s, 0.123939 s, 0.094445 s, 0.250780 s; mechanical product outcomes S-W1 ahead 0.41x, S-W2 ahead 0.91x, S-W3 behind 2.32x, S-W4 ahead 0.96x, S-W5 ahead 0.96x; raw C-reference T-W1/T-W2/T-W3 not met, T-W4 beat both, T-W5 semi-met, S-W1 beat both, S-W4 beat both, S-W2/S-W3/S-W5 not met; no target marked `met`; Binary sizes raw deltas -8 bytes all five and safe deltas -8, +4,088, -8, -8, -8 bytes. The `waist-field-hoist` suite adds 23 positive and 8 fire-on-fault arms covering value-position inlining, projection hoisting and shadowing, changed-handle recursion, identity-return setter admission and shadow rejection, trap/canary ordering, F090 narrow-first skip and F096 cleanup, with every behavioral mutant compiling, assembling, linking, running, and failing the observed expectation; full local gate counts are 857 positive / 573 fault arms (`restored` 669/188, `structural` 19/99). F094 remains open with refreshed attribution and preflight evidence; F095 unchanged; F096 resolved; F090 remains open. No timing threshold or CI timing assertion is added.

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
| T-W1 | - | - | not met | raw | literal_search, 256000000 (buffer bytes) | 0.097046 | 0.091585 | 0.065829 | 0.069074 (raw Rust) | 1.06x | 1.47x | 1.40x | - |
| T-W2 | - | - | not met | raw | dir_walk, 16384 (generated files) | 0.010134 | 0.009839 | 0.009847 | 0.011296 (raw Rust) | 1.03x | 1.03x | 0.90x | - |
| T-W3 | - | - | not met | raw | json_filter, 1600000 (JSON records) | 0.050785 | 0.070053 | 0.045017 | 0.043544 (raw Rust) | 0.72x | 1.13x | 1.17x | - |
| T-W4 | - | - | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.081142 | 0.101462 | 0.098070 | 0.092602 (raw Rust) | 0.80x | 0.83x | 0.88x | - |
| T-W5 | - | - | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.175839 | 0.254582 | 0.237000 | 0.165229 (raw Rust) | 0.69x | 0.74x | 1.06x | - |
| S-W1 | ahead | 0.41x | beat both | safe | literal_search, 256000000 (buffer bytes) | 0.037675 | 0.091585 | 0.065829 | 0.091855 (safe Rust) | 0.41x | 0.57x | 0.41x | Safe Talma/raw Talma 0.39x; Safe Rust/raw Rust 1.33x |
| S-W2 | ahead | 0.91x | not met | safe | dir_walk, 16384 (generated files) | 0.010387 | 0.009839 | 0.009847 | 0.011457 (safe Rust) | 1.06x | 1.05x | 0.91x | Safe Talma/raw Talma 1.02x; Safe Rust/raw Rust 1.01x |
| S-W3 | behind | 2.32x | not met | safe | json_filter, 1600000 (JSON records) | 0.123939 | 0.070053 | 0.045017 | 0.053464 (safe Rust) | 1.77x | 2.75x | 2.32x | Safe Talma/raw Talma 2.44x; Safe Rust/raw Rust 1.23x |
| S-W4 | ahead | 0.96x | beat both | safe | expr_interp, 8000000 (8-instruction groups) | 0.094445 | 0.101462 | 0.098070 | 0.097982 (safe Rust) | 0.93x | 0.96x | 0.96x | Safe Talma/raw Talma 1.16x; Safe Rust/raw Rust 1.06x |
| S-W5 | ahead | 0.96x | not met | safe | sort_map, 3200000 (i64 elements) | 0.250780 | 0.254582 | 0.237000 | 0.262410 (safe Rust) | 0.99x | 1.06x | 0.96x | Safe Talma/raw Talma 1.43x; Safe Rust/raw Rust 1.59x |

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
