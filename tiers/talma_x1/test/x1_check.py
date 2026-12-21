#!/usr/bin/env python3
"""Offline validator for the talma_x1 planned compiler module manifest, DAG, fixtures, and arc proposal."""

import argparse
import pathlib
import re
import sys

EXPECTED_MODULES = (
    "cmp/base", "cmp/bytes", "cmp/types", "cmp/diag", "cmp/names",
    "cmp/lexer", "cmp/parser", "cmp/data", "cmp/prelude", "cmp/mono", "cmp/elab",
    "cmp/unroll", "cmp/borrow", "cmp/reuse", "cmp/rc", "cmp/typecheck", "cmp/emit",
    "cmp/loader",
)

TIER_MODULES = {
    "talma_x2": ("cmp/base", "cmp/bytes", "cmp/types", "cmp/diag", "cmp/names"),
    "talma_x3": ("cmp/lexer", "cmp/parser", "cmp/data", "cmp/prelude", "cmp/mono", "cmp/elab"),
    "talma_x4": ("cmp/unroll", "cmp/borrow", "cmp/reuse", "cmp/rc", "cmp/typecheck", "cmp/emit"),
    "talma_x5": ("cmp/loader",),
}

ROOT_DEPS = {
    "cmp/base", "cmp/bytes", "cmp/types", "cmp/data", "cmp/prelude", "cmp/mono",
    "cmp/elab", "cmp/unroll", "cmp/rc", "cmp/typecheck", "cmp/emit", "cmp/loader",
}

FIXTURES = (
    "talma_x1/test/modsupport/src/main.talma",
    "talma_x1/test/modsupport/lib/cmp/util.talma",
    "talma_x1/test/modsupport/lib/cmp/shape.talma",
    "talma_x1/test/modsupport/faults/cycle/src/main.talma",
    "talma_x1/test/modsupport/faults/cycle/lib/cmp/a.talma",
    "talma_x1/test/modsupport/faults/cycle/lib/cmp/b.talma",
    "talma_x1/test/modsupport/faults/invalid/src/main.talma",
    "talma_x1/test/modsupport/faults/missing/src/main.talma",
    "talma_x1/test/modsupport/faults/private/src/main.talma",
    "talma_x1/test/modsupport/faults/private/lib/cmp/hidden.talma",
    "talma_x1/test/modsupport/faults/stdin_use.talma",
)

PROPOSAL_TOKENS = (
    "talma_x1", "talma_x2", "talma_x3", "talma_x4", "talma_x5",
    "talma_xN/src/compiler.talma", "talma_xN/lib/", "import cycle:", "use requires a file root",
) + EXPECTED_MODULES

HEADER = ("module_id", "path_template", "rank", "deps", "tier", "exports")


def fail(reason):
    print(f"X1 CHECK FAIL: {reason}")
    sys.exit(1)


def valid_module_id(s):
    if not s or s.endswith(".talma") or s.startswith("/") or s.endswith("/"):
        return False
    if "\\" in s or "\x00" in s or "$" in s:
        return False
    return all(seg not in ("", ".", "..") for seg in s.split("/"))


def parse_pinned_std(root):
    policy = root / "talma_prereqs/POLICY.md"
    if not policy.is_file():
        fail(f"missing pinned list: {policy}")
    text = policy.read_text(encoding="utf-8")
    m = re.search(r"existing `std/\*` module name \(([^)]*)\)", text, re.S)
    if not m:
        fail("cannot read pinned std module list")
    names = re.findall(r"`([a-z_]+)`", m.group(1))
    if len(names) != 19:
        fail(f"pinned std module list has {len(names)} names expected 19")
    return set(names)


def parse_pinned_pre(root):
    closure = root / "talma_prereqs/ARC-CLOSURE.md"
    if not closure.is_file():
        fail(f"missing pinned list: {closure}")
    text = closure.read_text(encoding="utf-8")
    names = sorted(set(re.findall(r"^\| `talma_prereqs/lib/std/pre/([a-z_]+)\.talma` \|", text, re.M)))
    if len(names) != 5:
        fail(f"pinned std/pre module list has {len(names)} names expected 5")
    return set(names)


