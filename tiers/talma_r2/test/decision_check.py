#!/usr/bin/env python3
"""Validate the talma_r2 numeric/float model and comparator decision record.

The validator reads the decision record path and checks the required status,
scope, named-tool requirements, selected option, integer boundary conventions,
comparator total-order contract, boundary statements, derived bounds,
registry amendment fields, triggers, evidence falsifiers, and non-claims.
"""

import pathlib
import re
import sys


REQUIRED_TOKENS = (
    "frozen by `talma_r2`",
    "decision and probe tier",
    "no compiler, library, runtime, or float implementation change",
    "no performance claim",
    "no compile-time scaling set",
    "byte-identical to",
    "bdu",
    "bjq",
    "bfd",
    "bgrep",
    "orders sizes, modes, and inodes",
    "needs no floats",
    "Parsing and formatting belong to item 5",
    "Floats enter only with a named tool requirement",
    "Rejected option (b)",
    "Rejected option (c)",
    "integer model stays signed `i64`",
    "-2^63",
    "2^63-1",
    "runtime arithmetic",
    "`i64`-min literal",
    "overflow",
    "icmpLt",
    "icmpGt",
    "1152921504606846975",
    "9223372036854775807",
    "irreflexivity",
    "antisymmetry",
    "transitivity",
    "equality consistency",
    "determinism",
    "cmpI64",
    "cmpBytes",
    "cmpString",
    "unsigned byte lexicographic order",
    "0..255",
    "0xFF > 0x00",
    "embedded NUL",
    "negative length",
    "null pointer",
    "exit 136",
    "UTF-8 byte order",
    "no normalization or collation",
    "valid `String`",
    "canonical result is -1, 0, or 1",
    "sign only",
    "same-sign",
    "-2",
    "2",
    "equal-key equivalence",
    "single entry",
    "missing key",
    "None",
    "unchanged",
    "heap sort",
    "stable-sort",
    "multiset",
    "tie-break",
    "inconsistent",
    "caller contract error",
    "lookup hit and miss",
    "comparator agreement",
    "O(1)",
    "O(min(aLen, bLen))",
    "O(n log n)",
    "O(log n)",
    "comparator calls",
    "STRUCTURE-REGISTRY.md",
    "talma_r10",
    "`compare`",
    "`sort`",
    "`Map K V`",
    "`Set K`",
    "provisional pending `talma_r5`",
    "falsifier",
    "registry amendment",
    "no float implementation",
    "item 5",
    "talma_r9",
    "no float type",
    "no phase-2 benchmark",
    "compile-time scaling",
)

REQUIRED_SECTIONS = (
    "## 1. Status and scope",
    "## 2. Named tool requirements",
    "## 3. Selected numeric and float option",
    "## 4. Integer model and boundary conventions",
    "## 5. Comparator total-order contract",
    "## 6. Boundary and malformed-input statements",
    "## 7. Derived complexity and evidence",
    "## 8. Compatibility and registry amendment",
    "## 9. Evidence and falsifiers",
    "## 10. Non-claims",
)

OPTION_A_TOKENS = (
    "adds no float type and no float operation",
    "item-5 float parsing and formatting boundary",
    "Trigger for revisiting floats or `talma_r9`",
    "float parsing",
    "float formatting",
)

OPTION_B_TOKENS = (
    "width",
    "rounding",
    "NaN",
    "signed zero",
    "infinity",
    "comparison",
    "equality",
    "total-order",
    "talma_r9",
)


def fail(message):
    print(f"DECISION CHECK FAIL: {message}")
    sys.exit(1)


def main():
    if len(sys.argv) != 2:
        fail("usage: decision_check.py <decision-record>")
    path = pathlib.Path(sys.argv[1])
    if not path.is_file():
        fail(f"missing decision record: {path}")
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read decision record {path}: {exc}")
    if not text.strip():
        fail(f"empty decision record: {path}")

    norm = re.sub(r"\s+", " ", text)
    norm_l = norm.lower()

    for section in REQUIRED_SECTIONS:
        if section not in norm:
            fail(f"missing required section: {section}")

    option_match = re.search(r"Selected option:\s*option \(([abc])\)", norm)
    if not option_match:
        fail("missing selected option statement: expected 'Selected option: option (a|b|c)'")
    option = option_match.group(1)

    if option == "b":
        for token in OPTION_B_TOKENS:
            if token.lower() not in norm_l:
                fail(f"option (b) missing required float-model field: {token}")
    elif option == "a":
        for token in OPTION_A_TOKENS:
            if token.lower() not in norm_l:
                fail(f"option (a) missing required no-float/boundary statement: {token}")
    else:
        fail("option (c) requires a named tool requirement and rationale record")

    for token in REQUIRED_TOKENS:
        if token.lower() not in norm_l:
            fail(f"missing required token: {token}")

    print(f"DECISION CHECK OK: {path} ({len(text.encode('utf-8'))} bytes, option={option})")


if __name__ == "__main__":
    main()
