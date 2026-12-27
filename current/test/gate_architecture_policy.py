#!/usr/bin/env python3
"""Static policy checker for the talma_k46 gate architecture and growth rule."""

import argparse
import hashlib
import pathlib
import re
import shutil
import sys
import tempfile

ARCH = "current/GATE_ARCHITECTURE.md"
CHECK_STEP = "current/check-step.sh"
CHECK_DOCS = "current/check-docs.sh"
MANIFEST = "current/frozen_history_manifest.json"
RETIRED_TEST_FILES = (
    "k20_growth_policy.py",
    "k21_release.py", "k21_release_policy.py",
    "k22_valgrind_policy.py", "k22_valgrind_triage.py",
    "k23_heap_classification.py",
    "k24_release.py", "k24_release_policy.py",
    "k25_release.py", "k25_release_policy.py",
    "k26_release.py", "k26_release_policy.py",
    "k27_release.py", "k27_release_policy.py",
    "k28_release.py", "k28_release_policy.py",
    "k29_gate_cost_policy.py",
    "k30_release.py", "k30_release_policy.py",
    "k31_release.py", "k31_release_policy.py",
    "k32_release.py", "k32_release_policy.py",
    "k33_release.py", "k33_release_policy.py",
    "k34_release.py", "k34_release_policy.py",
    "k35_release.py", "k35_release_policy.py",
    "k36_release.py", "k36_release_policy.py",
    "k37_release.py", "k37_release_policy.py",
    "k38_release.py", "k38_release_policy.py",
    "k39_release.py", "k39_release_policy.py",
    "k40_release.py", "k40_release_policy.py",
    "k41_release.py", "k41_release_policy.py",
    "k42_release.py", "k42_release_policy.py",
    "k43_release.py", "k43_release_policy.py",
    "k44_release.py", "k44_release_policy.py",
    "k45_release.py", "k45_release_policy.py",
)
K46_CONTROL_SPREAD_TOKENS = (
    'parent_control_spread_kib=420 child_control_spread_kib=324',
    'tier history: k42 428/552, k43 156/584, k44 420/324, k45 420/324',
    'same-tree rerun evidence: spread 384 and 164 KiB',
    'identical deterministic series',
    'implementer observed samples: 300/452, 272/368, 460, 148, 268',
    'Exact equality on these two fields is not a deterministic invariant',
    'correction is independent of the T-W3 lowering candidate',
    'numeric presence in gate and validator',
    'FIXED line missing or non-numeric parent_control_spread_kib',
    'missing_control_spread and nonnumeric_control_spread',
    'k42faults count 9 -> 11',
    'peak_rss_growth_above_control_spread and series_identical remain unchanged and are still executed',
    'all other K42 tokens and fault arms remain byte-identical except the two new fault arms and count updates',
    'no other inherited assertion, pin, or fault arm was changed except the two new arms and their counts',
)

