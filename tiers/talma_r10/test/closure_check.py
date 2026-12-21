#!/usr/bin/env python3
"""Offline validator for talma_prereqs/ARC-CLOSURE.md and the arc closure tree."""

import argparse
import hashlib
import os
import pathlib
import re
import sys

REQUIRED_SECTIONS = (
    "## 1. Status and scope",
    "## 2. Delivered tiers",
    "## 3. Final structure and mutability policy",
    "## 4. Final structure registry",
    "## 5. Decisions and falsifiers",
    "## 6. Measurements",
    "## 7. Findings disposition",
    "## 8. Old-root and frozen-record verification",
    "## 9. Closure criteria and falsifier",
    "## 10. Plan pointer",
)

EXPECTED_MERGE = {
    "talma_r1": "f643a5dcaf99e73cc9f6855ba2f22e2d16da9cb7",
    "talma_r2": "728fd942e09eda5a96769225b21c153ef30c1ce7",
    "talma_r3": "ff1aadf566e904edc9694ec94c153e8b61f85611",
    "talma_r4": "90abdc8c294ed24ab45d5957cbd0291d8478e6ad",
    "talma_r5": "8cad04edc9a24ca811ae52516ecb1207f493aa34",
    "talma_r6": "352b806ef537c47aa960df2603a082d93f8981ce",
    "talma_r7": "858aa4a7bb46a8e240bdfdcb92cc540e3644b691",
    "talma_r8": "392b9acc0be4f6ba199b94b5f6b9a647827cc122",
}

SEED_SIZE = "1111902"
SEED_SHA = "2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b"
SOURCE_LINES = "12208"
SOURCE_BYTES = "629075"
SOURCE_SHA = "f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77"

POLICY_RULES = (
    "public collections are immutable by default",
    "internal transients that never escape are allowed behind module boundaries",
    "exposed mutable types are named and their mutability is frozen explicitly",
    "persistent apis and linear or transient mutable builders sit behind module boundaries",
    "does not assume lifetimes or type-level linearity",
    "one ownership model is single-sourced across the compiler and libraries",
    "the compiler is a customer of the same policy",
)

OWNERSHIP_RULES = (
    "public persistent values carry automatic reference-count drop",
    "private transients that never escape are allowed behind module boundaries",
    "raw backing handles use single-owner explicit release",
    "borrowed and unowned raw",
    "is immutable and rc-owned;",
    "error-path",
    "alias bindings stay live together",
    "extern boundary responsibility",
    "the transient-builder conversion/free rule",
    "compiler and library rules agree except for recorded compiler-local process-lifetime exceptions",
)

NEW_REGISTRY_ROWS = (
    "StringView boundary helpers",
    "deep-stack worklist/flat-walker/bounded-guard",
    "single-sourced ownership contract",
    "generic and JSON probe contracts",
    "fixture-local output helper contract",
    "conservative T18 reuse-gate contract",
)

DECISIONS = (
    "r1 policy/registry/root",
    "r2 numeric/float model and comparator total order",
    "r3 owned/drop-tracked element storage",
    "r4 collection failure channel",
    "r5 map/set verdict and T18 re-probe",
    "r6 view/slice and boundary-aware semantics",
    "r7 deep-stack-safety strategy",
    "r8 single-sourced ownership and compiler-as-customer",
    "r9 skip decision (no trigger)",
)

MEASUREMENT_TOKENS = (
    "ulimit -c 0",
    "ulimit -v 4000000",
    "ulimit -v 32000000",
    "timeout 60",
    "n = 9",
    "quiet",
    "min",
    "median",
    "variance",
    "output equality",
    "10%",
    "r5-canon",
    "store.i64",
    "exit 7",
    "malloc == free",
    "live == 0",
    "malloc > 0",
    "error summary: 0 errors",
    "instrument limits",
    "no performance claim",
    "not phase-2 tool benchmarks",
    "1024",
    "16384",
    "262144",
    "512",
    "8192",
    "131072",
    "result 28",
    "result 62",
    "mfl 4 4 0 128",
    "mfl 8 8 0 256",
    "mfl 7 7 0 224",
    "mfl 14 14 0 448",
    "mfl 5 1 4",
    "0, 1, 16, 256, 4096, 4097, 65536, 262144, 1048576",
)