def parse_manifest(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        fail("empty manifest")
    header = lines[0].split("\t")
    if tuple(header) != HEADER:
        fail(f"manifest header differs: {header}")
    rows = []
    for i, line in enumerate(lines[1:], start=2):
        if line == "":
            fail(f"row {i} is blank")
        fields = line.split("\t")
        if len(fields) != 6:
            fail(f"row {i} has {len(fields)} fields expected 6")
        row = dict(zip(HEADER, fields))
        for name in HEADER:
            if row[name].strip() == "":
                fail(f"row {i} has blank field {name}")
        rows.append(row)
    return rows


def main():
    default_root = pathlib.Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(default_root))
    ap.add_argument("--manifest", default=None)
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    manifest = pathlib.Path(args.manifest) if args.manifest else root / "talma_x1/test/module_manifest.tsv"
    if not manifest.is_file():
        fail(f"missing manifest: {manifest}")

    rows = parse_manifest(manifest)

    ids = []
    for i, row in enumerate(rows, start=2):
        mid = row["module_id"]
        if not valid_module_id(mid):
            fail(f"invalid module path at row {i}: {mid}")
        if any(ch.isspace() for ch in mid):
            fail(f"invalid module path at row {i}: whitespace in {mid!r}")
        ids.append(mid)
    seen = set()
    for mid in ids:
        if mid in seen:
            fail(f"duplicate module id: {mid}")
        seen.add(mid)

    root_rows = [r for r in rows if r["module_id"] == "compiler"]
    if len(root_rows) == 0:
        fail("missing root row: compiler")
    if len(root_rows) > 1:
        fail("duplicate root row: compiler")
    root_row = root_rows[0]

    std_names = parse_pinned_std(root)
    pre_names = parse_pinned_pre(root)
    for mid in ids:
        if mid.startswith("std/pre/") and mid[len("std/pre/"):] in pre_names:
            fail(f"module id collides with pinned std/pre module: {mid}")
        if mid.startswith("std/") and mid[len("std/"):] in std_names:
            fail(f"module id collides with pinned std module: {mid}")

    cmp_rows = [r for r in rows if r["module_id"] != "compiler"]
    if len(cmp_rows) != 18:
        fail(f"expected 18 cmp modules, got {len(cmp_rows)}")
    if set(r["module_id"] for r in cmp_rows) != set(EXPECTED_MODULES):
        got = sorted(r["module_id"] for r in cmp_rows)
        fail(f"module set differs from planned 18: {got}")

    for r in cmp_rows:
        mid = r["module_id"]
        name = mid[len("cmp/"):]
        want_path = f"talma_xN/lib/cmp/{name}.talma"
        if r["path_template"] != want_path:
            fail(f"path template differs for {mid}: {r['path_template']} expected {want_path}")
    if root_row["path_template"] != "talma_xN/src/compiler.talma":
        fail(f"root path template differs: {root_row['path_template']}")

    ranks = {}
    for r in rows:
        mid = r["module_id"]
        try:
            ranks[mid] = int(r["rank"])
        except ValueError:
            fail(f"invalid rank for {mid}: {r['rank']}")
    if ranks["compiler"] != 5:
        fail(f"root rank is {ranks['compiler']} expected 5")
    if root_row["exports"] != "main":
        fail(f"root entry must be main only: {root_row['exports']}")
    if root_row["tier"] != "root":
        fail(f"root tier is {root_row['tier']} expected root")

    tier_seen = {}
    for r in cmp_rows:
        mid = r["module_id"]
        tier = r["tier"]
        if tier not in TIER_MODULES:
            fail(f"unknown extraction tier for {mid}: {tier}")
        tier_seen.setdefault(tier, []).append(mid)
    for tier, expected in TIER_MODULES.items():
        got = sorted(tier_seen.get(tier, []))
        if got != sorted(expected):
            fail(f"extraction tier {tier} differs: got {got} expected {sorted(expected)}")
        if len(got) != len(expected):
            fail(f"extraction tier {tier} count is {len(got)} expected {len(expected)}")

    def deps_of(row):
        d = row["deps"].strip()
        if d == "none":
            return []
        parts = [p.strip() for p in d.split(",")]
        if any(p == "" for p in parts):
            fail(f"blank dependency entry for {row['module_id']}")
        return parts

    for r in rows:
        mid = r["module_id"]
        ds = deps_of(r)
        for dep in ds:
            if dep not in ranks:
                fail(f"missing dependency {dep} for {mid}")
            if ranks[dep] >= ranks[mid]:
                fail(f"dependency rank not strictly lower: {mid}({ranks[mid]}) -> {dep}({ranks[dep]})")

    if set(deps_of(root_row)) != ROOT_DEPS:
        fail(f"root dependencies differ: {sorted(deps_of(root_row))}")

    # Kahn topological check over the manifest rows.
    indeg = {mid: 0 for mid in ranks}
    children = {mid: [] for mid in ranks}
    for r in rows:
        mid = r["module_id"]
        for dep in deps_of(r):
            children[dep].append(mid)
            indeg[mid] += 1
    queue = [mid for mid in ranks if indeg[mid] == 0]
    processed = 0
    while queue:
        cur = queue.pop(0)
        processed += 1
        for nxt in children[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    if processed != len(ranks):
        fail("module dependency graph has a cycle")

    for rel in FIXTURES:
        p = root / rel
        if not p.is_file():
            fail(f"missing fixture: {p}")

    proposal = root / "talma_compiler/ARC-PROPOSAL.md"
    if not proposal.is_file():
        fail(f"missing proposal: {proposal}")
    ptext = proposal.read_text(encoding="utf-8")
    for tok in PROPOSAL_TOKENS:
        if tok not in ptext:
            fail(f"proposal missing token: {tok}")

    rank_counts = {}
    for r in rows:
        if r["module_id"] != "compiler":
            rank_counts[int(r["rank"])] = rank_counts.get(int(r["rank"]), 0) + 1
    rank_summary = ",".join(f"{k}:{rank_counts[k]}" for k in sorted(rank_counts))
    print(
        f"X1 CHECK OK: {manifest} (18 cmp modules + root, ranks {rank_summary}, "
        f"0 cycles, tiers x2=5 x3=6 x4=6 x5=1, fixtures=11, proposal tokens={len(PROPOSAL_TOKENS)})"
    )


if __name__ == "__main__":
    main()
