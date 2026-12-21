#!/usr/bin/env python3
"""Compile-time scaling measurement for talma_o5.

Builds the o5 seed compiler from talma_o5/frozen.clif with the assembler and
cc, generates single-file and multi-module sources at three definition counts,
and times file-mode compilation with --target linux-glibc-x86_64 of each root
under the 4 GB vmem cap with one warm-up and N=9 timed runs. Output is CLIF
emitted to a pipe; wall time covers process start, file read, module load,
parse, typecheck, and emit. No throughput claim is made.
"""
import hashlib
import os
import platform
import statistics
import subprocess
import sys
import tempfile
import time


def write(path, text):
    with open(path, "w") as f:
        f.write(text)


def gen_single(path, n):
    lines = ['(extern "exit" ((code i32)) noreturn)']
    for i in range(n):
        if i == 0:
            lines.append(f'(defn f{i} ((x i64)) i64 (iadd x 0))')
        else:
            lines.append(f'(defn f{i} ((x i64)) i64 (f{i-1} (iadd x 1)))')
    lines.append(f'(defn main () i32 (if (icmpEq (f{n-1} 0) {n-1}) (exit 0) (exit 1)))')
    write(path, "\n".join(lines) + "\n")


def gen_modules(root_dir, k, per):
    os.makedirs(root_dir)
    uses = []
    calls = []
    for j in range(k):
        lines = []
        for i in range(per):
            name = f"m{j}_f{i}"
            if i == 0:
                lines.append(f"(defn {name} ((x i64)) i64 (iadd x {j}))")
            else:
                lines.append(f"(defn {name} ((x i64)) i64 (m{j}_f{i-1} (iadd x 1)))")
        lines.append(f"(export m{j}_f{per-1})")
        write(os.path.join(root_dir, f"m{j}.talma"), "\n".join(lines) + "\n")
        uses.append(f'(use "m{j}")')
        calls.append(f"(m{j}_f{per-1} {j})")
    expr = calls[0]
    for c in calls[1:]:
        expr = f"(iadd {expr} {c})"
    want = (k * (k - 1) // 2) * per
    root = "\n".join(uses + [
        '(extern "exit" ((code i32)) noreturn)',
        f"(defn main () i32 (if (icmpEq {expr} {want}) (exit 0) (exit 1)))",
    ]) + "\n"
    write(os.path.join(root_dir, "main.talma"), root)


def run_once(compiler, root, target_id, cap_kb):
    cmd = ["bash", "-c", 'ulimit -v "$1"; shift; exec "$@"', "bash",
           str(cap_kb), compiler, "--target", target_id, root]
    t0 = time.perf_counter()
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       timeout=60)
    dt = time.perf_counter() - t0
    if r.returncode != 0:
        raise SystemExit(f"compile failed for {root}: rc={r.returncode} "
                         f"stderr={r.stderr[:200]!r}")
    if not r.stdout:
        raise SystemExit(f"empty CLIF for {root}")
    return dt, r.stdout


def measure(label, compiler, root, target_id, cap_kb, runs):
    run_once(compiler, root, target_id, cap_kb)
    times = []
    out = b""
    for _ in range(runs):
        dt, out = run_once(compiler, root, target_id, cap_kb)
        times.append(dt)
    var = statistics.variance(times)
    print(f"{label} runs={runs} min={min(times):.6f} "
          f"median={statistics.median(times):.6f} max={max(times):.6f} "
          f"variance={var:.12f} stdev={statistics.stdev(times):.6f} "
          f"clif_bytes={len(out)} sha256={hashlib.sha256(out).hexdigest()}")


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    asm = os.path.join(root, "assembler", "target", "release", "talma_assembler")
    seed = os.path.join(root, "talma_o5", "frozen.clif")
    src = os.path.join(root, "talma_o5", "src", "compiler.talma")
    target_id = "linux-glibc-x86_64"
    cap_kb = 4000000
    runs = 9
    for p in (asm, seed, src):
        if not os.path.isfile(p):
            raise SystemExit(f"missing: {p}")
    with open(src, "rb") as f:
        src_bytes = f.read()
    src_lines = src_bytes.count(b"\n")
    top_forms = [l for l in src_bytes.decode("utf-8").splitlines()
                 if l.startswith("(use ") or l.startswith("(export ")]
    print(f"host uname={platform.uname()} "
          f"python={sys.version.split()[0]}")
    print(f"compiler_source={src} bytes={len(src_bytes)} lines={src_lines} "
          f"single_file=1 top_level_use_export_forms={len(top_forms)} "
          f"sha256={hashlib.sha256(src_bytes).hexdigest()}")
    print(f"seed={seed} sha256={hashlib.sha256(open(seed, 'rb').read()).hexdigest()} "
          f"assembler={asm}")
    print(f"target={target_id} runs={runs} warmup=1 vmem_cap_kb={cap_kb} "
          f"timeout_s=60 output=pipe "
          f"command={os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))}"
          f"/talma_o5/frozen.clif-built compiler --target {target_id} <root>")
    with tempfile.TemporaryDirectory(prefix="talma-o5-scale-") as d:
        obj = os.path.join(d, "B.o")
        compiler = os.path.join(d, "B")
        subprocess.run(["bash", "-c", f'ulimit -v {cap_kb}; exec "$@"',
                        "bash", asm, seed, obj], check=True,
                       stdout=subprocess.DEVNULL)
        subprocess.run(["cc", "-o", compiler, obj], check=True)
        for m in (250, 500, 1000):
            path = os.path.join(d, f"single_{m}.talma")
            gen_single(path, m)
            measure(f"single M={m} total_defs={m}", compiler, path,
                    target_id, cap_kb, runs)
        for k in (10, 20, 40):
            per = 25
            mod_dir = os.path.join(d, f"mod_{k}")
            gen_modules(mod_dir, k, per)
            measure(f"modules K={k} per={per} total_defs={k*per}",
                    compiler, os.path.join(mod_dir, "main.talma"),
                    target_id, cap_kb, runs)
    print("instrument_limits: wall time covers process start, file read, module "
          "load, parse, typecheck, and emit; output is CLIF to a pipe; a single "
          "host and single session; variance and stdev are reported; no "
          "performance claim is made and no timing value is gated")


if __name__ == "__main__":
    main()
