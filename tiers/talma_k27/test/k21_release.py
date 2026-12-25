#!/usr/bin/env python3
"""Fixed-input release runner and fault-compiler checks for talma_k21.

Builds the parent k20 compiler and the child k21 compiler in scratch, runs the
in-process multi-compile driver on the fixed input for parent and child, and
checks the per-compile release of the output and source buffers against the
derived fixed-input bound (5 blocks and 98416 requested bytes per measured
cycle). It then builds three fault compiler seeds from scratch copies of the
current source with the output release, source-end release, or all three
release sites (including the readAllGo growth free) removed, and requires
every fault variant to fail the child release assertion. The script also
records the fixed-input Valgrind result or named skip and removes its scratch
tree on exit.
"""

import argparse
import os
import pathlib
import re
import resource
import shutil
import signal
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
ASM_REL = "assembler/target/release/talma_assembler"
PARENT_SEED_REL = "tiers/talma_k20/frozen.clif"
PARENT_LIB_REL = "tiers/talma_k20/lib"
PARENT_DRIVER_REL = "tiers/talma_k20/test/multi_compile_driver.talma"
EXPECTED_OUTPUT_SHA = "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
EXPECTED_OUTPUT_BYTES = 16491
RELEASE_BLOCKS = 5
RELEASE_BYTES = 98416
FAULT_DELTAS = {
    "output": (3, 65624),
    "source": (2, 32792),
    "all": (0, 0),
}
CAP_COMPILE_AS = 4_000_000_000
CAP_RUN_AS = 32_000_000_000
TIME_CAP = 60

_active_proc = None
_timeout_hit = False


class ReleaseError(Exception):
    pass


def _alarm_handler(signum, frame):
    global _timeout_hit
    proc = _active_proc
    if proc is None:
        return
    if proc.poll() is None:
        _timeout_hit = True
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            try:
                proc.kill()
            except OSError:
                pass


signal.signal(signal.SIGALRM, _alarm_handler)


def preexec_caps(as_cap):
    def _apply():
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_AS, (as_cap, as_cap))
        resource.setrlimit(resource.RLIMIT_CPU, (TIME_CAP, TIME_CAP))
    return _apply


def run_capped(cmd, as_cap, stdout=None, stderr=None, env=None, timeout=TIME_CAP):
    global _active_proc, _timeout_hit
    argv = [str(part) for part in cmd]
    _timeout_hit = False
    try:
        proc = subprocess.Popen(
            argv, stdout=stdout, stderr=stderr, env=env,
            preexec_fn=preexec_caps(as_cap), close_fds=True,
            start_new_session=True,
        )
    except OSError as exc:
        raise ReleaseError(f"cannot run {cmd[0]}: {exc}") from exc
    _active_proc = proc
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        proc.wait()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        _active_proc = None
    if _timeout_hit:
        raise ReleaseError(f"timeout after {timeout}s: {cmd[0]}")
    return proc.returncode


def parse_cycles(text):
    rows = {}
    for line in text.splitlines():
        if not line.startswith("CYCLE "):
            continue
        parts = line.split()
        cycle = int(parts[1])
        fields = {}
        for item in parts[2:]:
            key, value = item.split("=", 1)
            if re.fullmatch(r"-?[0-9]+", value):
                fields[key] = int(value)
            else:
                fields[key] = value
        rows[cycle] = fields
    if sorted(rows) != list(range(0, 7)):
        raise ReleaseError(f"cycle rows are {sorted(rows)} expected 0..6")
    return rows


def valgrind_summary(text):
    line = next((l for l in text.splitlines() if l.startswith("VALGRIND ")), None)
    if line is None:
        raise ReleaseError("report missing VALGRIND line")
    if "status=skip" in line and "reason=" not in line:
        raise ReleaseError("VALGRIND skip line has no named reason")
    return line


