# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1948767 bytes, sha256 `898995151ba33b7af39b304439fd8f6cdead61130bf18927da40e90e1affddba`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.224434 s (min 0.222315 s, max 0.237330 s, population variance 2.091e-05), peak RSS 161672 KiB, interposer malloc/free/live/requested bytes 3564127/41452/3522675/125554912. Scaling medians: single-file single M=250=0.005025 s, single M=500=0.009163 s, single M=1000=0.018788 s; modules modules K=10 per=25=0.004836 s, modules K=20 per=25=0.009339 s, modules K=40 per=25=0.018439 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.224434 |
| self-compile peak RSS (KiB) | 161672 |
| self-compile malloc count | 3564127 |
| self-compile free count | 41452 |
| self-compile live count | 3522675 |
| self-compile requested bytes | 125554912 |
| single M=250 median (s) | 0.005025 |
| single M=500 median (s) | 0.009163 |
| single M=1000 median (s) | 0.018788 |
| modules K=10 per=25 median (s) | 0.004836 |
| modules K=20 per=25 median (s) | 0.009339 |
| modules K=40 per=25 median (s) | 0.018439 |
| seed | `current/frozen.clif` (1948767 bytes, sha256 `898995151ba33b7af39b304439fd8f6cdead61130bf18927da40e90e1affddba`) |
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
| seed size | 1948767 bytes |
| seed sha256 | `898995151ba33b7af39b304439fd8f6cdead61130bf18927da40e90e1affddba` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.53 1.65 1.78 2/4667 476 |
| cpu frequency | 5394.181 MHz |
| empty-process floor | 0.000598 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` |
| parent source | /tmp/talma-borrowiYrVrS/parent/current/src/compiler.talma |
| parent lib | /tmp/talma-borrowiYrVrS/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-y8i9vyku/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3437909057 | 3441044554 | 3135497 | +0.0912% | `898995151ba33b7af39b304439fd8f6cdead61130bf18927da40e90e1affddba` | `898995151ba33b7af39b304439fd8f6cdead61130bf18927da40e90e1affddba` |
| single M=250 | 69384023 | 69420746 | 36723 | +0.0529% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 143428881 | 143496672 | 67791 | +0.0473% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 304646128 | 304776373 | 130245 | +0.0428% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 62278647 | 62315856 | 37209 | +0.0597% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 131420481 | 131489757 | 69276 | +0.0527% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 279918704 | 280051010 | 132306 | +0.0473% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.222315 | 0.224434 | 0.237330 | 2.091e-05 | 1948767 | `898995151ba33b7af39b304439fd8f6cdead61130bf18927da40e90e1affddba` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 161672 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3564127 free=41452 live=3522675 requested_bytes=125554912`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 161672 |
| malloc count | 3564127 |
| free count | 41452 |
| live count | 3522675 |
| requested bytes | 125554912 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004674 | 0.005025 | 0.005359 | 5.587e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008907 | 0.009163 | 0.009707 | 6.616e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.82x |
| single M=1000 | 1000 | 0.018532 | 0.018788 | 0.019657 | 1.081e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.05x |

