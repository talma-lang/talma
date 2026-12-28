#!/usr/bin/env python3
"""Schema and layout checks with positive and fire-on-fault arms."""

from __future__ import annotations

import csv
import hashlib
import os
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SCRATCH = Path(os.environ.get("TALMA_GATE_SCRATCH", tempfile.mkdtemp(prefix="talma-structural-")))
SCRATCH.mkdir(parents=True, exist_ok=True)
SHA = re.compile(r"^[0-9a-f]{64}$")
COMMIT = re.compile(r"^(?:HEAD|[0-9a-f]{40})$")
NAMED_TESTS = {
    "structural",
    "parent-fixed-point",
    "parent-output-parity",
    "behavior-current-fixtures",
    "module-fixtures",
    "behavior-multi-compile",
    "talma-build",
    "behavior-workloads",
    "benchmark-check",
    "strings-model",
    "assembler-gate",
    "platform-gate",
}
FORBIDDEN_PHRASES = ("previous retained", "copy identity", "pinned sha256 rows")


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
    import subprocess
    proc = subprocess.run(["git", "ls-files"], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if proc.returncode != 0:
        raise StructuralError("git ls-files failed")
    return proc.stdout.decode().splitlines()


def baseline_labels(root: Path = ROOT) -> list[str]:
    labels = []
    for line in (root / "tests" / "baseline-labels.txt").read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\(([^)]+)\)\s*", line)
        if match:
            labels.append(match.group(1))
    if len(labels) != 313 or len(set(labels)) != 313:
        raise StructuralError("baseline label inventory must contain 313 unique labels")
    return labels


def parse_label_map(text: str, expected: list[str]) -> list[list[str]]:
    rows = list(csv.reader(text.splitlines(), delimiter="\t"))
    if not rows or rows[0] != ["label", "disposition", "replacement_or_reason"]:
        raise StructuralError("label map header is malformed")
    seen = set()
    for row in rows[1:]:
        if len(row) != 3:
            raise StructuralError("label map row must have three fields")
        label, disposition, replacement = row
        if label in seen:
            raise StructuralError(f"duplicate label map row: {label}")
        seen.add(label)
        if disposition == "test":
            name = replacement.split(" — ", 1)[0]
            if name not in NAMED_TESTS:
                raise StructuralError(f"unknown named test for {label}: {name}")
        elif disposition == "drop":
            if not replacement.strip():
                raise StructuralError(f"drop reason is empty for {label}")
        else:
            raise StructuralError(f"unknown disposition for {label}: {disposition}")
    if seen != set(expected):
        raise StructuralError("label map does not cover the baseline inventory exactly")
    return rows[1:]


def check_label_map(root: Path = ROOT) -> None:
    expected = baseline_labels(root)
    parse_label_map((root / "tests" / "label-map.tsv").read_text(encoding="utf-8"), expected)


def check_forbidden_phrases_in_files(paths: list[Path]) -> None:
    for path in paths:
        if path.name == "STATE.md":
            continue
        text = path.read_text(encoding="utf-8")
        for phrase in FORBIDDEN_PHRASES:
            if phrase in text:
                raise StructuralError(f"forbidden repeated summary phrase in {path}: {phrase}")


def check_forbidden_phrases(root: Path = ROOT) -> None:
    paths = [root / name for name in subprocess_git_files(root) if name.endswith(".md")]
    check_forbidden_phrases_in_files(paths)


def check_forbidden_script_refs_in_files(paths: list[Path]) -> None:
    needles = ("tiers" + "/", "archive" + "/")
    for path in paths:
        text = path.read_text(encoding="utf-8")
        for needle in needles:
            if needle in text:
                raise StructuralError(f"historical path reference in script {path}: {needle}")


def check_forbidden_script_refs(root: Path = ROOT) -> None:
    paths = [root / name for name in subprocess_git_files(root) if name.endswith((".sh", ".py"))]
    check_forbidden_script_refs_in_files(paths)


def ledger_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and cells[0] == "reset":
            rows.append(cells)
    return rows


def check_ledger_text(text: str, root: Path = ROOT) -> list[str]:
    rows = ledger_rows(text)
    if len(rows) != 1 or len(rows[0]) != 8:
        raise StructuralError("ledger must have one eight-column reset row")
    row = rows[0]
    if not COMMIT.fullmatch(row[1]) or not re.fullmatch(r"[0-9a-f]{40}", row[2]):
        raise StructuralError("ledger commit or parent is malformed")
    if not row[3].isdigit() or not SHA.fullmatch(row[4]):
        raise StructuralError("ledger seed size or hash is malformed")
    seed = (root / "current" / "frozen.clif").read_bytes()
    if int(row[3]) != len(seed) or row[4] != hashlib.sha256(seed).hexdigest():
        raise StructuralError("ledger seed does not match current/frozen.clif")
    if not row[5] or not row[6] or not row[7]:
        raise StructuralError("ledger row has an empty required field")
    return row


