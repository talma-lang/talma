# Talma benchmarks

This is the single current benchmark summary. The reset records source and seed
identity; it does not run a new timing benchmark. Full compiler and workload
runs replace their marked section here and preserve the other section.

<!-- benchmark-section:compiler -->
## Compiler

## Summary

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores) with the compiler built from `current/frozen.clif` (1594736 bytes, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`) compiling `current/src/compiler.talma` with `-I current/lib` (source sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`). Self-compile median wall time 0.213270 s (min 0.212774 s, max 0.221953 s, population variance 8.623e-06), peak RSS 133020 KiB, interposer malloc/free/live/requested bytes 2939400/36648/2902752/104734696. Scaling medians: single-file single M=250=0.005145 s, single M=500=0.012069 s, single M=1000=0.033319 s; modules modules K=10 per=25=0.005265 s, modules K=20 per=25=0.010241 s, modules K=40 per=25=0.025545 s. Self-compile CLIF equals the seed byte-for-byte and every fixture emits byte-identical CLIF across two compiles. These are single-host single-session measurements with one warm-up and N=9 timed trials; every timed measurement reports its trials, minimum, median, maximum, and population variance. When `--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% per-row allowance). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for added compiler code; no normalized compile-rate gate is applied. Compiler `.text` is the compiler object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added.

| metric | value |
|---|---|
| self-compile median wall time (s) | 0.213270 |
| self-compile peak RSS (KiB) | 133020 |
| self-compile malloc count | 2939400 |
| self-compile free count | 36648 |
| self-compile live count | 2902752 |
| self-compile requested bytes | 104734696 |
| single M=250 median (s) | 0.005145 |
| single M=500 median (s) | 0.012069 |
| single M=1000 median (s) | 0.033319 |
| modules K=10 per=25 median (s) | 0.005265 |
| modules K=20 per=25 median (s) | 0.010241 |
| modules K=40 per=25 median (s) | 0.025545 |
| seed | `current/frozen.clif` (1594736 bytes, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`) |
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
| parent assembler | `/tmp/literal-vector-fill-i1PdKd/parent/assembler/target/release/talma_assembler` |
| seed path | `current/frozen.clif` |
| seed size | 1594736 bytes |
| seed sha256 | `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192` |
| source path | `current/src/compiler.talma` |
| source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| lib path | `current/lib` |
| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |
| quiet check | machine quiet at start (no process above 5% CPU) |
| host loadavg | 1.54 1.00 1.14 3/4664 3064 |
| cpu frequency | 624.194 MHz |
| empty-process floor | 0.000587 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| parent seed | `/tmp/literal-vector-fill-i1PdKd/parent/current/frozen.clif` |
| parent source | /tmp/literal-vector-fill-i1PdKd/parent/current/src/compiler.talma |
| parent lib | /tmp/literal-vector-fill-i1PdKd/parent/current/lib |
| controlled input | compile `current/src/compiler.talma` with `-I current/lib` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I current/lib` for both compilers |
| compiler .text instrument | `size -A` on the compiler object `.text` section |
| engine gate instrument | Callgrind guest Ir on one normalized compiler copy at `/tmp/talma-compiler-bench-77xvp0pf/engine/compiler`; parent and child copied one at a time to the same pathname with identical source, include-root, and fixture path strings; `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>` with RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from `callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout compared byte-for-byte with native output |
| engine allowance (percent) | 0.10 |

## Engine instruction counts

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3597083201 | 3597083201 | 0 | +0.0000% | `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192` | `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192` |
| single M=250 | 86481544 | 86481544 | 0 | +0.0000% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 243879871 | 243879871 | 0 | +0.0000% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 796850489 | 796850489 | 0 | +0.0000% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 79896200 | 79896200 | 0 | +0.0000% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 183458182 | 183458182 | 0 | +0.0000% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 526529731 | 526529731 | 0 | +0.0000% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

## Self-compile

Command: `<compiler> -I current/lib current/src/compiler.talma`; output captured for the equality check and discarded during timing. One warm-up and N=9 timed runs.

| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |
|---|---:|---:|---:|---:|---:|---|---|
| self-compile | 0.212774 | 0.213270 | 0.221953 | 8.623e-06 | 1594736 | `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192` | equal (`cmp` exit 0) |

Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): 133020 KiB for `self-compile`.

Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): `malloc=2939400 free=36648 live=2902752 requested_bytes=104734696`.

| metric | value |
|---|---:|
| peak RSS (KiB) | 133020 |
| malloc count | 2939400 |
| free count | 36648 |
| live count | 2902752 |
| requested bytes | 104734696 |

## Scaling: single-file

Fixture shape: 250, 500, and 1000 chained definitions in one root file; each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| single M=250 | 250 | 0.004909 | 0.005145 | 0.005440 | 2.733e-08 | 55319 | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | base |
| single M=500 | 500 | 0.011798 | 0.012069 | 0.012476 | 5.464e-08 | 106569 | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 2.35x |
| single M=1000 | 1000 | 0.032328 | 0.033319 | 0.034176 | 3.811e-07 | 211069 | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 2.76x |

Step median ratios: single M=250->single M=500: 2.35x; single M=500->single M=1000: 2.76x.

## Scaling: modules

Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, 500, and 1000 definitions); each fixture is compiled twice with byte-identical CLIF checked before timing; one warm-up and N=9 timed compiles per fixture.

| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| modules K=10 per=25 | 10 | 25 | 250 | 0.005088 | 0.005265 | 0.005551 | 1.485e-08 | 51892 | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | base |
| modules K=20 per=25 | 20 | 25 | 500 | 0.010096 | 0.010241 | 0.011044 | 9.250e-08 | 100612 | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | 1.95x |
| modules K=40 per=25 | 40 | 25 | 1000 | 0.024944 | 0.025545 | 0.025994 | 8.100e-08 | 198105 | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | 2.49x |

