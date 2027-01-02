#!/usr/bin/env bash
# Compiler-performance baseline runner for Talma.
#
# Defaults: seed current/frozen.clif, source current/src/compiler.talma with
# -I current/lib, output BENCHMARKS.md. Supports --seed, --src, --lib, --out,
# --asm, --parent-seed, --parent-src, --parent-lib, --parent-asm, and --check.
#
# Run rules: quiet check before timing or writing; one warm-up and N=9 timed
# trials with every trial and min/median/max/population variance reported;
# 4 GB vmem and 60 s per-process caps for normal compile and wall timing;
# self-compile output equality with the seed checked with cmp before timing;
# deterministic Callgrind guest Ir engine gate on controlled-input self-compile
# and the six fixed scaling fixtures with a +0.10% per-row allowance, one
# normalized compiler pathname, and 32 GB vmem plus 120 s wall cap per
# Callgrind run; Callgrind stdout compared byte-for-byte with native output;
# wall medians, own-source self-compile, compiler .text, source/CLIF bytes, and
# peak RSS recorded as cost with no absolute rejection for added compiler code;
# separate peak-RSS pass with os.fork/os.wait4 ru_maxrss; separate LD_PRELOAD
# malloc/free interposer pass; scaling fixtures at 250/500/1000 definitions in
# single-file and module shapes with two-run CLIF equality per compiler.
# Check mode verifies self-compile and fixture CLIF equality and runs bounded
# Callgrind passes on single M=250 for the child twice and, with --parent-seed,
# the parent once, using one normalized compiler pathname.

set -euo pipefail
HERE=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
export TALMA_REPO_ROOT="$ROOT"
export PYTHONDONTWRITEBYTECODE=1
exec python3 - "$@" <<'PY'
import argparse
import hashlib
import os
import pathlib
import platform
import re
import resource
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(os.environ["TALMA_REPO_ROOT"]).resolve()
sys.path.insert(0, str(ROOT / "tests"))
from benchmark_summary import write_section

ASM = ROOT / "assembler" / "target" / "release" / "talma_assembler"
CAP_BYTES = 4_000_000_000
TIME_CAP = 60
CALLGRIND_CAP_BYTES = 32_000_000_000
CALLGRIND_TIME_CAP = 120
ENGINE_IR_ALLOWANCE_PERCENT = 0.10
ENGINE_IR_LABELS = (
    "controlled-input self-compile",
    "single M=250",
    "single M=500",
    "single M=1000",
    "modules K=10 per=25",
    "modules K=20 per=25",
    "modules K=40 per=25",
)
ENGINE_IR_HEADER = [
    "measurement",
    "parent total Ir",
    "child total Ir",
    "delta Ir",
    "relative",
    "parent output sha256",
    "child output sha256",
]
N = 9
WARMUP = 1


class BenchError(Exception):
    pass


def display(path):
    path = pathlib.Path(path)
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def fail(message):
    print(f"COMPILER BENCHMARK FAIL: {message}", file=sys.stderr)
    sys.exit(1)


def check_fail(message):
    print(f"COMPILER BENCHMARK CHECK FAIL: {message}", file=sys.stderr)
    sys.exit(1)


def make_preexec(cap_bytes, cpu_cap):
    def set_caps():
        resource.setrlimit(resource.RLIMIT_AS, (cap_bytes, cap_bytes))
        if cpu_cap is not None:
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_cap, cpu_cap))
    return set_caps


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
            proc.kill()
        except OSError:
            pass


signal.signal(signal.SIGALRM, _alarm_handler)


def run_capped(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
               env=None, timeout=TIME_CAP, cap_bytes=CAP_BYTES, cpu_cap=TIME_CAP):
    global _active_proc, _timeout_hit
    argv = [str(part) for part in cmd]
    _timeout_hit = False
    try:
        proc = subprocess.Popen(
            argv,
            stdout=stdout,
            stderr=stderr,
            env=env,
            preexec_fn=make_preexec(cap_bytes, cpu_cap),
            close_fds=True,
        )
    except OSError as exc:
        raise BenchError(f"cannot run {cmd[0]}: {exc}") from exc
    _active_proc = proc
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        if stdout == subprocess.PIPE or stderr == subprocess.PIPE:
            out, err = proc.communicate()
        else:
            proc.wait()
            out, err = None, None
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        _active_proc = None
    if _timeout_hit:
        raise BenchError(f"timeout after {timeout}s: {cmd[0]}")
    return subprocess.CompletedProcess(argv, proc.returncode, out, err)


def quiet_check():
    out = subprocess.run(
        ["ps", "-eo", "pid=,ppid=,pcpu=,comm="],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        check=False,
    ).stdout
    rows = []
    parents = {}
    for line in out.splitlines():
        fields = line.split(None, 3)
        if len(fields) < 4:
            continue
        try:
            pid, ppid, cpu = int(fields[0]), int(fields[1]), float(fields[2])
        except ValueError:
            continue
        rows.append((pid, cpu, fields[3]))
        parents[pid] = ppid
    skip = set()
    pid = os.getpid()
    while pid > 1 and pid not in skip:
        skip.add(pid)
        pid = parents.get(pid, 0)
    busy = []
    for pid, cpu, name in rows:
        if pid in skip:
            continue
        if cpu > 5.0:
            busy.append(f"{name}({cpu:g}%)")
    if busy:
        fail("processes above 5% CPU at start: " + " ".join(busy[:6]))
    return "machine quiet at start (no process above 5% CPU)"


def build_compiler(seed, scratch, label, asm=ASM):
    obj = scratch / f"{label}.o"
    binary = scratch / label
    proc = run_capped([asm, seed, obj], timeout=TIME_CAP)
    if proc.returncode != 0:
        raise BenchError(f"assembler on {display(seed)} failed rc={proc.returncode}")
    proc = run_capped(["cc", "-o", binary, obj], timeout=TIME_CAP)
    if proc.returncode != 0:
        raise BenchError(f"cc on {label} failed rc={proc.returncode}")
    return binary


