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
| literal_search | 256000000 (buffer bytes) | 0.097458 | 0.231399 | 0.091883 | 0.068034 | 0.069402 | 0.42x | 1.06x | 1.43x | 1.40x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.013243 | 0.010776 | 0.009908 | 0.010984 | 0.012352 | 1.23x | 1.34x | 1.21x | 1.07x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050798 | 0.243809 | 0.071209 | 0.044997 | 0.043368 | 0.21x | 0.71x | 1.13x | 1.17x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.080784 | 0.167021 | 0.091784 | 0.091060 | 0.091206 | 0.48x | 0.88x | 0.89x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.197775 | 0.427473 | 0.258159 | 0.258962 | 0.181970 | 0.46x | 0.77x | 0.76x | 1.09x | byte-equal (`cmp` exit 0) |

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
| stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| collections root | `collections/lib` |
| collections tree sha256 | `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99` |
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
| host loadavg | 1.43 1.14 1.07 3/2081 4283 |
| cpu frequency | 5344.962 MHz |
| instrument floor | 0.000873 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-waist-checked-parent/current/frozen.clif` (2213833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-waist-checked-parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent collections root | `/tmp/talma-waist-checked-parent/collections/lib` |
| parent collections tree sha256 | `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99` |
| parent workload root | `/tmp/talma-waist-checked-parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-waist-checked-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-waist-checked-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-waist-checked-parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-waist-checked-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-waist-checked-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006418 | 0.006941 | 0.007736 | 1.491e-07 | 0.015105 | 0.015336 | 0.016911 | 2.940e-07 | 0.006498 | 0.006801 | 0.007129 | 5.373e-08 | 0.004741 | 0.005023 | 0.005192 | 1.904e-08 | 0.005115 | 0.005572 | 0.006045 | 7.675e-08 | 0.45x | 1.02x | 1.38x | 1.25x |
| 64000000 | 0.023811 | 0.025095 | 0.026072 | 4.076e-07 | 0.056537 | 0.056966 | 0.059927 | 1.027e-06 | 0.023684 | 0.024125 | 0.024419 | 6.420e-08 | 0.017153 | 0.017724 | 0.018922 | 2.784e-07 | 0.017556 | 0.017833 | 0.020725 | 1.022e-06 | 0.44x | 1.04x | 1.42x | 1.41x |
| 256000000 | 0.096704 | 0.097458 | 0.099650 | 8.430e-07 | 0.223177 | 0.231399 | 0.232752 | 1.438e-05 | 0.091098 | 0.091883 | 0.095209 | 1.597e-06 | 0.066268 | 0.068034 | 0.071679 | 3.044e-06 | 0.068242 | 0.069402 | 0.076374 | 6.943e-06 | 0.42x | 1.06x | 1.43x | 1.40x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001230 | 0.001281 | 0.001986 | 4.984e-08 | 0.001573 | 0.001616 | 0.001671 | 9.428e-10 | 0.001481 | 0.001589 | 0.001669 | 2.256e-09 | 0.001584 | 0.001608 | 0.001828 | 5.172e-09 | 0.001761 | 0.001802 | 0.001942 | 4.354e-09 | 0.79x | 0.81x | 0.80x | 0.71x |
| 4096 | 0.003223 | 0.003286 | 0.003504 | 6.415e-09 | 0.003193 | 0.003265 | 0.004199 | 9.049e-08 | 0.003146 | 0.003196 | 0.004293 | 1.201e-07 | 0.003136 | 0.003264 | 0.003774 | 3.208e-08 | 0.003238 | 0.003523 | 0.004015 | 7.420e-08 | 1.01x | 1.03x | 1.01x | 0.93x |
| 16384 | 0.010357 | 0.013243 | 0.015429 | 2.201e-06 | 0.009409 | 0.010776 | 0.012234 | 1.020e-06 | 0.009652 | 0.009908 | 0.012364 | 6.363e-07 | 0.009749 | 0.010984 | 0.012883 | 1.373e-06 | 0.011596 | 0.012352 | 0.015415 | 1.582e-06 | 1.23x | 1.34x | 1.21x | 1.07x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003884 | 0.003927 | 0.004287 | 1.864e-08 | 0.015646 | 0.015985 | 0.016091 | 2.485e-08 | 0.005055 | 0.005179 | 0.006102 | 9.618e-08 | 0.003487 | 0.003528 | 0.004219 | 7.997e-08 | 0.003473 | 0.003535 | 0.003919 | 1.984e-08 | 0.25x | 0.76x | 1.11x | 1.11x |
| 400000 | 0.012788 | 0.013338 | 0.013780 | 1.327e-07 | 0.060478 | 0.060835 | 0.061962 | 2.166e-07 | 0.017599 | 0.018031 | 0.018634 | 7.502e-08 | 0.011358 | 0.011859 | 0.012139 | 7.213e-08 | 0.011176 | 0.011464 | 0.011778 | 3.350e-08 | 0.22x | 0.74x | 1.12x | 1.16x |
| 1600000 | 0.050158 | 0.050798 | 0.051170 | 9.179e-08 | 0.242238 | 0.243809 | 0.245750 | 1.039e-06 | 0.070073 | 0.071209 | 0.071751 | 4.542e-07 | 0.044348 | 0.044997 | 0.047267 | 6.468e-07 | 0.042468 | 0.043368 | 0.045354 | 5.330e-07 | 0.21x | 0.71x | 1.13x | 1.17x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005182 | 0.005515 | 0.006253 | 8.623e-08 | 0.010961 | 0.011396 | 0.012376 | 2.072e-07 | 0.006212 | 0.006405 | 0.007641 | 1.795e-07 | 0.005929 | 0.006271 | 0.006694 | 5.447e-08 | 0.006028 | 0.006283 | 0.006888 | 7.375e-08 | 0.48x | 0.86x | 0.88x | 0.88x |
| 2000000 | 0.019307 | 0.020141 | 0.022979 | 1.322e-06 | 0.041382 | 0.042034 | 0.043140 | 3.081e-07 | 0.021108 | 0.022072 | 0.022621 | 1.984e-07 | 0.021417 | 0.022378 | 0.022814 | 3.107e-07 | 0.021703 | 0.022372 | 0.023699 | 3.336e-07 | 0.48x | 0.91x | 0.90x | 0.90x |
| 8000000 | 0.079848 | 0.080784 | 0.082100 | 6.405e-07 | 0.166422 | 0.167021 | 0.167965 | 1.903e-07 | 0.088828 | 0.091784 | 0.092266 | 1.788e-06 | 0.089472 | 0.091060 | 0.092330 | 6.163e-07 | 0.090114 | 0.091206 | 0.091707 | 2.081e-07 | 0.48x | 0.88x | 0.89x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008211 | 0.008333 | 0.009633 | 3.065e-07 | 0.020301 | 0.020647 | 0.021349 | 7.921e-08 | 0.013464 | 0.014052 | 0.014268 | 8.115e-08 | 0.012429 | 0.012587 | 0.013040 | 2.870e-08 | 0.007178 | 0.007341 | 0.007923 | 6.927e-08 | 0.40x | 0.59x | 0.66x | 1.14x |
| 800000 | 0.035087 | 0.038476 | 0.042181 | 3.472e-06 | 0.087217 | 0.089446 | 0.091639 | 1.725e-06 | 0.056412 | 0.057075 | 0.057481 | 1.018e-07 | 0.053133 | 0.053475 | 0.054402 | 1.370e-07 | 0.031208 | 0.032711 | 0.034275 | 8.342e-07 | 0.43x | 0.67x | 0.72x | 1.18x |
| 3200000 | 0.183574 | 0.197775 | 0.241846 | 2.913e-04 | 0.411640 | 0.427473 | 0.511986 | 9.473e-04 | 0.252349 | 0.258159 | 0.292846 | 1.753e-04 | 0.251867 | 0.258962 | 0.275188 | 4.454e-05 | 0.176420 | 0.181970 | 0.198801 | 4.752e-05 | 0.46x | 0.77x | 0.76x | 1.09x |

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
| empty-process floor | control | control | 0.001042, 0.001042, 0.000991, 0.000873, 0.001012, 0.000958, 0.000937, 0.000925, 0.000927 | 0.000873 | 0.000958 | 0.001042 | 3.003e-09 |
| literal_search | 16000000 | talma | 0.007736, 0.007076, 0.006418, 0.007468, 0.006834, 0.006646, 0.006941, 0.006817, 0.007223 | 0.006418 | 0.006941 | 0.007736 | 1.491e-07 |
| literal_search | 16000000 | talma-parent | 0.006793, 0.006888, 0.006739, 0.006941, 0.006690, 0.007429, 0.007549, 0.006946, 0.007434 | 0.006690 | 0.006941 | 0.007549 | 9.791e-08 |
| literal_search | 16000000 | c0 | 0.016911, 0.015136, 0.015105, 0.015424, 0.015336, 0.015227, 0.015565, 0.015928, 0.015209 | 0.015105 | 0.015336 | 0.016911 | 2.940e-07 |
| literal_search | 16000000 | c2 | 0.006525, 0.006554, 0.006801, 0.007003, 0.006513, 0.006498, 0.006967, 0.006889, 0.007129 | 0.006498 | 0.006801 | 0.007129 | 5.373e-08 |
| literal_search | 16000000 | clang | 0.004905, 0.005192, 0.005073, 0.004741, 0.004865, 0.005023, 0.005179, 0.005009, 0.005048 | 0.004741 | 0.005023 | 0.005192 | 1.904e-08 |
| literal_search | 16000000 | rust | 0.005115, 0.005391, 0.005756, 0.006045, 0.005621, 0.005140, 0.005391, 0.005592, 0.005572 | 0.005115 | 0.005572 | 0.006045 | 7.675e-08 |
| literal_search | 64000000 | talma | 0.025095, 0.024784, 0.026072, 0.025404, 0.024465, 0.025585, 0.025225, 0.023811, 0.024544 | 0.023811 | 0.025095 | 0.026072 | 4.076e-07 |
| literal_search | 64000000 | talma-parent | 0.025673, 0.025177, 0.025309, 0.025362, 0.025802, 0.024340, 0.023901, 0.024928, 0.024879 | 0.023901 | 0.025177 | 0.025802 | 3.335e-07 |
| literal_search | 64000000 | c0 | 0.059927, 0.056966, 0.056541, 0.057437, 0.057460, 0.056537, 0.056627, 0.056552, 0.057066 | 0.056537 | 0.056966 | 0.059927 | 1.027e-06 |
| literal_search | 64000000 | c2 | 0.023909, 0.023738, 0.024179, 0.023684, 0.024125, 0.024312, 0.023740, 0.024140, 0.024419 | 0.023684 | 0.024125 | 0.024419 | 6.420e-08 |
| literal_search | 64000000 | clang | 0.017194, 0.017153, 0.017798, 0.017724, 0.018359, 0.018922, 0.017543, 0.017943, 0.017563 | 0.017153 | 0.017724 | 0.018922 | 2.784e-07 |
| literal_search | 64000000 | rust | 0.020725, 0.017556, 0.019024, 0.019409, 0.017698, 0.017791, 0.017833, 0.018741, 0.017719 | 0.017556 | 0.017833 | 0.020725 | 1.022e-06 |
| literal_search | 256000000 | talma | 0.097458, 0.098853, 0.096837, 0.099650, 0.097592, 0.098136, 0.097305, 0.096704, 0.097137 | 0.096704 | 0.097458 | 0.099650 | 8.430e-07 |
| literal_search | 256000000 | talma-parent | 0.096619, 0.098377, 0.098172, 0.097289, 0.095056, 0.098201, 0.098387, 0.097317, 0.096660 | 0.095056 | 0.097317 | 0.098387 | 1.090e-06 |
| literal_search | 256000000 | c0 | 0.231399, 0.226600, 0.232023, 0.231742, 0.232665, 0.223177, 0.223918, 0.225225, 0.232752 | 0.223177 | 0.231399 | 0.232752 | 1.438e-05 |
| literal_search | 256000000 | c2 | 0.091662, 0.095209, 0.093969, 0.091883, 0.091098, 0.092065, 0.091414, 0.091845, 0.092764 | 0.091098 | 0.091883 | 0.095209 | 1.597e-06 |
| literal_search | 256000000 | clang | 0.068894, 0.066268, 0.066334, 0.068034, 0.071679, 0.069186, 0.069033, 0.066445, 0.066449 | 0.066268 | 0.068034 | 0.071679 | 3.044e-06 |
| literal_search | 256000000 | rust | 0.076374, 0.069351, 0.069371, 0.068242, 0.068411, 0.074191, 0.069543, 0.070053, 0.069402 | 0.068242 | 0.069402 | 0.076374 | 6.943e-06 |
| dir_walk | 1024 | talma | 0.001986, 0.001422, 0.001332, 0.001270, 0.001250, 0.001302, 0.001281, 0.001230, 0.001278 | 0.001230 | 0.001281 | 0.001986 | 4.984e-08 |
| dir_walk | 1024 | talma-parent | 0.001407, 0.001259, 0.001219, 0.001232, 0.001267, 0.001232, 0.001356, 0.001701, 0.001728 | 0.001219 | 0.001267 | 0.001728 | 3.584e-08 |
| dir_walk | 1024 | c0 | 0.001616, 0.001621, 0.001671, 0.001635, 0.001620, 0.001580, 0.001573, 0.001574, 0.001592 | 0.001573 | 0.001616 | 0.001671 | 9.428e-10 |
| dir_walk | 1024 | c2 | 0.001669, 0.001621, 0.001481, 0.001599, 0.001589, 0.001574, 0.001572, 0.001611, 0.001578 | 0.001481 | 0.001589 | 0.001669 | 2.256e-09 |
| dir_walk | 1024 | clang | 0.001587, 0.001654, 0.001828, 0.001648, 0.001592, 0.001649, 0.001584, 0.001608, 0.001600 | 0.001584 | 0.001608 | 0.001828 | 5.172e-09 |
| dir_walk | 1024 | rust | 0.001802, 0.001942, 0.001901, 0.001819, 0.001768, 0.001767, 0.001761, 0.001762, 0.001892 | 0.001761 | 0.001802 | 0.001942 | 4.354e-09 |
| dir_walk | 4096 | talma | 0.003223, 0.003331, 0.003241, 0.003504, 0.003286, 0.003258, 0.003249, 0.003289, 0.003333 | 0.003223 | 0.003286 | 0.003504 | 6.415e-09 |
| dir_walk | 4096 | talma-parent | 0.003253, 0.003254, 0.003230, 0.004437, 0.003228, 0.003289, 0.003983, 0.003117, 0.003325 | 0.003117 | 0.003254 | 0.004437 | 1.761e-07 |
| dir_walk | 4096 | c0 | 0.003242, 0.003453, 0.003209, 0.003265, 0.003224, 0.003193, 0.003535, 0.004199, 0.003354 | 0.003193 | 0.003265 | 0.004199 | 9.049e-08 |
| dir_walk | 4096 | c2 | 0.003209, 0.003187, 0.004293, 0.003146, 0.003196, 0.003203, 0.003196, 0.003208, 0.003190 | 0.003146 | 0.003196 | 0.004293 | 1.201e-07 |
| dir_walk | 4096 | clang | 0.003148, 0.003228, 0.003264, 0.003774, 0.003136, 0.003224, 0.003331, 0.003274, 0.003282 | 0.003136 | 0.003264 | 0.003774 | 3.208e-08 |
| dir_walk | 4096 | rust | 0.003671, 0.004015, 0.003689, 0.003812, 0.003523, 0.003295, 0.003242, 0.003238, 0.003239 | 0.003238 | 0.003523 | 0.004015 | 7.420e-08 |
| dir_walk | 16384 | talma | 0.015429, 0.013243, 0.013081, 0.011632, 0.011456, 0.014291, 0.013639, 0.013729, 0.010357 | 0.010357 | 0.013243 | 0.015429 | 2.201e-06 |
| dir_walk | 16384 | talma-parent | 0.010536, 0.010712, 0.013180, 0.011636, 0.010543, 0.011023, 0.010573, 0.009929, 0.011019 | 0.009929 | 0.010712 | 0.013180 | 7.769e-07 |
| dir_walk | 16384 | c0 | 0.009409, 0.012234, 0.010074, 0.011902, 0.010776, 0.009921, 0.011071, 0.012210, 0.010007 | 0.009409 | 0.010776 | 0.012234 | 1.020e-06 |
| dir_walk | 16384 | c2 | 0.012364, 0.009652, 0.010223, 0.010041, 0.009908, 0.009883, 0.009966, 0.009706, 0.009703 | 0.009652 | 0.009908 | 0.012364 | 6.363e-07 |
| dir_walk | 16384 | clang | 0.010753, 0.009749, 0.009853, 0.011337, 0.012826, 0.012883, 0.012303, 0.010984, 0.009984 | 0.009749 | 0.010984 | 0.012883 | 1.373e-06 |
| dir_walk | 16384 | rust | 0.012352, 0.011989, 0.014098, 0.012184, 0.011813, 0.013797, 0.011596, 0.015415, 0.014044 | 0.011596 | 0.012352 | 0.015415 | 1.582e-06 |
| json_filter | 100000 | talma | 0.003919, 0.003927, 0.003904, 0.003887, 0.004087, 0.003968, 0.004172, 0.004287, 0.003884 | 0.003884 | 0.003927 | 0.004287 | 1.864e-08 |
| json_filter | 100000 | talma-parent | 0.003905, 0.003885, 0.004393, 0.004014, 0.004057, 0.003924, 0.003886, 0.003906, 0.003884 | 0.003884 | 0.003906 | 0.004393 | 2.432e-08 |
| json_filter | 100000 | c0 | 0.015646, 0.015985, 0.015717, 0.016049, 0.016062, 0.016091, 0.015743, 0.015889, 0.015997 | 0.015646 | 0.015985 | 0.016091 | 2.485e-08 |
| json_filter | 100000 | c2 | 0.005224, 0.005154, 0.005375, 0.005179, 0.005499, 0.006102, 0.005108, 0.005055, 0.005101 | 0.005055 | 0.005179 | 0.006102 | 9.618e-08 |
| json_filter | 100000 | clang | 0.003523, 0.003808, 0.003563, 0.003528, 0.003487, 0.003508, 0.004219, 0.004185, 0.003496 | 0.003487 | 0.003528 | 0.004219 | 7.997e-08 |
| json_filter | 100000 | rust | 0.003742, 0.003535, 0.003919, 0.003616, 0.003611, 0.003508, 0.003473, 0.003474, 0.003492 | 0.003473 | 0.003535 | 0.003919 | 1.984e-08 |
| json_filter | 400000 | talma | 0.013422, 0.013338, 0.013648, 0.012843, 0.012880, 0.013230, 0.013718, 0.013780, 0.012788 | 0.012788 | 0.013338 | 0.013780 | 1.327e-07 |
| json_filter | 400000 | talma-parent | 0.013295, 0.013142, 0.013612, 0.013406, 0.013062, 0.012860, 0.013531, 0.013000, 0.013237 | 0.012860 | 0.013237 | 0.013612 | 5.521e-08 |
| json_filter | 400000 | c0 | 0.060982, 0.060570, 0.061304, 0.060835, 0.061374, 0.060713, 0.061962, 0.060518, 0.060478 | 0.060478 | 0.060835 | 0.061962 | 2.166e-07 |
| json_filter | 400000 | c2 | 0.017599, 0.018634, 0.018345, 0.017911, 0.018031, 0.017980, 0.017950, 0.018126, 0.018162 | 0.017599 | 0.018031 | 0.018634 | 7.502e-08 |
| json_filter | 400000 | clang | 0.012075, 0.011961, 0.011711, 0.012139, 0.011724, 0.012123, 0.011859, 0.011358, 0.011453 | 0.011358 | 0.011859 | 0.012139 | 7.213e-08 |
| json_filter | 400000 | rust | 0.011329, 0.011176, 0.011430, 0.011289, 0.011576, 0.011464, 0.011609, 0.011660, 0.011778 | 0.011176 | 0.011464 | 0.011778 | 3.350e-08 |
| json_filter | 1600000 | talma | 0.050668, 0.050983, 0.050798, 0.051170, 0.050989, 0.050401, 0.050741, 0.050994, 0.050158 | 0.050158 | 0.050798 | 0.051170 | 9.179e-08 |
| json_filter | 1600000 | talma-parent | 0.050502, 0.050572, 0.050943, 0.051529, 0.050820, 0.050823, 0.050679, 0.051106, 0.050854 | 0.050502 | 0.050823 | 0.051529 | 8.455e-08 |
| json_filter | 1600000 | c0 | 0.245090, 0.244462, 0.243388, 0.244345, 0.243659, 0.243809, 0.242238, 0.242928, 0.245750 | 0.242238 | 0.243809 | 0.245750 | 1.039e-06 |
| json_filter | 1600000 | c2 | 0.071454, 0.071751, 0.071305, 0.070096, 0.070108, 0.071740, 0.071209, 0.070530, 0.070073 | 0.070073 | 0.071209 | 0.071751 | 4.542e-07 |
| json_filter | 1600000 | clang | 0.044348, 0.045056, 0.044649, 0.044935, 0.044997, 0.045159, 0.044542, 0.045190, 0.047267 | 0.044348 | 0.044997 | 0.047267 | 6.468e-07 |
| json_filter | 1600000 | rust | 0.043167, 0.043363, 0.043737, 0.043349, 0.045354, 0.043368, 0.043850, 0.042468, 0.043580 | 0.042468 | 0.043368 | 0.045354 | 5.330e-07 |
| expr_interp | 500000 | talma | 0.005450, 0.005515, 0.005477, 0.006253, 0.005565, 0.005318, 0.005808, 0.005691, 0.005182 | 0.005182 | 0.005515 | 0.006253 | 8.623e-08 |
| expr_interp | 500000 | talma-parent | 0.006168, 0.005488, 0.005344, 0.005327, 0.005370, 0.005365, 0.005335, 0.005347, 0.005316 | 0.005316 | 0.005347 | 0.006168 | 6.653e-08 |
| expr_interp | 500000 | c0 | 0.011409, 0.011020, 0.011396, 0.012376, 0.012136, 0.011282, 0.011169, 0.011402, 0.010961 | 0.010961 | 0.011396 | 0.012376 | 2.072e-07 |
| expr_interp | 500000 | c2 | 0.006538, 0.006768, 0.006666, 0.007641, 0.006233, 0.006212, 0.006262, 0.006334, 0.006405 | 0.006212 | 0.006405 | 0.007641 | 1.795e-07 |
| expr_interp | 500000 | clang | 0.006069, 0.006694, 0.006334, 0.006465, 0.006186, 0.006289, 0.005936, 0.005929, 0.006271 | 0.005929 | 0.006271 | 0.006694 | 5.447e-08 |
| expr_interp | 500000 | rust | 0.006604, 0.006093, 0.006556, 0.006157, 0.006283, 0.006888, 0.006373, 0.006028, 0.006114 | 0.006028 | 0.006283 | 0.006888 | 7.375e-08 |
| expr_interp | 2000000 | talma | 0.020559, 0.020042, 0.019590, 0.022264, 0.020141, 0.020110, 0.020485, 0.019307, 0.022979 | 0.019307 | 0.020141 | 0.022979 | 1.322e-06 |
| expr_interp | 2000000 | talma-parent | 0.020716, 0.019650, 0.021141, 0.021264, 0.020834, 0.020209, 0.021216, 0.019355, 0.020402 | 0.019355 | 0.020716 | 0.021264 | 4.205e-07 |
| expr_interp | 2000000 | c0 | 0.042500, 0.042564, 0.041784, 0.042918, 0.041764, 0.043140, 0.041382, 0.042034, 0.041892 | 0.041382 | 0.042034 | 0.043140 | 3.081e-07 |
| expr_interp | 2000000 | c2 | 0.022343, 0.021878, 0.021886, 0.022621, 0.022478, 0.021805, 0.022488, 0.022072, 0.021108 | 0.021108 | 0.022072 | 0.022621 | 1.984e-07 |
| expr_interp | 2000000 | clang | 0.022814, 0.021643, 0.021490, 0.022393, 0.021462, 0.022378, 0.022799, 0.021417, 0.022525 | 0.021417 | 0.022378 | 0.022814 | 3.107e-07 |
| expr_interp | 2000000 | rust | 0.021703, 0.022682, 0.023050, 0.022093, 0.022043, 0.022414, 0.022037, 0.023699, 0.022372 | 0.021703 | 0.022372 | 0.023699 | 3.336e-07 |
| expr_interp | 8000000 | talma | 0.081621, 0.081313, 0.080075, 0.082062, 0.080604, 0.080245, 0.079848, 0.080784, 0.082100 | 0.079848 | 0.080784 | 0.082100 | 6.405e-07 |
| expr_interp | 8000000 | talma-parent | 0.081844, 0.080389, 0.082262, 0.080492, 0.081652, 0.082229, 0.080146, 0.079686, 0.082206 | 0.079686 | 0.081652 | 0.082262 | 9.310e-07 |
| expr_interp | 8000000 | c0 | 0.167021, 0.166507, 0.166422, 0.167303, 0.167965, 0.166956, 0.166992, 0.167230, 0.167343 | 0.166422 | 0.167021 | 0.167965 | 1.903e-07 |
| expr_interp | 8000000 | c2 | 0.088828, 0.092266, 0.089063, 0.091784, 0.092177, 0.091853, 0.089537, 0.091925, 0.090314 | 0.088828 | 0.091784 | 0.092266 | 1.788e-06 |
| expr_interp | 8000000 | clang | 0.091699, 0.090387, 0.091258, 0.091005, 0.091076, 0.090276, 0.091060, 0.092330, 0.089472 | 0.089472 | 0.091060 | 0.092330 | 6.163e-07 |
| expr_interp | 8000000 | rust | 0.091707, 0.090652, 0.091068, 0.090114, 0.091405, 0.091206, 0.091371, 0.090824, 0.091383 | 0.090114 | 0.091206 | 0.091707 | 2.081e-07 |
| sort_map | 200000 | talma | 0.008281, 0.008333, 0.009430, 0.008233, 0.008246, 0.008211, 0.008534, 0.009296, 0.009633 | 0.008211 | 0.008333 | 0.009633 | 3.065e-07 |
| sort_map | 200000 | talma-parent | 0.008315, 0.008445, 0.008300, 0.008000, 0.007973, 0.007988, 0.008336, 0.008286, 0.008236 | 0.007973 | 0.008286 | 0.008445 | 2.736e-08 |
| sort_map | 200000 | c0 | 0.020493, 0.021349, 0.020301, 0.020647, 0.020460, 0.020842, 0.020751, 0.020603, 0.020689 | 0.020301 | 0.020647 | 0.021349 | 7.921e-08 |
| sort_map | 200000 | c2 | 0.014165, 0.013744, 0.014112, 0.014268, 0.014140, 0.014052, 0.014012, 0.013464, 0.013471 | 0.013464 | 0.014052 | 0.014268 | 8.115e-08 |
| sort_map | 200000 | clang | 0.012658, 0.012429, 0.012593, 0.013040, 0.012587, 0.012443, 0.012521, 0.012588, 0.012570 | 0.012429 | 0.012587 | 0.013040 | 2.870e-08 |
| sort_map | 200000 | rust | 0.007555, 0.007284, 0.007845, 0.007610, 0.007288, 0.007185, 0.007178, 0.007341, 0.007923 | 0.007178 | 0.007341 | 0.007923 | 6.927e-08 |
| sort_map | 800000 | talma | 0.038129, 0.040714, 0.042181, 0.039133, 0.037728, 0.037993, 0.038557, 0.038476, 0.035087 | 0.035087 | 0.038476 | 0.042181 | 3.472e-06 |
| sort_map | 800000 | talma-parent | 0.037638, 0.038536, 0.038358, 0.038211, 0.036362, 0.037266, 0.037385, 0.038565, 0.039379 | 0.036362 | 0.038211 | 0.039379 | 7.113e-07 |
| sort_map | 800000 | c0 | 0.089411, 0.087217, 0.087417, 0.090633, 0.091639, 0.089436, 0.089757, 0.089446, 0.089806 | 0.087217 | 0.089446 | 0.091639 | 1.725e-06 |
| sort_map | 800000 | c2 | 0.057075, 0.057319, 0.057420, 0.057143, 0.057481, 0.056717, 0.056412, 0.057061, 0.057071 | 0.056412 | 0.057075 | 0.057481 | 1.018e-07 |
| sort_map | 800000 | clang | 0.053160, 0.053510, 0.053475, 0.053652, 0.053775, 0.053133, 0.054402, 0.053223, 0.053453 | 0.053133 | 0.053475 | 0.054402 | 1.370e-07 |
| sort_map | 800000 | rust | 0.032711, 0.032856, 0.032786, 0.033601, 0.031208, 0.031385, 0.032652, 0.032178, 0.034275 | 0.031208 | 0.032711 | 0.034275 | 8.342e-07 |
| sort_map | 3200000 | talma | 0.193181, 0.222871, 0.200732, 0.189589, 0.241846, 0.204434, 0.197353, 0.197775, 0.183574 | 0.183574 | 0.197775 | 0.241846 | 2.913e-04 |
| sort_map | 3200000 | talma-parent | 0.216475, 0.252518, 0.204126, 0.195633, 0.235041, 0.203779, 0.197667, 0.188041, 0.198191 | 0.188041 | 0.203779 | 0.252518 | 3.922e-04 |
| sort_map | 3200000 | c0 | 0.472932, 0.422738, 0.511986, 0.441826, 0.449322, 0.427473, 0.426649, 0.412378, 0.411640 | 0.411640 | 0.427473 | 0.511986 | 9.473e-04 |
| sort_map | 3200000 | c2 | 0.262704, 0.258015, 0.258159, 0.262992, 0.253597, 0.252349, 0.257627, 0.283824, 0.292846 | 0.252349 | 0.258159 | 0.292846 | 1.753e-04 |
| sort_map | 3200000 | clang | 0.267200, 0.260047, 0.258962, 0.275188, 0.261313, 0.253760, 0.256956, 0.251867, 0.258373 | 0.251867 | 0.258962 | 0.275188 | 4.454e-05 |
| sort_map | 3200000 | rust | 0.198801, 0.182595, 0.192368, 0.186308, 0.179666, 0.180364, 0.181970, 0.177861, 0.176420 | 0.176420 | 0.181970 | 0.198801 | 4.752e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.006941 | 0.006941 | 0.000000 | +0.00% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025177 | 0.025095 | -0.000082 | -0.33% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.097317 | 0.097458 | 0.000141 | +0.14% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001267 | 0.001281 | 0.000014 | +1.10% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003254 | 0.003286 | 0.000032 | +0.98% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010712 | 0.013243 | 0.002531 | +23.63% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003906 | 0.003927 | 0.000021 | +0.54% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013237 | 0.013338 | 0.000101 | +0.76% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.050823 | 0.050798 | -0.000025 | -0.05% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005347 | 0.005515 | 0.000168 | +3.14% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020716 | 0.020141 | -0.000575 | -2.78% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081652 | 0.080784 | -0.000868 | -1.06% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008286 | 0.008333 | 0.000047 | +0.57% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038211 | 0.038476 | 0.000265 | +0.69% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.203779 | 0.197775 | -0.006004 | -2.95% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.62x; 64000000->256000000: 3.88x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.57x; 4096->16384: 4.03x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.40x; 400000->1600000: 3.81x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.65x; 2000000->8000000: 4.01x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.62x; 800000->3200000: 5.14x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251504 | 251440 | 251764 | 251760 | 251520 | 252348 |
| dir_walk | 16384 | 21684 | 21684 | 21684 | 21684 | 21684 | 21688 |
| json_filter | 1600000 | 107292 | 107296 | 107556 | 107796 | 107552 | 108144 |
| expr_interp | 8000000 | 501440 | 501504 | 501764 | 502000 | 501764 | 501988 |
| sort_map | 3200000 | 26512 | 26504 | 26756 | 27000 | 27056 | 27364 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 50944 | 50936 | -8 |
| dir_walk | 321920 | 321912 | -8 | 78440 | 78448 | 8 |
| json_filter | 28712 | 28704 | -8 | 51120 | 51112 | -8 |
| expr_interp | 23576 | 23568 | -8 | 46584 | 46576 | -8 |
| sort_map | 23592 | 23584 | -8 | 46856 | 46848 | -8 |

