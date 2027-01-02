#!/usr/bin/env python3
"""Schema and layout checks with positive and fire-on-fault arms."""

from __future__ import annotations

import copy
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import sys
import tempfile

from benchmark_summary import validate_section

ROOT = Path(__file__).resolve().parents[1]
SCRATCH = Path(os.environ.get("TALMA_GATE_SCRATCH", tempfile.mkdtemp(prefix="talma-structural-")))
SCRATCH.mkdir(parents=True, exist_ok=True)
SHA = re.compile(r"^[0-9a-f]{64}$")
FULL_COMMIT = re.compile(r"^[0-9a-f]{40}$")
LEDGER_COLUMNS = [
    "tier", "parent", "seed bytes", "seed sha256",
    "changed source files", "benchmark", "outcome",
]
MECHANISMS = [
    "padding-function insertion",
    "function-order permutation",
    "link or alignment variation",
]
EVIDENCE_KEYS = [
    "layout_method",
    "layout_address_shift_bytes",
    "layout_variants",
    "layout_output_equality",
    "layout_instructions_note",
    "layout_wall_spread_percent",
    "layout_cycles_spread_percent",
    "layout_seed_delta_bytes",
    "layout_text_delta_bytes",
    "layout_instrument_limits",
]
POLICY_KEYS = {
    "schema", "record_mode", "selected_method", "mechanisms_in_order",
    "mechanisms_only_after_previous_fails", "scratch_only",
    "may_modify_official_files", "require_output_byte_identity",
    "require_instruction_byte_identity", "min_controlled_address_shift_bytes",
    "waiver", "normalization", "timing_threshold", "ci_timing_assertion",
}


class StructuralError(RuntimeError):
    pass


positive_count = 0


def positive() -> None:
    global positive_count
    positive_count += 1


def _boolean(value, label: str) -> bool:
    if type(value) is not bool:
        raise StructuralError(f"layout policy {label} must be boolean")
    return value


def _integer(value, label: str) -> int:
    if type(value) is not int:
        raise StructuralError(f"layout policy {label} must be an integer")
    return value


def _number(value, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise StructuralError(f"layout evidence {label} must be a finite number")
    return float(value)


def validate_layout_policy(policy: dict, evidence: dict | None = None) -> None:
    if not isinstance(policy, dict) or set(policy) != POLICY_KEYS:
        raise StructuralError("layout policy keys do not match schema 1")
    if _integer(policy["schema"], "schema") != 1:
        raise StructuralError("layout policy schema must be 1")
    if policy["record_mode"] not in ("copy-identity", "numeric"):
        raise StructuralError("layout policy record_mode is invalid")
    if policy["mechanisms_in_order"] != MECHANISMS:
        raise StructuralError("layout mechanisms are missing, reordered, or duplicated")
    if policy["selected_method"] not in MECHANISMS:
        raise StructuralError("layout selected method is not in the mechanism order")
    if policy["record_mode"] == "copy-identity" and policy["selected_method"] != MECHANISMS[0]:
        raise StructuralError("copy-identity reset must select padding-function insertion")
    for key in (
        "mechanisms_only_after_previous_fails", "scratch_only",
        "require_output_byte_identity", "require_instruction_byte_identity",
    ):
        if not _boolean(policy[key], key):
            raise StructuralError(f"layout policy {key} must be true")
    if _boolean(policy["may_modify_official_files"], "may_modify_official_files"):
        raise StructuralError("layout policy may modify official files")
    if _integer(policy["min_controlled_address_shift_bytes"], "minimum address shift") < 64:
        raise StructuralError("controlled address shift is below 64 bytes")
    for key in ("waiver", "normalization", "ci_timing_assertion"):
        if _boolean(policy[key], key):
            raise StructuralError(f"layout policy {key} must be false")
    if policy["timing_threshold"] is not None:
        raise StructuralError("layout policy must not contain a timing threshold")
    if policy["record_mode"] == "numeric" and evidence is None:
        raise StructuralError("numeric layout record mode requires evidence")
    if evidence is not None:
        validate_layout_evidence(evidence, policy)


def validate_layout_evidence(evidence: dict, policy: dict) -> None:
    if not isinstance(evidence, dict) or list(evidence) != EVIDENCE_KEYS:
        raise StructuralError("layout evidence must contain exactly the ten schema fields in order")
    variants = _integer(evidence["layout_variants"], "layout_variants")
    mechanisms = policy["mechanisms_in_order"]
    if not 1 <= variants <= len(mechanisms):
        raise StructuralError("layout_variants is outside the mechanism range")
    if evidence["layout_method"] != mechanisms[variants - 1]:
        raise StructuralError("layout method is inconsistent with layout_variants")
    if _integer(evidence["layout_address_shift_bytes"], "layout_address_shift_bytes") < 64:
        raise StructuralError("evidence address shift is below 64 bytes")
    if evidence["layout_output_equality"] is not True:
        raise StructuralError("layout output equality must be true")
    for key in ("layout_wall_spread_percent", "layout_cycles_spread_percent"):
        if _number(evidence[key], key) < 0:
            raise StructuralError(f"{key} cannot be negative")
    for key in ("layout_seed_delta_bytes", "layout_text_delta_bytes"):
        _integer(evidence[key], key)
    for key in ("layout_instructions_note", "layout_instrument_limits"):
        if not isinstance(evidence[key], str) or not evidence[key].strip():
            raise StructuralError(f"{key} must be a nonempty string")


def check_layout_policy(root: Path = ROOT, policy: dict | None = None, evidence: dict | None = None) -> dict:
    if policy is None:
        policy = json.loads((root / "tests" / "layout_policy.json").read_text(encoding="utf-8"))
    if evidence is None and isinstance(policy, dict) and policy.get("record_mode") == "numeric":
        evidence_path = root / "tests" / "layout_evidence.json"
        if not evidence_path.is_file():
            raise StructuralError("numeric layout record requires tests/layout_evidence.json")
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
    validate_layout_policy(policy, evidence)
    return policy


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


def ledger_table_lines(text: str) -> list[str]:
    lines = [line for line in text.splitlines() if line.startswith("|")]
    if len(lines) < 3:
        raise StructuralError("ledger table is missing or has no rows")
    return lines


def ledger_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def ledger_header(text: str) -> list[str]:
    header = ledger_cells(ledger_table_lines(text)[0])
    if header != LEDGER_COLUMNS:
        raise StructuralError(f"ledger header must be exactly: {' | '.join(LEDGER_COLUMNS)}")
    return header


def ledger_rows(text: str) -> list[list[str]]:
    """Parse every ledger row, rejecting malformed rows rather than dropping them."""
    lines = ledger_table_lines(text)
    ledger_header(text)
    separator = ledger_cells(lines[1])
    if len(separator) != len(LEDGER_COLUMNS) or not all(
        cell and set(cell) <= set("-:") for cell in separator
    ):
        raise StructuralError("ledger separator row is malformed")
    rows = []
    for line in lines[2:]:
        cells = ledger_cells(line)
        if len(cells) != len(LEDGER_COLUMNS):
            raise StructuralError(f"ledger row must have seven fields: {line}")
        rows.append(cells)
    return rows


def _git_result(root: Path, args: list[str], *, input_data: bytes | None = None,
                env: dict[str, str] | None = None) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", *args], cwd=root, input=input_data, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=30,
    )


def resolve_ledger_parent(root: Path, row: list[str], rows: list[list[str]], index: int) -> str:
    parent = row[1]
    if index == 0:
        if not FULL_COMMIT.fullmatch(parent):
            raise StructuralError("first ledger row parent must be a 40-hex commit")
        proc = _git_result(root, ["rev-parse", "--verify", f"{parent}^{{commit}}"])
        resolved = proc.stdout.decode("utf-8", "replace").strip()
        if proc.returncode != 0 or resolved != parent:
            detail = proc.stderr.decode("utf-8", "replace").strip()
            raise StructuralError(f"ledger base commit does not resolve: {parent}: {detail}")
        return parent
    if FULL_COMMIT.fullmatch(parent):
        raise StructuralError("non-first ledger row parent must be a tier name, not a commit")
    if parent != rows[index - 1][0]:
        raise StructuralError(
            f"ledger parent {parent} is not the previous tier {rows[index - 1][0]}"
        )
    proc = _git_result(root, ["rev-parse", "--verify", f"tier/{parent}^{{commit}}"])
    resolved = proc.stdout.decode("utf-8", "replace").strip()
    if proc.returncode != 0 or not FULL_COMMIT.fullmatch(resolved):
        detail = proc.stderr.decode("utf-8", "replace").strip()
        raise StructuralError(f"ledger parent tag tier/{parent} is missing: {detail}")
    return resolved


def check_ledger_ancestry(root: Path, commit: str) -> None:
    refs = []
    for ref in ("main", "origin/main"):
        proc = _git_result(root, ["rev-parse", "--verify", ref])
        if proc.returncode == 0:
            refs.append(proc.stdout.decode("utf-8", "replace").strip())
    if not refs:
        raise StructuralError("neither main nor origin/main resolves for ledger ancestry")
    for ref in refs:
        if _git_result(root, ["merge-base", "--is-ancestor", commit, ref]).returncode == 0:
            return
    raise StructuralError(f"ledger parent {commit} is not an ancestor of main/origin/main")


def check_ledger_text(text: str, root: Path = ROOT) -> list[str]:
    rows = ledger_rows(text)
    if not rows:
        raise StructuralError("ledger has no rows")
    seen = set()
    for index, row in enumerate(rows):
        if any(not field for field in row):
            raise StructuralError("ledger row has an empty required field")
        if row[0] in seen:
            raise StructuralError(f"duplicate ledger tier: {row[0]}")
        seen.add(row[0])
        if not row[2].isdigit():
            raise StructuralError(f"ledger seed size is not an integer: {row[2]}")
        if not SHA.fullmatch(row[3]):
            raise StructuralError(f"ledger seed sha256 is malformed: {row[3]}")
        resolve_ledger_parent(root, row, rows, index)
    row = rows[-1]
    seed = (root / "current" / "frozen.clif").read_bytes()
    if int(row[2]) != len(seed) or row[3] != hashlib.sha256(seed).hexdigest():
        raise StructuralError("ledger current row seed does not match current/frozen.clif")
    parent_commit = resolve_ledger_parent(root, row, rows, len(rows) - 1)
    check_ledger_ancestry(root, parent_commit)
    return row


def check_ledger(root: Path = ROOT) -> list[str]:
    return check_ledger_text((root / "TIERS.md").read_text(encoding="utf-8"), root)


MAINTENANCE_PREFIX = "maintenance;"
MAINTENANCE_OUTCOME = "maintenance; no performance claim; measured effects recorded"
MAINTENANCE_OUTPUT_PARITY = (
    "raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with cmp before timing"
)
MAINTENANCE_OUTPUT_PARITY_ALTERNATIVES = {
    MAINTENANCE_OUTPUT_PARITY,
    "parent Talma, child Talma, C-O0, C-O2, and Rust stdout are byte-equal",
    "Talma-parent, Talma, C-O0, C-O2, and Rust stdout are byte-equal",
    "five-way byte-equal: parent Talma, child Talma, C-O0, C-O2, and Rust",
    "raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with cmp before timing",
    "raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing",
    "raw stdout of Talma-parent, Talma, C-O0, C-O2, C-O2 clang, and Rust compared with cmp before timing",
    "six-way byte-equal: parent Talma, child Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust",
    "five-way byte-equal: child Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust",
}
MAINTENANCE_CONDITION_NAMES = {
    "tier",
    "parent",
    "outcome",
    "seed",
    "assembler",
    "parent assembler",
    "fixed point",
    "output parity",
    "wall time",
    "host limitation",
    "sort_map/sift regression",
}
MAINTENANCE_TOTAL_HEADER = [
    "workload", "size", "parent total Ir", "child total Ir", "delta Ir",
    "child/parent", "parent output sha256", "child output sha256",
]
MAINTENANCE_SIFT_HEADER = [
    "size", "parent sift Ir", "child sift Ir", "delta sift Ir",
]
MAINTENANCE_LARGEST_SIZES = {
    "literal_search": 256_000_000,
    "dir_walk": 16_384,
    "json_filter": 1_600_000,
    "expr_interp": 8_000_000,
    "sort_map": 3_200_000,
}
MAINTENANCE_TOTAL_KEYS = {
    (name, str(size)) for name, size in MAINTENANCE_LARGEST_SIZES.items()
} | {("sort_map", "800000")}
MAINTENANCE_SIFT_KEYS = {"800000", "3200000"}
MAINTENANCE_FIXED_POINT = "clif_A == clif_B == clif_C == current/frozen.clif"


def _maintenance_record_section(body: str, heading: str) -> str:
    marker = f"## {heading}\n"
    if body.count(marker) != 1:
        raise StructuralError(f"maintenance section is missing or repeated: {heading}")
    rest = body.split(marker, 1)[1]
    next_heading = re.search(r"^## ", rest, re.M)
    return rest[:next_heading.start()] if next_heading else rest


def _maintenance_table(body: str, header: list[str]) -> list[list[str]]:
    lines = body.splitlines()
    matches = [
        index for index, line in enumerate(lines)
        if line.startswith("|") and ledger_cells(line) == header
    ]
    if len(matches) != 1:
        raise StructuralError(f"maintenance table is missing or repeated: {' | '.join(header)}")
    rows = []
    for line in lines[matches[0] + 1:]:
        if not line.startswith("|"):
            break
        cells = ledger_cells(line)
        if len(cells) != len(header) or any(cell == "" for cell in cells):
            raise StructuralError(f"malformed maintenance table row: {line}")
        if all(set(cell) <= set("-: ") for cell in cells):
            continue
        rows.append(cells)
    return rows


