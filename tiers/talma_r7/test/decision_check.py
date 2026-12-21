#!/usr/bin/env python3
"""Validate the talma_r7 deep-stack-safety decision record."""

import pathlib
import re
import sys

REQUIRED_SECTIONS = (
    "## 1. Status and scope",
    "## 2. Named tool requirements and surrogate shapes",
    "## 3. Options and selected strategy",
    "## 4. Depth ladder and caps",
    "## 5. Probe matrix and output or failure bounds",
    "## 6. Nested ADT construction/release observation",
    "## 7. Worklist and bounded-recursion contracts",
    "## 8. Compiler-change trigger and `talma_r9`",
    "## 9. `talma_r10` registry amendment fields",
    "## 10. Falsifiers and non-claims",
)

REQUIRED_TOKENS = (
    "frozen by `talma_r7`",
    "deep-stack-safety",
    "decision and probe tier",
    "no compiler source, seed, pinned root, runtime, assembler, driver, or old tier changes",
    "byte-identical",
    "no performance claim",
    "no compile-time scaling set",
    "no new `.talma` module under `talma_prereqs/lib/`",
    "selected option: option (a)",
    "option (b)",
    "option (c)",
    "named tool requirement",
    "bdu",
    "bjq",
    "bfd",
    "bgrep",
    "size(i) = 1000 + (i mod 8)",
    "plen(i) = 1 + (i mod 5)",
    "value(i) = 10 + (i mod 13)",
    "klen(i) = 1 + (i mod 3)",
    "seglen(i) = 2 + (i mod 5)",
    "errcode(i) = 3 + (i mod 4)",
    "matchflag(i)",
    "checksum(i) = 1 + (i mod 251)",
    "result <shape> <depth> <count> <sum>",
    "limit <shape> <depth> 4096",
    "build <shape> <depth> <count> <sum>",
    "dropped <shape> <depth> <count> <sum>",
    "rec",
    "work",
    "flat",
    "bounded",
    "build",
    "drop",
    "0, 1, 16, 256, 4096, 4097, 65536, 262144, 1048576",
    "ulimit -c 0",
    "ulimit -v 4000000",
    "ulimit -v 32000000",
    "ulimit -s 8192",
    "timeout 60",
    "4 gb",
    "32 gb",
    "8 mb",
    "60 s",
    "16384 kb",
    "exit `64`",
    "exit `139`",
    "stack cap",
    "depth 4096",
    "depth 4097",
    "depth 65536",
    "depth 262144",
    "depth 1048576",
    "`depth >= 4096`",
    "depth >= limit",
    "sentinel",
    "limit = 4096",
    "malloc == free",
    "live == 0",
    "malloc > 0",
    "valgrind",
    "error summary: 0 errors",
    "definitely lost",
    "invalid read",
    "depth 16",
    "depth 256",
    "instrument limits",
    "compiler/rc ownership tier",
    "minimal reproducer",
    "iterative drop walker",
    "explicit-release",
    "continuation",
    "talma_r9",
    "talma_r10",
    "structure-registry.md",
    "role",
    "name contract",
    "algorithm verdict",
    "evidence",
    "replacement trigger",
    "dwrunraw",
    "dwworkwalk",
    "dwflatwalk",
    "dwpackbound",
    "dwfreeRaw".lower(),
    "falsifier",
    "premises",
    "step",
    "o(n)",
    "o(limit)",
    "o(depth)",
    "no json parser or serializer",
    "no item 5 library",
    "no float type or operation",
    "no regex or glob",
    "no phase-2 tool benchmark",
    "no quiet-machine",
    "no new shared module under `talma_prereqs/lib/std/pre/`",
    "no compiler change",
    "non-claims",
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