Step median ratios: single M=250->single M=500: 1.82x; single M=500->single M=1000: 2.05x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004564 | 0.004836 | 0.005024 | 2.635e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008872 | 0.009339 | 0.009635 | 5.845e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.93x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.018020 | 0.018439 | 0.019500 | 1.792e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 1.97x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.93x; modules K=20 per=25->modules K=40 per=25: 1.97x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1948767 bytes, sha256 `898995151ba33b7af39b304439fd8f6cdead61130bf18927da40e90e1affddba`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000749, 0.000598, 0.000707, 0.000601, 0.000717, 0.001050, 0.000966, 0.000943, 0.000933 | 0.000598 | 0.000749 | 0.001050 | 2.514e-08 |
| self-compile | child | 0.225344, 0.223738, 0.222834, 0.222315, 0.223051, 0.225977, 0.224434, 0.237330, 0.230450 | 0.222315 | 0.224434 | 0.237330 | 2.091e-05 |
| self-compile | parent | 0.210082, 0.206066, 0.200943, 0.209533, 0.205320, 0.216636, 0.202837, 0.218707, 0.207445 | 0.200943 | 0.207445 | 0.218707 | 3.113e-05 |
| controlled-input self-compile | child | 0.225344, 0.223738, 0.222834, 0.222315, 0.223051, 0.225977, 0.224434, 0.237330, 0.230450 | 0.222315 | 0.224434 | 0.237330 | 2.091e-05 |
| controlled-input self-compile | parent | 0.245602, 0.232963, 0.236838, 0.222558, 0.232111, 0.224205, 0.242046, 0.228605, 0.244024 | 0.222558 | 0.232963 | 0.245602 | 6.306e-05 |
| single M=250 | child | 0.004674, 0.004864, 0.004918, 0.005250, 0.004701, 0.005359, 0.005025, 0.005066, 0.005297 | 0.004674 | 0.005025 | 0.005359 | 5.587e-08 |
| single M=250 | parent | 0.004737, 0.004872, 0.004618, 0.004647, 0.004666, 0.004583, 0.004676, 0.004902, 0.004988 | 0.004583 | 0.004676 | 0.004988 | 1.809e-08 |
| single M=500 | child | 0.009470, 0.009003, 0.009437, 0.009163, 0.009008, 0.008907, 0.009707, 0.009200, 0.008983 | 0.008907 | 0.009163 | 0.009707 | 6.616e-08 |
| single M=500 | parent | 0.010278, 0.009743, 0.009919, 0.009535, 0.009667, 0.009816, 0.010168, 0.009077, 0.009378 | 0.009077 | 0.009743 | 0.010278 | 1.253e-07 |
| single M=1000 | child | 0.018852, 0.018532, 0.018752, 0.018716, 0.019201, 0.018589, 0.018788, 0.018979, 0.019657 | 0.018532 | 0.018788 | 0.019657 | 1.081e-07 |
| single M=1000 | parent | 0.019091, 0.019066, 0.018493, 0.018296, 0.018772, 0.019017, 0.018960, 0.018944, 0.018803 | 0.018296 | 0.018944 | 0.019091 | 6.571e-08 |
| modules K=10 per=25 | child | 0.004703, 0.004564, 0.005014, 0.005024, 0.004735, 0.004836, 0.004997, 0.004647, 0.004922 | 0.004564 | 0.004836 | 0.005024 | 2.635e-08 |
| modules K=10 per=25 | parent | 0.005035, 0.004817, 0.004873, 0.004835, 0.005064, 0.005298, 0.004839, 0.005168, 0.004813 | 0.004813 | 0.004873 | 0.005298 | 2.808e-08 |
| modules K=20 per=25 | child | 0.009301, 0.008872, 0.008948, 0.009178, 0.009544, 0.009635, 0.009446, 0.009339, 0.009398 | 0.008872 | 0.009339 | 0.009635 | 5.845e-08 |
| modules K=20 per=25 | parent | 0.009214, 0.009429, 0.009576, 0.009511, 0.009403, 0.009060, 0.008887, 0.008642, 0.009372 | 0.008642 | 0.009372 | 0.009576 | 8.676e-08 |
| modules K=40 per=25 | child | 0.018769, 0.019056, 0.018721, 0.018438, 0.018292, 0.019500, 0.018333, 0.018439, 0.018020 | 0.018020 | 0.018439 | 0.019500 | 1.792e-07 |
| modules K=40 per=25 | parent | 0.018359, 0.018568, 0.018807, 0.017701, 0.018213, 0.018228, 0.019149, 0.019319, 0.018829 | 0.017701 | 0.018568 | 0.019319 | 2.293e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`), parent source `/tmp/talma-borrowiYrVrS/parent/current/src/compiler.talma`, parent lib `/tmp/talma-borrowiYrVrS/parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.207445 | 0.224434 | 0.016989 | +8.19% |
| controlled-input self-compile median wall time (s) | 0.232963 | 0.224434 | -0.008529 | -3.66% |
| self-compile peak RSS (KiB) | 146576 | 161672 | 15096 | +10.30% |
| own-source compiler source bytes | 879850 | 943351 | 63501 | +7.22% |
| own-source CLIF bytes | 1759195 | 1948767 | 189572 | +10.78% |
| compiler .text bytes | 369111 | 413887 | 44776 | +12.13% |
| self-compile malloc | 3249870 | 3564127 | 314257 | +9.67% |
| self-compile free | 39049 | 41452 | 2403 | +6.15% |
| self-compile live | 3210821 | 3522675 | 311854 | +9.71% |
| self-compile requested_bytes | 115466056 | 125554912 | 10088856 | +8.74% |
| single M=250 median (s) | 0.004676 | 0.005025 | 0.000349 | +7.46% |
| single M=500 median (s) | 0.009743 | 0.009163 | -0.000580 | -5.95% |
| single M=1000 median (s) | 0.018944 | 0.018788 | -0.000156 | -0.82% |
| modules K=10 per=25 median (s) | 0.004873 | 0.004836 | -0.000037 | -0.76% |
| modules K=20 per=25 median (s) | 0.009372 | 0.009339 | -0.000033 | -0.35% |
| modules K=40 per=25 median (s) | 0.018568 | 0.018439 | -0.000129 | -0.69% |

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
| literal_search | 256000000 (buffer bytes) | 0.099974 | 0.225489 | 0.093646 | 0.074113 | 0.070021 | 0.44x | 1.07x | 1.35x | 1.43x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010344 | 0.010047 | 0.009851 | 0.010449 | 0.012919 | 1.03x | 1.05x | 0.99x | 0.80x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051347 | 0.245623 | 0.070729 | 0.045958 | 0.044603 | 0.21x | 0.73x | 1.12x | 1.15x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.081867 | 0.168073 | 0.090611 | 0.092094 | 0.092126 | 0.49x | 0.90x | 0.89x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.343852 | 0.459708 | 0.271978 | 0.252149 | 0.170475 | 0.75x | 1.26x | 1.36x | 2.02x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1948767 bytes, sha256 `898995151ba33b7af39b304439fd8f6cdead61130bf18927da40e90e1affddba`) |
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
| host loadavg | 1.55 1.66 1.78 3/4654 785 |
| cpu frequency | 5462.214 MHz |
| instrument floor | 0.000742 s (empty C process, best of 9) |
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
| 16000000 | 0.006911 | 0.007444 | 0.008329 | 1.876e-07 | 0.015154 | 0.015352 | 0.016583 | 1.796e-07 | 0.006707 | 0.007271 | 0.007539 | 5.223e-08 | 0.005025 | 0.005616 | 0.006633 | 1.910e-07 | 0.005267 | 0.005660 | 0.006155 | 7.894e-08 | 0.48x | 1.02x | 1.33x | 1.32x |
| 64000000 | 0.025579 | 0.026114 | 0.026759 | 1.428e-07 | 0.057026 | 0.057466 | 0.059983 | 1.085e-06 | 0.024013 | 0.024461 | 0.024586 | 3.201e-08 | 0.017827 | 0.018274 | 0.020012 | 3.813e-07 | 0.018352 | 0.018908 | 0.019570 | 1.515e-07 | 0.45x | 1.07x | 1.43x | 1.38x |
| 256000000 | 0.097838 | 0.099974 | 0.103166 | 2.378e-06 | 0.223730 | 0.225489 | 0.234315 | 1.565e-05 | 0.092111 | 0.093646 | 0.099546 | 4.370e-06 | 0.065721 | 0.074113 | 0.080887 | 3.023e-05 | 0.069217 | 0.070021 | 0.072466 | 1.091e-06 | 0.44x | 1.07x | 1.35x | 1.43x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001613 | 0.001656 | 0.002142 | 2.393e-08 | 0.001572 | 0.001597 | 0.001803 | 5.739e-09 | 0.001564 | 0.001606 | 0.001804 | 5.995e-09 | 0.001584 | 0.001598 | 0.001674 | 8.573e-10 | 0.001721 | 0.001755 | 0.001868 | 1.509e-09 | 1.04x | 1.03x | 1.04x | 0.94x |
| 4096 | 0.003129 | 0.003259 | 0.004164 | 8.824e-08 | 0.003189 | 0.003223 | 0.003470 | 1.042e-08 | 0.003143 | 0.003181 | 0.003193 | 2.698e-10 | 0.003092 | 0.003194 | 0.003305 | 3.728e-09 | 0.003616 | 0.003668 | 0.003777 | 3.376e-09 | 1.01x | 1.02x | 1.02x | 0.89x |
| 16384 | 0.009812 | 0.010344 | 0.014561 | 2.238e-06 | 0.009805 | 0.010047 | 0.010726 | 1.196e-07 | 0.009730 | 0.009851 | 0.014004 | 2.683e-06 | 0.009766 | 0.010449 | 0.013062 | 1.436e-06 | 0.011235 | 0.012919 | 0.014938 | 1.551e-06 | 1.03x | 1.05x | 0.99x | 0.80x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003810 | 0.003933 | 0.004584 | 4.649e-08 | 0.015783 | 0.016035 | 0.016467 | 4.015e-08 | 0.005096 | 0.005159 | 0.005690 | 2.966e-08 | 0.003407 | 0.003714 | 0.003937 | 2.179e-08 | 0.003500 | 0.003518 | 0.003714 | 4.351e-09 | 0.25x | 0.76x | 1.06x | 1.12x |
| 400000 | 0.013168 | 0.013442 | 0.014096 | 8.210e-08 | 0.061331 | 0.062087 | 0.062321 | 9.379e-08 | 0.018164 | 0.018728 | 0.019052 | 1.080e-07 | 0.011828 | 0.012042 | 0.012739 | 1.053e-07 | 0.011398 | 0.011915 | 0.012263 | 6.597e-08 | 0.22x | 0.72x | 1.12x | 1.13x |
| 1600000 | 0.050713 | 0.051347 | 0.052797 | 3.020e-07 | 0.244963 | 0.245623 | 0.247081 | 5.030e-07 | 0.070359 | 0.070729 | 0.072635 | 4.732e-07 | 0.045271 | 0.045958 | 0.046994 | 2.320e-07 | 0.044057 | 0.044603 | 0.045196 | 1.473e-07 | 0.21x | 0.73x | 1.12x | 1.15x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005795 | 0.006073 | 0.006776 | 8.064e-08 | 0.011430 | 0.011845 | 0.012473 | 9.378e-08 | 0.006172 | 0.006796 | 0.007117 | 6.472e-08 | 0.006513 | 0.006693 | 0.007249 | 5.133e-08 | 0.006643 | 0.007134 | 0.007488 | 5.856e-08 | 0.51x | 0.89x | 0.91x | 0.85x |
| 2000000 | 0.020797 | 0.021421 | 0.022621 | 2.343e-07 | 0.042626 | 0.042896 | 0.043676 | 8.470e-08 | 0.023032 | 0.023912 | 0.024417 | 1.967e-07 | 0.023346 | 0.023665 | 0.023974 | 2.613e-08 | 0.023208 | 0.024109 | 0.024874 | 2.336e-07 | 0.50x | 0.90x | 0.91x | 0.89x |
| 8000000 | 0.081300 | 0.081867 | 0.083983 | 5.662e-07 | 0.167669 | 0.168073 | 0.170440 | 6.534e-07 | 0.089691 | 0.090611 | 0.093662 | 1.250e-06 | 0.091261 | 0.092094 | 0.094710 | 9.534e-07 | 0.091447 | 0.092126 | 0.092969 | 2.605e-07 | 0.49x | 0.90x | 0.89x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008308 | 0.008942 | 0.009652 | 1.968e-07 | 0.020863 | 0.021242 | 0.021908 | 8.497e-08 | 0.013163 | 0.013511 | 0.013796 | 4.022e-08 | 0.012602 | 0.012848 | 0.013020 | 2.317e-08 | 0.007490 | 0.008091 | 0.008536 | 1.317e-07 | 0.42x | 0.66x | 0.70x | 1.11x |
| 800000 | 0.036044 | 0.039090 | 0.040909 | 2.506e-06 | 0.088291 | 0.090724 | 0.094137 | 3.460e-06 | 0.056574 | 0.057543 | 0.058191 | 3.291e-07 | 0.053943 | 0.054621 | 0.056339 | 4.218e-07 | 0.032470 | 0.032937 | 0.034431 | 4.850e-07 | 0.43x | 0.68x | 0.72x | 1.19x |
| 3200000 | 0.250945 | 0.343852 | 0.401780 | 1.741e-03 | 0.428377 | 0.459708 | 0.503683 | 4.758e-04 | 0.262727 | 0.271978 | 0.281332 | 4.170e-05 | 0.240772 | 0.252149 | 0.258864 | 3.759e-05 | 0.162739 | 0.170475 | 0.182844 | 4.914e-05 | 0.75x | 1.26x | 1.36x | 2.02x |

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
| empty-process floor | control | control | 0.000742, 0.000743, 0.000789, 0.000867, 0.001010, 0.000748, 0.000839, 0.000916, 0.000854 | 0.000742 | 0.000839 | 0.001010 | 7.264e-09 |
| literal_search | 16000000 | talma | 0.007126, 0.007496, 0.007349, 0.008329, 0.007444, 0.006911, 0.007684, 0.007066, 0.008017 | 0.006911 | 0.007444 | 0.008329 | 1.876e-07 |
| literal_search | 16000000 | talma-parent | 0.007778, 0.007322, 0.007013, 0.007680, 0.007124, 0.007379, 0.007379, 0.007257, 0.007734 | 0.007013 | 0.007379 | 0.007778 | 6.508e-08 |
| literal_search | 16000000 | c0 | 0.016583, 0.015609, 0.015184, 0.015154, 0.015478, 0.015196, 0.015352, 0.015321, 0.015760 | 0.015154 | 0.015352 | 0.016583 | 1.796e-07 |
| literal_search | 16000000 | c2 | 0.006707, 0.007271, 0.007098, 0.007213, 0.007358, 0.007194, 0.007350, 0.007539, 0.007456 | 0.006707 | 0.007271 | 0.007539 | 5.223e-08 |
| literal_search | 16000000 | clang | 0.005025, 0.006633, 0.005571, 0.005448, 0.005705, 0.005616, 0.005420, 0.006021, 0.006058 | 0.005025 | 0.005616 | 0.006633 | 1.910e-07 |
| literal_search | 16000000 | rust | 0.005852, 0.005660, 0.006085, 0.005500, 0.006155, 0.005267, 0.005619, 0.005587, 0.006026 | 0.005267 | 0.005660 | 0.006155 | 7.894e-08 |
| literal_search | 64000000 | talma | 0.025697, 0.026320, 0.026114, 0.026759, 0.025579, 0.026142, 0.026508, 0.025776, 0.025783 | 0.025579 | 0.026114 | 0.026759 | 1.428e-07 |
| literal_search | 64000000 | talma-parent | 0.025200, 0.025835, 0.026252, 0.027446, 0.026478, 0.025369, 0.026143, 0.026445, 0.025582 | 0.025200 | 0.026143 | 0.027446 | 4.199e-07 |
| literal_search | 64000000 | c0 | 0.057136, 0.057912, 0.059576, 0.057947, 0.057026, 0.057110, 0.057466, 0.059983, 0.057220 | 0.057026 | 0.057466 | 0.059983 | 1.085e-06 |
| literal_search | 64000000 | c2 | 0.024464, 0.024496, 0.024336, 0.024510, 0.024586, 0.024013, 0.024130, 0.024431, 0.024461 | 0.024013 | 0.024461 | 0.024586 | 3.201e-08 |
| literal_search | 64000000 | clang | 0.018069, 0.020012, 0.017827, 0.018714, 0.018091, 0.018616, 0.018432, 0.018001, 0.018274 | 0.017827 | 0.018274 | 0.020012 | 3.813e-07 |
| literal_search | 64000000 | rust | 0.018417, 0.018352, 0.018948, 0.019038, 0.018664, 0.019453, 0.018908, 0.019570, 0.018888 | 0.018352 | 0.018908 | 0.019570 | 1.515e-07 |
| literal_search | 256000000 | talma | 0.099542, 0.100085, 0.099974, 0.097838, 0.098709, 0.103166, 0.100328, 0.098313, 0.101383 | 0.097838 | 0.099974 | 0.103166 | 2.378e-06 |
| literal_search | 256000000 | talma-parent | 0.098304, 0.097940, 0.098057, 0.097435, 0.101488, 0.099151, 0.099982, 0.097714, 0.099047 | 0.097435 | 0.098304 | 0.101488 | 1.487e-06 |
| literal_search | 256000000 | c0 | 0.234315, 0.226589, 0.225313, 0.233039, 0.223730, 0.225489, 0.225308, 0.224781, 0.232922 | 0.223730 | 0.225489 | 0.234315 | 1.565e-05 |
| literal_search | 256000000 | c2 | 0.093696, 0.093485, 0.092111, 0.093646, 0.093674, 0.093679, 0.092886, 0.092213, 0.099546 | 0.092111 | 0.093646 | 0.099546 | 4.370e-06 |
| literal_search | 256000000 | clang | 0.077334, 0.066302, 0.080887, 0.075528, 0.067592, 0.074113, 0.065843, 0.076335, 0.065721 | 0.065721 | 0.074113 | 0.080887 | 3.023e-05 |
| literal_search | 256000000 | rust | 0.069270, 0.070021, 0.071055, 0.069286, 0.069217, 0.069868, 0.071316, 0.072466, 0.070354 | 0.069217 | 0.070021 | 0.072466 | 1.091e-06 |
| dir_walk | 1024 | talma | 0.002142, 0.001719, 0.001634, 0.001653, 0.001661, 0.001719, 0.001656, 0.001639, 0.001613 | 0.001613 | 0.001656 | 0.002142 | 2.393e-08 |
| dir_walk | 1024 | talma-parent | 0.001635, 0.001624, 0.001621, 0.001578, 0.001710, 0.001606, 0.001627, 0.001453, 0.001704 | 0.001453 | 0.001624 | 0.001710 | 5.027e-09 |
| dir_walk | 1024 | c0 | 0.001593, 0.001590, 0.001599, 0.001803, 0.001734, 0.001630, 0.001579, 0.001572, 0.001597 | 0.001572 | 0.001597 | 0.001803 | 5.739e-09 |
| dir_walk | 1024 | c2 | 0.001590, 0.001567, 0.001724, 0.001588, 0.001804, 0.001564, 0.001686, 0.001606, 0.001619 | 0.001564 | 0.001606 | 0.001804 | 5.995e-09 |
| dir_walk | 1024 | clang | 0.001652, 0.001621, 0.001594, 0.001674, 0.001621, 0.001597, 0.001598, 0.001584, 0.001587 | 0.001584 | 0.001598 | 0.001674 | 8.573e-10 |
| dir_walk | 1024 | rust | 0.001765, 0.001721, 0.001770, 0.001755, 0.001740, 0.001764, 0.001752, 0.001754, 0.001868 | 0.001721 | 0.001755 | 0.001868 | 1.509e-09 |
| dir_walk | 4096 | talma | 0.003370, 0.003281, 0.003238, 0.003235, 0.003259, 0.003248, 0.003564, 0.004164, 0.003129 | 0.003129 | 0.003259 | 0.004164 | 8.824e-08 |
| dir_walk | 4096 | talma-parent | 0.003316, 0.003269, 0.003256, 0.003224, 0.003414, 0.003137, 0.003253, 0.003241, 0.003445 | 0.003137 | 0.003256 | 0.003445 | 8.097e-09 |
| dir_walk | 4096 | c0 | 0.003189, 0.003223, 0.003442, 0.003227, 0.003202, 0.003298, 0.003470, 0.003217, 0.003196 | 0.003189 | 0.003223 | 0.003470 | 1.042e-08 |
| dir_walk | 4096 | c2 | 0.003189, 0.003178, 0.003166, 0.003153, 0.003143, 0.003193, 0.003182, 0.003190, 0.003181 | 0.003143 | 0.003181 | 0.003193 | 2.698e-10 |
| dir_walk | 4096 | clang | 0.003194, 0.003191, 0.003295, 0.003241, 0.003190, 0.003221, 0.003174, 0.003092, 0.003305 | 0.003092 | 0.003194 | 0.003305 | 3.728e-09 |
| dir_walk | 4096 | rust | 0.003668, 0.003626, 0.003621, 0.003616, 0.003635, 0.003772, 0.003685, 0.003680, 0.003777 | 0.003616 | 0.003668 | 0.003777 | 3.376e-09 |
| dir_walk | 16384 | talma | 0.014561, 0.012468, 0.011085, 0.010222, 0.009843, 0.009859, 0.009812, 0.010526, 0.010344 | 0.009812 | 0.010344 | 0.014561 | 2.238e-06 |
| dir_walk | 16384 | talma-parent | 0.010004, 0.009842, 0.010413, 0.009941, 0.010044, 0.010414, 0.009865, 0.009878, 0.010402 | 0.009842 | 0.010004 | 0.010414 | 5.505e-08 |
| dir_walk | 16384 | c0 | 0.010726, 0.010134, 0.009830, 0.010684, 0.010047, 0.010383, 0.009893, 0.009805, 0.009823 | 0.009805 | 0.010047 | 0.010726 | 1.196e-07 |
| dir_walk | 16384 | c2 | 0.009798, 0.009730, 0.014004, 0.009874, 0.009830, 0.009851, 0.009810, 0.010176, 0.013574 | 0.009730 | 0.009851 | 0.014004 | 2.683e-06 |
| dir_walk | 16384 | clang | 0.010505, 0.012716, 0.009786, 0.010449, 0.010024, 0.009766, 0.011623, 0.013062, 0.010017 | 0.009766 | 0.010449 | 0.013062 | 1.436e-06 |
| dir_walk | 16384 | rust | 0.014216, 0.012029, 0.013947, 0.011774, 0.011525, 0.011235, 0.012919, 0.014938, 0.013441 | 0.011235 | 0.012919 | 0.014938 | 1.551e-06 |
| json_filter | 100000 | talma | 0.004038, 0.003933, 0.004005, 0.003921, 0.003882, 0.003891, 0.004584, 0.003810, 0.003943 | 0.003810 | 0.003933 | 0.004584 | 4.649e-08 |
| json_filter | 100000 | talma-parent | 0.003911, 0.003933, 0.003921, 0.003933, 0.003900, 0.004031, 0.003687, 0.003946, 0.004020 | 0.003687 | 0.003933 | 0.004031 | 8.678e-09 |
| json_filter | 100000 | c0 | 0.016012, 0.016031, 0.016059, 0.016099, 0.016467, 0.016035, 0.016375, 0.015916, 0.015783 | 0.015783 | 0.016035 | 0.016467 | 4.015e-08 |
| json_filter | 100000 | c2 | 0.005200, 0.005690, 0.005125, 0.005154, 0.005096, 0.005163, 0.005119, 0.005203, 0.005159 | 0.005096 | 0.005159 | 0.005690 | 2.966e-08 |
| json_filter | 100000 | clang | 0.003774, 0.003707, 0.003894, 0.003657, 0.003407, 0.003937, 0.003653, 0.003714, 0.003820 | 0.003407 | 0.003714 | 0.003937 | 2.179e-08 |
| json_filter | 100000 | rust | 0.003587, 0.003570, 0.003518, 0.003714, 0.003603, 0.003500, 0.003512, 0.003502, 0.003518 | 0.003500 | 0.003518 | 0.003714 | 4.351e-09 |
| json_filter | 400000 | talma | 0.013559, 0.013261, 0.013361, 0.013168, 0.013787, 0.013302, 0.013442, 0.014096, 0.013775 | 0.013168 | 0.013442 | 0.014096 | 8.210e-08 |
| json_filter | 400000 | talma-parent | 0.013533, 0.013827, 0.013438, 0.013587, 0.013962, 0.013451, 0.013697, 0.013601, 0.013472 | 0.013438 | 0.013587 | 0.013962 | 2.870e-08 |
| json_filter | 400000 | c0 | 0.062105, 0.061649, 0.061331, 0.062087, 0.061814, 0.062169, 0.062129, 0.061630, 0.062321 | 0.061331 | 0.062087 | 0.062321 | 9.379e-08 |
| json_filter | 400000 | c2 | 0.018443, 0.019052, 0.018164, 0.018839, 0.018287, 0.019006, 0.018293, 0.018728, 0.018972 | 0.018164 | 0.018728 | 0.019052 | 1.080e-07 |
| json_filter | 400000 | clang | 0.012042, 0.012739, 0.012143, 0.011949, 0.011828, 0.012005, 0.012731, 0.012096, 0.011861 | 0.011828 | 0.012042 | 0.012739 | 1.053e-07 |
| json_filter | 400000 | rust | 0.012263, 0.011805, 0.012107, 0.012016, 0.011877, 0.011915, 0.011547, 0.012045, 0.011398 | 0.011398 | 0.011915 | 0.012263 | 6.597e-08 |
| json_filter | 1600000 | talma | 0.050974, 0.051410, 0.051190, 0.051384, 0.051630, 0.051278, 0.050713, 0.052797, 0.051347 | 0.050713 | 0.051347 | 0.052797 | 3.020e-07 |
| json_filter | 1600000 | talma-parent | 0.051404, 0.051448, 0.052405, 0.051208, 0.051312, 0.050864, 0.051262, 0.050934, 0.051590 | 0.050864 | 0.051312 | 0.052405 | 1.792e-07 |
| json_filter | 1600000 | c0 | 0.246196, 0.246316, 0.245623, 0.245061, 0.245050, 0.246410, 0.245295, 0.244963, 0.247081 | 0.244963 | 0.245623 | 0.247081 | 5.030e-07 |
| json_filter | 1600000 | c2 | 0.070729, 0.072635, 0.070667, 0.071893, 0.071378, 0.070936, 0.070724, 0.070705, 0.070359 | 0.070359 | 0.070729 | 0.072635 | 4.732e-07 |
| json_filter | 1600000 | clang | 0.046994, 0.045843, 0.045958, 0.046086, 0.045416, 0.045271, 0.045570, 0.046033, 0.046221 | 0.045271 | 0.045958 | 0.046994 | 2.320e-07 |
| json_filter | 1600000 | rust | 0.044057, 0.045130, 0.045071, 0.045196, 0.044603, 0.044530, 0.044742, 0.044251, 0.044358 | 0.044057 | 0.044603 | 0.045196 | 1.473e-07 |
| expr_interp | 500000 | talma | 0.006258, 0.006776, 0.005898, 0.006073, 0.006361, 0.006223, 0.006048, 0.005892, 0.005795 | 0.005795 | 0.006073 | 0.006776 | 8.064e-08 |
| expr_interp | 500000 | talma-parent | 0.005868, 0.006263, 0.006045, 0.006147, 0.006500, 0.006289, 0.006151, 0.006394, 0.006447 | 0.005868 | 0.006263 | 0.006500 | 3.664e-08 |
| expr_interp | 500000 | c0 | 0.012473, 0.011680, 0.011512, 0.011430, 0.011613, 0.011845, 0.011848, 0.011946, 0.012123 | 0.011430 | 0.011845 | 0.012473 | 9.378e-08 |
| expr_interp | 500000 | c2 | 0.006852, 0.007056, 0.006796, 0.006730, 0.006791, 0.006172, 0.007117, 0.006774, 0.006917 | 0.006172 | 0.006796 | 0.007117 | 6.472e-08 |
| expr_interp | 500000 | clang | 0.007249, 0.006936, 0.006581, 0.006530, 0.006693, 0.006805, 0.006513, 0.006574, 0.006840 | 0.006513 | 0.006693 | 0.007249 | 5.133e-08 |
| expr_interp | 500000 | rust | 0.006853, 0.006643, 0.007193, 0.007488, 0.006985, 0.007257, 0.007232, 0.006882, 0.007134 | 0.006643 | 0.007134 | 0.007488 | 5.856e-08 |
| expr_interp | 2000000 | talma | 0.021824, 0.021421, 0.021756, 0.021239, 0.021182, 0.020797, 0.021522, 0.022621, 0.021368 | 0.020797 | 0.021421 | 0.022621 | 2.343e-07 |
| expr_interp | 2000000 | talma-parent | 0.021141, 0.021343, 0.021548, 0.020883, 0.022368, 0.021543, 0.021238, 0.020466, 0.021860 | 0.020466 | 0.021343 | 0.022368 | 2.691e-07 |
| expr_interp | 2000000 | c0 | 0.042868, 0.042681, 0.043009, 0.043676, 0.043152, 0.042908, 0.042882, 0.042626, 0.042896 | 0.042626 | 0.042896 | 0.043676 | 8.470e-08 |
| expr_interp | 2000000 | c2 | 0.024047, 0.023912, 0.023414, 0.024165, 0.023708, 0.024417, 0.023509, 0.024408, 0.023032 | 0.023032 | 0.023912 | 0.024417 | 1.967e-07 |
| expr_interp | 2000000 | clang | 0.023801, 0.023346, 0.023974, 0.023671, 0.023578, 0.023705, 0.023579, 0.023608, 0.023665 | 0.023346 | 0.023665 | 0.023974 | 2.613e-08 |
| expr_interp | 2000000 | rust | 0.024874, 0.023777, 0.023762, 0.023208, 0.023800, 0.024661, 0.024395, 0.024109, 0.024135 | 0.023208 | 0.024109 | 0.024874 | 2.336e-07 |
| expr_interp | 8000000 | talma | 0.081656, 0.081780, 0.082680, 0.081300, 0.082028, 0.081837, 0.083983, 0.082565, 0.081867 | 0.081300 | 0.081867 | 0.083983 | 5.662e-07 |
| expr_interp | 8000000 | talma-parent | 0.082027, 0.081527, 0.081818, 0.082014, 0.081861, 0.081750, 0.081601, 0.081177, 0.083896 | 0.081177 | 0.081818 | 0.083896 | 5.288e-07 |
| expr_interp | 8000000 | c0 | 0.170440, 0.167852, 0.167872, 0.168220, 0.168073, 0.168611, 0.167705, 0.167669, 0.168416 | 0.167669 | 0.168073 | 0.170440 | 6.534e-07 |
| expr_interp | 8000000 | c2 | 0.090449, 0.090857, 0.090611, 0.091056, 0.091132, 0.093662, 0.089691, 0.090203, 0.089732 | 0.089691 | 0.090611 | 0.093662 | 1.250e-06 |
| expr_interp | 8000000 | clang | 0.092223, 0.091884, 0.091486, 0.092094, 0.092411, 0.092107, 0.094710, 0.091261, 0.091344 | 0.091261 | 0.092094 | 0.094710 | 9.534e-07 |
| expr_interp | 8000000 | rust | 0.092126, 0.092969, 0.092256, 0.092356, 0.091511, 0.091447, 0.092773, 0.091749, 0.091714 | 0.091447 | 0.092126 | 0.092969 | 2.605e-07 |
| sort_map | 200000 | talma | 0.008773, 0.009518, 0.009528, 0.008550, 0.008308, 0.008942, 0.009652, 0.009272, 0.008899 | 0.008308 | 0.008942 | 0.009652 | 1.968e-07 |
| sort_map | 200000 | talma-parent | 0.009022, 0.008866, 0.009259, 0.008583, 0.009682, 0.009170, 0.009238, 0.008585, 0.008890 | 0.008583 | 0.009022 | 0.009682 | 1.094e-07 |
| sort_map | 200000 | c0 | 0.021340, 0.021451, 0.021238, 0.021242, 0.020863, 0.021291, 0.020998, 0.021908, 0.020988 | 0.020863 | 0.021242 | 0.021908 | 8.497e-08 |
| sort_map | 200000 | c2 | 0.013304, 0.013435, 0.013511, 0.013525, 0.013796, 0.013619, 0.013653, 0.013201, 0.013163 | 0.013163 | 0.013511 | 0.013796 | 4.022e-08 |
| sort_map | 200000 | clang | 0.012707, 0.012629, 0.012641, 0.012848, 0.012602, 0.012907, 0.012875, 0.013020, 0.012996 | 0.012602 | 0.012848 | 0.013020 | 2.317e-08 |
| sort_map | 200000 | rust | 0.008536, 0.008132, 0.007490, 0.007536, 0.008393, 0.008140, 0.007526, 0.007943, 0.008091 | 0.007490 | 0.008091 | 0.008536 | 1.317e-07 |
| sort_map | 800000 | talma | 0.039562, 0.038360, 0.039075, 0.036044, 0.040112, 0.039090, 0.040909, 0.040627, 0.036636 | 0.036044 | 0.039090 | 0.040909 | 2.506e-06 |
| sort_map | 800000 | talma-parent | 0.041129, 0.038699, 0.041072, 0.035960, 0.039962, 0.040152, 0.037638, 0.040343, 0.039928 | 0.035960 | 0.039962 | 0.041129 | 2.584e-06 |
| sort_map | 800000 | c0 | 0.088347, 0.088428, 0.088291, 0.091271, 0.090724, 0.094137, 0.090964, 0.088505, 0.090941 | 0.088291 | 0.090724 | 0.094137 | 3.460e-06 |
| sort_map | 800000 | c2 | 0.058050, 0.057543, 0.057220, 0.057909, 0.058191, 0.056668, 0.056574, 0.057886, 0.056990 | 0.056574 | 0.057543 | 0.058191 | 3.291e-07 |
| sort_map | 800000 | clang | 0.054394, 0.053943, 0.054621, 0.056339, 0.055036, 0.054332, 0.054686, 0.054733, 0.054267 | 0.053943 | 0.054621 | 0.056339 | 4.218e-07 |
| sort_map | 800000 | rust | 0.032815, 0.032470, 0.032608, 0.032937, 0.033155, 0.032894, 0.033733, 0.034389, 0.034431 | 0.032470 | 0.032937 | 0.034431 | 4.850e-07 |
| sort_map | 3200000 | talma | 0.250945, 0.314813, 0.357569, 0.349020, 0.401780, 0.343852, 0.342589, 0.304074, 0.380135 | 0.250945 | 0.343852 | 0.401780 | 1.741e-03 |
| sort_map | 3200000 | talma-parent | 0.345396, 0.318849, 0.318888, 0.306543, 0.321943, 0.276689, 0.312619, 0.295863, 0.244149 | 0.244149 | 0.312619 | 0.345396 | 7.722e-04 |
| sort_map | 3200000 | c0 | 0.459708, 0.471744, 0.471627, 0.447492, 0.443640, 0.428377, 0.503683, 0.435930, 0.470187 | 0.428377 | 0.459708 | 0.503683 | 4.758e-04 |
| sort_map | 3200000 | c2 | 0.278047, 0.276780, 0.275994, 0.268272, 0.271978, 0.263199, 0.262727, 0.281332, 0.265909 | 0.262727 | 0.271978 | 0.281332 | 4.170e-05 |
| sort_map | 3200000 | clang | 0.256828, 0.252614, 0.252010, 0.250547, 0.241600, 0.240772, 0.252149, 0.257804, 0.258864 | 0.240772 | 0.252149 | 0.258864 | 3.759e-05 |
| sort_map | 3200000 | rust | 0.182844, 0.162739, 0.182511, 0.163269, 0.170475, 0.168184, 0.166446, 0.174428, 0.172803 | 0.162739 | 0.170475 | 0.182844 | 4.914e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007379 | 0.007444 | 0.000065 | +0.88% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.026143 | 0.026114 | -0.000029 | -0.11% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.098304 | 0.099974 | 0.001670 | +1.70% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001624 | 0.001656 | 0.000032 | +1.97% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003256 | 0.003259 | 0.000003 | +0.09% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010004 | 0.010344 | 0.000340 | +3.40% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003933 | 0.003933 | 0.000000 | +0.00% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013587 | 0.013442 | -0.000145 | -1.07% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051312 | 0.051347 | 0.000035 | +0.07% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006263 | 0.006073 | -0.000190 | -3.03% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.021343 | 0.021421 | 0.000078 | +0.37% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081818 | 0.081867 | 0.000049 | +0.06% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.009022 | 0.008942 | -0.000080 | -0.89% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.039962 | 0.039090 | -0.000872 | -2.18% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.312619 | 0.343852 | 0.031233 | +9.99% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.51x; 64000000->256000000: 3.83x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.97x; 4096->16384: 3.17x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.42x; 400000->1600000: 3.82x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.53x; 2000000->8000000: 3.82x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.37x; 800000->3200000: 8.80x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251496 | 251360 | 251764 | 251760 | 251760 | 252348 |
| dir_walk | 16384 | 20896 | 20900 | 20900 | 20900 | 20900 | 20908 |
| json_filter | 1600000 | 107228 | 107272 | 107556 | 107796 | 107528 | 108160 |
| expr_interp | 8000000 | 501504 | 501432 | 501756 | 502004 | 502000 | 501992 |
| sort_map | 3200000 | 26440 | 26508 | 26764 | 26756 | 26764 | 27360 |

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
| literal_search | 256000000 (buffer bytes) | 0.362446 | 0.089190 | 0.093646 | 0.074113 | 3.87x | 4.89x | 4.06x | 3.63x | 1.27x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.012140 | 0.013339 | 0.009851 | 0.010449 | 1.23x | 1.16x | 0.91x | 1.17x | 1.03x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.156311 | 0.054334 | 0.070729 | 0.045958 | 2.21x | 3.40x | 2.88x | 3.04x | 1.22x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.366374 | 0.099536 | 0.090611 | 0.092094 | 4.04x | 3.98x | 3.68x | 4.48x | 1.08x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.329664 | 0.263211 | 0.271978 | 0.252149 | 1.21x | 1.31x | 1.25x | 0.96x | 1.54x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.024607 | 0.025017 | 0.025905 | 1.665e-07 | 0.006214 | 0.006797 | 0.008189 | 4.857e-07 | 3.44x | 4.45x | 3.68x | 3.36x | 1.20x |
| 64000000 | 0.092288 | 0.092826 | 0.094592 | 6.121e-07 | 0.021836 | 0.022520 | 0.025549 | 1.194e-06 | 3.79x | 5.08x | 4.12x | 3.55x | 1.19x |
| 256000000 | 0.358038 | 0.362446 | 0.369359 | 1.441e-05 | 0.084761 | 0.089190 | 0.104054 | 3.909e-05 | 3.87x | 4.89x | 4.06x | 3.63x | 1.27x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001504 | 0.001614 | 0.001698 | 2.263e-09 | 0.001741 | 0.001773 | 0.001829 | 5.387e-10 | 1.00x | 1.01x | 0.91x | 0.97x | 1.01x |
| 4096 | 0.003330 | 0.003384 | 0.003497 | 2.658e-09 | 0.003642 | 0.003662 | 0.003893 | 6.698e-09 | 1.06x | 1.06x | 0.92x | 1.04x | 1.00x |
| 16384 | 0.010785 | 0.012140 | 0.014723 | 1.154e-06 | 0.012117 | 0.013339 | 0.013952 | 3.496e-07 | 1.23x | 1.16x | 0.91x | 1.17x | 1.03x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.010354 | 0.010434 | 0.010761 | 1.602e-08 | 0.003879 | 0.004317 | 0.004494 | 4.000e-08 | 2.02x | 2.81x | 2.42x | 2.65x | 1.23x |
| 400000 | 0.038600 | 0.039474 | 0.040281 | 2.473e-07 | 0.013889 | 0.014263 | 0.014909 | 1.071e-07 | 2.11x | 3.28x | 2.77x | 2.94x | 1.20x |
| 1600000 | 0.155739 | 0.156311 | 0.157010 | 2.525e-07 | 0.053863 | 0.054334 | 0.055519 | 3.191e-07 | 2.21x | 3.40x | 2.88x | 3.04x | 1.22x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.023922 | 0.024123 | 0.024447 | 2.954e-08 | 0.007101 | 0.007272 | 0.007849 | 4.569e-08 | 3.55x | 3.60x | 3.32x | 3.97x | 1.02x |
| 2000000 | 0.091527 | 0.091895 | 0.092362 | 6.395e-08 | 0.024849 | 0.025501 | 0.025715 | 6.723e-08 | 3.84x | 3.88x | 3.60x | 4.29x | 1.06x |
| 8000000 | 0.365196 | 0.366374 | 0.367717 | 5.419e-07 | 0.098537 | 0.099536 | 0.100869 | 5.002e-07 | 4.04x | 3.98x | 3.68x | 4.48x | 1.08x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.011613 | 0.012641 | 0.013489 | 3.559e-07 | 0.013776 | 0.013849 | 0.014220 | 2.739e-08 | 0.94x | 0.98x | 0.91x | 1.41x | 1.71x |
| 800000 | 0.058392 | 0.060297 | 0.062355 | 1.478e-06 | 0.056304 | 0.058221 | 0.058873 | 5.872e-07 | 1.05x | 1.10x | 1.04x | 1.54x | 1.77x |
| 3200000 | 0.302266 | 0.329664 | 0.359856 | 3.667e-04 | 0.256537 | 0.263211 | 0.268647 | 1.654e-05 | 1.21x | 1.31x | 1.25x | 0.96x | 1.54x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.025011, 0.024976, 0.025625, 0.025536, 0.024833, 0.025017, 0.025530, 0.024607, 0.025905 | 0.024607 | 0.025017 | 0.025905 | 1.665e-07 |
| literal_search | 16000000 | rust-safe | 0.006730, 0.006577, 0.006797, 0.006214, 0.006365, 0.008189, 0.007328, 0.007893, 0.007924 | 0.006214 | 0.006797 | 0.008189 | 4.857e-07 |
| literal_search | 64000000 | talma-safe | 0.092814, 0.092810, 0.093097, 0.094421, 0.092380, 0.092826, 0.094592, 0.092288, 0.093553 | 0.092288 | 0.092826 | 0.094592 | 6.121e-07 |
| literal_search | 64000000 | rust-safe | 0.023394, 0.025549, 0.022196, 0.022435, 0.023676, 0.022265, 0.023766, 0.021836, 0.022520 | 0.021836 | 0.022520 | 0.025549 | 1.194e-06 |
| literal_search | 256000000 | talma-safe | 0.361544, 0.358038, 0.364144, 0.364551, 0.359396, 0.360244, 0.362446, 0.369359, 0.369192 | 0.358038 | 0.362446 | 0.369359 | 1.441e-05 |
| literal_search | 256000000 | rust-safe | 0.104054, 0.084761, 0.089279, 0.085962, 0.084957, 0.088546, 0.089190, 0.099293, 0.090563 | 0.084761 | 0.089190 | 0.104054 | 3.909e-05 |
| dir_walk | 1024 | talma-safe | 0.001614, 0.001504, 0.001619, 0.001698, 0.001647, 0.001613, 0.001608, 0.001614, 0.001606 | 0.001504 | 0.001614 | 0.001698 | 2.263e-09 |
| dir_walk | 1024 | rust-safe | 0.001741, 0.001770, 0.001774, 0.001754, 0.001773, 0.001757, 0.001781, 0.001773, 0.001829 | 0.001741 | 0.001773 | 0.001829 | 5.387e-10 |
| dir_walk | 4096 | talma-safe | 0.003475, 0.003384, 0.003378, 0.003439, 0.003428, 0.003497, 0.003330, 0.003371, 0.003373 | 0.003330 | 0.003384 | 0.003497 | 2.658e-09 |
| dir_walk | 4096 | rust-safe | 0.003642, 0.003893, 0.003785, 0.003717, 0.003651, 0.003647, 0.003772, 0.003662, 0.003655 | 0.003642 | 0.003662 | 0.003893 | 6.698e-09 |
| dir_walk | 16384 | talma-safe | 0.010785, 0.012140, 0.014723, 0.012032, 0.011838, 0.012931, 0.013041, 0.013038, 0.011512 | 0.010785 | 0.012140 | 0.014723 | 1.154e-06 |
| dir_walk | 16384 | rust-safe | 0.012455, 0.013339, 0.013635, 0.012547, 0.013952, 0.013675, 0.013208, 0.013350, 0.012117 | 0.012117 | 0.013339 | 0.013952 | 3.496e-07 |
| json_filter | 100000 | talma-safe | 0.010369, 0.010414, 0.010492, 0.010354, 0.010611, 0.010595, 0.010434, 0.010432, 0.010761 | 0.010354 | 0.010434 | 0.010761 | 1.602e-08 |
| json_filter | 100000 | rust-safe | 0.004346, 0.004267, 0.003879, 0.003995, 0.004489, 0.004494, 0.004430, 0.004289, 0.004317 | 0.003879 | 0.004317 | 0.004494 | 4.000e-08 |
| json_filter | 400000 | talma-safe | 0.038870, 0.038600, 0.039289, 0.039474, 0.039362, 0.039676, 0.040063, 0.039581, 0.040281 | 0.038600 | 0.039474 | 0.040281 | 2.473e-07 |
| json_filter | 400000 | rust-safe | 0.013995, 0.013889, 0.014263, 0.014000, 0.014280, 0.014197, 0.014438, 0.014909, 0.014758 | 0.013889 | 0.014263 | 0.014909 | 1.071e-07 |
| json_filter | 1600000 | talma-safe | 0.156791, 0.156788, 0.157010, 0.156311, 0.155787, 0.155757, 0.155739, 0.156778, 0.155865 | 0.155739 | 0.156311 | 0.157010 | 2.525e-07 |
| json_filter | 1600000 | rust-safe | 0.054266, 0.053863, 0.054334, 0.053944, 0.055519, 0.054306, 0.054647, 0.055328, 0.055104 | 0.053863 | 0.054334 | 0.055519 | 3.191e-07 |
| expr_interp | 500000 | talma-safe | 0.024058, 0.024359, 0.024058, 0.024414, 0.024226, 0.023922, 0.024123, 0.024097, 0.024447 | 0.023922 | 0.024123 | 0.024447 | 2.954e-08 |
| expr_interp | 500000 | rust-safe | 0.007495, 0.007496, 0.007101, 0.007201, 0.007272, 0.007499, 0.007265, 0.007849, 0.007255 | 0.007101 | 0.007272 | 0.007849 | 4.569e-08 |
| expr_interp | 2000000 | talma-safe | 0.092137, 0.092068, 0.091527, 0.091895, 0.092304, 0.092362, 0.091893, 0.091792, 0.091787 | 0.091527 | 0.091895 | 0.092362 | 6.395e-08 |
| expr_interp | 2000000 | rust-safe | 0.025501, 0.025352, 0.025576, 0.025138, 0.025501, 0.025683, 0.024849, 0.025715, 0.025455 | 0.024849 | 0.025501 | 0.025715 | 6.723e-08 |
| expr_interp | 8000000 | talma-safe | 0.367184, 0.367088, 0.365974, 0.366374, 0.367251, 0.367717, 0.366250, 0.365196, 0.366299 | 0.365196 | 0.366374 | 0.367717 | 5.419e-07 |
| expr_interp | 8000000 | rust-safe | 0.100811, 0.099119, 0.099536, 0.099525, 0.100011, 0.098537, 0.099532, 0.099961, 0.100869 | 0.098537 | 0.099536 | 0.100869 | 5.002e-07 |
| sort_map | 200000 | talma-safe | 0.011818, 0.011757, 0.012877, 0.013489, 0.012641, 0.012686, 0.011613, 0.012913, 0.012217 | 0.011613 | 0.012641 | 0.013489 | 3.559e-07 |
| sort_map | 200000 | rust-safe | 0.013873, 0.014195, 0.013776, 0.014104, 0.013849, 0.014220, 0.013827, 0.013821, 0.013841 | 0.013776 | 0.013849 | 0.014220 | 2.739e-08 |
| sort_map | 800000 | talma-safe | 0.061453, 0.058392, 0.062355, 0.061895, 0.059907, 0.060297, 0.059923, 0.061705, 0.059763 | 0.058392 | 0.060297 | 0.062355 | 1.478e-06 |
| sort_map | 800000 | rust-safe | 0.057220, 0.058265, 0.058221, 0.057892, 0.058477, 0.058792, 0.058873, 0.057762, 0.056304 | 0.056304 | 0.058221 | 0.058873 | 5.872e-07 |
| sort_map | 3200000 | talma-safe | 0.342885, 0.359856, 0.331846, 0.345400, 0.307118, 0.329664, 0.302266, 0.315632, 0.305459 | 0.302266 | 0.329664 | 0.359856 | 3.667e-04 |
| sort_map | 3200000 | rust-safe | 0.264664, 0.258231, 0.263925, 0.263211, 0.268293, 0.256537, 0.262532, 0.258385, 0.268647 | 0.256537 | 0.263211 | 0.268647 | 1.654e-05 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267656 | 252280 | 251764 | 251760 | 251760 | 251496 | 252348 |
| dir_walk | 16384 | 20908 | 20908 | 20900 | 20900 | 20900 | 20896 | 20908 |
| json_filter | 1600000 | 107308 | 108156 | 107556 | 107796 | 107528 | 107228 | 108160 |
| expr_interp | 8000000 | 501512 | 502360 | 501756 | 502004 | 502000 | 501504 | 501992 |
| sort_map | 3200000 | 26448 | 27340 | 26764 | 26756 | 26764 | 26440 | 27360 |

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
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.099974 | 0.093646 | 0.074113 | 0.070021 (raw Rust) | 1.07x | 1.35x | 1.43x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.010344 | 0.009851 | 0.010449 | 0.012919 (raw Rust) | 1.05x | 0.99x | 0.80x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.051347 | 0.070729 | 0.045958 | 0.044603 (raw Rust) | 0.73x | 1.12x | 1.15x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.081867 | 0.090611 | 0.092094 | 0.092126 (raw Rust) | 0.90x | 0.89x | 0.89x | - |
| T-W5 | not met | raw | sort_map, 3200000 (i64 elements) | 0.343852 | 0.271978 | 0.252149 | 0.170475 (raw Rust) | 1.26x | 1.36x | 2.02x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.362446 | 0.093646 | 0.074113 | 0.089190 (safe Rust) | 3.87x | 4.89x | 4.06x | Safe Talma/raw Talma 3.63x; Safe Rust/raw Rust 1.27x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.012140 | 0.009851 | 0.010449 | 0.013339 (safe Rust) | 1.23x | 1.16x | 0.91x | Safe Talma/raw Talma 1.17x; Safe Rust/raw Rust 1.03x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.156311 | 0.070729 | 0.045958 | 0.054334 (safe Rust) | 2.21x | 3.40x | 2.88x | Safe Talma/raw Talma 3.04x; Safe Rust/raw Rust 1.22x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.366374 | 0.090611 | 0.092094 | 0.099536 (safe Rust) | 4.04x | 3.98x | 3.68x | Safe Talma/raw Talma 4.48x; Safe Rust/raw Rust 1.08x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.329664 | 0.271978 | 0.252149 | 0.263211 (safe Rust) | 1.21x | 1.31x | 1.25x | Safe Talma/raw Talma 0.96x; Safe Rust/raw Rust 1.54x |


## Workload Callgrind preflight

Tier `borrow-alias-rule` preflight at the smallest workload sizes with parent `tier/checked-bulk-api` and the child working tree. Parent materialized at `/tmp/talma-borrowiYrVrS/parent` from `git archive tier/checked-bulk-api current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-borrowiYrVrS/parent`; both sides use `assembler/target/release/talma_assembler` (assembler source unchanged).

Parent compiler was built from `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` (1,759,195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`); child compiler was built from `current/frozen.clif` (1,948,767 bytes, sha256 `898995151ba33b7af39b304439fd8f6cdead61130bf18927da40e90e1affddba`) using the assembler binary above. Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-borrowiYrVrS/parent/stdlib/lib`, `/tmp/talma-borrowiYrVrS/parent/collections/lib`, and `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/borrow-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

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
