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
| literal_search | 256000000 (buffer bytes) | 0.097487 | 0.230046 | 0.092275 | 0.198265 | 0.42x | 1.06x | 0.49x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010020 | 0.009807 | 0.009709 | 0.011179 | 1.02x | 1.03x | 0.90x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.073239 | 0.241915 | 0.070635 | 0.049965 | 0.30x | 1.04x | 1.47x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.087742 | 0.166584 | 0.091230 | 0.098649 | 0.53x | 0.96x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.197249 | 0.405460 | 0.255221 | 0.256877 | 0.49x | 0.77x | 0.77x | byte-equal (`cmp` exit 0) |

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
| stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` |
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
| instrument floor | 0.000881 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/dirraw-fast-parent/parent/current/frozen.clif` (1594736 bytes, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`) |
| parent assembler | `/tmp/dirraw-fast-parent/parent/assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/dirraw-fast-parent/parent/stdlib/lib` |
| parent stdlib tree sha256 | `6fae985c1d6f21b9d8ed54ede00c8498d5158d33b94f171f663eb597b343cce5` |
| parent workload root | `/tmp/dirraw-fast-parent/parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/dirraw-fast-parent/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/dirraw-fast-parent/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `17cef1e03c41c9f91674e5adda140e0054504b9add2567052a3e38f08f6867b2` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `f570994eb2de185449a8e423f9d57027dd536b3c0cadd0c56f7afa16178b09ab` |
| json_filter | parent | `/tmp/dirraw-fast-parent/parent/benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| expr_interp | parent | `/tmp/dirraw-fast-parent/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/dirraw-fast-parent/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006597 | 0.007012 | 0.007532 | 6.363e-08 | 0.014692 | 0.015100 | 0.015502 | 6.073e-08 | 0.006454 | 0.006939 | 0.007214 | 6.299e-08 | 0.013185 | 0.013530 | 0.014210 | 8.043e-08 | 0.46x | 1.01x | 0.52x |
| 64000000 | 0.023155 | 0.025056 | 0.026368 | 1.023e-06 | 0.056354 | 0.056755 | 0.058833 | 7.516e-07 | 0.022941 | 0.023475 | 0.024423 | 1.981e-07 | 0.049706 | 0.050705 | 0.051822 | 3.209e-07 | 0.44x | 1.07x | 0.49x |
| 256000000 | 0.094670 | 0.097487 | 0.100357 | 4.421e-06 | 0.222029 | 0.230046 | 0.231722 | 1.195e-05 | 0.090884 | 0.092275 | 0.099141 | 7.943e-06 | 0.196976 | 0.198265 | 0.198814 | 3.667e-07 | 0.42x | 1.06x | 0.49x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001536 | 0.001555 | 0.001998 | 2.741e-08 | 0.001508 | 0.001536 | 0.001867 | 1.121e-08 | 0.001507 | 0.001529 | 0.001688 | 2.772e-09 | 0.001696 | 0.001699 | 0.001871 | 2.851e-09 | 1.01x | 1.02x | 0.92x |
| 4096 | 0.003131 | 0.003166 | 0.003837 | 6.068e-08 | 0.003171 | 0.003191 | 0.003433 | 6.010e-09 | 0.003138 | 0.003181 | 0.003458 | 9.178e-09 | 0.003578 | 0.003633 | 0.004218 | 3.498e-08 | 0.99x | 1.00x | 0.87x |
| 16384 | 0.009736 | 0.010020 | 0.012335 | 8.333e-07 | 0.009646 | 0.009807 | 0.010007 | 1.182e-08 | 0.009438 | 0.009709 | 0.009968 | 1.771e-08 | 0.011054 | 0.011179 | 0.011442 | 1.541e-08 | 1.02x | 1.03x | 0.90x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.005149 | 0.005393 | 0.005746 | 4.501e-08 | 0.015734 | 0.015954 | 0.016037 | 9.298e-09 | 0.005009 | 0.005067 | 0.005247 | 8.027e-09 | 0.003839 | 0.003964 | 0.004413 | 4.379e-08 | 0.34x | 1.06x | 1.36x |
| 400000 | 0.018237 | 0.018653 | 0.019027 | 4.345e-08 | 0.060239 | 0.060800 | 0.062293 | 3.882e-07 | 0.017645 | 0.018121 | 0.018285 | 3.744e-08 | 0.012735 | 0.013033 | 0.014362 | 2.043e-07 | 0.31x | 1.03x | 1.43x |
| 1600000 | 0.072477 | 0.073239 | 0.075120 | 7.096e-07 | 0.240652 | 0.241915 | 0.243310 | 6.995e-07 | 0.069444 | 0.070635 | 0.072033 | 7.176e-07 | 0.049297 | 0.049965 | 0.050661 | 1.617e-07 | 0.30x | 1.04x | 1.47x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005739 | 0.005879 | 0.006349 | 3.693e-08 | 0.010851 | 0.011010 | 0.011609 | 8.188e-08 | 0.005826 | 0.006452 | 0.007532 | 3.253e-07 | 0.006448 | 0.006948 | 0.007491 | 1.124e-07 | 0.53x | 0.91x | 0.85x |
| 2000000 | 0.021005 | 0.021922 | 0.023019 | 2.963e-07 | 0.041999 | 0.042270 | 0.042543 | 2.061e-08 | 0.022123 | 0.022785 | 0.023932 | 3.100e-07 | 0.024367 | 0.024666 | 0.025557 | 1.231e-07 | 0.52x | 0.96x | 0.89x |
| 8000000 | 0.086667 | 0.087742 | 0.088893 | 5.271e-07 | 0.165578 | 0.166584 | 0.167610 | 3.719e-07 | 0.088177 | 0.091230 | 0.095543 | 4.168e-06 | 0.096785 | 0.098649 | 0.099635 | 9.098e-07 | 0.53x | 0.96x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008118 | 0.008488 | 0.009579 | 2.239e-07 | 0.019900 | 0.020579 | 0.020805 | 6.872e-08 | 0.013054 | 0.013388 | 0.013571 | 2.694e-08 | 0.013112 | 0.013429 | 0.013768 | 3.909e-08 | 0.41x | 0.63x | 0.63x |
| 800000 | 0.036803 | 0.038785 | 0.043091 | 3.496e-06 | 0.085975 | 0.086802 | 0.090254 | 3.086e-06 | 0.055174 | 0.055721 | 0.056856 | 1.936e-07 | 0.055672 | 0.056246 | 0.061149 | 2.815e-06 | 0.45x | 0.70x | 0.69x |
| 3200000 | 0.176198 | 0.197249 | 0.215114 | 1.547e-04 | 0.393382 | 0.405460 | 0.468211 | 4.665e-04 | 0.253184 | 0.255221 | 0.258875 | 2.649e-06 | 0.253763 | 0.256877 | 0.260518 | 4.947e-06 | 0.49x | 0.77x | 0.77x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000919, 0.000913, 0.000910, 0.000891, 0.000896, 0.000897, 0.000888, 0.000881, 0.000881 | 0.000881 | 0.000896 | 0.000919 | 1.709e-10 |
| literal_search | 16000000 | talma | 0.007100, 0.006889, 0.006802, 0.006597, 0.007099, 0.007249, 0.007532, 0.007012, 0.006972 | 0.006597 | 0.007012 | 0.007532 | 6.363e-08 |
| literal_search | 16000000 | talma-parent | 0.006862, 0.006983, 0.006949, 0.006657, 0.006811, 0.007538, 0.007332, 0.006511, 0.006765 | 0.006511 | 0.006862 | 0.007538 | 9.226e-08 |
| literal_search | 16000000 | c0 | 0.015426, 0.015502, 0.014692, 0.015184, 0.014806, 0.015082, 0.014991, 0.015184, 0.015100 | 0.014692 | 0.015100 | 0.015502 | 6.073e-08 |
| literal_search | 16000000 | c2 | 0.006944, 0.006939, 0.006971, 0.006454, 0.006553, 0.006626, 0.007053, 0.007214, 0.006570 | 0.006454 | 0.006939 | 0.007214 | 6.299e-08 |
| literal_search | 16000000 | rust | 0.013333, 0.013185, 0.013428, 0.013314, 0.014210, 0.013720, 0.013565, 0.013530, 0.013639 | 0.013185 | 0.013530 | 0.014210 | 8.043e-08 |
| literal_search | 64000000 | talma | 0.023155, 0.025069, 0.025875, 0.026368, 0.023601, 0.023757, 0.024994, 0.025056, 0.025237 | 0.023155 | 0.025056 | 0.026368 | 1.023e-06 |
| literal_search | 64000000 | talma-parent | 0.024505, 0.024215, 0.025907, 0.024297, 0.025422, 0.023236, 0.024572, 0.025204, 0.026026 | 0.023236 | 0.024572 | 0.026026 | 7.172e-07 |
| literal_search | 64000000 | c0 | 0.056563, 0.057462, 0.056581, 0.056865, 0.058833, 0.056654, 0.056755, 0.056354, 0.058585 | 0.056354 | 0.056755 | 0.058833 | 7.516e-07 |
| literal_search | 64000000 | c2 | 0.023336, 0.023864, 0.024423, 0.024261, 0.023475, 0.023861, 0.023402, 0.023472, 0.022941 | 0.022941 | 0.023475 | 0.024423 | 1.981e-07 |
| literal_search | 64000000 | rust | 0.050705, 0.050342, 0.050916, 0.051822, 0.050413, 0.051313, 0.050627, 0.050840, 0.049706 | 0.049706 | 0.050705 | 0.051822 | 3.209e-07 |
| literal_search | 256000000 | talma | 0.099512, 0.099927, 0.100357, 0.095372, 0.094670, 0.098578, 0.097487, 0.096543, 0.094839 | 0.094670 | 0.097487 | 0.100357 | 4.421e-06 |
| literal_search | 256000000 | talma-parent | 0.097125, 0.097569, 0.097905, 0.097207, 0.098172, 0.093910, 0.097819, 0.098915, 0.096934 | 0.093910 | 0.097569 | 0.098915 | 1.749e-06 |
| literal_search | 256000000 | c0 | 0.231722, 0.223595, 0.229928, 0.230355, 0.224527, 0.230646, 0.230046, 0.230515, 0.222029 | 0.222029 | 0.230046 | 0.231722 | 1.195e-05 |
| literal_search | 256000000 | c2 | 0.092275, 0.092986, 0.091635, 0.098043, 0.093118, 0.091353, 0.099141, 0.090884, 0.092023 | 0.090884 | 0.092275 | 0.099141 | 7.943e-06 |
| literal_search | 256000000 | rust | 0.198502, 0.198814, 0.196976, 0.197715, 0.198276, 0.197911, 0.197050, 0.198446, 0.198265 | 0.196976 | 0.198265 | 0.198814 | 3.667e-07 |
| dir_walk | 1024 | talma | 0.001998, 0.001898, 0.001602, 0.001573, 0.001541, 0.001540, 0.001555, 0.001536, 0.001549 | 0.001536 | 0.001555 | 0.001998 | 2.741e-08 |
| dir_walk | 1024 | talma-parent | 0.001580, 0.001571, 0.001523, 0.001541, 0.001523, 0.001901, 0.001413, 0.001746, 0.001663 | 0.001413 | 0.001571 | 0.001901 | 1.856e-08 |
| dir_walk | 1024 | c0 | 0.001578, 0.001561, 0.001536, 0.001508, 0.001515, 0.001513, 0.001532, 0.001867, 0.001590 | 0.001508 | 0.001536 | 0.001867 | 1.121e-08 |
| dir_walk | 1024 | c2 | 0.001529, 0.001565, 0.001516, 0.001522, 0.001512, 0.001688, 0.001551, 0.001507, 0.001553 | 0.001507 | 0.001529 | 0.001688 | 2.772e-09 |
| dir_walk | 1024 | rust | 0.001871, 0.001732, 0.001696, 0.001699, 0.001708, 0.001719, 0.001696, 0.001697, 0.001696 | 0.001696 | 0.001699 | 0.001871 | 2.851e-09 |
| dir_walk | 4096 | talma | 0.003553, 0.003571, 0.003837, 0.003152, 0.003166, 0.003176, 0.003151, 0.003131, 0.003163 | 0.003131 | 0.003166 | 0.003837 | 6.068e-08 |
| dir_walk | 4096 | talma-parent | 0.003193, 0.003407, 0.003284, 0.003415, 0.003248, 0.003258, 0.003280, 0.003221, 0.003185 | 0.003185 | 0.003258 | 0.003415 | 6.207e-09 |
| dir_walk | 4096 | c0 | 0.003187, 0.003176, 0.003248, 0.003206, 0.003191, 0.003171, 0.003226, 0.003433, 0.003180 | 0.003171 | 0.003191 | 0.003433 | 6.010e-09 |
| dir_walk | 4096 | c2 | 0.003152, 0.003146, 0.003288, 0.003181, 0.003166, 0.003138, 0.003458, 0.003213, 0.003226 | 0.003138 | 0.003181 | 0.003458 | 9.178e-09 |
| dir_walk | 4096 | rust | 0.003607, 0.003621, 0.003619, 0.003680, 0.004218, 0.003666, 0.003633, 0.003634, 0.003578 | 0.003578 | 0.003633 | 0.004218 | 3.498e-08 |
| dir_walk | 16384 | talma | 0.010553, 0.012335, 0.010020, 0.010887, 0.010020, 0.009736, 0.012046, 0.009941, 0.009921 | 0.009736 | 0.010020 | 0.012335 | 8.333e-07 |
| dir_walk | 16384 | talma-parent | 0.010030, 0.010106, 0.009971, 0.009851, 0.010079, 0.009976, 0.010167, 0.010157, 0.009897 | 0.009851 | 0.010030 | 0.010167 | 1.101e-08 |
| dir_walk | 16384 | c0 | 0.009646, 0.009751, 0.009703, 0.010007, 0.009812, 0.009807, 0.009922, 0.009694, 0.009842 | 0.009646 | 0.009807 | 0.010007 | 1.182e-08 |
| dir_walk | 16384 | c2 | 0.009709, 0.009729, 0.009655, 0.009642, 0.009794, 0.009438, 0.009968, 0.009643, 0.009723 | 0.009438 | 0.009709 | 0.009968 | 1.771e-08 |
| dir_walk | 16384 | rust | 0.011442, 0.011147, 0.011189, 0.011074, 0.011180, 0.011054, 0.011390, 0.011145, 0.011179 | 0.011054 | 0.011179 | 0.011442 | 1.541e-08 |
| json_filter | 100000 | talma | 0.005746, 0.005421, 0.005266, 0.005194, 0.005393, 0.005198, 0.005741, 0.005467, 0.005149 | 0.005149 | 0.005393 | 0.005746 | 4.501e-08 |
| json_filter | 100000 | talma-parent | 0.005217, 0.005396, 0.005549, 0.005285, 0.005359, 0.005387, 0.005544, 0.005389, 0.005257 | 0.005217 | 0.005387 | 0.005549 | 1.187e-08 |
| json_filter | 100000 | c0 | 0.015901, 0.015837, 0.015922, 0.015734, 0.016037, 0.016022, 0.015954, 0.016017, 0.016021 | 0.015734 | 0.015954 | 0.016037 | 9.298e-09 |
| json_filter | 100000 | c2 | 0.005067, 0.005058, 0.005015, 0.005009, 0.005247, 0.005086, 0.005246, 0.005194, 0.005050 | 0.005009 | 0.005067 | 0.005247 | 8.027e-09 |
| json_filter | 100000 | rust | 0.004293, 0.004413, 0.004228, 0.003839, 0.003860, 0.003850, 0.003858, 0.003964, 0.004132 | 0.003839 | 0.003964 | 0.004413 | 4.379e-08 |
| json_filter | 400000 | talma | 0.018820, 0.018774, 0.018766, 0.018653, 0.019027, 0.018514, 0.018237, 0.018624, 0.018587 | 0.018237 | 0.018653 | 0.019027 | 4.345e-08 |
| json_filter | 400000 | talma-parent | 0.018594, 0.018322, 0.018274, 0.018521, 0.018537, 0.018303, 0.018615, 0.019015, 0.018518 | 0.018274 | 0.018521 | 0.019015 | 4.518e-08 |
| json_filter | 400000 | c0 | 0.060347, 0.061442, 0.060800, 0.062293, 0.060239, 0.060580, 0.061321, 0.060680, 0.061449 | 0.060239 | 0.060800 | 0.062293 | 3.882e-07 |
| json_filter | 400000 | c2 | 0.018284, 0.017893, 0.018011, 0.018121, 0.018135, 0.018285, 0.017645, 0.017997, 0.018203 | 0.017645 | 0.018121 | 0.018285 | 3.744e-08 |
| json_filter | 400000 | rust | 0.012983, 0.012998, 0.013193, 0.014362, 0.013216, 0.012735, 0.013063, 0.012805, 0.013033 | 0.012735 | 0.013033 | 0.014362 | 2.043e-07 |
| json_filter | 1600000 | talma | 0.072563, 0.073239, 0.073772, 0.073100, 0.072477, 0.075120, 0.073901, 0.072954, 0.074539 | 0.072477 | 0.073239 | 0.075120 | 7.096e-07 |
| json_filter | 1600000 | talma-parent | 0.072285, 0.072813, 0.072384, 0.073808, 0.073055, 0.074280, 0.073134, 0.074230, 0.072596 | 0.072285 | 0.073055 | 0.074280 | 5.150e-07 |
| json_filter | 1600000 | c0 | 0.241737, 0.241042, 0.242279, 0.242874, 0.242435, 0.240652, 0.241115, 0.241915, 0.243310 | 0.240652 | 0.241915 | 0.243310 | 6.995e-07 |
| json_filter | 1600000 | c2 | 0.069995, 0.069785, 0.069444, 0.071404, 0.070635, 0.072033, 0.071379, 0.070442, 0.071571 | 0.069444 | 0.070635 | 0.072033 | 7.176e-07 |
| json_filter | 1600000 | rust | 0.049965, 0.049927, 0.050363, 0.050661, 0.050496, 0.049297, 0.050374, 0.049867, 0.049791 | 0.049297 | 0.049965 | 0.050661 | 1.617e-07 |
| expr_interp | 500000 | talma | 0.005869, 0.006098, 0.006126, 0.005879, 0.006349, 0.005855, 0.005811, 0.006172, 0.005739 | 0.005739 | 0.005879 | 0.006349 | 3.693e-08 |
| expr_interp | 500000 | talma-parent | 0.005905, 0.005917, 0.006407, 0.006103, 0.006151, 0.005693, 0.005746, 0.006842, 0.005734 | 0.005693 | 0.005917 | 0.006842 | 1.251e-07 |
| expr_interp | 500000 | c0 | 0.010984, 0.011010, 0.010979, 0.011517, 0.011408, 0.011609, 0.011513, 0.010927, 0.010851 | 0.010851 | 0.011010 | 0.011609 | 8.188e-08 |
| expr_interp | 500000 | c2 | 0.005826, 0.006035, 0.007532, 0.006609, 0.007254, 0.006541, 0.006014, 0.005879, 0.006452 | 0.005826 | 0.006452 | 0.007532 | 3.253e-07 |
| expr_interp | 500000 | rust | 0.007052, 0.007491, 0.006948, 0.006504, 0.006717, 0.006969, 0.007279, 0.006592, 0.006448 | 0.006448 | 0.006948 | 0.007491 | 1.124e-07 |
| expr_interp | 2000000 | talma | 0.021797, 0.021929, 0.021436, 0.021523, 0.021922, 0.022115, 0.021005, 0.023019, 0.022345 | 0.021005 | 0.021922 | 0.023019 | 2.963e-07 |
| expr_interp | 2000000 | talma-parent | 0.022232, 0.020790, 0.022348, 0.021278, 0.023160, 0.021916, 0.021589, 0.021030, 0.021144 | 0.020790 | 0.021589 | 0.023160 | 5.171e-07 |
| expr_interp | 2000000 | c0 | 0.042382, 0.041999, 0.042409, 0.042215, 0.042205, 0.042270, 0.042263, 0.042543, 0.042306 | 0.041999 | 0.042270 | 0.042543 | 2.061e-08 |
| expr_interp | 2000000 | c2 | 0.023052, 0.022767, 0.022123, 0.022188, 0.023499, 0.023932, 0.023029, 0.022785, 0.022461 | 0.022123 | 0.022785 | 0.023932 | 3.100e-07 |
| expr_interp | 2000000 | rust | 0.025027, 0.024660, 0.024916, 0.025047, 0.025557, 0.024367, 0.024666, 0.024658, 0.024394 | 0.024367 | 0.024666 | 0.025557 | 1.231e-07 |
| expr_interp | 8000000 | talma | 0.087971, 0.088893, 0.087986, 0.087742, 0.086864, 0.086667, 0.087024, 0.088132, 0.086731 | 0.086667 | 0.087742 | 0.088893 | 5.271e-07 |
| expr_interp | 8000000 | talma-parent | 0.086268, 0.086271, 0.087367, 0.089479, 0.087239, 0.088222, 0.088105, 0.088688, 0.086974 | 0.086268 | 0.087367 | 0.089479 | 1.052e-06 |
| expr_interp | 8000000 | c0 | 0.166368, 0.167184, 0.166411, 0.167610, 0.166270, 0.165578, 0.167491, 0.166584, 0.166788 | 0.165578 | 0.166584 | 0.167610 | 3.719e-07 |
| expr_interp | 8000000 | c2 | 0.091746, 0.088645, 0.091370, 0.088177, 0.091230, 0.089591, 0.091253, 0.095543, 0.090129 | 0.088177 | 0.091230 | 0.095543 | 4.168e-06 |
| expr_interp | 8000000 | rust | 0.098649, 0.096785, 0.098159, 0.099156, 0.097467, 0.097008, 0.099635, 0.099165, 0.098653 | 0.096785 | 0.098649 | 0.099635 | 9.098e-07 |
| sort_map | 200000 | talma | 0.008586, 0.008169, 0.008488, 0.009579, 0.008143, 0.008118, 0.009039, 0.009065, 0.008475 | 0.008118 | 0.008488 | 0.009579 | 2.239e-07 |
| sort_map | 200000 | talma-parent | 0.008770, 0.009255, 0.008205, 0.008076, 0.008678, 0.008467, 0.008292, 0.009041, 0.008548 | 0.008076 | 0.008548 | 0.009255 | 1.338e-07 |
| sort_map | 200000 | c0 | 0.020805, 0.020398, 0.020592, 0.020579, 0.019900, 0.020413, 0.020769, 0.020757, 0.020529 | 0.019900 | 0.020579 | 0.020805 | 6.872e-08 |
| sort_map | 200000 | c2 | 0.013054, 0.013145, 0.013289, 0.013448, 0.013423, 0.013571, 0.013561, 0.013349, 0.013388 | 0.013054 | 0.013388 | 0.013571 | 2.694e-08 |
| sort_map | 200000 | rust | 0.013768, 0.013112, 0.013395, 0.013421, 0.013654, 0.013766, 0.013464, 0.013388, 0.013429 | 0.013112 | 0.013429 | 0.013768 | 3.909e-08 |
| sort_map | 800000 | talma | 0.043091, 0.037237, 0.039144, 0.036999, 0.039041, 0.036803, 0.039169, 0.036927, 0.038785 | 0.036803 | 0.038785 | 0.043091 | 3.496e-06 |
| sort_map | 800000 | talma-parent | 0.037851, 0.038262, 0.038801, 0.039344, 0.039186, 0.035891, 0.037330, 0.039322, 0.035417 | 0.035417 | 0.038262 | 0.039344 | 1.914e-06 |
| sort_map | 800000 | c0 | 0.085975, 0.089524, 0.086553, 0.085999, 0.086120, 0.090254, 0.089128, 0.086802, 0.090053 | 0.085975 | 0.086802 | 0.090254 | 3.086e-06 |
| sort_map | 800000 | c2 | 0.055449, 0.055962, 0.055725, 0.055623, 0.055721, 0.055806, 0.055569, 0.056856, 0.055174 | 0.055174 | 0.055721 | 0.056856 | 1.936e-07 |
| sort_map | 800000 | rust | 0.057969, 0.055679, 0.057324, 0.055977, 0.056246, 0.055692, 0.055672, 0.061149, 0.056429 | 0.055672 | 0.056246 | 0.061149 | 2.815e-06 |
| sort_map | 3200000 | talma | 0.178215, 0.197249, 0.178880, 0.199530, 0.201578, 0.196706, 0.215114, 0.200809, 0.176198 | 0.176198 | 0.197249 | 0.215114 | 1.547e-04 |
| sort_map | 3200000 | talma-parent | 0.179277, 0.178520, 0.197929, 0.198047, 0.196729, 0.179228, 0.201231, 0.177969, 0.206631 | 0.177969 | 0.196729 | 0.206631 | 1.200e-04 |
| sort_map | 3200000 | c0 | 0.407628, 0.468211, 0.405277, 0.412507, 0.405799, 0.396244, 0.393485, 0.405460, 0.393382 | 0.393382 | 0.405460 | 0.468211 | 4.665e-04 |
| sort_map | 3200000 | c2 | 0.254319, 0.255646, 0.258875, 0.255221, 0.253184, 0.255643, 0.256405, 0.253959, 0.253747 | 0.253184 | 0.255221 | 0.258875 | 2.649e-06 |
| sort_map | 3200000 | rust | 0.257455, 0.256877, 0.255319, 0.260518, 0.256437, 0.253763, 0.254149, 0.259620, 0.258820 | 0.253763 | 0.256877 | 0.260518 | 4.947e-06 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.006862 | 0.007012 | 0.000150 | +2.19% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024572 | 0.025056 | 0.000484 | +1.97% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.097569 | 0.097487 | -0.000082 | -0.08% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001571 | 0.001555 | -0.000016 | -1.02% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003258 | 0.003166 | -0.000092 | -2.82% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.010030 | 0.010020 | -0.000010 | -0.10% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.005387 | 0.005393 | 0.000006 | +0.11% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.018521 | 0.018653 | 0.000132 | +0.71% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.073055 | 0.073239 | 0.000184 | +0.25% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.005917 | 0.005879 | -0.000038 | -0.64% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.021589 | 0.021922 | 0.000333 | +1.54% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087367 | 0.087742 | 0.000375 | +0.43% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008548 | 0.008488 | -0.000060 | -0.70% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.038262 | 0.038785 | 0.000523 | +1.37% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.196729 | 0.197249 | 0.000520 | +0.26% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.57x; 64000000->256000000: 3.89x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.04x; 4096->16384: 3.16x. Linear in visited directory entries and files: raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) plus one `statPathInto` pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.46x; 400000->1600000: 3.93x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.73x; 2000000->8000000: 4.00x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.57x; 800000->3200000: 5.09x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251500 | 251508 | 251768 | 251768 | 252368 |
| dir_walk | 16384 | 18776 | 18776 | 18776 | 18776 | 18776 |
| json_filter | 1600000 | 107296 | 107296 | 107796 | 107792 | 108136 |
| expr_interp | 8000000 | 501440 | 501504 | 502064 | 501764 | 502368 |
| sort_map | 3200000 | 26508 | 26504 | 26764 | 27060 | 27300 |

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

