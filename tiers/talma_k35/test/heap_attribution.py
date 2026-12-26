#!/usr/bin/env python3
"""Deterministic exit-heap attribution helper for the talma_k21 tier.

Builds the current seed compiler in scratch, runs the compiler self-compile
under an LD_PRELOAD libc malloc/free interposer that records total counts and
attributes every live block by exact requested-size class and caller symbol,
verifies the partition sums against the total live count and live requested
bytes, and prints a stable report. The helper uses no Valgrind and removes its
scratch files and scratch symlink on exit.
"""

import argparse
import bisect
import hashlib
import os
import pathlib
import platform
import re
import resource
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile

_parents = pathlib.Path(__file__).resolve().parents
ROOT = _parents[2] if len(_parents) > 2 else pathlib.Path.cwd()
ASM_REL = "assembler/target/release/talma_assembler"
CAP_COMPILE_AS = 4_000_000_000
CAP_RUN_AS = 32_000_000_000
TIME_CAP = 60
FIXED_ROOT_LEN = 33
EXPECTED_LIVE = 2465119
EXPECTED_MALLOC = 2474395
EXPECTED_FREE = 9276
EXPECTED_REQUESTED = 89077216
EXPECTED_FREED = 7688592
EXPECTED_LIVE_BYTES = 81388624
T_C4_TARGET = 3600000

SECTIONS = (
    "Baseline and conditions",
    "Exit-heap attribution",
    "Ownership constraints",
    "Release candidate ladder",
    "T-C3 and T-C4 feasibility arithmetic",
    "Instrument limits",
    "Falsifier and decision",
)

INTERPOSER_SOURCE = r'''
#define _GNU_SOURCE
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <dlfcn.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <unistd.h>
#include <string.h>
#include <link.h>

#define CAP (1u << 23)
#define TOMB ((uintptr_t)1)

typedef struct { uintptr_t key; uint64_t size; uintptr_t caller; } slot_t;

static slot_t *tab;
static size_t cap = CAP;
static long nmalloc = 0, nfree = 0;
static unsigned long long total_bytes = 0, freed_bytes = 0;
static void *(*rm)(size_t);
static void (*rf)(void *);
static int reporting = 0;

static void init_tab(void) {
  if (tab) return;
  tab = mmap(NULL, cap * sizeof(slot_t), PROT_READ | PROT_WRITE,
             MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
  if (tab == MAP_FAILED) tab = NULL;
}

static inline uintptr_t hashp(uintptr_t p) {
  p ^= p >> 33; p *= 0xff51afd7ed558ccdULL;
  p ^= p >> 33; p *= 0xc4ceb9fe1a85ec53ULL;
  p ^= p >> 33;
  return p;
}

static void put(uintptr_t key, uint64_t size, uintptr_t caller) {
  init_tab();
  if (!tab) return;
  uintptr_t i = hashp(key) & (cap - 1);
  for (;;) {
    if (tab[i].key == 0 || tab[i].key == TOMB) {
      tab[i].key = key; tab[i].size = size; tab[i].caller = caller; return;
    }
    if (tab[i].key == key) {
      tab[i].size = size; tab[i].caller = caller; return;
    }
    i = (i + 1) & (cap - 1);
  }
}

static int get_remove(uintptr_t key, uint64_t *size, uintptr_t *caller) {
  if (!tab) return 0;
  uintptr_t i = hashp(key) & (cap - 1);
  for (;;) {
    if (tab[i].key == 0) return 0;
    if (tab[i].key == key) {
      *size = tab[i].size; *caller = tab[i].caller;
      tab[i].key = TOMB; return 1;
    }
    i = (i + 1) & (cap - 1);
  }
}

void *malloc(size_t s) {
  if (!rm) rm = dlsym(RTLD_NEXT, "malloc");
  void *p = rm(s);
  if (!reporting) {
    nmalloc++; total_bytes += (unsigned long long)s;
    if (p) put((uintptr_t)p, (uint64_t)s, (uintptr_t)__builtin_return_address(0));
  }
  return p;
}

void free(void *p) {
  if (!rf) rf = dlsym(RTLD_NEXT, "free");
  if (!reporting && p) {
    nfree++;
    uint64_t sz = 0; uintptr_t c = 0;
    if (get_remove((uintptr_t)p, &sz, &c)) freed_bytes += sz;
  }
  rf(p);
}

static uintptr_t exe_base = 0, exe_lo = 0, exe_hi = 0;
static int phdr_cb(struct dl_phdr_info *info, size_t size, void *data) {
  (void)size; (void)data;
  if (info->dlpi_name && info->dlpi_name[0]) return 0;
  exe_base = (uintptr_t)info->dlpi_addr;
  for (int i = 0; i < info->dlpi_phnum; i++) {
    const ElfW(Phdr) *ph = &info->dlpi_phdr[i];
    if (ph->p_type == PT_LOAD && (ph->p_flags & PF_X)) {
      uintptr_t lo = exe_base + ph->p_vaddr;
      uintptr_t hi = lo + ph->p_memsz;
      if (exe_lo == 0 || lo < exe_lo) exe_lo = lo;
      if (hi > exe_hi) exe_hi = hi;
    }
  }
  return 1;
}

static void putdec(char **p, unsigned long long v) {
  char tmp[32]; int n = 0;
  if (v == 0) { *(*p)++ = '0'; return; }
  while (v) { tmp[n++] = '0' + (v % 10); v /= 10; }
  while (n) *(*p)++ = tmp[--n];
}

__attribute__((destructor)) static void rep(void) {
  if (!rm) rm = dlsym(RTLD_NEXT, "malloc");
  if (!rf) rf = dlsym(RTLD_NEXT, "free");
  long live = nmalloc - nfree;
  unsigned long long live_bytes = total_bytes - freed_bytes;
  static char buf[65536];
  reporting = 1;
  dl_iterate_phdr(phdr_cb, NULL);
  const char *path = getenv("TALMA_HEAP_OUT");
  int fd = path ? open(path, O_WRONLY | O_CREAT | O_TRUNC, 0644) : 2;
  if (fd < 0) fd = 2;
  char *p = buf;
  memcpy(p, "TOTAL ", 6); p += 6;
  memcpy(p, "malloc=", 7); p += 7; putdec(&p, (unsigned long long)nmalloc);
  memcpy(p, " free=", 6); p += 6; putdec(&p, (unsigned long long)nfree);
  memcpy(p, " live=", 6); p += 6; putdec(&p, (unsigned long long)live);
  memcpy(p, " requested_bytes=", 17); p += 17; putdec(&p, total_bytes);
  memcpy(p, " freed_requested_bytes=", 23); p += 23; putdec(&p, freed_bytes);
  memcpy(p, " live_requested_bytes=", 22); p += 22; putdec(&p, live_bytes);
  *p++ = '\n';
  for (size_t i = 0; i < cap; i++) {
    if (tab[i].key == 0 || tab[i].key == TOMB) continue;
    uintptr_t c = tab[i].caller;
    memcpy(p, "LIVE ", 5); p += 5;
    putdec(&p, tab[i].size); *p++ = ' ';
    if (c >= exe_lo && c < exe_hi) putdec(&p, (unsigned long long)(c - exe_base));
    else { memcpy(p, "unknown", 7); p += 7; }
    *p++ = '\n';
    if ((size_t)(p - buf) > 65536 - 128) { (void)write(fd, buf, (size_t)(p - buf)); p = buf; }
  }
  if (p > buf) (void)write(fd, buf, (size_t)(p - buf));
  if (fd != 2) close(fd);
}
'''


