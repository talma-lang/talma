#!/usr/bin/env python3
"""Offline validator for the talma_x6 modular compiler tree, manifest, DAG, exports, verbatim partition, and x5 byte-identity copy."""

import argparse
import hashlib
import pathlib
import re
import sys
from collections import Counter

PARENT_REL = "talma_l1/src/compiler.talma"
PARENT_SHA = "4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b"

MOD_ORDER = (
    "cmp/base", "cmp/bytes", "cmp/types", "cmp/diag", "cmp/names",
    "cmp/lexer", "cmp/unroll", "cmp/borrow", "cmp/emit", "cmp/parser",
    "cmp/data", "cmp/prelude", "cmp/mono", "cmp/reuse", "cmp/typecheck",
    "cmp/elab", "cmp/rc", "cmp/loader", "compiler",
)
CMP_MODULES = MOD_ORDER[:-1]
EXPECTED_RANK = {
    "cmp/base": 0,
    "cmp/bytes": 0,
    "cmp/types": 1,
    "cmp/diag": 1,
    "cmp/names": 2,
    "cmp/lexer": 2,
    "cmp/unroll": 2,
    "cmp/borrow": 2,
    "cmp/emit": 2,
    "cmp/parser": 3,
    "cmp/data": 3,
    "cmp/prelude": 4,
    "cmp/mono": 3,
    "cmp/reuse": 3,
    "cmp/typecheck": 3,
    "cmp/elab": 4,
    "cmp/rc": 4,
    "cmp/loader": 4,
    "compiler": 5,
}
EXPECTED_DEPS = {
    "cmp/base": set(),
    "cmp/bytes": set(),
    "cmp/types": {"cmp/base", "cmp/bytes"},
    "cmp/diag": {"cmp/base", "cmp/bytes"},
    "cmp/names": {"cmp/base", "cmp/bytes", "cmp/types", "cmp/diag"},
    "cmp/lexer": {"cmp/base", "cmp/bytes", "cmp/types", "cmp/diag"},
    "cmp/unroll": {"cmp/base", "cmp/types"},
    "cmp/borrow": {"cmp/base", "cmp/bytes", "cmp/types"},
    "cmp/emit": {"cmp/base", "cmp/bytes", "cmp/types"},
    "cmp/parser": {"cmp/base", "cmp/bytes", "cmp/types", "cmp/diag"},
    "cmp/data": {"cmp/base", "cmp/bytes", "cmp/types", "cmp/diag", "cmp/names"},
    "cmp/prelude": {"cmp/base", "cmp/bytes", "cmp/types", "cmp/diag", "cmp/names", "cmp/lexer", "cmp/parser"},
    "cmp/mono": {"cmp/base", "cmp/bytes", "cmp/types", "cmp/diag", "cmp/names"},
    "cmp/reuse": {"cmp/base", "cmp/bytes", "cmp/types", "cmp/names", "cmp/borrow"},
    "cmp/typecheck": {"cmp/base", "cmp/bytes", "cmp/types", "cmp/diag"},
    "cmp/elab": {"cmp/base", "cmp/bytes", "cmp/types", "cmp/diag", "cmp/names", "cmp/data"},
    "cmp/rc": {"cmp/base", "cmp/bytes", "cmp/types", "cmp/names", "cmp/borrow", "cmp/reuse", "cmp/typecheck"},
    "cmp/loader": {"cmp/base", "cmp/bytes", "cmp/types", "cmp/diag", "cmp/lexer", "cmp/parser", "cmp/names"},
    "compiler": {"cmp/base", "cmp/types", "cmp/unroll", "cmp/emit", "cmp/data",
                 "cmp/prelude", "cmp/mono", "cmp/typecheck", "cmp/elab", "cmp/rc", "cmp/loader"},
}
EXPECTED_PATH = {
    "cmp/base": "lib/cmp/base.talma",
    "cmp/bytes": "lib/cmp/bytes.talma",
    "cmp/types": "lib/cmp/types.talma",
    "cmp/diag": "lib/cmp/diag.talma",
    "cmp/names": "lib/cmp/names.talma",
    "cmp/lexer": "lib/cmp/lexer.talma",
    "cmp/unroll": "lib/cmp/unroll.talma",
    "cmp/borrow": "lib/cmp/borrow.talma",
    "cmp/emit": "lib/cmp/emit.talma",
    "cmp/parser": "lib/cmp/parser.talma",
    "cmp/data": "lib/cmp/data.talma",
    "cmp/prelude": "lib/cmp/prelude.talma",
    "cmp/mono": "lib/cmp/mono.talma",
    "cmp/reuse": "lib/cmp/reuse.talma",
    "cmp/typecheck": "lib/cmp/typecheck.talma",
    "cmp/elab": "lib/cmp/elab.talma",
    "cmp/rc": "lib/cmp/rc.talma",
    "cmp/loader": "lib/cmp/loader.talma",
    "compiler": "src/compiler.talma",
}
MANIFEST_HEADER = ("module_id", "path", "rank", "deps", "exports", "forms", "tier")
EXPECTED_HEADER = ("record", "module_id", "ordinal", "source_start", "source_end", "a", "b", "c")
SAME_NAME_DATA = ("FnSig", "FnEntry", "DataEntry", "DefnEntry", "Program")
REASSIGNMENTS = (
    ("mlDiagState", "bytes", "cmp/diag"),
    ("expectIdent", "defn", "cmp/names"),
    ("typeToEmitTag", "defn", "cmp/types"),
    ("prependClosureParam", "defn", "cmp/types"),
    ("prependClosureParamGo", "defn", "cmp/types"),
    ("isUnderscore", "defn", "cmp/names"),
)
PRELUDE_INJECTORS = (
    "injectRcPrelude", "injectStrPrelude", "injectViewPrelude",
    "injectUtf8Prelude", "injectFmtPrelude",
)
# x2 reassignments carried; x4 moved prependClosureParam/prependClosureParamGo to cmp/types;
# x5 moves the five prelude injectors to cmp/prelude and isUnderscore to cmp/names.
X2_REASSIGNMENTS = (("mlDiagState", "cmp/diag"), ("expectIdent", "cmp/names"))


