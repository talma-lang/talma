# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1932054 bytes, sha256 `63aba3fdde911e87aa893093b27cc01f3c8ecbc413623ca2205116afd9165f09`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.226107 s (min 0.223191 s, max 0.244066 s, population variance 4.993e-05), peak RSS 159908 KiB, interposer malloc/free/live/requested bytes 3536172/41303/3494869/124688592. Scaling medians: single-file single M=250=0.004745 s, single M=500=0.009395 s, single M=1000=0.018480 s; modules modules K=10 per=25=0.004522 s, modules K=20 per=25=0.009128 s, modules K=40 per=25=0.018161 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.226107 |
| self-compile peak RSS (KiB) | 159908 |
| self-compile malloc count | 3536172 |
| self-compile free count | 41303 |
| self-compile live count | 3494869 |
| self-compile requested bytes | 124688592 |
| single M=250 median (s) | 0.004745 |
| single M=500 median (s) | 0.009395 |
| single M=1000 median (s) | 0.018480 |
| modules K=10 per=25 median (s) | 0.004522 |
| modules K=20 per=25 median (s) | 0.009128 |
| modules K=40 per=25 median (s) | 0.018161 |
| seed | `current/frozen.clif` (1932054 bytes, sha256 `63aba3fdde911e87aa893093b27cc01f3c8ecbc413623ca2205116afd9165f09`) |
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
| seed size | 1932054 bytes |
| seed sha256 | `63aba3fdde911e87aa893093b27cc01f3c8ecbc413623ca2205116afd9165f09` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.42 1.29 1.45 2/4653 1173 |
| cpu frequency | 5448.845 MHz |
| empty-process floor | 0.000547 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` |
| parent source | /tmp/talma-borrowiYrVrS/parent/current/src/compiler.talma |
| parent lib | /tmp/talma-borrowiYrVrS/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-jxpwht0g/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3407632697 | 3410615988 | 2983291 | +0.0875% | `63aba3fdde911e87aa893093b27cc01f3c8ecbc413623ca2205116afd9165f09` | `63aba3fdde911e87aa893093b27cc01f3c8ecbc413623ca2205116afd9165f09` |
| single M=250 | 69384023 | 69417277 | 33254 | +0.0479% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 143428881 | 143489953 | 61072 | +0.0426% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 304646128 | 304763154 | 117026 | +0.0384% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 62278647 | 62312387 | 33740 | +0.0542% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 131420481 | 131483038 | 62557 | +0.0476% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 279918704 | 280037791 | 119087 | +0.0425% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.223191 | 0.226107 | 0.244066 | 4.993e-05 | 1932054 | `63aba3fdde911e87aa893093b27cc01f3c8ecbc413623ca2205116afd9165f09` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 159908 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=3536172 free=41303 live=3494869 requested_bytes=124688592`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 159908 |
| malloc count | 3536172 |
| free count | 41303 |
| live count | 3494869 |
| requested bytes | 124688592 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004602 | 0.004745 | 0.005344 | 6.002e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.008988 | 0.009395 | 0.009659 | 6.090e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.98x |
| single M=1000 | 1000 | 0.017897 | 0.018480 | 0.019172 | 1.342e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 1.97x |

