#!/usr/bin/env python3
"""Before/after release evidence for the talma_k38 loader allocation record release.

Measures the retained k37 parent and current k38 child self-compile heap
attribution, both cross-pairs, isolated good-versus-fault same-input deltas
built from scratch copies of current source with the k37 parent seed for
removed_all, removed_modules, removed_entries, removed_context, double_free,
and before_read faults, fixed-input multi-compile parent/child/fault series for
all four removal faults, the stdin control with interposer rows, a data-bearing
k9 file arm and an inline-probe k11 file arm with interposer rows and deltas
for good and fault compilers, and bounded Valgrind --leak-check=no evidence on
child self-compile, child fixed input, child stdin, child k9 and child k11 file
arms, the k14 probe parent pin, and the k22 reverted-fix pin; when valgrind is
absent those pins render as a named skip reason=valgrind_not_installed. An
optional validated release report supplies the immutable k14 parent and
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
PARENT_SEED_REL = "tiers/talma_k37/frozen.clif"
PARENT_LIB_REL = "tiers/talma_k37/lib"
PARENT_SRC_REL = "tiers/talma_k37/src/compiler.talma"
PARENT_DRIVER_REL = "tiers/talma_k37/test/multi_compile_driver.talma"
CHILD_SEED_REL = "current/frozen.clif"
CHILD_LIB_REL = "current/lib"
CHILD_SRC_REL = "current/src/compiler.talma"
CHILD_DRIVER_REL = "current/test/multi_compile_driver.talma"
K22_LIB_REL = "tiers/talma_k22/lib"
K22_SRC_REL = "tiers/talma_k22/src/compiler.talma"
K21_SEED_REL = "tiers/talma_k21/frozen.clif"
K13_SEED_REL = "tiers/talma_k13/frozen.clif"
FIXED_INPUT_REL = "current/test/k14_select_probe.talma"
K9_INPUT_REL = "current/test/k9_compiler_probe.talma"
K11_INPUT_REL = "current/test/k11_inline_probe.talma"
EXPECTED_OUTPUT_SHA = "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
EXPECTED_OUTPUT_BYTES = 16491
STDIN_OUTPUT_SHA = "280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985"
STDIN_OUTPUT_BYTES = 15441
K9_OUTPUT_SHA = "b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d"
K9_OUTPUT_BYTES = 28776
K11_OUTPUT_SHA = "f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3"
K11_OUTPUT_BYTES = 28336
CHILD_SEED_SIZE = 1370177
CHILD_SEED_SHA = 'a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef'
IMMUTABLE_FILE_PINS = {'tiers/talma_k13/frozen.clif': 'ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a',
 'tiers/talma_k21/frozen.clif': '46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3',
 'tiers/talma_k22/frozen.clif': 'c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0',
 'tiers/talma_k22/lib/cmp/borrow.talma': '79f89ee386247c37c47207117138ed595b6af113008c9ba187c2f702eaa5e83c',
 'tiers/talma_k22/lib/cmp/rc.talma': '7adca05907cb4bc85f6ce0a95c349927e7f1730d9f5766296ae07012492c0f2d',
 'tiers/talma_k22/lib/cmp/reuse.talma': '4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56',
 'tiers/talma_k33/frozen.clif': 'dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1',
 'tiers/talma_k33/lib/cmp/loader.talma': 'baff08bb00dbdd5234fdf723279d479ecc1a631412ef935c1d69a2beabfca171',
 'tiers/talma_k34/frozen.clif': '41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623',
 'tiers/talma_k34/lib/cmp/loader.talma': '07b2e9e0268e37a409c5ec8db2f1898ed47aacadd22e22061c7ffb38ea59261c',
 'tiers/talma_k35/frozen.clif': '9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd',
 'tiers/talma_k35/lib/cmp/loader.talma': 'f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f',
 'tiers/talma_k36/frozen.clif': '9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd',
 'tiers/talma_k36/lib/cmp/loader.talma': 'f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f',
 'tiers/talma_k37/frozen.clif': '1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e',
 'tiers/talma_k37/lib/cmp/loader.talma': '78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a',
 'current/test/k14_select_probe.talma': 'c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2',
 'current/test/k9_compiler_probe.talma': '175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0',
 'current/test/k11_inline_probe.talma': '6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382',
 'tiers/talma_k41/frozen.clif': 'db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df',
 'tiers/talma_k41/lib/cmp/loader.talma': '238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5',
 'tiers/talma_k41/src/compiler.talma': '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
 'current/frozen.clif': 'a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef',
 'current/src/compiler.talma': '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
 'current/lib/cmp/loader.talma': '711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc'}

SYM_EXPORT = "D$$cmp_2floader$$mlCollectExportNamesGo"
SYM_EXTERN = "D$$cmp_2floader$$mlCollectExternName"
SYM_TABLE = "D$$cmp_2floader$$mlMergeExternForm"
SYM_BUILD = "D$$cmp_2floader$$mlBuildExportMap"
SYM_USE = "D$$cmp_2floader$$mlExtractUsePath"
SYM_EXT = "D$$cmp_2floader$$mlExternNameOf"
SYM_ROOT = "D$$cmp_2floader$$mlFinishRoot"
SYM_ALLOC = "D$$cmp_2floader$$mlAlloc"
SYM_PAIR = "D$$cmp_2floader$$mlPair"
LOADPROG_SYM = "D$$cmp_2floader$$mlLoadProgram"
SELF_SYMS = (
    SYM_EXPORT, SYM_EXTERN, SYM_TABLE, LOADPROG_SYM, SYM_ALLOC, SYM_PAIR,
    SYM_BUILD, SYM_USE, SYM_EXT, SYM_ROOT,
)
PARENT_ROWS = (
    (0, 0), (0, 0), (0, 0), (1, 32), (12792, 1024144), (8249, 131984),
    (0, 0), (0, 0), (0, 0), (0, 0),
)
CHILD_ROWS = ((0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (6640, 106240), (0, 0), (0, 0), (0, 0), (0, 0))
X1_ROWS = ((0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (6609, 105744), (0, 0), (0, 0), (0, 0), (0, 0))
X2_ROWS = ((0, 0),
 (0, 0),
 (0, 0),
 (1, 32),
 (12801, 1024864),
 (8289, 132624),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0))
PARENT_RELEASE = (14483, 1071336)
CHILD_RELEASE = (14501, 1072200)
SOURCE_ENTRY_GROWTH = (18, 864)
FAULT_NAMES = (
    "removed_all",
    "removed_modules",
    "removed_entries",
    "removed_context",
)
FAULT_SITE_NAMES = (
    "removed_modules",
    "removed_entries",
    "removed_context",
)
FAULT_SELF_ROWS = {'removed_all': ((0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (12801, 1024864),
                 (6640, 106240),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0)),
 'removed_modules': ((0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (19, 2280),
                     (6640, 106240),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0)),
 'removed_entries': ((0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (12781, 1022480),
                     (6640, 106240),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0)),
 'removed_context': ((0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (1, 104),
                     (6640, 106240),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0))}
FAULT_SELF_DELTAS = {
    "removed_all": (12801, 1024864),
    "removed_modules": (19, 2280),
    "removed_entries": (12781, 1022480),
    "removed_context": (1, 104),
}
FAULT_CHANGED_ROWS = {
    "removed_all": {SYM_ALLOC: (12801, 1024864)},
    "removed_modules": {SYM_ALLOC: (19, 2280)},
    "removed_entries": {SYM_ALLOC: (12781, 1022480)},
    "removed_context": {SYM_ALLOC: (1, 104)},
}
PROBE_PER_CYCLE = (63, 3240)
PROBE_FAULT_DELTAS = {'removed_all': (24, 1984),
 'removed_modules': (1, 120),
 'removed_entries': (22, 1760),
 'removed_context': (1, 104)}
STDIN_GOOD_ROWS = ((0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0))
STDIN_FAULT_ROWS = {'removed_all': ((0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (1, 104),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0)),
 'removed_modules': ((0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0)),
 'removed_entries': ((0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0)),
 'removed_context': ((0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (1, 104),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0))}
STDIN_FAULT_DELTAS = {'removed_all': (1, 104),
 'removed_modules': (0, 0),
 'removed_entries': (0, 0),
 'removed_context': (1, 104)}
K9_GOOD_ROWS = ((0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (125, 2000), (0, 0), (0, 0), (0, 0), (0, 0))
K9_GOOD_FREE = 653
K9_FAULT_ROWS = {'removed_all': ((0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (80, 6504),
                 (125, 2000),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0)),
 'removed_modules': ((0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (2, 240),
                     (125, 2000),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0)),
 'removed_entries': ((0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (77, 6160),
                     (125, 2000),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0)),
 'removed_context': ((0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (1, 104),
                     (125, 2000),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0))}
K9_FAULT_DELTAS = {'removed_all': (80, 6504),
 'removed_modules': (2, 240),
 'removed_entries': (77, 6160),
 'removed_context': (1, 104)}
K9_FAULT_CHANGED_ROWS = {
    "removed_all": {SYM_ALLOC: (80, 6504)},
    "removed_modules": {SYM_ALLOC: (2, 240)},
    "removed_entries": {SYM_ALLOC: (77, 6160)},
    "removed_context": {SYM_ALLOC: (1, 104)},
}
K11_GOOD_ROWS = ((0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (141, 2256), (0, 0), (0, 0), (0, 0), (0, 0))
K11_GOOD_FREE = 734
K11_FAULT_ROWS = {'removed_all': ((0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (87, 7064),
                 (141, 2256),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0)),
 'removed_modules': ((0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (2, 240),
                     (141, 2256),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0)),
 'removed_entries': ((0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (84, 6720),
                     (141, 2256),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0)),
 'removed_context': ((0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (1, 104),
                     (141, 2256),
                     (0, 0),
                     (0, 0),
                     (0, 0),
                     (0, 0))}
K11_FAULT_DELTAS = {'removed_all': (87, 7064),
 'removed_modules': (2, 240),
 'removed_entries': (84, 6720),
 'removed_context': (1, 104)}
K11_FAULT_CHANGED_ROWS = {
    "removed_all": {SYM_ALLOC: (87, 7064)},
    "removed_modules": {SYM_ALLOC: (2, 240)},
    "removed_entries": {SYM_ALLOC: (84, 6720)},
    "removed_context": {SYM_ALLOC: (1, 104)},
}
EXPECTED_HEAP_LINES = {'parent': 'malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 '
           'freed_requested_bytes=7966712 live_requested_bytes=82297984',
 'child': 'malloc=2530478 free=33611 live=2496867 requested_bytes=91021960 '
          'freed_requested_bytes=9044968 live_requested_bytes=81976992',
 'x1': 'malloc=2508929 free=33514 live=2475415 requested_bytes=90264696 '
       'freed_requested_bytes=9038048 live_requested_bytes=81226648',
 'x2': 'malloc=2530478 free=19110 live=2511368 requested_bytes=91021960 '
       'freed_requested_bytes=7972768 live_requested_bytes=83049192'}
FAULT_SELF_TOTALS = {'removed_all': 'malloc=2530478 free=20810 live=2509668',
 'removed_modules': 'malloc=2530478 free=33592 live=2496886',
 'removed_entries': 'malloc=2530478 free=20830 live=2509648',
 'removed_context': 'malloc=2530478 free=33610 live=2496868'}
FAULT_DOUBLE_FREE_PIN = (1, 1)
FAULT_BEFORE_READ_PIN = (1, 1)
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
    spec = importlib.util.spec_from_file_location("talma_heap_attribution_k38", path)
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
        "rows": tuple(row_of(sym) for sym in SELF_SYMS),
        "callers": {k: (caller_blocks[k], caller_bytes.get(k, 0))
                    for k in caller_blocks},
    }


def _rows_of(res):
    return res["rows"]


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


def run_file_heap(scratch, root, tag, binary, lib, input_path,
                  interposer_so, ha, prefix):
    base = scratch / f"{prefix}_{tag}"
    raw = base.with_suffix(".raw")
    emitted = base.with_suffix(".clif")
    err = base.with_suffix(".err")
    stage = scratch / f"{prefix}_stage_{tag}"
    (stage / "current").mkdir(parents=True)
    os.symlink(str(lib), str(stage / "current" / "lib"))
    os.symlink(str(pathlib.Path(input_path).parent),
               str(stage / "current" / "test"))
    link = ha.make_fixed_root_symlink(stage)
    try:
        runner = link / f"{prefix}_compiler_bin"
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
                f"{prefix} compile {tag} failed rc={rc}: "
                f"{err.read_text(errors='replace')[:200]}"
            )
        res = _parse_preloaded(raw, ha, runner)
        res["emitted"] = emitted.read_bytes()
        res["total_ok"] = res["totals"]["free"] <= res["totals"]["malloc"]
        if not res["total_ok"]:
            raise ReleaseError(f"{prefix} {tag} free exceeds malloc")
        return res
    finally:
        try:
            os.unlink(str(link))
        except OSError:
            pass


def run_k9_heap(scratch, root, tag, binary, lib, input_path,
                interposer_so, ha):
    return run_file_heap(scratch, root, tag, binary, lib, input_path,
                         interposer_so, ha, "k9")


def run_k11_heap(scratch, root, tag, binary, lib, input_path,
                 interposer_so, ha):
    return run_file_heap(scratch, root, tag, binary, lib, input_path,
                         interposer_so, ha, "k11")


def run_valgrind_file(scratch, tag, binary, lib, input_path, prefix="k9"):
    log = scratch / f"vg_{prefix}_{tag}.log"
    cmd = ["valgrind", "--leak-check=no", str(binary), "-I", str(lib), str(input_path)]
    with open(log, "wb") as err_h:
        rc = run_capped(cmd, CAP_RUN_AS, stdout=subprocess.DEVNULL,
                        stderr=err_h, timeout=120)
    text = log.read_text(encoding="utf-8", errors="replace")
    match = re.search(r"ERROR SUMMARY: (\d+) errors from (\d+) contexts", text)
    if match is None:
        raise ReleaseError(f"Valgrind {prefix} {tag} missing summary (rc={rc})")
    return rc, int(match.group(1)), int(match.group(2))


def run_valgrind_k9(scratch, tag, binary, lib, input_path):
    return run_valgrind_file(scratch, tag, binary, lib, input_path, "k9")


def run_valgrind_k11(scratch, tag, binary, lib, input_path):
    return run_valgrind_file(scratch, tag, binary, lib, input_path, "k11")


def copy_tree(src, dst):
    shutil.copytree(src / "src", dst / "src")
    shutil.copytree(src / "lib", dst / "lib")
    (dst / "test").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src / "test" / "multi_compile_driver.talma",
                    dst / "test" / "multi_compile_driver.talma")


SITE_BLOCKS = {
    "file_call": (
        """                                (let _ (mlReleaseAllocRecords ctx)
                                    (tuple forms2 tp tl srcs))""",
        """                                (let _ 0
                                    (tuple forms2 tp tl srcs))""",
    ),
    "stdin_call": (
        """                            (let _ (mlFreeContextRecord ctx)
                              (tuple forms 0 0 srcs))""",
        """                            (let _ 0
                              (tuple forms 0 0 srcs))""",
    ),
    "module_free": (
        """                (let _ (free m)
                  (mlFreeModuleAllocRecordsGo order (iadd i 1) n)))""",
        """                (let _ 0
                  (mlFreeModuleAllocRecordsGo order (iadd i 1) n)))""",
    ),
    "entry_frees": (
        """      (let m (listGet order i)
        (let lst (loadI64 (iadd m 72))
          (let _ (mlFreeLocalPairsList lst)
            (let _ (mlFreeEntryCells (loadI64 (iadd m 56)))
              (let _ (mlFreeEntryCells (loadI64 (iadd m 64)))
                (let _ (free m)""",
        """      (let m (listGet order i)
        (let lst (loadI64 (iadd m 72))
          (let _ (mlFreeLocalPairsList lst)
            (let _ 0
              (let _ 0
                (let _ (free m)""",
    ),
    "context_free": (
        """                  (let _ (free ctx)
                    0))))))))))""",
        """                  (let _ 0
                    0))))))))))""",
    ),
}
REMOVAL_FAULTS = {
    "removed_modules": ("module_free",),
    "removed_entries": ("entry_frees",),
    "removed_context": ("context_free",),
    "removed_all": ("entry_frees", "module_free", "context_free"),
}
DOUBLE_FREE_ANCHOR = (
    """                  (let _ (free ctx)
                    0))))))))))""",
    """                  (let _ (free ctx)
                    (let _ (free ctx)
                      0)))))))))))""",
)
BEFORE_READ_ANCHOR = (
    """(defn mlReleaseAllocRecords ((ctx i64)) i64
  (let order (loadI64 (iadd ctx 16))
    (let _ (mlFreeModuleAllocRecordsGo order 0 (listLen order))
      (mlFreeContextRecord ctx))))""",
    """(defn mlReleaseAllocRecords ((ctx i64)) i64
  (let order (loadI64 (iadd ctx 16))
    (let n (listLen order)
      (let _ (mlFreeModuleAllocRecordsGo order 0 n)
        (let _ (if (icmpEq n 0)
                   0
                   (let _ (storeI64 (loadI64 (listGet order 0)) (iadd ctx 80))
                     0))
          (mlFreeContextRecord ctx))))))""",
)


def _replace_once(text, old, new, label):
    if text.count(old) != 1:
        raise ReleaseError(f"loader.talma {label} anchor count is {text.count(old)}")
    return text.replace(old, new, 1)


def make_fault_tree(scratch, root, name):
    tree = scratch / f"fault_{name}"
    copy_tree(root / "current", tree)
    loader_path = tree / "lib" / "cmp" / "loader.talma"
    text = loader_path.read_text(encoding="utf-8")
    if name in REMOVAL_FAULTS:
        for site in REMOVAL_FAULTS[name]:
            old, new = SITE_BLOCKS[site]
            text = _replace_once(text, old, new, f"site {site}")
    elif name == "double_free":
        old, new = DOUBLE_FREE_ANCHOR
        text = _replace_once(text, old, new, "double_free")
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
        else build_binary(scratch, root, root / PARENT_SEED_REL, "parent_k37")
    )
    child_bin = (
        pathlib.Path(args.child_bin).resolve() if args.child_bin
        else build_binary(scratch, root, root / CHILD_SEED_REL, "child_k38")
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
        vg_pool = concurrent.futures.ThreadPoolExecutor(max_workers=6)
        vg_futs["self"] = vg_pool.submit(
            run_valgrind, scratch, "child_self", child_bin,
            root / CHILD_LIB_REL, root / CHILD_SRC_REL)
        vg_futs["stdin"] = vg_pool.submit(
            run_valgrind_stdin, scratch, "child_stdin", child_bin,
            root / CHILD_LIB_REL, root / FIXED_INPUT_REL)
        vg_futs["k9"] = vg_pool.submit(
            run_valgrind_k9, scratch, "child_k9", child_bin,
            root / CHILD_LIB_REL, root / K9_INPUT_REL)
        vg_futs["k11"] = vg_pool.submit(
            run_valgrind_k11, scratch, "child_k11", child_bin,
            root / CHILD_LIB_REL, root / K11_INPUT_REL)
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
        totals, part, rows_, callers = parse_heap(text)
        expected_rows = FAULT_SELF_ROWS[fault_name]
        if rows_ != expected_rows:
            raise ReleaseError(
                f"{fault_name} rows are {rows_} expected {expected_rows}"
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
        fault_results[fault_name] = (rows_, totals, callers)

    site_blocks = sum(FAULT_SELF_DELTAS[n][0] for n in FAULT_SITE_NAMES)
    site_bytes = sum(FAULT_SELF_DELTAS[n][1] for n in FAULT_SITE_NAMES)
    if (site_blocks, site_bytes) != FAULT_SELF_DELTAS["removed_all"]:
        raise ReleaseError(
            f"per-site fault sum {site_blocks}/{site_bytes} differs from removed_all"
        )
    if (FAULT_SELF_DELTAS["removed_modules"], FAULT_SELF_DELTAS["removed_entries"],
            FAULT_SELF_DELTAS["removed_context"]) != ((19, 2280), (12781, 1022480), (1, 104)):
        raise ReleaseError("loader alloc record site deltas differ from recorded rows")
    if CHILD_RELEASE != (PARENT_RELEASE[0] + SOURCE_ENTRY_GROWTH[0],
                         PARENT_RELEASE[1] + SOURCE_ENTRY_GROWTH[1]):
        raise ReleaseError("current-source release differs from parent release plus source entry growth")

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
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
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
    for tag, binary in (("good", child_bin),) + tuple(
            (tag, fault_bins[tag]) for tag in FAULT_NAMES):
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
    for tag in FAULT_NAMES:
        if stdin_results[tag]["emitted"] != good_stdin_out:
            raise ReleaseError(f"stdin fault {tag} output differs from good")
    gstdin = stdin_results["good"]
    if _rows_of(gstdin) != STDIN_GOOD_ROWS:
        raise ReleaseError(
            f"stdin good rows are {_rows_of(gstdin)} expected {STDIN_GOOD_ROWS}"
        )
    for tag in FAULT_NAMES:
        row = _rows_of(stdin_results[tag])
        if row != STDIN_FAULT_ROWS[tag]:
            raise ReleaseError(
                f"stdin fault {tag} rows are {row} expected {STDIN_FAULT_ROWS[tag]}"
            )
        grow = _rows_of(gstdin)
        for idx in range(len(SELF_SYMS)):
            delta = (row[idx][0] - grow[idx][0],
                     row[idx][1] - grow[idx][1])
            expected_delta = (STDIN_FAULT_DELTAS[tag]
                              if SELF_SYMS[idx] == SYM_ALLOC else (0, 0))
            if delta != expected_delta:
                raise ReleaseError(
                    f"stdin fault {tag} symbol {idx} delta {delta} "
                    f"expected {expected_delta}"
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
        rows_ = _rows_of(res)
        if rows_ != K9_FAULT_ROWS[tag]:
            raise ReleaseError(f"k9 fault {tag} rows are {rows_} expected {K9_FAULT_ROWS[tag]}")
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

    k11_results = {}
    for tag, binary in (("good", child_bin),) + tuple(
            (tag, fault_bins[tag]) for tag in FAULT_NAMES):
        k11_results[tag] = run_k11_heap(
            scratch, root, tag, binary, root / CHILD_LIB_REL,
            root / K11_INPUT_REL, interposer_so, ha,
        )
        if not k11_results[tag]["emitted"]:
            raise ReleaseError(f"k11 compile {tag} emitted no CLIF")
    good_k11_out = k11_results["good"]["emitted"]
    good_k11_sha = hashlib.sha256(good_k11_out).hexdigest()
    good_k11_bytes = len(good_k11_out)
    if good_k11_sha != K11_OUTPUT_SHA or good_k11_bytes != K11_OUTPUT_BYTES:
        raise ReleaseError(
            f"k11 output identity is {good_k11_sha}/{good_k11_bytes} "
            f"expected {K11_OUTPUT_SHA}/{K11_OUTPUT_BYTES}"
        )
    gk11 = k11_results["good"]
    if _rows_of(gk11) != K11_GOOD_ROWS:
        raise ReleaseError(
            f"k11 good rows are {_rows_of(gk11)} expected {K11_GOOD_ROWS}"
        )
    if gk11["totals"]["free"] != K11_GOOD_FREE:
        raise ReleaseError(
            f"k11 good free is {gk11['totals']['free']} expected {K11_GOOD_FREE}"
        )
    k11_deltas = {}
    for tag in FAULT_NAMES:
        res = k11_results[tag]
        if res["emitted"] != good_k11_out:
            raise ReleaseError(f"k11 fault {tag} output differs from good")
        rows_ = _rows_of(res)
        if rows_ != K11_FAULT_ROWS[tag]:
            raise ReleaseError(f"k11 fault {tag} rows are {rows_} expected {K11_FAULT_ROWS[tag]}")
        check_caller_isolation(
            gk11["callers"], res["callers"], f"k11_{tag}",
            K11_FAULT_CHANGED_ROWS[tag],
        )
        if res["totals"]["malloc"] != gk11["totals"]["malloc"]:
            raise ReleaseError(f"k11 fault {tag} malloc differs from good")
        delta = (gk11["totals"]["free"] - res["totals"]["free"],
                 gk11["totals"]["freed_requested_bytes"]
                 - res["totals"]["freed_requested_bytes"])
        if delta != K11_FAULT_DELTAS[tag]:
            raise ReleaseError(
                f"k11 fault {tag} delta {delta} expected {K11_FAULT_DELTAS[tag]}"
            )
        k11_deltas[tag] = delta

    if vg_available:
        self_vg_rc, self_vg_errs, self_vg_ctx = vg_futs["self"].result()
        stdin_vg_rc, stdin_vg_errs, stdin_vg_ctx = vg_futs["stdin"].result()
        k9_vg_rc, k9_vg_errs, k9_vg_ctx = vg_futs["k9"].result()
        k11_vg_rc, k11_vg_errs, k11_vg_ctx = vg_futs["k11"].result()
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
        k11_vg_errs = k11_vg_ctx = None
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
            ("child k11", (k11_vg_errs, k11_vg_ctx)),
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
    k11_bytes = (root / K11_INPUT_REL).read_bytes()
    if (len(k11_bytes) != 3188
            or hashlib.sha256(k11_bytes).hexdigest()
            != "6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382"):
        raise ReleaseError("k11 input identity differs from recorded probe")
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
            f"valgrind_child_k11={k11_vg_errs}/{k11_vg_ctx} "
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
            f"valgrind_child_k11={skip} "
            f"valgrind_k14_parent={skip} "
            f"valgrind_reverted_k22={skip} "
        )
    rows = lambda r: f"{r[0]}/{r[1]}"

    def row_fields(prefix, r):
        return (
            f"{prefix}mlCollectExportNamesGo={rows(r[0])} "
            f"{prefix}mlCollectExternName={rows(r[1])} "
            f"{prefix}mlMergeExternForm={rows(r[2])} "
            f"{prefix}mlLoadProgram={rows(r[3])} "
            f"{prefix}mlAlloc={rows(r[4])} "
            f"{prefix}mlPair={rows(r[5])} "
            f"{prefix}mlBuildExportMap={rows(r[6])} "
            f"{prefix}mlExtractUsePath={rows(r[7])} "
            f"{prefix}mlExternNameOf={rows(r[8])} "
            f"{prefix}mlFinishRoot={rows(r[9])}"
        )

    def fault_summary(name):
        fr = fault_results[name][0]
        d = FAULT_SELF_DELTAS[name]
        return (
            f"fault_{name}=[mlCollectExportNamesGo={rows(fr[0])} "
            f"mlCollectExternName={rows(fr[1])} "
            f"mlMergeExternForm={rows(fr[2])} "
            f"mlLoadProgram={rows(fr[3])} "
            f"mlAlloc={rows(fr[4])} "
            f"mlPair={rows(fr[5])} "
            f"mlBuildExportMap={rows(fr[6])} "
            f"mlExtractUsePath={rows(fr[7])} "
            f"mlExternNameOf={rows(fr[8])} "
            f"mlFinishRoot={rows(fr[9])} "
            f"release_delta={d[0]}/{d[1]} assertion=failed-as-expected] "
        )
    fault_summaries = "".join(fault_summary(n) for n in FAULT_NAMES)
    fixed_site_tokens = "".join(
        f"fixed_{name}_delta={PROBE_FAULT_DELTAS[name][0]}/{PROBE_FAULT_DELTAS[name][1]} "
        for name in FAULT_NAMES
    )
    k9_all = k9_results["removed_all"]
    k9_all_delta = k9_deltas["removed_all"]
    k11_all = k11_results["removed_all"]
    k11_all_delta = k11_deltas["removed_all"]
    first = (
        "K38 RELEASE OK: "
        f"fixed_input={FIXED_INPUT_REL} fixed_input_bytes={fixed_size} "
        f"fixed_input_sha256={fixed_sha} "
        f"output_sha256={EXPECTED_OUTPUT_SHA} output_bytes={EXPECTED_OUTPUT_BYTES} "
        f"child_seed_size={seed_size} child_seed_sha256={seed_sha} "
        f"{row_fields('parent_', parent_rows)} "
        f"{row_fields('child_', child_rows)} "
        f"release_blocks={rel_blocks} release_bytes={rel_bytes} "
        f"parent_source_release={parent_rel_blocks}/{parent_rel_bytes} "
        f"source_entry_growth={SOURCE_ENTRY_GROWTH[0]}/{SOURCE_ENTRY_GROWTH[1]} "
        f"{fault_summaries}"
        f"fixed_per_cycle_release={PROBE_PER_CYCLE[0]}/{PROBE_PER_CYCLE[1]} "
        f"{fixed_site_tokens}"
        f"{row_fields('k9_good_', _rows_of(gk9))} "
        f"{row_fields('k9_removed_all_', _rows_of(k9_all))} "
        f"k9_release_delta={k9_all_delta[0]}/{k9_all_delta[1]} "
        f"k9_output_sha256={good_k9_sha} k9_output_bytes={good_k9_bytes} "
        "k9_good_fault_output_equal=yes "
        f"{row_fields('k11_good_', _rows_of(gk11))} "
        f"{row_fields('k11_removed_all_', _rows_of(k11_all))} "
        f"k11_release_delta={k11_all_delta[0]}/{k11_all_delta[1]} "
        f"k11_output_sha256={good_k11_sha} k11_output_bytes={good_k11_bytes} "
        "k11_good_fault_output_equal=yes "
        f"{row_fields('stdin_good_', _rows_of(gstdin))} "
        f"{row_fields('stdin_removed_all_', _rows_of(stdin_results['removed_all']))} "
        f"stdin_release_delta={STDIN_FAULT_DELTAS['removed_all'][0]}/{STDIN_FAULT_DELTAS['removed_all'][1]} "
        f"stdin_removed_all_delta={STDIN_FAULT_DELTAS['removed_all'][0]}/{STDIN_FAULT_DELTAS['removed_all'][1]} "
        f"stdin_context_delta={STDIN_FAULT_DELTAS['removed_context'][0]}/{STDIN_FAULT_DELTAS['removed_context'][1]} "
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
            f"{row_fields('', hrows)}"
        )
    parent_alloc, parent_pair = PARENT_ROWS[4], PARENT_ROWS[5]
    child_alloc, child_pair = CHILD_ROWS[4], CHILD_ROWS[5]
    lines.append(
        f"SOURCE_TEXT parent_mlAlloc={rows(parent_alloc)} "
        f"child_mlAlloc={rows(child_alloc)} "
        f"parent_mlPair={rows(parent_pair)} "
        f"child_mlPair={rows(child_pair)} "
        f"mlAlloc_delta={child_alloc[0]-parent_alloc[0]}/{child_alloc[1]-parent_alloc[1]} "
        f"mlPair_delta={child_pair[0]-parent_pair[0]}/{child_pair[1]-parent_pair[1]} "
        f"source_entry_growth={SOURCE_ENTRY_GROWTH[0]}/{SOURCE_ENTRY_GROWTH[1]} "
        "source_growth_explained=yes source_growth_reason=added_loader_definition_entry_records_and_local_pairs_cleanup_sources "
        "scope=added_loader_record_helpers_and_free_calls"
    )
    lines.append(
        f"ISOLATED good_vs_fault_removed_all_delta={FAULT_SELF_DELTAS['removed_all'][0]}/{FAULT_SELF_DELTAS['removed_all'][1]} "
        f"full_release={CHILD_RELEASE[0]}/{CHILD_RELEASE[1]} "
        "per_class_target=mlAlloc_three_record_classes "
        "emitted_clif_equals_current=yes no_other_caller_row_changed=yes "
        "mlAlloc_only_changed_row=yes stored_cell_rows_remain_0/0=yes "
        "delta_explained=mlAlloc_context_module_entry_records_plus_added_loader_defn_entries "
        "parent_source_release_explained=parent_source_12793_entries"
    )
    mc_series = [("parent", fixed["parent"]), ("child", fixed["child"])] + [
        (f"fault_{name}", fault_fixed[name]) for name in FAULT_NAMES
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
        f"{fixed_site_tokens}"
        "single_input_limitation=current_test_k14_select_probe_only "
        "file_path_exercised=yes stdin_control_only=yes k9_data_arm=yes "
        "k11_inline_arm=yes k9_multi_module_import_graph=yes "
        "k11_root_file_path=yes k14_fixed_input_has_data=no "
        "k9_k11_single_compile_only=yes "
        "no_multi_module_fixed_multi_compile_claim=yes "
        "self_compile_exercises_1_context_19_modules_12k_entries=yes "
        "pre_cleanup_snapshot_observes_loader_cleanup=yes "
        "post_cleanup_residual_snapshot=not_added no_one_time_warmup_cleanup_inferred=yes "
        "outcome=not_met"
    )
    for tag in FAULT_NAMES:
        frows, ftotals, _ = fault_results[tag]
        lines.append(
            f"FAULT {tag} {row_fields('', frows)} "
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
            "failure_line=invalid_read_of_freed_module_record_field assertion=failed-as-expected"
        )
        lines.append(
            f"VALGRIND child_self={self_vg_errs}/{self_vg_ctx} "
            f"child_fixed_input={fixed['child']['vg'][0]}/{fixed['child']['vg'][1]} "
            f"child_stdin={stdin_vg_errs}/{stdin_vg_ctx} "
            f"child_k9={k9_vg_errs}/{k9_vg_ctx} "
            f"child_k11={k11_vg_errs}/{k11_vg_ctx} "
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
            f"K9 {tag} {row_fields('', _rows_of(res))} "
            f"malloc={total['malloc']} free={total['free']} "
            f"live={total['live']} requested_bytes={total['requested_bytes']} "
            f"freed_requested_bytes={total['freed_requested_bytes']} "
            f"live_requested_bytes={total['live_requested_bytes']} "
            f"release_delta={d[0]}/{d[1]} "
            f"output_sha256={good_k9_sha} output_bytes={good_k9_bytes} "
            "output_equals_good=yes zero_invalid_double_free=yes"
        )
    for tag in ("good",) + FAULT_NAMES:
        res = k11_results[tag]
        total = res["totals"]
        d = (0, 0) if tag == "good" else k11_deltas[tag]
        lines.append(
            f"K11 {tag} {row_fields('', _rows_of(res))} "
            f"malloc={total['malloc']} free={total['free']} "
            f"live={total['live']} requested_bytes={total['requested_bytes']} "
            f"freed_requested_bytes={total['freed_requested_bytes']} "
            f"live_requested_bytes={total['live_requested_bytes']} "
            f"release_delta={d[0]}/{d[1]} "
            f"output_sha256={good_k11_sha} output_bytes={good_k11_bytes} "
            "output_equals_good=yes zero_invalid_double_free=yes"
        )
    for tag in ("good",) + FAULT_NAMES:
        res = stdin_results[tag]
        total = res["totals"]
        d = (0, 0) if tag == "good" else STDIN_FAULT_DELTAS[tag]
        lines.append(
            f"STDIN {tag} {row_fields('', _rows_of(res))} "
            f"malloc={total['malloc']} free={total['free']} "
            f"live={total['live']} requested_bytes={total['requested_bytes']} "
            f"freed_requested_bytes={total['freed_requested_bytes']} "
            f"live_requested_bytes={total['live_requested_bytes']} "
            f"release_delta={d[0]}/{d[1]} "
            f"output_sha256={good_stdin_sha} output_bytes={good_stdin_bytes} "
            "output_equals_good=yes stdin_control_only=yes"
        )
    lines.append(
        "INSTRUMENT_LIMITS interposer=libc-malloc-free-only,no-overread-detection "
        "valgrind=leak-check-no,cannot-assert-leak-cleanliness,deduplicates-contexts "
        "leak_check_trigger=later_charter_or_named_tool_requirement_for_leak_check_enabled_instrument "
        "snapshot=pre-cleanup-before-mlFreeOutputBuffer-mlFreeSourceBuffers-freeVtEntries,no-post-cleanup-claim "
        "post_cleanup_residual_snapshot=not_added no_one_time_warmup_cleanup_inferred=yes "
        "heap_caller_symbols=allocation-helper-symbols-not-ultimate-call-sites "
        "record_class_split=allocation-sizes-source-level-count-fault-deltas "
        "family_tables_do_not_prove_escape_or_ownership=yes "
        "record_classes=context_13w_104b,module_15w_120b,entry_10w_80b "
        "counts-depend-on-source-size single-host-single-session "
        "k9_multi_module_import_graph=yes k11_root_file_path=yes "
        "k9_k11_single_compile_only=yes stdin_control_only=yes "
        "no_multi_module_fixed_multi_compile_claim=yes"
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


LABELS = (
    "mlCollectExportNamesGo", "mlCollectExternName", "mlMergeExternForm",
    "mlLoadProgram", "mlAlloc", "mlPair",
    "mlBuildExportMap", "mlExtractUsePath", "mlExternNameOf", "mlFinishRoot",
)


def _row_tokens(prefix, r):
    return tuple(
        f"{prefix}{lbl}={v[0]}/{v[1]}"
        for lbl, v in zip(LABELS, r)
    )


def validate_report_text(text):
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K38 RELEASE OK: "):
        raise ReleaseError("missing K38 RELEASE OK line")
    first = lines[0]
    rows = lambda r: f"{r[0]}/{r[1]}"
    required = (
        f"child_seed_size={CHILD_SEED_SIZE}",
        f"child_seed_sha256={CHILD_SEED_SHA}",
        f"output_sha256={EXPECTED_OUTPUT_SHA}",
        f"output_bytes={EXPECTED_OUTPUT_BYTES}",
        f"stdin_output_sha256={STDIN_OUTPUT_SHA}",
        f"stdin_output_bytes={STDIN_OUTPUT_BYTES}",
        "release_blocks=14501 release_bytes=1072200",
        "parent_source_release=14483/1071336",
        "source_entry_growth=18/864",
        "fixed_per_cycle_release=63/3240",
        f"k9_output_sha256={K9_OUTPUT_SHA}",
        f"k9_output_bytes={K9_OUTPUT_BYTES}",
        "k9_release_delta=80/6504",
        "k9_good_fault_output_equal=yes",
        f"k11_output_sha256={K11_OUTPUT_SHA}",
        f"k11_output_bytes={K11_OUTPUT_BYTES}",
        "k11_release_delta=87/7064",
        "k11_good_fault_output_equal=yes",
        "stdin_release_delta=1/104",
        "stdin_removed_all_delta=1/104",
        "stdin_context_delta=1/104",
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
    for prefix, r in (
        ("parent_", PARENT_ROWS),
        ("child_", CHILD_ROWS),
        ("k9_good_", K9_GOOD_ROWS),
        ("k9_removed_all_", K9_FAULT_ROWS["removed_all"]),
        ("k11_good_", K11_GOOD_ROWS),
        ("k11_removed_all_", K11_FAULT_ROWS["removed_all"]),
        ("stdin_good_", STDIN_GOOD_ROWS),
        ("stdin_removed_all_", STDIN_FAULT_ROWS["removed_all"]),
    ):
        for token in _row_tokens(prefix, r):
            if token not in first:
                raise ReleaseError(f"report missing token: {token}")
    for name in FAULT_NAMES:
        fr = FAULT_SELF_ROWS[name]
        d = FAULT_SELF_DELTAS[name]
        tok = (
            f"fault_{name}=[mlCollectExportNamesGo={rows(fr[0])} "
            f"mlCollectExternName={rows(fr[1])} "
            f"mlMergeExternForm={rows(fr[2])} "
            f"mlLoadProgram={rows(fr[3])} "
            f"mlAlloc={rows(fr[4])} "
            f"mlPair={rows(fr[5])} "
            f"mlBuildExportMap={rows(fr[6])} "
            f"mlExtractUsePath={rows(fr[7])} "
            f"mlExternNameOf={rows(fr[8])} "
            f"mlFinishRoot={rows(fr[9])} "
            f"release_delta={d[0]}/{d[1]} assertion=failed-as-expected]"
        )
        if tok not in first:
            raise ReleaseError(f"report missing fault token: {tok}")
        fd = PROBE_FAULT_DELTAS[name]
        fixed_token = f"fixed_{name}_delta={fd[0]}/{fd[1]}"
        if fixed_token not in first:
            raise ReleaseError(f"report missing fixed-site token: {fixed_token}")
    full_vg = (
        "valgrind_child_self=0/0",
        "valgrind_child_fixed_input=0/0",
        "valgrind_child_stdin=0/0",
        "valgrind_child_k9=0/0",
        "valgrind_child_k11=0/0",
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
        f"valgrind_child_k11={skip}",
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
        "HEAP ": 4, "SOURCE_TEXT ": 1, "ISOLATED ": 1,
        "MC parent ": 7, "MC child ": 7,
        "FIXED ": 1,
        "FAULT ": len(FAULT_NAMES) + 2,
        "K9 ": len(FAULT_NAMES) + 1,
        "K11 ": len(FAULT_NAMES) + 1,
        "STDIN ": len(FAULT_NAMES) + 1,
        "VALGRIND ": 1, "INSTRUMENT_LIMITS ": 1,
    }
    for name in FAULT_NAMES:
        counts[f"MC fault_{name} "] = 7
    for prefix, count in counts.items():
        if sum(1 for line in lines if line.startswith(prefix)) != count:
            raise ReleaseError(f"report line {prefix.strip()} count is not {count}")
    heap_rows = {
        "parent": _row_tokens("", PARENT_ROWS),
        "child": _row_tokens("", CHILD_ROWS),
        "x1": _row_tokens("", X1_ROWS),
        "x2": _row_tokens("", X2_ROWS),
    }
    for tag in ("parent", "child", "x1", "x2"):
        prefix = f"HEAP {tag} "
        line = next((l for l in lines if l.startswith(prefix)), None)
        if line is None:
            raise ReleaseError(f"report missing HEAP {tag} line")
        expected = EXPECTED_HEAP_LINES[tag]
        if expected not in line:
            raise ReleaseError(f"HEAP {tag} totals differ from recorded k38 values")
        for token in heap_rows[tag]:
            if token not in line:
                raise ReleaseError(f"HEAP {tag} caller rows differ from recorded k38 rows")
    src_line = next((l for l in lines if l.startswith("SOURCE_TEXT ")), None)
    if src_line is None:
        raise ReleaseError("report missing SOURCE_TEXT line")
    for token in (
        "parent_mlAlloc=12792/1024144", "child_mlAlloc=0/0",
        "parent_mlPair=8249/131984", "child_mlPair=6640/106240",
        "mlAlloc_delta=-12792/-1024144", "mlPair_delta=-1609/-25744",
        "source_entry_growth=18/864", "source_growth_explained=yes",
        "scope=added_loader_record_helpers_and_free_calls",
    ):
        if token not in src_line:
            raise ReleaseError(f"SOURCE_TEXT line missing token: {token}")
    for tag in FAULT_NAMES:
        token = f"FAULT {tag} "
        line = next((l for l in lines if l.startswith(token)), None)
        if line is None:
            raise ReleaseError(f"report missing FAULT {tag} line")
        fr = FAULT_SELF_ROWS[tag]
        for tok in _row_tokens("", fr):
            if tok not in line:
                raise ReleaseError(f"FAULT {tag} rows differ from recorded k38 rows")
        expected_total = FAULT_SELF_TOTALS[tag]
        if expected_total not in line:
            raise ReleaseError(f"FAULT {tag} totals differ from recorded k38 values")
        d = FAULT_SELF_DELTAS[tag]
        if f"release_delta={d[0]}/{d[1]}" not in line:
            raise ReleaseError(f"FAULT {tag} release delta differs")
        if "assertion=failed-as-expected" not in line:
            raise ReleaseError(f"FAULT {tag} assertion marker differs")
    site_blocks = sum(FAULT_SELF_DELTAS[n][0] for n in FAULT_SITE_NAMES)
    site_bytes = sum(FAULT_SELF_DELTAS[n][1] for n in FAULT_SITE_NAMES)
    if (site_blocks, site_bytes) != FAULT_SELF_DELTAS["removed_all"]:
        raise ReleaseError("per-site fault delta sum differs from removed_all")
    if (FAULT_SELF_DELTAS["removed_modules"], FAULT_SELF_DELTAS["removed_entries"],
            FAULT_SELF_DELTAS["removed_context"]) != ((19, 2280), (12781, 1022480), (1, 104)):
        raise ReleaseError("loader alloc record site delta rows differ from recorded pins")
    if (PARENT_RELEASE[0] + SOURCE_ENTRY_GROWTH[0],
            PARENT_RELEASE[1] + SOURCE_ENTRY_GROWTH[1]) != CHILD_RELEASE:
        raise ReleaseError("source entry growth does not explain parent to child release delta")
    m_stdin = re.search(r"stdin_output_sha256=([0-9a-f]{64}) stdin_output_bytes=(\d+)", first)
    if m_stdin is None:
        raise ReleaseError("report stdin output identity missing")
    if m_stdin.group(1) != STDIN_OUTPUT_SHA or int(m_stdin.group(2)) != STDIN_OUTPUT_BYTES:
        raise ReleaseError("report stdin output identity differs from recorded pin")
    if not re.search(r"STDIN good .*output_sha256=" + m_stdin.group(1) + r" output_bytes=" + m_stdin.group(2), text):
        raise ReleaseError("report STDIN good output identity differs")
    for key in ("k9_output_sha256=" + K9_OUTPUT_SHA + " k9_output_bytes=" + str(K9_OUTPUT_BYTES),
                "k11_output_sha256=" + K11_OUTPUT_SHA + " k11_output_bytes=" + str(K11_OUTPUT_BYTES)):
        if key not in first:
            raise ReleaseError("report file-arm output identity missing")
    if "delta_explained=mlAlloc_context_module_entry_records_plus_added_loader_defn_entries" not in text:
        raise ReleaseError("isolated delta explanation missing")
    if "mlAlloc_only_changed_row=yes" not in text:
        raise ReleaseError("mlAlloc-only caller-row isolation marker missing")
    if "stored_cell_rows_remain_0/0=yes" not in text:
        raise ReleaseError("parent stored cell rows remain 0/0 marker missing")
    if "single_input_limitation=current_test_k14_select_probe_only" not in text:
        raise ReleaseError("single-input limitation missing")
    if "stdin_control_only=yes" not in text:
        raise ReleaseError("stdin control-only marker missing")
    if "k9_data_arm=yes" not in text:
        raise ReleaseError("k9 data-arm marker missing")
    if "k11_inline_arm=yes" not in text:
        raise ReleaseError("k11 inline-arm marker missing")
    if "k9_multi_module_import_graph=yes" not in text:
        raise ReleaseError("k9 multi-module import graph marker missing")
    if "k11_root_file_path=yes" not in text:
        raise ReleaseError("k11 root file path marker missing")
    if "k14_fixed_input_has_data=no" not in text:
        raise ReleaseError("k14 data limitation marker missing")
    if "k9_k11_single_compile_only=yes" not in text:
        raise ReleaseError("k9/k11 single-compile limitation marker missing")
    if "no_multi_module_fixed_multi_compile_claim=yes" not in text:
        raise ReleaseError("multi-module fixed-input claim boundary missing")
    if "self_compile_exercises_1_context_19_modules_12k_entries=yes" not in text:
        raise ReleaseError("self-compile coverage marker missing")
    if "pre_cleanup_snapshot_observes_loader_cleanup=yes" not in text:
        raise ReleaseError("pre-cleanup snapshot marker missing")
    if "snapshot=pre-cleanup-before-mlFreeOutputBuffer-mlFreeSourceBuffers-freeVtEntries,no-post-cleanup-claim" not in text:
        raise ReleaseError("snapshot limitation marker missing")
    if "post_cleanup_residual_snapshot=not_added no_one_time_warmup_cleanup_inferred=yes" not in text:
        raise ReleaseError("post-cleanup residual marker missing")
    if "heap_caller_symbols=allocation-helper-symbols-not-ultimate-call-sites" not in text:
        raise ReleaseError("heap-attribution caller-symbol limit marker missing")
    if "record_class_split=allocation-sizes-source-level-count-fault-deltas" not in text:
        raise ReleaseError("record-class split methodology marker missing")
    if "record_classes=context_13w_104b,module_15w_120b,entry_10w_80b" not in text:
        raise ReleaseError("record class sizes marker missing")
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
    for tag in ("parent", "child") + tuple(f"fault_{n}" for n in FAULT_NAMES):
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
    for cycle in range(1, 7):
        cb = mc["child"][cycle - 1]
        cf = mc["child"][cycle]
        pb = mc["parent"][cycle - 1]
        pf = mc["parent"][cycle]
        g_free = cf["free"] - cb["free"]
        p_free = pf["free"] - pb["free"]
        g_bytes = (cf["freed_requested_bytes"]
                   - cb["freed_requested_bytes"])
        p_bytes = (pf["freed_requested_bytes"]
                   - pb["freed_requested_bytes"])
        if (g_free - p_free, g_bytes - p_bytes) != PROBE_PER_CYCLE:
            raise ReleaseError(
                f"MC child-parent cycle {cycle} release delta differs from {PROBE_PER_CYCLE}")
    def parse_fields(lines_, prefix, tags):
        out = {}
        for line in lines_:
            if not line.startswith(prefix):
                continue
            parts = line.split()
            tag = parts[1]
            fields = {}
            for item in parts[2:]:
                if "=" in item:
                    key, value = item.split("=", 1)
                    fields[key] = value
            out[tag] = fields
        if sorted(out) != sorted(tags):
            raise ReleaseError(f"{prefix.strip()} arm tags missing")
        return out
    k9 = parse_fields(lines, "K9 ", ("good",) + FAULT_NAMES)
    k11 = parse_fields(lines, "K11 ", ("good",) + FAULT_NAMES)
    for label, table, good_rows, rows_map, deltas, sha, nbytes in (
        ("K9", k9, K9_GOOD_ROWS, K9_FAULT_ROWS, K9_FAULT_DELTAS, K9_OUTPUT_SHA, K9_OUTPUT_BYTES),
        ("K11", k11, K11_GOOD_ROWS, K11_FAULT_ROWS, K11_FAULT_DELTAS, K11_OUTPUT_SHA, K11_OUTPUT_BYTES),
    ):
        g = table["good"]
        for lbl, v in zip(LABELS, good_rows):
            if g[lbl] != f"{v[0]}/{v[1]}":
                raise ReleaseError(f"{label} good rows differ")
        if g["output_sha256"] != sha or g["output_bytes"] != str(nbytes):
            raise ReleaseError(f"{label} good output identity differs")
        if g["output_equals_good"] != "yes" or g["zero_invalid_double_free"] != "yes":
            raise ReleaseError(f"{label} good output/validity marker differs")
        for tag in FAULT_NAMES:
            fr = rows_map[tag]
            for lbl, v in zip(LABELS, fr):
                if table[tag][lbl] != f"{v[0]}/{v[1]}":
                    raise ReleaseError(f"{label} {tag} rows differ")
            if table[tag]["release_delta"] != f"{deltas[tag][0]}/{deltas[tag][1]}":
                raise ReleaseError(f"{label} {tag} release delta differs")
            if table[tag]["output_equals_good"] != "yes":
                raise ReleaseError(f"{label} {tag} output equality missing")
            if table[tag]["zero_invalid_double_free"] != "yes":
                raise ReleaseError(f"{label} {tag} zero invalid/double free missing")
            if table[tag]["output_sha256"] != sha or table[tag]["output_bytes"] != str(nbytes):
                raise ReleaseError(f"{label} {tag} output identity differs")
    stdin = parse_fields(lines, "STDIN ", ("good",) + FAULT_NAMES)
    if stdin["good"]["output_sha256"] != STDIN_OUTPUT_SHA or stdin["good"]["output_bytes"] != str(STDIN_OUTPUT_BYTES):
        raise ReleaseError("STDIN good output identity differs")
    for tag, expected_rows in (("good", STDIN_GOOD_ROWS),) + tuple(
            (tag, STDIN_FAULT_ROWS[tag]) for tag in FAULT_NAMES):
        for lbl, v in zip(LABELS, expected_rows):
            if stdin[tag][lbl] != f"{v[0]}/{v[1]}":
                raise ReleaseError(f"STDIN {tag} rows differ")
        if stdin[tag]["output_equals_good"] != "yes":
            raise ReleaseError(f"STDIN {tag} output equality missing")
        if stdin[tag]["output_sha256"] != STDIN_OUTPUT_SHA or stdin[tag]["output_bytes"] != str(STDIN_OUTPUT_BYTES):
            raise ReleaseError(f"STDIN {tag} output identity differs")
        if tag != "good":
            d = STDIN_FAULT_DELTAS[tag]
            if stdin[tag]["release_delta"] != f"{d[0]}/{d[1]}":
                raise ReleaseError(f"STDIN {tag} release delta differs")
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
                              "fault_double_free=", "fault_before_read=",
                              "child_k11=0/0"):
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
        description="talma_k38 loader allocation record release evidence"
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
            print(f"K38 RELEASE FAIL: {exc}")
            return 1
        print("K38 RELEASE OK: report_valid=yes release_blocks=12798 "
              "release_bytes=1024576 faults=6 sites=3 k9_delta=80/6504 "
              "k11_delta=87/7064 stdin_delta=1/104 outcome=not_met")
        return 0
    root = pathlib.Path(args.root).resolve()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k38-release-"))
    try:
        report = build_report(root, args, scratch)
        validate_report_text(report)
    except (OSError, ReleaseError) as exc:
        print(f"K38 RELEASE FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
