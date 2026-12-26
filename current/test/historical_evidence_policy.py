#!/usr/bin/env python3
"""Active policy for historical evidence retained by the gate architecture reset.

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
    if defs != 11 or refs != 78 or inc != 153:
        fail(f"static scan counts are defs={defs} refs={refs} inc={inc} expected 11/78/153")
    if sum(per.values()) != 78:
        fail("static per-type walker reference sum is not 78")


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


def validate(root):
    check_k20_record(root)
    check_k20_sources(root)
    check_k20_fixture_runner(root)
    check_k22(root)
    check_k23(root)
    check_records_hygiene(root)
    check_manifest_fixed_records(root)
    return 6


def make_base(root):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-historical-policy-"))
    for entry in root.iterdir():
        if entry.name == ".git":
            continue
        if entry.name == "current":
            shutil.copytree(entry, tmp / "current", symlinks=True)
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
