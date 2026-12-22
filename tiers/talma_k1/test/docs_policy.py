#!/usr/bin/env python3
"""Static documentation policy checker for the talma_k1 tier.

Reads only the project-facing documentation files and never reads or asserts
the merge-maintained ledger contents.
"""

import argparse
import pathlib
import re
import sys

README_SECTIONS = (
    "## Source and architecture",
    "## Current state",
    "## Build and run",
    "## Where documents live",
    "## Repository layout",
    "## Update rule",
)

README_X7_FRAGMENT = (
    "`tiers/talma_x7/PROPOSAL.md`, `tiers/talma_x7/FREEZE_READINESS.md`, and\n"
    "`arcs/compiler/ARC-CLOSURE.md`."
)

README_TOKENS = (
    '.github/',
    '1230571',
    '1232448',
    '13m07s',
    '14m46s',
    '15-minute timeout',
    '20-minute timeout',
    '60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d',
    '85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4',
    'COMPILER-INVENTORY.md',
    'DEEP-STACK.md',
    'FAILURE-CHANNEL.md',
    'MAP-SET-VERDICT.md',
    'NUMERIC-COMPARATOR.md',
    'OWNED-STORAGE.md',
    'OWNERSHIP-MODEL.md',
    'POLICY.md',
    'Repository layout',
    'STRUCTURE-REGISTRY.md',
    'VIEW-SEMANTICS.md',
    'bash current/check-docs.sh',
    'bash current/check-step.sh',
    'bash tiers/talma_o6/check-platform.sh',
    'byte-identical to `tiers/talma_d1/frozen.clif`',
    'byte-identical to `tiers/talma_x5/frozen.clif`',
    'byte-identical to `tiers/talma_x6/frozen.clif`',
    'byte-identical to `tiers/talma_x7/frozen.clif`',
    'docs/FINDINGS.md',
    'frozen.clif',
    'keep s-expressions for the first tools',
    'linux-glibc-aarch64',
    'named-tool-need rule',
    'no performance claim',
    'not byte-identical',
    'not byte-identical to',
    'std/pre/',
    'arcs/compiler/ARC-AMENDMENT.md',
    'arcs/compiler/ARC-CLOSURE.md',
    'arcs/compiler/ARC-PROPOSAL.md',
    'tiers/talma_d1/',
    'tiers/talma_d1/FREEZE_READINESS.md',
    'tiers/talma_d1/PROPOSAL.md',
    'tiers/talma_d1/check-step.sh',
    'tiers/talma_d1/frozen.clif',
    'talma_h1',
    'tiers/talma_h1/',
    'tiers/talma_h1/FREEZE_READINESS.md',
    'tiers/talma_h1/PROPOSAL.md',
    'tiers/talma_h1/check-step.sh',
    'tiers/talma_h1/frozen.clif',
    'talma_h2',
    'talma_h3',
    'talma_k1',
    'tiers/talma_h2/',
    'tiers/talma_h3/',
    'tiers/talma_h2/PROPOSAL.md',
    'tiers/talma_h2/FREEZE_READINESS.md',
    'tiers/talma_h2/frozen.clif',
    'tiers/talma_h3/PROPOSAL.md',
    'tiers/talma_h3/FREEZE_READINESS.md',
    'arcs/closure/',
    'arcs/closure/ARC-PROPOSAL.md',
    'current/test/closure_policy.py',
    'F077',
    'closure:1',
    'CHAMP',
    'exit 136',
    'bufGrow',
    'listGrow',
    'benchmarks/compiler/',
    'benchmarks/compiler/run.sh',
    'benchmarks/compiler/README.md',
    'benchmarks/compiler/RESULTS.md',
    'current/test/compiler_benchmark_policy.py',
    '55 previous retained tiers',
    '0.665344',
    '151192',
    '3668348',
    '3668293',
    '114703032',
    'current/',
    'current/FREEZE_READINESS.md',
    'current/PROPOSAL.md',
    'current/check-step.sh',
    'current/frozen.clif',
    'current/frozen.clif M8.o',
    'current/test/findings_policy.py',
    'tiers/talma_l1/FREEZE_READINESS.md',
    'tiers/talma_l1/PROPOSAL.md',
    'tiers/talma_l1/frozen.clif',
    'arcs/prereqs/ARC-CLOSURE.md',
    'arcs/prereqs/FAILURE-CHANNEL.md',
    'arcs/prereqs/NUMERIC-COMPARATOR.md',
    'arcs/prereqs/OWNED-STORAGE.md',
    'arcs/prereqs/OWNERSHIP-MODEL.md',
    'arcs/prereqs/POLICY.md',
    'arcs/prereqs/STRUCTURE-REGISTRY.md',
    'arcs/prereqs/lib/',
    'arcs/prereqs/lib/std/pre/',
    'tiers/talma_r10/FREEZE_READINESS.md',
    'tiers/talma_r10/PROPOSAL.md',
    'tiers/talma_r5/PROPOSAL.md',
    'tiers/talma_r6/PROPOSAL.md',
    'tiers/talma_r7/PROPOSAL.md',
    'tiers/talma_r8/FREEZE_READINESS.md',
    'tiers/talma_r8/PROPOSAL.md',
    'tiers/talma_r8/RESULTS.md',
    'arcs/surface/',
    'arcs/surface/SURFACE-DECISION.md',
    'tiers/talma_x1/FREEZE_READINESS.md',
    'tiers/talma_x1/PROPOSAL.md',
    'tiers/talma_x1/frozen.clif',
    'tiers/talma_x2/FREEZE_READINESS.md',
    'tiers/talma_x2/PROPOSAL.md',
    'tiers/talma_x2/frozen.clif',
    'tiers/talma_x3/FREEZE_READINESS.md',
    'tiers/talma_x3/PROPOSAL.md',
    'tiers/talma_x3/check-step.sh',
    'tiers/talma_x3/frozen.clif',
    'tiers/talma_x4/FREEZE_READINESS.md',
    'tiers/talma_x4/PROPOSAL.md',
    'tiers/talma_x4/check-step.sh',
    'tiers/talma_x4/frozen.clif',
    'tiers/talma_x5/FREEZE_READINESS.md',
    'tiers/talma_x5/PROPOSAL.md',
    'tiers/talma_x5/check-step.sh',
    'tiers/talma_x5/frozen.clif',
    'tiers/talma_x6/FREEZE_READINESS.md',
    'tiers/talma_x6/PROPOSAL.md',
    'tiers/talma_x6/check-step.sh',
    'tiers/talma_x6/frozen.clif',
    'tiers/talma_x7/FREEZE_READINESS.md',
    'tiers/talma_x7/PROPOSAL.md',
    'tiers/talma_x7/check-step.sh',
    'tiers/talma_x7/frozen.clif',
    'tools/',
    'tools/root_hygiene.py',
    'docs/ARCHITECTURE.md',
    'current/src/compiler.talma',
    'current/lib/cmp/',
    'stdlib/lib/std/',
    'collections/lib/std/',
    'platform/lib/',
    'tiers/talma_x1/test/module_manifest.tsv',
    'tiers/talma_r8/COMPILER-INVENTORY.md',
    'Source and architecture',
)

