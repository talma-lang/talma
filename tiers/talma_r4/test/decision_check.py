#!/usr/bin/env python3
"""Validate the talma_r4 collection failure channel record."""

import pathlib
import re
import sys


REQUIRED_SECTIONS = (
    "## 1. Status and scope",
    "## 2. Named tool requirements",
    "## 3. Options and selected option",
    "## 4. Failure channel contract",
    "## 5. Precondition order and sentinel-to-error mapping",
    "## 6. Error variants and no-partial-write behavior",
    "## 7. Probe matrix and measured evidence",
    "## 8. Derived cell allocation and complexity",
    "## 9. Compatibility, registry amendments, and consolidation",
    "## 10. Compiler-change trigger and falsifiers",
    "## 11. Non-claims",
)

REQUIRED_TOKENS = (
    "frozen by `talma_r4`",
    "decision and probe tier",
    "collection failure channel",
    "no compiler, library, or runtime change",
    "no performance claim",
    "no compile-time scaling set",
    "byte-identical",
    "no new `.talma` module under `talma_prereqs/lib/`",
    "named tool requirement",
    "bjq",
    "bdu",
    "bfd",
    "bgrep",
    "malformed JSON",
    "schema mismatch",
    "Rejected option (b)",
    "Rejected option (c)",
    "existing `Map`/`Set` `Option` returns",
    "`std/fallible` wrappers",
    "later API tier",
    "trigger",
    "trapping accessors",
    "recoverable collection channels",
    "trap",
    "exit 136",
    "caller contract error",
    "pattern matching",
    "Some",
    "None",
    "Ok",
    "Err",
    "direct generic field accessor",
    "no new accessor name",
    "precondition order",
    "Precondition order and sentinel-to-error mapping",
    "sentinel-to-error mapping",
    "21 `std/fallible` wrappers",
    "readOnceR -1 0 -1",
    "InvalidHandle",
    "writeAllR",
    "open*R",
    "stat*R",
    "dirOpenR",
    "envGet*R",
    "dirNextIntoR",
    "dirCloseR",
    "path*R",
    "arg*R",
    "stringToBytesR",
    "pinned and unchanged",
    "IoError(errnoValue)",
    "InvalidArgument",
    "EmbeddedNul",
    "InvalidHandle",
    "OutOfRange",
    "InsufficientCapacity",
    "InvalidUtf8",
    "SizeLimit",
    "existing `Error` variants are pinned and unchanged",
    "item 5",
    "new registry row",
    "no-partial-write",
    "no-partial-write behavior",
    "caller output buffers unchanged on every error",
    "writeAllR",
    "no bytes-written count",
    "partial-write variant",
    "trigger to revisit",
    "probe matrix",
    "host conditions",
    "compile cap",
    "run cap",
    "exit `136`",
    "MALLOC == FREE",
    "LIVE == 0",
    "MALLOC > 0",
    "Valgrind",
    "emitted symbol evidence",
    "instrument limits",
    "Option A",
    "16-byte cell",
    "24-byte cell",
    "Result A E",
    "Error",
    "Stat",
    "48-byte `Stat` cell",
    "wrapper cell allocation per call",
    "trapping accessor guard",
    "no-partial-write precheck",
    "premises and step",
    "falsifier",
    "std/option",
    "std/result",
    "std/error",
    "std/fallible",
    "std/array",
    "std/buffer",
    "std/map",
    "std/set",
    "hashes unchanged",
    "registry amendment",
    "talma_r10",
    "provisional pending `talma_r5`",
    "STRUCTURE-REGISTRY.md",
    "POLICY.md",
    "compiler-change trigger",
    "talma_r9",
    "Selected option (a) needs no compiler change",
    "falsifiers",
    "no item 5 library",
    "no JSON parser or serializer",
    "no float type or operation",
    "no phase-2 tool benchmark or performance claim",
    "no compiler or pinned-root change",
    "no quiet-machine timing claim",
    "no new `Error` variant implementation",
    "measured",
    "derived",
    "hypothesis",
)

OPTION_A_TOKENS = (
    "existing `Map`/`Set` `Option` returns",
    "`std/fallible` wrappers",
    "cover the recovery paths",
    "later API tier",
    "trigger",
    "no compiler change",
)

OPTION_B_TOKENS = (
    "wholesale switching",
    "migration tier",
    "gate plan",
    "pinned signatures",
)

OPTION_C_TOKENS = (
    "new `Error` variants",
    "precondition checks",
    "item 5",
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
        if section.lower() not in norm_l:
            fail(f"missing required section: {section}")

    option_matches = re.findall(r"Selected option:\s*option \(([abc])\)", norm)
    if len(option_matches) != 1:
        fail("missing selected option statement: expected exactly one 'Selected option: option (a|b|c)'")
    option = option_matches[0]

    if option == "a":
        for token in OPTION_A_TOKENS:
            if token.lower() not in norm_l:
                fail(f"option (a) missing required map/set/fallible/accessor clause: {token}")
    elif option == "b":
        for token in OPTION_B_TOKENS:
            if token.lower() not in norm_l:
                fail(f"option (b) missing required migration clause: {token}")
    elif option == "c":
        for token in OPTION_C_TOKENS:
            if token.lower() not in norm_l:
                fail(f"option (c) missing required variant clause: {token}")
    else:
        fail("unknown selected option")

    for token in REQUIRED_TOKENS:
        if token.lower() not in norm_l:
            fail(f"missing required token: {token}")

    print(f"DECISION CHECK OK: {path} ({len(text.encode('utf-8'))} bytes, option={option})")


if __name__ == "__main__":
    main()
