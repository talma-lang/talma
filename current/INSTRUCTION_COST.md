# Fixed-input instruction cost record

## Status

This record documents a record-only fixed-input compiler cost instrument named
`talma_k17` and the first measurement on the `talma_k16` transition. The
instrument is not a gate, asserts no threshold, and adds no CI timing assertion.
Wall time is an environment signal and is not the cost metric.

## Cited inspiration

The protocol is inspired by Fungal `talma/bench-cost.sh` and the section
`Deterministic same-input cost measurement` in Fungal
`docs/plans/performance.md`, read at `/home/hakim/Projects/fungal-lang/fungal`
on 2026-12-24. The source is read-only and non-binding; this repository has no
runtime dependency on it and copies none of its project-specific paths, seeds,
or guard script.

## Protocol

The instrument is `current/test/perf_instructions.py`. It compares two
seed-built compilers on the same fixed input, records every per-run
instruction count, and reports per-side min/median/max and relative spread, a
same-binary control spread, and the old-versus-new delta.

- Fixed input and includes: default input `current/src/compiler.talma` with
  `-I current/lib`; `--input` and repeated `--include` accept a named fixed
  module set.
- Seeds: parent and child seeds are passed explicitly. The first record uses
  parent `tiers/talma_k14/frozen.clif` and child `current/frozen.clif`.
- Environment: every probe, build, and measured run runs under `LC_ALL=C`.
- Event: one single event only, `perf stat -e instructions:u`. The parser
  rejects a missing count, a non-single-event line, a scaling percentage, or an
  unsupported event marker. Multiplex-scaled output is rejected.
- Perf probe and skip: `perf stat -e instructions:u -- true` runs before any
  build or measurement. When perf is missing or the probe fails, the script
  prints one skip line containing `perf instructions:u unavailable`, the probe
  reason, and the paranoid value, and exits 0 unless `--require-perf` is passed.
  It never substitutes wall time for the instruction count.
- Caps and scratch: the assembler and `cc` runs use 4 GB vmem and 60 s per
  process, compiler runs use 32 GB vmem and 60 s, core dumps are disabled
  (`ulimit -c 0`), and scratch lives in a temporary directory removed on exit.
- Warm-up and runs: one warm-up per compiler before the measured runs; the
  default is 3 measured runs per side and the minimum is 2.
- Ordering and pin: measured runs are interleaved per round as
  old, new, control_a, control_b. The script pins with `taskset -c <cpu>` when
  `taskset` is available, accepts `--cpu`, and records the unpinned condition
  explicitly when `taskset` is missing.
- Determinism and equality: each compiler's repeated compiles must exit 0 with
  empty stderr and emit byte-identical CLIF across runs. Old and new emitted
  CLIF bytes are compared and reported as byte-identical or different with both
  byte sizes. A delta is described as emission-neutral only when old and new
  CLIF are byte-identical.
- Same-binary control: the same seed-built binary runs on both control sides in
  the same interleaved session with the same input, and the control spread is
  reported beside the per-side spreads.
- Environment context: emitted CLIF bytes, peak RSS, and wall/user/sys time are
  recorded only as environment context beside the instruction counts. Wall is
  not the cost metric and no value is a pass/fail threshold.
- Self-test: `--self-test` uses a stub perf binary to check parsing, event
  shape, `LC_ALL=C`, warm-up count, interleaved ordering, fixed input and
  include flags, spread computation, control spread, determinism fault
  rejection, and context fields without depending on host perf.

## First record: talma_k16 transition

Host `hakim-linux`, kernel `7.3.8-378.current`, perf version `7.3.9`,
`perf_event_paranoid=2`, probe `perf stat -e instructions:u -- true` returned
`161482 instructions:u`. CPU pin: `cpu 0 (taskset -c 0)`, `LC_ALL=C`, one
warm-up per compiler, 3 measured runs per side, single event `instructions:u`.

Exact command:

```sh
python3 -B current/test/perf_instructions.py \
  --old-seed tiers/talma_k14/frozen.clif \
  --new-seed current/frozen.clif \
  --input current/src/compiler.talma \
  --include current/lib \
  --runs 3 --cpu 0
```