ARCHITECTURE_TOKENS = (
    '# Source and architecture guide',
    'current/src/compiler.talma',
    'current/lib/cmp/',
    'stdlib/lib/std/',
    'collections/lib/std/',
    'platform/lib/',
    'benchmarks/',
    'benchmarks/compiler/',
    'talma_h3',
    'talma_k1',
    'tiers/talma_h2/',
    'tiers/talma_h3/',
    'arcs/closure/',
    'arcs/closure/ARC-PROPOSAL.md',
    '55 previous retained tiers',
    'arcs/compiler/ARC-CLOSURE.md',
    'arcs/compiler/ARC-PROPOSAL.md',
    'arcs/compiler/ARC-AMENDMENT.md',
    'tiers/talma_x1/test/module_manifest.tsv',
    'tiers/talma_r8/COMPILER-INVENTORY.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'current/',
    'tiers/',
    'archive/tiers/',
    'cmp/base',
    'cmp/loader',
    'rotation rule',
)

BENCHMARK_TOKENS = (
    '## d1 surface decision tier',
    '## h1 CI efficiency and policy hardening',
    '## h2 repository hygiene, findings register, and root hygiene',
    '## h3 compiler-performance baseline',
    '## k1 closure arc intake and first leak closures',
    '## Compiler-performance baseline',
    'talma_k1',
    'tiers/talma_h3/',
    '55 previous retained tiers',
    'arcs/closure/ARC-PROPOSAL.md',
    'F077',
    'closure:1',
    'CHAMP',
    'exit 136',
    'MFL 17 14 3',
    'bufGrow',
    'listGrow',
    '1230571',
    '1232448',
    '85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4',
    'COMPILER-INVENTORY.md',
    'DEEP-STACK.md',
    'OWNERSHIP-MODEL.md',
    'VIEW-SEMANTICS.md',
    'bash current/check-docs.sh',
    'compiler benchmark',
    'correctness-only',
    'docs/FINDINGS.md',
    'no performance claim',
    'no runtime benchmark row',
    'not phase-2 tool benchmarks',
    'arcs/compiler/ARC-AMENDMENT.md',
    'arcs/compiler/ARC-PROPOSAL.md',
    'tiers/talma_d1/FREEZE_READINESS.md',
    'tiers/talma_d1/PROPOSAL.md',
    'tiers/talma_d1/frozen.clif',
    'talma_h1',
    'tiers/talma_h1/FREEZE_READINESS.md',
    'tiers/talma_h1/PROPOSAL.md',
    'tiers/talma_h1/check-step.sh',
    'tiers/talma_h1/frozen.clif',
    'talma_h2',
    'talma_h3',
    'tiers/talma_h2/',
    'tiers/talma_h2/PROPOSAL.md',
    'tiers/talma_h2/FREEZE_READINESS.md',
    'tiers/talma_h2/check-step.sh',
    'tiers/talma_h2/frozen.clif',
    'benchmarks/compiler/',
    'benchmarks/compiler/run.sh',
    'benchmarks/compiler/README.md',
    'benchmarks/compiler/RESULTS.md',
    'current/test/compiler_benchmark_policy.py',
    '0.665344',
    '151192',
    '3668348',
    '3668293',
    '114703032',
    'no timing pass/fail threshold',
    'current/FREEZE_READINESS.md',
    'current/PROPOSAL.md',
    'current/check-step.sh',
    'current/frozen.clif',
    'tiers/talma_l1/FREEZE_READINESS.md',
    'tiers/talma_l1/PROPOSAL.md',
    'arcs/prereqs/ARC-CLOSURE.md',
    'tiers/talma_r10/FREEZE_READINESS.md',
    'tiers/talma_r10/PROPOSAL.md',
    'tiers/talma_r8/RESULTS.md',
    'arcs/surface/SURFACE-DECISION.md',
    'tiers/talma_x1/FREEZE_READINESS.md',
    'tiers/talma_x1/PROPOSAL.md',
    'tiers/talma_x2/FREEZE_READINESS.md',
    'tiers/talma_x2/PROPOSAL.md',
    'tiers/talma_x3/FREEZE_READINESS.md',
    'tiers/talma_x3/PROPOSAL.md',
    'tiers/talma_x3/check-step.sh',
    'tiers/talma_x3/frozen.clif',
    'tiers/talma_x4/FREEZE_READINESS.md',
    'tiers/talma_x4/PROPOSAL.md',
    'tiers/talma_x4/check-step.sh',
    'tiers/talma_x4/frozen.clif',
    'tiers/talma_x5/FREEZE_READINESS.md',
    'tiers/talma_x5/PROPOSAL.md',
    'tiers/talma_x5/check-step.sh',
    'tiers/talma_x5/frozen.clif',
    'tiers/talma_x6/FREEZE_READINESS.md',
    'tiers/talma_x6/PROPOSAL.md',
    'tiers/talma_x6/check-step.sh',
    'tiers/talma_x6/frozen.clif',
    'tiers/talma_x7/FREEZE_READINESS.md',
    'tiers/talma_x7/PROPOSAL.md',
    'tiers/talma_x7/check-step.sh',
    'tiers/talma_x7/frozen.clif',
    'tools/root_hygiene.py',
)

