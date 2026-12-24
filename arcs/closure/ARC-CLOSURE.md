# Closure arc closure record: leak and bottleneck closures

## Status and scope

This record closes the closure arc proposed in `arcs/closure/ARC-PROPOSAL.md`
and amended by `arcs/closure/ARC-AMENDMENT.md`. The arc closes or re-justifies
every carried leak and performance-bottleneck row in `docs/FINDINGS.md` under
the closure evidence rules of `arcs/closure/ARC-PROPOSAL.md`. Both frozen arc
records stay byte-identical. No carried row is deleted, and every closure
carries recorded evidence, an owner where the row is re-justified, a trigger,
a reopen condition, a falsifier, and a smallest counterexample check.

The delivered tiers are `talma_k1`, `talma_k2`, `talma_k3`, `talma_k4`,
`talma_k5`, and `talma_k6`. `talma_k1` opens the arc, adds `F077`, retires the
non-shipped CHAMP collision prototype findings, and closes the compiler-buffer
findings. `talma_k2` closes `F020`, `F027`, `F045`, and `F065` with a compiler
RC and drop-placement change. `talma_k3` closes `F069`, `F077`, `F013`, and
`F061` with a compiler literal and implicit-`malloc` change. `talma_k4` adds
the committed tool-shaped pre-tool workload corpus and closes `F037` and
`F051`. `talma_k5` closes `F078` with a compiler drop-placement change and the
`ARC-AMENDMENT.md` stage split. `talma_k6` measures or re-justifies `F004`,
`F008`, `F011`, `F029`, `F035`, `F072`, and `F074`, adds open tracking row
`F079` for the measured 40-byte leak on `reuse_buffer_nofire` (`closure:3`),
writes `current/BOTTLENECK_RESULTS.md`, and closes this arc with no compiler
source, seed, or workload timing behavior change.

## Delivered tiers

| tier | delivered change | closure contribution | records |
|---|---|---|---|
| `talma_k1` | rotates `talma_h3` to `tiers/talma_h3/`; no compiler source or seed change (copy identity 20/20, seed delta 0) | CHAMP fail-closed retirement `F043`/`F046`/`F066`; compiler-buffer measured bound `F049`/`F070`; `F077` register row | `tiers/talma_k1/PROPOSAL.md`, `tiers/talma_k1/FREEZE_READINESS.md` |
| `talma_k2` | changes `cmp/borrow`, `cmp/rc`, `cmp/reuse`; new seed 1266105 bytes sha256 `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27` | `F020`, `F027`, `F045`, `F065`; gates `K2a`-`K2f` | `tiers/talma_k2/PROPOSAL.md`, `tiers/talma_k2/FREEZE_READINESS.md`, `tiers/talma_k2/COMPILER_BENCHMARK.md` |
| `talma_k3` | changes `cmp/base` decimal formatting for `i64` min and `cmp/prelude` implicit `malloc` extern injection; new seed 1275431 bytes sha256 `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60` | `F069`, `F077`, `F013`, `F061`; gates `K3a`-`K3f` | `tiers/talma_k3/PROPOSAL.md`, `tiers/talma_k3/FREEZE_READINESS.md`, `tiers/talma_k3/COMPILER_BENCHMARK.md` |
| `talma_k4` | rotates `talma_k3` to `tiers/talma_k3/`; no compiler source or seed change (copy identity 20/20, seed delta 0); adds `benchmarks/workloads/` corpus | `F037`, `F051`; gates `K4a`-`K4d` | `tiers/talma_k4/PROPOSAL.md`, `tiers/talma_k4/FREEZE_READINESS.md`, `tiers/talma_k4/COMPILER_BENCHMARK.md` |
| `talma_k5` | rotates `talma_k4` to `tiers/talma_k4/` (40 files, copy identity 40/40); changes only `current/lib/cmp/borrow.talma`; new seed 1277522 bytes sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8` | `F078`; gates `K5a`, `K5b`, `K5c`; records `ARC-AMENDMENT.md` stage split | `current/PROPOSAL.md` retained `tiers/talma_k4/` detail, `current/FREEZE_READINESS.md` retained detail, retained `tiers/talma_k5/` snapshot |
| `talma_k6` | rotates `talma_k5` to retained `tiers/talma_k5/` (42 files, copy identity 42/42); no compiler source or seed change (copy identity 20/20, seed delta 0; seed 1277522 bytes sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`) | `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, `F074`; open tracking row `F079` (`closure:3`); gates `K6a`-`K6d`; `current/BOTTLENECK_RESULTS.md`; this record | `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/BOTTLENECK_RESULTS.md` |

## Baseline and seed chain

`(measured)` The `talma_k6` baseline is `main` at
`7fa8ada3a9f6cacf7ab22852ad566e7934f348e3` with a clean tree; `current/` held
`talma_k5` with 42 files; `tiers/` held 59 retained tiers and no
`tiers/talma_k5/`; `current/frozen.clif` was 1277522 bytes with sha256
`4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`.

Seed chain in delivery order:

| tier | parent seed | new seed size | new seed sha256 | delta |
|---|---|---|---|---|
| `talma_k1` | `talma_h3` 1232448 bytes sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` | 1232448 | `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` | 0 (copy identity 20/20) |
| `talma_k2` | `tiers/talma_k1/frozen.clif` 1232448 bytes | 1266105 | `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27` | +33657 |
| `talma_k3` | `tiers/talma_k2/frozen.clif` 1266105 bytes | 1275431 | `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60` | +9326 |
| `talma_k4` | `tiers/talma_k3/frozen.clif` 1275431 bytes | 1275431 | `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60` | 0 (copy identity 20/20) |
| `talma_k5` | `tiers/talma_k4/frozen.clif` 1275431 bytes | 1277522 | `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8` | +2091 |
| `talma_k6` | `tiers/talma_k5/frozen.clif` 1277522 bytes | 1277522 | `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8` | 0 (copy identity 20/20) |

