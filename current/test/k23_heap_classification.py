#!/usr/bin/env python3
"""Static policy and heap-report classification validator for talma_k23 under talma_k28.

Static mode (--root) checks the live-heap classification record, exact tier
counts, retained talma_k22 source/seed identity, the 11 static CLIF walker
counts, F049/F070 carried tokens with k1-k23 history, F079 closure:3, rows=79,
closure=3, no active T-C4 row, no positive T-C3 met claim, and record hygiene.
Report mode (--report) parses a fresh heap-attribution report and validates the
168 caller-symbol rows, 69 size-class rows, family summary rows, exact totals,
and family sums against the record. Reads only static files or one report.
"""

import argparse
import hashlib
import pathlib
import re
import sys

RECORD = "current/LIVE_HEAP_CLASSIFICATION.md"
FINDINGS = "docs/FINDINGS.md"
MILESTONE = "docs/PERFORMANCE_MILESTONE.md"
SEED_SIZE = 1357044
SEED_SHA = "c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0"
SOURCE_SHA = "12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7"
K26_FILE_COUNT = 84
K27_FILE_COUNT = 86
CURRENT_FILE_COUNT = 104
RETAINED_TIER_FILE_COUNT = 76
K23_FILE_COUNT = 78
K24_FILE_COUNT = 80
K25_FILE_COUNT = 82
RETAINED_TIER_COUNT = 89
K23_SEED_SIZE = 1357044
K23_SEED_SHA = "c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0"
K23_SOURCE_SHA = "12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7"
K23_TYPES_SHA = "26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb"
K24_SEED_SIZE = 1358090
K24_SEED_SHA = "7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1"
K24_SOURCE_SHA = "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c"
K24_TYPES_SHA = "1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16"
K25_SEED_SIZE = 1359508
K25_SEED_SHA = "a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90"
K25_BORROW_SHA = "819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a"
K25_RC_SHA = "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0"
K26_SEED_SIZE = 1359822
K26_SEED_SHA = "eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed"
K26_BORROW_SHA = "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77"
K27_SEED_SIZE = 1359982
K27_SEED_SHA = "7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c"
K27_LOADER_SHA = "23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7"
K28_SEED_SIZE = 1364180
K28_SEED_SHA = "1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e"
K28_LOADER_SHA = "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a"
CMP_MODULES = 18
COMPILER_SOURCES = 19
TOTAL_BLOCKS = 2469148
TOTAL_BYTES = 81516384
TOTAL_MALLOC = 2478444
TOTAL_FREE = 9296
TOTAL_REQUESTED = 89205616
TOTAL_FREED_REQUESTED = 7689232
SIZE_CLASS_COUNT = 69
CALLER_SYMBOL_COUNT = 168
T_C3_REQUIRED_FREES = 2468148
FAMILIES = (
    "adt_token", "adt_surface", "adt_term", "adt_type_core_callconv",
    "adt_entries_program", "raw_buf_list", "raw_tuple_scratch",
    "borrow_reuse_tables", "loader_records", "vt_tables",
    "source_output_released", "other_raw",
)
FAMILY_SET = set(FAMILIES)
RECORD_TITLE = "# talma_k23 live-heap classification and root-drop readiness ledger"
RECORD_SECTIONS = (
    "## Scope and measurement",
    "## Classification scheme",
    "## Caller-symbol classification",
    "## Size-class classification",
    "## Family summary",
    "## ADT walker and root-drop readiness",
    "## Next-rung proposal",
    "## Instrument limits and falsifier",
)
RECORD_TOKENS = (
    "talma_k23",
    "tiers/talma_k22/",
    "copy identity 76/76",
    "76 pinned sha256 rows",
    "76 retained tiers",
    "78 files",
    "18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)",
    "0 changed compiler-source files versus `tiers/talma_k22/`",
    "the seed is unchanged",
    "1357044",
    SEED_SHA,
    SOURCE_SHA,
    "1355646",
    "618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/test/k23_heap_classification.py",
    "K23 HEAP CLASSIFICATION OK",
    "K23 HEAP CLASSIFICATION FAIL",
    "2478444",
    "9296",
    "2469148",
    "89205616",
    "7689232",
    "81516384",
    "size_classes=69",
    "caller_symbols=168",
    "unknown_blocks=0 unknown_bytes=0",
    "t_c3_required_frees=2468148",
    "t_c4_infeasible=ok",
    "377239",
    "14857960",
    "96865",
    "3894064",
    "127128",
    "6069656",
    "63358",
    "2596488",
    "80598",
    "1612016",
    "9290",
    "685736",
    "2091909",
    "66658424",
    "11 `talmaDropT` walker definitions",
    "78 walker function-signature references",
    "153 `talmaIncRc` function-signature references",
    "Token 3",
    "Surface 3",
    "Term 28",
    "FnSig 14",
    "Type 13",
    "CoreType 2",
    "CallConv 15",
    "tokAt",
    "parseUnitGo",
    "parseExpr",
    "parseListGo",
    "parseByteListGo",
    "incIfBorrow",
    "paramDropOwned",
    "placeDeadDrop",
    "placeDeadDropPT",
    "buildDropCall",
    "crwTerm",
    "isHeapTypeName",
    "synthDropWalker",
    "appendDropWalkers",
    "vt_tables",
    "55",
    "3080",
    "Instrument limits",
    "Falsifier",
    "F049",
    "F070",
    "carried",
    "F079",
    "resolved",
    "closure:3",
    "rows=79",
    "closure=3",
    "T-C3 remains not met",
    "no target is marked met",
)
K24_RECORD_TOKENS = (
    "talma_k24",
    "tiers/talma_k23/",
    "copy identity 78/78",
    "78 pinned sha256 rows",
    "77 retained tiers",
    "80 files",
    "current/test/k24_release.py",
    "2 compiler-source files",
    "1358090",
    K24_SEED_SHA,
    K24_SOURCE_SHA,
    K24_TYPES_SHA,
    "55 blocks",
    "3080 bytes",
    "0 blocks / 0 bytes",
    "candidate 2 slice 2",
    "explicitly deferred",
    "candidate 3 root-drop implementation has not started",
    "OUTCOME T-C3=not met",
)
K25_RECORD_TOKENS = (
    "talma_k25",
    "tiers/talma_k24/",
    "copy identity 80/80",
    "80 pinned sha256 rows",
    "78 retained tiers",
    "82 files",
    "current/test/k25_release.py",
    "2 changed compiler-source files",
    "1359508",
    K25_SEED_SHA,
    K25_BORROW_SHA,
    K25_RC_SHA,
    "borrow_reuse_tables",
    "2353/79024",
    "2357/79136",
    "0 blocks / 0 bytes",
    "candidate 2 slice 2",
    "explicitly deferred",
    "candidate 3 root-drop implementation has not started",
    "OUTCOME T-C3=not met",
)
K26_RECORD_TOKENS = (
    "talma_k26",
    "tiers/talma_k25/",
    "copy identity 82/82",
    "82 pinned sha256 rows",
    "79 retained tiers",
    "84 files",
    "current/test/k26_release.py",
    "1 changed compiler-source file",
    "1359822",
    K26_SEED_SHA,
    K26_BORROW_SHA,
    "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
    "193455/5749512",
    "7365/2074176",
    "193544/5742432",
    "7364/2057792",
    "4/26216",
    "2/16408",
    "2/9808",
    "raw_buf_list",
    "stale element pointers",
    "candidate 2 slice 2",
    "explicitly deferred",
    "candidate 3 root-drop implementation has not started",
    "OUTCOME T-C3=not met",
)
MET_CLAIM_PATTERN = re.compile(
    r"(?i)\bT-C3\b[^\n]{0,80}\b(?:is|are|was|were)\s+(?:now\s+)?met\b"
    r"|\bT-C3\s*=\s*met\b"
    r"|\bT-C3\s+met\b"
)


