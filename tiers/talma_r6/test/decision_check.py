#!/usr/bin/env python3
"""Validate the talma_r6 view semantics decision record."""

import pathlib
import re
import sys

REQUIRED_SECTIONS = (
    "## 1. Status and scope",
    "## 2. Named tool requirements",
    "## 3. Inherited s2/s3 byte-view contract preserved",
    "## 4. Borrowed view lifetime and alias rules",
    "## 5. Checked bounds and overflow safety",
    "## 6. Boundary-aware scalar slicing contract",
    "## 7. Copy-versus-view contract",
    "## 8. Deep and partial view representation",
    "## 9. Boundary-helper name contract and `talma_r10` registry amendments",
    "## 10. Compiler-change trigger and falsifiers",
    "## 11. Non-claims",
)

REQUIRED_TOKENS = (
    "frozen by `talma_r6`",
    "decision and probe tier",
    "no compiler source, seed, pinned root, runtime, assembler, driver, or old tier changes",
    "byte-identical",
    "no performance claim",
    "no compile-time scaling set",
    "no new `.talma` module under `talma_prereqs/lib/`",
    "selected option: option (a)",
    "rejected option (b)",
    "rejected option (c)",
    "named tool requirement",
    "bjq",
    "bdu",
    "bfd",
    "bgrep",
    "utf-8 scalar",
    "escape",
    "json value slices",
    "path and name byte ranges",
    "deep input boundaries",
    "inherited s2/s3 byte-view contract",
    "40-byte",
    "stringview",
    "owner pointer",
    "bytes pointer",
    "length",
    "type_tag = 0",
    "header fields",
    "rc",
    "ctor_id",
    "stringslice",
    "viewslice",
    "off < 0",
    "len < 0",
    "off > owner_len",
    "len > owner_len - off",
    "exit 136",
    "viewbyte",
    "masked",
    "0..255",
    "viewlen",
    "viewdecodeat",
    "viewvalid",
    "continuation start",
    "truncated tail",
    "invalid utf-8",
    "stringcopy",
    "remains unchecked",
    "v1-v14",
    "u1-u13",
    "reuse and transmute",
    "poison extent",
    "may split utf-8 scalars",
    "owner rc",
    "root owner",
    "outlive a local owner binding",
    "alias bindings",
    "overlapping views",
    "immutable",
    "raw `extern` writes",
    "outside the safe surface",
    "owner-first",
    "view-first",
    "child view",
    "no-leak",
    "no-uaf",
    "precondition order",
    "remaining length",
    "overflow-safe",
    "off + len",
    "i + width",
    "i64",
    "minimum",
    "maximum",
    "boundary-aware scalar slicing",
    "viewboundaryat",
    "viewboundaryscan",
    "viewboundaryslice",
    "failure channel",
    "continuation-start",
    "truncated-tail",
    "read past",
    "view_len",
    "noncharacters",
    "no normalization",
    "collation",
    "copy-versus-view",
    "o(1)",
    "no payload byte is copied",
    "stringcopyvalid",
    "buffer",
    "array",
    "independent storage",
    "do not retain the owner",
    "materialization",
    "validation status",
    "not conflated",
    "api reconciliation",
    "deep and partial view representation",
    "nested `viewslice`",
    "depth 4096",
    "flat representation",
    "no parent-view chain",
    "drop does not recurse through views",
    "derived o(1) slice",
    "o(n) boundary",
    "premises",
    "step",
    "falsifier",
    "valgrind",
    "32 gb",
    "60 s",
    "4 gb",
    "role",
    "name contract",
    "algorithm verdict",
    "evidence",
    "replacement trigger",
    "talma_r10",
    "registry amendment",
    "stringview",
    "structure-registry.md",
    "compiler-change trigger",
    "talma_r9",
    "continuation start",
    "copy and view operations are conflated",
    "deep or partial view representation",
    "non-claims",
    "no item 5 library",
    "no json parser or serializer",
    "no float type or operation",
    "no regex or glob",
    "no phase-2 tool benchmark",
    "no quiet-machine timing assertion",
    "no new shared module under `talma_prereqs/lib/std/pre/`",
    "no new `coretype`/`type` cell",
    "no inline `viewbyte` change",
    "measured",
    "derived",
    "hypothesis",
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
    selections = re.findall(r"selected option:\s*option \(([abc])\)", norm_l)
    if selections != ["a"]:
        fail("missing selected option statement: expected exactly one 'Selected option: option (a)'")
    for token in REQUIRED_TOKENS:
        if token.lower() not in norm_l:
            fail(f"missing required token: {token}")
    print(f"DECISION CHECK OK: {path} ({len(text.encode('utf-8'))} bytes, option=a)")


if __name__ == "__main__":
    main()
