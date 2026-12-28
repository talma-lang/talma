# talma_k29 gate-cost reduction

## k29 scope and rotation

`talma_k29` is the gate-cost reduction tier. It rotates `talma_k28` into retained
`tiers/talma_k28/` (88 files, copy identity 88/88, 88 pinned sha256 rows; the
repository holds 82 retained tiers), keeps 90 files in `current/`, and changes
0 changed compiler-source files among 19 compiler source files (18
`current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other
than `loader.talma`, and `current/src/compiler.talma`), including unchanged
`current/lib/cmp/loader.talma` (sha256
`399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728`). `current/frozen.clif` is
unchanged seed 1360245 bytes sha256
`fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`;
immediate-parent fixed point from `tiers/talma_k28/frozen.clif` holds
`clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass
from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A`
1358847 bytes sha256
`b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5`. In this tier no
compiler pass or translation rule changed; `current/COMPILER_BENCHMARK.md`,
`current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`,
`current/test/k14_select_probe.talma`, and `current/test/k9_compiler_probe.talma`
stay unchanged. The tier adds `current/GATE_COST.md` and
`current/test/k29_gate_cost_policy.py` (emitting `GATE COST POLICY OK`) with
gate arms `K29a`, `K29b`, `K29c`, and `K29d`. This file is a timing record only,
not a pass/fail threshold; there is no timing pass/fail threshold, no timing
threshold, and no CI timing assertion are added.

## k29 mechanisms

The reduced gate uses four bounded mechanisms. The first is warm assembler
target reuse for O5b: after an immutable input check over `assembler/Cargo.toml`,
`assembler/Cargo.lock`, and `assembler/src/main.rs`, the scratch build copies
the warm `assembler/target` into scratch, removes stale or poisoned scratch
package outputs and fingerprints, keeps the scratch manifest package rename and
source, and verifies the scratch manifest provenance. The second is a bounded
parallel measurement group for K21c, K22c, and K23c and a bounded parallel
release-runner group for K24c, K25c, and K26c, with deterministic
output replay, byte-identical reports and outputs relative to serial execution,
and child failure propagation. The third is a validated heap and multi-compile
cache with input-hash keys covering seed, source, expected emit or input,
driver, mark, and compiler library files, plus a sidecar report digest; stale,
truncated, malformed, or cross-input poisoned entries are rejected or
recomputed, and concurrent writes use unique temporary names with atomic
replace. The fourth is immutable-report Valgrind pin reuse verified by immutable
tier and input hashes, as in the k27 and k28 pin reuse; the release runners also
overlap independent Valgrind and fault work in bounded thread pools while
preserving deterministic report output.

## k29 local baseline and final timing

before_real=559.68
after_real=472.80
reduction_seconds=86.88
baseline_check_seconds=1139
projected_check_seconds=940
projection_below_1020=yes
projection_below_960=yes
instrument=/usr/bin/time -p
host=local 32-core x86_64 Linux host, same host and session for baseline and final
session=k29 local baseline and final measurement session on 2026-12-25, same host
conditions=serial host conditions with the existing gate commands and no other heavy workload
instrument_limits=/usr/bin/time -p reports wall time with hundredth-second precision; timestamped stdout lines are buffered by step boundaries and rounded to hundredths of a second; the projected CI value is arithmetic from the local reduction, not a CI measurement threshold
command=bash current/check-step.sh

## k29 per-step timing table

Baseline and final per-step values are measured by the timestamped gate output on
the same host and session; the changed arms are O5b, K21c, K22c, K23c, K24c,
K25c, K26c, K27c, and K28c.

| step | before_seconds | after_seconds | note |
| --- | --- | --- | --- |
| O5b | 33.07 | 12.80 | warm target reuse, scratch manifest provenance, parallel parent and mutant scratch builds |
| K21c | 12.76 | 12.77 | bounded K21c-K23c parallel measurement group member |
| K22c | 8.34 | 8.35 | bounded K21c-K23c parallel measurement group member |
| K23c | 2.56 | 1.98 | bounded K21c-K23c parallel measurement group member |
| K24c | 24.21 | 16.26 | bounded K24c-K26c parallel release-runner group member |
| K25c | 28.13 | 20.18 | bounded K24c-K26c parallel release-runner group member |
| K26c | 29.23 | 21.31 | bounded K24c-K26c parallel release-runner group member |
| K27c | 24.17 | 20.12 | serial after K26c report exists, immutable pin reuse, concurrent Valgrind overlap |
| K28c | 19.13 | 15.06 | serial after K27c report exists, immutable pin reuse, concurrent Valgrind overlap |
| K21c_K23c_group | 23.66 | 12.77 | serial sum versus bounded group wall time |
| K24c_K26c_group | 81.57 | 21.31 | serial sum versus bounded group wall time |

## k29 projection arithmetic

The conservative CI baseline is 1139 seconds for the `check` job and 1135
observed seconds at the main merge. With local `before_real=559.68` and
`after_real=472.80`, `d = after_real - before_real = -86.88` and
`projected_check_seconds = 1139 + ceil(d * 2.3) = 1139 + ceil(-199.824) = 940`.
The projection arithmetic is `1139 + ceil(d * 2.3)`; 940 is strictly below
1020 and below 960. The projection is arithmetic from the local reduction and
is not a timing pass/fail threshold.

## k29 CI durations and timeouts

check_ci_observed_seconds=904
platform_arm64_ci_observed_seconds=107
PR #32 head `e2060542914c7c98a30a4649a52226ac8f93dc45` observed durations:
`check` 904 s (15m04s) and `platform-arm64` 107 s (1m47s), against the
conservative 1139 s `check` baseline. Baseline CI durations observed on main
merge `f1ee496d0093cc91c1f380ea7c77c18d1a7db70d`: `check` 1135 s (18m55s) and
`platform-arm64` 117 s (1m57s); docs-only ledger commit
`ea3654de47888bbd3b4a2b870d859bae9b18aa6b`: `check` 9 s and `platform-arm64` 10 s. The inherited CI jobs and timeouts are preserved:
`check` timeout 20 minutes, `platform-arm64` timeout 15 minutes, runner labels
`ubuntu-latest` and `ubuntu-24.04-arm`, and gate commands `bash
current/check-docs.sh`, `bash assembler/check-step.sh`, `bash
current/check-step.sh`, and `bash tiers/talma_o6/check-platform.sh`. No CI job
gains a timing assertion or timing pass/fail threshold.

## k29 mechanism evidence and fire-on-fault arms

Positive evidence: serial and parallel release-runner outputs are byte-identical,
each child prints deterministic output in a fixed replay order, the parallel
group propagates a child nonzero exit with that child's diagnostic, a cache miss
and cache hit produce byte-identical reports, unchanged inputs hit the cache and
changed inputs recompute, stale, truncated, malformed, and cross-input poisoned
cache entries are rejected or recomputed, concurrent cache writes use
concurrency-safe unique temporary names and atomic replace, immutable-report
hash and pin poison is rejected, and O5b warm target stale or poisoned scratch
outputs are rejected or rebuilt while the scratch manifest probe verifies
provenance. Fire-on-fault arms cover each mechanism and the static policy
rejects mutated record tokens, missing measurements, a false reduction claim, a
mutated `timeout-minutes`, a removed CI job, changed compiler source or seed,
retained pin drift, and extra or missing current files.

## k29 instrument, conditions, and non-claims

Measurements use `/usr/bin/time -p` and timestamped gate output on the same
host and session, with conditions recorded above and instrument limits stated
above. The reductions are measured local wall-time records; the projection is
arithmetic with the conservative 1139 s CI baseline and is not a CI timing
assertion. In this tier no target is marked met, `T-C3 is not met`, `F049` and `F070` remain
`carried` with a k29 no-release/no-compiler-change statement, `F079` remains
`resolved` with `closure:3`, and `rows=79` with `closure=3` remain. The tier
makes no compiler source, seed, benchmark record, fixed input, or ownership
release change; candidate 2 slice 2 stays deferred and candidate 3 root-drop
implementation has not started. Gate arms `K29a`, `K29b`, `K29c`, and `K29d`
cover rotation and identity, static policy, mechanism proof, and docs/root fault
arms. `OUTCOME T-C3=not met`.

## k30 gate-cost reduction

This section records the bounded k30 gate-cost reduction for the `talma_k30`
`mlLoadModule` label-tuple release tier. The tier rotates `current/` into
retained `tiers/talma_k29/` with copy identity 90/90 and 90 pinned sha256 rows,
leaving 83 retained tiers, and makes exactly 1 changed compiler-source file
among 19 compiler source files. `current/` holds 92 files and the k30 release
runner emits `K30 RELEASE OK` while the policy emits `K30 RELEASE POLICY OK`.
The k30 seed is 1360269 bytes with sha256 0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75;
parent heap attribution is malloc=2488148 free=11777 live=2476371 and child
heap attribution is malloc=2489044 free=11796 live=2477248. The release
evidence records 19/304 `mlLoadModule` release blocks before and 0/0 after,
with isolated branches 1/16 and 18/288; it adds `loader_records` ownership
records and leaves `mlLoadProgram` 1/32 unchanged. The release
runner's `self-compile free` delta and its `--leak-check=no` Valgrind scope
are recorded in `current/COMPILER_BENCHMARK.md` and
`current/OWNERSHIP_RELEASE.md`; `rows=79` and `closure:3` remain, with `F049`
and `F070` carried, `F079` resolved, `candidate 2 slice 2` explicitly deferred
with a remaining-debt note, `candidate 3 root-drop implementation has not
started`, `no target is marked met`, and `OUTCOME T-C3=not met`.

The k30 gate-cost reduction uses two bounded doc-policy groups: the
`bounded parallel doc-policy group` K8d-K10d and the bounded parallel
doc-policy group K11d-K14d. Each group runs independent doc-policy arms in a
bounded parallel set, replays child stdout and stderr in tag order for
deterministic output, propagates child failure, and preserves each arm's fault
count through explicit per-child fault files (K8d 8, K9d 8, K10d 8, K11d 8,
K12d 10, K13d 10, K14d 22). The shared positive policy cache uses a
concurrency-safe policy cache with per-script `flock` locks and atomic
unique-temporary writes, so concurrent doc-policy arms read one validated
cache entry without partial files. Inherited K29 mechanisms are preserved:
warm assembler target reuse, K21c-K23c and K24c-K26c parallel groups, the
validated heap and multi-compile cache, and immutable-report Valgrind pin
reuse. There is no timing threshold and no CI timing assertion added.

The tier adds arms `K30a`, `K30b`, `K30c`, and `K30d`; `K30a` covers rotation,
pins, current 92-file list, allowlist, immediate-parent fixed point, and 14
fault arms; `K30b` covers the static release policy and 18 fault arms;
`K30c` covers the release runner, heap attribution, fault compilers, stdin
control, multi-compile, Valgrind pins, and 5 fault arms; `K30d` covers all
policies, history tokens, docs/root/findings/benchmark/license faults, preserved K29 findings-row
assertion fault, and 12 mechanism fault arms.

k30_before_real=472.86
k30_after_real=468.70
k30_reduction_seconds=4.16
k30_local_delta=-4.16
k30_projection_check=1130
k30_projection_under_1140=yes
k30_parallel_groups_saved=40.09
instrument=/usr/bin/time -p
host=local 32-core x86_64 Linux host, same host and session for baseline and final
session=k30 local baseline and final measurement session on 2026-12-25, same host
conditions=serial host conditions with the existing gate commands and no other heavy workload
instrument_limits=/usr/bin/time -p reports wall time with hundredth-second precision; the projected CI value is arithmetic from the local reduction, not a CI measurement threshold
command=bash current/check-step.sh

## k30 projection arithmetic and CI preservation

Two full local `/usr/bin/time -p` measurements are recorded under the same
local 32-core host conditions. The earlier run before the record-only arithmetic
update measured `real 462.43 s`: `k30_local_delta=-10.43`,
`k30_reduction_seconds=10.43`, projection `1139 + ceil(-10.43 * 2.3) = 1116`
and observed-1100 baseline projection `1077`. The exact-head rerun on commit
`52d953f263549e835f84fa021b1970d9b61ba2dc` after that record-only update
measured `real 468.70 s`: `k30_local_delta=-4.16`,
`k30_reduction_seconds=4.16`, projection `1139 + ceil(-4.16 * 2.3) = 1130`
(10 s below 1140) and observed-1100 baseline projection `1091`. The reported
fields below reflect the exact-head `468.70/-4.16/1130` measurement.

The conservative CI baseline is 1139 seconds for the `check` job. With local
`k30_before_real=472.86` and `k30_after_real=468.70`, the local delta is
`k30_local_delta=-4.16` (`k30_reduction_seconds=4.16`); the projection is
`1139 + ceil(-4.16 * 2.3) = 1139 + ceil(-9.568) = 1130`, strictly below 1140
(`k30_projection_under_1140=yes`). The bounded parallel doc-policy reduction
groups contribute `k30_parallel_groups_saved=40.09` seconds against the
baseline serial arms: K8d-K10d 27.35 s serial to 10.22 s group wall (17.13 s
saved) and K11d-K14d 34.01 s serial to 11.05 s group wall (22.96 s saved). The
derived new K30 runner contribution is 35.93 seconds (`40.09 - 4.16`),
including K30a-K30d; the earlier 10.43 s delta corresponds to 29.66 seconds.
The net exact-head local delta remains -4.16 seconds and the measured
K21c-K23c and K24c-K26c inherited groups remain 12.65 s and 21.50 s wall. The
inherited CI jobs, timeouts, runner labels, and gate commands are preserved;
no CI job gains a timing assertion or timing pass/fail threshold. No target is
marked met and `OUTCOME T-C3=not met`.

## k30 mechanism evidence and fire-on-fault arms

Positive evidence: each parallel group replays child output in deterministic
tag order, child failure propagates with the failing child diagnostic, fault
counts match K8d=8, K9d=8, K10d=8, K11d=8, K12d=10, K13d=10, and K14d=22,
and the concurrency-safe policy cache runs eight concurrent readers with no
temporary leftovers and recovers a stale partial cache entry. Fire-on-fault
arms cover K30a rotation and identity faults, K30b static policy faults
including a false projection claim (K30b 18 faults), K30c release report and
immutable-pin faults, K30d docs/root/findings/benchmark/license faults,
parallel child failure, partial cache recovery, and a mutated findings register
proving the preserved K29 `rows=79`/`closure=3` assertion rejects missing
markers (K30d 12 faults).
`current/GATE_COST.md` and `current/test/k30_release_policy.py` carry the
static checks; arms `K30a`, `K30b`, `K30c`, and `K30d` run in the gate.

## k31 gate-cost reduction

This section records the bounded k31 gate-cost reduction for the `talma_k31`
`mlEncodeId` result-tuple release tier. The tier rotates `current/` into
retained `tiers/talma_k30/` with copy identity 92/92 and 92 pinned sha256 rows,
leaving 84 retained tiers, and makes exactly 1 changed compiler-source file
among 19 compiler source files. `current/` holds 94 files and the k31 release
runner emits `K31 RELEASE OK` while the policy emits `K31 RELEASE POLICY OK`.
The k31 seed is 1360293 bytes with sha256 7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa;
parent k30 heap attribution is malloc=2489044 free=11796 live=2477248 and
child k31 heap attribution is malloc=2489876 free=11815 live=2478061. The
release evidence records 19/304 `mlEncodeId` release blocks before and 0/0
after, with isolated delta 19/304 and fixed input release 1/16 per cycle; it moves row `D$$cmp_2floader$$mlEncodeId` from 19 blocks / 304 bytes to 0 blocks / 0 bytes, while the rest of the `loader_records` family remains open debt, including `mlLoadProgram` 1/32 and the other loader rows. `current/GATE_COST.md`
records `rows=79` and `closure:3`, with `F049` and `F070` carried, `F079`
resolved, `candidate 2 slice 2` explicitly deferred with a remaining-debt
note, `candidate 3 root-drop implementation has not started`, `no target is marked met`,
and `OUTCOME T-C3=not met`.

The k31 gate-cost reduction adds a `bounded parallel release-runner group` for
K27c, K28c, K30c, and K31c after the K24c-K26c group, using immutable K26
report pins, per-runner output paths, and fault counts carried through files
(K27c=3, K28c=5, K30c=5, K31c=5). Each job uses its own temp/scratch output
paths, shared heap, multi-compile, and policy caches remain concurrency-safe,
stdout and artifact replay is deterministic and byte-identical to serial, and
a child nonzero exit stops siblings and fails the gate. Inherited k29 and k30
mechanisms are preserved: warm assembler target reuse, K21c-K23c and
K24c-K26c parallel groups, the validated heap and multi-compile cache,
immutable-report Valgrind pin reuse, the bounded parallel doc-policy group,
and the concurrency-safe policy cache. There is no timing threshold and no CI
timing assertion added.

The tier adds arms `K31a`, `K31b`, `K31c`, and `K31d`; `K31a` covers rotation,
pins, current 94-file list, allowlist, immediate-parent fixed point, and 14
fault arms; `K31b` covers the static release policy and 18 fault arms; `K31c`
covers the release runner, heap attribution, fault compilers, stdin control,
multi-compile, Valgrind pins, and 5 fault arms; `K31d` covers all policies,
history tokens, docs/root/findings/benchmark/license faults, preserved K29
findings-row assertion fault, parallel/cache mechanism proofs, and 12 fault
arms.

k31_before_real=461.07
k31_after_real=448.22
k31_reduction_seconds=12.85
k31_local_delta=-12.85
k31_projection_check=1110
k31_projection_under_1140=yes
k31_parallel_groups_saved=51.59
instrument=/usr/bin/time -p
host=local 32-core x86_64 Linux host, same host and session for baseline and final
session=k31 local baseline and final measurement session on 2026-12-26, same host
conditions=serial host conditions with the existing gate commands and no other heavy workload
instrument_limits=/usr/bin/time -p reports wall time with hundredth-second precision; the projected CI value is arithmetic from the local reduction, not a CI measurement threshold
command=bash current/check-step.sh

The local baseline was measured with `/usr/bin/time -p bash current/check-step.sh`
on the same host and session at `real 461.07 s` on clean main
`8c857437931d111ebb0d72c1af0a4926eb7b40d8` with in-session passing runs at
`real 442.53 s`, `real 446.55 s`, and the exact-head record run at
`real 448.22 s`. The exact-head fields above reflect `448.22 s`,
`k31_local_delta=-12.85`, `k31_reduction_seconds=12.85`, and
`k31_projection_check=1139 + ceil(-12.85 * 2.3) = 1110`, which is strictly
below 1140 (`k31_projection_under_1140=yes`); the same delta projects to 1071
against the 1100 s observation, 983 against the latest PR observation 1012 s,
and 848 against the main-merge observation 877 s. The earlier passing run at
`442.53 s` gives `k31_local_delta=-18.54` and projection
`1139 + ceil(-18.54 * 2.3) = 1097`; the `446.55 s` run gives
`k31_local_delta=-14.52` and projection `1106`, and the run on head
`aeedabc` at `real 441.46 s` gives `k31_local_delta=-19.61` and projection
`1139 + ceil(-19.61 * 2.3) = 1094` (1055 against 1100 s, 967 against 1012 s,
and 832 against 877 s). The full-gate run on current head `2870281` at
`real 442.25 s` gives `k31_local_delta=-18.82` and projection
`1139 + ceil(-18.82 * 2.3) = 1139 - 43 = 1096` (1057 against 1100 s, 969
against 1012 s, and 834 against 877 s). The post-K26c release-runner group measured
K27c 21.76 s, K28c 17.29 s, K30c 17.39 s, and K31c 16.90 s wall for a serial
sum of 73.35 s against a 21.76 s group wall, saving
`k31_parallel_groups_saved=51.59` seconds; the standalone K31 runner measured
14.25 s, so the reduction offsets the new runner and keeps the net local delta
negative. The inherited CI jobs, timeouts, runner labels, and gate commands are
preserved; no CI job gains a timing assertion or timing pass/fail threshold. No
target is marked met and `OUTCOME T-C3=not met`.
## k32 gate-cost reduction

This section records the bounded k32 gate-cost measurement for the `talma_k32` loader mangle result-tuple release tier. The tier rotates `current/` into retained `tiers/talma_k31/` with copy identity 94/94 and 94 pinned sha256 rows, leaving 85 retained tiers, and makes exactly 1 changed compiler-source file among 19 compiler source files. `current/` holds 96 files and the k32 release runner emits `K32 RELEASE OK` while the policy emits `K32 RELEASE POLICY OK`. The k32 seed is 1360608 bytes with sha256 ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559; parent k31 heap attribution is malloc=2489876 free=11815 live=2478061 and child k32 heap attribution is malloc=2491833 free=13219 live=2478614. The release evidence records `mlMangleName` 1402/22432 and `mlCollectDefnEntry` 1/16 before and 0/0 after, `mlLoadProgram` 1/32, `loader_records` open debt, and isolated release 1403/22448, per-site deltas removed_defn 973/15568, removed_bytes 364/5824, removed_data_type 11/176, removed_variant 55/880, fixed-input per-cycle release 22/352, and k9 data arm delta 36/576; `current/GATE_COST.md` records `rows=79` and `closure:3`, with `F049` and `F070` carried, `F079` resolved, `candidate 2 slice 2` explicitly deferred with a remaining-debt note, `candidate 3 root-drop implementation has not started`, `no target is marked met`, and `OUTCOME T-C3=not met`.

The k32 gate-cost change adds K32c to the `bounded parallel release-runner group` after the K24c-K26c group alongside K27c, K28c, K30c, and K31c with per-runner output paths and fault counts carried through files (K27c=3, K28c=5, K30c=5, K31c=5, K32c=5); inherited mechanisms remain intact, including warm assembler target reuse, validated heap and multi-compile cache, immutable-report Valgrind pin reuse, bounded parallel doc-policy group, and `concurrency-safe policy cache`. There is `no timing threshold` and `no CI timing assertion` added. The tier adds arms `K32a`, `K32b`, `K32c`, and `K32d`.

k32_before_real=451.01
k32_after_real=450.89
k32_reduction_seconds=0.12
k32_local_delta=-0.12
k32_projection_check=1139
k32_projection_under_1140=yes
k32_projection_under_1200=yes
k32_parallel_groups_saved=not_separately_remeasured_in_this_run
instrument=/usr/bin/time -p
host=local 32-core x86_64 Linux host, same host and session for baseline and final
session=k32 local baseline (k31 tree at 88876af) and final head measurement session, same host and instrumentation
conditions=local 32-core x86_64 Linux host, existing gate commands, same session; baseline measured on the k31 tree copy and final on the k32 head
instrument_limits=/usr/bin/time -p reports wall time with hundredth-second precision; the projected CI value is arithmetic from the local delta, not a CI measurement threshold
command=bash current/check-step.sh

The local baseline was measured with `/usr/bin/time -p bash current/check-step.sh` on the retained baseline k31 tree at commit `88876af37f6afad4be81ecb861e98e449173f8ce` in the same host and session at `real 451.01 s`; the final full-gate run on the k32 head measured `real 450.89 s`. The recorded fields give `k32_local_delta=-0.12`, `k32_reduction_seconds=0.12`, and projection `1139 + ceil(-0.12 * 2.3) = 1139`, strictly below 1140 (`k32_projection_under_1140=yes`) and below the 1200 s `check` timeout (`k32_projection_under_1200=yes`). The inherited CI jobs, timeouts (20 minutes for `check`, 15 minutes for `platform-arm64`), runner labels, and gate commands are preserved; no CI job gains a timing assertion or timing pass/fail threshold. The parallel release-runner group for K27c, K28c, K30c, K31c, and K32c was not separately re-timed in this session; its inherited k31 saved-time measurement is retained as historical context only, not claimed as a k32 measurement. No target is marked met and `OUTCOME T-C3=not met`.




## k33 gate-cost reduction

The `talma_k33` tier is the loader name-extractor result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k32` into retained `tiers/talma_k32/` (96 files, copy identity 96/96, 96 pinned sha256 rows; the repository holds 86 retained tiers), keeps 98 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `baff08bb00dbdd5234fdf723279d479ecc1a631412ef935c1d69a2beabfca171`) frees the caller-owned raw result tuples returned by `mlDefnName` (4-tuple), `mlBytesName` (4-tuple), and `mlDataTypeName` (5-tuple) at their six loader call sites in `mlCollectDefnEntry`, `mlCollectBytesEntry`, `mlCollectDataEntry`, `mlRewriteDefnForm`, `mlRewriteDataForm`, and `mlRewriteBytesForm`, with caller-owns-return contract comments at all three definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k32/`, and the tier adds `current/test/k33_release.py` (emitting `K33 RELEASE OK`) and `current/test/k33_release_policy.py` (emitting `K33 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360923 bytes sha256 `dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1`; immediate-parent fixed point from `tiers/talma_k32/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359525 bytes sha256 `869c967e9d049e5cacd4474e5db21e6903dd518612bf7dab479841a65fbe46b3`. Parent k32 self-compile heap totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880, and `mlLoadProgram` 1/32; child k33 totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2491833 free=15915 live=2475918 requested_bytes=89667112 freed_requested_bytes=7909032 live_requested_bytes=81758080` with rows 0/0, and x2 is `malloc=2495803 free=13217 live=2482586 requested_bytes=89810064 freed_requested_bytes=7822520 live_requested_bytes=81987544` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880. The isolated good-versus-fault delta on the same current source is 2696 blocks / 86448 bytes (compact 2696/86448) for removed all, with per-site splits 973/31136 each for `removed_defn_collect` and `removed_defn_rewrite`, 364/11648 each for `removed_bytes_collect` and `removed_bytes_rewrite`, and 11/440 each for `removed_data_collect` and `removed_data_rewrite`; no other caller row changes and each fault emits current CLIF equal to the good child. The k32 `loader_records` rows `D$$cmp_2floader$$mlDefnName` 1946/62272, `D$$cmp_2floader$$mlBytesName` 728/23296, and `D$$cmp_2floader$$mlDataTypeName` 22/880 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 44 blocks / 1408 bytes per cycle (compact 44/1408) with fault delta 44/1408 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 68/2208, removed_defn_collect 31/992, removed_defn_rewrite 31/992, removed_bytes_collect 1/32, removed_bytes_rewrite 1/32, removed_data_collect 2/80, and removed_data_rewrite 2/80, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the name extractors. Fault compilers for removed all frees, the six per-site removals, double free, and free before read fail as expected; the double-free Valgrind pin is 364/1, the free-before-read Valgrind pin is 1456/4, child k33 self-compile, child fixed-input, child stdin, and child k9 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; the data-bearing k9 arm covers the extractor sites for a single file compile, the release occurs in `mlLoadProgram` during `mlCollectLocalMappings` or `mlRewriteAllModules` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added (the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`), and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 arm. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k33 self-compile median 0.194420 s to 0.175729 s (`-9.61%`), peak RSS 119164 KiB to 114952 KiB, malloc 2506630 to 2495803, `self-compile free` 55 to 15913 (`+28832.73%`) under the single `self-compile free` exemption, live 2506575 to 2479890, and requested bytes 89854864 to 89810064, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k33 gate-cost section adds K33c to the bounded parallel release-runner group after the K24c-K26c group alongside K27c, K28c, K30c, K31c, and K32c with per-runner output paths and file-propagated fault counts, while inherited mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k33 timing arithmetic without a timing threshold. Gate arms `K33a`, `K33b`, `K33c`, and `K33d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k33 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The k33 gate-cost addition puts K33c in the bounded parallel release-runner group after the K24c-K26c group alongside K27c, K28c, K30c, K31c, and K32c with its own output path and file-propagated fault count (K33c=5); the inherited k29 and k30 mechanisms remain intact, including warm assembler target reuse, validated heap and multi-compile cache, immutable-report Valgrind pin reuse, bounded parallel doc-policy group, and concurrency-safe policy cache. There is no timing threshold and no CI timing assertion. The inherited CI timeouts remain unchanged: check 20 minutes and platform-arm64 15 minutes; the k32 main merge check job observed 1148 s of the 1200 s timeout (52 s margin).

k33_before_real=477.62
k33_after_real=472.37
k33_reduction_seconds=5.25
k33_local_delta=-5.25
k33_projection_check=1127
k33_projection_under_1200=yes
k33_parallel_groups_saved=not_separately_remeasured_in_this_run
instrument=/usr/bin/time -p
host=local 32-core x86_64 Linux host, same host and session for baseline and final
session=k33 local baseline and final measurement session, same host and instrumentation
conditions=local 32-core x86_64 Linux host, existing gate commands, same session; baseline measured on the parent k32 tree and final on the k33 head
instrument_limits=/usr/bin/time -p reports wall time with hundredth-second precision; the projected CI value is arithmetic from the local delta, not a CI measurement threshold
command=bash current/check-step.sh

The local baseline was measured with `/usr/bin/time -p bash current/check-step.sh` on the parent k32 tree at commit `0204c8aa370e172c1137368fecd535366b551706` in the same host and session at `real 477.62 s`; the full gate on the k33 tree measured `real 472.37 s` with a passing exit. The recorded fields give `k33_local_delta=-5.25`, `k33_reduction_seconds=5.25`, and projection `1139 + ceil((472.37 - 477.62) * 2.3) = 1139 + ceil(-12.075) = 1127`, strictly below 1140 and below the 1200 s `check` timeout (`k33_projection_under_1200=yes`). The bounded parallel release-runner group for K27c, K28c, K30c, K31c, K32c, and K33c was not separately re-timed in this session; the measured before/after totals include that group and the new K33a-K33d arms, and the inherited k31 group saved-time measurement is retained as historical context only, not claimed as a k33 measurement. The inherited CI jobs, timeouts (20 minutes for `check`, 15 minutes for `platform-arm64`), runner labels, and gate commands are preserved; no CI job gains a timing assertion or timing pass/fail threshold. No target is marked met and `OUTCOME T-C3=not met`.

## k34 gate-cost reduction

The `talma_k34` tier is the loader rewrite-parameter result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k33` into retained `tiers/talma_k33/` (98 files, copy identity 98/98, 98 pinned sha256 rows; the repository holds 87 retained tiers), keeps 100 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `07b2e9e0268e37a409c5ec8db2f1898ed47aacadd22e22061c7ffb38ea59261c`) frees the caller-owned raw 2-tuple result cells returned by `mlRewriteParamsGo` and `mlRewriteParams` at their five consumer sites, with caller-owns-return contract comments at both definitions and all five sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k33/`, and the tier adds `current/test/k34_release.py` (emitting `K34 RELEASE OK`) and `current/test/k34_release_policy.py` (emitting `K34 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361279 bytes sha256 `41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623`; immediate-parent fixed point from `tiers/talma_k33/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359881 bytes sha256 `63e8a2cd3f91d912ca216842ba453f56cfa00eaa65d23b2f1c49e7f6d13c1259`. Parent k33 self-compile heap totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows `mlRewriteParamsGo` 997/15952, `mlRewriteParams` 997/15952, and `mlLoadProgram` 1/32; child k34 totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with both rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2495803 free=17907 live=2477896 requested_bytes=89810064 freed_requested_bytes=7940872 live_requested_bytes=81869192` with rows 0/0 and 1/32, and x2 is `malloc=2499060 free=15913 live=2483147 requested_bytes=89927824 freed_requested_bytes=7908968 live_requested_bytes=82018856` with rows 997/15952 and 1/32. The isolated good-versus-fault delta on the same current source is 1994 blocks / 31904 bytes (compact 1994/31904) for removed all, with per-site splits removed_go 997/15952, removed_wrapper_fnrec 1/16, removed_wrapper_defn 973/15568, removed_wrapper_extern 23/368, and removed_wrapper_fn 0/0 on self-compile, exercised by the k11 inline probe at 1/16; no other caller row changes and each fault emits current CLIF equal to the good child. The k33 `loader_records` rows `D$$cmp_2floader$$mlRewriteParamsGo` 997/15952 and `D$$cmp_2floader$$mlRewriteParams` 997/15952 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 48 blocks / 768 bytes per cycle (compact 48/768) with per-site fault deltas removed_all 48/768, removed_go 24/384, removed_wrapper_fn 0/0, removed_wrapper_fnrec 0/0, removed_wrapper_defn 21/336, and removed_wrapper_extern 3/48, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 78/1248, removed_go 39/624, removed_wrapper_defn 31/496, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fn and removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 106/1696, removed_go 53/848, removed_wrapper_fn 1/16, removed_wrapper_defn 44/704, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k11 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the rewrite passes. Fault compilers for removed_all, removed_go, removed_wrapper_fn, removed_wrapper_fnrec, removed_wrapper_defn, removed_wrapper_extern, double_free, and before_read fail or are covered as expected; the double-free Valgrind pin is 973/1, the free-before-read Valgrind pin is 1946/2, child k34 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k9 and k11 are single-compile file arms, no single-file fixture with fn-rec exists, the mlRewriteFnRec wrapper site is covered by self-compile only and its per-site delta is 0/0 on k14, k9, and k11, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms. The k34 gate-cost section adds `bounded parallel policy group` groups for K24b-K34b and K24d-K28d and K29d-K33d plus K34c in the `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k34 timing arithmetic. Gate arms `K34a`, `K34b`, `K34c`, and `K34d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k34 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The k34 gate-cost reduction adds a `bounded parallel policy group` for K24b, K25b, K26b, K27b, K28b, K30b, K31b, K32b, K33b, and K34b with deterministic tagged output replay, child failure propagation, per-arm output directories, and fault counts carried through `$SCRATCH` files; it adds bounded parallel groups for K24d-K28d and K29d-K33d with the same replay and failure rules and keeps K34d as the final sequential aggregate; it adds bounded parallel groups for X5c-D1c, K1d-docs-faults, and K4c-K4d with distinct output tags; K34c joins the `bounded parallel release-runner group` alongside K27c, K28c, K30c, K31c, K32c, and K33c with its own output path and file-propagated fault count. Inherited mechanisms remain intact: `warm assembler target reuse`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`. There is `no timing threshold` and no CI timing assertion.

The observed main-merge ratios are 1190 / 472.37 = 2.519 and 1190 / 474.92 = 2.506; the k34 projection model is `observed_main_merge_ratio_2.52x` with `ceil(2.52 * k34_after_real)`. The local acceptance target is `k34_local_budget_seconds=444` so the projection stays at or below 1120 s with at least 80 s margin against the 1200 s timeout.

Per-group timing rows use `TALMA_GATE_TIMING_DIR` child timestamps from the k34 gate: group wall is max end minus min start, serial sum is the sum of child durations, and saved time is serial sum minus wall. The moved group rows are `k34_group_k24b_k34b_wall_seconds=1.13 k34_group_k24b_k34b_serial_sum_seconds=8.45 k34_group_k24b_k34b_saved_seconds=7.32`, `k34_group_k24d_k28d_wall_seconds=7.56 k34_group_k24d_k28d_serial_sum_seconds=9.79 k34_group_k24d_k28d_saved_seconds=2.22`, and `k34_group_k29d_k33d_wall_seconds=5.01 k34_group_k29d_k33d_serial_sum_seconds=24.40 k34_group_k29d_k33d_saved_seconds=19.40`. K34d captures each moved group's combined stdout and compares it byte-identical to the tag-ordered concatenation of each child's captured `_par.out` output, with every child rc file at 0; the K34d `parallel_child_failure` fault arm and K29c failure propagation test the same helper's child failure propagation; fault count files and unchanged inherited fault count assertions are checked for all group arms. No timing threshold is added.

k34_before_real=469.35
k34_after_run1=440.75
k34_after_run2=435.91
k34_after_real=440.75
k34_reduction_seconds=28.60
k34_local_delta=-28.60
k34_projection_model=observed_main_merge_ratio_2.52x
k34_projection_check=1111
k34_projection_under_1120=yes
k34_projection_under_1200=yes
k34_local_budget_seconds=444
k34_local_budget_met=yes
k34_parallel_groups_saved=50.55
instrument=/usr/bin/time -p
host=local 32-core x86_64 Linux host, same host and session for before and both final runs
session=k34 local parent before-run and two final run session
conditions=local 32-core x86_64 Linux host, existing gate commands, same session; parent k33 tree before-run and k34 final runs
instrument_limits=/usr/bin/time -p reports wall time with hundredth-second precision; the projected CI value is arithmetic from the local after value, not a CI measurement threshold
command=bash current/check-step.sh
observed_pr_check_seconds=827
observed_pr_platform_arm64_seconds=111
observed_main_check_seconds=1190
observed_main_platform_arm64_seconds=117
observed_prior_main_check_seconds=1148

The local parent k33 baseline was measured with `/usr/bin/time -p bash current/check-step.sh` on the parent k33 tree at base commit `aaceaff5eb44ee8f424e863f4ff47a8ec7783d5d` in the same host and session at `real 469.35 s`; two k34 full-gate runs measured `real 440.75 s` and `real 435.91 s`, with `k34_after_real=440.75` at or below `k34_local_budget_seconds=444`. The recorded fields give `k34_local_delta=-28.60`, `k34_reduction_seconds=28.60`, and projection `ceil(2.52 * 440.75) = ceil(1110.69) = 1111`, strictly below 1120 (`k34_projection_under_1120=yes`) and below the 1200 s `check` timeout (`k34_projection_under_1200=yes`). Per-group saved time from the added and moved bounded groups sums to `k34_parallel_groups_saved=50.55`: X5c-D1c 13.52 s (individual gate trace step durations sum to 18.67 s before grouping versus 5.15 s maximum), K1d-docs-faults 4.00 s (consecutive full-gate wall time 448.84 s to 444.84 s), K4c-K4d 4.09 s (consecutive full-gate wall time 444.84 s to 440.75 s), K24b-K34b 7.32 s, K24d-K28d 2.22 s, and K29d-K33d 19.40 s; the measured before/after totals include these and all inherited groups, and no CI timing assertion or threshold is added. The k34 diagnostic text was corrected for K30a, K31a, K32a, and K33a so the printed shared-bootstrap and retained-tier clif sizes and hashes match the asserted values; no assertion expression, pin, or fault count changed. The inherited CI observations are PR #36 `check` 827 s and `platform-arm64` 111 s, the k33 main merge `check` 1190 s of the 1200 s timeout (10 s margin) with `platform-arm64` 117 s, and the k32 main merge `check` 1148 s (52 s margin). The inherited CI jobs, timeouts (`check 20 minutes`, `platform-arm64 15 minutes`), runner labels, and gate commands are preserved; no CI job gains a timing assertion or timing pass/fail threshold. `no target is marked met` and `OUTCOME T-C3=not met`.

## k35 gate-cost reduction

The `talma_k35` tier adds `K35a`, `K35b`, `K35c`, and `K35d`, extends the `bounded parallel policy group` to K24b-K35b, extends the `bounded parallel release-runner group` to K27c-K35c, moves K34d into the bounded parallel all-policies group, and keeps the `concurrency-safe policy cache`; no timing threshold and no CI timing assertion are added. The rotation, loader helper release record, release runner, and findings evidence are recorded in `current/OWNERSHIP_RELEASE.md`, `current/GATE_COST.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md` with `K35 RELEASE OK` and `K35 RELEASE POLICY OK`, seed 1361698 sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`, retained `tiers/talma_k34/` copy identity 100/100 with 100 pinned sha256 rows, 88 retained tiers, 102 files, 1 changed compiler-source file `current/lib/cmp/loader.talma` sha256 `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f`, loader_records helper rows `mlBuildExportMap` 454/7264, `mlExtractUsePath` 81/1296, `mlExternNameOf` 69/1104, `mlFinishRoot` 1/40, and isolated release 605/9704 with fixed-input 10/184. The observed prior main-merge ratio values are 2.519 and 2.506, the projection model is observed_main_merge_ratio_2.52x, and the projection check is ceil(2.52 * k35_after_real). Timeouts remain `check 20 minutes` and `platform-arm64 15 minutes` with unchanged runner labels and gate commands. `OUTCOME T-C3=not met`, no target is marked met, `rows=79`, `closure:3`, `F049` and `F070` remain `carried`, `F079` remains `resolved`, `candidate 2 slice 2` stays explicitly deferred with remaining-debt note, and candidate 3 root-drop implementation has not started.
k35_before_real=431.77
k35_after_run1=430.57
k35_after_run2=430.79
k35_after_real=430.79
k35_reduction_seconds=0.98
k35_local_delta=-0.98
k35_projection_model=observed_main_merge_ratio_2.52x
k35_projection_check=1086
k35_projection_under_1120=yes
k35_projection_under_1200=yes
k35_local_budget_seconds=444
k35_local_budget_met=yes
k35_parallel_groups_saved=40.04
instrument=/usr/bin/time -p
host=local 32-core x86_64 Linux host, same host and session for before and both final runs
session=k35 local parent before-run and two final run session
conditions=local 32-core x86_64 Linux host, existing gate commands, same session; parent k34 tree before-run and k35 final runs
instrument_limits=/usr/bin/time -p reports wall time with hundredth-second precision; the projected CI value is arithmetic from the local after value, not a CI measurement threshold
command=bash current/check-step.sh
observed_pr_check_seconds=859
observed_pr_platform_arm64_seconds=119
observed_main_check_seconds=1172
observed_main_platform_arm64_seconds=120
observed_prior_main_check_seconds=1172

The local parent k34 baseline was measured with `/usr/bin/time -p bash current/check-step.sh` on the parent k34 tree at base commit `a8aa929836f4635ef0e4163417a32b5da56c0036` in the same host and session at `real 431.77 s`; two k35 full-gate runs measured `real 430.57 s` and `real 430.79 s`, with `k35_after_real=430.79` at or below `k35_local_budget_seconds=444`. The recorded fields give `k35_local_delta=-0.98`, `k35_reduction_seconds=0.98`, and projection `ceil(2.52 * 430.79) = ceil(1085.5908) = 1086`, strictly below 1120 (`k35_projection_under_1120=yes`) and below the 1200 s `check` timeout (`k35_projection_under_1200=yes`). The observed prior main-merge ratios are the inherited k33 values 2.519 and 2.506. Per-group timing rows use `TALMA_GATE_TIMING_DIR` child timestamps from the k35 gate: group wall is max end minus min start, serial sum is the sum of child durations measured in the instrumented run, and saved time is serial sum minus wall. The k35 added and moved bounded groups are `k35_group_k16d_k19d_wall_seconds=7.61 k35_group_k16d_k19d_serial_sum_seconds=16.38 k35_group_k16d_k19d_saved_seconds=8.77`, `k35_group_k20d_k23d_wall_seconds=4.76 k35_group_k20d_k23d_serial_sum_seconds=9.77 k35_group_k20d_k23d_saved_seconds=5.01`, and `k35_group_k29d_k34d_wall_seconds=5.50 k35_group_k29d_k34d_serial_sum_seconds=31.76 k35_group_k29d_k34d_saved_seconds=26.26`; their saved sum is `k35_parallel_groups_saved=40.04`. The extended inherited groups measured `k35_group_k24b_k35b_wall_seconds=1.15 k35_group_k24b_k35b_serial_sum_seconds=9.70 k35_group_k24b_k35b_saved_seconds=8.54`, `k35_group_k27c_k35c_wall_seconds=27.47 k35_group_k27c_k35c_serial_sum_seconds=193.60 k35_group_k27c_k35c_saved_seconds=166.13`, and `k35_group_k24d_k28d_wall_seconds=8.23 k35_group_k24d_k28d_serial_sum_seconds=10.51 k35_group_k24d_k28d_saved_seconds=2.28`. K35d captures each moved group's combined stdout and compares it byte-identical to the tag-ordered concatenation of each child's captured `_par.out` output, with every child rc file at 0; the K35d `parallel_child_failure` fault arm and K34d/K29c failure propagation test the same helper's child failure propagation; fault count files and unchanged inherited fault count assertions are checked for all group arms. The K30a-K34a diagnostic info lines were corrected so the printed shared-bootstrap clif sizes and hashes and retained-tier immediate-parent sizes and hashes match the k35 asserted values; no assertion expression, pin, or fault count changed for that text roll. The inherited CI observations carried in the numeric fields are PR #37 `check` 859 s and `platform-arm64` 119 s, the k34 main merge `check` 1172 s of the 1200 s timeout (28 s margin) with `platform-arm64` 120 s; k35 PR and main-merge CI durations are recorded in the implementer report and post-merge ledger/GATE_COST update. The inherited CI jobs, timeouts (`check 20 minutes`, `platform-arm64 15 minutes`), runner labels, and gate commands are preserved; no CI job gains a timing assertion or timing pass/fail threshold. `no target is marked met` and `OUTCOME T-C3=not met`.

The `talma_k36` tier is the gate architecture tier. It rotates `talma_k35` into retained `tiers/talma_k35/` as an exact copy with copy identity 102/102 and 102 pinned sha256 rows, leaving 89 retained tiers in `tiers/`, and keeps 82 files in `current/`. It changes 0 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules and `current/src/compiler.talma`), and keeps `current/frozen.clif` at 1361698 bytes sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`; `current/src/compiler.talma` sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`, `current/lib/cmp/base.talma` sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`, `current/lib/cmp/borrow.talma` sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`, `current/lib/cmp/rc.talma` sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`, and `current/lib/cmp/loader.talma` sha256 `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f` stay byte-identical to `tiers/talma_k35/`, so no compiler source or seed changed and no compiler pass or translation rule changed. The tier adds `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`; the active gate runs the current behavioral regression suite, the frozen-history manifest audit `current/frozen_history_audit.py` with fixed-record evidence, the consolidated live policy suite, mechanism self-test `B-GATE-MECH`, and current-tier certification arm `K36a`; retired historical per-tier K1a-K35d arms leave the active path with one-to-one replacements recorded in `current/GATE_ARCHITECTURE.md`, and there is no ownership release rung. `F049` and `F070` remain `carried`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, `OUTCOME T-C3=not met`, and no timing threshold and no CI timing assertion are added.

## k36 gate architecture and gate-cost record

The `talma_k36` gate tier replaces the cumulative per-tier gate with the three-layer active gate recorded in `current/GATE_ARCHITECTURE.md`: the current behavioral regression suite, the frozen-history manifest audit `current/frozen_history_audit.py` over `current/frozen_history_manifest.json` with `fixed_records`, the consolidated live policy suite `current/test/gate_policy_suite.py` including `current/test/historical_evidence_policy.py` and `current/test/gate_cost_policy.py`, the deterministic manifest generator `current/test/build_frozen_history_manifest.py`, the mechanism self-test `B-GATE-MECH`, and current-tier certification `K36a` only. Historical per-tier `K1a`-`K35d` arms and release reruns are removed from the active path; the retired scripts remain in `tiers/talma_k35/test/`. The retired-arm coverage ledger in `current/GATE_ARCHITECTURE.md` maps every retired label and group to its behavioral, manifest, or consolidated-policy replacement.

The active gate now has 303 step labels, `current/check-step.sh` is 27999 lines and 1824513 bytes, and `current/test/` holds 47 files totaling 736162 bytes. The main k35 baseline had 425 step labels, `current/check-step.sh` 48235 lines, and `current/test/` 69 files totaling 2250322 bytes. The active gate has one current-tier certification, one frozen-history manifest audit, one consolidated policy suite with one fire-on-fault set per invariant, and one mechanism self-test; adding a tier adds one certification step and one manifest update, so active gate work does not grow with retained tier count. Manifest verification is a fixed byte-hash audit (`tiers=89 files=3550 seeds=89 reports=294 recorded_tokens=774 fixed_records=6 fixed_record_tokens=3431`; local audit 0.35 s) and performs no compiler build or historical release rerun.

Local full-gate measurements use `/usr/bin/time -f 'wall=%e user=%U sys=%S' -o <file> bash current/check-step.sh` on the same local 32-core x86_64 host and session on the fix tree: run 1 `wall=329.49 user=398.91 sys=29.35` seconds (before the manifest generator scan-scope optimization) and run 2 `wall=254.54 user=323.47 sys=28.61` seconds (final code tree before this record-only timing update); the earlier reset-tree observation before restoring the re-homed F020/F045/F077/F013/F061 behavioral tests and adding the fixed-record and gate-cost checks measured `wall=239.49 user=311.36 sys=26.99` and `wall=240.54 user=309.80 sys=26.05` seconds. The main k35 baseline for comparison is the charter measurement (`wall` 382-406 s, user 1231.69 s plus sys 91.17 s, 1322.86 CPU-seconds, serial step durations 810 s with accumulated K arms about 75 percent). The fix-tree run 2 wall is 254.54 s against the 382-406 s charter range and its CPU total is 352.08 s against 1322.86 CPU-seconds; the comparison instruments are the recorded `time` output and step/CPU profile, and they do not see platform-arm64 or CI checkout/cache setup time. Earlier local-by-ratio CI projections are non-authoritative and are not used as a gate criterion; no timing pass/fail threshold and no CI timing assertion are added. Observed PR CI job durations including setup are `check` 553 s (9m13s) and `platform-arm64` 79 s (1m19s) on PR head commit `b38766663be8eb4d431a1c242a50da6dbbacd40e`, and `check` 676 s (11m16s) and `platform-arm64` 121 s (2m1s) on commit `06b6835ae2d6c5867961681d2a2b76ff35956cd3`; these observations are not a pass/fail threshold.

The active gate is bounded below the unchanged `check` 20-minute timeout by doing less work rather than changing `.github/workflows/ci.yml`: jobs `check` and `platform-arm64`, commands, runner labels, and timeouts remain unchanged.


## k37 stored loader record tuple cell release gate-cost record

The `talma_k37` tier is the stored loader record tuple cell release tier. It rotates `talma_k36` into retained `tiers/talma_k36/` (82 files, copy identity 82/82, 82 pinned sha256 rows; 90 retained tiers), keeps 83 files in `current/`, and changes 1 changed compiler-source file `current/lib/cmp/loader.talma` (sha256 `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`); `current/frozen.clif` is 1364180 bytes sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e` and the immediate-parent fixed point from `tiers/talma_k36/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/loader_stored_records_release.py` (emitting `K37 RELEASE OK`) and gate steps `B-STORED-RECORDS` and `K37a`; the stored loader record release is 486 blocks / 15,112 bytes (486/15112) on self-compile and 6 blocks / 120 bytes per cycle (6/120) on the fixed input; the frozen-history manifest grows to 90 tiers and covers the 82 new `tiers/talma_k36/` files by linear hash audit with no compiler build or historical release rerun. The expected CI increment is bounded: one capped release-runner step (local runner about 17 seconds), one `K37a` certification step with the immediate-parent fixed point, and manifest growth for 82 files; the unchanged `check` 20-minute timeout and `platform-arm64` 15-minute timeout keep `check` well below 80% of the timeout (960 s): observed PR CI runs at heads 677eca8 and c444d04 measured `check` 498 s and 708 s (baseline post-merge main 434 s, PR #40 421 s) and `platform-arm64` 143 s and 145 s; the 1.42x runner variance keeps the maximum `check` 708 s below 80% of the timeout (960 s) and 492 s below 1,200 s. No timing pass/fail threshold and no CI timing assertion are added, and CI jobs, commands, runner labels, and timeouts remain unchanged.

Local full-gate measurements on the fix tree use `/usr/bin/time -f 'wall=%e user=%U sys=%S' -o <file> bash current/check-step.sh` on the same local 32-core x86_64 host and session:
k37_local_full_gate_command=bash current/check-step.sh
k37_local_wall_seconds=271.11
k37_local_user_seconds=362.84
k37_local_sys_seconds=30.66
k37_local_conditions=local 32-core x86_64 Linux host, full gate fix tree, same host and session
k37_local_instrument_limits=/usr/bin/time -f reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold
k37_expected_increment=one B-STORED-RECORDS release runner step, one K37a certification step, and linear manifest growth for 82 new frozen files; no compiler build or historical release rerun for the manifest
k37_ci_pr_check_observed_seconds=708
k37_ci_pr_platform_arm64_observed_seconds=145
k37_ci_conditions=GitHub Actions PR CI jobs check and platform-arm64 on the PR head, unchanged jobs commands runners and timeouts
k37_ci_pr_check_steps=setup 1s, checkout 3s, classify 0s, static_docs 36s, cache 2s, toolchain 8s, build_assembler 33s, assembler_gate 102s, tier_gate 519s, post 0s, total 708s
k37_ci_pr_platform_arm64_steps=setup 1s, checkout 2s, classify 0s, static_docs 35s, cache 2s, toolchain 5s, build_assembler 23s, assembler_gate 72s, platform_gate 1s, post 0s, total 145s
k37_ci_pr_observed_runs=run 51969941987 head 677eca8 check 498s platform_arm64 143s; run 51970982091 head c444d04 check 708s platform_arm64 145s; runner variance 1.42x, max 708s below 960s and 492s below 1200s
k37_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

`OUTCOME T-C3=not met`; no target is marked met; `rows=79`; `closure:3`; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced.


## k38 loader allocation record release gate-cost record

The `talma_k38` tier is the loader allocation record release tier. It rotates `talma_k37` into retained `tiers/talma_k37/` (83 files, copy identity 83/83, 83 pinned sha256 rows; 91 retained tiers), keeps 84 files in `current/`, and changes 1 changed compiler-source file `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`); `current/frozen.clif` is 1366982 bytes sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae` and the immediate-parent fixed point from `tiers/talma_k37/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/loader_alloc_records_release.py` (emitting `K38 RELEASE OK`) and gate steps `B-LOADER-ALLOC-RECORDS` and `K38a`; the loader allocation record release is 12797 blocks / 1024544 bytes (12797/1024544) on the current source with per-cycle fixed-input release 24/1984, and the frozen-history manifest grows to 91 tiers and covers the 83 new `tiers/talma_k37/` files by linear hash audit with no compiler build or historical release rerun. The expected CI increment is bounded: one capped release-runner step, one `K38a` certification step with the immediate-parent fixed point, inherited `B-STORED-RECORDS` pins updated for the current tree, and manifest growth for 83 files. The unchanged `check` 20-minute timeout and `platform-arm64` 15-minute timeout keep `check` well below 80% of the timeout (960 s); observed PR CI and main-merge durations are recorded below and in the implementer report. No timing pass/fail threshold and no CI timing assertion are added, and CI jobs, commands, runner labels, and timeouts remain unchanged.

k38_local_full_gate_command=bash current/check-step.sh
k38_local_wall_seconds=284.94
k38_local_user_seconds=395.07
k38_local_sys_seconds=32.28
k38_local_conditions=local 32-core x86_64 Linux host, full gate fix tree, same host and session
k38_local_instrument_limits=/usr/bin/time -f reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold
k38_expected_increment=one B-LOADER-ALLOC-RECORDS release runner step, one K38a certification step, inherited B-STORED-RECORDS steps with current-tree pins, and linear manifest growth for 83 new frozen files; no compiler build or historical release rerun for the manifest
k38_ci_pr_check_observed_seconds=610
k38_ci_pr_platform_arm64_observed_seconds=94
k38_ci_conditions=GitHub Actions PR CI run 51978183136 on head c70cd1771d341bb5018104938e5a8cf2d70b1ec0 success; unchanged jobs commands runners and timeouts; both jobs below timeouts with margin
k38_ci_pr_check_steps=setup 1s, checkout 3s, classify 0s, static_docs 32s, cache 1s, toolchain 8s, build_assembler 28s, assembler_gate 86s, tier_gate 448s, post 1s, total 610s
k38_ci_pr_platform_arm64_steps=setup 1s, checkout 1s, classify 0s, static_docs 28s, cache 2s, toolchain 5s, build_assembler 13s, assembler_gate 40s, platform_gate 0s, post 1s, total 94s
k38_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

`OUTCOME T-C3=not met`; no target is marked met; `rows=79`; `closure:3`; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced.

## k39 workload measurement record tier gate-cost record

The `talma_k39` tier is the measurement and docs tier that rotates `talma_k38` into retained `tiers/talma_k38/` (84 files, copy identity 84/84, 84 pinned sha256 rows; 92 retained tiers), keeps 84 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files; all 19 compiler source files and `current/frozen.clif` (1366982 bytes, sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`) stay byte-identical to `tiers/talma_k38/`, so there is no compiler source or seed change, no ownership release rung, and no compiler pass or translation rule changed. `talma_k39` performs no workload rerun and no compiler benchmark rerun (only `bash benchmarks/compiler/run.sh --check`); it records the fresh k31 workload rerun and extended `dir_walk` N=21 values from `benchmarks/workloads/RESULTS.md` and adds `K39a` current-tier certification and one fresh-record workload policy check. The expected CI increment is one `K39a` certification step with the immediate-parent fixed point instead of the retired `K38a` step, one extended workload benchmark policy check, and linear manifest growth for 84 new `tiers/talma_k38/` files with no compiler build and no historical rerun. The frozen-history manifest reports `tiers=92 files=3799 seeds=92 fixed_records=6`; the unchanged `check` 20-minute timeout and `platform-arm64` 15-minute timeout keep `check` below 80% of the timeout (960 s) and more than 3 minutes below 1,200 s.

k39_local_full_gate_command=bash current/check-step.sh
k39_local_wall_seconds=295.39
k39_local_user_seconds=407.85
k39_local_sys_seconds=33.70
k39_local_conditions=local 32-core x86_64 Linux host, full gate fix tree, same host and session, one run with /usr/bin/time -f
k39_local_instrument_limits=/usr/bin/time -f reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold
k39_expected_increment=one K39a certification step replacing the retired K38a step, one fresh k31 workload policy check with fire-on-fault arms, and linear manifest growth for 84 new frozen files; no compiler build and no historical release rerun
k39_ci_pr_check_observed_seconds=684
k39_ci_pr_platform_arm64_observed_seconds=146
k39_ci_conditions=GitHub Actions PR CI run 51984807220 on head 9658fdf1d8b5fb999faa72cecbf2774c7b04ad52 success; unchanged jobs commands runners and timeouts; check 684 s below 960 s (80% of 20-minute timeout) and 516 s below 1200 s; platform-arm64 146 s below 900 s
k39_ci_pr_check_steps=setup 1s, checkout 3s, classify 0s, static_docs 36s, cache 2s, toolchain 7s, build_assembler 28s, assembler_gate 95s, tier_gate 509s, post 1s, total 684s
k39_ci_pr_platform_arm64_steps=setup 1s, checkout 2s, classify 1s, static_docs 38s, cache 1s, toolchain 6s, build_assembler 22s, assembler_gate 71s, platform_gate 1s, post 0s, total 146s
k39_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

`OUTCOME T-C3=not met`; no new target is marked met; `rows=79`; `closure:3`; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced.

## k40 loader return tuple release gate-cost record

The `talma_k40` tier is the caller-owned mlLoadProgram return tuple release tier. It rotates `talma_k39` into retained `tiers/talma_k39/` (84 files, copy identity 84/84, 84 pinned sha256 rows; 93 retained tiers), keeps 85 files in `current/`, and changes 1 changed compiler-source file `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`); `current/frozen.clif` is 1367066 bytes sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce` and the immediate-parent fixed point from `tiers/talma_k39/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/loader_return_tuple_release.py` (emitting `K40 RELEASE OK`) and gate steps `B-LOADER-RETURN-TUPLE` and `K40a`; the release is 1 block / 32 bytes (1/32) on self-compile and 1/32 per cycle on fixed input, with `OUTCOME T-C3=not met`; the frozen-history manifest grows to 93 tiers and covers the 84 new `tiers/talma_k39/` files by linear hash audit with no compiler build and no historical release rerun. The expected CI increment is bounded: one capped release-runner step (local runner about 15 seconds), one `K40a` certification step with the immediate-parent fixed point, and manifest growth for 84 files. Local full-gate timing measured wall=306.57 user=425.07 sys=34.44 seconds on the fix tree versus the prior k39 local wall=295.39 seconds on the same host and session (+11.18 s). No timing pass/fail threshold and no CI timing assertion are added, and CI jobs, commands, runner labels, and timeouts remain unchanged.

k40_local_full_gate_command=bash current/check-step.sh
k40_local_wall_seconds=306.57
k40_local_user_seconds=425.07
k40_local_sys_seconds=34.44
k40_local_conditions=local 32-core x86_64 Linux host, full gate fix tree, same host and session, one run with /usr/bin/time -f
k40_local_instrument_limits=/usr/bin/time -f reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold
k40_expected_increment=one B-LOADER-RETURN-TUPLE release runner step, one K40a certification step, and linear manifest growth for 84 new frozen files; no compiler build and no historical release rerun
k40_ci_pr_check_observed_seconds=565
k40_ci_pr_platform_arm64_observed_seconds=154
k40_ci_conditions=GitHub Actions PR CI run 51995019440 on head 887e9e4949e5fa90119e5f0e37a733e90a60d140 success; unchanged jobs commands runners and timeouts; check 565 s below 960 s (80% of 20-minute timeout) and 635 s below 1200 s; platform-arm64 154 s below 900 s
k40_ci_pr_check_steps=setup 1s, checkout 2s, classify 0s, static_docs 33s, cache 2s, toolchain 8s, build_assembler 26s, assembler_gate 82s, tier_gate 407s, post 0s, total 565s
k40_ci_pr_platform_arm64_steps=setup 1s, checkout 2s, classify 0s, static_docs 43s, cache 1s, toolchain 6s, build_assembler 23s, assembler_gate 74s, platform_gate 0s, post 1s, total 154s
k40_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

`OUTCOME T-C3=not met`; no target is marked met; `rows=79`; `closure:3`; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced.

## k41 per-module localAll pair and list release gate-cost record

The `talma_k41` tier is the per-module localAll pair and list release tier. It rotates `talma_k40` into retained `tiers/talma_k40/` (85 files, copy identity 85/85, 85 pinned sha256 rows; 94 retained tiers), keeps 86 files in `current/`, and changes 1 changed compiler-source file `current/lib/cmp/loader.talma` (sha256 `238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5`); `current/frozen.clif` is 1368403 bytes sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df` and the immediate-parent fixed point from `tiers/talma_k40/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/loader_local_pairs_release.py` (emitting `K41 RELEASE OK`) and gate steps `B-LOADER-LOCAL-PAIRS` and `K41a`; the release is 1,683 blocks / 46,200 bytes (1683/46200) on self-compile and 24/632 per cycle on fixed input, with `OUTCOME T-C3=not met`; the frozen-history manifest grows to 94 tiers and covers the 85 new `tiers/talma_k40/` files by linear hash audit with no compiler build and no historical release rerun. The expected CI increment is bounded: one capped release-runner step (local runner about 20 seconds), one `K41a` certification step with the immediate-parent fixed point, inherited loader runner pins updated for the current tree, and manifest growth for 85 files. No timing pass/fail threshold and no CI timing assertion are added, and CI jobs, commands, runner labels, and timeouts remain unchanged.

k41_local_full_gate_command=bash current/check-step.sh
k41_local_wall_seconds=352.79
k41_local_user_seconds=485.33
k41_local_sys_seconds=38.07
k41_local_conditions=local 32-core x86_64 Linux host, full gate fix tree, same host and session, one run with /usr/bin/time -f
k41_local_instrument_limits=/usr/bin/time -f reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold
k41_expected_increment=one B-LOADER-LOCAL-PAIRS release runner step, one K41a certification step, inherited loader runner pins with current-tree values, and linear manifest growth for 85 new frozen files; no compiler build and no historical release rerun
k41_ci_pr_check_observed_seconds=747
k41_ci_pr_platform_arm64_observed_seconds=105
k41_ci_conditions=GitHub Actions PR CI run 52009350670 on head 15de740 (code and record head before final CI-record commit) success; unchanged jobs commands runners and timeouts; prior runs 52006044317 head 368d778 check 764 s platform-arm64 168 s and 52007638207 head d5846af check 790 s platform-arm64 107 s; check 747 s below 960 s (80% of 20-minute timeout) and 453 s below 1200 s; platform-arm64 105 s below 900 s
k41_ci_pr_check_steps=setup 1s, checkout 3s, classify 1s, static_docs 47s, cache 3s, toolchain 8s, build_assembler 33s, assembler_gate 99s, tier_gate 547s, post 0s, total 747s
k41_ci_pr_platform_arm64_steps=setup 1s, checkout 3s, classify 0s, static_docs 35s, cache 2s, toolchain 5s, build_assembler 13s, assembler_gate 40s, platform_gate 2s, post 0s, total 105s
k41_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

`OUTCOME T-C3=not met`; no target is marked met; `rows=79`; `closure:3`; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced.

## k42 loader root and include-dir pair and list release gate-cost record

The `talma_k42` tier is the loader root and include-dir pair and list release tier. It rotates `talma_k41` into retained `tiers/talma_k41/` (86 files, copy identity 86/86, 86 pinned sha256 rows; 95 retained tiers), keeps 87 files in `current/`, and changes 1 changed compiler-source file `current/lib/cmp/loader.talma` (sha256 `2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d`); `current/frozen.clif` is 1369806 bytes sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a` and the immediate-parent fixed point from `tiers/talma_k41/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/loader_root_pairs_release.py` (emitting `K42 RELEASE OK`) and gate steps `B-LOADER-ROOT-PAIRS` and `K42a`; the release is 6 blocks / 208 bytes (6/208) on self-compile and 6/208 per cycle on fixed input, with `OUTCOME T-C3=not met`; the frozen-history manifest grows to 95 tiers and covers the 86 new `tiers/talma_k41/` files by linear hash audit with no compiler build and no historical release rerun. The expected CI increment is bounded: one capped release-runner step (local runner about 20 seconds), one `K42a` certification step with the immediate-parent fixed point, inherited loader runner pins updated for the current tree, and manifest growth for 86 files. No timing pass/fail threshold and no CI timing assertion are added, and CI jobs, commands, runner labels, and timeouts remain unchanged.

k42_local_full_gate_command=bash current/check-step.sh
k42_local_wall_seconds=360.13
k42_local_user_seconds=497.17
k42_local_sys_seconds=37.23
k42_local_conditions=local 32-core x86_64 Linux host, full gate fix tree, same host and session, one run with /usr/bin/time -f
k42_local_instrument_limits=/usr/bin/time -f reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold
k42_expected_increment=one B-LOADER-ROOT-PAIRS release runner step, one K42a certification step, inherited loader runner pins with current-tree values, and linear manifest growth for 86 new frozen files; no compiler build and no historical release rerun
k42_ci_pr_check_observed_seconds=676
k42_ci_pr_platform_arm64_observed_seconds=154
k42_ci_conditions=GitHub Actions PR CI run 52020721367 on head 66b7d5a (code and record head before final CI-record commit) success; unchanged jobs commands runners and timeouts; check 676 s below 960 s (80% of 20-minute timeout) and 284 s below 1200 s; platform-arm64 154 s below 900 s
k42_ci_pr_check_steps=setup 1s, checkout 4s, classify 0s, static_docs 44s, cache 2s, toolchain 8s, build_assembler 26s, assembler_gate 82s, tier_gate 506s, post 1s, total 676s
k42_ci_pr_platform_arm64_steps=setup 1s, checkout 3s, classify 0s, static_docs 50s, cache 1s, toolchain 5s, build_assembler 22s, assembler_gate 69s, platform_gate 0s, post 1s, total 154s
k42_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

`OUTCOME T-C3=not met`; no target is marked met; `rows=79`; `closure:3`; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced.

## k43 loader context internal-list release gate-cost record

The `talma_k43` tier is the loader context internal-list release tier. It rotates `talma_k42` into retained `tiers/talma_k42/` (87 files, copy identity 87/87, 87 pinned sha256 rows; 96 retained tiers), keeps 88 files in `current/`, and changes 1 changed compiler-source file `current/lib/cmp/loader.talma` (sha256 `711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc`); `current/frozen.clif` is 1370177 bytes sha256 `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef` and the immediate-parent fixed point from `tiers/talma_k42/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/loader_context_lists_release.py` (emitting `K43 RELEASE OK`) and gate steps `B-LOADER-CONTEXT-LISTS` and `K43a`; the release is 8 blocks / 864 bytes (8/864) on self-compile and 8/384 per cycle on fixed input, with `OUTCOME T-C3=not met`; the frozen-history manifest grows to 96 tiers and covers the 87 new `tiers/talma_k42/` files by linear hash audit with no compiler build and no historical release rerun. The bounded gate-cost plan moves the six loader capability runner report generations into two bounded parallel groups of three (`B-LOADER-PAR-1` stored/alloc/return and `B-LOADER-PAR-2` local/root/context) using the existing `run_bounded_parallel_group`, while each step keeps its `--out`/stdout equality and all token, validator, and report-mutation assertions unchanged. No timing pass/fail threshold and no CI timing assertion are added, and CI jobs, commands, runner labels, and timeouts remain unchanged.

k43_local_full_gate_command=bash current/check-step.sh
k43_local_wall_seconds=314.05
k43_local_user_seconds=555.31
k43_local_sys_seconds=41.70
k43_local_conditions=local 32-core x86_64 Linux host (hakim-linux, kernel Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D), full gate code tree with all current checks, same host and session, one run with /usr/bin/time -f
k43_local_instrument_limits=/usr/bin/time -f reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold
k43_parallel_group_serial_sum_seconds=119.81
k43_parallel_group_wall_seconds=42.00
k43_parallel_group_saved_seconds=77.81
k43_parallel_group_conditions=TALMA_GATE_TIMING_DIR parallel_jobs.tsv child durations for the six loader runners in two bounded groups on the final local tree: k37 19.25s, k38 19.31s, k40 17.37s, k41 20.53s, k42 22.70s, k43 20.66s; serial sum is the sum of the six child durations, group wall is the sum of the two group wall durations (19.31s + 22.70s), saved seconds is serial sum minus group wall; no timing threshold
k43_expected_increment=one B-LOADER-CONTEXT-LISTS release runner step, one K43a certification step, inherited loader runner pins with current-tree values, linear manifest growth for 87 new frozen files, and bounded parallel groups replacing six serial loader report generations; no compiler build and no historical release rerun
k43_ci_pr_check_observed_seconds=618
k43_ci_pr_platform_arm64_observed_seconds=178
k43_ci_conditions=GitHub Actions PR CI run 52030981654 on head 0fba735 (code and record head before final CI-record commit) success; unchanged jobs commands runners and timeouts; check 618 s below 960 s (80% of 20-minute timeout) and 1200 s; platform-arm64 178 s below 900 s
k43_ci_pr_check_steps=setup 1s, checkout 4s, classify 1s, static_docs 45s, cache 3s, toolchain 9s, build_assembler 28s, assembler_gate 85s, tier_gate 436s, post 1s, total 618s
k43_ci_pr_platform_arm64_steps=setup 1s, checkout 4s, classify 0s, static_docs 56s, cache 1s, toolchain 6s, build_assembler 25s, assembler_gate 80s, platform_gate 2s, post 0s, total 178s
k43_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

`OUTCOME T-C3=not met`; no target is marked met; `rows=79`; `closure:3`; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced.

## k44 L2 byte-induction fill peephole gate-cost record

The `talma_k44` tier is the L2 byte-induction fill peephole tier. It rotates `talma_k43` into retained `tiers/talma_k43/` (88 files, copy identity 88/88, 88 pinned sha256 rows; 97 retained tiers), keeps 89 files in `current/`, and changes 1 changed compiler-source file `current/lib/cmp/emit.talma` (sha256 `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`); `current/frozen.clif` is 1408892 bytes sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70` and the immediate-parent fixed point from `tiers/talma_k43/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/byte_induction_fill.py` (emitting `K44 BYTE-INDUCTION OK`) and gate steps `B-BYTE-INDUCTION-FILL` and `K44a`; `literal_search` CLIF bytes are 21193 parent to 21211 child, fillGo 688 to 706, `.text` 4007 to 3999, and the frozen-history manifest grows to 97 tiers and 4,229 tier file rows.

k44_local_full_gate_command=bash current/check-step.sh
k44_local_wall_seconds=323.03
k44_local_user_seconds=562.53
k44_local_sys_seconds=43.05
k44_new_step_wall_seconds=2.47
k44_local_conditions=local 32-core x86_64 Linux host (hakim-linux, kernel Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D), full gate code tree with all current checks, same host and session, one run with /usr/bin/time -f
k44_local_instrument_limits=/usr/bin/time -f reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold
k44_expected_increment=one B-BYTE-INDUCTION-FILL runner step measured 2.47 s plus one K44a certification step replacing K43a one-to-one, inherited loader runner current-seed refresh, linear manifest growth for 88 new frozen files, and records/docs refresh; projected check 660-700 s below 960 s and 1200 s; projected platform-arm64 178-190 s below 900 s; no CI job or timeout change
k44_ci_pr_check_observed_seconds=576
k44_ci_pr_platform_arm64_observed_seconds=168
k44_ci_conditions=GitHub Actions PR CI run 52043381115 on head f9c0fa6 (code and record head before final CI-record commit) success; unchanged jobs commands runners and timeouts; check 576 s below 960 s and 1200 s; platform-arm64 168 s below 900 s
k44_ci_pr_check_steps=setup 1s, checkout 4s, classify 0s, static_docs 43s, cache 1s, toolchain 8s, build_assembler 25s, assembler_gate 78s, tier_gate 413s, post 0s, total 576s
k44_ci_pr_platform_arm64_steps=setup 1s, checkout 5s, classify 0s, static_docs 57s, cache 1s, toolchain 7s, build_assembler 22s, assembler_gate 71s, platform_gate 1s, post 1s, total 168s
k44_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

`OUTCOME T-C3=not met`; no target is marked met; `rows=79`; `closure:3`; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced.

## k45 L4 STOP record and json_filter profiling tier gate-cost record

The `talma_k45` tier is the L4 STOP record and json_filter profiling tier. It rotates `talma_k44` into retained `tiers/talma_k44/` (89 files, copy identity 89/89, 89 pinned sha256 rows; the repository holds 98 retained tiers), keeps 89 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`), and `current/frozen.clif` (1408892 bytes, sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70`) are byte-identical to `tiers/talma_k44/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k44/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K45a`, retires `K44a` with one-to-one replacement `K45a`, and keeps the three-layer gate architecture, `(B-BYTE-INDUCTION-FILL)`, the six `B-LOADER-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k44/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k45`; the `matched json_filter baseline is recorded in k45 evidence` and the `k31 workload record preserved` values and conditions stay unchanged. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`.

The L4 STOP Phase 1 evidence on `dir_walk` with output `16384 40 802777` is: baseline `v0` parent k44 CLIF `65,593` B, `.text` `11,387` B, matched N=9 median `0.011655` s, pinned interleaved median `10.591` ms, N=21 median `0.011534` s; `vA word-8 loops` CLIF `68,869` B (`+3,276 B`), `.text` `11,747` B (`+360 B`), matched N=9 median `0.010857` s (`-6.85%`), pinned median `10.081` ms (`-4.8%`), N=21 `0.010926` s (`-5.27%`), exact parity, rejected for missing the 10% payoff and for CLIF and `.text` moving opposite the study estimate; `vB` word loops with NUL scans disabled CLIF `+5,894 B`, `.text` `+152 B`, `-6.7%`, rejected for broken NUL semantics and still below 10%; `vC` 32-byte unrolled copies CLIF `+6,369 B`, `.text` `+568 B`, instruction count `25,826,253` vs `vA` `25,824,358`, unpinned `0.010337` s, rejected for no instruction reduction and no gain; `vH` skip stat copy CLIF `+2,966 B`, `.text` `+288 B`, pinned `10.080` vs `10.591` ms (`-4.8%`), rejected for API overreach and out-of-bounds write; `vMax` maximal broken diagnostic CLIF `+2,658 B`, `.text` `-8 B`, pinned `9.840` vs `10.738` ms (`-8.36%`), rejected as the semantics-breaking upper bound that still misses 10%; `vG` no-libc-stat floor CLIF `+2,074 B`, `.text` `+144 B`, pinned `1.964` ms, cycles `4.47M` vs `vA` `7.16M` and parent `9.68M`, instrument floor only with parity failing by construction. The `2026-12-25` study attribution records that `dir_walk` retires `12.3x` C-O2 user instructions (`44.7M` vs `3.63M`), identical libc call counts, warm-cache stat floor about `7.7 ms`, and the study gap decomposition; the study estimated CLIF `-2 to -5 KB` and `.text` `-150 to -400 B`, which the tested candidates did not reproduce. Falsifier result: matched `-6.85%` and pinned `-4.8%`, with the broken `vMax` upper bound at `-8.36%`, `refute` the pre-stated 10% payoff claim for the `tested stdlib-only candidates`. Conclusion: the tested stdlib-only candidates do not meet the `10% threshold` under the `M6/M7/API constraints` and `no talma_k45 performance tier landed`; this is `not a proof` that no stdlib-only design could ever pass. `untested legal candidates` are `Stat representation/allocation removal` (expected cost: a compiler data-layout/constructor or API change touching all callers and M6/M7 shape checks), `compiler-side RC/drop/accessor work` (expected cost: a compiler-source change with fixed-point and seed rebuild and possible effects on F049/F070 and other workloads), a `new stdlib API` (expected cost: a public export/API change with M6/M7/export guard updates and caller updates), and `relaxing M6/M7 declarations` (expected cost: a policy and structural-guard change with revalidation of the stat/dir fault tests); these require a `separate charter` and decision.

Fresh matched k44-tree `json_filter` baseline: commands `bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload json_filter --out /tmp/k45_json_baseline.md` and `bash benchmarks/workloads/run.sh --check`; conditions host `hakim-linux`, AMD Ryzen 9 9950X3D, 32 cores, gcc 15.2.1, rustc 1.99.1, Python 3.14.11, seed `current/frozen.clif`, N=9 with one warm-up, `quiet host` at start (no process above 5% CPU), caps `32 GB vmem` run and `4 GB compile`, `60 s watchdog`, `output equality` checked with `cmp` before timing, empty-process floor `0.000798` s, peak RSS at 1600000 Talma `107296` KiB, C-O0 `107792` KiB, C-O2 `107556` KiB, Rust `108160` KiB. Largest size 1600000 medians: Talma `0.140644` s, C-O0 `0.243268` s, C-O2 `0.070222` s, Rust `0.050229` s, ratios T/C-O0 `0.58x`, T/C-O2 `2.00x`, T/Rust `2.80x`, output `145600 39028`; min and variance rows: Talma min `0.137152` var `2.902e-06`; C-O0 min `0.241427` var `1.984e-06`; C-O2 min `0.069819` var `9.927e-08`; Rust min `0.049507` var `1.023e-07`. Size 400000 medians: Talma `0.034968`, C-O0 `0.061321`, C-O2 `0.018250`, Rust `0.013184`, ratios `0.57x`, `1.92x`, `2.65x`, output `36400 16383`, mins `0.033932`, `0.060292`, `0.017804`, `0.012652`, variances `3.286e-07`, `2.157e-07`, `4.890e-08`, `1.283e-07`. Size 100000 medians: Talma `0.009274`, C-O0 `0.016015`, C-O2 `0.005059`, Rust `0.003915`, ratios `0.58x`, `1.83x`, `2.37x`, output `9100 8082`, mins `0.009036`, `0.015780`, `0.004954`, `0.003805`, variances `4.213e-08`, `1.815e-08`, `3.099e-08`, `1.971e-08`. Scaling step ratios `3.77x` and `4.02x`.

Profiling with `perf version 7.3.9` and `perf_event_paranoid=2`: `LC_ALL=C perf stat -e instructions:u,cycles:u -- <binary> 1600000` on `/tmp/k45_prof/json_talma`, `/tmp/k45_prof/json_c2`, and `/tmp/k45_prof/json_rs` (five runs each) had no skip and no scaling metadata. Median counts: Talma `instructions:u` `3,172,584,692` and `cycles:u` `742,556,370`; C-O2 `instructions:u` `2,090,897,343` and `cycles:u` `360,612,526`; Rust `instructions:u` `1,397,727,920` and `cycles:u` `251,576,501`; ratios Talma/C-O2 `1.52x` instructions and `2.06x` cycles, Talma/Rust `2.27x` instructions and `2.95x` cycles; user/sys medians Talma `0.136432`/`0.002003` s, C-O2 `0.065400`/`0.004279` s, Rust `0.045519`/`0.004035` s; `page-faults:u` `446`, `452`, `465`. `LC_ALL=C perf record -o /tmp/k45_prof/talma.perf.data -- /tmp/k45_prof/json_talma 1600000` captured `563 samples`, event count approx `752,742,585`, lost samples 0; `perf report --stdio --no-children` shares: `jExpect` `21.10%`, `jNumGo` `17.11%`, `digGo` `16.56%`, `appStr` `16.07%`, `appNum` `8.67%`, `jRec` `5.59%`, `revRange` `3.90%`, `jStrGo` `3.43%`, `genGo` `3.32%`, `jHex4` `3.07%`, `jArrayGo` `0.72%`, giving generation `48.52%` and parse/filter `51.02%`. A scratch phase clock copy `/tmp/k45_prof/json_filter_phase2.talma` is a scratch instrument whose totals are `not production timing`; output parity is exact `145600 39028`, production median `0.139842` s, scratch median `0.138417` s (`-1.02%`), and `instrumentation overhead` is `+3,325` instructions; phase medians over 11 runs: init `0.000240` ms, alloc `0.003080` ms, `generation` `69.658059` ms, `parse/filter` `68.607643` ms, `output` `0.016110` ms, dealloc `0.164919` ms, total inside main `137.908784` ms, process start/loader about `0.508` ms. The `heap interposer` `HEAPCOUNT` run reports Talma `2 malloc` and `2 free`, `204,800,128` malloc bytes, C-O2 malloc=2 free=1, Rust malloc=10 free=11 calloc=1 realloc=2; allocation/drop is about 0.12% and no RC samples appear, so `allocation/RC/drop` is small in the split; `libc` and `syscall` work is bounded by the measured user/sys split and the heap call counts. Instruments `cannot see`: user instruction counts exclude `kernel time`; sampling gives no `line-level` cost without symbols and inlines C-O2/Rust phases; the scratch clock adds clock reads and code-layout change; the heap interposer sees libc malloc/free only and cannot see compiler-generated `scalar/stack` work, RC imbalance, or `overreads`. Ranked `dominant` components are `generation` (about half; digit conversion and string append) and `parse/filter` (about half; literal match and number parse), while start/loader, allocation, drop, and output are small and `not separated` page-touch cost inside generation remains mixed with byte-loop work; a future `T-W3` charter should target those two dominant components, with candidates: digit conversion/append lowering in `T-W3` (expected cost compiler or stdlib helper work, modest CLIF/.text change; falsifier: below 10% json_filter median reduction or instruction-count gain with output mismatch); literal match and number parse optimization in `T-W3` (expected cost parser/codegen work, higher complexity; falsifier: below 10% json_filter median reduction, regression on another workload, or output mismatch); allocation/RC/drop removal is not a ranked T-W3 candidate because the measured share is about 0.12% and its upper bound is far below the dominant gap. `no T-W3 code change in k45`.

k45_local_full_gate_command=bash current/check-step.sh
k45_local_wall_seconds=318.98
k45_local_user_seconds=556.75
k45_local_sys_seconds=40.90
k45_new_step_wall_seconds=0.82
k45_local_conditions=local 32-core x86_64 Linux host (hakim-linux, kernel Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D), full gate tree with all current checks, same host and session, one run with /usr/bin/time -f
k45_local_instrument_limits=/usr/bin/time -f reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold
k45_expected_increment=one K45a certification step replacing K44a one-to-one measured 0.82 s standalone, inherited loader runner current-seed refresh, linear manifest growth for 89 new frozen files, and records/docs refresh; no new B-* step; observed check 875 s below 960 s and 1200 s; observed platform-arm64 175 s below 900 s; no CI job or timeout change
k45_ci_pr_check_observed_seconds=875
k45_ci_pr_platform_arm64_observed_seconds=175
k45_ci_conditions=GitHub Actions PR CI run 52053249567 on head 47de8d0802c0ca4d61583916f1c0b2f7fcccdcd5 (code and record head before final CI-record commit) success; unchanged jobs commands runners and timeouts; check 875 s below 960 s and 1200 s; platform-arm64 175 s below 900 s
k45_ci_pr_check_steps=setup 1s, checkout 5s, classify 0s, static_docs 72s, cache 2s, toolchain 8s, build_assembler 35s, assembler_gate 106s, tier_gate 642s, post 1s, total 875s
k45_ci_pr_platform_arm64_steps=setup 1s, checkout 4s, classify 0s, static_docs 65s, cache 1s, toolchain 6s, build_assembler 22s, assembler_gate 72s, platform_gate 1s, post 0s, total 175s
k45_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

`OUTCOME T-C3=not met`; no target is marked met; `rows=79`; `closure:3`; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced.

## k46 T-W3 append-copy unroll peephole gate-cost record

The `talma_k46` tier is the T-W3 append-copy unroll peephole increment. It rotates `talma_k45` into retained `tiers/talma_k45/` (89 files, copy identity 89/89, 89 pinned sha256 rows; the repository holds 99 retained tiers), keeps 90 files in `current/`, changes 1 changed compiler-source file among 19 compiler source files (`current/lib/cmp/emit.talma`, sha256 `ee9a73efcfa1f7614064b87705b44081312e47ef3de7c955654e839c1486cd99` replacing parent `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`), leaves 18 unchanged compiler source files including `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), and regenerates `current/frozen.clif` to `1439400` bytes sha256 `67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35` from parent `1408892` bytes sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70`; the immediate-parent fixed point from `tiers/talma_k45/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/t_w3_digit_append.py` (emitting `K46 T-W3 DIGIT-APPEND OK`), adds the `B-DIGIT-APPEND-LOWERING` step, adds `K46a`, retires `K45a` one-to-one, and keeps the three-layer architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. Phase 1 tested candidate 1 constant-divisor strength reduction (rejected: no measurable gain; multiply-high/shift was already strength-reduced by Cranelift), candidate 2 shared quotient/remainder (rejected: already merged by Cranelift GVN) and selected candidate 3 append-copy unroll (8 byte lanes, no word-size read, no out-of-bounds read); the matched N=9 `json_filter` median moved from `0.140971` s parent to `0.124945` s child (`-11.37%`) with output parity `9100 8082`, `36400 16383`, `145600 39028` at 100000/400000/1600000 records; the interleaved prototype median moved from `0.139005` s to `0.123478` s (`-11.17%`), instructions:u from `3,172,584,692` to `2,943,784,665`, cycles:u from `742,960,209` to `656,172,619`; json_filter CLIF bytes `29,379` to `30,934` (`+1,555`), appStr `631` to `2,186`, host `.text` `6,087` to `6,287` (`+200`). Guards cover empty, one-byte, embedded-escape, long, non-NUL, `INT64_MIN`, and `INT64_MAX` probes; `T-W3` remains `not met` with thresholds unchanged (`1.77x` T/C-O2, `2.49x` T/Rust, median above 0.080 s). Other workload targets remain met (`T-W1`, `T-W2`, `T-W4`, `T-W5`); matched `literal_search`, `dir_walk`, `expr_interp`, and `sort_map` deltas are recorded. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child self-compile median `0.207853` s to `0.188251` s (`-9.43%`), peak RSS `126332` to `120452` KiB, malloc `2663086` to `2651623`, free `55` to `34517` (`self-compile free` exemption), live `2663031` to `2617106`, requested `95133680` to `95085944`, with no non-free metric above 10% and no scaling fixtures regression; the same-session k45 parent self-compile is `0.191173` s to `0.188135` s (`-1.59%`) with peak RSS `120216` to `120100` KiB. Valgrind `--leak-check=no` reports `0 errors from 0 contexts` and no leak cleanliness is claimed. `linux-glibc-x86_64` is assembled on this host; `linux-glibc-aarch64` is not assembled on this host and aarch64 execution is not measured on the x86_64 host; CLIF is target-independent. The falsifier is a matched `json_filter` median reduction below the 10% payoff, output mismatch, semantic edge-case failure, another workload target regression, self-compile strict child-below-parent failure, or fixed-point failure; none occurred. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena; no timing threshold; no CI timing assertion; no committed workload record rewrite in k46; matched parent/child json_filter rerun is recorded; k31 workload record preserved. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`.

The k42 control-spread assertion correction is recorded in k46. The before literal was `parent_control_spread_kib=420 child_control_spread_kib=324`; the tier history: k42 428/552, k43 156/584, k44 420/324, k45 420/324 uses the fixed parent `tiers/talma_k41/frozen.clif`. The same-tree rerun evidence: spread 384 and 164 KiB with identical deterministic series in `multi_compile.py`; implementer observed samples: 300/452, 272/368, 460, 148, 268. Exact equality on these two fields is not a deterministic invariant; this correction is independent of the T-W3 lowering candidate. The replacement assertion is numeric presence in gate and validator: `parent_control_spread_kib=[0-9]+ child_control_spread_kib=[0-9]+` in `current/check-step.sh`, and validator diagnostic `FIXED line missing or non-numeric parent_control_spread_kib` or `FIXED line missing or non-numeric child_control_spread_kib` in `current/test/loader_root_pairs_release.py`. New fault arms missing_control_spread and nonnumeric_control_spread are added; k42faults count 9 -> 11. The peak_rss_growth_above_control_spread and series_identical remain unchanged and are still executed. The FIXED deterministic fields, cycle counts, release deltas, heap/source/isolated tokens, all other K42 tokens and fault arms remain byte-identical except the two new fault arms and count updates; no other inherited assertion, pin, or fault arm was changed except the two new arms and their counts. Frozen `tiers/talma_k45/check-step.sh` and earlier tiers retain the literal as historical evidence and were not rewritten.

k46_local_full_gate_command=bash current/check-step.sh
k46_local_wall_seconds=327.04
k46_local_user_seconds=566.95
k46_local_sys_seconds=41.21
k46_new_step_wall_seconds=1.915
k46_local_conditions=local 32-core x86_64 Linux host (hakim-linux, kernel Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D), full gate tree with all current checks, same host and session, one run with /usr/bin/time -f
k46_local_instrument_limits=/usr/bin/time -f reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold
k46_expected_increment=one B-DIGIT-APPEND-LOWERING digit/append runner step and one K46a certification step replacing K45a one-to-one, inherited loader runner current-seed refresh, two k42 control-spread validator fault arms, linear manifest growth for 89 new frozen files, and records/docs refresh; no timing threshold; no CI job or timeout change
k46_ci_pr_check_observed_seconds=868
k46_ci_pr_platform_arm64_observed_seconds=129
k46_ci_conditions=GitHub Actions PR CI run 52072984258 on head 11a5b18c53c745ef1682690bc531d94a57a791a3 (code and record head before final CI-record commit) success; unchanged jobs commands runners and timeouts; check 868 s below 960 s and 1200 s; platform-arm64 129 s below 900 s
k46_ci_pr_check_steps=setup 1s, checkout 5s, classify 0s, static_docs 76s, cache 2s, toolchain 8s, build_assembler 33s, assembler_gate 104s, tier_gate 637s, post 1s, total 868s
k46_ci_pr_platform_arm64_steps=setup 1s, checkout 3s, classify 1s, static_docs 56s, cache 2s, toolchain 5s, build_assembler 14s, assembler_gate 43s, platform_gate 0s, post 1s, total 129s
k46_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

## k47 T-W3 literal-match lowering gate-cost record

The `talma_k47` tier is the T-W3 literal-match lowering increment. It rotates `talma_k46` into retained `tiers/talma_k46/` (90 files, copy identity 90/90, 90 pinned sha256 rows; the repository holds 100 retained tiers), keeps 91 files in `current/`, changes 1 changed compiler-source file among 19 compiler source files (`current/lib/cmp/emit.talma`, sha256 `875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb` replacing parent `ee9a73efcfa1f7614064b87705b44081312e47ef3de7c955654e839c1486cd99`), leaves 18 unchanged compiler source files including `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), and regenerates `current/frozen.clif` to `1478585` bytes sha256 `a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46` from parent `1439400` bytes sha256 `67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35`; the immediate-parent fixed point from `tiers/talma_k46/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/t_w3_parse_lowering.py` (emitting `K47 T-W3 PARSE-LOWERING OK`), adds the `B-PARSE-LOWERING` step, adds `K47a`, retires `K46a` one-to-one, and keeps the three-layer architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The selected `literal-match loop lowering` recognizes the `jExpect`-shaped NUL-terminated literal-match loop and emits `8 sequential byte lanes` with each lane testing the literal byte for zero before the corresponding input load and before any later lane load, `no word-size read`, and `no read past the literal terminator`; the load order keeps `overlapping literal/input` behavior exact, and any shape outside the preconditions falls back to the existing T22 emission unchanged. Guards cover `empty`, `one-byte`, `seven`, `eight`, `nine`, `sixteen`, `long`, `NUL terminator`, `mismatch at each lane`, `overlapping literal/input`, and `high-bit bytes` probes.

Step 0 profile refresh on the merged k46 tree used `LC_ALL=C perf stat -e instructions:u,cycles:u -- /tmp/k47_prof/json_talma 1600000` five times and `LC_ALL=C perf record -o /tmp/k47_prof/talma.perf.data -- /tmp/k47_prof/json_talma 1600000`, with `perf version 7.3.9` and `perf_event_paranoid=2`. `488 samples` with `lost samples 0` gave `jExpect 23.09%`, `digGo 19.23%`, `jNumGo 15.68%`, `appStr 13.32%`, `jRec 7.84%`, `revRange 6.05%`, `appNum 5.06%`, `jStrGo 4.53%`, `genGo 2.95%`, `jHex4 2.04%`, and `jArrayGo 0.20%`, for `generation 46.61%` and `parse/filter 53.38%`; median instruction count was `2,943,784,662` and median cycle count was `657,411,682`. This profile is measurement evidence, not a production timing record; user instructions exclude kernel time, sampling has no line-level cost and inlines C peers, and the profile is x86_64 only.

| profile symbol | share |
|---|---:|
| jExpect | 23.09% |
| digGo | 19.23% |
| jNumGo | 15.68% |
| appStr | 13.32% |
| jRec | 7.84% |
| revRange | 6.05% |
| appNum | 5.06% |
| jStrGo | 4.53% |
| genGo | 2.95% |
| jHex4 | 2.04% |
| jArrayGo | 0.20% |
| generation total | 46.61% |
| parse/filter total | 53.38% |

The Step 0 profile refresh table is above.

The Phase 1 experiment table is:

| variant | mechanism | CLIF bytes | .text bytes | matched N=9 median | instructions:u and cycles:u | parity and guards | decision |
|---|---|---:|---:|---|---|---|---|
| parent k46 baseline | `tiers/talma_k46/frozen.clif` and pre-edit `current/` | `30,934` json_filter | `6,287` | `0.123934` s matched parent | `2,943,784,658` instructions, `656,693,281` cycles | output `9100 8082`, `36400 16383`, `145600 39028` exact | baseline |
| candidate 1 paired signed range-check lowering | exact `(isub x C1) ule (C2 - C1)` for `(iand (icmpGe x C1) (icmpLe x C2))`, signed constants in either operand order, `C1 <= C2` | `30,714` json_filter (`-220`) | `6,247` (`-40`) | `0.123876` s parent vs `0.125016` s variant (`+0.92%`) | `2,943,784,658` parent vs `2,836,020,884` variant instructions, `656,693,281` parent vs `662,776,876` variant cycles | exact output parity at all three sizes; wrap and boundary probes exact | rejected: `below 10%` payoff, median slightly above parent |
| candidate 2 literal-match loop lowering | 8-lane sequential byte unroll of the `jExpect`-shaped loop with literal zero test before input load and fallback unchanged | `33,228` json_filter (`+2,294`), jExpect `764` to `3,058` (`+2,294`) | `6,567` (`+280`) | `0.123836` s parent vs `0.105048` s variant (`-15.17%`) | `2,943,784,658` parent vs `2,759,784,624` variant instructions, `655,708,644` parent vs `547,536,074` variant cycles | exact output parity at all three sizes; empty/one-byte/seven/eight/nine/sixteen/long/mismatch/alias/high-bit probes exact; fallback unchanged | `selected` and landed |
| candidate 2 compiler-source lowering | conservative `k47mExpectLoopInfo` precondition matcher and `k47mEmitExpectLoop` emitter in `current/lib/cmp/emit.talma` with existing T22 fallback | `33,228` json_filter (`+2,294`) | `6,567` (`+280`) | `0.123934` s parent vs `0.104698` s child (`-15.52%`) | `2,943,784,662` parent vs `2,759,784,624` child instructions | exact output parity at 100000/400000/1600000 records; probes exact; fallback CLIF unchanged | `selected` and landed |


| matched run | parent k46 | child k47 | delta | note |
|---|---:|---:|---:|---|
| json_filter 1,600,000 Talma median | `0.123934` s | `0.104698` s | `-15.52%` | output byte-equal |
| json_filter 1,600,000 T/C-O2 | `1.78x` | `1.49x` | `-0.29x` | `T-W3` threshold `1.25x` |
| json_filter 1,600,000 T/Rust | `2.50x` | `2.10x` | `-0.40x` | `T-W3` threshold `1.50x` |
| json_filter CLIF bytes | `30,934` | `33,228` | `+2,294` | jExpect `764` to `3,058` |
| json_filter host .text bytes | `6,287` | `6,567` | `+280` | size command, host cc |

Matched N=9 `json_filter` runs at 1,600,000 records moved from `0.123934` s parent to `0.104698` s child (`-15.52%`) with byte-identical output `9100 8082`, `36400 16383`, and `145600 39028` at 100000/400000/1600000 records; ratios are `1.49x` T/C-O2 and `2.10x` T/Rust. `T-W3` remains `not met` with `thresholds unchanged`: median `0.104698` s is above `0.080` s, T/C-O2 is above `1.25x`, and T/Rust is above `1.50x`. The new runner emits `K47 T-W3 PARSE-LOWERING OK`, records before-failing parent evidence, checks the 8-lane positive invariant, covers the semantic edge probes above, runs the `json_filter` parity check at all three sizes, runs a `Valgrind` child `--leak-check=no` arm reporting `0 errors from 0 contexts` with `no leak cleanliness is claimed`, and fires fault compilers `disabled`, `wrong_exit`, and `wrong_stride`. The other workload matched runs into `/tmp` showed `literal_search` `0.136083` s to `0.136874` s (`+0.58%`, `T-W1` met), `dir_walk` `0.011603` s to `0.011378` s (`-1.94%`, `T-W2` met), `expr_interp` `0.088066` s to `0.087268` s (`-0.91%`, `T-W4` met), and `sort_map` `0.184741` s to `0.246127` s (`+33.20%`) with a rerun `0.194925` s to `0.226564` s (`+16.23%`) and identical compiled CLIF; direct interleaved timing of the two identical-code binaries gave medians `0.208793` s and `0.204825` s, so the sort_map difference is session noise and `T-W5` remains met. The four non-json_filter workloads compile to byte-identical CLIF parent and child. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child self-compile median `0.207305` s to `0.187963` s (`-9.33%`), peak RSS `130744` to `123964` KiB, malloc `2737170` to `2725402`, free `55` to `35088` under the `self-compile free` exemption, live `2737115` to `2690314`, requested bytes `97470960` to `97421840`, with `no non-free metric above 10%` and all scaling fixtures within the margin; maximum scaling fixture increase `+1.03%`; the same-session k46 parent comparison records `0.189011` s to `0.187436` s (`-0.83%`), peak RSS `123528` to `123704` KiB, identical allocation counts, and maximum scaling increase `+4.44%`. `linux-glibc-x86_64` is assembled on this host; `linux-glibc-aarch64` is not assembled on this host and `aarch64 execution is not measured on the x86_64 host`; CLIF is target-independent. Instrument limits: workload timing includes process start and cannot separate generation, parsing, and output phases; the profile user instruction count excludes kernel time and sampling has no line-level cost and inlines C peers; Valgrind uses `--leak-check=no` and cannot assert leak cleanliness.

The falsifier is a matched `json_filter` median reduction below the `10% payoff`, output mismatch, semantic edge-case failure, another workload target regression, compiler self-compile strict child-below-parent failure, or fixed-point failure; none occurred. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`; `no committed workload record rewrite in k47`; `matched parent/child json_filter rerun is recorded`; `k31 workload record preserved`. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`.


k47_local_full_gate_command=bash current/check-step.sh
k47_local_wall_seconds=327.46
k47_local_user_seconds=565.57
k47_local_sys_seconds=41.16
k47_new_step_wall_seconds=1.90
k47_local_conditions=local 32-core x86_64 Linux host (hakim-linux, kernel Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D), full gate tree with all current checks, same host and session, one run with /usr/bin/time -p
k47_local_instrument_limits=/usr/bin/time -p reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold
k47_expected_increment=one B-PARSE-LOWERING literal-match lowering runner step and one K47a certification step replacing K46a one-to-one, inherited loader runner current-seed refresh, linear manifest growth for 90 new frozen files, and records/docs refresh; local full gate 327.46 s against k46 327.04 s (+0.42 s), projected CI below 960 s; no timing threshold; no CI job or timeout change
k47_ci_pr_check_observed_seconds=734
k47_ci_pr_platform_arm64_observed_seconds=191
k47_ci_conditions=GitHub Actions PR CI run 52082870844 on head a813a43ff4e92bc9ef0b133419dbb114bd7ee0ed success; unchanged jobs commands runners and timeouts; check 734 s below 960 s and 1200 s; platform-arm64 191 s below 900 s
k47_ci_pr_check_steps=setup 1s, checkout 5s, classify 0s, static_docs 68s, cache 2s, toolchain 7s, build_assembler 27s, assembler_gate 86s, tier_gate 535s, post 0s, total 734s
k47_ci_pr_platform_arm64_steps=setup 2s, checkout 4s, classify 0s, static_docs 76s, cache 2s, toolchain 5s, build_assembler 24s, assembler_gate 75s, platform_gate 0s, post 1s, total 191s
k47_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

## talma_k48 STOP record and latency-bound analysis

The `talma_k48` tier is the record-only STOP record and latency-bound analysis tier. It rotates `talma_k47` into retained `tiers/talma_k47/` (91 files, copy identity 91/91, 91 pinned sha256 rows; the repository holds 101 retained tiers), keeps 91 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb`), and `current/frozen.clif` (1478585 bytes, sha256 `a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46`) are byte-identical to `tiers/talma_k47/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k47/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K48a`, retires `K47a` with one-to-one replacement `K48a`, and keeps the three-layer gate architecture, all inherited `B-*` steps including `B-PARSE-LOWERING` and `current/test/t_w3_parse_lowering.py`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k47/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k48`; the `k31 workload record preserved` values and conditions stay unchanged.

Step 0 accepted post-k47 profile refresh used `perf version 7.3.9`, `perf_event_paranoid=2`, x86_64, 32 logical CPUs; five `LC_ALL=C perf stat -e instructions:u,cycles:u -- /tmp/k48_prof/json_talma 1600000` runs had median `instructions:u` `2,759,784,624` (runs `2759784614, 2759784620, 2759784624, 2759784626, 2759784638`) and median `cycles:u` `548,819,557` (runs `548466507, 548676009, 548819557, 552208950, 556215627`); `LC_ALL=C perf record -o /tmp/k48_prof/talma.perf.data -- /tmp/k48_prof/json_talma 1600000` captured `422 samples`, event count approx `551,152,856`, `Total Lost Samples: 0`. Accepted per-symbol shares are:

| profile symbol | share |
|---|---:|
| digGo | 21.07% |
| appStr | 17.40% |
| jNumGo | 16.57% |
| jExpect | 12.46% |
| jRec | 9.54% |
| appNum | 7.44% |
| revRange | 6.74% |
| jStrGo | 3.18% |
| jHex4 | 2.69% |
| genGo | 2.36% |
| jArrayGo | 0.49% |
| unknown | 0.06% |
| generation total | 55.01% |
| parse/filter total | 44.93% |

Sampling-noise caveat: per-symbol shares vary run-to-run at `422 samples`. An independent rerun with the same `422 samples` produced `digGo` `20.32%`, `appStr` `14.77%`, `jNumGo` `16.70%`, `jExpect` `12.99%`, `jRec` `6.17%`, `appNum` `11.08%`, `revRange` `5.43%`, `jStrGo` `3.93%`, `jHex4` `4.91%`, `genGo` `3.69%`, and `generation` about `55.3%` / `parse/filter` about `44.7%`. The robust conclusion is the ~55/45 generation/parse split and dominance of `digGo`, `appStr`, `jNumGo`, and `jExpect`, not individual percentages to 0.01%.

Parent baseline command `bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload json_filter --out /tmp/k48_json_parent.md`; matched N=9 median `0.106065` s (min `0.105395`, var `8.392e-07`), T/C-O2 `1.48x`, T/Rust `2.06x`, byte-equal output `9100 8082`, `36400 16383`, `145600 39028` and byte-equal peers. The pre-stated 10% threshold corrected to `<= 0.0954585` s (`0.106065 * 0.9`); the rounded boundary `<= 0.095459` s differs by 0.5 µs and no decision changes.

| variant | mechanism | json_filter CLIF bytes | host `.text` bytes | matched N=9 median | instructions:u / cycles:u | parity and guards | decision |
|---|---|---:|---:|---|---|---|---|
| parent k47 baseline | `current/frozen.clif` and pre-edit `current/` | `33,228` | `6,567` | `0.106065` s | `2,759,784,624` / `548,819,557` | output `9100 8082`, `36400 16383`, `145600 39028`, byte-equal peers | baseline |
| candidate 1 `jNumGo` 8-lane unroll | `k48nNumParseLoopInfo` matcher and `k48nEmitNumParseLoop` emitter in scratch `emit.talma`; 8 sequential lanes, masked byte load per lane, 48..57 test before accumulate, per-lane finish path with `storeI64` to matched address, T22 fallback unchanged | `36,588` (`+3,360`); `jNumGo` `1,088` -> `4,448` | `7,695` (`+1,128`) | `0.107000` s (`+0.88%`) | `2,818,161,791` / `553,338,347` | exact parity at all three sizes; only `jNumGo` changed in CLIF; assembler accepted | rejected: median above parent; objdump shows five callee-saved register spills and duplicated per-exit accumulate sequences; instructions +2.12% |
| candidate 2 `digGo` 8-lane + pointer carry | `k48dDigitLoopInfo` matcher and `k48dEmitDigitLoop` emitter; 8 sequential lanes carrying `q = p+i`, `n==0` test before each store, same `srem`/`sdiv` by 10, `ireduce.i8`/`store.i8`, T22 fallback unchanged | `35,159` (`+1,931`); `digGo` `615` -> `2,546` | `7,063` (`+496`) | `0.101238` s (`-4.55%`) | `2,686,757,175` / `523,334,891` | exact parity at all three sizes; only `digGo` changed in CLIF; assembler accepted | rejected: below the 10% payoff |
| candidate 3 `appStr` 8->16 lane extension | extend k46 append-copy unroll in scratch `emit.talma` from 8 to 16 lanes; same zero-before-store and later-load order, no word-size read, no out-of-bounds read, T22 fallback unchanged | `35,129` (`+1,901`); `appStr` `2,122` -> `4,023` | `6,807` (`+240`) | `0.103923` s (`-2.02%`) | `2,745,384,618` / `541,101,587` | exact parity at all three sizes; only `appStr` changed in CLIF; assembler accepted | rejected: below the 10% payoff |

Each candidate was a scratch compiler under `/tmp/talma-k48/` compiled from modified `emit.talma` with the k47 compiler, assembled with the unmodified `assembler/target/release/talma_assembler`, and timed via `bash benchmarks/workloads/run.sh --seed <candidate_clif_A> --workload json_filter --out /tmp/k48_json_candN.md`; parity was checked via `cmp` before timing at all three sizes, the quiet-host check passed, and caps were `32 GB run / 4 GB compile / 60 s watchdog`. Per-candidate synthetic edge-probe suites were not run because no candidate passed the payoff gate. The prototype scratch trees were discarded and `no /tmp evidence remains`; `no PR or branch from the k48 attempt exists`. The discarded prototype CLIF/instruction claims are recorded as reported and verified by internal consistency and arithmetic; independent verification confirmed the baseline, profile split, corrected arithmetic, and internal consistency, but could not re-derive the discarded prototype CLIF/instruction claims because the scratch trees were discarded.

Instrument limits: single-host `time.perf_counter` process-lifecycle timings, one warm-up, N=9; perf excludes kernel time, has no line-level cost, inlines C peers, and is x86_64 only; the workload timing includes process start and cannot separate generation, parsing, and output phases; no leak-check or semantic-probe claim is made for the unlanded prototypes.

Falsifier result: all three tested candidates missed the 10% threshold; best was candidate 2 at `-4.55%` (`0.106065` -> `0.101238` s), so the pre-stated 10% payoff claim is `refute`d for the tested single-shape prototypes; a differently structured emission or a combined increment was not tested. Labeled latency-bound hypothesis: the surviving hot loops are latency-bound (`jNumGo` accumulator multiply chain, `digGo` divide-by-10 chain about `4-6 cycles per digit`) or close to the per-byte branch/store floor (`appStr` about `1.1 cycles per byte`); falsifier: a chartered exact implementation reaching `<= 0.0954585` s with byte parity and semantic probes passing. Conclusion: `no talma_k48 performance tier landed`; no compiler source, stdlib, seed, or benchmark source/runner/record change occurred; T-W3 remains `not met` at `0.104698` s with `thresholds unchanged`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`; `no committed workload record rewrite in k48`; `k31 workload record preserved`. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/FREEZE_READINESS.md`, `current/PROPOSAL.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

k48_local_full_gate_command=bash current/check-step.sh
k48_local_wall_seconds=346.20
k48_local_user_seconds=590.29
k48_local_sys_seconds=42.34
k48_new_step_wall_seconds=0.92
k48_local_conditions=local 32-core x86_64 Linux host (hakim-linux, kernel Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D), full gate tree with all current checks, same host and session, one run with /usr/bin/time -p
k48_local_instrument_limits=/usr/bin/time -p reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold
k48_expected_increment=record-only tier with one K48a certification step replacing K47a one-to-one, linear manifest growth for 91 new frozen files, and records/docs/policy refresh; local full gate 346.20 s against k47 327.46 s (+18.74 s); no new B-* step; no timing threshold; no CI job or timeout change
k48_ci_pr_check_observed_seconds=938
k48_ci_pr_platform_arm64_observed_seconds=140
k48_ci_conditions=GitHub Actions PR CI run 52097000414 on head 20dba6d8dff66ed65b3bb0622518b125ca272ec7 (code and record head before final CI-record commit) success; unchanged jobs commands runners and timeouts; check 938 s below 960 s and 1200 s; platform-arm64 140 s below 900 s
k48_ci_pr_check_steps=setup 1s, checkout 5s, classify 0s, static_docs 94s, cache 1s, toolchain 9s, build_assembler 39s, assembler_gate 118s, tier_gate 668s, post 0s, total 938s
k48_ci_pr_platform_arm64_steps=setup 1s, checkout 3s, classify 0s, static_docs 68s, cache 2s, toolchain 6s, build_assembler 13s, assembler_gate 43s, platform_gate 1s, post 0s, total 140s
k48_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

## talma_k49 T-W3 combined lowering gate-cost record

The `talma_k49` tier is the T-W3 combined lowering tier. It rotates `talma_k48` into retained `tiers/talma_k48/` (91 files, copy identity 91/91, 91 pinned sha256 rows; the repository holds 102 retained tiers), keeps 92 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`, parent k48 sha256 `875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb`) adds `k49dDigitLoopInfo` and `k49dEmitDigitLoop` for the digGo 8 sequential lanes pointer-carry lowering, `k49rRevLoopInfo` and `k49rEmitRevLoop` for revRange 8-lane byte-swap loop unrolling, and extends the k46 append-copy unroll to 16 byte lanes; the other 18 unchanged compiler source files including `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) are byte-identical to `tiers/talma_k48/`. `current/frozen.clif` is 1535983 bytes sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641` from parent seed `tiers/talma_k48/frozen.clif` (1478585 bytes sha256 `a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46`); the immediate-parent fixed point holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/t_w3_combined_lowering.py` emitting `K49 T-W3 COMBINED-LOWERING OK`, adds `B-COMBINED-LOWERING`, adds `K49a`, retires `K48a` one-to-one with replacement `K49a` (and preserves `K47a` ledger), keeps the three-layer gate architecture, all inherited `B-*` steps including `B-PARSE-LOWERING` and `B-DIGIT-APPEND-LOWERING`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active.

Phase 1 selected the combined T-W3 digit-conversion and append-copy lowering at the 6% threshold: json_filter CLIF bytes moved from 33,228 to 38,712 (delta 5,484; digGo 678 to 2,571, appStr 2,186 to 4,087, revRange 821 to 2,511), and host .text bytes moved from 6,567 to 7,575 (delta 1,008). Candidate 1 combined digGo plus appStr moved matched N=9 json_filter from 0.104724 s parent to 0.099709 s variant (-4.79%), instructions:u 2,759,784,620 to 2,672,357,180, cycles:u 551,562,190 to 522,717,259; candidate 2 added revRange and moved 0.104131 s parent to 0.095428 s variant (-8.36%), cycles median 498,421,988; the landed matched parent/child run moved 0.105498 s parent to 0.095273 s child (-9.69%) with the 6% payoff boundary <= 0.09916812 s, parity exact 9100 8082, 36400 16383, and 145600 39028 at 100000/400000/1600000 records. `T-W3` remains `not met` with `thresholds unchanged`: 0.095273 s is above 0.080 s, T/C-O2 is 1.36x, and T/Rust is 1.92x. Other matched workloads were literal_search 0.138943 s to 0.135792 s, dir_walk 0.011423 s to 0.011356 s, expr_interp 0.087922 s to 0.087720 s, and sort_map 0.193686 s to 0.183559 s, all with byte-equal output and changed compiled CLIF from the digGo lowering.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child self-compile 0.217934 s to 0.197631 s (-9.32%), peak RSS 127872 KiB, no non-free metric above 10%, and scaling fixtures within the margin; the same-session k48 parent comparison records 0.198452 s to 0.198313 s (-0.07%). The runner covers positive digGo, appStr, and revRange invariants, k48 parent before-failing evidence, semantic edge probes, fallback guards, three fault compilers, json_filter parity, and a Valgrind `--leak-check=no` arm reporting `0 errors from 0 contexts` with `no leak cleanliness is claimed`; emitted CLIF is target-independent for `linux-glibc-x86_64` and `linux-glibc-aarch64`, and `aarch64 execution is not measured on the x86_64 host`. Instrument limits: single-host process-lifecycle timing and size command; perf excludes kernel time and has no line-level cost; Valgrind cannot assert leak cleanliness; the falsifier is a matched reduction below 6%, output mismatch, semantic failure, another workload target regression, compiler self-compile failure, or fixed-point failure. `OUTCOME T-C3=not met`; `T-C3 is not met`; `no target is marked met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena; no timing threshold; no CI timing assertion; `no committed workload record rewrite in k49`; `matched parent/child json_filter rerun is recorded`; `k31 workload record preserved`. Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

k49_local_full_gate_command=bash current/check-step.sh
k49_local_wall_seconds=340.78
k49_local_user_seconds=582.39
k49_local_sys_seconds=42.39
k49_local_conditions=single host session; quiet host at start; full gate exit 0 on code-and-record head before the CI-duration fields update
k49_local_instrument_limits=/usr/bin/time -v wall/user/sys; single host session; no timing threshold
k49_new_step_wall_seconds=1.92
k49_expected_increment=about 2 seconds over the k48 gate from the single combined lowering runner standalone median 1.92 s wall
k49_ci_pr_check_observed_seconds=772
k49_ci_pr_platform_arm64_observed_seconds=195
k49_ci_conditions=GitHub Actions PR CI run 52112088591 on head e39871f772e941776f07f684971042a536a67b63 success; unchanged jobs commands runners and timeouts; check 772 s below 960 s and 1200 s; platform-arm64 195 s below 900 s
k49_ci_pr_check_steps=setup 1s, checkout 5s, classify 0s, static_docs 82s, cache 2s, toolchain 8s, build_assembler 26s, assembler_gate 84s, tier_gate 560s, post 0s, total 772s
k49_ci_pr_platform_arm64_steps=setup 2s, checkout 4s, classify 0s, static_docs 89s, cache 1s, toolchain 5s, build_assembler 22s, assembler_gate 68s, platform_gate 2s, post 0s, total 195s
k49_no_timing_threshold=yes

## talma_k50 STOP record and root-cause analysis gate-cost record

The `talma_k50` tier is the record-only STOP record tier. It rotates `talma_k49` into retained `tiers/talma_k49/` (92 files, copy identity 92/92, 92 pinned sha256 rows; the repository holds 103 retained tiers), keeps 92 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k49/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k49/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K50a`, retires `K49a` with one-to-one replacement `K50a`, and keeps the three-layer gate architecture, all inherited `B-*` steps including `B-COMBINED-LOWERING`, `B-PARSE-LOWERING`, and `B-DIGIT-APPEND-LOWERING`, `current/test/t_w3_combined_lowering.py`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k49/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k50`; the `k31 workload record preserved` values and conditions stay unchanged; `no matched parent/child json_filter rerun is recorded in k50`.

Root-cause experiment and STOP record. The rejected k50 implementation from unlanded PR #54 measured matched `json_filter` at 1,600,000 records from k49 parent `0.096175` s to candidate 3 `0.083319` s (`-13.37%`), with byte-equal output `9100 8082`, `36400 16383`, and `145600 39028`; candidate 1 `jNumGo` strength reduction measured `-0.61%` and candidate 2 with the 16-lane `jExpect` measured `-1.05%`; candidate 3 changed json_filter CLIF bytes from `38,712` to `53,486` and host `.text` bytes from `7,575` to `8,879`; matched other workloads were `literal_search` `0.135628` s to `0.134083` s, `dir_walk` `0.011482` s to `0.011441` s, `expr_interp` `0.088207` s to `0.088206` s, and `sort_map` `0.189516` s to `0.186513` s, all byte-equal with identical compiled CLIF and targets met. `T-W3` remains `not met` with `thresholds unchanged`: `0.083319` s is above `0.080` s, T/Rust is `1.68x` above `1.50x`, and T/C-O2 is `1.18x` below `1.25x`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met. The unlanded PR #54 `current/COMPILER_BENCHMARK.md` recorded parent k14 to child self-compile `0.232293` s to `0.209050` s (`-10.01%`), peak RSS `140180` to `133180` KiB, `no non-free metric above 10%`, and `scaling fixtures` within the margin; that cumulative k14 comparison does not discharge the charter's immediate-parent strict requirement. Same-session k49 strict child-below-parent checks failed: three benchmark-protocol runs measured `0.208568` s to `0.208361` s (`-0.10%`), `0.207700` s to `0.208862` s (`+0.56%`), and `0.208040` s to `0.210328` s (`+1.10%`); an interleaved 21-pair direct check measured `0.236475` s to `0.237635` s (`+0.49%`). The performance tier is not accepted or merged while this strict check fails, and `no talma_k50 performance tier landed`.

| variant | seed bytes | delta vs k49 | host `.text` bytes | `.text` delta vs k49 | benchmark protocol parent -> child median | interleaved 3-round deltas | overall interleaved |
|---|---:|---:|---:|---:|---|---|---|
| parent k49 | `1,535,983` | `0` | `323,551` | `0` | baseline | baseline | baseline |
| candidate 1 `jNumGo` only | `1,567,553` | `+31,570` | `332,055` | `+8,504` | `0.204296 -> 0.202712` s (`-0.78%`) | `-0.002%`, `-0.652%`, `-1.099%` | `-0.504%` |
| candidate 2 + 16-lane `jExpect` | `1,567,559` | `+31,576` (`+6` vs candidate 1) | `332,055` | `+8,504` (`+0` vs candidate 1) | `0.201480 -> 0.203102` s (`+0.81%`) | `-0.344%`, `+0.539%`, `-0.621%` | `-0.120%` |
| candidate 3 all three (`jRec`) | `1,599,409` | `+63,426` (`+31,850` vs candidate 2) | `338,983` | `+15,432` (`+6,928` vs candidate 2) | `0.206546 -> 0.208474` s (`+0.93%`) | `+1.676%`, `+1.247%`, `+0.752%` | `+1.146%` |
| compact emit-time `jRec` control | `1,582,591` | `+46,608` (`+15,032` vs candidate 2) | `335,247` | `+11,696` (`+3,192` vs candidate 2) | `0.206850 -> 0.207563` s (`+0.34%`) | `+0.729%`, `+0.716%`, `+0.047%` | `+0.348%` |

The k49 parent compiling each candidate source emits byte-identical compiler-source CLIF to that candidate seed (`cmp` exit 0; seed growth is helper source, not applied rewrites; growth splits `jNumGo +31,570`, `jExpect +6`, `jRec +31,850`). The `jRec` specialization layer adds `31,850` seed bytes and `6,928` host `.text` bytes and produces the `+0.93%` benchmark and `+1.146%` interleaved slowdown; the 16-lane `jExpect` layer adds 6 bytes and 0 `.text` bytes and is near parent at `-0.120%` interleaved; removing `jRec` drops the `json_filter` payoff to about 1%, below 6%; the compact `jRec` control still measures `+0.348%` interleaved because compiler-source codegen stays identical to k49 while the binary carries added helper code. No bounded precondition or emission change keeps the payoff at or above 6% while passing strict child-below-parent. Scope and uncertainty: a differently structured `jRec` implementation or another non-`jRec` combination reaching at least 6% is untested. Conclusion: `no talma_k50 performance tier landed`; compiler source, stdlib, seed, and benchmark corpus are unchanged from k49; `T-W3` remains `not met` with `thresholds unchanged`; `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; objective 2 paused at `talma_k43`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`; `no committed workload record rewrite in k50`; `k31 workload record preserved`.

Human immediate-parent concern and retrospective audit. Committed records k16 through k43 carry only the k14 comparison. Report-only same-session immediate-parent evidence records k44 `+0.40%` versus k43 with a retrospective 21-pair mixed result of `-0.09%` median delta, `+1.24%` mean pair, and `+0.54%` median pair (noise-level, unproven); k45 and k48 are record-only tiers that derive 0 by copy identity; k46 report `-1.59%` with retrospective median `-0.64%` and mean `-0.95%` negative; k47 report `-0.83%` with retrospective median `+0.89%` and mean `+1.55%` (sign flip; historical single-session result within noise and not robust); k49 report `-0.07%` with retrospective median `-0.54%` and mean `-0.28%` negative; k50 fails the strict check. Retrospective measurement limits: current host and session, both compilers compiling the child source and library, 21 alternating pairs, one warm-up, and no quiet-host gating or layout control. The durable immediate-parent policy strengthening and the full audit record are a separate bounded gate and policy charter to be chartered immediately after this k50 STOP record tier and before any further compiler-changing performance tier. Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

CI variance measurement on head `fb6cbb1e16a226c765eb417dce57e6c6f20577fc`: the first PR CI run `52137590859` measured `check` 977 s (`static_docs` 111 s, `assembler_gate` 119 s, `tier_gate` 690 s) and `platform-arm64` 214 s, above the 960 s ceiling with the heavy steps above the k49 baseline ranges (`static_docs` `111` s against `77-82` s, `assembler_gate` `119` s against `84` s, `tier_gate` `690` s against `492-560` s), while the record-only tier changes no compiler source, seed, benchmark, or gate step and the local full gate is `+9.21` s over k49. One same-head rerun `52140021462` with no repository change measured `check` 679 s (`static_docs` 79 s, `assembler_gate` 71 s, `tier_gate` 487 s) and `platform-arm64` 209 s, inside the k49 ranges `check` 710-772 s, `static_docs` 77-82 s, `assembler_gate` 84 s, `tier_gate` 492-560 s, and `platform-arm64` 195-200 s. The instrument is GitHub Actions job-step timestamps rounded to whole seconds; two same-head runs cannot separate runner-host variance from other shared-runner factors, so both runs remain recorded and the 977 s run is not waived. The `check` 679 s rerun has 281 s margin below the 960 s ceiling and 521 s below the 1200 s timeout. No timing threshold or CI timing assertion is added.

k50_local_full_gate_command=bash current/check-step.sh
k50_local_wall_seconds=349.99
k50_local_user_seconds=593.49
k50_local_sys_seconds=43.18
k50_new_step_wall_seconds=0.95
k50_local_conditions=local 32-core x86_64 Linux host (hakim-linux, kernel Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D), full gate tree with all current checks, same host and session, one run with /usr/bin/time -v
k50_local_instrument_limits=/usr/bin/time -v reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold; the new-step value is a standalone measured run of the parent build, three emits, and three assembler builds with the gate assembler and host cc
k50_expected_increment=record-only tier with one K50a certification step replacing K49a one-to-one, linear manifest growth for 92 new frozen files, and records/docs/policy refresh; local full gate 349.99 s against k49 340.78 s (+9.21 s); no new B-* step; no timing threshold; no CI job or timeout change
k50_ci_pr_check_observed_seconds=679
k50_ci_pr_platform_arm64_observed_seconds=209
k50_ci_conditions=GitHub Actions PR CI run 52140021462 on head fb6cbb1e16a226c765eb417dce57e6c6f20577fc success; unchanged jobs commands runners and timeouts; check 679 s below 960 s and 1200 s; platform-arm64 209 s below 900 s; same-head rerun of run 52137590859 whose check 977 s and tier_gate 690 s were above the 960 s ceiling; both runs recorded and the 977 s run is not waived
k50_ci_pr_check_steps=setup 0s, checkout 5s, classify 0s, static_docs 79s, cache 2s, toolchain 7s, build_assembler 24s, assembler_gate 71s, tier_gate 487s, post 0s, total 679s
k50_ci_pr_platform_arm64_steps=setup 1s, checkout 5s, classify 0s, static_docs 99s, cache 1s, toolchain 5s, build_assembler 23s, assembler_gate 72s, platform_gate 1s, post 0s, total 209s
k50_ci_pr_observed_runs=run 52137590859 head fb6cbb1e16a226c765eb417dce57e6c6f20577fc check 977s platform_arm64 214s tier_gate 690s; run 52140021462 head fb6cbb1e16a226c765eb417dce57e6c6f20577fc check 679s platform_arm64 209s tier_gate 487s; same-head runner variance 1.44x, max 679s below 960s and 521s below 1200s
k50_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

## talma_k51 immediate-parent compiler benchmark policy gate-cost record

k51_local_full_gate_command=bash current/check-step.sh
k51_local_wall_seconds=358.16
k51_local_user_seconds=598.38
k51_local_sys_seconds=47.14
k51_new_step_wall_seconds=0.94
k51_local_conditions=local 32-core x86_64 Linux host (hakim-linux, kernel Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D), full gate tree with all current checks, same host and session, one run with /usr/bin/time -v
k51_local_instrument_limits=/usr/bin/time -v reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold; the new-step value is a standalone measured run of the parent build, three emits, and three assembler builds with the gate assembler and host cc
k51_expected_increment=record-only gate/policy tier with one K51a certification step replacing K50a one-to-one, linear manifest growth for 92 new frozen files, two immediate-parent record files, and records/docs/policy refresh; local full gate 358.16 s against k50 349.99 s (+8.17 s); no new B-* step; no timing threshold; no CI job or timeout change
k51_ci_pr_check_observed_seconds=795
k51_ci_pr_platform_arm64_observed_seconds=224
k51_ci_conditions=GitHub Actions PR CI run 52148044083 on head 6aa048b614d6447b8c484e406605da72cab579a5 success; unchanged jobs commands runners and timeouts; check 795 s below 960 s and 1200 s; platform-arm64 224 s below 900 s
k51_ci_pr_check_steps=setup 1s, checkout 4s, classify 1s, static_docs 99s, cache 2s, toolchain 8s, build_assembler 26s, assembler_gate 83s, tier_gate 567s, post 0s, total 795s
k51_ci_pr_platform_arm64_steps=setup 1s, checkout 7s, classify 0s, static_docs 108s, cache 2s, toolchain 6s, build_assembler 22s, assembler_gate 73s, platform_gate 1s, post 0s, total 224s
k51_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

The `talma_k51` tier is a record-only gate/policy tier: an immediate-parent compiler benchmark policy tier that rotates `talma_k50` into retained `tiers/talma_k50/` (92 files, copy identity 92/92, 92 pinned sha256 rows; 104 retained tiers), keeps 94 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k50/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no live timing run, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k50/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k50/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` in copy-identity mode, adds current-tier certification `K51a`, retires `K50a` with one-to-one replacement `K51a`, and keeps the three-layer gate architecture, all inherited `B-*` steps including `B-COMBINED-LOWERING`, `B-PARSE-LOWERING`, and `B-DIGIT-APPEND-LOWERING`, `current/test/t_w3_combined_lowering.py`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged.

The copy-identity mode records `immediate_parent_tier=talma_k50`, `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, and `current/test/compiler_benchmark_policy.py` verifies the actual byte identity of the 19 compiler sources and `current/frozen.clif` against `tiers/talma_k50/` plus the byte identity of the k14 record. The numeric mode for future compiler-changing tiers requires `current/COMPILER_BENCHMARK_PARENT.md` generated by the unmodified runner `benchmarks/compiler/run.sh --parent-seed tiers/<immediate-parent>/frozen.clif --out current/COMPILER_BENCHMARK_PARENT.md --lib current/lib` and the evidence record in `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` with at least three independent same-session runs, at least 21 alternating interleaved pairs, and a variance/layout note naming seed size delta, compiler `.text` size delta, layout sensitivity, and instrument limits; the policy enforces strict child median below parent, non-free metrics at or below 10%, scaling rows at or below 10%, and rejects a sub-noise or positive result with no waiver. The policy is static with no live timing in CI, no timing threshold, and no CI timing assertion.

The historical audit of k44-k49 and k50 records that committed records k16 through k43 carry only the k14 comparison. Report-only same-session immediate-parent evidence records k44 +0.40% versus k43 with retrospective -0.09% median delta, +1.24% mean pair, and +0.54% median pair (noise-level, unproven); k45 and k48 record-only derived 0 by copy identity; k46 report -1.59% with retrospective -0.64% median and -0.95% mean; k47 report -0.83% with retrospective +0.89% median and +1.55% mean pair (sign flip, within noise, not robust); k49 report -0.07% with retrospective -0.54% median and -0.28% mean; k50 failed strict. Retrospective measurement limits are current host/session, both compilers compiling the child source/lib, 21 alternating pairs, one warm-up, and no quiet-host gating or layout control. This policy tier's own immediate-parent delta is derived 0 by copy identity, and the rule applies to all future compiler-changing tiers. The historical audit is recorded without rewriting historical tiers or claiming a tradeoff.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k52 gate-cost reduction

The `talma_k52` tier is a record-only gate-cost tier that rotates `talma_k51` into retained `tiers/talma_k51/` (94 files, copy identity 94/94, 94 pinned sha256 rows; 105 retained tiers), keeps 94 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k51/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k51/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k51/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds current-tier certification `K52a`, retires `K51a` with one-to-one replacement `K52a`, and keeps the three-layer gate architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active.

The gate-cost reduction adds bounded background gate-cost groups inside `current/check-step.sh`: the existing loader parallel groups `B-LOADER-PAR-1` and `B-LOADER-PAR-2` run in an isolated background pipeline, and the independent policy suite and lowering runners run in the bounded `K52-BG-SECTIONS` group, replayed at their original gate positions with deterministic output ordering, identical assertions, child failure propagation, and isolated scratch and cache paths. the record-only timing instrumentation is env-gated by `TALMA_GATE_TIMING_DIR` and writes timestamps only to scratch, with no default output change; no CI workflow, job, command, runner, or timeout changed. The `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` records use copy-identity mode for `immediate_parent_tier=talma_k51`, with `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, enforced by `current/test/compiler_benchmark_policy.py`; numeric mode is required for future compiler-changing tiers; the policy is static with no live timing in CI, no timing threshold, and no CI timing assertion.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k52 gate-cost reduction gate-cost record

talma_k52_local_full_gate_command=bash current/check-step.sh
talma_k52_local_before_wall_seconds=380.18
talma_k52_local_after_wall_seconds=273.54
talma_k52_local_reduction_percent=28.05
talma_k52_local_before_user_seconds=627.43
talma_k52_local_before_sys_seconds=51.36
talma_k52_local_after_user_seconds=664.76
talma_k52_local_after_sys_seconds=55.41
talma_k52_local_conditions=local 32-core x86_64 Linux host (hakim-linux, kernel Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D), full gate tree with all current checks, same host and session, one baseline run and one after run with /usr/bin/time -v; after user/sys rose from concurrent background work while wall fell by 28.05%
talma_k52_local_instrument_limits=/usr/bin/time -v reports wall, user, and sys seconds at hundredth-second precision; record-only per-step timestamps are env-gated by TALMA_GATE_TIMING_DIR and written only to scratch with default output unchanged; a single host session is an anecdote and is not a pass/fail threshold; the pre-stated 10% threshold is met by the measured 28.05% wall reduction
talma_k52_profile=baseline local step profile: P1 consolidated policy suite 58.51 s, B-LOADER-PAR-1 and B-LOADER-PAR-2 wait 47.11 s, R7c 19.38 s, W5 14.95 s, O5b 13.49 s, B-K11-PROBE 7.92 s, B-WORKLOAD-EQ 5.79 s, D1c 5.55 s, X6d 5.45 s, B-HEAP-ATTR 4.48 s; after local critical-path profile: P1 step 0.00 s with background job 67.27 s, loader group wait 0.00 s with background group walls 23.03 s and 27.30 s, four lowering steps 0.24 s, 0.28 s, 0.35 s, 0.37 s with background jobs 3.31 s, 2.60 s, 2.61 s, 2.59 s, R7c 19.28 s, W5 16.69 s, O5b 14.12 s
talma_k52_mechanisms=bounded background gate-cost groups: B-LOADER-PAR-1 and B-LOADER-PAR-2 loader groups run sequentially in an isolated background pipeline with isolated cache dirs and rc-file failure propagation; K52-BG-SECTIONS runs the policy suite and four independent lowering runners in a bounded five-job background group with deterministic output ordering, identical assertions, child failure propagation, and isolated scratch and cache paths; record-only timing instrumentation is env-gated by TALMA_GATE_TIMING_DIR; the bare K20c wait is scoped to its own six jobs so it cannot reap the background gate jobs
talma_k52_fire_on_fault_arms=B-GATE-MECH background_parallel_replay output equality against serial replay, background_child_failure child failure propagation, background_cache_recovery isolated scratch cache recovery; gate_policy_suite gate_parallel_group_token_k52, gate_parallel_loader_token_k52, gate_timing_instrument_token_k52, check_step_retired_k51a faults; gate_architecture_policy self-test bounded background group token and retired K51a arms
talma_k52_ci_after_run=52159888336 head 22bfdef6fd8ef1d6b98a05b3f4084294730d99e7
talma_k52_ci_after_check_observed_seconds=739
talma_k52_ci_after_platform_arm64_observed_seconds=232
talma_k52_ci_after_check_steps=setup 1s, checkout 5s, classify 0s, static_docs 107s, cache 1s, toolchain 7s, build_assembler 29s, assembler_gate 90s, tier_gate 499s, post 0s, total 739s
talma_k52_ci_after_platform_arm64_steps=setup 1s, checkout 4s, classify 0s, static_docs 118s, cache 1s, toolchain 6s, build_assembler 23s, assembler_gate 77s, platform_gate 1s, post 0s, total 232s
talma_k52_ci_after_conditions=GitHub Actions PR CI run 52159888336 on head 22bfdef6fd8ef1d6b98a05b3f4084294730d99e7 success; unchanged jobs commands runners and timeouts; check 739 s below 960 s ceiling and 1200 s timeout; tier_gate 499 s versus baseline merge 702 s; check 246 s (24.97%) lower than baseline merge 985 s; platform-arm64 232 s below 900 s timeout
talma_k52_ci_baseline=GitHub Actions merge run 52152949918 head 32554f3a583dfdc3601ac460fadb4d40056a73ef check 985 s tier_gate 702 s; PR run 52148044083 head 6aa048b614d6447b8c484e406605da72cab579a5 check 795 s tier_gate 567 s
talma_k52_ci_conditions=unchanged CI workflow, jobs, commands, runner labels, and timeouts; check 960 s ceiling and 1200 s timeout; platform-arm64 900 s timeout; no CI timing assertion
talma_k52_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

| section | before_seconds | after_seconds | note |
| --- | --- | --- | --- |
| P1 consolidated policy suite | 58.51 | 0.00 | gate step 0.00 s with background job 67.27 s hidden in K52-BG-SECTIONS |
| B-LOADER-PAR-1 and B-LOADER-PAR-2 wait | 47.11 | 0.00 | gate wait 0.00 s with background group walls 23.03 s and 27.30 s hidden in isolated pipeline |
| B-BYTE-INDUCTION-FILL | 2.83 | 0.24 | runner background job 3.31 s in K52-BG-SECTIONS; serial validation unchanged |
| B-DIGIT-APPEND-LOWERING | 2.45 | 0.28 | runner background job 2.60 s in K52-BG-SECTIONS; serial validation unchanged |
| B-PARSE-LOWERING | 2.41 | 0.35 | runner background job 2.61 s in K52-BG-SECTIONS; serial validation unchanged |
| B-COMBINED-LOWERING | 2.47 | 0.37 | runner background job 2.59 s in K52-BG-SECTIONS; serial validation unchanged |
| M1 frozen-history manifest audit | 2.85 | 2.60 | 105 retained tiers, same audit and self-test arms |
| K52a current-tier certification | 0.00 | 1.03 | replaces K51a 1.01 s; eight fault arms including retired K51a |
| B-GATE-MECH mechanism self-test | 0.35 | 0.78 | added bounded background replay, child failure, and cache recovery arms |
| R7c deep-stack matrix | 19.38 | 19.28 | background contention noise within run-to-run spread |
| W5 format equality and interposer | 14.95 | 16.69 | background contention; assertions unchanged |
| O5b assembler target selection | 13.49 | 14.12 | background contention; assertions unchanged |
| B-K11-PROBE | 7.92 | 8.18 | background contention; assertions unchanged |
| B-WORKLOAD-EQ | 5.79 | 5.95 | background contention; assertions unchanged |

CI evidence from run `52159888336` on head `22bfdef6fd8ef1d6b98a05b3f4084294730d99e7` recorded `check` `739` s (`tier_gate` `499` s) against baseline merge run `52152949918` head `32554f3a583dfdc3601ac460fadb4d40056a73ef` `check` `985` s (`tier_gate` `702` s): `check` is `246` s (`24.97%`) lower and stays `221` s below the `960` s ceiling with CI jobs, commands, runners, and timeouts unchanged.

The measured local full-gate wall moved from `380.18` s to `273.54` s (`28.05%` lower) on the same host and session; sequential assertion counts and gate output are unchanged except the added K52a/B-GATE-MECH lines, manifest counts, and policy-suite fault count `185` to `203`. The pre-stated `10%` threshold is met; the falsifier would have been a local wall reduction below `10%` or within noise, any dropped/weakened/skipped/reordered assertion or pin, or changed CI jobs/commands/runners/timeouts.

## talma_k53 layout-sensitivity policy tier

The `talma_k53` tier is a record-only layout-policy tier that rotates `talma_k52` into retained `tiers/talma_k52/` (94 files, copy identity 94/94, 94 pinned sha256 rows; 106 retained tiers), keeps 95 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k52/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k52/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k52/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds current-tier certification `K53a`, retires `K52a` with one-to-one replacement `K53a`, and keeps the three-layer gate architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active.

The `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` records use copy-identity mode for `immediate_parent_tier=talma_k52`, with `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, enforced by `current/test/compiler_benchmark_policy.py`; numeric mode is required for future compiler-changing tiers with the same strict child-below-parent rule.

The tier adds the layout-sensitivity policy in `docs/PERFORMANCE_DISCIPLINE.md` and the static checker `current/test/layout_policy.py` (emitting `LAYOUT POLICY OK`), selected the layout padding-function insertion mechanism, and records the measured Phase 1 layout evidence. The numeric immediate-parent evidence requires `layout_method=`, `layout_address_shift_bytes=`, `layout_variants=`, `layout_output_equality=`, `layout_instructions_note=`, `layout_wall_spread_percent=`, `layout_cycles_spread_percent=`, `layout_seed_delta_bytes=`, `layout_text_delta_bytes=`, and `layout_instrument_limits=`. The strict child-below-parent rule, the 10% non-free margin, the 10% scaling margin, and the k14 record checks remain unchanged. The layout measurement is report-only evidence outside CI with no live timing in CI, no timing threshold, and no CI timing assertion.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/layout_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k53 layout-sensitivity policy gate-cost record

talma_k53_local_full_gate_command=bash current/check-step.sh
talma_k53_local_before_wall_seconds=282.61
talma_k53_local_after_wall_seconds=279.39
talma_k53_local_reduction_percent=1.14
talma_k53_local_before_user_seconds=695.71
talma_k53_local_before_sys_seconds=58.79
talma_k53_local_after_user_seconds=655.78
talma_k53_local_after_sys_seconds=55.35
talma_k53_local_conditions=local 32-core x86_64 Linux host (hakim-linux, kernel Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D), full gate tree with all current checks, same host and session, one baseline run and one after run with /usr/bin/time -v, manifest condition 105-tier to 106-tier count and 4957 to 5051 file rows
talma_k53_local_instrument_limits=/usr/bin/time -v reports wall, user, and sys seconds at hundredth-second precision; record-only per-step timestamps are env-gated by TALMA_GATE_TIMING_DIR and written only to scratch with default output unchanged; a single host session is an anecdote and is not a pass/fail threshold; no timing threshold and no CI timing assertion are added
talma_k53_profile=baseline local step profile is recorded in GATE_COST k52; k53 changes records, policy checkers, one new layout_policy.py positive check, and the retained manifest 105 to 106 tiers with 4,957 to 5,051 file rows, keeping the bounded background gate-cost groups unchanged
talma_k53_mechanisms=record-only layout-policy tier with K53a current-tier certification replacing K52a one-to-one, retained tiers/talma_k52 copy identity 94/94, 106 retained tiers, 95 current files including current/test/layout_policy.py, manifest condition 105-tier to 106-tier count, and unchanged 19 compiler sources and seed; no new B-* step; no CI job, command, runner, or timeout change
talma_k53_fire_on_fault_arms=layout_policy self-test ten arms; K53a eight fault arms including retired K52a rejection; layout_policy positive and fault arms in gate_policy_suite; compiler_benchmark_policy numeric layout field positive and fault arms; gate_architecture_policy K53 arms
talma_k53_ci_baseline=GitHub Actions merge run 52152949918 head 32554f3a583dfdc3601ac460fadb4d40056a73ef check 985 s tier_gate 702 s; PR run 52159888336 head 22bfdef6fd8ef1d6b98a05b3f4084294730d99e7 check 739 s tier_gate 499 s; merge run 52165457265 head 3a96fd5789f1c2b7019abdf7c7742cf08c183f93 check 861 s static_docs 127 s build_assembler 33 s assembler_gate 102 s tier_gate 581 s
talma_k53_ci_after_run=52171180128 head 59b4e71776683c07a4b355cee5ffb6214ebdfa0a
talma_k53_ci_after_check_observed_seconds=876
talma_k53_ci_after_platform_arm64_observed_seconds=229
talma_k53_ci_after_check_steps=setup 1s, checkout 5s, classify 1s, static_docs 138s, cache 1s, toolchain 8s, build_assembler 33s, assembler_gate 102s, tier_gate 585s, post 0s, total 876s
talma_k53_ci_after_platform_arm64_steps=setup 1s, checkout 5s, classify 0s, static_docs 122s, cache 1s, toolchain 6s, build_assembler 22s, assembler_gate 69s, platform_gate 0s, post 1s, total 229s
talma_k53_ci_after_conditions=GitHub Actions PR CI run 52171180128 on head 59b4e71776683c07a4b355cee5ffb6214ebdfa0a success; unchanged jobs commands runners and timeouts; check 876 s below 960 s ceiling and 1200 s timeout with 84 s margin, +15 s over k52 merge run 52165457265 check 861 s; tier_gate 585 s versus k52 merge baseline 581 s; platform-arm64 229 s below 900 s timeout; no CI timing assertion
talma_k53_ci_conditions=unchanged CI workflow, jobs, commands, runner labels, and timeouts; check 960 s ceiling and 1200 s timeout; platform-arm64 900 s timeout; no CI timing assertion
talma_k53_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

## talma_k54 record-only STOP tier

The `talma_k54` tier is a record-only STOP tier: the stopped L3 vectorized-fill tier is not accepted and no talma_k54 performance tier landed. It rotates `talma_k53` into retained `tiers/talma_k53/` (95 files, copy identity 95/95, 95 pinned sha256 rows; 107 retained tiers), keeps 95 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k53/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k53/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k53/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds current-tier certification `K54a`, retires `K53a` with one-to-one replacement `K54a`, and keeps the three-layer gate architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active. The parked PR #59 (`talma_k54-l3-vector-fill`, head `9f59449c600264a6955093aa78fac698fe623d86`) remains parked draft, unmerged, and is not used; no code from PR #59 is merged, cherry-picked, rebased, or copied.

The `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` records use copy-identity mode for `immediate_parent_tier=talma_k53`, with `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, enforced by `current/test/compiler_benchmark_policy.py`; numeric mode is required for future compiler-changing tiers with the same strict child-below-parent rule and layout-field validation. The strict child-below-parent rule, the 10% non-free margin, the 10% scaling margin, the k14 record checks, and the layout-sensitivity policy in `docs/PERFORMANCE_DISCIPLINE.md` and `current/test/layout_policy.py` remain unchanged, with no live timing in CI. The tier records eight fire-on-fault arms including retired `K53a` rejection labelled `retired_k53a`.

The stopped `talma_k54` L3 vectorized-fill performance candidate was parked as PR #59; the L3 vectorized-fill performance candidate is not accepted under the active immediate-parent and layout-sensitivity policies. The Phase 1 candidate table is:

| candidate | shape | literal_search CLIF / fillGo / .text | compiler .text / seed | fill-only median | matched literal_search 256M N=9 median | parity and probes | targets | Valgrind | outcome |
|---|---|---:|---:|---:|---:|---|---|---|---|---|
| 1 | 16-byte single vector store + scalar tail | 24,794 -> 25,317 (+523) / 706 -> 1,229 (+523) / 4,775 -> 4,871 (+96) | compiler `.text` and new seed not recorded; scratch binary only; seed delta not recorded | 0.057190 -> 0.013753 s (-75.95%) | 0.139529 -> 0.132082 s (-5.34%; ratio 0.9465x); interleaved -6.46% | matched 256M output byte-equal to parent (`cmp` exit 0); full edge/canary/fallback suite not run after payoff rejection | x86_64 scratch assembly recorded; no arm64 claim | not run | rejected: below 10% payoff, layout-sensitive |
| 2 | 32-byte loop, two `store.i8x16` stores, two `vconst.i8x16`, `splat.i8x16` low-byte broadcast, wrapping `iadd.i8x16`, signed `(n-i) >= 32` guard, exact scalar tail | 24,794 -> 25,451 (+657) / 706 -> 1,363 (+657) / 4,775 -> 4,903 (+128) | 325,102 -> 331,038 (+5,936) / seed 1,535,983 -> 1,560,078 (+24,095) | 0.056455 -> 0.011312 s (-79.96%) | 0.140605 -> 0.099504 s (-29.23%; ratio 0.7077x); T/C-O2 1.06x; T/Rust 0.48x | byte-equal output at 16,000,000, 64,000,000 and 256,000,000 bytes; 13 edge cases with canary, unaligned, nonzero index, negative and constant probes passed; fallback `fillOther`/`fullGo` unchanged | x86_64 native and explicit targets accepted; aarch64 assembled in Phase 1 with a scratch arm64-enabled assembler; in-repo x86_64 host contract rejects aarch64 execution with named `host-match-rejected`; no aarch64 execution or performance claim | local five arms `self`/`fixed`/`stdin`/`k9`/`k11` 0 errors from 0 contexts with `--leak-check=no` and `leak_cleanliness=not_asserted`; CI hosts have no Valgrind and exercised named skips | selected and landed on PR branch; acceptance criterion not met under layout rule |

Candidate 2 limitation to record: the fill-only reduction proves the lowering changes executed work, but the charter acceptance criterion applies to the `literal_search` total-wall payoff. The raw -29.23% payoff and the controlled -24.00% comparison do not satisfy the pre-stated layout rule.

Complete observed same-session self-compile trials, all observed same-host N=9 baseline/child self-compile medians from the scratch session, including trials 3 and 6 as positive/failed rows:

| trial | artifact | parent median s | child median s | delta s | relative | row status |
|---:|---|---:|---:|---:|---:|---|
| 1 | initial `COMPILER_BENCHMARK_PARENT.md` | 0.238658 | 0.227361 | -0.011297 | -4.73% | observed, not in passing rows |
| 2 | `cb_run1.md` | 0.205627 | 0.204470 | -0.001157 | -0.56% | observed, not in passing rows |
| 3 | `cb_run2.md` (positive, disclosed) | 0.205012 | 0.206247 | +0.001235 | +0.60% | positive/failed row |
| 4 | `cb_run3.md` | 0.205863 | 0.205815 | -0.000048 | -0.02% | observed, not in passing rows |
| 5 | `cb_new1.md` | 0.206241 | 0.206187 | -0.000054 | -0.03% | observed, not in passing rows |
| 6 | `cb_new2.md` (positive, disclosed) | 0.206502 | 0.209211 | +0.002709 | +1.31% | positive/failed row |
| 7 | `cb_new3.md` | 0.206610 | 0.204416 | -0.002194 | -1.06% | observed, not in passing rows |
| 8 | `cb_new4.md` (recorded row 1) | 0.208520 | 0.207181 | -0.001339 | -0.64% | recorded passing row |
| 9 | `cb_new5.md` (recorded row 2) | 0.206927 | 0.205303 | -0.001624 | -0.78% | recorded passing row |
| 10 | `cb_new6.md` (recorded row 3) | 0.215041 | 0.206500 | -0.008541 | -3.97% | recorded passing row |

The parked PR #59 evidence record retained only trials 8, 9, and 10 as its three passing rows and disclosed trials 3 and 6 as positive noise. The recorded `all_runs_reported=yes` and `sub_noise_or_positive_is_stop=yes` fields were false as written because trials 3 and 6 were excluded from the passing-row set. The passing self-compile improvements range only -0.64% to -3.97%, are sign-inconsistent, and are within measured compiler layout spreads (parent 13.62%, child 18.39% wall); positive same-session trials are present. Under the k53 layout policy this is STOP/sub-noise.

Interleaved pair result recorded in the parked evidence: `pairs=61`, `alternating_order=parent-child`, `parent_median_s=0.223469`, `child_median_s=0.221631`, `parent_mean_s=0.224192`, `child_mean_s=0.222222`, `parent_variance_s2=1.452e-4`, `child_variance_s2=1.393e-4`, `parent_interval_s=0.020000`, `child_interval_s=0.020000`, `median_pair_delta_s=-0.001990`, `child_wins=39/61`, `negative_median_pair_delta=yes`.

Full layout evidence tables. Padding method: padding-function insertion. `instructions:u` is a single perf user-only event; cycles are perf `cycles:u`.

Compiler padding variants (18 run medians: three N=9 runs per padding level):

| pad bytes | parent .text | parent median s | parent instructions:u | parent cycles:u | child .text | child median s | child instructions:u | child cycles:u |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 325,102 | 0.219007 | 3,495,197,105 | 1,036,353,099 | 331,038 | 0.205812 | 3,495,197,100 | 974,544,165 |
| 2 | 325,118 | 0.211557 | 3,495,197,093 | 983,216,529 | 331,054 | 0.202042 | 3,495,197,091 | 970,797,926 |
| 8 | 325,142 | 0.216547 | 3,495,197,107 | 1,001,894,579 | 331,078 | 0.223380 | 3,495,197,128 | 1,091,998,724 |
| 16 | 325,174 | 0.217947 | 3,495,197,117 | 1,094,289,507 | 331,110 | 0.220316 | 3,495,197,124 | 1,169,169,652 |
| 32 | 325,286 | 0.234066 | 3,495,197,134 | 1,117,006,084 | 331,222 | 0.222696 | 3,495,197,115 | 1,057,445,982 |
| 64 | 325,510 | 0.220160 | 3,495,197,099 | 999,556,093 | 331,446 | 0.219562 | 3,495,197,100 | 1,026,140,687 |

Workload `literal_search` padding variants and symbol addresses (`fillGo / matchAt / scanGo / main`):

| pad bytes | parent .text | parent addresses | parent median s | parent cycles:u | child .text | child addresses | child median s | child cycles:u |
|---:|---:|---|---:|---:|---:|---|---:|---:|
| 0 | 4,775 | 0x1400 / 0x1476 / 0x1507 / 0x1ab2 | 0.141880 | 700,216,066 | 4,903 | 0x1400 / 0x14f2 / 0x1583 / 0x1b32 | 0.099877 | 490,528,096 |
| 1 | 4,791 | 0x1410 / 0x1486 / 0x1517 / 0x1ac2 | 0.166349 | 847,768,752 | 4,919 | 0x1410 / 0x1502 / 0x1593 / 0x1b42 | 0.123151 | 623,576,970 |
| 4 | 4,807 | 0x141f / 0x1495 / 0x1526 / 0x1ad2 | 0.170755 | 893,660,135 | 4,935 | 0x1420 / 0x1512 / 0x15a3 / 0x1b52 | 0.130352 | 655,821,108 |
| 8 | 4,831 | 0x1433 / 0x14a9 / 0x153a / 0x1aea | 0.165735 | 847,086,598 | 4,967 | 0x1440 / 0x1532 / 0x15c3 / 0x1b72 | 0.097738 | 473,803,568 |
| 16 | 4,871 | 0x145b / 0x14d1 / 0x1562 / 0x1b12 | 0.171511 | 894,717,237 | 4,999 | 0x1460 / 0x1552 / 0x15e3 / 0x1b92 | 0.130234 | 652,951,128 |
| 64 | 5,111 | 0x154b / 0x15c1 / 0x1652 / 0x1c02 | 0.161840 | 849,914,394 | 5,239 | 0x1550 / 0x1642 / 0x16d3 / 0x1c82 | 0.119578 | 593,268,024 |

Spreads recomputed across all 18 run medians (not the six displayed level medians): compiler parent 13.62% wall and 13.61% cycles, compiler child 18.39% wall and 20.43% cycles; workload parent 23.53% wall and 27.78% cycles, workload child 33.72% wall and 38.42% cycles; compiler instructions range parent 3,495,197,093 to 3,495,197,134, child 3,495,197,091 to 3,495,197,128; workload instructions range parent 4,613,198,295 to 4,613,198,366, child 3,181,198,214 to 3,181,198,273. The parked PR #59 evidence reports a 13.52% parent compiler wall spread; the discrepancy is recorded here and the recomputed 13.62% is used in the durable record with the all-18-medians basis stated.

Controlled slow-`scanGo` comparison: parent padding 16 (`fillGo=0x145b`, `matchAt=0x14d1`, `scanGo=0x1562`, `main=0x1b12`, N=16 median 0.171511 s) versus child padding 4 (`fillGo=0x1420`, `matchAt=0x1512`, `scanGo=0x15a3`, `main=0x1b52`, N=4 median 0.130352 s), ratio 0.130352 / 0.171511 = 0.7599 (-24.00%).

Why the layout criterion is not met: child workload layout spread 33.72% exceeds both the -29.23% raw payoff and the -24.00% controlled comparison; the control used a deliberately slow parent padding variant at a different `scanGo` address (`0x1562` vs `0x15a3`, 65 bytes apart) with `fillGo`, `matchAt`, and `main` also shifted, so it is neither a matched-address nor a bracketed-address comparison; the study's stated falsifier "keep `scanGo` address fixed and remeasure" was not performed. Fill-only -79.96% supports that the lowering reduces executed fill work but does not establish the `literal_search` total-wall payoff under the pre-stated k53 layout rule.

Future L3 protocol requirements: any future L3 attempt needs a separate pre-registered bounded protocol from a clean baseline, not a retroactive rerun or selection of this session:

1. Fixed same-session run count and a pre-stated schedule before any trial is executed.
2. Every same-session trial counted and reported in the primary table, including failures and positive deltas; no exclusion of "exploratory" trials.
3. Pre-stated STOP on any positive or equal child self-compile trial, with no run-until-three-passes behavior.
4. A matched or bracketed layout control that holds or brackets `scanGo`, `matchAt`, `fillGo`, and `main` addresses, and whose result passes the k53 layout rule rather than using an unmatched slow-layout comparison.
5. Separate evaluation of executed-work reduction versus total-wall payoff so fill-only evidence is not substituted for the total-wall acceptance criterion.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `T-C4` dropped; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/layout_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k54 record-only STOP tier gate-cost record

talma_k54_local_full_gate_command=bash current/check-step.sh
talma_k54_local_before_wall_seconds=261.44
talma_k54_local_after_wall_seconds=256.39
talma_k54_local_reduction_percent=1.93
talma_k54_local_before_user_seconds=640.16
talma_k54_local_before_sys_seconds=48.66
talma_k54_local_after_user_seconds=636.57
talma_k54_local_after_sys_seconds=46.18
talma_k54_local_conditions=local 32-core x86_64 Linux host, full gate tree with all current checks, same host and session, one baseline run and one after run with /usr/bin/time -v; manifest condition 106-tier to 107-tier count and 5,051 to 5,146 file rows
talma_k54_local_instrument_limits=/usr/bin/time -v reports wall, user, and sys seconds at hundredth-second precision; local timing is not a pass/fail threshold; a single host session is an anecdote; no timing threshold and no CI timing assertion are added
talma_k54_profile=baseline local full gate 261.44 s wall (640.16 s user, 48.66 s sys) and after local full gate 256.39 s wall (636.57 s user, 46.18 s sys), a 1.93% wall reduction within run-to-run spread; a later full local validation run after the manifest refresh was 260.71 s wall (644.05 s user, 48.67 s sys) and green; bounded background gate-cost groups and step assertions unchanged
talma_k54_mechanisms=record-only STOP tier with K54a current-tier certification replacing K53a one-to-one, retained tiers/talma_k53 copy identity 95/95, 107 retained tiers, 95 current files including current/test/layout_policy.py, 107-tier seed chain with unchanged 19 compiler sources and seed, parked draft PR #59 not merged or used, complete Phase 1 candidate table, complete 10-trial same-session self-compile table, 61-pair interleaved evidence, compiler and workload padding evidence, recomputed spreads and controlled comparison, layout-criterion failure record, and future L3 protocol requirements; no new B-* step; no CI job, command, runner, or timeout change
talma_k54_fire_on_fault_arms=K54a eight fault arms including retired_k53a rejection; current_tier_policy K54 token and retired K53a self-test faults; gate_architecture_policy K54 layer/ledger/prose/step arms; gate_cost_policy k54 missing-token self-test fault; historical_evidence_policy k54 record/missing-token fault; compiler_benchmark_policy k54 token fault; gate_policy_suite k54 arm set
talma_k54_ci_baseline=GitHub Actions merge run 52176245143 head c68cfec68120e0d116b6f5fba979c66bebab5c44 check 786 s platform-arm64 224 s; ledger run 52176253440 head c5f915c81126188a84303373c5c797fa6c8ef648 docs-only fast path
talma_k54_ci_after_run=52199894026 head 89dd843a925bfefb6b1bf3e69863bf1d401a52cd
talma_k54_ci_after_check_observed_seconds=727
talma_k54_ci_after_platform_arm64_observed_seconds=251
talma_k54_ci_after_check_steps=setup 1s, checkout 6s, classify 0s, static_docs 127s, cache 1s, toolchain 8s, build_assembler 27s, assembler_gate 84s, tier_gate 470s, post 0s, total 727s
talma_k54_ci_after_platform_arm64_steps=setup 2s, checkout 5s, classify 0s, static_docs 139s, cache 2s, toolchain 6s, build_assembler 22s, assembler_gate 71s, platform_gate 1s, post 1s, total 251s
talma_k54_ci_after_conditions=GitHub Actions PR CI run 52199894026 on head 89dd843a925bfefb6b1bf3e69863bf1d401a52cd success; unchanged jobs commands runners and timeouts; check 727 s below 960 s ceiling and 1200 s timeout with 233 s margin; tier_gate 470 s; platform-arm64 251 s below 900 s timeout; no CI timing assertion
talma_k54_ci_conditions=unchanged CI workflow, jobs, commands, runner labels, and timeouts; check 960 s ceiling and 1200 s timeout; platform-arm64 900 s timeout; no CI timing assertion
talma_k54_no_timing_threshold=no timing threshold; no CI timing assertion; unchanged jobs, commands, runners, and timeouts

The `talma_k54` gate-cost record describes a record-only STOP tier with a 107-tier manifest condition, no new B-* step, and unchanged CI jobs, commands, runners, and timeouts.
