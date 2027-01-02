#!/usr/bin/env python3
"""Immediate-parent fixed point, identity, benchmarking, and output-parity checks."""

from __future__ import annotations

import hashlib
import io
import math
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import sys
import tarfile
import tempfile

from behavior import BehaviorError, ASM, COMPILER, FIXTURES, ROOT, clif_function_base, compile_source, digest, include_args, require_ok, run_binary, run_command
from benchmark_summary import write_section
from structural import (
    MAINTENANCE_FIXED_POINT,
    MAINTENANCE_OUTCOME,
    MAINTENANCE_OUTPUT_PARITY,
    MAINTENANCE_PREFIX,
    MAINTENANCE_SIFT_HEADER,
    MAINTENANCE_TOTAL_HEADER,
    StructuralError,
    check_benchmark_text,
    check_ledger_text,
    ledger_rows,
    ledger_text,
    ledger_row_values,
)

SCRATCH = Path(os.environ.get("TALMA_GATE_SCRATCH", tempfile.mkdtemp(prefix="talma-parent-")))
SCRATCH.mkdir(parents=True, exist_ok=True)
positive_count = 0


def positive() -> None:
    global positive_count
    positive_count += 1


WORKLOAD_SIZES = {
    "literal_search": (16_000_000, 64_000_000, 256_000_000),
    "dir_walk": (1024, 4096, 16384),
    "json_filter": (100_000, 400_000, 1_600_000),
    "expr_interp": (500_000, 2_000_000, 8_000_000),
    "sort_map": (200_000, 800_000, 3_200_000),
}
RECOGNIZER_FIRES_HEADER = [
    "workload", "tw3-static-app", "tw3-static-expect", "store.i8x16",
    "vconst.i8x16", "splat.i8x16", "iadd.i8x16",
]
WORKLOAD_BINARY_SIZES_HEADER = [
    "workload", "raw parent bytes", "raw child bytes", "raw delta bytes",
    "safe parent bytes", "safe child bytes", "safe delta bytes",
]
SAFE_PEER_CONDITION_KEYS = (
    "collections root", "collections tree sha256", "safe Talma include roots",
    "safe Rust flags", "safe output equality", "profile contract",
)
SAFE_SOURCE_IDENTITY_HEADER = ["workload", "language", "source", "sha256"]
SAFE_AT_A_GLANCE_HEADER = [
    "workload", "largest size", "Safe Talma med (s)", "Safe Rust med (s)",
    "gcc C-O2 med (s)", "clang C-O2 med (s)", "T/gcc", "T/clang",
    "T/Safe-Rust", "Safe Talma/raw Talma", "Safe Rust/raw Rust",
    "output equality",
]
SAFE_RESULTS_HEADER = [
    "size", "Safe Talma min", "Safe Talma med", "Safe Talma max", "Safe Talma var",
    "Safe Rust min", "Safe Rust med", "Safe Rust max", "Safe Rust var",
    "T/C-O2 gcc", "T/C-O2 clang", "T/Safe-Rust",
    "Safe Talma/raw Talma", "Safe Rust/raw Rust",
]
SAFE_PEAK_RSS_HEADER = [
    "workload", "size", "Safe Talma (KiB)", "Safe Rust (KiB)", "C-O0 (KiB)",
    "C-O2 gcc (KiB)", "C-O2 clang (KiB)", "raw Talma (KiB)", "raw Rust (KiB)",
]


class ParentError(RuntimeError):
    pass


class NonAncestorError(ParentError):
    pass


def git(args: list[str], *, cwd: Path = ROOT, input_data: bytes | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", *args], cwd=cwd, input=input_data, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=90,
    )


def main_ref() -> str:
    for ref in ("main", "origin/main"):
        proc = git(["rev-parse", "--verify", ref])
        if proc.returncode == 0:
            return proc.stdout.decode().strip()
    raise ParentError("neither main nor origin/main is available")


def resolve_parent(root: Path, rows: list[list[str]]) -> tuple[str, list[str]]:
    row = rows[-1]
    if len(rows) == 1:
        commit = row[1]
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise ParentError("base parent is not a full commit id")
        parent_row = row
    else:
        name = row[1]
        if name != rows[-2][0]:
            raise ParentError(f"ledger parent tier {name} is not the previous tier {rows[-2][0]}")
        parent_row = rows[-2]
        proc = git(["rev-parse", "--verify", f"tier/{name}^{{commit}}"], cwd=root)
        if proc.returncode != 0:
            detail = proc.stderr.decode("utf-8", "replace").strip()
            raise ParentError(f"parent tag tier/{name} does not resolve: {detail}")
        commit = proc.stdout.decode("utf-8", "replace").strip()
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise ParentError(f"parent tag tier/{name} resolved to a non-commit id")
    return commit, parent_row


def parent_seed_sha256(root: Path, commit: str) -> str:
    proc = git(["show", f"{commit}:current/frozen.clif"], cwd=root)
    if proc.returncode != 0:
        raise ParentError(f"parent commit {commit} has no current/frozen.clif")
    return hashlib.sha256(proc.stdout).hexdigest()


def parent_from_ledger(root: Path = ROOT) -> str:
    text = (root / "TIERS.md").read_text(encoding="utf-8")
    rows = ledger_rows(text)
    row = check_ledger_text(text, root)
    if row not in rows:
        raise ParentError("ledger current row was not retained by the parser")
    commit, parent_row = resolve_parent(root, rows)
    expected = parent_row[3]
    actual = parent_seed_sha256(root, commit)
    if actual != expected:
        raise ParentError(f"parent commit seed sha256 {actual} != ledger row seed {expected}")
    return commit


def check_parent_commit(parent: str, ref: str) -> None:
    if not re.fullmatch(r"[0-9a-f]{40}", parent):
        raise ParentError("parent is not a full commit id")
    proc = git(["merge-base", "--is-ancestor", parent, ref])
    if proc.returncode == 0:
        return
    if proc.returncode == 1:
        raise NonAncestorError(f"parent {parent} is not an ancestor of {ref}")
    raise ParentError(f"git merge-base failed for {parent} and {ref}: {proc.stderr.decode('utf-8', 'replace')[:200]}")


def materialize_parent(parent: str) -> Path:
    destination = SCRATCH / "parent-current"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir()
    proc = git(["archive", parent, "current", "assembler", "stdlib", "collections", "benchmarks/workloads"])
    if proc.returncode != 0:
        raise ParentError(f"git archive failed for {parent}: {proc.stderr.decode('utf-8', 'replace')[:200]}")
    with tarfile.open(fileobj=io.BytesIO(proc.stdout), mode="r:") as archive:
        archive.extractall(destination)
    return destination / "current"


def build_compiler(seed: Path, tag: str, *, asm: Path | None = None) -> Path:
    if asm is None:
        asm = ASM
        if seed.parent.name == "current":
            candidate = assembler_binary(seed.parent)
            if candidate.is_file():
                asm = candidate
            elif assembler_root(seed.parent).is_dir():
                asm = select_parent_assembler(seed.parent, ROOT / "current")
    obj = SCRATCH / f"{tag}.o"
    binary = SCRATCH / tag
    require_ok(run_command([str(asm), str(seed), str(obj)]), f"assemble {tag}")
    require_ok(run_command(["cc", "-o", str(binary), str(obj)]), f"link {tag}")
    binary.with_name(f"{binary.name}.assembler").write_text(str(asm.resolve()) + "\n", encoding="utf-8")
    return binary


def assembler_root(current: Path) -> Path:
    return current.parent / "assembler"


def assembler_binary(current: Path) -> Path:
    return assembler_root(current) / "target" / "release" / "talma_assembler"


def build_parent_assembler(parent: Path) -> Path:
    root = assembler_root(parent)
    binary = assembler_binary(parent)
    env = os.environ.copy()
    env["CARGO_TARGET_DIR"] = str(root / "target")
    try:
        proc = subprocess.run(
            [
                "cargo", "build", "--release", "--locked",
                "--manifest-path", str(root / "Cargo.toml"),
            ],
            cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            check=False, timeout=300,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise ParentError(f"cannot build parent assembler: {exc}") from exc
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", "replace").splitlines()[-3:]
        raise ParentError(f"parent assembler build failed: {detail}")
    if not binary.is_file():
        raise ParentError(f"parent assembler build did not produce {binary}")
    return binary


def select_parent_assembler(parent: Path, child: Path) -> Path:
    if assembler_source_map(parent) == assembler_source_map(child):
        return ASM
    return build_parent_assembler(parent)


def self_emit(compiler: Path, source: Path, lib: Path, output: Path) -> None:
    proc = run_command([str(compiler), *include_args(lib), str(source)])
    require_ok(proc, f"self-emit {output.name}")
    if not proc.stdout:
        raise ParentError(f"self-emit {output.name} was empty")
    output.write_bytes(proc.stdout)


def tier_root(current: Path) -> Path:
    return current.parent


def runtime_source_map(current: Path) -> dict[str, bytes]:
    root = tier_root(current)
    stdlib_root = root / "stdlib" / "lib"
    collections_root = root / "collections" / "lib"
    workload_root = root / "benchmarks" / "workloads"
    for label, path in (
        ("stdlib", stdlib_root),
        ("collections", collections_root),
        ("workloads", workload_root),
    ):
        if not path.is_dir():
            raise ParentError(f"runtime {label} root is missing: {path}")
    paths = sorted(stdlib_root.rglob("*.talma"))
    paths.extend(sorted(collections_root.rglob("*.talma")))
    paths.extend(
        path
        for path in sorted(workload_root.rglob("*"))
        if path.is_file() and path.suffix in {".talma", ".c", ".rs"}
    )
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in paths
        if path.is_file()
    }


def tier_source_map(current: Path) -> dict[str, bytes]:
    return compiler_source_map(current) | runtime_source_map(current)


def identity(parent: Path, child: Path) -> bool:
    if (parent / "frozen.clif").read_bytes() != (child / "frozen.clif").read_bytes():
        return False
    return tier_source_map(parent) == tier_source_map(child)


def change_classes(parent: Path, child: Path) -> tuple[bool, bool]:
    compiler_changed = (
        (parent / "frozen.clif").read_bytes() != (child / "frozen.clif").read_bytes()
        or compiler_source_map(parent) != compiler_source_map(child)
    )
    runtime_changed = runtime_source_map(parent) != runtime_source_map(child)
    return compiler_changed, runtime_changed


def benchmark_path(parent: Path, child: Path) -> str:
    return "identity" if identity(parent, child) else "immediate-parent"


def workload_runner_changed(parent: Path, child: Path) -> bool:
    parent_runner = tier_root(parent) / "benchmarks" / "workloads" / "run.sh"
    child_runner = tier_root(child) / "benchmarks" / "workloads" / "run.sh"
    if not parent_runner.is_file() or not child_runner.is_file():
        return parent_runner.is_file() != child_runner.is_file()
    return parent_runner.read_bytes() != child_runner.read_bytes()


def changed_source_set(parent: Path, child: Path) -> set[str]:
    parent_sources = tier_source_map(parent)
    child_sources = tier_source_map(child)
    return {
        name
        for name in set(parent_sources) | set(child_sources)
        if parent_sources.get(name) != child_sources.get(name)
    }


def validate_ledger_changes(parent: Path, child: Path, root: Path) -> set[str]:
    rows = ledger_rows((root / "TIERS.md").read_text(encoding="utf-8"))
    if len(rows) < 2:
        raise ParentError("non-identity benchmark requires current and parent ledger rows")
    child_row = rows[-1]
    listed = ledger_changed_files(child_row[4])
    actual = changed_source_set(parent, child)
    child_sources = tier_source_map(child)
    parent_sources = tier_source_map(parent)
    missing = listed - set(child_sources)
    if missing:
        raise ParentError(f"ledger changed source names are absent from child: {sorted(missing)}")
    unchanged = {
        name for name in listed
        if name in child_sources and child_sources[name] == parent_sources.get(name)
    }
    if unchanged:
        raise ParentError(f"ledger lists unchanged source files as changed: {sorted(unchanged)}")
    if listed != actual:
        raise ParentError(
            "ledger changed source files differ from the parent comparison: "
            f"listed={sorted(listed)} actual={sorted(actual)}"
        )
    return listed


def fixed_point_matches(a: bytes, b: bytes, c: bytes, seed: bytes) -> bool:
    return a == b == c == seed


def require_fixed_point(a: bytes, b: bytes, c: bytes, seed: bytes) -> None:
    if not fixed_point_matches(a, b, c, seed):
        raise ParentError("fixed point does not satisfy clif_A == clif_B == clif_C == current/frozen.clif")


def emit_fixed_point(
    child: Path,
    parent_compiler: Path,
    child_compiler: Path,
    tag: str,
    *,
    a_source: Path | None = None,
    a_lib: Path | None = None,
) -> tuple[bytes, bytes, bytes]:
    """Emit A/B/C, with child source and include roots by default."""
    a = SCRATCH / f"{tag}-A.clif"
    b = SCRATCH / f"{tag}-B.clif"
    c = SCRATCH / f"{tag}-C.clif"
    self_emit(
        parent_compiler,
        a_source or child / "src" / "compiler.talma",
        a_lib or child / "lib",
        a,
    )
    self_emit(child_compiler, child / "src" / "compiler.talma", child / "lib", b)
    self_emit(child_compiler, child / "src" / "compiler.talma", child / "lib", c)
    return a.read_bytes(), b.read_bytes(), c.read_bytes()


def check_fixed_point(parent: Path, child: Path, parent_compiler: Path, child_compiler: Path, *, child_asm: Path = ASM) -> int:
    a, b, c = emit_fixed_point(child, parent_compiler, child_compiler, "fixed-point")
    seed = (child / "frozen.clif").read_bytes()
    require_fixed_point(a, b, c, seed)
    print(f"parent fixed point: clif_A == clif_B == clif_C == current/frozen.clif; sha256={digest(seed)}")
    positive()

    # Execute a compiler built from a mutated scratch seed. A build failure or a
    # non-fixed-point result rejects the mutation; an accepted fixed point fails.
    changed = SCRATCH / "fixed-point-fault.clif"
    changed.write_bytes(seed + b"\n")
    fault_output = SCRATCH / "fixed-point-fault-output.clif"
    detail = ""
    try:
        fault_compiler = build_compiler(changed, "fixed-point-fault-compiler", asm=child_asm)
        self_emit(fault_compiler, child / "src" / "compiler.talma", child / "lib", fault_output)
    except (BehaviorError, ParentError, OSError, subprocess.SubprocessError) as exc:
        rejected = True
        detail = f" during build/run: {exc}"
    else:
        rejected = fault_output.read_bytes() != changed.read_bytes()
        detail = (
            f" output sha256={digest(fault_output.read_bytes())}"
            f" seed sha256={digest(changed.read_bytes())}"
        )
    if not rejected:
        raise ParentError("mutated scratch fixed-point seed was accepted")
    print("parent fixed-point fault: mutated scratch seed rejected" + detail)
    return 1


def check_nonidentity_fixed_point(parent: Path, child: Path, *, parent_asm: Path = ASM, child_asm: Path = ASM) -> int:
    """Exercise the old A-source bug with a scratch bootstrap and its fault."""
    parent_copy = SCRATCH / "nonidentity-fixed-point-parent"
    child_copy = SCRATCH / "nonidentity-fixed-point-child"
    shutil.copytree(parent, parent_copy)
    shutil.copytree(child, child_copy)
    source = child_copy / "src" / "compiler.talma"
    source.write_bytes(
        source.read_bytes()
        + b"\n(defn gateUnused ((x i64)) i64 (iadd x 1))\n"
    )
    scratch_parent_compiler = build_compiler(
        parent_copy / "frozen.clif", "nonidentity-parent-compiler", asm=parent_asm
    )
    bootstrap_a = SCRATCH / "nonidentity-bootstrap-A.clif"
    self_emit(scratch_parent_compiler, source, child_copy / "lib", bootstrap_a)
    new_seed = bootstrap_a.read_bytes()
    if new_seed == (parent_copy / "frozen.clif").read_bytes():
        raise ParentError("scratch source change did not change emitted CLIF")
    (child_copy / "frozen.clif").write_bytes(new_seed)
    new_child_compiler = build_compiler(bootstrap_a, "nonidentity-child-compiler", asm=child_asm)

    a, b, c = emit_fixed_point(
        child_copy, scratch_parent_compiler, new_child_compiler, "nonidentity-fixed-point"
    )
    require_fixed_point(a, b, c, new_seed)
    positive()
    print(f"parent fixed-point positive: scratch non-identity A/B/C accepted; sha256={digest(new_seed)}")

    old_a, old_b, old_c = emit_fixed_point(
        child_copy,
        scratch_parent_compiler,
        new_child_compiler,
        "nonidentity-old-parent-source",
        a_source=parent_copy / "src" / "compiler.talma",
        a_lib=parent_copy / "lib",
    )
    if old_a == a:
        raise ParentError("old parent-source A did not differ from child-source A")
    try:
        require_fixed_point(old_a, old_b, old_c, new_seed)
    except ParentError as exc:
        print(f"parent fixed-point fault: old parent-source A rejected: {exc}")
    else:
        raise ParentError("old parent-source A fixed point was accepted")
    return 1


def compile_pair(source: Path, tag: str, parent_compiler: Path, child_compiler: Path, parent_lib: Path, child_lib: Path | None = None, *, parent_asm: Path = ASM, child_asm: Path = ASM) -> tuple[Path, Path, Path, Path]:
    child_lib = child_lib or ROOT / "current" / "lib"
    parent_clif, parent_bin = compile_source(source, f"{tag}-parent", compiler=parent_compiler, lib=parent_lib, link=True, asm=parent_asm)
    child_clif, child_bin = compile_source(source, f"{tag}-child", compiler=child_compiler, lib=child_lib, link=True, asm=child_asm)
    assert parent_bin is not None and child_bin is not None
    if parent_clif.read_bytes() != child_clif.read_bytes():
        raise ParentError(f"parent/child CLIF parity failed for {source.name}")
    return parent_clif, parent_bin, child_clif, child_bin


def require_same_output(parent_run: subprocess.CompletedProcess[bytes], child_run: subprocess.CompletedProcess[bytes], label: str) -> None:
    require_ok(parent_run, f"run parent {label}")
    require_ok(child_run, f"run child {label}")
    if (parent_run.returncode, parent_run.stdout, parent_run.stderr) != (child_run.returncode, child_run.stdout, child_run.stderr):
        raise ParentError(f"parent/child output parity failed for {label}")


def write_tree(root_dir: Path, nfiles: int) -> None:
    """Generate the same deterministic directory-walk input as the runner."""
    root_dir.mkdir(parents=True, exist_ok=True)
    for i in range(nfiles):
        p = root_dir / f"a{i % 3}" / f"b{(i // 3) % 4}" / f"c{(i // 12) % 2}"
        p.mkdir(parents=True, exist_ok=True)
        size = 1 + ((i * 37 + 11) % 97)
        data = bytes((((j * 37) + 11) & 255) for j in range(size))
        (p / f"f{i:05d}.bin").write_bytes(data)


def workload_args(name: str, size: int, tree_paths: dict[int, Path]) -> list[str]:
    return [str(tree_paths[size])] if name == "dir_walk" else [str(size)]


def build_parity_peers(name: str, child_root: Path, tag: str) -> dict[str, Path]:
    base = child_root / "benchmarks" / "workloads" / name / name
    sources = {
        "c0": base.with_suffix(".c"),
        "c2": base.with_suffix(".c"),
        "clang": base.with_suffix(".c"),
        "rust": base.with_suffix(".rs"),
    }
    for source in sources.values():
        if not source.is_file():
            raise ParentError(f"missing workload peer source: {source}")
    binaries = {
        "c0": SCRATCH / f"{tag}-c0",
        "c2": SCRATCH / f"{tag}-c2",
        "clang": SCRATCH / f"{tag}-clang",
        "rust": SCRATCH / f"{tag}-rust",
    }
    commands = {
        "c0": ["gcc", "-O0", "-o", str(binaries["c0"]), str(sources["c0"])],
        "c2": ["gcc", "-O2", "-o", str(binaries["c2"]), str(sources["c2"])],
        "clang": ["clang", "-O2", "-o", str(binaries["clang"]), str(sources["clang"])],
        "rust": ["rustc", "-O", "-o", str(binaries["rust"]), str(sources["rust"])],
    }
    for implementation, command in commands.items():
        require_ok(run_command(command), f"build {implementation} peer for {name}")
    return binaries


def clif_markers(clif: Path) -> tuple[int, int]:
    lines = clif.read_text(encoding="utf-8").splitlines()
    return lines.count("; tw3-static-app"), lines.count("; tw3-static-expect")


def split_clif_functions(data: bytes, label: str) -> tuple[bytes, list[tuple[str, bytes]]]:
    from behavior import split_clif_functions as _shared_split_clif_functions
    try:
        return _shared_split_clif_functions(data, label)
    except BehaviorError as exc:
        raise ParentError(str(exc)) from exc


def require_tw3_shape_temp_clif_transition(parent_data: bytes, child_data: bytes, label: str) -> None:
    from behavior import require_tw3_shape_temp_clif_transition as _shared_prelude_transition
    try:
        _shared_prelude_transition(parent_data, child_data, label)
    except BehaviorError as exc:
        raise ParentError(str(exc)) from exc



def require_appnum_new_form(app: bytes, label: str) -> None:
    """Structural check for the bounded one-pass backwards appNum form."""
    text = app.decode("utf-8", "replace")
    if b" = call " in app or re.search(rb"\bcall\s+fn\d+\(", app):
        raise ParentError(f"{label}: child appNum still calls helpers")
    if "iconst.i64 99999999" not in text or " = icmp ule " not in text:
        raise ParentError(
            f"{label}: child appNum is not the bounded one-pass form (missing bound guard)"
        )
    if " = srem " not in text or " = sdiv " not in text:
        raise ParentError(f"{label}: child appNum lacks fused digit lanes")
    if "load.i8" not in text or text.count("store.i8 ") < 2:
        raise ParentError(f"{label}: child appNum lacks fused swap lanes")
    return_blocks = 0
    backward_leaf = False
    for match in re.finditer(r"^(block\d+)(?:\([^)]*\))?:\n((?:[ \t]+.*\n?)*)", text, re.M):
        body = match.group(2)
        lines = [line for line in body.splitlines() if line.strip()]
        if not lines or not lines[-1].strip().startswith("return "):
            continue
        if "store.i8 " in body and "load.i8 " not in body:
            return_blocks += 1
            if re.search(r"store\.i8 v\d+, v\d+\+[1-7]\b", body):
                backward_leaf = True
    if return_blocks < 9:
        raise ParentError(
            f"{label}: child appNum lacks backwards leaf returns (found {return_blocks})"
        )
    if not backward_leaf:
        raise ParentError(f"{label}: child appNum lacks backwards offset stores")


def require_appnum_pair_new(parent_bytes: bytes, child_bytes: bytes, label: str) -> None:
    """Require a differing appNum pair whose child block has the new form."""
    parent_preamble, parent_functions = split_clif_functions(parent_bytes, f"{label} parent")
    child_preamble, child_functions = split_clif_functions(child_bytes, f"{label} child")
    parent_indices = [i for i, (name, _) in enumerate(parent_functions)
                      if clif_function_base(name) == "appNum"]
    child_indices = [i for i, (name, _) in enumerate(child_functions)
                     if clif_function_base(name) == "appNum"]
    if len(parent_indices) != 1 or len(child_indices) != 1:
        raise ParentError(
            f"{label}: expected exactly one appNum function on each side "
            f"(parent={len(parent_indices)} child={len(child_indices)})"
        )
    parent_app = parent_functions[parent_indices[0]][1]
    child_app = child_functions[child_indices[0]][1]
    parent_generic = (
        parent_app.count(b" = call ") >= 2
        and b"digGo" in parent_app and b"revRange" in parent_app
    )
    parent_fused = (
        b" = call " not in parent_app
        and re.search(rb"\bcall\s+fn\d+\(", parent_app) is None
        and b" = srem " in parent_app and b" = sdiv " in parent_app
        and b"load.i8" in parent_app and parent_app.count(b"store.i8 ") >= 2
    )
    if not parent_generic and not parent_fused:
        raise ParentError(
            f"{label}: parent appNum is not the generic helper-call form or a fused form"
        )
    if parent_app == child_app:
        raise ParentError(f"{label}: child appNum is unfused (identical to parent)")
    require_appnum_new_form(child_app, label)


def require_appnum_transition(parent_bytes: bytes, child_bytes: bytes, label: str) -> None:
    """Accept an equal fused appNum pair, a generic-parent to fused-child pair,
    or a fused-parent to new one-pass fused-child pair when the parent/child
    CLIF difference is confined to appNum."""
    if parent_bytes == child_bytes:
        _, functions = split_clif_functions(parent_bytes, f"{label} equal")
        indices = [i for i, (name, _) in enumerate(functions)
                   if clif_function_base(name) == "appNum"]
        if len(indices) != 1:
            raise ParentError(
                f"{label}: equal CLIF expected exactly one appNum function "
                f"(found {len(indices)})"
            )
        app = functions[indices[0]][1]
        if b" = call " in app or re.search(rb"\bcall\s+fn\d+\(", app):
            raise ParentError(f"{label}: equal appNum still calls helpers")
        if b" = srem " not in app or b" = sdiv " not in app:
            raise ParentError(f"{label}: equal appNum lacks fused digit lanes")
        if b"load.i8" not in app or app.count(b"store.i8 ") < 2:
            raise ParentError(f"{label}: equal appNum lacks fused swap lanes")
        return
    parent_preamble, parent_functions = split_clif_functions(parent_bytes, f"{label} parent")
    child_preamble, child_functions = split_clif_functions(child_bytes, f"{label} child")
    if parent_preamble != child_preamble:
        raise ParentError(f"{label}: CLIF preamble differs outside appNum")
    parent_names = [name for name, _ in parent_functions]
    child_names = [name for name, _ in child_functions]
    if parent_names != child_names:
        raise ParentError(f"{label}: CLIF function order or names differ outside appNum")
    parent_indices = [i for i, name in enumerate(parent_names) if clif_function_base(name) == "appNum"]
    child_indices = [i for i, name in enumerate(child_names) if clif_function_base(name) == "appNum"]
    if len(parent_indices) != 1 or len(child_indices) != 1:
        raise ParentError(
            f"{label}: expected exactly one appNum function on each side "
            f"(parent={len(parent_indices)} child={len(child_indices)})"
        )
    appnum_index = parent_indices[0]
    for index, ((name, parent_block), (_, child_block)) in enumerate(
        zip(parent_functions, child_functions)
    ):
        if index == appnum_index:
            continue
        if parent_block != child_block:
            raise ParentError(f"{label}: CLIF differs outside appNum in function {name}")
    parent_app = parent_functions[appnum_index][1]
    child_app = child_functions[child_indices[0]][1]
    parent_generic = (
        parent_app.count(b" = call ") >= 2
        and b"digGo" in parent_app and b"revRange" in parent_app
    )
    parent_fused = (
        b" = call " not in parent_app
        and re.search(rb"\bcall\s+fn\d+\(", parent_app) is None
        and b" = srem " in parent_app and b" = sdiv " in parent_app
        and b"load.i8" in parent_app and parent_app.count(b"store.i8 ") >= 2
    )
    if not parent_generic and not parent_fused:
        raise ParentError(
            f"{label}: parent appNum is not the generic helper-call form or a fused form"
        )
    if parent_app == child_app:
        raise ParentError(f"{label}: child appNum is unfused (identical to parent)")
    if b" = call " in child_app or re.search(rb"\bcall\s+fn\d+\(", child_app):
        raise ParentError(f"{label}: child appNum still calls helpers")
    if b" = srem " not in child_app or b" = sdiv " not in child_app:
        raise ParentError(f"{label}: child appNum lacks fused digit lanes")
    if b"load.i8" not in child_app or child_app.count(b"store.i8 ") < 2:
        raise ParentError(f"{label}: child appNum lacks fused swap lanes")
    if parent_fused:
        require_appnum_new_form(child_app, label)



JSON_FILTER_PARSER_FUNCTIONS = frozenset({"jExpect", "jRec", "jArrayGo", "main"})


def require_confined_transition(parent_bytes: bytes, child_bytes: bytes,
                                allowed: frozenset[str], label: str) -> None:
    """Accept a parent/child CLIF difference confined to the named functions;
    the preamble, function names, and function order stay identical."""
    parent_preamble, parent_functions = split_clif_functions(parent_bytes, f"{label} parent")
    child_preamble, child_functions = split_clif_functions(child_bytes, f"{label} child")
    if parent_preamble != child_preamble:
        raise ParentError(f"{label}: CLIF preamble differs outside the confined functions")
    parent_names = [name for name, _ in parent_functions]
    child_names = [name for name, _ in child_functions]
    if parent_names != child_names:
        raise ParentError(f"{label}: CLIF function order or names differ")
    diffs = {
        clif_function_base(name)
        for (name, parent_block), (_, child_block) in zip(parent_functions, child_functions)
        if parent_block != child_block
    }
    extra = sorted(diffs - allowed)
    if extra:
        raise ParentError(
            f"{label}: CLIF differs outside the confined functions: {', '.join(extra)}"
        )


def mutate_function_outside(data: bytes, allowed: frozenset[str], label: str) -> bytes:
    preamble, functions = split_clif_functions(data, f"{label} mutation")
    for index, (name, block) in enumerate(functions):
        if clif_function_base(name) in allowed:
            continue
        newline = block.find(b"\n")
        if newline < 0:
            raise ParentError(f"{label}: function {name} has no body line")
        mutated = block[:newline + 1] + b"    ; outside-confined-functions\n" + block[newline + 1:]
        blocks = [candidate for _, candidate in functions]
        blocks[index] = mutated
        return preamble + b"".join(blocks)
    raise ParentError(f"{label}: no function outside the confined set available")


