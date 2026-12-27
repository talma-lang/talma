#!/usr/bin/env python3
"""Static layout-sensitivity policy checker for the talma_k53 tier.

Checks the durable layout-sensitivity policy in docs/PERFORMANCE_DISCIPLINE.md,
the selected padding-function insertion protocol, the required numeric
immediate-parent layout fields, the recorded Phase 1 evidence in
current/PROPOSAL.md and current/FREEZE_READINESS.md, the unchanged strict
child-below-parent and 10% margins, the absence of timing or CI timing
assertions, and the absence of layout waiver or normalization claims.
"""

import argparse
import pathlib
import re
import shutil
import sys
import tempfile

REQUIRED_FIELDS = (
    "layout_method=",
    "layout_address_shift_bytes=",
    "layout_variants=",
    "layout_output_equality=",
    "layout_instructions_note=",
    "layout_wall_spread_percent=",
    "layout_cycles_spread_percent=",
    "layout_seed_delta_bytes=",
    "layout_text_delta_bytes=",
    "layout_instrument_limits=",
)

PROTOCOL_TOKENS = (
    "padding-function insertion",
    "layout_method=padding-function insertion",
    "strict child-below-parent",
    "10% non-free margin",
    "10% scaling margin",
    "k14 record checks",
    "no timing pass/fail threshold",
    "no CI timing assertion",
    "report-only evidence outside CI",
    "no waiver or normalization is permitted",
)

EVIDENCE_MEASURED_TOKENS = (
    "layout_method=padding-function insertion",
    "layout_address_shift_bytes=408",
    "layout_variants=6",
    "layout_output_equality=",
    "layout_instructions_note=",
    "layout_wall_spread_percent=4.03",
    "layout_cycles_spread_percent=6.24",
    "layout_seed_delta_bytes=0",
    "layout_text_delta_bytes=408",
    "layout_instrument_limits=",
    "padding-function insertion",
    "function-order permutation",
    "link or alignment variation",
    "325102",
    "325510",
    "408",
    "267",
    "0.198815",
    "0.206827",
    "923258151",
    "980862016",
    "0.139222",
    "0.164254",
    "17.98",
    "falsifier",
)

FORBIDDEN_PATTERNS = (
    (re.compile(r"(?i)\blayout\s+waiver\b"), "layout waiver claim"),
    (re.compile(r"(?i)\bnormalization\s+allowance\b"), "normalization allowance claim"),
    (re.compile(r"(?i)\blayout\s+normalization\b"), "layout normalization claim"),
    (re.compile(r"(?i)\bwaive[sd]?\s+(?:the\s+)?layout\b"), "layout waiver claim"),
    (re.compile(r"(?i)\btiming\s+(?:pass/fail\s+)?threshold\s*(?:is|:|=)\s*[0-9]"), "timing threshold claim"),
    (re.compile(r"(?i)\bwall[-\s]clock\s+(?:pass/fail\s+)?threshold\s*(?:is|:|=)\s*[0-9]"), "timing threshold claim"),
    (re.compile(r"(?i)\bCI\s+(?:job|workflow)\s+asserts?\s+(?:a\s+)?wall"), "CI timing assertion claim"),
    (re.compile(r"(?i)\bCI\s+timing\s+assertion\s*(?:is|:|=)\s*yes\b"), "CI timing assertion claim"),
    (re.compile(r"(?i)\blayout\s+tolerance\s+threshold\b"), "layout tolerance threshold claim"),
)


class PolicyError(Exception):
    pass


def fail(message):
    raise PolicyError(message)


def read(root, rel):
    path = root / rel
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {rel}: {exc}")


def require_tokens(label, text, tokens):
    for token in tokens:
        if token not in text:
            fail(f"{label} missing required token: {token}")


def check_forbidden_claims(label, text):
    for pattern, name in FORBIDDEN_PATTERNS:
        match = pattern.search(text)
        if match:
            fail(f"{label} carries forbidden {name}: {match.group(0)}")


def check_discipline(root):
    text = read(root, "docs/PERFORMANCE_DISCIPLINE.md")
    heading = "## Layout-sensitivity policy\n"
    if text.count(heading) != 1:
        fail(f"docs/PERFORMANCE_DISCIPLINE.md layout policy heading count is {text.count(heading)} expected 1")
    body = text.split(heading, 1)[1]
    for field in REQUIRED_FIELDS:
        if field not in body:
            fail(f"layout policy section missing required field: {field}")
    for token in PROTOCOL_TOKENS:
        if token not in body:
            fail(f"layout policy section missing required token: {token}")
    for token in (
        "calibrated by measured `.text` and symbol address changes",
        "scratch-only",
        "byte-identical",
        "strict child-below-parent assertion",
        "10% non-free and scaling margins",
        "single host and session",
        "process-start timing",
        "perf excludes kernel time",
        "no line-level cost",
        "address shift is not proof of a specific microarchitectural cause",
        "padding may shift multiple symbols and data addresses",
        "falsifier",
    ):
        if token not in body:
            fail(f"layout policy section missing required token: {token}")
    check_forbidden_claims("docs/PERFORMANCE_DISCIPLINE.md layout policy section", body)