## Safe peers

Separate production safe-peer profile for the same five workloads and deterministic inputs: safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic Rust using `Vec`, slices, iterators, and standard collections with `#![forbid(unsafe_code)]`. C peers are unchanged and shared with the raw profile. The raw profile remains the compiler diagnostic; the safe profile is the product target.

## Safe peer conditions

| item | value |
|---|---|
| collections root | `collections/lib` |
| collections tree sha256 | `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99` |
| safe Talma include roots | `-I stdlib/lib -I collections/lib` |
| safe Rust flags | `-O` |
| safe output equality | raw stdout of talma-safe, rust-safe, talma, talma-parent, c0, c2, clang, and rust compared with `cmp` before timing (eight-way byte-equal) |
| profile contract | raw profile = raw unchecked kernels (gcc -O2, clang -O2, raw Rust rustc -O, raw Talma) is the compiler diagnostic; safe profile = safe idiomatic Talma and safe idiomatic Rust with C peers unchanged is the product target; safety tax = safe/raw median ratios |

## Safe source identity

| workload | language | source | sha256 |
|---|---|---|---|
| literal_search | talma-safe | `benchmarks/workloads/literal_search/safe/literal_search.talma` | `4011f9845b6da3b494411f51263664de5d7751898bf8345771a13411e4c6ed5d` |
| literal_search | rust-safe | `benchmarks/workloads/literal_search/safe/literal_search.rs` | `4f6b33c3bf07dae8dc458113ab1bbfc267e2168f907ac992a08c9caea593924c` |
| literal_search | c-shared | `benchmarks/workloads/literal_search/literal_search.c` | `084c5c316bdf15ef3f0b84298be1b3ec91d2cb55b552a1ee2d1506ebf2ca2de9` |
| dir_walk | talma-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.talma` | `421f74374c085144591210479738c19565ac419326cf540b3d770733e6401374` |
| dir_walk | rust-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.rs` | `75bdabafc865fdb7e65a7097629cdbac68b2f87a824edb05b36ac6f0969b7db6` |
| dir_walk | c-shared | `benchmarks/workloads/dir_walk/dir_walk.c` | `ed74f71ee4537ed5aeb66c057c260832f2e708b0ab2b7ee535c658d957e2c8f2` |
| json_filter | talma-safe | `benchmarks/workloads/json_filter/safe/json_filter.talma` | `5babfdfdb62276fe8b9c18a66ef3db635c1d27f010086747f032a57b5a512dc5` |
| json_filter | rust-safe | `benchmarks/workloads/json_filter/safe/json_filter.rs` | `5d7532dfb88edd2e39e3ebdf30565bfb5d6ba989ed02cea2b1319337adc16d8d` |
| json_filter | c-shared | `benchmarks/workloads/json_filter/json_filter.c` | `eb935560503fe948a259214abd2e327c408fa60fdac69efcf13799f2fdcbaa07` |
| expr_interp | talma-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.talma` | `0806f85527eb5e8380373f843e5066325b6a121bd34c67c03a674aab6e695eb8` |
| expr_interp | rust-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.rs` | `2b6749a50821309abeaa55d619d75e84ee7f5ee14da6f6afd2c7c5baa8cdb187` |
| expr_interp | c-shared | `benchmarks/workloads/expr_interp/expr_interp.c` | `14708439d23245dec00b1bae7433e8787000775cc38757edf3441c76d9500669` |
| sort_map | talma-safe | `benchmarks/workloads/sort_map/safe/sort_map.talma` | `d1b4fb62d257921dc475a0b662aff18c4ada6cb7f98eac08913ba708d13734f9` |
| sort_map | rust-safe | `benchmarks/workloads/sort_map/safe/sort_map.rs` | `f0642c9ada6a25eb3ccbfd01081f9c87404451b2b633e256d393e1d3804bccff` |
| sort_map | c-shared | `benchmarks/workloads/sort_map/sort_map.c` | `8bb010d47dae978ea1b6a2733141045b084c1895afe7b8c586e38c9ded83a442` |

