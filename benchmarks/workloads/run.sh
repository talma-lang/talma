#!/usr/bin/env bash
# Tool-shaped pre-tool benchmark runner for Talma.
#
# Default: build the current compiler from the seed, build C gcc -O0/-O2,
# C clang -O2, and Rust -O peers, generate deterministic inputs, check output
# equality with cmp, run one warm-up and N=9 timed runs with python3
# time.perf_counter, run a separate peak-RSS pass with os.fork/os.wait4
# ru_maxrss, and write the workloads section of BENCHMARKS.md (or --out <path>).
#
# --check: no timing, no quiet-machine requirement, no record write. Builds
# the selected compilers, compiles each selected workload for Talma, C gcc
# -O0, C gcc -O2, C clang -O2, and Rust -O, and compares outputs byte-for-byte
# with cmp at all three sizes. Parent mode adds parent Talma and uses separate
# parent input roots.
#
# Flags: --seed <path>, --asm <path>, --stdlib-root <path>,
# --collections-root <path>, --out <path>, --workloads-root <path>,
# --parent-seed <path>, --parent-asm <path>, --parent-stdlib-root <path>,
# --parent-collections-root <path>, --parent-workloads-root <path>,
# --profile {all,raw}, --workload <name> (repeatable or comma-separated),
# --check.

set -euo pipefail
HERE=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
export TALMA_WORKLOAD_ROOT="$ROOT"
export TALMA_WORKLOAD_SCRIPT="$HERE"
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

ROOT = pathlib.Path(os.environ["TALMA_WORKLOAD_ROOT"]).resolve()
sys.path.insert(0, str(ROOT / "tests"))
from benchmark_summary import write_section

ASM = ROOT / "assembler" / "target" / "release" / "talma_assembler"
RUN_CAP = 32_000_000_000
COMPILE_CAP = 4_000_000_000
TIME_CAP = 60
N = 9
WARMUP = 1

WORKLOADS = ("literal_search", "dir_walk", "json_filter", "expr_interp", "sort_map")
SIZES = {
    "literal_search": (16_000_000, 64_000_000, 256_000_000),
    "dir_walk": (1024, 4096, 16384),
    "json_filter": (100_000, 400_000, 1_600_000),
    "expr_interp": (500_000, 2_000_000, 8_000_000),
    "sort_map": (200_000, 800_000, 3_200_000),
}
SIZE_UNITS = {
    "literal_search": "buffer bytes",
    "dir_walk": "generated files",
    "json_filter": "JSON records",
    "expr_interp": "8-instruction groups",
    "sort_map": "i64 elements",
}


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


def tree_sha256(root, prefix):
    root = pathlib.Path(root)
    lines = []
    for path in sorted(root.rglob("*.talma")):
        if not path.is_file():
            continue
        relative = prefix + path.relative_to(root).as_posix()
        lines.append(f"{relative}\0{sha256_bytes(path.read_bytes())}\n")
    return sha256_bytes("".join(lines).encode("utf-8"))


def stdlib_tree_sha256(stdlib_root):
    return tree_sha256(stdlib_root, "stdlib/lib/")


def collections_tree_sha256(collections_root):
    return tree_sha256(collections_root, "collections/lib/")


def fail(message):
    print(f"WORKLOAD BENCHMARK FAIL: {message}", file=sys.stderr)
    sys.exit(1)


def check_fail(message):
    print(f"WORKLOAD BENCHMARK CHECK FAIL: {message}", file=sys.stderr)
    sys.exit(1)


def preexec_caps(cap):
    def _set():
        resource.setrlimit(resource.RLIMIT_AS, (cap, cap))
        resource.setrlimit(resource.RLIMIT_CPU, (TIME_CAP, TIME_CAP))
    return _set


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


def run_capped(cmd, cap=COMPILE_CAP, stdout=subprocess.DEVNULL,
               stderr=subprocess.PIPE, timeout=TIME_CAP):
    global _active_proc, _timeout_hit
    argv = [str(part) for part in cmd]
    _timeout_hit = False
    try:
        proc = subprocess.Popen(
            argv,
            stdout=stdout,
            stderr=stderr,
            preexec_fn=preexec_caps(cap),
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


def line_of(cmd):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          text=True, check=False)
    return (proc.stdout.splitlines() or [""])[0].strip()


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
    return {
        "host": line_of(["hostname"]) or platform.node(),
        "kernel": line_of(["uname", "-sr"]) or platform.release(),
        "cpu": cpu,
        "cores": str(os.cpu_count() or 0),
        "distro": distro,
        "python": platform.python_version(),
        "gcc": line_of(["gcc", "--version"]) if shutil.which("gcc") else "gcc unavailable",
        "clang": line_of(["clang", "--version"]) if shutil.which("clang") else "clang unavailable",
        "rustc": line_of(["rustc", "--version"]) if shutil.which("rustc") else "rustc unavailable",
        "cc": line_of(["cc", "--version"]) if shutil.which("cc") else "cc unavailable",
        "loadavg": host_loadavg(),
        "cpu_frequency": f"{cpu_frequency_mhz()} MHz",
    }


def build_compiler(seed, scratch, label, asm=ASM):
    obj = scratch / f"{label}.o"
    binary = scratch / label
    proc = run_capped([asm, seed, obj])
    if proc.returncode != 0:
        raise BenchError(f"assembler on {display(seed)} failed rc={proc.returncode}")
    proc = run_capped(["cc", "-o", binary, obj])
    if proc.returncode != 0:
        raise BenchError(f"cc on {label} failed rc={proc.returncode}")
    return binary


