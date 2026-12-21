#!/usr/bin/env python3
"""Validate the talma_r1 policy, structure registry, root decision, and pins.

The validator reads the real repository paths by default and accepts explicit
path overrides for scratch mutation and failure arms. It checks the frozen
policy tokens, the registry contract and rows, mechanical coverage of every
public type and export in the pinned old roots and the new root, the reserved
new module root, the old-root hash/manifest pins, and the staged proposal hash.
"""

import argparse
import hashlib
import pathlib
import re
import sys


REQUIRED_COLUMNS = (
    "structure",
    "role",
    "name contract",
    "algorithm verdict",
    "evidence",
    "replacement trigger",
)
REQUIRED_FIELDS = (
    "role",
    "name contract",
    "algorithm verdict",
    "evidence",
    "replacement trigger",
)
EVIDENCE_LABEL_RE = re.compile(r"\((measured|derived|hypothesis|deferred|pending)\)")
BASELINE_PROPOSAL_SHA256 = "cc7fee881ed072b7ffa6531204f461ed3ab2b6c144a97ace38cf84fade09d6a3"
OLD_ROOT_PREFIXES = (
    "talma_stdlib/lib/std/",
    "talma_collections/lib/std/",
    "talma_platform/",
)

POLICY_REQUIRED = (
    "Public collections are immutable by default.",
    "Internal transients that never escape",
    "Exposed mutable types are named and their mutability is frozen explicitly in the structure registry",
    "Persistent APIs and linear or transient mutable builders sit behind module boundaries.",
    "lifetimes",
    "type-level linearity",
    "One ownership model is single-sourced across the compiler and libraries.",
    "The compiler is a customer of the same policy.",
    "self-modularization",
    "region or bulk-lifetime",
    "Array",
    "Buffer",
    "Map K V",
    "Set K",
    "String",
    "StringView",
    "Option A",
    "Result A E",
    "Error",
    "Stat",
    "fd",
    "dir",
    "ptr",
    "extern",
    "buf*",
    "static scratch",
    "Compatibility and migration constraints",
    "talma_collections/lib/std/",
    "later bounded tier",
    "before-failing and fire-on-fault",
    "Admission rule for a future public mutable type",
    "registry row before implementation",
    "module boundary and namespace outside the three pinned old roots",
    "explicit frozen mutability rule naming its mutating operations",
    "ownership/release rule",
    "instrument obligations",
    "named tool requirement",
    "Module root and namespace decision",
    "talma_prereqs/lib/",
    "std/pre/",
    "outside all three pinned old roots",
    "talma_stdlib/lib/std/",
    "talma_collections/lib/std/",
    "talma_platform/",
    "has no module-name collision with an existing `std/*` module name",
    "does not change `talma_build.sh`",
    "`-I talma_prereqs/lib`",
    "no runtime or compiler-pass complexity change",
    "makes no performance claim",
)


class Failure(Exception):
    pass


def fail(message):
    raise Failure(message)


def read_text(path, label):
    p = pathlib.Path(path)
    if not p.is_file():
        fail(f"missing {label}: {p}")
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {label} {p}: {exc}")
    if not text.strip():
        fail(f"empty {label}: {p}")
    return text


def sha256(path):
    p = pathlib.Path(path)
    if not p.is_file():
        fail(f"missing pinned file: {p}")
    return hashlib.sha256(p.read_bytes()).hexdigest()


def extract_top_level_forms(text, keyword):
    forms = []
    pattern = re.compile(r"^\(" + re.escape(keyword) + r"\b", re.M)
    for match in pattern.finditer(text):
        start = match.start()
        depth = 0
        in_string = False
        escaped = False
        i = start
        while i < len(text):
            ch = text[i]
            if in_string:
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == '"':
                    in_string = False
            elif ch == '"':
                in_string = True
            elif ch == ";":
                newline = text.find("\n", i)
                if newline == -1:
                    break
                i = newline
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    forms.append(text[start:i + 1])
                    break
            i += 1
    return forms