ARCHIVE_TOKENS = (
    'bash current/check-step.sh',
    'docs/FINDINGS.md',
    'talma_d1',
    'tiers/talma_d1/check-step.sh',
    'talma_h1',
    'tiers/talma_h1/check-step.sh',
    'talma_h2',
    'talma_h3',
    'talma_k1',
    'tiers/talma_h2/',
    'tiers/talma_h3/',
    'arcs/closure/',
    'arcs/closure/ARC-PROPOSAL.md',
    'benchmarks/compiler/',
    '55 previous retained tiers',
    'current/FREEZE_READINESS.md',
    'current/PROPOSAL.md',
    'current/check-step.sh',
    'talma_l1',
    'arcs/prereqs/',
    'talma_r10',
    'talma_r4',
    'talma_r5',
    'talma_r6',
    'talma_r7',
    'talma_r8',
    'arcs/surface/',
    'arcs/surface/SURFACE-DECISION.md',
    'talma_x1',
    'talma_x2',
    'talma_x3',
    'tiers/talma_x3/check-step.sh',
    'talma_x4',
    'tiers/talma_x4/check-step.sh',
    'talma_x5',
    'tiers/talma_x5/check-step.sh',
    'talma_x6',
    'tiers/talma_x6/check-step.sh',
    'talma_x7',
    'tiers/talma_x7/check-step.sh',
    '| `docs/journey/` | `docs/history/journey/` |',
    '| `talma_p1/` | `archive/arcs/talma_p1/` |',
    '| `talma_tier1/` | `archive/tiers/talma_tier1/` |',
)

