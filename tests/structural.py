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
import subprocess
import sys
import tempfile

from benchmark_summary import validate_section

ROOT = Path(__file__).resolve().parents[1]
SCRATCH = Path(os.environ.get("TALMA_GATE_SCRATCH", tempfile.mkdtemp(prefix="talma-structural-")))
SCRATCH.mkdir(parents=True, exist_ok=True)
SHA = re.compile(r"^[0-9a-f]{64}$")
COMMIT = re.compile(r"^(?:HEAD|[0-9a-f]{40})$")
FULL_COMMIT = re.compile(r"^[0-9a-f]{40}$")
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


BOOKKEEPING_PATHS = {"STATE.md", "TIERS.md"}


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


def _git_result(root: Path, args: list[str], *, input_data: bytes | None = None,
                env: dict[str, str] | None = None) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", *args], cwd=root, input=input_data, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=30,
    )


def _git_output(root: Path, args: list[str]) -> str:
    proc = _git_result(root, args)
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", "replace").strip()
        raise StructuralError(f"git {' '.join(args)} failed: {detail}")
    return proc.stdout.decode("utf-8", "replace").strip()


def _resolve_ledger_commit(root: Path, commit: str) -> None:
    if not FULL_COMMIT.fullmatch(commit):
        raise StructuralError(f"ledger chain commit is not a full id: {commit}")
    proc = _git_result(root, ["rev-parse", "--verify", f"{commit}^{{commit}}"])
    resolved = proc.stdout.decode("utf-8", "replace").strip()
    if proc.returncode != 0 or resolved != commit:
        detail = proc.stderr.decode("utf-8", "replace").strip()
        raise StructuralError(f"ledger chain commit does not resolve: {commit}: {detail}")


def check_bookkeeping_parent(previous: str, selected: str, root: Path = ROOT) -> None:
    """Accept only a descendant whose two-commit diff is bookkeeping-only."""
    _resolve_ledger_commit(root, previous)
    _resolve_ledger_commit(root, selected)
    ancestry = _git_result(root, ["merge-base", "--is-ancestor", previous, selected])
    if ancestry.returncode != 0:
        detail = ancestry.stderr.decode("utf-8", "replace").strip()
        raise StructuralError(
            f"ledger parent {selected} is not a descendant of {previous}: {detail}"
        )
    changed = _git_output(root, ["diff", "--name-only", previous, selected])
    paths = changed.splitlines() if changed else []
    if not paths:
        raise StructuralError("ledger parent has an empty bookkeeping diff")
    disallowed = [path for path in paths if path not in BOOKKEEPING_PATHS]
    if disallowed:
        raise StructuralError(f"ledger parent changes non-bookkeeping paths: {disallowed}")
    previous_tree = _git_output(root, ["rev-parse", f"{previous}:current"])
    selected_tree = _git_output(root, ["rev-parse", f"{selected}:current"])
    if previous_tree != selected_tree:
        raise StructuralError(
            f"ledger parent changes current tree: {previous_tree} -> {selected_tree}"
        )


def check_ledger_text(text: str, root: Path = ROOT) -> list[str]:
    rows = ledger_rows(text)
    for row in rows:
        if not COMMIT.fullmatch(row[1]) or not re.fullmatch(r"[0-9a-f]{40}", row[2]):
            raise StructuralError("ledger commit or parent is malformed")
        if not row[3].isdigit() or not SHA.fullmatch(row[4]):
            raise StructuralError("ledger seed size or hash is malformed")
        if any(not field for field in row):
            raise StructuralError("ledger row has an empty required field")
    # Direct parent links need no git read. A differing parent is accepted only
    # for the bounded bookkeeping transition described by the two commit trees.
    # The first row is the reset boundary and is checked for ancestry by parent.py.
    for previous, row in zip(rows, rows[1:]):
        if not FULL_COMMIT.fullmatch(previous[1]):
            raise StructuralError("a row after an open HEAD row cannot have a full parent")
        if row[2] != previous[1]:
            check_bookkeeping_parent(previous[1], row[2], root)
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