def _maintenance_integer(value: str, label: str, *, signed: bool = False) -> int:
    raw = value.strip().strip("`").strip()
    sign = r"[+-]?" if signed else r""
    if not re.fullmatch(rf"{sign}(?:\d+|\d{{1,3}}(?:,\d{{3}})+)", raw):
        raise StructuralError(f"{label} is not an integer: {value}")
    return int(raw.replace(",", ""))


def _maintenance_positive_ir(value: str, label: str) -> int:
    number = _maintenance_integer(value, label)
    if number <= 0:
        raise StructuralError(f"{label} must be positive: {value}")
    return number


def _maintenance_sha(value: str, label: str) -> str:
    match = re.fullmatch(r"`?([0-9a-f]{64})`?", value.strip())
    if not match:
        raise StructuralError(f"{label} is not a 64-hex sha256: {value}")
    return match.group(1)


def _maintenance_seed(value: str) -> tuple[str, int, str]:
    match = re.fullmatch(
        r"`?([^`\s]+)`?\s+\((\d+) bytes,\s+sha256\s+`([0-9a-f]{64})`\)",
        value.strip(),
    )
    if not match:
        raise StructuralError(f"maintenance seed is malformed: {value}")
    return match.group(1), int(match.group(2)), match.group(3)


def _maintenance_fixed_point_sha(value: str) -> str:
    raw = value.strip()
    if not raw.startswith(MAINTENANCE_FIXED_POINT):
        raise StructuralError("maintenance fixed-point statement is malformed")
    suffix = raw[len(MAINTENANCE_FIXED_POINT):]
    patterns = (
        r"\s*;\s*sha256=([0-9a-f]{64})",
        r"\s*;\s*sha256\s+`?([0-9a-f]{64})`?",
        r"\s*\(sha256\s+`([0-9a-f]{64})`\)",
        r"\s*\(sha256\s+([0-9a-f]{64})\)",
    )
    for pattern in patterns:
        match = re.fullmatch(pattern, suffix)
        if match:
            return match.group(1)
    raise StructuralError("maintenance fixed-point statement must include the seed sha256")


def _maintenance_ratio(value: str, parent: int, child: int, label: str) -> None:
    raw = value.strip().strip("`").strip()
    match = re.fullmatch(r"((?:\d+(?:\.\d*)?|\.\d+))(?:x)?", raw)
    if not match:
        raise StructuralError(f"{label} is not a numeric ratio: {value}")
    recorded = float(match.group(1))
    if not math.isfinite(recorded) or not math.isclose(
        recorded, child / parent, rel_tol=0.0, abs_tol=1e-6
    ):
        raise StructuralError(f"{label} is inconsistent with parent/child Ir")


def _maintenance_output_parity(value: str) -> bool:
    if value in MAINTENANCE_OUTPUT_PARITY_ALTERNATIVES:
        return True
    required = ("Talma-parent", "C-O0", "C-O2", "Rust")
    child_talma = re.search(r"(?<!-)\bTalma\b(?!-)", value)
    byte_equality = re.search(r"byte-(?:equal|for-byte)|byte-identical", value, re.I)
    return all(label in value for label in required) and bool(child_talma and byte_equality)


def validate_maintenance_schema(body: str) -> None:
    """Validate the maintenance record schema without binding it to a tree."""
    lines = body.strip("\n").splitlines()
    if not lines or lines[0] != "## Maintenance":
        raise StructuralError("maintenance section must start with ## Maintenance")
    if sum(bool(re.fullmatch(r"## Maintenance\s*", line)) for line in lines) != 1:
        raise StructuralError("maintenance heading must occur exactly once")

    condition_rows = _maintenance_table(
        _maintenance_record_section(body, "Conditions"), ["item", "value"]
    )
    conditions: dict[str, str] = {}
    for name, value in condition_rows:
        if name in conditions:
            raise StructuralError(f"duplicate maintenance condition: {name}")
        conditions[name] = value
    missing = MAINTENANCE_CONDITION_NAMES - set(conditions)
    if missing:
        raise StructuralError(f"maintenance conditions are incomplete: {sorted(missing)}")
    if conditions["outcome"] != MAINTENANCE_OUTCOME:
        raise StructuralError("maintenance outcome text is malformed")
    _, _, seed_sha = _maintenance_seed(conditions["seed"])
    if _maintenance_fixed_point_sha(conditions["fixed point"]) != seed_sha:
        raise StructuralError("maintenance fixed-point sha256 does not match the seed")
    for name in ("assembler", "parent assembler"):
        path = conditions[name].strip().strip("`").strip()
        if not path.endswith("assembler/target/release/talma_assembler"):
            raise StructuralError(f"maintenance {name} path is malformed: {path}")
    if not _maintenance_output_parity(conditions["output parity"]):
        raise StructuralError("maintenance output parity must state five-way byte equality")
    wall_time = conditions["wall time"]
    host_limitation = conditions["host limitation"].strip()
    if wall_time == "not measured; host limitation stated":
        if not host_limitation:
            raise StructuralError("maintenance host limitation is required when wall time is not measured")
    elif wall_time == "measured in Workloads section":
        if not host_limitation or not re.search(r"\bquiet\b", host_limitation, re.I) \
                or not re.search(r"\b(?:host|machine)\b", host_limitation, re.I):
            raise StructuralError("measured maintenance wall time requires an explicit quiet-host statement")
    else:
        raise StructuralError("maintenance wall time has an invalid value")

    total_rows = _maintenance_table(body, MAINTENANCE_TOTAL_HEADER)
    seen_total: set[tuple[str, str]] = set()
    for cells in total_rows:
        key = (cells[0], cells[1])
        if key not in MAINTENANCE_TOTAL_KEYS:
            raise StructuralError(f"unexpected maintenance Callgrind row: {key}")
        if key in seen_total:
            raise StructuralError(f"duplicate maintenance Callgrind row: {key}")
        seen_total.add(key)
        parent = _maintenance_positive_ir(cells[2], f"parent total Ir {key}")
        child = _maintenance_positive_ir(cells[3], f"child total Ir {key}")
        delta = _maintenance_integer(cells[4], f"delta Ir {key}", signed=True)
        if delta != child - parent:
            raise StructuralError(f"maintenance Callgrind delta arithmetic mismatch: {key}")
        _maintenance_ratio(cells[5], parent, child, f"child/parent {key}")
        parent_hash = _maintenance_sha(cells[6], f"parent output sha256 {key}")
        child_hash = _maintenance_sha(cells[7], f"child output sha256 {key}")
        if parent_hash != child_hash:
            raise StructuralError(f"maintenance output sha256 mismatch: {key}")
    if seen_total != MAINTENANCE_TOTAL_KEYS:
        raise StructuralError(
            f"maintenance Callgrind rows are incomplete: {sorted(MAINTENANCE_TOTAL_KEYS - seen_total)}"
        )

    sift_rows = _maintenance_table(body, MAINTENANCE_SIFT_HEADER)
    seen_sift: set[str] = set()
    sift_values: dict[str, tuple[int, int]] = {}
    for cells in sift_rows:
        size = cells[0]
        if size not in MAINTENANCE_SIFT_KEYS:
            raise StructuralError(f"unexpected maintenance sift row: {size}")
        if size in seen_sift:
            raise StructuralError(f"duplicate maintenance sift row: {size}")
        seen_sift.add(size)
        parent = _maintenance_positive_ir(cells[1], f"parent sift Ir {size}")
        child = _maintenance_positive_ir(cells[2], f"child sift Ir {size}")
        delta = _maintenance_integer(cells[3], f"delta sift Ir {size}", signed=True)
        if delta != child - parent:
            raise StructuralError(f"maintenance sift delta arithmetic mismatch: {size}")
        sift_values[size] = (parent, child)
    if seen_sift != MAINTENANCE_SIFT_KEYS:
        raise StructuralError(
            f"maintenance sift rows are incomplete: {sorted(MAINTENANCE_SIFT_KEYS - seen_sift)}"
        )
    regression = (
        "absent"
        if all(child <= parent for parent, child in sift_values.values())
        else "present"
    )
    if conditions["sort_map/sift regression"] != regression:
        raise StructuralError("maintenance sort_map/sift regression state is inconsistent")



PROFILE_ATTRIBUTION_HEADING = "Current attribution at 46cc986 (tier views-bulk-api)"
PROFILE_TOTALS_HEADER = [
    "row", "profile", "size", "Talma Ir", "Rust Ir", "Talma/Rust", "Talma minus Rust",
]
PROFILE_SELF_HEADER = ["row", "total Ir", "symbol", "self Ir", "self share", "calls and edges"]
PROFILE_RUST_SELF_HEADER = ["safe Rust row", "total Ir", "symbol", "self Ir", "self share"]
PROFILE_RAW_SELF_HEADER = ["raw Talma row", "total Ir", "symbol", "self Ir", "self share"]
PROFILE_COUNTERFACTUAL_HEADER = [
    "row", "parent total Ir", "safe Rust Ir", "gap Ir",
    "guard-removal total Ir", "guard-removal delta Ir", "guard-removal delta percent",
    "split total Ir", "split delta Ir", "split delta percent", "split gap reduction",
]
PROFILE_MECHANISM_HEADER = [
    "row", "component", "component Ir", "row total Ir", "gap Ir",
    "share of row", "share of gap",
]
PROFILE_PARITY_HEADER = ["row", "Talma stdout sha256", "Rust stdout sha256"]
PROFILE_TOTAL_ROWS = {
    ("safe", "json_filter"), ("safe", "expr_interp"), ("safe", "sort_map"),
    ("raw", "json_filter"), ("raw", "expr_interp"), ("raw", "sort_map"),
}
WAIST_FIXED_POINT_HEADER = ["clif_A sha256", "clif_B sha256", "clif_C sha256", "seed sha256"]
WAIST_COST_HEADER = ["metric", "parent", "child", "delta", "relative"]
WAIST_COST_METRICS = {
    "compiler .text bytes",
    "own-source compiler source bytes",
    "own-source CLIF bytes",
    "self-compile median wall time (s)",
    "self-compile peak RSS (KiB)",
    "controlled-input self-compile Ir",
}
WAIST_PREFLIGHT_HEADER = [
    "workload", "profile", "size", "parent Ir run 1", "parent Ir run 2",
    "child Ir run 1", "child Ir run 2", "delta Ir", "relative",
    "parent output sha256", "child output sha256",
]
WAIST_PREFLIGHT_KEYS = {
    (name, profile)
    for name in ("literal_search", "dir_walk", "json_filter", "expr_interp", "sort_map")
    for profile in ("raw", "safe")
}


def _schema_int(value: str, label: str) -> int:
    raw = value.strip().strip("`").replace(",", "").replace(" ", "")
    if not re.fullmatch(r"[+-]?\d+", raw):
        raise StructuralError(f"{label} is not an integer: {value}")
    return int(raw)


def _schema_number(value: str, label: str) -> float:
    raw = value.strip().strip("`").replace(",", "")
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", raw):
        raise StructuralError(f"{label} is not numeric: {value}")
    return float(raw)


def _schema_percent(value: str, label: str) -> str:
    raw = value.strip()
    if not re.fullmatch(r"[+-]?\d+\.\d+%", raw):
        raise StructuralError(f"{label} is not a percent: {value}")
    return raw


def _schema_sha(value: str, label: str) -> str:
    raw = value.strip().strip("`")
    if not SHA.fullmatch(raw):
        raise StructuralError(f"{label} is not a sha256: {value}")
    return raw


def _schema_name(value: str) -> str:
    return value.strip().strip("`")


