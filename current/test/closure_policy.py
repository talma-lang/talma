#!/usr/bin/env python3
"""Static closure-arc policy checker for the talma_k5 tier.

Checks the closure arc proposal, the talma_k5 amendment, the tracked findings
rows including F078 and resolved closure row F079, the frozen records unchanged, and the current tier freeze
record for copy identity, retirement evidence, compiler-buffer bound, F078
evidence, the talma_k6 deferral, and the no-timing-threshold rule.
"""

import argparse
import pathlib
import re
import sys

PROPOSAL_SECTIONS = (
    "# Closure arc proposal: leak and bottleneck closures",
    "## Objective and authority",
    "## Current-baseline facts",
    "## Stage plan",
    "## Carried row inventory",
    "## Closure evidence rules",
    "## Compiler benchmark margin and CI timing rule",
    "## Non-claims",
    "## Falsifiers",
)

INVENTORY_IDS = (
    "F020", "F027", "F043", "F045", "F046", "F049", "F065", "F066", "F070",
    "F004", "F008", "F011", "F029", "F035", "F037", "F051", "F072", "F074",
    "F013", "F061", "F069", "F077",
)

AMENDMENT_SECTIONS = (
    "# Closure arc amendment: talma_k5 compiler RC/drop-placement closure",
    "## Stage split",
    "## Verified stop facts and mechanism",
    "## Frozen record preservation",
    "## talma_k6 resumed scope",
    "## Non-claims and falsifiers",
)

AMENDMENT_TOKENS = (
    "talma_k5", "talma_k6", "ARC-PROPOSAL.md", "unchanged", "22",
    "F078", "closure:2", "F008", "F029", "documented", "one-cell", "Stat",
    "MFL 1 0 1", "MFL 1 1 0", "MFL 1108 45 1063", "MFL 1108 1108 0",
    "MFL 4180 4180 0", "MFL 16468 16468 0",
    "48 bytes in 1 blocks", "51,024 bytes in 1,063 blocks",
    "146 errors from 146 contexts",
    "benchmarks/workloads/RESULTS.md",
    "benchmarks/workloads/dir_walk/dir_walk.talma",
    "benchmarks/compiler/RESULTS.md",
    "BOTTLENECK_RESULTS.md", "ARC-CLOSURE.md",
    "before-failing", "after-passing", "fire-on-fault",
    "interposer", "Valgrind", "10%", "no timing threshold",
)

FROZEN_RECORD_HASHES = {
    "arcs/closure/ARC-PROPOSAL.md": "3f98a657601d7d3051f2a004507555c41cad8b7ccea368b7d52e1c72612cff35",
    "benchmarks/workloads/RESULTS.md": "10240e074d43dfe69503d957e55c0a28915c2c01b3cf6e1eaa6b3261e3256d7e",
    "benchmarks/workloads/dir_walk/dir_walk.talma": "03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7",
    "benchmarks/compiler/RESULTS.md": "4053e87d97bef6d9d24f1ada7e83c451981a4293b6ef0bdf82e3a482b67c793b",
}
AMENDMENT_HASH = "8da9be3b5810c97dd612a0ec8127f767b4030b5c029828f8f3ebfd05f00879a8"

