# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1947988 bytes, sha256 `f97bffb2a4a9f2a87b3c9780a46b11b485da235cd123775af641ddf1d7d9a2d0`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.221669 s (min 0.219067 s, max 0.222470 s, population variance 1.440e-06), peak RSS 160564 KiB, interposer malloc/free/live/requested bytes 3562788/41442/3521346/125513832. Scaling medians: single-file single M=250=0.004970 s, single M=500=0.009327 s, single M=1000=0.018632 s; modules modules K=10 per=25=0.004857 s, modules K=20 per=25=0.009085 s, modules K=40 per=25=0.017659 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.221669 |
| self-compile peak RSS (KiB) | 160564 |
| self-compile malloc count | 3562788 |
| self-compile free count | 41442 |
| self-compile live count | 3521346 |
| self-compile requested bytes | 125513832 |
| single M=250 median (s) | 0.004970 |
| single M=500 median (s) | 0.009327 |
| single M=1000 median (s) | 0.018632 |
| modules K=10 per=25 median (s) | 0.004857 |
| modules K=20 per=25 median (s) | 0.009085 |
| modules K=40 per=25 median (s) | 0.017659 |
| seed | `current/frozen.clif` (1947988 bytes, sha256 `f97bffb2a4a9f2a87b3c9780a46b11b485da235cd123775af641ddf1d7d9a2d0`) |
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
| seed size | 1947988 bytes |
| seed sha256 | `f97bffb2a4a9f2a87b3c9780a46b11b485da235cd123775af641ddf1d7d9a2d0` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.37 1.42 1.72 1/4654 1583 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000861 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` |
| parent source | /tmp/talma-borrowiYrVrS/parent/current/src/compiler.talma |
| parent lib | /tmp/talma-borrowiYrVrS/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-2fk040of/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3436458773 | 3439593173 | 3134400 | +0.0912% | `f97bffb2a4a9f2a87b3c9780a46b11b485da235cd123775af641ddf1d7d9a2d0` | `f97bffb2a4a9f2a87b3c9780a46b11b485da235cd123775af641ddf1d7d9a2d0` |
| single M=250 | 69384023 | 69421583 | 37560 | +0.0541% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 143428881 | 143498259 | 69378 | +0.0484% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 304646128 | 304779460 | 133332 | +0.0438% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 62278647 | 62316720 | 38073 | +0.0611% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 131420481 | 131491401 | 70920 | +0.0540% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 279918704 | 280054214 | 135510 | +0.0484% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.219067 | 0.221669 | 0.222470 | 1.440e-06 | 1947988 | `f97bffb2a4a9f2a87b3c9780a46b11b485da235cd123775af641ddf1d7d9a2d0` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 160564 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3562788 free=41442 live=3521346 requested_bytes=125513832`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 160564 |
| malloc count | 3562788 |
| free count | 41442 |
| live count | 3521346 |
| requested bytes | 125513832 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004829 | 0.004970 | 0.005181 | 9.415e-09 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.009008 | 0.009327 | 0.009808 | 8.219e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.88x |
| single M=1000 | 1000 | 0.018095 | 0.018632 | 0.019534 | 2.088e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.00x |

