#!/usr/bin/env python3
"""Capability runner for the talma_k47 T-W3 literal-match lowering increment.

Builds the talma_k46 parent compiler from tiers/talma_k46/frozen.clif and the
talma_k47 child compiler from current/frozen.clif, compiles json_filter and
scratch probes, checks the emitted CLIF literal-match unroll invariant, checks
the k46 parent old-shape failure, runs semantic edge-case probes for NUL-
terminated literal matches, checks json_filter output parity at
100000/400000/1600000 records, runs a Valgrind child --leak-check=no arm,
builds three scratch fault compilers mutated from current/lib/cmp/emit.talma,
and validates the stable report. Runs under the project compile/run caps,
removes its scratch directory, and prints a deterministic report whose first
line is K47 T-W3 PARSE-LOWERING OK:.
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
PARENT_SEED_REL = "tiers/talma_k46/frozen.clif"
CHILD_SEED_REL = "current/frozen.clif"
CHILD_SRC_REL = "current/src/compiler.talma"
CHILD_LIB_REL = "current/lib"
EMIT_REL = "current/lib/cmp/emit.talma"
WORKLOAD_SRC_REL = "benchmarks/workloads/json_filter/json_filter.talma"
STDLIB_REL = "stdlib/lib"
PARENT_SEED_SIZE = 1439400
PARENT_SEED_SHA = "67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35"
CHILD_SEED_SIZE = 1599409
CHILD_SEED_SHA = "8ee54a4c00caef808a3ab0c74f4e2610a63ef7fe607e3f04ea0a833da5ff7d3b"
EMIT_SHA = "367b7c89bbbfeb7fde653bdd08165995b1d3af6d7473169e3f9f4e9c3dc4ee28"
COMPILER_SRC_SHA = "9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f"
EXPECTED_PARENT_CLIF_BYTES = 30934
EXPECTED_CHILD_CLIF_BYTES = 53486
EXPECTED_PARENT_JEXPECT_BYTES = 764
EXPECTED_CHILD_JEXPECT_BYTES = 5848
EXPECTED_TEXT_DELTA = 2592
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

LONG_LITERAL = "0123456789" * 10

# Mismatch inputs for the 8-byte literal 12345678, one per lane.
MISMATCH_LITERALS = tuple(
    "12345678"[:i] + "X" + "12345678"[i + 1:] for i in range(8)
)

def bytes_decl(name, text):
    return f'(bytes {name} "{text}\\0")'

PROBE_PARTS = [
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
    bytes_decl("lSixteen", "0123456789abcdef"),
    bytes_decl("lLong", LONG_LITERAL),
    bytes_decl("lOneMiss", "B"),
]
for idx, lit in enumerate(MISMATCH_LITERALS):
    PROBE_PARTS.append(bytes_decl(f"m{idx}", lit))
PROBE_PARTS += [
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

# (label, pointer expression, i, literal pointer expression, expected result)
PROBE_CASES = [
    ("empty", "(addrOf lOne)", 0, "(addrOf lEmpty)", 0),
    ("one", "(addrOf lOne)", 0, "(addrOf lOne)", 1),
    ("one_miss", "(addrOf lOneMiss)", 0, "(addrOf lOne)", -1),
    ("seven", "(addrOf lSeven)", 0, "(addrOf lSeven)", 7),
    ("eight", "(addrOf lEight)", 0, "(addrOf lEight)", 8),
    ("nine_at5", "(addrOf lNine)", 5, "(iadd (addrOf lNine) 5)", 9),
    ("sixteen", "(addrOf lSixteen)", 0, "(addrOf lSixteen)", 16),
    ("long", "(addrOf lLong)", 0, "(addrOf lLong)", len(LONG_LITERAL)),
]
for idx in range(8):
    PROBE_CASES.append((f"mismatch_lane{idx}", f"(addrOf m{idx})", 0,
                        "(addrOf lEight)", -1))
PROBE_CASES += [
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
high_bytes = (128, 255, 92, 97, 0)
for off, val in enumerate(high_bytes):
    main_lines.append(f"{indent}(let _ (storeI8 {val} (iadd high {off}))")
    indent += "  "
main_lines.append(indent + "(let highin (malloc 5)")
indent += "  "
for off, val in enumerate((128, 254, 92, 97, 0)):
    main_lines.append(f"{indent}(let _ (storeI8 {val} (iadd highin {off}))")
    indent += "  "
for idx, (name, pexpr, i, lexpr, expected) in enumerate(PROBE_CASES):
    main_lines.append(f'{indent}(let _ (runCase {pexpr} {i} {lexpr})')
    indent += "  "
main_lines.append(indent + "(exit 0)" + ")" * (len(PROBE_CASES) + 12))
main_lines.append(")")
PROBE_PARTS += main_lines
MATCH_PROBE = "\n".join(PROBE_PARTS) + "\n"
EXPECTED_MATCH_OUTPUT = b"".join(
    struct.pack("<q", case[4]) for case in PROBE_CASES
)


class ParseLoweringError(Exception):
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
        raise ParseLoweringError(f"cannot run {cmd[0]}: {exc}") from exc
    _active_proc = proc
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        proc.wait()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        _active_proc = None
    if _timeout_hit:
        raise ParseLoweringError(f"timeout after {timeout}s: {cmd[0]}")
    return proc.returncode


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def build_binary(scratch, root, seed, name):
    asm = root / ASM_REL
    obj = scratch / f"{name}.o"
    binary = scratch / name
    rc = run_capped([asm, seed, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise ParseLoweringError(f"assembler on {seed.name} failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise ParseLoweringError(f"link {name} failed rc={rc}")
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
        raise ParseLoweringError(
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
        raise ParseLoweringError(
            f"{name} run failed rc={rc}: "
            f"{err.read_text(errors='replace')[:200]}"
        )
    return out.read_bytes()


def clif_text(path):
    return path.read_bytes().decode("latin-1")


def extract_function(clif_text, func_name):
    lines = clif_text.splitlines()
    pattern = re.compile(r"^function %.*[%$]" + re.escape(func_name) + r"\(")
    start = None
    for idx, line in enumerate(lines):
        if pattern.match(line):
            start = idx
            break
    if start is None:
        raise ParseLoweringError(f"missing CLIF function {func_name}")
    end = None
    for idx in range(start + 1, len(lines)):
        if lines[idx] == "}":
            end = idx
            break
    if end is None:
        raise ParseLoweringError(f"unterminated CLIF function {func_name}")
    return "\n".join(lines[start:end + 1]) + "\n"


def check_unrolled_match(clif_text, func_name="jExpect"):
    """Return diagnostics; empty when the 16-lane literal-match shape is present."""
    diags = []
    try:
        func = extract_function(clif_text, func_name)
    except ParseLoweringError as exc:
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


def expected_match_output():
    return EXPECTED_MATCH_OUTPUT


def replace_once(text, old, new, label):
    if text.count(old) != 1:
        raise ParseLoweringError(f"{label} mutation anchor count is {text.count(old)}")
    return text.replace(old, new, 1)


def mutate_emit_text(text, name):
    if name == "disabled":
        return replace_once(
            text,
            "                     (k47mExpectLoopInfo body emitParams m np nl)\n",
            "                     0\n",
            "disabled",
        )
    if name == "wrong_exit":
        return replace_once(
            text,
            "            (let (cw2 kc) (cwiIconst cw1 i)\n              (let (cw3 rv) (cwiBinop cw2 (addrOf clIaddSp) ikV kc)",
            "            (let (cw2 kc) (cwiIconst cw1 (isub i 1))\n              (let (cw3 rv) (cwiBinop cw2 (addrOf clIaddSp) ikV kc)",
            "wrong_exit",
        )
    if name == "wrong_stride":
        return replace_once(
            text,
            "    (let (cw2 c16) (cwiIconst cw1 16)",
            "    (let (cw2 c16) (cwiIconst cw1 17)",
            "wrong_stride",
        )
    raise ParseLoweringError(f"unknown fault mutation {name}")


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
        raise ParseLoweringError(f"size {binary.name} failed rc={rc}")
    lines = out.read_text(encoding="utf-8").splitlines()
    if len(lines) < 2:
        raise ParseLoweringError(f"size output for {binary.name} malformed")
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
        raise ParseLoweringError(f"valgrind child compile failed rc={rc}")
    if m.group(1) != "0" or m.group(2) != "0":
        raise ParseLoweringError(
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
        raise ParseLoweringError("parent seed pin differs")
    if len(child_seed_data) != CHILD_SEED_SIZE or sha256_bytes(child_seed_data) != CHILD_SEED_SHA:
        raise ParseLoweringError("child seed pin differs")
    emit_sha = sha256_bytes(emit_path.read_bytes())
    if emit_sha != EMIT_SHA:
        raise ParseLoweringError(f"emit source pin differs: {emit_sha}")
    src_sha = sha256_bytes(src_path.read_bytes())
    if src_sha != COMPILER_SRC_SHA:
        raise ParseLoweringError(f"compiler source pin differs: {src_sha}")

    parent_bin = build_binary(scratch, root, parent_seed, "parent_compiler")
    child_bin = build_binary(scratch, root, child_seed, "child_compiler")

    workload = root / WORKLOAD_SRC_REL
    parent_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, workload, "parent_json")
    child_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, workload, "child_json")
    parent_text = parent_clif.read_text(encoding="utf-8")
    child_text = child_clif.read_text(encoding="utf-8")
    if len(parent_text.encode("utf-8")) != EXPECTED_PARENT_CLIF_BYTES:
        raise ParseLoweringError(
            f"parent json_filter CLIF bytes {len(parent_text.encode('utf-8'))} "
            f"expected {EXPECTED_PARENT_CLIF_BYTES}"
        )
    if len(child_text.encode("utf-8")) != EXPECTED_CHILD_CLIF_BYTES:
        raise ParseLoweringError(
            f"child json_filter CLIF bytes {len(child_text.encode('utf-8'))} "
            f"expected {EXPECTED_CHILD_CLIF_BYTES}"
        )
    parent_jexpect = extract_function(parent_text, "jExpect")
    child_jexpect = extract_function(child_text, "jExpect")
    if len(parent_jexpect.encode("utf-8")) != EXPECTED_PARENT_JEXPECT_BYTES:
        raise ParseLoweringError("parent jExpect CLIF bytes pin differs")
    if len(child_jexpect.encode("utf-8")) != EXPECTED_CHILD_JEXPECT_BYTES:
        raise ParseLoweringError("child jExpect CLIF bytes pin differs")

    inv = check_unrolled_match(child_text, "jExpect")
    if inv:
        raise ParseLoweringError("positive json_filter jExpect invariant failed: " + "; ".join(inv))
    before_diags = check_unrolled_match(parent_text, "jExpect")
    if not before_diags:
        raise ParseLoweringError("parent compiler unexpectedly emitted unrolled jExpect shape")

    parent_exe = build_binary(scratch, root, parent_clif, "parent_json_bin")
    child_exe = build_binary(scratch, root, child_clif, "child_json_bin")
    parent_text_bytes = text_size(scratch, parent_exe, "parent_json")
    child_text_bytes = text_size(scratch, child_exe, "child_json")
    if child_text_bytes - parent_text_bytes != EXPECTED_TEXT_DELTA:
        raise ParseLoweringError(
            f"json_filter .text delta {child_text_bytes - parent_text_bytes} "
            f"expected {EXPECTED_TEXT_DELTA}"
        )
    parity_lines = []
    for size in PARITY_SIZES:
        p_out = run_process_output(scratch, parent_exe, [size], f"parent_json_{size}")
        c_out = run_process_output(scratch, child_exe, [size], f"child_json_{size}")
        if p_out != c_out:
            raise ParseLoweringError(f"json_filter output mismatch parent/child at {size}")
        if c_out != EXPECTED_OUTPUTS[size]:
            raise ParseLoweringError(f"json_filter output differs from expected at {size}")
        parity_lines.append(
            f"PARITY json_filter size={size} cmp=ok "
            f"output={c_out.decode().strip()} "
            f"output_sha256={sha256_bytes(c_out)} output_bytes={len(c_out)}"
        )

    match_src = scratch / "match_probe.talma"
    match_src.write_text(MATCH_PROBE, encoding="utf-8")
    parent_mp_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, match_src, "parent_match")
    child_mp_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, match_src, "child_match")
    mp_inv = check_unrolled_match(clif_text(child_mp_clif), "matchGo")
    if mp_inv:
        raise ParseLoweringError("positive matchGo invariant failed: " + "; ".join(mp_inv))
    parent_mp_diags = check_unrolled_match(clif_text(parent_mp_clif), "matchGo")
    if not parent_mp_diags:
        raise ParseLoweringError("parent compiler unexpectedly emitted unrolled matchGo shape")
    parent_mp_exe = build_binary(scratch, root, parent_mp_clif, "parent_match_bin")
    child_mp_exe = build_binary(scratch, root, child_mp_clif, "child_match_bin")
    p_mp = run_process_output(scratch, parent_mp_exe, [], "parent_match")
    c_mp = run_process_output(scratch, child_mp_exe, [], "child_match")
    exp_mp = expected_match_output()
    if p_mp != c_mp:
        raise ParseLoweringError("match probe parent/child output mismatch")
    if c_mp != exp_mp:
        raise ParseLoweringError("match probe output differs from expected semantics")

    parent_mp_text = clif_text(parent_mp_clif)
    child_mp_text = clif_text(child_mp_clif)
    fallback_inv_child = check_unrolled_match(child_mp_text, "matchFallback")
    if not fallback_inv_child:
        raise ParseLoweringError("fallback guard matchFallback was unexpectedly lowered")
    if extract_function(parent_mp_text, "matchFallback") != extract_function(child_mp_text, "matchFallback"):
        raise ParseLoweringError("fallback probe CLIF changed outside the target shape")

    fault_lines = []
    for name in FAULT_NAMES:
        fault_bin = build_fault_compiler(scratch, root, parent_bin, name)
        diag = ""
        if name == "disabled":
            fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, workload, f"fault_{name}_json")
            diags = check_unrolled_match(fclif.read_text(encoding="utf-8"), "jExpect")
            if not diags:
                raise ParseLoweringError("fault compiler disabled passed positive invariant")
            diag = diags[0]
            if not diag.startswith("jExpect unroll byte loads="):
                raise ParseLoweringError(f"fault disabled diagnostic differs: {diag}")
        else:
            fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, match_src, f"fault_{name}_match")
            ftext = clif_text(fclif)
            fdiags = check_unrolled_match(ftext, "matchGo")
            fexe = build_binary(scratch, root, fclif, f"fault_{name}_match_bin")
            if fdiags:
                diag = fdiags[0]
            else:
                try:
                    fout = run_process_output(scratch, fexe, [], f"fault_{name}_match")
                except ParseLoweringError:
                    diag = "match_probe_run_failed"
                else:
                    if fout == exp_mp:
                        raise ParseLoweringError(f"fault compiler {name} passed match probe")
                    diag = "match_probe_output_mismatch"
        fault_lines.append(
            f"FAULT_COMPILER name={name} result=failed-as-expected diagnostic={diag}"
        )

    vg_line = valgrind_arm(scratch, root, child_bin, match_src)

    lines = [
        "K47 T-W3 PARSE-LOWERING OK: tier=talma_k47 experiment=T-W3 parent=talma_k46",
        f"SOURCE parent_seed_size={PARENT_SEED_SIZE} parent_seed_sha256={PARENT_SEED_SHA} "
        f"child_seed_size={CHILD_SEED_SIZE} child_seed_sha256={CHILD_SEED_SHA} "
        f"emit_sha256={EMIT_SHA} compiler_source_sha256={COMPILER_SRC_SHA}",
        f"CLIF json_filter parent_bytes={EXPECTED_PARENT_CLIF_BYTES} "
        f"child_bytes={EXPECTED_CHILD_CLIF_BYTES} "
        f"delta={EXPECTED_CHILD_CLIF_BYTES - EXPECTED_PARENT_CLIF_BYTES} "
        f"jexpect_parent_bytes={EXPECTED_PARENT_JEXPECT_BYTES} "
        f"jexpect_child_bytes={EXPECTED_CHILD_JEXPECT_BYTES} "
        f"jexpect_delta={EXPECTED_CHILD_JEXPECT_BYTES - EXPECTED_PARENT_JEXPECT_BYTES}",
        f"TEXT json_filter parent_text_bytes={parent_text_bytes} "
        f"child_text_bytes={child_text_bytes} "
        f"delta={child_text_bytes - parent_text_bytes}",
        "POSITIVE jExpect invariant=ok unroll=16 byte_loads=32 word_loads=0 exits=16",
        f"BEFORE parent=old_shape result=failed-as-expected diagnostic={before_diags[0]}",
        *parity_lines,
        "MATCH_PROBE cases=21 cmp=ok expected=ok empty=ok one=ok seven=ok "
        "eight=ok nine=ok sixteen=ok long=ok mismatch_lanes=8 alias=3 "
        "highbit=2 terminator=ok",
        "GUARD fallback_shape=unchanged cmp=ok matchFallback=old_shape",
        *fault_lines,
        vg_line,
        "INSTRUMENT_LIMITS output_compare=process-stdout-exact "
        "text_size=size-command,host-cc,single-host-session "
        "valgrind=leak-check-no,cannot-assert-leak-cleanliness "
        "no_timing_threshold=yes",
    ]
    return "\n".join(lines) + "\n"


REQUIRED_TOKENS = (
    "K47 T-W3 PARSE-LOWERING OK: tier=talma_k47 experiment=T-W3",
    "POSITIVE jExpect invariant=ok unroll=16 byte_loads=32 word_loads=0 exits=16",
    "BEFORE parent=old_shape result=failed-as-expected diagnostic=jExpect unroll byte loads=2 expected 32",
    "MATCH_PROBE cases=21 cmp=ok expected=ok empty=ok one=ok seven=ok eight=ok nine=ok sixteen=ok long=ok mismatch_lanes=8 alias=3 highbit=2 terminator=ok",
    "GUARD fallback_shape=unchanged cmp=ok matchFallback=old_shape",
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
    f"jexpect_parent_bytes={EXPECTED_PARENT_JEXPECT_BYTES}",
    f"jexpect_child_bytes={EXPECTED_CHILD_JEXPECT_BYTES}",
)


def validate_report_text(text):
    if not text:
        raise ParseLoweringError("report is empty")
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K47 T-W3 PARSE-LOWERING OK: tier=talma_k47 experiment=T-W3"):
        raise ParseLoweringError("first line is not the K47 T-W3 PARSE-LOWERING OK header")
    counts = {
        "SOURCE ": 1,
        "CLIF ": 1,
        "TEXT ": 1,
        "POSITIVE ": 1,
        "BEFORE ": 1,
        "PARITY ": 3,
        "MATCH_PROBE ": 1,
        "GUARD ": 1,
        "FAULT_COMPILER ": 3,
        "VALGRIND ": 1,
        "INSTRUMENT_LIMITS ": 1,
    }
    for prefix, expected in counts.items():
        got = sum(1 for line in lines if line.startswith(prefix))
        if got != expected:
            raise ParseLoweringError(f"{prefix.strip()} line count is {got} expected {expected}")
    for token in REQUIRED_TOKENS:
        if not any(token in line for line in lines):
            raise ParseLoweringError(f"report missing token: {token}")
    clif_lines = [line for line in lines if line.startswith("CLIF ")]
    if not re.fullmatch(
            r"CLIF json_filter parent_bytes=\d+ child_bytes=\d+ delta=-?\d+ "
            r"jexpect_parent_bytes=\d+ jexpect_child_bytes=\d+ jexpect_delta=-?\d+",
            clif_lines[0]):
        raise ParseLoweringError("CLIF line malformed")
    m = re.match(
        r"CLIF json_filter parent_bytes=(\d+) child_bytes=(\d+) delta=(-?\d+) "
        r"jexpect_parent_bytes=(\d+) jexpect_child_bytes=(\d+) jexpect_delta=(-?\d+)",
        clif_lines[0])
    if int(m.group(2)) - int(m.group(1)) != int(m.group(3)):
        raise ParseLoweringError("CLIF delta arithmetic mismatch")
    if int(m.group(5)) - int(m.group(4)) != int(m.group(6)):
        raise ParseLoweringError("CLIF jexpect delta arithmetic mismatch")
    text_lines = [line for line in lines if line.startswith("TEXT ")]
    if not re.fullmatch(
            r"TEXT json_filter parent_text_bytes=\d+ child_text_bytes=\d+ delta=-?\d+",
            text_lines[0]):
        raise ParseLoweringError("TEXT line malformed")
    tm = re.match(
        r"TEXT json_filter parent_text_bytes=(\d+) child_text_bytes=(\d+) delta=(-?\d+)",
        text_lines[0])
    if int(tm.group(2)) - int(tm.group(1)) != int(tm.group(3)):
        raise ParseLoweringError("TEXT delta arithmetic mismatch")
    vg_lines = [line for line in lines if line.startswith("VALGRIND ")]
    vg = vg_lines[0]
    if "leak-check=no" not in vg and "leak_check=no" not in vg:
        raise ParseLoweringError("valgrind line missing leak-check instrument limit")
    if "leak_cleanliness=not_asserted" not in vg:
        raise ParseLoweringError("valgrind line claims leak cleanliness")
    if "status=skip" in vg:
        if "reason=valgrind_not_installed" not in vg:
            raise ParseLoweringError("valgrind skip line lacks named reason")
    else:
        if "errors=0 contexts=0" not in vg:
            raise ParseLoweringError("valgrind line missing 0 errors from 0 contexts")
    return len(lines)


def main():
    ap = argparse.ArgumentParser(
        description="talma_k47 T-W3 literal-match lowering capability runner")
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    ap.add_argument("--validate-report", default=None)
    args = ap.parse_args()
    if args.validate_report:
        path = pathlib.Path(args.validate_report)
        try:
            text = path.read_text(encoding="utf-8")
            count = validate_report_text(text)
        except (OSError, ParseLoweringError) as exc:
            print(f"K47 T-W3 PARSE-LOWERING FAIL: {exc}")
            return 1
        print(f"K47 T-W3 PARSE-LOWERING OK: report_valid=yes lines={count}")
        return 0
    root = pathlib.Path(args.root).resolve()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k47-parse-"))
    try:
        report = build_report(root, scratch)
        validate_report_text(report)
    except (OSError, ParseLoweringError) as exc:
        print(f"K47 T-W3 PARSE-LOWERING FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
