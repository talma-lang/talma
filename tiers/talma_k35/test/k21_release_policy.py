#!/usr/bin/env python3
"""Static policy checker for the retained talma_k21 output and source-buffer release under talma_k28.

Checks the k21 release record current/OWNERSHIP_RELEASE.md (sections, lifetime
proof tokens, measured evidence, no positive T-C3 met claim), the three-file
compiler source allowlist against retained tiers/talma_k20/, the release helper
and lifetime-proof code tokens, retained k20 and current file counts, the
current seed/source hashes, the k21 release runner tokens, and carried
F049/F070 rows with k21 evidence while F079 stays resolved closure:3. With
--validate-report it validates a rendered k21_release.py report line.
Reads only static files; performs no timing and no writes.
"""

import argparse
import hashlib
import pathlib
import re
import sys

RECORD = "current/OWNERSHIP_RELEASE.md"
RUNNER = "current/test/k21_release.py"
FINDINGS = "docs/FINDINGS.md"
MILESTONE = "docs/PERFORMANCE_MILESTONE.md"

SEED_SIZE = 1354548
SEED_SHA = "46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3"
SOURCE_SHA = "12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7"
LOADER_SHA = "51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb"
BASE_SHA = "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54"
K20_SEED_SIZE = 1351978
K20_SEED_SHA = "70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240"
K20_BASE_SHA = "3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667"
CLIF_A_SIZE = 1353150
CLIF_A_SHA = "af1ee3d94e6d297a68bfd64040d8e151504734641a9a40c82ea5d020040b2585"

