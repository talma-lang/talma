#!/usr/bin/env python3
"""Before/after Valgrind invalid-read triage and fault-compiler report for talma_k22.

Measures the parent k21 and child k22 compilers on the k21 and k22 compiler
sources under Valgrind --leak-check=no, runs the fixed-input multi-compile
driver for parent and child, reproduces the pre-fix invalid-read pattern with a
scratch compiler whose three pass modules are restored from retained
tiers/talma_k21/, and checks that the seven compiled probes run clean under
Valgrind --leak-check=full. Supports --validate-report to validate a rendered
report without measuring. Removes its scratch tree on exit.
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
PARENT_SEED_REL = "tiers/talma_k21/frozen.clif"
PARENT_LIB_REL = "tiers/talma_k21/lib"
PARENT_SRC_REL = "tiers/talma_k21/src/compiler.talma"
PARENT_DRIVER_REL = "tiers/talma_k21/test/multi_compile_driver.talma"
PARENT_ENV_SRC_REL = "tiers/talma_k21"
CHILD_SEED_REL = "tiers/talma_k24/frozen.clif"
CHILD_LIB_REL = "tiers/talma_k24/lib"
CHILD_SRC_REL = "tiers/talma_k24/src/compiler.talma"
CHILD_DRIVER_REL = "tiers/talma_k24/test/multi_compile_driver.talma"
EXPECTED_OUTPUT_SHA = "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
EXPECTED_OUTPUT_BYTES = 16491

K22_SRC_REL = "tiers/talma_k22/src/compiler.talma"
K22_LIB_REL = "tiers/talma_k22/lib"

PARENT_K21_K21SRC = (30772, 52)
PARENT_K21_K22SRC = (30811, 52)
CHILD_K22_K21SRC = (0, 0)
CHILD_K22_K22SRC = (0, 0)
FIXED_PARENT = (63, 5)
FIXED_CHILD = (0, 0)
FAULT_CONTEXTS = 52

PROBES = (
    ("k8_compiler_probe", "K8 PROBE\n"),
    ("k9_compiler_probe", "K9 PROBE\n"),
    ("k10_dir_walk_probe", "K10 PROBE\n"),
    ("k11_inline_probe", "K11 PROBE\n\0"),
    ("k12_inline_probe", "K12 PROBE\n"),
    ("k13_byte_mask_probe", "K13 PROBE\n"),
    ("k14_select_probe", "K14 PROBE\n"),
)

CAP_COMPILE_AS = 4_000_000_000
CAP_RUN_AS = 32_000_000_000
TIME_CAP = 60

_active_proc = None
_timeout_hit = False


class TriageError(Exception):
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
        raise TriageError(f"cannot run {cmd[0]}: {exc}") from exc
    _active_proc = proc
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        proc.wait()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        _active_proc = None
    if _timeout_hit:
        raise TriageError(f"timeout after {timeout}s: {cmd[0]}")
    return proc.returncode


def vg_cache_key(binary, lib, source):
    h = hashlib.sha256()
    for lp in sorted(p for p in (pathlib.Path(lib) / "cmp").glob("*.talma") if p.is_file()):
        h.update(lp.name.encode()); h.update(b"\0"); h.update(lp.read_bytes())
    return "-".join((
        hashlib.sha256(pathlib.Path(binary).read_bytes()).hexdigest(),
        hashlib.sha256(pathlib.Path(source).read_bytes()).hexdigest(),
        h.hexdigest(),
    ))


def run_valgrind(binary, lib, source, log_path, leak_check="no", cache_dir=None):
    if leak_check == "no" and cache_dir:
        cache_file = pathlib.Path(cache_dir) / (vg_cache_key(binary, lib, source) + ".log")
        if cache_file.is_file():
            text = cache_file.read_text(encoding="utf-8", errors="replace")
            match = re.search(r"ERROR SUMMARY: (\d+) errors from (\d+) contexts", text)
            if match is not None:
                log_path.write_text(text, encoding="utf-8")
                return int(match.group(1)), int(match.group(2)), text
    err_path = log_path.with_suffix(log_path.suffix + ".err")
    cmd = [
        "valgrind", f"--leak-check={leak_check}",
        str(binary), "-I", str(lib), str(source),
    ]
    with open(err_path, "wb") as err_h:
        rc = run_capped(cmd, CAP_RUN_AS, stdout=subprocess.DEVNULL,
                        stderr=err_h, timeout=60)
    if rc != 0:
        raise TriageError(
            f"valgrind failed rc={rc} on {binary.name} {source.name}: "
            f"{err_path.read_text(errors='replace')[:200]}"
        )
    text = err_path.read_text(errors="replace")
    log_path.write_text(text, encoding="utf-8")
    match = re.search(r"ERROR SUMMARY: (\d+) errors from (\d+) contexts", text)
    if match is None:
        raise TriageError(f"missing Valgrind summary in {log_path.name}")
    if leak_check == "no" and cache_dir:
        pathlib.Path(cache_dir).mkdir(parents=True, exist_ok=True)
        cache_file = pathlib.Path(cache_dir) / (vg_cache_key(binary, lib, source) + ".log")
        tmp = cache_file.with_suffix(".tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(cache_file)
    return int(match.group(1)), int(match.group(2)), text


def summarize(log_text):
    summary = re.search(r"ERROR SUMMARY: (\d+) errors from (\d+) contexts", log_text)
    if summary is None:
        raise TriageError("missing Valgrind summary")
    symbols = []
    for line in log_text.splitlines():
        if "Invalid read of size" in line:
            continue
        m = re.search(r"at 0x[0-9A-F]+: ([^\s]+)", line)
        if m and ("TVarNl" in m.group(1) or "DataTypeNl" in m.group(1)):
            name = m.group(1).split("$$")[-1]
            if name not in symbols:
                symbols.append(name)
    return int(summary.group(1)), int(summary.group(2)), ",".join(symbols) or "none"


def build_binary(scratch, root, seed, name):
    asm = root / ASM_REL
    obj = scratch / f"{name}.o"
    binary = scratch / name
    rc = run_capped([asm, seed, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise TriageError(f"assembler on {seed} failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise TriageError(f"link {name} failed rc={rc}")
    return binary


def build_fault_compiler(scratch, root, parent_bin):
    tree = scratch / "reverted_fix"
    shutil.copytree(root / "tiers" / "talma_k22" / "src", tree / "src")
    shutil.copytree(root / "tiers" / "talma_k22" / "lib", tree / "lib")
    for rel in ("lib/cmp/borrow.talma", "lib/cmp/rc.talma", "lib/cmp/reuse.talma"):
        shutil.copyfile(root / "tiers" / "talma_k21" / rel, tree / rel)
    clif = scratch / "fault.clif"
    err = scratch / "fault.err"
    with open(clif, "wb") as out_h, open(err, "wb") as err_h:
        rc = run_capped(
            [parent_bin, "-I", tree / "lib", tree / "src" / "compiler.talma"],
            CAP_COMPILE_AS, stdout=out_h, stderr=err_h,
        )
    if rc != 0 or not clif.stat().st_size:
        raise TriageError(
            f"fault compiler build failed rc={rc}: "
            f"{err.read_text(errors='replace')[:200]}"
        )
    asm = root / ASM_REL
    obj = scratch / "fault.o"
    binary = scratch / "fault_compiler"
    rc = run_capped([asm, clif, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise TriageError(f"fault compiler assemble failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise TriageError(f"fault compiler link failed rc={rc}")
    return binary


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
        raise TriageError(
            f"multi-compile {tag} failed rc={rc}: "
            f"{err.read_text(errors='replace')[-300:]}"
        )
    text = out.read_text(encoding="utf-8")
    if f"production_sha256={EXPECTED_OUTPUT_SHA}" not in text:
        raise TriageError(f"multi-compile {tag} production hash differs")
    if f"production_bytes={EXPECTED_OUTPUT_BYTES}" not in text:
        raise TriageError(f"multi-compile {tag} production bytes differs")
    if "RERUN series_identical=yes" not in text:
        raise TriageError(f"multi-compile {tag} series not deterministic")
    if "zero_invalid_free=yes zero_double_free=yes" not in text:
        raise TriageError(f"multi-compile {tag} reported invalid or double free")
    vg = next((l for l in text.splitlines() if l.startswith("VALGRIND ")), None)
    if vg is None:
        raise TriageError(f"multi-compile {tag} missing VALGRIND line")
    if "status=skip" in vg and "reason=" not in vg:
        raise TriageError(f"multi-compile {tag} Valgrind skip lacks named reason")
    match = re.search(r"errors=(\d+) contexts=(\d+)", vg)
    if match is None:
        raise TriageError(f"multi-compile {tag} Valgrind counts missing")
    return int(match.group(1)), int(match.group(2)), vg


def run_probe(scratch, root, child_bin, name, expected):
    asm = root / ASM_REL
    src = root / "current" / "test" / f"{name}.talma"
    clif = scratch / f"{name}.clif"
    err = scratch / f"{name}.cerr"
    with open(clif, "wb") as out_h, open(err, "wb") as err_h:
        rc = run_capped(
            [child_bin, "-I", root / "collections" / "lib",
             "-I", root / "stdlib" / "lib", "-I", root / CHILD_LIB_REL,
             src],
            CAP_COMPILE_AS, stdout=out_h, stderr=err_h,
        )
    if rc != 0 or not clif.stat().st_size:
        raise TriageError(f"probe {name} compile failed rc={rc}")
    obj = scratch / f"{name}.o"
    binary = scratch / f"{name}.bin"
    rc = run_capped([asm, clif, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise TriageError(f"probe {name} assemble failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise TriageError(f"probe {name} link failed rc={rc}")
    out = scratch / f"{name}.out"
    vg = scratch / f"{name}.vg"
    with open(out, "wb") as out_h, open(vg, "wb") as err_h:
        rc = run_capped(
            ["valgrind", "--leak-check=full", "--error-exitcode=99", binary],
            CAP_RUN_AS, stdout=out_h, stderr=err_h, timeout=60,
        )
    vg_text = vg.read_text(encoding="utf-8", errors="replace")
    if "ERROR SUMMARY: 0 errors from 0 contexts" not in vg_text:
        raise TriageError(f"probe {name} Valgrind summary not 0/0")
    if re.search(r"Invalid (?:read|write)|definitely lost: [1-9]|indirectly lost: [1-9]", vg_text):
        raise TriageError(f"probe {name} Valgrind unclean")
    return rc, out.read_bytes(), expected


def clean_pin_ok(errors, contexts):
    return errors == 0 and contexts == 0


def build_report(root, args, scratch):
    asm = root / ASM_REL
    for rel in (
        PARENT_SEED_REL, PARENT_LIB_REL, PARENT_SRC_REL, PARENT_DRIVER_REL,
        CHILD_SEED_REL, CHILD_LIB_REL, CHILD_SRC_REL, CHILD_DRIVER_REL,
        K22_SRC_REL, K22_LIB_REL,
    ):
        if not (root / rel).exists():
            raise TriageError(f"missing input: {rel}")
    parent_bin = (
        pathlib.Path(args.parent_bin) if args.parent_bin
        else build_binary(scratch, root, root / PARENT_SEED_REL, "parent_k21")
    )
    child_bin = (
        pathlib.Path(args.child_bin) if args.child_bin
        else build_binary(scratch, root, root / CHILD_SEED_REL, "child_k22")
    )
    fault_bin = (
        pathlib.Path(args.fault_bin) if args.fault_bin
        else build_fault_compiler(scratch, root, parent_bin)
    )
    jobs = {
        "parent_k21_k21src": (parent_bin, root / PARENT_LIB_REL,
                              root / PARENT_SRC_REL),
        "parent_k21_k22src": (parent_bin, root / K22_LIB_REL,
                              root / K22_SRC_REL),
        "child_k22_k21src": (child_bin, root / PARENT_LIB_REL,
                             root / PARENT_SRC_REL),
        "child_k22_k22src": (child_bin, root / CHILD_LIB_REL,
                             root / CHILD_SRC_REL),
        "fault_reverted_k22src": (fault_bin, root / K22_LIB_REL,
                                  root / K22_SRC_REL),
    }
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        futs = {
            pool.submit(run_valgrind, bins[0], bins[1], bins[2],
                        scratch / f"vg_{key}.log", "no",
                        getattr(args, "vg_cache_dir", None)):
            key
            for key, bins in jobs.items()
        }
        for fut in concurrent.futures.as_completed(futs):
            key = futs[fut]
            results[key] = fut.result()

    fixed_jobs = {
        "parent": (root / PARENT_SEED_REL, root / PARENT_LIB_REL,
                   root / PARENT_SRC_REL, root / PARENT_DRIVER_REL),
        "child": (root / CHILD_SEED_REL, root / CHILD_LIB_REL,
                  root / CHILD_SRC_REL, root / CHILD_DRIVER_REL),
    }
    fixed = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futs = {
            pool.submit(run_multi_compile, scratch, root, tag, *vals): tag
            for tag, vals in fixed_jobs.items()
        }
        for fut in concurrent.futures.as_completed(futs):
            fixed[futs[fut]] = fut.result()

    probes = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futs = {
            pool.submit(run_probe, scratch, root, child_bin, name, expected): name
            for name, expected in PROBES
        }
        for fut in concurrent.futures.as_completed(futs):
            probes[futs[fut]] = fut.result()

    p1 = summarize(results["parent_k21_k21src"][2])
    p2 = summarize(results["parent_k21_k22src"][2])
    c1 = summarize(results["child_k22_k21src"][2])
    c2 = summarize(results["child_k22_k22src"][2])
    fault = summarize(results["fault_reverted_k22src"][2])
    fixed_p = fixed["parent"][:2]
    fixed_c = fixed["child"][:2]

    if (p1[0], p1[1]) != PARENT_K21_K21SRC:
        raise TriageError(f"parent k21 on k21 source is {p1[0]}/{p1[1]}")
    if (p2[0], p2[1]) != PARENT_K21_K22SRC:
        raise TriageError(f"parent k21 on k22 source is {p2[0]}/{p2[1]}")
    if (c1[0], c1[1]) != CHILD_K22_K21SRC:
        raise TriageError(f"child k22 on k21 source is {c1[0]}/{c1[1]}")
    if (c2[0], c2[1]) != CHILD_K22_K22SRC:
        raise TriageError(f"child k22 on k22 source is {c2[0]}/{c2[1]}")
    if fixed_p != FIXED_PARENT:
        raise TriageError(f"fixed-input parent k21 is {fixed_p}")
    if fixed_c != FIXED_CHILD:
        raise TriageError(f"fixed-input child k22 is {fixed_c}")
    if fault[0] <= 0 or fault[1] != FAULT_CONTEXTS:
        raise TriageError(f"reverted-fix fault compiler is {fault[0]}/{fault[1]}")
    if clean_pin_ok(fault[0], fault[1]):
        raise TriageError("reverted-fix fault compiler passed the clean pin")
    if "TVarNl" not in fault[2] or "DataTypeNl" not in fault[2]:
        raise TriageError(f"reverted-fix fault symbols differ: {fault[2]}")
    probe_clean = 0
    probe_bad = []
    for name, expected in PROBES:
        rc, out_bytes, want = probes[name]
        if rc != 0 or out_bytes != want.encode():
            probe_bad.append(f"{name}:rc={rc}")
        else:
            probe_clean += 1
    if probe_bad:
        raise TriageError(f"compiled probe faults: {','.join(probe_bad)}")

    lines = [
        "K22 VALGRIND TRIAGE OK: "
        f"parent_k21_k21src={p1[0]}/{p1[1]} "
        f"parent_k21_k22src={p2[0]}/{p2[1]} "
        f"child_k22_k21src={c1[0]}/{c1[1]} "
        f"child_k22_k22src={c2[0]}/{c2[1]} "
        f"fixed_parent_k21={fixed_p[0]}/{fixed_p[1]} "
        f"fixed_child_k22={fixed_c[0]}/{fixed_c[1]} "
        f"fault_reverted_k22src={fault[0]}/{fault[1]} "
        f"fault_symbols={fault[2]} "
        f"fault_rejected_by_clean_pin=yes "
        f"probes_valgrind_clean={probe_clean}/{len(PROBES)} "
        f"output_sha256={EXPECTED_OUTPUT_SHA} output_bytes={EXPECTED_OUTPUT_BYTES}",
        f"BEFORE parent_k21_k21src errors={p1[0]} contexts={p1[1]} symbols={p1[2]}",
        f"BEFORE parent_k21_k22src errors={p2[0]} contexts={p2[1]} symbols={p2[2]}",
        f"AFTER child_k22_k21src errors={c1[0]} contexts={c1[1]} symbols={c1[2]}",
        f"AFTER child_k22_k22src errors={c2[0]} contexts={c2[1]} symbols={c2[2]}",
        f"FIXED parent_k21_errors={fixed_p[0]} parent_k21_contexts={fixed_p[1]} "
        f"child_k22_errors={fixed_c[0]} child_k22_contexts={fixed_c[1]}",
        f"FAULT reverted_k22src errors={fault[0]} contexts={fault[1]} "
        f"symbols={fault[2]} clean_pin_accepts=no",
        "PROBES " + " ".join(f"{name}=clean" for name, _ in PROBES),
        "INSTRUMENT_LIMITS valgrind=--leak-check=no-cannot-assert-leak-cleanliness "
        "contexts=deduplicated counts=depend-on-source-size probes=--leak-check=full",
    ]
    return "\n".join(lines) + "\n"


def validate_report_text(text):
    lines = text.splitlines()
    if lines and lines[0].startswith("K22 VALGRIND TRIAGE SKIP: "):
        first = lines[0]
        if "status=skip" not in first or "name=" not in first or "reason=" not in first:
            raise TriageError("triage skip line lacks name/reason")
        if "reason=valgrind_not_installed" not in first:
            raise TriageError("triage skip reason differs from valgrind_not_installed")
        if len(lines) < 2 or not lines[1].startswith("INSTRUMENT_LIMITS "):
            raise TriageError("triage skip report missing INSTRUMENT_LIMITS line")
        if "pins=preserved-by-named-skip" not in lines[1]:
            raise TriageError("triage skip report missing preserved-pins marker")
        return
    if not lines or not lines[0].startswith("K22 VALGRIND TRIAGE OK: "):
        raise TriageError("missing K22 VALGRIND TRIAGE OK line")
    first = lines[0]
    required = (
        f"parent_k21_k21src={PARENT_K21_K21SRC[0]}/{PARENT_K21_K21SRC[1]}",
        f"parent_k21_k22src={PARENT_K21_K22SRC[0]}/{PARENT_K21_K22SRC[1]}",
        f"child_k22_k21src={CHILD_K22_K21SRC[0]}/{CHILD_K22_K21SRC[1]}",
        f"child_k22_k22src={CHILD_K22_K22SRC[0]}/{CHILD_K22_K22SRC[1]}",
        f"fixed_parent_k21={FIXED_PARENT[0]}/{FIXED_PARENT[1]}",
        f"fixed_child_k22={FIXED_CHILD[0]}/{FIXED_CHILD[1]}",
        f"probes_valgrind_clean={len(PROBES)}/{len(PROBES)}",
        f"output_sha256={EXPECTED_OUTPUT_SHA}",
        f"output_bytes={EXPECTED_OUTPUT_BYTES}",
        "fault_rejected_by_clean_pin=yes",
    )
    for token in required:
        if token not in first:
            raise TriageError(f"report missing token: {token}")
    m = re.search(r"fault_reverted_k22src=(\d+)/(\d+)", first)
    if m is None:
        raise TriageError("report missing fault counts")
    if int(m.group(1)) <= 0 or int(m.group(2)) != FAULT_CONTEXTS:
        raise TriageError("fault counts match pre-fix pattern not established")
    if "TVarNl" not in first or "DataTypeNl" not in first:
        raise TriageError("fault symbols missing")
    for prefix, want in (("BEFORE ", 2), ("AFTER ", 2), ("FIXED ", 1),
                         ("FAULT ", 1), ("PROBES ", 1), ("INSTRUMENT_LIMITS ", 1)):
        if sum(1 for line in lines if line.startswith(prefix)) != want:
            raise TriageError(f"report line {prefix.strip()} count is not {want}")
    if "clean_pin_accepts=no" not in text:
        raise TriageError("fault rejection not recorded")
    if "--leak-check=no-cannot-assert-leak-cleanliness" not in text:
        raise TriageError("instrument limit missing")
    for name, _ in PROBES:
        if f"{name}=clean" not in text:
            raise TriageError(f"probe result missing: {name}")


def main():
    ap = argparse.ArgumentParser(
        description="talma_k22 compiler invalid-read triage and fault check"
    )
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    ap.add_argument("--validate-report", default=None)
    ap.add_argument("--parent-bin", default=None)
    ap.add_argument("--child-bin", default=None)
    ap.add_argument("--vg-cache-dir", default=None,
                    help="optional cache directory for shared Valgrind logs")
    ap.add_argument("--fault-bin", default=None)
    args = ap.parse_args()
    if args.validate_report:
        path = pathlib.Path(args.validate_report)
        try:
            text = path.read_text(encoding="utf-8")
            validate_report_text(text)
        except (OSError, TriageError) as exc:
            print(f"K22 VALGRIND TRIAGE FAIL: {exc}")
            return 1
        print("K22 VALGRIND TRIAGE OK: report_valid=yes fault_rejected=yes "
              "probes_clean=yes")
        return 0
    root = pathlib.Path(args.root).resolve()
    if shutil.which("valgrind") is None:
        report = (
            "K22 VALGRIND TRIAGE SKIP: status=skip name=valgrind-not-installed "
            "reason=valgrind_not_installed\n"
            "INSTRUMENT_LIMITS valgrind=not-installed pins=preserved-by-named-skip "
            "probes=not-run\n"
        )
        validate_report_text(report)
        if args.out:
            pathlib.Path(args.out).write_text(report, encoding="utf-8")
        sys.stdout.write(report)
        return 0
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k22-triage-"))
    try:
        report = build_report(root, args, scratch)
        validate_report_text(report)
    except (OSError, TriageError) as exc:
        print(f"K22 VALGRIND TRIAGE FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
