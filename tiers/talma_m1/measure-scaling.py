#!/usr/bin/env python3
"""Compile-time scaling measurement for talma_m1.

Builds the m1 seed compiler from talma_m1/frozen.clif, generates single-file
and multi-module sources at three total definition counts, and times file-mode
compilation of each root under the 4 GB vmem cap with one warm-up and N=9
timed runs. Output is CLIF emitted to a pipe; wall time covers process start,
file read, module load, parse, typecheck, and emit. No throughput claim is made.
"""
import hashlib
import os
import shutil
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


def run_once(compiler, root, cap_kb):
    cmd = ["bash", "-c", 'ulimit -v "$1"; shift; exec "$@"', "bash",
           str(cap_kb), compiler, root]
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


def measure(label, compiler, root, cap_kb, runs):
    run_once(compiler, root, cap_kb)
    times = []
    out = b""
    for _ in range(runs):
        dt, out = run_once(compiler, root, cap_kb)
        times.append(dt)
    var = statistics.variance(times)
    print(f"{label} runs={runs} min={min(times):.6f} "
          f"median={statistics.median(times):.6f} max={max(times):.6f} "
          f"variance={var:.12f} stdev={statistics.stdev(times):.6f} "
          f"clif_bytes={len(out)} sha256={hashlib.sha256(out).hexdigest()}")


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    asm = os.path.join(root, "assembler", "target", "release", "talma_assembler")
    seed = os.path.join(root, "talma_m1", "frozen.clif")
    cap_kb = 4000000
    runs = 9
    for p in (asm, seed):
        if not os.path.isfile(p):
            raise SystemExit(f"missing: {p}")
    with tempfile.TemporaryDirectory(prefix="talma-m1-scale-") as d:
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
                    cap_kb, runs)
        for k in (10, 20, 40):
            per = 25
            mod_dir = os.path.join(d, f"mod_{k}")
            gen_modules(mod_dir, k, per)
            measure(f"modules K={k} per={per} total_defs={k*per}",
                    compiler, os.path.join(mod_dir, "main.talma"),
                    cap_kb, runs)


if __name__ == "__main__":
    main()
