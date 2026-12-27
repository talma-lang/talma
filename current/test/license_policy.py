#!/usr/bin/env python3
"""Static license policy checker for the talma_k54 tier.

Checks the root LICENSE file and bytes, the README license and project-intent
statement plus README layout and supporting-path documentation of LICENSE, the
docs/TOOL_LANGUAGE_PLAN.md license decision, license-evolution watch item, and
host-measurement tooling evaluation, the tools/root_hygiene.py LICENSE
allowlist, every repository Cargo.toml license declaration (with the recorded
O5d assembler/Cargo.toml hash and no license field), and the frozen tiers/ and
archive/ tree content. Historical tiers and archives are not required to carry
license files. Reads only static files; performs no writes and no timing.
"""

import argparse
import hashlib
import os
import pathlib
import re
import sys
import tomllib

LICENSE_SIZE = 34562
LICENSE_SHA256 = "26c19cfed9a4bf777a4cc61e2b6f2eeed68ca58a4ab65fed300fe40f3e5a3321"
LICENSE_REQUIRED_LINES = (
    "Copyright (C) 2026 Hakim Jonas Ghoula",
    "GNU AFFERO GENERAL PUBLIC LICENSE",
    "Version 3, 19 November 2007",
)
CONFLICTING_ROOT_RE = re.compile(
    r"^(?:COPYING(?:\..*)?|LICEN[CS]E(?:[.-].*)?|LICENCE)$"
)
README_LICENSE_TOKENS = (
    "License and project intent",
    "GNU Affero General Public License v3.0 only (`AGPL-3.0-only`)",
    "We do not condone monopolistic practices",
    "does not modify the AGPL-3.0-only license terms",
)
PLAN_LICENSE_TOKENS = (
    "License (2026-12-23)",
    "GNU Affero General Public License v3.0 only (`AGPL-3.0-only`)",
    "no custom or entity-specific non-OSI license such as MITNC-1.0 is adopted",
    "License evolution",
    "no replacement is adopted",
    "Host measurement tooling",
    "hyperfart 0.1.0",
    "Python runners remain authoritative",
)
ASSEMBLER_CARGO = "assembler/Cargo.toml"
ASSEMBLER_CARGO_SHA256 = "20730ec11f107813a7aec64f7639df09ab77a3c31d1dbed38983db68f87e1ec9"
FROZEN_TREE_SHA256 = {
    "tiers": "50d26da67da29c7c1aafa7c38f50b2c4a63d3c061ee8db457905cdf6ec61e2ce",
    "archive/tiers": "440238921dba774f67f683a12218d7d87bcd25858085f915cf092d34fc9b14c5",
    "archive/arcs": "31337766279df1f6a531e330e2e1866544d5ebfc925f88f2ba2d462c9604fbdb",
}
CARGO_EXCLUDED_DIRS = {".git", "target", "build"}


def fail(message):
    print(f"LICENSE POLICY FAIL: {message}")
    sys.exit(1)


def read_text(path, label):
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {label}: {exc}")


def read_bytes(path, label):
    try:
        return path.read_bytes()
    except OSError as exc:
        fail(f"cannot read {label}: {exc}")


def normalize(text):
    return re.sub(r"\s+", " ", text)


def require_tokens(label, text, tokens):
    wanted_text = normalize(text)
    for token in tokens:
        if normalize(token) not in wanted_text:
            fail(f"{label} missing required token: {token}")


def check_root_license(root):
    license_path = root / "LICENSE"
    if not license_path.is_file():
        fail("missing root LICENSE")
    data = read_bytes(license_path, "LICENSE")
    if len(data) != LICENSE_SIZE:
        fail(f"LICENSE size is {len(data)} expected {LICENSE_SIZE}")
    digest = hashlib.sha256(data).hexdigest()
    if digest != LICENSE_SHA256:
        fail(f"LICENSE sha256 is {digest} expected {LICENSE_SHA256}")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        fail(f"LICENSE is not UTF-8: {exc}")
    normalized = normalize(text)
    for expected in LICENSE_REQUIRED_LINES:
        if normalize(expected) not in normalized:
            fail(f"LICENSE missing required line: {expected}")
    variants = []
    for entry in sorted(root.iterdir(), key=lambda p: p.name):
        name = entry.name
        if name == "LICENSE":
            continue
        if CONFLICTING_ROOT_RE.match(name):
            variants.append(name)
    if variants:
        fail(f"conflicting root license file variant present: {', '.join(variants)}")
    return len(data), digest, len(variants)


