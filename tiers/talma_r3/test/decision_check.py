#!/usr/bin/env python3
"""Validate the talma_r3 owned and drop-tracked element storage record."""

import pathlib
import re
import sys


REQUIRED_TOKENS = (
    "frozen by `talma_r3`",
    "decision and probe tier",
    "no compiler, library, or runtime change",
    "no performance claim",
    "no compile-time scaling set",
    "byte-identical",
    "named tool requirement",
    "bdu",
    "bjq",
    "bfd",
    "bgrep",
    "std/pre/",
    "talma_prereqs/lib/std/pre/",
    "Rejected option (b)",
    "Rejected option (c)",
    "transient builder",
    "never escape",
    "converted to an immutable value",
    "freed at the boundary",
    "owned element storage contract",
    "owner",
    "increments",
    "drops",
    "scope exit",
    "String",
    "empty container",
    "error-path",
    "Option",
    "Result",
    "Error",
    "boundary",
    "Alias bindings",
    "persistent update",
    "old `Map` or `Set` binding",
    "shared subtree",
    "duplicate equal keys",
    "duplicate equal values",
    "read-only borrow",
    "last-use",
    "move",
    "drop order",
    "fixture shapes",
    "c1/c2",
    "drop-placement",
    "vtFindByTag",
    "root separation",
    "migration constraint",
    "`Array` and `Buffer` names, signatures, traps, limits, explicit-free rules, and module hashes are pinned",
    "exit 136",
    "1152921504606846975",
    "4294967287",
    "i64",
    "bytes",
    "arrPush",
    "bufPushByte",
    "shared backing pointer",
    "interposer",
    "MALLOC == FREE",
    "LIVE == 0",
    "Valgrind memcheck",
    "poison",
    "dec-below-zero",
    "instrument limits",
    "cannot attribute a leak to a field",
    "RC imbalance that nets to zero",
    "poison covers dropped Talma cells and not raw libc backing stores",
    "fixed point is blind to library-only modules",
    "O(1)",
    "O(log n)",
    "comparator calls",
    "persistent path-copy",
    "talma_r10",
    "registry amendment",
    "`Map K V`",
    "`Set K`",
    "sort",
    "provisional pending `talma_r5`",
    "talma_r9",
    "compiler-change trigger",
    "falsifier",
    "derived",
    "hypothesis",
    "measured",
    "item 5",
    "JSON parser or serializer",
    "float type or operation",
    "phase-2 tool benchmark",
    "no compiler or pinned-root change",
    "no new `.talma` module under `talma_prereqs/lib/`",
    "no quiet-machine timing claim",
)

REQUIRED_SECTIONS = (
    "## 1. Status and scope",
    "## 2. Named tool requirements",
    "## 3. Options and selected option",
    "## 4. Owned element storage contract",
    "## 5. Alias, move, borrow, and drop behavior",
    "## 6. Raw backing storage and pinned Array and Buffer migration constraint",
    "## 7. Probe matrix and measured evidence",
    "## 8. Derived complexity and allocation per operation",
    "## 9. Compatibility, registry amendments, and consolidation",
    "## 10. Compiler-change trigger and falsifiers",
    "## 11. Non-claims",
)

OPTION_A_TOKENS = (
    "transient builder rule",
    "never escape",
    "converted to an immutable value",
    "freed at the boundary",
    "no compiler change",
)

OPTION_B_TOKENS = (
    "requires a compiler change",
    "talma_r9",
    "fixed-point",
    "migration plan",
    "Array",
    "Buffer",
)

OPTION_C_TOKENS = (
    "explicit-release",
    "never escape",
    "converted to immutable values",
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

    option_matches = re.findall(r"Selected option:\s*option \(([abc])\)", norm)
    if len(option_matches) != 1:
        fail("missing selected option statement: expected exactly one 'Selected option: option (a|b|c)'")
    option = option_matches[0]

    if option == "a":
        for token in OPTION_A_TOKENS:
            if token.lower() not in norm_l:
                fail(f"option (a) missing required transient-builder/clause statement: {token}")
    elif option == "b":
        for token in OPTION_B_TOKENS:
            if token.lower() not in norm_l:
                fail(f"option (b) missing required compiler/migration statement: {token}")
    elif option == "c":
        for token in OPTION_C_TOKENS:
            if token.lower() not in norm_l:
                fail(f"option (c) missing required transient-builder statement: {token}")
    else:
        fail("unknown selected option")

    for token in REQUIRED_TOKENS:
        if token.lower() not in norm_l:
            fail(f"missing required token: {token}")

    print(f"DECISION CHECK OK: {path} ({len(text.encode('utf-8'))} bytes, option={option})")


if __name__ == "__main__":
    main()
