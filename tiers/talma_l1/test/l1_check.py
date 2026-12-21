#!/usr/bin/env python3
"""Offline structural validator for talma_l1: bounded loader diff and fixture inventory."""

import argparse
import difflib
import pathlib
import re
import sys

CHANGED_FORMS = {
    "mlAddLocal",
    "mlMergeEntryList",
    "mlBuildExportMap",
    "mlResolveGlobal",
    "mlRewriteTypeExpr",
    "mlRewritePatternBinders",
    "mlRewritePattern",
    "mlTargetIdentFor",
    "mlRewriteDataForm",
}

ADDED_FORMS = {
    "mlNsFindKindMatch",
    "mlNsFindType",
    "mlNsFindValue",
    "mlNsCountNameList",
    "mlNsCountName",
    "mlSameUnitPair",
    "mlDupAllow",
    "mlResolveGlobalKind",
    "mlTargetIdentForKind",
}

EXPECTED_FIXTURES = (
    "single/box.talma",
    "tree/src/main.talma",
    "tree/lib/cmp/t.talma",
    "reexport/src/main.talma",
    "reexport/lib/cmp/t.talma",
    "reexport/lib/cmp/u.talma",
    "faults/dup_defn.talma",
    "faults/dup_data.talma",
    "faults/defn_data.talma",
    "faults/dup_variant.talma",
    "faults/variant_other.talma",
    "faults/import_collision/src/main.talma",
    "faults/import_collision/lib/cmp/a.talma",
    "faults/import_collision/lib/cmp/b.talma",
    "faults/defn_import_type/src/main.talma",
    "faults/defn_import_type/lib/cmp/a.talma",
)

EXPECTED_TOKENS = {
    "faults/dup_defn.talma": "duplicate local name: f",
    "faults/dup_data.talma": "duplicate local name: T",
    "faults/defn_data.talma": "duplicate local name: T",
    "faults/dup_variant.talma": "duplicate local name: T",
    "faults/variant_other.talma": "duplicate local name: B",
    "faults/import_collision/src/main.talma": "import name collides with local or earlier import: V",
    "faults/defn_import_type/src/main.talma": "import name collides with local or earlier import: A",
}


def fail(reason):
    print(f"L1 CHECK FAIL: {reason}")
    sys.exit(1)


def split_forms(text):
    lines = text.splitlines(keepends=True)
    forms = {}
    order = []
    cur_name = None
    cur_lines = []
    for line in lines:
        if line.startswith("("):
            if cur_name is not None:
                forms[cur_name] = "".join(cur_lines)
            cur_lines = [line]
            m = re.match(r"^\((defn|data|bytes|extern|externData)\s+(.+)", line)
            if m:
                head = m.group(1)
                rest = m.group(2).lstrip()
                if head == "extern" or head == "externData":
                    name = rest.split()[0] if rest else "?"
                else:
                    if rest.startswith("("):
                        inner = rest[1:].lstrip()
                        name = inner.split()[0].strip("()") if inner else "?"
                    else:
                        name = rest.split()[0].strip("()")
                cur_name = f"{head}:{name}"
            else:
                cur_name = f"other:{line.strip()[:32]}"
            order.append(cur_name)
        else:
            if cur_name is not None:
                cur_lines.append(line)
    if cur_name is not None:
        forms[cur_name] = "".join(cur_lines)
    return forms, order


def parse_source(path, label):
    if not path.is_file():
        fail(f"missing {label}: {path}")
    return path.read_text(encoding="utf-8")