def fail(message):
    print(f"K23 HEAP CLASSIFICATION FAIL: {message}")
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


def parse_report(text):
    lines = text.splitlines()
    totals = {}
    for line in lines:
        if line.startswith("TOTAL "):
            for item in line.split()[1:]:
                if "=" in item:
                    k, v = item.split("=", 1)
                    if re.fullmatch(r"-?[0-9]+", v):
                        totals[k] = int(v)
        elif line.startswith("PARTITION "):
            for item in line.split()[1:]:
                if "=" in item:
                    k, v = item.split("=", 1)
                    if re.fullmatch(r"-?[0-9]+", v):
                        totals[k] = int(v)
    required_totals = (
        "malloc", "free", "live", "requested_bytes",
        "freed_requested_bytes", "live_requested_bytes",
    )
    for key in required_totals:
        if key not in totals:
            fail(f"report missing TOTAL field {key}")
    if totals["malloc"] != TOTAL_MALLOC or totals["free"] != TOTAL_FREE:
        fail(f"report malloc/free differs from {TOTAL_MALLOC}/{TOTAL_FREE}")
    if totals["live"] != TOTAL_BLOCKS or totals["live_requested_bytes"] != TOTAL_BYTES:
        fail("report live totals differ from classification totals")
    if totals["requested_bytes"] != TOTAL_REQUESTED:
        fail("report requested_bytes differs from recorded total")
    if totals["freed_requested_bytes"] != TOTAL_FREED_REQUESTED:
        fail("report freed_requested_bytes differs from recorded total")
    for key, want in (
        ("size_classes", SIZE_CLASS_COUNT),
        ("size_class_blocks", TOTAL_BLOCKS),
        ("size_class_bytes", TOTAL_BYTES),
        ("caller_symbols", CALLER_SYMBOL_COUNT),
        ("caller_blocks", TOTAL_BLOCKS),
        ("caller_bytes", TOTAL_BYTES),
        ("unknown_blocks", 0),
        ("unknown_bytes", 0),
    ):
        if totals.get(key) != want:
            fail(f"report PARTITION {key} is {totals.get(key)} expected {want}")
    if "t_c3_required_frees=2468148" not in text:
        fail("report missing t_c3_required_frees=2468148")
    if "t_c4_infeasible=ok" not in text:
        fail("report missing t_c4_infeasible=ok")
    if "unknown_blocks=0 unknown_bytes=0" not in text:
        fail("report unknown bucket is not zero")
    if "DERIVED free_le_malloc=ok live_le_malloc=ok" not in text:
        fail("report missing DERIVED validity prefix")
    try:
        s = lines.index("SIZE_CLASSES_BEGIN complete=yes")
        e = lines.index("SIZE_CLASSES_END")
        size_rows = []
        for line in lines[s + 2:e]:
            cells = line.split()
            if len(cells) != 5:
                fail(f"malformed size class row: {line}")
            size_rows.append((int(cells[0]), int(cells[1]), int(cells[2])))
    except ValueError as exc:
        fail(f"report size-class block malformed or missing: {exc}")
    if len(size_rows) != SIZE_CLASS_COUNT:
        fail(f"report size-class row count is {len(size_rows)} expected {SIZE_CLASS_COUNT}")
    if sum(b for _, b, _ in size_rows) != TOTAL_BLOCKS:
        fail("report size-class block sum differs from live total")
    if sum(y for _, _, y in size_rows) != TOTAL_BYTES:
        fail("report size-class byte sum differs from live total")
    if len({sz for sz, _, _ in size_rows}) != len(size_rows):
        fail("report has duplicate size classes")
    try:
        s = lines.index("CALLER_SYMBOLS_BEGIN complete=yes")
        e = lines.index("CALLER_SYMBOLS_END")
        caller_rows = []
        for line in lines[s + 2:e]:
            cells = line.split()
            if len(cells) != 5:
                fail(f"malformed caller-symbol row: {line}")
            caller_rows.append((cells[0], int(cells[1]), int(cells[2])))
    except ValueError as exc:
        fail(f"report caller-symbol block malformed or missing: {exc}")
    if len(caller_rows) != CALLER_SYMBOL_COUNT:
        fail(f"report caller-symbol row count is {len(caller_rows)} expected {CALLER_SYMBOL_COUNT}")
    if len({sym for sym, _, _ in caller_rows}) != len(caller_rows):
        fail("report has duplicate caller symbols")
    if sum(b for _, b, _ in caller_rows) != TOTAL_BLOCKS:
        fail("report caller-symbol block sum differs from live total")
    if sum(y for _, _, y in caller_rows) != TOTAL_BYTES:
        fail("report caller-symbol byte sum differs from live total")
    unknown = [row for row in caller_rows if row[0] == "<unknown>"]
    if len(unknown) != 1 or unknown[0][1] != 0 or unknown[0][2] != 0:
        fail("report explicit <unknown> row is missing or nonzero")
    return totals, size_rows, caller_rows