def tokenize_form(form):
    return [tok for tok in re.findall(r"\(|\)|[^\s()]+", form)]


def parse_data_form(form):
    tokens = tokenize_form(form)
    if not tokens or tokens[0] != "(":
        fail(f"malformed data form: {form[:60]}")
    idx = 1
    if idx >= len(tokens) or tokens[idx] != "data":
        fail(f"data form missing data keyword: {form[:60]}")
    idx += 1
    if idx >= len(tokens):
        fail(f"data form missing type name: {form[:60]}")
    if tokens[idx] == "(":
        idx += 1
        if idx >= len(tokens):
            fail(f"data form missing parameterized type name: {form[:60]}")
        type_name = tokens[idx]
        depth = 1
        idx += 1
        while idx < len(tokens) and depth > 0:
            if tokens[idx] == "(":
                depth += 1
            elif tokens[idx] == ")":
                depth -= 1
            idx += 1
    else:
        type_name = tokens[idx]
        idx += 1
    variants = []
    while idx < len(tokens):
        if tokens[idx] == ")":
            break
        if tokens[idx] != "(":
            fail(f"data form variant is not a list in {type_name}: {tokens[idx]}")
        idx += 1
        if idx >= len(tokens):
            break
        variants.append(tokens[idx])
        depth = 1
        while idx < len(tokens) and depth > 0:
            if tokens[idx] == "(":
                depth += 1
            elif tokens[idx] == ")":
                depth -= 1
                if depth == 0:
                    idx += 1
                    break
            idx += 1
    return type_name, variants


def parse_module(path):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    exports = []
    for form in extract_top_level_forms(text, "export"):
        inner = form[len("(export"):-1]
        exports.extend(inner.split())
    types = []
    variants = []
    for form in extract_top_level_forms(text, "data"):
        type_name, variant_names = parse_data_form(form)
        types.append(type_name)
        variants.extend(variant_names)
    return exports, types, variants


def parse_registry_table(text):
    lines = text.splitlines()
    header_index = None
    columns = None
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        lower = [c.lower() for c in cells]
        if "structure" in lower and "name contract" in lower and "replacement trigger" in lower:
            header_index = i
            columns = lower
            break
    if header_index is None:
        fail("registry table header with required columns not found")
    for column in REQUIRED_COLUMNS:
        if column not in columns:
            fail(f"registry table missing required column: {column}")
    column_index = {name: columns.index(name) for name in REQUIRED_COLUMNS}
    rows = []
    for line in lines[header_index + 1:]:
        stripped = line.strip()
        if not stripped.startswith("|"):
            break
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if all(c and set(c) <= set("-: ") for c in cells):
            continue
        if len(cells) != len(columns):
            fail(f"registry row has {len(cells)} cells, expected {len(columns)}: {stripped[:80]}")
        row = {name: cells[idx] for name, idx in column_index.items()}
        rows.append(row)
    if not rows:
        fail("registry table has no rows")
    return rows


def backticked_tokens(text):
    return set(re.findall(r"`([^`]+)`", text))


def validate_policy(policy_path):
    text = read_text(policy_path, "policy")
    normalized = re.sub(r"\s+", " ", text)
    for token in POLICY_REQUIRED:
        if token not in normalized:
            fail(f"policy missing required token: {token}")
    return len(text)


