#!/usr/bin/env python3
"""Static policy checker for the talma_k28 buffer release proposal record.

Checks current/BUFFER_RELEASE_PROPOSAL.md for the measured baseline,
complete size-class and caller-symbol attribution partition, ownership
constraints, at least four bounded release candidates with required fields,
T-C3/T-C4 feasibility arithmetic, instrument limits, falsifier, and explicit
decision request. Checks the carried F049/F070 findings rows and the revised
T-C3 target in docs/PERFORMANCE_MILESTONE.md with no active T-C4 row. Rejects a
positive claim that T-C3 or T-C4 is met. Reads only static files; performs no
timing and no writes.
"""

import argparse
import pathlib
import re
import sys

PROPOSAL = "current/BUFFER_RELEASE_PROPOSAL.md"
SECTIONS = (
    "## Baseline and conditions",
    "## Exit-heap attribution",
    "## Ownership constraints",
    "## Release candidate ladder",
    "## T-C3 and T-C4 feasibility arithmetic",
    "## Instrument limits",
    "## Falsifier and decision",
)
EXPECTED_LIVE = 2468593
EXPECTED_LIVE_BYTES = 88862344
EXPECTED_SIZE_CLASSES = 72

REQUIRED_TOKENS = (
    "talma_k18",
    "current/test/heap_attribution.py",
    "copy identity 20/20",
    "1351823",
    "9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc",
    "04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212",
    "32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca",
    "f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3",
    "1350425",
    "e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e",
    "clif_A != clif_B",
    "malloc=2468649",
    "free=56",
    "live=2468593",
    "requested_bytes=88864584",
    "freed_requested_bytes=2240",
    "live_requested_bytes=88862344",
    "malloc=2468649 free=56 live=2468593 requested_bytes=88864584",
    "2246898",
    "91.02%",
    "73323424",
    "82.51%",
    "unknown bucket",
    "0 blocks",
    "Token",
    "Surface",
    "Term",
    "FnSig",
    "FnEntry",
    "DataEntry",
    "DefnEntry",
    "Program",
    "Type",
    "CoreType",
    "CallConv",
    "buf*",
    "list*",
    "source buffer and growth copies",
    "output buffer",
    "borrow-signature masks and entries",
    "reuse/transmute tables",
    "strings/views",
    "other",
    "OWNERSHIP-MODEL.md",
    "§3 rule 10",
    "bufGrow",
    "listGrow",
    "process-lifetime",
    "drop walker",
    "no current root drop path",
    "`free` count cannot exceed `malloc` count",
    "2467593",
    "2467649",
    "3600000",
    "2468649",
    "1..1000",
    "T-C3",
    "T-C4",
    "Neither `T-C3` nor `T-C4` is marked met",
    "libc `malloc`/`free`",
    "requested bytes",
    "return address",
    "inlined",
    "tail-called",
    "ELF",
    "peak RSS",
    "Valgrind",
    "`--leak-check=no`",
    "heaptrack",
    "single-host single-session",
    "no Valgrind",
    "21 errors from 5 contexts",
    "30729 errors from 52 contexts",
    "free old backing blocks in bufGrow and listGrow",
    "release source/output buffers and non-escaped transient builders",
    "releasing compiler root structures through generated drop walkers",
    "explicit process-exit allocation registry or arena release path",
    "Falsifier: a sound instrument run",
    "Falsifier:",
    "Decision request:",
    "revise `T-C4`",
    "authorize a bounded release tier",
    "or (2) record a different explicit resolution",
)

CANDIDATE_LABELS = (
    "Expected blocks released:",
    "Expected bytes released:",
    "Ownership change required:",
    "Risk of use-after-free or double-free:",
    "Self-compile fixed-point risk:",
    "T-C3 feasibility:",
    "T-C4 feasibility:",
    "Falsifier:",
    "Bounded tier fit:",
)

