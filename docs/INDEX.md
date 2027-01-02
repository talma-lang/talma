# Documentation index

## Start here

- `README.md`: current build, layout, license, and status.
- `DESIGN.md`: language and compiler design decisions.
- `TIERS.md`: immediate-parent ledger and fixed-point metadata.
- `BENCHMARKS.md`: preserved current benchmark summary.

## Design and language

- `docs/TOOL_LANGUAGE_PLAN.md`: phase order, named-tool-need rule, and open items.
- `docs/ARCHITECTURE.md`: current source map, build gate, and runtime model.
- `docs/OWNERSHIP_ROOT_DROP.md`: compiler ownership and root-drop design record, owning-root graph and declared persistent roots, shared-handle and slice-lifetime rules, release order, fixed trap-path policy, staged release split, post-design attribution corrections for F098/F100 and F099 open state, and the stage 3c STOP pointer.
- `docs/WAIST_TRUSTED_BOUNDARY_DESIGN.md`: trusted-boundary layers, waist typed IR contract, second validation backend role, recognizer and interim-machinery removal inventory, float/SIMD inputs, and F097 open state.
- `arcs/surface/SURFACE-DECISION.md`: first-tool surface decision.
- `arcs/prereqs/`: current prerequisite rule documents.
- `arcs/compiler/ARC-CLOSURE.md`: current compiler closure summary.
- `arcs/strings/README.md`: strings model corpus.

Full historical compiler and prerequisite proposal and closure records remain at
`pre-cleanup:arcs/compiler/` and `pre-cleanup:arcs/prereqs/`.

## Performance and findings

- `docs/PERFORMANCE_DISCIPLINE.md`: measurement rules and parent protocol.
- `docs/PERFORMANCE_MILESTONE.md`: targets, recorded raw and safe peer contracts (`gcc -O2`, `clang -O2`, raw Rust `-O`, safe Rust `#![forbid(unsafe_code)]`, safe Talma stdlib/collections APIs), both-profile workload outcomes (`T-W1`..`T-W5`, `S-W1`..`S-W5`), safety-tax ratios, preserved k39 outcomes, and limits.
- `docs/RECORD_QUIET_HOST_2026-12-31.md`: advisor quiet-host two-profile workload record at `46cc986` (2026-12-31, N=9, loadavg 0.33, seed 2,257,284): raw and safe largest-size medians, all trials, conditions, and instrument limits; confirms S-W1 `beat both` on a second quiet session; remaining safe Talma vs safe Rust gaps `json_filter` 2.30x, `sort_map` 1.22x, `expr_interp` 1.21x.
- `docs/PROFILE_JSON_FILTER.md`: json-filter profile record and interpretation.
- `docs/PROFILE_LITERAL_SEARCH.md`: literal_search assembler-inline wall layout-sensitivity record and Callgrind Ir results.
- `docs/PROFILE_ADT_UNBOX.md`: ADT unboxing scratch follow-up, F080 baseline compiler segfault (resolved in tier `f080-lambda-call`), and real-code firing measurement.
- `docs/PROFILE_SCALING_CREEP.md`: single-file scaling-creep Callgrind profile at M=500 and M=1000; site (a) `fnFind`/`fnFindGo` resolved in tier `fnfind-index` (M=1000 total `Ir` 797,103,910 to 390,054,803, `fnFind` inclusive 453,389,814 to 43,550,044); site (b) loader `mlNsFindKindMatch`/`mlNsFindValue` resolved in tier `nsfind-index` (M=1000 total `Ir` 390,054,672 to 311,523,309, `mlNsFindValue` inclusive 54,730,575 to 1,695,996, `mlNsFindKindMatch` inclusive 54,619,520 to 1,652,637); deferred sites `dataFind`/`dataKnown`, `vtFind`/`vtFindParent`/`vtFindByTag`, export-map `mlExportFind`/`mlNsFindList`, and `defnTakesClosureByNameGo` keep owner `next compiler lookup fix tier` and trigger `a profile showing the site above the inclusive 5% line or the next architect dispatch`.
- `docs/PROFILE_COMPILER_LIFETIME.md`: current-status section for the stage 3c `compiler-lifetime-t-env` STOP and attribution corrections, F101, and F098/F100 resolution, followed by historical tier records for compiler process-lifetime and multi-compile steady-state profiles; self-compile and fixed-probe interposer totals, call-site attribution, ownership inventory, per-cycle growth, Valgrind `--leak-check=no` results, and candidate release targets; diagnostic only; T-C3 remains `not met` and F049/F070 remain `carried`.
- `docs/PROFILE_STRUCTURAL.md`: current `46cc986` six-row Callgrind function-level attribution (safe/raw `json_filter`, `expr_interp`, `sort_map`) with conditions, output parity hashes, per-symbol self rows and shares, safe/raw gaps, counterfactual guard-removal and source-split evidence, instrument limits, and falsifiers for tier `waist-checked-range`; the `799af19` attribution (including `waist-checked-inline` post-change safe `expr_interp` evidence) and pre-#112 `f8620fe` profile are retained below as historical evidence.
- `docs/PEER_FAIRNESS_REVIEW.md`: C-O2 and Rust peer fairness audit for all five workloads, with per-peer verdicts, file:line differences, four Rust peer rewrites, old/new peer hashes, and the fresh quiet-host record.
- `docs/FINDINGS.md`: restored register and current carried-state summary.
- `benchmarks/workloads/README.md`: workload inputs, raw and safe peer contracts and source layout, bounded safe-source file:line audit and falsifier, clang peer, recognizer-fires tables and limits, safe record schema, runner profiles/flags, and gate arms.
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