def validate_registry(registry_path):
    text = read_text(registry_path, "registry")
    lower_text = re.sub(r"\s+", " ", text.lower())
    for token in (
        "duplicate",
        "collision",
        "compile error",
        "additive",
        "replacement",
        "mutability",
        "name contract",
    ):
        if token not in lower_text:
            fail(f"registry contract missing required token: {token}")
    rows = parse_registry_table(text)
    seen_structures = {}
    seen_types = {}
    for row_number, row in enumerate(rows, start=1):
        structure = row["structure"]
        if not structure:
            fail(f"registry row {row_number} has empty structure")
        key = re.sub(r"\s+", " ", structure.strip().lower())
        if key in seen_structures:
            fail(f"duplicate registry row structure: {structure}")
        seen_structures[key] = row_number
        for field in REQUIRED_FIELDS:
            if not row[field]:
                fail(f"registry row {structure} has empty field: {field}")
        name_contract = row["name contract"]
        verdict = row["algorithm verdict"]
        evidence = row["evidence"]
        trigger = row["replacement trigger"]
        lower_contract = name_contract.lower()
        if "mutability" not in lower_contract:
            fail(f"registry row {structure} name contract lacks mutability classification")
        if "compatibility" not in lower_contract:
            fail(f"registry row {structure} name contract lacks compatibility rule")
        if not any(token in lower_contract for token in ("module `", "modules `", "namespace `", "builtin primitive type")):
            fail(f"registry row {structure} name contract lacks module path or namespace or builtin classification")
        if not EVIDENCE_LABEL_RE.search(evidence):
            fail(f"registry row {structure} evidence lacks an explicit evidence label")
        if re.sub(r"\s+", "", trigger.lower()) in {"", "-", "none", "n/a", "tbd"}:
            fail(f"registry row {structure} has a trivial replacement trigger")
        if "exposed mutable" in lower_contract:
            for token in ("freeze rule", "mutating operations", "release rule", "compatibility"):
                if token not in lower_contract:
                    fail(f"exposed mutable row {structure} lacks explicit {token}")
        declared_types = re.findall(r"\btype\s+`([A-Za-z0-9_]+)`", name_contract)
        for type_name in declared_types:
            if type_name in seen_types:
                fail(
                    f"duplicate public type name declaration {type_name} in rows "
                    f"{seen_types[type_name]} and {structure}"
                )
            seen_types[type_name] = structure

    module_rows = {
        "talma_collections/lib/std/array.talma": None,
        "talma_collections/lib/std/buffer.talma": None,
        "talma_collections/lib/std/map.talma": None,
        "talma_collections/lib/std/set.talma": None,
    }
    for row in rows:
        contract = row["name contract"]
        for module_path in module_rows:
            if module_path in contract:
                module_rows[module_path] = row
    for module_path, row in module_rows.items():
        if row is None:
            fail(f"registry has no row for module {module_path}")
        contract_lower = row["name contract"].lower()
        if "array.talma" in module_path or "buffer.talma" in module_path:
            if "exposed mutable" not in contract_lower:
                fail(f"registry row for {module_path} is not marked exposed mutable")
            for token in ("freeze rule", "mutating operations", "release rule"):
                if token not in contract_lower:
                    fail(f"registry row for {module_path} lacks {token}")
        if "map.talma" in module_path or "set.talma" in module_path:
            if "immutable" not in contract_lower:
                fail(f"registry row for {module_path} is not marked immutable")
            verdict_lower = row["algorithm verdict"].lower()
            if "pending" not in verdict_lower and "provisional" not in verdict_lower:
                fail(f"registry row for {module_path} verdict is not provisional or pending")
            if "talma_r5" not in verdict_lower:
                fail(f"registry row for {module_path} verdict does not name talma_r5")

    structure_lowers = [row["structure"].lower() for row in rows]
    for required in ("string", "stringview"):
        if not any(required in s for s in structure_lowers):
            fail(f"registry missing required row for {required}")
    for planned, token in (
        ("B-tree prototype", "b-tree"),
        ("CHAMP prototype", "champ"),
        ("JSON/object key storage", "json"),
        ("bdu entry/hard-link key structures", "bdu entry"),
    ):
        matching = [row for row in rows if token in row["structure"].lower()]
        if not matching:
            fail(f"registry missing planned row: {planned}")
        for row in matching:
            verdict_lower = row["algorithm verdict"].lower()
            if "pending" not in verdict_lower and "provisional" not in verdict_lower:
                fail(f"planned row {row['structure']} verdict is not provisional or pending")
            if not EVIDENCE_LABEL_RE.search(row["evidence"]):
                fail(f"planned row {row['structure']} lacks an evidence label")
            if "talma_r5" not in (row["algorithm verdict"] + row["evidence"] + row["replacement trigger"]):
                fail(f"planned row {row['structure']} does not name talma_r5 measurement evidence")
    return rows


