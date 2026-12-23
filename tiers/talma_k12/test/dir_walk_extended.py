#!/usr/bin/env python3
"""Extended dir_walk measurement helper for the pre-application performance milestone.

Implements the pre-stated protocol in docs/PERFORMANCE_MILESTONE.md:
16384 generated files, deterministic tree generation outside timing, peer builds
(gcc -O0, gcc -O2, rustc -O), output equality with cmp before timing, caps
(32 GB vmem and 60 s per process; 4 GB vmem compile cap), quiet-host check,
empty-process floor, one warm-up and N=21 timed runs with python3
time.perf_counter, and min/median/max/population variance. The --check mode
builds and checks output equality with no timing and no record write.
"""

import argparse
import hashlib
import os
import pathlib
import platform
import resource
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
ASM = ROOT / "assembler" / "target" / "release" / "talma_assembler"
COMPILE_CAP = 4_000_000_000
RUN_CAP = 32_000_000_000
TIME_CAP = 60
N = 21
WARMUP = 1
NFILES = 16384
EXPECTED_OUTPUT = "16384 40 802777"


class BenchError(Exception):
    pass


def fail(message):
    print(f"DIR WALK EXTENDED FAIL: {message}", file=sys.stderr)
    sys.exit(1)


def display(path):
    path = pathlib.Path(path)
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def caps(cap):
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
            preexec_fn=caps(cap),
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
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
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
    busy = [f"{name}({cpu:g}%)" for pid, cpu, name in rows
            if pid not in skip and cpu > 5.0]
    if busy:
        raise BenchError("processes above 5% CPU at start: " + " ".join(busy[:6]))
    return "machine quiet at start (no process above 5% CPU)"


def host_metadata():
    def first_line(cmd):
        proc = subprocess.run(cmd, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, check=False)
        return (proc.stdout.splitlines() or [""])[0].strip()
    cpu = platform.processor() or "unknown"
    if shutil.which("lscpu"):
        proc = subprocess.run(["lscpu"], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, check=False)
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
        "host": first_line(["hostname"]) or platform.node(),
        "kernel": first_line(["uname", "-sr"]) or platform.release(),
        "cpu": cpu,
        "cores": str(os.cpu_count() or 0),
        "distro": distro,
        "python": platform.python_version(),
        "gcc": first_line(["gcc", "--version"]) if shutil.which("gcc") else "gcc unavailable",
        "rustc": first_line(["rustc", "--version"]) if shutil.which("rustc") else "rustc unavailable",
        "cc": first_line(["cc", "--version"]) if shutil.which("cc") else "cc unavailable",
    }


def write_tree(root_dir, nfiles):
    root_dir.mkdir(parents=True, exist_ok=True)
    for i in range(nfiles):
        path = root_dir / f"a{i % 3}" / f"b{(i // 3) % 4}" / f"c{(i // 12) % 2}"
        path.mkdir(parents=True, exist_ok=True)
        size = 1 + ((i * 37 + 11) % 97)
        data = bytes((((j * 37) + 11) & 255) for j in range(size))
        (path / f"f{i:05d}.bin").write_bytes(data)


def build_compiler(seed, scratch):
    obj = scratch / "compiler.o"
    binary = scratch / "compiler"
    proc = run_capped([ASM, seed, obj])
    if proc.returncode != 0:
        raise BenchError(f"assembler on {display(seed)} failed rc={proc.returncode}")
    proc = run_capped(["cc", "-o", binary, obj])
    if proc.returncode != 0:
        raise BenchError(f"cc compiler failed rc={proc.returncode}")
    return binary