Step median ratios: single M=250->single M=500: 1.98x; single M=500->single M=1000: 1.97x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004337 | 0.004522 | 0.004820 | 3.430e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008932 | 0.009128 | 0.009562 | 5.739e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 2.02x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017885 | 0.018161 | 0.018811 | 1.009e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 1.99x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 2.02x; modules K=20 per=25->modules K=40 per=25: 1.99x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1932054 bytes, sha256 `63aba3fdde911e87aa893093b27cc01f3c8ecbc413623ca2205116afd9165f09`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000673, 0.000606, 0.000566, 0.000729, 0.000899, 0.000814, 0.000557, 0.000547, 0.000725 | 0.000547 | 0.000673 | 0.000899 | 1.352e-08 |
| self-compile | child | 0.223875, 0.223191, 0.237994, 0.235397, 0.225226, 0.224266, 0.227943, 0.226107, 0.244066 | 0.223191 | 0.226107 | 0.244066 | 4.993e-05 |
| self-compile | parent | 0.206156, 0.205404, 0.210576, 0.199081, 0.207681, 0.203910, 0.203350, 0.216718, 0.206689 | 0.199081 | 0.206156 | 0.216718 | 2.170e-05 |
| controlled-input self-compile | child | 0.223875, 0.223191, 0.237994, 0.235397, 0.225226, 0.224266, 0.227943, 0.226107, 0.244066 | 0.223191 | 0.226107 | 0.244066 | 4.993e-05 |
| controlled-input self-compile | parent | 0.228768, 0.223295, 0.227267, 0.227732, 0.222085, 0.222404, 0.224460, 0.223427, 0.228683 | 0.222085 | 0.224460 | 0.228768 | 6.688e-06 |
| single M=250 | child | 0.004675, 0.004789, 0.004636, 0.004702, 0.005199, 0.005344, 0.004602, 0.004874, 0.004745 | 0.004602 | 0.004745 | 0.005344 | 6.002e-08 |
| single M=250 | parent | 0.005196, 0.005347, 0.005313, 0.005194, 0.005218, 0.005473, 0.006772, 0.005075, 0.005533 | 0.005075 | 0.005313 | 0.006772 | 2.343e-07 |
| single M=500 | child | 0.009659, 0.009616, 0.009600, 0.009513, 0.009228, 0.009395, 0.009209, 0.008996, 0.008988 | 0.008988 | 0.009395 | 0.009659 | 6.090e-08 |
| single M=500 | parent | 0.009367, 0.009194, 0.009501, 0.009795, 0.009380, 0.009317, 0.009078, 0.009320, 0.009140 | 0.009078 | 0.009320 | 0.009795 | 4.067e-08 |
| single M=1000 | child | 0.017927, 0.017897, 0.018528, 0.019172, 0.018480, 0.018329, 0.018575, 0.018713, 0.018420 | 0.017897 | 0.018480 | 0.019172 | 1.342e-07 |
| single M=1000 | parent | 0.018877, 0.018222, 0.018464, 0.019070, 0.018654, 0.020120, 0.018898, 0.018732, 0.019076 | 0.018222 | 0.018877 | 0.020120 | 2.541e-07 |
| modules K=10 per=25 | child | 0.004782, 0.004820, 0.004527, 0.004784, 0.004395, 0.004407, 0.004522, 0.004360, 0.004337 | 0.004337 | 0.004522 | 0.004820 | 3.430e-08 |
| modules K=10 per=25 | parent | 0.004795, 0.004420, 0.004414, 0.004488, 0.004330, 0.004292, 0.004405, 0.004345, 0.004365 | 0.004292 | 0.004405 | 0.004795 | 1.978e-08 |
| modules K=20 per=25 | child | 0.009064, 0.009128, 0.009513, 0.009562, 0.009466, 0.008985, 0.008932, 0.009337, 0.008958 | 0.008932 | 0.009128 | 0.009562 | 5.739e-08 |
| modules K=20 per=25 | parent | 0.008501, 0.008700, 0.008988, 0.008661, 0.009334, 0.009353, 0.009300, 0.008748, 0.008877 | 0.008501 | 0.008877 | 0.009353 | 9.186e-08 |
| modules K=40 per=25 | child | 0.018097, 0.018135, 0.017885, 0.018161, 0.018015, 0.018531, 0.018617, 0.018699, 0.018811 | 0.017885 | 0.018161 | 0.018811 | 1.009e-07 |
| modules K=40 per=25 | parent | 0.019480, 0.017866, 0.018949, 0.018269, 0.017946, 0.018061, 0.018971, 0.018681, 0.018586 | 0.017866 | 0.018586 | 0.019480 | 2.631e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` (1759195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`), parent source `/tmp/talma-borrowiYrVrS/parent/current/src/compiler.talma`, parent lib `/tmp/talma-borrowiYrVrS/parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.206156 | 0.226107 | 0.019951 | +9.68% |
| controlled-input self-compile median wall time (s) | 0.224460 | 0.226107 | 0.001647 | +0.73% |
| self-compile peak RSS (KiB) | 147144 | 159908 | 12764 | +8.67% |
| own-source compiler source bytes | 879850 | 938101 | 58251 | +6.62% |
| own-source CLIF bytes | 1759195 | 1932054 | 172859 | +9.83% |
| compiler .text bytes | 369111 | 409479 | 40368 | +10.94% |
| self-compile malloc | 3249870 | 3536172 | 286302 | +8.81% |
| self-compile free | 39049 | 41303 | 2254 | +5.77% |
| self-compile live | 3210821 | 3494869 | 284048 | +8.85% |
| self-compile requested_bytes | 115466056 | 124688592 | 9222536 | +7.99% |
| single M=250 median (s) | 0.005313 | 0.004745 | -0.000568 | -10.69% |
| single M=500 median (s) | 0.009320 | 0.009395 | 0.000075 | +0.80% |
| single M=1000 median (s) | 0.018877 | 0.018480 | -0.000397 | -2.10% |
| modules K=10 per=25 median (s) | 0.004405 | 0.004522 | 0.000117 | +2.66% |
| modules K=20 per=25 median (s) | 0.008877 | 0.009128 | 0.000251 | +2.83% |
| modules K=40 per=25 median (s) | 0.018586 | 0.018161 | -0.000425 | -2.29% |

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
| literal_search | 256000000 (buffer bytes) | 0.098121 | 0.230721 | 0.092915 | 0.068461 | 0.070289 | 0.43x | 1.06x | 1.43x | 1.40x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010029 | 0.009839 | 0.009807 | 0.009984 | 0.011457 | 1.02x | 1.02x | 1.00x | 0.88x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.050773 | 0.246888 | 0.076726 | 0.050144 | 0.046728 | 0.21x | 0.66x | 1.01x | 1.09x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.157674 | 0.200445 | 0.176461 | 0.183873 | 0.193132 | 0.79x | 0.89x | 0.86x | 0.82x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.372827 | 0.499344 | 0.278375 | 0.253180 | 0.175375 | 0.75x | 1.34x | 1.47x | 2.13x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (1932054 bytes, sha256 `63aba3fdde911e87aa893093b27cc01f3c8ecbc413623ca2205116afd9165f09`) |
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
| host loadavg | 1.54 1.37 1.46 2/4693 1482 |
| cpu frequency | 5468.519 MHz |
| instrument floor | 0.000583 s (empty C process, best of 9) |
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
| 16000000 | 0.006715 | 0.006926 | 0.007788 | 1.276e-07 | 0.015156 | 0.015370 | 0.015666 | 2.765e-08 | 0.006541 | 0.006786 | 0.007011 | 2.196e-08 | 0.004822 | 0.004939 | 0.005921 | 1.506e-07 | 0.005015 | 0.005065 | 0.005803 | 9.953e-08 | 0.45x | 1.02x | 1.40x | 1.37x |
| 64000000 | 0.024071 | 0.025305 | 0.026268 | 4.802e-07 | 0.056746 | 0.057135 | 0.059392 | 6.504e-07 | 0.023026 | 0.024212 | 0.025665 | 5.299e-07 | 0.016263 | 0.016886 | 0.018069 | 4.164e-07 | 0.017280 | 0.018190 | 0.018908 | 2.691e-07 | 0.44x | 1.05x | 1.50x | 1.39x |
| 256000000 | 0.094556 | 0.098121 | 0.102849 | 4.901e-06 | 0.222492 | 0.230721 | 0.231991 | 1.281e-05 | 0.092472 | 0.092915 | 0.094895 | 5.335e-07 | 0.067107 | 0.068461 | 0.077582 | 9.238e-06 | 0.069688 | 0.070289 | 0.078045 | 1.111e-05 | 0.43x | 1.06x | 1.43x | 1.40x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001510 | 0.001572 | 0.001906 | 1.799e-08 | 0.001487 | 0.001519 | 0.001569 | 7.313e-10 | 0.001427 | 0.001545 | 0.001705 | 5.825e-09 | 0.001468 | 0.001487 | 0.001551 | 8.091e-10 | 0.001650 | 0.001665 | 0.001825 | 2.695e-09 | 1.03x | 1.02x | 1.06x | 0.94x |
| 4096 | 0.003120 | 0.003164 | 0.003714 | 6.095e-08 | 0.003102 | 0.003132 | 0.003544 | 1.686e-08 | 0.003118 | 0.003337 | 0.003505 | 1.750e-08 | 0.003119 | 0.003152 | 0.003364 | 5.686e-09 | 0.003569 | 0.003587 | 0.003843 | 1.168e-08 | 1.01x | 0.95x | 1.00x | 0.88x |
| 16384 | 0.009890 | 0.010029 | 0.010969 | 1.745e-07 | 0.009631 | 0.009839 | 0.011169 | 2.259e-07 | 0.009686 | 0.009807 | 0.011484 | 4.168e-07 | 0.009677 | 0.009984 | 0.010755 | 1.283e-07 | 0.011067 | 0.011457 | 0.014442 | 1.136e-06 | 1.02x | 1.02x | 1.00x | 0.88x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003771 | 0.003928 | 0.004114 | 1.549e-08 | 0.015833 | 0.015953 | 0.016501 | 3.807e-08 | 0.005018 | 0.005232 | 0.005427 | 1.595e-08 | 0.003353 | 0.003448 | 0.003678 | 9.379e-09 | 0.003382 | 0.003464 | 0.004064 | 5.953e-08 | 0.25x | 0.75x | 1.14x | 1.13x |
| 400000 | 0.012771 | 0.013185 | 0.013923 | 1.534e-07 | 0.061000 | 0.061648 | 0.063621 | 5.718e-07 | 0.017807 | 0.018216 | 0.018599 | 9.160e-08 | 0.011293 | 0.011656 | 0.012119 | 5.456e-08 | 0.011133 | 0.011527 | 0.012508 | 1.291e-07 | 0.21x | 0.72x | 1.13x | 1.14x |
| 1600000 | 0.050232 | 0.050773 | 0.051655 | 1.425e-07 | 0.243489 | 0.246888 | 0.268130 | 8.019e-05 | 0.072509 | 0.076726 | 0.103071 | 1.138e-04 | 0.046289 | 0.050144 | 0.055130 | 7.626e-06 | 0.045302 | 0.046728 | 0.049271 | 1.628e-06 | 0.21x | 0.66x | 1.01x | 1.09x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005402 | 0.006067 | 0.007187 | 2.614e-07 | 0.011540 | 0.012302 | 0.013697 | 3.370e-07 | 0.006252 | 0.006813 | 0.007868 | 2.617e-07 | 0.006527 | 0.006903 | 0.008101 | 1.954e-07 | 0.006302 | 0.006745 | 0.009360 | 8.346e-07 | 0.49x | 0.89x | 0.88x | 0.90x |
| 2000000 | 0.020793 | 0.022123 | 0.023290 | 6.860e-07 | 0.043450 | 0.045477 | 0.048274 | 1.870e-06 | 0.024095 | 0.025489 | 0.033130 | 6.383e-06 | 0.023442 | 0.024240 | 0.029260 | 3.507e-06 | 0.023850 | 0.024026 | 0.025765 | 3.795e-07 | 0.49x | 0.87x | 0.91x | 0.92x |
| 8000000 | 0.152858 | 0.157674 | 0.165911 | 1.799e-05 | 0.196299 | 0.200445 | 0.233199 | 1.621e-04 | 0.141833 | 0.176461 | 0.192734 | 2.830e-04 | 0.178023 | 0.183873 | 0.189122 | 1.051e-05 | 0.175864 | 0.193132 | 0.200545 | 6.888e-05 | 0.79x | 0.89x | 0.86x | 0.82x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.007945 | 0.008536 | 0.009948 | 3.120e-07 | 0.020167 | 0.020406 | 0.021089 | 9.887e-08 | 0.013097 | 0.013468 | 0.013928 | 5.196e-08 | 0.012354 | 0.012963 | 0.013231 | 7.350e-08 | 0.007308 | 0.007951 | 0.008842 | 2.631e-07 | 0.42x | 0.63x | 0.66x | 1.07x |
| 800000 | 0.036881 | 0.040874 | 0.056145 | 3.953e-05 | 0.094690 | 0.105449 | 0.126539 | 7.217e-05 | 0.058492 | 0.060266 | 0.066137 | 5.952e-06 | 0.055759 | 0.058873 | 0.065200 | 6.775e-06 | 0.034275 | 0.040049 | 0.049299 | 1.833e-05 | 0.39x | 0.68x | 0.69x | 1.02x |
| 3200000 | 0.221783 | 0.372827 | 0.467246 | 6.774e-03 | 0.455846 | 0.499344 | 0.599271 | 1.997e-03 | 0.266250 | 0.278375 | 0.305693 | 1.495e-04 | 0.248486 | 0.253180 | 0.270352 | 4.274e-05 | 0.168662 | 0.175375 | 0.204077 | 1.173e-04 | 0.75x | 1.34x | 1.47x | 2.13x |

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
| empty-process floor | control | control | 0.000583, 0.000714, 0.000976, 0.000874, 0.000866, 0.000840, 0.000887, 0.000826, 0.000837 | 0.000583 | 0.000840 | 0.000976 | 1.133e-08 |
| literal_search | 16000000 | talma | 0.006926, 0.007075, 0.007195, 0.006785, 0.007658, 0.007788, 0.006907, 0.006715, 0.006901 | 0.006715 | 0.006926 | 0.007788 | 1.276e-07 |
| literal_search | 16000000 | talma-parent | 0.007159, 0.007233, 0.007397, 0.007339, 0.007182, 0.007629, 0.007127, 0.006885, 0.007034 | 0.006885 | 0.007182 | 0.007629 | 4.151e-08 |
| literal_search | 16000000 | c0 | 0.015199, 0.015666, 0.015382, 0.015370, 0.015251, 0.015156, 0.015596, 0.015232, 0.015417 | 0.015156 | 0.015370 | 0.015666 | 2.765e-08 |
| literal_search | 16000000 | c2 | 0.006541, 0.006650, 0.006807, 0.006818, 0.006567, 0.006876, 0.007011, 0.006616, 0.006786 | 0.006541 | 0.006786 | 0.007011 | 2.196e-08 |
| literal_search | 16000000 | clang | 0.004870, 0.005345, 0.005743, 0.005144, 0.004856, 0.004822, 0.004939, 0.005921, 0.004908 | 0.004822 | 0.004939 | 0.005921 | 1.506e-07 |
| literal_search | 16000000 | rust | 0.005065, 0.005318, 0.005711, 0.005672, 0.005062, 0.005050, 0.005015, 0.005018, 0.005803 | 0.005015 | 0.005065 | 0.005803 | 9.953e-08 |
| literal_search | 64000000 | talma | 0.025305, 0.024312, 0.024071, 0.025343, 0.025090, 0.026268, 0.025730, 0.024774, 0.025983 | 0.024071 | 0.025305 | 0.026268 | 4.802e-07 |
| literal_search | 64000000 | talma-parent | 0.027311, 0.026421, 0.024495, 0.025067, 0.023781, 0.024550, 0.025550, 0.025903, 0.024618 | 0.023781 | 0.025067 | 0.027311 | 1.085e-06 |
| literal_search | 64000000 | c0 | 0.057170, 0.056826, 0.057183, 0.059392, 0.057068, 0.058269, 0.056746, 0.057082, 0.057135 | 0.056746 | 0.057135 | 0.059392 | 6.504e-07 |
| literal_search | 64000000 | c2 | 0.023026, 0.024461, 0.024145, 0.023335, 0.025665, 0.024034, 0.024357, 0.024816, 0.024212 | 0.023026 | 0.024212 | 0.025665 | 5.299e-07 |
| literal_search | 64000000 | clang | 0.017241, 0.016886, 0.017928, 0.016263, 0.016685, 0.018069, 0.017853, 0.016605, 0.016488 | 0.016263 | 0.016886 | 0.018069 | 4.164e-07 |
| literal_search | 64000000 | rust | 0.018908, 0.018190, 0.018892, 0.018389, 0.017711, 0.018044, 0.017280, 0.017627, 0.018215 | 0.017280 | 0.018190 | 0.018908 | 2.691e-07 |
| literal_search | 256000000 | talma | 0.098430, 0.096986, 0.099771, 0.096769, 0.102849, 0.094556, 0.099838, 0.098121, 0.097432 | 0.094556 | 0.098121 | 0.102849 | 4.901e-06 |
| literal_search | 256000000 | talma-parent | 0.098055, 0.098701, 0.100207, 0.098090, 0.097859, 0.096280, 0.098569, 0.100444, 0.095986 | 0.095986 | 0.098090 | 0.100444 | 2.019e-06 |
| literal_search | 256000000 | c0 | 0.222583, 0.230985, 0.231991, 0.230271, 0.231744, 0.230721, 0.222492, 0.230065, 0.231411 | 0.222492 | 0.230721 | 0.231991 | 1.281e-05 |
| literal_search | 256000000 | c2 | 0.092915, 0.093811, 0.092943, 0.092472, 0.092628, 0.092755, 0.093309, 0.094895, 0.092595 | 0.092472 | 0.092915 | 0.094895 | 5.335e-07 |
| literal_search | 256000000 | clang | 0.069314, 0.068461, 0.067107, 0.068592, 0.067527, 0.067950, 0.077582, 0.071048, 0.068282 | 0.067107 | 0.068461 | 0.077582 | 9.238e-06 |
| literal_search | 256000000 | rust | 0.070289, 0.069959, 0.069688, 0.070850, 0.069986, 0.078045, 0.077926, 0.074732, 0.069926 | 0.069688 | 0.070289 | 0.078045 | 1.111e-05 |
| dir_walk | 1024 | talma | 0.001768, 0.001787, 0.001572, 0.001520, 0.001906, 0.001592, 0.001510, 0.001545, 0.001563 | 0.001510 | 0.001572 | 0.001906 | 1.799e-08 |
| dir_walk | 1024 | talma-parent | 0.001501, 0.001494, 0.001501, 0.001491, 0.001477, 0.001474, 0.001635, 0.001679, 0.001567 | 0.001474 | 0.001501 | 0.001679 | 4.975e-09 |
| dir_walk | 1024 | c0 | 0.001533, 0.001519, 0.001503, 0.001558, 0.001534, 0.001487, 0.001506, 0.001491, 0.001569 | 0.001487 | 0.001519 | 0.001569 | 7.313e-10 |
| dir_walk | 1024 | c2 | 0.001518, 0.001572, 0.001427, 0.001573, 0.001499, 0.001705, 0.001515, 0.001637, 0.001545 | 0.001427 | 0.001545 | 0.001705 | 5.825e-09 |
| dir_walk | 1024 | clang | 0.001530, 0.001487, 0.001551, 0.001522, 0.001479, 0.001468, 0.001525, 0.001475, 0.001479 | 0.001468 | 0.001487 | 0.001551 | 8.091e-10 |
| dir_walk | 1024 | rust | 0.001670, 0.001654, 0.001656, 0.001825, 0.001650, 0.001664, 0.001666, 0.001700, 0.001665 | 0.001650 | 0.001665 | 0.001825 | 2.695e-09 |
| dir_walk | 4096 | talma | 0.003714, 0.003707, 0.003186, 0.003126, 0.003127, 0.003126, 0.003120, 0.003164, 0.003542 | 0.003120 | 0.003164 | 0.003714 | 6.095e-08 |
| dir_walk | 4096 | talma-parent | 0.003170, 0.003195, 0.003140, 0.003207, 0.003226, 0.003142, 0.003320, 0.003221, 0.003402 | 0.003140 | 0.003207 | 0.003402 | 6.526e-09 |
| dir_walk | 4096 | c0 | 0.003121, 0.003102, 0.003132, 0.003146, 0.003126, 0.003207, 0.003544, 0.003181, 0.003125 | 0.003102 | 0.003132 | 0.003544 | 1.686e-08 |
| dir_walk | 4096 | c2 | 0.003118, 0.003348, 0.003127, 0.003357, 0.003148, 0.003505, 0.003149, 0.003337, 0.003376 | 0.003118 | 0.003337 | 0.003505 | 1.750e-08 |
| dir_walk | 4096 | clang | 0.003139, 0.003119, 0.003134, 0.003364, 0.003152, 0.003261, 0.003143, 0.003161, 0.003153 | 0.003119 | 0.003152 | 0.003364 | 5.686e-09 |
| dir_walk | 4096 | rust | 0.003572, 0.003579, 0.003843, 0.003705, 0.003587, 0.003569, 0.003580, 0.003734, 0.003834 | 0.003569 | 0.003587 | 0.003843 | 1.168e-08 |
| dir_walk | 16384 | talma | 0.010969, 0.010968, 0.010024, 0.010514, 0.010029, 0.009918, 0.010069, 0.009890, 0.009939 | 0.009890 | 0.010029 | 0.010969 | 1.745e-07 |
| dir_walk | 16384 | talma-parent | 0.010356, 0.009906, 0.010178, 0.009932, 0.009856, 0.009962, 0.010025, 0.010066, 0.009810 | 0.009810 | 0.009962 | 0.010356 | 2.602e-08 |
| dir_walk | 16384 | c0 | 0.009927, 0.009650, 0.009700, 0.009631, 0.010437, 0.009839, 0.011169, 0.010046, 0.009692 | 0.009631 | 0.009839 | 0.011169 | 2.259e-07 |
| dir_walk | 16384 | c2 | 0.010968, 0.010862, 0.009807, 0.009687, 0.009686, 0.009807, 0.009702, 0.011484, 0.010142 | 0.009686 | 0.009807 | 0.011484 | 4.168e-07 |
| dir_walk | 16384 | clang | 0.009984, 0.010755, 0.009796, 0.009770, 0.010559, 0.010046, 0.009677, 0.009713, 0.010026 | 0.009677 | 0.009984 | 0.010755 | 1.283e-07 |
| dir_walk | 16384 | rust | 0.011132, 0.011255, 0.011457, 0.014442, 0.011067, 0.012964, 0.011506, 0.011460, 0.011255 | 0.011067 | 0.011457 | 0.014442 | 1.136e-06 |
| json_filter | 100000 | talma | 0.003789, 0.003775, 0.003928, 0.003884, 0.004114, 0.004064, 0.003771, 0.004058, 0.003942 | 0.003771 | 0.003928 | 0.004114 | 1.549e-08 |
| json_filter | 100000 | talma-parent | 0.003929, 0.003806, 0.003980, 0.003805, 0.003813, 0.003793, 0.003834, 0.003968, 0.004029 | 0.003793 | 0.003834 | 0.004029 | 7.497e-09 |
| json_filter | 100000 | c0 | 0.015929, 0.015843, 0.016172, 0.015953, 0.015935, 0.016501, 0.015997, 0.015833, 0.015981 | 0.015833 | 0.015953 | 0.016501 | 3.807e-08 |
| json_filter | 100000 | c2 | 0.005018, 0.005101, 0.005230, 0.005245, 0.005427, 0.005316, 0.005232, 0.005244, 0.005027 | 0.005018 | 0.005232 | 0.005427 | 1.595e-08 |
| json_filter | 100000 | clang | 0.003678, 0.003353, 0.003419, 0.003608, 0.003528, 0.003448, 0.003428, 0.003459, 0.003429 | 0.003353 | 0.003448 | 0.003678 | 9.379e-09 |
| json_filter | 100000 | rust | 0.003978, 0.004064, 0.003574, 0.003537, 0.003464, 0.003415, 0.003382, 0.003391, 0.003420 | 0.003382 | 0.003464 | 0.004064 | 5.953e-08 |
| json_filter | 400000 | talma | 0.013796, 0.013923, 0.013185, 0.013285, 0.013473, 0.013084, 0.012771, 0.012824, 0.012881 | 0.012771 | 0.013185 | 0.013923 | 1.534e-07 |
| json_filter | 400000 | talma-parent | 0.013355, 0.013231, 0.012769, 0.013168, 0.013111, 0.013165, 0.013108, 0.012906, 0.013008 | 0.012769 | 0.013111 | 0.013355 | 2.735e-08 |
| json_filter | 400000 | c0 | 0.061728, 0.061648, 0.061263, 0.062457, 0.061457, 0.061000, 0.063621, 0.061235, 0.061879 | 0.061000 | 0.061648 | 0.063621 | 5.718e-07 |
| json_filter | 400000 | c2 | 0.018504, 0.017807, 0.017844, 0.017866, 0.018058, 0.018468, 0.018497, 0.018216, 0.018599 | 0.017807 | 0.018216 | 0.018599 | 9.160e-08 |
| json_filter | 400000 | clang | 0.011950, 0.011656, 0.011567, 0.011455, 0.011778, 0.011693, 0.011293, 0.011635, 0.012119 | 0.011293 | 0.011656 | 0.012119 | 5.456e-08 |
| json_filter | 400000 | rust | 0.011747, 0.011509, 0.011527, 0.011133, 0.011596, 0.012508, 0.011424, 0.011540, 0.011377 | 0.011133 | 0.011527 | 0.012508 | 1.291e-07 |
| json_filter | 1600000 | talma | 0.051072, 0.050773, 0.050232, 0.050651, 0.050823, 0.051655, 0.050557, 0.050988, 0.050601 | 0.050232 | 0.050773 | 0.051655 | 1.425e-07 |
| json_filter | 1600000 | talma-parent | 0.050838, 0.051828, 0.050810, 0.051365, 0.051111, 0.051528, 0.051661, 0.052224, 0.051494 | 0.050810 | 0.051494 | 0.052224 | 1.885e-07 |
| json_filter | 1600000 | c0 | 0.245377, 0.247677, 0.245718, 0.243860, 0.243489, 0.246888, 0.248902, 0.268130, 0.266163 | 0.243489 | 0.246888 | 0.268130 | 8.019e-05 |
| json_filter | 1600000 | c2 | 0.077074, 0.072509, 0.073902, 0.075125, 0.075581, 0.077839, 0.076726, 0.103071, 0.098539 | 0.072509 | 0.076726 | 0.103071 | 1.138e-04 |
| json_filter | 1600000 | clang | 0.046289, 0.055130, 0.051906, 0.051904, 0.052631, 0.049956, 0.050144, 0.048605, 0.046348 | 0.046289 | 0.050144 | 0.055130 | 7.626e-06 |
| json_filter | 1600000 | rust | 0.048375, 0.046728, 0.045597, 0.046228, 0.045302, 0.045723, 0.049271, 0.046965, 0.047758 | 0.045302 | 0.046728 | 0.049271 | 1.628e-06 |
| expr_interp | 500000 | talma | 0.007187, 0.005507, 0.005402, 0.005648, 0.006106, 0.006190, 0.006145, 0.005615, 0.006067 | 0.005402 | 0.006067 | 0.007187 | 2.614e-07 |
| expr_interp | 500000 | talma-parent | 0.007003, 0.010448, 0.006189, 0.005906, 0.005448, 0.005799, 0.007095, 0.007143, 0.006605 | 0.005448 | 0.006605 | 0.010448 | 1.953e-06 |
| expr_interp | 500000 | c0 | 0.011843, 0.013697, 0.012063, 0.012540, 0.012314, 0.011540, 0.012554, 0.012302, 0.011957 | 0.011540 | 0.012302 | 0.013697 | 3.370e-07 |
| expr_interp | 500000 | c2 | 0.007868, 0.007094, 0.006275, 0.006252, 0.007441, 0.007231, 0.006654, 0.006582, 0.006813 | 0.006252 | 0.006813 | 0.007868 | 2.617e-07 |
| expr_interp | 500000 | clang | 0.008101, 0.007123, 0.006527, 0.006837, 0.007235, 0.006831, 0.006586, 0.007164, 0.006903 | 0.006527 | 0.006903 | 0.008101 | 1.954e-07 |
| expr_interp | 500000 | rust | 0.007586, 0.007855, 0.007284, 0.006302, 0.006604, 0.006688, 0.006745, 0.006406, 0.009360 | 0.006302 | 0.006745 | 0.009360 | 8.346e-07 |
| expr_interp | 2000000 | talma | 0.021225, 0.020910, 0.020793, 0.021081, 0.022623, 0.023290, 0.022123, 0.022314, 0.022330 | 0.020793 | 0.022123 | 0.023290 | 6.860e-07 |
| expr_interp | 2000000 | talma-parent | 0.022431, 0.020975, 0.020824, 0.021168, 0.020819, 0.020979, 0.020309, 0.021100, 0.020090 | 0.020090 | 0.020975 | 0.022431 | 3.829e-07 |
| expr_interp | 2000000 | c0 | 0.043490, 0.043450, 0.044542, 0.045572, 0.048274, 0.045477, 0.045932, 0.045460, 0.045735 | 0.043450 | 0.045477 | 0.048274 | 1.870e-06 |
| expr_interp | 2000000 | c2 | 0.033130, 0.025281, 0.025489, 0.025777, 0.024755, 0.025322, 0.027023, 0.025979, 0.024095 | 0.024095 | 0.025489 | 0.033130 | 6.383e-06 |
| expr_interp | 2000000 | clang | 0.023658, 0.024209, 0.023442, 0.023665, 0.024874, 0.024240, 0.027414, 0.024402, 0.029260 | 0.023442 | 0.024240 | 0.029260 | 3.507e-06 |
| expr_interp | 2000000 | rust | 0.025765, 0.023979, 0.024026, 0.023906, 0.023850, 0.024031, 0.023883, 0.024968, 0.024087 | 0.023850 | 0.024026 | 0.025765 | 3.795e-07 |
| expr_interp | 8000000 | talma | 0.152923, 0.158396, 0.165911, 0.157001, 0.163231, 0.156419, 0.157674, 0.152858, 0.162292 | 0.152858 | 0.157674 | 0.165911 | 1.799e-05 |
| expr_interp | 8000000 | talma-parent | 0.154747, 0.155225, 0.158179, 0.139822, 0.140500, 0.140100, 0.130748, 0.128331, 0.138065 | 0.128331 | 0.140100 | 0.158179 | 1.036e-04 |
| expr_interp | 8000000 | c0 | 0.209406, 0.200445, 0.197347, 0.196299, 0.196612, 0.204035, 0.196382, 0.224014, 0.233199 | 0.196299 | 0.200445 | 0.233199 | 1.621e-04 |
| expr_interp | 8000000 | c2 | 0.166219, 0.177722, 0.192734, 0.176461, 0.187183, 0.179229, 0.141833, 0.147641, 0.154335 | 0.141833 | 0.176461 | 0.192734 | 2.830e-04 |
| expr_interp | 8000000 | clang | 0.182598, 0.179433, 0.182519, 0.178023, 0.186772, 0.184956, 0.183873, 0.189122, 0.184804 | 0.178023 | 0.183873 | 0.189122 | 1.051e-05 |
| expr_interp | 8000000 | rust | 0.193132, 0.194999, 0.197159, 0.192607, 0.200545, 0.195784, 0.175864, 0.177162, 0.185668 | 0.175864 | 0.193132 | 0.200545 | 6.888e-05 |
| sort_map | 200000 | talma | 0.008553, 0.009038, 0.007945, 0.009948, 0.008393, 0.008337, 0.008536, 0.009164, 0.008423 | 0.007945 | 0.008536 | 0.009948 | 3.120e-07 |
| sort_map | 200000 | talma-parent | 0.009075, 0.008170, 0.009259, 0.008460, 0.009073, 0.008741, 0.008504, 0.008520, 0.008536 | 0.008170 | 0.008536 | 0.009259 | 1.144e-07 |
| sort_map | 200000 | c0 | 0.020712, 0.020799, 0.020167, 0.020275, 0.020325, 0.020332, 0.020406, 0.021089, 0.020964 | 0.020167 | 0.020406 | 0.021089 | 9.887e-08 |
| sort_map | 200000 | c2 | 0.013359, 0.013468, 0.013770, 0.013591, 0.013928, 0.013535, 0.013408, 0.013097, 0.013397 | 0.013097 | 0.013468 | 0.013928 | 5.196e-08 |
| sort_map | 200000 | clang | 0.012796, 0.012625, 0.012986, 0.013112, 0.013175, 0.013231, 0.012705, 0.012354, 0.012963 | 0.012354 | 0.012963 | 0.013231 | 7.350e-08 |
| sort_map | 200000 | rust | 0.008165, 0.008842, 0.007322, 0.008057, 0.008248, 0.007354, 0.007308, 0.007951, 0.007345 | 0.007308 | 0.007951 | 0.008842 | 2.631e-07 |
| sort_map | 800000 | talma | 0.043165, 0.040874, 0.037034, 0.036881, 0.038930, 0.047500, 0.049610, 0.056145, 0.037999 | 0.036881 | 0.040874 | 0.056145 | 3.953e-05 |
| sort_map | 800000 | talma-parent | 0.042633, 0.040678, 0.043095, 0.039304, 0.042578, 0.050962, 0.053651, 0.074397, 0.047190 | 0.039304 | 0.043095 | 0.074397 | 1.054e-04 |
| sort_map | 800000 | c0 | 0.106267, 0.105276, 0.100590, 0.105449, 0.103559, 0.110485, 0.113839, 0.126539, 0.094690 | 0.094690 | 0.105449 | 0.126539 | 7.217e-05 |
| sort_map | 800000 | c2 | 0.064849, 0.060056, 0.062598, 0.066137, 0.059728, 0.062180, 0.060266, 0.059653, 0.058492 | 0.058492 | 0.060266 | 0.066137 | 5.952e-06 |
| sort_map | 800000 | clang | 0.059777, 0.059751, 0.065200, 0.060417, 0.058873, 0.055759, 0.058317, 0.057090, 0.056801 | 0.055759 | 0.058873 | 0.065200 | 6.775e-06 |
| sort_map | 800000 | rust | 0.034435, 0.034275, 0.040626, 0.037770, 0.040049, 0.049299, 0.038858, 0.041686, 0.042299 | 0.034275 | 0.040049 | 0.049299 | 1.833e-05 |
| sort_map | 3200000 | talma | 0.467246, 0.394600, 0.432948, 0.312319, 0.221783, 0.415302, 0.372827, 0.352135, 0.223874 | 0.221783 | 0.372827 | 0.467246 | 6.774e-03 |
| sort_map | 3200000 | talma-parent | 0.414786, 0.432948, 0.279156, 0.274181, 0.276107, 0.256423, 0.323175, 0.299652, 0.271730 | 0.256423 | 0.279156 | 0.432948 | 3.770e-03 |
| sort_map | 3200000 | c0 | 0.599271, 0.540985, 0.472049, 0.460445, 0.455846, 0.484928, 0.538586, 0.499344, 0.535654 | 0.455846 | 0.499344 | 0.599271 | 1.997e-03 |
| sort_map | 3200000 | c2 | 0.305693, 0.266823, 0.290962, 0.279180, 0.278375, 0.287238, 0.271909, 0.266250, 0.270915 | 0.266250 | 0.278375 | 0.305693 | 1.495e-04 |
| sort_map | 3200000 | clang | 0.249528, 0.248486, 0.248652, 0.249693, 0.270352, 0.257097, 0.255484, 0.253180, 0.256915 | 0.248486 | 0.253180 | 0.270352 | 4.274e-05 |
| sort_map | 3200000 | rust | 0.175375, 0.174545, 0.168662, 0.174202, 0.204077, 0.175724, 0.191716, 0.169637, 0.177064 | 0.168662 | 0.175375 | 0.204077 | 1.173e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007182 | 0.006926 | -0.000256 | -3.56% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025067 | 0.025305 | 0.000238 | +0.95% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.098090 | 0.098121 | 0.000031 | +0.03% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001501 | 0.001572 | 0.000071 | +4.73% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003207 | 0.003164 | -0.000043 | -1.34% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009962 | 0.010029 | 0.000067 | +0.67% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.003834 | 0.003928 | 0.000094 | +2.45% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013111 | 0.013185 | 0.000074 | +0.56% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051494 | 0.050773 | -0.000721 | -1.40% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006605 | 0.006067 | -0.000538 | -8.15% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020975 | 0.022123 | 0.001148 | +5.47% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.140100 | 0.157674 | 0.017574 | +12.54% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008536 | 0.008536 | 0.000000 | +0.00% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.043095 | 0.040874 | -0.002221 | -5.15% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.279156 | 0.372827 | 0.093671 | +33.56% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.65x; 64000000->256000000: 3.88x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.01x; 4096->16384: 3.17x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.36x; 400000->1600000: 3.85x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.65x; 2000000->8000000: 7.13x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.79x; 800000->3200000: 9.12x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251432 | 251432 | 251764 | 251768 | 251760 | 252296 |
| dir_walk | 16384 | 20912 | 20912 | 20912 | 20912 | 20912 | 20920 |
| json_filter | 1600000 | 107304 | 107252 | 107416 | 107792 | 107556 | 108016 |
| expr_interp | 8000000 | 501340 | 501500 | 501760 | 500840 | 500728 | 502376 |
| sort_map | 3200000 | 26436 | 26508 | 26760 | 26764 | 26996 | 27344 |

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
| literal_search | 256000000 (buffer bytes) | 0.358105 | 0.085919 | 0.092915 | 0.068461 | 3.85x | 5.23x | 4.17x | 3.65x | 1.22x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010473 | 0.011502 | 0.009807 | 0.009984 | 1.07x | 1.05x | 0.91x | 1.04x | 1.00x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.170895 | 0.057293 | 0.076726 | 0.050144 | 2.23x | 3.41x | 2.98x | 3.37x | 1.23x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.411270 | 0.131579 | 0.176461 | 0.183873 | 2.33x | 2.24x | 3.13x | 2.61x | 0.68x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.365192 | 0.281179 | 0.278375 | 0.253180 | 1.31x | 1.44x | 1.30x | 0.98x | 1.60x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.023987 | 0.024450 | 0.024908 | 7.602e-08 | 0.005989 | 0.006444 | 0.006735 | 6.643e-08 | 3.60x | 4.95x | 3.79x | 3.53x | 1.27x |
| 64000000 | 0.090621 | 0.092947 | 0.094003 | 1.474e-06 | 0.021280 | 0.021747 | 0.022556 | 2.100e-07 | 3.84x | 5.50x | 4.27x | 3.67x | 1.20x |
| 256000000 | 0.356382 | 0.358105 | 0.364977 | 8.055e-06 | 0.084026 | 0.085919 | 0.092064 | 5.704e-06 | 3.85x | 5.23x | 4.17x | 3.65x | 1.22x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001492 | 0.001554 | 0.001685 | 3.502e-09 | 0.001641 | 0.001662 | 0.001734 | 1.023e-09 | 1.01x | 1.05x | 0.94x | 0.99x | 1.00x |
| 4096 | 0.003275 | 0.003317 | 0.003530 | 1.014e-08 | 0.003535 | 0.003566 | 0.003950 | 1.479e-08 | 0.99x | 1.05x | 0.93x | 1.05x | 0.99x |
| 16384 | 0.010192 | 0.010473 | 0.010640 | 2.998e-08 | 0.011112 | 0.011502 | 0.014858 | 1.362e-06 | 1.07x | 1.05x | 0.91x | 1.04x | 1.00x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.010234 | 0.010389 | 0.010525 | 1.291e-08 | 0.004050 | 0.004096 | 0.004359 | 1.217e-08 | 1.99x | 3.01x | 2.54x | 2.64x | 1.18x |
| 400000 | 0.038630 | 0.039335 | 0.040396 | 2.030e-07 | 0.013697 | 0.014437 | 0.015016 | 1.594e-07 | 2.16x | 3.37x | 2.72x | 2.98x | 1.25x |
| 1600000 | 0.160391 | 0.170895 | 0.180708 | 4.028e-05 | 0.055008 | 0.057293 | 0.064060 | 6.582e-06 | 2.23x | 3.41x | 2.98x | 3.37x | 1.23x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.024185 | 0.024524 | 0.025889 | 2.345e-07 | 0.006874 | 0.008069 | 0.009741 | 5.991e-07 | 3.60x | 3.55x | 3.04x | 4.04x | 1.20x |
| 2000000 | 0.093261 | 0.095556 | 0.101880 | 5.867e-06 | 0.031959 | 0.033394 | 0.035669 | 1.428e-06 | 3.75x | 3.94x | 2.86x | 4.32x | 1.39x |
| 8000000 | 0.406726 | 0.411270 | 0.445346 | 2.231e-04 | 0.125855 | 0.131579 | 0.178220 | 5.361e-04 | 2.33x | 2.24x | 3.13x | 2.61x | 0.68x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.011441 | 0.012296 | 0.013151 | 2.844e-07 | 0.012887 | 0.013266 | 0.013808 | 7.121e-08 | 0.91x | 0.95x | 0.93x | 1.44x | 1.67x |
| 800000 | 0.070097 | 0.083730 | 0.130653 | 2.972e-04 | 0.060488 | 0.070772 | 0.078447 | 3.276e-05 | 1.39x | 1.42x | 1.18x | 2.05x | 1.77x |
| 3200000 | 0.335153 | 0.365192 | 0.380474 | 2.390e-04 | 0.271375 | 0.281179 | 0.326691 | 2.917e-04 | 1.31x | 1.44x | 1.30x | 0.98x | 1.60x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.024908, 0.024035, 0.023987, 0.024499, 0.024591, 0.024159, 0.024450, 0.024261, 0.024457 | 0.023987 | 0.024450 | 0.024908 | 7.602e-08 |
| literal_search | 16000000 | rust-safe | 0.006456, 0.005989, 0.005989, 0.006444, 0.006465, 0.006203, 0.006735, 0.006290, 0.006714 | 0.005989 | 0.006444 | 0.006735 | 6.643e-08 |
| literal_search | 64000000 | talma-safe | 0.094003, 0.090916, 0.093700, 0.092310, 0.092947, 0.090621, 0.093481, 0.093839, 0.091695 | 0.090621 | 0.092947 | 0.094003 | 1.474e-06 |
| literal_search | 64000000 | rust-safe | 0.022476, 0.022189, 0.021599, 0.021280, 0.021301, 0.021556, 0.022556, 0.021747, 0.022173 | 0.021280 | 0.021747 | 0.022556 | 2.100e-07 |
| literal_search | 256000000 | talma-safe | 0.362494, 0.357144, 0.358105, 0.358836, 0.362111, 0.357274, 0.357460, 0.364977, 0.356382 | 0.356382 | 0.358105 | 0.364977 | 8.055e-06 |
| literal_search | 256000000 | rust-safe | 0.087921, 0.085919, 0.084773, 0.084605, 0.085219, 0.085974, 0.092064, 0.088349, 0.084026 | 0.084026 | 0.085919 | 0.092064 | 5.704e-06 |
| dir_walk | 1024 | talma-safe | 0.001554, 0.001557, 0.001667, 0.001492, 0.001544, 0.001685, 0.001560, 0.001547, 0.001537 | 0.001492 | 0.001554 | 0.001685 | 3.502e-09 |
| dir_walk | 1024 | rust-safe | 0.001684, 0.001662, 0.001652, 0.001734, 0.001677, 0.001644, 0.001650, 0.001641, 0.001722 | 0.001641 | 0.001662 | 0.001734 | 1.023e-09 |
| dir_walk | 4096 | talma-safe | 0.003289, 0.003275, 0.003506, 0.003386, 0.003497, 0.003530, 0.003317, 0.003294, 0.003287 | 0.003275 | 0.003317 | 0.003530 | 1.014e-08 |
| dir_walk | 4096 | rust-safe | 0.003566, 0.003535, 0.003578, 0.003557, 0.003562, 0.003562, 0.003950, 0.003573, 0.003621 | 0.003535 | 0.003566 | 0.003950 | 1.479e-08 |
| dir_walk | 16384 | talma-safe | 0.010192, 0.010201, 0.010640, 0.010473, 0.010593, 0.010608, 0.010378, 0.010309, 0.010635 | 0.010192 | 0.010473 | 0.010640 | 2.998e-08 |
| dir_walk | 16384 | rust-safe | 0.011809, 0.011411, 0.011488, 0.011502, 0.014858, 0.011112, 0.013315, 0.011241, 0.011650 | 0.011112 | 0.011502 | 0.014858 | 1.362e-06 |
| json_filter | 100000 | talma-safe | 0.010525, 0.010234, 0.010244, 0.010513, 0.010370, 0.010389, 0.010235, 0.010499, 0.010428 | 0.010234 | 0.010389 | 0.010525 | 1.291e-08 |
| json_filter | 100000 | rust-safe | 0.004111, 0.004164, 0.004057, 0.004325, 0.004068, 0.004359, 0.004096, 0.004050, 0.004076 | 0.004050 | 0.004096 | 0.004359 | 1.217e-08 |
| json_filter | 400000 | talma-safe | 0.040396, 0.039347, 0.039272, 0.039354, 0.038896, 0.039420, 0.039328, 0.039335, 0.038630 | 0.038630 | 0.039335 | 0.040396 | 2.030e-07 |
| json_filter | 400000 | rust-safe | 0.014940, 0.015016, 0.014255, 0.014667, 0.014437, 0.014167, 0.013697, 0.014593, 0.014097 | 0.013697 | 0.014437 | 0.015016 | 1.594e-07 |
| json_filter | 1600000 | talma-safe | 0.177746, 0.180708, 0.164167, 0.171568, 0.168573, 0.160391, 0.170895, 0.164199, 0.174861 | 0.160391 | 0.170895 | 0.180708 | 4.028e-05 |
| json_filter | 1600000 | rust-safe | 0.064060, 0.056631, 0.055008, 0.057545, 0.057464, 0.057293, 0.058244, 0.055888, 0.055040 | 0.055008 | 0.057293 | 0.064060 | 6.582e-06 |
| expr_interp | 500000 | talma-safe | 0.024631, 0.024185, 0.024426, 0.024875, 0.024524, 0.024189, 0.024479, 0.025889, 0.024636 | 0.024185 | 0.024524 | 0.025889 | 2.345e-07 |
| expr_interp | 500000 | rust-safe | 0.008568, 0.008249, 0.007776, 0.008069, 0.006874, 0.008581, 0.007536, 0.009741, 0.007553 | 0.006874 | 0.008069 | 0.009741 | 5.991e-07 |
| expr_interp | 2000000 | talma-safe | 0.093261, 0.096900, 0.096124, 0.095556, 0.093948, 0.094048, 0.096603, 0.094814, 0.101880 | 0.093261 | 0.095556 | 0.101880 | 5.867e-06 |
| expr_interp | 2000000 | rust-safe | 0.033204, 0.032962, 0.033956, 0.032907, 0.033394, 0.031959, 0.035531, 0.034764, 0.035669 | 0.031959 | 0.033394 | 0.035669 | 1.428e-06 |
| expr_interp | 8000000 | talma-safe | 0.445052, 0.427022, 0.411270, 0.413458, 0.406863, 0.409972, 0.408901, 0.445346, 0.406726 | 0.406726 | 0.411270 | 0.445346 | 2.231e-04 |
| expr_interp | 8000000 | rust-safe | 0.177572, 0.171481, 0.178220, 0.173675, 0.125855, 0.131579, 0.130570, 0.127403, 0.129062 | 0.125855 | 0.131579 | 0.178220 | 5.361e-04 |
| sort_map | 200000 | talma-safe | 0.012316, 0.011725, 0.012296, 0.012413, 0.011800, 0.013151, 0.011441, 0.012620, 0.011507 | 0.011441 | 0.012296 | 0.013151 | 2.844e-07 |
| sort_map | 200000 | rust-safe | 0.013587, 0.012887, 0.013266, 0.013024, 0.013209, 0.013808, 0.013239, 0.013506, 0.013306 | 0.012887 | 0.013266 | 0.013808 | 7.121e-08 |
| sort_map | 800000 | talma-safe | 0.083730, 0.070097, 0.090309, 0.130653, 0.088827, 0.081287, 0.096342, 0.074499, 0.073339 | 0.070097 | 0.083730 | 0.130653 | 2.972e-04 |
| sort_map | 800000 | rust-safe | 0.065585, 0.070772, 0.068924, 0.072230, 0.070796, 0.078447, 0.076774, 0.060488, 0.062134 | 0.060488 | 0.070772 | 0.078447 | 3.276e-05 |
| sort_map | 3200000 | talma-safe | 0.338053, 0.373001, 0.374298, 0.367593, 0.347026, 0.380474, 0.365192, 0.335153, 0.357412 | 0.335153 | 0.365192 | 0.380474 | 2.390e-04 |
| sort_map | 3200000 | rust-safe | 0.306895, 0.281179, 0.276747, 0.326691, 0.284199, 0.271375, 0.278991, 0.274056, 0.281373 | 0.271375 | 0.281179 | 0.326691 | 2.917e-04 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 267420 | 252308 | 251764 | 251768 | 251760 | 251432 | 252296 |
| dir_walk | 16384 | 20920 | 20980 | 20912 | 20912 | 20912 | 20912 | 20920 |
| json_filter | 1600000 | 107304 | 107704 | 107416 | 107792 | 107556 | 107304 | 108016 |
| expr_interp | 8000000 | 501452 | 502116 | 501760 | 500840 | 500728 | 501340 | 502376 |
| sort_map | 3200000 | 26508 | 27360 | 26760 | 26764 | 26996 | 26436 | 27344 |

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
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.098121 | 0.092915 | 0.068461 | 0.070289 (raw Rust) | 1.06x | 1.43x | 1.40x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.010029 | 0.009807 | 0.009984 | 0.011457 (raw Rust) | 1.02x | 1.00x | 0.88x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.050773 | 0.076726 | 0.050144 | 0.046728 (raw Rust) | 0.66x | 1.01x | 1.09x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.157674 | 0.176461 | 0.183873 | 0.193132 (raw Rust) | 0.89x | 0.86x | 0.82x | - |
| T-W5 | not met | raw | sort_map, 3200000 (i64 elements) | 0.372827 | 0.278375 | 0.253180 | 0.175375 (raw Rust) | 1.34x | 1.47x | 2.13x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.358105 | 0.092915 | 0.068461 | 0.085919 (safe Rust) | 3.85x | 5.23x | 4.17x | Safe Talma/raw Talma 3.65x; Safe Rust/raw Rust 1.22x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.010473 | 0.009807 | 0.009984 | 0.011502 (safe Rust) | 1.07x | 1.05x | 0.91x | Safe Talma/raw Talma 1.04x; Safe Rust/raw Rust 1.00x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.170895 | 0.076726 | 0.050144 | 0.057293 (safe Rust) | 2.23x | 3.41x | 2.98x | Safe Talma/raw Talma 3.37x; Safe Rust/raw Rust 1.23x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.411270 | 0.176461 | 0.183873 | 0.131579 (safe Rust) | 2.33x | 2.24x | 3.13x | Safe Talma/raw Talma 2.61x; Safe Rust/raw Rust 0.68x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.365192 | 0.278375 | 0.253180 | 0.281179 (safe Rust) | 1.31x | 1.44x | 1.30x | Safe Talma/raw Talma 0.98x; Safe Rust/raw Rust 1.60x |


## Workload Callgrind preflight

Tier `borrow-alias-rule` preflight at the smallest workload sizes with parent `tier/checked-bulk-api` and the child working tree. Parent materialized at `/tmp/talma-borrowiYrVrS/parent` from `git archive tier/checked-bulk-api current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-borrowiYrVrS/parent`; both sides use `assembler/target/release/talma_assembler` (assembler source unchanged).

Parent compiler was built from `/tmp/talma-borrowiYrVrS/parent/current/frozen.clif` (1,759,195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`); child compiler was built from `current/frozen.clif` (1,932,054 bytes, sha256 `63aba3fdde911e87aa893093b27cc01f3c8ecbc413623ca2205116afd9165f09`) using the assembler binary above. Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-borrowiYrVrS/parent/stdlib/lib`, `/tmp/talma-borrowiYrVrS/parent/collections/lib`, and `/tmp/talma-borrowiYrVrS/parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/borrow-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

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
