#!/usr/bin/env python3
"""Static bottleneck-stage policy checker for the talma_k6 tier.

Checks current/BOTTLENECK_RESULTS.md, arcs/closure/ARC-CLOSURE.md, the seven
target findings rows, resolved closure row F079, their carried dispositions, the frozen record hashes,
the measurement fields, and the no-timing-threshold and no-phase-2-tool rules.
Reads only static files; performs no timing and no writes.
"""

import argparse
import hashlib
import pathlib
import re
import sys

TARGET_IDS = ("F004", "F008", "F011", "F029", "F035", "F072", "F074")
INVENTORY_IDS = (
    "F020", "F027", "F043", "F045", "F046", "F049", "F065", "F066", "F070",
    "F004", "F008", "F011", "F029", "F035", "F037", "F051", "F072", "F074",
    "F013", "F061", "F069", "F077",
)
CLOSURE_IDS = INVENTORY_IDS + ("F078", "F079")

FROZEN_RECORD_HASHES = {
    "arcs/closure/ARC-PROPOSAL.md": "3f98a657601d7d3051f2a004507555c41cad8b7ccea368b7d52e1c72612cff35",
    "arcs/closure/ARC-AMENDMENT.md": "8da9be3b5810c97dd612a0ec8127f767b4030b5c029828f8f3ebfd05f00879a8",
    "benchmarks/workloads/RESULTS.md": "10240e074d43dfe69503d957e55c0a28915c2c01b3cf6e1eaa6b3261e3256d7e",
    "benchmarks/workloads/dir_walk/dir_walk.talma": "03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7",
    "benchmarks/compiler/RESULTS.md": "4053e87d97bef6d9d24f1ada7e83c451981a4293b6ef0bdf82e3a482b67c793b",
}

CARRIED_DISPOSITIONS = {
    "F004": "deferred; owned by `talma_r5` measurement against B-tree/CHAMP; AVL retained",
    "F008": "carried/documented; one 48-byte `Stat` cell per call; no non-allocating carrier in this arc",
    "F011": "open; `talma_r5` re-probes chosen map/set shapes and `talma_r8` re-probes generic/JSON shapes; non-fire records mechanism, owner, trigger; no reuse claim without measured evidence",
    "F029": "carried/documented; `talma_r1` registry records one-cell `Stat` and single-threaded scratch; item 6 threads must revisit",
    "F035": "carried; no formatting trap or emission change; `talma_r4` failure channel does not silently change s4 builtins",
    "F072": "carried; `check` timeout 20 minutes and `platform-arm64` timeout 15 minutes; measured spread `9m20s`-`14m20s` plus x6 `9m20s`/`9m52s`/`13m24s` and post-merge `12m44s`/`13m31s`; `14m00s` warning reference; correctness-only, no timing assertion",
    "F074": "derived `O(M^2)` graph and `O(N)` lookup/rewrite bounds; no throughput claim; 18 modules bound `18^2 = 324` per full scan",
}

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
BOTTLENECK_FIELDS = (
    "Disposition class:",
    "Command:",
    "Instrument:",
    "Caps:",
    "Variance:",
    "Instrument limits:",
    "Owner:",
    "Trigger:",
    "Reopen condition:",
    "Falsifier:",
    "Smallest counterexample check:",
)
BOTTLENECK_TOKENS = (
    "current/frozen.clif", "1277522",
    "4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8",
    "no phase-2 tool benchmark", "no timing threshold",
    "MFL 1 1 0", "MFL 1108 1108 0", "MFL 4 4 0", "MFL 3 2 1",
    "F079", "closure:3", "MFL 3 3 0", "40 bytes", "open",
    "before-failing", "after-passing", "fire-on-fault",
    "0 0 0 0", "1701.0", "R5-CANON", "602 s", "111 s",
    "O(M^2)", "O(N)", "smallest counterexample check",
    "talma_k16", "F079", "closure:3", "MFL 3 3 0", "MALLOC == FREE",
    "LIVE == 0", "MALLOC > 0", "byte-identical output", "K16b",
    "current/test/f079_buffer_rebuild_drop.talma",
    "current/test/f079_buffer_rebuild_control.talma",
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
    "copy identity 20/20", "copy identity 42/42", "seed delta 0",
    "1277522", "4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8",
    "current/BOTTLENECK_RESULTS.md", "rows=79", "prereqs=51",
    "compiler=25", "closure=3", "no phase-2 tool benchmark",
    "no timing threshold", "0 (derived)", "instrument limits", "falsifier",
    "smallest counterexample check", "F079", "closure:3", "MFL 3 2 1",
    "MFL 3 3 0", "definitely lost: 40 bytes in 1 blocks", "open",
    "before-failing", "after-passing", "fire-on-fault",
)

