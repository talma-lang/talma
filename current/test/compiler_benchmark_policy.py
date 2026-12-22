#!/usr/bin/env python3
"""Static compiler benchmark record policy checker for the talma_k1 tier.

Checks the benchmark runner presence, executable bit, and bash syntax; the
benchmark README protocol tokens; and the committed RESULTS sections, fields,
fixture rows, seed/source facts, output equality, parent-versus-child delta,
and instrument limits. It asserts no numeric timing threshold and no
wall-clock pass/fail rule.
"""

import argparse
import hashlib
import pathlib
import re
import subprocess
import sys

RUN_REQUIRED_TOKENS = (
    "--seed",
    "--src",
    "--lib",
    "--out",
    "--parent-seed",
    "--check",
    "time.perf_counter",
    "RLIMIT_AS",
    "RLIMIT_CPU",
    "LD_PRELOAD",
    "ru_maxrss",
    "cmp",
    "250",
    "500",
    "1000",
)

README_REQUIRED_TOKENS = (
    "# Compiler-performance baseline",
    "benchmarks/compiler/run.sh",
    "benchmarks/compiler/RESULTS.md",
    "current/frozen.clif",
    "current/src/compiler.talma",
    "current/lib",
    "--seed",
    "--src",
    "--lib",
    "--out",
    "--parent-seed",
    "--check",
    "5% CPU",
    "ulimit -v 4000000",
    "RLIMIT_AS",
    "60 s",
    "talma_assembler",
    "cc",
    "python3 time.perf_counter",
    "N=9",
    "warm-up",
    "min",
    "median",
    "max",
    "population variance",
    "ru_maxrss",
    "os.fork",
    "os.wait4",
    "LD_PRELOAD",
    "malloc",
    "free",
    "live",
    "requested bytes",
    "cmp",
    "250",
    "500",
    "1000",
    "K=10",
    "K=20",
    "K=40",
    "per=25",
    "25 definitions",
    "byte-identical",
    "same host and session",
    "above 10%",
    "Pre-stated regression margin",
    "No timing threshold is a pass/fail rule",
    "no CI job asserts a wall-clock value",
    "performs no timing",
    "no compiler source",
    "no loader pass",
    "no performance claim",
    "not a phase-2 tool benchmark",
    "copy identity 20/20",
    "seed delta 0",
    "process start",
    "cannot separate read, load, parse",
    "no phase attribution",
    "cannot attribute allocation sites",
    "overreads",
    "reference-count imbalance",
    "determinism and self-reproduction only",
    "not runtime correctness",
    "Three sizes per shape",
    "not an isolated loader bound",
)

RESULTS_SECTIONS = (
    "## Summary",
    "## Conditions",
    "## Self-compile",
    "## Scaling: single-file",
    "## Scaling: modules",
    "## Output equality",
    "## Parent-versus-child delta",
    "## Instrument limits",
)

RESULTS_REQUIRED_TOKENS = (
    "| host |",
    "| kernel |",
    "| cpu |",
    "| cores |",
    "| distro |",
    "| python |",
    "| compiler toolchain |",
    "| assembler |",
    "| seed path |",
    "| seed size |",
    "| seed sha256 |",
    "| source path |",
    "| source sha256 |",
    "| caps |",
    "| best-of | N=9 |",
    "| warm-up | 1 |",
    "| timing instrument |",
    "| quiet check |",
    "| empty-process floor |",
    "| peak RSS instrument |",
    "| allocation instrument |",
    "4 GB vmem",
    "60 s per process",
    "time.perf_counter",
    "min (s)",
    "median (s)",
    "max (s)",
    "variance (s^2)",
    "population variance",
    "clif bytes",
    "clif sha256",
    "seed equality",
    "equal (`cmp` exit 0)",
    "Peak RSS",
    "ru_maxrss",
    "malloc count",
    "free count",
    "live count",
    "requested bytes",
    "malloc=",
    "total definitions",
    "step median ratio",
    "Step median ratios:",
    "byte-for-byte",
    "byte-identical",
    "do not verify runtime correctness",
    "Parent-versus-child delta",
    "--parent-seed",
    "same host and session",
    "10%",
    "0 (derived)",
    "Instrument limits",
    "Timing includes process start",
    "cannot separate read, load, parse, typecheck, or emit",
    "user from system time",
    "Peak RSS includes the loader and runtime and has no phase attribution",
    "interposer sees libc",
    "cannot attribute allocation sites, see overreads, or detect reference-count imbalance",
    "determinism and self-reproduction only, not runtime correctness",
    "Three sizes per shape support an observation of scaling, not an isolated loader bound",
    "no timing pass/fail threshold",
)

