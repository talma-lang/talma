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
| literal_search | 256000000 (buffer bytes) | 0.097076 | 0.231065 | 0.091014 | 0.199346 | 0.42x | 1.07x | 0.49x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.010000 | 0.009814 | 0.009538 | 0.011226 | 1.02x | 1.05x | 0.89x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.072858 | 0.242963 | 0.070865 | 0.049973 | 0.30x | 1.03x | 1.46x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.088061 | 0.168624 | 0.090652 | 0.098816 | 0.52x | 0.97x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.230984 | 0.435809 | 0.267584 | 0.273914 | 0.53x | 0.86x | 0.84x | byte-equal (`cmp` exit 0) |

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
| stdlib tree sha256 | `6c285ab9913b2370c0585e2ae489ffa35025b9b39573d7b74c08fff03f490254` |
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
| instrument floor | 0.000560 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |
| parent seed | `/tmp/literal-vector-fill-i1PdKd/parent/current/frozen.clif` (1569191 bytes, sha256 `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`) |
| parent assembler | `/tmp/literal-vector-fill-i1PdKd/parent/assembler/target/release/talma_assembler` |
| parent stdlib root | `/tmp/literal-vector-fill-i1PdKd/parent/stdlib/lib` |
| parent stdlib tree sha256 | `6c285ab9913b2370c0585e2ae489ffa35025b9b39573d7b74c08fff03f490254` |
| parent workload root | `/tmp/literal-vector-fill-i1PdKd/parent/benchmarks/workloads` |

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
| literal_search | parent | `/tmp/literal-vector-fill-i1PdKd/parent/benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| literal_search | child | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` |
| dir_walk | parent | `/tmp/literal-vector-fill-i1PdKd/parent/benchmarks/workloads/dir_walk/dir_walk.talma` | `17cef1e03c41c9f91674e5adda140e0054504b9add2567052a3e38f08f6867b2` |
| dir_walk | child | `benchmarks/workloads/dir_walk/dir_walk.talma` | `17cef1e03c41c9f91674e5adda140e0054504b9add2567052a3e38f08f6867b2` |
| json_filter | parent | `/tmp/literal-vector-fill-i1PdKd/parent/benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| json_filter | child | `benchmarks/workloads/json_filter/json_filter.talma` | `4b9df06d786f9372aa7d2150fcc24d445952e285d05f6e57ad80109d8abe23a8` |
| expr_interp | parent | `/tmp/literal-vector-fill-i1PdKd/parent/benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| expr_interp | child | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` |
| sort_map | parent | `/tmp/literal-vector-fill-i1PdKd/parent/benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |
| sort_map | child | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, maximum, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.006214 | 0.006739 | 0.007261 | 9.813e-08 | 0.014867 | 0.015155 | 0.015456 | 3.210e-08 | 0.006098 | 0.006351 | 0.006806 | 3.379e-08 | 0.013215 | 0.013289 | 0.013896 | 3.743e-08 | 0.44x | 1.06x | 0.51x |
| 64000000 | 0.023803 | 0.024733 | 0.025467 | 3.037e-07 | 0.056467 | 0.057187 | 0.059397 | 6.786e-07 | 0.022635 | 0.023624 | 0.025125 | 5.116e-07 | 0.050130 | 0.051214 | 0.052266 | 5.015e-07 | 0.43x | 1.05x | 0.48x |
| 256000000 | 0.094690 | 0.097076 | 0.101844 | 4.002e-06 | 0.222380 | 0.231065 | 0.232341 | 1.579e-05 | 0.090456 | 0.091014 | 0.092078 | 1.829e-07 | 0.198530 | 0.199346 | 0.200416 | 4.613e-07 | 0.42x | 1.07x | 0.49x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001567 | 0.001777 | 0.001845 | 1.334e-08 | 0.001509 | 0.001516 | 0.001591 | 5.814e-10 | 0.001467 | 0.001520 | 0.001624 | 2.156e-09 | 0.001699 | 0.001721 | 0.001963 | 6.573e-09 | 1.17x | 1.17x | 1.03x |
| 4096 | 0.003184 | 0.003217 | 0.004156 | 8.519e-08 | 0.003136 | 0.003162 | 0.003374 | 5.004e-09 | 0.003021 | 0.003145 | 0.003382 | 1.098e-08 | 0.003600 | 0.003627 | 0.003749 | 2.297e-09 | 1.02x | 1.02x | 0.89x |
| 16384 | 0.009715 | 0.010000 | 0.013990 | 1.664e-06 | 0.009599 | 0.009814 | 0.010822 | 1.481e-07 | 0.009419 | 0.009538 | 0.012063 | 6.885e-07 | 0.011065 | 0.011226 | 0.013030 | 3.762e-07 | 1.02x | 1.05x | 0.89x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.005172 | 0.005304 | 0.005618 | 1.938e-08 | 0.015759 | 0.015928 | 0.016274 | 2.087e-08 | 0.005037 | 0.005085 | 0.005239 | 4.647e-09 | 0.003735 | 0.003863 | 0.004143 | 1.478e-08 | 0.33x | 1.04x | 1.37x |
| 400000 | 0.018449 | 0.018622 | 0.019105 | 3.609e-08 | 0.060705 | 0.061339 | 0.062460 | 2.897e-07 | 0.017673 | 0.017957 | 0.018741 | 9.264e-08 | 0.012710 | 0.012916 | 0.013160 | 2.406e-08 | 0.30x | 1.04x | 1.44x |
| 1600000 | 0.072023 | 0.072858 | 0.074373 | 6.493e-07 | 0.241459 | 0.242963 | 0.246594 | 1.978e-06 | 0.070299 | 0.070865 | 0.072864 | 6.246e-07 | 0.049449 | 0.049973 | 0.051689 | 5.208e-07 | 0.30x | 1.03x | 1.46x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005698 | 0.006024 | 0.006471 | 6.783e-08 | 0.010901 | 0.011385 | 0.011781 | 6.845e-08 | 0.005836 | 0.006076 | 0.006703 | 8.923e-08 | 0.006444 | 0.006667 | 0.006876 | 2.634e-08 | 0.53x | 0.99x | 0.90x |
| 2000000 | 0.021096 | 0.022343 | 0.024820 | 1.088e-06 | 0.041919 | 0.042919 | 0.043669 | 4.000e-07 | 0.021886 | 0.022882 | 0.025920 | 1.276e-06 | 0.024235 | 0.025035 | 0.027345 | 8.547e-07 | 0.52x | 0.98x | 0.89x |
| 8000000 | 0.087061 | 0.088061 | 0.088367 | 1.787e-07 | 0.166355 | 0.168624 | 0.171654 | 3.492e-06 | 0.089465 | 0.090652 | 0.093377 | 1.234e-06 | 0.097097 | 0.098816 | 0.099464 | 6.155e-07 | 0.52x | 0.97x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 min | C-O2 med | C-O2 max | C-O2 var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008084 | 0.008462 | 0.009302 | 1.262e-07 | 0.019829 | 0.020946 | 0.021109 | 2.120e-07 | 0.013181 | 0.013531 | 0.014208 | 8.563e-08 | 0.013434 | 0.013769 | 0.014475 | 8.200e-08 | 0.40x | 0.63x | 0.61x |
| 800000 | 0.035649 | 0.038629 | 0.041012 | 4.607e-06 | 0.087316 | 0.088084 | 0.091206 | 2.081e-06 | 0.055550 | 0.056552 | 0.058146 | 4.532e-07 | 0.055772 | 0.056168 | 0.059197 | 9.548e-07 | 0.44x | 0.68x | 0.69x |
| 3200000 | 0.215230 | 0.230984 | 0.271595 | 3.379e-04 | 0.423030 | 0.435809 | 0.466832 | 1.865e-04 | 0.260192 | 0.267584 | 0.279728 | 3.364e-05 | 0.264696 | 0.273914 | 0.306255 | 1.626e-04 | 0.53x | 0.86x | 0.84x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Timed trials

