#!/usr/bin/env python3
"""Static policy checker for the talma_k5 tool-shaped workload corpus.

Checks the workload runner, README protocol, RESULTS record shape and tokens,
all five Talma/C/Rust source sets, unchanged benchmarks/strings and
benchmarks/compiler baselines, the current seed facts, and the absence of a
numeric timing threshold or wall-clock pass/fail rule.
"""

import argparse
import hashlib
import pathlib
import re
import subprocess
import sys

WORKLOADS = ("literal_search", "dir_walk", "json_filter", "expr_interp", "sort_map")
SIZES = {
    "literal_search": ("16000000", "64000000", "256000000"),
    "dir_walk": ("1024", "4096", "16384"),
    "json_filter": ("100000", "400000", "1600000"),
    "expr_interp": ("500000", "2000000", "8000000"),
    "sort_map": ("200000", "800000", "3200000"),
}
LARGEST = {name: sizes[-1] for name, sizes in SIZES.items()}

RUN_REQUIRED_TOKENS = (
    "--check", "--seed", "--out", "--workloads-root", "--workload",
    "time.perf_counter", "RLIMIT_AS", "RLIMIT_CPU", "ru_maxrss", "os.fork",
    "os.wait4", "cmp", "-O0", "-O2", 'rustc", "-O"', "5%", "N=9",
    "min", "median", "variance", "32000000000", "4000000000",
    "32 GB", "4 GB", "60 s", "TIME_CAP = 60", "quiet",
)

README_REQUIRED_TOKENS = (
    "# Tool-shaped pre-tool benchmark workloads",
    "benchmarks/workloads/RESULTS.md",
    "benchmarks/workloads/run.sh",
    "--seed", "--out", "--check", "--workloads-root", "--workload",
    "literal_search", "dir_walk", "json_filter", "expr_interp", "sort_map",
    "16000000", "64000000", "256000000", "1024", "4096", "16384",
    "100000", "400000", "1600000", "500000", "2000000", "8000000",
    "200000", "800000", "3200000",
    "wc_bytes", "wc_str.talma", "build_fmt", "format_ops", "str_ops",
    "json_escape_ops", "utf8_ops",
    "list churn", "fib", "scalar loop", "build+fold", "large live set",
    "tiers/talma_tier17", "tiers/talma_tier21", "tiers/talma_tier22",
    "tiers/talma_tier23", "archive/arcs/talma_probe_churn/",
    "gcc", "rustc", "python3", "-O0", "-O2", "Rust", "`-O`",
    "output-equality", "cmp", "RLIMIT_AS", "RLIMIT_CPU", "ru_maxrss",
    "os.fork", "os.wait4", "5% CPU", "N=9", "warm-up", "minimum", "median",
    "population variance", "empty-process", "quiet", "32 GB", "4 GB", "60 s",
    "Instrument limits", "filesystem and page-cache", "one-cell `Stat`",
    "F008", "F029", "perf", "Valgrind", "time.perf_counter",
    "named-tool-need rule", "bdu", "bfd", "bjq", "bgrep",
    "no phase-2", "No timing threshold", "No performance claim",
    "F004", "F008", "F011", "F029", "F035", "F072", "F074",
    "F037", "F051", "K4b", "K4c", "current/FREEZE_READINESS.md",
    "talma_k5",
)

RESULTS_SECTIONS = (
    "## At a glance", "## Conditions", "## Results per workload",
    "## Scaling", "## Peak RSS", "## Output equality",
    "## Coverage and no-trigger decisions", "## Instrument limits",
    "## Non-claims",
)