ARCH_TOKENS = (
    "## Three layers",
    "## Retired-arm coverage policy",
    "## Rotation rule",
    "## Growth invariant",
    "## Adding a new invariant without duplicating",
    "## Coverage ledger",
    "current/test/frozen_history_audit.py",
    "current/frozen_history_manifest.json",
    "current/test/gate_policy_suite.py",
    "current/test/historical_evidence_policy.py",
    "current/test/gate_cost_policy.py",
    "current/test/build_frozen_history_manifest.py",
    "B-GATE-MECH",
    "fixed_records",
    "current behavioral regression suite",
    "current-tier certification",
    "frozen-history manifest audit",
    "every retired historical assertion has a one-to-one replacement",
    "active gate work is bounded and does not grow with tier count",
    "no timing pass/fail threshold",
    "no CI timing assertion",
    "manifest-covered file that is not checked",
    "K36a",
    "K37a",
    "K38a",
    "K39a",
    "K40a",
    "K41a",
    "K42a",
    "K43a",
    "K44a",
    "K45a",
    "K46a",
    "L4 STOP record and json_filter profiling tier",
    "json_filter profiling tier",
    "T-W3 append-copy unroll peephole",
    "B-DIGIT-APPEND-LOWERING",
    "no new B-* step",
    "B-STORED-RECORDS",
    "B-LOADER-ALLOC-RECORDS",
    "B-LOADER-RETURN-TUPLE",
    "B-LOADER-LOCAL-PAIRS",
    "B-LOADER-ROOT-PAIRS",
    "B-LOADER-CONTEXT-LISTS",
    "B-BYTE-INDUCTION-FILL",
    "byte-induction fill peephole",
    "per-module localAll pair and list release",
    "loader root and include-dir pair and list release",
    "loader context internal-list release",
    "loader allocation record release",
    "caller-owned",
    "measurement and docs tier",
    "fresh k31 workload rerun",
    "89 retained tiers",
    "91 retained tiers",
    "92 retained tiers",
    "93 retained tiers",
    "94 retained tiers",
    "95 retained tiers",
    "96 retained tiers",
    "97 retained tiers",
    "98 retained tiers",
    "99 retained tiers",
)