Step median ratios: single M=250->single M=500: 1.88x; single M=500->single M=1000: 2.00x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004747 | 0.004857 | 0.005635 | 7.571e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008778 | 0.009085 | 0.009382 | 5.541e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.87x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017194 | 0.017659 | 0.018329 | 1.565e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 1.94x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.87x; modules K=20 per=25->modules K=40 per=25: 1.94x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1947988 bytes, sha256 `f97bffb2a4a9f2a87b3c9780a46b11b485da235cd123775af641ddf1d7d9a2d0`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000861, 0.000912, 0.001036, 0.000956, 0.000937, 0.000927, 0.000915, 0.001010, 0.000921 | 0.000861 | 0.000927 | 0.001036 | 2.504e-09 |
| self-compile | child | 0.222155, 0.222470, 0.220699, 0.221979, 0.219067, 0.220221, 0.221669, 0.219685, 0.222455 | 0.219067 | 0.221669 | 0.222470 | 1.440e-06 |
| self-compile | parent | 0.198611, 0.196837, 0.200478, 0.199954, 0.199107, 0.199713, 0.197407, 0.202274, 0.195838 | 0.195838 | 0.199107 | 0.202274 | 3.515e-06 |
| controlled-input self-compile | child | 0.222155, 0.222470, 0.220699, 0.221979, 0.219067, 0.220221, 0.221669, 0.219685, 0.222455 | 0.219067 | 0.221669 | 0.222470 | 1.440e-06 |
| controlled-input self-compile | parent | 0.222795, 0.223196, 0.221741, 0.219363, 0.221611, 0.220612, 0.218794, 0.222037, 0.223396 | 0.218794 | 0.221741 | 0.223396 | 2.354e-06 |
| single M=250 | child | 0.004964, 0.004961, 0.004961, 0.004971, 0.005009, 0.004829, 0.005129, 0.004970, 0.005181 | 0.004829 | 0.004970 | 0.005181 | 9.415e-09 |
| single M=250 | parent | 0.005316, 0.004964, 0.005271, 0.004969, 0.004829, 0.005139, 0.005048, 0.005370, 0.004988 | 0.004829 | 0.005048 | 0.005370 | 3.052e-08 |
| single M=500 | child | 0.009723, 0.009327, 0.009008, 0.009527, 0.009808, 0.009496, 0.009109, 0.009046, 0.009085 | 0.009008 | 0.009327 | 0.009808 | 8.219e-08 |
| single M=500 | parent | 0.009478, 0.009162, 0.008605, 0.009168, 0.008980, 0.010538, 0.009148, 0.009760, 0.009301 | 0.008605 | 0.009168 | 0.010538 | 2.666e-07 |
| single M=1000 | child | 0.018632, 0.018095, 0.019067, 0.018724, 0.018949, 0.018247, 0.018183, 0.019534, 0.018272 | 0.018095 | 0.018632 | 0.019534 | 2.088e-07 |
| single M=1000 | parent | 0.019110, 0.018596, 0.018686, 0.018994, 0.018417, 0.018566, 0.018226, 0.018498, 0.018783 | 0.018226 | 0.018596 | 0.019110 | 6.844e-08 |
| modules K=10 per=25 | child | 0.004882, 0.004778, 0.005635, 0.005209, 0.004762, 0.005018, 0.004857, 0.004747, 0.004798 | 0.004747 | 0.004857 | 0.005635 | 7.571e-08 |
| modules K=10 per=25 | parent | 0.004711, 0.004929, 0.004753, 0.004776, 0.004763, 0.004782, 0.004686, 0.004792, 0.004888 | 0.004686 | 0.004776 | 0.004929 | 5.360e-09 |
| modules K=20 per=25 | child | 0.009312, 0.008855, 0.008780, 0.009350, 0.009308, 0.009054, 0.008778, 0.009382, 0.009085 | 0.008778 | 0.009085 | 0.009382 | 5.541e-08 |
| modules K=20 per=25 | parent | 0.008846, 0.008544, 0.008957, 0.008618, 0.008522, 0.008525, 0.009037, 0.008909, 0.008906 | 0.008522 | 0.008846 | 0.009037 | 3.834e-08 |
| modules K=40 per=25 | child | 0.018062, 0.018329, 0.017659, 0.017330, 0.017928, 0.017400, 0.018278, 0.017528, 0.017194 | 0.017194 | 0.017659 | 0.018329 | 1.565e-07 |
| modules K=40 per=25 | parent | 0.018427, 0.018491, 0.017689, 0.018292, 0.017496, 0.018130, 0.018314, 0.018296, 0.018265 | 0.017496 | 0.018292 | 0.018491 | 1.017e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`), parent source `/tmp/talma-borrowiYrVrS/parent/current/src/compiler.talma`, parent lib `/tmp/talma-borrowiYrVrS/parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.199107 | 0.221669 | 0.022562 | +11.33% |
| controlled-input self-compile median wall time (s) | 0.221741 | 0.221669 | -0.000072 | -0.03% |
| self-compile peak RSS (KiB) | 146800 | 160564 | 13764 | +9.38% |
| own-source compiler source bytes | 879850 | 943040 | 63190 | +7.18% |
| own-source CLIF bytes | 1759195 | 1947988 | 188793 | +10.73% |
| compiler .text bytes | 369111 | 413727 | 44616 | +12.09% |
| self-compile malloc | 3249870 | 3562788 | 312918 | +9.63% |
| self-compile free | 39049 | 41442 | 2393 | +6.13% |
| self-compile live | 3210821 | 3521346 | 310525 | +9.67% |
| self-compile requested_bytes | 115466056 | 125513832 | 10047776 | +8.70% |
| single M=250 median (s) | 0.005048 | 0.004970 | -0.000078 | -1.55% |
| single M=500 median (s) | 0.009168 | 0.009327 | 0.000159 | +1.73% |
| single M=1000 median (s) | 0.018596 | 0.018632 | 0.000036 | +0.19% |
| modules K=10 per=25 median (s) | 0.004776 | 0.004857 | 0.000081 | +1.70% |
| modules K=20 per=25 median (s) | 0.008846 | 0.009085 | 0.000239 | +2.70% |
| modules K=40 per=25 median (s) | 0.018292 | 0.017659 | -0.000633 | -3.46% |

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
| literal_search | 256000000 (buffer bytes) | 0.098842 | 0.232321 | 0.094155 | 0.066871 | 0.069937 | 0.43x | 1.05x | 1.48x | 1.41x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010811 | 0.009920 | 0.009782 | 0.009767 | 0.011279 | 1.09x | 1.11x | 1.11x | 0.96x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051222 | 0.244640 | 0.071049 | 0.045698 | 0.044297 | 0.21x | 0.72x | 1.12x | 1.16x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.082586 | 0.168430 | 0.095317 | 0.091547 | 0.092835 | 0.49x | 0.87x | 0.90x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.254675 | 0.446644 | 0.266018 | 0.252709 | 0.186632 | 0.57x | 0.96x | 1.01x | 1.36x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1947988 bytes, sha256 `f97bffb2a4a9f2a87b3c9780a46b11b485da235cd123775af641ddf1d7d9a2d0`) |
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
| host loadavg | 1.64 1.48 1.71 2/4662 1892 |
| cpu frequency | 5501.750 MHz |
| instrument floor | 0.000627 s (empty C process, best of 9) |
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
| 16000000 | 0.006430 | 0.006663 | 0.007595 | 1.757e-07 | 0.014648 | 0.014960 | 0.015596 | 7.708e-08 | 0.006338 | 0.006695 | 0.007315 | 9.982e-08 | 0.004682 | 0.005026 | 0.005502 | 7.247e-08 | 0.005215 | 0.005505 | 0.005788 | 3.317e-08 | 0.45x | 1.00x | 1.33x | 1.21x |
| 64000000 | 0.024415 | 0.025232 | 0.026529 | 4.378e-07 | 0.056356 | 0.059450 | 0.060281 | 1.887e-06 | 0.024274 | 0.024545 | 0.025563 | 1.645e-07 | 0.017350 | 0.017592 | 0.018477 | 1.277e-07 | 0.018148 | 0.018428 | 0.020063 | 4.750e-07 | 0.42x | 1.03x | 1.43x | 1.37x |
| 256000000 | 0.097533 | 0.098842 | 0.101176 | 1.099e-06 | 0.223953 | 0.232321 | 0.234282 | 2.022e-05 | 0.092560 | 0.094155 | 0.099100 | 3.265e-06 | 0.063883 | 0.066871 | 0.073177 | 6.434e-06 | 0.068152 | 0.069937 | 0.074701 | 3.978e-06 | 0.43x | 1.05x | 1.48x | 1.41x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001560 | 0.001644 | 0.001929 | 1.938e-08 | 0.001577 | 0.001632 | 0.001832 | 5.264e-09 | 0.001544 | 0.001586 | 0.001635 | 7.822e-10 | 0.001384 | 0.001524 | 0.001869 | 1.729e-08 | 0.001432 | 0.001689 | 0.001890 | 2.793e-08 | 1.01x | 1.04x | 1.08x | 0.97x |
| 4096 | 0.003239 | 0.003270 | 0.004246 | 9.361e-08 | 0.003076 | 0.003232 | 0.003293 | 3.154e-09 | 0.002979 | 0.003271 | 0.004043 | 8.141e-08 | 0.003207 | 0.003265 | 0.003400 | 3.627e-09 | 0.003673 | 0.003765 | 0.003863 | 3.667e-09 | 1.01x | 1.00x | 1.00x | 0.87x |
| 16384 | 0.010032 | 0.010811 | 0.013986 | 1.907e-06 | 0.009725 | 0.009920 | 0.011384 | 2.298e-07 | 0.009542 | 0.009782 | 0.010120 | 2.397e-08 | 0.009652 | 0.009767 | 0.011268 | 2.586e-07 | 0.011208 | 0.011279 | 0.011593 | 1.802e-08 | 1.09x | 1.11x | 1.11x | 0.96x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003938 | 0.003982 | 0.004181 | 7.538e-09 | 0.015593 | 0.015990 | 0.016097 | 3.827e-08 | 0.004986 | 0.005123 | 0.005559 | 3.246e-08 | 0.003431 | 0.003546 | 0.003705 | 5.909e-09 | 0.003491 | 0.003565 | 0.003803 | 9.797e-09 | 0.25x | 0.78x | 1.12x | 1.12x |
| 400000 | 0.013006 | 0.013437 | 0.014005 | 7.925e-08 | 0.060735 | 0.061561 | 0.062388 | 3.229e-07 | 0.017780 | 0.018321 | 0.019472 | 2.446e-07 | 0.011345 | 0.011580 | 0.012008 | 5.127e-08 | 0.011188 | 0.011367 | 0.012164 | 1.259e-07 | 0.22x | 0.73x | 1.16x | 1.18x |
| 1600000 | 0.050443 | 0.051222 | 0.052304 | 3.084e-07 | 0.242983 | 0.244640 | 0.247628 | 1.994e-06 | 0.070369 | 0.071049 | 0.071603 | 1.454e-07 | 0.045332 | 0.045698 | 0.046820 | 1.818e-07 | 0.043906 | 0.044297 | 0.044531 | 3.387e-08 | 0.21x | 0.72x | 1.12x | 1.16x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005410 | 0.005978 | 0.006264 | 6.072e-08 | 0.010986 | 0.011496 | 0.012629 | 2.470e-07 | 0.006053 | 0.006985 | 0.007556 | 3.607e-07 | 0.005970 | 0.006356 | 0.007084 | 1.235e-07 | 0.006010 | 0.006463 | 0.007464 | 2.214e-07 | 0.52x | 0.86x | 0.94x | 0.92x |
| 2000000 | 0.020236 | 0.021233 | 0.021618 | 1.710e-07 | 0.042226 | 0.042686 | 0.043505 | 1.596e-07 | 0.021972 | 0.023178 | 0.025782 | 9.078e-07 | 0.022969 | 0.023360 | 0.023688 | 5.204e-08 | 0.022855 | 0.024035 | 0.024173 | 1.623e-07 | 0.50x | 0.92x | 0.91x | 0.88x |
| 8000000 | 0.080704 | 0.082586 | 0.083225 | 6.004e-07 | 0.166906 | 0.168430 | 0.169253 | 5.344e-07 | 0.091334 | 0.095317 | 0.096731 | 2.328e-06 | 0.089987 | 0.091547 | 0.092266 | 4.779e-07 | 0.091489 | 0.092835 | 0.094089 | 5.769e-07 | 0.49x | 0.87x | 0.90x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.007991 | 0.008437 | 0.009317 | 1.763e-07 | 0.020661 | 0.020693 | 0.021309 | 4.144e-08 | 0.013547 | 0.013599 | 0.013650 | 9.967e-10 | 0.012332 | 0.012631 | 0.013614 | 1.847e-07 | 0.007251 | 0.007632 | 0.008105 | 8.507e-08 | 0.41x | 0.62x | 0.67x | 1.11x |
| 800000 | 0.034904 | 0.037616 | 0.038825 | 2.440e-06 | 0.087179 | 0.089810 | 0.093606 | 2.722e-06 | 0.055793 | 0.056392 | 0.057443 | 3.946e-07 | 0.051485 | 0.052762 | 0.053991 | 6.566e-07 | 0.032007 | 0.033536 | 0.035399 | 1.404e-06 | 0.42x | 0.67x | 0.71x | 1.12x |
| 3200000 | 0.221116 | 0.254675 | 0.310814 | 8.546e-04 | 0.431753 | 0.446644 | 0.481622 | 3.690e-04 | 0.263082 | 0.266018 | 0.269305 | 4.168e-06 | 0.249312 | 0.252709 | 0.275403 | 5.333e-05 | 0.172292 | 0.186632 | 0.247797 | 7.093e-04 | 0.57x | 0.96x | 1.01x | 1.36x |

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
| empty-process floor | control | control | 0.000930, 0.000998, 0.000876, 0.000633, 0.000823, 0.000913, 0.000685, 0.000632, 0.000627 | 0.000627 | 0.000823 | 0.000998 | 1.930e-08 |
| literal_search | 16000000 | talma | 0.006575, 0.007468, 0.006663, 0.006430, 0.006468, 0.006473, 0.007018, 0.007595, 0.007056 | 0.006430 | 0.006663 | 0.007595 | 1.757e-07 |
| literal_search | 16000000 | talma-parent | 0.007017, 0.007028, 0.007394, 0.006788, 0.006926, 0.007384, 0.007344, 0.008101, 0.007243 | 0.006788 | 0.007243 | 0.008101 | 1.326e-07 |
| literal_search | 16000000 | c0 | 0.014809, 0.014766, 0.014746, 0.015596, 0.014960, 0.014648, 0.014975, 0.015163, 0.015181 | 0.014648 | 0.014960 | 0.015596 | 7.708e-08 |
| literal_search | 16000000 | c2 | 0.006453, 0.007085, 0.006695, 0.006570, 0.006338, 0.006636, 0.007315, 0.007155, 0.006849 | 0.006338 | 0.006695 | 0.007315 | 9.982e-08 |
| literal_search | 16000000 | clang | 0.005026, 0.004824, 0.004682, 0.004965, 0.005167, 0.005481, 0.004864, 0.005502, 0.005218 | 0.004682 | 0.005026 | 0.005502 | 7.247e-08 |
| literal_search | 16000000 | rust | 0.005356, 0.005616, 0.005505, 0.005683, 0.005788, 0.005709, 0.005339, 0.005472, 0.005215 | 0.005215 | 0.005505 | 0.005788 | 3.317e-08 |
| literal_search | 64000000 | talma | 0.024415, 0.026529, 0.025316, 0.025232, 0.024852, 0.026267, 0.025221, 0.025980, 0.024909 | 0.024415 | 0.025232 | 0.026529 | 4.378e-07 |
| literal_search | 64000000 | talma-parent | 0.026019, 0.025512, 0.024599, 0.025676, 0.025588, 0.024561, 0.026480, 0.025486, 0.025059 | 0.024561 | 0.025512 | 0.026480 | 3.474e-07 |
| literal_search | 64000000 | c0 | 0.059672, 0.059599, 0.059450, 0.059819, 0.060281, 0.057380, 0.058635, 0.056356, 0.056781 | 0.056356 | 0.059450 | 0.060281 | 1.887e-06 |
| literal_search | 64000000 | c2 | 0.025563, 0.024545, 0.024469, 0.024274, 0.024629, 0.025198, 0.024447, 0.024862, 0.024334 | 0.024274 | 0.024545 | 0.025563 | 1.645e-07 |
| literal_search | 64000000 | clang | 0.017666, 0.017367, 0.017592, 0.017350, 0.018477, 0.017739, 0.017374, 0.018110, 0.017545 | 0.017350 | 0.017592 | 0.018477 | 1.277e-07 |
| literal_search | 64000000 | rust | 0.018409, 0.018679, 0.018347, 0.020063, 0.018186, 0.018428, 0.018148, 0.019402, 0.019806 | 0.018148 | 0.018428 | 0.020063 | 4.750e-07 |
| literal_search | 256000000 | talma | 0.101176, 0.099444, 0.098577, 0.097807, 0.099890, 0.098865, 0.098842, 0.097533, 0.098367 | 0.097533 | 0.098842 | 0.101176 | 1.099e-06 |
| literal_search | 256000000 | talma-parent | 0.099946, 0.096891, 0.096444, 0.095486, 0.099861, 0.098561, 0.096106, 0.101543, 0.097225 | 0.095486 | 0.097225 | 0.101543 | 3.808e-06 |
| literal_search | 256000000 | c0 | 0.234282, 0.223953, 0.233222, 0.224323, 0.232321, 0.224585, 0.233296, 0.233122, 0.224150 | 0.223953 | 0.232321 | 0.234282 | 2.022e-05 |
| literal_search | 256000000 | c2 | 0.094219, 0.093028, 0.093999, 0.093193, 0.094956, 0.094155, 0.094316, 0.099100, 0.092560 | 0.092560 | 0.094155 | 0.099100 | 3.265e-06 |
| literal_search | 256000000 | clang | 0.069397, 0.066107, 0.067529, 0.065204, 0.073177, 0.066871, 0.063883, 0.066353, 0.067938 | 0.063883 | 0.066871 | 0.073177 | 6.434e-06 |
| literal_search | 256000000 | rust | 0.068973, 0.069100, 0.074701, 0.072011, 0.069063, 0.071571, 0.068152, 0.069937, 0.072137 | 0.068152 | 0.069937 | 0.074701 | 3.978e-06 |
| dir_walk | 1024 | talma | 0.001753, 0.001914, 0.001860, 0.001644, 0.001929, 0.001560, 0.001606, 0.001599, 0.001604 | 0.001560 | 0.001644 | 0.001929 | 1.938e-08 |
| dir_walk | 1024 | talma-parent | 0.001484, 0.001600, 0.001697, 0.001638, 0.001576, 0.001588, 0.001620, 0.001598, 0.001577 | 0.001484 | 0.001598 | 0.001697 | 2.879e-09 |
| dir_walk | 1024 | c0 | 0.001632, 0.001642, 0.001653, 0.001597, 0.001589, 0.001577, 0.001597, 0.001638, 0.001832 | 0.001577 | 0.001632 | 0.001832 | 5.264e-09 |
| dir_walk | 1024 | c2 | 0.001616, 0.001624, 0.001586, 0.001614, 0.001583, 0.001571, 0.001575, 0.001635, 0.001544 | 0.001544 | 0.001586 | 0.001635 | 7.822e-10 |
| dir_walk | 1024 | clang | 0.001629, 0.001869, 0.001590, 0.001384, 0.001505, 0.001513, 0.001632, 0.001450, 0.001524 | 0.001384 | 0.001524 | 0.001869 | 1.729e-08 |
| dir_walk | 1024 | rust | 0.001449, 0.001432, 0.001503, 0.001890, 0.001502, 0.001689, 0.001770, 0.001764, 0.001833 | 0.001432 | 0.001689 | 0.001890 | 2.793e-08 |
| dir_walk | 4096 | talma | 0.003467, 0.003270, 0.004246, 0.003340, 0.003258, 0.003247, 0.003239, 0.003242, 0.003513 | 0.003239 | 0.003270 | 0.004246 | 9.361e-08 |
| dir_walk | 4096 | talma-parent | 0.003237, 0.003397, 0.003249, 0.003289, 0.003215, 0.003207, 0.003259, 0.003256, 0.003314 | 0.003207 | 0.003256 | 0.003397 | 3.029e-09 |
| dir_walk | 4096 | c0 | 0.003243, 0.003190, 0.003076, 0.003293, 0.003228, 0.003232, 0.003237, 0.003241, 0.003219 | 0.003076 | 0.003232 | 0.003293 | 3.154e-09 |
| dir_walk | 4096 | c2 | 0.003271, 0.003124, 0.002979, 0.003187, 0.003244, 0.004043, 0.003363, 0.003286, 0.003486 | 0.002979 | 0.003271 | 0.004043 | 8.141e-08 |
| dir_walk | 4096 | clang | 0.003269, 0.003400, 0.003267, 0.003207, 0.003248, 0.003208, 0.003226, 0.003344, 0.003265 | 0.003207 | 0.003265 | 0.003400 | 3.627e-09 |
| dir_walk | 4096 | rust | 0.003863, 0.003778, 0.003765, 0.003729, 0.003676, 0.003811, 0.003673, 0.003782, 0.003698 | 0.003673 | 0.003765 | 0.003863 | 3.667e-09 |
| dir_walk | 16384 | talma | 0.012807, 0.010811, 0.013276, 0.011291, 0.013986, 0.010673, 0.010200, 0.010462, 0.010032 | 0.010032 | 0.010811 | 0.013986 | 1.907e-06 |
| dir_walk | 16384 | talma-parent | 0.011152, 0.012298, 0.009934, 0.014987, 0.013418, 0.009939, 0.009962, 0.009903, 0.010011 | 0.009903 | 0.010011 | 0.014987 | 3.135e-06 |
| dir_walk | 16384 | c0 | 0.009836, 0.009763, 0.011384, 0.009863, 0.009725, 0.009920, 0.010096, 0.010068, 0.009981 | 0.009725 | 0.009920 | 0.011384 | 2.298e-07 |
| dir_walk | 16384 | c2 | 0.009782, 0.009542, 0.009961, 0.009765, 0.009688, 0.009790, 0.010120, 0.009835, 0.009726 | 0.009542 | 0.009782 | 0.010120 | 2.397e-08 |
| dir_walk | 16384 | clang | 0.011268, 0.009652, 0.009670, 0.010387, 0.009769, 0.009668, 0.009767, 0.009807, 0.009690 | 0.009652 | 0.009767 | 0.011268 | 2.586e-07 |
| dir_walk | 16384 | rust | 0.011210, 0.011208, 0.011250, 0.011593, 0.011464, 0.011279, 0.011244, 0.011451, 0.011468 | 0.011208 | 0.011279 | 0.011593 | 1.802e-08 |
| json_filter | 100000 | talma | 0.003951, 0.003967, 0.003982, 0.003945, 0.004181, 0.004156, 0.004052, 0.003938, 0.003987 | 0.003938 | 0.003982 | 0.004181 | 7.538e-09 |
| json_filter | 100000 | talma-parent | 0.004104, 0.003976, 0.003970, 0.004067, 0.003963, 0.004415, 0.003765, 0.003932, 0.003969 | 0.003765 | 0.003970 | 0.004415 | 2.759e-08 |
| json_filter | 100000 | c0 | 0.015593, 0.015660, 0.016093, 0.016008, 0.016056, 0.015643, 0.015990, 0.016097, 0.015980 | 0.015593 | 0.015990 | 0.016097 | 3.827e-08 |
| json_filter | 100000 | c2 | 0.005120, 0.005124, 0.005431, 0.005008, 0.004986, 0.005559, 0.005139, 0.005123, 0.005098 | 0.004986 | 0.005123 | 0.005559 | 3.246e-08 |
| json_filter | 100000 | clang | 0.003546, 0.003705, 0.003529, 0.003538, 0.003549, 0.003584, 0.003644, 0.003481, 0.003431 | 0.003431 | 0.003546 | 0.003705 | 5.909e-09 |
| json_filter | 100000 | rust | 0.003728, 0.003803, 0.003592, 0.003535, 0.003491, 0.003565, 0.003513, 0.003523, 0.003594 | 0.003491 | 0.003565 | 0.003803 | 9.797e-09 |
| json_filter | 400000 | talma | 0.013560, 0.013177, 0.013469, 0.013006, 0.013487, 0.013437, 0.013079, 0.014005, 0.013404 | 0.013006 | 0.013437 | 0.014005 | 7.925e-08 |
| json_filter | 400000 | talma-parent | 0.013100, 0.013349, 0.013008, 0.013595, 0.013055, 0.013172, 0.013362, 0.013084, 0.013294 | 0.013008 | 0.013172 | 0.013595 | 3.223e-08 |
| json_filter | 400000 | c0 | 0.061664, 0.060813, 0.060735, 0.061561, 0.060873, 0.061104, 0.062132, 0.061816, 0.062388 | 0.060735 | 0.061561 | 0.062388 | 3.229e-07 |
| json_filter | 400000 | c2 | 0.019472, 0.018389, 0.018321, 0.019122, 0.018282, 0.018062, 0.017780, 0.018232, 0.018350 | 0.017780 | 0.018321 | 0.019472 | 2.446e-07 |
| json_filter | 400000 | clang | 0.011345, 0.011804, 0.011580, 0.011579, 0.012008, 0.011888, 0.011564, 0.011394, 0.011940 | 0.011345 | 0.011580 | 0.012008 | 5.127e-08 |
| json_filter | 400000 | rust | 0.011991, 0.012079, 0.011616, 0.012164, 0.011335, 0.011188, 0.011316, 0.011367, 0.011360 | 0.011188 | 0.011367 | 0.012164 | 1.259e-07 |
| json_filter | 1600000 | talma | 0.051980, 0.051068, 0.051222, 0.050837, 0.050830, 0.050443, 0.051442, 0.052304, 0.051536 | 0.050443 | 0.051222 | 0.052304 | 3.084e-07 |
| json_filter | 1600000 | talma-parent | 0.050671, 0.052052, 0.051196, 0.051208, 0.051248, 0.051453, 0.051928, 0.051001, 0.052057 | 0.050671 | 0.051248 | 0.052057 | 2.139e-07 |
| json_filter | 1600000 | c0 | 0.245796, 0.243680, 0.245157, 0.246081, 0.243193, 0.244565, 0.247628, 0.242983, 0.244640 | 0.242983 | 0.244640 | 0.247628 | 1.994e-06 |
| json_filter | 1600000 | c2 | 0.070666, 0.071310, 0.071042, 0.070369, 0.071597, 0.071271, 0.071603, 0.071049, 0.071021 | 0.070369 | 0.071049 | 0.071603 | 1.454e-07 |
| json_filter | 1600000 | clang | 0.045354, 0.045683, 0.046820, 0.045698, 0.045563, 0.046021, 0.045944, 0.045332, 0.045979 | 0.045332 | 0.045698 | 0.046820 | 1.818e-07 |
| json_filter | 1600000 | rust | 0.044007, 0.044178, 0.044297, 0.044323, 0.044333, 0.043906, 0.044342, 0.044085, 0.044531 | 0.043906 | 0.044297 | 0.044531 | 3.387e-08 |
| expr_interp | 500000 | talma | 0.005916, 0.006264, 0.005776, 0.006233, 0.005410, 0.005978, 0.006120, 0.006066, 0.005896 | 0.005410 | 0.005978 | 0.006264 | 6.072e-08 |
| expr_interp | 500000 | talma-parent | 0.005992, 0.006155, 0.006540, 0.005442, 0.005921, 0.005377, 0.005480, 0.006342, 0.006180 | 0.005377 | 0.005992 | 0.006540 | 1.561e-07 |
| expr_interp | 500000 | c0 | 0.011536, 0.011917, 0.011309, 0.011177, 0.010986, 0.011881, 0.012629, 0.011496, 0.011006 | 0.010986 | 0.011496 | 0.012629 | 2.470e-07 |
| expr_interp | 500000 | c2 | 0.006062, 0.006613, 0.006053, 0.006154, 0.007553, 0.006985, 0.007556, 0.007150, 0.007441 | 0.006053 | 0.006985 | 0.007556 | 3.607e-07 |
| expr_interp | 500000 | clang | 0.006066, 0.006077, 0.006342, 0.007084, 0.006587, 0.006561, 0.006830, 0.005970, 0.006356 | 0.005970 | 0.006356 | 0.007084 | 1.235e-07 |
| expr_interp | 500000 | rust | 0.006010, 0.006184, 0.006463, 0.006141, 0.006243, 0.006915, 0.007464, 0.006734, 0.007103 | 0.006010 | 0.006463 | 0.007464 | 2.214e-07 |
| expr_interp | 2000000 | talma | 0.020236, 0.021618, 0.021558, 0.021076, 0.021100, 0.020738, 0.021488, 0.021288, 0.021233 | 0.020236 | 0.021233 | 0.021618 | 1.710e-07 |
| expr_interp | 2000000 | talma-parent | 0.021126, 0.021515, 0.021222, 0.022717, 0.020796, 0.020521, 0.022677, 0.020815, 0.021471 | 0.020521 | 0.021222 | 0.022717 | 5.514e-07 |
| expr_interp | 2000000 | c0 | 0.042588, 0.042659, 0.043289, 0.042979, 0.042226, 0.042686, 0.043096, 0.043505, 0.042378 | 0.042226 | 0.042686 | 0.043505 | 1.596e-07 |
| expr_interp | 2000000 | c2 | 0.023437, 0.021972, 0.023178, 0.023027, 0.023555, 0.022981, 0.025782, 0.023456, 0.023144 | 0.021972 | 0.023178 | 0.025782 | 9.078e-07 |
| expr_interp | 2000000 | clang | 0.023360, 0.023688, 0.023322, 0.023335, 0.023557, 0.023535, 0.022969, 0.023599, 0.023071 | 0.022969 | 0.023360 | 0.023688 | 5.204e-08 |
| expr_interp | 2000000 | rust | 0.024126, 0.023924, 0.024173, 0.023565, 0.024035, 0.024058, 0.022855, 0.023682, 0.024164 | 0.022855 | 0.024035 | 0.024173 | 1.623e-07 |
| expr_interp | 8000000 | talma | 0.082586, 0.083225, 0.083200, 0.082452, 0.081829, 0.081915, 0.083088, 0.080704, 0.082771 | 0.080704 | 0.082586 | 0.083225 | 6.004e-07 |
| expr_interp | 8000000 | talma-parent | 0.083502, 0.081079, 0.083790, 0.081583, 0.081042, 0.081827, 0.082720, 0.083577, 0.082823 | 0.081042 | 0.082720 | 0.083790 | 1.043e-06 |
| expr_interp | 8000000 | c0 | 0.166906, 0.168430, 0.168691, 0.168201, 0.168528, 0.168692, 0.169253, 0.167172, 0.167620 | 0.166906 | 0.168430 | 0.169253 | 5.344e-07 |
| expr_interp | 8000000 | c2 | 0.091334, 0.093484, 0.095317, 0.095323, 0.096266, 0.096731, 0.094429, 0.095578, 0.095028 | 0.091334 | 0.095317 | 0.096731 | 2.328e-06 |
| expr_interp | 8000000 | clang | 0.091852, 0.091648, 0.091682, 0.091362, 0.092266, 0.089987, 0.090590, 0.090588, 0.091547 | 0.089987 | 0.091547 | 0.092266 | 4.779e-07 |
| expr_interp | 8000000 | rust | 0.094089, 0.092704, 0.092367, 0.093636, 0.091489, 0.092316, 0.092835, 0.093144, 0.093621 | 0.091489 | 0.092835 | 0.094089 | 5.769e-07 |
| sort_map | 200000 | talma | 0.008304, 0.008572, 0.009221, 0.008254, 0.008290, 0.007991, 0.009317, 0.008437, 0.008633 | 0.007991 | 0.008437 | 0.009317 | 1.763e-07 |
| sort_map | 200000 | talma-parent | 0.008279, 0.008044, 0.008442, 0.008442, 0.007716, 0.008827, 0.008100, 0.008090, 0.008173 | 0.007716 | 0.008173 | 0.008827 | 8.745e-08 |
| sort_map | 200000 | c0 | 0.020990, 0.020676, 0.020661, 0.020679, 0.020745, 0.020685, 0.020693, 0.021309, 0.020837 | 0.020661 | 0.020693 | 0.021309 | 4.144e-08 |
| sort_map | 200000 | c2 | 0.013622, 0.013547, 0.013650, 0.013616, 0.013615, 0.013599, 0.013579, 0.013560, 0.013571 | 0.013547 | 0.013599 | 0.013650 | 9.967e-10 |
| sort_map | 200000 | clang | 0.012350, 0.012332, 0.012631, 0.013614, 0.012876, 0.013463, 0.012563, 0.012672, 0.012620 | 0.012332 | 0.012631 | 0.013614 | 1.847e-07 |
| sort_map | 200000 | rust | 0.008105, 0.007950, 0.007251, 0.007778, 0.007299, 0.007390, 0.007813, 0.007632, 0.007361 | 0.007251 | 0.007632 | 0.008105 | 8.507e-08 |
| sort_map | 800000 | talma | 0.034989, 0.035017, 0.034904, 0.035456, 0.037616, 0.037742, 0.037964, 0.038825, 0.038558 | 0.034904 | 0.037616 | 0.038825 | 2.440e-06 |
| sort_map | 800000 | talma-parent | 0.037764, 0.037801, 0.038203, 0.038191, 0.035875, 0.036167, 0.038994, 0.035257, 0.039781 | 0.035257 | 0.037801 | 0.039781 | 1.998e-06 |
| sort_map | 800000 | c0 | 0.090152, 0.089769, 0.089458, 0.093606, 0.091478, 0.087179, 0.091178, 0.089642, 0.089810 | 0.087179 | 0.089810 | 0.093606 | 2.722e-06 |
| sort_map | 800000 | c2 | 0.056392, 0.055793, 0.055971, 0.056603, 0.057326, 0.056391, 0.057349, 0.055806, 0.057443 | 0.055793 | 0.056392 | 0.057443 | 3.946e-07 |
| sort_map | 800000 | clang | 0.052762, 0.051485, 0.053034, 0.052178, 0.053991, 0.052008, 0.051503, 0.053096, 0.053334 | 0.051485 | 0.052762 | 0.053991 | 6.566e-07 |
| sort_map | 800000 | rust | 0.032007, 0.033536, 0.035399, 0.032789, 0.033502, 0.034910, 0.033840, 0.035185, 0.032185 | 0.032007 | 0.033536 | 0.035399 | 1.404e-06 |
| sort_map | 3200000 | talma | 0.310814, 0.247682, 0.260535, 0.221116, 0.283923, 0.232775, 0.289521, 0.254675, 0.224580 | 0.221116 | 0.254675 | 0.310814 | 8.546e-04 |
| sort_map | 3200000 | talma-parent | 0.246668, 0.200521, 0.271827, 0.292028, 0.258723, 0.237906, 0.233600, 0.271620, 0.216220 | 0.200521 | 0.246668 | 0.292028 | 7.504e-04 |
| sort_map | 3200000 | c0 | 0.468301, 0.446644, 0.477746, 0.438584, 0.444098, 0.431753, 0.438834, 0.481622, 0.481049 | 0.431753 | 0.446644 | 0.481622 | 3.690e-04 |
| sort_map | 3200000 | c2 | 0.263408, 0.264321, 0.266256, 0.267907, 0.269305, 0.267981, 0.266018, 0.263082, 0.265017 | 0.263082 | 0.266018 | 0.269305 | 4.168e-06 |
| sort_map | 3200000 | clang | 0.256403, 0.252599, 0.257968, 0.252709, 0.249312, 0.275403, 0.252098, 0.252512, 0.258517 | 0.249312 | 0.252709 | 0.275403 | 5.333e-05 |
| sort_map | 3200000 | rust | 0.172714, 0.172292, 0.186632, 0.184565, 0.201543, 0.179412, 0.247797, 0.240945, 0.208411 | 0.172292 | 0.186632 | 0.247797 | 7.093e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007243 | 0.006663 | -0.000580 | -8.01% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025512 | 0.025232 | -0.000280 | -1.10% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.097225 | 0.098842 | 0.001617 | +1.66% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001598 | 0.001644 | 0.000046 | +2.88% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003256 | 0.003270 | 0.000014 | +0.43% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010011 | 0.010811 | 0.000800 | +7.99% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003970 | 0.003982 | 0.000012 | +0.30% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013172 | 0.013437 | 0.000265 | +2.01% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051248 | 0.051222 | -0.000026 | -0.05% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005992 | 0.005978 | -0.000014 | -0.23% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.021222 | 0.021233 | 0.000011 | +0.05% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.082720 | 0.082586 | -0.000134 | -0.16% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008173 | 0.008437 | 0.000264 | +3.23% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.037801 | 0.037616 | -0.000185 | -0.49% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.246668 | 0.254675 | 0.008007 | +3.25% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.79x; 64000000->256000000: 3.92x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.99x; 4096->16384: 3.31x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.37x; 400000->1600000: 3.81x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.55x; 2000000->8000000: 3.89x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.46x; 800000->3200000: 6.77x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251508 | 251760 | 251768 | 251732 | 252340 |
| dir_walk | 16384 | 20916 | 20916 | 20916 | 20916 | 20916 | 20924 |
| json_filter | 1600000 | 107296 | 107304 | 107552 | 107548 | 107860 | 108168 |
| expr_interp | 8000000 | 501504 | 501496 | 502064 | 501764 | 501764 | 502336 |
| sort_map | 3200000 | 26500 | 26508 | 26992 | 26752 | 26760 | 27308 |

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
| literal_search | 256000000 (buffer bytes) | 0.357319 | 0.084090 | 0.094155 | 0.066871 | 3.80x | 5.34x | 4.25x | 3.62x | 1.20x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010444 | 0.011309 | 0.009782 | 0.009767 | 1.07x | 1.07x | 0.92x | 0.97x | 1.00x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.155491 | 0.054154 | 0.071049 | 0.045698 | 2.19x | 3.40x | 2.87x | 3.04x | 1.22x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.363653 | 0.098520 | 0.095317 | 0.091547 | 3.82x | 3.97x | 3.69x | 4.40x | 1.06x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.404709 | 0.279031 | 0.266018 | 0.252709 | 1.52x | 1.60x | 1.45x | 1.59x | 1.50x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.023605 | 0.024307 | 0.024984 | 2.604e-07 | 0.006098 | 0.006578 | 0.007427 | 1.877e-07 | 3.63x | 4.84x | 3.70x | 3.65x | 1.19x |
| 64000000 | 0.090989 | 0.093816 | 0.095486 | 1.761e-06 | 0.021692 | 0.024908 | 0.026870 | 2.263e-06 | 3.82x | 5.33x | 3.77x | 3.72x | 1.35x |
| 256000000 | 0.354893 | 0.357319 | 0.366604 | 1.142e-05 | 0.081263 | 0.084090 | 0.093152 | 1.634e-05 | 3.80x | 5.34x | 4.25x | 3.62x | 1.20x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001630 | 0.001665 | 0.001730 | 9.376e-10 | 0.001651 | 0.001768 | 0.001835 | 4.241e-09 | 1.05x | 1.09x | 0.94x | 1.01x | 1.05x |
| 4096 | 0.003410 | 0.003509 | 0.003564 | 3.014e-09 | 0.003683 | 0.003731 | 0.003823 | 2.593e-09 | 1.07x | 1.07x | 0.94x | 1.07x | 0.99x |
| 16384 | 0.010248 | 0.010444 | 0.012190 | 3.235e-07 | 0.011150 | 0.011309 | 0.012543 | 2.153e-07 | 1.07x | 1.07x | 0.92x | 0.97x | 1.00x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.010352 | 0.010475 | 0.010758 | 1.599e-08 | 0.004031 | 0.004203 | 0.004413 | 9.443e-09 | 2.04x | 2.95x | 2.49x | 2.63x | 1.18x |
| 400000 | 0.038689 | 0.039029 | 0.039868 | 1.365e-07 | 0.013836 | 0.014304 | 0.014863 | 1.146e-07 | 2.13x | 3.37x | 2.73x | 2.90x | 1.26x |
| 1600000 | 0.154984 | 0.155491 | 0.157362 | 4.571e-07 | 0.053839 | 0.054154 | 0.054805 | 1.445e-07 | 2.19x | 3.40x | 2.87x | 3.04x | 1.22x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.023725 | 0.024079 | 0.024956 | 1.389e-07 | 0.006568 | 0.007244 | 0.007925 | 1.970e-07 | 3.45x | 3.79x | 3.32x | 4.03x | 1.12x |
| 2000000 | 0.091756 | 0.092441 | 0.092981 | 1.338e-07 | 0.024529 | 0.025245 | 0.027459 | 6.860e-07 | 3.99x | 3.96x | 3.66x | 4.35x | 1.05x |
| 8000000 | 0.362381 | 0.363653 | 0.364658 | 4.141e-07 | 0.097615 | 0.098520 | 0.101450 | 1.178e-06 | 3.82x | 3.97x | 3.69x | 4.40x | 1.06x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.010999 | 0.011251 | 0.012502 | 2.218e-07 | 0.013262 | 0.013440 | 0.013817 | 3.247e-08 | 0.83x | 0.89x | 0.84x | 1.33x | 1.76x |
| 800000 | 0.054254 | 0.057397 | 0.061621 | 5.169e-06 | 0.056341 | 0.057735 | 0.059553 | 7.097e-07 | 1.02x | 1.09x | 0.99x | 1.53x | 1.72x |
| 3200000 | 0.382309 | 0.404709 | 0.582586 | 3.997e-03 | 0.268776 | 0.279031 | 0.301225 | 1.083e-04 | 1.52x | 1.60x | 1.45x | 1.59x | 1.50x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.024951, 0.024647, 0.024984, 0.023659, 0.023605, 0.024509, 0.023911, 0.024307, 0.023795 | 0.023605 | 0.024307 | 0.024984 | 2.604e-07 |
| literal_search | 16000000 | rust-safe | 0.006264, 0.006098, 0.006592, 0.006801, 0.006201, 0.006578, 0.007250, 0.007427, 0.006442 | 0.006098 | 0.006578 | 0.007427 | 1.877e-07 |
| literal_search | 64000000 | talma-safe | 0.094495, 0.093816, 0.094142, 0.092772, 0.092442, 0.093275, 0.090989, 0.095083, 0.095486 | 0.090989 | 0.093816 | 0.095486 | 1.761e-06 |
| literal_search | 64000000 | rust-safe | 0.024410, 0.025175, 0.021692, 0.025879, 0.024908, 0.022841, 0.026870, 0.025033, 0.023357 | 0.021692 | 0.024908 | 0.026870 | 2.263e-06 |
| literal_search | 256000000 | talma-safe | 0.357908, 0.357319, 0.354893, 0.366604, 0.359412, 0.356205, 0.355886, 0.355302, 0.359321 | 0.354893 | 0.357319 | 0.366604 | 1.142e-05 |
| literal_search | 256000000 | rust-safe | 0.083732, 0.093121, 0.093152, 0.088040, 0.085406, 0.081263, 0.084090, 0.083482, 0.084059 | 0.081263 | 0.084090 | 0.093152 | 1.634e-05 |
| dir_walk | 1024 | talma-safe | 0.001665, 0.001630, 0.001638, 0.001637, 0.001690, 0.001677, 0.001643, 0.001730, 0.001680 | 0.001630 | 0.001665 | 0.001730 | 9.376e-10 |
| dir_walk | 1024 | rust-safe | 0.001808, 0.001779, 0.001676, 0.001653, 0.001758, 0.001835, 0.001651, 0.001792, 0.001768 | 0.001651 | 0.001768 | 0.001835 | 4.241e-09 |
| dir_walk | 4096 | talma-safe | 0.003539, 0.003526, 0.003492, 0.003564, 0.003410, 0.003529, 0.003419, 0.003422, 0.003509 | 0.003410 | 0.003509 | 0.003564 | 3.014e-09 |
| dir_walk | 4096 | rust-safe | 0.003731, 0.003813, 0.003748, 0.003692, 0.003685, 0.003823, 0.003736, 0.003683, 0.003687 | 0.003683 | 0.003731 | 0.003823 | 2.593e-09 |
| dir_walk | 16384 | talma-safe | 0.010520, 0.010444, 0.010326, 0.012190, 0.010445, 0.010380, 0.010248, 0.010314, 0.010603 | 0.010248 | 0.010444 | 0.012190 | 3.235e-07 |
| dir_walk | 16384 | rust-safe | 0.011150, 0.011904, 0.012543, 0.011580, 0.012180, 0.011239, 0.011309, 0.011297, 0.011268 | 0.011150 | 0.011309 | 0.012543 | 2.153e-07 |
| json_filter | 100000 | talma-safe | 0.010556, 0.010418, 0.010758, 0.010598, 0.010473, 0.010473, 0.010712, 0.010352, 0.010475 | 0.010352 | 0.010475 | 0.010758 | 1.599e-08 |
| json_filter | 100000 | rust-safe | 0.004229, 0.004203, 0.004031, 0.004193, 0.004203, 0.004413, 0.004225, 0.004125, 0.004136 | 0.004031 | 0.004203 | 0.004413 | 9.443e-09 |
| json_filter | 400000 | talma-safe | 0.039522, 0.038906, 0.038689, 0.039868, 0.039098, 0.039298, 0.039029, 0.038724, 0.038838 | 0.038689 | 0.039029 | 0.039868 | 1.365e-07 |
| json_filter | 400000 | rust-safe | 0.014377, 0.014863, 0.013928, 0.013862, 0.013836, 0.013857, 0.014390, 0.014304, 0.014476 | 0.013836 | 0.014304 | 0.014863 | 1.146e-07 |
| json_filter | 1600000 | talma-safe | 0.155420, 0.154984, 0.155483, 0.156522, 0.157362, 0.155625, 0.155491, 0.155869, 0.155466 | 0.154984 | 0.155491 | 0.157362 | 4.571e-07 |
| json_filter | 1600000 | rust-safe | 0.053937, 0.054805, 0.054126, 0.054801, 0.053906, 0.054218, 0.053839, 0.054788, 0.054154 | 0.053839 | 0.054154 | 0.054805 | 1.445e-07 |
| expr_interp | 500000 | talma-safe | 0.024225, 0.024577, 0.023725, 0.024027, 0.024423, 0.024079, 0.023902, 0.024956, 0.023843 | 0.023725 | 0.024079 | 0.024956 | 1.389e-07 |
| expr_interp | 500000 | rust-safe | 0.007144, 0.007925, 0.007244, 0.007333, 0.007147, 0.006568, 0.007454, 0.007825, 0.006578 | 0.006568 | 0.007244 | 0.007925 | 1.970e-07 |
| expr_interp | 2000000 | talma-safe | 0.092981, 0.092671, 0.092440, 0.091756, 0.092064, 0.092441, 0.092584, 0.092017, 0.092687 | 0.091756 | 0.092441 | 0.092981 | 1.338e-07 |
| expr_interp | 2000000 | rust-safe | 0.025223, 0.024529, 0.024675, 0.025586, 0.027459, 0.025451, 0.025476, 0.025245, 0.024650 | 0.024529 | 0.025245 | 0.027459 | 6.860e-07 |
| expr_interp | 8000000 | talma-safe | 0.364658, 0.364554, 0.363650, 0.362381, 0.363653, 0.363345, 0.364018, 0.364082, 0.363607 | 0.362381 | 0.363653 | 0.364658 | 4.141e-07 |
| expr_interp | 8000000 | rust-safe | 0.098263, 0.098520, 0.098598, 0.097615, 0.097818, 0.098574, 0.097884, 0.101450, 0.099134 | 0.097615 | 0.098520 | 0.101450 | 1.178e-06 |
| sort_map | 200000 | talma-safe | 0.012502, 0.011109, 0.011067, 0.011251, 0.010999, 0.011961, 0.011536, 0.011331, 0.011127 | 0.010999 | 0.011251 | 0.012502 | 2.218e-07 |
| sort_map | 200000 | rust-safe | 0.013459, 0.013440, 0.013292, 0.013817, 0.013422, 0.013762, 0.013406, 0.013262, 0.013561 | 0.013262 | 0.013440 | 0.013817 | 3.247e-08 |
| sort_map | 800000 | talma-safe | 0.054254, 0.057397, 0.057553, 0.059515, 0.057339, 0.056260, 0.054604, 0.059746, 0.061621 | 0.054254 | 0.057397 | 0.061621 | 5.169e-06 |
| sort_map | 800000 | rust-safe | 0.057891, 0.057800, 0.059553, 0.057472, 0.057735, 0.057601, 0.058674, 0.057286, 0.056341 | 0.056341 | 0.057735 | 0.059553 | 7.097e-07 |
| sort_map | 3200000 | talma-safe | 0.422821, 0.404612, 0.417294, 0.397170, 0.514966, 0.382309, 0.399023, 0.404709, 0.582586 | 0.382309 | 0.404709 | 0.582586 | 3.997e-03 |
| sort_map | 3200000 | rust-safe | 0.281500, 0.268776, 0.301225, 0.275900, 0.299049, 0.279031, 0.276493, 0.283756, 0.274247 | 0.268776 | 0.279031 | 0.301225 | 1.083e-04 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 268504 | 252312 | 251760 | 251768 | 251732 | 251508 | 252340 |
| dir_walk | 16384 | 20924 | 20924 | 20916 | 20916 | 20916 | 20916 | 20924 |
| json_filter | 1600000 | 107236 | 108168 | 107552 | 107548 | 107860 | 107296 | 108168 |
| expr_interp | 8000000 | 501512 | 502268 | 502064 | 501764 | 501764 | 501504 | 502336 |
| sort_map | 3200000 | 26448 | 27372 | 26992 | 26752 | 26760 | 26500 | 27308 |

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
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.098842 | 0.094155 | 0.066871 | 0.069937 (raw Rust) | 1.05x | 1.48x | 1.41x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.010811 | 0.009782 | 0.009767 | 0.011279 (raw Rust) | 1.11x | 1.11x | 0.96x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.051222 | 0.071049 | 0.045698 | 0.044297 (raw Rust) | 0.72x | 1.12x | 1.16x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.082586 | 0.095317 | 0.091547 | 0.092835 (raw Rust) | 0.87x | 0.90x | 0.89x | - |
| T-W5 | not met | raw | sort_map, 3200000 (i64 elements) | 0.254675 | 0.266018 | 0.252709 | 0.186632 (raw Rust) | 0.96x | 1.01x | 1.36x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.357319 | 0.094155 | 0.066871 | 0.084090 (safe Rust) | 3.80x | 5.34x | 4.25x | Safe Talma/raw Talma 3.62x; Safe Rust/raw Rust 1.20x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.010444 | 0.009782 | 0.009767 | 0.011309 (safe Rust) | 1.07x | 1.07x | 0.92x | Safe Talma/raw Talma 0.97x; Safe Rust/raw Rust 1.00x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.155491 | 0.071049 | 0.045698 | 0.054154 (safe Rust) | 2.19x | 3.40x | 2.87x | Safe Talma/raw Talma 3.04x; Safe Rust/raw Rust 1.22x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.363653 | 0.095317 | 0.091547 | 0.098520 (safe Rust) | 3.82x | 3.97x | 3.69x | Safe Talma/raw Talma 4.40x; Safe Rust/raw Rust 1.06x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.404709 | 0.266018 | 0.252709 | 0.279031 (safe Rust) | 1.52x | 1.60x | 1.45x | Safe Talma/raw Talma 1.59x; Safe Rust/raw Rust 1.50x |


## Workload Callgrind preflight

Tier `borrow-alias-rule` preflight at the smallest workload sizes with parent `tier/checked-bulk-api` and the child working tree. Parent materialized at `/tmp/talma-borrowiYrVrS/parent` from `git archive tier/checked-bulk-api current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-borrowiYrVrS/parent`; both sides use `assembler/target/release/talma_assembler` (assembler source unchanged).

Parent compiler was built from `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` (1,759,195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`); child compiler was built from `current/frozen.clif` (1,947,988 bytes, sha256 `f97bffb2a4a9f2a87b3c9780a46b11b485da235cd123775af641ddf1d7d9a2d0`) using the assembler binary above. Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-borrowiYrVrS/parent/stdlib/lib`, `/tmp/talma-borrowiYrVrS/parent/collections/lib`, and `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/borrow-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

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
