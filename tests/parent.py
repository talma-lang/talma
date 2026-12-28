#!/usr/bin/env python3
"""Immediate-parent fixed point, identity, and output-parity checks."""

from __future__ import annotations

import hashlib
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

from behavior import BehaviorError, ASM, COMPILER, FIXTURES, ROOT, compile_source, digest, include_args, require_ok, run_binary, run_command
from structural import StructuralError, check_ledger, ledger_rows

SCRATCH = Path(os.environ.get("TALMA_GATE_SCRATCH", tempfile.mkdtemp(prefix="talma-parent-")))
SCRATCH.mkdir(parents=True, exist_ok=True)


class ParentError(RuntimeError):
    pass


def git(args: list[str], *, cwd: Path = ROOT) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(["git", *args], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)


def main_ref() -> str:
    for ref in ("main", "origin/main"):
        proc = git(["rev-parse", "--verify", ref])
        if proc.returncode == 0:
            return proc.stdout.decode().strip()
    raise ParentError("neither main nor origin/main is available")


def parent_from_ledger() -> str:
    rows = ledger_rows((ROOT / "TIERS.md").read_text(encoding="utf-8"))
    if len(rows) != 1 or len(rows[0]) != 8:
        raise ParentError("ledger reset row is missing")
    return rows[0][2]


def check_parent_commit(parent: str, ref: str) -> None:
    if not re.fullmatch(r"[0-9a-f]{40}", parent):
        raise ParentError("parent is not a full commit id")
    proc = git(["merge-base", "--is-ancestor", parent, ref])
    if proc.returncode != 0:
        raise ParentError(f"parent {parent} is not an ancestor of {ref}")


def materialize_parent(parent: str) -> Path:
    destination = SCRATCH / "parent-current"
    destination.mkdir()
    proc = git(["archive", parent, "current"])
    if proc.returncode != 0:
        raise ParentError(f"git archive failed for {parent}: {proc.stderr.decode('utf-8', 'replace')[:200]}")
    with tarfile.open(fileobj=io.BytesIO(proc.stdout), mode="r:") as archive:
        archive.extractall(destination)
    return destination / "current"


def build_compiler(seed: Path, tag: str) -> Path:
    obj = SCRATCH / f"{tag}.o"
    binary = SCRATCH / tag
    require_ok(run_command([str(ASM), str(seed), str(obj)]), f"assemble {tag}")
    require_ok(run_command(["cc", "-o", str(binary), str(obj)]), f"link {tag}")
    return binary


def self_emit(compiler: Path, source: Path, lib: Path, output: Path) -> None:
    proc = run_command([str(compiler), *include_args(lib), str(source)])
    require_ok(proc, f"self-emit {output.name}")
    if not proc.stdout:
        raise ParentError(f"self-emit {output.name} was empty")
    output.write_bytes(proc.stdout)


def source_files(current: Path) -> list[Path]:
    return [current / "frozen.clif", current / "src" / "compiler.talma", *sorted((current / "lib" / "cmp").glob("*.talma"))]


def identity(parent: Path, child: Path) -> bool:
    parent_files = source_files(parent)
    child_files = source_files(child)
    if [p.relative_to(parent) for p in parent_files] != [p.relative_to(child) for p in child_files]:
        return False
    return all(a.read_bytes() == (child / a.relative_to(parent)).read_bytes() for a in parent_files)


def fixed_point_matches(a: bytes, b: bytes, c: bytes, seed: bytes) -> bool:
    return a == b == c == seed


def check_fixed_point(parent: Path, child: Path, parent_compiler: Path, child_compiler: Path) -> int:
    a = SCRATCH / "clif_A.clif"
    b = SCRATCH / "clif_B.clif"
    c = SCRATCH / "clif_C.clif"
    self_emit(parent_compiler, parent / "src" / "compiler.talma", parent / "lib", a)
    self_emit(child_compiler, child / "src" / "compiler.talma", child / "lib", b)
    self_emit(child_compiler, child / "src" / "compiler.talma", child / "lib", c)
    seed = (child / "frozen.clif").read_bytes()
    if not fixed_point_matches(a.read_bytes(), b.read_bytes(), c.read_bytes(), seed):
        raise ParentError("fixed point does not satisfy clif_A == clif_B == clif_C == current/frozen.clif")
    changed = SCRATCH / "fixed-point-fault.clif"
    changed.write_bytes(seed + b"\n")
    if fixed_point_matches(a.read_bytes(), b.read_bytes(), changed.read_bytes(), seed):
        raise ParentError("fixed-point fault arm was accepted")
    print("parent fixed point: clif_A == clif_B == clif_C == current/frozen.clif; fault arm ok")
    return 1


def compile_pair(source: Path, tag: str, parent_compiler: Path, child_compiler: Path, parent_lib: Path) -> tuple[Path, Path]:
    parent_clif, _ = compile_source(source, f"{tag}-parent", compiler=parent_compiler, lib=parent_lib, link=False)
    child_clif, _ = compile_source(source, f"{tag}-child", compiler=child_compiler, lib=ROOT / "current" / "lib", link=False)
    if parent_clif.read_bytes() != child_clif.read_bytes():
        raise ParentError(f"parent/child CLIF parity failed for {source.name}")
    return parent_clif, child_clif