The parent tree contains all ten safe Talma and safe Rust sources, and none of those sources changed in this tier. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.144580 | 0.084895 | 0.091883 | 0.068034 | 1.57x | 2.13x | 1.70x | 1.48x | 1.22x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.012271 | 0.011627 | 0.009908 | 0.010984 | 1.24x | 1.12x | 1.06x | 0.93x | 0.94x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.126541 | 0.053895 | 0.071209 | 0.044997 | 1.78x | 2.81x | 2.35x | 2.49x | 1.24x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.120552 | 0.098490 | 0.091784 | 0.091060 | 1.31x | 1.32x | 1.22x | 1.49x | 1.08x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.365994 | 0.283633 | 0.258159 | 0.258962 | 1.42x | 1.41x | 1.29x | 1.85x | 1.56x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.010029 | 0.010807 | 0.012101 | 5.066e-07 | 0.006025 | 0.006322 | 0.007291 | 1.615e-07 | 1.59x | 2.15x | 1.71x | 1.56x | 1.13x |
| 64000000 | 0.034799 | 0.037769 | 0.040842 | 3.670e-06 | 0.021392 | 0.022996 | 0.026416 | 1.944e-06 | 1.57x | 2.13x | 1.64x | 1.51x | 1.29x |
| 256000000 | 0.140128 | 0.144580 | 0.162019 | 5.349e-05 | 0.082472 | 0.084895 | 0.090448 | 6.072e-06 | 1.57x | 2.13x | 1.70x | 1.48x | 1.22x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001623 | 0.001646 | 0.001974 | 1.552e-08 | 0.001560 | 0.001807 | 0.001879 | 1.009e-08 | 1.04x | 1.02x | 0.91x | 1.28x | 1.00x |
| 4096 | 0.002995 | 0.003152 | 0.004088 | 1.424e-07 | 0.003249 | 0.003347 | 0.004287 | 1.192e-07 | 0.99x | 0.97x | 0.94x | 0.96x | 0.95x |
| 16384 | 0.010260 | 0.012271 | 0.014491 | 2.752e-06 | 0.011243 | 0.011627 | 0.014287 | 1.460e-06 | 1.24x | 1.12x | 1.06x | 0.93x | 0.94x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.008251 | 0.008607 | 0.008685 | 1.774e-08 | 0.004136 | 0.004175 | 0.004572 | 2.303e-08 | 1.66x | 2.44x | 2.06x | 2.19x | 1.18x |
| 400000 | 0.031522 | 0.032252 | 0.032466 | 1.179e-07 | 0.013855 | 0.014278 | 0.014879 | 1.011e-07 | 1.79x | 2.72x | 2.26x | 2.42x | 1.25x |
| 1600000 | 0.125792 | 0.126541 | 0.127874 | 3.614e-07 | 0.053464 | 0.053895 | 0.054121 | 4.885e-08 | 1.78x | 2.81x | 2.35x | 2.49x | 1.24x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.007775 | 0.008091 | 0.008918 | 1.622e-07 | 0.006530 | 0.006820 | 0.007803 | 1.441e-07 | 1.26x | 1.29x | 1.19x | 1.47x | 1.09x |
| 2000000 | 0.029043 | 0.030182 | 0.031875 | 7.161e-07 | 0.023634 | 0.024480 | 0.025337 | 2.696e-07 | 1.37x | 1.35x | 1.23x | 1.50x | 1.09x |
| 8000000 | 0.118194 | 0.120552 | 0.121470 | 8.750e-07 | 0.096906 | 0.098490 | 0.099089 | 6.445e-07 | 1.31x | 1.32x | 1.22x | 1.49x | 1.08x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.010949 | 0.011095 | 0.012084 | 1.830e-07 | 0.013330 | 0.013886 | 0.014300 | 9.849e-08 | 0.79x | 0.88x | 0.80x | 1.33x | 1.89x |
| 800000 | 0.054637 | 0.056746 | 0.059057 | 1.778e-06 | 0.056425 | 0.057103 | 0.059019 | 9.588e-07 | 0.99x | 1.06x | 0.99x | 1.47x | 1.75x |
| 3200000 | 0.358059 | 0.365994 | 0.386973 | 8.174e-05 | 0.276586 | 0.283633 | 0.309939 | 1.431e-04 | 1.42x | 1.41x | 1.29x | 1.85x | 1.56x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.011344, 0.012101, 0.011544, 0.010661, 0.010168, 0.010029, 0.012039, 0.010710, 0.010807 | 0.010029 | 0.010807 | 0.012101 | 5.066e-07 |
| literal_search | 16000000 | rust-safe | 0.006025, 0.006730, 0.006322, 0.006898, 0.007291, 0.006222, 0.006073, 0.006691, 0.006249 | 0.006025 | 0.006322 | 0.007291 | 1.615e-07 |
| literal_search | 64000000 | talma-safe | 0.034799, 0.040842, 0.040764, 0.037769, 0.039572, 0.037769, 0.036977, 0.037943, 0.036136 | 0.034799 | 0.037769 | 0.040842 | 3.670e-06 |
| literal_search | 64000000 | rust-safe | 0.023402, 0.021392, 0.022481, 0.022928, 0.026416, 0.024266, 0.022996, 0.023903, 0.021909 | 0.021392 | 0.022996 | 0.026416 | 1.944e-06 |
| literal_search | 256000000 | talma-safe | 0.158809, 0.162019, 0.143151, 0.144440, 0.140128, 0.143339, 0.144580, 0.148126, 0.154482 | 0.140128 | 0.144580 | 0.162019 | 5.349e-05 |
| literal_search | 256000000 | rust-safe | 0.086102, 0.082472, 0.088300, 0.084695, 0.090448, 0.088883, 0.084895, 0.084410, 0.084164 | 0.082472 | 0.084895 | 0.090448 | 6.072e-06 |
| dir_walk | 1024 | talma-safe | 0.001658, 0.001641, 0.001974, 0.001878, 0.001812, 0.001646, 0.001623, 0.001629, 0.001628 | 0.001623 | 0.001646 | 0.001974 | 1.552e-08 |
| dir_walk | 1024 | rust-safe | 0.001819, 0.001879, 0.001804, 0.001807, 0.001852, 0.001654, 0.001711, 0.001560, 0.001849 | 0.001560 | 0.001807 | 0.001879 | 1.009e-08 |
| dir_walk | 4096 | talma-safe | 0.003152, 0.004088, 0.003253, 0.003033, 0.003196, 0.002995, 0.003034, 0.003854, 0.003010 | 0.002995 | 0.003152 | 0.004088 | 1.424e-07 |
| dir_walk | 4096 | rust-safe | 0.003294, 0.003948, 0.003347, 0.003249, 0.003394, 0.004287, 0.003287, 0.003425, 0.003252 | 0.003249 | 0.003347 | 0.004287 | 1.192e-07 |
| dir_walk | 16384 | talma-safe | 0.014299, 0.010260, 0.012271, 0.010439, 0.010302, 0.014211, 0.014491, 0.011445, 0.012393 | 0.010260 | 0.012271 | 0.014491 | 2.752e-06 |
| dir_walk | 16384 | rust-safe | 0.011627, 0.014287, 0.011385, 0.013416, 0.011777, 0.014136, 0.011405, 0.011254, 0.011243 | 0.011243 | 0.011627 | 0.014287 | 1.460e-06 |
| json_filter | 100000 | talma-safe | 0.008419, 0.008607, 0.008634, 0.008500, 0.008685, 0.008251, 0.008431, 0.008628, 0.008622 | 0.008251 | 0.008607 | 0.008685 | 1.774e-08 |
| json_filter | 100000 | rust-safe | 0.004164, 0.004175, 0.004463, 0.004372, 0.004214, 0.004158, 0.004136, 0.004149, 0.004572 | 0.004136 | 0.004175 | 0.004572 | 2.303e-08 |
| json_filter | 400000 | talma-safe | 0.031687, 0.032256, 0.032331, 0.032252, 0.032466, 0.032276, 0.031847, 0.031522, 0.031571 | 0.031522 | 0.032252 | 0.032466 | 1.179e-07 |
| json_filter | 400000 | rust-safe | 0.014373, 0.014386, 0.013961, 0.014119, 0.014194, 0.014879, 0.013855, 0.014753, 0.014278 | 0.013855 | 0.014278 | 0.014879 | 1.011e-07 |
| json_filter | 1600000 | talma-safe | 0.126392, 0.126610, 0.127299, 0.125792, 0.127874, 0.126148, 0.126541, 0.126114, 0.126627 | 0.125792 | 0.126541 | 0.127874 | 3.614e-07 |
| json_filter | 1600000 | rust-safe | 0.053626, 0.054066, 0.054067, 0.054007, 0.054121, 0.053464, 0.053878, 0.053633, 0.053895 | 0.053464 | 0.053895 | 0.054121 | 4.885e-08 |
| expr_interp | 500000 | talma-safe | 0.008091, 0.008072, 0.008880, 0.007820, 0.007775, 0.008918, 0.007937, 0.008471, 0.008298 | 0.007775 | 0.008091 | 0.008918 | 1.622e-07 |
| expr_interp | 500000 | rust-safe | 0.006761, 0.006530, 0.006544, 0.007803, 0.006820, 0.007061, 0.007075, 0.006578, 0.007086 | 0.006530 | 0.006820 | 0.007803 | 1.441e-07 |
| expr_interp | 2000000 | talma-safe | 0.030038, 0.030304, 0.029258, 0.030719, 0.031875, 0.030182, 0.029211, 0.030605, 0.029043 | 0.029043 | 0.030182 | 0.031875 | 7.161e-07 |
| expr_interp | 2000000 | rust-safe | 0.023814, 0.024698, 0.024096, 0.024930, 0.024102, 0.024652, 0.024480, 0.025337, 0.023634 | 0.023634 | 0.024480 | 0.025337 | 2.696e-07 |
| expr_interp | 8000000 | talma-safe | 0.121029, 0.120370, 0.120552, 0.121470, 0.120799, 0.120830, 0.118194, 0.119372, 0.120017 | 0.118194 | 0.120552 | 0.121470 | 8.750e-07 |
| expr_interp | 8000000 | rust-safe | 0.097577, 0.098751, 0.098490, 0.099089, 0.097099, 0.098842, 0.097187, 0.098527, 0.096906 | 0.096906 | 0.098490 | 0.099089 | 6.445e-07 |
| sort_map | 200000 | talma-safe | 0.010949, 0.011095, 0.011061, 0.011625, 0.011189, 0.011092, 0.011004, 0.012065, 0.012084 | 0.010949 | 0.011095 | 0.012084 | 1.830e-07 |
| sort_map | 200000 | rust-safe | 0.014022, 0.013521, 0.013886, 0.013690, 0.013821, 0.014300, 0.014199, 0.013330, 0.014223 | 0.013330 | 0.013886 | 0.014300 | 9.849e-08 |
| sort_map | 800000 | talma-safe | 0.057647, 0.059057, 0.055639, 0.056535, 0.054637, 0.056746, 0.054697, 0.057191, 0.056933 | 0.054637 | 0.056746 | 0.059057 | 1.778e-06 |
| sort_map | 800000 | rust-safe | 0.056668, 0.058214, 0.057183, 0.056804, 0.058980, 0.057103, 0.059019, 0.056425, 0.056462 | 0.056425 | 0.057103 | 0.059019 | 9.588e-07 |
| sort_map | 3200000 | talma-safe | 0.365122, 0.367769, 0.386973, 0.365994, 0.379062, 0.358059, 0.359493, 0.367181, 0.359638 | 0.358059 | 0.365994 | 0.386973 | 8.174e-05 |
| sort_map | 3200000 | rust-safe | 0.281071, 0.283633, 0.277887, 0.276586, 0.289825, 0.283256, 0.296004, 0.309035, 0.309939 | 0.276586 | 0.283633 | 0.309939 | 1.431e-04 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267768 | 252292 | 251764 | 251760 | 251520 | 251504 | 252348 |
| dir_walk | 16384 | 21688 | 21692 | 21684 | 21684 | 21684 | 21684 | 21688 |
| json_filter | 1600000 | 107288 | 108100 | 107556 | 107796 | 107552 | 107292 | 108144 |
| expr_interp | 8000000 | 501448 | 502324 | 501764 | 502000 | 501764 | 501440 | 501988 |
| sort_map | 3200000 | 26444 | 27304 | 26756 | 27000 | 27056 | 26512 | 27364 |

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
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.097458 | 0.091883 | 0.068034 | 0.069402 (raw Rust) | 1.06x | 1.43x | 1.40x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.013243 | 0.009908 | 0.010984 | 0.012352 (raw Rust) | 1.34x | 1.21x | 1.07x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.050798 | 0.071209 | 0.044997 | 0.043368 (raw Rust) | 0.71x | 1.13x | 1.17x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.080784 | 0.091784 | 0.091060 | 0.091206 (raw Rust) | 0.88x | 0.89x | 0.89x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.197775 | 0.258159 | 0.258962 | 0.181970 (raw Rust) | 0.77x | 0.76x | 1.09x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.144580 | 0.091883 | 0.068034 | 0.084895 (safe Rust) | 1.57x | 2.13x | 1.70x | Safe Talma/raw Talma 1.48x; Safe Rust/raw Rust 1.22x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.012271 | 0.009908 | 0.010984 | 0.011627 (safe Rust) | 1.24x | 1.12x | 1.06x | Safe Talma/raw Talma 0.93x; Safe Rust/raw Rust 0.94x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.126541 | 0.071209 | 0.044997 | 0.053895 (safe Rust) | 1.78x | 2.81x | 2.35x | Safe Talma/raw Talma 2.49x; Safe Rust/raw Rust 1.24x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.120552 | 0.091784 | 0.091060 | 0.098490 (safe Rust) | 1.31x | 1.32x | 1.22x | Safe Talma/raw Talma 1.49x; Safe Rust/raw Rust 1.08x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.365994 | 0.258159 | 0.258962 | 0.283633 (safe Rust) | 1.42x | 1.41x | 1.29x | Safe Talma/raw Talma 1.85x; Safe Rust/raw Rust 1.56x |