`(derived)` Because the `talma_k6` compiler source and seed are byte-identical
to retained `tiers/talma_k5/` (copy identity 20/20, seed delta 0), the
parent-versus-child compiler benchmark delta is 0 (derived) by copy identity.
Falsifier: any compiler source or seed byte difference, or any emitted CLIF
sha difference. `current/COMPILER_BENCHMARK.md` stays unchanged and its
self-emit equals `current/frozen.clif` byte-for-byte.

## Carried closure-arc row disposition

| id | source | status | disposition | evidence pointer | owner / trigger where re-justified |
|---|---|---|---|---|---|
| `F020` | prereqs:7:20 | resolved | closed in `talma_k2`: direct String-literal temporary leak fixed; `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, Valgrind clean; gate `K2c` | `current/FREEZE_READINESS.md` retained k2 detail, `tiers/talma_k2/FREEZE_READINESS.md`, `current/test/f020_literal_temp.talma`, `tiers/talma_s3/test/u2_wrappers.talma`, `tiers/talma_s3/test/u4_decode.talma` | n/a |
| `F027` | prereqs:7:27 | resolved | closed in `talma_k2`: `MFL 5 1 4` and `MFL 1 0 1` fixed; balance and Valgrind clean; gate `K2b` | `tiers/talma_k2/FREEZE_READINESS.md`, `current/test/owned_diag_helper_param.talma`, `current/test/f027_errcode_min.talma` | n/a |
| `F043` | prereqs:7:43 | resolved | retired in `talma_k1`: shipped `arcs/prereqs/lib/std/pre/champ_map.talma` fails closed with `exit 136`; draft non-shipped; trap fixture exits 136 | `current/FREEZE_READINESS.md`, `arcs/closure/ARC-PROPOSAL.md`, `arcs/prereqs/lib/std/pre/champ_map.talma`, `tiers/talma_r5/test/champ_collision_trap.talma` | n/a |
| `F045` | prereqs:7:45 | resolved | closed in `talma_k2`: `MFL 17 1 16` tail-builder leak fixed to `MFL 17 17 0`; Valgrind clean; gate `K2d` | `tiers/talma_k2/FREEZE_READINESS.md`, `current/test/f045_tail_builder.talma` | n/a |
| `F046` | prereqs:7:46 | resolved | retired in `talma_k1`: CHAMP arbitrary collision buckets deferred; shipped guard `exit 136`; draft non-shipped; recorded prototype `MFL 17 14 3` | `current/FREEZE_READINESS.md`, `arcs/closure/ARC-PROPOSAL.md`, `tiers/talma_r5/test/diagnostics/champ_collision_leak/champ_map_draft.talma` | n/a |
| `F049` | prereqs:7:49 | resolved | closed in `talma_k1` by measured compiler-buffer bound and derived geometric growth: 151192 KiB peak RSS, 114703032 requested bytes, `bufGrow`/`listGrow` process-lifetime rationale | `benchmarks/compiler/RESULTS.md`, `current/FREEZE_READINESS.md`, `arcs/closure/ARC-PROPOSAL.md` | reopen on later compile-memory bound or measured peak RSS/live-bytes increase |
| `F065` | compiler:7:14 | resolved | closed in `talma_k2` with the same `MFL 5 1 4` and `MFL 1 0 1` evidence as `F027`; Valgrind clean; gate `K2b` | `tiers/talma_k2/FREEZE_READINESS.md`, `current/test/owned_diag_helper_param.talma`, `current/test/f027_errcode_min.talma` | n/a |
| `F066` | compiler:7:15 | resolved | retired in `talma_k1`: shipped CHAMP fails closed with `exit 136`; draft non-shipped; trap fixture exits 136; collision buckets deferred | `current/FREEZE_READINESS.md`, `arcs/closure/ARC-PROPOSAL.md`, `tiers/talma_r5/test/champ_collision_trap.talma` | n/a |
| `F070` | compiler:7:19 | resolved | closed in `talma_k1` by the same measured memory bound and geometric-growth rationale as `F049`; 632428 source bytes and 1232448 emitted CLIF bytes recorded | `benchmarks/compiler/RESULTS.md`, `current/FREEZE_READINESS.md`, `arcs/closure/ARC-PROPOSAL.md` | reopen on later compile-memory bound or measured peak RSS/live-bytes increase |
| `F004` | prereqs:7:4 | resolved | re-justified in `talma_k6`: AVL retained; r5 measured largest-size deltas recorded; current-seed functional cross-check reproduces byte-equal `R5-CANON`; no pinned `std/map`/`std/set` replacement | `current/BOTTLENECK_RESULTS.md`, `arcs/prereqs/MAP-SET-VERDICT.md` §8, `tiers/talma_r5/RESULTS.md` | owner phase-2 `bdu`/`bjq` or later library tier; trigger first named tool workload measurement at three or more sizes or pre-application performance milestone |
| `F008` | prereqs:7:8 | resolved | re-justified in `talma_k6`: one 48-byte `Stat` cell per `statPath` call measured (`MFL 1 1 0`, requested 48); `dir_walk` balanced at 1024 and 4096 files; `F078` original leak fixed | `current/BOTTLENECK_RESULTS.md`, `arcs/prereqs/FAILURE-CHANNEL.md` §8, `current/test/f078_stat_binding_drop.talma`, `benchmarks/workloads/RESULTS.md` | owner phase-2 `bdu` measurement or item 6 / API later tier; trigger measured phase-2 workload where per-stat allocation blocks comparison or item 6 threads/API revisits `Stat` |
| `F011` | prereqs:7:11 | resolved | re-justified in `talma_k6`: recorded non-fire mechanism is the GATE-A raw `ptr` field exclusion in `current/lib/cmp/reuse.talma:66-106`; `arrRebuild` and `bufRebuild` emit zero `store.i64`; positive control fires with two stores and exit 7; the measured 40-byte leak on `reuse_buffer_nofire` is tracked separately as open `F079` (`closure:3`), not accepted under resolved `F011`; no reuse claim | `current/BOTTLENECK_RESULTS.md`, `current/lib/cmp/reuse.talma`, `tiers/talma_c3/test/arr_rebuild.talma`, `tiers/talma_r8/test/reuse/reuse_buffer_nofire.talma`, `tiers/talma_tier18/test/reuse/reuse_fires_clean.talma` | owner compiler/reuse tier; trigger named tool requirement needing reuse on `Array`/`Buffer` or later fired-reuse probe with clean soundness |
| `F029` | prereqs:7:29 | resolved | re-justified in `talma_k6`: one-cell `Stat` 48 bytes per call and module-private single-threaded `osPathScratch`/`osStatScratch` on both Linux targets; no thread-safety claim | `current/BOTTLENECK_RESULTS.md`, `platform/lib/targets/linux-glibc-x86_64/std/os.talma:18-19,111-125`, `platform/lib/targets/linux-glibc-aarch64/std/os.talma:18-19,111-125`, `arcs/prereqs/STRUCTURE-REGISTRY.md` | owner phase-2 `bdu` / item 6 threads / API later tier; trigger item 6 threads or phase-2 measurement revisits `Stat` carrier and scratch |
| `F035` | prereqs:7:35 | resolved | re-justified in `talma_k6`: helper calls are direct `formatScalar`/`formatInt`; instruction delta is constant 1701.0 per record across 200000, 2000000, and 20000000 records; outputs byte-equal; `w8_format_pure` allocates 0 0 0 0 | `current/BOTTLENECK_RESULTS.md`, `benchmarks/strings/format_ops/format_ops.talma`, `benchmarks/strings/format_ops_raw.talma`, `tiers/talma_s4/RESULTS.md`, `tiers/talma_s4/test/w8_format_pure.talma` | owner later library/API or performance tier; trigger pre-application performance milestone or named tool workload where formatting helper overhead is measured to matter |
| `F037` | prereqs:7:37 | resolved | closed in `talma_k4`: committed pre-tool workload corpus, protocol, runner, results, output equality, no timing threshold; gates `K4b`/`K4c`; not a phase-2 tool benchmark | `benchmarks/workloads/README.md`, `benchmarks/workloads/RESULTS.md`, `benchmarks/workloads/run.sh`, `current/FREEZE_READINESS.md` | n/a |
| `F051` | prereqs:7:51 | resolved | closed in `talma_k4` with the same pre-tool workload corpus evidence as `F037`; gates `K4b`/`K4c`; not a phase-2 tool benchmark | `benchmarks/workloads/README.md`, `benchmarks/workloads/RESULTS.md`, `benchmarks/workloads/run.sh`, `current/FREEZE_READINESS.md` | n/a |
| `F072` | compiler:7:21 | resolved | recorded in `talma_k6`: CI run durations 602 s/111 s (k5 merge), 520 s/106 s (k4 merge), 7-8 s docs-only fast path; local gate timing and projection; timeouts stay 20/15; no timing pass/fail assertion | `current/BOTTLENECK_RESULTS.md`, `current/FREEZE_READINESS.md`, `.github/workflows/ci.yml`, `current/test/ci_policy.py` | owner gate maintainer; trigger `check` approaches 14m00s warning reference or 16-minute 80% ceiling, timeout failure, or assertion would be dropped or weakened |
| `F074` | compiler:7:23 | resolved | recorded/re-justified in `talma_k6`: derived `O(M^2)` graph and `O(N)` lookup/rewrite bounds; fixed-N=1000 measurement at K=10/20/40 gives step ratios 0.98x and 1.02x; committed module and single-file rows close; no throughput claim | `current/BOTTLENECK_RESULTS.md`, `arcs/compiler/ARC-PROPOSAL.md` §4.4, `tiers/talma_x7/test/module_manifest.tsv`, `current/COMPILER_BENCHMARK.md` | owner loader tier or measurement owner; trigger any performance claim or measured superlinear bound violation |
| `F013` | prereqs:7:13 | resolved | closed in `talma_k3`: parent exits 139 on data-without-`malloc` fixture; child injects implicit `malloc`, output `F013 ok`, `MFL 1 1 0`, Valgrind clean; gate `K3d` | `tiers/talma_k3/FREEZE_READINESS.md`, `current/test/f013_data_no_malloc.talma` | n/a |
| `F061` | compiler:7:10 | resolved | closed in `talma_k3`: parent exits 139; child compiles raw `ptr` field fixture, output `ABCD`, `MFL 2 2 0`, Valgrind clean; raw `ptr` fields remain unowned; gate `K3d` | `tiers/talma_k3/FREEZE_READINESS.md`, `current/test/f061_raw_ptr_field.talma`, `current/test/f013_data_no_malloc.talma` | n/a |
| `F069` | compiler:7:18 | resolved | closed in `talma_k3`: parent emits malformed i64-min CLIF and assembler rejects; child emits `iconst.i64 -9223372036854775808`; program exits 0; Valgrind clean; gate `K3b` | `tiers/talma_k3/FREEZE_READINESS.md`, `current/test/f069_i64min.talma` | n/a |
| `F077` | closure:1 | resolved | added in `talma_k1`; closed in `talma_k3`: parent exits 139 on tuple/destructuring with no `malloc`; child injects implicit `malloc`, output `F077 ok`, `MFL 3 0 3` on the raw tuple scratch control and Valgrind three 16-byte lost raw scratch blocks without invalid access; gate `K3c` and shared `K3d` | `tiers/talma_k3/FREEZE_READINESS.md`, `current/test/f077_tuple_no_malloc.talma`, `current/FREEZE_READINESS.md` | n/a |
| `F078` | closure:2 | resolved | added and closed in `talma_k5`: parent `MFL 1 0 1` and `MFL 1108 45 1063`; child `MFL 1 1 0` and `MFL 1108 1108 0`; nested-let control balanced; `dir_walk` outputs equal; gates `K5a`-`K5c`; one-cell `Stat` `F008`/`F029` moved to `talma_k6` | `current/FREEZE_READINESS.md` retained k5 detail, `current/COMPILER_BENCHMARK.md`, `current/test/f078_stat_binding_drop.talma`, `current/test/f078_nested_let_control.talma`, `arcs/closure/ARC-AMENDMENT.md` | n/a |
| `F079` | closure:3 | resolved | closed in `talma_k16`: retained `tiers/talma_r8/RESULTS.md` and `tiers/talma_r8/FREEZE_READINESS.md` are the before-failing historical records, while closure evidence is in `current/FREEZE_READINESS.md`, `current/BOTTLENECK_RESULTS.md`, and the two new fixtures `current/test/f079_buffer_rebuild_drop.talma` and `current/test/f079_buffer_rebuild_control.talma`; tracked open in `talma_k6` for the measured 40-byte leak; before-failing parent k14 `MFL 3 2 1` and `definitely lost: 40 bytes in 1 blocks`; after-passing child k16 `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, `MFL 3 3 0`, Valgrind clean, byte-identical output; bound-let control `MFL 3 3 0` on both; `K16b` structural guard and three fault compilers compiled, linked, run, and rejected; no accepted exception under `F011`, `F027`, or `F065` | `current/FREEZE_READINESS.md`, `current/BOTTLENECK_RESULTS.md`, `docs/FINDINGS.md`, `current/test/f079_buffer_rebuild_drop.talma`, `current/test/f079_buffer_rebuild_control.talma`, `tiers/talma_r8/test/reuse/reuse_buffer_nofire.talma` | n/a; resolved in `talma_k16`; trigger named tool need or later ownership/RC tier; falsifier reproducer or control leak, invalid access, double drop, or passing fire-on-fault arm |