def mutate_appnum_function(data: bytes, label: str) -> bytes:
    preamble, functions = split_clif_functions(data, f"{label} appNum mutation")
    for index, (name, block) in enumerate(functions):
        if clif_function_base(name) != "appNum":
            continue
        newline = block.find(b"\n")
        if newline < 0:
            raise ParentError(f"{label}: function {name} has no body line")
        mutated = (
            block[:newline + 1]
            + b"    v99999 = call fn99(v0, v1, v2)\n"
            + block[newline + 1:]
        )
        blocks = [candidate for _, candidate in functions]
        blocks[index] = mutated
        return preamble + b"".join(blocks)
    raise ParentError(f"{label}: no appNum function available for unfused mutation")


def replace_appnum_with_parent(parent_bytes: bytes, child_bytes: bytes, label: str) -> bytes:
    parent_preamble, parent_functions = split_clif_functions(parent_bytes, f"{label} parent")
    child_preamble, child_functions = split_clif_functions(child_bytes, f"{label} child")
    if parent_preamble != child_preamble:
        raise ParentError(f"{label}: preamble differs before unfused-child construction")
    parent_names = [name for name, _ in parent_functions]
    child_names = [name for name, _ in child_functions]
    if parent_names != child_names:
        raise ParentError(f"{label}: function names differ before unfused-child construction")
    parent_indices = [i for i, name in enumerate(parent_names) if clif_function_base(name) == "appNum"]
    child_indices = [i for i, name in enumerate(child_names) if clif_function_base(name) == "appNum"]
    if len(parent_indices) != 1 or len(child_indices) != 1:
        raise ParentError(f"{label}: cannot construct unfused child without one appNum per side")
    parent_app = parent_functions[parent_indices[0]][1]
    blocks = [
        parent_app if i == child_indices[0] else block
        for i, (_, block) in enumerate(child_functions)
    ]
    return child_preamble + b"".join(blocks)


def mutate_non_appnum_function(data: bytes, label: str) -> bytes:
    preamble, functions = split_clif_functions(data, f"{label} mutation")
    for index, (name, block) in enumerate(functions):
        if clif_function_base(name) == "appNum":
            continue
        newline = block.find(b"\n")
        if newline < 0:
            raise ParentError(f"{label}: function {name} has no body line")
        mutated = block[:newline + 1] + b"    ; non-appnum-difference\n" + block[newline + 1:]
        blocks = [candidate for _, candidate in functions]
        blocks[index] = mutated
        return preamble + b"".join(blocks)
    raise ParentError(f"{label}: no non-appNum function available for mutation")


VECTOR_CLIF_OPS = ("store.i8x16", "vconst.i8x16", "splat.i8x16", "iadd.i8x16")
VECTOR_CLIF_EXPECTED = (2, 3, 1, 4)


def require_literal_search_vector_clif(parent_bytes: bytes, child_bytes: bytes) -> None:
    parent_text = parent_bytes.decode("utf-8")
    child_text = child_bytes.decode("utf-8")
    parent_ops = tuple(parent_text.count(op) for op in VECTOR_CLIF_OPS)
    child_ops = tuple(child_text.count(op) for op in VECTOR_CLIF_OPS)
    expected_lanes = "vconst.i8x16 [0 37 74 111 148 185 222 3 40 77 114 151 188 225 6 43]"
    if parent_bytes == child_bytes:
        if parent_ops != VECTOR_CLIF_EXPECTED or child_ops != VECTOR_CLIF_EXPECTED:
            raise ParentError(
                "literal_search identical parent/child CLIF lacks expected vector ops: "
                f"parent={parent_ops} child={child_ops} expected={VECTOR_CLIF_EXPECTED}"
            )
        if expected_lanes not in parent_text:
            raise ParentError(
                "literal_search identical parent/child CLIF is missing canonical C=37 lane constants"
            )
        return
    if parent_ops != VECTOR_CLIF_EXPECTED:
        raise ParentError(
            f"literal_search parent CLIF vector op counts mismatch: actual={parent_ops} expected={VECTOR_CLIF_EXPECTED}"
        )
    if child_ops != VECTOR_CLIF_EXPECTED:
        raise ParentError(
            "literal_search child CLIF vector op counts mismatch: "
            f"actual={child_ops} expected={VECTOR_CLIF_EXPECTED}"
        )
    if expected_lanes not in parent_text:
        raise ParentError("literal_search parent CLIF is missing canonical C=37 lane constants")
    if expected_lanes not in child_text:
        raise ParentError("literal_search child CLIF is missing canonical C=37 lane constants")
    require_appnum_transition(parent_bytes, child_bytes, "literal_search")


JSON_FILTER_MARKERS = (7, 7)


def mutate_appnum_block(data: bytes, old: bytes, new: bytes, label: str) -> bytes:
    preamble, functions = split_clif_functions(data, label)
    changed = False
    blocks = []
    for name, block in functions:
        if clif_function_base(name) == "appNum" and not changed:
            if old not in block:
                raise ParentError(f"{label}: appNum mutation matched nothing")
            block = block.replace(old, new, 1)
            changed = True
        blocks.append(block)
    if not changed:
        raise ParentError(f"{label}: no appNum function available for mutation")
    return preamble + b"".join(blocks)


def clif_diff_bases(parent_bytes: bytes, child_bytes: bytes, label: str) -> set[str] | None:
    parent_preamble, parent_functions = split_clif_functions(parent_bytes, f"{label} parent")
    child_preamble, child_functions = split_clif_functions(child_bytes, f"{label} child")
    if parent_preamble != child_preamble:
        return None
    if [name for name, _ in parent_functions] != [name for name, _ in child_functions]:
        return None
    return {
        clif_function_base(name)
        for (name, parent_block), (_, child_block) in zip(parent_functions, child_functions)
        if parent_block != child_block
    }


def require_json_filter_inline_num_acc(parent_bytes: bytes, child_bytes: bytes,
                                        label: str) -> None:
    """Require the bounded inline numeric-accumulator transition in jRec: the
    parent jRec calls its four-argument jNumGo helper and the child jRec has one
    inline range-checked accumulator loop per parent call with no remaining call
    to that helper."""
    parent_preamble, parent_functions = split_clif_functions(parent_bytes, f"{label} parent")
    child_preamble, child_functions = split_clif_functions(child_bytes, f"{label} child")
    parent_blocks = {
        clif_function_base(name): block
        for name, block in parent_functions
    }
    child_blocks = {
        clif_function_base(name): block
        for name, block in child_functions
    }
    if "jRec" not in parent_blocks or "jRec" not in child_blocks:
        raise ParentError(f"{label}: missing jRec function for inline accumulator check")
    parent_jrec = parent_blocks["jRec"]
    child_jrec = child_blocks["jRec"]

    def helper_index(block: bytes) -> bytes | None:
        for match in re.finditer(rb"fn(\d+) = %([^\s]+) sig", block):
            if match.group(2).endswith(b"jNumGo"):
                return match.group(1)
        return None

    parent_idx = helper_index(parent_jrec)
    if parent_idx is None:
        raise ParentError(f"{label}: parent jRec does not declare the jNumGo helper")
    parent_calls = len(re.findall(rb" = call fn" + parent_idx + rb"\(", parent_jrec))
    if parent_calls == 0:
        raise ParentError(f"{label}: parent jRec has no jNumGo call to specialize")
    child_idx = helper_index(child_jrec)
    child_calls = (
        len(re.findall(rb" = call fn" + child_idx + rb"\(", child_jrec))
        if child_idx is not None else 0
    )
    if child_calls != 0:
        raise ParentError(
            f"{label}: child jRec still calls jNumGo at {child_calls} site(s)"
        )
    expected_calls = parent_jrec.count(b" = call ") - parent_calls
    if child_jrec.count(b" = call ") != expected_calls:
        raise ParentError(
            f"{label}: child jRec call count {child_jrec.count(b' = call ')} "
            f"!= expected non-helper calls {expected_calls}"
        )
    blocks = re.findall(
        rb"^(block\d+)(?:\([^)]*\))?:\n((?:[ \t]+.*\n?)*)", child_jrec, re.M
    )
    inline_blocks = sum(
        1 for _, body in blocks
        if (b" = uload8.i64 " in body and b" = isub " in body
            and b" = icmp ule " in body and b"brif " in body)
    )
    if inline_blocks != parent_calls:
        raise ParentError(
            f"{label}: child jRec has {inline_blocks} inline accumulator loops, "
            f"expected {parent_calls}"
        )
    if child_jrec.count(b" = imul ") < parent_calls:
        raise ParentError(f"{label}: child jRec lacks inline accumulator multiply lanes")
    if child_jrec.count(b"store.i64 ") < parent_calls:
        raise ParentError(f"{label}: child jRec lacks inline accumulator stores")


def mutate_json_filter_rec_block(data: bytes, old: bytes, new: bytes, label: str) -> bytes:
    preamble, functions = split_clif_functions(data, label)
    changed = False
    blocks = []
    for name, block in functions:
        if clif_function_base(name) == "jRec" and not changed:
            if old not in block:
                raise ParentError(f"{label}: jRec mutation matched nothing")
            block = block.replace(old, new, 1)
            changed = True
        blocks.append(block)
    if not changed:
        raise ParentError(f"{label}: no jRec function available for mutation")
    return preamble + b"".join(blocks)


def require_json_filter_clif(parent_bytes: bytes, child_bytes: bytes) -> str:
    """Accept equal 7/7 json_filter CLIF, a differing 7/7 pair, or the legacy
    pre-static-bytes 0/0 parent against a 7/7 child."""
    parent_text = parent_bytes.decode("utf-8")
    child_text = child_bytes.decode("utf-8")
    parent_markers = (
        parent_text.count("; tw3-static-app"),
        parent_text.count("; tw3-static-expect"),
    )
    child_markers = (
        child_text.count("; tw3-static-app"),
        child_text.count("; tw3-static-expect"),
    )
    if parent_bytes == child_bytes:
        if parent_markers != JSON_FILTER_MARKERS or child_markers != JSON_FILTER_MARKERS:
            raise ParentError(
                "json_filter identical CLIF markers mismatch: "
                f"parent={parent_markers} child={child_markers} expected={JSON_FILTER_MARKERS}"
            )
        return "identical"
    if parent_markers == JSON_FILTER_MARKERS and child_markers == JSON_FILTER_MARKERS:
        diff_bases = clif_diff_bases(parent_bytes, child_bytes, "json_filter")
        if diff_bases is not None and "appNum" in diff_bases:
            require_confined_transition(
                parent_bytes, child_bytes,
                JSON_FILTER_PARSER_FUNCTIONS | {"appNum"}, "json_filter",
            )
            if "jRec" in diff_bases:
                require_json_filter_inline_num_acc(parent_bytes, child_bytes, "json_filter")
            require_appnum_pair_new(parent_bytes, child_bytes, "json_filter")
            return "appnum-transition"
        require_confined_transition(
            parent_bytes, child_bytes, JSON_FILTER_PARSER_FUNCTIONS, "json_filter"
        )
        if diff_bases is not None and "jRec" in diff_bases:
            require_json_filter_inline_num_acc(parent_bytes, child_bytes, "json_filter")
        return "parser-transition"
    if parent_markers == (0, 0) and child_markers == JSON_FILTER_MARKERS:
        return "static-bytes"
    raise ParentError(
        "json_filter CLIF markers mismatch: "
        f"parent={parent_markers} child={child_markers}"
    )


DIR_WALK_OLD_MARKERS = (
    b"%opendir",
    b"%readdir",
    b"%closedir",
    b"D$$std_2fdir$$dirOpen",
    b"D$$std_2fdir$$dirNextInto",
    b"D$$std_2fdir$$dirClose",
)
DIR_WALK_RAW_MARKERS = (
    b"%getdents64",
    b"D$$std_2fdirraw$$dirOpenRaw",
    b"D$$std_2fdirraw$$dirNextIntoRaw",
    b"D$$std_2fdirraw$$dirCloseRaw",
)
DIR_WALK_OLD_CALLS = (b"%opendir", b"%readdir", b"%closedir")


def require_dir_walk_raw_clif(parent_bytes: bytes, child_bytes: bytes) -> None:
    """Accept an equal raw pair or a parent/child change confined to appNum."""
    if parent_bytes == child_bytes:
        missing = [marker.decode() for marker in DIR_WALK_RAW_MARKERS
                   if marker not in parent_bytes]
        if missing:
            raise ParentError(
                "dir_walk equal parent/child CLIF lacks raw markers: "
                + ", ".join(missing)
            )
        old_calls = [marker.decode() for marker in DIR_WALK_OLD_CALLS
                     if marker in parent_bytes]
        if old_calls:
            raise ParentError(
                "dir_walk equal parent/child CLIF carries old directory calls: "
                + ", ".join(old_calls)
            )
        return
    missing_parent = [marker.decode() for marker in DIR_WALK_RAW_MARKERS
                      if marker not in parent_bytes]
    if missing_parent:
        raise ParentError(
            "dir_walk parent CLIF lacks raw std/dirraw markers: "
            + ", ".join(missing_parent)
        )
    missing_raw = [marker.decode() for marker in DIR_WALK_RAW_MARKERS
                   if marker not in child_bytes]
    if missing_raw:
        raise ParentError(
            "dir_walk child CLIF lacks raw std/dirraw markers: "
            + ", ".join(missing_raw)
        )
    old_calls = [marker.decode() for marker in DIR_WALK_OLD_CALLS
                 if marker in child_bytes]
    if old_calls:
        raise ParentError(
            "dir_walk child CLIF carries old directory calls: "
            + ", ".join(old_calls)
        )
    require_appnum_transition(parent_bytes, child_bytes, "dir_walk")


RAW_TRANSITION_NEW_EXTERNS = (
    b";@externfunc malloc (i64) -> i64\n",
    b";@externfunc free (i64) -> i64\n",
    b";@externfunc memcpy (i64, i64, i64) -> i64\n",
    b";@externfunc memcmp (i64, i64, i64) -> i32\n",
    b";@externfunc exit (i32) -> noreturn\n",
)
RAW_TRANSITION_NEW_EXTERN_NAMES = (b"malloc", b"free", b"memcpy", b"memcmp", b"exit")
RAW_TRANSITION_GROUP_SIZES = (51, 1, 18, 18, 3)
RAW_TRANSITION_ADDED_FUNCTIONS = (
    "tagV$$std_2ferror$$IoError",
    "v$$std_2ferror$$IoError",
    "v$$std_2ferror$$IoErrorErrnoValue",
    "tagV$$std_2ferror$$InvalidArgument",
    "v$$std_2ferror$$InvalidArgument",
    "tagV$$std_2ferror$$EmbeddedNul",
    "v$$std_2ferror$$EmbeddedNul",
    "tagV$$std_2ferror$$InvalidHandle",
    "v$$std_2ferror$$InvalidHandle",
    "tagV$$std_2ferror$$OutOfRange",
    "v$$std_2ferror$$OutOfRange",
    "tagV$$std_2ferror$$InsufficientCapacity",
    "v$$std_2ferror$$InsufficientCapacity",
    "tagV$$std_2ferror$$InvalidUtf8",
    "v$$std_2ferror$$InvalidUtf8",
    "tagV$$std_2ferror$$SizeLimit",
    "v$$std_2ferror$$SizeLimit",
    "tagV$$std_2fbuffer$$MkBuffer",
    "v$$std_2fbuffer$$MkBuffer",
    "v$$std_2fbuffer$$MkBufferLen",
    "v$$std_2fbuffer$$MkBufferCap",
    "v$$std_2fbuffer$$MkBufferData",
    "D$$std_2fbuffer$$bufCopyBack",
    "D$$std_2fbuffer$$bufFreeData",
    "D$$std_2fbuffer$$bufCopyStringGo",
    "D$$std_2fbuffer$$bufGrowCap",
    "D$$std_2fbuffer$$bufNew",
    "D$$std_2fbuffer$$bufEmpty",
    "D$$std_2fbuffer$$bufLen",
    "D$$std_2fbuffer$$bufCap",
    "D$$std_2fbuffer$$bufByte",
    "D$$std_2fbuffer$$bufSetByte",
    "D$$std_2fbuffer$$bufPutByte",
    "D$$std_2fbuffer$$bufPushByte",
    "D$$std_2fbuffer$$bufAppendBytes",
    "D$$std_2fbuffer$$bufAppendString",
    "D$$std_2fbuffer$$bufFromString",
    "D$$std_2fbuffer$$bufClear",
    "D$$std_2fbuffer$$bufToBytes",
    "D$$std_2fbuffer$$bufCopyRange",
    "D$$std_2fbuffer$$bufToString",
    "D$$std_2fbuffer$$bufSetRangeFrom",
    "D$$std_2fbuffer$$bufRangeEq",
    "D$$std_2fbuffer$$bufFree",
    "D$$std_2fbuffer$$bufFillGo",
    "D$$std_2fbuffer$$bufNewFilled",
    "D$$std_2fbuffer$$bufAppendViewGo",
    "D$$std_2fbuffer$$bufAppendView",
    "D$$std_2fbuffer$$bufAppendBuffer",
    "D$$std_2fbuffer$$bufToBuffer",
    "D$$std_2fbuffer$$bufToStringView",
    "D$$std_2fargs$$argIntoBuffer",
    "tagV$$std_2fresult$$Ok$i64$T$$std_2ferror$$Error",
    "v$$std_2fresult$$Ok$i64$T$$std_2ferror$$Error",
    "v$$std_2fresult$$Ok$i64$T$$std_2ferror$$ErrorV",
    "tagV$$std_2fresult$$Err$i64$T$$std_2ferror$$Error",
    "v$$std_2fresult$$Err$i64$T$$std_2ferror$$Error",
    "v$$std_2fresult$$Err$i64$T$$std_2ferror$$ErrorE",
    "tagV$$std_2fresult$$Ok$String$T$$std_2ferror$$Error",
    "v$$std_2fresult$$Ok$String$T$$std_2ferror$$Error",
    "v$$std_2fresult$$Ok$String$T$$std_2ferror$$ErrorV",
    "tagV$$std_2fresult$$Err$String$T$$std_2ferror$$Error",
    "v$$std_2fresult$$Err$String$T$$std_2ferror$$Error",
    "v$$std_2fresult$$Err$String$T$$std_2ferror$$ErrorE",
    "tagV$$std_2fresult$$Ok$StringView$T$$std_2ferror$$Error",
    "v$$std_2fresult$$Ok$StringView$T$$std_2ferror$$Error",
    "v$$std_2fresult$$Ok$StringView$T$$std_2ferror$$ErrorV",
    "tagV$$std_2fresult$$Err$StringView$T$$std_2ferror$$Error",
    "v$$std_2fresult$$Err$StringView$T$$std_2ferror$$Error",
    "v$$std_2fresult$$Err$StringView$T$$std_2ferror$$ErrorE",
    "talmaStrCopy",
    "talmaStrByte",
    "talmaStrPoisonTail",
    "talmaDropString",
    "talmaStrView",
    "talmaViewSlice",
    "talmaViewByte",
    "talmaDropStringView",
    "talmaBytesValid",
    "talmaStrValid",
    "talmaViewValid",
    "talmaStrCopyValid",
    "talmaUtf8DecodeAt",
    "talmaViewDecodeAt",
    "talmaUtf8ScalarLen",
    "talmaUtf8Encode",
    "talmaDropT$$std_2ferror$$Error",
    "talmaDropT$$std_2fbuffer$$Buffer",
    "talmaDropT$$std_2fresult$$Result$i64$T$$std_2ferror$$Error",
    "talmaDropT$$std_2fresult$$Result$String$T$$std_2ferror$$Error",
    "talmaDropT$$std_2fresult$$Result$StringView$T$$std_2ferror$$Error",
)
RAW_TRANSITION_ADDED_HASHES = {
    "literal_search": "d510f698b2da82db69e7e6ab65801c248e299715fe9f96c948098433b31745dd",
    "expr_interp": "d510f698b2da82db69e7e6ab65801c248e299715fe9f96c948098433b31745dd",
    "json_filter": "d510f698b2da82db69e7e6ab65801c248e299715fe9f96c948098433b31745dd",
    "sort_map": "d510f698b2da82db69e7e6ab65801c248e299715fe9f96c948098433b31745dd",
    "dir_walk": "b44ed62e458d5141982ef3bac6efdeb2c7fa6d227d3e411e57ac8a42a58ee35e",
}
RAW_TRANSITION_TYPE_TAG_TRANSITION = {
    "v$$std_2fstat$$MkStat": (b"iconst.i64 102", b"iconst.i64 100"),
}

def _split_transition_groups(added: tuple[str, ...]) -> tuple[tuple[str, ...], ...]:
    sizes = RAW_TRANSITION_GROUP_SIZES
    if len(added) != sum(sizes):
        raise ParentError("raw transition added-function tuple length mismatch")
    groups = []
    offset = 0
    for size in sizes:
        groups.append(added[offset:offset + size])
        offset += size
    return tuple(groups)


def raw_transition_expected_preamble(parent_preamble: bytes, label: str) -> bytes:
    lines = parent_preamble.splitlines(keepends=True)
    extern_indices = [i for i, line in enumerate(lines) if line.startswith(b";@externfunc ")]
    if not extern_indices:
        raise ParentError(f"{label}: parent preamble has no extern declarations for bounded transition")
    first, last = extern_indices[0], extern_indices[-1]
    prefix = lines[:first]
    externs = lines[first:last + 1]
    suffix = lines[last + 1:]
    kept = [
        line for line in externs
        if not any(line.startswith(b";@externfunc " + name + b" ")
                   for name in RAW_TRANSITION_NEW_EXTERN_NAMES)
    ]
    return b"".join(prefix + list(RAW_TRANSITION_NEW_EXTERNS) + kept + suffix)


def raw_transition_expected_names(parent_names: list[str], label: str) -> list[str]:
    groups = _split_transition_groups(RAW_TRANSITION_ADDED_FUNCTIONS)
    anchors = {
        "D$$std_2fargs$$argInto": groups[1],
        "main": groups[2],
        "talmaDropClosure": groups[3],
    }
    for anchor in anchors:
        if anchor not in parent_names:
            raise ParentError(f"{label}: parent CLIF lacks bounded-transition anchor {anchor}")
    expected = list(groups[0])
    for name in parent_names:
        expected.append(name)
        if name in anchors:
            expected.extend(anchors[name])
    expected.extend(groups[4])
    return expected


def raw_transition_added_hash(functions: list[tuple[str, bytes]], parent_names: set[str]) -> str:
    digest_ctx = hashlib.sha256()
    for name, block in functions:
        if name in parent_names:
            continue
        digest_ctx.update(name.encode("utf-8") + b"\0" + block.rstrip(b"\n") + b"\0")
    return digest_ctx.hexdigest()


def normalize_child_raw_workload(parent_bytes: bytes, child_bytes: bytes, name: str) -> bytes:
    """Validate the bounded raw-workload module-definition transition and
    return child CLIF with the added definitions removed and the preamble
    restored to the parent form, so existing appNum/confined checks apply."""
    label = f"raw transition {name}"
    parent_preamble, parent_functions = split_clif_functions(parent_bytes, f"{label} parent")
    child_preamble, child_functions = split_clif_functions(child_bytes, f"{label} child")
    parent_names = [func_name for func_name, _ in parent_functions]
    child_names = [func_name for func_name, _ in child_functions]
    if parent_names == child_names and parent_preamble == child_preamble:
        return child_bytes
    if parent_names == child_names:
        raise ParentError(f"{label}: preamble differs without added definitions")
    expected_names = raw_transition_expected_names(parent_names, label)
    if child_names != expected_names:
        missing = [n for n in expected_names if n not in child_names]
        extra = [n for n in child_names if n not in expected_names]
        if missing or extra:
            raise ParentError(
                f"{label}: added/removed function set mismatch "
                f"(missing={missing[:4]}, extra={extra[:4]})"
            )
        raise ParentError(f"{label}: function order mismatch")
    expected_preamble = raw_transition_expected_preamble(parent_preamble, label)
    if child_preamble != expected_preamble:
        raise ParentError(f"{label}: preamble differs from bounded extern transition")
    parent_set = set(parent_names)
    actual_hash = raw_transition_added_hash(child_functions, parent_set)
    expected_hash = RAW_TRANSITION_ADDED_HASHES[name]
    if actual_hash != expected_hash:
        raise ParentError(f"{label}: added definition body hash mismatch")
    parent_map = dict(parent_functions)
    child_map = dict(child_functions)
    blocks = []
    for func_name in parent_names:
        parent_block = parent_map[func_name]
        child_block = child_map[func_name]
        tag_transition = RAW_TRANSITION_TYPE_TAG_TRANSITION.get(func_name)
        if tag_transition is not None and parent_block != child_block:
            shifted = child_block.replace(tag_transition[0], tag_transition[1], 1)
            if shifted == parent_block:
                child_block = parent_block
        suffix = parent_block[len(parent_block.rstrip(b"\n")):]
        blocks.append(child_block.rstrip(b"\n") + suffix)
    return parent_preamble + b"".join(blocks)


def compile_workload_pair(
    name: str,
    parent: Path,
    child: Path,
    parent_compiler: Path,
    child_compiler: Path,
    *,
    parent_asm: Path,
    child_asm: Path,
) -> tuple[dict[str, Path], dict[str, Path]]:
    parent_root = tier_root(parent)
    child_root = tier_root(child)
    parent_source = parent_root / "benchmarks" / "workloads" / name / f"{name}.talma"
    child_source = child_root / "benchmarks" / "workloads" / name / f"{name}.talma"
    parent_stdlib = parent_root / "stdlib" / "lib"
    child_stdlib = child_root / "stdlib" / "lib"
    parent_collections = parent_root / "collections" / "lib"
    child_collections = child_root / "collections" / "lib"
    for label, path in (
        ("parent workload source", parent_source),
        ("child workload source", child_source),
    ):
        if not path.is_file():
            raise ParentError(f"missing {label}: {path}")
    for label, path in (
        ("parent stdlib root", parent_stdlib),
        ("child stdlib root", child_stdlib),
        ("parent collections root", parent_collections),
        ("child collections root", child_collections),
    ):
        if not path.is_dir():
            raise ParentError(f"missing {label}: {path}")
    parent_clif, parent_bin = compile_source(
        parent_source,
        f"parity-{name}-parent",
        compiler=parent_compiler,
        include_roots=[parent_stdlib, parent_collections],
        asm=parent_asm,
    )
    child_clif, child_bin = compile_source(
        child_source,
        f"parity-{name}-child",
        compiler=child_compiler,
        include_roots=[child_stdlib, child_collections],
        asm=child_asm,
    )
    assert parent_bin is not None and child_bin is not None
    binaries = {"talma-parent": parent_bin, "talma": child_bin}
    binaries.update(build_parity_peers(name, child_root, f"parity-{name}"))
    return binaries, {"parent": parent_clif, "child": child_clif}


