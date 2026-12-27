#!/usr/bin/env python3
"""Multi-compile in-process steady-state measurement driver for talma_k22.

Builds the seed compiler, the in-process multi-compile driver, its C cycle
marker helper, and an LD_PRELOAD libc malloc/free interposer in scratch. Runs
one warm-up plus six measured in-process compilations of the fixed input
current/test/k14_select_probe.talma twice, compares every cycle's emitted CLIF
byte-for-byte with the production compiler's output and with cycle 1, records
per-cycle live blocks and live requested bytes, peaks, validity fields, series
spread, rerun determinism, and a bounded two-cycle Valgrind --leak-check=no
invalid-access run when Valgrind is available, and prints a stable report.
Supports --validate-report to validate a rendered report without measuring.
"""

import argparse
import hashlib
import os
import pathlib
import platform
import re
import resource
import secrets
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile

_root_parents = pathlib.Path(__file__).resolve().parents
ROOT = _root_parents[2] if len(_root_parents) > 2 else pathlib.Path.cwd()
ASM_REL = "assembler/target/release/talma_assembler"
CAP_COMPILE_AS = 4_000_000_000
CAP_RUN_AS = 32_000_000_000
TIME_CAP = 60
FIXED_ROOT_LEN = 33
WARMUP_CYCLES = 1
MEASURED_CYCLES = 6
MAX_CYCLE = WARMUP_CYCLES + MEASURED_CYCLES - 1
INPUT_REL = "current/test/k14_select_probe.talma"
DRIVER_REL = "current/test/multi_compile_driver.talma"
MARK_REL = "current/test/multi_compile_mark.c"
CYCLE_FIELDS = (
    "malloc", "free", "live", "live_delta", "malloc_delta",
    "requested_bytes", "requested_delta", "freed_requested_bytes",
    "live_requested_bytes", "live_bytes_delta", "peak_requested_bytes",
    "peak_rss_kib", "invalid_free", "double_free", "out_sha256",
    "out_bytes", "live_ok", "free_ok", "requested_ok", "allocated_ok",
    "out_eq_prod", "out_eq_cycle1",
)
REQUIRED_LINES = (
    "CONDITIONS", "INPUT", "PERSISTENT_STATE", "CYCLE 0", "CYCLE 1",
    "CYCLE 2", "CYCLE 3", "CYCLE 4", "CYCLE 5", "CYCLE 6",
    "OUTPUT_EQUALITY", "VALIDITY", "SPREAD", "RERUN", "VALGRIND",
    "OUTCOME", "INSTRUMENT_LIMITS",
)
MET_CLAIM_PATTERN = re.compile(
    r"(?i)\bT-C3\b[^\n]{0,80}\b(?:is|are|was|were)\s+(?:now\s+)?met\b"
    r"|\bOUTCOME\s+T-C3\s*=\s*met\b"
    r"|\bT-C3\s+met\b"
)

INTERPOSER_SOURCE = r'''
#define _GNU_SOURCE
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <dlfcn.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <unistd.h>

#define CAP (1u << 21)
#define FCAP (1u << 20)
#define TOMB ((uintptr_t)1)

typedef struct { uintptr_t key; uint64_t size; } slot_t;
static slot_t *tab;
static size_t cap = CAP;
static uintptr_t *ftab;
static size_t fcap = FCAP;
static long nmalloc = 0, nfree = 0, ninvalid = 0, ndouble = 0;
static unsigned long long total_bytes = 0, freed_bytes = 0, live_bytes_max = 0;
static long snap[10];
static void *(*rm)(size_t);
static void (*rf)(void *);
static int reporting = 0;

static void init_tab(void) {
  if (tab) return;
  tab = mmap(NULL, cap * sizeof(slot_t), PROT_READ | PROT_WRITE,
             MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
  if (tab == MAP_FAILED) tab = NULL;
  ftab = mmap(NULL, fcap * sizeof(uintptr_t), PROT_READ | PROT_WRITE,
              MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
  if (ftab == MAP_FAILED) ftab = NULL;
}
static inline uintptr_t hashp(uintptr_t p) {
  p ^= p >> 33; p *= 0xff51afd7ed558ccdULL;
  p ^= p >> 33; p *= 0xc4ceb9fe1a85ec53ULL;
  p ^= p >> 33;
  return p;
}
static void put(uintptr_t key, uint64_t size) {
  init_tab();
  if (!tab) return;
  uintptr_t i = hashp(key) & (cap - 1);
  for (;;) {
    if (tab[i].key == 0 || tab[i].key == TOMB) {
      tab[i].key = key; tab[i].size = size; return;
    }
    if (tab[i].key == key) { tab[i].size = size; return; }
    i = (i + 1) & (cap - 1);
  }
}
static int take(uintptr_t key, uint64_t *size) {
  if (!tab) return 0;
  uintptr_t i = hashp(key) & (cap - 1);
  for (;;) {
    if (tab[i].key == 0) return 0;
    if (tab[i].key == key) {
      *size = tab[i].size; tab[i].key = TOMB; return 1;
    }
    i = (i + 1) & (cap - 1);
  }
}
static int freed_contains(uintptr_t key) {
  if (!ftab) return 0;
  uintptr_t i = hashp(key) & (fcap - 1);
  for (;;) {
    if (ftab[i] == 0) return 0;
    if (ftab[i] == key) return 1;
    i = (i + 1) & (fcap - 1);
  }
}
static void freed_insert(uintptr_t key) {
  if (!ftab) return;
  uintptr_t i = hashp(key) & (fcap - 1);
  for (;;) {
    if (ftab[i] == 0) { ftab[i] = key; return; }
    if (ftab[i] == key) return;
    i = (i + 1) & (fcap - 1);
  }
}
void *malloc(size_t s) {
  if (!rm) rm = dlsym(RTLD_NEXT, "malloc");
  void *p = rm(s);
  if (!reporting) {
    nmalloc++; total_bytes += (unsigned long long)s;
    if (p) put((uintptr_t)p, (uint64_t)s);
    unsigned long long lb = total_bytes - freed_bytes;
    if (lb > live_bytes_max) live_bytes_max = lb;
  }
  return p;
}
void free(void *p) {
  if (!rf) rf = dlsym(RTLD_NEXT, "free");
  if (!reporting && p) {
    uint64_t sz = 0;
    if (take((uintptr_t)p, &sz)) {
      nfree++; freed_bytes += sz;
      freed_insert((uintptr_t)p);
      rf(p);
      return;
    }
    if (freed_contains((uintptr_t)p)) ndouble++;
    else { ninvalid++; freed_insert((uintptr_t)p); }
    return;
  }
  rf(p);
}
const long *talma_mc_snapshot(long cycle) {
  (void)cycle;
  struct rusage ru;
  getrusage(RUSAGE_SELF, &ru);
  snap[0] = nmalloc;
  snap[1] = nfree;
  snap[2] = nmalloc - nfree;
  snap[3] = (long)total_bytes;
  snap[4] = (long)freed_bytes;
  snap[5] = (long)(total_bytes - freed_bytes);
  if ((unsigned long long)snap[5] > live_bytes_max)
    live_bytes_max = (unsigned long long)snap[5];
  snap[6] = (long)live_bytes_max;
  snap[7] = (long)ru.ru_maxrss;
  snap[8] = ninvalid;
  snap[9] = ndouble;
  return snap;
}
'''


