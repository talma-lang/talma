# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (2287169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`). Self-compile median wall time 0.262418 s (min 0.257609 s, max 0.266243 s, population variance 8.686e-06), peak RSS 187072 KiB, interposer malloc/free/live/requested bytes 4140518/45731/4094787/148905288. Scaling medians: single-file single M=250=0.005051 s, single M=500=0.009222 s, single M=1000=0.018512 s; modules modules K=10 per=25=0.004840 s, modules K=20 per=25=0.009009 s, modules K=40 per=25=0.018277 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.262418 |
| self-compile peak RSS (KiB) | 187072 |
| self-compile malloc count | 4140518 |
| self-compile free count | 45731 |
| self-compile live count | 4094787 |
| self-compile requested bytes | 148905288 |
| single M=250 median (s) | 0.005051 |
| single M=500 median (s) | 0.009222 |
| single M=1000 median (s) | 0.018512 |
| modules K=10 per=25 median (s) | 0.004840 |
| modules K=20 per=25 median (s) | 0.009009 |
| modules K=40 per=25 median (s) | 0.018277 |
| seed | `current/frozen.clif` (2287169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`) |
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
| seed size | 2287169 bytes |
| seed sha256 | `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` |
| source path | `current/src/compiler.talma` |
| source sha256 | `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.09 0.43 0.99 1/1980 363 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000927 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-wcr-parent/current/frozen.clif` |
| parent source | /tmp/talma-wcr-parent/current/src/compiler.talma |
| parent lib | /tmp/talma-wcr-parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-e37bs0dh/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 4073402250 | 4073832891 | 430641 | +0.0106% | `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` | `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` |
| single M=250 | 69136097 | 69137267 | 1170 | +0.0017% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 142951773 | 142952943 | 1170 | +0.0008% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 303710974 | 303712144 | 1170 | +0.0004% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 62023503 | 62024673 | 1170 | +0.0019% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 130929154 | 130930324 | 1170 | +0.0009% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 278953907 | 278955077 | 1170 | +0.0004% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.257609 | 0.262418 | 0.266243 | 8.686e-06 | 2287169 | `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 187072 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=4140518 free=45731 live=4094787 requested_bytes=148905288`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 187072 |
| malloc count | 4140518 |
| free count | 45731 |
| live count | 4094787 |
| requested bytes | 148905288 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004965 | 0.005051 | 0.005436 | 2.782e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008937 | 0.009222 | 0.009616 | 5.275e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.83x |
| single M=1000 | 1000 | 0.018136 | 0.018512 | 0.019270 | 9.508e-08 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.01x |

Step median ratios: single M=250->single M=500: 1.83x; single M=500->single M=1000: 2.01x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004747 | 0.004840 | 0.005214 | 2.574e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008589 | 0.009009 | 0.009234 | 4.706e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.86x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017613 | 0.018277 | 0.019009 | 1.720e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.03x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.86x; modules K=20 per=25->modules K=40 per=25: 2.03x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 2287169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-wcr-parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000984, 0.000986, 0.000965, 0.000956, 0.000937, 0.000939, 0.000940, 0.000927, 0.000939 | 0.000927 | 0.000940 | 0.000986 | 4.105e-10 |
| self-compile | child | 0.266127, 0.266243, 0.263274, 0.263699, 0.262418, 0.257651, 0.261961, 0.261131, 0.257609 | 0.257609 | 0.262418 | 0.266243 | 8.686e-06 |
| self-compile | parent | 0.254800, 0.258788, 0.255307, 0.263207, 0.259421, 0.260860, 0.257560, 0.253306, 0.256332 | 0.253306 | 0.257560 | 0.263207 | 8.865e-06 |
| controlled-input self-compile | child | 0.266127, 0.266243, 0.263274, 0.263699, 0.262418, 0.257651, 0.261961, 0.261131, 0.257609 | 0.257609 | 0.262418 | 0.266243 | 8.686e-06 |
| controlled-input self-compile | parent | 0.271635, 0.258153, 0.256215, 0.259230, 0.260983, 0.256462, 0.259425, 0.260825, 0.256758 | 0.256215 | 0.259230 | 0.271635 | 1.986e-05 |
| single M=250 | child | 0.005094, 0.005023, 0.005051, 0.004965, 0.004966, 0.005042, 0.005406, 0.005436, 0.005110 | 0.004965 | 0.005051 | 0.005436 | 2.782e-08 |
| single M=250 | parent | 0.004960, 0.005363, 0.005225, 0.005185, 0.004913, 0.004951, 0.004931, 0.005135, 0.005275 | 0.004913 | 0.005135 | 0.005363 | 2.545e-08 |
| single M=500 | child | 0.009435, 0.009513, 0.009307, 0.008961, 0.009167, 0.009616, 0.008937, 0.009037, 0.009222 | 0.008937 | 0.009222 | 0.009616 | 5.275e-08 |
| single M=500 | parent | 0.009228, 0.009197, 0.009042, 0.009593, 0.009328, 0.009529, 0.009194, 0.008962, 0.009086 | 0.008962 | 0.009197 | 0.009593 | 4.002e-08 |
| single M=1000 | child | 0.018688, 0.019270, 0.018781, 0.018136, 0.018520, 0.018389, 0.018345, 0.018512, 0.018395 | 0.018136 | 0.018512 | 0.019270 | 9.508e-08 |
| single M=1000 | parent | 0.018768, 0.018568, 0.018553, 0.018338, 0.018454, 0.018623, 0.018304, 0.017974, 0.018265 | 0.017974 | 0.018454 | 0.018768 | 4.952e-08 |
| modules K=10 per=25 | child | 0.004779, 0.004768, 0.005081, 0.004747, 0.005214, 0.005081, 0.004801, 0.004898, 0.004840 | 0.004747 | 0.004840 | 0.005214 | 2.574e-08 |
| modules K=10 per=25 | parent | 0.004703, 0.004795, 0.004773, 0.004769, 0.004795, 0.005137, 0.004816, 0.004793, 0.004805 | 0.004703 | 0.004795 | 0.005137 | 1.347e-08 |
| modules K=20 per=25 | child | 0.009065, 0.009009, 0.009203, 0.009234, 0.008740, 0.008589, 0.008964, 0.008780, 0.009205 | 0.008589 | 0.009009 | 0.009234 | 4.706e-08 |
| modules K=20 per=25 | parent | 0.009265, 0.008728, 0.009383, 0.009543, 0.008687, 0.009249, 0.008918, 0.008731, 0.008707 | 0.008687 | 0.008918 | 0.009543 | 1.006e-07 |
| modules K=40 per=25 | child | 0.017714, 0.019009, 0.018239, 0.018277, 0.018128, 0.018687, 0.018456, 0.017613, 0.018453 | 0.017613 | 0.018277 | 0.019009 | 1.720e-07 |
| modules K=40 per=25 | parent | 0.018305, 0.018809, 0.017815, 0.017772, 0.017662, 0.017793, 0.018969, 0.018204, 0.018806 | 0.017662 | 0.018204 | 0.018969 | 2.350e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-wcr-parent/current/frozen.clif` (2257284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`), parent source `/tmp/talma-wcr-parent/current/src/compiler.talma`, parent lib `/tmp/talma-wcr-parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.257560 | 0.262418 | 0.004858 | +1.89% |
| controlled-input self-compile median wall time (s) | 0.259230 | 0.262418 | 0.003188 | +1.23% |
| self-compile peak RSS (KiB) | 184500 | 187072 | 2572 | +1.39% |
| own-source compiler source bytes | 1056331 | 1069374 | 13043 | +1.23% |
| own-source CLIF bytes | 2257284 | 2287169 | 29885 | +1.32% |
| compiler .text bytes | 483263 | 490575 | 7312 | +1.51% |
| self-compile malloc | 4086954 | 4140518 | 53564 | +1.31% |
| self-compile free | 45436 | 45731 | 295 | +0.65% |
| self-compile live | 4041518 | 4094787 | 53269 | +1.32% |
| self-compile requested_bytes | 147209568 | 148905288 | 1695720 | +1.15% |
| single M=250 median (s) | 0.005135 | 0.005051 | -0.000084 | -1.64% |
| single M=500 median (s) | 0.009197 | 0.009222 | 0.000025 | +0.27% |
| single M=1000 median (s) | 0.018454 | 0.018512 | 0.000058 | +0.31% |
| modules K=10 per=25 median (s) | 0.004795 | 0.004840 | 0.000045 | +0.94% |
| modules K=20 per=25 median (s) | 0.008918 | 0.009009 | 0.000091 | +1.02% |
| modules K=40 per=25 median (s) | 0.018204 | 0.018277 | 0.000073 | +0.40% |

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
| literal_search | 256000000 (buffer bytes) | 0.098745 | 0.230753 | 0.094430 | 0.067595 | 0.071019 | 0.43x | 1.05x | 1.46x | 1.39x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.013086 | 0.011621 | 0.009987 | 0.009781 | 0.011727 | 1.13x | 1.31x | 1.34x | 1.12x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.052248 | 0.246051 | 0.072060 | 0.046174 | 0.044538 | 0.21x | 0.73x | 1.13x | 1.17x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.091781 | 0.172611 | 0.095885 | 0.096090 | 0.096201 | 0.53x | 0.96x | 0.96x | 0.95x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.180259 | 0.396522 | 0.259253 | 0.248444 | 0.180510 | 0.45x | 0.70x | 0.73x | 1.00x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (2287169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`) |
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
| host loadavg | 1.33 1.88 1.41 2/2137 1595 |
| cpu frequency | 5429.548 MHz |
| instrument floor | 0.000610 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-wcr-parent/current/frozen.clif` (2257284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-wcr-parent/stdlib/lib` |
| parent stdlib tree sha256 | `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27` |
| parent collections root | `/tmp/talma-wcr-parent/collections/lib` |
| parent collections tree sha256 | `23b283c1629e6817ab9926213c7d379448e4b51da262c9a86efe2691a3c47df3` |
| parent workload root | `/tmp/talma-wcr-parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-wcr-parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-wcr-parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-wcr-parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-wcr-parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-wcr-parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.007230 | 0.007599 | 0.008378 | 1.210e-07 | 0.015798 | 0.016527 | 0.023422 | 5.123e-06 | 0.006583 | 0.006968 | 0.007911 | 1.410e-07 | 0.005750 | 0.006256 | 0.007277 | 2.442e-07 | 0.005748 | 0.006063 | 0.007828 | 3.661e-07 | 0.46x | 1.09x | 1.21x | 1.25x |
| 64000000 | 0.025252 | 0.026764 | 0.028332 | 7.848e-07 | 0.058096 | 0.061265 | 0.070280 | 1.079e-05 | 0.023643 | 0.024067 | 0.026160 | 8.254e-07 | 0.016646 | 0.018163 | 0.021040 | 2.044e-06 | 0.017105 | 0.018868 | 0.020270 | 1.517e-06 | 0.44x | 1.11x | 1.47x | 1.42x |
| 256000000 | 0.097717 | 0.098745 | 0.100861 | 1.090e-06 | 0.223469 | 0.230753 | 0.233451 | 1.734e-05 | 0.093727 | 0.094430 | 0.096927 | 1.014e-06 | 0.066748 | 0.067595 | 0.080533 | 2.936e-05 | 0.069800 | 0.071019 | 0.079471 | 1.239e-05 | 0.43x | 1.05x | 1.46x | 1.39x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001468 | 0.001514 | 0.002096 | 4.078e-08 | 0.001446 | 0.001455 | 0.001477 | 6.778e-11 | 0.001440 | 0.001454 | 0.001638 | 3.397e-09 | 0.001471 | 0.001510 | 0.002034 | 2.945e-08 | 0.001626 | 0.001638 | 0.001992 | 1.248e-08 | 1.04x | 1.04x | 1.00x | 0.92x |
| 4096 | 0.003139 | 0.003395 | 0.004651 | 3.404e-07 | 0.003085 | 0.003120 | 0.003292 | 3.706e-09 | 0.003066 | 0.003100 | 0.004528 | 1.998e-07 | 0.003079 | 0.003105 | 0.003840 | 5.405e-08 | 0.003536 | 0.003569 | 0.005213 | 3.240e-07 | 1.09x | 1.10x | 1.09x | 0.95x |
| 16384 | 0.009743 | 0.013086 | 0.015729 | 6.344e-06 | 0.009891 | 0.011621 | 0.016280 | 4.671e-06 | 0.009642 | 0.009987 | 0.015544 | 3.540e-06 | 0.009671 | 0.009781 | 0.016583 | 7.082e-06 | 0.011266 | 0.011727 | 0.017110 | 4.033e-06 | 1.13x | 1.31x | 1.34x | 1.12x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003741 | 0.004020 | 0.004242 | 2.978e-08 | 0.015797 | 0.015963 | 0.016254 | 2.182e-08 | 0.004956 | 0.005045 | 0.005445 | 2.198e-08 | 0.003403 | 0.003419 | 0.003888 | 2.217e-08 | 0.003375 | 0.003393 | 0.003555 | 4.381e-09 | 0.25x | 0.80x | 1.18x | 1.18x |
| 400000 | 0.013119 | 0.013623 | 0.014197 | 1.172e-07 | 0.061756 | 0.062133 | 0.062828 | 9.793e-08 | 0.018034 | 0.018517 | 0.018812 | 6.241e-08 | 0.011359 | 0.011727 | 0.012174 | 6.357e-08 | 0.011288 | 0.011649 | 0.012079 | 6.446e-08 | 0.22x | 0.74x | 1.16x | 1.17x |
| 1600000 | 0.051457 | 0.052248 | 0.053523 | 3.530e-07 | 0.244191 | 0.246051 | 0.248349 | 2.134e-06 | 0.071558 | 0.072060 | 0.072591 | 1.058e-07 | 0.045903 | 0.046174 | 0.048121 | 4.886e-07 | 0.044163 | 0.044538 | 0.045468 | 1.225e-07 | 0.21x | 0.73x | 1.13x | 1.17x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005423 | 0.008859 | 0.013541 | 7.437e-06 | 0.011095 | 0.012346 | 0.015612 | 1.511e-06 | 0.006338 | 0.007977 | 0.008509 | 4.100e-07 | 0.006199 | 0.006949 | 0.007511 | 1.668e-07 | 0.006335 | 0.007138 | 0.009113 | 6.215e-07 | 0.72x | 1.11x | 1.27x | 1.24x |
| 2000000 | 0.020846 | 0.022265 | 0.032693 | 1.240e-05 | 0.043721 | 0.046683 | 0.063181 | 3.350e-05 | 0.023723 | 0.024416 | 0.026519 | 8.720e-07 | 0.022896 | 0.024472 | 0.029735 | 3.572e-06 | 0.023785 | 0.024385 | 0.025855 | 4.641e-07 | 0.48x | 0.91x | 0.91x | 0.91x |
| 8000000 | 0.085932 | 0.091781 | 0.107475 | 3.577e-05 | 0.169978 | 0.172611 | 0.174899 | 1.938e-06 | 0.093030 | 0.095885 | 0.102849 | 1.129e-05 | 0.093907 | 0.096090 | 0.098446 | 1.839e-06 | 0.093829 | 0.096201 | 0.099886 | 3.501e-06 | 0.53x | 0.96x | 0.96x | 0.95x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008578 | 0.008814 | 0.009261 | 5.105e-08 | 0.020584 | 0.021365 | 0.023106 | 8.741e-07 | 0.013480 | 0.013591 | 0.013959 | 2.364e-08 | 0.012282 | 0.012764 | 0.013911 | 2.721e-07 | 0.006938 | 0.007065 | 0.007625 | 5.685e-08 | 0.41x | 0.65x | 0.69x | 1.25x |
| 800000 | 0.034613 | 0.038075 | 0.038971 | 2.378e-06 | 0.086277 | 0.088973 | 0.089505 | 1.531e-06 | 0.054948 | 0.055957 | 0.057002 | 2.578e-07 | 0.051176 | 0.051942 | 0.053340 | 6.122e-07 | 0.030852 | 0.032120 | 0.033085 | 7.910e-07 | 0.43x | 0.68x | 0.73x | 1.19x |
| 3200000 | 0.173799 | 0.180259 | 0.192313 | 6.019e-05 | 0.393612 | 0.396522 | 0.412303 | 4.754e-05 | 0.251383 | 0.259253 | 0.273486 | 6.153e-05 | 0.241170 | 0.248444 | 0.257761 | 2.330e-05 | 0.174784 | 0.180510 | 0.295267 | 1.786e-03 | 0.45x | 0.70x | 0.73x | 1.00x |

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
| empty-process floor | control | control | 0.000664, 0.000786, 0.000708, 0.000610, 0.001061, 0.001125, 0.000955, 0.000881, 0.001124 | 0.000610 | 0.000881 | 0.001125 | 3.510e-08 |
| literal_search | 16000000 | talma | 0.007685, 0.007672, 0.007353, 0.007413, 0.007230, 0.008091, 0.008378, 0.007452, 0.007599 | 0.007230 | 0.007599 | 0.008378 | 1.210e-07 |
| literal_search | 16000000 | talma-parent | 0.007227, 0.007730, 0.007818, 0.007731, 0.007650, 0.007026, 0.012013, 0.010347, 0.008543 | 0.007026 | 0.007731 | 0.012013 | 2.433e-06 |
| literal_search | 16000000 | c0 | 0.017708, 0.015862, 0.016478, 0.015798, 0.015881, 0.016527, 0.023422, 0.016633, 0.016613 | 0.015798 | 0.016527 | 0.023422 | 5.123e-06 |
| literal_search | 16000000 | c2 | 0.007911, 0.007066, 0.006796, 0.006583, 0.006658, 0.007065, 0.006968, 0.007184, 0.006748 | 0.006583 | 0.006968 | 0.007911 | 1.410e-07 |
| literal_search | 16000000 | clang | 0.005832, 0.006765, 0.006373, 0.007277, 0.006614, 0.005876, 0.006256, 0.005750, 0.005829 | 0.005750 | 0.006256 | 0.007277 | 2.442e-07 |
| literal_search | 16000000 | rust | 0.007828, 0.006307, 0.006118, 0.006063, 0.006177, 0.005808, 0.005977, 0.005748, 0.005753 | 0.005748 | 0.006063 | 0.007828 | 3.661e-07 |
| literal_search | 64000000 | talma | 0.027157, 0.026845, 0.027603, 0.026659, 0.028332, 0.026764, 0.025252, 0.026490, 0.025593 | 0.025252 | 0.026764 | 0.028332 | 7.848e-07 |
| literal_search | 64000000 | talma-parent | 0.028225, 0.025956, 0.026276, 0.025953, 0.027284, 0.025346, 0.026272, 0.026839, 0.027598 | 0.025346 | 0.026276 | 0.028225 | 7.518e-07 |
| literal_search | 64000000 | c0 | 0.059080, 0.062361, 0.060835, 0.070280, 0.063296, 0.061900, 0.061265, 0.060949, 0.058096 | 0.058096 | 0.061265 | 0.070280 | 1.079e-05 |
| literal_search | 64000000 | c2 | 0.023669, 0.026160, 0.024067, 0.023933, 0.025200, 0.023643, 0.024914, 0.023995, 0.025888 | 0.023643 | 0.024067 | 0.026160 | 8.254e-07 |
| literal_search | 64000000 | clang | 0.017207, 0.017021, 0.018759, 0.020566, 0.021040, 0.018163, 0.018571, 0.018033, 0.016646 | 0.016646 | 0.018163 | 0.021040 | 2.044e-06 |
| literal_search | 64000000 | rust | 0.020266, 0.019447, 0.018868, 0.020020, 0.020270, 0.018023, 0.017134, 0.017105, 0.017707 | 0.017105 | 0.018868 | 0.020270 | 1.517e-06 |
| literal_search | 256000000 | talma | 0.098222, 0.100144, 0.097717, 0.098316, 0.099788, 0.100861, 0.100398, 0.098717, 0.098745 | 0.097717 | 0.098745 | 0.100861 | 1.090e-06 |
| literal_search | 256000000 | talma-parent | 0.100082, 0.097817, 0.096785, 0.102707, 0.098164, 0.098014, 0.096814, 0.102845, 0.099058 | 0.096785 | 0.098164 | 0.102845 | 4.697e-06 |
| literal_search | 256000000 | c0 | 0.223469, 0.233155, 0.224755, 0.225345, 0.230753, 0.233341, 0.224328, 0.232641, 0.233451 | 0.223469 | 0.230753 | 0.233451 | 1.734e-05 |
| literal_search | 256000000 | c2 | 0.096927, 0.094826, 0.095288, 0.094012, 0.094347, 0.094184, 0.096188, 0.094430, 0.093727 | 0.093727 | 0.094430 | 0.096927 | 1.014e-06 |
| literal_search | 256000000 | clang | 0.068062, 0.080533, 0.067520, 0.067047, 0.067595, 0.066748, 0.067121, 0.077836, 0.077761 | 0.066748 | 0.067595 | 0.080533 | 2.936e-05 |
| literal_search | 256000000 | rust | 0.079471, 0.071365, 0.077546, 0.069807, 0.069800, 0.070894, 0.071019, 0.076223, 0.070320 | 0.069800 | 0.071019 | 0.079471 | 1.239e-05 |
| dir_walk | 1024 | talma | 0.002096, 0.001699, 0.001662, 0.001514, 0.001503, 0.001510, 0.001498, 0.001468, 0.001873 | 0.001468 | 0.001514 | 0.002096 | 4.078e-08 |
| dir_walk | 1024 | talma-parent | 0.001463, 0.001474, 0.001531, 0.002015, 0.001500, 0.001490, 0.001468, 0.001465, 0.001635 | 0.001463 | 0.001490 | 0.002015 | 2.848e-08 |
| dir_walk | 1024 | c0 | 0.001461, 0.001459, 0.001446, 0.001460, 0.001452, 0.001455, 0.001453, 0.001477, 0.001453 | 0.001446 | 0.001455 | 0.001477 | 6.778e-11 |
| dir_walk | 1024 | c2 | 0.001461, 0.001461, 0.001454, 0.001449, 0.001453, 0.001440, 0.001474, 0.001447, 0.001638 | 0.001440 | 0.001454 | 0.001638 | 3.397e-09 |
| dir_walk | 1024 | clang | 0.001480, 0.001471, 0.001673, 0.001524, 0.001519, 0.001510, 0.002034, 0.001494, 0.001483 | 0.001471 | 0.001510 | 0.002034 | 2.945e-08 |
| dir_walk | 1024 | rust | 0.001626, 0.001630, 0.001640, 0.001643, 0.001638, 0.001638, 0.001992, 0.001652, 0.001631 | 0.001626 | 0.001638 | 0.001992 | 1.248e-08 |
| dir_walk | 4096 | talma | 0.004536, 0.004327, 0.004651, 0.003465, 0.003258, 0.003395, 0.003277, 0.003220, 0.003139 | 0.003139 | 0.003395 | 0.004651 | 3.404e-07 |
| dir_walk | 4096 | talma-parent | 0.003240, 0.003241, 0.003176, 0.003903, 0.003150, 0.003267, 0.003318, 0.004424, 0.003402 | 0.003150 | 0.003267 | 0.004424 | 1.622e-07 |
| dir_walk | 4096 | c0 | 0.003292, 0.003163, 0.003120, 0.003117, 0.003175, 0.003120, 0.003093, 0.003085, 0.003096 | 0.003085 | 0.003120 | 0.003292 | 3.706e-09 |
| dir_walk | 4096 | c2 | 0.003127, 0.003086, 0.003088, 0.004528, 0.003100, 0.003066, 0.003339, 0.003144, 0.003073 | 0.003066 | 0.003100 | 0.004528 | 1.998e-07 |
| dir_walk | 4096 | clang | 0.003095, 0.003110, 0.003105, 0.003121, 0.003120, 0.003079, 0.003085, 0.003097, 0.003840 | 0.003079 | 0.003105 | 0.003840 | 5.405e-08 |
| dir_walk | 4096 | rust | 0.005213, 0.004578, 0.003538, 0.003605, 0.003544, 0.003695, 0.003569, 0.003536, 0.003567 | 0.003536 | 0.003569 | 0.005213 | 3.240e-07 |
| dir_walk | 16384 | talma | 0.015002, 0.013086, 0.015713, 0.015539, 0.015729, 0.011616, 0.009904, 0.009871, 0.009743 | 0.009743 | 0.013086 | 0.015729 | 6.344e-06 |
| dir_walk | 16384 | talma-parent | 0.009810, 0.014991, 0.015713, 0.009919, 0.015107, 0.010104, 0.012940, 0.010593, 0.009940 | 0.009810 | 0.010593 | 0.015713 | 5.786e-06 |
| dir_walk | 16384 | c0 | 0.011621, 0.016280, 0.010010, 0.012422, 0.011519, 0.011790, 0.015244, 0.009891, 0.009939 | 0.009891 | 0.011621 | 0.016280 | 4.671e-06 |
| dir_walk | 16384 | c2 | 0.009820, 0.015544, 0.009987, 0.010501, 0.010632, 0.009741, 0.009712, 0.009642, 0.012833 | 0.009642 | 0.009987 | 0.015544 | 3.540e-06 |
| dir_walk | 16384 | clang | 0.009781, 0.009679, 0.016583, 0.010075, 0.010093, 0.009714, 0.009738, 0.009671, 0.015812 | 0.009671 | 0.009781 | 0.016583 | 7.082e-06 |
| dir_walk | 16384 | rust | 0.011395, 0.011266, 0.017110, 0.011435, 0.015711, 0.011727, 0.013122, 0.011468, 0.013266 | 0.011266 | 0.011727 | 0.017110 | 4.033e-06 |
| json_filter | 100000 | talma | 0.004020, 0.003900, 0.004020, 0.003845, 0.004204, 0.004242, 0.003796, 0.004158, 0.003741 | 0.003741 | 0.004020 | 0.004242 | 2.978e-08 |
| json_filter | 100000 | talma-parent | 0.003789, 0.003776, 0.003849, 0.004008, 0.003778, 0.003804, 0.003783, 0.003782, 0.003780 | 0.003776 | 0.003783 | 0.004008 | 5.045e-09 |
| json_filter | 100000 | c0 | 0.015963, 0.016009, 0.015839, 0.015797, 0.016254, 0.016147, 0.015886, 0.015825, 0.016059 | 0.015797 | 0.015963 | 0.016254 | 2.182e-08 |
| json_filter | 100000 | c2 | 0.005002, 0.005045, 0.005170, 0.005035, 0.005227, 0.005445, 0.005220, 0.004999, 0.004956 | 0.004956 | 0.005045 | 0.005445 | 2.198e-08 |
| json_filter | 100000 | clang | 0.003410, 0.003420, 0.003422, 0.003403, 0.003423, 0.003419, 0.003404, 0.003888, 0.003417 | 0.003403 | 0.003419 | 0.003888 | 2.217e-08 |
| json_filter | 100000 | rust | 0.003390, 0.003385, 0.003375, 0.003540, 0.003393, 0.003555, 0.003416, 0.003393, 0.003382 | 0.003375 | 0.003393 | 0.003555 | 4.381e-09 |
| json_filter | 400000 | talma | 0.013678, 0.013623, 0.013657, 0.013294, 0.013119, 0.014197, 0.013163, 0.013152, 0.013779 | 0.013119 | 0.013623 | 0.014197 | 1.172e-07 |
| json_filter | 400000 | talma-parent | 0.013753, 0.013580, 0.012895, 0.013470, 0.014333, 0.013888, 0.013017, 0.013187, 0.013432 | 0.012895 | 0.013470 | 0.014333 | 1.797e-07 |
| json_filter | 400000 | c0 | 0.061756, 0.062343, 0.062048, 0.062361, 0.061992, 0.062133, 0.062828, 0.062549, 0.061967 | 0.061756 | 0.062133 | 0.062828 | 9.793e-08 |
| json_filter | 400000 | c2 | 0.018812, 0.018501, 0.018411, 0.018779, 0.018758, 0.018517, 0.018193, 0.018034, 0.018520 | 0.018034 | 0.018517 | 0.018812 | 6.241e-08 |
| json_filter | 400000 | clang | 0.011727, 0.012053, 0.012011, 0.012174, 0.011683, 0.011359, 0.011655, 0.011536, 0.011941 | 0.011359 | 0.011727 | 0.012174 | 6.357e-08 |
| json_filter | 400000 | rust | 0.011389, 0.011641, 0.011649, 0.012074, 0.011683, 0.011617, 0.012079, 0.011831, 0.011288 | 0.011288 | 0.011649 | 0.012079 | 6.446e-08 |
| json_filter | 1600000 | talma | 0.053523, 0.052248, 0.051928, 0.052765, 0.052893, 0.052294, 0.052095, 0.051819, 0.051457 | 0.051457 | 0.052248 | 0.053523 | 3.530e-07 |
| json_filter | 1600000 | talma-parent | 0.053535, 0.052109, 0.051721, 0.052276, 0.052651, 0.051364, 0.051865, 0.051430, 0.053828 | 0.051364 | 0.052109 | 0.053828 | 6.863e-07 |
| json_filter | 1600000 | c0 | 0.245666, 0.247650, 0.247731, 0.244720, 0.248349, 0.248058, 0.244191, 0.245418, 0.246051 | 0.244191 | 0.246051 | 0.248349 | 2.134e-06 |
| json_filter | 1600000 | c2 | 0.071638, 0.072146, 0.072049, 0.072275, 0.072060, 0.072499, 0.072006, 0.072591, 0.071558 | 0.071558 | 0.072060 | 0.072591 | 1.058e-07 |
| json_filter | 1600000 | clang | 0.046392, 0.045913, 0.046676, 0.047268, 0.045903, 0.048121, 0.046153, 0.046040, 0.046174 | 0.045903 | 0.046174 | 0.048121 | 4.886e-07 |
| json_filter | 1600000 | rust | 0.044163, 0.044746, 0.044538, 0.044464, 0.044457, 0.044714, 0.044845, 0.045468, 0.044403 | 0.044163 | 0.044538 | 0.045468 | 1.225e-07 |
| expr_interp | 500000 | talma | 0.008992, 0.005963, 0.005423, 0.005671, 0.005885, 0.009781, 0.013541, 0.011476, 0.008859 | 0.005423 | 0.008859 | 0.013541 | 7.437e-06 |
| expr_interp | 500000 | talma-parent | 0.006806, 0.006365, 0.005842, 0.005638, 0.005372, 0.006065, 0.005417, 0.005456, 0.006695 | 0.005372 | 0.005842 | 0.006806 | 2.715e-07 |
| expr_interp | 500000 | c0 | 0.012135, 0.011865, 0.011095, 0.011697, 0.012346, 0.012753, 0.013086, 0.013217, 0.015612 | 0.011095 | 0.012346 | 0.015612 | 1.511e-06 |
| expr_interp | 500000 | c2 | 0.008000, 0.008016, 0.007102, 0.007382, 0.007977, 0.007304, 0.006338, 0.008509, 0.008263 | 0.006338 | 0.007977 | 0.008509 | 4.100e-07 |
| expr_interp | 500000 | clang | 0.007511, 0.007271, 0.007202, 0.006949, 0.006512, 0.007031, 0.006411, 0.006199, 0.006868 | 0.006199 | 0.006949 | 0.007511 | 1.668e-07 |
| expr_interp | 500000 | rust | 0.008286, 0.009113, 0.007138, 0.006335, 0.007143, 0.006969, 0.007029, 0.006864, 0.007450 | 0.006335 | 0.007138 | 0.009113 | 6.215e-07 |
| expr_interp | 2000000 | talma | 0.022265, 0.022901, 0.032693, 0.020846, 0.024989, 0.024769, 0.021786, 0.021327, 0.020902 | 0.020846 | 0.022265 | 0.032693 | 1.240e-05 |
| expr_interp | 2000000 | talma-parent | 0.023613, 0.022607, 0.021685, 0.022543, 0.024054, 0.025068, 0.021996, 0.021937, 0.022415 | 0.021685 | 0.022543 | 0.025068 | 1.134e-06 |
| expr_interp | 2000000 | c0 | 0.045853, 0.049014, 0.052809, 0.063181, 0.045602, 0.045164, 0.053313, 0.043721, 0.046683 | 0.043721 | 0.046683 | 0.063181 | 3.350e-05 |
| expr_interp | 2000000 | c2 | 0.025506, 0.023723, 0.025595, 0.024416, 0.023986, 0.026519, 0.023876, 0.024224, 0.025583 | 0.023723 | 0.024416 | 0.026519 | 8.720e-07 |
| expr_interp | 2000000 | clang | 0.024958, 0.024472, 0.024439, 0.023303, 0.029735, 0.025009, 0.024474, 0.023563, 0.022896 | 0.022896 | 0.024472 | 0.029735 | 3.572e-06 |
| expr_interp | 2000000 | rust | 0.025084, 0.023785, 0.024254, 0.024385, 0.025855, 0.024085, 0.025542, 0.023998, 0.024796 | 0.023785 | 0.024385 | 0.025855 | 4.641e-07 |
| expr_interp | 8000000 | talma | 0.107475, 0.090159, 0.093188, 0.092653, 0.087467, 0.097317, 0.091139, 0.085932, 0.091781 | 0.085932 | 0.091781 | 0.107475 | 3.577e-05 |
| expr_interp | 8000000 | talma-parent | 0.089141, 0.087565, 0.085695, 0.088454, 0.086180, 0.089802, 0.086846, 0.085154, 0.086130 | 0.085154 | 0.086846 | 0.089802 | 2.334e-06 |
| expr_interp | 8000000 | c0 | 0.171895, 0.173590, 0.174899, 0.172611, 0.171581, 0.172714, 0.174043, 0.171775, 0.169978 | 0.169978 | 0.172611 | 0.174899 | 1.938e-06 |
| expr_interp | 8000000 | c2 | 0.102849, 0.102089, 0.096591, 0.093030, 0.095885, 0.096052, 0.093389, 0.094298, 0.094796 | 0.093030 | 0.095885 | 0.102849 | 1.129e-05 |
| expr_interp | 8000000 | clang | 0.093907, 0.094392, 0.096090, 0.096963, 0.098446, 0.096858, 0.095348, 0.094829, 0.096438 | 0.093907 | 0.096090 | 0.098446 | 1.839e-06 |
| expr_interp | 8000000 | rust | 0.095444, 0.093829, 0.094107, 0.097984, 0.096201, 0.096541, 0.099886, 0.098391, 0.096050 | 0.093829 | 0.096201 | 0.099886 | 3.501e-06 |
| sort_map | 200000 | talma | 0.008814, 0.009167, 0.008859, 0.008606, 0.008902, 0.008652, 0.009261, 0.008732, 0.008578 | 0.008578 | 0.008814 | 0.009261 | 5.105e-08 |
| sort_map | 200000 | talma-parent | 0.008452, 0.009417, 0.008894, 0.008702, 0.009001, 0.008887, 0.010041, 0.008825, 0.008405 | 0.008405 | 0.008887 | 0.010041 | 2.266e-07 |
| sort_map | 200000 | c0 | 0.020754, 0.020584, 0.020687, 0.020907, 0.021463, 0.022702, 0.022718, 0.023106, 0.021365 | 0.020584 | 0.021365 | 0.023106 | 8.741e-07 |
| sort_map | 200000 | c2 | 0.013601, 0.013618, 0.013480, 0.013485, 0.013580, 0.013491, 0.013822, 0.013591, 0.013959 | 0.013480 | 0.013591 | 0.013959 | 2.364e-08 |
| sort_map | 200000 | clang | 0.012969, 0.012764, 0.012605, 0.013250, 0.013447, 0.013911, 0.012282, 0.012294, 0.012518 | 0.012282 | 0.012764 | 0.013911 | 2.721e-07 |
| sort_map | 200000 | rust | 0.007017, 0.007625, 0.007065, 0.007025, 0.007226, 0.007031, 0.006938, 0.007575, 0.007301 | 0.006938 | 0.007065 | 0.007625 | 5.685e-08 |
| sort_map | 800000 | talma | 0.038075, 0.034613, 0.038151, 0.037606, 0.038644, 0.036815, 0.038232, 0.038971, 0.034642 | 0.034613 | 0.038075 | 0.038971 | 2.378e-06 |
| sort_map | 800000 | talma-parent | 0.034713, 0.034678, 0.035035, 0.034480, 0.034908, 0.039103, 0.037898, 0.035840, 0.037817 | 0.034480 | 0.035035 | 0.039103 | 2.708e-06 |
| sort_map | 800000 | c0 | 0.086277, 0.089349, 0.089505, 0.088973, 0.087379, 0.089150, 0.086426, 0.089458, 0.088851 | 0.086277 | 0.088973 | 0.089505 | 1.531e-06 |
| sort_map | 800000 | c2 | 0.055957, 0.055738, 0.055687, 0.056229, 0.055960, 0.056056, 0.054948, 0.055863, 0.057002 | 0.054948 | 0.055957 | 0.057002 | 2.578e-07 |
| sort_map | 800000 | clang | 0.051329, 0.051176, 0.051942, 0.053192, 0.052102, 0.051654, 0.053340, 0.052940, 0.051461 | 0.051176 | 0.051942 | 0.053340 | 6.122e-07 |
| sort_map | 800000 | rust | 0.032762, 0.030852, 0.033085, 0.031313, 0.032120, 0.031552, 0.033029, 0.030890, 0.033055 | 0.030852 | 0.032120 | 0.033085 | 7.910e-07 |
| sort_map | 3200000 | talma | 0.173799, 0.191243, 0.174371, 0.176254, 0.191129, 0.180259, 0.174333, 0.192313, 0.188980 | 0.173799 | 0.180259 | 0.192313 | 6.019e-05 |
| sort_map | 3200000 | talma-parent | 0.194126, 0.174524, 0.192811, 0.193050, 0.174534, 0.174243, 0.190216, 0.191602, 0.174014 | 0.174014 | 0.190216 | 0.194126 | 8.130e-05 |
| sort_map | 3200000 | c0 | 0.396522, 0.395242, 0.405628, 0.394964, 0.395124, 0.411064, 0.412303, 0.401084, 0.393612 | 0.393612 | 0.396522 | 0.412303 | 4.754e-05 |
| sort_map | 3200000 | c2 | 0.253566, 0.255060, 0.255337, 0.251383, 0.268627, 0.259253, 0.262350, 0.273486, 0.271961 | 0.251383 | 0.259253 | 0.273486 | 6.153e-05 |
| sort_map | 3200000 | clang | 0.248089, 0.248444, 0.241170, 0.243493, 0.247766, 0.257761, 0.252739, 0.249496, 0.253988 | 0.241170 | 0.248444 | 0.257761 | 2.330e-05 |
| sort_map | 3200000 | rust | 0.193566, 0.176469, 0.176799, 0.265177, 0.225355, 0.180510, 0.295267, 0.178700, 0.174784 | 0.174784 | 0.180510 | 0.295267 | 1.786e-03 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007731 | 0.007599 | -0.000132 | -1.71% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.026276 | 0.026764 | 0.000488 | +1.86% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.098164 | 0.098745 | 0.000581 | +0.59% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001490 | 0.001514 | 0.000024 | +1.61% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003267 | 0.003395 | 0.000128 | +3.92% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010593 | 0.013086 | 0.002493 | +23.53% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003783 | 0.004020 | 0.000237 | +6.26% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013470 | 0.013623 | 0.000153 | +1.14% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.052109 | 0.052248 | 0.000139 | +0.27% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005842 | 0.008859 | 0.003017 | +51.64% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022543 | 0.022265 | -0.000278 | -1.23% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.086846 | 0.091781 | 0.004935 | +5.68% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008887 | 0.008814 | -0.000073 | -0.82% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.035035 | 0.038075 | 0.003040 | +8.68% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.190216 | 0.180259 | -0.009957 | -5.23% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.52x; 64000000->256000000: 3.69x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.24x; 4096->16384: 3.85x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.39x; 400000->1600000: 3.84x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 2.51x; 2000000->8000000: 4.12x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.32x; 800000->3200000: 4.73x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251504 | 251508 | 252008 | 252068 | 251764 | 252296 |
| dir_walk | 16384 | 21716 | 21716 | 21716 | 21716 | 21716 | 21720 |
| json_filter | 1600000 | 107104 | 107292 | 107692 | 107552 | 107856 | 108140 |
| expr_interp | 8000000 | 501436 | 501504 | 501996 | 501764 | 501996 | 502300 |
| sort_map | 3200000 | 26500 | 26444 | 26760 | 26764 | 27004 | 27316 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 55288 | 55288 | 0 |
| dir_walk | 321920 | 321912 | -8 | 82720 | 82712 | -8 |
| json_filter | 28712 | 28704 | -8 | 55256 | 55248 | -8 |
| expr_interp | 23576 | 23568 | -8 | 50784 | 50776 | -8 |
| sort_map | 23592 | 23584 | -8 | 51072 | 51064 | -8 |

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

The parent tree contains all ten safe Talma and safe Rust sources, and none of those sources changed in this tier. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.041091 | 0.088539 | 0.094430 | 0.067595 | 0.44x | 0.61x | 0.46x | 0.42x | 1.25x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010509 | 0.012965 | 0.009987 | 0.009781 | 1.05x | 1.07x | 0.81x | 0.80x | 1.11x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.118152 | 0.059407 | 0.072060 | 0.046174 | 1.64x | 2.56x | 1.99x | 2.26x | 1.33x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.102159 | 0.102637 | 0.095885 | 0.096090 | 1.07x | 1.06x | 1.00x | 1.11x | 1.07x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.349602 | 0.270932 | 0.259253 | 0.248444 | 1.35x | 1.41x | 1.29x | 1.94x | 1.50x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.003685 | 0.003881 | 0.004674 | 1.311e-07 | 0.006383 | 0.006837 | 0.008215 | 3.252e-07 | 0.56x | 0.62x | 0.57x | 0.51x | 1.13x |
| 64000000 | 0.007692 | 0.009577 | 0.012512 | 3.392e-06 | 0.021136 | 0.021695 | 0.023471 | 6.122e-07 | 0.40x | 0.53x | 0.44x | 0.36x | 1.15x |
| 256000000 | 0.036386 | 0.041091 | 0.044088 | 5.190e-06 | 0.085354 | 0.088539 | 0.094898 | 1.114e-05 | 0.44x | 0.61x | 0.46x | 0.42x | 1.25x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001470 | 0.001509 | 0.001959 | 2.677e-08 | 0.001622 | 0.001657 | 0.001943 | 1.308e-08 | 1.04x | 1.00x | 0.91x | 1.00x | 1.01x |
| 4096 | 0.003227 | 0.003250 | 0.004920 | 2.762e-07 | 0.003525 | 0.003562 | 0.005279 | 2.939e-07 | 1.05x | 1.05x | 0.91x | 0.96x | 1.00x |
| 16384 | 0.010201 | 0.010509 | 0.014729 | 3.106e-06 | 0.011137 | 0.012965 | 0.016401 | 3.746e-06 | 1.05x | 1.07x | 0.81x | 0.80x | 1.11x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.007381 | 0.007460 | 0.007688 | 7.883e-09 | 0.004021 | 0.004037 | 0.004442 | 2.610e-08 | 1.48x | 2.18x | 1.85x | 1.86x | 1.19x |
| 400000 | 0.028132 | 0.028525 | 0.028861 | 6.024e-08 | 0.013933 | 0.014243 | 0.015319 | 2.093e-07 | 1.54x | 2.43x | 2.00x | 2.09x | 1.22x |
| 1600000 | 0.111855 | 0.118152 | 0.127507 | 3.538e-05 | 0.056850 | 0.059407 | 0.088700 | 8.879e-05 | 1.64x | 2.56x | 1.99x | 2.26x | 1.33x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.007137 | 0.007831 | 0.009738 | 5.901e-07 | 0.006774 | 0.007578 | 0.008787 | 4.045e-07 | 0.98x | 1.13x | 1.03x | 0.88x | 1.06x |
| 2000000 | 0.026179 | 0.027096 | 0.030909 | 2.322e-06 | 0.026273 | 0.026792 | 0.028811 | 5.448e-07 | 1.11x | 1.11x | 1.01x | 1.22x | 1.10x |
| 8000000 | 0.100717 | 0.102159 | 0.107655 | 4.343e-06 | 0.100482 | 0.102637 | 0.105794 | 2.721e-06 | 1.07x | 1.06x | 1.00x | 1.11x | 1.07x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.009971 | 0.011323 | 0.012697 | 8.580e-07 | 0.013109 | 0.013329 | 0.013554 | 2.437e-08 | 0.83x | 0.89x | 0.85x | 1.28x | 1.89x |
| 800000 | 0.048704 | 0.053043 | 0.063377 | 3.427e-05 | 0.055124 | 0.056177 | 0.057088 | 3.410e-07 | 0.95x | 1.02x | 0.94x | 1.39x | 1.75x |
| 3200000 | 0.307682 | 0.349602 | 0.379343 | 4.505e-04 | 0.261343 | 0.270932 | 0.279419 | 2.967e-05 | 1.35x | 1.41x | 1.29x | 1.94x | 1.50x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.003714, 0.003881, 0.003685, 0.004674, 0.004365, 0.003706, 0.004511, 0.004074, 0.003757 | 0.003685 | 0.003881 | 0.004674 | 1.311e-07 |
| literal_search | 16000000 | rust-safe | 0.008215, 0.006607, 0.007236, 0.006837, 0.007713, 0.006738, 0.007435, 0.006630, 0.006383 | 0.006383 | 0.006837 | 0.008215 | 3.252e-07 |
| literal_search | 64000000 | talma-safe | 0.012412, 0.009577, 0.008111, 0.008624, 0.012250, 0.008458, 0.007692, 0.012512, 0.009850 | 0.007692 | 0.009577 | 0.012512 | 3.392e-06 |
| literal_search | 64000000 | rust-safe | 0.022577, 0.022369, 0.022992, 0.021695, 0.021145, 0.021612, 0.021136, 0.021548, 0.023471 | 0.021136 | 0.021695 | 0.023471 | 6.122e-07 |
| literal_search | 256000000 | talma-safe | 0.041810, 0.038334, 0.041514, 0.041571, 0.037703, 0.039611, 0.044088, 0.041091, 0.036386 | 0.036386 | 0.041091 | 0.044088 | 5.190e-06 |
| literal_search | 256000000 | rust-safe | 0.085354, 0.093974, 0.094185, 0.088067, 0.094898, 0.086821, 0.088539, 0.087786, 0.090701 | 0.085354 | 0.088539 | 0.094898 | 1.114e-05 |
| dir_walk | 1024 | talma-safe | 0.001520, 0.001959, 0.001470, 0.001507, 0.001502, 0.001509, 0.001500, 0.001820, 0.001533 | 0.001470 | 0.001509 | 0.001959 | 2.677e-08 |
| dir_walk | 1024 | rust-safe | 0.001634, 0.001628, 0.001943, 0.001667, 0.001716, 0.001657, 0.001623, 0.001622, 0.001886 | 0.001622 | 0.001657 | 0.001943 | 1.308e-08 |
| dir_walk | 4096 | talma-safe | 0.003249, 0.003250, 0.003265, 0.003229, 0.004920, 0.003263, 0.003243, 0.003260, 0.003227 | 0.003227 | 0.003250 | 0.004920 | 2.762e-07 |
| dir_walk | 4096 | rust-safe | 0.003529, 0.003564, 0.005279, 0.003562, 0.003525, 0.003558, 0.003563, 0.003557, 0.003581 | 0.003525 | 0.003562 | 0.005279 | 2.939e-07 |
| dir_walk | 16384 | talma-safe | 0.012276, 0.014729, 0.010509, 0.014546, 0.010679, 0.010272, 0.010201, 0.010262, 0.010370 | 0.010201 | 0.010509 | 0.014729 | 3.106e-06 |
| dir_walk | 16384 | rust-safe | 0.016401, 0.015337, 0.015246, 0.011809, 0.012965, 0.012599, 0.011137, 0.015867, 0.011515 | 0.011137 | 0.012965 | 0.016401 | 3.746e-06 |
| json_filter | 100000 | talma-safe | 0.007688, 0.007497, 0.007479, 0.007394, 0.007395, 0.007460, 0.007473, 0.007411, 0.007381 | 0.007381 | 0.007460 | 0.007688 | 7.883e-09 |
| json_filter | 100000 | rust-safe | 0.004442, 0.004049, 0.004033, 0.004021, 0.004024, 0.004031, 0.004406, 0.004196, 0.004037 | 0.004021 | 0.004037 | 0.004442 | 2.610e-08 |
| json_filter | 400000 | talma-safe | 0.028861, 0.028132, 0.028463, 0.028232, 0.028143, 0.028525, 0.028723, 0.028553, 0.028665 | 0.028132 | 0.028525 | 0.028861 | 6.024e-08 |
| json_filter | 400000 | rust-safe | 0.014174, 0.014243, 0.014031, 0.015319, 0.014739, 0.014966, 0.014899, 0.014243, 0.013933 | 0.013933 | 0.014243 | 0.015319 | 2.093e-07 |
| json_filter | 1600000 | talma-safe | 0.111855, 0.112316, 0.116778, 0.127507, 0.118583, 0.112908, 0.126215, 0.126436, 0.118152 | 0.111855 | 0.118152 | 0.127507 | 3.538e-05 |
| json_filter | 1600000 | rust-safe | 0.058332, 0.057218, 0.059407, 0.056850, 0.062936, 0.057678, 0.063707, 0.065196, 0.088700 | 0.056850 | 0.059407 | 0.088700 | 8.879e-05 |
| expr_interp | 500000 | talma-safe | 0.007831, 0.009738, 0.008838, 0.007551, 0.008399, 0.007958, 0.007629, 0.007415, 0.007137 | 0.007137 | 0.007831 | 0.009738 | 5.901e-07 |
| expr_interp | 500000 | rust-safe | 0.006850, 0.007009, 0.008100, 0.007578, 0.008787, 0.008145, 0.006774, 0.007338, 0.007748 | 0.006774 | 0.007578 | 0.008787 | 4.045e-07 |
| expr_interp | 2000000 | talma-safe | 0.026516, 0.027666, 0.027286, 0.027096, 0.026738, 0.026179, 0.029897, 0.026928, 0.030909 | 0.026179 | 0.027096 | 0.030909 | 2.322e-06 |
| expr_interp | 2000000 | rust-safe | 0.027286, 0.026466, 0.026273, 0.026792, 0.027309, 0.026667, 0.028811, 0.027717, 0.026712 | 0.026273 | 0.026792 | 0.028811 | 5.448e-07 |
| expr_interp | 8000000 | talma-safe | 0.102159, 0.103734, 0.107655, 0.104312, 0.101628, 0.102720, 0.101156, 0.100921, 0.100717 | 0.100717 | 0.102159 | 0.107655 | 4.343e-06 |
| expr_interp | 8000000 | rust-safe | 0.105794, 0.100482, 0.102637, 0.104938, 0.104674, 0.102946, 0.101937, 0.102047, 0.101730 | 0.100482 | 0.102637 | 0.105794 | 2.721e-06 |
| sort_map | 200000 | talma-safe | 0.011323, 0.010509, 0.010601, 0.012407, 0.010130, 0.011509, 0.012697, 0.009971, 0.011853 | 0.009971 | 0.011323 | 0.012697 | 8.580e-07 |
| sort_map | 200000 | rust-safe | 0.013461, 0.013552, 0.013288, 0.013109, 0.013449, 0.013329, 0.013554, 0.013122, 0.013326 | 0.013109 | 0.013329 | 0.013554 | 2.437e-08 |
| sort_map | 800000 | talma-safe | 0.062314, 0.063377, 0.061346, 0.049040, 0.053043, 0.060467, 0.049165, 0.048704, 0.052838 | 0.048704 | 0.053043 | 0.063377 | 3.427e-05 |
| sort_map | 800000 | rust-safe | 0.057088, 0.056177, 0.055313, 0.055997, 0.056438, 0.056621, 0.056449, 0.055124, 0.056012 | 0.055124 | 0.056177 | 0.057088 | 3.410e-07 |
| sort_map | 3200000 | talma-safe | 0.318034, 0.307682, 0.335655, 0.362050, 0.357319, 0.354340, 0.333908, 0.379343, 0.349602 | 0.307682 | 0.349602 | 0.379343 | 4.505e-04 |
| sort_map | 3200000 | rust-safe | 0.277327, 0.271003, 0.279419, 0.274313, 0.270932, 0.267686, 0.265198, 0.268031, 0.261343 | 0.261343 | 0.270932 | 0.279419 | 2.967e-05 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267668 | 252368 | 252008 | 252068 | 251764 | 251504 | 252296 |
| dir_walk | 16384 | 21720 | 21720 | 21716 | 21716 | 21716 | 21716 | 21720 |
| json_filter | 1600000 | 107244 | 108136 | 107692 | 107552 | 107856 | 107104 | 108140 |
| expr_interp | 8000000 | 501456 | 502048 | 501996 | 501764 | 501996 | 501436 | 502300 |
| sort_map | 3200000 | 26516 | 27336 | 26760 | 26764 | 27004 | 26500 | 27316 |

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

## waist-checked-range tier record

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

Smallest-size deterministic Callgrind preflight has two-run identity per side, byte-equal parent/child outputs, and raw rows delta 0; safe rows are `literal_search` 20,887,611 -> 19,800,283 (-1,087,328, -5.2056%), `dir_walk` 1,459,382 -> 1,458,809 (-573, -0.0393%), `json_filter` 239,271,125 -> 209,791,724 (-29,479,401, -12.3205%), `expr_interp` 252,154,819 -> 209,154,681 (-43,000,138, -17.0531%), and `sort_map` 212,541,240 -> 171,620,361 (-40,920,879, -19.2531%); see `## Workload Callgrind preflight`. The quiet-host parent-mode N=9 workload session records raw largest-size medians `literal_search` 0.098745 s, `dir_walk` 0.013086 s, `json_filter` 0.052248 s, `expr_interp` 0.091781 s, `sort_map` 0.180259 s and safe medians 0.041091 s, 0.010509 s, 0.118152 s, 0.102159 s, 0.349602 s. `Goal outcomes` report safe Talma vs safe Rust product outcomes S-W1 ahead 0.46x, S-W2 ahead 0.81x, S-W3 behind 1.99x, S-W4 parity 1.00x (0.102159 s vs 0.102637 s), S-W5 behind 1.29x; the secondary C-reference rule (gcc/clang/profile Rust) gives T-W1 not met, T-W2 not met, T-W3 not met, T-W4 beat both, T-W5 semi-met (provisional pending a quiet-host confirmation), S-W1 beat both, S-W2 not met, S-W3 not met, S-W4 not met, S-W5 not met; no target is marked `met`. Session conditions: loadavg 1.33 1.88 1.41. Raw T-W5 is not accepted as `beat both` from this wall session because its raw Talma/raw Rust ratio 0.180259 s vs 0.180510 s rounds to 1.00x at recorded two-decimal precision (0.14% margin), not a strict lead; prior quiet records measured raw sort_map 1.16x and 1.05x raw Rust (both semi-met), raw preflight delta is 0, and raw sources are unchanged. Raw `dir_walk` wall is 0.013086 s against 0.009868 s in the fresh `46cc986` record with raw Ir delta 0, so it is not an improvement. The tier's mechanism evidence is deterministic safe preflight. Binary sizes raw deltas are -8 bytes on all five workloads and safe deltas are 0, -8, -8, -8, -8 bytes for `literal_search`, `dir_walk`, `json_filter`, `expr_interp`, `sort_map`. The `waist-checked-range` suite adds 22 positive and 6 fire-on-fault arms covering arbitrary module/function names, 2-, 3-, and 4-term top-level `ior` disjunctions, exit-136 negative/upper/trap ordering, store-before-trap and store positive ordering, no-fire shapes for `iand`, non-136 trap, call/load/store conditions, value-position `iand` band and `ior`, nested-only bounded-class positive/no-fire and structural fault arms (remove guard, changed trap code, changed class shape), CLIF ordered-chain and disassembly checks, and mutants that compile, assemble, link, run, and are rejected (split disabled by the CLIF arm; trap/continuation reorder and `iand` split by observed behavior). Existing `proven_range` and `facts_shadow` guard counts are preserved via the shared trap block. F049/F070/T-C3 remain carried/not met, F083 and F090 remain open; `waist-general-inline` remains blocked on the bootstrap/self-hosting decision. No timing threshold or CI timing assertion is added.

### Assertion-correction provenance

Architect direction on `waist-checked-range` authorized bounded assertion corrections because the injected string-prelude `talmaStrCopy` is itself a top-level literal-136 guard `TIf`, so its guard falls inside the bounded activation class (`(ior (icmpLt len 0) (icmpGt len 4294967287)) (exit 136)`). `tests/parent.py` pure_fallback and the `tests/restored.py` h2-digit-fuse/h2-wordlit-length/h2-digit-onepass provenance loops keep marker assertions (0/0) and output parity, keep function-level CLIF byte equality for every function except `talmaStrCopy`, and inside `talmaStrCopy` require the parent single `bor` + `brif` guard to become the child ordered primitive signed-comparison trap chain with identical comparison terms and the same shared exit-136 trap block (no other instruction difference). Positive and fire-on-fault arms reject a difference in another function, changed trap code, a removed comparison term, and a retained `bor` combined guard; the remaining seven pure_fallback fixtures keep byte equality.

The checked-bulk `bufSetRangeFrom` bulk-path guard count changed from 4 to 8 (positive per-path count `[8]`; the guard-removal mutant removes the entire first source guard chain and has mutant count `[5]`), and the views-bulk `bufFindByte` bulk-path guard count changed from 4 to 6 (positive `[6]`; mutant `[4]`). Both tests assert the mutant count is strictly below the positive count and below the updated threshold, retain the zero-length-branch check, and still reject the mutant through the CLIF block-graph arm.

A second bounded amendment adds `tests/legacy.py` and `tests/behavior.py`: the prelude transition check is factored into one shared helper in `tests/behavior.py` and called from `tests/parent.py`, `tests/restored.py`, and `tests/legacy.py`. `tests/legacy.py` U9 uses it for `view_only.talma` while keeping behavior/output checks, prelude function assertions, `view_nontrigger.talma` byte equality, and the existing U9 injection fire-on-fault arm.

The label/validator amendment leaves measured artifacts unchanged. Full `bash tests/check.sh` passes in 160 s: behavior 52 positive / 112 fault, legacy 28/31, parent 83/140 (including the prelude transition positive and four fault arms), restored 624/174 (including `waist-checked-range` 22/6), strings-model 6/3, structural 18/97, total 811 positive and 557 fault. Goal-outcomes validator arms reject wrong safe product status, wrong safe C-reference status, T-W5 `beat both`, `met`, and wrong ratios.

## Workload Callgrind preflight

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
| T-W1 | - | - | not met | raw | literal_search, 256000000 (buffer bytes) | 0.098745 | 0.094430 | 0.067595 | 0.071019 (raw Rust) | 1.05x | 1.46x | 1.39x | - |
| T-W2 | - | - | not met | raw | dir_walk, 16384 (generated files) | 0.013086 | 0.009987 | 0.009781 | 0.011727 (raw Rust) | 1.31x | 1.34x | 1.12x | - |
| T-W3 | - | - | not met | raw | json_filter, 1600000 (JSON records) | 0.052248 | 0.072060 | 0.046174 | 0.044538 (raw Rust) | 0.73x | 1.13x | 1.17x | - |
| T-W4 | - | - | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.091781 | 0.095885 | 0.096090 | 0.096201 (raw Rust) | 0.96x | 0.96x | 0.95x | - |
| T-W5 | - | - | semi-met (provisional pending a quiet-host confirmation) | raw | sort_map, 3200000 (i64 elements) | 0.180259 | 0.259253 | 0.248444 | 0.180510 (raw Rust) | 0.70x | 0.73x | 1.00x | - |
| S-W1 | ahead | 0.46x | beat both | safe | literal_search, 256000000 (buffer bytes) | 0.041091 | 0.094430 | 0.067595 | 0.088539 (safe Rust) | 0.44x | 0.61x | 0.46x | Safe Talma/raw Talma 0.42x; Safe Rust/raw Rust 1.25x |
| S-W2 | ahead | 0.81x | not met | safe | dir_walk, 16384 (generated files) | 0.010509 | 0.009987 | 0.009781 | 0.012965 (safe Rust) | 1.05x | 1.07x | 0.81x | Safe Talma/raw Talma 0.80x; Safe Rust/raw Rust 1.11x |
| S-W3 | behind | 1.99x | not met | safe | json_filter, 1600000 (JSON records) | 0.118152 | 0.072060 | 0.046174 | 0.059407 (safe Rust) | 1.64x | 2.56x | 1.99x | Safe Talma/raw Talma 2.26x; Safe Rust/raw Rust 1.33x |
| S-W4 | parity | 1.00x | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.102159 | 0.095885 | 0.096090 | 0.102637 (safe Rust) | 1.07x | 1.06x | 1.00x | Safe Talma/raw Talma 1.11x; Safe Rust/raw Rust 1.07x |
| S-W5 | behind | 1.29x | not met | safe | sort_map, 3200000 (i64 elements) | 0.349602 | 0.259253 | 0.248444 | 0.270932 (safe Rust) | 1.35x | 1.41x | 1.29x | Safe Talma/raw Talma 1.94x; Safe Rust/raw Rust 1.50x |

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