## waist-checked-inline tier record

Tier `waist-checked-inline` is a compiler tier on parent `tier/ir-bounds-inline` at commit `8651c4cd7f15610eda2516b4fd91bec6f57b816b`. It extends the typed core-IR checked call-graph pass in `current/lib/cmp/bounds.talma` to structurally checked call graphs without the `irbCompilerMinExpandedNodes = 64` minimum expanded-size exclusion, keeps the deterministic cost model bounds (`MAX_CALLEE_NODES = 256`, `MAX_CALLEE_REPLICATION_NODES = 2048`, `MAX_TOTAL_SITES = 256`, `MAX_TOTAL_NODES = 8192`, `MAX_FUNCTION_NODES = 4096`, `MAX_PROGRESS_ROUNDS = 32`), adds guard lifting/fact propagation and TLet reassociation so small checked accessors such as `arrGet`, `arrPut`, `bufByte`, and `bufPutByte` inline with evaluation order, store/load order, trap/exit 136, and out-of-line definitions preserved, and fixes nested TLet binder shadowing in `irbFactsAfterTerm` so facts about an inner shadowed binder cannot remove an outer parameter guard (positive fixture `facts_shadow` exits 136 on parent and child; mutant reverting the shadow filter prints `bad` with exit 0). Guard-top callees are rewritten only at a direct TLet value in a tail-emitted position so their guard lifts to a terminating tail branch; other checked callees are rewritten at ordinary `TCall` sites. Simple pure arguments are alpha-substituted recursively; complex arguments remain once-evaluated fresh `TLet` bindings. The pass remains structurally a no-op on programs with no top-level guard `TIf` whose branch is a literal-136 noreturn extern call, so compiler source and all raw workload CLIF stay neutral. Cost-model rejected checked defns emit the structural `;@noinline` directive through `current/lib/cmp/emit.talma` and are skipped by `assembler/src/main.rs`/`inline_pass.rs`, preventing the assembler from overriding the compiler cost model. `clif_A == clif_B == clif_C == current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`). Seven engine rows all within the +0.10% allowance (`delta * 1000 <= parent`) with equal parent/child output hashes and controlled-input output equal to the child seed (max +0.0457%, modules K=10; controlled-input +226,725 Ir / +0.0057%). Compiler cost fields: `.text` 473,639 -> 483,263 bytes (+9,624, +2.03%), own-source source 1,037,934 -> 1,056,331 bytes, own-source CLIF 2,213,833 -> 2,257,284 bytes, own-source self-compile median wall 0.259858 -> 0.261491 s, peak RSS 182,832 -> 185,840 KiB, interposer child malloc/free/live/requested 4,086,956/45,438/4,041,518/147,209,824. Ten-row preflight two-run identical with byte-equal outputs: raw rows delta 0; safe `literal_search` -15,625 Ir (-0.0045%), `dir_walk` -2,087 Ir (-0.1427%), `json_filter` 0, `expr_interp` -12,499,994 Ir (-4.7231%, F091 closed), `sort_map` 0. Five-workload raw/safe output parity passes at all three sizes before timing. Quiet-host parent-mode workload session passed (machine quiet at start, loadavg 1.43 1.14 1.07, CPU 5344.962 MHz) with one warm-up and N=9; Binary sizes raw deltas all -8 bytes, safe deltas -8, +8, -8, -8, -8 bytes for `literal_search`, `dir_walk`, `json_filter`, `expr_interp`, `sort_map`. Pass-specific suite records 21 positive and 8 fire-on-fault arms (previous 18/6 preserved plus `facts_shadow`, cost-rejected output/boundary positives, and facts-shadow/no-inline-marker fault arms): small-accessor positive loop, exit-136 trap, guard-page canary, and store-before-trap ordering; nested shadowed-binder guard preservation; cost-rejected checked callee marker/assembler/relocation boundary; fire-on-fault arms for restoring a 64-node exclusion (probeSlot calls=1), swapping lifted guard success/trap arms (rc=136 on in-bounds positive), reverting nested fact shadow filtering (`bad` rc0), and removing the no-inline marker (`aliasSlot_relocs=0`), with all behavioral mutants compiling, assembling, linking, and running. F090 remains open with owner `compiler/emission or waist-inliner follow-up`, trigger `next emit/core-IR tier`, closure criterion `emit uses a typed i64 placeholder or trap-terminated branch shape so a checked trap-bearing callee can inline into a narrow-first-parameter caller and assemble, run with matching output, and pass positive and fire-on-fault arms`, and falsifier unchanged; F091 target callers `execGo`, `genGo`, `scanGo`, and `jRec` have long/ptr/data first parameters and are not skipped by `irbCallerFirstParamOk`, and this tier's safe `expr_interp` reduction is obtained without inlining into a narrow-first-parameter caller. Follow-on `waist-general-inline` is not implemented; moving general CLIF inlining into the compiler pass and removing the assembler inliner and `MAX_CALLEE_INSTRUCTIONS = 64` requires a separate bootstrap/self-hosting decision because a general inliner changes compiler-source CLIF. No timing threshold or CI timing assertion is added.