class AttrError(Exception):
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
        raise AttrError(f"cannot run {cmd[0]}: {exc}") from exc
    _active_proc = proc
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        proc.wait()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        _active_proc = None
    if _timeout_hit:
        raise AttrError(f"timeout after {timeout}s: {cmd[0]}")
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
        "host": host,
        "kernel": kernel,
        "cpu": cpu,
        "cores": str(os.cpu_count() or 0),
        "python": platform.python_version(),
        "cc": cc_version,
    }


def make_fixed_root_symlink(stage):
    base = pathlib.Path("/tmp")
    if not base.is_dir():
        raise AttrError("/tmp is not a directory")
    filler_len = FIXED_ROOT_LEN - len("/tmp/")
    if filler_len < 8:
        raise AttrError("cannot build fixed-length scratch root path")
    token = "t20" + secrets.token_hex(16) + str(os.getpid())
    name = token[:filler_len].ljust(filler_len, "x")
    link = pathlib.Path("/tmp/" + name)
    if len(str(link)) != FIXED_ROOT_LEN:
        raise AttrError("fixed root path length mismatch")
    if link.exists() or link.is_symlink():
        raise AttrError(f"scratch symlink already exists: {link}")
    os.symlink(str(stage), str(link))
    return link


def make_stage(scratch, seed, lib, source):
    stage = scratch / "stage"
    (stage / "current" / "src").mkdir(parents=True)
    os.symlink(str(lib), str(stage / "current" / "lib"))
    os.symlink(str(source), str(stage / "current" / "src" / "compiler.talma"))
    os.symlink(str(seed), str(stage / "current" / "frozen.clif"))
    return stage


