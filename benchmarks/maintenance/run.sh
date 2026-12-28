#!/usr/bin/env bash
# Record parent/child Callgrind measurements for an approved maintenance tier.
# This runner does not time production wall clock and is not used by CI.
set -euo pipefail
HERE=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
export TALMA_MAINTENANCE_ROOT="$ROOT"
export PYTHONDONTWRITEBYTECODE=1
exec python3 - "$@" <<'PY'
import argparse
import hashlib
import os
from pathlib import Path
import platform
import re
import resource
import shutil
import signal
import subprocess
import sys
import tempfile

ROOT = Path(os.environ["TALMA_MAINTENANCE_ROOT"]).resolve()
sys.path.insert(0, str(ROOT / "tests"))
from benchmark_summary import write_section

ASM = ROOT / "assembler" / "target" / "release" / "talma_assembler"
RUN_CAP = 32_000_000_000
COMPILE_CAP = 4_000_000_000
RUN_WALL_CAP = 120
COMPILE_WALL_CAP = 60
WORKLOADS = ("literal_search", "dir_walk", "json_filter", "expr_interp", "sort_map")
LARGEST = {
    "literal_search": 256_000_000,
    "dir_walk": 16_384,
    "json_filter": 1_600_000,
    "expr_interp": 8_000_000,
    "sort_map": 3_200_000,
}
TOTAL_ROWS = [(name, LARGEST[name]) for name in WORKLOADS] + [("sort_map", 800_000)]
SIFT_SIZES = (800_000, 3_200_000)
OUTCOME = "maintenance; no performance claim; measured effects recorded"
FIXED_POINT = "clif_A == clif_B == clif_C == current/frozen.clif"
OUTPUT_PARITY = (
    "raw stdout of Talma-parent, Talma, C-O0, C-O2, and Rust compared with cmp before timing"
)
TOTAL_HEADER = [
    "workload", "size", "parent total Ir", "child total Ir", "delta Ir",
    "child/parent", "parent output sha256", "child output sha256",
]
SIFT_HEADER = ["size", "parent sift Ir", "child sift Ir", "delta sift Ir"]


class MaintenanceError(Exception):
    pass


