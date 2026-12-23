#!/usr/bin/env python3
"""Hyperfart wall-time and peak-RSS pilot for the extended dir_walk protocol.

This pilot compares the existing Python timing/RSS loop in
current/test/dir_walk_extended.py with hyperfart on the same prepared
binaries, generated tree, caps, quiet check, and pre-timing output equality.
It does not replace the runner and asserts no timing threshold.
"""

import argparse
import datetime
import hashlib
import importlib.util
import json
import os
import pathlib
import platform
import shlex
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile

SCRIPT = pathlib.Path(__file__).resolve()
ROOT = SCRIPT.parents[2]
RUNNER = ROOT / "current" / "test" / "dir_walk_extended.py"
DEFAULT_SEED = ROOT / "current" / "frozen.clif"
DEFAULT_OUT = ROOT / "benchmarks" / "hyperfart" / "DIRWALK_PILOT.md"
DEFAULT_HYPERFART = "/home/hakim/Projects/ai/vibe/hyperfart/bin/hyperfart"
IMPLS = ("talma", "c0", "c2", "rust", "noop")
RSS_SAMPLES = 21


class PilotError(Exception):
    pass


def fail(message):
    print(f"HYPERFART DIR_WALK PILOT FAIL: {message}", file=sys.stderr)
    sys.exit(1)


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).replace(
        microsecond=0).isoformat().replace("+00:00", "Z")


