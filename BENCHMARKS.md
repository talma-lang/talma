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
| literal_search | 256000000 (buffer bytes) | 0.105984 | 0.236149 | 0.096230 | 0.207540 | 0.45x | 1.10x | 0.51x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.013478 | 0.010818 | 0.012421 | 0.013795 | 1.25x | 1.09x | 0.98x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.075377 | 0.250701 | 0.072956 | 0.052012 | 0.30x | 1.03x | 1.45x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.090139 | 0.170950 | 0.094336 | 0.101886 | 0.53x | 0.96x | 0.88x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.248798 | 0.458210 | 0.310938 | 0.321676 | 0.54x | 0.80x | 0.77x | byte-equal (`cmp` exit 0) |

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
| instrument floor | 0.000585 s (empty C process, best of 9) |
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
| 16000000 | 0.007084 | 0.007668 | 0.008123 | 8.615e-08 | 0.015130 | 0.015416 | 0.016387 | 1.173e-07 | 0.007140 | 0.007351 | 0.007994 | 6.857e-08 | 0.013782 | 0.014327 | 0.014606 | 5.706e-08 | 0.50x | 1.04x | 0.54x |
| 64000000 | 0.025013 | 0.025717 | 0.029753 | 1.970e-06 | 0.056740 | 0.057308 | 0.059164 | 8.514e-07 | 0.023654 | 0.025178 | 0.027598 | 1.213e-06 | 0.052670 | 0.053807 | 0.054815 | 5.011e-07 | 0.45x | 1.02x | 0.48x |
| 256000000 | 0.099721 | 0.105984 | 0.110756 | 1.061e-05 | 0.228854 | 0.236149 | 0.242033 | 1.401e-05 | 0.094921 | 0.096230 | 0.098418 | 1.312e-06 | 0.205108 | 0.207540 | 0.213560 | 9.876e-06 | 0.45x | 1.10x | 0.51x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001506 | 0.001586 | 0.001890 | 2.023e-08 | 0.001248 | 0.001313 | 0.001651 | 2.128e-08 | 0.001245 | 0.001275 | 0.001376 | 1.684e-09 | 0.001449 | 0.001619 | 0.001841 | 1.764e-08 | 1.21x | 1.24x | 0.98x |
| 4096 | 0.003259 | 0.003325 | 0.003850 | 4.199e-08 | 0.003166 | 0.003234 | 0.003510 | 1.114e-08 | 0.003191 | 0.003366 | 0.003833 | 3.752e-08 | 0.003741 | 0.004520 | 0.005958 | 4.437e-07 | 1.03x | 0.99x | 0.74x |
| 16384 | 0.010546 | 0.013478 | 0.015891 | 2.331e-06 | 0.010186 | 0.010818 | 0.014333 | 2.615e-06 | 0.009746 | 0.012421 | 0.015784 | 3.066e-06 | 0.011582 | 0.013795 | 0.017319 | 3.610e-06 | 1.25x | 1.09x | 0.98x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.005275 | 0.005472 | 0.006242 | 9.295e-08 | 0.016248 | 0.016621 | 0.017167 | 9.317e-08 | 0.005114 | 0.005423 | 0.006288 | 1.025e-07 | 0.003795 | 0.003993 | 0.004484 | 4.705e-08 | 0.33x | 1.01x | 1.37x |
| 400000 | 0.018693 | 0.019375 | 0.022058 | 1.159e-06 | 0.062687 | 0.063945 | 0.065686 | 9.990e-07 | 0.018436 | 0.018690 | 0.019598 | 1.089e-07 | 0.013156 | 0.013685 | 0.015567 | 4.953e-07 | 0.30x | 1.04x | 1.42x |
| 1600000 | 0.074737 | 0.075377 | 0.078277 | 1.080e-06 | 0.247567 | 0.250701 | 0.261617 | 1.561e-05 | 0.072231 | 0.072956 | 0.073822 | 3.385e-07 | 0.051414 | 0.052012 | 0.061471 | 8.839e-06 | 0.30x | 1.03x | 1.45x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005863 | 0.006135 | 0.006424 | 3.587e-08 | 0.011360 | 0.012045 | 0.014358 | 1.266e-06 | 0.006505 | 0.006980 | 0.007211 | 5.800e-08 | 0.007257 | 0.007611 | 0.008065 | 8.003e-08 | 0.51x | 0.88x | 0.81x |
| 2000000 | 0.022527 | 0.023108 | 0.024861 | 5.256e-07 | 0.043610 | 0.045018 | 0.069457 | 1.008e-04 | 0.022734 | 0.024611 | 0.028506 | 2.562e-06 | 0.025147 | 0.026575 | 0.028289 | 7.852e-07 | 0.51x | 0.94x | 0.87x |
| 8000000 | 0.088551 | 0.090139 | 0.094784 | 3.389e-06 | 0.167791 | 0.170950 | 0.178428 | 8.023e-06 | 0.093104 | 0.094336 | 0.101280 | 9.627e-06 | 0.099925 | 0.101886 | 0.105313 | 3.179e-06 | 0.53x | 0.96x | 0.88x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008361 | 0.008758 | 0.013004 | 1.888e-06 | 0.020638 | 0.021945 | 0.023948 | 1.033e-06 | 0.013564 | 0.013758 | 0.014172 | 2.759e-08 | 0.013343 | 0.013667 | 0.014048 | 4.612e-08 | 0.40x | 0.64x | 0.64x |
| 800000 | 0.037693 | 0.039907 | 0.045782 | 5.131e-06 | 0.088338 | 0.088509 | 0.091731 | 1.027e-06 | 0.057680 | 0.058116 | 0.058979 | 1.421e-07 | 0.057701 | 0.058583 | 0.058935 | 1.796e-07 | 0.45x | 0.69x | 0.68x |
| 3200000 | 0.237463 | 0.248798 | 0.271887 | 1.268e-04 | 0.437493 | 0.458210 | 0.578883 | 2.235e-03 | 0.266013 | 0.310938 | 0.337268 | 4.033e-04 | 0.298239 | 0.321676 | 0.370751 | 5.457e-04 | 0.54x | 0.80x | 0.77x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000637, 0.000655, 0.000606, 0.000624, 0.000618, 0.000589, 0.000585, 0.000606, 0.001018 | 0.000585 | 0.000618 | 0.001018 | 1.648e-08 |
| literal_search | 16000000 | talma | 0.007885, 0.007626, 0.007672, 0.008067, 0.008123, 0.007660, 0.007668, 0.007084, 0.007502 | 0.007084 | 0.007668 | 0.008123 | 8.615e-08 |
| literal_search | 16000000 | talma-parent | 0.007190, 0.006953, 0.006892, 0.006959, 0.007073, 0.006700, 0.006972, 0.006869, 0.007926 | 0.006700 | 0.006959 | 0.007926 | 1.101e-07 |
| literal_search | 16000000 | c0 | 0.015423, 0.016387, 0.015300, 0.015304, 0.015130, 0.015416, 0.015543, 0.015625, 0.015348 | 0.015130 | 0.015416 | 0.016387 | 1.173e-07 |
| literal_search | 16000000 | c2 | 0.007994, 0.007174, 0.007560, 0.007655, 0.007312, 0.007336, 0.007140, 0.007351, 0.007686 | 0.007140 | 0.007351 | 0.007994 | 6.857e-08 |
| literal_search | 16000000 | rust | 0.014349, 0.013782, 0.014107, 0.014048, 0.014327, 0.014443, 0.014606, 0.014487, 0.014282 | 0.013782 | 0.014327 | 0.014606 | 5.706e-08 |
| literal_search | 64000000 | talma | 0.025717, 0.029753, 0.026120, 0.027404, 0.025145, 0.025475, 0.025994, 0.025611, 0.025013 | 0.025013 | 0.025717 | 0.029753 | 1.970e-06 |
| literal_search | 64000000 | talma-parent | 0.024782, 0.024663, 0.025463, 0.024668, 0.024810, 0.024634, 0.025360, 0.025703, 0.026621 | 0.024634 | 0.024810 | 0.026621 | 3.983e-07 |
| literal_search | 64000000 | c0 | 0.056740, 0.059164, 0.057002, 0.057068, 0.057308, 0.057063, 0.057577, 0.059111, 0.058784 | 0.056740 | 0.057308 | 0.059164 | 8.514e-07 |
| literal_search | 64000000 | c2 | 0.025020, 0.023654, 0.026131, 0.027598, 0.026529, 0.025793, 0.024692, 0.024739, 0.025178 | 0.023654 | 0.025178 | 0.027598 | 1.213e-06 |
| literal_search | 64000000 | rust | 0.054788, 0.053819, 0.053807, 0.053728, 0.052670, 0.053029, 0.054604, 0.053622, 0.054815 | 0.052670 | 0.053807 | 0.054815 | 5.011e-07 |
| literal_search | 256000000 | talma | 0.105984, 0.110756, 0.108502, 0.105016, 0.104045, 0.106912, 0.102361, 0.108940, 0.099721 | 0.099721 | 0.105984 | 0.110756 | 1.061e-05 |
| literal_search | 256000000 | talma-parent | 0.097088, 0.106859, 0.103947, 0.100807, 0.111179, 0.102026, 0.104709, 0.105075, 0.102515 | 0.097088 | 0.103947 | 0.111179 | 1.390e-05 |
| literal_search | 256000000 | c0 | 0.235939, 0.236149, 0.242033, 0.232206, 0.236741, 0.236464, 0.237311, 0.230691, 0.228854 | 0.228854 | 0.236149 | 0.242033 | 1.401e-05 |
| literal_search | 256000000 | c2 | 0.096230, 0.095449, 0.097586, 0.098418, 0.095353, 0.097294, 0.094921, 0.097576, 0.096063 | 0.094921 | 0.096230 | 0.098418 | 1.312e-06 |
| literal_search | 256000000 | rust | 0.212740, 0.213560, 0.211567, 0.211159, 0.207540, 0.205192, 0.207269, 0.205108, 0.206148 | 0.205108 | 0.207540 | 0.213560 | 9.876e-06 |
| dir_walk | 1024 | talma | 0.001890, 0.001617, 0.001887, 0.001506, 0.001783, 0.001525, 0.001586, 0.001586, 0.001572 | 0.001506 | 0.001586 | 0.001890 | 2.023e-08 |
| dir_walk | 1024 | talma-parent | 0.001512, 0.001740, 0.001363, 0.001347, 0.001278, 0.001292, 0.001462, 0.001599, 0.001662 | 0.001278 | 0.001462 | 0.001740 | 2.481e-08 |
| dir_walk | 1024 | c0 | 0.001465, 0.001594, 0.001651, 0.001510, 0.001308, 0.001273, 0.001248, 0.001261, 0.001313 | 0.001248 | 0.001313 | 0.001651 | 2.128e-08 |
| dir_walk | 1024 | c2 | 0.001249, 0.001260, 0.001245, 0.001249, 0.001329, 0.001275, 0.001279, 0.001376, 0.001288 | 0.001245 | 0.001275 | 0.001376 | 1.684e-09 |
| dir_walk | 1024 | rust | 0.001486, 0.001747, 0.001841, 0.001693, 0.001449, 0.001548, 0.001619, 0.001453, 0.001711 | 0.001449 | 0.001619 | 0.001841 | 1.764e-08 |
| dir_walk | 4096 | talma | 0.003850, 0.003325, 0.003259, 0.003307, 0.003263, 0.003289, 0.003350, 0.003734, 0.003423 | 0.003259 | 0.003325 | 0.003850 | 4.199e-08 |
| dir_walk | 4096 | talma-parent | 0.003378, 0.003273, 0.003229, 0.003282, 0.003276, 0.003452, 0.003735, 0.003209, 0.003315 | 0.003209 | 0.003282 | 0.003735 | 2.347e-08 |
| dir_walk | 4096 | c0 | 0.003166, 0.003208, 0.003257, 0.003277, 0.003234, 0.003510, 0.003233, 0.003419, 0.003209 | 0.003166 | 0.003234 | 0.003510 | 1.114e-08 |
| dir_walk | 4096 | c2 | 0.003191, 0.003191, 0.003366, 0.003423, 0.003503, 0.003612, 0.003343, 0.003833, 0.003322 | 0.003191 | 0.003366 | 0.003833 | 3.752e-08 |
| dir_walk | 4096 | rust | 0.005958, 0.004772, 0.004186, 0.004300, 0.005246, 0.004520, 0.003773, 0.003741, 0.004727 | 0.003741 | 0.004520 | 0.005958 | 4.437e-07 |
| dir_walk | 16384 | talma | 0.015891, 0.014914, 0.014270, 0.013478, 0.013507, 0.013243, 0.013236, 0.011526, 0.010546 | 0.010546 | 0.013478 | 0.015891 | 2.331e-06 |
| dir_walk | 16384 | talma-parent | 0.012777, 0.013781, 0.015287, 0.014013, 0.010508, 0.010632, 0.014439, 0.010495, 0.014750 | 0.010495 | 0.013781 | 0.015287 | 3.348e-06 |
| dir_walk | 16384 | c0 | 0.010803, 0.010454, 0.013324, 0.010818, 0.010421, 0.014333, 0.012505, 0.014274, 0.010186 | 0.010186 | 0.010818 | 0.014333 | 2.615e-06 |
| dir_walk | 16384 | c2 | 0.015784, 0.013039, 0.010210, 0.012672, 0.013978, 0.009746, 0.011411, 0.011782, 0.012421 | 0.009746 | 0.012421 | 0.015784 | 3.066e-06 |
| dir_walk | 16384 | rust | 0.013652, 0.011582, 0.011720, 0.013739, 0.014892, 0.016607, 0.015944, 0.017319, 0.013795 | 0.011582 | 0.013795 | 0.017319 | 3.610e-06 |
| json_filter | 100000 | talma | 0.005275, 0.005334, 0.005400, 0.005472, 0.005436, 0.005766, 0.005959, 0.005712, 0.006242 | 0.005275 | 0.005472 | 0.006242 | 9.295e-08 |
| json_filter | 100000 | talma-parent | 0.005317, 0.005330, 0.005681, 0.005679, 0.005663, 0.005201, 0.005243, 0.005599, 0.005661 | 0.005201 | 0.005599 | 0.005681 | 3.813e-08 |
| json_filter | 100000 | c0 | 0.016621, 0.016445, 0.016455, 0.016347, 0.017135, 0.016698, 0.016248, 0.017167, 0.016621 | 0.016248 | 0.016621 | 0.017167 | 9.317e-08 |
| json_filter | 100000 | c2 | 0.005354, 0.005439, 0.005372, 0.005448, 0.006288, 0.005404, 0.005114, 0.005423, 0.005809 | 0.005114 | 0.005423 | 0.006288 | 1.025e-07 |
| json_filter | 100000 | rust | 0.003961, 0.004018, 0.004357, 0.003996, 0.003832, 0.004484, 0.003795, 0.003993, 0.003932 | 0.003795 | 0.003993 | 0.004484 | 4.705e-08 |
| json_filter | 400000 | talma | 0.018693, 0.019379, 0.018830, 0.018879, 0.019433, 0.019088, 0.021042, 0.022058, 0.019375 | 0.018693 | 0.019375 | 0.022058 | 1.159e-06 |
| json_filter | 400000 | talma-parent | 0.018933, 0.019024, 0.019237, 0.019660, 0.019140, 0.019514, 0.019770, 0.020061, 0.019489 | 0.018933 | 0.019489 | 0.020061 | 1.234e-07 |
| json_filter | 400000 | c0 | 0.062687, 0.062725, 0.064544, 0.064672, 0.064307, 0.063945, 0.063028, 0.065686, 0.062873 | 0.062687 | 0.063945 | 0.065686 | 9.990e-07 |
| json_filter | 400000 | c2 | 0.018772, 0.018585, 0.018568, 0.018690, 0.018436, 0.018979, 0.018609, 0.018971, 0.019598 | 0.018436 | 0.018690 | 0.019598 | 1.089e-07 |
| json_filter | 400000 | rust | 0.013685, 0.013156, 0.013432, 0.013438, 0.013618, 0.014109, 0.014176, 0.015567, 0.014607 | 0.013156 | 0.013685 | 0.015567 | 4.953e-07 |
| json_filter | 1600000 | talma | 0.075837, 0.075304, 0.075004, 0.074885, 0.075377, 0.075433, 0.076508, 0.074737, 0.078277 | 0.074737 | 0.075377 | 0.078277 | 1.080e-06 |
| json_filter | 1600000 | talma-parent | 0.075224, 0.075874, 0.074987, 0.078613, 0.075689, 0.075338, 0.075928, 0.075523, 0.081013 | 0.074987 | 0.075689 | 0.081013 | 3.602e-06 |
| json_filter | 1600000 | c0 | 0.248396, 0.250701, 0.251009, 0.247567, 0.251213, 0.249799, 0.248240, 0.261617, 0.251299 | 0.247567 | 0.250701 | 0.261617 | 1.561e-05 |
| json_filter | 1600000 | c2 | 0.072527, 0.072242, 0.073641, 0.073564, 0.072231, 0.073153, 0.072509, 0.072956, 0.073822 | 0.072231 | 0.072956 | 0.073822 | 3.385e-07 |
| json_filter | 1600000 | rust | 0.053094, 0.051414, 0.051728, 0.051602, 0.051839, 0.061471, 0.053096, 0.053248, 0.052012 | 0.051414 | 0.052012 | 0.061471 | 8.839e-06 |
| expr_interp | 500000 | talma | 0.006387, 0.006353, 0.006076, 0.006424, 0.005863, 0.006000, 0.006097, 0.006135, 0.006377 | 0.005863 | 0.006135 | 0.006424 | 3.587e-08 |
| expr_interp | 500000 | talma-parent | 0.007025, 0.006551, 0.006208, 0.006822, 0.005937, 0.005909, 0.006452, 0.005995, 0.005807 | 0.005807 | 0.006208 | 0.007025 | 1.682e-07 |
| expr_interp | 500000 | c0 | 0.011401, 0.011360, 0.011722, 0.012557, 0.014358, 0.013541, 0.014203, 0.012045, 0.011693 | 0.011360 | 0.012045 | 0.014358 | 1.266e-06 |
| expr_interp | 500000 | c2 | 0.007211, 0.006792, 0.006505, 0.006980, 0.007144, 0.006767, 0.006554, 0.007105, 0.007011 | 0.006505 | 0.006980 | 0.007211 | 5.800e-08 |
| expr_interp | 500000 | rust | 0.007611, 0.008022, 0.008065, 0.007644, 0.007929, 0.007257, 0.007481, 0.007279, 0.007552 | 0.007257 | 0.007611 | 0.008065 | 8.003e-08 |
| expr_interp | 2000000 | talma | 0.024462, 0.023002, 0.024861, 0.023108, 0.023606, 0.022527, 0.023351, 0.023060, 0.022846 | 0.022527 | 0.023108 | 0.024861 | 5.256e-07 |
| expr_interp | 2000000 | talma-parent | 0.023500, 0.022766, 0.023253, 0.023146, 0.022794, 0.023699, 0.023085, 0.023273, 0.023074 | 0.022766 | 0.023146 | 0.023699 | 8.083e-08 |
| expr_interp | 2000000 | c0 | 0.069072, 0.069457, 0.051509, 0.055237, 0.045018, 0.044913, 0.043888, 0.043901, 0.043610 | 0.043610 | 0.045018 | 0.069457 | 1.008e-04 |
| expr_interp | 2000000 | c2 | 0.022734, 0.024611, 0.028506, 0.025809, 0.025160, 0.024936, 0.023986, 0.024242, 0.023103 | 0.022734 | 0.024611 | 0.028506 | 2.562e-06 |
| expr_interp | 2000000 | rust | 0.025147, 0.028289, 0.025931, 0.025971, 0.026695, 0.027413, 0.025809, 0.026575, 0.026781 | 0.025147 | 0.026575 | 0.028289 | 7.852e-07 |
| expr_interp | 8000000 | talma | 0.091133, 0.088671, 0.090466, 0.094784, 0.088979, 0.090139, 0.088551, 0.091451, 0.089330 | 0.088551 | 0.090139 | 0.094784 | 3.389e-06 |
| expr_interp | 8000000 | talma-parent | 0.090613, 0.087658, 0.089438, 0.090296, 0.088250, 0.088535, 0.089701, 0.089080, 0.093475 | 0.087658 | 0.089438 | 0.093475 | 2.613e-06 |
| expr_interp | 8000000 | c0 | 0.178428, 0.172645, 0.170950, 0.172933, 0.170174, 0.167791, 0.169827, 0.170111, 0.172270 | 0.167791 | 0.170950 | 0.178428 | 8.023e-06 |
| expr_interp | 8000000 | c2 | 0.093843, 0.093213, 0.096746, 0.101280, 0.098116, 0.100817, 0.093350, 0.093104, 0.094336 | 0.093104 | 0.094336 | 0.101280 | 9.627e-06 |
| expr_interp | 8000000 | rust | 0.101321, 0.099925, 0.105313, 0.102889, 0.101886, 0.100471, 0.105251, 0.101807, 0.101958 | 0.099925 | 0.101886 | 0.105313 | 3.179e-06 |
| sort_map | 200000 | talma | 0.008758, 0.008621, 0.013004, 0.008534, 0.008361, 0.009667, 0.008385, 0.009329, 0.009027 | 0.008361 | 0.008758 | 0.013004 | 1.888e-06 |
| sort_map | 200000 | talma-parent | 0.008477, 0.008608, 0.009386, 0.008690, 0.008746, 0.008555, 0.008447, 0.008424, 0.009316 | 0.008424 | 0.008608 | 0.009386 | 1.176e-07 |
| sort_map | 200000 | c0 | 0.020757, 0.021945, 0.022073, 0.023948, 0.022559, 0.021374, 0.020640, 0.022037, 0.020638 | 0.020638 | 0.021945 | 0.023948 | 1.033e-06 |
| sort_map | 200000 | c2 | 0.013791, 0.013754, 0.013564, 0.013758, 0.013764, 0.013886, 0.014172, 0.013743, 0.013596 | 0.013564 | 0.013758 | 0.014172 | 2.759e-08 |
| sort_map | 200000 | rust | 0.013729, 0.013599, 0.013726, 0.013575, 0.013343, 0.013460, 0.013989, 0.013667, 0.014048 | 0.013343 | 0.013667 | 0.014048 | 4.612e-08 |
| sort_map | 800000 | talma | 0.039907, 0.038094, 0.040151, 0.037693, 0.039490, 0.041758, 0.045782, 0.039071, 0.040104 | 0.037693 | 0.039907 | 0.045782 | 5.131e-06 |
| sort_map | 800000 | talma-parent | 0.039938, 0.037108, 0.037118, 0.036972, 0.037143, 0.036519, 0.038869, 0.036982, 0.035982 | 0.035982 | 0.037108 | 0.039938 | 1.331e-06 |
| sort_map | 800000 | c0 | 0.088953, 0.088509, 0.088469, 0.088718, 0.088349, 0.088454, 0.088711, 0.091731, 0.088338 | 0.088338 | 0.088509 | 0.091731 | 1.027e-06 |
| sort_map | 800000 | c2 | 0.058156, 0.057913, 0.057937, 0.058370, 0.058427, 0.057772, 0.057680, 0.058979, 0.058116 | 0.057680 | 0.058116 | 0.058979 | 1.421e-07 |
| sort_map | 800000 | rust | 0.057701, 0.058935, 0.058670, 0.057901, 0.058723, 0.058583, 0.057874, 0.058281, 0.058711 | 0.057701 | 0.058583 | 0.058935 | 1.796e-07 |
| sort_map | 3200000 | talma | 0.248798, 0.247132, 0.237463, 0.271887, 0.264270, 0.262483, 0.255968, 0.239824, 0.243229 | 0.237463 | 0.248798 | 0.271887 | 1.268e-04 |
| sort_map | 3200000 | talma-parent | 0.258849, 0.225161, 0.250498, 0.218537, 0.251915, 0.335478, 0.359904, 0.372089, 0.273354 | 0.218537 | 0.258849 | 0.372089 | 2.978e-03 |
| sort_map | 3200000 | c0 | 0.454551, 0.487116, 0.458046, 0.458210, 0.578883, 0.557696, 0.471043, 0.450326, 0.437493 | 0.437493 | 0.458210 | 0.578883 | 2.235e-03 |
| sort_map | 3200000 | c2 | 0.266013, 0.289132, 0.323410, 0.310938, 0.326114, 0.306534, 0.300874, 0.337268, 0.313245 | 0.266013 | 0.310938 | 0.337268 | 4.033e-04 |
| sort_map | 3200000 | rust | 0.321676, 0.312442, 0.327977, 0.361586, 0.326124, 0.304972, 0.311063, 0.298239, 0.370751 | 0.298239 | 0.321676 | 0.370751 | 5.457e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.006959 | 0.007668 | 0.000709 | +10.19% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.024810 | 0.025717 | 0.000907 | +3.66% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.103947 | 0.105984 | 0.002037 | +1.96% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001462 | 0.001586 | 0.000124 | +8.48% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003282 | 0.003325 | 0.000043 | +1.31% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.013781 | 0.013478 | -0.000303 | -2.20% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.005599 | 0.005472 | -0.000127 | -2.27% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.019489 | 0.019375 | -0.000114 | -0.58% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.075689 | 0.075377 | -0.000312 | -0.41% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006208 | 0.006135 | -0.000073 | -1.18% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.023146 | 0.023108 | -0.000038 | -0.16% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.089438 | 0.090139 | 0.000701 | +0.78% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008608 | 0.008758 | 0.000150 | +1.74% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.037108 | 0.039907 | 0.002799 | +7.54% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.258849 | 0.248798 | -0.010051 | -3.88% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.35x; 64000000->256000000: 4.12x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.10x; 4096->16384: 4.05x. Linear in visited directory entries and files: one opendir/readdir/stat pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.54x; 400000->1600000: 3.89x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.77x; 2000000->8000000: 3.90x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.56x; 800000->3200000: 6.23x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251436 | 251448 | 251756 | 251744 | 252064 |
| dir_walk | 16384 | 18844 | 18844 | 18844 | 18844 | 18648 |
| json_filter | 1600000 | 107236 | 107180 | 107560 | 107544 | 108120 |
| expr_interp | 8000000 | 501436 | 501508 | 501764 | 501768 | 502308 |
| sort_map | 3200000 | 26444 | 26440 | 26764 | 26764 | 27364 |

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
