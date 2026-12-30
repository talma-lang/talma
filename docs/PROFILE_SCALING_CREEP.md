# Scaling-creep Callgrind profile

This record reports Callgrind function-level self `Ir` for the single-file scaling fixtures at M=500 and M=1000. Both fixtures were compiled by the current compiler built from `current/frozen.clif` at commit `59f5177268a917ab23f617ac27ea38de7f2f0948`. Measured total `Ir` was 244,008,340 at M=500 and 797,103,591 at M=1000.

Each measured total is 516 `Ir` below the recorded child baseline in `BENCHMARKS.md`, and the offset is identical at both sizes. Three function-level self-`Ir` rows meet the reporting cut of at least 5% M=1000 share and at least 3.0x M=1000/M=500 ratio: `D$$cmp_2ftypes$$fnFindGo` (25.33%, 4.117x), `__memcmp_avx2_movbe` (21.30%, 4.809x), and `D$$cmp_2fbase$$sliceEq` (19.85%, 4.733x).

The calling tree groups those three rows into one nested lookup mechanism, `fnFind`/`fnFindGo` with `sliceEq`/`memcmp` callees, which is 56.88% inclusive at M=1000 with a 4.497x inclusive ratio. A second lookup mechanism, `mlNsFindKindMatch`/`mlNsFindValue`, is 6.85% inclusive with a 4.408x ratio. At most two lookup sites are dominant above the inclusive 5% line, so a later fix tier per dominant site is eligible for architect dispatch; no fix is decided by this diagnostic.

This increment is diagnostic only. It changes no compiler, runtime, or workload source, adds no fix, threshold, gate, or shape recognizer, and leaves `TIERS.md`, `BENCHMARKS.md`, and every live policy document unchanged.

## Disposition and classification

| item | value |
|---|---|
| reporting cut | M=1000 share at least 5% and M=1000/M=500 ratio at least 3.0x; per-symbol self rows are reported above, and call-tree grouping uses inclusive rows for dominant lookup sites |
| self rows above the cut | 3 nested rows in one lookup chain: `D$$cmp_2ftypes$$fnFindGo`, `__memcmp_avx2_movbe`, `D$$cmp_2fbase$$sliceEq` |
| dominant lookup mechanisms above the inclusive 5% line | 2: `fnFind`/`fnFindGo` with `sliceEq`/`memcmp` callees (inclusive 56.88%, 4.497x); `mlNsFindKindMatch`/`mlNsFindValue` (inclusive 6.85%, 4.408x) |
| rule outcome | at most two lookup sites are dominant above the inclusive 5% line; a later fix tier per dominant site is eligible for architect dispatch |
| disposition | no fix is decided by this diagnostic; a later fix tier per dominant site is eligible for architect dispatch |
| owner | next compiler lookup fix tier or architect dispatch |
| trigger | architect dispatch of a fix tier for the dominant site or a named need where single-file scaling blocks a target |
| tracked finding | `F086` in `docs/FINDINGS.md` |
| source, seed, workload changes | none |

The cut is a reporting convention for this investigation and is not a repository gate. Self rows are not independent passes: the call tree places the three self rows on one nested path from `fnFind`. Secondary inclusive rows are `D$$cmp_2femit$$defnTakesClosureByNameGo` at 4.60% and `D$$cmp_2floader$$mlNsFindList` at 3.42%, both below the 5% line.

## Build, fixtures, and shared evidence conditions