def sha256_file(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def load_runner():
    if not RUNNER.is_file():
        raise PilotError(f"missing runner module: {RUNNER}")
    spec = importlib.util.spec_from_file_location("dir_walk_extended", RUNNER)
    if spec is None or spec.loader is None:
        raise PilotError(f"cannot load runner module: {RUNNER}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def require_tool(name):
    path = shutil.which(name)
    if not path:
        raise PilotError(f"missing required tool: {name}")
    return path


def first_line(cmd):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          text=True, check=False)
    return (proc.stdout.splitlines() or [""])[0].strip()


def hyperfart_provenance(path):
    if not path.is_file():
        raise PilotError(f"missing hyperfart binary: {path}")
    if not os.access(path, os.X_OK):
        raise PilotError(f"hyperfart binary is not executable: {path}")
    data = path.read_bytes()
    version = first_line([str(path), "--version"])
    if not version:
        raise PilotError(f"hyperfart --version failed: {path}")
    return {
        "path": str(path),
        "version": version,
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def check_outputs(mod, bins, tree, scratch):
    outs = {}
    for impl in ("talma", "c0", "c2", "rust"):
        data = mod.run_capture([bins[impl], str(tree)])
        path = scratch / f"eq_{impl}.out"
        path.write_bytes(data)
        outs[impl] = path
    for impl in ("c0", "c2", "rust"):
        if not mod.cmp_files(outs["talma"], outs[impl]):
            raise PilotError(f"output mismatch before timing: talma vs {impl}")
    got = outs["talma"].read_text(encoding="utf-8").strip()
    if got != mod.EXPECTED_OUTPUT:
        raise PilotError(f"output {got!r} expected {mod.EXPECTED_OUTPUT!r}")
    for impl in ("talma", "c0", "c2", "rust"):
        if outs["talma"].read_bytes() != outs[impl].read_bytes():
            raise PilotError(f"output mismatch before timing: talma vs {impl}")
    return got


def build_noop(mod, scratch):
    noop_c = scratch / "noop.c"
    noop = scratch / "noop"
    noop_c.write_text("int main(void){ return 0; }\n", encoding="utf-8")
    proc = mod.run_capped(["gcc", "-O2", "-o", str(noop), str(noop_c)])
    if proc.returncode != 0:
        raise PilotError("gcc empty-process fixture build failed")
    return noop


def hyperfart_workload_command(prlimit, mod, impl, binary, tree):
    tokens = [prlimit, f"--as={mod.RUN_CAP}", f"--cpu={mod.TIME_CAP}", "--",
              str(binary)]
    if impl != "noop":
        tokens.append(str(tree))
    return shlex.join(tokens)


def run_hyperfart(hyperfart_bin, mod, json_path, command, outer_timeout):
    argv = [
        str(hyperfart_bin),
        "-N",
        "-w", str(mod.WARMUP),
        "-r", str(mod.N),
        "--style", "none",
        "--metrics", "time_wall_clock,memory_peak_resident",
        f"--export-json={json_path}",
        command,
    ]
    proc = subprocess.Popen(
        argv,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    try:
        out, err = proc.communicate(timeout=outer_timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            proc.communicate(timeout=10)
        except Exception:
            pass
        raise PilotError(
            f"hyperfart outer wall timeout after {outer_timeout}s: {command}")
    if proc.returncode != 0:
        detail = (err or out or "").strip().splitlines()[:2]
        raise PilotError(
            f"hyperfart failed rc={proc.returncode}: {command}: {detail}")
    if not json_path.is_file():
        raise PilotError(f"hyperfart wrote no JSON: {json_path}")
    if not json_path.read_text(encoding="utf-8").strip():
        raise PilotError(f"hyperfart wrote empty JSON: {json_path}")


def parse_hyperfart_json(path, mod, expected_runs):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PilotError(f"cannot parse hyperfart JSON {path}: {exc}") from exc
    if data.get("schema_version") != 2:
        raise PilotError(
            f"hyperfart JSON schema_version is {data.get('schema_version')!r}, expected 2")
    results = data.get("results")
    if not isinstance(results, list) or len(results) != 1:
        raise PilotError("hyperfart JSON does not contain exactly one result")
    measurements = results[0].get("measurements")
    if not isinstance(measurements, list) or len(measurements) != expected_runs:
        raise PilotError(
            f"hyperfart JSON has {len(measurements) if isinstance(measurements, list) else 'no'} "
            f"measurements, expected {expected_runs}")
    times = []
    memory = []
    for index, entry in enumerate(measurements):
        if entry.get("exit_code") != 0:
            raise PilotError(
                f"hyperfart measurement {index} exit_code={entry.get('exit_code')!r}")
        wall = entry.get("time_wall_clock")
        mem = entry.get("memory_peak_resident")
        if not isinstance(wall, dict) or not isinstance(mem, dict):
            raise PilotError(f"hyperfart measurement {index} missing wall or memory")
        if wall.get("unit") != "second":
            raise PilotError(f"hyperfart measurement {index} wall unit {wall.get('unit')!r}")
        if mem.get("unit") != "byte":
            raise PilotError(f"hyperfart measurement {index} memory unit {mem.get('unit')!r}")
        times.append(float(wall["value"]))
        memory.append(float(mem["value"]))
    return times, memory


def summarize(values):
    return {
        "n": len(values),
        "min": min(values),
        "median": statistics.median(values),
        "max": max(values),
        "variance": statistics.pvariance(values),
        "spread": max(values) - min(values),
    }


def pct_diff(new, old):
    if old == 0:
        return 0.0
    return 100.0 * (new - old) / old


def build_record(mod, args, meta, provenance, provenance_note, scratch, compiler,
                 clif, bins, tree, quiet, pre_output, session_start, session_end,
                 py_times, py_rss, hf_times, hf_rss, hf_json, hf_commands,
                 hf_outer_timeout, tool_lines, source_hashes):
    lines = []
    add = lines.append

    add("# Hyperfart dir_walk wall and peak RSS pilot")
    add("")
    add("Status: pilot record for the extended `dir_walk` protocol. It adds no timing")
    add("threshold, no CI timing assertion, and no runner replacement; `current/`,")
    add("`tiers/`, policies, baselines, and the hyperfart and Fungal repositories are")
    add("unchanged.")
    add("")
    add("## Provenance and conditions")
    add("")
    add(f"- base commit: `{args.base_commit}` on branch `{args.branch}`")
    add(f"- host: `{meta['host']}`, kernel `{meta['kernel']}`, cpu `{meta['cpu']}`, "
        f"cores {meta['cores']}, distro `{meta['distro']}`")
    add(f"- python `{meta['python']}`, gcc `{meta['gcc']}`, rustc `{meta['rustc']}`, "
        f"cc `{meta['cc']}`")
    add(f"- tools: " + "; ".join(f"`{line}`" for line in tool_lines))
    add(f"- hyperfart: path `{provenance['path']}`, version `{provenance['version']}`, "
        f"size {provenance['size']} B, sha256 `{provenance['sha256']}`")
    if provenance_note:
        add(f"- hyperfart provenance check: {provenance_note}")
    add(f"- seed: `{mod.display(args.seed_path)}` ({args.seed_size} bytes, "
        f"sha256 `{args.seed_sha}`)")
    add(f"- dir_walk Talma source: `{mod.display(bins['src_talma'])}`, sha256 "
        f"`{source_hashes['talma']}`; C source sha256 `{source_hashes['c']}`; "
        f"Rust source sha256 `{source_hashes['rust']}`")
    add(f"- emitted dir_walk CLIF: {clif.stat().st_size} bytes, sha256 "
        f"`{sha256_file(clif)}`")
    add(f"- files {mod.NFILES}, N={mod.N}, warm-up {mod.WARMUP}, expected output "
        f"`{mod.EXPECTED_OUTPUT}`")
    add(f"- caps: `RLIMIT_AS={mod.RUN_CAP}` bytes and `RLIMIT_CPU={mod.TIME_CAP}` s per run; "
        f"compile cap `RLIMIT_AS={mod.COMPILE_CAP}` bytes and `{mod.TIME_CAP}` s wall")
    add(f"- peer flags: `gcc -O0`, `gcc -O2`, `rustc -O`; Talma compiled by the "
        f"seed-built compiler with `-I {mod.display(ROOT / 'stdlib' / 'lib')}`")
    add(f"- quiet check: {quiet}")
    add(f"- pre-timing output equality: `talma`, `c0`, `c2`, `rust` raw stdout is "
        f"byte-equal with `cmp` exit 0 and equals `{pre_output!r}`; checked before timing")
    add(f"- fixed measurement order: for each impl in "
        f"`talma, c0, c2, rust, noop`: Python `measure_times` then "
        f"{RSS_SAMPLES} Python `peak_rss_kib` samples then one hyperfart invocation")
    add(f"- session window (UTC): `{session_start}` to `{session_end}`")
    add(f"- scratch root: `{scratch}` (removed on exit)")
    add("")
    add("## Exact commands and JSON fields")
    add("")
    add("Python instrument (existing `current/test/dir_walk_extended.py` functions,")
    add("reused unchanged by module import):")
    add("")
    add("- `measure_times(cmd)`: one warm-up then N=21 timed runs; each run is")
    add("  `run_capped(cmd, cap=32000000000, timeout=60)` with `time.perf_counter`")
    add("  around a blocking `Popen.wait` and a one-shot 60 s `SIGALRM` watchdog.")
    add(f"- `peak_rss_kib(cmd)`: M={RSS_SAMPLES} `os.fork`/`os.wait4` runs per impl "
        "(including `noop`) with `RLIMIT_AS=32000000000`, `RLIMIT_CPU=60`, each "
        "reporting `ru_maxrss` in KiB; the record reports min/median/max and the "
        "`max - min` spread.")
    add("- measured command for `talma`, `c0`, `c2`, `rust`: `<scratch>/dir_walk_* "
        "<scratch>/tree_16384`; for `noop`: `<scratch>/noop`.")
    add("")
    add("Hyperfart instrument (one invocation per impl):")
    add("")
    add("```text")
    add(f"{provenance['path']} -N -w 1 -r 21 --style none "
        "--metrics time_wall_clock,memory_peak_resident "
        "--export-json=<json> '<command>'")
    add("```")
    add("")
    add(f"- outer wall timeout on each hyperfart invocation: {hf_outer_timeout} s "
        f"(`(WARMUP + N) * TIME_CAP + TIME_CAP`), because hyperfart has no per-run "
        "wall timeout or RLIMIT; the workload caps are applied by `prlimit`.")
    add(f"- `prlimit` path: `{shutil.which('prlimit')}`; workload command form: "
        "`prlimit --as=32000000000 --cpu=60 -- <bin> <tree>` (`noop` omits "
        "`<tree>` so the same command shape as the Python floor is used); "
        "`prlimit` sets both soft and hard `RLIMIT_AS`/`RLIMIT_CPU` then execs the "
        "workload, so the timed process is the workload and the extra `prlimit` exec "
        "appears in the floor.")
    add("- JSON export paths (per impl, under the removed scratch root):")
    for impl in IMPLS:
        add(f"  - `{impl}`: `{hf_json[impl]}`")
    add("- JSON fields read: `schema_version` (2); "
        "`results[0].measurements[*].time_wall_clock.value` (seconds, unit "
        "`second`); `results[0].measurements[*].memory_peak_resident.value` "
        "(bytes, unit `byte`); `results[0].measurements[*].exit_code` (required 0). "
        "The optional Linux hardware counters present in the JSON are not read, "
        "used, or claimed.")
    add("")
    add("Preparation uses the unchanged `prepare` from `current/test/dir_walk_extended.py`: "
        "assemble the seed with `assembler/target/release/talma_assembler`, link the "
        "compiler with `cc`, compile `benchmarks/workloads/dir_walk/dir_walk.talma` "
        "with the seed-built compiler and `-I stdlib/lib`, assemble/link it, build "
        "`gcc -O0`, `gcc -O2`, and `rustc -O` peers, and generate the 16384-file tree "
        "once outside timing.")
    add("")
    add("Actual workload commands for this session:")
    add("")
    add("```text")
    for impl in IMPLS:
        if impl == "noop":
            py_cmd = str(bins["noop"])
        else:
            py_cmd = f"{bins[impl]} {tree}"
        add(f"python {impl}: {py_cmd}")
        add(f"hyperfart {impl}: {hf_commands[impl]}")
    add("```")
    add("")
    add("## Python instrument results")
    add("")
    add("| impl | min (s) | median (s) | max (s) | variance (s^2) | "
        "peak RSS min (KiB) | median (KiB) | max (KiB) | RSS spread (B) |")
    add("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for impl in ("talma", "c0", "c2", "rust"):
        r = py_times[impl]
        m = py_rss[impl]
        add(f"| {impl} | {r['min']:.6f} | {r['median']:.6f} | {r['max']:.6f} | "
            f"{r['variance']:.3e} | {m['min']:.0f} | {m['median']:.0f} | "
            f"{m['max']:.0f} | {m['spread'] * 1024.0:.0f} |")
    add("")
    add(f"Empty-process floor (`noop`, one C process under the same Python path, "
        f"M={RSS_SAMPLES} RSS samples):")
    add("")
    add("| impl | min (s) | median (s) | max (s) | variance (s^2) | "
        "peak RSS min (KiB) | median (KiB) | max (KiB) | RSS spread (B) |")
    add("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    r = py_times["noop"]
    m = py_rss["noop"]
    add(f"| noop | {r['min']:.6f} | {r['median']:.6f} | {r['max']:.6f} | "
        f"{r['variance']:.3e} | {m['min']:.0f} | {m['median']:.0f} | "
        f"{m['max']:.0f} | {m['spread'] * 1024.0:.0f} |")
    add("")
    add(py_ratio_text(mod, py_times))
    add("")
    add("## Hyperfart instrument results")
    add("")
    add("| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS min (B) | "
        "median (B) | max (B) | RSS spread (B) | median (KiB) |")
    add("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for impl in ("talma", "c0", "c2", "rust"):
        r = hf_times[impl]
        m = hf_rss[impl]
        add(f"| {impl} | {r['min']:.6f} | {r['median']:.6f} | {r['max']:.6f} | "
            f"{r['variance']:.3e} | {m['min']:.0f} | {m['median']:.0f} | "
            f"{m['max']:.0f} | {m['spread']:.0f} | {m['median'] / 1024:.1f} |")
    add("")
    add("Empty-process floor (`noop`, through `prlimit --as=32000000000 --cpu=60 -- "
        "<noop>`):")
    add("")
    add("| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS min (B) | "
        "median (B) | max (B) | RSS spread (B) | median (KiB) |")
    add("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    r = hf_times["noop"]
    m = hf_rss["noop"]
    add(f"| noop | {r['min']:.6f} | {r['median']:.6f} | {r['max']:.6f} | "
        f"{r['variance']:.3e} | {m['min']:.0f} | {m['median']:.0f} | "
        f"{m['max']:.0f} | {m['spread']:.0f} | {m['median'] / 1024:.1f} |")
    add("")
    add(hf_ratio_text(mod, hf_times))
    add("")
    add("## Difference table (hyperfart vs Python)")
    add("")
    add("| impl | wall median Python (s) | wall median hyperfart (s) | "
        "delta median (s) | delta median (%) | delta min (s) | delta min (%) | "
        "RSS Python median (KiB) | RSS hyperfart median (B) | delta median RSS (B) | "
        "delta median RSS (%) |")
    add("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for impl in IMPLS:
        p = py_times[impl]
        h = hf_times[impl]
        py_rss_b = float(py_rss[impl]["median"]) * 1024.0
        hf_rss_b = hf_rss[impl]["median"]
        add(f"| {impl} | {p['median']:.6f} | {h['median']:.6f} | "
            f"{h['median'] - p['median']:+.6f} | "
            f"{pct_diff(h['median'], p['median']):+.2f}% | "
            f"{h['min'] - p['min']:+.6f} | {pct_diff(h['min'], p['min']):+.2f}% | "
            f"{py_rss[impl]['median']:.0f} | {hf_rss_b:.0f} | "
            f"{hf_rss_b - py_rss_b:+.0f} | "
            f"{pct_diff(hf_rss_b, py_rss_b):+.2f}% |")
    add("")
    add(f"The Python instrument reports peak RSS in KiB from M={RSS_SAMPLES} "
        "`os.fork`/`os.wait4` samples per impl (median shown in the difference "
        "table; min/median/max and spread shown above); the hyperfart instrument "
        "reports peak RSS in bytes per recorded run from `wait4` (min/median/max "
        f"and spread across N={mod.N} shown above).")
    add("")
    add("## Empty-process floor and separation")
    add("")
    add(f"- Python floor: min {py_times['noop']['min']:.6f} s, median "
        f"{py_times['noop']['median']:.6f} s, max {py_times['noop']['max']:.6f} s, "
        f"variance {py_times['noop']['variance']:.3e} s^2; floor peak RSS median "
        f"{py_rss['noop']['median']:.0f} KiB (min {py_rss['noop']['min']:.0f} KiB, "
        f"max {py_rss['noop']['max']:.0f} KiB, spread "
        f"{py_rss['noop']['spread'] * 1024.0:.0f} B).")
    add(f"- Hyperfart floor: min {hf_times['noop']['min']:.6f} s, median "
        f"{hf_times['noop']['median']:.6f} s, max {hf_times['noop']['max']:.6f} s, "
        f"variance {hf_times['noop']['variance']:.3e} s^2; floor peak RSS median "
        f"{hf_rss['noop']['median']:.0f} B ({hf_rss['noop']['median'] / 1024:.1f} KiB, "
        f"min {hf_rss['noop']['min']:.0f} B, max {hf_rss['noop']['max']:.0f} B, "
        f"spread {hf_rss['noop']['spread']:.0f} B).")
    add("- Floor separation (Talma median divided by floor):")
    add(f"  - Python: median separation "
        f"{py_times['talma']['median'] / py_times['noop']['median']:.2f}x, "
        f"min separation "
        f"{py_times['talma']['median'] / py_times['noop']['min']:.2f}x.")
    add(f"  - Hyperfart: median separation "
        f"{hf_times['talma']['median'] / hf_times['noop']['median']:.2f}x, "
        f"min separation "
        f"{hf_times['talma']['median'] / hf_times['noop']['min']:.2f}x.")
    add("")
    add("## Overhead explanation")
    add("")
    add("Hyperfart brackets `posix_spawnp` and `wait4` plus its own small work and")
    add("reports peak RSS in bytes per run from `wait4`. The Python timed path brackets")
    add("`run_capped` with `time.perf_counter`; Python's timed path includes its")
    add("cap/watchdog setup, and its peak RSS is measured in a separate series of")
    add(f"M={RSS_SAMPLES} `os.fork`/`os.wait4` passes in KiB. Hyperfart's timed "
        "path includes the extra")
    add("`prlimit` exec that applies the same `RLIMIT_AS` and `RLIMIT_CPU` caps (and")
    add("hyperfart itself has no per-run wall timeout or RLIMIT; the pilot wrapper puts")
    add("an outer wall timeout around the whole invocation). The noop floor through")
    add("each path makes the difference visible:")
    add("")
    add(f"- wall median delta at the floor (hyperfart minus Python): "
        f"{hf_times['noop']['median'] - py_times['noop']['median']:+.6f} s "
        f"({pct_diff(hf_times['noop']['median'], py_times['noop']['median']):+.2f}%).")
    add(f"- peak RSS median delta at the floor (hyperfart minus Python): "
        f"{hf_rss['noop']['median'] - float(py_rss['noop']['median']) * 1024.0:+.0f} B "
        f"({pct_diff(hf_rss['noop']['median'], float(py_rss['noop']['median']) * 1024.0):+.2f}%); "
        f"Python floor RSS spread {py_rss['noop']['spread'] * 1024.0:.0f} B, "
        f"hyperfart floor RSS spread {hf_rss['noop']['spread']:.0f} B.")
    add(f"- workload wall median deltas range from "
        f"{min(hf_times[i]['median'] - py_times[i]['median'] for i in ('talma', 'c0', 'c2', 'rust')):+.6f} s to "
        f"{max(hf_times[i]['median'] - py_times[i]['median'] for i in ('talma', 'c0', 'c2', 'rust')):+.6f} s.")
    add(f"- workload peak RSS median deltas range from "
        f"{min(hf_rss[i]['median'] - float(py_rss[i]['median']) * 1024.0 for i in ('talma', 'c0', 'c2', 'rust')):+.0f} B to "
        f"{max(hf_rss[i]['median'] - float(py_rss[i]['median']) * 1024.0 for i in ('talma', 'c0', 'c2', 'rust')):+.0f} B.")
    add("")
    add("The peak-RSS median difference is read against the noop floor delta and")
    add("the measured Python and hyperfart RSS spreads above; the Linux")
    add("inherited-parent RSS floor contributes to both paths because the child")
    add("inherits the parent's resident pages until `exec` replaces the address")
    add("space, and the Python and hyperfart parent resident sets differ. Wall-time")
    add("differences are read against the observed spread and the noop floor above;")
    add("no value is tuned or used as a threshold.")
    add("")
    add("## Instrument limits")
    add("")
    add("- Linux inherited-parent RSS floor: pages inherited from the parent at spawn")
    add("  count toward the child's `ru_maxrss` until `exec` replaces the address")
    add("  space, so small commands (and the floor) report a parent-dominated peak.")
    add(f"- RSS sampling: the Python path calls `peak_rss_kib` M={RSS_SAMPLES} times")
    add("  per impl in separate `os.fork`/`os.wait4` passes in KiB, so its spread is")
    add("  measured; hyperfart reports bytes per recorded run from `wait4`")
    add("  (`ru_maxrss` of its child, not a separate descendant peak).")
    add("- No per-run wall timeout in hyperfart: `prlimit` applies `RLIMIT_AS` and")
    add("  `RLIMIT_CPU` and execs the workload, but hyperfart has no per-run wall")
    add("  timeout; only the pilot wrapper's outer wall timeout covers the whole")
    add("  hyperfart invocation.")
    add("- Counters unused: the hyperfart JSON may contain optional Linux hardware")
    add("  counters; this pilot reads only wall time and peak RSS and makes no counter")
    add("  claim.")
    add("- Timing includes process start and `prlimit` exec and cannot separate")
    add("  phases or user from system time; `dir_walk` is filesystem and page-cache")
    add("  sensitive and the 16384-file tree is prepared once outside timing.")
    add("- Single-host, single-session measurement; no timing value is a pass/fail")
    add("  rule and no CI job gains a timing assertion.")
    add("")
    add("## Verdict and follow-up")
    add("")
    verdict = build_verdict(mod, py_times, py_rss, hf_times, hf_rss)
    add(verdict)
    add("")
    add("A later tier that switched the runner to hyperfart would need to change the")
    add("runner's timing/RSS code in `current/test/dir_walk_extended.py`, the")
    add("`dir_walk_extended.py` token expectations in")
    add("`current/test/workload_benchmark_policy.py` and")
    add("`current/test/milestone_policy.py`, the token/hash pins in")
    add("`current/check-step.sh`, and add a tier record. None of those changes is made")
    add("in this pilot; no existing recorded baseline or policy token is altered.")
    add("")
    return "\n".join(lines)


def ratio_summary(times):
    t = times["talma"]["median"]
    c0 = times["c0"]["median"]
    c2 = times["c2"]["median"]
    rs = times["rust"]["median"]
    return t, c0, c2, rs


def py_ratio_text(mod, times):
    t, c0, c2, rs = ratio_summary(times)
    floor = times["noop"]
    return (f"Ratios (medians): T/C-O0 {t / c0:.2f}x, T/C-O2 {t / c2:.2f}x, "
            f"T/Rust {t / rs:.2f}x. Floor separation: Talma median divided by "
            f"Python floor median is {t / floor['median']:.2f}x and divided by "
            f"Python floor min is {t / floor['min']:.2f}x.")


def hf_ratio_text(mod, times):
    t, c0, c2, rs = ratio_summary(times)
    floor = times["noop"]
    return (f"Ratios (medians): T/C-O0 {t / c0:.2f}x, T/C-O2 {t / c2:.2f}x, "
            f"T/Rust {t / rs:.2f}x. Floor separation: Talma median divided by "
            f"hyperfart floor median is {t / floor['median']:.2f}x and divided by "
            f"hyperfart floor min is {t / floor['min']:.2f}x.")


def build_verdict(mod, py_times, py_rss, hf_times, hf_rss):
    impls = ("talma", "c0", "c2", "rust")
    # Observed wall spread: the largest max-minus-min range across the N runs of
    # the four workloads on either instrument. Observed RSS spread: the larger of
    # the largest Python per-instance RSS range (M samples) and the largest
    # hyperfart per-run RSS range (N runs), both across the four workloads.
    floor_wall_delta = hf_times["noop"]["median"] - py_times["noop"]["median"]
    adjusted_wall = {
        i: (hf_times[i]["median"] - py_times[i]["median"]) - floor_wall_delta
        for i in impls
    }
    max_wall_delta = max(abs(value) for value in adjusted_wall.values())
    wall_ranges = []
    for i in impls:
        wall_ranges.append(("Python", i, py_times[i]))
        wall_ranges.append(("hyperfart", i, hf_times[i]))
    wall_range_inst, wall_range_impl, wall_range = max(
        wall_ranges, key=lambda item: item[2]["max"] - item[2]["min"])
    max_py_spread = max(py_times[i]["max"] - py_times[i]["min"] for i in impls)
    max_hf_spread = max(hf_times[i]["max"] - hf_times[i]["min"] for i in impls)
    max_spread = max(max_py_spread, max_hf_spread)
    wall_unexplained = max_wall_delta > max_spread

    floor_rss_delta = (
        hf_rss["noop"]["median"] - float(py_rss["noop"]["median"]) * 1024.0)
    adjusted_rss = {
        i: (hf_rss[i]["median"] - float(py_rss[i]["median"]) * 1024.0)
           - floor_rss_delta
        for i in impls
    }
    max_rss_delta = max(abs(value) for value in adjusted_rss.values())
    max_py_rss_spread = max(py_rss[i]["spread"] * 1024.0 for i in impls)
    max_hf_rss_spread = max(hf_rss[i]["spread"] for i in impls)
    max_rss_spread = max(max_py_rss_spread, max_hf_rss_spread)
    rss_unexplained = max_rss_delta > max_rss_spread

    rss_readings = ", ".join(
        f"{i} {adjusted_rss[i]:+.0f} B" for i in impls)
    spread_definition = (
        f"Observed wall spread is the largest max-minus-min range across the "
        f"N={mod.N} workload runs on either instrument ({max_spread:.6f} s); "
        f"the largest single-instrument wall range is {wall_range_inst} "
        f"{wall_range_impl} (min {wall_range['min']:.6f} s, median "
        f"{wall_range['median']:.6f} s, max {wall_range['max']:.6f} s). "
        f"Observed RSS spread is the larger of the largest Python per-instance "
        f"RSS max-minus-min range across the four workloads (M={RSS_SAMPLES} "
        f"samples per impl, {max_py_rss_spread:.0f} B) and the largest hyperfart "
        f"per-run RSS max-minus-min range across the four workloads "
        f"(N={mod.N} runs per impl, {max_hf_rss_spread:.0f} B): "
        f"{max_rss_spread:.0f} B")
    if wall_unexplained or rss_unexplained:
        failures = []
        if wall_unexplained:
            failures.append(
                f"largest floor-adjusted wall median difference "
                f"({max_wall_delta:.6f} s) exceeds the observed wall spread "
                f"({max_spread:.6f} s)")
        if rss_unexplained:
            failures.append(
                f"largest floor-adjusted median peak-RSS difference "
                f"({max_rss_delta:.0f} B) exceeds the observed RSS spread "
                f"({max_rss_spread:.0f} B)")
        return (
            "Verdict: the timing/RSS comparison does not support replacing the "
            "Python loop in a later tier without further investigation: "
            + "; and ".join(failures) + ". "
            + spread_definition + ". "
            f"The noop floor median deltas are {floor_wall_delta:+.6f} s wall "
            f"and {floor_rss_delta:+.0f} B peak RSS; floor-adjusted workload "
            f"median peak-RSS deltas are {rss_readings}. A difference beyond the "
            "floor and spread is a stop condition. Falsifier for this refusal: "
            "a repeat measurement where the floor-adjusted wall median "
            "difference and floor-adjusted median peak-RSS difference are within "
            "their observed spreads, with unchanged ordering and output equality "
            "and equivalent caps/timeout. Follow-up changes are listed below.")
    return (
        "Verdict: the timing/RSS comparison supports replacing the Python loop "
        "for this runner in a later tier, subject to carrying the `prlimit` "
        "caps, the outer wall timeout, and the inherited-parent RSS floor caveat "
        "into that tier's record. The pre-timing output equality held and the "
        "measurement order is fixed. "
        + spread_definition + ". "
        f"The largest floor-adjusted wall median difference is "
        f"{max_wall_delta:.6f} s, within the observed wall spread "
        f"({max_spread:.6f} s). The noop floor median peak-RSS delta is "
        f"{floor_rss_delta:+.0f} B; the largest floor-adjusted workload median "
        f"peak-RSS difference is {max_rss_delta:.0f} B ({rss_readings}), within "
        f"the observed RSS spread ({max_rss_spread:.0f} B), consistent with the "
        "measured inherited-parent floor reading. Falsifier: a repeat "
        "measurement with a floor-adjusted wall median difference or "
        "floor-adjusted median peak-RSS difference beyond its observed spread, "
        "changed ordering or output equality, or inability to preserve "
        "caps/timeout equivalence. Follow-up changes are listed below.")


def parse_args(argv):
    ap = argparse.ArgumentParser(
        prog="benchmarks/hyperfart/dir_walk_pilot.py",
        description="Hyperfart wall/RSS pilot for the extended dir_walk protocol",
    )
    ap.add_argument("--seed", default=str(DEFAULT_SEED))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--check", action="store_true")
    return ap.parse_args(argv)


def main():
    args = parse_args(sys.argv[1:])
    args.seed_path = pathlib.Path(args.seed).resolve()
    if not args.seed_path.is_file():
        fail(f"missing seed: {args.seed_path}")
    try:
        mod = load_runner()
        args.seed_path = pathlib.Path(args.seed).resolve()
        if not args.seed_path.is_file():
            raise PilotError(f"missing seed: {args.seed_path}")
        seed_bytes = args.seed_path.read_bytes()
        args.seed_size = len(seed_bytes)
        args.seed_sha = mod.sha256_bytes(seed_bytes)
        hyperfart_path = pathlib.Path(
            os.environ.get("HYPERFART_BIN", DEFAULT_HYPERFART)).resolve()

        scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-dirwalk-hf-pilot-"))
        try:
            if args.check:
                require_tool("gcc")
                require_tool("rustc")
                require_tool("cmp")
                if not mod.ASM.is_file():
                    raise PilotError(f"missing assembler: {mod.display(mod.ASM)}")
                compiler, clif, bins, tree = mod.prepare(
                    args.seed_path, scratch, mod.NFILES)
                got = check_outputs(mod, bins, tree, scratch)
                print(f"HYPERFART DIR_WALK PILOT CHECK OK: {mod.NFILES} files output "
                      f"{got!r} talma/c0/c2/rust byte-equal with cmp exit 0; "
                      "no timing performed no record written")
                return

            require_tool("gcc")
            require_tool("rustc")
            require_tool("cmp")
            require_tool("prlimit")
            if not mod.ASM.is_file():
                raise PilotError(f"missing assembler: {mod.display(mod.ASM)}")
            provenance = hyperfart_provenance(hyperfart_path)
            prlimit = str(pathlib.Path(shutil.which("prlimit")).resolve())
            prlimit_line = first_line([prlimit, "--version"]) or "prlimit (version unavailable)"
            tool_lines = [prlimit_line]

            quiet = mod.quiet_check()
            meta = mod.host_metadata()
            hf_outer_timeout = (mod.WARMUP + mod.N) * mod.TIME_CAP + mod.TIME_CAP

            compiler, clif, bins, tree = mod.prepare(
                args.seed_path, scratch, mod.NFILES)
            got = check_outputs(mod, bins, tree, scratch)
            bins["noop"] = build_noop(mod, scratch)
            source_hashes = {
                "talma": sha256_file(bins["src_talma"]),
                "c": sha256_file(bins["src_c"]),
                "rust": sha256_file(bins["src_rs"]),
            }

            py_times = {}
            py_rss = {}
            hf_times = {}
            hf_rss = {}
            hf_json = {}
            hf_commands = {}
            session_start = utc_now()
            for impl in IMPLS:
                cmd = [bins[impl]] if impl == "noop" else [bins[impl], str(tree)]
                py_times[impl] = mod.measure_times(cmd)
                py_rss[impl] = summarize(
                    [mod.peak_rss_kib(cmd) for _ in range(RSS_SAMPLES)])
                command = hyperfart_workload_command(
                    prlimit, mod, impl, bins[impl], tree)
                hf_commands[impl] = command
                json_path = scratch / f"hyperfart_{impl}.json"
                hf_json[impl] = json_path
                run_hyperfart(hyperfart_path, mod, json_path, command,
                              hf_outer_timeout)
                wall, mem = parse_hyperfart_json(json_path, mod, mod.N)
                hf_times[impl] = summarize(wall)
                hf_rss[impl] = summarize(mem)
            session_end = utc_now()
            args.base_commit = (
                first_line(["git", "-C", str(ROOT), "merge-base", "HEAD", "main"])
                or first_line(["git", "-C", str(ROOT), "rev-parse", "HEAD"]))
            args.branch = first_line(["git", "-C", str(ROOT), "branch",
                                      "--show-current"])
            provenance_note = (
                "path, version, size, and sha256 recorded from the binary used")
            text = build_record(
                mod, args, meta, provenance, provenance_note, scratch, compiler,
                clif, bins, tree, quiet, got, session_start, session_end,
                py_times, py_rss, hf_times, hf_rss, hf_json, hf_commands,
                hf_outer_timeout, tool_lines, source_hashes)
            out_path = pathlib.Path(args.out).resolve()
            out_path.write_text(text, encoding="utf-8")
            print(f"wrote {out_path}")
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
    except PilotError as exc:
        fail(str(exc))
    except mod.BenchError as exc:
        fail(str(exc))


if __name__ == "__main__":
    main()