def run_multi_compile(scratch, tag, root, seed, lib, source, driver):
    out = scratch / f"{tag}.txt"
    err = scratch / f"{tag}.err"
    cmd = [
        sys.executable, "-B", str(root / "current" / "test" / "multi_compile.py"),
        "--root", str(root), "--seed", str(seed), "--lib", str(lib),
        "--source", str(source), "--driver", str(driver), "--out", str(out),
    ]
    with open(err, "wb") as err_h:
        rc = run_capped(cmd, CAP_RUN_AS, stdout=subprocess.DEVNULL,
                        stderr=err_h, timeout=120)
    if rc != 0:
        raise ReleaseError(
            f"{tag} multi-compile failed rc={rc}: "
            f"{err.read_text(errors='replace')[-1500:]}"
        )
    text = out.read_text(encoding="utf-8")
    if "OUTCOME T-C3=not met" not in text:
        raise ReleaseError(f"{tag} report outcome is not T-C3=not met")
    if "RERUN series_identical=yes" not in text:
        raise ReleaseError(f"{tag} report series is not deterministic")
    if "all_cycles_match_production=yes all_cycles_match_cycle1=yes" not in text:
        raise ReleaseError(f"{tag} report output equality differs")
    if f"production_sha256={EXPECTED_OUTPUT_SHA}" not in text:
        raise ReleaseError(f"{tag} report production hash differs")
    if f"production_bytes={EXPECTED_OUTPUT_BYTES}" not in text:
        raise ReleaseError(f"{tag} report production bytes differs")
    if "zero_invalid_free=yes zero_double_free=yes" not in text:
        raise ReleaseError(f"{tag} report has invalid or double free")
    return text, parse_cycles(text), valgrind_summary(text)


def per_cycle_release(child, parent):
    # Snapshot precedes release within the same cycle, so compare the
    # cycle-to-cycle free increments between child and parent; each measured
    # cycle then carries the release of the preceding compile.
    blocks = []
    byte_values = []
    for cycle in range(1, 7):
        child_free = child[cycle]["free"] - child[cycle - 1]["free"]
        parent_free = parent[cycle]["free"] - parent[cycle - 1]["free"]
        child_bytes = (child[cycle]["freed_requested_bytes"]
                       - child[cycle - 1]["freed_requested_bytes"])
        parent_bytes = (parent[cycle]["freed_requested_bytes"]
                        - parent[cycle - 1]["freed_requested_bytes"])
        blocks.append(child_free - parent_free)
        byte_values.append(child_bytes - parent_bytes)
    return blocks, byte_values


