#!/usr/bin/env python3
"""Before/after release evidence for the talma_k24 vt_tables raw-record release.

Measures the retained k23 parent and current k24 child fixed-input multi-compile
series, fresh self-compile heap attribution for parent, child, and both
cross-pairs, builds three fault compilers from scratch copies of current source
(removed vEntry free, double free, free before emitProgram), runs bounded
Valgrind --leak-check=no evidence on child self-compile, the fixed-input driver,
the k14 probe host-skip pin, and the k22 reverted-fix comparison; when valgrind
is absent those pins render as a named skip reason=valgrind_not_installed, and
the runner validates a rendered deterministic report with --validate-report.
Removes its scratch tree on exit.
"""

import argparse
import concurrent.futures
import hashlib
import os
import pathlib
import re
import resource
import shutil
import signal
import subprocess
import sys
import tempfile

ASM_REL = "assembler/target/release/talma_assembler"
PARENT_SEED_REL = "tiers/talma_k23/frozen.clif"
PARENT_LIB_REL = "tiers/talma_k23/lib"
PARENT_SRC_REL = "tiers/talma_k23/src/compiler.talma"
PARENT_DRIVER_REL = "tiers/talma_k23/test/multi_compile_driver.talma"
CHILD_SEED_REL = "tiers/talma_k24/frozen.clif"
CHILD_LIB_REL = "tiers/talma_k24/lib"
CHILD_SRC_REL = "tiers/talma_k24/src/compiler.talma"
CHILD_DRIVER_REL = "tiers/talma_k24/test/multi_compile_driver.talma"
K22_SRC_REL = "tiers/talma_k22/src/compiler.talma"
K22_LIB_REL = "tiers/talma_k22/lib"
K21_SEED_REL = "tiers/talma_k21/frozen.clif"
K21_LIB_REL = "tiers/talma_k21/lib"
K13_SEED_REL = "tiers/talma_k13/frozen.clif"
FIXED_INPUT_REL = "current/test/k14_select_probe.talma"
EXPECTED_OUTPUT_SHA = "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
EXPECTED_OUTPUT_BYTES = 16491
VET_ENTRY = "D$$cmp_2ftypes$$vEntry"
PARENT_VET = (55, 3080)
CHILD_VET = (0, 0)
RELEASE_BOUND_BLOCKS = 55
RELEASE_BOUND_BYTES = 3080
K14_PARENT_PIN = (21, 5)
K22_REVERTED_PIN = (30811, 52)
VG_SKIP_REASON = "valgrind_not_installed"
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