| item | value |
|---|---|
| repository commit | `59f5177268a917ab23f617ac27ea38de7f2f0948` |
| seed | `current/frozen.clif`, 1,733,982 bytes, sha256 `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8` |
| compiler source | `current/src/compiler.talma`, sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| assembler | `assembler/target/release/talma_assembler`, 7,356,312 bytes, sha256 `2dd12e723132a251e49adea47d427cc846a243114dabe98af13ea2bdb834c8e3` |
| compiler object | `/tmp/scaling-creep-1798628423/build/compiler.o`, 735,768 bytes, sha256 `c7dda0349869f65f0384ab1c2d1a4424563220df4df75aff94906466f2b70fe3` |
| compiler binary | `/tmp/scaling-creep-1798628423/build/compiler`, 503,320 bytes, sha256 `11c2ab664c0c3fd358520e2268068cf473258f504af1b5061ee9a616aa7ab9b1` |
| normalized compiler pathname | `/tmp/scaling-creep-1798628423/normalized/compiler` (one pathname used for every native and Callgrind run) |
| session date | 2026-12-30 UTC |
| host | `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity |
| toolchain | `cc (Solus) 15.2.1 20260604`; `Python 3.14.11`; `valgrind-3.28.1`; `callgrind_annotate-3.28.1` |
| Callgrind caps | `RLIMIT_AS=32000000000` bytes, 120 s wall cap via `subprocess.run(timeout=120)`, no CPU cap |
| instrument | Callgrind guest `Ir`; `PROGRAM TOTALS` and function-level self `Ir` from `callgrind_annotate --threshold=100`; call-tree grouping from `callgrind_annotate --tree=calling --threshold=100` |

The scratch directory `/tmp/scaling-creep-1798628423/` is ephemeral. This record stands on its recorded numbers, commands, conditions, and hashes.

Fixture paths, sizes, and hashes:

| fixture | path | bytes | sha256 |
|---|---|---:|---|
| single M=500 | `/tmp/scaling-creep-1798628423/fixtures/single_500.talma` | 21875 | `9caaef3f97cdca013701b381c894b4904114856478e3501c95fe364997930915` |
| single M=1000 | `/tmp/scaling-creep-1798628423/fixtures/single_1000.talma` | 43875 | `bc2171a8366f5ed3027d14114c6de601c656ccf357dc82932ad3c912dbf31a92` |

The fixture generator `/tmp/gen_fixtures_scaling_creep.py` contains a verbatim copy of `gen_single` from `benchmarks/compiler/run.sh` lines 400-409 at `59f5177`. `benchmarks/compiler/run.sh` was not edited. The exact build, fixture, and diagnostic commands were:

```sh
cd /home/hakim/Projects/talma-public
SESSION=/tmp/scaling-creep-1798628423
assembler/target/release/talma_assembler current/frozen.clif "$SESSION/build/compiler.o"
cc -o "$SESSION/build/compiler" "$SESSION/build/compiler.o"
cp -p "$SESSION/build/compiler" "$SESSION/normalized/compiler"
python3 /tmp/gen_fixtures_scaling_creep.py "$SESSION/fixtures"
"$SESSION/normalized/compiler" -I current/lib "$SESSION/fixtures/single_500.talma" > "$SESSION/native_500.clif"
"$SESSION/normalized/compiler" -I current/lib "$SESSION/fixtures/single_1000.talma" > "$SESSION/native_1000.clif"
valgrind --tool=callgrind --callgrind-out-file="$SESSION/callgrind/cg-500.out" --quiet \
  "$SESSION/normalized/compiler" -I current/lib "$SESSION/fixtures/single_500.talma" \
  > "$SESSION/callgrind/stdout-500-1.bin"
valgrind --tool=callgrind --callgrind-out-file="$SESSION/callgrind/cg-500-repeat.out" --quiet \
  "$SESSION/normalized/compiler" -I current/lib "$SESSION/fixtures/single_500.talma" \
  > "$SESSION/callgrind/stdout-500-2.bin"
valgrind --tool=callgrind --callgrind-out-file="$SESSION/callgrind/cg-1000.out" --quiet \
  "$SESSION/normalized/compiler" -I current/lib "$SESSION/fixtures/single_1000.talma" \
  > "$SESSION/callgrind/stdout-1000-1.bin"
valgrind --tool=callgrind --callgrind-out-file="$SESSION/callgrind/cg-1000-repeat.out" --quiet \
  "$SESSION/normalized/compiler" -I current/lib "$SESSION/fixtures/single_1000.talma" \
  > "$SESSION/callgrind/stdout-1000-2.bin"
