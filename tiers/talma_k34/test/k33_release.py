#!/usr/bin/env python3
"""Before/after release evidence for the talma_k33 loader name-extractor result-tuple release.

Measures the retained k32 parent and current k33 child self-compile heap
attribution, both cross-pairs, isolated good-versus-fault same-input deltas
built from scratch copies of current source with the k32 parent seed for
removed_all, removed_defn_collect, removed_defn_rewrite, removed_bytes_collect,
removed_bytes_rewrite, removed_data_collect, removed_data_rewrite, double_free,
and before_read faults, fixed-input multi-compile parent/child/fault series,
the stdin control with interposer rows, a data-bearing k9 file arm with
interposer rows and deltas for good and fault compilers, and bounded Valgrind
--leak-check=no evidence on child self-compile, child fixed input, child stdin,
child k9 file arm, the k14 probe parent pin, and the k22 reverted-fix pin; when
valgrind is absent those pins render as a named skip reason=valgrind_not_installed.
An optional validated release report supplies the immutable k14 parent and
reverted k22 pins after immutable tier and fixed-input hash verification. The
runner validates a rendered deterministic report with --validate-report and
removes its scratch tree on exit.
"""

import argparse
import concurrent.futures
import hashlib
import importlib.util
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
PARENT_SEED_REL = "tiers/talma_k32/frozen.clif"
PARENT_LIB_REL = "tiers/talma_k32/lib"
PARENT_SRC_REL = "tiers/talma_k32/src/compiler.talma"
PARENT_DRIVER_REL = "tiers/talma_k32/test/multi_compile_driver.talma"
CHILD_SEED_REL = "tiers/talma_k33/frozen.clif"
CHILD_LIB_REL = "tiers/talma_k33/lib"
CHILD_SRC_REL = "tiers/talma_k33/src/compiler.talma"
CHILD_DRIVER_REL = "tiers/talma_k33/test/multi_compile_driver.talma"
K22_LIB_REL = "tiers/talma_k22/lib"
K22_SRC_REL = "tiers/talma_k22/src/compiler.talma"
K21_SEED_REL = "tiers/talma_k21/frozen.clif"
K13_SEED_REL = "tiers/talma_k13/frozen.clif"
FIXED_INPUT_REL = "current/test/k14_select_probe.talma"
K9_INPUT_REL = "current/test/k9_compiler_probe.talma"
EXPECTED_OUTPUT_SHA = "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
EXPECTED_OUTPUT_BYTES = 16491
STDIN_OUTPUT_SHA = "280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985"
STDIN_OUTPUT_BYTES = 15441
K9_OUTPUT_SHA = "b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d"
K9_OUTPUT_BYTES = 28776
CHILD_SEED_SIZE = 1360923
CHILD_SEED_SHA = "dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1"
IMMUTABLE_FILE_PINS = {
    "tiers/talma_k13/frozen.clif": "ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a",
    "tiers/talma_k21/frozen.clif": "46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3",
    "tiers/talma_k22/frozen.clif": "c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0",
    "tiers/talma_k22/lib/cmp/borrow.talma": "79f89ee386247c37c47207117138ed595b6af113008c9ba187c2f702eaa5e83c",
    "tiers/talma_k22/lib/cmp/rc.talma": "7adca05907cb4bc85f6ce0a95c349927e7f1730d9f5766296ae07012492c0f2d",
    "tiers/talma_k22/lib/cmp/reuse.talma": "4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56",
    "tiers/talma_k32/frozen.clif": "ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559",
    "tiers/talma_k32/lib/cmp/loader.talma": "fd25cdcac6cb54ecaf0269a52d82d7be95f133a0db750f2d54aabd2c197cf071",
    FIXED_INPUT_REL: "c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2",
    K9_INPUT_REL: "175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0",
}

SYM_DEFN = "D$$cmp_2floader$$mlDefnName"
SYM_BYTES = "D$$cmp_2floader$$mlBytesName"
SYM_DATA = "D$$cmp_2floader$$mlDataTypeName"
LOADPROG_SYM = "D$$cmp_2floader$$mlLoadProgram"
SELF_SYMS = (SYM_DEFN, SYM_BYTES, SYM_DATA, LOADPROG_SYM)
PARENT_ROWS = ((1946, 62272), (728, 23296), (22, 880), (1, 32))
CHILD_ROWS = ((0, 0), (0, 0), (0, 0), (1, 32))
X1_ROWS = ((0, 0), (0, 0), (0, 0), (1, 32))
X2_ROWS = ((1946, 62272), (728, 23296), (22, 880), (1, 32))
PARENT_RELEASE = (2696, 86448)
CHILD_RELEASE = (2696, 86448)
FAULT_NAMES = (
    "removed_all",
    "removed_defn_collect",
    "removed_defn_rewrite",
    "removed_bytes_collect",
    "removed_bytes_rewrite",
    "removed_data_collect",
    "removed_data_rewrite",
)
FAULT_SELF_ROWS = {
    "removed_all": ((1946, 62272), (728, 23296), (22, 880), (1, 32)),
    "removed_defn_collect": ((973, 31136), (0, 0), (0, 0), (1, 32)),
    "removed_defn_rewrite": ((973, 31136), (0, 0), (0, 0), (1, 32)),
    "removed_bytes_collect": ((0, 0), (364, 11648), (0, 0), (1, 32)),
    "removed_bytes_rewrite": ((0, 0), (364, 11648), (0, 0), (1, 32)),
    "removed_data_collect": ((0, 0), (0, 0), (11, 440), (1, 32)),
    "removed_data_rewrite": ((0, 0), (0, 0), (11, 440), (1, 32)),
}
FAULT_SELF_DELTAS = {
    "removed_all": (2696, 86448),
    "removed_defn_collect": (973, 31136),
    "removed_defn_rewrite": (973, 31136),
    "removed_bytes_collect": (364, 11648),
    "removed_bytes_rewrite": (364, 11648),
    "removed_data_collect": (11, 440),
    "removed_data_rewrite": (11, 440),
}
FAULT_CHANGED_ROWS = {
    "removed_all": {SYM_DEFN: (1946, 62272), SYM_BYTES: (728, 23296), SYM_DATA: (22, 880)},
    "removed_defn_collect": {SYM_DEFN: (973, 31136)},
    "removed_defn_rewrite": {SYM_DEFN: (973, 31136)},
    "removed_bytes_collect": {SYM_BYTES: (364, 11648)},
    "removed_bytes_rewrite": {SYM_BYTES: (364, 11648)},
    "removed_data_collect": {SYM_DATA: (11, 440)},
    "removed_data_rewrite": {SYM_DATA: (11, 440)},
}
PROBE_PER_CYCLE = (44, 1408)
PROBE_FAULT_DELTAS = {
    "removed_all": (44, 1408),
}
STDIN_GOOD_ROWS = ((0, 0), (0, 0), (0, 0), (1, 32))
STDIN_FAULT_ROWS = {
    "removed_all": ((0, 0), (0, 0), (0, 0), (1, 32)),
}
STDIN_FAULT_DELTAS = {
    "removed_all": (0, 0),
}
K9_GOOD_ROWS = ((0, 0), (0, 0), (0, 0), (1, 32))
K9_GOOD_FREE = 358
K9_FAULT_ROWS = {
    "removed_all": ((62, 1984), (2, 64), (4, 160), (1, 32)),
    "removed_defn_collect": ((31, 992), (0, 0), (0, 0), (1, 32)),
    "removed_defn_rewrite": ((31, 992), (0, 0), (0, 0), (1, 32)),
    "removed_bytes_collect": ((0, 0), (1, 32), (0, 0), (1, 32)),
    "removed_bytes_rewrite": ((0, 0), (1, 32), (0, 0), (1, 32)),
    "removed_data_collect": ((0, 0), (0, 0), (2, 80), (1, 32)),
    "removed_data_rewrite": ((0, 0), (0, 0), (2, 80), (1, 32)),
}
K9_FAULT_DELTAS = {
    "removed_all": (68, 2208),
    "removed_defn_collect": (31, 992),
    "removed_defn_rewrite": (31, 992),
    "removed_bytes_collect": (1, 32),
    "removed_bytes_rewrite": (1, 32),
    "removed_data_collect": (2, 80),
    "removed_data_rewrite": (2, 80),
}
K9_FAULT_CHANGED_ROWS = {
    "removed_all": {SYM_DEFN: (62, 1984), SYM_BYTES: (2, 64), SYM_DATA: (4, 160)},
    "removed_defn_collect": {SYM_DEFN: (31, 992)},
    "removed_defn_rewrite": {SYM_DEFN: (31, 992)},
    "removed_bytes_collect": {SYM_BYTES: (1, 32)},
    "removed_bytes_rewrite": {SYM_BYTES: (1, 32)},
    "removed_data_collect": {SYM_DATA: (2, 80)},
    "removed_data_rewrite": {SYM_DATA: (2, 80)},
}
EXPECTED_HEAP_LINES = {
    "parent": (
        "malloc=2491833 free=13219 live=2478614 "
        "requested_bytes=89667112 freed_requested_bytes=7822584 "
        "live_requested_bytes=81844528"
    ),
    "child": (
        "malloc=2495803 free=15913 live=2479890 "
        "requested_bytes=89810064 freed_requested_bytes=7908968 "
        "live_requested_bytes=81901096"
    ),
    "x1": (
        "malloc=2491833 free=15915 live=2475918 "
        "requested_bytes=89667112 freed_requested_bytes=7909032 "
        "live_requested_bytes=81758080"
    ),
    "x2": (
        "malloc=2495803 free=13217 live=2482586 "
        "requested_bytes=89810064 freed_requested_bytes=7822520 "
        "live_requested_bytes=81987544"
    ),
}
FAULT_SELF_TOTALS = {
    "removed_all": "malloc=2495803 free=13217 live=2482586",
    "removed_defn_collect": "malloc=2495803 free=14940 live=2480863",
    "removed_defn_rewrite": "malloc=2495803 free=14940 live=2480863",
    "removed_bytes_collect": "malloc=2495803 free=15549 live=2480254",
    "removed_bytes_rewrite": "malloc=2495803 free=15549 live=2480254",
    "removed_data_collect": "malloc=2495803 free=15902 live=2479901",
    "removed_data_rewrite": "malloc=2495803 free=15902 live=2479901",
}
FAULT_DOUBLE_FREE_PIN = (364, 1)
FAULT_BEFORE_READ_PIN = (1456, 4)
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


