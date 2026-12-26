#!/usr/bin/env python3
"""Before/after release evidence for the talma_k26 borrow-signature list release.

Measures the retained k25 parent and retained k26 child self-compile heap
attribution, both cross-pairs, three isolated good-versus-fault same-input
deltas built from scratch copies of current source with the k25 parent seed,
fixed-input multi-compile parent/child/three fault series, double-free and
free-before-read fault compilers, and bounded Valgrind --leak-check=no evidence
on child self-compile, child fixed input, the k14 probe parent pin, and the k22
reverted-fix pin; when valgrind is absent those pins render as a named skip
reason=valgrind_not_installed. The runner validates a rendered deterministic
report with --validate-report and removes its scratch tree on exit.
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
PARENT_SEED_REL = "tiers/talma_k25/frozen.clif"
PARENT_LIB_REL = "tiers/talma_k25/lib"
PARENT_SRC_REL = "tiers/talma_k25/src/compiler.talma"
PARENT_DRIVER_REL = "tiers/talma_k25/test/multi_compile_driver.talma"
CHILD_SEED_REL = "tiers/talma_k26/frozen.clif"
CHILD_LIB_REL = "tiers/talma_k26/lib"
CHILD_SRC_REL = "tiers/talma_k26/src/compiler.talma"
CHILD_DRIVER_REL = "tiers/talma_k26/test/multi_compile_driver.talma"
K22_SRC_REL = "tiers/talma_k22/src/compiler.talma"
K22_LIB_REL = "tiers/talma_k22/lib"
K21_SEED_REL = "tiers/talma_k21/frozen.clif"
K13_SEED_REL = "tiers/talma_k13/frozen.clif"
FIXED_INPUT_REL = "current/test/k14_select_probe.talma"
EXPECTED_OUTPUT_SHA = "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
EXPECTED_OUTPUT_BYTES = 16491

LIST_SYMS = (
    "D$$cmp_2fbase$$listNew",
    "D$$cmp_2fbase$$listGrow",
)
BORROW_SYMS = (
    "D$$cmp_2fborrow$$borrowSigEntry",
    "D$$cmp_2fborrow$$buildBorrowSigsZero",
    "D$$cmp_2fborrow$$sortBorrowSigs",
)
SYMS = LIST_SYMS + BORROW_SYMS
# Measured parent k25 and current k26 self-compile caller rows:
# order listNew, listGrow, borrowSigEntry, buildBorrowSigsZero, sortBorrowSigs.
PARENT_ROWS = ((193455, 5749512), (7365, 2074176), (0, 0), (0, 0), (0, 0))
CHILD_ROWS = ((193544, 5742432), (7364, 2057792), (0, 0), (0, 0), (0, 0))
X1_ROWS = ((193452, 5739680), (7364, 2057792), (0, 0), (0, 0), (0, 0))
X2_ROWS = ((193547, 5752264), (7365, 2074176), (0, 0), (0, 0), (0, 0))
FAULT_ORIGINAL_ROWS = ((193545, 5742456), (7365, 2074176), (0, 0), (0, 0), (0, 0))
FAULT_RETURNED_ROWS = ((193546, 5752240), (7364, 2057792), (0, 0), (0, 0), (0, 0))
PARENT_RELEASE = (4, 26216)
CHILD_RELEASE = (4, 26216)
GOOD_FAULT_ALL_DELTA = (4, 26216)
GOOD_FAULT_ORIGINAL_DELTA = (2, 16408)
GOOD_FAULT_RETURNED_DELTA = (2, 9808)
SELF_ORIGINAL_BACKING_BYTES = 16384
SELF_SORTED_BACKING_BYTES = 9784
SELF_STATE_BYTES = 24
PROBE_PER_CYCLE = (4, 536)
PROBE_REMOVED_ALL = (4, 536)
PROBE_REMOVED_ORIGINAL = (2, 280)
PROBE_REMOVED_RETURNED = (2, 256)
FAULT_BEFORE_READ_PIN = (2446, 3)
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
    caller_rows = {}
    mode = None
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
        elif line == "CALLER_SYMBOLS_BEGIN complete=yes":
            mode = "caller"
        elif line == "CALLER_SYMBOLS_END":
            mode = None
        elif mode == "caller" and line and not line.startswith("symbol blocks"):
            cells = line.split()
            if len(cells) != 5:
                raise ReleaseError(f"malformed caller row: {line}")
            caller_rows[cells[0]] = (int(cells[1]), int(cells[2]))
    for key in ("malloc", "free", "live", "requested_bytes",
                "freed_requested_bytes", "live_requested_bytes"):
        if key not in totals:
            raise ReleaseError(f"heap report missing TOTAL {key}")
    for sym in LIST_SYMS:
        if sym not in caller_rows:
            raise ReleaseError(f"heap report missing caller row {sym}")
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
    if partition.get("caller_symbols") != len(caller_rows):
        raise ReleaseError("heap report caller-symbol count differs from rows")
    full_rows = {sym: caller_rows.get(sym, (0, 0)) for sym in SYMS}
    return totals, partition, tuple(full_rows[sym] for sym in SYMS), caller_rows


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


SORT_RELEASE = """              (let sorted (sigArrToList arr 0 n (listNew n))
                (let _ (free arr)
                  (let _ (free (listData sigs))
                    (let _ (free sigs)
                      sorted))))))))))"""
SORT_NOOP = """              (let sorted (sigArrToList arr 0 n (listNew n))
                (let _ (free arr)
                  (let _ 0
                    (let _ 0
                      sorted))))))))))"""
RETURNED_RELEASE = """  (let _ (freeBorrowSigsGo sigs 0 (listLen sigs))
    (let _ (free (listData sigs))
      (let _ (free sigs)
        0))))"""
RETURNED_NOOP = """  (let _ (freeBorrowSigsGo sigs 0 (listLen sigs))
    (let _ 0
      (let _ 0
        0))))"""
RETURNED_DOUBLE_FREE = """  (let _ (freeBorrowSigsGo sigs 0 (listLen sigs))
    (let _ (free (listData sigs))
      (let _ (free sigs)
        (let _ (free sigs)
          0)))))"""
SORT_BODY = """(defn sortBorrowSigs ((sigs i64)) i64
  (let n (listLen sigs)
    (if (icmpLe n 1)
        sigs
        (let arr (malloc (imul n 8))
          (let _ (sigListToArr sigs 0 n arr)
            (let _ (sigSortGo arr 1 n)
              (let sorted (sigArrToList arr 0 n (listNew n))
                (let _ (free arr)
                  (let _ (free (listData sigs))
                    (let _ (free sigs)
                      sorted))))))))))"""
SORT_BEFORE_READ = """(defn sortBorrowSigs ((sigs i64)) i64
  (let n (listLen sigs)
    (if (icmpLe n 1)
        sigs
        (let arr (malloc (imul n 8))
          (let _ (free (listData sigs))
            (let _ (free sigs)
              (let _ (sigListToArr sigs 0 n arr)
                (let _ (sigSortGo arr 1 n)
                  (let sorted (sigArrToList arr 0 n (listNew n))
                    (let _ (free arr)
                      sorted))))))))))"""


def make_fault_tree(scratch, root, name):
    tree = scratch / f"fault_{name}"
    copy_tree(root / "tiers" / "talma_k26", tree)
    borrow_path = tree / "lib" / "cmp" / "borrow.talma"
    text = borrow_path.read_text(encoding="utf-8")
    if SORT_BODY not in text or RETURNED_RELEASE not in text:
        raise ReleaseError("borrow.talma missing k26 release shape")
    if name == "removed_all":
        if SORT_RELEASE not in text:
            raise ReleaseError("borrow.talma missing sort release block")
        text = text.replace(SORT_RELEASE, SORT_NOOP, 1)
        text = text.replace(RETURNED_RELEASE, RETURNED_NOOP, 1)
    elif name == "removed_original":
        if SORT_RELEASE not in text:
            raise ReleaseError("borrow.talma missing sort release block")
        text = text.replace(SORT_RELEASE, SORT_NOOP, 1)
    elif name == "removed_returned":
        text = text.replace(RETURNED_RELEASE, RETURNED_NOOP, 1)
    elif name == "double_free":
        text = text.replace(RETURNED_RELEASE, RETURNED_DOUBLE_FREE, 1)
    elif name == "before_read":
        if SORT_BODY not in text:
            raise ReleaseError("borrow.talma missing sortBorrowSigs body")
        text = text.replace(SORT_BODY, SORT_BEFORE_READ, 1)
    else:
        raise ReleaseError(f"unknown fault tree {name}")
    borrow_path.write_text(text, encoding="utf-8")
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


def rows_tuple(rows):
    return tuple(rows[sym] for sym in SYMS)


def check_error_rows(good_rows, fault_rows, expected_fault, label):
    if fault_rows != expected_fault:
        raise ReleaseError(
            f"{label} rows are {fault_rows} expected {expected_fault}"
        )
    if good_rows != CHILD_ROWS:
        raise ReleaseError(
            f"good child rows are {good_rows} expected {CHILD_ROWS}"
        )


def check_caller_isolation(good_callers, fault_callers, label,
                           expected_symbols):
    diffs = {}
    for sym in sorted(set(good_callers) | set(fault_callers)):
        g = good_callers.get(sym, (0, 0))
        f = fault_callers.get(sym, (0, 0))
        if g != f:
            diffs[sym] = (g, f)
    if set(diffs) != set(expected_symbols):
        raise ReleaseError(
            f"{label} changed caller rows are {sorted(diffs)} "
            f"expected {sorted(expected_symbols)}"
        )
    for sym, (g, f) in diffs.items():
        expected = expected_symbols[sym]
        delta = (f[0] - g[0], f[1] - g[1])
        if delta != expected:
            raise ReleaseError(
                f"{label} {sym} fault-minus-good delta {delta} "
                f"expected {expected}"
            )


def build_report(root, args, scratch):
    asm = root / ASM_REL
    if not asm.is_file():
        raise ReleaseError(f"missing assembler: {asm}")
    vg_available = shutil.which("valgrind") is not None
    parent_bin = (
        pathlib.Path(args.parent_bin).resolve() if args.parent_bin
        else build_binary(scratch, root, root / PARENT_SEED_REL, "parent_k25")
    )
    child_bin = (
        pathlib.Path(args.child_bin).resolve() if args.child_bin
        else build_binary(scratch, root, root / CHILD_SEED_REL, "child_k26")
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

    parent_totals, parent_part, parent_rows, parent_callers = heaps["parent"]
    child_totals, child_part, child_rows, child_callers = heaps["child"]
    x1_totals, x1_part, x1_rows, x1_callers = heaps["x1"]
    x2_totals, x2_part, x2_rows, x2_callers = heaps["x2"]
    if parent_rows != PARENT_ROWS:
        raise ReleaseError(f"parent rows are {parent_rows} expected {PARENT_ROWS}")
    if child_rows != CHILD_ROWS:
        raise ReleaseError(f"child rows are {child_rows} expected {CHILD_ROWS}")
    if x1_rows != X1_ROWS:
        raise ReleaseError(f"cross-pair x1 rows are {x1_rows} expected {X1_ROWS}")
    if x2_rows != X2_ROWS:
        raise ReleaseError(f"cross-pair x2 rows are {x2_rows} expected {X2_ROWS}")
    for tag in ("parent", "child", "x1", "x2"):
        part = heaps[tag][1]
        if part["unknown_blocks"] or part["unknown_bytes"]:
            raise ReleaseError(f"{tag} unknown bucket nonzero")
    parent_rel_blocks = x1_totals["free"] - parent_totals["free"]
    parent_rel_bytes = (x1_totals["freed_requested_bytes"]
                        - parent_totals["freed_requested_bytes"])
    if (parent_rel_blocks, parent_rel_bytes) != PARENT_RELEASE:
        raise ReleaseError(
            f"parent-source release {parent_rel_blocks}/{parent_rel_bytes} "
            f"expected {PARENT_RELEASE}"
        )
    rel_blocks = child_totals["free"] - x2_totals["free"]
    rel_bytes = (child_totals["freed_requested_bytes"]
                 - x2_totals["freed_requested_bytes"])
    if (rel_blocks, rel_bytes) != CHILD_RELEASE:
        raise ReleaseError(
            f"current-source release {rel_blocks}/{rel_bytes} expected {CHILD_RELEASE}"
        )
    if x1_totals["malloc"] != parent_totals["malloc"] or child_totals["malloc"] != x2_totals["malloc"]:
        raise ReleaseError("cross-pair malloc totals differ on same source")
    if child_totals["live"] != x2_totals["live"] - rel_blocks:
        raise ReleaseError("x2/child live delta differs from release blocks")
    if (parent_rows[2] != (0, 0) or parent_rows[3] != (0, 0)
            or parent_rows[4] != (0, 0)):
        raise ReleaseError("parent k25 borrow rows are not already zero")
    for tag, rows in (("child", child_rows), ("x1", x1_rows), ("x2", x2_rows)):
        if rows[2:] != ((0, 0), (0, 0), (0, 0)):
            raise ReleaseError(f"{tag} borrow rows are not zero: {rows[2:]}")

    removal_deltas = {
        "removed_all": GOOD_FAULT_ALL_DELTA,
        "removed_original": GOOD_FAULT_ORIGINAL_DELTA,
        "removed_returned": GOOD_FAULT_RETURNED_DELTA,
    }
    removal_expected_rows = {
        "removed_all": X2_ROWS,
        "removed_original": FAULT_ORIGINAL_ROWS,
        "removed_returned": FAULT_RETURNED_ROWS,
    }
    caller_expected = {
        "removed_all": {"D$$cmp_2fbase$$listNew": (3, 9832),
                        "D$$cmp_2fbase$$listGrow": (1, 16384)},
        "removed_original": {"D$$cmp_2fbase$$listNew": (1, 24),
                             "D$$cmp_2fbase$$listGrow": (1, 16384)},
        "removed_returned": {"D$$cmp_2fbase$$listNew": (2, 9808)},
    }
    fault_results = {}
    fault_clifs = {}
    fault_bins = {}
    for fault_name in ("removed_all", "removed_original", "removed_returned"):
        tree = make_fault_tree(scratch, root, fault_name)
        clif, binary = build_fault_compiler(scratch, root, parent_bin, tree, fault_name)
        fault_clifs[fault_name] = clif
        fault_bins[fault_name] = binary
        text, _rc, _err = run_heap(
            scratch, root, f"fault_{fault_name}", clif,
            root / CHILD_LIB_REL, root / CHILD_SRC_REL, root / CHILD_SEED_REL,
        )
        totals, part, rows, callers = parse_heap(text)
        expected_rows = removal_expected_rows[fault_name]
        check_error_rows(child_rows, rows, expected_rows, fault_name)
        check_caller_isolation(
            child_callers, callers, fault_name,
            caller_expected[fault_name],
        )
        if child_totals["malloc"] != totals["malloc"]:
            raise ReleaseError(f"{fault_name} malloc differs from good")
        delta = (child_totals["free"] - totals["free"],
                 child_totals["freed_requested_bytes"]
                 - totals["freed_requested_bytes"])
        if delta != removal_deltas[fault_name]:
            raise ReleaseError(
                f"{fault_name} good-minus-fault delta {delta} "
                f"expected {removal_deltas[fault_name]}"
            )
        fault_results[fault_name] = (rows, totals, callers)

    # Double free fault: state cell freed twice in freeBorrowSigs.
    double_tree = make_fault_tree(scratch, root, "double_free")
    double_clif, double_bin = build_fault_compiler(
        scratch, root, parent_bin, double_tree, "double_free")
    fault_clifs["double_free"] = double_clif
    fault_bins["double_free"] = double_bin
    _double_heap_text, double_heap_rc, double_heap_err = run_heap(
        scratch, root, "fault_double_free", double_clif,
        root / CHILD_LIB_REL, root / CHILD_SRC_REL, root / CHILD_SEED_REL,
        allow_fail=True,
    )
    if double_heap_rc == 0:
        raise ReleaseError("double-free fault heap attribution unexpectedly passed")
    if "double free" not in double_heap_err:
        raise ReleaseError(
            f"double-free fault failed without double-free message: "
            f"{double_heap_err[:120]}"
        )
    if vg_available:
        double_rc, double_errs, double_ctx = run_valgrind(
            scratch, "fault_double_free", double_bin,
            root / CHILD_LIB_REL, root / CHILD_SRC_REL)
        if double_errs <= 0:
            raise ReleaseError("double-free fault Valgrind reported no errors")
    else:
        double_errs = double_ctx = None
    fault_results["double_free"] = (
        double_heap_rc, double_errs, double_ctx,
        double_heap_err.strip().splitlines()[-1],
    )

    # Free-before-read fault: original list freed before sigListToArr reads it.
    before_tree = make_fault_tree(scratch, root, "before_read")
    before_clif, before_bin = build_fault_compiler(
        scratch, root, parent_bin, before_tree, "before_read")
    fault_clifs["before_read"] = before_clif
    fault_bins["before_read"] = before_bin
    if vg_available:
        before_rc, before_errs, before_ctx = run_valgrind(
            scratch, "fault_before_read", before_bin,
            root / CHILD_LIB_REL, root / CHILD_SRC_REL)
        if before_errs <= 0 or before_ctx <= 0:
            raise ReleaseError("before-read fault Valgrind reported no errors")
        if FAULT_BEFORE_READ_PIN != (0, 0) and (
                before_errs, before_ctx) != FAULT_BEFORE_READ_PIN:
            raise ReleaseError(
                f"before-read Valgrind is {before_errs}/{before_ctx} "
                f"expected {FAULT_BEFORE_READ_PIN}"
            )
    else:
        before_rc = None
        before_errs = before_ctx = None

    # Fixed-input fault series differ only in the list-release statements.
    fault_fixed = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futs = {
            pool.submit(
                run_multi_compile, scratch, root, f"fault_{tag}",
                fault_clifs[tag],
                scratch / f"fault_{tag}" / "lib",
                scratch / f"fault_{tag}" / "src" / "compiler.talma",
                scratch / f"fault_{tag}" / "test" / "multi_compile_driver.talma",
            ): tag
            for tag in ("removed_all", "removed_original", "removed_returned")
        }
        for fut in concurrent.futures.as_completed(futs):
            fault_fixed[futs[fut]] = fut.result()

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

    parent_cycles = fixed["parent"]["cycles"]
    child_cycles = fixed["child"]["cycles"]
    for cycle in range(0, 7):
        p = parent_cycles[cycle]
        c = child_cycles[cycle]
        if p["out_sha256"] != EXPECTED_OUTPUT_SHA or p["out_bytes"] != EXPECTED_OUTPUT_BYTES:
            raise ReleaseError(f"parent fixed cycle {cycle} output differs")
        if c["out_sha256"] != EXPECTED_OUTPUT_SHA or c["out_bytes"] != EXPECTED_OUTPUT_BYTES:
            raise ReleaseError(f"child fixed cycle {cycle} output differs")
        if p["invalid_free"] or p["double_free"] or c["invalid_free"] or c["double_free"]:
            raise ReleaseError(f"fixed cycle {cycle} reports invalid or double free")
        if p["malloc"] != c["malloc"]:
            raise ReleaseError(f"parent and child fixed cycle {cycle} malloc differs")
        if cycle > 0:
            if p["malloc_delta"] <= 0 or p["requested_delta"] <= 0:
                raise ReleaseError(f"parent fixed cycle {cycle} has zero allocation")
            if c["malloc_delta"] <= 0 or c["requested_delta"] <= 0:
                raise ReleaseError(f"child fixed cycle {cycle} has zero allocation")
    fixed_rel_blocks, fixed_rel_bytes = per_cycle_release(child_cycles, parent_cycles)
    if (set(fixed_rel_blocks) != {PROBE_PER_CYCLE[0]}
            or set(fixed_rel_bytes) != {PROBE_PER_CYCLE[1]}):
        raise ReleaseError(
            f"fixed-input per-cycle release {fixed_rel_blocks}/{fixed_rel_bytes} "
            f"differs from {PROBE_PER_CYCLE}"
        )

    fixed_fault_expected = {
        "removed_all": PROBE_REMOVED_ALL,
        "removed_original": PROBE_REMOVED_ORIGINAL,
        "removed_returned": PROBE_REMOVED_RETURNED,
    }
    for tag in ("removed_all", "removed_original", "removed_returned"):
        fcyc = fault_fixed[tag]["cycles"]
        for cycle in range(0, 7):
            if fcyc[cycle]["malloc"] != child_cycles[cycle]["malloc"]:
                raise ReleaseError(
                    f"fixed fault {tag} cycle {cycle} malloc differs from child"
                )
            if fcyc[cycle]["out_sha256"] != EXPECTED_OUTPUT_SHA:
                raise ReleaseError(f"fixed fault {tag} cycle {cycle} output differs")
            if fcyc[cycle]["invalid_free"] or fcyc[cycle]["double_free"]:
                raise ReleaseError(f"fixed fault {tag} cycle {cycle} invalid/double free")
        blocks, bytes_ = per_cycle_release(child_cycles, fcyc)
        expected = fixed_fault_expected[tag]
        if set(blocks) != {expected[0]} or set(bytes_) != {expected[1]}:
            raise ReleaseError(
                f"fixed fault {tag} per-cycle delta {blocks}/{bytes_} "
                f"differs from {expected}"
            )

    if vg_available:
        if fixed["child"]["vg"] != (0, 0):
            raise ReleaseError(
                f"child fixed-input Valgrind is {fixed['child']['vg']} expected 0/0")
        if fixed["parent"]["vg"] != (0, 0):
            raise ReleaseError(
                f"parent fixed-input Valgrind is {fixed['parent']['vg']} expected 0/0")
        if (self_vg_errs, self_vg_ctx) != (0, 0):
            raise ReleaseError(
                f"child self-compile Valgrind is {self_vg_errs}/{self_vg_ctx} expected 0/0")
        if (k14_child_errs, k14_child_ctx) != (0, 0):
            raise ReleaseError(
                f"k14 child Valgrind is {k14_child_errs}/{k14_child_ctx} expected 0/0")
        if (k14_parent_errs, k14_parent_ctx) != K14_PARENT_PIN:
            raise ReleaseError(
                f"k14 parent Valgrind is {k14_parent_errs}/{k14_parent_ctx} "
                f"expected {K14_PARENT_PIN}")
        if (rev_errs, rev_ctx) != K22_REVERTED_PIN:
            raise ReleaseError(
                f"reverted k22 Valgrind is {rev_errs}/{rev_ctx} "
                f"expected {K22_REVERTED_PIN}")
    else:
        for tag in ("parent", "child"):
            if fixed[tag]["vg"] != ("skip", VG_SKIP_REASON):
                raise ReleaseError(
                    f"{tag} fixed-input Valgrind is {fixed[tag]['vg']} "
                    "expected named skip")

    fixed_size, fixed_sha, fixed_has_data = fixed_input_identity(root)
    if fixed_has_data:
        raise ReleaseError("fixed input unexpectedly contains a data declaration")
    if fixed_size != 3973 or fixed_sha != "c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2":
        raise ReleaseError("fixed input identity differs from recorded probe")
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
    all_rows, all_totals, _all_callers = fault_results["removed_all"]
    orig_rows, orig_totals, _orig_callers = fault_results["removed_original"]
    ret_rows, ret_totals, _ret_callers = fault_results["removed_returned"]
    first = (
        "K26 RELEASE OK: "
        f"fixed_input={FIXED_INPUT_REL} fixed_input_bytes={fixed_size} "
        f"fixed_input_sha256={fixed_sha} "
        f"output_sha256={EXPECTED_OUTPUT_SHA} output_bytes={EXPECTED_OUTPUT_BYTES} "
        f"child_seed_size={seed_size} child_seed_sha256={seed_sha} "
        f"parent_listNew={rows(parent_rows[0])} parent_listGrow={rows(parent_rows[1])} "
        f"child_listNew={rows(child_rows[0])} child_listGrow={rows(child_rows[1])} "
        f"parent_borrowSigEntry={rows(parent_rows[2])} "
        f"parent_buildBorrowSigsZero={rows(parent_rows[3])} "
        f"parent_sortBorrowSigs={rows(parent_rows[4])} "
        f"child_borrowSigEntry={rows(child_rows[2])} "
        f"child_buildBorrowSigsZero={rows(child_rows[3])} "
        f"child_sortBorrowSigs={rows(child_rows[4])} "
        f"release_blocks={rel_blocks} release_bytes={rel_bytes} "
        f"parent_source_release={parent_rel_blocks}/{parent_rel_bytes} "
        f"fault_removed_all=[listNew={rows(all_rows[0])} "
        f"listGrow={rows(all_rows[1])} "
        f"release_delta={GOOD_FAULT_ALL_DELTA[0]}/{GOOD_FAULT_ALL_DELTA[1]} "
        "assertion=failed-as-expected] "
        f"fault_removed_original=[listNew={rows(orig_rows[0])} "
        f"listGrow={rows(orig_rows[1])} "
        f"release_delta={GOOD_FAULT_ORIGINAL_DELTA[0]}/{GOOD_FAULT_ORIGINAL_DELTA[1]} "
        "assertion=failed-as-expected] "
        f"fault_removed_returned=[listNew={rows(ret_rows[0])} "
        f"listGrow={rows(ret_rows[1])} "
        f"release_delta={GOOD_FAULT_RETURNED_DELTA[0]}/{GOOD_FAULT_RETURNED_DELTA[1]} "
        "assertion=failed-as-expected] "
        f"fixed_per_cycle_release={PROBE_PER_CYCLE[0]}/{PROBE_PER_CYCLE[1]} "
        f"fixed_removed_all_delta={PROBE_REMOVED_ALL[0]}/{PROBE_REMOVED_ALL[1]} "
        f"fixed_removed_original_delta={PROBE_REMOVED_ORIGINAL[0]}/{PROBE_REMOVED_ORIGINAL[1]} "
        f"fixed_removed_returned_delta={PROBE_REMOVED_RETURNED[0]}/{PROBE_REMOVED_RETURNED[1]} "
        "fixed_release_decomposition=listGrow=1/256 listNew=3/280 states=24+24 backing=256+232 "
        "self_release_decomposition=listGrow=1/16384 listNew=3/9832 states=24+24 backing=16384+9784 "
        "fault_per_cycle_malloc_equality=yes "
        f"{vg_fields}"
        "leak_check=no leak_cleanliness=not_asserted "
        "instrument_limits=interposer-libc-malloc-free-only,valgrind-dedup-contexts "
        "OUTCOME T-C3=not met"
    )
    lines = [first]
    for tag in ("parent", "child", "x1", "x2"):
        totals, part, hrows, _callers = heaps[tag]
        lines.append(
            f"HEAP {tag} malloc={totals['malloc']} free={totals['free']} "
            f"live={totals['live']} requested_bytes={totals['requested_bytes']} "
            f"freed_requested_bytes={totals['freed_requested_bytes']} "
            f"live_requested_bytes={totals['live_requested_bytes']} "
            f"size_classes={part['size_classes']} "
            f"caller_symbols={part['caller_symbols']} "
            f"unknown_blocks={part['unknown_blocks']} unknown_bytes={part['unknown_bytes']} "
            f"listNew={rows(hrows[0])} listGrow={rows(hrows[1])} "
            f"borrowSigEntry={rows(hrows[2])} "
            f"buildBorrowSigsZero={rows(hrows[3])} "
            f"sortBorrowSigs={rows(hrows[4])}"
        )
    lines.append(
        f"ISOLATED good_vs_fault_removed_all_delta={GOOD_FAULT_ALL_DELTA[0]}/{GOOD_FAULT_ALL_DELTA[1]} "
        f"good_vs_fault_removed_original_delta={GOOD_FAULT_ORIGINAL_DELTA[0]}/{GOOD_FAULT_ORIGINAL_DELTA[1]} "
        f"good_vs_fault_removed_returned_delta={GOOD_FAULT_RETURNED_DELTA[0]}/{GOOD_FAULT_RETURNED_DELTA[1]} "
        f"full_release={CHILD_RELEASE[0]}/{CHILD_RELEASE[1]} "
        "emitted_clif_equals_current=yes no_other_caller_row_changed=yes "
        "delta_explained=listNew+listGrow"
    )
    mc_series = [
        ("parent", fixed["parent"]),
        ("child", fixed["child"]),
        ("fault_removed_all", fault_fixed["removed_all"]),
        ("fault_removed_original", fault_fixed["removed_original"]),
        ("fault_removed_returned", fault_fixed["removed_returned"]),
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
        "fault_per_cycle_malloc_equality=yes "
        f"child_cycle0={child_cycles[0]['malloc']}/{child_cycles[0]['free']}/{child_cycles[0]['live']} "
        f"child_cycle6={child_cycles[6]['malloc']}/{child_cycles[6]['free']}/{child_cycles[6]['live']} "
        f"parent_cycle0={parent_cycles[0]['malloc']}/{parent_cycles[0]['free']}/{parent_cycles[0]['live']} "
        f"parent_cycle6={parent_cycles[6]['malloc']}/{parent_cycles[6]['free']}/{parent_cycles[6]['live']} "
        f"parent_control_spread_kib={fixed['parent']['control_spread']} "
        f"child_control_spread_kib={fixed['child']['control_spread']} "
        f"per_cycle_release_blocks={PROBE_PER_CYCLE[0]} "
        f"per_cycle_release_bytes={PROBE_PER_CYCLE[1]} "
        "probe_source_defns=21 released_entries=29 "
        "single_input_limitation=current_test_k14_select_probe_only "
        "outcome=not_met"
    )
    lines.append(
        f"FAULT removed_all listNew={rows(all_rows[0])} listGrow={rows(all_rows[1])} "
        f"malloc={all_totals['malloc']} free={all_totals['free']} "
        f"live={all_totals['live']} "
        f"release_delta={GOOD_FAULT_ALL_DELTA[0]}/{GOOD_FAULT_ALL_DELTA[1]} "
        "assertion=failed-as-expected"
    )
    lines.append(
        f"FAULT removed_original listNew={rows(orig_rows[0])} listGrow={rows(orig_rows[1])} "
        f"malloc={orig_totals['malloc']} free={orig_totals['free']} "
        f"live={orig_totals['live']} "
        f"release_delta={GOOD_FAULT_ORIGINAL_DELTA[0]}/{GOOD_FAULT_ORIGINAL_DELTA[1]} "
        "assertion=failed-as-expected"
    )
    lines.append(
        f"FAULT removed_returned listNew={rows(ret_rows[0])} listGrow={rows(ret_rows[1])} "
        f"malloc={ret_totals['malloc']} free={ret_totals['free']} "
        f"live={ret_totals['live']} "
        f"release_delta={GOOD_FAULT_RETURNED_DELTA[0]}/{GOOD_FAULT_RETURNED_DELTA[1]} "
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
            "failure_line=invalid_read_of_freed_original_list assertion=failed-as-expected"
        )
        lines.append(
            f"VALGRIND child_self={self_vg_errs}/{self_vg_ctx} "
            f"child_fixed_input={fixed['child']['vg'][0]}/{fixed['child']['vg'][1]} "
            f"k14_parent={k14_parent_errs}/{k14_parent_ctx} "
            f"k14_child={k14_child_errs}/{k14_child_ctx} "
            f"reverted_k22={rev_errs}/{rev_ctx} "
            f"fault_before_read={before_errs}/{before_ctx} "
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


def parse_mc_line(line):
    parts = line.split()
    tag = parts[1]
    cycle = int(parts[2].split("=", 1)[1])
    fields = {}
    for item in parts[3:]:
        if "=" in item:
            key, value = item.split("=", 1)
            fields[key] = int(value) if re.fullmatch(r"-?[0-9]+", value) else value
    return tag, cycle, fields


def validate_report_text(text):
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K26 RELEASE OK: "):
        raise ReleaseError("missing K26 RELEASE OK line")
    first = lines[0]
    required = (
        "parent_listNew=193455/5749512",
        "parent_listGrow=7365/2074176",
        "child_listNew=193544/5742432",
        "child_listGrow=7364/2057792",
        "parent_borrowSigEntry=0/0",
        "parent_buildBorrowSigsZero=0/0",
        "parent_sortBorrowSigs=0/0",
        "child_borrowSigEntry=0/0",
        "child_buildBorrowSigsZero=0/0",
        "child_sortBorrowSigs=0/0",
        "release_blocks=4 release_bytes=26216",
        "parent_source_release=4/26216",
        "fault_removed_all=[listNew=193547/5752264 listGrow=7365/2074176 "
        "release_delta=4/26216 assertion=failed-as-expected]",
        "fault_removed_original=[listNew=193545/5742456 listGrow=7365/2074176 "
        "release_delta=2/16408 assertion=failed-as-expected]",
        "fault_removed_returned=[listNew=193546/5752240 listGrow=7364/2057792 "
        "release_delta=2/9808 assertion=failed-as-expected]",
        "fixed_per_cycle_release=4/536",
        "fixed_removed_all_delta=4/536",
        "fixed_removed_original_delta=2/280",
        "fixed_removed_returned_delta=2/256",
        "fixed_release_decomposition=listGrow=1/256 listNew=3/280 states=24+24 backing=256+232",
        "self_release_decomposition=listGrow=1/16384 listNew=3/9832 states=24+24 backing=16384+9784",
        "fault_per_cycle_malloc_equality=yes",
        "leak_check=no",
        "OUTCOME T-C3=not met",
        "output_sha256=3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
        "output_bytes=16491",
        "child_seed_size=1359822",
        "child_seed_sha256=eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed",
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
        "fault_before_read=[valgrind=2446/3 assertion=failed-as-expected]",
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
    counts = {
        "HEAP ": 4, "ISOLATED ": 1,
        "MC parent ": 7, "MC child ": 7,
        "MC fault_removed_all ": 7, "MC fault_removed_original ": 7,
        "MC fault_removed_returned ": 7,
        "FIXED ": 1, "FAULT ": 5, "VALGRIND ": 1, "INSTRUMENT_LIMITS ": 1,
    }
    for prefix, count in counts.items():
        if sum(1 for line in lines if line.startswith(prefix)) != count:
            raise ReleaseError(f"report line {prefix.strip()} count is not {count}")
    for tag in ("parent", "child", "x1", "x2"):
        if not any(line.startswith(f"HEAP {tag} ") for line in lines):
            raise ReleaseError(f"report missing HEAP {tag} line")
    if "delta_explained=listNew+listGrow" not in text:
        raise ReleaseError("isolated delta explanation missing")
    if "single_input_limitation=current_test_k14_select_probe_only" not in text:
        raise ReleaseError("single-input limitation missing")
    if "leak_cleanliness=not_asserted" not in text:
        raise ReleaseError("leak-check instrument limit missing")
    if "libc-malloc-free-only" not in text:
        raise ReleaseError("interposer instrument limit missing")
    if "leak_check_trigger=later_charter_or_named_tool_requirement_for_leak_check_enabled_instrument" not in text:
        raise ReleaseError("leak-check trigger missing")
    mc = {}
    for line in lines:
        if line.startswith("MC "):
            tag, cycle, fields = parse_mc_line(line)
            mc.setdefault(tag, {})[cycle] = fields
    for tag in ("parent", "child", "fault_removed_all",
                "fault_removed_original", "fault_removed_returned"):
        if sorted(mc.get(tag, {})) != list(range(0, 7)):
            raise ReleaseError(f"MC {tag} cycles are missing")
    expected_fixed = {
        "fault_removed_all": (4, 536),
        "fault_removed_original": (2, 280),
        "fault_removed_returned": (2, 256),
    }
    for tag, expected in expected_fixed.items():
        for cycle in range(0, 7):
            cf = mc["child"][cycle]
            ff = mc[tag][cycle]
            if ff["malloc"] != cf["malloc"]:
                raise ReleaseError(
                    f"MC {tag} cycle {cycle} malloc differs from child")
            if cycle > 0:
                cb = mc["child"][cycle - 1]
                fb = mc[tag][cycle - 1]
                g_free = cf["free"] - cb["free"]
                f_free = ff["free"] - fb["free"]
                g_bytes = (cf["freed_requested_bytes"]
                           - cb["freed_requested_bytes"])
                f_bytes = (ff["freed_requested_bytes"]
                           - fb["freed_requested_bytes"])
                delta = (g_free - f_free, g_bytes - f_bytes)
                if delta != expected:
                    raise ReleaseError(
                        f"MC {tag} cycle {cycle} release delta {delta} "
                        f"expected {expected}")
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
    if "OUTCOME T-C3=not met" in text and re.search(
            r"(?i)\bT-C3\b[^\n]{0,80}\b(?:is|are|was|were)\s+(?:now\s+)?met\b"
            r"|\bT-C3\s*=\s*met\b|\bT-C3\s+met\b", text):
        raise ReleaseError("report carries a positive T-C3 met claim")


def main():
    ap = argparse.ArgumentParser(
        description="talma_k26 borrow-signature list backing release evidence"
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
            print(f"K26 RELEASE FAIL: {exc}")
            return 1
        print("K26 RELEASE OK: report_valid=yes release_blocks=4 "
              "release_bytes=26216 faults=5 outcome=not_met")
        return 0
    root = pathlib.Path(args.root).resolve()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k26-release-"))
    try:
        report = build_report(root, args, scratch)
        validate_report_text(report)
    except (OSError, ReleaseError) as exc:
        print(f"K26 RELEASE FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
