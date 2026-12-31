# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1948549 bytes, sha256 `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.225063 s (min 0.220330 s, max 0.242436 s, population variance 3.733e-05), peak RSS 161692 KiB, interposer malloc/free/live/requested bytes 3564134/41464/3522670/125555456. Scaling medians: single-file single M=250=0.004811 s, single M=500=0.009219 s, single M=1000=0.018359 s; modules modules K=10 per=25=0.004898 s, modules K=20 per=25=0.009031 s, modules K=40 per=25=0.018455 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.225063 |
| self-compile peak RSS (KiB) | 161692 |
| self-compile malloc count | 3564134 |
| self-compile free count | 41464 |
| self-compile live count | 3522670 |
| self-compile requested bytes | 125555456 |
| single M=250 median (s) | 0.004811 |
| single M=500 median (s) | 0.009219 |
| single M=1000 median (s) | 0.018359 |
| modules K=10 per=25 median (s) | 0.004898 |
| modules K=20 per=25 median (s) | 0.009031 |
| modules K=40 per=25 median (s) | 0.018455 |
| seed | `current/frozen.clif` (1948549 bytes, sha256 `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab`) |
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
| seed size | 1948549 bytes |
| seed sha256 | `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 2.96 2.23 1.82 2/4673 355 |
| cpu frequency | 5408.683 MHz |
| empty-process floor | 0.000910 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` |
| parent source | /tmp/talma-borrowiYrVrS/parent/current/src/compiler.talma |
| parent lib | /tmp/talma-borrowiYrVrS/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-7wf0htt5/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3437395655 | 3440433331 | 3037676 | +0.0884% | `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab` | `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab` |
| single M=250 | 69384023 | 69418777 | 34754 | +0.0501% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 143428881 | 143492953 | 64072 | +0.0447% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 304646128 | 304769154 | 123026 | +0.0404% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 62278647 | 62313869 | 35222 | +0.0566% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 131420481 | 131486000 | 65519 | +0.0499% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 279918704 | 280043713 | 125009 | +0.0447% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.220330 | 0.225063 | 0.242436 | 3.733e-05 | 1948549 | `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 161692 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3564134 free=41464 live=3522670 requested_bytes=125555456`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 161692 |
| malloc count | 3564134 |
| free count | 41464 |
| live count | 3522670 |
| requested bytes | 125555456 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004546 | 0.004811 | 0.005218 | 3.706e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008963 | 0.009219 | 0.009686 | 4.683e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.92x |
| single M=1000 | 1000 | 0.018209 | 0.018359 | 0.018651 | 1.812e-08 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 1.99x |

