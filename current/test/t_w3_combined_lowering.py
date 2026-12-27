#!/usr/bin/env python3
"""Capability runner for the talma_k49 T-W3 combined lowering increment.

Builds the talma_k48 parent compiler from tiers/talma_k48/frozen.clif and the
talma_k49 child compiler from current/frozen.clif, compiles json_filter and
scratch probes, checks the emitted CLIF digGo 8-lane, appStr 16-lane, and
revRange 8-lane invariants, checks the k48 parent old-shape failures, runs
semantic edge-case probes for digit conversion, append copies, and byte-swap
ranges, checks json_filter output parity at 100000/400000/1600000 records,
runs a Valgrind child --leak-check=no arm, builds three scratch fault compilers
mutated from current/lib/cmp/emit.talma, and validates the stable report. Runs
under the project compile/run caps, removes its scratch directory, and prints
a deterministic report whose first line is
K49 T-W3 COMBINED-LOWERING OK:.
"""

import argparse
import hashlib
import pathlib
import re
import resource
import shutil
import signal
import struct
import subprocess
import sys
import tempfile

ASM_REL = "assembler/target/release/talma_assembler"
PARENT_SEED_REL = "tiers/talma_k48/frozen.clif"
CHILD_SEED_REL = "current/frozen.clif"
CHILD_SRC_REL = "current/src/compiler.talma"
CHILD_LIB_REL = "current/lib"
EMIT_REL = "current/lib/cmp/emit.talma"
WORKLOAD_SRC_REL = "benchmarks/workloads/json_filter/json_filter.talma"
STDLIB_REL = "stdlib/lib"
PARENT_SEED_SIZE = 1478585
PARENT_SEED_SHA = "a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46"
CHILD_SEED_SIZE = 1599409
CHILD_SEED_SHA = "8ee54a4c00caef808a3ab0c74f4e2610a63ef7fe607e3f04ea0a833da5ff7d3b"
EMIT_SHA = "367b7c89bbbfeb7fde653bdd08165995b1d3af6d7473169e3f9f4e9c3dc4ee28"
COMPILER_SRC_SHA = "9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f"
EXPECTED_PARENT_CLIF_BYTES = 33228
EXPECTED_CHILD_CLIF_BYTES = 53486
EXPECTED_PARENT_DIGGO_BYTES = 678
EXPECTED_CHILD_DIGGO_BYTES = 2571
EXPECTED_PARENT_APPSTR_BYTES = 2186
EXPECTED_CHILD_APPSTR_BYTES = 4087
EXPECTED_PARENT_REVRANGE_BYTES = 821
EXPECTED_CHILD_REVRANGE_BYTES = 2511
EXPECTED_TEXT_DELTA = 2312
PARITY_SIZES = (100000, 400000, 1600000)
EXPECTED_OUTPUTS = {
    100000: b"9100 8082\n",
    400000: b"36400 16383\n",
    1600000: b"145600 39028\n",
}
CAP_COMPILE_AS = 4_000_000_000
CAP_RUN_AS = 32_000_000_000
TIME_CAP = 60
FAULT_NAMES = ("disabled", "wrong_exit", "wrong_stride")

APPEND_LONG = "0123456789" * 10

APPEND_CASES = (
    ("empty", b"", 0),
    ("one", b"A", 0),
    ("one_at3", b"A", 3),
    ("two_at1", b"BC", 1),
    ("seven", b"1234567", 0),
    ("eight", b"12345678", 0),
    ("nine_at5", b"123456789", 5),
    ("sixteen", b"0123456789abcdef", 0),
    ("seventeen", b"0123456789abcdefg", 0),
    ("thirtytwo", b"0123456789abcdef0123456789abcdef", 0),
    ("escape", b'a\\b"c', 2),
    ("long", APPEND_LONG.encode(), 0),
    ("highbyte", b"\x80\xff\\a", 0),
)

APPEND_PROBE_DEFS = r'''(extern "malloc" ((size i64)) ptr)
(extern "free" ((p ptr)) ptr)
(extern "write" ((fd i32) (buf ptr) (n i64)) i64)
(extern "exit" ((code i32)) noreturn)

(bytes sEmpty "\0")
(bytes sOne "A\0")
(bytes sTwo "BC\0")
(bytes sSeven "1234567\0")
(bytes sEight "12345678\0")
(bytes sNine "123456789\0")
(bytes sSixteen "0123456789abcdef\0")
(bytes sSeventeen "0123456789abcdefg\0")
(bytes sThirtyTwo "0123456789abcdef0123456789abcdef\0")
(bytes sEsc "a\\b\"c\0")
(bytes sLong "0123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789\0")
(bytes retbuf "........")

(defn fillSentinel ((p ptr) (i i64)) i64
  (if (icmpGe i 200) 0
    (let _ (storeI8 170 (iadd p i))
      (fillSentinel p (iadd i 1)))))

(defn copyGo ((p ptr) (at i64) (s ptr)) i64
  (let b (loadI8 s)
    (if (icmpEq b 0) at
      (let _ (storeI8 b (iadd p at))
        (copyGo p (iadd at 1) (iadd s 1))))))

(defn runCase ((dst ptr) (src ptr) (at i64)) i64
  (let _ (fillSentinel dst 0)
    (let r (copyGo dst at src)
      (let _ (storeI64 r (addrOf retbuf))
        (let _ (write 1 (addrOf retbuf) 8)
          (write 1 dst 200))))))

(defn fillAliasSrc ((p ptr) (i i64)) i64
  (if (icmpGe i 100) 0
    (let _ (storeI8 (iadd 1 (irem i 250)) (iadd p (iadd 16 i)))
      (fillAliasSrc p (iadd i 1)))))

(defn aliasCase ((buf ptr)) i64
  (let _ (fillSentinel buf 0)
    (let _ (fillAliasSrc buf 0)
      (let _ (storeI8 0 (iadd buf 116))
        (let r (copyGo buf 0 (iadd buf 16))
          (let _ (storeI64 r (addrOf retbuf))
            (let _ (write 1 (addrOf retbuf) 8)
              (write 1 buf 200))))))))
'''

APPEND_SYMBOLS = {
    "empty": "sEmpty", "one": "sOne", "one_at3": "sOne", "two_at1": "sTwo",
    "seven": "sSeven", "eight": "sEight", "nine_at5": "sNine",
    "sixteen": "sSixteen", "seventeen": "sSeventeen",
    "thirtytwo": "sThirtyTwo", "escape": "sEsc", "long": "sLong",
}