MET_CLAIM_PATTERN = re.compile(
    r"(?i)\bT-C[34]\b[^\n]{0,80}\b(?:is|are|was|were)\s+(?:now\s+)?met\b"
    r"|\bT-C3\s*/\s*T-C4\s+met\b"
)
FINDINGS_COLUMNS = (
    "id", "kind", "owner", "reproducer or pointer", "trigger", "status",
    "closure criterion", "source", "carried disposition",
)
FINDINGS_REQUIRED_TOKENS = (
    "current/BUFFER_RELEASE_PROPOSAL.md",
    "2468649",
    "2468593",
    "88864584",
    "2467593",
    "3600000",
    "instrument limits",
    "falsifier",
    "decision request",
    "T-C3",
    "T-C4",
    "not met",
    "no target is marked met",
    "current/test/multi_compile_driver.talma",
    "current/test/multi_compile.py",
    "current/MULTI_COMPILE_BASELINE.md",
    "replacement `T-C3` steady-state invariant",
    "talma_k20",
    "current/OWNERSHIP_RELEASE.md",
    "2468146",
    "9239",
    "2458907",
    "9180",
    "9183",
    "talma_k23",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/test/k23_heap_classification.py",
    "2469148",
    "81516384",
    "377239",
    "14857960",
    "2091909",
    "66658424",
    "76 retained tiers",
    "78 files",
    "0 changed compiler-source files",
    "unchanged seed",
    "talma_k24",
    "current/OWNERSHIP_RELEASE.md",
    "current/test/k24_release.py",
    "current/test/k24_release_policy.py",
    "2480936",
    "9354",
    "2471582",
    "89288864",
    "7692632",
    "81596232",
    "55 blocks",
    "3080 bytes",
    "0 blocks / 0 bytes",
    "1358090",
    "77 retained tiers",
    "2 changed compiler-source files",
    "candidate 2 slice 2",
    "explicitly deferred",
    "remaining-debt note",
    "candidate 3 root-drop implementation has not started",
    "talma_k25",
    "current/OWNERSHIP_RELEASE.md",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/test/k25_release.py",
    "current/test/k25_release_policy.py",
    "2484236", "11714", "2472522", "89395592", "7771896", "81623696",
    "2353/79024", "2357/79136", "2356/69352",
    "borrow_reuse_tables", "1221/39072", "1131/30184", "1/9768",
    "1223/39136", "1133/30216", "1/9784", "0 blocks / 0 bytes",
    "1359508", "82 files", "78 retained tiers", "2 changed compiler-source files",
    "candidate 2 slice 2", "explicitly deferred",
    "candidate 3 root-drop implementation has not started",
    "no target is marked met",
    "T-C3 is not met",
    "talma_k26",
    "current/OWNERSHIP_RELEASE.md",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/test/k26_release.py",
    "current/test/k26_release_policy.py",
    "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
    "193455/5749512", "7365/2074176", "193544/5742432", "7364/2057792",
    "4/26216", "2/16408", "2/9808", "0 blocks / 0 bytes",
    "1359822", "84 files", "79 retained tiers", "1 changed compiler-source file",
    "candidate 2 slice 2", "explicitly deferred",
    "candidate 3 root-drop implementation has not started",
    "no target is marked met", "T-C3 is not met",
    'talma_k27', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/test/k27_release.py', 'current/test/k27_release_policy.py', '2486446',
    '11738', '2474708', '89470584', '7798448', '81672136', '2485215', '11718', '2473497',
    '89426544', '7798112', '81628432', '19/304', '0/0', '1/16', '0 blocks / 0 bytes',
    '1359982', '86 files', '80 retained tiers', '1 changed compiler-source file',
    'current/lib/cmp/loader.talma',
    '23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7',
    'candidate 2 slice 2', 'explicitly deferred',
    'candidate 3 root-drop implementation has not started', 'no target is marked met',
    'T-C3 is not met',
    'talma_k28',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/test/k28_release.py',
    'current/test/k28_release_policy.py',
    '2486446',
    '11738',
    '2474708',
    '89470584',
    '7798448',
    '81672136',
    '2488148',
    '11777',
    '2476371',
    '89532712',
    '7799496',
    '81733216',
    '37/888',
    '0/0',
    '19/456',
    '18/432',
    '1/24',
    '0 blocks / 0 bytes',
    '1360245',
    '88 files',
    '81 retained tiers',
    '1 changed compiler-source file',
    'current/lib/cmp/loader.talma',
    '399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728',
    'candidate 2 slice 2',
    'explicitly deferred',
    'candidate 3 root-drop implementation has not started',
    'no target is marked met',
    'T-C3 is not met',
)