## Findings register mapping summary

`docs/FINDINGS.md` carries 79 rows: 51 mapped from
`arcs/prereqs/ARC-CLOSURE.md` §7 (`prereqs:7:1` through `prereqs:7:51`), 25
mapped from `arcs/compiler/ARC-CLOSURE.md` §7 (`compiler:7:1` through
`compiler:7:25`), plus `closure:1` (`F077`), `closure:2` (`F078`), and
`closure:3` (`F079`, status `resolved` in `talma_k16`), for
`rows=79 sources=prereqs=51,compiler=25,closure=3`. Kind counts are leak=10,
performance=9, correctness=28, diagnostic=12, compatibility=20. Every carried
source row is mapped once, every closure key is unique and contiguous from 1,
no row is deleted, and each row's carried disposition text stays unchanged.
The validators are `current/test/findings_policy.py`,
`current/test/closure_policy.py`, and `current/test/bottleneck_policy.py`.

## Bottleneck stage detail

`current/BOTTLENECK_RESULTS.md` records the full `talma_k6` bottleneck stage:
disposition class, measurement or derivation, command, instrument, caps,
variance, instrument limits, owner, trigger, reopen condition, falsifier, and
smallest counterexample check for `F004`, `F008`, `F011`, `F029`, `F035`,
`F072`, and `F074`; it records open finding `F079` (`closure:3`) for the
40-byte leak on `reuse_buffer_nofire`. Its `At a glance` table and
`Non-claims` section are authoritative for the `talma_k6` stage.