def append_probe_source():
    parts = [APPEND_PROBE_DEFS, "", '(defn main ((argc i32) (argv ptr)) i32',
             '  (let dst (malloc 200)', '    (let hi (malloc 16)',
             '      (let _ (storeI8 128 hi)',
             '        (let _ (storeI8 255 (iadd hi 1))',
             '          (let _ (storeI8 92 (iadd hi 2))',
             '            (let _ (storeI8 97 (iadd hi 3))',
             '              (let _ (storeI8 0 (iadd hi 4))',
             '                (let alias (malloc 200)']
    indent = "                  "
    for name, _src, at in APPEND_CASES:
        if name == "highbyte":
            continue
        sym = APPEND_SYMBOLS[name]
        parts.append(f"{indent}(let _ (runCase dst (addrOf {sym}) {at})")
        indent += "  "
    parts.append(f"{indent}(let _ (runCase dst hi 0)")
    indent += "  "
    parts.append(f"{indent}(let _ (aliasCase alias)")
    indent += "  "
    parts.append(indent + "(let _ (free alias)")
    indent += "  "
    parts.append(indent + "(let _ (free hi)")
    indent += "  "
    parts.append(indent + "(let _ (free dst)")
    indent += "  "
    # open lets: dst, hi, 5 hi-byte stores, alias, (len-1) runCase, hi
    # runCase, aliasCase, free alias, free hi, free dst = 12 + len(cases)
    parts.append(indent + "(exit 0)" + ")" * (12 + len(APPEND_CASES) + 1))
    parts.append('')
    parts.append('(bytes copyFallbackSink "x\0")')
    parts.append('')
    parts.append('(defn copyFallback ((p ptr) (at i64) (s ptr)) i64')
    parts.append('  (let b (loadI8 s)')
    parts.append('    (if (icmpEq b 0) at')
    parts.append('      (let _ (storeI8 b (iadd p at))')
    parts.append('        (copyFallback p (iadd at 2) (iadd s 1))))))')
    parts.append('')
    parts.append('(defn fallbackMain ((argc i32) (argv ptr)) i32')
    parts.append('  (let _ (copyFallback (addrOf copyFallbackSink) 0 (addrOf copyFallbackSink))')
    parts.append('    0))')
    return "\n".join(parts) + "\n"


DIGIT_RAW_CASES = (
    (0, 0), (0, 3), (1, 0), (9, 0), (10, 0), (99, 0), (100, 0),
    (12345, 2), (99999, 0), (-1, 0), (-9, 3), (-10, 0), (-12345, 0),
    (-9223372036854775808, 0), (9223372036854775807, 0),
)
DIGIT_NUM_CASES = (
    (0, 0), (1, 0), (9, 0), (10, 0), (99, 0), (100, 0), (12345, 2),
    (99999, 0), (-1, 0), (-9, 3), (-10, 0), (-12345, 0),
    (-9223372036854775808, 0), (9223372036854775807, 0),
)


def digit_probe_source():
    parts = [
        '(extern "malloc" ((size i64)) ptr)',
        '(extern "free" ((p ptr)) ptr)',
        '(extern "write" ((fd i32) (buf ptr) (n i64)) i64)',
        '(extern "exit" ((code i32)) noreturn)',
        '(bytes retbuf "........")',
        '',
        '(defn digGo ((n i64) (p ptr) (i i64)) i64',
        '  (if (icmpEq n 0) i',
        '    (let _ (storeI8 (iadd 48 (irem n 10)) (iadd p i))',
        '      (digGo (idiv n 10) p (iadd i 1)))))',
        '',
        '(defn revRange ((p ptr) (i i64) (j i64)) i64',
        '  (if (icmpGe i j) 0',
        '    (let a (loadI8 (iadd p i))',
        '      (let b (loadI8 (iadd p j))',
        '        (let _ (storeI8 b (iadd p i))',
        '          (let _ (storeI8 a (iadd p j))',
        '            (revRange p (iadd i 1) (isub j 1))))))))',
        '',
        '(defn appNum ((p ptr) (at i64) (n i64)) i64',
        '  (if (icmpEq n 0)',
        '      (let _ (storeI8 48 (iadd p at)) (iadd at 1))',
        '      (let e (digGo n p at)',
        '        (let _ (revRange p at (isub e 1))',
        '          e))))',
        '',
        '(defn fillSentinel ((p ptr) (i i64)) i64',
        '  (if (icmpGe i 64) 0',
        '    (let _ (storeI8 170 (iadd p i))',
        '      (fillSentinel p (iadd i 1)))))',
        '',
        '(defn runRaw ((p ptr) (n i64) (off i64)) i64',
        '  (let _ (fillSentinel p 0)',
        '    (let k (digGo n p off)',
        '      (let _ (storeI64 k (addrOf retbuf))',
        '        (let _ (write 1 (addrOf retbuf) 8)',
        '          (write 1 p 64))))))',
        '',
        '(defn runNum ((p ptr) (n i64) (off i64)) i64',
        '  (let _ (fillSentinel p 0)',
        '    (let k (appNum p off n)',
        '      (let _ (storeI64 k (addrOf retbuf))',
        '        (let _ (write 1 (addrOf retbuf) 8)',
        '          (write 1 p 64))))))',
        '',
        '(defn digFallback ((n i64) (p ptr) (i i64)) i64',
        '  (if (icmpEq n 0) i',
        '    (let _ (storeI8 (iadd 49 (irem n 10)) (iadd p i))',
        '      (digFallback (idiv n 10) p (iadd i 1)))))',
        '',
        '(defn fallbackMain ((argc i32) (argv ptr)) i32',
        '  (let p (malloc 64)',
        '    (let _ (digFallback 0 (addrOf retbuf) 0)',
        '      (let _ (free p) 0))))',
        '',
        '(defn main ((argc i32) (argv ptr)) i32',
        '  (let p (malloc 64)',
    ]
    indent = "    "
    for n, off in DIGIT_RAW_CASES:
        parts.append(f"{indent}(let _ (runRaw p {n} {off})")
        indent += "  "
    for n, off in DIGIT_NUM_CASES:
        parts.append(f"{indent}(let _ (runNum p {n} {off})")
        indent += "  "
    parts.append(indent + f"(let _ (free p) (exit 0))")
    parts.append(")" * (len(DIGIT_RAW_CASES) + len(DIGIT_NUM_CASES) + 2))
    return "\n".join(parts) + "\n"


REVRANGE_CASES = (
    (5, 3), (4, 4), (0, 0), (0, 1), (0, 2), (0, 7), (0, 8), (0, 9),
    (0, 15), (0, 16), (0, 17), (2, 5), (3, 20), (10, 11), (0, 31), (0, 63),
)