REPLACEMENT_TARGET = (
    "After one warm-up compile, every subsequent in-process compile of the "
    "fixed input returns live blocks and live requested bytes to the "
    "post-warm-up baseline with zero per-cycle growth; peak requested bytes "
    "return to the post-warm-up value and peak RSS does not grow above the "
    "recorded same-binary control spread; every cycle emits byte-identical "
    "CLIF; no invalid free, double-free, or invalid access occurs in the "
    "multi-compile path; every measured cycle performs positive allocation "
    "(malloc count delta > 0 and requested-byte delta > 0); and persistent "
    "compiler state is enumerated in `current/MULTI_COMPILE_BASELINE.md` and "
    "bounded separately."
)
REVISED_FALSIFIER = (
    "measured live-block or live-requested-byte growth on any post-warm-up cycle, "
    "cycle output differing from cycle 1 or from the production compiler output, "
    "peak requested-byte growth or peak RSS growth above the recorded same-binary control spread, "
    "zero allocation on a measured cycle, free count exceeding malloc count, "
    "invalid free/double-free/invalid access reported, missing persistent-state enumeration, "
    "or a target marked met without the recorded command and conditions under the protocol"
)
OLD_MAGIC_STRINGS = (
    "live at or below 1000",
    "malloc greater than free",
    "at or above 3600000",
)


def fail(message):
    print(f"BUFFER RELEASE POLICY FAIL: {message}")
    sys.exit(1)


def read(root, rel):
    try:
        return (root / rel).read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {rel}: {exc}")


def normalize(text):
    return re.sub(r"\s+", " ", text)


def require_tokens(label, text, tokens):
    norm = normalize(text)
    for token in tokens:
        if normalize(token) not in norm:
            fail(f"{label} missing required token: {token}")


def parse_size_table(text):
    rows = []
    in_table = False
    for line in text.splitlines():
        if line.startswith("| size | blocks | bytes |"):
            in_table = True
            continue
        if not in_table:
            continue
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 5:
            fail("proposal size-class row has wrong cell count")
        if set(cells[0]) <= set("-: "):
            continue
        if cells[0] == "total":
            continue
        if not cells[0].isdigit():
            fail(f"proposal size-class row has non-numeric size: {cells[0]!r}")
        size = int(cells[0])
        blocks = int(cells[1])
        by = int(cells[2])
        if size < 0 or blocks <= 0 or by != size * blocks:
            fail(f"proposal size-class row {size} has inconsistent blocks/bytes")
        rows.append((size, blocks, by))
    if not in_table:
        fail("proposal missing size-class table")
    return rows


def check_attribution(text):
    rows = parse_size_table(text)
    if len(rows) != EXPECTED_SIZE_CLASSES:
        fail(f"proposal size-class row count is {len(rows)} expected {EXPECTED_SIZE_CLASSES}")
    if len({size for size, _, _ in rows}) != len(rows):
        fail("proposal has duplicate size classes")
    blocks = sum(b for _, b, _ in rows)
    by = sum(y for _, _, y in rows)
    if blocks != EXPECTED_LIVE:
        fail(f"proposal size-class blocks sum is {blocks} expected {EXPECTED_LIVE}")
    if by != EXPECTED_LIVE_BYTES:
        fail(f"proposal size-class bytes sum is {by} expected {EXPECTED_LIVE_BYTES}")
    for token in (
        "`D$$cmp_2flexer$$lsAdvance`", "`D$$cmp_2femit$$cwWithBuf`",
        "`D$$cmp_2fbase$$listNew`", "`v$$cmp_2ftypes$$SList`",
        "`v$$cmp_2ftypes$$SIdent`", "`D$$cmp_2fbase$$bufNew`",
        "`D$$cmp_2floader$$mlAlloc`", "`listGrow`", "`bufGrow`",
        "`<unknown>`",
    ):
        if token not in text:
            fail(f"proposal caller attribution missing token: {token}")


def check_candidates(text):
    parts = re.split(r"(?m)^### Candidate ", text)
    candidates = parts[1:]
    if len(candidates) < 4:
        fail(f"proposal candidate count is {len(candidates)} expected at least 4")
    for index, block in enumerate(candidates, 1):
        for label in CANDIDATE_LABELS:
            match = re.search(re.escape(label) + r"[ \t]*([^\n]*)", block)
            if not match or not match.group(1).strip():
                fail(f"proposal candidate {index} missing field: {label}")


def check_met_claims(text, label):
    match = MET_CLAIM_PATTERN.search(text)
    if match:
        fail(f"{label} carries a positive T-C3/T-C4 met claim: {match.group(0)}")