def validate_profile_attribution_text(text: str) -> None:
    body = _heading_section(text, PROFILE_ATTRIBUTION_HEADING)
    totals_rows = _markdown_table(body, PROFILE_TOTALS_HEADER, "profile totals")
    totals: dict[str, tuple[int, int]] = {}
    seen: set[tuple[str, str]] = set()
    for cells in totals_rows:
        row = _schema_name(cells[0])
        profile = cells[1].strip()
        workload = row.split(maxsplit=1)[1] if " " in row else ""
        key = (profile, workload)
        if key not in PROFILE_TOTAL_ROWS:
            raise StructuralError(f"unexpected profile totals row: {row}")
        if key in seen:
            raise StructuralError(f"duplicate profile totals row: {row}")
        seen.add(key)
        _schema_int(cells[2], f"profile size {row}")
        talma = _schema_int(cells[3], f"Talma Ir {row}")
        rust = _schema_int(cells[4], f"Rust Ir {row}")
        ratio_match = re.fullmatch(r"(\d+\.\d{4})x", cells[5].strip())
        if not ratio_match:
            raise StructuralError(f"profile ratio malformed: {row}: {cells[5]}")
        ratio = float(ratio_match.group(1))
        expected_ratio = talma / rust
        if not math.isclose(ratio, expected_ratio, rel_tol=0.0, abs_tol=0.00005):
            raise StructuralError(f"profile ratio mismatch for {row}: {ratio} vs {expected_ratio:.4f}")
        delta = _schema_int(cells[6], f"Talma minus Rust {row}")
        if delta != talma - rust:
            raise StructuralError(f"profile delta mismatch for {row}: {delta} != {talma - rust}")
        totals[row] = (talma, rust)
    if seen != PROFILE_TOTAL_ROWS or len(totals) != len(PROFILE_TOTAL_ROWS):
        raise StructuralError("profile totals rows are incomplete")

    for header, rust_side in (
        (PROFILE_SELF_HEADER, False),
        (PROFILE_RUST_SELF_HEADER, True),
        (PROFILE_RAW_SELF_HEADER, False),
    ):
        rows = _markdown_table(body, header, f"profile self rows {header[0]}")
        if not rows:
            raise StructuralError(f"profile self table empty: {header[0]}")
        expected_count = 16 if header is PROFILE_SELF_HEADER else (4 if rust_side else 10)
        if len(rows) != expected_count:
            raise StructuralError(
                f"profile self rows incomplete for {header[0]}: {len(rows)} != {expected_count}"
            )
        local_seen: set[tuple[str, str]] = set()
        for cells in rows:
            row, total_cell, symbol, self_cell, share_cell = cells[:5]
            row = _schema_name(row)
            symbol = _schema_name(symbol)
            if row not in totals:
                raise StructuralError(f"profile self row unknown: {row}")
            if (row, symbol) in local_seen:
                raise StructuralError(f"duplicate profile self row: {row} {symbol}")
            local_seen.add((row, symbol))
            total = _schema_int(total_cell, f"self total {row}")
            expected_total = totals[row][1 if rust_side else 0]
            if total != expected_total:
                raise StructuralError(f"self total mismatch for {row}: {total} != {expected_total}")
            self_ir = _schema_int(self_cell, f"self Ir {row} {symbol}")
            share = _schema_percent(share_cell, f"self share {row} {symbol}")
            expected_share = f"{self_ir / total * 100.0:.2f}%"
            if share != expected_share:
                raise StructuralError(
                    f"self share mismatch for {row} {symbol}: {share} != {expected_share}"
                )

    cf_rows = _markdown_table(body, PROFILE_COUNTERFACTUAL_HEADER, "profile counterfactual")
    if {_schema_name(r[0]) for r in cf_rows} != {"safe sort_map", "safe expr_interp", "safe json_filter"} or len(cf_rows) != 3:
        raise StructuralError("profile counterfactual rows are incomplete")
    for cells in cf_rows:
        row = _schema_name(cells[0])
        parent_total = _schema_int(cells[1], f"cf parent total {row}")
        rust_total = _schema_int(cells[2], f"cf Rust total {row}")
        gap = _schema_int(cells[3], f"cf gap {row}")
        if (parent_total, rust_total) != totals[row]:
            raise StructuralError(f"cf totals disagree with totals table for {row}")
        if gap != parent_total - rust_total:
            raise StructuralError(f"cf gap mismatch for {row}")
        rem_total = _schema_int(cells[4], f"cf removal total {row}")
        rem_delta = _schema_int(cells[5], f"cf removal delta {row}")
        if rem_delta != rem_total - parent_total:
            raise StructuralError(f"cf removal delta mismatch for {row}")
        rem_pct = _schema_percent(cells[6], f"cf removal percent {row}")
        expected_rem_pct = f"{(rem_delta / parent_total * 100.0):+.2f}%"
        if rem_pct != expected_rem_pct:
            raise StructuralError(f"cf removal percent mismatch for {row}: {rem_pct} != {expected_rem_pct}")
        split_total = _schema_int(cells[7], f"cf split total {row}")
        split_delta = _schema_int(cells[8], f"cf split delta {row}")
        if split_delta != split_total - parent_total:
            raise StructuralError(f"cf split delta mismatch for {row}")
        split_pct = _schema_percent(cells[9], f"cf split percent {row}")
        expected_split_pct = f"{(split_delta / parent_total * 100.0):+.2f}%"
        if split_pct != expected_split_pct:
            raise StructuralError(f"cf split percent mismatch for {row}")
        gap_red = _schema_percent(cells[10], f"cf gap reduction {row}")
        expected_gap_red = f"{(-split_delta / gap * 100.0):.2f}%"
        if gap_red != expected_gap_red:
            raise StructuralError(f"cf gap reduction mismatch for {row}: {gap_red} != {expected_gap_red}")

    mech_rows = _markdown_table(body, PROFILE_MECHANISM_HEADER, "profile mechanism")
    if len(mech_rows) != 2:
        raise StructuralError("profile mechanism rows are incomplete")
    for cells in mech_rows:
        row = _schema_name(cells[0])
        if row not in totals:
            raise StructuralError(f"profile mechanism row unknown: {row}")
        comp_ir = _schema_int(cells[2], f"mechanism component Ir {row}")
        row_total = _schema_int(cells[3], f"mechanism row total {row}")
        gap = _schema_int(cells[4], f"mechanism gap {row}")
        if row_total != totals[row][0] or gap != totals[row][0] - totals[row][1]:
            raise StructuralError(f"profile mechanism totals mismatch for {row}")
        row_share = _schema_percent(cells[5], f"mechanism row share {row}")
        if row_share != f"{comp_ir / row_total * 100.0:.2f}%":
            raise StructuralError(f"mechanism row share mismatch for {row}")
        gap_share = _schema_percent(cells[6], f"mechanism gap share {row}")
        if gap_share != f"{comp_ir / gap * 100.0:.2f}%":
            raise StructuralError(f"mechanism gap share mismatch for {row}")

    parity_rows = _markdown_table(body, PROFILE_PARITY_HEADER, "profile output parity")
    if {_schema_name(r[0]) for r in parity_rows} != set(totals) or len(parity_rows) != len(totals):
        raise StructuralError("profile output parity rows are incomplete")
    for cells in parity_rows:
        row = _schema_name(cells[0])
        talma_sha = _schema_sha(cells[1], f"parity Talma sha {row}")
        rust_sha = _schema_sha(cells[2], f"parity Rust sha {row}")
        if talma_sha != rust_sha:
            raise StructuralError(f"profile output parity hash mismatch for {row}")


def validate_waist_range_benchmark_text(text: str) -> None:
    tier_body = _heading_section(text, "waist-bulk-slice tier record")
    fp_rows = _markdown_table(tier_body, WAIST_FIXED_POINT_HEADER, "waist fixed point")
    if len(fp_rows) != 1:
        raise StructuralError("waist fixed-point table must have one row")
    hashes = [
        _schema_sha(cell, f"fixed-point hash {index}")
        for index, cell in enumerate(fp_rows[0])
    ]
    if len(set(hashes)) != 1:
        raise StructuralError("waist fixed-point hashes are not equal")
    cost_rows = _markdown_table(tier_body, WAIST_COST_HEADER, "waist cost")
    metrics: set[str] = set()
    for cells in cost_rows:
        metric = cells[0].strip()
        if metric not in WAIST_COST_METRICS or metric in metrics:
            raise StructuralError(f"unexpected or duplicate waist cost metric: {metric}")
        metrics.add(metric)
        parent = _schema_number(cells[1], f"cost parent {metric}")
        child = _schema_number(cells[2], f"cost child {metric}")
        delta = _schema_number(cells[3], f"cost delta {metric}")
        if not math.isclose(delta, child - parent, rel_tol=0.0, abs_tol=1e-6):
            raise StructuralError(f"cost delta mismatch for {metric}")
        _schema_percent(cells[4], f"cost relative {metric}")
        relative = float(cells[4].strip().rstrip("%"))
        expected = (delta / parent * 100.0) if parent else 0.0
        if not math.isclose(relative, expected, rel_tol=0.0, abs_tol=0.011):
            raise StructuralError(f"cost relative mismatch for {metric}")
    if metrics != WAIST_COST_METRICS:
        raise StructuralError(f"waist cost metrics incomplete: {sorted(WAIST_COST_METRICS - metrics)}")

    preflight_body = _heading_section(text, "Workload Callgrind preflight")
    rows = _markdown_table(preflight_body, WAIST_PREFLIGHT_HEADER, "waist preflight")
    seen: set[tuple[str, str]] = set()
    for cells in rows:
        key = (cells[0].strip(), cells[1].strip())
        if key not in WAIST_PREFLIGHT_KEYS or key in seen:
            raise StructuralError(f"unexpected or duplicate preflight row: {key}")
        seen.add(key)
        p1 = _schema_int(cells[3], f"preflight parent run1 {key}")
        p2 = _schema_int(cells[4], f"preflight parent run2 {key}")
        c1 = _schema_int(cells[5], f"preflight child run1 {key}")
        c2 = _schema_int(cells[6], f"preflight child run2 {key}")
        if p1 != p2 or c1 != c2:
            raise StructuralError(f"preflight two-run mismatch for {key}")
        delta = _schema_int(cells[7], f"preflight delta {key}")
        if delta != c1 - p1:
            raise StructuralError(f"preflight delta mismatch for {key}")
        relative = _schema_percent(cells[8], f"preflight relative {key}")
        expected_relative = f"{(delta / p1 * 100.0):+.4f}%"
        if relative != expected_relative:
            raise StructuralError(f"preflight relative mismatch for {key}")
        psha = _schema_sha(cells[9], f"preflight parent sha {key}")
        csha = _schema_sha(cells[10], f"preflight child sha {key}")
        if psha != csha:
            raise StructuralError(f"preflight output hash mismatch for {key}")
    if seen != WAIST_PREFLIGHT_KEYS:
        raise StructuralError("preflight rows are incomplete")


def check_waist_range_schema_arms() -> int:
    benchmark = (ROOT / "BENCHMARKS.md").read_text(encoding="utf-8")
    profile = (ROOT / "docs" / "PROFILE_STRUCTURAL.md").read_text(encoding="utf-8")
    validate_profile_attribution_text(profile)
    positive()
    validate_waist_range_benchmark_text(benchmark)
    positive()
    faults = 0

    def mutate_replace(source: str, old: str, new: str, label: str) -> str:
        if source.count(old) < 1:
            raise StructuralError(f"synthetic schema mutation missing anchor: {label}")
        return source.replace(old, new, 1)

    # Wrong total in profile totals: ratio and delta become inconsistent.
    bad = mutate_replace(profile, "| `safe sort_map` | safe | 200000 | 212541250 |", "| `safe sort_map` | safe | 200000 | 212551250 |", "wrong total")
    faults += expect_fault("profile wrong total", validate_profile_attribution_text, bad)
    # Wrong ratio in profile totals.
    bad = mutate_replace(profile, "| 90662532 | 99.64% |", "| 90662532 | 99.63% |", "wrong share")
    faults += expect_fault("profile wrong share", validate_profile_attribution_text, bad)
    bad = mutate_replace(profile, "2.6297x | 148282785", "2.6300x | 148282785", "wrong ratio")
    faults += expect_fault("profile wrong ratio", validate_profile_attribution_text, bad)
    # Missing totals row.
    bad = mutate_replace(profile, "| `raw sort_map` | raw | 200000 | 63530815 | 64755648 | 0.9811x | -1224833 |\n", "", "missing row")
    faults += expect_fault("profile missing row", validate_profile_attribution_text, bad)
    # Wrong delta in totals.
    bad = mutate_replace(profile, "| 121804430 | 80057934 |", "| 121804431 | 80057934 |", "wrong delta")
    faults += expect_fault("profile wrong delta", validate_profile_attribution_text, bad)
    # Hash mismatch in parity table.
    bad = mutate_replace(profile, "`5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |", "`5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2cf` |", "hash mismatch")
    faults += expect_fault("profile hash mismatch", validate_profile_attribution_text, bad)

    # Benchmark fixed-point hash mismatch.
    fp_row = "| clif_A sha256 | clif_B sha256 | clif_C sha256 | seed sha256 |\n|---|---|---|---|\n| `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` | `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` |"
    bad = mutate_replace(benchmark, fp_row, fp_row[:-2] + "8` |", "benchmark hash mismatch")
    faults += expect_fault("benchmark fixed-point hash mismatch", validate_waist_range_benchmark_text, bad)
    # Benchmark preflight wrong total/delta/missing row.
    bad = mutate_replace(benchmark, "| sort_map | safe | 200,000 i64 elements | 171,620,361 |", "| sort_map | safe | 200,000 i64 elements | 171,620,362 |", "preflight wrong total")
    faults += expect_fault("preflight wrong total", validate_waist_range_benchmark_text, bad)
    bad = mutate_replace(benchmark, "| 171,620,361 | 171,620,361 | 171,620,091 | 171,620,091 | -270 |", "| 171,620,361 | 171,620,361 | 171,620,091 | 171,620,091 | -271 |", "preflight wrong delta")
    faults += expect_fault("preflight wrong delta", validate_waist_range_benchmark_text, bad)
    bad = mutate_replace(benchmark, "| dir_walk | safe | 1024 generated files | 1,458,809 | 1,458,809 | 1,458,649 | 1,458,649 | -160 | -0.0110% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |\n", "", "preflight missing row")
    faults += expect_fault("preflight missing row", validate_waist_range_benchmark_text, bad)
    # Benchmark preflight hash mismatch.
    bad = mutate_replace(benchmark, "| 1,458,809 | 1,458,809 | 1,458,649 | 1,458,649 | -160 | -0.0110% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |", "| 1,458,809 | 1,458,809 | 1,458,649 | 1,458,649 | -160 | -0.0110% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633e` |", "preflight hash mismatch")
    faults += expect_fault("preflight hash mismatch", validate_waist_range_benchmark_text, bad)
    return faults