def revrange_probe_source():
    parts = [
        '(extern "malloc" ((size i64)) ptr)',
        '(extern "free" ((p ptr)) ptr)',
        '(extern "write" ((fd i32) (buf ptr) (n i64)) i64)',
        '(extern "exit" ((code i32)) noreturn)',
        '(bytes retbuf "........")',
        '',
        '(defn revRange ((p ptr) (i i64) (j i64)) i64',
        '  (if (icmpGe i j) 0',
        '    (let a (loadI8 (iadd p i))',
        '      (let b (loadI8 (iadd p j))',
        '        (let _ (storeI8 b (iadd p i))',
        '          (let _ (storeI8 a (iadd p j))',
        '            (revRange p (iadd i 1) (isub j 1))))))))',
        '',
        '(defn fillSentinel ((p ptr) (i i64)) i64',
        '  (if (icmpGe i 96) 0',
        '    (let _ (storeI8 170 (iadd p i))',
        '      (fillSentinel p (iadd i 1)))))',
        '',
        '(defn fillPattern ((p ptr) (i i64)) i64',
        '  (if (icmpGe i 64) 0',
        '    (let v (iand (iadd (imul i 37) 11) 255)',
        '      (let _ (storeI8 v (iadd p i))',
        '        (fillPattern p (iadd i 1))))))',
        '',
        '(defn runCase ((buf ptr) (i i64) (j i64)) i64',
        '  (let _ (fillSentinel buf 0)',
        '    (let _ (fillPattern (iadd buf 16) 0)',
        '      (let r (revRange (iadd buf 16) i j)',
        '        (let _ (storeI64 r (addrOf retbuf))',
        '          (let _ (write 1 (addrOf retbuf) 8)',
        '            (write 1 buf 96)))))))',
        '',
        '(defn revFallback ((p ptr) (i i64) (j i64)) i64',
        '  (if (icmpGe i j) 0',
        '    (let a (loadI8 (iadd p i))',
        '      (let b (loadI8 (iadd p j))',
        '        (let _ (storeI8 b (iadd p i))',
        '          (let _ (storeI8 a (iadd p j))',
        '            (revFallback p (iadd i 1) (isub j 2))))))))',
        '',
        '(defn fallbackMain ((argc i32) (argv ptr)) i32',
        '  (let b (malloc 96)',
        '    (let _ (revFallback b 0 0)',
        '      (let _ (free b) 0))))',
        '',
        '(defn main ((argc i32) (argv ptr)) i32',
        '  (let buf (malloc 96)',
    ]
    indent = "    "
    for i, j in REVRANGE_CASES:
        parts.append(f"{indent}(let _ (runCase buf {i} {j})")
        indent += "  "
    parts.append(indent + "(let _ (free buf) (exit 0))")
    parts.append(")" * (len(REVRANGE_CASES) + 2))
    return "\n".join(parts) + "\n"


class CombinedError(Exception):
    pass


_active_proc = None
_timeout_hit = False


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


import os
signal.signal(signal.SIGALRM, _alarm_handler)


def preexec_caps(as_cap):
    def _apply():
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_AS, (as_cap, as_cap))
        resource.setrlimit(resource.RLIMIT_CPU, (TIME_CAP, TIME_CAP))
    return _apply