## Workload Callgrind preflight

Tier `waist-checked-inline` preflight at the smallest workload sizes with parent `tier/ir-bounds-inline` at commit `8651c4cd7f15610eda2516b4fd91bec6f57b816b`. Parent materialized at `/tmp/talma-waist-checked-parent` from `git archive tier/ir-bounds-inline current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-waist-checked-parent`; both sides use `assembler/target/release/talma_assembler` (7,364,064 bytes at the original record; assembler source changed in this correction, recorded in `## Assembler boundary and provenance`). Parent compiler was built from `/tmp/talma-waist-checked-parent/current/frozen.clif` (2,213,833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`) to `/tmp/talma-waist-checked-preflight/compiler-parent` (626,992 bytes, sha256 `fbf1295025953bb0c9be98ec58ed60cee58b3ace3bc61ffedcf4d4e8017df6b4`); child compiler was built from `current/frozen.clif` (2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) to `/tmp/talma-waist-checked-preflight/compiler-child` (640,904 bytes, sha256 `d78ae7e139a7ad5597c7dab468defc2c0859c04eb97fa56dd81e150afe8ea7ac`). Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-waist-checked-parent/stdlib/lib`, `/tmp/talma-waist-checked-parent/collections/lib`, and `/tmp/talma-waist-checked-parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/talma-waist-checked-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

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
