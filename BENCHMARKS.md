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
| literal_search | 256000000 (buffer bytes) | 0.095351 | 0.222826 | 0.091769 | 0.198958 | 0.43x | 1.04x | 0.48x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010291 | 0.009796 | 0.009818 | 0.011117 | 1.05x | 1.05x | 0.93x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.073763 | 0.240535 | 0.069955 | 0.050058 | 0.31x | 1.05x | 1.47x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.087548 | 0.166506 | 0.091001 | 0.098022 | 0.53x | 0.96x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.193711 | 0.404235 | 0.259316 | 0.258596 | 0.48x | 0.75x | 0.75x | byte-equal (`cmp` exit 0) |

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
| stdlib tree sha256 | `d864236254b1297929cea2fbedfe775bdf1b5c87f2f422182234b877d9b94184` |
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
| instrument floor | 0.000899 s (empty C process, best of 9) |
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
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `8503cd7b7be059e4b9013184dfcbee0e38e8c1b20f48c0c1965354865b9906db` |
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
| 16000000 | 0.006627 | 0.006830 | 0.007962 | 1.704e-07 | 0.014904 | 0.015274 | 0.015545 | 4.429e-08 | 0.006438 | 0.006617 | 0.006941 | 3.160e-08 | 0.013121 | 0.013661 | 0.014090 | 1.010e-07 | 0.45x | 1.03x | 0.50x |
| 64000000 | 0.023154 | 0.024338 | 0.025658 | 6.215e-07 | 0.056025 | 0.056712 | 0.059385 | 1.620e-06 | 0.022631 | 0.023430 | 0.024271 | 2.067e-07 | 0.049681 | 0.050155 | 0.051052 | 1.897e-07 | 0.43x | 1.04x | 0.49x |
| 256000000 | 0.093218 | 0.095351 | 0.098965 | 3.169e-06 | 0.220220 | 0.222826 | 0.228661 | 6.166e-06 | 0.090618 | 0.091769 | 0.092814 | 6.002e-07 | 0.197311 | 0.198958 | 0.201797 | 1.349e-06 | 0.43x | 1.04x | 0.48x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001548 | 0.001568 | 0.002016 | 2.085e-08 | 0.001513 | 0.001532 | 0.001653 | 1.669e-09 | 0.001510 | 0.001519 | 0.001700 | 3.542e-09 | 0.001593 | 0.001715 | 0.001855 | 5.797e-09 | 1.02x | 1.03x | 0.91x |
| 4096 | 0.003015 | 0.003134 | 0.003676 | 4.417e-08 | 0.003097 | 0.003112 | 0.003420 | 9.340e-09 | 0.003034 | 0.003129 | 0.003201 | 2.690e-09 | 0.003478 | 0.003579 | 0.003792 | 8.257e-09 | 1.01x | 1.00x | 0.88x |
| 16384 | 0.009678 | 0.010291 | 0.012876 | 1.514e-06 | 0.009395 | 0.009796 | 0.010022 | 3.259e-08 | 0.009612 | 0.009818 | 0.011359 | 2.650e-07 | 0.011010 | 0.011117 | 0.013289 | 4.702e-07 | 1.05x | 1.05x | 0.93x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.005243 | 0.005419 | 0.005605 | 1.125e-08 | 0.015635 | 0.015800 | 0.016185 | 3.664e-08 | 0.004974 | 0.005070 | 0.005359 | 1.808e-08 | 0.003803 | 0.003813 | 0.003829 | 7.188e-11 | 0.34x | 1.07x | 1.42x |
| 400000 | 0.018378 | 0.018759 | 0.019260 | 8.158e-08 | 0.059639 | 0.060539 | 0.062105 | 5.907e-07 | 0.017789 | 0.018179 | 0.018702 | 8.045e-08 | 0.012764 | 0.012983 | 0.013189 | 1.282e-08 | 0.31x | 1.03x | 1.44x |
| 1600000 | 0.072418 | 0.073763 | 0.074972 | 4.055e-07 | 0.238669 | 0.240535 | 0.246267 | 4.642e-06 | 0.069018 | 0.069955 | 0.071983 | 8.180e-07 | 0.049543 | 0.050058 | 0.052679 | 8.347e-07 | 0.31x | 1.05x | 1.47x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005758 | 0.005967 | 0.007054 | 1.639e-07 | 0.010715 | 0.011284 | 0.011430 | 6.448e-08 | 0.005806 | 0.006168 | 0.006834 | 1.219e-07 | 0.006427 | 0.006553 | 0.007243 | 8.433e-08 | 0.53x | 0.97x | 0.91x |
| 2000000 | 0.020957 | 0.022371 | 0.024452 | 1.050e-06 | 0.040725 | 0.042251 | 0.043430 | 4.231e-07 | 0.022150 | 0.023085 | 0.025627 | 9.447e-07 | 0.024213 | 0.024904 | 0.025480 | 1.412e-07 | 0.53x | 0.97x | 0.90x |
| 8000000 | 0.086038 | 0.087548 | 0.089051 | 6.132e-07 | 0.165361 | 0.166506 | 0.166947 | 3.498e-07 | 0.088402 | 0.091001 | 0.092135 | 1.230e-06 | 0.096735 | 0.098022 | 0.099454 | 6.741e-07 | 0.53x | 0.96x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.007956 | 0.008231 | 0.009285 | 1.512e-07 | 0.019949 | 0.020514 | 0.020987 | 1.091e-07 | 0.013084 | 0.013553 | 0.013789 | 4.056e-08 | 0.013091 | 0.013394 | 0.013847 | 7.245e-08 | 0.40x | 0.61x | 0.61x |
| 800000 | 0.035180 | 0.038596 | 0.040113 | 2.344e-06 | 0.085883 | 0.089218 | 0.089695 | 1.711e-06 | 0.054911 | 0.055669 | 0.057559 | 6.241e-07 | 0.054832 | 0.056492 | 0.057498 | 7.181e-07 | 0.43x | 0.69x | 0.68x |
| 3200000 | 0.177254 | 0.193711 | 0.226297 | 1.539e-04 | 0.395614 | 0.404235 | 0.418917 | 4.588e-05 | 0.254337 | 0.259316 | 0.277083 | 4.134e-05 | 0.252474 | 0.258596 | 0.269122 | 2.119e-05 | 0.48x | 0.75x | 0.75x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000928, 0.000912, 0.000899, 0.000909, 0.000901, 0.001082, 0.001008, 0.001032, 0.000984 | 0.000899 | 0.000928 | 0.001082 | 4.006e-09 |
| literal_search | 16000000 | talma | 0.006795, 0.006634, 0.006627, 0.006830, 0.006721, 0.007404, 0.007150, 0.006962, 0.007962 | 0.006627 | 0.006830 | 0.007962 | 1.704e-07 |
| literal_search | 16000000 | talma-parent | 0.006521, 0.006854, 0.006776, 0.006725, 0.007415, 0.007984, 0.006936, 0.006671, 0.006944 | 0.006521 | 0.006854 | 0.007984 | 1.810e-07 |
| literal_search | 16000000 | c0 | 0.015545, 0.014904, 0.014979, 0.015054, 0.015387, 0.015285, 0.014981, 0.015274, 0.015362 | 0.014904 | 0.015274 | 0.015545 | 4.429e-08 |
| literal_search | 16000000 | c2 | 0.006941, 0.006734, 0.006847, 0.006617, 0.006498, 0.006438, 0.006442, 0.006442, 0.006698 | 0.006438 | 0.006617 | 0.006941 | 3.160e-08 |
| literal_search | 16000000 | rust | 0.013661, 0.013804, 0.013724, 0.014090, 0.014087, 0.013446, 0.013294, 0.013121, 0.013423 | 0.013121 | 0.013661 | 0.014090 | 1.010e-07 |
| literal_search | 64000000 | talma | 0.023154, 0.025027, 0.024445, 0.024265, 0.024338, 0.025658, 0.025610, 0.023674, 0.024087 | 0.023154 | 0.024338 | 0.025658 | 6.215e-07 |
| literal_search | 64000000 | talma-parent | 0.024669, 0.024556, 0.023930, 0.025194, 0.024222, 0.025081, 0.025409, 0.024484, 0.023855 | 0.023855 | 0.024556 | 0.025409 | 2.673e-07 |
| literal_search | 64000000 | c0 | 0.056025, 0.059200, 0.059385, 0.056123, 0.056286, 0.058543, 0.056466, 0.057244, 0.056712 | 0.056025 | 0.056712 | 0.059385 | 1.620e-06 |
| literal_search | 64000000 | c2 | 0.023345, 0.023430, 0.022860, 0.023129, 0.023551, 0.022631, 0.023703, 0.024271, 0.023567 | 0.022631 | 0.023430 | 0.024271 | 2.067e-07 |
| literal_search | 64000000 | rust | 0.050643, 0.049681, 0.050410, 0.049761, 0.049933, 0.049998, 0.051052, 0.050155, 0.050635 | 0.049681 | 0.050155 | 0.051052 | 1.897e-07 |
| literal_search | 256000000 | talma | 0.098965, 0.094208, 0.096861, 0.093218, 0.095351, 0.097248, 0.093845, 0.097111, 0.095218 | 0.093218 | 0.095351 | 0.098965 | 3.169e-06 |
| literal_search | 256000000 | talma-parent | 0.096988, 0.097030, 0.098561, 0.095131, 0.095733, 0.094711, 0.095861, 0.098094, 0.099814 | 0.094711 | 0.096988 | 0.099814 | 2.562e-06 |
| literal_search | 256000000 | c0 | 0.220220, 0.223946, 0.223618, 0.221684, 0.221094, 0.225158, 0.222826, 0.220875, 0.228661 | 0.220220 | 0.222826 | 0.228661 | 6.166e-06 |
| literal_search | 256000000 | c2 | 0.091032, 0.090618, 0.091938, 0.092765, 0.092401, 0.092814, 0.091147, 0.091769, 0.090956 | 0.090618 | 0.091769 | 0.092814 | 6.002e-07 |
| literal_search | 256000000 | rust | 0.199609, 0.198606, 0.198640, 0.199359, 0.198205, 0.197311, 0.201797, 0.198958, 0.199352 | 0.197311 | 0.198958 | 0.201797 | 1.349e-06 |
| dir_walk | 1024 | talma | 0.001702, 0.002016, 0.001633, 0.001569, 0.001568, 0.001549, 0.001548, 0.001553, 0.001548 | 0.001548 | 0.001568 | 0.002016 | 2.085e-08 |
| dir_walk | 1024 | talma-parent | 0.001581, 0.001553, 0.001551, 0.001543, 0.001548, 0.001852, 0.001676, 0.001593, 0.001588 | 0.001543 | 0.001581 | 0.001852 | 8.844e-09 |
| dir_walk | 1024 | c0 | 0.001543, 0.001532, 0.001523, 0.001539, 0.001513, 0.001519, 0.001653, 0.001562, 0.001519 | 0.001513 | 0.001532 | 0.001653 | 1.669e-09 |
| dir_walk | 1024 | c2 | 0.001603, 0.001569, 0.001513, 0.001519, 0.001518, 0.001510, 0.001540, 0.001514, 0.001700 | 0.001510 | 0.001519 | 0.001700 | 3.542e-09 |
| dir_walk | 1024 | rust | 0.001717, 0.001830, 0.001855, 0.001786, 0.001593, 0.001705, 0.001685, 0.001690, 0.001715 | 0.001593 | 0.001715 | 0.001855 | 5.797e-09 |
| dir_walk | 4096 | talma | 0.003532, 0.003134, 0.003676, 0.003015, 0.003125, 0.003127, 0.003118, 0.003241, 0.003395 | 0.003015 | 0.003134 | 0.003676 | 4.417e-08 |
| dir_walk | 4096 | talma-parent | 0.003187, 0.003203, 0.003175, 0.003211, 0.003173, 0.003383, 0.003306, 0.003148, 0.003323 | 0.003148 | 0.003203 | 0.003383 | 5.956e-09 |
| dir_walk | 4096 | c0 | 0.003175, 0.003097, 0.003097, 0.003154, 0.003112, 0.003420, 0.003132, 0.003111, 0.003106 | 0.003097 | 0.003112 | 0.003420 | 9.340e-09 |
| dir_walk | 4096 | c2 | 0.003172, 0.003113, 0.003091, 0.003201, 0.003095, 0.003159, 0.003034, 0.003196, 0.003129 | 0.003034 | 0.003129 | 0.003201 | 2.690e-09 |
| dir_walk | 4096 | rust | 0.003792, 0.003716, 0.003604, 0.003563, 0.003579, 0.003547, 0.003550, 0.003652, 0.003478 | 0.003478 | 0.003579 | 0.003792 | 8.257e-09 |
| dir_walk | 16384 | talma | 0.012876, 0.011652, 0.009731, 0.010291, 0.009806, 0.012674, 0.010294, 0.009678, 0.009703 | 0.009678 | 0.010291 | 0.012876 | 1.514e-06 |
| dir_walk | 16384 | talma-parent | 0.010120, 0.009778, 0.012395, 0.010861, 0.009843, 0.010315, 0.009654, 0.009748, 0.010146 | 0.009654 | 0.010120 | 0.012395 | 6.623e-07 |
| dir_walk | 16384 | c0 | 0.009740, 0.009953, 0.009395, 0.009887, 0.009636, 0.010022, 0.009620, 0.009796, 0.009797 | 0.009395 | 0.009796 | 0.010022 | 3.259e-08 |
| dir_walk | 16384 | c2 | 0.009629, 0.011359, 0.010140, 0.010075, 0.009766, 0.009645, 0.009612, 0.009818, 0.009892 | 0.009612 | 0.009818 | 0.011359 | 2.650e-07 |
| dir_walk | 16384 | rust | 0.011050, 0.011019, 0.011325, 0.011553, 0.011029, 0.011010, 0.011378, 0.011117, 0.013289 | 0.011010 | 0.011117 | 0.013289 | 4.702e-07 |
| json_filter | 100000 | talma | 0.005377, 0.005375, 0.005243, 0.005451, 0.005419, 0.005440, 0.005605, 0.005313, 0.005558 | 0.005243 | 0.005419 | 0.005605 | 1.125e-08 |
| json_filter | 100000 | talma-parent | 0.005239, 0.005236, 0.005477, 0.005529, 0.005798, 0.005645, 0.005292, 0.005678, 0.005234 | 0.005234 | 0.005477 | 0.005798 | 4.215e-08 |
| json_filter | 100000 | c0 | 0.015719, 0.016161, 0.015782, 0.015635, 0.015815, 0.016185, 0.016089, 0.015789, 0.015800 | 0.015635 | 0.015800 | 0.016185 | 3.664e-08 |
| json_filter | 100000 | c2 | 0.005166, 0.005052, 0.005359, 0.005104, 0.005037, 0.004999, 0.004974, 0.005351, 0.005070 | 0.004974 | 0.005070 | 0.005359 | 1.808e-08 |
| json_filter | 100000 | rust | 0.003816, 0.003813, 0.003829, 0.003808, 0.003813, 0.003827, 0.003803, 0.003825, 0.003811 | 0.003803 | 0.003813 | 0.003829 | 7.188e-11 |
| json_filter | 400000 | talma | 0.018378, 0.018772, 0.019132, 0.019260, 0.018759, 0.018747, 0.018499, 0.018412, 0.018862 | 0.018378 | 0.018759 | 0.019260 | 8.158e-08 |
| json_filter | 400000 | talma-parent | 0.018723, 0.019422, 0.018229, 0.018735, 0.018907, 0.018628, 0.018447, 0.018389, 0.019583 | 0.018229 | 0.018723 | 0.019583 | 1.854e-07 |
| json_filter | 400000 | c0 | 0.062105, 0.061602, 0.061487, 0.059639, 0.060433, 0.061093, 0.060338, 0.060539, 0.059995 | 0.059639 | 0.060539 | 0.062105 | 5.907e-07 |
| json_filter | 400000 | c2 | 0.018583, 0.018179, 0.017789, 0.018172, 0.018146, 0.017867, 0.018398, 0.018331, 0.018702 | 0.017789 | 0.018179 | 0.018702 | 8.045e-08 |
| json_filter | 400000 | rust | 0.012976, 0.013017, 0.012914, 0.012903, 0.012983, 0.012764, 0.012993, 0.013095, 0.013189 | 0.012764 | 0.012983 | 0.013189 | 1.282e-08 |
| json_filter | 1600000 | talma | 0.073769, 0.074085, 0.074972, 0.073756, 0.073763, 0.072418, 0.073442, 0.073621, 0.074154 | 0.072418 | 0.073763 | 0.074972 | 4.055e-07 |
| json_filter | 1600000 | talma-parent | 0.072713, 0.072777, 0.074578, 0.073798, 0.072304, 0.072749, 0.074188, 0.074382, 0.072381 | 0.072304 | 0.072777 | 0.074578 | 7.328e-07 |
| json_filter | 1600000 | c0 | 0.239334, 0.240633, 0.239835, 0.240535, 0.246267, 0.241160, 0.239279, 0.238669, 0.242133 | 0.238669 | 0.240535 | 0.246267 | 4.642e-06 |
| json_filter | 1600000 | c2 | 0.069715, 0.069358, 0.071222, 0.070128, 0.069018, 0.069287, 0.071983, 0.069955, 0.070175 | 0.069018 | 0.069955 | 0.071983 | 8.180e-07 |
| json_filter | 1600000 | rust | 0.049543, 0.050268, 0.049548, 0.050058, 0.052679, 0.049728, 0.050103, 0.050094, 0.049708 | 0.049543 | 0.050058 | 0.052679 | 8.347e-07 |
| expr_interp | 500000 | talma | 0.005772, 0.006009, 0.005813, 0.005780, 0.005758, 0.006096, 0.007054, 0.006465, 0.005967 | 0.005758 | 0.005967 | 0.007054 | 1.639e-07 |
| expr_interp | 500000 | talma-parent | 0.006347, 0.006419, 0.005735, 0.006127, 0.005999, 0.006057, 0.006545, 0.006080, 0.005705 | 0.005705 | 0.006080 | 0.006545 | 7.353e-08 |
| expr_interp | 500000 | c0 | 0.011294, 0.011284, 0.010838, 0.011430, 0.011352, 0.010823, 0.011229, 0.011303, 0.010715 | 0.010715 | 0.011284 | 0.011430 | 6.448e-08 |
| expr_interp | 500000 | c2 | 0.005806, 0.006168, 0.006827, 0.006224, 0.006834, 0.006164, 0.005868, 0.006013, 0.006347 | 0.005806 | 0.006168 | 0.006834 | 1.219e-07 |
| expr_interp | 500000 | rust | 0.006439, 0.006439, 0.006429, 0.007038, 0.007243, 0.006553, 0.006427, 0.006684, 0.006914 | 0.006427 | 0.006553 | 0.007243 | 8.433e-08 |
| expr_interp | 2000000 | talma | 0.023521, 0.024452, 0.022351, 0.022624, 0.022371, 0.022460, 0.021369, 0.021515, 0.020957 | 0.020957 | 0.022371 | 0.024452 | 1.050e-06 |
| expr_interp | 2000000 | talma-parent | 0.021991, 0.023381, 0.022230, 0.022540, 0.021809, 0.023296, 0.023205, 0.022435, 0.022661 | 0.021809 | 0.022540 | 0.023381 | 2.918e-07 |
| expr_interp | 2000000 | c0 | 0.042251, 0.043430, 0.041970, 0.040725, 0.042356, 0.042099, 0.042128, 0.042321, 0.042317 | 0.040725 | 0.042251 | 0.043430 | 4.231e-07 |
| expr_interp | 2000000 | c2 | 0.023038, 0.023085, 0.022928, 0.023440, 0.024097, 0.025627, 0.023604, 0.022150, 0.022398 | 0.022150 | 0.023085 | 0.025627 | 9.447e-07 |
| expr_interp | 2000000 | rust | 0.025458, 0.025112, 0.024586, 0.024834, 0.024213, 0.025480, 0.024963, 0.024817, 0.024904 | 0.024213 | 0.024904 | 0.025480 | 1.412e-07 |
| expr_interp | 8000000 | talma | 0.087241, 0.086038, 0.087789, 0.087418, 0.088198, 0.088141, 0.087239, 0.087548, 0.089051 | 0.086038 | 0.087548 | 0.089051 | 6.132e-07 |
| expr_interp | 8000000 | talma-parent | 0.088295, 0.087974, 0.088323, 0.086302, 0.087991, 0.087577, 0.087033, 0.089871, 0.087171 | 0.086302 | 0.087974 | 0.089871 | 9.044e-07 |
| expr_interp | 8000000 | c0 | 0.166506, 0.165443, 0.165902, 0.166645, 0.166927, 0.166543, 0.165663, 0.165361, 0.166947 | 0.165361 | 0.166506 | 0.166947 | 3.498e-07 |
| expr_interp | 8000000 | c2 | 0.091001, 0.088402, 0.090351, 0.091075, 0.091416, 0.092135, 0.091869, 0.090034, 0.089668 | 0.088402 | 0.091001 | 0.092135 | 1.230e-06 |
| expr_interp | 8000000 | rust | 0.096735, 0.098935, 0.097640, 0.098593, 0.098022, 0.097257, 0.099454, 0.097479, 0.098458 | 0.096735 | 0.098022 | 0.099454 | 6.741e-07 |
| sort_map | 200000 | talma | 0.008663, 0.009285, 0.008452, 0.008231, 0.008157, 0.008118, 0.008738, 0.007956, 0.008219 | 0.007956 | 0.008231 | 0.009285 | 1.512e-07 |
| sort_map | 200000 | talma-parent | 0.008400, 0.008102, 0.008103, 0.008890, 0.007974, 0.008333, 0.008625, 0.008921, 0.008151 | 0.007974 | 0.008333 | 0.008921 | 1.096e-07 |
| sort_map | 200000 | c0 | 0.020287, 0.020514, 0.019949, 0.020316, 0.020858, 0.020592, 0.020987, 0.020067, 0.020707 | 0.019949 | 0.020514 | 0.020987 | 1.091e-07 |
| sort_map | 200000 | c2 | 0.013642, 0.013492, 0.013638, 0.013464, 0.013084, 0.013312, 0.013680, 0.013553, 0.013789 | 0.013084 | 0.013553 | 0.013789 | 4.056e-08 |
| sort_map | 200000 | rust | 0.013187, 0.013564, 0.013548, 0.013847, 0.013394, 0.013091, 0.013821, 0.013318, 0.013105 | 0.013091 | 0.013394 | 0.013847 | 7.245e-08 |
| sort_map | 800000 | talma | 0.038622, 0.035180, 0.039117, 0.037590, 0.035924, 0.036956, 0.039091, 0.040113, 0.038596 | 0.035180 | 0.038596 | 0.040113 | 2.344e-06 |
| sort_map | 800000 | talma-parent | 0.039555, 0.036750, 0.038578, 0.036692, 0.039461, 0.036877, 0.039413, 0.036720, 0.038896 | 0.036692 | 0.038578 | 0.039555 | 1.529e-06 |
| sort_map | 800000 | c0 | 0.089349, 0.086368, 0.088349, 0.089218, 0.088862, 0.089232, 0.085883, 0.089313, 0.089695 | 0.085883 | 0.089218 | 0.089695 | 1.711e-06 |
| sort_map | 800000 | c2 | 0.056387, 0.056570, 0.055545, 0.055384, 0.055707, 0.055046, 0.054911, 0.055669, 0.057559 | 0.054911 | 0.055669 | 0.057559 | 6.241e-07 |
| sort_map | 800000 | rust | 0.057051, 0.056492, 0.055092, 0.056250, 0.057043, 0.056843, 0.057498, 0.054832, 0.056220 | 0.054832 | 0.056492 | 0.057498 | 7.181e-07 |
| sort_map | 3200000 | talma | 0.193303, 0.189819, 0.177254, 0.195517, 0.226297, 0.188883, 0.199975, 0.195852, 0.193711 | 0.177254 | 0.193711 | 0.226297 | 1.539e-04 |
| sort_map | 3200000 | talma-parent | 0.179848, 0.188475, 0.193446, 0.176527, 0.192192, 0.199736, 0.195220, 0.205570, 0.178440 | 0.176527 | 0.192192 | 0.205570 | 8.907e-05 |
| sort_map | 3200000 | c0 | 0.403150, 0.397527, 0.404235, 0.411536, 0.400698, 0.408147, 0.418917, 0.404601, 0.395614 | 0.395614 | 0.404235 | 0.418917 | 4.588e-05 |
| sort_map | 3200000 | c2 | 0.257095, 0.262160, 0.277083, 0.259099, 0.254337, 0.254426, 0.262767, 0.259316, 0.260763 | 0.254337 | 0.259316 | 0.277083 | 4.134e-05 |
| sort_map | 3200000 | rust | 0.262654, 0.258596, 0.258557, 0.260309, 0.269122, 0.252474, 0.255897, 0.258642, 0.254474 | 0.252474 | 0.258596 | 0.269122 | 2.119e-05 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.006854 | 0.006830 | -0.000024 | -0.35% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024556 | 0.024338 | -0.000218 | -0.89% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.096988 | 0.095351 | -0.001637 | -1.69% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001581 | 0.001568 | -0.000013 | -0.82% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003203 | 0.003134 | -0.000069 | -2.15% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010120 | 0.010291 | 0.000171 | +1.69% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.005477 | 0.005419 | -0.000058 | -1.06% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.018723 | 0.018759 | 0.000036 | +0.19% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.072777 | 0.073763 | 0.000986 | +1.35% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006080 | 0.005967 | -0.000113 | -1.86% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022540 | 0.022371 | -0.000169 | -0.75% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087974 | 0.087548 | -0.000426 | -0.48% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008333 | 0.008231 | -0.000102 | -1.22% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038578 | 0.038596 | 0.000018 | +0.05% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.192192 | 0.193711 | 0.001519 | +0.79% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