callgrind_annotate --threshold=100 "$SESSION/callgrind/cg-500.out"
callgrind_annotate --threshold=100 "$SESSION/callgrind/cg-1000.out"
callgrind_annotate --tree=calling --threshold=100 "$SESSION/callgrind/cg-1000.out"
```

The Python runner set `RLIMIT_AS` to `(32000000000, 32000000000)` in a pre-execution hook and passed `timeout=120` with no `RLIMIT_CPU`. Each Callgrind run returned status 0 with empty stderr. The four diagnostic runs produced `cg-500.out`, `cg-500-repeat.out`, `cg-1000.out`, and `cg-1000-repeat.out`; mandatory gate commands also invoke Callgrind on separate M=250 fixtures and scratch paths, and those gate-invoked runs lie outside the diagnostic attribution set.

## Output equality and repeat checks

| fixture | native stdout bytes / sha256 | Callgrind run 1 stdout sha256 | Callgrind run 2 stdout sha256 | run 1 total Ir | run 2 total Ir |
|---|---:|---|---|---:|---:|
| single M=500 | 106569 / `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | 244,008,340 | 244,008,340 |
| single M=1000 | 211069 / `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | 797,103,591 | 797,103,591 |

Callgrind stdout matched native stdout byte-for-byte for both sizes. The two runs at each size produced identical total `Ir` and identical annotation rows. The recorded fixture CLIF sha256 values match `BENCHMARKS.md` `## Scaling: single-file` for M=500 and M=1000.

## Measured totals and baseline deltas

The recorded baseline columns are from `BENCHMARKS.md` `## Engine instruction counts` at `59f5177`. The parent column is the `h2-digit-onepass` compiler and the child column is the current compiler at `59f5177`. `BENCHMARKS.md` was not edited.

| measurement | parent baseline Ir | child baseline Ir | measured Ir | measured - child | measured - parent |
|---|---:|---:|---:|---:|---:|
| single M=500 | 244,008,746 | 244,008,856 | 244,008,340 | -516 | -406 |
| single M=1000 | 797,103,997 | 797,104,107 | 797,103,591 | -516 | -406 |

The -516 offset from the child baseline is identical at M=500 and M=1000. Size invariance places the offset outside M-dependent compile work; attribution to startup, path length, or environment remains a hypothesis.

The recorded baseline used normalized compiler pathname `/tmp/talma-compiler-bench-5apxszxs/engine/compiler` (50 bytes) and fixture path `/tmp/talma-compiler-bench-5apxszxs/single_<M>.talma` (51 bytes for M=500). This run used normalized compiler pathname `/tmp/scaling-creep-1798628423/normalized/compiler` (49 bytes) and fixture path `/tmp/scaling-creep-1798628423/fixtures/single_<M>.talma` (55 bytes for M=500), with this session's environment.

The startup-path and environment hypothesis is labeled a hypothesis; the size-invariant offset is a measured fact. A controlled rerun was not performed because it was not required for the reported ratios and shares; the four diagnostic Callgrind runs were performed and gate-invoked Callgrind runs lie outside the diagnostic budget.

## Function-level self-Ir table

The self-`Ir` table from `callgrind_annotate --threshold=100` sums exactly to `PROGRAM TOTALS` at both sizes (difference 0). Reported function names are the mangled emitted symbols from the normalized compiler binary.

Every function with M=1000/M=500 self-`Ir` ratio at least 3.0x and M=1000 self-`Ir` share at least 1%, which also includes the three largest M=1000 functions:

| function | self Ir M=500 | self Ir M=1000 | ratio | M=1000 share |
|---|---:|---:|---:|---:|
| `D$$cmp_2ftypes$$fnFindGo` | 49,047,904 | 201,926,904 | 4.117x | 25.33% |
| `__memcmp_avx2_movbe` | 35,299,699 | 169,772,968 | 4.809x | 21.30% |
| `D$$cmp_2fbase$$sliceEq` | 33,424,592 | 158,194,092 | 4.733x | 19.85% |
| `D$$cmp_2floader$$mlNsFindKindMatch` | 4,310,127 | 17,120,127 | 3.972x | 2.15% |
| `D$$cmp_2femit$$defnTakesClosureByNameGo` | 3,007,530 | 11,763,280 | 3.911x | 1.48% |
| `D$$cmp_2floader$$mlNsFindList` | 2,158,356 | 8,566,606 | 3.969x | 1.07% |

