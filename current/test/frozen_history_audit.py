#!/usr/bin/env python3
"""Manifest audit for retained tiers and frozen history.

Verifies current/frozen_history_manifest.json against the repository tree by
hashing every listed file, checking sizes, executable modes, tier count, the
parent-to-child seed chain, and recorded report tokens. Performs no compiler
builds and no historical re-runs. --self-test exercises the fire-on-fault arms.
"""

import argparse
import hashlib
import json
import os
import pathlib
import shutil
import stat
import sys
import tempfile

MANIFEST_REL = "current/frozen_history_manifest.json"
ALLOWED_KEYS = {"schema", "tier_count", "tiers", "seed_chain", "fixed_records"}
ALLOWED_TIER_KEYS = {"tier", "file_count", "seed", "files", "reports"}
ALLOWED_FILE_KEYS = {"path", "size", "sha256", "mode", "executable"}
ALLOWED_FIXED_RECORD_KEYS = {"path", "size", "sha256", "mode", "executable", "tokens"}


class AuditError(Exception):
    pass


def fail(message):
    raise AuditError(message)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def tier_dirs(tiers_root):
    if not tiers_root.is_dir():
        fail(f"missing tiers directory: {tiers_root}")
    return sorted(p.name for p in tiers_root.iterdir() if p.is_dir())


def walk_tier(tdir):
    out = {}
    for dirpath, _dirnames, filenames in os.walk(str(tdir), followlinks=True):
        for name in filenames:
            p = pathlib.Path(dirpath) / name
            if not p.is_file():
                continue
            rel = p.relative_to(tdir).as_posix()
            out[rel] = p
    return out


