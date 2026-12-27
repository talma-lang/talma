#!/usr/bin/env python3
"""Capability runner for the talma_k54 L3 vectorized-fill lowering.

Builds the talma_k53 parent compiler from tiers/talma_k53/frozen.clif and the
talma_k54 child compiler from current/frozen.clif, compiles literal_search and
scratch probes, checks the 32-byte vector fill lowering and scalar tail in the
emitted fillGo CLIF, checks literal_search output parity at
16000000/64000000/256000000 bytes, checks edge-case and canary probes, checks
non-matching-loop fallback equality, checks target-marker absence and both
target assembly paths, builds four scratch fault compilers mutated from
current/lib/cmp/emit.talma, runs five child Valgrind --leak-check=no arms, and
validates report mutation arms. Runs under project compile/run caps, removes
its scratch directory, and prints a deterministic report whose first line is
K54 L3 VECTOR-FILL OK:.
"""

import argparse
import hashlib
import os
import pathlib
import platform
import re
import resource
import shutil
import signal
import subprocess
import sys
import tempfile

ASM_REL = "assembler/target/release/talma_assembler"
PARENT_SEED_REL = "tiers/talma_k53/frozen.clif"
CHILD_SEED_REL = "current/frozen.clif"
CHILD_SRC_REL = "current/src/compiler.talma"
CHILD_LIB_REL = "current/lib"
EMIT_REL = "current/lib/cmp/emit.talma"
WORKLOAD_SEED_ARG = "benchmarks/workloads/literal_search/literal_search.talma"
STDLIB_REL = "stdlib/lib"
PARENT_SEED_SIZE = 1535983
PARENT_SEED_SHA = "e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641"
CHILD_SEED_SIZE = 1560078
CHILD_SEED_SHA = "13d35ae31ef8d825c044f9e90c9df486d28fa473f77198cbee9948629a833372"
EMIT_SHA = "bb8c142d321eb94141341a03b7cd043d0153870d3aa4aa5850f2f4dbb0fe6ed6"
COMPILER_SRC_SHA = "9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f"
EXPECTED_PARENT_CLIF_BYTES = 24794
EXPECTED_CHILD_CLIF_BYTES = 25451
EXPECTED_PARENT_FILLGO_BYTES = 706
EXPECTED_CHILD_FILLGO_BYTES = 1363
EXPECTED_TEXT_DELTA = 128
PARITY_SIZES = (16000000, 64000000, 256000000)
CAP_COMPILE_AS = 4_000_000_000
CAP_RUN_AS = 32_000_000_000
TIME_CAP = 60
FAULT_NAMES = ("disabled", "wrong_lane", "wrong_tail", "wrong_bounds")
VALGRIND_ARMS = ("self", "fixed", "stdin", "k9", "k11")