The five largest M=1000 functions include the three rows above plus:

| function | self Ir M=500 | self Ir M=1000 | ratio | M=1000 share |
|---|---:|---:|---:|---:|
| `_int_malloc` | 21,231,507 | 41,695,739 | 1.964x | 5.23% |
| `D$$cmp_2fbase$$cstrLenGo` | 12,506,292 | 24,726,297 | 1.977x | 3.10% |

`_int_malloc` and `cstrLenGo` are below the 3.0x ratio cut. The three rows above the 5% share line and 3.0x ratio cut are `fnFindGo`, `__memcmp_avx2_movbe`, and `sliceEq`; the inclusive section below groups them into one nested lookup mechanism.

## Inclusive attribution and calling tree

The inclusive rows come from `callgrind_annotate --threshold=100 --inclusive=yes` on the same Callgrind outputs. The calling-tree rows come from `callgrind_annotate --tree=calling --threshold=100` on `cg-1000.out`. Inclusive rows overlap because each caller includes its callees, so they are not summed; call-tree grouping uses the inclusive rows to identify dominant lookup sites.

| function | inclusive Ir M=500 | inclusive Ir M=1000 | ratio | M=1000 share |
|---|---:|---:|---:|---:|
| `D$$cmp_2ftypes$$fnFind` | 100,830,754 | 453,389,814 | 4.497x | 56.88% |
| `D$$cmp_2ftypes$$fnFindGo` | 100,773,562 | 453,276,622 | 4.498x | 56.87% |
| `D$$cmp_2fbase$$sliceEq` | 68,141,412 | 326,813,141 | 4.796x | 41.00% |
| `__memcmp_avx2_movbe` | 35,299,699 | 169,772,968 | 4.809x | 21.30% |
| `D$$cmp_2floader$$mlNsFindValue` | 12,447,015 | 54,730,575 | 4.397x | 6.87% |
| `D$$cmp_2floader$$mlNsFindKindMatch` | 12,391,960 | 54,619,520 | 4.408x | 6.85% |
| `D$$cmp_2femit$$defnTakesClosureByNameGo` | 8,638,022 | 36,660,070 | 4.244x | 4.60% |
| `D$$cmp_2floader$$mlNsFindList` | 6,189,338 | 27,296,235 | 4.410x | 3.42% |

Calling-tree edges at M=1000:

| edge | calls | inclusive Ir | note |
|---|---:|---:|---|
| `fnFind` -> `fnFindGo` | 14,149 | 453,276,622 | `fnFind` inclusive 453,389,814 (56.88%), self 113,192 |
| `fnFindGo` -> `sliceEq` | 5,733,594 | 251,349,718 | 31.53% of total; `fnFindGo` self 201,926,904 |
| `sliceEq` -> `__memcmp_avx2_movbe` | 7,381,200 | 168,619,049 | 99.32% of memcmp self/inclusive 169,772,968 |
| `sliceEqCstr` -> `__memcmp_avx2_movbe` | 52,663 | 1,153,900 | 0.68% of memcmp self/inclusive 169,772,968 |
| `mlNsFindValue` -> `mlNsFindKindMatch` | 2,003 | 54,619,520 | `mlNsFindValue` inclusive 54,730,575 (6.87%), `mlNsFindKindMatch` inclusive 6.85%, ratio 4.408x |

The `fnFind` inclusive row contains the self `Ir` of `fnFindGo`, `sliceEq`, and `memcmp` plus other callees. The self rows for the three rows above the reporting cut sum to 529,893,964 `Ir`, or 66.48% of the M=1000 total; the call tree places them on one nested path from `fnFind` rather than three independent passes.

## Named candidate measurements