def run_capped(cmd, as_cap, stdout=None, stderr=None, timeout=TIME_CAP):
    global _active_proc, _timeout_hit
    argv = [str(part) for part in cmd]
    _timeout_hit = False
    try:
        proc = subprocess.Popen(
            argv, stdout=stdout, stderr=stderr,
            preexec_fn=preexec_caps(as_cap), close_fds=True,
            start_new_session=True,
        )
    except OSError as exc:
        raise CombinedError(f"cannot run {cmd[0]}: {exc}") from exc
    _active_proc = proc
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        proc.wait()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        _active_proc = None
    if _timeout_hit:
        raise CombinedError(f"timeout after {timeout}s: {cmd[0]}")
    return proc.returncode


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def build_binary(scratch, root, seed, name):
    asm = root / ASM_REL
    obj = scratch / f"{name}.o"
    binary = scratch / name
    rc = run_capped([asm, seed, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise CombinedError(f"assembler on {seed.name} failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise CombinedError(f"link {name} failed rc={rc}")
    return binary


def compile_clif(scratch, compiler_bin, lib, source, name):
    clif = scratch / f"{name}.clif"
    err = scratch / f"{name}.err"
    with open(clif, "wb") as out_h, open(err, "wb") as err_h:
        rc = run_capped(
            [compiler_bin, "-I", lib, source],
            CAP_COMPILE_AS, stdout=out_h, stderr=err_h,
        )
    if rc != 0 or not clif.stat().st_size:
        raise CombinedError(
            f"{name} compile failed rc={rc}: "
            f"{err.read_text(errors='replace')[:200]}"
        )
    return clif


def run_process_output(scratch, binary, args, name):
    out = scratch / f"{name}.out"
    err = scratch / f"{name}.err"
    with open(out, "wb") as out_h, open(err, "wb") as err_h:
        rc = run_capped([binary] + [str(a) for a in args],
                        CAP_RUN_AS, stdout=out_h, stderr=err_h)
    if rc != 0:
        raise CombinedError(
            f"{name} run failed rc={rc}: "
            f"{err.read_text(errors='replace')[:200]}"
        )
    return out.read_bytes()


def extract_function(clif_text, func_name):
    lines = clif_text.splitlines()
    pattern = re.compile(r"^function %.*(?:[%$])" + re.escape(func_name) + r"\(")
    start = None
    for idx, line in enumerate(lines):
        if pattern.match(line):
            start = idx
            break
    if start is None:
        raise CombinedError(f"missing CLIF function {func_name}")
    end = None
    for idx in range(start + 1, len(lines)):
        if lines[idx] == "}":
            end = idx
            break
    if end is None:
        raise CombinedError(f"unterminated CLIF function {func_name}")
    return "\n".join(lines[start:end + 1]) + "\n"


def check_unrolled_append(clif_text, func_name="appStr", lanes=16):
    diags = []
    try:
        func = extract_function(clif_text, func_name)
    except CombinedError as exc:
        return [str(exc)]
    loads = re.findall(r"load\.i8 v\d+(\+\d+)?", func)
    offsets = sorted({int(m) if m else 0 for m in loads})
    if len(loads) != lanes:
        diags.append(
            f"{func_name} unroll lane loads={len(loads)} expected {lanes}"
        )
    if offsets != list(range(lanes)):
        diags.append(
            f"{func_name} load offsets={offsets} expected 0..{lanes - 1}"
        )
    if re.search(r"\b(?:load\.i16|load\.i32|load\.i64|uload\d+\.i\d+)\b", func):
        diags.append(f"{func_name} contains word-size load")
    stores = re.findall(r"store\.i8 v\d+, v\d+(\+\d+)?", func)
    store_offsets = sorted({int(m) if m else 0 for m in stores})
    if len(stores) != lanes or store_offsets != list(range(lanes)):
        diags.append(
            f"{func_name} store lanes={len(stores)} offsets={store_offsets} "
            f"expected {lanes} at 0..{lanes - 1}"
        )
    returns = re.findall(r"\breturn v\d+\b", func)
    if len(returns) != lanes:
        diags.append(f"{func_name} exit returns={len(returns)} expected {lanes}")
    blocks = len(re.findall(r"^block\d+", func, re.M))
    if blocks != 2 * lanes + 2:
        diags.append(
            f"{func_name} block count={blocks} expected {2 * lanes + 2}"
        )
    if f"iconst.i64 {lanes}" not in func:
        diags.append(f"{func_name} missing stride constant {lanes}")
    if not re.search(r"jump block1\(v\d+, v\d+, v\d+\)", func):
        diags.append(f"{func_name} missing three-argument loop back edge")
    return diags


def check_diggo(clif_text, func_name="digGo"):
    diags = []
    try:
        func = extract_function(clif_text, func_name)
    except CombinedError as exc:
        return [str(exc)]
    srem = len(re.findall(r"\bsrem\b", func))
    if srem != 8:
        diags.append(f"{func_name} unroll srem={srem} expected 8")
    sdiv = len(re.findall(r"\bsdiv\b", func))
    if sdiv != 8:
        diags.append(f"{func_name} unroll sdiv={sdiv} expected 8")
    stores = re.findall(r"store\.i8 v\d+, (v\d+)(?:\+(\d+))?", func)
    store_offsets = sorted({int(m[1]) if m[1] else 0 for m in stores})
    bases = {m[0] for m in stores}
    if len(stores) != 8 or store_offsets != list(range(8)) or len(bases) != 1:
        diags.append(
            f"{func_name} store lanes={len(stores)} offsets={store_offsets} "
            f"bases={len(bases)} expected 8 at 0..7 on one carried base"
        )
    if len(re.findall(r"\bireduce\.i8\b", func)) != 8:
        diags.append(f"{func_name} ireduce.i8 count differs from 8")
    returns = re.findall(r"\breturn v\d+\b", func)
    if len(returns) != 8:
        diags.append(f"{func_name} exit returns={len(returns)} expected 8")
    blocks = len(re.findall(r"^block\d+", func, re.M))
    if blocks != 18:
        diags.append(f"{func_name} block count={blocks} expected 18")
    if "iconst.i64 48" not in func or "iconst.i64 10" not in func:
        diags.append(f"{func_name} missing digit constants")
    if not re.search(r"jump block1\(v\d+, v\d+, v\d+\)", func):
        diags.append(f"{func_name} missing three-argument loop back edge")
    return diags


def check_rev_range(clif_text, func_name="revRange"):
    diags = []
    try:
        func = extract_function(clif_text, func_name)
    except CombinedError as exc:
        return [str(exc)]
    loads = re.findall(r"load\.i8 v\d+(\+\d+)?", func)
    if len(loads) != 16:
        diags.append(f"{func_name} unroll lane loads={len(loads)} expected 16")
    stores = re.findall(r"store\.i8 v\d+, v\d+(\+\d+)?", func)
    if len(stores) != 16:
        diags.append(f"{func_name} unroll stores={len(stores)} expected 16")
    if re.search(r"\b(?:load\.i16|load\.i32|load\.i64|uload\d+\.i\d+)\b", func):
        diags.append(f"{func_name} contains word-size load")
    tests = len(re.findall(r"icmp sge ", func))
    if tests != 8:
        diags.append(f"{func_name} lane tests={tests} expected 8")
    returns = re.findall(r"\breturn v\d+\b", func)
    if len(returns) != 1:
        diags.append(f"{func_name} exit returns={len(returns)} expected 1")
    blocks = len(re.findall(r"^block\d+", func, re.M))
    if blocks != 11:
        diags.append(f"{func_name} block count={blocks} expected 11")
    if "iconst.i64 1" not in func:
        diags.append(f"{func_name} missing unit step constant 1")
    if not re.search(r"jump block1\(v\d+, v\d+, v\d+\)", func):
        diags.append(f"{func_name} missing three-argument loop back edge")
    return diags


def sdiv_trunc(a, b):
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def srem_trunc(a, b):
    return a - sdiv_trunc(a, b) * b


def append_one(buf, at, src):
    k = 0
    while k < len(src):
        buf[at + k] = src[k]
        k += 1
    return at + k


def expected_append_output():
    out = bytearray()
    for name, src, at in APPEND_CASES:
        dst = bytearray([0xAA] * 200)
        ret = append_one(dst, at, src)
        out.extend(struct.pack("<q", ret))
        out.extend(dst)
    buf = bytearray([0xAA] * 200)
    for j in range(100):
        buf[16 + j] = 1 + (j % 250)
    buf[116] = 0
    k = 0
    while buf[16 + k] != 0:
        buf[k] = buf[16 + k]
        k += 1
    out.extend(struct.pack("<q", k))
    out.extend(buf)
    return bytes(out)


def expected_digit_output():
    out = bytearray()

    def raw_digits(p, n, off):
        if n == 0:
            return off
        i = off
        while n != 0:
            d = 48 + srem_trunc(n, 10)
            p[i] = d & 0xFF
            n = sdiv_trunc(n, 10)
            i += 1
        return i

    for n, off in DIGIT_RAW_CASES:
        buf = bytearray([0xAA] * 64)
        k = raw_digits(buf, n, off)
        out.extend(struct.pack("<q", k))
        out.extend(buf)
    for n, off in DIGIT_NUM_CASES:
        buf = bytearray([0xAA] * 64)
        if n == 0:
            buf[off] = 48
            k = off + 1
        else:
            e = raw_digits(buf, n, off)
            i = off
            j = e - 1
            while i < j:
                buf[i], buf[j] = buf[j], buf[i]
                i += 1
                j -= 1
            k = e
        out.extend(struct.pack("<q", k))
        out.extend(buf)
    return bytes(out)


def expected_revrange_output():
    out = bytearray()
    for i, j in REVRANGE_CASES:
        buf = bytearray([0xAA] * 96)
        for k in range(64):
            buf[16 + k] = (k * 37 + 11) & 0xFF
        a = i
        b = j
        while a < b:
            buf[16 + a], buf[16 + b] = buf[16 + b], buf[16 + a]
            a += 1
            b -= 1
        out.extend(struct.pack("<q", 0))
        out.extend(buf)
    return bytes(out)


def replace_once(text, old, new, label):
    if text.count(old) != 1:
        raise CombinedError(f"{label} mutation anchor count is {text.count(old)}")
    return text.replace(old, new, 1)


def mutate_emit_text(text, name):
    if name == "disabled":
        return replace_once(
            text,
            "                       (k49dDigitLoopInfo body emitParams m np nl)\n",
            "                       0\n",
            "disabled",
        )
    if name == "wrong_exit":
        return replace_once(
            text,
            "            (let (cw2 kc) (cwiIconst cw1 i)\n"
            "              (let (cw3 rv) (cwiBinop cw2 (addrOf clIaddSp) iV kc)",
            "            (let (cw2 kc) (cwiIconst cw1 (isub i 1))\n"
            "              (let (cw3 rv) (cwiBinop cw2 (addrOf clIaddSp) iV kc)",
            "wrong_exit",
        )
    if name == "wrong_stride":
        return replace_once(
            text,
            "                  (let (cw7 c8) (cwiIconst cw6 K)",
            "                  (let (cw7 c8) (cwiIconst cw6 (isub K 1))",
            "wrong_stride",
        )
    raise CombinedError(f"unknown fault mutation {name}")


def build_fault_compiler(scratch, root, parent_bin, name):
    tree = scratch / f"fault_{name}"
    shutil.copytree(root / "current" / "src", tree / "src")
    shutil.copytree(root / "current" / "lib", tree / "lib")
    emit_path = tree / "lib" / "cmp" / "emit.talma"
    original = emit_path.read_text(encoding="utf-8")
    emit_path.write_text(mutate_emit_text(original, name), encoding="utf-8")
    clif = compile_clif(
        scratch, parent_bin, tree / "lib", tree / "src" / "compiler.talma",
        f"fault_{name}",
    )
    return build_binary(scratch, root, clif, f"fault_{name}_bin")


def text_size(scratch, binary, name):
    out = scratch / f"{name}.size"
    err = scratch / f"{name}.size.err"
    with open(out, "wb") as out_h, open(err, "wb") as err_h:
        rc = run_capped(["size", binary], CAP_COMPILE_AS,
                        stdout=out_h, stderr=err_h)
    if rc != 0:
        raise CombinedError(f"size {binary.name} failed rc={rc}")
    lines = out.read_text(encoding="utf-8").splitlines()
    if len(lines) < 2:
        raise CombinedError(f"size output for {binary.name} malformed")
    return int(lines[1].split()[0])


def valgrind_arm(scratch, root, child_bin, probe_path):
    if shutil.which("valgrind") is None:
        return (
            "VALGRIND status=skip reason=valgrind_not_installed "
            "leak_check=no leak_cleanliness=not_asserted"
        )
    out = scratch / "vg_child.out"
    err = scratch / "vg_child.err"
    with open(out, "wb") as out_h, open(err, "wb") as err_h:
        rc = run_capped(
            [
                "valgrind", "--leak-check=no", child_bin,
                "-I", root / STDLIB_REL, probe_path,
            ],
            CAP_COMPILE_AS, stdout=out_h, stderr=err_h, timeout=120,
        )
    text = err.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"ERROR SUMMARY: (\d+) errors from (\d+) contexts", text)
    if rc != 0 or m is None:
        raise CombinedError(f"valgrind child compile failed rc={rc}")
    if m.group(1) != "0" or m.group(2) != "0":
        raise CombinedError(
            f"valgrind child errors={m.group(1)} contexts={m.group(2)} expected 0/0"
        )
    return (
        f"VALGRIND child_compiler status=ok errors={m.group(1)} "
        f"contexts={m.group(2)} leak_check=no leak_cleanliness=not_asserted"
    )


def build_report(root, scratch):
    parent_seed = root / PARENT_SEED_REL
    child_seed = root / CHILD_SEED_REL
    emit_path = root / EMIT_REL
    src_path = root / CHILD_SRC_REL
    parent_seed_data = parent_seed.read_bytes()
    child_seed_data = child_seed.read_bytes()
    if len(parent_seed_data) != PARENT_SEED_SIZE or sha256_bytes(parent_seed_data) != PARENT_SEED_SHA:
        raise CombinedError("parent seed pin differs")
    if len(child_seed_data) != CHILD_SEED_SIZE or sha256_bytes(child_seed_data) != CHILD_SEED_SHA:
        raise CombinedError("child seed pin differs")
    emit_sha = sha256_bytes(emit_path.read_bytes())
    if emit_sha != EMIT_SHA:
        raise CombinedError(f"emit source pin differs: {emit_sha}")
    src_sha = sha256_bytes(src_path.read_bytes())
    if src_sha != COMPILER_SRC_SHA:
        raise CombinedError(f"compiler source pin differs: {src_sha}")

    parent_bin = build_binary(scratch, root, parent_seed, "parent_compiler")
    child_bin = build_binary(scratch, root, child_seed, "child_compiler")

    workload = root / WORKLOAD_SRC_REL
    parent_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, workload, "parent_json")
    child_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, workload, "child_json")
    parent_text = parent_clif.read_text(encoding="utf-8")
    child_text = child_clif.read_text(encoding="utf-8")
    if len(parent_text.encode("utf-8")) != EXPECTED_PARENT_CLIF_BYTES:
        raise CombinedError(
            f"parent json_filter CLIF bytes {len(parent_text.encode('utf-8'))} "
            f"expected {EXPECTED_PARENT_CLIF_BYTES}"
        )
    if len(child_text.encode("utf-8")) != EXPECTED_CHILD_CLIF_BYTES:
        raise CombinedError(
            f"child json_filter CLIF bytes {len(child_text.encode('utf-8'))} "
            f"expected {EXPECTED_CHILD_CLIF_BYTES}"
        )

    def func_sizes(text):
        return {
            "digGo": len(extract_function(text, "digGo").encode("utf-8")),
            "appStr": len(extract_function(text, "appStr").encode("utf-8")),
            "revRange": len(extract_function(text, "revRange").encode("utf-8")),
        }

    p_sizes = func_sizes(parent_text)
    c_sizes = func_sizes(child_text)
    if p_sizes["digGo"] != EXPECTED_PARENT_DIGGO_BYTES or c_sizes["digGo"] != EXPECTED_CHILD_DIGGO_BYTES:
        raise CombinedError("digGo CLIF bytes pin differs")
    if p_sizes["appStr"] != EXPECTED_PARENT_APPSTR_BYTES or c_sizes["appStr"] != EXPECTED_CHILD_APPSTR_BYTES:
        raise CombinedError("appStr CLIF bytes pin differs")
    if p_sizes["revRange"] != EXPECTED_PARENT_REVRANGE_BYTES or c_sizes["revRange"] != EXPECTED_CHILD_REVRANGE_BYTES:
        raise CombinedError("revRange CLIF bytes pin differs")

    dig_child_inv = check_diggo(child_text, "digGo")
    app_child_inv = check_unrolled_append(child_text, "appStr")
    rev_child_inv = check_rev_range(child_text, "revRange")
    if dig_child_inv:
        raise CombinedError("positive json_filter digGo invariant failed: " + "; ".join(dig_child_inv))
    if app_child_inv:
        raise CombinedError("positive json_filter appStr invariant failed: " + "; ".join(app_child_inv))
    if rev_child_inv:
        raise CombinedError("positive json_filter revRange invariant failed: " + "; ".join(rev_child_inv))
    dig_before = check_diggo(parent_text, "digGo")
    app_before = check_unrolled_append(parent_text, "appStr")
    rev_before = check_rev_range(parent_text, "revRange")
    if not dig_before or not app_before or not rev_before:
        raise CombinedError("parent compiler unexpectedly emitted a new lowered shape")

    parent_exe = build_binary(scratch, root, parent_clif, "parent_json_bin")
    child_exe = build_binary(scratch, root, child_clif, "child_json_bin")
    parent_text_bytes = text_size(scratch, parent_exe, "parent_json")
    child_text_bytes = text_size(scratch, child_exe, "child_json")
    if child_text_bytes - parent_text_bytes != EXPECTED_TEXT_DELTA:
        raise CombinedError(
            f"json_filter text delta {child_text_bytes - parent_text_bytes} "
            f"expected {EXPECTED_TEXT_DELTA}"
        )
    parity_lines = []
    for size in PARITY_SIZES:
        p_out = run_process_output(scratch, parent_exe, [size], f"parent_json_{size}")
        c_out = run_process_output(scratch, child_exe, [size], f"child_json_{size}")
        if p_out != c_out:
            raise CombinedError(f"json_filter output mismatch parent/child at {size}")
        if c_out != EXPECTED_OUTPUTS[size]:
            raise CombinedError(f"json_filter output differs from expected at {size}")
        parity_lines.append(
            f"PARITY json_filter size={size} cmp=ok "
            f"output={c_out.decode().strip()} "
            f"output_sha256={sha256_bytes(c_out)} output_bytes={len(c_out)}"
        )

    append_src = scratch / "append_probe.talma"
    append_src.write_text(append_probe_source(), encoding="utf-8")
    parent_ap_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, append_src, "parent_append")
    child_ap_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, append_src, "child_append")
    ap_text = child_ap_clif.read_text(encoding="utf-8")
    ap_inv = check_unrolled_append(ap_text, "copyGo")
    if ap_inv:
        raise CombinedError("positive copyGo invariant failed: " + "; ".join(ap_inv))
    parent_ap_exe = build_binary(scratch, root, parent_ap_clif, "parent_append_bin")
    child_ap_exe = build_binary(scratch, root, child_ap_clif, "child_append_bin")
    p_ap = run_process_output(scratch, parent_ap_exe, [], "parent_append")
    c_ap = run_process_output(scratch, child_ap_exe, [], "child_append")
    exp_ap = expected_append_output()
    if p_ap != c_ap:
        raise CombinedError("append probe parent/child output mismatch")
    if c_ap != exp_ap:
        raise CombinedError("append probe output differs from expected semantics")
    parent_ap_text = parent_ap_clif.read_text(encoding="utf-8")
    if not check_unrolled_append(parent_ap_text, "copyFallback"):
        raise CombinedError("fallback guard copyFallback was unexpectedly lowered")
    if extract_function(parent_ap_text, "copyFallback") != extract_function(ap_text, "copyFallback"):
        raise CombinedError("copyFallback CLIF changed outside the target shape")

    digit_src = scratch / "digit_probe.talma"
    digit_src.write_text(digit_probe_source(), encoding="utf-8")
    parent_dg_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, digit_src, "parent_digit")
    child_dg_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, digit_src, "child_digit")
    dg_text = child_dg_clif.read_text(encoding="utf-8")
    dg_inv = check_diggo(dg_text, "digGo")
    if dg_inv:
        raise CombinedError("positive copy digGo invariant failed: " + "; ".join(dg_inv))
    parent_dg_exe = build_binary(scratch, root, parent_dg_clif, "parent_digit_bin")
    child_dg_exe = build_binary(scratch, root, child_dg_clif, "child_digit_bin")
    p_dg = run_process_output(scratch, parent_dg_exe, [], "parent_digit")
    c_dg = run_process_output(scratch, child_dg_exe, [], "child_digit")
    exp_dg = expected_digit_output()
    if p_dg != c_dg:
        raise CombinedError("digit probe parent/child output mismatch")
    if c_dg != exp_dg:
        raise CombinedError("digit probe output differs from expected semantics")
    parent_dg_text = parent_dg_clif.read_text(encoding="utf-8")
    if not check_diggo(parent_dg_text, "digFallback"):
        raise CombinedError("fallback guard digFallback was unexpectedly lowered")
    if extract_function(parent_dg_text, "digFallback") != extract_function(dg_text, "digFallback"):
        raise CombinedError("digFallback CLIF changed outside the target shape")

    rev_src = scratch / "rev_probe.talma"
    rev_src.write_text(revrange_probe_source(), encoding="utf-8")
    parent_rv_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, rev_src, "parent_rev")
    child_rv_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, rev_src, "child_rev")
    rv_text = child_rv_clif.read_text(encoding="utf-8")
    rv_inv = check_rev_range(rv_text, "revRange")
    if rv_inv:
        raise CombinedError("positive copy revRange invariant failed: " + "; ".join(rv_inv))
    parent_rv_exe = build_binary(scratch, root, parent_rv_clif, "parent_rev_bin")
    child_rv_exe = build_binary(scratch, root, child_rv_clif, "child_rev_bin")
    p_rv = run_process_output(scratch, parent_rv_exe, [], "parent_rev")
    c_rv = run_process_output(scratch, child_rv_exe, [], "child_rev")
    exp_rv = expected_revrange_output()
    if p_rv != c_rv:
        raise CombinedError("revRange probe parent/child output mismatch")
    if c_rv != exp_rv:
        raise CombinedError("revRange probe output differs from expected semantics")
    parent_rv_text = parent_rv_clif.read_text(encoding="utf-8")
    if not check_rev_range(parent_rv_text, "revFallback"):
        raise CombinedError("fallback guard revFallback was unexpectedly lowered")
    if extract_function(parent_rv_text, "revFallback") != extract_function(rv_text, "revFallback"):
        raise CombinedError("revFallback CLIF changed outside the target shape")

    fault_lines = []
    for name in FAULT_NAMES:
        fault_bin = build_fault_compiler(scratch, root, parent_bin, name)
        if name == "disabled":
            fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, workload, f"fault_{name}_json")
            diags = check_diggo(fclif.read_text(encoding="utf-8"), "digGo")
            if not diags:
                raise CombinedError("fault compiler disabled passed positive digGo invariant")
            diag = diags[0]
            if not diag.startswith("digGo unroll srem="):
                raise CombinedError(f"fault disabled diagnostic differs: {diag}")
        else:
            fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, digit_src, f"fault_{name}_digit")
            ftext = fclif.read_text(encoding="utf-8")
            fdiags = check_diggo(ftext, "digGo")
            fexe = build_binary(scratch, root, fclif, f"fault_{name}_digit_bin")
            if fdiags:
                diag = fdiags[0]
            else:
                try:
                    fout = run_process_output(scratch, fexe, [], f"fault_{name}_digit")
                except CombinedError:
                    diag = "digit_probe_run_failed"
                else:
                    if fout == exp_dg:
                        raise CombinedError(f"fault compiler {name} passed digit probe")
                    diag = "digit_probe_output_mismatch"
        fault_lines.append(
            f"FAULT_COMPILER name={name} result=failed-as-expected diagnostic={diag}"
        )

    vg_line = valgrind_arm(scratch, root, child_bin, digit_src)

    lines = [
        "K49 T-W3 COMBINED-LOWERING OK: tier=talma_k49 experiment=T-W3",
        f"SOURCE parent_seed_size={PARENT_SEED_SIZE} parent_seed_sha256={PARENT_SEED_SHA} "
        f"child_seed_size={CHILD_SEED_SIZE} child_seed_sha256={CHILD_SEED_SHA} "
        f"emit_sha256={EMIT_SHA} compiler_source_sha256={COMPILER_SRC_SHA}",
        f"CLIF json_filter parent_bytes={EXPECTED_PARENT_CLIF_BYTES} "
        f"child_bytes={EXPECTED_CHILD_CLIF_BYTES} "
        f"delta={EXPECTED_CHILD_CLIF_BYTES - EXPECTED_PARENT_CLIF_BYTES} "
        f"diggo_parent_bytes={EXPECTED_PARENT_DIGGO_BYTES} "
        f"diggo_child_bytes={EXPECTED_CHILD_DIGGO_BYTES} "
        f"diggo_delta={EXPECTED_CHILD_DIGGO_BYTES - EXPECTED_PARENT_DIGGO_BYTES} "
        f"appstr_parent_bytes={EXPECTED_PARENT_APPSTR_BYTES} "
        f"appstr_child_bytes={EXPECTED_CHILD_APPSTR_BYTES} "
        f"appstr_delta={EXPECTED_CHILD_APPSTR_BYTES - EXPECTED_PARENT_APPSTR_BYTES} "
        f"revrange_parent_bytes={EXPECTED_PARENT_REVRANGE_BYTES} "
        f"revrange_child_bytes={EXPECTED_CHILD_REVRANGE_BYTES} "
        f"revrange_delta={EXPECTED_CHILD_REVRANGE_BYTES - EXPECTED_PARENT_REVRANGE_BYTES}",
        f"TEXT json_filter parent_text_bytes={parent_text_bytes} "
        f"child_text_bytes={child_text_bytes} "
        f"delta={child_text_bytes - parent_text_bytes}",
        "POSITIVE digGo invariant=ok unroll=8 srem=8 sdiv=8 stores=8 exits=8",
        "POSITIVE appStr invariant=ok unroll=16 byte_loads=16 word_loads=0 exits=16",
        "POSITIVE revRange invariant=ok unroll=8 load_pairs=8 byte_loads=16 stores=16 exits=1",
        f"BEFORE parent=old_shape result=failed-as-expected diagnostic={dig_before[0]}",
        f"BEFORE parent=old_shape result=failed-as-expected diagnostic={app_before[0]}",
        f"BEFORE parent=old_shape result=failed-as-expected diagnostic={rev_before[0]}",
        *parity_lines,
        f"DIGIT_PROBE cases={len(DIGIT_RAW_CASES) + len(DIGIT_NUM_CASES)} cmp=ok expected=ok "
        "n0=ok negative=ok int64min=ok int64max=ok single=ok multi=ok maxlen=ok "
        "pointer_offset=ok digit_order=ok",
        "APPEND_PROBE cases=14 cmp=ok expected=ok empty=ok one=ok seven=ok eight=ok "
        "nine=ok sixteen=ok seventeen=ok thirtytwo=ok escape=ok long=ok highbyte=ok alias=ok",
        f"REVRANGE_PROBE cases={len(REVRANGE_CASES)} cmp=ok expected=ok i_gt_j=ok "
        "i_eq_j=ok odd=ok even=ok boundary=ok highbyte=ok sentinel=ok",
        "GUARD fallback_shape=unchanged cmp=ok copyFallback=old_shape digFallback=old_shape revFallback=old_shape",
        *fault_lines,
        vg_line,
        "INSTRUMENT_LIMITS output_compare=process-stdout-exact "
        "text_size=size-command,host-cc,single-host-session "
        "valgrind=leak-check-no,cannot-assert-leak-cleanliness "
        "no_timing_threshold=yes",
    ]
    return "\n".join(lines) + "\n"