RESULTS_REQUIRED_TOKENS = (
    "Single-host, single-session", "N=9", "warm-up", "population variance",
    "statistics.pvariance", "Ratios use medians",
    "current/frozen.clif", "1275431",
    "b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60",
    "gcc", "rustc", "python", "time.perf_counter", "RLIMIT_AS",
    "RLIMIT_CPU", "ru_maxrss", "os.fork", "os.wait4", "quiet check",
    "instrument floor", "32 GB vmem", "4 GB vmem", "60 s per process",
    "output equality", "byte-equal (`cmp` exit 0)", "cmp", "-O0", "-O2",
    "Rust flags", "Instrument limits", "Timing includes process start",
    "generation, parsing, scanning, or transformation phases",
    "Peak RSS includes loader/runtime",
    "Directory walk is filesystem and page-cache sensitive",
    "one-cell `Stat`", "perf", "Valgrind",
    "No timing threshold or pass/fail timing rule",
    "No performance claim is made beyond the recorded measurements",
    "No phase-2 tool", "named-tool-need rule",
    "Coverage and no-trigger decisions",
    "benchmarks/strings/wc_bytes/", "wc_str.talma",
    "benchmarks/strings/build_fmt/", "benchmarks/strings/format_ops/",
    "str_ops/", "json_escape_ops/", "utf8_ops/",
    "list churn", "fib", "scalar loop", "build+fold", "large live set",
    "tiers/talma_tier17", "tiers/talma_tier21", "tiers/talma_tier22",
    "tiers/talma_tier23", "archive/arcs/talma_probe_churn/",
    "F004", "F008", "F011", "F029", "F035", "F072", "F074",
    "F037", "F051", "talma_k5", "bdu", "bfd", "bjq", "bgrep",
    "benchmarks/workloads/README.md", "benchmarks/workloads/run.sh",
    "benchmarks/workloads/RESULTS.md", "K4b", "K4c",
    "current/FREEZE_READINESS.md",
    "benchmarks/workloads/literal_search/literal_search.talma",
    "benchmarks/workloads/literal_search/literal_search.c",
    "benchmarks/workloads/literal_search/literal_search.rs",
    "benchmarks/workloads/dir_walk/dir_walk.talma",
    "benchmarks/workloads/dir_walk/dir_walk.c",
    "benchmarks/workloads/dir_walk/dir_walk.rs",
    "benchmarks/workloads/json_filter/json_filter.talma",
    "benchmarks/workloads/json_filter/json_filter.c",
    "benchmarks/workloads/json_filter/json_filter.rs",
    "benchmarks/workloads/expr_interp/expr_interp.talma",
    "benchmarks/workloads/expr_interp/expr_interp.c",
    "benchmarks/workloads/expr_interp/expr_interp.rs",
    "benchmarks/workloads/sort_map/sort_map.talma",
    "benchmarks/workloads/sort_map/sort_map.c",
    "benchmarks/workloads/sort_map/sort_map.rs",
)

BASELINE_TREES = {
    "benchmarks/strings": (
        34,
        "8cfe878e04b19a9ec5ba9d60b6624b5d7d44096f9c4b1bad0302cfbf1611ceb4",
    ),
    "benchmarks/compiler": (
        3,
        "9098946b222d5f97f2d411c81571115d4b9d0200bfb550862b0865340cb5e934",
    ),
}

SEED_SIZE = 1275431
SEED_SHA = "b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60"

THRESHOLD_PATTERNS = (
    re.compile(
        r"(?i)\b(?:must|required|threshold|limit)\b[^\n]{0,40}\b\d+(?:\.\d+)?\s*(?:s|ms|seconds|%)\b"
    ),
    re.compile(r"(?i)\b(?:pass|fail)\s+(?:if|when)\b"),
    re.compile(r"(?i)\b(?:timing|wall-clock|wall clock)\s+(?:threshold|pass/fail)\s*(?:is|:)\s*\d"),
)


def fail(message):
    print(f"WORKLOAD BENCHMARK POLICY FAIL: {message}")
    sys.exit(1)


def read(root, rel):
    path = root / rel
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {rel}: {exc}")


def require_tokens(label, text, tokens):
    normalized = re.sub(r"\s+", " ", text)
    for token in tokens:
        wanted = re.sub(r"\s+", " ", token)
        if wanted not in normalized:
            fail(f"{label} missing required token: {token}")


def check_thresholds(label, text):
    for pattern in THRESHOLD_PATTERNS:
        if pattern.search(text):
            fail(f"{label} carries a numeric timing threshold or wall-clock pass/fail rule")


def tree_digest(root, rel):
    base = root / rel
    if not base.is_dir():
        fail(f"missing baseline directory: {rel}")
    rows = []
    for p in sorted(base.rglob("*")):
        if p.is_file():
            rows.append(f"{p.relative_to(root).as_posix()} {hashlib.sha256(p.read_bytes()).hexdigest()}\n")
    digest = hashlib.sha256("".join(rows).encode("utf-8")).hexdigest()
    return len(rows), digest