Step median ratios: single M=250->single M=500: 1.92x; single M=500->single M=1000: 1.99x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004775 | 0.004898 | 0.005145 | 1.296e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008736 | 0.009031 | 0.009345 | 4.388e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.84x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017499 | 0.018455 | 0.019177 | 2.886e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.04x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.84x; modules K=20 per=25->modules K=40 per=25: 2.04x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1948549 bytes, sha256 `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000939, 0.000924, 0.001062, 0.000970, 0.000918, 0.000919, 0.000910, 0.001010, 0.000946 | 0.000910 | 0.000939 | 0.001062 | 2.298e-09 |
| self-compile | child | 0.242436, 0.227965, 0.227498, 0.220330, 0.221782, 0.224511, 0.223137, 0.225063, 0.225401 | 0.220330 | 0.225063 | 0.242436 | 3.733e-05 |
| self-compile | parent | 0.198481, 0.204867, 0.200158, 0.200580, 0.208292, 0.201248, 0.203563, 0.205708, 0.198451 | 0.198451 | 0.201248 | 0.208292 | 1.041e-05 |
| controlled-input self-compile | child | 0.242436, 0.227965, 0.227498, 0.220330, 0.221782, 0.224511, 0.223137, 0.225063, 0.225401 | 0.220330 | 0.225063 | 0.242436 | 3.733e-05 |
| controlled-input self-compile | parent | 0.229154, 0.222152, 0.223398, 0.234621, 0.225256, 0.227569, 0.223264, 0.233083, 0.222393 | 0.222152 | 0.225256 | 0.234621 | 1.936e-05 |
| single M=250 | child | 0.004710, 0.005218, 0.004979, 0.004823, 0.004709, 0.004589, 0.004546, 0.004826, 0.004811 | 0.004546 | 0.004811 | 0.005218 | 3.706e-08 |
| single M=250 | parent | 0.004577, 0.004798, 0.004552, 0.004535, 0.004692, 0.004651, 0.004506, 0.004970, 0.004985 | 0.004506 | 0.004651 | 0.004985 | 2.977e-08 |
| single M=500 | child | 0.008963, 0.009409, 0.009260, 0.009304, 0.009108, 0.009002, 0.009036, 0.009219, 0.009686 | 0.008963 | 0.009219 | 0.009686 | 4.683e-08 |
| single M=500 | parent | 0.008935, 0.009371, 0.009143, 0.009367, 0.009119, 0.008983, 0.008961, 0.009550, 0.009226 | 0.008935 | 0.009143 | 0.009550 | 4.025e-08 |
| single M=1000 | child | 0.018363, 0.018209, 0.018535, 0.018380, 0.018227, 0.018359, 0.018651, 0.018358, 0.018269 | 0.018209 | 0.018359 | 0.018651 | 1.812e-08 |
| single M=1000 | parent | 0.018981, 0.017893, 0.019239, 0.018564, 0.018783, 0.018483, 0.018391, 0.018781, 0.018939 | 0.017893 | 0.018781 | 0.019239 | 1.384e-07 |
| modules K=10 per=25 | child | 0.004971, 0.005145, 0.004898, 0.004785, 0.005066, 0.004895, 0.004946, 0.004878, 0.004775 | 0.004775 | 0.004898 | 0.005145 | 1.296e-08 |
| modules K=10 per=25 | parent | 0.005079, 0.004787, 0.004820, 0.004780, 0.004815, 0.004848, 0.004941, 0.005363, 0.005065 | 0.004780 | 0.004848 | 0.005363 | 3.347e-08 |
| modules K=20 per=25 | child | 0.009031, 0.009206, 0.008747, 0.009345, 0.009144, 0.008775, 0.008736, 0.009091, 0.008860 | 0.008736 | 0.009031 | 0.009345 | 4.388e-08 |
| modules K=20 per=25 | parent | 0.009339, 0.009016, 0.008385, 0.010257, 0.009851, 0.009226, 0.009073, 0.008821, 0.008729 | 0.008385 | 0.009073 | 0.010257 | 2.933e-07 |
| modules K=40 per=25 | child | 0.018632, 0.018289, 0.019124, 0.018020, 0.019177, 0.017499, 0.019103, 0.018201, 0.018455 | 0.017499 | 0.018455 | 0.019177 | 2.886e-07 |
| modules K=40 per=25 | parent | 0.017706, 0.018143, 0.018768, 0.018773, 0.018334, 0.019110, 0.018026, 0.018260, 0.017675 | 0.017675 | 0.018260 | 0.019110 | 2.160e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`), parent source `/tmp/talma-borrowiYrVrS/parent/current/src/compiler.talma`, parent lib `/tmp/talma-borrowiYrVrS/parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.201248 | 0.225063 | 0.023815 | +11.83% |
| controlled-input self-compile median wall time (s) | 0.225256 | 0.225063 | -0.000193 | -0.09% |
| self-compile peak RSS (KiB) | 146716 | 161692 | 14976 | +10.21% |
| own-source compiler source bytes | 879850 | 943251 | 63401 | +7.21% |
| own-source CLIF bytes | 1759195 | 1948549 | 189354 | +10.76% |
| compiler .text bytes | 369111 | 414247 | 45136 | +12.23% |
| self-compile malloc | 3249870 | 3564134 | 314264 | +9.67% |
| self-compile free | 39049 | 41464 | 2415 | +6.18% |
| self-compile live | 3210821 | 3522670 | 311849 | +9.71% |
| self-compile requested_bytes | 115466056 | 125555456 | 10089400 | +8.74% |
| single M=250 median (s) | 0.004651 | 0.004811 | 0.000160 | +3.44% |
| single M=500 median (s) | 0.009143 | 0.009219 | 0.000076 | +0.83% |
| single M=1000 median (s) | 0.018781 | 0.018359 | -0.000422 | -2.25% |
| modules K=10 per=25 median (s) | 0.004848 | 0.004898 | 0.000050 | +1.03% |
| modules K=20 per=25 median (s) | 0.009073 | 0.009031 | -0.000042 | -0.46% |
| modules K=40 per=25 median (s) | 0.018260 | 0.018455 | 0.000195 | +1.07% |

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
| literal_search | 256000000 (buffer bytes) | 0.099149 | 0.231071 | 0.091966 | 0.065861 | 0.069505 | 0.43x | 1.08x | 1.51x | 1.43x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010135 | 0.009792 | 0.009791 | 0.009861 | 0.011262 | 1.04x | 1.04x | 1.03x | 0.90x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051452 | 0.243753 | 0.070322 | 0.045357 | 0.043966 | 0.21x | 0.73x | 1.13x | 1.17x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.081411 | 0.168077 | 0.091157 | 0.091008 | 0.091787 | 0.48x | 0.89x | 0.89x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.194208 | 0.423669 | 0.265021 | 0.243304 | 0.163352 | 0.46x | 0.73x | 0.80x | 1.19x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1948549 bytes, sha256 `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| collections root | `collections/lib` |
| collections tree sha256 | `76c4558e4fc86fe8b4003faebb56812421ee2372a6e58c8c603d9d0f5694f2ac` |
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
| host loadavg | 1.26 1.90 1.75 1/4652 664 |
| cpu frequency | 5517.836 MHz |
| instrument floor | 0.000809 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-borrowiYrVrS/parent/stdlib/lib` |
| parent stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
| parent collections root | `/tmp/talma-borrowiYrVrS/parent/collections/lib` |
| parent collections tree sha256 | `76c4558e4fc86fe8b4003faebb56812421ee2372a6e58c8c603d9d0f5694f2ac` |
| parent workload root | `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` |
| expr_interp | parent | `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006838 | 0.007094 | 0.007708 | 8.526e-08 | 0.014950 | 0.015351 | 0.016099 | 1.063e-07 | 0.006493 | 0.006537 | 0.007252 | 6.926e-08 | 0.004867 | 0.005087 | 0.005650 | 8.014e-08 | 0.005099 | 0.005124 | 0.005934 | 6.521e-08 | 0.46x | 1.09x | 1.39x | 1.38x |
| 64000000 | 0.023922 | 0.025363 | 0.026415 | 4.131e-07 | 0.056824 | 0.058558 | 0.060741 | 1.230e-06 | 0.023067 | 0.023971 | 0.025689 | 5.541e-07 | 0.016045 | 0.016852 | 0.018014 | 4.704e-07 | 0.017123 | 0.017820 | 0.019461 | 4.591e-07 | 0.43x | 1.06x | 1.51x | 1.42x |
| 256000000 | 0.098044 | 0.099149 | 0.100617 | 7.914e-07 | 0.223160 | 0.231071 | 0.234755 | 1.906e-05 | 0.091293 | 0.091966 | 0.097804 | 5.327e-06 | 0.065148 | 0.065861 | 0.067603 | 4.695e-07 | 0.068220 | 0.069505 | 0.073444 | 2.486e-06 | 0.43x | 1.08x | 1.51x | 1.43x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001610 | 0.001639 | 0.002117 | 2.318e-08 | 0.001573 | 0.001586 | 0.001629 | 3.308e-10 | 0.001560 | 0.001571 | 0.001590 | 7.111e-11 | 0.001563 | 0.001659 | 0.001763 | 5.382e-09 | 0.001751 | 0.001763 | 0.001820 | 4.791e-10 | 1.03x | 1.04x | 0.99x | 0.93x |
| 4096 | 0.003138 | 0.003250 | 0.004187 | 9.060e-08 | 0.003077 | 0.003236 | 0.003467 | 9.038e-09 | 0.003182 | 0.003263 | 0.004781 | 2.935e-07 | 0.003108 | 0.003255 | 0.003732 | 2.875e-08 | 0.003613 | 0.003657 | 0.003781 | 2.562e-09 | 1.00x | 1.00x | 1.00x | 0.89x |
| 16384 | 0.009897 | 0.010135 | 0.014138 | 2.006e-06 | 0.009612 | 0.009792 | 0.011003 | 1.754e-07 | 0.009650 | 0.009791 | 0.010326 | 3.553e-08 | 0.009791 | 0.009861 | 0.010430 | 3.488e-08 | 0.011170 | 0.011262 | 0.011539 | 1.123e-08 | 1.04x | 1.04x | 1.03x | 0.90x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003735 | 0.003896 | 0.004172 | 1.605e-08 | 0.015959 | 0.016079 | 0.016227 | 6.063e-09 | 0.005011 | 0.005159 | 0.005535 | 2.742e-08 | 0.003501 | 0.003606 | 0.003829 | 1.222e-08 | 0.003512 | 0.003560 | 0.004141 | 5.488e-08 | 0.24x | 0.76x | 1.08x | 1.09x |
| 400000 | 0.012979 | 0.013502 | 0.013956 | 9.311e-08 | 0.060962 | 0.062091 | 0.062609 | 3.545e-07 | 0.017958 | 0.018098 | 0.018702 | 4.574e-08 | 0.011393 | 0.011483 | 0.012017 | 4.242e-08 | 0.011272 | 0.011675 | 0.012725 | 1.412e-07 | 0.22x | 0.75x | 1.18x | 1.16x |
| 1600000 | 0.050719 | 0.051452 | 0.053200 | 7.737e-07 | 0.242348 | 0.243753 | 0.246492 | 1.498e-06 | 0.069838 | 0.070322 | 0.071911 | 3.363e-07 | 0.044275 | 0.045357 | 0.046388 | 4.409e-07 | 0.043232 | 0.043966 | 0.044621 | 1.766e-07 | 0.21x | 0.73x | 1.13x | 1.17x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005382 | 0.005936 | 0.007226 | 4.054e-07 | 0.011028 | 0.011496 | 0.012570 | 2.064e-07 | 0.005891 | 0.006237 | 0.006986 | 1.563e-07 | 0.005907 | 0.005991 | 0.006757 | 7.670e-08 | 0.005990 | 0.006068 | 0.007011 | 9.148e-08 | 0.52x | 0.95x | 0.99x | 0.98x |
| 2000000 | 0.019429 | 0.019850 | 0.021294 | 3.180e-07 | 0.042019 | 0.042514 | 0.043186 | 1.056e-07 | 0.021577 | 0.023350 | 0.026000 | 1.255e-06 | 0.021778 | 0.022912 | 0.024450 | 6.724e-07 | 0.021816 | 0.023516 | 0.025106 | 8.667e-07 | 0.47x | 0.85x | 0.87x | 0.84x |
| 8000000 | 0.080276 | 0.081411 | 0.082120 | 3.037e-07 | 0.167369 | 0.168077 | 0.169383 | 3.227e-07 | 0.090389 | 0.091157 | 0.094007 | 1.430e-06 | 0.089364 | 0.091008 | 0.093687 | 1.472e-06 | 0.090644 | 0.091787 | 0.094218 | 9.627e-07 | 0.48x | 0.89x | 0.89x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008119 | 0.008996 | 0.009334 | 2.083e-07 | 0.019991 | 0.020502 | 0.020791 | 5.287e-08 | 0.013258 | 0.013512 | 0.013615 | 1.691e-08 | 0.012322 | 0.012773 | 0.012948 | 4.095e-08 | 0.007182 | 0.007387 | 0.007921 | 6.251e-08 | 0.44x | 0.67x | 0.70x | 1.22x |
| 800000 | 0.034616 | 0.035463 | 0.039144 | 2.523e-06 | 0.086686 | 0.087385 | 0.090884 | 2.350e-06 | 0.055925 | 0.056909 | 0.059713 | 1.035e-06 | 0.051412 | 0.052034 | 0.053815 | 7.994e-07 | 0.031120 | 0.032550 | 0.033871 | 1.032e-06 | 0.41x | 0.62x | 0.68x | 1.09x |
| 3200000 | 0.174547 | 0.194208 | 0.199897 | 9.482e-05 | 0.415285 | 0.423669 | 0.443242 | 8.386e-05 | 0.260050 | 0.265021 | 0.278007 | 2.683e-05 | 0.238166 | 0.243304 | 0.249342 | 1.555e-05 | 0.159341 | 0.163352 | 0.172370 | 1.823e-05 | 0.46x | 0.73x | 0.80x | 1.19x |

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
| empty-process floor | control | control | 0.000967, 0.000949, 0.000962, 0.001021, 0.000809, 0.000939, 0.000945, 0.001131, 0.001028 | 0.000809 | 0.000962 | 0.001131 | 6.651e-09 |
| literal_search | 16000000 | talma | 0.007421, 0.007187, 0.007571, 0.006969, 0.006949, 0.006838, 0.007094, 0.006944, 0.007708 | 0.006838 | 0.007094 | 0.007708 | 8.526e-08 |
| literal_search | 16000000 | talma-parent | 0.006634, 0.007553, 0.007367, 0.007044, 0.007191, 0.007758, 0.006964, 0.006806, 0.007283 | 0.006634 | 0.007191 | 0.007758 | 1.136e-07 |
| literal_search | 16000000 | c0 | 0.016099, 0.014950, 0.015366, 0.014999, 0.015351, 0.015326, 0.015653, 0.015243, 0.015494 | 0.014950 | 0.015351 | 0.016099 | 1.063e-07 |
| literal_search | 16000000 | c2 | 0.006517, 0.006522, 0.006493, 0.006754, 0.007252, 0.006537, 0.006537, 0.006532, 0.007057 | 0.006493 | 0.006537 | 0.007252 | 6.926e-08 |
| literal_search | 16000000 | clang | 0.005594, 0.004867, 0.005088, 0.005301, 0.004955, 0.004871, 0.004932, 0.005087, 0.005650 | 0.004867 | 0.005087 | 0.005650 | 8.014e-08 |
| literal_search | 16000000 | rust | 0.005134, 0.005114, 0.005263, 0.005934, 0.005354, 0.005105, 0.005099, 0.005122, 0.005124 | 0.005099 | 0.005124 | 0.005934 | 6.521e-08 |
| literal_search | 64000000 | talma | 0.024993, 0.024889, 0.025658, 0.025572, 0.026415, 0.025624, 0.025363, 0.023922, 0.025350 | 0.023922 | 0.025363 | 0.026415 | 4.131e-07 |
| literal_search | 64000000 | talma-parent | 0.025162, 0.026076, 0.025525, 0.025282, 0.025050, 0.025246, 0.024153, 0.024971, 0.025515 | 0.024153 | 0.025246 | 0.026076 | 2.389e-07 |
| literal_search | 64000000 | c0 | 0.059557, 0.058913, 0.058462, 0.060741, 0.056824, 0.058489, 0.058558, 0.057702, 0.059957 | 0.056824 | 0.058558 | 0.060741 | 1.230e-06 |
| literal_search | 64000000 | c2 | 0.023630, 0.024179, 0.023971, 0.024663, 0.025689, 0.024951, 0.023867, 0.023732, 0.023067 | 0.023067 | 0.023971 | 0.025689 | 5.541e-07 |
| literal_search | 64000000 | clang | 0.017053, 0.016693, 0.016045, 0.016394, 0.016852, 0.017848, 0.017786, 0.018014, 0.016314 | 0.016045 | 0.016852 | 0.018014 | 4.704e-07 |
| literal_search | 64000000 | rust | 0.017719, 0.019461, 0.017567, 0.017725, 0.018127, 0.018927, 0.017820, 0.017123, 0.017978 | 0.017123 | 0.017820 | 0.019461 | 4.591e-07 |
| literal_search | 256000000 | talma | 0.099772, 0.099655, 0.100133, 0.098192, 0.100617, 0.098825, 0.098093, 0.099149, 0.098044 | 0.098044 | 0.099149 | 0.100617 | 7.914e-07 |
| literal_search | 256000000 | talma-parent | 0.101681, 0.097741, 0.096394, 0.098622, 0.097916, 0.098686, 0.096118, 0.096880, 0.097262 | 0.096118 | 0.097741 | 0.101681 | 2.483e-06 |
| literal_search | 256000000 | c0 | 0.224516, 0.224177, 0.232941, 0.234755, 0.231682, 0.231071, 0.223160, 0.231675, 0.223709 | 0.223160 | 0.231071 | 0.234755 | 1.906e-05 |
| literal_search | 256000000 | c2 | 0.091293, 0.091524, 0.091706, 0.091966, 0.092142, 0.092048, 0.091866, 0.096755, 0.097804 | 0.091293 | 0.091966 | 0.097804 | 5.327e-06 |
| literal_search | 256000000 | clang | 0.065802, 0.065843, 0.065148, 0.065861, 0.066261, 0.065639, 0.065876, 0.066848, 0.067603 | 0.065148 | 0.065861 | 0.067603 | 4.695e-07 |
| literal_search | 256000000 | rust | 0.069505, 0.071081, 0.068220, 0.068705, 0.068826, 0.068728, 0.073444, 0.070996, 0.070518 | 0.068220 | 0.069505 | 0.073444 | 2.486e-06 |
| dir_walk | 1024 | talma | 0.001703, 0.002117, 0.001762, 0.001628, 0.001610, 0.001617, 0.001717, 0.001639, 0.001611 | 0.001610 | 0.001639 | 0.002117 | 2.318e-08 |
| dir_walk | 1024 | talma-parent | 0.001627, 0.001594, 0.001598, 0.001577, 0.001601, 0.001584, 0.001577, 0.001630, 0.001579 | 0.001577 | 0.001594 | 0.001630 | 3.671e-10 |
| dir_walk | 1024 | c0 | 0.001586, 0.001619, 0.001603, 0.001586, 0.001584, 0.001629, 0.001590, 0.001573, 0.001575 | 0.001573 | 0.001586 | 0.001629 | 3.308e-10 |
| dir_walk | 1024 | c2 | 0.001576, 0.001571, 0.001567, 0.001569, 0.001567, 0.001572, 0.001560, 0.001590, 0.001582 | 0.001560 | 0.001571 | 0.001590 | 7.111e-11 |
| dir_walk | 1024 | clang | 0.001565, 0.001763, 0.001592, 0.001760, 0.001616, 0.001563, 0.001676, 0.001712, 0.001659 | 0.001563 | 0.001659 | 0.001763 | 5.382e-09 |
| dir_walk | 1024 | rust | 0.001787, 0.001752, 0.001761, 0.001751, 0.001820, 0.001777, 0.001763, 0.001754, 0.001792 | 0.001751 | 0.001763 | 0.001820 | 4.791e-10 |
| dir_walk | 4096 | talma | 0.003461, 0.003251, 0.003245, 0.003238, 0.003281, 0.004187, 0.003138, 0.003242, 0.003250 | 0.003138 | 0.003250 | 0.004187 | 9.060e-08 |
| dir_walk | 4096 | talma-parent | 0.003005, 0.003114, 0.003436, 0.003239, 0.003263, 0.003235, 0.003293, 0.003213, 0.003215 | 0.003005 | 0.003235 | 0.003436 | 1.243e-08 |
| dir_walk | 4096 | c0 | 0.003217, 0.003258, 0.003236, 0.003467, 0.003077, 0.003223, 0.003283, 0.003220, 0.003266 | 0.003077 | 0.003236 | 0.003467 | 9.038e-09 |
| dir_walk | 4096 | c2 | 0.003263, 0.004200, 0.003798, 0.004781, 0.003192, 0.003182, 0.003352, 0.003188, 0.003189 | 0.003182 | 0.003263 | 0.004781 | 2.935e-07 |
| dir_walk | 4096 | clang | 0.003360, 0.003205, 0.003732, 0.003108, 0.003266, 0.003365, 0.003202, 0.003255, 0.003225 | 0.003108 | 0.003255 | 0.003732 | 2.875e-08 |
| dir_walk | 4096 | rust | 0.003640, 0.003700, 0.003781, 0.003621, 0.003613, 0.003706, 0.003657, 0.003646, 0.003708 | 0.003613 | 0.003657 | 0.003781 | 2.562e-09 |
| dir_walk | 16384 | talma | 0.012866, 0.014138, 0.010135, 0.010709, 0.010086, 0.010730, 0.010053, 0.009897, 0.010060 | 0.009897 | 0.010135 | 0.014138 | 2.006e-06 |
| dir_walk | 16384 | talma-parent | 0.010232, 0.010149, 0.009956, 0.009988, 0.010312, 0.009972, 0.009932, 0.009915, 0.009841 | 0.009841 | 0.009972 | 0.010312 | 2.262e-08 |
| dir_walk | 16384 | c0 | 0.011003, 0.009720, 0.010052, 0.009612, 0.010397, 0.009741, 0.009832, 0.009792, 0.009787 | 0.009612 | 0.009792 | 0.011003 | 1.754e-07 |
| dir_walk | 16384 | c2 | 0.009791, 0.009696, 0.009747, 0.010326, 0.009650, 0.009791, 0.009729, 0.009799, 0.009882 | 0.009650 | 0.009791 | 0.010326 | 3.553e-08 |
| dir_walk | 16384 | clang | 0.009818, 0.009791, 0.009954, 0.010430, 0.009907, 0.009861, 0.009815, 0.009834, 0.009992 | 0.009791 | 0.009861 | 0.010430 | 3.488e-08 |
| dir_walk | 16384 | rust | 0.011195, 0.011247, 0.011278, 0.011297, 0.011239, 0.011539, 0.011262, 0.011391, 0.011170 | 0.011170 | 0.011262 | 0.011539 | 1.123e-08 |
| json_filter | 100000 | talma | 0.004067, 0.003896, 0.004172, 0.003840, 0.003735, 0.003788, 0.003925, 0.003924, 0.003890 | 0.003735 | 0.003896 | 0.004172 | 1.605e-08 |
| json_filter | 100000 | talma-parent | 0.004188, 0.003952, 0.003899, 0.003896, 0.004029, 0.004235, 0.004204, 0.003891, 0.003959 | 0.003891 | 0.003959 | 0.004235 | 1.809e-08 |
| json_filter | 100000 | c0 | 0.016227, 0.016107, 0.016134, 0.016045, 0.016079, 0.016197, 0.016060, 0.016044, 0.015959 | 0.015959 | 0.016079 | 0.016227 | 6.063e-09 |
| json_filter | 100000 | c2 | 0.005102, 0.005350, 0.005011, 0.005086, 0.005159, 0.005083, 0.005535, 0.005215, 0.005401 | 0.005011 | 0.005159 | 0.005535 | 2.742e-08 |
| json_filter | 100000 | clang | 0.003536, 0.003793, 0.003606, 0.003501, 0.003829, 0.003639, 0.003590, 0.003763, 0.003588 | 0.003501 | 0.003606 | 0.003829 | 1.222e-08 |
| json_filter | 100000 | rust | 0.004011, 0.004141, 0.003560, 0.003519, 0.003521, 0.003920, 0.003512, 0.003550, 0.003590 | 0.003512 | 0.003560 | 0.004141 | 5.488e-08 |
| json_filter | 400000 | talma | 0.013260, 0.013748, 0.013500, 0.013059, 0.013502, 0.013956, 0.013717, 0.013558, 0.012979 | 0.012979 | 0.013502 | 0.013956 | 9.311e-08 |
| json_filter | 400000 | talma-parent | 0.013564, 0.013177, 0.013153, 0.013279, 0.013399, 0.013508, 0.013005, 0.013040, 0.013347 | 0.013005 | 0.013279 | 0.013564 | 3.456e-08 |
| json_filter | 400000 | c0 | 0.062330, 0.061444, 0.061018, 0.061153, 0.062609, 0.060962, 0.062271, 0.062091, 0.062108 | 0.060962 | 0.062091 | 0.062609 | 3.545e-07 |
| json_filter | 400000 | c2 | 0.018702, 0.017958, 0.018098, 0.018099, 0.018014, 0.018278, 0.018021, 0.018179, 0.018038 | 0.017958 | 0.018098 | 0.018702 | 4.574e-08 |
| json_filter | 400000 | clang | 0.011474, 0.012017, 0.011797, 0.011393, 0.011415, 0.011483, 0.011492, 0.011479, 0.011791 | 0.011393 | 0.011483 | 0.012017 | 4.242e-08 |
| json_filter | 400000 | rust | 0.011681, 0.011611, 0.012725, 0.011856, 0.011675, 0.011742, 0.011556, 0.011636, 0.011272 | 0.011272 | 0.011675 | 0.012725 | 1.412e-07 |
| json_filter | 1600000 | talma | 0.050835, 0.051041, 0.051452, 0.051702, 0.050719, 0.052608, 0.053200, 0.051073, 0.052837 | 0.050719 | 0.051452 | 0.053200 | 7.737e-07 |
| json_filter | 1600000 | talma-parent | 0.051006, 0.050752, 0.050779, 0.051180, 0.051839, 0.051114, 0.051270, 0.050480, 0.050776 | 0.050480 | 0.051006 | 0.051839 | 1.388e-07 |
| json_filter | 1600000 | c0 | 0.245494, 0.243753, 0.243862, 0.242599, 0.243722, 0.242348, 0.243563, 0.246492, 0.243953 | 0.242348 | 0.243753 | 0.246492 | 1.498e-06 |
| json_filter | 1600000 | c2 | 0.070874, 0.069838, 0.070064, 0.070795, 0.070318, 0.070322, 0.070161, 0.071911, 0.070645 | 0.069838 | 0.070322 | 0.071911 | 3.363e-07 |
| json_filter | 1600000 | clang | 0.044275, 0.045835, 0.045408, 0.045822, 0.044357, 0.046388, 0.045357, 0.044859, 0.044993 | 0.044275 | 0.045357 | 0.046388 | 4.409e-07 |
| json_filter | 1600000 | rust | 0.043232, 0.043802, 0.043818, 0.044183, 0.044487, 0.043966, 0.044621, 0.043705, 0.044436 | 0.043232 | 0.043966 | 0.044621 | 1.766e-07 |
| expr_interp | 500000 | talma | 0.005936, 0.007226, 0.006930, 0.005426, 0.005387, 0.005382, 0.006275, 0.006171, 0.005678 | 0.005382 | 0.005936 | 0.007226 | 4.054e-07 |
| expr_interp | 500000 | talma-parent | 0.005396, 0.005608, 0.005442, 0.006515, 0.005635, 0.005799, 0.005396, 0.005568, 0.005664 | 0.005396 | 0.005608 | 0.006515 | 1.054e-07 |
| expr_interp | 500000 | c0 | 0.011589, 0.011580, 0.011055, 0.011480, 0.011496, 0.011028, 0.011879, 0.012570, 0.011121 | 0.011028 | 0.011496 | 0.012570 | 2.064e-07 |
| expr_interp | 500000 | c2 | 0.005898, 0.006414, 0.006779, 0.006986, 0.005945, 0.005891, 0.006096, 0.006750, 0.006237 | 0.005891 | 0.006237 | 0.006986 | 1.563e-07 |
| expr_interp | 500000 | clang | 0.005991, 0.006046, 0.005965, 0.006757, 0.005907, 0.006454, 0.006011, 0.005948, 0.005918 | 0.005907 | 0.005991 | 0.006757 | 7.670e-08 |
| expr_interp | 500000 | rust | 0.005990, 0.006000, 0.006012, 0.006044, 0.006219, 0.007011, 0.006251, 0.006159, 0.006068 | 0.005990 | 0.006068 | 0.007011 | 9.148e-08 |
| expr_interp | 2000000 | talma | 0.019850, 0.019846, 0.019544, 0.020598, 0.019678, 0.019429, 0.021294, 0.020268, 0.020409 | 0.019429 | 0.019850 | 0.021294 | 3.180e-07 |
| expr_interp | 2000000 | talma-parent | 0.020433, 0.020166, 0.020244, 0.021504, 0.019655, 0.021050, 0.023460, 0.021752, 0.020497 | 0.019655 | 0.020497 | 0.023460 | 1.169e-06 |
| expr_interp | 2000000 | c0 | 0.042019, 0.042324, 0.042514, 0.042578, 0.042565, 0.042677, 0.042081, 0.043186, 0.042487 | 0.042019 | 0.042514 | 0.043186 | 1.056e-07 |
| expr_interp | 2000000 | c2 | 0.023535, 0.023434, 0.026000, 0.023542, 0.023203, 0.023306, 0.022336, 0.021577, 0.023350 | 0.021577 | 0.023350 | 0.026000 | 1.255e-06 |
| expr_interp | 2000000 | clang | 0.022912, 0.023679, 0.021875, 0.024450, 0.023198, 0.022224, 0.022442, 0.022999, 0.021778 | 0.021778 | 0.022912 | 0.024450 | 6.724e-07 |
| expr_interp | 2000000 | rust | 0.025106, 0.024056, 0.023339, 0.023730, 0.024334, 0.021816, 0.023516, 0.022400, 0.023198 | 0.021816 | 0.023516 | 0.025106 | 8.667e-07 |
| expr_interp | 8000000 | talma | 0.081411, 0.081028, 0.082120, 0.081438, 0.080876, 0.081677, 0.080596, 0.081663, 0.080276 | 0.080276 | 0.081411 | 0.082120 | 3.037e-07 |
| expr_interp | 8000000 | talma-parent | 0.081746, 0.081634, 0.081908, 0.080977, 0.081529, 0.084169, 0.080613, 0.079463, 0.080576 | 0.079463 | 0.081529 | 0.084169 | 1.483e-06 |
| expr_interp | 8000000 | c0 | 0.168242, 0.168168, 0.168077, 0.169383, 0.167369, 0.167711, 0.167783, 0.168195, 0.167413 | 0.167369 | 0.168077 | 0.169383 | 3.227e-07 |
| expr_interp | 8000000 | c2 | 0.092680, 0.092563, 0.090519, 0.091067, 0.090815, 0.092846, 0.090389, 0.094007, 0.091157 | 0.090389 | 0.091157 | 0.094007 | 1.430e-06 |
| expr_interp | 8000000 | clang | 0.089721, 0.091008, 0.093687, 0.090137, 0.089364, 0.091635, 0.090645, 0.091546, 0.091376 | 0.089364 | 0.091008 | 0.093687 | 1.472e-06 |
| expr_interp | 8000000 | rust | 0.092367, 0.094218, 0.090644, 0.091713, 0.092235, 0.092101, 0.090822, 0.091521, 0.091787 | 0.090644 | 0.091787 | 0.094218 | 9.627e-07 |
| sort_map | 200000 | talma | 0.008137, 0.009133, 0.009085, 0.008190, 0.008119, 0.008996, 0.008523, 0.009032, 0.009334 | 0.008119 | 0.008996 | 0.009334 | 2.083e-07 |
| sort_map | 200000 | talma-parent | 0.008299, 0.008229, 0.008601, 0.008151, 0.008923, 0.008424, 0.009388, 0.008336, 0.008956 | 0.008151 | 0.008424 | 0.009388 | 1.535e-07 |
| sort_map | 200000 | c0 | 0.020502, 0.020486, 0.020696, 0.020602, 0.020216, 0.019991, 0.020431, 0.020558, 0.020791 | 0.019991 | 0.020502 | 0.020791 | 5.287e-08 |
| sort_map | 200000 | c2 | 0.013534, 0.013496, 0.013605, 0.013615, 0.013258, 0.013498, 0.013261, 0.013512, 0.013611 | 0.013258 | 0.013512 | 0.013615 | 1.691e-08 |
| sort_map | 200000 | clang | 0.012948, 0.012792, 0.012792, 0.012525, 0.012322, 0.012375, 0.012766, 0.012783, 0.012773 | 0.012322 | 0.012773 | 0.012948 | 4.095e-08 |
| sort_map | 200000 | rust | 0.007921, 0.007251, 0.007209, 0.007846, 0.007525, 0.007434, 0.007182, 0.007377, 0.007387 | 0.007182 | 0.007387 | 0.007921 | 6.251e-08 |
| sort_map | 800000 | talma | 0.035140, 0.034827, 0.038592, 0.039144, 0.035463, 0.035003, 0.034616, 0.036721, 0.036979 | 0.034616 | 0.035463 | 0.039144 | 2.523e-06 |
| sort_map | 800000 | talma-parent | 0.038177, 0.038261, 0.036470, 0.037446, 0.037628, 0.038980, 0.038280, 0.038890, 0.038666 | 0.036470 | 0.038261 | 0.038980 | 5.655e-07 |
| sort_map | 800000 | c0 | 0.086912, 0.087095, 0.086686, 0.086810, 0.090884, 0.089743, 0.087501, 0.090035, 0.087385 | 0.086686 | 0.087385 | 0.090884 | 2.350e-06 |
| sort_map | 800000 | c2 | 0.057671, 0.057238, 0.056739, 0.056909, 0.056324, 0.059713, 0.057179, 0.056903, 0.055925 | 0.055925 | 0.056909 | 0.059713 | 1.035e-06 |
| sort_map | 800000 | clang | 0.053358, 0.052034, 0.051412, 0.051609, 0.051540, 0.053216, 0.053269, 0.051769, 0.053815 | 0.051412 | 0.052034 | 0.053815 | 7.994e-07 |
| sort_map | 800000 | rust | 0.033871, 0.032146, 0.033374, 0.031246, 0.033160, 0.031120, 0.031170, 0.033426, 0.032550 | 0.031120 | 0.032550 | 0.033871 | 1.032e-06 |
| sort_map | 3200000 | talma | 0.178985, 0.194594, 0.199897, 0.199377, 0.194208, 0.174547, 0.192283, 0.174737, 0.195813 | 0.174547 | 0.194208 | 0.199897 | 9.482e-05 |
| sort_map | 3200000 | talma-parent | 0.194051, 0.182812, 0.195288, 0.177379, 0.213722, 0.201515, 0.179287, 0.184111, 0.193766 | 0.177379 | 0.193766 | 0.213722 | 1.221e-04 |
| sort_map | 3200000 | c0 | 0.428437, 0.418608, 0.432994, 0.423669, 0.421293, 0.417125, 0.415285, 0.443242, 0.437340 | 0.415285 | 0.423669 | 0.443242 | 8.386e-05 |
| sort_map | 3200000 | c2 | 0.264697, 0.278007, 0.264703, 0.269477, 0.269796, 0.273223, 0.265021, 0.264031, 0.260050 | 0.260050 | 0.265021 | 0.278007 | 2.683e-05 |
| sort_map | 3200000 | clang | 0.242740, 0.240643, 0.249342, 0.247173, 0.238166, 0.243304, 0.247351, 0.239486, 0.248736 | 0.238166 | 0.243304 | 0.249342 | 1.555e-05 |
| sort_map | 3200000 | rust | 0.168654, 0.159341, 0.168466, 0.160302, 0.160482, 0.161757, 0.172370, 0.163352, 0.163905 | 0.159341 | 0.163352 | 0.172370 | 1.823e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007191 | 0.007094 | -0.000097 | -1.35% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025246 | 0.025363 | 0.000117 | +0.46% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.097741 | 0.099149 | 0.001408 | +1.44% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001594 | 0.001639 | 0.000045 | +2.82% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003235 | 0.003250 | 0.000015 | +0.46% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009972 | 0.010135 | 0.000163 | +1.63% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003959 | 0.003896 | -0.000063 | -1.59% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013279 | 0.013502 | 0.000223 | +1.68% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051006 | 0.051452 | 0.000446 | +0.87% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005608 | 0.005936 | 0.000328 | +5.85% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020497 | 0.019850 | -0.000647 | -3.16% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081529 | 0.081411 | -0.000118 | -0.14% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008424 | 0.008996 | 0.000572 | +6.79% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038261 | 0.035463 | -0.002798 | -7.31% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.193766 | 0.194208 | 0.000442 | +0.23% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.58x; 64000000->256000000: 3.91x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.98x; 4096->16384: 3.12x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.47x; 400000->1600000: 3.81x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.34x; 2000000->8000000: 4.10x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 3.94x; 800000->3200000: 5.48x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251508 | 251760 | 251756 | 251764 | 252288 |
| dir_walk | 16384 | 20784 | 20784 | 20784 | 20784 | 20784 | 20792 |
| json_filter | 1600000 | 107300 | 107300 | 107860 | 107796 | 107856 | 108168 |
| expr_interp | 8000000 | 501508 | 501444 | 501764 | 501764 | 501764 | 502304 |
| sort_map | 3200000 | 26432 | 26508 | 27060 | 27064 | 26752 | 27308 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Binary sizes