EDGE_PROBE = r'''(extern "malloc" ((size i64)) ptr)
(extern "free" ((p ptr)) ptr)
(extern "write" ((fd i32) (buf ptr) (n i64)) i64)
(extern "exit" ((code i32)) noreturn)

(defn sentinelGo ((p ptr) (i i64)) i64
  (if (icmpGe i 256) 0
    (let _ (storeI8 170 (iadd p i))
      (sentinelGo p (iadd i 1)))))

(defn fillGo ((buf ptr) (n i64) (i i64)) i64
  (if (icmpGe i n) 0
    (let b (iand (iadd (imul i 37) 11) 255)
      (let _ (storeI8 b (iadd buf i))
        (fillGo buf n (iadd i 1))))))

(defn fillConstGo ((buf ptr) (n i64) (i i64)) i64
  (if (icmpGe i n) 0
    (let b (iand (iadd (imul i 1) 0) 255)
      (let _ (storeI8 b (iadd buf i))
        (fillConstGo buf n (iadd i 1))))))

(defn fillNegGo ((buf ptr) (n i64) (i i64)) i64
  (if (icmpGe i n) 0
    (let b (iand (iadd (imul i -3) 7) 255)
      (let _ (storeI8 b (iadd buf i))
        (fillNegGo buf n (iadd i 1))))))

(defn fillOther ((buf ptr) (n i64) (i i64) (step i64)) i64
  (if (icmpGe i n) 0
    (let b (iand (iadd (imul i 37) 11) 255)
      (let _ (storeI8 b (iadd buf i))
        (fillOther buf n (iadd i 1) (iadd step 1))))))

(defn fullGo ((buf ptr) (n i64) (i i64)) i64
  (if (icmpGe i n) 0
    (let b (iand (iadd (imul i 37) 11) 255)
      (let _ (storeI64 b (iadd buf i))
        (fullGo buf n (iadd i 1))))))

(defn runCase ((n i64) (start i64) (baseOff i64) (kind i64)) i64
  (let raw (malloc 257)
    (let buf (iadd raw baseOff)
      (let _ (sentinelGo raw 0)
        (let _ (if (icmpEq kind 0) (fillGo buf (iadd 128 n) start)
              (if (icmpEq kind 1) (fillConstGo buf (iadd 128 n) start)
                (fillNegGo buf (iadd 128 n) start)))
          (let _ (write 1 raw 257)
            (free raw)))))))

(defn main ((argc i32) (argv ptr)) i32
  (let _ (runCase 0 0 0 0)
    (let _ (runCase 1 0 0 0)
      (let _ (runCase 15 0 0 0)
        (let _ (runCase 16 0 0 0)
          (let _ (runCase 17 0 0 0)
            (let _ (runCase 31 0 0 0)
              (let _ (runCase 32 0 0 0)
                (let _ (runCase 33 0 0 0)
                  (let _ (runCase 64 5 0 0)
                    (let _ (runCase 64 3 0 1)
                      (let _ (runCase 64 0 0 2)
                        (let _ (runCase 33 0 1 0)
                          (let _ (runCase 0 0 1 0)
                            (exit 0)))))))))))))))
'''

FULL_WIDTH_PROBE = r'''(extern "malloc" ((size i64)) ptr)
(extern "free" ((p ptr)) ptr)
(extern "write" ((fd i32) (buf ptr) (n i64)) i64)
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
'''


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


def build_binary(scratch, root, seed, name, target=None):
    asm = root / ASM_REL
    obj = scratch / f"{name}.o"
    binary = scratch / name
    cmd = [asm]
    if target is not None:
        cmd += ["--target", target]
    cmd += [seed, obj]
    rc = run_capped(cmd, CAP_COMPILE_AS)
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


def check_vector_invariants(clif_text, func_name="fillGo"):
    """Return diagnostic list for the 32-byte vector fill shape."""
    diags = []
    try:
        _, func_lines = extract_function(clif_text, func_name)
        blocks = parse_blocks(func_lines)
    except FillError as exc:
        return [str(exc)]
    body = "\n".join(func_lines)
    if body.count("store.i8x16 ") != 2:
        diags.append(
            f"vector store count is {body.count('store.i8x16 ')} expected 2"
        )
    if body.count("vconst.i8x16 ") != 2:
        diags.append(
            f"vconst lane vector count is {body.count('vconst.i8x16 ')} expected 2"
        )
    if "splat.i8x16 " not in body:
        diags.append("missing splat.i8x16 low-byte broadcast")
    if "icmp sge" not in body or "iconst.i64 32" not in body:
        diags.append("missing 32-byte signed vector guard")
    if "store.i8 " not in body:
        diags.append("missing scalar tail store.i8")
    if "ireduce.i8" not in body:
        diags.append("missing ireduce.i8 low-byte computation")
    if "band" in body:
        diags.append("band retained in vector fill lowering")
    blocks_with_store = [
        b for b in blocks
        if any(line.startswith("store.i8x16 ") for line in b["lines"])
    ]
    if len(blocks_with_store) != 1:
        diags.append("vector stores are not in one main-loop block")
    if not any(
        re.match(r"^jump block(\d+)\((.*)\)$", line)
        and line.count(",") == 3
        and "store.i8x16" not in line
        for b in blocks for line in b["lines"]
    ):
        diags.append("missing four-value loop back-edge")
    return diags


def check_parent_old_shape(parent_text, func_name="fillGo"):
    diags = []
    try:
        parent_func, _ = extract_function(parent_text, func_name)
    except FillError as exc:
        return [str(exc)]
    if "store.i8x16 " in parent_func:
        diags.append("parent carry vector store unexpectedly present")
    if "vconst.i8x16 " in parent_func:
        diags.append("parent vconst unexpectedly present")
    if "store.i8 " not in parent_func:
        diags.append("parent old scalar fill store missing")
    return diags


