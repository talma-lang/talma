#!/usr/bin/env python3
"""Before/after raw buffer/list growth release check for talma_k20.

Builds a compiler from the selected seed, compiles
current/test/k20_growth_ownership.talma against the selected lib directory,
assembles and links the fixture, and runs it under a small LD_PRELOAD libc
malloc/free interposer that counts malloc, free, live, invalid free, and
double free. The fixture triggers 12 growth releases (5 buffer single-byte
growths, 2 bufPushBytes growths, 5 list growths) while preserving content and
returning the same state-cell handle. With --expect-pass the selected
seed/lib must release all 12 old backing blocks (free=12, live=14, malloc=26),
no invalid/double free; the runner also builds a fault compiler from the
current compiler source with the two `(free oldData)` calls removed from
base.talma and requires that fault compiler's fixture to fail the release
assertion (free=0). With --expect-fail the selected seed/lib must fail the
release assertion (the parent k19 non-releasing baseline), with content still
preserved and no invalid/double free. A bounded Valgrind --leak-check=no run
reports invalid-access cleanliness on the fixture binary or a named skip.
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
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
ASM_REL = "assembler/target/release/talma_assembler"
FIXTURE_REL = "current/test/k20_growth_ownership.talma"
EXPECTED_OUTPUT = b"K20 GROWTH OK\n"
EXPECTED_FREES = 12
EXPECTED_MALLOC = 26
EXPECTED_LIVE = 14
CAP_COMPILE_AS = 4_000_000_000
CAP_RUN_AS = 32_000_000_000
TIME_CAP = 60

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

#define CAP (1u << 12)
#define TOMB ((uintptr_t)1)

typedef struct { uintptr_t key; } slot_t;
static slot_t *tab;
static long nmalloc = 0, nfree = 0, ninvalid = 0, ndouble = 0;
static void *(*rm)(size_t);
static void (*rf)(void *);
static int reporting = 0;

static void init_tab(void) {
  if (tab) return;
  tab = mmap(NULL, CAP * sizeof(slot_t), PROT_READ | PROT_WRITE,
             MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
  if (tab == MAP_FAILED) tab = NULL;
}
static inline uintptr_t hashp(uintptr_t p) {
  p ^= p >> 33; p *= 0xff51afd7ed558ccdULL;
  p ^= p >> 33; p *= 0xc4ceb9fe1a85ec53ULL;
  p ^= p >> 33;
  return p;
}
static void put(uintptr_t key) {
  init_tab();
  if (!tab) return;
  uintptr_t i = hashp(key) & (CAP - 1);
  for (;;) {
    if (tab[i].key == 0 || tab[i].key == TOMB) { tab[i].key = key; return; }
    if (tab[i].key == key) return;
    i = (i + 1) & (CAP - 1);
  }
}
/* 0 = absent, 1 = live, 2 = already freed */
static int lookup(uintptr_t key) {
  if (!tab) return 0;
  uintptr_t i = hashp(key) & (CAP - 1);
  for (;;) {
    if (tab[i].key == 0) return 0;
    if (tab[i].key == key) return 1;
    if (tab[i].key == TOMB) {
      uintptr_t j = (i + 1) & (CAP - 1);
      for (;;) {
        if (tab[j].key == 0) return 0;
        if (tab[j].key == key) return 2;
        j = (j + 1) & (CAP - 1);
      }
    }
    i = (i + 1) & (CAP - 1);
  }
}
static void tombstones(uintptr_t key) {
  uintptr_t i = hashp(key) & (CAP - 1);
  for (;;) {
    if (tab[i].key == 0 || tab[i].key == TOMB) { tab[i].key = TOMB; return; }
    if (tab[i].key == key) { tab[i].key = TOMB; return; }
    i = (i + 1) & (CAP - 1);
  }
}
static void putdec(char **p, unsigned long long v) {
  char tmp[32]; int n = 0;
  if (v == 0) { *(*p)++ = '0'; return; }
  while (v) { tmp[n++] = '0' + (v % 10); v /= 10; }
  while (n) *(*p)++ = tmp[--n];
}
void *malloc(size_t s) {
  if (!rm) rm = dlsym(RTLD_NEXT, "malloc");
  void *p = rm(s);
  if (!reporting) { nmalloc++; if (p) put((uintptr_t)p); }
  return p;
}
void free(void *p) {
  if (!rf) rf = dlsym(RTLD_NEXT, "free");
  if (!reporting && p) {
    int st = lookup((uintptr_t)p);
    if (st == 1) { nfree++; tombstones((uintptr_t)p); rf(p); return; }
    if (st == 2) { ndouble++; return; }
    ninvalid++;
    return;
  }
  rf(p);
}
__attribute__((destructor)) static void rep(void) {
  if (!rm) rm = dlsym(RTLD_NEXT, "malloc");
  if (!rf) rf = dlsym(RTLD_NEXT, "free");
  reporting = 1;
  static char buf[512];
  char *p = buf;
  memcpy(p, "TOTAL malloc=", 13); p += 13; putdec(&p, (unsigned long long)nmalloc);
  memcpy(p, " free=", 6); p += 6; putdec(&p, (unsigned long long)nfree);
  memcpy(p, " live=", 6); p += 6; putdec(&p, (unsigned long long)(nmalloc - nfree));
  memcpy(p, " invalid_free=", 14); p += 14; putdec(&p, (unsigned long long)ninvalid);
  memcpy(p, " double_free=", 13); p += 13; putdec(&p, (unsigned long long)ndouble);
  *p++ = '\n';
  const char *path = getenv("TALMA_GROWTH_OUT");
  int fd = path ? open(path, O_WRONLY | O_CREAT | O_TRUNC, 0644) : 2;
  if (fd < 0) fd = 2;
  (void)write(fd, buf, (size_t)(p - buf));
  if (fd != 2) close(fd);
}
'''


class GrowthError(Exception):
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
        raise GrowthError(f"cannot run {cmd[0]}: {exc}") from exc
    _active_proc = proc
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        proc.wait()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        _active_proc = None
    if _timeout_hit:
        raise GrowthError(f"timeout after {timeout}s: {cmd[0]}")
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
    cc_version = "cc unavailable"
    if shutil.which("cc"):
        proc = subprocess.run(["cc", "--version"], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, check=False)
        cc_version = (proc.stdout.splitlines() or ["cc unavailable"])[0].strip()
    return {
        "host": platform.node(), "kernel": kernel, "cpu": cpu,
        "cores": str(os.cpu_count() or 0),
        "python": platform.python_version(), "cc": cc_version,
    }


def build_compiler(scratch, tag, seed, asm):
    obj = scratch / f"{tag}.o"
    binary = scratch / tag
    rc = run_capped([asm, seed, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise GrowthError(f"assembler on {seed} failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise GrowthError(f"link compiler {tag} failed rc={rc}")
    return binary


def compile_fixture(scratch, tag, compiler, lib, fixture):
    clif = scratch / f"{tag}.clif"
    err = scratch / f"{tag}.err"
    with open(clif, "wb") as out_h, open(err, "wb") as err_h:
        rc = run_capped(
            [compiler, "-I", lib, fixture], CAP_COMPILE_AS,
            stdout=out_h, stderr=err_h,
        )
    if rc != 0:
        raise GrowthError(
            f"compiler {compiler.name} on fixture failed rc={rc}: "
            f"{err.read_text(errors='replace')[:200]}"
        )
    if not clif.stat().st_size:
        raise GrowthError(f"compiler {compiler.name} emitted empty fixture CLIF")
    return clif


def assemble_fixture(scratch, tag, asm, clif):
    obj = scratch / f"{tag}.o"
    binary = scratch / f"{tag}"
    rc = run_capped([asm, clif, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise GrowthError(f"assembler on fixture {tag} failed rc={rc}")
    rc = run_capped(["cc", "-o", binary, obj], CAP_COMPILE_AS)
    if rc != 0:
        raise GrowthError(f"link fixture {tag} failed rc={rc}")
    return binary


def run_fixture(binary, interposer_so, scratch, tag):
    out = scratch / f"{tag}.out"
    err = scratch / f"{tag}.err"
    raw = scratch / f"{tag}.raw"
    env = os.environ.copy()
    env["LD_PRELOAD"] = str(interposer_so)
    env["TALMA_GROWTH_OUT"] = str(raw)
    env["LC_ALL"] = "C"
    with open(out, "wb") as out_h, open(err, "wb") as err_h:
        rc = run_capped(
            [binary], CAP_RUN_AS, stdout=out_h, stderr=err_h, env=env,
        )
    stdout = out.read_bytes()
    if rc != 0:
        raise GrowthError(f"fixture {tag} exited rc={rc}: {err.read_text(errors='replace')[:200]}")
    if stdout != EXPECTED_OUTPUT:
        raise GrowthError(f"fixture {tag} stdout differs: {stdout!r}")
    if not raw.is_file():
        raise GrowthError(f"fixture {tag} interposer report missing")
    match = re.search(
        r"TOTAL malloc=(\d+) free=(\d+) live=(\d+) "
        r"invalid_free=(\d+) double_free=(\d+)",
        raw.read_text(encoding="utf-8"),
    )
    if not match:
        raise GrowthError(f"fixture {tag} malformed interposer report")
    return {
        "malloc": int(match.group(1)), "free": int(match.group(2)),
        "live": int(match.group(3)), "invalid_free": int(match.group(4)),
        "double_free": int(match.group(5)),
    }


def valgrind_check(binary, scratch, tag):
    vg = shutil.which("valgrind")
    if not vg:
        return (
            "VALGRIND status=skip name=fixture-invalid-access-check "
            "reason=valgrind_not_installed"
        )
    proc = subprocess.run(
        [vg, "--version"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        text=True, check=False,
    )
    version = (proc.stdout.strip() or "unknown").replace(" ", "_")
    out = scratch / f"{tag}.vg.out"
    err = scratch / f"{tag}.vg.err"
    env = os.environ.copy()
    env["LC_ALL"] = "C"
    with open(out, "wb") as out_h, open(err, "wb") as err_h:
        rc = run_capped(
            [vg, "--leak-check=no", binary], CAP_RUN_AS,
            stdout=out_h, stderr=err_h, env=env, timeout=60,
        )
    text = err.read_text(errors="replace")
    stdout = out.read_bytes()
    if rc != 0 or stdout != EXPECTED_OUTPUT:
        raise GrowthError(f"valgrind fixture {tag} rc={rc} or output differs")
    summary = re.search(r"ERROR SUMMARY: (\d+) errors from (\d+) contexts", text)
    if summary is None:
        return (
            "VALGRIND status=skip name=fixture-invalid-access-check "
            "reason=unparsed_valgrind_output"
        )
    errors = int(summary.group(1))
    contexts = int(summary.group(2))
    invalid = bool(re.search(r"Invalid (?:read|write|free)", text))
    if errors != 0 or invalid:
        raise GrowthError(
            f"valgrind fixture {tag} reported errors={errors} contexts={contexts} invalid={invalid}"
        )
    return (
        f"VALGRIND status=ran tool={version} args=--leak-check=no "
        f"invalid_access={'reported' if invalid else 'none'} "
        f"errors={errors} contexts={contexts} "
        "leak_check=no leak_cleanliness=not_asserted"
    )


def make_fault_lib(scratch, lib):
    fault_lib = scratch / "faultlib"
    shutil.copytree(lib, fault_lib)
    base = fault_lib / "cmp" / "base.talma"
    text = base.read_text(encoding="utf-8")
    needle = "(let _ (free oldData)"
    count = text.count(needle)
    if count != 2:
        raise GrowthError(f"expected 2 free-old sites in base.talma, found {count}")
    base.write_text(text.replace(needle, "(let _ 0"), encoding="utf-8")
    return fault_lib


def run_case(root, seed, lib, source, expect_pass):
    asm = root / ASM_REL
    fixture = root / FIXTURE_REL
    for label, path in (
        ("assembler", asm), ("seed", seed), ("fixture", fixture),
        ("source", source),
    ):
        if not path.is_file():
            raise GrowthError(f"missing {label}: {path}")
    if not lib.is_dir():
        raise GrowthError(f"missing lib directory: {lib}")
    meta = host_metadata()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="talma-k20-growth-"))
    try:
        interposer_c = scratch / "interposer.c"
        interposer_so = scratch / "interposer.so"
        interposer_c.write_text(INTERPOSER_SOURCE, encoding="utf-8")
        rc = run_capped(
            ["cc", "-shared", "-fPIC", "-O2", "-o", interposer_so,
             interposer_c, "-ldl"], CAP_COMPILE_AS,
        )
        if rc != 0:
            raise GrowthError(f"cc interposer failed rc={rc}")
        seed_bin = build_compiler(scratch, "seed_compiler", seed, asm)
        clif = compile_fixture(
            scratch, "fixture", seed_bin, lib, fixture,
        )
        fixture_bin = assemble_fixture(scratch, "fixture", asm, clif)
        totals = run_fixture(fixture_bin, interposer_so, scratch, "fixture")
        if totals["invalid_free"] != 0 or totals["double_free"] != 0:
            raise GrowthError(
                f"fixture reported invalid_free={totals['invalid_free']} "
                f"double_free={totals['double_free']}"
            )
        release_ok = (
            totals["free"] == EXPECTED_FREES
            and totals["malloc"] == EXPECTED_MALLOC
            and totals["live"] == EXPECTED_LIVE
            and totals["live"] == totals["malloc"] - totals["free"]
        )
        if expect_pass and not release_ok:
            raise GrowthError(
                "expected release assertion to pass: "
                f"malloc={totals['malloc']} free={totals['free']} "
                f"live={totals['live']} expected free={EXPECTED_FREES} "
                f"malloc={EXPECTED_MALLOC} live={EXPECTED_LIVE}"
            )
        if not expect_pass and release_ok:
            raise GrowthError(
                "expected release assertion to fail for parent non-releasing baseline: "
                f"malloc={totals['malloc']} free={totals['free']} live={totals['live']}"
            )
        if not expect_pass and totals["free"] != 0:
            raise GrowthError(
                f"parent non-releasing baseline free={totals['free']} expected 0"
            )
        fault_info = None
        if expect_pass:
            fault_lib = make_fault_lib(scratch, lib)
            # Rebuild fault compiler from current source against the mutated lib.
            fault_clif = scratch / "fault_compiler.clif"
            fault_err = scratch / "fault_compiler.err"
            with open(fault_clif, "wb") as out_h, open(fault_err, "wb") as err_h:
                rc = run_capped(
                    [seed_bin, "-I", fault_lib, source], CAP_COMPILE_AS,
                    stdout=out_h, stderr=err_h,
                )
            if rc != 0:
                raise GrowthError(
                    f"seed compiler on fault source failed rc={rc}: "
                    f"{fault_err.read_text(errors='replace')[:200]}"
                )
            fault_bin = assemble_fixture(
                scratch, "fault_compiler", asm, fault_clif,
            )
            fault_fix_clif = compile_fixture(
                scratch, "fault_fixture", fault_bin, fault_lib, fixture,
            )
            fault_fix_bin = assemble_fixture(
                scratch, "fault_fixture", asm, fault_fix_clif,
            )
            fault_totals = run_fixture(
                fault_fix_bin, interposer_so, scratch, "fault_fixture",
            )
            if fault_totals["invalid_free"] != 0 or fault_totals["double_free"] != 0:
                raise GrowthError(
                    "fault compiler fixture reported invalid/double free: "
                    f"{fault_totals}"
                )
            if fault_totals["free"] == EXPECTED_FREES:
                raise GrowthError(
                    "fault compiler with free-old calls removed passed release assertion"
                )
            if fault_totals["free"] != 0:
                raise GrowthError(
                    f"fault compiler fixture free={fault_totals['free']} expected 0"
                )
            fault_info = fault_totals
        vg_line = valgrind_check(fixture_bin, scratch, "fixture")
        mode = "expect-pass" if expect_pass else "expect-fail"
        assertion = "passed" if release_ok else "failed-as-expected"
        rel = lambda p: p.relative_to(root).as_posix() if p.is_relative_to(root) else str(p)
        seed_bytes = seed.read_bytes()
        source_bytes = source.read_bytes()
        lines = [
            "K20 GROWTH RELEASE OK: "
            f"mode={mode} seed={rel(seed)}:{len(seed_bytes)}:{sha256_bytes(seed_bytes)} "
            f"lib={rel(lib)} source={rel(source)}:{len(source_bytes)}:"
            f"{sha256_bytes(source_bytes)} "
            f"fixture={FIXTURE_REL} expected_frees={EXPECTED_FREES} "
            f"expected_malloc={EXPECTED_MALLOC} expected_live={EXPECTED_LIVE} "
            f"observed_malloc={totals['malloc']} observed_frees={totals['free']} "
            f"observed_live={totals['live']} invalid_free={totals['invalid_free']} "
            f"double_free={totals['double_free']} assertion={assertion} "
            f"host={meta['host']} kernel={meta['kernel']} cpu={meta['cpu']} "
            f"python={meta['python']} cc={meta['cc']} "
            "caps=compile-4GB-vmem-60s/run-32GB-vmem-60s"
        ]
        if fault_info is not None:
            lines[0] += (
                f" fault_compiler_observed_frees={fault_info['free']} "
                f"fault_compiler_observed_malloc={fault_info['malloc']} "
                "fault_assertion=failed-as-expected"
            )
        lines.append(vg_line)
        return "\n".join(lines) + "\n"
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(
        description="talma_k20 buffer/list growth release before/after check"
    )
    ap.add_argument("--root", default=".")
    ap.add_argument("--seed", default="current/frozen.clif")
    ap.add_argument("--lib", default="current/lib")
    ap.add_argument("--source", default="current/src/compiler.talma")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--expect-fail", action="store_true")
    mode.add_argument("--expect-pass", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()

    def resolve(value):
        path = pathlib.Path(value)
        return path if path.is_absolute() else (root / path)

    try:
        report = run_case(
            root, resolve(args.seed), resolve(args.lib), resolve(args.source),
            args.expect_pass,
        )
    except GrowthError as exc:
        print(f"K20 GROWTH RELEASE FAIL: {exc}", file=sys.stderr)
        return 1
    sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