def build_parent_compiler(scratch, root):
    asm = root / ASM_REL
    parent_seed = root / PARENT_SEED_REL
    obj = scratch / "parent.o"
    binary = scratch / "parent_compiler"
    rc = run_capped([asm, parent_seed, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise ReleaseError(f"assembler on {parent_seed} failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise ReleaseError(f"link parent compiler failed rc={rc}")
    return binary


def make_fault_tree(scratch, root, name, source_root=None):
    tree = scratch / f"fault_{name}"
    base = source_root if source_root is not None else root / "current"
    shutil.copytree(base / "src", tree / "src")
    shutil.copytree(base / "lib", tree / "lib")
    (tree / "test").mkdir(parents=True)
    shutil.copyfile(base / "test" / "multi_compile_driver.talma",
                    tree / "test" / "multi_compile_driver.talma")
    compiler = tree / "src" / "compiler.talma"
    driver = tree / "test" / "multi_compile_driver.talma"
    base = tree / "lib" / "cmp" / "base.talma"
    text = compiler.read_text(encoding="utf-8")
    driver_text = driver.read_text(encoding="utf-8")
    out_needle = "(let _ (mlFreeOutputBuffer buf)"
    src_needle = "(let _ (mlFreeSourceBuffers srcs)"
    if out_needle not in text or src_needle not in text:
        raise ReleaseError("compiler.talma missing release calls")
    if out_needle not in driver_text or src_needle not in driver_text:
        raise ReleaseError("multi_compile_driver.talma missing release calls")
    if name in ("output", "all"):
        text = text.replace(out_needle, "(let _ 0", 1)
        driver_text = driver_text.replace(out_needle, "(let _ 0", 1)
    if name in ("source", "all"):
        text = text.replace(src_needle, "(let _ 0", 1)
        driver_text = driver_text.replace(src_needle, "(let _ 0", 1)
    if name == "all":
        base_text = base.read_text(encoding="utf-8")
        needle = "(let _ (free buf)"
        if needle not in base_text:
            raise ReleaseError("base.talma missing readAllGo growth free")
        base.write_text(base_text.replace(needle, "(let _ 0", 1), encoding="utf-8")
    compiler.write_text(text, encoding="utf-8")
    driver.write_text(driver_text, encoding="utf-8")
    return tree


def build_fault_seed(scratch, root, parent_bin, tree, name):
    clif = scratch / f"fault_{name}.clif"
    err = scratch / f"fault_{name}.err"
    with open(clif, "wb") as out_h, open(err, "wb") as err_h:
        rc = run_capped(
            [parent_bin, "-I", str(tree / "lib"),
             str(tree / "src" / "compiler.talma")],
            CAP_COMPILE_AS, stdout=out_h, stderr=err_h,
        )
    if rc != 0:
        raise ReleaseError(
            f"fault {name} seed compile failed rc={rc}: "
            f"{err.read_text(errors='replace')[:200]}"
        )
    if not clif.stat().st_size:
        raise ReleaseError(f"fault {name} seed emit is empty")
    return clif


def rel_path(root, path):
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path)


def run_case(root, parent_seed, parent_lib, parent_driver, seed, lib,
             source, driver, fault_dir=None, fault_source_root=None):
    asm = root / ASM_REL
    for label, path in (
        ("assembler", asm), ("parent seed", parent_seed),
        ("parent driver", parent_driver), ("seed", seed), ("source", source),
        ("driver", driver),
    ):
        if not path.is_file():
            raise ReleaseError(f"missing {label}: {path}")
    if not parent_lib.is_dir():
        raise ReleaseError(f"missing parent lib directory: {parent_lib}")
    if not lib.is_dir():
        raise ReleaseError(f"missing lib directory: {lib}")
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k21-release-"))
    try:
        parent_text, parent_cycles, parent_vg = run_multi_compile(
            scratch, "parent", root, parent_seed, parent_lib,
            source, parent_driver,
        )
        child_text, child_cycles, child_vg = run_multi_compile(
            scratch, "child", root, seed, lib, source, driver,
        )
        if "status=ran" in parent_vg and "status=ran" in child_vg:
            pvg = re.search(r"errors=(\d+) contexts=(\d+)", parent_vg)
            cvg = re.search(r"errors=(\d+) contexts=(\d+)", child_vg)
            if pvg is None or cvg is None:
                raise ReleaseError("Valgrind summary counts missing")
            if pvg.groups() != ("63", "5"):
                raise ReleaseError(
                    "parent k20 fixed-input Valgrind counts differ from 63/5: "
                    f"{pvg.group(0)}"
                )
            if cvg.groups() != ("0", "0"):
                raise ReleaseError(
                    "child k22 fixed-input Valgrind counts differ from 0/0: "
                    f"{cvg.group(0)}"
                )
        blocks, byte_values = per_cycle_release(child_cycles, parent_cycles)
        if set(blocks) != {RELEASE_BLOCKS} or set(byte_values) != {RELEASE_BYTES}:
            raise ReleaseError(
                f"fixed-input per-cycle release is blocks={blocks} "
                f"bytes={byte_values} expected {RELEASE_BLOCKS}/{RELEASE_BYTES}"
            )
        if child_cycles[0]["free"] != parent_cycles[0]["free"]:
            raise ReleaseError(
                "cycle 0 pre-release free count changed: "
                f"parent={parent_cycles[0]['free']} child={child_cycles[0]['free']}"
            )
        parent_bin = build_parent_compiler(scratch, root)
        fault_summary = {}
        for name in ("output", "source", "all"):
            tree = make_fault_tree(scratch, root, name, fault_source_root)
            fault_seed = build_fault_seed(
                scratch, root, parent_bin, tree, name
            )
            if fault_dir is not None:
                shutil.copyfile(fault_seed, fault_dir / f"fault_{name}.clif")
            _, fault_cycles, fault_vg = run_multi_compile(
                scratch, f"fault_{name}", root, fault_seed, tree / "lib",
                tree / "src" / "compiler.talma",
                tree / "test" / "multi_compile_driver.talma",
            )
            fblocks, fbytes = per_cycle_release(fault_cycles, parent_cycles)
            expected = FAULT_DELTAS[name]
            if set(fblocks) != {expected[0]} or set(fbytes) != {expected[1]}:
                raise ReleaseError(
                    f"fault {name} per-cycle delta blocks={fblocks} "
                    f"bytes={fbytes} expected {expected[0]}/{expected[1]}"
                )
            if (expected[0], expected[1]) == (RELEASE_BLOCKS, RELEASE_BYTES):
                raise ReleaseError(
                    f"fault {name} passed the child release assertion"
                )
            fault_summary[name] = (
                f"delta_blocks={expected[0]} delta_bytes={expected[1]} "
                "assertion=failed-as-expected"
            )
            if "status=skip" in fault_vg and "reason=" not in fault_vg:
                raise ReleaseError(
                    f"fault {name} Valgrind skip has no named reason"
                )
        rel = lambda p: rel_path(root, p)
        lines = [
            "K21 RELEASE OK: "
            f"fixed_input={rel(root / 'current' / 'test' / 'k14_select_probe.talma')} "
            f"output_sha256={EXPECTED_OUTPUT_SHA} output_bytes={EXPECTED_OUTPUT_BYTES} "
            f"parent_seed={rel(parent_seed)} "
            f"child_seed={rel(seed)} "
            f"parent_cycle0_free={parent_cycles[0]['free']} "
            f"child_cycle0_free={child_cycles[0]['free']} "
            f"parent_cycle0_freed_bytes={parent_cycles[0]['freed_requested_bytes']} "
            f"child_cycle0_freed_bytes={child_cycles[0]['freed_requested_bytes']} "
            f"release_blocks_per_cycle={RELEASE_BLOCKS} "
            f"release_bytes_per_cycle={RELEASE_BYTES} "
            f"fault_output=[{fault_summary['output']}] "
            f"fault_source=[{fault_summary['source']}] "
            f"fault_all=[{fault_summary['all']}] "
            "fault_assertions=all_failed_as_expected "
            f"valgrind_child=[{child_vg}] "
            "caps=compile-4GB-vmem-60s/run-32GB-vmem-60s"
        ]
        return "\n".join(lines) + "\n"
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(
        description="talma_k21 fixed-input release and fault-compiler check"
    )
    ap.add_argument("--root", default=".")
    ap.add_argument("--seed", default="tiers/talma_k24/frozen.clif")
    ap.add_argument("--lib", default="tiers/talma_k24/lib")
    ap.add_argument("--source", default="tiers/talma_k24/src/compiler.talma")
    ap.add_argument("--driver", default="tiers/talma_k24/test/multi_compile_driver.talma")
    ap.add_argument("--parent-seed", default=PARENT_SEED_REL)
    ap.add_argument("--parent-lib", default=PARENT_LIB_REL)
    ap.add_argument("--parent-driver", default=PARENT_DRIVER_REL)
    ap.add_argument("--out", default=None,
                    help="write the release report to this path as well as stdout")
    ap.add_argument("--fault-dir", default=None,
                    help="keep the three fault compiler seeds in this directory")
    ap.add_argument("--fault-source-root", default=None,
                    help="tree with src/lib/test used to build fault compilers")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()

    def resolve(value):
        path = pathlib.Path(value)
        return path if path.is_absolute() else (root / path)

    try:
        fault_dir = None
        if args.fault_dir is not None:
            fault_dir = pathlib.Path(args.fault_dir)
            fault_dir.mkdir(parents=True, exist_ok=True)
        fault_source = (
            resolve(args.fault_source_root)
            if args.fault_source_root is not None else None
        )
        report = run_case(
            root, resolve(args.parent_seed), resolve(args.parent_lib),
            resolve(args.parent_driver), resolve(args.seed), resolve(args.lib),
            resolve(args.source), resolve(args.driver), fault_dir,
            fault_source,
        )
    except ReleaseError as exc:
        print(f"K21 RELEASE FAIL: {exc}", file=sys.stderr)
        return 1
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