def render_ledger(rows: list[list[str]], root: Path = ROOT) -> str:
    """Replace the ledger table rows while preserving its header and prose."""
    text = (root / "TIERS.md").read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    header_index = None
    for index, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 8 and cells[:3] == ["tier", "commit", "parent"]:
            header_index = index
            break
    if header_index is None:
        raise StructuralError("ledger table header is missing")

    row_start = header_index + 1
    if row_start < len(lines) and lines[row_start].startswith("|"):
        separator = [cell.strip() for cell in lines[row_start].strip().strip("|").split("|")]
        if separator and set(separator[0]) <= set("-: "):
            row_start += 1
    row_end = row_start
    while row_end < len(lines) and lines[row_end].startswith("|"):
        row_end += 1
    prefix = "".join(lines[:row_start])
    suffix = "".join(lines[row_end:])
    if prefix and not prefix.endswith("\n"):
        prefix += "\n"
    return prefix + "".join("| " + " | ".join(row) + " |\n" for row in rows) + suffix


def ledger_row(template: list[str], tier: str, commit: str, parent: str) -> list[str]:
    row = template.copy()
    row[0], row[1], row[2] = tier, commit, parent
    return row


def _scratch_git(root: Path, args: list[str], *, input_data: bytes | None = None,
                 env: dict[str, str] | None = None) -> str:
    proc = _git_result(root, args, input_data=input_data, env=env)
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", "replace").strip()
        raise StructuralError(f"scratch git {' '.join(args)} failed: {detail}")
    return proc.stdout.decode("utf-8", "replace").strip()


def _scratch_commit(root: Path, label: str, changes: dict[str, bytes], parent: str) -> str:
    _scratch_git(root, ["checkout", "-q", "-b", label, parent])
    for name, data in changes.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    _scratch_git(root, ["add", "-A"])
    _scratch_git(root, ["commit", "-q", "--allow-empty", "-m", label])
    return _scratch_git(root, ["rev-parse", "HEAD"])


def _scratch_commit_tree(root: Path, tree: str, message: str, parent: str | None = None) -> str:
    env = os.environ.copy()
    env.update({
        "GIT_AUTHOR_NAME": "Talma gate",
        "GIT_AUTHOR_EMAIL": "talma-gate@example.invalid",
        "GIT_COMMITTER_NAME": "Talma gate",
        "GIT_COMMITTER_EMAIL": "talma-gate@example.invalid",
        "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
        "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
    })
    args = ["commit-tree", tree]
    if parent is not None:
        args.extend(["-p", parent])
    return _scratch_git(root, args, input_data=message.encode(), env=env)


def expect_current_tree_fault_with_allowed_diff(previous: str, selected: str, root: Path) -> int:
    """Isolate tree equality from path validation with a synthetic git result."""
    global _git_result
    real_git_result = _git_result

    def synthetic_git_result(root_arg: Path, args: list[str], **kwargs):
        if args == ["rev-parse", f"{previous}:current"]:
            return subprocess.CompletedProcess(args, 0, b"previous-current-tree\n", b"")
        if args == ["rev-parse", f"{selected}:current"]:
            return subprocess.CompletedProcess(args, 0, b"selected-current-tree\n", b"")
        if args == ["diff", "--name-only", previous, selected]:
            return subprocess.CompletedProcess(args, 0, b"TIERS.md\n", b"")
        return real_git_result(root_arg, args, **kwargs)

    _git_result = synthetic_git_result
    try:
        # A real current/ change also appears in git diff. This synthetic result
        # gives the path guard an allowed diff to prove the tree guard is independent.
        return expect_fault(
            "ledger chain current tree with allowed diff",
            check_bookkeeping_parent, previous, selected, root,
        )
    finally:
        _git_result = real_git_result


