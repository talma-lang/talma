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
