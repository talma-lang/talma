# talma_x6 proposal: loader-discriminating self-host fixed point (byte-identical copy tier)

As-built proposal for the `talma_x6` row of `talma_compiler/ARC-PROPOSAL.md`
§4.1-§4.6 and §4.8, with the parent seed set by the tier ladder
(`talma_x5/frozen.clif`). The baseline is `main` at
`1e3d4a52437497587fd0a443f8fe7a5fd4644e29`, clean tree, with `talma_x5` as the
parent tier.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier. Tier evidence is recorded in
`talma_x6/FREEZE_READINESS.md`.

## Scope and baseline

`(measured)` At the baseline commit the parent source tree `talma_x5` holds
nineteen source files (root `src/compiler.talma`, 96 lines, 5164 bytes, sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`; eighteen
modules under `lib/cmp/`) and `frozen.clif` 1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`. The
parent gate `talma_x5/check-step.sh` is 21115 lines, 1313212 bytes, sha256
`64479376ebaf37e5b1d1fb3c76177a4e7b40904ded155d7f745d7037359e6e3e`. The
single-file parent source remains `talma_l1/src/compiler.talma`, sha256
`4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`, 1244
forms.

`(measured)` Scope as built: `talma_x6/` contains 28 files: the modular root
`src/compiler.talma`, eighteen modules under `lib/cmp/`, `frozen.clif`,
`PROPOSAL.md`, `FREEZE_READINESS.md`, `X6_HASHES`, `check-step.sh`,
`test/x6_check.py`, `test/ci_policy.py`, `test/module_manifest.tsv`, and
`test/expected_module_forms.tsv`. No `.talma` fixture is committed under
`talma_x6/test/`. `talma_x5/`, earlier tiers, `talma_compiler/ARC-PROPOSAL.md`,
`talma_compiler/ARC-AMENDMENT.md`, `STATE.md`, `talma_prereqs/`, old roots,
`assembler/`, `talma_build.sh`, and `talma_x7/` are unchanged. The edited paths
are `.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`,
`archive/README.md`, `docs/PERFORMANCE_DISCIPLINE.md`,
`docs/BACKEND_ASSEMBLER_NOTE.md`, and `docs/TOOL_LANGUAGE_PLAN.md`.

## Copy identity and partition

`(measured)` All nineteen x5 source files and `frozen.clif` are copied
byte-identically into `talma_x6/`; `cmp -s` exits 0 for every one of the 20
pairs, and every sha256 equals its `talma_x5` counterpart. No source form,
extern, header, module-form, rank, dependency, export, or seed byte changes;
the seed delta from `talma_x5/frozen.clif` is 0. `talma_x6/frozen.clif` equals
`talma_x5/frozen.clif` (1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`).

`(derived)` The 19-file partition holds 1234 non-extern parent forms verbatim
once and 10 parent externs as 19 byte-identical copies; the manifest has 19
rows (18 `cmp/*` rows with tier `talma_x6` and root tier `root`), ranks
`0:2,1:2,2:5,3:5,4:4,root:5`; `expected_module_forms.tsv` is a byte-identical
copy of the x5 file (1344 lines = 1 header + 99 `module_form` + 10 `extern` +
1234 `form`, sha256
`92e61129cdf105c5300f859686dc5a938324dff93117607fd3d2a795250da8b8`).
Falsifier: any copy byte or hash differs, a partition form/rank/dep/export
changes, or the manifest tier differs.

## Gate and discriminating arms

`(measured)` `talma_x6/test/x6_check.py --root .` reports `X6 CHECK OK` over
the 18 cmp modules plus root, ranks, 0 cycles, parent forms=1244 verbatim=1234
externs=10, module forms=99, exports exact, no std imports, and a separate
`X6 COPY IDENTITY OK` line for the 19 source files plus `frozen.clif`
byte-identical to `talma_x5`. The validator rejects the inherited x5
manifest/tree faults and x6 copy-identity faults (changed source byte,
changed `frozen.clif` byte, x5 manifest tier mismatch, missing x6 tree file)
with `X6 CHECK FAIL`.

`(derived)` Four `cmp/loader` fire-on-fault arms at X6d copy the x6 tree to
scratch, mutate one loader rule with a match-nonempty assertion, build a fault
compiler from P=`talma_x5/frozen.clif` in file-root mode with `-I
<scratch>/lib` (compile, assemble, link must succeed), and require the named
failure against a positive control with the unfaulted x6 compiler B:

| arm | mutation in scratch `lib/cmp/loader.talma` | required observed failure |
|---|---|---|
| `loader_mapping` | replace `(mlAddExportEntry mod e line col)` with `0` in `mlBuildExportMap` | fault self-compile fails with a loader/private/unimported-name/unknown-export diagnostic, or emits CLIF byte-different from the seed; unfaulted B self-emits the seed |
| `loader_mangle` | change `(mlMangleName 68 ` to `(mlMangleName 69 ` in `mlMangleDefn` | fault self-emit differs from the seed with `E$$` symbols and missing `D$$cmp_2floader$$mlLoadProgram`, or compile fails with unknown/duplicate-name diagnostic; unfaulted B self-emits the seed with `D$$` symbols |
| `loader_search` | replace `(mlAppendPairs roots1 idirs)` with `(mlAppendPairs idirs roots1)` in `mlFinishRoot` | fault binary on `talma_m1/test/mod_prio/r/main.talma` with `-I talma_m1/test/mod_prio/i` exits 1; unfaulted B binary exits 0 |
| `loader_cycle` | replace `(if (icmpNe cyc 0)` with `(if 0` in `mlLoadModule` | fault compile on `talma_m1/test/err_cycle_direct/main.talma` exits 0 with nonempty CLIF and no `import cycle:`; unfaulted B exits nonzero with `import cycle:` |

Falsifier for the arms: any mutation matches nothing; any fault compiler fails
to compile/assemble/link; any arm's fault outcome equals the positive control
or passes the check; any unfaulted control fails; or any arm is skipped or
cached across distinct mutations.

`(derived)` Before-failing parent x5 arms: `talma_x5/` lacks the 28-file
`talma_x6/` path set, `x6_check.py`, `X6_HASHES`, and any X6a-X6f block or
`loader_mapping`/`loader_mangle`/`loader_search`/`loader_cycle` label; a
presence check over the x6 path set against a parent-like set fails with
`X6 PRESENCE FAIL`; `x6_check.py` against the x5 manifest/tree fails with
`X6 CHECK FAIL` (tier `talma_x5` vs expected `talma_x6`), while the x6 tree
passes. Because x6 is a byte-identical source/seed copy tier, the
discriminator is the x6 gate/records/four arms and the manifest tier, not
source bytes. X5's own fault block checks only an `mlHexChar` self-emit
difference (X5d); the four X6 arms are new. Falsifier: a parent x5 check
passes, x6 source/seed bytes differ from x5, or the four arms pass under
induced faults.

## CI timeout decision and budget

`(derived)` The `.github/workflows/ci.yml` `check` `timeout-minutes` changes
from 15 to 20; `platform-arm64` stays at 15, with this measured spread as the
reason: x5 `check` measured `9m34s`
(`0f770a3`, run `50696438165`), `12m28s` (`ce9ada2`, run `50697803364`),
`14m20s` (`e507de1`, run `50700538243`), `9m20s` (`464ec3b`, run
`50702193769`), post-merge `11m00s` (`b4ccb52`, run `50703880843`) and
`10m27s` (`1e3d4a5`, run `50703889457`); `platform-arm64` measured
`1m44s`-`2m46s`. The 14m00s warning note stays a warning/reporting threshold,
not a reason to weaken assertions. The gate remains correctness-only with no
wall-clock timing assertion. Falsifier: `check` exceeds 20 minutes, any
assertion is dropped/skipped/weakened to fit, or `timeout-minutes` is changed
beyond 20 for `check` or 15 for `platform-arm64`.

## Non-claims

`talma_x6` makes no compiler source or language feature change, no loader
semantics change, no performance claim, and no runtime benchmark row. The gate
is correctness-only with no timing assertion. `talma_compiler/ARC-PROPOSAL.md`
and `talma_compiler/ARC-AMENDMENT.md` stay unchanged; `STATE.md` is
merge-maintained and not edited; no new `.talma` module is added under
`talma_prereqs/lib/`; `talma_x7/` is not created.