No phase-2 tool (`bdu`, `bfd`, `bjq`, `bgrep`) is implemented. These are pre-tool candidate benchmark workloads under the named-tool-need rule, not phase-2 comparison results and not claims of completed tools.

The corpus, protocol, runner, and five workload source directories are the current benchmark record inputs. No finding closure is asserted by this runner.

## Instrument limits

- Timing includes process start and cannot separate generation, parsing, scanning, or transformation phases, nor user from system time.
- The empty-process floor is an empty C process under the same timing instrument; smallest rows can be floor-influenced.
- Peak RSS includes loader/runtime and has no phase attribution.
- `dir_walk` is filesystem and page-cache sensitive. Timed runs are warm after the warm-up, and include raw directory iteration (`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/`close`) and `statPathInto` calls. The current `benchmarks/workloads/dir_walk/dir_walk.talma` source uses `statPathInto` with a 32-byte caller buffer; the historical `F008`/`F029` observation recorded one 48-byte `Stat` cell per `statPath` call, and this workload does not close `F008` or `F029`.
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
| T-W1 | semi-met | literal_search, 256000000 buffer bytes | 0.097487 | 1.06x | 0.49x |
| T-W2 | semi-met | dir_walk, 16384 generated files | 0.010020 | 1.03x | 0.90x |
| T-W3 | not met | json_filter, 1600000 JSON records | 0.073239 | 1.04x | 1.47x |
| T-W4 | beat both | expr_interp, 8000000 8-instruction groups | 0.087742 | 0.96x | 0.89x |
| T-W5 | beat both | sort_map, 3200000 i64 elements | 0.197249 | 0.77x | 0.77x |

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

### Quiet-host workload session

The passing quiet-host parent/child session stored in `## Workloads` reports
`dir_walk` at 16384 files with parent median 0.010030 s, child median 0.010020
s, delta -0.000010 s, relative -0.10%, and equal parent/child output sha256
`05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c`. Strict
child-below-parent ordering holds at 16384, so no repeat session was run. The
failed unoptimized session record, preserved at
`/tmp/talma-dir-walk-session1-BENCHMARKS.md`, reported `dir_walk` at 16384 with
parent median 0.009902 s, child median 0.011497 s, delta +0.001595 s, relative
+16.11%, and the same output sha256.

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
