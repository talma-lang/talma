#!/usr/bin/env python3
"""Before/after release evidence for the talma_k42 loader root and include-dir pair and list release.

Measures the retained k41 parent and current k42 child self-compile heap
attribution, same-input good-versus-fault isolation on the same current source
with fault compilers (removed_pair_frees, removed_idirs_list_free,
removed_roots_list_free, removed_all, double_free, before_read), fixed-input
multi-compile parent/child/fault series, k14 fixed single-file, k9 data-bearing,
k11 inline, and stdin compile arms with interposer rows and deltas, and bounded
Valgrind --leak-check=no evidence on child self-compile, child fixed input,
child stdin, child k9 and child k11 arms, the k14 parent pin, the k22
reverted-fix pin, and the double-free and before-read faults. When valgrind is
absent those rows render as a named skip reason=valgrind_not_installed. The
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
PARENT_SEED_REL = "tiers/talma_k41/frozen.clif"
PARENT_LIB_REL = "tiers/talma_k41/lib"
PARENT_SRC_REL = "tiers/talma_k41/src/compiler.talma"
PARENT_DRIVER_REL = "tiers/talma_k41/test/multi_compile_driver.talma"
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
PARENT_SEED_SIZE = 1368403
PARENT_SEED_SHA = "db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df"
CHILD_SEED_SIZE = 1439400
CHILD_SEED_SHA = '67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35'
CHILD_SRC_SHA = "9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f"
LOADER_SHA = '711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc'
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
 'tiers/talma_k38/frozen.clif': 'dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae',
 'tiers/talma_k38/lib/cmp/loader.talma': '1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609',
 'tiers/talma_k39/frozen.clif': 'dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae',
 'tiers/talma_k39/lib/cmp/loader.talma': '1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609',
 'tiers/talma_k39/src/compiler.talma': 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c',
 'tiers/talma_k40/frozen.clif': '28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce',
 'tiers/talma_k40/lib/cmp/loader.talma': '1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609',
 'tiers/talma_k40/src/compiler.talma': '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
 'tiers/talma_k41/frozen.clif': 'db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df',
 'tiers/talma_k41/lib/cmp/loader.talma': '238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5',
 'tiers/talma_k41/src/compiler.talma': '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
 'current/frozen.clif': '67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35',
 'current/src/compiler.talma': '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
 'current/lib/cmp/loader.talma': '711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc',
 'current/test/k14_select_probe.talma': 'c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2',
 'current/test/k9_compiler_probe.talma': '175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0',
 'current/test/k11_inline_probe.talma': '6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382'}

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
SYM_LISTNEW = "D$$cmp_2fbase$$listNew"
SYM_LISTGROW = "D$$cmp_2fbase$$listGrow"
SELF_SYMS = (
    SYM_EXPORT, SYM_EXTERN, SYM_TABLE, LOADPROG_SYM, SYM_ALLOC, SYM_PAIR,
    SYM_BUILD, SYM_USE, SYM_EXT, SYM_ROOT, SYM_LISTNEW, SYM_LISTGROW,
)
PARENT_ROWS = ((0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (6634, 106144),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (195844, 5810360),
 (7356, 2043520))
CHILD_ROWS = ((0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (7109, 113744),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (205686, 6111272),
 (7750, 2073024))
FAULT_SELF_ROWS = {'removed_all': ((0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (7111, 113776),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (205690, 6111448),
                 (7750, 2073024)),
 'removed_idirs_list_free': ((0, 0),
                             (0, 0),
                             (0, 0),
                             (0, 0),
                             (0, 0),
                             (7109, 113744),
                             (0, 0),
                             (0, 0),
                             (0, 0),
                             (0, 0),
                             (205688, 6111360),
                             (7750, 2073024)),
 'removed_pair_frees': ((0, 0),
                        (0, 0),
                        (0, 0),
                        (0, 0),
                        (0, 0),
                        (7111, 113776),
                        (0, 0),
                        (0, 0),
                        (0, 0),
                        (0, 0),
                        (205686, 6111272),
                        (7750, 2073024)),
 'removed_roots_list_free': ((0, 0),
                             (0, 0),
                             (0, 0),
                             (0, 0),
                             (0, 0),
                             (7109, 113744),
                             (0, 0),
                             (0, 0),
                             (0, 0),
                             (0, 0),
                             (205688, 6111360),
                             (7750, 2073024))}
FAULT_SELF_DELTAS = {
    "removed_pair_frees": (2, 32),
    "removed_idirs_list_free": (2, 88),
    "removed_roots_list_free": (2, 88),
    "removed_all": (6, 208),
}
FAULT_CHANGED_ROWS = {
    "removed_pair_frees": {SYM_PAIR: (2, 32)},
    "removed_idirs_list_free": {SYM_LISTNEW: (2, 88)},
    "removed_roots_list_free": {SYM_LISTNEW: (2, 88)},
    "removed_all": {SYM_PAIR: (2, 32), SYM_LISTNEW: (4, 176)},
}
PROBE_PER_CYCLE = (14, 592)
PROBE_FAULT_DELTAS = {'removed_all': (6, 208)}
STDIN_GOOD_ROWS = ((0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (1993, 60736),
 (41, 17088))
STDIN_FAULT_ROWS = {'removed_all': ((0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (1995, 60792),
                 (41, 17088))}
STDIN_FAULT_DELTAS = {'removed_all': (2, 56)}
STDIN_FAULT_CHANGED_ROWS = {"removed_all": {SYM_LISTNEW: (2, 56)}}
K9_GOOD_ROWS = ((0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (125, 2000),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (5075, 148432),
 (71, 38720))
K9_FAULT_ROWS = {'removed_all': ((0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (127, 2032),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (5079, 148608),
                 (71, 38720))}
K9_FAULT_DELTAS = {'removed_all': (6, 208)}
K9_FAULT_CHANGED_ROWS = {
    "removed_all": {SYM_PAIR: (2, 32), SYM_LISTNEW: (4, 176)},
}
K11_GOOD_ROWS = ((0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (141, 2256),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (5343, 154784),
 (85, 39872))
K11_FAULT_ROWS = {'removed_all': ((0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (143, 2288),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (5347, 154960),
                 (85, 39872))}
K11_FAULT_DELTAS = {'removed_all': (6, 208)}
K11_FAULT_CHANGED_ROWS = {
    "removed_all": {SYM_PAIR: (2, 32), SYM_LISTNEW: (4, 176)},
}
K14_GOOD_ROWS = ((0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (52, 832),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (2663, 78160),
 (43, 17600))
K14_FAULT_ROWS = {'removed_all': ((0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (54, 864),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (0, 0),
                 (2667, 78336),
                 (43, 17600))}
K14_FAULT_DELTAS = {'removed_all': (6, 208)}
K14_FAULT_CHANGED_ROWS = {
    "removed_all": {SYM_PAIR: (2, 32), SYM_LISTNEW: (4, 176)},
}
EXPECTED_HEAP_LINES = {'child': 'malloc=2651623 free=34517 live=2617106 requested_bytes=95085944 freed_requested_bytes=9338624 '
          'live_requested_bytes=85747320',
 'parent': 'malloc=2521020 free=33577 live=2487443 requested_bytes=90680472 freed_requested_bytes=9043288 '
           'live_requested_bytes=81637184'}
FAULT_SELF_TOTALS = {'removed_all': 'malloc=2651623 free=34511 live=2617112',
 'removed_idirs_list_free': 'malloc=2651623 free=34515 live=2617108',
 'removed_pair_frees': 'malloc=2651623 free=34515 live=2617108',
 'removed_roots_list_free': 'malloc=2651623 free=34515 live=2617108'}
K9_GOOD_TOTALS = ('malloc=56284 free=653 live=55631 requested_bytes=2033864 freed_requested_bytes=245408 '
 'live_requested_bytes=1788456')
K9_FAULT_TOTALS = ('malloc=56284 free=647 live=55637 requested_bytes=2033864 freed_requested_bytes=245200 '
 'live_requested_bytes=1788664')
K11_GOOD_TOTALS = ('malloc=56540 free=734 live=55806 requested_bytes=2050208 freed_requested_bytes=248584 '
 'live_requested_bytes=1801624')
K11_FAULT_TOTALS = ('malloc=56540 free=728 live=55812 requested_bytes=2050208 freed_requested_bytes=248376 '
 'live_requested_bytes=1801832')
K14_GOOD_TOTALS = ('malloc=27172 free=316 live=26856 requested_bytes=987800 freed_requested_bytes=149952 '
 'live_requested_bytes=837848')
K14_FAULT_TOTALS = ('malloc=27172 free=310 live=26862 requested_bytes=987800 freed_requested_bytes=149744 '
 'live_requested_bytes=838056')
STDIN_GOOD_TOTALS = ('malloc=25914 free=122 live=25792 requested_bytes=913928 freed_requested_bytes=110960 '
 'live_requested_bytes=802968')
STDIN_FAULT_TOTALS = ('malloc=25914 free=120 live=25794 requested_bytes=913928 freed_requested_bytes=110904 '
 'live_requested_bytes=803024')
FAULT_DOUBLE_FREE_PIN = (2, 1)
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
    with open(err, "wb") as err_h:
        rc = run_capped(cmd, CAP_RUN_AS, stdout=subprocess.DEVNULL,
                        stderr=err_h, timeout=120)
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


def run_multi_compile(scratch, root, tag, seed, lib, source, driver=None):
    out = scratch / f"mc_{tag}.txt"
    err = scratch / f"mc_{tag}.err"
    cmd = [
        sys.executable, "-B", str(root / "current" / "test" / "multi_compile.py"),
        "--root", str(root), "--seed", str(seed), "--lib", str(lib),
        "--source", str(source), "--out", str(out),
    ]
    if driver is not None:
        cmd += ["--driver", str(driver)]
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


def load_heap_module(root):
    path = root / "current" / "test" / "heap_attribution.py"
    spec = importlib.util.spec_from_file_location("talma_heap_attribution_k41", path)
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
        if res["totals"]["free"] > res["totals"]["malloc"]:
            raise ReleaseError(f"{prefix} {tag} free exceeds malloc")
        return res
    finally:
        try:
            os.unlink(str(link))
        except OSError:
            pass


def copy_tree(src, dst):
    shutil.copytree(src / "src", dst / "src")
    shutil.copytree(src / "lib", dst / "lib")
    (dst / "test").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src / "test" / "multi_compile_driver.talma",
                    dst / "test" / "multi_compile_driver.talma")


PAIR_FREE_ANCHOR = (
    "(let _ (mlFreeRootPairsGo roots 0 n)\n",
    "(let _ 0\n",
)
IDIRS_LIST_FREE_ANCHOR = (
    "(let _ (mlFreeListStateAndBacking idirs)\n",
    "(let _ 0\n",
)
ROOTS_LIST_FREE_ANCHOR = (
    "(let _ (mlFreeListStateAndBacking roots)\n",
    "(let _ 0\n",
)
DOUBLE_FREE_ANCHOR = (
    """      (let e (listGet lst i)
        (let _ (free e)
          (mlFreeRootPairsGo lst (iadd i 1) n)))))""",
    """      (let e (listGet lst i)
        (let _ (free e)
          (let _ (free e)
            (mlFreeRootPairsGo lst (iadd i 1) n))))))""",
)
BEFORE_READ_ANCHOR = (
    """        (let _ (mlFreeListStateAndBacking roots)
          (let _ (mlFreeListStateAndBacking (loadI64 (iadd ctx 8)))""",
    """        (let _ (mlFreeListStateAndBacking roots)
          (let v (loadI64 roots)
            (let _ (malloc (iand v 1))
              (let _ (mlFreeListStateAndBacking (loadI64 (iadd ctx 8)))""",
)
BEFORE_READ_END_ANCHOR = (
    """                  (let _ (free ctx)
                    0))))))))))""",
    """                  (let _ (free ctx)
                    0))))))))))))""",
)


def _replace_once(text, old, new, label):
    if text.count(old) != 1:
        raise ReleaseError(f"{label} anchor count is {text.count(old)}")
    return text.replace(old, new, 1)


def make_fault_tree(scratch, root, name):
    tree = scratch / f"fault_{name}"
    copy_tree(root / "current", tree)
    anchors = {
        "removed_pair_frees": ((PAIR_FREE_ANCHOR,), "loader removed_pair_frees"),
        "removed_idirs_list_free": ((IDIRS_LIST_FREE_ANCHOR,), "loader removed_idirs_list_free"),
        "removed_roots_list_free": ((ROOTS_LIST_FREE_ANCHOR,), "loader removed_roots_list_free"),
        "removed_all": ((PAIR_FREE_ANCHOR, IDIRS_LIST_FREE_ANCHOR, ROOTS_LIST_FREE_ANCHOR),
                        "loader removed_all"),
        "double_free": ((DOUBLE_FREE_ANCHOR,), "loader double_free"),
        "before_read": ((BEFORE_READ_ANCHOR,), "loader before_read"),
    }
    if name not in anchors:
        raise ReleaseError(f"unknown fault tree {name}")
    anchor_list, label = anchors[name]
    path = tree / "lib" / "cmp" / "loader.talma"
    text = path.read_text(encoding="utf-8")
    for anchor in anchor_list:
        text = _replace_once(text, *anchor, label)
    if name == "before_read":
        text = _replace_once(text, *BEFORE_READ_END_ANCHOR, label + " end")
    path.write_text(text, encoding="utf-8")
    return tree


def build_fault_compiler(scratch, root, parent_bin, tree, name):
    clif = compile_source(scratch, root, parent_bin, tree / "lib",
                          tree / "src" / "compiler.talma", f"fault_{name}")
    binary = build_binary(scratch, root, clif, f"fault_{name}.bin")
    return clif, binary


def build_reverted_k22(scratch, root, k21_bin):
    tree = scratch / "reverted_k22"
    shutil.copytree(root / "tiers" / "talma_k22" / "src", tree / "src")
    shutil.copytree(root / "tiers" / "talma_k22" / "lib", tree / "lib")
    for rel in ("lib/cmp/borrow.talma", "lib/cmp/rc.talma", "lib/cmp/reuse.talma"):
        shutil.copyfile(root / "tiers" / "talma_k21" / rel, tree / rel)
    clif = compile_source(scratch, root, k21_bin, tree / "lib",
                          tree / "src" / "compiler.talma", "reverted_k22")
    return build_binary(scratch, root, clif, "reverted_k22.bin")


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


def build_report(root, args, scratch):
    asm = root / ASM_REL
    if not asm.is_file():
        raise ReleaseError(f"missing assembler: {asm}")
    check_immutable_pins(root)
    vg_available = shutil.which("valgrind") is not None
    parent_bin = (
        pathlib.Path(args.parent_bin).resolve() if args.parent_bin
        else build_binary(scratch, root, root / PARENT_SEED_REL, "parent_k40")
    )
    child_bin = (
        pathlib.Path(args.child_bin).resolve() if args.child_bin
        else build_binary(scratch, root, root / CHILD_SEED_REL, "child_k41")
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
                root / lib_rel, root / src_rel,
            ): tag
            for tag, seed_rel, lib_rel, src_rel in (
                ("parent", PARENT_SEED_REL, PARENT_LIB_REL, PARENT_SRC_REL),
                ("child", CHILD_SEED_REL, CHILD_LIB_REL, CHILD_SRC_REL),
            )
        }
        for fut in concurrent.futures.as_completed(futs):
            fixed[futs[fut]] = fut.result()

    heap_jobs = {
        "parent": (root / PARENT_SEED_REL, root / PARENT_LIB_REL,
                   root / PARENT_SRC_REL, root / PARENT_SEED_REL),
        "child": (root / CHILD_SEED_REL, root / CHILD_LIB_REL,
                  root / CHILD_SRC_REL, root / CHILD_SEED_REL),
    }
    heaps = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futs = {
            pool.submit(run_heap, scratch, root, tag, *vals): tag
            for tag, vals in heap_jobs.items()
        }
        for fut in concurrent.futures.as_completed(futs):
            tag = futs[fut]
            text, _rc, _err = fut.result()
            heaps[tag] = parse_heap(text)
    parent_totals, parent_part, parent_rows, _parent_callers = heaps["parent"]
    child_totals, child_part, child_rows, child_callers = heaps["child"]
    if parent_rows != PARENT_ROWS:
        raise ReleaseError(f"parent rows are {parent_rows} expected {PARENT_ROWS}")
    if child_rows != CHILD_ROWS:
        raise ReleaseError(f"child rows are {child_rows} expected {CHILD_ROWS}")
    for tag in ("parent", "child"):
        part = heaps[tag][1]
        if part["unknown_blocks"] or part["unknown_bytes"]:
            raise ReleaseError(f"{tag} unknown bucket nonzero")
    if parent_rows[5] != (6634, 106144):
        raise ReleaseError(f"parent mlPair row is {parent_rows[5]} expected (6634, 106144)")
    if child_rows[5] != (7109, 113744):
        raise ReleaseError(f"child mlPair row is {child_rows[5]} expected (7109, 113744)")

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
            run_valgrind_file, scratch, "child_k9", child_bin,
            root / CHILD_LIB_REL, root / K9_INPUT_REL, "k9")
        vg_futs["k11"] = vg_pool.submit(
            run_valgrind_file, scratch, "child_k11", child_bin,
            root / CHILD_LIB_REL, root / K11_INPUT_REL, "k11")
        vg_futs["k14"] = vg_pool.submit(
            run_valgrind, scratch, "k14_parent", k13_bin,
            root / CHILD_LIB_REL, root / FIXED_INPUT_REL)

        def _k22_reverted_vg():
            reverted = build_reverted_k22(scratch, root, k21_bin)
            return run_valgrind(
                scratch, "reverted_k22", reverted, root / K22_LIB_REL,
                root / K22_SRC_REL)
        vg_futs["rev"] = vg_pool.submit(_k22_reverted_vg)

    fault_trees = {}
    fault_clifs = {}
    fault_bins = {}
    fault_names = ("removed_pair_frees", "removed_idirs_list_free",
                   "removed_roots_list_free", "removed_all",
                   "double_free", "before_read")
    for fault_name in fault_names:
        fault_trees[fault_name] = make_fault_tree(scratch, root, fault_name)
    for fault_name in fault_names:
        clif, binary = build_fault_compiler(
            scratch, root, parent_bin, fault_trees[fault_name], fault_name)
        fault_clifs[fault_name] = clif
        fault_bins[fault_name] = binary

    release_faults = ("removed_pair_frees", "removed_idirs_list_free",
                      "removed_roots_list_free", "removed_all")
    release_results = {}
    for fault_name in release_faults:
        fault_heap_text, _fault_rc, _fault_err = run_heap(
            scratch, root, f"fault_{fault_name}",
            fault_clifs[fault_name],
            root / CHILD_LIB_REL, root / CHILD_SRC_REL, root / CHILD_SEED_REL,
        )
        fault_totals, _fault_part, fault_rows, fault_callers = parse_heap(
            fault_heap_text)
        if fault_rows != FAULT_SELF_ROWS[fault_name]:
            raise ReleaseError(
                f"{fault_name} rows are {fault_rows} "
                f"expected {FAULT_SELF_ROWS[fault_name]}"
            )
        check_caller_isolation(
            child_callers, fault_callers, fault_name,
            FAULT_CHANGED_ROWS[fault_name],
        )
        if fault_totals["malloc"] != child_totals["malloc"]:
            raise ReleaseError(f"{fault_name} malloc differs from child")
        delta = (child_totals["free"] - fault_totals["free"],
                 child_totals["freed_requested_bytes"]
                 - fault_totals["freed_requested_bytes"])
        if delta != FAULT_SELF_DELTAS[fault_name]:
            raise ReleaseError(
                f"{fault_name} good-minus-fault delta {delta} "
                f"expected {FAULT_SELF_DELTAS[fault_name]}"
            )
        got_totals = (f"malloc={fault_totals['malloc']} free={fault_totals['free']} "
                      f"live={fault_totals['live']}")
        if got_totals != FAULT_SELF_TOTALS[fault_name]:
            raise ReleaseError(
                f"{fault_name} totals {got_totals} "
                f"expected {FAULT_SELF_TOTALS[fault_name]}"
            )
        release_results[fault_name] = (fault_totals, fault_rows)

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
        double_errs = double_ctx = None
        before_rc = None
        before_errs = before_ctx = None

    fault_fixed_name = "removed_all"
    fault_fixed = {}
    fault_fixed[fault_fixed_name] = run_multi_compile(
        scratch, root, "fault_removed_all",
        root / CHILD_SEED_REL,
        fault_trees[fault_fixed_name] / "lib",
        fault_trees[fault_fixed_name] / "src" / "compiler.talma",
        fault_trees[fault_fixed_name] / "test" / "multi_compile_driver.talma",
    )
    fcyc = fault_fixed[fault_fixed_name]["cycles"]
    for cycle in range(0, 7):
        if fcyc[cycle]["malloc"] != fixed["child"]["cycles"][cycle]["malloc"]:
            raise ReleaseError(
                f"fixed fault {fault_fixed_name} cycle {cycle} malloc differs from child"
            )
        if fcyc[cycle]["out_sha256"] != EXPECTED_OUTPUT_SHA:
            raise ReleaseError(
                f"fixed fault {fault_fixed_name} cycle {cycle} output differs"
            )
        if fcyc[cycle]["invalid_free"] or fcyc[cycle]["double_free"]:
            raise ReleaseError(
                f"fixed fault {fault_fixed_name} cycle {cycle} invalid/double free"
            )
    blocks, bytes_ = per_cycle_release(fixed["child"]["cycles"], fcyc)
    expected = PROBE_FAULT_DELTAS[fault_fixed_name]
    if set(blocks) != {expected[0]} or set(bytes_) != {expected[1]}:
        raise ReleaseError(
            f"fixed fault {fault_fixed_name} per-cycle delta {blocks}/{bytes_} "
            f"differs from {expected}"
        )

    ha = load_heap_module(root)
    interposer_so = build_interposer(scratch, ha)
    stdin_results = {}
    for tag, binary in (("good", child_bin),
                        ("removed_all", fault_bins["removed_all"])):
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
    gstdin = stdin_results["good"]
    if _rows_of(gstdin) != STDIN_GOOD_ROWS:
        raise ReleaseError(
            f"stdin good rows are {_rows_of(gstdin)} expected {STDIN_GOOD_ROWS}"
        )
    fstdin = stdin_results["removed_all"]
    if fstdin["emitted"] != good_stdin_out:
        raise ReleaseError("stdin removed_all output differs from good")
    if _rows_of(fstdin) != STDIN_FAULT_ROWS["removed_all"]:
        raise ReleaseError(
            f"stdin fault rows are {_rows_of(fstdin)} "
            f"expected {STDIN_FAULT_ROWS['removed_all']}"
        )
    check_caller_isolation(
        gstdin["callers"], fstdin["callers"], "stdin_removed_all",
        STDIN_FAULT_CHANGED_ROWS["removed_all"],
    )
    if fstdin["totals"]["malloc"] != gstdin["totals"]["malloc"]:
        raise ReleaseError("stdin fault malloc differs from good")
    stdin_delta = (gstdin["totals"]["free"] - fstdin["totals"]["free"],
                   gstdin["totals"]["freed_requested_bytes"]
                   - fstdin["totals"]["freed_requested_bytes"])
    if stdin_delta != STDIN_FAULT_DELTAS["removed_all"]:
        raise ReleaseError(
            f"stdin fault delta {stdin_delta} "
            f"expected {STDIN_FAULT_DELTAS['removed_all']}"
        )

    k9_results = {}
    for tag, binary in (("good", child_bin),
                        ("removed_all", fault_bins["removed_all"])):
        k9_results[tag] = run_file_heap(
            scratch, root, tag, binary, root / CHILD_LIB_REL,
            root / K9_INPUT_REL, interposer_so, ha, "k9",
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
    fk9 = k9_results["removed_all"]
    if fk9["emitted"] != good_k9_out:
        raise ReleaseError("k9 removed_all output differs from good")
    if _rows_of(fk9) != K9_FAULT_ROWS["removed_all"]:
        raise ReleaseError(
            f"k9 fault rows are {_rows_of(fk9)} "
            f"expected {K9_FAULT_ROWS['removed_all']}"
        )
    check_caller_isolation(
        gk9["callers"], fk9["callers"], "k9_removed_all",
        K9_FAULT_CHANGED_ROWS["removed_all"],
    )
    if fk9["totals"]["malloc"] != gk9["totals"]["malloc"]:
        raise ReleaseError("k9 fault malloc differs from good")
    k9_delta = (gk9["totals"]["free"] - fk9["totals"]["free"],
                gk9["totals"]["freed_requested_bytes"]
                - fk9["totals"]["freed_requested_bytes"])
    if k9_delta != K9_FAULT_DELTAS["removed_all"]:
        raise ReleaseError(
            f"k9 fault delta {k9_delta} "
            f"expected {K9_FAULT_DELTAS['removed_all']}"
        )

    k11_results = {}
    for tag, binary in (("good", child_bin),
                        ("removed_all", fault_bins["removed_all"])):
        k11_results[tag] = run_file_heap(
            scratch, root, tag, binary, root / CHILD_LIB_REL,
            root / K11_INPUT_REL, interposer_so, ha, "k11",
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
    fk11 = k11_results["removed_all"]
    if fk11["emitted"] != good_k11_out:
        raise ReleaseError("k11 removed_all output differs from good")
    if _rows_of(fk11) != K11_FAULT_ROWS["removed_all"]:
        raise ReleaseError(
            f"k11 fault rows are {_rows_of(fk11)} "
            f"expected {K11_FAULT_ROWS['removed_all']}"
        )
    check_caller_isolation(
        gk11["callers"], fk11["callers"], "k11_removed_all",
        K11_FAULT_CHANGED_ROWS["removed_all"],
    )
    if fk11["totals"]["malloc"] != gk11["totals"]["malloc"]:
        raise ReleaseError("k11 fault malloc differs from good")
    k11_delta = (gk11["totals"]["free"] - fk11["totals"]["free"],
                 gk11["totals"]["freed_requested_bytes"]
                 - fk11["totals"]["freed_requested_bytes"])
    if k11_delta != K11_FAULT_DELTAS["removed_all"]:
        raise ReleaseError(
            f"k11 fault delta {k11_delta} "
            f"expected {K11_FAULT_DELTAS['removed_all']}"
        )

    k14_results = {}
    for tag, binary in (("good", child_bin),
                        ("removed_all", fault_bins["removed_all"])):
        k14_results[tag] = run_file_heap(
            scratch, root, tag, binary, root / CHILD_LIB_REL,
            root / FIXED_INPUT_REL, interposer_so, ha, "k14",
        )
        if not k14_results[tag]["emitted"]:
            raise ReleaseError(f"k14 compile {tag} emitted no CLIF")
    good_k14_out = k14_results["good"]["emitted"]
    good_k14_sha = hashlib.sha256(good_k14_out).hexdigest()
    good_k14_bytes = len(good_k14_out)
    if good_k14_sha != EXPECTED_OUTPUT_SHA or good_k14_bytes != EXPECTED_OUTPUT_BYTES:
        raise ReleaseError(
            f"k14 output identity is {good_k14_sha}/{good_k14_bytes} "
            f"expected {EXPECTED_OUTPUT_SHA}/{EXPECTED_OUTPUT_BYTES}"
        )
    gk14 = k14_results["good"]
    if _rows_of(gk14) != K14_GOOD_ROWS:
        raise ReleaseError(
            f"k14 good rows are {_rows_of(gk14)} expected {K14_GOOD_ROWS}"
        )
    fk14 = k14_results["removed_all"]
    if fk14["emitted"] != good_k14_out:
        raise ReleaseError("k14 removed_all output differs from good")
    if _rows_of(fk14) != K14_FAULT_ROWS["removed_all"]:
        raise ReleaseError(
            f"k14 fault rows are {_rows_of(fk14)} "
            f"expected {K14_FAULT_ROWS['removed_all']}"
        )
    check_caller_isolation(
        gk14["callers"], fk14["callers"], "k14_removed_all",
        K14_FAULT_CHANGED_ROWS["removed_all"],
    )
    if fk14["totals"]["malloc"] != gk14["totals"]["malloc"]:
        raise ReleaseError("k14 fault malloc differs from good")
    k14_delta = (gk14["totals"]["free"] - fk14["totals"]["free"],
                 gk14["totals"]["freed_requested_bytes"]
                 - fk14["totals"]["freed_requested_bytes"])
    if k14_delta != K14_FAULT_DELTAS["removed_all"]:
        raise ReleaseError(
            f"k14 fault delta {k14_delta} "
            f"expected {K14_FAULT_DELTAS['removed_all']}"
        )

    if vg_available:
        self_vg_rc, self_vg_errs, self_vg_ctx = vg_futs["self"].result()
        stdin_vg_rc, stdin_vg_errs, stdin_vg_ctx = vg_futs["stdin"].result()
        k9_vg_rc, k9_vg_errs, k9_vg_ctx = vg_futs["k9"].result()
        k11_vg_rc, k11_vg_errs, k11_vg_ctx = vg_futs["k11"].result()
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
    parent_seed_bytes = (root / PARENT_SEED_REL).read_bytes()
    if (len(parent_seed_bytes) != PARENT_SEED_SIZE
            or hashlib.sha256(parent_seed_bytes).hexdigest() != PARENT_SEED_SHA):
        raise ReleaseError("parent seed identity differs from recorded pin")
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
            f"{prefix}mlFinishRoot={rows(r[9])} "
            f"{prefix}listNew={rows(r[10])} "
            f"{prefix}listGrow={rows(r[11])}"
        )

    def fault_summary(name, r, delta):
        vals = " ".join(
            f"{lbl}={rows(v)}" for lbl, v in zip(
                ("mlCollectExportNamesGo", "mlCollectExternName",
                 "mlMergeExternForm", "mlLoadProgram", "mlAlloc", "mlPair",
                 "mlBuildExportMap", "mlExtractUsePath", "mlExternNameOf",
                 "mlFinishRoot", "listNew", "listGrow"), r)
        )
        return (
            f"fault_{name}=[{vals} "
            f"release_delta={rows(delta)} assertion=failed-as-expected] "
        )

    first = (
        "K42 RELEASE OK: "
        f"fixed_input={FIXED_INPUT_REL} fixed_input_bytes={fixed_size} "
        f"fixed_input_sha256={fixed_sha} "
        f"output_sha256={EXPECTED_OUTPUT_SHA} output_bytes={EXPECTED_OUTPUT_BYTES} "
        f"parent_seed_size={PARENT_SEED_SIZE} parent_seed_sha256={PARENT_SEED_SHA} "
        f"child_seed_size={seed_size} child_seed_sha256={seed_sha} "
        f"child_source_sha256={CHILD_SRC_SHA} loader_sha256={LOADER_SHA} "
        f"{row_fields('parent_', parent_rows)} "
        f"{row_fields('child_', child_rows)} "
        "release_blocks=6 release_bytes=208 "
        "pair_cells_released=2 pair_bytes=32 "
        "list_blocks_released=4 list_bytes=176 "
        "list_new_blocks_released=4 list_new_bytes=176 "
        "list_grow_blocks_released=0 list_grow_bytes=0 "
        + "".join(
            fault_summary(name, release_results[name][1],
                          FAULT_SELF_DELTAS[name])
            for name in release_faults
        ) +
        "fixed_per_cycle_release=14/592 fixed_removed_all_delta=6/208 "
        f"{row_fields('k9_good_', _rows_of(gk9))} "
        f"{row_fields('k9_removed_all_', _rows_of(fk9))} "
        f"k9_release_delta={k9_delta[0]}/{k9_delta[1]} "
        f"k9_output_sha256={good_k9_sha} k9_output_bytes={good_k9_bytes} "
        "k9_good_fault_output_equal=yes "
        f"{row_fields('k11_good_', _rows_of(gk11))} "
        f"{row_fields('k11_removed_all_', _rows_of(fk11))} "
        f"k11_release_delta={k11_delta[0]}/{k11_delta[1]} "
        f"k11_output_sha256={good_k11_sha} k11_output_bytes={good_k11_bytes} "
        "k11_good_fault_output_equal=yes "
        f"{row_fields('k14_good_', _rows_of(gk14))} "
        f"{row_fields('k14_removed_all_', _rows_of(fk14))} "
        f"k14_release_delta={k14_delta[0]}/{k14_delta[1]} "
        f"k14_output_sha256={good_k14_sha} k14_output_bytes={good_k14_bytes} "
        "k14_good_fault_output_equal=yes "
        f"{row_fields('stdin_good_', _rows_of(gstdin))} "
        f"{row_fields('stdin_removed_all_', _rows_of(fstdin))} "
        f"stdin_release_delta={stdin_delta[0]}/{stdin_delta[1]} "
        f"stdin_output_sha256={good_stdin_sha} stdin_output_bytes={good_stdin_bytes} "
        "stdin_good_fault_output_equal=yes "
        "fault_per_cycle_malloc_equality=yes "
        f"{vg_fields}"
        "leak_check=no leak_cleanliness=not_asserted "
        "instrument_limits=interposer-libc-malloc-free-only,valgrind-dedup-contexts "
        "root_pairs_ownership=source-level-roots-pair-and-idirs-list-state-backing-cells "
        "root_pairs_pair_fields=unowned-source-argv-slices-not-freed "
        "root_pairs_alias_free=no-pair-free-through-idirs-one-free-per-pair-through-roots "
        "root_pairs_last_read=mlRootsToDetail-mlSearchRoots-before-mlValidateRootMain "
        "root_pairs_cleanup_order=idirs-list-state-backing-freed-in-mlFinishRoot-after-mlAppendPairs,roots-pairs-list-state-backing-freed-in-mlFreeContextRecord-after-mlReleaseStoredRecords-before-context-record-free "
        "root_pairs_release_scope=root-and-idirs-pair-cells-plus-idirs-and-roots-listData-final-backing-and-state-cells "
        "OUTCOME T-C3=not met"
    )
    lines = [first]
    for tag in ("parent", "child"):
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
    parent_pair, child_pair = PARENT_ROWS[5], CHILD_ROWS[5]
    parent_ln, child_ln = PARENT_ROWS[10], CHILD_ROWS[10]
    parent_lg, child_lg = PARENT_ROWS[11], CHILD_ROWS[11]
    lines.append(
        f"SOURCE_TEXT parent_mlPair={rows(parent_pair)} "
        f"child_mlPair={rows(child_pair)} "
        f"parent_listNew={rows(parent_ln)} child_listNew={rows(child_ln)} "
        f"parent_listGrow={rows(parent_lg)} child_listGrow={rows(child_lg)} "
        f"mlPair_delta={child_pair[0]-parent_pair[0]}/{child_pair[1]-parent_pair[1]} "
        f"listNew_delta={child_ln[0]-parent_ln[0]}/{child_ln[1]-parent_ln[1]} "
        f"listGrow_delta={child_lg[0]-parent_lg[0]}/{child_lg[1]-parent_lg[1]} "
        "source_growth_explained=yes "
        "source_growth_reason=loader_root_pairs_cleanup_adds_loader_forms_and_releases_root_and_idirs_pairs_and_lists "
        "root_pairs_cleanup_isolated_by_faults=yes"
    )
    lines.append(
        "ISOLATED removed_pair_frees=2/32 removed_idirs_list_free=2/88 "
        "removed_roots_list_free=2/88 removed_all=6/208 full_release=6/208 "
        "per_class_target=mlPair_listNew_listGrow emitted_clif_equals_current=yes "
        "no_other_caller_row_changed=yes "
        "removed_pair_frees_mlPair_only_changed_row=yes "
        "removed_idirs_list_free_list_rows_only_changed=yes "
        "removed_roots_list_free_list_rows_only_changed=yes "
        "removed_all_pair_and_list_rows_only_changed=yes "
        "removed_all_equals_sum=yes "
        "mlLoadProgram_rows_remain_0/0=yes mlAlloc_rows_remain_0/0=yes "
        "stored_cell_rows_remain_0/0=yes "
        "delta_explained=root_and_idirs_pair_cells_plus_idirs_and_roots_list_state_and_final_backing"
    )
    mc_series = [("parent", fixed["parent"]), ("child", fixed["child"]),
                 ("fault_removed_all", fault_fixed["removed_all"])]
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
                f"out_sha256={r['out_sha256']} out_bytes={r['out_bytes']} "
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
        "per_cycle_release_blocks=14 per_cycle_release_bytes=592 "
        "fixed_removed_all_delta=6/208 "
        "single_input_limitation=current_test_k14_select_probe_only "
        "file_path_exercised=yes stdin_control_only=yes k9_data_arm=yes "
        "k11_inline_arm=yes k14_single_file_arm=yes "
        "k9_multi_module_import_graph=yes "
        "k11_root_file_path=yes k14_fixed_input_has_data=no "
        "k9_k11_single_compile_only=yes "
        "no_multi_module_fixed_multi_compile_claim=yes "
        "self_compile_exercises_compiler_main_and_file_branch=yes "
        "pre_cleanup_snapshot_observes_root_pairs_cleanup=yes "
        "post_cleanup_residual_snapshot=not_added no_one_time_warmup_cleanup_inferred=yes "
        "outcome=not_met"
    )
    for name in release_faults:
        ftotals, frows = release_results[name]
        lines.append(
            f"FAULT {name} {row_fields('', frows)} "
            f"malloc={ftotals['malloc']} free={ftotals['free']} "
            f"live={ftotals['live']} release_delta={rows(FAULT_SELF_DELTAS[name])} "
            "assertion=failed-as-expected"
        )
    if vg_available:
        lines.append(
            f"FAULT double_free heap_rc={double_heap_rc} heap_failed=yes "
            f"heap_message=double-free-cell-detected "
            f"valgrind_errors={double_errs} valgrind_contexts={double_ctx} "
            "assertion=failed-as-expected"
        )
        lines.append(
            f"FAULT before_read heap_rc=none valgrind_errors={before_errs} "
            f"valgrind_contexts={before_ctx} "
            "failure_line=invalid_read_of_freed_roots_list_state_cell assertion=failed-as-expected"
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
    for tag, res, totals_text in (
        ("good", gk9, K9_GOOD_TOTALS),
        ("removed_all", fk9, K9_FAULT_TOTALS),
    ):
        d = (0, 0) if tag == "good" else k9_delta
        lines.append(
            f"K9 {tag} {row_fields('', _rows_of(res))} "
            f"{totals_text} release_delta={d[0]}/{d[1]} "
            f"output_sha256={good_k9_sha} output_bytes={good_k9_bytes} "
            "output_equals_good=yes zero_invalid_double_free=yes"
        )
    for tag, res, totals_text in (
        ("good", gk11, K11_GOOD_TOTALS),
        ("removed_all", fk11, K11_FAULT_TOTALS),
    ):
        d = (0, 0) if tag == "good" else k11_delta
        lines.append(
            f"K11 {tag} {row_fields('', _rows_of(res))} "
            f"{totals_text} release_delta={d[0]}/{d[1]} "
            f"output_sha256={good_k11_sha} output_bytes={good_k11_bytes} "
            "output_equals_good=yes zero_invalid_double_free=yes"
        )
    for tag, res, totals_text in (
        ("good", gk14, K14_GOOD_TOTALS),
        ("removed_all", fk14, K14_FAULT_TOTALS),
    ):
        d = (0, 0) if tag == "good" else k14_delta
        lines.append(
            f"K14 {tag} {row_fields('', _rows_of(res))} "
            f"{totals_text} release_delta={d[0]}/{d[1]} "
            f"output_sha256={good_k14_sha} output_bytes={good_k14_bytes} "
            "output_equals_good=yes zero_invalid_double_free=yes"
        )
    for tag, res, totals_text in (
        ("good", gstdin, STDIN_GOOD_TOTALS),
        ("removed_all", fstdin, STDIN_FAULT_TOTALS),
    ):
        d = (0, 0) if tag == "good" else stdin_delta
        lines.append(
            f"STDIN {tag} {row_fields('', _rows_of(res))} "
            f"{totals_text} release_delta={d[0]}/{d[1]} "
            f"output_sha256={good_stdin_sha} output_bytes={good_stdin_bytes} "
            "output_equals_good=yes stdin_control_only=yes zero_module_cleanup=yes"
        )
    lines.append(
        "INSTRUMENT_LIMITS interposer=libc-malloc-free-only,no-overread-detection "
        "valgrind=leak-check-no,cannot-assert-leak-cleanliness,deduplicates-contexts "
        "leak_check_trigger=later_charter_or_named_tool_requirement_for_leak_check_enabled_instrument "
        "snapshot=pre-cleanup-before-mlFreeOutputBuffer-mlFreeSourceBuffers-freeVtEntries,no-post-cleanup-claim "
        "post_cleanup_residual_snapshot=not_added no_one_time_warmup_cleanup_inferred=yes "
        "heap_caller_symbols=allocation-helper-symbols-not-ultimate-call-sites "
        "family_tables_do_not_prove_escape_or_ownership=yes "
        "root_pairs_ownership=source-level-roots-pair-and-idirs-list-state-backing-cells "
        "root_pairs_pair_fields=unowned-source-argv-slices-not-freed "
        "root_pairs_alias_free=no-pair-free-through-idirs-one-free-per-pair-through-roots "
        "root_pairs_last_read=mlRootsToDetail-mlSearchRoots-before-mlValidateRootMain "
        "root_pairs_cleanup_order=idirs-list-state-backing-freed-in-mlFinishRoot-after-mlAppendPairs,roots-pairs-list-state-backing-freed-in-mlFreeContextRecord-after-mlReleaseStoredRecords-before-context-record-free "
        "root_pairs_release_scope=root-and-idirs-pair-cells-plus-idirs-and-roots-listData-final-backing-and-state-cells "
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
    "listNew", "listGrow",
)


def _row_tokens(prefix, r):
    return tuple(
        f"{prefix}{lbl}={v[0]}/{v[1]}"
        for lbl, v in zip(LABELS, r)
    )


def validate_report_text(text):
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K42 RELEASE OK: "):
        raise ReleaseError("missing K42 RELEASE OK line")
    first = lines[0]
    rows = lambda r: f"{r[0]}/{r[1]}"
    required = (
        f"parent_seed_size={PARENT_SEED_SIZE}",
        f"parent_seed_sha256={PARENT_SEED_SHA}",
        f"child_seed_size={CHILD_SEED_SIZE}",
        f"child_seed_sha256={CHILD_SEED_SHA}",
        f"child_source_sha256={CHILD_SRC_SHA}",
        f"loader_sha256={LOADER_SHA}",
        f"output_sha256={EXPECTED_OUTPUT_SHA}",
        f"output_bytes={EXPECTED_OUTPUT_BYTES}",
        f"stdin_output_sha256={STDIN_OUTPUT_SHA}",
        f"stdin_output_bytes={STDIN_OUTPUT_BYTES}",
        "release_blocks=6 release_bytes=208",
        "pair_cells_released=2 pair_bytes=32",
        "list_blocks_released=4 list_bytes=176",
        "list_new_blocks_released=4 list_new_bytes=176",
        "list_grow_blocks_released=0 list_grow_bytes=0",
        "fixed_per_cycle_release=14/592",
        "fixed_removed_all_delta=6/208",
        f"k9_output_sha256={K9_OUTPUT_SHA}",
        f"k9_output_bytes={K9_OUTPUT_BYTES}",
        "k9_release_delta=6/208",
        "k9_good_fault_output_equal=yes",
        f"k11_output_sha256={K11_OUTPUT_SHA}",
        f"k11_output_bytes={K11_OUTPUT_BYTES}",
        "k11_release_delta=6/208",
        "k11_good_fault_output_equal=yes",
        f"k14_output_sha256={EXPECTED_OUTPUT_SHA}",
        f"k14_output_bytes={EXPECTED_OUTPUT_BYTES}",
        "k14_release_delta=6/208",
        "k14_good_fault_output_equal=yes",
        "stdin_release_delta=2/56",
        "stdin_good_fault_output_equal=yes",
        "fault_per_cycle_malloc_equality=yes",
        "fault_double_free=[heap_failed=yes",
        "fault_before_read=[valgrind=",
        "leak_check=no",
        "root_pairs_ownership=source-level-roots-pair-and-idirs-list-state-backing-cells",
        "root_pairs_pair_fields=unowned-source-argv-slices-not-freed",
        "root_pairs_alias_free=no-pair-free-through-idirs-one-free-per-pair-through-roots",
        "root_pairs_last_read=mlRootsToDetail-mlSearchRoots-before-mlValidateRootMain",
        "root_pairs_cleanup_order=idirs-list-state-backing-freed-in-mlFinishRoot-after-mlAppendPairs,roots-pairs-list-state-backing-freed-in-mlFreeContextRecord-after-mlReleaseStoredRecords-before-context-record-free",
        "root_pairs_release_scope=root-and-idirs-pair-cells-plus-idirs-and-roots-listData-final-backing-and-state-cells",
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
        ("k14_good_", K14_GOOD_ROWS),
        ("k14_removed_all_", K14_FAULT_ROWS["removed_all"]),
        ("stdin_good_", STDIN_GOOD_ROWS),
        ("stdin_removed_all_", STDIN_FAULT_ROWS["removed_all"]),
    ):
        for token in _row_tokens(prefix, r):
            if token not in first:
                raise ReleaseError(f"report missing token: {token}")
    for name in ("removed_pair_frees", "removed_idirs_list_free",
                 "removed_roots_list_free", "removed_all"):
        fr = FAULT_SELF_ROWS[name]
        vals = " ".join(
            f"{lbl}={rows(v)}" for lbl, v in zip(LABELS, fr)
        )
        tok = (
            f"fault_{name}=[{vals} "
            f"release_delta={rows(FAULT_SELF_DELTAS[name])} "
            "assertion=failed-as-expected]"
        )
        if tok not in first:
            raise ReleaseError(f"report missing fault token: {tok}")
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
        "HEAP ": 2, "SOURCE_TEXT ": 1, "ISOLATED ": 1,
        "MC parent ": 7, "MC child ": 7,
        "MC fault_removed_all ": 7,
        "FIXED ": 1, "FAULT ": 6,
        "K9 ": 2, "K11 ": 2, "K14 ": 2, "STDIN ": 2,
        "VALGRIND ": 1, "INSTRUMENT_LIMITS ": 1,
    }
    for prefix, count in counts.items():
        if sum(1 for line in lines if line.startswith(prefix)) != count:
            raise ReleaseError(f"report line {prefix.strip()} count is not {count}")
    heap_rows = {
        "parent": _row_tokens("", PARENT_ROWS),
        "child": _row_tokens("", CHILD_ROWS),
    }
    for tag in ("parent", "child"):
        prefix = f"HEAP {tag} "
        line = next((l for l in lines if l.startswith(prefix)), None)
        if line is None:
            raise ReleaseError(f"report missing HEAP {tag} line")
        expected = EXPECTED_HEAP_LINES[tag]
        if expected not in line:
            raise ReleaseError(f"HEAP {tag} totals differ from recorded k42 values")
        for token in heap_rows[tag]:
            if token not in line:
                raise ReleaseError(f"HEAP {tag} caller rows differ from recorded k42 rows")
    src_line = next((l for l in lines if l.startswith("SOURCE_TEXT ")), None)
    if src_line is None:
        raise ReleaseError("report missing SOURCE_TEXT line")
    for token in (
        "parent_mlPair=6634/106144", "child_mlPair=7109/113744",
        "parent_listNew=195844/5810360", "child_listNew=205686/6111272",
        "parent_listGrow=7356/2043520", "child_listGrow=7750/2073024",
        "mlPair_delta=475/7600", "listNew_delta=9842/300912",
        "listGrow_delta=394/29504",
        "source_growth_explained=yes",
        "source_growth_reason=loader_root_pairs_cleanup_adds_loader_forms_and_releases_root_and_idirs_pairs_and_lists",
        "root_pairs_cleanup_isolated_by_faults=yes",
    ):
        if token not in src_line:
            raise ReleaseError(f"SOURCE_TEXT line missing token: {token}")
    iso_line = next((l for l in lines if l.startswith("ISOLATED ")), None)
    if iso_line is None:
        raise ReleaseError("report missing ISOLATED line")
    for token in (
        "removed_pair_frees=2/32", "removed_idirs_list_free=2/88",
        "removed_roots_list_free=2/88", "removed_all=6/208",
        "full_release=6/208",
        "per_class_target=mlPair_listNew_listGrow",
        "emitted_clif_equals_current=yes", "no_other_caller_row_changed=yes",
        "removed_pair_frees_mlPair_only_changed_row=yes",
        "removed_idirs_list_free_list_rows_only_changed=yes",
        "removed_roots_list_free_list_rows_only_changed=yes",
        "removed_all_pair_and_list_rows_only_changed=yes",
        "removed_all_equals_sum=yes",
        "mlLoadProgram_rows_remain_0/0=yes", "mlAlloc_rows_remain_0/0=yes",
        "stored_cell_rows_remain_0/0=yes",
        "delta_explained=root_and_idirs_pair_cells_plus_idirs_and_roots_list_state_and_final_backing",
    ):
        if token not in iso_line:
            raise ReleaseError(f"ISOLATED line missing token: {token}")
    for name in ("removed_pair_frees", "removed_idirs_list_free",
                 "removed_roots_list_free", "removed_all"):
        fault_line = next(
            (l for l in lines if l.startswith(f"FAULT {name} ")), None)
        if fault_line is None:
            raise ReleaseError(f"report missing FAULT {name} line")
        for token in _row_tokens("", FAULT_SELF_ROWS[name]):
            if token not in fault_line:
                raise ReleaseError(f"FAULT {name} rows differ from recorded k42 rows")
        if FAULT_SELF_TOTALS[name] not in fault_line:
            raise ReleaseError(f"FAULT {name} totals differ from recorded k42 values")
        if (f"release_delta={rows(FAULT_SELF_DELTAS[name])}" not in fault_line
                or "assertion=failed-as-expected" not in fault_line):
            raise ReleaseError(f"FAULT {name} delta or assertion marker differs")
    if "single_input_limitation=current_test_k14_select_probe_only" not in text:
        raise ReleaseError("single-input limitation missing")
    if "stdin_control_only=yes" not in text:
        raise ReleaseError("stdin control-only marker missing")
    if "k9_data_arm=yes" not in text:
        raise ReleaseError("k9 data-arm marker missing")
    if "k11_inline_arm=yes" not in text:
        raise ReleaseError("k11 inline-arm marker missing")
    if "k14_single_file_arm=yes" not in text:
        raise ReleaseError("k14 single-file-arm marker missing")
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
    if "self_compile_exercises_compiler_main_and_file_branch=yes" not in text:
        raise ReleaseError("self-compile coverage marker missing")
    if "pre_cleanup_snapshot_observes_root_pairs_cleanup=yes" not in text:
        raise ReleaseError("pre-cleanup snapshot marker missing")
    if "snapshot=pre-cleanup-before-mlFreeOutputBuffer-mlFreeSourceBuffers-freeVtEntries,no-post-cleanup-claim" not in text:
        raise ReleaseError("snapshot limitation marker missing")
    if "post_cleanup_residual_snapshot=not_added no_one_time_warmup_cleanup_inferred=yes" not in text:
        raise ReleaseError("post-cleanup residual marker missing")
    if "heap_caller_symbols=allocation-helper-symbols-not-ultimate-call-sites" not in text:
        raise ReleaseError("heap-attribution caller-symbol limit marker missing")
    if "family_tables_do_not_prove_escape_or_ownership=yes" not in text:
        raise ReleaseError("family table ownership limit marker missing")
    if "leak_cleanliness=not_asserted" not in text:
        raise ReleaseError("leak-check instrument limit missing")
    if "libc-malloc-free-only" not in text:
        raise ReleaseError("interposer instrument limit missing")
    if "leak_check_trigger=later_charter_or_named_tool_requirement_for_leak_check_enabled_instrument" not in text:
        raise ReleaseError("leak-check trigger missing")
    if "zero_module_cleanup=yes" not in text:
        raise ReleaseError("stdin zero-module cleanup marker missing")
    mc = {}
    for line in lines:
        if line.startswith("MC "):
            tag, cycle, fields = parse_mc_line(line)
            mc.setdefault(tag, {})[cycle] = fields
    for tag in ("parent", "child", "fault_removed_all"):
        if sorted(mc.get(tag, {})) != list(range(0, 7)):
            raise ReleaseError(f"MC {tag} cycles are missing")
    for cycle in range(0, 7):
        cf = mc["child"][cycle]
        ff = mc["fault_removed_all"][cycle]
        if ff["malloc"] != cf["malloc"]:
            raise ReleaseError(
                f"MC fault_removed_all cycle {cycle} malloc differs from child")
        if ff["invalid_free"] or ff["double_free"] or cf["invalid_free"] or cf["double_free"]:
            raise ReleaseError("MC cycle carries invalid or double free")
        if (ff["out_sha256"] != EXPECTED_OUTPUT_SHA
                or int(ff["out_bytes"]) != EXPECTED_OUTPUT_BYTES):
            raise ReleaseError("MC fault_removed_all output differs")
        if (cf["out_sha256"] != EXPECTED_OUTPUT_SHA
                or int(cf["out_bytes"]) != EXPECTED_OUTPUT_BYTES):
            raise ReleaseError("MC child output differs")
    for tag in ("fault_removed_all",):
        blocks, bytes_ = per_cycle_release(mc["child"], mc[tag])
        if set(blocks) != {PROBE_FAULT_DELTAS["removed_all"][0]} or set(bytes_) != {PROBE_FAULT_DELTAS["removed_all"][1]}:
            raise ReleaseError(
                f"MC {tag} per-cycle delta {blocks}/{bytes_} differs from {PROBE_FAULT_DELTAS['removed_all']}")
    blocks, bytes_ = per_cycle_release(mc["child"], mc["parent"])
    if set(blocks) != {PROBE_PER_CYCLE[0]} or set(bytes_) != {PROBE_PER_CYCLE[1]}:
        raise ReleaseError(
            f"MC child-parent per-cycle delta {blocks}/{bytes_} differs from {PROBE_PER_CYCLE}")
    fixed_line = next((l for l in lines if l.startswith("FIXED ")), None)
    if fixed_line is None:
        raise ReleaseError("report missing FIXED line")
    for token in (
        "output_equality=yes", "zero_invalid_double_free=yes",
        "positive_allocation=yes", "series_identical=yes",
        "fault_per_cycle_malloc_equality=yes",
        "per_cycle_release_blocks=14", "per_cycle_release_bytes=592",
        "fixed_removed_all_delta=6/208",
    ):
        if token not in fixed_line:
            raise ReleaseError(f"FIXED line missing token: {token}")
    for field in ("parent_control_spread_kib", "child_control_spread_kib"):
        match = re.search(rf"(?:^| ){field}=([^ ]*)(?= |$)", fixed_line)
        if match is None or re.fullmatch(r"[0-9]+", match.group(1)) is None:
            raise ReleaseError(f"FIXED line missing or non-numeric {field}")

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
    k9 = parse_fields(lines, "K9 ", ("good", "removed_all"))
    k11 = parse_fields(lines, "K11 ", ("good", "removed_all"))
    k14 = parse_fields(lines, "K14 ", ("good", "removed_all"))
    for label, table, good_rows, fault_rows, totals_good, totals_fault, sha, nbytes, delta in (
        ("K9", k9, K9_GOOD_ROWS, K9_FAULT_ROWS["removed_all"],
         K9_GOOD_TOTALS, K9_FAULT_TOTALS, K9_OUTPUT_SHA, K9_OUTPUT_BYTES, "6/208"),
        ("K11", k11, K11_GOOD_ROWS, K11_FAULT_ROWS["removed_all"],
         K11_GOOD_TOTALS, K11_FAULT_TOTALS, K11_OUTPUT_SHA, K11_OUTPUT_BYTES, "6/208"),
        ("K14", k14, K14_GOOD_ROWS, K14_FAULT_ROWS["removed_all"],
         K14_GOOD_TOTALS, K14_FAULT_TOTALS, EXPECTED_OUTPUT_SHA, EXPECTED_OUTPUT_BYTES, "6/208"),
    ):
        g = table["good"]
        f = table["removed_all"]
        for lbl, v in zip(LABELS, good_rows):
            if g[lbl] != f"{v[0]}/{v[1]}":
                raise ReleaseError(f"{label} good rows differ")
        for lbl, v in zip(LABELS, fault_rows):
            if f[lbl] != f"{v[0]}/{v[1]}":
                raise ReleaseError(f"{label} removed_all rows differ")
        if g["output_sha256"] != sha or g["output_bytes"] != str(nbytes):
            raise ReleaseError(f"{label} good output identity differs")
        if f["output_sha256"] != sha or f["output_bytes"] != str(nbytes):
            raise ReleaseError(f"{label} fault output identity differs")
        if g["output_equals_good"] != "yes" or g["zero_invalid_double_free"] != "yes":
            raise ReleaseError(f"{label} good output/validity marker differs")
        if f["output_equals_good"] != "yes" or f["zero_invalid_double_free"] != "yes":
            raise ReleaseError(f"{label} fault output/validity marker differs")
        if f["release_delta"] != delta:
            raise ReleaseError(f"{label} fault release delta differs")
    for label, table, good_totals, fault_totals in (
        ("K9", k9, K9_GOOD_TOTALS, K9_FAULT_TOTALS),
        ("K11", k11, K11_GOOD_TOTALS, K11_FAULT_TOTALS),
        ("K14", k14, K14_GOOD_TOTALS, K14_FAULT_TOTALS),
    ):
        for tag, totals_text in (("good", good_totals),
                                 ("removed_all", fault_totals)):
            for token in totals_text.split():
                if table[tag].get(token.split("=")[0]) != token.split("=", 1)[1]:
                    raise ReleaseError(f"{label} {tag} totals differ from recorded k42 values")
    stdin = parse_fields(lines, "STDIN ", ("good", "removed_all"))
    if stdin["good"]["output_sha256"] != STDIN_OUTPUT_SHA or stdin["good"]["output_bytes"] != str(STDIN_OUTPUT_BYTES):
        raise ReleaseError("STDIN good output identity differs")
    for tag, expected_rows, totals_text in (
        ("good", STDIN_GOOD_ROWS, STDIN_GOOD_TOTALS),
        ("removed_all", STDIN_FAULT_ROWS["removed_all"],
         STDIN_FAULT_TOTALS),
    ):
        for lbl, v in zip(LABELS, expected_rows):
            if stdin[tag][lbl] != f"{v[0]}/{v[1]}":
                raise ReleaseError(f"STDIN {tag} rows differ")
        if stdin[tag]["output_equals_good"] != "yes":
            raise ReleaseError(f"STDIN {tag} output equality missing")
        if stdin[tag]["output_sha256"] != STDIN_OUTPUT_SHA or stdin[tag]["output_bytes"] != str(STDIN_OUTPUT_BYTES):
            raise ReleaseError(f"STDIN {tag} output identity differs")
        for token in totals_text.split():
            if stdin[tag].get(token.split("=")[0]) != token.split("=", 1)[1]:
                raise ReleaseError(f"STDIN {tag} totals differ from recorded k42 values")
        if stdin[tag]["release_delta"] != ("0/0" if tag == "good" else "2/56"):
            raise ReleaseError(f"STDIN {tag} release delta differs")
    for line in lines:
        if line.startswith("FAULT double_free "):
            if vg_mode == "full":
                m = re.search(r"valgrind_errors=(\d+) valgrind_contexts=(\d+)", line)
                if m is None or int(m.group(1)) <= 0 or int(m.group(2)) <= 0:
                    raise ReleaseError("double-free fault lacks positive Valgrind errors")
                if (int(m.group(1)), int(m.group(2))) != FAULT_DOUBLE_FREE_PIN:
                    raise ReleaseError("double-free fault Valgrind pin differs")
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
                if (int(m.group(1)), int(m.group(2))) != FAULT_BEFORE_READ_PIN:
                    raise ReleaseError("before-read fault Valgrind pin differs")
                if "assertion=failed-as-expected" not in line:
                    raise ReleaseError("before-read fault lacks failed assertion")
            else:
                if f"valgrind=skip reason={VG_SKIP_REASON}" not in line:
                    raise ReleaseError("before-read fault skip lacks named reason")
                if "assertion=preserved-by-named-skip" not in line:
                    raise ReleaseError("before-read fault skip lacks preserved marker")
        if line.startswith("VALGRIND "):
            if vg_mode == "full":
                for token in ("0/0", "21/5", "30811/52", "2/1", "1/1",
                              "0 errors from 0 contexts",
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
        description="talma_k42 loader root and include-dir pair and list release evidence"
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
            print(f"K42 RELEASE FAIL: {exc}")
            return 1
        print("K42 RELEASE OK: report_valid=yes release_blocks=6 "
              "release_bytes=208 faults=6 fixed_delta=6/208 "
              "k9_delta=6/208 k11_delta=6/208 k14_delta=6/208 "
              "stdin_delta=2/56 outcome=not_met")
        return 0
    root = pathlib.Path(args.root).resolve()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k42-release-"))
    try:
        report = build_report(root, args, scratch)
        validate_report_text(report)
    except (OSError, ReleaseError) as exc:
        print(f"K42 RELEASE FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
