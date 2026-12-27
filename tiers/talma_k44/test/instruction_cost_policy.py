#!/usr/bin/env python3
"""Static policy checker for the talma_k28 tier fixed-input instruction cost record (talma_k17 instrument).

Checks current/INSTRUCTION_COST.md for the protocol, first record, reading
rule, instrument limits, and falsifier; checks current/test/perf_instructions.py
for single-event parsing, skip path, warm-up, interleaved ordering, CLIF
determinism and equality checks, same-binary control, environment context, and
self-test support; and rejects numeric timing thresholds or claims that CI
enforces a timing rule. Reads only static files; performs no timing and no
writes.
"""

import argparse
import ast
import pathlib
import re
import sys

RECORD_SECTIONS = (
    "# Fixed-input instruction cost record",
    "## Status",
    "## Cited inspiration",
    "## Protocol",
    "## First record: talma_k16 transition",
    "## Reading rule",
    "## Instrument limits",
    "## Falsifier",
)

RECORD_TOKENS = (
    "record-only fixed-input compiler cost instrument named `talma_k17`",
    "not a gate, asserts no threshold, and adds no CI timing assertion",
    "Wall time is an environment signal and is not the cost metric",
    "talma/bench-cost.sh",
    "docs/plans/performance.md",
    "Deterministic same-input cost measurement",
    "/home/hakim/Projects/fungal-lang/fungal",
    "read-only and non-binding",
    "current/test/perf_instructions.py",
    "current/src/compiler.talma",
    "-I current/lib",
    "tiers/talma_k14/frozen.clif",
    "current/frozen.clif",
    "LC_ALL=C",
    "perf stat -e instructions:u",
    "one single event only",
    "rejects a missing count, a non-single-event line, a scaling percentage",
    "Multiplex-scaled output is rejected",
    "perf stat -e instructions:u -- true",
    "perf instructions:u unavailable",
    "`--require-perf`",
    "never substitutes wall time for the instruction count",
    "4 GB vmem and 60 s",
    "32 GB vmem and 60 s",
    "ulimit -c 0",
    "one warm-up per compiler",
    "3 measured runs per side",
    "minimum is 2",
    "old, new, control_a, control_b",
    "taskset -c <cpu>",
    "empty stderr",
    "byte-identical CLIF across runs",
    "emission-neutral only when old and new CLIF are byte-identical",
    "same-binary control",
    "emitted CLIF bytes, peak RSS, and wall/user/sys time",
    "environment context beside the instruction counts",
    "Wall is not the cost metric",
    "no value is a pass/fail threshold",
    "`--self-test` uses a stub perf binary",
    "without depending on host perf",
    "161482",
    "perf version `7.3.9`",
    "perf_event_paranoid=2",
    "cpu 0 (taskset -c 0)",
    "3646226151",
    "2913376606",
    "3646226141",
    "2913376611",
    "3646226133",
    "3646226148",
    "2913376594",
    "2913376615",
    "2913376596",
    "2913376610",
    "2913376618",
    "2913376626",
    "0.000000%",
    "0.000001%",
    "same-binary control spread `0.000001%`",
    "-732849530 instructions:u",
    "-20.0989%",
    "1350425",
    "e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e",
    "1351823",
    "9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc",
    "clif_A != clif_B",
    "not emission-neutral",
    "118928",
    "118744",
    "0.190000",
    "0.170000",
    "0.193249",
    "0.177639",
    "-8.08%",
    "04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212",
    "032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337",
    "10 times the spread",
    "0.05%",
    "0.1%",
    "needs an attribution",
    "5%",
    "not a code-cost claim",
    "Fungal `docs/plans/performance.md`",
    "not a CI pass/fail rule",
    "counts user-space retired instructions only",
    "excludes kernel and syscall work",
    "does not see memory footprint, emitted-code size, processor frequency, or cache state",
    "includes process loader startup and has no phase attribution",
    "cannot attribute work to compiler phases or source functions",
    "does not measure wall time",
    "Peak RSS includes the loader and runtime",
    "single-host single-session",
    "skip condition",
    "probe failure",
    "missing `instructions:u` parse",
    "nondeterministic repeat CLIF",
    "failed single-event parse",
    "CLIF mismatch hidden behind a claimed emission-neutral delta",
    "wall-as-cost substitution",
    "claimed threshold that CI enforces",
    "control spread exceeds the recorded reading band or a per-run CLIF difference",
)