class MCError(Exception):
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
        raise MCError(f"cannot run {cmd[0]}: {exc}") from exc
    _active_proc = proc
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        proc.wait()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        _active_proc = None
    if _timeout_hit:
        raise MCError(f"timeout after {timeout}s: {cmd[0]}")
    return proc.returncode


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def host_metadata():
    cpu = platform.processor() or "unknown"
    lscpu = shutil.which("lscpu")
    if lscpu:
        proc = subprocess.run([lscpu], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, check=False)
        for line in proc.stdout.splitlines():
            if line.startswith("Model name:"):
                cpu = line.split(":", 1)[1].strip()
                break
    kernel = platform.release()
    uname = shutil.which("uname")
    if uname:
        proc = subprocess.run(["uname", "-sr"], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, check=False)
        if proc.stdout.strip():
            kernel = proc.stdout.strip()
    host = platform.node()
    hostname = shutil.which("hostname")
    if hostname:
        proc = subprocess.run(["hostname"], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, check=False)
        if proc.stdout.strip():
            host = proc.stdout.strip()
    cc_version = "cc unavailable"
    if shutil.which("cc"):
        proc = subprocess.run(["cc", "--version"], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, check=False)
        cc_version = (proc.stdout.splitlines() or ["cc unavailable"])[0].strip()
    return {
        "host": host, "kernel": kernel, "cpu": cpu,
        "cores": str(os.cpu_count() or 0),
        "python": platform.python_version(), "cc": cc_version,
    }


def make_fixed_root_symlink(stage):
    base = pathlib.Path("/tmp")
    if not base.is_dir():
        raise MCError("/tmp is not a directory")
    filler_len = FIXED_ROOT_LEN - len("/tmp/")
    if filler_len < 8:
        raise MCError("cannot build fixed-length scratch root path")
    token = "m20" + secrets.token_hex(16) + str(os.getpid())
    name = token[:filler_len].ljust(filler_len, "x")
    link = pathlib.Path("/tmp/" + name)
    if len(str(link)) != FIXED_ROOT_LEN:
        raise MCError("fixed root path length mismatch")
    if link.exists() or link.is_symlink():
        raise MCError(f"scratch symlink already exists: {link}")
    os.symlink(str(stage), str(link))
    return link


def make_stage(scratch, root, seed, lib, source):
    stage = scratch / "stage"
    (stage / "current" / "src").mkdir(parents=True)
    os.symlink(str(root / "current" / "test"), str(stage / "current" / "test"))
    os.symlink(str(lib), str(stage / "current" / "lib"))
    os.symlink(str(source), str(stage / "current" / "src" / "compiler.talma"))
    os.symlink(str(seed), str(stage / "current" / "frozen.clif"))
    return stage


def parse_raw(path):
    rows = {}
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line.startswith("CYCLE "):
                continue
            parts = line.split()
            cycle = int(parts[1])
            fields = {}
            for item in parts[2:]:
                key, value = item.split("=", 1)
                fields[key] = int(value)
            rows[cycle] = fields
    if sorted(rows) != list(range(0, MAX_CYCLE + 1)):
        raise MCError(f"raw cycle rows are {sorted(rows)} expected 0..{MAX_CYCLE}")
    return rows


def collect_run(raw_path, run_dir, prod_bytes, prod_sha):
    raw = parse_raw(raw_path)
    out = []
    for cycle in range(0, MAX_CYCLE + 1):
        path = run_dir / f"cycle_{cycle}.clif"
        if not path.is_file():
            raise MCError(f"missing cycle output file: {path}")
        data = path.read_bytes()
        out.append({
            "cycle": cycle, "snap": raw[cycle], "data": data,
            "sha": sha256_bytes(data), "bytes": len(data),
            "eq_prod": data == prod_bytes,
            "eq_cycle1": data == (run_dir / "cycle_1.clif").read_bytes(),
        })
    return out