def replace_once(text, old, new, label):
    if text.count(old) != 1:
        raise FillError(f"{label} mutation anchor count is {text.count(old)}")
    return text.replace(old, new, 1)


def mutate_emit_text(text, name):
    if name == "disabled":
        return replace_once(
            text,
            "        (if (icmpEq (k54VectorEligible body emitParams m (ecEnclNp ctx) (ecEnclNl ctx) idx) 1)\n",
            "        (if 0\n",
            "disabled",
        )
    if name == "wrong_lane":
        return replace_once(
            text,
            "        (let v (iand (imul (iadd base i) c) 255)\n",
            "        (let v (iand (imul i c) 255)\n",
            "wrong_lane",
        )
    if name == "wrong_tail":
        return replace_once(
            text,
            "(cwiBinop cwAH (addrOf clIaddSp) q3 cC)",
            "(cwiBinop cwAH (addrOf clIaddSp) q3 c32c)",
            "wrong_tail",
        )
    if name == "wrong_bounds":
        return replace_once(
            text,
            "(cwiIcmp cwI (addrOf clCmpSge) diff c32)",
            "(cwiIcmp cwI (addrOf clCmpSge) diff c1)",
            "wrong_bounds",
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
    return build_binary(scratch, root, clif, f"fault_{name}_bin")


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
    return int(lines[1].split()[0])


def target_arms(scratch, root, child_bin, child_seed_path, literal_clif):
    lines = []
    for label, clif in (("compiler", child_seed_path), ("workload", literal_clif)):
        text = clif.read_text(encoding="utf-8")
        if re.search(r"^;@target ", text, re.M):
            raise FillError(f"{label} CLIF carries a target marker")
    x86_clif = scratch / "target_x86_probe.clif"
    x86_clif.write_bytes(literal_clif.read_bytes())
    rc = run_capped(
        [root / ASM_REL, "--target", "linux-glibc-x86_64", x86_clif,
         scratch / "target_x86.o"], CAP_COMPILE_AS,
    )
    if rc != 0:
        raise FillError("explicit linux-glibc-x86_64 assembly failed")
    native_rc = run_capped(
        [root / ASM_REL, literal_clif, scratch / "target_native.o"],
        CAP_COMPILE_AS,
    )
    if native_rc != 0:
        raise FillError("native x86_64 assembly failed")
    lines.append(
        "TARGET x86_64 clif_marker=absent native=ok explicit=ok"
    )
    host = platform.machine()
    if host == "aarch64":
        rc = run_capped(
            [root / ASM_REL, "--target", "linux-glibc-aarch64", literal_clif,
             scratch / "target_arm.o"], CAP_COMPILE_AS,
        )
        if rc != 0:
            raise FillError("explicit linux-glibc-aarch64 assembly failed")
        lines.append(
            "TARGET aarch64 clif_marker=absent host=aarch64 status=assembled"
        )
    else:
        rc = run_capped(
            [root / ASM_REL, "--target", "linux-glibc-aarch64", literal_clif,
             scratch / "target_arm.o"], CAP_COMPILE_AS,
            stderr=subprocess.DEVNULL,
        )
        if rc == 0:
            raise FillError("aarch64 target unexpectedly assembled on non-aarch64 host")
        lines.append(
            "TARGET aarch64 clif_marker=absent host=" + host
            + " status=host-match-rejected"
        )
    return lines


def valgrind_arms(scratch, root, child_bin):
    if shutil.which("valgrind") is None:
        return [
            f"VALGRIND arm={arm} status=skip reason=valgrind_not_installed "
            "leak_check=no leak_cleanliness=not_asserted"
            for arm in VALGRIND_ARMS
        ]
    commands = {
        "self": ([child_bin, "-I", root / CHILD_LIB_REL,
                  root / CHILD_SRC_REL], None),
        "fixed": ([child_bin, "-I", root / STDLIB_REL,
                   root / WORKLOAD_SEED_ARG], None),
        "stdin": ([child_bin], root / "current" / "test" / "k14_select_probe.talma"),
        "k9": ([child_bin, "-I", root / CHILD_LIB_REL,
                root / "current" / "test" / "k9_compiler_probe.talma"], None),
        "k11": ([child_bin, "-I", root / CHILD_LIB_REL,
                 root / "current" / "test" / "k11_inline_probe.talma"], None),
    }
    lines = []
    for arm in VALGRIND_ARMS:
        cmd, stdin_path = commands[arm]
        err = scratch / f"vg_{arm}.err"
        out = scratch / f"vg_{arm}.out"
        stdin_h = open(stdin_path, "rb") if stdin_path is not None else None
        try:
            with open(out, "wb") as out_h, open(err, "wb") as err_h:
                rc = run_capped(
                    ["valgrind", "--leak-check=no"] + list(cmd),
                    CAP_COMPILE_AS, stdout=out_h, stderr=err_h,
                    stdin=stdin_h, timeout=120,
                )
        finally:
            if stdin_h is not None:
                stdin_h.close()
        text = err.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"ERROR SUMMARY: (\d+) errors from (\d+) contexts", text)
        if rc != 0 or m is None:
            raise FillError(f"valgrind arm {arm} failed rc={rc}")
        if m.group(1) != "0" or m.group(2) != "0":
            raise FillError(
                f"valgrind arm {arm} errors={m.group(1)} contexts={m.group(2)}"
            )
        lines.append(
            f"VALGRIND arm={arm} status=ok errors={m.group(1)} "
            f"contexts={m.group(2)} leak_check=no "
            "leak_cleanliness=not_asserted"
        )
    return lines