Each row lists the nine timed process-lifecycle trials after one warm-up, followed by minimum, median, maximum, and population variance. The control row is the empty C process used for the instrument floor.

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| empty-process floor | control | control | 0.000644, 0.001083, 0.000784, 0.000784, 0.000596, 0.000571, 0.000578, 0.000560, 0.000788 | 0.000560 | 0.000644 | 0.001083 | 2.586e-08 |
| literal_search | 16000000 | talma | 0.006315, 0.007261, 0.007097, 0.006672, 0.006739, 0.006830, 0.006819, 0.006648, 0.006214 | 0.006214 | 0.006739 | 0.007261 | 9.813e-08 |
| literal_search | 16000000 | talma-parent | 0.010585, 0.011228, 0.010778, 0.011127, 0.011328, 0.011186, 0.011165, 0.010833, 0.010608 | 0.010585 | 0.011127 | 0.011328 | 7.085e-08 |
| literal_search | 16000000 | c0 | 0.015234, 0.014867, 0.015382, 0.015155, 0.015034, 0.015094, 0.015348, 0.015456, 0.015064 | 0.014867 | 0.015155 | 0.015456 | 3.210e-08 |
| literal_search | 16000000 | c2 | 0.006470, 0.006340, 0.006806, 0.006098, 0.006339, 0.006500, 0.006483, 0.006270, 0.006351 | 0.006098 | 0.006351 | 0.006806 | 3.379e-08 |
| literal_search | 16000000 | rust | 0.013283, 0.013896, 0.013289, 0.013293, 0.013287, 0.013337, 0.013275, 0.013215, 0.013353 | 0.013215 | 0.013289 | 0.013896 | 3.743e-08 |
| literal_search | 64000000 | talma | 0.024481, 0.024753, 0.024206, 0.023944, 0.025209, 0.024733, 0.025467, 0.023803, 0.025193 | 0.023803 | 0.024733 | 0.025467 | 3.037e-07 |
| literal_search | 64000000 | talma-parent | 0.041240, 0.041513, 0.040861, 0.040468, 0.043295, 0.041569, 0.041095, 0.040566, 0.040474 | 0.040468 | 0.041095 | 0.043295 | 6.896e-07 |
| literal_search | 64000000 | c0 | 0.056467, 0.057483, 0.057187, 0.057167, 0.057945, 0.057373, 0.059397, 0.056914, 0.056620 | 0.056467 | 0.057187 | 0.059397 | 6.786e-07 |
| literal_search | 64000000 | c2 | 0.023856, 0.023624, 0.023020, 0.023929, 0.025125, 0.023714, 0.022704, 0.022635, 0.023405 | 0.022635 | 0.023624 | 0.025125 | 5.116e-07 |
| literal_search | 64000000 | rust | 0.050427, 0.050130, 0.050692, 0.051790, 0.051214, 0.052266, 0.051576, 0.051292, 0.050176 | 0.050130 | 0.051214 | 0.052266 | 5.015e-07 |
| literal_search | 256000000 | talma | 0.098497, 0.097246, 0.097076, 0.095905, 0.094690, 0.097193, 0.095869, 0.101844, 0.095433 | 0.094690 | 0.097076 | 0.101844 | 4.002e-06 |
| literal_search | 256000000 | talma-parent | 0.161613, 0.161871, 0.161895, 0.164140, 0.162252, 0.161977, 0.161566, 0.161682, 0.161966 | 0.161566 | 0.161895 | 0.164140 | 5.565e-07 |
| literal_search | 256000000 | c0 | 0.231065, 0.231829, 0.232341, 0.224788, 0.231546, 0.222508, 0.222380, 0.231731, 0.230321 | 0.222380 | 0.231065 | 0.232341 | 1.579e-05 |
| literal_search | 256000000 | c2 | 0.090456, 0.090712, 0.090901, 0.091133, 0.091026, 0.091014, 0.091176, 0.092078, 0.090768 | 0.090456 | 0.091014 | 0.092078 | 1.829e-07 |
| literal_search | 256000000 | rust | 0.199346, 0.200416, 0.199746, 0.200304, 0.198848, 0.198582, 0.198530, 0.199003, 0.199941 | 0.198530 | 0.199346 | 0.200416 | 4.613e-07 |
| dir_walk | 1024 | talma | 0.001646, 0.001837, 0.001827, 0.001777, 0.001567, 0.001812, 0.001845, 0.001594, 0.001569 | 0.001567 | 0.001777 | 0.001845 | 1.334e-08 |
| dir_walk | 1024 | talma-parent | 0.001559, 0.001671, 0.001698, 0.001627, 0.001609, 0.001585, 0.001586, 0.001571, 0.001571 | 0.001559 | 0.001586 | 0.001698 | 2.064e-09 |
| dir_walk | 1024 | c0 | 0.001516, 0.001511, 0.001509, 0.001520, 0.001524, 0.001591, 0.001534, 0.001515, 0.001513 | 0.001509 | 0.001516 | 0.001591 | 5.814e-10 |
| dir_walk | 1024 | c2 | 0.001624, 0.001578, 0.001520, 0.001505, 0.001515, 0.001589, 0.001467, 0.001556, 0.001514 | 0.001467 | 0.001520 | 0.001624 | 2.156e-09 |
| dir_walk | 1024 | rust | 0.001700, 0.001699, 0.001963, 0.001775, 0.001721, 0.001708, 0.001815, 0.001756, 0.001704 | 0.001699 | 0.001721 | 0.001963 | 6.573e-09 |
| dir_walk | 4096 | talma | 0.004156, 0.003200, 0.003436, 0.003208, 0.003193, 0.003184, 0.003381, 0.003217, 0.003374 | 0.003184 | 0.003217 | 0.004156 | 8.519e-08 |
| dir_walk | 4096 | talma-parent | 0.003240, 0.003171, 0.003216, 0.003092, 0.003220, 0.003211, 0.003184, 0.003161, 0.003237 | 0.003092 | 0.003211 | 0.003240 | 1.946e-09 |
| dir_walk | 4096 | c0 | 0.003136, 0.003144, 0.003139, 0.003174, 0.003162, 0.003146, 0.003185, 0.003216, 0.003374 | 0.003136 | 0.003162 | 0.003374 | 5.004e-09 |
| dir_walk | 4096 | c2 | 0.003145, 0.003172, 0.003127, 0.003382, 0.003215, 0.003142, 0.003330, 0.003120, 0.003021 | 0.003021 | 0.003145 | 0.003382 | 1.098e-08 |
| dir_walk | 4096 | rust | 0.003600, 0.003627, 0.003680, 0.003618, 0.003602, 0.003705, 0.003660, 0.003749, 0.003627 | 0.003600 | 0.003627 | 0.003749 | 2.297e-09 |
| dir_walk | 16384 | talma | 0.013990, 0.010000, 0.010417, 0.011137, 0.009849, 0.009841, 0.010096, 0.009715, 0.009787 | 0.009715 | 0.010000 | 0.013990 | 1.664e-06 |
| dir_walk | 16384 | talma-parent | 0.009644, 0.010823, 0.010046, 0.009736, 0.009830, 0.009771, 0.009870, 0.009852, 0.010099 | 0.009644 | 0.009852 | 0.010823 | 1.104e-07 |
| dir_walk | 16384 | c0 | 0.009814, 0.009631, 0.009599, 0.010822, 0.009649, 0.009677, 0.010014, 0.010290, 0.010163 | 0.009599 | 0.009814 | 0.010822 | 1.481e-07 |
| dir_walk | 16384 | c2 | 0.009499, 0.009847, 0.009538, 0.012063, 0.009428, 0.009457, 0.010699, 0.009419, 0.010067 | 0.009419 | 0.009538 | 0.012063 | 6.885e-07 |
| dir_walk | 16384 | rust | 0.012076, 0.011065, 0.011271, 0.013030, 0.011147, 0.011199, 0.011634, 0.011088, 0.011226 | 0.011065 | 0.011226 | 0.013030 | 3.762e-07 |
| json_filter | 100000 | talma | 0.005304, 0.005237, 0.005306, 0.005618, 0.005172, 0.005260, 0.005559, 0.005300, 0.005348 | 0.005172 | 0.005304 | 0.005618 | 1.938e-08 |
| json_filter | 100000 | talma-parent | 0.005240, 0.005155, 0.005194, 0.005248, 0.005302, 0.005273, 0.005396, 0.005370, 0.005284 | 0.005155 | 0.005273 | 0.005396 | 5.264e-09 |
| json_filter | 100000 | c0 | 0.016015, 0.015759, 0.016274, 0.015992, 0.015825, 0.016053, 0.015843, 0.015901, 0.015928 | 0.015759 | 0.015928 | 0.016274 | 2.087e-08 |
| json_filter | 100000 | c2 | 0.005066, 0.005037, 0.005193, 0.005138, 0.005186, 0.005048, 0.005239, 0.005085, 0.005082 | 0.005037 | 0.005085 | 0.005239 | 4.647e-09 |
| json_filter | 100000 | rust | 0.003855, 0.004080, 0.003735, 0.003897, 0.003863, 0.003836, 0.003842, 0.004143, 0.003972 | 0.003735 | 0.003863 | 0.004143 | 1.478e-08 |
| json_filter | 400000 | talma | 0.018684, 0.018622, 0.018526, 0.018677, 0.019105, 0.018507, 0.018814, 0.018449, 0.018538 | 0.018449 | 0.018622 | 0.019105 | 3.609e-08 |
| json_filter | 400000 | talma-parent | 0.018623, 0.018791, 0.018793, 0.018219, 0.018460, 0.018939, 0.018265, 0.019025, 0.018604 | 0.018219 | 0.018623 | 0.019025 | 7.061e-08 |
| json_filter | 400000 | c0 | 0.061169, 0.060705, 0.061750, 0.060891, 0.061339, 0.061162, 0.062460, 0.061777, 0.062046 | 0.060705 | 0.061339 | 0.062460 | 2.897e-07 |
| json_filter | 400000 | c2 | 0.018392, 0.017892, 0.017847, 0.017966, 0.017933, 0.017957, 0.018007, 0.018741, 0.017673 | 0.017673 | 0.017957 | 0.018741 | 9.264e-08 |
| json_filter | 400000 | rust | 0.012710, 0.013160, 0.012916, 0.012741, 0.012747, 0.012963, 0.013057, 0.013041, 0.012776 | 0.012710 | 0.012916 | 0.013160 | 2.406e-08 |
| json_filter | 1600000 | talma | 0.072023, 0.072858, 0.072729, 0.074009, 0.074373, 0.072875, 0.074165, 0.072525, 0.072375 | 0.072023 | 0.072858 | 0.074373 | 6.493e-07 |
| json_filter | 1600000 | talma-parent | 0.074107, 0.072719, 0.073535, 0.072604, 0.074969, 0.073725, 0.074752, 0.073067, 0.074588 | 0.072604 | 0.073725 | 0.074969 | 6.887e-07 |
| json_filter | 1600000 | c0 | 0.242838, 0.241832, 0.241459, 0.243358, 0.242586, 0.243597, 0.244012, 0.246594, 0.242963 | 0.241459 | 0.242963 | 0.246594 | 1.978e-06 |
| json_filter | 1600000 | c2 | 0.070299, 0.070865, 0.070391, 0.071977, 0.072864, 0.071421, 0.070497, 0.071176, 0.070807 | 0.070299 | 0.070865 | 0.072864 | 6.246e-07 |
| json_filter | 1600000 | rust | 0.050650, 0.049818, 0.049941, 0.049917, 0.049973, 0.050076, 0.051419, 0.051689, 0.049449 | 0.049449 | 0.049973 | 0.051689 | 5.208e-07 |
| expr_interp | 500000 | talma | 0.006024, 0.006213, 0.006380, 0.005942, 0.005763, 0.005698, 0.005765, 0.006057, 0.006471 | 0.005698 | 0.006024 | 0.006471 | 6.783e-08 |
| expr_interp | 500000 | talma-parent | 0.005831, 0.006040, 0.006552, 0.006923, 0.006974, 0.006380, 0.006523, 0.005862, 0.005814 | 0.005814 | 0.006380 | 0.006974 | 1.859e-07 |
| expr_interp | 500000 | c0 | 0.011412, 0.010901, 0.011439, 0.011590, 0.011385, 0.011177, 0.011781, 0.010996, 0.011263 | 0.010901 | 0.011385 | 0.011781 | 6.845e-08 |
| expr_interp | 500000 | c2 | 0.005846, 0.006249, 0.005895, 0.006597, 0.006703, 0.006076, 0.006098, 0.005996, 0.005836 | 0.005836 | 0.006076 | 0.006703 | 8.923e-08 |
| expr_interp | 500000 | rust | 0.006537, 0.006833, 0.006832, 0.006481, 0.006444, 0.006493, 0.006756, 0.006667, 0.006876 | 0.006444 | 0.006667 | 0.006876 | 2.634e-08 |
| expr_interp | 2000000 | talma | 0.022381, 0.023029, 0.023098, 0.021654, 0.022343, 0.021530, 0.021096, 0.022155, 0.024820 | 0.021096 | 0.022343 | 0.024820 | 1.088e-06 |
| expr_interp | 2000000 | talma-parent | 0.021801, 0.022248, 0.021069, 0.021898, 0.022558, 0.022440, 0.022358, 0.022491, 0.023070 | 0.021069 | 0.022358 | 0.023070 | 2.869e-07 |
| expr_interp | 2000000 | c0 | 0.042958, 0.042249, 0.041919, 0.043204, 0.042919, 0.042026, 0.041939, 0.043368, 0.043669 | 0.041919 | 0.042919 | 0.043669 | 4.000e-07 |
| expr_interp | 2000000 | c2 | 0.022882, 0.023665, 0.022747, 0.021886, 0.023140, 0.025920, 0.023201, 0.021967, 0.022576 | 0.021886 | 0.022882 | 0.025920 | 1.276e-06 |
| expr_interp | 2000000 | rust | 0.024916, 0.024326, 0.024482, 0.025853, 0.025035, 0.025667, 0.027345, 0.025625, 0.024235 | 0.024235 | 0.025035 | 0.027345 | 8.547e-07 |
| expr_interp | 8000000 | talma | 0.087876, 0.088061, 0.087061, 0.088137, 0.088367, 0.087289, 0.088104, 0.088310, 0.087749 | 0.087061 | 0.088061 | 0.088367 | 1.787e-07 |
| expr_interp | 8000000 | talma-parent | 0.088610, 0.086719, 0.087048, 0.086427, 0.087175, 0.088113, 0.088422, 0.086793, 0.087548 | 0.086427 | 0.087175 | 0.088610 | 5.539e-07 |
| expr_interp | 8000000 | c0 | 0.166355, 0.171654, 0.170828, 0.167145, 0.171054, 0.168624, 0.168717, 0.168570, 0.166501 | 0.166355 | 0.168624 | 0.171654 | 3.492e-06 |
| expr_interp | 8000000 | c2 | 0.090994, 0.090652, 0.089945, 0.090086, 0.091157, 0.093377, 0.091930, 0.089465, 0.090524 | 0.089465 | 0.090652 | 0.093377 | 1.234e-06 |
| expr_interp | 8000000 | rust | 0.097097, 0.099271, 0.098816, 0.098643, 0.099081, 0.097451, 0.099057, 0.099464, 0.098053 | 0.097097 | 0.098816 | 0.099464 | 6.155e-07 |
| sort_map | 200000 | talma | 0.008462, 0.008271, 0.008528, 0.008465, 0.008084, 0.008992, 0.009302, 0.008382, 0.008356 | 0.008084 | 0.008462 | 0.009302 | 1.262e-07 |
| sort_map | 200000 | talma-parent | 0.008266, 0.008217, 0.008155, 0.008281, 0.008332, 0.008076, 0.008107, 0.008244, 0.008106 | 0.008076 | 0.008217 | 0.008332 | 7.269e-09 |
| sort_map | 200000 | c0 | 0.020946, 0.020984, 0.021109, 0.020760, 0.020994, 0.021036, 0.020206, 0.020060, 0.019829 | 0.019829 | 0.020946 | 0.021109 | 2.120e-07 |
| sort_map | 200000 | c2 | 0.013181, 0.013327, 0.013712, 0.013388, 0.013524, 0.013881, 0.014208, 0.013531, 0.013663 | 0.013181 | 0.013531 | 0.014208 | 8.563e-08 |
| sort_map | 200000 | rust | 0.014077, 0.013813, 0.014475, 0.013921, 0.013769, 0.013735, 0.013700, 0.013434, 0.013573 | 0.013434 | 0.013769 | 0.014475 | 8.200e-08 |
| sort_map | 800000 | talma | 0.040174, 0.038629, 0.039628, 0.035828, 0.035952, 0.035649, 0.036263, 0.040749, 0.041012 | 0.035649 | 0.038629 | 0.041012 | 4.607e-06 |
| sort_map | 800000 | talma-parent | 0.035932, 0.036031, 0.036314, 0.040274, 0.037541, 0.039101, 0.037257, 0.037055, 0.035826 | 0.035826 | 0.037055 | 0.040274 | 2.091e-06 |
| sort_map | 800000 | c0 | 0.087316, 0.087362, 0.088084, 0.091206, 0.087630, 0.090095, 0.089796, 0.090433, 0.087591 | 0.087316 | 0.088084 | 0.091206 | 2.081e-06 |
| sort_map | 800000 | c2 | 0.056357, 0.057167, 0.055550, 0.056852, 0.056547, 0.058146, 0.056552, 0.056905, 0.056232 | 0.055550 | 0.056552 | 0.058146 | 4.532e-07 |
| sort_map | 800000 | rust | 0.056168, 0.056058, 0.057059, 0.056103, 0.056846, 0.055772, 0.056150, 0.059197, 0.056640 | 0.055772 | 0.056168 | 0.059197 | 9.548e-07 |
| sort_map | 3200000 | talma | 0.230969, 0.234144, 0.263489, 0.271595, 0.224423, 0.215230, 0.230984, 0.223836, 0.253814 | 0.215230 | 0.230984 | 0.271595 | 3.379e-04 |
| sort_map | 3200000 | talma-parent | 0.280510, 0.247022, 0.221332, 0.228898, 0.261169, 0.230982, 0.223967, 0.210357, 0.240916 | 0.210357 | 0.230982 | 0.280510 | 4.226e-04 |
| sort_map | 3200000 | c0 | 0.466832, 0.435399, 0.435809, 0.423030, 0.446070, 0.429429, 0.445041, 0.455571, 0.425294 | 0.423030 | 0.435809 | 0.466832 | 1.865e-04 |
| sort_map | 3200000 | c2 | 0.260192, 0.269338, 0.264096, 0.272367, 0.265299, 0.267584, 0.267508, 0.279728, 0.276548 | 0.260192 | 0.267584 | 0.279728 | 3.364e-05 |
| sort_map | 3200000 | rust | 0.273638, 0.273914, 0.281354, 0.293783, 0.285127, 0.272261, 0.306255, 0.266385, 0.264696 | 0.264696 | 0.273914 | 0.306255 | 1.626e-04 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 0.011127 | 0.006739 | -0.004388 | -39.44% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| literal_search | 64000000 | 0.041095 | 0.024733 | -0.016362 | -39.82% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| literal_search | 256000000 | 0.161895 | 0.097076 | -0.064819 | -40.04% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| dir_walk | 1024 | 0.001586 | 0.001777 | 0.000191 | +12.04% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| dir_walk | 4096 | 0.003211 | 0.003217 | 0.000006 | +0.19% | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` | `ba608f375d191e0d21f027ab4395b21d811ea47607367e64785d908d4cc30485` |
| dir_walk | 16384 | 0.009852 | 0.010000 | 0.000148 | +1.50% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| json_filter | 100000 | 0.005273 | 0.005304 | 0.000031 | +0.59% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| json_filter | 400000 | 0.018623 | 0.018622 | -0.000001 | -0.01% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| json_filter | 1600000 | 0.073725 | 0.072858 | -0.000867 | -1.18% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| expr_interp | 500000 | 0.006380 | 0.006024 | -0.000356 | -5.58% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| expr_interp | 2000000 | 0.022358 | 0.022343 | -0.000015 | -0.07% | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` | `678f10e20ef8248e696d83e2ce538a0c76cfd979c9de8a15dfd2f64d63c6f0eb` |
| expr_interp | 8000000 | 0.087175 | 0.088061 | 0.000886 | +1.02% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| sort_map | 200000 | 0.008217 | 0.008462 | 0.000245 | +2.98% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| sort_map | 800000 | 0.037055 | 0.038629 | 0.001574 | +4.25% | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` | `4cd44a6ebdcf88e0f83a558e78286622aea21d9e9871e2a0bd27866f421d63ff` |
| sort_map | 3200000 | 0.230982 | 0.230984 | 0.000002 | +0.00% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.67x; 64000000->256000000: 3.92x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 1.81x; 4096->16384: 3.11x. Linear in visited directory entries and files: one opendir/readdir/stat pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.51x; 400000->1600000: 3.91x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.71x; 2000000->8000000: 3.94x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.56x; 800000->3200000: 5.98x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251504 | 251508 | 252000 | 251760 | 252336 |
| dir_walk | 16384 | 18760 | 18760 | 18760 | 18760 | 18760 |
| json_filter | 1600000 | 107228 | 107228 | 107460 | 107784 | 107932 |
| expr_interp | 8000000 | 501504 | 501504 | 501996 | 502064 | 501968 |
| sort_map | 3200000 | 26508 | 26504 | 26764 | 26752 | 27392 |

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