RETIRED_STEP_RE = re.compile(r'^\s*step\s+"\(K(\d+)([a-d])\)', re.M)
ACTIVE_RETIRED_PATH_RE = re.compile(
    r"(?<!tiers/talma_k35/)current/test/(k\d+_(?:release|release_policy|gate_cost_policy|growth_policy)\.py|k2[12]_valgrind_(?:policy|triage)\.py|k23_heap_classification\.py)"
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


def check_arch_text(text):
    lowered = text.lower()
    for token in ARCH_TOKENS:
        if token.lower() not in lowered:
            fail(f"GATE_ARCHITECTURE missing required token: {token}")
    for token in K46_CONTROL_SPREAD_TOKENS:
        if token not in text:
            fail(f"GATE_ARCHITECTURE missing k46 control-spread token: {token}")


def check_check_step_text(text):
    stripped = "\n".join(
        line for line in text.splitlines() if not line.lstrip().startswith("#")
    )
    for match in RETIRED_STEP_RE.finditer(stripped):
        number = int(match.group(1))
        if number < 46:
            fail(f"retired arm is still executed: K{match.group(1)}{match.group(2)}")
    for match in ACTIVE_RETIRED_PATH_RE.finditer(stripped):
        fail(f"retired per-tier script is still referenced: current/test/{match.group(1)}")
    for token in (
        'step "(K46a)',
        'step "(B-DIGIT-APPEND-LOWERING)',
        'step "(B-BYTE-INDUCTION-FILL)',
        'step "(B-STORED-RECORDS)',
        'step "(B-LOADER-ALLOC-RECORDS)',
        'step "(B-LOADER-RETURN-TUPLE)',
        'step "(B-LOADER-LOCAL-PAIRS)',
        'step "(B-LOADER-ROOT-PAIRS)',
        'step "(B-LOADER-CONTEXT-LISTS)',
        'step "(M1)',
        'step "(P1)',
        'step "(B-GATE-MECH)',
        "frozen_history_audit.py",
        "gate_policy_suite.py",
    ):
        if token not in stripped:
            fail(f"check-step.sh missing required active layer token: {token}")


def check_active_files(root):
    test_dir = root / "current" / "test"
    for name in RETIRED_TEST_FILES:
        if (test_dir / name).exists():
            fail(f"retired per-tier script remains in current/test: {name}")
    check_docs = read(root, CHECK_DOCS)
    for name in RETIRED_TEST_FILES:
        if name in check_docs:
            fail(f"check-docs.sh references retired per-tier script: {name}")
    if "gate_policy_suite.py" not in check_docs and "frozen_history_audit.py" not in check_docs:
        fail("check-docs.sh missing active policy suite or manifest audit")


def check_manifest_coverage(root, manifest_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "frozen_history_audit", root / "current" / "test" / "frozen_history_audit.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    import json
    manifest = json.loads(pathlib.Path(manifest_path).read_text(encoding="utf-8"))
    calls = []
    original = mod.sha256_file

    def spy(path):
        calls.append(str(pathlib.Path(path)))
        return original(path)

    mod.sha256_file = spy
    try:
        result = mod.audit(root, pathlib.Path(manifest_path))
    finally:
        mod.sha256_file = original
    expected = []
    for entry in manifest["tiers"]:
        for fentry in entry["files"]:
            expected.append(str(root / "tiers" / entry["tier"] / fentry["path"]))
    for fentry in manifest.get("fixed_records", []):
        expected.append(str(root / fentry["path"]))
    check_hashed_coverage(expected, calls, result)


def check_hashed_coverage(expected_paths, calls, result=None):
    if result is not None and len(calls) != result["files"] + result["tiers"] + result.get("fixed_records", 0):
        fail(
            "manifest-covered file is unchecked: hash calls "
            f"{len(calls)} expected {result['files'] + result['tiers'] + result.get('fixed_records', 0)}"
        )
    missing = sorted(set(expected_paths) - set(calls))
    if missing:
        fail(f"manifest-covered file is unchecked: {missing[0]}")


def validate(root):
    arch = read(root, ARCH)
    check_arch_text(arch)
    check_check_step_text(read(root, CHECK_STEP))
    check_active_files(root)
    check_manifest_coverage(root, root / MANIFEST)
    return len(ARCH_TOKENS)


def self_test(root):
    # Retired arm still executed.
    text = read(root, CHECK_STEP)
    try:
        check_check_step_text(text + '\nstep "(K2b) retired arm"\n')
    except PolicyError as exc:
        if "retired arm is still executed" not in str(exc):
            fail(f"self-test retired arm diagnostic differs: {exc}")
    else:
        fail("self-test retired arm still executed was accepted")
    for retired_label in ("K36a", "K37a", "K38a", "K39a", "K40a", "K41a", "K42a", "K43a", "K44a", "K45a"):
        try:
            check_check_step_text(text + f'\nstep "({retired_label}) retired arm"\n')
        except PolicyError as exc:
            if "retired arm is still executed" not in str(exc):
                fail(f"self-test {retired_label} retired arm diagnostic differs: {exc}")
        else:
            fail(f"self-test {retired_label} retired arm still executed was accepted")
    # Retired per-tier script still present.
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-gate-policy-"))
    try:
        for entry in root.iterdir():
            if entry.name == ".git":
                continue
            if entry.name == "current":
                shutil.copytree(entry, tmp / "current", symlinks=True)
            else:
                (tmp / entry.name).symlink_to(entry)
        (tmp / "current" / "test" / "k24_release.py").write_text(
            "#!/usr/bin/env python3\n", encoding="utf-8"
        )
        try:
            check_active_files(tmp)
        except PolicyError as exc:
            if "retired per-tier script remains" not in str(exc):
                fail(f"self-test retired script diagnostic differs: {exc}")
        else:
            fail("self-test retired per-tier script was accepted")
        # Manifest-covered file that is unchecked: drop one hash call.
        expected = [str(root / "tiers" / "talma_k35" / "PROPOSAL.md")]
        try:
            check_hashed_coverage(expected, [], {"files": 1, "tiers": 1})
        except PolicyError as exc:
            if "manifest-covered file is unchecked" not in str(exc):
                fail(f"self-test unchecked manifest diagnostic differs: {exc}")
        else:
            fail("self-test unchecked manifest file was accepted")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    try:
        if args.self_test:
            faults = self_test(root)
            print(f"GATE ARCHITECTURE POLICY SELFTEST OK: faults={faults}")
            return
        tokens = validate(root)
        print(f"GATE ARCHITECTURE POLICY OK: tokens={tokens} retired_arms_rejected=yes")
    except PolicyError as exc:
        print(f"GATE ARCHITECTURE POLICY FAIL: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
