#!/usr/bin/env python3
"""Immediate-parent fixed point, identity, benchmarking, and output-parity checks."""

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


def benchmark_path(parent: Path, child: Path) -> str:
    return "identity" if identity(parent, child) else "immediate-parent"


def fixed_point_matches(a: bytes, b: bytes, c: bytes, seed: bytes) -> bool:
    return a == b == c == seed


def require_fixed_point(a: bytes, b: bytes, c: bytes, seed: bytes) -> None:
    if not fixed_point_matches(a, b, c, seed):
        raise ParentError("fixed point does not satisfy clif_A == clif_B == clif_C == current/frozen.clif")


def check_fixed_point(parent: Path, child: Path, parent_compiler: Path, child_compiler: Path) -> int:
    a = SCRATCH / "clif_A.clif"
    b = SCRATCH / "clif_B.clif"
    c = SCRATCH / "clif_C.clif"
    self_emit(parent_compiler, parent / "src" / "compiler.talma", parent / "lib", a)
    self_emit(child_compiler, child / "src" / "compiler.talma", child / "lib", b)
    self_emit(child_compiler, child / "src" / "compiler.talma", child / "lib", c)
    seed = (child / "frozen.clif").read_bytes()
    require_fixed_point(a.read_bytes(), b.read_bytes(), c.read_bytes(), seed)
    print(f"parent fixed point: clif_A == clif_B == clif_C == current/frozen.clif; sha256={digest(seed)}")
    positive()

    # Execute a compiler built from a mutated scratch seed. A build failure or a
    # non-fixed-point result rejects the mutation; an accepted fixed point fails.
    changed = SCRATCH / "fixed-point-fault.clif"
    changed.write_bytes(seed + b"\n")
    fault_output = SCRATCH / "fixed-point-fault-output.clif"
    detail = ""
    try:
        fault_compiler = build_compiler(changed, "fixed-point-fault-compiler")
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


def compile_pair(source: Path, tag: str, parent_compiler: Path, child_compiler: Path, parent_lib: Path, child_lib: Path | None = None) -> tuple[Path, Path, Path, Path]:
    child_lib = child_lib or ROOT / "current" / "lib"
    parent_clif, parent_bin = compile_source(source, f"{tag}-parent", compiler=parent_compiler, lib=parent_lib, link=True)
    child_clif, child_bin = compile_source(source, f"{tag}-child", compiler=child_compiler, lib=child_lib, link=True)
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


def check_output_parity(parent: Path, parent_compiler: Path, child_compiler: Path) -> int:
    probe = FIXTURES / "k14_select_probe.talma"
    _, parent_bin, _, child_bin = compile_pair(probe, "parity-select", parent_compiler, child_compiler, parent / "lib")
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
            _, parent_bin, _, child_bin = compile_pair(source, tag, parent_compiler, child_compiler, parent / "lib")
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
    _, fault_bin = compile_source(fault_source, "parity-workload-fault", compiler=child_compiler, link=True)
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


def check_identity_fault(parent: Path, child: Path) -> int:
    faults = 0
    for kind in ("source", "seed"):
        parent_copy = SCRATCH / f"identity-{kind}-parent"
        child_copy = SCRATCH / f"identity-{kind}-child"
        shutil.copytree(parent, parent_copy)
        shutil.copytree(child, child_copy)
        if kind == "source":
            path = child_copy / "src" / "compiler.talma"
        else:
            path = child_copy / "frozen.clif"
        path.write_bytes(path.read_bytes() + b"\n")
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


def benchmark_command(parent: Path, child: Path, output: Path, runner: Path | None = None) -> list[str]:
    command = [str(runner)] if runner is not None else ["bash", str(ROOT / "benchmarks" / "compiler" / "run.sh")]
    return command + [
        "--seed", str(child / "frozen.clif"),
        "--src", str(child / "src" / "compiler.talma"),
        "--lib", str(child / "lib"),
        "--parent-seed", str(parent / "frozen.clif"),
        "--parent-src", str(parent / "src" / "compiler.talma"),
        "--parent-lib", str(parent / "lib"),
        "--out", str(output),
    ]