def check_benchmark_text(text: str) -> None:
    lines = text.splitlines()
    for heading in ("# Talma benchmarks", "## Compiler", "## Workloads"):
        if heading not in lines:
            raise StructuralError(f"benchmark record missing heading: {heading}")
    for section in ("compiler", "workloads"):
        start = f"<!-- benchmark-section:{section} -->"
        end = f"<!-- endbenchmark-section:{section} -->"
        if start not in text or end not in text:
            raise StructuralError(f"benchmark record missing marked {section} section")
        body = text.split(start, 1)[1].split(end, 1)[0]
        try:
            validate_section(section, body)
        except ValueError as exc:
            raise StructuralError(str(exc)) from exc
    maintenance_start = "<!-- benchmark-section:maintenance -->"
    maintenance_end = "<!-- endbenchmark-section:maintenance -->"
    start_count = text.count(maintenance_start)
    end_count = text.count(maintenance_end)
    if start_count or end_count:
        if start_count != 1 or end_count != 1:
            raise StructuralError("maintenance benchmark section markers must occur once")
        if text.find(maintenance_start) > text.find(maintenance_end):
            raise StructuralError("maintenance benchmark section markers are reversed")
        if sum(line.strip() == "## Maintenance" for line in lines) != 1:
            raise StructuralError("maintenance heading must occur exactly once in the root record")
        body = text.split(maintenance_start, 1)[1].split(maintenance_end, 1)[0]
        try:
            validate_section("maintenance", body)
        except ValueError as exc:
            raise StructuralError(str(exc)) from exc
        validate_maintenance_schema(body)
    elif "## Maintenance" in lines:
        raise StructuralError("benchmark record has an unmarked Maintenance section")
    rows = [line for line in lines if line.startswith("|")]
    if not any("seed" in row and "sha256" in row for row in rows):
        raise StructuralError("benchmark seed row is missing")
    if not any(
        ("self-compile median" in row.lower())
        or ("benchmark" in row.lower() and ("identity" in row.lower() or "measured" in row.lower()))
        for row in rows
    ):
        raise StructuralError("benchmark result row is missing")
    for row in rows:
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        if not cells:
            continue
        if cells[0] == "timing_threshold":
            raise StructuralError("benchmark record contains a timing threshold field")
        if re.fullmatch(r"[TS]-W[1-5]", cells[0]):
            if len(cells) < 4 or cells[1] not in ("-", "ahead", "parity", "behind"):
                raise StructuralError(f"benchmark product outcome is invalid or marked met: {cells[0]}")
            if cells[3] == "met" or not (
                cells[3] in ("not met", "semi-met", "beat both")
                or cells[3] == "semi-met (provisional pending a quiet-host confirmation)"
            ):
                raise StructuralError(f"benchmark C-reference outcome is invalid or marked met: {cells[0]}")
    validate_waist_range_benchmark_text(text)


def check_benchmark(root: Path = ROOT) -> None:
    text = (root / "BENCHMARKS.md").read_text(encoding="utf-8")
    check_benchmark_text(text)
    check_workload_schema_text(text)


WORKLOAD_SIZES = {
    "literal_search": (16_000_000, 64_000_000, 256_000_000),
    "dir_walk": (1024, 4096, 16384),
    "json_filter": (100_000, 400_000, 1_600_000),
    "expr_interp": (500_000, 2_000_000, 8_000_000),
    "sort_map": (200_000, 800_000, 3_200_000),
}
WORKLOAD_AT_A_GLANCE_HEADER = [
    "workload", "largest size", "Talma med (s)", "C-O0 med (s)",
    "C-O2 gcc med (s)", "C-O2 clang med (s)", "Rust med (s)",
    "T/C-O0", "T/C-O2 gcc", "T/C-O2 clang", "T/Rust", "output equality",
]
WORKLOAD_RESULTS_HEADER = [
    "size", "Talma min", "Talma med", "Talma max", "Talma var",
    "C-O0 min", "C-O0 med", "C-O0 max", "C-O0 var",
    "C-O2 gcc min", "C-O2 gcc med", "C-O2 gcc max", "C-O2 gcc var",
    "C-O2 clang min", "C-O2 clang med", "C-O2 clang max", "C-O2 clang var",
    "Rust min", "Rust med", "Rust max", "Rust var",
    "T/C-O0", "T/C-O2 gcc", "T/C-O2 clang", "T/Rust",
]
WORKLOAD_TRIALS_HEADER = [
    "workload", "size", "implementation", "trials (s)", "min (s)",
    "median (s)", "max (s)", "population variance (s^2)",
]
WORKLOAD_PEAK_RSS_HEADER = [
    "workload", "size", "Talma (KiB)", "Talma-parent (KiB)", "C-O0 (KiB)",
    "C-O2 gcc (KiB)", "C-O2 clang (KiB)", "Rust (KiB)",
]
RECOGNIZER_FIRES_HEADER = [
    "workload", "tw3-static-app", "tw3-static-expect", "store.i8x16",
    "vconst.i8x16", "splat.i8x16", "iadd.i8x16",
]
WORKLOAD_BINARY_SIZES_HEADER = [
    "workload", "raw parent bytes", "raw child bytes", "raw delta bytes",
    "safe parent bytes", "safe child bytes", "safe delta bytes",
]
SAFE_PEER_CONDITIONS_KEYS = (
    "collections root", "collections tree sha256", "safe Talma include roots",
    "safe Rust flags", "safe output equality", "profile contract",
)
SAFE_SOURCE_IDENTITY_HEADER = ["workload", "language", "source", "sha256"]
SAFE_AT_A_GLANCE_HEADER = [
    "workload", "largest size", "Safe Talma med (s)", "Safe Rust med (s)",
    "gcc C-O2 med (s)", "clang C-O2 med (s)", "T/gcc", "T/clang",
    "T/Safe-Rust", "Safe Talma/raw Talma", "Safe Rust/raw Rust",
    "output equality",
]
SAFE_RESULTS_HEADER = [
    "size", "Safe Talma min", "Safe Talma med", "Safe Talma max", "Safe Talma var",
    "Safe Rust min", "Safe Rust med", "Safe Rust max", "Safe Rust var",
    "T/C-O2 gcc", "T/C-O2 clang", "T/Safe-Rust",
    "Safe Talma/raw Talma", "Safe Rust/raw Rust",
]
SAFE_PEAK_RSS_HEADER = [
    "workload", "size", "Safe Talma (KiB)", "Safe Rust (KiB)", "C-O0 (KiB)",
    "C-O2 gcc (KiB)", "C-O2 clang (KiB)", "raw Talma (KiB)", "raw Rust (KiB)",
]
GOAL_OUTCOMES_HEADER = [
    "target", "product outcome (safe Talma vs safe Rust)",
    "safe Talma/safe Rust", "C-reference rule (secondary: gcc/clang/Rust)",
    "profile", "workload and largest size",
    "Talma median (s)", "C-O2 gcc med (s)", "C-O2 clang med (s)",
    "Rust peer median (s)", "T/C-O2 gcc", "T/C-O2 clang", "T/Rust",
    "safety tax",
]
PARENT_CHILD_HEADER = [
    "workload", "size", "parent median (s)", "child median (s)",
    "delta (s)", "relative", "parent output sha256", "child output sha256",
]


def _section_body(text: str, section: str) -> str:
    start = f"<!-- benchmark-section:{section} -->"
    end = f"<!-- endbenchmark-section:{section} -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise StructuralError(f"benchmark record missing marked {section} section")
    return text.split(start, 1)[1].split(end, 1)[0]


def _markdown_table(body: str, header: list[str], label: str) -> list[list[str]]:
    lines = body.splitlines()
    matches = [
        index for index, line in enumerate(lines)
        if line.startswith("|") and ledger_cells(line) == header
    ]
    if len(matches) != 1:
        raise StructuralError(f"workload table is missing or repeated: {label}")
    rows = []
    for line in lines[matches[0] + 1:]:
        if not line.startswith("|"):
            break
        cells = ledger_cells(line)
        if len(cells) != len(header) or any(cell == "" for cell in cells):
            raise StructuralError(f"malformed {label} row: {line}")
        if all(set(cell) <= set("-: ") for cell in cells):
            continue
        rows.append(cells)
    return rows


def _workload_subsection_in(area: str, name: str) -> str:
    marker = f"### {name}\n"
    if area.count(marker) != 1:
        raise StructuralError(f"workload results section is missing or repeated: {name}")
    rest = area.split(marker, 1)[1]
    next_heading = re.search(r"^(?:## |### )", rest, re.M)
    return rest[:next_heading.start()] if next_heading else rest


def _workload_subsection(body: str, name: str) -> str:
    area = _heading_section(body, "Results per workload")
    return _workload_subsection_in(area, name)


def _heading_section(body: str, heading: str) -> str:
    marker = f"## {heading}"
    lines = body.splitlines()
    matches = [i for i, line in enumerate(lines) if line == marker]
    if len(matches) != 1:
        raise StructuralError(f"section heading is missing or repeated: {heading}")
    start = matches[0] + 1
    end = len(lines)
    for i in range(start, len(lines)):
        if lines[i].startswith("## "):
            end = i
            break
    return "\n".join(lines[start:end])


def _parse_safe_trials(section: str) -> None:
    trials = _markdown_table(section, WORKLOAD_TRIALS_HEADER, "Safe timed trials")
    keys = {(row[0], row[1], row[2]) for row in trials}
    expected = {
        (name, str(size), impl)
        for name, sizes in WORKLOAD_SIZES.items()
        for size in sizes
        for impl in ("talma-safe", "rust-safe")
    }
    if keys != expected:
        raise StructuralError(
            f"safe timed trials rows disagree: missing={sorted(expected - keys)[:3]} extra={sorted(keys - expected)[:3]}"
        )
    for row in trials:
        raw_trials = [value.strip() for value in row[3].split(",")]
        if len(raw_trials) != 9:
            raise StructuralError(f"safe timed trial {row[:3]} must have nine trials")
        try:
            values = [float(value) for value in raw_trials]
            min_v = float(row[4]); med_v = float(row[5]); max_v = float(row[6])
            var_v = float(row[7])
        except ValueError as exc:
            raise StructuralError(f"safe timed trial {row[:3]} has non-numeric value") from exc
        if not (
            abs(min(values) - min_v) <= 5.1e-7
            and abs(statistics.median(values) - med_v) <= 5.1e-7
            and abs(max(values) - max_v) <= 5.1e-7
            and math.isclose(statistics.pvariance(values), var_v, rel_tol=5e-4, abs_tol=1e-12)
        ):
            raise StructuralError(f"safe timed trial {row[:3]} statistics are inconsistent")


def _goal_number(value: str, label: str) -> float:
    raw = value.strip()
    if not re.fullmatch(r"\d+(?:\.\d+)?", raw):
        raise StructuralError(f"{label} is not a positive decimal number: {value}")
    number = float(raw)
    if not math.isfinite(number) or number <= 0.0:
        raise StructuralError(f"{label} must be positive: {value}")
    return number


def _goal_close(recorded: float, expected: float, label: str) -> None:
    if not math.isclose(recorded, expected, rel_tol=0.0, abs_tol=5.1e-7):
        raise StructuralError(
            f"{label} is inconsistent with the recorded median: "
            f"{recorded} vs {expected}"
        )


def _goal_ratio(value: str, label: str) -> str:
    if not re.fullmatch(r"\d+\.\d{2}x", value.strip()):
        raise StructuralError(f"{label} is not a two-decimal ratio: {value}")
    return value.strip()


def _goal_ratio_matches(value: str, expected: float, label: str) -> None:
    if _goal_ratio(value, label) != f"{expected:.2f}x":
        raise StructuralError(
            f"{label} is inconsistent with the recorded medians: "
            f"{value} vs {expected:.2f}x"
        )


def _reported_ratio(value: float) -> float:
    return float(f"{value:.2f}")


def _declared_parity_band(text: str) -> float | None:
    """Return the declared ratio parity band, or None when none is declared."""
    body = _section_body(text, "workloads")
    condition_rows = _markdown_table(
        _heading_section(body, "Conditions"), ["item", "value"], "Conditions"
    )
    conditions = {name: value for name, value in condition_rows}
    if any(name == "parity band" for name, _ in condition_rows):
        names = [name for name, _ in condition_rows]
        if len(names) != len(set(names)):
            raise StructuralError("duplicate workload condition: parity band")
    if "parity band" not in conditions:
        return None
    conditions_index = body.index("## Conditions")
    if "## Goal outcomes" in body and body.index("## Goal outcomes") < conditions_index:
        raise StructuralError("parity band must be declared before measurement and Goal outcomes")
    match = re.fullmatch(r"±\s*(\d+(?:\.\d+)?)", conditions["parity band"].strip())
    if not match:
        raise StructuralError("parity band must be declared as ±<ratio>")
    band = float(match.group(1))
    if not (0.0 <= band < 1.0):
        raise StructuralError("parity band must be at least 0 and below 1.0")
    return band


def _product_outcome(talma: float, peer: float, parity_band: float | None = None) -> str:
    if parity_band is not None and abs(talma / peer - 1.0) <= parity_band:
        return "parity"
    if talma < peer:
        return "ahead"
    if talma > peer:
        return "behind"
    raise StructuralError("equal safe product medians require a declared parity band")


def _four_way_outcome(talma: float, gcc: float, clang: float, peer: float) -> str:
    gcc_ratio = _reported_ratio(talma / gcc)
    clang_ratio = _reported_ratio(talma / clang)
    peer_ratio = _reported_ratio(talma / peer)
    if gcc_ratio < 1.0 and clang_ratio < 1.0:
        if peer_ratio < 1.0:
            return "beat both"
        return "semi-met"
    return "not met"


