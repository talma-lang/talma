#!/usr/bin/env python3
"""Static policy checker for the talma_k22 invalid-read triage and guard fix under talma_k28.

Checks the triage record current/INVALID_READ_TRIAGE.md, the three-module
compiler source allowlist against retained tiers/talma_k21/ (borrow, rc, reuse
changed; 15 other lib/cmp modules and src/compiler.talma unchanged), retained
k21 and current file/tier/seed counts, the guard-rewrite source shapes (old
eager iand guards absent, nested tag conditionals present), the k22 triage
runner tokens, docs k22 tokens, and the carried F049/F070 rows with preserved
historical k1/k18/k19/k20/k21 text plus k22 reproducer pointers while F079
stays resolved closure:3 and no target is marked met. Reads static files only;
performs no timing and no writes.
"""

import argparse
import hashlib
import pathlib
import re
import sys

RECORD = "current/INVALID_READ_TRIAGE.md"
RUNNER = "current/test/k22_valgrind_triage.py"
FINDINGS = "docs/FINDINGS.md"
MILESTONE = "docs/PERFORMANCE_MILESTONE.md"

SEED_SIZE = 1357044
SEED_SHA = "c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0"
SHARED_A_SIZE = 1355646
SHARED_A_SHA = "618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334"
K21_SEED_SIZE = 1354548
K21_SEED_SHA = "46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3"
K21_FILE_COUNT = 73
K22_FILE_COUNT = 76
K23_FILE_COUNT = 78
K24_FILE_COUNT = 80
K25_FILE_COUNT = 82
K26_FILE_COUNT = 84
K27_FILE_COUNT = 86
CURRENT_FILE_COUNT = 102
TIER_COUNT = 88
K24_SEED_SIZE = 1358090
K24_SEED_SHA = "7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1"
K24_TYPES_SHA = "1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16"
K24_COMPILER_SHA = "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c"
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
K28_SEED_SIZE = 1361698
K28_SEED_SHA = "9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd"
K28_LOADER_SHA = "f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f"

COMPILER_SHA = "12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7"
LOADER_SHA = "51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb"
BASE_SHA = "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54"
BORROW_SHA = "79f89ee386247c37c47207117138ed595b6af113008c9ba187c2f702eaa5e83c"
RC_SHA = "7adca05907cb4bc85f6ce0a95c349927e7f1730d9f5766296ae07012492c0f2d"
REUSE_SHA = "4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56"
CHANGED_SOURCES = {
    "lib/cmp/borrow.talma": BORROW_SHA,
    "lib/cmp/rc.talma": RC_SHA,
    "lib/cmp/reuse.talma": REUSE_SHA,
}
UNCHANGED_PINNED = {
    "src/compiler.talma": COMPILER_SHA,
    "lib/cmp/base.talma": BASE_SHA,
    "lib/cmp/loader.talma": LOADER_SHA,
}
NEW_FILES = (
    "INVALID_READ_TRIAGE.md",
    "test/k22_valgrind_policy.py",
    "test/k22_valgrind_triage.py",
)