def build_talma(compiler, src, scratch, name, lib=ROOT / "stdlib" / "lib", asm=ASM,
                collections=None):
    clif = scratch / f"{name}.clif"
    obj = scratch / f"{name}.o"
    binary = scratch / name
    include_args = [str(compiler), "-I", str(lib)]
    if collections is not None:
        include_args.extend(["-I", str(collections)])
    include_args.append(str(src))
    proc = run_capped(
        include_args,
        cap=COMPILE_CAP,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if proc.returncode != 0:
        raise BenchError(f"talma compile failed {display(src)}: "
                         f"{proc.stderr.decode('utf-8', 'replace').splitlines()[:2]}")
    if not proc.stdout:
        raise BenchError(f"talma compile produced empty CLIF: {display(src)}")
    clif.write_bytes(proc.stdout)
    proc = run_capped([asm, clif, obj])
    if proc.returncode != 0:
        raise BenchError(f"assembler on {display(clif)} failed rc={proc.returncode}")
    proc = run_capped(["cc", "-o", binary, obj])
    if proc.returncode != 0:
        raise BenchError(f"cc on {name} failed rc={proc.returncode}")
    return binary


def build_peers(wroot, scratch, name, include_safe=False):
    src_base = wroot / name / name
    talma_src = src_base.with_suffix(".talma")
    c_src = src_base.with_suffix(".c")
    rs_src = src_base.with_suffix(".rs")
    for label, path in (("Talma", talma_src), ("C", c_src), ("Rust", rs_src)):
        if not path.is_file():
            raise BenchError(f"missing {label} peer source: {display(path)}")
    safe_base = wroot / name / "safe" / name
    safe_talma_src = safe_base.with_suffix(".talma")
    safe_rs_src = safe_base.with_suffix(".rs")
    if include_safe:
        if not safe_talma_src.is_file():
            raise BenchError(f"missing safe Talma source: {display(safe_talma_src)}")
        if not safe_rs_src.is_file():
            raise BenchError(f"missing safe Rust source: {display(safe_rs_src)}")
    bins = {}
    c0 = scratch / f"{name}_c0"
    c2 = scratch / f"{name}_c2"
    cl = scratch / f"{name}_clang"
    rs = scratch / f"{name}_rs"
    proc = run_capped(["gcc", "-O0", "-o", c0, c_src])
    if proc.returncode != 0:
        raise BenchError(f"gcc -O0 failed for {name}: {proc.stderr.decode('utf-8', 'replace').splitlines()[:2]}")
    proc = run_capped(["gcc", "-O2", "-o", c2, c_src])
    if proc.returncode != 0:
        raise BenchError(f"gcc -O2 failed for {name}: {proc.stderr.decode('utf-8', 'replace').splitlines()[:2]}")
    proc = run_capped(["clang", "-O2", "-o", cl, c_src])
    if proc.returncode != 0:
        raise BenchError(f"clang -O2 failed for {name}: {proc.stderr.decode('utf-8', 'replace').splitlines()[:2]}")
    proc = run_capped(["rustc", "-O", "-o", rs, rs_src])
    if proc.returncode != 0:
        raise BenchError(f"rustc -O failed for {name}: {proc.stderr.decode('utf-8', 'replace').splitlines()[:2]}")
    if include_safe:
        safe_rs = scratch / f"{name}_rs_safe"
        proc = run_capped(["rustc", "-O", "-o", safe_rs, safe_rs_src])
        if proc.returncode != 0:
            raise BenchError(f"rustc -O failed for safe {name}: {proc.stderr.decode('utf-8', 'replace').splitlines()[:2]}")
        bins["rust-safe"] = safe_rs
        bins["src_safe_rs"] = safe_rs_src
        bins["src_safe_talma"] = safe_talma_src
    bins["c0"] = c0
    bins["c2"] = c2
    bins["clang"] = cl
    bins["rust"] = rs
    bins["src_talma"] = talma_src
    bins["src_c"] = c_src
    bins["src_rs"] = rs_src
    return bins


def write_tree(root_dir, nfiles):
    root_dir.mkdir(parents=True, exist_ok=True)
    for i in range(nfiles):
        p = root_dir / f"a{i % 3}" / f"b{(i // 3) % 4}" / f"c{(i // 12) % 2}"
        p.mkdir(parents=True, exist_ok=True)
        size = 1 + ((i * 37 + 11) % 97)
        data = bytes((((j * 37) + 11) & 255) for j in range(size))
        (p / f"f{i:05d}.bin").write_bytes(data)


def args_for(name, size, tree_paths):
    if name == "dir_walk":
        return [str(tree_paths[size])]
    return [str(size)]


def run_capture(cmd, cap=RUN_CAP):
    proc = run_capped(cmd, cap=cap, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        raise BenchError(f"run failed rc={proc.returncode}: {display(cmd[0])} "
                         f"{proc.stderr.decode('utf-8', 'replace').splitlines()[:2]}")
    return proc.stdout


def cmp_files(path_a, path_b):
    proc = subprocess.run(["cmp", "-s", str(path_a), str(path_b)], check=False)
    return proc.returncode == 0


def timed_once(cmd):
    t0 = time.perf_counter()
    proc = run_capped(cmd, cap=RUN_CAP, stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL)
    dt = time.perf_counter() - t0
    if proc.returncode != 0:
        raise BenchError(f"timed command failed rc={proc.returncode}: {display(cmd[0])}")
    return dt


def measure_times(cmd):
    for _ in range(WARMUP):
        timed_once(cmd)
    # Compute statistics from the six-decimal values serialized in the record
    # so the recorded trials and min/median/max/variance agree on recomputation.
    times = [float(f"{timed_once(cmd):.6f}") for _ in range(N)]
    return {
        "times": times,
        "min": min(times),
        "median": statistics.median(times),
        "max": max(times),
        "variance": statistics.pvariance(times),
    }


def peak_rss_kib(cmd):
    pid = os.fork()
    if pid == 0:
        try:
            resource.setrlimit(resource.RLIMIT_AS, (RUN_CAP, RUN_CAP))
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


def empty_process_floor(scratch):
    noop_c = scratch / "noop.c"
    noop = scratch / "noop"
    noop_c.write_text("int main(void){ return 0; }\n", encoding="utf-8")
    proc = run_capped(["gcc", "-O2", "-o", noop, noop_c])
    if proc.returncode != 0:
        raise BenchError("gcc empty-process fixture build failed")
    return measure_times([noop])


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="benchmarks/workloads/run.sh",
        description="Talma tool-shaped pre-tool benchmark runner",
    )
    parser.add_argument("--seed", default=str(ROOT / "current" / "frozen.clif"))
    parser.add_argument("--asm", default=str(ASM))
    parser.add_argument("--out", default=str(ROOT / "BENCHMARKS.md"))
    parser.add_argument("--workloads-root", default=str(ROOT / "benchmarks" / "workloads"))
    parser.add_argument("--stdlib-root", default=str(ROOT / "stdlib" / "lib"))
    parser.add_argument("--collections-root", default=str(ROOT / "collections" / "lib"))
    parser.add_argument("--parent-seed", default=None)
    parser.add_argument("--parent-asm", default=None)
    parser.add_argument("--parent-stdlib-root", default=None)
    parser.add_argument("--parent-collections-root", default=None)
    parser.add_argument("--parent-workloads-root", default=None)
    parser.add_argument("--profile", choices=("all", "raw"), default="all")
    parser.add_argument("--workload", action="append", default=None)
    parser.add_argument("--check", action="store_true")
    return parser.parse_args(argv)


def selected_workloads(raw):
    if not raw:
        return list(WORKLOADS)
    names = []
    for item in raw:
        for part in item.split(","):
            name = part.strip()
            if not name:
                continue
            if name not in WORKLOADS:
                fail(f"unknown workload selector: {name}")
            if name not in names:
                names.append(name)
    if not names:
        fail("no workloads selected")
    return names


def prepare_sources(wroot, names, include_safe=False):
    for name in names:
        base = wroot / name / name
        for ext in (".talma", ".c", ".rs"):
            path = base.with_suffix(ext)
            if not path.is_file():
                fail(f"missing source: {display(path)}")
        if include_safe:
            safe_base = wroot / name / "safe" / name
            for label, ext in (("safe Talma", ".talma"), ("safe Rust", ".rs")):
                path = safe_base.with_suffix(ext)
                if not path.is_file():
                    fail(f"missing {label} source: {display(path)}")


def prepare_parent_sources(wroot, names, include_safe=False):
    for name in names:
        path = wroot / name / f"{name}.talma"
        if not path.is_file():
            fail(f"missing parent Talma source: {display(path)}")
        if include_safe:
            safe_path = wroot / name / "safe" / f"{name}.talma"
            if not safe_path.is_file():
                fail(f"missing parent safe Talma source: {display(safe_path)}")


def safe_source_identity_note(parent_wroot, child_wroot, names, parent_mode):
    total = 0
    parent_present = 0
    changed = 0
    for name in names:
        for suffix in (".talma", ".rs"):
            child = child_wroot / name / "safe" / f"{name}{suffix}"
            parent = parent_wroot / name / "safe" / f"{name}{suffix}"
            total += 1
            if parent_mode and parent.is_file():
                parent_present += 1
                if child.is_file() and child.read_bytes() != parent.read_bytes():
                    changed += 1
    if not parent_mode:
        return (
            "This child-only safe run has no parent tree for a parent-relative comparison; "
            f"the child tree contains all {total} safe Talma and safe Rust sources. C peers "
            "are shared unchanged with the raw profile."
        )
    count_word = "ten" if total == 10 else str(total)
    if parent_present == total:
        if changed == 0:
            changed_phrase = "none of those sources changed in this tier"
        else:
            changed_phrase = f"{changed} of those sources changed in this tier"
        return (
            f"The parent tree contains all {count_word} safe Talma and safe Rust sources, "
            f"and {changed_phrase}. C peers are shared unchanged with the raw profile."
        )
    return (
        f"The parent tree contains {parent_present} of {count_word} safe Talma and safe "
        f"Rust sources, and {changed} of the present sources changed in this tier. C peers "
        "are shared unchanged with the raw profile."
    )


def build_all(compiler, wroot, scratch, names, asm=ASM, lib=None,
              collections=None, include_safe=False):
    lib = lib or ROOT / "stdlib" / "lib"
    built = {}
    for name in names:
        bins = build_peers(wroot, scratch, name, include_safe=include_safe)
        talma_name = f"{name}_talma"
        bins["talma"] = build_talma(
            compiler, bins["src_talma"], scratch, talma_name,
            lib=lib, asm=asm, collections=collections,
        )
        bins["talma_clif"] = scratch / f"{talma_name}.clif"
        if include_safe:
            safe_name = f"{name}_talma_safe"
            bins["talma-safe"] = build_talma(
                compiler, bins["src_safe_talma"], scratch, safe_name,
                lib=lib, asm=asm, collections=collections,
            )
            bins["talma_safe_clif"] = scratch / f"{safe_name}.clif"
        built[name] = bins
    return built


def recognizer_fires(clif_path):
    text = pathlib.Path(clif_path).read_text(encoding="utf-8")
    return {
        "tw3-static-app": text.count("; tw3-static-app"),
        "tw3-static-expect": text.count("; tw3-static-expect"),
        "store.i8x16": text.count("store.i8x16"),
        "vconst.i8x16": text.count("vconst.i8x16"),
        "splat.i8x16": text.count("splat.i8x16"),
        "iadd.i8x16": text.count("iadd.i8x16"),
    }


def build_parent_talma(compiler, wroot, scratch, names, asm, lib, built, collections=None):
    for name in names:
        source = wroot / name / f"{name}.talma"
        if not source.is_file():
            raise BenchError(f"missing parent Talma source: {display(source)}")
        built[name]["talma-parent"] = build_talma(
            compiler,
            source,
            scratch,
            f"{name}_talma_parent",
            lib=lib,
            asm=asm,
            collections=collections,
        )


def build_parent_safe_talma(compiler, wroot, scratch, names, asm, lib, collections, built):
    for name in names:
        source = wroot / name / "safe" / f"{name}.talma"
        if not source.is_file():
            raise BenchError(f"missing parent safe Talma source: {display(source)}")
        built[name]["talma-safe-parent"] = build_talma(
            compiler,
            source,
            scratch,
            f"{name}_talma_safe_parent",
            lib=lib,
            asm=asm,
            collections=collections,
        )


def make_trees(scratch, names, only_for_check):
    trees = {}
    for name in names:
        if name != "dir_walk":
            continue
        trees[name] = {}
        for size in SIZES[name]:
            path = scratch / f"tree_{size}"
            write_tree(path, size)
            trees[name][size] = path
    return trees


def run_check(args, seed, wroot, names, scratch, asm):
    if not asm.is_file():
        check_fail(f"missing assembler: {display(asm)}")
    if not shutil.which("gcc"):
        check_fail("missing gcc")
    if not shutil.which("clang"):
        check_fail("missing clang")
    if not shutil.which("rustc"):
        check_fail("missing rustc")
    if not shutil.which("cmp"):
        check_fail("missing cmp")
    include_safe = args.profile == "all"
    parent_mode = args.parent_seed is not None
    implementations = (
        ("talma", "talma-parent", "c0", "c2", "clang", "rust")
        if parent_mode else ("talma", "c0", "c2", "clang", "rust")
    )
    safe_implementations = (
        ("talma-safe", "rust-safe", "talma") +
        (("talma-parent",) if parent_mode else ()) +
        ("c0", "c2", "clang", "rust")
    )
    try:
        compiler = build_compiler(seed, scratch, "check_compiler", asm)
        built = build_all(
            compiler, wroot, scratch, names, asm, args.stdlib_root,
            collections=args.collections_root, include_safe=include_safe,
        )
        if parent_mode:
            parent_compiler = build_compiler(
                args.parent_seed, scratch, "check_parent_compiler", args.parent_asm
            )
            build_parent_talma(
                parent_compiler,
                args.parent_workloads_root,
                scratch,
                names,
                args.parent_asm,
                args.parent_stdlib_root,
                built,
                collections=args.parent_collections_root,
            )
        trees = make_trees(scratch, names, True)
    except BenchError as exc:
        check_fail(str(exc))
    for name in names:
        bins = built[name]
        for size in SIZES[name]:
            argv = args_for(name, size, trees.get(name, {}))
            outs = {}
            for impl in implementations:
                data = run_capture([bins[impl]] + argv)
                path = scratch / f"check_{name}_{size}_{impl}.out"
                path.write_bytes(data)
                outs[impl] = path
            for impl in implementations:
                if impl == "talma":
                    continue
                if not cmp_files(outs["talma"], outs[impl]):
                    check_fail(
                        f"output mismatch workload={name} size={size} "
                        f"talma vs {impl} "
                        f"(talma={outs['talma'].read_bytes()[:80]!r}, "
                        f"{impl}={outs[impl].read_bytes()[:80]!r})"
                    )
            label = "/".join(implementations)
            print(f"WORKLOAD BENCHMARK CHECK OK: workload={name} size={size} "
                  f"{label} byte-equal")
            if include_safe:
                safe_outs = {}
                for impl in safe_implementations:
                    data = run_capture([bins[impl]] + argv)
                    path = scratch / f"check_{name}_{size}_safe_{impl}.out"
                    path.write_bytes(data)
                    safe_outs[impl] = path
                for impl in safe_implementations:
                    if impl == "talma-safe":
                        continue
                    if not cmp_files(safe_outs["talma-safe"], safe_outs[impl]):
                        check_fail(
                            f"output mismatch workload={name} size={size} "
                            f"talma-safe vs {impl} "
                            f"(talma-safe={safe_outs['talma-safe'].read_bytes()[:80]!r}, "
                            f"{impl}={safe_outs[impl].read_bytes()[:80]!r})"
                        )
                safe_label = "/".join(safe_implementations)
                print(f"WORKLOAD BENCHMARK CHECK OK: workload={name} size={size} "
                      f"{safe_label} byte-equal")
    print(f"WORKLOAD BENCHMARK CHECK OK: workloads={len(names)} "
          f"sizes=3 profile={args.profile} output=byte-equal no timing performed no record written")


def run_full(args, seed, wroot, names, out, scratch, asm):
    include_safe = args.profile == "all"
    parent_mode = args.parent_seed is not None
    quiet = None if parent_mode else quiet_check()
    meta = host_metadata()
    seed_bytes = seed.read_bytes()
    seed_sha = sha256_bytes(seed_bytes)
    parent_seed_bytes = args.parent_seed.read_bytes() if parent_mode else None
    parent_seed_sha = sha256_bytes(parent_seed_bytes) if parent_mode else None
    if not asm.is_file():
        fail(f"missing assembler: {display(asm)}")
    for tool in ("gcc", "clang", "rustc", "cmp"):
        if not shutil.which(tool):
            fail(f"missing {tool}")

    floor_stats = None if parent_mode else empty_process_floor(scratch)
    floor = floor_stats["min"] if floor_stats is not None else None

    try:
        compiler = build_compiler(seed, scratch, "child_compiler", asm)
        built = build_all(
            compiler, wroot, scratch, names, asm, args.stdlib_root,
            collections=args.collections_root, include_safe=include_safe,
        )
        if parent_mode:
            parent_compiler = build_compiler(
                args.parent_seed, scratch, "parent_compiler", args.parent_asm
            )
            build_parent_talma(
                parent_compiler,
                args.parent_workloads_root,
                scratch,
                names,
                args.parent_asm,
                args.parent_stdlib_root,
                built,
                collections=args.parent_collections_root,
            )
            if include_safe:
                build_parent_safe_talma(
                    parent_compiler,
                    args.parent_workloads_root,
                    scratch,
                    names,
                    args.parent_asm,
                    args.parent_stdlib_root,
                    args.parent_collections_root,
                    built,
                )
        trees = make_trees(scratch, names, False)
    except BenchError as exc:
        fail(str(exc))

    raw_implementations = (
        ("talma", "talma-parent", "c0", "c2", "clang", "rust")
        if parent_mode else ("talma", "c0", "c2", "clang", "rust")
    )
    safe_implementations = (
        ("talma-safe", "rust-safe", "talma") +
        (("talma-parent",) if parent_mode else ()) +
        ("c0", "c2", "clang", "rust")
    )
    timing_implementations = raw_implementations + (
        ("talma-safe", "rust-safe") if include_safe else ()
    )
    recognizer_counts = {
        name: recognizer_fires(built[name]["talma_clif"])
        for name in names
    }
    safe_recognizer_counts = {
        name: recognizer_fires(built[name]["talma_safe_clif"])
        for name in names
    } if include_safe else {}
    if include_safe and parent_mode:
        binary_sizes = {}
        for name in names:
            bins = built[name]
            raw_parent = bins["talma-parent"].stat().st_size
            raw_child = bins["talma"].stat().st_size
            safe_parent = bins["talma-safe-parent"].stat().st_size
            safe_child = bins["talma-safe"].stat().st_size
            binary_sizes[name] = {
                "raw_parent": raw_parent,
                "raw_child": raw_child,
                "raw_delta": raw_child - raw_parent,
                "safe_parent": safe_parent,
                "safe_child": safe_child,
                "safe_delta": safe_child - safe_parent,
            }
    else:
        binary_sizes = {}

    results = {}
    rss = {}
    equality = {}
    output_hashes = {}

    # Output equality is checked for every workload and size before any timing.
    for name in names:
        bins = built[name]
        results[name] = {}
        rss[name] = {}
        equality[name] = {}
        output_hashes[name] = {}
        for size in SIZES[name]:
            argv = args_for(name, size, trees.get(name, {}))
            outs = {}
            try:
                for impl in raw_implementations:
                    data = run_capture([bins[impl]] + argv)
                    path = scratch / f"eq_{name}_{size}_{impl}.out"
                    path.write_bytes(data)
                    outs[impl] = path
            except BenchError as exc:
                fail(str(exc))
            for impl in raw_implementations:
                if impl == "talma":
                    continue
                if not cmp_files(outs["talma"], outs[impl]):
                    fail(f"output mismatch before timing: workload={name} "
                         f"size={size} talma vs {impl}")
            if include_safe:
                safe_outs = {}
                try:
                    for impl in safe_implementations:
                        data = run_capture([bins[impl]] + argv)
                        path = scratch / f"eq_{name}_{size}_safe_{impl}.out"
                        path.write_bytes(data)
                        safe_outs[impl] = path
                except BenchError as exc:
                    fail(str(exc))
                for impl in safe_implementations:
                    if impl == "talma-safe":
                        continue
                    if not cmp_files(safe_outs["talma-safe"], safe_outs[impl]):
                        fail(f"output mismatch before timing: workload={name} "
                             f"size={size} talma-safe vs {impl}")
            equality[name][size] = outs["talma"].read_text(encoding="utf-8").strip()
            if parent_mode:
                output_hashes[name][size] = {
                    "parent": sha256_bytes(outs["talma-parent"].read_bytes()),
                    "child": sha256_bytes(outs["talma"].read_bytes()),
                }

    if parent_mode:
        quiet = quiet_check()
        floor_stats = empty_process_floor(scratch)
        floor = floor_stats["min"]
    for name in names:
        for size in SIZES[name]:
            argv = args_for(name, size, trees.get(name, {}))
            results[name][size] = {}
            rss[name][size] = {}
            for impl in timing_implementations:
                try:
                    binary = built[name][impl]
                    results[name][size][impl] = measure_times([binary] + argv)
                    rss[name][size][impl] = peak_rss_kib([binary] + argv)
                except BenchError as exc:
                    fail(str(exc))

    lines = []
    add = lines.append
    add("## Workloads")
    add("")
    add("## At a glance")
    add("")
    add(
        "Single-host, single-session measurements with one warm-up and N=9 timed runs "
        "per workload, size, and implementation. Ratios use medians; output equality "
        "was checked byte-for-byte with `cmp` before timing. No timing threshold is "
        "asserted and no phase-2 tool claim is made."
    )
    add("")
    add("| workload | largest size | Talma med (s) | C-O0 med (s) | C-O2 gcc med (s) | C-O2 clang med (s) | Rust med (s) | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust | output equality |")
    add("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for name in names:
        size = SIZES[name][-1]
        r = results[name][size]
        tm = r["talma"]["median"]
        c0 = r["c0"]["median"]
        c2 = r["c2"]["median"]
        cl = r["clang"]["median"]
        rs = r["rust"]["median"]
        add(
            f"| {name} | {size} ({SIZE_UNITS[name]}) | {tm:.6f} | {c0:.6f} | "
            f"{c2:.6f} | {cl:.6f} | {rs:.6f} | {tm/c0:.2f}x | {tm/c2:.2f}x | "
            f"{tm/cl:.2f}x | {tm/rs:.2f}x | "
            "byte-equal (`cmp` exit 0) |"
        )
    add("")
    add("## Conditions")
    add("")
    add("| item | value |")
    add("|---|---|")
    add(f"| host | {meta['host']} |")
    add(f"| cpu | {meta['cpu']} |")
    add(f"| cores | {meta['cores']} |")
    add(f"| kernel | {meta['kernel']} |")
    add(f"| distro | {meta['distro']} |")
    add(f"| gcc | {meta['gcc']} |")
    add(f"| clang | {meta['clang']} |")
    add(f"| rustc | {meta['rustc']} |")
    add(f"| python | {meta['python']} |")
    add(f"| seed | `{display(seed)}` ({len(seed_bytes)} bytes, sha256 `{seed_sha}`) |")
    add(f"| assembler | `{display(asm)}` |")
    add(f"| stdlib root | `{display(args.stdlib_root)}` |")
    add(f"| stdlib tree sha256 | `{stdlib_tree_sha256(args.stdlib_root)}` |")
    if include_safe:
        add(f"| collections root | `{display(args.collections_root)}` |")
        add(f"| collections tree sha256 | `{collections_tree_sha256(args.collections_root)}` |")
    add(f"| compiler build | `{display(asm)} <seed> child.o; cc -o child_compiler child.o` |")
    add(f"| timed trials | N={N}, after one warm-up; every trial and min/median/max/population variance are reported |")
    add(f"| warm-up | {WARMUP} |")
    add("| C flags | `gcc -O0`, `gcc -O2` |")
    add("| clang flags | `clang -O2` |")
    add("| Rust flags | `-O` |")
    add("| benchmark run cap | 32 GB vmem (`RLIMIT_AS`, 32000000000 bytes) |")
    add("| compile cap | 4 GB vmem (`RLIMIT_AS`, 4000000000 bytes) |")
    add("| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall timeout) |")
    add("| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling; one warm-up and N=9 timed runs |")
    add(f"| quiet check | {quiet} |")
    add(f"| host loadavg | {meta['loadavg']} |")
    add(f"| cpu frequency | {meta['cpu_frequency']} |")
    add(f"| instrument floor | {floor:.6f} s (empty C process, best of {N}) |")
    add("| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |")
    equality_condition = (
        "raw stdout of Talma-parent, Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing"
        if parent_mode else
        "raw stdout of Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust compared with `cmp` before timing"
    )
    add(f"| output equality | {equality_condition} |")
    add("| workload root | `" + display(wroot) + "` |")
    if parent_mode:
        add(f"| parent seed | `{display(args.parent_seed)}` ({len(parent_seed_bytes)} bytes, sha256 `{parent_seed_sha}`) |")
        add(f"| parent assembler | `{display(args.parent_asm)}` |")
        add(f"| parent stdlib root | `{display(args.parent_stdlib_root)}` |")
        add(f"| parent stdlib tree sha256 | `{stdlib_tree_sha256(args.parent_stdlib_root)}` |")
        if include_safe:
            add(f"| parent collections root | `{display(args.parent_collections_root)}` |")
            add(f"| parent collections tree sha256 | `{collections_tree_sha256(args.parent_collections_root)}` |")
        add(f"| parent workload root | `{display(args.parent_workloads_root)}` |")
    add("")
    add("Workload sizes:")
    add("")
    add("| workload | sizes | unit |")
    add("|---|---|---|")
    for name in names:
        add(f"| {name} | {', '.join(str(s) for s in SIZES[name])} | {SIZE_UNITS[name]} |")
    add("")
    add("Source paths:")
    add("")
    add("| workload | Talma | C (gcc -O2 and clang -O2) | Rust |")
    add("|---|---|---|---|")
    for name in names:
        bins = built[name]
        add(f"| {name} | `{display(bins['src_talma'])}` | `{display(bins['src_c'])}` | `{display(bins['src_rs'])}` |")
    add("")
    if parent_mode:
        add("## Source identity")
        add("")
        add("| workload | side | source | sha256 |")
        add("|---|---|---|---|")
        for name in names:
            for side, source in (
                ("parent", args.parent_workloads_root / name / f"{name}.talma"),
                ("child", built[name]["src_talma"]),
            ):
                add(f"| {name} | {side} | `{display(source)}` | `{sha256_bytes(source.read_bytes())}` |")
        add("")
    add("## Results per workload")
    add("")
    add(
        "Times are in seconds. Each cell reports the minimum, median, maximum, and "
        "population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed "
        "runs for that workload, size, and implementation. Ratio columns use medians."
    )
    add("")
    for name in names:
        add(f"### {name}")
        add("")
        add("| size | Talma min | Talma med | Talma max | Talma var | C-O0 min | C-O0 med | C-O0 max | C-O0 var | C-O2 gcc min | C-O2 gcc med | C-O2 gcc max | C-O2 gcc var | C-O2 clang min | C-O2 clang med | C-O2 clang max | C-O2 clang var | Rust min | Rust med | Rust max | Rust var | T/C-O0 | T/C-O2 gcc | T/C-O2 clang | T/Rust |")
        add("|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
        for size in SIZES[name]:
            r = results[name][size]
            t = r["talma"]
            c0 = r["c0"]
            c2 = r["c2"]
            cl = r["clang"]
            rs = r["rust"]
            add(
                f"| {size} | {t['min']:.6f} | {t['median']:.6f} | {t['max']:.6f} | {t['variance']:.3e} | "
                f"{c0['min']:.6f} | {c0['median']:.6f} | {c0['max']:.6f} | {c0['variance']:.3e} | "
                f"{c2['min']:.6f} | {c2['median']:.6f} | {c2['max']:.6f} | {c2['variance']:.3e} | "
                f"{cl['min']:.6f} | {cl['median']:.6f} | {cl['max']:.6f} | {cl['variance']:.3e} | "
                f"{rs['min']:.6f} | {rs['median']:.6f} | {rs['max']:.6f} | {rs['variance']:.3e} | "
                f"{t['median']/c0['median']:.2f}x | {t['median']/c2['median']:.2f}x | "
                f"{t['median']/cl['median']:.2f}x | "
                f"{t['median']/rs['median']:.2f}x |"
            )
        add("")
        add(f"Output at each size: " + "; ".join(
            f"{size}: `{equality[name][size]}`" for size in SIZES[name]
        ))
        add("")
    add("## Recognizer fires")
    add("")
    add(
        "Textual occurrences in the emitted child CLIF for each workload; the same "
        "child CLIF serves all three sizes. Counts are nonnegative integers."
    )
    add("")
    recognizer_columns = (
        "tw3-static-app", "tw3-static-expect", "store.i8x16",
        "vconst.i8x16", "splat.i8x16", "iadd.i8x16",
    )
    add("| workload | " + " | ".join(recognizer_columns) + " |")
    add("|---|" + "---:|" * len(recognizer_columns))
    for name in names:
        counts = recognizer_counts[name]
        add(
            f"| {name} | "
            + " | ".join(str(counts[column]) for column in recognizer_columns)
            + " |"
        )
    add("")
    add(
        "Instrument limits: these are emitted-CLIF marker and op occurrence counts only; "
        "a zero count does not establish zero fires for recognizers without dedicated "
        "CLIF markers. The uncounted recognizer set is K44 scalar fallback, K46, K47, "
        "K49a/K49n shape specialization, range-check/ule lowering, digit-fuse, wordlit, "
        "and onepass shapes. Owner: `next compiler architecture/waist tier or benchmark "
        "runner tier`. Trigger: `a recognizer-removal inventory or a named need for "
        "per-recognizer fire counts`. No compiler counter is added and compiler source "
        "and seed are unchanged."
    )
    add("")
    add("## Timed trials")
    add("")
    add(
        "Each row lists the nine timed process-lifecycle trials after one warm-up, "
        "followed by minimum, median, maximum, and population variance. The control "
        "row is the empty C process used for the instrument floor."
    )
    add("")
    add("| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |")
    add("|---|---:|---|---|---:|---:|---:|---:|")

    def add_trial(label, size, implementation, stats):
        trials = ", ".join(f"{value:.6f}" for value in stats["times"])
        add(
            f"| {label} | {size} | {implementation} | {trials} | {stats['min']:.6f} | "
            f"{stats['median']:.6f} | {stats['max']:.6f} | {stats['variance']:.3e} |"
        )

    add_trial("empty-process floor", "control", "control", floor_stats)
    for name in names:
        for size in SIZES[name]:
            for implementation in raw_implementations:
                add_trial(name, size, implementation, results[name][size][implementation])
    add("")
    if parent_mode:
        add("## Parent-versus-child")
        add("")
        add("| workload | size | parent median (s) | child median (s) | delta (s) | relative | parent output sha256 | child output sha256 |")
        add("|---|---:|---:|---:|---:|---:|---|---|")
        for name in names:
            for size in SIZES[name]:
                parent_time = float(f"{results[name][size]['talma-parent']['median']:.6f}")
                child_time = float(f"{results[name][size]['talma']['median']:.6f}")
                difference = child_time - parent_time
                relative = difference / parent_time * 100.0 if parent_time else 0.0
                hashes = output_hashes[name][size]
                add(
                    f"| {name} | {size} | {parent_time:.6f} | {child_time:.6f} | "
                    f"{difference:.6f} | {relative:+.2f}% | "
                    f"`{hashes['parent']}` | `{hashes['child']}` |"
                )
        add("")
    add("## Scaling")
    add("")
    add(
        "Three sizes per workload. The derived expectation and falsifier are stated "
        "per workload; the measured step ratios use Talma medians."
    )
    add("")
    expectations = {
        "literal_search": (
            "Linear in buffer bytes: generation, overlay, and the single naive scan "
            "touch each byte or offset a constant number of times (literal length 6). "
            "Falsifier: a measured Talma median step ratio materially above the size "
            "ratio within the measured regime."
        ),
        "dir_walk": (
            "Linear in visited directory entries and files: raw directory iteration "
            "(`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/"
            "`close`) plus one `statPathInto` pass per entry. Filesystem and "
            "page-cache sensitive. Falsifier: a measured "
            "Talma median step ratio materially above the file-count ratio within the "
            "measured regime."
        ),
        "json_filter": (
            "Linear in record count: generation writes a bounded-size record and the "
            "parser consumes each byte and field once. Falsifier: a measured Talma "
            "median step ratio materially above the record-count ratio within the "
            "measured regime."
        ),
        "expr_interp": (
            "Linear in instruction count (8 instructions per group): generation writes "
            "constant work per word and the interpreter executes one pass with constant "
            "stack depth. Falsifier: a measured Talma median step ratio materially above "
            "the group-count ratio within the measured regime."
        ),
        "sort_map": (
            "O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is "
            "expected to grow modestly above 4x because log n rises. Falsifier: a "
            "measured Talma median step ratio materially above the n log n prediction "
            "within the measured regime."
        ),
    }
    for name in names:
        sizes = SIZES[name]
        ratios = []
        for prev, cur in zip(sizes, sizes[1:]):
            tm_prev = results[name][prev]["talma"]["median"]
            tm_cur = results[name][cur]["talma"]["median"]
            ratios.append(f"{prev}->{cur}: {tm_cur/tm_prev:.2f}x")
        add(f"- `{name}` ({', '.join(str(s) for s in sizes)}): Talma median step ratios "
            + "; ".join(ratios) + ". " + expectations[name])
    add("")
    add("## Peak RSS")
    add("")
    add(
        "Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest "
        "size for each workload and implementation. Peak RSS includes the loader and "
        "runtime and has no phase attribution."
    )
    add("")
    if parent_mode:
        add("| workload | size | Talma (KiB) | Talma-parent (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |")
        add("|---|---:|---:|---:|---:|---:|---:|---:|")
    else:
        add("| workload | size | Talma (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | Rust (KiB) |")
        add("|---|---:|---:|---:|---:|---:|---:|")
    for name in names:
        size = SIZES[name][-1]
        r = rss[name][size]
        if parent_mode:
            add(
                f"| {name} | {size} | {r['talma']} | {r['talma-parent']} | {r['c0']} | "
                f"{r['c2']} | {r['clang']} | {r['rust']} |"
            )
        else:
            add(
                f"| {name} | {size} | {r['talma']} | {r['c0']} | {r['c2']} | "
                f"{r['clang']} | {r['rust']} |"
            )
    add("")
    add("## Output equality")
    add("")
    if parent_mode:
        add(
            "Every workload and size was checked before timing: raw stdout of Talma-parent, "
            "Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and "
            "compared byte-for-byte with `cmp`. A mismatch fails the run before any timing. "
            "Directory-walk output is independent of the temporary tree path; the "
            "deterministic tree is generated by `benchmarks/workloads/run.sh`."
        )
    else:
        add(
            "Every workload and size was checked before timing: raw stdout of Talma, "
            "C-O0, C-O2 gcc, C-O2 clang, and Rust was captured into files and compared "
            "byte-for-byte with `cmp` (Talma vs each of the other peers). A mismatch fails "
            "the run before any timing. Directory-walk output is independent of the "
            "temporary tree path; the deterministic tree is generated by "
            "`benchmarks/workloads/run.sh`."
        )
    add("")
    if parent_mode and include_safe:
        add("## Binary sizes")
        add("")
        add(
            "Executable file sizes in bytes from the built binaries. Raw parent and "
            "raw child are the timed `talma-parent` and `talma` executables. Safe "
            "parent is built from the parent compiler, parent safe source, parent "
            "stdlib, parent collections, and parent assembler for size measurement "
            "only; it is not run in parity or timing, so safe timings remain "
            "child-only. Safe child is the timed `talma-safe` executable. Deltas "
            "are child minus parent."
        )
        add("")
        add("| workload | raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe child bytes | safe delta bytes |")
        add("|---|---:|---:|---:|---:|---:|---:|")
        for name in names:
            sizes = binary_sizes[name]
            add(
                f"| {name} | {sizes['raw_parent']} | {sizes['raw_child']} | "
                f"{sizes['raw_delta']} | {sizes['safe_parent']} | "
                f"{sizes['safe_child']} | {sizes['safe_delta']} |"
            )
        add("")
    if include_safe:
        add("## Safe peers")
        add("")
        add(
            "Separate production safe-peer profile for the same five workloads and deterministic "
            "inputs: safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic "
            "Rust using `Vec`, slices, iterators, and standard collections with "
            "`#![forbid(unsafe_code)]`. C peers are unchanged and shared with the raw profile. "
            "The raw profile remains the compiler diagnostic; the safe profile is the product target."
        )
        add("")
        add("## Safe peer conditions")
        add("")
        add("| item | value |")
        add("|---|---|")
        add(f"| collections root | `{display(args.collections_root)}` |")
        add(f"| collections tree sha256 | `{collections_tree_sha256(args.collections_root)}` |")
        add(f"| safe Talma include roots | `-I {display(args.stdlib_root)} -I {display(args.collections_root)}` |")
        add("| safe Rust flags | `-O` |")
        safe_equality = (
            "raw stdout of talma-safe, rust-safe, talma, talma-parent, c0, c2, clang, and rust compared with `cmp` before timing (eight-way byte-equal)"
            if parent_mode else
            "raw stdout of talma-safe, rust-safe, talma, c0, c2, clang, and rust compared with `cmp` before timing (seven-way byte-equal)"
        )
        add(f"| safe output equality | {safe_equality} |")
        add("| profile contract | raw profile = raw unchecked kernels (gcc -O2, clang -O2, raw Rust rustc -O, raw Talma) is the compiler diagnostic; safe profile = safe idiomatic Talma and safe idiomatic Rust with C peers unchanged is the product target; safety tax = safe/raw median ratios |")
        add("")
        add("## Safe source identity")
        add("")
        add("| workload | language | source | sha256 |")
        add("|---|---|---|---|")
        for name in names:
            bins = built[name]
            for language, source in (
                ("talma-safe", bins["src_safe_talma"]),
                ("rust-safe", bins["src_safe_rs"]),
                ("c-shared", bins["src_c"]),
            ):
                add(f"| {name} | {language} | `{display(source)}` | `{sha256_bytes(source.read_bytes())}` |")
        add("")
        add(safe_source_identity_note(args.parent_workloads_root, wroot, names, parent_mode))
        add("")
        add("## Safe at a glance")
        add("")
        add(
            "Single-host, single-session safe-profile measurements with one warm-up and N=9 timed "
            "runs per workload, size, and implementation. Ratios use medians at the largest size; "
            "output equality was checked byte-for-byte with `cmp` before timing. Safety-tax columns "
            "are safe/raw median ratios."
        )
        add("")
        add("| workload | largest size | Safe Talma med (s) | Safe Rust med (s) | gcc C-O2 med (s) | clang C-O2 med (s) | T/gcc | T/clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust | output equality |")
        add("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
        for name in names:
            size = SIZES[name][-1]
            r = results[name][size]
            st = r["talma-safe"]["median"]
            sr = r["rust-safe"]["median"]
            c2 = r["c2"]["median"]
            cl = r["clang"]["median"]
            rawt = r["talma"]["median"]
            rawr = r["rust"]["median"]
            add(
                f"| {name} | {size} ({SIZE_UNITS[name]}) | {st:.6f} | {sr:.6f} | "
                f"{c2:.6f} | {cl:.6f} | {st/c2:.2f}x | {st/cl:.2f}x | {st/sr:.2f}x | "
                f"{st/rawt:.2f}x | {sr/rawr:.2f}x | byte-equal (`cmp` exit 0) |"
            )
        add("")
        add("## Safe results per workload")
        add("")
        add(
            "Times are in seconds. Each cell reports the minimum, median, maximum, and "
            "population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed "
            "runs for that workload, size, and implementation. Ratio columns use medians; "
            "safety-tax columns are safe/raw median ratios."
        )
        add("")
        for name in names:
            add(f"### {name}")
            add("")
            add("| size | Safe Talma min | Safe Talma med | Safe Talma max | Safe Talma var | Safe Rust min | Safe Rust med | Safe Rust max | Safe Rust var | T/C-O2 gcc | T/C-O2 clang | T/Safe-Rust | Safe Talma/raw Talma | Safe Rust/raw Rust |")
            add("|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
            for size in SIZES[name]:
                r = results[name][size]
                st = r["talma-safe"]
                sr = r["rust-safe"]
                c2 = r["c2"]
                cl = r["clang"]
                rawt = r["talma"]
                rawr = r["rust"]
                add(
                    f"| {size} | {st['min']:.6f} | {st['median']:.6f} | {st['max']:.6f} | {st['variance']:.3e} | "
                    f"{sr['min']:.6f} | {sr['median']:.6f} | {sr['max']:.6f} | {sr['variance']:.3e} | "
                    f"{st['median']/c2['median']:.2f}x | {st['median']/cl['median']:.2f}x | "
                    f"{st['median']/sr['median']:.2f}x | {st['median']/rawt['median']:.2f}x | "
                    f"{sr['median']/rawr['median']:.2f}x |"
                )
            add("")
        add("## Safe timed trials")
        add("")
        add(
            "Each row lists the nine timed process-lifecycle trials after one warm-up for "
            "`talma-safe` and `rust-safe`, followed by minimum, median, maximum, and "
            "population variance."
        )
        add("")
        add("| workload | size | implementation | trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |")
        add("|---|---:|---|---|---:|---:|---:|---:|")
        for name in names:
            for size in SIZES[name]:
                for implementation in ("talma-safe", "rust-safe"):
                    add_trial(name, size, implementation, results[name][size][implementation])
        add("")
        add("## Safe peak RSS")
        add("")
        add(
            "Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest "
            "size for each workload and implementation. Peak RSS includes the loader and "
            "runtime and has no phase attribution."
        )
        add("")
        add("| workload | size | Safe Talma (KiB) | Safe Rust (KiB) | C-O0 (KiB) | C-O2 gcc (KiB) | C-O2 clang (KiB) | raw Talma (KiB) | raw Rust (KiB) |")
        add("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for name in names:
            size = SIZES[name][-1]
            r = rss[name][size]
            add(
                f"| {name} | {size} | {r['talma-safe']} | {r['rust-safe']} | {r['c0']} | "
                f"{r['c2']} | {r['clang']} | {r['talma']} | {r['rust']} |"
            )
        add("")
        add("## Safe recognizer fires")
        add("")
        add(
            "Textual occurrences in the emitted child CLIF for each safe Talma workload; the same "
            "child CLIF serves all three sizes. Counts are nonnegative integers."
        )
        add("")
        add("| workload | " + " | ".join(recognizer_columns) + " |")
        add("|---|" + "---:|" * len(recognizer_columns))
        for name in names:
            counts = safe_recognizer_counts[name]
            add(
                f"| {name} | "
                + " | ".join(str(counts[column]) for column in recognizer_columns)
                + " |"
            )
        add("")
        add(
            "Instrument limits: these are emitted-CLIF marker and op occurrence counts only; "
            "a zero count does not establish zero fires for recognizers without dedicated "
            "CLIF markers. The uncounted recognizer set is K44 scalar fallback, K46, K47, "
            "K49a/K49n shape specialization, range-check/ule lowering, digit-fuse, wordlit, "
            "and onepass shapes. Owner: `next compiler architecture/waist tier or benchmark "
            "runner tier`. Trigger: `a recognizer-removal inventory or a named need for "
            "per-recognizer fire counts`. No compiler counter is added and compiler source "
            "and seed are unchanged."
        )
        add("")
    add("## Coverage and no-trigger decisions")
    add("")
    add("| tool-shaped workload | coverage decision |")
    add("|---|---|")
    add("| Byte or word count over a buffer | Covered by existing `benchmarks/strings/wc_bytes/` (`wc.talma`, `wc.talma` String path `wc_str.talma`); no duplicate created. |")
    add("| String building and formatting | Covered by existing `benchmarks/strings/build_fmt/` (baseline and s4) and `benchmarks/strings/format_ops/`; `str_ops/`, `json_escape_ops/`, and `utf8_ops/` provide existing string coverage. No duplicate created. |")
    add("| Literal search over a large buffer | New `benchmarks/workloads/literal_search/`. |")
    add("| Directory walk with size sum | New `benchmarks/workloads/dir_walk/`. |")
    add("| JSON parse and filter | New `benchmarks/workloads/json_filter/`; `benchmarks/strings/json_escape_ops/` covers escape parsing/joining and is not duplicated. |")
    add("| Expression interpreter loop | New `benchmarks/workloads/expr_interp/`. |")
    add("| Sort and map churn | Covered by `benchmarks/workloads/sort_map/` with deterministic raw-array input. |")
    add("")
    add(
        "The current corpus contains the five workloads in `benchmarks/workloads/`; "
        "earlier measurements are available in git history."
    )
    add("")
    add(
        "No phase-2 tool (`bdu`, `bfd`, `bjq`, `bgrep`) is implemented. These are "
        "pre-tool candidate benchmark workloads under the named-tool-need rule, not "
        "phase-2 comparison results and not claims of completed tools."
    )
    add("")
    add(
        "The corpus, protocol, runner, and five workload source directories are the "
        "current benchmark record inputs. No finding closure is asserted by this runner."
    )
    add("")
    add("## Instrument limits")
    add("")
    add(
        "- Timing includes process start and cannot separate generation, parsing, "
        "scanning, or transformation phases, nor user from system time."
    )
    add(
        "- The empty-process floor is an empty C process under the same timing "
        "instrument; smallest rows can be floor-influenced."
    )
    add(
        "- Peak RSS includes loader/runtime and has no phase attribution."
    )
    add(
        "- `dir_walk` is filesystem and page-cache sensitive. Timed runs are warm "
        "after the warm-up, and include raw directory iteration "
        "(`dirOpenRaw`/`dirNextIntoRaw`/`dirCloseRaw` over `open`/`getdents64`/"
        "`close`) and `statPathInto` calls. The current "
        "`benchmarks/workloads/dir_walk/dir_walk.talma` source uses `statPathInto` "
        "with a 32-byte caller buffer; the historical `F008`/`F029` observation "
        "recorded one 48-byte `Stat` cell per `statPath` call, and this workload "
        "does not close `F008` or `F029`."
    )
    add(
        "- Safe peers use public stdlib/collections APIs for safe Talma and safe Rust "
        "uses `#![forbid(unsafe_code)]`; the C peers are unchanged and shared with the "
        "raw profile. Safe timings are child-only in parent mode; the parent safe "
        "Talma binary is built for the Binary sizes table only and is not run in "
        "parity or timing."
    )
    add(
        "- `perf` and Valgrind are not used for the baseline timing claim in this "
        "record; the measurement uses `python3 time.perf_counter` and "
        "`os.fork`/`os.wait4` `ru_maxrss` only."
    )
    add(
        "- The JSON, bytecode, and buffer generators run in the measured process and "
        "are linear in the input size; the measurement includes generation time."
    )
    add(
        "- Single-host, single-session, one warm-up and N=9 timed runs; ratios use "
        "medians and are rounded to two decimals."
    )
    add("")
    add("## Non-claims")
    add("")
    add(
        "- No timing threshold or pass/fail timing rule is asserted in this record, "
        "the runner, or CI."
    )
    add(
        "- No performance claim is made beyond the recorded measurements and their "
        "conditions."
    )
    add(
        "- No phase-2 tool, general JSON library, or new language/library feature is "
        "implemented or claimed."
    )
    add("- No finding closure is claimed by the workload benchmark.")
    add(
        "- This is a pre-tool candidate corpus under the named-tool-need rule, not a "
        "phase-2 tool comparison result."
    )
    add("")

    write_section(out, "workloads", "\n".join(lines) + "\n")
    print(f"wrote {display(out)}")


def main():
    args = parse_args(sys.argv[1:])
    seed = pathlib.Path(args.seed).resolve()
    wroot = pathlib.Path(args.workloads_root).resolve()
    out = pathlib.Path(args.out).resolve()
    asm = pathlib.Path(args.asm).resolve()
    stdlib_root = pathlib.Path(args.stdlib_root).resolve()
    collections_root = pathlib.Path(args.collections_root).resolve()
    parent_seed = pathlib.Path(args.parent_seed).resolve() if args.parent_seed else None
    parent_asm = pathlib.Path(args.parent_asm).resolve() if args.parent_asm else asm
    parent_stdlib_root = (
        pathlib.Path(args.parent_stdlib_root).resolve()
        if args.parent_stdlib_root else stdlib_root
    )
    parent_wroot = (
        pathlib.Path(args.parent_workloads_root).resolve()
        if args.parent_workloads_root else wroot
    )
    if args.parent_collections_root:
        parent_collections_root = pathlib.Path(args.parent_collections_root).resolve()
    elif parent_seed is not None:
        candidate = parent_wroot.parent.parent / "collections" / "lib"
        parent_collections_root = candidate.resolve() if candidate.is_dir() else collections_root
    else:
        parent_collections_root = collections_root
    include_safe = args.profile == "all"
    names = selected_workloads(args.workload)
    if not seed.is_file():
        fail(f"missing seed: {display(seed)}")
    if not asm.is_file():
        fail(f"missing assembler: {display(asm)}")
    if not stdlib_root.is_dir():
        fail(f"missing stdlib root: {display(stdlib_root)}")
    if not collections_root.is_dir():
        fail(f"missing collections root: {display(collections_root)}")
    if not wroot.is_dir():
        fail(f"missing workloads root: {display(wroot)}")
    prepare_sources(wroot, names, include_safe=include_safe)
    if parent_seed is not None:
        if not parent_seed.is_file():
            fail(f"missing parent seed: {display(parent_seed)}")
        if not parent_asm.is_file():
            fail(f"missing parent assembler: {display(parent_asm)}")
        if not parent_stdlib_root.is_dir():
            fail(f"missing parent stdlib root: {display(parent_stdlib_root)}")
        if not parent_collections_root.is_dir():
            fail(f"missing parent collections root: {display(parent_collections_root)}")
        if not parent_wroot.is_dir():
            fail(f"missing parent workloads root: {display(parent_wroot)}")
        prepare_parent_sources(parent_wroot, names, include_safe=include_safe)
        if not args.check and args.profile != "all":
            fail("parent-mode record requires --profile all")
        if not args.check and (len(names) != len(WORKLOADS) or set(names) != set(WORKLOADS)):
            fail("parent/child record requires all five workloads")
    args.seed = seed
    args.asm = asm
    args.stdlib_root = stdlib_root
    args.collections_root = collections_root
    args.parent_seed = parent_seed
    args.parent_asm = parent_asm
    args.parent_stdlib_root = parent_stdlib_root
    args.parent_collections_root = parent_collections_root
    args.parent_workloads_root = parent_wroot
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-workloads-"))
    try:
        if args.check:
            run_check(args, seed, wroot, names, scratch, asm)
        else:
            run_full(args, seed, wroot, names, out, scratch, asm)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    try:
        main()
    except BenchError as exc:
        fail(str(exc))
PY