def check_ledger_chain_arms(row: list[str], ledger_text: str) -> int:
    """Exercise the bounded parent transition in a fixed-size scratch repo."""
    chain_root = SCRATCH / "ledger-chain-repo"
    chain_root.mkdir(parents=True)
    _scratch_git(chain_root, ["init", "-q"])
    _scratch_git(chain_root, ["config", "user.name", "Talma gate"])
    _scratch_git(chain_root, ["config", "user.email", "talma-gate@example.invalid"])
    seed = (ROOT / "current" / "frozen.clif").read_bytes()
    (chain_root / "current").mkdir()
    (chain_root / "current" / "frozen.clif").write_bytes(seed)
    (chain_root / "TIERS.md").write_text("base\n", encoding="utf-8")
    (chain_root / "STATE.md").write_text("base\n", encoding="utf-8")
    (chain_root / "README.md").write_text("base\n", encoding="utf-8")
    _scratch_git(chain_root, ["add", "-A"])
    _scratch_git(chain_root, ["commit", "-q", "-m", "previous tier"])
    previous = _scratch_git(chain_root, ["rev-parse", "HEAD"])
    reset_parent = ledger_rows(ledger_text)[0][2]

    def chain_text(selected: str, selected_seed: bytes = seed) -> str:
        prior = ledger_row(row, "previous", previous, reset_parent)
        selected_row = ledger_row(row, "chain-test", "HEAD", selected)
        selected_row[3] = str(len(selected_seed))
        selected_row[4] = hashlib.sha256(selected_seed).hexdigest()
        return render_ledger([prior, selected_row])

    tiers_commit = _scratch_commit(
        chain_root, "tiers-positive", {"TIERS.md": b"tiers positive\n"}, previous
    )
    state_commit = _scratch_commit(
        chain_root, "state-positive", {"STATE.md": b"state positive\n"}, previous
    )
    for label, selected in (("TIERS.md", tiers_commit), ("STATE.md", state_commit)):
        selected_row = check_ledger_text(chain_text(selected), chain_root)
        if selected_row[2] != selected:
            raise StructuralError(f"scratch {label} parent was not selected")
        positive()
        print(f"ledger chain: scratch {label}-only bookkeeping parent passed")

    faults = 0

    def fault(label: str, selected: str, selected_seed: bytes = seed) -> None:
        nonlocal faults
        faults += expect_fault(label, check_ledger_text, chain_text(selected, selected_seed), chain_root)

    tree = _scratch_git(chain_root, ["rev-parse", f"{previous}^{{tree}}"])
    unrelated = _scratch_commit_tree(chain_root, tree, "unrelated parent")
    fault("ledger chain non-descendant", unrelated)
    empty = _scratch_commit_tree(chain_root, tree, "empty bookkeeping commit", previous)
    fault("ledger chain empty bookkeeping diff", empty)
    faults += expect_current_tree_fault_with_allowed_diff(previous, empty, chain_root)
    readme = _scratch_commit(
        chain_root, "readme-fault", {"README.md": b"changed\n"}, previous
    )
    fault("ledger chain README fault", readme)
    structural = _scratch_commit(
        chain_root, "structural-fault", {"tests/structural.py": b"changed\n"}, previous
    )
    fault("ledger chain structural fault", structural)
    mixed = _scratch_commit(
        chain_root, "mixed-fault",
        {"TIERS.md": b"changed\n", "README.md": b"changed\n"}, previous,
    )
    fault("ledger chain mixed bookkeeping fault", mixed)
    fault("ledger chain malformed parent", "g" * 40)
    fault("ledger chain unresolved parent", "0" * 40)

    changed_seed = seed + b"\n"
    current_commit = _scratch_commit(
        chain_root, "current-fault", {"current/frozen.clif": changed_seed}, previous
    )
    (chain_root / "current" / "frozen.clif").write_bytes(changed_seed)
    fault("ledger chain current tree fault", current_commit, changed_seed)
    return faults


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

    ledger_text = (ROOT / "TIERS.md").read_text(encoding="utf-8")
    live_rows = ledger_rows(ledger_text)
    if len(live_rows) > 1 and live_rows[-1][2] != live_rows[-2][1]:
        print(
            f"ledger chain: live bookkeeping parent {live_rows[-2][1]} -> "
            f"{live_rows[-1][2]} passed"
        )
    current_line = "| " + " | ".join(row) + " |"
    if current_line not in ledger_text:
        raise StructuralError("could not locate the reset ledger row")
    parent = row[2]
    commit_c, commit_d, commit_e = "1" * 40, "2" * 40, "3" * 40

    # Promoted-only reset, an open child, and three full rows exercise both
    # selection and the parent-chain rule without changing the live ledger.
    promoted = ledger_row(row, "reset", commit_c, parent)
    promoted_root = SCRATCH / "promoted-ledger-root"
    (promoted_root / "current").mkdir(parents=True, exist_ok=True)
    (promoted_root / "current" / "frozen.clif").write_bytes(
        (ROOT / "current" / "frozen.clif").read_bytes()
    )
    promoted_text = render_ledger([promoted])
    (promoted_root / "TIERS.md").write_text(promoted_text, encoding="utf-8")
    selected = check_ledger(promoted_root)
    if selected != promoted or len(ledger_rows(promoted_text)) != 1:
        raise StructuralError("promoted-only reset row was not selected exactly once")
    positive()
    print("ledger promoted-root: promoted-only schema validation passed; rows=1")

    reset_full = ledger_row(row, "reset", commit_c, parent)
    next_open = ledger_row(row, "next", "HEAD", commit_c)
    promoted_plus_next = render_ledger([reset_full, next_open], promoted_root)
    selected = check_ledger_text(promoted_plus_next, promoted_root)
    if selected != next_open or len(ledger_rows(promoted_plus_next)) != 2:
        raise StructuralError("promoted-plus-next-open row was not rendered exactly once")
    positive()
    print("ledger promoted-root: promoted-plus-next-open rendering passed; rows=2")

    full_rows = [
        ledger_row(row, "reset", commit_c, parent),
        ledger_row(row, "next", commit_d, commit_c),
        ledger_row(row, "last", commit_e, commit_d),
    ]
    selected = check_ledger_text(render_ledger(full_rows, promoted_root), promoted_root)
    if selected != full_rows[-1]:
        raise StructuralError("latest full-commit row was not selected")
    positive()
    print(f"ledger selection: promoted reset {commit_c}; open child and three-row chain passed")

    chain_faults = check_ledger_chain_arms(row, ledger_text)

    # A synthetic numeric record validates the evidence schema without creating
    # a live layout_evidence.json for this copy-identity reset.
    policy = check_layout_policy()
    numeric_policy = copy.deepcopy(policy)
    numeric_policy["record_mode"] = "numeric"
    evidence = valid_layout_evidence(policy)
    check_layout_policy(ROOT, numeric_policy, evidence)
    positive()

    faults = chain_faults
    faults += expect_fault("current file set", check_layout, ROOT, expected_current_files() | {"current/test/injected.talma"})
    bad_parent = row.copy()
    bad_parent[2] = "HEAD"
    faults += expect_fault("ledger parent", check_ledger_text, render_ledger([bad_parent]))
    bad_schema = render_ledger([row]).replace(current_line, "| reset | HEAD | malformed |", 1)
    faults += expect_fault("ledger schema", check_ledger_text, bad_schema)
    duplicate_open = render_ledger([row, ledger_row(row, "duplicate", "HEAD", parent)])
    faults += expect_fault("ledger duplicate open", check_ledger_text, duplicate_open)
    malformed_promotion = ledger_row(row, "reset", "promoted", parent)
    faults += expect_fault(
        "ledger malformed promotion",
        check_ledger_text,
        render_ledger([malformed_promotion], promoted_root),
        promoted_root,
    )
    malformed_prior = ledger_row(row, "prior", "malformed", parent)
    faults += expect_fault("ledger malformed prior row", check_ledger_text, render_ledger([malformed_prior, reset_full]))
    wrong_next_parent = ledger_row(row, "next", "HEAD", commit_d)
    faults += expect_fault(
        "ledger wrong next parent",
        check_ledger_text,
        render_ledger([reset_full, wrong_next_parent], promoted_root),
        promoted_root,
    )
    wrong_full_parent = ledger_row(row, "next", commit_d, commit_e)
    bad_full_rows = [
        reset_full,
        wrong_full_parent,
        ledger_row(row, "last", commit_e, commit_d),
    ]
    faults += expect_fault(
        "ledger multi-full-row parent",
        check_ledger_text,
        render_ledger(bad_full_rows, promoted_root),
        promoted_root,
    )
    empty_prior = ledger_row(row, "", commit_c, parent)
    faults += expect_fault("ledger empty prior tier", check_ledger_text, render_ledger([empty_prior, reset_full]))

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