def cycle_series(rows):
    base = rows[0]["snap"]
    result = []
    for row in rows:
        s = row["snap"]
        cycle = row["cycle"]
        prev = rows[cycle - 1]["snap"] if cycle > 0 else None
        if prev is None:
            malloc_delta = s["malloc"]
            requested_delta = s["requested_bytes"]
        else:
            malloc_delta = s["malloc"] - prev["malloc"]
            requested_delta = s["requested_bytes"] - prev["requested_bytes"]
        live_delta = s["live"] - base["live"]
        live_bytes_delta = s["live_requested_bytes"] - base["live_requested_bytes"]
        live_ok = s["live"] == s["malloc"] - s["free"]
        free_ok = s["free"] <= s["malloc"]
        requested_ok = (
            s["requested_bytes"]
            == s["freed_requested_bytes"] + s["live_requested_bytes"]
        )
        allocated_ok = malloc_delta > 0 and requested_delta > 0
        result.append({
            "cycle": cycle,
            "malloc": s["malloc"], "free": s["free"], "live": s["live"],
            "live_delta": live_delta, "malloc_delta": malloc_delta,
            "requested_bytes": s["requested_bytes"],
            "requested_delta": requested_delta,
            "freed_requested_bytes": s["freed_requested_bytes"],
            "live_requested_bytes": s["live_requested_bytes"],
            "live_bytes_delta": live_bytes_delta,
            "peak_requested_bytes": s["peak_requested_bytes"],
            "peak_rss_kib": s["peak_rss_kib"],
            "invalid_free": s["invalid_free"],
            "double_free": s["double_free"],
            "out_sha256": row["sha"], "out_bytes": row["bytes"],
            "live_ok": "yes" if live_ok else "no",
            "free_ok": "yes" if free_ok else "no",
            "requested_ok": "yes" if requested_ok else "no",
            "allocated_ok": "yes" if allocated_ok else "no",
            "out_eq_prod": "yes" if row["eq_prod"] else "no",
            "out_eq_cycle1": "yes" if row["eq_cycle1"] else "no",
        })
    return result


def spread_stats(values):
    return {
        "min": min(values), "max": max(values),
        "pvariance": statistics.pvariance(values),
    }


