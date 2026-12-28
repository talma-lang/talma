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

from behavior import BehaviorError, ASM, COMPILER, FIXTURES, ROOT, compile_source, digest, include_args, require_ok, run_binary, run_command
from structural import StructuralError, check_benchmark_text, check_ledger_text, ledger_rows, ledger_text, ledger_row_values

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
    proc = git(["archive", parent, "current", "assembler"])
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


def identity(parent: Path, child: Path) -> bool:
    if (parent / "frozen.clif").read_bytes() != (child / "frozen.clif").read_bytes():
        return False
    return compiler_source_map(parent) == compiler_source_map(child)


def benchmark_path(parent: Path, child: Path) -> str:
    return "identity" if identity(parent, child) else "immediate-parent"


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


def check_output_parity(parent: Path, parent_compiler: Path, child_compiler: Path, *, parent_asm: Path = ASM, child_asm: Path = ASM) -> int:
    probe = FIXTURES / "k14_select_probe.talma"
    _, parent_bin, _, child_bin = compile_pair(probe, "parity-select", parent_compiler, child_compiler, parent / "lib", parent_asm=parent_asm, child_asm=child_asm)
    parent_run = run_binary(parent_bin)
    child_run = run_binary(child_bin)
    require_same_output(parent_run, child_run, "fixed probe")
    print(f"parent output parity: fixed probe sha256={digest(parent_run.stdout)}")
    positive()

    literal_reference = None
    literal_reference_run = None
    for name, sizes in WORKLOAD_SIZES.items():
        source = ROOT / "benchmarks" / "workloads" / name / f"{name}.talma"
        tree_paths = {}
        if name == "dir_walk":
            for size in sizes:
                tree = SCRATCH / f"parity-tree-{size}"
                write_tree(tree, size)
                tree_paths[size] = tree
        for size in sizes:
            tag = f"parity-{name}-{size}"
            _, parent_bin, _, child_bin = compile_pair(source, tag, parent_compiler, child_compiler, parent / "lib", parent_asm=parent_asm, child_asm=child_asm)
            args = workload_args(name, size, tree_paths)
            parent_run = run_binary(parent_bin, args)
            child_run = run_binary(child_bin, args)
            require_same_output(parent_run, child_run, f"{name} size {size}")
            print(f"parent output parity: {name} size={size} sha256={digest(parent_run.stdout)}")
            positive()
            if name == "literal_search" and size == sizes[0]:
                literal_reference = child_run.stdout
                literal_reference_run = child_run

    # The mutation must compile, link, and execute with a different stdout. A
    # compile failure is not counted as proof of an output-mutation fault arm.
    workload = ROOT / "benchmarks" / "workloads" / "literal_search" / "literal_search.talma"
    fault_source = SCRATCH / "literal_search.fault.talma"
    data = workload.read_bytes()
    changed = data.replace(b"(storeI8 110 (iadd buf p))", b"(storeI8 111 (iadd buf p))", 1)
    if changed == data:
        raise ParentError("parity fault mutation matched nothing")
    fault_source.write_bytes(changed)
    _, fault_bin = compile_source(fault_source, "parity-workload-fault", compiler=child_compiler, link=True, asm=child_asm)
    assert fault_bin is not None
    size = WORKLOAD_SIZES["literal_search"][0]
    fault_run = run_binary(fault_bin, [str(size)])
    require_ok(fault_run, "run mutated workload")
    if literal_reference_run is None or literal_reference is None:
        raise ParentError("literal_search reference run was not retained")
    try:
        require_same_output(literal_reference_run, fault_run, "literal_search output mutation")
    except ParentError:
        pass
    else:
        raise ParentError("workload output mutation did not change stdout")
    print(f"parent output-mutation fault: literal_search size={size} changed stdout sha256={digest(fault_run.stdout)}")
    return 1