def fail(reason):
    print(f"X6 CHECK FAIL: {reason}")
    sys.exit(1)


def valid_module_id(s):
    if not s or s.endswith(".talma") or s.startswith("/") or s.endswith("/"):
        return False
    if "\\" in s or "\x00" in s or "$" in s:
        return False
    if any(ch.isspace() for ch in s):
        return False
    return all(seg not in ("", ".", "..") for seg in s.split("/"))


def parse_forms(text):
    """Scan top-level s-expressions respecting comments and string literals."""
    n = len(text)
    i = 0
    forms = []
    while i < n:
        while i < n:
            c = text[i]
            if c == ";":
                j = text.find("\n", i)
                i = n if j < 0 else j + 1
                continue
            if c in " \t\r\n":
                i += 1
                continue
            break
        if i >= n:
            break
        if text[i] != "(":
            fail(f"unexpected top-level text at offset {i}: {text[i:i+24]!r}")
        start = i
        depth = 0
        while i < n:
            c = text[i]
            if c == ";":
                j = text.find("\n", i)
                i = n if j < 0 else j + 1
                continue
            if c == '"':
                i += 1
                while i < n:
                    if text[i] == "\\":
                        i += 2
                        continue
                    if text[i] == '"':
                        i += 1
                        break
                    i += 1
                continue
            if c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    i += 1
                    break
            i += 1
        if depth != 0:
            fail(f"unbalanced top-level form at offset {start}")
        end = i
        form = text[start:end]
        first = form.split("\n", 1)[0]
        m = re.match(r"^\((defn|data|bytes|extern|use|export)\b", first)
        kind = m.group(1) if m else "other"
        name = "?"
        if kind in ("defn", "data", "bytes"):
            rest = first[len(kind) + 2:].lstrip()
            if rest.startswith("("):
                inner = rest[1:].lstrip()
                name = inner.split()[0].strip("()") if inner else "?"
            elif rest:
                name = rest.split()[0].strip("()")
        elif kind == "extern":
            mm = re.match(r'^\(extern\s+"([^"]+)"', first)
            name = mm.group(1) if mm else "?"
        elif kind == "use":
            mm = re.match(r'^\(use\s+"([^"]+)"\s*\)$', first)
            name = mm.group(1) if mm else "?"
        form_line = text.count("\n", 0, start) + 1
        form_end_line = text.count("\n", 0, end) + 1
        forms.append({
            "text": form,
            "kind": kind,
            "name": name,
            "first": first,
            "sha": hashlib.sha256(form.encode("utf-8")).hexdigest(),
            "line": form_line,
            "end_line": form_end_line,
        })
    return forms