def _glance_medians(text: str) -> tuple[dict[str, dict[str, object]], dict[str, dict[str, object]]]:
    body = _section_body(text, "workloads")
    raw_rows = _markdown_table(
        _heading_section(body, "At a glance"), WORKLOAD_AT_A_GLANCE_HEADER, "At a glance"
    )
    raw: dict[str, dict[str, object]] = {}
    for row in raw_rows:
        name = row[0]
        if name in raw:
            raise StructuralError(f"duplicate At a glance workload: {name}")
        size_match = re.fullmatch(r"(\d+) \(([^()]*)\)", row[1].strip())
        if not size_match:
            raise StructuralError(f"At a glance largest size is malformed: {name}")
        talma = _goal_number(row[2], f"At a glance {name} Talma median")
        c0 = _goal_number(row[3], f"At a glance {name} C-O0 median")
        c2 = _goal_number(row[4], f"At a glance {name} C-O2 gcc median")
        clang = _goal_number(row[5], f"At a glance {name} C-O2 clang median")
        rust = _goal_number(row[6], f"At a glance {name} Rust median")
        for index, (label, value) in enumerate(
            (("T/C-O0", talma / c0), ("T/C-O2 gcc", talma / c2),
             ("T/C-O2 clang", talma / clang), ("T/Rust", talma / rust)),
            start=7,
        ):
            _goal_ratio_matches(row[index], value, f"At a glance {name} {label}")
        if "byte-equal" not in row[11]:
            raise StructuralError(f"At a glance {name} output equality is malformed")
        raw[name] = {
            "size": int(size_match.group(1)),
            "unit": size_match.group(2),
            "talma": talma,
            "c0": c0,
            "gcc": c2,
            "clang": clang,
            "rust": rust,
        }
    safe_rows = _markdown_table(
        _heading_section(body, "Safe at a glance"), SAFE_AT_A_GLANCE_HEADER, "Safe at a glance"
    )
    safe: dict[str, dict[str, object]] = {}
    for row in safe_rows:
        name = row[0]
        if name in safe:
            raise StructuralError(f"duplicate Safe at a glance workload: {name}")
        if name not in raw:
            raise StructuralError(f"Safe at a glance workload missing from raw glance: {name}")
        st = _goal_number(row[2], f"Safe at a glance {name} Talma median")
        sr = _goal_number(row[3], f"Safe at a glance {name} Safe Rust median")
        gcc = _goal_number(row[4], f"Safe at a glance {name} gcc median")
        clang = _goal_number(row[5], f"Safe at a glance {name} clang median")
        rawt = float(raw[name]["talma"])
        rawr = float(raw[name]["rust"])
        for index, (label, value) in enumerate(
            (("T/gcc", st / gcc), ("T/clang", st / clang),
             ("T/Safe-Rust", st / sr), ("Safe Talma/raw Talma", st / rawt),
             ("Safe Rust/raw Rust", sr / rawr)),
            start=6,
        ):
            _goal_ratio_matches(row[index], value, f"Safe at a glance {name} {label}")
        if "byte-equal" not in row[11]:
            raise StructuralError(f"Safe at a glance {name} output equality is malformed")
        safe[name] = {
            "talma": st,
            "rust": sr,
            "gcc": gcc,
            "clang": clang,
        }
    if set(raw) != set(WORKLOAD_SIZES) or set(safe) != set(WORKLOAD_SIZES):
        raise StructuralError("At a glance workload rows are incomplete")
    return raw, safe


def validate_goal_outcomes_text(text: str) -> None:
    raw, safe = _glance_medians(text)
    parity_band = _declared_parity_band(text)
    goal_body = _heading_section(text, "Goal outcomes")
    rows = _markdown_table(goal_body, GOAL_OUTCOMES_HEADER, "Goal outcomes")
    workload_order = list(WORKLOAD_SIZES)
    expected_targets: dict[str, tuple[str, str]] = {}
    for index, name in enumerate(workload_order, start=1):
        expected_targets[f"T-W{index}"] = ("raw", name)
        expected_targets[f"S-W{index}"] = ("safe", name)
    seen: set[str] = set()
    for row in rows:
        target, product_outcome, product_ratio, c_reference = row[:4]
        profile, workload_cell = row[4:6]
        if target not in expected_targets:
            raise StructuralError(f"unexpected Goal outcomes target: {target}")
        if target in seen:
            raise StructuralError(f"duplicate Goal outcomes target: {target}")
        seen.add(target)
        expected_profile, name = expected_targets[target]
        if profile != expected_profile:
            raise StructuralError(f"Goal outcomes {target} profile mismatch: {profile}")
        expected_size = int(raw[name]["size"])
        size_match = re.match(rf"^{re.escape(name)},\s*(\d+)(?:\s|$)", workload_cell.strip())
        if not size_match or int(size_match.group(1)) != expected_size:
            raise StructuralError(f"Goal outcomes {target} workload or size is malformed: {workload_cell}")
        talma_cell = _goal_number(row[6], f"Goal outcomes {target} Talma median")
        gcc_cell = _goal_number(row[7], f"Goal outcomes {target} C-O2 gcc median")
        clang_cell = _goal_number(row[8], f"Goal outcomes {target} C-O2 clang median")
        peer_match = re.fullmatch(
            r"([0-9]+(?:\.[0-9]+)?) \((raw|safe) Rust\)", row[9].strip()
        )
        if not peer_match:
            raise StructuralError(f"Goal outcomes {target} Rust peer median is malformed: {row[9]}")
        peer_cell = _goal_number(peer_match.group(1), f"Goal outcomes {target} Rust peer median")
        if expected_profile == "raw":
            m = raw[name]
            expected_peer = float(m["rust"])
            expected_talma = float(m["talma"])
            expected_gcc = float(m["gcc"])
            expected_clang = float(m["clang"])
            if peer_match.group(2) != "raw":
                raise StructuralError(f"Goal outcomes {target} peer label must be raw Rust")
            if product_outcome != "-" or product_ratio != "-":
                raise StructuralError(
                    f"Goal outcomes {target} raw profile must use '-' for product comparator columns"
                )
            if row[13].strip() != "-":
                raise StructuralError(f"Goal outcomes {target} raw safety tax must be '-'")
        else:
            m = safe[name]
            r = raw[name]
            expected_peer = float(m["rust"])
            expected_talma = float(m["talma"])
            expected_gcc = float(m["gcc"])
            expected_clang = float(m["clang"])
            if peer_match.group(2) != "safe":
                raise StructuralError(f"Goal outcomes {target} peer label must be safe Rust")
            expected_product = _product_outcome(
                expected_talma, expected_peer, parity_band
            )
            if product_outcome != expected_product:
                raise StructuralError(
                    f"Goal outcomes {target} product outcome {product_outcome!r} "
                    f"disagrees with derived {expected_product!r}"
                )
            _goal_ratio_matches(
                product_ratio, expected_talma / expected_peer,
                f"Goal outcomes {target} safe Talma/safe Rust",
            )
            expected_tax = (
                f"Safe Talma/raw Talma {expected_talma / float(r['talma']):.2f}x; "
                f"Safe Rust/raw Rust {expected_peer / float(r['rust']):.2f}x"
            )
            if row[13].strip() != expected_tax:
                raise StructuralError(
                    f"Goal outcomes {target} safety tax is inconsistent: "
                    f"{row[13]} vs {expected_tax}"
                )
        _goal_close(talma_cell, expected_talma, f"Goal outcomes {target} Talma median")
        _goal_close(gcc_cell, expected_gcc, f"Goal outcomes {target} C-O2 gcc median")
        _goal_close(clang_cell, expected_clang, f"Goal outcomes {target} C-O2 clang median")
        _goal_close(peer_cell, expected_peer, f"Goal outcomes {target} Rust peer median")
        _goal_ratio_matches(row[10], expected_talma / expected_gcc, f"Goal outcomes {target} T/C-O2 gcc")
        _goal_ratio_matches(row[11], expected_talma / expected_clang, f"Goal outcomes {target} T/C-O2 clang")
        _goal_ratio_matches(row[12], expected_talma / expected_peer, f"Goal outcomes {target} T/Rust")
        derived = _four_way_outcome(expected_talma, expected_gcc, expected_clang, expected_peer)
        expected_reference = derived
        if c_reference != expected_reference:
            raise StructuralError(
                f"Goal outcomes {target} C-reference outcome {c_reference!r} "
                f"disagrees with derived {expected_reference!r}"
            )
    if seen != set(expected_targets):
        raise StructuralError(
            f"Goal outcomes targets are incomplete: {sorted(set(expected_targets) - seen)}"
        )


def validate_parent_child_deltas(body: str) -> None:
    rows = _markdown_table(
        _heading_section(body, "Parent-versus-child"),
        PARENT_CHILD_HEADER,
        "Parent-versus-child",
    )
    expected = {
        (name, str(size))
        for name, sizes in WORKLOAD_SIZES.items()
        for size in sizes
    }
    seen: set[tuple[str, str]] = set()
    for row in rows:
        key = (row[0], row[1])
        if key not in expected:
            raise StructuralError(f"unexpected Parent-versus-child row: {key}")
        if key in seen:
            raise StructuralError(f"duplicate Parent-versus-child row: {key}")
        seen.add(key)
        parent_value = _goal_number(row[2], f"Parent-versus-child {key} parent median")
        child_value = _goal_number(row[3], f"Parent-versus-child {key} child median")
        delta_match = re.fullmatch(r"[+-]?\d+\.\d+", row[4].strip())
        if not delta_match:
            raise StructuralError(f"Parent-versus-child {key} delta is malformed: {row[4]}")
        delta = float(row[4])
        expected_delta = child_value - parent_value
        if not math.isclose(delta, expected_delta, rel_tol=0.0, abs_tol=1.1e-6):
            raise StructuralError(f"Parent-versus-child {key} delta arithmetic mismatch")
        relative_match = re.fullmatch(r"([+-]?(?:\d+(?:\.\d*)?|\.\d+))%", row[5].strip())
        if not relative_match:
            raise StructuralError(f"Parent-versus-child {key} relative is malformed: {row[5]}")
        relative = float(relative_match.group(1))
        expected_relative = expected_delta / parent_value * 100.0 if parent_value else 0.0
        if not math.isclose(relative, expected_relative, rel_tol=0.0, abs_tol=0.011):
            raise StructuralError(f"Parent-versus-child {key} relative arithmetic mismatch")
        parent_hash = row[6].strip().strip("`")
        child_hash = row[7].strip().strip("`")
        if not re.fullmatch(r"[0-9a-f]{64}", parent_hash) or not re.fullmatch(r"[0-9a-f]{64}", child_hash):
            raise StructuralError(f"Parent-versus-child {key} output sha256 is malformed")
        if parent_hash != child_hash:
            raise StructuralError(f"Parent-versus-child {key} output sha256 mismatch")
    if seen != expected:
        raise StructuralError(
            f"Parent-versus-child rows are incomplete: {sorted(expected - seen)[:3]}"
        )