PERFORMANCE_TOKENS = (
    '## Compiler-performance baseline',
    '## Findings register',
    '## Leak-closure evidence',
    '## README and root hygiene',
    '## Regression-test acceptance',
    'bash current/check-docs.sh',
    'currently `current/check-step.sh`',
    'docs/FINDINGS.md',
    'talma_k1',
    'tiers/talma_h3/',
    '55 previous retained tiers',
    'arcs/closure/ARC-PROPOSAL.md',
    'closure:<n>',
    'current/test/closure_policy.py',
    'F077',
    'CHAMP',
    'exit 136',
    '151192',
    '114703032',
    'bufGrow',
    'listGrow',
    'benchmarks/compiler/',
    'benchmarks/compiler/run.sh',
    'benchmarks/compiler/README.md',
    'benchmarks/compiler/RESULTS.md',
    'current/FREEZE_READINESS.md',
    '--parent-seed',
    'above 10%',
    'self-compile median wall time',
    'self-compile peak RSS',
    'No CI job makes compiler timing a pass/fail threshold',
    'no CI check asserts a wall-clock value',
    '20/20 copy identity',
    'seed delta 0',
    'tiers/talma_h2/check-step.sh',
    'tiers/talma_h1/check-step.sh',
    'current/check-step.sh',
    'current/test/findings_policy.py',
    'tiers/talma_o6/check-platform.sh',
    'tools/root_hygiene.py',
)