REQUIRED_TOKENS = (
    "K49 T-W3 COMBINED-LOWERING OK: tier=talma_k49 experiment=T-W3",
    "POSITIVE digGo invariant=ok unroll=8 srem=8 sdiv=8 stores=8 exits=8",
    "POSITIVE appStr invariant=ok unroll=16 byte_loads=16 word_loads=0 exits=16",
    "POSITIVE revRange invariant=ok unroll=8 load_pairs=8 byte_loads=16 stores=16 exits=1",
    "BEFORE parent=old_shape result=failed-as-expected diagnostic=digGo unroll srem=1 expected 8",
    "BEFORE parent=old_shape result=failed-as-expected diagnostic=appStr unroll lane loads=8 expected 16",
    "BEFORE parent=old_shape result=failed-as-expected diagnostic=revRange unroll lane loads=2 expected 16",
    "PARITY json_filter size=100000 cmp=ok output=9100 8082",
    "PARITY json_filter size=400000 cmp=ok output=36400 16383",
    "PARITY json_filter size=1600000 cmp=ok output=145600 39028",
    "DIGIT_PROBE cases=29 cmp=ok expected=ok n0=ok negative=ok int64min=ok int64max=ok single=ok multi=ok maxlen=ok pointer_offset=ok digit_order=ok",
    "APPEND_PROBE cases=14 cmp=ok expected=ok empty=ok one=ok seven=ok eight=ok nine=ok sixteen=ok seventeen=ok thirtytwo=ok escape=ok long=ok highbyte=ok alias=ok",
    "REVRANGE_PROBE cases=16 cmp=ok expected=ok i_gt_j=ok i_eq_j=ok odd=ok even=ok boundary=ok highbyte=ok sentinel=ok",
    "GUARD fallback_shape=unchanged cmp=ok copyFallback=old_shape digFallback=old_shape revFallback=old_shape",
    "FAULT_COMPILER name=disabled result=failed-as-expected",
    "FAULT_COMPILER name=wrong_exit result=failed-as-expected",
    "FAULT_COMPILER name=wrong_stride result=failed-as-expected",
    f"parent_seed_size={PARENT_SEED_SIZE}",
    f"parent_seed_sha256={PARENT_SEED_SHA}",
    f"child_seed_size={CHILD_SEED_SIZE}",
    f"child_seed_sha256={CHILD_SEED_SHA}",
    f"emit_sha256={EMIT_SHA}",
    f"compiler_source_sha256={COMPILER_SRC_SHA}",
    f"parent_bytes={EXPECTED_PARENT_CLIF_BYTES}",
    f"child_bytes={EXPECTED_CHILD_CLIF_BYTES}",
    f"diggo_parent_bytes={EXPECTED_PARENT_DIGGO_BYTES}",
    f"diggo_child_bytes={EXPECTED_CHILD_DIGGO_BYTES}",
    f"appstr_parent_bytes={EXPECTED_PARENT_APPSTR_BYTES}",
    f"appstr_child_bytes={EXPECTED_CHILD_APPSTR_BYTES}",
    f"revrange_parent_bytes={EXPECTED_PARENT_REVRANGE_BYTES}",
    f"revrange_child_bytes={EXPECTED_CHILD_REVRANGE_BYTES}",
)


