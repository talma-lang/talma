#!/usr/bin/env python3
"""Static documentation policy checker for the talma_h1 tier.

Reads only the project-facing documentation files and never reads or asserts
the merge-maintained ledger contents.
"""

import argparse
import pathlib
import re
import sys

README_SECTIONS = (
    "## Current state",
    "## Build and run",
    "## Where documents live",
    "## Repository layout",
    "## Update rule",
)

README_X7_FRAGMENT = (
    "`talma_x7/PROPOSAL.md`, `talma_x7/FREEZE_READINESS.md`, and\n"
    "`talma_compiler/ARC-CLOSURE.md`."
)

README_TOKENS = (
    '.github/',
    '1230571',
    '1232448',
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
    'bash talma_h1/check-docs.sh',
    'bash talma_h1/check-step.sh',
    'bash talma_o6/check-platform.sh',
    'byte-identical to `talma_d1/frozen.clif`',
    'byte-identical to `talma_x5/frozen.clif`',
    'byte-identical to `talma_x6/frozen.clif`',
    'byte-identical to `talma_x7/frozen.clif`',
    'frozen.clif',
    'keep s-expressions for the first tools',
    'linux-glibc-aarch64',
    'named-tool-need rule',
    'not byte-identical',
    'not byte-identical to',
    'std/pre/',
    'talma_compiler/ARC-AMENDMENT.md',
    'talma_compiler/ARC-CLOSURE.md',
    'talma_compiler/ARC-PROPOSAL.md',
    'talma_d1/',
    'talma_d1/FREEZE_READINESS.md',
    'talma_d1/PROPOSAL.md',
    'talma_d1/check-step.sh',
    'talma_d1/frozen.clif',
    'talma_h1',
    'talma_h1/',
    'talma_h1/FREEZE_READINESS.md',
    'talma_h1/PROPOSAL.md',
    'talma_h1/check-step.sh',
    'talma_h1/frozen.clif',
    'talma_h1/frozen.clif M8.o',
    'talma_l1/FREEZE_READINESS.md',
    'talma_l1/PROPOSAL.md',
    'talma_l1/frozen.clif',
    'talma_prereqs/ARC-CLOSURE.md',
    'talma_prereqs/FAILURE-CHANNEL.md',
    'talma_prereqs/NUMERIC-COMPARATOR.md',
    'talma_prereqs/OWNED-STORAGE.md',
    'talma_prereqs/OWNERSHIP-MODEL.md',
    'talma_prereqs/POLICY.md',
    'talma_prereqs/STRUCTURE-REGISTRY.md',
    'talma_prereqs/lib/',
    'talma_prereqs/lib/std/pre/',
    'talma_r10/FREEZE_READINESS.md',
    'talma_r10/PROPOSAL.md',
    'talma_r5/PROPOSAL.md',
    'talma_r6/PROPOSAL.md',
    'talma_r7/PROPOSAL.md',
    'talma_r8/FREEZE_READINESS.md',
    'talma_r8/PROPOSAL.md',
    'talma_r8/RESULTS.md',
    'talma_surface/',
    'talma_surface/SURFACE-DECISION.md',
    'talma_x1/FREEZE_READINESS.md',
    'talma_x1/PROPOSAL.md',
    'talma_x1/frozen.clif',
    'talma_x2/FREEZE_READINESS.md',
    'talma_x2/PROPOSAL.md',
    'talma_x2/frozen.clif',
    'talma_x3/FREEZE_READINESS.md',
    'talma_x3/PROPOSAL.md',
    'talma_x3/check-step.sh',
    'talma_x3/frozen.clif',
    'talma_x4/FREEZE_READINESS.md',
    'talma_x4/PROPOSAL.md',
    'talma_x4/check-step.sh',
    'talma_x4/frozen.clif',
    'talma_x5/FREEZE_READINESS.md',
    'talma_x5/PROPOSAL.md',
    'talma_x5/check-step.sh',
    'talma_x5/frozen.clif',
    'talma_x6/FREEZE_READINESS.md',
    'talma_x6/PROPOSAL.md',
    'talma_x6/check-step.sh',
    'talma_x6/frozen.clif',
    'talma_x7/FREEZE_READINESS.md',
    'talma_x7/PROPOSAL.md',
    'talma_x7/check-step.sh',
    'talma_x7/frozen.clif',
    'tools/',
)