BACKEND_TOKENS = (
    '1230571',
    '1232448',
    '15-minute',
    '20-minute',
    '60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d',
    '85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4',
    'bash current/check-step.sh',
    'byte-identical to `tiers/talma_x6/frozen.clif`',
    'byte-identical to `tiers/talma_x7/frozen.clif`',
    'not byte-identical',
    'tiers/talma_d1/FREEZE_READINESS.md',
    'tiers/talma_d1/PROPOSAL.md',
    'tiers/talma_d1/frozen.clif',
    'tiers/talma_h1/',
    'tiers/talma_h1/FREEZE_READINESS.md',
    'tiers/talma_h1/PROPOSAL.md',
    'tiers/talma_h1/check-step.sh',
    'tiers/talma_h1/frozen.clif',
    'current/',
    'current/FREEZE_READINESS.md',
    'current/PROPOSAL.md',
    'current/check-step.sh',
    'current/frozen.clif',
    'tiers/talma_l1/PROPOSAL.md',
    'arcs/surface/SURFACE-DECISION.md',
    'tiers/talma_x1/PROPOSAL.md',
    'tiers/talma_x2/frozen.clif',
    'tiers/talma_x3/check-step.sh',
    'tiers/talma_x3/frozen.clif',
    'tiers/talma_x4/check-step.sh',
    'tiers/talma_x4/frozen.clif',
    'tiers/talma_x5/FREEZE_READINESS.md',
    'tiers/talma_x5/PROPOSAL.md',
    'tiers/talma_x5/check-step.sh',
    'tiers/talma_x5/frozen.clif',
    'tiers/talma_x6/FREEZE_READINESS.md',
    'tiers/talma_x6/PROPOSAL.md',
    'tiers/talma_x6/check-step.sh',
    'tiers/talma_x6/frozen.clif',
    'tiers/talma_x7/FREEZE_READINESS.md',
    'tiers/talma_x7/PROPOSAL.md',
    'tiers/talma_x7/check-step.sh',
    'tiers/talma_x7/frozen.clif',
)

PLAN_TOKENS = (
    'ARC-CLOSURE.md',
    'COMPILER-INVENTORY.md',
    'DEEP-STACK.md',
    'Effect rows',
    'FAILURE-CHANNEL.md',
    'GADTs',
    'MAP-SET-VERDICT.md',
    'NUMERIC-COMPARATOR.md',
    'OWNED-STORAGE.md',
    'OWNERSHIP-MODEL.md',
    'P2',
    'VIEW-SEMANTICS.md',
    'bash current/check-docs.sh',
    'bdu',
    'bfd',
    'bgrep',
    'bjq',
    'closed through `talma_x7`',
    'collection failure channel',
    'compiler-performance baseline',
    'docs/FINDINGS.md',
    'item 4',
    'item 5',
    'keep s-expressions for the first tools',
    'named-tool-need rule',
    'phase-2 order',
    'refinement types',
    'arcs/compiler/ARC-AMENDMENT.md',
    'arcs/compiler/ARC-CLOSURE.md',
    'arcs/compiler/ARC-PROPOSAL.md',
    'talma_d1',
    'talma_h1',
    'tiers/talma_h1/FREEZE_READINESS.md',
    'tiers/talma_h1/PROPOSAL.md',
    'talma_h2',
    'current/FREEZE_READINESS.md',
    'current/PROPOSAL.md',
    'current/test/findings_policy.py',
    'talma_h3',
    'talma_k1',
    'tiers/talma_h3/',
    'arcs/closure/ARC-PROPOSAL.md',
    'F077',
    'closure:1',
    'CHAMP',
    'tiers/talma_h2/PROPOSAL.md',
    'tiers/talma_h2/FREEZE_READINESS.md',
    'benchmarks/compiler/run.sh',
    'benchmarks/compiler/README.md',
    'benchmarks/compiler/RESULTS.md',
    'talma_l1',
    'talma_r10',
    'talma_r2',
    'talma_r4',
    'talma_r5',
    'talma_r6',
    'talma_r7',
    'talma_r8',
    'talma_r9',
    'arcs/surface/SURFACE-DECISION.md',
    'talma_x1',
    'talma_x2',
    'tiers/talma_x2/FREEZE_READINESS.md',
    'tiers/talma_x2/PROPOSAL.md',
    'talma_x3',
    'tiers/talma_x3/FREEZE_READINESS.md',
    'tiers/talma_x3/PROPOSAL.md',
    'talma_x4',
    'tiers/talma_x4/FREEZE_READINESS.md',
    'tiers/talma_x4/PROPOSAL.md',
    'talma_x5',
    'tiers/talma_x5/FREEZE_READINESS.md',
    'tiers/talma_x5/PROPOSAL.md',
    'talma_x6',
    'tiers/talma_x6/FREEZE_READINESS.md',
    'tiers/talma_x6/PROPOSAL.md',
    'talma_x7',
    'tiers/talma_x7/FREEZE_READINESS.md',
    'tiers/talma_x7/PROPOSAL.md',
    'tools/root_hygiene.py',
    'typeclasses',
)
FINDINGS_TOKENS = (
    '# Tracked findings register',
    '| id | kind | owner | reproducer or pointer | trigger | status | closure criterion | source | carried disposition |',
    'prereqs:7:1',
    'prereqs:7:51',
    'compiler:7:1',
    'compiler:7:25',
    'closure:<n>',
    'closure:1',
    'F077',
    'F043',
    'F046',
    'F066',
    'F049',
    'F070',
    'champ_map.talma',
    '151192',
    '114703032',
    'current/FREEZE_READINESS.md',
    'arcs/closure/ARC-PROPOSAL.md',
    'benchmarks/compiler/RESULTS.md',
    'leak',
    'performance',
    'correctness',
    'diagnostic',
    'compatibility',
    'arcs/prereqs/ARC-CLOSURE.md',
    'arcs/compiler/ARC-CLOSURE.md',
    'current/test/findings_policy.py',
)