def check_workload_schema_text(text: str) -> None:
    body = _section_body(text, "workloads")
    condition_rows = _markdown_table(
        _heading_section(body, "Conditions"), ["item", "value"], "Conditions"
    )
    conditions = {name: value for name, value in condition_rows}
    for name in (
        "clang", "host loadavg", "cpu frequency", "C flags", "clang flags",
        "collections root", "collections tree sha256",
    ):
        if name not in conditions or not conditions[name].strip():
            raise StructuralError(f"workload record missing clang schema condition: {name}")

    if "parent seed" in conditions:
        binary_rows = _markdown_table(
            _heading_section(body, "Binary sizes"),
            WORKLOAD_BINARY_SIZES_HEADER,
            "Binary sizes",
        )
        seen_binary: set[str] = set()
        for row in binary_rows:
            name = row[0]
            if name not in WORKLOAD_SIZES:
                raise StructuralError(f"unexpected Binary sizes workload: {name}")
            if name in seen_binary:
                raise StructuralError(f"duplicate Binary sizes workload: {name}")
            seen_binary.add(name)
            raw_parent, raw_child, raw_delta, safe_parent, safe_child, safe_delta = row[1:]
            for label, value in (
                ("raw parent bytes", raw_parent),
                ("raw child bytes", raw_child),
                ("safe parent bytes", safe_parent),
                ("safe child bytes", safe_child),
            ):
                if not re.fullmatch(r"\d+", value):
                    raise StructuralError(
                        f"Binary sizes {name} {label} is not a nonnegative integer: {value}"
                    )
            for label, value in (
                ("raw delta bytes", raw_delta),
                ("safe delta bytes", safe_delta),
            ):
                if not re.fullmatch(r"[+-]?\d+", value):
                    raise StructuralError(
                        f"Binary sizes {name} {label} is not an integer: {value}"
                    )
            if int(raw_delta) != int(raw_child) - int(raw_parent):
                raise StructuralError(
                    f"Binary sizes {name} raw delta arithmetic mismatch"
                )
            if int(safe_delta) != int(safe_child) - int(safe_parent):
                raise StructuralError(
                    f"Binary sizes {name} safe delta arithmetic mismatch"
                )
        if seen_binary != set(WORKLOAD_SIZES):
            raise StructuralError(
                "Binary sizes workload rows are incomplete: "
                f"{sorted(set(WORKLOAD_SIZES) - seen_binary)}"
            )

    glance = _markdown_table(
        _heading_section(body, "At a glance"), WORKLOAD_AT_A_GLANCE_HEADER, "At a glance"
    )
    glance_workloads = {row[0] for row in glance}
    if glance_workloads != set(WORKLOAD_SIZES):
        raise StructuralError(
            f"At a glance workload rows are incomplete: {sorted(set(WORKLOAD_SIZES) - glance_workloads)}"
        )

    for name, sizes in WORKLOAD_SIZES.items():
        results = _markdown_table(
            _workload_subsection(body, name), WORKLOAD_RESULTS_HEADER, f"Results {name}"
        )
        sizes_seen = {row[0] for row in results}
        expected_sizes = {str(size) for size in sizes}
        if sizes_seen != expected_sizes:
            raise StructuralError(
                f"Results {name} sizes disagree: missing={sorted(expected_sizes - sizes_seen)}"
            )

    trials = _markdown_table(
        _heading_section(body, "Timed trials"), WORKLOAD_TRIALS_HEADER, "Timed trials"
    )
    trial_keys = {(row[0], row[1], row[2]) for row in trials}
    expected_trial_keys = {
        (name, str(size), implementation)
        for name, sizes in WORKLOAD_SIZES.items()
        for size in sizes
        for implementation in ("talma", "talma-parent", "c0", "c2", "clang", "rust")
    }
    missing_trials = expected_trial_keys - trial_keys
    if missing_trials:
        raise StructuralError(f"workload timed trials missing clang-inclusive rows: {sorted(missing_trials)[:3]}")
    if ("empty-process floor", "control", "control") not in trial_keys:
        raise StructuralError("workload timed trials missing empty-process floor")

    recognizer_rows = _markdown_table(
        _heading_section(body, "Recognizer fires"), RECOGNIZER_FIRES_HEADER, "Recognizer fires"
    )
    if not recognizer_rows:
        raise StructuralError("recognizer fires table has no workload rows")
    seen_recognizers: set[str] = set()
    for row in recognizer_rows:
        name = row[0]
        if name not in WORKLOAD_SIZES:
            raise StructuralError(f"unexpected recognizer fires workload: {name}")
        if name in seen_recognizers:
            raise StructuralError(f"duplicate recognizer fires workload: {name}")
        seen_recognizers.add(name)
        for column, value in zip(RECOGNIZER_FIRES_HEADER[1:], row[1:]):
            if not re.fullmatch(r"\d+", value):
                raise StructuralError(
                    f"recognizer fires count {name}/{column} is not a nonnegative integer: {value}"
                )
    if seen_recognizers != set(WORKLOAD_SIZES):
        raise StructuralError(
            "recognizer fires workload rows are incomplete: "
            f"{sorted(set(WORKLOAD_SIZES) - seen_recognizers)}"
        )

    rss_rows = _markdown_table(
        _heading_section(body, "Peak RSS"), WORKLOAD_PEAK_RSS_HEADER, "Peak RSS"
    )
    if {row[0] for row in rss_rows} != set(WORKLOAD_SIZES):
        raise StructuralError("Peak RSS workload rows are incomplete")
    for row in rss_rows:
        if not re.fullmatch(r"\d+", row[5]):
            raise StructuralError(f"Peak RSS C-O2 clang value is not an integer: {row[0]}")

    if body.count("## Safe peers") != 1:
        raise StructuralError("workload record missing Safe peers area")
    safe_conditions = _markdown_table(
        _heading_section(body, "Safe peer conditions"), ["item", "value"], "Safe peer conditions"
    )
    safe_map = {name: value for name, value in safe_conditions}
    for key in SAFE_PEER_CONDITIONS_KEYS:
        if key not in safe_map or not safe_map[key].strip():
            raise StructuralError(f"workload record missing safe peer condition: {key}")
    if not re.fullmatch(r"[0-9a-f]{64}", safe_map["collections tree sha256"].strip("`")):
        raise StructuralError("safe peer collections tree sha256 is malformed")
    if "-I" not in safe_map["safe Talma include roots"]:
        raise StructuralError("safe Talma include roots condition is malformed")
    if "-O" not in safe_map["safe Rust flags"]:
        raise StructuralError("safe Rust flags condition is malformed")
    if "byte-equal" not in safe_map["safe output equality"] or not (
        "seven-way" in safe_map["safe output equality"]
        or "eight-way" in safe_map["safe output equality"]
    ):
        raise StructuralError("safe output equality condition is malformed")
    contract = safe_map["profile contract"]
    if not (
        "raw profile" in contract
        and "compiler diagnostic" in contract
        and "safe profile" in contract
        and "product target" in contract
    ):
        raise StructuralError("safe profile contract condition is malformed")

    safe_source_rows = _markdown_table(
        _heading_section(body, "Safe source identity"),
        SAFE_SOURCE_IDENTITY_HEADER, "Safe source identity",
    )
    expected_safe_sources = {
        (name, language): path
        for name in WORKLOAD_SIZES
        for language, path in (
            ("talma-safe", f"benchmarks/workloads/{name}/safe/{name}.talma"),
            ("rust-safe", f"benchmarks/workloads/{name}/safe/{name}.rs"),
            ("c-shared", f"benchmarks/workloads/{name}/{name}.c"),
        )
    }
    seen_safe_sources: set[tuple[str, str]] = set()
    for name, language, source, sha_value in safe_source_rows:
        key = (name, language)
        if key not in expected_safe_sources:
            raise StructuralError(f"unexpected safe source identity row: {key}")
        if key in seen_safe_sources:
            raise StructuralError(f"duplicate safe source identity row: {key}")
        seen_safe_sources.add(key)
        if source.strip("`") != expected_safe_sources[key]:
            raise StructuralError(f"safe source identity path is unexpected: {key}")
        if not re.fullmatch(r"[0-9a-f]{64}", sha_value.strip("`")):
            raise StructuralError(f"safe source identity sha256 is malformed: {key}")
    if seen_safe_sources != set(expected_safe_sources):
        raise StructuralError(
            f"safe source identity rows are incomplete: {sorted(set(expected_safe_sources) - seen_safe_sources)[:3]}"
        )

    safe_glance = _markdown_table(
        _heading_section(body, "Safe at a glance"), SAFE_AT_A_GLANCE_HEADER, "Safe at a glance"
    )
    if {row[0] for row in safe_glance} != set(WORKLOAD_SIZES):
        raise StructuralError("Safe at a glance workload rows are incomplete")
    for row in safe_glance:
        for cell in row[2:6]:
            float(cell)
        for cell in row[6:11]:
            if not re.fullmatch(r"\d+\.\d{2}x", cell):
                raise StructuralError(f"Safe at a glance ratio is malformed: {row[0]}")
        if "byte-equal" not in row[11]:
            raise StructuralError(f"Safe at a glance output equality is malformed: {row[0]}")

    safe_results_area = _heading_section(body, "Safe results per workload")
    for name, sizes in WORKLOAD_SIZES.items():
        results = _markdown_table(
            _workload_subsection_in(safe_results_area, name),
            SAFE_RESULTS_HEADER, f"Safe results {name}",
        )
        if {row[0] for row in results} != {str(size) for size in sizes}:
            raise StructuralError(f"Safe results {name} sizes disagree")
        for row in results:
            for cell in row[1:9]:
                float(cell)
            for cell in row[9:]:
                if not re.fullmatch(r"\d+\.\d{2}x", cell):
                    raise StructuralError(f"Safe results {name} ratio is malformed")

    _parse_safe_trials(_heading_section(body, "Safe timed trials"))

    safe_rss_rows = _markdown_table(
        _heading_section(body, "Safe peak RSS"), SAFE_PEAK_RSS_HEADER, "Safe peak RSS"
    )
    if {row[0] for row in safe_rss_rows} != set(WORKLOAD_SIZES):
        raise StructuralError("Safe peak RSS workload rows are incomplete")
    for row in safe_rss_rows:
        for cell in row[2:]:
            if not re.fullmatch(r"\d+", cell):
                raise StructuralError(f"Safe peak RSS value is not an integer: {row[0]}")

    safe_rec_rows = _markdown_table(
        _heading_section(body, "Safe recognizer fires"),
        RECOGNIZER_FIRES_HEADER, "Safe recognizer fires",
    )
    if {row[0] for row in safe_rec_rows} != set(WORKLOAD_SIZES):
        raise StructuralError("Safe recognizer fires workload rows are incomplete")
    for row in safe_rec_rows:
        for column, value in zip(RECOGNIZER_FIRES_HEADER[1:], row[1:]):
            if not re.fullmatch(r"\d+", value):
                raise StructuralError(
                    f"safe recognizer fires count {row[0]}/{column} is not a nonnegative integer: {value}"
                )
    validate_goal_outcomes_text(text)
    validate_parent_child_deltas(body)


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


def check_waist_field_hoist_cleanup(text: str, label: str = "waist-field-hoist cleanup") -> None:
    for banned in ("wbsBiMemchr", "checked scan"):
        if banned in text:
            raise StructuralError(f"{label}: bounds.talma retains {banned}")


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
    validate_profile_attribution_text((root / "docs" / "PROFILE_STRUCTURAL.md").read_text(encoding="utf-8"))


def expect_fault(label: str, function, *args) -> int:
    try:
        function(*args)
    except (StructuralError, OSError, ValueError):
        return 1
    raise StructuralError(f"fault arm accepted: {label}")


def valid_layout_evidence(policy: dict) -> dict:
    return {
        "layout_method": policy["selected_method"],
        "layout_address_shift_bytes": policy["min_controlled_address_shift_bytes"],
        "layout_variants": 1,
        "layout_output_equality": True,
        "layout_instructions_note": "synthetic schema arm; no live measurement is claimed",
        "layout_wall_spread_percent": 0.0,
        "layout_cycles_spread_percent": 0.0,
        "layout_seed_delta_bytes": 0,
        "layout_text_delta_bytes": 0,
        "layout_instrument_limits": "synthetic validator input only",
    }


def check_benchmark_summary_arms() -> int:
    from benchmark_summary import write_section

    positive_path = SCRATCH / "benchmark-summary-positive.md"
    body = "## Compiler\n\n| metric | value |\n|---|---|\n| median | 1.0 |\n"
    write_section(positive_path, "compiler", body)
    if "## Compiler" not in positive_path.read_text(encoding="utf-8"):
        raise StructuralError("benchmark summary positive arm did not write Compiler")
    positive()
    faults = 0
    faults += expect_fault(
        "benchmark summary heading",
        write_section,
        SCRATCH / "benchmark-summary-heading.md",
        "compiler",
        "## Wrong heading\n\n| metric | value |\n|---|---|\n| median | 1.0 |\n",
    )
    faults += expect_fault(
        "benchmark summary row",
        write_section,
        SCRATCH / "benchmark-summary-row.md",
        "compiler",
        "## Compiler\n\n| metric | value |\n|---|---|\n| broken |\n",
    )
    return faults


def synthetic_maintenance_body() -> str:
    seed_sha = "a" * 64
    output_sha = "b" * 64
    lines = [
        "## Maintenance",
        "",
        "## Conditions",
        "",
        "| item | value |",
        "|---|---|",
        "| tier | child |",
        "| parent | parent |",
        f"| outcome | {MAINTENANCE_OUTCOME} |",
        f"| seed | `current/frozen.clif` (1 bytes, sha256 `{seed_sha}`) |",
        "| assembler | `assembler/target/release/talma_assembler` |",
        "| parent assembler | `parent/assembler/target/release/talma_assembler` |",
        f"| fixed point | {MAINTENANCE_FIXED_POINT}; sha256={seed_sha} |",
        f"| output parity | {MAINTENANCE_OUTPUT_PARITY} |",
        "| wall time | not measured; host limitation stated |",
        "| host limitation | synthetic host limitation |",
        "| sort_map/sift regression | absent |",
        "",
        "## Callgrind",
        "",
        "| " + " | ".join(MAINTENANCE_TOTAL_HEADER) + " |",
        "|---|---:|---:|---:|---:|---:|---|---|",
    ]
    rows = list(MAINTENANCE_LARGEST_SIZES.items()) + [("sort_map", 800_000)]
    for name, size in rows:
        lines.append(
            f"| {name} | {size} | 100 | 120 | 20 | 1.200000x | "
            f"`{output_sha}` | `{output_sha}` |"
        )
    lines += [
        "",
        "## sort_map sift",
        "",
        "| " + " | ".join(MAINTENANCE_SIFT_HEADER) + " |",
        "|---:|---:|---:|---:|",
        "| 800000 | 100 | 100 | 0 |",
        "| 3200000 | 100 | 100 | 0 |",
        "",
    ]
    return "\n".join(lines)


def check_maintenance_schema_arms() -> int:
    body = synthetic_maintenance_body()
    validate_maintenance_schema(body)
    positive()
    output_sha = "b" * 64
    total_row = "| literal_search | 256000000 | 100 | 120 | 20 | 1.200000x |"
    cases = [
        ("missing condition", body.replace("| tier | child |\n", "", 1)),
        ("duplicate condition", body.replace("| tier | child |\n", "| tier | child |\n| tier | child |\n", 1)),
        ("bad Ir delta", body.replace(total_row, total_row.replace("| 20 |", "| 21 |", 1), 1)),
        ("bad ratio", body.replace("1.200000x", "1.100000x", 1)),
        ("output hash mismatch", body.replace(
            f"`{output_sha}` | `{output_sha}` |",
            f"`{output_sha}` | `{'c' * 64}` |",
            1,
        )),
        ("missing Callgrind row", body.replace(
            "| literal_search | 256000000 | 100 | 120 | 20 | 1.200000x | "
            f"`{output_sha}` | `{output_sha}` |\n", "", 1
        )),
        ("missing sift row", body.replace("| 800000 | 100 | 100 | 0 |\n", "", 1)),
        ("wrong sift regression", body.replace(
            "| sort_map/sift regression | absent |",
            "| sort_map/sift regression | present |",
            1,
        )),
        ("missing host limitation", body.replace(
            "| host limitation | synthetic host limitation |",
            "| host limitation |  |",
            1,
        )),
        ("vague output parity", body.replace(
            MAINTENANCE_OUTPUT_PARITY, "byte-equal",
            1,
        )),
        ("duplicate table", body + "\n| " + " | ".join(MAINTENANCE_SIFT_HEADER) + " |\n"),
    ]
    faults = 0
    for label, candidate in cases:
        faults += expect_fault(f"maintenance {label}", validate_maintenance_schema, candidate)
    return faults


def _replace_workload_text(text: str, old: str, new: str, label: str) -> str:
    start = "<!-- benchmark-section:workloads -->"
    end = "<!-- endbenchmark-section:workloads -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise StructuralError("workload section markers must occur once")
    before, rest = text.split(start, 1)
    body, after = rest.split(end, 1)
    if old not in body:
        raise StructuralError(f"could not construct workload schema fault mutation: {label}")
    return before + start + body.replace(old, new) + end + after