The candidate list came from source reading at `59f5177` and was labeled as hypotheses before measurement. Each candidate row below reports executed self `Ir` from the same Callgrind outputs.

| candidate | symbol | self Ir M=500 | self Ir M=1000 | ratio | M=1000 share |
|---|---|---:|---:|---:|---:|
| `namerefFind` | `D$$cmp_2femit$$namerefFind` | 8,168 | 16,168 | 1.979x | 0.0020% |
| `namerefFindGo` | `D$$cmp_2femit$$namerefFindGo` | 34,463 | 67,963 | 1.972x | 0.0085% |
| `staticDefnFind` | absent from annotation and raw output | 0 | 0 | n/a | 0% |
| `eenvLookup` | `D$$cmp_2femit$$eenvLookup` | 14,676 | 28,176 | 1.920x | 0.0035% |
| `dtplFind` | absent from annotation and raw output | 0 | 0 | n/a | 0% |
| `dtplFindGo` | absent from annotation and raw output | 0 | 0 | n/a | 0% |
| `tplFind` | absent from annotation and raw output | 0 | 0 | n/a | 0% |
| `tplFindGo` | absent from annotation and raw output | 0 | 0 | n/a | 0% |
| `mlNsFindList` | `D$$cmp_2floader$$mlNsFindList` | 2,158,356 | 8,566,606 | 3.969x | 1.0747% |
| `mlNsFind` | `D$$cmp_2floader$$mlNsFind` | 12,575 | 25,075 | 1.994x | 0.0031% |
| `mlExtTableFind` | `D$$cmp_2floader$$mlExtTableFind` | 8 | 8 | 1.000x | 0.0000% |
| `mlExtTableFindGo` | `D$$cmp_2floader$$mlExtTableFindGo` | 24 | 24 | 1.000x | 0.0000% |

`staticDefnFind`, `dtplFind`, `dtplFindGo`, `tplFind`, and `tplFindGo` have symbols in `nm` output for the compiler binary, no row in either annotation, and no occurrence in either raw Callgrind output. They executed zero recorded self `Ir` on these fixtures. `mlNsFindKindMatch` and `mlNsFindValue` appear in the self table above and in the table under secondary rows below.

The largest measured self row, `D$$cmp_2ftypes$$fnFindGo`, was not in the pre-measurement candidate list. That is a result about the candidate hypotheses.

## Dominant lookup mechanism classification

The calling tree places the self rows for `D$$cmp_2ftypes$$fnFindGo`, `D$$cmp_2fbase$$sliceEq`, and `__memcmp_avx2_movbe` on one nested path from `D$$cmp_2ftypes$$fnFind`: `fnFind` -> `fnFindGo` -> `sliceEq` -> `memcmp`. That mechanism is classified as out-of-scope for this diagnostic, deferred to a later fix tier with owner `next compiler lookup fix tier or architect dispatch` and trigger `architect dispatch of a fix tier for the dominant site or a named need where single-file scaling blocks a target`. No fix is decided by this diagnostic.

A second lookup mechanism, `mlNsFindKindMatch`/`mlNsFindValue`, is also above the inclusive 5% line: `mlNsFindValue` inclusive 54,730,575 `Ir` (6.87%, 4.397x) and `mlNsFindKindMatch` inclusive 54,619,520 `Ir` (6.85%, 4.408x).

Shared evidence for every site below: instrument is Callgrind guest `Ir` function-level self rows from `callgrind_annotate --threshold=100` and call-tree edges from `callgrind_annotate --tree=calling --threshold=100`; exact commands are in the shared evidence section with output `cg-500.out` or `cg-1000.out`; fixture sha256 values are `9caaef3f97cdca013701b381c894b4904114856478e3501c95fe364997930915` (M=500) and `bc2171a8366f5ed3027d14114c6de601c656ccf357dc82932ad3c912dbf31a92` (M=1000).

Host is `hakim-linux`; seed is `current/frozen.clif` sha256 `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8`; caps are `RLIMIT_AS=32000000000` and 120 s wall with no CPU cap; normalized compiler pathname is `/tmp/scaling-creep-1798628423/normalized/compiler`; repeat equality is identical total `Ir` and identical annotation rows at each size; total `Ir` delta against the recorded child baseline is -516 at both sizes.