FIXTURE_ROWS = (
    "| single M=250 | 250 |",
    "| single M=500 | 500 |",
    "| single M=1000 | 1000 |",
    "| modules K=10 per=25 | 10 | 25 | 250 |",
    "| modules K=20 per=25 | 20 | 25 | 500 |",
    "| modules K=40 per=25 | 40 | 25 | 1000 |",
)

THRESHOLD_PATTERNS = (
    re.compile(
        r"(?i)\b(?:must|required|threshold|limit)\b[^\n]{0,40}\b\d+(?:\.\d+)?\s*(?:s|ms|seconds|%)\b"
    ),
    re.compile(r"(?i)\b(?:pass|fail)\s+(?:if|when)\b"),
    re.compile(r"(?i)\b(?:timing|wall-clock)\s+(?:threshold|pass/fail)\s*(?:is|:)\s*\d"),
)


def fail(message):
    print(f"COMPILER BENCHMARK POLICY FAIL: {message}")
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()

    runner = root / "benchmarks" / "compiler" / "run.sh"
    if not runner.is_file():
        fail("missing benchmarks/compiler/run.sh")
    if not (runner.stat().st_mode & 0o111):
        fail("benchmarks/compiler/run.sh is not executable")
    syntax = subprocess.run(
        ["bash", "-n", str(runner)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if syntax.returncode != 0:
        fail(f"benchmarks/compiler/run.sh bash -n failed: {syntax.stderr.strip()}")
    run_text = read(root, "benchmarks/compiler/run.sh")
    require_tokens("benchmarks/compiler/run.sh", run_text, RUN_REQUIRED_TOKENS)

    readme = read(root, "benchmarks/compiler/README.md")
    require_tokens("benchmarks/compiler/README.md", readme, README_REQUIRED_TOKENS)

    results = read(root, "benchmarks/compiler/RESULTS.md")
    for section in RESULTS_SECTIONS:
        count = results.count(section + "\n")
        if count != 1:
            fail(f"RESULTS section {section} count is {count} expected 1")
    require_tokens("benchmarks/compiler/RESULTS.md", results, RESULTS_REQUIRED_TOKENS)

    seed = root / "current" / "frozen.clif"
    try:
        seed_bytes = seed.read_bytes()
    except OSError as exc:
        fail(f"cannot read current/frozen.clif: {exc}")
    seed_sha = hashlib.sha256(seed_bytes).hexdigest()
    for token in ("current/frozen.clif", str(len(seed_bytes)), seed_sha):
        if token not in results:
            fail(f"RESULTS seed fact mismatch: missing {token}")

    src = root / "current" / "src" / "compiler.talma"
    try:
        src_sha = hashlib.sha256(src.read_bytes()).hexdigest()
    except OSError as exc:
        fail(f"cannot read current/src/compiler.talma: {exc}")
    for token in ("current/src/compiler.talma", src_sha):
        if token not in results:
            fail(f"RESULTS source fact mismatch: missing {token}")

    for row in FIXTURE_ROWS:
        if row not in results:
            fail(f"RESULTS missing fixture row: {row}")
    if "| self-compile |" not in results:
        fail("RESULTS missing self-compile table row")

    for pattern in THRESHOLD_PATTERNS:
        if pattern.search(results):
            fail("RESULTS carries a numeric timing threshold or wall-clock pass/fail rule")

    print(
        "COMPILER BENCHMARK POLICY OK: "
        f"run=executable bash_n=ok run_tokens={len(RUN_REQUIRED_TOKENS)} "
        f"readme_tokens={len(README_REQUIRED_TOKENS)} "
        f"results_sections={len(RESULTS_SECTIONS)} "
        f"results_tokens={len(RESULTS_REQUIRED_TOKENS)} fixture_rows={len(FIXTURE_ROWS)}"
    )


if __name__ == "__main__":
    main()
