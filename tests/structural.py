#!/usr/bin/env python3
"""Schema and layout checks with positive and fire-on-fault arms."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SCRATCH = Path(os.environ.get("TALMA_GATE_SCRATCH", tempfile.mkdtemp(prefix="talma-structural-")))
SCRATCH.mkdir(parents=True, exist_ok=True)
SHA = re.compile(r"^[0-9a-f]{64}$")
COMMIT = re.compile(r"^(?:HEAD|[0-9a-f]{40})$")


class StructuralError(RuntimeError):
    pass


def current_files(root: Path = ROOT) -> set[str]:
    current = root / "current"
    return {str(path.relative_to(root)) for path in current.rglob("*") if path.is_file()}


def expected_current_files() -> set[str]:
    files = {"current/frozen.clif", "current/src/compiler.talma"}
    files.update(str(path.relative_to(ROOT)) for path in (ROOT / "current" / "lib" / "cmp").glob("*.talma"))
    return files


def check_layout(root: Path = ROOT, files: set[str] | None = None) -> None:
    actual = current_files(root) if files is None else files
    if actual != expected_current_files():
        missing = sorted(expected_current_files() - actual)
        extra = sorted(actual - expected_current_files())
        raise StructuralError(f"current layout differs; missing={missing} extra={extra}")
    for name in ("tiers", "archive"):
        if (root / name).exists():
            raise StructuralError(f"historical directory remains: {name}")
    if (root / "current" / "test").exists():
        raise StructuralError("old current test directory remains")
    if not (root / "tests").is_dir() or not (root / "TIERS.md").is_file():
        raise StructuralError("tests or root ledger is missing")
    tracked = subprocess_git_files(root)
    for path in tracked:
        parts = Path(path).parts
        if any(part.startswith("talma_") for part in parts[:-1]):
            raise StructuralError(f"historical directory in tracked path: {path}")


def subprocess_git_files(root: Path) -> list[str]:
    proc = subprocess.run(["git", "ls-files"], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if proc.returncode != 0:
        raise StructuralError("git ls-files failed")
    return proc.stdout.decode().splitlines()


def ledger_rows(text: str) -> list[list[str]]:
    """Parse every ledger row, rejecting malformed rows rather than dropping them."""
    rows = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not cells or cells[0] == "tier":
            continue
        if not cells[0]:
            raise StructuralError("ledger row has an empty tier")
        if set(cells[0]) <= set("-: "):
            continue
        if len(cells) != 8:
            raise StructuralError(f"ledger row must have eight fields: {line}")
        rows.append(cells)
    if not rows:
        raise StructuralError("ledger has no rows")
    return rows


def check_ledger_text(text: str, root: Path = ROOT) -> list[str]:
    rows = ledger_rows(text)
    for row in rows:
        if not COMMIT.fullmatch(row[1]) or not re.fullmatch(r"[0-9a-f]{40}", row[2]):
            raise StructuralError("ledger commit or parent is malformed")
        if not row[3].isdigit() or not SHA.fullmatch(row[4]):
            raise StructuralError("ledger seed size or hash is malformed")
        if any(not field for field in row):
            raise StructuralError("ledger row has an empty required field")
    # The outcome field describes the tier; commit state selects the row.
    open_rows = [row for row in rows if row[1] == "HEAD"]
    if open_rows:
        if len(open_rows) != 1:
            raise StructuralError("ledger must have exactly one open HEAD row")
        row = open_rows[0]
    else:
        full_rows = [row for row in rows if re.fullmatch(r"[0-9a-f]{40}", row[1])]
        if not full_rows:
            raise StructuralError("ledger has no full-commit row")
        row = full_rows[-1]
    seed = (root / "current" / "frozen.clif").read_bytes()
    if int(row[3]) != len(seed) or row[4] != hashlib.sha256(seed).hexdigest():
        raise StructuralError("ledger seed does not match current/frozen.clif")
    return row


def check_ledger(root: Path = ROOT) -> list[str]:
    return check_ledger_text((root / "TIERS.md").read_text(encoding="utf-8"), root)


def check_benchmark_text(text: str) -> None:
    lines = text.splitlines()
    for heading in ("# Talma benchmarks", "## Compiler", "## Workloads"):
        if heading not in lines:
            raise StructuralError(f"benchmark record missing heading: {heading}")
    rows = [line for line in lines if line.startswith("|")]
    if not any("seed" in row and "sha256" in row for row in rows):
        raise StructuralError("benchmark seed row is missing")
    if not any(
        ("self-compile median" in row.lower())
        or ("benchmark" in row.lower() and ("identity" in row.lower() or "measured" in row.lower()))
        for row in rows
    ):
        raise StructuralError("benchmark result row is missing")
    expected_outcomes = {
        "T-W1": "met",
        "T-W2": "met",
        "T-W3": "not met",
        "T-W4": "met",
        "T-W5": "met",
    }
    for target, outcome in expected_outcomes.items():
        if not any(re.match(rf"^\|\s*{target}\s*\|\s*{outcome}\s*\|", row) for row in rows):
            raise StructuralError(f"benchmark workload outcome missing or changed: {target}={outcome}")
    for row in rows:
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        if cells and cells[0] == "timing_threshold":
            raise StructuralError("benchmark record contains a timing threshold field")


def check_benchmark(root: Path = ROOT) -> None:
    check_benchmark_text((root / "BENCHMARKS.md").read_text(encoding="utf-8"))


def check_ci_text(text: str) -> None:
    required = (
        "name: check",
        "name: platform-arm64",
        "runs-on: ubuntu-latest",
        "runs-on: ubuntu-24.04-arm",
        "timeout-minutes: 20",
        "timeout-minutes: 15",
        "fetch-depth: 0",
        "bash assembler/check-step.sh",
        "bash tests/check.sh",
        "bash platform/check-platform.sh",
    )
    for item in required:
        if item not in text:
            raise StructuralError(f"CI schema missing: {item}")


def check_ci(root: Path = ROOT) -> None:
    check_ci_text((root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))


def check_license_text(license_text: str, readme: str) -> None:
    license_ok = "AGPL-3.0-only" in license_text or "GNU AFFERO GENERAL PUBLIC LICENSE" in license_text
    if not license_ok or "AGPL-3.0-only" not in readme:
        raise StructuralError("license statement is missing")


def check_license(root: Path = ROOT) -> None:
    check_license_text(
        (root / "LICENSE").read_text(encoding="utf-8"),
        (root / "README.md").read_text(encoding="utf-8"),
    )


def check_documents(root: Path = ROOT) -> None:
    required = (
        "README.md",
        "docs/ARCHITECTURE.md",
        "docs/PERFORMANCE_DISCIPLINE.md",
        "docs/TOOL_LANGUAGE_PLAN.md",
        "docs/FINDINGS.md",
        "docs/PROVENANCE.md",
        "docs/INDEX.md",
        "TIERS.md",
        "BENCHMARKS.md",
        "benchmarks/compiler/README.md",
        "benchmarks/workloads/README.md",
    )
    for name in required:
        path = root / name
        if not path.is_file() or path.stat().st_size == 0:
            raise StructuralError(f"required document is missing: {name}")


def expect_fault(label: str, function, *args) -> int:
    try:
        function(*args)
    except (StructuralError, OSError, ValueError):
        return 1
    raise StructuralError(f"fault arm accepted: {label}")


def main() -> int:
    check_layout()
    row = check_ledger()
    check_benchmark()
    check_ci()
    check_license()
    check_documents()

    # Outcome is a tier outcome. Selection uses commit state only.
    ledger_text = (ROOT / "TIERS.md").read_text(encoding="utf-8")
    prior = row.copy()
    prior[0] = "prior"
    prior[1] = "1" * 40
    prior[2] = "2" * 40
    prior[3] = "1"
    prior[4] = "0" * 64
    prior[5] = "historical source record"
    prior[6] = "historical benchmark record"
    prior[7] = "prior"
    current_line = "| " + " | ".join(row) + " |"
    prior_line = "| " + " | ".join(prior) + " |"

    future = row.copy()
    future[0] = "next"
    future[2] = "3" * 40
    future[5] = "future source record"
    future[6] = "future benchmark record"
    future[7] = "next"
    future_line = "| " + " | ".join(future) + " |"
    future_open = ledger_text.replace(current_line, prior_line + "\n" + future_line, 1)
    if future_open == ledger_text:
        raise StructuralError("could not construct the future-open ledger positive arm")
    selected = check_ledger_text(future_open)
    if selected != future or len(ledger_rows(future_open)) != 2:
        raise StructuralError("ledger future-open positive arm did not select the HEAD row")

    merged = future.copy()
    merged[1] = "4" * 40
    merged[2] = "5" * 40
    merged_line = "| " + " | ".join(merged) + " |"
    post_merge = ledger_text.replace(current_line, prior_line + "\n" + merged_line, 1)
    if post_merge == ledger_text:
        raise StructuralError("could not construct the post-merge ledger positive arm")
    selected = check_ledger_text(post_merge)
    if selected != merged or len(ledger_rows(post_merge)) != 2:
        raise StructuralError("ledger post-merge positive arm did not select the latest full-commit row")
    print(f"ledger selection: future open row {future[0]} commit=HEAD outcome={future[7]} selected")
    print(f"ledger selection: no-HEAD latest full-commit row {merged[0]} commit={merged[1]} selected")

    faults = 0
    faults += expect_fault("current file set", check_layout, ROOT, expected_current_files() | {"current/test/injected.talma"})
    bad_parent = row.copy()
    bad_parent[2] = "HEAD"
    bad_parent_line = "| " + " | ".join(bad_parent) + " |"
    bad_ledger = SCRATCH / "TIERS.bad-parent.md"
    bad_ledger.write_text(ledger_text.replace(current_line, bad_parent_line, 1), encoding="utf-8")
    faults += expect_fault("ledger parent", check_ledger_text, bad_ledger.read_text(encoding="utf-8"))
    bad_schema = SCRATCH / "TIERS.bad-schema.md"
    bad_schema.write_text(ledger_text.replace(current_line, "| reset | HEAD | malformed |", 1), encoding="utf-8")
    faults += expect_fault("ledger schema", check_ledger_text, bad_schema.read_text(encoding="utf-8"))
    duplicate_open = SCRATCH / "TIERS.duplicate-open.md"
    duplicate_open.write_text(ledger_text + "\n" + current_line + "\n", encoding="utf-8")
    faults += expect_fault("ledger open selection", check_ledger_text, duplicate_open.read_text(encoding="utf-8"))
    bad_prior = prior.copy()
    bad_prior[1] = "malformed"
    bad_prior_line = "| " + " | ".join(bad_prior) + " |"
    malformed_prior = ledger_text.replace(current_line, bad_prior_line + "\n" + current_line, 1)
    bad_prior_path = SCRATCH / "TIERS.bad-prior.md"
    bad_prior_path.write_text(malformed_prior, encoding="utf-8")
    faults += expect_fault("ledger malformed prior row", check_ledger_text, bad_prior_path.read_text(encoding="utf-8"))
    empty_prior = prior.copy()
    empty_prior[0] = ""
    empty_prior_line = "| " + " | ".join(empty_prior) + " |"
    empty_prior_text = ledger_text.replace(current_line, empty_prior_line + "\n" + current_line, 1)
    empty_prior_path = SCRATCH / "TIERS.empty-prior-tier.md"
    empty_prior_path.write_text(empty_prior_text, encoding="utf-8")
    faults += expect_fault("ledger empty prior tier", check_ledger_text, empty_prior_path.read_text(encoding="utf-8"))
    bad_benchmark = SCRATCH / "benchmark.bad.md"
    bad_benchmark.write_text((ROOT / "BENCHMARKS.md").read_text(encoding="utf-8") + "\n| timing_threshold | 1 |\n", encoding="utf-8")
    faults += expect_fault("benchmark threshold", check_benchmark_text, bad_benchmark.read_text(encoding="utf-8"))
    bad_ci = SCRATCH / "ci.bad.yml"
    bad_ci.write_text((ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8").replace("timeout-minutes: 20", "timeout-minutes: 21", 1), encoding="utf-8")
    faults += expect_fault("CI timeout", check_ci_text, bad_ci.read_text(encoding="utf-8"))
    faults += expect_fault(
        "license statement",
        check_license_text,
        (ROOT / "LICENSE").read_text(encoding="utf-8"),
        (ROOT / "README.md").read_text(encoding="utf-8").replace("AGPL-3.0-only", "missing", 1),
    )

    count_file = SCRATCH / "fault-counts"
    with count_file.open("a", encoding="utf-8") as handle:
        handle.write(f"structural {faults}\n")
    print(f"structural checks: positive arms and {faults} fault arms ok")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (StructuralError, OSError, ValueError) as exc:
        print(f"structural: FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