def check_evidence(root):
    prop = read(root, "current/PROPOSAL.md")
    freeze = read(root, "current/FREEZE_READINESS.md")
    combined = prop + "\n" + freeze
    for label, text in (("current/PROPOSAL.md", prop), ("current/FREEZE_READINESS.md", freeze)):
        for token in REQUIRED_FIELDS:
            if token not in text:
                fail(f"k53 layout evidence missing measured field in {label}: {token}")
        for token in EVIDENCE_MEASURED_TOKENS:
            if token not in text:
                fail(f"k53 layout evidence missing measured token in {label}: {token}")
        if "Phase 1 experiment table" not in text:
            fail(f"k53 layout evidence missing Phase 1 experiment table in {label}")
        if "mechanism 1 met the pre-stated threshold" not in text:
            fail(f"k53 layout evidence missing selected-mechanism acceptance statement in {label}")
    check_docs = read(root, "current/check-docs.sh")
    if "current/test/layout_policy.py" not in check_docs:
        fail("current/check-docs.sh does not invoke current/test/layout_policy.py")
    if not (root / "current" / "test" / "layout_policy.py").is_file():
        fail("missing current/test/layout_policy.py")
    for rel, text in (
        ("docs/PERFORMANCE_DISCIPLINE.md", read(root, "docs/PERFORMANCE_DISCIPLINE.md")),
        ("current/PROPOSAL.md", prop),
        ("current/FREEZE_READINESS.md", freeze),
        ("current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md", read(root, "current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md")),
    ):
        check_forbidden_claims(rel, text)


def validate(root):
    check_discipline(root)
    check_evidence(root)
    return len(REQUIRED_FIELDS) + len(PROTOCOL_TOKENS)


def make_base(root):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-layout-policy-"))
    for entry in root.iterdir():
        if entry.name == ".git":
            continue
        if entry.name in ("current", "docs"):
            shutil.copytree(entry, tmp / entry.name, symlinks=True)
        elif entry.name in ("README.md", "BENCHMARKS.md"):
            shutil.copy2(entry, tmp / entry.name)
        else:
            (tmp / entry.name).symlink_to(entry)
    return tmp


def replace_file(path, old, new):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        fail(f"self-test mutation target missing in {path.name}: {old}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def append_file(path, text):
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")


def replace_all_file(path, old, new):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        fail(f"self-test mutation target missing in {path.name}: {old}")
    path.write_text(text.replace(old, new), encoding="utf-8")


def self_test(root):
    faults = [
        ("removed_protocol_field", lambda t: replace_all_file(
            t / "docs" / "PERFORMANCE_DISCIPLINE.md", "layout_method=",
            "layout_metod="),
         "layout policy section missing required field: layout_method="),
        ("modified_protocol_field", lambda t: replace_file(
            t / "docs" / "PERFORMANCE_DISCIPLINE.md", "layout_method=padding-function insertion",
            "layout_method=function-order permutation"),
         "layout policy section missing required token: layout_method=padding-function insertion"),
        ("missing_measured_evidence_field", lambda t: replace_all_file(
            t / "current" / "PROPOSAL.md", "layout_wall_spread_percent=",
            "layout_wall_spread_percentX="),
         "k53 layout evidence missing measured field in current/PROPOSAL.md: layout_wall_spread_percent="),
        ("missing_measured_evidence_token", lambda t: replace_all_file(
            t / "current" / "FREEZE_READINESS.md", "0.139222", "0.139223"),
         "k53 layout evidence missing measured token in current/FREEZE_READINESS.md: 0.139222"),
        ("inserted_waiver_claim", lambda t: append_file(
            t / "current" / "FREEZE_READINESS.md", "\nlayout waiver: layout drift is ignored.\n"),
         "layout waiver claim"),
        ("inserted_normalization_claim", lambda t: append_file(
            t / "current" / "PROPOSAL.md", "\nnormalization allowance: layout drift is normalized.\n"),
         "normalization allowance claim"),
        ("inserted_timing_threshold", lambda t: append_file(
            t / "current" / "PROPOSAL.md", "\nThe timing threshold is 1.5% for layout noise.\n"),
         "timing threshold claim"),
        ("inserted_ci_timing_claim", lambda t: append_file(
            t / "current" / "FREEZE_READINESS.md", "\nThe CI workflow asserts a wall limit for layout.\n"),
         "CI timing assertion claim"),
        ("missing_strict_child_token", lambda t: replace_all_file(
            t / "docs" / "PERFORMANCE_DISCIPLINE.md", "strict child-below-parent",
            "child-below-parent"),
         "layout policy section missing required token: strict child-below-parent"),
        ("missing_10_pct_margin_token", lambda t: replace_all_file(
            t / "docs" / "PERFORMANCE_DISCIPLINE.md", "10% non-free margin",
            "10% margin"),
         "layout policy section missing required token: 10% non-free margin"),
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
            print(f"LAYOUT POLICY SELFTEST OK: faults={faults}")
            return
        count = validate(root)
        print(
            "LAYOUT POLICY OK: "
            f"fields={len(REQUIRED_FIELDS)} protocol_tokens={len(PROTOCOL_TOKENS)} "
            f"evidence_tokens={len(EVIDENCE_MEASURED_TOKENS)} checks={count} "
            "mechanism=padding-function insertion strict=ok margins=ok no_timing=ok no_waiver=ok"
        )
    except PolicyError as exc:
        print(f"LAYOUT POLICY FAIL: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