def resolve_symbols(compiler, offsets):
    try:
        text = subprocess.check_output(["nm", "-n", str(compiler)], text=True,
                                       stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise AttrError(f"cannot run nm on compiler: {exc}") from exc
    syms = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[1] in ("t", "T"):
            try:
                addr = int(parts[0], 16)
            except ValueError:
                continue
            syms.append((addr, parts[2]))
    syms.sort()
    if not syms:
        raise AttrError("compiler ELF has no text symbols")
    addrs = [addr for addr, _ in syms]
    cache = {}
    for off in offsets:
        if off is None:
            cache[off] = "<unknown>"
            continue
        i = bisect.bisect_right(addrs, off) - 1
        cache[off] = syms[i][1] if i >= 0 else "<unknown>"
    return cache


def parse_raw(raw_path):
    totals = None
    size_blocks = {}
    size_bytes = {}
    caller_blocks = {}
    caller_bytes = {}
    caller_offsets = {}
    live_rows = 0
    with open(raw_path, "r", encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("TOTAL "):
                match = re.match(
                    r"^TOTAL malloc=(\d+) free=(\d+) live=(\d+) "
                    r"requested_bytes=(\d+) freed_requested_bytes=(\d+) "
                    r"live_requested_bytes=(\d+)$",
                    line.strip(),
                )
                if not match:
                    raise AttrError("malformed interposer TOTAL line")
                totals = {
                    "malloc": int(match.group(1)),
                    "free": int(match.group(2)),
                    "live": int(match.group(3)),
                    "requested_bytes": int(match.group(4)),
                    "freed_requested_bytes": int(match.group(5)),
                    "live_requested_bytes": int(match.group(6)),
                }
                continue
            if not line.startswith("LIVE "):
                continue
            parts = line.split()
            if len(parts) != 3:
                raise AttrError(f"malformed interposer LIVE line: {line.strip()}")
            size = int(parts[1])
            caller_token = parts[2]
            off = None if caller_token == "unknown" else int(caller_token)
            size_blocks[size] = size_blocks.get(size, 0) + 1
            size_bytes[size] = size_bytes.get(size, 0) + size
            caller_offsets.setdefault(off, 0)
            caller_offsets[off] += 1
            live_rows += 1
    if totals is None:
        raise AttrError("interposer TOTAL line missing")
    return totals, size_blocks, size_bytes, caller_offsets, live_rows


def validate_measurement(totals, size_blocks, size_bytes, caller_blocks,
                         caller_bytes, live_rows):
    malloc = totals["malloc"]
    free = totals["free"]
    live = totals["live"]
    requested = totals["requested_bytes"]
    freed = totals["freed_requested_bytes"]
    live_bytes = totals["live_requested_bytes"]
    if live != malloc - free:
        raise AttrError(f"live {live} != malloc {malloc} - free {free}")
    if free > malloc:
        raise AttrError(f"free {free} exceeds malloc {malloc}")
    if live < 0 or live > malloc:
        raise AttrError(f"live {live} outside [0, malloc={malloc}]")
    if requested != freed + live_bytes:
        raise AttrError(
            f"requested bytes {requested} != freed {freed} + live {live_bytes}"
        )
    if live_rows != live:
        raise AttrError(f"live rows {live_rows} != live count {live}")
    if sum(size_blocks.values()) != live:
        raise AttrError("size-class blocks do not partition live count")
    if sum(size_bytes.values()) != live_bytes:
        raise AttrError("size-class bytes do not partition live requested bytes")
    if sum(caller_blocks.values()) != live:
        raise AttrError("caller-symbol blocks do not partition live count")
    if sum(caller_bytes.values()) != live_bytes:
        raise AttrError("caller-symbol bytes do not partition live requested bytes")
    for size, blocks in size_blocks.items():
        if size < 0 or size_bytes[size] != size * blocks:
            raise AttrError(f"size class {size} bytes mismatch")


def build_report(root, report, meta):
    totals = report["totals"]
    size_blocks = report["size_blocks"]
    size_bytes = report["size_bytes"]
    caller_blocks = report["caller_blocks"]
    caller_bytes = report["caller_bytes"]
    if "<unknown>" not in caller_blocks:
        caller_blocks = dict(caller_blocks)
        caller_bytes = dict(caller_bytes)
        caller_blocks["<unknown>"] = 0
        caller_bytes["<unknown>"] = 0
    live = totals["live"]
    live_bytes = totals["live_requested_bytes"]
    lines = []
    add = lines.append
    add("talma_k21 exit-heap attribution report (libc malloc/free interposer; no Valgrind)")
    add(
        "CONDITIONS host={host} kernel={kernel} cpu={cpu} cores={cores} "
        "python={python} cc={cc} caps=compile-4GB-vmem-60s/run-32GB-vmem-60s "
        "argv_root_length=33 seed_path={seed_path} "
        "seed={seed_size}:{seed_sha} lib_path={lib_path} "
        "source_path={source_path} source={source_sha} "
        "expected_emit_path={expected_emit_path} "
        "expected_emit={expected_emit_sha} valgrind=not_used".format(
            host=meta["host"], kernel=meta["kernel"], cpu=meta["cpu"],
            cores=meta["cores"], python=meta["python"], cc=meta["cc"],
            seed_path=report["seed_path"], seed_size=report["seed_size"],
            seed_sha=report["seed_sha"], lib_path=report["lib_path"],
            source_path=report["source_path"], source_sha=report["source_sha"],
            expected_emit_path=report["expected_emit_path"],
            expected_emit_sha=report["expected_emit_sha"],
        )
    )
    add(
        "TOTAL malloc={malloc} free={free} live={live} "
        "requested_bytes={requested} freed_requested_bytes={freed} "
        "live_requested_bytes={live_bytes}".format(
            malloc=totals["malloc"], free=totals["free"], live=live,
            requested=totals["requested_bytes"],
            freed=totals["freed_requested_bytes"], live_bytes=live_bytes,
        )
    )
    classes = sorted(size_blocks, key=lambda s: (-size_blocks[s], s))
    symbols = sorted(caller_blocks, key=lambda s: (-caller_blocks[s], s))
    unknown_blocks = caller_blocks.get("<unknown>", 0)
    unknown_bytes = caller_bytes.get("<unknown>", 0)
    add(
        "PARTITION size_classes={ns} size_class_blocks={sblocks} "
        "size_class_bytes={sbytes} caller_symbols={nc} caller_blocks={cblocks} "
        "caller_bytes={cbytes} unknown_blocks={ub} unknown_bytes={uby}".format(
            ns=len(classes), sblocks=sum(size_blocks.values()),
            sbytes=sum(size_bytes.values()), nc=len(symbols),
            cblocks=sum(caller_blocks.values()),
            cbytes=sum(caller_bytes.values()),
            ub=unknown_blocks, uby=unknown_bytes,
        )
    )
    required_free = max(0, live - 1000)
    t_c3_low = 1 if live > 1000 else 0
    t_c4_infeasible = T_C4_TARGET > totals["malloc"]
    add(
        "DERIVED free_le_malloc=ok live_le_malloc=ok t_c3_required_frees={req} "
        "t_c3_live_window=1..1000 t_c4_target={target} "
        "measured_malloc={malloc} t_c4_infeasible={inf} "
        "reason=free_count_cannot_exceed_malloc_count".format(
            req=required_free, target=T_C4_TARGET, malloc=totals["malloc"],
            inf="ok" if t_c4_infeasible else "fail",
        )
    )
    add("SIZE_CLASSES_BEGIN complete=yes")
    add("size blocks bytes block_share byte_share")
    for size in classes:
        blocks = size_blocks[size]
        by = size_bytes[size]
        add(
            f"{size} {blocks} {by} {blocks / live * 100:.4f}% "
            f"{by / live_bytes * 100:.4f}%"
        )
    add("SIZE_CLASSES_END")
    add("CALLER_SYMBOLS_BEGIN complete=yes")
    add("symbol blocks bytes block_share byte_share")
    for sym in symbols:
        blocks = caller_blocks[sym]
        by = caller_bytes[sym]
        add(
            f"{sym} {blocks} {by} {blocks / live * 100:.4f}% "
            f"{by / live_bytes * 100:.4f}%"
        )
    add("CALLER_SYMBOLS_END")

    def top_coverage(items, blocks_map, bytes_map, key, threshold=0.9):
        total = live if key == "blocks" else live_bytes
        acc_b = 0
        acc_y = 0
        count = 0
        for item in items:
            acc_b += blocks_map[item]
            acc_y += bytes_map[item]
            count += 1
            if (acc_b if key == "blocks" else acc_y) >= total * threshold:
                break
        return count, acc_b, acc_y

    for label, items, key, blocks_map, bytes_map in (
        ("TOP_CLASSES_90_BLOCKS", classes, "blocks", size_blocks, size_bytes),
        ("TOP_CLASSES_90_BYTES", sorted(classes, key=lambda s: (-size_bytes[s], s)),
         "bytes", size_blocks, size_bytes),
        ("TOP_SYMBOLS_90_BLOCKS", symbols, "blocks", caller_blocks, caller_bytes),
        ("TOP_SYMBOLS_90_BYTES", sorted(symbols, key=lambda s: (-caller_bytes[s], s)),
         "bytes", caller_blocks, caller_bytes),
    ):
        count, acc_b, acc_y = top_coverage(items, blocks_map, bytes_map, key)
        add(
            f"{label} count={count} blocks={acc_b} bytes={acc_y} "
            f"block_share={acc_b / live * 100:.4f}% "
            f"byte_share={acc_y / live_bytes * 100:.4f}%"
        )
    add(
        "INSTRUMENT_LIMITS interposer=libc-malloc/free-only "
        "size_classes=exact-requested-bytes caller=return-address-ELFsymbol "
        "unknown_bucket=<unknown> no_call_stack no_DWARF no_Valgrind "
        "RSS=loader+runtime-no-phase; single-host-single-session"
    )
    return "\n".join(lines) + "\n"


def parse_report(text):
    lines = text.splitlines()
    conditions = None
    total = None
    partition = None
    derived = None
    limits = None
    size_classes = {}
    caller_symbols = {}
    mode = None
    for line in lines:
        if line.startswith("CONDITIONS "):
            conditions = line
        elif line.startswith("TOTAL "):
            match = re.match(
                r"^TOTAL malloc=(\d+) free=(\d+) live=(\d+) "
                r"requested_bytes=(\d+) freed_requested_bytes=(\d+) "
                r"live_requested_bytes=(\d+)$",
                line,
            )
            if not match:
                raise AttrError("malformed report TOTAL line")
            total = {
                "malloc": int(match.group(1)),
                "free": int(match.group(2)),
                "live": int(match.group(3)),
                "requested_bytes": int(match.group(4)),
                "freed_requested_bytes": int(match.group(5)),
                "live_requested_bytes": int(match.group(6)),
            }
        elif line.startswith("PARTITION "):
            fields = dict(
                item.split("=", 1) for item in line.split()[1:] if "=" in item
            )
            partition = {k: int(v) for k, v in fields.items()}
        elif line.startswith("DERIVED "):
            fields = dict(
                item.split("=", 1) for item in line.split()[1:] if "=" in item
            )
            derived = fields
        elif line.startswith("INSTRUMENT_LIMITS "):
            limits = line
        elif line == "SIZE_CLASSES_BEGIN complete=yes":
            mode = "size"
        elif line == "SIZE_CLASSES_END":
            mode = None
        elif line == "CALLER_SYMBOLS_BEGIN complete=yes":
            mode = "caller"
        elif line == "CALLER_SYMBOLS_END":
            mode = None
        elif mode in ("size", "caller") and line and not line.startswith(("size blocks", "symbol blocks")):
            parts = line.split()
            if mode == "size":
                if len(parts) != 5:
                    raise AttrError("malformed size-class report row")
                size = int(parts[0])
                blocks = int(parts[1])
                by = int(parts[2])
                if size in size_classes:
                    raise AttrError(f"duplicate size class {size}")
                if size * blocks != by:
                    raise AttrError(f"size class {size} bytes mismatch")
                size_classes[size] = (blocks, by)
            else:
                if len(parts) != 5:
                    raise AttrError("malformed caller-symbol report row")
                sym = parts[0]
                if sym in caller_symbols:
                    raise AttrError(f"duplicate caller symbol {sym}")
                caller_symbols[sym] = (int(parts[1]), int(parts[2]))
    if conditions is None or total is None or partition is None or derived is None or limits is None:
        raise AttrError("report missing required header line")
    if not size_classes or not caller_symbols:
        raise AttrError("report missing attribution table rows")
    return {
        "conditions": conditions, "total": total, "partition": partition,
        "derived": derived, "limits": limits,
        "size_classes": size_classes, "caller_symbols": caller_symbols,
    }


def validate_report_text(text):
    parsed = parse_report(text)
    total = parsed["total"]
    partition = parsed["partition"]
    derived = parsed["derived"]
    size_classes = parsed["size_classes"]
    caller_symbols = parsed["caller_symbols"]
    live = total["live"]
    live_bytes = total["live_requested_bytes"]
    if live != total["malloc"] - total["free"]:
        raise AttrError("report live != malloc - free")
    if total["free"] > total["malloc"]:
        raise AttrError("report free exceeds malloc")
    if total["requested_bytes"] != total["freed_requested_bytes"] + live_bytes:
        raise AttrError("report requested bytes != freed + live")
    if partition.get("size_classes") != len(size_classes):
        raise AttrError("report size_classes count mismatch")
    if partition.get("caller_symbols") != len(caller_symbols):
        raise AttrError("report caller_symbols count mismatch")
    sblocks = sum(b for b, _ in size_classes.values())
    sbytes = sum(y for _, y in size_classes.values())
    cblocks = sum(b for b, _ in caller_symbols.values())
    cbytes = sum(y for _, y in caller_symbols.values())
    if sblocks != live or sbytes != live_bytes:
        raise AttrError(
            f"size-class partition sum {sblocks}/{sbytes} != live {live}/{live_bytes}"
        )
    if cblocks != live or cbytes != live_bytes:
        raise AttrError(
            f"caller-symbol partition sum {cblocks}/{cbytes} != live {live}/{live_bytes}"
        )
    if partition.get("size_class_blocks") != sblocks or partition.get("size_class_bytes") != sbytes:
        raise AttrError("PARTITION size-class fields mismatch table sums")
    if partition.get("caller_blocks") != cblocks or partition.get("caller_bytes") != cbytes:
        raise AttrError("PARTITION caller fields mismatch table sums")
    unknown_blocks, unknown_bytes = caller_symbols.get("<unknown>", (0, 0))
    if partition.get("unknown_blocks") != unknown_blocks:
        raise AttrError("unknown block bucket count mismatch")
    if partition.get("unknown_bytes") != unknown_bytes:
        raise AttrError("unknown byte bucket mismatch")
    if derived.get("free_le_malloc") != "ok" or derived.get("live_le_malloc") != "ok":
        raise AttrError("derived allocator bound flags are not ok")
    if derived.get("t_c4_target") != str(T_C4_TARGET):
        raise AttrError("derived T-C4 target changed")
    if derived.get("measured_malloc") != str(total["malloc"]):
        raise AttrError("derived measured malloc does not match TOTAL")
    required = max(0, live - 1000)
    if derived.get("t_c3_required_frees") != str(required):
        raise AttrError("derived T-C3 required frees mismatch")
    infeasible = T_C4_TARGET > total["malloc"]
    if derived.get("t_c4_infeasible") != ("ok" if infeasible else "fail"):
        raise AttrError("derived T-C4 feasibility flag mismatch")
    if not infeasible:
        raise AttrError("T-C4 target is feasible under measured malloc count")
    if "<unknown>" not in caller_symbols:
        raise AttrError("report missing explicit unknown bucket")
    return parsed


def run_measurement(root, seed=None, lib=None, source=None, expected_emit=None):
    asm = root / ASM_REL
    seed = seed if seed is not None else root / "current" / "frozen.clif"
    lib = lib if lib is not None else root / "current" / "lib"
    source = source if source is not None else root / "current" / "src" / "compiler.talma"
    expected_emit_supplied = expected_emit is not None
    expected_emit = expected_emit if expected_emit is not None else seed
    for label, path in (("assembler", asm), ("seed", seed), ("source", source),
                        ("expected_emit", expected_emit)):
        if not path.is_file():
            raise AttrError(f"missing {label}: {path}")
    if not lib.is_dir():
        raise AttrError(f"missing lib directory: {lib}")
    meta = host_metadata()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-heap-attr-"))
    link = None
    try:
        obj = scratch / "compiler.o"
        compiler = scratch / "compiler"
        rc = run_capped([asm, seed, obj], CAP_COMPILE_AS)
        if rc != 0:
            raise AttrError(f"assembler on seed failed rc={rc}")
        rc = run_capped(["cc", "-o", compiler, obj], CAP_COMPILE_AS)
        if rc != 0:
            raise AttrError(f"cc compiler failed rc={rc}")
        interposer_c = scratch / "interposer.c"
        interposer_so = scratch / "interposer.so"
        interposer_c.write_text(INTERPOSER_SOURCE, encoding="utf-8")
        rc = run_capped(
            ["cc", "-shared", "-fPIC", "-O2", "-o", interposer_so,
             interposer_c, "-ldl"], CAP_COMPILE_AS
        )
        if rc != 0:
            raise AttrError(f"cc interposer failed rc={rc}")
        stage = make_stage(scratch, seed, lib, source)
        link = make_fixed_root_symlink(stage)
        link_lib = link / "current" / "lib"
        link_src = link / "current" / "src" / "compiler.talma"
        raw = scratch / "raw.txt"
        emitted = scratch / "self.clif"
        err = scratch / "self.err"
        env = os.environ.copy()
        env["LD_PRELOAD"] = str(interposer_so)
        env["TALMA_HEAP_OUT"] = str(raw)
        env["LC_ALL"] = "C"
        with open(emitted, "wb") as out_handle, open(err, "wb") as err_handle:
            rc = run_capped(
                [compiler, "-I", link_lib, link_src], CAP_RUN_AS,
                stdout=out_handle, stderr=err_handle, env=env,
            )
        if rc != 0:
            raise AttrError(f"self-compile failed rc={rc}: {err.read_text(errors='replace')[:200]}")
        seed_bytes = seed.read_bytes()
        expected_emit_bytes = expected_emit.read_bytes()
        emitted_bytes = emitted.read_bytes()
        if emitted_bytes != expected_emit_bytes:
            if expected_emit_supplied:
                raise AttrError(
                    f"self-compile emitted CLIF differs from expected emit: {expected_emit}"
                )
            raise AttrError("self-compile emitted CLIF differs from current/frozen.clif")
        totals, size_blocks, size_bytes, caller_offsets, live_rows = parse_raw(raw)
        cache = resolve_symbols(compiler, list(caller_offsets))
        caller_blocks = {}
        caller_bytes = {}
        for off, count in caller_offsets.items():
            sym = cache[off]
            caller_blocks[sym] = caller_blocks.get(sym, 0) + count
        # bytes per caller from raw requires second pass; recompute by symbol
        caller_bytes = {}
        with open(raw, "r", encoding="utf-8") as handle:
            for line in handle:
                if not line.startswith("LIVE "):
                    continue
                parts = line.split()
                size = int(parts[1])
                off = None if parts[2] == "unknown" else int(parts[2])
                sym = cache[off]
                caller_bytes[sym] = caller_bytes.get(sym, 0) + size
        validate_measurement(
            totals, size_blocks, size_bytes, caller_blocks, caller_bytes, live_rows
        )
        def rel_path(path):
            try:
                return path.resolve().relative_to(root).as_posix()
            except ValueError:
                return str(path)
        report = {
            "totals": totals,
            "size_blocks": size_blocks,
            "size_bytes": size_bytes,
            "caller_blocks": caller_blocks,
            "caller_bytes": caller_bytes,
            "seed_size": len(seed_bytes),
            "seed_sha": sha256_bytes(seed_bytes),
            "source_sha": sha256_bytes(source.read_bytes()),
            "seed_path": rel_path(seed),
            "lib_path": rel_path(lib),
            "source_path": rel_path(source),
            "expected_emit_path": rel_path(expected_emit),
            "expected_emit_sha": sha256_bytes(expected_emit_bytes),
        }
        text = build_report(root, report, meta)
        validate_report_text(text)
        return text
    finally:
        if link is not None:
            try:
                os.unlink(str(link))
            except OSError:
                pass
        shutil.rmtree(scratch, ignore_errors=True)


def cache_input_digest(root, seed, lib, source, expected_emit):
    h = hashlib.sha256()
    for label, path in (("seed", seed), ("source", source),
                        ("expected_emit", expected_emit if expected_emit is not None else seed)):
        try:
            rel = path.resolve().relative_to(root).as_posix()
        except ValueError:
            rel = str(path.resolve())
        h.update(label.encode()); h.update(b"\0"); h.update(rel.encode()); h.update(b"\0")
        h.update(pathlib.Path(path).read_bytes())
    for label, rel in (("driver", "current/test/multi_compile_driver.talma"),
                       ("mark", "current/test/multi_compile_mark.c"),
                       ("input", "current/test/k14_select_probe.talma")):
        path = root / rel
        h.update(label.encode()); h.update(b"\0")
        if path.is_file():
            h.update(rel.encode()); h.update(b"\0")
            h.update(path.read_bytes())
        else:
            h.update(b"<absent>")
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
    except AttrError:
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


def cache_selftest(root, seed, lib, source, expected_emit, args):
    cache_dir = pathlib.Path(args.cache_dir)
    if cache_dir.exists():
        shutil.rmtree(cache_dir)
    cache_dir.mkdir(parents=True)
    report = pathlib.Path(args.report_file).read_text(encoding="utf-8")
    other = pathlib.Path(args.other_report_file).read_text(encoding="utf-8")
    validate_report_text(report)
    validate_report_text(other)
    if report == other:
        raise AttrError("cache selftest reports are identical")
    digest = cache_input_digest(root, seed, lib, source, expected_emit)
    if load_cached_report(cache_dir, digest) is not None:
        raise AttrError("cache selftest expected an empty-cache miss")
    store_cached_report(cache_dir, digest, report)
    hit = load_cached_report(cache_dir, digest)
    if hit != report:
        raise AttrError("cache selftest hit differs from stored report")
    txt, meta = cache_paths(cache_dir, digest)
    meta_text = meta.read_text(encoding="utf-8")
    txt.write_text(report[: max(1, len(report) // 4)], encoding="utf-8")
    if load_cached_report(cache_dir, digest) is not None:
        raise AttrError("cache selftest accepted truncated report")
    txt.write_text(other, encoding="utf-8")
    if load_cached_report(cache_dir, digest) is not None:
        raise AttrError("cache selftest accepted cross-input report")
    txt.write_text(report, encoding="utf-8")
    meta.write_text(meta_text.replace("report_sha256=", "report_sha256=0"), encoding="utf-8")
    if load_cached_report(cache_dir, digest) is not None:
        raise AttrError("cache selftest accepted mismatched meta digest")
    other_digest = hashlib.sha256(b"other-input").hexdigest()
    txt.write_text(other, encoding="utf-8")
    meta.write_text(cache_meta_text(other_digest, other), encoding="utf-8")
    if load_cached_report(cache_dir, digest) is not None:
        raise AttrError("cache selftest accepted cross-input key entry")
    store_cached_report(cache_dir, digest, report)
    import concurrent.futures
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(store_cached_report, cache_dir, digest, report)
                for _ in range(8)]
        for fut in futs:
            fut.result()
    if load_cached_report(cache_dir, digest) != report:
        raise AttrError("cache selftest concurrent write corrupted entry")
    leftovers = list(cache_dir.glob("*.tmp.*"))
    if leftovers:
        raise AttrError("cache selftest left temporary files")
    print(
        "HEAP CACHE SELFTEST OK: "
        f"digest={digest} miss=ok hit=ok stale_rejected=ok "
        "poison_rejected=ok digest_rejected=ok key_rejected=ok concurrent=ok"
    )
    return 0


def main():
    ap = argparse.ArgumentParser(
        description="talma_k21 deterministic exit-heap attribution helper"
    )
    ap.add_argument("--root", default=".")
    ap.add_argument("--seed", default="current/frozen.clif")
    ap.add_argument("--lib", default="current/lib")
    ap.add_argument("--source", default="current/src/compiler.talma")
    ap.add_argument("--expected-emit", default=None,
                    help="optional expected emitted CLIF path; default keeps strict emitted == seed")
    ap.add_argument("--out", default=None,
                    help="write the rendered report to this path as well as stdout")
    ap.add_argument("--validate-report", default=None,
                    help="validate a rendered attribution report file without measuring")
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
            print(f"HEAP ATTRIBUTION REPORT FAIL: cannot read report: {exc}")
            return 1
        try:
            parsed = validate_report_text(text)
        except AttrError as exc:
            print(f"HEAP ATTRIBUTION REPORT FAIL: {exc}")
            return 1
        print(
            "HEAP ATTRIBUTION REPORT OK: "
            f"live={parsed['total']['live']} "
            f"live_requested_bytes={parsed['total']['live_requested_bytes']} "
            f"size_classes={len(parsed['size_classes'])} "
            f"caller_symbols={len(parsed['caller_symbols'])} "
            "t_c4_infeasible=ok"
        )
        return 0
    root = pathlib.Path(args.root).resolve()

    def resolve(value):
        path = pathlib.Path(value)
        return path if path.is_absolute() else (root / path)

    seed = resolve(args.seed)
    lib = resolve(args.lib)
    source = resolve(args.source)
    expected_emit = resolve(args.expected_emit) if args.expected_emit is not None else None
    if args.cache_selftest:
        if not args.cache_dir or not args.report_file or not args.other_report_file:
            print("HEAP CACHE SELFTEST FAIL: missing cache-selftest arguments")
            return 1
        try:
            return cache_selftest(root, seed, lib, source, expected_emit, args)
        except (AttrError, OSError) as exc:
            print(f"HEAP CACHE SELFTEST FAIL: {exc}")
            return 1
    cache_dir = os.environ.get("TALMA_HEAP_CACHE_DIR", "")
    cache_digest = None
    if cache_dir:
        cache_digest = cache_input_digest(root, seed, lib, source, expected_emit)
        report = load_cached_report(cache_dir, cache_digest)
        if report is not None:
            if args.out:
                pathlib.Path(args.out).write_text(report, encoding="utf-8")
            sys.stdout.write(report)
            return 0
    try:
        report = run_measurement(
            root, seed, lib, source, expected_emit,
        )
    except AttrError as exc:
        print(f"HEAP ATTRIBUTION FAIL: {exc}", file=sys.stderr)
        return 1
    try:
        parsed = validate_report_text(report)
    except AttrError as exc:
        print(f"HEAP ATTRIBUTION FAIL: {exc}", file=sys.stderr)
        return 1
    if cache_dir and cache_digest is not None:
        store_cached_report(cache_dir, cache_digest, report)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
