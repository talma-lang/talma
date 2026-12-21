#!/usr/bin/env python3
"""Offline validator for the talma_d1 surface-decision tree, manifest, DAG, exports, verbatim partition, x7 byte-identity copy, and decision record."""

import argparse
import hashlib
import os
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
    print(f"D1 CHECK FAIL: {reason}")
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
        if row["tier"] != ("root" if mid == "compiler" else "talma_d1"):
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
                    fail(f"use target is not a d1 module in {mid}: {target}")
            elif f["kind"] == "export":
                if not re.match(r"^\(export\s+[A-Za-z_][A-Za-z0-9_ ]*\)$", f["text"]):
                    fail(f"malformed export form in {mid}: {f['text']!r}")
    return actual


def check_module_forms_only(rows, tree, expected):
    by_id = check_manifest_shape(rows)
    load_module_forms(by_id, tree, expected)
    print(f"D1 CHECK OK: module forms ({len(MOD_ORDER)} files, {len(expected['module_form'])} use/export forms exact)")


COPY_FROZEN = "frozen.clif"
X6_TREE_REL = "talma_x7"


def check_copy_identity(root, tree):
    """Require the d1 source tree and seed to be byte-identical to talma_x7."""
    base = root / X6_TREE_REL
    rels = [EXPECTED_PATH[mid] for mid in MOD_ORDER] + [COPY_FROZEN]
    for rel in rels:
        tpath = tree / rel
        bpath = base / rel
        if not tpath.is_file():
            fail(f"missing d1 copy file: {tpath}")
        if not bpath.is_file():
            fail(f"missing talma_x7 copy reference: {bpath}")
        tb = tpath.read_bytes()
        bb = bpath.read_bytes()
        if tb != bb:
            tsha = hashlib.sha256(tb).hexdigest()
            bsha = hashlib.sha256(bb).hexdigest()
            fail(f"d1 copy identity differs for {rel}: {len(tb)}/{tsha} expected talma_x7 {len(bb)}/{bsha}")
    print(f"D1 COPY IDENTITY OK: {len(rels)-1} source files + {COPY_FROZEN} byte-identical to talma_x7 ({len(rels)}/{len(rels)})")




CLOSURE_HEADINGS = (
    "## 1. Status and scope",
    "## 2. Delivered tiers and ladder amendment",
    "## 3. Module boundary DAG, partition, reassignments, exports, and externs",
    "## 4. Discriminating self-host fixed point",
    "## 5. Seed chain and old-tier reproductions",
    "## 6. Inherited gate preservation, gate adaptations, and CI timeout",
    "## 7. Findings and risks disposition",
    "## 8. Closure criteria and evidence",
    "## 9. Plan pointer and non-claims",
)

