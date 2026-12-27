#!/usr/bin/env python3
"""Capability runner for the talma_k44 L2 byte-induction fill peephole.

Builds the k43 parent compiler from tiers/talma_k43/frozen.clif and the k44
child compiler from current/frozen.clif, compiles literal_search and scratch
probes, checks the emitted CLIF fill-loop invariants, output parity at
16000000/64000000/256000000 bytes, the full-width masked-value guard, four
scratch fault compilers mutated from current/lib/cmp/emit.talma, a child
Valgrind --leak-check=no arm, and report validation/fire-on-fault arms.
Runs under the project compile/run caps, removes its scratch directory, and
prints a deterministic report whose first line is K44 BYTE-INDUCTION OK:.
"""

import argparse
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
PARENT_SEED_REL = "tiers/talma_k43/frozen.clif"
CHILD_SEED_REL = "current/frozen.clif"
CHILD_SRC_REL = "current/src/compiler.talma"
CHILD_LIB_REL = "current/lib"
EMIT_REL = "current/lib/cmp/emit.talma"
WORKLOAD_SEED_ARG = "benchmarks/workloads/literal_search/literal_search.talma"
STDLIB_REL = "stdlib/lib"
PARENT_SEED_SIZE = 1370177
PARENT_SEED_SHA = "a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef"
CHILD_SEED_SIZE = 1408892
CHILD_SEED_SHA = "6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70"
EMIT_SHA = "1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc"
COMPILER_SRC_SHA = "9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f"
EXPECTED_PARENT_CLIF_BYTES = 21193
EXPECTED_CHILD_CLIF_BYTES = 21211
EXPECTED_TEXT_DELTA = -8
PARITY_SIZES = (16000000, 64000000, 256000000)
CAP_COMPILE_AS = 4_000_000_000
CAP_RUN_AS = 32_000_000_000
TIME_CAP = 60
FAULT_NAMES = (
    "band_retained",
    "c2_masked_accumulator",
    "constant_entry_index",
    "full_width_band_removed",
)

NONZERO_PROBE = """(extern "malloc" ((size i64)) ptr)
(extern "write" ((fd i32) (buf ptr) (n i64)) i64)
(extern "free" ((p ptr)) ptr)
(extern "exit" ((code i32)) noreturn)

(defn fillGo ((buf ptr) (n i64) (i i64)) i64
  (if (icmpGe i n) 0
    (let b (iand (iadd (imul i 37) 11) 255)
      (let _ (storeI8 b (iadd buf i))
        (fillGo buf n (iadd i 1))))))

(defn main ((argc i32) (argv ptr)) i32
  (let buf (malloc 64)
    (let _ (fillGo buf 64 5)
      (let _ (write 1 (iadd buf 5) 59)
        (let _ (free buf)
          (exit 0))))))
"""

FULL_WIDTH_PROBE = """(extern "malloc" ((size i64)) ptr)
(extern "write" ((fd i32) (buf ptr) (n i64)) i64)
(extern "free" ((p ptr)) ptr)
(extern "exit" ((code i32)) noreturn)

(defn fullGo ((buf ptr) (n i64) (i i64)) i64
  (if (icmpGe i n) 0
    (let b (iand (iadd (imul i 37) 11) 255)
      (let _ (storeI64 b (iadd buf i))
        (fullGo buf n (iadd i 1))))))

(defn main ((argc i32) (argv ptr)) i32
  (let buf (malloc 128)
    (let _ (fullGo buf 16 0)
      (let _ (write 1 buf 32)
        (let _ (free buf)
          (exit 0))))))
"""


class FillError(Exception):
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