def check_workload_schema_arms() -> int:
    text = (ROOT / "BENCHMARKS.md").read_text(encoding="utf-8")
    check_workload_schema_text(text)
    positive()
    body = _section_body(text, "workloads")
    clang_condition = next(
        line for line in body.splitlines()
        if line.startswith("| clang |")
    )
    clang_trial_line = next(
        line for line in body.splitlines()
        if line.startswith("| literal_search | 16000000 | clang |")
    )
    lines = body.splitlines()
    header_index = next(
        index for index, line in enumerate(lines)
        if ledger_cells(line) == RECOGNIZER_FIRES_HEADER
    )
    count_index = header_index + 2
    if count_index >= len(lines) or not lines[count_index].startswith("|"):
        raise StructuralError("could not locate recognizer fires row for schema arm")
    count_cells = ledger_cells(lines[count_index])
    count_cells[1] = "-1"
    malformed_count_line = "| " + " | ".join(count_cells) + " |"

    safe_condition = next(
        line for line in _heading_section(body, "Safe peer conditions").splitlines()
        if line.startswith("| safe Rust flags |")
    )
    safe_source_line = next(
        line for line in _heading_section(body, "Safe source identity").splitlines()
        if line.startswith("| literal_search | talma-safe |")
    )
    safe_glance_line = next(
        line for line in _heading_section(body, "Safe at a glance").splitlines()
        if line.startswith("| literal_search |")
    )
    safe_glance_cells = ledger_cells(safe_glance_line)
    safe_glance_cells[6] = "bad"
    malformed_glance_line = "| " + " | ".join(safe_glance_cells) + " |"
    safe_trial_line = next(
        line for line in body.splitlines()
        if line.startswith("| literal_search | 16000000 | talma-safe |")
    )
    trial_cells = ledger_cells(safe_trial_line)
    trial_cells[3] = ", ".join(trial_cells[3].split(",")[:-1])
    malformed_safe_trial = "| " + " | ".join(trial_cells) + " |"
    safe_rec_section = _heading_section(body, "Safe recognizer fires").splitlines()
    safe_rec_header = next(
        index for index, line in enumerate(safe_rec_section)
        if ledger_cells(line) == RECOGNIZER_FIRES_HEADER
    )
    safe_rec_line = safe_rec_section[safe_rec_header + 2]
    safe_rec_cells = ledger_cells(safe_rec_line)
    safe_rec_cells[1] = "-1"
    malformed_safe_rec = "| " + " | ".join(safe_rec_cells) + " |"
    binary_section = _heading_section(body, "Binary sizes").splitlines()
    binary_header = next(
        index for index, line in enumerate(binary_section)
        if ledger_cells(line) == WORKLOAD_BINARY_SIZES_HEADER
    )
    binary_row = binary_section[binary_header + 2]
    binary_cells = ledger_cells(binary_row)
    binary_cells[3] = str(int(binary_cells[3]) + 1)
    malformed_binary_delta = "| " + " | ".join(binary_cells) + " |"
    binary_cells = ledger_cells(binary_row)
    binary_cells[1] = "bad"
    malformed_binary_value = "| " + " | ".join(binary_cells) + " |"

    faults = 0
    cases = [
        (
            "missing clang condition",
            _replace_workload_text(text, clang_condition, "| clang-old | clang version scratch |", "clang condition"),
        ),
        (
            "missing clang at-a-glance column",
            _replace_workload_text(text, "C-O2 clang med (s)", "C-O2 clang-old med (s)", "clang glance"),
        ),
        (
            "missing clang results column",
            _replace_workload_text(text, "C-O2 clang min", "C-O2 clang-old min", "clang results"),
        ),
        (
            "missing clang timed trial row",
            _replace_workload_text(text, clang_trial_line + "\n", "", "clang trial row"),
        ),
        (
            "malformed recognizer fires header",
            _replace_workload_text(
                text, "| workload | tw3-static-app |", "| workload | tw3-static-old |", "recognizer header"
            ),
        ),
        (
            "malformed recognizer fires count",
            _replace_workload_text(text, lines[count_index], malformed_count_line, "recognizer count"),
        ),
        (
            "missing clang peak RSS column",
            _replace_workload_text(text, "C-O2 clang (KiB)", "C-O2 clang-old (KiB)", "clang peak RSS"),
        ),
        (
            "missing safe peer condition",
            _replace_workload_text(text, safe_condition + "\n", "", "safe condition"),
        ),
        (
            "missing safe source row",
            _replace_workload_text(text, safe_source_line + "\n", "", "safe source row"),
        ),
        (
            "duplicate safe source row",
            _replace_workload_text(text, safe_source_line + "\n", safe_source_line + "\n" + safe_source_line + "\n", "duplicate safe source row"),
        ),
        (
            "malformed safe at-a-glance ratio",
            _replace_workload_text(text, safe_glance_line, malformed_glance_line, "safe ratio"),
        ),
        (
            "malformed safe trial row",
            _replace_workload_text(text, safe_trial_line, malformed_safe_trial, "safe trial"),
        ),
        (
            "malformed safe recognizer row",
            _replace_workload_text(text, safe_rec_line, malformed_safe_rec, "safe recognizer"),
        ),
        (
            "malformed binary size delta",
            _replace_workload_text(text, binary_row, malformed_binary_delta, "binary delta"),
        ),
        (
            "malformed binary size value",
            _replace_workload_text(text, binary_row, malformed_binary_value, "binary value"),
        ),
        (
            "missing binary size row",
            _replace_workload_text(text, binary_row + "\n", "", "binary row"),
        ),
    ]
    for label, candidate in cases:
        faults += expect_fault(label, check_workload_schema_text, candidate)
    return faults


def _mutate_section_table_line(text: str, heading: str, matcher, mutate) -> str:
    lines = text.splitlines()
    marker = f"## {heading}"
    matches = [index for index, line in enumerate(lines) if line == marker]
    if len(matches) != 1:
        raise StructuralError(f"could not construct schema mutation: heading {heading}")
    start = matches[0] + 1
    end = len(lines)
    for index in range(start, len(lines)):
        if lines[index].startswith("## "):
            end = index
            break
    for index in range(start, end):
        if not lines[index].startswith("|"):
            continue
        cells = ledger_cells(lines[index])
        if matcher(cells):
            new_cells = mutate(list(cells))
            lines[index] = "| " + " | ".join(new_cells) + " |"
            return "\n".join(lines) + "\n"
    raise StructuralError(f"could not construct schema mutation in {heading}")


def check_goal_outcome_schema_arms() -> int:
    text = (ROOT / "BENCHMARKS.md").read_text(encoding="utf-8")
    validate_goal_outcomes_text(text)
    positive()
    _, safe_glance = _glance_medians(text)
    parity_band = _declared_parity_band(text)
    for name in WORKLOAD_SIZES:
        derived = _product_outcome(
            float(safe_glance[name]["talma"]), float(safe_glance[name]["rust"]),
            parity_band,
        )
        if derived not in ("ahead", "parity", "behind"):
            raise StructuralError(f"safe product outcome derivation invalid for {name}: {derived}")
    positive()
    # Strict ordering at a rounded 1.00x ratio: the median order decides ahead/behind.
    if _product_outcome(0.261045, 0.260786) != "behind":
        raise StructuralError("strict rounded-1.00x ordering did not derive behind")
    _goal_ratio_matches("1.00x", 0.261045 / 0.260786, "strict rounded-1.00x ratio")
    positive()
    # A declared parity band in Conditions before measurement permits parity.
    workload_body = _section_body(text, "workloads")
    host_line = next(
        line for line in workload_body.splitlines()
        if line.startswith("| host loadavg |")
    )
    band_text = _replace_workload_text(
        text, host_line + "\n",
        host_line + "\n| parity band | ±0.10 |\n",
        "parity band declaration",
    )
    band_parity = band_text
    for index, name in enumerate(WORKLOAD_SIZES, start=1):
        talma_med = float(safe_glance[name]["talma"])
        rust_med = float(safe_glance[name]["rust"])
        if abs(talma_med / rust_med - 1.0) <= 0.10:
            target = f"S-W{index}"
            band_parity = _mutate_section_table_line(
                band_parity, "Goal outcomes",
                lambda cells, target=target: cells and cells[0] == target,
                lambda cells: (cells.__setitem__(1, "parity"), cells)[-1],
            )
    validate_goal_outcomes_text(band_parity)
    positive()
    narrow_band = band_text.replace("| parity band | ±0.10 |", "| parity band | ±0.001 |", 1)
    if narrow_band == band_text:
        raise StructuralError("could not construct narrow parity-band fault")
    narrow_band_parity = _mutate_section_table_line(
        narrow_band, "Goal outcomes",
        lambda cells: cells and cells[0] == "S-W5",
        lambda cells: (cells.__setitem__(1, "parity"), cells)[-1],
    )
    no_band_parity = _mutate_section_table_line(
        text, "Goal outcomes",
        lambda cells: cells and cells[0] == "S-W5",
        lambda cells: (cells.__setitem__(1, "parity"), cells)[-1],
    )

    raw_mut = _mutate_section_table_line(
        text, "At a glance",
        lambda cells: cells and cells[0] == "sort_map",
        lambda cells: (
            cells.__setitem__(2, "0.100000"),
            cells.__setitem__(7, f"{0.100000 / float(cells[3]):.2f}x"),
            cells.__setitem__(8, f"{0.100000 / float(cells[4]):.2f}x"),
            cells.__setitem__(9, f"{0.100000 / float(cells[5]):.2f}x"),
            cells.__setitem__(10, f"{0.100000 / float(cells[6]):.2f}x"),
            cells,
        )[-1],
    )
    safe_med = next(float(cell) for cell in ledger_cells(
        next(line for line in _heading_section(_section_body(raw_mut, "workloads"), "Safe at a glance").splitlines()
             if line.startswith("| sort_map |"))
    )[2:3])
    safe_ratio_mut = _mutate_section_table_line(
        raw_mut, "Safe at a glance",
        lambda cells: cells and cells[0] == "sort_map",
        lambda cells: (
            cells.__setitem__(9, f"{safe_med / 0.100000:.2f}x"),
            cells,
        )[-1],
    )
    stale_tw5 = _mutate_section_table_line(
        safe_ratio_mut, "Goal outcomes",
        lambda cells: cells and cells[0] == "T-W5",
        lambda cells: (
            cells.__setitem__(6, "0.100000"),
            cells.__setitem__(10, f"{0.100000 / float(cells[7]):.2f}x"),
            cells.__setitem__(11, f"{0.100000 / float(cells[8]):.2f}x"),
            cells.__setitem__(12, f"{0.100000 / float(cells[9].split()[0]):.2f}x"),
            cells,
        )[-1],
    )
    wrong_safe_product = _mutate_section_table_line(
        text, "Goal outcomes",
        lambda cells: cells and cells[0] == "S-W2",
        lambda cells: (cells.__setitem__(1, "ahead"), cells)[-1],
    )
    wrong_safe_reference = _mutate_section_table_line(
        text, "Goal outcomes",
        lambda cells: cells and cells[0] == "S-W1",
        lambda cells: (cells.__setitem__(3, "not met"), cells)[-1],
    )
    tw5_beat_both = _mutate_section_table_line(
        text, "Goal outcomes",
        lambda cells: cells and cells[0] == "T-W5",
        lambda cells: (cells.__setitem__(3, "beat both"), cells)[-1],
    )
    product_ratio_wrong = _mutate_section_table_line(
        text, "Goal outcomes",
        lambda cells: cells and cells[0] == "S-W2",
        lambda cells: (cells.__setitem__(2, "0.80x"), cells)[-1],
    )
    met_outcome = _mutate_section_table_line(
        text, "Goal outcomes",
        lambda cells: cells and cells[0] == "T-W4",
        lambda cells: (cells.__setitem__(3, "met"), cells)[-1],
    )
    wrong_median = _mutate_section_table_line(
        text, "Goal outcomes",
        lambda cells: cells and cells[0] == "T-W1",
        lambda cells: (cells.__setitem__(6, f"{float(cells[6]) + 0.001:.6f}"), cells)[-1],
    )
    wrong_ratio = _mutate_section_table_line(
        text, "Goal outcomes",
        lambda cells: cells and cells[0] == "T-W1",
        lambda cells: (cells.__setitem__(10, "9.99x"), cells)[-1],
    )
    wrong_tax = _mutate_section_table_line(
        text, "Goal outcomes",
        lambda cells: cells and cells[0] == "S-W1",
        lambda cells: (cells.__setitem__(13, "Safe Talma/raw Talma 1.00x; Safe Rust/raw Rust 1.00x"), cells)[-1],
    )
    lines = text.splitlines()
    target_line = next(line for line in lines if line.startswith("| T-W2 |"))
    missing_target = text.replace(target_line + "\n", "", 1)
    duplicate_target = text.replace(target_line + "\n", target_line + "\n" + target_line + "\n", 1)
    if missing_target == text or duplicate_target == text:
        raise StructuralError("could not construct Goal outcomes target mutation")
    body = _section_body(text, "workloads")
    delta_row = next(
        line for line in _heading_section(body, "Parent-versus-child").splitlines()
        if line.startswith("| literal_search | 16000000 |")
    )
    delta_cells = ledger_cells(delta_row)
    delta_cells[4] = f"{float(delta_cells[4]) + 1.0:.6f}"
    bad_delta_line = "| " + " | ".join(delta_cells) + " |"
    bad_delta_body = body.replace(delta_row, bad_delta_line, 1)
    if bad_delta_body == body:
        raise StructuralError("could not construct Parent-versus-child delta mutation")
    faults = 0
    for label, candidate in (
        ("stale T-W5 label against beat-both medians", stale_tw5),
        ("wrong safe product comparator status", wrong_safe_product),
        ("S-W5 parity without declared band rejected", no_band_parity),
        ("S-W5 parity outside declared band rejected", narrow_band_parity),
        ("wrong safe C-reference status", wrong_safe_reference),
        ("T-W5 beat both rejected", tw5_beat_both),
        ("Goal outcomes product ratio mismatch", product_ratio_wrong),
        ("Goal outcomes met rejected", met_outcome),
        ("Goal outcomes median mismatch", wrong_median),
        ("Goal outcomes ratio mismatch", wrong_ratio),
        ("Goal outcomes safety tax mismatch", wrong_tax),
        ("missing Goal outcomes target", missing_target),
        ("duplicate Goal outcomes target", duplicate_target),
    ):
        faults += expect_fault(label, validate_goal_outcomes_text, candidate)
    faults += expect_fault(
        "Parent-versus-child delta arithmetic",
        validate_parent_child_deltas,
        bad_delta_body,
    )
    return faults