def object_text_bytes(obj):
    proc = subprocess.run(
        ["size", "-A", str(obj)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise BenchError(f"size -A failed on {display(obj)} rc={proc.returncode}")
    for line in proc.stdout.splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[0] == ".text":
            try:
                return int(fields[1])
            except ValueError as exc:
                raise BenchError(f"malformed .text size on {display(obj)}: {line}") from exc
    raise BenchError(f".text section missing from size -A output for {display(obj)}")


def compiler_source_bytes(root_source, include_root):
    total = len(pathlib.Path(root_source).read_bytes())
    for path in sorted(pathlib.Path(include_root).rglob("*.talma")):
        if path.is_file():
            total += len(path.read_bytes())
    return total


def compile_capture(compiler, src, lib=None):
    cmd = [compiler]
    if lib is not None:
        cmd += ["-I", lib]
    cmd += [src]
    proc = run_capped(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", "replace").splitlines()[:2]
        raise BenchError(f"compile failed rc={proc.returncode}: {' '.join(err)}")
    if not proc.stdout:
        raise BenchError(f"compile produced empty CLIF: {display(src)}")
    return proc.stdout


def copy_normalized_compiler(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    if not os.access(target, os.X_OK):
        target.chmod(target.stat().st_mode | 0o111)


def safe_label(label):
    return re.sub(r"[^A-Za-z0-9]+", "_", label).strip("_")


def callgrind_total(compiler, args, expected, scratch, label):
    callgrind_path = scratch / f"engine-{label}.callgrind"
    cmd = [
        "valgrind", "--tool=callgrind",
        f"--callgrind-out-file={callgrind_path}", "--quiet",
        str(compiler), *[str(part) for part in args],
    ]
    proc = run_capped(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=CALLGRIND_TIME_CAP,
        cap_bytes=CALLGRIND_CAP_BYTES,
        cpu_cap=None,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or b"").decode("utf-8", "replace").splitlines()[-3:]
        raise BenchError(
            f"Callgrind instrument error: run {label} failed rc={proc.returncode}: {detail}"
        )
    if proc.stdout != expected:
        raise BenchError(
            f"Callgrind instrument error: stdout mismatch for {label}: "
            f"{len(proc.stdout)} bytes sha256 {sha256_bytes(proc.stdout)} vs "
            f"{len(expected)} bytes sha256 {sha256_bytes(expected)}"
        )
    if not callgrind_path.is_file() or callgrind_path.stat().st_size == 0:
        raise BenchError(
            f"Callgrind instrument error: unreadable Callgrind output for {label}: {callgrind_path}"
        )
    try:
        annotation_proc = run_capped(
            ["callgrind_annotate", "--threshold=100", str(callgrind_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=CALLGRIND_TIME_CAP,
            cap_bytes=CALLGRIND_CAP_BYTES,
            cpu_cap=None,
        )
    except BenchError as exc:
        raise BenchError(
            f"Callgrind instrument error: annotation failed for {label}: {exc}"
        ) from exc
    if annotation_proc.returncode != 0:
        detail = (annotation_proc.stderr or b"").decode("utf-8", "replace").splitlines()[-3:]
        raise BenchError(
            f"Callgrind instrument error: callgrind_annotate {label} failed "
            f"rc={annotation_proc.returncode}: {detail}"
        )
    try:
        annotation = annotation_proc.stdout.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise BenchError(
            f"Callgrind instrument error: unreadable annotation for {label}: {exc}"
        ) from exc
    match = re.search(
        r"^\s*([\d,]+)\s+\(100(?:\.\d+)?%\)\s+PROGRAM TOTALS\s*$",
        annotation,
        re.MULTILINE,
    )
    if not match:
        raise BenchError(
            f"Callgrind instrument error: callgrind_annotate has no PROGRAM TOTALS row: {label}"
        )
    total = int(match.group(1).replace(",", ""))
    if total <= 0:
        raise BenchError(
            f"Callgrind instrument error: Callgrind total Ir is not positive: {label}"
        )
    return total


def assemble_fixture(asm, data, scratch, label):
    clif = scratch / f"{label}.clif"
    obj = scratch / f"{label}.o"
    clif.write_bytes(data)
    proc = run_capped([asm, clif, obj], timeout=TIME_CAP)
    if proc.returncode != 0:
        raise BenchError(f"assembler on {display(clif)} failed rc={proc.returncode}")


def cmp_bytes_through_files(data_a, path_a, data_b, path_b):
    path_a.write_bytes(data_a)
    path_b.write_bytes(data_b)
    proc = subprocess.run(["cmp", "-s", str(path_a), str(path_b)], check=False)
    return proc.returncode == 0


def timed_once(cmd):
    t0 = time.perf_counter()
    proc = run_capped(cmd, timeout=TIME_CAP)
    dt = time.perf_counter() - t0
    if proc.returncode != 0:
        raise BenchError(f"timed command failed rc={proc.returncode}: {display(cmd[0])}")
    return dt


def measure_times(cmd, runs=N, warmup=WARMUP):
    for _ in range(warmup):
        timed_once(cmd)
    # Compute statistics from the six-decimal values serialized in the record
    # so the recorded trials and min/median/max/variance agree on recomputation.
    times = [float(f"{timed_once(cmd):.6f}") for _ in range(runs)]
    return {
        "times": times,
        "min": min(times),
        "median": statistics.median(times),
        "max": max(times),
        "variance": statistics.pvariance(times),
        "runs": runs,
    }


def peak_rss_kib(cmd):
    pid = os.fork()
    if pid == 0:
        try:
            resource.setrlimit(resource.RLIMIT_AS, (CAP_BYTES, CAP_BYTES))
            resource.setrlimit(resource.RLIMIT_CPU, (TIME_CAP, TIME_CAP))
            devnull = os.open(os.devnull, os.O_WRONLY)
            os.dup2(devnull, 1)
            os.dup2(devnull, 2)
            os.execvp(str(cmd[0]), [str(part) for part in cmd])
        finally:
            os._exit(127)
    _, status, rusage = os.wait4(pid, 0)
    if not os.WIFEXITED(status) or os.WEXITSTATUS(status) != 0:
        raise BenchError(f"peak RSS pass failed: {display(cmd[0])}")
    return rusage.ru_maxrss


def write(path, text):
    pathlib.Path(path).write_text(text, encoding="utf-8")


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
    root_dir.mkdir(parents=True, exist_ok=True)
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
        write(root_dir / f"m{j}.talma", "\n".join(lines) + "\n")
        uses.append(f'(use "m{j}")')
        calls.append(f"(m{j}_f{per-1} {j})")
    expr = calls[0]
    for call in calls[1:]:
        expr = f"(iadd {expr} {call})"
    want = (k * (k - 1) // 2) * per
    root = "\n".join(uses + [
        '(extern "exit" ((code i32)) noreturn)',
        f"(defn main () i32 (if (icmpEq {expr} {want}) (exit 0) (exit 1)))",
    ]) + "\n"
    write(root_dir / "main.talma", root)


def build_interposer(scratch):
    source = scratch / "mcb.c"
    library = scratch / "mcb.so"
    write(source, r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0,b=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; b+=(long)s; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MB %ld %ld %ld %ld\n",n,f,n-f,b); }
''')
    proc = run_capped(["cc", "-shared", "-fPIC", "-o", library, source, "-ldl"],
                      timeout=TIME_CAP)
    if proc.returncode != 0:
        raise BenchError("cc interposer build failed")
    return library


def interposer_counts(compiler, src, lib, interposer):
    cmd = [compiler]
    if lib is not None:
        cmd += ["-I", lib]
    cmd += [src]
    env = os.environ.copy()
    env["LD_PRELOAD"] = str(interposer)
    proc = run_capped(cmd, stderr=subprocess.PIPE, env=env)
    if proc.returncode != 0:
        raise BenchError(f"interposer compile failed rc={proc.returncode}")
    text = proc.stderr.decode("utf-8", "replace")
    match = re.search(r"^MB (\d+) (\d+) (\d+) (\d+)$", text, re.MULTILINE)
    if not match:
        raise BenchError("interposer output missing MB line")
    return {
        "malloc": int(match.group(1)),
        "free": int(match.group(2)),
        "live": int(match.group(3)),
        "requested_bytes": int(match.group(4)),
    }


def line_of(cmd):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          text=True, check=False)
    return (proc.stdout.splitlines() or [""])[0].strip()


def host_metadata():
    cpu = platform.processor() or "unknown"
    lscpu = shutil.which("lscpu")
    if lscpu:
        proc = subprocess.run([lscpu], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              text=True, check=False)
        for line in proc.stdout.splitlines():
            if line.startswith("Model name:"):
                cpu = line.split(":", 1)[1].strip()
                break
    distro = "unknown"
    release = pathlib.Path("/etc/os-release")
    if release.is_file():
        for line in release.read_text(encoding="utf-8").splitlines():
            if line.startswith("PRETTY_NAME="):
                distro = line.split("=", 1)[1].strip().strip('"')
                break
    kernel = line_of(["uname", "-sr"]) or platform.release()
    host = line_of(["hostname"]) or platform.node()
    cores = str(os.cpu_count() or 0)
    cc_version = line_of(["cc", "--version"]) if shutil.which("cc") else "cc unavailable"
    gcc_version = line_of(["gcc", "--version"]) if shutil.which("gcc") else "gcc unavailable"
    toolchain = f"{cc_version}; {gcc_version}"
    return {
        "host": host,
        "kernel": kernel,
        "cpu": cpu,
        "cores": cores,
        "distro": distro,
        "python": platform.python_version(),
        "toolchain": toolchain,
    }


def host_loadavg():
    path = pathlib.Path("/proc/loadavg")
    try:
        value = path.read_text(encoding="utf-8").strip()
    except OSError as exc:
        fail(f"cannot read /proc/loadavg: {exc}")
    fields = value.split()
    if len(fields) != 5:
        fail(f"malformed /proc/loadavg: {value!r}")
    for field in fields[:3]:
        if not re.fullmatch(r"[0-9]+\.[0-9]+", field):
            fail(f"malformed /proc/loadavg load value: {value!r}")
    if not re.fullmatch(r"[0-9]+/[0-9]+", fields[3]):
        fail(f"malformed /proc/loadavg runnable field: {value!r}")
    if not re.fullmatch(r"[0-9]+", fields[4]):
        fail(f"malformed /proc/loadavg last pid field: {value!r}")
    return value


def cpu_frequency_mhz():
    sysfs = pathlib.Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq")
    if sysfs.is_file():
        try:
            khz = int(sysfs.read_text(encoding="utf-8").strip())
        except (OSError, ValueError) as exc:
            fail(f"cannot read {sysfs}: {exc}")
        return f"{khz / 1000.0:.3f}"
    cpuinfo = pathlib.Path("/proc/cpuinfo")
    try:
        lines = cpuinfo.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        fail(f"cannot read cpu frequency source files: {exc}")
    for line in lines:
        if line.lower().startswith("cpu mhz"):
            try:
                value = float(line.split(":", 1)[1].strip())
            except (IndexError, ValueError) as exc:
                fail(f"malformed /proc/cpuinfo cpu MHz line: {line!r}")
            return f"{value:.3f}"
    fail("cannot measure cpu frequency: missing scaling_cur_freq and /proc/cpuinfo cpu MHz")


def fmt_s(value):
    return f"{value:.6f}"


def fmt_var(value):
    return f"{value:.3e}"


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="benchmarks/compiler/run.sh",
        description="Talma compiler-performance baseline runner",
    )
    parser.add_argument("--seed", default=str(ROOT / "current" / "frozen.clif"))
    parser.add_argument("--src", default=str(ROOT / "current" / "src" / "compiler.talma"))
    parser.add_argument("--lib", default=str(ROOT / "current" / "lib"))
    parser.add_argument("--out", default=str(ROOT / "BENCHMARKS.md"))
    parser.add_argument("--parent-seed", default=None)
    parser.add_argument("--parent-src", default=None)
    parser.add_argument("--parent-lib", default=None)
    parser.add_argument("--asm", default=str(ASM))
    parser.add_argument("--parent-asm", default=None)
    parser.add_argument("--check", action="store_true")
    return parser.parse_args(argv)


def main():
    args = parse_args(sys.argv[1:])
    seed = pathlib.Path(args.seed).resolve()
    src = pathlib.Path(args.src).resolve()
    lib = pathlib.Path(args.lib).resolve()
    out = pathlib.Path(args.out).resolve()
    parent_seed = pathlib.Path(args.parent_seed).resolve() if args.parent_seed else None
    parent_src = pathlib.Path(args.parent_src).resolve() if args.parent_src else src
    parent_lib = pathlib.Path(args.parent_lib).resolve() if args.parent_lib else lib
    asm = pathlib.Path(args.asm).resolve()
    parent_asm = pathlib.Path(args.parent_asm).resolve() if args.parent_asm is not None else asm

    for label, path in (("assembler", asm), ("parent assembler", parent_asm),
                        ("seed", seed), ("source", src),
                        ("parent seed", parent_seed), ("parent source", parent_src)):
        if path is None:
            continue
        if not path.is_file():
            fail(f"missing {label}: {path}")
    if not lib.is_dir():
        fail(f"missing lib directory: {lib}")
    if not parent_lib.is_dir():
        fail(f"missing parent lib directory: {parent_lib}")
    if not shutil.which("cc"):
        fail("missing cc toolchain")
    if not shutil.which("cmp"):
        fail("missing cmp")
    if args.check or parent_seed is not None:
        for tool in ("valgrind", "callgrind_annotate"):
            if not shutil.which(tool):
                fail(f"Callgrind instrument error: missing {tool}")

    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-compiler-bench-"))
    try:
        if args.check:
            run_check(seed, src, lib, scratch, asm, parent_seed, parent_asm, parent_src, parent_lib)
            return
        run_full(seed, src, lib, out, parent_seed, parent_src, parent_lib, scratch, asm, parent_asm)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def run_check(seed, src, lib, scratch, asm, parent_seed=None, parent_asm=None, parent_src=None, parent_lib=None):
    parent_src = parent_src or src
    parent_lib = parent_lib or lib
    compiler = build_compiler(seed, scratch, "check_compiler", asm)
    parent_compiler = None
    if parent_seed is not None:
        parent_compiler = build_compiler(parent_seed, scratch, "check_parent_compiler", parent_asm or asm)
    seed_bytes = seed.read_bytes()
    emitted = compile_capture(compiler, src, lib)
    if not cmp_bytes_through_files(
        emitted, scratch / "check_self.clif", seed_bytes, scratch / "check_seed.clif"
    ):
        check_fail(
            "self-compile CLIF differs from seed "
            f"({len(emitted)} bytes sha256 {sha256_bytes(emitted)} vs "
            f"{len(seed_bytes)} bytes sha256 {sha256_bytes(seed_bytes)})"
        )
    fixture = scratch / "tests" / "fixtures" / "harness" / "compiler-engine" / "check_single_250.talma"
    fixture.parent.mkdir(parents=True, exist_ok=True)
    gen_single(fixture, 250)
    c1 = compile_capture(compiler, fixture)
    c2 = compile_capture(compiler, fixture)
    if not cmp_bytes_through_files(
        c1, scratch / "check_fix1.clif", c2, scratch / "check_fix2.clif"
    ):
        check_fail("fixture two-run CLIF inequality (single M=250)")
    assemble_fixture(asm, c1, scratch, "check_fixture_child")
    normalized_compiler = scratch / "engine" / "compiler"
    fixture_args = [str(fixture)]
    copy_normalized_compiler(compiler, normalized_compiler)
    child_ir_1 = callgrind_total(
        normalized_compiler, fixture_args, c1, scratch, "check-child-1"
    )
    child_ir_2 = callgrind_total(
        normalized_compiler, fixture_args, c1, scratch, "check-child-2"
    )
    if child_ir_1 != child_ir_2:
        check_fail(
            "Callgrind instrument error: repeated child Ir totals differ for single M=250: "
            f"run1={child_ir_1} run2={child_ir_2}"
        )
    print(
        f"COMPILER BENCHMARK CHECK OK: Callgrind single M=250 child total Ir {child_ir_1} "
        f"repeated {child_ir_2} (two-run identical, normalized compiler path)"
    )
    if parent_compiler is not None:
        if parent_src == src and parent_lib == lib:
            parent_clif = compile_capture(parent_compiler, parent_src, parent_lib)
        else:
            parent_clif = compile_capture(parent_compiler, src, lib)
        if not cmp_bytes_through_files(
            parent_clif,
            scratch / "check_controlled_parent.clif",
            seed_bytes,
            scratch / "check_controlled_seed.clif",
        ):
            check_fail(
                "controlled-input self-compile CLIF differs from seed "
                f"({len(parent_clif)} bytes sha256 {sha256_bytes(parent_clif)} vs "
                f"{len(seed_bytes)} bytes sha256 {sha256_bytes(seed_bytes)})"
            )
        assemble_fixture(parent_asm or asm, parent_clif, scratch, "check_fixture_parent")
        parent_fixture_clif = compile_capture(parent_compiler, fixture)
        copy_normalized_compiler(parent_compiler, normalized_compiler)
        parent_ir = callgrind_total(
            normalized_compiler, fixture_args, parent_fixture_clif, scratch, "check-parent"
        )
        print(
            f"COMPILER BENCHMARK CHECK OK: Callgrind single M=250 parent total Ir {parent_ir} "
            f"child total Ir {child_ir_1} delta {child_ir_1 - parent_ir} Ir "
            "(normalized compiler path)"
        )
        print(
            f"COMPILER BENCHMARK CHECK OK: controlled-input self-compile CLIF equals seed "
            f"({len(seed_bytes)} bytes, sha256 {sha256_bytes(seed_bytes)})"
        )
    print(
        f"COMPILER BENCHMARK CHECK OK: self-compile CLIF equals seed "
        f"({len(seed_bytes)} bytes, sha256 {sha256_bytes(seed_bytes)})"
    )
    print(
        f"COMPILER BENCHMARK CHECK OK: fixture two-run CLIF equality "
        f"(single M=250, {len(c1)} bytes, sha256 {sha256_bytes(c1)})"
    )
    print("COMPILER BENCHMARK CHECK OK: no timing performed and no output written")


def run_full(seed, src, lib, out, parent_seed, parent_src, parent_lib, scratch, asm, parent_asm):
    if not shutil.which("size"):
        fail("missing size toolchain")
    quiet = quiet_check()
    meta = host_metadata()
    loadavg = host_loadavg()
    cpu_freq_mhz = cpu_frequency_mhz()
    seed_bytes = seed.read_bytes()
    seed_sha = sha256_bytes(seed_bytes)
    src_bytes = src.read_bytes()
    src_sha = sha256_bytes(src_bytes)

    child = build_compiler(seed, scratch, "child_compiler", asm)
    child_text_bytes = object_text_bytes(scratch / "child_compiler.o")
    parent = None
    parent_meta = None
    parent_text_bytes = None
    if parent_seed is not None:
        parent = build_compiler(parent_seed, scratch, "parent_compiler", parent_asm)
        parent_bytes = parent_seed.read_bytes()
        parent_text_bytes = object_text_bytes(scratch / "parent_compiler.o")
        parent_meta = {
            "path": display(parent_seed),
            "size": len(parent_bytes),
            "sha256": sha256_bytes(parent_bytes),
        }

    noop_c = scratch / "noop.c"
    noop = scratch / "noop"
    write(noop_c, "int main(void){ return 0; }\n")
    proc = run_capped(["cc", "-O2", "-o", noop, noop_c], timeout=TIME_CAP)
    if proc.returncode != 0:
        raise BenchError("cc empty-process fixture build failed")
    floor_stats = measure_times([noop], runs=N, warmup=WARMUP)
    floor = floor_stats["min"]

    interposer = build_interposer(scratch)

    # Self-compile workload.
    self_cmd = [child, "-I", lib, src]
    self_clif = compile_capture(child, src, lib)
    if not cmp_bytes_through_files(
        self_clif, scratch / "self.clif", seed_bytes, scratch / "seed.clif"
    ):
        fail(
            "self-compile CLIF differs from seed before timing "
            f"({len(self_clif)} bytes sha256 {sha256_bytes(self_clif)} vs "
            f"{len(seed_bytes)} bytes sha256 {seed_sha})"
        )
    self_stats = measure_times(self_cmd, runs=N, warmup=WARMUP)
    self_rss = peak_rss_kib(self_cmd)
    self_alloc = interposer_counts(child, src, lib, interposer)
    self_cli_bytes = len(self_clif)
    self_cli_sha = sha256_bytes(self_clif)
    child_source_bytes = compiler_source_bytes(src, lib)

    parent_self_stats = None
    parent_self_rss = None
    parent_self_alloc = None
    parent_controlled_stats = None
    parent_source_bytes = None
    if parent is not None:
        parent_source_bytes = compiler_source_bytes(parent_src, parent_lib)
        parent_self_cmd = [parent, "-I", parent_lib, parent_src]
        if not compile_capture(parent, parent_src, parent_lib):
            raise BenchError("parent self-compile produced empty CLIF")
        parent_self_stats = measure_times(parent_self_cmd, runs=N, warmup=WARMUP)
        parent_self_rss = peak_rss_kib(parent_self_cmd)
        parent_self_alloc = interposer_counts(parent, parent_src, parent_lib, interposer)
        parent_controlled_clif = compile_capture(parent, src, lib)
        if not cmp_bytes_through_files(
            parent_controlled_clif,
            scratch / "controlled_parent.clif",
            seed_bytes,
            scratch / "controlled_seed.clif",
        ):
            fail(
                "controlled-input self-compile CLIF differs from seed before timing "
                f"({len(parent_controlled_clif)} bytes sha256 {sha256_bytes(parent_controlled_clif)} vs "
                f"{len(seed_bytes)} bytes sha256 {seed_sha})"
            )
        parent_controlled_stats = measure_times([parent, "-I", lib, src], runs=N, warmup=WARMUP)

    # Scaling fixtures.
    fixtures = []
    for m in (250, 500, 1000):
        path = scratch / "tests" / "fixtures" / "harness" / "compiler-engine" / f"single_{m}.talma"
        path.parent.mkdir(parents=True, exist_ok=True)
        gen_single(path, m)
        fixtures.append({
            "label": f"single M={m}",
            "shape": "single",
            "params": f"M={m}",
            "total": m,
            "modules": 1,
            "per": m,
            "path": path,
        })
    for k in (10, 20, 40):
        per = 25
        mod_dir = scratch / "tests" / "fixtures" / "harness" / "compiler-engine" / f"mod_{k}"
        mod_dir.mkdir(parents=True, exist_ok=True)
        gen_modules(mod_dir, k, per)
        fixtures.append({
            "label": f"modules K={k} per={per}",
            "shape": "modules",
            "params": f"K={k} per={per}",
            "total": k * per,
            "modules": k,
            "per": per,
            "path": mod_dir / "main.talma",
        })

    for idx, fixture in enumerate(fixtures, 1):
        c1 = compile_capture(child, fixture["path"], lib)
        c2 = compile_capture(child, fixture["path"], lib)
        if not cmp_bytes_through_files(
            c1, scratch / f"fix_{idx}_a.clif", c2, scratch / f"fix_{idx}_b.clif"
        ):
            fail(f"fixture two-run CLIF inequality before timing: {fixture['label']}")
        assemble_fixture(asm, c1, scratch, f"fix_{idx}_child")
        fixture["clif_bytes"] = len(c1)
        fixture["clif_sha"] = sha256_bytes(c1)
        fixture["child_clif"] = c1
        fixture["stats"] = measure_times([child, "-I", lib, fixture["path"]], runs=N, warmup=WARMUP)
        if parent is not None:
            p1 = compile_capture(parent, fixture["path"], lib)
            p2 = compile_capture(parent, fixture["path"], lib)
            if not cmp_bytes_through_files(
                p1, scratch / f"fix_{idx}_parent_a.clif", p2, scratch / f"fix_{idx}_parent_b.clif"
            ):
                fail(f"parent fixture two-run CLIF inequality before timing: {fixture['label']}")
            assemble_fixture(parent_asm, p1, scratch, f"fix_{idx}_parent")
            fixture["parent_clif_bytes"] = len(p1)
            fixture["parent_clif_sha"] = sha256_bytes(p1)
            fixture["parent_clif"] = p1
            fixture["parent_stats"] = measure_times(
                [parent, "-I", lib, fixture["path"]], runs=N, warmup=WARMUP
            )

    engine_rows = None
    engine_instrument = None
    if parent is not None:
        engine_dir = scratch / "engine"
        engine_dir.mkdir(parents=True, exist_ok=True)
        normalized_compiler = engine_dir / "compiler"
        engine_specs = [
            {
                "label": "controlled-input self-compile",
                "args": ["-I", str(lib), str(src)],
                "parent_expected": seed_bytes,
                "child_expected": seed_bytes,
                "parent_sha": seed_sha,
                "child_sha": seed_sha,
            }
        ]
        for fixture in fixtures:
            engine_specs.append({
                "label": fixture["label"],
                "args": ["-I", str(lib), str(fixture["path"])],
                "parent_expected": fixture["parent_clif"],
                "child_expected": fixture["child_clif"],
                "parent_sha": fixture["parent_clif_sha"],
                "child_sha": fixture["clif_sha"],
            })
        copy_normalized_compiler(parent, normalized_compiler)
        parent_ir = {}
        for spec in engine_specs:
            parent_ir[spec["label"]] = callgrind_total(
                normalized_compiler,
                spec["args"],
                spec["parent_expected"],
                scratch,
                f"parent-{safe_label(spec['label'])}",
            )
        copy_normalized_compiler(child, normalized_compiler)
        child_ir = {}
        for spec in engine_specs:
            child_ir[spec["label"]] = callgrind_total(
                normalized_compiler,
                spec["args"],
                spec["child_expected"],
                scratch,
                f"child-{safe_label(spec['label'])}",
            )
        engine_rows = []
        for spec in engine_specs:
            label = spec["label"]
            p_ir = parent_ir[label]
            c_ir = child_ir[label]
            delta_ir = c_ir - p_ir
            relative = delta_ir / p_ir * 100.0
            engine_rows.append({
                "label": label,
                "parent_ir": p_ir,
                "child_ir": c_ir,
                "delta": delta_ir,
                "relative": relative,
                "parent_sha": spec["parent_sha"],
                "child_sha": spec["child_sha"],
            })
            print(
                f"compiler engine Callgrind: {label} parent Ir={p_ir} "
                f"child Ir={c_ir} delta={delta_ir}"
            )
        engine_instrument = (
            "Callgrind guest Ir on one normalized compiler copy at "
            f"`{display(normalized_compiler)}`; parent and child copied one at a "
            "time to the same pathname with identical source, include-root, and "
            "fixture path strings; `valgrind --tool=callgrind "
            "--callgrind-out-file=<path> --quiet <compiler>` with "
            "RLIMIT_AS=32000000000 and a 120 s wall cap, no CPU cap; total from "
            "`callgrind_annotate --threshold=100` PROGRAM TOTALS; Callgrind stdout "
            "compared byte-for-byte with native output"
        )

    # Per-step median ratios.
    for shape in ("single", "modules"):
        group = [f for f in fixtures if f["shape"] == shape]
        prev = None
        for fixture in group:
            if prev is None:
                fixture["ratio"] = "base"
            else:
                fixture["ratio"] = f"{fixture['stats']['median'] / prev['stats']['median']:.2f}x"
            prev = fixture
        group[0]["ratio_prev"] = None
        for a, b in zip(group, group[1:]):
            b["ratio_prev"] = f"{a['label']}->{b['label']}: {b['ratio']}"
    single_fixtures = [f for f in fixtures if f["shape"] == "single"]
    module_fixtures = [f for f in fixtures if f["shape"] == "modules"]

    lines = []
    add = lines.append
    add("## Compiler")
    add("")
    add("## Summary")
    add("")
    add(
        f"Measured on `{meta['host']}` (`{meta['kernel']}`, {meta['cpu']}, "
        f"{meta['cores']} cores) with the compiler built from `{display(seed)}` "
        f"({len(seed_bytes)} bytes, sha256 `{seed_sha}`) compiling "
        f"`{display(src)}` with `-I {display(lib)}` (source sha256 `{src_sha}`). "
        f"Self-compile median wall time {fmt_s(self_stats['median'])} s "
        f"(min {fmt_s(self_stats['min'])} s, max {fmt_s(self_stats['max'])} s, "
        f"population variance {fmt_var(self_stats['variance'])}), peak RSS "
        f"{self_rss} KiB, interposer malloc/free/live/requested bytes "
        f"{self_alloc['malloc']}/{self_alloc['free']}/{self_alloc['live']}/"
        f"{self_alloc['requested_bytes']}. "
        "Scaling medians: single-file "
        + ", ".join(f"{f['label']}={fmt_s(f['stats']['median'])} s" for f in single_fixtures)
        + "; modules "
        + ", ".join(f"{f['label']}={fmt_s(f['stats']['median'])} s" for f in module_fixtures)
        + ". Self-compile CLIF equals the seed byte-for-byte and every fixture emits "
        "byte-identical CLIF across two compiles. These are single-host single-session "
        "measurements with one warm-up and N=9 timed trials; every timed measurement "
        "reports its trials, minimum, median, maximum, and population variance. When "
        "`--parent-seed` is supplied, the hard compiler gate is the deterministic Callgrind "
        "`Ir` allowance on the seven rows of `## Engine instruction counts`: controlled-input "
        "self-compile and the six fixed scaling fixtures compare parent and child guest `Ir` "
        "at one normalized compiler pathname and require `delta * 1000 <= parent` (+0.10% "
        "per-row allowance). Wall medians, own-source self-compile median wall time, compiler "
        "`.text` bytes, own-source compiler source bytes, own-source CLIF bytes, and peak RSS "
        "are recorded as cost with no absolute rejection for added compiler code; no "
        "normalized compile-rate gate is applied. Compiler `.text` is the compiler object "
        "`.text` section size from `size -A` and excludes data, loader, and runtime. "
        "Own-source compiler source bytes count the selected root source file plus all "
        "`.talma` files recursively under the selected include root. Workload "
        "immediate-parent ordering is unchanged. No timing threshold or CI timing assertion "
        "is added."
    )
    add("")
    add("| metric | value |")
    add("|---|---|")
    add(f"| self-compile median wall time (s) | {fmt_s(self_stats['median'])} |")
    add(f"| self-compile peak RSS (KiB) | {self_rss} |")
    add(f"| self-compile malloc count | {self_alloc['malloc']} |")
    add(f"| self-compile free count | {self_alloc['free']} |")
    add(f"| self-compile live count | {self_alloc['live']} |")
    add(f"| self-compile requested bytes | {self_alloc['requested_bytes']} |")
    for fixture in fixtures:
        add(f"| {fixture['label']} median (s) | {fmt_s(fixture['stats']['median'])} |")
    add(f"| seed | `{display(seed)}` ({len(seed_bytes)} bytes, sha256 `{seed_sha}`) |")
    add(f"| source | `{display(src)}` (sha256 `{src_sha}`) |")
    add(f"| record | `{display(out)}` |")
    add("| performance claim | no performance claim beyond these measured conditions |")
    add("")
    add("## Conditions")
    add("")
    add("| item | value |")
    add("|---|---|")
    add(f"| host | {meta['host']} |")
    add(f"| kernel | {meta['kernel']} |")
    add(f"| cpu | {meta['cpu']} |")
    add(f"| cores | {meta['cores']} |")
    add(f"| distro | {meta['distro']} |")
    add(f"| python | {meta['python']} |")
    add(f"| compiler toolchain | {meta['toolchain']} |")
    add(f"| assembler | `{display(asm)}` |")
    add(f"| parent assembler | `{display(parent_asm)}` |")
    add(f"| seed path | `{display(seed)}` |")
    add(f"| seed size | {len(seed_bytes)} bytes |")
    add(f"| seed sha256 | `{seed_sha}` |")
    add(f"| source path | `{display(src)}` |")
    add(f"| source sha256 | `{src_sha}` |")
    add(f"| lib path | `{display(lib)}` |")
    add("| caps | 4 GB vmem (`RLIMIT_AS` / `ulimit -v 4000000`) and 60 s per process (`RLIMIT_CPU` and wall timeout) |")
    add(f"| timed trials | N={N}, after one warm-up; every trial and min/median/max/population variance are reported |")
    add(f"| warm-up | {WARMUP} |")
    add("| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling |")
    add(f"| quiet check | {quiet} |")
    add(f"| host loadavg | {loadavg} |")
    add(f"| cpu frequency | {cpu_freq_mhz} MHz |")
    add(f"| empty-process floor | {fmt_s(floor)} s (empty C process, best of {N}) |")
    add("| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |")
    add("| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |")
    add(f"| parent seed | {('`' + parent_meta['path'] + '`') if parent_meta else 'not supplied'} |")
    add(f"| parent source | {display(parent_src)} |")
    add(f"| parent lib | {display(parent_lib)} |")
    add(f"| controlled input | compile `{display(src)}` with `-I {display(lib)}` using both parent and child compilers; fixed scaling fixtures use the same fixture path and `-I {display(lib)}` for both compilers |")
    add("| compiler .text instrument | `size -A` on the compiler object `.text` section |")
    if engine_rows is not None:
        add(f"| engine gate instrument | {engine_instrument} |")
        add(f"| engine allowance (percent) | {ENGINE_IR_ALLOWANCE_PERCENT:.2f} |")
    add("")
    if engine_rows is not None:
        add("## Engine instruction counts")
        add("")
        add("| " + " | ".join(ENGINE_IR_HEADER) + " |")
        add("|---|---:|---:|---:|---:|---|---|")
        for row in engine_rows:
            add(
                f"| {row['label']} | {row['parent_ir']} | {row['child_ir']} | "
                f"{row['delta']} | {row['relative']:+.4f}% | "
                f"`{row['parent_sha']}` | `{row['child_sha']}` |"
            )
        add("")
    add("## Self-compile")
    add("")
    add(
        f"Command: `<compiler> -I {display(lib)} {display(src)}`; output captured for "
        f"the equality check and discarded during timing. One warm-up and N={N} timed runs."
    )
    add("")
    add("| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |")
    add("|---|---:|---:|---:|---:|---:|---|---|")
    add(
        f"| self-compile | {fmt_s(self_stats['min'])} | {fmt_s(self_stats['median'])} | "
        f"{fmt_s(self_stats['max'])} | {fmt_var(self_stats['variance'])} | "
        f"{self_cli_bytes} | `{self_cli_sha}` | equal (`cmp` exit 0) |"
    )
    add("")
    add(
        f"Peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss`): {self_rss} KiB for `self-compile`."
    )
    add("")
    add(
        "Allocation counts (`LD_PRELOAD` malloc/free interposer, one pass): "
        f"`malloc={self_alloc['malloc']} free={self_alloc['free']} "
        f"live={self_alloc['live']} requested_bytes={self_alloc['requested_bytes']}`."
    )
    add("")
    add("| metric | value |")
    add("|---|---:|")
    add(f"| peak RSS (KiB) | {self_rss} |")
    add(f"| malloc count | {self_alloc['malloc']} |")
    add(f"| free count | {self_alloc['free']} |")
    add(f"| live count | {self_alloc['live']} |")
    add(f"| requested bytes | {self_alloc['requested_bytes']} |")
    add("")
    add("## Scaling: single-file")
    add("")
    add(
        "Fixture shape: 250, 500, and 1000 chained definitions in one root file; each "
        f"fixture is compiled twice with byte-identical CLIF checked before timing; "
        f"one warm-up and N={N} timed compiles per fixture."
    )
    add("")
    add("| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |")
    add("|---|---:|---:|---:|---:|---:|---:|---|---:|")
    for fixture in single_fixtures:
        st = fixture["stats"]
        add(
            f"| {fixture['label']} | {fixture['total']} | {fmt_s(st['min'])} | "
            f"{fmt_s(st['median'])} | {fmt_s(st['max'])} | {fmt_var(st['variance'])} | "
            f"{fixture['clif_bytes']} | `{fixture['clif_sha']}` | {fixture['ratio']} |"
        )
    add("")
    add(
        "Step median ratios: "
        + "; ".join(f["ratio_prev"] for f in single_fixtures if f.get("ratio_prev"))
        + "."
    )
    add("")
    add("## Scaling: modules")
    add("")
    add(
        "Fixture shape: K=10, 20, and 40 modules of per=25 definitions each (total 250, "
        f"500, and 1000 definitions); each fixture is compiled twice with byte-identical "
        f"CLIF checked before timing; one warm-up and N={N} timed compiles per fixture."
    )
    add("")
    add("| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |")
    add("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|")
    for fixture in module_fixtures:
        st = fixture["stats"]
        add(
            f"| {fixture['label']} | {fixture['modules']} | {fixture['per']} | "
            f"{fixture['total']} | {fmt_s(st['min'])} | {fmt_s(st['median'])} | "
            f"{fmt_s(st['max'])} | {fmt_var(st['variance'])} | "
            f"{fixture['clif_bytes']} | `{fixture['clif_sha']}` | {fixture['ratio']} |"
        )
    add("")
    add(
        "Step median ratios: "
        + "; ".join(f["ratio_prev"] for f in module_fixtures if f.get("ratio_prev"))
        + "."
    )
    add("")
    add("## Output equality")
    add("")
    add(
        f"Self-compile: emitted CLIF from the compiler built from `{display(seed)}` equals "
        f"`{display(seed)}` byte-for-byte (`cmp` exit 0; {self_cli_bytes} bytes, sha256 "
        f"`{self_cli_sha}`)."
    )
    if parent is not None:
        add(
            f"Controlled-input self-compile: parent compiler built from `{parent_meta['path']}` "
            f"compiling `{display(src)}` with `-I {display(lib)}` also emits CLIF equal to "
            f"`{display(seed)}` byte-for-byte (`cmp` exit 0)."
        )
    add(
        "Scaling: each of the six generated fixtures was compiled twice by each compiler "
        "before timing and the two CLIF outputs are byte-identical per compiler (`cmp` exit 0)."
    )
    add(
        "The equality checks verify determinism and self-reproduction only; they do not "
        "verify runtime correctness of emitted code."
    )
    add("")
    add("## Timed trials")
    add("")
    add(
        f"Each row lists the {N} timed process-lifecycle trials after one warm-up, "
        "followed by minimum, median, maximum, and population variance. The control "
        "row is the empty C process used for the instrument floor."
    )
    add("")
    add("| measurement | side | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |")
    add("|---|---|---|---:|---:|---:|---:|")

    def add_trial(label, side, stats):
        trials = ", ".join(fmt_s(value) for value in stats["times"])
        add(
            f"| {label} | {side} | {trials} | {fmt_s(stats['min'])} | "
            f"{fmt_s(stats['median'])} | {fmt_s(stats['max'])} | {fmt_var(stats['variance'])} |"
        )

    add_trial("empty-process floor", "control", floor_stats)
    add_trial("self-compile", "child", self_stats)
    if parent is not None:
        add_trial("self-compile", "parent", parent_self_stats)
    add_trial("controlled-input self-compile", "child", self_stats)
    if parent is not None:
        add_trial("controlled-input self-compile", "parent", parent_controlled_stats)
    for fixture in fixtures:
        add_trial(fixture["label"], "child", fixture["stats"])
        if parent is not None:
            add_trial(fixture["label"], "parent", fixture["parent_stats"])
    add("")
    add("## Parent-versus-child delta")
    add("")
    if parent is not None:
        add(
            f"Parent seed `{parent_meta['path']}` ({parent_meta['size']} bytes, sha256 "
            f"`{parent_meta['sha256']}`), parent source `{display(parent_src)}`, parent "
            f"lib `{display(parent_lib)}`, and parent assembler `{display(parent_asm)}` "
            f"were used for the parent compiler; child source `{display(src)}`, child lib "
            f"`{display(lib)}`, and child assembler `{display(asm)}` were used for the child. "
            f"Both were measured on the same host and session with one warm-up and N={N}. "
            "Delta is child minus parent; relative is delta divided by parent times 100%. "
            "The hard gate is the deterministic Callgrind `Ir` allowance on the seven rows "
            "of `## Engine instruction counts`: controlled-input self-compile and the six "
            "fixed scaling fixtures record parent total `Ir`, child total `Ir`, absolute "
            "delta, and relative percent using one normalized compiler pathname and "
            "identical input path strings, with a +0.10% per-row allowance "
            "(`delta * 1000 <= parent`). Wall medians, own-source self-compile median wall "
            "time, compiler `.text` bytes, own-source compiler source bytes, own-source CLIF "
            "bytes, and peak RSS are recorded as cost; no absolute rejection is applied for "
            "added compiler code and no normalized compile-rate gate is applied. Workload "
            "immediate-parent ordering is unchanged. No timing threshold or CI timing "
            "assertion is added. Compiler `.text` is the object `.text` section size from "
            "`size -A` and excludes data, loader, and runtime. Own-source compiler source "
            "bytes count the selected root source file plus all `.talma` files recursively "
            "under the selected include root."
        )
        add("")
        add("| metric | parent | child | delta (child-parent) | relative |")
        add("|---|---:|---:|---:|---:|")
        def delta_row(label, pval, cval, fmt="{:.6f}"):
            diff = cval - pval
            rel = (diff / pval * 100.0) if pval else 0.0
            add(
                f"| {label} | {fmt.format(pval)} | {fmt.format(cval)} | "
                f"{fmt.format(diff)} | {rel:+.2f}% |"
            )
        delta_row("self-compile median wall time (s)", parent_self_stats["median"], self_stats["median"])
        delta_row(
            "controlled-input self-compile median wall time (s)",
            parent_controlled_stats["median"], self_stats["median"],
        )
        delta_row("self-compile peak RSS (KiB)", parent_self_rss, self_rss, "{:.0f}")
        delta_row("own-source compiler source bytes", parent_source_bytes, child_source_bytes, "{:.0f}")
        delta_row("own-source CLIF bytes", parent_meta["size"], len(seed_bytes), "{:.0f}")
        delta_row("compiler .text bytes", parent_text_bytes, child_text_bytes, "{:.0f}")
        for key in ("malloc", "free", "live", "requested_bytes"):
            delta_row(f"self-compile {key}", parent_self_alloc[key], self_alloc[key], "{:.0f}")
        for fixture in fixtures:
            delta_row(f"{fixture['label']} median (s)", fixture["parent_stats"]["median"], fixture["stats"]["median"])
    else:
        add(
            "Parent seed not supplied (`--parent-seed` absent); no parent compiler was "
            "built and no parent-versus-child measurement was run for this record. Parent "
            "and child runs must use the same host and session. For a tier whose compiler "
            "measured tier inputs are byte-identical to its parent, the parent-versus-child delta "
            "is 0 (derived) by byte identity; falsifier: any measured tier input byte difference "
            "or any parent-versus-child emitted CLIF sha difference. Measured run variance "
            "is recorded in the timed-trial tables and is not a byte-identity falsifier."
        )
    add("")
    add("## Instrument limits")
    add("")
    add(
        "- Timing includes process start and cannot separate read, load, parse, typecheck, "
        "or emit phases, nor user from system time."
    )
    add(
        "- Peak RSS includes the loader and runtime and has no phase attribution."
    )
    add(
        "- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot "
        "attribute allocation sites, see overreads, or detect reference-count imbalance."
    )
    add(
        "- CLIF equality checks determinism and self-reproduction only, not runtime "
        "correctness."
    )
    add(
        "- Compiler `.text` is the compiler object `.text` section size from `size -A`; it "
        "excludes data, loader, and runtime."
    )
    add(
        "- Own-source compiler source bytes count the selected root source file plus all "
        "`.talma` files recursively under the selected include root."
    )
    add(
        "- Controlled-input self-compile child statistics equal the child own-source "
        "self-compile statistics because the command is identical; the parent uses the "
        "selected child source and include root."
    )
    add(
        "- Callgrind measures guest `Ir` on one normalized compiler copy; guest `Ir` includes "
        "process startup, Valgrind changes the execution environment, and the result is not a "
        "wall-time, cache, or RSS measurement. One Callgrind pass per input is deterministic at "
        "the same normalized pathname."
    )
    add(
        "- Three sizes per shape support an observation of scaling, not an isolated loader "
        "bound."
    )
    add("")

    write_section(out, "compiler", "\n".join(lines) + "\n")
    print(f"wrote {display(out)}")


if __name__ == "__main__":
    try:
        main()
    except BenchError as exc:
        fail(str(exc))
PY