def render_report(meta, root, prod_bytes, prod_sha, input_bytes,
                  run1_rows, run1_series, run2_rows, run2_series,
                  valgrind_info, seed_bytes, source_bytes,
                  seed_rel="current/frozen.clif",
                  lib_rel="current/lib",
                  source_rel="current/src/compiler.talma",
                  driver_rel=DRIVER_REL):
    lines = []
    add = lines.append
    add("talma_k22 multi-compile steady-state baseline report "
        "(driver in-process compile; LD_PRELOAD libc malloc/free interposer)")
    add(
        "CONDITIONS host={host} kernel={kernel} cpu={cpu} cores={cores} "
        "python={python} cc={cc} LC_ALL=C "
        "caps=compile-4GB-vmem-60s/run-32GB-vmem-60s "
        "cap_root_length={rootlen} warmup={warmup} measured_cycles={measured} "
        "runs=2 driver={driver} helper={mark} interposer=LD_PRELOAD "
        "seed={seed_rel}:{seedlen}:{seedsha} lib={lib_rel} "
        "source={source_rel}:{srclen}:{srcsha} "
        "quiet=single-host-single-session".format(
            rootlen=FIXED_ROOT_LEN, warmup=WARMUP_CYCLES,
            measured=MEASURED_CYCLES, driver=driver_rel, mark=MARK_REL,
            seedlen=len(seed_bytes), seedsha=sha256_bytes(seed_bytes),
            srclen=len(source_bytes), srcsha=sha256_bytes(source_bytes),
            seed_rel=seed_rel, lib_rel=lib_rel, source_rel=source_rel,
            **meta,
        )
    )
    add(
        "INPUT path={rel} sha256={sha} bytes={n} warmup_cycle=0 "
        "measured_cycles=1..6".format(
            rel=INPUT_REL, sha=sha256_bytes(input_bytes), n=len(input_bytes),
        )
    )
    add(
        "PERSISTENT_STATE mlDiagState=16:cleared-by-mlDiagClear-at-each-mlLoadProgram "
        "readonly_module_bytes=constant_per_process "
        "module_bytes_addrOf_targets=mlDiagState_only "
        "driver_scalars=cycleLoop-locals "
        "other_per_cycle_residual=growth_not_enumerated enumeration=closed"
    )
    for c in run1_series:
        add(
            "CYCLE {cycle} malloc={malloc} free={free} live={live} "
            "live_delta={live_delta} malloc_delta={malloc_delta} "
            "requested_bytes={requested_bytes} requested_delta={requested_delta} "
            "freed_requested_bytes={freed_requested_bytes} "
            "live_requested_bytes={live_requested_bytes} "
            "live_bytes_delta={live_bytes_delta} "
            "peak_requested_bytes={peak_requested_bytes} "
            "peak_rss_kib={peak_rss_kib} invalid_free={invalid_free} "
            "double_free={double_free} out_sha256={out_sha256} "
            "out_bytes={out_bytes} live_ok={live_ok} free_ok={free_ok} "
            "requested_ok={requested_ok} allocated_ok={allocated_ok} "
            "out_eq_prod={out_eq_prod} out_eq_cycle1={out_eq_cycle1}".format(**c)
        )
    all_prod = all(r["eq_prod"] for r in run1_rows)
    all_c1 = all(r["eq_cycle1"] for r in run1_rows)
    add(
        "OUTPUT_EQUALITY all_cycles_match_production={prod} "
        "all_cycles_match_cycle1={c1} production_sha256={psha} "
        "production_bytes={plen} cycle_count={n}".format(
            prod="yes" if all_prod else "no", c1="yes" if all_c1 else "no",
            psha=prod_sha, plen=len(prod_bytes), n=len(run1_rows),
        )
    )
    measured = run1_series[1:]
    pos_alloc = all(
        c["allocated_ok"] == "yes" and c["malloc_delta"] > 0
        and c["requested_delta"] > 0 for c in measured
    )
    free_le = all(c["free_ok"] == "yes" for c in run1_series)
    live_eq = all(c["live_ok"] == "yes" for c in run1_series)
    req_eq = all(c["requested_ok"] == "yes" for c in run1_series)
    zero_inv = all(c["invalid_free"] == 0 for c in run1_series)
    zero_dbl = all(c["double_free"] == 0 for c in run1_series)
    add(
        "VALIDITY per_cycle_positive_allocation={pa} free_le_malloc={fl} "
        "live_eq_malloc_minus_free={le} requested_eq_freed_plus_live={rq} "
        "zero_invalid_free={zi} zero_double_free={zd} cycles_checked={n}".format(
            pa="yes" if pos_alloc else "no", fl="yes" if free_le else "no",
            le="yes" if live_eq else "no", rq="yes" if req_eq else "no",
            zi="yes" if zero_inv else "no", zd="yes" if zero_dbl else "no",
            n=len(measured),
        )
    )
    live_deltas = [c["live_delta"] for c in measured]
    lb_deltas = [c["live_bytes_delta"] for c in measured]
    lives = [c["live"] for c in measured]
    lb_lives = [c["live_requested_bytes"] for c in measured]
    peaks = [c["peak_requested_bytes"] for c in measured]
    rss = [c["peak_rss_kib"] for c in measured]
    ld = spread_stats(live_deltas)
    lbd = spread_stats(lb_deltas)
    lv = spread_stats(lives)
    lbv = spread_stats(lb_lives)
    pk = spread_stats(peaks)
    rs = spread_stats(rss)
    add(
        "SPREAD live_delta_min={a} live_delta_max={b} live_delta_pvariance={c} "
        "live_bytes_delta_min={d} live_bytes_delta_max={e} "
        "live_bytes_delta_pvariance={f} live_min={g} live_max={h} "
        "live_pvariance={i} live_bytes_min={j} live_bytes_max={k} "
        "live_bytes_pvariance={l} peak_requested_min={m} "
        "peak_requested_max={n} peak_requested_pvariance={o} "
        "peak_rss_min={p} peak_rss_max={q} peak_rss_pvariance={r}".format(
            a=ld["min"], b=ld["max"], c=f"{ld['pvariance']:.6f}",
            d=lbd["min"], e=lbd["max"], f=f"{lbd['pvariance']:.6f}",
            g=lv["min"], h=lv["max"], i=f"{lv['pvariance']:.6f}",
            j=lbv["min"], k=lbv["max"], l=f"{lbv['pvariance']:.6f}",
            m=pk["min"], n=pk["max"], o=f"{pk['pvariance']:.6f}",
            p=rs["min"], q=rs["max"], r=f"{rs['pvariance']:.6f}",
        )
    )

    def stable_tuple(series):
        keys = (
            "malloc", "free", "live", "live_delta", "malloc_delta",
            "requested_bytes", "requested_delta", "live_requested_bytes",
            "live_bytes_delta", "peak_requested_bytes", "invalid_free",
            "double_free", "out_sha256", "out_bytes",
        )
        return [tuple(c[k] for k in keys) for c in series]

    series_identical = stable_tuple(run1_series) == stable_tuple(run2_series)
    rss_spread = max(
        abs(run1_series[i]["peak_rss_kib"] - run2_series[i]["peak_rss_kib"])
        for i in range(len(run1_series))
    )
    peak_req_spread = max(
        abs(run1_series[i]["peak_requested_bytes"]
            - run2_series[i]["peak_requested_bytes"])
        for i in range(len(run1_series))
    )
    r1_rss_max = max(c["peak_rss_kib"] for c in run1_series)
    r2_rss_max = max(c["peak_rss_kib"] for c in run2_series)
    r1_pk_max = max(c["peak_requested_bytes"] for c in run1_series)
    r2_pk_max = max(c["peak_requested_bytes"] for c in run2_series)
    add(
        "RERUN series_identical={si} run1_peak_rss_kib={r1} "
        "run2_peak_rss_kib={r2} run1_peak_requested_bytes={p1} "
        "run2_peak_requested_bytes={p2} "
        "control_peak_rss_spread_kib={rs} "
        "control_peak_requested_spread_bytes={ps}".format(
            si="yes" if series_identical else "no",
            r1=r1_rss_max, r2=r2_rss_max, p1=r1_pk_max, p2=r2_pk_max,
            rs=rss_spread, ps=peak_req_spread,
        )
    )
    add(valgrind_info)
    failures = []
    if any(c["live_delta"] != 0 for c in measured):
        failures.append("live_block_growth")
    if any(c["live_bytes_delta"] != 0 for c in measured):
        failures.append("live_requested_byte_growth")
    if not (all_prod and all_c1):
        failures.append("output_mismatch")
    if any(c["peak_requested_bytes"]
           > run1_series[0]["peak_requested_bytes"] + peak_req_spread
           for c in measured):
        failures.append("peak_requested_growth")
    if any(c["peak_rss_kib"] > run1_series[0]["peak_rss_kib"] + rss_spread
           for c in measured):
        failures.append("peak_rss_growth_above_control_spread")
    if not pos_alloc:
        failures.append("zero_allocation_cycle")
    if not free_le:
        failures.append("free_exceeds_malloc")
    if not (zero_inv and zero_dbl):
        failures.append("invalid_or_double_free")
    if not series_identical:
        failures.append("series_not_deterministic")
    if valgrind_info_has_invalid(valgrind_info):
        failures.append("valgrind_invalid_access_reported")
    if not valgrind_info_named(valgrind_info):
        failures.append("valgrind_result_not_named")
    outcome = "not met" if failures else "met"
    reason = ",".join(failures) if failures else "steady_state_invariant_holds"
    add(f"OUTCOME T-C3={outcome} reason={reason}")
    add(
        "INSTRUMENT_LIMITS interposer=libc-malloc/free-only "
        "cannot_see=non-libc-storage,overreads,calloc/realloc/mmap "
        "peak_requested_bytes=max-live-requested-bytes-observed "
        "peak_rss=process-maxrss-includes-loader-runtime-and-interposer-table "
        "valgrind=--leak-check=no-cannot-assert-leak-cleanliness "
        "single-host-single-session"
    )
    return "\n".join(lines) + "\n"


def valgrind_info_has_invalid(line):
    match = re.search(r"invalid_access=(\w+)", line)
    return bool(match and match.group(1) == "reported")


def valgrind_info_named(line):
    if re.search(r"\bstatus=ran\b", line):
        return True
    if re.search(r"\bstatus=skip\b", line) and re.search(r"\breason=\S+", line):
        return True
    return False