def check_manifest(root):
    mdir = root / "talma_l1/test/modsame"
    manifest = mdir / "manifest.tsv"
    if not manifest.is_file():
        fail(f"missing manifest: {manifest}")
    lines = manifest.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "path\trole\ttoken":
        fail("manifest header differs")
    rows = {}
    for i, line in enumerate(lines[1:], start=2):
        parts = line.split("\t")
        if len(parts) != 3:
            fail(f"manifest row {i} has {len(parts)} fields expected 3")
        path, role, token = parts
        if path in rows:
            fail(f"duplicate manifest path: {path}")
        rows[path] = (role, token)
        p = mdir / path
        if not p.is_file():
            fail(f"missing fixture: {p}")
        if role in ("positive", "fault"):
            if not p.read_text(encoding="utf-8").strip():
                fail(f"empty fixture: {p}")
    actual = {str(p.relative_to(mdir)) for p in mdir.rglob("*") if p.is_file() and p.name != "manifest.tsv"}
    if actual != set(EXPECTED_FIXTURES):
        fail(f"fixture inventory differs: got {sorted(actual)} expected {sorted(EXPECTED_FIXTURES)}")
    if set(rows) != set(EXPECTED_FIXTURES):
        fail(f"manifest path set differs: got {sorted(rows)} expected {sorted(EXPECTED_FIXTURES)}")
    for path, tok in EXPECTED_TOKENS.items():
        role, got = rows[path]
        if role != "fault":
            fail(f"manifest role for {path} is {role} expected fault")
        if got != tok:
            fail(f"manifest token for {path} is {got!r} expected {tok!r}")
    for path in EXPECTED_FIXTURES:
        role, _ = rows[path]
        if path in EXPECTED_TOKENS:
            if role != "fault":
                fail(f"fault fixture role differs for {path}: {role}")
        elif role not in ("positive", "positive_lib", "fault_lib"):
            fail(f"unexpected role for {path}: {role}")
    return len(rows)


def check_sources(x1_text, l1_text):
    if x1_text == l1_text:
        fail("l1 source is identical to x1 source")
    if re.search(r"^\((use|export)(\s|\()", l1_text, re.M):
        fail("l1 source has a top-level use/export form")
    x1_forms, _ = split_forms(x1_text)
    l1_forms, _ = split_forms(l1_text)
    added = sorted(set(l1_forms) - set(x1_forms))
    removed = sorted(set(x1_forms) - set(l1_forms))
    changed = sorted(k for k in set(x1_forms) & set(l1_forms) if x1_forms[k] != l1_forms[k])
    added_names = {k.split(":", 1)[1] for k in added if k.startswith("defn:")}
    removed_names = {k.split(":", 1)[1] for k in removed}
    changed_names = {k.split(":", 1)[1] for k in changed}
    if removed:
        fail(f"removed forms not allowed: {removed[:5]}")
    if not added_names.issubset(ADDED_FORMS):
        fail(f"added forms outside allowed helper set: {sorted(added_names - ADDED_FORMS)}")
    if not changed_names.issubset(CHANGED_FORMS):
        fail(f"changed forms outside allowed loader set: {sorted(changed_names - CHANGED_FORMS)}")
    if added_names != ADDED_FORMS:
        fail(f"added helper set differs: got {sorted(added_names)} expected {sorted(ADDED_FORMS)}")
    if changed_names != CHANGED_FORMS:
        fail(f"changed loader set differs: got {sorted(changed_names)} expected {sorted(CHANGED_FORMS)}")
    for k in added:
        if not k.startswith("defn:"):
            fail(f"added form is not a defn: {k}")
    diff = list(difflib.unified_diff(x1_text.splitlines(), l1_text.splitlines(), lineterm=""))
    minus = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))
    plus = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
    return changed_names, added_names, minus, plus


def main():
    default_root = pathlib.Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(default_root))
    ap.add_argument("--source-x1", default=None)
    ap.add_argument("--source-l1", default=None)
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    x1_path = pathlib.Path(args.source_x1) if args.source_x1 else root / "talma_x1/src/compiler.talma"
    l1_path = pathlib.Path(args.source_l1) if args.source_l1 else root / "talma_l1/src/compiler.talma"
    x1_text = parse_source(x1_path, "x1 source")
    l1_text = parse_source(l1_path, "l1 source")
    changed, added, minus, plus = check_sources(x1_text, l1_text)
    fixture_count = check_manifest(root)
    print(
        f"L1 CHECK OK: {l1_path} changed={len(changed)} added={len(added)} "
        f"diff_minus={minus} diff_plus={plus} added_helpers={','.join(sorted(added))} "
        f"fixtures={fixture_count} no_top_level_use_export"
    )


if __name__ == "__main__":
    main()