FINDINGS = (
    "boundary-aware views and slicing",
    "stringview reuse/transmute excluded",
    "stringcopy api reconciliation",
    "hash map versus avl trees",
    "owned/drop-tracked element arrays",
    "comparator contract error",
    "json error channel and result interaction",
    "stat allocation cost",
    "deep structural recursion stack safety",
    "compiler single-file self-modularization",
    "t18 reuse non-fire on array/buffer",
    "parent snapshot and historical gate constraints",
    "f3 data-without-malloc",
    "bufpushdec i64-min literal defect",
    "f1 lexer errnonascii unreachable",
    "f2 utf-8-only byte transport",
    "m9a poison byte-tail fix",
    "g10 fault algebra",
    "prelude-scan conservatism",
    "direct string-literal valgrind temporaries",
    "noncharacter/normalization/collation policy",
    "validator/json error channel and result interaction",
    "long-as-universal bridge",
    "view type_tag unread",
    "vtfindbytag cross-type tag collision",
    "c1 generic field-accessor direct surface calls",
    "c1/c2 heap-data helper parameter and drop-placement behavior",
    "bufpushdec/f1/m9/g10/prelude findings combined fixture discipline",
    "stat allocation and closed-handle/single-threaded scratch constraints",
    "envgetr pointer lifetime; writeall zero-progress and partial-write count; closed-handle ub",
    "writeallr partial-write and zero-progress count limit",
    "c7 exit in non-tail if value with i32 first parameter",
    "g5 valgrind host condition",
    "default build-driver second root",
    "s4 capacity traps / no result capacity channel",
    "api/module-root and old-root gate constraints",
    "phase-2 tool benchmarks, thresholds, and bdu readiness",
    "owned-storage.md §4 empty array/buffer explicit-free wording",
    "talma_r3/results.md raw_array_buffer.talma growth-pointer overstatement",
    "numeric-comparator.md path wording",
    "talma_platform/arc-proposal.md wording",
    "r6 process wording and view-semantics.md size note",
    "r5 diagnostics readme compile note",
    "r5 r5_run_mut compile-failure note",
    "r7 tail-recursive adt builder observation",
    "champ collision/list path-copy leak",
    "vtfindbytag cross-type tag collision and second-instantiation reuse non-fire",
    "map string (result string error) monomorphization depth",
    "compiler buffer process-lifetime exceptions",
    "compiler self-modularization separate arc",
    "phase-2 benchmarks and bdu readiness",
)

CLOSURE_CRITERIA = (
    "every tier gate record",
    "inherited gates, model corpus, and fixed point green",
    "old-root hash and exact list unchanged",
    "every prerequisite obligation decided",
    "every carried finding disposition",
    "no performance claim without full record",
)

FROZEN_RECORDS = {
    "talma_prereqs/POLICY.md": "d5684134a186fa8a7808185c944d192045efde33768720980cec2f166c0e43c6",
    "talma_prereqs/STRUCTURE-REGISTRY.md": "fc86c1965dbe8c236f179d2657c6e684ed622c0573a577febd704a3da1ee490c",
    "talma_prereqs/ARC-PROPOSAL.md": "cc7fee881ed072b7ffa6531204f461ed3ab2b6c144a97ace38cf84fade09d6a3",
    "talma_prereqs/NUMERIC-COMPARATOR.md": "365e2cf5f0048b1786bd164e154c30047de80193cd4e03f6999c09195ab5abb8",
    "talma_prereqs/OWNED-STORAGE.md": "ff6dfb3de792e9c5e6e84ffc99752c3a91756f72ec2b5baf13fce484b9df9957",
    "talma_prereqs/FAILURE-CHANNEL.md": "e543680ef9fefaf80e072e8a3d84047136e551731faac46afd8301c24a47a9c2",
    "talma_prereqs/MAP-SET-VERDICT.md": "c288aab2f59cfe106df9f4140a9c250e0c4e3b0296ce3acf61026636cbae0457",
    "talma_prereqs/VIEW-SEMANTICS.md": "430183587d82af34b1d3147027f669b225aace5ecf9dc9eee3a28bfdc7573d27",
    "talma_prereqs/DEEP-STACK.md": "f810254d78cacdfdf53481a7308da86671ec16e01a1c1631bb9f01f448e7b3a8",
    "talma_prereqs/OWNERSHIP-MODEL.md": "8cc7f560d38ffe6eefd225e82a2589210a92b64aaff948e74313feacc5f0348d",
    "talma_prereqs/lib/std/pre/README.md": "8700ddb9488cdfcb3dbf509c43586a6fa30e43d83d38b379c175c2f4d0e6fd40",
}