def parse_manifest(path):
    if not path.is_file():
        fail(f"missing manifest: {path}")
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        fail("empty manifest")
    header = lines[0].split("\t")
    if tuple(header) != MANIFEST_HEADER:
        fail(f"manifest header differs: {header}")
    rows = []
    for i, line in enumerate(lines[1:], start=2):
        if line == "":
            fail(f"manifest row {i} is blank")
        fields = line.split("\t")
        if len(fields) != len(MANIFEST_HEADER):
            fail(f"manifest row {i} has {len(fields)} fields expected {len(MANIFEST_HEADER)}")
        row = dict(zip(MANIFEST_HEADER, fields))
        for k in MANIFEST_HEADER:
            if row[k].strip() == "":
                fail(f"manifest row {i} has blank field {k}")
        rows.append(row)
    return rows


def parse_expected(path):
    if not path.is_file():
        fail(f"missing expected module forms: {path}")
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        fail("empty expected module forms file")
    header = lines[0].split("\t")
    if tuple(header) != EXPECTED_HEADER:
        fail(f"expected module forms header differs: {header}")
    rows = {"module_form": [], "form": [], "extern": []}
    for i, line in enumerate(lines[1:], start=2):
        if line == "":
            fail(f"expected row {i} is blank")
        fields = line.split("\t")
        if len(fields) != len(EXPECTED_HEADER):
            fail(f"expected row {i} has {len(fields)} fields expected {len(EXPECTED_HEADER)}")
        row = dict(zip(EXPECTED_HEADER, fields))
        if row["record"] not in rows:
            fail(f"unknown expected record {row['record']!r} at row {i}")
        rows[row["record"]].append(row)
    return rows


def parse_csv_field(value, label):
    if value == "none":
        return []
    parts = value.split(",")
    if any(p.strip() == "" for p in parts):
        fail(f"blank {label} entry")
    if len(parts) != len(set(parts)):
        fail(f"duplicate {label} entry")
    return parts


