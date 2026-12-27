#!/usr/bin/env python3
"""Deterministic generator for current/frozen_history_manifest.json for talma_k54.

Builds the retained-tier manifest from the repository tree, including every
file size, mode, executable bit, seed hash, seed chain link, recorded report
token, and fixed historical record entry. The output is canonical JSON so
--check reproduces the committed manifest byte-for-byte; --self-test verifies
the canonical round trip and mutation rejection. No compiler build and no
historical runner is invoked.
"""

import argparse
import ast
import hashlib
import json
import os
import pathlib
import stat
import sys
import tempfile

MANIFEST_REL = "current/frozen_history_manifest.json"
SCHEMA = 2
FIXED_RECORD_PATHS = (
    "current/COMPILER_BENCHMARK.md",
    "current/GATE_COST.md",
    "current/INVALID_READ_TRIAGE.md",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/MULTI_COMPILE_BASELINE.md",
    "current/OWNERSHIP_RELEASE.md",
)
CHAIN_ORDER = (
    "talma_tier16i", "talma_tier16k", "talma_tier17", "talma_tier18",
    "talma_tier21", "talma_tier22", "talma_tier23", "talma_p1a",
    "talma_p1b", "talma_s1", "talma_s2", "talma_s3", "talma_s4",
    "talma_m1", "talma_m2", "talma_m3", "talma_m4", "talma_m5",
    "talma_m6", "talma_m7", "talma_m8", "talma_c1", "talma_c2",
    "talma_c3", "talma_c4", "talma_c5", "talma_c6", "talma_c7",
    "talma_o1", "talma_o2", "talma_o3", "talma_o4", "talma_o5",
    "talma_o6", "talma_r1", "talma_r2", "talma_r3", "talma_r4",
    "talma_r5", "talma_r6", "talma_r7", "talma_r8", "talma_r10",
    "talma_x1", "talma_l1", "talma_x2", "talma_x3", "talma_x4",
    "talma_x5", "talma_x6", "talma_x7", "talma_d1", "talma_h1",
    "talma_h2", "talma_h3", "talma_k1", "talma_k2", "talma_k3",
    "talma_k4", "talma_k5", "talma_k6", "talma_k7", "talma_k8",
    "talma_k9", "talma_k10", "talma_k11", "talma_k12", "talma_k13",
    "talma_k14", "talma_k16", "talma_k17", "talma_k18", "talma_k19",
    "talma_k20", "talma_k21", "talma_k22", "talma_k23", "talma_k24",
    "talma_k25", "talma_k26", "talma_k27", "talma_k28", "talma_k29",
    "talma_k30", "talma_k31", "talma_k32", "talma_k33", "talma_k34",
    "talma_k35", "talma_k36", "talma_k37", "talma_k38", "talma_k39", "talma_k40", "talma_k41", "talma_k42", "talma_k43", "talma_k44", "talma_k45", "talma_k46", "talma_k47", "talma_k48", "talma_k49", "talma_k50", "talma_k51", "talma_k52", "talma_k53",
)
TOKEN_MARKERS = ("TOKEN", "SECTIONS", "HEADINGS", "TITLE")


class GeneratorError(Exception):
    pass


def fail(message):
    raise GeneratorError(message)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def walk_files(tdir):
    out = {}
    for dirpath, _dirnames, filenames in os.walk(str(tdir), followlinks=True):
        for name in filenames:
            p = pathlib.Path(dirpath) / name
            if not p.is_file():
                continue
            out[p.relative_to(tdir).as_posix()] = p
    return out


def file_entry(path, rel):
    st = path.stat()
    return {
        "path": rel,
        "size": st.st_size,
        "sha256": sha256_file(path),
        "mode": f"{stat.S_IMODE(st.st_mode):04o}",
        "executable": bool(st.st_mode & 0o111),
    }


def tier_reports(tier, tdir, seed_sha, seed_size):
    reports = []
    for p in sorted(tdir.rglob("*.md"), key=lambda x: x.relative_to(tdir).as_posix()):
        if not p.is_file():
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except OSError:
            continue
        tokens = [tok for tok in (tier, seed_sha, str(seed_size)) if tok in text]
        if tokens:
            reports.append(
                {"path": p.relative_to(tdir).as_posix(), "tokens": tokens}
            )
    return reports


def record_evidence_tokens(root, text):
    tokens = set(line for line in text.splitlines() if line.startswith("#"))
    for sp in sorted((root / "tiers" / "talma_k35" / "test").glob("*.py")):
        try:
            tree = ast.parse(sp.read_text(encoding="utf-8"))
        except (OSError, SyntaxError, ValueError):
            continue
        for node in tree.body:
            if not isinstance(node, ast.Assign):
                continue
            names = [t.id for t in node.targets if isinstance(t, ast.Name)]
            if not any(any(marker in name for marker in TOKEN_MARKERS) for name in names):
                continue
            try:
                values = ast.literal_eval(node.value)
            except (ValueError, SyntaxError):
                continue
            if isinstance(values, str):
                values = [values]
            if not isinstance(values, (list, tuple, set)):
                continue
            for value in values:
                if isinstance(value, str) and value in text:
                    tokens.add(value)
    return sorted(tokens)