def module_paths(root):
    modules = []
    for directory in (
        "talma_collections/lib/std",
        "talma_stdlib/lib/std",
        "talma_platform/lib/std/plat",
        "talma_platform/lib/targets/linux-glibc-x86_64/std",
        "talma_platform/lib/targets/linux-glibc-aarch64/std",
    ):
        base = root / directory
        if not base.is_dir():
            fail(f"pinned old root directory missing: {base}")
        for path in sorted(base.glob("*.talma")):
            modules.append((path.relative_to(root).as_posix(), path))
    return modules


def validate_coverage(rows, root, new_root):
    modules = module_paths(root)
    existing_module_names = set()
    for rel_path, path in modules:
        existing_module_names.add(path.stem)
        exports, types, variants = parse_module(path)
        required_symbols = set(exports) | set(types) | set(variants)
        covered = set()
        for row in rows:
            if rel_path in row["name contract"]:
                covered |= backticked_tokens(row["name contract"])
        missing = sorted(required_symbols - covered)
        if missing:
            fail(f"registry coverage missing for {rel_path}: {' '.join(missing)}")
    existing_module_names.add("os")

    new_root_path = new_root.resolve()
    talma_files = sorted(new_root_path.rglob("*.talma")) if new_root_path.is_dir() else []
    for path in talma_files:
        if path.stem in existing_module_names:
            fail(f"namespace collision with existing std module name: {path.stem} under {new_root_path}")
        fail(f"talma_r1 new root must contain no .talma module code: {path}")
    return len(modules)


def validate_manifest(manifest_path, root):
    text = read_text(manifest_path, "old-root manifest")
    entries = []
    seen_paths = set()
    for line_number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = stripped.split()
        if len(parts) != 2:
            fail(f"manifest line {line_number} is malformed: {stripped}")
        want_hash, rel_path = parts
        if not re.fullmatch(r"[0-9a-f]{64}", want_hash):
            fail(f"manifest line {line_number} has invalid hash: {want_hash}")
        if rel_path in seen_paths:
            fail(f"manifest duplicate path: {rel_path}")
        seen_paths.add(rel_path)
        entries.append((want_hash, rel_path))

    manifest_by_prefix = {prefix: set() for prefix in OLD_ROOT_PREFIXES}
    for want_hash, rel_path in entries:
        matched_prefix = None
        for prefix in OLD_ROOT_PREFIXES:
            if rel_path.startswith(prefix):
                matched_prefix = prefix
                manifest_by_prefix[prefix].add(rel_path)
                break
        if matched_prefix is None and rel_path != "talma_prereqs/ARC-PROPOSAL.md":
            fail(f"manifest path outside pinned roots: {rel_path}")
        actual_hash = sha256(root / rel_path)
        if actual_hash != want_hash:
            fail(f"old-root hash drift for {rel_path}: actual {actual_hash} expected {want_hash}")

    for prefix in OLD_ROOT_PREFIXES:
        base = root / prefix.rstrip("/")
        if not base.is_dir():
            fail(f"old root missing: {base}")
        actual_files = {
            path.relative_to(root).as_posix()
            for path in base.rglob("*")
            if path.is_file()
        }
        if actual_files != manifest_by_prefix[prefix]:
            missing = sorted(manifest_by_prefix[prefix] - actual_files)
            extra = sorted(actual_files - manifest_by_prefix[prefix])
            fail(
                f"old-root list drift for {prefix}: missing={missing} extra={extra}"
            )
    return len(entries)