### `D$$cmp_2ftypes$$fnFindGo`

- Classification: out-of-scope for this diagnostic, deferred to a later fix tier with owner `next compiler lookup fix tier or architect dispatch` and trigger `architect dispatch of a fix tier for the dominant site or a named need where single-file scaling blocks a target`.
- Claim: measured self `Ir` 49,047,904 at M=500 and 201,926,904 at M=1000, 4.117x ratio and 25.33% of the M=1000 total. The calling tree places `fnFindGo` on the `fnFind` -> `fnFindGo` -> `sliceEq` -> `memcmp` path, with `fnFind` inclusive 453,389,814 `Ir` (56.88%, 4.497x). Derived from `current/lib/cmp/types.talma:465-485`: `fnFindGo` scans entries sequentially and calls `sliceEq` for entries with matching length and first byte.
- Evidence: shared evidence above; `fnFind` -> `fnFindGo` 14,149 calls carrying 453,276,622 inclusive `Ir`; `fnFindGo` -> `sliceEq` 5,733,594 calls carrying 251,349,718 inclusive `Ir`; inclusive `fnFind` row is 453,389,814 `Ir` (56.88%) at M=1000.
- Uncertainty: self `Ir` excludes callee cost, so the 25.33% share does not include `sliceEq` and `memcmp`; the calling tree does show caller-callee call counts for recorded symbols, but function-level rows do not separate multiple source call sites inside one function or line-level cost, and they do not measure inlining boundaries, cache behavior, wall time, or memory. Two input sizes show a ratio rather than a scaling bound. The mechanism that repeated `fnFindGo` scans dominate compile work is a hypothesis; the test is a three-or-more-size scaling measurement.
- Falsifier: the mechanism falsifier in `## Falsifiers`; additionally a repeat with this row absent or its inclusive path broken.

### `__memcmp_avx2_movbe`

- Classification: out-of-scope for this diagnostic, deferred to a later fix tier with owner `next compiler lookup fix tier or architect dispatch` and trigger `architect dispatch of a fix tier for the dominant site or a named need where single-file scaling blocks a target`.
- Claim: measured self `Ir` 35,299,699 at M=500 and 169,772,968 at M=1000, 4.809x ratio and 21.30% of the M=1000 total. The calling tree places `memcmp` under `sliceEq`: 7,381,200 calls carrying 168,619,049 inclusive `Ir` (99.32% of the row), plus 52,663 calls from `sliceEqCstr` carrying 1,153,900 `Ir` (0.68%). Derived from `current/lib/cmp/base.talma:173-180`: `sliceEq` calls `memcmp` when lengths and first bytes match.
- Evidence: shared evidence above; the `__memcmp_avx2_movbe` symbol is in the host glibc shared object; this site's self rows are the numbers in the claim; its inclusive row equals its self row because it is a leaf in the measured table.
- Uncertainty: the calling tree measures caller edges for these symbols, while source call-site separation inside a function and line-level attribution remain unmeasured; the measured symbol is the host `memcmp-avx2-movbe` implementation; Callgrind does not measure cache behavior, wall time, or memory. Two input sizes show a ratio rather than a scaling bound.
- Falsifier: the mechanism falsifier in `## Falsifiers`; additionally a repeat whose calling tree does not place `memcmp` under `sliceEq` or whose recorded edge calls change.

### `D$$cmp_2fbase$$sliceEq`