def parse_cycle_lines(text):
    rows = {}
    for line in text.splitlines():
        if not line.startswith("CYCLE "):
            continue
        parts = line.split()
        cycle = int(parts[1])
        fields = {}
        for item in parts[2:]:
            if "=" not in item:
                raise MCError(f"malformed CYCLE field: {item}")
            key, value = item.split("=", 1)
            fields[key] = value
        missing = [f for f in CYCLE_FIELDS if f not in fields]
        if missing:
            raise MCError(f"cycle {cycle} missing fields: {','.join(missing)}")
        rows[cycle] = fields
    if sorted(rows) != list(range(0, MAX_CYCLE + 1)):
        raise MCError(f"report cycle rows are {sorted(rows)} expected 0..{MAX_CYCLE}")
    return rows


def validate_report_text(text):
    for required in REQUIRED_LINES:
        count = sum(1 for line in text.splitlines()
                    if line == required or line.startswith(required + " "))
        if count != 1:
            raise MCError(f"report line {required} count is {count} expected 1")
    if MET_CLAIM_PATTERN.search(text):
        raise MCError("report carries a positive T-C3 met claim")
    lines = text.splitlines()
    cond = next(l for l in lines if l.startswith("CONDITIONS "))
    for token in ("LC_ALL=C", "warmup=1", "measured_cycles=6", "runs=2",
                  "caps=compile-4GB-vmem-60s/run-32GB-vmem-60s",
                  "cap_root_length=33"):
        if token not in cond:
            raise MCError(f"CONDITIONS missing token: {token}")
    inp = next(l for l in lines if l.startswith("INPUT "))
    for token in ("path=current/test/k14_select_probe.talma", "sha256=", "bytes="):
        if token not in inp:
            raise MCError(f"INPUT missing token: {token}")
    pstate = next(l for l in lines if l.startswith("PERSISTENT_STATE "))
    for token in ("mlDiagState", "readonly_module_bytes",
                  "driver_scalars", "other_per_cycle_residual",
                  "enumeration=closed"):
        if token not in pstate:
            raise MCError(f"PERSISTENT_STATE missing token: {token}")
    rows = parse_cycle_lines(text)
    ints = (
        "malloc", "free", "live", "live_delta", "malloc_delta",
        "requested_bytes", "requested_delta", "freed_requested_bytes",
        "live_requested_bytes", "live_bytes_delta", "peak_requested_bytes",
        "peak_rss_kib", "invalid_free", "double_free", "out_bytes",
    )
    data = {}
    for cycle in range(0, MAX_CYCLE + 1):
        row = rows[cycle]
        parsed = {}
        for key in ints:
            try:
                parsed[key] = int(row[key])
            except ValueError as exc:
                raise MCError(f"cycle {cycle} non-numeric {key}: {row[key]}") from exc
        data[cycle] = parsed
        if parsed["live"] != parsed["malloc"] - parsed["free"]:
            raise MCError(f"cycle {cycle} live != malloc - free")
        if parsed["free"] > parsed["malloc"]:
            raise MCError(f"cycle {cycle} free exceeds malloc")
        if parsed["requested_bytes"] != (
            parsed["freed_requested_bytes"] + parsed["live_requested_bytes"]
        ):
            raise MCError(
                f"cycle {cycle} requested_bytes != freed_requested_bytes + live_requested_bytes"
            )
        if parsed["live_delta"] != parsed["live"] - data[0]["live"]:
            raise MCError(f"cycle {cycle} live_delta arithmetic mismatch")
        if parsed["live_bytes_delta"] != (
            parsed["live_requested_bytes"] - data[0]["live_requested_bytes"]
        ):
            raise MCError(f"cycle {cycle} live_bytes_delta arithmetic mismatch")
        if cycle > 0:
            if parsed["malloc_delta"] != parsed["malloc"] - data[cycle - 1]["malloc"]:
                raise MCError(f"cycle {cycle} malloc_delta arithmetic mismatch")
            if parsed["requested_delta"] != (
                parsed["requested_bytes"] - data[cycle - 1]["requested_bytes"]
            ):
                raise MCError(f"cycle {cycle} requested_delta arithmetic mismatch")
            if parsed["malloc_delta"] <= 0 or parsed["requested_delta"] <= 0:
                raise MCError(f"cycle {cycle} lacks positive allocation")
            if row["allocated_ok"] != "yes":
                raise MCError(f"cycle {cycle} allocated_ok is not yes")
        if parsed["invalid_free"] != 0 or parsed["double_free"] != 0:
            raise MCError(f"cycle {cycle} reports invalid or double free")
        if row["live_ok"] != "yes" or row["free_ok"] != "yes" or row["requested_ok"] != "yes":
            raise MCError(f"cycle {cycle} validity field is not yes")
        if not re.fullmatch(r"[0-9a-f]{64}", row["out_sha256"]):
            raise MCError(f"cycle {cycle} malformed out_sha256")
        if parsed["out_bytes"] <= 0:
            raise MCError(f"cycle {cycle} out_bytes is not positive")
    hashes = {rows[c]["out_sha256"] for c in range(0, MAX_CYCLE + 1)}
    if len(hashes) != 1:
        raise MCError("cycle output hashes differ")
    if any(rows[c]["out_eq_cycle1"] != "yes" for c in range(0, MAX_CYCLE + 1)):
        raise MCError("cycle out_eq_cycle1 is not yes")
    outeq = next(l for l in lines if l.startswith("OUTPUT_EQUALITY "))
    for token in ("all_cycles_match_production=yes",
                  "all_cycles_match_cycle1=yes",
                  f"production_sha256={next(iter(hashes))}"):
        if token not in outeq:
            raise MCError(f"OUTPUT_EQUALITY missing token: {token}")
    validity = next(l for l in lines if l.startswith("VALIDITY "))
    for token in ("per_cycle_positive_allocation=yes", "free_le_malloc=yes",
                  "live_eq_malloc_minus_free=yes",
                  "requested_eq_freed_plus_live=yes", "zero_invalid_free=yes",
                  "zero_double_free=yes", "cycles_checked=6"):
        if token not in validity:
            raise MCError(f"VALIDITY missing token: {token}")
    spread = next(l for l in lines if l.startswith("SPREAD "))
    for token in ("live_delta_min=", "live_delta_max=", "live_delta_pvariance=",
                  "live_bytes_delta_min=", "live_bytes_delta_max=",
                  "live_bytes_delta_pvariance=", "peak_requested_min=",
                  "peak_requested_max=", "peak_requested_pvariance=",
                  "peak_rss_min=", "peak_rss_max=", "peak_rss_pvariance="):
        if token not in spread:
            raise MCError(f"SPREAD missing token: {token}")
    rerun = next(l for l in lines if l.startswith("RERUN "))
    for token in ("series_identical=yes", "control_peak_rss_spread_kib=",
                  "control_peak_requested_spread_bytes="):
        if token not in rerun:
            raise MCError(f"RERUN missing token: {token}")
    vg = next(l for l in lines if l.startswith("VALGRIND "))
    if not valgrind_info_named(vg):
        raise MCError("VALGRIND line is neither a named result nor a named skip")
    outcome = next(l for l in lines if l.startswith("OUTCOME "))
    if "T-C3=not met" not in outcome:
        raise MCError("OUTCOME is not T-C3=not met on the baseline report")
    limits = next(l for l in lines if l.startswith("INSTRUMENT_LIMITS "))
    for token in ("libc-malloc/free-only", "cannot_see=",
                  "--leak-check=no", "single-host-single-session"):
        if token not in limits:
            raise MCError(f"INSTRUMENT_LIMITS missing token: {token}")
    return rows, data