def run_capped(cmd, as_cap, stdout=None, stderr=None, stdin=None,
               timeout=TIME_CAP):
    global _active_proc, _timeout_hit
    argv = [str(part) for part in cmd]
    _timeout_hit = False
    try:
        proc = subprocess.Popen(
            argv, stdout=stdout, stderr=stderr, stdin=stdin,
            preexec_fn=preexec_caps(as_cap), close_fds=True,
            start_new_session=True,
        )
    except OSError as exc:
        raise FillError(f"cannot run {cmd[0]}: {exc}") from exc
    _active_proc = proc
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        proc.wait()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        _active_proc = None
    if _timeout_hit:
        raise FillError(f"timeout after {timeout}s: {cmd[0]}")
    return proc.returncode


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def build_binary(scratch, root, seed, name):
    asm = root / ASM_REL
    obj = scratch / f"{name}.o"
    binary = scratch / name
    rc = run_capped([asm, seed, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise FillError(f"assembler on {seed.name} failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise FillError(f"link {name} failed rc={rc}")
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
        raise FillError(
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
        raise FillError(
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
        raise FillError(f"missing CLIF function {func_name}")
    end = None
    for idx in range(start + 1, len(lines)):
        if lines[idx] == "}":
            end = idx
            break
    if end is None:
        raise FillError(f"unterminated CLIF function {func_name}")
    text = "\n".join(lines[start:end + 1]) + "\n"
    return text, lines[start:end + 1]


def parse_blocks(func_lines):
    blocks = []
    cur = None
    for line in func_lines:
        m = re.match(r"^block(\d+)\((.*?)\):$", line)
        if m:
            params = []
            if m.group(2).strip():
                for part in m.group(2).split(","):
                    part = part.strip()
                    pm = re.match(r"^(v\d+):\s*(\S+)$", part)
                    if not pm:
                        raise FillError(f"cannot parse block param: {part}")
                    params.append((pm.group(1), pm.group(2)))
            cur = {"num": int(m.group(1)), "params": params, "lines": []}
            blocks.append(cur)
        elif cur is not None and line.strip() and not line.startswith("function "):
            if line.startswith("    "):
                cur["lines"].append(line.strip())
    return blocks


def parse_defs(block_lines):
    defs = {}
    statements = []
    for line in block_lines:
        m = re.match(r"^(v\d+)\s*=\s*(.*)$", line)
        if m:
            lhs, rhs = m.group(1), m.group(2).strip()
            op = rhs.split()[0]
            operands = re.findall(r"v\d+", rhs[len(op):])
            defs[lhs] = (op, operands, rhs)
        else:
            statements.append(line)
    return defs, statements


def dependency_ops(defs, vid, seen=None):
    if seen is None:
        seen = set()
    if vid in seen or vid not in defs:
        return []
    seen.add(vid)
    op, operands, _ = defs[vid]
    ops = [op]
    for operand in operands:
        ops.extend(dependency_ops(defs, operand, seen))
    return ops


def check_fill_invariants(clif_text, func_name="fillGo"):
    """Return a list of invariant diagnostics (empty when all hold)."""
    diags = []
    try:
        _, func_lines = extract_function(clif_text, func_name)
        blocks = parse_blocks(func_lines)
    except FillError as exc:
        return [str(exc)]
    if len(blocks) < 2:
        return ["fill loop has fewer than two blocks"]
    block0 = blocks[0]
    defs0, stmts0 = parse_defs(block0["lines"])
    if len(block0["params"]) < 3:
        diags.append("fill function has fewer than three entry parameters")
        return diags
    entry_index_vid = block0["params"][2][0]
    jump_lines = [s for s in stmts0 if s.startswith("jump block")]
    if not jump_lines:
        diags.append("block0 has no initial loop jump")
        return diags
    jm = re.match(r"^jump block(\d+)\((.*?)\)$", jump_lines[-1])
    if not jm:
        diags.append("block0 initial jump is malformed")
        return diags
    hdr_num = int(jm.group(1))
    jargs = [a.strip() for a in jm.group(2).split(",") if a.strip()]
    hdr = next((b for b in blocks if b["num"] == hdr_num), None)
    if hdr is None:
        diags.append("initial jump target block is missing")
        return diags
    if len(hdr["params"]) != 4:
        diags.append(
            f"loop header has {len(hdr['params'])} params expected 4; band or mask retained"
        )
    if len(jargs) != 4:
        diags.append(f"initial jump has {len(jargs)} args expected 4")
        return diags
    acc_init = jargs[3]
    init_ops = dependency_ops(defs0, acc_init)
    if entry_index_vid not in defs0 and entry_index_vid not in [
            op for v in defs0 for op in defs0[v][1]]:
        pass
    if "imul" not in init_ops or not any(
            entry_index_vid in defs0[v][1] for v in defs0
            if defs0[v][0] == "imul"):
        diags.append(
            "initial accumulator is not derived from the loop entry index via imul"
        )
    acc_vid = hdr["params"][3][0] if len(hdr["params"]) >= 4 else None
    loop_lines = []
    for b in blocks:
        if b["num"] in (0, hdr_num):
            continue
        loop_lines.extend(b["lines"])
    # include the header block body itself too (instructions after header)
    loop_lines.extend(hdr["lines"])
    band_present = any(
        re.match(r"^v\d+\s*=\s*band\b", line) for line in loop_lines
    )
    if band_present:
        diags.append("band present in fill loop (carried accumulator masked or band retained)")
    if acc_vid is None:
        diags.append("carried accumulator parameter missing")
        return diags
    defs_loop = {}
    for block in blocks:
        if block["num"] == 0:
            continue
        d, _ = parse_defs(block["lines"])
        defs_loop.update(d)
    ireduce_vids = [
        lhs for lhs, (op, operands, _) in defs_loop.items()
        if op == "ireduce.i8" and operands == [acc_vid]
    ]
    if not ireduce_vids:
        diags.append("carried accumulator lacks direct ireduce.i8 low-byte consumption")
    else:
        red_vid = ireduce_vids[0]
        store_ok = False
        for block in blocks:
            if block["num"] == 0:
                continue
            for line in block["lines"]:
                if line.startswith("store.i8 ") and red_vid in re.findall(r"v\d+", line):
                    operands = re.findall(r"v\d+", line[len("store.i8 "):])
                    if operands and operands[0] == red_vid:
                        store_ok = True
        if not store_ok:
            diags.append("ireduce.i8 result does not feed store.i8 low-byte store")
    # back-edge jump into hdr must carry acc + constant
    inc_ok = False
    for block in blocks:
        if block["num"] == 0:
            continue
        d, stmts = parse_defs(block["lines"])
        for st in stmts:
            bm = re.match(r"^jump block(\d+)\((.*?)\)$", st)
            if bm and int(bm.group(1)) == hdr_num:
                args = [a.strip() for a in bm.group(2).split(",") if a.strip()]
                if len(args) == 4 and args[3] in d:
                    op, operands, _ = d[args[3]]
                    if op == "iadd" and acc_vid in operands:
                        inc_ok = True
    if not inc_ok:
        diags.append("back-edge lacks per-iteration carried accumulator increment")
    return diags


def check_full_width_refusal(child_text, parent_text, func_name="fullGo"):
    diags = []
    try:
        child_func, _ = extract_function(child_text, func_name)
        parent_func, _ = extract_function(parent_text, func_name)
    except FillError as exc:
        return [str(exc)]
    if not re.search(r"=\s*band\b", child_func):
        diags.append("full-width consumer band removed")
    if child_func != parent_func:
        diags.append("full-width consumer CLIF changed from parent")
    return diags


def replace_once(text, old, new, label):
    if text.count(old) != 1:
        raise FillError(f"{label} mutation anchor count is {text.count(old)}")
    return text.replace(old, new, 1)


C2_HELPER = """
(defn k44C2MaskedAccTerm () i64
  (let buf (malloc 16)
    (let _ (storeI64 (tVar (addrOf k44AccName) 7) buf)
      (let _ (storeI64 (tLitInt 255) (iadd buf 8))
        (tBuiltin (addrOf biIand) 4 buf 2)))))
"""


def mutate_emit_text(text, name):
    if name == "band_retained":
        return replace_once(
            text,
            "                      (k44FillLoopInfo body emitParams m np nl)",
            "                      0",
            "band_retained",
        )
    if name == "c2_masked_accumulator":
        text = replace_once(
            text,
            "                (tLet bnp bnl (tVar (addrOf k44AccName) 7)",
            "                (tLet bnp bnl (k44C2MaskedAccTerm)",
            "c2_masked_accumulator",
        )
        return text + C2_HELPER
    if name == "constant_entry_index":
        return replace_once(
            text,
            "    (let (cw2 pV) (cwiBinop cw1 (addrOf clImulSp) entryIdx cV)",
            "    (let (cw2 pV) (cwiIconst cw1 0)",
            "constant_entry_index",
        )
    if name == "full_width_band_removed":
        return replace_once(
            text,
            "      (if (iand (sliceEqCstr bnp bnl (addrOf biStoreI8)) (icmpEq n 2))",
            "      (if (iand (ior (sliceEqCstr bnp bnl (addrOf biStoreI8)) "
            "(sliceEqCstr bnp bnl (addrOf biStoreI64))) (icmpEq n 2))",
            "full_width_band_removed",
        )
    raise FillError(f"unknown fault mutation {name}")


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
    binary = build_binary(scratch, root, clif, f"fault_{name}_bin")
    return binary


def text_size(scratch, binary, name):
    out = scratch / f"{name}.size"
    err = scratch / f"{name}.size.err"
    with open(out, "wb") as out_h, open(err, "wb") as err_h:
        rc = run_capped(["size", binary], CAP_COMPILE_AS,
                        stdout=out_h, stderr=err_h)
    if rc != 0:
        raise FillError(f"size {binary.name} failed rc={rc}")
    lines = out.read_text(encoding="utf-8").splitlines()
    if len(lines) < 2:
        raise FillError(f"size output for {binary.name} malformed")
    fields = lines[1].split()
    return int(fields[0])


def valgrind_arm(scratch, root, child_bin):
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
                "-I", root / STDLIB_REL,
                root / WORKLOAD_SEED_ARG,
            ],
            CAP_COMPILE_AS, stdout=out_h, stderr=err_h, timeout=60,
        )
    text = err.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"ERROR SUMMARY: (\d+) errors from (\d+) contexts", text)
    if rc != 0 or m is None:
        raise FillError(f"valgrind child compile failed rc={rc}")
    return (
        f"VALGRIND child_fill status=ok errors={m.group(1)} "
        f"contexts={m.group(2)} leak_check=no leak_cleanliness=not_asserted"
    )


REQUIRED_LINES = (
    "K44 BYTE-INDUCTION OK:",
    "L2_CONTRACT entry_index_init=yes increment=yes carried_band=no "
    "low8_consumer=yes masked_accumulator=no c2_selected=no",
    "POSITIVE fillGo invariant=ok entry_index_init=yes increment=yes "
    "carried_band=no low8_consumer=yes",
    "PARITY literal_search size=16000000 cmp=ok",
    "PARITY literal_search size=64000000 cmp=ok",
    "PARITY literal_search size=256000000 cmp=ok",
    "PROBE nonzero_entry_index cmp=ok invariant=ok",
    "PROBE full_width cmp=ok band_kept=yes refused_transform=yes",
    "FAULT_COMPILER name=band_retained result=failed-as-expected",
    "FAULT_COMPILER name=c2_masked_accumulator result=failed-as-expected",
    "FAULT_COMPILER name=constant_entry_index result=failed-as-expected",
    "FAULT_COMPILER name=full_width_band_removed result=failed-as-expected",
)


def validate_report_text(text):
    if not text:
        raise FillError("report is empty")
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K44 BYTE-INDUCTION OK: tier=talma_k44 experiment=L2"):
        raise FillError("first line is not the K44 BYTE-INDUCTION OK header")
    l2_lines = [line for line in lines if line.startswith("L2_CONTRACT ")]
    if len(l2_lines) != 1:
        raise FillError(f"L2_CONTRACT line count is {len(l2_lines)} expected 1")
    l2 = l2_lines[0]
    if "entry_index_init=yes" not in l2:
        raise FillError("L2_CONTRACT false L2 positive: entry_index_init=yes missing")
    if "increment=yes" not in l2:
        raise FillError("L2_CONTRACT false L2 positive: increment=yes missing")
    if "carried_band=no" not in l2:
        raise FillError("L2_CONTRACT band-present claim: carried_band=no missing")
    if "low8_consumer=yes" not in l2:
        raise FillError("L2_CONTRACT low-8 consumer missing: low8_consumer=yes missing")
    if "masked_accumulator=no" not in l2:
        raise FillError("L2_CONTRACT masked-accumulator claim: masked_accumulator=no missing")
    if "c2_selected=no" not in l2:
        raise FillError("L2_CONTRACT c2 selection claim: c2_selected=no missing")
    for token in REQUIRED_LINES:
        if not any(token in line for line in lines):
            if token.startswith("L2_CONTRACT "):
                continue
            if token.startswith("PARITY "):
                raise FillError(f"PARITY line missing token: {token}")
            if token.startswith("POSITIVE "):
                raise FillError(f"POSITIVE line missing token: {token}")
            if token.startswith("PROBE "):
                raise FillError(f"PROBE line missing token: {token}")
            if token.startswith("FAULT_COMPILER "):
                raise FillError(f"FAULT_COMPILER line missing token: {token}")
            raise FillError(f"report missing token: {token}")
    counts = {
        "SOURCE ": 1,
        "CLIF ": 1,
        "TEXT ": 1,
        "L2_CONTRACT ": 1,
        "POSITIVE ": 1,
        "PARITY ": 3,
        "PROBE ": 2,
        "FAULT_COMPILER ": 4,
        "VALGRIND ": 1,
    }
    for prefix, expected in counts.items():
        got = sum(1 for line in lines if line.startswith(prefix))
        if got != expected:
            raise FillError(f"{prefix.strip()} line count is {got} expected {expected}")
    for token in (
        "parent_seed_size=1370177",
        "parent_seed_sha256=" + PARENT_SEED_SHA,
        "child_seed_size=1408892",
        "child_seed_sha256=" + CHILD_SEED_SHA,
        "emit_sha256=" + EMIT_SHA,
        f"parent_bytes={EXPECTED_PARENT_CLIF_BYTES}",
        f"child_bytes={EXPECTED_CHILD_CLIF_BYTES}",

    ):
        if token not in text:
            raise FillError(f"report missing token: {token}")
    text_lines = [line for line in lines if line.startswith("TEXT ")]
    if len(text_lines) != 1:
        raise FillError(f"TEXT line count is {len(text_lines)} expected 1")
    if not re.fullmatch(
            r"TEXT literal_search parent_text_bytes=[0-9]+ "
            r"child_text_bytes=[0-9]+ delta=-8", text_lines[0]):
        raise FillError(f"TEXT line missing measured .text bytes or delta=-8: {text_lines[0]}")
    vg_lines = [line for line in lines if line.startswith("VALGRIND ")]
    if len(vg_lines) != 1:
        raise FillError("VALGRIND line count differs")
    vg = vg_lines[0]
    if "leak-check" not in vg and "leak_check=no" not in vg:
        raise FillError("valgrind line missing leak-check instrument limit")
    if "leak_cleanliness=not_asserted" not in vg:
        raise FillError("valgrind line claims leak cleanliness")
    if "status=skip" in vg:
        if "reason=valgrind_not_installed" not in vg:
            raise FillError("valgrind skip line lacks named reason")
    else:
        if not re.search(r"errors=\d+ contexts=\d+", vg):
            raise FillError("valgrind line missing ERROR SUMMARY counts")
    return len(lines)


def build_report(root, scratch):
    parent_seed = root / PARENT_SEED_REL
    child_seed = root / CHILD_SEED_REL
    emit_path = root / EMIT_REL
    src_path = root / CHILD_SRC_REL
    parent_seed_data = parent_seed.read_bytes()
    child_seed_data = child_seed.read_bytes()
    if len(parent_seed_data) != PARENT_SEED_SIZE or sha256_bytes(parent_seed_data) != PARENT_SEED_SHA:
        raise FillError("parent seed pin differs")
    if len(child_seed_data) != CHILD_SEED_SIZE or sha256_bytes(child_seed_data) != CHILD_SEED_SHA:
        raise FillError("child seed pin differs")
    emit_sha = hashlib.sha256(emit_path.read_bytes()).hexdigest()
    if emit_sha != EMIT_SHA:
        raise FillError(f"emit source pin differs: {emit_sha}")
    src_sha = hashlib.sha256(src_path.read_bytes()).hexdigest()
    if src_sha != COMPILER_SRC_SHA:
        raise FillError(f"compiler source pin differs: {src_sha}")

    parent_bin = build_binary(scratch, root, parent_seed, "parent_compiler")
    child_bin = build_binary(scratch, root, child_seed, "child_compiler")

    workload = root / WORKLOAD_SEED_ARG
    parent_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, workload, "parent_literal")
    child_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, workload, "child_literal")
    parent_text = parent_clif.read_text(encoding="utf-8")
    child_text = child_clif.read_text(encoding="utf-8")
    if parent_clif.read_bytes() == child_clif.read_bytes():
        raise FillError("parent and child literal_search CLIF are identical")
    if len(parent_text.encode("utf-8")) != EXPECTED_PARENT_CLIF_BYTES:
        raise FillError(
            f"parent literal_search CLIF bytes {len(parent_text.encode('utf-8'))} "
            f"expected {EXPECTED_PARENT_CLIF_BYTES}"
        )
    if len(child_text.encode("utf-8")) != EXPECTED_CHILD_CLIF_BYTES:
        raise FillError(
            f"child literal_search CLIF bytes {len(child_text.encode('utf-8'))} "
            f"expected {EXPECTED_CHILD_CLIF_BYTES}"
        )
    parent_fill, _ = extract_function(parent_text, "fillGo")
    child_fill, _ = extract_function(child_text, "fillGo")
    inv = check_fill_invariants(child_text, "fillGo")
    if inv:
        raise FillError("positive fillGo invariant failed: " + "; ".join(inv))

    parent_exe = build_binary(scratch, root, parent_clif, "parent_literal_bin")
    child_exe = build_binary(scratch, root, child_clif, "child_literal_bin")
    parent_text_bytes = text_size(scratch, parent_exe, "parent_literal")
    child_text_bytes = text_size(scratch, child_exe, "child_literal")
    if child_text_bytes != parent_text_bytes + EXPECTED_TEXT_DELTA:
        raise FillError(
            f"literal_search .text bytes parent={parent_text_bytes} "
            f"child={child_text_bytes} expected delta {EXPECTED_TEXT_DELTA}"
        )
    parity_lines = []
    for size in PARITY_SIZES:
        p_out = run_process_output(scratch, parent_exe, [size], f"parent_{size}")
        c_out = run_process_output(scratch, child_exe, [size], f"child_{size}")
        if p_out != c_out:
            raise FillError(f"literal_search output mismatch at {size}")
        parity_lines.append(
            f"PARITY literal_search size={size} cmp=ok "
            f"output_sha256={sha256_bytes(c_out)} output_bytes={len(c_out)}"
        )

    nonzero_src = scratch / "nonzero_probe.talma"
    nonzero_src.write_text(NONZERO_PROBE, encoding="utf-8")
    parent_nz_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, nonzero_src, "parent_nonzero")
    child_nz_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, nonzero_src, "child_nonzero")
    nz_inv = check_fill_invariants(
        child_nz_clif.read_text(encoding="utf-8"), "fillGo")
    if nz_inv:
        raise FillError("nonzero-entry-index probe invariant failed: " + "; ".join(nz_inv))
    parent_nz_exe = build_binary(scratch, root, parent_nz_clif, "parent_nonzero_bin")
    child_nz_exe = build_binary(scratch, root, child_nz_clif, "child_nonzero_bin")
    p_nz = run_process_output(scratch, parent_nz_exe, [], "parent_nonzero")
    c_nz = run_process_output(scratch, child_nz_exe, [], "child_nonzero")
    if p_nz != c_nz:
        raise FillError("nonzero-entry-index probe output mismatch")
    nonzero_line = (
        f"PROBE nonzero_entry_index cmp=ok invariant=ok "
        f"parent_sha256={sha256_bytes(p_nz)} child_sha256={sha256_bytes(c_nz)}"
    )

    full_src = scratch / "full_width_probe.talma"
    full_src.write_text(FULL_WIDTH_PROBE, encoding="utf-8")
    parent_fw_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, full_src, "parent_full")
    child_fw_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, full_src, "child_full")
    full_diags = check_full_width_refusal(
        child_fw_clif.read_text(encoding="utf-8"),
        parent_fw_clif.read_text(encoding="utf-8"),
        "fullGo",
    )
    if full_diags:
        raise FillError("full-width guard failed: " + "; ".join(full_diags))
    parent_fw_exe = build_binary(scratch, root, parent_fw_clif, "parent_full_bin")
    child_fw_exe = build_binary(scratch, root, child_fw_clif, "child_full_bin")
    p_fw = run_process_output(scratch, parent_fw_exe, [], "parent_full")
    c_fw = run_process_output(scratch, child_fw_exe, [], "child_full")
    if p_fw != c_fw:
        raise FillError("full-width probe output mismatch")
    full_line = (
        f"PROBE full_width cmp=ok band_kept=yes refused_transform=yes "
        f"parent_sha256={sha256_bytes(p_fw)} child_sha256={sha256_bytes(c_fw)}"
    )

    fault_lines = []
    for name in FAULT_NAMES:
        fault_bin = build_fault_compiler(scratch, root, parent_bin, name)
        diag = ""
        if name in ("band_retained", "c2_masked_accumulator"):
            fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, workload, f"fault_{name}_literal")
            diags = check_fill_invariants(fclif.read_text(encoding="utf-8"), "fillGo")
            if not diags:
                raise FillError(f"fault compiler {name} passed positive invariant")
            diag = diags[0]
        elif name == "constant_entry_index":
            fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, nonzero_src, f"fault_{name}_nonzero")
            diags = check_fill_invariants(fclif.read_text(encoding="utf-8"), "fillGo")
            fexe = build_binary(scratch, root, fclif, f"fault_{name}_nonzero_bin")
            fout = run_process_output(scratch, fexe, [], f"fault_{name}_nonzero")
            if fout == p_nz and not diags:
                raise FillError(f"fault compiler {name} passed nonzero-entry-index probe")
            if not diags and fout == p_nz:
                raise FillError(f"fault compiler {name} produced no divergence")
            if diags:
                diag = diags[0]
            else:
                diag = "nonzero_entry_index_output_mismatch"
        elif name == "full_width_band_removed":
            fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, full_src, f"fault_{name}_full")
            ftext = fclif.read_text(encoding="utf-8")
            diags = check_full_width_refusal(ftext, parent_fw_clif.read_text(encoding="utf-8"), "fullGo")
            fexe = build_binary(scratch, root, fclif, f"fault_{name}_full_bin")
            fout = run_process_output(scratch, fexe, [], f"fault_{name}_full")
            if not diags and fout == p_fw:
                raise FillError(f"fault compiler {name} passed full-width probe")
            if diags:
                diag = diags[0]
            else:
                diag = "full_width_output_mismatch"
        else:
            raise FillError(f"unknown fault compiler {name}")
        fault_lines.append(
            f"FAULT_COMPILER name={name} result=failed-as-expected diagnostic={diag}"
        )

    vg_line = valgrind_arm(scratch, root, child_bin)

    lines = [
        "K44 BYTE-INDUCTION OK: tier=talma_k44 experiment=L2 parent=talma_k43",
        f"SOURCE parent_seed_size={PARENT_SEED_SIZE} parent_seed_sha256={PARENT_SEED_SHA} "
        f"child_seed_size={CHILD_SEED_SIZE} child_seed_sha256={CHILD_SEED_SHA} "
        f"emit_sha256={EMIT_SHA} compiler_source_sha256={COMPILER_SRC_SHA}",
        f"CLIF literal_search parent_bytes={EXPECTED_PARENT_CLIF_BYTES} "
        f"child_bytes={EXPECTED_CHILD_CLIF_BYTES} "
        f"delta={EXPECTED_CHILD_CLIF_BYTES - EXPECTED_PARENT_CLIF_BYTES} "
        f"fillgo_parent_bytes={len(parent_fill.encode('utf-8'))} "
        f"fillgo_child_bytes={len(child_fill.encode('utf-8'))} "
        f"fillgo_delta={len(child_fill.encode('utf-8')) - len(parent_fill.encode('utf-8'))}",
        f"TEXT literal_search parent_text_bytes={parent_text_bytes} "
        f"child_text_bytes={child_text_bytes} "
        f"delta={child_text_bytes - parent_text_bytes}",
        "L2_CONTRACT entry_index_init=yes increment=yes carried_band=no "
        "low8_consumer=yes masked_accumulator=no c2_selected=no",
        "POSITIVE fillGo invariant=ok entry_index_init=yes increment=yes "
        "carried_band=no low8_consumer=yes",
        *parity_lines,
        nonzero_line,
        full_line,
        *fault_lines,
        vg_line,
        "INSTRUMENT_LIMITS valgrind=leak-check-no,cannot-assert-leak-cleanliness "
        "text_size=size-command,host-cc,single-host-session "
        "output_compare=process-stdout-exact no_timing_threshold=yes",
    ]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(
        description="talma_k44 L2 byte-induction fill capability runner")
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    ap.add_argument("--validate-report", default=None)
    args = ap.parse_args()
    if args.validate_report:
        path = pathlib.Path(args.validate_report)
        try:
            text = path.read_text(encoding="utf-8")
            count = validate_report_text(text)
        except (OSError, FillError) as exc:
            print(f"K44 BYTE-INDUCTION FAIL: {exc}")
            return 1
        print(f"K44 BYTE-INDUCTION OK: report_valid=yes lines={count}")
        return 0
    root = pathlib.Path(args.root).resolve()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k44-fill-"))
    try:
        report = build_report(root, scratch)
        validate_report_text(report)
    except (OSError, FillError) as exc:
        print(f"K44 BYTE-INDUCTION FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