Input `current/src/compiler.talma` is 5271 bytes with sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`; parent
seed `tiers/talma_k14/frozen.clif` is 1338739 bytes with sha256
`032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`;
child seed `current/frozen.clif` is 1351823 bytes with sha256
`9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`.

Warm-up counts: old `3646226151`, new `2913376606`.

| side | run | instructions:u | wall_s | user_s | sys_s | peak rss KiB | clif bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| old | 1 | 3646226148 | 0.190000 | 0.160000 | 0.030000 | 118928 | 1350425 |
| new | 1 | 2913376594 | 0.170000 | 0.150000 | 0.010000 | 118728 | 1351823 |
| control_a | 1 | 2913376596 | 0.170000 | 0.150000 | 0.010000 | 118672 | 1351823 |
| control_b | 1 | 2913376626 | 0.170000 | 0.150000 | 0.010000 | 118744 | 1351823 |
| old | 2 | 3646226133 | 0.190000 | 0.170000 | 0.010000 | 118920 | 1350425 |
| new | 2 | 2913376615 | 0.170000 | 0.160000 | 0.010000 | 118744 | 1351823 |
| control_a | 2 | 2913376611 | 0.170000 | 0.150000 | 0.020000 | 118744 | 1351823 |
| control_b | 2 | 2913376618 | 0.170000 | 0.140000 | 0.020000 | 118744 | 1351823 |
| old | 3 | 3646226141 | 0.190000 | 0.170000 | 0.020000 | 118988 | 1350425 |
| new | 3 | 2913376611 | 0.170000 | 0.150000 | 0.010000 | 118744 | 1351823 |
| control_a | 3 | 2913376610 | 0.170000 | 0.160000 | 0.010000 | 118744 | 1351823 |
| control_b | 3 | 2913376626 | 0.170000 | 0.150000 | 0.010000 | 118744 | 1351823 |

Per-side summary: old min `3646226133`, median `3646226141`, max `3646226148`,
spread `0.000000%`; new min `2913376594`, median `2913376611`, max
`2913376615`, spread `0.000001%`; control_a spread `0.000001%`; control_b
spread `0.000000%`; same-binary control spread `0.000001%`. Relative spread is
`(max - min) / median * 100`.

Old-versus-new delta: `-732849530 instructions:u` (`-20.0989%`), new median
minus old median relative to old median.

Emitted CLIF: old `1350425` bytes sha256
`e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e`; new
`1351823` bytes sha256
`9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`;
`clif_A != clif_B`, so the comparison is not emission-neutral and the
instruction delta is measured context for different emitted CLIF, not an
emission-neutral code-cost delta.

Environment context medians: wall `0.190000` s old and `0.170000` s new, user
`0.170000` s old and `0.150000` s new, sys `0.020000` s old and `0.010000` s
new, peak RSS `118928` KiB old and `118744` KiB new. The k16 compiler benchmark
record `current/COMPILER_BENCHMARK.md` gives the same-session parent
`0.193249` s to child `0.177639` s self-compile median wall delta of `-8.08%`
(peak RSS `118140` to `117884` KiB). The instruction delta `-20.0989%` and that
wall delta are reported side by side under the same seeds; the wall delta is an
environment signal and not a code-cost claim.

## Reading rule

This rule is interpretation recorded from Fungal `docs/plans/performance.md`,
not a CI pass/fail rule and not enforced by a threshold. Compare the
instruction delta to the within-binary repeat spread and the same-binary
control spread. On this protocol a delta within about 10 times the spread or
below about `0.05%` is not a finding; a delta above about `0.1%` is measurable
and needs an attribution; a delta above about `0.5%` on an emission-neutral
change is a finding. A wall delta below about `5%` is not a code-cost claim.
The first record delta `-20.0989%` is above these bands, but `clif_A != clif_B`,
so the measured delta is not an emission-neutral code-cost finding and needs
attribution to the emitted-CLIF difference rather than to a pure code-cost
change.

## Instrument limits

- `instructions:u` counts user-space retired instructions only; it excludes
  kernel and syscall work.
- It does not see memory footprint, emitted-code size, processor frequency, or
  cache state.
- It includes process loader startup and has no phase attribution. It cannot
  attribute work to compiler phases or source functions.
- It does not measure wall time; wall/user/sys are environment context only.
- Peak RSS includes the loader and runtime and has no phase attribution.
- Measurements are single-host single-session; a skip condition is a missing
  perf binary or a failed `perf stat -e instructions:u -- true` probe, which
  prints the explicit skip line and never substitutes wall time.

## Falsifier

The instrument's determinism and parsing claims are refuted by a probe failure,
a missing `instructions:u` parse, a nondeterministic repeat CLIF, a failed
single-event parse, a CLIF mismatch hidden behind a claimed emission-neutral
delta, a wall-as-cost substitution, or a claimed threshold that CI enforces.
Repeated same-binary runs whose control spread exceeds the recorded reading
band or a per-run CLIF difference would refute the instrument's determinism
claim.

The `talma_k34` tier is the loader rewrite-parameter result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k33` into retained `tiers/talma_k33/` (98 files, copy identity 98/98, 98 pinned sha256 rows; the repository holds 87 retained tiers), keeps 100 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `07b2e9e0268e37a409c5ec8db2f1898ed47aacadd22e22061c7ffb38ea59261c`) frees the caller-owned raw 2-tuple result cells returned by `mlRewriteParamsGo` and `mlRewriteParams` at their five consumer sites, with caller-owns-return contract comments at both definitions and all five sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k33/`, and the tier adds `current/test/k34_release.py` (emitting `K34 RELEASE OK`) and `current/test/k34_release_policy.py` (emitting `K34 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361279 bytes sha256 `41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623`; immediate-parent fixed point from `tiers/talma_k33/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359881 bytes sha256 `63e8a2cd3f91d912ca216842ba453f56cfa00eaa65d23b2f1c49e7f6d13c1259`. Parent k33 self-compile heap totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows `mlRewriteParamsGo` 997/15952, `mlRewriteParams` 997/15952, and `mlLoadProgram` 1/32; child k34 totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with both rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2495803 free=17907 live=2477896 requested_bytes=89810064 freed_requested_bytes=7940872 live_requested_bytes=81869192` with rows 0/0 and 1/32, and x2 is `malloc=2499060 free=15913 live=2483147 requested_bytes=89927824 freed_requested_bytes=7908968 live_requested_bytes=82018856` with rows 997/15952 and 1/32. The isolated good-versus-fault delta on the same current source is 1994 blocks / 31904 bytes (compact 1994/31904) for removed all, with per-site splits removed_go 997/15952, removed_wrapper_fnrec 1/16, removed_wrapper_defn 973/15568, removed_wrapper_extern 23/368, and removed_wrapper_fn 0/0 on self-compile, exercised by the k11 inline probe at 1/16; no other caller row changes and each fault emits current CLIF equal to the good child. The k33 `loader_records` rows `D$$cmp_2floader$$mlRewriteParamsGo` 997/15952 and `D$$cmp_2floader$$mlRewriteParams` 997/15952 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 48 blocks / 768 bytes per cycle (compact 48/768) with per-site fault deltas removed_all 48/768, removed_go 24/384, removed_wrapper_fn 0/0, removed_wrapper_fnrec 0/0, removed_wrapper_defn 21/336, and removed_wrapper_extern 3/48, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 78/1248, removed_go 39/624, removed_wrapper_defn 31/496, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fn and removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 106/1696, removed_go 53/848, removed_wrapper_fn 1/16, removed_wrapper_defn 44/704, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k11 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the rewrite passes. Fault compilers for removed_all, removed_go, removed_wrapper_fn, removed_wrapper_fnrec, removed_wrapper_defn, removed_wrapper_extern, double_free, and before_read fail or are covered as expected; the double-free Valgrind pin is 973/1, the free-before-read Valgrind pin is 1946/2, child k34 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k9 and k11 are single-compile file arms, no single-file fixture with fn-rec exists, the mlRewriteFnRec wrapper site is covered by self-compile only and its per-site delta is 0/0 on k14, k9, and k11, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms. The k34 gate-cost section adds `bounded parallel policy group` groups for K24b-K34b and K24d-K28d and K29d-K33d plus K34c in the `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k34 timing arithmetic. Gate arms `K34a`, `K34b`, `K34c`, and `K34d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k34 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k35` tier is the `loader_records` helper result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k34` into retained `tiers/talma_k34/` (100 files, copy identity 100/100, 100 pinned sha256 rows; the repository holds 88 retained tiers), keeps 102 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f`) releases the fresh raw result tuples returned by `mlFinishRoot`, `mlExtractUsePath`, `mlExternNameOf`, and the per-iteration `mlBuildExportMap` pair at their six consumer sites with `caller-owns-return` contract comments at all four definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k34/`, and the tier adds `current/test/k35_release.py` (emitting `K35 RELEASE OK`) and `current/test/k35_release_policy.py` (emitting `K35 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361698 bytes sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`; immediate-parent fixed point from `tiers/talma_k34/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1360300 bytes sha256 `3b1df0a9f2ca9e72521d68a4297d755a2b0530fb672a12ff8f3cadbc0b7c57dc`. Parent k34 self-compile heap totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with rows `mlBuildExportMap` 454/7264, `mlExtractUsePath` 81/1296, `mlExternNameOf` 69/1104, `mlFinishRoot` 1/40, `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, and `mlLoadProgram` 1/32; child k35 totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704` with all four helper rows 0/0 and stored `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2499060 free=18512 live=2480548 requested_bytes=89927824 freed_requested_bytes=7950576 live_requested_bytes=81977248` with rows 0/0, and x2 is `malloc=2503394 free=17907 live=2485487 requested_bytes=90085344 freed_requested_bytes=7940936 live_requested_bytes=82144408` with rows 454/7264, 81/1296, 69/1104, 1/40. The isolated good-versus-fault delta on the same current source is 605 blocks / 9704 bytes (compact 605/9704) for removed all, with per-site splits removed_build_export 454/7264, removed_extract_use 81/1296, removed_extern_collect 23/368, removed_extern_rewrite 23/368, removed_extern_merge 23/368, and removed_finish_root 1/40; the three extern-name site deltas sum to 69/1104 and the six site deltas sum to 605/9704; no other caller row changes and each fault emits current CLIF equal to the good child. The k34 `loader_records` rows `D$$cmp_2floader$$mlBuildExportMap`, `D$$cmp_2floader$$mlExtractUsePath`, `D$$cmp_2floader$$mlExternNameOf`, and `D$$cmp_2floader$$mlFinishRoot` move to 0 blocks / 0 bytes; `mlCollectExternName` 23/368 and `mlMergeExternForm` 9/216 stored tuples, `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, other `loader_records`, the rest of `raw_buf_list` with `stale element pointers`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 10 blocks / 184 bytes per cycle (compact 10/184) with per-site fault deltas removed_all 10/184, removed_build_export 0/0, removed_extract_use 0/0, removed_extern_collect 3/48, removed_extern_rewrite 3/48, removed_extern_merge 3/48, and removed_finish_root 1/40, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; the inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; k9 and k11 are single-compile file arms. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32. Fault compilers for removed_all, removed_build_export, removed_extract_use, removed_extern_collect, removed_extern_rewrite, removed_extern_merge, removed_finish_root, double_free, and before_read fail as expected; the double-free Valgrind pin is 23/1, the free-before-read Valgrind pin is 46/2, child k35 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k14 does not exercise `mlBuildExportMap` or `mlExtractUsePath`, k9 and k11 are single-compile file arms, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms; the release occurs in `mlLoadProgram` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and post-cleanup residual status is not measured by this rung. The k35 gate-cost section extends the `bounded parallel policy group` and `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k35 timing arithmetic. Gate arms `K35a`, `K35b`, `K35c`, and `K35d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k35 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k36` tier is the `loader_records` stored loader record tuple cell release tier with a bounded gate-cost reduction. It rotates `talma_k35` into retained `tiers/talma_k35/` (102 files, copy identity 102/102, 102 pinned sha256 rows; the repository holds 89 retained tiers), keeps 104 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`) stores and releases the loader_records stored loader export and extern record tuple cell release at the end of `mlLoadProgram`: `mlFreeStoredCellsGo` and `mlFreeStoredCells` free each stored list element tuple cell once without reading tuple fields, `mlFreeModuleStoredCellsGo` walks the loaded-module list at `ctx + 8` and frees the export-name 4-tuple cells at `mod + 48` and the extern-name 2-tuple cells at `mod + 80`, and `mlReleaseStoredRecords` walks the external-table list at `ctx + 56`; the cleanup runs after `mlRewriteAllModules`, `mlValidateRootMain`, `mlDiagSet 0 0`, and the returned field captures, with no escaping pointer and no duplicate pointer freed; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k35/`, and the tier adds `current/test/k36_release.py` (emitting `K36 RELEASE OK`) and `current/test/k36_release_policy.py` (emitting `K36 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1364180 bytes sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`; immediate-parent fixed point from `tiers/talma_k35/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1362782 bytes sha256 `86352356e0217aa48604e217729513940d65f004aa53ae8bed11960d70c17fda`. Parent k35 self-compile heap totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704` with rows `mlCollectExportNamesGo` 454/14528, `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, `mlLoadProgram` 1/32, `mlAlloc` 12788/1023824, `mlPair` 8231/131696, `mlBuildExportMap` 0/0, `mlExtractUsePath` 0/0, `mlExternNameOf` 0/0, and `mlFinishRoot` 0/0; child k36 totals are `malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 freed_requested_bytes=7966712 live_requested_bytes=82297984` with stored rows `mlCollectExportNamesGo` 0/0, `mlCollectExternName` 0/0, `mlMergeExternForm` 0/0, `mlLoadProgram` 1/32, `mlAlloc` 12792/1024144, `mlPair` 8249/131984, and the four k35 helper rows 0/0. Cross-pair x1 is `malloc=2503394 free=18998 live=2484396 requested_bytes=90085344 freed_requested_bytes=7965752 live_requested_bytes=82119592` with stored rows 0/0, `mlLoadProgram` 1/32, `mlAlloc` 12788/1023824, and `mlPair` 8231/131696; x2 is `malloc=2508929 free=18545 live=2490384 requested_bytes=90264696 freed_requested_bytes=7951600 live_requested_bytes=82313096` with stored rows 454/14528, 23/368, and 9/216, `mlLoadProgram` 1/32, `mlAlloc` 12792/1024144, and `mlPair` 8249/131984. The added helper definitions and comments change the source-text counts of `mlAlloc` by 4/320 and `mlPair` by 18/288 (recorded separately as 4/320 and 18/288 source-text effect, not released tuples). The isolated good-versus-fault delta on the same current source is 486 blocks / 15112 bytes (compact 486/15112) for removed all, with per-site splits removed_export_names 454/14528, removed_extern_names 23/368, and removed_extern_table 9/216; the three site deltas sum to 486/15112; no other caller row changes and each fault emits current CLIF equal to the good child. The k35 `loader_records` rows `D$$cmp_2floader$$mlCollectExportNamesGo`, `D$$cmp_2floader$$mlCollectExternName`, and `D$$cmp_2floader$$mlMergeExternForm` move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, the four k35 helper rows, other `loader_records`, the rest of `raw_buf_list` with `stale element pointers` never read after cleanup, list backing blocks, list state cells, module records, context records, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 6 blocks / 120 bytes per cycle (compact 6/120) with per-site fault deltas removed_all 6/120, removed_export_names 0/0, removed_extern_names 3/48, and removed_extern_table 3/72, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good stored rows 0/0, and isolated fault deltas removed_all 32/840, removed_export_names 17/544, removed_extern_names 8/128, and removed_extern_table 7/168; the inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults, good stored rows 0/0, and isolated fault deltas removed_all 31/816, removed_export_names 17/544, removed_extern_names 8/128, and removed_extern_table 6/144; k9 and k11 are single-compile file arms. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, stored rows 0/0 for good and removed all, `mlLoadProgram` row 1/32, `mlAlloc` 1/104, and delta 0/0. Fault compilers for removed_all, removed_export_names, removed_extern_names, removed_extern_table, fault_double_free, and fault_before_read fail as expected; the double-free Valgrind pin is 1/1, the free-before-read Valgrind pin is 2270/5, child k36 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is later_charter_or_named_tool_requirement_for_leak_check_enabled_instrument, and no leak-clean claim is made. The single-input limitation is that k14 is the only fixed multi-compile input; k14 does not exercise `mlCollectExportNamesGo` (zero export forms), k9 and k11 are single-compile file arms, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms; the release occurs in `mlLoadProgram` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, and post-cleanup residual status is not measured by this rung. The k36 gate-cost section extends the `bounded parallel policy group` to K24b-K36b, extends the `bounded parallel release-runner group` to K27c-K36c, moves K35d into the bounded parallel all-policies group, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k36 timing arithmetic. Gate arms `K36a`, `K36b`, `K36c`, and `K36d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k36 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.