TIER_FACTS = {
    "talma_x1": {
        "record": ("talma_x1/PROPOSAL.md", "talma_x1/FREEZE_READINESS.md"),
        "gate": "talma_x1/check-step.sh",
        "merge": "ac5f2951387edad2d2f99a2c8c1b1f620e6603ae",
        "parent": "talma_r10/frozen.clif",
        "seed_size": "1111902",
        "seed_sha": "2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b",
        "delta": "0",
        "src_lines": "12208",
        "src_bytes": "629075",
        "src_sha": "f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77",
        "gate_lines": "17804",
        "gate_bytes": "1065738",
        "gate_sha": "4bc55f038b81ddb242eaf5833482479f85ac358b4c43b1ce45fe9649cad947c4",
    },
    "talma_l1": {
        "record": ("talma_l1/PROPOSAL.md", "talma_l1/FREEZE_READINESS.md"),
        "gate": "talma_l1/check-step.sh",
        "merge": "a72bd0942768ab8c8adddcc37bc0db01d8ec32bb",
        "parent": "talma_x1/frozen.clif",
        "seed_size": "1120553",
        "seed_sha": "b5ee717ca4faef4ebc0cb1f616c709446e05f053aaf975413bfaacc07399c024",
        "delta": "+8651",
        "src_lines": "12282",
        "src_bytes": "632261",
        "src_sha": "4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b",
        "gate_lines": "18259",
        "gate_bytes": "1104677",
        "gate_sha": "876b04497a40737f824ec13dc3eb3c48e7e3222af800ad61965d5bf496cc4aee",
    },
    "talma_x2": {
        "record": ("talma_x2/PROPOSAL.md", "talma_x2/FREEZE_READINESS.md"),
        "gate": "talma_x2/check-step.sh",
        "merge": "0a21d7651a648d1fc5b69d1c03263c6c15287bfb",
        "parent": "talma_l1/frozen.clif",
        "seed_size": "1225483",
        "seed_sha": "54bdc3d13d2b331d1128d48c690146ef574a5ce431fb1cfbab49c44d88a793ae",
        "delta": "+104930",
        "src_lines": "11037",
        "src_bytes": "519166",
        "src_sha": "a0948206a25dfad616ca5c42d70ea582dfcf75444f7ebcb0507d25eee54d932e",
        "gate_lines": "18920",
        "gate_bytes": "1152116",
        "gate_sha": "01af6de9845f24c26e3bedd765b0a397ca4e8b507595d357b9023672305f1f73",
    },
    "talma_x3": {
        "record": ("talma_x3/PROPOSAL.md", "talma_x3/FREEZE_READINESS.md"),
        "gate": "talma_x3/check-step.sh",
        "merge": "de012603f33d71cf989134c773bfb1954dee116e",
        "parent": "talma_x2/frozen.clif",
        "seed_size": "1227801",
        "seed_sha": "560f8f9f7198386026c533723d471fad0c9fa8598c8613d00650af118f38b9da",
        "delta": "+2318",
        "src_lines": "7533",
        "src_bytes": "353326",
        "src_sha": "3360a5480c77f232f0b0c5a77d9728860ef12725b7f26bf401d616d88dc87118",
        "gate_lines": "19598",
        "gate_bytes": "1202478",
        "gate_sha": "6f27490deddbab53f45b116a8b841e1d60faf6c77ae49009e0d3c197b36bf410",
    },
    "talma_x4": {
        "record": ("talma_x4/PROPOSAL.md", "talma_x4/FREEZE_READINESS.md"),
        "gate": "talma_x4/check-step.sh",
        "merge": "07d648473785564a942c01be2b0e0e92e6cee5a8",
        "parent": "talma_x3/frozen.clif",
        "seed_size": "1230571",
        "seed_sha": "60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d",
        "delta": "+2770",
        "src_lines": "1974",
        "src_bytes": "84432",
        "src_sha": "1a58497597bb974ae8911a660f5f1ca8d64af34b1fdff06153d7d29edf7e25ad",
        "gate_lines": "20345",
        "gate_bytes": "1256048",
        "gate_sha": "f54184796ad2dcb256c969b0f966d5324c6867b470a033e031dd02003e738cd8",
    },
    "talma_x5": {
        "record": ("talma_x5/PROPOSAL.md", "talma_x5/FREEZE_READINESS.md"),
        "gate": "talma_x5/check-step.sh",
        "merge": "b4ccb520666bfa2c0601df3e1ff1a441570185e9",
        "parent": "talma_x4/frozen.clif",
        "seed_size": "1232448",
        "seed_sha": "85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4",
        "delta": "+1877",
        "src_lines": "96",
        "src_bytes": "5164",
        "src_sha": "e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b",
        "gate_lines": "21115",
        "gate_bytes": "1313212",
        "gate_sha": "64479376ebaf37e5b1d1fb3c76177a4e7b40904ded155d7f745d7037359e6e3e",
    },
    "talma_x6": {
        "record": ("talma_x6/PROPOSAL.md", "talma_x6/FREEZE_READINESS.md"),
        "gate": "talma_x6/check-step.sh",
        "merge": "91ae3708d5b6e4596cd320e845623ae77a59105f",
        "parent": "talma_x5/frozen.clif",
        "seed_size": "1232448",
        "seed_sha": "85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4",
        "delta": "0",
        "src_lines": "96",
        "src_bytes": "5164",
        "src_sha": "e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b",
        "gate_lines": "21968",
        "gate_bytes": "1378467",
        "gate_sha": "a43dc9d673e3814ab3105b8a52708bc8969273bf09066a6f3147d5d91fb45923",
    },
    "talma_x7": {
        "record": ("talma_compiler/ARC-CLOSURE.md", "talma_x7/PROPOSAL.md", "talma_x7/FREEZE_READINESS.md"),
        "gate": "talma_x7/check-step.sh",
        "parent": "talma_x6/frozen.clif",
        "seed_size": "1232448",
        "seed_sha": "85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4",
        "delta": "0",
        "src_lines": "96",
        "src_bytes": "5164",
        "src_sha": "e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b",
        "gate_lines": None,
        "gate_bytes": None,
        "gate_sha": None,
    },
}

GATE_FACT_PREFIXES = (
    ("talma_r10", ("17384", "1034262", "c2122d6d")),
    ("talma_r8", ("16959", "1004978", "cc011c21")),
    ("talma_r7", ("16459", "964521", "a013581a")),
    ("talma_x1", ("17804", "1065738", "4bc55f03")),
    ("talma_l1", ("18259", "1104677", "876b0449")),
    ("talma_x2", ("18920", "1152116", "01af6de9")),
    ("talma_x3", ("19598", "1202478", "6f27490d")),
    ("talma_x4", ("20345", "1256048", "f5418479")),
    ("talma_x5", ("21115", "1313212", "64479376")),
    ("talma_x6", ("21968", "1378467", "a43dc9d6")),
)

MANDATORY_FINDINGS = (
    ("blind m1 fixed point",),
    ("56 top-level", "67 fault-helper"),
    ("873 source defns", "1125 emitted functions"),
    ("stdin `use` rejection contract",),
    ("post-loader diagnostics", "err_late_arity"),
    ("externdata", "0 compiler forms"),
    ("builtin, core-type, and prelude-extern",),
    ("f1 lexer", "errnonascii"),
    ("f2 utf-8-only",),
    ("f3 data-without-malloc", "ptr"),
    ("m9a", "m9b", "poison"),
    ("g10 fault algebra",),
    ("prelude-scan conservatism", "formsuse"),
    ("c1/c2", "mfl 5 1 4", "owned_diag_helper_param.talma"),
    ("champ", "mfl 17 14 3"),
    ("vtfindbytag",),
    ("map string (result string error)",),
    ("bufpushdec", "i64`-min"),
    ("compiler buffer process-lifetime exceptions", "bufgrow", "listgrow", "readall"),
    ("deep-stack compiler continuations",),
    ("ci check duration variance", "9m20s", "14m20s", "14m00s"),
    ("proposed dag cycle", "unrecorded loader change"),
    ("module loader scaling",),
    ("x7 no merge commit claimed pre-merge", "merge-maintained ledger"),
    ("x7 closure-record consistency", "x7d"),
)