Executable file sizes in bytes from the built binaries. Raw parent and raw child are the timed `talma-parent` and `talma` executables. Safe parent is built from the parent compiler, parent safe source, parent stdlib, parent collections, and parent assembler for size measurement only; it is not run in parity or timing, so safe timings remain child-only. Safe child is the timed `talma-safe` executable. Deltas are child minus parent.

| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 23736 | 23728 | -8 | 51048 | 51040 | -8 |
| dir_walk | 321920 | 321912 | -8 | 78536 | 78536 | 0 |
| json_filter | 28712 | 28704 | -8 | 51208 | 51200 | -8 |
| expr_interp | 23576 | 23568 | -8 | 46672 | 46672 | 0 |
| sort_map | 23592 | 23584 | -8 | 46944 | 46928 | -16 |

## Safe peers

Separate production safe-peer profile for the same five workloads and deterministic inputs: safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic Rust using `Vec`, slices, iterators, and standard collections with `#![forbid(unsafe_code)]`. C peers are unchanged and shared with the raw profile. The raw profile remains the compiler diagnostic; the safe profile is the product target.

## Safe peer conditions

| item | value |
|---|---|
| collections root | `collections/lib` |
| collections tree sha256 | `76c4558e4fc86fe8b4003faebb56812421ee2372a6e58c8c603d9d0f5694f2ac` |
| safe Talma include roots | `-I stdlib/lib -I collections/lib` |
| safe Rust flags | `-O` |
| safe output equality | raw stdout of talma-safe, rust-safe, talma, talma-parent, c0, c2, clang, and rust compared with `cmp` before timing (eight-way byte-equal) |
| profile contract | raw profile = raw unchecked kernels (gcc -O2, clang -O2, raw Rust rustc -O, raw Talma) is the compiler diagnostic; safe profile = safe idiomatic Talma and safe idiomatic Rust with C peers unchanged is the product target; safety tax = safe/raw median ratios |

