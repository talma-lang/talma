#!/usr/bin/env python3
"""Record-only fixed-input compiler instruction-cost instrument for talma_k17.

Compares two seed-built compilers on the same fixed input using one single
event, `perf stat -e instructions:u`, under `LC_ALL=C`, with one warm-up per
compiler, a fixed number of interleaved old/new runs, an optional `taskset`
pin, a CLIF determinism and old/new equality check, and a same-binary control.
Wall/user/sys time, peak RSS, and emitted CLIF bytes are recorded as
environment context only; no value is a pass/fail threshold and the instrument
is not a CI timing gate.
"""

import argparse
import hashlib
import json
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

ROOT = pathlib.Path(__file__).resolve().parents[2]
ASM = ROOT / "assembler" / "target" / "release" / "talma_assembler"
TIME_BIN = pathlib.Path("/usr/bin/time")
CAP_COMPILE_AS = 4_000_000_000
CAP_RUN_AS = 32_000_000_000
TIME_CAP = 60
PERF_EVENT = "instructions:u"
DEFAULT_INPUT = "current/src/compiler.talma"
DEFAULT_INCLUDE = "current/lib"
DEFAULT_OLD_SEED = "tiers/talma_k14/frozen.clif"
DEFAULT_NEW_SEED = "current/frozen.clif"

_active_proc = None
_timeout_hit = False


class InstrumentError(Exception):
    pass


class PerfUnavailable(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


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


def display(path):
    path = pathlib.Path(path)
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def resolve_path(value):
    p = pathlib.Path(value)
    if p.is_absolute():
        return p.resolve()
    return (pathlib.Path.cwd() / p).resolve()


def sha256_file(path):
    data = pathlib.Path(path).read_bytes()
    return len(data), hashlib.sha256(data).hexdigest()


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
            argv,
            stdout=stdout,
            stderr=stderr,
            env=env,
            preexec_fn=preexec_caps(as_cap),
            close_fds=True,
            start_new_session=True,
        )
    except OSError as exc:
        raise InstrumentError(f"cannot run {cmd[0]}: {exc}") from exc
    _active_proc = proc
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        proc.wait()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        _active_proc = None
    if _timeout_hit:
        raise InstrumentError(f"timeout after {timeout}s: {cmd[0]}")
    return proc.returncode


def parse_perf_output(text):
    if not text or not text.strip():
        raise InstrumentError("perf output is empty")
    if "%" in text:
        raise InstrumentError("perf output carries a scaling percentage")
    lowered = text.lower()
    if "<not supported>" in lowered or "<not counted>" in lowered or "not supported" in lowered:
        raise InstrumentError("perf event is unsupported or not counted")
    if "not counted" in lowered or "time enabled" in lowered or "time running" in lowered or "scaled" in lowered:
        raise InstrumentError("perf output carries multiplex scaling metadata")
    events = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            continue
        if s.startswith("Performance counter stats"):
            continue
        if re.match(r"^\d+\.\d+\s+seconds\s+(?:time elapsed|user|sys)$", s):
            continue
        m = re.match(
            r"^([0-9][0-9,]*)\s+([A-Za-z][A-Za-z0-9_.:/-]*)(?:\s+#.*)?$", s
        )
        if not m:
            raise InstrumentError(f"unexpected perf output line: {s}")
        events.append((m.group(1).replace(",", ""), m.group(2)))
    if len(events) != 1:
        raise InstrumentError(
            f"expected one single-event line, got {len(events)}"
        )
    count_s, name = events[0]
    if name != PERF_EVENT:
        raise InstrumentError(f"unexpected perf event: {name}")
    if not count_s.isdigit():
        raise InstrumentError(f"instructions:u count is not an integer: {count_s}")
    count = int(count_s)
    if count <= 0:
        raise InstrumentError("instructions:u count is zero")
    return count


def compute_stats(values):
    if not values:
        raise InstrumentError("no measured runs for stats")
    vals = list(values)
    med = statistics.median(vals)
    mn = min(vals)
    mx = max(vals)
    spread = ((mx - mn) / med * 100.0) if med else 0.0
    return {"min": mn, "median": med, "max": mx, "spread": spread}


def fmt_num(value):
    if isinstance(value, int):
        return str(value)
    if abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    return f"{value:.3f}".rstrip("0").rstrip(".")