README_NEGATIVE_TOKENS = (
    "tiers/talma_h1/frozen.clif M8.o",
    "tiers/talma_x7/frozen.clif M8.o",
    "tiers/talma_d1/frozen.clif M8.o",
)

START_TOKENS = (
    '# Start here',
    'Talma is a small, self-hosting functional programming language.',
    'static in-place reuse under a compile-time gate',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/FINDINGS.md',
    'docs/PROVENANCE.md',
    'bash current/check-step.sh',
    'bash current/check-docs.sh',
    'current/frozen.clif',
    'talma_h3',
    'talma_k1',
    'tiers/talma_h2/',
    'tiers/talma_h3/',
    'arcs/closure/ARC-PROPOSAL.md',
    'F077',
    'CHAMP',
    'exit 136',
    'bufGrow',
    'listGrow',
    'benchmarks/compiler/',
    'benchmarks/compiler/README.md',
    'benchmarks/compiler/RESULTS.md',
    '55 previous retained tiers',
    'copy identity 20/20',
    'seed delta 0',
    '1,232,448',
    '85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4',
    'No performance claim',
)

TIERS_TOKENS = (
    '# Tier map',
    'talma_s4',
    'talma_m8',
    'talma_c7',
    'talma_o6',
    'talma_r10',
    'talma_x7',
    'talma_d1',
    'talma_h2',
    'talma_h3',
    'talma_k1',
    'tiers/talma_h2/',
    'tiers/talma_h3/',
    'arcs/closure/ARC-PROPOSAL.md',
    'F077',
    'CHAMP',
    'exit 136',
    'benchmarks/compiler/',
    '55 previous retained tiers',
    'bash current/check-step.sh',
    'bash current/check-docs.sh',
    'current/frozen.clif',
    '85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4',
    'keep s-expressions',
    '`archive/tiers/`',
    '`archive/arcs/`',
    'archive/README.md',
)

INDEX_TOKENS = (
    '# Documentation index',
    'docs/START_HERE.md',
    'docs/TIERS.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/FINDINGS.md',
    'docs/PROVENANCE.md',
    'arcs/strings/ARC-CLOSURE.md',
    'stdlib/ARC-CLOSURE.md',
    'collections/ARC-CLOSURE.md',
    'platform/ARC-CLOSURE.md',
    'arcs/prereqs/ARC-CLOSURE.md',
    'arcs/compiler/ARC-CLOSURE.md',
    'arcs/surface/SURFACE-DECISION.md',
    'platform/ARC-PROPOSAL.md',
    'arcs/prereqs/ARC-PROPOSAL.md',
    'arcs/compiler/ARC-PROPOSAL.md',
    'arcs/compiler/ARC-AMENDMENT.md',
    'tiers/talma_r8/COMPILER-INVENTORY.md',
    'benchmarks/strings/README.md',
    'benchmarks/compiler/README.md',
    'benchmarks/compiler/RESULTS.md',
    'talma_h3',
    'talma_k1',
    'tiers/talma_h2/',
    'tiers/talma_h3/',
    'arcs/closure/ARC-PROPOSAL.md',
    'compiler-performance baseline',
    '55 previous retained tier',
    'archive/README.md',
)

