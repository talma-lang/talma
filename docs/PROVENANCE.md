# Provenance

## Restoration source

The documentation restoration uses tag `pre-cleanup`, commit
`c5f915c81126188a84303373c5c797fa6c8ef648`. The restored live bodies come from
that tag. Paths prefixed with `pre-cleanup:` name git-history records; they are
not files in the current working tree.

The current branch is a documentation-only increment. It does not change
compiler source, `current/frozen.clif`, benchmark numbers, CI configuration, or
tier policy. `TIERS.md` remains unchanged. No new ledger row or
`tier/docs-restoration` tag is required because the compiler source and seed
are unchanged.

## Restored documents

The following documents were restored or reshaped from the `pre-cleanup` live
body:

- `README.md` and `DESIGN.md`.
- The live bodies of `docs/TOOL_LANGUAGE_PLAN.md`,
  `docs/ARCHITECTURE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, and
  `docs/FINDINGS.md`.
- `docs/PERFORMANCE_MILESTONE.md`, created from the proposal body at
  `pre-cleanup:docs/PERFORMANCE_MILESTONE.md`.
- `docs/PROFILE_JSON_FILTER.md`, reshaped from the existing profile record
  without changing its measured values or conclusions.
- `docs/INDEX.md` and this `docs/PROVENANCE.md`.
- The rule documents in `arcs/prereqs/`.
- `arcs/surface/SURFACE-DECISION.md`, trimmed to the current decision and its
  falsifiers.
- `benchmarks/workloads/README.md` and `benchmarks/compiler/README.md`.

The old proposal, closure, and earlier design material remains available at
`pre-cleanup:` rather than being copied into the live tree as current policy.
The full historical compiler and prerequisite closure records are at
`pre-cleanup:arcs/compiler/ARC-CLOSURE.md` and
`pre-cleanup:arcs/prereqs/ARC-CLOSURE.md`.

## Current records

- `TIERS.md` is the current immediate-parent ledger.
- `BENCHMARKS.md` is the preserved benchmark summary.
- `current/src/compiler.talma`, `current/lib/cmp/`, and
  `current/frozen.clif` are the current compiler source and seed.
- `tests/`, `assembler/`, and `platform/` contain the current gate entry points.
- `arcs/` contains current design rule summaries; `docs/` contains the live
  documentation map.

## Historical records

Older design records, archive directories, `RESULTS.md` records, and
proposal/closure histories are historical evidence. They are referenced only
with an explicit `pre-cleanup:` prefix. They are not current benchmark inputs,
gate fixtures, or policy sources.

The workload outcome labels in `BENCHMARKS.md` are T-W1 `semi-met`, T-W2
`semi-met`, T-W3 `semi-met`, T-W4 `beat both`, and T-W5 `beat both`. The
numbers and workload/size columns are current records under `BENCHMARKS.md`
and `TIERS.md`; the restoration text above is historical provenance.