PROTOTYPES = {
    "hash.talma": "1f36f5acaa742de8d6c20aaa8e51e90109d0cbde110896c09f553417a64d2bc0",
    "btree_map.talma": "077a2832ab7a4da73ed2eb53eaa5431ff9283e387249f5fec3ac3094b0a96ab7",
    "btree_set.talma": "6fb947f031a6a6c3f95a5521c177cc7c063fdc2ef2c3e968735767d410c79fa3",
    "champ_map.talma": "fb2364259e96faa3f7fa3873afdc53be889ec9cdb22af4bf57cec9fd078ea561",
    "champ_set.talma": "17f4e6118462dd7dcfec58500822be69d033e015148ef74ca5cbe2c792dce26b",
    "README.md": "8700ddb9488cdfcb3dbf509c43586a6fa30e43d83d38b379c175c2f4d0e6fd40",
}

FROZEN_STATUS = (
    "talma_r9 is skipped",
    "no-trigger",
    "OWNERSHIP-MODEL.md",
    "does not exist",
)


def fail(message):
    print(f"CLOSURE CHECK FAIL: {message}")
    sys.exit(1)


def norm(text):
    return re.sub(r"\s+", " ", text.replace("`", "")).strip().lower()


def read_text(path):
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def section(text, heading):
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.strip() == heading:
            start = i + 1
            break
    if start is None:
        fail(f"missing required section: {heading}")
    end = len(lines)
    for j in range(start, len(lines)):
        if lines[j].startswith("## "):
            end = j
            break
    return "\n".join(lines[start:end])


def parse_tables(text):
    tables = []
    lines = text.splitlines()
    cur = []
    for line in lines:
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
        if len(rows) >= 1:
            out.append(rows)
    return out


def find_table(section_text, required_headers):
    for rows in parse_tables(section_text):
        header = [norm(c) for c in rows[0]]
        if all(any(req in cell for cell in header) for req in required_headers):
            return header, rows[1:]
    return None, []


def col(header, name):
    for i, cell in enumerate(header):
        if name in cell:
            return i
    return None