def check_manifest_shape(rows):
    ids = []
    for i, row in enumerate(rows, start=2):
        mid = row["module_id"]
        if not valid_module_id(mid):
            fail(f"invalid module path at row {i}: {mid}")
        if mid.startswith("std/") or mid.startswith("std/pre/"):
            fail(f"module id collides with std namespace: {mid}")
        ids.append(mid)
    if len(ids) != len(set(ids)):
        seen = set()
        for mid in ids:
            if mid in seen:
                fail(f"duplicate module id: {mid}")
            seen.add(mid)
    if len(rows) != len(MOD_ORDER):
        fail(f"expected {len(MOD_ORDER)} module rows, got {len(rows)}")
    if set(ids) != set(MOD_ORDER):
        fail(f"module set differs: got {sorted(ids)} expected {sorted(MOD_ORDER)}")
    if tuple(ids) != MOD_ORDER:
        fail(f"manifest order differs: got {ids} expected {list(MOD_ORDER)}")
    by_id = {}
    for row in rows:
        mid = row["module_id"]
        if row["path"] != EXPECTED_PATH[mid]:
            fail(f"path differs for {mid}: {row['path']} expected {EXPECTED_PATH[mid]}")
        try:
            rank = int(row["rank"])
        except ValueError:
            fail(f"invalid rank for {mid}: {row['rank']}")
        if rank != EXPECTED_RANK[mid]:
            fail(f"rank differs for {mid}: got {rank} expected {EXPECTED_RANK[mid]}")
        if row["tier"] != ("root" if mid == "compiler" else "talma_x6"):
            fail(f"tier differs for {mid}: {row['tier']}")
        if mid == "compiler" and row["exports"] != "none":
            fail(f"root exports field must be none: {row['exports']}")
        deps = parse_csv_field(row["deps"], f"dependency for {mid}")
        if set(deps) != EXPECTED_DEPS[mid]:
            fail(f"dependency set differs for {mid}: got {sorted(deps)} expected {sorted(EXPECTED_DEPS[mid])}")
        for dep in deps:
            if dep not in MOD_ORDER or dep == mid:
                fail(f"invalid dependency {dep} for {mid}")
        by_id[mid] = {
            "row": row,
            "rank": rank,
            "deps": set(deps),
            "exports": None if row["exports"] == "none" else parse_csv_field(row["exports"], f"export for {mid}"),
            "forms_count": int(row["forms"]) if row["forms"].isdigit() else None,
        }
    indeg = {mid: 0 for mid in MOD_ORDER}
    children = {mid: [] for mid in MOD_ORDER}
    for mid, meta in by_id.items():
        for dep in meta["deps"]:
            children[dep].append(mid)
            indeg[mid] += 1
    queue = [m for m in MOD_ORDER if indeg[m] == 0]
    processed = 0
    while queue:
        cur = queue.pop(0)
        processed += 1
        for nxt in children[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    if processed != len(MOD_ORDER):
        fail("module dependency graph has a cycle")
    for mid, meta in by_id.items():
        for dep in meta["deps"]:
            if by_id[dep]["rank"] >= meta["rank"]:
                fail(f"dependency rank not strictly lower: {mid}({meta['rank']}) -> {dep}({by_id[dep]['rank']})")
    return by_id


def load_module_forms(by_id, tree, expected):
    actual = {}
    for mid in MOD_ORDER:
        path = tree / by_id[mid]["row"]["path"]
        if not path.is_file():
            fail(f"missing module file: {path}")
        forms = parse_forms(path.read_text(encoding="utf-8"))
        actual[mid] = {"path": path, "forms": forms, "module_forms": []}
        actual[mid]["module_forms"] = [f for f in forms if f["kind"] in ("use", "export")]
    exp_forms = {mid: [] for mid in MOD_ORDER}
    for row in expected["module_form"]:
        mid = row["module_id"]
        if mid not in exp_forms:
            fail(f"expected module form has unknown module: {mid}")
        exp_forms[mid].append(row)
    for mid in MOD_ORDER:
        exp_rows = sorted(exp_forms[mid], key=lambda r: int(r["ordinal"]))
        exp_lines = [r["b"] for r in exp_rows]
        got_lines = [f["text"] for f in actual[mid]["module_forms"]]
        if exp_lines != got_lines:
            fail(f"module forms differ for {mid}: got {got_lines} expected {exp_lines}")
        for f in actual[mid]["module_forms"]:
            if f["kind"] == "use":
                if not re.match(r'^\(use\s+"[^"]+"\)$', f["text"]):
                    fail(f"malformed use form in {mid}: {f['text']!r}")
                target = f["name"]
                if target.startswith("std/") or target.startswith("std/pre/"):
                    fail(f"std import not allowed in {mid}: {target}")
                if target not in MOD_ORDER:
                    fail(f"use target is not an x6 module in {mid}: {target}")
            elif f["kind"] == "export":
                if not re.match(r"^\(export\s+[A-Za-z_][A-Za-z0-9_ ]*\)$", f["text"]):
                    fail(f"malformed export form in {mid}: {f['text']!r}")
    return actual


def check_module_forms_only(rows, tree, expected):
    by_id = check_manifest_shape(rows)
    load_module_forms(by_id, tree, expected)
    print(f"X6 CHECK OK: module forms ({len(MOD_ORDER)} files, {len(expected['module_form'])} use/export forms exact)")


COPY_FROZEN = "frozen.clif"
X5_TREE_REL = "talma_x5"


def check_copy_identity(root, tree):
    """Require the x6 source tree and seed to be byte-identical to talma_x5."""
    base = root / X5_TREE_REL
    rels = [EXPECTED_PATH[mid] for mid in MOD_ORDER] + [COPY_FROZEN]
    for rel in rels:
        tpath = tree / rel
        bpath = base / rel
        if not tpath.is_file():
            fail(f"missing x6 copy file: {tpath}")
        if not bpath.is_file():
            fail(f"missing talma_x5 copy reference: {bpath}")
        tb = tpath.read_bytes()
        bb = bpath.read_bytes()
        if tb != bb:
            tsha = hashlib.sha256(tb).hexdigest()
            bsha = hashlib.sha256(bb).hexdigest()
            fail(f"x6 copy identity differs for {rel}: {len(tb)}/{tsha} expected talma_x5 {len(bb)}/{bsha}")
    print(f"X6 COPY IDENTITY OK: {len(rels)-1} source files + {COPY_FROZEN} byte-identical to talma_x5 ({len(rels)}/{len(rels)})")



def main():
    default_root = pathlib.Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(default_root))
    ap.add_argument("--manifest", default=None)
    ap.add_argument("--tree", default=None)
    ap.add_argument("--expected", default=None)
    ap.add_argument("--module-forms-only", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    tree = pathlib.Path(args.tree).resolve() if args.tree else root / "talma_x6"
    manifest = pathlib.Path(args.manifest).resolve() if args.manifest else tree / "test/module_manifest.tsv"
    expected_path = pathlib.Path(args.expected).resolve() if args.expected else tree / "test/expected_module_forms.tsv"
    if not manifest.is_file():
        fail(f"missing manifest: {manifest}")
    rows = parse_manifest(manifest)
    expected = parse_expected(expected_path)
    if args.module_forms_only:
        check_module_forms_only(rows, tree, expected)
        check_copy_identity(root, tree)
        return

    by_id = check_manifest_shape(rows)
    actual = load_module_forms(by_id, tree, expected)

    parent = root / PARENT_REL
    if not parent.is_file():
        fail(f"missing parent source: {parent}")
    ptext = parent.read_text(encoding="utf-8")
    psha = hashlib.sha256(ptext.encode("utf-8")).hexdigest()
    if psha != PARENT_SHA:
        fail(f"parent source hash differs: {psha}")
    pforms = parse_forms(ptext)
    if len(pforms) != 1244:
        fail(f"parent form count is {len(pforms)} expected 1244")
    if len(pforms) != len(expected["form"]) + len(expected["extern"]):
        fail(f"expected inventory count {len(expected['form']) + len(expected['extern'])} differs from parent forms {len(pforms)}")

    target_of = {}
    extern_targets = {}
    for row in expected["form"] + expected["extern"]:
        seq = int(row["ordinal"])
        if seq < 1 or seq > len(pforms):
            fail(f"inventory ordinal out of range: {seq}")
        if seq in target_of or seq in extern_targets:
            fail(f"duplicate inventory ordinal: {seq}")
        pf = pforms[seq - 1]
        if pf["sha"] != row["b"]:
            fail(f"inventory form hash differs at parent form {seq}")
        if str(pf["line"]) != row["source_start"] or str(pf["end_line"]) != row["source_end"]:
            fail(f"inventory form lines differ at parent form {seq}")
        if row["record"] == "form":
            if row["module_id"] not in MOD_ORDER:
                fail(f"inventory target module invalid at parent form {seq}: {row['module_id']}")
            if pf["kind"] == "extern":
                fail(f"inventory form row has extern parent form at {seq}")
            if row["a"] != f"{pf['kind']}:{pf['name']}":
                fail(f"inventory form kind/name differs at parent form {seq}")
            target_of[seq] = row["module_id"]
        else:
            if pf["kind"] != "extern":
                fail(f"inventory extern row has non-extern parent form at {seq}")
            if row["a"] != pf["name"]:
                fail(f"inventory extern name differs at parent form {seq}")
            targets = parse_csv_field(row["c"], f"extern targets at {seq}")
            if any(t not in MOD_ORDER for t in targets):
                fail(f"inventory extern targets invalid at {seq}: {row['c']}")
            extern_targets[seq] = set(targets)
    if len(target_of) != len(pforms) - len(extern_targets):
        fail("inventory does not cover every non-extern parent form exactly once")
    if len(extern_targets) != len([f for f in pforms if f["kind"] == "extern"]):
        fail("inventory does not cover every parent extern form")

    parent_nonextern = {f["sha"]: f for f in pforms if f["kind"] != "extern"}
    parent_extern_by_sha = {f["sha"]: f for f in pforms if f["kind"] == "extern"}
    if len(parent_nonextern) != len([f for f in pforms if f["kind"] != "extern"]):
        fail("duplicate parent non-extern form text")
    expected_per_mod = {mid: [] for mid in MOD_ORDER}
    for seq, mid in sorted(target_of.items()):
        expected_per_mod[mid].append(pforms[seq - 1])
    expected_extern_per_mod = {mid: [] for mid in MOD_ORDER}
    for seq, targets in sorted(extern_targets.items()):
        pf = pforms[seq - 1]
        for mid in targets:
            expected_extern_per_mod[mid].append(pf)

    same_name_hashes = {}
    for pf in pforms:
        if pf["kind"] == "data" and pf["name"] in SAME_NAME_DATA:
            same_name_hashes[pf["name"]] = pf["sha"]
    if set(same_name_hashes) != set(SAME_NAME_DATA):
        fail(f"same-name data forms missing in parent: {sorted(set(SAME_NAME_DATA) - set(same_name_hashes))}")

    for mid in MOD_ORDER:
        forms = actual[mid]["forms"]
        got_extern = []
        got_forms = []
        for f in forms:
            if f["kind"] in ("use", "export"):
                continue
            if f["kind"] == "extern":
                if f["sha"] not in parent_extern_by_sha:
                    fail(f"unexpected extern form in {mid}: {f['text'][:80]}")
                got_extern.append(f)
            else:
                got_forms.append(f)
        exp_ext_sha = [f["sha"] for f in expected_extern_per_mod[mid]]
        got_ext_sha = [f["sha"] for f in got_extern]
        if got_ext_sha != exp_ext_sha:
            fail(f"extern copies differ for {mid}: got {len(got_ext_sha)} expected {len(exp_ext_sha)}")
        exp_form_sha = [f["sha"] for f in expected_per_mod[mid]]
        got_form_sha = [f["sha"] for f in got_forms]
        if got_form_sha != exp_form_sha:
            cg = Counter(got_form_sha)
            ce = Counter(exp_form_sha)
            for sh, cnt in ce.items():
                if cg.get(sh, 0) == 0:
                    pf = next(f for f in pforms if f["sha"] == sh)
                    fail(f"missing form in {mid}: {pf['kind']}:{pf['name']} (parent line {pf['line']})")
                if cg.get(sh, 0) > 1:
                    pf = next(f for f in pforms if f["sha"] == sh)
                    fail(f"duplicated form in {mid}: {pf['kind']}:{pf['name']}")
            for sh in cg:
                if sh not in parent_nonextern:
                    fail(f"added or changed form in {mid}: {got_forms[got_form_sha.index(sh)]['text'][:80]}")
            fail(f"form inventory differs for {mid}")

    for mid in MOD_ORDER:
        shas = {f["sha"] for f in actual[mid]["forms"]}
        for nm, sh in same_name_hashes.items():
            if mid == "cmp/types" and sh not in shas:
                fail(f"same-name data form {nm} not verbatim in cmp/types")
            if mid != "cmp/types" and sh in shas:
                fail(f"same-name data form {nm} appears outside cmp/types")

    # Reassignment checks: carried x2/x3 reassignments and x4 reassignments match inventory.
    form_target_by_name = {}
    for seq, mid in target_of.items():
        pf = pforms[seq - 1]
        form_target_by_name.setdefault((pf["kind"], pf["name"]), []).append(mid)
    for name, kind, want_mid in REASSIGNMENTS:
        got = form_target_by_name.get((kind, name), [])
        if got != [want_mid]:
            fail(f"reassignment differs for {name}: got {got} expected {want_mid}")
    for name, want_mid in X2_REASSIGNMENTS:
        got = [m for (k, n), ms in form_target_by_name.items() if n == name for m in ms]
        if got != [want_mid]:
            fail(f"x2 reassignment differs for {name}: got {got} expected {want_mid}")
    for name in PRELUDE_INJECTORS:
        got = form_target_by_name.get(("defn", name), [])
        if got != ["cmp/prelude"]:
            fail(f"prelude injector differs for {name}: got {got} expected cmp/prelude")

    for mid in MOD_ORDER:
        defined = set()
        for f in actual[mid]["forms"]:
            if f["kind"] in ("defn", "data", "bytes"):
                defined.add(f["name"])
            if mid != "compiler" and f["kind"] == "defn" and f["name"] == "main":
                fail(f"non-root module may not define main: {mid}")
        export_forms = [f for f in actual[mid]["forms"] if f["kind"] == "export"]
        if mid == "compiler":
            if export_forms:
                fail("root must have no export form")
            if by_id[mid]["exports"] is not None:
                fail("root manifest exports must be none")
        else:
            if len(export_forms) != 1:
                fail(f"module {mid} must have exactly one export form")
            names = export_forms[0]["text"][len("(export "):-1].split()
            if by_id[mid]["exports"] != names:
                fail(f"export list mismatch for {mid}: manifest {by_id[mid]['exports']} form {names}")
            if names != sorted(names):
                fail(f"export list not sorted for {mid}")
            if len(names) != len(set(names)):
                fail(f"duplicate export name in {mid}")
            for nm in names:
                if nm == "main":
                    fail(f"non-root module may not export main: {mid}")
                if nm not in defined:
                    fail(f"exported name missing from module {mid}: {nm}")
        inv_count = len(expected_per_mod[mid])
        if by_id[mid]["forms_count"] != inv_count:
            fail(f"forms count differs for {mid}: manifest {by_id[mid]['forms_count']} expected {inv_count}")

    for mid in MOD_ORDER:
        use_targets = [f["name"] for f in actual[mid]["forms"] if f["kind"] == "use"]
        if len(use_targets) != len(set(use_targets)):
            fail(f"duplicate use target in {mid}")
        if set(use_targets) != by_id[mid]["deps"]:
            fail(f"dependency set differs from actual use edges for {mid}: uses {sorted(set(use_targets))} manifest {sorted(by_id[mid]['deps'])}")
        for tgt in use_targets:
            if by_id[tgt]["rank"] >= by_id[mid]["rank"]:
                fail(f"actual use edge rank not strictly lower: {mid} -> {tgt}")
    indeg = {mid: 0 for mid in MOD_ORDER}
    children = {mid: [] for mid in MOD_ORDER}
    for mid in MOD_ORDER:
        for tgt in by_id[mid]["deps"]:
            children[tgt].append(mid)
            indeg[mid] += 1
    queue = [m for m in MOD_ORDER if indeg[m] == 0]
    processed = 0
    while queue:
        cur = queue.pop(0)
        processed += 1
        for nxt in children[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    if processed != len(MOD_ORDER):
        fail("actual module dependency graph has a cycle")

    root_forms = actual["compiler"]["forms"]
    if not any(f["kind"] == "defn" and f["name"] == "main" for f in root_forms):
        fail("missing main definition in root module")
    if len([f for f in root_forms if f["kind"] == "defn" and f["name"] == "main"]) != 1:
        fail("root must define main exactly once")
    root_other = [f for f in root_forms if f["kind"] not in ("use", "export", "extern", "defn")]
    if root_other:
        fail(f"root module may contain only main plus use/extern forms: {root_other[0]['kind']}:{root_other[0]['name']}")
    root_nonmain = [f for f in root_forms if f["kind"] == "defn" and f["name"] != "main"]
    if root_nonmain:
        fail(f"root module has non-main defn: {root_nonmain[0]['name']}")
    for mid in MOD_ORDER:
        if mid == "compiler":
            continue
        if any(f["kind"] == "defn" and f["name"] == "main" for f in actual[mid]["forms"]):
            fail(f"non-root module defines main: {mid}")

    check_copy_identity(root, tree)
    n_module_forms = len(expected["module_form"])
    n_parent = len(pforms)
    n_forms = len(target_of)
    n_extern = len(extern_targets)
    print(
        f"X6 CHECK OK: {manifest} (18 cmp modules + root, ranks 0:2,1:2,2:5,3:5,4:4,root:5, "
        f"0 cycles, parent forms={n_parent} verbatim={n_forms} externs={n_extern}, "
        f"module forms={n_module_forms}, exports exact, no std imports)"
    )


if __name__ == "__main__":
    main()