BENCHMARK_TOKENS = (
    '## d1 surface decision tier',
    '## h1 CI efficiency and policy hardening',
    '1230571',
    '1232448',
    '85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4',
    'COMPILER-INVENTORY.md',
    'DEEP-STACK.md',
    'OWNERSHIP-MODEL.md',
    'VIEW-SEMANTICS.md',
    'correctness-only',
    'no performance claim',
    'no runtime benchmark row',
    'not phase-2 tool benchmarks',
    'talma_compiler/ARC-AMENDMENT.md',
    'talma_compiler/ARC-PROPOSAL.md',
    'talma_d1/FREEZE_READINESS.md',
    'talma_d1/PROPOSAL.md',
    'talma_d1/frozen.clif',
    'talma_h1',
    'talma_h1/FREEZE_READINESS.md',
    'talma_h1/PROPOSAL.md',
    'talma_h1/check-step.sh',
    'talma_h1/frozen.clif',
    'talma_l1/FREEZE_READINESS.md',
    'talma_l1/PROPOSAL.md',
    'talma_prereqs/ARC-CLOSURE.md',
    'talma_r10/FREEZE_READINESS.md',
    'talma_r10/PROPOSAL.md',
    'talma_r8/RESULTS.md',
    'talma_surface/SURFACE-DECISION.md',
    'talma_x1/FREEZE_READINESS.md',
    'talma_x1/PROPOSAL.md',
    'talma_x2/FREEZE_READINESS.md',
    'talma_x2/PROPOSAL.md',
    'talma_x3/FREEZE_READINESS.md',
    'talma_x3/PROPOSAL.md',
    'talma_x3/check-step.sh',
    'talma_x3/frozen.clif',
    'talma_x4/FREEZE_READINESS.md',
    'talma_x4/PROPOSAL.md',
    'talma_x4/check-step.sh',
    'talma_x4/frozen.clif',
    'talma_x5/FREEZE_READINESS.md',
    'talma_x5/PROPOSAL.md',
    'talma_x5/check-step.sh',
    'talma_x5/frozen.clif',
    'talma_x6/FREEZE_READINESS.md',
    'talma_x6/PROPOSAL.md',
    'talma_x6/check-step.sh',
    'talma_x6/frozen.clif',
    'talma_x7/FREEZE_READINESS.md',
    'talma_x7/PROPOSAL.md',
    'talma_x7/check-step.sh',
    'talma_x7/frozen.clif',
)

ARCHIVE_TOKENS = (
    'bash talma_h1/check-step.sh',
    'talma_d1',
    'talma_d1/check-step.sh',
    'talma_h1',
    'talma_h1/check-step.sh',
    'talma_l1',
    'talma_prereqs/',
    'talma_r10',
    'talma_r4',
    'talma_r5',
    'talma_r6',
    'talma_r7',
    'talma_r8',
    'talma_surface',
    'talma_surface/SURFACE-DECISION.md',
    'talma_x1',
    'talma_x2',
    'talma_x3',
    'talma_x3/check-step.sh',
    'talma_x4',
    'talma_x4/check-step.sh',
    'talma_x5',
    'talma_x5/check-step.sh',
    'talma_x6',
    'talma_x6/check-step.sh',
    'talma_x7',
    'talma_x7/check-step.sh',
    '| `docs/AUDITOR_HANDOVER.md` | `docs/history/AUDITOR_HANDOVER.md`',
    '| `docs/AUDITOR_HANDOVER.md` | `docs/history/AUDITOR_HANDOVER.md` (the old path remains as a one-line pointer) |',
    '| `docs/T16A_IMPLEMENTER_PROMPT.md` | `archive/docs/T16A_IMPLEMENTER_PROMPT.md` |',
    '| `docs/journey/` | `docs/history/journey/` |',
    '| `talma_p1/` | `archive/arcs/talma_p1/` |',
    '| `talma_tier1/` | `archive/tiers/talma_tier1/` |',
)

PERFORMANCE_TOKENS = (
    'currently `talma_h1/check-step.sh`',
    'talma_h1/check-step.sh',
    'talma_o6/check-platform.sh',
)