REGISTER_COLUMNS = (
    "id", "kind", "owner", "reproducer or pointer", "trigger", "status",
    "closure criterion", "source", "carried disposition",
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
    print(f"BOTTLENECK POLICY FAIL: {message}")
    sys.exit(1)


def read(root, rel):
    try:
        return (root / rel).read_text(encoding="utf-8")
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


def check_finding_section(section_text, rid):
    for field in BOTTLENECK_FIELDS:
        if field not in section_text:
            fail(f"BOTTLENECK_RESULTS.md {rid} section missing field: {field}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()

    for rel, expected in FROZEN_RECORD_HASHES.items():
        try:
            data = (root / rel).read_bytes()
        except OSError as exc:
            fail(f"cannot read frozen record {rel}: {exc}")
        got = hashlib.sha256(data).hexdigest()
        if got != expected:
            fail(f"frozen record {rel} changed: sha256 {got} expected {expected}")

    bottleneck = read(root, "current/BOTTLENECK_RESULTS.md")
    for section in BOTTLENECK_SECTIONS:
        count = bottleneck.count(section + "\n")
        if count != 1:
            fail(f"BOTTLENECK_RESULTS.md section {section} count is {count} expected 1")
    require_tokens("current/BOTTLENECK_RESULTS.md", bottleneck, BOTTLENECK_TOKENS)
    if "## Conditions" not in bottleneck:
        fail("BOTTLENECK_RESULTS.md missing Conditions section")
    conditions = bottleneck.split("## Conditions", 1)[1].split("\n## ", 1)[0]
    for field in ("caps", "variance", "Instrument limits"):
        if field not in conditions:
            fail(f"BOTTLENECK_RESULTS.md Conditions missing: {field}")
    sections = re.split(r"(?m)^## ", bottleneck)
    for rid in TARGET_IDS:
        if f"| `{rid}` |" not in bottleneck:
            fail(f"BOTTLENECK_RESULTS.md missing at-a-glance row {rid}")
        matches = [
            part for part in sections
            if part.startswith(rid + " ") or part.startswith(rid + "\n")
        ]
        if len(matches) != 1:
            fail(f"BOTTLENECK_RESULTS.md finding section {rid} count is {len(matches)} expected 1")
        check_finding_section(matches[0], rid)
    if "No phase-2 tool benchmark is claimed" not in bottleneck:
        fail("BOTTLENECK_RESULTS.md missing no-phase-2-tool claim statement")
    if "No timing threshold" not in bottleneck and "no timing threshold" not in bottleneck:
        fail("BOTTLENECK_RESULTS.md missing no-timing-threshold statement")
    if re.search(r"\b(?:phase-2 tool benchmark)\b(?! is claimed)", bottleneck, re.IGNORECASE):
        # The only allowed occurrences are negated non-claims.
        for line in bottleneck.splitlines():
            if re.search(r"phase-2 tool", line, re.IGNORECASE):
                if not re.search(r"\bno\b|\bnot\b|non-claims", line, re.IGNORECASE):
                    fail(f"BOTTLENECK_RESULTS.md carries a phase-2 tool claim: {line[:80]}")

    closure = read(root, "arcs/closure/ARC-CLOSURE.md")
    for section in CLOSURE_SECTIONS:
        count = closure.count(section + "\n")
        if count != 1:
            fail(f"ARC-CLOSURE.md section {section} count is {count} expected 1")
    require_tokens("arcs/closure/ARC-CLOSURE.md", closure, CLOSURE_TOKENS)
    for rid in INVENTORY_IDS + ("F077", "F078"):
        row_lines = [
            line for line in closure.splitlines()
            if line.startswith(f"| `{rid}` |")
        ]
        if not row_lines:
            fail(f"ARC-CLOSURE.md missing disposition row {rid}")
        if "| resolved |" not in row_lines[0]:
            fail(f"ARC-CLOSURE.md disposition row {rid} is not resolved")
    f079_rows = [
        line for line in closure.splitlines()
        if line.startswith("| `F079` |")
    ]
    if not f079_rows:
        fail("ARC-CLOSURE.md missing closure row F079")
    if "| resolved |" not in f079_rows[0]:
        fail("ARC-CLOSURE.md disposition row F079 is not resolved")
    for line in closure.splitlines():
        if re.search(r"phase-2 tool", line, re.IGNORECASE):
            if not re.search(r"\bno\b|\bnot\b|non-claims", line, re.IGNORECASE):
                fail(f"ARC-CLOSURE.md carries a phase-2 tool claim: {line[:80]}")

    for rel, text in (
        ("current/BOTTLENECK_RESULTS.md", bottleneck),
        ("arcs/closure/ARC-CLOSURE.md", closure),
    ):
        for pattern in TIMING_PATTERNS:
            if pattern.search(text):
                fail(f"{rel} carries a numeric timing threshold or pass/fail timing rule")

    findings = read(root, "docs/FINDINGS.md")
    rows = parse_register(findings)
    if len(rows) != 79:
        fail(f"docs/FINDINGS.md row count is {len(rows)} expected 79")
    by_id = {row["id"]: row for row in rows}
    for rid in TARGET_IDS:
        row = by_id.get(rid)
        if row is None:
            fail(f"docs/FINDINGS.md missing target row {rid}")
        if row["status"] != "resolved":
            fail(f"{rid} status is {row['status']} expected resolved")
        if row["carried disposition"] != CARRIED_DISPOSITIONS[rid]:
            fail(f"{rid} carried disposition changed")
        for field in ("owner", "reproducer or pointer", "trigger", "closure criterion"):
            if not row[field]:
                fail(f"{rid} has empty {field}")
        for token in (
            "current/BOTTLENECK_RESULTS.md",
            "arcs/closure/ARC-CLOSURE.md",
            "reopen",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing {token}")
    f079 = by_id.get("F079")
    if f079 is None:
        fail("docs/FINDINGS.md missing open tracking row F079")
    for field in ("owner", "reproducer or pointer", "trigger", "status", "closure criterion", "carried disposition"):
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
            fail(f"F079 closure criterion missing {token}")

    print(
        "BOTTLENECK POLICY OK: "
        f"findings={len(TARGET_IDS)} inventory={len(CLOSURE_IDS)} open=1 "
        f"bottleneck_sections={len(BOTTLENECK_SECTIONS)} "
        f"closure_sections={len(CLOSURE_SECTIONS)} "
        f"frozen_records={len(FROZEN_RECORD_HASHES)}"
    )


if __name__ == "__main__":
    main()