SCRIPT_TOKENS = (
    "DEFAULT_INPUT = \"current/src/compiler.talma\"",
    "DEFAULT_INCLUDE = \"current/lib\"",
    "PERF_EVENT = \"instructions:u\"",
    "env[\"LC_ALL\"] = \"C\"",
    "def parse_perf_output(text):",
    "if \"%\" in text:",
    "if len(events) != 1:",
    "<not supported>",
    "not counted",
    "time enabled",
    "count = parse_perf_output(perf_text)",
    "def check_determinism(records, side):",
    "check_determinism(all_runs[side], side)",
    "clif_equal = clif[\"old\"] == clif[\"new\"]",
    "emission_neutral=no",
    "control_spread = max(stats[\"control_a\"][\"spread\"], stats[\"control_b\"][\"spread\"])",
    "warm_up=1 per compiler",
    "warmup_{side}",
    "[skip] perf instructions:u unavailable:",
    "perf_event_paranoid={paranoid}",
    "[perf_bin, \"stat\", \"-e\", PERF_EVENT, \"--\", \"true\"]",
    "taskset",
    "peak_rss_kib",
    "wall_s",
    "user_s",
    "sys_s",
    "clif_bytes",
    "perf_event={PERF_EVENT} (single event, LC_ALL=C)",
    "def self_test():",
    "SELF-TEST OK:",
    "STUB_PERF_MUTATE_MEASURE_SEQ",
)

INTERLEAVE_BLOCK = (
    "        for side, binary in (\n"
    "                (\"old\", old_bin),\n"
    "                (\"new\", new_bin),\n"
    "                (\"control_a\", new_bin),\n"
    "                (\"control_b\", new_bin),\n"
    "            ):\n"
)

THRESHOLD_PATTERNS = (
    re.compile(r"(?i)\b(?:pass|fail|passes|fails)\s+(?:if|when)\b"),
    re.compile(r"(?i)\b(?:timing|wall[- ]clock|instruction[- ]cost)\s+(?:threshold|pass/fail)\s*(?:is|:)\s*\d"),
    re.compile(r"(?i)\bnumeric\s+(?:timing|instruction[- ]cost)\s+threshold\b"),
    re.compile(r"(?i)\b(?:must|required|threshold|limit)\b[^\n]{0,40}\b\d+(?:\.\d+)?\s*(?:s|ms|seconds|%)\b(?![^\n]{0,30}\bnot a finding)"),
)
CI_PATTERNS = (
    re.compile(
        r"(?i)\bCI\s+(?:enforces?|asserts?|requires?|gates?|fails?\s+on|passes?\s+on)"
        r"\b[^\n]{0,80}\b(?:timing|wall[- ]clock|instruction|threshold|second|%)\b"
    ),
)


def fail(message):
    print(f"INSTRUCTION COST POLICY FAIL: {message}")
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


def check_record(root):
    text = read(root, "current/INSTRUCTION_COST.md")
    for section in RECORD_SECTIONS:
        count = text.count(section + "\n")
        if count != 1:
            fail(f"INSTRUCTION_COST.md section {section} count is {count} expected 1")
    require_tokens("INSTRUCTION_COST.md", text, RECORD_TOKENS)
    for pattern in THRESHOLD_PATTERNS:
        match = pattern.search(text)
        if match:
            fail(
                "INSTRUCTION_COST.md carries a numeric timing threshold: "
                + match.group(0)
            )
    for pattern in CI_PATTERNS:
        match = pattern.search(text)
        if match:
            fail(
                "INSTRUCTION_COST.md claims CI enforces a timing rule: "
                + match.group(0)
            )
    return len(RECORD_TOKENS)


