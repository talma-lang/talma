# Documentation index

## Start here

- `README.md`: current build, layout, license, and status.
- `DESIGN.md`: language and compiler design decisions.
- `TIERS.md`: immediate-parent ledger and fixed-point metadata.
- `BENCHMARKS.md`: preserved current benchmark summary.

## Design and language

- `docs/TOOL_LANGUAGE_PLAN.md`: phase order, named-tool-need rule, and open items.
- `docs/ARCHITECTURE.md`: current source map, build gate, and runtime model.
- `arcs/surface/SURFACE-DECISION.md`: first-tool surface decision.
- `arcs/prereqs/`: current prerequisite rule documents.
- `arcs/compiler/ARC-CLOSURE.md`: current compiler closure summary.
- `arcs/strings/README.md`: strings model corpus.

Full historical compiler and prerequisite proposal and closure records remain at
`pre-cleanup:arcs/compiler/` and `pre-cleanup:arcs/prereqs/`.

## Performance and findings

- `docs/PERFORMANCE_DISCIPLINE.md`: measurement rules and parent protocol.
- `docs/PERFORMANCE_MILESTONE.md`: targets, preserved k39 outcomes, and limits.
- `docs/PROFILE_JSON_FILTER.md`: json-filter profile record and interpretation.
- `docs/PROFILE_LITERAL_SEARCH.md`: literal_search assembler-inline wall layout-sensitivity record and Callgrind Ir results.
- `docs/PROFILE_ADT_UNBOX.md`: ADT unboxing scratch follow-up, F080 baseline compiler segfault, and real-code firing measurement.
- `docs/PROFILE_SCALING_CREEP.md`: single-file scaling-creep Callgrind profile at M=500 and M=1000; one dominant `fnFind`/`fnFindGo` lookup mechanism with `sliceEq`/`memcmp` callees (56.88% inclusive, 4.497x), at most two dominant lookup sites above the inclusive 5% line, later fix tier per dominant site eligible for architect dispatch; owner: next compiler lookup fix tier or architect dispatch; trigger: architect dispatch of a fix tier for the dominant site or a named need where single-file scaling blocks a target.
- `docs/PEER_FAIRNESS_REVIEW.md`: C-O2 and Rust peer fairness audit for all five workloads, with per-peer verdicts, file:line differences, four Rust peer rewrites, old/new peer hashes, and the fresh quiet-host record.
- `docs/FINDINGS.md`: restored register and current carried-state summary.
- `benchmarks/workloads/README.md`: workload inputs and peer definitions.
- `benchmarks/compiler/README.md`: compiler benchmark corpus and protocol.

## Provenance and maintenance

- `docs/PROVENANCE.md`: restoration sources and live-versus-historical paths.
- `docs/TADU-TOOLCHAIN-CONTRACT.md`: pinned Talma toolchain and commit contract for downstream `tadu`.
- `docs/PERFORMANCE_DISCIPLINE.md`: authoritative measurement policy.
- `tests/check.sh`: consolidated correctness and fixed-point gate.
- `assembler/check-step.sh`: assembler check.
- `platform/check-platform.sh`: platform check.

Historical records are referenced with the `pre-cleanup:` prefix. A
`pre-cleanup:` path is a git-history pointer, not a working-tree input.