def check_milestone_targets(root):
    text = read(root, "docs/PERFORMANCE_MILESTONE.md")
    lines = [line for line in text.splitlines() if line.startswith("| T-C3 |")]
    if len(lines) != 1:
        fail(f"milestone target row T-C3 count is {len(lines)} expected 1")
    cells = [cell.strip() for cell in lines[0].strip().strip("|").split("|")]
    if len(cells) != 5:
        fail(f"milestone target row T-C3 has {len(cells)} cells expected 5")
    if re.sub(r"\s+", " ", cells[3]) != re.sub(r"\s+", " ", REPLACEMENT_TARGET):
        fail(f"milestone target row T-C3 goal changed: {cells[3]!r}")
    if "under the protocol" not in cells[4]:
        fail("milestone target row T-C3 falsifier missing protocol condition")
    if re.sub(r"\s+", " ", cells[4]) != re.sub(r"\s+", " ", REVISED_FALSIFIER):
        fail("milestone target row T-C3 falsifier changed")
    for cell in cells:
        for magic in OLD_MAGIC_STRINGS:
            if magic in cell:
                fail(f"milestone target row T-C3 carries old target wording: {magic}")
    if any(line.startswith("| T-C4 |") for line in text.splitlines()):
        fail("milestone active target table carries a T-C4 row")
    check_met_claims(text, "docs/PERFORMANCE_MILESTONE.md")


def parse_findings(text):
    lines = text.splitlines()
    header = None
    header_index = None
    for index, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(col in cells for col in FINDINGS_COLUMNS):
            header = cells
            header_index = index
            break
    if header is None:
        fail("docs/FINDINGS.md missing register table")
    rows = []
    for line in lines[header_index + 2:]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != len(header):
            fail("docs/FINDINGS.md row cell count differs from header")
        rows.append(dict(zip(header, cells)))
    return rows


def check_findings(root):
    text = read(root, "docs/FINDINGS.md")
    rows = parse_findings(text)
    if len(rows) != 79:
        fail(f"docs/FINDINGS.md row count is {len(rows)} expected 79")
    by_id = {row["id"]: row for row in rows}
    for rid in ("F049", "F070"):
        row = by_id.get(rid)
        if row is None:
            fail(f"docs/FINDINGS.md missing row {rid}")
        if row["owner"] != "long-lived compiler ownership, cleanup, and memory safety objective":
            fail(f"{rid} owner is {row['owner']!r} expected long-lived compiler ownership, cleanup, and memory safety objective")
        if row["status"] != "carried":
            fail(f"{rid} status is {row['status']!r} expected carried")
        if not row["carried disposition"].startswith(
            "carried open debt for the long-lived cleanup objective"
        ):
            fail(f"{rid} carried disposition missing carried open debt prefix")
        for field in ("reproducer or pointer", "trigger", "closure criterion"):
            if not row[field]:
                fail(f"{rid} has empty {field}")
        if "COMPILER-INVENTORY.md" not in row["reproducer or pointer"]:
            fail(f"{rid} reproducer pointer missing COMPILER-INVENTORY.md")
        if "any release implementation in the long-lived compiler ownership, cleanup, and memory safety objective" not in row["trigger"]:
            fail(f"{rid} trigger missing long-lived cleanup release trigger")
        for token in FINDINGS_REQUIRED_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        check_met_claims(row["closure criterion"], f"{rid} closure criterion")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    proposal_path = root / PROPOSAL
    if not proposal_path.is_file():
        fail(f"missing proposal record: {PROPOSAL}")
    text = read(root, PROPOSAL)
    for section in SECTIONS:
        count = text.count(section + "\n")
        if count != 1:
            fail(f"proposal section {section} count is {count} expected 1")
    order = [text.index(section + "\n") for section in SECTIONS]
    if order != sorted(order):
        fail("proposal required sections are not in order")
    require_tokens(PROPOSAL, text, REQUIRED_TOKENS)
    check_attribution(text)
    check_candidates(text)
    check_met_claims(text, PROPOSAL)
    check_milestone_targets(root)
    check_findings(root)
    print(
        "BUFFER RELEASE POLICY OK: "
        f"sections={len(SECTIONS)} tokens={len(REQUIRED_TOKENS)} "
        f"size_classes={EXPECTED_SIZE_CLASSES} live={EXPECTED_LIVE} "
        f"live_bytes={EXPECTED_LIVE_BYTES} candidates="
        f"{len(re.split(r'(?m)^### Candidate ', text)) - 1} "
        "f049_f070=ok target_table=ok no_met_claim=ok"
    )


if __name__ == "__main__":
    main()