def select_driver(root, lib, driver, seed=None):
    if driver is not None:
        return driver
    # When a retained tier's lib is selected, use that tier's driver so the
    # parent-side measurement compiles against the matching mlLoadProgram API.
    try:
        resolved_lib = pathlib.Path(lib).resolve()
        rel = resolved_lib.relative_to(root.resolve())
        if len(rel.parts) >= 3 and rel.parts[0] == "tiers" and rel.parts[2] == "lib":
            cand = root / "tiers" / rel.parts[1] / "test" / "multi_compile_driver.talma"
            if cand.is_file():
                return cand
    except (ValueError, OSError):
        pass
    return root / DRIVER_REL


def run_measurement(root, seed=None, lib=None, source=None, driver=None):
    asm = root / ASM_REL
    seed = seed if seed is not None else root / "current" / "frozen.clif"
    lib = lib if lib is not None else root / "current" / "lib"
    source = source if source is not None else root / "current" / "src" / "compiler.talma"
    driver_src = select_driver(root, lib, driver, seed)
    mark_src = root / MARK_REL
    input_src = root / INPUT_REL
    for label, path in (
        ("assembler", asm), ("seed", seed), ("source", source),
        ("driver", driver_src), ("helper", mark_src), ("input", input_src),
    ):
        if not path.is_file():
            raise MCError(f"missing {label}: {path}")
    if not lib.is_dir():
        raise MCError(f"missing lib directory: {lib}")
    meta = host_metadata()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-mc-"))
    link = None
    try:
        seed_o = scratch / "seed.o"
        seed_bin = scratch / "seed_compiler"
        rc = run_capped([asm, seed, seed_o], CAP_COMPILE_AS)
        if rc != 0:
            raise MCError(f"assembler on seed failed rc={rc}")
        rc = run_capped(["cc", "-o", seed_bin, seed_o], CAP_COMPILE_AS)
        if rc != 0:
            raise MCError(f"cc seed compiler failed rc={rc}")
        stage = make_stage(scratch, root, seed, lib, source)
        link = make_fixed_root_symlink(stage)
        link_driver = driver_src
        link_input = link / INPUT_REL
        link_lib = link / "current" / "lib"
        driver_clif = scratch / "driver.clif"
        driver_err = scratch / "driver.err"
        with open(driver_clif, "wb") as out_h, open(driver_err, "wb") as err_h:
            rc = run_capped(
                [seed_bin, "-I", link_lib, link_driver], CAP_COMPILE_AS,
                stdout=out_h, stderr=err_h,
            )
        if rc != 0:
            raise MCError(
                f"seed compiler on driver failed rc={rc}: "
                f"{driver_err.read_text(errors='replace')[:200]}"
            )
        driver_o = scratch / "driver.o"
        rc = run_capped([asm, driver_clif, driver_o], CAP_COMPILE_AS)
        if rc != 0:
            raise MCError(f"assembler on driver failed rc={rc}")
        mark_o = scratch / "mark.o"
        rc = run_capped(
            ["cc", "-O2", "-c", mark_src, "-o", mark_o], CAP_COMPILE_AS
        )
        if rc != 0:
            raise MCError(f"cc helper failed rc={rc}")
        driver_bin = scratch / "driver"
        rc = run_capped(
            ["cc", "-o", driver_bin, driver_o, mark_o, "-ldl"], CAP_COMPILE_AS
        )
        if rc != 0:
            raise MCError(f"link driver failed rc={rc}")
        interposer_c = scratch / "interposer.c"
        interposer_so = scratch / "interposer.so"
        interposer_c.write_text(INTERPOSER_SOURCE, encoding="utf-8")
        rc = run_capped(
            ["cc", "-shared", "-fPIC", "-O2", "-o", interposer_so,
             interposer_c, "-ldl"], CAP_COMPILE_AS
        )
        if rc != 0:
            raise MCError(f"cc interposer failed rc={rc}")
        prod_path = scratch / "production.clif"
        prod_err = scratch / "production.err"
        with open(prod_path, "wb") as out_h, open(prod_err, "wb") as err_h:
            rc = run_capped(
                [seed_bin, "-I", link_lib, link_input], CAP_RUN_AS,
                stdout=out_h, stderr=err_h,
            )
        if rc != 0:
            raise MCError(
                f"production compiler on fixed input failed rc={rc}: "
                f"{prod_err.read_text(errors='replace')[:200]}"
            )
        prod_bytes = prod_path.read_bytes()
        if not prod_bytes:
            raise MCError("production compiler emitted no CLIF")
        prod_sha = sha256_bytes(prod_bytes)
        runs = []
        for run_index in (1, 2):
            run_dir = scratch / f"run{run_index}"
            run_dir.mkdir()
            raw_path = scratch / f"run{run_index}.raw"
            run_err = scratch / f"run{run_index}.err"
            env = os.environ.copy()
            env["LD_PRELOAD"] = str(interposer_so)
            env["TALMA_MC_DIR"] = str(run_dir)
            env["TALMA_MC_REPORT"] = str(raw_path)
            env["TALMA_MC_MAX_CYCLE"] = str(MAX_CYCLE)
            env["LC_ALL"] = "C"
            with open(run_err, "wb") as err_h:
                rc = run_capped(
                    [driver_bin, "-I", link_lib, link_input], CAP_RUN_AS,
                    stdout=subprocess.DEVNULL, stderr=err_h, env=env,
                )
            if rc != 0:
                raise MCError(
                    f"driver run {run_index} failed rc={rc}: "
                    f"{run_err.read_text(errors='replace')[:200]}"
                )
            rows = collect_run(raw_path, run_dir, prod_bytes, prod_sha)
            series = cycle_series(rows)
            if not all(r["eq_prod"] for r in rows):
                raise MCError(
                    f"driver run {run_index} cycle output differs from production compiler"
                )
            if not all(r["eq_cycle1"] for r in rows):
                raise MCError(
                    f"driver run {run_index} cycle output differs from cycle 1"
                )
            runs.append((rows, series))
        input_bytes = input_src.read_bytes()
        vg_tool = shutil.which("valgrind")
        if vg_tool:
            ver_proc = subprocess.run(
                [vg_tool, "--version"], stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, text=True, check=False,
            )
            vg_version = (ver_proc.stdout.strip() or "unknown")
            vg_dir = scratch / "valgrind"
            vg_dir.mkdir()
            vg_raw = scratch / "valgrind.raw"
            vg_err = scratch / "valgrind.err"
            env = os.environ.copy()
            env["TALMA_MC_MAX_CYCLE"] = "2"
            env["TALMA_MC_DIR"] = str(vg_dir)
            env["TALMA_MC_REPORT"] = str(vg_raw)
            env["LC_ALL"] = "C"
            with open(vg_err, "wb") as err_h:
                rc = run_capped(
                    [vg_tool, "--leak-check=no", driver_bin, "-I", link_lib, link_input],
                    CAP_RUN_AS, stdout=subprocess.DEVNULL, stderr=err_h,
                    env=env, timeout=60,
                )
            vg_text = vg_err.read_text(errors="replace")
            summary = re.search(
                r"ERROR SUMMARY: (\d+) errors from (\d+) contexts", vg_text
            )
            if summary is None:
                valgrind_info = (
                    "VALGRIND status=skip name=valgrind-invalid-access-check "
                    "reason=unparsed_valgrind_output"
                )
            else:
                errors = int(summary.group(1))
                contexts = int(summary.group(2))
                invalid = bool(
                    re.search(r"Invalid (?:read|write|free)", vg_text)
                )
                valgrind_info = (
                    f"VALGRIND status=ran tool={vg_version.replace(' ', '_')} "
                    "args=--leak-check=no max_cycle=2 "
                    f"invalid_access={'reported' if invalid else 'none'} "
                    f"errors={errors} contexts={contexts} "
                    "leak_check=no leak_cleanliness=not_asserted"
                )
        else:
            valgrind_info = (
                "VALGRIND status=skip name=valgrind-invalid-access-check "
                "reason=valgrind_not_installed"
            )
        def rel_path(path):
            try:
                return path.resolve().relative_to(root).as_posix()
            except ValueError:
                return str(path)
        report = render_report(
            meta, root, prod_bytes, prod_sha, input_bytes,
            runs[0][0], runs[0][1], runs[1][0], runs[1][1], valgrind_info,
            seed.read_bytes(), source.read_bytes(),
            rel_path(seed), rel_path(lib), rel_path(source),
            rel_path(driver_src),
        )
        validate_report_text(report)
        return report
    finally:
        if link is not None:
            try:
                os.unlink(str(link))
            except OSError:
                pass
        shutil.rmtree(scratch, ignore_errors=True)


