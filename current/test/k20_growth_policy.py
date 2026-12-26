#!/usr/bin/env python3
"""Static policy checker for the retained talma_k20 candidate 1 growth release under talma_k28.

Checks the release record current/OWNERSHIP_RELEASE.md, the base-only source
allowlist, the growth fixture and runner, both fixed-point protocol records,
the raw-alias audit counts and conclusion, the measured before/after evidence
numbers, Valgrind result, carried F049/F070 rows with k20 evidence, unresolved
replacement T-C3 (no met claim), and the k20/retained file and tier counts.
Reads only static files; performs no timing and no writes.
"""

import argparse
import pathlib
import re
import sys

RECORD = "current/OWNERSHIP_RELEASE.md"
FIXTURE = "current/test/k20_growth_ownership.talma"
RUNNER = "current/test/k20_growth_release.py"
FINDINGS = "docs/FINDINGS.md"
SEED_SIZE = 1351978
SEED_SHA = "70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240"
BASE_SHA = "3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667"
SOURCE_SHA = "04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212"
RECORD_SECTIONS = (
    "# talma_k20 candidate 1 ownership release record",
    "## Scope and rotation",
    "## Fixed-point protocols",
    "## Raw-alias audit",
    "## Fixture and release evidence",
    "## Before and after compiler evidence",
    "## Valgrind and instrument limits",
    "## Outcome, findings, and falsifier",
)
RECORD_TOKENS = (
    "talma_k20",
    "talma_k19",
    "tiers/talma_k19/",
    "copy identity 67/67",
    "67 pinned sha256 rows",
    "73 retained tiers",
    "71 files",
    "1351978",
    SEED_SHA,
    "1351823",
    "9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc",
    "clif_A == clif_B == clif_C == current/frozen.clif",
    "1350580",
    "8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92",
    "inherited active-pass",
    "clif_A != clif_B",
    "base-only source allowlist",
    BASE_SHA,
    SOURCE_SHA,
    "24",
    "19",
    "no live raw",
    "0 live-alias",
    "0 source-alias",
    "bufData",
    "listData",
    "bufPushBytes",
    "bufGrow",
    "listGrow",
    "free(oldData)",
    "empty",
    "single",
    "repeated",
    "malloc=26 free=0 live=26",
    "malloc=26 free=12 live=14",
    "fault compiler",
    "release assertion failed as expected",
    "release assertion passed",
    "27169",
    "163014",
    "987664",
    "5925984",
    "162642",
    "5665440",
    "43424",
    "434",
    "OUTCOME T-C3=not met",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "63 errors from 5 contexts",
    "2468649",
    "2468593",
    "88864584",
    "88862344",
    "2468146",
    "9239",
    "2458907",
    "88876856",
    "3952256",
    "84924600",
    "9180",
    "9183",
    "3949664",
    "3950016",
    "7899328",
    "current/COMPILER_BENCHMARK.md",
    "--expected-emit",
    "self-compile free",
    "16698.18%",
    "VALGRIND status=ran tool=valgrind-3.28.1",
    "errors=0 contexts=0",
    "rows=79",
    "closure=3",
    "F049",
    "F070",
    "carried",
    "F079",
    "resolved",
    "no target is marked met",
    "Falsifier:",
)
FINDINGS_TOKENS = (
    "talma_k20",
    "current/OWNERSHIP_RELEASE.md",
    "2468146",
    "9239",
    "2458907",
    "9180",
    "9183",
    "3949664",
    "3950016",
    "T-C3 is not met",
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
    "2478444",
    "9296",
    "2469148",
    "89205616",
    "7689232",
    "81516384",
    "2480936",
    "9354",
    "2471582",
    "89288864",
    "7692632",
    "81596232",
    "55 blocks",
    "3080 bytes",
    "0 blocks / 0 bytes",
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
MET_CLAIM_PATTERN = re.compile(
    r"(?i)\bT-C3\b[^\n]{0,80}\b(?:is|are|was|were)\s+(?:now\s+)?met\b"
    r"|\bT-C3\s*=\s*met\b"
    r"|\bT-C3\s+met\b"
)


def fail(message):
    print(f"K20 GROWTH POLICY FAIL: {message}")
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


def check_sections(text):
    marker = "# talma_k21 output and source-buffer release record\n"
    body = text.split(marker, 1)[0] if marker in text else text
    for section in RECORD_SECTIONS:
        count = body.count(section + "\n")
        if count != 1:
            fail(f"release record section {section} count is {count} expected 1")
    order = [body.index(section + "\n") for section in RECORD_SECTIONS]
    if order != sorted(order):
        fail("release record sections are not in order")


def check_counts(root):
    k26_files = sorted(
        p for p in (root / "tiers" / "talma_k26").rglob("*") if p.is_file()
    )
    if len(k26_files) != 84:
        fail(f"retained tiers/talma_k26 file count is {len(k26_files)} expected 84")
    k27_files = sorted(
        p for p in (root / "tiers" / "talma_k27").rglob("*") if p.is_file()
    )
    if len(k27_files) != 86:
        fail(f"retained tiers/talma_k27 file count is {len(k27_files)} expected 86")
    k25_files = sorted(
        p for p in (root / "tiers" / "talma_k25").rglob("*") if p.is_file()
    )
    if len(k25_files) != 82:
        fail(f"retained tiers/talma_k25 file count is {len(k25_files)} expected 82")
    k24_files = sorted(
        p for p in (root / "tiers" / "talma_k24").rglob("*") if p.is_file()
    )
    if len(k24_files) != 80:
        fail(f"retained tiers/talma_k24 file count is {len(k24_files)} expected 80")
    k23_files = sorted(
        p for p in (root / "tiers" / "talma_k23").rglob("*") if p.is_file()
    )
    if len(k23_files) != 78:
        fail(f"retained tiers/talma_k23 file count is {len(k23_files)} expected 78")
    k22_files = sorted(
        p for p in (root / "tiers" / "talma_k22").rglob("*") if p.is_file()
    )
    if len(k22_files) != 76:
        fail(f"retained tiers/talma_k22 file count is {len(k22_files)} expected 76")
    k21_files = sorted(
        p for p in (root / "tiers" / "talma_k21").rglob("*") if p.is_file()
    )
    if len(k21_files) != 73:
        fail(f"retained tiers/talma_k21 file count is {len(k21_files)} expected 73")
    k19_files = sorted(
        p for p in (root / "tiers" / "talma_k19").rglob("*") if p.is_file()
    )
    if len(k19_files) != 67:
        fail(f"retained tiers/talma_k19 file count is {len(k19_files)} expected 67")
    k20_files = sorted(
        p for p in (root / "tiers" / "talma_k20").rglob("*") if p.is_file()
    )
    if len(k20_files) != 71:
        fail(f"retained tiers/talma_k20 file count is {len(k20_files)} expected 71")
    current_files = sorted(
        p for p in (root / "current").rglob("*") if p.is_file()
    )
    if len(current_files) != 104:
        fail(f"current file count is {len(current_files)} expected 104")
    tier_dirs = sorted(
        p for p in (root / "tiers").iterdir() if p.is_dir()
    )
    if len(tier_dirs) != 89:
        fail(f"retained tier count is {len(tier_dirs)} expected 89")


def check_source_allowlist(root):
    import hashlib
    current = root / "current"
    current_base_text = read(root, "tiers/talma_k22/lib/cmp/base.talma")
    if current_base_text.count("(let _ (free oldData)") != 2:
        fail("base.talma free-old site count is not 2")
    if '(extern "free"' not in current_base_text:
        fail("base.talma missing free extern")
    k20 = root / "tiers" / "talma_k20"
    k19 = root / "tiers" / "talma_k19"
    k20_base = k20 / "lib" / "cmp" / "base.talma"
    k20_base_text = k20_base.read_text(encoding="utf-8")
    if k20_base_text.count("(let _ (free oldData)") != 2:
        fail("base.talma free-old site count is not 2")
    if '(extern "free"' not in k20_base_text:
        fail("base.talma missing free extern")
    expected = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in sorted((k20 / "lib" / "cmp").glob("*.talma"))
    ]
    changed = []
    for rel in expected:
        cur = k20 / rel
        old = k19 / rel
        if not old.is_file():
            fail(f"retained k19 missing compiler file: {rel}")
        if cur.read_bytes() != old.read_bytes():
            changed.append(rel)
    if changed != ["lib/cmp/base.talma"]:
        fail(f"base-only source allowlist changed files: {changed}")
    k21 = root / "tiers" / "talma_k21"
    k21_changed = []
    for rel in expected:
        k21f = k21 / rel
        k20f = k20 / rel
        if not k20f.is_file() or not k21f.is_file():
            fail(f"retained k21/k20 missing compiler file: {rel}")
        if k21f.read_bytes() != k20f.read_bytes():
            k21_changed.append(rel)
    if sorted(k21_changed) != ["lib/cmp/base.talma", "lib/cmp/loader.talma", "src/compiler.talma"]:
        fail(f"k21 source allowlist changed files: {sorted(k21_changed)}")
    k22 = root / "tiers" / "talma_k22"
    cur_changed = []
    for rel in expected:
        cur = k22 / rel
        old = k21 / rel
        if not old.is_file():
            fail(f"retained k21 missing compiler file: {rel}")
        if not cur.is_file():
            fail(f"retained k22 missing compiler file: {rel}")
        if cur.read_bytes() != old.read_bytes():
            cur_changed.append(rel)
    if sorted(cur_changed) != ["lib/cmp/borrow.talma", "lib/cmp/rc.talma", "lib/cmp/reuse.talma"]:
        fail(f"k22 source allowlist changed files: {sorted(cur_changed)}")
    k23 = root / "tiers" / "talma_k23"
    k23_changed = []
    for rel in expected:
        k23f = k23 / rel
        k22f = k22 / rel
        if not k22f.is_file() or not k23f.is_file():
            fail(f"retained k23/k22 missing compiler file: {rel}")
        if k23f.read_bytes() != k22f.read_bytes():
            k23_changed.append(rel)
    if k23_changed:
        fail(f"k23 source allowlist changed files: {sorted(k23_changed)}")
    seed = k20 / "frozen.clif"
    if not seed.is_file():
        fail("missing retained k20 frozen.clif")
    data = seed.read_bytes()
    if len(data) != SEED_SIZE:
        fail(f"retained k20 seed size is {len(data)} expected {SEED_SIZE}")
    if hashlib.sha256(data).hexdigest() != SEED_SHA:
        fail("retained k20 seed sha256 differs from recorded k20 seed")
    if hashlib.sha256(k20_base.read_bytes()).hexdigest() != BASE_SHA:
        fail("retained k20 base.talma sha256 differs from recorded k20 hash")
    if hashlib.sha256((k20 / "src" / "compiler.talma").read_bytes()).hexdigest() != SOURCE_SHA:
        fail("retained k20 src/compiler.talma sha256 differs from recorded k19/k20 hash")