FORBIDDEN_TOKENS = (
    "architect", "implementer", "auditor", "orchestrator", "authorized",
    "autonomous", "run id", "workflow run", "stop threshold", "stop condition",
    "budget", "goal list", "stop boundary",
)


def cnorm(text):
    return re.sub(r"\s+", " ", text.replace("`", "")).strip().lower()


def parse_sections(text):
    lines = text.splitlines()
    found = {}
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped in CLOSURE_HEADINGS:
            found[stripped] = i
    missing = [h for h in CLOSURE_HEADINGS if h not in found]
    if missing:
        fail(f"closure missing required section: {missing[0]}")
    order = [found[h] for h in CLOSURE_HEADINGS]
    if order != sorted(order):
        fail("closure sections are not in required order")
    out = {}
    for h in CLOSURE_HEADINGS:
        start = found[h] + 1
        end = len(lines)
        for j in range(start, len(lines)):
            if lines[j].startswith("## "):
                end = j
                break
        out[h] = "\n".join(lines[start:end])
    return out


def md_tables(text):
    tables = []
    cur = []
    for line in text.splitlines():
        if line.strip().startswith("|"):
            cur.append(line)
        else:
            if cur:
                tables.append(cur)
                cur = []
    if cur:
        tables.append(cur)
    out = []
    for raw in tables:
        rows = []
        for line in raw:
            if re.match(r"^\|[\s\-:|]+\|$", line.strip()):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows.append(cells)
        if rows:
            out.append(rows)
    return out


def find_md_table(text, required_headers):
    for rows in md_tables(text):
        header = [cnorm(c) for c in rows[0]]
        if all(any(req in cell for cell in header) for req in required_headers):
            return header, rows[1:]
    return None, []


def table_col(header, name):
    name = cnorm(name)
    for i, cell in enumerate(header):
        if name in cell:
            return i
    return None


def read_text_file(path, label):
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {label} {path}: {exc}")