def validate_root(root, new_root, marker):
    old_root_paths = (
        root / "talma_stdlib/lib",
        root / "talma_collections/lib",
        root / "talma_platform",
    )
    resolved_new = new_root.resolve()
    for old in old_root_paths:
        old_resolved = old.resolve()
        if resolved_new == old_resolved or resolved_new.is_relative_to(old_resolved):
            fail(f"new module root collides with pinned old root: {resolved_new} inside {old_resolved}")
    for old_pre in (
        root / "talma_stdlib/lib/std/pre",
        root / "talma_collections/lib/std/pre",
        root / "talma_platform/lib/std/pre",
    ):
        if old_pre.exists():
            fail(f"pinned old root contains reserved namespace path: {old_pre}")
    marker_path = pathlib.Path(marker)
    marker_text = read_text(marker_path, "root marker")
    marker_lower = marker_text.lower()
    for token in ("talma_prereqs/lib/", "std/pre/", "reserved"):
        if token not in marker_lower:
            fail(f"root marker missing required token: {token}")
    if not (resolved_new / "std" / "pre").is_dir():
        fail(f"new root missing std/pre namespace directory: {resolved_new}")


def validate_proposal(proposal_path, freeze_path):
    actual = sha256(proposal_path)
    if actual != BASELINE_PROPOSAL_SHA256:
        fail(
            f"ARC-PROPOSAL.md hash changed: actual {actual} expected baseline "
            f"{BASELINE_PROPOSAL_SHA256}"
        )
    freeze_text = read_text(freeze_path, "freeze readiness")
    recorded = []
    for line in freeze_text.splitlines():
        if "talma_prereqs/ARC-PROPOSAL.md" in line:
            recorded.extend(re.findall(r"[0-9a-f]{64}", line))
    if not recorded:
        fail("FREEZE_READINESS.md does not record talma_prereqs/ARC-PROPOSAL.md sha256")
    for value in recorded:
        if value != actual:
            fail(
                f"ARC-PROPOSAL.md hash does not match FREEZE_READINESS.md record: "
                f"actual {actual} recorded {value}"
            )
    return actual


def main():
    script_root = pathlib.Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description="Validate talma_r1 policy and registry")
    parser.add_argument("--root", default=str(script_root))
    parser.add_argument("--policy", default=None)
    parser.add_argument("--registry", default=None)
    parser.add_argument("--new-root", default=None)
    parser.add_argument("--marker", default=None)
    parser.add_argument("--manifest", default=None)
    parser.add_argument("--proposal", default=None)
    parser.add_argument("--freeze", default=None)
    args = parser.parse_args()

    root = pathlib.Path(args.root).resolve()
    policy_path = pathlib.Path(args.policy) if args.policy else root / "talma_prereqs/POLICY.md"
    registry_path = pathlib.Path(args.registry) if args.registry else root / "talma_prereqs/STRUCTURE-REGISTRY.md"
    new_root = pathlib.Path(args.new_root) if args.new_root else root / "talma_prereqs/lib"
    marker = pathlib.Path(args.marker) if args.marker else new_root / "std/pre/README.md"
    manifest = pathlib.Path(args.manifest) if args.manifest else root / "talma_r1/test/old_roots_manifest.tsv"
    proposal = pathlib.Path(args.proposal) if args.proposal else root / "talma_prereqs/ARC-PROPOSAL.md"
    freeze = pathlib.Path(args.freeze) if args.freeze else root / "talma_r1/FREEZE_READINESS.md"

    try:
        policy_len = validate_policy(policy_path)
        rows = validate_registry(registry_path)
        validate_root(root, new_root, marker)
        module_count = validate_coverage(rows, root, new_root)
        manifest_count = validate_manifest(manifest, root)
        proposal_hash = validate_proposal(proposal, freeze)
    except Failure as exc:
        print(f"REGISTRY CHECK FAIL: {exc}")
        sys.exit(1)

    print(
        "REGISTRY CHECK OK: "
        f"policy={policy_path} ({policy_len} bytes) "
        f"registry={registry_path} ({len(rows)} rows) "
        f"modules={module_count} manifest={manifest_count} files "
        f"new_root={new_root} proposal={proposal_hash}"
    )


if __name__ == "__main__":
    main()