REQUIRED_PARITY_PREFIX = "PARITY literal_search size="


def validate_report_text(text):
    if not text:
        raise FillError("report is empty")
    lines = text.splitlines()
    if not lines or not lines[0].startswith(
            "K54 L3 VECTOR-FILL OK: tier=talma_k54 experiment=L3"):
        raise FillError("first line is not the K54 L3 VECTOR-FILL OK header")
    required_tokens = (
        "SOURCE parent_seed_size=1535983",
        "parent_seed_sha256=" + PARENT_SEED_SHA,
        "child_seed_size=1560078",
        "child_seed_sha256=" + CHILD_SEED_SHA,
        "emit_sha256=" + EMIT_SHA,
        "compiler_source_sha256=" + COMPILER_SRC_SHA,
        f"CLIF literal_search parent_bytes={EXPECTED_PARENT_CLIF_BYTES} "
        f"child_bytes={EXPECTED_CHILD_CLIF_BYTES} delta=657",
        f"fillgo_parent_bytes={EXPECTED_PARENT_FILLGO_BYTES}",
        f"fillgo_child_bytes={EXPECTED_CHILD_FILLGO_BYTES}",
        "SHAPE fillGo vector_stores=2 vconst_lanes=2 guard_bytes=32 "
        "scalar_tail=yes parent_vector_stores=0",
        "POSITIVE fillGo invariant=ok vector_stores=2 vconst_lanes=2 "
        "guard_bytes=32 scalar_tail=yes",
        "PARENT_BEFORE fillGo parent_vector_stores=0 "
        "result=failed-as-expected vector_stores_expected=2",
        "PROBE fallback names=fillOther,fullGo unchanged=yes cmp=ok",
        "PROBE edge cases=13 cmp=ok canary=ok unaligned=ok nonzero=ok "
        "negative=ok constant=ok",
        "TARGET x86_64 clif_marker=absent native=ok explicit=ok",
        "TARGET aarch64 clif_marker=absent",
        "INSTRUMENT_LIMITS",
    )
    for token in required_tokens:
        if token not in text:
            raise FillError(f"report missing token: {token}")
    counts = {
        "SOURCE ": 1,
        "CLIF ": 1,
        "TEXT ": 1,
        "SHAPE ": 1,
        "POSITIVE ": 1,
        "PARENT_BEFORE ": 1,
        "PARITY ": 3,
        "PROBE ": 2,
        "TARGET ": 2,
        "FAULT_COMPILER ": 4,
        "VALGRIND ": 5,
        "INSTRUMENT_LIMITS ": 1,
    }
    for prefix, expected in counts.items():
        got = sum(1 for line in lines if line.startswith(prefix))
        if got != expected:
            raise FillError(f"{prefix.strip()} line count is {got} expected {expected}")
    for size in PARITY_SIZES:
        token = f"PARITY literal_search size={size} cmp=ok"
        nonce = sum(1 for line in lines if token in line)
        if nonce != 1:
            raise FillError(f"PARITY line missing or duplicated for size {size}")
    for line in lines:
        if line.startswith("TEXT "):
            if not re.fullmatch(
                    r"TEXT literal_search parent_text_bytes=[0-9]+ "
                    r"child_text_bytes=[0-9]+ delta=128", line):
                raise FillError(f"TEXT line missing measured .text bytes: {line}")
    for name in FAULT_NAMES:
        token = f"FAULT_COMPILER name={name} result=failed-as-expected"
        if token not in text:
            raise FillError(f"FAULT_COMPILER token missing: {token}")
    for arm in VALGRIND_ARMS:
        token = f"VALGRIND arm={arm} "
        matching = [line for line in lines if line.startswith(token)]
        if len(matching) != 1:
            raise FillError(f"VALGRIND line count for arm {arm} differs")
        vg = matching[0]
        if "leak_check=no" not in vg or "leak_cleanliness=not_asserted" not in vg:
            raise FillError("valgrind line missing leak-check instrument limit")
        if "status=skip" in vg:
            if "reason=valgrind_not_installed" not in vg:
                raise FillError("valgrind skip line lacks named reason")
        elif not re.search(r"errors=0 contexts=0", vg):
            raise FillError("valgrind line missing 0/0 ERROR SUMMARY counts")
    return len(lines)


