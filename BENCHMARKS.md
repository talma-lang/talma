# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (2257284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`). Self-compile median wall time 0.261491 s (min 0.258989 s, max 0.268511 s, population variance 1.260e-05), peak RSS 185840 KiB, interposer malloc/free/live/requested bytes 4086956/45438/4041518/147209824. Scaling medians: single-file single M=250=0.004716 s, single M=500=0.008893 s, single M=1000=0.018316 s; modules modules K=10 per=25=0.004524 s, modules K=20 per=25=0.009023 s, modules K=40 per=25=0.018470 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.261491 |
| self-compile peak RSS (KiB) | 185840 |
| self-compile malloc count | 4086956 |
| self-compile free count | 45438 |
| self-compile live count | 4041518 |
| self-compile requested bytes | 147209824 |
| single M=250 median (s) | 0.004716 |
| single M=500 median (s) | 0.008893 |
| single M=1000 median (s) | 0.018316 |
| modules K=10 per=25 median (s) | 0.004524 |
| modules K=20 per=25 median (s) | 0.009023 |
| modules K=40 per=25 median (s) | 0.018470 |
| seed | `current/frozen.clif` (2257284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) |
| source | `current/src/compiler.talma` (sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`) |
| record | `/tmp/talma-waist-checked-compiler2.md` |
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
| seed size | 2257284 bytes |
| seed sha256 | `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992` |
| source path | `current/src/compiler.talma` |
| source sha256 | `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.19 1.02 1.03 2/2106 3972 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000553 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-waist-checked-parent/current/frozen.clif` |
| parent source | /tmp/talma-waist-checked-parent/current/src/compiler.talma |
| parent lib | /tmp/talma-waist-checked-parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-ng5prryy/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 4011385040 | 4011611765 | 226725 | +0.0057% | `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992` | `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992` |
| single M=250 | 69107746 | 69136097 | 28351 | +0.0410% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 142896172 | 142951773 | 55601 | +0.0389% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 303600873 | 303710974 | 110101 | +0.0363% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 61995152 | 62023503 | 28351 | +0.0457% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 130873553 | 130929154 | 55601 | +0.0425% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 278843806 | 278953907 | 110101 | +0.0395% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.258989 | 0.261491 | 0.268511 | 1.260e-05 | 2257284 | `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 185840 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=4086956 free=45438 live=4041518 requested_bytes=147209824`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 185840 |
| malloc count | 4086956 |
| free count | 45438 |
| live count | 4041518 |
| requested bytes | 147209824 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004448 | 0.004716 | 0.005178 | 5.757e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008476 | 0.008893 | 0.009326 | 9.769e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.89x |
| single M=1000 | 1000 | 0.017329 | 0.018316 | 0.018778 | 2.193e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.06x |

Step median ratios: single M=250->single M=500: 1.89x; single M=500->single M=1000: 2.06x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004260 | 0.004524 | 0.004959 | 5.047e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008660 | 0.009023 | 0.009784 | 1.153e-07 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.99x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017779 | 0.018470 | 0.019100 | 1.453e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.05x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.99x; modules K=20 per=25->modules K=40 per=25: 2.05x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 2257284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-waist-checked-parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.001002, 0.000757, 0.000590, 0.000587, 0.000563, 0.000745, 0.000594, 0.000553, 0.000743 | 0.000553 | 0.000594 | 0.001002 | 1.908e-08 |
| self-compile | child | 0.268511, 0.267460, 0.260099, 0.261491, 0.261266, 0.258989, 0.266617, 0.259197, 0.265504 | 0.258989 | 0.261491 | 0.268511 | 1.260e-05 |
| self-compile | parent | 0.264484, 0.260658, 0.258528, 0.260436, 0.259726, 0.259858, 0.259473, 0.257883, 0.264182 | 0.257883 | 0.259858 | 0.264484 | 4.689e-06 |
| controlled-input self-compile | child | 0.268511, 0.267460, 0.260099, 0.261491, 0.261266, 0.258989, 0.266617, 0.259197, 0.265504 | 0.258989 | 0.261491 | 0.268511 | 1.260e-05 |
| controlled-input self-compile | parent | 0.263639, 0.267225, 0.265939, 0.268338, 0.269835, 0.265321, 0.268403, 0.268492, 0.268825 | 0.263639 | 0.268338 | 0.269835 | 3.515e-06 |
| single M=250 | child | 0.005072, 0.004713, 0.004448, 0.005178, 0.004526, 0.004615, 0.004722, 0.004716, 0.005026 | 0.004448 | 0.004716 | 0.005178 | 5.757e-08 |
| single M=250 | parent | 0.005406, 0.005248, 0.005133, 0.005310, 0.004915, 0.004938, 0.004988, 0.005451, 0.005231 | 0.004915 | 0.005231 | 0.005451 | 3.517e-08 |
| single M=500 | child | 0.009119, 0.009065, 0.009102, 0.008893, 0.008476, 0.009326, 0.008506, 0.008495, 0.008557 | 0.008476 | 0.008893 | 0.009326 | 9.769e-08 |
| single M=500 | parent | 0.008861, 0.008921, 0.008968, 0.009455, 0.009335, 0.008852, 0.009617, 0.009086, 0.009321 | 0.008852 | 0.009086 | 0.009617 | 7.068e-08 |
| single M=1000 | child | 0.018463, 0.018778, 0.018228, 0.018528, 0.017329, 0.018316, 0.017409, 0.018122, 0.018449 | 0.017329 | 0.018316 | 0.018778 | 2.193e-07 |
| single M=1000 | parent | 0.018617, 0.019087, 0.019700, 0.017904, 0.018385, 0.018284, 0.018728, 0.018267, 0.018842 | 0.017904 | 0.018617 | 0.019700 | 2.494e-07 |
| modules K=10 per=25 | child | 0.004662, 0.004389, 0.004853, 0.004348, 0.004726, 0.004469, 0.004260, 0.004524, 0.004959 | 0.004260 | 0.004524 | 0.004959 | 5.047e-08 |
| modules K=10 per=25 | parent | 0.004304, 0.004532, 0.004454, 0.004365, 0.004345, 0.004259, 0.004510, 0.004295, 0.004791 | 0.004259 | 0.004365 | 0.004791 | 2.472e-08 |
| modules K=20 per=25 | child | 0.009784, 0.008863, 0.008660, 0.009023, 0.008828, 0.008797, 0.009252, 0.009024, 0.009453 | 0.008660 | 0.009023 | 0.009784 | 1.153e-07 |
| modules K=20 per=25 | parent | 0.008437, 0.008812, 0.008606, 0.008639, 0.009495, 0.009442, 0.008400, 0.009155, 0.008554 | 0.008400 | 0.008639 | 0.009495 | 1.583e-07 |
| modules K=40 per=25 | child | 0.018838, 0.018185, 0.018054, 0.018470, 0.018610, 0.019100, 0.017779, 0.018481, 0.018251 | 0.017779 | 0.018470 | 0.019100 | 1.453e-07 |
| modules K=40 per=25 | parent | 0.018067, 0.018193, 0.017705, 0.019345, 0.018853, 0.018643, 0.018305, 0.018256, 0.017567 | 0.017567 | 0.018256 | 0.019345 | 2.743e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-waist-checked-parent/current/frozen.clif` (2213833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`), parent source `/tmp/talma-waist-checked-parent/current/src/compiler.talma`, parent lib `/tmp/talma-waist-checked-parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.259858 | 0.261491 | 0.001633 | +0.63% |
| controlled-input self-compile median wall time (s) | 0.268338 | 0.261491 | -0.006847 | -2.55% |
| self-compile peak RSS (KiB) | 182832 | 185840 | 3008 | +1.65% |
| own-source compiler source bytes | 1037934 | 1056331 | 18397 | +1.77% |
| own-source CLIF bytes | 2213833 | 2257284 | 43451 | +1.96% |
| compiler .text bytes | 473639 | 483263 | 9624 | +2.03% |
| self-compile malloc | 4008772 | 4086956 | 78184 | +1.95% |
| self-compile free | 44877 | 45438 | 561 | +1.25% |
| self-compile live | 3963895 | 4041518 | 77623 | +1.96% |
| self-compile requested_bytes | 144751784 | 147209824 | 2458040 | +1.70% |
| single M=250 median (s) | 0.005231 | 0.004716 | -0.000515 | -9.85% |
| single M=500 median (s) | 0.009086 | 0.008893 | -0.000193 | -2.12% |
| single M=1000 median (s) | 0.018617 | 0.018316 | -0.000301 | -1.62% |
| modules K=10 per=25 median (s) | 0.004365 | 0.004524 | 0.000159 | +3.64% |
| modules K=20 per=25 median (s) | 0.008639 | 0.009023 | 0.000384 | +4.44% |
| modules K=40 per=25 median (s) | 0.018256 | 0.018470 | 0.000214 | +1.17% |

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
| literal_search | 256000000 (buffer bytes) | 0.097448 | 0.231082 | 0.091828 | 0.069154 | 0.069000 | 0.42x | 1.06x | 1.41x | 1.41x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010251 | 0.010000 | 0.009823 | 0.009848 | 0.011281 | 1.03x | 1.04x | 1.04x | 0.91x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050994 | 0.241400 | 0.071030 | 0.044751 | 0.044253 | 0.21x | 0.72x | 1.14x | 1.15x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.080918 | 0.166608 | 0.090642 | 0.090455 | 0.091318 | 0.49x | 0.89x | 0.89x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.173920 | 0.405406 | 0.256885 | 0.242504 | 0.166401 | 0.43x | 0.68x | 0.72x | 1.05x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (2257284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27` |
| collections root | `collections/lib` |
| collections tree sha256 | `23b283c1629e6817ab9926213c7d379448e4b51da262c9a86efe2691a3c47df3` |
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
| host loadavg | 0.64 1.05 1.58 1/2068 6498 |
| cpu frequency | 624.194 MHz |
| instrument floor | 0.000959 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/views-bulk-parent/current/frozen.clif` (2257284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/views-bulk-parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent collections root | `/tmp/views-bulk-parent/collections/lib` |
| parent collections tree sha256 | `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99` |
| parent workload root | `/tmp/views-bulk-parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/views-bulk-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/views-bulk-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/views-bulk-parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/views-bulk-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/views-bulk-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006634 | 0.006903 | 0.007518 | 8.150e-08 | 0.015355 | 0.015740 | 0.016612 | 1.664e-07 | 0.006511 | 0.006776 | 0.007443 | 1.008e-07 | 0.004913 | 0.005005 | 0.006628 | 2.698e-07 | 0.005219 | 0.005646 | 0.006155 | 1.048e-07 | 0.44x | 1.02x | 1.38x | 1.22x |
| 64000000 | 0.023608 | 0.025013 | 0.025775 | 5.559e-07 | 0.056709 | 0.057522 | 0.058938 | 5.807e-07 | 0.022766 | 0.023687 | 0.024380 | 2.873e-07 | 0.016033 | 0.018106 | 0.018536 | 8.830e-07 | 0.017011 | 0.017996 | 0.019346 | 4.514e-07 | 0.43x | 1.06x | 1.38x | 1.39x |
| 256000000 | 0.096180 | 0.097448 | 0.102594 | 3.279e-06 | 0.220797 | 0.231082 | 0.231829 | 1.725e-05 | 0.090689 | 0.091828 | 0.101399 | 1.183e-05 | 0.065468 | 0.069154 | 0.079137 | 1.929e-05 | 0.066941 | 0.069000 | 0.081511 | 1.714e-05 | 0.42x | 1.06x | 1.41x | 1.41x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001611 | 0.001663 | 0.002188 | 3.189e-08 | 0.001587 | 0.001599 | 0.001890 | 8.358e-09 | 0.001508 | 0.001594 | 0.001645 | 1.338e-09 | 0.001479 | 0.001591 | 0.001604 | 1.358e-09 | 0.001681 | 0.001768 | 0.001893 | 2.700e-09 | 1.04x | 1.04x | 1.05x | 0.94x |
| 4096 | 0.003219 | 0.003251 | 0.004029 | 7.101e-08 | 0.003239 | 0.003268 | 0.003407 | 2.304e-09 | 0.003225 | 0.003253 | 0.003672 | 1.777e-08 | 0.003228 | 0.003244 | 0.003440 | 3.882e-09 | 0.003637 | 0.003670 | 0.003782 | 2.456e-09 | 0.99x | 1.00x | 1.00x | 0.89x |
| 16384 | 0.009779 | 0.010251 | 0.013319 | 1.194e-06 | 0.009639 | 0.010000 | 0.010165 | 2.694e-08 | 0.009775 | 0.009823 | 0.010081 | 1.017e-08 | 0.009784 | 0.009848 | 0.009966 | 3.237e-09 | 0.011146 | 0.011281 | 0.011714 | 3.361e-08 | 1.03x | 1.04x | 1.04x | 0.91x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003902 | 0.004010 | 0.004291 | 1.872e-08 | 0.015716 | 0.016038 | 0.016671 | 6.905e-08 | 0.005069 | 0.005193 | 0.005428 | 1.313e-08 | 0.003462 | 0.003539 | 0.003661 | 2.860e-09 | 0.003494 | 0.003519 | 0.003797 | 9.238e-09 | 0.25x | 0.77x | 1.13x | 1.14x |
| 400000 | 0.012823 | 0.013125 | 0.013908 | 1.627e-07 | 0.060367 | 0.061042 | 0.062102 | 2.587e-07 | 0.017930 | 0.018165 | 0.018944 | 9.387e-08 | 0.011261 | 0.011610 | 0.011902 | 5.061e-08 | 0.011093 | 0.012003 | 0.012240 | 1.975e-07 | 0.22x | 0.72x | 1.13x | 1.09x |
| 1600000 | 0.049953 | 0.050994 | 0.052810 | 5.263e-07 | 0.241169 | 0.241400 | 0.243138 | 5.658e-07 | 0.069565 | 0.071030 | 0.072814 | 1.010e-06 | 0.043417 | 0.044751 | 0.045865 | 4.731e-07 | 0.043872 | 0.044253 | 0.045608 | 2.589e-07 | 0.21x | 0.72x | 1.14x | 1.15x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005387 | 0.005541 | 0.006106 | 5.276e-08 | 0.011018 | 0.011441 | 0.011928 | 8.783e-08 | 0.005848 | 0.006017 | 0.007341 | 2.064e-07 | 0.005914 | 0.006377 | 0.006869 | 1.166e-07 | 0.005974 | 0.006154 | 0.007195 | 1.761e-07 | 0.48x | 0.92x | 0.87x | 0.90x |
| 2000000 | 0.019719 | 0.020474 | 0.021215 | 1.798e-07 | 0.042019 | 0.042449 | 0.043881 | 3.719e-07 | 0.021924 | 0.023017 | 0.025678 | 1.018e-06 | 0.022408 | 0.023110 | 0.023970 | 2.574e-07 | 0.022016 | 0.023023 | 0.025818 | 9.864e-07 | 0.48x | 0.89x | 0.89x | 0.89x |
| 8000000 | 0.078870 | 0.080918 | 0.081879 | 9.317e-07 | 0.165284 | 0.166608 | 0.167203 | 3.537e-07 | 0.087001 | 0.090642 | 0.092590 | 2.441e-06 | 0.088787 | 0.090455 | 0.091304 | 4.642e-07 | 0.088508 | 0.091318 | 0.094675 | 2.554e-06 | 0.49x | 0.89x | 0.89x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008212 | 0.008398 | 0.009283 | 1.345e-07 | 0.019926 | 0.020568 | 0.021144 | 1.346e-07 | 0.013242 | 0.013548 | 0.014527 | 1.482e-07 | 0.012281 | 0.012639 | 0.013294 | 1.003e-07 | 0.007166 | 0.007262 | 0.007708 | 2.482e-08 | 0.41x | 0.62x | 0.66x | 1.16x |
| 800000 | 0.034751 | 0.037580 | 0.040373 | 3.706e-06 | 0.086945 | 0.089567 | 0.091043 | 1.406e-06 | 0.055317 | 0.055995 | 0.057825 | 5.778e-07 | 0.051386 | 0.053195 | 0.054050 | 7.035e-07 | 0.030915 | 0.032035 | 0.033364 | 7.092e-07 | 0.42x | 0.67x | 0.71x | 1.17x |
| 3200000 | 0.173334 | 0.173920 | 0.197629 | 7.886e-05 | 0.392920 | 0.405406 | 0.415578 | 7.768e-05 | 0.250923 | 0.256885 | 0.257728 | 4.697e-06 | 0.237270 | 0.242504 | 0.246358 | 8.329e-06 | 0.157093 | 0.166401 | 0.175813 | 4.013e-05 | 0.43x | 0.68x | 0.72x | 1.05x |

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
| empty-process floor | control | control | 0.001136, 0.000999, 0.000968, 0.001021, 0.000972, 0.000960, 0.000984, 0.001004, 0.000959 | 0.000959 | 0.000984 | 0.001136 | 2.700e-09 |
| literal_search | 16000000 | talma | 0.006903, 0.007036, 0.007518, 0.007335, 0.006634, 0.006660, 0.006764, 0.006765, 0.006971 | 0.006634 | 0.006903 | 0.007518 | 8.150e-08 |
| literal_search | 16000000 | talma-parent | 0.007447, 0.007750, 0.006882, 0.006749, 0.007292, 0.006641, 0.006913, 0.007477, 0.007577 | 0.006641 | 0.007292 | 0.007750 | 1.433e-07 |
| literal_search | 16000000 | c0 | 0.016090, 0.015687, 0.015759, 0.015571, 0.016467, 0.015740, 0.015355, 0.016612, 0.015516 | 0.015355 | 0.015740 | 0.016612 | 1.664e-07 |
| literal_search | 16000000 | c2 | 0.006589, 0.007026, 0.007227, 0.007443, 0.006917, 0.006550, 0.006534, 0.006511, 0.006776 | 0.006511 | 0.006776 | 0.007443 | 1.008e-07 |
| literal_search | 16000000 | clang | 0.005324, 0.004917, 0.005249, 0.005005, 0.004975, 0.004949, 0.006628, 0.005533, 0.004913 | 0.004913 | 0.005005 | 0.006628 | 2.698e-07 |
| literal_search | 16000000 | rust | 0.006007, 0.005852, 0.005284, 0.005421, 0.006155, 0.005255, 0.005219, 0.005698, 0.005646 | 0.005219 | 0.005646 | 0.006155 | 1.048e-07 |
| literal_search | 64000000 | talma | 0.025197, 0.023754, 0.024031, 0.023608, 0.025283, 0.024108, 0.025775, 0.025013, 0.025236 | 0.023608 | 0.025013 | 0.025775 | 5.559e-07 |
| literal_search | 64000000 | talma-parent | 0.024877, 0.026172, 0.025874, 0.025760, 0.025425, 0.025300, 0.025282, 0.024516, 0.023535 | 0.023535 | 0.025300 | 0.026172 | 5.693e-07 |
| literal_search | 64000000 | c0 | 0.057057, 0.057711, 0.056709, 0.057489, 0.058808, 0.057522, 0.058550, 0.057139, 0.058938 | 0.056709 | 0.057522 | 0.058938 | 5.807e-07 |
| literal_search | 64000000 | c2 | 0.022766, 0.024380, 0.022829, 0.024059, 0.023561, 0.024159, 0.023932, 0.023687, 0.023361 | 0.022766 | 0.023687 | 0.024380 | 2.873e-07 |
| literal_search | 64000000 | clang | 0.018536, 0.016033, 0.018169, 0.018388, 0.018493, 0.016356, 0.016592, 0.017333, 0.018106 | 0.016033 | 0.018106 | 0.018536 | 8.830e-07 |
| literal_search | 64000000 | rust | 0.017011, 0.017995, 0.019346, 0.017652, 0.017543, 0.018287, 0.018944, 0.018319, 0.017996 | 0.017011 | 0.017996 | 0.019346 | 4.514e-07 |
| literal_search | 256000000 | talma | 0.097297, 0.096621, 0.097605, 0.097582, 0.096180, 0.097448, 0.102594, 0.097907, 0.096357 | 0.096180 | 0.097448 | 0.102594 | 3.279e-06 |
| literal_search | 256000000 | talma-parent | 0.097091, 0.097533, 0.096504, 0.094507, 0.095721, 0.095989, 0.096813, 0.098487, 0.096141 | 0.094507 | 0.096504 | 0.098487 | 1.158e-06 |
| literal_search | 256000000 | c0 | 0.231082, 0.222704, 0.231299, 0.231141, 0.231829, 0.231365, 0.220797, 0.224145, 0.230239 | 0.220797 | 0.231082 | 0.231829 | 1.725e-05 |
| literal_search | 256000000 | c2 | 0.092432, 0.090970, 0.091828, 0.090689, 0.101399, 0.090803, 0.096906, 0.093859, 0.090815 | 0.090689 | 0.091828 | 0.101399 | 1.183e-05 |
| literal_search | 256000000 | clang | 0.065753, 0.065468, 0.076683, 0.069083, 0.069154, 0.073262, 0.068811, 0.071134, 0.079137 | 0.065468 | 0.069154 | 0.079137 | 1.929e-05 |
| literal_search | 256000000 | rust | 0.067353, 0.068798, 0.070592, 0.066941, 0.069526, 0.071781, 0.068845, 0.081511, 0.069000 | 0.066941 | 0.069000 | 0.081511 | 1.714e-05 |
| dir_walk | 1024 | talma | 0.002188, 0.001686, 0.001882, 0.001663, 0.001664, 0.001655, 0.001627, 0.001611, 0.001616 | 0.001611 | 0.001663 | 0.002188 | 3.189e-08 |
| dir_walk | 1024 | talma-parent | 0.001609, 0.001611, 0.001820, 0.001618, 0.001595, 0.001616, 0.001599, 0.001601, 0.001600 | 0.001595 | 0.001609 | 0.001820 | 4.574e-09 |
| dir_walk | 1024 | c0 | 0.001607, 0.001890, 0.001654, 0.001609, 0.001597, 0.001599, 0.001587, 0.001595, 0.001593 | 0.001587 | 0.001599 | 0.001890 | 8.358e-09 |
| dir_walk | 1024 | c2 | 0.001645, 0.001508, 0.001547, 0.001602, 0.001601, 0.001606, 0.001589, 0.001586, 0.001594 | 0.001508 | 0.001594 | 0.001645 | 1.338e-09 |
| dir_walk | 1024 | clang | 0.001591, 0.001600, 0.001578, 0.001604, 0.001596, 0.001584, 0.001596, 0.001557, 0.001479 | 0.001479 | 0.001591 | 0.001604 | 1.358e-09 |
| dir_walk | 1024 | rust | 0.001681, 0.001768, 0.001762, 0.001757, 0.001762, 0.001893, 0.001800, 0.001790, 0.001777 | 0.001681 | 0.001768 | 0.001893 | 2.700e-09 |
| dir_walk | 4096 | talma | 0.003668, 0.004029, 0.003237, 0.003230, 0.003219, 0.003271, 0.003230, 0.003251, 0.003257 | 0.003219 | 0.003251 | 0.004029 | 7.101e-08 |
| dir_walk | 4096 | talma-parent | 0.003268, 0.003214, 0.003200, 0.003377, 0.003300, 0.003273, 0.003279, 0.003302, 0.003324 | 0.003200 | 0.003279 | 0.003377 | 2.572e-09 |
| dir_walk | 4096 | c0 | 0.003239, 0.003260, 0.003254, 0.003407, 0.003271, 0.003240, 0.003284, 0.003268, 0.003285 | 0.003239 | 0.003268 | 0.003407 | 2.304e-09 |
| dir_walk | 4096 | c2 | 0.003256, 0.003245, 0.003247, 0.003672, 0.003253, 0.003225, 0.003243, 0.003259, 0.003266 | 0.003225 | 0.003253 | 0.003672 | 1.777e-08 |
| dir_walk | 4096 | clang | 0.003244, 0.003296, 0.003243, 0.003240, 0.003263, 0.003440, 0.003266, 0.003228, 0.003234 | 0.003228 | 0.003244 | 0.003440 | 3.882e-09 |
| dir_walk | 4096 | rust | 0.003637, 0.003755, 0.003782, 0.003724, 0.003675, 0.003647, 0.003647, 0.003670, 0.003656 | 0.003637 | 0.003670 | 0.003782 | 2.456e-09 |
| dir_walk | 16384 | talma | 0.013319, 0.010900, 0.012018, 0.010251, 0.010029, 0.010236, 0.010428, 0.009779, 0.010082 | 0.009779 | 0.010251 | 0.013319 | 1.194e-06 |
| dir_walk | 16384 | talma-parent | 0.010127, 0.010026, 0.010173, 0.010378, 0.010016, 0.010390, 0.009862, 0.009868, 0.010211 | 0.009862 | 0.010127 | 0.010390 | 3.336e-08 |
| dir_walk | 16384 | c0 | 0.009826, 0.010145, 0.009639, 0.010165, 0.010000, 0.009840, 0.010023, 0.010009, 0.009795 | 0.009639 | 0.010000 | 0.010165 | 2.694e-08 |
| dir_walk | 16384 | c2 | 0.010027, 0.009895, 0.009817, 0.009806, 0.009775, 0.009813, 0.010081, 0.009823, 0.009914 | 0.009775 | 0.009823 | 0.010081 | 1.017e-08 |
| dir_walk | 16384 | clang | 0.009833, 0.009842, 0.009926, 0.009862, 0.009917, 0.009784, 0.009966, 0.009848, 0.009801 | 0.009784 | 0.009848 | 0.009966 | 3.237e-09 |
| dir_walk | 16384 | rust | 0.011557, 0.011247, 0.011146, 0.011291, 0.011174, 0.011198, 0.011465, 0.011281, 0.011714 | 0.011146 | 0.011281 | 0.011714 | 3.361e-08 |
| json_filter | 100000 | talma | 0.004291, 0.003942, 0.004082, 0.003981, 0.004284, 0.004010, 0.003902, 0.004170, 0.003983 | 0.003902 | 0.004010 | 0.004291 | 1.872e-08 |
| json_filter | 100000 | talma-parent | 0.003905, 0.003904, 0.003866, 0.004019, 0.004370, 0.004412, 0.003923, 0.003916, 0.003869 | 0.003866 | 0.003916 | 0.004412 | 4.107e-08 |
| json_filter | 100000 | c0 | 0.015960, 0.016038, 0.015804, 0.016066, 0.016063, 0.015818, 0.016671, 0.015716, 0.016123 | 0.015716 | 0.016038 | 0.016671 | 6.905e-08 |
| json_filter | 100000 | c2 | 0.005181, 0.005197, 0.005152, 0.005323, 0.005086, 0.005069, 0.005193, 0.005428, 0.005347 | 0.005069 | 0.005193 | 0.005428 | 1.313e-08 |
| json_filter | 100000 | clang | 0.003462, 0.003539, 0.003593, 0.003661, 0.003523, 0.003540, 0.003508, 0.003512, 0.003555 | 0.003462 | 0.003539 | 0.003661 | 2.860e-09 |
| json_filter | 100000 | rust | 0.003646, 0.003494, 0.003519, 0.003516, 0.003494, 0.003797, 0.003585, 0.003638, 0.003504 | 0.003494 | 0.003519 | 0.003797 | 9.238e-09 |
| json_filter | 400000 | talma | 0.013908, 0.013780, 0.012851, 0.012933, 0.013125, 0.013247, 0.012823, 0.012971, 0.013715 | 0.012823 | 0.013125 | 0.013908 | 1.627e-07 |
| json_filter | 400000 | talma-parent | 0.013049, 0.012783, 0.013188, 0.013113, 0.013322, 0.013060, 0.013153, 0.013167, 0.014078 | 0.012783 | 0.013153 | 0.014078 | 1.124e-07 |
| json_filter | 400000 | c0 | 0.062102, 0.061849, 0.060871, 0.060710, 0.060954, 0.060367, 0.061080, 0.061105, 0.061042 | 0.060367 | 0.061042 | 0.062102 | 2.587e-07 |
| json_filter | 400000 | c2 | 0.018286, 0.018944, 0.017963, 0.017991, 0.017930, 0.018521, 0.018165, 0.018335, 0.018101 | 0.017930 | 0.018165 | 0.018944 | 9.387e-08 |
| json_filter | 400000 | clang | 0.011814, 0.011360, 0.011261, 0.011740, 0.011610, 0.011373, 0.011651, 0.011902, 0.011302 | 0.011261 | 0.011610 | 0.011902 | 5.061e-08 |
| json_filter | 400000 | rust | 0.011095, 0.012011, 0.012163, 0.011093, 0.011220, 0.012003, 0.012046, 0.012240, 0.011639 | 0.011093 | 0.012003 | 0.012240 | 1.975e-07 |
| json_filter | 1600000 | talma | 0.050935, 0.052810, 0.051321, 0.050994, 0.050526, 0.050869, 0.051068, 0.051268, 0.049953 | 0.049953 | 0.050994 | 0.052810 | 5.263e-07 |
| json_filter | 1600000 | talma-parent | 0.050644, 0.050372, 0.050719, 0.050964, 0.050662, 0.051366, 0.050994, 0.051840, 0.050503 | 0.050372 | 0.050719 | 0.051840 | 1.894e-07 |
| json_filter | 1600000 | c0 | 0.243073, 0.242307, 0.241258, 0.243138, 0.241729, 0.241169, 0.241400, 0.241186, 0.241343 | 0.241169 | 0.241400 | 0.243138 | 5.658e-07 |
| json_filter | 1600000 | c2 | 0.069975, 0.070186, 0.072814, 0.069565, 0.072191, 0.070642, 0.071677, 0.071030, 0.071181 | 0.069565 | 0.071030 | 0.072814 | 1.010e-06 |
| json_filter | 1600000 | clang | 0.043696, 0.045865, 0.044850, 0.045006, 0.043417, 0.044751, 0.044892, 0.044370, 0.044361 | 0.043417 | 0.044751 | 0.045865 | 4.731e-07 |
| json_filter | 1600000 | rust | 0.045608, 0.044253, 0.044190, 0.044076, 0.044884, 0.044521, 0.043982, 0.043872, 0.044472 | 0.043872 | 0.044253 | 0.045608 | 2.589e-07 |
| expr_interp | 500000 | talma | 0.005627, 0.005457, 0.005819, 0.006106, 0.005541, 0.005821, 0.005406, 0.005459, 0.005387 | 0.005387 | 0.005541 | 0.006106 | 5.276e-08 |
| expr_interp | 500000 | talma-parent | 0.006437, 0.005373, 0.005321, 0.005355, 0.005360, 0.005770, 0.005348, 0.005539, 0.006191 | 0.005321 | 0.005373 | 0.006437 | 1.537e-07 |
| expr_interp | 500000 | c0 | 0.011394, 0.011454, 0.011867, 0.011928, 0.011546, 0.011057, 0.011018, 0.011441, 0.011262 | 0.011018 | 0.011441 | 0.011928 | 8.783e-08 |
| expr_interp | 500000 | c2 | 0.006201, 0.005892, 0.005866, 0.005848, 0.005948, 0.007341, 0.006526, 0.006046, 0.006017 | 0.005848 | 0.006017 | 0.007341 | 2.064e-07 |
| expr_interp | 500000 | clang | 0.006420, 0.006826, 0.006511, 0.005914, 0.006377, 0.005992, 0.005926, 0.006191, 0.006869 | 0.005914 | 0.006377 | 0.006869 | 1.166e-07 |
| expr_interp | 500000 | rust | 0.006128, 0.006154, 0.005974, 0.007044, 0.006339, 0.006145, 0.007195, 0.006029, 0.006226 | 0.005974 | 0.006154 | 0.007195 | 1.761e-07 |
| expr_interp | 2000000 | talma | 0.019719, 0.021215, 0.020047, 0.020572, 0.020983, 0.020474, 0.020630, 0.020388, 0.020341 | 0.019719 | 0.020474 | 0.021215 | 1.798e-07 |
| expr_interp | 2000000 | talma-parent | 0.021166, 0.019432, 0.020745, 0.020738, 0.019652, 0.020768, 0.020660, 0.019388, 0.020731 | 0.019388 | 0.020731 | 0.021166 | 4.047e-07 |
| expr_interp | 2000000 | c0 | 0.042491, 0.042191, 0.042440, 0.043553, 0.042508, 0.043881, 0.042019, 0.042119, 0.042449 | 0.042019 | 0.042449 | 0.043881 | 3.719e-07 |
| expr_interp | 2000000 | c2 | 0.023240, 0.023025, 0.022353, 0.021924, 0.023017, 0.022426, 0.025678, 0.022816, 0.023215 | 0.021924 | 0.023017 | 0.025678 | 1.018e-06 |
| expr_interp | 2000000 | clang | 0.023194, 0.023970, 0.022568, 0.023306, 0.023012, 0.023110, 0.023757, 0.022408, 0.022546 | 0.022408 | 0.023110 | 0.023970 | 2.574e-07 |
| expr_interp | 2000000 | rust | 0.022016, 0.023390, 0.023286, 0.022953, 0.023064, 0.025818, 0.022960, 0.023023, 0.022554 | 0.022016 | 0.023023 | 0.025818 | 9.864e-07 |
| expr_interp | 8000000 | talma | 0.081751, 0.081879, 0.080629, 0.081447, 0.078870, 0.081638, 0.080918, 0.080018, 0.079895 | 0.078870 | 0.080918 | 0.081879 | 9.317e-07 |
| expr_interp | 8000000 | talma-parent | 0.081675, 0.080437, 0.081818, 0.080369, 0.081189, 0.080772, 0.081812, 0.079425, 0.080184 | 0.079425 | 0.080772 | 0.081818 | 6.156e-07 |
| expr_interp | 8000000 | c0 | 0.167182, 0.166506, 0.167169, 0.167203, 0.166149, 0.166103, 0.166635, 0.166608, 0.165284 | 0.165284 | 0.166608 | 0.167203 | 3.537e-07 |
| expr_interp | 8000000 | c2 | 0.089584, 0.090984, 0.089423, 0.092590, 0.092056, 0.087001, 0.091044, 0.090642, 0.089709 | 0.087001 | 0.090642 | 0.092590 | 2.441e-06 |
| expr_interp | 8000000 | clang | 0.089739, 0.090523, 0.088787, 0.090455, 0.090292, 0.089839, 0.091304, 0.090578, 0.090770 | 0.088787 | 0.090455 | 0.091304 | 4.642e-07 |
| expr_interp | 8000000 | rust | 0.091941, 0.090874, 0.091318, 0.092926, 0.091835, 0.094675, 0.091044, 0.088508, 0.090511 | 0.088508 | 0.091318 | 0.094675 | 2.554e-06 |
| sort_map | 200000 | talma | 0.008242, 0.008834, 0.009091, 0.008573, 0.008398, 0.008212, 0.009283, 0.008313, 0.008385 | 0.008212 | 0.008398 | 0.009283 | 1.345e-07 |
| sort_map | 200000 | talma-parent | 0.009021, 0.008380, 0.008437, 0.008313, 0.008203, 0.008146, 0.009343, 0.008046, 0.008715 | 0.008046 | 0.008380 | 0.009343 | 1.667e-07 |
| sort_map | 200000 | c0 | 0.020771, 0.020564, 0.020638, 0.019955, 0.019926, 0.020790, 0.021144, 0.020568, 0.020520 | 0.019926 | 0.020568 | 0.021144 | 1.346e-07 |
| sort_map | 200000 | c2 | 0.013418, 0.013242, 0.013595, 0.013504, 0.013313, 0.014085, 0.013548, 0.013568, 0.014527 | 0.013242 | 0.013548 | 0.014527 | 1.482e-07 |
| sort_map | 200000 | clang | 0.013294, 0.013049, 0.012758, 0.012281, 0.012427, 0.012639, 0.012957, 0.012453, 0.012490 | 0.012281 | 0.012639 | 0.013294 | 1.003e-07 |
| sort_map | 200000 | rust | 0.007373, 0.007206, 0.007238, 0.007217, 0.007431, 0.007349, 0.007708, 0.007262, 0.007166 | 0.007166 | 0.007262 | 0.007708 | 2.482e-08 |
| sort_map | 800000 | talma | 0.037580, 0.038230, 0.040373, 0.037082, 0.039082, 0.035390, 0.039720, 0.035277, 0.034751 | 0.034751 | 0.037580 | 0.040373 | 3.706e-06 |
| sort_map | 800000 | talma-parent | 0.037282, 0.039217, 0.034542, 0.038491, 0.034954, 0.037379, 0.035204, 0.039034, 0.038130 | 0.034542 | 0.037379 | 0.039217 | 2.896e-06 |
| sort_map | 800000 | c0 | 0.089567, 0.086945, 0.090097, 0.089412, 0.089436, 0.089824, 0.091043, 0.090383, 0.087896 | 0.086945 | 0.089567 | 0.091043 | 1.406e-06 |
| sort_map | 800000 | c2 | 0.056530, 0.056880, 0.055505, 0.056449, 0.055317, 0.055639, 0.057825, 0.055995, 0.055646 | 0.055317 | 0.055995 | 0.057825 | 5.778e-07 |
| sort_map | 800000 | clang | 0.054040, 0.054050, 0.053195, 0.052024, 0.051386, 0.053431, 0.052505, 0.053277, 0.052762 | 0.051386 | 0.053195 | 0.054050 | 7.035e-07 |
| sort_map | 800000 | rust | 0.032679, 0.031323, 0.032679, 0.030969, 0.033364, 0.030915, 0.032732, 0.031395, 0.032035 | 0.030915 | 0.032035 | 0.033364 | 7.092e-07 |
| sort_map | 3200000 | talma | 0.192331, 0.173920, 0.173583, 0.173504, 0.197629, 0.173990, 0.173890, 0.174740, 0.173334 | 0.173334 | 0.173920 | 0.197629 | 7.886e-05 |
| sort_map | 3200000 | talma-parent | 0.176952, 0.192958, 0.172859, 0.173646, 0.174622, 0.208733, 0.194245, 0.193277, 0.175945 | 0.172859 | 0.176952 | 0.208733 | 1.457e-04 |
| sort_map | 3200000 | c0 | 0.393822, 0.393972, 0.393152, 0.405406, 0.392920, 0.409918, 0.413551, 0.406488, 0.415578 | 0.392920 | 0.405406 | 0.415578 | 7.768e-05 |
| sort_map | 3200000 | c2 | 0.257483, 0.256771, 0.250923, 0.256885, 0.257277, 0.254948, 0.257371, 0.257728, 0.253672 | 0.250923 | 0.256885 | 0.257728 | 4.697e-06 |
| sort_map | 3200000 | clang | 0.246358, 0.237625, 0.243048, 0.242504, 0.242732, 0.237270, 0.240060, 0.242687, 0.238172 | 0.237270 | 0.242504 | 0.246358 | 8.329e-06 |
| sort_map | 3200000 | rust | 0.157093, 0.157659, 0.166401, 0.157289, 0.167085, 0.168630, 0.175813, 0.157604, 0.167339 | 0.157093 | 0.166401 | 0.175813 | 4.013e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007292 | 0.006903 | -0.000389 | -5.33% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025300 | 0.025013 | -0.000287 | -1.13% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.096504 | 0.097448 | 0.000944 | +0.98% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001609 | 0.001663 | 0.000054 | +3.36% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003279 | 0.003251 | -0.000028 | -0.85% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010127 | 0.010251 | 0.000124 | +1.22% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003916 | 0.004010 | 0.000094 | +2.40% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013153 | 0.013125 | -0.000028 | -0.21% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.050719 | 0.050994 | 0.000275 | +0.54% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005373 | 0.005541 | 0.000168 | +3.13% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020731 | 0.020474 | -0.000257 | -1.24% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.080772 | 0.080918 | 0.000146 | +0.18% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008380 | 0.008398 | 0.000018 | +0.21% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.037379 | 0.037580 | 0.000201 | +0.54% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.176952 | 0.173920 | -0.003032 | -1.71% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.62x; 64000000->256000000: 3.90x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.95x; 4096->16384: 3.15x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.27x; 400000->1600000: 3.89x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.70x; 2000000->8000000: 3.95x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.47x; 800000->3200000: 4.63x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251508 | 251764 | 252064 | 251764 | 252368 |
| dir_walk | 16384 | 21856 | 21856 | 21856 | 21856 | 21856 | 21860 |
| json_filter | 1600000 | 107300 | 107236 | 107784 | 107556 | 107348 | 107908 |
| expr_interp | 8000000 | 501440 | 501508 | 501760 | 502000 | 501760 | 502292 |
| sort_map | 3200000 | 26492 | 26508 | 26764 | 26764 | 26764 | 27372 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 50944 | 55280 | 4336 |
| dir_walk | 321920 | 321912 | -8 | 78448 | 82712 | 4264 |
| json_filter | 28712 | 28704 | -8 | 51120 | 55248 | 4128 |
| expr_interp | 23576 | 23568 | -8 | 46584 | 50776 | 4192 |
| sort_map | 23592 | 23584 | -8 | 46856 | 51064 | 4208 |

## Safe peers

Separate production safe-peer profile for the same five workloads and deterministic inputs: safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic Rust using `Vec`, slices, iterators, and standard collections with `#![forbid(unsafe_code)]`. C peers are unchanged and shared with the raw profile. The raw profile remains the compiler diagnostic; the safe profile is the product target.

## Safe peer conditions

| item | value |
|---|---|
| collections root | `collections/lib` |
| collections tree sha256 | `23b283c1629e6817ab9926213c7d379448e4b51da262c9a86efe2691a3c47df3` |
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

The parent tree contains all ten safe Talma and safe Rust sources, and 5 of those sources changed in this tier. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.038018 | 0.088286 | 0.091828 | 0.069154 | 0.41x | 0.55x | 0.43x | 0.39x | 1.28x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010529 | 0.011373 | 0.009823 | 0.009848 | 1.07x | 1.07x | 0.93x | 1.03x | 1.01x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.124869 | 0.054065 | 0.071030 | 0.044751 | 1.76x | 2.79x | 2.31x | 2.45x | 1.22x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.119673 | 0.098195 | 0.090642 | 0.090455 | 1.32x | 1.32x | 1.22x | 1.48x | 1.08x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.290570 | 0.260945 | 0.256885 | 0.242504 | 1.13x | 1.20x | 1.11x | 1.67x | 1.57x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.003432 | 0.003530 | 0.004482 | 1.015e-07 | 0.006009 | 0.006133 | 0.006499 | 2.462e-08 | 0.52x | 0.71x | 0.58x | 0.51x | 1.09x |
| 64000000 | 0.007596 | 0.009791 | 0.011886 | 1.499e-06 | 0.020803 | 0.022637 | 0.027917 | 4.205e-06 | 0.41x | 0.54x | 0.43x | 0.39x | 1.26x |
| 256000000 | 0.037147 | 0.038018 | 0.041448 | 2.499e-06 | 0.083173 | 0.088286 | 0.100204 | 2.870e-05 | 0.41x | 0.55x | 0.43x | 0.39x | 1.28x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001629 | 0.001639 | 0.001708 | 5.342e-10 | 0.001643 | 0.001816 | 0.001894 | 4.474e-09 | 1.03x | 1.03x | 0.90x | 0.99x | 1.03x |
| 4096 | 0.003393 | 0.003422 | 0.003580 | 3.119e-09 | 0.003693 | 0.003871 | 0.004641 | 7.672e-08 | 1.05x | 1.05x | 0.88x | 1.05x | 1.05x |
| 16384 | 0.010386 | 0.010529 | 0.010981 | 4.457e-08 | 0.011189 | 0.011373 | 0.011658 | 1.821e-08 | 1.07x | 1.07x | 0.93x | 1.03x | 1.01x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.008274 | 0.008486 | 0.008901 | 3.295e-08 | 0.003986 | 0.004285 | 0.004883 | 6.584e-08 | 1.63x | 2.40x | 1.98x | 2.12x | 1.22x |
| 400000 | 0.031386 | 0.031926 | 0.032648 | 1.528e-07 | 0.013728 | 0.014070 | 0.014438 | 3.293e-08 | 1.76x | 2.75x | 2.27x | 2.43x | 1.17x |
| 1600000 | 0.123531 | 0.124869 | 0.127817 | 1.621e-06 | 0.053465 | 0.054065 | 0.054621 | 1.735e-07 | 1.76x | 2.79x | 2.31x | 2.45x | 1.22x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.007770 | 0.007798 | 0.008733 | 1.145e-07 | 0.006443 | 0.006917 | 0.008174 | 2.389e-07 | 1.30x | 1.22x | 1.13x | 1.41x | 1.12x |
| 2000000 | 0.029498 | 0.030478 | 0.031709 | 4.423e-07 | 0.023793 | 0.024513 | 0.025746 | 4.612e-07 | 1.32x | 1.32x | 1.24x | 1.49x | 1.06x |
| 8000000 | 0.117799 | 0.119673 | 0.121954 | 1.349e-06 | 0.097154 | 0.098195 | 0.098736 | 2.046e-07 | 1.32x | 1.32x | 1.22x | 1.48x | 1.08x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.010992 | 0.011390 | 0.012108 | 1.831e-07 | 0.013494 | 0.013979 | 0.014308 | 5.973e-08 | 0.84x | 0.90x | 0.81x | 1.36x | 1.92x |
| 800000 | 0.051140 | 0.052065 | 0.057945 | 5.267e-06 | 0.055188 | 0.055977 | 0.059319 | 1.590e-06 | 0.93x | 0.98x | 0.93x | 1.39x | 1.75x |
| 3200000 | 0.285791 | 0.290570 | 0.308607 | 8.863e-05 | 0.251861 | 0.260945 | 0.264828 | 1.365e-05 | 1.13x | 1.20x | 1.11x | 1.67x | 1.57x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.003530, 0.003558, 0.003432, 0.003448, 0.004482, 0.003869, 0.003523, 0.003470, 0.003533 | 0.003432 | 0.003530 | 0.004482 | 1.015e-07 |
| literal_search | 16000000 | rust-safe | 0.006009, 0.006051, 0.006035, 0.006331, 0.006133, 0.006019, 0.006142, 0.006499, 0.006239 | 0.006009 | 0.006133 | 0.006499 | 2.462e-08 |
| literal_search | 64000000 | talma-safe | 0.010309, 0.008675, 0.010759, 0.011886, 0.008904, 0.010294, 0.008829, 0.007596, 0.009791 | 0.007596 | 0.009791 | 0.011886 | 1.499e-06 |
| literal_search | 64000000 | rust-safe | 0.027917, 0.020803, 0.024580, 0.021475, 0.022637, 0.022787, 0.022669, 0.022536, 0.021118 | 0.020803 | 0.022637 | 0.027917 | 4.205e-06 |
| literal_search | 256000000 | talma-safe | 0.037984, 0.041448, 0.040709, 0.037147, 0.037769, 0.038018, 0.037619, 0.040521, 0.040576 | 0.037147 | 0.038018 | 0.041448 | 2.499e-06 |
| literal_search | 256000000 | rust-safe | 0.086239, 0.089943, 0.089259, 0.085757, 0.083173, 0.100204, 0.098034, 0.088286, 0.087215 | 0.083173 | 0.088286 | 0.100204 | 2.870e-05 |
| dir_walk | 1024 | talma-safe | 0.001708, 0.001657, 0.001639, 0.001635, 0.001638, 0.001629, 0.001660, 0.001643, 0.001632 | 0.001629 | 0.001639 | 0.001708 | 5.342e-10 |
| dir_walk | 1024 | rust-safe | 0.001643, 0.001760, 0.001766, 0.001854, 0.001894, 0.001820, 0.001811, 0.001816, 0.001819 | 0.001643 | 0.001816 | 0.001894 | 4.474e-09 |
| dir_walk | 4096 | talma-safe | 0.003410, 0.003422, 0.003487, 0.003483, 0.003580, 0.003444, 0.003409, 0.003393, 0.003413 | 0.003393 | 0.003422 | 0.003580 | 3.119e-09 |
| dir_walk | 4096 | rust-safe | 0.003729, 0.003709, 0.004006, 0.003871, 0.003693, 0.003757, 0.003962, 0.004641, 0.003925 | 0.003693 | 0.003871 | 0.004641 | 7.672e-08 |
| dir_walk | 16384 | talma-safe | 0.010809, 0.010414, 0.010865, 0.010425, 0.010567, 0.010386, 0.010981, 0.010442, 0.010529 | 0.010386 | 0.010529 | 0.010981 | 4.457e-08 |
| dir_walk | 16384 | rust-safe | 0.011373, 0.011526, 0.011231, 0.011189, 0.011658, 0.011366, 0.011432, 0.011435, 0.011332 | 0.011189 | 0.011373 | 0.011658 | 1.821e-08 |
| json_filter | 100000 | talma-safe | 0.008426, 0.008382, 0.008517, 0.008758, 0.008573, 0.008274, 0.008461, 0.008486, 0.008901 | 0.008274 | 0.008486 | 0.008901 | 3.295e-08 |
| json_filter | 100000 | rust-safe | 0.004883, 0.004471, 0.004133, 0.004147, 0.004496, 0.003986, 0.004285, 0.004470, 0.004164 | 0.003986 | 0.004285 | 0.004883 | 6.584e-08 |
| json_filter | 400000 | talma-safe | 0.031613, 0.032648, 0.031737, 0.032149, 0.032306, 0.031532, 0.031386, 0.031926, 0.032214 | 0.031386 | 0.031926 | 0.032648 | 1.528e-07 |
| json_filter | 400000 | rust-safe | 0.014070, 0.013981, 0.014086, 0.013959, 0.014438, 0.014100, 0.014039, 0.013728, 0.014217 | 0.013728 | 0.014070 | 0.014438 | 3.293e-08 |
| json_filter | 1600000 | talma-safe | 0.123531, 0.125119, 0.123641, 0.125263, 0.123694, 0.124869, 0.125360, 0.127817, 0.123978 | 0.123531 | 0.124869 | 0.127817 | 1.621e-06 |
| json_filter | 1600000 | rust-safe | 0.054432, 0.054621, 0.053607, 0.054065, 0.054393, 0.053685, 0.053465, 0.053483, 0.054157 | 0.053465 | 0.054065 | 0.054621 | 1.735e-07 |
| expr_interp | 500000 | talma-safe | 0.007770, 0.007798, 0.008733, 0.008361, 0.008271, 0.007793, 0.008305, 0.007779, 0.007778 | 0.007770 | 0.007798 | 0.008733 | 1.145e-07 |
| expr_interp | 500000 | rust-safe | 0.006859, 0.006465, 0.006443, 0.006917, 0.006834, 0.007033, 0.007323, 0.008174, 0.007139 | 0.006443 | 0.006917 | 0.008174 | 2.389e-07 |
| expr_interp | 2000000 | talma-safe | 0.030479, 0.029828, 0.029498, 0.029585, 0.031709, 0.030892, 0.030478, 0.030068, 0.030731 | 0.029498 | 0.030478 | 0.031709 | 4.423e-07 |
| expr_interp | 2000000 | rust-safe | 0.024512, 0.025746, 0.024335, 0.025515, 0.024432, 0.023793, 0.024513, 0.025489, 0.025704 | 0.023793 | 0.024513 | 0.025746 | 4.612e-07 |
| expr_interp | 8000000 | talma-safe | 0.119492, 0.119289, 0.117799, 0.117920, 0.120001, 0.119673, 0.121954, 0.119910, 0.120015 | 0.117799 | 0.119673 | 0.121954 | 1.349e-06 |
| expr_interp | 8000000 | rust-safe | 0.098473, 0.098079, 0.097794, 0.098736, 0.097154, 0.098195, 0.097926, 0.098465, 0.098495 | 0.097154 | 0.098195 | 0.098736 | 2.046e-07 |
| sort_map | 200000 | talma-safe | 0.011390, 0.011071, 0.011776, 0.011722, 0.010992, 0.011985, 0.012108, 0.011009, 0.011006 | 0.010992 | 0.011390 | 0.012108 | 1.831e-07 |
| sort_map | 200000 | rust-safe | 0.013979, 0.014205, 0.014141, 0.014308, 0.013941, 0.013674, 0.013494, 0.014111, 0.013907 | 0.013494 | 0.013979 | 0.014308 | 5.973e-08 |
| sort_map | 800000 | talma-safe | 0.051372, 0.051371, 0.052194, 0.052347, 0.051140, 0.052065, 0.056283, 0.051782, 0.057945 | 0.051140 | 0.052065 | 0.057945 | 5.267e-06 |
| sort_map | 800000 | rust-safe | 0.059319, 0.055977, 0.055478, 0.056120, 0.057425, 0.056422, 0.055409, 0.055188, 0.055263 | 0.055188 | 0.055977 | 0.059319 | 1.590e-06 |
| sort_map | 3200000 | talma-safe | 0.290570, 0.285791, 0.308292, 0.289472, 0.306429, 0.289409, 0.308607, 0.288541, 0.306684 | 0.285791 | 0.290570 | 0.308607 | 8.863e-05 |
| sort_map | 3200000 | rust-safe | 0.261937, 0.260233, 0.251861, 0.264751, 0.263718, 0.264828, 0.260106, 0.260945, 0.260015 | 0.251861 | 0.260945 | 0.264828 | 1.365e-05 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267672 | 251720 | 251764 | 252064 | 251764 | 251508 | 252368 |
| dir_walk | 16384 | 21860 | 21864 | 21856 | 21856 | 21856 | 21856 | 21860 |
| json_filter | 1600000 | 107196 | 108140 | 107784 | 107556 | 107348 | 107300 | 107908 |
| expr_interp | 8000000 | 501448 | 502368 | 501760 | 502000 | 501760 | 501440 | 502292 |
| sort_map | 3200000 | 26512 | 27344 | 26764 | 26764 | 26764 | 26492 | 27372 |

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
## Goal outcomes

| target | outcome | profile | workload and largest size | Talma median (s) | C-O2 gcc med (s) | C-O2 clang med (s) | peer median (s) | T/C-O2 gcc | T/C-O2 clang | T/peer | safety tax |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.097448 | 0.091828 | 0.069154 | 0.069000 (raw Rust) | 1.06x | 1.41x | 1.41x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.010251 | 0.009823 | 0.009848 | 0.011281 (raw Rust) | 1.04x | 1.04x | 0.91x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.050994 | 0.071030 | 0.044751 | 0.044253 (raw Rust) | 0.72x | 1.14x | 1.15x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.080918 | 0.090642 | 0.090455 | 0.091318 (raw Rust) | 0.89x | 0.89x | 0.89x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.173920 | 0.256885 | 0.242504 | 0.166401 (raw Rust) | 0.68x | 0.72x | 1.05x | - |
| S-W1 | beat both | safe | literal_search, 256000000 (buffer bytes) | 0.038018 | 0.091828 | 0.069154 | 0.088286 (safe Rust) | 0.41x | 0.55x | 0.43x | Safe Talma/raw Talma 0.39x; Safe Rust/raw Rust 1.28x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.010529 | 0.009823 | 0.009848 | 0.011373 (safe Rust) | 1.07x | 1.07x | 0.93x | Safe Talma/raw Talma 1.03x; Safe Rust/raw Rust 1.01x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.124869 | 0.071030 | 0.044751 | 0.054065 (safe Rust) | 1.76x | 2.79x | 2.31x | Safe Talma/raw Talma 2.45x; Safe Rust/raw Rust 1.22x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.119673 | 0.090642 | 0.090455 | 0.098195 (safe Rust) | 1.32x | 1.32x | 1.22x | Safe Talma/raw Talma 1.48x; Safe Rust/raw Rust 1.08x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.290570 | 0.256885 | 0.242504 | 0.260945 (safe Rust) | 1.13x | 1.20x | 1.11x | Safe Talma/raw Talma 1.67x; Safe Rust/raw Rust 1.57x |

## views-bulk-api tier record

Tier `views-bulk-api` is a runtime-only stdlib/workload tier on parent `tier/waist-checked-inline` at commit `339c24c0db6d755e3e5e26d5ca246956d3dd2661`. Compiler source under `current/src/compiler.talma` and `current/lib/cmp/`, assembler source under `assembler/src/`, and seed `current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) are byte-identical to parent; no compiler-engine benchmark run applies and no new compiler `.text` record is generated. The fixed-point comparison `clif_A == clif_B == clif_C == current/frozen.clif` holds by source and seed identity.

The library model adds `stdlib/lib/std/view.talma` with `viewBoundaryAt`, `viewBoundaryScan`, and `viewBoundarySlice` over existing `viewValid`/`viewLen`/`viewDecodeAt`/`viewSlice` builtins, preserving the flat 40-byte view cell, owner retention, no-copy slices, `exit 136` range/boundary traps, `exit 137` invalid-UTF-8 traps, RFC 3629 noncharacters, and no normalization or collation. `collections/lib/std/scan.talma` adds checked `bufFindByte` using `memchr` only after guards, `collections/lib/std/num.talma` adds `numParseI64` (Result), `numParseI64Trap` (exit 136 on invalid/overflow/trailing input), and `numFormatI64` (signed i64 minimum/maximum/negative/zero, width guard before writes), and `collections/lib/std/buffer.talma` retains `bufSetRangeFrom` and `bufRangeEq`. No new `CoreType`/`Type`, data tag, cell layout, owner rule, primitive, intrinsic, or compiler builtin is added. The recorded plan and post-measurement scope note are in `docs/ARCHITECTURE.md`; `bufFindByte` moved to `std/scan.talma` and `numParseI64Trap` was added after measured smallest-size preflight showed that importing `memchr` through `std/buffer` or allocating `Result` cells in `parseSize` raised non-targeted safe rows.

All five safe workloads replace local digit/format duplication with `numFormatI64`; `literal_search`, `json_filter`, `expr_interp`, and `sort_map` parse through `numParseI64Trap`; safe `literal_search` uses `bufFindByte` and `bufRangeEq` in its match/scan path; safe `json_filter` uses `bufSetRangeFrom`, `bufRangeEq`, and `numFormatI64` for generation and literal matching. Raw workloads and C/Rust peers are byte-identical to parent, and safe outputs are byte-equal with parent-mode eight-way parity at all three sizes before timing.

Smallest-size deterministic Callgrind preflight has two-run identity per side, byte-equal parent/child outputs, raw rows delta 0, every safe row non-increasing, and targeted safe `literal_search` -322,837,909 Ir (-93.9232%) and safe `json_filter` -1,300,313 Ir (-0.5405%); see `## Workload Callgrind preflight`. The quiet-host parent-mode N=9 workload session (loadavg 0.64 1.05 1.58 1/2068 6498, CPU frequency 624.194 MHz, empty-process floor 0.000959 s) gives largest-size raw medians `literal_search` 0.097448 s, `dir_walk` 0.010251 s, `json_filter` 0.050994 s, `expr_interp` 0.080918 s, `sort_map` 0.173920 s and safe medians 0.038018 s, 0.010529 s, 0.124869 s, 0.119673 s, 0.290570 s. `Goal outcomes` are T-W1 not met, T-W2 not met, T-W3 not met, T-W4 beat both, T-W5 semi-met, S-W1 beat both, S-W2 not met, S-W3 not met, S-W4 not met, S-W5 not met; no target is marked `met`. Binary sizes raw deltas are -8 bytes on all five workloads and safe deltas are +4,336, +4,264, +4,128, +4,192, +4,208 bytes for `literal_search`, `dir_walk`, `json_filter`, `expr_interp`, `sort_map`. Child stdlib tree sha256 is `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27`, child collections tree sha256 is `23b283c1629e6817ab9926213c7d379448e4b51da262c9a86efe2691a3c47df3`, and parent roots and safe source hashes are recorded in the generated `Conditions` and `Safe source identity` tables. The `views-bulk` suite adds 61 positive and 15 fire-on-fault arms covering view boundaries/traps/nested lifetime/allocation and Valgrind, checked scan/copy/compare positives/traps/guard-before-bulk CLIF/relocations/behavioral mutants, and numeric parse/format range/trap/width/round-trip/mutant arms with every behavioral mutant compiling, assembling, linking, running, and failing on observed behavior; existing legacy view/string and checked-bulk arms are preserved. `waist-general-inline` remains blocked pending an explicit human bootstrap/self-hosting decision because it changes compiler-source CLIF and breaks `clif_A == clif_B == clif_C == current/frozen.clif`. No timing threshold or CI timing assertion is added.

## Workload Callgrind preflight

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

<!-- endbenchmark-section:workloads -->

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