def parse_table(section_text, header, stop_heading=None):
    lines = section_text.splitlines()
    try:
        start = lines.index(header)
    except ValueError:
        return None
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        rows.append(cells)
    return rows


def section_body(record, heading):
    start = record.index(heading + "\n")
    end = record.find("\n## ", start + 1)
    return record[start:] if end == -1 else record[start:end]


def parse_record(record):
    if record.count(RECORD_TITLE + "\n") != 1:
        fail("record title count is not 1")
    for sec in RECORD_SECTIONS:
        if record.count(sec + "\n") != 1:
            fail(f"record section {sec} count is not 1")
    order = [record.index(sec + "\n") for sec in RECORD_SECTIONS]
    if order != sorted(order):
        fail("record sections are not in order")
    require_tokens("record", record, RECORD_TOKENS)
    require_tokens("record", record, K24_RECORD_TOKENS)
    require_tokens("record", record, K25_RECORD_TOKENS)
    require_tokens("record", record, K26_RECORD_TOKENS)
    if MET_CLAIM_PATTERN.search(record):
        fail("record carries a positive T-C3 met claim")
    if "/tmp/" in record:
        fail("record carries a /tmp/ record path")
    caller_sec = section_body(record, "## Caller-symbol classification")
    caller_rows = parse_table(
        caller_sec,
        "| symbol | blocks | bytes | family | kind | disposition | owner | trigger |",
    )
    if caller_rows is None:
        fail("caller-symbol classification table header missing")
    if len(caller_rows) != CALLER_SYMBOL_COUNT:
        fail(f"record caller rows is {len(caller_rows)} expected {CALLER_SYMBOL_COUNT}")
    parsed_callers = []
    seen = set()
    for cells in caller_rows:
        if len(cells) != 8:
            fail(f"caller row has {len(cells)} cells expected 8")
        sym, blocks, by, fam, kind, disp, owner, trigger = cells
        if sym in seen:
            fail(f"duplicate caller symbol row: {sym}")
        seen.add(sym)
        if fam not in FAMILY_SET:
            fail(f"unknown family {fam} for symbol {sym}")
        for field, value in (("kind", kind), ("disposition", disp), ("owner", owner), ("trigger", trigger)):
            if not value:
                fail(f"symbol {sym} has empty {field}")
        if not re.match(r"^\([a-f]\) .+", disp):
            fail(f"symbol {sym} disposition is not one of (a)-(f): {disp}")
        try:
            parsed_callers.append((sym, int(blocks), int(by), fam))
        except ValueError as exc:
            fail(f"symbol {sym} blocks/bytes not integers: {exc}")
    if "<unknown>" not in seen:
        fail("record caller table missing explicit <unknown> row")
    for sym, b, y, _ in parsed_callers:
        if sym == "<unknown>" and (b != 0 or y != 0):
            fail("record <unknown> row is nonzero")
    if sum(b for _, b, _, _ in parsed_callers) != TOTAL_BLOCKS:
        fail("record caller block sum differs from live total")
    if sum(y for _, _, y, _ in parsed_callers) != TOTAL_BYTES:
        fail("record caller byte sum differs from live total")

    size_sec = section_body(record, "## Size-class classification")
    size_rows = parse_table(size_sec, "| size | blocks | bytes |")
    if size_rows is None:
        fail("size-class table header missing")
    if len(size_rows) != SIZE_CLASS_COUNT:
        fail(f"record size-class rows is {len(size_rows)} expected {SIZE_CLASS_COUNT}")
    parsed_sizes = []
    seen_sizes = set()
    for cells in size_rows:
        if len(cells) != 3:
            fail(f"size-class row has {len(cells)} cells expected 3")
        try:
            sz, b, y = int(cells[0]), int(cells[1]), int(cells[2])
        except ValueError as exc:
            fail(f"size-class row not numeric: {cells}: {exc}")
        if sz in seen_sizes:
            fail(f"duplicate size-class row: {sz}")
        seen_sizes.add(sz)
        parsed_sizes.append((sz, b, y))
    if sum(b for _, b, _ in parsed_sizes) != TOTAL_BLOCKS:
        fail("record size-class block sum differs from live total")
    if sum(y for _, _, y in parsed_sizes) != TOTAL_BYTES:
        fail("record size-class byte sum differs from live total")

    fam_sec = section_body(record, "## Family summary")
    fam_rows = parse_table(
        fam_sec,
        "| family | blocks | bytes | share | kind | disposition | owner | trigger |",
    )
    if fam_rows is None:
        fail("family summary table header missing")
    parsed_fams = {}
    for cells in fam_rows:
        if len(cells) != 8:
            fail(f"family summary row has {len(cells)} cells expected 8")
        fam, blocks, by, share, kind, disp, owner, trigger = cells
        if fam not in FAMILY_SET:
            fail(f"family summary unknown family: {fam}")
        if fam in parsed_fams:
            fail(f"duplicate family summary row: {fam}")
        try:
            b = int(blocks)
            y = int(by)
        except ValueError as exc:
            fail(f"family {fam} blocks/bytes not integers: {exc}")
        for field, value in (("share", share), ("kind", kind), ("disposition", disp), ("owner", owner), ("trigger", trigger)):
            if not value:
                fail(f"family {fam} has empty {field}")
        if not re.match(r"^\([a-f]\) .+", disp):
            fail(f"family {fam} disposition is not one of (a)-(f): {disp}")
        parsed_fams[fam] = (b, y)
    if set(parsed_fams) != FAMILY_SET:
        fail(f"family summary family set differs: {sorted(parsed_fams)}")
    agg = {fam: [0, 0, 0] for fam in FAMILIES}
    for _sym, b, y, fam in parsed_callers:
        agg[fam][0] += b
        agg[fam][1] += y
        agg[fam][2] += 1
    for fam in FAMILIES:
        if agg[fam][2] == 0:
            fail(f"family {fam} has no caller rows")
        if parsed_fams[fam] != (agg[fam][0], agg[fam][1]):
            fail(f"family {fam} summary {parsed_fams[fam]} differs from caller sum {(agg[fam][0], agg[fam][1])}")
    if sum(v[0] for v in parsed_fams.values()) != TOTAL_BLOCKS:
        fail("family summary block sum differs from live total")
    if sum(v[1] for v in parsed_fams.values()) != TOTAL_BYTES:
        fail("family summary byte sum differs from live total")
    return parsed_callers, parsed_sizes, parsed_fams