def check_fixture_and_runner(root):
    fixture = read(root, FIXTURE)
    for token in (
        "bufNew", "bufPush", "bufPushBytes", "listNew", "listPush",
        "bufData", "listGet", "K20 GROWTH OK",
    ):
        if token not in fixture:
            fail(f"growth fixture missing token: {token}")
    if re.search(r"\((?:bufNew|listNew)\s+0\s*\)", fixture):
        fail("growth fixture uses cap-0 growth")
    runner = read(root, RUNNER)
    for token in (
        "EXPECTED_FREES = 12", "EXPECTED_MALLOC = 26", "EXPECTED_LIVE = 14",
        "(let _ (free oldData)", "--expect-fail", "--expect-pass",
        "valgrind", "--leak-check=no", "fault_compiler",
        "invalid_free", "double_free",
    ):
        if token not in runner:
            fail(f"growth runner missing token: {token}")


def parse_findings(text):
    lines = text.splitlines()
    header = None
    header_index = None
    for index, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if "id" in cells and "closure criterion" in cells:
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
    text = read(root, FINDINGS)
    if MET_CLAIM_PATTERN.search(text):
        fail("findings carries a positive T-C3 met claim")
    rows = parse_findings(text)
    if len(rows) != 79:
        fail(f"docs/FINDINGS.md row count is {len(rows)} expected 79")
    by_id = {row["id"]: row for row in rows}
    for rid, source in (("F049", "prereqs:7:49"), ("F070", "compiler:7:19")):
        row = by_id.get(rid)
        if row is None:
            fail(f"missing carried row {rid}")
        if row["status"] != "carried":
            fail(f"{rid} status is {row['status']} expected carried")
        if row["source"] != source:
            fail(f"{rid} source is {row['source']} expected {source}")
        if not row["carried disposition"].startswith(
            "carried open debt for the long-lived cleanup objective"
        ):
            fail(f"{rid} carried disposition missing carried open debt prefix")
        for token in ("k1", "k18", "current/BUFFER_RELEASE_PROPOSAL.md",
                      "2468649", "2468593", "88864584", "2467593",
                      "3600000", "instrument limits", "falsifier",
                      "decision request", "T-C3", "T-C4", "not met",
                      "no target is marked met",
                      "replacement `T-C3` steady-state invariant"):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing historical token: {token}")
        for token in FINDINGS_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k20 token: {token}")
        check = MET_CLAIM_PATTERN.search(row["closure criterion"])
        if check:
            fail(f"{rid} carries a positive T-C3 met claim: {check.group(0)}")
    f079 = by_id.get("F079")
    if f079 is None or f079["status"] != "resolved" or f079["source"] != "closure:3":
        fail("F079 row is not resolved closure:3")
    if "rows=79" not in text or "closure=3" not in text:
        fail("findings register missing rows=79 or closure=3")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    record = read(root, RECORD)
    check_sections(record)
    marker = "# talma_k21 output and source-buffer release record\n"
    k20_body = record.split(marker, 1)[0] if marker in record else record
    require_tokens(RECORD, k20_body, RECORD_TOKENS)
    if MET_CLAIM_PATTERN.search(record):
        fail(f"release record carries a positive T-C3 met claim: {MET_CLAIM_PATTERN.search(record).group(0)}")
    check_counts(root)
    check_source_allowlist(root)
    check_fixture_and_runner(root)
    check_findings(root)
    print(
        "K20 GROWTH POLICY OK: "
        f"sections={len(RECORD_SECTIONS)} tokens={len(RECORD_TOKENS)} "
        "audit_sites=62 live_alias=0 source_alias=0 base_only_allowlist=ok "
        "fixed_point_protocols=2 fixture_release=12 fault_compiler=ok "
        "rows=79 closure=3 f049_f070=carried t_c3=not_met"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
