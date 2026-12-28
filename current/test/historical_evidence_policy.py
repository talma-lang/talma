#!/usr/bin/env python3
"""Active policy for historical evidence retained by the gate architecture reset, stored loader record release, loader allocation record release, loader return tuple release, per-module localAll pair and list release, loader root and include-dir pair and list release, loader context internal-list release, talma_k39 measurement/docs record, the record-only talma_k48 STOP tier, the talma_k49 T-W3 combined lowering tier, the record-only talma_k50 STOP tier, and the talma_k51 immediate-parent compiler benchmark policy tier.

Checks semantic historical assertions that remain live outside the manifest hash
audit: k20 growth source allowlist and fixture/runner contract, k22 guard shapes
and runner tokens, k23 static CLIF walker counts, no positive T-C3 met claim, no
active T-C4 row, and no candidate 3 root-drop marker. The manifest audit covers
the full fixed record bytes and token lists. Reads static files only; --self-test
runs fire-on-fault arms in a temporary tree.
"""

import argparse
import hashlib
import json
import pathlib
import re
import shutil
import sys
import tempfile
from collections import Counter

RECORD = "current/OWNERSHIP_RELEASE.md"
TRIAGE = "current/INVALID_READ_TRIAGE.md"
LIVE = "current/LIVE_HEAP_CLASSIFICATION.md"
FINDINGS = "docs/FINDINGS.md"
MILESTONE = "docs/PERFORMANCE_MILESTONE.md"
MANIFEST = "current/frozen_history_manifest.json"
FIXTURE = "current/test/k20_growth_ownership.talma"
RUNNER = "current/test/k20_growth_release.py"
K22_RUNNER = "tiers/talma_k35/test/k22_valgrind_triage.py"

K20_TITLE = "# talma_k20 candidate 1 ownership release record"
K20_NEXT = "# talma_k21 output and source-buffer release record"
K20_SECTIONS = (
    K20_TITLE,
    "## Scope and rotation",
    "## Fixed-point protocols",
    "## Raw-alias audit",
    "## Fixture and release evidence",
    "## Before and after compiler evidence",
    "## Valgrind and instrument limits",
    "## Outcome, findings, and falsifier",
)
K20_TOKENS = (
    "talma_k20", "talma_k19", "tiers/talma_k19/", "copy identity 67/67",
    "67 pinned sha256 rows", "73 retained tiers", "71 files",
    "1351978", "70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240",
    "3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667",
    "04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212",
    "base-only source allowlist", "clif_A == clif_B == clif_C == current/frozen.clif",
    "clif_A != clif_B", "inherited active-pass", "malloc=26 free=0 live=26",
    "malloc=26 free=12 live=14", "release assertion failed as expected",
    "release assertion passed", "fault compiler", "OUTCOME T-C3=not met",
    "no target is marked met", "rows=79", "closure=3", "F049", "F070",
    "carried", "F079", "resolved", "Falsifier:",
)
K20_FIXTURE_TOKENS = (
    "bufNew", "bufPush", "bufPushBytes", "listNew", "listPush",
    "bufData", "listGet", "K20 GROWTH OK",
)
K20_RUNNER_TOKENS = (
    "EXPECTED_FREES = 12", "EXPECTED_MALLOC = 26", "EXPECTED_LIVE = 14",
    "(let _ (free oldData)", "--expect-fail", "--expect-pass", "valgrind",
    "--leak-check=no", "fault_compiler", "invalid_free", "double_free",
)
K22_TITLE = "# talma_k22 compiler invalid-read triage record"
K22_SECTIONS = (
    "## k22 scope and rotation",
    "## Triage context groups",
    "## Root cause and source mapping",
    "## Guard fix and audit",
    "## Before-after and fault evidence",
    "## Inherited pin adaptations",
    "## Instrument limits and falsifier",
    "## Outcome and findings",
)
K22_TOKENS = (
    "talma_k22", "talma_k21", "tiers/talma_k21/", "copy identity 73/73",
    "73 pinned sha256 rows", "75 retained tiers", "76 files",
    "current/INVALID_READ_TRIAGE.md", "current/test/k22_valgrind_triage.py",
    "current/test/k22_valgrind_policy.py", "K22 VALGRIND TRIAGE OK",
    "K22 INVALID READ POLICY OK", "1357044",
    "c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0",
    "30772 errors from 52 contexts", "30811 errors from 52 contexts",
    "0 errors from 0 contexts", "63 errors from 5 contexts",
    "valgrind_invalid_access_reported", "OUTCOME T-C3=not met",
    "no target is marked met", "Falsifier:",
)
FORBIDDEN_OLD_GUARDS = (
    "(if (iand (icmpEq (tagOf a) (tagTVar)) (sliceEq np nl (tVarNp a) (tVarNl a)))",
    "(if (iand (icmpEq (tagOf val) (tagTVar)) (sliceEq np nl (tVarNp val) (tVarNl val)))",
    "(if (iand (sliceEqCstr cnp cnl (addrOf synthIncRc))",
    "(if (iand (icmpEq (tagOf val) (tagTVar)) (borrowEnvHas be (tVarNp val) (tVarNl val)))",
    "(if (iand (icmpEq (tagOf (pTy p)) (tagDataType))",
    "(if (iand (icmpEq (tagOf val) (tagTVar)) (sliceEq (tVarNp val) (tVarNl val) pnp pnl))",
    "(if (iand (ior (icmpEq (tagOf d) (tagTCall))",
)
REQUIRED_GUARD_SHAPES = {
    "lib/cmp/borrow.talma": ("(let isAlias", "(let isArgVar"),
    "lib/cmp/rc.talma": (
        "(if (icmpEq (tagOf a0) (tagTVar))",
        "(if (icmpEq vtag (tagTVar))",
        "(if (icmpEq (tagOf g) (tagTVar))",
    ),
    "lib/cmp/reuse.talma": ("(let pty (pTy p)", "(let dtag (tagOf d)"),
}
K22_RUNNER_TOKENS = (
    "K22 VALGRIND TRIAGE OK", "K22 VALGRIND TRIAGE FAIL",
    "K22 VALGRIND TRIAGE SKIP", "status=skip", "reason=valgrind_not_installed",
    "30772", "30811", "63", "reverted_fix", "clean_pin_ok",
    "--validate-report", "valgrind", "--leak-check=no", "--leak-check=full",
    "tiers/talma_k21", "lib/cmp/borrow.talma",
)
LIVE_TOKENS = (
    "2478444", "9296", "2469148", "89205616", "7689232", "81516384",
    "size_classes=69", "caller_symbols=168", "unknown_blocks=0 unknown_bytes=0",
    "t_c3_required_frees=2468148", "t_c4_infeasible=ok",
    "11 `talmaDropT` walker definitions",
    "78 walker function-signature references",
    "153 `talmaIncRc` function-signature references",
)
FORBIDDEN_DROP_MARKERS = (
    "talmaDropProgram", "dropProgramRoot", "freeProgramRoot", "root_drop_impl",
    "candidate 3 root-drop path implemented",
    "candidate 3 root-drop implementation complete",
    "candidate 3 root-drop implementation landed",
)
K37_RECORD_TOKENS = (
    "talma_k37", "stored loader record tuple cell release", "tiers/talma_k36/",
    "copy identity 82/82", "82 pinned sha256 rows", "90 retained tiers", "83 files",
    "1 changed compiler-source file", "18 unchanged compiler source files",
    "19 compiler source files", "current/lib/cmp/loader.talma",
    "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a",
    "f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f",
    "current/test/loader_stored_records_release.py", "K37 RELEASE OK", "K37a",
    "B-STORED-RECORDS", "1364180",
    "1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e",
    "454/14528", "23/368", "9/216", "486/15112", "6/120", "32/840", "31/816",
    "mlCollectExportNamesGo", "mlCollectExternName", "mlMergeExternForm",
    "mlFreeStoredCellsGo", "mlFreeStoredCells", "mlFreeModuleStoredCellsGo",
    "mlReleaseStoredRecords", "stale element pointers",
    "`raw_buf_list` process-lifetime owner contract", "leak-check trigger",
    "--leak-check=no", "leak_cleanliness=not_asserted",
    "single-input limitation", "current/test/k14_select_probe.talma",
    "OUTCOME T-C3=not met", "no target is marked met", "T-C3 is not met",
    "rows=79", "closure:3", "F049", "F070", "carried", "F079", "resolved",
    "candidate 2 slice 2", "non-escaping transient builders", "escape analysis",
    "explicitly deferred", "remaining-debt note",
    "candidate 3 root-drop implementation has not started",
    "no timing threshold", "no CI timing assertion",
)
K37_OWNERSHIP_SECTIONS = (
    "# talma_k37 stored loader record tuple cell release",
    "## k37 scope and rotation",
    "## k37 stored record ownership and escape contract",
    "## k37 fixed-point protocols",
    "## k37 release evidence and fault isolation",
    "## k37 valgrind, leak-check trigger, and instrument limits",
    "## k37 compiler benchmark",
    "## k37 outcome, findings, and falsifier",
)
K37_LIVE_HEADING = "## talma_k37 stored loader record tuple cell release"
K37_MULTI_HEADING = "## talma_k37 stored loader record tuple cell release multi-compile baseline"

MET_CLAIM_PATTERN = re.compile(
    r"(?i)\bT-C3\b[^\n]{0,80}\b(?:is|are|was|were)\s+(?:now\s+)?met\b"
    r"|\bT-C3\s*=\s*met\b|\bT-C3\s+met\b"
)


class PolicyError(Exception):
    pass


def fail(message):
    raise PolicyError(message)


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


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_no_met_claim(label, text):
    match = MET_CLAIM_PATTERN.search(text)
    if match:
        fail(f"{label} carries positive T-C3 met claim: {match.group(0)}")


def check_k20_record(root):
    record = read(root, RECORD)
    if K20_NEXT not in record:
        fail("k20 record boundary marker missing")
    body = record.split(K20_NEXT, 1)[0]
    for section in K20_SECTIONS:
        count = body.count(section + "\n")
        if count != 1:
            fail(f"k20 record section {section} count is {count} expected 1")
    order = [body.index(section + "\n") for section in K20_SECTIONS]
    if order != sorted(order):
        fail("k20 record sections are not in order")
    require_tokens("k20 record", body, K20_TOKENS)
    check_no_met_claim("k20 record", body)


def check_k20_sources(root):
    k20 = root / "tiers" / "talma_k20"
    k19 = root / "tiers" / "talma_k19"
    k21 = root / "tiers" / "talma_k21"
    k22 = root / "tiers" / "talma_k22"
    k23 = root / "tiers" / "talma_k23"
    for tdir in (k19, k20, k21, k22, k23):
        if not tdir.is_dir():
            fail(f"missing retained tier for historical evidence: {tdir.name}")
    base_text = (k22 / "lib" / "cmp" / "base.talma").read_text(encoding="utf-8")
    if base_text.count("(let _ (free oldData)") != 2:
        fail("base.talma free-old site count is not 2")
    if '(extern "free"' not in base_text:
        fail("base.talma missing free extern")
    k20_base_text = (k20 / "lib" / "cmp" / "base.talma").read_text(encoding="utf-8")
    if k20_base_text.count("(let _ (free oldData)") != 2:
        fail("k20 base.talma free-old site count is not 2")
    if '(extern "free"' not in k20_base_text:
        fail("k20 base.talma missing free extern")
    expected = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in sorted((k20 / "lib" / "cmp").glob("*.talma"))
    ]
    if len(expected) != 19:
        fail(f"compiler source count is {len(expected)} expected 19")
    changed = [
        rel for rel in expected
        if not (k19 / rel).is_file() or (k20 / rel).read_bytes() != (k19 / rel).read_bytes()
    ]
    if changed != ["lib/cmp/base.talma"]:
        fail(f"k20 base-only source allowlist changed files: {changed}")
    k21_changed = sorted(
        rel for rel in expected
        if (k21 / rel).read_bytes() != (k20 / rel).read_bytes()
    )
    if k21_changed != ["lib/cmp/base.talma", "lib/cmp/loader.talma", "src/compiler.talma"]:
        fail(f"k21 source allowlist changed files: {k21_changed}")
    k22_changed = sorted(
        rel for rel in expected
        if (k22 / rel).read_bytes() != (k21 / rel).read_bytes()
    )
    if k22_changed != ["lib/cmp/borrow.talma", "lib/cmp/rc.talma", "lib/cmp/reuse.talma"]:
        fail(f"k22 source allowlist changed files: {k22_changed}")
    k23_changed = sorted(
        rel for rel in expected
        if (k23 / rel).read_bytes() != (k22 / rel).read_bytes()
    )
    if k23_changed:
        fail(f"k23 source allowlist changed files: {k23_changed}")
    if len((k20 / "frozen.clif").read_bytes()) != 1351978:
        fail("retained k20 seed size differs")
    if sha256_file(k20 / "frozen.clif") != "70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240":
        fail("retained k20 seed sha256 differs")
    if sha256_file(k20 / "lib" / "cmp" / "base.talma") != "3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667":
        fail("retained k20 base.talma sha256 differs")
    if sha256_file(k20 / "src" / "compiler.talma") != "04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212":
        fail("retained k20 src/compiler.talma sha256 differs")


def check_k20_fixture_runner(root):
    fixture = read(root, FIXTURE)
    require_tokens("k20 growth fixture", fixture, K20_FIXTURE_TOKENS)
    if re.search(r"\((?:bufNew|listNew)\s+0\s*\)", fixture):
        fail("growth fixture uses cap-0 growth")
    runner = read(root, RUNNER)
    require_tokens("k20 growth runner", runner, K20_RUNNER_TOKENS)


def check_k22(root):
    record = read(root, TRIAGE)
    if record.count(K22_TITLE + "\n") != 1:
        fail("k22 triage record heading count is not 1")
    start = record.index(K22_TITLE + "\n")
    body = record[start:]
    for section in K22_SECTIONS:
        count = body.count(section + "\n")
        if count != 1:
            fail(f"k22 triage record section {section} count is {count} expected 1")
    order = [body.index(section + "\n") for section in K22_SECTIONS]
    if order != sorted(order):
        fail("k22 triage record sections are not in order")
    require_tokens("k22 triage record", body, K22_TOKENS)
    check_no_met_claim("k22 triage record", body)
    if "/tmp/" in body:
        fail("k22 triage record carries a /tmp/ record path")
    for rel, need in REQUIRED_GUARD_SHAPES.items():
        text = normalize(read(root, "tiers/talma_k22/" + rel))
        for token in need:
            if normalize(token) not in text:
                fail(f"{rel} missing nested guard shape: {token}")
        for forbidden in FORBIDDEN_OLD_GUARDS:
            if normalize(forbidden) in text:
                fail(f"{rel} carries reverted eager guard: {forbidden}")
    runner = read(root, K22_RUNNER)
    require_tokens("k22 triage runner", runner, K22_RUNNER_TOKENS)


def check_k23(root):
    live = read(root, LIVE)
    require_tokens("live heap classification", live, LIVE_TOKENS)
    clif = read(root, "current/frozen.clif")
    defs = len(re.findall(r"(?m)^function %talmaDropT", clif))
    refs = len(re.findall(r"= %talmaDropT", clif))
    inc = len(re.findall(r"= %talmaIncRc ", clif))
    per = Counter(re.findall(r"= %talmaDropT\$\$cmp_2ftypes\$\$(\w+) ", clif))
    if defs != 11 or refs != 94 or inc != 155:
        fail(f"static scan counts are defs={defs} refs={refs} inc={inc} expected 11/94/155")
    if sum(per.values()) != 94:
        fail("static per-type walker reference sum is not 94")


def check_records_hygiene(root):
    for rel in (
        RECORD, TRIAGE, LIVE, "current/MULTI_COMPILE_BASELINE.md",
        "current/GATE_COST.md", "current/COMPILER_BENCHMARK.md",
        FINDINGS, MILESTONE,
    ):
        check_no_met_claim(rel, read(root, rel))
    milestone = read(root, MILESTONE)
    if any(line.startswith("| T-C4 |") for line in milestone.splitlines()):
        fail("milestone active target table carries a T-C4 row")
    if len([line for line in milestone.splitlines() if line.startswith("| T-C3 |")]) != 1:
        fail("milestone active T-C3 row count is not 1")
    for rel in ("current/src/compiler.talma", "current/lib/cmp/types.talma", RECORD):
        text = read(root, rel)
        for marker in FORBIDDEN_DROP_MARKERS:
            if marker in text:
                fail(f"{rel} carries forbidden candidate 3 drop marker: {marker}")
    findings = read(root, FINDINGS)
    rows = [
        line for line in findings.splitlines()
        if line.startswith("| ") and re.match(r"^\| F[0-9]{3} ", line)
    ]
    if len(rows) != 79:
        fail(f"docs/FINDINGS.md row count is {len(rows)} expected 79")