## Safe source identity

| workload | language | source | sha256 |
|---|---|---|---|
| literal_search | talma-safe | `benchmarks/workloads/literal_search/safe/literal_search.talma` | `4d0aa238a20141bd5735b7f0a4637308c9f070b3c2db502ccd0a19f2573d656c` |
| literal_search | rust-safe | `benchmarks/workloads/literal_search/safe/literal_search.rs` | `4f6b33c3bf07dae8dc458113ab1bbfc267e2168f907ac992a08c9caea593924c` |
| literal_search | c-shared | `benchmarks/workloads/literal_search/literal_search.c` | `084c5c316bdf15ef3f0b84298be1b3ec91d2cb55b552a1ee2d1506ebf2ca2de9` |
| dir_walk | talma-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.talma` | `7cdaa040a86bdb95508c038b2e116ec915ff2851f75e1e18324a7343ebb4f202` |
| dir_walk | rust-safe | `benchmarks/workloads/dir_walk/safe/dir_walk.rs` | `75bdabafc865fdb7e65a7097629cdbac68b2f87a824edb05b36ac6f0969b7db6` |
| dir_walk | c-shared | `benchmarks/workloads/dir_walk/dir_walk.c` | `ed74f71ee4537ed5aeb66c057c260832f2e708b0ab2b7ee535c658d957e2c8f2` |
| json_filter | talma-safe | `benchmarks/workloads/json_filter/safe/json_filter.talma` | `ae1ed429cabf25990c3f281cd3205a002703f4daf46341d685972864894f6800` |
| json_filter | rust-safe | `benchmarks/workloads/json_filter/safe/json_filter.rs` | `5d7532dfb88edd2e39e3ebdf30565bfb5d6ba989ed02cea2b1319337adc16d8d` |
| json_filter | c-shared | `benchmarks/workloads/json_filter/json_filter.c` | `eb935560503fe948a259214abd2e327c408fa60fdac69efcf13799f2fdcbaa07` |
| expr_interp | talma-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.talma` | `4890a73bb4f767b09cf78006cbff9fcf86d7a6e43b1a611c115af21ab21cc2ec` |
| expr_interp | rust-safe | `benchmarks/workloads/expr_interp/safe/expr_interp.rs` | `2b6749a50821309abeaa55d619d75e84ee7f5ee14da6f6afd2c7c5baa8cdb187` |
| expr_interp | c-shared | `benchmarks/workloads/expr_interp/expr_interp.c` | `14708439d23245dec00b1bae7433e8787000775cc38757edf3441c76d9500669` |
| sort_map | talma-safe | `benchmarks/workloads/sort_map/safe/sort_map.talma` | `662188df8e811bac8781f9ba4d33bb64dc214cb445c213afc54eabbdd7cd62cc` |
| sort_map | rust-safe | `benchmarks/workloads/sort_map/safe/sort_map.rs` | `f0642c9ada6a25eb3ccbfd01081f9c87404451b2b633e256d393e1d3804bccff` |
| sort_map | c-shared | `benchmarks/workloads/sort_map/sort_map.c` | `8bb010d47dae978ea1b6a2733141045b084c1895afe7b8c586e38c9ded83a442` |