def cache_input_digest(root, seed, lib, source, driver):
    driver_src = select_driver(root, lib, driver, seed)
    mark_src = root / MARK_REL
    input_src = root / INPUT_REL
    h = hashlib.sha256()
    for label, path in (("seed", seed), ("source", source),
                        ("driver", driver_src), ("mark", mark_src),
                        ("input", input_src)):
        try:
            rel = path.resolve().relative_to(root).as_posix()
        except ValueError:
            rel = str(path.resolve())
        h.update(label.encode()); h.update(b"\0"); h.update(rel.encode()); h.update(b"\0")
        h.update(path.read_bytes())
    for lp in sorted(p for p in lib.glob("cmp/*.talma") if p.is_file()):
        h.update(lp.name.encode()); h.update(b"\0"); h.update(lp.read_bytes())
    return h.hexdigest()


def cache_paths(cache_dir, digest):
    base = pathlib.Path(cache_dir)
    return base / (digest + ".txt"), base / (digest + ".meta")


def cache_meta_text(digest, report):
    return (
        f"key={digest}\n"
        f"report_sha256={hashlib.sha256(report.encode('utf-8')).hexdigest()}\n"
    )


def load_cached_report(cache_dir, digest):
    txt, meta = cache_paths(cache_dir, digest)
    if not txt.is_file() or not meta.is_file():
        return None
    try:
        report = txt.read_text(encoding="utf-8")
        meta_lines = meta.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    if f"key={digest}" not in meta_lines:
        return None
    sha_line = "report_sha256=" + hashlib.sha256(report.encode("utf-8")).hexdigest()
    if sha_line not in meta_lines:
        return None
    try:
        validate_report_text(report)
    except MCError:
        return None
    return report


def store_cached_report(cache_dir, digest, report):
    txt, meta = cache_paths(cache_dir, digest)
    txt.parent.mkdir(parents=True, exist_ok=True)
    suffix = f".tmp.{os.getpid()}.{secrets.token_hex(4)}"
    tmp_txt = txt.with_name(txt.name + suffix)
    tmp_meta = meta.with_name(meta.name + suffix)
    tmp_txt.write_text(report, encoding="utf-8")
    tmp_meta.write_text(cache_meta_text(digest, report), encoding="utf-8")
    os.replace(tmp_txt, txt)
    os.replace(tmp_meta, meta)