## Frozen records

The frozen records stay unchanged with these sha256 values:

| record | sha256 |
|---|---|
| `arcs/closure/ARC-PROPOSAL.md` | `3f98a657601d7d3051f2a004507555c41cad8b7ccea368b7d52e1c72612cff35` |
| `arcs/closure/ARC-AMENDMENT.md` | `8da9be3b5810c97dd612a0ec8127f767b4030b5c029828f8f3ebfd05f00879a8` |
| `benchmarks/workloads/RESULTS.md` | `10240e074d43dfe69503d957e55c0a28915c2c01b3cf6e1eaa6b3261e3256d7e` |
| `benchmarks/workloads/dir_walk/dir_walk.talma` | `03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7` |
| `benchmarks/compiler/RESULTS.md` | `4053e87d97bef6d9d24f1ada7e83c451981a4293b6ef0bdf82e3a482b67c793b` |

`current/test/closure_policy.py` pins all five hashes; the gate fault arms
reject mutations to `ARC-PROPOSAL.md`, `ARC-AMENDMENT.md`,
`benchmarks/workloads/RESULTS.md`, `benchmarks/workloads/dir_walk/dir_walk.talma`,
and `benchmarks/compiler/RESULTS.md`.

## Compiler benchmark delta history

| tier | parent-versus-child compiler benchmark delta | basis |
|---|---|---|
| `talma_k1` | 0 (derived) | copy identity 20/20 against `tiers/talma_h3/`, seed delta 0; falsifier any source or seed byte difference or emitted CLIF sha difference |
| `talma_k2` | measured | `tiers/talma_k2/COMPILER_BENCHMARK.md` parent-versus-child record with `--parent-seed` |
| `talma_k3` | measured | `tiers/talma_k3/COMPILER_BENCHMARK.md` parent-versus-child record with `--parent-seed` |
| `talma_k4` | 0 (derived) | copy identity 20/20 against `tiers/talma_k3/`, seed delta 0; `current/COMPILER_BENCHMARK.md` byte-identical to retained `tiers/talma_k3/COMPILER_BENCHMARK.md` |
| `talma_k5` | measured | `current/COMPILER_BENCHMARK.md` parent-versus-child record: self-compile median -0.02%, peak RSS 0.00%, interposer counts 0.00%, scaling medians within -2.26% to +1.99%, no metric above the 10% margin |
| `talma_k6` | 0 (derived) | copy identity 20/20 against `tiers/talma_k5/`, seed delta 0; `current/COMPILER_BENCHMARK.md` unchanged; falsifier any source or seed byte difference or emitted CLIF sha difference |