def parse_elapsed(raw):
    raw = raw.strip()
    parts = raw.split(":")
    try:
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
        if len(parts) == 2:
            return int(parts[0]) * 60 + float(parts[1])
        return float(parts[0])
    except (ValueError, IndexError) as exc:
        raise InstrumentError(f"cannot parse elapsed time: {raw}") from exc


def parse_time_v(path):
    try:
        text = pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise InstrumentError(f"cannot read time output: {exc}") from exc

    def field(pattern):
        m = re.search(pattern, text, re.M)
        if not m:
            raise InstrumentError(f"time output missing field: {pattern}")
        return m.group(1).strip()

    wall_raw = field(r"Elapsed \(wall clock\) time.*:\s*([0-9:.]+)\s*$")
    user_s = float(field(r"User time \(seconds\):\s*([0-9.]+)"))
    sys_s = float(field(r"System time \(seconds\):\s*([0-9.]+)"))
    rss_kb = int(field(r"Maximum resident set size \(kbytes\):\s*([0-9]+)"))
    return parse_elapsed(wall_raw), user_s, sys_s, rss_kb


def resolve_perf_bin(perf_arg):
    if perf_arg:
        candidate = pathlib.Path(perf_arg)
        if not candidate.exists():
            raise PerfUnavailable(f"perf binary not found: {perf_arg}")
        if not os.access(candidate, os.X_OK):
            raise PerfUnavailable(f"perf binary not executable: {perf_arg}")
        return str(candidate.resolve())
    found = shutil.which("perf")
    if not found:
        raise PerfUnavailable("perf not found on PATH")
    return found


def read_paranoid():
    try:
        return pathlib.Path("/proc/sys/kernel/perf_event_paranoid").read_text().strip()
    except OSError:
        return "unknown"