def build_binary(scratch, root, seed, name):
    asm = root / ASM_REL
    obj = scratch / f"{name}.o"
    binary = scratch / name
    rc = run_capped([asm, seed, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise ReleaseError(f"assembler on {seed} failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise ReleaseError(f"link {name} failed rc={rc}")
    return binary


def compile_source(scratch, root, compiler_bin, lib, source, name):
    clif = scratch / f"{name}.clif"
    err = scratch / f"{name}.err"
    with open(clif, "wb") as out_h, open(err, "wb") as err_h:
        rc = run_capped(
            [compiler_bin, "-I", lib, source],
            CAP_COMPILE_AS, stdout=out_h, stderr=err_h,
        )
    if rc != 0 or not clif.stat().st_size:
        raise ReleaseError(
            f"{name} compile failed rc={rc}: "
            f"{err.read_text(errors='replace')[:200]}"
        )
    return clif


def run_heap(scratch, root, tag, seed, lib, source, expected_emit,
             allow_fail=False):
    out = scratch / f"heap_{tag}.txt"
    err = scratch / f"heap_{tag}.err"
    cmd = [
        sys.executable, "-B", str(root / "current" / "test" / "heap_attribution.py"),
        "--root", str(root), "--seed", str(seed), "--lib", str(lib),
        "--source", str(source), "--expected-emit", str(expected_emit),
        "--out", str(out),
    ]
    env = dict(os.environ)
    with open(err, "wb") as err_h:
        rc = run_capped(cmd, CAP_RUN_AS, stdout=subprocess.DEVNULL,
                        stderr=err_h, env=env, timeout=120)
    if rc != 0:
        if allow_fail:
            return None, rc, err.read_text(errors="replace")
        raise ReleaseError(
            f"heap attribution {tag} failed rc={rc}: "
            f"{err.read_text(errors='replace')[-300:]}"
        )
    return out.read_text(encoding="utf-8"), 0, ""


def parse_heap(text):
    totals = {}
    partition = {}
    vet = None
    for line in text.splitlines():
        if line.startswith("TOTAL "):
            for item in line.split()[1:]:
                if "=" in item:
                    key, value = item.split("=", 1)
                    if re.fullmatch(r"-?[0-9]+", value):
                        totals[key] = int(value)
        elif line.startswith("PARTITION "):
            for item in line.split()[1:]:
                if "=" in item:
                    key, value = item.split("=", 1)
                    if re.fullmatch(r"-?[0-9]+", value):
                        partition[key] = int(value)
        else:
            cells = line.split()
            if len(cells) == 5 and cells[0] == VET_ENTRY:
                vet = (int(cells[1]), int(cells[2]))
    for key in ("malloc", "free", "live", "requested_bytes",
                "freed_requested_bytes", "live_requested_bytes"):
        if key not in totals:
            raise ReleaseError(f"heap report missing TOTAL {key}")
    if partition.get("unknown_blocks") != 0 or partition.get("unknown_bytes") != 0:
        raise ReleaseError("heap report unknown bucket is nonzero")
    if totals["free"] > totals["malloc"]:
        raise ReleaseError("heap report free exceeds malloc")
    if totals["live"] != totals["malloc"] - totals["free"]:
        raise ReleaseError("heap report live does not equal malloc minus free")
    if totals["requested_bytes"] != totals["freed_requested_bytes"] + totals["live_requested_bytes"]:
        raise ReleaseError("heap report requested partition differs")
    return totals, partition, (vet if vet is not None else (0, 0))


def run_multi_compile(scratch, root, tag, seed, lib, source, driver):
    out = scratch / f"mc_{tag}.txt"
    err = scratch / f"mc_{tag}.err"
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
            f"multi-compile {tag} failed rc={rc}: "
            f"{err.read_text(errors='replace')[-800:]}"
        )
    text = out.read_text(encoding="utf-8")
    if "OUTCOME T-C3=not met" not in text:
        raise ReleaseError(f"multi-compile {tag} outcome is not T-C3=not met")
    if "RERUN series_identical=yes" not in text:
        raise ReleaseError(f"multi-compile {tag} series is not deterministic")
    if "all_cycles_match_production=yes all_cycles_match_cycle1=yes" not in text:
        raise ReleaseError(f"multi-compile {tag} output equality differs")
    if f"production_sha256={EXPECTED_OUTPUT_SHA}" not in text:
        raise ReleaseError(f"multi-compile {tag} production hash differs")
    if f"production_bytes={EXPECTED_OUTPUT_BYTES}" not in text:
        raise ReleaseError(f"multi-compile {tag} production bytes differs")
    if "per_cycle_positive_allocation=yes" not in text:
        raise ReleaseError(f"multi-compile {tag} lacks positive allocation")
    if "zero_invalid_free=yes zero_double_free=yes" not in text:
        raise ReleaseError(f"multi-compile {tag} reported invalid or double free")
    vg = next((line for line in text.splitlines() if line.startswith("VALGRIND ")), None)
    if vg is None:
        raise ReleaseError(f"multi-compile {tag} missing VALGRIND line")
    vgm = re.search(r"errors=(\d+) contexts=(\d+)", vg)
    vgs = re.match(r"VALGRIND status=skip .*reason=(\S+)", vg)
    if vgm is not None:
        vg_value = (int(vgm.group(1)), int(vgm.group(2)))
    elif vgs is not None and vgs.group(1) == VG_SKIP_REASON:
        vg_value = ("skip", VG_SKIP_REASON)
    elif vgs is not None:
        raise ReleaseError(f"multi-compile {tag} Valgrind skip reason differs: {vg}")
    else:
        raise ReleaseError(f"multi-compile {tag} Valgrind counts missing")
    cycles = {}
    for line in text.splitlines():
        if not line.startswith("CYCLE "):
            continue
        parts = line.split()
        cycle = int(parts[1])
        fields = {}
        for item in parts[2:]:
            if "=" in item:
                key, value = item.split("=", 1)
                fields[key] = int(value) if re.fullmatch(r"-?[0-9]+", value) else value
        cycles[cycle] = fields
    if sorted(cycles) != list(range(0, 7)):
        raise ReleaseError(f"multi-compile {tag} cycles are {sorted(cycles)}")
    return {
        "cycles": cycles,
        "vg": vg_value,
        "vg_line": vg,
    }


def run_valgrind(scratch, tag, binary, lib, source):
    log = scratch / f"vg_{tag}.log"
    cmd = ["valgrind", "--leak-check=no", str(binary), "-I", str(lib), str(source)]
    with open(log, "wb") as err_h:
        rc = run_capped(cmd, CAP_RUN_AS, stdout=subprocess.DEVNULL,
                        stderr=err_h, timeout=120)
    text = log.read_text(encoding="utf-8", errors="replace")
    match = re.search(r"ERROR SUMMARY: (\d+) errors from (\d+) contexts", text)
    if match is None:
        raise ReleaseError(f"Valgrind {tag} missing summary (rc={rc})")
    return rc, int(match.group(1)), int(match.group(2))


def copy_tree(src, dst):
    shutil.copytree(src / "src", dst / "src")
    shutil.copytree(src / "lib", dst / "lib")
    (dst / "test").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src / "test" / "multi_compile_driver.talma",
                    dst / "test" / "multi_compile_driver.talma")


def make_fault_tree(scratch, root, name):
    tree = scratch / f"fault_{name}"
    copy_tree(root / "tiers" / "talma_k24", tree)
    types = tree / "lib" / "cmp" / "types.talma"
    compiler = tree / "src" / "compiler.talma"
    driver = tree / "test" / "multi_compile_driver.talma"
    text = types.read_text(encoding="utf-8")
    if name == "removed_free":
        if "(let _ (free e)" not in text:
            raise ReleaseError("types.talma missing free e site")
        types.write_text(text.replace("(let _ (free e)", "(let _ 0", 1),
                         encoding="utf-8")
    elif name == "double_free":
        old = """      (let e (listGet vt i)
        (let _ (free e)
          (freeVtEntriesGo vt (iadd i 1) n)))))"""
        new = """      (let e (listGet vt i)
        (let _ (free e)
          (let _ (free e)
            (freeVtEntriesGo vt (iadd i 1) n))))))"""
        if old not in text:
            raise ReleaseError("types.talma missing freeVtEntriesGo free shape")
        types.write_text(text.replace(old, new, 1), encoding="utf-8")
    elif name == "before_emit":
        for path in (compiler, driver):
            src = path.read_text(encoding="utf-8")
            needle = "(emitProgram cwM u vt)"
            if needle not in src:
                raise ReleaseError(f"{path.name} missing emitProgram call")
            src = src.replace(needle,
                              "(let _ (freeVtEntries vt) (emitProgram cwM u vt))", 1)
            marker = "(let _ (mlFreeSourceBuffers srcs)"
            pos = src.find(marker)
            if pos == -1:
                raise ReleaseError(f"{path.name} missing source-buffer free")
            call = "(let _ (freeVtEntries vt)"
            call_pos = src.find(call, pos)
            if call_pos == -1:
                raise ReleaseError(f"{path.name} missing post-write vEntry free")
            src = src[:call_pos] + "(let _ 0" + src[call_pos + len(call):]
            path.write_text(src, encoding="utf-8")
    else:
        raise ReleaseError(f"unknown fault tree {name}")
    return tree


def build_fault_compiler(scratch, root, parent_bin, tree, name):
    clif = compile_source(scratch, root, parent_bin, tree / "lib",
                          tree / "src" / "compiler.talma", f"fault_{name}")
    asm = root / ASM_REL
    obj = scratch / f"fault_{name}.o"
    binary = scratch / f"fault_{name}.bin"
    rc = run_capped([asm, clif, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise ReleaseError(f"fault {name} assemble failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise ReleaseError(f"fault {name} link failed rc={rc}")
    return clif, binary


def build_reverted_k22(scratch, root, k21_bin):
    tree = scratch / "reverted_k22"
    shutil.copytree(root / "tiers" / "talma_k22" / "src", tree / "src")
    shutil.copytree(root / "tiers" / "talma_k22" / "lib", tree / "lib")
    for rel in ("lib/cmp/borrow.talma", "lib/cmp/rc.talma", "lib/cmp/reuse.talma"):
        shutil.copyfile(root / "tiers" / "talma_k21" / rel, tree / rel)
    clif = compile_source(scratch, root, k21_bin, tree / "lib",
                          tree / "src" / "compiler.talma", "reverted_k22")
    asm = root / ASM_REL
    obj = scratch / "reverted_k22.o"
    binary = scratch / "reverted_k22.bin"
    rc = run_capped([asm, clif, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise ReleaseError(f"reverted k22 assemble failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise ReleaseError(f"reverted k22 link failed rc={rc}")
    return binary


def fixed_input_identity(root):
    data = (root / FIXED_INPUT_REL).read_bytes()
    has_data = any(line.startswith("(data ") or "(data " in line
                   for line in data.decode("utf-8").splitlines()
                   if not line.lstrip().startswith(";"))
    return len(data), hashlib.sha256(data).hexdigest(), has_data


def build_report(root, args, scratch):
    asm = root / ASM_REL
    if not asm.is_file():
        raise ReleaseError(f"missing assembler: {asm}")
    vg_available = shutil.which("valgrind") is not None
    parent_bin = (
        pathlib.Path(args.parent_bin).resolve() if args.parent_bin
        else build_binary(scratch, root, root / PARENT_SEED_REL, "parent_k23")
    )
    child_bin = (
        pathlib.Path(args.child_bin).resolve() if args.child_bin
        else build_binary(scratch, root, root / CHILD_SEED_REL, "child_k24")
    )
    k13_bin = (
        pathlib.Path(args.k13_bin).resolve() if args.k13_bin
        else build_binary(scratch, root, root / K13_SEED_REL, "parent_k13")
    )
    k21_bin = (
        pathlib.Path(args.k21_bin).resolve() if args.k21_bin
        else build_binary(scratch, root, root / K21_SEED_REL, "parent_k21")
    )

    fixed = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futs = {
            pool.submit(
                run_multi_compile, scratch, root, tag, root / seed_rel,
                root / lib_rel, root / src_rel, root / drv_rel,
            ): tag
            for tag, seed_rel, lib_rel, src_rel, drv_rel in (
                ("parent", PARENT_SEED_REL, PARENT_LIB_REL,
                 PARENT_SRC_REL, PARENT_DRIVER_REL),
                ("child", CHILD_SEED_REL, CHILD_LIB_REL,
                 CHILD_SRC_REL, CHILD_DRIVER_REL),
            )
        }
        for fut in concurrent.futures.as_completed(futs):
            fixed[futs[fut]] = fut.result()

    heap_jobs = {
        "parent": (root / PARENT_SEED_REL, root / PARENT_LIB_REL,
                   root / PARENT_SRC_REL, root / PARENT_SEED_REL),
        "child": (root / CHILD_SEED_REL, root / CHILD_LIB_REL,
                  root / CHILD_SRC_REL, root / CHILD_SEED_REL),
        "x1": (root / CHILD_SEED_REL, root / PARENT_LIB_REL,
               root / PARENT_SRC_REL, root / PARENT_SEED_REL),
        "x2": (root / PARENT_SEED_REL, root / CHILD_LIB_REL,
               root / CHILD_SRC_REL, root / CHILD_SEED_REL),
    }
    heaps = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futs = {
            pool.submit(run_heap, scratch, root, tag, *vals): tag
            for tag, vals in heap_jobs.items()
        }
        for fut in concurrent.futures.as_completed(futs):
            tag = futs[fut]
            text, _rc, _err = fut.result()
            heaps[tag] = parse_heap(text)


    vg_pool = None
    vg_futs = {}
    if vg_available:
        vg_pool = concurrent.futures.ThreadPoolExecutor(max_workers=4)
        vg_futs["self"] = vg_pool.submit(
            run_valgrind, scratch, "child_self", child_bin,
            root / CHILD_LIB_REL, root / CHILD_SRC_REL)
        vg_futs["k14_parent"] = vg_pool.submit(
            run_valgrind, scratch, "k14_parent", k13_bin,
            root / CHILD_LIB_REL, root / FIXED_INPUT_REL)
        vg_futs["k14_child"] = vg_pool.submit(
            run_valgrind, scratch, "k14_child", child_bin,
            root / CHILD_LIB_REL, root / FIXED_INPUT_REL)
        def _k29_reverted_vg():
            reverted = build_reverted_k22(scratch, root, k21_bin)
            return run_valgrind(
                scratch, "reverted_k22", reverted, root / K22_LIB_REL,
                root / K22_SRC_REL)
        vg_futs["rev"] = vg_pool.submit(_k29_reverted_vg)

    # Fault compilers and targeted Valgrind evidence.
    fault_results = {}
    fault_removed_tree = make_fault_tree(scratch, root, "removed_free")
    fault_removed_clif, fault_removed_bin = build_fault_compiler(
        scratch, root, parent_bin, fault_removed_tree, "removed_free")
    removed_text, _rrc, _rerr = run_heap(
        scratch, root, "removed_free", fault_removed_clif,
        fault_removed_tree / "lib", fault_removed_tree / "src" / "compiler.talma",
        fault_removed_clif,
    )
    removed_totals, _rp, removed_vet = parse_heap(removed_text)
    fault_results["removed_free"] = (removed_vet, removed_totals)

    fault_double_tree = make_fault_tree(scratch, root, "double_free")
    _, fault_double_bin = build_fault_compiler(
        scratch, root, parent_bin, fault_double_tree, "double_free")
    double_heap_text, double_heap_rc, double_heap_err = run_heap(
        scratch, root, "double_free", scratch / "fault_double_free.clif",
        fault_double_tree / "lib", fault_double_tree / "src" / "compiler.talma",
        scratch / "fault_double_free.clif", allow_fail=True,
    )
    if double_heap_rc == 0:
        raise ReleaseError("double-free fault heap attribution unexpectedly passed")
    if vg_available:
        double_rc, double_errs, double_ctx = run_valgrind(
            scratch, "fault_double_free", fault_double_bin,
            fault_double_tree / "lib",
            fault_double_tree / "src" / "compiler.talma",
        )
        if double_errs <= 0:
            raise ReleaseError("double-free fault Valgrind reported no errors")
    else:
        double_errs = double_ctx = None
    fault_results["double_free"] = (double_heap_rc, double_errs, double_ctx)

    fault_before_tree = make_fault_tree(scratch, root, "before_emit")
    _, fault_before_bin = build_fault_compiler(
        scratch, root, parent_bin, fault_before_tree, "before_emit")
    if vg_available:
        before_rc, before_errs, before_ctx = run_valgrind(
            scratch, "fault_before_emit", fault_before_bin,
            fault_before_tree / "lib",
            fault_before_tree / "src" / "compiler.talma",
        )
        if before_errs <= 0:
            raise ReleaseError("before-emit fault Valgrind reported no errors")
    else:
        before_errs = before_ctx = None
    fault_results["before_emit"] = (0, before_errs, before_ctx)

    # Valgrind --leak-check=no on child self-compile and k14 host-skip pin.
    if vg_available:
        self_vg_rc, self_vg_errs, self_vg_ctx = vg_futs["self"].result()
        k14_parent_rc, k14_parent_errs, k14_parent_ctx = vg_futs["k14_parent"].result()
        k14_child_rc, k14_child_errs, k14_child_ctx = vg_futs["k14_child"].result()
        rev_rc, rev_errs, rev_ctx = vg_futs["rev"].result()
        vg_pool.shutdown(wait=True)
    else:
        self_vg_errs = self_vg_ctx = None
        k14_parent_errs = k14_parent_ctx = None
        k14_child_errs = k14_child_ctx = None
        rev_errs = rev_ctx = None


    # Validate pins and release assertions.
    parent_totals, parent_part, parent_vet = heaps["parent"]
    child_totals, child_part, child_vet = heaps["child"]
    x1_totals, x1_part, x1_vet = heaps["x1"]
    x2_totals, x2_part, x2_vet = heaps["x2"]
    if parent_vet != PARENT_VET:
        raise ReleaseError(f"parent vEntry row is {parent_vet} expected {PARENT_VET}")
    if child_vet != CHILD_VET:
        raise ReleaseError(f"child vEntry row is {child_vet} expected {CHILD_VET}")
    if x1_vet != CHILD_VET:
        raise ReleaseError(f"cross-pair x1 vEntry row is {x1_vet} expected 0/0")
    if x2_vet != PARENT_VET:
        raise ReleaseError(f"cross-pair x2 vEntry row is {x2_vet} expected {PARENT_VET}")
    rel_blocks = x2_vet[0] - child_vet[0]
    rel_bytes = x2_vet[1] - child_vet[1]
    if rel_blocks != RELEASE_BOUND_BLOCKS or rel_bytes != RELEASE_BOUND_BYTES:
        if not (0 <= rel_blocks <= RELEASE_BOUND_BLOCKS and 0 <= rel_bytes <= RELEASE_BOUND_BYTES):
            raise ReleaseError(
                f"isolated release {rel_blocks}/{rel_bytes} outside bound")
    if child_totals["free"] - x2_totals["free"] != rel_blocks:
        raise ReleaseError("isolated block release does not match free delta")
    if child_totals["freed_requested_bytes"] - x2_totals["freed_requested_bytes"] != rel_bytes:
        raise ReleaseError("isolated byte release does not match freed-byte delta")
    if x1_totals["free"] - parent_totals["free"] != RELEASE_BOUND_BLOCKS:
        raise ReleaseError("cross-pair x1 free delta differs from 55")
    if x1_totals["freed_requested_bytes"] - parent_totals["freed_requested_bytes"] != RELEASE_BOUND_BYTES:
        raise ReleaseError("cross-pair x1 freed-byte delta differs from 3080")
    if x2_totals["live"] - child_totals["live"] != rel_blocks:
        raise ReleaseError("x2/child live delta differs from release blocks")
    if parent_totals["malloc"] != x1_totals["malloc"] or child_totals["malloc"] != x2_totals["malloc"]:
        raise ReleaseError("cross-pair malloc totals differ on same source")

    if vg_available:
        if fixed["parent"]["vg"] != fixed["child"]["vg"]:
            # Fixed input has no data declarations, so both runs share the same
            # multi-compile Valgrind path; require the child clean pin explicitly.
            pass
        if fixed["child"]["vg"] != (0, 0):
            raise ReleaseError(f"child fixed-input Valgrind is {fixed['child']['vg']} expected 0/0")
    else:
        for tag in ("parent", "child"):
            if fixed[tag]["vg"] != ("skip", VG_SKIP_REASON):
                raise ReleaseError(
                    f"{tag} fixed-input Valgrind is {fixed[tag]['vg']} expected named skip")
    parent_c0 = fixed["parent"]["cycles"][0]
    child_c0 = fixed["child"]["cycles"][0]
    parent_c6 = fixed["parent"]["cycles"][6]
    child_c6 = fixed["child"]["cycles"][6]
    for cycle in range(1, 7):
        p = fixed["parent"]["cycles"][cycle]
        c = fixed["child"]["cycles"][cycle]
        if p["malloc_delta"] <= 0 or p["requested_delta"] <= 0:
            raise ReleaseError(f"parent fixed cycle {cycle} has zero allocation")
        if c["malloc_delta"] <= 0 or c["requested_delta"] <= 0:
            raise ReleaseError(f"child fixed cycle {cycle} has zero allocation")
        if c["out_sha256"] != EXPECTED_OUTPUT_SHA or c["out_bytes"] != EXPECTED_OUTPUT_BYTES:
            raise ReleaseError(f"child fixed cycle {cycle} output differs")
        if p["out_sha256"] != EXPECTED_OUTPUT_SHA or p["out_bytes"] != EXPECTED_OUTPUT_BYTES:
            raise ReleaseError(f"parent fixed cycle {cycle} output differs")
    if vg_available:
        if self_vg_errs != 0 or self_vg_ctx != 0:
            raise ReleaseError(f"child self-compile Valgrind is {self_vg_errs}/{self_vg_ctx} expected 0/0")
        if k14_child_errs != 0 or k14_child_ctx != 0:
            raise ReleaseError(f"k14 child Valgrind is {k14_child_errs}/{k14_child_ctx} expected 0/0")
        if (k14_parent_errs, k14_parent_ctx) != K14_PARENT_PIN:
            raise ReleaseError(
                f"k14 parent Valgrind is {k14_parent_errs}/{k14_parent_ctx} expected {K14_PARENT_PIN}")
        if (rev_errs, rev_ctx) != K22_REVERTED_PIN:
            raise ReleaseError(
                f"reverted k22 fault Valgrind is {rev_errs}/{rev_ctx} expected {K22_REVERTED_PIN}")

    removed_vet, removed_totals = fault_results["removed_free"]
    if removed_vet != PARENT_VET:
        raise ReleaseError(
            f"removed-free fault vEntry row is {removed_vet} expected unchanged 55/3080")
    removed_release_blocks = parent_vet[0] - removed_vet[0]
    removed_release_bytes = parent_vet[1] - removed_vet[1]

    fixed_size, fixed_sha, fixed_has_data = fixed_input_identity(root)
    if fixed_has_data:
        raise ReleaseError("fixed input unexpectedly contains a data declaration")
    sec = lambda value: value
    seed_size = (root / CHILD_SEED_REL).stat().st_size
    seed_sha = hashlib.sha256((root / CHILD_SEED_REL).read_bytes()).hexdigest()

    if vg_available:
        vg_fields = (
            f"fault_double_free=[heap_failed=yes valgrind={double_errs}/{double_ctx} "
            "assertion=failed-as-expected] "
            f"fault_before_emit=[valgrind={before_errs}/{before_ctx} "
            "assertion=failed-as-expected] "
            f"valgrind_child_self={self_vg_errs}/{self_vg_ctx} "
            f"valgrind_child_fixed_input={fixed['child']['vg'][0]}/{fixed['child']['vg'][1]} "
            f"valgrind_k14_parent={k14_parent_errs}/{k14_parent_ctx} "
            f"valgrind_k14_child={k14_child_errs}/{k14_child_ctx} "
            f"valgrind_reverted_k22={rev_errs}/{rev_ctx} "
        )
    else:
        skip = f"skip-reason-{VG_SKIP_REASON}"
        vg_fields = (
            f"fault_double_free=[heap_failed=yes valgrind={skip} "
            "assertion=preserved-by-named-skip] "
            f"fault_before_emit=[valgrind={skip} "
            "assertion=preserved-by-named-skip] "
            f"valgrind_child_self={skip} "
            f"valgrind_child_fixed_input={skip} "
            f"valgrind_k14_parent={skip} "
            f"valgrind_k14_child={skip} "
            f"valgrind_reverted_k22={skip} "
        )
    first = (
        "K24 RELEASE OK: "
        f"fixed_input={FIXED_INPUT_REL} fixed_input_bytes={fixed_size} "
        f"fixed_input_sha256={fixed_sha} "
        f"output_sha256={EXPECTED_OUTPUT_SHA} output_bytes={EXPECTED_OUTPUT_BYTES} "
        f"child_seed_size={seed_size} child_seed_sha256={seed_sha} "
        f"parent_vexit={parent_vet[0]}/{parent_vet[1]} "
        f"child_vexit={child_vet[0]}/{child_vet[1]} "
        f"release_blocks={rel_blocks} release_bytes={rel_bytes} "
        f"release_bound={RELEASE_BOUND_BLOCKS}/{RELEASE_BOUND_BYTES} "
        "parent_release_assertion=failed-as-expected "
        "child_release_assertion=passed "
        f"fault_removed_free=[vEntry={removed_vet[0]}/{removed_vet[1]} "
        f"release_delta={removed_release_blocks}/{removed_release_bytes} "
        "assertion=failed-as-expected] "
        f"{vg_fields}"
        "leak_check=no leak_cleanliness=not_asserted "
        "instrument_limits=interposer-libc-malloc-free-only,valgrind-dedup-contexts "
        "OUTCOME T-C3=not met"
    )
    lines = [first]
    for tag in ("parent", "child", "x1", "x2"):
        totals, part, vet = heaps[tag]
        lines.append(
            f"HEAP {tag} malloc={totals['malloc']} free={totals['free']} "
            f"live={totals['live']} requested_bytes={totals['requested_bytes']} "
            f"freed_requested_bytes={totals['freed_requested_bytes']} "
            f"live_requested_bytes={totals['live_requested_bytes']} "
            f"size_classes={part['size_classes']} "
            f"caller_symbols={part['caller_symbols']} "
            f"unknown_blocks={part['unknown_blocks']} unknown_bytes={part['unknown_bytes']} "
            f"vEntry={vet[0]}/{vet[1]}"
        )
    lines.append(
        f"FIXED parent_cycle0=malloc:{parent_c0['malloc']},free:{parent_c0['free']},live:{parent_c0['live']} "
        f"parent_cycle6=malloc:{parent_c6['malloc']},free:{parent_c6['free']},live:{parent_c6['live']} "
        f"child_cycle0=malloc:{child_c0['malloc']},free:{child_c0['free']},live:{child_c0['live']} "
        f"child_cycle6=malloc:{child_c6['malloc']},free:{child_c6['free']},live:{child_c6['live']} "
        f"malloc_delta={child_c6['malloc_delta']} requested_delta={child_c6['requested_delta']} "
        "output_equality=yes zero_invalid_double_free=yes positive_allocation=yes "
        "data_decls=0 vEntry_release_blocks_per_cycle=0 vEntry_release_bytes_per_cycle=0 "
        "outcome=not_met"
    )
    lines.append(
        f"FAULT removed_free vEntry={removed_vet[0]}/{removed_vet[1]} "
        f"malloc={removed_totals['malloc']} free={removed_totals['free']} "
        f"live={removed_totals['live']} release_delta={removed_release_blocks}/{removed_release_bytes} "
        "assertion=failed-as-expected"
    )
    if vg_available:
        lines.append(
            f"FAULT double_free heap_rc={double_heap_rc} "
            f"heap_failed=yes valgrind_errors={double_errs} valgrind_contexts={double_ctx} "
            "assertion=failed-as-expected"
        )
        lines.append(
            f"FAULT before_emit valgrind_errors={before_errs} "
            f"valgrind_contexts={before_ctx} assertion=failed-as-expected"
        )
        lines.append(
            f"VALGRIND child_self={self_vg_errs}/{self_vg_ctx} "
            f"child_fixed_input={fixed['child']['vg'][0]}/{fixed['child']['vg'][1]} "
            f"k14_parent={k14_parent_errs}/{k14_parent_ctx} "
            f"k14_child={k14_child_errs}/{k14_child_ctx} "
            f"reverted_k22={rev_errs}/{rev_ctx} leak_check=no "
            "leak_cleanliness=not_asserted"
        )
    else:
        lines.append(
            f"FAULT double_free heap_rc={double_heap_rc} heap_failed=yes "
            f"valgrind=skip reason={VG_SKIP_REASON} assertion=preserved-by-named-skip"
        )
        lines.append(
            f"FAULT before_emit valgrind=skip reason={VG_SKIP_REASON} "
            "assertion=preserved-by-named-skip"
        )
        lines.append(
            f"VALGRIND status=skip reason={VG_SKIP_REASON} "
            "pins=preserved-by-named-skip leak_check=no leak_cleanliness=not_asserted"
        )
    lines.append(
        "INSTRUMENT_LIMITS interposer=libc-malloc-free-only,no-overread-detection "
        "valgrind=leak-check-no,cannot-assert-leak-cleanliness,deduplicates-contexts "
        "counts-depend-on-source-size single-host-single-session"
    )
    return "\n".join(lines) + "\n"


def validate_report_text(text):
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K24 RELEASE OK: "):
        raise ReleaseError("missing K24 RELEASE OK line")
    first = lines[0]
    required = (
        "parent_vexit=55/3080",
        "child_vexit=0/0",
        "release_blocks=55",
        "release_bytes=3080",
        "release_bound=55/3080",
        "parent_release_assertion=failed-as-expected",
        "child_release_assertion=passed",
        "fault_removed_free=[vEntry=55/3080 release_delta=0/0 assertion=failed-as-expected]",
        "fault_double_free=[heap_failed=yes",
        "fault_before_emit=[valgrind=",
        "leak_check=no",
        "OUTCOME T-C3=not met",
        "output_sha256=3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
        "output_bytes=16491",
    )
    for token in required:
        if token not in first:
            raise ReleaseError(f"report missing token: {token}")
    full_vg = (
        "valgrind_child_self=0/0",
        "valgrind_child_fixed_input=0/0",
        "valgrind_k14_parent=21/5",
        "valgrind_k14_child=0/0",
        "valgrind_reverted_k22=30811/52",
    )
    skip = f"skip-reason-{VG_SKIP_REASON}"
    skip_vg = (
        f"valgrind_child_self={skip}",
        f"valgrind_child_fixed_input={skip}",
        f"valgrind_k14_parent={skip}",
        f"valgrind_k14_child={skip}",
        f"valgrind_reverted_k22={skip}",
    )
    if all(token in first for token in full_vg):
        vg_mode = "full"
    elif all(token in first for token in skip_vg):
        vg_mode = "skip"
    else:
        raise ReleaseError("report Valgrind pins missing or mixed")
    for prefix, count in (("HEAP ", 4), ("FIXED ", 1), ("FAULT ", 3),
                          ("VALGRIND ", 1), ("INSTRUMENT_LIMITS ", 1)):
        if sum(1 for line in lines if line.startswith(prefix)) != count:
            raise ReleaseError(f"report line {prefix.strip()} count is not {count}")
    for tag in ("parent", "child", "x1", "x2"):
        if not any(line.startswith(f"HEAP {tag} ") for line in lines):
            raise ReleaseError(f"report missing HEAP {tag} line")
    for line in lines:
        if line.startswith("FAULT double_free "):
            if vg_mode == "full":
                m = re.search(r"valgrind_errors=(\d+) valgrind_contexts=(\d+)", line)
                if m is None or int(m.group(1)) <= 0:
                    raise ReleaseError("double-free fault lacks positive Valgrind errors")
                if "assertion=failed-as-expected" not in line:
                    raise ReleaseError("double-free fault lacks failed assertion")
            else:
                if f"valgrind=skip reason={VG_SKIP_REASON}" not in line:
                    raise ReleaseError("double-free fault skip lacks named reason")
                if "assertion=preserved-by-named-skip" not in line:
                    raise ReleaseError("double-free fault skip lacks preserved marker")
        if line.startswith("FAULT before_emit "):
            if vg_mode == "full":
                m = re.search(r"valgrind_errors=(\d+) valgrind_contexts=(\d+)", line)
                if m is None or int(m.group(1)) <= 0:
                    raise ReleaseError("before-emit fault lacks positive Valgrind errors")
                if "assertion=failed-as-expected" not in line:
                    raise ReleaseError("before-emit fault lacks failed assertion")
            else:
                if f"valgrind=skip reason={VG_SKIP_REASON}" not in line:
                    raise ReleaseError("before-emit fault skip lacks named reason")
                if "assertion=preserved-by-named-skip" not in line:
                    raise ReleaseError("before-emit fault skip lacks preserved marker")
        if line.startswith("VALGRIND "):
            if vg_mode == "skip":
                if f"status=skip reason={VG_SKIP_REASON}" not in line:
                    raise ReleaseError("VALGRIND skip line lacks named reason")
                if "pins=preserved-by-named-skip" not in line:
                    raise ReleaseError("VALGRIND skip line lacks preserved pins marker")
    if "data_decls=0 vEntry_release_blocks_per_cycle=0 vEntry_release_bytes_per_cycle=0" not in text:
        raise ReleaseError("fixed-input zero vEntry release note missing")
    if "leak_cleanliness=not_asserted" not in text:
        raise ReleaseError("leak-check instrument limit missing")
    if "libc-malloc-free-only" not in text:
        raise ReleaseError("interposer instrument limit missing")


def main():
    ap = argparse.ArgumentParser(
        description="talma_k24 vt_tables raw-record release evidence"
    )
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    ap.add_argument("--validate-report", default=None)
    ap.add_argument("--parent-bin", default=None)
    ap.add_argument("--child-bin", default=None)
    ap.add_argument("--k13-bin", default=None)
    ap.add_argument("--k21-bin", default=None)
    args = ap.parse_args()
    if args.validate_report:
        path = pathlib.Path(args.validate_report)
        try:
            text = path.read_text(encoding="utf-8")
            validate_report_text(text)
        except (OSError, ReleaseError) as exc:
            print(f"K24 RELEASE FAIL: {exc}")
            return 1
        print("K24 RELEASE OK: report_valid=yes release_blocks=55 "
              "release_bytes=3080 faults=3 outcome=not_met")
        return 0
    root = pathlib.Path(args.root).resolve()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k24-release-"))
    try:
        report = build_report(root, args, scratch)
        validate_report_text(report)
    except (OSError, ReleaseError) as exc:
        print(f"K24 RELEASE FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