RECORD_TITLE = "# talma_k22 compiler invalid-read triage record"
RECORD_SECTIONS = (
    "## k22 scope and rotation",
    "## Triage context groups",
    "## Root cause and source mapping",
    "## Guard fix and audit",
    "## Before-after and fault evidence",
    "## Inherited pin adaptations",
    "## Instrument limits and falsifier",
    "## Outcome and findings",
)
RECORD_TOKENS = (
    "talma_k22",
    "talma_k21",
    "tiers/talma_k21/",
    "copy identity 73/73",
    "73 pinned sha256 rows",
    "75 retained tiers",
    "76 files",
    "current/INVALID_READ_TRIAGE.md",
    "current/test/k22_valgrind_triage.py",
    "current/test/k22_valgrind_policy.py",
    "K22 VALGRIND TRIAGE OK",
    "K22 INVALID READ POLICY OK",
    "1357044",
    SEED_SHA,
    "1355646",
    SHARED_A_SHA,
    "1354548",
    K21_SEED_SHA,
    COMPILER_SHA,
    LOADER_SHA,
    BASE_SHA,
    BORROW_SHA,
    RC_SHA,
    REUSE_SHA,
    "18 `current/lib/cmp/*.talma` modules",
    "19 compiler source files",
    "3 changed modules",
    "15 unchanged",
    "30772 errors from 52 contexts",
    "30811 errors from 52 contexts",
    "0 errors from 0 contexts",
    "63 errors from 5 contexts",
    "133 errors from 17 contexts",
    "74 errors from 14 contexts",
    "70 errors from 14 contexts",
    "33 errors from 8 contexts",
    "21 errors from 5 contexts",
    "TVarNl",
    "DataTypeNl",
    "TLitInt",
    "Prim",
    "paramEscapesFixArgs",
    "paramEscapesFix",
    "m2Decide",
    "defnConsumeTransfers",
    "incAliasOfVar",
    "paramEscapesFixArgsBorrow",
    "dropIncVar",
    "tpboArgs",
    "ctBodyShape",
    "cbtCallHit",
    "transmuteDefaultGo",
    "data.talma",
    "emit.talma",
    "2474395",
    "9276",
    "2465119",
    "89077216",
    "7688592",
    "81388624",
    "2478444",
    "9296",
    "2469148",
    "89205616",
    "7689232",
    "81516384",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "16491",
    "OUTCOME T-C3=not met",
    "valgrind_invalid_access_reported",
    "no target is marked met",
    "--leak-check=no",
    "--leak-check=full",
    "deduplicates contexts",
    "counts depend on source size",
    "Falsifier:",
    "F049",
    "F070",
    "F079",
    "carried",
    "resolved",
    "closure:3",
    "rows=79",
    "closure=3",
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
    "lib/cmp/borrow.talma": (
        "(let isAlias",
        "(let isArgVar",
    ),
    "lib/cmp/rc.talma": (
        "(if (icmpEq (tagOf a0) (tagTVar))",
        "(if (icmpEq vtag (tagTVar))",
        "(if (icmpEq (tagOf g) (tagTVar))",
    ),
    "lib/cmp/reuse.talma": (
        "(let pty (pTy p)",
        "(let dtag (tagOf d)",
    ),
}
RUNNER_TOKENS = (
    "K22 VALGRIND TRIAGE OK",
    "K22 VALGRIND TRIAGE FAIL",
    "K22 VALGRIND TRIAGE SKIP",
    "status=skip",
    "reason=valgrind_not_installed",
    "30772",
    "30811",
    "63",
    "reverted_fix",
    "clean_pin_ok",
    "--validate-report",
    "valgrind",
    "--leak-check=no",
    "--leak-check=full",
    "tiers/talma_k21",
    "lib/cmp/borrow.talma",
)
DOC_FILES = (
    "README.md",
    "BENCHMARKS.md",
    "archive/README.md",
    "docs/ARCHITECTURE.md",
    "docs/INDEX.md",
    "docs/START_HERE.md",
    "docs/TIERS.md",
    "docs/TOOL_LANGUAGE_PLAN.md",
    "docs/PERFORMANCE_DISCIPLINE.md",
)
K22_DOC_TOKENS = (
    "talma_k22",
    "tiers/talma_k21/",
    "copy identity 73/73",
    "73 pinned sha256 rows",
    "75 retained tiers",
    "76 files",
    "current/INVALID_READ_TRIAGE.md",
    "current/test/k22_valgrind_triage.py",
    "current/test/k22_valgrind_policy.py",
    "K22 VALGRIND TRIAGE OK",
    "K22 INVALID READ POLICY OK",
    "1357044",
    SEED_SHA,
    "1355646",
    SHARED_A_SHA,
    "30772 errors from 52 contexts",
    "30811 errors from 52 contexts",
    "0 errors from 0 contexts",
    "63 errors from 5 contexts",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "OUTCOME T-C3=not met",
    "no target is marked met",
)
FINDINGS_TOKENS = (
    "talma_k22",
    "current/INVALID_READ_TRIAGE.md",
    "current/test/k22_valgrind_triage.py",
    "30772",
    "30811",
    "2478444",
    "9296",
    "2469148",
    "89205616",
    "T-C3 is not met",
    "talma_k23",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/test/k23_heap_classification.py",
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
    print(f"K22 INVALID READ POLICY FAIL: {message}")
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


def check_record(record):
    if record.count(RECORD_TITLE + "\n") != 1:
        fail("k22 triage record heading count is not 1")
    start = record.index(RECORD_TITLE + "\n")
    body = record[start:]
    for section in RECORD_SECTIONS:
        count = body.count(section + "\n")
        if count != 1:
            fail(f"triage record section {section} count is {count} expected 1")
    order = [body.index(section + "\n") for section in RECORD_SECTIONS]
    if order != sorted(order):
        fail("triage record sections are not in order")
    require_tokens("k22 triage record", body, RECORD_TOKENS)
    if MET_CLAIM_PATTERN.search(body):
        fail("triage record carries a positive T-C3 met claim")
    if "/tmp/" in body:
        fail("triage record carries a /tmp/ record path")


def check_rotation_and_sources(root):
    current = root / "current"
    current_files = sorted(p for p in current.rglob("*") if p.is_file())
    if len(current_files) != CURRENT_FILE_COUNT:
        fail(f"current file count is {len(current_files)} expected {CURRENT_FILE_COUNT}")
    names = {p.relative_to(current).as_posix() for p in current_files}
    for needed in NEW_FILES:
        if needed not in names:
            fail(f"missing new k22 file: current/{needed}")
    k21 = root / "tiers" / "talma_k21"
    k22 = root / "tiers" / "talma_k22"
    k23 = root / "tiers" / "talma_k23"
    k24 = root / "tiers" / "talma_k24"
    k25 = root / "tiers" / "talma_k25"
    k21_files = sorted(p for p in k21.rglob("*") if p.is_file())
    if len(k21_files) != K21_FILE_COUNT:
        fail(f"retained tiers/talma_k21 file count is {len(k21_files)} expected {K21_FILE_COUNT}")
    k22_files = sorted(p for p in k22.rglob("*") if p.is_file())
    if len(k22_files) != K22_FILE_COUNT:
        fail(f"retained tiers/talma_k22 file count is {len(k22_files)} expected {K22_FILE_COUNT}")
    k23_files = sorted(p for p in k23.rglob("*") if p.is_file())
    if len(k23_files) != K23_FILE_COUNT:
        fail(f"retained tiers/talma_k23 file count is {len(k23_files)} expected {K23_FILE_COUNT}")
    k24_files = sorted(p for p in k24.rglob("*") if p.is_file())
    if len(k24_files) != K24_FILE_COUNT:
        fail(f"retained tiers/talma_k24 file count is {len(k24_files)} expected {K24_FILE_COUNT}")
    k25_files = sorted(p for p in k25.rglob("*") if p.is_file())
    if len(k25_files) != K25_FILE_COUNT:
        fail(f"retained tiers/talma_k25 file count is {len(k25_files)} expected {K25_FILE_COUNT}")
    k26 = root / "tiers" / "talma_k26"
    k26_files = sorted(p for p in k26.rglob("*") if p.is_file())
    if len(k26_files) != K26_FILE_COUNT:
        fail(f"retained tiers/talma_k26 file count is {len(k26_files)} expected {K26_FILE_COUNT}")
    k26_seed = (k26 / "frozen.clif").read_bytes()
    if len(k26_seed) != K26_SEED_SIZE or hashlib.sha256(k26_seed).hexdigest() != K26_SEED_SHA:
        fail("retained k26 seed identity differs from recorded k26 seed")
    k27 = root / "tiers" / "talma_k27"
    k27_files = sorted(p for p in k27.rglob("*") if p.is_file())
    if len(k27_files) != K27_FILE_COUNT:
        fail(f"retained tiers/talma_k27 file count is {len(k27_files)} expected {K27_FILE_COUNT}")
    k27_seed = (k27 / "frozen.clif").read_bytes()
    if len(k27_seed) != K27_SEED_SIZE or hashlib.sha256(k27_seed).hexdigest() != K27_SEED_SHA:
        fail("retained k27 seed identity differs from recorded k27 seed")
    tier_dirs = sorted(p for p in (root / "tiers").iterdir() if p.is_dir())
    if len(tier_dirs) != TIER_COUNT:
        fail(f"retained tier count is {len(tier_dirs)} expected {TIER_COUNT}")
    k21_seed = (k21 / "frozen.clif").read_bytes()
    if len(k21_seed) != K21_SEED_SIZE:
        fail(f"retained k21 seed size is {len(k21_seed)} expected {K21_SEED_SIZE}")
    if hashlib.sha256(k21_seed).hexdigest() != K21_SEED_SHA:
        fail("retained k21 seed sha256 differs from recorded k21 seed")
    k22_seed = (k22 / "frozen.clif").read_bytes()
    if len(k22_seed) != SEED_SIZE:
        fail(f"retained k22 seed size is {len(k22_seed)} expected {SEED_SIZE}")
    if hashlib.sha256(k22_seed).hexdigest() != SEED_SHA:
        fail("retained k22 seed sha256 differs from recorded k22 seed")
    k23_seed = (k23 / "frozen.clif").read_bytes()
    if len(k23_seed) != SEED_SIZE:
        fail(f"retained k23 seed size is {len(k23_seed)} expected {SEED_SIZE}")
    if hashlib.sha256(k23_seed).hexdigest() != SEED_SHA:
        fail("retained k23 seed sha256 differs from recorded k23 seed")
    k24_seed = (k24 / "frozen.clif").read_bytes()
    if len(k24_seed) != K24_SEED_SIZE or hashlib.sha256(k24_seed).hexdigest() != K24_SEED_SHA:
        fail("retained k24 seed identity differs from recorded k24 seed")
    k25_seed = (k25 / "frozen.clif").read_bytes()
    if len(k25_seed) != K25_SEED_SIZE or hashlib.sha256(k25_seed).hexdigest() != K25_SEED_SHA:
        fail("retained k25 seed identity differs from recorded k25 seed")
    seed = (current / "frozen.clif").read_bytes()
    if len(seed) != K28_SEED_SIZE or hashlib.sha256(seed).hexdigest() != K28_SEED_SHA:
        fail("current/frozen.clif differs from recorded k28 seed")
    cmp_modules = sorted((k22 / "lib" / "cmp").glob("*.talma"))
    if len(cmp_modules) != 18:
        fail(f"tiers/talma_k22/lib/cmp module count is {len(cmp_modules)} expected 18")
    expected = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in cmp_modules
    ]
    changed = []
    for rel in expected:
        cur = k22 / rel
        old = k21 / rel
        if not old.is_file():
            fail(f"retained k21 missing compiler file: {rel}")
        if not cur.is_file():
            fail(f"retained k22 missing compiler file: {rel}")
        if cur.read_bytes() != old.read_bytes():
            changed.append(rel)
    expected_changed = sorted(CHANGED_SOURCES)
    if sorted(changed) != expected_changed:
        fail(f"k22 source allowlist changed files: {sorted(changed)}")
    for rel, want in CHANGED_SOURCES.items():
        got = hashlib.sha256((k22 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"tiers/talma_k22/{rel} sha256 is {got} expected {want}")
    for rel, want in UNCHANGED_PINNED.items():
        got = hashlib.sha256((k22 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"tiers/talma_k22/{rel} sha256 is {got} expected {want}")
    retained_unchanged = [
        rel for rel in ("src/compiler.talma", "lib/cmp/base.talma",
                        "lib/cmp/loader.talma")
        if (k22 / rel).read_bytes() == (k21 / rel).read_bytes()
    ]
    if len(retained_unchanged) != 3:
        fail("unchanged compiler.talma/base/loader copy identity differs from k21")
    k23_changed = [
        rel for rel in expected
        if (k23 / rel).read_bytes() != (k22 / rel).read_bytes()
    ]
    if k23_changed:
        fail(f"k23 source identity differs from tiers/talma_k22: {k23_changed}")
    k24_changed = {
        rel: hashlib.sha256((k24 / rel).read_bytes()).hexdigest()
        for rel in expected
        if (k24 / rel).read_bytes() != (k23 / rel).read_bytes()
    }
    expected_k24 = {
        "lib/cmp/types.talma": K24_TYPES_SHA,
        "src/compiler.talma": K24_COMPILER_SHA,
    }
    if k24_changed != expected_k24:
        fail(f"k24 source allowlist changed files: {sorted(k24_changed)}")
    k25_changed = {
        rel: hashlib.sha256((k25 / rel).read_bytes()).hexdigest()
        for rel in expected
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
        for rel in expected
        if (k26 / rel).read_bytes() != (k25 / rel).read_bytes()
    }
    if k26_changed != {"lib/cmp/borrow.talma": K26_BORROW_SHA}:
        fail(f"k26 source allowlist changed files: {sorted(k26_changed)}")
    k27_changed = {
        rel: hashlib.sha256((k27 / rel).read_bytes()).hexdigest()
        for rel in expected
        if (k27 / rel).read_bytes() != (k26 / rel).read_bytes()
    }
    if k27_changed != {"lib/cmp/loader.talma": K27_LOADER_SHA}:
        fail(f"k27 source allowlist changed files: {sorted(k27_changed)}")
    k28_changed = {
        rel: hashlib.sha256((current / rel).read_bytes()).hexdigest()
        for rel in expected
        if (current / rel).read_bytes() != (k27 / rel).read_bytes()
    }
    if k28_changed != {"lib/cmp/loader.talma": K28_LOADER_SHA}:
        fail(f"k28 source allowlist changed files: {sorted(k28_changed)}")


def check_guard_shapes(root):
    for rel, need in REQUIRED_GUARD_SHAPES.items():
        text = normalize(read(root, "tiers/talma_k22/" + rel))
        for token in need:
            if normalize(token) not in text:
                fail(f"{rel} missing nested guard shape: {token}")
        for forbidden in FORBIDDEN_OLD_GUARDS:
            if normalize(forbidden) in text:
                fail(f"{rel} carries reverted eager guard: {forbidden}")

def check_runner(root):
    text = read(root, RUNNER)
    require_tokens("k22 triage runner", text, RUNNER_TOKENS)


def check_findings(root):
    text = read(root, FINDINGS)
    if MET_CLAIM_PATTERN.search(text):
        fail("findings carries a positive T-C3 met claim")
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
        for token in (
            "k1", "k18", "k19", "k20", "k21",
            "current/OWNERSHIP_RELEASE.md",
            "instrument limits", "falsifier", "decision request",
            "T-C3", "T-C4", "not met", "no target is marked met",
            "replacement `T-C3` steady-state invariant",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing historical token: {token}")
        for token in FINDINGS_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k22 token: {token}")
        if MET_CLAIM_PATTERN.search(row["closure criterion"]):
            fail(f"{rid} carries a positive T-C3 met claim")
    f079 = by_id.get("F079")
    if f079 is None or f079["status"] != "resolved" or f079["source"] != "closure:3":
        fail("F079 row is not resolved closure:3")
    if "rows=79" not in text or "closure=3" not in text:
        fail("findings register missing rows=79 or closure=3")
    milestone = read(root, MILESTONE)
    if MET_CLAIM_PATTERN.search(milestone):
        fail("milestone carries a positive T-C3 met claim")
    if any(line.startswith("| T-C4 |") for line in milestone.splitlines()):
        fail("milestone active target table carries a T-C4 row")
    if len([line for line in milestone.splitlines() if line.startswith("| T-C3 |")]) != 1:
        fail("milestone active T-C3 row count is not 1")


def check_docs(root):
    for rel in DOC_FILES:
        require_tokens(rel, read(root, rel), K22_DOC_TOKENS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    check_record(read(root, RECORD))
    check_rotation_and_sources(root)
    check_guard_shapes(root)
    check_runner(root)
    check_findings(root)
    check_docs(root)
    print(
        "K22 INVALID READ POLICY OK: "
        f"sections={len(RECORD_SECTIONS)} tokens={len(RECORD_TOKENS)} "
        "changed_modules=3 unchanged_cmp=15 changed_files=borrow,rc,reuse "
        "triage=zero_invalid_reads fault_compiler=rejected probes=clean "
        "rows=79 closure=3 f049_f070=carried t_c3=not_met"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