COMPILER_README_TOKENS = (
    '# Compiler-performance baseline',
    'benchmarks/compiler/run.sh',
    'benchmarks/compiler/RESULTS.md',
    'current/frozen.clif',
    '--check',
    '--parent-seed',
    'no compiler source',
    'no loader pass',
    'no performance claim',
    'not a phase-2 tool benchmark',
    '10%',
    'Instrument limits',
    'malloc',
    'free',
    'live',
    'requested bytes',
    'byte-identical',
    'N=9',
)

COMPILER_RESULTS_TOKENS = (
    '## Summary',
    '## Conditions',
    '## Self-compile',
    '## Scaling: single-file',
    '## Scaling: modules',
    '## Output equality',
    '## Parent-versus-child delta',
    '## Instrument limits',
    '1232448',
    '85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4',
    'N=9',
    'empty-process floor',
    'peak RSS',
    'malloc',
    'requested bytes',
    'single M=250',
    'single M=1000',
    'modules K=10 per=25',
    'modules K=40 per=25',
    'no performance claim',
)

STALE_DEFERRED_PHRASES = (
    'following increment',
    'deferred to the following increment',
    'compiler benchmark baseline rules and',
    'compiler benchmark baseline scripts and results land',
    'no compiler benchmark or performance claim',
)

FORBIDDEN_ROLE_TOKENS = re.compile(
    r"\barchitect\b|implementer|auditor|orchestrator|authorized|autonomous|"
    r"run id|workflow run|stop threshold|stop condition|budget|goal list",
    re.IGNORECASE,
)
FORBIDDEN_ROLE_EXCLUSIONS = re.compile(
    r"(?!x)x"
)


def fail(message):
    print(f"DOCS POLICY FAIL: {message}")
    sys.exit(1)


def read(root, rel):
    path = root / rel
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {rel}: {exc}")


def require_tokens(label, text, tokens):
    normalized = re.sub(r"\s+", " ", text)
    for token in tokens:
        wanted = re.sub(r"\s+", " ", token)
        if wanted not in normalized:
            fail(f"{label} missing required token: {token}")


def check_forbidden_role_tokens(docs):
    for rel, text in docs:
        for lineno, line in enumerate(text.splitlines(), 1):
            if FORBIDDEN_ROLE_TOKENS.search(line) and not FORBIDDEN_ROLE_EXCLUSIONS.search(line):
                fail(
                    f"{rel}:{lineno} carries forbidden role/process/run-id/"
                    "budget/goal/stop-boundary token"
                )


def check_stale_deferred(docs):
    for rel, text in docs:
        for phrase in STALE_DEFERRED_PHRASES:
            if phrase in text:
                fail(f"{rel} carries stale deferred phrase: {phrase}")


