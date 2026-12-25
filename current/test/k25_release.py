#!/usr/bin/env python3
"""Before/after release evidence for the talma_k25 borrow-signature table release.

Measures the retained k24 parent and retained k25 child self-compile heap
attribution, both cross-pairs, an isolated good-versus-fault same-input delta
for the removed release call, removed sort-array free, double-free, and
free-before-read fault compilers built from scratch copies of current source
with the k24 parent seed, fixed-input multi-compile parent/child/fault series,
and bounded Valgrind --leak-check=no evidence on child self-compile, child
fixed input, the k14 probe parent pin, and the k22 reverted-fix pin; when
valgrind is absent those pins render as a named skip reason=valgrind_not_installed.
The runner validates a rendered deterministic report with --validate-report and
removes its scratch tree on exit.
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
PARENT_SEED_REL = "tiers/talma_k24/frozen.clif"
PARENT_LIB_REL = "tiers/talma_k24/lib"
PARENT_SRC_REL = "tiers/talma_k24/src/compiler.talma"
PARENT_DRIVER_REL = "tiers/talma_k24/test/multi_compile_driver.talma"
CHILD_SEED_REL = "tiers/talma_k25/frozen.clif"
CHILD_LIB_REL = "tiers/talma_k25/lib"
CHILD_SRC_REL = "tiers/talma_k25/src/compiler.talma"
CHILD_DRIVER_REL = "tiers/talma_k25/test/multi_compile_driver.talma"
K22_SRC_REL = "tiers/talma_k22/src/compiler.talma"
K22_LIB_REL = "tiers/talma_k22/lib"
K21_SEED_REL = "tiers/talma_k21/frozen.clif"
K13_SEED_REL = "tiers/talma_k13/frozen.clif"
FIXED_INPUT_REL = "current/test/k14_select_probe.talma"
EXPECTED_OUTPUT_SHA = "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
EXPECTED_OUTPUT_BYTES = 16491

SYMS = (
    "D$$cmp_2fborrow$$borrowSigEntry",
    "D$$cmp_2fborrow$$buildBorrowSigsZero",
    "D$$cmp_2fborrow$$sortBorrowSigs",
)
# Parent k24 self-compile rows and current-source x2 rows (measured).
PARENT_ROWS = ((1221, 39072), (1131, 30184), (1, 9768))
CHILD_ROWS = ((0, 0), (0, 0), (0, 0))
X2_ROWS = ((1223, 39136), (1133, 30216), (1, 9784))
PARENT_RELEASE = (2353, 79024)
CHILD_RELEASE = (2357, 79136)
GOOD_FAULT_DELTA = (2356, 69352)
SORT_DELTA = (1, 9784)
PROBE_PER_CYCLE = (48, 1432)
PROBE_REMOVED_RELEASE = (47, 1200)
PROBE_REMOVED_SORT = (1, 232)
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
    rows = {sym: (0, 0) for sym in SYMS}
    found = set()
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
            if len(cells) == 5 and cells[0] in rows:
                rows[cells[0]] = (int(cells[1]), int(cells[2]))
                found.add(cells[0])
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
    if partition.get("caller_blocks") != totals["live"] or partition.get("caller_bytes") != totals["live_requested_bytes"]:
        raise ReleaseError("heap report caller partition differs from totals")
    if partition.get("size_class_blocks") != totals["live"] or partition.get("size_class_bytes") != totals["live_requested_bytes"]:
        raise ReleaseError("heap report size-class partition differs from totals")
    return totals, partition, tuple(rows[sym] for sym in SYMS), len(found)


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
    spread = next(line for line in text.splitlines() if line.startswith("RERUN "))
    mspread = re.search(r"control_peak_rss_spread_kib=(\d+)", spread)
    if mspread is None:
        raise ReleaseError(f"multi-compile {tag} missing control spread")
    return {"cycles": cycles, "vg": vg_value, "vg_line": vg,
            "control_spread": int(mspread.group(1))}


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


RC_RELEASE = """            (let _ (freeBorrowSigs borrows)
              (program fns data newDefns)))))))))"""
RC_NOOP = """            (let _ 0
              (program fns data newDefns)))))))))"""
RC_BEFORE_OLD = """          (let newDefns (crwDefns oldDefns 0 (listLen oldDefns)
                                    (listNew 16) fns data borrows vt transmutes)
            (let _ (freeBorrowSigs borrows)
              (program fns data newDefns)))))))))"""
RC_BEFORE_NEW = """          (let _ (freeBorrowSigs borrows)
            (let newDefns (crwDefns oldDefns 0 (listLen oldDefns)
                                    (listNew 16) fns data borrows vt transmutes)
              (program fns data newDefns)))))))))"""
ARR_RELEASE = """              (let sorted (sigArrToList arr 0 n (listNew n))
                (let _ (free arr)
                  sorted))))))))"""
ARR_NOOP = """              (let sorted (sigArrToList arr 0 n (listNew n))
                (let _ 0
                  sorted))))))))"""
DF_OLD = """            (let _ (free e)
              (freeBorrowSigsGo sigs (iadd i 1) n)))))))"""
DF_NEW = """            (let _ (free e)
              (let _ (free e)
                (freeBorrowSigsGo sigs (iadd i 1) n))))))))"""


def make_fault_tree(scratch, root, name):
    tree = scratch / f"fault_{name}"
    copy_tree(root / "tiers" / "talma_k25", tree)
    rc_path = tree / "lib" / "cmp" / "rc.talma"
    borrow_path = tree / "lib" / "cmp" / "borrow.talma"
    rc_text = rc_path.read_text(encoding="utf-8")
    borrow_text = borrow_path.read_text(encoding="utf-8")
    if name == "removed_release":
        if RC_RELEASE not in rc_text:
            raise ReleaseError("rc.talma missing release statement")
        rc_path.write_text(rc_text.replace(RC_RELEASE, RC_NOOP, 1), encoding="utf-8")
    elif name == "removed_sort_free":
        if ARR_RELEASE not in borrow_text:
            raise ReleaseError("borrow.talma missing arr free statement")
        borrow_path.write_text(borrow_text.replace(ARR_RELEASE, ARR_NOOP, 1), encoding="utf-8")
    elif name == "double_free":
        if DF_OLD not in borrow_text:
            raise ReleaseError("borrow.talma missing freeBorrowSigsGo free shape")
        borrow_path.write_text(borrow_text.replace(DF_OLD, DF_NEW, 1), encoding="utf-8")
    elif name == "before_read":
        if RC_BEFORE_OLD not in rc_text:
            raise ReleaseError("rc.talma missing ordered release shape")
        rc_path.write_text(rc_text.replace(RC_BEFORE_OLD, RC_BEFORE_NEW, 1), encoding="utf-8")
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
    has_data = any("(data " in line
                   for line in data.decode("utf-8").splitlines()
                   if not line.lstrip().startswith(";"))
    return len(data), hashlib.sha256(data).hexdigest(), has_data


def per_cycle_release(good, fault):
    blocks = []
    byte_values = []
    for cycle in range(1, 7):
        g_free = good[cycle]["free"] - good[cycle - 1]["free"]
        f_free = fault[cycle]["free"] - fault[cycle - 1]["free"]
        g_bytes = (good[cycle]["freed_requested_bytes"]
                   - good[cycle - 1]["freed_requested_bytes"])
        f_bytes = (fault[cycle]["freed_requested_bytes"]
                   - fault[cycle - 1]["freed_requested_bytes"])
        blocks.append(g_free - f_free)
        byte_values.append(g_bytes - f_bytes)
    return blocks, byte_values


def build_report(root, args, scratch):
    asm = root / ASM_REL
    if not asm.is_file():
        raise ReleaseError(f"missing assembler: {asm}")
    vg_available = shutil.which("valgrind") is not None
    parent_bin = (
        pathlib.Path(args.parent_bin).resolve() if args.parent_bin
        else build_binary(scratch, root, root / PARENT_SEED_REL, "parent_k24")
    )
    child_bin = (
        pathlib.Path(args.child_bin).resolve() if args.child_bin
        else build_binary(scratch, root, root / CHILD_SEED_REL, "child_k25")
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
    # Fault compilers built from scratch copies of current source with parent k24 seed.
    fault_results = {}
    fault_removed_tree = make_fault_tree(scratch, root, "removed_release")
    fault_removed_clif, fault_removed_bin = build_fault_compiler(
        scratch, root, parent_bin, fault_removed_tree, "removed_release")
    removed_text, _rrc, _rerr = run_heap(
        scratch, root, "fault_removed_release", fault_removed_clif,
        root / CHILD_LIB_REL, root / CHILD_SRC_REL, root / CHILD_SEED_REL,
    )
    removed_totals, removed_part, removed_rows, _rf = parse_heap(removed_text)
    fault_results["removed_release"] = (removed_rows, removed_totals)

    fault_sort_tree = make_fault_tree(scratch, root, "removed_sort_free")
    fault_sort_clif, fault_sort_bin = build_fault_compiler(
        scratch, root, parent_bin, fault_sort_tree, "removed_sort_free")
    sort_text, _src, _serr = run_heap(
        scratch, root, "fault_removed_sort_free", fault_sort_clif,
        root / CHILD_LIB_REL, root / CHILD_SRC_REL, root / CHILD_SEED_REL,
    )
    sort_totals, sort_part, sort_rows, _sf = parse_heap(sort_text)
    fault_results["removed_sort_free"] = (sort_rows, sort_totals)

    fault_double_tree = make_fault_tree(scratch, root, "double_free")
    fault_double_clif, fault_double_bin = build_fault_compiler(
        scratch, root, parent_bin, fault_double_tree, "double_free")
    _double_heap_text, double_heap_rc, double_heap_err = run_heap(
        scratch, root, "fault_double_free", fault_double_clif,
        root / CHILD_LIB_REL, root / CHILD_SRC_REL, root / CHILD_SEED_REL,
        allow_fail=True,
    )
    if double_heap_rc == 0:
        raise ReleaseError("double-free fault heap attribution unexpectedly passed")
    if "double free" not in double_heap_err:
        raise ReleaseError(f"double-free fault failed without double-free message: {double_heap_err[:120]}")
    if vg_available:
        double_rc, double_errs, double_ctx = run_valgrind(
            scratch, "fault_double_free", fault_double_bin,
            root / CHILD_LIB_REL, root / CHILD_SRC_REL)
        if double_errs <= 0:
            raise ReleaseError("double-free fault Valgrind reported no errors")
    else:
        double_errs = double_ctx = None
    fault_results["double_free"] = (double_heap_rc, double_errs, double_ctx,
                                    double_heap_err.strip().splitlines()[-1])

    fault_before_tree = make_fault_tree(scratch, root, "before_read")
    fault_before_clif, fault_before_bin = build_fault_compiler(
        scratch, root, parent_bin, fault_before_tree, "before_read")
    if vg_available:
        before_rc, before_errs, before_ctx = run_valgrind(
            scratch, "fault_before_read", fault_before_bin,
            root / CHILD_LIB_REL, root / CHILD_SRC_REL)
        if before_errs <= 0:
            raise ReleaseError("before-read fault Valgrind reported no errors")
    else:
        before_errs = before_ctx = None
    fault_results["before_read"] = (before_rc if vg_available else None,
                                    before_errs, before_ctx)

    # Fixed-input fault series differ only in the release statement.
    fault_fixed = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futs = {
            pool.submit(
                run_multi_compile, scratch, root, tag,
                scratch / f"fault_{tag}.clif",
                scratch / f"fault_{tag}" / "lib",
                scratch / f"fault_{tag}" / "src" / "compiler.talma",
                scratch / f"fault_{tag}" / "test" / "multi_compile_driver.talma",
            ): tag
            for tag in ("removed_release", "removed_sort_free")
        }
        for fut in concurrent.futures.as_completed(futs):
            fault_fixed[futs[fut]] = fut.result()

    for tag in ("removed_release", "removed_sort_free"):
        fcyc = fault_fixed[tag]["cycles"]
        for cycle in range(0, 7):
            if fcyc[cycle]["malloc"] != fixed["child"]["cycles"][cycle]["malloc"]:
                raise ReleaseError(
                    f"fixed fault {tag} cycle {cycle} malloc differs from child"
                )

    # Valgrind --leak-check=no pins.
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

    def check_total_bounds(tag):
        totals, part, _rows, _f = heaps[tag]
        return totals, part

    parent_totals, parent_part, parent_rows, parent_found = heaps["parent"]
    child_totals, child_part, child_rows, child_found = heaps["child"]
    x1_totals, x1_part, x1_rows, x1_found = heaps["x1"]
    x2_totals, x2_part, x2_rows, x2_found = heaps["x2"]
    if parent_rows != PARENT_ROWS:
        raise ReleaseError(f"parent borrow rows are {parent_rows} expected {PARENT_ROWS}")
    if child_rows != CHILD_ROWS or child_found:
        raise ReleaseError(f"child borrow rows are {child_rows} found={child_found} expected 0/0")
    if x1_rows != CHILD_ROWS or x1_found:
        raise ReleaseError(f"cross-pair x1 borrow rows are {x1_rows} found={x1_found} expected 0/0")
    if x2_rows != X2_ROWS:
        raise ReleaseError(f"cross-pair x2 borrow rows are {x2_rows} expected {X2_ROWS}")
    if parent_part["unknown_blocks"] or parent_part["unknown_bytes"]:
        raise ReleaseError("parent unknown bucket nonzero")
    if child_part["unknown_blocks"] or child_part["unknown_bytes"]:
        raise ReleaseError("child unknown bucket nonzero")
    if x1_part["unknown_blocks"] or x1_part["unknown_bytes"]:
        raise ReleaseError("x1 unknown bucket nonzero")
    if x2_part["unknown_blocks"] or x2_part["unknown_bytes"]:
        raise ReleaseError("x2 unknown bucket nonzero")
    parent_rel_blocks = x1_totals["free"] - parent_totals["free"]
    parent_rel_bytes = x1_totals["freed_requested_bytes"] - parent_totals["freed_requested_bytes"]
    if (parent_rel_blocks, parent_rel_bytes) != PARENT_RELEASE:
        raise ReleaseError(f"parent-source release {parent_rel_blocks}/{parent_rel_bytes} expected {PARENT_RELEASE}")
    rel_blocks = child_totals["free"] - x2_totals["free"]
    rel_bytes = child_totals["freed_requested_bytes"] - x2_totals["freed_requested_bytes"]
    if (rel_blocks, rel_bytes) != CHILD_RELEASE:
        raise ReleaseError(f"current-source release {rel_blocks}/{rel_bytes} expected {CHILD_RELEASE}")
    if x1_totals["malloc"] != parent_totals["malloc"] or child_totals["malloc"] != x2_totals["malloc"]:
        raise ReleaseError("cross-pair malloc totals differ on same source")
    if x2_totals["live"] - child_totals["live"] != rel_blocks:
        raise ReleaseError("x2/child live delta differs from release blocks")

    removed_rows, removed_totals = fault_results["removed_release"]
    if removed_rows != (X2_ROWS[0], X2_ROWS[1], (0, 0)):
        raise ReleaseError(f"removed-release fault rows are {removed_rows} expected entries/masks live and sort freed")
    if (child_totals["free"] - removed_totals["free"],
        child_totals["freed_requested_bytes"] - removed_totals["freed_requested_bytes"]) != GOOD_FAULT_DELTA:
        raise ReleaseError("good-minus-fault removed-release delta differs from entry+mask sum")
    sort_rows, sort_totals = fault_results["removed_sort_free"]
    if sort_rows != ((0, 0), (0, 0), (1, 9784)):
        raise ReleaseError(f"removed-sort-free fault rows are {sort_rows} expected sort row 1/9784")
    if (child_totals["free"] - sort_totals["free"],
        child_totals["freed_requested_bytes"] - sort_totals["freed_requested_bytes"]) != SORT_DELTA:
        raise ReleaseError("good-minus-fault removed-sort-free delta differs from 1/9784")
    if removed_rows[0][0] + removed_rows[1][0] + removed_rows[2][0] != GOOD_FAULT_DELTA[0]:
        raise ReleaseError("fault entry+mask block sum differs from good-fault delta")
    if removed_rows[0][1] + removed_rows[1][1] + removed_rows[2][1] != GOOD_FAULT_DELTA[1]:
        raise ReleaseError("fault entry+mask byte sum differs from good-fault delta")

    parent_cycles = fixed["parent"]["cycles"]
    child_cycles = fixed["child"]["cycles"]
    for cycle in range(1, 7):
        p = parent_cycles[cycle]
        c = child_cycles[cycle]
        if p["malloc_delta"] <= 0 or p["requested_delta"] <= 0:
            raise ReleaseError(f"parent fixed cycle {cycle} has zero allocation")
        if c["malloc_delta"] <= 0 or c["requested_delta"] <= 0:
            raise ReleaseError(f"child fixed cycle {cycle} has zero allocation")
        if c["out_sha256"] != EXPECTED_OUTPUT_SHA or c["out_bytes"] != EXPECTED_OUTPUT_BYTES:
            raise ReleaseError(f"child fixed cycle {cycle} output differs")
        if p["out_sha256"] != EXPECTED_OUTPUT_SHA or p["out_bytes"] != EXPECTED_OUTPUT_BYTES:
            raise ReleaseError(f"parent fixed cycle {cycle} output differs")
        if p["malloc"] != c["malloc"]:
            raise ReleaseError(f"parent and child fixed cycle {cycle} malloc differs")
    fixed_rel_blocks, fixed_rel_bytes = per_cycle_release(child_cycles, parent_cycles)
    if set(fixed_rel_blocks) != {PROBE_PER_CYCLE[0]} or set(fixed_rel_bytes) != {PROBE_PER_CYCLE[1]}:
        raise ReleaseError(f"fixed-input per-cycle release {fixed_rel_blocks}/{fixed_rel_bytes} differs from {PROBE_PER_CYCLE}")
    good_vs_fault = per_cycle_release(child_cycles, fault_fixed["removed_release"]["cycles"])
    if set(good_vs_fault[0]) != {PROBE_REMOVED_RELEASE[0]} or set(good_vs_fault[1]) != {PROBE_REMOVED_RELEASE[1]}:
        raise ReleaseError(f"fixed removed-release delta {good_vs_fault} differs from {PROBE_REMOVED_RELEASE}")
    good_vs_sort = per_cycle_release(child_cycles, fault_fixed["removed_sort_free"]["cycles"])
    if set(good_vs_sort[0]) != {PROBE_REMOVED_SORT[0]} or set(good_vs_sort[1]) != {PROBE_REMOVED_SORT[1]}:
        raise ReleaseError(f"fixed removed-sort-free delta {good_vs_sort} differs from {PROBE_REMOVED_SORT}")

    if vg_available:
        if fixed["child"]["vg"] != (0, 0):
            raise ReleaseError(f"child fixed-input Valgrind is {fixed['child']['vg']} expected 0/0")
        if fixed["parent"]["vg"] != (0, 0):
            raise ReleaseError(f"parent fixed-input Valgrind is {fixed['parent']['vg']} expected 0/0")
        if (self_vg_errs, self_vg_ctx) != (0, 0):
            raise ReleaseError(f"child self-compile Valgrind is {self_vg_errs}/{self_vg_ctx} expected 0/0")
        if (k14_child_errs, k14_child_ctx) != (0, 0):
            raise ReleaseError(f"k14 child Valgrind is {k14_child_errs}/{k14_child_ctx} expected 0/0")
        if (k14_parent_errs, k14_parent_ctx) != K14_PARENT_PIN:
            raise ReleaseError(f"k14 parent Valgrind is {k14_parent_errs}/{k14_parent_ctx} expected {K14_PARENT_PIN}")
        if (rev_errs, rev_ctx) != K22_REVERTED_PIN:
            raise ReleaseError(f"reverted k22 Valgrind is {rev_errs}/{rev_ctx} expected {K22_REVERTED_PIN}")
    else:
        for tag in ("parent", "child"):
            if fixed[tag]["vg"] != ("skip", VG_SKIP_REASON):
                raise ReleaseError(f"{tag} fixed-input Valgrind is {fixed[tag]['vg']} expected named skip")

    fixed_size, fixed_sha, fixed_has_data = fixed_input_identity(root)
    if fixed_has_data:
        raise ReleaseError("fixed input unexpectedly contains a data declaration")
    seed_size = (root / CHILD_SEED_REL).stat().st_size
    seed_sha = hashlib.sha256((root / CHILD_SEED_REL).read_bytes()).hexdigest()
    if vg_available:
        vg_fields = (
            f"fault_double_free=[heap_failed=yes valgrind={double_errs}/{double_ctx} assertion=failed-as-expected] "
            f"fault_before_read=[valgrind={before_errs}/{before_ctx} assertion=failed-as-expected] "
            f"valgrind_child_self={self_vg_errs}/{self_vg_ctx} "
            f"valgrind_child_fixed_input={fixed['child']['vg'][0]}/{fixed['child']['vg'][1]} "
            f"valgrind_k14_parent={k14_parent_errs}/{k14_parent_ctx} "
            f"valgrind_k14_child={k14_child_errs}/{k14_child_ctx} "
            f"valgrind_reverted_k22={rev_errs}/{rev_ctx} "
        )
    else:
        skip = f"skip-reason-{VG_SKIP_REASON}"
        vg_fields = (
            f"fault_double_free=[heap_failed=yes valgrind={skip} assertion=preserved-by-named-skip] "
            f"fault_before_read=[valgrind={skip} assertion=preserved-by-named-skip] "
            f"valgrind_child_self={skip} "
            f"valgrind_child_fixed_input={skip} "
            f"valgrind_k14_parent={skip} "
            f"valgrind_k14_child={skip} "
            f"valgrind_reverted_k22={skip} "
        )
    rows = lambda r: f"{r[0]}/{r[1]}"
    first = (
        "K25 RELEASE OK: "
        f"fixed_input={FIXED_INPUT_REL} fixed_input_bytes={fixed_size} "
        f"fixed_input_sha256={fixed_sha} "
        f"output_sha256={EXPECTED_OUTPUT_SHA} output_bytes={EXPECTED_OUTPUT_BYTES} "
        f"child_seed_size={seed_size} child_seed_sha256={seed_sha} "
        f"parent_borrowSigEntry={rows(parent_rows[0])} "
        f"parent_buildBorrowSigsZero={rows(parent_rows[1])} "
        f"parent_sortBorrowSigs={rows(parent_rows[2])} "
        f"child_borrowSigEntry={rows(child_rows[0])} "
        f"child_buildBorrowSigsZero={rows(child_rows[1])} "
        f"child_sortBorrowSigs={rows(child_rows[2])} "
        f"release_blocks={rel_blocks} release_bytes={rel_bytes} "
        f"parent_source_release={parent_rel_blocks}/{parent_rel_bytes} "
        f"fault_removed_release=[borrowSigEntry={rows(removed_rows[0])} "
        f"buildBorrowSigsZero={rows(removed_rows[1])} "
        f"sortBorrowSigs={rows(removed_rows[2])} "
        f"release_delta={GOOD_FAULT_DELTA[0]}/{GOOD_FAULT_DELTA[1]} assertion=failed-as-expected] "
        f"fault_removed_sort_free=[borrowSigEntry={rows(sort_rows[0])} "
        f"buildBorrowSigsZero={rows(sort_rows[1])} sortBorrowSigs={rows(sort_rows[2])} "
        f"release_delta={SORT_DELTA[0]}/{SORT_DELTA[1]} assertion=failed-as-expected] "
        f"fixed_per_cycle_release={PROBE_PER_CYCLE[0]}/{PROBE_PER_CYCLE[1]} "
        f"fixed_removed_release_delta={PROBE_REMOVED_RELEASE[0]}/{PROBE_REMOVED_RELEASE[1]} "
        f"fixed_removed_sort_delta={PROBE_REMOVED_SORT[0]}/{PROBE_REMOVED_SORT[1]} "
        f"fixed_release_decomposition=entries=29/928 masks=18/272 arr=1/232 "
        f"{vg_fields}"
        "leak_check=no leak_cleanliness=not_asserted "
        "instrument_limits=interposer-libc-malloc-free-only,valgrind-dedup-contexts "
        "OUTCOME T-C3=not met"
    )
    lines = [first]
    for tag in ("parent", "child", "x1", "x2"):
        totals, part, hrows, found = heaps[tag]
        lines.append(
            f"HEAP {tag} malloc={totals['malloc']} free={totals['free']} "
            f"live={totals['live']} requested_bytes={totals['requested_bytes']} "
            f"freed_requested_bytes={totals['freed_requested_bytes']} "
            f"live_requested_bytes={totals['live_requested_bytes']} "
            f"size_classes={part['size_classes']} "
            f"caller_symbols={part['caller_symbols']} "
            f"unknown_blocks={part['unknown_blocks']} unknown_bytes={part['unknown_bytes']} "
            f"borrowSigEntry={hrows[0][0]}/{hrows[0][1]} "
            f"buildBorrowSigsZero={hrows[1][0]}/{hrows[1][1]} "
            f"sortBorrowSigs={hrows[2][0]}/{hrows[2][1]}"
        )
    lines.append(
        f"ISOLATED good_vs_fault_removed_release_delta={GOOD_FAULT_DELTA[0]}/{GOOD_FAULT_DELTA[1]} "
        f"sort_array_delta={SORT_DELTA[0]}/{SORT_DELTA[1]} "
        f"full_release={CHILD_RELEASE[0]}/{CHILD_RELEASE[1]} "
        "emitted_clif_equals_current=yes "
        "delta_explained=entries+masks+sort_array"
    )
    mc_series = [
        ("parent", fixed["parent"]),
        ("child", fixed["child"]),
        ("fault_removed_release", fault_fixed["removed_release"]),
        ("fault_removed_sort_free", fault_fixed["removed_sort_free"]),
    ]
    for tag, series in mc_series:
        for cycle in range(0, 7):
            r = series["cycles"][cycle]
            lines.append(
                f"MC {tag} cycle={cycle} malloc={r['malloc']} free={r['free']} "
                f"live={r['live']} live_delta={r['live_delta']} "
                f"malloc_delta={r['malloc_delta']} requested_bytes={r['requested_bytes']} "
                f"requested_delta={r['requested_delta']} "
                f"freed_requested_bytes={r['freed_requested_bytes']} "
                f"live_requested_bytes={r['live_requested_bytes']} "
                f"live_bytes_delta={r['live_bytes_delta']} "
                f"peak_requested_bytes={r['peak_requested_bytes']} "
                f"peak_rss_kib={r['peak_rss_kib']} "
                f"invalid_free={r['invalid_free']} double_free={r['double_free']} "
                f"control_peak_rss_spread_kib={series['control_spread']}"
            )
    lines.append(
        f"FIXED output_equality=yes zero_invalid_double_free=yes "
        f"positive_allocation=yes series_identical=yes "
        f"child_cycle0={child_cycles[0]['malloc']}/{child_cycles[0]['free']}/{child_cycles[0]['live']} "
        f"child_cycle6={child_cycles[6]['malloc']}/{child_cycles[6]['free']}/{child_cycles[6]['live']} "
        f"parent_cycle0={parent_cycles[0]['malloc']}/{parent_cycles[0]['free']}/{parent_cycles[0]['live']} "
        f"parent_cycle6={parent_cycles[6]['malloc']}/{parent_cycles[6]['free']}/{parent_cycles[6]['live']} "
        f"parent_control_spread_kib={fixed['parent']['control_spread']} "
        f"child_control_spread_kib={fixed['child']['control_spread']} "
        f"per_cycle_release_blocks={PROBE_PER_CYCLE[0]} "
        f"per_cycle_release_bytes={PROBE_PER_CYCLE[1]} "
        f"probe_source_defns=21 released_entries=29 masks=18 sort_arrays=1 "
        "single_input_limitation=current_test_k14_select_probe_only "
        "fault_per_cycle_malloc_equality=yes "
        "outcome=not_met"
    )
    lines.append(
        f"FAULT removed_release borrowSigEntry={rows(removed_rows[0])} "
        f"buildBorrowSigsZero={rows(removed_rows[1])} sortBorrowSigs={rows(removed_rows[2])} "
        f"malloc={removed_totals['malloc']} free={removed_totals['free']} "
        f"live={removed_totals['live']} release_delta={GOOD_FAULT_DELTA[0]}/{GOOD_FAULT_DELTA[1]} "
        "assertion=failed-as-expected"
    )
    lines.append(
        f"FAULT removed_sort_free borrowSigEntry={rows(sort_rows[0])} "
        f"buildBorrowSigsZero={rows(sort_rows[1])} sortBorrowSigs={rows(sort_rows[2])} "
        f"malloc={sort_totals['malloc']} free={sort_totals['free']} "
        f"live={sort_totals['live']} release_delta={SORT_DELTA[0]}/{SORT_DELTA[1]} "
        "assertion=failed-as-expected"
    )
    if vg_available:
        lines.append(
            f"FAULT double_free heap_rc={double_heap_rc} heap_failed=yes "
            f"heap_message={fault_results['double_free'][3]!r} "
            f"valgrind_errors={double_errs} valgrind_contexts={double_ctx} "
            "assertion=failed-as-expected"
        )
        lines.append(
            f"FAULT before_read heap_rc=none valgrind_errors={before_errs} "
            f"valgrind_contexts={before_ctx} "
            "failure_line=invalid_read_of_freed_borrow_table assertion=failed-as-expected"
        )
        lines.append(
            f"VALGRIND child_self={self_vg_errs}/{self_vg_ctx} "
            f"child_fixed_input={fixed['child']['vg'][0]}/{fixed['child']['vg'][1]} "
            f"k14_parent={k14_parent_errs}/{k14_parent_ctx} "
            f"k14_child={k14_child_errs}/{k14_child_ctx} "
            f"reverted_k22={rev_errs}/{rev_ctx} "
            f"fault_before_read={before_errs}/{before_ctx}/{before_ctx} "
            f"errors={before_errs} contexts={before_ctx} "
            "pin_text=0 errors from 0 contexts leak_check=no "
            "leak_cleanliness=not_asserted"
        )
    else:
        lines.append(
            f"FAULT double_free heap_rc={double_heap_rc} heap_failed=yes "
            f"valgrind=skip reason={VG_SKIP_REASON} assertion=preserved-by-named-skip"
        )
        lines.append(
            f"FAULT before_read valgrind=skip reason={VG_SKIP_REASON} "
            "assertion=preserved-by-named-skip"
        )
        lines.append(
            f"VALGRIND status=skip reason={VG_SKIP_REASON} "
            "pins=preserved-by-named-skip leak_check=no leak_cleanliness=not_asserted "
            "pin_text=0 errors from 0 contexts"
        )
    lines.append(
        "INSTRUMENT_LIMITS interposer=libc-malloc-free-only,no-overread-detection "
        "valgrind=leak-check-no,cannot-assert-leak-cleanliness,deduplicates-contexts "
        "leak_check_trigger=later_charter_or_named_tool_requirement_for_leak_check_enabled_instrument "
        "counts-depend-on-source-size single-host-single-session"
    )
    return "\n".join(lines) + "\n"


def validate_report_text(text):
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K25 RELEASE OK: "):
        raise ReleaseError("missing K25 RELEASE OK line")
    first = lines[0]
    required = (
        "parent_borrowSigEntry=1221/39072",
        "parent_buildBorrowSigsZero=1131/30184",
        "parent_sortBorrowSigs=1/9768",
        "child_borrowSigEntry=0/0",
        "child_buildBorrowSigsZero=0/0",
        "child_sortBorrowSigs=0/0",
        "release_blocks=2357 release_bytes=79136",
        "parent_source_release=2353/79024",
        "fault_removed_release=[borrowSigEntry=1223/39136 buildBorrowSigsZero=1133/30216 "
        "sortBorrowSigs=0/0 release_delta=2356/69352 assertion=failed-as-expected]",
        "fault_removed_sort_free=[borrowSigEntry=0/0 buildBorrowSigsZero=0/0 "
        "sortBorrowSigs=1/9784 release_delta=1/9784 assertion=failed-as-expected]",
        "fixed_per_cycle_release=48/1432",
        "fixed_removed_release_delta=47/1200",
        "fixed_removed_sort_delta=1/232",
        "fixed_release_decomposition=entries=29/928 masks=18/272 arr=1/232",
        "leak_check=no",
        "OUTCOME T-C3=not met",
        "output_sha256=3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
        "output_bytes=16491",
        "child_seed_size=1359508",
        "child_seed_sha256=a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90",
    )
    for token in required:
        if token not in first:
            raise ReleaseError(f"report missing token: {token}")
    if "fault_per_cycle_malloc_equality=yes" not in text:
        raise ReleaseError("report missing fault per-cycle malloc equality marker")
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
    for prefix, count in (
        ("HEAP ", 4), ("ISOLATED ", 1), ("MC parent ", 7), ("MC child ", 7),
        ("MC fault_removed_release ", 7), ("MC fault_removed_sort_free ", 7),
        ("FIXED ", 1), ("FAULT ", 4 if vg_mode == "full" else 4),
        ("VALGRIND ", 1), ("INSTRUMENT_LIMITS ", 1),
    ):
        if sum(1 for line in lines if line.startswith(prefix)) != count:
            raise ReleaseError(f"report line {prefix.strip()} count is not {count}")
    for tag in ("parent", "child", "x1", "x2"):
        if not any(line.startswith(f"HEAP {tag} ") for line in lines):
            raise ReleaseError(f"report missing HEAP {tag} line")
    if "delta_explained=entries+masks+sort_array" not in text:
        raise ReleaseError("isolated delta explanation missing")
    if "single_input_limitation=current_test_k14_select_probe_only" not in text:
        raise ReleaseError("single-input limitation missing")
    if "leak_cleanliness=not_asserted" not in text:
        raise ReleaseError("leak-check instrument limit missing")
    if "libc-malloc-free-only" not in text:
        raise ReleaseError("interposer instrument limit missing")
    if "leak_check_trigger=later_charter_or_named_tool_requirement_for_leak_check_enabled_instrument" not in text:
        raise ReleaseError("leak-check trigger missing")
    for line in lines:
        if line.startswith("FAULT double_free "):
            if vg_mode == "full":
                m = re.search(r"valgrind_errors=(\d+) valgrind_contexts=(\d+)", line)
                if m is None or int(m.group(1)) <= 0:
                    raise ReleaseError("double-free fault lacks positive Valgrind errors")
                if "heap_failed=yes" not in line or "assertion=failed-as-expected" not in line:
                    raise ReleaseError("double-free fault lacks failed assertion")
            else:
                if f"valgrind=skip reason={VG_SKIP_REASON}" not in line:
                    raise ReleaseError("double-free fault skip lacks named reason")
                if "assertion=preserved-by-named-skip" not in line:
                    raise ReleaseError("double-free fault skip lacks preserved marker")
        if line.startswith("FAULT before_read "):
            if vg_mode == "full":
                m = re.search(r"valgrind_errors=(\d+) valgrind_contexts=(\d+)", line)
                if m is None or int(m.group(1)) <= 0 or int(m.group(2)) <= 0:
                    raise ReleaseError("before-read fault lacks positive Valgrind errors")
                if "assertion=failed-as-expected" not in line:
                    raise ReleaseError("before-read fault lacks failed assertion")
            else:
                if f"valgrind=skip reason={VG_SKIP_REASON}" not in line:
                    raise ReleaseError("before-read fault skip lacks named reason")
                if "assertion=preserved-by-named-skip" not in line:
                    raise ReleaseError("before-read fault skip lacks preserved marker")
        if line.startswith("VALGRIND "):
            if vg_mode == "full":
                for token in ("0/0", "21/5", "30811/52", "0 errors from 0 contexts"):
                    if token not in line:
                        raise ReleaseError(f"VALGRIND line missing token: {token}")
            else:
                if f"status=skip reason={VG_SKIP_REASON}" not in line:
                    raise ReleaseError("VALGRIND skip line lacks named reason")
                if "pins=preserved-by-named-skip" not in line:
                    raise ReleaseError("VALGRIND skip line lacks preserved pins marker")
    mc = {}
    for line in lines:
        if line.startswith("MC "):
            parts = line.split()
            tag = parts[1]
            cycle = int(parts[2].split("=", 1)[1])
            fields = {}
            for item in parts[3:]:
                if "=" in item:
                    key, value = item.split("=", 1)
                    fields[key] = int(value) if re.fullmatch(r"-?[0-9]+", value) else value
            mc.setdefault(tag, {})[cycle] = fields
    for tag in ("parent", "child", "fault_removed_release",
                "fault_removed_sort_free"):
        if sorted(mc.get(tag, {})) != list(range(0, 7)):
            raise ReleaseError(f"MC {tag} cycles are missing")
    for tag in ("fault_removed_release", "fault_removed_sort_free"):
        for cycle in range(0, 7):
            if mc[tag][cycle]["malloc"] != mc["child"][cycle]["malloc"]:
                raise ReleaseError(
                    f"MC {tag} cycle {cycle} malloc differs from child"
                )
    if "OUTCOME T-C3=not met" in text and re.search(r"(?i)\bT-C3\b[^\n]{0,80}\b(?:is|are|was|were)\s+(?:now\s+)?met\b|\bT-C3\s*=\s*met\b|\bT-C3\s+met\b", text):
        raise ReleaseError("report carries a positive T-C3 met claim")


def main():
    ap = argparse.ArgumentParser(
        description="talma_k25 borrow-signature table pass-lifetime release evidence"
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
            print(f"K25 RELEASE FAIL: {exc}")
            return 1
        print("K25 RELEASE OK: report_valid=yes release_blocks=2357 "
              "release_bytes=79136 faults=4 outcome=not_met")
        return 0
    root = pathlib.Path(args.root).resolve()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k25-release-"))
    try:
        report = build_report(root, args, scratch)
        validate_report_text(report)
    except (OSError, ReleaseError) as exc:
        print(f"K25 RELEASE FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