## CI timing summary

`(measured)` Runs from `gh run view`: k5 merge run `51197663069` (`32df7a7`)
`check` 2026-12-22T23:27:35Z to 23:37:37Z = 602 s (10m02s) and
`platform-arm64` 23:27:34Z to 23:29:25Z = 111 s (1m51s); ledger run
`51197675427` (`733378e`) docs-only fast path 7 s and 7 s; baseline main run
`51206474042` (`7fa8ada`) docs-only fast path 8 s and 7 s; k4 merge run
`51183798596` (`33a7f74`) 520 s (8m40s) and 106 s (1m46s). Local `talma_k5`
full-gate real time is 293.90 s and local `talma_k4` is 281.41 s; local
`talma_k6` full-gate real time is 292.47 s (addition -1.43 s against k5 and
11.06 s against k4; earlier passing run 322.29 s, addition 28.39 s against k5
and 40.88 s against k4), and local `talma_k6` static check real time is 0.25
s. Projected `check` using the larger observed addition is 602 + 28.39 =
630.39 s and projected `platform-arm64` is 111 s. `.github/workflows/ci.yml` timeouts stay 20
minutes for `check` and 15 minutes for `platform-arm64`, with 80% ceilings of
16 minutes (960 s) and 12 minutes (720 s). Projected `check` stays at or below
13 minutes (780 s) and projected `platform-arm64` at or below 2 minutes (120
s); no CI job asserts a timing pass/fail threshold.