def build_talma(compiler, src, scratch):
    src_base = ROOT / "benchmarks" / "workloads" / "dir_walk" / "dir_walk"
    clif = scratch / "dir_walk.clif"
    obj = scratch / "dir_walk.o"
    binary = scratch / "dir_walk_talma"
    proc = run_capped([compiler, "-I", ROOT / "stdlib" / "lib", src],
                      stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        raise BenchError(f"talma compile failed {display(src)}: "
                         f"{proc.stderr.decode('utf-8', 'replace').splitlines()[:2]}")
    if not proc.stdout:
        raise BenchError(f"talma compile produced empty CLIF: {display(src)}")
    clif.write_bytes(proc.stdout)
    proc = run_capped([ASM, clif, obj])
    if proc.returncode != 0:
        raise BenchError("assembler on dir_walk CLIF failed")
    proc = run_capped(["cc", "-o", binary, obj])
    if proc.returncode != 0:
        raise BenchError("cc dir_walk failed")
    return binary, clif


def build_peers(scratch):
    base = ROOT / "benchmarks" / "workloads" / "dir_walk" / "dir_walk"
    c_src = base.with_suffix(".c")
    rs_src = base.with_suffix(".rs")
    bins = {
        "src_talma": base.with_suffix(".talma"),
        "src_c": c_src,
        "src_rs": rs_src,
    }
    for label, path in (("Talma", bins["src_talma"]), ("C", c_src), ("Rust", rs_src)):
        if not path.is_file():
            raise BenchError(f"missing {label} peer source: {display(path)}")
    c0 = scratch / "dir_walk_c0"
    c2 = scratch / "dir_walk_c2"
    rs = scratch / "dir_walk_rs"
    proc = run_capped(["gcc", "-O0", "-o", c0, c_src])
    if proc.returncode != 0:
        raise BenchError("gcc -O0 failed for dir_walk")
    proc = run_capped(["gcc", "-O2", "-o", c2, c_src])
    if proc.returncode != 0:
        raise BenchError("gcc -O2 failed for dir_walk")
    proc = run_capped(["rustc", "-O", "-o", rs, rs_src])
    if proc.returncode != 0:
        raise BenchError("rustc -O failed for dir_walk")
    bins.update({"c0": c0, "c2": c2, "rust": rs})
    return bins


def run_capture(cmd):
    proc = run_capped(cmd, cap=RUN_CAP, stdout=subprocess.PIPE,
                      stderr=subprocess.PIPE)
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
    times = [timed_once(cmd) for _ in range(N)]
    return {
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


def parse_args(argv):
    ap = argparse.ArgumentParser(
        prog="current/test/dir_walk_extended.py",
        description="Extended dir_walk protocol helper for the performance milestone",
    )
    ap.add_argument("--seed", default=str(ROOT / "current" / "frozen.clif"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--check", action="store_true")
    return ap.parse_args(argv)


def prepare(seed, scratch, nfiles):
    if not ASM.is_file():
        raise BenchError(f"missing assembler: {display(ASM)}")
    for tool in ("gcc", "rustc", "cmp"):
        if not shutil.which(tool):
            raise BenchError(f"missing {tool}")
    compiler = build_compiler(seed, scratch)
    bins = build_peers(scratch)
    talma, clif = build_talma(compiler, bins["src_talma"], scratch)
    bins["talma"] = talma
    tree = scratch / f"tree_{nfiles}"
    write_tree(tree, nfiles)
    return compiler, clif, bins, tree


def check_mode(seed, scratch):
    try:
        _, _, bins, tree = prepare(seed, scratch, NFILES)
        outs = {}
        for impl in ("talma", "c0", "c2", "rust"):
            data = run_capture([bins[impl], str(tree)])
            path = scratch / f"check_{impl}.out"
            path.write_bytes(data)
            outs[impl] = path
        for impl in ("c0", "c2", "rust"):
            if not cmp_files(outs["talma"], outs[impl]):
                raise BenchError(f"output mismatch talma vs {impl}")
        got = outs["talma"].read_text(encoding="utf-8").strip()
        if got != EXPECTED_OUTPUT:
            raise BenchError(f"output {got!r} expected {EXPECTED_OUTPUT!r}")
    except BenchError as exc:
        fail(str(exc))
    print(f"DIR WALK EXTENDED CHECK OK: {NFILES} files output {EXPECTED_OUTPUT!r} "
          "talma/c0/c2/rust byte-equal no timing performed no record written")


def measure_mode(seed, out_path, scratch):
    try:
        quiet = quiet_check()
        meta = host_metadata()
        seed_bytes = seed.read_bytes()
        seed_sha = sha256_bytes(seed_bytes)
        compiler, clif, bins, tree = prepare(seed, scratch, NFILES)
        outs = {}
        for impl in ("talma", "c0", "c2", "rust"):
            data = run_capture([bins[impl], str(tree)])
            path = scratch / f"eq_{impl}.out"
            path.write_bytes(data)
            outs[impl] = path
        for impl in ("c0", "c2", "rust"):
            if not cmp_files(outs["talma"], outs[impl]):
                raise BenchError(f"output mismatch before timing: talma vs {impl}")
        got = outs["talma"].read_text(encoding="utf-8").strip()
        if got != EXPECTED_OUTPUT:
            raise BenchError(f"output {got!r} expected {EXPECTED_OUTPUT!r}")
        noop_c = scratch / "noop.c"
        noop = scratch / "noop"
        noop_c.write_text("int main(void){ return 0; }\n", encoding="utf-8")
        proc = run_capped(["gcc", "-O2", "-o", noop, noop_c])
        if proc.returncode != 0:
            raise BenchError("gcc empty-process fixture build failed")
        floor = measure_times([noop])
        results = {}
        rss = {}
        for impl in ("talma", "c0", "c2", "rust"):
            results[impl] = measure_times([bins[impl], str(tree)])
            rss[impl] = peak_rss_kib([bins[impl], str(tree)])
    except BenchError as exc:
        fail(str(exc))
    lines = []
    add = lines.append
    add("# Extended dir_walk measurement")
    add("")
    add(f"- host: `{meta['host']}`, kernel `{meta['kernel']}`, cpu `{meta['cpu']}`, "
        f"cores {meta['cores']}, distro `{meta['distro']}`")
    add(f"- python `{meta['python']}`, gcc `{meta['gcc']}`, rustc `{meta['rustc']}`")
    add(f"- seed `{display(seed)}` ({len(seed_bytes)} bytes, sha256 `{seed_sha}`)")
    add(f"- workload source `{display(bins['src_talma'])}`, compiled CLIF "
        f"{clif.stat().st_size} bytes sha256 `{sha256_bytes(clif.read_bytes())}`")
    add(f"- files {NFILES}, N={N}, warm-up {WARMUP}, output `{EXPECTED_OUTPUT}` "
        "byte-equal with `cmp` exit 0 before timing")
    add(f"- caps: {RUN_CAP} vmem and {TIME_CAP} s per run; {COMPILE_CAP} vmem compile cap")
    add(f"- quiet check: {quiet}")
    add(f"- empty-process floor: min {floor['min']:.6f} s, median "
        f"{floor['median']:.6f} s, max {floor['max']:.6f} s, variance "
        f"{floor['variance']:.3e} s^2")
    add("")
    add("| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS (KiB) |")
    add("|---|---:|---:|---:|---:|---:|")
    for impl in ("talma", "c0", "c2", "rust"):
        r = results[impl]
        add(f"| {impl} | {r['min']:.6f} | {r['median']:.6f} | {r['max']:.6f} | "
            f"{r['variance']:.3e} | {rss[impl]} |")
    t = results["talma"]["median"]
    c0 = results["c0"]["median"]
    c2 = results["c2"]["median"]
    rs = results["rust"]["median"]
    add("")
    add(f"Ratios: T/C-O0 {t / c0:.2f}x, T/C-O2 {t / c2:.2f}x, T/Rust {t / rs:.2f}x. "
        f"Floor separation: Talma median divided by floor median is "
        f"{t / floor['median']:.2f}x and divided by floor min is {t / floor['min']:.2f}x.")
    text = "\n".join(lines) + "\n"
    if out_path is not None:
        pathlib.Path(out_path).write_text(text, encoding="utf-8")
        print(f"wrote {out_path}")
    else:
        print(text, end="")


def main():
    args = parse_args(sys.argv[1:])
    seed = pathlib.Path(args.seed).resolve()
    if not seed.is_file():
        fail(f"missing seed: {display(seed)}")
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-dirwalk-ext-"))
    try:
        if args.check:
            check_mode(seed, scratch)
        else:
            measure_mode(seed, args.out, scratch)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    main()