def iter_cargo_manifests(root):
    manifests = []
    for dirpath, dirnames, filenames in os_walk_pruned(root):
        if "Cargo.toml" in filenames:
            manifests.append(pathlib.Path(dirpath) / "Cargo.toml")
    return sorted(manifests)


def os_walk_pruned(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in CARGO_EXCLUDED_DIRS)
        yield dirpath, dirnames, sorted(filenames)


def check_manifests(root):
    manifests = iter_cargo_manifests(root)
    if not manifests:
        fail("no Cargo.toml manifest found")
    parsed_assembler = None
    assembler_raw = None
    for manifest in manifests:
        rel = manifest.relative_to(root).as_posix()
        raw = read_text(manifest, rel)
        try:
            parsed = tomllib.loads(raw)
        except tomllib.TOMLDecodeError as exc:
            fail(f"{rel} is not valid TOML: {exc}")
        package = parsed.get("package")
        if isinstance(package, dict) and "license" in package:
            declared = package.get("license")
            if declared != "AGPL-3.0-only":
                fail(
                    f"{rel} declares conflicting package license {declared!r}; "
                    "expected AGPL-3.0-only or no license field"
                )
        workspace = parsed.get("workspace")
        if isinstance(workspace, dict):
            workspace_package = workspace.get("package")
            if isinstance(workspace_package, dict) and "license" in workspace_package:
                declared = workspace_package.get("license")
                if declared != "AGPL-3.0-only":
                    fail(
                        f"{rel} declares conflicting workspace package license "
                        f"{declared!r}; expected AGPL-3.0-only or no license field"
                    )
        if rel == ASSEMBLER_CARGO:
            parsed_assembler = parsed
            assembler_raw = raw
    assembler = root / ASSEMBLER_CARGO
    if parsed_assembler is None:
        fail(f"missing recorded manifest: {ASSEMBLER_CARGO}")
    data = read_bytes(assembler, ASSEMBLER_CARGO)
    digest = hashlib.sha256(data).hexdigest()
    if digest != ASSEMBLER_CARGO_SHA256:
        fail(
            f"{ASSEMBLER_CARGO} sha256 is {digest} expected {ASSEMBLER_CARGO_SHA256}"
        )
    if "license" in (parsed_assembler.get("package") or {}):
        fail(f"{ASSEMBLER_CARGO} declares a license field; expected no-license O5d pin")
    if re.search(r"(?m)^\s*license\s*=", assembler_raw):
        fail(f"{ASSEMBLER_CARGO} text declares a license field; expected no-license O5d pin")
    return len(manifests)


def check_readme(root):
    readme = read_text(root / "README.md", "README.md")
    require_tokens("README.md LICENSE statement", readme, README_LICENSE_TOKENS)
    layout_start = readme.find("## Repository layout\n")
    if layout_start == -1:
        fail("README.md missing Repository layout section")
    layout_end = readme.find("\n## ", layout_start + 1)
    layout = readme[layout_start:] if layout_end == -1 else readme[layout_start:layout_end]
    if not re.search(r"`LICENSE`|(^|[\s,(])LICENSE([\s,.)/]|$)", layout):
        fail("README.md Repository layout missing LICENSE documentation")
    supporting = [line for line in layout.splitlines() if line.startswith("- Supporting paths:")]
    if not supporting:
        fail("README.md Repository layout missing Supporting paths entry")
    if not any(re.search(r"`LICENSE`|(^|[\s,(])LICENSE([\s,.)/]|$)", line) for line in supporting):
        fail("README.md Supporting paths missing LICENSE")
    return len(README_LICENSE_TOKENS)


def check_plan(root):
    plan = read_text(root / "docs" / "TOOL_LANGUAGE_PLAN.md", "docs/TOOL_LANGUAGE_PLAN.md")
    require_tokens("docs/TOOL_LANGUAGE_PLAN.md LICENSE policy", plan, PLAN_LICENSE_TOKENS)
    return len(PLAN_LICENSE_TOKENS)


def check_root_hygiene(root):
    text = read_text(root / "tools" / "root_hygiene.py", "tools/root_hygiene.py")
    match = re.search(r"SUPPORTING_FILES\s*=\s*\((.*?)\)", text, re.S)
    if not match:
        fail("tools/root_hygiene.py missing SUPPORTING_FILES tuple")
    if '"LICENSE"' not in match.group(1) and "'LICENSE'" not in match.group(1):
        fail("tools/root_hygiene.py SUPPORTING_FILES missing LICENSE")
    if "ALLOWED_FILES = set(SUPPORTING_FILES)" not in text:
        fail("tools/root_hygiene.py ALLOWED_FILES no longer derives from SUPPORTING_FILES")