BOTTLENECK_SECTIONS = (
    "# Bottleneck measurement and closure record",
    "## At a glance",
    "## Conditions",
    "## F004 map and set shapes",
    "## F008 one-cell `Stat` allocation",
    "## F011 `Array`/`Buffer` reuse non-fire",
    "## F029 one-cell `Stat` and single-threaded scratch",
    "## F035 A6/A7 helper overhead",
    "## F072 CI duration",
    "## F074 loader scaling",
    "## Non-claims",
)
BOTTLENECK_TOKENS = (
    "current/frozen.clif", "1277522",
    "4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8",
    "instrument", "caps", "variance", "instrument limits", "owner",
    "trigger", "reopen", "falsifier", "smallest counterexample check",
    "no phase-2 tool benchmark", "no timing threshold",
    "MFL 1 1 0", "MFL 1108 1108 0", "MFL 4 4 0", "MFL 3 2 1",
    "F079", "closure:3", "MFL 3 3 0", "40 bytes", "open",
    "before-failing", "after-passing", "fire-on-fault",
    "0 0 0 0", "1701.0", "R5-CANON", "-16.26%", "-23.74%",
    "-15.87%", "-15.34%", "+37.60%", "+52.74%", "602 s", "111 s",
    "O(M^2)", "O(N)", "0.096290", "0.094073", "0.096337",
)
CLOSURE_SECTIONS = (
    "# Closure arc closure record: leak and bottleneck closures",
    "## Status and scope",
    "## Delivered tiers",
    "## Baseline and seed chain",
    "## Carried closure-arc row disposition",
    "## Findings register mapping summary",
    "## Bottleneck stage detail",
    "## Frozen records",
    "## Compiler benchmark delta history",
    "## CI timing summary",
    "## Closure criteria",
    "## Falsifier",
    "## Non-claims",
)
CLOSURE_TOKENS = (
    "talma_k1", "talma_k2", "talma_k3", "talma_k4", "talma_k5", "talma_k6",
    "1232448", "85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4",
    "1266105", "38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27",
    "1275431", "b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60",
    "1277522", "4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8",
    "copy identity 20/20", "copy identity 42/42", "seed delta 0",
    "3f98a657601d7d3051f2a004507555c41cad8b7ccea368b7d52e1c72612cff35",
    "8da9be3b5810c97dd612a0ec8127f767b4030b5c029828f8f3ebfd05f00879a8",
    "10240e074d43dfe69503d957e55c0a28915c2c01b3cf6e1eaa6b3261e3256d7e",
    "03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7",
    "4053e87d97bef6d9d24f1ada7e83c451981a4293b6ef0bdf82e3a482b67c793b",
    "current/BOTTLENECK_RESULTS.md", "rows=79", "prereqs=51",
    "compiler=25", "closure=3", "no phase-2 tool",
    "no timing threshold", "0 (derived)",
    "instrument limits", "falsifier", "smallest counterexample check",
    "F079", "closure:3", "MFL 3 2 1", "MFL 3 3 0",
    "definitely lost: 40 bytes in 1 blocks", "open",
    "before-failing", "after-passing", "fire-on-fault",
)


PROPOSAL_TOKENS = (
    "talma_k1", "talma_k2", "talma_k3", "talma_k4", "talma_k5",
    "closure criterion", "before-failing", "after-passing", "fire-on-fault",
    "interposer", "Valgrind", "host skips named", "No carried row is deleted",
    "no performance claim", "no runtime benchmark row",
    "not a phase-2 tool benchmark", "10%", "16-minute", "12-minute",
    "CHAMP", "exit 136", "MFL 17 14 3", "champ_map_draft.talma",
    "bufGrow", "listGrow", "geometric", "process-lifetime", "151192",
    "114703032", "3668348", "3668293", "632428", "1232448",
    "benchmarks/compiler/RESULTS.md", "current/FREEZE_READINESS.md", "Falsifiers",
)

REGISTER_COLUMNS = (
    "id", "kind", "owner", "reproducer or pointer", "trigger", "status",
    "closure criterion", "source", "carried disposition",
)