def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_closure(root, closure_path):
    if not closure_path.is_file():
        fail(f"missing closure record: {closure_path}")
    text = read_text_file(closure_path, "closure record")
    if not text.strip():
        fail(f"empty closure record: {closure_path}")
    secs = parse_sections(text)
    flat = cnorm(text)
    lower = text.lower()

    for tok in FORBIDDEN_TOKENS:
        if tok in lower:
            fail(f"closure carries forbidden role/process/run-id/stop-boundary token: {tok}")

    # Section 1: status and scope.
    for tok in (
        "frozen by talma_x7", "arc-proposal.md", "§4.9", "docs/tool_language_plan.md",
        "b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8",
        "e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16",
        "parent seed is talma_x6/frozen.clif", "byte-identically",
        "talma_x7/frozen.clif", "closes at talma_x7/frozen.clif", "delta 0",
        "no compiler source, seed, loader semantics, or runtime behavior change",
        "no performance claim", "scope falsifier",
    ):
        if tok not in flat:
            fail(f"closure status/scope missing token: {tok}")

    # Section 2: delivered tiers and ladder amendment.
    s2 = secs[CLOSURE_HEADINGS[1]]
    header, rows = find_md_table(s2, (
        "tier", "gate record path", "merge commit", "parent seed", "seed size",
        "seed sha256", "seed delta", "source lines", "source bytes",
        "source sha256", "gate lines", "gate bytes", "gate sha256",
    ))
    if header is None:
        fail("closure missing delivered-tier table")
    col = {}
    for name in (
        "tier", "decision and record paths", "gate record path", "merge commit",
        "parent seed", "seed size", "seed sha256", "seed delta", "source lines",
        "source bytes", "source sha256", "gate lines", "gate bytes", "gate sha256",
    ):
        col[name] = table_col(header, name)
        if col[name] is None:
            fail(f"delivered-tier table missing column: {name}")
    by_tier = {}
    for row in rows:
        if len(row) != len(header):
            fail("delivered-tier table row has wrong field count")
        tier = cnorm(row[col["tier"]]).strip()
        if tier in by_tier:
            fail(f"duplicate delivered tier row: {tier}")
        by_tier[tier] = row
    expected_tiers = ("talma_x1", "talma_l1", "talma_x2", "talma_x3",
                      "talma_x4", "talma_x5", "talma_x6", "talma_x7")
    for tier in expected_tiers:
        if tier not in by_tier:
            fail(f"delivered-tier table missing {tier}")
    if set(by_tier) != set(expected_tiers):
        extra = sorted(set(by_tier) - set(expected_tiers))
        fail(f"delivered-tier table has unexpected row: {extra[0]}")
    for tier in expected_tiers:
        facts = TIER_FACTS[tier]
        row = by_tier[tier]
        def cell(name):
            return row[col[name]].strip().strip("`")
        rec = row[col["decision and record paths"]]
        for rel in facts["record"]:
            if rel not in rec:
                fail(f"{tier} row missing record path: {rel}")
            if not (root / rel).is_file():
                fail(f"{tier} missing record file: {rel}")
        gate = cell("gate record path")
        if gate != facts["gate"]:
            fail(f"{tier} gate record path is {gate}")
        gp = root / gate
        if not gp.is_file() or not os.access(gp, os.X_OK):
            fail(f"{tier} gate record missing or not executable: {gate}")
        merge_cell = row[col["merge commit"]].strip()
        merge = merge_cell.strip("`")
        if tier == "talma_x7":
            if re.search(r"\b[0-9a-f]{40}\b", merge_cell.lower()):
                fail("talma_x7 row claims a merge commit pre-merge")
            if "not claimed pre-merge" not in merge_cell.lower() or "merge-maintained ledger" not in merge_cell.lower():
                fail("talma_x7 row missing no-pre-merge-claim ledger statement")
        else:
            if merge != facts["merge"]:
                fail(f"{tier} merge commit differs: {merge}")
        if cell("parent seed") != facts["parent"]:
            fail(f"{tier} parent seed differs: {cell('parent seed')}")
        if not (root / facts["parent"]).is_file():
            fail(f"{tier} parent seed file missing: {facts['parent']}")
        if cell("seed size") != facts["seed_size"]:
            fail(f"{tier} seed size differs: {cell('seed size')}")
        if cell("seed sha256") != facts["seed_sha"]:
            fail(f"{tier} seed sha256 differs: {cell('seed sha256')}")
        if cell("seed delta") != facts["delta"]:
            fail(f"{tier} seed delta differs: {cell('seed delta')}")
        seedp = root / tier / "frozen.clif"
        if not seedp.is_file():
            fail(f"{tier} frozen seed missing")
        if str(seedp.stat().st_size) != facts["seed_size"]:
            fail(f"{tier} seed size differs from frozen file")
        if file_sha(seedp) != facts["seed_sha"]:
            fail(f"{tier} seed sha256 differs from frozen file")
        if cell("source lines") != facts["src_lines"]:
            fail(f"{tier} source lines differ: {cell('source lines')}")
        if cell("source bytes") != facts["src_bytes"]:
            fail(f"{tier} source bytes differ: {cell('source bytes')}")
        if cell("source sha256") != facts["src_sha"]:
            fail(f"{tier} source sha256 differs: {cell('source sha256')}")
        srcp = root / tier / "src/compiler.talma"
        if not srcp.is_file():
            fail(f"{tier} source file missing")
        src_bytes = srcp.read_bytes()
        if str(src_bytes.count(b"\n")) != facts["src_lines"]:
            fail(f"{tier} source lines differ from source file")
        if str(len(src_bytes)) != facts["src_bytes"]:
            fail(f"{tier} source bytes differ from source file")
        if hashlib.sha256(src_bytes).hexdigest() != facts["src_sha"]:
            fail(f"{tier} source sha256 differs from source file")
        gate_lines = cell("gate lines")
        gate_bytes = cell("gate bytes")
        gate_sha = cell("gate sha256")
        if tier == "talma_x7":
            actual_lines = str(sum(1 for _ in open(gp, "rb")))
            actual_bytes = str(gp.stat().st_size)
            actual_sha = file_sha(gp)
            if gate_lines in ("", "X7_GATE_LINES") or gate_lines != actual_lines:
                fail(f"{tier} gate lines differ: {gate_lines} expected {actual_lines}")
            if gate_bytes in ("", "X7_GATE_BYTES") or gate_bytes != actual_bytes:
                fail(f"{tier} gate bytes differ: {gate_bytes} expected {actual_bytes}")
            if gate_sha in ("", "X7_GATE_SHA") or gate_sha != actual_sha:
                fail(f"{tier} gate sha256 differs: {gate_sha} expected {actual_sha}")
        else:
            if gate_lines != facts["gate_lines"]:
                fail(f"{tier} gate lines differ: {gate_lines}")
            if gate_bytes != facts["gate_bytes"]:
                fail(f"{tier} gate bytes differ: {gate_bytes}")
            if gate_sha != facts["gate_sha"]:
                fail(f"{tier} gate sha256 differs: {gate_sha}")

    s2n = cnorm(s2)
    for tok in (
        "ladder amendment provenance", "arc-amendment.md",
        "e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16",
        "inserted talma_l1 between talma_x1 and talma_x2",
        "4a06caf6d5a95e3e32ec6e351e8c141d9a59ade9",
        "talma_x2 through talma_x7", "retained unchanged",
        "f6f836b8", "4d121a76", "e357c7f2",
    ):
        if tok not in s2n:
            fail(f"delivered tiers/ladder amendment missing token: {tok}")

    # Section 3: DAG, partition, reassignments, exports, externs.
    s3 = secs[CLOSURE_HEADINGS[2]]
    s3n = cnorm(s3)
    manifest_path = root / "talma_x7/test/module_manifest.tsv"
    rows_m = parse_manifest(manifest_path)
    by_id = check_manifest_shape(rows_m)
    header, mrows = find_md_table(s3, ("module", "rank", "direct dependencies", "forms", "exported surface"))
    if header is None:
        fail("closure missing module DAG table")
    mcol = {k: table_col(header, k) for k in ("module", "rank", "direct dependencies", "forms", "exported surface")}
    for k, v in mcol.items():
        if v is None:
            fail(f"module DAG table missing column: {k}")
    seen_mods = set()
    for row in mrows:
        if len(row) != len(header):
            fail("module DAG table row has wrong field count")
        mid = cnorm(row[mcol["module"]]).replace(" (root)", "").strip()
        if mid not in MOD_ORDER:
            fail(f"module DAG table unknown module: {mid}")
        if mid in seen_mods:
            fail(f"module DAG table duplicate module: {mid}")
        seen_mods.add(mid)
        info = by_id[mid]
        if row[mcol["rank"]].strip().strip("`") != str(info["rank"]):
            fail(f"module DAG table rank differs for {mid}")
        dep_cell = row[mcol["direct dependencies"]].replace("`", "")
        deps = set() if cnorm(dep_cell) == "none" else {d.strip() for d in dep_cell.split(",") if d.strip()}
        if deps != info["deps"]:
            fail(f"module DAG table dependencies differ for {mid}: {sorted(deps)} expected {sorted(info['deps'])}")
        if row[mcol["forms"]].strip().strip("`") != str(info["forms_count"]):
            fail(f"module DAG table forms differ for {mid}")
        exp_cell = row[mcol["exported surface"]]
        exp_names = info["exports"] or []
        if not exp_names:
            if "none" not in cnorm(exp_cell):
                fail(f"module DAG table root exports must be none")
        else:
            if f"{len(exp_names)} name" not in exp_cell:
                fail(f"module DAG table export count differs for {mid}")
            if "module_manifest.tsv" not in exp_cell:
                fail(f"module DAG table export cell missing manifest reference for {mid}")
            if exp_names[0] not in exp_cell:
                fail(f"module DAG table export cell missing surface name for {mid}")
    if seen_mods != set(MOD_ORDER):
        missing = sorted(set(MOD_ORDER) - seen_mods)
        fail(f"module DAG table missing module: {missing[0]}")

    for tok in (
        "19 rows", "talma_x7/test/module_manifest.tsv", "ranks are 0:2,1:2,2:5,3:5,4:4,root:5",
        "0 cycles", "12282", "632261", "4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b",
        "1244 top-level forms", "1234 non-extern", "10 parent externs", "19 byte-identical copies",
        "92e61129cdf105c5300f859686dc5a938324dff93117607fd3d2a795250da8b8",
        "1344 lines", "99 module_form", "10 extern", "1234 form", "sum of per-module form counts is 1234",
        "std/*", "std/pre/*", "usable normalized relative module ids", "mlDiagState", "cmp/diag",
        "expectident", "typeToEmitTag".lower(), "prependClosureParam".lower(),
        "prependClosureParamGo".lower(), "adding the cmp/bytes edge", "isunderscore",
        "injectRcPrelude", "injectStrPrelude", "injectViewPrelude", "injectUtf8Prelude",
        "injectFmtPrelude", "cmp/prelude", "rank 4", "cmp/loader", "159", "seven dependencies",
        "mlloadprogram", "root module holds only main", "11 (use ...)", "write extern",
        "cmp/bytes is not root-imported", "malloc 10", "free 0", "memcpy 1",
        "memcmp 2", "read 1", "write 2", "open 1", "close 1", "exit 1", "fputs 0",
        "total 19 byte-identical extern copies",
    ):
        if tok.lower() not in s3n:
            fail(f"module DAG/partition/externs section missing token: {tok}")

    # Section 4: discriminating self-host fixed point.
    s4 = secs[CLOSURE_HEADINGS[3]]
    s4n = cnorm(s4)
    for tok in (
        "loader_mapping", "loader_mangle", "loader_search", "loader_cycle",
        "(mladdexportentry mod e line col)", "(mlmanglename 68", "(mlmanglename 69",
        "(mlappendpairs roots1 idirs)", "(mlappendpairs idirs roots1)",
        "(if (icmpne cyc 0)", "(if 0", "match-nonempty", "compile/assemble/link",
        "private or unimported name", "e$$", "d$$cmp_2floader$$mlloadprogram",
        "mod_prio", "err_cycle_direct", "import cycle:", "positive control",
        "x6 presence fail", "tier differs", "missing manifest", "mlhexchar",
        "before-failing x5", "talma_x6/freeze_readiness.md", "x6d", "x6e",
    ):
        if tok.lower() not in s4n:
            fail(f"discriminating fixed-point section missing token: {tok}")

    # Section 5: seed chain and old-tier reproductions.
    s5 = secs[CLOSURE_HEADINGS[4]]
    s5n = cnorm(s5)
    for tok in (
        "talma_x1", "talma_l1", "talma_x2", "talma_x3", "talma_x4", "talma_x5",
        "talma_x6", "talma_x7", "+8651", "+104930", "+2318", "+2770", "+1877",
        "delta 0", "clif_a == clif_b", "clif_b == clif_c", "same",
        "self-reproduction", "1133", "1134", "%main(", "881", "^function %d$$",
        "zero ^;@target", "zero checked prelude/marker", "d$$cmp_2floader$$mlloadprogram",
        "d$$compiler$$", "18/18", "o5", "o6", "r1", "r2", "r3", "r4", "r5",
        "r6", "r7", "r8", "r10", "x1", "l1", "x2", "x3", "x4", "x5", "x6",
        "20/20",
    ):
        if tok.lower() not in s5n:
            fail(f"seed chain/reproduction section missing token: {tok}")

    # Section 6: gate preservation, adaptations, CI timeout.
    s6 = secs[CLOSURE_HEADINGS[5]]
    s6n = cnorm(s6)
    for tok in (
        "56 top-level", "19 inherited current-tree", "42-row", "23 frozen-source",
        "67 fault-helper", "44", "23", "49 literal", "12 old-tier", "1 l1",
        "cached x2/x3/x4/x5/x6", "19 stale-gate sed arms", "14 inherited doc/ci",
        "33 old-root", "11 frozen prerequisite", "shared current-source self-emit",
        "single-file shared emit keyed by the x1 source hash", "cached tree reproductions",
        "current-tree module-form memo", "content-keyed fault-compiler cache",
        "builder/p binary hash", "target path", "original content hash",
        "mutated content hash", "exact-key hits", "runtime and fault outcomes are never cached",
        "no timing assertion", "from 15 to 20", "platform-arm64 stays at 15",
        "9m20s", "14m20s", "9m52s", "13m24s", "12m44s", "13m31s",
        "1m44s", "2m49s", "14m00s", "correctness-only",
        "x7_hashes", "freeze_readiness.md pin table",
    ):
        if tok not in s6n:
            fail(f"gate preservation/timeout section missing token: {tok}")
    for tier, toks in GATE_FACT_PREFIXES:
        for t in toks:
            if t not in s6n:
                fail(f"gate facts section missing {tier} fact token: {t}")

    # Section 7: findings table.
    s7 = secs[CLOSURE_HEADINGS[6]]
    header, frows = find_md_table(s7, ("finding", "disposition", "owner", "reproducer or pointer", "trigger", "falsifier"))
    if header is None:
        fail("closure missing findings table")
    fcol = {k: table_col(header, k) for k in ("finding", "disposition", "owner", "reproducer or pointer", "trigger", "falsifier")}
    for k, v in fcol.items():
        if v is None:
            fail(f"findings table missing column: {k}")
    parsed_rows = []
    for row in frows:
        if len(row) != len(header):
            fail("findings table row has wrong field count")
        cells = [row[fcol[k]].strip() for k in ("finding", "disposition", "owner", "reproducer or pointer", "trigger", "falsifier")]
        if any(not c for c in cells):
            fail("findings table row has blank field")
        parsed_rows.append((row, cnorm(" ".join(row))))
    if len(parsed_rows) < len(MANDATORY_FINDINGS):
        fail("findings table has fewer rows than mandatory findings")
    for keywords in MANDATORY_FINDINGS:
        matched = False
        for row, joined in parsed_rows:
            if all(cnorm(k) in joined for k in keywords):
                matched = True
                break
        if not matched:
            fail(f"findings table missing mandatory finding: {keywords[0]}")

    # Section 8: closure criteria and evidence.
    s8 = secs[CLOSURE_HEADINGS[7]]
    s8n = cnorm(s8)
    header, crows = find_md_table(s8, ("closure criterion", "evidence pointer"))
    if header is None:
        fail("closure missing closure-criteria table")
    ccol = {k: table_col(header, k) for k in ("closure criterion", "evidence pointer")}
    if ccol["closure criterion"] is None or ccol["evidence pointer"] is None:
        fail("closure-criteria table missing required column")
    if len(crows) < 8:
        fail("closure-criteria table has fewer than 8 criteria")
    for row in crows:
        if len(row) != len(header):
            fail("closure-criteria table row has wrong field count")
        if not row[ccol["closure criterion"]].strip() or not row[ccol["evidence pointer"]].strip():
            fail("closure-criteria table row has blank field")
    for tok in (
        "arc-proposal.md", "§4.9", "every ladder tier", "proposal.md", "freeze_readiness",
        "exit 0", "inherited gates", "6 pass", "rule-drop", "old-root",
        "prerequisite", "fixed point", "module boundary dag", "18", "cmp/*",
        "no cycle", "manifest", "export", "discriminating", "four named",
        "loader_mapping", "match-nonempty", "compile/link", "before-failing",
        "source-changing tier", "source and module sizes", "seed size",
        "parent seed", "findings disposition", "no finding deleted",
        "performance claim", "performance_discipline.md", "closure record",
        "talma_compiler/arc-closure.md", "plan pointer", "closure falsifier",
    ):
        if tok not in s8n:
            fail(f"closure criteria section missing token: {tok}")

    # Section 9: plan pointer and non-claims.
    s9 = secs[CLOSURE_HEADINGS[8]]
    s9n = cnorm(s9)
    for tok in (
        "docs/tool_language_plan.md", "closed through talma_x7",
        "talma_compiler/arc-closure.md", "phase 1 item 5", "named-tool-need rule",
        "phase-2 order", "bdu", "bfd", "bjq", "bgrep",
        "no compiler source or seed change", "no loader semantics change",
        "no performance claim", "no runtime benchmark row",
        "no item 4, item 5, or item 6 implementation", "no phase-2 implementation",
        "no module semantics beyond m1", "no externdata change",
        "no post-loader diagnostic change", "no compiler-buffer release",
        "no deep-stack continuation change", "no new .talma under talma_prereqs/lib/",
        "state.md is not edited", "no talma_x8/",
    ):
        if tok not in s9n:
            fail(f"plan pointer/non-claims section missing token: {tok}")

    print(
        f"X7 CLOSURE CHECK OK: {closure_path} (9 sections, 8 tiers, 19 modules, "
        f"{len(parsed_rows)} findings, {len(crows)} closure criteria)"
    )