def display(path):
    path = Path(path)
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path.resolve())


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def run_capped(
    cmd,
    *,
    cap,
    timeout,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.PIPE,
    cpu_cap=True,
):
    argv = [str(part) for part in cmd]

    def set_caps():
        resource.setrlimit(resource.RLIMIT_AS, (cap, cap))
        if cpu_cap:
            resource.setrlimit(resource.RLIMIT_CPU, (timeout, timeout))

    try:
        proc = subprocess.Popen(
            argv,
            stdout=stdout,
            stderr=stderr,
            preexec_fn=set_caps,
            start_new_session=True,
            close_fds=True,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise MaintenanceError(f"cannot run {argv[0]}: {exc}") from exc
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.communicate()
        raise MaintenanceError(f"timeout after {timeout}s: {argv[0]}") from exc
    return subprocess.CompletedProcess(argv, proc.returncode, out, err)


def require_success(proc, label):
    if proc.returncode != 0:
        detail = (proc.stderr or b"").decode("utf-8", "replace").splitlines()[-3:]
        raise MaintenanceError(f"{label} failed rc={proc.returncode}: {detail}")


def build_compiler(seed, asm, scratch, label):
    obj = scratch / f"{label}.o"
    binary = scratch / label
    proc = run_capped(
        [asm, seed, obj], cap=COMPILE_CAP, timeout=COMPILE_WALL_CAP
    )
    require_success(proc, f"assembler build {label}")
    proc = run_capped(
        ["cc", "-o", binary, obj], cap=COMPILE_CAP, timeout=COMPILE_WALL_CAP
    )
    require_success(proc, f"link {label}")
    return binary


def compile_capture(compiler, source, lib):
    proc = run_capped(
        [compiler, "-I", lib, source],
        cap=COMPILE_CAP,
        timeout=COMPILE_WALL_CAP,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    require_success(proc, f"compile {display(source)}")
    if not proc.stdout:
        raise MaintenanceError(f"compile produced empty CLIF: {display(source)}")
    return proc.stdout


def build_talma(compiler, source, lib, asm, scratch, label):
    clif = scratch / f"{label}.clif"
    obj = scratch / f"{label}.o"
    binary = scratch / label
    clif.write_bytes(compile_capture(compiler, source, lib))
    proc = run_capped(
        [asm, clif, obj], cap=COMPILE_CAP, timeout=COMPILE_WALL_CAP
    )
    require_success(proc, f"assemble {label}")
    proc = run_capped(
        ["cc", "-g", "-o", binary, obj], cap=COMPILE_CAP, timeout=COMPILE_WALL_CAP
    )
    require_success(proc, f"link {label}")
    return binary


def build_peers(workloads_root, scratch, name):
    base = workloads_root / name / name
    sources = {
        "talma": base.with_suffix(".talma"),
        "c": base.with_suffix(".c"),
        "rust": base.with_suffix(".rs"),
    }
    for label, source in sources.items():
        if not source.is_file():
            raise MaintenanceError(f"missing {label} workload source: {display(source)}")
    binaries = {}
    commands = {
        "c0": ["gcc", "-O0", "-o", scratch / f"{name}-c0", sources["c"]],
        "c2": ["gcc", "-O2", "-o", scratch / f"{name}-c2", sources["c"]],
        "rust": ["rustc", "-O", "-o", scratch / f"{name}-rust", sources["rust"]],
    }
    for implementation, command in commands.items():
        proc = run_capped(command, cap=COMPILE_CAP, timeout=COMPILE_WALL_CAP)
        require_success(proc, f"build {implementation} peer for {name}")
        binaries[implementation] = Path(command[command.index("-o") + 1])
    return binaries, sources


def write_tree(root_dir, nfiles):
    root_dir.mkdir(parents=True, exist_ok=True)
    for i in range(nfiles):
        path = root_dir / f"a{i % 3}" / f"b{(i // 3) % 4}" / f"c{(i // 12) % 2}"
        path.mkdir(parents=True, exist_ok=True)
        size = 1 + ((i * 37 + 11) % 97)
        data = bytes((((j * 37) + 11) & 255) for j in range(size))
        (path / f"f{i:05d}.bin").write_bytes(data)


def workload_args(name, size, trees):
    return [str(trees[size])] if name == "dir_walk" else [str(size)]


def cmp_files(left, right, label):
    proc = subprocess.run(["cmp", "-s", str(left), str(right)], check=False)
    if proc.returncode != 0:
        raise MaintenanceError(f"output parity failed: {label}")


def compare_five_way(outputs, scratch, label):
    paths = {}
    for implementation, data in outputs.items():
        path = scratch / f"parity-{label}-{implementation}.out"
        path.write_bytes(data)
        paths[implementation] = path
    reference = paths["talma-parent"]
    for implementation in ("talma", "c0", "c2", "rust"):
        cmp_files(reference, paths[implementation], f"{label}/{implementation}")
    return outputs["talma-parent"]


def run_normal(binary, args, label):
    proc = run_capped(
        [binary, *args],
        cap=RUN_CAP,
        timeout=RUN_WALL_CAP,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    require_success(proc, f"run {label}")
    return proc.stdout


def annotation_value(annotation, label):
    match = re.search(
        r"^\s*([\d,]+)\s+\(100(?:\.\d+)?%\)\s+PROGRAM TOTALS\s*$",
        annotation,
        re.MULTILINE,
    )
    if not match:
        raise MaintenanceError(f"callgrind_annotate has no PROGRAM TOTALS row: {label}")
    total = int(match.group(1).replace(",", ""))
    if total <= 0:
        raise MaintenanceError(f"Callgrind total Ir is not positive: {label}")
    return total


def annotation_sift(annotation, label):
    rows = []
    for line in annotation.splitlines():
        if "PROGRAM TOTALS" in line or "=>" in line:
            continue
        match = re.match(r"^\s*([\d,]+)\s+\([^)]*\)\s+", line)
        if not match or "[" not in line:
            continue
        symbol = line[match.end():].split("[", 1)[0].strip()
        if re.search(r"(?:^|[:$])sift$", symbol):
            rows.append(int(match.group(1).replace(",", "")))
    if len(rows) != 1 or rows[0] <= 0:
        raise MaintenanceError(
            f"callgrind_annotate must contain one positive sort_map sift row: {label}; found {rows}"
        )
    return rows[0]


def run_callgrind(binary, args, expected, scratch, label, want_sift=False):
    output_path = scratch / f"{label}.out"
    callgrind_path = scratch / f"{label}.callgrind"
    cmd = [
        "valgrind", "--tool=callgrind",
        f"--callgrind-out-file={callgrind_path}", "--quiet",
        binary, *args,
    ]
    proc = run_capped(
        cmd,
        cap=RUN_CAP,
        timeout=RUN_WALL_CAP,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cpu_cap=False,
    )
    require_success(proc, f"Callgrind {label}")
    output_path.write_bytes(proc.stdout)
    reference_path = scratch / f"{label}.reference.out"
    reference_path.write_bytes(expected)
    cmp_files(reference_path, output_path, f"Callgrind {label}")
    annotation_proc = run_capped(
        ["callgrind_annotate", "--threshold=100", callgrind_path],
        cap=RUN_CAP,
        timeout=RUN_WALL_CAP,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cpu_cap=False,
    )
    require_success(annotation_proc, f"callgrind_annotate {label}")
    annotation = annotation_proc.stdout.decode("utf-8", "replace")
    total = annotation_value(annotation, label)
    sift = annotation_sift(annotation, label) if want_sift else None
    return total, sift


def ledger_identity():
    lines = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    if len(lines) < 3:
        raise MaintenanceError("TIERS.md has no ledger rows")
    cells = [cell.strip() for cell in lines[-1].strip().strip("|").split("|")]
    if len(cells) != 7:
        raise MaintenanceError("last TIERS.md row does not have seven fields")
    return cells[0], cells[1]


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="benchmarks/maintenance/run.sh",
        description="Build parent/child maintenance records with bounded Callgrind runs",
    )
    parser.add_argument("--seed", default=str(ROOT / "current" / "frozen.clif"))
    parser.add_argument("--parent-seed", default=None)
    parser.add_argument("--parent-root", "--parent", default=None)
    parser.add_argument("--stdlib-root", "--stdlib", default=str(ROOT / "stdlib" / "lib"))
    parser.add_argument("--parent-stdlib-root", "--parent-stdlib", default=None)
    parser.add_argument("--workloads-root", "--workloads", default=str(ROOT / "benchmarks" / "workloads"))
    parser.add_argument("--parent-workloads-root", "--parent-workloads", default=None)
    parser.add_argument("--asm", default=str(ASM))
    parser.add_argument("--parent-asm", default=None)
    parser.add_argument("--src", default=str(ROOT / "current" / "src" / "compiler.talma"))
    parser.add_argument("--lib", default=str(ROOT / "current" / "lib"))
    parser.add_argument("--host-limitation", default=None)
    parser.add_argument("--out", default=str(ROOT / "BENCHMARKS.md"))
    return parser.parse_args(argv)


def main(argv):
    args = parse_args(argv)
    seed = Path(args.seed).resolve()
    parent_root = Path(args.parent_root).resolve() if args.parent_root else None
    parent_seed = (
        Path(args.parent_seed).resolve() if args.parent_seed
        else parent_root / "current" / "frozen.clif" if parent_root
        else seed
    )
    stdlib = Path(args.stdlib_root).resolve()
    parent_stdlib = (
        Path(args.parent_stdlib_root).resolve() if args.parent_stdlib_root
        else parent_root / "stdlib" / "lib" if parent_root
        else stdlib
    )
    workloads = Path(args.workloads_root).resolve()
    parent_workloads = (
        Path(args.parent_workloads_root).resolve() if args.parent_workloads_root
        else parent_root / "benchmarks" / "workloads" if parent_root
        else workloads
    )
    asm = Path(args.asm).resolve()
    parent_asm = (
        Path(args.parent_asm).resolve() if args.parent_asm
        else parent_root / "assembler" / "target" / "release" / "talma_assembler"
        if parent_root else asm
    )
    source = Path(args.src).resolve()
    lib = Path(args.lib).resolve()
    out = Path(args.out).resolve()
    for label, path in (
        ("seed", seed), ("parent seed", parent_seed), ("assembler", asm),
        ("parent assembler", parent_asm), ("compiler source", source),
    ):
        if not path.is_file():
            raise MaintenanceError(f"missing {label}: {display(path)}")
    for label, path in (
        ("stdlib root", stdlib), ("parent stdlib root", parent_stdlib),
        ("workloads root", workloads), ("parent workloads root", parent_workloads),
        ("lib root", lib),
    ):
        if not path.is_dir():
            raise MaintenanceError(f"missing {label}: {display(path)}")
    for tool in ("cc", "gcc", "rustc", "cmp", "valgrind", "callgrind_annotate"):
        if not shutil.which(tool):
            raise MaintenanceError(f"missing required tool: {tool}")

    tier, parent_tier = ledger_identity()
    host_limitation = args.host_limitation or (
        "Callgrind instrumentation overhead; no production wall-time measurement; "
        "host scheduling and I/O are outside this record"
    )
    if not host_limitation.strip():
        raise MaintenanceError("host limitation must be nonempty")

    scratch = Path(tempfile.mkdtemp(prefix="talma-maintenance-"))
    try:
        child_compiler = build_compiler(seed, asm, scratch, "child-compiler")
        parent_compiler = build_compiler(parent_seed, parent_asm, scratch, "parent-compiler")
        seed_bytes = seed.read_bytes()
        a = compile_capture(parent_compiler, source, lib)
        b = compile_capture(child_compiler, source, lib)
        c = compile_capture(child_compiler, source, lib)
        if not a == b == c == seed_bytes:
            raise MaintenanceError("fixed point does not satisfy clif_A == clif_B == clif_C == current/frozen.clif")

        built = {}
        for name in WORKLOADS:
            peers, sources = build_peers(workloads, scratch, name)
            child_source = workloads / name / f"{name}.talma"
            parent_source = parent_workloads / name / f"{name}.talma"
            if not parent_source.is_file():
                raise MaintenanceError(f"missing parent Talma source: {display(parent_source)}")
            peers["talma"] = build_talma(
                child_compiler, child_source, stdlib, asm, scratch, f"{name}-child"
            )
            peers["talma-parent"] = build_talma(
                parent_compiler, parent_source, parent_stdlib, parent_asm, scratch,
                f"{name}-parent",
            )
            built[name] = peers

        trees = {}
        dir_sizes = {size for name, size in TOTAL_ROWS if name == "dir_walk"}
        for size in sorted(dir_sizes):
            tree = scratch / f"tree-{size}"
            write_tree(tree, size)
            trees[size] = tree

        records = {}
        for name, size in TOTAL_ROWS:
            args_for_run = workload_args(name, size, trees)
            outputs = {}
            for implementation in ("talma-parent", "talma", "c0", "c2", "rust"):
                outputs[implementation] = run_normal(
                    built[name][implementation], args_for_run,
                    f"{name}-{size}-{implementation}",
                )
            reference = compare_five_way(outputs, scratch, f"{name}-{size}")
            parent_ir, parent_sift = run_callgrind(
                built[name]["talma-parent"], args_for_run, reference, scratch,
                f"{name}-{size}-parent", want_sift=name == "sort_map",
            )
            child_ir, child_sift = run_callgrind(
                built[name]["talma"], args_for_run, reference, scratch,
                f"{name}-{size}-child", want_sift=name == "sort_map",
            )
            records[(name, size)] = {
                "parent": parent_ir,
                "child": child_ir,
                "parent_sift": parent_sift,
                "child_sift": child_sift,
                "output_sha": sha256(reference),
            }
            print(f"maintenance Callgrind: {name} size={size} parent Ir={parent_ir} child Ir={child_ir}")

        sift_values = {
            size: (
                records[("sort_map", size)]["parent_sift"],
                records[("sort_map", size)]["child_sift"],
            )
            for size in SIFT_SIZES
        }
        if any(parent is None or child is None for parent, child in sift_values.values()):
            raise MaintenanceError("sort_map sift measurements are missing")
        regression = (
            "absent"
            if all(child <= parent for parent, child in sift_values.values())
            else "present"
        )
        seed_sha = sha256(seed_bytes)
        lines = [
            "## Maintenance",
            "",
            "## Conditions",
            "",
            "| item | value |",
            "|---|---|",
            f"| tier | {tier} |",
            f"| parent | {parent_tier} |",
            f"| outcome | {OUTCOME} |",
            f"| seed | `{display(seed)}` ({len(seed_bytes)} bytes, sha256 `{seed_sha}`) |",
            f"| assembler | `{display(asm)}` |",
            f"| parent assembler | `{display(parent_asm)}` |",
            f"| fixed point | {FIXED_POINT}; sha256={seed_sha} |",
            f"| output parity | {OUTPUT_PARITY} |",
            "| wall time | not measured; host limitation stated |",
            f"| host limitation | {host_limitation} |",
            f"| sort_map/sift regression | {regression} |",
            "| caps | Callgrind `RLIMIT_AS=32000000000` and 120 s wall cap; compiles use 4000000000 bytes and 60 s |",
            "| instrument | `valgrind --tool=callgrind` and `callgrind_annotate --threshold=100` |",
            f"| host | {platform.node()} |",
            "",
            "## Callgrind",
            "",
            "Dynamic instruction counts include process startup under Valgrind instrumentation. "
            "They are not production wall-time or cycle measurements. Row order does not imply acceptance.",
            "",
            "| " + " | ".join(TOTAL_HEADER) + " |",
            "|---|---:|---:|---:|---:|---:|---|---|",
        ]
        for name, size in TOTAL_ROWS:
            record = records[(name, size)]
            parent_ir = record["parent"]
            child_ir = record["child"]
            lines.append(
                f"| {name} | {size} | {parent_ir} | {child_ir} | {child_ir - parent_ir} | "
                f"{child_ir / parent_ir:.6f}x | `{record['output_sha']}` | `{record['output_sha']}` |"
            )
        lines += [
            "",
            "## sort_map sift",
            "",
            "The sift rows use the threshold-100 function annotation. The regression state is "
            "derived only from these two recorded measurements; it is not a performance threshold.",
            "",
            "| " + " | ".join(SIFT_HEADER) + " |",
            "|---:|---:|---:|---:|",
        ]
        for size in SIFT_SIZES:
            parent_ir, child_ir = sift_values[size]
            lines.append(f"| {size} | {parent_ir} | {child_ir} | {child_ir - parent_ir} |")
        lines.append("")
        write_section(out, "maintenance", "\n".join(lines))
        print(f"wrote {display(out)}; maintenance rows={len(TOTAL_ROWS)} sift rows={len(SIFT_SIZES)}")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except MaintenanceError as exc:
        print(f"MAINTENANCE BENCHMARK FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
PY