def read_manifest(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        fail(f"cannot read manifest {path}: {exc}")
    except ValueError as exc:
        fail(f"manifest is not valid JSON: {exc}")
    if not isinstance(data, dict):
        fail("manifest root is not an object")
    extra = sorted(set(data) - ALLOWED_KEYS)
    if extra:
        fail(f"manifest carries unknown top-level key: {extra[0]}")
    for key in ("schema", "tier_count", "tiers", "seed_chain", "fixed_records"):
        if key not in data:
            fail(f"manifest missing top-level key: {key}")
    if data["schema"] != 2:
        fail(f"manifest schema differs: {data['schema']}")
    if not isinstance(data["tiers"], list):
        fail("manifest tiers is not a list")
    if not isinstance(data["seed_chain"], list):
        fail("manifest seed_chain is not a list")
    if not isinstance(data["fixed_records"], list):
        fail("manifest fixed_records is not a list")
    return data


def audit(root, manifest_path):
    manifest = read_manifest(manifest_path)
    tiers_root = root / "tiers"
    actual_tiers = tier_dirs(tiers_root)

    if manifest["tier_count"] != len(actual_tiers):
        fail(
            f"tier_count is {manifest['tier_count']} expected {len(actual_tiers)}"
        )
    if manifest["tier_count"] != len(manifest["tiers"]):
        fail(
            f"tier_count is {manifest['tier_count']} expected "
            f"{len(manifest['tiers'])} manifest tier entries"
        )

    entries = {}
    seed_hashes = {}
    file_total = 0
    report_total = 0
    token_total = 0
    fixed_total = 0
    fixed_token_total = 0
    for entry in manifest["tiers"]:
        if not isinstance(entry, dict):
            fail("manifest tier entry is not an object")
        extra = sorted(set(entry) - ALLOWED_TIER_KEYS)
        if extra:
            fail(f"manifest tier entry carries unknown key: {extra[0]}")
        for key in ALLOWED_TIER_KEYS:
            if key not in entry:
                fail(f"manifest tier entry missing key: {key}")
        tier = entry["tier"]
        if tier in entries:
            fail(f"manifest duplicate tier entry: {tier}")
        entries[tier] = entry
        tdir = tiers_root / tier
        if not tdir.is_dir():
            fail(f"missing retained tier directory: tiers/{tier}")
        seed = entry["seed"]
        seed_path = tdir / "frozen.clif"
        if not seed_path.is_file():
            fail(f"{tier}: missing seed frozen.clif")
        seed_size = seed_path.stat().st_size
        seed_sha = sha256_file(seed_path)
        if seed_size != seed["size"]:
            fail(f"{tier}: seed size is {seed_size} expected {seed['size']}")
        if seed_sha != seed["sha256"]:
            fail(
                f"{tier}: seed hash differs: {seed_sha} expected {seed['sha256']}"
            )
        seed_hashes[tier] = seed_sha

        actual = walk_tier(tdir)
        expected_files = entry["files"]
        if entry["file_count"] != len(expected_files):
            fail(
                f"{tier}: file_count is {entry['file_count']} expected "
                f"{len(expected_files)} manifest rows"
            )
        expected_paths = set()
        for fentry in expected_files:
            if not isinstance(fentry, dict):
                fail(f"{tier}: manifest file entry is not an object")
            fextra = sorted(set(fentry) - ALLOWED_FILE_KEYS)
            if fextra:
                fail(f"{tier}: manifest file entry carries unknown key: {fextra[0]}")
            for key in ALLOWED_FILE_KEYS:
                if key not in fentry:
                    fail(f"{tier}: manifest file entry missing key: {key}")
            rel = fentry["path"]
            if rel in expected_paths:
                fail(f"{tier}: duplicate manifest file path: {rel}")
            expected_paths.add(rel)
            path = actual.get(rel)
            if path is None:
                fail(f"{tier}: missing file: {rel}")
            st = path.stat()
            if st.st_size != fentry["size"]:
                fail(
                    f"{tier}: {rel} size is {st.st_size} expected {fentry['size']}"
                )
            got = sha256_file(path)
            if got != fentry["sha256"]:
                fail(
                    f"{tier}: {rel} sha256 differs: {got} expected {fentry['sha256']}"
                )
            mode = f"{stat.S_IMODE(st.st_mode):04o}"
            if mode != fentry["mode"]:
                fail(f"{tier}: {rel} mode differs: {mode} expected {fentry['mode']}")
            is_exec = bool(st.st_mode & 0o111)
            if is_exec != fentry["executable"]:
                fail(
                    f"{tier}: {rel} executable bit differs: {is_exec} expected "
                    f"{fentry['executable']}"
                )
        for rel in sorted(set(actual) - expected_paths):
            fail(f"{tier}: additional file not covered by manifest: {rel}")
        file_total += len(expected_files)

        for report in entry["reports"]:
            if not isinstance(report, dict) or "path" not in report or "tokens" not in report:
                fail(f"{tier}: malformed recorded report entry")
            rel = report["path"]
            path = tdir / rel
            if not path.is_file():
                fail(f"{tier}: missing recorded report: {rel}")
            try:
                text = path.read_text(encoding="utf-8")
            except OSError as exc:
                fail(f"{tier}: cannot read recorded report {rel}: {exc}")
            if not isinstance(report["tokens"], list) or not report["tokens"]:
                fail(f"{tier}: recorded report has no fixed tokens: {rel}")
            for token in report["tokens"]:
                if not isinstance(token, str) or not token:
                    fail(f"{tier}: recorded report token is malformed: {rel}")
                if token not in text:
                    fail(
                        f"{tier}: recorded report {rel} missing fixed token: {token}"
                    )
                token_total += 1
            report_total += 1

    for tier in actual_tiers:
        if tier not in entries:
            fail(f"additional retained tier not covered by manifest: tiers/{tier}")

    chain = manifest["seed_chain"]
    if len(chain) != manifest["tier_count"]:
        fail(
            f"seed_chain length is {len(chain)} expected {manifest['tier_count']}"
        )
    seen_chain = set()
    for link in chain:
        if not isinstance(link, dict):
            fail("seed_chain entry is not an object")
        tier = link.get("tier")
        if tier not in entries:
            fail(f"seed_chain names unknown tier: {tier}")
        if tier in seen_chain:
            fail(f"seed_chain duplicate tier: {tier}")
        seen_chain.add(tier)
        seed = entries[tier]["seed"]
        if link.get("seed_size") != seed["size"] or link.get("seed_sha256") != seed["sha256"]:
            fail(f"seed_chain hash or size differs for {tier}")
        if link.get("seed_sha256") != seed_hashes[tier]:
            fail(f"seed_chain seed hash differs from tree for {tier}")
        parent = link.get("parent")
        if parent is None:
            if link.get("parent_seed_sha256") is not None:
                fail(f"seed_chain root {tier} carries a parent seed hash")
        else:
            if parent not in entries:
                fail(f"seed_chain parent missing for {tier}: {parent}")
            if link.get("parent_seed_sha256") != seed_hashes[parent]:
                fail(f"seed_chain parent hash differs for {tier} from {parent}")
    missing_chain = sorted(set(entries) - seen_chain)
    if missing_chain:
        fail(f"seed_chain omits retained tier: {missing_chain[0]}")

    seen_fixed = set()
    for fentry in manifest["fixed_records"]:
        if not isinstance(fentry, dict):
            fail("fixed record entry is not an object")
        fextra = sorted(set(fentry) - ALLOWED_FIXED_RECORD_KEYS)
        if fextra:
            fail(f"fixed record entry carries unknown key: {fextra[0]}")
        for key in ALLOWED_FIXED_RECORD_KEYS:
            if key not in fentry:
                fail(f"fixed record entry missing key: {key}")
        rel = fentry["path"]
        if not isinstance(rel, str) or not rel:
            fail("fixed record path is malformed")
        if rel in seen_fixed:
            fail(f"duplicate fixed record path: {rel}")
        seen_fixed.add(rel)
        path = root / rel
        if not path.is_file():
            fail(f"missing fixed record: {rel}")
        st = path.stat()
        if st.st_size != fentry["size"]:
            fail(f"fixed record {rel} size is {st.st_size} expected {fentry['size']}")
        got = sha256_file(path)
        if got != fentry["sha256"]:
            fail(f"fixed record {rel} sha256 differs: {got} expected {fentry['sha256']}")
        mode = f"{stat.S_IMODE(st.st_mode):04o}"
        if mode != fentry["mode"]:
            fail(f"fixed record {rel} mode differs: {mode} expected {fentry['mode']}")
        is_exec = bool(st.st_mode & 0o111)
        if is_exec != fentry["executable"]:
            fail(f"fixed record {rel} executable bit differs: {is_exec} expected {fentry['executable']}")
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            fail(f"cannot read fixed record {rel}: {exc}")
        if not isinstance(fentry["tokens"], list) or not fentry["tokens"]:
            fail(f"fixed record {rel} has no fixed tokens")
        for token in fentry["tokens"]:
            if not isinstance(token, str) or not token:
                fail(f"fixed record {rel} has malformed token")
            if token not in text:
                fail(f"fixed record {rel} missing fixed token: {token}")
            fixed_token_total += 1
        fixed_total += 1

    return {
        "tiers": len(entries),
        "files": file_total,
        "seeds": len(chain),
        "reports": report_total,
        "tokens": token_total,
        "fixed_records": fixed_total,
        "fixed_record_tokens": fixed_token_total,
    }


def make_root(base_root, target_tier):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-frozen-audit-"))
    tiers = tmp / "tiers"
    tiers.mkdir()
    real_tiers = base_root / "tiers"
    for child in sorted(real_tiers.iterdir()):
        if not child.is_dir():
            continue
        if child.name == target_tier:
            shutil.copytree(child, tiers / child.name)
        else:
            os.symlink(child, tiers / child.name)
    (tmp / "current").mkdir()
    shutil.copyfile(
        base_root / MANIFEST_REL, tmp / MANIFEST_REL
    )
    manifest = json.loads((base_root / MANIFEST_REL).read_text(encoding="utf-8"))
    for fentry in manifest.get("fixed_records", []):
        rel = fentry["path"]
        target = tmp / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(base_root / rel, target)
    return tmp


def run_fault(name, mutate, expect, base_root, target_tier):
    tmp = make_root(base_root, target_tier)
    try:
        mutate(tmp)
        try:
            audit(tmp, tmp / MANIFEST_REL)
        except AuditError as exc:
            if expect not in str(exc):
                fail(f"self-test {name} diagnostic differs: {exc}")
            return
        fail(f"self-test {name} passed mutated tree")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def self_test(root):
    target = "talma_k35"
    mpath = root / MANIFEST_REL
    manifest = read_manifest(mpath)

    def mutate_tier_file(rel, fn):
        def apply(tmp):
            p = tmp / "tiers" / target / rel
            fn(p)
        return apply

    def append_newline(p):
        with open(p, "ab") as handle:
            handle.write(b"\n")

    def flip_byte(p):
        data = bytearray(p.read_bytes())
        data[0] ^= 1
        p.write_bytes(bytes(data))

    def make_extra(tmp):
        (tmp / "tiers" / target / "unexpected_extra_file.txt").write_text(
            "extra\n", encoding="utf-8"
        )

    def remove_file(rel):
        def apply(tmp):
            (tmp / "tiers" / target / rel).unlink()
        return apply

    def change_mode(rel):
        def apply(tmp):
            p = tmp / "tiers" / target / rel
            p.chmod(0o644)
        return apply

    def change_manifest(fn):
        def apply(tmp):
            p = tmp / MANIFEST_REL
            data = json.loads(p.read_text(encoding="utf-8"))
            fn(data)
            p.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        return apply

    def wrong_tier_count(data):
        data["tier_count"] = data["tier_count"] - 1

    def manifest_file_hash_drift(data):
        data["tiers"][0]["files"][0]["sha256"] = "0" * 64

    def manifest_drop_file_entry(data):
        entry = data["tiers"][0]
        entry["files"].pop()
        entry["file_count"] = len(entry["files"])

    def manifest_token_drift(data):
        data["tiers"][0]["reports"][0]["tokens"][0] = "MISSING_FIXED_TOKEN"

    def manifest_fixed_token_drift(data):
        data["fixed_records"][0]["tokens"][0] = "MISSING_FIXED_RECORD_TOKEN"

    def fixed_record_byte_mutation(tmp):
        p = tmp / "current" / "OWNERSHIP_RELEASE.md"
        with open(p, "ab") as handle:
            handle.write(b"\n")

    def fixed_record_missing(tmp):
        (tmp / "current" / "COMPILER_BENCHMARK.md").unlink()

    faults = [
        ("tier_byte_mutation", mutate_tier_file("PROPOSAL.md", flip_byte), "sha256 differs"),
        ("tier_missing_file", remove_file("PROPOSAL.md"), "missing file"),
        ("tier_extra_file", make_extra, "additional file"),
        ("tier_wrong_mode", change_mode("check-step.sh"), "mode differs"),
        ("tier_wrong_seed_hash", mutate_tier_file("frozen.clif", flip_byte), "seed hash differs"),
        ("tier_count_wrong", change_manifest(wrong_tier_count), "tier_count"),
        ("manifest_sha_drift", change_manifest(manifest_file_hash_drift), "sha256 differs"),
        ("manifest_entry_drift", change_manifest(manifest_drop_file_entry), "additional file"),
        ("recorded_token_drift", change_manifest(manifest_token_drift), "recorded report"),
        ("fixed_record_byte_mutation", fixed_record_byte_mutation, "fixed record current/OWNERSHIP_RELEASE.md size is"),
        ("fixed_record_missing", fixed_record_missing, "missing fixed record"),
        ("fixed_record_token_drift", change_manifest(manifest_fixed_token_drift), "fixed record current/COMPILER_BENCHMARK.md missing fixed token"),
    ]
    for name, mutate, expect in faults:
        run_fault(name, mutate, expect, root, target)
    return len(faults)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--manifest", default=None)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    manifest_path = pathlib.Path(args.manifest) if args.manifest else root / MANIFEST_REL
    try:
        if args.self_test:
            faults = self_test(root)
            print(f"FROZEN HISTORY AUDIT SELFTEST OK: faults={faults}")
            return
        result = audit(root, manifest_path)
        print(
            "FROZEN HISTORY AUDIT OK: "
            f"tiers={result['tiers']} files={result['files']} "
            f"seeds={result['seeds']} reports={result['reports']} "
            f"recorded_tokens={result['tokens']} "
            f"fixed_records={result['fixed_records']} "
            f"fixed_record_tokens={result['fixed_record_tokens']}"
        )
    except AuditError as exc:
        print(f"FROZEN HISTORY AUDIT FAIL: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