Changed-workload `dir_walk` parent-to-child median deltas are mixed: 1024 files `-0.82%`, 4096 files `-2.15%`, 16384 files `+1.69%`. These are measured immediate-parent results with no improvement claim; T-W2 remains `semi-met`.

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.56x; 64000000->256000000: 3.92x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.00x; 4096->16384: 3.28x. Linear in visited directory entries and files: child Talma uses raw `open`/`getdents64`/`close` plus `statPathInto`, parent Talma uses `opendir`/`readdir`/`closedir` plus `statPathInto`, and C and Rust peers use their directory and stat APIs. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.46x; 400000->1600000: 3.93x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.75x; 2000000->8000000: 3.91x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.69x; 800000->3200000: 5.02x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251436 | 251504 | 251764 | 251764 | 252364 |
| dir_walk | 16384 | 18848 | 18848 | 18848 | 18848 | 18848 |
| json_filter | 1600000 | 107296 | 107300 | 107552 | 107792 | 108136 |
| expr_interp | 8000000 | 501440 | 501496 | 501956 | 501760 | 502280 |
| sort_map | 3200000 | 26504 | 26508 | 26756 | 26764 | 27372 |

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
- `dir_walk` is filesystem and page-cache sensitive. Timed runs are warm after the warm-up. Child Talma uses raw `open`/`getdents64`/`close` plus `statPathInto` with a 32-byte caller buffer; parent Talma uses `opendir`/`readdir`/`closedir` plus `statPathInto`; C and Rust peers use their directory and stat APIs. The historical `F008`/`F029` observation recorded one 48-byte `Stat` cell per `statPath` call, and this workload does not close `F008` or `F029`.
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