def check_output_parity(parent: Path, parent_compiler: Path, child_compiler: Path) -> int:
    faults = 0
    compile_pair(FIXTURES / "k14_select_probe.talma", "parity-select", parent_compiler, child_compiler, parent / "lib")
    faults += 1

    workload = ROOT / "benchmarks" / "workloads" / "literal_search" / "literal_search.talma"
    parent_clif, child_clif = compile_pair(workload, "parity-workload", parent_compiler, child_compiler, parent / "lib")
    parent_obj = SCRATCH / "parity-workload-parent.o"
    child_obj = SCRATCH / "parity-workload-child.o"
    require_ok(run_command([str(ASM), str(parent_clif), str(parent_obj)]), "assemble parent workload")
    require_ok(run_command([str(ASM), str(child_clif), str(child_obj)]), "assemble child workload")
    parent_bin = SCRATCH / "parity-workload-parent"
    child_bin = SCRATCH / "parity-workload-child"
    require_ok(run_command(["cc", "-o", str(parent_bin), str(parent_obj)]), "link parent workload")
    require_ok(run_command(["cc", "-o", str(child_bin), str(child_obj)]), "link child workload")
    parent_run = run_binary(parent_bin, ["1024"])
    child_run = run_binary(child_bin, ["1024"])
    require_ok(parent_run, "run parent workload")
    require_ok(child_run, "run child workload")
    if parent_run.stdout != child_run.stdout or parent_run.returncode != child_run.returncode:
        raise ParentError("parent/child workload output parity failed")
    faults += 1

    fault_source = SCRATCH / "literal_search.fault.talma"
    data = workload.read_bytes()
    changed = data.replace(b"(storeI8 110 (iadd buf p))", b"(storeI8 111 (iadd buf p))", 1)
    if changed == data:
        raise ParentError("parity fault mutation matched nothing")
    fault_source.write_bytes(changed)
    fault_clif, fault_bin = compile_source(fault_source, "parity-workload-fault", compiler=child_compiler, link=True)
    assert fault_bin is not None
    fault_run = run_binary(fault_bin, ["1024"])
    if fault_run.returncode == 0 and fault_run.stdout == child_run.stdout:
        raise ParentError("workload parity fault was accepted")
    faults += 1
    print("parent output parity: fixed probe and workload positive/fault arms ok")
    return faults


def check_identity_fault(parent: Path, child: Path) -> int:
    parent_copy = SCRATCH / "identity-parent"
    child_copy = SCRATCH / "identity-child"
    shutil.copytree(parent, parent_copy)
    shutil.copytree(child, child_copy)
    source = child_copy / "src" / "compiler.talma"
    source.write_bytes(source.read_bytes() + b"\n")
    if identity(parent_copy, child_copy):
        raise ParentError("identity fault arm was accepted")
    return 1


def check_parent_fault(ref: str) -> int:
    try:
        check_parent_commit("HEAD", ref)
    except ParentError:
        return 1
    raise ParentError("parent commit fault arm was accepted")


def check_benchmark(parent: Path, child: Path, same: bool) -> None:
    if same:
        print("compiler benchmark: source and seed are identical to the parent; no benchmark run")
        return
    output = SCRATCH / "compiler-benchmark.md"
    proc = run_command([
        "bash", str(ROOT / "benchmarks" / "compiler" / "run.sh"),
        "--seed", str(child / "frozen.clif"),
        "--src", str(child / "src" / "compiler.talma"),
        "--lib", str(child / "lib"),
        "--parent-seed", str(parent / "frozen.clif"),
        "--out", str(output),
    ])
    require_ok(proc, "immediate-parent compiler benchmark")
    text = output.read_text(encoding="utf-8")
    match = re.search(r"^\| self-compile median wall time \(s\) \| ([0-9.]+) \| ([0-9.]+) \|", text, re.M)
    if not match:
        raise ParentError("benchmark result has no self-compile median row")
    parent_time, child_time = (float(value) for value in match.groups())
    if not child_time < parent_time:
        raise ParentError(f"strict child-below-parent failed: parent={parent_time} child={child_time}")
    shutil.copyfile(output, ROOT / "benchmarks" / "compiler" / "RESULTS.md")
    print(f"compiler benchmark: strict child-below-parent ok ({parent_time} -> {child_time})")


def main() -> int:
    check_ledger()
    parent_commit = parent_from_ledger()
    ref = main_ref()
    check_parent_commit(parent_commit, ref)
    parent = materialize_parent(parent_commit)
    child = ROOT / "current"
    parent_compiler = build_compiler(parent / "frozen.clif", "parent-compiler")
    if not COMPILER.is_file():
        raise ParentError(f"child compiler is missing: {COMPILER}")
    faults = check_fixed_point(parent, child, parent_compiler, COMPILER)
    same = identity(parent, child)
    faults += check_identity_fault(parent, child)
    faults += check_parent_fault(ref)
    check_benchmark(parent, child, same)
    faults += check_output_parity(parent, parent_compiler, COMPILER)
    with (SCRATCH / "fault-counts").open("a", encoding="utf-8") as handle:
        handle.write(f"parent {faults}\n")
    print(f"parent fault arms run: {faults}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ParentError, BehaviorError, StructuralError, OSError, subprocess.SubprocessError) as exc:
        print(f"parent: FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