def check_parent_workload_table_arms() -> int:
    body = """## Workloads

## Conditions

| item | value |
|---|---|
| parent seed | `parent/current/frozen.clif` |

## Source identity

| workload | side | source | sha256 |
|---|---|---|---|
| literal_search | parent | `parent/benchmarks/workloads/literal_search/literal_search.talma` | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` |

## Timed trials

| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---|---:|---|---|---:|---:|---:|---:|
| literal_search | 16000000 | talma-parent | 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0 | 1.0 | 1.0 | 1.0 | 0.0 |

## Parent-versus-child

| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---:|---|---|
| literal_search | 16000000 | 2.0 | 1.0 | -1.0 | -50.00% | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` |
"""
    validate_section("workloads", body)
    positive()
    faults = expect_fault(
        "workload source empty cell",
        validate_section,
        "workloads",
        body.replace("| literal_search | parent |", "| literal_search |  |", 1),
    )
    faults += expect_fault(
        "workload parent table width",
        validate_section,
        "workloads",
        body.replace(" | -50.00% | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` |", " | -50.00% |", 1),
    )
    return faults


def _scratch_git(root: Path, args: list[str], *, input_data: bytes | None = None,
                 env: dict[str, str] | None = None) -> str:
    proc = _git_result(root, args, input_data=input_data, env=env)
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", "replace").strip()
        raise StructuralError(f"scratch git {' '.join(args)} failed: {detail}")
    return proc.stdout.decode("utf-8", "replace").strip()


def ledger_text(rows: list[list[str]]) -> str:
    lines = [
        "# Tier ledger",
        "",
        "| " + " | ".join(LEDGER_COLUMNS) + " |",
        "|---|---|---:|---|---|---|---|",
    ]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


def ledger_row_values(tier: str, parent: str, size: int, sha: str) -> list[str]:
    return [tier, parent, str(size), sha, "none", "identity; no benchmark run", "reset"]


def make_ledger_scratch_repo() -> tuple[Path, str, bytes, str]:
    repo = SCRATCH / "ledger-repo"
    if repo.exists():
        shutil.rmtree(repo)
    repo.mkdir(parents=True)
    _scratch_git(repo, ["init", "-q"])
    _scratch_git(repo, ["checkout", "-q", "-b", "main"])
    _scratch_git(repo, ["config", "user.name", "Talma gate"])
    _scratch_git(repo, ["config", "user.email", "talma-gate@example.invalid"])
    seed = (ROOT / "current" / "frozen.clif").read_bytes()
    (repo / "current").mkdir()
    (repo / "current" / "frozen.clif").write_bytes(seed)
    _scratch_git(repo, ["add", "-A"])
    _scratch_git(repo, ["commit", "-q", "-m", "base"])
    base = _scratch_git(repo, ["rev-parse", "HEAD"])
    _scratch_git(repo, ["tag", "-a", "tier/reset", base, "-m", "tier reset"])
    _scratch_git(repo, ["commit", "-q", "--allow-empty", "-m", "main"])
    tree = _scratch_git(repo, ["rev-parse", "HEAD^{tree}"])
    env = os.environ.copy()
    env.update({
        "GIT_AUTHOR_NAME": "Talma gate",
        "GIT_AUTHOR_EMAIL": "talma-gate@example.invalid",
        "GIT_COMMITTER_NAME": "Talma gate",
        "GIT_COMMITTER_EMAIL": "talma-gate@example.invalid",
        "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
        "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
    })
    unrelated = _scratch_git(repo, ["commit-tree", tree], input_data=b"unrelated\n", env=env)
    _scratch_git(repo, ["tag", "-a", "tier/badtier", unrelated, "-m", "non-ancestor tier"])
    return repo, base, seed, hashlib.sha256(seed).hexdigest()


def check_ledger_arms() -> int:
    repo, base, seed, sha = make_ledger_scratch_repo()
    size = len(seed)
    faults = 0

    reset = ledger_row_values("reset", base, size, sha)
    child = ledger_row_values("next", "reset", size, sha)
    check_ledger_text(ledger_text([reset]), repo)
    positive()
    check_ledger_text(ledger_text([reset, child]), repo)
    positive()
    print("ledger resolution: base commit and tier tag positive arms ok")

    def fault(label: str, text: str) -> None:
        nonlocal faults
        faults += expect_fault(label, check_ledger_text, text, repo)

    bad = reset.copy()
    bad[5] = ""
    fault("ledger empty field", ledger_text([bad]))
    bad = reset.copy()
    bad[2] = "not-a-number"
    fault("ledger seed size", ledger_text([bad]))
    bad = reset.copy()
    bad[3] = "zz" * 32
    fault("ledger seed sha256", ledger_text([bad]))
    row_line = "| " + " | ".join(reset) + " |"
    fault("ledger column count", ledger_text([reset]).replace(row_line, "| " + " | ".join(reset[:-1]) + " |", 1))
    fault("ledger header", ledger_text([reset]).replace("| tier | parent |", "| tier | commit |", 1))
    dup = ledger_row_values("reset", "reset", size, sha)
    fault("ledger duplicate tier", ledger_text([reset, dup]))
    unknown = ledger_row_values("next", "missing", size, sha)
    fault("ledger unknown parent", ledger_text([reset, unknown]))
    third = ledger_row_values("third", "reset", size, sha)
    fault("ledger skipped parent", ledger_text([reset, child, third]))
    other = ledger_row_values("other", base, size, sha)
    child_other = ledger_row_values("child", "other", size, sha)
    fault("ledger missing tag", ledger_text([other, child_other]))
    bad = ledger_row_values("reset", "reset", size, sha)
    fault("ledger first parent format", ledger_text([bad]))
    bad = ledger_row_values("next", base, size, sha)
    fault("ledger non-first parent format", ledger_text([reset, bad]))
    bad = ledger_row_values("reset", base, size + 1, sha)
    fault("ledger current seed", ledger_text([bad]))
    badtier = ledger_row_values("badtier", base, size, sha)
    badchild = ledger_row_values("next", "badtier", size, sha)
    fault("ledger non-ancestor parent", ledger_text([badtier, badchild]))
    bad = ledger_row_values("reset", "0" * 40, size, sha)
    fault("ledger base commit missing", ledger_text([bad]))
    return faults


def main() -> int:
    check_layout()
    positive()
    check_layout_policy()
    positive()
    row = check_ledger()
    positive()
    check_benchmark()
    positive()
    check_ci()
    positive()
    check_license()
    positive()
    check_documents()
    positive()

    ledger_faults = check_ledger_arms()

    # A synthetic numeric record validates the evidence schema without creating
    # a live layout_evidence.json for this copy-identity reset.
    policy = check_layout_policy()
    numeric_policy = copy.deepcopy(policy)
    numeric_policy["record_mode"] = "numeric"
    evidence = valid_layout_evidence(policy)
    check_layout_policy(ROOT, numeric_policy, evidence)
    positive()

    faults = ledger_faults
    faults += expect_fault("current file set", check_layout, ROOT, expected_current_files() | {"current/test/injected.talma"})

    # Policy mutations are synthetic dictionaries; no protected source or live
    # evidence file is changed.
    policy_faults = []
    def policy_fault(label: str, mutate) -> None:
        candidate = copy.deepcopy(policy)
        mutate(candidate)
        policy_faults.append((label, candidate))

    policy_fault("selected method", lambda p: p.__setitem__("selected_method", MECHANISMS[1]))
    policy_fault("mechanism order", lambda p: p.__setitem__("mechanisms_in_order", list(reversed(MECHANISMS))))
    for key in ("mechanisms_only_after_previous_fails", "scratch_only", "require_output_byte_identity", "require_instruction_byte_identity"):
        policy_fault(key, lambda p, key=key: p.__setitem__(key, False))
    policy_fault("official files", lambda p: p.__setitem__("may_modify_official_files", True))
    policy_fault("record mode", lambda p: p.__setitem__("record_mode", "invalid"))
    policy_fault("schema", lambda p: p.__setitem__("schema", 2))
    policy_fault("waiver", lambda p: p.__setitem__("waiver", True))
    policy_fault("normalization", lambda p: p.__setitem__("normalization", True))
    policy_fault("timing threshold", lambda p: p.__setitem__("timing_threshold", 1.0))
    policy_fault("CI timing", lambda p: p.__setitem__("ci_timing_assertion", True))
    policy_fault("minimum shift", lambda p: p.__setitem__("min_controlled_address_shift_bytes", 63))
    for label, candidate in policy_faults:
        faults += expect_fault(f"layout policy {label}", check_layout_policy, ROOT, candidate)

    evidence_faults = []
    def evidence_fault(label: str, mutate) -> None:
        candidate = copy.deepcopy(evidence)
        mutate(candidate)
        evidence_faults.append((label, candidate))

    missing = copy.deepcopy(evidence)
    del missing["layout_seed_delta_bytes"]
    evidence_faults.append(("missing evidence field", missing))
    evidence_fault("prefix method", lambda e: e.__setitem__("layout_method", MECHANISMS[0]))
    evidence_fault("output equality", lambda e: e.__setitem__("layout_output_equality", False))
    evidence_fault("address shift", lambda e: e.__setitem__("layout_address_shift_bytes", 63))
    for key, value in (("waiver", False), ("normalization", False), ("timing_threshold", None), ("ci_timing_assertion", False)):
        evidence_fault(key, lambda e, key=key, value=value: e.__setitem__(key, value))
    # Make the prefix case actually inconsistent: two variants require the
    # second mechanism, while the method remains the first.
    for label, candidate in evidence_faults:
        if label == "prefix method":
            candidate["layout_variants"] = 2
        faults += expect_fault(f"layout evidence {label}", check_layout_policy, ROOT, numeric_policy, candidate)

    faults += check_benchmark_summary_arms()
    faults += check_maintenance_schema_arms()
    faults += check_parent_workload_table_arms()
    faults += check_workload_schema_arms()
    bad_benchmark = SCRATCH / "benchmark.bad.md"
    bad_benchmark.write_text((ROOT / "BENCHMARKS.md").read_text(encoding="utf-8") + "\n| timing_threshold | 1 |\n", encoding="utf-8")
    faults += expect_fault("benchmark threshold", check_benchmark_text, bad_benchmark.read_text(encoding="utf-8"))
    bad_outcome = SCRATCH / "benchmark-outcome.bad.md"
    bad_outcome.write_text((ROOT / "BENCHMARKS.md").read_text(encoding="utf-8").replace("| T-W4 | - | - | beat both |", "| T-W4 | - | - | met |", 1), encoding="utf-8")
    faults += expect_fault("benchmark met outcome", validate_goal_outcomes_text, bad_outcome.read_text(encoding="utf-8"))
    bad_outcome_tw3 = SCRATCH / "benchmark-outcome-tw3.bad.md"
    bad_outcome_tw3.write_text((ROOT / "BENCHMARKS.md").read_text(encoding="utf-8").replace("| T-W2 | - | - | not met |", "| T-W2 | - | - | semi-met |", 1), encoding="utf-8")
    faults += expect_fault("benchmark T-W2 outcome", validate_goal_outcomes_text, bad_outcome_tw3.read_text(encoding="utf-8"))
    bad_outcome_safe = SCRATCH / "benchmark-outcome-safe.bad.md"
    bad_outcome_safe.write_text((ROOT / "BENCHMARKS.md").read_text(encoding="utf-8").replace("| S-W2 | behind |", "| S-W2 | met |", 1), encoding="utf-8")
    faults += expect_fault("benchmark safe met outcome", validate_goal_outcomes_text, bad_outcome_safe.read_text(encoding="utf-8"))
    faults += check_goal_outcome_schema_arms()
    faults += check_waist_range_schema_arms()
    bad_ci = SCRATCH / "ci.bad.yml"
    bad_ci.write_text((ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8").replace("timeout-minutes: 20", "timeout-minutes: 21", 1), encoding="utf-8")
    faults += expect_fault("CI timeout", check_ci_text, bad_ci.read_text(encoding="utf-8"))
    faults += expect_fault(
        "license statement",
        check_license_text,
        (ROOT / "LICENSE").read_text(encoding="utf-8"),
        (ROOT / "README.md").read_text(encoding="utf-8").replace("AGPL-3.0-only", "missing", 1),
    )
    bounds_text = (ROOT / "current" / "lib" / "cmp" / "bounds.talma").read_text(encoding="utf-8")
    check_waist_field_hoist_cleanup(bounds_text)
    positive()
    faults += expect_fault(
        "waist field hoist cleanup constant",
        check_waist_field_hoist_cleanup,
        bounds_text + "\n(bytes wbsBiMemchr \"memchr\\0\")\n",
    )
    faults += expect_fault(
        "waist field hoist cleanup comment",
        check_waist_field_hoist_cleanup,
        bounds_text + "\n;   * checked scan: retained comment\n",
    )

    count_file = SCRATCH / "fault-counts"
    with count_file.open("a", encoding="utf-8") as handle:
        handle.write(f"structural {faults}\n")
    positive_file = SCRATCH / "positive-counts"
    with positive_file.open("a", encoding="utf-8") as handle:
        handle.write(f"structural {positive_count}\n")
    print(f"structural checks: positive arms and {faults} fault arms ok")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (StructuralError, OSError, ValueError) as exc:
        print(f"structural: FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