BACKEND_TOKENS = (
    '1230571',
    '1232448',
    '15-minute',
    '20-minute',
    '60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d',
    '85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4',
    'byte-identical to `talma_x6/frozen.clif`',
    'byte-identical to `talma_x7/frozen.clif`',
    'not byte-identical',
    'talma_d1/FREEZE_READINESS.md',
    'talma_d1/PROPOSAL.md',
    'talma_d1/frozen.clif',
    'talma_h1/',
    'talma_h1/FREEZE_READINESS.md',
    'talma_h1/PROPOSAL.md',
    'talma_h1/check-step.sh',
    'talma_h1/frozen.clif',
    'talma_l1/PROPOSAL.md',
    'talma_surface/SURFACE-DECISION.md',
    'talma_x1/PROPOSAL.md',
    'talma_x2/frozen.clif',
    'talma_x3/check-step.sh',
    'talma_x3/frozen.clif',
    'talma_x4/check-step.sh',
    'talma_x4/frozen.clif',
    'talma_x5/FREEZE_READINESS.md',
    'talma_x5/PROPOSAL.md',
    'talma_x5/check-step.sh',
    'talma_x5/frozen.clif',
    'talma_x6/FREEZE_READINESS.md',
    'talma_x6/PROPOSAL.md',
    'talma_x6/check-step.sh',
    'talma_x6/frozen.clif',
    'talma_x7/FREEZE_READINESS.md',
    'talma_x7/PROPOSAL.md',
    'talma_x7/check-step.sh',
    'talma_x7/frozen.clif',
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
    'bdu',
    'bfd',
    'bgrep',
    'bjq',
    'closed through `talma_x7`',
    'collection failure channel',
    'item 4',
    'item 5',
    'keep s-expressions for the first tools',
    'named-tool-need rule',
    'phase-2 order',
    'refinement types',
    'talma_compiler/ARC-AMENDMENT.md',
    'talma_compiler/ARC-CLOSURE.md',
    'talma_compiler/ARC-PROPOSAL.md',
    'talma_d1',
    'talma_h1',
    'talma_h1/FREEZE_READINESS.md',
    'talma_h1/PROPOSAL.md',
    'talma_l1',
    'talma_r10',
    'talma_r2',
    'talma_r4',
    'talma_r5',
    'talma_r6',
    'talma_r7',
    'talma_r8',
    'talma_r9',
    'talma_surface/SURFACE-DECISION.md',
    'talma_x1',
    'talma_x2',
    'talma_x2/FREEZE_READINESS.md',
    'talma_x2/PROPOSAL.md',
    'talma_x3',
    'talma_x3/FREEZE_READINESS.md',
    'talma_x3/PROPOSAL.md',
    'talma_x4',
    'talma_x4/FREEZE_READINESS.md',
    'talma_x4/PROPOSAL.md',
    'talma_x5',
    'talma_x5/FREEZE_READINESS.md',
    'talma_x5/PROPOSAL.md',
    'talma_x6',
    'talma_x6/FREEZE_READINESS.md',
    'talma_x6/PROPOSAL.md',
    'talma_x7',
    'talma_x7/FREEZE_READINESS.md',
    'talma_x7/PROPOSAL.md',
    'typeclasses',
)

README_NEGATIVE_TOKENS = (
    "talma_x7/frozen.clif M8.o",
    "talma_d1/frozen.clif M8.o",
)

FORBIDDEN_ROLE_TOKENS = re.compile(
    r"architect|implementer|auditor|orchestrator|authorized|autonomous|"
    r"run id|workflow run|stop threshold|stop condition|budget|goal list",
    re.IGNORECASE,
)
FORBIDDEN_ROLE_EXCLUSIONS = re.compile(
    r"AUDITOR_HANDOVER\.md|IMPLEMENTER_PROMPT\.md"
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
    for token in tokens:
        if token not in text:
            fail(f"{label} missing required token: {token}")


def check_forbidden_role_tokens(docs):
    for rel, text in docs:
        for lineno, line in enumerate(text.splitlines(), 1):
            if FORBIDDEN_ROLE_TOKENS.search(line) and not FORBIDDEN_ROLE_EXCLUSIONS.search(line):
                fail(
                    f"{rel}:{lineno} carries forbidden role/process/run-id/"
                    "budget/goal/stop-boundary token"
                )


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
    if "skip" not in plan.lower():
        fail("docs/TOOL_LANGUAGE_PLAN.md missing case-insensitive skip statement")
    check_forbidden_role_tokens(
        [
            ("README.md", read(root, "README.md")),
            ("BENCHMARKS.md", benchmarks),
            ("archive/README.md", archive),
            ("docs/PERFORMANCE_DISCIPLINE.md", performance),
            ("docs/BACKEND_ASSEMBLER_NOTE.md", backend),
            ("docs/TOOL_LANGUAGE_PLAN.md", plan),
        ]
    )

    print(
        "DOCS POLICY OK: "
        f"README sections={sections} tokens={len(README_TOKENS)} "
        f"BENCHMARKS tokens={len(BENCHMARK_TOKENS)} "
        f"archive tokens={len(ARCHIVE_TOKENS)} "
        f"performance tokens={len(PERFORMANCE_TOKENS)} "
        f"backend tokens={len(BACKEND_TOKENS)} "
        f"plan tokens={len(PLAN_TOKENS)}"
    )


if __name__ == "__main__":
    main()