RECORD_TITLE = "# talma_k21 output and source-buffer release record"
RECORD_SECTIONS = (
    "## k21 scope and rotation",
    "## k21 fixed-point protocols",
    "## k21 lifetime proofs",
    "## k21 fixed-input release evidence",
    "## k21 self-compile heap-attribution evidence",
    "## k21 valgrind and instrument limits",
    "## k21 compiler benchmark and policy deviation",
    "## k21 outcome, findings, and falsifier",
)
RECORD_TOKENS = (
    "talma_k21",
    "talma_k20",
    "tiers/talma_k20/",
    "copy identity 71/71",
    "71 pinned sha256 rows",
    "74 retained tiers",
    "73 files",
    "current/test/k21_release.py",
    "current/test/k21_release_policy.py",
    "K21 RELEASE POLICY OK",
    "current/frozen.clif",
    str(SEED_SIZE),
    SEED_SHA,
    "current/src/compiler.talma",
    SOURCE_SHA,
    "current/lib/cmp/loader.talma",
    LOADER_SHA,
    "current/lib/cmp/base.talma",
    BASE_SHA,
    K20_SEED_SHA,
    K20_BASE_SHA,
    "clif_A == clif_B == clif_C == current/frozen.clif",
    "clif_A != clif_B",
    "immediate-parent",
    "inherited active-pass",
    str(CLIF_A_SIZE),
    CLIF_A_SHA,
    "mlFreeOutputBuffer",
    "mlFreeSourceBuffers",
    "readAllGo",
    "mlLoadProgram",
    "13-word",
    "offset 96",
    "Owner:",
    "Last read:",
    "No escaping pointer:",
    "output buffer",
    "source buffer",
    "no process-exit registry",
    "26 blocks",
    "3735856",
    "5 blocks",
    "98416",
    "2468146",
    "9239",
    "2458907",
    "88876856",
    "3952256",
    "84924600",
    "2474395",
    "9276",
    "2465119",
    "89077216",
    "7688592",
    "81388624",
    "2097176",
    "1638680",
    "1442072",
    "2468150",
    "9267",
    "2458883",
    "7688304",
    "81189040",
    "2474391",
    "9248",
    "2465143",
    "89076728",
    "3952544",
    "85124184",
    "2474395",
    "27171",
    "62",
    "27109",
    "987768",
    "43424",
    "944344",
    "54342",
    "129",
    "54213",
    "190197",
    "464",
    "189733",
    "65624",
    "32792",
    "fault compiler",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "63 errors from 5 contexts",
    "30772 errors from 52 contexts",
    "30729 errors from 52 contexts",
    "0 errors from 0 contexts",
    "0.185792",
    "0.171022",
    "-7.95%",
    "118372",
    "114680",
    "2485184",
    "9276",
    "2485129",
    "2465119",
    "89122040",
    "89077216",
    "+16765.45%",
    "self-compile free",
    "current/COMPILER_BENCHMARK.md",
    "OUTCOME T-C3=not met",
    "no target is marked met",
    "F049",
    "F070",
    "carried",
    "F079",
    "resolved",
    "closure:3",
    "rows=79",
    "closure=3",
    "Falsifier:",
)
FINDINGS_TOKENS = (
    "talma_k21",
    "current/OWNERSHIP_RELEASE.md",
    "2474395",
    "9276",
    "2465119",
    "7688592",
    "81388624",
    "3735856",
    "26 blocks",
    "98416",
    "5 blocks",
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
    print(f"K21 RELEASE POLICY FAIL: {message}")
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
        fail("k21 release record heading count is not 1")
    start = record.index(RECORD_TITLE + "\n")
    body = record[start:]
    for section in RECORD_SECTIONS:
        count = body.count(section + "\n")
        if count != 1:
            fail(f"release record section {section} count is {count} expected 1")
    order = [body.index(section + "\n") for section in RECORD_SECTIONS]
    if order != sorted(order):
        fail("k21 release record sections are not in order")
    require_tokens("k21 release record", body, RECORD_TOKENS)
    if MET_CLAIM_PATTERN.search(body):
        fail("k21 release record carries a positive T-C3 met claim")
    if "/tmp/" in body and "current/COMPILER_BENCHMARK.md" not in body:
        fail("k21 release record missing record-path disclaimer")


def check_rotation_and_sources(root):
    current = root / "current"
    k21 = root / "tiers" / "talma_k21"
    k22 = root / "tiers" / "talma_k22"
    k23 = root / "tiers" / "talma_k23"
    k24 = root / "tiers" / "talma_k24"
    k25 = root / "tiers" / "talma_k25"
    k26 = root / "tiers" / "talma_k26"
    k27 = root / "tiers" / "talma_k27"
    current_files = sorted(p for p in current.rglob("*") if p.is_file())
    if len(current_files) != 102:
        fail(f"current file count is {len(current_files)} expected 102")
    k26_files = sorted(p for p in k26.rglob("*") if p.is_file())
    if len(k26_files) != 84:
        fail(f"retained tiers/talma_k26 file count is {len(k26_files)} expected 84")
    k27_files = sorted(p for p in k27.rglob("*") if p.is_file())
    if len(k27_files) != 86:
        fail(f"retained tiers/talma_k27 file count is {len(k27_files)} expected 86")
    k25_files = sorted(p for p in k25.rglob("*") if p.is_file())
    if len(k25_files) != 82:
        fail(f"retained tiers/talma_k25 file count is {len(k25_files)} expected 82")
    k24_files = sorted(p for p in k24.rglob("*") if p.is_file())
    if len(k24_files) != 80:
        fail(f"retained tiers/talma_k24 file count is {len(k24_files)} expected 80")
    k23_files = sorted(p for p in k23.rglob("*") if p.is_file())
    if len(k23_files) != 78:
        fail(f"retained tiers/talma_k23 file count is {len(k23_files)} expected 78")
    k22_files = sorted(p for p in k22.rglob("*") if p.is_file())
    if len(k22_files) != 76:
        fail(f"retained tiers/talma_k22 file count is {len(k22_files)} expected 76")
    k21_files = sorted(p for p in k21.rglob("*") if p.is_file())
    if len(k21_files) != 73:
        fail(f"retained k21 file count is {len(k21_files)} expected 73")
    names = {p.relative_to(k21).as_posix() for p in k21_files}
    for needed in ("test/k21_release.py", "test/k21_release_policy.py"):
        if needed not in names:
            fail(f"missing retained k21 file: tiers/talma_k21/{needed}")
    k20_files = sorted(
        p for p in (root / "tiers" / "talma_k20").rglob("*") if p.is_file()
    )
    if len(k20_files) != 71:
        fail(f"retained tiers/talma_k20 file count is {len(k20_files)} expected 71")
    tier_dirs = sorted(p for p in (root / "tiers").iterdir() if p.is_dir())
    if len(tier_dirs) != 88:
        fail(f"retained tier count is {len(tier_dirs)} expected 88")
    k20_seed = (root / "tiers" / "talma_k20" / "frozen.clif").read_bytes()
    if len(k20_seed) != K20_SEED_SIZE:
        fail(f"retained k20 seed size is {len(k20_seed)}")
    if hashlib.sha256(k20_seed).hexdigest() != K20_SEED_SHA:
        fail("retained k20 seed sha256 differs from recorded k20 seed")
    k20_base = (root / "tiers" / "talma_k20" / "lib" / "cmp" / "base.talma").read_bytes()
    if hashlib.sha256(k20_base).hexdigest() != K20_BASE_SHA:
        fail("retained k20 base.talma sha256 differs from recorded k20 base")
    expected = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}"
        for p in sorted((k21 / "lib" / "cmp").glob("*.talma"))
    ]
    changed = []
    for rel in expected:
        cur = k21 / rel
        old = root / "tiers" / "talma_k20" / rel
        if not old.is_file():
            fail(f"retained k20 missing compiler file: {rel}")
        if cur.read_bytes() != old.read_bytes():
            changed.append(rel)
    expected_changed = [
        "lib/cmp/base.talma",
        "lib/cmp/loader.talma",
        "src/compiler.talma",
    ]
    if sorted(changed) != expected_changed:
        fail(f"k21 compiler source allowlist changed files: {sorted(changed)}")
    seed = (k21 / "frozen.clif").read_bytes()
    if len(seed) != SEED_SIZE:
        fail(f"k21 seed size is {len(seed)} expected {SEED_SIZE}")
    if hashlib.sha256(seed).hexdigest() != SEED_SHA:
        fail("k21 seed sha256 differs from recorded k21 seed")