def check_manifest_fixed_records(root):
    try:
        manifest = json.loads(read(root, MANIFEST))
    except ValueError as exc:
        fail(f"manifest is not valid JSON: {exc}")
    records = manifest.get("fixed_records")
    if not isinstance(records, list) or len(records) != 6:
        fail("manifest fixed_records entry count differs from 6")
    paths = sorted(entry.get("path", "") for entry in records)
    expected = sorted((
        "current/COMPILER_BENCHMARK.md", "current/GATE_COST.md",
        "current/INVALID_READ_TRIAGE.md", "current/LIVE_HEAP_CLASSIFICATION.md",
        "current/MULTI_COMPILE_BASELINE.md", "current/OWNERSHIP_RELEASE.md",
    ))
    if paths != expected:
        fail(f"manifest fixed_records paths differ: {paths}")
    for entry in records:
        if not entry.get("tokens") or not entry.get("sha256"):
            fail(f"manifest fixed record lacks tokens or hash: {entry.get('path')}")


K37_LIVE_TOKENS = (
    "talma_k37", "stored loader record tuple cell release", "tiers/talma_k36/",
    "copy identity 82/82", "82 pinned sha256 rows", "90 retained tiers", "83 files",
    "1 changed compiler-source file", "current/lib/cmp/loader.talma",
    "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a",
    "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54",
    "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77",
    "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
    "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c",
    "1364180", "1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e",
    "current/test/loader_stored_records_release.py", "K37 RELEASE OK",
    "mlFreeStoredCellsGo", "mlFreeStoredCells", "mlFreeModuleStoredCellsGo",
    "mlReleaseStoredRecords", "mlCollectExternName", "mlMergeExternForm",
    "454/14528", "23/368", "9/216", "486/15112", "6/120", "32/840", "31/816",
    "stale element pointers", "`raw_buf_list` process-lifetime owner contract",
    "leak-check trigger", "--leak-check=no", "single-input limitation",
    "current/test/k14_select_probe.talma", "OUTCOME T-C3=not met",
    "F049", "F070", "carried", "F079", "resolved", "closure:3", "rows=79",
    "candidate 2 slice 2", "remaining-debt note",
    "candidate 3 root-drop implementation has not started",
    "no timing threshold", "no CI timing assertion",
)
K37_MULTI_TOKENS = (
    "talma_k37", "stored loader record tuple cell release", "tiers/talma_k36/",
    "copy identity 82/82", "82 pinned sha256 rows", "90 retained tiers", "83 files",
    "1 changed compiler-source file", "current/lib/cmp/loader.talma",
    "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a",
    "current/test/loader_stored_records_release.py", "K37 RELEASE OK",
    "1364180", "1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e",
    "6/120", "0/0", "3/48", "3/72",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790", "16491",
    "zero invalid free and zero double free", "series_identical=yes",
    "fault_per_cycle_malloc_equality=yes", "OUTCOME T-C3=not met",
    "F049", "F070", "carried", "F079", "resolved", "closure:3", "rows=79",
    "candidate 2 slice 2", "candidate 3 root-drop implementation has not started",
    "no timing threshold", "no CI timing assertion",
)


