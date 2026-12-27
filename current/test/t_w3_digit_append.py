#!/usr/bin/env python3
"""Capability runner for the talma_k46 T-W3 digit/append lowering increment.

Builds the talma_k45 parent compiler from tiers/talma_k45/frozen.clif and the
talma_k46 child compiler from current/frozen.clif, compiles json_filter and
scratch probes, checks the emitted CLIF append-copy unroll invariant, checks
the k45 parent old-shape failure, runs semantic edge-case probes for digit
conversion and NUL-terminated append copies, checks json_filter output parity
at 100000/400000/1600000 records, runs a Valgrind child --leak-check=no arm,
builds three scratch fault compilers mutated from current/lib/cmp/emit.talma,
and validates the stable report. Runs under the project compile/run caps,
removes its scratch directory, and prints a deterministic report whose first
line is K46 T-W3 DIGIT-APPEND OK:.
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
PARENT_SEED_REL = "tiers/talma_k45/frozen.clif"
CHILD_SEED_REL = "current/frozen.clif"
CHILD_SRC_REL = "current/src/compiler.talma"
CHILD_LIB_REL = "current/lib"
EMIT_REL = "current/lib/cmp/emit.talma"
WORKLOAD_SRC_REL = "benchmarks/workloads/json_filter/json_filter.talma"
STDLIB_REL = "stdlib/lib"
PARENT_SEED_SIZE = 1408892
PARENT_SEED_SHA = "6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70"
CHILD_SEED_SIZE = 1560078
CHILD_SEED_SHA = "13d35ae31ef8d825c044f9e90c9df486d28fa473f77198cbee9948629a833372"
EMIT_SHA = "bb8c142d321eb94141341a03b7cd043d0153870d3aa4aa5850f2f4dbb0fe6ed6"
COMPILER_SRC_SHA = "9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f"
EXPECTED_PARENT_CLIF_BYTES = 29379
EXPECTED_CHILD_CLIF_BYTES = 38712
EXPECTED_PARENT_APPSTR_BYTES = 631
EXPECTED_CHILD_APPSTR_BYTES = 4087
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

APPEND_PROBE = r'''(extern "malloc" ((size i64)) ptr)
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

(defn main ((argc i32) (argv ptr)) i32
  (let dst (malloc 200)
    (let _ (runCase dst (addrOf sEmpty) 0)
      (let _ (runCase dst (addrOf sOne) 0)
        (let _ (runCase dst (addrOf sOne) 3)
          (let _ (runCase dst (addrOf sTwo) 1)
            (let _ (runCase dst (addrOf sSeven) 0)
              (let _ (runCase dst (addrOf sEight) 0)
                (let _ (runCase dst (addrOf sNine) 5)
                  (let _ (runCase dst (addrOf sSixteen) 0)
                    (let _ (runCase dst (addrOf sEsc) 2)
                      (let _ (runCase dst (addrOf sLong) 0)
                        (let hi (malloc 16)
                          (let _ (storeI8 128 hi)
                            (let _ (storeI8 255 (iadd hi 1))
                              (let _ (storeI8 92 (iadd hi 2))
                                (let _ (storeI8 97 (iadd hi 3))
                                  (let _ (storeI8 0 (iadd hi 4))
                                    (let _ (runCase dst hi 0)
                                      (let alias (malloc 200)
                                        (let _ (aliasCase alias)
                                          (let _ (free alias)
                                            (let _ (free hi)
                                              (let _ (free dst)
                                                (exit 0)))))))))))))))))))))))))

(bytes copyFallbackSink "x\0")

(defn copyFallback ((p ptr) (at i64) (s ptr)) i64
  (let b (loadI8 s)
    (if (icmpEq b 0) at
      (let _ (storeI8 b (iadd p at))
        (copyFallback p (iadd at 2) (iadd s 1))))))

(defn fallbackMain ((argc i32) (argv ptr)) i32
  (let _ (copyFallback (addrOf copyFallbackSink) 0 (addrOf copyFallbackSink))
    0))
'''

DIGIT_PROBE = '''(extern "malloc" ((size i64)) ptr)
(extern "free" ((p ptr)) ptr)
(extern "write" ((fd i32) (buf ptr) (n i64)) i64)
(extern "exit" ((code i32)) noreturn)

(defn digGo ((n i64) (p ptr) (i i64)) i64
  (if (icmpEq n 0) i
    (let _ (storeI8 (iadd 48 (irem n 10)) (iadd p i))
      (digGo (idiv n 10) p (iadd i 1)))))

(defn revRange ((p ptr) (i i64) (j i64)) i64
  (if (icmpGe i j) 0
    (let a (loadI8 (iadd p i))
      (let b (loadI8 (iadd p j))
        (let _ (storeI8 b (iadd p i))
          (let _ (storeI8 a (iadd p j))
            (revRange p (iadd i 1) (isub j 1))))))))

(defn appNum ((p ptr) (at i64) (n i64)) i64
  (if (icmpEq n 0)
      (let _ (storeI8 48 (iadd p at)) (iadd at 1))
      (let e (digGo n p at)
        (let _ (revRange p at (isub e 1))
          e))))

(defn runNum ((p ptr) (n i64)) i64
  (let k (appNum p 0 n)
    (let _ (storeI8 124 (iadd p k))
      (write 1 p (iadd k 1)))))

(defn main ((argc i32) (argv ptr)) i32
  (let p (malloc 64)
    (let _ (runNum p 0)
      (let _ (runNum p 1)
        (let _ (runNum p 9)
          (let _ (runNum p 10)
            (let _ (runNum p 99)
              (let _ (runNum p 100)
                (let _ (runNum p 12345)
                  (let _ (runNum p 99999)
                    (let _ (runNum p -1)
                      (let _ (runNum p -9)
                        (let _ (runNum p -10)
                          (let _ (runNum p -12345)
                            (let _ (runNum p -9223372036854775808)
                              (let _ (runNum p 9223372036854775807)
                                (let _ (free p)
                                  (exit 0))))))))))))))))))
'''

APPEND_CASES = (
    ("empty", b"", 0),
    ("one", b"A", 0),
    ("one_at3", b"A", 3),
    ("two_at1", b"BC", 1),
    ("seven", b"1234567", 0),
    ("eight", b"12345678", 0),
    ("nine_at5", b"123456789", 5),
    ("sixteen", b"0123456789abcdef", 0),
    ("escape", b'a\\b"c', 2),
    ("long", APPEND_LONG.encode(), 0),
    ("highbyte", b"\x80\xff\\a", 0),
)


class AppendError(Exception):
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
        raise AppendError(f"cannot run {cmd[0]}: {exc}") from exc
    _active_proc = proc
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        proc.wait()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        _active_proc = None
    if _timeout_hit:
        raise AppendError(f"timeout after {timeout}s: {cmd[0]}")
    return proc.returncode


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def build_binary(scratch, root, seed, name):
    asm = root / ASM_REL
    obj = scratch / f"{name}.o"
    binary = scratch / name
    rc = run_capped([asm, seed, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise AppendError(f"assembler on {seed.name} failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise AppendError(f"link {name} failed rc={rc}")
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
        raise AppendError(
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
        raise AppendError(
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
        raise AppendError(f"missing CLIF function {func_name}")
    end = None
    for idx in range(start + 1, len(lines)):
        if lines[idx] == "}":
            end = idx
            break
    if end is None:
        raise AppendError(f"unterminated CLIF function {func_name}")
    return "\n".join(lines[start:end + 1]) + "\n"


def check_unrolled_append(clif_text, func_name="copyGo", lanes=16):
    """Return diagnostics; empty when the 16-lane unroll shape is present."""
    diags = []
    try:
        func = extract_function(clif_text, func_name)
    except AppendError as exc:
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
            f"{func_name} store lanes={len(stores)} offsets={store_offsets} expected {lanes} at 0..{lanes - 1}"
        )
    returns = re.findall(r"\breturn v\d+\b", func)
    if len(returns) != lanes:
        diags.append(f"{func_name} exit returns={len(returns)} expected {lanes}")
    blocks = len(re.findall(r"^block\d+", func, re.M))
    if blocks != 2 * lanes + 2:
        diags.append(f"{func_name} block count={blocks} expected {2 * lanes + 2}")
    if f"iconst.i64 {lanes}" not in func:
        diags.append(f"{func_name} missing stride constant {lanes}")
    if not re.search(r"jump block1\(v\d+, v\d+, v\d+\)", func):
        diags.append(f"{func_name} missing three-argument loop back edge")
    return diags


def expected_append_output():
    out = bytearray()
    for name, src, at in APPEND_CASES:
        dst = bytearray([0xAA] * 200)
        k = 0
        while k < len(src):
            dst[at + k] = src[k]
            k += 1
        ret = at + k
        out.extend(struct.pack("<q", ret))
        out.extend(dst)
    # Alias case: same allocation, source at offset 16, dest at 0.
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


def replace_once(text, old, new, label):
    if text.count(old) != 1:
        raise AppendError(f"{label} mutation anchor count is {text.count(old)}")
    return text.replace(old, new, 1)


def mutate_emit_text(text, name):
    if name == "disabled":
        return replace_once(
            text,
            "      (k46AppendWithParams body params enp enl)\n      0))",
            "      0\n      0))",
            "disabled",
        )
    if name == "wrong_exit":
        return replace_once(
            text,
            "            (let (cw2 kc) (cwiIconst cw1 i)\n              (let (cw3 rv) (cwiBinop cw2 (addrOf clIaddSp) atV kc)",
            "            (let (cw2 kc) (cwiIconst cw1 (isub i 1))\n              (let (cw3 rv) (cwiBinop cw2 (addrOf clIaddSp) atV kc)",
            "wrong_exit",
        )
    if name == "wrong_stride":
        return replace_once(
            text,
            "          (let (cw3 cK) (cwiIconst cw2 K)",
            "          (let (cw3 cK) (cwiIconst cw2 (isub K 1))",
            "wrong_stride",
        )
    raise AppendError(f"unknown fault mutation {name}")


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
        raise AppendError(f"size {binary.name} failed rc={rc}")
    lines = out.read_text(encoding="utf-8").splitlines()
    if len(lines) < 2:
        raise AppendError(f"size output for {binary.name} malformed")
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
        raise AppendError(f"valgrind child compile failed rc={rc}")
    if m.group(1) != "0" or m.group(2) != "0":
        raise AppendError(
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
        raise AppendError("parent seed pin differs")
    if len(child_seed_data) != CHILD_SEED_SIZE or sha256_bytes(child_seed_data) != CHILD_SEED_SHA:
        raise AppendError("child seed pin differs")
    emit_sha = sha256_bytes(emit_path.read_bytes())
    if emit_sha != EMIT_SHA:
        raise AppendError(f"emit source pin differs: {emit_sha}")
    src_sha = sha256_bytes(src_path.read_bytes())
    if src_sha != COMPILER_SRC_SHA:
        raise AppendError(f"compiler source pin differs: {src_sha}")

    parent_bin = build_binary(scratch, root, parent_seed, "parent_compiler")
    child_bin = build_binary(scratch, root, child_seed, "child_compiler")

    workload = root / WORKLOAD_SRC_REL
    parent_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, workload, "parent_json")
    child_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, workload, "child_json")
    parent_text = parent_clif.read_text(encoding="utf-8")
    child_text = child_clif.read_text(encoding="utf-8")
    if len(parent_text.encode("utf-8")) != EXPECTED_PARENT_CLIF_BYTES:
        raise AppendError(
            f"parent json_filter CLIF bytes {len(parent_text.encode('utf-8'))} "
            f"expected {EXPECTED_PARENT_CLIF_BYTES}"
        )
    if len(child_text.encode("utf-8")) != EXPECTED_CHILD_CLIF_BYTES:
        raise AppendError(
            f"child json_filter CLIF bytes {len(child_text.encode('utf-8'))} "
            f"expected {EXPECTED_CHILD_CLIF_BYTES}"
        )
    parent_appstr = extract_function(parent_text, "appStr")
    child_appstr = extract_function(child_text, "appStr")
    if len(parent_appstr.encode("utf-8")) != EXPECTED_PARENT_APPSTR_BYTES:
        raise AppendError("parent appStr CLIF bytes pin differs")
    if len(child_appstr.encode("utf-8")) != EXPECTED_CHILD_APPSTR_BYTES:
        raise AppendError("child appStr CLIF bytes pin differs")

    inv = check_unrolled_append(child_text, "appStr")
    if inv:
        raise AppendError("positive json_filter appStr invariant failed: " + "; ".join(inv))
    before_diags = check_unrolled_append(parent_text, "appStr")
    if not before_diags:
        raise AppendError("parent compiler unexpectedly emitted unrolled appStr shape")

    parent_exe = build_binary(scratch, root, parent_clif, "parent_json_bin")
    child_exe = build_binary(scratch, root, child_clif, "child_json_bin")
    parent_text_bytes = text_size(scratch, parent_exe, "parent_json")
    child_text_bytes = text_size(scratch, child_exe, "child_json")
    parity_lines = []
    for size in PARITY_SIZES:
        p_out = run_process_output(scratch, parent_exe, [size], f"parent_json_{size}")
        c_out = run_process_output(scratch, child_exe, [size], f"child_json_{size}")
        if p_out != c_out:
            raise AppendError(f"json_filter output mismatch parent/child at {size}")
        if c_out != EXPECTED_OUTPUTS[size]:
            raise AppendError(f"json_filter output differs from expected at {size}")
        parity_lines.append(
            f"PARITY json_filter size={size} cmp=ok "
            f"output={c_out.decode().strip()} "
            f"output_sha256={sha256_bytes(c_out)} output_bytes={len(c_out)}"
        )

    append_src = scratch / "append_probe.talma"
    append_src.write_text(APPEND_PROBE, encoding="utf-8")
    parent_ap_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, append_src, "parent_append")
    child_ap_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, append_src, "child_append")
    ap_inv = check_unrolled_append(child_ap_clif.read_text(encoding="utf-8"), "copyGo")
    if ap_inv:
        raise AppendError("positive copyGo invariant failed: " + "; ".join(ap_inv))
    parent_ap_exe = build_binary(scratch, root, parent_ap_clif, "parent_append_bin")
    child_ap_exe = build_binary(scratch, root, child_ap_clif, "child_append_bin")
    p_ap = run_process_output(scratch, parent_ap_exe, [], "parent_append")
    c_ap = run_process_output(scratch, child_ap_exe, [], "child_append")
    exp_ap = expected_append_output()
    if p_ap != c_ap:
        raise AppendError("append probe parent/child output mismatch")
    if c_ap != exp_ap:
        raise AppendError("append probe output differs from expected semantics")
    parent_ap_text = parent_ap_clif.read_text(encoding="utf-8")
    child_ap_text = child_ap_clif.read_text(encoding="utf-8")
    fallback_inv_child = check_unrolled_append(child_ap_text, "copyFallback")
    if not fallback_inv_child:
        raise AppendError("fallback guard copyFallback was unexpectedly lowered")
    if extract_function(parent_ap_text, "copyFallback") != extract_function(child_ap_text, "copyFallback"):
        raise AppendError("fallback probe CLIF changed outside the target shape")

    digit_src = scratch / "digit_probe.talma"
    digit_src.write_text(DIGIT_PROBE, encoding="utf-8")
    parent_dg_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, digit_src, "parent_digit")
    child_dg_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, digit_src, "child_digit")
    parent_dg_exe = build_binary(scratch, root, parent_dg_clif, "parent_digit_bin")
    child_dg_exe = build_binary(scratch, root, child_dg_clif, "child_digit_bin")
    p_dg = run_process_output(scratch, parent_dg_exe, [], "parent_digit")
    c_dg = run_process_output(scratch, child_dg_exe, [], "child_digit")
    if p_dg != c_dg:
        raise AppendError("digit probe parent/child output mismatch")
    parts = c_dg.split(b"|")
    if len(parts) != 15 or parts[-1] != b"":
        raise AppendError(f"digit probe segment count differs: {len(parts)}")
    segs = parts[:-1]
    expected_prefix = [b"0", b"1", b"9", b"10", b"99", b"100", b"12345", b"99999"]
    if segs[:8] != expected_prefix:
        raise AppendError(f"digit probe nonnegative segments differ: {segs[:8]!r}")
    if segs[13] != b"9223372036854775807":
        raise AppendError("digit probe INT64_MAX segment differs")
    if len(segs[12]) != 19:
        raise AppendError(f"digit probe INT64_MIN segment length={len(segs[12])} expected 19")
    if not all(len(segs[i]) > 0 for i in range(8, 13)):
        raise AppendError("digit probe negative segment empty")

    fault_lines = []
    for name in FAULT_NAMES:
        fault_bin = build_fault_compiler(scratch, root, parent_bin, name)
        diag = ""
        if name == "disabled":
            fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, workload, f"fault_{name}_json")
            diags = check_unrolled_append(fclif.read_text(encoding="utf-8"), "appStr")
            if not diags:
                raise AppendError("fault compiler disabled passed positive invariant")
            diag = diags[0]
            if not diag.startswith("appStr unroll lane loads="):
                raise AppendError(f"fault disabled diagnostic differs: {diag}")
        else:
            fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, append_src, f"fault_{name}_append")
            ftext = fclif.read_text(encoding="utf-8")
            fdiags = check_unrolled_append(ftext, "copyGo")
            fexe = build_binary(scratch, root, fclif, f"fault_{name}_append_bin")
            if fdiags:
                diag = fdiags[0]
            else:
                try:
                    fout = run_process_output(scratch, fexe, [], f"fault_{name}_append")
                except AppendError:
                    diag = "append_probe_run_failed"
                else:
                    if fout == exp_ap:
                        raise AppendError(f"fault compiler {name} passed append probe")
                    diag = "append_probe_output_mismatch"
        fault_lines.append(
            f"FAULT_COMPILER name={name} result=failed-as-expected diagnostic={diag}"
        )

    vg_line = valgrind_arm(scratch, root, child_bin, append_src)

    lines = [
        "K46 T-W3 DIGIT-APPEND OK: tier=talma_k46 experiment=T-W3 parent=talma_k45",
        f"SOURCE parent_seed_size={PARENT_SEED_SIZE} parent_seed_sha256={PARENT_SEED_SHA} "
        f"child_seed_size={CHILD_SEED_SIZE} child_seed_sha256={CHILD_SEED_SHA} "
        f"emit_sha256={EMIT_SHA} compiler_source_sha256={COMPILER_SRC_SHA}",
        f"CLIF json_filter parent_bytes={EXPECTED_PARENT_CLIF_BYTES} "
        f"child_bytes={EXPECTED_CHILD_CLIF_BYTES} "
        f"delta={EXPECTED_CHILD_CLIF_BYTES - EXPECTED_PARENT_CLIF_BYTES} "
        f"appstr_parent_bytes={EXPECTED_PARENT_APPSTR_BYTES} "
        f"appstr_child_bytes={EXPECTED_CHILD_APPSTR_BYTES} "
        f"appstr_delta={EXPECTED_CHILD_APPSTR_BYTES - EXPECTED_PARENT_APPSTR_BYTES}",
        f"TEXT json_filter parent_text_bytes={parent_text_bytes} "
        f"child_text_bytes={child_text_bytes} "
        f"delta={child_text_bytes - parent_text_bytes}",
        "POSITIVE appStr invariant=ok unroll=16 byte_loads=16 word_loads=0 exits=16",
        f"BEFORE parent=old_shape result=failed-as-expected diagnostic={before_diags[0]}",
        *parity_lines,
        "APPEND_PROBE cases=12 cmp=ok expected=ok empty=ok one=ok seven=ok "
        "eight=ok nine=ok sixteen=ok escape=ok long=ok highbyte=ok alias=ok",
        "DIGIT_PROBE cases=14 cmp=ok n0=ok negative=ok int64min=ok int64max=ok "
        "single=ok multi=ok maxlen=ok",
        "GUARD fallback_shape=unchanged cmp=ok copyFallback=old_shape",
        *fault_lines,
        vg_line,
        "INSTRUMENT_LIMITS output_compare=process-stdout-exact "
        "text_size=size-command,host-cc,single-host-session "
        "valgrind=leak-check-no,cannot-assert-leak-cleanliness "
        "no_timing_threshold=yes",
    ]
    return "\n".join(lines) + "\n"


REQUIRED_TOKENS = (
    "K46 T-W3 DIGIT-APPEND OK: tier=talma_k46 experiment=T-W3",
    "POSITIVE appStr invariant=ok unroll=16 byte_loads=16 word_loads=0 exits=16",
    "BEFORE parent=old_shape result=failed-as-expected diagnostic=appStr unroll lane loads=1 expected 16",
    "APPEND_PROBE cases=12 cmp=ok expected=ok empty=ok one=ok seven=ok eight=ok nine=ok sixteen=ok escape=ok long=ok highbyte=ok alias=ok",
    "DIGIT_PROBE cases=14 cmp=ok n0=ok negative=ok int64min=ok int64max=ok single=ok multi=ok maxlen=ok",
    "GUARD fallback_shape=unchanged cmp=ok copyFallback=old_shape",
    "FAULT_COMPILER name=disabled result=failed-as-expected",
    "FAULT_COMPILER name=wrong_exit result=failed-as-expected",
    "FAULT_COMPILER name=wrong_stride result=failed-as-expected",
    "PARITY json_filter size=100000 cmp=ok output=9100 8082",
    "PARITY json_filter size=400000 cmp=ok output=36400 16383",
    "PARITY json_filter size=1600000 cmp=ok output=145600 39028",
    f"parent_seed_size={PARENT_SEED_SIZE}",
    f"parent_seed_sha256={PARENT_SEED_SHA}",
    f"child_seed_size={CHILD_SEED_SIZE}",
    f"child_seed_sha256={CHILD_SEED_SHA}",
    f"emit_sha256={EMIT_SHA}",
    f"compiler_source_sha256={COMPILER_SRC_SHA}",
    f"parent_bytes={EXPECTED_PARENT_CLIF_BYTES}",
    f"child_bytes={EXPECTED_CHILD_CLIF_BYTES}",
    f"appstr_parent_bytes={EXPECTED_PARENT_APPSTR_BYTES}",
    f"appstr_child_bytes={EXPECTED_CHILD_APPSTR_BYTES}",
)


def validate_report_text(text):
    if not text:
        raise AppendError("report is empty")
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K46 T-W3 DIGIT-APPEND OK: tier=talma_k46 experiment=T-W3"):
        raise AppendError("first line is not the K46 T-W3 DIGIT-APPEND OK header")
    counts = {
        "SOURCE ": 1,
        "CLIF ": 1,
        "TEXT ": 1,
        "POSITIVE ": 1,
        "BEFORE ": 1,
        "PARITY ": 3,
        "APPEND_PROBE ": 1,
        "DIGIT_PROBE ": 1,
        "GUARD ": 1,
        "FAULT_COMPILER ": 3,
        "VALGRIND ": 1,
        "INSTRUMENT_LIMITS ": 1,
    }
    for prefix, expected in counts.items():
        got = sum(1 for line in lines if line.startswith(prefix))
        if got != expected:
            raise AppendError(f"{prefix.strip()} line count is {got} expected {expected}")
    for token in REQUIRED_TOKENS:
        if not any(token in line for line in lines):
            raise AppendError(f"report missing token: {token}")
    clif_lines = [line for line in lines if line.startswith("CLIF ")]
    if not re.fullmatch(
            r"CLIF json_filter parent_bytes=\d+ child_bytes=\d+ delta=-?\d+ "
            r"appstr_parent_bytes=\d+ appstr_child_bytes=\d+ appstr_delta=-?\d+",
            clif_lines[0]):
        raise AppendError("CLIF line malformed")
    m = re.match(
        r"CLIF json_filter parent_bytes=(\d+) child_bytes=(\d+) delta=(-?\d+) "
        r"appstr_parent_bytes=(\d+) appstr_child_bytes=(\d+) appstr_delta=(-?\d+)",
        clif_lines[0])
    if int(m.group(2)) - int(m.group(1)) != int(m.group(3)):
        raise AppendError("CLIF delta arithmetic mismatch")
    if int(m.group(5)) - int(m.group(4)) != int(m.group(6)):
        raise AppendError("CLIF appstr delta arithmetic mismatch")
    text_lines = [line for line in lines if line.startswith("TEXT ")]
    if not re.fullmatch(
            r"TEXT json_filter parent_text_bytes=\d+ child_text_bytes=\d+ delta=-?\d+",
            text_lines[0]):
        raise AppendError("TEXT line malformed")
    tm = re.match(
        r"TEXT json_filter parent_text_bytes=(\d+) child_text_bytes=(\d+) delta=(-?\d+)",
        text_lines[0])
    if int(tm.group(2)) - int(tm.group(1)) != int(tm.group(3)):
        raise AppendError("TEXT delta arithmetic mismatch")
    vg_lines = [line for line in lines if line.startswith("VALGRIND ")]
    vg = vg_lines[0]
    if "leak-check=no" not in vg and "leak_check=no" not in vg:
        raise AppendError("valgrind line missing leak-check instrument limit")
    if "leak_cleanliness=not_asserted" not in vg:
        raise AppendError("valgrind line claims leak cleanliness")
    if "status=skip" in vg:
        if "reason=valgrind_not_installed" not in vg:
            raise AppendError("valgrind skip line lacks named reason")
    else:
        if "errors=0 contexts=0" not in vg:
            raise AppendError("valgrind line missing 0 errors from 0 contexts")
    return len(lines)


def main():
    ap = argparse.ArgumentParser(
        description="talma_k46 T-W3 digit/append lowering capability runner")
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    ap.add_argument("--validate-report", default=None)
    args = ap.parse_args()
    if args.validate_report:
        path = pathlib.Path(args.validate_report)
        try:
            text = path.read_text(encoding="utf-8")
            count = validate_report_text(text)
        except (OSError, AppendError) as exc:
            print(f"K46 T-W3 DIGIT-APPEND FAIL: {exc}")
            return 1
        print(f"K46 T-W3 DIGIT-APPEND OK: report_valid=yes lines={count}")
        return 0
    root = pathlib.Path(args.root).resolve()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k46-append-"))
    try:
        report = build_report(root, scratch)
        validate_report_text(report)
    except (OSError, AppendError) as exc:
        print(f"K46 T-W3 DIGIT-APPEND FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