def check_current_hashes(root):
    current = root / "tiers" / "talma_k21"
    for rel, want in (
        ("src/compiler.talma", SOURCE_SHA),
        ("lib/cmp/loader.talma", LOADER_SHA),
        ("lib/cmp/base.talma", BASE_SHA),
    ):
        got = hashlib.sha256((current / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"current/{rel} sha256 is {got} expected {want}")


def check_source_tokens(root):
    base = read(root, "tiers/talma_k21/lib/cmp/base.talma")
    if base.count("(let _ (free oldData)") != 2:
        fail("base.talma free-old site count is not 2")
    if base.count("(let _ (free buf)") != 1:
        fail("base.talma readAllGo growth free site count is not 1")
    if '(extern "free"' not in base:
        fail("base.talma missing free extern")
    loader = read(root, "tiers/talma_k21/lib/cmp/loader.talma")
    for token in (
        "(export mlLoadProgram mlFreeOutputBuffer mlFreeSourceBuffers)",
        "(extern \"free\"",
        "(mlAlloc 13)",
        "(storeI64 (listNew 8) (iadd c 96))",
        "(iadd ctx 96)",
        "(defn mlFreeOutputBuffer",
        "(defn mlFreeSourceBuffers",
        "(tuple forms 0 0 (loadI64 (iadd ctx 96)))",
    ):
        if token not in loader:
            fail(f"loader.talma missing release token: {token}")
    compiler = read(root, "tiers/talma_k21/src/compiler.talma")
    for token in (
        "(let (forms tgtP tgtL srcs) (mlLoadProgram argc argv)",
        "(let _ (mlFreeOutputBuffer buf)",
        "(let _ (mlFreeSourceBuffers srcs)",
    ):
        if token not in compiler:
            fail(f"compiler.talma missing release token: {token}")
    runner = read(root, RUNNER)
    for token in (
        "K21 RELEASE OK",
        "RELEASE_BLOCKS = 5",
        "RELEASE_BYTES = 98416",
        "FAULT_DELTAS",
        "make_fault_tree",
        "build_fault_seed",
        "fault_output",
        "fault_source",
        "fault_all",
        "assertion=failed-as-expected",
        "output release",
        "source-end release",
        "readAllGo growth free",
        "--driver",
    ):
        if token not in runner:
            fail(f"k21 release runner missing token: {token}")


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
        for token in (
            "k1", "k18", "k19", "k20",
            "current/test/multi_compile_driver.talma",
            "current/test/multi_compile.py",
            "current/MULTI_COMPILE_BASELINE.md",
            "current/OWNERSHIP_RELEASE.md",
            "instrument limits", "falsifier", "decision request",
            "T-C3", "T-C4", "not met", "no target is marked met",
            "replacement `T-C3` steady-state invariant",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing historical token: {token}")
        for token in FINDINGS_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k21 token: {token}")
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
    c3 = [line for line in milestone.splitlines() if line.startswith("| T-C3 |")]
    if len(c3) != 1:
        fail("milestone active T-C3 row count is not 1")


def validate_report_text(text):
    line = next(
        (l for l in text.splitlines() if l.startswith("K21 RELEASE OK: ")), None
    )
    if line is None:
        fail("release report missing K21 RELEASE OK line")
    tokens = (
        "output_sha256=3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
        "output_bytes=16491",
        "release_blocks_per_cycle=5",
        "release_bytes_per_cycle=98416",
        "fault_output=[delta_blocks=3 delta_bytes=65624 assertion=failed-as-expected]",
        "fault_source=[delta_blocks=2 delta_bytes=32792 assertion=failed-as-expected]",
        "fault_all=[delta_blocks=0 delta_bytes=0 assertion=failed-as-expected]",
        "fault_assertions=all_failed_as_expected",
        "caps=compile-4GB-vmem-60s/run-32GB-vmem-60s",
    )
    for token in tokens:
        if token not in line:
            fail(f"release report missing token: {token}")
    if not re.search(r"valgrind_child=\[VALGRIND status=(?:ran [^\]]*|skip name=\S+ reason=\S+[^\]]*)\]", line):
        fail("release report Valgrind result is not ran or a named skip")
    if "VALGRIND status=ran" in line:
        if "invalid_access=none" in line:
            if "errors=0 contexts=0" not in line:
                fail("release report clean Valgrind counts differ from 0/0")
        elif "invalid_access=reported" in line:
            if "errors=63 contexts=5" not in line:
                fail("release report Valgrind compiler errors/contexts differ from 63/5")
        else:
            fail("release report Valgrind ran line missing invalid_access field")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--validate-report", default=None)
    args = ap.parse_args()
    if args.validate_report:
        path = pathlib.Path(args.validate_report)
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            fail(f"cannot read report: {exc}")
        validate_report_text(text)
        print(
            "K21 RELEASE POLICY OK: report_valid=yes release_blocks=5 "
            "release_bytes=98416 fault_assertions=3 outcome=not_met"
        )
        return 0
    root = pathlib.Path(args.root).resolve()
    record = read(root, RECORD)
    check_record(record)
    check_rotation_and_sources(root)
    check_source_tokens(root)
    check_current_hashes(root)
    check_findings(root)
    print(
        "K21 RELEASE POLICY OK: "
        f"sections={len(RECORD_SECTIONS)} tokens={len(RECORD_TOKENS)} "
        "allowlist=3 changed=compiler,loader,base fixed_point=immediate_parent "
        "lifetime_proof=ok fault_compiler=ok release_bound=26/3735856 "
        "fixed_input=5/98416 rows=79 closure=3 f049_f070=carried t_c3=not_met"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