def check_k37(root):
    record = read(root, RECORD)
    for section in K37_OWNERSHIP_SECTIONS:
        count = record.count(section + "\n")
        if count != 1:
            fail(f"k37 ownership record section {section} count is {count} expected 1")
    order = [record.index(section + "\n") for section in K37_OWNERSHIP_SECTIONS]
    if order != sorted(order):
        fail("k37 ownership record sections are not in order")
    require_tokens("k37 ownership record", record, K37_RECORD_TOKENS)
    check_no_met_claim("k37 ownership record", record)
    live = read(root, LIVE)
    if live.count(K37_LIVE_HEADING + "\n") != 1:
        fail("k37 live-heap heading count is not 1")
    live_body = live[live.index(K37_LIVE_HEADING + "\n"):]
    require_tokens("k37 live-heap record", live_body, K37_LIVE_TOKENS)
    check_no_met_claim("k37 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K37_MULTI_HEADING + "\n") != 1:
        fail("k37 multi-compile heading count is not 1")
    multi_body = multi[multi.index(K37_MULTI_HEADING + "\n"):]
    require_tokens("k37 multi-compile record", multi_body, K37_MULTI_TOKENS)
    check_no_met_claim("k37 multi-compile record", multi_body)
    loader = read(root, "current/lib/cmp/loader.talma")
    for token in (
        "(defn mlFreeStoredCellsGo ((lst i64)",
        "(defn mlFreeStoredCells ((lst i64)",
        "(defn mlFreeModuleStoredCellsGo ((mods i64)",
        "(defn mlReleaseStoredRecords ((ctx i64)",
        "(let _ (mlReleaseStoredRecords ctx)",
        "(tuple forms2 tp tl srcs)",
    ):
        if token not in loader:
            fail(f"current/lib/cmp/loader.talma missing stored release shape: {token}")
    if loader.count("(mlReleaseStoredRecords ctx)") != 1:
        fail("current/lib/cmp/loader.talma mlReleaseStoredRecords call count is not 1")
    if loader.index("(let _ (mlReleaseStoredRecords ctx)") > loader.index("(tuple forms2 tp tl srcs)"):
        fail("current/lib/cmp/loader.talma release does not run after captures")
    helper_block = loader[loader.index("(defn mlFreeStoredCellsGo"):loader.index("; --- Loader allocation record release ---")]
    if "listData" in helper_block or "listState" in helper_block or "loadI64 (iadd e" in helper_block:
        fail("current/lib/cmp/loader.talma stored helper frees list storage or reads tuple fields")
    if helper_block.count("(free e)") != 1:
        fail("current/lib/cmp/loader.talma stored helper free(e) count is not 1")




K38_RECORD_TOKENS = (
    "talma_k38", "loader allocation record release", "tiers/talma_k37/",
    "copy identity 83/83", "83 pinned sha256 rows", "91 retained tiers", "84 files",
    "1 changed compiler-source file", "18 unchanged compiler source files",
    "19 compiler source files", "current/lib/cmp/loader.talma",
    "1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609",
    "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a",
    "current/test/loader_alloc_records_release.py", "K38 RELEASE OK", "K38a",
    "B-LOADER-ALLOC-RECORDS", "current/test/loader_stored_records_release.py",
    "mlFreeEntryCellsGo", "mlFreeEntryCells", "mlFreeModuleAllocRecordsGo",
    "mlFreeContextRecord", "mlReleaseAllocRecords",
    "12792/1024144", "12797/1024544", "19/2280", "12777/1022160", "1/104",
    "24/1984", "22/1760", "1/120", "80/6504", "87/7064", "source_entry_growth=5/400",
    "2508929", "19031", "2489898", "90264696", "7966712", "82297984",
    "2515635", "31868", "2483767", "90486688", "8992288", "81494400",
    "2477106", "2496564",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790", "16491",
    "280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985", "15441",
    "b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d", "28776",
    "f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3", "28336",
    "1/1", "21/5", "30811/52", "0 errors from 0 contexts",
    "leak-check trigger", "--leak-check=no", "stale element pointers",
    "`raw_buf_list` process-lifetime owner contract", "single-input limitation",
    "current/test/k14_select_probe.talma", "current/test/k9_compiler_probe.talma",
    "current/test/k11_inline_probe.talma", "pre-cleanup snapshot",
    "no post-cleanup snapshot", "OUTCOME T-C3=not met", "no target is marked met",
    "T-C3 is not met", "rows=79", "closure:3", "F049", "F070", "carried",
    "F079", "resolved", "candidate 2 slice 2", "non-escaping transient builders",
    "escape analysis", "explicitly deferred", "remaining-debt note",
    "candidate 3 root-drop implementation has not started", "no timing threshold",
    "no CI timing assertion", "no compiler pass or translation rule changed",
    "0.188823", "0.172013", "-8.90%", "+57841.82%", "self-compile free",
)
K38_OWNERSHIP_SECTIONS = (
    "# talma_k38 loader allocation record release",
    "## k38 scope and rotation",
    "## k38 loader allocation record ownership and escape contract",
    "## k38 fixed-point protocols",
    "## k38 release evidence and fault isolation",
    "## k38 valgrind, leak-check trigger, and instrument limits",
    "## k38 compiler benchmark",
    "## k38 outcome, findings, and falsifier",
)
K38_LIVE_HEADING = "## talma_k38 loader allocation record release"
K38_MULTI_HEADING = "## talma_k38 loader allocation record release multi-compile baseline"
K38_LIVE_TOKENS = (
    "talma_k38", "loader allocation record release", "tiers/talma_k37/",
    "copy identity 83/83", "83 pinned sha256 rows", "91 retained tiers", "84 files",
    "1 changed compiler-source file", "current/lib/cmp/loader.talma",
    "1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609",
    "1366982", "dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae",
    "12792/1024144", "12797/1024544", "12777/1022160", "19/2280", "1/104",
    "24/1984", "22/1760", "1/120", "80/6504", "87/7064", "8,249/131,984",
    "8,267/132,272", "1/32",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "2508929", "19031", "2489898", "90264696", "7966712", "82297984",
    "2515635", "31868", "2483767", "90486688", "8992288", "81494400",
    "OUTCOME T-C3=not met", "rows=79", "closure:3", "F049", "F070", "carried",
    "F079", "resolved", "candidate 2 slice 2", "remaining-debt note",
    "candidate 3 root-drop implementation has not started", "0 errors from 0 contexts",
    "21/5", "30811/52", "1/1", "leak-check trigger", "--leak-check=no",
    "single-input limitation", "current/test/k14_select_probe.talma",
    "no post-cleanup snapshot", "stale element pointers",
    "`raw_buf_list` process-lifetime owner contract", "no timing threshold",
    "no CI timing assertion",
)
K38_MULTI_TOKENS = (
    "talma_k38", "loader allocation record release", "tiers/talma_k37/",
    "copy identity 83/83", "83 pinned sha256 rows", "91 retained tiers", "84 files",
    "1 changed compiler-source file", "current/lib/cmp/loader.talma",
    "1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609",
    "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a",
    "current/test/loader_alloc_records_release.py", "K38 RELEASE OK",
    "1366982", "dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae",
    "24/1984", "1/120", "22/1760", "1/104", "80/6504", "87/7064",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790", "16491",
    "zero invalid free and zero double free", "series_identical=yes",
    "fault_per_cycle_malloc_equality=yes", "OUTCOME T-C3=not met",
    "pre-cleanup snapshot", "no post-cleanup snapshot",
    "F049", "F070", "carried", "F079", "resolved", "closure:3", "rows=79",
    "candidate 2 slice 2", "candidate 3 root-drop implementation has not started",
    "no timing threshold", "no CI timing assertion",
)


def check_k38(root):
    record = read(root, RECORD)
    for section in K38_OWNERSHIP_SECTIONS:
        count = record.count(section + "\n")
        if count != 1:
            fail(f"k38 ownership record section {section} count is {count} expected 1")
    order = [record.index(section + "\n") for section in K38_OWNERSHIP_SECTIONS]
    if order != sorted(order):
        fail("k38 ownership record sections are not in order")
    require_tokens("k38 ownership record", record, K38_RECORD_TOKENS)
    check_no_met_claim("k38 ownership record", record)
    live = read(root, LIVE)
    if live.count(K38_LIVE_HEADING + "\n") != 1:
        fail("k38 live-heap heading count is not 1")
    live_body = live[live.index(K38_LIVE_HEADING + "\n"):]
    require_tokens("k38 live-heap record", live_body, K38_LIVE_TOKENS)
    check_no_met_claim("k38 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K38_MULTI_HEADING + "\n") != 1:
        fail("k38 multi-compile heading count is not 1")
    multi_body = multi[multi.index(K38_MULTI_HEADING + "\n"):]
    require_tokens("k38 multi-compile record", multi_body, K38_MULTI_TOKENS)
    check_no_met_claim("k38 multi-compile record", multi_body)
    loader = read(root, "current/lib/cmp/loader.talma")
    for token in (
        "(defn mlFreeEntryCellsGo ((lst i64)",
        "(defn mlFreeEntryCells ((lst i64)",
        "(defn mlFreeModuleAllocRecordsGo ((order i64)",
        "(defn mlFreeContextRecord ((ctx i64)",
        "(defn mlReleaseAllocRecords ((ctx i64)",
        "(let _ (mlReleaseStoredRecords ctx)",
        "(let _ (mlReleaseAllocRecords ctx)",
        "(let _ (mlFreeContextRecord ctx)",
        "(tuple forms2 tp tl srcs)",
        "(tuple forms 0 0 srcs)",
    ):
        if token not in loader:
            fail(f"current/lib/cmp/loader.talma missing alloc release shape: {token}")
    if loader.count("(mlReleaseAllocRecords ctx)") != 1:
        fail("current/lib/cmp/loader.talma mlReleaseAllocRecords call count is not 1")
    if loader.index("(let _ (mlReleaseStoredRecords ctx)") > loader.index("(let _ (mlReleaseAllocRecords ctx)"):
        fail("current/lib/cmp/loader.talma alloc release does not run after stored release")
    if loader.index("(let _ (mlReleaseAllocRecords ctx)") > loader.index("(tuple forms2 tp tl srcs)"):
        fail("current/lib/cmp/loader.talma alloc release does not run after captures")
    stdin_idx = loader.index("(tuple forms 0 0 srcs)")
    if loader.rindex("(let _ (mlFreeContextRecord ctx)", 0, stdin_idx) > stdin_idx:
        fail("current/lib/cmp/loader.talma stdin context release ordering differs")
    helper_block = (
        loader[loader.index("(defn mlFreeEntryCellsGo"):loader.index("; Free each fresh mlPair cell")]
        + loader[loader.index("; Free each module's localAll pair cells"):loader.index("; Free each roots-list pair cell")]
    )
    ctx_helper = loader[loader.index("(defn mlFreeContextRecord"):loader.index("; Release the loader allocation records")]
    if helper_block.count("(free e)") != 1 or helper_block.count("(free m)") != 1 or ctx_helper.count("(free ctx)") != 1:
        fail("current/lib/cmp/loader.talma alloc helper free counts differ")
    if any(bad in helper_block for bad in ("listData", "listState")):
        fail("current/lib/cmp/loader.talma alloc helper frees list storage")

K40_CORE_TOKENS = (
    'talma_k40', 'caller-owned mlLoadProgram return tuple release', 'mlLoadProgram return tuple release',
    'tiers/talma_k39/', 'copy identity 84/84', '84 pinned sha256 rows', '93 retained tiers',
    '85 files', '1 changed compiler-source file', '18 unchanged compiler source files',
    '19 compiler source files', 'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/lib/cmp/loader.talma',
    '1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609',
    'current/test/multi_compile_driver.talma',
    '5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec',
    'current/test/loader_return_tuple_release.py', 'K40 RELEASE OK', 'K40a', 'B-LOADER-RETURN-TUPLE',
    'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md', 'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py', 'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py', 'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py', 'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    '1366982', 'dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae',
    '1367066', '28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce',
    '1365668', '14f518ccad80d6a707a72f45493b5894eab2cb8dbfdefcea564b858eb0d9ac13',
    'clif_A != clif_B', 'clif_A == clif_B == clif_C == current/frozen.clif',
    'mlLoadProgram', '1/32', '0/0', 'mlPair', '8,267/132,272', '8,269/132,304',
    'mlAlloc', 'stored rows remain 0/0', '1 block / 32 bytes',
    'removed_caller_free', 'removed_driver_free', 'double_free', 'before_read',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790', '16491',
    '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3', '28336',
    '1/1', '21/5', '30811/52', '0 errors from 0 contexts', '--leak-check=no',
    'leak-check trigger', 'no leak cleanliness is claimed', 'single-input limitation',
    'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma',
    'current/test/k11_inline_probe.talma', 'pre-cleanup snapshot', 'no post-cleanup snapshot',
    '0.190886', '0.177739', '-6.89%', '+57856.36%', 'self-compile free',
    'no compiler pass or translation rule changed', 'no non-free metric above 10%',
    'OUTCOME T-C3=not met', 'no target is marked met', 'T-C3 is not met',
    'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved',
    'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis',
    'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena', 'no timing threshold', 'no CI timing assertion',
    'no workload rerun in k40', 'k31 workload record preserved',
)
K40_OWNERSHIP_SECTIONS = (
    '# talma_k40 mlLoadProgram return tuple release',
    '## k40 scope and rotation',
    '## k40 ownership and escape contract',
    '## k40 fixed-point protocols',
    '## k40 release evidence and fault isolation',
    '## k40 valgrind, leak-check trigger, and instrument limits',
    '## k40 compiler benchmark',
    '## k40 outcome, findings, and falsifier',
)
K40_LIVE_HEADING = '## talma_k40 mlLoadProgram return tuple release'
K40_MULTI_HEADING = '## talma_k40 mlLoadProgram return tuple release multi-compile baseline'

K41_CORE_TOKENS = (
    'talma_k41', 'per-module localAll pair and list release', 'localAll pair and list release',
    'tiers/talma_k40/', 'copy identity 85/85', '85 pinned sha256 rows', '94 retained tiers',
    '86 files', '1 changed compiler-source file', '18 unchanged compiler source files',
    '19 compiler source files', 'current/lib/cmp/loader.talma',
    '238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5',
    '1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/test/multi_compile_driver.talma',
    '5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec',
    'current/test/loader_local_pairs_release.py', 'K41 RELEASE OK', 'K41a', 'B-LOADER-LOCAL-PAIRS',
    'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md', 'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py', 'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py', 'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py', 'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    '1367066', '28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce',
    '1368403', 'db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df',
    '1367005', '51d896f60f3b78081e52ff01cd8108b6c65a7f768d5dde6279d8ee8742003b69',
    'clif_A != clif_B', 'clif_A == clif_B == clif_C == current/frozen.clif',
    'mlPair', '8,269/132,304', '6,634/106,144',
    'listNew', '195,598/5,803,184', '195,844/5,810,360',
    'listGrow', '7,372/2,062,784', '7,356/2,043,520',
    'mlLoadProgram', '0/0', 'mlAlloc', 'stored rows remain 0/0',
    '1,645/26,320', '38/19,880', '1,683/46,200', '20/488', '18/19392',
    'removed_pair_frees', 'removed_list_frees', 'removed_both', 'double_free', 'before_read',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790', '16491',
    '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3', '28336',
    '19/1', '21/5', '30811/52', '0 errors from 0 contexts', '--leak-check=no',
    'leak-check trigger', 'no leak cleanliness is claimed', 'single-input limitation',
    'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma',
    'current/test/k11_inline_probe.talma', 'pre-cleanup snapshot', 'no post-cleanup snapshot',
    '0.224035', '0.211851', '-5.44%', '+60949.09%', 'self-compile free',
    'no compiler pass or translation rule changed', 'no non-free metric above 10%',
    'OUTCOME T-C3=not met', 'no target is marked met', 'T-C3 is not met',
    'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved',
    'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis',
    'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena', 'no timing threshold', 'no CI timing assertion',
    'no workload rerun in k41', 'k31 workload record preserved',
    'local_all_ownership', 'mod + 72', 'mlFreeLocalPairsList', 'mlPushLocalThen', 'mlModNew',
    '`mlParseCliArgs` include-dir pairs', 'mlFinishRoot', 'mlEnvAdd', 'mlTypeParamEnvGo',
    'raw_buf_list', 'raw_tuple_scratch', 'other_raw', 'transmutes', 'ctNameCell',
)

K41_OWNERSHIP_SECTIONS = (
    '# talma_k41 per-module localAll pair and list release',
    '## k41 scope and rotation',
    '## k41 ownership and escape contract',
    '## k41 fixed-point protocols',
    '## k41 release evidence and fault isolation',
    '## k41 valgrind, leak-check trigger, and instrument limits',
    '## k41 compiler benchmark',
    '## k41 outcome, findings, and falsifier',
)
K41_LIVE_HEADING = '## talma_k41 per-module localAll pair and list release'
K41_MULTI_HEADING = '## talma_k41 per-module localAll pair and list release multi-compile baseline'

K42_CORE_TOKENS = (
    'talma_k42', 'loader root and include-dir pair and list release',
    'root and include-dir pair and list release', 'tiers/talma_k41/', 'copy identity 86/86',
    '86 pinned sha256 rows', '95 retained tiers', '87 files', '1 changed compiler-source file',
    '18 unchanged compiler source files', '19 compiler source files',
    'current/lib/cmp/loader.talma',
    '2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d',
    '238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/test/multi_compile_driver.talma',
    '5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec',
    'current/test/loader_root_pairs_release.py', 'K42 RELEASE OK', 'K42a', 'B-LOADER-ROOT-PAIRS',
    'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md', 'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py', 'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py', 'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py', 'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py', '1368403',
    'db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df', '1369806',
    'cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a', '1368408',
    'd22489e6506be7ca5a79325245c24ce478abb8f4330eec4b5f0cc4a5839e6c41', 'clif_A != clif_B',
    'clif_A == clif_B == clif_C == current/frozen.clif', 'mlPair', '6,634/106,144', '6,640/106,240',
    'listNew', '195,844/5,810,360', '196,112/5,817,984', 'listGrow', '7,356/2,043,520',
    '7,358/2,043,648', 'mlLoadProgram', '0/0', 'mlAlloc', 'stored rows remain 0/0', '6/208', '2/32',
    '2/88', '6 blocks / 208 bytes', 'removed_pair_frees', 'removed_idirs_list_free',
    'removed_roots_list_free', 'removed_all', 'double_free', 'before_read',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790', '16491',
    '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3', '28336', '2/1', '1/1',
    '21/5', '30811/52', '0 errors from 0 contexts', '--leak-check=no', 'leak-check trigger',
    'no leak cleanliness is claimed', 'single-input limitation',
    'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma',
    'current/test/k11_inline_probe.talma', 'pre-cleanup snapshot', 'no post-cleanup snapshot',
    '0.192757', '0.175919', '-8.74%', '+60996.36%', 'self-compile free',
    'no compiler pass or translation rule changed', 'no non-free metric above 10%',
    'OUTCOME T-C3=not met', 'no target is marked met', 'T-C3 is not met', 'rows=79', 'closure:3',
    'F049', 'F070', 'carried', 'F079', 'resolved', 'candidate 2 slice 2',
    'non-escaping transient builders', 'escape analysis', 'explicitly deferred',
    'remaining-debt note', 'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena', 'no timing threshold', 'no CI timing assertion',
    'no workload rerun in k42', 'k31 workload record preserved', 'root_pairs_ownership',
    'mlFreeRootPairsGo', 'mlFreeListStateAndBacking', 'mlAppendPairs', 'mlParseCliArgs',
    'mlFinishRoot', 'mlFreeContextRecord', 'mlEnvAdd', 'mlTypeParamEnvGo', 'mlPushCopy',
    'raw_buf_list', 'raw_tuple_scratch', 'other_raw', 'transmutes', 'ctNameCell',
)

K42_OWNERSHIP_SECTIONS = (
    '# talma_k42 loader root and include-dir pair and list release',
    '## k42 scope and rotation',
    '## k42 ownership and escape contract',
    '## k42 fixed-point protocols',
    '## k42 release evidence and fault isolation',
    '## k42 valgrind, leak-check trigger, and instrument limits',
    '## k42 compiler benchmark',
    '## k42 outcome, findings, and falsifier',
)
K42_LIVE_HEADING = '## talma_k42 loader root and include-dir pair and list release'
K42_MULTI_HEADING = '## talma_k42 loader root and include-dir pair and list release multi-compile baseline'

K43_CORE_TOKENS = (
    'talma_k43', 'loader context internal-list release', 'context internal-list release',
    'tiers/talma_k42/', 'copy identity 87/87', '87 pinned sha256 rows', '96 retained tiers',
    '88 files', '1 changed compiler-source file', '18 unchanged compiler source files',
    '19 compiler source files', 'current/lib/cmp/loader.talma',
    '711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc',
    '2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d',
    'current/src/compiler.talma', '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/test/multi_compile_driver.talma',
    '5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec',
    'current/test/loader_context_lists_release.py', 'K43 RELEASE OK', 'K43a', 'B-LOADER-CONTEXT-LISTS',
    'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md', 'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py', 'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py', 'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py', 'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py', '1369806',
    'cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a', '1370177',
    'a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef', '1368779',
    'f74f9203d6d05182409420cc2a6ff33960e1afb7aa97a8e7c8820124310f0167', 'clif_A != clif_B',
    'clif_A == clif_B == clif_C == current/frozen.clif', 'mlPair', '6,640/106,240',
    'listNew', '196,112/5,817,984', '196,251/5,822,112', 'listGrow', '7,358/2,043,648',
    '7,355/2,043,008', 'mlLoadProgram', '0/0', 'mlAlloc', 'stored rows remain 0/0',
    '8/864', '4/560', '4/304', '2/48', '2/512', '3/176', '1/128', '5/224', '3/640',
    '8 blocks / 864 bytes', '8/416', '8/384', 'removed_loaded_order_list_frees',
    'removed_ext_forms_list_frees', 'removed_all', 'double_free', 'before_read',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790', '16491',
    '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3', '28336', '3/3', '22/6',
    '21/5', '30811/52', '0 errors from 0 contexts', '--leak-check=no', 'leak-check trigger',
    'no leak cleanliness is claimed', 'single-input limitation',
    'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma',
    'current/test/k11_inline_probe.talma', 'pre-cleanup snapshot', 'no post-cleanup snapshot',
    '0.192666', '0.178312', '-7.45%', '+61010.91%', 'self-compile free',
    'no compiler pass or translation rule changed', 'no non-free metric above 10%',
    'OUTCOME T-C3=not met', 'no target is marked met', 'T-C3 is not met', 'rows=79', 'closure:3',
    'F049', 'F070', 'carried', 'F079', 'resolved', 'candidate 2 slice 2',
    'non-escaping transient builders', 'escape analysis', 'explicitly deferred',
    'remaining-debt note', 'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena', 'no timing threshold', 'no CI timing assertion',
    'no workload rerun in k43', 'k31 workload record preserved', 'context_lists_ownership',
    'mlCtxNew', 'mlFreeContextRecord', 'mlFreeListStateAndBacking', 'mlReleaseStoredRecords',
    'mlReleaseAllocRecords', 'mlFreeStoredCells', 'mlEnvAdd', 'mlTypeParamEnvGo', 'mlPushCopy',
    'raw_buf_list', 'raw_tuple_scratch', 'other_raw', 'transmutes', 'ctNameCell',
)

K44_CORE_TOKENS = (
    'talma_k44',
    'L2 byte-induction fill peephole',
    'byte-induction fill peephole',
    'tiers/talma_k43/',
    'copy identity 88/88',
    '88 pinned sha256 rows',
    '97 retained tiers',
    '89 files',
    '1 changed compiler-source file',
    '18 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    '1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc',
    '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/test/byte_induction_fill.py',
    'K44 BYTE-INDUCTION OK',
    'K44a',
    'B-BYTE-INDUCTION-FILL',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    '1370177',
    'a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef',
    '1408892',
    '6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    '21193',
    '21211',
    '4007',
    '3999',
    '688',
    '706',
    '0.170755',
    '0.139730',
    '-18.17%',
    '0.095306',
    '1.47x',
    '0.67x',
    '0.200397',
    '0.183567',
    '-8.40%',
    '+61909.09%',
    'self-compile free',
    'no non-free metric above 10%',
    'T-W1',
    'c2_masked_accumulator',
    'band_retained',
    'constant_entry_index',
    'full_width_band_removed',
    'leak-check=no',
    'no leak cleanliness is claimed',
    'no timing threshold',
    'no CI timing assertion',
    '2026-12-25',
    'refuted masked accumulator',
    'target-independent CLIF',
    'linux-glibc-x86_64',
    'linux-glibc-aarch64',
    'aarch64 execution is not measured on the x86_64 host',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'no committed workload record rewrite in k44', 'matched parent/child literal_search rerun is recorded',
    'k31 workload record preserved',
)
K45_CORE_TOKENS = (
    'talma_k45', 'L4 STOP record and json_filter profiling tier', 'json_filter profiling tier',
    'tiers/talma_k44/', 'copy identity 89/89', '89 pinned sha256 rows',
    '98 retained tiers', '89 files', '0 changed compiler-source files',
    '19 unchanged compiler source files', '19 compiler source files', 'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f', 'current/lib/cmp/emit.talma', '1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc',
    'current/frozen.clif', '1408892', '6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70',
    'clif_A == clif_B == clif_C == current/frozen.clif', 'K45a', 'K44a',
    'no compiler source or seed change', 'no compiler pass or translation rule changed', 'no new B-* step',
    'no compiler benchmark rerun', 'current/COMPILER_BENCHMARK.md stays unchanged', 'no committed workload record rewrite in k45',
    'matched json_filter baseline is recorded in k45 evidence', 'k31 workload record preserved', 'current/GATE_ARCHITECTURE.md',
    'current/GATE_COST.md', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/frozen_history_manifest.json', 'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py', 'current/test/gate_architecture_policy.py', 'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py', 'current/test/gate_cost_policy.py', 'current/test/build_frozen_history_manifest.py',
    '65,593', '11,387', '0.011655',
    '10.591', '0.011534', '16384 40 802777',
    'vA', 'vB', 'vC',
    'vH', 'vMax', 'vG',
    '68,869', '+3,276 B', '11,747',
    '+360 B', '0.010857', '-6.85%',
    '10.081', '-4.8%', '0.010926',
    '-5.27%', 'vA word-8 loops', '+5,894 B',
    '+152 B', '-6.7%', '+6,369 B',
    '+568 B', '25,826,253', '25,824,358',
    '0.010337', '+2,966 B', '+288 B',
    '10.080', '+2,658 B', '-8 B',
    '9.840', '10.738', '-8.36%',
    '+2,074 B', '+144 B', '1.964',
    '4.47M', '7.16M', '9.68M',
    '12.3x', '44.7M', '3.63M',
    '7.7 ms', '-2 to -5 KB', '-150 to -400 B',
    '2026-12-25', 'falsifier', 'refute',
    'tested stdlib-only candidates', '10% threshold', 'M6/M7/API constraints',
    'no talma_k45 performance tier landed', 'not a proof', 'untested legal candidates',
    'Stat representation/allocation removal', 'compiler-side RC/drop/accessor work', 'new stdlib API',
    'relaxing M6/M7 declarations', 'separate charter', '0.140644',
    '0.243268', '0.070222', '0.050229',
    '0.58x', '2.00x', '2.80x',
    '0.009036', '0.009274', '4.213e-08',
    '0.015780', '0.016015', '1.815e-08',
    '0.004954', '0.005059', '3.099e-08',
    '0.003805', '0.003915', '1.971e-08',
    '0.57x', '1.92x', '2.65x',
    '0.033932', '0.034968', '3.286e-07',
    '0.060292', '0.061321', '2.157e-07',
    '0.017804', '0.018250', '4.890e-08',
    '0.012652', '0.013184', '1.283e-07',
    '0.137152', '2.902e-06', '0.241427',
    '1.984e-06', '0.069819', '9.927e-08',
    '0.049507', '1.023e-07', '107296',
    '107792', '107556', '108160',
    '9100 8082', '36400 16383', '145600 39028',
    '0.000798', '3.77x', '4.02x',
    '1.83x', '2.37x', 'quiet host',
    'output equality', 'cmp', '32 GB vmem',
    '4 GB compile', '60 s watchdog', 'perf version 7.3.9',
    'perf_event_paranoid=2', 'instructions:u', 'cycles:u',
    '3,172,584,692', '2,090,897,343', '1,397,727,920',
    '742,556,370', '360,612,526', '251,576,501',
    '1.52x', '2.27x', '2.06x',
    '2.95x', '0.136432', '0.002003',
    '0.065400', '0.004279', '0.045519',
    '0.004035', '446', '452',
    '465', '563 samples', '752,742,585',
    '21.10%', '17.11%', '16.56%',
    '16.07%', '8.67%', '5.59%',
    '3.90%', '3.43%', '3.32%',
    '3.07%', '0.72%', '48.52%',
    '51.02%', 'jExpect', 'jNumGo',
    'digGo', 'appStr', 'appNum',
    'jRec', 'revRange', 'jStrGo',
    'genGo', 'jHex4', 'jArrayGo',
    'scratch phase clock', 'json_filter_phase2.talma', 'not production timing',
    'instrumentation overhead', '0.139842', '0.138417',
    '-1.02%', '69.658059', '68.607643',
    '137.908784', '0.003080', '0.016110',
    '0.164919', '0.000240', '0.508',
    'heap interposer', 'HEAPCOUNT', '2 malloc',
    '2 free', '204,800,128', 'libc',
    'syscall', 'allocation/RC/drop', 'generation',
    'parse/filter', 'output', 'cannot see',
    'kernel time', 'line-level', 'scalar/stack',
    'overreads', 'T-W3', 'no T-W3 code change in k45',
    'ranked', 'dominant', 'not separated',
    'OUTCOME T-C3=not met', 'no target is marked met', 'T-C3 is not met',
    'rows=79', 'closure:3', 'F049',
    'F070', 'carried', 'F079',
    'resolved', 'candidate 2 slice 2', 'non-escaping transient builders',
    'escape analysis', 'explicitly deferred', 'remaining-debt note',
    'candidate 3 root-drop implementation has not started', 'no process-exit registry or arena', 'no timing threshold',
    'no CI timing assertion',
)

K46_CORE_TOKENS = (
    'talma_k46',
    'T-W3 append-copy unroll peephole',
    'append-copy unroll peephole',
    'tiers/talma_k45/',
    'copy identity 89/89',
    '89 pinned sha256 rows',
    '99 retained tiers',
    '90 files',
    '1 changed compiler-source file',
    '18 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'ee9a73efcfa1f7614064b87705b44081312e47ef3de7c955654e839c1486cd99',
    '1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1439400',
    '67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35',
    '1408892',
    '6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'current/test/t_w3_digit_append.py',
    'K46 T-W3 DIGIT-APPEND OK',
    'B-DIGIT-APPEND-LOWERING',
    'K46a',
    'K45a',
    'current/GATE_ARCHITECTURE.md',
    'current/GATE_COST.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'candidate 1 constant-divisor strength reduction',
    'candidate 2 shared quotient/remainder',
    'candidate 3 append-copy unroll',
    'rejected',
    'selected',
    'no measurable gain',
    'already strength-reduced by Cranelift',
    'already merged by Cranelift GVN',
    '8 byte lanes',
    'no word-size read',
    'no out-of-bounds read',
    'empty',
    'one-byte',
    'embedded-escape',
    'long',
    'non-NUL',
    'INT64_MIN',
    'INT64_MAX',
    '0.140971',
    '0.124945',
    '-11.37%',
    '0.139005',
    '0.123478',
    '-11.17%',
    '3,172,584,692',
    '2,943,784,665',
    '742,960,209',
    '656,172,619',
    '29,379',
    '30,934',
    '+1,555',
    '631',
    '2,186',
    '6,087',
    '6,287',
    '+200',
    '9100 8082',
    '36400 16383',
    '145600 39028',
    'T-W3',
    'not met',
    'thresholds unchanged',
    '1.77x',
    '2.49x',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'literal_search',
    'dir_walk',
    'expr_interp',
    'sort_map',
    '0.207853',
    '0.188251',
    '-9.43%',
    '126332',
    '120452',
    '2663086',
    '2651623',
    '55',
    '34517',
    'self-compile free',
    '2663031',
    '2617106',
    '95133680',
    '95085944',
    'no non-free metric above 10%',
    'scaling fixtures',
    '0.191173',
    '0.188135',
    '-1.59%',
    '120216',
    '120100',
    'Valgrind',
    '--leak-check=no',
    '0 errors from 0 contexts',
    'no leak cleanliness is claimed',
    'linux-glibc-x86_64',
    'linux-glibc-aarch64',
    'aarch64 execution is not measured on the x86_64 host',
    'falsifier',
    '10% payoff',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'no timing threshold',
    'no CI timing assertion',
    'no committed workload record rewrite in k46',
    'matched parent/child json_filter rerun is recorded',
    'k31 workload record preserved',
)

K47_CORE_TOKENS = (
    'talma_k47',
    'T-W3 literal-match lowering',
    'literal-match loop lowering',
    'tiers/talma_k46/',
    'copy identity 90/90',
    '90 pinned sha256 rows',
    '100 retained tiers',
    '91 files',
    '1 changed compiler-source file',
    '18 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    '875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb',
    'ee9a73efcfa1f7614064b87705b44081312e47ef3de7c955654e839c1486cd99',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1478585',
    'a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46',
    '1439400',
    '67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'current/test/t_w3_parse_lowering.py',
    'K47 T-W3 PARSE-LOWERING OK',
    'B-PARSE-LOWERING',
    'K47a',
    'K46a',
    'current/GATE_ARCHITECTURE.md',
    'current/GATE_COST.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'candidate 1 paired signed range-check lowering',
    'candidate 2 literal-match loop lowering',
    'rejected',
    'selected',
    'below 10%',
    '8 sequential byte lanes',
    'no word-size read',
    'no read past the literal terminator',
    'empty',
    'one-byte',
    'seven',
    'eight',
    'nine',
    'sixteen',
    'long',
    'NUL terminator',
    'mismatch at each lane',
    'overlapping literal/input',
    'high-bit bytes',
    '2,943,784,662',
    '657,411,682',
    '488 samples',
    'lost samples 0',
    'perf version 7.3.9',
    'perf_event_paranoid=2',
    'parse/filter total',
    'generation total',
    'jExpect',
    'jNumGo',
    'digGo',
    '0.123934',
    '0.104698',
    '-15.52%',
    '1.49x',
    '2.10x',
    '0.080',
    '9100 8082',
    '36400 16383',
    '145600 39028',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'literal_search',
    'dir_walk',
    'expr_interp',
    'sort_map',
    '0.207305',
    '0.187963',
    '-9.33%',
    '0.189011',
    '0.187436',
    '-0.83%',
    '123964',
    '123704',
    '2725402',
    '35088',
    '2690314',
    '97421840',
    'no non-free metric above 10%',
    'scaling fixtures',
    'Valgrind',
    '--leak-check=no',
    '0 errors from 0 contexts',
    'no leak cleanliness is claimed',
    'linux-glibc-x86_64',
    'linux-glibc-aarch64',
    'aarch64 execution is not measured on the x86_64 host',
    'falsifier',
    '10% payoff',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'no timing threshold',
    'no CI timing assertion',
    'no committed workload record rewrite in k47',
    'matched parent/child json_filter rerun is recorded',
    'k31 workload record preserved',
)

K48_CORE_TOKENS = (
    'talma_k48',
    'STOP record and latency-bound analysis',
    'tiers/talma_k47/',
    'copy identity 91/91',
    '91 pinned sha256 rows',
    '101 retained tiers',
    '91 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    '875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1478585',
    'a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K48a',
    'K47a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'no compiler benchmark rerun',
    'current/COMPILER_BENCHMARK.md stays unchanged',
    'no committed workload record rewrite in k48',
    'k31 workload record preserved',
    'no talma_k48 performance tier landed',
    'no /tmp evidence remains',
    'no PR or branch from the k48 attempt exists',
    'perf version 7.3.9',
    'perf_event_paranoid=2',
    '2,759,784,624',
    '548,819,557',
    '2759784614, 2759784620, 2759784624, 2759784626, 2759784638',
    '548466507, 548676009, 548819557, 552208950, 556215627',
    '422 samples',
    '551,152,856',
    'Total Lost Samples: 0',
    'digGo',
    'appStr',
    'jNumGo',
    'jExpect',
    'jRec',
    'appNum',
    'revRange',
    'jStrGo',
    'jHex4',
    'genGo',
    'jArrayGo',
    'unknown',
    '21.07%',
    '17.40%',
    '16.57%',
    '12.46%',
    '9.54%',
    '7.44%',
    '6.74%',
    '3.18%',
    '2.69%',
    '2.36%',
    '0.49%',
    '0.06%',
    '55.01%',
    '44.93%',
    '20.32%',
    '14.77%',
    '16.70%',
    '12.99%',
    '6.17%',
    '11.08%',
    '5.43%',
    '3.93%',
    '4.91%',
    '3.69%',
    '55.3%',
    '44.7%',
    'Sampling-noise caveat',
    '~55/45',
    '0.106065',
    '0.105395',
    '8.392e-07',
    '1.48x',
    '2.06x',
    '0.0954585',
    '0.095459',
    '0.107000',
    '+0.88%',
    '0.101238',
    '-4.55%',
    '0.103923',
    '-2.02%',
    'k48nNumParseLoopInfo',
    'k48nEmitNumParseLoop',
    '36,588',
    '+3,360',
    '1,088',
    '4,448',
    '7,695',
    '+1,128',
    '2,818,161,791',
    '553,338,347',
    'k48dDigitLoopInfo',
    'k48dEmitDigitLoop',
    '35,159',
    '+1,931',
    '615',
    '2,546',
    '7,063',
    '+496',
    '2,686,757,175',
    '523,334,891',
    '35,129',
    '+1,901',
    '2,122',
    '4,023',
    '6,807',
    '+240',
    '2,745,384,618',
    '541,101,587',
    '8->16 lane extension',
    '8-lane unroll',
    'pointer carry',
    '9100 8082',
    '36400 16383',
    '145600 39028',
    '/tmp/talma-k48/',
    'assembler/target/release/talma_assembler',
    '32 GB run / 4 GB compile / 60 s watchdog',
    'prototype scratch trees were discarded',
    'could not re-derive the discarded prototype CLIF/instruction claims',
    'internal consistency and arithmetic',
    'all three tested candidates missed the 10% threshold',
    'best was candidate 2 at `-4.55%`',
    'differently structured emission or a combined increment was not tested',
    'latency-bound hypothesis',
    '`jNumGo` accumulator multiply chain',
    '`digGo` divide-by-10 chain',
    '4-6 cycles per digit',
    '1.1 cycles per byte',
    '<= 0.0954585',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'no timing threshold',
    'no CI timing assertion',
    'current/GATE_ARCHITECTURE.md',
    'current/GATE_COST.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'current/test/t_w3_parse_lowering.py',
    'B-PARSE-LOWERING',
)

K49_CORE_TOKENS = (
    'talma_k49',
    'T-W3 combined lowering',
    'combined T-W3 digit-conversion and append-copy lowering',
    'tiers/talma_k48/',
    'copy identity 91/91',
    '91 pinned sha256 rows',
    '102 retained tiers',
    '92 files',
    '1 changed compiler-source file',
    '18 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    '875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    '1478585',
    'a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'current/test/t_w3_combined_lowering.py',
    'K49 T-W3 COMBINED-LOWERING OK',
    'B-COMBINED-LOWERING',
    'K49a',
    'K48a',
    'K47a',
    'k49dDigitLoopInfo',
    'k49dEmitDigitLoop',
    'k49rRevLoopInfo',
    'k49rEmitRevLoop',
    '16 byte lanes',
    '8 sequential lanes',
    '8-lane byte-swap loop unrolling',
    '33,228',
    '38,712',
    '5,484',
    '6,567',
    '7,575',
    '1,008',
    '678',
    '2,571',
    '2,186',
    '4,087',
    '821',
    '2,511',
    '0.104724',
    '0.099709',
    '-4.79%',
    '0.104131',
    '0.095428',
    '-8.36%',
    '0.105498',
    '0.095273',
    '-9.69%',
    '6%',
    '0.09916812',
    '0.080',
    '1.36x',
    '1.92x',
    'T-W3',
    'not met',
    'thresholds unchanged',
    '2,759,784,620',
    '2,672,357,180',
    '551,562,190',
    '522,717,259',
    '498,421,988',
    '9100 8082',
    '36400 16383',
    '145600 39028',
    'literal_search',
    'dir_walk',
    'expr_interp',
    'sort_map',
    '0.138943',
    '0.135792',
    '0.011423',
    '0.011356',
    '0.087922',
    '0.087720',
    '0.193686',
    '0.183559',
    '0.217934',
    '0.197631',
    '-9.32%',
    '0.198452',
    '0.198313',
    '-0.07%',
    'no non-free metric above 10%',
    'scaling fixtures',
    'Valgrind',
    '--leak-check=no',
    '0 errors from 0 contexts',
    'no leak cleanliness is claimed',
    'linux-glibc-x86_64',
    'linux-glibc-aarch64',
    'aarch64 execution is not measured on the x86_64 host',
    'falsifier',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'no timing threshold',
    'no CI timing assertion',
    'no committed workload record rewrite in k49',
    'matched parent/child json_filter rerun is recorded',
    'k31 workload record preserved',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'docs/PERFORMANCE_PROGRESS.md',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'docs/FINDINGS.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/START_HERE.md',
    'docs/ARCHITECTURE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'BENCHMARKS.md',
    'README.md',
)

K50_CORE_TOKENS = (
    'talma_k50',
    'STOP record and root-cause analysis',
    'Root-cause experiment and STOP record',
    'tiers/talma_k49/',
    'copy identity 92/92',
    '92 pinned sha256 rows',
    '103 retained tiers',
    '92 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K50a',
    'K49a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'no compiler benchmark rerun',
    'current/COMPILER_BENCHMARK.md stays unchanged',
    'no committed workload record rewrite in k50',
    'no matched parent/child json_filter rerun is recorded in k50',
    'k31 workload record preserved',
    'no talma_k50 performance tier landed',
    '0.096175',
    '0.083319',
    '-13.37%',
    '0.080',
    '1.68x',
    '1.18x',
    '1.50x',
    '1.25x',
    '0.232293',
    '0.209050',
    '-10.01%',
    '140180',
    '133180',
    'no non-free metric above 10%',
    'scaling fixtures',
    '0.208568',
    '0.208361',
    '-0.10%',
    '0.207700',
    '0.208862',
    '+0.56%',
    '0.208040',
    '0.210328',
    '+1.10%',
    '0.236475',
    '0.237635',
    '+0.49%',
    '1,535,983',
    '1,567,553',
    '1,567,559',
    '1,599,409',
    '1,582,591',
    '+31,570',
    '+31,576',
    '+63,426',
    '+46,608',
    '+8,504',
    '+15,432',
    '+11,696',
    '0.204296',
    '0.202712',
    '-0.78%',
    '0.201480',
    '0.203102',
    '+0.81%',
    '0.206546',
    '0.208474',
    '+0.93%',
    '0.206850',
    '0.207563',
    '+0.34%',
    '-0.504%',
    '-0.120%',
    '+1.146%',
    '+0.348%',
    'byte-identical compiler-source CLIF',
    'jNumGo',
    'jExpect',
    'jRec',
    '31,850',
    '6,928',
    'compact emit-time `jRec` control',
    'differently structured `jRec` implementation',
    'immediately after this k50 STOP record tier',
    'separate bounded gate and policy charter',
    'no quiet-host gating or layout control',
    'k16 through k43 carry only the k14 comparison',
    '-0.09%',
    '+1.24%',
    '+0.54%',
    '-0.64%',
    '-0.95%',
    '-0.83%',
    '+0.89%',
    '+1.55%',
    '-0.07%',
    '-0.54%',
    '-0.28%',
    'objective 2 paused at `talma_k43`',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'no timing threshold',
    'no CI timing assertion',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'literal_search',
    'dir_walk',
    'expr_interp',
    'sort_map',
    '0.135628',
    '0.134083',
    '0.011482',
    '0.011441',
    '0.088207',
    '0.088206',
    '0.189516',
    '0.186513',
    '38,712',
    '53,486',
    '7,575',
    '8,879',
    '9100 8082',
    '36400 16383',
    '145600 39028',
    '-0.61%',
    '-1.05%',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'docs/PERFORMANCE_PROGRESS.md',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'docs/FINDINGS.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/START_HERE.md',
    'docs/ARCHITECTURE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'BENCHMARKS.md',
    'README.md',
)
K43_OWNERSHIP_SECTIONS = (
    '# talma_k43 loader context internal-list release',
    '## k43 scope and rotation',
    '## k43 ownership and escape contract',
    '## k43 fixed-point protocols',
    '## k43 release evidence and fault isolation',
    '## k43 valgrind, leak-check trigger, and instrument limits',
    '## k43 compiler benchmark',
    '## k43 outcome, findings, and falsifier',
)
K43_LIVE_HEADING = '## talma_k43 loader context internal-list release'
K43_MULTI_HEADING = '## talma_k43 loader context internal-list release multi-compile baseline'

K39_CORE_TOKENS = (
    'talma_k39', 'measurement and docs tier', 'fresh k31 workload rerun',
    'tiers/talma_k38/', 'copy identity 84/84', '84 pinned sha256 rows',
    '92 retained tiers', '84 files', '0 changed compiler-source files',
    '19 compiler source files', 'current/frozen.clif', '1366982',
    'dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae',
    'no compiler source or seed change', 'no ownership release rung',
    'performs no workload rerun', 'no compiler benchmark rerun', 'K39a', 'K38a',
    'tiers/talma_k31/frozen.clif', '1360293',
    '7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa',
    'not on the `talma_k39` or `talma_k38` seed',
    'no later workload rerun through `talma_k39` exists',
    '0.163000', '0.011635', '0.140291', '0.087715', '0.192703',
    '1.77x', '1.22x', '2.81x', '0.96x', '0.75x', '0.82x', '1.04x', '0.89x', '0.74x',
    '0.011309', '13.67x', '13.90x', '16384 40 802777',
    'T-W1', 'T-W2', 'T-W3', 'T-W4', 'T-W5', 'T-D1', 'T-D2', 'T-D3',
    'T-C3', 'T-C4', 'OUTCOME T-C3=not met', 'rows=79', 'closure:3',
    'F049', 'F070', 'carried', 'F079', 'resolved',
    'mlPair', '8,267/132,272', 'mlLoadProgram', '1/32',
    'candidate 2 slice 2', 'explicitly deferred',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena', 'no timing threshold',
    'no CI timing assertion', 'no phase-2 tool claim',
    'No new target is marked met', 'no target is changed',
    'timing includes process start',
    'cannot separate generation, parsing, scanning, or transformation phases',
    'filesystem and page-cache sensitive', 'peak RSS includes loader/runtime',
    'empty-process floor', 'output equality is checked with `cmp` before timing',
    'T-W1` and `T-W2` remain met under their recorded thresholds while trailing C-O2 at 1.77x and 1.22x',
    'T-W4` and `T-W5` beat C-O2 at 0.96x and 0.75x',
    'T-W3` is not met at 0.140291 s with ratios 1.98x/2.81x',
)

K39_STATIC_RECORDS = (
    "current/COMPILER_BENCHMARK.md",
    "current/OWNERSHIP_RELEASE.md",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/MULTI_COMPILE_BASELINE.md",
    "current/INVALID_READ_TRIAGE.md",
)


def check_k39(root):
    progress = read(root, "docs/PERFORMANCE_PROGRESS.md")
    require_tokens("k39 progress record", progress, K39_CORE_TOKENS)
    check_no_met_claim("k39 progress record", progress)
    findings = read(root, FINDINGS)
    require_tokens("k39 findings record", findings, K39_CORE_TOKENS)
    for rel in K39_STATIC_RECORDS:
        frozen = root / "tiers" / "talma_k39" / rel.removeprefix("current/")
        parent = root / "tiers" / "talma_k38" / rel.removeprefix("current/")
        if not frozen.is_file() or not parent.is_file():
            fail(f"k39 frozen record missing: {rel}")
        if frozen.read_bytes() != parent.read_bytes():
            fail(f"k39 frozen record differs from tiers/talma_k38: {rel}")


def check_k40(root):
    record = read(root, RECORD)
    for section in K40_OWNERSHIP_SECTIONS:
        count = record.count(section + "\n")
        if count != 1:
            fail(f"k40 ownership record section {section} count is {count} expected 1")
    order = [record.index(section + "\n") for section in K40_OWNERSHIP_SECTIONS]
    if order != sorted(order):
        fail("k40 ownership record sections are not in order")
    require_tokens("k40 ownership record", record, K40_CORE_TOKENS)
    check_no_met_claim("k40 ownership record", record)
    live = read(root, LIVE)
    if live.count(K40_LIVE_HEADING + "\n") != 1:
        fail("k40 live-heap heading count is not 1")
    live_body = live[live.index(K40_LIVE_HEADING + "\n"):]
    require_tokens("k40 live-heap record", live_body, K40_CORE_TOKENS)
    check_no_met_claim("k40 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K40_MULTI_HEADING + "\n") != 1:
        fail("k40 multi-compile heading count is not 1")
    multi_body = multi[multi.index(K40_MULTI_HEADING + "\n"):]
    require_tokens("k40 multi-compile record", multi_body, K40_CORE_TOKENS)
    check_no_met_claim("k40 multi-compile record", multi_body)
    compiler = read(root, "current/src/compiler.talma")
    driver = read(root, "current/test/multi_compile_driver.talma")
    loader = read(root, "current/lib/cmp/loader.talma")
    for label, text, body_anchor in (
        ("compiler.talma", compiler, "(let depth 42"),
        ("multi_compile_driver.talma", driver, "(expandDataDecls"),
    ):
        if '(extern "free"' not in text:
            fail(f"current source {label} missing k40 free extern")
        if text.count("(let loaded (mlLoadProgram argc argv)") != 1:
            fail(f"current source {label} mlLoadProgram binding count is not 1")
        if text.count("(getField loaded ") != 4:
            fail(f"current source {label} getField loaded count is not 4")
        if text.count("(let _ (free loaded)") != 1:
            fail(f"current source {label} missing k40 caller free shape")
        frees = [m.start() for m in re.finditer(r"\(let _ \(free loaded\)", text)]
        fields = [m.start() for m in re.finditer(r"\(getField loaded [0-3]\)", text)]
        if len(frees) != 1 or len(fields) != 4 or max(fields) > frees[0]:
            fail(f"current source {label} free does not follow all four field reads")
        anchor = text.find(body_anchor)
        if anchor < 0 or frees[0] > anchor:
            fail(f"current source {label} free does not run before the compile body")
    if "(tuple forms2 tp tl srcs)" not in loader or "(tuple forms 0 0 srcs)" not in loader:
        fail("current/lib/cmp/loader.talma missing mlLoadProgram return tuple shapes")


def check_k41(root):
    record = read(root, RECORD)
    for section in K41_OWNERSHIP_SECTIONS:
        count = record.count(section + "\n")
        if count != 1:
            fail(f"k41 ownership record section {section} count is {count} expected 1")
    order = [record.index(section + "\n") for section in K41_OWNERSHIP_SECTIONS]
    if order != sorted(order):
        fail("k41 ownership record sections are not in order")
    require_tokens("k41 ownership record", record, K41_CORE_TOKENS)
    check_no_met_claim("k41 ownership record", record)
    live = read(root, LIVE)
    if live.count(K41_LIVE_HEADING + "\n") != 1:
        fail("k41 live-heap heading count is not 1")
    live_body = live[live.index(K41_LIVE_HEADING + "\n"):]
    require_tokens("k41 live-heap record", live_body, K41_CORE_TOKENS)
    check_no_met_claim("k41 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K41_MULTI_HEADING + "\n") != 1:
        fail("k41 multi-compile heading count is not 1")
    multi_body = multi[multi.index(K41_MULTI_HEADING + "\n"):]
    require_tokens("k41 multi-compile record", multi_body, K41_CORE_TOKENS)
    check_no_met_claim("k41 multi-compile record", multi_body)
    loader = read(root, "current/lib/cmp/loader.talma")
    for token in (
        "(defn mlFreeLocalPairsGo ((lst i64) (i i64) (n i64)) i64",
        "(defn mlFreeLocalPairsList ((lst i64)) i64",
        "(defn mlFreeModuleAllocRecordsGo ((order i64) (i i64) (n i64)) i64",
        "(listNew 4) (iadd m 72)",
        "(mlPair op ol)",
        "(let _ (mlReleaseStoredRecords ctx)",
        "(let _ (mlReleaseAllocRecords ctx)",
    ):
        if token not in loader:
            fail(f"current/lib/cmp/loader.talma missing k41 localAll release shape: {token}")
    module_helper = loader[loader.index("(defn mlFreeModuleAllocRecordsGo"):loader.index("; Free the single context record")]
    if module_helper.index("(let _ (mlFreeLocalPairsList lst)") > module_helper.index("(let _ (mlFreeEntryCells (loadI64 (iadd m 56)))"):
        fail("current/lib/cmp/loader.talma localAll cleanup does not run before entry cells")
    if module_helper.index("(let _ (free m)") < module_helper.index("(let _ (mlFreeLocalPairsList lst)"):
        fail("current/lib/cmp/loader.talma module record freed before localAll cleanup")
    local_helper = loader[loader.index("(defn mlFreeLocalPairsList"):loader.index("; Free each module's localAll")]
    if "(listData lst)" not in local_helper or "(free lst)" not in local_helper:
        fail("current/lib/cmp/loader.talma localAll list state/backing release missing")
    if local_helper.index("(free data)") > local_helper.index("(free lst)"):
        fail("current/lib/cmp/loader.talma localAll list backing freed after state cell")


def check_k42(root):
    record = read(root, RECORD)
    for section in K42_OWNERSHIP_SECTIONS:
        count = record.count(section + "\n")
        if count != 1:
            fail(f"k42 ownership record section {section} count is {count} expected 1")
    order = [record.index(section + "\n") for section in K42_OWNERSHIP_SECTIONS]
    if order != sorted(order):
        fail("k42 ownership record sections are not in order")
    require_tokens("k42 ownership record", record, K42_CORE_TOKENS)
    check_no_met_claim("k42 ownership record", record)
    live = read(root, LIVE)
    if live.count(K42_LIVE_HEADING + "\n") != 1:
        fail("k42 live-heap heading count is not 1")
    live_body = live[live.index(K42_LIVE_HEADING + "\n"):]
    require_tokens("k42 live-heap record", live_body, K42_CORE_TOKENS)
    check_no_met_claim("k42 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K42_MULTI_HEADING + "\n") != 1:
        fail("k42 multi-compile heading count is not 1")
    multi_body = multi[multi.index(K42_MULTI_HEADING + "\n"):]
    require_tokens("k42 multi-compile record", multi_body, K42_CORE_TOKENS)
    check_no_met_claim("k42 multi-compile record", multi_body)
    loader = read(root, "current/lib/cmp/loader.talma")
    for token in (
        "(defn mlFreeListStateAndBacking ((lst i64)) i64",
        "(defn mlFreeRootPairsGo ((lst i64) (i i64) (n i64)) i64",
        "(let _ (mlFreeListStateAndBacking idirs)",
        "(defn mlFreeContextRecord ((ctx i64)) i64",
        "(let _ (mlFreeRootPairsGo roots 0 n)",
        "(let _ (mlFreeListStateAndBacking roots)",
        "(let _ (free ctx)",
        "(defn mlReleaseAllocRecords ((ctx i64)) i64",
    ):
        if token not in loader:
            fail(f"current/lib/cmp/loader.talma missing k42 root pair release shape: {token}")
    finish = loader[loader.index("(defn mlFinishRoot"):loader.index("(defn mlAppendPairs")]
    if finish.index("(mlAppendPairs roots1 idirs)") > finish.index("(mlFreeListStateAndBacking idirs)"):
        fail("current/lib/cmp/loader.talma idirs list freed before mlAppendPairs copy")
    if "(mlFreeLocalPairsList idirs)" in loader:
        fail("current/lib/cmp/loader.talma frees pair cells through idirs list")
    ctx_helper = loader[loader.index("(defn mlFreeContextRecord"):loader.index("; Release the loader allocation records")]
    if ctx_helper.index("(mlFreeRootPairsGo roots 0 n)") > ctx_helper.index("(mlFreeListStateAndBacking roots)"):
        fail("current/lib/cmp/loader.talma roots pairs freed after roots list state/backing")
    if ctx_helper.index("(mlFreeListStateAndBacking roots)") > ctx_helper.index("(free ctx)"):
        fail("current/lib/cmp/loader.talma roots list freed after context record")
    if "(free e)" in ctx_helper:
        fail("current/lib/cmp/loader.talma roots pair fields freed or read in context helper")


def check_k43(root):
    record = read(root, RECORD)
    for section in K43_OWNERSHIP_SECTIONS:
        count = record.count(section + "\n")
        if count != 1:
            fail(f"k43 ownership record section {section} count is {count} expected 1")
    order = [record.index(section + "\n") for section in K43_OWNERSHIP_SECTIONS]
    if order != sorted(order):
        fail("k43 ownership record sections are not in order")
    require_tokens("k43 ownership record", record, K43_CORE_TOKENS)
    check_no_met_claim("k43 ownership record", record)
    live = read(root, LIVE)
    if live.count(K43_LIVE_HEADING + "\n") != 1:
        fail("k43 live-heap heading count is not 1")
    live_body = live[live.index(K43_LIVE_HEADING + "\n"):]
    require_tokens("k43 live-heap record", live_body, K43_CORE_TOKENS)
    check_no_met_claim("k43 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K43_MULTI_HEADING + "\n") != 1:
        fail("k43 multi-compile heading count is not 1")
    multi_body = multi[multi.index(K43_MULTI_HEADING + "\n"):]
    require_tokens("k43 multi-compile record", multi_body, K43_CORE_TOKENS)
    check_no_met_claim("k43 multi-compile record", multi_body)
    loader = read(root, "current/lib/cmp/loader.talma")
    for token in (
        "(defn mlFreeContextRecord ((ctx i64)) i64",
        "(let _ (mlFreeRootPairsGo roots 0 n)",
        "(let _ (mlFreeListStateAndBacking roots)",
        "(let _ (mlFreeListStateAndBacking (loadI64 (iadd ctx 8)))",
        "(let _ (mlFreeListStateAndBacking (loadI64 (iadd ctx 16)))",
        "(let _ (mlFreeListStateAndBacking (loadI64 (iadd ctx 56)))",
        "(let _ (mlFreeListStateAndBacking (loadI64 (iadd ctx 72)))",
        "(let _ (free ctx)",
        "(defn mlReleaseAllocRecords ((ctx i64)) i64",
        "(defn mlFreeListStateAndBacking ((lst i64)) i64",
        "(defn mlFreeStoredCellsGo ((lst i64) (i i64) (n i64)) i64",
    ):
        if token not in loader:
            fail(f"current/lib/cmp/loader.talma missing k43 context list release shape: {token}")
    ctx_helper = loader[loader.index("(defn mlFreeContextRecord"):loader.index("; Release the loader allocation records")]
    positions = [ctx_helper.index(token) for token in (
        "(mlFreeRootPairsGo roots 0 n)",
        "(mlFreeListStateAndBacking roots)",
        "(mlFreeListStateAndBacking (loadI64 (iadd ctx 8)))",
        "(mlFreeListStateAndBacking (loadI64 (iadd ctx 16)))",
        "(mlFreeListStateAndBacking (loadI64 (iadd ctx 56)))",
        "(mlFreeListStateAndBacking (loadI64 (iadd ctx 72)))",
        "(free ctx)",
    )]
    if positions != sorted(positions):
        fail("current/lib/cmp/loader.talma context list cleanup order differs")
    if "(free e)" in ctx_helper or "listGet" in ctx_helper:
        fail("current/lib/cmp/loader.talma element pointer read or freed in context helper")
    for forbidden in ("(iadd ctx 64)", "(iadd ctx 96)"):
        if forbidden in ctx_helper:
            fail(f"current/lib/cmp/loader.talma frees returned context field {forbidden}")
    frees = ctx_helper.count("(mlFreeListStateAndBacking ")
    if frees != 5:
        fail(f"current/lib/cmp/loader.talma context list free count is {frees} expected 5")


K44_HEADING = '## talma_k44 L2 byte-induction fill peephole'


def check_k44(root):
    record = read(root, RECORD)
    require_tokens("k44 ownership record", record, K44_CORE_TOKENS)
    check_no_met_claim("k44 ownership record", record)
    live = read(root, LIVE)
    if live.count(K44_HEADING + "\n") != 1:
        fail(f"k44 live-heap heading count is {live.count(K44_HEADING + chr(10))} expected 1")
    live_body = live[live.index(K44_HEADING + "\n"):]
    require_tokens("k44 live-heap record", live_body, K44_CORE_TOKENS)
    check_no_met_claim("k44 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K44_HEADING + "\n") != 1:
        fail(f"k44 multi-compile heading count is {multi.count(K44_HEADING + chr(10))} expected 1")
    multi_body = multi[multi.index(K44_HEADING + "\n"):]
    require_tokens("k44 multi-compile record", multi_body, K44_CORE_TOKENS)
    check_no_met_claim("k44 multi-compile record", multi_body)
    emit = read(root, "current/lib/cmp/emit.talma")
    for token in (
        "(defn k44FillLoopInfo ((body i64) (params i64) (nparams i64) (enp i64) (enl i64)) i64",
        "(defn k44EmitFillLoop ((cwe i64) (ctx i64) (emitParams i64) (m i64)",
        "(defn k44RewriteBody ((body i64) (c i64)) i64",
        "(defn k44EmitAcc0 ((cw i64) (entryIdx i64) (c i64) (k i64)) i64",
        "(defn k44StoreOk ((t i64) (np i64) (nl i64)) i64",
        "(if (icmpEq (k44StoreOk store bnp bnl) 0)",
        "(let (cwL3 acc0) (k44EmitAcc0 cwL2 entryIdx c k)",
        "(tBuiltin (addrOf biIadd) 4 buf 2)",
    ):
        if token not in emit:
            fail(f"current/lib/cmp/emit.talma missing k44 fill peephole shape: {token}")


K45_HEADING = '## talma_k45 L4 STOP record and json_filter profiling tier'


def check_k45(root):
    record = read(root, RECORD)
    require_tokens("k45 ownership record", record, K45_CORE_TOKENS)
    check_no_met_claim("k45 ownership record", record)
    live = read(root, LIVE)
    if live.count(K45_HEADING + "\n") != 1:
        fail(f"k45 live-heap heading count is {live.count(K45_HEADING + chr(10))} expected 1")
    live_body = live[live.index(K45_HEADING + "\n"):]
    require_tokens("k45 live-heap record", live_body, K45_CORE_TOKENS)
    check_no_met_claim("k45 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K45_HEADING + "\n") != 1:
        fail(f"k45 multi-compile heading count is {multi.count(K45_HEADING + chr(10))} expected 1")
    multi_body = multi[multi.index(K45_HEADING + "\n"):]
    require_tokens("k45 multi-compile record", multi_body, K45_CORE_TOKENS)
    check_no_met_claim("k45 multi-compile record", multi_body)
    parent = root / "tiers" / "talma_k44"
    child = root / "tiers" / "talma_k45"
    rels = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in sorted((root / "tiers" / "talma_k45" / "lib" / "cmp").glob("*.talma"))
    ]
    for rel in rels:
        try:
            if (child / rel).read_bytes() != (parent / rel).read_bytes():
                fail(f"k45 compiler source differs from tiers/talma_k44/{rel}")
        except OSError as exc:
            fail(f"cannot compare k45 compiler source identity for {rel}: {exc}")
    for rel in ("frozen.clif", "COMPILER_BENCHMARK.md"):
        try:
            if (child / rel).read_bytes() != (parent / rel).read_bytes():
                fail(f"k45 tiers/talma_k45/{rel} differs from tiers/talma_k44/{rel}")
        except OSError as exc:
            fail(f"cannot compare k45 frozen identity: {exc}")


K46_HEADING = '## talma_k46 T-W3 append-copy unroll peephole'


def check_k46(root):
    record = read(root, RECORD)
    require_tokens("k46 ownership record", record, K46_CORE_TOKENS)
    check_no_met_claim("k46 ownership record", record)
    live = read(root, LIVE)
    if live.count(K46_HEADING + "\n") != 1:
        fail(f"k46 live-heap heading count is {live.count(K46_HEADING + chr(10))} expected 1")
    live_body = live[live.index(K46_HEADING + "\n"):]
    require_tokens("k46 live-heap record", live_body, K46_CORE_TOKENS)
    check_no_met_claim("k46 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K46_HEADING + "\n") != 1:
        fail(f"k46 multi-compile heading count is {multi.count(K46_HEADING + chr(10))} expected 1")
    multi_body = multi[multi.index(K46_HEADING + "\n"):]
    require_tokens("k46 multi-compile record", multi_body, K46_CORE_TOKENS)
    check_no_met_claim("k46 multi-compile record", multi_body)
    emit = read(root, "current/lib/cmp/emit.talma")
    for token in (
        "(defn k46AppendLoopInfo ((body Term) (params i64) (nparams i64)",
        "(defn k46EmitAppendLoop ((cwe i64) (m i64) (rawBuf i64) (widBuf i64)) i64",
        "(defn k46EmitHotGo ((cw i64) (pV i64) (atV i64) (sV i64) (destV i64)",
        "No multi-byte load is introduced, so no",
        "byte at or after the terminator is read and no out-of-bounds read is added",
        "(if (icmpNe appendInfo 0)",
    ):
        if token not in emit:
            fail(f"current/lib/cmp/emit.talma missing k46 append unroll shape: {token}")
    parent = root / "tiers" / "talma_k45"
    rels = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in sorted((root / "current" / "lib" / "cmp").glob("*.talma"))
    ]
    for rel in rels:
        try:
            cur = (root / "current" / rel).read_bytes()
            par = (parent / rel).read_bytes()
        except OSError as exc:
            fail(f"cannot compare k46 compiler source identity for {rel}: {exc}")
        if rel == "lib/cmp/emit.talma":
            if cur == par:
                fail("k46 emit.talma is unchanged from tiers/talma_k45")
        elif cur != par:
            fail(f"k46 compiler source differs from tiers/talma_k45/{rel}")
    try:
        if (root / "current" / "frozen.clif").read_bytes() == (parent / "frozen.clif").read_bytes():
            fail("k46 current/frozen.clif is unchanged from tiers/talma_k45/frozen.clif")
        if (root / "current" / "COMPILER_BENCHMARK.md").read_bytes() == (parent / "COMPILER_BENCHMARK.md").read_bytes():
            fail("k46 current/COMPILER_BENCHMARK.md is unchanged from tiers/talma_k45")
    except OSError as exc:
        fail(f"cannot compare k46 current record identity: {exc}")


K47_HEADING = '## talma_k47 T-W3 literal-match lowering'


def check_k47(root):
    record = read(root, RECORD)
    require_tokens("k47 ownership record", record, K47_CORE_TOKENS)
    check_no_met_claim("k47 ownership record", record)
    live = read(root, LIVE)
    if live.count(K47_HEADING + "\n") != 1:
        fail(f"k47 live-heap heading count is {live.count(K47_HEADING + chr(10))} expected 1")
    live_body = live[live.index(K47_HEADING + "\n"):]
    require_tokens("k47 live-heap record", live_body, K47_CORE_TOKENS)
    check_no_met_claim("k47 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K47_HEADING + "\n") != 1:
        fail(f"k47 multi-compile heading count is {multi.count(K47_HEADING + chr(10))} expected 1")
    multi_body = multi[multi.index(K47_HEADING + "\n"):]
    require_tokens("k47 multi-compile record", multi_body, K47_CORE_TOKENS)
    check_no_met_claim("k47 multi-compile record", multi_body)
    emit = read(root, "current/lib/cmp/emit.talma")
    for token in (
        "(defn k47mExpectLoopInfo ((body Term) (params i64) (nparams i64)",
        "(defn k47mEmitExpectLoop ((cwe i64) (m i64) (rawBuf i64) (widBuf i64)) i64",
        "(defn k47mEmitLaneGo ((cw i64) (j i64) (K i64)",
        "No multi-byte load is introduced, so no",
        "byte at or after the literal terminator is read",
        "(if (icmpNe litInfo 0)",
    ):
        if token not in emit:
            fail(f"current/lib/cmp/emit.talma missing k47 literal match lowering shape: {token}")
    parent = root / "tiers" / "talma_k46"
    rels = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in sorted((root / "current" / "lib" / "cmp").glob("*.talma"))
    ]
    for rel in rels:
        try:
            cur = (root / "current" / rel).read_bytes()
            par = (parent / rel).read_bytes()
        except OSError as exc:
            fail(f"cannot compare k47 compiler source identity for {rel}: {exc}")
        if rel == "lib/cmp/emit.talma":
            if cur == par:
                fail("k47 emit.talma is unchanged from tiers/talma_k46")
        elif cur != par:
            fail(f"k47 compiler source differs from tiers/talma_k46/{rel}")
    try:
        if (root / "current" / "frozen.clif").read_bytes() == (parent / "frozen.clif").read_bytes():
            fail("k47 current/frozen.clif is unchanged from tiers/talma_k46/frozen.clif")
        if (root / "current" / "COMPILER_BENCHMARK.md").read_bytes() == (parent / "COMPILER_BENCHMARK.md").read_bytes():
            fail("k47 current/COMPILER_BENCHMARK.md is unchanged from tiers/talma_k46")
    except OSError as exc:
        fail(f"cannot compare k47 current record identity: {exc}")


K48_HEADING = '## talma_k48 STOP record and latency-bound analysis'


def check_k48(root):
    record = read(root, RECORD)
    require_tokens("k48 ownership record", record, K48_CORE_TOKENS)
    check_no_met_claim("k48 ownership record", record)
    live = read(root, LIVE)
    if live.count(K48_HEADING + "\n") != 1:
        fail(f"k48 live-heap heading count is {live.count(K48_HEADING + chr(10))} expected 1")
    live_body = live[live.index(K48_HEADING + "\n"):]
    require_tokens("k48 live-heap record", live_body, K48_CORE_TOKENS)
    check_no_met_claim("k48 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K48_HEADING + "\n") != 1:
        fail(f"k48 multi-compile heading count is {multi.count(K48_HEADING + chr(10))} expected 1")
    multi_body = multi[multi.index(K48_HEADING + "\n"):]
    require_tokens("k48 multi-compile record", multi_body, K48_CORE_TOKENS)
    check_no_met_claim("k48 multi-compile record", multi_body)
    parent = root / "tiers" / "talma_k47"
    frozen = root / "tiers" / "talma_k48"
    rels = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in sorted((root / "tiers" / "talma_k48" / "lib" / "cmp").glob("*.talma"))
    ]
    for rel in rels:
        try:
            cur = (frozen / rel).read_bytes()
            par = (parent / rel).read_bytes()
        except OSError as exc:
            fail(f"cannot compare k48 frozen compiler source identity for {rel}: {exc}")
        if cur != par:
            fail(f"k48 frozen compiler source differs from tiers/talma_k47/{rel}")
    try:
        if (frozen / "frozen.clif").read_bytes() != (parent / "frozen.clif").read_bytes():
            fail("k48 frozen frozen.clif differs from tiers/talma_k47/frozen.clif")
        if (frozen / "COMPILER_BENCHMARK.md").read_bytes() != (parent / "COMPILER_BENCHMARK.md").read_bytes():
            fail("k48 frozen COMPILER_BENCHMARK.md differs from tiers/talma_k47")
    except OSError as exc:
        fail(f"cannot compare k48 frozen record identity: {exc}")


K49_HEADING = '## talma_k49 T-W3 combined lowering'


def check_k49(root):
    record = read(root, RECORD)
    require_tokens("k49 ownership record", record, K49_CORE_TOKENS)
    check_no_met_claim("k49 ownership record", record)
    live = read(root, LIVE)
    if live.count(K49_HEADING + "\n") != 1:
        fail(f"k49 live-heap heading count is {live.count(K49_HEADING + chr(10))} expected 1")
    live_body = live[live.index(K49_HEADING + "\n"):]
    require_tokens("k49 live-heap record", live_body, K49_CORE_TOKENS)
    check_no_met_claim("k49 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K49_HEADING + "\n") != 1:
        fail(f"k49 multi-compile heading count is {multi.count(K49_HEADING + chr(10))} expected 1")
    multi_body = multi[multi.index(K49_HEADING + "\n"):]
    require_tokens("k49 multi-compile record", multi_body, K49_CORE_TOKENS)
    check_no_met_claim("k49 multi-compile record", multi_body)
    emit = read(root, "current/lib/cmp/emit.talma")
    for token in (
        "(defn k49dDigitLoopInfo ((body Term) (params i64) (nparams i64)",
        "(defn k49dEmitDigitLoop ((cwe i64) (m i64) (rawBuf i64) (widBuf i64)) i64",
        "(defn k49rRevLoopInfo ((body Term) (params i64) (nparams i64)",
        "(defn k49rEmitRevLoop ((cwe i64) (m i64) (rawBuf i64) (widBuf i64)) i64",
        "(let (cwL3 hotB) (allocBlocks cwL2 16)",
        "(if (icmpNe digitInfo 0)",
    ):
        if token not in emit:
            fail(f"current/lib/cmp/emit.talma missing k49 lowering shape: {token}")
    parent = root / "tiers" / "talma_k48"
    rels = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in sorted((root / "current" / "lib" / "cmp").glob("*.talma"))
    ]
    for rel in rels:
        try:
            cur = (root / "current" / rel).read_bytes()
            par = (parent / rel).read_bytes()
        except OSError as exc:
            fail(f"cannot compare k49 compiler source identity for {rel}: {exc}")
        if rel == "lib/cmp/emit.talma":
            if cur == par:
                fail("k49 emit.talma is unchanged from tiers/talma_k48")
        elif cur != par:
            fail(f"k49 compiler source differs from tiers/talma_k48/{rel}")
    try:
        if (root / "current" / "frozen.clif").read_bytes() == (parent / "frozen.clif").read_bytes():
            fail("k49 current/frozen.clif is unchanged from tiers/talma_k48/frozen.clif")
        if (root / "current" / "COMPILER_BENCHMARK.md").read_bytes() == (parent / "COMPILER_BENCHMARK.md").read_bytes():
            fail("k49 current/COMPILER_BENCHMARK.md is unchanged from tiers/talma_k48")
    except OSError as exc:
        fail(f"cannot compare k49 current record identity: {exc}")


K51_CORE_TOKENS = (
    'talma_k51',
    'immediate-parent compiler benchmark policy tier',
    'record-only gate/policy tier',
    'tiers/talma_k50/',
    'copy identity 92/92',
    '92 pinned sha256 rows',
    '104 retained tiers',
    '94 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K51a',
    'K50a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k50/COMPILER_BENCHMARK.md',
    'current/COMPILER_BENCHMARK_PARENT.md',
    'current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md',
    'immediate_parent_tier=talma_k50',
    'copy-identity mode',
    'numeric mode',
    'compiler_sources_identical=19/19',
    'changed_compiler_sources=0',
    'immediate_parent_delta=0 (derived by copy identity)',
    'no_timing_run_required=yes',
    'current/test/compiler_benchmark_policy.py',
    'no live timing in CI',
    'no timing threshold',
    'no CI timing assertion',
    'historical audit of k44-k49 and k50',
    'k16 through k43 carry only the k14 comparison',
    'k44 +0.40% versus k43',
    '-0.09% median delta',
    '+1.24% mean pair',
    '+0.54% median pair',
    'noise-level, unproven',
    'k45 and k48 record-only derived 0 by copy identity',
    'k46 report -1.59%',
    '-0.64% median',
    '-0.95% mean',
    'k47 report -0.83%',
    '+0.89% median',
    '+1.55% mean pair',
    'k49 report -0.07%',
    '-0.54% median',
    '-0.28% mean',
    'k50 failed strict',
    'current host/session',
    'both compilers compiling the child source/lib',
    '21 alternating pairs',
    'no quiet-host gating or layout control',
    'rule applies to all future compiler-changing tiers',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'objective 2 paused at `talma_k43`',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'docs/PERFORMANCE_PROGRESS.md',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'docs/FINDINGS.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/START_HERE.md',
    'docs/ARCHITECTURE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'BENCHMARKS.md',
    'README.md',
)

K52_CORE_TOKENS = (
    'talma_k52',
    'record-only gate-cost tier',
    'tiers/talma_k51/',
    'copy identity 94/94',
    '94 pinned sha256 rows',
    '105 retained tiers',
    '94 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K52a',
    'K51a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k51/COMPILER_BENCHMARK.md',
    'current/COMPILER_BENCHMARK_PARENT.md',
    'current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md',
    'immediate_parent_tier=talma_k51',
    'copy-identity mode',
    'numeric mode',
    'compiler_sources_identical=19/19',
    'changed_compiler_sources=0',
    'immediate_parent_delta=0 (derived by copy identity)',
    'no_timing_run_required=yes',
    'current/test/compiler_benchmark_policy.py',
    'bounded background gate-cost groups',
    'B-LOADER-PAR-1',
    'B-LOADER-PAR-2',
    'K52-BG-SECTIONS',
    'record-only timing instrumentation',
    'TALMA_GATE_TIMING_DIR',
    'no live timing in CI',
    'no timing threshold',
    'no CI timing assertion',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'objective 2 paused at `talma_k43`',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'docs/PERFORMANCE_PROGRESS.md',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'docs/FINDINGS.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/START_HERE.md',
    'docs/ARCHITECTURE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'BENCHMARKS.md',
    'README.md',
)
K53_CORE_TOKENS = (
    'talma_k53',
    'record-only layout-policy tier',
    'tiers/talma_k52/',
    'copy identity 94/94',
    '94 pinned sha256 rows',
    '106 retained tiers',
    '94 files',
    '95 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K53a',
    'K52a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k52/COMPILER_BENCHMARK.md',
    'current/COMPILER_BENCHMARK_PARENT.md',
    'current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md',
    'immediate_parent_tier=talma_k52',
    'copy-identity mode',
    'numeric mode',
    'compiler_sources_identical=19/19',
    'changed_compiler_sources=0',
    'immediate_parent_delta=0 (derived by copy identity)',
    'no_timing_run_required=yes',
    'current/test/compiler_benchmark_policy.py',
    'layout-sensitivity policy',
    'current/test/layout_policy.py',
    'LAYOUT POLICY OK',
    'layout_method=',
    'layout_address_shift_bytes=',
    'layout_variants=',
    'layout_output_equality=',
    'layout_instructions_note=',
    'layout_wall_spread_percent=',
    'layout_cycles_spread_percent=',
    'layout_seed_delta_bytes=',
    'layout_text_delta_bytes=',
    'layout_instrument_limits=',
    'layout padding-function insertion',
    'strict child-below-parent',
    '10% non-free margin',
    '10% scaling margin',
    'k14 record checks',
    'no live timing in CI',
    'no timing threshold',
    'no CI timing assertion',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'objective 2 paused at `talma_k43`',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'docs/PERFORMANCE_PROGRESS.md',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'docs/FINDINGS.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/START_HERE.md',
    'docs/ARCHITECTURE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'BENCHMARKS.md',
    'README.md',
)


K54_CORE_TOKENS = (
    'talma_k54',
    'record-only STOP tier',
    'stopped L3 vectorized-fill tier',
    'no talma_k54 performance tier landed',
    'L3 vectorized-fill performance candidate',
    'PR #59',
    'talma_k54-l3-vector-fill',
    '9f59449c600264a6955093aa78fac698fe623d86',
    'parked draft',
    'tiers/talma_k53/',
    'copy identity 95/95',
    '95 pinned sha256 rows',
    '107 retained tiers',
    '95 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K54a',
    'K53a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k53/COMPILER_BENCHMARK.md',
    'current/COMPILER_BENCHMARK_PARENT.md',
    'current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md',
    'immediate_parent_tier=talma_k53',
    'copy-identity mode',
    'numeric mode',
    'compiler_sources_identical=19/19',
    'changed_compiler_sources=0',
    'immediate_parent_delta=0 (derived by copy identity)',
    'no_timing_run_required=yes',
    'current/test/compiler_benchmark_policy.py',
    'layout-sensitivity policy',
    'current/test/layout_policy.py',
    'strict child-below-parent',
    '10% non-free margin',
    '10% scaling margin',
    'k14 record checks',
    'no live timing in CI',
    'no timing threshold',
    'no CI timing assertion',
    'eight fire-on-fault arms',
    'retired_k53a',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'objective 2 paused at `talma_k43`',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'docs/PERFORMANCE_PROGRESS.md',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'docs/FINDINGS.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/START_HERE.md',
    'docs/ARCHITECTURE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'BENCHMARKS.md',
    'README.md',
    '24,794 -> 25,317 (+523)',
    '706 -> 1,229 (+523)',
    '4,775 -> 4,871 (+96)',
    '0.057190 -> 0.013753 s (-75.95%)',
    '0.139529 -> 0.132082 s (-5.34%; ratio 0.9465x); interleaved -6.46%',
    'below 10% payoff, layout-sensitive',
    '24,794 -> 25,451 (+657)',
    '706 -> 1,363 (+657)',
    '4,775 -> 4,903 (+128)',
    '325,102 -> 331,038 (+5,936) / seed 1,535,983 -> 1,560,078 (+24,095)',
    '0.056455 -> 0.011312 s (-79.96%)',
    '0.140605 -> 0.099504 s (-29.23%; ratio 0.7077x); T/C-O2 1.06x; T/Rust 0.48x',
    '16,000,000, 64,000,000 and 256,000,000 bytes',
    '13 edge cases with canary, unaligned, nonzero index, negative and constant probes passed',
    'host-match-rejected',
    'local five arms `self`/`fixed`/`stdin`/`k9`/`k11` 0 errors from 0 contexts with `--leak-check=no` and `leak_cleanliness=not_asserted`',
    'raw -29.23% payoff and the controlled -24.00% comparison do not satisfy the pre-stated layout rule',
    '0.238658',
    '0.227361',
    '-0.011297',
    '-4.73%',
    '0.205627',
    '0.204470',
    '-0.001157',
    '-0.56%',
    '0.205012',
    '0.206247',
    '+0.001235',
    '+0.60%',
    '0.205863',
    '0.205815',
    '-0.000048',
    '-0.02%',
    '0.206241',
    '0.206187',
    '-0.000054',
    '-0.03%',
    '0.206502',
    '0.209211',
    '+0.002709',
    '+1.31%',
    '0.206610',
    '0.204416',
    '-0.002194',
    '-1.06%',
    '0.208520',
    '0.207181',
    '-0.001339',
    '-0.64%',
    '0.206927',
    '0.205303',
    '-0.001624',
    '-0.78%',
    '0.215041',
    '0.206500',
    '-0.008541',
    '-3.97%',
    'cb_run2.md',
    'cb_new2.md',
    '-0.64% to -3.97%',
    'all_runs_reported=yes',
    'sub_noise_or_positive_is_stop=yes',
    'pairs=61',
    'alternating_order=parent-child',
    'parent_median_s=0.223469',
    'child_median_s=0.221631',
    'parent_mean_s=0.224192',
    'child_mean_s=0.222222',
    'parent_variance_s2=1.452e-4',
    'child_variance_s2=1.393e-4',
    'parent_interval_s=0.020000',
    'child_interval_s=0.020000',
    'median_pair_delta_s=-0.001990',
    'child_wins=39/61',
    'negative_median_pair_delta=yes',
    'padding-function insertion',
    'instructions:u',
    'cycles:u',
    '325,102',
    '3,495,197,105',
    '1,036,353,099',
    '0.219007',
    '0.205812',
    '3,495,197,100',
    '974,544,165',
    '325,118',
    '3,495,197,093',
    '983,216,529',
    '331,054',
    '970,797,926',
    '0.211557',
    '0.202042',
    '3,495,197,091',
    '325,142',
    '3,495,197,107',
    '1,001,894,579',
    '331,078',
    '1,091,998,724',
    '0.216547',
    '0.223380',
    '3,495,197,128',
    '325,174',
    '3,495,197,117',
    '1,094,289,507',
    '331,110',
    '1,169,169,652',
    '0.217947',
    '0.220316',
    '3,495,197,124',
    '325,286',
    '3,495,197,134',
    '1,117,006,084',
    '331,222',
    '1,057,445,982',
    '0.234066',
    '0.222696',
    '3,495,197,115',
    '325,510',
    '3,495,197,099',
    '999,556,093',
    '331,446',
    '1,026,140,687',
    '0.220160',
    '0.219562',
    '4,775',
    '4,903',
    '0x1400 / 0x1476 / 0x1507 / 0x1ab2',
    '0x1400 / 0x14f2 / 0x1583 / 0x1b32',
    '0.141880',
    '700,216,066',
    '0.099877',
    '490,528,096',
    '4,791',
    '4,919',
    '0x1410 / 0x1486 / 0x1517 / 0x1ac2',
    '0x1410 / 0x1502 / 0x1593 / 0x1b42',
    '0.166349',
    '847,768,752',
    '0.123151',
    '623,576,970',
    '4,807',
    '4,935',
    '0x141f / 0x1495 / 0x1526 / 0x1ad2',
    '0x1420 / 0x1512 / 0x15a3 / 0x1b52',
    '0.170755',
    '893,660,135',
    '0.130352',
    '655,821,108',
    '4,831',
    '4,967',
    '0x1433 / 0x14a9 / 0x153a / 0x1aea',
    '0x1440 / 0x1532 / 0x15c3 / 0x1b72',
    '0.165735',
    '847,086,598',
    '0.097738',
    '473,803,568',
    '4,871',
    '4,999',
    '0x145b / 0x14d1 / 0x1562 / 0x1b12',
    '0x1460 / 0x1552 / 0x15e3 / 0x1b92',
    '0.171511',
    '894,717,237',
    '0.130234',
    '652,951,128',
    '5,111',
    '5,239',
    '0x154b / 0x15c1 / 0x1652 / 0x1c02',
    '0x1550 / 0x1642 / 0x16d3 / 0x1c82',
    '0.161840',
    '849,914,394',
    '0.119578',
    '593,268,024',
    '13.62% wall and 13.61% cycles',
    '18.39% wall and 20.43% cycles',
    '23.53% wall and 27.78% cycles',
    '33.72% wall and 38.42% cycles',
    '3,495,197,093 to 3,495,197,134',
    '3,495,197,091 to 3,495,197,128',
    '4,613,198,295 to 4,613,198,366',
    '3,181,198,214 to 3,181,198,273',
    '13.52% parent compiler wall spread',
    'all-18-medians basis',
    'N=16 median 0.171511 s',
    'N=4 median 0.130352 s',
    '0.130352 / 0.171511 = 0.7599 (-24.00%)',
    '0x1562',
    '0x15a3',
    '65 bytes apart',
    'matched-address nor a bracketed-address comparison',
    'keep `scanGo` address fixed and remeasure',
    'Fixed same-session run count',
    'pre-stated schedule',
    'Every same-session trial counted and reported',
    'Pre-stated STOP on any positive or equal child self-compile trial',
    'matched or bracketed layout control',
    'holds or brackets `scanGo`, `matchAt`, `fillGo`, and `main` addresses',
    'Separate evaluation of executed-work reduction versus total-wall payoff',
    'T-C4` dropped',
)


K51_HEADING = '## talma_k51 immediate-parent compiler benchmark policy'
K52_HEADING = '## talma_k52 gate-cost reduction'
K53_HEADING = '## talma_k53 layout-sensitivity policy tier'
K54_HEADING = '## talma_k54 record-only STOP tier'

K50_HEADING = '## talma_k50 STOP record and root-cause analysis'


def check_k50(root):
    record = read(root, RECORD)
    require_tokens("k50 ownership record", record, K50_CORE_TOKENS)
    check_no_met_claim("k50 ownership record", record)
    live = read(root, LIVE)
    if live.count(K50_HEADING + "\n") != 1:
        fail(f"k50 live-heap heading count is {live.count(K50_HEADING + chr(10))} expected 1")
    live_body = live[live.index(K50_HEADING + "\n"):]
    require_tokens("k50 live-heap record", live_body, K50_CORE_TOKENS)
    check_no_met_claim("k50 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K50_HEADING + "\n") != 1:
        fail(f"k50 multi-compile heading count is {multi.count(K50_HEADING + chr(10))} expected 1")
    multi_body = multi[multi.index(K50_HEADING + "\n"):]
    require_tokens("k50 multi-compile record", multi_body, K50_CORE_TOKENS)
    check_no_met_claim("k50 multi-compile record", multi_body)
    parent = root / "tiers" / "talma_k49"
    rels = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in sorted((root / "current" / "lib" / "cmp").glob("*.talma"))
    ]
    for rel in rels:
        try:
            cur = (root / "current" / rel).read_bytes()
            par = (parent / rel).read_bytes()
        except OSError as exc:
            fail(f"cannot compare k50 compiler source identity for {rel}: {exc}")
        if cur != par:
            fail(f"k50 compiler source differs from tiers/talma_k49/{rel}")
    try:
        if (root / "current" / "frozen.clif").read_bytes() != (parent / "frozen.clif").read_bytes():
            fail("k50 current/frozen.clif differs from tiers/talma_k49/frozen.clif")
        if (root / "current" / "COMPILER_BENCHMARK.md").read_bytes() != (parent / "COMPILER_BENCHMARK.md").read_bytes():
            fail("k50 current/COMPILER_BENCHMARK.md differs from tiers/talma_k49")
    except OSError as exc:
        fail(f"cannot compare k50 current record identity: {exc}")


def check_k51(root):
    record = read(root, RECORD)
    require_tokens("k51 ownership record", record, K51_CORE_TOKENS)
    check_no_met_claim("k51 ownership record", record)
    live = read(root, LIVE)
    if live.count(K51_HEADING + "\n") != 1:
        fail(f"k51 live-heap heading count is {live.count(K51_HEADING + chr(10))} expected 1")
    live_body = live[live.index(K51_HEADING + "\n"):]
    require_tokens("k51 live-heap record", live_body, K51_CORE_TOKENS)
    check_no_met_claim("k51 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K51_HEADING + "\n") != 1:
        fail(f"k51 multi-compile heading count is {multi.count(K51_HEADING + chr(10))} expected 1")
    multi_body = multi[multi.index(K51_HEADING + "\n"):]
    require_tokens("k51 multi-compile record", multi_body, K51_CORE_TOKENS)
    check_no_met_claim("k51 multi-compile record", multi_body)
    parent = root / "tiers" / "talma_k50"
    rels = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in sorted((root / "current" / "lib" / "cmp").glob("*.talma"))
    ]
    for rel in rels:
        try:
            cur = (root / "current" / rel).read_bytes()
            par = (parent / rel).read_bytes()
        except OSError as exc:
            fail(f"cannot compare k51 compiler source identity for {rel}: {exc}")
        if cur != par:
            fail(f"k51 compiler source differs from tiers/talma_k50/{rel}")
    try:
        if (root / "current" / "frozen.clif").read_bytes() != (parent / "frozen.clif").read_bytes():
            fail("k51 current/frozen.clif differs from tiers/talma_k50/frozen.clif")
        if (root / "current" / "COMPILER_BENCHMARK.md").read_bytes() != (parent / "COMPILER_BENCHMARK.md").read_bytes():
            fail("k51 current/COMPILER_BENCHMARK.md differs from tiers/talma_k50")
        for rel in ("current/COMPILER_BENCHMARK_PARENT.md", "current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md"):
            if not (root / rel).is_file():
                fail(f"k51 missing immediate-parent record: {rel}")
    except OSError as exc:
        fail(f"cannot compare k51 current record identity: {exc}")


def check_k52(root):
    record = read(root, RECORD)
    require_tokens("k52 ownership record", record, K52_CORE_TOKENS)
    check_no_met_claim("k52 ownership record", record)
    live = read(root, LIVE)
    if live.count(K52_HEADING + "\n") != 1:
        fail(f"k52 live-heap heading count is {live.count(K52_HEADING + chr(10))} expected 1")
    live_body = live[live.index(K52_HEADING + "\n"):]
    require_tokens("k52 live-heap record", live_body, K52_CORE_TOKENS)
    check_no_met_claim("k52 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K52_HEADING + "\n") != 1:
        fail(f"k52 multi-compile heading count is {multi.count(K52_HEADING + chr(10))} expected 1")
    multi_body = multi[multi.index(K52_HEADING + "\n"):]
    require_tokens("k52 multi-compile record", multi_body, K52_CORE_TOKENS)
    check_no_met_claim("k52 multi-compile record", multi_body)
    parent = root / "tiers" / "talma_k51"
    rels = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in sorted((root / "current" / "lib" / "cmp").glob("*.talma"))
    ]
    for rel in rels:
        try:
            cur = (root / "current" / rel).read_bytes()
            par = (parent / rel).read_bytes()
        except OSError as exc:
            fail(f"cannot compare k52 compiler source identity for {rel}: {exc}")
        if cur != par:
            fail(f"k52 compiler source differs from tiers/talma_k51/{rel}")
    try:
        if (root / "current" / "frozen.clif").read_bytes() != (parent / "frozen.clif").read_bytes():
            fail("k52 current/frozen.clif differs from tiers/talma_k51/frozen.clif")
        if (root / "current" / "COMPILER_BENCHMARK.md").read_bytes() != (parent / "COMPILER_BENCHMARK.md").read_bytes():
            fail("k52 current/COMPILER_BENCHMARK.md differs from tiers/talma_k51")
        for rel in ("current/COMPILER_BENCHMARK_PARENT.md", "current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md"):
            if not (root / rel).is_file():
                fail(f"k52 missing immediate-parent record: {rel}")
    except OSError as exc:
        fail(f"cannot compare k52 current record identity: {exc}")


def check_k53(root):
    record = read(root, RECORD)
    require_tokens("k53 ownership record", record, K53_CORE_TOKENS)
    check_no_met_claim("k53 ownership record", record)
    live = read(root, LIVE)
    if live.count(K53_HEADING + "\n") != 1:
        fail(f"k53 live-heap heading count is {live.count(K53_HEADING + chr(10))} expected 1")
    live_body = live[live.index(K53_HEADING + "\n"):]
    require_tokens("k53 live-heap record", live_body, K53_CORE_TOKENS)
    check_no_met_claim("k53 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K53_HEADING + "\n") != 1:
        fail(f"k53 multi-compile heading count is {multi.count(K53_HEADING + chr(10))} expected 1")
    multi_body = multi[multi.index(K53_HEADING + "\n"):]
    require_tokens("k53 multi-compile record", multi_body, K53_CORE_TOKENS)
    check_no_met_claim("k53 multi-compile record", multi_body)
    parent = root / "tiers" / "talma_k52"
    rels = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in sorted((root / "current" / "lib" / "cmp").glob("*.talma"))
    ]
    for rel in rels:
        try:
            cur = (root / "current" / rel).read_bytes()
            par = (parent / rel).read_bytes()
        except OSError as exc:
            fail(f"cannot compare k53 compiler source identity for {rel}: {exc}")
        if cur != par:
            fail(f"k53 compiler source differs from tiers/talma_k52/{rel}")
    try:
        if (root / "current" / "frozen.clif").read_bytes() != (parent / "frozen.clif").read_bytes():
            fail("k53 current/frozen.clif differs from tiers/talma_k52/frozen.clif")
        if (root / "current" / "COMPILER_BENCHMARK.md").read_bytes() != (parent / "COMPILER_BENCHMARK.md").read_bytes():
            fail("k53 current/COMPILER_BENCHMARK.md differs from tiers/talma_k52")
        for rel in ("current/COMPILER_BENCHMARK_PARENT.md", "current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md", "current/test/layout_policy.py"):
            if not (root / rel).is_file():
                fail(f"k53 missing required record: {rel}")
    except OSError as exc:
        fail(f"cannot compare k53 current record identity: {exc}")

def check_k54(root):
    record = read(root, RECORD)
    require_tokens("k54 ownership record", record, K54_CORE_TOKENS)
    check_no_met_claim("k54 ownership record", record)
    live = read(root, LIVE)
    if live.count(K54_HEADING + "\n") != 1:
        fail(f"k54 live-heap heading count is {live.count(K54_HEADING + chr(10))} expected 1")
    live_body = live[live.index(K54_HEADING + "\n"):]
    require_tokens("k54 live-heap record", live_body, K54_CORE_TOKENS)
    check_no_met_claim("k54 live-heap record", live_body)
    multi = read(root, "current/MULTI_COMPILE_BASELINE.md")
    if multi.count(K54_HEADING + "\n") != 1:
        fail(f"k54 multi-compile heading count is {multi.count(K54_HEADING + chr(10))} expected 1")
    multi_body = multi[multi.index(K54_HEADING + "\n"):]
    require_tokens("k54 multi-compile record", multi_body, K54_CORE_TOKENS)
    check_no_met_claim("k54 multi-compile record", multi_body)
    parent = root / "tiers" / "talma_k53"
    rels = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in sorted((root / "current" / "lib" / "cmp").glob("*.talma"))
    ]
    for rel in rels:
        try:
            cur = (root / "current" / rel).read_bytes()
            par = (parent / rel).read_bytes()
        except OSError as exc:
            fail(f"cannot compare k54 compiler source identity for {rel}: {exc}")
        if cur != par:
            fail(f"k54 compiler source differs from tiers/talma_k53/{rel}")
    try:
        if (root / "current" / "frozen.clif").read_bytes() != (parent / "frozen.clif").read_bytes():
            fail("k54 current/frozen.clif differs from tiers/talma_k53/frozen.clif")
        if (root / "current" / "COMPILER_BENCHMARK.md").read_bytes() != (parent / "COMPILER_BENCHMARK.md").read_bytes():
            fail("k54 current/COMPILER_BENCHMARK.md differs from tiers/talma_k53")
        for rel in ("current/COMPILER_BENCHMARK_PARENT.md", "current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md", "current/test/layout_policy.py"):
            if not (root / rel).is_file():
                fail(f"k54 missing required record: {rel}")
    except OSError as exc:
        fail(f"cannot compare k54 current record identity: {exc}")


def validate(root):
    check_k20_record(root)
    check_k20_sources(root)
    check_k20_fixture_runner(root)
    check_k22(root)
    check_k23(root)
    check_records_hygiene(root)
    check_manifest_fixed_records(root)
    check_k37(root)
    check_k38(root)
    check_k39(root)
    check_k40(root)
    check_k41(root)
    check_k42(root)
    check_k43(root)
    check_k44(root)
    check_k45(root)
    check_k46(root)
    check_k47(root)
    check_k48(root)
    check_k49(root)
    check_k50(root)
    check_k51(root)
    check_k52(root)
    check_k53(root)
    check_k54(root)
    return 15


def make_base(root):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-historical-policy-"))
    for entry in root.iterdir():
        if entry.name == ".git":
            continue
        if entry.name == "current":
            shutil.copytree(entry, tmp / "current", symlinks=True)
        elif entry.name == "docs":
            shutil.copytree(entry, tmp / "docs", symlinks=True)
        elif entry.name == "tiers":
            tiers = tmp / "tiers"
            tiers.mkdir()
            for child in sorted(entry.iterdir()):
                if child.is_dir():
                    (tiers / child.name).symlink_to(child)
        else:
            (tmp / entry.name).symlink_to(entry)
    return tmp


def replace_file(path, old, new):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        fail(f"self-test mutation target missing in {path.name}: {old}")
    path.write_text(text.replace(old, new), encoding="utf-8")


def self_test(root):
    faults = [
        ("k20_record_missing_token", lambda t: replace_file(
            t / RECORD, "malloc=26 free=0 live=26", "malloc=0 free=0 live=0"),
         "k20 record missing required token"),
        ("k20_fixture_missing_token", lambda t: replace_file(
            t / FIXTURE, "K20 GROWTH OK", "K20 GROWTH BAD"),
         "k20 growth fixture missing required token"),
        ("k22_triage_missing_token", lambda t: replace_file(
            t / TRIAGE, "30772 errors from 52 contexts", "0 errors from 52 contexts"),
         "k22 triage record missing required token"),
        ("k23_clif_walker_count", lambda t: replace_file(
            t / "current" / "frozen.clif", "function %talmaDropT", "function %talmaDropX"),
         "static scan counts"),
        ("candidate3_drop_marker", lambda t: replace_file(
            t / "current" / "src" / "compiler.talma", "(defn ", "(defn talmaDropProgram "),
         "forbidden candidate 3 drop marker"),
        ("k37_record_missing_token", lambda t: replace_file(
            t / RECORD, "`mlFreeStoredCellsGo`", "`mlFreeStoredStorage`"),
         "k37 ownership record missing required token"),
        ("k37_loader_removed", lambda t: replace_file(
            t / "current" / "lib" / "cmp" / "loader.talma", "(defn mlReleaseStoredRecords ((ctx i64)) i64",
            "(defn mlReleaseStoredRecordX ((ctx i64)) i64"),
         "missing stored release shape"),
        ("k37_multi_delta", lambda t: replace_file(
            t / "current" / "MULTI_COMPILE_BASELINE.md", "6/120", "6/121"),
         "k37 multi-compile record missing required token"),
        ("k38_record_missing_token", lambda t: replace_file(
            t / RECORD, "`mlFreeEntryCellsGo`", "`mlFreeEntryStorage`"),
         "k38 ownership record missing required token"),
        ("k38_loader_removed", lambda t: replace_file(
            t / "current" / "lib" / "cmp" / "loader.talma", "(defn mlReleaseAllocRecords ((ctx i64)) i64",
            "(defn mlReleaseAllocRecordX ((ctx i64)) i64"),
         "missing alloc release shape"),
        ("k38_multi_delta", lambda t: replace_file(
            t / "current" / "MULTI_COMPILE_BASELINE.md", "24/1984", "24/1985"),
         "k38 multi-compile record missing required token"),
        ("k39_progress_missing_token", lambda t: replace_file(
            t / "docs" / "PERFORMANCE_PROGRESS.md", "fresh k31 workload rerun", "fresh k31 workload X"),
         "k39 progress record missing required token: fresh k31 workload rerun"),
        ("k39_findings_missing_token", lambda t: replace_file(
            t / "docs" / "FINDINGS.md", "fresh k31 workload rerun", "fresh k31 workload X"),
         "k39 findings record missing required token: fresh k31 workload rerun"),
        ("k39_progress_missing_tier", lambda t: replace_file(
            t / "docs" / "PERFORMANCE_PROGRESS.md", "measurement and docs tier", "measurement and docs X"),
         "k39 progress record missing required token: measurement and docs tier"),
        ("k40_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "caller-owned mlLoadProgram return tuple release", "caller-owned mlLoadProgram return tuple X"),
         "k40 ownership record missing required token: caller-owned mlLoadProgram return tuple release"),
        ("k40_live_missing_token", lambda t: replace_file(
            t / LIVE, "caller-owned mlLoadProgram return tuple release", "caller-owned mlLoadProgram return tuple X"),
         "k40 live-heap record missing required token: caller-owned mlLoadProgram return tuple release"),
        ("k40_multi_missing_token", lambda t: replace_file(
            t / "current" / "MULTI_COMPILE_BASELINE.md", "copy identity 84/84", "copy identity 84/85"),
         "k40 multi-compile record missing required token: copy identity 84/84"),
        ("k40_source_missing_free", lambda t: replace_file(
            t / "current" / "src" / "compiler.talma", "(let _ (free loaded)", "(let _ 0"),
         "missing k40 caller free shape"),
        ("k40_driver_missing_free", lambda t: replace_file(
            t / "current" / "test" / "multi_compile_driver.talma", "(let _ (free loaded)", "(let _ 0"),
         "missing k40 caller free shape"),
        ("k41_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "1,683/46,200", "1,683/46,201"),
         "k41 ownership record missing required token: 1,683/46,200"),
        ("k41_live_missing_token", lambda t: replace_file(
            t / LIVE, "1,683/46,200", "1,683/46,201"),
         "k41 live-heap record missing required token: 1,683/46,200"),
        ("k41_multi_missing_token", lambda t: replace_file(
            t / "current" / "MULTI_COMPILE_BASELINE.md", "copy identity 85/85", "copy identity 85/86"),
         "k41 multi-compile record missing required token: copy identity 85/85"),
        ("k41_loader_missing_local_pairs", lambda t: replace_file(
            t / "current" / "lib" / "cmp" / "loader.talma", "(defn mlFreeLocalPairsList ((lst i64)) i64",
            "(defn mlFreeLocalPairsListX ((lst i64)) i64"),
         "missing k41 localAll release shape"),
        ("k42_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "6 blocks / 208 bytes", "6 blocks / 209 bytes"),
         "k42 ownership record missing required token: 6 blocks / 208 bytes"),
        ("k42_live_missing_token", lambda t: replace_file(
            t / LIVE, "6 blocks / 208 bytes", "6 blocks / 209 bytes"),
         "k42 live-heap record missing required token: 6 blocks / 208 bytes"),
        ("k42_multi_missing_token", lambda t: replace_file(
            t / "current" / "MULTI_COMPILE_BASELINE.md", "copy identity 86/86", "copy identity 86/87"),
         "k42 multi-compile record missing required token: copy identity 86/86"),
        ("k42_loader_missing_root_pairs", lambda t: replace_file(
            t / "current" / "lib" / "cmp" / "loader.talma", "(defn mlFreeRootPairsGo ((lst i64) (i i64) (n i64)) i64",
            "(defn mlFreeRootPairsGoX ((lst i64) (i i64) (n i64)) i64"),
         "missing k42 root pair release shape"),
        ("k43_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "8 blocks / 864 bytes", "8 blocks / 865 bytes"),
         "k43 ownership record missing required token: 8 blocks / 864 bytes"),
        ("k43_live_missing_token", lambda t: replace_file(
            t / LIVE, "8 blocks / 864 bytes", "8 blocks / 865 bytes"),
         "k43 live-heap record missing required token: 8 blocks / 864 bytes"),
        ("k43_multi_missing_token", lambda t: replace_file(
            t / "current" / "MULTI_COMPILE_BASELINE.md", "copy identity 87/87", "copy identity 87/88"),
         "k43 multi-compile record missing required token: copy identity 87/87"),
        ("k43_loader_missing_context_lists", lambda t: replace_file(
            t / "current" / "lib" / "cmp" / "loader.talma",
            "(let _ (mlFreeListStateAndBacking (loadI64 (iadd ctx 72)))",
            "(let _ 0"),
         "missing k43 context list release shape"),
        ("k45_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "L4 STOP record and json_filter profiling tier", "L4 STOP record and json_filter profiling X"),
         "k45 ownership record missing required token: L4 STOP record and json_filter profiling tier"),
        ("k46_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "T-W3 append-copy unroll peephole", "T-W3 append-copy unroll X"),
         "k46 ownership record missing required token: T-W3 append-copy unroll peephole"),
        ("k48_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "STOP record and latency-bound analysis", "STOP record and latency-bound X"),
         "k48 ownership record missing required token: STOP record and latency-bound analysis"),
        ("k49_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "T-W3 combined lowering", "T-W3 combined X"),
         "k49 ownership record missing required token: T-W3 combined lowering"),
        ("k50_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "STOP record and root-cause analysis", "STOP record and root-cause X"),
         "k50 ownership record missing required token: STOP record and root-cause analysis"),
        ("k51_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "immediate-parent compiler benchmark policy tier", "immediate-parent compiler benchmark policy X"),
         "k51 ownership record missing required token: immediate-parent compiler benchmark policy tier"),
        ("k52_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "record-only gate-cost tier", "record-only gate cost X"),
         "k52 ownership record missing required token: record-only gate-cost tier"),
        ("k53_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "record-only layout-policy tier", "record-only layout-policy X"),
         "k53 ownership record missing required token: record-only layout-policy tier"),
        ("k54_ownership_missing_token", lambda t: replace_file(
            t / RECORD, "record-only STOP tier", "record-only STOP X"),
         "k54 ownership record missing required token: record-only STOP tier"),
    ]
    for name, mutate, expect in faults:
        tmp = make_base(root)
        try:
            mutate(tmp)
            try:
                validate(tmp)
            except PolicyError as exc:
                if expect not in str(exc):
                    fail(f"self-test {name} diagnostic differs: {exc}")
            else:
                fail(f"self-test {name} passed mutated tree")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    return len(faults)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    try:
        if args.self_test:
            faults = self_test(root)
            print(f"HISTORICAL EVIDENCE POLICY SELFTEST OK: faults={faults}")
            return
        count = validate(root)
        print(
            "HISTORICAL EVIDENCE POLICY OK: "
            f"k20_sections={len(K20_SECTIONS)} k20_allowlist=ok k22_guards=ok "
            f"k23_walkers=11/78/153 fixed_records={count} rows=79 closure=3 t_c3=not_met"
        )
    except PolicyError as exc:
        print(f"HISTORICAL EVIDENCE POLICY FAIL: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