The parent tree contains all ten safe Talma and safe Rust sources, and none of those sources changed in this tier. C peers are shared unchanged with the raw profile.

## Safe at a glance

Single-host, single-session safe-profile measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians at the largest size; output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns are safe/raw median ratios.

| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.355812 | 0.084869 | 0.091966 | 0.065861 | 3.87x | 5.40x | 4.19x | 3.59x | 1.22x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010452 | 0.011379 | 0.009791 | 0.009861 | 1.07x | 1.06x | 0.92x | 1.03x | 1.01x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.154935 | 0.053909 | 0.070322 | 0.045357 | 2.20x | 3.42x | 2.87x | 3.01x | 1.23x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.363232 | 0.098948 | 0.091157 | 0.091008 | 3.98x | 3.99x | 3.67x | 4.46x | 1.08x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.347071 | 0.272714 | 0.265021 | 0.243304 | 1.31x | 1.43x | 1.27x | 1.79x | 1.67x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.023860 | 0.024135 | 0.024795 | 9.857e-08 | 0.006059 | 0.006389 | 0.007546 | 2.979e-07 | 3.69x | 4.74x | 3.78x | 3.40x | 1.25x |
| 64000000 | 0.089730 | 0.091301 | 0.093331 | 1.412e-06 | 0.021071 | 0.022150 | 0.022978 | 4.351e-07 | 3.81x | 5.42x | 4.12x | 3.60x | 1.24x |
| 256000000 | 0.354940 | 0.355812 | 0.361161 | 4.077e-06 | 0.082850 | 0.084869 | 0.096257 | 2.759e-05 | 3.87x | 5.40x | 4.19x | 3.59x | 1.22x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001630 | 0.001697 | 0.001953 | 8.155e-09 | 0.001755 | 0.001774 | 0.001892 | 2.174e-09 | 1.08x | 1.02x | 0.96x | 1.04x | 1.01x |
| 4096 | 0.003312 | 0.003396 | 0.003426 | 9.827e-10 | 0.003623 | 0.003691 | 0.003735 | 1.469e-09 | 1.04x | 1.04x | 0.92x | 1.04x | 1.01x |
| 16384 | 0.010304 | 0.010452 | 0.011161 | 6.058e-08 | 0.011240 | 0.011379 | 0.012341 | 1.068e-07 | 1.07x | 1.06x | 0.92x | 1.03x | 1.01x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.010248 | 0.010315 | 0.010826 | 2.882e-08 | 0.003990 | 0.004208 | 0.004466 | 1.456e-08 | 2.00x | 2.86x | 2.45x | 2.65x | 1.18x |
| 400000 | 0.038788 | 0.039077 | 0.044924 | 3.393e-06 | 0.013923 | 0.014190 | 0.014975 | 9.466e-08 | 2.16x | 3.40x | 2.75x | 2.89x | 1.22x |
| 1600000 | 0.154381 | 0.154935 | 0.158265 | 1.237e-06 | 0.053746 | 0.053909 | 0.054373 | 3.806e-08 | 2.20x | 3.42x | 2.87x | 3.01x | 1.23x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.023508 | 0.024078 | 0.024342 | 5.663e-08 | 0.006475 | 0.006969 | 0.008032 | 2.519e-07 | 3.86x | 4.02x | 3.46x | 4.06x | 1.15x |
| 2000000 | 0.090897 | 0.092080 | 0.093106 | 4.235e-07 | 0.024078 | 0.025068 | 0.027084 | 7.156e-07 | 3.94x | 4.02x | 3.67x | 4.64x | 1.07x |
| 8000000 | 0.361972 | 0.363232 | 0.363812 | 2.941e-07 | 0.096586 | 0.098948 | 0.099159 | 9.072e-07 | 3.98x | 3.99x | 3.67x | 4.46x | 1.08x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.010944 | 0.011533 | 0.013038 | 4.074e-07 | 0.012987 | 0.013594 | 0.013749 | 4.669e-08 | 0.85x | 0.90x | 0.85x | 1.28x | 1.84x |
| 800000 | 0.053766 | 0.058576 | 0.059508 | 5.446e-06 | 0.055623 | 0.056545 | 0.057856 | 4.523e-07 | 1.03x | 1.13x | 1.04x | 1.65x | 1.74x |
| 3200000 | 0.335309 | 0.347071 | 0.366642 | 1.050e-04 | 0.268390 | 0.272714 | 0.278214 | 8.394e-06 | 1.31x | 1.43x | 1.27x | 1.79x | 1.67x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.024687, 0.024044, 0.024008, 0.024501, 0.023860, 0.024502, 0.024795, 0.024100, 0.024135 | 0.023860 | 0.024135 | 0.024795 | 9.857e-08 |
| literal_search | 16000000 | rust-safe | 0.006059, 0.006125, 0.006389, 0.006590, 0.006650, 0.007546, 0.007510, 0.006271, 0.006063 | 0.006059 | 0.006389 | 0.007546 | 2.979e-07 |
| literal_search | 64000000 | talma-safe | 0.091697, 0.093331, 0.089740, 0.091126, 0.089730, 0.091301, 0.092603, 0.092647, 0.090869 | 0.089730 | 0.091301 | 0.093331 | 1.412e-06 |
| literal_search | 64000000 | rust-safe | 0.021715, 0.021246, 0.022978, 0.022726, 0.022150, 0.021447, 0.022424, 0.022656, 0.021071 | 0.021071 | 0.022150 | 0.022978 | 4.351e-07 |
| literal_search | 256000000 | talma-safe | 0.355868, 0.354940, 0.355259, 0.361161, 0.355624, 0.355459, 0.359316, 0.355857, 0.355812 | 0.354940 | 0.355812 | 0.361161 | 4.077e-06 |
| literal_search | 256000000 | rust-safe | 0.083089, 0.084029, 0.095015, 0.093916, 0.084869, 0.096257, 0.082850, 0.090094, 0.084024 | 0.082850 | 0.084869 | 0.096257 | 2.759e-05 |
| dir_walk | 1024 | talma-safe | 0.001697, 0.001692, 0.001759, 0.001688, 0.001630, 0.001803, 0.001953, 0.001728, 0.001671 | 0.001630 | 0.001697 | 0.001953 | 8.155e-09 |
| dir_walk | 1024 | rust-safe | 0.001766, 0.001770, 0.001756, 0.001795, 0.001860, 0.001892, 0.001828, 0.001774, 0.001755 | 0.001755 | 0.001774 | 0.001892 | 2.174e-09 |
| dir_walk | 4096 | talma-safe | 0.003377, 0.003382, 0.003396, 0.003426, 0.003415, 0.003411, 0.003401, 0.003393, 0.003312 | 0.003312 | 0.003396 | 0.003426 | 9.827e-10 |
| dir_walk | 4096 | rust-safe | 0.003720, 0.003640, 0.003623, 0.003731, 0.003682, 0.003651, 0.003735, 0.003703, 0.003691 | 0.003623 | 0.003691 | 0.003735 | 1.469e-09 |
| dir_walk | 16384 | talma-safe | 0.010437, 0.010633, 0.010555, 0.010365, 0.010347, 0.010304, 0.010634, 0.010452, 0.011161 | 0.010304 | 0.010452 | 0.011161 | 6.058e-08 |
| dir_walk | 16384 | rust-safe | 0.011379, 0.011240, 0.011395, 0.011658, 0.011282, 0.011346, 0.011254, 0.012341, 0.011565 | 0.011240 | 0.011379 | 0.012341 | 1.068e-07 |
| json_filter | 100000 | talma-safe | 0.010248, 0.010315, 0.010274, 0.010284, 0.010344, 0.010387, 0.010826, 0.010455, 0.010273 | 0.010248 | 0.010315 | 0.010826 | 2.882e-08 |
| json_filter | 100000 | rust-safe | 0.004284, 0.004173, 0.004245, 0.004208, 0.004280, 0.004145, 0.004466, 0.004183, 0.003990 | 0.003990 | 0.004208 | 0.004466 | 1.456e-08 |
| json_filter | 400000 | talma-safe | 0.038788, 0.044924, 0.039511, 0.039020, 0.039006, 0.039077, 0.039677, 0.039159, 0.038804 | 0.038788 | 0.039077 | 0.044924 | 3.393e-06 |
| json_filter | 400000 | rust-safe | 0.014438, 0.014161, 0.013923, 0.014975, 0.014040, 0.014221, 0.014453, 0.013954, 0.014190 | 0.013923 | 0.014190 | 0.014975 | 9.466e-08 |
| json_filter | 1600000 | talma-safe | 0.155503, 0.154381, 0.158265, 0.155391, 0.154935, 0.155264, 0.154933, 0.154537, 0.154527 | 0.154381 | 0.154935 | 0.158265 | 1.237e-06 |
| json_filter | 1600000 | rust-safe | 0.054373, 0.053960, 0.053774, 0.054200, 0.053882, 0.053825, 0.053746, 0.054048, 0.053909 | 0.053746 | 0.053909 | 0.054373 | 3.806e-08 |
| expr_interp | 500000 | talma-safe | 0.023950, 0.024342, 0.024109, 0.024078, 0.024279, 0.024186, 0.023885, 0.023508, 0.023897 | 0.023508 | 0.024078 | 0.024342 | 5.663e-08 |
| expr_interp | 500000 | rust-safe | 0.007166, 0.006919, 0.006969, 0.008032, 0.007533, 0.006490, 0.006486, 0.006475, 0.007316 | 0.006475 | 0.006969 | 0.008032 | 2.519e-07 |
| expr_interp | 2000000 | talma-safe | 0.091992, 0.090897, 0.092080, 0.092543, 0.092209, 0.091214, 0.091368, 0.092171, 0.093106 | 0.090897 | 0.092080 | 0.093106 | 4.235e-07 |
| expr_interp | 2000000 | rust-safe | 0.024986, 0.025372, 0.024426, 0.025068, 0.024527, 0.025900, 0.025151, 0.024078, 0.027084 | 0.024078 | 0.025068 | 0.027084 | 7.156e-07 |
| expr_interp | 8000000 | talma-safe | 0.363188, 0.363232, 0.363665, 0.363812, 0.363439, 0.362801, 0.361972, 0.363261, 0.362559 | 0.361972 | 0.363232 | 0.363812 | 2.941e-07 |
| expr_interp | 8000000 | rust-safe | 0.099049, 0.099159, 0.098948, 0.099067, 0.096975, 0.098962, 0.096586, 0.098501, 0.097472 | 0.096586 | 0.098948 | 0.099159 | 9.072e-07 |
| sort_map | 200000 | talma-safe | 0.013038, 0.012176, 0.011533, 0.011555, 0.012353, 0.011289, 0.010944, 0.011155, 0.011329 | 0.010944 | 0.011533 | 0.013038 | 4.074e-07 |
| sort_map | 200000 | rust-safe | 0.013608, 0.013449, 0.013749, 0.013621, 0.013659, 0.013594, 0.013527, 0.012987, 0.013323 | 0.012987 | 0.013594 | 0.013749 | 4.669e-08 |
| sort_map | 800000 | talma-safe | 0.053846, 0.054020, 0.053766, 0.057709, 0.058846, 0.058684, 0.059508, 0.059081, 0.058576 | 0.053766 | 0.058576 | 0.059508 | 5.446e-06 |
| sort_map | 800000 | rust-safe | 0.055910, 0.056628, 0.057856, 0.056247, 0.056545, 0.057141, 0.057080, 0.055943, 0.055623 | 0.055623 | 0.056545 | 0.057856 | 4.523e-07 |
| sort_map | 3200000 | talma-safe | 0.335309, 0.336722, 0.348212, 0.363815, 0.352178, 0.347071, 0.345299, 0.341953, 0.366642 | 0.335309 | 0.347071 | 0.366642 | 1.050e-04 |
| sort_map | 3200000 | rust-safe | 0.272714, 0.272845, 0.272829, 0.270835, 0.275513, 0.268390, 0.269349, 0.278214, 0.270462 | 0.268390 | 0.272714 | 0.278214 | 8.394e-06 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 268564 | 252348 | 251760 | 251756 | 251764 | 251508 | 252288 |
| dir_walk | 16384 | 20796 | 20796 | 20784 | 20784 | 20784 | 20784 | 20792 |
| json_filter | 1600000 | 107240 | 108140 | 107860 | 107796 | 107856 | 107300 | 108168 |
| expr_interp | 8000000 | 501516 | 502296 | 501764 | 501764 | 501764 | 501508 | 502304 |
| sort_map | 3200000 | 26512 | 27356 | 27060 | 27064 | 26752 | 26432 | 27308 |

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
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.099149 | 0.091966 | 0.065861 | 0.069505 (raw Rust) | 1.08x | 1.51x | 1.43x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.010135 | 0.009791 | 0.009861 | 0.011262 (raw Rust) | 1.04x | 1.03x | 0.90x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.051452 | 0.070322 | 0.045357 | 0.043966 (raw Rust) | 0.73x | 1.13x | 1.17x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.081411 | 0.091157 | 0.091008 | 0.091787 (raw Rust) | 0.89x | 0.89x | 0.89x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.194208 | 0.265021 | 0.243304 | 0.163352 (raw Rust) | 0.73x | 0.80x | 1.19x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.355812 | 0.091966 | 0.065861 | 0.084869 (safe Rust) | 3.87x | 5.40x | 4.19x | Safe Talma/raw Talma 3.59x; Safe Rust/raw Rust 1.22x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.010452 | 0.009791 | 0.009861 | 0.011379 (safe Rust) | 1.07x | 1.06x | 0.92x | Safe Talma/raw Talma 1.03x; Safe Rust/raw Rust 1.01x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.154935 | 0.070322 | 0.045357 | 0.053909 (safe Rust) | 2.20x | 3.42x | 2.87x | Safe Talma/raw Talma 3.01x; Safe Rust/raw Rust 1.23x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.363232 | 0.091157 | 0.091008 | 0.098948 (safe Rust) | 3.98x | 3.99x | 3.67x | Safe Talma/raw Talma 4.46x; Safe Rust/raw Rust 1.08x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.347071 | 0.265021 | 0.243304 | 0.272714 (safe Rust) | 1.31x | 1.43x | 1.27x | Safe Talma/raw Talma 1.79x; Safe Rust/raw Rust 1.67x |