def perf_version(perf_bin):
    try:
        proc = subprocess.run(
            [perf_bin, "--version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=10,
            check=False,
            env={**os.environ, "LC_ALL": "C"},
        )
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    line = proc.stdout.strip().splitlines()
    return line[0].strip() if line else "unknown"


def probe_perf(perf_bin):
    try:
        proc = subprocess.run(
            [perf_bin, "stat", "-e", PERF_EVENT, "--", "true"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=TIME_CAP,
            check=False,
            env={**os.environ, "LC_ALL": "C"},
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise PerfUnavailable(f"probe could not run: {exc}") from exc
    if proc.returncode != 0:
        first = proc.stderr.strip().splitlines()
        detail = first[0] if first else f"exit {proc.returncode}"
        raise PerfUnavailable(f"probe exited {proc.returncode}: {detail}")
    try:
        return parse_perf_output(proc.stderr)
    except InstrumentError as exc:
        raise PerfUnavailable(f"probe output invalid: {exc}") from exc


def build_compile_cmd(compiler, input_path, includes):
    cmd = [str(compiler)]
    for inc in includes:
        cmd += ["-I", str(inc)]
    cmd.append(str(input_path))
    return cmd


def run_env():
    env = dict(os.environ)
    env["LC_ALL"] = "C"
    return env


def build_compiler(seed, scratch, label):
    if not seed.is_file():
        raise InstrumentError(f"missing seed: {display(seed)}")
    obj = scratch / f"{label}.o"
    binary = scratch / f"{label}-compiler"
    env = run_env()
    rc = run_capped([ASM, seed, obj], CAP_COMPILE_AS, stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE, env=env)
    if rc != 0:
        raise InstrumentError(f"assembler on {display(seed)} exited {rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS,
                    stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=env)
    if rc != 0:
        raise InstrumentError(f"cc on {label} exited {rc}")
    if not os.access(binary, os.X_OK):
        raise InstrumentError(f"built compiler not executable: {binary}")
    return binary


def measure_once(perf_bin, side, idx, binary, input_path, includes, scratch,
                 taskset_bin, cpu, mutate=None):
    runs_dir = scratch / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)
    perf_file = runs_dir / f"{side}_{idx}.perf"
    time_file = runs_dir / f"{side}_{idx}.time"
    clif_file = runs_dir / f"{side}_{idx}.clif"
    err_file = runs_dir / f"{side}_{idx}.err"
    compile_cmd = build_compile_cmd(binary, input_path, includes)
    perf_cmd = [perf_bin, "stat", "-e", PERF_EVENT, "-o", str(perf_file), "--"] + compile_cmd
    if taskset_bin:
        perf_cmd = [taskset_bin, "-c", str(cpu)] + perf_cmd
    full_cmd = [str(TIME_BIN), "-v", "-o", str(time_file)] + perf_cmd
    with open(clif_file, "wb") as out, open(err_file, "wb") as err:
        rc = run_capped(full_cmd, CAP_RUN_AS, stdout=out, stderr=err,
                        env=run_env(), timeout=TIME_CAP)
    if rc != 0:
        detail = err_file.read_text(encoding="utf-8", errors="replace").strip()
        raise InstrumentError(
            f"{side} run {idx}: compiler exited {rc}"
            + (f": {detail.splitlines()[0]}" if detail else "")
        )
    err_text = err_file.read_text(encoding="utf-8", errors="replace")
    if err_text:
        raise InstrumentError(f"{side} run {idx}: compiler stderr not empty: {err_text.splitlines()[0]}")
    try:
        perf_text = perf_file.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise InstrumentError(f"{side} run {idx}: perf output missing: {exc}") from exc
    count = parse_perf_output(perf_text)
    wall_s, user_s, sys_s, rss_kb = parse_time_v(time_file)
    clif_size, clif_sha = sha256_file(clif_file)
    if clif_size <= 0:
        raise InstrumentError(f"{side} run {idx}: emitted CLIF is empty")
    return {
        "side": side,
        "idx": idx,
        "instructions": count,
        "wall_s": wall_s,
        "user_s": user_s,
        "sys_s": sys_s,
        "rss_kb": rss_kb,
        "clif_bytes": clif_size,
        "clif_sha": clif_sha,
        "clif_file": str(clif_file),
    }


def check_determinism(records, side):
    seen = {}
    for rec in records:
        seen.setdefault((rec["clif_sha"], rec["clif_bytes"]), []).append(rec["idx"])
    if len(seen) != 1:
        detail = ", ".join(
            f"bytes={size} sha={sha[:12]} runs={idxs}"
            for (sha, size), idxs in seen.items()
        )
        raise InstrumentError(
            f"{side}: repeated compiles emitted different CLIF ({detail})"
        )
    sha, size = next(iter(seen))
    return size, sha


def summarize_context(records):
    return {
        "wall_s": statistics.median(r["wall_s"] for r in records),
        "user_s": statistics.median(r["user_s"] for r in records),
        "sys_s": statistics.median(r["sys_s"] for r in records),
        "rss_kb": statistics.median(r["rss_kb"] for r in records),
    }


def run_instrument(args):
    paranoid = read_paranoid()
    try:
        perf_bin = resolve_perf_bin(args.perf_bin)
        probe_count = probe_perf(perf_bin)
    except PerfUnavailable as exc:
        line = (
            f"[skip] perf instructions:u unavailable: {exc.reason} "
            f"(perf_event_paranoid={paranoid})"
        )
        print(line)
        if args.require_perf:
            return 2
        return 0

    if args.runs < 2:
        raise InstrumentError("--runs must be at least 2")
    if args.cpu < 0:
        raise InstrumentError("--cpu must be a non-negative integer")

    input_path = resolve_path(args.input)
    includes = [resolve_path(inc) for inc in args.include]
    old_seed = resolve_path(args.old_seed)
    new_seed = resolve_path(args.new_seed)
    for label, path in (("input", input_path), ("old seed", old_seed), ("new seed", new_seed)):
        if not path.is_file():
            raise InstrumentError(f"missing {label}: {display(path)}")
    for inc in includes:
        if not inc.is_dir():
            raise InstrumentError(f"missing include directory: {display(inc)}")
    if not ASM.is_file() or not os.access(ASM, os.X_OK):
        raise InstrumentError(f"assembler missing or not executable: {display(ASM)}")
    if not TIME_BIN.is_file() or not os.access(TIME_BIN, os.X_OK):
        raise InstrumentError(f"/usr/bin/time missing or not executable")

    taskset_bin = shutil.which("taskset")
    if taskset_bin:
        pin_desc = f"cpu {args.cpu} (taskset -c {args.cpu})"
    else:
        pin_desc = f"unpinned (taskset missing; requested cpu {args.cpu})"

    input_size, input_sha = sha256_file(input_path)
    old_seed_size, old_seed_sha = sha256_file(old_seed)
    new_seed_size, new_seed_sha = sha256_file(new_seed)
    version = perf_version(perf_bin)

    print("talma_k17 fixed-input instruction cost instrument (record-only; not a gate)")
    print(f"host={platform.node()}")
    print(f"kernel={platform.release()}")
    print(f"perf_version={version}")
    print(f"perf_event_paranoid={paranoid}")
    print(f"perf_event={PERF_EVENT} (single event, LC_ALL=C)")
    print(f"probe=ok instructions:u={probe_count}")
    print(f"old_seed={display(old_seed)} size={old_seed_size} sha256={old_seed_sha}")
    print(f"new_seed={display(new_seed)} size={new_seed_size} sha256={new_seed_sha}")
    print(f"input={display(input_path)} size={input_size} sha256={input_sha}")
    for inc in includes:
        print(f"include={display(inc)}")
    print(f"runs={args.runs} per side; warm_up=1 per compiler")
    print(f"cpu={pin_desc}")
    print("caps=compile 4 GB vmem 60 s; run 32 GB vmem 60 s; ulimit -c 0")

    with tempfile.TemporaryDirectory(prefix="talma-k17-cost-") as tmp:
        scratch = pathlib.Path(tmp)
        old_bin = build_compiler(old_seed, scratch, "old")
        new_bin = build_compiler(new_seed, scratch, "new")

        warmups = {}
        for side, binary in (("old", old_bin), ("new", new_bin)):
            rec = measure_once(perf_bin, f"warmup_{side}", 0, binary,
                               input_path, includes, scratch, taskset_bin, args.cpu)
            warmups[side] = rec["instructions"]
            print(f"[warm-up] {side} instructions:u={rec['instructions']}")

        all_runs = {"old": [], "new": [], "control_a": [], "control_b": []}
        for idx in range(1, args.runs + 1):
            for side, binary in (
                ("old", old_bin),
                ("new", new_bin),
                ("control_a", new_bin),
                ("control_b", new_bin),
            ):
                rec = measure_once(perf_bin, side, idx, binary, input_path,
                                   includes, scratch, taskset_bin, args.cpu)
                all_runs[side].append(rec)
                print(
                    f"[run] {side} #{idx} instructions:u={rec['instructions']} "
                    f"wall_s={rec['wall_s']:.6f} user_s={rec['user_s']:.6f} "
                    f"sys_s={rec['sys_s']:.6f} rss_kb={rec['rss_kb']} "
                    f"clif_bytes={rec['clif_bytes']}"
                )

        clif = {}
        for side in ("old", "new", "control_a", "control_b"):
            clif[side] = check_determinism(all_runs[side], side)
        if clif["control_a"] != clif["control_b"]:
            raise InstrumentError(
                "same-binary control runs emitted different CLIF across control sides"
            )

        stats = {side: compute_stats([r["instructions"] for r in recs])
                 for side, recs in all_runs.items()}
        control_spread = max(stats["control_a"]["spread"], stats["control_b"]["spread"])
        old_med = stats["old"]["median"]
        new_med = stats["new"]["median"]
        delta = new_med - old_med
        delta_pct = (delta / old_med * 100.0) if old_med else 0.0
        clif_equal = clif["old"] == clif["new"]
        old_size, old_sha = clif["old"]
        new_size, new_sha = clif["new"]
        old_ctx = summarize_context(all_runs["old"])
        new_ctx = summarize_context(all_runs["new"])

        for side in ("old", "new", "control_a", "control_b"):
            s = stats[side]
            print(
                f"{side}: instructions:u min={fmt_num(s['min'])} "
                f"median={fmt_num(s['median'])} max={fmt_num(s['max'])} "
                f"spread={s['spread']:.6f}%"
            )
        print(f"control_spread={control_spread:.6f}% (max of control_a and control_b spreads)")
        print(
            f"clif: old_bytes={old_size} old_sha256={old_sha} "
            f"new_bytes={new_size} new_sha256={new_sha} "
            f"clif_equality={'equal' if clif_equal else 'different'} "
            f"({'clif_A == clif_B' if clif_equal else 'clif_A != clif_B'})"
        )
        if clif_equal:
            print("emission_neutral=yes (old/new CLIF byte-identical)")
        else:
            print(
                "emission_neutral=no (old/new CLIF differ; delta is measured "
                "context, not an emission-neutral comparison)"
            )
        print(
            f"delta instructions:u: {fmt_num(delta)} ({delta_pct:+.4f}%) "
            "(new median minus old median, relative to old median)"
        )
        print(
            f"context: wall_s old_median={old_ctx['wall_s']:.6f} "
            f"new_median={new_ctx['wall_s']:.6f}; "
            f"user_s old_median={old_ctx['user_s']:.6f} "
            f"new_median={new_ctx['user_s']:.6f}; "
            f"sys_s old_median={old_ctx['sys_s']:.6f} "
            f"new_median={new_ctx['sys_s']:.6f}; "
            f"peak_rss_kib old_median={old_ctx['rss_kb']} "
            f"new_median={new_ctx['rss_kb']} "
            "(environment context only; wall is not the cost metric)"
        )
        print(
            f"[result] old_median={fmt_num(old_med)} new_median={fmt_num(new_med)} "
            f"delta={fmt_num(delta)} delta_pct={delta_pct:+.4f}% "
            f"old_spread={stats['old']['spread']:.6f}% "
            f"new_spread={stats['new']['spread']:.6f}% "
            f"control_spread={control_spread:.6f}% "
            f"clif_equality={'equal' if clif_equal else 'different'} "
            f"emission_neutral={'yes' if clif_equal else 'no'}"
        )
    return 0


def _write_stub(path):
    stub = r'''#!/usr/bin/env python3
import json, os, pathlib, subprocess, sys

log_path = pathlib.Path(os.environ["STUB_PERF_LOG"])
argv = sys.argv[1:]
entry = {"argv": argv, "lc_all": os.environ.get("LC_ALL")}

def log():
    with open(log_path, "a", encoding="utf-8") as h:
        h.write(json.dumps(entry) + "\n")

def write_perf(outfile, count):
    text = (
        " Performance counter stats for 'cmd':\n\n"
        f"            {count}      instructions:u\n\n"
        "       0.000000000 seconds time elapsed\n"
    )
    pathlib.Path(outfile).write_text(text, encoding="utf-8")

if "stat" not in argv:
    sys.exit(90)
if "--" in argv:
    cmd = argv[argv.index("--") + 1:]
else:
    cmd = []
if cmd == ["true"]:
    entry["kind"] = "probe"
    log()
    sys.stderr.write(
        " Performance counter stats for 'true':\n\n"
        "            123      instructions:u\n\n"
        "       0.000000000 seconds time elapsed\n"
    )
    sys.exit(0)

outfile = None
if "-o" in argv:
    outfile = argv[argv.index("-o") + 1]
seq_file = pathlib.Path(os.environ["STUB_PERF_SEQ"])
seq = int(seq_file.read_text().strip()) if seq_file.exists() else 0
seq += 1
seq_file.write_text(str(seq), encoding="utf-8")
counts_file = pathlib.Path(os.environ["STUB_PERF_COUNTS"])
lines = [l.strip() for l in counts_file.read_text().splitlines() if l.strip()]
count = lines[0] if lines else "123456"
counts_file.write_text("\n".join(lines[1:]) + ("\n" if len(lines) > 1 else ""), encoding="utf-8")
entry["kind"] = "measure"
entry["outfile"] = outfile
entry["seq"] = seq
entry["command"] = cmd
log()
rc = subprocess.run(cmd, check=False).returncode
mutate = os.environ.get("STUB_PERF_MUTATE_MEASURE_SEQ")
if mutate and str(seq) == mutate:
    sys.stdout.buffer.write(b";stub-mutated-clif\n")
    sys.stdout.buffer.flush()
if outfile:
    write_perf(outfile, count)
sys.exit(rc)
'''
    path.write_text(stub, encoding="utf-8")
    path.chmod(0o755)


def _expect_parse_error(text, label):
    try:
        parse_perf_output(text)
    except InstrumentError:
        return
    raise InstrumentError(f"self-test parse fault accepted: {label}")


def _run_cli(extra_args, env):
    cmd = [sys.executable, str(pathlib.Path(__file__).resolve())] + extra_args
    return subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
        check=False,
    )


def self_test():
    valid = (
        " Performance counter stats for 'cmd':\n\n"
        "           12345      instructions:u\n\n"
        "       0.000429520 seconds time elapsed\n"
        "       0.000476000 seconds user\n"
        "       0.000000000 seconds sys\n"
    )
    if parse_perf_output(valid) != 12345:
        raise InstrumentError("self-test parse positive failed")
    _expect_parse_error("", "empty")
    _expect_parse_error(" Performance counter stats for 'cmd':\n\n 0.1 seconds time elapsed\n", "missing count")
    _expect_parse_error(
        " Performance counter stats for 'cmd':\n\n"
        "           1000      instructions:u\n"
        "            500      cycles:u\n\n"
        "       0.1 seconds time elapsed\n",
        "multi-event",
    )
    _expect_parse_error(
        " Performance counter stats for 'cmd':\n\n"
        "           1000      instructions:u  (50.00%)\n\n"
        "       0.1 seconds time elapsed\n",
        "scaled",
    )
    _expect_parse_error(
        " Performance counter stats for 'cmd':\n\n"
        "     <not supported>      instructions:u\n\n"
        "       0.1 seconds time elapsed\n",
        "unsupported",
    )
    st = compute_stats([1000, 1010])
    if st["median"] != 1005 or abs(st["spread"] - (10 / 1005 * 100)) > 1e-9:
        raise InstrumentError("self-test spread computation failed")
    if DEFAULT_INPUT != "current/src/compiler.talma" or DEFAULT_INCLUDE != "current/lib":
        raise InstrumentError("self-test default fixed input/include changed")

    with tempfile.TemporaryDirectory(prefix="talma-k17-selftest-") as tmp:
        tmp = pathlib.Path(tmp)
        stub = tmp / "stub-perf"
        _write_stub(stub)
        log = tmp / "stub.log"
        counts = tmp / "counts.txt"
        counts.write_text("777\n777\n1000\n900\n500\n500\n1010\n910\n505\n505\n", encoding="utf-8")
        seq = tmp / "seq.txt"
        env = dict(os.environ)
        env.update({
            "STUB_PERF_LOG": str(log),
            "STUB_PERF_COUNTS": str(counts),
            "STUB_PERF_SEQ": str(seq),
        })
        proc = _run_cli(["--perf-bin", str(stub), "--runs", "2"], env)
        if proc.returncode != 0:
            raise InstrumentError(f"self-test positive run exited {proc.returncode}: {proc.stderr.strip()[:200]}")
        out = proc.stdout
        for token in (
            "perf_event=instructions:u (single event, LC_ALL=C)",
            "perf_version=",
            "perf_event_paranoid=",
            "host=",
            "kernel=",
            "runs=2 per side; warm_up=1 per compiler",
            "cpu=",
            "input=current/src/compiler.talma",
            "include=current/lib",
            "old: instructions:u min=1000 median=1005 max=1010 spread=0.995025%",
            "new: instructions:u min=900 median=905 max=910 spread=1.104972%",
            "control_a: instructions:u min=500 median=502.5 max=505",
            "control_b: instructions:u min=500 median=502.5 max=505",
            "delta instructions:u: -100 (-9.9502%)",
            "clif_equality=different (clif_A != clif_B)",
            "emission_neutral=no",
            "wall_s old_median=",
            "user_s old_median=",
            "sys_s old_median=",
            "peak_rss_kib old_median=",
            "clif_bytes=",
        ):
            if token not in out:
                raise InstrumentError(f"self-test report missing token: {token}")

        entries = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
        if not entries or entries[0].get("kind") != "probe":
            raise InstrumentError("self-test probe was not invoked first")
        for entry in entries:
            if entry.get("lc_all") != "C":
                raise InstrumentError("self-test invocation did not run under LC_ALL=C")
            argv = entry.get("argv", [])
            if "--" not in argv or "stat" not in argv:
                raise InstrumentError("self-test invocation shape differs")
            e_positions = [i for i, a in enumerate(argv) if a == "-e"]
            if len(e_positions) != 1 or argv[e_positions[0] + 1] != "instructions:u":
                raise InstrumentError("self-test invocation is not single-event instructions:u")
            if entry.get("kind") == "measure" and "--" in argv:
                cmd = argv[argv.index("--") + 1:]
                if not any("current/src/compiler.talma" in a for a in cmd):
                    raise InstrumentError("self-test invocation missing fixed input")
                inc_positions = [i for i, a in enumerate(cmd) if a == "-I"]
                if not any("current/lib" in cmd[i + 1] for i in inc_positions if i + 1 < len(cmd)):
                    raise InstrumentError("self-test invocation missing -I current/lib")
        measures = [e for e in entries if e.get("kind") == "measure"]
        names = [pathlib.Path(e["outfile"]).name for e in measures]
        expected = [
            "warmup_old_0.perf", "warmup_new_0.perf",
            "old_1.perf", "new_1.perf", "control_a_1.perf", "control_b_1.perf",
            "old_2.perf", "new_2.perf", "control_a_2.perf", "control_b_2.perf",
        ]
        if names != expected:
            raise InstrumentError(f"self-test warm-up/interleave order differs: {names}")
        compilers = {
            pathlib.Path(e["command"][0]).name for e in measures if e.get("command")
        }
        if "old-compiler" not in compilers or "new-compiler" not in compilers:
            raise InstrumentError("self-test old/new compiler binaries not both used")
        for e in measures:
            name = pathlib.Path(e["outfile"]).name
            binary = pathlib.Path(e["command"][0]).name
            if name.startswith("old_") and binary != "old-compiler":
                raise InstrumentError("self-test old side used wrong binary")
            if (name.startswith("new_") or name.startswith("control_")) and binary != "new-compiler":
                raise InstrumentError("self-test new/control side used wrong binary")
        if "control_spread=" not in out:
            raise InstrumentError("self-test missing control spread")

        tiny = tmp / "tiny.talma"
        tiny.write_text("(defn main () i32 0)\n", encoding="utf-8")
        fault_counts = tmp / "fault_counts.txt"
        fault_counts.write_text("\n".join(["5"] * 10) + "\n", encoding="utf-8")
        fault_log = tmp / "fault.log"
        fault_seq = tmp / "fault_seq.txt"
        fault_env = dict(env)
        fault_env.update({
            "STUB_PERF_LOG": str(fault_log),
            "STUB_PERF_COUNTS": str(fault_counts),
            "STUB_PERF_SEQ": str(fault_seq),
            "STUB_PERF_MUTATE_MEASURE_SEQ": "4",
        })
        fault_proc = _run_cli(
            [
                "--perf-bin", str(stub), "--runs", "2",
                "--input", str(tiny),
                "--include", str(ROOT / "current" / "lib"),
                "--old-seed", str(ROOT / "current" / "frozen.clif"),
                "--new-seed", str(ROOT / "current" / "frozen.clif"),
            ],
            fault_env,
        )
        if fault_proc.returncode == 0:
            raise InstrumentError("self-test accepted mutated repeated-run CLIF")
        if "different CLIF" not in (fault_proc.stdout + fault_proc.stderr):
            raise InstrumentError("self-test determinism fault diagnostic missing")

    print(
        "SELF-TEST OK: parse=ok single_event=ok lc_all=C warmup=2 "
        "interleave=old,new,control_a,control_b spread=ok "
        "control=ok fixed_input=ok include=ok clif_equality=ok "
        "determinism_fault=rejected context_fields=ok"
    )
    return 0


def main():
    ap = argparse.ArgumentParser(
        description="Record-only fixed-input compiler instruction-cost instrument (talma_k17)."
    )
    ap.add_argument("--input", default=DEFAULT_INPUT,
                    help=f"fixed input source (default {DEFAULT_INPUT})")
    ap.add_argument("--include", action="append", default=None,
                    help=f"include directory; repeatable (default {DEFAULT_INCLUDE})")
    ap.add_argument("--old-seed", default=DEFAULT_OLD_SEED,
                    help=f"parent seed (default {DEFAULT_OLD_SEED})")
    ap.add_argument("--new-seed", default=DEFAULT_NEW_SEED,
                    help=f"child seed (default {DEFAULT_NEW_SEED})")
    ap.add_argument("--runs", type=int, default=3,
                    help="measured runs per side (default 3, minimum 2)")
    ap.add_argument("--cpu", type=int, default=0,
                    help="CPU to pin with taskset when available (default 0)")
    ap.add_argument("--perf-bin", default=None,
                    help="perf binary path override (used by self-test)")
    ap.add_argument("--require-perf", action="store_true",
                    help="exit nonzero when perf instructions:u is unavailable")
    ap.add_argument("--self-test", action="store_true",
                    help="run parser, ordering, warm-up, spread, and fault self-test with a stub perf")
    args = ap.parse_args()
    if args.include is None:
        args.include = [DEFAULT_INCLUDE]
    try:
        if args.self_test:
            return self_test()
        return run_instrument(args)
    except InstrumentError as exc:
        print(f"INSTRUCTION COST FAIL: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