def validate_report_text(text):
    if not text:
        raise CombinedError("report is empty")
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K49 T-W3 COMBINED-LOWERING OK: tier=talma_k49 experiment=T-W3"):
        raise CombinedError("first line is not the K49 T-W3 COMBINED-LOWERING OK header")
    counts = {
        "SOURCE ": 1,
        "CLIF ": 1,
        "TEXT ": 1,
        "POSITIVE ": 3,
        "BEFORE ": 3,
        "PARITY ": 3,
        "DIGIT_PROBE ": 1,
        "APPEND_PROBE ": 1,
        "REVRANGE_PROBE ": 1,
        "GUARD ": 1,
        "FAULT_COMPILER ": 3,
        "VALGRIND ": 1,
        "INSTRUMENT_LIMITS ": 1,
    }
    for prefix, expected in counts.items():
        got = sum(1 for line in lines if line.startswith(prefix))
        if got != expected:
            raise CombinedError(f"{prefix.strip()} line count is {got} expected {expected}")
    for token in REQUIRED_TOKENS:
        if not any(token in line for line in lines):
            raise CombinedError(f"report missing token: {token}")
    clif_lines = [line for line in lines if line.startswith("CLIF ")]
    if not re.fullmatch(
            r"CLIF json_filter parent_bytes=\d+ child_bytes=\d+ delta=-?\d+ "
            r"diggo_parent_bytes=\d+ diggo_child_bytes=\d+ diggo_delta=-?\d+ "
            r"appstr_parent_bytes=\d+ appstr_child_bytes=\d+ appstr_delta=-?\d+ "
            r"revrange_parent_bytes=\d+ revrange_child_bytes=\d+ revrange_delta=-?\d+",
            clif_lines[0]):
        raise CombinedError("CLIF line malformed")
    m = re.match(
        r"CLIF json_filter parent_bytes=(\d+) child_bytes=(\d+) delta=(-?\d+) "
        r"diggo_parent_bytes=(\d+) diggo_child_bytes=(\d+) diggo_delta=(-?\d+) "
        r"appstr_parent_bytes=(\d+) appstr_child_bytes=(\d+) appstr_delta=(-?\d+) "
        r"revrange_parent_bytes=(\d+) revrange_child_bytes=(\d+) revrange_delta=(-?\d+)",
        clif_lines[0])
    if int(m.group(2)) - int(m.group(1)) != int(m.group(3)):
        raise CombinedError("CLIF delta arithmetic mismatch")
    if int(m.group(5)) - int(m.group(4)) != int(m.group(6)):
        raise CombinedError("CLIF diggo delta arithmetic mismatch")
    if int(m.group(8)) - int(m.group(7)) != int(m.group(9)):
        raise CombinedError("CLIF appstr delta arithmetic mismatch")
    if int(m.group(11)) - int(m.group(10)) != int(m.group(12)):
        raise CombinedError("CLIF revrange delta arithmetic mismatch")
    text_lines = [line for line in lines if line.startswith("TEXT ")]
    if not re.fullmatch(
            r"TEXT json_filter parent_text_bytes=\d+ child_text_bytes=\d+ delta=-?\d+",
            text_lines[0]):
        raise CombinedError("TEXT line malformed")
    tm = re.match(
        r"TEXT json_filter parent_text_bytes=(\d+) child_text_bytes=(\d+) delta=(-?\d+)",
        text_lines[0])
    if int(tm.group(2)) - int(tm.group(1)) != int(tm.group(3)):
        raise CombinedError("TEXT delta arithmetic mismatch")
    vg_lines = [line for line in lines if line.startswith("VALGRIND ")]
    vg = vg_lines[0]
    if "leak-check=no" not in vg and "leak_check=no" not in vg:
        raise CombinedError("valgrind line missing leak-check instrument limit")
    if "leak_cleanliness=not_asserted" not in vg:
        raise CombinedError("valgrind line claims leak cleanliness")
    if "status=skip" in vg:
        if "reason=valgrind_not_installed" not in vg:
            raise CombinedError("valgrind skip line lacks named reason")
    else:
        if "errors=0 contexts=0" not in vg:
            raise CombinedError("valgrind line missing 0 errors from 0 contexts")
    return len(lines)


def main():
    ap = argparse.ArgumentParser(
        description="talma_k49 T-W3 combined lowering capability runner")
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    ap.add_argument("--validate-report", default=None)
    args = ap.parse_args()
    if args.validate_report:
        path = pathlib.Path(args.validate_report)
        try:
            text = path.read_text(encoding="utf-8")
            count = validate_report_text(text)
        except (OSError, CombinedError) as exc:
            print(f"K49 T-W3 COMBINED-LOWERING FAIL: {exc}")
            return 1
        print(f"K49 T-W3 COMBINED-LOWERING OK: report_valid=yes lines={count}")
        return 0
    root = pathlib.Path(args.root).resolve()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k49-combined-"))
    try:
        report = build_report(root, scratch)
        validate_report_text(report)
    except (OSError, CombinedError) as exc:
        print(f"K49 T-W3 COMBINED-LOWERING FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