def check_results(root, results):
    lines = results.splitlines()
    first_nonempty = next((line for line in lines if line.strip()), "")
    if not first_nonempty.startswith("# "):
        fail("RESULTS.md missing title heading")
    headings = [line for line in lines if line.startswith("## ")]
    if not headings:
        fail("RESULTS.md has no level-2 heading")
    if headings[0] != "## At a glance":
        fail(f"RESULTS.md first section is {headings[0]!r}, expected ## At a glance")
    for section in RESULTS_SECTIONS:
        count = results.count(section + "\n")
        if count != 1:
            fail(f"RESULTS section {section} count is {count} expected 1")
    require_tokens("benchmarks/workloads/RESULTS.md", results, RESULTS_REQUIRED_TOKENS)
    for name in WORKLOADS:
        if f"### {name}\n" not in results:
            fail(f"RESULTS missing workload subsection: {name}")
        largest = LARGEST[name]
        if f"| {name} | {largest}" not in results:
            fail(f"RESULTS At a glance missing row for {name} at {largest}")
        start = results.index(f"### {name}\n")
        rest = results[start + len(f"### {name}\n"):]
        end = rest.find("\n### ")
        end2 = rest.find("\n## ")
        ends = [x for x in (end, end2) if x >= 0]
        section = rest[:min(ends)] if ends else rest
        for size in SIZES[name]:
            if f"| {size} |" not in section:
                fail(f"RESULTS workload {name} missing size row {size}")
    check_thresholds("benchmarks/workloads/RESULTS.md", results)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()

    runner = root / "benchmarks" / "workloads" / "run.sh"
    if not runner.is_file():
        fail("missing benchmarks/workloads/run.sh")
    if not (runner.stat().st_mode & 0o111):
        fail("benchmarks/workloads/run.sh is not executable")
    syntax = subprocess.run(
        ["bash", "-n", str(runner)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False,
    )
    if syntax.returncode != 0:
        fail(f"benchmarks/workloads/run.sh bash -n failed: {syntax.stderr.strip()}")
    run_text = read(root, "benchmarks/workloads/run.sh")
    require_tokens("benchmarks/workloads/run.sh", run_text, RUN_REQUIRED_TOKENS)
    check_thresholds("benchmarks/workloads/run.sh", run_text)

    readme = read(root, "benchmarks/workloads/README.md")
    require_tokens("benchmarks/workloads/README.md", readme, README_REQUIRED_TOKENS)
    check_thresholds("benchmarks/workloads/README.md", readme)

    results = read(root, "benchmarks/workloads/RESULTS.md")
    check_results(root, results)

    for name in WORKLOADS:
        for ext in (".talma", ".c", ".rs"):
            rel = f"benchmarks/workloads/{name}/{name}{ext}"
            path = root / rel
            if not path.is_file():
                fail(f"missing workload peer source: {rel}")
            if path.stat().st_size == 0:
                fail(f"empty workload peer source: {rel}")

    for rel, (expected_count, expected_digest) in BASELINE_TREES.items():
        count, digest = tree_digest(root, rel)
        if count != expected_count or digest != expected_digest:
            fail(
                f"{rel} baseline tree changed: files={count} expected {expected_count} "
                f"digest={digest} expected {expected_digest}"
            )

    seed = root / "tiers" / "talma_k4" / "frozen.clif"
    try:
        seed_bytes = seed.read_bytes()
    except OSError as exc:
        fail(f"cannot read retained tiers/talma_k4/frozen.clif: {exc}")
    seed_sha = hashlib.sha256(seed_bytes).hexdigest()
    if len(seed_bytes) != SEED_SIZE or seed_sha != SEED_SHA:
        fail(
            f"retained k4 baseline seed facts changed: size={len(seed_bytes)} sha256={seed_sha}"
        )
    for token in ("current/frozen.clif", str(SEED_SIZE), SEED_SHA):
        if token not in results:
            fail(f"RESULTS missing baseline seed fact: {token}")

    print(
        "WORKLOAD BENCHMARK POLICY OK: "
        f"run=executable bash_n=ok run_tokens={len(RUN_REQUIRED_TOKENS)} "
        f"readme_tokens={len(README_REQUIRED_TOKENS)} "
        f"results_sections={len(RESULTS_SECTIONS)} "
        f"results_tokens={len(RESULTS_REQUIRED_TOKENS)} "
        f"workloads={len(WORKLOADS)} sizes=3 "
        f"baseline_trees=strings:{BASELINE_TREES['benchmarks/strings'][0]}"
        f",compiler:{BASELINE_TREES['benchmarks/compiler'][0]} "
        f"seed={SEED_SIZE}/{SEED_SHA[:12]}"
    )


if __name__ == "__main__":
    main()