def check_output_parity(
    parent: Path,
    parent_compiler: Path,
    child_compiler: Path,
    *,
    child: Path | None = None,
    parent_asm: Path = ASM,
    child_asm: Path = ASM,
) -> int:
    child = child or ROOT / "current"
    probe = FIXTURES / "k14_select_probe.talma"
    _, parent_bin, _, child_bin = compile_pair(probe, "parity-select", parent_compiler, child_compiler, parent / "lib", parent_asm=parent_asm, child_asm=child_asm)
    parent_run = run_binary(parent_bin)
    child_run = run_binary(child_bin)
    require_same_output(parent_run, child_run, "fixed probe")
    print(f"parent output parity: fixed probe sha256={digest(parent_run.stdout)}")
    positive()

    literal_reference_run = None
    literal_transition = None
    dir_transition = None
    vector_faults = 0
    dir_walk_faults = 0
    json_filter_faults = 0
    transition_faults = 0
    for name, sizes in WORKLOAD_SIZES.items():
        binaries, clifs = compile_workload_pair(
            name, parent, child, parent_compiler, child_compiler,
            parent_asm=parent_asm, child_asm=child_asm,
        )
        parent_markers = clif_markers(clifs["parent"])
        child_markers = clif_markers(clifs["child"])
        if name == "json_filter":
            parent_bytes = clifs["parent"].read_bytes()
            child_bytes_raw = clifs["child"].read_bytes()
            child_bytes = normalize_child_raw_workload(parent_bytes, child_bytes_raw, name)
            print(
                f"parent {name} raw workload: bounded added-definition transition accepted "
                f"(added={len(RAW_TRANSITION_ADDED_FUNCTIONS)})"
            )
            positive()
            state = require_json_filter_clif(parent_bytes, child_bytes)
            print(
                "parent static-bytes workload json_filter: CLIF "
                f"{state} markers={JSON_FILTER_MARKERS[0]}/{JSON_FILTER_MARKERS[1]}"
            )
            positive()
            try:
                require_json_filter_clif(child_bytes, child_bytes)
            except ParentError as exc:
                raise ParentError(f"json_filter equal 7/7 CLIF was rejected: {exc}")
            print("parent static-bytes workload json_filter: equal 7/7 markers accepted")
            positive()
            legacy_parent = (
                parent_bytes
                .replace(b"; tw3-static-app", b"; tw3-static-apX")
                .replace(b"; tw3-static-expect", b"; tw3-static-expecX")
            )
            if require_json_filter_clif(legacy_parent, child_bytes) != "static-bytes":
                raise ParentError("json_filter legacy 0/0-to-7/7 CLIF was not classified")
            print("parent static-bytes workload json_filter: legacy 0/0 parent to 7/7 child accepted")
            positive()
            if state == "parser-transition":
                print(
                    "parent static-bytes workload json_filter: transition confined to "
                    "jExpect, jRec, jArrayGo, main"
                )
                require_json_filter_inline_num_acc(parent_bytes, child_bytes, "json_filter-positive")
                print(
                    "parent inline numeric accumulator workload json_filter: "
                    "inline range-check loops accepted"
                )
                positive()
            elif state == "appnum-transition":
                print(
                    "parent static-bytes workload json_filter: transition confined to "
                    "appNum and parser functions"
                )
                positive()
                require_appnum_pair_new(parent_bytes, child_bytes, "json_filter-structural")
                print(
                    "parent static-bytes workload json_filter: fused parent to "
                    "bounded one-pass appNum accepted"
                )
                positive()
            child_bad_app = child_bytes.replace(b"; tw3-static-app", b"; tw3-static-apX", 1)
            parent_bad_app = parent_bytes.replace(b"; tw3-static-app", b"; tw3-static-apX", 1)
            child_bad_expect = child_bytes.replace(b"; tw3-static-expect", b"; tw3-static-expecX", 1)
            parent_bad_expect = parent_bytes.replace(b"; tw3-static-expect", b"; tw3-static-expecX", 1)
            for label, parent_arg, child_arg in (
                ("child app marker count", parent_bytes, child_bad_app),
                ("parent app marker count", parent_bad_app, child_bytes),
                ("child expect marker count", parent_bytes, child_bad_expect),
                ("parent expect marker count", parent_bad_expect, child_bytes),
                ("legacy 0/0 parent with wrong child expect", legacy_parent, child_bad_expect),
                ("equal pair with wrong child markers", child_bad_app, child_bad_app),
            ):
                try:
                    require_json_filter_clif(parent_arg, child_arg)
                except ParentError as exc:
                    print(f"parent static-bytes json_filter CLIF fault: {label} rejected: {exc}")
                    json_filter_faults += 1
                else:
                    raise ParentError(f"json_filter CLIF fault was accepted: {label}")
            disallowed_child = mutate_function_outside(
                child_bytes, JSON_FILTER_PARSER_FUNCTIONS | {"appNum"}, "json_filter-neighbor"
            )
            try:
                require_json_filter_clif(parent_bytes, disallowed_child)
            except ParentError as exc:
                print(f"parent json_filter parser-confined fault: disallowed function rejected: {exc}")
                json_filter_faults += 1
            else:
                raise ParentError("json_filter parser-confined fault: disallowed function was accepted")
            preamble_bad = child_bytes.replace(b";@data ", b";@dataX ", 1)
            if preamble_bad == child_bytes:
                raise ParentError("json_filter preamble fault mutation matched nothing")
            try:
                require_json_filter_clif(parent_bytes, preamble_bad)
            except ParentError as exc:
                print(f"parent json_filter parser-confined fault: preamble change rejected: {exc}")
                json_filter_faults += 1
            else:
                raise ParentError("json_filter parser-confined fault: preamble change was accepted")
            no_guard_child = mutate_appnum_block(
                child_bytes, b"iconst.i64 99999999", b"iconst.i64 99999998",
                "json_filter-appnum-no-guard",
            )
            try:
                require_json_filter_clif(parent_bytes, no_guard_child)
            except ParentError as exc:
                print(f"parent json_filter appNum transition fault: missing bound guard rejected: {exc}")
                json_filter_faults += 1
            else:
                raise ParentError("json_filter appNum transition fault: missing bound guard was accepted")
            call_child = mutate_appnum_block(
                child_bytes, b"    store.i8 ",
                b"    v99998 = call fn0(v0, v1, v2)\n    store.i8 ",
                "json_filter-appnum-call",
            )
            try:
                require_json_filter_clif(parent_bytes, call_child)
            except ParentError as exc:
                print(f"parent json_filter appNum transition fault: helper call rejected: {exc}")
                json_filter_faults += 1
            else:
                raise ParentError("json_filter appNum transition fault: helper call was accepted")
            no_inline_range = mutate_json_filter_rec_block(
                child_bytes, b" = icmp ule ", b" = icmp sle ",
                "json_filter-inline-no-range",
            )
            try:
                require_json_filter_clif(parent_bytes, no_inline_range)
            except ParentError as exc:
                print(f"parent json_filter inline accumulator fault: missing range check rejected: {exc}")
                json_filter_faults += 1
            else:
                raise ParentError("json_filter inline accumulator fault: missing range check was accepted")
            recall_child = mutate_json_filter_rec_block(
                child_bytes, b"    v3 = symbol_value.i64 gv0\n",
                b"    v3 = symbol_value.i64 gv0\n    v90000 = call fn1(v0, v1, v0, v1)\n",
                "json_filter-inline-recall",
            )
            try:
                require_json_filter_clif(parent_bytes, recall_child)
            except ParentError as exc:
                print(f"parent json_filter inline accumulator fault: remaining helper call rejected: {exc}")
                json_filter_faults += 1
            else:
                raise ParentError("json_filter inline accumulator fault: remaining helper call was accepted")
        else:
            if parent_markers != (0, 0) or child_markers != (0, 0):
                raise ParentError(
                    f"{name} unexpected specialization markers: "
                    f"parent={parent_markers} child={child_markers}"
                )
            parent_bytes = clifs["parent"].read_bytes()
            child_bytes_raw = clifs["child"].read_bytes()
            child_bytes = normalize_child_raw_workload(parent_bytes, child_bytes_raw, name)
            if name == "literal_search":
                literal_transition = (parent_bytes, child_bytes_raw)
            if name == "dir_walk":
                dir_transition = (parent_bytes, child_bytes_raw)
            print(
                f"parent {name} raw workload: bounded added-definition transition accepted "
                f"(added={len(RAW_TRANSITION_ADDED_FUNCTIONS)})"
            )
            positive()
            if name == "literal_search":
                require_literal_search_vector_clif(parent_bytes, child_bytes)
                print(
                    "parent vector-fill workload literal_search: child CLIF differs "
                    "only in appNum with vector fill ops parent=(2, 3, 1, 4) child=(2, 3, 1, 4)"
                )
                require_literal_search_vector_clif(child_bytes, child_bytes)
                print(
                    "parent vector-fill workload literal_search: equal parent/child "
                    "vector CLIF accepted for next-tier compatibility"
                )
                positive()
                parent_vector_ops = tuple(
                    parent_bytes.decode("utf-8").count(op) for op in VECTOR_CLIF_OPS
                )
                missing_vector_parent = (
                    parent_bytes
                    if parent_vector_ops == (0, 0, 0, 0)
                    else child_bytes
                    .replace(b"store.i8x16", b"store.i8")
                    .replace(b"vconst.i8x16", b"vconst.i8")
                    .replace(b"splat.i8x16", b"splat.i8")
                    .replace(b"iadd.i8x16", b"iadd.i8")
                )
                for label, parent_arg, child_arg in (
                    ("missing vector ops", missing_vector_parent, missing_vector_parent),
                    (
                        "wrong vector count",
                        parent_bytes,
                        child_bytes.replace(b"store.i8x16", b"store.i8", 1),
                    ),
                    ("unexpected parent vector ops", child_bytes + b"\n", child_bytes),
                ):
                    try:
                        require_literal_search_vector_clif(parent_arg, child_arg)
                    except ParentError as exc:
                        print(f"parent vector-fill CLIF fault: {label} rejected: {exc}")
                        vector_faults += 1
                    else:
                        raise ParentError(
                            f"literal_search vector CLIF fault was accepted: {label}"
                        )
            elif name == "dir_walk":
                require_dir_walk_raw_clif(parent_bytes, child_bytes)
                print(
                    "parent dir-walk workload dir_walk: child CLIF differs with "
                    "std/dirraw raw iteration markers"
                )
                require_dir_walk_raw_clif(child_bytes, child_bytes)
                print(
                    "parent dir-walk workload dir_walk: equal parent/child raw "
                    "CLIF accepted for next-tier compatibility"
                )
                positive()
                missing_raw_child = child_bytes.replace(
                    b"D$$std_2fdirraw$$dirCloseRaw",
                    b"D$$std_2fdirraw$$dirCloseMiss",
                )
                for label, parent_arg, child_arg in (
                    ("missing raw marker", parent_bytes, missing_raw_child),
                    ("parent carrying raw marker", child_bytes + b"\n", child_bytes),
                    ("equal pair lacking raw markers", missing_raw_child, missing_raw_child),
                ):
                    try:
                        require_dir_walk_raw_clif(parent_arg, child_arg)
                    except ParentError as exc:
                        print(f"parent dir-walk CLIF fault: {label} rejected: {exc}")
                        dir_walk_faults += 1
                    else:
                        raise ParentError(
                            f"dir_walk raw CLIF fault was accepted: {label}"
                        )
            else:
                require_appnum_transition(parent_bytes, child_bytes, name)
                if parent_bytes == child_bytes:
                    print(f"parent {name} workload: CLIF byte-identical to parent")
                else:
                    print(f"parent {name} workload: child CLIF differs only in fused appNum")
        positive()
        if name == "json_filter":
            require_json_filter_clif(parent_bytes, child_bytes)
            non_app_child = mutate_function_outside(
                child_bytes, JSON_FILTER_PARSER_FUNCTIONS | {"appNum"}, "json_filter-transition"
            )
        else:
            require_appnum_transition(parent_bytes, child_bytes, name)
            non_app_child = mutate_non_appnum_function(child_bytes, name)
        try:
            if name == "literal_search":
                require_literal_search_vector_clif(parent_bytes, non_app_child)
            elif name == "dir_walk":
                require_dir_walk_raw_clif(parent_bytes, non_app_child)
            elif name == "json_filter":
                require_json_filter_clif(parent_bytes, non_app_child)
            else:
                require_appnum_transition(parent_bytes, non_app_child, name)
        except ParentError as exc:
            print(f"parent {name} CLIF transition fault: disallowed difference rejected: {exc}")
            transition_faults += 1
        else:
            raise ParentError(f"{name} CLIF transition fault: disallowed difference was accepted")
        unfused_child = replace_appnum_with_parent(parent_bytes, child_bytes, name)
        if unfused_child == parent_bytes:
            unfused_child = mutate_appnum_function(unfused_child, f"{name} unfused")
        try:
            require_appnum_transition(parent_bytes, unfused_child, f"{name} unfused")
        except ParentError as exc:
            print(f"parent {name} CLIF transition fault: unfused child rejected: {exc}")
            transition_faults += 1
        else:
            raise ParentError(f"{name} CLIF transition fault: unfused child was accepted")
        tree_paths = {}
        if name == "dir_walk":
            for size in sizes:
                tree = SCRATCH / f"parity-tree-{size}"
                write_tree(tree, size)
                tree_paths[size] = tree
        for size in sizes:
            args = workload_args(name, size, tree_paths)
            runs = {
                implementation: run_binary(binary, args)
                for implementation, binary in binaries.items()
            }
            for implementation, run in runs.items():
                require_ok(run, f"run {implementation} {name} size {size}")
            reference = runs["talma-parent"].stdout
            for implementation, run in runs.items():
                if run.stdout != reference:
                    raise ParentError(
                        f"parent/child/peer output parity failed for {name} size {size}: {implementation}"
                    )
            print(f"parent output parity: {name} size={size} sha256={digest(reference)}")
            positive()
            if name == "literal_search" and size == sizes[0]:
                literal_reference_run = runs["talma"]

    # Bounded raw-workload transition fire-on-fault arms.
    if literal_transition is None:
        raise ParentError("literal_search raw transition pair was not retained")
    raw_parent, raw_child = literal_transition
    raw_pre, raw_funcs = split_clif_functions(raw_child, "raw-transition fault base")
    raw_parent_names = {name for name, _ in split_clif_functions(raw_parent, "raw-transition parent")[1]}

    def reject_raw_transition(label: str, candidate: bytes, *, normalized_check=None) -> None:
        nonlocal transition_faults
        if normalized_check is None:
            try:
                normalize_child_raw_workload(raw_parent, candidate, "literal_search")
            except ParentError as exc:
                print(f"parent raw transition fault: {label} rejected: {exc}")
                transition_faults += 1
            else:
                raise ParentError(f"raw transition fault was accepted: {label}")
        else:
            try:
                normalized = normalize_child_raw_workload(raw_parent, candidate, "literal_search")
                normalized_check(normalized)
            except ParentError as exc:
                print(f"parent raw transition fault: {label} rejected: {exc}")
                transition_faults += 1
            else:
                raise ParentError(f"raw transition fault was accepted: {label}")

    added_name = RAW_TRANSITION_ADDED_FUNCTIONS[0]
    renamed = raw_child.replace(
        f"function %{added_name}".encode("utf-8"),
        f"function %{added_name}X".encode("utf-8"),
        1,
    )
    if renamed == raw_child:
        raise ParentError("raw transition perturbed added-set mutation matched nothing")
    reject_raw_transition("perturbed added-function set", renamed)

    unrelated_block = (
        b"function %D$$unrelated$$extra() -> i64 tail {\n"
        b"block0:\n"
        b"    v0 = iconst.i64 0\n"
        b"    return v0\n"
        b"}\n"
    )
    reject_raw_transition("unrelated added function", raw_child + unrelated_block)

    added_index = next(i for i, (name, _) in enumerate(raw_funcs) if name == added_name)
    without_added = raw_pre + b"".join(
        block for i, (_, block) in enumerate(raw_funcs) if i != added_index
    )
    reject_raw_transition("missing added function", without_added)

    if added_index + 1 >= len(raw_funcs):
        raise ParentError("raw transition reorder arm lacks a second added function")
    swapped_blocks = [block for _, block in raw_funcs]
    swapped_blocks[added_index], swapped_blocks[added_index + 1] = (
        swapped_blocks[added_index + 1], swapped_blocks[added_index]
    )
    reject_raw_transition("reordered added functions", raw_pre + b"".join(swapped_blocks))

    changed_added_blocks = [block for _, block in raw_funcs]
    added_block = changed_added_blocks[added_index]
    newline = added_block.find(b"\n")
    if newline < 0:
        raise ParentError("raw transition changed-added mutation has no body line")
    changed_added_blocks[added_index] = (
        added_block[:newline + 1] + b"    ; changed-added-body\n" + added_block[newline + 1:]
    )
    reject_raw_transition("changed added function body", raw_pre + b"".join(changed_added_blocks))

    preamble_changed = raw_pre.replace(
        b";@externfunc malloc (i64) -> i64\n",
        b";@externfunc malloc (i64) -> i64\n;@externfunc extra_unrelated () -> i64\n",
        1,
    )
    if preamble_changed == raw_pre:
        raise ParentError("raw transition preamble mutation matched nothing")
    reject_raw_transition("preamble unrelated extern", preamble_changed + b"".join(
        block for _, block in raw_funcs
    ))

    old_blocks = [block for _, block in raw_funcs]
    old_index = next(
        i for i, (name, _) in enumerate(raw_funcs)
        if name == "D$$std_2fargs$$argsScanLen"
    )
    old_block = old_blocks[old_index]
    old_newline = old_block.find(b"\n")
    if old_newline < 0:
        raise ParentError("raw transition changed-old mutation has no body line")
    old_blocks[old_index] = (
        old_block[:old_newline + 1] + b"    ; changed-old-body\n" + old_block[old_newline + 1:]
    )
    reject_raw_transition(
        "changed pre-existing function",
        raw_pre + b"".join(old_blocks),
        normalized_check=lambda normalized: require_literal_search_vector_clif(
            raw_parent, normalized
        ),
    )
    if dir_transition is None:
        raise ParentError("dir_walk raw transition pair was not retained")
    dir_parent, dir_child = dir_transition
    dir_pre, dir_funcs = split_clif_functions(dir_child, "raw-transition dir fault base")
    dir_mutated = []
    tag_changed = False
    for name, block in dir_funcs:
        if name == "v$$std_2fstat$$MkStat" and not tag_changed:
            if b"iconst.i64 102" not in block:
                raise ParentError("raw transition type-tag mutation matched nothing")
            block = block.replace(b"iconst.i64 102", b"iconst.i64 103", 1)
            tag_changed = True
        dir_mutated.append(block)
    if not tag_changed:
        raise ParentError("raw transition type-tag arm lacks MkStat function")
    try:
        dir_norm = normalize_child_raw_workload(
            dir_parent, dir_pre + b"".join(dir_mutated), "dir_walk"
        )
        require_dir_walk_raw_clif(dir_parent, dir_norm)
    except ParentError as exc:
        print(f"parent raw transition fault: changed type-tag transition rejected: {exc}")
        transition_faults += 1
    else:
        raise ParentError("raw transition fault was accepted: changed type-tag transition")

    # The mutation must compile, link, and execute with a different stdout. A
    # compile failure is not counted as proof of an output-mutation fault arm.
    workload = tier_root(child) / "benchmarks" / "workloads" / "literal_search" / "literal_search.talma"
    fault_source = SCRATCH / "literal_search.fault.talma"
    data = workload.read_bytes()
    changed = data.replace(b"(storeI8 110 (iadd buf p))", b"(storeI8 111 (iadd buf p))", 1)
    if changed == data:
        raise ParentError("parity fault mutation matched nothing")
    fault_source.write_bytes(b"(trusted)\n" + changed)
    _, fault_bin = compile_source(
        fault_source,
        "parity-workload-fault",
        compiler=child_compiler,
        include_roots=[
            tier_root(child) / "stdlib" / "lib",
            tier_root(child) / "collections" / "lib",
        ],
        asm=child_asm,
    )
    assert fault_bin is not None
    size = WORKLOAD_SIZES["literal_search"][0]
    fault_run = run_binary(fault_bin, [str(size)])
    require_ok(fault_run, "run mutated workload")
    if literal_reference_run is None:
        raise ParentError("literal_search reference run was not retained")
    try:
        require_same_output(literal_reference_run, fault_run, "literal_search output mutation")
    except ParentError:
        pass
    else:
        raise ParentError("workload output mutation did not change stdout")
    print(f"parent output-mutation fault: literal_search size={size} changed stdout sha256={digest(fault_run.stdout)}")
    return 1 + vector_faults + dir_walk_faults + json_filter_faults + transition_faults


def check_static_bytes_fixtures(
    parent: Path,
    child: Path,
    parent_compiler: Path,
    child_compiler: Path,
    *,
    parent_asm: Path = ASM,
    child_asm: Path = ASM,
) -> int:
    fixture_root = ROOT / "tests" / "fixtures" / "tw3"

    def compile_pair(relative: str, tag: str, *, link: bool = True):
        source = fixture_root / f"{relative}.talma"
        if not source.is_file():
            raise ParentError(f"missing tw3 fixture: {source}")
        parent_clif, parent_bin = compile_source(
            source, f"tw3-{tag}-parent", compiler=parent_compiler,
            lib=parent / "lib", link=link, asm=parent_asm,
        )
        child_clif, child_bin = compile_source(
            source, f"tw3-{tag}-child", compiler=child_compiler,
            lib=child / "lib", link=link, asm=child_asm,
        )
        return parent_clif, parent_bin, child_clif, child_bin

    def markers(clif: Path, expected: tuple[int, int], label: str) -> None:
        actual = clif_markers(clif)
        if actual != expected:
            raise ParentError(f"{label} markers {actual} != {expected}")

    specialized = ("tw3_unique", "tw3_strlit", "tw3_empty")
    for name in specialized:
        parent_clif, parent_bin, child_clif, child_bin = compile_pair(name, name)
        assert parent_bin is not None and child_bin is not None
        if parent_clif.read_bytes() == child_clif.read_bytes():
            markers(parent_clif, (1, 1), f"{name} parent")
            markers(child_clif, (1, 1), f"{name} child")
            detail = "CLIF equal"
        else:
            markers(parent_clif, (0, 0), f"{name} parent")
            markers(child_clif, (1, 1), f"{name} child")
            detail = "CLIF differs"
        parent_run = run_command([str(parent_bin)])
        child_run = run_command([str(child_bin)])
        require_same_output(parent_run, child_run, name)
        print(f"parent static-bytes fixture {name}: markers=1/1, {detail}, output parity sha256={digest(child_run.stdout)}")
        positive()

    parent_clif, parent_bin, child_clif, child_bin = compile_pair("tw3_fixture", "tw3_fixture")
    assert parent_bin is not None and child_bin is not None
    if parent_clif.read_bytes() == child_clif.read_bytes():
        markers(parent_clif, (0, 1), "tw3_fixture parent")
        markers(child_clif, (0, 1), "tw3_fixture child")
        detail = "CLIF equal"
    else:
        markers(parent_clif, (0, 0), "tw3_fixture parent")
        markers(child_clif, (0, 1), "tw3_fixture child")
        detail = "CLIF differs"
    parent_run = run_command([str(parent_bin)])
    child_run = run_command([str(child_bin)])
    require_same_output(parent_run, child_run, "tw3_fixture")
    print(f"parent static-bytes fixture tw3_fixture: markers=0/1, {detail}, output parity sha256={digest(child_run.stdout)}")
    positive()

    pure_fallback = (
        "tw3_writable", "tw3_alias_back", "tw3_shape_call", "tw3_shape_tuple",
        "tw3_shape_branch", "tw3_shape_lambda_dead", "tw3_shape_repeat", "tw3_shape_temp",
    )
    prelude_transition_faults = 0
    shape_temp_parent: bytes | None = None
    shape_temp_child: bytes | None = None
    for name in pure_fallback:
        parent_clif, parent_bin, child_clif, child_bin = compile_pair(name, name)
        assert parent_bin is not None and child_bin is not None
        markers(parent_clif, (0, 0), f"{name} parent")
        markers(child_clif, (0, 0), f"{name} child")
        if name == "tw3_shape_temp":
            shape_temp_parent = parent_clif.read_bytes()
            shape_temp_child = child_clif.read_bytes()
            require_tw3_shape_temp_clif_transition(
                shape_temp_parent, shape_temp_child, f"parent static-bytes {name}"
            )
            detail = "prelude talmaStrCopy guard chain lowered"
        else:
            if parent_clif.read_bytes() != child_clif.read_bytes():
                raise ParentError(f"{name}: child CLIF differs from parent")
            detail = "CLIF equal"
        parent_run = run_command([str(parent_bin)])
        child_run = run_command([str(child_bin)])
        require_same_output(parent_run, child_run, name)
        print(f"parent static-bytes fixture {name}: markers=0/0, {detail}, output parity sha256={digest(child_run.stdout)}")
        positive()
    if shape_temp_parent is None or shape_temp_child is None:
        raise ParentError("tw3_shape_temp was not measured")
    positive()
    print("parent static-bytes prelude trap-chain positive: talmaStrCopy ordered primitive guard chain accepted")

    def require_transition_fault(name: str, mutated: bytes) -> None:
        try:
            require_tw3_shape_temp_clif_transition(
                shape_temp_parent, mutated, f"parent static-bytes prelude fault {name}"
            )
        except ParentError as exc:
            print(f"parent static-bytes prelude trap-chain fault: {name} rejected: {exc}")
            return
        raise ParentError(f"parent static-bytes prelude trap-chain fault {name} was accepted")

    other_fn_anchor = b"function %main(i32, i64) -> i32 system_v {"
    if shape_temp_child.count(other_fn_anchor) != 1:
        raise ParentError("tw3_shape_temp: main function anchor missing")
    require_transition_fault(
        "other function difference",
        shape_temp_child.replace(
            other_fn_anchor, b"function %main(i32, i64) -> i32 tail {", 1
        ),
    )
    prelude_transition_faults += 1
    temp_start = shape_temp_child.find(b"function %talmaStrCopy(")
    if temp_start < 0:
        raise ParentError("tw3_shape_temp: talmaStrCopy function anchor missing")
    temp_end = shape_temp_child.find(b"\nfunction ", temp_start + 1)
    if temp_end < 0:
        temp_end = len(shape_temp_child)
    temp_block = shape_temp_child[temp_start:temp_end]
    trap_anchor = b"iconst.i64 136"
    if temp_block.count(trap_anchor) != 1:
        raise ParentError("tw3_shape_temp: talmaStrCopy exit-136 literal anchor missing")
    changed_trap_block = temp_block.replace(trap_anchor, b"iconst.i64 137", 1)
    require_transition_fault(
        "changed trap code",
        shape_temp_child[:temp_start] + changed_trap_block + shape_temp_child[temp_end:],
    )
    prelude_transition_faults += 1
    cmp_match = re.search(rb"(?m)^[ \t]*v\d+ = icmp sgt [^\n]*\n", temp_block)
    if cmp_match is None:
        raise ParentError("tw3_shape_temp: talmaStrCopy signed comparison anchor missing")
    removed_cmp_block = temp_block[:cmp_match.start()] + temp_block[cmp_match.end():]
    require_transition_fault(
        "removed comparison term",
        shape_temp_child[:temp_start] + removed_cmp_block + shape_temp_child[temp_end:],
    )
    prelude_transition_faults += 1
    bor_match = re.search(rb"(?m)^[ \t]*v\d+ = icmp sgt [^\n]*\n", temp_block)
    if bor_match is None:
        raise ParentError("tw3_shape_temp: talmaStrCopy bor mutation anchor missing")
    bor_mutated = (
        temp_block[:bor_match.start()]
        + re.sub(rb" = icmp sgt ", b" = bor ", temp_block[bor_match.start():bor_match.end()], count=1)
        + temp_block[bor_match.end():]
    )
    require_transition_fault(
        "retained bor combined guard",
        shape_temp_child[:temp_start] + bor_mutated + shape_temp_child[temp_end:],
    )
    prelude_transition_faults += 1

    parent_clif, _, child_clif, _ = compile_pair("tw3_external", "tw3_external", link=False)
    markers(parent_clif, (0, 0), "tw3_external parent")
    markers(child_clif, (0, 0), "tw3_external child")
    if parent_clif.read_bytes() != child_clif.read_bytes():
        raise ParentError("tw3_external: child CLIF differs from parent")
    for side, clif, asm in (("parent", parent_clif, parent_asm), ("child", child_clif, child_asm)):
        obj = SCRATCH / f"tw3-external-{side}.o"
        binary = SCRATCH / f"tw3-external-{side}"
        require_ok(run_command([str(asm), str(clif), str(obj)]), f"assemble tw3_external {side}")
        link = run_command(["cc", "-o", str(binary), str(obj)])
        if link.returncode == 0 or b"extLit" not in link.stderr:
            raise ParentError(f"tw3_external {side} link did not fail unresolved extLit: rc={link.returncode}")
    print("parent static-bytes fixture tw3_external: markers=0/0, CLIF equal, unresolved extLit link failure")
    positive()

    parent_clif, _, child_clif, _ = compile_pair("tw3_shape_lambda", "tw3_shape_lambda", link=False)
    markers(parent_clif, (0, 0), "tw3_shape_lambda parent")
    markers(child_clif, (0, 0), "tw3_shape_lambda child")
    if parent_clif.read_bytes() != child_clif.read_bytes():
        raise ParentError("tw3_shape_lambda: child CLIF differs from parent")
    print("parent static-bytes fixture tw3_shape_lambda: compile-only markers=0/0, CLIF equal")
    positive()

    for name, expected in (("tw3_trap_app", (1, 0)), ("tw3_trap_expect", (0, 1))):
        parent_clif, parent_bin, child_clif, child_bin = compile_pair(name, name)
        assert parent_bin is not None and child_bin is not None
        if parent_clif.read_bytes() == child_clif.read_bytes():
            markers(parent_clif, expected, f"{name} parent")
            markers(child_clif, expected, f"{name} child")
            detail = "CLIF equal"
        else:
            markers(parent_clif, (0, 0), f"{name} parent")
            markers(child_clif, expected, f"{name} child")
            detail = "CLIF differs"
        parent_run = run_command([str(parent_bin)])
        child_run = run_command([str(child_bin)])
        if parent_run.returncode not in (-11, 139) or child_run.returncode not in (-11, 139):
            raise ParentError(
                f"{name}: trap return codes parent={parent_run.returncode} child={child_run.returncode} (expected 139/-11)"
            )
        print(f"parent static-bytes fixture {name}: markers={expected[0]}/{expected[1]}, {detail}, rc=139 parent and child")
        positive()
    return prelude_transition_faults


