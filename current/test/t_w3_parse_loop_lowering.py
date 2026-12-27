#!/usr/bin/env python3
"""Capability runner for the talma_k50 T-W3 parse-loop lowering increment.

Builds the talma_k49 parent compiler from tiers/talma_k49/frozen.clif and the
talma_k50 child compiler from current/frozen.clif, compiles json_filter and
scratch probes, checks the emitted CLIF jNumGo strength-reduction invariant,
the jExpect 16-lane invariant, and the jRec local literal-call specialization
invariant, checks the k49 parent old-shape failures, runs semantic edge probes
for number parsing, 16-lane literal matching, and literal-match call
specialization, checks json_filter output parity at 100000/400000/1600000
records, runs a Valgrind child --leak-check=no arm, builds three scratch fault
compilers mutated from current/lib/cmp/emit.talma, and validates the stable
report. Runs under the project compile/run caps, removes its scratch directory,
and prints a deterministic report whose first line is
K50 T-W3 PARSE-LOOP-LOWERING OK:.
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
PARENT_SEED_REL = "tiers/talma_k49/frozen.clif"
CHILD_SEED_REL = "current/frozen.clif"
CHILD_SRC_REL = "current/src/compiler.talma"
CHILD_LIB_REL = "current/lib"
EMIT_REL = "current/lib/cmp/emit.talma"
BYTES_REL = "current/lib/cmp/bytes.talma"
WORKLOAD_SRC_REL = "benchmarks/workloads/json_filter/json_filter.talma"
STDLIB_REL = "stdlib/lib"
PARENT_SEED_SIZE = 1535983
PARENT_SEED_SHA = "e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641"
CHILD_SEED_SIZE = 1599409
CHILD_SEED_SHA = "8ee54a4c00caef808a3ab0c74f4e2610a63ef7fe607e3f04ea0a833da5ff7d3b"
EMIT_SHA = "367b7c89bbbfeb7fde653bdd08165995b1d3af6d7473169e3f9f4e9c3dc4ee28"
BYTES_SHA = "e1ecd451970aedee8b5cafc82a08876793540a81fd9f3ad8c51179cc24b592ac"
COMPILER_SRC_SHA = "9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f"
EXPECTED_PARENT_CLIF_BYTES = 38712
EXPECTED_CHILD_CLIF_BYTES = 53486
EXPECTED_PARENT_JNUMGO_BYTES = 1088
EXPECTED_CHILD_JNUMGO_BYTES = 941
EXPECTED_PARENT_JEXPECT_BYTES = 3058
EXPECTED_CHILD_JEXPECT_BYTES = 5848
EXPECTED_PARENT_JREC_BYTES = 4671
EXPECTED_CHILD_JREC_BYTES = 16735
EXPECTED_TEXT_DELTA = 1304
PARITY_SIZES = (100000, 400000, 1600000)
EXPECTED_OUTPUTS = {
    100000: b"9100 8082\n",
    400000: b"36400 16383\n",
    1600000: b"145600 39028\n",
}
CAP_COMPILE_AS = 4_000_000_000
CAP_RUN_AS = 32_000_000_000
TIME_CAP = 60
FAULT_NAMES = ("disabled", "wrong_exit", "wrong_value")

JNUM_SENTINEL = -7777
NUM_CASES = (
    ("zero_nondigit", "", 0, 0, 0),
    ("single", "5", 0, 0, 0),
    ("multi", "12345X", 0, 0, 0),
    ("offset", "..987X", 2, 0, 0),
    ("acc_initial", "123X", 0, 7, 0),
    ("max19", "9223372036854775808", 0, 0, 0),
    ("overflow20", "99999999999999999999X", 0, 0, 0),
    ("long30", "123456789012345678901234567890X", 0, 0, 0),
    ("nondigit_first", "x12", 0, 0, 0),
    ("initial_digits_nondigit", "x", 0, 42, 5),
    ("initial_digits_one", "-12", 0, 42, 5),
    ("digits_wrap_zero", "5X", 0, 9, -1),
    ("digits_wrap_nonzero", "56X", 0, 9, -1),
)
NUM_HB_CASES = (
    ("highbit_first", 0, 0, 0),
    ("highbit_after_digit", 2, 0, 0),
    ("highbit_initial_digits", 1, 42, 3),
)


def bytes_decl(name, text):
    return f'(bytes {name} "{text}\\0")'


def num_probe_source():
    parts = [
        '(extern "malloc" ((size i64)) ptr)',
        '(extern "free" ((p ptr)) ptr)',
        '(extern "write" ((fd i32) (buf ptr) (n i64)) i64)',
        '(extern "exit" ((code i32)) noreturn)',
        '(bytes numtmp "........")',
        '(bytes outbuf "................")',
    ]
    for idx, (name, text, off, acc0, dig0) in enumerate(NUM_CASES):
        parts.append(bytes_decl(f"n{idx}", text))
    parts += [
        '',
        '(defn numGo ((p ptr) (i i64) (acc i64) (digits i64)) i64',
        '  (let b (iand (loadI8 (iadd p i)) 255)',
        '    (if (iand (icmpGe b 48) (icmpLe b 57))',
        '        (numGo p (iadd i 1) (iadd (imul acc 10) (isub b 48)) (iadd digits 1))',
        '        (if (icmpEq digits 0) -1',
        '            (let _ (storeI64 acc (addrOf numtmp)) i)))))',
        '',
        '(defn runCase ((p ptr) (i i64) (acc i64) (dig i64)) i64',
        f'  (let _ (storeI64 {JNUM_SENTINEL} (addrOf numtmp))',
        '    (let r (numGo p i acc dig)',
        '      (let _ (storeI64 r (addrOf outbuf))',
        '        (let v (loadI64 (addrOf numtmp))',
        '          (let _ (storeI64 v (iadd (addrOf outbuf) 8))',
        '            (write 1 (addrOf outbuf) 16)))))))',
        '',
        '(defn numFallback ((p ptr) (i i64) (acc i64) (digits i64)) i64',
        '  (let b (iand (loadI8 (iadd p i)) 255)',
        '    (if (iand (icmpGe b 48) (icmpLe b 57))',
        '        (numFallback p (iadd i 2) (iadd (imul acc 10) (isub b 48)) (iadd digits 1))',
        '        (if (icmpEq digits 0) -1',
        '            (let _ (storeI64 acc (addrOf numtmp)) i)))))',
        '',
        '(defn fallbackMain ((argc i32) (argv ptr)) i32',
        '  (let _ (numFallback (addrOf n1) 0 0 0) 0))',
        '',
        '(defn main ((argc i32) (argv ptr)) i32',
        '  (let hb (malloc 8)',
        '    (let _ (storeI8 255 hb)',
        '      (let _ (storeI8 128 (iadd hb 1))',
        '        (let _ (storeI8 55 (iadd hb 2))',
        '          (let _ (storeI8 255 (iadd hb 3))',
        '            (let _ (storeI8 56 (iadd hb 4))',
        '              (let _ (storeI8 0 (iadd hb 5))',
    ]
    indent = "                "
    for idx, (name, text, off, acc0, dig0) in enumerate(NUM_CASES):
        parts.append(f"{indent}(let _ (runCase (addrOf n{idx}) {off} {acc0} {dig0})")
        indent += "  "
    for name, off, acc0, dig0 in NUM_HB_CASES:
        parts.append(f"{indent}(let _ (runCase hb {off} {acc0} {dig0})")
        indent += "  "
    parts.append(indent + "(let _ (free hb) (exit 0))")
    parts.append(")" * (len(NUM_CASES) + len(NUM_HB_CASES) + 8))
    return "\n".join(parts) + "\n"


def sdiv_trunc(a, b):
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def wrap64(v):
    v &= (1 << 64) - 1
    return v - (1 << 64) if v >= (1 << 63) else v


def expected_num_result(data, off, acc0, digits0):
    acc = wrap64(acc0)
    digits = wrap64(digits0)
    i = off
    while i < len(data):
        b = data[i]
        if 48 <= b <= 57:
            acc = wrap64(acc * 10 + (b - 48))
            digits = wrap64(digits + 1)
            i += 1
        else:
            break
    if i < len(data) or i >= len(data):
        if digits == 0:
            return -1, JNUM_SENTINEL
        return i, acc
    return -1, JNUM_SENTINEL


def expected_num_output():
    out = bytearray()
    for name, text, off, acc0, dig0 in NUM_CASES:
        data = text.encode() + b"\0"
        ret, jtmp = expected_num_result(data, off, acc0, dig0)
        out.extend(struct.pack("<qq", ret, jtmp))
    hb = bytes((255, 128, 55, 255, 56, 0))
    for name, off, acc0, dig0 in NUM_HB_CASES:
        ret, jtmp = expected_num_result(hb, off, acc0, dig0)
        out.extend(struct.pack("<qq", ret, jtmp))
    return bytes(out)


LONG_LITERAL = "0123456789" * 10
MISMATCH_LITERAL = "1234567890abcdef"
MISMATCH_LITERALS = tuple(
    MISMATCH_LITERAL[:i] + "X" + MISMATCH_LITERAL[i + 1:]
    for i in range(16)
)


def match_probe_source():
    parts = [
        '(extern "malloc" ((size i64)) ptr)',
        '(extern "free" ((p ptr)) ptr)',
        '(extern "write" ((fd i32) (buf ptr) (n i64)) i64)',
        '(extern "exit" ((code i32)) noreturn)',
        '',
        bytes_decl("lEmpty", ""),
        bytes_decl("lOne", "A"),
        bytes_decl("lSeven", "1234567"),
        bytes_decl("lEight", "12345678"),
        bytes_decl("lNine", "123456789"),
        bytes_decl("lSixteen", "1234567890abcdef"),
        bytes_decl("lSeventeen", "1234567890abcdefg"),
        bytes_decl("lThirtyTwo", "0123456789abcdef0123456789abcdef"),
        bytes_decl("lLong", LONG_LITERAL),
        bytes_decl("lOneMiss", "B"),
    ]
    for idx, lit in enumerate(MISMATCH_LITERALS):
        parts.append(bytes_decl(f"m{idx}", lit))
    parts += [
        bytes_decl("aliasBuf", "ABC"),
        bytes_decl("aliasBuf2", "XABC"),
        '(bytes retbuf "........")',
        '',
        '(defn jb ((p ptr) (i i64)) i64',
        '  (iand (loadI8 (iadd p i)) 255))',
        '',
        '(defn matchGo ((p ptr) (i i64) (lit ptr) (k i64)) i64',
        '  (let lb (iand (loadI8 (iadd lit k)) 255)',
        '    (if (icmpEq lb 0)',
        '        (iadd i k)',
        '        (if (icmpEq (jb p (iadd i k)) lb)',
        '            (matchGo p i lit (iadd k 1))',
        '            -1))))',
        '',
        '(defn runCase ((p ptr) (i i64) (lit ptr)) i64',
        '  (let r (matchGo p i lit 0)',
        '    (let _ (storeI64 r (addrOf retbuf))',
        '      (write 1 (addrOf retbuf) 8))))',
        '',
        '(defn matchFallback ((p ptr) (i i64) (lit ptr) (k i64)) i64',
        '  (let lb (iand (loadI8 (iadd lit k)) 255)',
        '    (if (icmpEq lb 0)',
        '        (iadd i k)',
        '        (if (icmpEq (jb p (iadd i k)) lb)',
        '            (matchFallback p i lit (iadd k 2))',
        '            -1))))',
        '',
        '(defn fallbackMain ((argc i32) (argv ptr)) i32',
        '  (let _ (matchFallback (addrOf aliasBuf) 0 (addrOf aliasBuf) 0)',
        '    0))',
        '',
    ]
    cases = [
        ("empty", "(addrOf lOne)", 0, "(addrOf lEmpty)", 0),
        ("one", "(addrOf lOne)", 0, "(addrOf lOne)", 1),
        ("one_miss", "(addrOf lOneMiss)", 0, "(addrOf lOne)", -1),
        ("seven", "(addrOf lSeven)", 0, "(addrOf lSeven)", 7),
        ("eight", "(addrOf lEight)", 0, "(addrOf lEight)", 8),
        ("nine_at5", "(addrOf lNine)", 5, "(iadd (addrOf lNine) 5)", 9),
        ("sixteen", "(addrOf lSixteen)", 0, "(addrOf lSixteen)", 16),
        ("seventeen", "(addrOf lSeventeen)", 0, "(addrOf lSeventeen)", 17),
        ("thirtytwo", "(addrOf lThirtyTwo)", 0, "(addrOf lThirtyTwo)", 32),
        ("long", "(addrOf lLong)", 0, "(addrOf lLong)", len(LONG_LITERAL)),
    ]
    for idx in range(16):
        cases.append((f"mismatch_lane{idx}", f"(addrOf m{idx})", 0,
                      "(addrOf lSixteen)", -1))
    cases += [
        ("alias_same", "(addrOf aliasBuf)", 0, "(addrOf aliasBuf)", 3),
        ("alias_offset", "(addrOf aliasBuf2)", 1, "(iadd (addrOf aliasBuf2) 1)", 4),
        ("alias_inside", "(addrOf aliasBuf)", 1, "(addrOf aliasBuf)", -1),
        ("highbit", "high", 0, "high", 4),
        ("highbit_miss", "highin", 0, "high", -1),
    ]
    main_lines = ["(defn main ((argc i32) (argv ptr)) i32"]
    indent = "  "
    main_lines.append(indent + "(let high (malloc 5)")
    indent += "  "
    for off, val in enumerate((128, 255, 92, 97, 0)):
        main_lines.append(f"{indent}(let _ (storeI8 {val} (iadd high {off}))")
        indent += "  "
    main_lines.append(indent + "(let highin (malloc 5)")
    indent += "  "
    for off, val in enumerate((128, 254, 92, 97, 0)):
        main_lines.append(f"{indent}(let _ (storeI8 {val} (iadd highin {off}))")
        indent += "  "
    for name, pexpr, i, lexpr, expected in cases:
        main_lines.append(f"{indent}(let _ (runCase {pexpr} {i} {lexpr})")
        indent += "  "
    main_lines.append(indent + "(exit 0)" + ")" * (len(cases) + 12))
    main_lines.append(")")
    parts += main_lines
    return "\n".join(parts) + "\n", cases


CALL_CASES = (
    ("callAB_inAB", "callAB", "(addrOf inAB)", 0, 2),
    ("callAB_inAX", "callAB", "(addrOf inAX)", 0, -1),
    ("callAB_inA", "callAB", "(addrOf inA)", 0, -1),
    ("callAB_overlap", "callAB", "(addrOf litAB)", 0, 2),
    ("callABC_inABC", "callABC", "(addrOf inABC)", 0, 3),
    ("callABC_inABD", "callABC", "(addrOf inABD)", 0, -1),
    ("callEmpty", "callEmpty", "(addrOf inAB)", 0, 0),
    ("callLong_match", "callLong", "(addrOf inLongMatch)", 0, 16),
    ("callLong_miss", "callLong", "(addrOf inLongMiss)", 0, -1),
    ("callVar_match", "callVar", "(addrOf inAB)", 0, 2),
    ("callVar_miss", "callVar", "(addrOf inAX)", 0, -1),
    ("callK_fallback", "callK", "(addrOf inAB)", 0, 2),
    ("callOther_fallback", "callOther", "(addrOf inAB)", 0, 0),
    ("callAB_highbit", "callAB", "hi", 0, -1),
    ("callVar_highbit", "callVar", "hi", 0, -1),
)


def call_probe_source():
    parts = [
        '(extern "malloc" ((size i64)) ptr)',
        '(extern "free" ((p ptr)) ptr)',
        '(extern "write" ((fd i32) (buf ptr) (n i64)) i64)',
        '(extern "exit" ((code i32)) noreturn)',
        '(bytes litAB "AB\\0")',
        '(bytes litABC "ABC\\0")',
        '(bytes litEmpty "\\0")',
        '(bytes litLong "0123456789abcdef\\0")',
        '(bytes inAB "AB\\0")',
        '(bytes inAX "AX\\0")',
        '(bytes inA "A\\0")',
        '(bytes inABC "ABC\\0")',
        '(bytes inABD "ABD\\0")',
        '(bytes inLongMatch "0123456789abcdef\\0")',
        '(bytes inLongMiss "0123456789abcdeX\\0")',
        '(bytes retbuf "........")',
        '',
        '(defn litGo ((p ptr) (i i64) (lit ptr) (k i64)) i64',
        '  (let lb (iand (loadI8 (iadd lit k)) 255)',
        '    (if (icmpEq lb 0)',
        '        (iadd i k)',
        '        (if (icmpEq (iand (loadI8 (iadd p (iadd i k))) 255) lb)',
        '            (litGo p i lit (iadd k 1))',
        '            -1))))',
        '',
        '(defn callAB ((p ptr) (i i64)) i64 (let r (litGo p i (addrOf litAB) 0) r))',
        '(defn callABC ((p ptr) (i i64)) i64 (let r (litGo p i (addrOf litABC) 0) r))',
        '(defn callEmpty ((p ptr) (i i64)) i64 (let r (litGo p i (addrOf litEmpty) 0) r))',
        '(defn callLong ((p ptr) (i i64)) i64 (let r (litGo p i (addrOf litLong) 0) r))',
        '(defn callVar ((p ptr) (i i64) (lit ptr)) i64 (let r (litGo p i lit 0) r))',
        '(defn callK ((p ptr) (i i64)) i64 (let r (litGo p i (addrOf litAB) 1) r))',
        '',
        '(defn otherGo ((p ptr) (i i64) (lit ptr) (k i64)) i64',
        '  (let b (iand (loadI8 (iadd p i)) 255)',
        '    (if (icmpEq b 0) -1 (iadd i k))))',
        '(defn callOther ((p ptr) (i i64)) i64 (let r (otherGo p i (addrOf litAB) 0) r))',
        '',
        '(defn emitRes ((r i64)) i64',
        '  (let _ (storeI64 r (addrOf retbuf))',
        '    (write 1 (addrOf retbuf) 8)))',
        '',
        '(defn main ((argc i32) (argv ptr)) i32',
        '  (let hi (malloc 4)',
        '    (let _ (storeI8 128 hi)',
        '      (let _ (storeI8 255 (iadd hi 1))',
        '        (let _ (storeI8 0 (iadd hi 2))',
    ]
    indent = "          "
    for label, fn, p_expr, i, expected in CALL_CASES:
        if fn == "callVar":
            args = f"{p_expr} {i} (addrOf litAB)"
        else:
            args = f"{p_expr} {i}"
        parts.append(f"{indent}(let _ (emitRes ({fn} {args}))")
        indent += "  "
    parts.append(indent + "(let _ (free hi) (exit 0))")
    parts.append(")" * (len(CALL_CASES) + 5))
    return "\n".join(parts) + "\n"


def expected_match_output(cases):
    return b"".join(struct.pack("<q", case[4]) for case in cases)


def expected_call_output():
    return b"".join(struct.pack("<q", case[4]) for case in CALL_CASES)


class ParseLoopError(Exception):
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
        raise ParseLoopError(f"cannot run {cmd[0]}: {exc}") from exc
    _active_proc = proc
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        proc.wait()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        _active_proc = None
    if _timeout_hit:
        raise ParseLoopError(f"timeout after {timeout}s: {cmd[0]}")
    return proc.returncode


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def build_binary(scratch, root, seed, name):
    asm = root / ASM_REL
    obj = scratch / f"{name}.o"
    binary = scratch / name
    rc = run_capped([asm, seed, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise ParseLoopError(f"assembler on {seed.name} failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise ParseLoopError(f"link {name} failed rc={rc}")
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
        raise ParseLoopError(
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
        raise ParseLoopError(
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
        raise ParseLoopError(f"missing CLIF function {func_name}")
    end = None
    for idx in range(start + 1, len(lines)):
        if lines[idx] == "}":
            end = idx
            break
    if end is None:
        raise ParseLoopError(f"unterminated CLIF function {func_name}")
    return "\n".join(lines[start:end + 1]) + "\n"


def check_num_go(clif_text, func_name="jNumGo"):
    diags = []
    try:
        func = extract_function(clif_text, func_name)
    except ParseLoopError as exc:
        return [str(exc)]
    ult = len(re.findall(r"\bicmp ult\b", func))
    if ult != 1:
        diags.append(f"{func_name} unsigned range tests={ult} expected 1")
    uloads = len(re.findall(r"\buload8\.i64\b", func))
    if uloads != 1:
        diags.append(f"{func_name} byte loads={uloads} expected 1")
    signed_checks = len(re.findall(r"\bicmp (?:sge|sle)\b", func))
    if signed_checks != 0:
        diags.append(f"{func_name} signed range tests={signed_checks} expected 0")
    isubs = len(re.findall(r"\bisub\b", func))
    if isubs != 2:
        diags.append(f"{func_name} isub count={isubs} expected 2")
    blocks = len(re.findall(r"^block\d+\b", func, re.M))
    if blocks != 6:
        diags.append(f"{func_name} block count={blocks} expected 6")
    returns = re.findall(r"\breturn v\d+\b", func)
    if len(returns) != 2:
        diags.append(f"{func_name} exits={len(returns)} expected 2")
    if "iconst.i64 48" not in func or "iconst.i64 10" not in func:
        diags.append(f"{func_name} missing digit constants")
    if not re.search(r"jump block1\(v\d+, v\d+, v\d+, v\d+\)", func):
        diags.append(f"{func_name} missing four-argument loop back edge")
    return diags


def check_expect16(clif_text, func_name="jExpect"):
    diags = []
    try:
        func = extract_function(clif_text, func_name)
    except ParseLoopError as exc:
        return [str(exc)]
    loads = re.findall(r"(?:u?load\.i8|uload8\.i64) v\d+(\+\d+)?", func)
    offsets = sorted(int(m) if m else 0 for m in loads)
    if len(loads) != 32:
        diags.append(
            f"{func_name} unroll byte loads={len(loads)} expected 32"
        )
    expected_offsets = [v for v in range(16) for _ in range(2)]
    if offsets != expected_offsets:
        diags.append(
            f"{func_name} byte load offsets={offsets} expected 0..15 twice"
        )
    if re.search(r"\b(?:load\.i16|load\.i32|load\.i64|load\.ptr|loadI8|loadI32|loadI64)\b", func):
        diags.append(f"{func_name} contains word-size load")
    returns = re.findall(r"\breturn v\d+\b", func)
    if len(returns) != 17:
        diags.append(f"{func_name} returns={len(returns)} expected 17")
    blocks = len(re.findall(r"^block\d+\b", func, re.M))
    if blocks != 51:
        diags.append(f"{func_name} block count={blocks} expected 51")
    if "iconst.i64 16" not in func:
        diags.append(f"{func_name} missing stride constant 16")
    if not re.search(r"jump block1\(v\d+, v\d+, v\d+, v\d+\)", func):
        diags.append(f"{func_name} missing four-argument loop back edge")
    if "store." in func:
        diags.append(f"{func_name} contains a store")
    return diags


def check_jrec_specialized(clif_text, func_name="jRec"):
    diags = []
    try:
        func = extract_function(clif_text, func_name)
    except ParseLoopError as exc:
        return [str(exc)]
    calls = len(re.findall(r"\bcall fn\d+\b", func))
    if calls != 5:
        diags.append(f"{func_name} calls={calls} expected 5")
    loads = len(re.findall(r"\buload8\.i64\b", func))
    if loads != 43:
        diags.append(f"{func_name} literal bytes={loads} expected 43")
    gvs = len(re.findall(r"^    gv\d+ = ", func, re.M))
    if gvs != 2:
        diags.append(f"{func_name} local_gv={gvs} expected 2")
    if "jExpect" in func:
        diags.append(f"{func_name} jexpect_refs present")
    return diags


def check_specialized_call(clif_text, func_name, literal_bytes):
    diags = []
    try:
        func = extract_function(clif_text, func_name)
    except ParseLoopError as exc:
        return [str(exc)]
    calls = len(re.findall(r"\bcall fn\d+\b", func))
    if calls != 0:
        diags.append(f"{func_name} calls={calls} expected 0")
    loads = len(re.findall(r"\buload8\.i64\b", func))
    if loads != literal_bytes:
        diags.append(f"{func_name} literal loads={loads} expected {literal_bytes}")
    ne = len(re.findall(r"\bicmp ne\b", func))
    if ne != literal_bytes:
        diags.append(f"{func_name} literal compares={ne} expected {literal_bytes}")
    gvs = len(re.findall(r"^    gv\d+ = ", func, re.M))
    if gvs != 0:
        diags.append(f"{func_name} local_gv={gvs} expected 0")
    return diags


def replace_once(text, old, new, label):
    if text.count(old) != 1:
        raise ParseLoopError(f"{label} mutation anchor count is {text.count(old)}")
    return text.replace(old, new, 1)


def mutate_emit_text(text, name):
    if name == "disabled":
        return replace_once(
            text,
            "                     (k50nNumParseLoopInfo body emitParams m np nl)\n",
            "                     0\n",
            "disabled",
        )
    if name == "wrong_exit":
        return replace_once(
            text,
            "            (let (cw5 mn) (cwiIconst cw4 -1)",
            "            (let (cw5 mn) (cwiIconst cw4 -2)",
            "wrong_exit",
        )
    if name == "wrong_value":
        return replace_once(
            text,
            "(k50BinTerm (addrOf biIadd) base (tLitInt n))",
            "(k50BinTerm (addrOf biIadd) base (tLitInt (isub n 1)))",
            "wrong_value",
        )
    raise ParseLoopError(f"unknown fault mutation {name}")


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
        raise ParseLoopError(f"size {binary.name} failed rc={rc}")
    lines = out.read_text(encoding="utf-8").splitlines()
    if len(lines) < 2:
        raise ParseLoopError(f"size output for {binary.name} malformed")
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
        raise ParseLoopError(f"valgrind child compile failed rc={rc}")
    if m.group(1) != "0" or m.group(2) != "0":
        raise ParseLoopError(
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
    bytes_path = root / BYTES_REL
    src_path = root / CHILD_SRC_REL
    parent_seed_data = parent_seed.read_bytes()
    child_seed_data = child_seed.read_bytes()
    if len(parent_seed_data) != PARENT_SEED_SIZE or sha256_bytes(parent_seed_data) != PARENT_SEED_SHA:
        raise ParseLoopError("parent seed pin differs")
    if len(child_seed_data) != CHILD_SEED_SIZE or sha256_bytes(child_seed_data) != CHILD_SEED_SHA:
        raise ParseLoopError("child seed pin differs")
    emit_sha = sha256_bytes(emit_path.read_bytes())
    if emit_sha != EMIT_SHA:
        raise ParseLoopError(f"emit source pin differs: {emit_sha}")
    bytes_sha = sha256_bytes(bytes_path.read_bytes())
    if bytes_sha != BYTES_SHA:
        raise ParseLoopError(f"bytes source pin differs: {bytes_sha}")
    src_sha = sha256_bytes(src_path.read_bytes())
    if src_sha != COMPILER_SRC_SHA:
        raise ParseLoopError(f"compiler source pin differs: {src_sha}")

    parent_bin = build_binary(scratch, root, parent_seed, "parent_compiler")
    child_bin = build_binary(scratch, root, child_seed, "child_compiler")

    workload = root / WORKLOAD_SRC_REL
    parent_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, workload, "parent_json")
    child_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, workload, "child_json")
    parent_text = parent_clif.read_text(encoding="utf-8")
    child_text = child_clif.read_text(encoding="utf-8")
    if len(parent_text.encode("utf-8")) != EXPECTED_PARENT_CLIF_BYTES:
        raise ParseLoopError(
            f"parent json_filter CLIF bytes {len(parent_text.encode('utf-8'))} "
            f"expected {EXPECTED_PARENT_CLIF_BYTES}"
        )
    if len(child_text.encode("utf-8")) != EXPECTED_CHILD_CLIF_BYTES:
        raise ParseLoopError(
            f"child json_filter CLIF bytes {len(child_text.encode('utf-8'))} "
            f"expected {EXPECTED_CHILD_CLIF_BYTES}"
        )

    def fn_size(text, name):
        return len(extract_function(text, name).encode("utf-8"))

    p_num, c_num = fn_size(parent_text, "jNumGo"), fn_size(child_text, "jNumGo")
    p_exp, c_exp = fn_size(parent_text, "jExpect"), fn_size(child_text, "jExpect")
    p_rec, c_rec = fn_size(parent_text, "jRec"), fn_size(child_text, "jRec")
    if (p_num, c_num) != (EXPECTED_PARENT_JNUMGO_BYTES, EXPECTED_CHILD_JNUMGO_BYTES):
        raise ParseLoopError("jNumGo CLIF bytes pin differs")
    if (p_exp, c_exp) != (EXPECTED_PARENT_JEXPECT_BYTES, EXPECTED_CHILD_JEXPECT_BYTES):
        raise ParseLoopError("jExpect CLIF bytes pin differs")
    if (p_rec, c_rec) != (EXPECTED_PARENT_JREC_BYTES, EXPECTED_CHILD_JREC_BYTES):
        raise ParseLoopError("jRec CLIF bytes pin differs")

    num_child_inv = check_num_go(child_text, "jNumGo")
    exp_child_inv = check_expect16(child_text, "jExpect")
    rec_child_inv = check_jrec_specialized(child_text, "jRec")
    if num_child_inv:
        raise ParseLoopError("positive json_filter jNumGo invariant failed: " + "; ".join(num_child_inv))
    if exp_child_inv:
        raise ParseLoopError("positive json_filter jExpect invariant failed: " + "; ".join(exp_child_inv))
    if rec_child_inv:
        raise ParseLoopError("positive json_filter jRec invariant failed: " + "; ".join(rec_child_inv))
    num_before = check_num_go(parent_text, "jNumGo")
    exp_before = check_expect16(parent_text, "jExpect")
    rec_before = check_jrec_specialized(parent_text, "jRec")
    if not num_before or not exp_before or not rec_before:
        raise ParseLoopError("parent compiler unexpectedly emitted a new lowered shape")

    parent_exe = build_binary(scratch, root, parent_clif, "parent_json_bin")
    child_exe = build_binary(scratch, root, child_clif, "child_json_bin")
    parent_text_bytes = text_size(scratch, parent_exe, "parent_json")
    child_text_bytes = text_size(scratch, child_exe, "child_json")
    if child_text_bytes - parent_text_bytes != EXPECTED_TEXT_DELTA:
        raise ParseLoopError(
            f"json_filter .text delta {child_text_bytes - parent_text_bytes} "
            f"expected {EXPECTED_TEXT_DELTA}"
        )
    parity_lines = []
    for size in PARITY_SIZES:
        p_out = run_process_output(scratch, parent_exe, [size], f"parent_json_{size}")
        c_out = run_process_output(scratch, child_exe, [size], f"child_json_{size}")
        if p_out != c_out:
            raise ParseLoopError(f"json_filter output mismatch parent/child at {size}")
        if c_out != EXPECTED_OUTPUTS[size]:
            raise ParseLoopError(f"json_filter output differs from expected at {size}")
        parity_lines.append(
            f"PARITY json_filter size={size} cmp=ok "
            f"output={c_out.decode().strip()} "
            f"output_sha256={sha256_bytes(c_out)} output_bytes={len(c_out)}"
        )

    # jNumGo semantic edge probe.
    num_src = scratch / "num_probe.talma"
    num_src.write_text(num_probe_source(), encoding="utf-8")
    parent_num_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, num_src, "parent_num")
    child_num_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, num_src, "child_num")
    num_inv = check_num_go(child_num_clif.read_text(encoding="utf-8"), "numGo")
    if num_inv:
        raise ParseLoopError("positive numGo invariant failed: " + "; ".join(num_inv))
    if not check_num_go(parent_num_clif.read_text(encoding="utf-8"), "numGo"):
        raise ParseLoopError("parent compiler unexpectedly lowered numGo shape")
    parent_num_exe = build_binary(scratch, root, parent_num_clif, "parent_num_bin")
    child_num_exe = build_binary(scratch, root, child_num_clif, "child_num_bin")
    p_num_out = run_process_output(scratch, parent_num_exe, [], "parent_num")
    c_num_out = run_process_output(scratch, child_num_exe, [], "child_num")
    exp_num = expected_num_output()
    if p_num_out != c_num_out or c_num_out != exp_num:
        raise ParseLoopError("num probe output differs from expected semantics")
    parent_num_text = parent_num_clif.read_text(encoding="utf-8")
    child_num_text = child_num_clif.read_text(encoding="utf-8")
    if not check_num_go(child_num_text, "numFallback"):
        raise ParseLoopError("fallback guard numFallback was unexpectedly lowered")
    if extract_function(parent_num_text, "numFallback") != extract_function(child_num_text, "numFallback"):
        raise ParseLoopError("numFallback CLIF changed outside target shape")

    # 16-lane jExpect semantic edge probe.
    match_src = scratch / "match_probe.talma"
    match_text, cases = match_probe_source()
    match_src.write_text(match_text, encoding="utf-8")
    parent_mp_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, match_src, "parent_match")
    child_mp_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, match_src, "child_match")
    mp_inv = check_expect16(child_mp_clif.read_text(encoding="utf-8"), "matchGo")
    if mp_inv:
        raise ParseLoopError("positive matchGo invariant failed: " + "; ".join(mp_inv))
    if not check_expect16(parent_mp_clif.read_text(encoding="utf-8"), "matchGo"):
        raise ParseLoopError("parent compiler unexpectedly emitted 16-lane matchGo")
    parent_mp_exe = build_binary(scratch, root, parent_mp_clif, "parent_match_bin")
    child_mp_exe = build_binary(scratch, root, child_mp_clif, "child_match_bin")
    p_mp = run_process_output(scratch, parent_mp_exe, [], "parent_match")
    c_mp = run_process_output(scratch, child_mp_exe, [], "child_match")
    exp_mp = expected_match_output(cases)
    if p_mp != c_mp or c_mp != exp_mp:
        raise ParseLoopError("match probe output differs from expected semantics")
    parent_mp_text = parent_mp_clif.read_text(encoding="utf-8")
    child_mp_text = child_mp_clif.read_text(encoding="utf-8")
    if not check_expect16(child_mp_text, "matchFallback"):
        raise ParseLoopError("fallback guard matchFallback was unexpectedly lowered")
    if extract_function(parent_mp_text, "matchFallback") != extract_function(child_mp_text, "matchFallback"):
        raise ParseLoopError("matchFallback CLIF changed outside target shape")

    # Literal-match local call specialization probe.
    call_src = scratch / "call_probe.talma"
    call_src.write_text(call_probe_source(), encoding="utf-8")
    parent_call_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, call_src, "parent_call")
    child_call_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, call_src, "child_call")
    parent_call_text = parent_call_clif.read_text(encoding="utf-8")
    child_call_text = child_call_clif.read_text(encoding="utf-8")
    call_inv = check_specialized_call(child_call_text, "callAB", 2)
    if call_inv:
        raise ParseLoopError("positive callAB specialization invariant failed: " + "; ".join(call_inv))
    call_before = check_specialized_call(parent_call_text, "callAB", 2)
    if not call_before:
        raise ParseLoopError("parent compiler unexpectedly specialized callAB")
    parent_call_exe = build_binary(scratch, root, parent_call_clif, "parent_call_bin")
    child_call_exe = build_binary(scratch, root, child_call_clif, "child_call_bin")
    p_call = run_process_output(scratch, parent_call_exe, [], "parent_call")
    c_call = run_process_output(scratch, child_call_exe, [], "child_call")
    exp_call = expected_call_output()
    if p_call != c_call or c_call != exp_call:
        raise ParseLoopError("call probe output differs from expected semantics")
    for fallback_name in ("callVar", "callK", "callOther"):
        if not check_specialized_call(child_call_text, fallback_name, 0):
            raise ParseLoopError(f"fallback guard {fallback_name} was unexpectedly specialized")
        if extract_function(parent_call_text, fallback_name) != extract_function(child_call_text, fallback_name):
            raise ParseLoopError(f"{fallback_name} CLIF changed outside target shape")
    if check_specialized_call(child_call_text, "callAB", 2):
        raise ParseLoopError("callAB specialization invariant regressed")

    fault_lines = []
    for name in FAULT_NAMES:
        fault_bin = build_fault_compiler(scratch, root, parent_bin, name)
        diag = ""
        if name == "disabled":
            fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, workload, f"fault_{name}_json")
            diags = check_num_go(fclif.read_text(encoding="utf-8"), "jNumGo")
            if not diags:
                raise ParseLoopError("fault compiler disabled passed positive jNumGo invariant")
            diag = diags[0]
            if not diag.startswith("jNumGo unsigned range tests="):
                raise ParseLoopError(f"fault disabled diagnostic differs: {diag}")
        elif name == "wrong_exit":
            fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, num_src, f"fault_{name}_num")
            ftext = fclif.read_text(encoding="utf-8")
            fdiags = check_num_go(ftext, "numGo")
            fexe = build_binary(scratch, root, fclif, f"fault_{name}_num_bin")
            if fdiags:
                diag = fdiags[0]
            else:
                try:
                    fout = run_process_output(scratch, fexe, [], f"fault_{name}_num")
                except ParseLoopError:
                    diag = "num_probe_run_failed"
                else:
                    if fout == exp_num:
                        raise ParseLoopError(f"fault compiler {name} passed num probe")
                    diag = "num_probe_output_mismatch"
        else:
            fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, call_src, f"fault_{name}_call")
            ftext = fclif.read_text(encoding="utf-8")
            fdiags = check_specialized_call(ftext, "callAB", 2)
            fexe = build_binary(scratch, root, fclif, f"fault_{name}_call_bin")
            if fdiags:
                diag = fdiags[0]
            else:
                try:
                    fout = run_process_output(scratch, fexe, [], f"fault_{name}_call")
                except ParseLoopError:
                    diag = "call_probe_run_failed"
                else:
                    if fout == exp_call:
                        raise ParseLoopError(f"fault compiler {name} passed call probe")
                    diag = "call_probe_output_mismatch"
        fault_lines.append(
            f"FAULT_COMPILER name={name} result=failed-as-expected diagnostic={diag}"
        )

    vg_line = valgrind_arm(scratch, root, child_bin, call_src)

    report = [
        "K50 T-W3 PARSE-LOOP-LOWERING OK: tier=talma_k50 experiment=T-W3 parent=talma_k49",
        f"SOURCE parent_seed_size={PARENT_SEED_SIZE} parent_seed_sha256={PARENT_SEED_SHA} "
        f"child_seed_size={CHILD_SEED_SIZE} child_seed_sha256={CHILD_SEED_SHA} "
        f"emit_sha256={EMIT_SHA} bytes_sha256={BYTES_SHA} "
        f"compiler_source_sha256={COMPILER_SRC_SHA}",
        f"CLIF json_filter parent_bytes={EXPECTED_PARENT_CLIF_BYTES} "
        f"child_bytes={EXPECTED_CHILD_CLIF_BYTES} "
        f"delta={EXPECTED_CHILD_CLIF_BYTES - EXPECTED_PARENT_CLIF_BYTES} "
        f"jnumgo_parent_bytes={EXPECTED_PARENT_JNUMGO_BYTES} "
        f"jnumgo_child_bytes={EXPECTED_CHILD_JNUMGO_BYTES} "
        f"jnumgo_delta={EXPECTED_CHILD_JNUMGO_BYTES - EXPECTED_PARENT_JNUMGO_BYTES} "
        f"jexpect_parent_bytes={EXPECTED_PARENT_JEXPECT_BYTES} "
        f"jexpect_child_bytes={EXPECTED_CHILD_JEXPECT_BYTES} "
        f"jexpect_delta={EXPECTED_CHILD_JEXPECT_BYTES - EXPECTED_PARENT_JEXPECT_BYTES} "
        f"jrec_parent_bytes={EXPECTED_PARENT_JREC_BYTES} "
        f"jrec_child_bytes={EXPECTED_CHILD_JREC_BYTES} "
        f"jrec_delta={EXPECTED_CHILD_JREC_BYTES - EXPECTED_PARENT_JREC_BYTES}",
        f"TEXT json_filter parent_text_bytes={parent_text_bytes} "
        f"child_text_bytes={child_text_bytes} "
        f"delta={child_text_bytes - parent_text_bytes}",
        "POSITIVE jNumGo invariant=ok uload8=1 icmp_ult=1 isub=2 blocks=6 exits=2",
        "POSITIVE jExpect invariant=ok unroll=16 byte_loads=32 word_loads=0 exits=16",
        "POSITIVE jRec invariant=ok call_refs=5 literal_bytes=43 jexpect_refs=0 local_gv=2",
        f"BEFORE parent=old_shape result=failed-as-expected diagnostic={num_before[0]}",
        f"BEFORE parent=old_shape result=failed-as-expected diagnostic={exp_before[0]}",
        f"BEFORE parent=old_shape result=failed-as-expected diagnostic={rec_before[0]}",
        f"BEFORE parent=old_shape result=failed-as-expected diagnostic={call_before[0]}",
        *parity_lines,
        f"NUM_PROBE cases={len(NUM_CASES) + len(NUM_HB_CASES)} cmp=ok expected=ok "
        "zero=ok single=ok multi=ok maxlen=ok overflow=ok negative=ok "
        "first_nondigit=ok initial_digits=ok jtmp=ok",
        f"MATCH_PROBE cases={len(cases)} cmp=ok expected=ok empty=ok one=ok seven=ok "
        "eight=ok nine=ok sixteen=ok seventeen=ok thirtytwo=ok long=ok "
        "mismatch_lanes=16 alias=3 highbit=2 terminator=ok",
        f"CALL_PROBE cases={len(CALL_CASES)} cmp=ok expected=ok boundary=ok overlap=ok "
        "terminator=ok highbit=ok empty=ok fallback=ok",
        "GUARD fallback_shape=unchanged cmp=ok numFallback=old_shape "
        "matchFallback=old_shape callVar=old_shape callK=old_shape callOther=old_shape",
        *fault_lines,
        vg_line,
        "INSTRUMENT_LIMITS output_compare=process-stdout-exact "
        "text_size=size-command,host-cc,single-host-session "
        "valgrind=leak-check-no,cannot-assert-leak-cleanliness "
        "no_timing_threshold=yes",
    ]
    return "\n".join(report) + "\n"


REQUIRED_TOKENS = (
    "K50 T-W3 PARSE-LOOP-LOWERING OK: tier=talma_k50 experiment=T-W3",
    "POSITIVE jNumGo invariant=ok uload8=1 icmp_ult=1 isub=2 blocks=6 exits=2",
    "POSITIVE jExpect invariant=ok unroll=16 byte_loads=32 word_loads=0 exits=16",
    "POSITIVE jRec invariant=ok call_refs=5 literal_bytes=43 jexpect_refs=0 local_gv=2",
    "BEFORE parent=old_shape result=failed-as-expected diagnostic=jNumGo unsigned range tests=0 expected 1",
    "BEFORE parent=old_shape result=failed-as-expected diagnostic=jExpect unroll byte loads=16 expected 32",
    "BEFORE parent=old_shape result=failed-as-expected diagnostic=jRec calls=11 expected 5",
    "BEFORE parent=old_shape result=failed-as-expected diagnostic=callAB calls=1 expected 0",
    f"NUM_PROBE cases={len(NUM_CASES) + len(NUM_HB_CASES)} cmp=ok expected=ok zero=ok single=ok multi=ok maxlen=ok overflow=ok negative=ok first_nondigit=ok initial_digits=ok jtmp=ok",
    "MATCH_PROBE cases=31 cmp=ok expected=ok empty=ok one=ok seven=ok eight=ok nine=ok sixteen=ok seventeen=ok thirtytwo=ok long=ok mismatch_lanes=16 alias=3 highbit=2 terminator=ok",
    f"CALL_PROBE cases={len(CALL_CASES)} cmp=ok expected=ok boundary=ok overlap=ok terminator=ok highbit=ok empty=ok fallback=ok",
    "GUARD fallback_shape=unchanged cmp=ok numFallback=old_shape matchFallback=old_shape callVar=old_shape callK=old_shape callOther=old_shape",
    "FAULT_COMPILER name=disabled result=failed-as-expected",
    "FAULT_COMPILER name=wrong_exit result=failed-as-expected",
    "FAULT_COMPILER name=wrong_value result=failed-as-expected",
    "PARITY json_filter size=100000 cmp=ok output=9100 8082",
    "PARITY json_filter size=400000 cmp=ok output=36400 16383",
    "PARITY json_filter size=1600000 cmp=ok output=145600 39028",
    f"parent_seed_size={PARENT_SEED_SIZE}",
    f"parent_seed_sha256={PARENT_SEED_SHA}",
    f"child_seed_size={CHILD_SEED_SIZE}",
    f"child_seed_sha256={CHILD_SEED_SHA}",
    f"emit_sha256={EMIT_SHA}",
    f"bytes_sha256={BYTES_SHA}",
    f"compiler_source_sha256={COMPILER_SRC_SHA}",
    f"parent_bytes={EXPECTED_PARENT_CLIF_BYTES}",
    f"child_bytes={EXPECTED_CHILD_CLIF_BYTES}",
    f"jnumgo_parent_bytes={EXPECTED_PARENT_JNUMGO_BYTES}",
    f"jnumgo_child_bytes={EXPECTED_CHILD_JNUMGO_BYTES}",
    f"jexpect_parent_bytes={EXPECTED_PARENT_JEXPECT_BYTES}",
    f"jexpect_child_bytes={EXPECTED_CHILD_JEXPECT_BYTES}",
    f"jrec_parent_bytes={EXPECTED_PARENT_JREC_BYTES}",
    f"jrec_child_bytes={EXPECTED_CHILD_JREC_BYTES}",
)


def validate_report_text(text):
    if not text:
        raise ParseLoopError("report is empty")
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K50 T-W3 PARSE-LOOP-LOWERING OK: tier=talma_k50 experiment=T-W3"):
        raise ParseLoopError("first line is not the K50 T-W3 PARSE-LOOP-LOWERING OK header")
    counts = {
        "SOURCE ": 1,
        "CLIF ": 1,
        "TEXT ": 1,
        "POSITIVE ": 3,
        "BEFORE ": 4,
        "PARITY ": 3,
        "NUM_PROBE ": 1,
        "MATCH_PROBE ": 1,
        "CALL_PROBE ": 1,
        "GUARD ": 1,
        "FAULT_COMPILER ": 3,
        "VALGRIND ": 1,
        "INSTRUMENT_LIMITS ": 1,
    }
    for prefix, expected in counts.items():
        got = sum(1 for line in lines if line.startswith(prefix))
        if got != expected:
            raise ParseLoopError(f"{prefix.strip()} line count is {got} expected {expected}")
    for token in REQUIRED_TOKENS:
        if not any(token in line for line in lines):
            raise ParseLoopError(f"report missing token: {token}")
    clif_lines = [line for line in lines if line.startswith("CLIF ")]
    if not re.fullmatch(
            r"CLIF json_filter parent_bytes=\d+ child_bytes=\d+ delta=-?\d+ "
            r"jnumgo_parent_bytes=\d+ jnumgo_child_bytes=\d+ jnumgo_delta=-?\d+ "
            r"jexpect_parent_bytes=\d+ jexpect_child_bytes=\d+ jexpect_delta=-?\d+ "
            r"jrec_parent_bytes=\d+ jrec_child_bytes=\d+ jrec_delta=-?\d+",
            clif_lines[0]):
        raise ParseLoopError("CLIF line malformed")
    m = re.match(
        r"CLIF json_filter parent_bytes=(\d+) child_bytes=(\d+) delta=(-?\d+) "
        r"jnumgo_parent_bytes=(\d+) jnumgo_child_bytes=(\d+) jnumgo_delta=(-?\d+) "
        r"jexpect_parent_bytes=(\d+) jexpect_child_bytes=(\d+) jexpect_delta=(-?\d+) "
        r"jrec_parent_bytes=(\d+) jrec_child_bytes=(\d+) jrec_delta=(-?\d+)",
        clif_lines[0])
    if int(m.group(2)) - int(m.group(1)) != int(m.group(3)):
        raise ParseLoopError("CLIF delta arithmetic mismatch")
    if int(m.group(5)) - int(m.group(4)) != int(m.group(6)):
        raise ParseLoopError("CLIF jnumgo delta arithmetic mismatch")
    if int(m.group(8)) - int(m.group(7)) != int(m.group(9)):
        raise ParseLoopError("CLIF jexpect delta arithmetic mismatch")
    if int(m.group(11)) - int(m.group(10)) != int(m.group(12)):
        raise ParseLoopError("CLIF jrec delta arithmetic mismatch")
    text_lines = [line for line in lines if line.startswith("TEXT ")]
    if not re.fullmatch(
            r"TEXT json_filter parent_text_bytes=\d+ child_text_bytes=\d+ delta=-?\d+",
            text_lines[0]):
        raise ParseLoopError("TEXT line malformed")
    tm = re.match(
        r"TEXT json_filter parent_text_bytes=(\d+) child_text_bytes=(\d+) delta=(-?\d+)",
        text_lines[0])
    if int(tm.group(2)) - int(tm.group(1)) != int(tm.group(3)):
        raise ParseLoopError("TEXT delta arithmetic mismatch")
    vg_lines = [line for line in lines if line.startswith("VALGRIND ")]
    vg = vg_lines[0]
    if "leak-check=no" not in vg and "leak_check=no" not in vg:
        raise ParseLoopError("valgrind line missing leak-check instrument limit")
    if "leak_cleanliness=not_asserted" not in vg:
        raise ParseLoopError("valgrind line claims leak cleanliness")
    if "status=skip" in vg:
        if "reason=valgrind_not_installed" not in vg:
            raise ParseLoopError("valgrind skip line lacks named reason")
    else:
        if "errors=0 contexts=0" not in vg:
            raise ParseLoopError("valgrind line missing 0 errors from 0 contexts")
    return len(lines)


def main():
    ap = argparse.ArgumentParser(
        description="talma_k50 T-W3 parse-loop lowering capability runner")
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    ap.add_argument("--validate-report", default=None)
    args = ap.parse_args()
    if args.validate_report:
        path = pathlib.Path(args.validate_report)
        try:
            text = path.read_text(encoding="utf-8")
            count = validate_report_text(text)
        except (OSError, ParseLoopError) as exc:
            print(f"K50 T-W3 PARSE-LOOP-LOWERING FAIL: {exc}")
            return 1
        print(f"K50 T-W3 PARSE-LOOP-LOWERING OK: report_valid=yes lines={count}")
        return 0
    root = pathlib.Path(args.root).resolve()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k50-parseloop-"))
    try:
        report = build_report(root, scratch)
        validate_report_text(report)
    except (OSError, ParseLoopError) as exc:
        print(f"K50 T-W3 PARSE-LOOP-LOWERING FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