FREEZE_TOKENS = (
    "talma_k2", "tiers/talma_k1/", "1266105",
    "38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27",
    "copy identity 20/20", "seed delta 0", "tiers/talma_h3/", "29",
    "30 files", "35 files", "no compiler source", "compiler benchmark",
    "parent-versus-child delta", "10%", "(measured)", "(derived)",
    "(hypothesis)", "falsifier", "before-failing", "after-passing",
    "fire-on-fault", "Valgrind", "valgrind-3.28.1", "MALLOC == FREE",
    "LIVE == 0", "MALLOC > 0", "MFL 5 1 4", "MFL 1 0 1", "MFL 17 1 16",
    "MFL 17 17 0", "current/COMPILER_BENCHMARK.md",
    "tiers/talma_k1/frozen.clif", "F020", "F027", "F045", "F065",
    "K1a", "K1b", "K1c", "K1d", "K1e", "K1f",
    "K2a", "K2b", "K2c", "K2d", "K2e", "K2f",
    "K3a", "K3b", "K3c", "K3d", "K3e", "K3f",
    "talma_k3", "tiers/talma_k2/", "1275431",
    "b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60",
    "copy identity 35/35", "39 files", "57", "tiers/talma_k2/frozen.clif",
    "F069", "F077", "F013", "F061", "MFL 2 2 0", "MFL 1 1 0", "MFL 3 0 3",
    "champ_map.talma", "exit 136", "champ_collision_trap.talma",
    "MFL 17 14 3", "champ_map_draft.talma", "non-shipped",
    "arcs/prereqs/lib/std/pre/champ_map.talma", "collections/lib",
    "-I arcs/prereqs/lib -I collections/lib -I stdlib/lib",
    "151192", "114703032", "3668348", "3668293", "632428", "1232448",
    "bufGrow", "listGrow", "geometric", "process-lifetime",
    "benchmarks/compiler/RESULTS.md", "reopen", "pinned k1", "30/30",
    "DOCS POLICY OK", "CLOSURE POLICY OK", "ROOT HYGIENE OK",
    "no performance claim",
    "talma_k4", "tiers/talma_k3/", "benchmarks/workloads/",
    "benchmarks/workloads/README.md", "benchmarks/workloads/RESULTS.md",
    "benchmarks/workloads/run.sh", "current/test/workload_benchmark_policy.py",
    "F037", "F051", "K4a", "K4b", "K4c", "K4d",
    "copy identity 39/39", "40 files", "58", "pre-tool",
    "no timing threshold", "no phase-2 tool claim",
    "benchmarks/compiler/RESULTS.md",
    "talma_k5", "tiers/talma_k4/", "copy identity 40/40", "42 files",
    "59 previous retained tiers", "1277522",
    "4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8",
    "tiers/talma_k4/frozen.clif", "F078", "closure:2", "talma_k6",
    "borrow.talma", "MFL 1 0 1", "MFL 1 1 0",
    "MFL 1108 45 1063", "MFL 1108 1108 0", "MFL 4180 4180 0",
    "MFL 16468 16468 0", "48 bytes in 1 blocks",
    "51,024 bytes in 1,063 blocks", "146 errors from 146 contexts",
    "ARC-AMENDMENT.md", "K5a", "K5b", "K5c", "BOTTLENECK_RESULTS.md",
    "ARC-CLOSURE.md",
    "K6a", "K6b", "K6c", "K6d", "BOTTLENECK POLICY OK",
    "tiers/talma_k5/", "tiers/talma_k5/frozen.clif",
    "60 previous retained tiers", "44 files", "copy identity 42/42",
    "current/test/bottleneck_policy.py",
    "F004", "F008", "F011", "F029", "F035", "F072", "F074",
    "F079", "closure:3", "MFL 3 2 1", "MFL 3 3 0",
    "definitely lost: 40 bytes in 1 blocks", "open",
    "before-failing", "after-passing", "fire-on-fault",
)

TIMING_PATTERNS = (
    re.compile(
        r"(?i)\b(?:timing|wall-clock|wall clock)\s+(?:threshold|pass/fail)"
        r"\s*(?:is|:)\s*\d"
    ),
    re.compile(r"(?i)\b(?:pass|fail)\s+(?:if|when)\b"),
    re.compile(
        r"(?i)\b(?:must|required|threshold|limit)\b[^\n]{0,40}"
        r"\b\d+(?:\.\d+)?\s*(?:s|ms|seconds|%)\b"
    ),
)


def fail(message):
    print(f"CLOSURE POLICY FAIL: {message}")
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