DECISION_HEADINGS = (
    "## 1. Status, authority, and scope",
    "## 2. Options considered and decision",
    "## 3. First-tool code shapes",
    "## 4. Tradeoff evaluation",
    "## 5. Implementation path for item 5, item 6, and phase 2",
    "## 6. Falsifiers and revisit triggers",
    "## 7. Plan pointer and non-claims",
)
TRADEOFF_HEADINGS = (
    "### (a) Ergonomics, readability, and ceremony",
    "### (b) Error-proneness",
    "### (c) Parser and existing compiler reuse",
    "### (d) S-expression reader compatibility",
    "### (e) Migration cost from existing Talma-language code and tests",
    "### (f) Performance and size impact",
    "### (g) Effect on language, tooling, and gates",
)
SHAPE_FACTS = {
    "bdu": ("talma_d1/test/shapes/bdu_shape.talma", "BDU_SHAPE entries=3 total=22 max=12"),
    "bjq": ("talma_d1/test/shapes/bjq_shape.talma", "BJQ_SHAPE ints=2 sum=12 strs=1 chars=2"),
    "bfd": ("talma_d1/test/shapes/bfd_shape.talma", "BFD_SHAPE ok=1 errs=1 total=7 code=6"),
    "bgrep": ("talma_d1/test/shapes/bgrep_shape.talma", "BGREP_SHAPE lines=2 hits=5 bytes=15 sum=1477"),
}
DECISION_FORBIDDEN_TOKENS = (
    "architect", "implementer", "auditor", "orchestrator", "authorized",
    "autonomous", "run id", "workflow run", "stop threshold", "stop condition",
    "budget", "goal list", "stop boundary",
)
DECISION_REQUIRED_TOKENS = (
    "phase 1 item 4", "108–110", "402–403", "docs/tool_language_plan.md",
    "surface choice", "talma_compiler/arc-closure.md", "byte-identical",
    "no compiler source", "no parser", "named-tool-need rule", "p2", "gadts",
    "typeclasses", "effect rows", "refinement types", "deferred",
    "no performance claim", "scope falsifier", "option a", "brace-scoped surface",
    "option b", "keep s-expressions for the first tools", "rationale",
    "alternatives", "decision falsifier", "bdu", "bfd", "bjq", "bgrep",
    "illustrative", "non-compiling", "design sketches",
    "not parsed or compiled by the existing compiler", "errbadbyte",
    "no json parser or serializer", "no regex or glob",
    "ergonomics", "readability", "ceremony", "error-proneness",
    "parenthesis balance", "parser and existing compiler reuse",
    "zero parser change", "lexer", "surface", "loader",
    "s-expression reader compatibility", "dual-reader", "migration cost",
    "performance and size impact", "no runtime performance claim",
    "no timing measurement", "docs/performance_discipline.md",
    "effect on language, tooling, and gates", "self-host bootstrap",
    "fixed point", "seed chain", "module loader", "talma_build.sh",
    "assembler", "baseline commit", "6c2e8ce", "1280", "856579", "42637105",
    "94667", "19 files", "1234 parent forms", "99 module forms",
    "git ls-tree", "git show", "falsifier", "revisit trigger", "reopen condition",
    "decision stays in force", "owner:", "resolves the surface choice open item",
    "item 5 is next", "phase-2 order", "phase 2 keeps the recorded order",
    "no item 5 library", "no float type or operation",
    "no item 6 performance primitive", "no phase-2 tool implementation",
    "no p2, gadts, typeclasses, effect rows, or refinement types",
    "no new .talma module under talma_prereqs/lib/", "state.md is not edited",
    "arc-proposal.md", "arc-amendment.md", "arc-closure.md", "no talma_x8/",
    "no performance claim without", "no new language feature",
)
SEXPR_PATH_TOKENS = (
    "built on the existing s-expression surface", "no parser/surface work",
    "no parser", "no surface work", "item 5", "named-tool-need rule",
    "revisit trigger", "phase-2 order", "phase 2 keeps the recorded order",
    "bdu", "bfd", "bjq", "bgrep",
)
BRACE_PATH_TOKENS = (
    "bridge", "reader", "parser", "surface", "loader", "bootstrap",
    "fixed point", "migration", "deferred",
)