def main():
    ap = argparse.ArgumentParser()
    default_root = pathlib.Path(__file__).resolve().parents[2]
    ap.add_argument("--root", default=str(default_root))
    ap.add_argument("--record", default=None)
    args = ap.parse_args()
    root = pathlib.Path(args.root)
    record = pathlib.Path(args.record) if args.record else root / "talma_prereqs/ARC-CLOSURE.md"
    if not record.is_file():
        fail(f"missing closure record: {record}")
    text = read_text(record)
    if not text.strip():
        fail(f"empty closure record: {record}")
    lower = text.lower()
    flat = norm(text)

    if "no performance claim" not in flat:
        fail("missing no performance claim statement")
    if re.search(r"(?<!no )performance claim is made|(?<!no )makes a performance claim|records a performance claim|claims a performance speedup", lower):
        fail("performance claim stated without the full record")

    for heading in REQUIRED_SECTIONS:
        if not any(line.strip() == heading for line in text.splitlines()):
            fail(f"missing required section: {heading}")

    sec1 = section(text, "## 1. Status and scope")
    sec2 = section(text, "## 2. Delivered tiers")
    sec3 = section(text, "## 3. Final structure and mutability policy")
    sec4 = section(text, "## 4. Final structure registry")
    sec5 = section(text, "## 5. Decisions and falsifiers")
    sec6 = section(text, "## 6. Measurements")
    sec7 = section(text, "## 7. Findings disposition")
    sec8 = section(text, "## 8. Old-root and frozen-record verification")
    sec9 = section(text, "## 9. Closure criteria and falsifier")
    sec10 = section(text, "## 10. Plan pointer")

    for token in FROZEN_STATUS:
        if token.lower() not in norm(sec1):
            fail(f"status section missing token: {token}")
    if "no compiler source, seed, pinned root, runtime, assembler, or driver change" not in norm(sec1):
        fail("status section missing no-change statement")
    if "no item 5" not in norm(sec1) or "phase-2" not in norm(sec1):
        fail("status section missing non-claim item 5/phase-2 statement")
    for token in ("arc-proposal.md", "§8.3", "consolidation path", "byte-identical frozen records"):
        if token.lower() not in norm(sec1):
            fail(f"status section missing provenance token: {token}")

    # Delivered tiers table.
    header, rows = find_table(sec2, ("tier", "gate record", "merge commit"))
    if header is None:
        fail("missing delivered-tier table")
    idx = {k: col(header, k) for k in ("tier", "gate record", "merge commit", "seed size", "seed sha256", "source lines", "source bytes", "source sha256", "status")}
    for k, v in idx.items():
        if v is None:
            fail(f"delivered-tier table missing column: {k}")
    by_tier = {}
    for r in rows:
        if len(r) < len(header):
            continue
        tier = norm(r[idx["tier"]])
        by_tier[tier] = r
    for n in range(1, 9):
        tier = f"talma_r{n}"
        if tier not in by_tier:
            fail(f"delivered-tier table missing {tier}")
        r = by_tier[tier]
        gate = r[idx["gate record"]].strip("` ")
        if gate != f"{tier}/check-step.sh":
            fail(f"{tier} gate record path is {gate}")
        gp = root / gate
        if not gp.is_file():
            fail(f"missing gate record: {gate}")
        if not os.access(gp, os.X_OK):
            fail(f"gate record not executable: {gate}")
        merge = r[idx["merge commit"]].strip("` ")
        if not re.fullmatch(r"[0-9a-f]{40}", merge):
            fail(f"{tier} merge commit is not 40 hex: {merge}")
        if merge != EXPECTED_MERGE[tier]:
            fail(f"{tier} merge commit differs from recorded history: {merge}")
        if r[idx["seed size"]].strip("` ") != SEED_SIZE:
            fail(f"{tier} seed size differs")
        if r[idx["seed sha256"]].strip("` ") != SEED_SHA:
            fail(f"{tier} seed sha256 differs")
        if r[idx["source lines"]].strip("` ") != SOURCE_LINES:
            fail(f"{tier} source line count differs")
        if r[idx["source bytes"]].strip("` ") != SOURCE_BYTES:
            fail(f"{tier} source byte count differs")
        if r[idx["source sha256"]].strip("` ") != SOURCE_SHA:
            fail(f"{tier} source sha256 differs")
    if "talma_r9" not in by_tier:
        fail("delivered-tier table missing talma_r9 skip row")
    r9 = " ".join(by_tier["talma_r9"]).lower()
    for token in ("skipped", "no-trigger", "ownership-model.md", "§8", "talma_r9/"):
        if token not in r9:
            fail(f"r9 skip row missing token: {token}")
    if (root / "talma_r9").exists():
        fail("talma_r9 directory exists")
    if "talma_r10" not in by_tier:
        fail("delivered-tier table missing talma_r10 row")
    r10 = by_tier["talma_r10"]
    r10text = " ".join(r10).lower()
    if "arc-closure.md" not in r10text:
        fail("r10 row missing ARC-CLOSURE.md pointer")
    r10gate = r10[idx["gate record"]].strip("` ")
    if r10gate != "talma_r10/check-step.sh":
        fail(f"r10 gate record path is {r10gate}")
    if not (root / r10gate).is_file() or not os.access(root / r10gate, os.X_OK):
        fail("r10 gate record missing or not executable")
    r10merge = r10[idx["merge commit"]]
    if re.search(r"\b[0-9a-f]{40}\b", r10merge.lower()):
        fail("r10 row claims a merge commit pre-merge")
    if "not claimed pre-merge" not in r10text:
        fail("r10 row missing no-pre-merge-claim statement")
    for upstream in ("talma_strings/ARC-CLOSURE.md", "talma_stdlib/ARC-CLOSURE.md", "talma_collections/ARC-CLOSURE.md", "talma_platform/ARC-CLOSURE.md"):
        if upstream not in sec2:
            fail(f"delivered tiers missing upstream closure pointer: {upstream}")
        if not (root / upstream).is_file():
            fail(f"missing upstream closure record: {upstream}")

    # Final policy.
    sec3l = norm(sec3)
    for fragment in POLICY_RULES:
        if fragment not in sec3l:
            fail(f"missing POLICY rule statement: {fragment}")
    for fragment in OWNERSHIP_RULES:
        if fragment not in sec3l:
            fail(f"missing ownership contract statement: {fragment}")
    for ptr in ("talma_prereqs/POLICY.md", "talma_prereqs/OWNERSHIP-MODEL.md", "talma_prereqs/ARC-PROPOSAL.md"):
        if ptr not in sec3:
            fail(f"policy section missing provenance pointer: {ptr}")
        if not (root / ptr).is_file():
            fail(f"policy provenance file missing: {ptr}")
    for token in ("compatibility and migration constraints", "admission rule", "module root and namespace decision", "falsifier"):
        if token not in sec3l:
            fail(f"policy section missing: {token}")

    # Final registry.
    header, rows = find_table(sec4, ("structure", "role", "name contract", "algorithm verdict", "evidence", "replacement trigger"))
    if header is None:
        fail("missing registry table")
    ridx = {k: col(header, k) for k in ("structure", "role", "name contract", "algorithm verdict", "evidence", "replacement trigger")}
    for k, v in ridx.items():
        if v is None:
            fail(f"registry table missing column: {k}")
    reg_rows = []
    seen = set()
    for r in rows:
        if len(r) < len(header):
            fail("registry row has too few fields")
        cells = [r[ridx[k]].strip() for k in ("structure", "role", "name contract", "algorithm verdict", "evidence", "replacement trigger")]
        if any(not norm(c) for c in cells):
            fail(f"registry row has blank field: {cells[0]}")
        sid = norm(cells[0])
        if sid in seen:
            fail(f"duplicate registry row: {cells[0]}")
        seen.add(sid)
        evidence = cells[4].lower()
        if not any(label in evidence for label in ("(measured)", "(derived)", "(hypothesis)", "(deferred)", "(pending)")):
            fail(f"registry row missing evidence label: {cells[0]}")
        name_contract = cells[2].lower()
        if "exposed mutable" in name_contract:
            for token in ("freeze rule", "mutating operations", "release rule", "compatibility"):
                if token not in name_contract:
                    fail(f"exposed mutable row missing {token}: {cells[0]}")
        reg_rows.append(cells)
    frozen_reg_text = read_text(root / "talma_prereqs/STRUCTURE-REGISTRY.md")
    _, base_rows = find_table(frozen_reg_text, ("structure", "role", "name contract", "algorithm verdict", "evidence", "replacement trigger"))
    base_ids = [norm(r[0]) for r in base_rows if len(r) >= 6]
    if len(base_ids) != 29:
        fail(f"frozen registry base row count is {len(base_ids)} expected 29")
    for bid in base_ids:
        if bid not in seen:
            fail(f"registry missing base row: {bid}")
    for new_id in NEW_REGISTRY_ROWS:
        if norm(new_id) not in seen:
            fail(f"registry missing amendment row: {new_id}")
    for recptr in ("NUMERIC-COMPARATOR.md", "OWNED-STORAGE.md", "FAILURE-CHANNEL.md", "MAP-SET-VERDICT.md", "VIEW-SEMANTICS.md", "DEEP-STACK.md", "OWNERSHIP-MODEL.md"):
        if recptr not in sec4:
            fail(f"registry section missing amendment provenance: {recptr}")
    if "AVL" not in sec4 or "pinned baseline" not in sec4.lower():
        fail("registry section missing AVL retained baseline verdict")

    # Decisions.
    header, drows = find_table(sec5, ("decision", "evidence pointer", "falsifier"))
    if header is None:
        fail("missing decisions table")
    didx = {k: col(header, k) for k in ("decision", "owner tier", "evidence pointer", "falsifier")}
    for k, v in didx.items():
        if v is None:
            fail(f"decisions table missing column: {k}")
    dtexts = []
    for r in drows:
        if len(r) < len(header):
            continue
        dtexts.append(r)
    for key in DECISIONS:
        keyn = norm(key)
        matched = None
        for r in dtexts:
            if keyn in norm(r[didx["decision"]]):
                matched = r
                break
        if matched is None:
            fail(f"missing decision entry: {key}")
        if not norm(matched[didx["falsifier"]]) or "falsifier" not in sec5.lower():
            fail(f"decision entry missing falsifier: {key}")
        ev = matched[didx["evidence pointer"]]
        paths = re.findall(r"[A-Za-z0-9_./-]+\.(?:md|clif|sh|py|talma)", ev)
        existing = [p for p in paths if (root / p).is_file()]
        if not existing:
            fail(f"decision entry missing existing evidence pointer: {key}")
    if "criterion-to-evidence" not in norm(sec5):
        fail("missing criterion-to-evidence table heading")
    if "§8.3" not in sec5:
        fail("decisions section missing ARC-PROPOSAL §8.3 pointer")

    # Measurements.
    sec6l = norm(sec6)
    for token in MEASUREMENT_TOKENS:
        if token == "resquest":
            continue
        if token not in sec6l:
            fail(f"measurements section missing token: {token}")
    if not re.search(r"store\.i64[^.\n]{0,12}\b2\b", sec6l):
        # The T18 control is recorded as count 2 in mapId; accept the exact formatted token below.
        if "store.i64 2" not in sec6l and "store.i64` count 2" not in sec6l:
            fail("measurements section missing T18 control store.i64 count 2")
    if "t18" not in sec6l or "mapid" not in sec6l:
        fail("measurements section missing T18 mapId control")
    for ptr in ("talma_r5/RESULTS.md", "talma_r5/FREEZE_READINESS.md", "talma_r2/FREEZE_READINESS.md", "talma_r3/RESULTS.md", "talma_r4/RESULTS.md", "talma_r6/RESULTS.md", "talma_r7/RESULTS.md", "talma_r8/RESULTS.md"):
        if ptr not in sec6:
            fail(f"measurements section missing frozen-file pointer: {ptr}")
        if not (root / ptr).is_file():
            fail(f"measurements pointer file missing: {ptr}")

    # Findings.
    if "no finding is deleted" not in norm(sec7):
        fail("findings section missing no-finding-is-deleted statement")
    header, frows = find_table(sec7, ("finding", "source record", "owner", "reproducer/pointer", "trigger or recorded disposition"))
    if header is None:
        fail("missing findings table")
    fidx = {k: col(header, k) for k in ("finding", "source record", "disposition for objective 4", "owner", "reproducer/pointer", "trigger or recorded disposition")}
    for k, v in fidx.items():
        if v is None:
            fail(f"findings table missing column: {k}")
    fcells = []
    for r in frows:
        if len(r) < len(header):
            fail("findings row has too few fields")
        cells = [r[fidx[k]].strip() for k in ("finding", "source record", "disposition for objective 4", "owner", "reproducer/pointer", "trigger or recorded disposition")]
        for label, c in zip(("finding", "source record", "disposition", "owner", "reproducer", "trigger"), cells):
            if not norm(c):
                fail(f"findings row has empty {label}: {cells[0]}")
        fcells.append(cells)
    all_finding_text = "\n".join(norm(c[0]) for c in fcells)
    for key in FINDINGS:
        if key not in all_finding_text:
            fail(f"findings table missing required finding: {key}")
    if not re.search(r"mfl 17 14 3", norm(sec7)):
        fail("findings table missing CHAMP MFL 17 14 3")
    if "mfl 5 1 4" not in norm(sec7):
        fail("findings table missing c1/c2 MFL 5 1 4")
    if "mfl 17 1 16" not in norm(sec7):
        fail("findings table missing r7 MFL 17 1 16")

    # Old-root and frozen-record verification.
    manifest_path = root / "talma_r1/test/old_roots_manifest.tsv"
    if not manifest_path.is_file():
        fail("missing old-root manifest")
    manifest = {}
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 2:
            manifest[parts[1]] = parts[0]
    if len(manifest) != 33:
        fail(f"old-root manifest entry count is {len(manifest)} expected 33")
    hash_rows = []
    for rows in parse_tables(sec8):
        for r in rows:
            if len(r) == 2 and re.fullmatch(r"[0-9a-f]{64}", r[1].strip("` ")):
                hash_rows.append((r[0].strip("` "), r[1].strip("` ")))
    listed = {}
    for path, h in hash_rows:
        if path in listed:
            if listed[path] != h:
                fail(f"conflicting duplicate verification hash row: {path}")
            continue
        listed[path] = h
    for path, want in manifest.items():
        if path not in listed:
            fail(f"verification table missing old-root entry: {path}")
        if listed[path] != want:
            fail(f"listed old-root hash differs from manifest: {path}")
        fp = root / path
        if not fp.is_file():
            fail(f"missing old-root file: {path}")
        if sha256(fp) != want:
            fail(f"old-root hash changed in tree: {path}")
    proto_dir = root / "talma_prereqs/lib/std/pre"
    if not proto_dir.is_dir():
        fail("missing talma_prereqs/lib/std/pre")
    actual_proto = sorted(p.name for p in proto_dir.iterdir() if p.is_file())
    if actual_proto != sorted(PROTOTYPES):
        fail(f"pinned prerequisite root file set differs: {actual_proto}")
    for name, want in PROTOTYPES.items():
        rel = f"talma_prereqs/lib/std/pre/{name}"
        if rel not in listed:
            fail(f"verification table missing pinned prerequisite file: {rel}")
        if listed[rel] != want:
            fail(f"listed prerequisite hash differs: {rel}")
        if sha256(root / rel) != want:
            fail(f"pinned prerequisite hash changed in tree: {rel}")
    for rel, want in FROZEN_RECORDS.items():
        if rel not in listed:
            fail(f"verification table missing frozen record: {rel}")
        if listed[rel] != want:
            fail(f"listed frozen-record hash differs: {rel}")
        fp = root / rel
        if not fp.is_file():
            fail(f"missing frozen record: {rel}")
        if sha256(fp) != want:
            fail(f"frozen-record hash changed in tree: {rel}")

    # Closure criteria and falsifier.
    sec9l = norm(sec9)
    if "closure criteria" not in sec9l or "closure falsifier" not in sec9l or "falsifier" not in sec9l:
        fail("closure criteria section missing closure criteria or falsifier")
    header, crows = find_table(sec9, ("closure criterion", "bound gate"))
    if header is None:
        fail("missing closure criteria table")
    cidx = {k: col(header, k) for k in ("closure criterion", "bound gate record and check")}
    if cidx["closure criterion"] is None or cidx["bound gate record and check"] is None:
        fail("closure criteria table missing columns")
    crit_text = []
    for r in crows:
        if len(r) < len(header):
            continue
        crit_text.append((norm(r[cidx["closure criterion"]]), r[cidx["bound gate record and check"]]))
    for key in CLOSURE_CRITERIA:
        matched = [g for c, g in crit_text if key in c]
        if not matched:
            fail(f"closure criteria missing: {key}")
        if "check-step.sh" not in " ".join(matched) and "closure_check.py" not in " ".join(matched):
            fail(f"closure criterion not bound to a gate record: {key}")
    for frag in ("missing tier gate", "changed old-root hash", "decision without a falsifier", "unowned carried finding", "performance claim without the required conditions"):
        if frag not in sec9l:
            fail(f"closure falsifier missing fragment: {frag}")

    # Plan pointer.
    sec10l = norm(sec10)
    for token in ("docs/tool_language_plan.md", "talma_r10/frozen.clif", "item 5", "named-tool-need", "bdu", "bfd", "bjq", "bgrep"):
        if token not in sec10l:
            fail(f"plan pointer section missing token: {token}")
    plan_path = root / "docs/TOOL_LANGUAGE_PLAN.md"
    if not plan_path.is_file():
        fail("missing docs/TOOL_LANGUAGE_PLAN.md")
    plan = plan_path.read_text(encoding="utf-8")
    if "ARC-CLOSURE.md" not in plan:
        fail("plan missing ARC-CLOSURE.md pointer")
    if "talma_r10" not in plan:
        fail("plan missing talma_r10 closure status")
    for tool in ("bdu", "bfd", "bjq", "bgrep"):
        if tool not in plan:
            fail(f"plan missing named phase-2 tool: {tool}")
    if "talma_r9" not in plan or "skip" not in plan.lower():
        fail("plan missing talma_r9 skip statement")

    base_count = len(base_ids)
    print(f"CLOSURE CHECK OK: {record} ({len(text.encode('utf-8'))} bytes; {len(reg_rows)} registry rows, {base_count} base rows, 7 policy rules, 10 ownership rules, {len(dtexts)} decisions, {len(fcells)} findings, {len(manifest)} old-root hashes, {len(FROZEN_RECORDS)} frozen records)")


if __name__ == "__main__":
    main()