def copy_tier_tree(current: Path, root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    shutil.copytree(current, root / "current")
    assembler = assembler_root(current)
    if not assembler.is_dir():
        raise ParentError(f"assembler source tree is missing: {assembler}")
    shutil.copytree(
        assembler,
        root / "assembler",
        ignore=shutil.ignore_patterns("target"),
    )
    for relative in ("stdlib", "collections", "benchmarks/workloads"):
        source = tier_root(current) / relative
        if not source.is_dir():
            raise ParentError(f"tier tree is missing: {source}")
        shutil.copytree(source, root / relative)
    # Synthetic records use the safe workload sources as baseline on both
    # scratch sides so safe schema arms validate without changing the
    # changed-source set.
    repo_safe = ROOT / "benchmarks" / "workloads"
    for name in WORKLOAD_SIZES:
        source_dir = repo_safe / name / "safe"
        if source_dir.is_dir():
            destination = root / "benchmarks" / "workloads" / name / "safe"
            if destination.exists():
                shutil.rmtree(destination)
            shutil.copytree(source_dir, destination)
    return root / "current"


def check_identity_fault(parent: Path, child: Path) -> int:
    faults = 0
    for kind in ("source", "seed", "assembler"):
        parent_root = SCRATCH / f"identity-{kind}-parent-root"
        child_root = SCRATCH / f"identity-{kind}-child-root"
        parent_copy = copy_tier_tree(parent, parent_root)
        child_copy = copy_tier_tree(child, child_root)
        if kind == "source":
            path = child_copy / "src" / "compiler.talma"
            mutation = b"\n"
        elif kind == "seed":
            path = child_copy / "frozen.clif"
            mutation = b"\n"
        else:
            path = child_root / "assembler" / "src" / "main.rs"
            mutation = b"\n// scratch assembler identity change\n"
        path.write_bytes(path.read_bytes() + mutation)
        if identity(parent_copy, child_copy):
            raise ParentError(f"identity fault arm accepted for mutated {kind}")
        if benchmark_path(parent_copy, child_copy) != "immediate-parent":
            raise ParentError(f"mutated {kind} did not select the immediate-parent benchmark path")
        print(f"parent identity fault: mutated {kind} selects immediate-parent benchmark path")
        faults += 1
    return faults


def git_ok(args: list[str], **kwargs) -> str:
    proc = git(args, **kwargs)
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", "replace").strip()
        raise ParentError(f"scratch git {' '.join(args)} failed: {detail}")
    return proc.stdout.decode("utf-8", "replace").strip()


def check_parent_resolution_faults() -> tuple[int, int]:
    repo = SCRATCH / "parent-ledger-repo"
    if repo.exists():
        shutil.rmtree(repo)
    repo.mkdir(parents=True)
    git_ok(["init", "-q"], cwd=repo)
    git_ok(["checkout", "-q", "-b", "main"], cwd=repo)
    git_ok(["config", "user.name", "Talma gate"], cwd=repo)
    git_ok(["config", "user.email", "talma-gate@example.invalid"], cwd=repo)
    seed = (ROOT / "current" / "frozen.clif").read_bytes()
    (repo / "current").mkdir()
    (repo / "current" / "frozen.clif").write_bytes(seed)
    git_ok(["add", "-A"], cwd=repo)
    git_ok(["commit", "-q", "-m", "base"], cwd=repo)
    base = git_ok(["rev-parse", "HEAD"], cwd=repo)
    git_ok(["tag", "-a", "tier/reset", base, "-m", "tier reset"], cwd=repo)
    git_ok(["commit", "-q", "--allow-empty", "-m", "main"], cwd=repo)
    size = len(seed)
    sha = hashlib.sha256(seed).hexdigest()
    reset = ledger_row_values("reset", base, size, sha)
    next_row = ledger_row_values("next", "reset", size, sha)

    (repo / "TIERS.md").write_text(ledger_text([reset]), encoding="utf-8")
    if parent_from_ledger(repo) != base:
        raise ParentError("scratch parent resolution did not select the base commit")
    positive()

    other = ledger_row_values("other", base, size, sha)
    child_other = ledger_row_values("next", "other", size, sha)
    (repo / "TIERS.md").write_text(ledger_text([other, child_other]), encoding="utf-8")
    try:
        parent_from_ledger(repo)
    except (ParentError, StructuralError) as exc:
        print(f"parent resolution fault: unknown tier tag rejected: {exc}")
    else:
        raise ParentError("unknown tier tag fault was accepted")
    faults = 1

    wrong = ledger_row_values("reset", base, size, "0" * 64)
    (repo / "TIERS.md").write_text(ledger_text([wrong, next_row]), encoding="utf-8")
    try:
        parent_from_ledger(repo)
    except ParentError as exc:
        if "seed sha256" not in str(exc):
            raise
        print(f"parent resolution fault: parent seed mismatch rejected: {exc}")
    else:
        raise ParentError("parent seed mismatch fault was accepted")
    faults += 1

    skipped = ledger_row_values("third", "reset", size, sha)
    try:
        resolve_parent(repo, [reset, next_row, skipped])
    except ParentError as exc:
        if "previous tier" not in str(exc):
            raise
        print(f"parent resolution fault: skipped parent rejected: {exc}")
    else:
        raise ParentError("skipped parent fault was accepted")
    faults += 1
    return 1, faults


def check_parent_fault(ref: str) -> int:
    # An empty tree and fixed commit metadata make this object independent of
    # HEAD on both the PR branch and post-merge main. It has no parents and is
    # therefore a real non-ancestor, not a malformed object or a HEAD alias.
    tree_proc = git(["mktree"], input_data=b"")
    if tree_proc.returncode != 0:
        raise ParentError("could not create the scratch empty tree")
    env = os.environ.copy()
    env.update({
        "GIT_AUTHOR_NAME": "Talma gate",
        "GIT_AUTHOR_EMAIL": "talma-gate@example.invalid",
        "GIT_COMMITTER_NAME": "Talma gate",
        "GIT_COMMITTER_EMAIL": "talma-gate@example.invalid",
        "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
        "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
    })
    commit_proc = git(
        ["commit-tree", tree_proc.stdout.decode().strip()],
        input_data=b"talma gate deterministic non-ancestor fault\n", env=env,
    )
    if commit_proc.returncode != 0:
        raise ParentError("could not create the scratch non-ancestor commit")
    nonancestor = commit_proc.stdout.decode().strip()
    scratch_ref = SCRATCH / "non-ancestor.ref"
    scratch_ref.write_text(nonancestor + "\n", encoding="utf-8")
    try:
        check_parent_commit(nonancestor, ref)
    except NonAncestorError:
        print(f"parent ancestry fault: git merge-base --is-ancestor {nonancestor} {ref}; scratch ref={scratch_ref}")
        return 1
    raise ParentError("parent commit fault arm was accepted")


def markdown_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def markdown_table(body: str, header: list[str], *, required: bool = True) -> list[list[str]]:
    lines = body.splitlines()
    matches = [
        index for index, line in enumerate(lines)
        if line.startswith("|") and markdown_cells(line) == header
    ]
    if not matches:
        if required:
            raise ParentError(f"benchmark table is missing: {' | '.join(header)}")
        return []
    if len(matches) != 1:
        raise ParentError(f"benchmark table is repeated: {' | '.join(header)}")
    rows = []
    for line in lines[matches[0] + 1:]:
        if not line.startswith("|"):
            break
        cells = markdown_cells(line)
        if len(cells) != len(header) or any(cell == "" for cell in cells):
            raise ParentError(f"malformed benchmark table row: {line}")
        if all(set(cell) <= set("-: ") for cell in cells):
            continue
        rows.append(cells)
    return rows


def without_maintenance_section(text: str) -> str:
    """Remove an unrelated maintenance record from a synthetic template."""
    start = "<!-- benchmark-section:maintenance -->"
    end = "<!-- endbenchmark-section:maintenance -->"
    if start not in text and end not in text:
        return text
    if text.count(start) != 1 or text.count(end) != 1:
        raise ParentError("maintenance benchmark section markers must occur once")
    if text.find(start) > text.find(end):
        raise ParentError("maintenance benchmark section markers are reversed")
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    return before + after


def compiler_record_body(text: str) -> str:
    start = "<!-- benchmark-section:compiler -->"
    end = "<!-- endbenchmark-section:compiler -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ParentError("compiler benchmark section markers must occur once")
    return text.split(start, 1)[1].split(end, 1)[0]


MISSING_COMPILER_RECORD_BODY = (
    "\n## Compiler\n\n| item | value |\n|---|---|\n"
    "| benchmark | identity placeholder without compiler record |\n"
)


def maintenance_record_body(text: str) -> str:
    start = "<!-- benchmark-section:maintenance -->"
    end = "<!-- endbenchmark-section:maintenance -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ParentError("maintenance benchmark section markers must occur once")
    if text.find(start) > text.find(end):
        raise ParentError("maintenance benchmark section markers are reversed")
    return text.split(start, 1)[1].split(end, 1)[0]


def record_section(body: str, heading: str) -> str:
    marker = f"## {heading}\n"
    if body.count(marker) != 1:
        raise ParentError(f"benchmark section is missing or repeated: {heading}")
    rest = body.split(marker, 1)[1]
    next_heading = re.search(r"^## ", rest, re.M)
    return rest[:next_heading.start()] if next_heading else rest


def record_number(value: str, label: str) -> float:
    try:
        number = float(value.strip())
    except ValueError as exc:
        raise ParentError(f"{label} is not numeric: {value}") from exc
    if not math.isfinite(number):
        raise ParentError(f"{label} is not finite: {value}")
    return number


def record_size(value: str, label: str) -> int:
    match = re.fullmatch(r"(\d+) bytes?", value.strip())
    if not match:
        raise ParentError(f"{label} has malformed byte size: {value}")
    return int(match.group(1))


def record_sha(value: str, label: str) -> str:
    match = re.fullmatch(r"`?([0-9a-f]{64})`?", value.strip())
    if not match:
        raise ParentError(f"{label} has malformed sha256: {value}")
    return match.group(1)


def recorded_path_candidates(value: str, root: Path, current: Path) -> list[Path]:
    raw = value.strip().strip("`").strip()
    if not raw:
        raise ParentError("benchmark record contains an empty path")
    path = Path(raw)
    if path.is_absolute():
        return [path]
    candidates = [root / path]
    if path.parts and path.parts[0] != "current":
        candidates.append(current / path)
    return candidates


def require_recorded_file(value: str, expected: Path, root: Path, current: Path, label: str) -> None:
    if not expected.is_file():
        raise ParentError(f"{label} is missing from the materialized tree: {expected}")
    expected_resolved = expected.resolve()
    candidates = recorded_path_candidates(value, root, current)
    if expected_resolved not in [candidate.resolve() for candidate in candidates]:
        raise ParentError(f"{label} path {value} does not name {expected}")


def require_recorded_dir(value: str, expected: Path, root: Path, current: Path, label: str) -> None:
    if not expected.is_dir():
        raise ParentError(f"{label} is missing from the materialized tree: {expected}")
    expected_resolved = expected.resolve()
    candidates = recorded_path_candidates(value, root, current)
    if expected_resolved not in [candidate.resolve() for candidate in candidates]:
        raise ParentError(f"{label} path {value} does not name {expected}")


def record_int(value: str, label: str, *, positive: bool = False, signed: bool = False) -> int:
    raw = value.strip()
    pattern = r"[+-]?\d+" if signed else r"\d+"
    if not re.fullmatch(pattern, raw):
        raise ParentError(f"{label} is not an integer: {value}")
    number = int(raw)
    if positive and number <= 0:
        raise ParentError(f"{label} must be positive: {value}")
    return number


def require_recorded_parent_path(value: str, suffix: str, label: str) -> None:
    raw = value.strip().strip("`").strip()
    if not raw:
        raise ParentError(f"{label} path is empty")
    parts = Path(raw).parts
    suffix_parts = Path(suffix).parts
    if len(parts) >= len(suffix_parts) and parts[-len(suffix_parts):] == suffix_parts:
        return
    if any(part in {"tiers", "archive"} or part.startswith("pre-cleanup") for part in parts):
        return
    raise ParentError(f"{label} path {value} has no expected parent shape or historical prefix")


def require_recorded_assembler_path(value: str, label: str) -> None:
    require_recorded_parent_path(value, "assembler/target/release/talma_assembler", label)


def require_maintenance_assembler_path(
    value: str,
    expected: Path,
    root: Path,
    current: Path,
    label: str,
    *,
    parent: bool = False,
) -> None:
    """Bind a recorded assembler to the selected tree or an existing absolute path."""
    require_recorded_assembler_path(value, label)
    raw = value.strip().strip("`").strip()
    path = Path(raw)
    if path.is_absolute():
        if not path.is_file():
            raise ParentError(f"{label} path is stale or missing: {raw}")
        return
    candidates = [root / path, current / path]
    if expected.resolve() in [candidate.resolve() for candidate in candidates]:
        return
    if parent:
        require_recorded_parent_path(
            value, "assembler/target/release/talma_assembler", label
        )
        return
    raise ParentError(f"{label} path {raw} does not name {expected}")


CANONICAL_SCALING_LABELS = (
    "single M=250",
    "single M=500",
    "single M=1000",
    "modules K=10 per=25",
    "modules K=20 per=25",
    "modules K=40 per=25",
)

ENGINE_IR_LABELS = ("controlled-input self-compile", *CANONICAL_SCALING_LABELS)
ENGINE_IR_ALLOWANCE_PERCENT = 0.10
ENGINE_IR_HEADER = [
    "measurement",
    "parent total Ir",
    "child total Ir",
    "delta Ir",
    "relative",
    "parent output sha256",
    "child output sha256",
]


def assembler_source_map(current: Path) -> dict[str, bytes]:
    root = assembler_root(current)
    if not root.is_dir():
        raise ParentError(f"assembler source tree is missing: {root}")
    paths = [root / "Cargo.toml", root / "Cargo.lock", *sorted((root / "src").rglob("*.rs"))]
    return {
        "assembler/" + path.relative_to(root).as_posix(): path.read_bytes()
        for path in paths
    }


def compiler_source_map(current: Path) -> dict[str, bytes]:
    paths = [current / "src" / "compiler.talma", *sorted((current / "lib" / "cmp").glob("*.talma"))]
    sources = {
        "current/" + str(path.relative_to(current)): path.read_bytes()
        for path in paths
    }
    sources.update(assembler_source_map(current))
    return sources


def compiler_source_bytes(current: Path) -> int:
    root_source = current / "src" / "compiler.talma"
    lib = current / "lib"
    if not root_source.is_file():
        raise ParentError(f"compiler root source is missing: {root_source}")
    if not lib.is_dir():
        raise ParentError(f"compiler include root is missing: {lib}")
    total = len(root_source.read_bytes())
    for path in sorted(lib.rglob("*.talma")):
        if path.is_file():
            total += len(path.read_bytes())
    return total


def ledger_changed_files(value: str) -> set[str]:
    if value.strip() == "none":
        return set()
    tokens = re.findall(r"[A-Za-z0-9_./-]+", value)
    names: set[str] = set()
    for token in tokens:
        if token.endswith(".") and token.count(".") > 1:
            token = token[:-1]
        if token.startswith("current/"):
            relative = token.removeprefix("current/")
            if relative.startswith(("src/", "lib/cmp/")):
                token = "current/" + relative
            elif relative.startswith("assembler/"):
                token = relative
            else:
                raise ParentError(f"ledger changed source files has unsupported path: {token}")
        elif token.startswith(("src/", "lib/cmp/")):
            token = "current/" + token
        elif not token.startswith(("stdlib/", "collections/", "benchmarks/workloads/", "assembler/")):
            raise ParentError(f"ledger changed source files has unsupported path: {token}")
        parts = Path(token).parts
        if any(part in {"", ".", ".."} for part in parts):
            raise ParentError(f"ledger changed source files has unsafe path: {token}")
        compiler_path = re.fullmatch(
            r"current/(?:src/[A-Za-z0-9_./-]+\.talma|lib/cmp/[A-Za-z0-9_./-]+\.talma)",
            token,
        )
        assembler_path = re.fullmatch(
            r"assembler/(?:Cargo\.toml|Cargo\.lock|src/[A-Za-z0-9_./-]+\.rs)",
            token,
        )
        stdlib_path = re.fullmatch(r"stdlib/lib/[A-Za-z0-9_./-]+\.talma", token)
        collections_path = re.fullmatch(
            r"collections/lib/[A-Za-z0-9_./-]+\.talma", token
        )
        workload_path = re.fullmatch(
            r"benchmarks/workloads/[A-Za-z0-9_./-]+\.(?:talma|c|rs)", token
        )
        if not any((compiler_path, assembler_path, stdlib_path, collections_path, workload_path)):
            if token.startswith("assembler/"):
                raise ParentError(f"ledger changed source files has unsupported assembler path: {token}")
            raise ParentError(f"ledger changed source files has unsupported path: {token}")
        names.add(token)
    if not names:
        raise ParentError(f"ledger changed source files has no source names: {value}")
    return names


def require_rounded(actual: float, recorded: float, label: str, *, variance: bool = False) -> None:
    if variance:
        matches = math.isclose(actual, recorded, rel_tol=5e-4, abs_tol=1e-12)
    else:
        matches = math.isclose(actual, recorded, rel_tol=1e-12, abs_tol=5.1e-7)
    if not matches:
        raise ParentError(f"{label} is inconsistent with the nine trials: actual={actual} recorded={recorded}")


def parse_trial_rows(body: str) -> dict[tuple[str, str], dict[str, float]]:
    header = [
        "measurement", "side", "trials (s)", "min (s)", "median (s)",
        "max (s)", "population variance (s^2)",
    ]
    rows = markdown_table(body, header)
    if not rows:
        raise ParentError("timed trials table has no measurement rows")
    parsed: dict[tuple[str, str], dict[str, float]] = {}
    for cells in rows:
        measurement, side = cells[0], cells[1]
        key = (measurement, side)
        if key in parsed:
            raise ParentError(f"duplicate timed trial row: {measurement}/{side}")
        if side not in {"control", "child", "parent"}:
            raise ParentError(f"timed trial has invalid side: {measurement}/{side}")
        raw_trials = cells[2].split(",")
        if len(raw_trials) != 9:
            raise ParentError(f"timed trial {measurement}/{side} must have exactly nine numeric trials")
        values = [record_number(value, f"timed trial {measurement}/{side}") for value in raw_trials]
        expected = {
            "minimum": min(values),
            "median": statistics.median(values),
            "maximum": max(values),
            "population variance": statistics.pvariance(values),
        }
        for label, actual, recorded, is_variance in (
            ("minimum", expected["minimum"], record_number(cells[3], "trial minimum"), False),
            ("median", expected["median"], record_number(cells[4], "trial median"), False),
            ("maximum", expected["maximum"], record_number(cells[5], "trial maximum"), False),
            ("population variance", expected["population variance"], record_number(cells[6], "trial variance"), True),
        ):
            require_rounded(actual, recorded, f"{measurement}/{side} {label}", variance=is_variance)
        parsed[key] = {"median": expected["median"]}

    for key in (
        ("empty-process floor", "control"),
        ("self-compile", "child"),
        ("self-compile", "parent"),
        ("controlled-input self-compile", "child"),
        ("controlled-input self-compile", "parent"),
    ):
        if key not in parsed:
            raise ParentError(f"timed trials missing required row: {key[0]}/{key[1]}")
    for measurement in CANONICAL_SCALING_LABELS:
        for side in ("child", "parent"):
            if (measurement, side) not in parsed:
                raise ParentError(f"timed trials missing canonical scaling row: {measurement}/{side}")
    scaling = {
        measurement for measurement, _ in parsed
        if measurement not in {"empty-process floor", "self-compile", "controlled-input self-compile"}
    }
    for measurement in scaling:
        for side in ("child", "parent"):
            if (measurement, side) not in parsed:
                raise ParentError(f"timed trials missing scaling row: {measurement}/{side}")
    return parsed


def validate_summary_metadata(
    body: str,
    root: Path,
    child: Path,
    child_seed_size: int,
    child_seed_sha: str,
    child_source_sha: str,
) -> None:
    if "## Summary\n" not in body:
        return
    rows = markdown_table(record_section(body, "Summary"), ["metric", "value"], required=False)
    for cells in rows:
        label, value = cells
        if label == "seed":
            match = re.search(r"`([^`]+)`\s+\((\d+) bytes,\s+sha256\s+`([0-9a-f]{64})`\)", value)
            if not match:
                raise ParentError(f"summary seed row is malformed: {value}")
            require_recorded_file(match.group(1), child / "frozen.clif", root, child, "summary child seed")
            if int(match.group(2)) != child_seed_size or match.group(3) != child_seed_sha:
                raise ParentError("summary child seed size or sha256 is stale")
        elif label == "source":
            match = re.search(r"`([^`]+)`\s+\(sha256\s+`([0-9a-f]{64})`\)", value)
            if not match:
                raise ParentError(f"summary source row is malformed: {value}")
            require_recorded_file(match.group(1), child / "src" / "compiler.talma", root, child, "summary child source")
            if match.group(2) != child_source_sha:
                raise ParentError("summary child source sha256 is stale")


def validate_benchmark_record(parent: Path, child: Path, root: Path) -> tuple[float, float]:
    text = (root / "BENCHMARKS.md").read_text(encoding="utf-8")
    check_benchmark_text(text)
    body = compiler_record_body(text)
    condition_rows = markdown_table(record_section(body, "Conditions"), ["item", "value"])
    conditions: dict[str, str] = {}
    for name, value in condition_rows:
        if name in conditions:
            raise ParentError(f"duplicate benchmark condition: {name}")
        conditions[name] = value
    required_conditions = (
        "host", "kernel", "cpu", "cores", "distro", "python", "assembler", "parent assembler",
        "seed path", "seed size", "seed sha256", "source path", "source sha256",
        "lib path", "caps", "timed trials", "warm-up", "timing instrument",
        "quiet check", "host loadavg", "cpu frequency", "empty-process floor",
        "peak RSS instrument", "allocation instrument", "parent seed", "parent source", "parent lib",
        "controlled input", "compiler .text instrument",
        "engine gate instrument", "engine allowance (percent)",
    )
    for name in required_conditions:
        if name not in conditions:
            raise ParentError(f"missing condition: {name}")
    for name in ("controlled input", "compiler .text instrument", "engine gate instrument"):
        if not conditions[name].strip():
            raise ParentError(f"empty condition: {name}")
    engine_allowance = record_number(
        conditions["engine allowance (percent)"], "engine allowance (percent)"
    )
    if engine_allowance != ENGINE_IR_ALLOWANCE_PERCENT:
        raise ParentError(
            "engine allowance (percent) must be "
            f"{ENGINE_IR_ALLOWANCE_PERCENT:.2f}: {conditions['engine allowance (percent)']}"
        )
    if "toolchain" not in conditions and "compiler toolchain" not in conditions:
        raise ParentError("missing condition: toolchain")
    require_recorded_assembler_path(conditions["assembler"], "child assembler")
    require_recorded_assembler_path(conditions["parent assembler"], "parent assembler")
    if not re.search(r"\bN=9\b", conditions["timed trials"]) or "one warm-up" not in conditions["timed trials"]:
        raise ParentError("timed trials condition must record N=9 after one warm-up")
    if conditions["warm-up"].strip() != "1":
        raise ParentError("warm-up condition must be 1")

    child_seed = (child / "frozen.clif").read_bytes()
    child_source = (child / "src" / "compiler.talma").read_bytes()
    child_seed_size = len(child_seed)
    child_seed_sha = digest(child_seed)
    child_source_sha = digest(child_source)
    if record_size(conditions["seed size"], "child seed size") != child_seed_size:
        raise ParentError("recorded child seed size does not match current/frozen.clif")
    if record_sha(conditions["seed sha256"], "child seed sha256") != child_seed_sha:
        raise ParentError("recorded child seed sha256 is stale")
    if record_sha(conditions["source sha256"], "child source sha256") != child_source_sha:
        raise ParentError("recorded child source sha256 is stale")
    require_recorded_file(conditions["seed path"], child / "frozen.clif", root, child, "child seed")
    require_recorded_file(conditions["source path"], child / "src" / "compiler.talma", root, child, "child source")
    require_recorded_dir(conditions["lib path"], child / "lib", root, child, "child lib")
    validate_summary_metadata(body, root, child, child_seed_size, child_seed_sha, child_source_sha)

    ledger = ledger_rows((root / "TIERS.md").read_text(encoding="utf-8"))
    if len(ledger) < 2:
        raise ParentError("non-identity benchmark requires current and parent ledger rows")
    child_row, parent_row = ledger[-1], ledger[-2]
    if not child_row[2].isdigit() or int(child_row[2]) != child_seed_size or child_row[3] != child_seed_sha:
        raise ParentError("current ledger row seed does not match the child")
    parent_seed = (parent / "frozen.clif").read_bytes()
    if not parent_row[2].isdigit() or int(parent_row[2]) != len(parent_seed) or parent_row[3] != digest(parent_seed):
        raise ParentError("parent ledger row seed does not match the materialized parent")

    parent_sources = compiler_source_map(parent)
    child_sources = compiler_source_map(child)
    actual_changed = {
        name for name in set(parent_sources) | set(child_sources)
        if parent_sources.get(name) != child_sources.get(name)
    }
    listed_changed = ledger_changed_files(child_row[4])
    all_child_sources = tier_source_map(child)
    missing_names = listed_changed - set(all_child_sources)
    if missing_names:
        raise ParentError(f"ledger changed source names are absent from child: {sorted(missing_names)}")
    compiler_listed = listed_changed & set(child_sources)
    unchanged_names = {
        name for name in compiler_listed
        if child_sources[name] == parent_sources.get(name)
    }
    if unchanged_names:
        raise ParentError(f"ledger lists unchanged source files as changed: {sorted(unchanged_names)}")
    if not compiler_listed <= actual_changed:
        raise ParentError(
            "ledger compiler/assembler changed-file assertion is not a subset "
            f"of the parent comparison: listed={sorted(compiler_listed)} actual={sorted(actual_changed)}"
        )

    require_recorded_parent_path(conditions["parent seed"], "current/frozen.clif", "parent seed")
    require_recorded_parent_path(conditions["parent source"], "current/src/compiler.talma", "parent source")
    require_recorded_parent_path(conditions["parent lib"], "current/lib", "parent lib")
    delta_body = record_section(body, "Parent-versus-child delta")
    parent_match = re.search(
        r"Parent seed\s+`([^`]+)`\s+\((\d+) bytes,\s+sha256\s+`([0-9a-f]{64})`\)",
        delta_body,
    )
    if not parent_match:
        raise ParentError("parent seed size/sha256 data is missing")
    require_recorded_parent_path(parent_match.group(1), "current/frozen.clif", "delta parent seed")
    parent_size_value = conditions.get("parent seed size")
    parent_sha_value = conditions.get("parent seed sha256")
    parent_size = int(parent_match.group(2))
    parent_sha = parent_match.group(3)
    if parent_size_value is not None and record_size(parent_size_value, "parent seed size") != parent_size:
        raise ParentError("parent seed size conditions disagree with the delta record")
    if parent_sha_value is not None and record_sha(parent_sha_value, "parent seed sha256") != parent_sha:
        raise ParentError("parent seed sha256 conditions disagree with the delta record")
    if parent_size != int(parent_row[2]) or parent_sha != parent_row[3]:
        raise ParentError("recorded parent seed size or sha256 does not match the parent ledger row")
    if parent_size != len(parent_seed) or parent_sha != digest(parent_seed):
        raise ParentError("recorded parent seed size or sha256 does not match the materialized parent")

    trials = parse_trial_rows(record_section(body, "Timed trials"))
    delta_rows = markdown_table(
        delta_body,
        ["metric", "parent", "child", "delta (child-parent)", "relative"],
    )

    def time_delta_row(label: str, trial_label: str, missing_message: str) -> tuple[float, float, float, float]:
        rows = [row for row in delta_rows if row[0] == label]
        if len(rows) != 1:
            raise ParentError(missing_message)
        row = rows[0]
        parent_value = record_number(row[1], f"delta parent {trial_label} median")
        child_value = record_number(row[2], f"delta child {trial_label} median")
        parent_trial = trials[(trial_label, "parent")]["median"]
        child_trial = trials[(trial_label, "child")]["median"]
        require_rounded(parent_trial, parent_value, f"delta parent {trial_label} median")
        require_rounded(child_trial, child_value, f"delta child {trial_label} median")
        return parent_value, child_value, parent_trial, child_trial

    def int_delta_row(label: str, *, positive: bool = False) -> tuple[int, int]:
        rows = [row for row in delta_rows if row[0] == label]
        if len(rows) != 1:
            raise ParentError(f"parent/child delta missing required row: {label}")
        row = rows[0]
        parent_value = record_int(row[1], f"delta parent {label}", positive=positive)
        child_value = record_int(row[2], f"delta child {label}", positive=positive)
        delta_value = record_int(row[3], f"delta {label}", signed=True)
        relative_match = re.fullmatch(r"([+-]?(?:\d+(?:\.\d*)?|\.\d+))%", row[4])
        if not relative_match:
            raise ParentError(f"delta {label} relative value is malformed: {row[4]}")
        relative = record_number(relative_match.group(1), f"delta {label} relative")
        if delta_value != child_value - parent_value:
            raise ParentError(
                f"delta {label} arithmetic mismatch: {child_value} - {parent_value} != {delta_value}"
            )
        expected_relative = (
            (delta_value / parent_value * 100.0) if parent_value else 0.0
        )
        if not math.isclose(relative, expected_relative, rel_tol=0.0, abs_tol=0.011):
            raise ParentError(f"delta {label} relative arithmetic mismatch")
        return parent_value, child_value

    parent_recorded, child_recorded, _, _ = time_delta_row(
        "self-compile median wall time (s)",
        "self-compile",
        "parent/child delta must contain one self-compile median wall time row",
    )
    time_delta_row(
        "controlled-input self-compile median wall time (s)",
        "controlled-input self-compile",
        "parent/child delta must contain one controlled-input self-compile median wall time row",
    )
    for measurement in CANONICAL_SCALING_LABELS:
        delta_label = f"{measurement} median (s)"
        rows = [row for row in delta_rows if row[0] == delta_label]
        if len(rows) != 1:
            raise ParentError(f"parent/child delta missing canonical scaling row: {delta_label}")
        row = rows[0]
        parent_value = record_number(row[1], f"delta {measurement} parent median")
        child_value = record_number(row[2], f"delta {measurement} child median")
        parent_trial = trials[(measurement, "parent")]["median"]
        child_trial = trials[(measurement, "child")]["median"]
        require_rounded(parent_trial, parent_value, f"delta {measurement} parent median")
        require_rounded(child_trial, child_value, f"delta {measurement} child median")
    int_delta_row("self-compile peak RSS (KiB)", positive=True)
    source_parent, source_child = int_delta_row("own-source compiler source bytes")
    expected_source_parent = compiler_source_bytes(parent)
    expected_source_child = compiler_source_bytes(child)
    if source_parent != expected_source_parent:
        raise ParentError(
            f"own-source compiler source bytes parent {source_parent} "
            f"does not match parent tree {expected_source_parent}"
        )
    if source_child != expected_source_child:
        raise ParentError(
            f"own-source compiler source bytes child {source_child} "
            f"does not match child tree {expected_source_child}"
        )
    clif_parent, clif_child = int_delta_row("own-source CLIF bytes")
    if clif_parent != len(parent_seed):
        raise ParentError(
            f"own-source CLIF bytes parent {clif_parent} does not match parent frozen.clif {len(parent_seed)}"
        )
    if clif_child != len(child_seed):
        raise ParentError(
            f"own-source CLIF bytes child {clif_child} does not match child frozen.clif {len(child_seed)}"
        )
    int_delta_row("compiler .text bytes", positive=True)

    engine_body = record_section(body, "Engine instruction counts")
    engine_rows = markdown_table(engine_body, ENGINE_IR_HEADER)
    seen_engine: set[str] = set()
    for cells in engine_rows:
        measurement = cells[0]
        if measurement not in ENGINE_IR_LABELS:
            raise ParentError(f"unexpected engine instruction count row: {measurement}")
        if measurement in seen_engine:
            raise ParentError(f"duplicate engine instruction count row: {measurement}")
        seen_engine.add(measurement)
        parent_ir = record_int(cells[1], f"parent total Ir {measurement}", positive=True)
        child_ir = record_int(cells[2], f"child total Ir {measurement}", positive=True)
        delta = record_int(cells[3], f"delta Ir {measurement}", signed=True)
        if delta != child_ir - parent_ir:
            raise ParentError(
                f"engine Ir delta arithmetic mismatch for {measurement}: "
                f"{child_ir} - {parent_ir} != {delta}"
            )
        relative_match = re.fullmatch(r"([+-]\d+\.\d{4})%", cells[4])
        if not relative_match:
            raise ParentError(
                f"engine Ir relative value is malformed for {measurement}: {cells[4]}"
            )
        relative = record_number(relative_match.group(1), f"engine Ir relative {measurement}")
        expected_relative = delta / parent_ir * 100.0
        if not math.isclose(relative, expected_relative, rel_tol=0.0, abs_tol=0.0001):
            raise ParentError(
                f"engine Ir relative arithmetic mismatch for {measurement}: "
                f"recorded={relative} expected={expected_relative}"
            )
        parent_hash = record_sha(cells[5], f"parent output sha256 {measurement}")
        child_hash = record_sha(cells[6], f"child output sha256 {measurement}")
        if parent_hash != child_hash:
            raise ParentError(f"engine Ir parent/child output sha256 mismatch for {measurement}")
        if measurement == "controlled-input self-compile":
            if parent_hash != child_seed_sha or child_hash != child_seed_sha:
                raise ParentError(
                    "controlled-input self-compile output sha256 does not match the child seed"
                )
        if delta * 1000 > parent_ir:
            raise ParentError(
                f"engine Ir regression for {measurement}: "
                f"parent={parent_ir} child={child_ir} delta={delta}"
            )
    if seen_engine != set(ENGINE_IR_LABELS):
        raise ParentError(
            "engine instruction count rows are incomplete: "
            f"{sorted(set(ENGINE_IR_LABELS) - seen_engine)}"
        )
    return parent_recorded, child_recorded


def tree_sha256(root: Path, prefix: str) -> str:
    if not root.is_dir():
        raise ParentError(f"tree root is missing: {root}")
    lines = []
    for path in sorted(root.rglob("*.talma")):
        if not path.is_file():
            continue
        relative = prefix + path.relative_to(root).as_posix()
        lines.append(f"{relative}\0{digest(path.read_bytes())}\n")
    return digest("".join(lines).encode("utf-8"))


def stdlib_tree_sha256(current: Path) -> str:
    return tree_sha256(tier_root(current) / "stdlib" / "lib", "stdlib/lib/")


def collections_tree_sha256(current: Path) -> str:
    return tree_sha256(tier_root(current) / "collections" / "lib", "collections/lib/")


def workload_record_body(text: str) -> str:
    start = "<!-- benchmark-section:workloads -->"
    end = "<!-- endbenchmark-section:workloads -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ParentError("workload benchmark section markers must occur once")
    return text.split(start, 1)[1].split(end, 1)[0]


def require_recorded_parent_tree_path(
    value: str,
    expected: Path,
    root: Path,
    current: Path,
    label: str,
    *,
    directory: bool = False,
) -> None:
    exists = expected.is_dir() if directory else expected.is_file()
    if not exists:
        raise ParentError(f"{label} is missing from the materialized tree: {expected}")
    raw = value.strip().strip("`").strip()
    if not raw:
        raise ParentError(f"{label} path is empty")
    path = Path(raw)
    tier = tier_root(current)
    candidates = [root / path, tier / path, current / path]
    if path.is_absolute():
        candidates.insert(0, path)
    if expected.resolve() in [candidate.resolve() for candidate in candidates]:
        return
    relative = expected.relative_to(tier).as_posix()
    parts = path.parts
    relative_parts = Path(relative).parts
    suffix_match = len(parts) >= len(relative_parts) and parts[-len(relative_parts):] == relative_parts
    historical = any(part in {"tiers", "archive", "parent"} or part.startswith("pre-cleanup") for part in parts)
    if suffix_match and (path.is_absolute() or historical or raw == relative):
        return
    raise ParentError(f"{label} path {value} does not name {expected}")


def parse_seed_condition(value: str, label: str) -> tuple[str, int, str]:
    match = re.fullmatch(
        r"`?([^`\s]+)`?\s+\((\d+) bytes,\s+sha256\s+`([0-9a-f]{64})`\)",
        value.strip(),
    )
    if not match:
        raise ParentError(f"{label} is malformed: {value}")
    return match.group(1), int(match.group(2)), match.group(3)


def parse_workload_trial_rows(body: str) -> dict[tuple[str, str, str], dict[str, float]]:
    header = [
        "workload", "size", "implementation", "trials (s)", "min (s)",
        "median (s)", "max (s)", "population variance (s^2)",
    ]
    rows = markdown_table(body, header)
    if not rows:
        raise ParentError("workload timed trials table has no rows")
    parsed: dict[tuple[str, str, str], dict[str, float]] = {}
    for cells in rows:
        label, size, implementation = cells[:3]
        key = (label, size, implementation)
        if label == "empty-process floor":
            if (size, implementation) != ("control", "control"):
                raise ParentError(f"workload floor row has invalid identity: {key}")
        elif label not in WORKLOAD_SIZES:
            raise ParentError(f"unexpected workload timed trial row: {key}")
        if key in parsed:
            raise ParentError(f"duplicate workload timed trial row: {key}")
        if implementation not in {"control", "talma", "talma-parent", "c0", "c2", "clang", "rust"}:
            raise ParentError(f"workload timed trial has invalid implementation: {key}")
        raw_trials = cells[3].split(",")
        if len(raw_trials) != 9:
            raise ParentError(f"workload timed trial {key} must have exactly nine numeric trials")
        values = [record_number(value, f"workload timed trial {key}") for value in raw_trials]
        expected = (
            min(values),
            statistics.median(values),
            max(values),
            statistics.pvariance(values),
        )
        for index, (actual, is_variance) in enumerate(
            ((expected[0], False), (expected[1], False), (expected[2], False), (expected[3], True)),
            start=4,
        ):
            require_rounded(
                actual,
                record_number(cells[index], f"workload trial statistic {key}"),
                f"workload/{label}/{size}/{implementation} statistic",
                variance=is_variance,
            )
        parsed[key] = {"median": expected[1]}
    floor_key = ("empty-process floor", "control", "control")
    if floor_key not in parsed:
        raise ParentError("workload timed trials missing empty-process floor")
    expected_keys = {
        (name, str(size), implementation)
        for name, sizes in WORKLOAD_SIZES.items()
        for size in sizes
        for implementation in ("talma", "talma-parent", "c0", "c2", "clang", "rust")
    }
    actual_keys = {key for key in parsed if key[0] in WORKLOAD_SIZES}
    if actual_keys != expected_keys:
        raise ParentError(
            "workload timed trials must contain five workloads x three sizes x six implementations: "
            f"missing={sorted(expected_keys - actual_keys)} extra={sorted(actual_keys - expected_keys)}"
        )
    return parsed


def parse_safe_trial_rows(body: str) -> dict[tuple[str, str, str], dict[str, float]]:
    rows = markdown_table(body, markdown_cells(
        "| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |"
    ))
    if not rows:
        raise ParentError("safe timed trials table has no rows")
    parsed: dict[tuple[str, str, str], dict[str, float]] = {}
    for cells in rows:
        label, size, implementation = cells[:3]
        key = (label, size, implementation)
        if label not in WORKLOAD_SIZES:
            raise ParentError(f"unexpected safe timed trial row: {key}")
        if implementation not in {"talma-safe", "rust-safe"}:
            raise ParentError(f"safe timed trial has invalid implementation: {key}")
        if key in parsed:
            raise ParentError(f"duplicate safe timed trial row: {key}")
        raw_trials = cells[3].split(",")
        if len(raw_trials) != 9:
            raise ParentError(f"safe timed trial {key} must have exactly nine numeric trials")
        values = [record_number(value, f"safe timed trial {key}") for value in raw_trials]
        expected = (
            min(values), statistics.median(values), max(values),
            statistics.pvariance(values),
        )
        for index, (actual, is_variance) in enumerate(
            ((expected[0], False), (expected[1], False), (expected[2], False), (expected[3], True)),
            start=4,
        ):
            require_rounded(
                actual,
                record_number(cells[index], f"safe trial statistic {key}"),
                f"safe trial {label}/{size}/{implementation} statistic",
                variance=is_variance,
            )
        parsed[key] = {
            "min": expected[0], "median": expected[1], "max": expected[2],
            "variance": expected[3],
        }
    expected_keys = {
        (name, str(size), implementation)
        for name, sizes in WORKLOAD_SIZES.items()
        for size in sizes
        for implementation in ("talma-safe", "rust-safe")
    }
    if set(parsed) != expected_keys:
        raise ParentError(
            "safe timed trials must contain five workloads x three sizes x two implementations: "
            f"missing={sorted(expected_keys - set(parsed))} extra={sorted(set(parsed) - expected_keys)}"
        )
    return parsed


def _record_subsection(area: str, name: str) -> str:
    marker = f"### {name}\n"
    if area.count(marker) != 1:
        raise ParentError(f"safe results section is missing or repeated: {name}")
    rest = area.split(marker, 1)[1]
    next_heading = re.search(r"^(?:## |### )", rest, re.M)
    return rest[:next_heading.start()] if next_heading else rest


def validate_safe_sections(parent: Path, child: Path, body: str, raw_trials: dict) -> None:
    if body.count("## Safe peers") != 1:
        raise ParentError("workload record missing Safe peers area")
    safe_conditions = markdown_table(
        record_section(body, "Safe peer conditions"), ["item", "value"]
    )
    safe_map: dict[str, str] = {}
    for name, value in safe_conditions:
        if name in safe_map:
            raise ParentError(f"duplicate safe peer condition: {name}")
        safe_map[name] = value
    for name in SAFE_PEER_CONDITION_KEYS:
        if name not in safe_map or not safe_map[name].strip():
            raise ParentError(f"missing safe peer condition: {name}")
    if record_sha(safe_map["collections tree sha256"], "safe collections tree sha256") != collections_tree_sha256(child):
        raise ParentError("recorded safe collections tree sha256 is stale")
    if "-I" not in safe_map["safe Talma include roots"]:
        raise ParentError("safe Talma include roots condition is malformed")
    if "-O" not in safe_map["safe Rust flags"]:
        raise ParentError("safe Rust flags condition is malformed")
    if "byte-equal" not in safe_map["safe output equality"] or not (
        "seven-way" in safe_map["safe output equality"]
        or "eight-way" in safe_map["safe output equality"]
    ):
        raise ParentError("safe output equality condition is malformed")
    contract = safe_map["profile contract"]
    if not all(term in contract for term in ("raw profile", "compiler diagnostic", "safe profile", "product target")):
        raise ParentError("safe profile contract condition is malformed")

    safe_source_rows = markdown_table(
        record_section(body, "Safe source identity"), SAFE_SOURCE_IDENTITY_HEADER
    )
    expected_safe_sources: dict[tuple[str, str], tuple[Path, bool]] = {}
    for name in WORKLOAD_SIZES:
        safe_dir = tier_root(child) / "benchmarks" / "workloads" / name / "safe"
        expected_safe_sources[(name, "talma-safe")] = (safe_dir / f"{name}.talma", False)
        expected_safe_sources[(name, "rust-safe")] = (safe_dir / f"{name}.rs", False)
        expected_safe_sources[(name, "c-shared")] = (
            tier_root(child) / "benchmarks" / "workloads" / name / f"{name}.c", True
        )
    seen_safe_sources: set[tuple[str, str]] = set()
    for name, language, source_value, sha_value in safe_source_rows:
        key = (name, language)
        if key not in expected_safe_sources:
            raise ParentError(f"unexpected safe source identity row: {key}")
        if key in seen_safe_sources:
            raise ParentError(f"duplicate safe source identity row: {key}")
        seen_safe_sources.add(key)
        expected, shared_c = expected_safe_sources[key]
        if not expected.is_file():
            raise ParentError(f"child safe source is missing: {expected}")
        if shared_c:
            if not expected.is_file():
                raise ParentError(f"shared C source is missing: {expected}")
        relative = expected.relative_to(tier_root(child)).as_posix()
        if source_value.strip("`") != relative and source_value.strip("`") != f"benchmarks/workloads/{name}/{relative.split('benchmarks/workloads/', 1)[-1]}":
            # accept root-relative or tier-relative recorded path
            allowed = {relative}
            if not (source_value.strip("`") in allowed or source_value.strip("`").endswith(relative)):
                raise ParentError(f"safe source identity path is unexpected: {key} -> {source_value}")
        if record_sha(sha_value, f"safe {name} {language} source sha256") != digest(expected.read_bytes()):
            raise ParentError(f"recorded safe {name} {language} source sha256 is stale")
    if seen_safe_sources != set(expected_safe_sources):
        raise ParentError(
            f"safe source identity rows are incomplete: {sorted(set(expected_safe_sources) - seen_safe_sources)[:3]}"
        )

    safe_trials = parse_safe_trial_rows(record_section(body, "Safe timed trials"))
    safe_glance = markdown_table(
        record_section(body, "Safe at a glance"), SAFE_AT_A_GLANCE_HEADER
    )
    if {row[0] for row in safe_glance} != set(WORKLOAD_SIZES):
        raise ParentError("Safe at a glance workload rows are incomplete")
    for row in safe_glance:
        name = row[0]
        largest = str(WORKLOAD_SIZES[name][-1])
        st = safe_trials[(name, largest, "talma-safe")]["median"]
        sr = safe_trials[(name, largest, "rust-safe")]["median"]
        c2 = raw_trials[(name, largest, "c2")]["median"]
        cl = raw_trials[(name, largest, "clang")]["median"]
        rawt = raw_trials[(name, largest, "talma")]["median"]
        rawr = raw_trials[(name, largest, "rust")]["median"]
        if record_number(row[2], f"safe glance {name} talma") != float(f"{st:.6f}"):
            raise ParentError(f"safe glance {name} Talma median mismatch")
        if record_number(row[3], f"safe glance {name} rust") != float(f"{sr:.6f}"):
            raise ParentError(f"safe glance {name} Rust median mismatch")
        for index, value in ((4, c2), (5, cl)):
            if record_number(row[index], f"safe glance {name} C median") != float(f"{value:.6f}"):
                raise ParentError(f"safe glance {name} C median mismatch")
        expected_ratios = [
            f"{st/c2:.2f}x", f"{st/cl:.2f}x", f"{st/sr:.2f}x",
            f"{st/rawt:.2f}x", f"{sr/rawr:.2f}x",
        ]
        if row[6:11] != expected_ratios:
            raise ParentError(f"safe glance {name} ratio mismatch")
        if "byte-equal" not in row[11]:
            raise ParentError(f"safe glance {name} output equality is malformed")

    safe_results_area = record_section(body, "Safe results per workload")
    for name, sizes in WORKLOAD_SIZES.items():
        results = markdown_table(
            _record_subsection(safe_results_area, name), SAFE_RESULTS_HEADER
        )
        seen_sizes: set[str] = set()
        for row in results:
            size = row[0]
            if size not in {str(s) for s in sizes} or size in seen_sizes:
                raise ParentError(f"unexpected or duplicate safe results row: {name}/{size}")
            seen_sizes.add(size)
            st = safe_trials[(name, size, "talma-safe")]
            sr = safe_trials[(name, size, "rust-safe")]
            for base, stats in ((1, st), (5, sr)):
                actual = [
                    record_number(row[base], f"safe results {name}/{size} min"),
                    record_number(row[base + 1], f"safe results {name}/{size} med"),
                    record_number(row[base + 2], f"safe results {name}/{size} max"),
                    record_number(row[base + 3], f"safe results {name}/{size} var"),
                ]
                expected = [stats["min"], stats["median"], stats["max"], stats["variance"]]
                for index, (act, exp) in enumerate(zip(actual, expected)):
                    require_rounded(exp, act, f"safe results {name}/{size} statistic {index}", variance=index == 3)
            c2 = raw_trials[(name, size, "c2")]["median"]
            cl = raw_trials[(name, size, "clang")]["median"]
            rawt = raw_trials[(name, size, "talma")]["median"]
            rawr = raw_trials[(name, size, "rust")]["median"]
            stm = st["median"]; srm = sr["median"]
            expected_ratios = [
                f"{stm/c2:.2f}x", f"{stm/cl:.2f}x", f"{stm/srm:.2f}x",
                f"{stm/rawt:.2f}x", f"{srm/rawr:.2f}x",
            ]
            if row[9:14] != expected_ratios:
                raise ParentError(f"safe results {name}/{size} ratio mismatch")
        if seen_sizes != {str(s) for s in sizes}:
            raise ParentError(f"safe results {name} sizes are incomplete")

    safe_rss = markdown_table(
        record_section(body, "Safe peak RSS"), SAFE_PEAK_RSS_HEADER
    )
    if {row[0] for row in safe_rss} != set(WORKLOAD_SIZES):
        raise ParentError("Safe peak RSS workload rows are incomplete")
    for row in safe_rss:
        for cell in row[2:]:
            if not re.fullmatch(r"\d+", cell):
                raise ParentError(f"Safe peak RSS value is not an integer: {row[0]}")
    safe_rec_rows = markdown_table(
        record_section(body, "Safe recognizer fires"), RECOGNIZER_FIRES_HEADER
    )
    seen_safe_rec: set[str] = set()
    for cells in safe_rec_rows:
        name = cells[0]
        if name not in WORKLOAD_SIZES:
            raise ParentError(f"unexpected safe recognizer fires row: {name}")
        if name in seen_safe_rec:
            raise ParentError(f"duplicate safe recognizer fires row: {name}")
        seen_safe_rec.add(name)
        for label, value in zip(RECOGNIZER_FIRES_HEADER[1:], cells[1:]):
            if not re.fullmatch(r"\d+", value):
                raise ParentError(f"safe recognizer fires count {name}/{label} is not a nonnegative integer: {value}")
    if seen_safe_rec != set(WORKLOAD_SIZES):
        raise ParentError(
            f"safe recognizer fires rows are incomplete: {sorted(set(WORKLOAD_SIZES) - seen_safe_rec)}"
        )


def validate_workload_record(
    parent: Path, child: Path, root: Path, *, enforce_strict_ordering: bool = True
) -> None:
    text = (root / "BENCHMARKS.md").read_text(encoding="utf-8")
    check_benchmark_text(text)
    body = workload_record_body(text)
    condition_rows = markdown_table(record_section(body, "Conditions"), ["item", "value"])
    conditions: dict[str, str] = {}
    for name, value in condition_rows:
        if name in conditions:
            raise ParentError(f"duplicate workload benchmark condition: {name}")
        conditions[name] = value
    required_conditions = (
        "seed", "assembler", "workload root", "stdlib root", "stdlib tree sha256",
        "collections root", "collections tree sha256",
        "parent seed", "parent assembler", "parent stdlib root",
        "parent stdlib tree sha256", "parent collections root",
        "parent collections tree sha256", "parent workload root", "timed trials",
        "warm-up", "output equality", "clang", "host loadavg", "cpu frequency",
    )
    for name in required_conditions:
        if name not in conditions:
            raise ParentError(f"missing workload condition: {name}")
    for name in ("clang", "host loadavg", "cpu frequency"):
        if not conditions[name].strip():
            raise ParentError(f"empty workload condition: {name}")
    require_recorded_assembler_path(conditions["assembler"], "child workload assembler")
    require_recorded_assembler_path(conditions["parent assembler"], "parent workload assembler")
    if not re.search(r"\bN=9\b", conditions["timed trials"]) or "one warm-up" not in conditions["timed trials"]:
        raise ParentError("workload timed trials condition must record N=9 after one warm-up")
    if conditions["warm-up"].strip() != "1":
        raise ParentError("workload warm-up condition must be 1")

    child_seed = (child / "frozen.clif").read_bytes()
    parent_seed = (parent / "frozen.clif").read_bytes()
    child_seed_path, child_seed_size, child_seed_sha = parse_seed_condition(
        conditions["seed"], "child workload seed"
    )
    parent_seed_path, parent_seed_size, parent_seed_sha = parse_seed_condition(
        conditions["parent seed"], "parent workload seed"
    )
    require_recorded_file(child_seed_path, child / "frozen.clif", root, child, "child workload seed")
    require_recorded_parent_tree_path(
        parent_seed_path, parent / "frozen.clif", root, parent, "parent workload seed"
    )
    if child_seed_size != len(child_seed) or child_seed_sha != digest(child_seed):
        raise ParentError("recorded child workload seed size or sha256 is stale")
    if parent_seed_size != len(parent_seed) or parent_seed_sha != digest(parent_seed):
        raise ParentError("recorded parent workload seed size or sha256 is stale")

    child_stdlib = tier_root(child) / "stdlib" / "lib"
    parent_stdlib = tier_root(parent) / "stdlib" / "lib"
    require_recorded_dir(conditions["stdlib root"], child_stdlib, root, child, "child workload stdlib root")
    require_recorded_parent_tree_path(
        conditions["parent stdlib root"], parent_stdlib, root, parent,
        "parent workload stdlib root", directory=True,
    )
    if record_sha(conditions["stdlib tree sha256"], "child stdlib tree sha256") != stdlib_tree_sha256(child):
        raise ParentError("recorded child stdlib tree sha256 is stale")
    if record_sha(conditions["parent stdlib tree sha256"], "parent stdlib tree sha256") != stdlib_tree_sha256(parent):
        raise ParentError("recorded parent stdlib tree sha256 is stale")
    child_collections = tier_root(child) / "collections" / "lib"
    parent_collections = tier_root(parent) / "collections" / "lib"
    require_recorded_dir(conditions["collections root"], child_collections, root, child, "child workload collections root")
    require_recorded_parent_tree_path(
        conditions["parent collections root"], parent_collections, root, parent,
        "parent workload collections root", directory=True,
    )
    if record_sha(conditions["collections tree sha256"], "child collections tree sha256") != collections_tree_sha256(child):
        raise ParentError("recorded child collections tree sha256 is stale")
    if record_sha(conditions["parent collections tree sha256"], "parent collections tree sha256") != collections_tree_sha256(parent):
        raise ParentError("recorded parent collections tree sha256 is stale")

    child_workloads = tier_root(child) / "benchmarks" / "workloads"
    parent_workloads = tier_root(parent) / "benchmarks" / "workloads"
    require_recorded_dir(conditions["workload root"], child_workloads, root, child, "child workload root")
    require_recorded_parent_tree_path(
        conditions["parent workload root"], parent_workloads, root, parent,
        "parent workload root", directory=True,
    )

    ledger = ledger_rows((root / "TIERS.md").read_text(encoding="utf-8"))
    if len(ledger) < 2:
        raise ParentError("non-identity workload benchmark requires current and parent ledger rows")
    child_row, parent_row = ledger[-1], ledger[-2]
    if not child_row[2].isdigit() or int(child_row[2]) != len(child_seed) or child_row[3] != digest(child_seed):
        raise ParentError("current ledger row seed does not match the workload child")
    if not parent_row[2].isdigit() or int(parent_row[2]) != len(parent_seed) or parent_row[3] != digest(parent_seed):
        raise ParentError("parent ledger row seed does not match the workload parent")

    source_rows = markdown_table(
        record_section(body, "Source identity"),
        ["workload", "side", "source", "sha256"],
    )
    expected_source_keys = {
        (name, side) for name in WORKLOAD_SIZES for side in ("parent", "child")
    }
    seen_source_keys: set[tuple[str, str]] = set()
    for name, side, source_value, sha_value in source_rows:
        key = (name, side)
        if key not in expected_source_keys:
            raise ParentError(f"unexpected workload source identity row: {key}")
        if key in seen_source_keys:
            raise ParentError(f"duplicate workload source identity row: {key}")
        seen_source_keys.add(key)
        tier = parent if side == "parent" else child
        expected = tier_root(tier) / "benchmarks" / "workloads" / name / f"{name}.talma"
        if side == "parent":
            require_recorded_parent_tree_path(
                source_value, expected, root, parent, f"parent {name} source"
            )
        else:
            require_recorded_file(source_value, expected, root, child, f"child {name} source")
        if record_sha(sha_value, f"{side} {name} source sha256") != digest(expected.read_bytes()):
            raise ParentError(f"recorded {side} {name} workload source sha256 is stale")
    if seen_source_keys != expected_source_keys:
        raise ParentError(
            f"workload source identity rows are incomplete: {sorted(expected_source_keys - seen_source_keys)}"
        )

    trials = parse_workload_trial_rows(record_section(body, "Timed trials"))
    binary_rows = markdown_table(
        record_section(body, "Binary sizes"), WORKLOAD_BINARY_SIZES_HEADER
    )
    seen_binary: set[str] = set()
    for cells in binary_rows:
        name = cells[0]
        if name not in WORKLOAD_SIZES:
            raise ParentError(f"unexpected Binary sizes workload: {name}")
        if name in seen_binary:
            raise ParentError(f"duplicate Binary sizes workload: {name}")
        seen_binary.add(name)
        raw_parent, raw_child, raw_delta, safe_parent, safe_child, safe_delta = cells[1:]
        for label, value in (
            ("raw parent bytes", raw_parent),
            ("raw child bytes", raw_child),
            ("safe parent bytes", safe_parent),
            ("safe child bytes", safe_child),
        ):
            if not re.fullmatch(r"\d+", value):
                raise ParentError(
                    f"Binary sizes {name} {label} is not a nonnegative integer: {value}"
                )
        for label, value in (
            ("raw delta bytes", raw_delta),
            ("safe delta bytes", safe_delta),
        ):
            if not re.fullmatch(r"[+-]?\d+", value):
                raise ParentError(
                    f"Binary sizes {name} {label} is not an integer: {value}"
                )
        if int(raw_delta) != int(raw_child) - int(raw_parent):
            raise ParentError(f"Binary sizes {name} raw delta arithmetic mismatch")
        if int(safe_delta) != int(safe_child) - int(safe_parent):
            raise ParentError(f"Binary sizes {name} safe delta arithmetic mismatch")
    if seen_binary != set(WORKLOAD_SIZES):
        raise ParentError(
            "Binary sizes workload rows are incomplete: "
            f"{sorted(set(WORKLOAD_SIZES) - seen_binary)}"
        )
    recognizer_rows = markdown_table(
        record_section(body, "Recognizer fires"), RECOGNIZER_FIRES_HEADER
    )
    expected_recognizers = set(WORKLOAD_SIZES)
    seen_recognizers: set[str] = set()
    for cells in recognizer_rows:
        name = cells[0]
        if name not in expected_recognizers:
            raise ParentError(f"unexpected recognizer fires row: {name}")
        if name in seen_recognizers:
            raise ParentError(f"duplicate recognizer fires row: {name}")
        seen_recognizers.add(name)
        for label, value in zip(RECOGNIZER_FIRES_HEADER[1:], cells[1:]):
            if not re.fullmatch(r"\d+", value):
                raise ParentError(
                    f"recognizer fires count {name}/{label} is not a nonnegative integer: {value}"
                )
    if seen_recognizers != expected_recognizers:
        raise ParentError(
            "recognizer fires rows are incomplete: "
            f"{sorted(expected_recognizers - seen_recognizers)}"
        )
    validate_safe_sections(parent, child, body, trials)
    delta_rows = markdown_table(
        record_section(body, "Parent-versus-child"),
        [
            "workload", "size", "parent median (s)", "child median (s)",
            "delta (s)", "relative", "parent output sha256", "child output sha256",
        ],
    )
    expected_delta_keys = {
        (name, str(size)) for name, sizes in WORKLOAD_SIZES.items() for size in sizes
    }
    seen_delta_keys: set[tuple[str, str]] = set()
    for cells in delta_rows:
        name, size = cells[:2]
        key = (name, size)
        if key not in expected_delta_keys:
            raise ParentError(f"unexpected parent/child workload row: {key}")
        if key in seen_delta_keys:
            raise ParentError(f"duplicate parent/child workload row: {key}")
        seen_delta_keys.add(key)
        parent_value = record_number(cells[2], f"parent median {key}")
        child_value = record_number(cells[3], f"child median {key}")
        difference = record_number(cells[4], f"delta {key}")
        relative_match = re.fullmatch(r"([+-]?(?:\d+(?:\.\d*)?|\.\d+))%", cells[5])
        if not relative_match:
            raise ParentError(f"parent/child relative value is malformed: {key}")
        relative = record_number(relative_match.group(1), f"relative {key}")
        parent_hash = record_sha(cells[6], f"parent output sha256 {key}")
        child_hash = record_sha(cells[7], f"child output sha256 {key}")
        if parent_hash != child_hash:
            raise ParentError(f"parent/child output sha256 mismatch: {key}")
        parent_trial = trials[(name, size, "talma-parent")]["median"]
        child_trial = trials[(name, size, "talma")]["median"]
        require_rounded(parent_trial, parent_value, f"parent median {key}")
        require_rounded(child_trial, child_value, f"child median {key}")
        if not math.isclose(difference, child_value - parent_value, rel_tol=0.0, abs_tol=1.1e-6):
            raise ParentError(f"parent/child delta arithmetic mismatch: {key}")
        expected_relative = (
            (child_value - parent_value) / parent_value * 100.0 if parent_value else 0.0
        )
        if not math.isclose(relative, expected_relative, rel_tol=0.0, abs_tol=0.011):
            raise ParentError(f"parent/child relative arithmetic mismatch: {key}")
    if seen_delta_keys != expected_delta_keys:
        raise ParentError(
            f"parent/child workload rows are incomplete: {sorted(expected_delta_keys - seen_delta_keys)}"
        )

    if enforce_strict_ordering:
        listed_changed = ledger_changed_files(child_row[4])
        for name, sizes in WORKLOAD_SIZES.items():
            source_name = f"benchmarks/workloads/{name}/{name}.talma"
            if source_name not in listed_changed:
                continue
            largest = str(sizes[-1])
            parent_trial = trials[(name, largest, "talma-parent")]["median"]
            child_trial = trials[(name, largest, "talma")]["median"]
            if not child_trial < parent_trial:
                raise ParentError(f"strict child-below-parent failed for changed workload {name}")


def validate_maintenance_record(parent: Path, child: Path, root: Path) -> None:
    """Validate a maintenance record and bind it to the current ledger row."""
    text = (root / "BENCHMARKS.md").read_text(encoding="utf-8")
    check_benchmark_text(text)
    body = maintenance_record_body(text)
    condition_rows = markdown_table(record_section(body, "Conditions"), ["item", "value"])
    conditions: dict[str, str] = {}
    for name, value in condition_rows:
        if name in conditions:
            raise ParentError(f"duplicate maintenance condition: {name}")
        conditions[name] = value
    required_conditions = (
        "tier", "parent", "outcome", "seed", "assembler", "parent assembler",
        "fixed point", "output parity", "wall time", "host limitation",
        "sort_map/sift regression",
    )
    for name in required_conditions:
        if name not in conditions:
            raise ParentError(f"missing maintenance condition: {name}")

    ledger = ledger_rows((root / "TIERS.md").read_text(encoding="utf-8"))
    if len(ledger) < 2:
        raise ParentError("maintenance benchmark requires current and parent ledger rows")
    child_row, parent_row = ledger[-1], ledger[-2]
    if not child_row[6].startswith(MAINTENANCE_PREFIX):
        raise ParentError("maintenance record requires the maintenance ledger outcome prefix")
    if child_row[1] != parent_row[0]:
        raise ParentError("maintenance ledger parent is not the previous tier")
    if conditions["tier"] != child_row[0]:
        raise ParentError("maintenance tier does not match the last ledger row")
    if conditions["parent"] != child_row[1]:
        raise ParentError("maintenance parent does not match the ledger parent")
    if conditions["outcome"] != MAINTENANCE_OUTCOME:
        raise ParentError("maintenance outcome text does not match the record schema")

    child_seed = (child / "frozen.clif").read_bytes()
    seed_path, seed_size, seed_sha = parse_seed_condition(conditions["seed"], "maintenance seed")
    require_recorded_file(seed_path, child / "frozen.clif", root, child, "maintenance child seed")
    if seed_size != len(child_seed) or seed_sha != digest(child_seed):
        raise ParentError("recorded maintenance seed size or sha256 is stale")
    if not child_row[2].isdigit() or int(child_row[2]) != len(child_seed) or child_row[3] != seed_sha:
        raise ParentError("current ledger row seed does not match the maintenance child")
    parent_seed = (parent / "frozen.clif").read_bytes()
    if not parent_row[2].isdigit() or int(parent_row[2]) != len(parent_seed) or parent_row[3] != digest(parent_seed):
        raise ParentError("parent ledger row seed does not match the maintenance parent")

    require_maintenance_assembler_path(
        conditions["assembler"],
        tier_root(child) / "assembler" / "target" / "release" / "talma_assembler",
        root,
        child,
        "maintenance child assembler",
    )
    require_maintenance_assembler_path(
        conditions["parent assembler"],
        tier_root(parent) / "assembler" / "target" / "release" / "talma_assembler",
        root,
        parent,
        "maintenance parent assembler",
        parent=True,
    )
    fixed_match = re.search(r"sha256(?:=|\s+)`?([0-9a-f]{64})`?", conditions["fixed point"])
    if not fixed_match or fixed_match.group(1) != seed_sha:
        raise ParentError("maintenance fixed-point sha256 is stale")

    if conditions["wall time"] == "measured in Workloads section":
        validate_workload_record(parent, child, root, enforce_strict_ordering=False)
    elif conditions["wall time"] != "not measured; host limitation stated":
        raise ParentError("maintenance wall time has an invalid value")


def check_benchmark(parent: Path, child: Path, same: bool | None = None, *, root: Path = ROOT) -> tuple[float, float] | None:
    validate_ledger_changes(parent, child, root)
    ledger = ledger_rows((root / "TIERS.md").read_text(encoding="utf-8"))
    if ledger[-1][6].startswith(MAINTENANCE_PREFIX):
        validate_maintenance_record(parent, child, root)
        print("maintenance benchmark record: schema, ledger binding, and recorded measurements ok")
        positive()
        return None
    compiler_changed, runtime_changed = change_classes(parent, child)
    runner_changed = workload_runner_changed(parent, child)
    if same is None or (same and (compiler_changed or runtime_changed)):
        same = not compiler_changed and not runtime_changed
    if same:
        if runner_changed:
            validate_workload_record(parent, child, root)
            print(
                "compiler benchmark: compiler source and seed are identical to the parent; "
                "compiler-engine benchmark skipped; fresh workload record validated"
            )
        else:
            print("compiler benchmark: measured tier inputs are identical to the parent; no benchmark run")
        positive()
        return None
    if same is False and not compiler_changed and not runtime_changed:
        if runner_changed:
            validate_workload_record(parent, child, root)
            print(
                "compiler benchmark: compiler source and seed are identical to the parent; "
                "compiler-engine benchmark skipped; fresh workload record validated"
            )
            positive()
            return None
        compiler_changed = True
    compiler_times = None
    if compiler_changed:
        compiler_times = validate_benchmark_record(parent, child, root)
        print(
            "compiler benchmark record: deterministic Callgrind Ir engine check ok; "
            "wall medians and own-source cost recorded "
            f"({compiler_times[0]} -> {compiler_times[1]})"
        )
    if runtime_changed:
        validate_workload_record(parent, child, root)
        print("workload benchmark record: parent/child identity, parity, and trials ok")
    positive()
    return compiler_times


def synthetic_trial(label: str, side: str, value: float) -> str:
    values = [value] * 9
    trials = ", ".join(f"{item:.6f}" for item in values)
    return (
        f"| {label} | {side} | {trials} | {min(values):.6f} | "
        f"{statistics.median(values):.6f} | {max(values):.6f} | "
        f"{statistics.pvariance(values):.3e} |"
    )


def synthetic_delta_row(
    parent_time: float,
    child_time: float,
    metric: str = "self-compile median wall time (s)",
) -> str:
    difference = child_time - parent_time
    relative = difference / parent_time * 100.0
    return (
        f"| {metric} | {parent_time:.6f} | {child_time:.6f} | "
        f"{difference:.6f} | {relative:+.2f}% |"
    )


def synthetic_int_delta_row(parent_value: int, child_value: int, metric: str) -> str:
    difference = child_value - parent_value
    relative = (difference / parent_value * 100.0) if parent_value else 0.0
    return (
        f"| {metric} | {parent_value} | {child_value} | "
        f"{difference} | {relative:+.2f}% |"
    )


def synthetic_engine_row(
    label: str,
    parent_ir: int,
    child_ir: int,
    parent_sha: str,
    child_sha: str,
) -> str:
    difference = child_ir - parent_ir
    relative = (difference / parent_ir * 100.0) if parent_ir else 0.0
    return (
        f"| {label} | {parent_ir} | {child_ir} | {difference} | "
        f"{relative:+.4f}% | `{parent_sha}` | `{child_sha}` |"
    )


def make_synthetic_benchmark_text(
    root: Path,
    parent: Path,
    child: Path,
    child_time: float = 1.0,
    parent_time: float = 2.0,
    parent_path_prefix: str | None = None,
    controlled_child_time: float = 1.0,
    controlled_parent_time: float = 2.0,
    scaling_times: dict[str, tuple[float, float]] | None = None,
    engine_ir: dict[str, tuple[int, int]] | None = None,
    rss_parent: int = 100000,
    rss_child: int = 101000,
    source_bytes_parent: int | None = None,
    source_bytes_child: int | None = None,
    clif_bytes_parent: int | None = None,
    clif_bytes_child: int | None = None,
    text_bytes_parent: int = 300000,
    text_bytes_child: int = 305000,
) -> str:
    child_seed = (child / "frozen.clif").read_bytes()
    child_source = (child / "src" / "compiler.talma").read_bytes()
    parent_seed = (parent / "frozen.clif").read_bytes()
    child_seed_path = (child / "frozen.clif").relative_to(root).as_posix()
    child_source_path = (child / "src" / "compiler.talma").relative_to(root).as_posix()
    child_lib_path = (child / "lib").relative_to(root).as_posix()
    if parent_path_prefix is None:
        parent_seed_path = (parent / "frozen.clif").relative_to(root).as_posix()
        parent_source_path = (parent / "src" / "compiler.talma").relative_to(root).as_posix()
        parent_lib_path = (parent / "lib").relative_to(root).as_posix()
    else:
        prefix = parent_path_prefix.rstrip("/")
        parent_seed_path = f"{prefix}/current/frozen.clif"
        parent_source_path = f"{prefix}/current/src/compiler.talma"
        parent_lib_path = f"{prefix}/current/lib"
    child_seed_sha = digest(child_seed)
    child_source_sha = digest(child_source)
    parent_seed_sha = digest(parent_seed)
    base_scaling = (
        ("single M=250", 0.5, 0.6),
        ("single M=500", 1.0, 1.2),
        ("single M=1000", 2.0, 2.4),
        ("modules K=10 per=25", 0.4, 0.5),
        ("modules K=20 per=25", 0.8, 1.0),
        ("modules K=40 per=25", 1.6, 2.0),
    )
    scaling = [
        (label, *((scaling_times or {}).get(label, (child_value, parent_value))))
        for label, child_value, parent_value in base_scaling
    ]
    if source_bytes_parent is None:
        source_bytes_parent = compiler_source_bytes(parent)
    if source_bytes_child is None:
        source_bytes_child = compiler_source_bytes(child)
    if clif_bytes_parent is None:
        clif_bytes_parent = len(parent_seed)
    if clif_bytes_child is None:
        clif_bytes_child = len(child_seed)
    engine_pairs = {}
    if engine_ir:
        unknown_engine = set(engine_ir) - set(ENGINE_IR_LABELS)
        if unknown_engine:
            raise ParentError(f"unknown synthetic engine Ir labels: {sorted(unknown_engine)}")
    for label in ENGINE_IR_LABELS:
        parent_ir, child_ir = (engine_ir or {}).get(label, (1_000_000, 1_000_000))
        if label == "controlled-input self-compile":
            parent_sha = child_sha = child_seed_sha
        else:
            parent_sha = child_sha = digest(f"engine/{label}".encode("utf-8"))
        engine_pairs[label] = (parent_ir, child_ir, parent_sha, child_sha)
    engine_rows = [
        synthetic_engine_row(label, *engine_pairs[label])
        for label in ENGINE_IR_LABELS
    ]
    lines = [
        "## Compiler",
        "",
        "## Summary",
        "",
        "| metric | value |",
        "|---|---|",
        f"| self-compile median wall time (s) | {child_time:.6f} |",
        f"| seed | `{child_seed_path}` ({len(child_seed)} bytes, sha256 `{child_seed_sha}`) |",
        f"| source | `{child_source_path}` (sha256 `{child_source_sha}`) |",
        "| record | `BENCHMARKS.md` |",
        "",
        "## Conditions",
        "",
        "| item | value |",
        "|---|---|",
    ]
    conditions = [
        ("host", "scratch-host"),
        ("kernel", "scratch-kernel"),
        ("cpu", "scratch-cpu"),
        ("cores", "1"),
        ("distro", "scratch-distro"),
        ("python", "3"),
        ("compiler toolchain", "scratch-toolchain"),
        ("assembler", "`assembler/target/release/talma_assembler`"),
        ("parent assembler", "`parent/assembler/target/release/talma_assembler`"),
        ("seed path", f"`{child_seed_path}`"),
        ("seed size", f"{len(child_seed)} bytes"),
        ("seed sha256", f"`{child_seed_sha}`"),
        ("source path", f"`{child_source_path}`"),
        ("source sha256", f"`{child_source_sha}`"),
        ("lib path", f"`{child_lib_path}`"),
        ("caps", "4 GB vmem and 60 s per process"),
        ("timed trials", "N=9, after one warm-up; every trial and min/median/max/population variance are reported"),
        ("warm-up", "1"),
        ("timing instrument", "recorded wall-clock instrument"),
        ("quiet check", "machine quiet at start"),
        ("host loadavg", "0.00 0.00 0.00 1/1 1"),
        ("cpu frequency", "1000.000 MHz"),
        ("empty-process floor", "0.001000 s (empty C process, best of 9)"),
        ("peak RSS instrument", "separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB)"),
        ("allocation instrument", "`LD_PRELOAD` malloc/free interposer"),
        ("parent seed", f"`{parent_seed_path}`"),
        ("parent source", f"`{parent_source_path}`"),
        ("parent lib", f"`{parent_lib_path}`"),
        ("controlled input", f"compile `{child_source_path}` with `-I {child_lib_path}` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I {child_lib_path}` for both compilers"),
        ("compiler .text instrument", "`size -A` on the compiler object `.text` section"),
        ("engine gate instrument", "Callgrind guest Ir on one normalized compiler pathname; `valgrind --tool=callgrind` and `callgrind_annotate --threshold=100`"),
        ("engine allowance (percent)", f"{ENGINE_IR_ALLOWANCE_PERCENT:.2f}"),
    ]
    lines += [f"| {name} | {value} |" for name, value in conditions]
    lines += [
        "",
        "## Engine instruction counts",
        "",
        "| " + " | ".join(ENGINE_IR_HEADER) + " |",
        "|---|---:|---:|---:|---:|---|---|",
        *engine_rows,
        "",
        "## Timed trials",
        "",
        "| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |",
        "|---|---|---|---:|---:|---:|---:|",
        synthetic_trial("empty-process floor", "control", 0.001),
        synthetic_trial("self-compile", "child", child_time),
        synthetic_trial("self-compile", "parent", parent_time),
        synthetic_trial("controlled-input self-compile", "child", controlled_child_time),
        synthetic_trial("controlled-input self-compile", "parent", controlled_parent_time),
        *(synthetic_trial(label, side, value)
          for label, child_value, parent_value in scaling
          for side, value in (("child", child_value), ("parent", parent_value))),
        "",
        "## Parent-versus-child delta",
        "",
        f"Parent seed `{parent_seed_path}` ({len(parent_seed)} bytes, sha256 `{parent_seed_sha}`), "
        f"parent source `{parent_source_path}`, and parent lib `{parent_lib_path}` were used for the parent compiler.",
        "",
        "| metric | parent | child | delta (child-parent) | relative |",
        "|---|---:|---:|---:|---:|",
        synthetic_delta_row(parent_time, child_time),
        synthetic_delta_row(
            controlled_parent_time,
            controlled_child_time,
            "controlled-input self-compile median wall time (s)",
        ),
        synthetic_int_delta_row(rss_parent, rss_child, "self-compile peak RSS (KiB)"),
        synthetic_int_delta_row(source_bytes_parent, source_bytes_child, "own-source compiler source bytes"),
        synthetic_int_delta_row(clif_bytes_parent, clif_bytes_child, "own-source CLIF bytes"),
        synthetic_int_delta_row(text_bytes_parent, text_bytes_child, "compiler .text bytes"),
        *(synthetic_delta_row(parent_value, child_value, f"{label} median (s)")
          for label, child_value, parent_value in scaling),
        "",
    ]
    body = "\n".join(lines)
    template = without_maintenance_section(
        (ROOT / "BENCHMARKS.md").read_text(encoding="utf-8")
    )
    start = "<!-- benchmark-section:compiler -->"
    end = "<!-- endbenchmark-section:compiler -->"
    before, rest = template.split(start, 1)
    _, after = rest.split(end, 1)
    return before + start + "\n" + body + end + after


def synthetic_record_path(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path)


def synthetic_workload_trial(
    name: str, size: str, implementation: str, value: float
) -> str:
    values = [value] * 9
    trials = ", ".join(f"{item:.6f}" for item in values)
    return (
        f"| {name} | {size} | {implementation} | {trials} | {min(values):.6f} | "
        f"{statistics.median(values):.6f} | {max(values):.6f} | "
        f"{statistics.pvariance(values):.3e} |"
    )


def synthetic_workload_delta_row(
    name: str, size: int, parent_time: float, child_time: float
) -> str:
    parent_time = float(f"{parent_time:.6f}")
    child_time = float(f"{child_time:.6f}")
    difference = child_time - parent_time
    relative = difference / parent_time * 100.0 if parent_time else 0.0
    output_sha = digest(f"{name}/{size}/parent-child".encode("utf-8"))
    return (
        f"| {name} | {size} | {parent_time:.6f} | {child_time:.6f} | "
        f"{difference:.6f} | {relative:+.2f}% | `{output_sha}` | `{output_sha}` |"
    )


def make_synthetic_workload_text(
    root: Path,
    parent: Path,
    child: Path,
    *,
    times: dict[str, tuple[float, float]] | None = None,
    template: str | None = None,
) -> str:
    times = times or {}
    child_seed = (child / "frozen.clif").read_bytes()
    parent_seed = (parent / "frozen.clif").read_bytes()
    child_seed_path = synthetic_record_path(child / "frozen.clif", root)
    parent_seed_path = synthetic_record_path(parent / "frozen.clif", root)
    child_stdlib_path = synthetic_record_path(tier_root(child) / "stdlib" / "lib", root)
    parent_stdlib_path = synthetic_record_path(tier_root(parent) / "stdlib" / "lib", root)
    child_collections_path = synthetic_record_path(tier_root(child) / "collections" / "lib", root)
    parent_collections_path = synthetic_record_path(tier_root(parent) / "collections" / "lib", root)
    child_workloads_path = synthetic_record_path(tier_root(child) / "benchmarks" / "workloads", root)
    parent_workloads_path = synthetic_record_path(tier_root(parent) / "benchmarks" / "workloads", root)
    lines = [
        "## Workloads",
        "",
        "## Conditions",
        "",
        "| item | value |",
        "|---|---|",
    ]
    conditions = [
        ("host", "scratch-host"),
        ("cpu", "scratch-cpu"),
        ("cores", "1"),
        ("kernel", "scratch-kernel"),
        ("distro", "scratch-distro"),
        ("gcc", "scratch-gcc"),
        ("clang", "scratch-clang"),
        ("rustc", "scratch-rustc"),
        ("python", "3"),
        ("seed", f"`{child_seed_path}` ({len(child_seed)} bytes, sha256 `{digest(child_seed)}`)"),
        ("assembler", "`assembler/target/release/talma_assembler`"),
        ("stdlib root", f"`{child_stdlib_path}`"),
        ("stdlib tree sha256", f"`{stdlib_tree_sha256(child)}`"),
        ("collections root", f"`{child_collections_path}`"),
        ("collections tree sha256", f"`{collections_tree_sha256(child)}`"),
        ("compiler build", "`assembler/target/release/talma_assembler <seed> child.o; cc -o child_compiler child.o`"),
        ("timed trials", "N=9, after one warm-up; every trial and min/median/max/population variance are reported"),
        ("warm-up", "1"),
        ("C flags", "`gcc -O0`, `gcc -O2`"),
        ("clang flags", "`clang -O2`"),
        ("Rust flags", "`-O`"),
        ("benchmark run cap", "32 GB vmem"),
        ("compile cap", "4 GB vmem"),
        ("benchmark time cap", "60 s per process"),
        ("timing instrument", "`python3 time.perf_counter` with a 60 s watchdog"),
        ("quiet check", "machine quiet at start"),
        ("host loadavg", "0.00 0.00 0.00 1/1 1"),
        ("cpu frequency", "1000.000 MHz"),
        ("instrument floor", "0.001000 s (empty C process, best of 9)"),
        ("peak RSS instrument", "separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB)"),
        ("output equality", "raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing"),
        ("workload root", f"`{child_workloads_path}`"),
        ("parent seed", f"`{parent_seed_path}` ({len(parent_seed)} bytes, sha256 `{digest(parent_seed)}`)"),
        ("parent assembler", "`parent/assembler/target/release/talma_assembler`"),
        ("parent stdlib root", f"`{parent_stdlib_path}`"),
        ("parent stdlib tree sha256", f"`{stdlib_tree_sha256(parent)}`"),
        ("parent collections root", f"`{parent_collections_path}`"),
        ("parent collections tree sha256", f"`{collections_tree_sha256(parent)}`"),
        ("parent workload root", f"`{parent_workloads_path}`"),
    ]
    lines += [f"| {name} | {value} |" for name, value in conditions]
    lines += [
        "",
        "## Source identity",
        "",
        "| workload | side | source | sha256 |",
        "|---|---|---|---|",
    ]
    for name in WORKLOAD_SIZES:
        for side, tier in (("parent", parent), ("child", child)):
            source = tier_root(tier) / "benchmarks" / "workloads" / name / f"{name}.talma"
            lines.append(
                f"| {name} | {side} | `{synthetic_record_path(source, root)}` | `{digest(source.read_bytes())}` |"
            )
    lines += [
        "",
        "## Timed trials",
        "",
        "| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |",
        "|---|---:|---|---|---:|---:|---:|---:|",
        synthetic_workload_trial("empty-process floor", "control", "control", 0.001),
    ]
    for name, sizes in WORKLOAD_SIZES.items():
        parent_time, child_time = times.get(name, (2.0, 1.0))
        for size in sizes:
            for implementation in ("talma", "talma-parent", "c0", "c2", "clang", "rust"):
                value = (
                    child_time if implementation == "talma"
                    else parent_time if implementation == "talma-parent"
                    else 0.75
                )
                lines.append(synthetic_workload_trial(name, str(size), implementation, value))
    lines += [
        "",
        "## Recognizer fires",
        "",
        "| " + " | ".join(RECOGNIZER_FIRES_HEADER) + " |",
        "|---|" + "---:|" * (len(RECOGNIZER_FIRES_HEADER) - 1),
    ]
    for name in WORKLOAD_SIZES:
        lines.append(
            f"| {name} | " + " | ".join("0" for _ in RECOGNIZER_FIRES_HEADER[1:]) + " |"
        )
    lines += [
        "",
        "## Binary sizes",
        "",
        "| " + " | ".join(WORKLOAD_BINARY_SIZES_HEADER) + " |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name in WORKLOAD_SIZES:
        lines.append(f"| {name} | 1000 | 900 | -100 | 1100 | 950 | -150 |")
    lines += [
        "",
        "## Parent-versus-child",
        "",
        "| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |",
        "|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for name, sizes in WORKLOAD_SIZES.items():
        parent_time, child_time = times.get(name, (2.0, 1.0))
        for size in sizes:
            lines.append(synthetic_workload_delta_row(name, size, parent_time, child_time))
    lines += [
        "",
        "## Peak RSS",
        "",
        "| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, sizes in WORKLOAD_SIZES.items():
        lines.append(f"| {name} | {sizes[-1]} | 100 | 101 | 102 | 103 | 105 | 104 |")
    lines += [
        "",
        "## Safe peers",
        "",
        "## Safe peer conditions",
        "",
        "| item | value |",
        "|---|---|",
        f"| collections root | `{child_collections_path}` |",
        f"| collections tree sha256 | `{collections_tree_sha256(child)}` |",
        f"| safe Talma include roots | `-I {child_stdlib_path} -I {child_collections_path}` |",
        "| safe Rust flags | `-O` |",
        "| safe output equality | raw stdout of talma-safe, rust-safe, talma, talma-parent, c0, c2, clang, and rust compared with `cmp` before timing (eight-way byte-equal) |",
        "| profile contract | raw profile = raw unchecked kernels is the compiler diagnostic; safe profile = safe idiomatic Talma and safe idiomatic Rust with C peers unchanged is the product target; safety tax = safe/raw median ratios |",
        "",
        "## Safe source identity",
        "",
        "| workload | language | source | sha256 |",
        "|---|---|---|---|",
    ]
    for name in WORKLOAD_SIZES:
        safe_dir = tier_root(child) / "benchmarks" / "workloads" / name / "safe"
        c_source = tier_root(child) / "benchmarks" / "workloads" / name / f"{name}.c"
        for language, source in (
            ("talma-safe", safe_dir / f"{name}.talma"),
            ("rust-safe", safe_dir / f"{name}.rs"),
            ("c-shared", c_source),
        ):
            if not source.is_file():
                raise ParentError(f"synthetic safe source is missing: {source}")
            lines.append(
                f"| {name} | {language} | `{synthetic_record_path(source, root)}` | `{digest(source.read_bytes())}` |"
            )
    lines += [
        "",
        "## Safe at a glance",
        "",
        "| " + " | ".join(SAFE_AT_A_GLANCE_HEADER) + " |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for name, sizes in WORKLOAD_SIZES.items():
        parent_time, child_time = times.get(name, (2.0, 1.0))
        st, sr = child_time, 0.75
        c2 = cl = 0.75
        rawt = child_time
        rawr = 0.75
        lines.append(
            f"| {name} | {sizes[-1]} ({sizes[-1]}) | {st:.6f} | {sr:.6f} | {c2:.6f} | "
            f"{cl:.6f} | {st/c2:.2f}x | {st/cl:.2f}x | {st/sr:.2f}x | {st/rawt:.2f}x | "
            f"{sr/rawr:.2f}x | byte-equal (`cmp` exit 0) |"
        )
    lines += [
        "",
        "## Safe results per workload",
        "",
    ]
    for name, sizes in WORKLOAD_SIZES.items():
        parent_time, child_time = times.get(name, (2.0, 1.0))
        st, sr = child_time, 0.75
        lines += [
            f"### {name}",
            "",
            "| " + " | ".join(SAFE_RESULTS_HEADER) + " |",
            "|--:|" + "--:|" * (len(SAFE_RESULTS_HEADER) - 1),
        ]
        for size in sizes:
            rawt = child_time
            c2 = cl = 0.75
            rawr = 0.75
            lines.append(
                f"| {size} | {st:.6f} | {st:.6f} | {st:.6f} | 0.000e+00 | "
                f"{sr:.6f} | {sr:.6f} | {sr:.6f} | 0.000e+00 | "
                f"{st/c2:.2f}x | {st/cl:.2f}x | {st/sr:.2f}x | {st/rawt:.2f}x | {sr/rawr:.2f}x |"
            )
        lines.append("")
    lines += [
        "## Safe timed trials",
        "",
        "| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |",
        "|---|---:|---|---|---:|---:|---:|---:|",
    ]
    for name, sizes in WORKLOAD_SIZES.items():
        parent_time, child_time = times.get(name, (2.0, 1.0))
        for size in sizes:
            lines.append(synthetic_workload_trial(name, str(size), "talma-safe", child_time))
            lines.append(synthetic_workload_trial(name, str(size), "rust-safe", 0.75))
    lines += [
        "",
        "## Safe peak RSS",
        "",
        "| " + " | ".join(SAFE_PEAK_RSS_HEADER) + " |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, sizes in WORKLOAD_SIZES.items():
        lines.append(f"| {name} | {sizes[-1]} | 100 | 101 | 102 | 103 | 105 | 106 | 104 |")
    lines += [
        "",
        "## Safe recognizer fires",
        "",
        "| " + " | ".join(RECOGNIZER_FIRES_HEADER) + " |",
        "|---|" + "---:|" * (len(RECOGNIZER_FIRES_HEADER) - 1),
    ]
    for name in WORKLOAD_SIZES:
        lines.append(
            f"| {name} | " + " | ".join("1" if index == 0 else "0" for index in range(len(RECOGNIZER_FIRES_HEADER) - 1)) + " |"
        )
    lines.append("")
    body = "\n".join(lines)
    template = without_maintenance_section(
        template or (ROOT / "BENCHMARKS.md").read_text(encoding="utf-8")
    )
    start = "<!-- benchmark-section:workloads -->"
    end = "<!-- endbenchmark-section:workloads -->"
    if template.count(start) != 1 or template.count(end) != 1:
        raise ParentError("synthetic workload template markers must occur once")
    before, rest = template.split(start, 1)
    _, after = rest.split(end, 1)
    return before + start + "\n" + body + "\n" + end + after


def make_scratch_benchmark_case(parent: Path, child: Path, parent_commit: str, *, assembler_only: bool = False):
    root = SCRATCH / "benchmark-record-root"
    if root.exists():
        shutil.rmtree(root)
    parent_current = copy_tier_tree(parent, root / "parent")
    # Synthetic records start from the materialized parent baseline.  The real
    # child may contain unrelated tier changes that are not synthetic mutations.
    child_current = copy_tier_tree(parent, root)
    if assembler_only:
        for relative, mutation in (
            ("Cargo.toml", b"\n# scratch assembler manifest change\n"),
            ("src/main.rs", b"\n// scratch assembler source change\n"),
        ):
            path = root / "assembler" / relative
            path.write_bytes(path.read_bytes() + mutation)
        changed_sources = "assembler/Cargo.toml, assembler/src/main.rs"
    else:
        source = child_current / "src" / "compiler.talma"
        source.write_bytes(source.read_bytes() + b"\n; scratch benchmark record source change\n")
        seed = child_current / "frozen.clif"
        seed.write_bytes(seed.read_bytes() + b"\n")
        changed_sources = "current/src/compiler.talma"
    seed = child_current / "frozen.clif"
    parent_seed = (parent_current / "frozen.clif").read_bytes()
    child_seed = seed.read_bytes()
    parent_row = ledger_row_values(
        "parent", parent_commit, len(parent_seed), digest(parent_seed)
    )
    child_row = ledger_row_values(
        "child", "parent", len(child_seed), digest(child_seed)
    )
    child_row[4] = changed_sources
    child_row[5] = "immediate-parent record; no timing run"
    (root / "TIERS.md").write_text(ledger_text([parent_row, child_row]), encoding="utf-8")
    valid = make_synthetic_benchmark_text(root, parent_current, child_current)
    (root / "BENCHMARKS.md").write_text(valid, encoding="utf-8")
    return root, parent_current, child_current, valid


def make_scratch_runtime_case(
    parent: Path,
    child: Path,
    parent_commit: str,
    *,
    kind: str = "stdlib",
    times: dict[str, tuple[float, float]] | None = None,
):
    root = SCRATCH / f"runtime-{kind}-record-root"
    if root.exists():
        shutil.rmtree(root)
    parent_current = copy_tier_tree(parent, root / "parent")
    # Keep the scratch child on the same baseline as its scratch parent.
    child_current = copy_tier_tree(parent, root)
    child_root = tier_root(child_current)
    if kind == "stdlib":
        path = child_root / "stdlib" / "lib" / "std" / "args.talma"
        path.write_bytes(path.read_bytes() + b"\n; scratch runtime identity change\n")
        changed_sources = "stdlib/lib/std/args.talma"
    elif kind == "collections":
        path = child_root / "collections" / "lib" / "std" / "array.talma"
        path.write_bytes(path.read_bytes() + b"\n; scratch collections identity change\n")
        changed_sources = "collections/lib/std/array.talma"
    elif kind == "workload-talma":
        path = child_root / "benchmarks" / "workloads" / "dir_walk" / "dir_walk.talma"
        path.write_bytes(path.read_bytes() + b"\n; scratch workload identity change\n")
        changed_sources = "benchmarks/workloads/dir_walk/dir_walk.talma"
    elif kind == "workload-peer":
        path = child_root / "benchmarks" / "workloads" / "literal_search" / "literal_search.c"
        path.write_bytes(path.read_bytes() + b"\n/* scratch workload peer identity change */\n")
        changed_sources = "benchmarks/workloads/literal_search/literal_search.c"
    elif kind == "combined":
        source = child_current / "src" / "compiler.talma"
        source.write_bytes(source.read_bytes() + b"\n; scratch combined compiler change\n")
        path = child_root / "stdlib" / "lib" / "std" / "args.talma"
        path.write_bytes(path.read_bytes() + b"\n; scratch combined runtime change\n")
        changed_sources = "current/src/compiler.talma, stdlib/lib/std/args.talma"
    else:
        raise ParentError(f"unknown runtime scratch case: {kind}")

    parent_seed = (parent_current / "frozen.clif").read_bytes()
    child_seed = (child_current / "frozen.clif").read_bytes()
    parent_row = ledger_row_values(
        "parent", parent_commit, len(parent_seed), digest(parent_seed)
    )
    child_row = ledger_row_values(
        "child", "parent", len(child_seed), digest(child_seed)
    )
    child_row[4] = changed_sources
    child_row[5] = "immediate-parent record; no timing run"
    (root / "TIERS.md").write_text(ledger_text([parent_row, child_row]), encoding="utf-8")
    template = (
        make_synthetic_benchmark_text(root, parent_current, child_current)
        if kind == "combined"
        else (ROOT / "BENCHMARKS.md").read_text(encoding="utf-8")
    )
    valid = make_synthetic_workload_text(
        root, parent_current, child_current, times=times, template=template
    )
    (root / "BENCHMARKS.md").write_text(valid, encoding="utf-8")
    return root, parent_current, child_current, valid, changed_sources


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if text.count(old) != 1:
        raise ParentError(f"could not construct benchmark fault mutation: {label}")
    return text.replace(old, new, 1)


def replace_workload_once(text: str, old: str, new: str, label: str) -> str:
    body = workload_record_body(text)
    changed = replace_once(body, old, new, label)
    start = "<!-- benchmark-section:workloads -->"
    end = "<!-- endbenchmark-section:workloads -->"
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    return before + start + changed + end + after


def replace_compiler_once(text: str, old: str, new: str, label: str) -> str:
    body = compiler_record_body(text)
    changed = replace_once(body, old, new, label)
    start = "<!-- benchmark-section:compiler -->"
    end = "<!-- endbenchmark-section:compiler -->"
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    return before + start + changed + end + after


def behavior_malformed_safe_record_arm() -> None:
    root = SCRATCH / "behavior-safe-record-root"
    if root.exists():
        shutil.rmtree(root)
    current = ROOT / "current"
    parent_current = copy_tier_tree(current, root / "parent")
    child_current = copy_tier_tree(current, root)
    seed = (child_current / "frozen.clif").read_bytes()
    parent_row = ledger_row_values("parent", "base", len(seed), digest(seed))
    child_row = ledger_row_values("child", "parent", len(seed), digest(seed))
    child_row[4] = "none"
    child_row[5] = "synthetic safe record arm"
    (root / "TIERS.md").write_text(ledger_text([parent_row, child_row]), encoding="utf-8")
    valid = make_synthetic_workload_text(root, parent_current, child_current)
    (root / "BENCHMARKS.md").write_text(valid, encoding="utf-8")
    validate_workload_record(parent_current, child_current, root)
    condition = next(
        line for line in workload_record_body(valid).splitlines()
        if line.startswith("| safe Rust flags |")
    )
    malformed = replace_workload_once(
        valid, condition + "\n", "", "behavior safe Rust flags condition"
    )
    (root / "BENCHMARKS.md").write_text(malformed, encoding="utf-8")
    try:
        validate_workload_record(parent_current, child_current, root)
    except (ParentError, StructuralError) as exc:
        if "missing safe peer condition" not in str(exc):
            raise ParentError(f"behavior safe record fault rejected for wrong reason: {exc}") from exc
        print("behavior parent gate: malformed safe record rejected")
        return
    raise ParentError("behavior malformed safe record was accepted")


def check_benchmark_fault(parent: Path, child: Path, parent_commit: str) -> int:
    root, parent_current, child_current, valid = make_scratch_benchmark_case(parent, child, parent_commit)
    check_benchmark(parent_current, child_current, same=False, root=root)
    print("compiler benchmark record positive: distinct child/parent assembler paths accepted")
    alternate_parent = make_synthetic_benchmark_text(
        root, parent_current, child_current, parent_path_prefix="/tmp/other-run/parent"
    )
    (root / "BENCHMARKS.md").write_text(alternate_parent, encoding="utf-8")
    check_benchmark(parent_current, child_current, same=False, root=root)
    print("compiler benchmark record positive: alternate parent materialization path accepted")
    growth = make_synthetic_benchmark_text(
        root, parent_current, child_current, child_time=3.0, parent_time=2.0
    )
    (root / "BENCHMARKS.md").write_text(growth, encoding="utf-8")
    check_benchmark(parent_current, child_current, same=False, root=root)
    print("compiler benchmark record positive: own-source self-compile growth accepted as recorded cost")
    controlled_wall_growth = make_synthetic_benchmark_text(
        root, parent_current, child_current,
        controlled_child_time=3.0, controlled_parent_time=2.0,
    )
    (root / "BENCHMARKS.md").write_text(controlled_wall_growth, encoding="utf-8")
    check_benchmark(parent_current, child_current, same=False, root=root)
    print("compiler benchmark record positive: controlled-input wall median growth accepted as recorded cost")
    scaling_wall_growth = make_synthetic_benchmark_text(
        root, parent_current, child_current,
        scaling_times={"single M=500": (3.0, 2.0)},
    )
    (root / "BENCHMARKS.md").write_text(scaling_wall_growth, encoding="utf-8")
    check_benchmark(parent_current, child_current, same=False, root=root)
    print("compiler benchmark record positive: scaling fixture wall median growth accepted as recorded cost")
    equal_ir = make_synthetic_benchmark_text(root, parent_current, child_current)
    (root / "BENCHMARKS.md").write_text(equal_ir, encoding="utf-8")
    check_benchmark(parent_current, child_current, same=False, root=root)
    print("compiler benchmark record positive: engine Ir equality accepted")
    allowance_ir = make_synthetic_benchmark_text(
        root, parent_current, child_current,
        engine_ir={"controlled-input self-compile": (1_000_000, 1_001_000)},
    )
    (root / "BENCHMARKS.md").write_text(allowance_ir, encoding="utf-8")
    check_benchmark(parent_current, child_current, same=False, root=root)
    print("compiler benchmark record positive: engine Ir at +0.10% allowance accepted")
    child_seed = (child_current / "frozen.clif").read_bytes()
    child_seed_sha = digest(child_seed)
    child_source_sha = digest((child_current / "src" / "compiler.talma").read_bytes())
    compiler_body = compiler_record_body(valid)
    child_trial = next(
        line for line in compiler_body.splitlines()
        if line.startswith("| self-compile | child |")
    )
    short_trial = child_trial.replace(", 1.000000", "", 1)
    if short_trial == child_trial:
        raise ParentError("could not construct benchmark fault mutation: missing trial")
    parent_source_row = next(line for line in compiler_body.splitlines() if line.startswith("| parent source |"))
    child_assembler_row = next(line for line in compiler_body.splitlines() if line.startswith("| assembler |"))
    parent_assembler_row = next(line for line in compiler_body.splitlines() if line.startswith("| parent assembler |"))
    controlled_input_row = next(line for line in compiler_body.splitlines() if line.startswith("| controlled input |"))
    text_instrument_row = next(line for line in compiler_body.splitlines() if line.startswith("| compiler .text instrument |"))
    delta_row = synthetic_delta_row(2.0, 1.0)
    controlled_delta_row = synthetic_delta_row(
        2.0, 1.0, "controlled-input self-compile median wall time (s)"
    )
    controlled_child_trial = synthetic_trial("controlled-input self-compile", "child", 1.0)
    parent_prose = next(line for line in compiler_body.splitlines() if line.startswith("Parent seed `"))
    parent_seed_size = len((parent_current / "frozen.clif").read_bytes())
    source_parent_bytes = compiler_source_bytes(parent_current)
    source_child_bytes = compiler_source_bytes(child_current)
    rss_row = synthetic_int_delta_row(100000, 101000, "self-compile peak RSS (KiB)")
    source_row = synthetic_int_delta_row(source_parent_bytes, source_child_bytes, "own-source compiler source bytes")
    clif_row = synthetic_int_delta_row(parent_seed_size, len(child_seed), "own-source CLIF bytes")
    text_row = synthetic_int_delta_row(300000, 305000, "compiler .text bytes")
    missing_scaling_trial = synthetic_trial("single M=500", "child", 1.0)
    bad_text_int = text_row.replace("| 305000 |", "| 305000.5 |", 1)
    bad_text_delta = text_row.replace("| 5000 |", "| 5001 |", 1)
    if bad_text_int == text_row or bad_text_delta == text_row:
        raise ParentError("could not construct benchmark fault mutation: compiler .text bytes")
    engine_body = record_section(compiler_body, "Engine instruction counts")
    engine_controlled_row = next(
        line for line in engine_body.splitlines()
        if line.startswith("| controlled-input self-compile |")
    )
    engine_single_250_row = next(
        line for line in engine_body.splitlines()
        if line.startswith("| single M=250 |")
    )
    engine_instrument_row = next(
        line for line in compiler_body.splitlines()
        if line.startswith("| engine gate instrument |")
    )
    engine_allowance_row = next(
        line for line in compiler_body.splitlines()
        if line.startswith("| engine allowance (percent) |")
    )
    single_250_hash = digest(b"engine/single M=250")
    bad_delta_engine_row = engine_controlled_row.replace("| 0 | +0.0000% |", "| 1 | +0.0000% |", 1)
    bad_relative_engine_row = engine_controlled_row.replace("+0.0000%", "+0.1000%", 1)
    if bad_delta_engine_row == engine_controlled_row or bad_relative_engine_row == engine_controlled_row:
        raise ParentError("could not construct benchmark fault mutation: engine Ir arithmetic")
    mismatch_hash_engine_row = synthetic_engine_row(
        "single M=250", 1_000_000, 1_000_000, single_250_hash, "0" * 64
    )
    wrong_seed_hash_engine_row = synthetic_engine_row(
        "controlled-input self-compile",
        1_000_000,
        1_000_000,
        digest(b"engine/not-the-seed"),
        digest(b"engine/not-the-seed"),
    )
    duplicate_engine_row = engine_controlled_row + "\n" + engine_controlled_row
    unexpected_engine_row = engine_controlled_row + "\n" + synthetic_engine_row(
        "single M=2000",
        1_000_000,
        1_000_000,
        digest(b"engine/single M=2000"),
        digest(b"engine/single M=2000"),
    )
    cases = [
        (
            "missing engine instruction counts section",
            replace_compiler_once(
                valid,
                "## Engine instruction counts",
                "## Missing engine instruction counts",
                "engine section",
            ),
            "Engine instruction counts",
        ),
        (
            "missing engine instruction counts table",
            replace_compiler_once(
                valid,
                "## Engine instruction counts\n" + engine_body,
                "## Engine instruction counts\n\n",
                "engine table",
            ),
            "benchmark table is missing: measurement | parent total Ir",
        ),
        (
            "missing controlled-input Ir row",
            replace_compiler_once(
                valid, engine_controlled_row + "\n", "", "engine controlled row"
            ),
            "engine instruction count rows are incomplete",
        ),
        (
            "missing scaling-fixture Ir row",
            replace_compiler_once(
                valid, engine_single_250_row + "\n", "", "engine scaling row"
            ),
            "engine instruction count rows are incomplete",
        ),
        (
            "duplicate Ir row",
            replace_compiler_once(
                valid, engine_controlled_row, duplicate_engine_row, "duplicate engine row"
            ),
            "duplicate engine instruction count row",
        ),
        (
            "unexpected Ir row",
            replace_compiler_once(
                valid, engine_controlled_row, unexpected_engine_row, "unexpected engine row"
            ),
            "unexpected engine instruction count row",
        ),
        (
            "delta Ir arithmetic mismatch",
            replace_compiler_once(
                valid, engine_controlled_row, bad_delta_engine_row, "engine delta arithmetic"
            ),
            "engine Ir delta arithmetic mismatch",
        ),
        (
            "relative percent arithmetic mismatch",
            replace_compiler_once(
                valid, engine_controlled_row, bad_relative_engine_row, "engine relative arithmetic"
            ),
            "engine Ir relative arithmetic mismatch",
        ),
        (
            "controlled-input Ir child above +0.10%",
            make_synthetic_benchmark_text(
                root, parent_current, child_current,
                controlled_child_time=2.0, controlled_parent_time=2.0,
                engine_ir={"controlled-input self-compile": (1_000_000, 1_001_001)},
            ),
            "engine Ir regression",
        ),
        (
            "scaling fixture Ir child above +0.10%",
            make_synthetic_benchmark_text(
                root, parent_current, child_current,
                scaling_times={"single M=500": (1.2, 1.2)},
                engine_ir={"single M=500": (1_000_000, 1_001_001)},
            ),
            "engine Ir regression",
        ),
        (
            "Ir above allowance with child wall median below parent",
            make_synthetic_benchmark_text(
                root, parent_current, child_current,
                controlled_child_time=1.0, controlled_parent_time=2.0,
                engine_ir={"controlled-input self-compile": (1_000_000, 1_001_001)},
            ),
            "engine Ir regression",
        ),
        (
            "non-positive parent Ir",
            make_synthetic_benchmark_text(
                root, parent_current, child_current,
                engine_ir={"controlled-input self-compile": (0, 1_000_000)},
            ),
            "parent total Ir controlled-input self-compile must be positive",
        ),
        (
            "non-positive child Ir",
            make_synthetic_benchmark_text(
                root, parent_current, child_current,
                engine_ir={"single M=250": (1_000_000, 0)},
            ),
            "child total Ir single M=250 must be positive",
        ),
        (
            "missing engine gate instrument condition",
            replace_compiler_once(
                valid, engine_instrument_row + "\n", "", "engine gate instrument condition"
            ),
            "missing condition: engine gate instrument",
        ),
        (
            "missing engine allowance condition",
            replace_compiler_once(
                valid, engine_allowance_row + "\n", "", "engine allowance condition"
            ),
            "missing condition: engine allowance (percent)",
        ),
        (
            "non-0.10 engine allowance",
            replace_compiler_once(
                valid,
                engine_allowance_row,
                "| engine allowance (percent) | 0.11 |",
                "engine allowance value",
            ),
            "engine allowance (percent) must be 0.10",
        ),
        (
            "parent/child output sha256 mismatch",
            replace_compiler_once(
                valid, engine_single_250_row, mismatch_hash_engine_row, "engine output hash mismatch"
            ),
            "engine Ir parent/child output sha256 mismatch",
        ),
        (
            "controlled-input output sha256 differs from seed",
            replace_compiler_once(
                valid, engine_controlled_row, wrong_seed_hash_engine_row, "engine seed hash mismatch"
            ),
            "controlled-input self-compile output sha256 does not match the child seed",
        ),
        (
            "stale child seed sha256",
            replace_compiler_once(
                valid,
                f"| seed sha256 | `{child_seed_sha}` |",
                f"| seed sha256 | `{'0' * 64}` |",
                "child seed sha256",
            ),
            "child seed sha256",
        ),
        (
            "stale child source sha256",
            replace_compiler_once(
                valid,
                f"| source sha256 | `{child_source_sha}` |",
                f"| source sha256 | `{'0' * 64}` |",
                "child source sha256",
            ),
            "child source sha256",
        ),
        (
            "missing trial",
            replace_compiler_once(valid, child_trial, short_trial, "missing trial"),
            "exactly nine numeric trials",
        ),
        (
            "wrong trial variance",
            replace_compiler_once(valid, child_trial, child_trial.replace("0.000e+00", "1.000e+00", 1), "trial variance"),
            "population variance",
        ),
        (
            "missing parent condition",
            replace_compiler_once(valid, parent_source_row + "\n", "", "parent source condition"),
            "missing condition: parent source",
        ),
        (
            "missing parent assembler condition",
            replace_compiler_once(valid, parent_assembler_row + "\n", "", "parent assembler condition"),
            "missing condition: parent assembler",
        ),
        (
            "empty child assembler path",
            replace_compiler_once(valid, child_assembler_row, "| assembler | `` |", "empty child assembler"),
            "child assembler path is empty",
        ),
        (
            "malformed parent assembler path",
            replace_compiler_once(valid, parent_assembler_row, "| parent assembler | not-an-assembler |", "malformed parent assembler"),
            "parent assembler path",
        ),
        (
            "missing delta row",
            replace_compiler_once(valid, delta_row + "\n", "", "delta row"),
            "self-compile median wall time row",
        ),
        (
            "missing parent data",
            replace_compiler_once(valid, parent_prose, "Parent seed data omitted.", "parent data"),
            "parent seed size/sha256 data is missing",
        ),
        (
            "stale parent seed size",
            replace_compiler_once(
                valid,
                f"({parent_seed_size} bytes, sha256",
                f"({parent_seed_size + 1} bytes, sha256",
                "parent seed size",
            ),
            "recorded parent seed size or sha256 does not match the parent ledger row",
        ),
        (
            "missing canonical scaling row",
            replace_compiler_once(valid, missing_scaling_trial + "\n", "", "canonical scaling trial"),
            "timed trials missing canonical scaling row: single M=500/child",
        ),
        (
            "missing controlled-input trial row",
            replace_compiler_once(valid, controlled_child_trial + "\n", "", "controlled-input trial"),
            "timed trials missing required row: controlled-input self-compile/child",
        ),
        (
            "missing controlled-input delta row",
            replace_compiler_once(valid, controlled_delta_row + "\n", "", "controlled-input delta row"),
            "controlled-input self-compile median wall time row",
        ),
        (
            "missing peak RSS delta row",
            replace_compiler_once(valid, rss_row + "\n", "", "peak RSS delta row"),
            "parent/child delta missing required row: self-compile peak RSS (KiB)",
        ),
        (
            "missing source bytes delta row",
            replace_compiler_once(valid, source_row + "\n", "", "source bytes delta row"),
            "parent/child delta missing required row: own-source compiler source bytes",
        ),
        (
            "missing CLIF bytes delta row",
            replace_compiler_once(valid, clif_row + "\n", "", "CLIF bytes delta row"),
            "parent/child delta missing required row: own-source CLIF bytes",
        ),
        (
            "missing compiler .text bytes delta row",
            replace_compiler_once(valid, text_row + "\n", "", "compiler .text bytes delta row"),
            "parent/child delta missing required row: compiler .text bytes",
        ),
        (
            "mismatched source bytes",
            make_synthetic_benchmark_text(
                root, parent_current, child_current,
                source_bytes_child=source_child_bytes + 1,
            ),
            "own-source compiler source bytes child",
        ),
        (
            "mismatched CLIF bytes",
            make_synthetic_benchmark_text(
                root, parent_current, child_current,
                clif_bytes_child=len(child_seed) + 1,
            ),
            "own-source CLIF bytes child",
        ),
        (
            "non-integer compiler .text bytes",
            replace_compiler_once(valid, text_row, bad_text_int, "non-integer compiler .text bytes"),
            "compiler .text bytes is not an integer",
        ),
        (
            "arithmetic-mismatched compiler .text bytes",
            replace_compiler_once(valid, text_row, bad_text_delta, "arithmetic-mismatched compiler .text bytes"),
            "compiler .text bytes arithmetic mismatch",
        ),
        (
            "missing controlled input condition",
            replace_compiler_once(valid, controlled_input_row + "\n", "", "controlled input condition"),
            "missing condition: controlled input",
        ),
        (
            "missing compiler .text instrument condition",
            replace_compiler_once(valid, text_instrument_row + "\n", "", "compiler .text instrument condition"),
            "missing condition: compiler .text instrument",
        ),
    ]
    faults = 0
    for label, text, needle in cases:
        (root / "BENCHMARKS.md").write_text(text, encoding="utf-8")
        try:
            check_benchmark(parent_current, child_current, same=False, root=root)
        except (ParentError, StructuralError) as exc:
            if needle not in str(exc):
                raise ParentError(f"benchmark fault {label} failed for the wrong reason: {exc}") from exc
            print(f"compiler benchmark record fault: {label} rejected: {exc}")
            faults += 1
        else:
            raise ParentError(f"benchmark record fault was accepted: {label}")
    return faults


def check_assembler_benchmark_fault(parent: Path, child: Path, parent_commit: str) -> int:
    root, parent_current, child_current, _ = make_scratch_benchmark_case(
        parent, child, parent_commit, assembler_only=True
    )
    check_benchmark(parent_current, child_current, root=root)
    print("compiler benchmark record positive: assembler-only change with listed record accepted")
    original_rows = ledger_rows((root / "TIERS.md").read_text(encoding="utf-8"))
    cases = (
        ("missing assembler paths in ledger", "none", "differ from the parent comparison"),
        ("listed unchanged assembler file", "assembler/Cargo.lock", "lists unchanged source files as changed"),
        ("changed assembler file omitted", "assembler/Cargo.toml", "differ from the parent comparison"),
        ("unsupported assembler check-step path", "assembler/Cargo.toml, assembler/check-step.sh", "unsupported assembler path"),
    )
    faults = 0
    for label, changed_sources, needle in cases:
        rows = [row.copy() for row in original_rows]
        rows[-1][4] = changed_sources
        (root / "TIERS.md").write_text(ledger_text(rows), encoding="utf-8")
        try:
            check_benchmark(parent_current, child_current, root=root)
        except (ParentError, StructuralError) as exc:
            if needle not in str(exc):
                raise ParentError(f"assembler benchmark fault {label} failed for the wrong reason: {exc}") from exc
            print(f"compiler benchmark record fault: {label} rejected: {exc}")
            faults += 1
        else:
            raise ParentError(f"assembler benchmark fault was accepted: {label}")
    return faults


def check_runtime_arms(parent: Path, child: Path, parent_commit: str) -> int:
    baseline_root = SCRATCH / "runtime-baseline"
    if baseline_root.exists():
        shutil.rmtree(baseline_root)
    baseline_parent = copy_tier_tree(parent, baseline_root / "parent")
    baseline_child = copy_tier_tree(parent, baseline_root / "child")
    if (
        benchmark_path(baseline_parent, baseline_child) != "identity"
        or change_classes(baseline_parent, baseline_child) != (False, False)
    ):
        raise ParentError("unchanged baseline did not remain identity")
    positive()
    faults = 0
    expected_classes = {
        "stdlib": (False, True),
        "collections": (False, True),
        "workload-talma": (False, True),
        "workload-peer": (False, True),
        "combined": (True, True),
    }
    for kind, expected in expected_classes.items():
        root, parent_current, child_current, _, _ = make_scratch_runtime_case(
            parent, child, parent_commit, kind=kind
        )
        if benchmark_path(parent_current, child_current) != "immediate-parent":
            raise ParentError(f"runtime mutation {kind} did not select immediate-parent")
        if change_classes(parent_current, child_current) != expected:
            raise ParentError(f"runtime mutation {kind} selected the wrong change classes")
        if kind == "collections":
            detected = changed_source_set(parent_current, child_current)
            if detected != {"collections/lib/std/array.talma"}:
                raise ParentError(
                    f"collections scratch change not detected: {sorted(detected)}"
                )
        positive()
        check_benchmark(parent_current, child_current, root=root)
        print(f"runtime change class positive: {kind} accepted")

    collections_root, collections_parent, collections_child, _, _ = make_scratch_runtime_case(
        parent, child, parent_commit, kind="collections"
    )
    collections_ledger = (collections_root / "TIERS.md").read_text(encoding="utf-8")
    for label, changed, needle in (
        ("omitted collections path", "none", "differ from the parent comparison"),
        ("listed unchanged collections path", "collections/lib/std/buffer.talma", "lists unchanged source files as changed"),
        ("missing collections path", "collections/lib/std/missing.talma", "absent from child"),
        ("unsupported collections non-source path", "collections/lib/std/args.c", "unsupported path"),
    ):
        rows = ledger_rows(collections_ledger)
        rows[-1][4] = changed
        (collections_root / "TIERS.md").write_text(ledger_text(rows), encoding="utf-8")
        try:
            check_benchmark(collections_parent, collections_child, root=collections_root)
        except (ParentError, StructuralError) as exc:
            if needle not in str(exc):
                raise ParentError(
                    f"collections ledger fault {label} failed for the wrong reason: {exc}"
                ) from exc
            faults += 1
            print(f"collections ledger fault: {label} rejected: {exc}")
        else:
            raise ParentError(f"collections ledger fault was accepted: {label}")
    (collections_root / "TIERS.md").write_text(collections_ledger, encoding="utf-8")

    root, parent_current, child_current, _, _ = make_scratch_runtime_case(
        parent, child, parent_commit, kind="stdlib",
        times={"dir_walk": (2.0, 3.0)},
    )
    check_benchmark(parent_current, child_current, root=root)
    print("workload record positive: unchanged workload may be slower")

    root, parent_current, child_current, _, _ = make_scratch_runtime_case(
        parent, child, parent_commit, kind="workload-talma",
        times={"dir_walk": (2.0, 3.0)},
    )
    try:
        check_benchmark(parent_current, child_current, root=root)
    except ParentError as exc:
        if "strict child-below-parent" not in str(exc):
            raise
        faults += 1
        print(f"workload record fault: changed workload not faster rejected: {exc}")
    else:
        raise ParentError("changed workload without a faster child was accepted")

    root, parent_current, child_current, valid, _ = make_scratch_runtime_case(
        parent, child, parent_commit, kind="combined"
    )
    missing_compiler = replace_once(
        valid,
        compiler_record_body(valid),
        MISSING_COMPILER_RECORD_BODY,
        "combined compiler record",
    )
    (root / "BENCHMARKS.md").write_text(missing_compiler, encoding="utf-8")
    try:
        check_benchmark(parent_current, child_current, root=root)
    except (ParentError, StructuralError) as exc:
        if "Conditions" not in str(exc):
            raise
        faults += 1
        print(f"combined record fault: missing compiler record rejected: {exc}")
    else:
        raise ParentError("combined change accepted without a compiler record")

    root, parent_current, child_current, valid, _ = make_scratch_runtime_case(
        parent, child, parent_commit, kind="stdlib"
    )
    child_seed_sha = digest((child_current / "frozen.clif").read_bytes())
    parent_seed_sha = digest((parent_current / "frozen.clif").read_bytes())
    child_stdlib_sha = stdlib_tree_sha256(child_current)
    parent_stdlib_sha = stdlib_tree_sha256(parent_current)
    child_source_sha = digest(
        (tier_root(child_current) / "benchmarks" / "workloads" / "dir_walk" / "dir_walk.talma").read_bytes()
    )
    workload_lines = workload_record_body(valid).splitlines()
    parent_seed_row = next(line for line in workload_lines if line.startswith("| parent seed |"))
    child_seed_row = next(line for line in workload_lines if line.startswith("| seed |"))
    parent_source_row = next(line for line in workload_lines if line.startswith("| dir_walk | parent |"))
    child_source_row = next(line for line in workload_lines if line.startswith("| dir_walk | child |"))
    child_stdlib_row = next(line for line in workload_lines if line.startswith("| stdlib tree sha256 |"))
    parent_stdlib_row = next(line for line in workload_lines if line.startswith("| parent stdlib tree sha256 |"))
    trial_row = synthetic_workload_trial("dir_walk", "1024", "talma-parent", 2.0)
    clang_trial_row = synthetic_workload_trial("dir_walk", "1024", "clang", 0.75)
    clang_condition_row = next(line for line in workload_lines if line.startswith("| clang |"))
    recognizer_row = "| dir_walk | 0 | 0 | 0 | 0 | 0 | 0 |"
    malformed_recognizer_row = "| dir_walk | -1 | 0 | 0 | 0 | 0 | 0 |"
    short_trial = trial_row.replace(", 2.000000", "", 1)
    wrong_stat = trial_row.replace("0.000e+00", "1.000e+00", 1)
    unknown_trial = trial_row.replace("dir_walk", "unknown", 1)
    delta_row = synthetic_workload_delta_row("literal_search", 16_000_000, 2.0, 1.0)
    output_sha = digest(b"literal_search/16000000/parent-child")
    old_hashes = f"`{output_sha}` | `{output_sha}` |"
    new_hashes = f"`{output_sha}` | `{'0' * 64}` |"
    cases = [
        ("missing parent section", replace_workload_once(valid, "## Source identity", "## Missing source identity", "parent section"), "Source identity"),
        ("missing parent condition", replace_workload_once(valid, parent_seed_row + "\n", "", "parent seed condition"), "missing workload condition: parent seed"),
        ("missing clang condition", replace_workload_once(valid, clang_condition_row + "\n", "", "clang condition"), "missing workload condition: clang"),
        ("missing clang trial row", replace_workload_once(valid, clang_trial_row + "\n", "", "clang trial row"), "workload timed trials must contain five workloads"),
        ("malformed recognizer row", replace_workload_once(valid, recognizer_row, malformed_recognizer_row, "recognizer row"), "recognizer fires count"),
        ("missing source row", replace_workload_once(valid, parent_source_row + "\n", "", "parent source row"), "workload source identity rows are incomplete"),
        ("output hash mismatch", replace_workload_once(valid, delta_row, delta_row.replace(old_hashes, new_hashes), "output hashes"), "output sha256 mismatch"),
        ("parent median mismatch", replace_workload_once(valid, delta_row, delta_row.replace("| 2.000000 | 1.000000 |", "| 3.000000 | 1.000000 |", 1), "parent median"), "parent median"),
        ("delta arithmetic mismatch", replace_workload_once(valid, delta_row, delta_row.replace("| -1.000000 |", "| 0.000000 |", 1), "delta"), "delta arithmetic"),
        ("relative arithmetic mismatch", replace_workload_once(valid, delta_row, delta_row.replace("-50.00%", "-49.00%", 1), "relative"), "relative arithmetic"),
        ("missing trial row", replace_workload_once(valid, trial_row + "\n", "", "trial row"), "workload timed trials must contain five workloads"),
        ("unexpected trial row", replace_workload_once(valid, trial_row, trial_row + "\n" + unknown_trial, "unknown trial"), "unexpected workload timed trial"),
        ("wrong trial count", replace_workload_once(valid, trial_row, short_trial, "trial count"), "exactly nine numeric trials"),
        ("trial statistic mismatch", replace_workload_once(valid, trial_row, wrong_stat, "trial statistic"), "statistic"),
        ("stale child seed sha", replace_workload_once(valid, child_seed_row, child_seed_row.replace(child_seed_sha, "0" * 64), "child seed"), "child workload seed size or sha256 is stale"),
        ("stale parent seed sha", replace_workload_once(valid, parent_seed_row, parent_seed_row.replace(parent_seed_sha, "0" * 64), "parent seed"), "parent workload seed size or sha256 is stale"),
        ("stale workload source sha", replace_workload_once(valid, child_source_row, child_source_row.replace(child_source_sha, "0" * 64), "workload source"), "child dir_walk workload source sha256 is stale"),
        ("stale child stdlib sha", replace_workload_once(valid, child_stdlib_row, child_stdlib_row.replace(child_stdlib_sha, "0" * 64), "child stdlib"), "child stdlib tree sha256 is stale"),
        ("stale parent stdlib sha", replace_workload_once(valid, parent_stdlib_row, parent_stdlib_row.replace(parent_stdlib_sha, "0" * 64), "parent stdlib"), "parent stdlib tree sha256 is stale"),
    ]
    for label, text, needle in cases:
        (root / "BENCHMARKS.md").write_text(text, encoding="utf-8")
        try:
            check_benchmark(parent_current, child_current, root=root)
        except (ParentError, StructuralError) as exc:
            if needle not in str(exc):
                raise ParentError(f"workload fault {label} failed for the wrong reason: {exc}") from exc
            faults += 1
            print(f"workload record fault: {label} rejected: {exc}")
        else:
            raise ParentError(f"workload record fault was accepted: {label}")

    ledger_cases = [
        ("missing changed path", "none", "differ from the parent comparison"),
        ("listed unchanged path", "stdlib/lib/std/args.talma, stdlib/lib/std/bytes.talma", "lists unchanged source files as changed"),
        ("unsupported stdlib path", "stdlib/lib/std/args.c", "unsupported path"),
        ("unsupported collections non-source", "collections/lib/std/args.c", "unsupported path"),
        ("unsupported workload runner", "benchmarks/workloads/run.sh", "unsupported path"),
        ("unsupported workload documentation", "benchmarks/workloads/README.md", "unsupported path"),
        ("unsupported workload non-source", "benchmarks/workloads/dir_walk/dir_walk.txt", "unsupported path"),
        ("unsupported arbitrary path", "stdlib/lib/std/args.talma, README.md", "unsupported path"),
    ]
    original_ledger = (root / "TIERS.md").read_text(encoding="utf-8")
    for label, changed, needle in ledger_cases:
        rows = ledger_rows(original_ledger)
        rows[-1][4] = changed
        (root / "TIERS.md").write_text(ledger_text(rows), encoding="utf-8")
        try:
            check_benchmark(parent_current, child_current, root=root)
        except (ParentError, StructuralError) as exc:
            if needle not in str(exc):
                raise ParentError(f"ledger fault {label} failed for the wrong reason: {exc}") from exc
            faults += 1
            print(f"runtime ledger fault: {label} rejected: {exc}")
        else:
            raise ParentError(f"runtime ledger fault was accepted: {label}")
    (root / "TIERS.md").write_text(original_ledger, encoding="utf-8")

    combined_root, combined_parent, combined_child, _, _ = make_scratch_runtime_case(
        parent, child, parent_commit, kind="combined"
    )
    rows = ledger_rows((combined_root / "TIERS.md").read_text(encoding="utf-8"))
    rows[-1][4] = "current/src/compiler.talma"
    (combined_root / "TIERS.md").write_text(ledger_text(rows), encoding="utf-8")
    try:
        check_benchmark(combined_parent, combined_child, root=combined_root)
    except ParentError as exc:
        if "differ from the parent comparison" not in str(exc):
            raise
        faults += 1
        print(f"runtime ledger fault: omitted combined path rejected: {exc}")
    else:
        raise ParentError("combined ledger omission was accepted")
    return faults


def check_runner_only_arms(parent: Path, child: Path, parent_commit: str) -> int:
    root = SCRATCH / "runner-only-record-root"
    if root.exists():
        shutil.rmtree(root)
    parent_current = copy_tier_tree(parent, root / "parent")
    child_current = copy_tier_tree(parent, root)
    runner = tier_root(child_current) / "benchmarks" / "workloads" / "run.sh"
    runner.write_bytes(runner.read_bytes() + b"\n# scratch runner-only change\n")
    if change_classes(parent_current, child_current) != (False, False):
        raise ParentError("runner-only scratch change altered compiler or runtime source maps")
    if not workload_runner_changed(parent_current, child_current):
        raise ParentError("runner-only scratch change did not select the workload runner path")
    seed = (parent_current / "frozen.clif").read_bytes()
    parent_row = ledger_row_values(
        "parent", parent_commit, len(seed), digest(seed)
    )
    child_row = ledger_row_values("child", "parent", len(seed), digest(seed))
    child_row[4] = "none"
    child_row[5] = "workload record in BENCHMARKS.md; runner-only tier"
    child_row[6] = "tooling; no performance claim"
    (root / "TIERS.md").write_text(ledger_text([parent_row, child_row]), encoding="utf-8")
    valid = make_synthetic_workload_text(root, parent_current, child_current)
    compiler_body = compiler_record_body(valid)
    engine_line = next(
        line for line in compiler_body.splitlines()
        if line.startswith("| controlled-input self-compile |")
    )
    engine_cells = markdown_cells(engine_line)
    bad_engine_line = "| " + " | ".join(
        [engine_cells[0], engine_cells[1] + ".5", *engine_cells[2:]]
    ) + " |"
    runner_only = replace_compiler_once(
        valid, engine_line, bad_engine_line, "runner-only compiler engine"
    )
    (root / "BENCHMARKS.md").write_text(runner_only, encoding="utf-8")
    check_benchmark(parent_current, child_current, root=root)
    print(
        "runner-only positive: compiler source/seed identity skips compiler engine "
        "and validates fresh workload record"
    )
    positive()
    clang_line = next(
        line for line in workload_record_body(valid).splitlines()
        if line.startswith("| clang |")
    )
    malformed = replace_workload_once(
        valid, clang_line + "\n", "", "runner-only clang condition"
    )
    (root / "BENCHMARKS.md").write_text(malformed, encoding="utf-8")
    try:
        check_benchmark(parent_current, child_current, root=root)
    except (ParentError, StructuralError) as exc:
        if "missing workload condition: clang" not in str(exc):
            raise ParentError(
                f"runner-only clang fault failed for the wrong reason: {exc}"
            ) from exc
        print(f"runner-only fault: malformed clang workload record rejected: {exc}")
        return 1
    raise ParentError("runner-only malformed clang workload record was accepted")


def make_synthetic_maintenance_body(
    root: Path,
    parent: Path,
    child: Path,
    *,
    wall_time: str = "not measured; host limitation stated",
    host_limitation: str | None = None,
    sift_child: int = 1000,
) -> str:
    ledger = ledger_rows((root / "TIERS.md").read_text(encoding="utf-8"))
    child_row = ledger[-1]
    seed = (child / "frozen.clif").read_bytes()
    seed_sha = digest(seed)
    if host_limitation is None:
        host_limitation = (
            "machine quiet at start (no process above 5% CPU)"
            if wall_time == "measured in Workloads section"
            else "Callgrind instrumentation overhead; no production wall-time measurement"
        )
    regression = "absent" if sift_child <= 1000 else "present"
    lines = [
        "## Maintenance",
        "",
        "## Conditions",
        "",
        "| item | value |",
        "|---|---|",
        f"| tier | {child_row[0]} |",
        f"| parent | {child_row[1]} |",
        f"| outcome | {MAINTENANCE_OUTCOME} |",
        f"| seed | `{synthetic_record_path(child / 'frozen.clif', root)}` ({len(seed)} bytes, sha256 `{seed_sha}`) |",
        "| assembler | `assembler/target/release/talma_assembler` |",
        "| parent assembler | `parent/assembler/target/release/talma_assembler` |",
        f"| fixed point | {MAINTENANCE_FIXED_POINT}; sha256={seed_sha} |",
        f"| output parity | {MAINTENANCE_OUTPUT_PARITY} |",
        f"| wall time | {wall_time} |",
        f"| host limitation | {host_limitation} |",
        f"| sort_map/sift regression | {regression} |",
        "",
        "## Callgrind",
        "",
        "| " + " | ".join(MAINTENANCE_TOTAL_HEADER) + " |",
        "|---|---:|---:|---:|---:|---:|---|---|",
    ]
    rows = [(name, sizes[-1]) for name, sizes in WORKLOAD_SIZES.items()]
    rows.append(("sort_map", 800_000))
    for name, size in rows:
        output_sha = digest(f"{name}/{size}/maintenance".encode("utf-8"))
        lines.append(
            f"| {name} | {size} | 1000 | 1200 | 200 | 1.200000x | "
            f"`{output_sha}` | `{output_sha}` |"
        )
    lines += [
        "",
        "## sort_map sift",
        "",
        "| " + " | ".join(MAINTENANCE_SIFT_HEADER) + " |",
        "|---:|---:|---:|---:|",
    ]
    for size in (800_000, 3_200_000):
        lines.append(f"| {size} | 1000 | {sift_child} | {sift_child - 1000} |")
    lines.append("")
    return "\n".join(lines)


def make_synthetic_maintenance_text(
    root: Path,
    parent: Path,
    child: Path,
    *,
    template: str | None = None,
    wall_time: str = "not measured; host limitation stated",
    host_limitation: str | None = None,
    sift_child: int = 1000,
) -> str:
    text = template or (ROOT / "BENCHMARKS.md").read_text(encoding="utf-8")
    (root / "BENCHMARKS.md").write_text(text, encoding="utf-8")
    body = make_synthetic_maintenance_body(
        root, parent, child, wall_time=wall_time,
        host_limitation=host_limitation, sift_child=sift_child,
    )
    write_section(root / "BENCHMARKS.md", "maintenance", body)
    return (root / "BENCHMARKS.md").read_text(encoding="utf-8")


def make_scratch_maintenance_case(parent: Path, child: Path, parent_commit: str):
    root, parent_current, child_current, _ = make_scratch_benchmark_case(
        parent, child, parent_commit, assembler_only=True
    )
    rows = ledger_rows((root / "TIERS.md").read_text(encoding="utf-8"))
    rows[-1][6] = "maintenance; no performance claim; measured effects recorded in BENCHMARKS.md"
    (root / "TIERS.md").write_text(ledger_text(rows), encoding="utf-8")
    valid = make_synthetic_maintenance_text(root, parent_current, child_current)
    return root, parent_current, child_current, valid


def add_scratch_real_differences(child: Path, *, runtime: bool = True) -> None:
    """Add unrelated child-tier changes for scratch validation arms."""
    root = tier_root(child)
    mutations = [
        ("assembler/Cargo.toml", b"\n# unrelated scratch assembler manifest change\n"),
        ("assembler/Cargo.lock", b"\n# unrelated scratch assembler lock change\n"),
    ]
    if runtime:
        mutations.extend(
            [
                ("stdlib/lib/std/args.talma", b"\n; unrelated scratch stdlib change\n"),
                (
                    "benchmarks/workloads/literal_search/literal_search.c",
                    b"\n/* unrelated scratch workload peer change */\n",
                ),
            ]
        )
    for relative, mutation in mutations:
        path = root / relative
        path.write_bytes(path.read_bytes() + mutation)


def make_scratch_divergent_pair(parent: Path) -> tuple[Path, Path]:
    """Make a parent baseline and a child with unrelated real-style changes."""
    root = SCRATCH / "scratch-divergent-input"
    if root.exists():
        shutil.rmtree(root)
    parent_current = copy_tier_tree(parent, root / "parent")
    child_current = copy_tier_tree(parent, root / "child")
    add_scratch_real_differences(child_current)
    expected = {
        "assembler/Cargo.toml",
        "assembler/Cargo.lock",
        "stdlib/lib/std/args.talma",
        "benchmarks/workloads/literal_search/literal_search.c",
    }
    actual = changed_source_set(parent_current, child_current)
    if actual != expected:
        raise ParentError(f"scratch divergent input mismatch: actual={sorted(actual)}")
    return parent_current, child_current


def require_scratch_ledger_fault(
    parent: Path,
    child: Path,
    root: Path,
    *,
    listed: set[str],
    actual: set[str],
) -> None:
    """Require both ledger entry points to report the exact mismatch."""
    rows = ledger_rows((root / "TIERS.md").read_text(encoding="utf-8"))
    listed_actual = ledger_changed_files(rows[-1][4])
    actual_sources = changed_source_set(parent, child)
    if listed_actual != listed or actual_sources != actual:
        raise ParentError(
            "scratch ledger fault setup mismatch: "
            f"listed={sorted(listed_actual)} actual={sorted(actual_sources)}"
        )
    expected = (
        "ledger changed source files differ from the parent comparison: "
        f"listed={sorted(listed)} actual={sorted(actual)}"
    )
    checks = (
        ("validate_ledger_changes", lambda: validate_ledger_changes(parent, child, root)),
        ("check_benchmark", lambda: check_benchmark(parent, child, root=root)),
    )
    for label, check in checks:
        try:
            check()
        except ParentError as exc:
            if str(exc) != expected:
                raise ParentError(f"{label} returned a different mismatch: {exc}") from exc
        else:
            raise ParentError(f"{label} accepted an incomplete scratch ledger")
    print(f"scratch ledger fault: {expected}")


def check_scratch_independence(parent: Path, parent_commit: str) -> int:
    """Check synthetic cases against divergent real-style child inputs."""
    divergent_parent, divergent_child = make_scratch_divergent_pair(parent)
    expected_cases = {
        "compiler": {"current/src/compiler.talma"},
        "assembler-only": {"assembler/Cargo.toml", "assembler/src/main.rs"},
        "stdlib": {"stdlib/lib/std/args.talma"},
        "collections": {"collections/lib/std/array.talma"},
        "workload-talma": {"benchmarks/workloads/dir_walk/dir_walk.talma"},
        "workload-peer": {"benchmarks/workloads/literal_search/literal_search.c"},
        "combined": {"current/src/compiler.talma", "stdlib/lib/std/args.talma"},
        "maintenance": {"assembler/Cargo.toml", "assembler/src/main.rs"},
    }
    for label, expected in expected_cases.items():
        if label == "compiler":
            root, scratch_parent, scratch_child, *_ = make_scratch_benchmark_case(
                divergent_parent, divergent_child, parent_commit
            )
        elif label == "assembler-only":
            root, scratch_parent, scratch_child, *_ = make_scratch_benchmark_case(
                divergent_parent, divergent_child, parent_commit, assembler_only=True
            )
        elif label == "maintenance":
            root, scratch_parent, scratch_child, *_ = make_scratch_maintenance_case(
                divergent_parent, divergent_child, parent_commit
            )
        else:
            root, scratch_parent, scratch_child, *_ = make_scratch_runtime_case(
                divergent_parent, divergent_child, parent_commit, kind=label
            )
        rows = ledger_rows((root / "TIERS.md").read_text(encoding="utf-8"))
        listed = ledger_changed_files(rows[-1][4])
        actual = changed_source_set(scratch_parent, scratch_child)
        if listed != expected or actual != expected:
            raise ParentError(
                f"scratch independence {label}: listed={sorted(listed)} "
                f"actual={sorted(actual)} expected={sorted(expected)}"
            )
        check_benchmark(scratch_parent, scratch_child, root=root)
        print(f"scratch independence positive: {label} ignored divergent real child sources")

    # Reproduce the unrelated-assembler mismatch with a synthetic ledger.
    root, scratch_parent, scratch_child, *_ = make_scratch_benchmark_case(
        divergent_parent, divergent_child, parent_commit
    )
    add_scratch_real_differences(scratch_child, runtime=False)
    require_scratch_ledger_fault(
        scratch_parent,
        scratch_child,
        root,
        listed={"current/src/compiler.talma"},
        actual={
            "assembler/Cargo.lock",
            "assembler/Cargo.toml",
            "current/src/compiler.talma",
        },
    )
    faults = 1

    # An assembler-only case must also reject an omitted intended mutation when
    # unrelated stdlib and workload changes are present in the same comparison.
    root, scratch_parent, scratch_child, *_ = make_scratch_benchmark_case(
        divergent_parent, divergent_child, parent_commit, assembler_only=True
    )
    add_scratch_real_differences(scratch_child)
    rows = ledger_rows((root / "TIERS.md").read_text(encoding="utf-8"))
    rows[-1][4] = "assembler/Cargo.toml"
    (root / "TIERS.md").write_text(ledger_text(rows), encoding="utf-8")
    require_scratch_ledger_fault(
        scratch_parent,
        scratch_child,
        root,
        listed={"assembler/Cargo.toml"},
        actual={
            "assembler/Cargo.lock",
            "assembler/Cargo.toml",
            "assembler/src/main.rs",
            "stdlib/lib/std/args.talma",
            "benchmarks/workloads/literal_search/literal_search.c",
        },
    )
    return faults + 1


def check_maintenance_arms(parent: Path, child: Path, parent_commit: str) -> int:
    root, parent_current, child_current, valid = make_scratch_maintenance_case(
        parent, child, parent_commit
    )
    check_benchmark(parent_current, child_current, root=root)
    print("maintenance record positive: child Ir above parent and wall-not-measured accepted")
    faults = 0

    def fault(label: str, text: str, needle: str | None = None) -> None:
        nonlocal faults
        (root / "BENCHMARKS.md").write_text(text, encoding="utf-8")
        try:
            check_benchmark(parent_current, child_current, root=root)
        except (ParentError, StructuralError) as exc:
            if needle is not None and needle not in str(exc):
                raise ParentError(f"maintenance fault {label} failed for the wrong reason: {exc}") from exc
            faults += 1
            print(f"maintenance record fault: {label} rejected: {exc}")
        else:
            raise ParentError(f"maintenance fault was accepted: {label}")

    baseline = without_maintenance_section(valid)
    fault("missing maintenance section", baseline, "maintenance benchmark section")
    start = "<!-- benchmark-section:maintenance -->"
    end = "<!-- endbenchmark-section:maintenance -->"
    block = valid[valid.index(start):valid.index(end) + len(end)]
    fault("duplicate maintenance section", valid + "\n" + block + "\n", "markers must occur once")

    def without_line(text: str, prefix: str) -> str:
        before, rest = text.split(start, 1)
        body, after = rest.split(end, 1)
        lines = body.splitlines(keepends=True)
        matches = [line for line in lines if line.startswith(prefix)]
        if len(matches) != 1:
            raise ParentError(f"could not construct maintenance fault mutation: {prefix}")
        changed = "".join(line for line in lines if line != matches[0])
        return before + start + changed + end + after

    def maintenance_replace(text: str, old: str, new: str) -> str:
        before, rest = text.split(start, 1)
        body, after = rest.split(end, 1)
        if body.count(old) != 1:
            raise ParentError(f"could not construct maintenance-only mutation: {old}")
        return before + start + body.replace(old, new, 1) + end + after

    fault(
        "missing Callgrind row",
        without_line(valid, "| literal_search | 256000000 |"),
        "Callgrind rows are incomplete",
    )
    fault(
        "bad Ir arithmetic",
        maintenance_replace(
            valid,
            "| literal_search | 256000000 | 1000 | 1200 | 200 | 1.200000x |",
            "| literal_search | 256000000 | 1000 | 1200 | 201 | 1.200000x |",
        ),
        "delta arithmetic",
    )
    first_hash = digest(b"literal_search/256000000/maintenance")
    fault(
        "output hash mismatch",
        maintenance_replace(
            valid,
            f"`{first_hash}` | `{first_hash}` |",
            f"`{first_hash}` | `{'0' * 64}` |",
        ),
        "output sha256 mismatch",
    )
    fault("missing sort_map sift row", without_line(valid, "| 800000 | 1000 | 1000 | 0 |"), "sift rows are incomplete")
    fault(
        "wrong sift regression",
        maintenance_replace(
            valid,
            "| sort_map/sift regression | absent |",
            "| sort_map/sift regression | present |",
        ),
        "regression state",
    )
    fault(
        "missing host limitation",
        maintenance_replace(
            valid,
            "| host limitation | Callgrind instrumentation overhead; no production wall-time measurement |",
            "| host limitation |  |",
        ),
    )
    fault(
        "stale seed path",
        maintenance_replace(valid, "| seed | `current/frozen.clif`", "| seed | `/tmp/stale/frozen.clif`"),
        "maintenance child seed",
    )
    fault(
        "stale assembler path",
        maintenance_replace(
            valid,
            "| assembler | `assembler/target/release/talma_assembler` |",
            "| assembler | `not-an-assembler` |",
        ),
    )
    fault(
        "timing threshold",
        maintenance_replace(
            valid,
            "| tier | child |",
            "| timing_threshold | 1 |\n| tier | child |",
        ),
        "timing threshold",
    )

    rows = ledger_rows((root / "TIERS.md").read_text(encoding="utf-8"))
    rows[-1][4] = "none"
    (root / "TIERS.md").write_text(ledger_text(rows), encoding="utf-8")
    fault("ledger changes skipped", valid, "differ from the parent comparison")
    rows[-1][4] = "assembler/Cargo.toml, assembler/src/main.rs"
    (root / "TIERS.md").write_text(ledger_text(rows), encoding="utf-8")

    performance_rows = [row.copy() for row in rows]
    performance_rows[-1][6] = "immediate-parent record; no timing run"
    (root / "TIERS.md").write_text(ledger_text(performance_rows), encoding="utf-8")
    performance_bypass = replace_once(
        valid,
        compiler_record_body(valid),
        MISSING_COMPILER_RECORD_BODY,
        "maintenance performance outcome bypass",
    )
    fault("performance outcome bypass", performance_bypass, "Conditions")
    (root / "TIERS.md").write_text(ledger_text(rows), encoding="utf-8")

    measured_template = make_synthetic_workload_text(
        root, parent_current, child_current, template=valid
    )
    measured = make_synthetic_maintenance_text(
        root,
        parent_current,
        child_current,
        template=measured_template,
        wall_time="measured in Workloads section",
    )
    (root / "BENCHMARKS.md").write_text(measured, encoding="utf-8")
    check_benchmark(parent_current, child_current, root=root)
    print("maintenance record positive: measured wall time with valid Workloads record accepted")

    runtime_root, runtime_parent, runtime_child, runtime_workload, _ = make_scratch_runtime_case(
        parent, child, parent_commit, kind="workload-talma",
        times={"dir_walk": (2.0, 3.0)},
    )
    runtime_rows = ledger_rows((runtime_root / "TIERS.md").read_text(encoding="utf-8"))
    runtime_rows[-1][6] = "maintenance; no performance claim; measured effects recorded in BENCHMARKS.md"
    (runtime_root / "TIERS.md").write_text(ledger_text(runtime_rows), encoding="utf-8")
    runtime_maintenance = make_synthetic_maintenance_text(
        runtime_root,
        runtime_parent,
        runtime_child,
        template=runtime_workload,
        wall_time="measured in Workloads section",
    )
    (runtime_root / "BENCHMARKS.md").write_text(runtime_maintenance, encoding="utf-8")
    check_benchmark(runtime_parent, runtime_child, root=runtime_root)
    print("maintenance record positive: changed workload ordering is not reapplied")
    return faults


def assertion_probe(module_name: str, kind: str) -> subprocess.CompletedProcess[bytes]:
    if kind == "fixed-point":
        call = "module.require_fixed_point(b'a', b'b', b'c', b'seed')"
    else:
        call = (
            "a = module.subprocess.CompletedProcess(['x'], 0, b'a', b'')\n"
            "b = module.subprocess.CompletedProcess(['x'], 0, b'b', b'')\n"
            "module.require_same_output(a, b, 'assertion probe')"
        )
    code = f"""import importlib
import sys
sys.path.insert(0, {str(SCRATCH)!r})
sys.path.insert(0, {str(ROOT / 'tests')!r})
module = importlib.import_module({module_name!r})
try:
{chr(10).join('    ' + line for line in call.splitlines())}
except module.ParentError:
    print('ASSERTION_REJECTED')
    raise SystemExit(0)
print('ASSERTION_ACCEPTED')
raise SystemExit(1)
"""
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return run_command(["python3", "-c", code], env=env)


def check_assertion_faults() -> int:
    source = Path(__file__).read_text(encoding="utf-8")
    mutations = {
        "fixed-point": (
            "return a == b == c == seed",
            "return True",
            "require_fixed_point",
        ),
        "output-parity": (
            "if (parent_run.returncode, parent_run.stdout, parent_run.stderr) != (child_run.returncode, child_run.stdout, child_run.stderr):",
            "if False:",
            "require_same_output",
        ),
    }
    for kind, (old, new, _) in mutations.items():
        if source.count(old) < 1:
            raise ParentError(f"could not construct {kind} assertion mutation")
        module_name = f"parent_{kind.replace('-', '_')}_mutation"
        (SCRATCH / f"{module_name}.py").write_text(source.replace(old, new, 1), encoding="utf-8")
        control = assertion_probe("parent", kind)
        if control.returncode != 0 or b"ASSERTION_REJECTED" not in control.stdout:
            raise ParentError(f"unmutated {kind} assertion did not reject the probe")
        positive()
        mutated = assertion_probe(module_name, kind)
        if mutated.returncode == 0 or b"ASSERTION_ACCEPTED" not in mutated.stdout:
            raise ParentError(f"mutated {kind} assertion did not produce a failing gate probe")
        print(f"parent assertion fault: mutated {kind} assertion was rejected by the gate probe")
    return len(mutations)


def main() -> int:
    check_ledger_text((ROOT / "TIERS.md").read_text(encoding="utf-8"))
    parent_commit = parent_from_ledger()
    ref = main_ref()
    check_parent_commit(parent_commit, ref)
    positive()
    parent = materialize_parent(parent_commit)
    child = ROOT / "current"
    parent_asm = select_parent_assembler(parent, child)
    parent_compiler = build_compiler(parent / "frozen.clif", "parent-compiler", asm=parent_asm)
    if not COMPILER.is_file():
        raise ParentError(f"child compiler is missing: {COMPILER}")
    faults = check_fixed_point(parent, child, parent_compiler, COMPILER, child_asm=ASM)
    faults += check_nonidentity_fixed_point(parent, child, parent_asm=parent_asm, child_asm=ASM)
    faults += check_assertion_faults()
    faults += check_identity_fault(parent, child)
    _, resolution_faults = check_parent_resolution_faults()
    faults += resolution_faults
    faults += check_parent_fault(ref)
    faults += check_benchmark_fault(parent, child, parent_commit)
    faults += check_assembler_benchmark_fault(parent, child, parent_commit)
    faults += check_runtime_arms(parent, child, parent_commit)
    faults += check_runner_only_arms(parent, child, parent_commit)
    faults += check_maintenance_arms(parent, child, parent_commit)
    faults += check_scratch_independence(parent, parent_commit)
    check_benchmark(parent, child)
    faults += check_output_parity(
        parent, parent_compiler, COMPILER, child=child, parent_asm=parent_asm, child_asm=ASM
    )
    faults += check_static_bytes_fixtures(
        parent, child, parent_compiler, COMPILER, parent_asm=parent_asm, child_asm=ASM
    )
    with (SCRATCH / "fault-counts").open("a", encoding="utf-8") as handle:
        handle.write(f"parent {faults}\n")
    with (SCRATCH / "positive-counts").open("a", encoding="utf-8") as handle:
        handle.write(f"parent {positive_count}\n")
    print(f"parent arms run: {positive_count} positive, {faults} fault")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ParentError, BehaviorError, StructuralError, OSError, subprocess.SubprocessError) as exc:
        print(f"parent: FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