def shape_stats(path):
    text = read_text_file(path, "shape fixture")
    toks = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c == ";":
            j = text.find("\n", i)
            i = n if j < 0 else j + 1
            continue
        if c.isspace():
            i += 1
            continue
        if c in "()":
            toks.append(c)
            i += 1
            continue
        if c == '"':
            j = i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == '"':
                    j += 1
                    break
                j += 1
            toks.append(text[i:j])
            i = j
            continue
        j = i
        while j < n and (not text[j].isspace()) and text[j] not in '();"':
            j += 1
        toks.append(text[i:j])
        i = j
    depth = 0
    forms = 0
    for t in toks:
        if t == "(":
            depth += 1
            if depth == 1:
                forms += 1
        elif t == ")":
            depth -= 1
    return {
        "lines": text.count("\n"),
        "bytes": len(text.encode("utf-8")),
        "forms": forms,
        "lpar": toks.count("("),
        "rpar": toks.count(")"),
        "tokens": len(toks),
    }


def parse_decision_sections(text):
    lines = text.splitlines()
    found = {}
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped in DECISION_HEADINGS:
            found[stripped] = i
    missing = [h for h in DECISION_HEADINGS if h not in found]
    if missing:
        fail(f"decision missing required section: {missing[0]}")
    extras = [line.strip() for line in lines if line.strip().startswith("## ") and line.strip() not in DECISION_HEADINGS]
    if extras:
        fail(f"decision has extra section: {extras[0]}")
    order = [found[h] for h in DECISION_HEADINGS]
    if order != sorted(order):
        fail("decision sections are not in required order")
    out = {}
    for h in DECISION_HEADINGS:
        start = found[h] + 1
        end = len(lines)
        for j in range(start, len(lines)):
            if lines[j].startswith("## "):
                end = j
                break
        out[h] = "\n".join(lines[start:end])
    return out