def scan_clif(root):
    clif = read(root, "current/frozen.clif")
    defs = len(re.findall(r"(?m)^function %talmaDropT", clif))
    refs = len(re.findall(r"= %talmaDropT", clif))
    inc = len(re.findall(r"= %talmaIncRc ", clif))
    from collections import Counter
    per = Counter(re.findall(r"= %talmaDropT\$\$cmp_2ftypes\$\$(\w+) ", clif))
    if defs != 11 or refs != 78 or inc != 153:
        fail(f"static scan counts are defs={defs} refs={refs} inc={inc} expected 11/78/153")
    if sum(per.values()) != 78:
        fail("static per-type walker reference sum is not 78")
    return defs, refs, inc, per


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


def check_root(root):
    current = root / "current"
    current_files = sorted(p for p in current.rglob("*") if p.is_file())
    if len(current_files) != CURRENT_FILE_COUNT:
        fail(f"current file count is {len(current_files)} expected {CURRENT_FILE_COUNT}")
    names = {p.relative_to(current).as_posix() for p in current_files}
    for needed in ("LIVE_HEAP_CLASSIFICATION.md", "test/k23_heap_classification.py",
                   "test/k24_release.py", "test/k24_release_policy.py",
                   "test/k25_release.py", "test/k25_release_policy.py",
                   "test/k26_release.py", "test/k26_release_policy.py",
                   "test/k27_release.py", "test/k27_release_policy.py",
                   "test/k28_release.py", "test/k28_release_policy.py"):
        if needed not in names:
            fail(f"missing new file: current/{needed}")
    tiers = root / "tiers"
    tier_dirs = sorted(p for p in tiers.iterdir() if p.is_dir())
    if len(tier_dirs) != RETAINED_TIER_COUNT:
        fail(f"retained tier count is {len(tier_dirs)} expected {RETAINED_TIER_COUNT}")
    k22 = tiers / "talma_k22"
    if not k22.is_dir():
        fail("missing retained tiers/talma_k22/")
    k22_files = sorted(p for p in k22.rglob("*") if p.is_file())
    if len(k22_files) != RETAINED_TIER_FILE_COUNT:
        fail(f"tiers/talma_k22 file count is {len(k22_files)} expected {RETAINED_TIER_FILE_COUNT}")
    k23 = tiers / "talma_k23"
    if not k23.is_dir():
        fail("missing retained tiers/talma_k23/")
    k23_files = sorted(p for p in k23.rglob("*") if p.is_file())
    if len(k23_files) != K23_FILE_COUNT:
        fail(f"tiers/talma_k23 file count is {len(k23_files)} expected {K23_FILE_COUNT}")
    k23_seed = (k23 / "frozen.clif").read_bytes()
    if len(k23_seed) != K23_SEED_SIZE or hashlib.sha256(k23_seed).hexdigest() != K23_SEED_SHA:
        fail("retained k23 seed identity differs from recorded k23 seed")
    k22_seed = (k22 / "frozen.clif").read_bytes()
    if k23_seed != k22_seed:
        fail("retained k23/frozen.clif differs from tiers/talma_k22/frozen.clif")
    k24 = tiers / "talma_k24"
    if not k24.is_dir():
        fail("missing retained tiers/talma_k24/")
    k24_files = sorted(p for p in k24.rglob("*") if p.is_file())
    if len(k24_files) != K24_FILE_COUNT:
        fail(f"tiers/talma_k24 file count is {len(k24_files)} expected {K24_FILE_COUNT}")
    k24_seed = (k24 / "frozen.clif").read_bytes()
    if len(k24_seed) != K24_SEED_SIZE or hashlib.sha256(k24_seed).hexdigest() != K24_SEED_SHA:
        fail("retained k24 seed identity differs from recorded k24 seed")
    k25 = tiers / "talma_k25"
    if not k25.is_dir():
        fail("missing retained tiers/talma_k25/")
    k25_files = sorted(p for p in k25.rglob("*") if p.is_file())
    if len(k25_files) != K25_FILE_COUNT:
        fail(f"tiers/talma_k25 file count is {len(k25_files)} expected {K25_FILE_COUNT}")
    k25_seed = (k25 / "frozen.clif").read_bytes()
    if len(k25_seed) != K25_SEED_SIZE or hashlib.sha256(k25_seed).hexdigest() != K25_SEED_SHA:
        fail("retained k25 seed identity differs from recorded k25 seed")
    k26 = tiers / "talma_k26"
    if not k26.is_dir():
        fail("missing retained tiers/talma_k26/")
    k26_files = sorted(p for p in k26.rglob("*") if p.is_file())
    if len(k26_files) != K26_FILE_COUNT:
        fail(f"tiers/talma_k26 file count is {len(k26_files)} expected {K26_FILE_COUNT}")
    k26_seed = (k26 / "frozen.clif").read_bytes()
    if len(k26_seed) != K26_SEED_SIZE or hashlib.sha256(k26_seed).hexdigest() != K26_SEED_SHA:
        fail("retained k26 seed identity differs from recorded k26 seed")
    k27 = root / "tiers" / "talma_k27"
    k27_files = sorted(p for p in k27.rglob("*") if p.is_file())
    if len(k27_files) != K27_FILE_COUNT:
        fail(f"tiers/talma_k27 file count is {len(k27_files)} expected {K27_FILE_COUNT}")
    k27_seed = (k27 / "frozen.clif").read_bytes()
    if len(k27_seed) != K27_SEED_SIZE or hashlib.sha256(k27_seed).hexdigest() != K27_SEED_SHA:
        fail("retained k27 seed identity differs from recorded k27 seed")
    seed = (current / "frozen.clif").read_bytes()
    if len(seed) != K28_SEED_SIZE or hashlib.sha256(seed).hexdigest() != K28_SEED_SHA:
        fail("current seed identity differs from recorded k28 seed")
    cmp_modules = sorted((current / "lib" / "cmp").glob("*.talma"))
    if len(cmp_modules) != CMP_MODULES:
        fail(f"current/lib/cmp module count is {len(cmp_modules)} expected {CMP_MODULES}")
    expected_rel = ["src/compiler.talma"] + [f"lib/cmp/{p.name}" for p in cmp_modules]
    if len(expected_rel) != COMPILER_SOURCES:
        fail(f"compiler source count is {len(expected_rel)} expected {COMPILER_SOURCES}")
    for rel in expected_rel:
        old = k22 / rel
        k23f = k23 / rel
        cur = current / rel
        if not old.is_file() or not k23f.is_file():
            fail(f"retained k23/k22 missing compiler file: {rel}")
        if k23f.read_bytes() != old.read_bytes():
            fail(f"tiers/talma_k23/{rel} differs from tiers/talma_k22/{rel}")
    k23_changed = {
        rel for rel in expected_rel
        if (k23 / rel).read_bytes() != (k22 / rel).read_bytes()
    }
    if k23_changed:
        fail(f"historical k23 source allowlist changed files: {sorted(k23_changed)}")
    k24_changed = {
        rel: hashlib.sha256((k24 / rel).read_bytes()).hexdigest()
        for rel in expected_rel
        if (k24 / rel).read_bytes() != (k23 / rel).read_bytes()
    }
    expected_k24 = {
        "lib/cmp/types.talma": K24_TYPES_SHA,
        "src/compiler.talma": K24_SOURCE_SHA,
    }
    if k24_changed != expected_k24:
        fail(f"k24 source allowlist changed files: {sorted(k24_changed)}")
    k25_changed = {
        rel: hashlib.sha256((k25 / rel).read_bytes()).hexdigest()
        for rel in expected_rel
        if (k25 / rel).read_bytes() != (k24 / rel).read_bytes()
    }
    expected_k25 = {
        "lib/cmp/borrow.talma": K25_BORROW_SHA,
        "lib/cmp/rc.talma": K25_RC_SHA,
    }
    if k25_changed != expected_k25:
        fail(f"k25 source allowlist changed files: {sorted(k25_changed)}")
    k26_changed = {
        rel: hashlib.sha256((k26 / rel).read_bytes()).hexdigest()
        for rel in expected_rel
        if (k26 / rel).read_bytes() != (k25 / rel).read_bytes()
    }
    if k26_changed != {"lib/cmp/borrow.talma": K26_BORROW_SHA}:
        fail(f"k26 source allowlist changed files: {sorted(k26_changed)}")
    k27_changed = {
        rel: hashlib.sha256((k27 / rel).read_bytes()).hexdigest()
        for rel in expected_rel
        if (k27 / rel).read_bytes() != (k26 / rel).read_bytes()
    }
    if k27_changed != {"lib/cmp/loader.talma": K27_LOADER_SHA}:
        fail(f"k27 source allowlist changed files: {sorted(k27_changed)}")
    k28_changed = {
        rel: hashlib.sha256((current / rel).read_bytes()).hexdigest()
        for rel in expected_rel
        if (current / rel).read_bytes() != (k27 / rel).read_bytes()
    }
    if k28_changed != {"lib/cmp/loader.talma": K28_LOADER_SHA}:
        fail(f"k28 source allowlist changed files: {sorted(k28_changed)}")
    if hashlib.sha256((k23 / "src" / "compiler.talma").read_bytes()).hexdigest() != K23_SOURCE_SHA:
        fail("retained k23 src/compiler.talma sha256 differs")
    if hashlib.sha256((k23 / "lib" / "cmp" / "types.talma").read_bytes()).hexdigest() != K23_TYPES_SHA:
        fail("retained k23 lib/cmp/types.talma sha256 differs")
    scan_clif(root)

    findings = read(root, FINDINGS)
    if MET_CLAIM_PATTERN.search(findings):
        fail("findings carries a positive T-C3 met claim")
    rows = parse_findings(findings)
    if len(rows) != 79:
        fail(f"docs/FINDINGS.md row count is {len(rows)} expected 79")
    by_id = {row["id"]: row for row in rows}
    for rid, source_key in (("F049", "prereqs:7:49"), ("F070", "compiler:7:19")):
        row = by_id.get(rid)
        if row is None:
            fail(f"missing carried row {rid}")
        if row["status"] != "carried" or row["source"] != source_key:
            fail(f"{rid} status or source differs from carried record")
        if not row["carried disposition"].startswith(
            "carried open debt for the long-lived cleanup objective"
        ):
            fail(f"{rid} carried disposition prefix differs")
        for token in (
            "k1", "k18", "k19", "k20", "k21", "k22", "k23",
            "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k23_heap_classification.py",
            "2469148", "81516384", "377239", "14857960",
            "2091909", "66658424", "no target is marked met",
            "T-C3 is not met",
            "k24", "talma_k24", "current/OWNERSHIP_RELEASE.md",
            "current/test/k24_release.py", "current/test/k24_release_policy.py",
            "2480936", "9354", "2471582", "89288864", "7692632", "81596232",
            "55 blocks", "3080 bytes",
            "k25", "talma_k25", "current/test/k25_release.py",
            "2484236", "11714", "2472522", "89395592", "7771896", "81623696",
            "2353/79024", "2357/79136", "2356/69352",
            "borrow_reuse_tables", "1221/39072", "1131/30184", "1/9768",
            "1223/39136", "1133/30216", "1/9784", "0 blocks / 0 bytes",
            "1359508", "82 files", "78 retained tiers", "2 changed compiler-source files",
            "talma_k26", "current/OWNERSHIP_RELEASE.md",
            "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k26_release.py", "current/test/k26_release_policy.py",
            "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
            "193455/5749512", "7365/2074176", "193544/5742432", "7364/2057792",
            "4/26216", "2/16408", "2/9808", "0 blocks / 0 bytes",
            "1359822", "84 files", "79 retained tiers", "1 changed compiler-source file",
            "candidate 2 slice 2", "explicitly deferred",
            "candidate 3 root-drop implementation has not started",
            "no target is marked met", "T-C3 is not met",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in (
            'talma_k27', 'current/OWNERSHIP_RELEASE.md',
            'current/LIVE_HEAP_CLASSIFICATION.md', 'current/test/k27_release.py',
            'current/test/k27_release_policy.py', '2486446', '11738', '2474708',
            '89470584', '7798448', '81672136', '2485215', '11718', '2473497', '89426544',
            '7798112', '81628432', '19/304', '0/0', '1/16', '0 blocks / 0 bytes',
            '1359982', '86 files', '80 retained tiers', '1 changed compiler-source file',
            'current/lib/cmp/loader.talma',
            '23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7',
            'candidate 2 slice 2', 'explicitly deferred',
            'candidate 3 root-drop implementation has not started',
            'no target is marked met', 'T-C3 is not met',
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k27 token: {token}")
        for token in (
            'talma_k28', 'current/OWNERSHIP_RELEASE.md',
            'current/LIVE_HEAP_CLASSIFICATION.md', 'current/test/k28_release.py',
            'current/test/k28_release_policy.py', '2486446', '11738', '2474708',
            '89470584', '7798448', '81672136', '2488148', '11777', '2476371',
            '89532712', '7799496', '81733216', '37/888', '0/0', '19/456', '18/432',
            '1/24', '0 blocks / 0 bytes', '1360245', '88 files', '81 retained tiers',
            '1 changed compiler-source file', 'current/lib/cmp/loader.talma',
            '399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728',
            'candidate 2 slice 2', 'explicitly deferred',
            'candidate 3 root-drop implementation has not started',
            'no target is marked met', 'T-C3 is not met',
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k28 token: {token}")
    f079 = by_id.get("F079")
    if f079 is None or f079["status"] != "resolved" or f079["source"] != "closure:3":
        fail("F079 row is not resolved closure:3")
    if "rows=79" not in findings or "closure=3" not in findings:
        fail("findings register missing rows=79 or closure=3")
    milestone = read(root, MILESTONE)
    if MET_CLAIM_PATTERN.search(milestone):
        fail("milestone carries a positive T-C3 met claim")
    if any(line.startswith("| T-C4 |") for line in milestone.splitlines()):
        fail("milestone active target table carries a T-C4 row")
    if len([line for line in milestone.splitlines() if line.startswith("| T-C3 |")]) != 1:
        fail("milestone active T-C3 row count is not 1")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--report", default=None)
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    record = read(root, RECORD)
    parsed_callers, parsed_sizes, parsed_fams = parse_record(record)
    if args.report:
        report_path = pathlib.Path(args.report)
        try:
            report = report_path.read_text(encoding="utf-8")
        except OSError as exc:
            fail(f"cannot read report: {exc}")
        totals, rep_sizes, rep_callers = parse_report(report)
        rep_caller_map = {sym: (b, y) for sym, b, y in rep_callers}
        rec_caller_map = {sym: (b, y) for sym, b, y, _ in parsed_callers}
        if rec_caller_map != rep_caller_map:
            missing = sorted(set(rep_caller_map) - set(rec_caller_map))
            extra = sorted(set(rec_caller_map) - set(rep_caller_map))
            wrong = sorted(
                sym for sym in set(rep_caller_map) & set(rec_caller_map)
                if rep_caller_map[sym] != rec_caller_map[sym]
            )
            fail(
                "record caller rows differ from report: "
                f"missing={missing[:3]} extra={extra[:3]} wrong={wrong[:3]}"
            )
        rep_size_map = {sz: (b, y) for sz, b, y in rep_sizes}
        rec_size_map = {sz: (b, y) for sz, b, y in parsed_sizes}
        if rec_size_map != rep_size_map:
            fail("record size-class rows differ from report")
        scan_clif(root)
        print(
            "K23 HEAP CLASSIFICATION OK: report_valid=yes "
            f"caller_symbols={len(parsed_callers)} size_classes={len(parsed_sizes)} "
            f"families={len(parsed_fams)} blocks={TOTAL_BLOCKS} bytes={TOTAL_BYTES} "
            "unknown=0"
        )
        return 0
    check_root(root)
    print(
        "K23 HEAP CLASSIFICATION OK: "
        f"sections={len(RECORD_SECTIONS)} tokens={len(RECORD_TOKENS)} "
        f"current_files={CURRENT_FILE_COUNT} retained_tiers={RETAINED_TIER_COUNT} "
        f"k23_files={K23_FILE_COUNT} k22_files={RETAINED_TIER_FILE_COUNT} modules={CMP_MODULES} "
        f"compiler_sources={COMPILER_SOURCES} source_changed=borrow,rc "
        "callers=168 size_classes=69 families=12 rows=79 closure=3 "
        "f049_f070=carried f079=resolved t_c3=not_met"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