def copy_tier_tree(current: Path, root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    shutil.copytree(current, root / "current")
    for name in assembler_source_map(current):
        relative = name.removeprefix("assembler/")
        destination = root / "assembler" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(assembler_root(current) / relative, destination)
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


def compiler_record_body(text: str) -> str:
    start = "<!-- benchmark-section:compiler -->"
    end = "<!-- endbenchmark-section:compiler -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ParentError("compiler benchmark section markers must occur once")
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


CANONICAL_SCALING_LABELS = (
    "single M=250",
    "single M=500",
    "single M=1000",
    "modules K=10 per=25",
    "modules K=20 per=25",
    "modules K=40 per=25",
)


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


def ledger_changed_files(value: str) -> set[str]:
    if value.strip() == "none":
        return set()
    matches = re.findall(
        r"(?<![A-Za-z0-9_./-])(?:"
        r"(?:current/)?(?:src|lib/cmp)/[A-Za-z0-9_./-]+?\.talma"
        r"|assembler/(?:Cargo\.toml|Cargo\.lock|src/[A-Za-z0-9_./-]+?\.rs)"
        r")(?![A-Za-z0-9_./-])",
        value,
    )
    if not matches:
        raise ParentError(f"ledger changed source files has no source names: {value}")
    assembler_paths = re.findall(
        r"(?<![A-Za-z0-9_./-])(?:current/)?assembler/[A-Za-z0-9_./-]+",
        value,
    )
    for name in assembler_paths:
        canonical = name if name.startswith("assembler/") else "current/" + name
        if canonical not in matches:
            raise ParentError(f"ledger changed source files has unsupported assembler path: {name}")
    return {
        name if name.startswith(("current/", "assembler/")) else "current/" + name
        for name in matches
    }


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

    for key in (("empty-process floor", "control"), ("self-compile", "child"), ("self-compile", "parent")):
        if key not in parsed:
            raise ParentError(f"timed trials missing required row: {key[0]}/{key[1]}")
    for measurement in CANONICAL_SCALING_LABELS:
        for side in ("child", "parent"):
            if (measurement, side) not in parsed:
                raise ParentError(f"timed trials missing canonical scaling row: {measurement}/{side}")
    scaling = {
        measurement for measurement, _ in parsed
        if measurement not in {"empty-process floor", "self-compile"}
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
    )
    for name in required_conditions:
        if name not in conditions:
            raise ParentError(f"missing condition: {name}")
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
    missing_names = listed_changed - set(child_sources)
    if missing_names:
        raise ParentError(f"ledger changed source names are absent from child: {sorted(missing_names)}")
    unchanged_names = {
        name for name in listed_changed
        if name in child_sources and child_sources[name] == parent_sources.get(name)
    }
    if unchanged_names:
        raise ParentError(f"ledger lists unchanged source files as changed: {sorted(unchanged_names)}")
    if listed_changed != actual_changed:
        raise ParentError(
            f"ledger changed source files differ from the parent comparison: "
            f"listed={sorted(listed_changed)} actual={sorted(actual_changed)}"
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
    median_rows = [row for row in delta_rows if row[0] == "self-compile median wall time (s)"]
    if len(median_rows) != 1:
        raise ParentError("parent/child delta must contain one self-compile median wall time row")
    delta_row = median_rows[0]
    parent_recorded = record_number(delta_row[1], "delta parent self-compile median")
    child_recorded = record_number(delta_row[2], "delta child self-compile median")
    parent_trial = trials[("self-compile", "parent")]["median"]
    child_trial = trials[("self-compile", "child")]["median"]
    require_rounded(parent_trial, parent_recorded, "delta parent self-compile median")
    require_rounded(child_trial, child_recorded, "delta child self-compile median")
    if not child_recorded < parent_recorded or not child_trial < parent_trial:
        raise ParentError(
            f"strict child-below-parent failed: parent={parent_recorded} child={child_recorded}"
        )
    for measurement in CANONICAL_SCALING_LABELS:
        delta_label = f"{measurement} median (s)"
        rows = [row for row in delta_rows if row[0] == delta_label]
        if len(rows) != 1:
            raise ParentError(f"parent/child delta missing canonical scaling row: {delta_label}")
        row = rows[0]
        parent_value = record_number(row[1], f"delta {measurement} parent median")
        child_value = record_number(row[2], f"delta {measurement} child median")
        require_rounded(
            trials[(measurement, "parent")]["median"], parent_value,
            f"delta {measurement} parent median",
        )
        require_rounded(
            trials[(measurement, "child")]["median"], child_value,
            f"delta {measurement} child median",
        )
    return parent_recorded, child_recorded


def check_benchmark(parent: Path, child: Path, same: bool | None = None, *, root: Path = ROOT) -> tuple[float, float] | None:
    if same is None:
        same = benchmark_path(parent, child) == "identity"
    if same:
        print("compiler benchmark: measured tier inputs are identical to the parent; no benchmark run")
        positive()
        return None
    parent_time, child_time = validate_benchmark_record(parent, child, root)
    print(f"compiler benchmark record: strict child-below-parent ok ({parent_time} -> {child_time})")
    positive()
    return parent_time, child_time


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


def make_synthetic_benchmark_text(
    root: Path,
    parent: Path,
    child: Path,
    child_time: float = 1.0,
    parent_time: float = 2.0,
    parent_path_prefix: str | None = None,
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
    scaling = (
        ("single M=250", 0.5, 0.6),
        ("single M=500", 1.0, 1.2),
        ("single M=1000", 2.0, 2.4),
        ("modules K=10 per=25", 0.4, 0.5),
        ("modules K=20 per=25", 0.8, 1.0),
        ("modules K=40 per=25", 1.6, 2.0),
    )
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
    ]
    lines += [f"| {name} | {value} |" for name, value in conditions]
    lines += [
        "",
        "## Timed trials",
        "",
        "| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |",
        "|---|---|---|---:|---:|---:|---:|",
        synthetic_trial("empty-process floor", "control", 0.001),
        synthetic_trial("self-compile", "child", child_time),
        synthetic_trial("self-compile", "parent", parent_time),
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
        *(synthetic_delta_row(parent_value, child_value, f"{label} median (s)")
          for label, child_value, parent_value in scaling),
        "",
    ]
    body = "\n".join(lines)
    template = (ROOT / "BENCHMARKS.md").read_text(encoding="utf-8")
    start = "<!-- benchmark-section:compiler -->"
    end = "<!-- endbenchmark-section:compiler -->"
    before, rest = template.split(start, 1)
    _, after = rest.split(end, 1)
    return before + start + "\n" + body + end + after


def make_scratch_benchmark_case(parent: Path, child: Path, parent_commit: str, *, assembler_only: bool = False):
    root = SCRATCH / "benchmark-record-root"
    if root.exists():
        shutil.rmtree(root)
    parent_current = copy_tier_tree(parent, root / "parent")
    child_current = copy_tier_tree(child, root)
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


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if text.count(old) != 1:
        raise ParentError(f"could not construct benchmark fault mutation: {label}")
    return text.replace(old, new, 1)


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
    child_seed_sha = digest((child_current / "frozen.clif").read_bytes())
    child_source_sha = digest((child_current / "src" / "compiler.talma").read_bytes())
    child_trial = synthetic_trial("self-compile", "child", 1.0)
    short_trial = child_trial.replace(", 1.000000", "", 1)
    if short_trial == child_trial:
        raise ParentError("could not construct benchmark fault mutation: missing trial")
    parent_source_row = next(line for line in valid.splitlines() if line.startswith("| parent source |"))
    child_assembler_row = next(line for line in valid.splitlines() if line.startswith("| assembler |"))
    parent_assembler_row = next(line for line in valid.splitlines() if line.startswith("| parent assembler |"))
    delta_row = synthetic_delta_row(2.0, 1.0)
    parent_prose = next(line for line in valid.splitlines() if line.startswith("Parent seed `"))
    parent_seed_size = len((parent_current / "frozen.clif").read_bytes())
    missing_scaling_trial = synthetic_trial("single M=500", "child", 1.0)
    cases = [
        (
            "equal child and parent medians",
            make_synthetic_benchmark_text(root, parent_current, child_current, child_time=2.0, parent_time=2.0),
            "strict child-below-parent",
        ),
        (
            "child median above parent",
            make_synthetic_benchmark_text(root, parent_current, child_current, child_time=3.0, parent_time=2.0),
            "strict child-below-parent",
        ),
        (
            "stale child seed sha256",
            replace_once(
                valid,
                f"| seed sha256 | `{child_seed_sha}` |",
                f"| seed sha256 | `{'0' * 64}` |",
                "child seed sha256",
            ),
            "child seed sha256",
        ),
        (
            "stale child source sha256",
            replace_once(
                valid,
                f"| source sha256 | `{child_source_sha}` |",
                f"| source sha256 | `{'0' * 64}` |",
                "child source sha256",
            ),
            "child source sha256",
        ),
        (
            "missing trial",
            replace_once(valid, child_trial, short_trial, "missing trial"),
            "exactly nine numeric trials",
        ),
        (
            "wrong trial variance",
            replace_once(valid, child_trial, child_trial.replace("0.000e+00", "1.000e+00", 1), "trial variance"),
            "population variance",
        ),
        (
            "missing parent condition",
            replace_once(valid, parent_source_row + "\n", "", "parent source condition"),
            "missing condition: parent source",
        ),
        (
            "missing parent assembler condition",
            replace_once(valid, parent_assembler_row + "\n", "", "parent assembler condition"),
            "missing condition: parent assembler",
        ),
        (
            "empty child assembler path",
            replace_once(valid, child_assembler_row, "| assembler | `` |", "empty child assembler"),
            "child assembler path is empty",
        ),
        (
            "malformed parent assembler path",
            replace_once(valid, parent_assembler_row, "| parent assembler | not-an-assembler |", "malformed parent assembler"),
            "parent assembler path",
        ),
        (
            "missing delta row",
            replace_once(valid, delta_row + "\n", "", "delta row"),
            "self-compile median wall time row",
        ),
        (
            "missing parent data",
            replace_once(valid, parent_prose, "Parent seed data omitted.", "parent data"),
            "parent seed size/sha256 data is missing",
        ),
        (
            "stale parent seed size",
            replace_once(
                valid,
                f"({parent_seed_size} bytes, sha256",
                f"({parent_seed_size + 1} bytes, sha256",
                "parent seed size",
            ),
            "recorded parent seed size or sha256 does not match the parent ledger row",
        ),
        (
            "missing canonical scaling row",
            replace_once(valid, missing_scaling_trial + "\n", "", "canonical scaling trial"),
            "timed trials missing canonical scaling row: single M=500/child",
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
    check_benchmark(parent, child)
    faults += check_output_parity(
        parent, parent_compiler, COMPILER, parent_asm=parent_asm, child_asm=ASM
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