- Classification: out-of-scope for this diagnostic, deferred to a later fix tier with owner `next compiler lookup fix tier or architect dispatch` and trigger `architect dispatch of a fix tier for the dominant site or a named need where single-file scaling blocks a target`.
- Claim: measured self `Ir` 33,424,592 at M=500 and 158,194,092 at M=1000, 4.733x ratio and 19.85% of the M=1000 total; inclusive 68,141,412 -> 326,813,141 (4.796x, 41.00%). Derived from `current/lib/cmp/base.talma:173-180`: `sliceEq` compares lengths, compares the first byte, and calls `memcmp` for matching prefixes.
- Evidence: shared evidence above; `fnFindGo` -> `sliceEq` 5,733,594 calls carrying 251,349,718 inclusive `Ir`; `sliceEq` -> `__memcmp_avx2_movbe` 7,381,200 calls carrying 168,619,049 inclusive `Ir`; secondary callers include `mlNsFindKindMatch` (1,004,003 calls), `defnTakesClosureByNameGo` (510,568 calls), and `mlNsFindList` (502,502 calls).
- Uncertainty: self `Ir` excludes `memcmp` and caller costs; caller-callee call counts are measured, while source call-site separation inside a function, line-level cost, inlining, cache behavior, wall time, and memory are not measured; two input sizes show a ratio rather than a scaling bound. The link from `sliceEq` cost to the linear lookups is a hypothesis supported by source reading and the calling tree.
- Falsifier: the mechanism falsifier in `## Falsifiers`; additionally a repeat whose calling tree breaks the measured caller edges.

## Secondary superlinear rows

`D$$cmp_2floader$$mlNsFindKindMatch` self 17,120,127 `Ir` (2.15% share, 3.972x) and its caller `D$$cmp_2floader$$mlNsFindValue` self 50,083 `Ir` form the second lookup mechanism above the inclusive 5% line (`mlNsFindKindMatch` inclusive 54,619,520 `Ir`, 6.85% share, 4.408x) and are eligible for a later fix tier per dominant site.

`D$$cmp_2femit$$defnTakesClosureByNameGo` inclusive 36,660,070 `Ir` (4.60% share, 4.244x) and `D$$cmp_2floader$$mlNsFindList` inclusive 27,296,235 `Ir` (3.42% share, 4.410x) are below the inclusive 5% line. `D$$cmp_2floader$$mlNsFind` self 25,075 `Ir` (0.0031% share, 1.994x) is near 2x and below the cut.

## Instrument limits and uncertainties

- Callgrind guest `Ir` is dynamic instruction count under Valgrind instrumentation. It includes process startup and cannot see wall time, cycles, cache behavior, memory, RSS, or allocator request sizes.
- Function-level self `Ir` excludes callees. Inclusive rows overlap and are not summed; `callgrind_annotate --tree=calling` reports caller-callee call counts for recorded symbols, while source call-site separation inside one function and line-level cost remain unmeasured; inlining boundaries also remain unmeasured.
- Two input sizes show a ratio, not a scaling bound, following `docs/PERFORMANCE_DISCIPLINE.md` `## Asymptotic analysis`. No three-or-more-size scaling bound is claimed.
- The measurement is from one host and one session. The glibc `memcmp` symbol is host-specific.
- The -516 `Ir` offset from the recorded child baseline is size-invariant, which places it outside M-dependent compile work; attribution to startup, path length, or environment remains a hypothesis. A controlled startup rerun was not performed because it was not required for the reported ratios and shares.
- Candidate symbols absent from the self table and raw output have zero recorded executed `Ir` on these fixtures; that result does not establish zero cost on other inputs.

## Falsifiers

The main measured claim is that the calling tree groups `fnFindGo`, `sliceEq`, and `memcmp` on one nested path from `fnFind` and that the `fnFind` mechanism is 56.88% inclusive with a 4.497x inclusive ratio.

That claim is refuted by a repeat under the recorded fixtures and conditions whose calling tree does not place `fnFindGo`, `sliceEq`, and `memcmp` on one nested path from `fnFind`, or whose `fnFind` inclusive share falls below 5% or whose M=1000/M=500 inclusive ratio falls below 3.0x, or whose call-tree grouping shows three or more independent lookup mechanisms each at or above 5% inclusive share and 3.0x ratio.

The size-invariant offset hypothesis is refuted if identical pathnames and environment reproduce a different constant or if the delta varies with M. The zero-executed-`Ir` candidate results are refuted by a nonzero function-level row for any of those symbols on the same fixtures and conditions.