def frozen_tree_digest(root, base):
    digest = hashlib.sha256()
    count = 0
    files = sorted(p for p in base.rglob("*") if p.is_file())
    for path in files:
        rel = path.relative_to(root).as_posix().encode("utf-8")
        digest.update(rel)
        digest.update(b"\0")
        with open(path, "rb") as handle:
            digest.update(hashlib.file_digest(handle, "sha256").digest())
        count += 1
    return count, digest.hexdigest()


def check_frozen_trees(root):
    present = {name: (root / name).is_dir() for name in FROZEN_TREE_SHA256}
    if not any(present.values()):
        return None
    counts = {}
    for name, expected in FROZEN_TREE_SHA256.items():
        base = root / name
        if not base.is_dir():
            fail(f"frozen tree missing: {name}/")
        count, digest = frozen_tree_digest(root, base)
        if digest != expected:
            fail(f"frozen tree {name}/ content changed: sha256 {digest} expected {expected}")
        counts[name] = count
        if name == "tiers":
            k38 = root / "tiers" / "talma_k38"
            if not k38.is_dir():
                fail("frozen tree tiers/ missing talma_k38")
            files = [p for p in k38.rglob("*") if p.is_file()]
            if len(files) != 84:
                fail(f"tiers/talma_k38 file count is {len(files)} expected 84")
            seed = k38 / "frozen.clif"
            if not seed.is_file():
                fail("tiers/talma_k38 missing frozen.clif")
            if seed.stat().st_size != 1366982:
                fail("tiers/talma_k38 seed size differs")
            if hashlib.sha256(seed.read_bytes()).hexdigest() != "dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae":
                fail("tiers/talma_k38 seed sha256 differs")
            k39 = root / "tiers" / "talma_k39"
            if not k39.is_dir():
                fail("frozen tree tiers/ missing talma_k39")
            files39 = [p for p in k39.rglob("*") if p.is_file()]
            if len(files39) != 84:
                fail(f"tiers/talma_k39 file count is {len(files39)} expected 84")
            seed39 = k39 / "frozen.clif"
            if not seed39.is_file():
                fail("tiers/talma_k39 missing frozen.clif")
            if seed39.stat().st_size != 1366982:
                fail("tiers/talma_k39 seed size differs")
            if hashlib.sha256(seed39.read_bytes()).hexdigest() != "dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae":
                fail("tiers/talma_k39 seed sha256 differs")
            k40 = root / "tiers" / "talma_k40"
            if not k40.is_dir():
                fail("frozen tree tiers/ missing talma_k40")
            files40 = [p for p in k40.rglob("*") if p.is_file()]
            if len(files40) != 85:
                fail(f"tiers/talma_k40 file count is {len(files40)} expected 85")
            seed40 = k40 / "frozen.clif"
            if not seed40.is_file():
                fail("tiers/talma_k40 missing frozen.clif")
            if seed40.stat().st_size != 1367066:
                fail("tiers/talma_k40 seed size differs")
            if hashlib.sha256(seed40.read_bytes()).hexdigest() != "28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce":
                fail("tiers/talma_k40 seed sha256 differs")
            k41 = root / "tiers" / "talma_k41"
            if not k41.is_dir():
                fail("frozen tree tiers/ missing talma_k41")
            files41 = [p for p in k41.rglob("*") if p.is_file()]
            if len(files41) != 86:
                fail(f"tiers/talma_k41 file count is {len(files41)} expected 86")
            seed41 = k41 / "frozen.clif"
            if not seed41.is_file():
                fail("tiers/talma_k41 missing frozen.clif")
            if seed41.stat().st_size != 1368403:
                fail("tiers/talma_k41 seed size differs")
            if hashlib.sha256(seed41.read_bytes()).hexdigest() != "db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df":
                fail("tiers/talma_k41 seed sha256 differs")
            k42 = root / "tiers" / "talma_k42"
            if not k42.is_dir():
                fail("frozen tree tiers/ missing talma_k42")
            files42 = [p for p in k42.rglob("*") if p.is_file()]
            if len(files42) != 87:
                fail(f"tiers/talma_k42 file count is {len(files42)} expected 87")
            seed42 = k42 / "frozen.clif"
            if not seed42.is_file():
                fail("tiers/talma_k42 missing frozen.clif")
            if seed42.stat().st_size != 1369806:
                fail("tiers/talma_k42 seed size differs")
            if hashlib.sha256(seed42.read_bytes()).hexdigest() != "cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a":
                fail("tiers/talma_k42 seed sha256 differs")
            k43 = root / "tiers" / "talma_k43"
            if not k43.is_dir():
                fail("frozen tree tiers/ missing talma_k43")
            files43 = [p for p in k43.rglob("*") if p.is_file()]
            if len(files43) != 88:
                fail(f"tiers/talma_k43 file count is {len(files43)} expected 88")
            seed43 = k43 / "frozen.clif"
            if not seed43.is_file():
                fail("tiers/talma_k43 missing frozen.clif")
            if seed43.stat().st_size != 1370177:
                fail("tiers/talma_k43 seed size differs")
            if hashlib.sha256(seed43.read_bytes()).hexdigest() != "a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef":
                fail("tiers/talma_k43 seed sha256 differs")
            k44 = root / "tiers" / "talma_k44"
            if not k44.is_dir():
                fail("frozen tree tiers/ missing talma_k44")
            files44 = [p for p in k44.rglob("*") if p.is_file()]
            if len(files44) != 89:
                fail(f"tiers/talma_k44 file count is {len(files44)} expected 89")
            seed44 = k44 / "frozen.clif"
            if not seed44.is_file():
                fail("tiers/talma_k44 missing frozen.clif")
            if seed44.stat().st_size != 1408892:
                fail("tiers/talma_k44 seed size differs")
            if hashlib.sha256(seed44.read_bytes()).hexdigest() != "6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70":
                fail("tiers/talma_k44 seed sha256 differs")
            k45 = root / "tiers" / "talma_k45"
            if not k45.is_dir():
                fail("frozen tree tiers/ missing talma_k45")
            files45 = [p for p in k45.rglob("*") if p.is_file()]
            if len(files45) != 89:
                fail(f"tiers/talma_k45 file count is {len(files45)} expected 89")
            seed45 = k45 / "frozen.clif"
            if not seed45.is_file():
                fail("tiers/talma_k45 missing frozen.clif")
            if seed45.stat().st_size != 1408892:
                fail("tiers/talma_k45 seed size differs")
            if hashlib.sha256(seed45.read_bytes()).hexdigest() != "6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70":
                fail("tiers/talma_k45 seed sha256 differs")
            k46 = root / "tiers" / "talma_k46"
            if not k46.is_dir():
                fail("frozen tree tiers/ missing talma_k46")
            files46 = [p for p in k46.rglob("*") if p.is_file()]
            if len(files46) != 90:
                fail(f"tiers/talma_k46 file count is {len(files46)} expected 90")
            seed46 = k46 / "frozen.clif"
            if not seed46.is_file():
                fail("tiers/talma_k46 missing frozen.clif")
            if seed46.stat().st_size != 1439400:
                fail("tiers/talma_k46 seed size differs")
            if hashlib.sha256(seed46.read_bytes()).hexdigest() != "67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35":
                fail("tiers/talma_k46 seed sha256 differs")
            k47 = root / "tiers" / "talma_k47"
            if not k47.is_dir():
                fail("frozen tree tiers/ missing talma_k47")
            files47 = [p for p in k47.rglob("*") if p.is_file()]
            if len(files47) != 91:
                fail(f"tiers/talma_k47 file count is {len(files47)} expected 91")
            seed47 = k47 / "frozen.clif"
            if not seed47.is_file():
                fail("tiers/talma_k47 missing frozen.clif")
            if seed47.stat().st_size != 1478585:
                fail("tiers/talma_k47 seed size differs")
            if hashlib.sha256(seed47.read_bytes()).hexdigest() != "a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46":
                fail("tiers/talma_k47 seed sha256 differs")
            k48 = root / "tiers" / "talma_k48"
            if not k48.is_dir():
                fail("frozen tree tiers/ missing talma_k48")
            files48 = [p for p in k48.rglob("*") if p.is_file()]
            if len(files48) != 91:
                fail(f"tiers/talma_k48 file count is {len(files48)} expected 91")
            seed48 = k48 / "frozen.clif"
            if not seed48.is_file():
                fail("tiers/talma_k48 missing frozen.clif")
            if seed48.stat().st_size != 1478585:
                fail("tiers/talma_k48 seed size differs")
            if hashlib.sha256(seed48.read_bytes()).hexdigest() != "a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46":
                fail("tiers/talma_k48 seed sha256 differs")
            k49 = root / "tiers" / "talma_k49"
            if not k49.is_dir():
                fail("frozen tree tiers/ missing talma_k49")
            files49 = [p for p in k49.rglob("*") if p.is_file()]
            if len(files49) != 92:
                fail(f"tiers/talma_k49 file count is {len(files49)} expected 92")
            seed49 = k49 / "frozen.clif"
            if not seed49.is_file():
                fail("tiers/talma_k49 missing frozen.clif")
            if seed49.stat().st_size != 1535983:
                fail("tiers/talma_k49 seed size differs")
            if hashlib.sha256(seed49.read_bytes()).hexdigest() != "e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641":
                fail("tiers/talma_k49 seed sha256 differs")
            k50 = root / "tiers" / "talma_k50"
            if not k50.is_dir():
                fail("frozen tree tiers/ missing talma_k50")
            files50 = [p for p in k50.rglob("*") if p.is_file()]
            if len(files50) != 92:
                fail(f"tiers/talma_k50 file count is {len(files50)} expected 92")
            seed50 = k50 / "frozen.clif"
            if not seed50.is_file():
                fail("tiers/talma_k50 missing frozen.clif")
            if seed50.stat().st_size != 1535983:
                fail("tiers/talma_k50 seed size differs")
            if hashlib.sha256(seed50.read_bytes()).hexdigest() != "e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641":
                fail("tiers/talma_k50 seed sha256 differs")
            k51 = root / "tiers" / "talma_k51"
            if not k51.is_dir():
                fail("frozen tree tiers/ missing talma_k51")
            files51 = [p for p in k51.rglob("*") if p.is_file()]
            if len(files51) != 94:
                fail(f"tiers/talma_k51 file count is {len(files51)} expected 94")
            seed51 = k51 / "frozen.clif"
            if not seed51.is_file():
                fail("tiers/talma_k51 missing frozen.clif")
            if seed51.stat().st_size != 1535983:
                fail("tiers/talma_k51 seed size differs")
            if hashlib.sha256(seed51.read_bytes()).hexdigest() != "e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641":
                fail("tiers/talma_k51 seed sha256 differs")
            k52 = root / "tiers" / "talma_k52"
            if not k52.is_dir():
                fail("frozen tree tiers/ missing talma_k52")
            files52 = [p for p in k52.rglob("*") if p.is_file()]
            if len(files52) != 94:
                fail(f"tiers/talma_k52 file count is {len(files52)} expected 94")
            seed52 = k52 / "frozen.clif"
            if not seed52.is_file():
                fail("tiers/talma_k52 missing frozen.clif")
            if seed52.stat().st_size != 1535983:
                fail("tiers/talma_k52 seed size differs")
            if hashlib.sha256(seed52.read_bytes()).hexdigest() != "e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641":
                fail("tiers/talma_k52 seed sha256 differs")
            k53 = root / "tiers" / "talma_k53"
            if not k53.is_dir():
                fail("frozen tree tiers/ missing talma_k53")
            files53 = [p for p in k53.rglob("*") if p.is_file()]
            if len(files53) != 95:
                fail(f"tiers/talma_k53 file count is {len(files53)} expected 95")
            seed53 = k53 / "frozen.clif"
            if not seed53.is_file():
                fail("tiers/talma_k53 missing frozen.clif")
            if seed53.stat().st_size != 1535983:
                fail("tiers/talma_k53 seed size differs")
            if hashlib.sha256(seed53.read_bytes()).hexdigest() != "e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641":
                fail("tiers/talma_k53 seed sha256 differs")
    return counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()

    license_bytes, license_sha, variants = check_root_license(root)
    readme_tokens = check_readme(root)
    plan_tokens = check_plan(root)
    check_root_hygiene(root)
    manifests = check_manifests(root)
    frozen = check_frozen_trees(root)
    if frozen is None:
        frozen_label = "skipped"
    else:
        frozen_label = (
            f"tiers={frozen['tiers']} archive_tiers={frozen['archive/tiers']} "
            f"archive_arcs={frozen['archive/arcs']}"
        )
    print(
        "LICENSE POLICY OK: "
        f"license_bytes={license_bytes} license_sha256={license_sha} "
        f"root_variants={variants} readme_license_tokens={readme_tokens} "
        f"plan_license_tokens={plan_tokens} cargo_manifests={manifests} "
        f"frozen_trees={frozen_label}"
    )


if __name__ == "__main__":
    main()