## Workload Callgrind preflight

Tier `borrow-alias-rule` preflight at the smallest workload sizes with parent `tier/checked-bulk-api` and the child working tree. Parent materialized at `/tmp/talma-borrowiYrVrS/parent` from `git archive tier/checked-bulk-api current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-borrowiYrVrS/parent`; both sides use `assembler/target/release/talma_assembler` (assembler source unchanged).

Parent compiler was built from `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` (1,759,195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`); child compiler was built from `current/frozen.clif` (1,948,549 bytes, sha256 `cc91cb59dabb27ea522a22e435f81d8a46fb11c799cfe1cff58bb18fb799f2ab`) using the assembler binary above. Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-borrowiYrVrS/parent/stdlib/lib`, `/tmp/talma-borrowiYrVrS/parent/collections/lib`, and `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/borrow-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

Each binary was copied alone to the normalized executable pathname `/tmp/borrow-preflight/norm/workload` one side at a time. Each row ran twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/borrow-preflight/norm/workload <args>`; totals are the `PROGRAM TOTALS` row from `callgrind_annotate --threshold=100`. Args: `literal_search 16000000`, `dir_walk /tmp/borrow-preflight/tree_1024`, `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. Caps: `RLIMIT_AS=32000000000` bytes (`ulimit -v 31250000` KiB), 120 s wall cap, no CPU cap. Instrument limits: Callgrind measures guest `Ir` only, includes process startup and input generation, and Valgrind changes the execution environment; it is not a wall-time, cache, or RSS measurement, and one pass is deterministic only at the same normalized pathname. No timing threshold or CI assertion is added.

| workload | profile | size | parent Ir run 1 | parent Ir run 2 | child Ir run 1 | child Ir run 2 | delta Ir | relative | parent/child output sha256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | raw | 16000000 buffer bytes | 198,463,911 | 198,463,911 | 198,463,911 | 198,463,911 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | safe | 16000000 buffer bytes | 502,907,658 | 502,907,658 | 503,978,769 | 503,978,769 | 1,071,111 | +0.2130% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| dir_walk | raw | 1024 generated files | 811,781 | 811,781 | 811,781 | 811,781 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | safe | 1024 generated files | 1,613,568 | 1,613,568 | 1,513,268 | 1,513,268 | -100,300 | -6.2160% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| json_filter | raw | 100000 JSON records | 69,659,468 | 69,659,468 | 69,659,468 | 69,659,468 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | safe | 100000 JSON records | 494,172,040 | 494,172,040 | 291,042,961 | 291,042,961 | -203,129,079 | -41.1049% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| expr_interp | raw | 500000 8-instruction groups | 127,647,180 | 127,647,180 | 127,647,180 | 127,647,180 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | safe | 500000 8-instruction groups | 435,155,673 | 435,155,673 | 445,655,175 | 445,655,175 | 10,499,502 | +2.4128% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| sort_map | raw | 200000 i64 elements | 63,530,815 | 63,530,815 | 63,530,815 | 63,530,815 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | safe | 200000 i64 elements | 1,489,632,214 | 1,489,632,214 | 214,541,774 | 214,541,774 | -1,275,090,440 | -85.5977% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

## Safe-sort ownership breakdown

Self `Ir` and shares come from `callgrind_annotate --threshold=100 --inclusive=no` on the normalized-pathname safe `sort_map 200000` parent and child runs above. Parent total `Ir` is 1,489,632,214; child total `Ir` is 214,541,774 (`-1,275,090,440`, `-85.5977%`). The parent rows match the structural profile baseline; the child executed annotation has no `talmaIncRc` or `sortSetSlot` row (0 executed self and 0 calls), `sortSetSlot` is inlined into `sortI64Sift`, and the remaining `Array` drop row is the final source drop.

| symbol | parent self Ir | parent share | child self Ir | child share | parent calls | child calls |
|---|---:|---:|---:|---:|---:|---:|
| `talmaDropT$$std_2farray$$Array` | 644,584,898 | 43.27% | 108 | 0.00% | 13,714,573 | 2 |
| `talmaIncRc` | 342,864,400 | 23.02% | 0 | 0.00% | 13,714,576 | 0 |
| `D$$std_2fsort$$sortSetSlot` | 248,169,508 | 16.66% | 0 | 0.00% | 6,707,284 | 0 (inlined into `sortI64Sift`) |
| `D$$std_2fsort$$sortI64Sift` | 232,258,219 | 15.59% | 194,886,839 | 90.84% | 299,999 | 299,999 |
| Array drop + `talmaIncRc` sum | 987,449,298 | 66.29% | 108 | 0.00% | 27,429,149 | 2 |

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