def check_script(root):
    path = root / "current" / "test" / "perf_instructions.py"
    rel = "current/test/perf_instructions.py"
    text = read(root, rel)
    try:
        ast.parse(text, filename=rel)
    except SyntaxError as exc:
        fail(f"{rel} syntax error: {exc}")
    require_tokens(rel, text, SCRIPT_TOKENS)
    if INTERLEAVE_BLOCK not in text:
        fail(f"{rel} missing interleaved old,new,control_a,control_b block")
    if "wall_s" in text and re.search(r"count\s*=\s*[^\n]*wall", text):
        fail(f"{rel} uses wall time as instruction count")
    if "def parse_perf_output(text):" not in text:
        fail(f"{rel} missing parse_perf_output")
    return len(SCRIPT_TOKENS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    k22 = root / "tiers" / "talma_k22"
    k23 = root / "tiers" / "talma_k23"
    if k22.is_dir() and k23.is_dir():
        for rel in ["src/compiler.talma", "frozen.clif"] + [
            f"lib/cmp/{p.name}" for p in sorted((k22 / "lib" / "cmp").glob("*.talma"))
        ]:
            old = k23 / rel
            k22f = k22 / rel
            try:
                if old.read_bytes() != k22f.read_bytes():
                    fail(f"k23 source/seed identity differs from tiers/talma_k22/{rel}")
            except OSError as exc:
                fail(f"cannot compare k23 source/seed identity for {rel}: {exc}")
        k24 = root / "tiers" / "talma_k24"
        k24_changed = set()
        for rel in ["src/compiler.talma"] + [
            f"lib/cmp/{p.name}" for p in sorted((k23 / "lib" / "cmp").glob("*.talma"))
        ]:
            cur = k24 / rel
            old = k23 / rel
            try:
                if cur.read_bytes() != old.read_bytes():
                    k24_changed.add(rel)
            except OSError as exc:
                fail(f"cannot compare k24 source/seed identity for {rel}: {exc}")
        if k24_changed != {"lib/cmp/types.talma", "src/compiler.talma"}:
            fail(f"k24 source allowlist changed files: {sorted(k24_changed)}")
        k25 = root / "tiers" / "talma_k25"
        k25_changed = set()
        for rel in ["src/compiler.talma"] + [
            f"lib/cmp/{p.name}" for p in sorted((k24 / "lib" / "cmp").glob("*.talma"))
        ]:
            cur = k25 / rel
            old = k24 / rel
            try:
                if cur.read_bytes() != old.read_bytes():
                    k25_changed.add(rel)
            except OSError as exc:
                fail(f"cannot compare k25 source/seed identity for {rel}: {exc}")
        if k25_changed != {"lib/cmp/borrow.talma", "lib/cmp/rc.talma"}:
            fail(f"k25 source allowlist changed files: {sorted(k25_changed)}")
        k26 = root / "tiers" / "talma_k26"
        k26_changed = set()
        for rel in ["src/compiler.talma"] + [
            f"lib/cmp/{p.name}" for p in sorted((k25 / "lib" / "cmp").glob("*.talma"))
        ]:
            cur = k26 / rel
            old = k25 / rel
            try:
                if cur.read_bytes() != old.read_bytes():
                    k26_changed.add(rel)
            except OSError as exc:
                fail(f"cannot compare k26 source/seed identity for {rel}: {exc}")
        if k26_changed != {"lib/cmp/borrow.talma"}:
            fail(f"k26 source allowlist changed files: {sorted(k26_changed)}")
        k27 = root / "tiers" / "talma_k27"
        k27_changed = set()
        for rel in ["src/compiler.talma"] + [
            f"lib/cmp/{p.name}" for p in sorted((k26 / "lib" / "cmp").glob("*.talma"))
        ]:
            cur = k27 / rel
            old = k26 / rel
            try:
                if cur.read_bytes() != old.read_bytes():
                    k27_changed.add(rel)
            except OSError as exc:
                fail(f"cannot compare k27 source/seed identity for {rel}: {exc}")
        if k27_changed != {"lib/cmp/loader.talma"}:
            fail(f"k27 source allowlist changed files: {sorted(k27_changed)}")
        if (k27 / "frozen.clif").read_bytes() == (k26 / "frozen.clif").read_bytes():
            fail("k27 frozen seed unchanged from k26 seed")
        if (root / "current" / "frozen.clif").read_bytes() == (k26 / "frozen.clif").read_bytes():
            fail("current/frozen.clif unchanged from k26 seed")

    record_tokens = check_record(root)
    script_tokens = check_script(root)
    print(
        "INSTRUCTION COST POLICY OK: "
        f"record_sections={len(RECORD_SECTIONS)} record_tokens={record_tokens} "
        f"script_tokens={script_tokens} no_threshold=ok no_ci_timing=ok source_changed=loader"
    )


if __name__ == "__main__":
    main()