def parse_register(text):
    lines = text.splitlines()
    header = None
    header_index = None
    for index, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(column in cells for column in REGISTER_COLUMNS):
            header = cells
            header_index = index
            break
    if header is None:
        fail("docs/FINDINGS.md missing register header")
    rows = []
    for line in lines[header_index + 2:]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != len(header):
            fail("docs/FINDINGS.md row cell count differs from header")
        rows.append(dict(zip(header, cells)))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()

    proposal = read(root, "arcs/closure/ARC-PROPOSAL.md")
    import hashlib
    for rel, expected in FROZEN_RECORD_HASHES.items():
        try:
            data = (root / rel).read_bytes()
        except OSError as exc:
            fail(f"cannot read frozen record {rel}: {exc}")
        got = hashlib.sha256(data).hexdigest()
        if got != expected:
            fail(f"frozen record {rel} changed: sha256 {got} expected {expected}")
    try:
        amendment_bytes = (root / "arcs/closure/ARC-AMENDMENT.md").read_bytes()
    except OSError as exc:
        fail(f"cannot read frozen record arcs/closure/ARC-AMENDMENT.md: {exc}")
    amendment_sha = hashlib.sha256(amendment_bytes).hexdigest()
    if amendment_sha != AMENDMENT_HASH:
        fail(
            "frozen record arcs/closure/ARC-AMENDMENT.md changed: sha256 "
            f"{amendment_sha} expected {AMENDMENT_HASH}"
        )
    for section in PROPOSAL_SECTIONS:
        count = proposal.count(section + "\n")
        if count != 1:
            fail(f"closure proposal section {section} count is {count} expected 1")
    for rid in INVENTORY_IDS:
        if f"| {rid} |" not in proposal:
            fail(f"closure proposal inventory missing row {rid}")
    require_tokens("arcs/closure/ARC-PROPOSAL.md", proposal, PROPOSAL_TOKENS)

    amendment = read(root, "arcs/closure/ARC-AMENDMENT.md")
    for section in AMENDMENT_SECTIONS:
        count = amendment.count(section + "\n")
        if count != 1:
            fail(f"closure amendment section {section} count is {count} expected 1")
    require_tokens("arcs/closure/ARC-AMENDMENT.md", amendment, AMENDMENT_TOKENS)

    findings = read(root, "docs/FINDINGS.md")
    if "closure:<n>" not in findings:
        fail("docs/FINDINGS.md header missing closure:<n> source grammar")
    rows = parse_register(findings)
    by_id = {row["id"]: row for row in rows}
    if len(rows) != 79:
        fail(f"docs/FINDINGS.md row count is {len(rows)} expected 79")
    for number in range(1, 80):
        rid = f"F{number:03d}"
        if rid not in by_id:
            fail(f"docs/FINDINGS.md missing row {rid}")
    f077 = by_id.get("F077")
    if f077 is None:
        fail("docs/FINDINGS.md missing F077")
    for field in ("owner", "reproducer or pointer", "trigger", "status", "closure criterion", "source"):
        if not f077[field]:
            fail(f"F077 has empty {field}")
    if f077["kind"] != "correctness":
        fail(f"F077 kind is {f077['kind']} expected correctness")
    if f077["owner"] != "compiler/tuple lowering tier":
        fail(f"F077 owner is {f077['owner']}")
    if f077["status"] != "resolved":
        fail(f"F077 status is {f077['status']} expected resolved")
    if f077["source"] != "closure:1":
        fail(f"F077 source is {f077['source']} expected closure:1")
    for token in (
        "tiers/talma_m3/FREEZE_READINESS.md", "tuple", "before-failing",
        "after-passing", "fire-on-fault", "F013", "F061", "K3c", "K3d",
        "current/FREEZE_READINESS.md", "current/COMPILER_BENCHMARK.md",
        "current/test/f077_tuple_no_malloc.talma",
    ):
        if token not in f077["reproducer or pointer"] + " " + f077["closure criterion"]:
            fail(f"F077 missing required token: {token}")
    f078 = by_id.get("F078")
    if f078 is None:
        fail("docs/FINDINGS.md missing F078")
    for field in ("owner", "reproducer or pointer", "trigger", "status", "closure criterion", "source"):
        if not f078[field]:
            fail(f"F078 has empty {field}")
    if f078["kind"] != "leak":
        fail(f"F078 kind is {f078['kind']} expected leak")
    if f078["owner"] != "compiler RC/drop-placement tier":
        fail(f"F078 owner is {f078['owner']}")
    if f078["status"] != "resolved":
        fail(f"F078 status is {f078['status']} expected resolved")
    if f078["source"] != "closure:2":
        fail(f"F078 source is {f078['source']} expected closure:2")
    for token in (
        "current/test/f078_stat_binding_drop.talma",
        "current/test/f078_nested_let_control.talma",
        "benchmarks/workloads/dir_walk/dir_walk.talma",
        "tiers/talma_k4/frozen.clif", "MFL 1 0 1", "MFL 1 1 0",
        "MFL 1108 45 1063", "MFL 1108 1108 0", "MFL 4180 4180 0",
        "MFL 16468 16468 0", "MALLOC == FREE", "LIVE == 0", "MALLOC > 0",
        "Valgrind", "48 bytes in 1 blocks", "51,024 bytes in 1,063 blocks",
        "146 errors from 146 contexts", "K5a", "K5b", "K5c", "10%",
        "talma_k6", "F008", "F029",
    ):
        if token not in f078["closure criterion"]:
            fail(f"F078 closure criterion missing token: {token}")
    f079 = by_id.get("F079")
    if f079 is None:
        fail("docs/FINDINGS.md missing F079")
    for field in ("owner", "reproducer or pointer", "trigger", "status", "closure criterion", "source"):
        if not f079[field]:
            fail(f"F079 has empty {field}")
    if f079["kind"] != "leak":
        fail(f"F079 kind is {f079['kind']} expected leak")
    if f079["owner"] != "compiler/RC ownership tier":
        fail(f"F079 owner is {f079['owner']}")
    if f079["status"] != "resolved":
        fail(f"F079 status is {f079['status']} expected resolved")
    if f079["source"] != "closure:3":
        fail(f"F079 source is {f079['source']} expected closure:3")
    for token in (
        "tiers/talma_r8/test/reuse/reuse_buffer_nofire.talma",
        "tiers/talma_r8/RESULTS.md", "tiers/talma_r8/FREEZE_READINESS.md",
        "current/test/f079_buffer_rebuild_drop.talma",
        "current/test/f079_buffer_rebuild_control.talma",
        "talma_k16", "before-failing", "MFL 3 2 1",
        "definitely lost: 40 bytes in 1 blocks", "Valgrind",
        "after-passing", "MALLOC == FREE", "LIVE == 0", "MALLOC > 0",
        "Valgrind clean", "MFL 3 3 0", "byte-identical output",
        "fire-on-fault", "K16b", "falsifier",
        "current/BOTTLENECK_RESULTS.md", "current/FREEZE_READINESS.md",
        "arcs/closure/ARC-CLOSURE.md",
    ):
        if token not in f079["closure criterion"]:
            fail(f"F079 closure criterion missing token: {token}")
    for rid in ("F008", "F029"):
        row = by_id[rid]
        if row["status"] != "resolved":
            fail(f"{rid} status is {row['status']} expected resolved")
    for rid in ("F043", "F046", "F066"):
        row = by_id[rid]
        if row["status"] != "resolved":
            fail(f"{rid} status is {row['status']} expected resolved")
        for token in (
            "current/FREEZE_READINESS.md", "arcs/closure/ARC-PROPOSAL.md",
            "exit 136", "champ_map.talma",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
    for rid in ("F049", "F070"):
        row = by_id[rid]
        if row["status"] != "carried":
            fail(f"{rid} status is {row['status']} expected carried")
        if not row["carried disposition"].startswith(
            "carried open debt for the long-lived cleanup objective"
        ):
            fail(f"{rid} carried disposition missing carried open debt prefix")
        for token in (
            "benchmarks/compiler/RESULTS.md", "current/FREEZE_READINESS.md",
            "arcs/closure/ARC-PROPOSAL.md", "151192", "114703032", "Reopen",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
    for rid in ("F037", "F051"):
        row = by_id[rid]
        if row["status"] != "resolved":
            fail(f"{rid} status is {row['status']} expected resolved")
        for token in (
            "current/FREEZE_READINESS.md", "benchmarks/workloads/README.md",
            "benchmarks/workloads/RESULTS.md", "benchmarks/workloads/run.sh",
            "benchmarks/workloads/literal_search/", "benchmarks/workloads/dir_walk/",
            "benchmarks/workloads/json_filter/", "benchmarks/workloads/expr_interp/",
            "benchmarks/workloads/sort_map/", "K4b", "K4c", "talma_k6",
            "arcs/closure/ARC-AMENDMENT.md", "not closed in `talma_k5`",
            "F008", "F029", "documented",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")

    bottleneck = read(root, "current/BOTTLENECK_RESULTS.md")
    for section in BOTTLENECK_SECTIONS:
        count = bottleneck.count(section + "\n")
        if count != 1:
            fail(f"bottleneck record section {section} count is {count} expected 1")
    require_tokens("current/BOTTLENECK_RESULTS.md", bottleneck, BOTTLENECK_TOKENS)
    for rid in ("F004", "F008", "F011", "F029", "F035", "F072", "F074"):
        if f"## {rid}" not in bottleneck:
            fail(f"bottleneck record missing finding section {rid}")
        if f"| `{rid}` |" not in bottleneck:
            fail(f"bottleneck record missing at-a-glance row {rid}")
    closure = read(root, "arcs/closure/ARC-CLOSURE.md")
    for section in CLOSURE_SECTIONS:
        count = closure.count(section + "\n")
        if count != 1:
            fail(f"closure record section {section} count is {count} expected 1")
    require_tokens("arcs/closure/ARC-CLOSURE.md", closure, CLOSURE_TOKENS)
    for rid in INVENTORY_IDS + ("F077", "F078"):
        row_lines = [
            line for line in closure.splitlines()
            if line.startswith(f"| `{rid}` |")
        ]
        if not row_lines:
            fail(f"closure record missing inventory row {rid}")
        if "| resolved |" not in row_lines[0]:
            fail(f"closure record row {rid} is not resolved")
    f079_rows = [
        line for line in closure.splitlines()
        if line.startswith("| `F079` |")
    ]
    if not f079_rows:
        fail("closure record missing closure row F079")
    if "| resolved |" not in f079_rows[0]:
        fail("closure record row F079 is not resolved")

    freeze = read(root, "current/FREEZE_READINESS.md")
    require_tokens("current/FREEZE_READINESS.md", freeze, FREEZE_TOKENS)
    proposal_text = read(root, "current/PROPOSAL.md")
    for rel, text in (
        ("arcs/closure/ARC-PROPOSAL.md", proposal),
        ("arcs/closure/ARC-AMENDMENT.md", amendment),
        ("current/FREEZE_READINESS.md", freeze),
        ("current/PROPOSAL.md", proposal_text),
        ("current/BOTTLENECK_RESULTS.md", bottleneck),
        ("arcs/closure/ARC-CLOSURE.md", closure),
    ):
        for pattern in TIMING_PATTERNS:
            if pattern.search(text):
                fail(f"{rel} carries a timing threshold or pass/fail timing rule")

    print(
        "CLOSURE POLICY OK: "
        f"proposal_sections={len(PROPOSAL_SECTIONS)} "
        f"amendment_sections={len(AMENDMENT_SECTIONS)} "
        f"inventory_rows={len(INVENTORY_IDS)} "
        f"register_rows={len(rows)} "
        f"proposal_tokens={len(PROPOSAL_TOKENS)} "
        f"amendment_tokens={len(AMENDMENT_TOKENS)} "
        f"frozen_records={len(FROZEN_RECORD_HASHES)} "
        f"freeze_tokens={len(FREEZE_TOKENS)} "
        f"bottleneck_sections={len(BOTTLENECK_SECTIONS)} "
        f"closure_sections={len(CLOSURE_SECTIONS)}"
    )


if __name__ == "__main__":
    main()