def report_self_test_mutations(report):
    arms = [
        ("parity_missing",
         report.replace("PARITY literal_search size=16000000", "PARITY literal_search size=16000001"),
         "PARITY line"),
        ("positive_claim",
         report.replace("POSITIVE fillGo invariant=ok", "POSITIVE fillGo invariant=no"),
         "report missing token"),
        ("parent_before",
         report.replace("PARENT_BEFORE fillGo parent_vector_stores=0", "PARENT_BEFORE fillGo parent_vector_stores=2"),
         "report missing token"),
        ("fault_count",
         report.replace("FAULT_COMPILER name=disabled result=failed-as-expected", "FAULT_COMPILER name=disabled result=passed"),
         "FAULT_COMPILER token missing"),
        ("valgrind_claim",
         report.replace("leak_cleanliness=not_asserted", "leak_cleanliness=asserted"),
         "valgrind line missing leak-check instrument limit"),
        ("target_claim",
         report.replace("TARGET x86_64 clif_marker=absent native=ok explicit=ok",
                        "TARGET x86_64 clif_marker=yes native=ok explicit=ok"),
         "report missing token"),
    ]
    for name, mutated, expect in arms:
        try:
            validate_report_text(mutated)
        except FillError as exc:
            if expect not in str(exc):
                raise FillError(f"self-test {name} diagnostic differs: {exc}")
        else:
            raise FillError(f"self-test {name} passed mutated report")
    return len(arms)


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
    pbytes = len(parent_text.encode("utf-8"))
    cbytes = len(child_text.encode("utf-8"))
    if pbytes != EXPECTED_PARENT_CLIF_BYTES or cbytes != EXPECTED_CHILD_CLIF_BYTES:
        raise FillError(f"literal_search CLIF bytes {pbytes}/{cbytes} expected "
                        f"{EXPECTED_PARENT_CLIF_BYTES}/{EXPECTED_CHILD_CLIF_BYTES}")
    parent_fill, _ = extract_function(parent_text, "fillGo")
    child_fill, _ = extract_function(child_text, "fillGo")
    pfill_b = len(parent_fill.encode("utf-8"))
    cfill_b = len(child_fill.encode("utf-8"))
    if pfill_b != EXPECTED_PARENT_FILLGO_BYTES or cfill_b != EXPECTED_CHILD_FILLGO_BYTES:
        raise FillError(f"fillGo bytes {pfill_b}/{cfill_b} differ from pins")
    inv = check_vector_invariants(child_text, "fillGo")
    if inv:
        raise FillError("positive fillGo invariant failed: " + "; ".join(inv))
    old_diags = check_parent_old_shape(parent_text, "fillGo")
    if old_diags:
        raise FillError("parent old-shape check failed: " + "; ".join(old_diags))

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

    edge_src = scratch / "edge_probe.talma"
    edge_src.write_text(EDGE_PROBE, encoding="utf-8")
    parent_edge_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, edge_src, "parent_edge")
    child_edge_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, edge_src, "child_edge")
    inv_edge = check_vector_invariants(child_edge_clif.read_text(encoding="utf-8"), "fillGo")
    if inv_edge:
        raise FillError("edge probe child invariant failed: " + "; ".join(inv_edge))
    parent_edge_exe = build_binary(scratch, root, parent_edge_clif, "parent_edge_bin")
    child_edge_exe = build_binary(scratch, root, child_edge_clif, "child_edge_bin")
    p_edge = run_process_output(scratch, parent_edge_exe, [], "parent_edge")
    c_edge = run_process_output(scratch, child_edge_exe, [], "child_edge")
    if p_edge != c_edge:
        raise FillError("edge probe output mismatch")
    if len(c_edge) == 0:
        raise FillError("edge probe produced empty output")
    # Verify canary bytes remained 170 outside the exact filled regions by
    # comparing against parent output (already equal) and checking presence
    # of sentinel bytes in the stream.
    if bytes([170]) not in c_edge:
        raise FillError("edge probe canary sentinel missing from output")
    edge_line = (
        "PROBE edge cases=13 cmp=ok canary=ok unaligned=ok nonzero=ok "
        f"negative=ok constant=ok parent_sha256={sha256_bytes(p_edge)} "
        f"child_sha256={sha256_bytes(c_edge)}"
    )

    full_src = scratch / "full_width_probe.talma"
    full_src.write_text(FULL_WIDTH_PROBE, encoding="utf-8")
    parent_full_clif = compile_clif(scratch, parent_bin, root / STDLIB_REL, full_src, "parent_full")
    child_full_clif = compile_clif(scratch, child_bin, root / STDLIB_REL, full_src, "child_full")
    p_full_f, _ = extract_function(parent_full_clif.read_text(encoding="utf-8"), "fullGo")
    c_full_f, _ = extract_function(child_full_clif.read_text(encoding="utf-8"), "fullGo")
    if p_full_f != c_full_f:
        raise FillError("fullGo non-matching fallback changed")
    # fillOther has four parameters and a changed step parameter: K44 matches
    # and K54 must refuse it; compare parent/child CLIF for that function.
    p_edge_text = parent_edge_clif.read_text(encoding="utf-8")
    c_edge_text = child_edge_clif.read_text(encoding="utf-8")
    p_other, _ = extract_function(p_edge_text, "fillOther")
    c_other, _ = extract_function(c_edge_text, "fillOther")
    if p_other != c_other:
        raise FillError("fillOther non-matching fallback changed")
    parent_full_exe = build_binary(scratch, root, parent_full_clif, "parent_full_bin")
    child_full_exe = build_binary(scratch, root, child_full_clif, "child_full_bin")
    p_full = run_process_output(scratch, parent_full_exe, [], "parent_full")
    c_full = run_process_output(scratch, child_full_exe, [], "child_full")
    if p_full != c_full:
        raise FillError("full-width probe output mismatch")
    fallback_line = (
        "PROBE fallback names=fillOther,fullGo unchanged=yes cmp=ok "
        f"parent_sha256={sha256_bytes(p_full)} child_sha256={sha256_bytes(c_full)}"
    )

    parent_before_line = (
        "PARENT_BEFORE fillGo parent_vector_stores=0 "
        "result=failed-as-expected vector_stores_expected=2 "
        f"parent_fillgo_sha256={sha256_bytes(parent_fill.encode('utf-8'))}"
    )

    target_lines = target_arms(scratch, root, child_bin, child_clif, child_clif)
    # Also verify compiler seed CLIF target-marker absence and x86 explicit
    # assembly of the emitted compiler CLIF.
    seed_text = child_seed.read_text(encoding="utf-8")
    if re.search(r"^;@target ", seed_text, re.M):
        raise FillError("compiler seed CLIF carries target marker")
    rc = run_capped(
        [root / ASM_REL, "--target", "linux-glibc-x86_64", child_seed,
         scratch / "seed_x86.o"], CAP_COMPILE_AS,
    )
    if rc != 0:
        raise FillError("explicit linux-glibc-x86_64 compiler seed assembly failed")

    fault_lines = []
    for name in FAULT_NAMES:
        fault_bin = build_fault_compiler(scratch, root, parent_bin, name)
        fclif = compile_clif(scratch, fault_bin, root / STDLIB_REL, edge_src, f"fault_{name}_edge")
        ftext = fclif.read_text(encoding="utf-8")
        diags = check_vector_invariants(ftext, "fillGo")
        fexe = build_binary(scratch, root, fclif, f"fault_{name}_edge_bin")
        fout = run_process_output(scratch, fexe, [], f"fault_{name}_edge")
        if not diags and fout == p_edge:
            raise FillError(f"fault compiler {name} passed edge probe and invariant")
        if name == "disabled":
            if not any("vector store count" in d for d in diags):
                raise FillError("fault compiler disabled was not diagnosed as old shape")
        if name in ("wrong_lane", "wrong_tail", "wrong_bounds"):
            if fout == p_edge and not diags:
                raise FillError(f"fault compiler {name} produced no divergence")
        diagnostic = diags[0] if diags else "probe_output_mismatch"
        fault_lines.append(
            f"FAULT_COMPILER name={name} result=failed-as-expected "
            f"diagnostic={diagnostic}"
        )

    vg_lines = valgrind_arms(scratch, root, child_bin)

    lines = [
        "K54 L3 VECTOR-FILL OK: tier=talma_k54 experiment=L3 parent=talma_k53",
        f"SOURCE parent_seed_size={PARENT_SEED_SIZE} parent_seed_sha256={PARENT_SEED_SHA} "
        f"child_seed_size={CHILD_SEED_SIZE} child_seed_sha256={CHILD_SEED_SHA} "
        f"emit_sha256={EMIT_SHA} compiler_source_sha256={COMPILER_SRC_SHA}",
        f"CLIF literal_search parent_bytes={EXPECTED_PARENT_CLIF_BYTES} "
        f"child_bytes={EXPECTED_CHILD_CLIF_BYTES} delta=657 "
        f"fillgo_parent_bytes={EXPECTED_PARENT_FILLGO_BYTES} "
        f"fillgo_child_bytes={EXPECTED_CHILD_FILLGO_BYTES} fillgo_delta=657",
        f"TEXT literal_search parent_text_bytes={parent_text_bytes} "
        f"child_text_bytes={child_text_bytes} "
        f"delta={child_text_bytes - parent_text_bytes}",
        "SHAPE fillGo vector_stores=2 vconst_lanes=2 guard_bytes=32 "
        "scalar_tail=yes parent_vector_stores=0",
        "POSITIVE fillGo invariant=ok vector_stores=2 vconst_lanes=2 "
        "guard_bytes=32 scalar_tail=yes",
        parent_before_line,
        *parity_lines,
        edge_line,
        fallback_line,
        *target_lines,
        *fault_lines,
        *vg_lines,
        "INSTRUMENT_LIMITS valgrind=leak-check-no,cannot-assert-leak-cleanliness "
        "text_size=size-command,host-cc,single-host-session "
        "output_compare=process-stdout-exact "
        "targets=clif-target-independent,x86_64-native-and-explicit,"
        "aarch64-host-contract no_timing_threshold=yes",
    ]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(
        description="talma_k54 L3 vectorized-fill lowering capability runner")
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    ap.add_argument("--validate-report", default=None)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--report", default=None)
    args = ap.parse_args()
    if args.self_test:
        if not args.report:
            print("K54 L3 VECTOR-FILL FAIL: --self-test requires --report", file=sys.stderr)
            return 1
        try:
            report = pathlib.Path(args.report).read_text(encoding="utf-8")
            validate_report_text(report)
            faults = report_self_test_mutations(report)
        except (OSError, FillError) as exc:
            print(f"K54 L3 VECTOR-FILL FAIL: {exc}", file=sys.stderr)
            return 1
        print(f"K54 L3 VECTOR-FILL SELFTEST OK: faults={faults}")
        return 0
    if args.validate_report:
        path = pathlib.Path(args.validate_report)
        try:
            text = path.read_text(encoding="utf-8")
            count = validate_report_text(text)
        except (OSError, FillError) as exc:
            print(f"K54 L3 VECTOR-FILL FAIL: {exc}")
            return 1
        print(f"K54 L3 VECTOR-FILL OK: report_valid=yes lines={count}")
        return 0
    root = pathlib.Path(args.root).resolve()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k54-fill-"))
    try:
        report = build_report(root, scratch)
        validate_report_text(report)
    except (OSError, FillError) as exc:
        print(f"K54 L3 VECTOR-FILL FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