def cache_selftest(root, seed, lib, source, driver, args):
    cache_dir = pathlib.Path(args.cache_dir)
    if cache_dir.exists():
        shutil.rmtree(cache_dir)
    cache_dir.mkdir(parents=True)
    report = pathlib.Path(args.report_file).read_text(encoding="utf-8")
    other = pathlib.Path(args.other_report_file).read_text(encoding="utf-8")
    validate_report_text(report)
    validate_report_text(other)
    if report == other:
        raise MCError("cache selftest reports are identical")
    digest = cache_input_digest(root, seed, lib, source, driver)
    if load_cached_report(cache_dir, digest) is not None:
        raise MCError("cache selftest expected an empty-cache miss")
    store_cached_report(cache_dir, digest, report)
    if load_cached_report(cache_dir, digest) != report:
        raise MCError("cache selftest hit differs from stored report")
    txt, meta = cache_paths(cache_dir, digest)
    meta_text = meta.read_text(encoding="utf-8")
    txt.write_text(report[: max(1, len(report) // 4)], encoding="utf-8")
    if load_cached_report(cache_dir, digest) is not None:
        raise MCError("cache selftest accepted truncated report")
    txt.write_text(other, encoding="utf-8")
    if load_cached_report(cache_dir, digest) is not None:
        raise MCError("cache selftest accepted cross-input report")
    txt.write_text(report, encoding="utf-8")
    meta.write_text(meta_text.replace("report_sha256=", "report_sha256=0"), encoding="utf-8")
    if load_cached_report(cache_dir, digest) is not None:
        raise MCError("cache selftest accepted mismatched meta digest")
    other_digest = hashlib.sha256(b"other-input").hexdigest()
    txt.write_text(other, encoding="utf-8")
    meta.write_text(cache_meta_text(other_digest, other), encoding="utf-8")
    if load_cached_report(cache_dir, digest) is not None:
        raise MCError("cache selftest accepted cross-input key entry")
    store_cached_report(cache_dir, digest, report)
    import concurrent.futures
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(store_cached_report, cache_dir, digest, report)
                for _ in range(8)]
        for fut in futs:
            fut.result()
    if load_cached_report(cache_dir, digest) != report:
        raise MCError("cache selftest concurrent write corrupted entry")
    if list(cache_dir.glob("*.tmp.*")):
        raise MCError("cache selftest left temporary files")
    print(
        "MULTI_COMPILE CACHE SELFTEST OK: "
        f"digest={digest} miss=ok hit=ok stale_rejected=ok "
        "poison_rejected=ok digest_rejected=ok key_rejected=ok concurrent=ok"
    )
    return 0


def main():
    ap = argparse.ArgumentParser(
        description="talma_k22 multi-compile steady-state measurement driver"
    )
    ap.add_argument("--root", default=".")
    ap.add_argument("--seed", default="current/frozen.clif")
    ap.add_argument("--lib", default="current/lib")
    ap.add_argument("--source", default="current/src/compiler.talma")
    ap.add_argument("--driver", default=None,
                    help="driver source path; defaults to the selected tier's driver")
    ap.add_argument("--out", default=None,
                    help="write the rendered report to this path as well as stdout")
    ap.add_argument("--validate-report", default=None,
                    help="validate a rendered report without measuring")
    ap.add_argument("--cache-selftest", action="store_true",
                    help="exercise cache miss/hit/stale/poison/concurrency without measuring")
    ap.add_argument("--cache-dir", default=None)
    ap.add_argument("--report-file", default=None)
    ap.add_argument("--other-report-file", default=None)
    args = ap.parse_args()
    if args.validate_report:
        path = pathlib.Path(args.validate_report)
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"MULTI_COMPILE REPORT FAIL: cannot read report: {exc}")
            return 1
        try:
            rows, data = validate_report_text(text)
        except MCError as exc:
            print(f"MULTI_COMPILE REPORT FAIL: {exc}")
            return 1
        print(
            "MULTI_COMPILE REPORT OK: "
            f"cycles={len(rows)} measured=6 "
            f"live_delta_last={data[MAX_CYCLE]['live_delta']} "
            f"live_bytes_delta_last={data[MAX_CYCLE]['live_bytes_delta']} "
            "outcome=not_met"
        )
        return 0
    root = pathlib.Path(args.root).resolve()

    def resolve(value):
        path = pathlib.Path(value)
        return path if path.is_absolute() else (root / path)

    seed = resolve(args.seed)
    lib = resolve(args.lib)
    source = resolve(args.source)
    driver = resolve(args.driver) if args.driver is not None else None
    if args.cache_selftest:
        if not args.cache_dir or not args.report_file or not args.other_report_file:
            print("MULTI_COMPILE CACHE SELFTEST FAIL: missing cache-selftest arguments")
            return 1
        try:
            return cache_selftest(root, seed, lib, source, driver, args)
        except (MCError, OSError) as exc:
            print(f"MULTI_COMPILE CACHE SELFTEST FAIL: {exc}")
            return 1
    cache_dir = os.environ.get("TALMA_MC_CACHE_DIR", "")
    cache_digest = None
    if cache_dir:
        try:
            cache_digest = cache_input_digest(root, seed, lib, source, driver)
        except (OSError, MCError):
            cache_digest = None
        if cache_digest is not None:
            report = load_cached_report(cache_dir, cache_digest)
            if report is not None:
                if args.out:
                    pathlib.Path(args.out).write_text(report, encoding="utf-8")
                sys.stdout.write(report)
                return 0
    try:
        report = run_measurement(
            root, seed, lib, source, driver,
        )
    except MCError as exc:
        print(f"MULTI_COMPILE FAIL: {exc}", file=sys.stderr)
        return 1
    if cache_dir and cache_digest is not None:
        store_cached_report(cache_dir, cache_digest, report)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