def check_readme(root):
    text = read(root, "README.md")
    positions = []
    for heading in README_SECTIONS:
        count = text.count(heading + "\n")
        if count != 1:
            fail(f"README section {heading} count is {count} expected 1")
        positions.append(text.index(heading + "\n"))
    if positions != sorted(positions):
        fail("README sections are not in required order")
    require_tokens("README", text, README_TOKENS)
    frag_count = text.count(README_X7_FRAGMENT)
    if frag_count != 1:
        fail(f"README x7 records fragment count is {frag_count} expected 1")
    for token in README_NEGATIVE_TOKENS:
        if token in text:
            fail(f"README contains stale build example: {token}")
    return len(README_SECTIONS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()

    sections = check_readme(root)
    benchmarks = read(root, "BENCHMARKS.md")
    require_tokens("BENCHMARKS.md", benchmarks, BENCHMARK_TOKENS)
    archive = read(root, "archive/README.md")
    require_tokens("archive/README.md", archive, ARCHIVE_TOKENS)
    performance = read(root, "docs/PERFORMANCE_DISCIPLINE.md")
    require_tokens("docs/PERFORMANCE_DISCIPLINE.md", performance, PERFORMANCE_TOKENS)
    backend = read(root, "docs/BACKEND_ASSEMBLER_NOTE.md")
    require_tokens("docs/BACKEND_ASSEMBLER_NOTE.md", backend, BACKEND_TOKENS)
    plan = read(root, "docs/TOOL_LANGUAGE_PLAN.md")
    require_tokens("docs/TOOL_LANGUAGE_PLAN.md", plan, PLAN_TOKENS)
    findings = read(root, "docs/FINDINGS.md")
    require_tokens("docs/FINDINGS.md", findings, FINDINGS_TOKENS)
    start = read(root, "docs/START_HERE.md")
    require_tokens("docs/START_HERE.md", start, START_TOKENS)
    tiers = read(root, "docs/TIERS.md")
    require_tokens("docs/TIERS.md", tiers, TIERS_TOKENS)
    index = read(root, "docs/INDEX.md")
    require_tokens("docs/INDEX.md", index, INDEX_TOKENS)
    architecture = read(root, "docs/ARCHITECTURE.md")
    require_tokens("docs/ARCHITECTURE.md", architecture, ARCHITECTURE_TOKENS)
    compiler_readme = read(root, "benchmarks/compiler/README.md")
    require_tokens("benchmarks/compiler/README.md", compiler_readme, COMPILER_README_TOKENS)
    compiler_results = read(root, "benchmarks/compiler/RESULTS.md")
    require_tokens("benchmarks/compiler/RESULTS.md", compiler_results, COMPILER_RESULTS_TOKENS)
    if "skip" not in plan.lower():
        fail("docs/TOOL_LANGUAGE_PLAN.md missing case-insensitive skip statement")
    live_docs = [
        ("README.md", read(root, "README.md")),
        ("BENCHMARKS.md", benchmarks),
        ("archive/README.md", archive),
        ("docs/PERFORMANCE_DISCIPLINE.md", performance),
        ("docs/BACKEND_ASSEMBLER_NOTE.md", backend),
        ("docs/TOOL_LANGUAGE_PLAN.md", plan),
        ("docs/FINDINGS.md", findings),
        ("docs/START_HERE.md", start),
        ("docs/TIERS.md", tiers),
        ("docs/INDEX.md", index),
        ("docs/ARCHITECTURE.md", architecture),
        ("benchmarks/compiler/README.md", compiler_readme),
        ("benchmarks/compiler/RESULTS.md", compiler_results),
    ]
    check_forbidden_role_tokens(live_docs)
    check_stale_deferred(live_docs)

    print(
        "DOCS POLICY OK: "
        f"README sections={sections} tokens={len(README_TOKENS)} "
        f"BENCHMARKS tokens={len(BENCHMARK_TOKENS)} "
        f"archive tokens={len(ARCHIVE_TOKENS)} "
        f"performance tokens={len(PERFORMANCE_TOKENS)} "
        f"backend tokens={len(BACKEND_TOKENS)} "
        f"plan tokens={len(PLAN_TOKENS)} "
        f"findings tokens={len(FINDINGS_TOKENS)} "
        f"start tokens={len(START_TOKENS)} "
        f"tiers tokens={len(TIERS_TOKENS)} "
        f"index tokens={len(INDEX_TOKENS)} "
        f"architecture tokens={len(ARCHITECTURE_TOKENS)} "
        f"compiler_readme tokens={len(COMPILER_README_TOKENS)} "
        f"compiler_results tokens={len(COMPILER_RESULTS_TOKENS)}"
    )


if __name__ == "__main__":
    main()