def run_capped(cmd, as_cap, stdout=None, stderr=None, stdin=None,
               env=None, timeout=TIME_CAP):
    global _active_proc, _timeout_hit
    argv = [str(part) for part in cmd]
    _timeout_hit = False
    try:
        proc = subprocess.Popen(
            argv, stdout=stdout, stderr=stderr, stdin=stdin, env=env,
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
        raise ReleaseError("heap report size-class partition differs")
    if partition.get("caller_symbols") != len(caller_rows):
        raise ReleaseError("heap report caller-symbol count differs from rows")
    full_rows = tuple(caller_rows.get(sym, (0, 0)) for sym in SELF_SYMS)
    return totals, partition, full_rows, caller_rows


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


def run_valgrind_stdin(scratch, tag, binary, lib, input_path):
    log = scratch / f"vg_stdin_{tag}.log"
    cmd = ["valgrind", "--leak-check=no", str(binary)]
    with open(log, "wb") as err_h, open(input_path, "rb") as in_h:
        rc = run_capped(cmd, CAP_RUN_AS, stdout=subprocess.DEVNULL,
                        stderr=err_h, stdin=in_h, timeout=120)
    text = log.read_text(encoding="utf-8", errors="replace")
    match = re.search(r"ERROR SUMMARY: (\d+) errors from (\d+) contexts", text)
    if match is None:
        raise ReleaseError(f"Valgrind stdin {tag} missing summary (rc={rc})")
    return rc, int(match.group(1)), int(match.group(2))


def load_heap_module(root):
    path = root / "current" / "test" / "heap_attribution.py"
    spec = importlib.util.spec_from_file_location("talma_heap_attribution_k32", path)
    if spec is None or spec.loader is None:
        raise ReleaseError(f"cannot load heap attribution module: {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_interposer(scratch, ha):
    source = scratch / "interposer.c"
    library = scratch / "interposer.so"
    source.write_text(ha.INTERPOSER_SOURCE, encoding="utf-8")
    rc = run_capped(
        ["cc", "-shared", "-fPIC", "-O2", "-o", library, source, "-ldl"],
        CAP_COMPILE_AS,
    )
    if rc != 0:
        raise ReleaseError("cc interposer failed rc=" + str(rc))
    return library


def _parse_preloaded(raw, ha, binary):
    totals, size_blocks, size_bytes, caller_offsets, live_rows = ha.parse_raw(raw)
    cache = ha.resolve_symbols(binary, list(caller_offsets))
    caller_blocks = {}
    caller_bytes = {}
    for off, count in caller_offsets.items():
        sym = cache[off]
        caller_blocks[sym] = caller_blocks.get(sym, 0) + count
    with open(raw, "r", encoding="utf-8") as handle:
        for line in handle:
            if not line.startswith("LIVE "):
                continue
            parts = line.split()
            size = int(parts[1])
            off = None if parts[2] == "unknown" else int(parts[2])
            sym = cache[off]
            caller_bytes[sym] = caller_bytes.get(sym, 0) + size
    ha.validate_measurement(
        totals, size_blocks, size_bytes, caller_blocks, caller_bytes,
        live_rows,
    )

    def row_of(sym):
        return (int(caller_blocks.get(sym, 0)),
                int(caller_bytes.get(sym, 0)))
    return {
        "totals": totals,
        "row_defn": row_of(SYM_DEFN),
        "row_bytes": row_of(SYM_BYTES),
        "row_data": row_of(SYM_DATA),
        "row_loadprog": row_of(LOADPROG_SYM),
        "callers": {k: (caller_blocks[k], caller_bytes.get(k, 0))
                    for k in caller_blocks},
    }


def _rows_of(res):
    return (res["row_defn"], res["row_bytes"], res["row_data"],
            res["row_loadprog"])


def run_stdin_heap(scratch, root, tag, binary, lib, input_path,
                   interposer_so, ha):
    base = scratch / f"stdin_{tag}"
    raw = base.with_suffix(".raw")
    emitted = base.with_suffix(".clif")
    err = base.with_suffix(".err")
    link = ha.make_fixed_root_symlink(scratch)
    try:
        runner = link / "stdin_compiler_bin"
        shutil.copyfile(binary, runner)
        runner.chmod(0o755)
        env = os.environ.copy()
        env["LD_PRELOAD"] = str(interposer_so)
        env["TALMA_HEAP_OUT"] = str(raw)
        env["LC_ALL"] = "C"
        with open(emitted, "wb") as out_h, open(err, "wb") as err_h, \
                open(input_path, "rb") as in_h:
            rc = run_capped(
                [runner], CAP_RUN_AS,
                stdout=out_h, stderr=err_h, stdin=in_h, env=env,
            )
        if rc != 0:
            raise ReleaseError(
                f"stdin compile {tag} failed rc={rc}: "
                f"{err.read_text(errors='replace')[:200]}"
            )
        res = _parse_preloaded(raw, ha, runner)
        res["emitted"] = emitted.read_bytes()
        return res
    finally:
        try:
            os.unlink(str(link))
        except OSError:
            pass


def run_k9_heap(scratch, root, tag, binary, lib, input_path,
                interposer_so, ha):
    base = scratch / f"k9_{tag}"
    raw = base.with_suffix(".raw")
    emitted = base.with_suffix(".clif")
    err = base.with_suffix(".err")
    stage = scratch / f"k9_stage_{tag}"
    (stage / "current").mkdir(parents=True)
    os.symlink(str(lib), str(stage / "current" / "lib"))
    os.symlink(str(pathlib.Path(input_path).parent),
               str(stage / "current" / "test"))
    link = ha.make_fixed_root_symlink(stage)
    try:
        runner = link / "k9_compiler_bin"
        shutil.copyfile(binary, runner)
        runner.chmod(0o755)
        env = os.environ.copy()
        env["LD_PRELOAD"] = str(interposer_so)
        env["TALMA_HEAP_OUT"] = str(raw)
        env["LC_ALL"] = "C"
        input_link = link / "current" / "test" / pathlib.Path(input_path).name
        with open(emitted, "wb") as out_h, open(err, "wb") as err_h:
            rc = run_capped(
                [runner, "-I", link / "current" / "lib", input_link],
                CAP_RUN_AS, stdout=out_h, stderr=err_h, env=env,
            )
        if rc != 0:
            raise ReleaseError(
                f"k9 compile {tag} failed rc={rc}: "
                f"{err.read_text(errors='replace')[:200]}"
            )
        res = _parse_preloaded(raw, ha, runner)
        res["emitted"] = emitted.read_bytes()
        res["total_ok"] = res["totals"]["free"] <= res["totals"]["malloc"]
        if not res["total_ok"]:
            raise ReleaseError(f"k9 {tag} free exceeds malloc")
        return res
    finally:
        try:
            os.unlink(str(link))
        except OSError:
            pass


def run_valgrind_k9(scratch, tag, binary, lib, input_path):
    log = scratch / f"vg_k9_{tag}.log"
    cmd = ["valgrind", "--leak-check=no", str(binary), "-I", str(lib), str(input_path)]
    with open(log, "wb") as err_h:
        rc = run_capped(cmd, CAP_RUN_AS, stdout=subprocess.DEVNULL,
                        stderr=err_h, timeout=120)
    text = log.read_text(encoding="utf-8", errors="replace")
    match = re.search(r"ERROR SUMMARY: (\d+) errors from (\d+) contexts", text)
    if match is None:
        raise ReleaseError(f"Valgrind k9 {tag} missing summary (rc={rc})")
    return rc, int(match.group(1)), int(match.group(2))


def copy_tree(src, dst):
    shutil.copytree(src / "src", dst / "src")
    shutil.copytree(src / "lib", dst / "lib")
    (dst / "test").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src / "test" / "multi_compile_driver.talma",
                    dst / "test" / "multi_compile_driver.talma")


SITE_BLOCKS = {
    "defn_collect": (
        """  (let name (mlDefnName form)
    (let np (getField name 0)
      (let nl (getField name 1)
        (let ln (getField name 2)
          (let cl (getField name 3)
            (let _ (free name)
              (let target (if (iand (icmpEq (loadI64 (iadd mod 96)) 1)""",
        """  (let name (mlDefnName form)
    (let np (getField name 0)
      (let nl (getField name 1)
        (let ln (getField name 2)
          (let cl (getField name 3)
            (let _ 0
              (let target (if (iand (icmpEq (loadI64 (iadd mod 96)) 1)""",
    ),
    "bytes_collect": (
        """  (let name (mlBytesName form)
    (let np (getField name 0)
      (let nl (getField name 1)
        (let ln (getField name 2)
          (let cl (getField name 3)
            (let _ (free name)
              (let target (mlMangleBytes mod np nl)""",
        """  (let name (mlBytesName form)
    (let np (getField name 0)
      (let nl (getField name 1)
        (let ln (getField name 2)
          (let cl (getField name 3)
            (let _ 0
              (let target (mlMangleBytes mod np nl)""",
    ),
    "data_collect": (
        """  (let name (mlDataTypeName form)
    (let np (getField name 0)
      (let nl (getField name 1)
        (let ln (getField name 2)
          (let cl (getField name 3)
            (let tpc (getField name 4)
              (let _ (free name)
                (let target (mlMangleType mod np nl)""",
        """  (let name (mlDataTypeName form)
    (let np (getField name 0)
      (let nl (getField name 1)
        (let ln (getField name 2)
          (let cl (getField name 3)
            (let tpc (getField name 4)
              (let _ 0
                (let target (mlMangleType mod np nl)""",
    ),
    "defn_rewrite": (
        """  (let name (mlDefnName form)
    (let _ (free name)
      (let nameE (formItem form 1)""",
        """  (let name (mlDefnName form)
    (let _ 0
      (let nameE (formItem form 1)""",
    ),
    "bytes_rewrite": (
        """  (let name (mlBytesName form)
    (let _ (free name)
      (let nameE (formItem form 1)""",
        """  (let name (mlBytesName form)
    (let _ 0
      (let nameE (formItem form 1)""",
    ),
    "data_rewrite": (
        """  (let name (mlDataTypeName form)
    (let _ (free name)
      (let nameE (formItem form 1)""",
        """  (let name (mlDataTypeName form)
    (let _ 0
      (let nameE (formItem form 1)""",
    ),
}
REMOVAL_FAULTS = {
    "removed_defn_collect": ("defn_collect",),
    "removed_defn_rewrite": ("defn_rewrite",),
    "removed_bytes_collect": ("bytes_collect",),
    "removed_bytes_rewrite": ("bytes_rewrite",),
    "removed_data_collect": ("data_collect",),
    "removed_data_rewrite": ("data_rewrite",),
    "removed_all": (
        "defn_collect", "defn_rewrite", "bytes_collect",
        "bytes_rewrite", "data_collect", "data_rewrite",
    ),
}
DOUBLE_FREE_ANCHOR = (
    """  (let name (mlBytesName form)
    (let np (getField name 0)
      (let nl (getField name 1)
        (let ln (getField name 2)
          (let cl (getField name 3)
            (let _ (free name)
              (let target (mlMangleBytes mod np nl)""",
    """  (let name (mlBytesName form)
    (let np (getField name 0)
      (let nl (getField name 1)
        (let ln (getField name 2)
          (let cl (getField name 3)
            (let _ (free name)
              (let _ (free name)
                (let target (mlMangleBytes mod np nl)""",
)
BEFORE_READ_ANCHOR = (
    """  (let name (mlBytesName form)
    (let np (getField name 0)
      (let nl (getField name 1)
        (let ln (getField name 2)
          (let cl (getField name 3)
            (let _ (free name)""",
    """  (let name (mlBytesName form)
    (let _ (free name)
      (let np (getField name 0)
        (let nl (getField name 1)
          (let ln (getField name 2)
            (let cl (getField name 3)""",
)


def _replace_once(text, old, new, label):
    if text.count(old) != 1:
        raise ReleaseError(f"loader.talma {label} anchor count is {text.count(old)}")
    return text.replace(old, new, 1)


def make_fault_tree(scratch, root, name):
    tree = scratch / f"fault_{name}"
    copy_tree(root / "tiers" / "talma_k33", tree)
    loader_path = tree / "lib" / "cmp" / "loader.talma"
    text = loader_path.read_text(encoding="utf-8")
    if name in REMOVAL_FAULTS:
        for site in REMOVAL_FAULTS[name]:
            old, new = SITE_BLOCKS[site]
            text = _replace_once(text, old, new, f"site {site}")
    elif name == "double_free":
        old, new = DOUBLE_FREE_ANCHOR
        text = _replace_once(text, old, new, "double_free")
        start = text.index("(defn mlCollectBytesEntry")
        nxt = text.index("\n\n(defn mlCollectDataFields", start)
        text = text[:nxt] + ")" + text[nxt:]
    elif name == "before_read":
        old, new = BEFORE_READ_ANCHOR
        text = _replace_once(text, old, new, "before_read")
    else:
        raise ReleaseError(f"unknown fault tree {name}")
    loader_path.write_text(text, encoding="utf-8")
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


def check_immutable_pins(root):
    for rel, want in IMMUTABLE_FILE_PINS.items():
        got = hashlib.sha256((root / rel).read_bytes()).hexdigest()
        if got != want:
            raise ReleaseError(f"immutable file hash changed: {rel}: {got} expected {want}")


def parse_reuse_pins(path, vg_available=True):
    try:
        text = pathlib.Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise ReleaseError(f"cannot read immutable Valgrind report: {exc}")
    if vg_available:
        if "valgrind_k14_parent=21/5" not in text or "valgrind_reverted_k22=30811/52" not in text:
            raise ReleaseError("immutable Valgrind report lacks k14 parent 21/5 or reverted k22 30811/52 pins")
        return K14_PARENT_PIN, K22_REVERTED_PIN
    skip = f"skip-reason-{VG_SKIP_REASON}"
    required = (
        f"VALGRIND status=skip reason={VG_SKIP_REASON} pins=preserved-by-named-skip",
        f"valgrind_child_self={skip}",
        f"valgrind_child_fixed_input={skip}",
        f"valgrind_k14_parent={skip}",
        f"valgrind_reverted_k22={skip}",
    )
    if any(token not in text for token in required):
        raise ReleaseError("immutable Valgrind report lacks named skip marker or pinned Valgrind rows")
    return None


def build_report(root, args, scratch):
    asm = root / ASM_REL
    if not asm.is_file():
        raise ReleaseError(f"missing assembler: {asm}")
    vg_available = shutil.which("valgrind") is not None
    parent_bin = (
        pathlib.Path(args.parent_bin).resolve() if args.parent_bin
        else build_binary(scratch, root, root / PARENT_SEED_REL, "parent_k32")
    )
    child_bin = (
        pathlib.Path(args.child_bin).resolve() if args.child_bin
        else build_binary(scratch, root, root / CHILD_SEED_REL, "child_k33")
    )
    k13_bin = (
        pathlib.Path(args.k13_bin).resolve() if args.k13_bin
        else build_binary(scratch, root, root / K13_SEED_REL, "parent_k13")
    )
    k21_bin = (
        pathlib.Path(args.k21_bin).resolve() if args.k21_bin
        else build_binary(scratch, root, root / K21_SEED_REL, "parent_k21")
    )
    reuse_pins = None
    if args.immutable_valgrind_report:
        check_immutable_pins(root)
        reuse_pins = parse_reuse_pins(args.immutable_valgrind_report, vg_available)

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
    if child_totals["live_requested_bytes"] != (
            x2_totals["live_requested_bytes"] - rel_bytes):
        raise ReleaseError("x2/child live requested byte delta differs from release bytes")

    vg_pool = None
    vg_futs = {}
    if vg_available:
        vg_pool = concurrent.futures.ThreadPoolExecutor(max_workers=5)
        vg_futs["self"] = vg_pool.submit(
            run_valgrind, scratch, "child_self", child_bin,
            root / CHILD_LIB_REL, root / CHILD_SRC_REL)
        vg_futs["stdin"] = vg_pool.submit(
            run_valgrind_stdin, scratch, "child_stdin", child_bin,
            root / CHILD_LIB_REL, root / FIXED_INPUT_REL)
        vg_futs["k9"] = vg_pool.submit(
            run_valgrind_k9, scratch, "child_k9", child_bin,
            root / CHILD_LIB_REL, root / K9_INPUT_REL)
        if reuse_pins is None:
            vg_futs["k14"] = vg_pool.submit(
                run_valgrind, scratch, "k14_parent", k13_bin,
                root / CHILD_LIB_REL, root / FIXED_INPUT_REL)

            def _k29_reverted_vg():
                reverted = build_reverted_k22(scratch, root, k21_bin)
                return run_valgrind(
                    scratch, "reverted_k22", reverted, root / K22_LIB_REL,
                    root / K22_SRC_REL)
            vg_futs["rev"] = vg_pool.submit(_k29_reverted_vg)
    fault_trees = {}
    fault_clifs = {}
    fault_bins = {}
    all_fault_names = FAULT_NAMES + ("double_free", "before_read")
    for fault_name in all_fault_names:
        fault_trees[fault_name] = make_fault_tree(scratch, root, fault_name)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        futs = {
            pool.submit(build_fault_compiler, scratch, root, parent_bin,
                        fault_trees[name], name): name
            for name in all_fault_names
        }
        for fut in concurrent.futures.as_completed(futs):
            name = futs[fut]
            clif, binary = fut.result()
            fault_clifs[name] = clif
            fault_bins[name] = binary
    fault_heaps = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futs = {
            pool.submit(
                run_heap, scratch, root, f"fault_{name}", fault_clifs[name],
                root / CHILD_LIB_REL, root / CHILD_SRC_REL, root / CHILD_SEED_REL,
            ): name
            for name in FAULT_NAMES
        }
        for fut in concurrent.futures.as_completed(futs):
            fault_heaps[futs[fut]] = fut.result()
    fault_results = {}
    for fault_name in FAULT_NAMES:
        text, _rc, _err = fault_heaps[fault_name]
        totals, part, rows, callers = parse_heap(text)
        expected_rows = FAULT_SELF_ROWS[fault_name]
        if rows != expected_rows:
            raise ReleaseError(
                f"{fault_name} rows are {rows} expected {expected_rows}"
            )
        expected_changed = FAULT_CHANGED_ROWS[fault_name]
        check_caller_isolation(
            child_callers, callers, fault_name, expected_changed,
        )
        if child_totals["malloc"] != totals["malloc"]:
            raise ReleaseError(f"{fault_name} malloc differs from good")
        delta = (child_totals["free"] - totals["free"],
                 child_totals["freed_requested_bytes"]
                 - totals["freed_requested_bytes"])
        if delta != FAULT_SELF_DELTAS[fault_name]:
            raise ReleaseError(
                f"{fault_name} good-minus-fault delta {delta} "
                f"expected {FAULT_SELF_DELTAS[fault_name]}"
            )
        expected_totals = FAULT_SELF_TOTALS[fault_name]
        got_totals = (f"malloc={totals['malloc']} free={totals['free']} "
                      f"live={totals['live']}")
        if got_totals != expected_totals:
            raise ReleaseError(
                f"{fault_name} totals {got_totals} expected {expected_totals}"
            )
        fault_results[fault_name] = (rows, totals, callers)

    _double_heap_text, double_heap_rc, double_heap_err = run_heap(
        scratch, root, "fault_double_free", fault_clifs["double_free"],
        root / CHILD_LIB_REL, root / CHILD_SRC_REL, root / CHILD_SEED_REL,
        allow_fail=True,
    )
    if double_heap_rc == 0:
        raise ReleaseError("double-free fault heap attribution unexpectedly passed")
    if "double free" not in double_heap_err:
        raise ReleaseError(
            f"double-free fault failed without double-free message: "
            f"{double_heap_err[:160]}"
        )
    if vg_available:
        double_rc, double_errs, double_ctx = run_valgrind(
            scratch, "fault_double_free", fault_bins["double_free"],
            root / CHILD_LIB_REL, root / CHILD_SRC_REL)
        if double_errs <= 0 or double_ctx <= 0:
            raise ReleaseError("double-free fault Valgrind reported no errors")
        if (double_errs, double_ctx) != FAULT_DOUBLE_FREE_PIN:
            raise ReleaseError(
                f"double-free Valgrind is {double_errs}/{double_ctx} "
                f"expected {FAULT_DOUBLE_FREE_PIN}"
            )
    else:
        double_errs = double_ctx = None
    fault_results["double_free"] = (
        double_heap_rc, double_errs, double_ctx,
        double_heap_err.strip().splitlines()[-1],
    )

    if vg_available:
        before_rc, before_errs, before_ctx = run_valgrind(
            scratch, "fault_before_read", fault_bins["before_read"],
            root / CHILD_LIB_REL, root / CHILD_SRC_REL)
        if before_errs <= 0 or before_ctx <= 0:
            raise ReleaseError("before-read fault Valgrind reported no errors")
        if (before_errs, before_ctx) != FAULT_BEFORE_READ_PIN:
            raise ReleaseError(
                f"before-read Valgrind is {before_errs}/{before_ctx} "
                f"expected {FAULT_BEFORE_READ_PIN}"
            )
    else:
        before_rc = None
        before_errs = before_ctx = None

    fault_fixed = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futs = {
            pool.submit(
                run_multi_compile, scratch, root, f"fault_{tag}",
                fault_clifs[tag],
                fault_trees[tag] / "lib",
                fault_trees[tag] / "src" / "compiler.talma",
                fault_trees[tag] / "test" / "multi_compile_driver.talma",
            ): tag
            for tag in PROBE_FAULT_DELTAS
        }
        for fut in concurrent.futures.as_completed(futs):
            fault_fixed[futs[fut]] = fut.result()
    for tag in PROBE_FAULT_DELTAS:
        fcyc = fault_fixed[tag]["cycles"]
        for cycle in range(0, 7):
            if fcyc[cycle]["malloc"] != fixed["child"]["cycles"][cycle]["malloc"]:
                raise ReleaseError(
                    f"fixed fault {tag} cycle {cycle} malloc differs from child"
                )
            if fcyc[cycle]["out_sha256"] != EXPECTED_OUTPUT_SHA:
                raise ReleaseError(f"fixed fault {tag} cycle {cycle} output differs")
            if fcyc[cycle]["invalid_free"] or fcyc[cycle]["double_free"]:
                raise ReleaseError(f"fixed fault {tag} cycle {cycle} invalid/double free")
        blocks, bytes_ = per_cycle_release(fixed["child"]["cycles"], fcyc)
        expected = PROBE_FAULT_DELTAS[tag]
        if set(blocks) != {expected[0]} or set(bytes_) != {expected[1]}:
            raise ReleaseError(
                f"fixed fault {tag} per-cycle delta {blocks}/{bytes_} "
                f"differs from {expected}"
            )

    ha = load_heap_module(root)
    interposer_so = build_interposer(scratch, ha)
    stdin_results = {}
    for tag, binary in (
        ("good", child_bin),
        ("removed_all", fault_bins["removed_all"]),
    ):
        stdin_results[tag] = run_stdin_heap(
            scratch, root, tag, binary, root / CHILD_LIB_REL,
            root / FIXED_INPUT_REL, interposer_so, ha,
        )
        if not stdin_results[tag]["emitted"]:
            raise ReleaseError(f"stdin compile {tag} emitted no CLIF")
    good_stdin_out = stdin_results["good"]["emitted"]
    good_stdin_sha = hashlib.sha256(good_stdin_out).hexdigest()
    good_stdin_bytes = len(good_stdin_out)
    if (good_stdin_sha != STDIN_OUTPUT_SHA
            or good_stdin_bytes != STDIN_OUTPUT_BYTES):
        raise ReleaseError(
            f"stdin output identity is {good_stdin_sha}/{good_stdin_bytes} "
            f"expected {STDIN_OUTPUT_SHA}/{STDIN_OUTPUT_BYTES}"
        )
    for tag in ("removed_all",):
        if stdin_results[tag]["emitted"] != good_stdin_out:
            raise ReleaseError(f"stdin fault {tag} output differs from good")
    gstdin = stdin_results["good"]
    if _rows_of(gstdin) != STDIN_GOOD_ROWS:
        raise ReleaseError(
            f"stdin good rows are {_rows_of(gstdin)} expected {STDIN_GOOD_ROWS}"
        )
    for tag in ("removed_all",):
        row = _rows_of(stdin_results[tag])
        if row != STDIN_FAULT_ROWS[tag]:
            raise ReleaseError(
                f"stdin fault {tag} rows are {row} expected {STDIN_FAULT_ROWS[tag]}"
            )
        grow = _rows_of(gstdin)
        for idx in range(3):
            delta = (row[idx][0] - grow[idx][0],
                     row[idx][1] - grow[idx][1])
            if delta != STDIN_FAULT_DELTAS[tag]:
                raise ReleaseError(
                    f"stdin fault {tag} symbol {idx} delta {delta} "
                    f"expected {STDIN_FAULT_DELTAS[tag]}"
                )
        if stdin_results[tag]["totals"]["malloc"] != gstdin["totals"]["malloc"]:
            raise ReleaseError(f"stdin fault {tag} malloc differs from good")
        g_free = gstdin["totals"]["free"]
        f_free = stdin_results[tag]["totals"]["free"]
        g_bytes = gstdin["totals"]["freed_requested_bytes"]
        f_bytes = stdin_results[tag]["totals"]["freed_requested_bytes"]
        delta = (g_free - f_free, g_bytes - f_bytes)
        if delta != STDIN_FAULT_DELTAS[tag]:
            raise ReleaseError(
                f"stdin fault {tag} total delta {delta} "
                f"expected {STDIN_FAULT_DELTAS[tag]}"
            )

    k9_results = {}
    for tag, binary in (("good", child_bin),) + tuple(
            (tag, fault_bins[tag]) for tag in FAULT_NAMES):
        k9_results[tag] = run_k9_heap(
            scratch, root, tag, binary, root / CHILD_LIB_REL,
            root / K9_INPUT_REL, interposer_so, ha,
        )
        if not k9_results[tag]["emitted"]:
            raise ReleaseError(f"k9 compile {tag} emitted no CLIF")
    good_k9_out = k9_results["good"]["emitted"]
    good_k9_sha = hashlib.sha256(good_k9_out).hexdigest()
    good_k9_bytes = len(good_k9_out)
    if good_k9_sha != K9_OUTPUT_SHA or good_k9_bytes != K9_OUTPUT_BYTES:
        raise ReleaseError(
            f"k9 output identity is {good_k9_sha}/{good_k9_bytes} "
            f"expected {K9_OUTPUT_SHA}/{K9_OUTPUT_BYTES}"
        )
    gk9 = k9_results["good"]
    if _rows_of(gk9) != K9_GOOD_ROWS:
        raise ReleaseError(
            f"k9 good rows are {_rows_of(gk9)} expected {K9_GOOD_ROWS}"
        )
    if gk9["totals"]["free"] != K9_GOOD_FREE:
        raise ReleaseError(
            f"k9 good free is {gk9['totals']['free']} expected {K9_GOOD_FREE}"
        )
    k9_deltas = {}
    for tag in FAULT_NAMES:
        res = k9_results[tag]
        if res["emitted"] != good_k9_out:
            raise ReleaseError(f"k9 fault {tag} output differs from good")
        rows = _rows_of(res)
        if rows != K9_FAULT_ROWS[tag]:
            raise ReleaseError(f"k9 fault {tag} rows are {rows} expected {K9_FAULT_ROWS[tag]}")
        check_caller_isolation(
            gk9["callers"], res["callers"], f"k9_{tag}",
            K9_FAULT_CHANGED_ROWS[tag],
        )
        if res["totals"]["malloc"] != gk9["totals"]["malloc"]:
            raise ReleaseError(f"k9 fault {tag} malloc differs from good")
        delta = (gk9["totals"]["free"] - res["totals"]["free"],
                 gk9["totals"]["freed_requested_bytes"]
                 - res["totals"]["freed_requested_bytes"])
        if delta != K9_FAULT_DELTAS[tag]:
            raise ReleaseError(
                f"k9 fault {tag} delta {delta} expected {K9_FAULT_DELTAS[tag]}"
            )
        k9_deltas[tag] = delta

    if vg_available:
        self_vg_rc, self_vg_errs, self_vg_ctx = vg_futs["self"].result()
        stdin_vg_rc, stdin_vg_errs, stdin_vg_ctx = vg_futs["stdin"].result()
        k9_vg_rc, k9_vg_errs, k9_vg_ctx = vg_futs["k9"].result()
        if reuse_pins is not None:
            k14_parent_errs, k14_parent_ctx = reuse_pins[0]
            rev_errs, rev_ctx = reuse_pins[1]
        else:
            k14_parent_rc, k14_parent_errs, k14_parent_ctx = vg_futs["k14"].result()
            rev_rc, rev_errs, rev_ctx = vg_futs["rev"].result()
        vg_pool.shutdown(wait=True)
    else:
        self_vg_errs = self_vg_ctx = None
        stdin_vg_errs = stdin_vg_ctx = None
        k9_vg_errs = k9_vg_ctx = None
        k14_parent_errs = k14_parent_ctx = None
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

    if vg_available:
        if fixed["child"]["vg"] != (0, 0):
            raise ReleaseError(
                f"child fixed-input Valgrind is {fixed['child']['vg']} expected 0/0")
        if fixed["parent"]["vg"] != (0, 0):
            raise ReleaseError(
                f"parent fixed-input Valgrind is {fixed['parent']['vg']} expected 0/0")
        for label, pin in (
            ("child self", (self_vg_errs, self_vg_ctx)),
            ("child stdin", (stdin_vg_errs, stdin_vg_ctx)),
            ("child k9", (k9_vg_errs, k9_vg_ctx)),
        ):
            if pin != (0, 0):
                raise ReleaseError(f"{label} Valgrind is {pin} expected 0/0")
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
    k9_bytes = (root / K9_INPUT_REL).read_bytes()
    if (len(k9_bytes) != 1743
            or hashlib.sha256(k9_bytes).hexdigest()
            != "175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0"):
        raise ReleaseError("k9 input identity differs from recorded probe")
    seed_bytes = (root / CHILD_SEED_REL).read_bytes()
    seed_size = len(seed_bytes)
    seed_sha = hashlib.sha256(seed_bytes).hexdigest()
    if seed_size != CHILD_SEED_SIZE or seed_sha != CHILD_SEED_SHA:
        raise ReleaseError(f"child seed identity is {seed_size}/{seed_sha}")

    if vg_available:
        vg_fields = (
            f"fault_double_free=[heap_failed=yes valgrind={double_errs}/{double_ctx} assertion=failed-as-expected] "
            f"fault_before_read=[valgrind={before_errs}/{before_ctx} assertion=failed-as-expected] "
            f"valgrind_child_self={self_vg_errs}/{self_vg_ctx} "
            f"valgrind_child_fixed_input={fixed['child']['vg'][0]}/{fixed['child']['vg'][1]} "
            f"valgrind_child_stdin={stdin_vg_errs}/{stdin_vg_ctx} "
            f"valgrind_child_k9={k9_vg_errs}/{k9_vg_ctx} "
            f"valgrind_k14_parent={k14_parent_errs}/{k14_parent_ctx} "
            f"valgrind_reverted_k22={rev_errs}/{rev_ctx} "
        )
    else:
        skip = f"skip-reason-{VG_SKIP_REASON}"
        vg_fields = (
            f"fault_double_free=[heap_failed=yes valgrind={skip} assertion=preserved-by-named-skip] "
            f"fault_before_read=[valgrind={skip} assertion=preserved-by-named-skip] "
            f"valgrind_child_self={skip} "
            f"valgrind_child_fixed_input={skip} "
            f"valgrind_child_stdin={skip} "
            f"valgrind_child_k9={skip} "
            f"valgrind_k14_parent={skip} "
            f"valgrind_reverted_k22={skip} "
        )
    rows = lambda r: f"{r[0]}/{r[1]}"

    def fault_summary(name):
        fr = fault_results[name][0]
        d = FAULT_SELF_DELTAS[name]
        return (
            f"fault_{name}=[mlDefnName={rows(fr[0])} "
            f"mlBytesName={rows(fr[1])} mlDataTypeName={rows(fr[2])} "
            f"release_delta={d[0]}/{d[1]} assertion=failed-as-expected] "
        )
    fault_summaries = "".join(fault_summary(n) for n in FAULT_NAMES)
    k9_all = k9_results["removed_all"]
    k9_all_delta = k9_deltas["removed_all"]
    first = (
        "K33 RELEASE OK: "
        f"fixed_input={FIXED_INPUT_REL} fixed_input_bytes={fixed_size} "
        f"fixed_input_sha256={fixed_sha} "
        f"output_sha256={EXPECTED_OUTPUT_SHA} output_bytes={EXPECTED_OUTPUT_BYTES} "
        f"child_seed_size={seed_size} child_seed_sha256={seed_sha} "
        f"parent_mlDefnName={rows(parent_rows[0])} "
        f"parent_mlBytesName={rows(parent_rows[1])} "
        f"parent_mlDataTypeName={rows(parent_rows[2])} "
        f"child_mlDefnName={rows(child_rows[0])} "
        f"child_mlBytesName={rows(child_rows[1])} "
        f"child_mlDataTypeName={rows(child_rows[2])} "
        f"release_blocks={rel_blocks} release_bytes={rel_bytes} "
        f"parent_source_release={parent_rel_blocks}/{parent_rel_bytes} "
        f"{fault_summaries}"
        f"fixed_per_cycle_release={PROBE_PER_CYCLE[0]}/{PROBE_PER_CYCLE[1]} "
        f"fixed_removed_all_delta={PROBE_FAULT_DELTAS['removed_all'][0]}/{PROBE_FAULT_DELTAS['removed_all'][1]} "
        f"k9_good_mlDefnName={rows(gk9['row_defn'])} "
        f"k9_good_mlBytesName={rows(gk9['row_bytes'])} "
        f"k9_good_mlDataTypeName={rows(gk9['row_data'])} "
        f"k9_removed_all_mlDefnName={rows(k9_all['row_defn'])} "
        f"k9_removed_all_mlBytesName={rows(k9_all['row_bytes'])} "
        f"k9_removed_all_mlDataTypeName={rows(k9_all['row_data'])} "
        f"k9_release_delta={k9_all_delta[0]}/{k9_all_delta[1]} "
        f"k9_output_sha256={good_k9_sha} k9_output_bytes={good_k9_bytes} "
        "k9_good_fault_output_equal=yes "
        f"stdin_good_mlDefnName={rows(gstdin['row_defn'])} "
        f"stdin_good_mlBytesName={rows(gstdin['row_bytes'])} "
        f"stdin_good_mlDataTypeName={rows(gstdin['row_data'])} "
        f"stdin_good_mlLoadProgram={rows(gstdin['row_loadprog'])} "
        f"stdin_removed_all_mlDefnName={rows(stdin_results['removed_all']['row_defn'])} "
        f"stdin_removed_all_mlBytesName={rows(stdin_results['removed_all']['row_bytes'])} "
        f"stdin_removed_all_mlDataTypeName={rows(stdin_results['removed_all']['row_data'])} "
        f"stdin_release_delta={STDIN_FAULT_DELTAS['removed_all'][0]}/{STDIN_FAULT_DELTAS['removed_all'][1]} "
        f"stdin_removed_all_delta={STDIN_FAULT_DELTAS['removed_all'][0]}/{STDIN_FAULT_DELTAS['removed_all'][1]} "
        f"stdin_output_sha256={good_stdin_sha} stdin_output_bytes={good_stdin_bytes} "
        "stdin_good_fault_output_equal=yes "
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
            f"mlDefnName={rows(hrows[0])} mlBytesName={rows(hrows[1])} "
            f"mlDataTypeName={rows(hrows[2])} mlLoadProgram={rows(hrows[3])}"
        )
    lines.append(
        f"ISOLATED good_vs_fault_removed_all_delta={FAULT_SELF_DELTAS['removed_all'][0]}/{FAULT_SELF_DELTAS['removed_all'][1]} "
        f"full_release={CHILD_RELEASE[0]}/{CHILD_RELEASE[1]} "
        "emitted_clif_equals_current=yes no_other_caller_row_changed=yes "
        "sites=6 delta_explained=mlDefnName_mlBytesName_mlDataTypeName"
    )
    mc_series = [
        ("parent", fixed["parent"]),
        ("child", fixed["child"]),
        ("fault_removed_all", fault_fixed["removed_all"]),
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
        "FIXED output_equality=yes zero_invalid_double_free=yes "
        "positive_allocation=yes series_identical=yes "
        "fault_per_cycle_malloc_equality=yes "
        f"child_cycle0={child_cycles[0]['malloc']}/{child_cycles[0]['free']}/{child_cycles[0]['live']} "
        f"child_cycle6={child_cycles[6]['malloc']}/{child_cycles[6]['free']}/{child_cycles[6]['live']} "
        f"parent_cycle0={parent_cycles[0]['malloc']}/{parent_cycles[0]['free']}/{parent_cycles[0]['live']} "
        f"parent_cycle6={parent_cycles[6]['malloc']}/{parent_cycles[6]['free']}/{parent_cycles[6]['live']} "
        f"parent_control_spread_kib={fixed['parent']['control_spread']} "
        f"child_control_spread_kib={fixed['child']['control_spread']} "
        f"per_cycle_release_blocks={PROBE_PER_CYCLE[0]} "
        f"per_cycle_release_bytes={PROBE_PER_CYCLE[1]} "
        "single_input_limitation=current_test_k14_select_probe_only "
        "file_site_exercised=yes stdin_control_only=yes k9_data_arm=yes "
        "outcome=not_met"
    )
    for tag in FAULT_NAMES:
        frows, ftotals, _ = fault_results[tag]
        lines.append(
            f"FAULT {tag} mlDefnName={rows(frows[0])} "
            f"mlBytesName={rows(frows[1])} mlDataTypeName={rows(frows[2])} "
            f"malloc={ftotals['malloc']} free={ftotals['free']} "
            f"live={ftotals['live']} "
            f"release_delta={FAULT_SELF_DELTAS[tag][0]}/{FAULT_SELF_DELTAS[tag][1]} "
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
            "failure_line=invalid_read_of_freed_name_result_tuple assertion=failed-as-expected"
        )
        lines.append(
            f"VALGRIND child_self={self_vg_errs}/{self_vg_ctx} "
            f"child_fixed_input={fixed['child']['vg'][0]}/{fixed['child']['vg'][1]} "
            f"child_stdin={stdin_vg_errs}/{stdin_vg_ctx} "
            f"child_k9={k9_vg_errs}/{k9_vg_ctx} "
            f"k14_parent={k14_parent_errs}/{k14_parent_ctx} "
            f"reverted_k22={rev_errs}/{rev_ctx} "
            f"fault_double_free={double_errs}/{double_ctx} "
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
    for tag in ("good",) + FAULT_NAMES:
        res = k9_results[tag]
        total = res["totals"]
        d = (0, 0) if tag == "good" else k9_deltas[tag]
        lines.append(
            f"K9 {tag} mlDefnName={rows(res['row_defn'])} "
            f"mlBytesName={rows(res['row_bytes'])} "
            f"mlDataTypeName={rows(res['row_data'])} "
            f"mlLoadProgram={rows(res['row_loadprog'])} "
            f"malloc={total['malloc']} free={total['free']} "
            f"live={total['live']} requested_bytes={total['requested_bytes']} "
            f"freed_requested_bytes={total['freed_requested_bytes']} "
            f"live_requested_bytes={total['live_requested_bytes']} "
            f"release_delta={d[0]}/{d[1]} "
            f"output_sha256={good_k9_sha} output_bytes={good_k9_bytes} "
            "output_equals_good=yes zero_invalid_double_free=yes"
        )
    for tag in ("good", "removed_all"):
        res = stdin_results[tag]
        total = res["totals"]
        lines.append(
            f"STDIN {tag} mlDefnName={rows(res['row_defn'])} "
            f"mlBytesName={rows(res['row_bytes'])} "
            f"mlDataTypeName={rows(res['row_data'])} "
            f"mlLoadProgram={rows(res['row_loadprog'])} "
            f"malloc={total['malloc']} free={total['free']} "
            f"live={total['live']} requested_bytes={total['requested_bytes']} "
            f"freed_requested_bytes={total['freed_requested_bytes']} "
            f"live_requested_bytes={total['live_requested_bytes']} "
            f"output_sha256={good_stdin_sha} output_bytes={good_stdin_bytes} "
            "output_equals_good=yes"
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
    if not lines or not lines[0].startswith("K33 RELEASE OK: "):
        raise ReleaseError("missing K33 RELEASE OK line")
    first = lines[0]
    required = (
        f"child_seed_size={CHILD_SEED_SIZE}",
        f"child_seed_sha256={CHILD_SEED_SHA}",
        f"output_sha256={EXPECTED_OUTPUT_SHA}",
        f"output_bytes={EXPECTED_OUTPUT_BYTES}",
        f"stdin_output_sha256={STDIN_OUTPUT_SHA}",
        f"stdin_output_bytes={STDIN_OUTPUT_BYTES}",
        "parent_mlDefnName=1946/62272",
        "parent_mlBytesName=728/23296",
        "parent_mlDataTypeName=22/880",
        "child_mlDefnName=0/0",
        "child_mlBytesName=0/0",
        "child_mlDataTypeName=0/0",
        "release_blocks=2696 release_bytes=86448",
        "parent_source_release=2696/86448",
        "fault_removed_all=[mlDefnName=1946/62272 mlBytesName=728/23296 mlDataTypeName=22/880 release_delta=2696/86448 assertion=failed-as-expected]",
        "fault_removed_defn_collect=[mlDefnName=973/31136 mlBytesName=0/0 mlDataTypeName=0/0 release_delta=973/31136 assertion=failed-as-expected]",
        "fault_removed_defn_rewrite=[mlDefnName=973/31136 mlBytesName=0/0 mlDataTypeName=0/0 release_delta=973/31136 assertion=failed-as-expected]",
        "fault_removed_bytes_collect=[mlDefnName=0/0 mlBytesName=364/11648 mlDataTypeName=0/0 release_delta=364/11648 assertion=failed-as-expected]",
        "fault_removed_bytes_rewrite=[mlDefnName=0/0 mlBytesName=364/11648 mlDataTypeName=0/0 release_delta=364/11648 assertion=failed-as-expected]",
        "fault_removed_data_collect=[mlDefnName=0/0 mlBytesName=0/0 mlDataTypeName=11/440 release_delta=11/440 assertion=failed-as-expected]",
        "fault_removed_data_rewrite=[mlDefnName=0/0 mlBytesName=0/0 mlDataTypeName=11/440 release_delta=11/440 assertion=failed-as-expected]",
        "fixed_per_cycle_release=44/1408",
        "fixed_removed_all_delta=44/1408",
        f"k9_output_sha256={K9_OUTPUT_SHA}",
        f"k9_output_bytes={K9_OUTPUT_BYTES}",
        "k9_good_mlDefnName=0/0",
        "k9_good_mlBytesName=0/0",
        "k9_good_mlDataTypeName=0/0",
        "k9_removed_all_mlDefnName=62/1984",
        "k9_removed_all_mlBytesName=2/64",
        "k9_removed_all_mlDataTypeName=4/160",
        "k9_release_delta=68/2208",
        "k9_good_fault_output_equal=yes",
        "stdin_good_mlDefnName=0/0",
        "stdin_good_mlBytesName=0/0",
        "stdin_good_mlDataTypeName=0/0",
        "stdin_good_mlLoadProgram=1/32",
        "stdin_removed_all_mlDefnName=0/0",
        "stdin_removed_all_mlBytesName=0/0",
        "stdin_removed_all_mlDataTypeName=0/0",
        "stdin_release_delta=0/0",
        "stdin_removed_all_delta=0/0",
        "stdin_good_fault_output_equal=yes",
        "fault_per_cycle_malloc_equality=yes",
        "fault_double_free=[heap_failed=yes",
        "fault_before_read=[valgrind=",
        "leak_check=no",
        "OUTCOME T-C3=not met",
    )
    for token in required:
        if token not in first:
            raise ReleaseError(f"report missing token: {token}")
    full_vg = (
        "valgrind_child_self=0/0",
        "valgrind_child_fixed_input=0/0",
        "valgrind_child_stdin=0/0",
        "valgrind_child_k9=0/0",
        "valgrind_k14_parent=21/5",
        "valgrind_reverted_k22=30811/52",
        f"fault_double_free=[heap_failed=yes valgrind={FAULT_DOUBLE_FREE_PIN[0]}/{FAULT_DOUBLE_FREE_PIN[1]} assertion=failed-as-expected]",
        f"fault_before_read=[valgrind={FAULT_BEFORE_READ_PIN[0]}/{FAULT_BEFORE_READ_PIN[1]} assertion=failed-as-expected]",
    )
    skip = f"skip-reason-{VG_SKIP_REASON}"
    skip_vg = (
        f"valgrind_child_self={skip}",
        f"valgrind_child_fixed_input={skip}",
        f"valgrind_child_stdin={skip}",
        f"valgrind_child_k9={skip}",
        f"valgrind_k14_parent={skip}",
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
        "MC fault_removed_all ": 7,
        "FIXED ": 1, "FAULT ": 9, "K9 ": 8, "STDIN ": 2,
        "VALGRIND ": 1, "INSTRUMENT_LIMITS ": 1,
    }
    for prefix, count in counts.items():
        if sum(1 for line in lines if line.startswith(prefix)) != count:
            raise ReleaseError(f"report line {prefix.strip()} count is not {count}")
    heap_rows = {
        "parent": "mlDefnName=1946/62272 mlBytesName=728/23296 mlDataTypeName=22/880 mlLoadProgram=1/32",
        "child": "mlDefnName=0/0 mlBytesName=0/0 mlDataTypeName=0/0 mlLoadProgram=1/32",
        "x1": "mlDefnName=0/0 mlBytesName=0/0 mlDataTypeName=0/0 mlLoadProgram=1/32",
        "x2": "mlDefnName=1946/62272 mlBytesName=728/23296 mlDataTypeName=22/880 mlLoadProgram=1/32",
    }
    for tag in ("parent", "child", "x1", "x2"):
        prefix = f"HEAP {tag} "
        line = next((l for l in lines if l.startswith(prefix)), None)
        if line is None:
            raise ReleaseError(f"report missing HEAP {tag} line")
        expected = EXPECTED_HEAP_LINES[tag]
        if expected not in text:
            raise ReleaseError(f"HEAP {tag} totals differ from recorded k33 values")
        if heap_rows[tag] not in line:
            raise ReleaseError(f"HEAP {tag} caller rows differ from recorded k33 rows")
    for tag in FAULT_NAMES:
        expected = FAULT_SELF_TOTALS[tag]
        if expected not in text:
            raise ReleaseError(f"FAULT {tag} totals differ from recorded k33 values")
        d = FAULT_SELF_DELTAS[tag]
        token = f"FAULT {tag} "
        line = next((l for l in lines if l.startswith(token)), None)
        if line is None:
            raise ReleaseError(f"report missing FAULT {tag} line")
        if f"release_delta={d[0]}/{d[1]}" not in line:
            raise ReleaseError(f"FAULT {tag} release delta differs")
    m_stdin = re.search(r"stdin_output_sha256=([0-9a-f]{64}) stdin_output_bytes=(\d+)", first)
    if m_stdin is None:
        raise ReleaseError("report stdin output identity missing")
    if m_stdin.group(1) != STDIN_OUTPUT_SHA or int(m_stdin.group(2)) != STDIN_OUTPUT_BYTES:
        raise ReleaseError("report stdin output identity differs from recorded pin")
    if not re.search(r"STDIN good .*output_sha256=" + m_stdin.group(1) + r" output_bytes=" + m_stdin.group(2), text):
        raise ReleaseError("report STDIN good output identity differs")
    if "delta_explained=mlDefnName_mlBytesName_mlDataTypeName" not in text:
        raise ReleaseError("isolated delta explanation missing")
    if "single_input_limitation=current_test_k14_select_probe_only" not in text:
        raise ReleaseError("single-input limitation missing")
    if "stdin_control_only=yes" not in text:
        raise ReleaseError("stdin control-only marker missing")
    if "k9_data_arm=yes" not in text:
        raise ReleaseError("k9 data-arm marker missing")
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
    for tag in ("parent", "child", "fault_removed_all"):
        if sorted(mc.get(tag, {})) != list(range(0, 7)):
            raise ReleaseError(f"MC {tag} cycles are missing")
    for tag, expected in PROBE_FAULT_DELTAS.items():
        mc_tag = f"fault_{tag}"
        for cycle in range(0, 7):
            cf = mc["child"][cycle]
            ff = mc[mc_tag][cycle]
            if ff["malloc"] != cf["malloc"]:
                raise ReleaseError(
                    f"MC {mc_tag} cycle {cycle} malloc differs from child")
            if cycle > 0:
                cb = mc["child"][cycle - 1]
                fb = mc[mc_tag][cycle - 1]
                g_free = cf["free"] - cb["free"]
                f_free = ff["free"] - fb["free"]
                g_bytes = (cf["freed_requested_bytes"]
                           - cb["freed_requested_bytes"])
                f_bytes = (ff["freed_requested_bytes"]
                           - fb["freed_requested_bytes"])
                delta = (g_free - f_free, g_bytes - f_bytes)
                if delta != expected:
                    raise ReleaseError(
                        f"MC {mc_tag} cycle {cycle} release delta {delta} "
                        f"expected {expected}")
    k9 = {}
    for line in lines:
        if line.startswith("K9 "):
            parts = line.split()
            tag = parts[1]
            fields = {}
            for item in parts[2:]:
                if "=" in item:
                    key, value = item.split("=", 1)
                    fields[key] = value
            k9[tag] = fields
    if sorted(k9) != sorted(("good",) + FAULT_NAMES):
        raise ReleaseError("K9 arm tags missing")
    for tag in FAULT_NAMES:
        if k9[tag]["release_delta"] != f"{K9_FAULT_DELTAS[tag][0]}/{K9_FAULT_DELTAS[tag][1]}":
            raise ReleaseError(f"K9 {tag} release delta differs")
        if k9[tag]["output_equals_good"] != "yes":
            raise ReleaseError(f"K9 {tag} output equality missing")
        if k9[tag]["zero_invalid_double_free"] != "yes":
            raise ReleaseError(f"K9 {tag} zero invalid/double free missing")
    for line in lines:
        if line.startswith("FAULT double_free "):
            if vg_mode == "full":
                m = re.search(r"valgrind_errors=(\d+) valgrind_contexts=(\d+)", line)
                if m is None or int(m.group(1)) <= 0 or int(m.group(2)) <= 0:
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
                for token in ("0/0", "21/5", "30811/52", "0 errors from 0 contexts",
                              "fault_double_free=", "fault_before_read="):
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
        description="talma_k33 loader name-extractor result-tuple release evidence"
    )
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    ap.add_argument("--validate-report", default=None)
    ap.add_argument("--parent-bin", default=None)
    ap.add_argument("--child-bin", default=None)
    ap.add_argument("--k13-bin", default=None)
    ap.add_argument("--k21-bin", default=None)
    ap.add_argument("--immutable-valgrind-report", default=None)
    args = ap.parse_args()
    if args.validate_report:
        path = pathlib.Path(args.validate_report)
        try:
            text = path.read_text(encoding="utf-8")
            validate_report_text(text)
        except (OSError, ReleaseError) as exc:
            print(f"K33 RELEASE FAIL: {exc}")
            return 1
        print("K33 RELEASE OK: report_valid=yes release_blocks=2696 "
              "release_bytes=86448 faults=9 sites=6 k9_delta=68/2208 "
              "stdin_delta=0/0 outcome=not_met")
        return 0
    root = pathlib.Path(args.root).resolve()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k33-release-"))
    try:
        report = build_report(root, args, scratch)
        validate_report_text(report)
    except (OSError, ReleaseError) as exc:
        print(f"K33 RELEASE FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