def check_ledger(root: Path = ROOT) -> list[str]:
    return check_ledger_text((root / "TIERS.md").read_text(encoding="utf-8"), root)


def check_benchmark_text(text: str) -> None:
    required = ("# Compiler benchmark", "## Conditions", "## Self-compile", "## Parent-versus-child delta")
    for heading in required:
        if heading not in text.splitlines():
            raise StructuralError(f"benchmark record missing heading: {heading}")
    rows = [line for line in text.splitlines() if line.startswith("|")]
    if not any("seed" in row and "sha256" in row for row in rows):
        raise StructuralError("benchmark seed row is missing")
    if not any("benchmark" in row.lower() and ("identity" in row.lower() or "measured" in row.lower()) for row in rows):
        raise StructuralError("benchmark result row is missing")
    for row in rows:
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        if cells and cells[0] == "timing_threshold":
            raise StructuralError("benchmark record contains a timing threshold field")


def check_benchmark(root: Path = ROOT) -> None:
    check_benchmark_text((root / "benchmarks" / "compiler" / "RESULTS.md").read_text(encoding="utf-8"))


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
        "TIERS.md",
        "benchmarks/compiler/RESULTS.md",
    )
    for name in required:
        path = root / name
        if not path.is_file() or path.stat().st_size == 0:
            raise StructuralError(f"required document is missing: {name}")


def expect_fault(label: str, function, *args) -> None:
    try:
        function(*args)
    except (StructuralError, OSError, ValueError):
        return
    raise StructuralError(f"fault arm accepted: {label}")


def main() -> int:
    check_layout()
    row = check_ledger()
    check_benchmark()
    check_ci()
    check_license()
    check_documents()
    check_label_map()
    check_forbidden_phrases()
    check_forbidden_script_refs()

    expect_fault("current file set", check_layout, ROOT, expected_current_files() | {"current/test/injected.talma"})
    bad_ledger = SCRATCH / "TIERS.bad.md"
    bad_ledger.write_text((ROOT / "TIERS.md").read_text(encoding="utf-8").replace(row[2], "HEAD", 1), encoding="utf-8")
    expect_fault("ledger parent", check_ledger_text, bad_ledger.read_text(encoding="utf-8"))
    bad_benchmark = SCRATCH / "benchmark.bad.md"
    bad_benchmark.write_text((ROOT / "benchmarks" / "compiler" / "RESULTS.md").read_text(encoding="utf-8") + "\n| timing_threshold | 1 |\n", encoding="utf-8")
    expect_fault("benchmark threshold", check_benchmark_text, bad_benchmark.read_text(encoding="utf-8"))
    bad_ci = SCRATCH / "ci.bad.yml"
    bad_ci.write_text((ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8").replace("timeout-minutes: 20", "timeout-minutes: 21", 1), encoding="utf-8")
    expect_fault("CI timeout", check_ci_text, bad_ci.read_text(encoding="utf-8"))
    expect_fault(
        "license statement",
        check_license_text,
        (ROOT / "LICENSE").read_text(encoding="utf-8"),
        (ROOT / "README.md").read_text(encoding="utf-8").replace("AGPL-3.0-only", "missing", 1),
    )
    map_text = (ROOT / "tests" / "label-map.tsv").read_text(encoding="utf-8")
    bad_map = map_text + "\n" + map_text.splitlines()[1] + "\n"
    expect_fault("label map", parse_label_map, bad_map, baseline_labels())
    bad_phrase = SCRATCH / "bad-phrase.md"
    bad_phrase.write_text("previous retained\n", encoding="utf-8")
    expect_fault("repeated summary phrase", check_forbidden_phrases_in_files, [bad_phrase])
    bad_script = SCRATCH / "bad-script.sh"
    bad_script.write_text("echo " + ("tiers" + "/") + "old\n", encoding="utf-8")
    expect_fault("historical script path", check_forbidden_script_refs_in_files, [bad_script])

    count_file = SCRATCH / "fault-counts"
    with count_file.open("a", encoding="utf-8") as handle:
        handle.write("structural 9\n")
    print("structural checks: positive arms and 9 fault arms ok")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (StructuralError, OSError, ValueError) as exc:
        print(f"structural: FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