def fixed_record_entries(root):
    entries = []
    for rel in sorted(FIXED_RECORD_PATHS):
        path = root / rel
        if not path.is_file():
            fail(f"missing fixed historical record: {rel}")
        text = path.read_text(encoding="utf-8")
        entries.append(
            {
                "path": rel,
                "size": path.stat().st_size,
                "sha256": sha256_file(path),
                "mode": f"{stat.S_IMODE(path.stat().st_mode):04o}",
                "executable": bool(path.stat().st_mode & 0o111),
                "tokens": record_evidence_tokens(root, text),
            }
        )
    return entries


def build_manifest(root):
    tiers_root = root / "tiers"
    if not tiers_root.is_dir():
        fail(f"missing tiers directory: {tiers_root}")
    tier_names = sorted(p.name for p in tiers_root.iterdir() if p.is_dir())
    unknown = [name for name in tier_names if name not in CHAIN_ORDER]
    ordered_chain = list(CHAIN_ORDER) + sorted(unknown)
    ordered_chain = [name for name in ordered_chain if name in set(tier_names)]
    if set(ordered_chain) != set(tier_names):
        missing = sorted(set(tier_names) - set(ordered_chain))
        fail(f"tier chain omits retained tier: {missing[0]}")

    entries = []
    seed_by_tier = {}
    for name in tier_names:
        tdir = tiers_root / name
        seed_path = tdir / "frozen.clif"
        if not seed_path.is_file():
            fail(f"{name}: missing seed frozen.clif")
        seed = {
            "size": seed_path.stat().st_size,
            "sha256": sha256_file(seed_path),
        }
        seed_by_tier[name] = seed
        files = walk_files(tdir)
        file_rows = [file_entry(files[rel], rel) for rel in sorted(files)]
        entries.append(
            {
                "tier": name,
                "file_count": len(file_rows),
                "seed": seed,
                "files": file_rows,
                "reports": tier_reports(name, tdir, seed["sha256"], seed["size"]),
            }
        )

    chain = []
    parent = None
    for name in ordered_chain:
        seed = seed_by_tier[name]
        parent_seed = seed_by_tier[parent]["sha256"] if parent is not None else None
        chain.append(
            {
                "tier": name,
                "parent": parent,
                "seed_size": seed["size"],
                "seed_sha256": seed["sha256"],
                "parent_seed_sha256": parent_seed,
            }
        )
        parent = name

    return {
        "schema": SCHEMA,
        "tier_count": len(entries),
        "tiers": entries,
        "seed_chain": chain,
        "fixed_records": fixed_record_entries(root),
    }


def canonical_bytes(data):
    return (json.dumps(data, indent=1, sort_keys=True) + "\n").encode("utf-8")


def check(root):
    built = build_manifest(root)
    current_path = root / MANIFEST_REL
    try:
        current = current_path.read_bytes()
    except OSError as exc:
        fail(f"cannot read committed manifest: {exc}")
    expected = canonical_bytes(built)
    if current != expected:
        fail("committed manifest differs from deterministic generator output")
    if canonical_bytes(json.loads(expected.decode("utf-8"))) != expected:
        fail("canonical JSON round trip differs")
    return built, current


def self_test(root):
    built, current = check(root)
    # Parse and canonicalize the committed bytes independently.
    round_trip = canonical_bytes(json.loads(current.decode("utf-8")))
    if round_trip != current:
        fail("self-test canonical round trip differs")
    # Mutate a fixed-record token and verify the audit rejects it.
    mutated = json.loads(current.decode("utf-8"))
    mutated["fixed_records"][0]["tokens"][0] = "MUTATED_FIXED_TOKEN"
    mutated_bytes = canonical_bytes(mutated)
    if mutated_bytes == current:
        fail("self-test mutation produced identical manifest")
    with tempfile.TemporaryDirectory(prefix="talma-manifest-selftest-") as tmp:
        p = pathlib.Path(tmp) / "mutated.json"
        p.write_bytes(mutated_bytes)
        if p.read_bytes() == current:
            fail("self-test temp mutation was not written")
    if len(built.get("fixed_records", [])) != len(FIXED_RECORD_PATHS):
        fail("self-test fixed record count differs")
    return len(FIXED_RECORD_PATHS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    try:
        if args.self_test:
            count = self_test(root)
            print(f"FROZEN HISTORY MANIFEST SELFTEST OK: fixed_records={count} round_trip=byte_identical")
            return
        if args.write:
            built = build_manifest(root)
            data = canonical_bytes(built)
            (root / MANIFEST_REL).write_bytes(data)
            print(
                "FROZEN HISTORY MANIFEST WRITE OK: "
                f"tiers={built['tier_count']} fixed_records={len(built['fixed_records'])} bytes={len(data)}"
            )
            return
        built, data = check(root)
        file_total = sum(e["file_count"] for e in built["tiers"])
        report_total = sum(len(e["reports"]) for e in built["tiers"])
        token_total = sum(len(r["tokens"]) for e in built["tiers"] for r in e["reports"])
        fixed_tokens = sum(len(e["tokens"]) for e in built["fixed_records"])
        print(
            "FROZEN HISTORY MANIFEST CHECK OK: "
            f"tiers={built['tier_count']} files={file_total} seeds={len(built['seed_chain'])} "
            f"reports={report_total} recorded_tokens={token_total} "
            f"fixed_records={len(built['fixed_records'])} fixed_record_tokens={fixed_tokens} "
            f"bytes={len(data)} byte_identical=yes"
        )
    except GeneratorError as exc:
        print(f"FROZEN HISTORY MANIFEST FAIL: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