Step median ratios: modules K=10 per=25->modules K=20 per=25: 1.95x; modules K=20 per=25->modules K=40 per=25: 2.49x.

## Output equality

Self-compile: emitted CLIF from the compiler built from `current/frozen.clif` equals `current/frozen.clif` byte-for-byte (`cmp` exit 0; 1594736 bytes, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`).
Controlled-input self-compile: parent compiler built from `/tmp/literal-vector-fill-i1PdKd/parent/current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib` also emits CLIF equal to `current/frozen.clif` byte-for-byte (`cmp` exit 0).
Scaling: each of the six generated fixtures was compiled twice by each compiler before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0).
The equality checks verify determinism and self-reproduction only; they do not verify runtime correctness of emitted code.

## Timed trials

Each row lists the 9 timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---|---|---:|---:|---:|---:|
| empty-process floor | control | 0.000675, 0.000625, 0.000587, 0.000596, 0.000603, 0.000595, 0.001038, 0.000832, 0.000741 | 0.000587 | 0.000625 | 0.001038 | 2.040e-08 |
| self-compile | child | 0.217588, 0.215961, 0.213034, 0.213270, 0.212774, 0.212990, 0.221953, 0.213269, 0.216906 | 0.212774 | 0.213270 | 0.221953 | 8.623e-06 |
| self-compile | parent | 0.209947, 0.214630, 0.208540, 0.212789, 0.207504, 0.208904, 0.207352, 0.210500, 0.210633 | 0.207352 | 0.209947 | 0.214630 | 5.153e-06 |
| controlled-input self-compile | child | 0.217588, 0.215961, 0.213034, 0.213270, 0.212774, 0.212990, 0.221953, 0.213269, 0.216906 | 0.212774 | 0.213270 | 0.221953 | 8.623e-06 |
| controlled-input self-compile | parent | 0.216432, 0.214781, 0.212320, 0.214718, 0.213316, 0.212075, 0.214043, 0.212013, 0.214079 | 0.212013 | 0.214043 | 0.216432 | 1.938e-06 |
| single M=250 | child | 0.005328, 0.005089, 0.005145, 0.005051, 0.005085, 0.004909, 0.005440, 0.005251, 0.005388 | 0.004909 | 0.005145 | 0.005440 | 2.733e-08 |
| single M=250 | parent | 0.005092, 0.005091, 0.005327, 0.005183, 0.004872, 0.005057, 0.005005, 0.005275, 0.005088 | 0.004872 | 0.005091 | 0.005327 | 1.681e-08 |
| single M=500 | child | 0.012476, 0.012022, 0.011798, 0.012366, 0.012296, 0.011917, 0.012475, 0.012069, 0.012040 | 0.011798 | 0.012069 | 0.012476 | 5.464e-08 |
| single M=500 | parent | 0.012579, 0.012872, 0.012651, 0.012087, 0.012456, 0.012225, 0.012103, 0.012671, 0.012779 | 0.012087 | 0.012579 | 0.012872 | 7.551e-08 |
| single M=1000 | child | 0.033953, 0.033319, 0.033034, 0.032748, 0.033127, 0.033987, 0.034024, 0.034176, 0.032328 | 0.032328 | 0.033319 | 0.034176 | 3.811e-07 |
| single M=1000 | parent | 0.033496, 0.033832, 0.032616, 0.032563, 0.034915, 0.034390, 0.034893, 0.034758, 0.033783 | 0.032563 | 0.033832 | 0.034915 | 7.342e-07 |
| modules K=10 per=25 | child | 0.005379, 0.005273, 0.005265, 0.005210, 0.005216, 0.005551, 0.005341, 0.005250, 0.005088 | 0.005088 | 0.005265 | 0.005551 | 1.485e-08 |
| modules K=10 per=25 | parent | 0.005017, 0.004935, 0.004916, 0.004768, 0.005091, 0.004902, 0.004998, 0.005016, 0.005044 | 0.004768 | 0.004998 | 0.005091 | 8.288e-09 |
| modules K=20 per=25 | child | 0.010434, 0.010220, 0.010180, 0.010125, 0.010666, 0.010241, 0.010096, 0.010669, 0.011044 | 0.010096 | 0.010241 | 0.011044 | 9.250e-08 |
| modules K=20 per=25 | parent | 0.011151, 0.010667, 0.010883, 0.010534, 0.010643, 0.010980, 0.010740, 0.010617, 0.010359 | 0.010359 | 0.010667 | 0.011151 | 5.151e-08 |
| modules K=40 per=25 | child | 0.025545, 0.024944, 0.025397, 0.025848, 0.025559, 0.025602, 0.025317, 0.025518, 0.025994 | 0.024944 | 0.025545 | 0.025994 | 8.100e-08 |
| modules K=40 per=25 | parent | 0.025813, 0.026265, 0.025514, 0.025983, 0.026113, 0.026256, 0.027011, 0.025476, 0.025637 | 0.025476 | 0.025983 | 0.027011 | 2.053e-07 |

## Parent-versus-child delta

Parent seed `/tmp/literal-vector-fill-i1PdKd/parent/current/frozen.clif` (1569191 bytes, sha256 `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`), parent source `/tmp/literal-vector-fill-i1PdKd/parent/current/src/compiler.talma`, parent lib `/tmp/literal-vector-fill-i1PdKd/parent/current/lib`, and parent assembler `/tmp/literal-vector-fill-i1PdKd/parent/assembler/target/release/talma_assembler` were used for the parent compiler; child source `current/src/compiler.talma`, child lib `current/lib`, and child assembler `assembler/target/release/talma_assembler` were used for the child. Both were measured on the same host and session with one warm-up and N=9. Delta is child minus parent; relative is delta divided by parent times 100%. The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input self-compile and the six fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute delta, and relative percent using one normalized compiler pathname and identical input path strings, with a +0.10% per-row allowance (`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; no absolute rejection is applied for added compiler code and no normalized compile-rate gate is applied. Workload immediate-parent ordering is unchanged. No timing threshold or CI timing assertion is added. Compiler `.text` is the object `.text` section size from `size -A` and excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source file plus all `.talma` files recursively under the selected include root.

| metric | parent | child | delta (child-parent) | relative |
|---|---:|---:|---:|---:|
| self-compile median wall time (s) | 0.209947 | 0.213270 | 0.003323 | +1.58% |
| controlled-input self-compile median wall time (s) | 0.214043 | 0.213270 | -0.000773 | -0.36% |
| self-compile peak RSS (KiB) | 131020 | 133020 | 2000 | +1.53% |
| own-source compiler source bytes | 789500 | 804100 | 14600 | +1.85% |
| own-source CLIF bytes | 1569191 | 1594736 | 25545 | +1.63% |
| compiler .text bytes | 330127 | 335943 | 5816 | +1.76% |
| self-compile malloc | 2884656 | 2939400 | 54744 | +1.90% |
| self-compile free | 36377 | 36648 | 271 | +0.74% |
| self-compile live | 2848279 | 2902752 | 54473 | +1.91% |
| self-compile requested_bytes | 102426624 | 104734696 | 2308072 | +2.25% |
| single M=250 median (s) | 0.005091 | 0.005145 | 0.000054 | +1.06% |
| single M=500 median (s) | 0.012579 | 0.012069 | -0.000510 | -4.05% |
| single M=1000 median (s) | 0.033832 | 0.033319 | -0.000513 | -1.52% |
| modules K=10 per=25 median (s) | 0.004998 | 0.005265 | 0.000267 | +5.34% |
| modules K=20 per=25 median (s) | 0.010667 | 0.010241 | -0.000426 | -3.99% |
| modules K=40 per=25 median (s) | 0.025983 | 0.025545 | -0.000438 | -1.69% |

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

| workload | largest size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.096566 | 0.226774 | 0.091028 | 0.197518 | 0.43x | 1.06x | 0.49x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.009896 | 0.009580 | 0.009486 | 0.011033 | 1.03x | 1.04x | 0.90x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.072865 | 0.241103 | 0.070072 | 0.049877 | 0.30x | 1.04x | 1.46x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.089256 | 0.167457 | 0.092072 | 0.098729 | 0.53x | 0.97x | 0.90x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.194416 | 0.428728 | 0.279822 | 0.295882 | 0.45x | 0.69x | 0.66x | byte-equal (`cmp` exit 0) |

## Conditions

| item | value |
|---|---|
| host | hakim-linux |
| cpu | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| kernel | Linux 7.3.8-378.current |
| distro | Solus 4.9 Serenity |
| gcc | gcc (Solus) 15.2.1 20260604 |
| rustc | rustc 1.99.1 (58cf8f9c3 2026-10-13) |
| python | 3.14.11 |
| seed | `current/frozen.clif` (1594736 bytes, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`) |
| assembler | `assembler/target/release/talma_assembler` |
| stdlib root | `stdlib/lib` |
| stdlib tree sha256 | `6fae985c1d6f21b9d8ed54ede00c8498d5158d33b94f171f663eb597b343cce5` |
| compiler build | `assembler/target/release/talma_assembler <seed> child.o; cc -o child_compiler child.o` |
| timed trials | N=9, after one warm-up; every trial and min/median/max/population variance are reported |
| warm-up | 1 |
| C flags | `-O0`, `-O2` |
| Rust flags | `-O` |
| benchmark run cap | 32 GB vmem (`RLIMIT_AS`, 32000000000 bytes) |
| compile cap | 4 GB vmem (`RLIMIT_AS`, 4000000000 bytes) |
| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling; one warm-up and N=9 timed runs |
| quiet check | machine quiet at start (no process above 5% CPU) |
| instrument floor | 0.000844 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/talma-dir-raw-parent/parent/current/frozen.clif` (1594736 bytes, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`) |
| parent assembler | `assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/talma-dir-raw-parent/parent/stdlib/lib` |
| parent stdlib tree sha256 | `6c285ab9913b2370c0585e2ae489ffa35025b9b39573d7b74c08fff03f490254` |
| parent workload root | `/tmp/talma-dir-raw-parent/parent/benchmarks/workloads` |

Workload sizes:

| workload | sizes | unit |
|---|---|---|
| literal_search | 16000000, 64000000, 256000000 | buffer bytes |
| dir_walk | 1024, 4096, 16384 | generated files |
| json_filter | 100000, 400000, 1600000 | JSON records |
| expr_interp | 500000, 2000000, 8000000 | 8-instruction groups |
| sort_map | 200000, 800000, 3200000 | i64 elements |

Source paths:

| workload | Talma | C | Rust |
|---|---|---|---|
| literal_search | `benchmarks/workloads/literal_search/literal_search.talma` | `benchmarks/workloads/literal_search/literal_search.c` | `benchmarks/workloads/literal_search/literal_search.rs` |
| dir_walk | `benchmarks/workloads/dir_walk/dir_walk.talma` | `benchmarks/workloads/dir_walk/dir_walk.c` | `benchmarks/workloads/dir_walk/dir_walk.rs` |
| json_filter | `benchmarks/workloads/json_filter/json_filter.talma` | `benchmarks/workloads/json_filter/json_filter.c` | `benchmarks/workloads/json_filter/json_filter.rs` |
| expr_interp | `benchmarks/workloads/expr_interp/expr_interp.talma` | `benchmarks/workloads/expr_interp/expr_interp.c` | `benchmarks/workloads/expr_interp/expr_interp.rs` |
| sort_map | `benchmarks/workloads/sort_map/sort_map.talma` | `benchmarks/workloads/sort_map/sort_map.c` | `benchmarks/workloads/sort_map/sort_map.rs` |

## Source identity

| workload | side | source | sha256 |
|---|---|---|---|
| literal_search | parent | `/tmp/talma-dir-raw-parent/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/talma-dir-raw-parent/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `17cef1e03c41c9f91674e5adda140e0054504b9add2567052a3e38f08f6867b2` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `17cef1e03c41c9f91674e5adda140e0054504b9add2567052a3e38f08f6867b2` |
| json_filter | parent | `/tmp/talma-dir-raw-parent/parent/benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| expr_interp | parent | `/tmp/talma-dir-raw-parent/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/talma-dir-raw-parent/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006345 | 0.006866 | 0.007037 | 5.634e-08 | 0.015032 | 0.015312 | 0.015866 | 8.553e-08 | 0.006460 | 0.006633 | 0.008068 | 2.247e-07 | 0.013209 | 0.013507 | 0.013926 | 3.559e-08 | 0.45x | 1.04x | 0.51x |
| 64000000 | 0.023899 | 0.024685 | 0.026670 | 7.121e-07 | 0.055690 | 0.056877 | 0.059553 | 1.906e-06 | 0.022605 | 0.023912 | 0.024844 | 4.772e-07 | 0.049050 | 0.050087 | 0.051330 | 4.469e-07 | 0.43x | 1.03x | 0.49x |
| 256000000 | 0.095239 | 0.096566 | 0.098214 | 1.233e-06 | 0.220331 | 0.226774 | 0.230296 | 1.514e-05 | 0.089991 | 0.091028 | 0.101351 | 1.196e-05 | 0.196047 | 0.197518 | 0.199906 | 1.318e-06 | 0.43x | 1.06x | 0.49x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001533 | 0.001549 | 0.001802 | 6.489e-09 | 0.001462 | 0.001508 | 0.001664 | 4.385e-09 | 0.001488 | 0.001502 | 0.001707 | 4.238e-09 | 0.001680 | 0.001717 | 0.001893 | 4.521e-09 | 1.03x | 1.03x | 0.90x |
| 4096 | 0.003142 | 0.003162 | 0.003941 | 6.498e-08 | 0.003116 | 0.003155 | 0.003247 | 1.431e-09 | 0.003081 | 0.003125 | 0.003295 | 3.877e-09 | 0.003553 | 0.003614 | 0.003781 | 6.122e-09 | 1.00x | 1.01x | 0.87x |
| 16384 | 0.009708 | 0.009896 | 0.014041 | 1.689e-06 | 0.009476 | 0.009580 | 0.009791 | 1.357e-08 | 0.009406 | 0.009486 | 0.010392 | 8.224e-08 | 0.010962 | 0.011033 | 0.011638 | 4.369e-08 | 1.03x | 1.04x | 0.90x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.005144 | 0.005306 | 0.005509 | 1.354e-08 | 0.015566 | 0.015748 | 0.015858 | 9.875e-09 | 0.004962 | 0.004994 | 0.005399 | 2.605e-08 | 0.003789 | 0.003832 | 0.004091 | 8.165e-09 | 0.34x | 1.06x | 1.38x |
| 400000 | 0.018222 | 0.018641 | 0.019986 | 2.332e-07 | 0.059936 | 0.060543 | 0.061205 | 1.701e-07 | 0.017543 | 0.017909 | 0.018617 | 1.453e-07 | 0.012634 | 0.013102 | 0.013542 | 7.875e-08 | 0.31x | 1.04x | 1.42x |
| 1600000 | 0.072085 | 0.072865 | 0.074758 | 8.202e-07 | 0.240089 | 0.241103 | 0.242675 | 4.936e-07 | 0.069417 | 0.070072 | 0.071940 | 4.876e-07 | 0.049383 | 0.049877 | 0.050711 | 1.867e-07 | 0.30x | 1.04x | 1.46x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005671 | 0.006086 | 0.006710 | 1.066e-07 | 0.010819 | 0.011326 | 0.011644 | 1.066e-07 | 0.005731 | 0.005980 | 0.006837 | 1.271e-07 | 0.006381 | 0.006683 | 0.007299 | 9.670e-08 | 0.54x | 1.02x | 0.91x |
| 2000000 | 0.020727 | 0.021570 | 0.023308 | 5.991e-07 | 0.041496 | 0.042016 | 0.042102 | 3.504e-08 | 0.021817 | 0.022456 | 0.022936 | 1.236e-07 | 0.024252 | 0.024823 | 0.025699 | 2.045e-07 | 0.51x | 0.96x | 0.87x |
| 8000000 | 0.085852 | 0.089256 | 0.092996 | 6.022e-06 | 0.166178 | 0.167457 | 0.173023 | 4.389e-06 | 0.090215 | 0.092072 | 0.096929 | 4.611e-06 | 0.097307 | 0.098729 | 0.101945 | 2.137e-06 | 0.53x | 0.97x | 0.90x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008105 | 0.008506 | 0.009199 | 1.384e-07 | 0.019682 | 0.020783 | 0.021423 | 3.116e-07 | 0.013275 | 0.013747 | 0.013997 | 4.507e-08 | 0.013039 | 0.013473 | 0.013747 | 4.462e-08 | 0.41x | 0.62x | 0.63x |
| 800000 | 0.035289 | 0.038778 | 0.041765 | 4.901e-06 | 0.085730 | 0.086224 | 0.090285 | 3.079e-06 | 0.055704 | 0.056268 | 0.059039 | 1.015e-06 | 0.055286 | 0.055897 | 0.058260 | 1.030e-06 | 0.45x | 0.69x | 0.69x |
| 3200000 | 0.176698 | 0.194416 | 0.196972 | 6.347e-05 | 0.397029 | 0.428728 | 0.504514 | 1.775e-03 | 0.251713 | 0.279822 | 0.320411 | 5.621e-04 | 0.265496 | 0.295882 | 0.317147 | 2.002e-04 | 0.45x | 0.69x | 0.66x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000952, 0.000854, 0.000890, 0.000869, 0.000872, 0.000848, 0.000844, 0.000845, 0.000844 | 0.000844 | 0.000854 | 0.000952 | 1.092e-09 |
| literal_search | 16000000 | talma | 0.006723, 0.006345, 0.006913, 0.006454, 0.007037, 0.006762, 0.007017, 0.007030, 0.006866 | 0.006345 | 0.006866 | 0.007037 | 5.634e-08 |
| literal_search | 16000000 | talma-parent | 0.006881, 0.007176, 0.007345, 0.007303, 0.006885, 0.006733, 0.007104, 0.007130, 0.006889 | 0.006733 | 0.007104 | 0.007345 | 3.982e-08 |
| literal_search | 16000000 | c0 | 0.015750, 0.015612, 0.015588, 0.015088, 0.015866, 0.015270, 0.015032, 0.015096, 0.015312 | 0.015032 | 0.015312 | 0.015866 | 8.553e-08 |
| literal_search | 16000000 | c2 | 0.008068, 0.006460, 0.006632, 0.006839, 0.006460, 0.006633, 0.006670, 0.006678, 0.006479 | 0.006460 | 0.006633 | 0.008068 | 2.247e-07 |
| literal_search | 16000000 | rust | 0.013678, 0.013526, 0.013502, 0.013926, 0.013506, 0.013729, 0.013209, 0.013458, 0.013507 | 0.013209 | 0.013507 | 0.013926 | 3.559e-08 |
| literal_search | 64000000 | talma | 0.024685, 0.024971, 0.026670, 0.025315, 0.023905, 0.024361, 0.025626, 0.023899, 0.024399 | 0.023899 | 0.024685 | 0.026670 | 7.121e-07 |
| literal_search | 64000000 | talma-parent | 0.023839, 0.024711, 0.023566, 0.024200, 0.024740, 0.023829, 0.024097, 0.024546, 0.025347 | 0.023566 | 0.024200 | 0.025347 | 2.822e-07 |
| literal_search | 64000000 | c0 | 0.058107, 0.056220, 0.059517, 0.059553, 0.056630, 0.058603, 0.055690, 0.056392, 0.056877 | 0.055690 | 0.056877 | 0.059553 | 1.906e-06 |
| literal_search | 64000000 | c2 | 0.022605, 0.024721, 0.023246, 0.023841, 0.023912, 0.024266, 0.023969, 0.024844, 0.023185 | 0.022605 | 0.023912 | 0.024844 | 4.772e-07 |
| literal_search | 64000000 | rust | 0.049050, 0.050643, 0.049346, 0.050802, 0.051330, 0.050486, 0.050086, 0.050087, 0.050034 | 0.049050 | 0.050087 | 0.051330 | 4.469e-07 |
| literal_search | 256000000 | talma | 0.098130, 0.096999, 0.096566, 0.095239, 0.096479, 0.097836, 0.095309, 0.095584, 0.098214 | 0.095239 | 0.096566 | 0.098214 | 1.233e-06 |
| literal_search | 256000000 | talma-parent | 0.094539, 0.096235, 0.099664, 0.095923, 0.093774, 0.101831, 0.097327, 0.094972, 0.095913 | 0.093774 | 0.095923 | 0.101831 | 5.907e-06 |
| literal_search | 256000000 | c0 | 0.229192, 0.229536, 0.221024, 0.230296, 0.229050, 0.220331, 0.222386, 0.221931, 0.226774 | 0.220331 | 0.226774 | 0.230296 | 1.514e-05 |
| literal_search | 256000000 | c2 | 0.101351, 0.090207, 0.090223, 0.089991, 0.090276, 0.091028, 0.091526, 0.091041, 0.094267 | 0.089991 | 0.091028 | 0.101351 | 1.196e-05 |
| literal_search | 256000000 | rust | 0.197952, 0.199213, 0.197518, 0.197333, 0.198037, 0.199906, 0.196423, 0.196047, 0.197494 | 0.196047 | 0.197518 | 0.199906 | 1.318e-06 |
| dir_walk | 1024 | talma | 0.001618, 0.001802, 0.001584, 0.001579, 0.001540, 0.001549, 0.001545, 0.001533, 0.001534 | 0.001533 | 0.001549 | 0.001802 | 6.489e-09 |
| dir_walk | 1024 | talma-parent | 0.001546, 0.001515, 0.001520, 0.001526, 0.001527, 0.001616, 0.001934, 0.001606, 0.001533 | 0.001515 | 0.001533 | 0.001934 | 1.589e-08 |
| dir_walk | 1024 | c0 | 0.001531, 0.001508, 0.001504, 0.001513, 0.001499, 0.001506, 0.001650, 0.001462, 0.001664 | 0.001462 | 0.001508 | 0.001664 | 4.385e-09 |
| dir_walk | 1024 | c2 | 0.001535, 0.001502, 0.001500, 0.001492, 0.001488, 0.001500, 0.001707, 0.001562, 0.001552 | 0.001488 | 0.001502 | 0.001707 | 4.238e-09 |
| dir_walk | 1024 | rust | 0.001893, 0.001716, 0.001686, 0.001819, 0.001746, 0.001734, 0.001717, 0.001682, 0.001680 | 0.001680 | 0.001717 | 0.001893 | 4.521e-09 |
| dir_walk | 4096 | talma | 0.003941, 0.003526, 0.003232, 0.003153, 0.003158, 0.003204, 0.003162, 0.003147, 0.003142 | 0.003142 | 0.003162 | 0.003941 | 6.498e-08 |
| dir_walk | 4096 | talma-parent | 0.003481, 0.003564, 0.003065, 0.003198, 0.003194, 0.003174, 0.003365, 0.003192, 0.003143 | 0.003065 | 0.003194 | 0.003564 | 2.490e-08 |
| dir_walk | 4096 | c0 | 0.003129, 0.003116, 0.003173, 0.003137, 0.003166, 0.003247, 0.003155, 0.003117, 0.003157 | 0.003116 | 0.003155 | 0.003247 | 1.431e-09 |
| dir_walk | 4096 | c2 | 0.003152, 0.003146, 0.003154, 0.003295, 0.003125, 0.003098, 0.003086, 0.003093, 0.003081 | 0.003081 | 0.003125 | 0.003295 | 3.877e-09 |
| dir_walk | 4096 | rust | 0.003614, 0.003619, 0.003574, 0.003553, 0.003781, 0.003630, 0.003584, 0.003564, 0.003758 | 0.003553 | 0.003614 | 0.003781 | 6.122e-09 |
| dir_walk | 16384 | talma | 0.014041, 0.010502, 0.010076, 0.010117, 0.009896, 0.009846, 0.009750, 0.009857, 0.009708 | 0.009708 | 0.009896 | 0.014041 | 1.689e-06 |
| dir_walk | 16384 | talma-parent | 0.009908, 0.009721, 0.009749, 0.010965, 0.009756, 0.009747, 0.009987, 0.009824, 0.009683 | 0.009683 | 0.009756 | 0.010965 | 1.430e-07 |
| dir_walk | 16384 | c0 | 0.009791, 0.009781, 0.009502, 0.009528, 0.009718, 0.009613, 0.009504, 0.009476, 0.009580 | 0.009476 | 0.009580 | 0.009791 | 1.357e-08 |
| dir_walk | 16384 | c2 | 0.009446, 0.009455, 0.009486, 0.009618, 0.010392, 0.009406, 0.009476, 0.009567, 0.009639 | 0.009406 | 0.009486 | 0.010392 | 8.224e-08 |
| dir_walk | 16384 | rust | 0.011180, 0.011033, 0.011300, 0.011638, 0.010997, 0.010962, 0.010997, 0.010983, 0.011033 | 0.010962 | 0.011033 | 0.011638 | 4.369e-08 |
| json_filter | 100000 | talma | 0.005234, 0.005296, 0.005450, 0.005509, 0.005306, 0.005154, 0.005144, 0.005378, 0.005322 | 0.005144 | 0.005306 | 0.005509 | 1.354e-08 |
| json_filter | 100000 | talma-parent | 0.005165, 0.005571, 0.005369, 0.005344, 0.005258, 0.005290, 0.005367, 0.005265, 0.005323 | 0.005165 | 0.005323 | 0.005571 | 1.105e-08 |
| json_filter | 100000 | c0 | 0.015623, 0.015788, 0.015566, 0.015840, 0.015740, 0.015801, 0.015615, 0.015858, 0.015748 | 0.015566 | 0.015748 | 0.015858 | 9.875e-09 |
| json_filter | 100000 | c2 | 0.005004, 0.004994, 0.004979, 0.004992, 0.005399, 0.005298, 0.005262, 0.004962, 0.004982 | 0.004962 | 0.004994 | 0.005399 | 2.605e-08 |
| json_filter | 100000 | rust | 0.003820, 0.003806, 0.003789, 0.003891, 0.003947, 0.004091, 0.003833, 0.003832, 0.003822 | 0.003789 | 0.003832 | 0.004091 | 8.165e-09 |
| json_filter | 400000 | talma | 0.018769, 0.019986, 0.018637, 0.018641, 0.018870, 0.018222, 0.018566, 0.018806, 0.018285 | 0.018222 | 0.018641 | 0.019986 | 2.332e-07 |
| json_filter | 400000 | talma-parent | 0.018272, 0.021356, 0.019305, 0.018696, 0.019269, 0.019056, 0.019362, 0.018950, 0.018714 | 0.018272 | 0.019056 | 0.021356 | 6.802e-07 |
| json_filter | 400000 | c0 | 0.061205, 0.059936, 0.060710, 0.060623, 0.060033, 0.060543, 0.060369, 0.060495, 0.061177 | 0.059936 | 0.060543 | 0.061205 | 1.701e-07 |
| json_filter | 400000 | c2 | 0.017543, 0.018410, 0.018576, 0.018617, 0.017794, 0.017909, 0.017994, 0.017665, 0.017749 | 0.017543 | 0.017909 | 0.018617 | 1.453e-07 |
| json_filter | 400000 | rust | 0.013542, 0.013013, 0.013300, 0.013050, 0.012702, 0.013102, 0.012634, 0.013368, 0.013227 | 0.012634 | 0.013102 | 0.013542 | 7.875e-08 |
| json_filter | 1600000 | talma | 0.072865, 0.072735, 0.074521, 0.074758, 0.073952, 0.072085, 0.072735, 0.072551, 0.074010 | 0.072085 | 0.072865 | 0.074758 | 8.202e-07 |
| json_filter | 1600000 | talma-parent | 0.072681, 0.074273, 0.074231, 0.072750, 0.072834, 0.072923, 0.072877, 0.071917, 0.073686 | 0.071917 | 0.072877 | 0.074273 | 5.377e-07 |
| json_filter | 1600000 | c0 | 0.241243, 0.241103, 0.241115, 0.241040, 0.242675, 0.241221, 0.240156, 0.240089, 0.240961 | 0.240089 | 0.241103 | 0.242675 | 4.936e-07 |
| json_filter | 1600000 | c2 | 0.070570, 0.071940, 0.070414, 0.069417, 0.070345, 0.069637, 0.070072, 0.069763, 0.070014 | 0.069417 | 0.070072 | 0.071940 | 4.876e-07 |
| json_filter | 1600000 | rust | 0.050279, 0.049383, 0.050388, 0.049480, 0.049851, 0.050711, 0.049877, 0.049618, 0.050336 | 0.049383 | 0.049877 | 0.050711 | 1.867e-07 |
| expr_interp | 500000 | talma | 0.006363, 0.005936, 0.005766, 0.006710, 0.006384, 0.006098, 0.005758, 0.005671, 0.006086 | 0.005671 | 0.006086 | 0.006710 | 1.066e-07 |
| expr_interp | 500000 | talma-parent | 0.006174, 0.006126, 0.005812, 0.005657, 0.005679, 0.005685, 0.005887, 0.005769, 0.005939 | 0.005657 | 0.005812 | 0.006174 | 3.239e-08 |
| expr_interp | 500000 | c0 | 0.011326, 0.010951, 0.011472, 0.011631, 0.010864, 0.011644, 0.011428, 0.010855, 0.010819 | 0.010819 | 0.011326 | 0.011644 | 1.066e-07 |
| expr_interp | 500000 | c2 | 0.005980, 0.005764, 0.005753, 0.006089, 0.006837, 0.006420, 0.006141, 0.005732, 0.005731 | 0.005731 | 0.005980 | 0.006837 | 1.271e-07 |
| expr_interp | 500000 | rust | 0.006816, 0.006432, 0.007299, 0.006434, 0.006904, 0.007176, 0.006683, 0.006381, 0.006617 | 0.006381 | 0.006683 | 0.007299 | 9.670e-08 |
| expr_interp | 2000000 | talma | 0.021570, 0.021363, 0.021757, 0.023308, 0.021134, 0.022649, 0.021518, 0.020727, 0.022499 | 0.020727 | 0.021570 | 0.023308 | 5.991e-07 |
| expr_interp | 2000000 | talma-parent | 0.022159, 0.021993, 0.020799, 0.022504, 0.022814, 0.021219, 0.021032, 0.023024, 0.022601 | 0.020799 | 0.022159 | 0.023024 | 5.932e-07 |
| expr_interp | 2000000 | c0 | 0.041496, 0.041725, 0.042053, 0.042102, 0.042034, 0.042016, 0.041941, 0.041867, 0.042066 | 0.041496 | 0.042016 | 0.042102 | 3.504e-08 |
| expr_interp | 2000000 | c2 | 0.022456, 0.022739, 0.021817, 0.022042, 0.022936, 0.022330, 0.022138, 0.022667, 0.022718 | 0.021817 | 0.022456 | 0.022936 | 1.236e-07 |
| expr_interp | 2000000 | rust | 0.025529, 0.024823, 0.024846, 0.024420, 0.024589, 0.025012, 0.024252, 0.025699, 0.024689 | 0.024252 | 0.024823 | 0.025699 | 2.045e-07 |
| expr_interp | 8000000 | talma | 0.086552, 0.089256, 0.086351, 0.085852, 0.089150, 0.091413, 0.091682, 0.092996, 0.090799 | 0.085852 | 0.089256 | 0.092996 | 6.022e-06 |
| expr_interp | 8000000 | talma-parent | 0.088126, 0.089541, 0.089862, 0.088383, 0.091395, 0.089968, 0.087715, 0.085977, 0.088009 | 0.085977 | 0.088383 | 0.091395 | 2.241e-06 |
| expr_interp | 8000000 | c0 | 0.168064, 0.166178, 0.167284, 0.166247, 0.170266, 0.169672, 0.167302, 0.167457, 0.173023 | 0.166178 | 0.167457 | 0.173023 | 4.389e-06 |
| expr_interp | 8000000 | c2 | 0.094940, 0.092072, 0.090215, 0.092757, 0.094819, 0.091333, 0.096929, 0.090581, 0.091573 | 0.090215 | 0.092072 | 0.096929 | 4.611e-06 |
| expr_interp | 8000000 | rust | 0.098466, 0.100691, 0.098635, 0.101306, 0.101945, 0.098362, 0.098729, 0.097307, 0.099105 | 0.097307 | 0.098729 | 0.101945 | 2.137e-06 |
| sort_map | 200000 | talma | 0.008555, 0.008135, 0.008499, 0.008506, 0.008105, 0.008127, 0.009199, 0.009005, 0.008803 | 0.008105 | 0.008506 | 0.009199 | 1.384e-07 |
| sort_map | 200000 | talma-parent | 0.008271, 0.008492, 0.008721, 0.008125, 0.009237, 0.008863, 0.008257, 0.008026, 0.008048 | 0.008026 | 0.008271 | 0.009237 | 1.535e-07 |
| sort_map | 200000 | c0 | 0.021423, 0.020961, 0.020783, 0.020264, 0.019682, 0.020942, 0.019859, 0.020839, 0.020028 | 0.019682 | 0.020783 | 0.021423 | 3.116e-07 |
| sort_map | 200000 | c2 | 0.013505, 0.013582, 0.013275, 0.013773, 0.013997, 0.013747, 0.013915, 0.013521, 0.013766 | 0.013275 | 0.013747 | 0.013997 | 4.507e-08 |
| sort_map | 200000 | rust | 0.013339, 0.013473, 0.013504, 0.013039, 0.013446, 0.013168, 0.013747, 0.013651, 0.013553 | 0.013039 | 0.013473 | 0.013747 | 4.462e-08 |
| sort_map | 800000 | talma | 0.038778, 0.041753, 0.039499, 0.041765, 0.035631, 0.035289, 0.037160, 0.038875, 0.037344 | 0.035289 | 0.038778 | 0.041765 | 4.901e-06 |
| sort_map | 800000 | talma-parent | 0.035731, 0.039212, 0.035680, 0.035415, 0.034902, 0.034947, 0.039173, 0.040081, 0.039153 | 0.034902 | 0.035731 | 0.040081 | 4.226e-06 |
| sort_map | 800000 | c0 | 0.089624, 0.086406, 0.090285, 0.089210, 0.086019, 0.086103, 0.085796, 0.086224, 0.085730 | 0.085730 | 0.086224 | 0.090285 | 3.079e-06 |
| sort_map | 800000 | c2 | 0.059039, 0.055704, 0.056268, 0.056055, 0.055984, 0.055837, 0.057565, 0.056380, 0.056795 | 0.055704 | 0.056268 | 0.059039 | 1.015e-06 |
| sort_map | 800000 | rust | 0.055897, 0.055286, 0.055724, 0.057482, 0.056076, 0.055464, 0.055444, 0.057319, 0.058260 | 0.055286 | 0.055897 | 0.058260 | 1.030e-06 |
| sort_map | 3200000 | talma | 0.176698, 0.195386, 0.195574, 0.194416, 0.178000, 0.180338, 0.194470, 0.196972, 0.184600 | 0.176698 | 0.194416 | 0.196972 | 6.347e-05 |
| sort_map | 3200000 | talma-parent | 0.176638, 0.354022, 0.315925, 0.263019, 0.394149, 0.272960, 0.197592, 0.356829, 0.196786 | 0.176638 | 0.272960 | 0.394149 | 5.604e-03 |
| sort_map | 3200000 | c0 | 0.403489, 0.425300, 0.495791, 0.494611, 0.504514, 0.428728, 0.410142, 0.486064, 0.397029 | 0.397029 | 0.428728 | 0.504514 | 1.775e-03 |
| sort_map | 3200000 | c2 | 0.251713, 0.255538, 0.320411, 0.276459, 0.279822, 0.311403, 0.289365, 0.264389, 0.309344 | 0.251713 | 0.279822 | 0.320411 | 5.621e-04 |
| sort_map | 3200000 | rust | 0.296491, 0.265496, 0.317147, 0.278104, 0.295882, 0.279600, 0.286603, 0.296227, 0.299499 | 0.265496 | 0.295882 | 0.317147 | 2.002e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.007104 | 0.006866 | -0.000238 | -3.35% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024200 | 0.024685 | 0.000485 | +2.00% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.095923 | 0.096566 | 0.000643 | +0.67% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001533 | 0.001549 | 0.000016 | +1.04% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003194 | 0.003162 | -0.000032 | -1.00% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009756 | 0.009896 | 0.000140 | +1.44% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.005323 | 0.005306 | -0.000017 | -0.32% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.019056 | 0.018641 | -0.000415 | -2.18% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.072877 | 0.072865 | -0.000012 | -0.02% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005812 | 0.006086 | 0.000274 | +4.71% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022159 | 0.021570 | -0.000589 | -2.66% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.088383 | 0.089256 | 0.000873 | +0.99% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008271 | 0.008506 | 0.000235 | +2.84% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.035731 | 0.038778 | 0.003047 | +8.53% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.272960 | 0.194416 | -0.078544 | -28.77% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

All five workload sources are byte-identical between parent and child, and parent and child binaries/CLIF are byte-identical for all five workloads. All parent/child wall deltas, including the `sort_map` 3200000 `-28.77%` outlier (`0.272960` vs `0.194416`, with its high parent variance), are host/session wall dispersion with no performance claim and no improvement claim. The only changed runtime source is `stdlib/lib/std/dirraw.talma`; T-W2 remains `semi-met`.

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.60x; 64000000->256000000: 3.91x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.04x; 4096->16384: 3.13x. Linear in visited directory entries and files: one opendir/readdir/stat pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.51x; 400000->1600000: 3.91x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.54x; 2000000->8000000: 4.14x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.56x; 800000->3200000: 5.01x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251504 | 251444 | 251752 | 252060 | 252368 |
| dir_walk | 16384 | 18772 | 18772 | 18772 | 18772 | 18776 |
| json_filter | 1600000 | 107300 | 107300 | 107860 | 107552 | 108140 |
| expr_interp | 8000000 | 501508 | 501508 | 501764 | 501764 | 502352 |
| sort_map | 3200000 | 26328 | 26432 | 26764 | 26764 | 26960 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust was captured into files and compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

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

No phase-2 tool (`tadu`, `tafind`, `tajq`, `tagrep`) is implemented. These are pre-tool candidate benchmark workloads under the named-tool-need rule, not phase-2 comparison results and not claims of completed tools.

The corpus, protocol, runner, and five workload source directories are the current benchmark record inputs. No finding closure is asserted by this runner.

## Instrument limits

- Timing includes process start and cannot separate generation, parsing, scanning, or transformation phases, nor user from system time.
- The empty-process floor is an empty C process under the same timing instrument; smallest rows can be floor-influenced.
- Peak RSS includes loader/runtime and has no phase attribution.
- `dir_walk` is filesystem and page-cache sensitive. Timed runs are warm after the warm-up, and include opendir/readdir/stat calls. The current `benchmarks/workloads/dir_walk/dir_walk.talma` source uses `statPathInto` with a 32-byte caller buffer; the historical `F008`/`F029` observation recorded one 48-byte `Stat` cell per `statPath` call, and this workload does not close `F008` or `F029`.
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

| target | outcome | workload and largest size | Talma median (s) | T/C-O2 | T/Rust |
|---|---|---|---:|---:|---:|
| T-W1 | semi-met | literal_search, 256000000 buffer bytes | 0.097076 | 1.07x | 0.49x |
| T-W2 | semi-met | dir_walk, 16384 generated files | 0.010000 | 1.05x | 0.89x |
| T-W3 | not met | json_filter, 1600000 JSON records | 0.072858 | 1.03x | 1.46x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.088061 | 0.97x | 0.89x |
| T-W5 | beat both | sort_map, 3200000 i64 elements | 0.230984 | 0.86x | 0.84x |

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
