# talma_x7 proposal: compiler self-modularization closure record tier

As-built proposal for the `talma_x7` row of `talma_compiler/ARC-PROPOSAL.md`
§4.1-§4.6, §4.8, and §4.9, with the parent seed set by the tier ladder
(`talma_x6/frozen.clif`). The baseline is `main` at
`98569f3888b0643a238e04b4e40e918334a3f2bb`, clean tree, with `talma_x6` as
the parent tier. Tier evidence is recorded in
`talma_x7/FREEZE_READINESS.md`; the arc closure record is
`talma_compiler/ARC-CLOSURE.md`.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Scope and baseline

`(measured)` At the baseline commit the parent source tree `talma_x6` holds
nineteen source files (root `src/compiler.talma`, 96 lines, 5164 bytes, sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`; eighteen
modules under `lib/cmp/`) and `frozen.clif` 1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`. The
parent gate `talma_x6/check-step.sh` is 21968 lines, 1378467 bytes, sha256
`a43dc9d673e3814ab3105b8a52708bc8969273bf09066a6f3147d5d91fb45923`. The
single-file parent source remains `talma_l1/src/compiler.talma`, sha256
`4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`, 1244
forms.

`(measured)` Scope as built: `talma_x7/` contains 28 files: the modular root
`src/compiler.talma`, eighteen modules under `lib/cmp/`, `frozen.clif`,
`PROPOSAL.md`, `FREEZE_READINESS.md`, `X7_HASHES`, `check-step.sh`,
`test/x7_check.py`, `test/ci_policy.py`, `test/module_manifest.tsv`, and
`test/expected_module_forms.tsv`. `talma_compiler/ARC-CLOSURE.md` is the
closure record. No `.talma` fixture is committed under `talma_x7/test/`.
`talma_x6/`, earlier tiers, `talma_compiler/ARC-PROPOSAL.md`,
`talma_compiler/ARC-AMENDMENT.md`, `STATE.md`, `talma_prereqs/`, old roots,
`assembler/`, `talma_build.sh`, and `talma_x8/` are unchanged. The edited
paths are `.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`,
`archive/README.md`, `docs/PERFORMANCE_DISCIPLINE.md`,
`docs/BACKEND_ASSEMBLER_NOTE.md`, and `docs/TOOL_LANGUAGE_PLAN.md`.

## Copy identity and partition

`(measured)` All nineteen x6 source files and `frozen.clif` are copied
byte-identically into `talma_x7/`; `cmp -s` exits 0 for every one of the 20
pairs, and every sha256 equals its `talma_x6` counterpart. No source form,
extern, header, module-form, rank, dependency, export, or seed byte changes;
the seed delta from `talma_x6/frozen.clif` is 0. `talma_x7/frozen.clif` equals
`talma_x6/frozen.clif` and `talma_x5/frozen.clif` (1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`).

`(derived)` The 19-file partition holds 1234 non-extern parent forms verbatim
once and 10 parent externs as 19 byte-identical copies; the manifest has 19
rows (18 `cmp/*` rows with tier `talma_x7` and root tier `root`), ranks
`0:2,1:2,2:5,3:5,4:4,root:5`; `expected_module_forms.tsv` is a byte-identical
copy of the x6 file (1344 lines = 1 header + 99 `module_form` + 10 `extern` +
1234 `form`, sha256
`92e61129cdf105c5300f859686dc5a938324dff93117607fd3d2a795250da8b8`).
Falsifier: any copy byte or hash differs, a partition form/rank/dep/export
changes, or the manifest tier differs.

## Closure record and validator

`(measured)` `talma_compiler/ARC-CLOSURE.md` has the nine required sections:
status and scope; delivered tiers and ladder amendment; module boundary DAG,
partition, reassignments, exports, and externs; discriminating self-host fixed
point; seed chain and old-tier reproductions; inherited gate preservation,
gate adaptations, and CI timeout; findings and risks disposition; closure
criteria and evidence; and plan pointer and non-claims.

`(measured)` `python3 talma_x7/test/x7_check.py --root .` reports
`X7 COPY IDENTITY OK: 19 source files + frozen.clif byte-identical to
talma_x6 (20/20)`, `X7 CHECK OK` over the 18 cmp modules plus root, ranks, 0
cycles, parent forms=1244 verbatim=1234 externs=10, module forms=99, exports
exact, no std imports, and `X7 CLOSURE CHECK OK` over the closure record. The
validator rejects the inherited tree/manifest faults, x7 copy faults, and
closure-record faults with `X7 CHECK FAIL`; closure-only mode supports
scratch-record mutations.

`(derived)` The X7 gate arms are X7a (file list, closure presence, copy
identity 20/20, seed size/hash/delta 0, fixed point, self-reproduction,
symbols, 18/18 old-tier reproductions, source/module/seed mutations,
module-form faults, `X7_HASHES rows=30`), X7b (parent x6 seed file-root
compile and link, x7 loader positives, stdin identity and rejection,
unfaulted self-emit), X7c (tree/manifest/copy validator faults, 31 arms), X7d
(closure positive and 32 fire-on-fault closure mutations), X7e
(before-failing x6 arms), and X7f (docs, CI policy, old-root hashes, frozen
records, gate facts, closure and forbidden-token checks, header/step
assertions with x6-header negative). Falsifier for the validator and gate:
any mutation matches nothing; a fault passes; the positive control fails; an
inherited assertion is weakened; or the x6 before-failing arm passes.

## CI timeout decision and non-claims

`(derived)` The `.github/workflows/ci.yml` `check` `timeout-minutes` stays
`from 15 to 20` and `platform-arm64` stays at 15, with the measured spread
`9m20s`-`14m20s`, x6 `9m20s`, `9m52s`, `13m24s`, post-merge `12m44s`,
`13m31s`, and `platform-arm64` `1m44s`-`2m49s` recorded in the closure record
and freeze record. The `14m00s` warning reference stays a warning/reporting
threshold, not a reason to weaken assertions. The gate is correctness-only
with no wall-clock timing assertion. Falsifier: `check` exceeds 20 minutes,
an assertion is dropped, skipped, or weakened to fit, or a timeout-minutes
value changes beyond 20 for `check` or 15 for `platform-arm64`.

`talma_x7` makes no compiler source or seed change, no loader semantics
change, no performance claim, and no runtime benchmark row. The gate is
correctness-only with no timing assertion. `talma_compiler/ARC-PROPOSAL.md`
and `talma_compiler/ARC-AMENDMENT.md` stay unchanged; `STATE.md` is
merge-maintained and not edited; no new `.talma` module is added under
`talma_prereqs/lib/`; `talma_x8/` is not created.