## Closure criteria

The arc closes when all of the following hold:

- Every carried row of `arcs/closure/ARC-PROPOSAL.md` plus `F077` and `F078`
  is mapped once in `docs/FINDINGS.md` with unchanged carried disposition text;
  row `F079` (`closure:3`) carried the before-failing `MFL 3 2 1`
  and Valgrind `definitely lost: 40 bytes in 1 blocks` evidence and the
  after-passing requirement `MALLOC == FREE`, `LIVE == 0`, Valgrind clean,
  `MFL 3 3 0`, and a fire-on-fault arm; it was tracked open at the `talma_k6`
  freeze with no closure in `talma_k6` and was resolved in `talma_k16`.
- Every leak and correctness row has before-failing and after-passing
  evidence, interposer and Valgrind evidence where available with host skips
  named, and fire-on-fault arms for gate changes.
- `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, and `F074` each carry a
  recorded measurement or recorded re-justification with disposition class,
  command, instrument, caps, variance, instrument limits, owner, trigger,
  reopen condition, falsifier, and smallest counterexample check in
  `current/BOTTLENECK_RESULTS.md`.
- Frozen records match their pinned sha256 values and `ARC-PROPOSAL.md` and
  `ARC-AMENDMENT.md` stay byte-identical.
- `talma_k6` changes no compiler source, seed, or workload timing behavior;
  copy identity against `tiers/talma_k5/` is 20/20 with seed delta 0.
- CI keeps its 20-minute and 15-minute timeouts, contains no timing pass/fail
  assertion, and its projected durations stay under the 16-minute and
  12-minute 80% ceilings.
- All static policies, gate arms `K6a`-`K6d`, and the full correctness gate
  exit 0 with no assertion dropped or weakened.

## Falsifier

Any carried row missing or mapped more than once, any carried disposition
text changed, any frozen record sha256 changed, any required evidence token or
status lost, a `Stat` allocation not 48 bytes or not one per `statPath` call,
a clean fixture with `LIVE > 0` or `MALLOC != FREE`, an invalid access or
unrecorded leak, `dir_walk` output mismatch, reuse unexpectedly firing on the
`Array`/`Buffer` reproducers, a non-firing reuse control, a measured loader
step ratio above the derived bound, a compiler source or seed byte difference
from `tiers/talma_k5/`, a CI timing pass/fail rule, or a policy fire-on-fault
mutation that passes refutes this closure record.

## Non-claims

- No phase-2 tool benchmark is claimed; no phase-2 tool benchmark is
  implemented, and `bdu`, `bfd`, `bjq`, and `bgrep` live in separate
  repositories with no phase-2 tool measurement claimed.
- No performance claim is made beyond the recorded measurements and their
  conditions.
- No timing threshold and no timing pass/fail rule is asserted in CI or in the
  closure records.
- No pinned `std/map` or `std/set` replacement is claimed.
- No `Array`/`Buffer` reuse claim and no thread-safety claim is made; `F079`
  (`closure:3`) was tracked open at the `talma_k6` freeze for the measured
  40-byte leak on `reuse_buffer_nofire`, was not closed in `talma_k6`, and was
  resolved in `talma_k16`.
- No compiler source, seed, or workload timing behavior change occurs in
  `talma_k6`.
