# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (2243609 bytes, sha256 `5c6a595774c11841eb4f34749a7b02ea3e7d3060bedcba40b2b5a26b07fbcd68`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`). Self-compile median wall time 0.259838 s (min 0.256699 s, max 0.265570 s, population variance 6.037e-06), peak RSS 184756 KiB, interposer malloc/free/live/requested bytes 4063199/45278/4017921/146465704. Scaling medians: single-file single M=250=0.004696 s, single M=500=0.009333 s, single M=1000=0.018297 s; modules modules K=10 per=25=0.004855 s, modules K=20 per=25=0.008856 s, modules K=40 per=25=0.018319 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.259838 |
| self-compile peak RSS (KiB) | 184756 |
| self-compile malloc count | 4063199 |
| self-compile free count | 45278 |
| self-compile live count | 4017921 |
| self-compile requested bytes | 146465704 |
| single M=250 median (s) | 0.004696 |
| single M=500 median (s) | 0.009333 |
| single M=1000 median (s) | 0.018297 |
| modules K=10 per=25 median (s) | 0.004855 |
| modules K=20 per=25 median (s) | 0.008856 |
| modules K=40 per=25 median (s) | 0.018319 |
| seed | `current/frozen.clif` (2243609 bytes, sha256 `5c6a595774c11841eb4f34749a7b02ea3e7d3060bedcba40b2b5a26b07fbcd68`) |
| source | `current/src/compiler.talma` (sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`) |
| record | `/tmp/talma-waist-checked-compiler.md` |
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
| seed size | 2243609 bytes |
| seed sha256 | `5c6a595774c11841eb4f34749a7b02ea3e7d3060bedcba40b2b5a26b07fbcd68` |
| source path | `current/src/compiler.talma` |
| source sha256 | `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 0.61 0.82 1.11 2/2039 2486 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000581 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/talma-waist-checked-parent/current/frozen.clif` |
| parent source | /tmp/talma-waist-checked-parent/current/src/compiler.talma |
| parent lib | /tmp/talma-waist-checked-parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-zg3q69b9/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3985839919 | 3985839919 | 0 | +0.0000% | `5c6a595774c11841eb4f34749a7b02ea3e7d3060bedcba40b2b5a26b07fbcd68` | `5c6a595774c11841eb4f34749a7b02ea3e7d3060bedcba40b2b5a26b07fbcd68` |
| single M=250 | 69107746 | 69107746 | 0 | +0.0000% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 142896172 | 142896172 | 0 | +0.0000% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 303600873 | 303600873 | 0 | +0.0000% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 61995152 | 61995152 | 0 | +0.0000% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 130873553 | 130873553 | 0 | +0.0000% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 278843806 | 278843806 | 0 | +0.0000% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.256699 | 0.259838 | 0.265570 | 6.037e-06 | 2243609 | `5c6a595774c11841eb4f34749a7b02ea3e7d3060bedcba40b2b5a26b07fbcd68` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 184756 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=4063199 free=45278 live=4017921 requested_bytes=146465704`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 184756 |
| malloc count | 4063199 |
| free count | 45278 |
| live count | 4017921 |
| requested bytes | 146465704 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004619 | 0.004696 | 0.004905 | 8.515e-09 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.009002 | 0.009333 | 0.009456 | 2.712e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 1.99x |
| single M=1000 | 1000 | 0.017620 | 0.018297 | 0.019039 | 1.684e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 1.96x |

Step median ratios: single M=250->single M=500: 1.99x; single M=500->single M=1000: 1.96x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.004777 | 0.004855 | 0.005240 | 3.301e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.008546 | 0.008856 | 0.009414 | 7.754e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.82x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.017813 | 0.018319 | 0.018829 | 1.016e-07 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.07x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.82x; modules K=20 per=25->modules K=40 per=25: 2.07x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 2243609 bytes, sha256 `5c6a595774c11841eb4f34749a7b02ea3e7d3060bedcba40b2b5a26b07fbcd68`).
Controlled-input self-compile: parent compiler built from `/tmp/talma-waist-checked-parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000656, 0.000772, 0.000611, 0.000761, 0.000604, 0.000586, 0.000769, 0.000581, 0.000586 | 0.000581 | 0.000611 | 0.000772 | 6.372e-09 |
| self-compile | child | 0.265570, 0.260208, 0.259427, 0.259838, 0.259933, 0.260107, 0.257661, 0.256699, 0.257212 | 0.256699 | 0.259838 | 0.265570 | 6.037e-06 |
| self-compile | parent | 0.270762, 0.268308, 0.264001, 0.257848, 0.256560, 0.276542, 0.259516, 0.254194, 0.259454 | 0.254194 | 0.259516 | 0.276542 | 4.923e-05 |
| controlled-input self-compile | child | 0.265570, 0.260208, 0.259427, 0.259838, 0.259933, 0.260107, 0.257661, 0.256699, 0.257212 | 0.256699 | 0.259838 | 0.265570 | 6.037e-06 |
| controlled-input self-compile | parent | 0.275079, 0.271575, 0.268078, 0.262499, 0.276317, 0.269149, 0.263230, 0.264681, 0.266336 | 0.262499 | 0.268078 | 0.276317 | 2.194e-05 |
| single M=250 | child | 0.004619, 0.004696, 0.004690, 0.004876, 0.004669, 0.004905, 0.004761, 0.004659, 0.004727 | 0.004619 | 0.004696 | 0.004905 | 8.515e-09 |
| single M=250 | parent | 0.004625, 0.004551, 0.005134, 0.005037, 0.004985, 0.004970, 0.005401, 0.004864, 0.005012 | 0.004551 | 0.004985 | 0.005401 | 5.805e-08 |
| single M=500 | child | 0.009197, 0.009208, 0.009015, 0.009414, 0.009456, 0.009422, 0.009002, 0.009333, 0.009395 | 0.009002 | 0.009333 | 0.009456 | 2.712e-08 |
| single M=500 | parent | 0.009312, 0.009487, 0.009683, 0.009424, 0.010399, 0.009183, 0.008883, 0.009034, 0.009524 | 0.008883 | 0.009424 | 0.010399 | 1.717e-07 |
| single M=1000 | child | 0.019039, 0.018122, 0.018403, 0.018049, 0.018859, 0.018057, 0.018492, 0.018297, 0.017620 | 0.017620 | 0.018297 | 0.019039 | 1.684e-07 |
| single M=1000 | parent | 0.017617, 0.018076, 0.017965, 0.019205, 0.017245, 0.017881, 0.018105, 0.018127, 0.018207 | 0.017245 | 0.018076 | 0.019205 | 2.488e-07 |
| modules K=10 per=25 | child | 0.004855, 0.004834, 0.004798, 0.005209, 0.004905, 0.005152, 0.004777, 0.005240, 0.004784 | 0.004777 | 0.004855 | 0.005240 | 3.301e-08 |
| modules K=10 per=25 | parent | 0.005085, 0.005007, 0.005172, 0.004787, 0.004825, 0.004805, 0.004817, 0.004807, 0.004817 | 0.004787 | 0.004817 | 0.005172 | 1.883e-08 |
| modules K=20 per=25 | child | 0.008546, 0.009414, 0.009213, 0.008813, 0.008850, 0.009054, 0.009397, 0.008856, 0.008809 | 0.008546 | 0.008856 | 0.009414 | 7.754e-08 |
| modules K=20 per=25 | parent | 0.009627, 0.008970, 0.008802, 0.009136, 0.009078, 0.008852, 0.008791, 0.009531, 0.009267 | 0.008791 | 0.009078 | 0.009627 | 8.369e-08 |
| modules K=40 per=25 | child | 0.018585, 0.017888, 0.018829, 0.017813, 0.018235, 0.018583, 0.018319, 0.018385, 0.018066 | 0.017813 | 0.018319 | 0.018829 | 1.016e-07 |
| modules K=40 per=25 | parent | 0.017892, 0.018237, 0.018604, 0.018501, 0.017735, 0.017978, 0.018029, 0.017665, 0.018488 | 0.017665 | 0.018029 | 0.018604 | 1.071e-07 |

## Parent-versus-child delta

Parent seed `/tmp/talma-waist-checked-parent/current/frozen.clif` (2213833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`), parent source `/tmp/talma-waist-checked-parent/current/src/compiler.talma`, parent lib `/tmp/talma-waist-checked-parent/current/lib`, and parent assembler `assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.259516 | 0.259838 | 0.000322 | +0.12% |
| controlled-input self-compile median wall time (s) | 0.268078 | 0.259838 | -0.008240 | -3.07% |
| self-compile peak RSS (KiB) | 181360 | 184756 | 3396 | +1.87% |
| own-source compiler source bytes | 1037934 | 1050818 | 12884 | +1.24% |
| own-source CLIF bytes | 2213833 | 2243609 | 29776 | +1.34% |
| compiler .text bytes | 473639 | 480911 | 7272 | +1.54% |
| self-compile malloc | 4008772 | 4063199 | 54427 | +1.36% |
| self-compile free | 44877 | 45278 | 401 | +0.89% |
| self-compile live | 3963895 | 4017921 | 54026 | +1.36% |
| self-compile requested_bytes | 144751784 | 146465704 | 1713920 | +1.18% |
| single M=250 median (s) | 0.004985 | 0.004696 | -0.000289 | -5.80% |
| single M=500 median (s) | 0.009424 | 0.009333 | -0.000091 | -0.97% |
| single M=1000 median (s) | 0.018076 | 0.018297 | 0.000221 | +1.22% |
| modules K=10 per=25 median (s) | 0.004817 | 0.004855 | 0.000038 | +0.79% |
| modules K=20 per=25 median (s) | 0.009078 | 0.008856 | -0.000222 | -2.45% |
| modules K=40 per=25 median (s) | 0.018029 | 0.018319 | 0.000290 | +1.61% |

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
| literal_search | 256000000 (buffer bytes) | 0.096608 | 0.223160 | 0.091507 | 0.066221 | 0.069682 | 0.43x | 1.06x | 1.46x | 1.39x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010155 | 0.009876 | 0.009919 | 0.010035 | 0.011822 | 1.03x | 1.02x | 1.01x | 0.86x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.051273 | 0.243017 | 0.070998 | 0.045159 | 0.043702 | 0.21x | 0.72x | 1.14x | 1.17x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.081431 | 0.167212 | 0.091846 | 0.091326 | 0.091581 | 0.49x | 0.89x | 0.89x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.242130 | 0.459372 | 0.269999 | 0.255372 | 0.181050 | 0.53x | 0.90x | 0.95x | 1.34x | byte-equal (`cmp` exit 0) |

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
| seed | `current/frozen.clif` (2243609 bytes, sha256 `5c6a595774c11841eb4f34749a7b02ea3e7d3060bedcba40b2b5a26b07fbcd68`) |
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
| host loadavg | 1.09 0.98 1.13 2/2025 2816 |
| cpu frequency | 5515.741 MHz |
| instrument floor | 0.000564 s (empty C process, best of 9) |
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
| 16000000 | 0.006244 | 0.006595 | 0.007338 | 9.777e-08 | 0.014521 | 0.015162 | 0.015873 | 1.896e-07 | 0.006340 | 0.006728 | 0.007452 | 1.312e-07 | 0.004512 | 0.004926 | 0.005708 | 1.557e-07 | 0.004740 | 0.005125 | 0.005917 | 1.207e-07 | 0.43x | 0.98x | 1.34x | 1.29x |
| 64000000 | 0.023990 | 0.025565 | 0.026549 | 6.812e-07 | 0.056260 | 0.057881 | 0.059080 | 9.604e-07 | 0.022449 | 0.023450 | 0.024071 | 2.878e-07 | 0.016149 | 0.016546 | 0.018959 | 7.125e-07 | 0.016783 | 0.017505 | 0.019552 | 6.495e-07 | 0.44x | 1.09x | 1.55x | 1.46x |
| 256000000 | 0.096055 | 0.096608 | 0.101161 | 2.511e-06 | 0.219949 | 0.223160 | 0.232792 | 2.432e-05 | 0.090579 | 0.091507 | 0.103962 | 1.899e-05 | 0.064742 | 0.066221 | 0.080988 | 2.312e-05 | 0.067618 | 0.069682 | 0.079043 | 1.110e-05 | 0.43x | 1.06x | 1.46x | 1.39x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001236 | 0.001592 | 0.002140 | 6.890e-08 | 0.001459 | 0.001582 | 0.001660 | 2.620e-09 | 0.001565 | 0.001577 | 0.001673 | 1.421e-09 | 0.001574 | 0.001595 | 0.001691 | 1.569e-09 | 0.001746 | 0.001758 | 0.001894 | 1.970e-09 | 1.01x | 1.01x | 1.00x | 0.91x |
| 4096 | 0.002812 | 0.002968 | 0.004186 | 1.913e-07 | 0.003175 | 0.003271 | 0.003673 | 2.445e-08 | 0.003114 | 0.003161 | 0.003498 | 1.334e-08 | 0.002842 | 0.003186 | 0.003494 | 3.150e-08 | 0.003542 | 0.003710 | 0.004213 | 3.705e-08 | 0.91x | 0.94x | 0.93x | 0.80x |
| 16384 | 0.009790 | 0.010155 | 0.013769 | 2.396e-06 | 0.009716 | 0.009876 | 0.012195 | 1.140e-06 | 0.009622 | 0.009919 | 0.011294 | 3.814e-07 | 0.009555 | 0.010035 | 0.013880 | 1.774e-06 | 0.011101 | 0.011822 | 0.014091 | 1.445e-06 | 1.03x | 1.02x | 1.01x | 0.86x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.003882 | 0.003910 | 0.004113 | 5.087e-09 | 0.015507 | 0.015850 | 0.016176 | 3.859e-08 | 0.004926 | 0.005401 | 0.006452 | 2.094e-07 | 0.003175 | 0.003580 | 0.003724 | 3.323e-08 | 0.003322 | 0.003491 | 0.003632 | 8.416e-09 | 0.25x | 0.72x | 1.09x | 1.12x |
| 400000 | 0.013321 | 0.013541 | 0.014165 | 6.695e-08 | 0.060806 | 0.061174 | 0.061834 | 8.367e-08 | 0.018046 | 0.018367 | 0.018814 | 6.878e-08 | 0.011535 | 0.012024 | 0.012971 | 2.087e-07 | 0.011137 | 0.011944 | 0.012656 | 1.795e-07 | 0.22x | 0.74x | 1.13x | 1.13x |
| 1600000 | 0.050719 | 0.051273 | 0.051807 | 1.138e-07 | 0.241406 | 0.243017 | 0.245825 | 1.584e-06 | 0.069788 | 0.070998 | 0.072746 | 7.056e-07 | 0.044762 | 0.045159 | 0.045551 | 5.439e-08 | 0.043232 | 0.043702 | 0.044514 | 1.292e-07 | 0.21x | 0.72x | 1.14x | 1.17x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005397 | 0.005756 | 0.006055 | 4.578e-08 | 0.011025 | 0.011432 | 0.011647 | 5.843e-08 | 0.005875 | 0.006519 | 0.007153 | 1.393e-07 | 0.005956 | 0.006197 | 0.007328 | 2.068e-07 | 0.006255 | 0.006982 | 0.007384 | 1.023e-07 | 0.50x | 0.88x | 0.93x | 0.82x |
| 2000000 | 0.019523 | 0.020734 | 0.021209 | 2.334e-07 | 0.042235 | 0.042669 | 0.043681 | 1.514e-07 | 0.022459 | 0.023663 | 0.023994 | 2.316e-07 | 0.021799 | 0.022503 | 0.024537 | 6.253e-07 | 0.022440 | 0.023296 | 0.024595 | 4.267e-07 | 0.49x | 0.88x | 0.92x | 0.89x |
| 8000000 | 0.079969 | 0.081431 | 0.083033 | 7.503e-07 | 0.166010 | 0.167212 | 0.168906 | 6.334e-07 | 0.089980 | 0.091846 | 0.093854 | 1.514e-06 | 0.089543 | 0.091326 | 0.092126 | 4.610e-07 | 0.089452 | 0.091581 | 0.092418 | 8.091e-07 | 0.49x | 0.89x | 0.89x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008166 | 0.008525 | 0.008824 | 4.406e-08 | 0.019729 | 0.020074 | 0.020855 | 1.474e-07 | 0.013109 | 0.013579 | 0.014054 | 6.120e-08 | 0.012048 | 0.012305 | 0.012492 | 1.829e-08 | 0.006841 | 0.007336 | 0.007708 | 1.044e-07 | 0.42x | 0.63x | 0.69x | 1.16x |
| 800000 | 0.034923 | 0.037910 | 0.040033 | 2.486e-06 | 0.086926 | 0.090565 | 0.092071 | 3.035e-06 | 0.055605 | 0.056499 | 0.057923 | 5.902e-07 | 0.051653 | 0.053952 | 0.054480 | 7.994e-07 | 0.031420 | 0.033527 | 0.034711 | 1.227e-06 | 0.42x | 0.67x | 0.70x | 1.13x |
| 3200000 | 0.206614 | 0.242130 | 0.297439 | 1.105e-03 | 0.436793 | 0.459372 | 0.469406 | 8.762e-05 | 0.262706 | 0.269999 | 0.291722 | 6.607e-05 | 0.248532 | 0.255372 | 0.264266 | 3.296e-05 | 0.168710 | 0.181050 | 0.204191 | 1.557e-04 | 0.53x | 0.90x | 0.95x | 1.34x |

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
| empty-process floor | control | control | 0.000659, 0.000575, 0.000782, 0.000764, 0.000753, 0.000569, 0.000753, 0.000564, 0.000638 | 0.000564 | 0.000659 | 0.000782 | 7.409e-09 |
| literal_search | 16000000 | talma | 0.006244, 0.006630, 0.006400, 0.006606, 0.006595, 0.007338, 0.006346, 0.006465, 0.006894 | 0.006244 | 0.006595 | 0.007338 | 9.777e-08 |
| literal_search | 16000000 | talma-parent | 0.006833, 0.007003, 0.006537, 0.006832, 0.006901, 0.006616, 0.007228, 0.006975, 0.006808 | 0.006537 | 0.006833 | 0.007228 | 3.765e-08 |
| literal_search | 16000000 | c0 | 0.014521, 0.015178, 0.014805, 0.015162, 0.014841, 0.015873, 0.015872, 0.015167, 0.014924 | 0.014521 | 0.015162 | 0.015873 | 1.896e-07 |
| literal_search | 16000000 | c2 | 0.007286, 0.006524, 0.006775, 0.006905, 0.006455, 0.007452, 0.006479, 0.006340, 0.006728 | 0.006340 | 0.006728 | 0.007452 | 1.312e-07 |
| literal_search | 16000000 | clang | 0.005079, 0.004512, 0.004892, 0.004633, 0.005708, 0.005667, 0.005299, 0.004896, 0.004926 | 0.004512 | 0.004926 | 0.005708 | 1.557e-07 |
| literal_search | 16000000 | rust | 0.005917, 0.005125, 0.005211, 0.004763, 0.005236, 0.004740, 0.005096, 0.004989, 0.005534 | 0.004740 | 0.005125 | 0.005917 | 1.207e-07 |
| literal_search | 64000000 | talma | 0.026307, 0.024347, 0.026009, 0.023990, 0.025186, 0.025971, 0.025032, 0.026549, 0.025565 | 0.023990 | 0.025565 | 0.026549 | 6.812e-07 |
| literal_search | 64000000 | talma-parent | 0.025445, 0.025061, 0.024463, 0.024511, 0.025145, 0.027062, 0.023315, 0.025476, 0.024114 | 0.023315 | 0.025061 | 0.027062 | 9.816e-07 |
| literal_search | 64000000 | c0 | 0.057562, 0.056580, 0.059080, 0.058921, 0.058802, 0.057881, 0.056260, 0.058467, 0.057163 | 0.056260 | 0.057881 | 0.059080 | 9.604e-07 |
| literal_search | 64000000 | c2 | 0.023981, 0.022686, 0.024071, 0.023470, 0.022449, 0.023450, 0.022871, 0.022988, 0.023615 | 0.022449 | 0.023450 | 0.024071 | 2.878e-07 |
| literal_search | 64000000 | clang | 0.016149, 0.016348, 0.016361, 0.018959, 0.017279, 0.016395, 0.016546, 0.017610, 0.017067 | 0.016149 | 0.016546 | 0.018959 | 7.125e-07 |
| literal_search | 64000000 | rust | 0.017386, 0.017320, 0.017504, 0.017800, 0.019552, 0.018784, 0.018308, 0.017505, 0.016783 | 0.016783 | 0.017505 | 0.019552 | 6.495e-07 |
| literal_search | 256000000 | talma | 0.096452, 0.101161, 0.096784, 0.096055, 0.096308, 0.098914, 0.096272, 0.097129, 0.096608 | 0.096055 | 0.096608 | 0.101161 | 2.511e-06 |
| literal_search | 256000000 | talma-parent | 0.097962, 0.099345, 0.097217, 0.098362, 0.097207, 0.099702, 0.101569, 0.099042, 0.099937 | 0.097207 | 0.099042 | 0.101569 | 1.769e-06 |
| literal_search | 256000000 | c0 | 0.231535, 0.230574, 0.232792, 0.230786, 0.219949, 0.221383, 0.222334, 0.221654, 0.223160 | 0.219949 | 0.223160 | 0.232792 | 2.432e-05 |
| literal_search | 256000000 | c2 | 0.099184, 0.093543, 0.091138, 0.090579, 0.091385, 0.103962, 0.091062, 0.091507, 0.092197 | 0.090579 | 0.091507 | 0.103962 | 1.899e-05 |
| literal_search | 256000000 | clang | 0.066417, 0.064742, 0.066452, 0.065331, 0.080988, 0.066221, 0.065947, 0.064759, 0.067900 | 0.064742 | 0.066221 | 0.080988 | 2.312e-05 |
| literal_search | 256000000 | rust | 0.069428, 0.067618, 0.068937, 0.079043, 0.069682, 0.069137, 0.073262, 0.073781, 0.071198 | 0.067618 | 0.069682 | 0.079043 | 1.110e-05 |
| dir_walk | 1024 | talma | 0.001654, 0.001629, 0.002140, 0.001592, 0.001271, 0.001317, 0.001236, 0.001415, 0.001620 | 0.001236 | 0.001592 | 0.002140 | 6.890e-08 |
| dir_walk | 1024 | talma-parent | 0.001610, 0.001598, 0.001660, 0.001621, 0.001591, 0.001600, 0.001581, 0.001583, 0.001582 | 0.001581 | 0.001598 | 0.001660 | 5.694e-10 |
| dir_walk | 1024 | c0 | 0.001587, 0.001584, 0.001580, 0.001660, 0.001574, 0.001459, 0.001582, 0.001609, 0.001537 | 0.001459 | 0.001582 | 0.001660 | 2.620e-09 |
| dir_walk | 1024 | c2 | 0.001573, 0.001614, 0.001581, 0.001575, 0.001577, 0.001574, 0.001565, 0.001656, 0.001673 | 0.001565 | 0.001577 | 0.001673 | 1.421e-09 |
| dir_walk | 1024 | clang | 0.001584, 0.001574, 0.001634, 0.001658, 0.001625, 0.001578, 0.001691, 0.001595, 0.001574 | 0.001574 | 0.001595 | 0.001691 | 1.569e-09 |
| dir_walk | 1024 | rust | 0.001790, 0.001761, 0.001758, 0.001746, 0.001753, 0.001894, 0.001796, 0.001746, 0.001757 | 0.001746 | 0.001758 | 0.001894 | 1.970e-09 |
| dir_walk | 4096 | talma | 0.004186, 0.003288, 0.002839, 0.003635, 0.002968, 0.002828, 0.002812, 0.002915, 0.003179 | 0.002812 | 0.002968 | 0.004186 | 1.913e-07 |
| dir_walk | 4096 | talma-parent | 0.002864, 0.002861, 0.002812, 0.002799, 0.002834, 0.003158, 0.002777, 0.003129, 0.002801 | 0.002777 | 0.002834 | 0.003158 | 1.873e-08 |
| dir_walk | 4096 | c0 | 0.003271, 0.003293, 0.003226, 0.003223, 0.003374, 0.003673, 0.003175, 0.003237, 0.003532 | 0.003175 | 0.003271 | 0.003673 | 2.445e-08 |
| dir_walk | 4096 | c2 | 0.003259, 0.003270, 0.003226, 0.003161, 0.003114, 0.003136, 0.003121, 0.003133, 0.003498 | 0.003114 | 0.003161 | 0.003498 | 1.334e-08 |
| dir_walk | 4096 | clang | 0.002945, 0.002842, 0.003151, 0.003276, 0.003210, 0.003186, 0.003494, 0.003117, 0.003238 | 0.002842 | 0.003186 | 0.003494 | 3.150e-08 |
| dir_walk | 4096 | rust | 0.004213, 0.003717, 0.003852, 0.003710, 0.003614, 0.003914, 0.003648, 0.003542, 0.003658 | 0.003542 | 0.003710 | 0.004213 | 3.705e-08 |
| dir_walk | 16384 | talma | 0.013756, 0.013769, 0.010155, 0.009872, 0.009790, 0.010127, 0.009930, 0.011173, 0.012108 | 0.009790 | 0.010155 | 0.013769 | 2.396e-06 |
| dir_walk | 16384 | talma-parent | 0.009965, 0.011745, 0.010315, 0.009875, 0.011784, 0.010641, 0.009566, 0.009749, 0.012250 | 0.009566 | 0.010315 | 0.012250 | 9.126e-07 |
| dir_walk | 16384 | c0 | 0.012160, 0.009716, 0.009726, 0.012195, 0.009876, 0.010154, 0.009863, 0.011985, 0.009858 | 0.009716 | 0.009876 | 0.012195 | 1.140e-06 |
| dir_walk | 16384 | c2 | 0.011125, 0.011294, 0.010033, 0.009622, 0.009638, 0.009632, 0.010485, 0.009718, 0.009919 | 0.009622 | 0.009919 | 0.011294 | 3.814e-07 |
| dir_walk | 16384 | clang | 0.013880, 0.011977, 0.009555, 0.010093, 0.009829, 0.010035, 0.010185, 0.009871, 0.010016 | 0.009555 | 0.010035 | 0.013880 | 1.774e-06 |
| dir_walk | 16384 | rust | 0.013325, 0.013690, 0.011366, 0.011476, 0.014091, 0.014022, 0.011822, 0.011352, 0.011101 | 0.011101 | 0.011822 | 0.014091 | 1.445e-06 |
| json_filter | 100000 | talma | 0.003922, 0.003916, 0.004113, 0.004004, 0.003882, 0.003894, 0.003882, 0.003905, 0.003910 | 0.003882 | 0.003910 | 0.004113 | 5.087e-09 |
| json_filter | 100000 | talma-parent | 0.004071, 0.003890, 0.004019, 0.003755, 0.004220, 0.004326, 0.004011, 0.003932, 0.004097 | 0.003755 | 0.004019 | 0.004326 | 2.610e-08 |
| json_filter | 100000 | c0 | 0.016017, 0.015818, 0.015850, 0.016176, 0.015900, 0.016065, 0.015648, 0.015507, 0.015772 | 0.015507 | 0.015850 | 0.016176 | 3.859e-08 |
| json_filter | 100000 | c2 | 0.005256, 0.005551, 0.006069, 0.005456, 0.006452, 0.005401, 0.005116, 0.005176, 0.004926 | 0.004926 | 0.005401 | 0.006452 | 2.094e-07 |
| json_filter | 100000 | clang | 0.003621, 0.003616, 0.003570, 0.003175, 0.003434, 0.003580, 0.003615, 0.003206, 0.003724 | 0.003175 | 0.003580 | 0.003724 | 3.323e-08 |
| json_filter | 100000 | rust | 0.003468, 0.003491, 0.003479, 0.003632, 0.003616, 0.003494, 0.003491, 0.003613, 0.003322 | 0.003322 | 0.003491 | 0.003632 | 8.416e-09 |
| json_filter | 400000 | talma | 0.013323, 0.013765, 0.013346, 0.013541, 0.013465, 0.014165, 0.013321, 0.013702, 0.013677 | 0.013321 | 0.013541 | 0.014165 | 6.695e-08 |
| json_filter | 400000 | talma-parent | 0.013175, 0.013939, 0.013305, 0.013240, 0.013567, 0.013467, 0.013614, 0.013630, 0.013313 | 0.013175 | 0.013467 | 0.013939 | 5.194e-08 |
| json_filter | 400000 | c0 | 0.061231, 0.061427, 0.060806, 0.061174, 0.060962, 0.061834, 0.061167, 0.060907, 0.061202 | 0.060806 | 0.061174 | 0.061834 | 8.367e-08 |
| json_filter | 400000 | c2 | 0.018046, 0.018367, 0.018073, 0.018392, 0.018072, 0.018084, 0.018636, 0.018814, 0.018441 | 0.018046 | 0.018367 | 0.018814 | 6.878e-08 |
| json_filter | 400000 | clang | 0.011737, 0.011535, 0.012415, 0.012139, 0.012690, 0.011897, 0.011680, 0.012971, 0.012024 | 0.011535 | 0.012024 | 0.012971 | 2.087e-07 |
| json_filter | 400000 | rust | 0.011420, 0.011725, 0.011883, 0.011137, 0.012100, 0.011944, 0.012228, 0.012656, 0.012130 | 0.011137 | 0.011944 | 0.012656 | 1.795e-07 |
| json_filter | 1600000 | talma | 0.051238, 0.051200, 0.051807, 0.050719, 0.051755, 0.051682, 0.051369, 0.051030, 0.051273 | 0.050719 | 0.051273 | 0.051807 | 1.138e-07 |
| json_filter | 1600000 | talma-parent | 0.051106, 0.051884, 0.051450, 0.050897, 0.051938, 0.050880, 0.051590, 0.050301, 0.050577 | 0.050301 | 0.051106 | 0.051938 | 2.914e-07 |
| json_filter | 1600000 | c0 | 0.245825, 0.242433, 0.243462, 0.244511, 0.243017, 0.242386, 0.241406, 0.242154, 0.243084 | 0.241406 | 0.243017 | 0.245825 | 1.584e-06 |
| json_filter | 1600000 | c2 | 0.069788, 0.071765, 0.072746, 0.070109, 0.070363, 0.070738, 0.070998, 0.071039, 0.071011 | 0.069788 | 0.070998 | 0.072746 | 7.056e-07 |
| json_filter | 1600000 | clang | 0.045159, 0.045081, 0.044762, 0.045441, 0.044961, 0.045215, 0.045355, 0.045041, 0.045551 | 0.044762 | 0.045159 | 0.045551 | 5.439e-08 |
| json_filter | 1600000 | rust | 0.043490, 0.043232, 0.043616, 0.043981, 0.043452, 0.043975, 0.043930, 0.044514, 0.043702 | 0.043232 | 0.043702 | 0.044514 | 1.292e-07 |
| expr_interp | 500000 | talma | 0.005457, 0.005756, 0.005930, 0.005832, 0.005397, 0.006055, 0.005609, 0.005694, 0.005966 | 0.005397 | 0.005756 | 0.006055 | 4.578e-08 |
| expr_interp | 500000 | talma-parent | 0.006142, 0.006312, 0.005813, 0.006074, 0.005659, 0.006093, 0.006182, 0.006195, 0.006277 | 0.005659 | 0.006142 | 0.006312 | 4.097e-08 |
| expr_interp | 500000 | c0 | 0.011439, 0.011647, 0.011432, 0.011636, 0.011157, 0.011037, 0.011562, 0.011025, 0.011112 | 0.011025 | 0.011432 | 0.011647 | 5.843e-08 |
| expr_interp | 500000 | c2 | 0.006651, 0.006293, 0.006519, 0.006653, 0.006592, 0.007153, 0.006388, 0.005908, 0.005875 | 0.005875 | 0.006519 | 0.007153 | 1.393e-07 |
| expr_interp | 500000 | clang | 0.007328, 0.006448, 0.005977, 0.005958, 0.006197, 0.006804, 0.006613, 0.005963, 0.005956 | 0.005956 | 0.006197 | 0.007328 | 2.068e-07 |
| expr_interp | 500000 | rust | 0.007384, 0.006255, 0.007310, 0.006988, 0.006691, 0.007041, 0.006981, 0.006982, 0.006739 | 0.006255 | 0.006982 | 0.007384 | 1.023e-07 |
| expr_interp | 2000000 | talma | 0.020734, 0.019523, 0.021209, 0.020020, 0.020454, 0.020780, 0.020492, 0.020875, 0.020905 | 0.019523 | 0.020734 | 0.021209 | 2.334e-07 |
| expr_interp | 2000000 | talma-parent | 0.020383, 0.020915, 0.019537, 0.021280, 0.020536, 0.019861, 0.020729, 0.020477, 0.020976 | 0.019537 | 0.020536 | 0.021280 | 2.674e-07 |
| expr_interp | 2000000 | c0 | 0.042235, 0.042527, 0.042669, 0.043046, 0.042554, 0.042682, 0.042844, 0.043681, 0.042562 | 0.042235 | 0.042669 | 0.043681 | 1.514e-07 |
| expr_interp | 2000000 | c2 | 0.023702, 0.022459, 0.023855, 0.023663, 0.023994, 0.023558, 0.023085, 0.023879, 0.022995 | 0.022459 | 0.023663 | 0.023994 | 2.316e-07 |
| expr_interp | 2000000 | clang | 0.022503, 0.023480, 0.022121, 0.024537, 0.022248, 0.022454, 0.023151, 0.021799, 0.022547 | 0.021799 | 0.022503 | 0.024537 | 6.253e-07 |
| expr_interp | 2000000 | rust | 0.023296, 0.023891, 0.023075, 0.024595, 0.023379, 0.022538, 0.024003, 0.023230, 0.022440 | 0.022440 | 0.023296 | 0.024595 | 4.267e-07 |
| expr_interp | 8000000 | talma | 0.082041, 0.081431, 0.079969, 0.081859, 0.081325, 0.080688, 0.083033, 0.080748, 0.082121 | 0.079969 | 0.081431 | 0.083033 | 7.503e-07 |
| expr_interp | 8000000 | talma-parent | 0.081237, 0.080187, 0.080785, 0.081976, 0.082288, 0.083157, 0.081581, 0.082163, 0.082457 | 0.080187 | 0.081976 | 0.083157 | 7.395e-07 |
| expr_interp | 8000000 | c0 | 0.167125, 0.167212, 0.168906, 0.168007, 0.167480, 0.166668, 0.168028, 0.167109, 0.166010 | 0.166010 | 0.167212 | 0.168906 | 6.334e-07 |
| expr_interp | 8000000 | c2 | 0.089980, 0.092471, 0.091398, 0.091064, 0.093854, 0.090707, 0.093707, 0.091846, 0.092295 | 0.089980 | 0.091846 | 0.093854 | 1.514e-06 |
| expr_interp | 8000000 | clang | 0.091312, 0.091341, 0.092126, 0.089543, 0.091649, 0.091774, 0.091326, 0.091134, 0.091184 | 0.089543 | 0.091326 | 0.092126 | 4.610e-07 |
| expr_interp | 8000000 | rust | 0.090774, 0.092003, 0.092074, 0.092418, 0.090838, 0.092280, 0.091054, 0.091581, 0.089452 | 0.089452 | 0.091581 | 0.092418 | 8.091e-07 |
| sort_map | 200000 | talma | 0.008166, 0.008545, 0.008418, 0.008677, 0.008389, 0.008525, 0.008824, 0.008683, 0.008193 | 0.008166 | 0.008525 | 0.008824 | 4.406e-08 |
| sort_map | 200000 | talma-parent | 0.008701, 0.008942, 0.008808, 0.008222, 0.008341, 0.009295, 0.009106, 0.008515, 0.009147 | 0.008222 | 0.008808 | 0.009295 | 1.237e-07 |
| sort_map | 200000 | c0 | 0.020074, 0.019882, 0.019729, 0.019975, 0.020540, 0.020726, 0.020549, 0.020855, 0.020031 | 0.019729 | 0.020074 | 0.020855 | 1.474e-07 |
| sort_map | 200000 | c2 | 0.013489, 0.014054, 0.013597, 0.013743, 0.013417, 0.013748, 0.013579, 0.013460, 0.013109 | 0.013109 | 0.013579 | 0.014054 | 6.120e-08 |
| sort_map | 200000 | clang | 0.012325, 0.012492, 0.012305, 0.012173, 0.012179, 0.012414, 0.012135, 0.012048, 0.012342 | 0.012048 | 0.012305 | 0.012492 | 1.829e-08 |
| sort_map | 200000 | rust | 0.007655, 0.007408, 0.006892, 0.007336, 0.007708, 0.006841, 0.007676, 0.006959, 0.007299 | 0.006841 | 0.007336 | 0.007708 | 1.044e-07 |
| sort_map | 800000 | talma | 0.040033, 0.037643, 0.037910, 0.038044, 0.039253, 0.038659, 0.036832, 0.035463, 0.034923 | 0.034923 | 0.037910 | 0.040033 | 2.486e-06 |
| sort_map | 800000 | talma-parent | 0.038650, 0.041377, 0.038492, 0.034924, 0.035418, 0.039156, 0.034999, 0.035137, 0.035360 | 0.034924 | 0.035418 | 0.041377 | 5.078e-06 |
| sort_map | 800000 | c0 | 0.090787, 0.090565, 0.086926, 0.092071, 0.089872, 0.090083, 0.087099, 0.091288, 0.091596 | 0.086926 | 0.090565 | 0.092071 | 3.035e-06 |
| sort_map | 800000 | c2 | 0.055957, 0.055694, 0.056499, 0.057923, 0.057664, 0.056567, 0.056386, 0.055605, 0.056987 | 0.055605 | 0.056499 | 0.057923 | 5.902e-07 |
| sort_map | 800000 | clang | 0.053952, 0.052173, 0.051653, 0.053667, 0.053460, 0.054480, 0.054041, 0.054012, 0.054023 | 0.051653 | 0.053952 | 0.054480 | 7.994e-07 |
| sort_map | 800000 | rust | 0.033852, 0.034711, 0.033657, 0.033551, 0.031420, 0.033527, 0.031456, 0.032778, 0.031794 | 0.031420 | 0.033527 | 0.034711 | 1.227e-06 |
| sort_map | 3200000 | talma | 0.206614, 0.240812, 0.297439, 0.216086, 0.291654, 0.242130, 0.225527, 0.293925, 0.269372 | 0.206614 | 0.242130 | 0.297439 | 1.105e-03 |
| sort_map | 3200000 | talma-parent | 0.207664, 0.247011, 0.283107, 0.229971, 0.215106, 0.288028, 0.201229, 0.277510, 0.278086 | 0.201229 | 0.247011 | 0.288028 | 1.092e-03 |
| sort_map | 3200000 | c0 | 0.454918, 0.436793, 0.461515, 0.469406, 0.462349, 0.464623, 0.459372, 0.446594, 0.455859 | 0.436793 | 0.459372 | 0.469406 | 8.762e-05 |
| sort_map | 3200000 | c2 | 0.269953, 0.278671, 0.277386, 0.268164, 0.271428, 0.269999, 0.291722, 0.266469, 0.262706 | 0.262706 | 0.269999 | 0.291722 | 6.607e-05 |
| sort_map | 3200000 | clang | 0.251947, 0.264150, 0.248532, 0.249093, 0.256974, 0.255372, 0.264266, 0.251376, 0.260432 | 0.248532 | 0.255372 | 0.264266 | 3.296e-05 |
| sort_map | 3200000 | rust | 0.168710, 0.177627, 0.174433, 0.195698, 0.171603, 0.202055, 0.186474, 0.204191, 0.181050 | 0.168710 | 0.181050 | 0.204191 | 1.557e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.006833 | 0.006595 | -0.000238 | -3.48% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.025061 | 0.025565 | 0.000504 | +2.01% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.099042 | 0.096608 | -0.002434 | -2.46% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001598 | 0.001592 | -0.000006 | -0.38% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.002834 | 0.002968 | 0.000134 | +4.73% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010315 | 0.010155 | -0.000160 | -1.55% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.004019 | 0.003910 | -0.000109 | -2.71% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.013467 | 0.013541 | 0.000074 | +0.55% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.051106 | 0.051273 | 0.000167 | +0.33% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006142 | 0.005756 | -0.000386 | -6.28% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.020536 | 0.020734 | 0.000198 | +0.96% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.081976 | 0.081431 | -0.000545 | -0.66% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008808 | 0.008525 | -0.000283 | -3.21% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.035418 | 0.037910 | 0.002492 | +7.04% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.247011 | 0.242130 | -0.004881 | -1.98% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.88x; 64000000->256000000: 3.78x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.86x; 4096->16384: 3.42x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.46x; 400000->1600000: 3.79x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.60x; 2000000->8000000: 3.93x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.45x; 800000->3200000: 6.39x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 251508 | 252004 | 251764 | 252004 | 252256 |
| dir_walk | 16384 | 21708 | 21708 | 21708 | 21708 | 21708 | 21712 |
| json_filter | 1600000 | 107300 | 107128 | 107656 | 107536 | 107556 | 108160 |
| expr_interp | 8000000 | 501472 | 501508 | 501760 | 502000 | 501764 | 502372 |
| sort_map | 3200000 | 26120 | 26508 | 26996 | 26996 | 26996 | 27288 |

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
| literal_search | 256000000 (buffer bytes) | 0.147176 | 0.083875 | 0.091507 | 0.066221 | 1.61x | 2.22x | 1.75x | 1.52x | 1.20x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.011501 | 0.012409 | 0.009919 | 0.010035 | 1.16x | 1.15x | 0.93x | 1.13x | 1.05x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.126896 | 0.053680 | 0.070998 | 0.045159 | 1.79x | 2.81x | 2.36x | 2.47x | 1.23x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.119997 | 0.098685 | 0.091846 | 0.091326 | 1.31x | 1.31x | 1.22x | 1.47x | 1.08x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.400743 | 0.275596 | 0.269999 | 0.255372 | 1.48x | 1.57x | 1.45x | 1.66x | 1.52x | byte-equal (`cmp` exit 0) |

## Safe results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians; safety-tax columns are safe/raw median ratios.

### literal_search

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.010061 | 0.010207 | 0.011490 | 2.637e-07 | 0.006014 | 0.006316 | 0.007197 | 1.319e-07 | 1.52x | 2.07x | 1.62x | 1.55x | 1.23x |
| 64000000 | 0.034843 | 0.036268 | 0.039291 | 2.316e-06 | 0.020611 | 0.021149 | 0.022326 | 3.391e-07 | 1.55x | 2.19x | 1.71x | 1.42x | 1.21x |
| 256000000 | 0.137639 | 0.147176 | 0.156255 | 4.421e-05 | 0.082584 | 0.083875 | 0.095760 | 2.328e-05 | 1.61x | 2.22x | 1.75x | 1.52x | 1.20x |

### dir_walk

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001568 | 0.001631 | 0.001978 | 1.286e-08 | 0.001659 | 0.001800 | 0.002147 | 2.129e-08 | 1.03x | 1.02x | 0.91x | 1.02x | 1.02x |
| 4096 | 0.003336 | 0.003352 | 0.003394 | 3.418e-10 | 0.003242 | 0.003681 | 0.003804 | 2.160e-08 | 1.06x | 1.05x | 0.91x | 1.13x | 0.99x |
| 16384 | 0.010121 | 0.011501 | 0.013331 | 1.521e-06 | 0.011202 | 0.012409 | 0.016404 | 2.827e-06 | 1.16x | 1.15x | 0.93x | 1.13x | 1.05x |

### json_filter

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.008469 | 0.008686 | 0.009371 | 6.822e-08 | 0.004171 | 0.004308 | 0.004716 | 4.775e-08 | 1.61x | 2.43x | 2.02x | 2.22x | 1.23x |
| 400000 | 0.032227 | 0.032592 | 0.033020 | 5.629e-08 | 0.013665 | 0.014319 | 0.014601 | 8.588e-08 | 1.77x | 2.71x | 2.28x | 2.41x | 1.20x |
| 1600000 | 0.126149 | 0.126896 | 0.127797 | 2.192e-07 | 0.053512 | 0.053680 | 0.054385 | 9.378e-08 | 1.79x | 2.81x | 2.36x | 2.47x | 1.23x |

### expr_interp

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.007930 | 0.008413 | 0.009741 | 2.320e-07 | 0.006534 | 0.006706 | 0.007065 | 3.831e-08 | 1.29x | 1.36x | 1.25x | 1.46x | 0.96x |
| 2000000 | 0.029885 | 0.030656 | 0.031385 | 1.831e-07 | 0.024180 | 0.025017 | 0.025334 | 1.015e-07 | 1.30x | 1.36x | 1.23x | 1.48x | 1.07x |
| 8000000 | 0.118548 | 0.119997 | 0.121511 | 9.007e-07 | 0.097479 | 0.098685 | 0.098912 | 3.213e-07 | 1.31x | 1.31x | 1.22x | 1.47x | 1.08x |

### sort_map

| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.010643 | 0.011048 | 0.012406 | 2.701e-07 | 0.012921 | 0.013268 | 0.013921 | 9.777e-08 | 0.81x | 0.90x | 0.83x | 1.30x | 1.81x |
| 800000 | 0.052224 | 0.053806 | 0.059424 | 7.254e-06 | 0.056187 | 0.057366 | 0.058786 | 6.913e-07 | 0.95x | 1.00x | 0.94x | 1.42x | 1.71x |
| 3200000 | 0.345656 | 0.400743 | 0.448501 | 1.025e-03 | 0.266344 | 0.275596 | 0.298055 | 7.831e-05 | 1.48x | 1.57x | 1.45x | 1.66x | 1.52x |

## Safe timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up for `talma-safe` and `rust-safe`, followed by minimum, median, maximum, and population variance.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-safe | 0.010302, 0.010061, 0.010175, 0.010359, 0.011330, 0.010149, 0.010207, 0.011490, 0.010115 | 0.010061 | 0.010207 | 0.011490 | 2.637e-07 |
| literal_search | 16000000 | rust-safe | 0.006216, 0.006192, 0.007197, 0.006462, 0.006016, 0.006316, 0.006319, 0.006802, 0.006014 | 0.006014 | 0.006316 | 0.007197 | 1.319e-07 |
| literal_search | 64000000 | talma-safe | 0.037464, 0.039221, 0.036425, 0.034843, 0.036268, 0.035231, 0.039291, 0.035689, 0.036141 | 0.034843 | 0.036268 | 0.039291 | 2.316e-06 |
| literal_search | 64000000 | rust-safe | 0.020675, 0.022326, 0.021397, 0.020611, 0.021009, 0.021149, 0.020757, 0.022155, 0.021330 | 0.020611 | 0.021149 | 0.022326 | 3.391e-07 |
| literal_search | 256000000 | talma-safe | 0.143032, 0.154682, 0.137639, 0.154418, 0.156255, 0.146550, 0.147176, 0.153749, 0.139275 | 0.137639 | 0.147176 | 0.156255 | 4.421e-05 |
| literal_search | 256000000 | rust-safe | 0.095760, 0.085027, 0.082584, 0.084553, 0.083415, 0.083875, 0.083768, 0.094788, 0.083321 | 0.082584 | 0.083875 | 0.095760 | 2.328e-05 |
| dir_walk | 1024 | talma-safe | 0.001645, 0.001640, 0.001614, 0.001625, 0.001625, 0.001978, 0.001568, 0.001646, 0.001631 | 0.001568 | 0.001631 | 0.001978 | 1.286e-08 |
| dir_walk | 1024 | rust-safe | 0.001800, 0.001797, 0.001781, 0.002009, 0.002011, 0.001659, 0.001885, 0.002147, 0.001757 | 0.001659 | 0.001800 | 0.002147 | 2.129e-08 |
| dir_walk | 4096 | talma-safe | 0.003350, 0.003357, 0.003384, 0.003394, 0.003336, 0.003347, 0.003338, 0.003352, 0.003359 | 0.003336 | 0.003352 | 0.003394 | 3.418e-10 |
| dir_walk | 4096 | rust-safe | 0.003652, 0.003692, 0.003681, 0.003649, 0.003645, 0.003693, 0.003681, 0.003804, 0.003242 | 0.003242 | 0.003681 | 0.003804 | 2.160e-08 |
| dir_walk | 16384 | talma-safe | 0.013209, 0.010432, 0.010509, 0.011501, 0.013331, 0.012800, 0.010511, 0.012467, 0.010121 | 0.010121 | 0.011501 | 0.013331 | 1.521e-06 |
| dir_walk | 16384 | rust-safe | 0.011983, 0.014126, 0.011202, 0.011289, 0.016404, 0.014478, 0.013231, 0.012409, 0.011315 | 0.011202 | 0.012409 | 0.016404 | 2.827e-06 |
| json_filter | 100000 | talma-safe | 0.008741, 0.008686, 0.008531, 0.008952, 0.008469, 0.008536, 0.009371, 0.008685, 0.008832 | 0.008469 | 0.008686 | 0.009371 | 6.822e-08 |
| json_filter | 100000 | rust-safe | 0.004221, 0.004472, 0.004219, 0.004171, 0.004172, 0.004652, 0.004689, 0.004716, 0.004308 | 0.004171 | 0.004308 | 0.004716 | 4.775e-08 |
| json_filter | 400000 | talma-safe | 0.032715, 0.032474, 0.033020, 0.032557, 0.033009, 0.032592, 0.032754, 0.032227, 0.032582 | 0.032227 | 0.032592 | 0.033020 | 5.629e-08 |
| json_filter | 400000 | rust-safe | 0.014319, 0.013665, 0.013883, 0.014556, 0.014395, 0.014601, 0.014095, 0.014421, 0.014269 | 0.013665 | 0.014319 | 0.014601 | 8.588e-08 |
| json_filter | 1600000 | talma-safe | 0.126527, 0.127797, 0.127218, 0.126149, 0.126334, 0.126803, 0.127071, 0.126896, 0.127018 | 0.126149 | 0.126896 | 0.127797 | 2.192e-07 |
| json_filter | 1600000 | rust-safe | 0.053512, 0.053680, 0.053833, 0.053614, 0.054322, 0.053773, 0.053616, 0.053550, 0.054385 | 0.053512 | 0.053680 | 0.054385 | 9.378e-08 |
| expr_interp | 500000 | talma-safe | 0.008211, 0.008413, 0.008493, 0.009741, 0.008389, 0.008868, 0.008411, 0.008604, 0.007930 | 0.007930 | 0.008413 | 0.009741 | 2.320e-07 |
| expr_interp | 500000 | rust-safe | 0.006941, 0.007065, 0.006761, 0.006706, 0.006555, 0.006540, 0.006534, 0.006584, 0.006977 | 0.006534 | 0.006706 | 0.007065 | 3.831e-08 |
| expr_interp | 2000000 | talma-safe | 0.030609, 0.031385, 0.030931, 0.030656, 0.030732, 0.030276, 0.030154, 0.029885, 0.030896 | 0.029885 | 0.030656 | 0.031385 | 1.831e-07 |
| expr_interp | 2000000 | rust-safe | 0.024841, 0.025024, 0.024180, 0.024980, 0.025017, 0.025089, 0.025283, 0.025334, 0.024809 | 0.024180 | 0.025017 | 0.025334 | 1.015e-07 |
| expr_interp | 8000000 | talma-safe | 0.119378, 0.121131, 0.118548, 0.121147, 0.121511, 0.119997, 0.120728, 0.119403, 0.119678 | 0.118548 | 0.119997 | 0.121511 | 9.007e-07 |
| expr_interp | 8000000 | rust-safe | 0.098685, 0.097778, 0.098892, 0.098417, 0.097553, 0.098872, 0.098770, 0.097479, 0.098912 | 0.097479 | 0.098685 | 0.098912 | 3.213e-07 |
| sort_map | 200000 | talma-safe | 0.010643, 0.012406, 0.011198, 0.011132, 0.010691, 0.010931, 0.011687, 0.010932, 0.011048 | 0.010643 | 0.011048 | 0.012406 | 2.701e-07 |
| sort_map | 200000 | rust-safe | 0.013921, 0.013550, 0.013268, 0.013116, 0.013322, 0.013012, 0.012936, 0.012921, 0.013500 | 0.012921 | 0.013268 | 0.013921 | 9.777e-08 |
| sort_map | 800000 | talma-safe | 0.053488, 0.052525, 0.059424, 0.059037, 0.053123, 0.053806, 0.053832, 0.057643, 0.052224 | 0.052224 | 0.053806 | 0.059424 | 7.254e-06 |
| sort_map | 800000 | rust-safe | 0.058786, 0.057028, 0.056975, 0.058477, 0.057366, 0.056637, 0.058187, 0.057896, 0.056187 | 0.056187 | 0.057366 | 0.058786 | 6.913e-07 |
| sort_map | 3200000 | talma-safe | 0.400743, 0.382997, 0.448501, 0.416611, 0.431029, 0.378503, 0.419880, 0.345656, 0.360438 | 0.345656 | 0.400743 | 0.448501 | 1.025e-03 |
| sort_map | 3200000 | rust-safe | 0.270737, 0.298055, 0.271659, 0.284126, 0.275005, 0.266344, 0.281362, 0.275596, 0.281275 | 0.266344 | 0.275596 | 0.298055 | 7.831e-05 |

## Safe peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 268564 | 252336 | 252004 | 251764 | 252004 | 251508 | 252256 |
| dir_walk | 16384 | 21712 | 21716 | 21708 | 21708 | 21708 | 21708 | 21712 |
| json_filter | 1600000 | 107296 | 108168 | 107656 | 107536 | 107556 | 107300 | 108160 |
| expr_interp | 8000000 | 501452 | 502060 | 501760 | 502000 | 501764 | 501472 | 502372 |
| sort_map | 3200000 | 26516 | 27308 | 26996 | 26996 | 26996 | 26120 | 27288 |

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
| T-W1 | not met | raw | literal_search, 256000000 (buffer bytes) | 0.096608 | 0.091507 | 0.066221 | 0.069682 (raw Rust) | 1.06x | 1.46x | 1.39x | - |
| T-W2 | not met | raw | dir_walk, 16384 (generated files) | 0.010155 | 0.009919 | 0.010035 | 0.011822 (raw Rust) | 1.02x | 1.01x | 0.86x | - |
| T-W3 | not met | raw | json_filter, 1600000 (JSON records) | 0.051273 | 0.070998 | 0.045159 | 0.043702 (raw Rust) | 0.72x | 1.14x | 1.17x | - |
| T-W4 | beat both | raw | expr_interp, 8000000 (8-instruction groups) | 0.081431 | 0.091846 | 0.091326 | 0.091581 (raw Rust) | 0.89x | 0.89x | 0.89x | - |
| T-W5 | semi-met | raw | sort_map, 3200000 (i64 elements) | 0.242130 | 0.269999 | 0.255372 | 0.181050 (raw Rust) | 0.90x | 0.95x | 1.34x | - |
| S-W1 | not met | safe | literal_search, 256000000 (buffer bytes) | 0.147176 | 0.091507 | 0.066221 | 0.083875 (safe Rust) | 1.61x | 2.22x | 1.75x | Safe Talma/raw Talma 1.52x; Safe Rust/raw Rust 1.20x |
| S-W2 | not met | safe | dir_walk, 16384 (generated files) | 0.011501 | 0.009919 | 0.010035 | 0.012409 (safe Rust) | 1.16x | 1.15x | 0.93x | Safe Talma/raw Talma 1.13x; Safe Rust/raw Rust 1.05x |
| S-W3 | not met | safe | json_filter, 1600000 (JSON records) | 0.126896 | 0.070998 | 0.045159 | 0.053680 (safe Rust) | 1.79x | 2.81x | 2.36x | Safe Talma/raw Talma 2.47x; Safe Rust/raw Rust 1.23x |
| S-W4 | not met | safe | expr_interp, 8000000 (8-instruction groups) | 0.119997 | 0.091846 | 0.091326 | 0.098685 (safe Rust) | 1.31x | 1.31x | 1.22x | Safe Talma/raw Talma 1.47x; Safe Rust/raw Rust 1.08x |
| S-W5 | not met | safe | sort_map, 3200000 (i64 elements) | 0.400743 | 0.269999 | 0.255372 | 0.275596 (safe Rust) | 1.48x | 1.57x | 1.45x | Safe Talma/raw Talma 1.66x; Safe Rust/raw Rust 1.52x |

## waist-checked-inline tier record

Tier `waist-checked-inline` is a compiler tier on parent `tier/ir-bounds-inline` at commit `8651c4cd7f15610eda2516b4fd91bec6f57b816b`. It extends the typed core-IR checked call-graph pass in `current/lib/cmp/bounds.talma` to all structurally checked call graphs without the `irbCompilerMinExpandedNodes = 64` minimum expanded-size exclusion, keeps the deterministic cost model bounds (`MAX_CALLEE_NODES = 256`, `MAX_CALLEE_REPLICATION_NODES = 2048`, `MAX_TOTAL_SITES = 256`, `MAX_TOTAL_NODES = 8192`, `MAX_FUNCTION_NODES = 4096`, `MAX_PROGRESS_ROUNDS = 32`), and adds guard lifting/fact propagation and TLet reassociation so small checked accessors such as `arrGet`, `arrPut`, `bufByte`, and `bufPutByte` inline with evaluation order, store/load order, trap/exit 136, and out-of-line definitions preserved. Guard-top callees are rewritten only at a direct TLet value in a tail-emitted position so their guard lifts to a terminating tail branch; other checked callees are rewritten at ordinary `TCall` sites. Simple pure arguments are alpha-substituted recursively; complex arguments remain once-evaluated fresh `TLet` bindings. The pass remains structurally a no-op on programs with no top-level guard `TIf` whose branch is a literal-136 noreturn extern call, so compiler source and all raw workload CLIF stay neutral. `clif_A == clif_B == clif_C == current/frozen.clif` (2,243,609 bytes, sha256 `5c6a595774c11841eb4f34749a7b02ea3e7d3060bedcba40b2b5a26b07fbcd68`). Seven engine rows all delta 0 within the +0.10% allowance with equal parent/child output hashes and controlled-input output equal to the child seed. Compiler cost fields: `.text` 473,639 -> 480,911 bytes (+7,272, +1.54%), own-source source 1,037,934 -> 1,050,818 bytes, own-source CLIF 2,213,833 -> 2,243,609 bytes, own-source self-compile median wall 0.259516 -> 0.259838 s, peak RSS 181,360 -> 184,756 KiB, interposer child malloc/free/live/requested 4,063,199/45,278/4,017,921/146,465,704. Ten-row preflight two-run identical with byte-equal outputs: raw rows delta 0; safe `literal_search` -15,625 Ir (-0.0045%), `dir_walk` -2,087 Ir (-0.1427%), `json_filter` 0, `expr_interp` -12,499,994 Ir (-4.7231%, F091 closed), `sort_map` 0. Five-workload raw/safe output parity passes at all three sizes before timing. Quiet-host parent-mode workload session passed (machine quiet at start, loadavg 1.09 0.98 1.13, CPU 5515.741 MHz) with one warm-up and N=9; Binary sizes raw deltas all -8 bytes, safe deltas -8, +8, -8, -8, -8 bytes for `literal_search`, `dir_walk`, `json_filter`, `expr_interp`, `sort_map`. Pass-specific suite records 18 positive and 6 fire-on-fault arms (previous ir-bounds 11 positive/4 fault preserved plus 7 new positive and 2 new fault arms): small-accessor positive loop, exit-136 trap, guard-page canary, and store-before-trap ordering; fire-on-fault arms for restoring a 64-node exclusion (probeSlot calls=1) and swapping lifted guard success/trap arms (rc=136 on in-bounds positive), with all behavioral mutants compiling, assembling, linking, and running and rejection on observed output/exit or the new positive call-count arm. F090 remains open with owner `compiler/emission or waist-inliner follow-up`, trigger `next emit/core-IR tier`, closure criterion `emit uses a typed i64 placeholder or trap-terminated branch shape so a checked trap-bearing callee can inline into a narrow-first-parameter caller and assemble, run with matching output, and pass positive and fire-on-fault arms`, and falsifier unchanged; F091 target callers `execGo`, `genGo`, `scanGo`, and `jRec` have long/ptr/data first parameters and are not skipped by `irbCallerFirstParamOk`, and this tier's safe `expr_interp` reduction is obtained without inlining into a narrow-first-parameter caller. Follow-on `waist-general-inline` is not implemented; moving general CLIF inlining into the compiler pass and removing the assembler inliner and `MAX_CALLEE_INSTRUCTIONS = 64` requires a separate bootstrap/self-hosting decision because a general inliner changes compiler-source CLIF. No timing threshold or CI timing assertion is added.

## Workload Callgrind preflight

Tier `waist-checked-inline` preflight at the smallest workload sizes with parent `tier/ir-bounds-inline` at commit `8651c4cd7f15610eda2516b4fd91bec6f57b816b`. Parent materialized at `/tmp/talma-waist-checked-parent` from `git archive tier/ir-bounds-inline current assembler stdlib collections benchmarks/workloads | tar -x -C /tmp/talma-waist-checked-parent`; both sides use `assembler/target/release/talma_assembler` (7,364,064 bytes, sha256 `4ca3657a4c8034092c80ca3dafe9ff5073dd6e9911aea19e4c4983239e215f55`; assembler source unchanged from parent). Parent compiler was built from `/tmp/talma-waist-checked-parent/current/frozen.clif` (2,213,833 bytes, sha256 `edc284bd5accc3ea5522f93441de18e60fcb21ca98fada4dbe3dffcd00766688`) to `/tmp/talma-waist-checked-preflight/compiler-parent` (626,992 bytes, sha256 `fbf1295025953bb0c9be98ec58ed60cee58b3ace3bc61ffedcf4d4e8017df6b4`); child compiler was built from `current/frozen.clif` (2,243,609 bytes, sha256 `5c6a595774c11841eb4f34749a7b02ea3e7d3060bedcba40b2b5a26b07fbcd68`) to `/tmp/talma-waist-checked-preflight/compiler-child` (636,136 bytes, sha256 `13a3b30225693e15847a6efa5df3db706f7c55e3af98e29c7b707d50c9f203c8`). Workload CLIF was compiled with `<compiler> -I <stdlib-root> <workload-source>` for raw and `<compiler> -I <stdlib-root> -I <collections-root> <safe-workload-source>` for safe, then assembled and linked with `cc`. Parent used `/tmp/talma-waist-checked-parent/stdlib/lib`, `/tmp/talma-waist-checked-parent/collections/lib`, and `/tmp/talma-waist-checked-parent/benchmarks/workloads`; child used `stdlib/lib`, `collections/lib`, and `benchmarks/workloads`. The deterministic `dir_walk` tree at `/tmp/talma-waist-checked-preflight/tree_1024` was generated with the `benchmarks/workloads/run.sh` layout.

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

`assembler/src/inline_pass.rs` (sha256 `3988fe62ca4c0731ad160b750fc3669ba84e1a5296707a64ae2c14d0ff0b464e`) and `assembler/src/main.rs` (sha256 `32d0ceb486cf63ed45feaa92ff84c0bef3c642ec198dd132e9b42faeb2f6956f`) are byte-identical to parent; `MAX_CALLEE_INSTRUCTIONS = 64` and the assembler inliner are unchanged. `TALMA_ASM_INLINE_STATS=1` on the affected safe outputs: `expr_interp` parent functions=139 eligible_callees=23 inlined_call_sites=104 inlined_instructions=1594 rounds=2, child functions=139 eligible_callees=17 inlined_call_sites=124 inlined_instructions=831 rounds=2 (the compiler pass removed all checked `arrGet`/`arrPut` call sites, so the assembler only inlines remaining pure accessors); `literal_search` parent 22/109/1813 rounds=2, child 18/126/1069 rounds=2; `dir_walk` parent 31/106/1650 rounds=2, child 26/115/1130 rounds=2; `json_filter` parent 24/99/1663 rounds=3, child 22/108/1220 rounds=2; `sort_map` parent 26/105/1796 rounds=3, child 21/114/1306 rounds=3; raw rows unchanged (`literal_search` 6/7/230, `dir_walk` 8/14/357, `json_filter` 6/7/166, `expr_interp` 6/8/135, `sort_map` 9/11/351, all rounds=2). Recorded bounded skipped class: guard-top checked accessors at value-position condition/argument/branch call sites (for example `bufByte` in `matchAt` conditions) are skipped by the compiler's direct-tail guard-lift eligibility and may still be inlined by the unchanged assembler when their CLIF body is at most 64 instructions; the compiler pass owns all checked call-site decisions at direct tail TLet sites, including all `execGo`/`genGo` `arrGet`/`arrPut` sites. Narrow-first-parameter callers remain skipped by `irbCallerFirstParamOk` (F090). The general inliner move, assembler inliner removal, and removal of `MAX_CALLEE_INSTRUCTIONS = 64` remain the follow-on `waist-general-inline` tier and require a separate bootstrap/self-hosting decision because a general inliner changes compiler-source CLIF and breaks the fixed-point protocol.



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