def check_decision(root, decision_path):
    if not decision_path.is_file():
        fail(f"missing decision record: {decision_path}")
    text = read_text_file(decision_path, "decision record")
    if not text.strip():
        fail(f"empty decision record: {decision_path}")
    secs = parse_decision_sections(text)
    flat = cnorm(text)
    lower = text.lower()

    for tok in DECISION_FORBIDDEN_TOKENS:
        if tok in lower:
            fail(f"decision carries forbidden role/process/run-id/stop-boundary token: {tok}")

    brace_stmt = text.lower().count("**decision:** brace-scoped surface")
    sexpr_stmt = text.lower().count("**decision:** keep s-expressions for the first tools")
    if brace_stmt + sexpr_stmt != 1 or (brace_stmt and sexpr_stmt):
        fail("decision must contain exactly one explicit **Decision:** statement")
    chosen = "brace" if brace_stmt else "sexpr"

    for tok in DECISION_REQUIRED_TOKENS:
        if tok not in flat:
            fail(f"decision missing required token: {tok}")

    for h in TRADEOFF_HEADINGS:
        if h not in secs and h not in text:
            fail(f"decision missing tradeoff heading: {h}")
    for h in TRADEOFF_HEADINGS:
        idx = text.find(h)
        if idx < 0:
            fail(f"decision missing tradeoff heading: {h}")
        nxt = text.find("\n### ", idx + 1)
        end = len(text) if nxt < 0 else nxt
        if "falsifier" not in text[idx:end].lower():
            fail(f"tradeoff section missing falsifier: {h}")

    s3 = secs[DECISION_HEADINGS[2]]
    header, rows = find_md_table(s3, ("tool", "committed fixture path", "exact output line", "lines", "bytes", "forms", "tokens"))
    if header is None:
        fail("decision missing fixture measurement table")
    def exact_col(name):
        for i, cell in enumerate(header):
            if cnorm(cell) == name:
                return i
        return None
    col = {name: exact_col(name) for name in ("tool", "committed fixture path", "exact output line", "lines", "bytes", "forms", "(", ")", "tokens")}
    for name, idx in col.items():
        if idx is None:
            fail(f"fixture measurement table missing column: {name}")
    seen = {}
    for row in rows:
        if len(row) != len(header):
            fail("fixture measurement table row has wrong field count")
        tool = cnorm(row[col["tool"]])
        if tool not in SHAPE_FACTS:
            fail(f"fixture table unknown tool: {tool}")
        if tool in seen:
            fail(f"fixture table duplicate tool: {tool}")
        seen[tool] = row
        rel, want_out = SHAPE_FACTS[tool]
        if row[col["committed fixture path"]].strip().strip("`") != rel:
            fail(f"fixture table path differs for {tool}")
        if row[col["exact output line"]].strip().strip("`") != want_out:
            fail(f"fixture table output differs for {tool}")
        fp = root / rel
        if not fp.is_file():
            fail(f"missing fixture file: {fp}")
        st = shape_stats(fp)
        for key, ckey in (("lines", "lines"), ("bytes", "bytes"), ("forms", "forms"),
                          ("lpar", "("), ("rpar", ")"), ("tokens", "tokens")):
            got = row[col[ckey]].strip().strip("`")
            if got != str(st[key]):
                fail(f"fixture table {key} count differs for {tool}: {got} expected {st[key]}")
    if set(seen) != set(SHAPE_FACTS):
        fail(f"fixture table missing tools: {sorted(set(SHAPE_FACTS) - set(seen))}")

    if chosen == "sexpr":
        for tok in SEXPR_PATH_TOKENS:
            if tok not in flat:
                fail(f"decision missing s-expression follow-on token: {tok}")
    else:
        for tok in BRACE_PATH_TOKENS:
            if tok not in flat:
                fail(f"decision missing brace follow-on token: {tok}")

    print(f"D1 DECISION CHECK OK: {decision_path} (7 sections, 4 shapes, 7 tradeoffs)")

def main():
    default_root = pathlib.Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(default_root))
    ap.add_argument("--manifest", default=None)
    ap.add_argument("--tree", default=None)
    ap.add_argument("--expected", default=None)
    ap.add_argument("--module-forms-only", action="store_true")
    ap.add_argument("--decision", default=None)
    ap.add_argument("--decision-only", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    decision_path = pathlib.Path(args.decision).resolve() if args.decision else root / "talma_surface/SURFACE-DECISION.md"
    if args.decision_only:
        check_decision(root, decision_path)
        return
    tree = pathlib.Path(args.tree).resolve() if args.tree else root / "talma_d1"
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
    check_decision(root, decision_path)
    n_module_forms = len(expected["module_form"])
    n_parent = len(pforms)
    n_forms = len(target_of)
    n_extern = len(extern_targets)
    print(
        f"D1 CHECK OK: {manifest} (18 cmp modules + root, ranks 0:2,1:2,2:5,3:5,4:4,root:5, "
        f"0 cycles, parent forms={n_parent} verbatim={n_forms} externs={n_extern}, "
        f"module forms={n_module_forms}, exports exact, no std imports)"
    )


if __name__ == "__main__":
    main()
