# talma_d1 proposal: phase-1 item-4 surface decision tier

As-built proposal for the phase-1 item-4 surface decision in
`docs/TOOL_LANGUAGE_PLAN.md` (item 4 at lines 108–110; open item `Surface
choice` at lines 402–403). The decision record is
`talma_surface/SURFACE-DECISION.md`. The parent tier is `talma_x7`, with parent
seed `talma_x7/frozen.clif`; the baseline is `main` at
`6c2e8ce54efb02b7804507d31ea247e57336beb9`, clean tree, with `talma_x7` as
the parent tier. Tier evidence is recorded in `talma_d1/FREEZE_READINESS.md`.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Scope and baseline

`(measured)` At the baseline commit the parent source tree `talma_x7` holds
nineteen source files (root `src/compiler.talma`, 96 lines, 5164 bytes, sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`; eighteen
modules under `lib/cmp/`) and `frozen.clif` 1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`. The parent
gate `talma_x7/check-step.sh` is 22850 lines, 1443773 bytes, sha256
`bd42e4252ec8237459bae869398b68b33d7e61fcc9eb1406d70d7eb029cdee97`. The
approved arc proposal `talma_compiler/ARC-PROPOSAL.md` (sha256
`b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8`), the
ladder amendment `talma_compiler/ARC-AMENDMENT.md` (sha256
`e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16`), and the
closure record `talma_compiler/ARC-CLOSURE.md` (sha256
`9d5b4475d956219fdaf7bceba1b1d17bc79683366066a37436d42594353fe015`) stay
read-only.

`(measured)` Scope as built: `talma_d1/` contains 32 files: `PROPOSAL.md`,
`FREEZE_READINESS.md`, `check-step.sh`, `D1_HASHES`, `frozen.clif`,
`src/compiler.talma`, eighteen modules under `lib/cmp/`, `test/d1_check.py`,
`test/ci_policy.py`, `test/module_manifest.tsv`,
`test/expected_module_forms.tsv`, and four shape fixtures under
`test/shapes/` (`bdu_shape.talma`, `bjq_shape.talma`, `bfd_shape.talma`,
`bgrep_shape.talma`). `talma_surface/SURFACE-DECISION.md` is the decision
record. No compiler source, parser, lexer, loader, runtime, assembler, or
build-driver behavior changes. `talma_x1`–`talma_x7`, `talma_l1`,
`talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`,
`talma_compiler/ARC-CLOSURE.md`, `talma_prereqs/`, `STATE.md`, old roots,
`docs/history/`, and archived contents are unchanged. The edited paths are
`.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`, `archive/README.md`,
`docs/PERFORMANCE_DISCIPLINE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, and
`docs/TOOL_LANGUAGE_PLAN.md`.

## Copy identity and partition

`(measured)` All nineteen x7 source files and `frozen.clif` are copied
byte-identically into `talma_d1/`; `cmp -s` exits 0 for all 20 pairs and every
sha256 equals its `talma_x7` counterpart. No source form, extern, header,
module-form, rank, dependency, export, or seed byte changes; the seed delta
from `talma_x7/frozen.clif` is 0. `talma_d1/frozen.clif` equals
`talma_x7/frozen.clif`, `talma_x6/frozen.clif`, and `talma_x5/frozen.clif`
(1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`).

`(derived)` The 19-file partition holds 1234 parent non-extern forms verbatim
once and 10 parent externs as 19 byte-identical copies; the manifest has 19
rows (18 `cmp/*` rows with tier `talma_d1` and root tier `root`), ranks
`0:2,1:2,2:5,3:5,4:4,root:5`; `expected_module_forms.tsv` is a byte-identical
copy of the x7 file (1344 lines = 1 header + 99 `module_form` + 10 `extern` +
1234 `form`, sha256
`92e61129cdf105c5300f859686dc5a938324dff93117607fd3d2a795250da8b8`).
Falsifier: any copy byte or hash differs, a partition form/rank/dep/export
changes, or the manifest tier differs.

## Decision record and validator

`(measured)` `talma_surface/SURFACE-DECISION.md` has the seven required
sections: status, authority, and scope; options considered and decision;
first-tool code shapes; tradeoff evaluation; implementation path for item 5,
item 6, and phase 2; falsifiers and revisit triggers; and plan pointer and
non-claims. Its explicit decision is `**Decision:** keep s-expressions for the
first tools`. It records the four representative shape fixtures, their exact
outputs and measured line/byte/form/paren/token counts, the illustrative
non-compiling brace sketches, the seven tradeoff dimensions with falsifiers,
the baseline migration counts, the no-parser-work implementation path, and
the revisit triggers.

`(measured)` `python3 talma_d1/test/d1_check.py --root .` reports
`D1 COPY IDENTITY OK: 19 source files + frozen.clif byte-identical to
talma_x7 (20/20)`, `D1 DECISION CHECK OK`, and `D1 CHECK OK` over the 18 cmp
modules plus root, ranks, 0 cycles, parent forms=1244 verbatim=1234 externs=10,
module forms=99, exports exact, no std imports. The validator rejects the
inherited tree/manifest/copy faults, d1 copy/tier/seed faults, and decision
faults with `D1 CHECK FAIL`; decision-only mode supports scratch-record
mutations.

`(derived)` The D1 gate arms are D1a (file list, decision presence, copy
identity 20/20, seed size/hash/delta 0, fixed point, self-reproduction,
symbols, 19/19 old-tier reproductions, source/module/seed mutations,
module-form faults, `D1_HASHES rows=35`), D1b (parent x7 seed file-root
compile and link, d1 loader positives, stdin identity and rejection, four
shape fixture compile/assemble/link/run exact outputs, decision measurements),
D1c (tree/manifest/copy validator faults, 34 arms), D1d (decision positive and
45 fire-on-fault decision mutations), D1e (before-failing x7 arms), and D1f
(docs, CI policy, old-root hashes, frozen records, gate facts, decision
non-claims, forbidden-token checks, D1_HASHES/FREEZE pin checks,
header/step assertions with x7-header negative). Falsifier for the validator
and gate: any mutation matches nothing; a fault passes; the positive control
fails; an inherited assertion is weakened; or the x7 before-failing arm
passes.

## CI timeout decision and non-claims

`(derived)` The `.github/workflows/ci.yml` `check` `timeout-minutes` stays
`from 15 to 20` and `platform-arm64` stays at 15, with the measured spread
`9m20s`-`14m20s`, x6/x7 runs `9m20s`-`13m31s`, and `platform-arm64`
`1m44s`-`2m49s` recorded in the freeze record. The `14m00s` warning reference
stays a warning/reporting threshold, not a reason to weaken assertions. The
gate is correctness-only with no wall-clock timing assertion. Falsifier:
`check` exceeds 20 minutes, an assertion is dropped, skipped, or weakened to
fit, or a timeout-minutes value changes beyond 20 for `check` or 15 for
`platform-arm64`.

`talma_d1` makes no compiler source, seed, parser, lexer, loader, runtime,
assembler, or build-driver change, no item 5 library, no JSON parser or
serializer, no float type or operation, no regex or glob library, no item 6
performance primitive, no phase-2 tool implementation, no P2/GADTs/
typeclasses/effect rows/refinement types, no new `.talma` module under
`talma_prereqs/lib/`, and no performance claim. The gate is correctness-only
with no timing assertion. `STATE.md` is merge-maintained and not edited;
`talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`, and
`talma_compiler/ARC-CLOSURE.md` stay unchanged; no `talma_x8/` is created.