def check_benchmark(parent: Path, child: Path, same: bool | None = None, runner: Path | None = None) -> tuple[float, float] | None:
    if same is None:
        same = benchmark_path(parent, child) == "identity"
    if same and runner is None:
        print("compiler benchmark: source and seed are identical to the parent; no benchmark run")
        positive()
        return None
    output = SCRATCH / "compiler-benchmark.md" if runner is not None else ROOT / "BENCHMARKS.md"
    proc = run_command(benchmark_command(parent, child, output, runner))
    require_ok(proc, "immediate-parent compiler benchmark")
    text = output.read_text(encoding="utf-8")
    check_benchmark_text(text)
    matches = re.findall(r"^\| self-compile median wall time \(s\) \| ([0-9.]+) \| ([0-9.]+) \|", text, re.M)
    if not matches:
        raise ParentError("benchmark result has no parent/child self-compile median row")
    parent_time, child_time = (float(value) for value in matches[-1])
    if not child_time < parent_time:
        raise ParentError(f"strict child-below-parent failed: parent={parent_time} child={child_time}")
    print(f"compiler benchmark: strict child-below-parent ok ({parent_time} -> {child_time})")
    return parent_time, child_time


def make_fake_benchmark_runner(path: Path, log: Path, parent_time: float, child_time: float) -> None:
    root_text = (ROOT / "BENCHMARKS.md").read_text(encoding="utf-8")
    start = "<!-- benchmark-section:compiler -->"
    end = "<!-- endbenchmark-section:compiler -->"
    before, rest = root_text.split(start, 1)
    _, after = rest.split(end, 1)
    record = (
        start + "\n## Compiler\n\n"
        "| item | value |\n|---|---|\n"
        "| seed | current/frozen.clif (sha256 e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641) |\n\n"
        "| metric | parent | child | delta | relative |\n"
        "|---|---:|---:|---:|---:|\n"
        f"| self-compile median wall time (s) | {parent_time:.6f} | {child_time:.6f} | 0.000000 | +0.00% |\n"
        + end
    )
    complete = before + record + after
    script = """#!/usr/bin/env python3
import pathlib
import sys
args = sys.argv[1:]
pathlib.Path(%r).write_text(" ".join(args) + "\\n", encoding="utf-8")
out = pathlib.Path(args[args.index("--out") + 1])
out.write_text(%r, encoding="utf-8")
""" % (str(log), complete)
    path.write_text(script, encoding="utf-8")
    path.chmod(0o755)


def check_benchmark_fault(parent: Path, child: Path) -> int:
    parent_copy = SCRATCH / "benchmark-parent"
    child_copy = SCRATCH / "benchmark-child"
    shutil.copytree(parent, parent_copy)
    shutil.copytree(child, child_copy)
    for path in (child_copy / "src" / "compiler.talma", child_copy / "frozen.clif"):
        path.write_bytes(path.read_bytes() + b"\n")
    if benchmark_path(parent_copy, child_copy) != "immediate-parent":
        raise ParentError("non-identity scratch did not select the benchmark path")

    log = SCRATCH / "benchmark-stub-args.log"
    runner = SCRATCH / "fake-benchmark-runner"
    make_fake_benchmark_runner(runner, log, 2.0, 1.0)
    check_benchmark(parent_copy, child_copy, same=False, runner=runner)
    positive()
    args = log.read_text(encoding="utf-8")
    expected = {
        "--parent-src": parent_copy / "src" / "compiler.talma",
        "--parent-lib": parent_copy / "lib",
        "--parent-seed": parent_copy / "frozen.clif",
        "--src": child_copy / "src" / "compiler.talma",
        "--lib": child_copy / "lib",
        "--seed": child_copy / "frozen.clif",
    }
    for flag, value in expected.items():
        if f"{flag} {value}" not in args:
            raise ParentError(f"benchmark stub did not receive {flag} {value}")

    equal_log = SCRATCH / "benchmark-equal-stub-args.log"
    equal_runner = SCRATCH / "fake-benchmark-equal-runner"
    make_fake_benchmark_runner(equal_runner, equal_log, 1.0, 1.0)
    try:
        check_benchmark(parent_copy, child_copy, same=False, runner=equal_runner)
    except ParentError as exc:
        if "strict child-below-parent" not in str(exc):
            raise
    else:
        raise ParentError("equal parent/child benchmark times were accepted")
    print("compiler benchmark fault: bounded stub selected parent/child inputs and rejected equal times")
    return 1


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
    parent_compiler = build_compiler(parent / "frozen.clif", "parent-compiler")
    if not COMPILER.is_file():
        raise ParentError(f"child compiler is missing: {COMPILER}")
    faults = check_fixed_point(parent, child, parent_compiler, COMPILER)
    faults += check_assertion_faults()
    faults += check_identity_fault(parent, child)
    _, resolution_faults = check_parent_resolution_faults()
    faults += resolution_faults
    faults += check_parent_fault(ref)
    faults += check_benchmark_fault(parent, child)
    check_benchmark(parent, child)
    faults += check_output_parity(parent, parent_compiler, COMPILER)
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
