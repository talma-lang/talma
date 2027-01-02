#!/usr/bin/env python3
"""Restored behavioural suites ported from the pre-cleanup tier fixtures.

Fixtures live under tests/fixtures/<suite>/ and are byte-identical to their
pre-cleanup tier paths. Positive fixtures are compiled and run with an
expectation; traps assert exit 136; negative fixtures assert their diagnostic;
library and compiler-source mutations provide fire-on-fault arms; suites that
had heap or Valgrind instruments retain representative arms. Omitted pre-cleanup
interposer sub-arms are named in tests/README.md.
"""

from __future__ import annotations

import bisect
import hashlib
import os
from pathlib import Path
import platform
import re
import resource
import shutil
import subprocess
import sys
import tempfile

from behavior import (
    ASM, COMPILER, ROOT, BehaviorError, compile_source, digest,
    include_args, require_ok, require_tw3_shape_temp_clif_transition,
    run_binary, run_command,
)

SCRATCH = Path(os.environ.get("TALMA_GATE_SCRATCH", tempfile.mkdtemp(prefix="talma-restored-")))
SCRATCH.mkdir(parents=True, exist_ok=True)
FIX = ROOT / "tests" / "fixtures"
STDLIB = ROOT / "stdlib" / "lib"
COLLECTIONS = ROOT / "collections" / "lib"
PLATFORM = ROOT / "platform" / "lib"
JSON_LIB = FIX / "legacy" / "json_escape.talma"
STRINGS_BENCH = ROOT / "benchmarks" / "strings"


class RestoredError(RuntimeError):
    pass


def host_target() -> str:
    machine = platform.machine()
    if machine in ("x86_64", "amd64"):
        return "linux-glibc-x86_64"
    if machine in ("aarch64", "arm64"):
        return "linux-glibc-aarch64"
    raise RestoredError(f"unsupported host architecture: {machine}")


TARGET = PLATFORM / "targets" / host_target()
PLATFORM_EXTRA = ["-I", str(PLATFORM), "-I", str(TARGET)]
O1_EXTRA = ["-I", str(TARGET)]

positive_count = 0
fault_count = 0
_fault_compilers: dict[tuple, Path] = {}
_mc_library: Path | None = None


def require(condition: bool, label: str) -> None:
    if not condition:
        raise RestoredError(label)


def positive(label: str | None = None) -> None:
    global positive_count
    positive_count += 1
    if label:
        print(f"restored {label}: positive arm ok")


def fault(label: str) -> None:
    global fault_count
    fault_count += 1
    print(f"restored {label}: fire-on-fault arm ok")


def fixture(relative: str) -> Path:
    path = FIX / relative
    if not path.is_file():
        raise RestoredError(f"missing fixture: {relative}")
    return path


def compile_fixture(relative: str, tag: str, *, compiler: Path | None = None,
                    extra: list[str] | None = None, lib: Path | None = None,
                    link: bool = True) -> tuple[Path, Path | None]:
    return compile_source(
        fixture(relative), tag, compiler=compiler or COMPILER, lib=lib,
        extra=extra, link=link,
    )


def compile_proc(relative: str, *, compiler: Path | None = None,
                 extra: list[str] | None = None, lib: Path | None = None) -> subprocess.CompletedProcess[bytes]:
    return run_command([
        str(compiler or COMPILER), *include_args(lib), *(extra or []), str(fixture(relative)),
    ])


def expect_compile_error(relative: str, tag: str, needle: str, *,
                         extra: list[str] | None = None, lib: Path | None = None,
                         compiler: Path | None = None) -> None:
    proc = compile_proc(relative, extra=extra, lib=lib, compiler=compiler)
    require(proc.returncode != 0, f"{tag}: fixture compiled: {relative}")
    require(needle.encode() in proc.stderr, f"{tag}: missing diagnostic {needle!r}: {proc.stderr[:200]!r}")
    require(not proc.stdout, f"{tag}: rejected fixture emitted CLIF")
    positive(tag)


def expect_run(relative: str, tag: str, *, rc: int = 0, stdout: bytes | None = None,
               args: list[str] | None = None, env: dict | None = None,
               cwd: Path | None = None, extra: list[str] | None = None,
               lib: Path | None = None, compiler: Path | None = None,
               input_data: bytes | None = None, count: bool = True) -> tuple[Path, Path, subprocess.CompletedProcess[bytes]]:
    clif, binary = compile_fixture(relative, tag, compiler=compiler, extra=extra, lib=lib)
    assert binary is not None
    proc = run_command([str(binary), *(args or [])], cwd=cwd, env=env, input_data=input_data)
    require(proc.returncode == rc, f"{tag}: rc={proc.returncode}, expected {rc}: {proc.stderr[:120]!r}")
    if stdout is not None:
        require(proc.stdout == stdout, f"{tag}: stdout {proc.stdout!r}, expected {stdout!r}")
    if count:
        positive(tag)
    return clif, binary, proc


def build_mc() -> Path:
    global _mc_library
    if _mc_library is not None:
        return _mc_library
    source = SCRATCH / "mfl.c"
    source.write_text(r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0,b=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; b+=(long)s; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFB %ld %ld %ld %ld\n",n,f,n-f,b); }
''', encoding="utf-8")
    library = SCRATCH / "mfl.so"
    require_ok(run_command(["cc", "-shared", "-fPIC", "-o", str(library), str(source), "-ldl"]), "build heap interposer")
    _mc_library = library
    return library


def build_rerr() -> Path:
    shared = SCRATCH / "rerr.so"
    if shared.is_file():
        return shared
    source = SCRATCH / "rerr.c"
    source.write_text(r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <dlfcn.h>
#include <dirent.h>
static long calls = 0;
static struct dirent *(*r_read)(DIR *);
struct dirent *readdir(DIR *d) {
  if (!r_read) r_read = dlsym(RTLD_NEXT, "readdir");
  calls++;
  if (getenv("TALMA_RERR")) { errno = EACCES; return NULL; }
  return r_read(d);
}
__attribute__((destructor)) static void rep(void) {
  fprintf(stderr, "RERR %ld\n", calls);
}
''', encoding="utf-8")
    require_ok(run_command(["cc", "-shared", "-fPIC", "-o", str(shared), str(source), "-ldl"]), "build readdir error interposer")
    return shared


def run_mc(binary: Path, args: list[str] | None = None, env: dict | None = None,
           cwd: Path | None = None, input_data: bytes | None = None):
    base: dict = {} if env is None else dict(env)
    if any(isinstance(key, bytes) for key in base):
        base[b"LD_PRELOAD"] = str(build_mc()).encode()
    else:
        base["LD_PRELOAD"] = str(build_mc())
    proc = run_command([str(binary), *(args or [])], cwd=cwd, env=base, input_data=input_data)
    match = re.search(rb"MFB (\d+) (\d+) (\d+) (\d+)", proc.stderr)
    require(match is not None, f"interposer output missing for {binary.name}")
    counts = tuple(int(value) for value in match.groups())
    return proc, counts


def expect_mc(relative: str, tag: str, counts: tuple[int, int, int, int], *,
              rc: int = 0, args: list[str] | None = None, env: dict | None = None,
              cwd: Path | None = None, extra: list[str] | None = None,
              lib: Path | None = None, input_data: bytes | None = None,
              count: bool = True) -> Path:
    _, binary = compile_fixture(relative, tag, extra=extra, lib=lib)
    assert binary is not None
    proc, actual = run_mc(binary, args, env, cwd, input_data)
    require(proc.returncode == rc, f"{tag}: rc={proc.returncode}, expected {rc}")
    if counts is not None:
        for index, expected in enumerate(counts):
            if expected is not None:
                require(actual[index] == expected, f"{tag}: MFLB={actual}, expected {counts}")
    if count:
        positive(tag)
    return binary


def valgrind_clean(binary: Path, label: str, *, args: list[str] | None = None,
                   env: dict | None = None, cwd: Path | None = None,
                   input_data: bytes | None = None, expected_rc: int = 0) -> None:
    valgrind = shutil.which("valgrind")
    require(valgrind is not None, f"{label}: valgrind is required")
    log = SCRATCH / ("vg-" + re.sub(r"[^A-Za-z0-9_.-]", "_", label) + ".log")
    proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={log}",
        str(binary), *(args or []),
    ], cwd=cwd, env=env, input_data=input_data)
    require(proc.returncode == expected_rc, f"{label}: valgrind rc={proc.returncode}")
    text = log.read_bytes() if log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in text, f"{label}: valgrind summary not zero")
    require(not re.search(rb"Invalid (read|write)", text), f"{label}: valgrind invalid access")
    require(not re.search(rb"definitely lost: [1-9]", text), f"{label}: valgrind definite leak")


def fault_compiler(relative: str, old: str, new: str, tag: str) -> Path:
    key = (relative, old, new)
    if key in _fault_compilers:
        return _fault_compilers[key]
    tree = SCRATCH / f"fault-tree-{tag}"
    if tree.exists():
        shutil.rmtree(tree)
    shutil.copytree(ROOT / "current", tree)
    target = tree / relative
    data = target.read_bytes()
    changed = data.replace(old.encode(), new.encode(), 1)
    require(changed != data, f"{tag}: fault mutation matched no source text")
    target.write_bytes(changed)
    _, binary = compile_source(tree / "src" / "compiler.talma", f"fault-compiler-{tag}", lib=tree / "lib", link=True)
    assert binary is not None
    _fault_compilers[key] = binary
    return binary


def fault_compiler_edits(edits: list[tuple[str, str, str]], tag: str) -> Path:
    tree = SCRATCH / f"fault-tree-{tag}"
    if tree.exists():
        shutil.rmtree(tree)
    shutil.copytree(ROOT / "current", tree)
    for index, (relative, old, new) in enumerate(edits):
        target = tree / relative
        data = target.read_text(encoding="utf-8")
        matches = data.count(old)
        require(matches == 1, f"{tag}: fault mutation {index} matched {matches} times")
        target.write_text(data.replace(old, new, 1), encoding="utf-8")
    _, binary = compile_source(
        tree / "src" / "compiler.talma", f"fault-compiler-{tag}", lib=tree / "lib", link=True
    )
    assert binary is not None
    return binary


def clif_marker_count(clif: Path, marker: str) -> int:
    return clif.read_text(encoding="utf-8").splitlines().count(marker)


def mutated_lib_root(source_root: Path, module_rel: str, old: str, new: str, tag: str,
                     *, occurrence: int = 0) -> Path:
    root = SCRATCH / f"mutlib-{tag}"
    if root.exists():
        shutil.rmtree(root)
    shutil.copytree(source_root, root)
    target = root / module_rel
    data = target.read_bytes()
    needle = old.encode()
    index = -1
    for _ in range(occurrence + 1):
        index = data.find(needle, index + 1)
        require(index >= 0, f"{tag}: library mutation matched no source text")
    changed = data[:index] + new.encode() + data[index + len(needle):]
    target.write_bytes(changed)
    return root


def expect_lib_guard_fault(relative: str, tag: str, source_root: Path, module_rel: str,
                           old: str, new: str, *, trap_rc: int, extra: list[str] | None = None,
                           occurrence: int = 0,
                           args: list[str] | None = None, env: dict | None = None,
                           cwd: Path | None = None) -> None:
    root = mutated_lib_root(source_root, module_rel, old, new, tag, occurrence=occurrence)
    try:
        _, binary = compile_fixture(relative, f"fault-{tag}", lib=root, extra=extra)
        assert binary is not None
        rc = run_command([str(binary), *(args or [])], cwd=cwd, env=env).returncode
        rejected = rc != trap_rc
    except BehaviorError:
        rejected = True
    require(rejected, f"{tag}: guard fault still exited {trap_rc}")
    fault(tag)


def expect_lib_fault(relative: str, tag: str, source_root: Path, module_rel: str,
                     old: str, new: str, *, extra: list[str] | None = None,
                     occurrence: int = 0,
                     args: list[str] | None = None, env: dict | None = None,
                     cwd: Path | None = None, check_mc: bool = False) -> None:
    root = mutated_lib_root(source_root, module_rel, old, new, tag, occurrence=occurrence)
    try:
        _, binary = compile_fixture(relative, f"fault-{tag}", lib=root, extra=extra)
        assert binary is not None
        if check_mc:
            proc, counts = run_mc(binary, args, env, cwd)
        else:
            proc = run_command([str(binary), *(args or [])], cwd=cwd, env=env)
            counts = None
        rejected = proc.returncode != 0 or (counts is not None and counts[2] != 0)
    except BehaviorError:
        rejected = True
    require(rejected, f"{tag}: fault was accepted")
    fault(tag)


def clif_function_blocks(text: str) -> dict[str, str]:
    blocks: dict[str, str] = {}
    name: str | None = None
    lines: list[str] = []
    for line in text.splitlines():
        if line.startswith("function "):
            name = line.split()[1].split("(", 1)[0]
            lines = [line]
        elif name is not None:
            lines.append(line)
            if line == "}":
                blocks[name] = "\n".join(lines)
                name = None
                lines = []
    return blocks


def clif_direct_call_counts(
    text: str,
    targets: tuple[str, ...],
    function: str | None = None,
) -> dict[str, int]:
    blocks = clif_function_blocks(text)
    selected = blocks if function is None else {function: blocks[function]}
    counts = {target: 0 for target in targets}
    for body in selected.values():
        fnmap: dict[str, str] = {}
        for match in re.finditer(r"(?m)^\s*(fn\d+)\s*=\s*%([^\s]+)\s+sig", body):
            fnmap[match.group(1)] = match.group(2)
        for match in re.finditer(r"(?m)^\s*(?:v\d+\s*=\s*)?call\s+(fn\d+)\(", body):
            target = fnmap.get(match.group(1))
            if target in counts:
                counts[target] += 1
    return counts


def expect_positive_mutation_fault(
    relative: str,
    tag: str,
    source_root: Path,
    module_rel: str,
    old: str,
    new: str,
) -> None:
    root = mutated_lib_root(source_root, module_rel, old, new, tag)
    try:
        _, binary = compile_fixture(relative, f"fault-{tag}", lib=root)
        assert binary is not None
        rejected = run_command([str(binary)]).returncode != 0
    except BehaviorError:
        rejected = True
    require(rejected, f"{tag}: positive fixture accepted mutated API")
    fault(tag)


def valgrind_rejects(binary: Path, label: str) -> None:
    valgrind = shutil.which("valgrind")
    require(valgrind is not None, f"{label}: valgrind is required")
    log = SCRATCH / ("vg-reject-" + re.sub(r"[^A-Za-z0-9_.-]", "_", label) + ".log")
    proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99",
        f"--log-file={log}", str(binary),
    ])
    text = log.read_bytes() if log.is_file() else b""
    rejected = (
        proc.returncode != 0
        or b"ERROR SUMMARY: 0 errors" not in text
        or re.search(rb"Invalid (read|write|free)", text) is not None
    )
    require(rejected, f"{label}: Valgrind accepted the mutated drop path")


def clean_env(**values: str) -> dict[str, str]:
    return dict(values)


def bytes_env(values: dict[bytes, bytes]) -> dict[bytes, bytes]:
    return dict(values)


# ---------------------------------------------------------------------------
# s1: strings base semantics (G1-G10)
# ---------------------------------------------------------------------------


def suite_s1() -> None:
    for name in ("lit_bad_80", "lit_bad_overlong", "lit_bad_surrogate", "lit_bad_trunc"):
        expect_compile_error(f"s1/{name}.talma", f"s1-{name}", "ill-formed UTF-8")
    expect_run("s1/lit_utf8.talma", "s1-lit-utf8", stdout=b"2 195 169 \n")
    expect_run("s1/layout.talma", "s1-layout", stdout=b"1 0 11 0 3 195 169 65 \n")
    expect_run("s1/idx_ok.talma", "s1-idx-ok")
    for name in ("oob_len", "oob_len5", "oob_neg1", "oob_neg100"):
        expect_run(f"s1/{name}.talma", f"s1-{name}", rc=136)
    expect_mc("s1/copy_empty.talma", "s1-copy-empty", (1, 1, 0, None))
    expect_run("s1/copy_valid.talma", "s1-copy-valid")
    expect_run("s1/copy_neg.talma", "s1-copy-neg", rc=136)
    expect_run("s1/copy_big.talma", "s1-copy-big", rc=136)
    _, drop3 = compile_fixture("s1/drop3.talma", "s1-drop3")
    assert drop3 is not None
    proc, counts = run_mc(drop3)
    require(proc.returncode == 0 and counts[:3] == (1, 1, 0), f"s1-drop3: {proc.returncode} {counts}")
    valgrind_clean(drop3, "s1-drop3")
    positive("s1-drop3")
    expect_run("s1/poison.talma", "s1-poison")
    expect_run("s1/share_balanced.talma", "s1-share-balanced")
    expect_run("s1/share_fault.talma", "s1-share-fault", rc=135)
    fault("s1-sharing-dec-below-zero")
    expect_mc("s1/flat_25.talma", "s1-flat-25", (25, 25, 0, None))
    expect_run("s1/wc_field.talma", "s1-wc-field")
    expect_run("s1/wc_field_nosupply.talma", "s1-wc-field-nosupply")
    g9_ref = expect_mc("s1/g9_transmute.talma", "s1-g9-transmute", (2, 2, 0, None))
    expect_mc("s1/w_field.talma", "s1-w-field", (2, 2, 0, None))
    expect_mc("s1/w_field_fault.talma", "s1-w-field-fault", (2, 2, 0, None))

    # Compiler-source fault arms: mutate a current source copy, rebuild the
    # fault compiler, and require the induced fault to change the checked behavior.
    def mutant(tag: str, relative: str, old: str, new: str) -> Path:
        return fault_compiler(relative, old, new, tag)

    # G1 literal validation: removing utf8Valid accepts an ill-formed literal.
    g1 = mutant("g1", "lib/cmp/prelude.talma", "(icmpEq (utf8Valid p len) 0)", "(icmpEq 0 1)")
    proc = compile_proc("s1/lit_bad_80.talma", compiler=g1)
    require(proc.returncode == 0 and proc.stdout, "s1-g1 fault did not accept 0x80 literal")
    fault("s1-G1-literal-validation")

    # G2 layout: size bias changes the observed layout output.
    g2 = mutant("g2", "lib/cmp/bytes.talma", "(iadd len 8) (iadd base 8)", "(iadd len 7) (iadd base 8)")
    _, g2bin = compile_fixture("s1/layout.talma", "s1-g2-fault", compiler=g2)
    assert g2bin is not None
    proc = run_command([str(g2bin)])
    require(not (proc.returncode == 0 and proc.stdout == b"1 0 11 0 3 195 169 65 \n"), "s1-g2 fault output unchanged")
    fault("s1-G2-layout-size")

    # G3 checked indexing: removing the bounds compare accepts an OOB read.
    g3 = mutant("g3", "lib/cmp/bytes.talma", "(iand (icmpGe i 0) (icmpLt i (loadI64 s)))", "1")
    _, g3bin = compile_fixture("s1/oob_len.talma", "s1-g3-fault", compiler=g3)
    assert g3bin is not None
    require(run_command([str(g3bin)]).returncode != 136, "s1-g3 fault still trapped 136")
    fault("s1-G3-bounds")

    # G4 copy length bounds: dropping the negative-length arm accepts -1.
    g4 = mutant("g4", "lib/cmp/bytes.talma", "(ior (icmpLt len 0) (icmpGt len 4294967287))", "(icmpGt len 4294967287)")
    _, g4bin = compile_fixture("s1/copy_neg.talma", "s1-g4-fault", compiler=g4)
    assert g4bin is not None
    require(run_command([str(g4bin)]).returncode != 136, "s1-g4 fault still trapped 136")
    fault("s1-G4-copy-bounds")

    # G5 drop poison: removing the tail poison makes the native poison read fail.
    g5 = mutant("g5", "lib/cmp/bytes.talma", "(talmaStrPoisonTail (isub p 16) aligned (iadd 24 len))", "0")
    _, g5bin = compile_fixture("s1/poison.talma", "s1-g5-fault", compiler=g5)
    assert g5bin is not None
    require(run_command([str(g5bin)]).returncode != 0, "s1-g5 fault still read 0xAA")
    fault("s1-G5-drop-poison")

    # G7 allocation flatness: weakening borrow analysis leaks live allocations.
    g7 = mutant("g7", "lib/cmp/borrow.talma",
                "(paramEscapesFixArgsBorrow args n 0 np nl sigs)",
                "(paramEscapesFixArgsAny args n 0 np nl sigs)")
    _, g7bin = compile_fixture("s1/flat_25.talma", "s1-g7-fault", compiler=g7)
    assert g7bin is not None
    proc, counts = run_mc(g7bin)
    require(counts[2] > 0, f"s1-g7 fault stayed flat: {counts}")
    fault("s1-G7-borrow-leak")

    # G8 prelude injection: disabling injection makes wc_field fail to compile.
    g8 = mutant("g8", "src/compiler.talma", "(injectStrPrelude formsP0)", "formsP0")
    proc = compile_proc("s1/wc_field.talma", compiler=g8)
    require(proc.returncode != 0 and b"unknown function" in proc.stderr,
            "s1-g8 fault did not fail with unknown function")
    fault("s1-G8-prelude-injection")

    # G9 transmute exclusion: dropping the tagDataType guard changes g9 output.
    g9 = mutant("g9", "lib/cmp/reuse.talma", "(icmpEq (tagOf pty) (tagDataType))", "1")
    _, g9bin = compile_fixture("s1/g9_transmute.talma", "s1-g9-fault", compiler=g9)
    assert g9bin is not None
    proc = run_command([str(g9bin)])
    ref = run_command([str(g9_ref)])
    require(proc.returncode != 0 or proc.stdout != ref.stdout, "s1-g9 fault output unchanged")
    fault("s1-G9-transmute")

    # G10 String field drop: weakening isHeapTypeName leaks the string cell.
    g10 = mutant("g10", "lib/cmp/names.talma",
                 "(sliceEqCstr tp tl (addrOf tyI8Name))",
                 "(ior (sliceEqCstr tp tl (addrOf tyStringName)) (sliceEqCstr tp tl (addrOf tyI8Name)))")
    _, g10bin = compile_fixture("s1/w_field_fault.talma", "s1-g10-fault", compiler=g10)
    assert g10bin is not None
    proc, counts = run_mc(g10bin)
    require(counts[2] == 1, f"s1-g10 fault counts={counts}, expected LIVE 1")
    fault("s1-G10-string-field")


# ---------------------------------------------------------------------------
# s4: strings formatting (W1-W9)
# ---------------------------------------------------------------------------


def suite_s4() -> None:
    expect_run("s4/w1_scalar.talma", "s4-w1")
    expect_run("s4/w2_int.talma", "s4-w2")
    expect_run("s4/w3_nontrap.talma", "s4-w3-nontrap")
    for name in ("w3_trap_capneg", "w3_trap_atneg", "w3_trap_atgtcap", "w3_trap_intcap",
                 "w3_trap_s_capneg", "w3_trap_s_atneg", "w3_trap_s_atgtcap", "w3_trap_scalarcap"):
        expect_run(f"s4/{name}.talma", f"s4-{name}", rc=136)
    # w4_bjq splices the shared JSON escape library (pre-cleanup S3LIB), which
    # is already the legacy fixture tests/fixtures/legacy/json_escape.talma.
    spliced = SCRATCH / "s4-w4-bjq.talma"
    spliced.write_bytes(b"(trusted)\n" + JSON_LIB.read_bytes() + b"\n" + fixture("s4/w4_bjq.talma").read_bytes())
    _, w4bin = compile_source(spliced, "s4-w4-bjq", link=True)
    assert w4bin is not None
    require(run_command([str(w4bin)]).returncode == 0, "s4-w4-bjq failed")
    positive("s4-w4-bjq")
    for name in ("w6_format_only", "w6_int_only", "w6_both"):
        expect_run(f"s4/{name}.talma", f"s4-{name}")
    expect_mc("s4/w8_format_pure.talma", "s4-w8-pure", (0, 0, 0, 0))
    conv = expect_mc("s4/w8_conv.talma", "s4-w8-conv", (1, 1, 0, None))
    for name in ("w1_scalar", "w2_int", "w3_nontrap", "w8_conv"):
        _, binary = compile_fixture(f"s4/{name}.talma", f"s4-vg-{name}")
        assert binary is not None
        valgrind_clean(binary, f"s4-{name}")

    # W5 format/build equality against the C peer and raw control (bounded size).
    format_ops = STRINGS_BENCH / "format_ops" / "format_ops.talma"
    format_raw = STRINGS_BENCH / "format_ops_raw.talma"
    build_fmt = STRINGS_BENCH / "build_fmt" / "build_fmt_s4.talma"
    format_ops_c = STRINGS_BENCH / "format_ops" / "format_ops.c"
    build_fmt_c = STRINGS_BENCH / "build_fmt" / "build_fmt.c"
    _, fo_bin = compile_source(format_ops, "s4-w5-format-ops", link=True)
    _, for_bin = compile_source(format_raw, "s4-w5-format-raw", link=True)
    _, bf_bin = compile_source(build_fmt, "s4-w5-build-fmt", link=True)
    assert fo_bin is not None and for_bin is not None and bf_bin is not None
    fo_c = SCRATCH / "s4-w5-format-ops-c"
    bf_c = SCRATCH / "s4-w5-build-fmt-c"
    require_ok(run_command(["gcc", "-O2", "-o", str(fo_c), str(format_ops_c)]), "gcc format_ops")
    require_ok(run_command(["gcc", "-O2", "-o", str(bf_c), str(build_fmt_c)]), "gcc build_fmt")
    fo_out = run_command([str(fo_bin)])
    for_out = run_command([str(for_bin)])
    fo_c_out = run_command([str(fo_c), "200000"])
    require(fo_out.returncode == 0 and for_out.returncode == 0 and fo_c_out.returncode == 0, "s4-w5 format run failed")
    require(fo_out.stdout == for_out.stdout == fo_c_out.stdout, "s4-w5 format_ops output mismatch")
    bf_out = run_command([str(bf_bin)])
    bf_c_out = run_command([str(bf_c), "200000"])
    require(bf_out.returncode == 0 and bf_c_out.returncode == 0, "s4-w5 build_fmt run failed")
    require(bf_out.stdout == bf_c_out.stdout, "s4-w5 build_fmt output mismatch")
    positive("s4-w5-output-equality")
    proc, counts = run_mc(fo_bin)
    require(proc.returncode == 0 and counts == (2, 2, 0, 14400128), f"s4-w5 format_ops MFLB={counts}")
    proc, counts = run_mc(bf_bin)
    require(proc.returncode == 0 and counts == (2, 2, 0, 9600128), f"s4-w5 build_fmt MFLB={counts}")
    positive("s4-w5-interposer")

    # W1 scalar-validity fault.
    w1 = fault_compiler("lib/cmp/bytes.talma",
                        "(let len (talmaUtf8ScalarLen sc) (if (icmpEq len 0) 0",
                        "(let len (talmaUtf8ScalarLen sc) (if (icmpEq len 1) 0", "w1")
    _, w1bin = compile_fixture("s4/w1_scalar.talma", "s4-w1-fault", compiler=w1)
    assert w1bin is not None
    require(run_command([str(w1bin)]).returncode != 0, "s4-W1 fault still passed")
    fault("s4-W1-scalar-validity")

    # W3 capacity-guard fault.
    w3 = fault_compiler("lib/cmp/bytes.talma",
                        "(icmpLt (isub cap at) need) (exit 136)",
                        "(icmpLt 100 need) (exit 136)", "w3")
    _, w3bin = compile_fixture("s4/w3_trap_intcap.talma", "s4-w3-fault", compiler=w3)
    assert w3bin is not None
    require(run_command([str(w3bin)]).returncode != 136, "s4-W3 fault still trapped 136")
    fault("s4-W3-capacity-guard")

    # W4 lone-high library fault spliced with the shared JSON library.
    json_mut = SCRATCH / "s4-w4-json-fault.talma"
    data = JSON_LIB.read_bytes()
    changed = data.replace(b"(if (iand (icmpGe hi 55296) (icmpLe hi 56319))", b"(if 0", 1)
    require(changed != data, "s4-W4 mutation matched no source text")
    json_mut.write_bytes(b"(trusted)\n" + changed + b"\n" + fixture("s4/w4_bjq.talma").read_bytes())
    _, w4fbin = compile_source(json_mut, "s4-w4-fault", link=True)
    assert w4fbin is not None
    require(run_command([str(w4fbin)]).returncode != 0, "s4-W4 fault still passed")
    fault("s4-W4-lone-high")

    # W6 injection-disabled compiler fault.
    w6 = fault_compiler("src/compiler.talma",
                        "(if (icmpEq usesFmt 1) (injectFmtPrelude formsUF) formsUF)",
                        "(if (icmpEq usesFmt 1) formsUF formsUF)", "w6")
    proc = compile_proc("s4/w6_format_only.talma", compiler=w6)
    if proc.returncode == 0:
        require(proc.stdout != compile_proc("s4/w6_format_only.talma").stdout, "s4-W6 fault output unchanged")
    fault("s4-W6-prelude-injection")

    # W8 allocation injection fault.
    w8 = fault_compiler("lib/cmp/bytes.talma",
                        "(let _ (talmaUtf8Encode sc (iadd out at)) (iadd at len))",
                        "(let _ (malloc 8) (let _ (talmaUtf8Encode sc (iadd out at)) (iadd at len)))", "w8")
    _, w8bin = compile_fixture("s4/w8_format_pure.talma", "s4-w8-fault", compiler=w8)
    assert w8bin is not None
    proc, counts = run_mc(w8bin)
    require(counts[0] > 0 or counts[2] > 0, f"s4-W8 fault ran flat: {counts}")
    fault("s4-W8-malloc-injection")


# ---------------------------------------------------------------------------
# m2: root main contract and std/args
# ---------------------------------------------------------------------------


def suite_m2() -> None:
    for name in ("valid_main_twoarg", "valid_main_names"):
        expect_run(f"m2/{name}.talma", f"m2-{name}")
    # valid_main_zero has the same sha256 as tests/fixtures/modules/prec_single_exit.talma.
    expect_run("modules/prec_single_exit.talma", "m2-valid-main-zero")
    no_main_clif, _ = compile_fixture("m2/valid_main_no_main.talma", "m2-no-main", link=False)
    require(b"function %main(" not in no_main_clif.read_bytes(), "m2 no-main emitted %main")
    positive("m2-valid-main-no-main")
    for name in ("arity1", "arity3", "argc_i64", "argv_i64", "swapped", "ret_i64", "ret_noreturn", "generic"):
        expect_compile_error(f"m2/err_main_sig/{name}.talma", f"m2-sig-{name}", "invalid root main signature")
    expect_compile_error("m2/err_main_nondefn.talma", "m2-nondefn", "root main name is reserved")
    args_api_bin = expect_mc("m2/args_api.talma", "m2-args-api", (0, 0, 0, None))
    valgrind_clean(args_api_bin, "m2-args-api")
    long_arg = "x" * 1024
    _, aw_bin = compile_fixture("m2/args_width/main.talma", "m2-args-width")
    assert aw_bin is not None
    aw_args = ["A", "", long_arg, "\udcff"]
    proc = run_command([str(aw_bin), *aw_args])
    require(proc.returncode == 0, f"m2 args_width rc={proc.returncode}")
    positive("m2-args-width")
    valgrind_clean(aw_bin, "m2-args-width", args=aw_args)

    expect_lib_fault("m2/args_api.talma", "m2-args-bounds", STDLIB, "std/args.talma",
                     "(if (ior (icmpLt index 0) (icmpGe index argc))", "(if 1")
    expect_lib_fault("m2/args_api.talma", "m2-args-capacity", STDLIB, "std/args.talma",
                     "(if (icmpGt len cap)", "(if 0)")
    # Wrong-signature rejection fire-on-fault: accept-all validator.
    accept = fault_compiler("lib/cmp/loader.talma",
                            "(iand (mlMainParamsOk (formItem form 2))",
                            "(iand 1", "m2-acceptall")
    proc = compile_proc("m2/err_main_sig/arity1.talma", compiler=accept)
    require(proc.returncode == 0, "m2 main-validator fault did not accept arity1")
    fault("m2-main-validator-accept-all")


# ---------------------------------------------------------------------------
# m3: std/bytes and std/path
# ---------------------------------------------------------------------------


def suite_m3() -> None:
    bytes_bin = expect_mc("m3/bytes_api.talma", "m3-bytes", (15, 15, 0, None))
    valgrind_clean(bytes_bin, "m3-bytes")
    path_bin = expect_mc("m3/path_api.talma", "m3-path", (0, 0, 0, None))
    valgrind_clean(path_bin, "m3-path")
    expect_lib_fault("m3/bytes_api.talma", "m3-bytes-copy", STDLIB, "std/bytes.talma",
                     "(storeI8 (iand (stringByte s i) 255) (iadd out i))",
                     "(storeI8 0 (iadd out i))")
    expect_lib_fault("m3/path_api.talma", "m3-path-nul", STDLIB, "std/path.talma",
                     "(if (icmpEq (memchr p 0 n) 0) 0 1)", "(if 1 0 1)")


# ---------------------------------------------------------------------------
# m4: std/sys and std/io
# ---------------------------------------------------------------------------


def suite_m4() -> None:
    sys_bin = expect_mc("m4/sys_constants.talma", "m4-sys", (0, 0, 0, None))
    valgrind_clean(sys_bin, "m4-sys")
    streams_bin = expect_mc("m4/io_streams.talma", "m4-streams", (0, 0, 0, None),
                            input_data=b"abcdef")
    _, binary = compile_fixture("m4/io_streams.talma", "m4-streams-exact")
    assert binary is not None
    proc = run_command([str(binary)], input_data=b"abcdef")
    require(proc.returncode == 0 and proc.stdout == b"out-ok-2" and proc.stderr == b"err-ok",
            f"m4 io_streams streams differ: {proc.returncode} {proc.stdout!r} {proc.stderr!r}")
    positive("m4-io-streams-exact")
    valgrind_clean(binary, "m4-streams", input_data=b"abcdef")

    work = SCRATCH / "m4-work"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    _, files_bin = compile_fixture("m4/io_files.talma", "m4-files")
    assert files_bin is not None
    target = work / "m4_target"
    missing = work / "m4_missing"
    nu = work / "m4_nu_\udcff"
    nu.write_bytes(b"NU")
    proc = run_command([str(files_bin), str(target), str(missing), str(nu)], cwd=work)
    require(proc.returncode == 0, f"m4 io_files rc={proc.returncode}")
    require(oct(target.stat().st_mode & 0o777) == "0o644", "m4 io_files mode not 644")
    positive("m4-io-files")
    valgrind_clean(files_bin, "m4-files", args=[str(target), str(missing), str(nu)], cwd=work)

    perm_file = work / "m4_perm"
    perm_file.write_bytes(b"x")
    perm_file.chmod(0o444)
    _, perm_bin = compile_fixture("m4/io_perm.talma", "m4-perm")
    assert perm_bin is not None
    if os.geteuid() != 0:
        proc = run_command([str(perm_bin), str(perm_file)])
        require(proc.returncode == 0, f"m4 io_perm rc={proc.returncode}")
        positive("m4-io-perm")
        valgrind_clean(perm_bin, "m4-io-perm", args=[str(perm_file)])
    else:
        positive("m4-io-perm-root-skip")

    _, modes_bin = compile_fixture("m4/io_write_modes.talma", "m4-write-modes")
    assert modes_bin is not None
    proc = run_command([str(modes_bin), str(work / "m4_wm"), "ok"], cwd=work)
    require(proc.returncode == 0, f"m4 io_write_modes rc={proc.returncode}")
    positive("m4-io-write-modes")
    valgrind_clean(modes_bin, "m4-io-write-modes", args=[str(work / "m4_wm_vg"), "ok"], cwd=work)

    loop_file = work / "m4_loop"
    loop_miss = work / "m4_loop_miss"
    loop_bin = expect_mc("m4/io_fdloop.talma", "m4-io-fdloop", (0, 0, 0, None),
                         args=[str(loop_file), str(loop_miss)], cwd=work)
    valgrind_clean(loop_bin, "m4-io-fdloop", args=[str(loop_file), str(loop_miss)], cwd=work)

    expect_lib_fault("m4/sys_constants.talma", "m4-sys-errno", STDLIB, "std/sys.talma",
                     "(defn errnoIntr () i64 4)", "(defn errnoIntr () i64 5)")
    expect_lib_fault("m4/io_files.talma", "m4-io-open-nul", STDLIB, "std/io.talma",
                     "(if (icmpEq (ioPathScanNul path len 0) 1)", "(if 0)",
                     args=[str(work / "m4_f_target"), str(work / "m4_f_missing"), str(nu)], cwd=work)


# ---------------------------------------------------------------------------
# m5: std/env
# ---------------------------------------------------------------------------


def suite_m5() -> None:
    env = bytes_env({
        b"TALMA_M5_VAL": b"value",
        b"TALMA_M5_EMPTY": b"",
        b"TALMA_M5_LONG": b"x" * 2048,
        b"TALMA_M5_NU": b"\xff\x80A",
    })
    env_bin = expect_mc("m5/env_api.talma", "m5-env", (0, 0, 0, None), env=env)
    valgrind_clean(env_bin, "m5-env", env=env)
    expect_lib_fault("m5/env_api.talma", "m5-env-capacity", STDLIB, "std/env.talma",
                     "(if (icmpGt vlen cap)", "(if (icmpGe vlen cap)", env=env)
    expect_lib_fault("m5/env_api.talma", "m5-env-nul", STDLIB, "std/env.talma",
                     "(if (icmpEq (envHasNul name nameLen 0) 1)", "(if 0)", env=env)


# ---------------------------------------------------------------------------
# m6: std/stat
# ---------------------------------------------------------------------------


def suite_m6() -> None:
    work = SCRATCH / "m6-work"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    (work / "file.txt").write_bytes(b"A" * 100)
    (work / "empty.txt").write_bytes(b"")
    (work / "large.bin").write_bytes(b"B" * 1048576)
    (work / "dir").mkdir()
    (work / "link").symlink_to("file.txt")
    (work / "dirlink").symlink_to("dir")
    (work / "dangling").symlink_to("no_such_target")
    nu = work / "m6_nu_\udcff"
    nu.write_bytes(b"NONUTF8")
    paths = [
        work / "file.txt", work / "empty.txt", work / "large.bin", work / "dir",
        work / "link", work / "dirlink", work / "dangling", work / "missing",
        work / "file.txt" / "child", nu,
    ]
    args = [str(p) for p in paths]
    stat_bin = expect_mc("m6/stat_api.talma", "m6-stat", (30, 30, 0, None), args=args, cwd=work)
    valgrind_clean(stat_bin, "m6-stat", args=args, cwd=work)
    # statPathInto/lstatPathInto path: observed malloc, free, live, bytes = (0, 0, 0, 0).
    into_bin = expect_mc("m6/stat_into_api.talma", "m6-stat-into", (0, 0, 0, 0), args=args, cwd=work)
    valgrind_clean(into_bin, "m6-stat-into", args=args, cwd=work)

    closed = work / "closed"
    closed.mkdir()
    (closed / "inner").write_bytes(b"x")
    closed.chmod(0o000)
    _, perm_bin = compile_fixture("m6/stat_perm.talma", "m6-stat-perm")
    assert perm_bin is not None
    try:
        if os.geteuid() != 0:
            proc = run_command([str(perm_bin), str(closed / "inner")], cwd=work)
            require(proc.returncode == 0, f"m6 stat_perm rc={proc.returncode}")
            positive("m6-stat-perm")
            valgrind_clean(perm_bin, "m6-stat-perm", args=[str(closed / "inner")], cwd=work)
        else:
            positive("m6-stat-perm-root-skip")
    finally:
        closed.chmod(0o700)

    expect_lib_fault("m6/stat_api.talma", "m6-stat-size", STDLIB, "std/stat.talma",
                     "(loadI64 (iadd (addrOf statStructScratch) 48))",
                     "(loadI64 (iadd (addrOf statStructScratch) 56))", args=args, cwd=work)
    expect_lib_fault("m6/stat_api.talma", "m6-stat-nul", STDLIB, "std/stat.talma",
                     "(if (icmpEq (statHasNul path len 0) 1)", "(if 0)", args=args, cwd=work)
    expect_lib_fault("m6/stat_into_api.talma", "m6-stat-into-error-slot", STDLIB, "std/stat.talma",
                     "(storeI64 -1 out)", "(storeI64 -2 out)", args=args, cwd=work)
    expect_lib_fault("m6/stat_into_api.talma", "m6-stat-into-size-offset", STDLIB, "std/stat.talma",
                     "(storeI64 (loadI64 (iadd (addrOf statStructScratch) 48)) (iadd out 8))",
                     "(storeI64 (loadI64 (iadd (addrOf statStructScratch) 56)) (iadd out 8))",
                     args=args, cwd=work)
    expect_lib_fault("m6/stat_into_api.talma", "m6-stat-into-lstat-follow", STDLIB, "std/stat.talma",
                     "(defn lstatPathInto ((path ptr) (len i64) (out ptr)) i64\n  (statPathIntoGo path len 0 out))",
                     "(defn lstatPathInto ((path ptr) (len i64) (out ptr)) i64\n  (statPathIntoGo path len 1 out))",
                     args=args, cwd=work)


# ---------------------------------------------------------------------------
# m7: std/dir
# ---------------------------------------------------------------------------


def suite_m7() -> None:
    work = SCRATCH / "m7-work"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    (work / "empty").mkdir()
    (work / "main" / "sub").mkdir(parents=True)
    (work / "main" / "alpha").write_bytes(b"a")
    (work / "main" / "beta").write_bytes(b"b")
    (work / "main" / "link").symlink_to("alpha")
    (work / "main" / ("m7_nu_\udcff")).write_bytes(b"n")
    (work / "sub").mkdir()
    (work / "sub" / "nested.txt").write_bytes(b"nested")
    (work / "longdir").mkdir()
    (work / "longdir" / ("a" * 255)).write_bytes(b"L")
    (work / "closed").mkdir()
    (work / "closed" / "inner").write_bytes(b"x")
    (work / "file.txt").write_bytes(b"f")
    (work / "one").mkdir()
    (work / "one" / "only").write_bytes(b"o")
    api_args = [str(work / p) for p in ("main", "empty", "sub", "longdir", "file.txt", "missing")]
    raw_args = api_args + [str(work / "one"), "raw"]
    full_args = api_args + [str(work / "one"), "all"]
    loop_args = [str(work / p) for p in ("main", "missing", "file.txt")]

    api_bin = expect_mc("m7/dir_api.talma", "m7-dir-api", (10, 10, 0, None), args=api_args, cwd=work)
    valgrind_clean(api_bin, "m7-dir-api", args=api_args, cwd=work)
    val_bin = expect_mc("m7/dir_validate.talma", "m7-dir-validate", (0, 0, 0, None), cwd=work)
    valgrind_clean(val_bin, "m7-dir-validate", cwd=work)
    loop_bin = expect_mc("m7/dir_fdloop.talma", "m7-dir-fdloop", (100, 100, 0, None), args=loop_args, cwd=work)
    valgrind_clean(loop_bin, "m7-dir-fdloop", args=loop_args, cwd=work)
    raw_bin = expect_mc("m7/dir_raw_api.talma", "m7-dir-raw-api", (0, 0, 0, 0), args=raw_args, cwd=work)
    valgrind_clean(raw_bin, "m7-dir-raw-api", args=raw_args, cwd=work)
    expect_run("m7/dir_raw_api.talma", "m7-dir-raw-parity", args=full_args, cwd=work)
    expect_run("m7/dir_err.talma", "m7-dir-err-plain", args=[str(work / "main"), "plain"], cwd=work)
    _, err_bin = compile_fixture("m7/dir_err.talma", "m7-dir-err-err")
    assert err_bin is not None
    err_env = os.environ.copy()
    err_env["LD_PRELOAD"] = str(build_rerr())
    err_env["TALMA_RERR"] = "1"
    proc = run_command([str(err_bin), str(work / "main"), "err"], cwd=work, env=err_env)
    match = re.search(rb"RERR (\d+)", proc.stderr)
    require(proc.returncode == 0 and match is not None and int(match.group(1)) > 0,
            f"m7 dir_err err mode failed: rc={proc.returncode} stderr={proc.stderr[-80:]!r}")
    positive("m7-dir-err-err")

    closed = work / "closed"
    closed.chmod(0o000)
    _, perm_bin = compile_fixture("m7/dir_perm.talma", "m7-dir-perm")
    assert perm_bin is not None
    try:
        if os.geteuid() != 0:
            proc, counts = run_mc(perm_bin, [str(closed)], cwd=work)
            require(proc.returncode == 0 and counts == (0, 0, 0, 0), f"m7 dir_perm {proc.returncode} {counts}")
            positive("m7-dir-perm")
            valgrind_clean(perm_bin, "m7-dir-perm", args=[str(closed)], cwd=work)
        else:
            positive("m7-dir-perm-root-skip")
    finally:
        closed.chmod(0o700)

    # dir.talma fault: treat the directory end sentinel as an error.
    expect_lib_fault("m7/dir_api.talma", "m7-dir-api-fault", STDLIB, "std/dir.talma",
                     "(if (icmpEq (loadI32 (__errno_location)) 0)", "(if 0",
                     args=api_args, cwd=work)
    # Raw path fault arms: reclen offset, type offset, end sentinel, handle cap.
    expect_lib_fault("m7/dir_raw_api.talma", "m7-dir-raw-offset-fault", STDLIB, "std/dirraw.talma",
                     "(loadI32 (iadd de 16))", "(loadI32 (iadd de 17))",
                     args=raw_args, cwd=work)
    expect_lib_fault("m7/dir_raw_api.talma", "m7-dir-raw-type-fault", STDLIB, "std/dirraw.talma",
                     "(let dt (iand (loadI8 (iadd de 18)) 255)",
                     "(let dt (iand (loadI8 (iadd de 19)) 255)",
                     args=raw_args, cwd=work)
    expect_lib_fault("m7/dir_raw_api.talma", "m7-dir-raw-end-fault", STDLIB, "std/dirraw.talma",
                     "(if (icmpEq r 0)\n              -1\n              (let _ (storeI32 (ishl r 16) (iadd base 4))",
                     "(if (icmpEq r 0)\n              -2\n              (let _ (storeI32 (ishl r 16) (iadd base 4))",
                     args=raw_args, cwd=work)
    expect_lib_fault("m7/dir_raw_api.talma", "m7-dir-raw-handle-fault", STDLIB, "std/dirraw.talma",
                     "(defn dirRawFindFree ((i i64)) i64\n  (if (icmpGe i 17)",
                     "(defn dirRawFindFree ((i i64)) i64\n  (if (icmpGe i 16)",
                     args=raw_args, cwd=work)


# ---------------------------------------------------------------------------
# m8: talma_build.sh driver
# ---------------------------------------------------------------------------


def suite_m8() -> None:
    app = fixture("m8/app/main.talma")
    lib = FIX / "m8" / "lib"
    work = SCRATCH / "m8-work"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    env = os.environ.copy()
    env["TALMA_COMPILER"] = str(COMPILER)
    out = work / "app"
    proc = run_command(["bash", str(ROOT / "talma_build.sh"), str(app), "-I", str(lib), "-o", str(out)], env=env)
    require(proc.returncode == 0 and not proc.stdout and not proc.stderr,
            f"m8 app build failed rc={proc.returncode}: {proc.stderr[:160]!r}")
    app_run = work / "app_run"
    app_run.mkdir()
    run = run_command([str(out)], cwd=app_run)
    require(run.returncode == 0 and run.stdout == b"m8 app ok\n",
            f"m8 app program failed: rc={run.returncode} stdout={run.stdout!r}")
    positive("m8-app-driver")

    order = fixture("m8/order_app/main.talma")
    order_run = work / "order_run"
    order_run.mkdir()
    first = work / "order_a"
    proc = run_command(["bash", str(ROOT / "talma_build.sh"), str(order),
                        "-I", str(FIX / "m8" / "inc_a"), "-I", str(FIX / "m8" / "inc_b"), "-o", str(first)], env=env)
    require(proc.returncode == 0, f"m8 order_app build failed: {proc.stderr[:160]!r}")
    require(run_command([str(first)], cwd=order_run).returncode == 0, "m8 order_app inc_a-first program failed")
    second = work / "order_b"
    proc = run_command(["bash", str(ROOT / "talma_build.sh"), str(order),
                        "-I", str(FIX / "m8" / "inc_b"), "-I", str(FIX / "m8" / "inc_a"), "-o", str(second)], env=env)
    require(proc.returncode == 0, f"m8 order_app reverse build failed: {proc.stderr[:160]!r}")
    require(run_command([str(second)], cwd=order_run).returncode != 0, "m8 order_app inc_b-first program unexpectedly exited 0")
    positive("m8-order-app-include-order")

    for name in ("fail_missing", "fail_syntax", "fail_undefined", "fail_link"):
        proc = run_command(["bash", str(ROOT / "talma_build.sh"), str(fixture(f"m8/{name}.talma")),
                            "-o", str(work / f"fail_{name}")], env=env)
        require(proc.returncode == 1 and not proc.stdout, f"m8 {name} driver rc={proc.returncode}")
        positive(f"m8-{name}")

    # Driver fault: ignore compile failure.
    driver_fault = SCRATCH / "m8-fault-build.sh"
    data = (ROOT / "talma_build.sh").read_text(encoding="utf-8")
    changed = data.replace('if [ "$COMPILE_RC" -ne 0 ]; then', 'if [ "$COMPILE_RC" -eq 0 ]; then', 1)
    require(changed != data, "m8 driver mutation matched no source text")
    driver_fault.write_text(changed, encoding="utf-8")
    driver_fault.chmod(0o755)
    proc = run_command(["bash", str(driver_fault), str(fixture("m8/fail_missing.talma")),
                        "-o", str(work / "fault_missing")], env=env)
    require(not (proc.returncode == 1 and b"compile stage failed" in proc.stderr),
            "m8 driver fault still produced the compile-failure contract")
    fault("m8-driver-ignore-compile")


def expect_platform_fault(relative: str, tag: str, module_rel: str, old: str, new: str, *,
                          args: list[str] | None = None, env: dict | None = None,
                          cwd: Path | None = None, check_mc: bool = False) -> None:
    root = mutated_lib_root(PLATFORM, module_rel, old, new, tag)
    try:
        _, binary = compile_fixture(relative, f"fault-{tag}",
                                    extra=["-I", str(root), "-I", str(TARGET)])
        assert binary is not None
        if check_mc:
            proc, counts = run_mc(binary, args, env, cwd)
            rejected = proc.returncode != 0 or counts[2] != 0
        else:
            proc = run_command([str(binary), *(args or [])], cwd=cwd, env=env)
            rejected = proc.returncode != 0
    except BehaviorError:
        rejected = True
    require(rejected, f"{tag}: fault was accepted")
    fault(tag)


# ---------------------------------------------------------------------------
# c1: collections option/result/error
# ---------------------------------------------------------------------------


def suite_c1() -> None:
    for name in ("use_option", "use_result", "use_error", "option_result_error", "boundary_nested"):
        expect_run(f"c1/{name}.talma", f"c1-{name}")
    str_bin = expect_mc("c1/string_payload.talma", "c1-string-payload", (None, None, 0, None))
    proc, counts = run_mc(str_bin)
    require(counts[0] == counts[1] and counts[0] > 0, f"c1 string_payload counts={counts}")
    positive("c1-string-payload-alloc")
    valgrind_clean(str_bin, "c1-string-payload")
    expect_compile_error("c1/fail_collision.talma", "c1-fail-collision",
                         "import name collides with local or earlier import: Option")
    expect_compile_error("c1/fail_missing.talma", "c1-fail-missing", "module not found")
    proc = compile_proc("c1/fail_missing.talma")
    require(b"std/noSuchModule" in proc.stderr, "c1 fail_missing lacks module name")
    expect_lib_fault("c1/option_result_error.talma", "c1-option-ctor", COLLECTIONS, "std/option.talma",
                     "(Some (v A))", "(Sum (v A))")
    expect_lib_fault("c1/option_result_error.talma", "c1-result-ctor", COLLECTIONS, "std/result.talma",
                     "(Ok (v A))", "(Good (v A))")


# ---------------------------------------------------------------------------
# c2: collections buffer / UTF-8
# ---------------------------------------------------------------------------


def suite_c2() -> None:
    traps = [
        "trap_append_neg", "trap_append_nullsrc", "trap_append_overflow", "trap_append_overflow2",
        "trap_byte_hi", "trap_byte_neg", "trap_cap_big", "trap_cap_neg", "trap_push_maxlen",
        "trap_push_val_hi", "trap_push_val_neg", "trap_set_idx_hi", "trap_set_idx_neg",
        "trap_set_val_hi", "trap_set_val_neg",
    ]
    for name in ("use_buffer", "positive", "boundary", "loop", "utf8_invalid", "utf8_noalloc", "utf8_valid_big"):
        expect_run(f"c2/{name}.talma", f"c2-{name}")
    for name in traps:
        expect_run(f"c2/{name}.talma", f"c2-{name}", rc=136)
    for name in ("positive", "boundary"):
        _, binary = compile_fixture(f"c2/{name}.talma", f"c2-mc-{name}")
        assert binary is not None
        proc, counts = run_mc(binary)
        require(proc.returncode == 0 and counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0,
                f"c2 {name} MFLB={counts}")
        positive(f"c2-{name}-interposer")
        valgrind_clean(binary, f"c2-{name}")

    # Guard removal: trap_byte_hi no longer traps 136.
    guard = mutated_lib_root(COLLECTIONS, "std/buffer.talma",
                             "(icmpGe i (mkBufferLen b))", "(icmpGt i (mkBufferLen b))", "c2-guard")
    try:
        _, gbin = compile_fixture("c2/trap_byte_hi.talma", "c2-guard-fault", lib=guard)
        assert gbin is not None
        rejected = run_command([str(gbin)]).returncode != 136
    except BehaviorError:
        rejected = True
    require(rejected, "c2-guard fault still trapped 136")
    fault("c2-buffer-guard")

    # Free removal: loop leaks live allocations.
    free_root = mutated_lib_root(COLLECTIONS, "std/buffer.talma",
                                 "(bufFreeData (mkBufferData b))",
                                 "(let _ (mkBufferData b) 0)", "c2-free")
    try:
        _, fbin = compile_fixture("c2/loop.talma", "c2-free-fault", lib=free_root)
        assert fbin is not None
        proc, counts = run_mc(fbin)
        rejected = proc.returncode != 0 or counts[2] > 0
    except BehaviorError:
        rejected = True
    require(rejected, "c2-free fault stayed flat")
    fault("c2-buffer-free")


# ---------------------------------------------------------------------------
# c3: collections array
# ---------------------------------------------------------------------------


def suite_c3() -> None:
    for name in ("use_array", "positive", "boundary", "loop", "arr_rebuild"):
        expect_run(f"c3/{name}.talma", f"c3-{name}")
    for name in ("trap_cap_big", "trap_cap_neg", "trap_get_idx_hi", "trap_get_idx_neg",
                 "trap_push_maxlen", "trap_set_idx_hi", "trap_set_idx_neg"):
        expect_run(f"c3/{name}.talma", f"c3-{name}", rc=136)
    _, binary = compile_fixture("c3/positive.talma", "c3-mc")
    assert binary is not None
    proc, counts = run_mc(binary)
    require(proc.returncode == 0 and counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0,
            f"c3 positive MFLB={counts}")
    positive("c3-positive-interposer")
    valgrind_clean(binary, "c3-positive")
    guard = mutated_lib_root(COLLECTIONS, "std/array.talma",
                             "(icmpGe i (mkArrayLen a))", "(icmpGt i (mkArrayLen a))", "c3-guard")
    try:
        _, gbin = compile_fixture("c3/trap_get_idx_hi.talma", "c3-guard-fault", lib=guard)
        assert gbin is not None
        rejected = run_command([str(gbin)]).returncode != 136
    except BehaviorError:
        rejected = True
    require(rejected, "c3-guard fault still trapped 136")
    fault("c3-array-guard")
    expect_lib_fault("c3/loop.talma", "c3-array-free", COLLECTIONS, "std/array.talma",
                     "(arrFreeData (mkArrayData a))", "(let _ (mkArrayData a) 0)",
                     check_mc=True)


# ---------------------------------------------------------------------------
# borrow-rc: borrow-style mutator APIs and non-escaping RC evidence
# ---------------------------------------------------------------------------


def suite_borrow_rc() -> None:
    expect_run("borrow-rc/positive.talma", "borrow-rc-positive")
    for name in (
        "trap_buf_idx_neg", "trap_buf_idx_hi", "trap_buf_val_neg",
        "trap_buf_val_hi", "trap_arr_idx_neg", "trap_arr_idx_hi",
        "trap_alias_buf_set_guard", "trap_alias_arr_set_guard",
    ):
        expect_run(f"borrow-rc/{name}.talma", f"borrow-rc-{name}", rc=136)

    # Guard-weakening fault arms for the two new APIs.
    expect_lib_guard_fault(
        "borrow-rc/trap_buf_idx_hi.talma", "borrow-rc-buf-put-guard",
        COLLECTIONS, "std/buffer.talma",
        "(defn bufPutByte ((b Buffer) (i i64) (v i64)) i64\n"
        "  (if (ior (icmpLt i 0) (icmpGe i (mkBufferLen b)))",
        "(defn bufPutByte ((b Buffer) (i i64) (v i64)) i64\n"
        "  (if (ior (icmpLt i 0) (icmpGt i (mkBufferLen b)))",
        trap_rc=136,
    )
    expect_lib_guard_fault(
        "borrow-rc/trap_arr_idx_hi.talma", "borrow-rc-arr-put-guard",
        COLLECTIONS, "std/array.talma",
        "(defn arrPut ((a Array) (i i64) (v i64)) i64\n"
        "  (if (ior (icmpLt i 0) (icmpGe i (mkArrayLen a)))",
        "(defn arrPut ((a Array) (i i64) (v i64)) i64\n"
        "  (if (ior (icmpLt i 0) (icmpGt i (mkArrayLen a)))",
        trap_rc=136,
    )

    # Success-return mutation arms: the positive fixture must reject 1.
    expect_positive_mutation_fault(
        "borrow-rc/positive.talma", "borrow-rc-buf-put-return",
        COLLECTIONS, "std/buffer.talma",
        "(defn bufPutByte ((b Buffer) (i i64) (v i64)) i64\n"
        "  (if (ior (icmpLt i 0) (icmpGe i (mkBufferLen b)))\n"
        "      (exit 136)\n"
        "      (if (ior (icmpLt v 0) (icmpGt v 255))\n"
        "          (exit 136)\n"
        "          (let _ (storeI8 v (iadd (mkBufferData b) i))\n"
        "            0))))",
        "(defn bufPutByte ((b Buffer) (i i64) (v i64)) i64\n"
        "  (if (ior (icmpLt i 0) (icmpGe i (mkBufferLen b)))\n"
        "      (exit 136)\n"
        "      (if (ior (icmpLt v 0) (icmpGt v 255))\n"
        "          (exit 136)\n"
        "          (let _ (storeI8 v (iadd (mkBufferData b) i))\n"
        "            1))))",
    )
    expect_positive_mutation_fault(
        "borrow-rc/positive.talma", "borrow-rc-arr-put-return",
        COLLECTIONS, "std/array.talma",
        "(defn arrPut ((a Array) (i i64) (v i64)) i64\n"
        "  (if (ior (icmpLt i 0) (icmpGe i (mkArrayLen a)))\n"
        "      (exit 136)\n"
        "      (let _ (storeI64 v (iadd (mkArrayData a) (imul i 8)))\n"
        "        0)))",
        "(defn arrPut ((a Array) (i i64) (v i64)) i64\n"
        "  (if (ior (icmpLt i 0) (icmpGe i (mkArrayLen a)))\n"
        "      (exit 136)\n"
        "      (let _ (storeI64 v (iadd (mkArrayData a) (imul i 8)))\n"
        "        1)))",
    )

    # Non-escaping borrowed handles: no per-call IncRc/RcGuard in the
    # calling functions and byte-identical CLIF across two compiles.
    clif_a, bin_a = compile_fixture("borrow-rc/non_escaping.talma", "borrow-rc-nonesc-a")
    clif_b, _ = compile_fixture("borrow-rc/non_escaping.talma", "borrow-rc-nonesc-b", link=False)
    assert bin_a is not None
    require(clif_a.read_bytes() == clif_b.read_bytes(), "borrow-rc-nonesc: two compiles differ")
    proc = run_command([str(bin_a)])
    require(proc.returncode == 0, f"borrow-rc-nonesc: rc={proc.returncode}")
    text = clif_a.read_text(encoding="utf-8")
    blocks = clif_function_blocks(text)
    calling = [
        name for name in blocks
        if name == "%main" or name.endswith("$$putOneB") or name.endswith("$$putOneA")
    ]
    require(len(calling) == 3, f"borrow-rc-nonesc: calling functions missing: {sorted(blocks)[-5:]}")
    for name in calling:
        counts = clif_direct_call_counts(text, ("talmaIncRc", "talmaRcGuard"), name)
        require(sum(counts.values()) == 0, f"borrow-rc-nonesc: {name} RC calls {counts}")
    positive("borrow-rc-nonesc-clif")

    # Alias-returning control: no per-call IncRc/RcGuard calls on the alias
    # callers, and the no-idiom source balances under the interposer and Valgrind.
    alias_clif, alias_bin = compile_fixture("borrow-rc/alias_control.talma", "borrow-rc-alias")
    assert alias_bin is not None
    proc = run_command([str(alias_bin)])
    require(proc.returncode == 0, f"borrow-rc-alias: rc={proc.returncode}")
    alias_text = alias_clif.read_text(encoding="utf-8")
    main_counts = clif_direct_call_counts(alias_text, ("talmaIncRc", "talmaRcGuard"), "%main")
    require(sum(main_counts.values()) == 0, f"borrow-rc-alias: unexpected RC calls, got {main_counts}")
    proc_mc, alias_counts = run_mc(alias_bin)
    require(proc_mc.returncode == 0, f"borrow-rc-alias: interposer rc={proc_mc.returncode}")
    require(alias_counts[0] == alias_counts[1] and alias_counts[2] == 0 and alias_counts[0] > 0,
            f"borrow-rc-alias: MFLB={alias_counts}")
    positive("borrow-rc-alias-control-clif")
    valgrind_clean(alias_bin, "borrow-rc-alias-control")
    positive("borrow-rc-alias-control-valgrind")

    # Arbitrary-name alias-returning chain: function returning its parameter,
    # wrapper returning another alias-returning call, fresh-return control,
    # non-escaping borrowed-handle control, and mixed escaping-return control.
    chain_clif, chain_bin = compile_fixture("borrow-rc/alias_chain.talma", "borrow-rc-chain")
    assert chain_bin is not None
    chain_proc, chain_counts = run_mc(chain_bin)
    require(chain_proc.returncode == 0, f"borrow-rc-chain: rc={chain_proc.returncode}")
    require(chain_counts[0] == chain_counts[1] and chain_counts[2] == 0 and chain_counts[0] > 0,
            f"borrow-rc-chain: MFLB={chain_counts}")
    positive("borrow-rc-chain-interposer")
    valgrind_clean(chain_bin, "borrow-rc-chain")
    positive("borrow-rc-chain-valgrind")
    chain_text = chain_clif.read_text(encoding="utf-8")
    chain_blocks = clif_function_blocks(chain_text)
    borrowed = [
        name for name in chain_blocks
        if name.endswith("$$squib") or name.endswith("$$nobble")
    ]
    require(len(borrowed) == 2,
            f"borrow-rc-chain: non-escaping functions missing: {sorted(chain_blocks)[-5:]}")
    for name in borrowed:
        counts = clif_direct_call_counts(chain_text, ("talmaIncRc", "talmaRcGuard"), name)
        require(sum(counts.values()) == 0, f"borrow-rc-chain: {name} RC calls {counts}")
    positive("borrow-rc-chain-nonesc-clif")

    # Nested alias-returning calls resolve to one named root; conditionals with
    # distinct handle arms fall back to owned-return semantics and both branches
    # balance with source-owned drops.
    shapes_clif, shapes_bin = compile_fixture("borrow-rc/alias_shapes.talma", "borrow-rc-shapes")
    assert shapes_bin is not None
    shapes_proc, shapes_counts = run_mc(shapes_bin)
    require(shapes_proc.returncode == 0, f"borrow-rc-shapes: rc={shapes_proc.returncode}")
    require(shapes_counts[0] == shapes_counts[1] and shapes_counts[2] == 0
            and shapes_counts[0] > 0,
            f"borrow-rc-shapes: MFLB={shapes_counts}")
    positive("borrow-rc-alias-shapes-interposer")
    valgrind_clean(shapes_bin, "borrow-rc-shapes")
    positive("borrow-rc-alias-shapes-valgrind")

    # TSwitch (match) bindings and alias-returning call arguments, including
    # explicit bufFree variants and a single-root non-owning alias control.
    for name, tag in (
        ("alias_switch_bind", "borrow-rc-switch-bind"),
        ("alias_switch_call", "borrow-rc-switch-call"),
        ("alias_switch_bind_free", "borrow-rc-switch-bind-free"),
        ("alias_switch_call_free", "borrow-rc-switch-call-free"),
    ):
        _, switch_bin = compile_fixture(f"borrow-rc/{name}.talma", tag)
        assert switch_bin is not None
        switch_proc, switch_counts = run_mc(switch_bin)
        require(switch_proc.returncode == 0, f"{tag}: rc={switch_proc.returncode}")
        require(switch_counts[0] == switch_counts[1] and switch_counts[2] == 0
                and switch_counts[0] > 0,
                f"{tag}: MFLB={switch_counts}")
        positive(f"{tag}-interposer")
        valgrind_clean(switch_bin, tag)
        positive(f"{tag}-valgrind")

    root_clif, root_bin = compile_fixture("borrow-rc/alias_switch_root.talma",
                                          "borrow-rc-switch-root")
    assert root_bin is not None
    root_proc, root_counts = run_mc(root_bin)
    require(root_proc.returncode == 0, f"borrow-rc-switch-root: rc={root_proc.returncode}")
    require(root_counts[0] == root_counts[1] and root_counts[2] == 0
            and root_counts[0] > 0,
            f"borrow-rc-switch-root: MFLB={root_counts}")
    root_text = root_clif.read_text(encoding="utf-8")
    root_calls = clif_direct_call_counts(root_text, ("talmaIncRc", "talmaRcGuard"), "%main")
    require(sum(root_calls.values()) == 0,
            f"borrow-rc-switch-root: unexpected RC calls {root_calls}")
    positive("borrow-rc-switch-root-interposer")
    valgrind_clean(root_bin, "borrow-rc-switch-root")
    positive("borrow-rc-switch-root-valgrind")

    # Conditional fallback with a TLet expression in an arm: compile must
    # succeed with balanced ownership and no shared-subterm crash.
    for name, tag in (
        ("alias_letif_bind", "borrow-rc-letif-bind"),
        ("alias_letif_call", "borrow-rc-letif-call"),
    ):
        _, letif_bin = compile_fixture(f"borrow-rc/{name}.talma", tag)
        assert letif_bin is not None
        letif_proc, letif_counts = run_mc(letif_bin)
        require(letif_proc.returncode == 0, f"{tag}: rc={letif_proc.returncode}")
        require(letif_counts[0] == letif_counts[1] and letif_counts[2] == 0
                and letif_counts[0] > 0,
                f"{tag}: MFLB={letif_counts}")
        positive(f"{tag}-interposer")
        valgrind_clean(letif_bin, tag)
        positive(f"{tag}-valgrind")

    # Mixed handle/fresh conditional bindings: handle and fresh arms selected,
    # TLet arm, and TSwitch mixed arms.
    for name, tag in (
        ("alias_mixed_handle", "borrow-rc-mixed-handle"),
        ("alias_mixed_fresh", "borrow-rc-mixed-fresh"),
        ("alias_mixed_letif", "borrow-rc-mixed-letif"),
        ("alias_mixed_switch", "borrow-rc-mixed-switch"),
        ("alias_mixed_switch_fresh", "borrow-rc-mixed-switch-fresh"),
    ):
        _, mixed_bin = compile_fixture(f"borrow-rc/{name}.talma", tag)
        assert mixed_bin is not None
        mixed_proc, mixed_counts = run_mc(mixed_bin)
        require(mixed_proc.returncode == 0, f"{tag}: rc={mixed_proc.returncode}")
        require(mixed_counts[0] == mixed_counts[1] and mixed_counts[2] == 0
                and mixed_counts[0] > 0,
                f"{tag}: MFLB={mixed_counts}")
        positive(f"{tag}-interposer")
        valgrind_clean(mixed_bin, tag)
        positive(f"{tag}-valgrind")

    # Escaping and returned handles keep ownership and single-free behavior.
    for name, tag in (
        ("escape_new", "borrow-rc-escape-new"),
        ("escape_alias", "borrow-rc-escape-alias"),
    ):
        _, binary = compile_fixture(f"borrow-rc/{name}.talma", tag)
        assert binary is not None
        proc, counts = run_mc(binary)
        require(proc.returncode == 0, f"{tag}: rc={proc.returncode}")
        require(counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0,
                f"{tag}: MFLB={counts}")
        positive(f"{tag}-interposer")
        valgrind_clean(binary, tag)
        positive(f"{tag}-valgrind")

    # Repeated mutator calls allocate nothing extra; allocation counts are
    # identical for 1 and 64 loop iterations, and free returns to live 0.
    _, reuse_bin = compile_fixture("borrow-rc/reuse.talma", "borrow-rc-reuse")
    assert reuse_bin is not None
    p1, c1 = run_mc(reuse_bin, args=["1"])
    p2, c2 = run_mc(reuse_bin, args=["64"])
    require(p1.returncode == 0 and p2.returncode == 0,
            f"borrow-rc-reuse: rc1={p1.returncode} rc64={p2.returncode}")
    require(c1 == c2, f"borrow-rc-reuse: allocation counts differ 1={c1} 64={c2}")
    require(c1[0] == c1[1] and c1[2] == 0 and c1[0] > 0, f"borrow-rc-reuse: MFLB={c1}")
    positive("borrow-rc-reuse-interposer")

    # Match/switch scrutinee dead-arm ownership rule: child positive fixtures.
    for name, tag in (
        ("match_drop_returned", "borrow-rc-match-drop-returned"),
        ("match_drop_statpath", "borrow-rc-match-drop-statpath"),
    ):
        _, match_bin = compile_fixture(f"borrow-rc/{name}.talma", tag)
        assert match_bin is not None
        match_proc, match_counts = run_mc(match_bin)
        require(match_proc.returncode == 0, f"{tag}: rc={match_proc.returncode}")
        require(match_counts[0] == match_counts[1] and match_counts[2] == 0
                and match_counts[0] > 0,
                f"{tag}: MFLB={match_counts}")
        positive(f"{tag}-interposer")
        valgrind_clean(match_bin, tag)
        positive(f"{tag}-valgrind")

    # Unchanged collections: r4/fallible_stat stays balanced under interposer
    # and Valgrind.
    match_work = SCRATCH / "borrow-rc-match-work"
    if match_work.exists():
        shutil.rmtree(match_work)
    match_work.mkdir()
    _, unchanged_bin = compile_fixture("r4/fallible_stat.talma",
                                       "borrow-rc-fallible-unchanged")
    assert unchanged_bin is not None
    unchanged_proc, unchanged_counts = run_mc(unchanged_bin, cwd=match_work)
    require(unchanged_proc.returncode == 0
            and unchanged_counts[0] == unchanged_counts[1]
            and unchanged_counts[2] == 0 and unchanged_counts[0] > 0,
            f"borrow-rc-fallible-unchanged: MFLB={unchanged_counts}")
    positive("borrow-rc-fallible-unchanged-interposer")
    valgrind_clean(unchanged_bin, "borrow-rc-fallible-unchanged", cwd=match_work)
    positive("borrow-rc-fallible-unchanged-valgrind")

    # Committed collections are identity-free: the no-identity-binding
    # fallible_stat source must balance because the owned Stat scrutinee drops
    # on both dead arms.
    noident_work = SCRATCH / "borrow-rc-noident-work"
    if noident_work.exists():
        shutil.rmtree(noident_work)
    noident_work.mkdir()
    _, noident_bin = compile_fixture("r4/fallible_stat.talma",
                                     "borrow-rc-fallible-noident")
    assert noident_bin is not None
    noident_proc, noident_counts = run_mc(noident_bin, cwd=noident_work)
    require(noident_proc.returncode == 0
            and noident_counts[0] == noident_counts[1]
            and noident_counts[2] == 0 and noident_counts[0] > 0,
            f"borrow-rc-fallible-noident: MFLB={noident_counts}")
    positive("borrow-rc-fallible-noident-interposer")
    valgrind_clean(noident_bin, "borrow-rc-fallible-noident", cwd=noident_work)
    positive("borrow-rc-fallible-noident-valgrind")

    # Fire-on-fault: the materialized parent compiler from tier/borrow-alias-rule
    # leaks on the minimal match-drop fixture and on the committed
    # no-identity-binding fallible_stat source.
    match_parent_tree = SCRATCH / "borrow-rc-match-parent-tier"
    if match_parent_tree.exists():
        shutil.rmtree(match_parent_tree)
    match_parent_tree.mkdir()
    match_archive_path = SCRATCH / "borrow-rc-match-parent-tier.tar"
    match_archive_proc = run_command(
        ["git", "archive", "tier/borrow-alias-rule", "current", "assembler",
         "stdlib", "collections", "benchmarks/workloads"],
        cwd=ROOT,
    )
    require_ok(match_archive_proc, "borrow-rc-match-parent: git archive")
    match_archive_path.write_bytes(match_archive_proc.stdout)
    require_ok(run_command(["tar", "-xf", str(match_archive_path),
                            "-C", str(match_parent_tree)]),
               "borrow-rc-match-parent: extract")
    match_parent_obj = SCRATCH / "borrow-rc-match-parent-compiler.o"
    match_parent_compiler = SCRATCH / "borrow-rc-match-parent-compiler"
    require_ok(run_command([
        str(ASM), str(match_parent_tree / "current" / "frozen.clif"),
        str(match_parent_obj)
    ]), "borrow-rc-match-parent: assemble compiler")
    require_ok(run_command(["cc", "-o", str(match_parent_compiler),
                            str(match_parent_obj)]),
               "borrow-rc-match-parent: link compiler")
    _, parent_match_bin = compile_fixture(
        "borrow-rc/match_drop_returned.talma", "borrow-rc-match-parent-returned",
        compiler=match_parent_compiler, lib=match_parent_tree / "current" / "lib",
    )
    assert parent_match_bin is not None
    parent_match_proc, parent_match_counts = run_mc(parent_match_bin)
    require(parent_match_proc.returncode != 0
            or parent_match_counts[2] > 0
            or parent_match_counts[0] != parent_match_counts[1],
            f"borrow-rc-match-parent-leak: parent stayed balanced {parent_match_counts}")
    fault("borrow-rc-match-parent-leak")

    parent_noident_work = SCRATCH / "borrow-rc-parent-noident-work"
    if parent_noident_work.exists():
        shutil.rmtree(parent_noident_work)
    parent_noident_work.mkdir()
    stagea_tree = SCRATCH / "borrow-rc-stagea-tree"
    if stagea_tree.exists():
        shutil.rmtree(stagea_tree)
    stagea_tree.mkdir()
    stagea_archive = SCRATCH / "borrow-rc-stagea-tree.tar"
    stagea_proc = run_command(
        ["git", "archive", "tier/trusted-boundary-stage-a",
         "current", "assembler", "stdlib", "collections"],
        cwd=ROOT,
    )
    require_ok(stagea_proc, "borrow-rc-fallible-noident-parent: git archive stage a")
    stagea_archive.write_bytes(stagea_proc.stdout)
    require_ok(run_command(["tar", "-xf", str(stagea_archive),
                            "-C", str(stagea_tree)]),
               "borrow-rc-fallible-noident-parent: extract stage a")
    _, parent_noident_bin = compile_source(
        fixture("r4/fallible_stat.talma"), "borrow-rc-fallible-noident-parent",
        compiler=match_parent_compiler,
        include_roots=[
            stagea_tree / "current" / "lib",
            stagea_tree / "stdlib" / "lib",
            stagea_tree / "collections" / "lib",
        ],
        link=True,
    )
    assert parent_noident_bin is not None
    parent_noident_proc, parent_noident_counts = run_mc(parent_noident_bin,
                                                        cwd=parent_noident_work)
    require(parent_noident_proc.returncode != 0
            or parent_noident_counts[2] > 0
            or parent_noident_counts[0] != parent_noident_counts[1],
            f"borrow-rc-fallible-noident-parent-leak: parent stayed balanced "
            f"{parent_noident_counts}")
    fault("borrow-rc-fallible-noident-parent-leak")

    # Fire-on-fault: a scratch compiler mutant disabling the new match/switch
    # dead-arm descent leaks the minimal fixture and is rejected.
    dead_arm_mutant = fault_compiler_edits(
        [
            ("lib/cmp/rc.talma",
             "(defn letValEscapes ((val i64) (np i64) (nl i64) (sigs i64)) i64\n"
             "  (match val\n"
             "    ((TCall cnp cnl args n) (letValCallEscapes args n 0 np nl sigs))\n"
             "    (_ (paramEscapesFix val np nl sigs))))",
             "(defn letValEscapes ((val i64) (np i64) (nl i64) (sigs i64)) i64\n"
             "  (paramEscapesFix val np nl sigs))"),
        ],
        "borrow-rc-dead-arm-mutant",
    )
    try:
        _, dead_mutant_bin = compile_fixture(
            "borrow-rc/match_drop_returned.talma", "borrow-rc-dead-arm-mutant-bin",
            compiler=dead_arm_mutant,
        )
        assert dead_mutant_bin is not None
        dead_mutant_proc, dead_mutant_counts = run_mc(dead_mutant_bin)
        dead_mutant_rejected = (
            dead_mutant_proc.returncode != 0
            or dead_mutant_counts[2] > 0
            or dead_mutant_counts[0] != dead_mutant_counts[1]
        )
    except BehaviorError:
        dead_mutant_rejected = True
    require(dead_mutant_rejected,
            "borrow-rc-dead-arm-mutant: old leak accepted")
    fault("borrow-rc-dead-arm-mutant")

    # Fire-on-fault: the materialized parent compiler from tier/checked-bulk-api
    # still leaks on the no-idiom escape_alias fixture.
    parent_tree = SCRATCH / "borrow-rc-parent-tier"
    if parent_tree.exists():
        shutil.rmtree(parent_tree)
    parent_tree.mkdir()
    archive_path = SCRATCH / "borrow-rc-parent-tier.tar"
    archive_proc = run_command(
        ["git", "archive", "tier/checked-bulk-api", "current", "assembler",
         "stdlib", "collections", "benchmarks/workloads"],
        cwd=ROOT,
    )
    require_ok(archive_proc, "borrow-rc-parent: git archive")
    archive_path.write_bytes(archive_proc.stdout)
    require_ok(run_command(["tar", "-xf", str(archive_path), "-C", str(parent_tree)]),
               "borrow-rc-parent: extract")
    parent_obj = SCRATCH / "borrow-rc-parent-compiler.o"
    parent_compiler = SCRATCH / "borrow-rc-parent-compiler"
    require_ok(run_command([
        str(ASM), str(parent_tree / "current" / "frozen.clif"), str(parent_obj)
    ]), "borrow-rc-parent: assemble compiler")
    require_ok(run_command(["cc", "-o", str(parent_compiler), str(parent_obj)]),
               "borrow-rc-parent: link compiler")
    parent_clif, parent_bin = compile_fixture(
        "borrow-rc/escape_alias.talma", "borrow-rc-parent-escape",
        compiler=parent_compiler, lib=parent_tree / "current" / "lib",
    )
    assert parent_bin is not None
    parent_proc, parent_counts = run_mc(parent_bin)
    parent_rejected = parent_proc.returncode != 0 or parent_counts[2] > 0
    require(parent_rejected,
            f"borrow-rc-parent-old-leak: parent compiler stayed balanced {parent_counts}")
    fault("borrow-rc-parent-old-leak")

    # Fire-on-fault: a scratch compiler mutant that disables the return-alias
    # escape exemption is rejected by the no-idiom ownership fixture.
    rule_mutant = fault_compiler_edits(
        [
            ("lib/cmp/borrow.talma",
             "(if (icmpEq (defnNeedsAliasRule (defnEntryBody de) params retTracked) 1)\n"
             "                              (storeI64 1 activePtr)\n"
             "                              0)",
             "(if (icmpEq (defnNeedsAliasRule (defnEntryBody de) params retTracked) 1)\n"
             "                              (storeI64 0 activePtr)\n"
             "                              0)"),
        ],
        "borrow-rc-alias-rule-mutant",
    )
    try:
        _, mutant_bin = compile_fixture(
            "borrow-rc/escape_alias.talma", "borrow-rc-mutant-escape",
            compiler=rule_mutant,
        )
        assert mutant_bin is not None
        mutant_proc, mutant_counts = run_mc(mutant_bin)
        mutant_rejected = (
            mutant_proc.returncode != 0
            or mutant_counts[2] > 0
            or mutant_counts[0] != mutant_counts[1]
        )
    except BehaviorError:
        mutant_rejected = True
    require(mutant_rejected, "borrow-rc-alias-rule-mutant: old leak accepted")
    fault("borrow-rc-alias-rule-mutant")

    # Fire-on-fault: disabling nested alias-root recursion or conditional
    # fallback ownership is rejected by the alias_shapes ownership fixture.
    shape_mutants = (
        (
            "borrow-rc-alias-nested-mutant",
            "lib/cmp/rc.talma",
             "    ((TCall cnp cnl args n) (aliasCallSourceRootGo cnp cnl args n borrows))\n"
             "    ((TTailCall cnp cnl args n) (aliasCallSourceRootGo cnp cnl args n borrows))\n"
             "    (_ 0)))\n"
             "\n"
             "(defn aliasSourceRootCases",
             "    ((TCall cnp cnl args n) 0)\n"
             "    ((TTailCall cnp cnl args n) (aliasCallSourceRootGo cnp cnl args n borrows))\n"
             "    (_ 0)))\n"
             "\n"
             "(defn aliasSourceRootCases"),
        (
            "borrow-rc-alias-fallback-mutant",
            "lib/cmp/rc.talma",
             "(if (icmpEq (aliasSourceRoot a borrows) 0)",
             "(if (icmpEq 0 1)"),
    )
    for tag, relative, old, new in shape_mutants:
        shape_mutant = fault_compiler_edits([(relative, old, new)], tag)
        try:
            _, shape_bin = compile_fixture(
                "borrow-rc/alias_shapes.talma", f"{tag}-bin", compiler=shape_mutant,
            )
            assert shape_bin is not None
            shape_proc, shape_counts = run_mc(shape_bin)
            shape_rejected = (
                shape_proc.returncode != 0
                or shape_counts[2] > 0
                or shape_counts[0] != shape_counts[1]
            )
            if not shape_rejected:
                valgrind = shutil.which("valgrind")
                require(valgrind is not None, f"{tag}: valgrind is required")
                vg_proc = run_command([
                    valgrind, "--leak-check=full", "--error-exitcode=99", "--quiet",
                    str(shape_bin),
                ])
                shape_rejected = vg_proc.returncode != 0
        except BehaviorError:
            shape_rejected = True
        require(shape_rejected, f"{tag}: alias-shape ownership regression accepted")
        fault(tag)

    # Fire-on-fault: disabling TSwitch root resolution makes the same-root alias
    # call fall back to an owning increment; disabling the TSwitch fallback arm
    # leaves the distinct-arm match unbalanced.
    switch_root_old = (
        "    ((TSwitch scr cases ncases def)\n"
        "      (let r (aliasSourceRoot def borrows)\n"
        "        (if (icmpEq r 0)\n"
        "            0\n"
        "            (aliasSourceRootCases cases ncases 0 r borrows))))"
    )
    switch_root_mutant = fault_compiler_edits(
        [("lib/cmp/rc.talma", switch_root_old, "    ((TSwitch _ _ _ _) 0)")],
        "borrow-rc-switch-root-mutant",
    )
    try:
        mut_clif, mut_bin = compile_fixture(
            "borrow-rc/alias_switch_root.talma", "borrow-rc-switch-root-mutant-bin",
            compiler=switch_root_mutant,
        )
        assert mut_bin is not None
        mut_proc, mut_counts = run_mc(mut_bin)
        mut_calls = clif_direct_call_counts(
            mut_clif.read_text(encoding="utf-8"), ("talmaIncRc", "talmaRcGuard"), "%main"
        )
        switch_root_rejected = (
            mut_proc.returncode != 0
            or mut_counts[2] > 0
            or mut_counts[0] != mut_counts[1]
            or sum(mut_calls.values()) != 0
        )
    except BehaviorError:
        switch_root_rejected = True
    require(switch_root_rejected, "borrow-rc-switch-root-mutant: root resolution regression accepted")
    fault("borrow-rc-switch-root-mutant")

    switch_fallback_old = (
        "                  (if (icmpEq (tagOf t) (tagTSwitch))\n"
        "                      (let scr (tSwitchScr t)\n"
        "                        (let cases (tSwitchCases t)\n"
        "                          (let ncases (tSwitchN t)\n"
        "                            (let def (tSwitchDef t)\n"
        "                              (let cRes (makeOwnedAliasCases cases ncases 0 (listNew 4) 0\n"
        "                                                              ty borrows aliasMode)\n"
        "                                (let cases2 (getField cRes 0)\n"
        "                                  (let changed (getField cRes 1)\n"
        "                                    (let def2 (makeOwnedAliasArg def ty borrows aliasMode)\n"
        "                                      (if (iand (icmpEq changed 0) (icmpEq def2 def))\n"
        "                                          t\n"
        "                                          (tSwitch scr cases2 ncases def2))))))))))\n"
        "                      (wrapRcIncTerm t))"
    )
    switch_fallback_mutant = fault_compiler_edits(
        [("lib/cmp/rc.talma", switch_fallback_old,
          "                  (if (icmpEq (tagOf t) (tagTSwitch))\n"
          "                      t\n"
          "                      (wrapRcIncTerm t))")],
        "borrow-rc-switch-fallback-mutant",
    )
    try:
        _, mut_bin = compile_fixture(
            "borrow-rc/alias_switch_bind.talma", "borrow-rc-switch-fallback-mutant-bin",
            compiler=switch_fallback_mutant,
        )
        assert mut_bin is not None
        mut_proc, mut_counts = run_mc(mut_bin)
        switch_fallback_rejected = (
            mut_proc.returncode != 0
            or mut_counts[2] > 0
            or mut_counts[0] != mut_counts[1]
        )
        if not switch_fallback_rejected:
            valgrind = shutil.which("valgrind")
            require(valgrind is not None, "borrow-rc-switch-fallback-mutant: valgrind is required")
            vg_proc = run_command([
                valgrind, "--leak-check=full", "--error-exitcode=99", "--quiet",
                str(mut_bin),
            ])
            switch_fallback_rejected = vg_proc.returncode != 0
    except BehaviorError:
        switch_fallback_rejected = True
    require(switch_fallback_rejected,
            "borrow-rc-switch-fallback-mutant: fallback regression accepted")
    fault("borrow-rc-switch-fallback-mutant")

    # Fire-on-fault: disabling the TIf owned-result rebuild leaves a mixed
    # handle/fresh conditional owning the selected handle without an increment.
    mixed_mutant = fault_compiler_edits(
        [("lib/cmp/rc.talma", "(tIf cond th2 el2)", "t")],
        "borrow-rc-mixed-fallback-mutant",
    )
    try:
        _, mut_bin = compile_fixture(
            "borrow-rc/alias_mixed_handle.talma", "borrow-rc-mixed-fallback-mutant-bin",
            compiler=mixed_mutant,
        )
        assert mut_bin is not None
        mut_proc, mut_counts = run_mc(mut_bin)
        mixed_rejected = (
            mut_proc.returncode != 0
            or mut_counts[2] > 0
            or mut_counts[0] != mut_counts[1]
        )
        if not mixed_rejected:
            valgrind = shutil.which("valgrind")
            require(valgrind is not None, "borrow-rc-mixed-fallback-mutant: valgrind is required")
            vg_proc = run_command([
                valgrind, "--leak-check=full", "--error-exitcode=99", "--quiet",
                str(mut_bin),
            ])
            mixed_rejected = vg_proc.returncode != 0
    except BehaviorError:
        mixed_rejected = True
    require(mixed_rejected, "borrow-rc-mixed-fallback-mutant: mixed fallback regression accepted")
    fault("borrow-rc-mixed-fallback-mutant")

    # Fire-on-fault: removing the keepTerm holds from both alias-body branches
    # reproduces the shared-subterm compiler crash on the TLet-arm fixture.
    keep_edits = []
    for marker in ("body", "body1"):
        call = f"(keepTerm newBody {marker})"
        old_branch = (
            "                                    (if (icmpEq (tagOf eff) (tagTLitInt))\n"
            f"                                        {call}\n"
            f"                                        (tLet (addrOf kwUnderscore) 1 eff {call})"
        )
        new_branch = (
            "                                    (if (icmpEq (tagOf eff) (tagTLitInt))\n"
            "                                        newBody\n"
            "                                        (tLet (addrOf kwUnderscore) 1 eff newBody)"
        )
        keep_edits.extend([
            ("lib/cmp/rc.talma", f"1 newVal0 {call}", "1 newVal0 newBody"),
            ("lib/cmp/rc.talma", old_branch, new_branch),
        ])
    keep_edits.append((
        "lib/cmp/rc.talma",
        "(defn substVarTerm ((t i64) (onp i64) (onl i64) (nnp i64) (nnl i64)) i64",
        "(defn substVarTerm ((t i64) (onp i64) (onl i64) (nnp i64) (nnl i64)) Term",
    ))
    keep_mutant = fault_compiler_edits(keep_edits, "borrow-rc-letif-keep-mutant")
    try:
        _, mut_bin = compile_fixture(
            "borrow-rc/alias_letif_bind.talma", "borrow-rc-letif-keep-mutant-bin",
            compiler=keep_mutant,
        )
        keep_rejected = mut_bin is None
    except BehaviorError:
        keep_rejected = True
    require(keep_rejected, "borrow-rc-letif-keep-mutant: shared-subterm crash not reproduced")
    fault("borrow-rc-letif-keep-mutant")

    # Fire-on-fault free removal and double-free drop/return arms.
    for module, old, new, tag in (
        ("std/buffer.talma",
         "(defn bufFree ((b Buffer)) i64\n  (bufFreeData (mkBufferData b)))",
         "(defn bufFree ((b Buffer)) i64\n  (let _ (mkBufferData b) 0))",
         "borrow-rc-buf-free-remove"),
        ("std/array.talma",
         "(defn arrFree ((a Array)) i64\n  (arrFreeData (mkArrayData a)))",
         "(defn arrFree ((a Array)) i64\n  (let _ (mkArrayData a) 0))",
         "borrow-rc-arr-free-remove"),
    ):
        root = mutated_lib_root(COLLECTIONS, module, old, new, tag)
        try:
            _, binary = compile_fixture("borrow-rc/escape_new.talma", f"fault-{tag}", lib=root)
            assert binary is not None
            proc, counts = run_mc(binary)
            rejected = proc.returncode != 0 or counts[2] > 0
        except BehaviorError:
            rejected = True
        require(rejected, f"{tag}: free removal stayed live 0")
        fault(tag)

    for module, old, new, tag in (
        ("std/buffer.talma",
         "(defn bufFree ((b Buffer)) i64\n  (bufFreeData (mkBufferData b)))",
         "(defn bufFree ((b Buffer)) i64\n"
         "  (let _ (bufFreeData (mkBufferData b))\n"
         "    (bufFreeData (mkBufferData b))))",
         "borrow-rc-buf-free-double"),
        ("std/array.talma",
         "(defn arrFree ((a Array)) i64\n  (arrFreeData (mkArrayData a)))",
         "(defn arrFree ((a Array)) i64\n"
         "  (let _ (arrFreeData (mkArrayData a))\n"
         "    (arrFreeData (mkArrayData a))))",
         "borrow-rc-arr-free-double"),
    ):
        root = mutated_lib_root(COLLECTIONS, module, old, new, tag)
        rejected = False
        try:
            _, binary = compile_fixture("borrow-rc/escape_new.talma", f"fault-{tag}", lib=root)
            assert binary is not None
            valgrind_rejects(binary, tag)
            rejected = True
        except BehaviorError:
            rejected = True
        require(rejected, f"{tag}: double-free drop path was accepted")
        fault(tag)



# ---------------------------------------------------------------------------
# checked-bulk: overflow-safe checked bulk/range Buffer APIs
# ---------------------------------------------------------------------------


def _clif_fn_map(body: str) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for match in re.finditer(r"(?m)^\s*(fn\d+)\s*=\s*%([^\s]+)\s+sig", body):
        mapping[match.group(1)] = match.group(2)
    return mapping


def _clif_block_graph(body: str) -> dict[str, list[str]]:
    blocks: dict[str, list[str]] = {}
    current: str | None = None
    for line in body.splitlines():
        if line.startswith("function "):
            continue
        match = re.match(r"^([A-Za-z0-9_.]+)(?:\(.*\))?:\s*$", line)
        if match:
            current = match.group(1)
            blocks[current] = []
            continue
        if current is not None:
            stripped = line.strip()
            if stripped and stripped != "}":
                blocks[current].append(stripped)
    return blocks


def _clif_call_targets(lines: list[str], fnmap: dict[str, str]) -> list[str]:
    targets: list[str] = []
    for line in lines:
        for match in re.finditer(r"(?:^|\s)(?:v\d+\s*=\s*)?call\s+(fn\d+)\(", line):
            target = fnmap.get(match.group(1))
            if target is not None:
                targets.append(target)
    return targets


def _clif_successors(lines: list[str]) -> list[str]:
    successors: list[str] = []
    for line in lines:
        match = re.search(r"brif\s+[^,\s]+,\s*([A-Za-z0-9_.]+),\s*([A-Za-z0-9_.]+)", line)
        if match:
            successors.extend([match.group(1), match.group(2)])
            continue
        match = re.search(r"jump\s+([A-Za-z0-9_.]+)", line)
        if match:
            successors.append(match.group(1))
    return successors


def _clif_brif_successors(lines: list[str]) -> tuple[str, str] | None:
    for line in lines:
        match = re.search(r"brif\s+[^,\s]+,\s*([A-Za-z0-9_.]+),\s*([A-Za-z0-9_.]+)", line)
        if match:
            return match.group(1), match.group(2)
    return None


def bulk_path_guard_counts(text: str, suffix: str, bulk_symbol: str) -> list[int]:
    candidates = [
        body for name, body in clif_function_blocks(text).items()
        if name.endswith(f"$${suffix}")
    ]
    require(len(candidates) == 1, f"{suffix}: expected one function, found {len(candidates)}")
    body = candidates[0]
    fnmap = _clif_fn_map(body)
    blocks = _clif_block_graph(body)
    bulk_blocks = [
        name for name, lines in blocks.items()
        if any(target.endswith(f"$${bulk_symbol}") or target == bulk_symbol
               for target in _clif_call_targets(lines, fnmap))
    ]
    require(bool(bulk_blocks),
            f"{suffix}: expected at least one {bulk_symbol} call block, found {len(bulk_blocks)}")
    bulk_set = set(bulk_blocks)
    exit_blocks = {
        name for name, lines in blocks.items()
        if any(target == "exit" for target in _clif_call_targets(lines, fnmap))
        and re.search(r"iconst\.i64\s+136\b", "\n".join(lines)) is not None
    }
    guard_continue: dict[str, str] = {}
    for name, lines in blocks.items():
        succ = _clif_brif_successors(lines)
        if succ is None:
            continue
        left, right = succ
        if left in exit_blocks and right not in exit_blocks:
            guard_continue[name] = right
        elif right in exit_blocks and left not in exit_blocks:
            guard_continue[name] = left
    paths: list[list[str]] = []

    def walk(name: str, path: list[str], seen: set[str]) -> None:
        if name in bulk_set:
            paths.append(path + [name])
            return
        if name in seen:
            return
        next_seen = seen | {name}
        for succ in _clif_successors(blocks[name]):
            if succ in blocks:
                walk(succ, path + [name], next_seen)

    entry = next(iter(blocks))
    walk(entry, [], set())
    require(bool(paths), f"{suffix}: no path from entry to {bulk_symbol} call block")
    return sorted(sum(1 for name in path[:-1] if name in guard_continue) for path in paths)


def guard_before_bulk_violation(text: str, suffix: str, min_guards: int,
                                *, bulk_symbol: str | None = None,
                                n_index: int = 4) -> str | None:
    candidates = [
        body for name, body in clif_function_blocks(text).items()
        if name.endswith(f"$${suffix}")
    ]
    if len(candidates) != 1:
        return f"expected one {suffix} function, found {len(candidates)}"
    body = candidates[0]
    fnmap = _clif_fn_map(body)
    blocks = _clif_block_graph(body)
    if not blocks:
        return f"{suffix}: no CLIF blocks"
    if bulk_symbol is None:
        bulk_symbol = "memcpy" if suffix == "bufSetRangeFrom" else "memcmp"
    bulk_blocks = [
        name for name, lines in blocks.items()
        if any(target.endswith(f"$${bulk_symbol}") or target == bulk_symbol
               for target in _clif_call_targets(lines, fnmap))
    ]
    if not bulk_blocks:
        return f"{suffix}: expected at least one {bulk_symbol} call block, found 0"
    bulk_set = set(bulk_blocks)
    exit_blocks = {
        name for name, lines in blocks.items()
        if any(target == "exit" for target in _clif_call_targets(lines, fnmap))
        and re.search(r"iconst\.i64\s+136\b", "\n".join(lines)) is not None
    }
    guard_continue: dict[str, str] = {}
    for name, lines in blocks.items():
        succ = _clif_brif_successors(lines)
        if succ is None:
            continue
        left, right = succ
        if left in exit_blocks and right not in exit_blocks:
            guard_continue[name] = right
        elif right in exit_blocks and left not in exit_blocks:
            guard_continue[name] = left
    # Parameter name for n is the fifth parameter of the checked function.
    params_match = re.search(r"(?m)^(block0)\(([^)]*)\):", body)
    if params_match is None:
        return f"{suffix}: missing entry block parameters"
    params = [item.split(":", 1)[0].strip() for item in params_match.group(2).split(",")]
    if len(params) <= n_index:
        return f"{suffix}: expected parameter {n_index}, got {len(params)}"
    nvar = params[n_index]
    return_only: set[str] = set()
    for name, lines in blocks.items():
        text_block = "\n".join(lines)
        if (re.search(r"(?m)^return\b", text_block) is not None
                and "brif " not in text_block and "jump " not in text_block
                and not any(bulk_symbol in target for target in _clif_call_targets(lines, fnmap))):
            return_only.add(name)
    zero_blocks: set[str] = set()
    for name, lines in blocks.items():
        text_block = "\n".join(lines)
        succ = _clif_brif_successors(lines)
        if succ is not None and (succ[0] in return_only or succ[1] in return_only):
            icmp_line = re.search(rf"icmp eq\s+{re.escape(nvar)}\b|icmp eq\s+\S+,\s*{re.escape(nvar)}\b", text_block)
            if icmp_line is not None and re.search(r"iconst\.i64\s+0\b", text_block) is not None:
                zero_blocks.add(name)

    def successors(name: str) -> list[str]:
        if name in bulk_set:
            return []
        return _clif_successors(blocks[name])

    paths: list[list[str]] = []

    def walk(name: str, path: list[str], seen: set[str]) -> None:
        if name in bulk_set:
            paths.append(path + [name])
            return
        if name in seen:
            return
        next_seen = seen | {name}
        for succ in successors(name):
            if succ in blocks:
                walk(succ, path + [name], next_seen)

    entry = next(iter(blocks))
    walk(entry, [], set())
    if not paths:
        return f"{suffix}: no path from entry to {bulk_symbol} call block"
    for path in paths:
        guard_count = sum(1 for name in path[:-1] if name in guard_continue)
        if guard_count < min_guards:
            return f"{suffix}: path {path} has {guard_count} guard brifs, expected {min_guards}"
        if not any(name in zero_blocks for name in path[:-1]):
            return f"{suffix}: path {path} has no zero-length return branch before bulk"
    return None


def object_has_relocation(obj: Path, symbols: tuple[str, ...], label: str) -> None:
    proc = run_command(["objdump", "-r", str(obj)])
    require(proc.returncode == 0, f"{label}: objdump -r failed")
    text = proc.stdout.decode("utf-8", "replace")
    for symbol in symbols:
        require(
            re.search(rf"(?<![A-Za-z0-9_]){re.escape(symbol)}(?![A-Za-z0-9_])", text) is not None,
            f"{label}: relocation for {symbol} missing",
        )


def suite_checked_bulk() -> None:
    # Positive behavior and canaries.
    expect_run("checked-bulk/positive_set.talma", "checked-bulk-positive-set")
    expect_run("checked-bulk/positive_eq.talma", "checked-bulk-positive-eq")

    # All trap fixtures must exit 136.
    trap_names = sorted(path.stem for path in (FIX / "checked-bulk").glob("trap_*.talma"))
    require(len(trap_names) == 25, f"checked-bulk: expected 25 trap fixtures, got {len(trap_names)}")
    for name in trap_names:
        expect_run(f"checked-bulk/{name}.talma", f"checked-bulk-{name}", rc=136)

    # Repeat compile identity: positive fixture and safe json_filter CLIF.
    clif_a, _ = compile_fixture("checked-bulk/positive_set.talma", "checked-bulk-det-a", link=False)
    clif_b, _ = compile_fixture("checked-bulk/positive_set.talma", "checked-bulk-det-b", link=False)
    require(clif_a.read_bytes() == clif_b.read_bytes(), "checked-bulk: positive_set two compiles differ")
    safe_workload = ROOT / "benchmarks" / "workloads" / "json_filter" / "safe" / "json_filter.talma"
    safe_a, _ = compile_source(safe_workload, "checked-bulk-safe-a", link=False)
    safe_b, _ = compile_source(safe_workload, "checked-bulk-safe-b", link=False)
    require(safe_a.read_bytes() == safe_b.read_bytes(), "checked-bulk: safe json_filter two compiles differ")
    positive("checked-bulk-repeat-compile")

    # Guard-before-bulk CLIF block graph and object relocations.
    set_clif, set_obj = compile_fixture("checked-bulk/positive_set.talma", "checked-bulk-guard-set", link=False)
    eq_clif, eq_obj = compile_fixture("checked-bulk/positive_eq.talma", "checked-bulk-guard-eq", link=False)
    assert set_obj is not None and eq_obj is not None
    set_text = set_clif.read_text(encoding="utf-8")
    eq_text = eq_clif.read_text(encoding="utf-8")
    checked_set_guard_min = 7
    set_guard_counts = bulk_path_guard_counts(set_text, "bufSetRangeFrom", "memcpy")
    require(
        set_guard_counts == [checked_set_guard_min, checked_set_guard_min + 1],
        f"checked-bulk guard graph: positive bulk-path guard counts {set_guard_counts} != "
        f"[{checked_set_guard_min}, {checked_set_guard_min + 1}]",
    )
    err = guard_before_bulk_violation(set_text, "bufSetRangeFrom", checked_set_guard_min)
    require(err is None, f"checked-bulk guard graph: {err}")
    err = guard_before_bulk_violation(eq_text, "bufRangeEq", 3)
    require(err is None, f"checked-bulk guard graph: {err}")
    positive("checked-bulk-guard-before-bulk-clif")
    object_has_relocation(set_obj, ("memcpy", "exit"), "checked-bulk-set-reloc")
    object_has_relocation(eq_obj, ("memcmp", "exit"), "checked-bulk-eq-reloc")
    positive("checked-bulk-object-relocations")

    # Guard mutation arms: weaken each category and require the trap fixture
    # to stop exiting 136 (or fail to compile).
    buffer_mutations = [
        ("checked-bulk-set-neg", "checked-bulk/trap_set_dpos_neg.talma",
         "(if (ior (icmpLt dpos 0) (ior (icmpLt spos 0) (icmpLt n 0)))",
         "(if (icmpLt n 0)"),
        ("checked-bulk-eq-neg", "checked-bulk/trap_eq_apos_neg.talma",
         "(if (ior (icmpLt apos 0) (ior (icmpLt bpos 0) (icmpLt n 0)))",
         "(if (icmpLt n 0)"),
        ("checked-bulk-set-upper", "checked-bulk/trap_set_upper_overflow.talma",
         "(if (ior (icmpGt dpos (mkBufferLen dst)) (icmpGt spos (mkBufferLen src)))",
         "(if (icmpGt spos (mkBufferLen src))"),
        ("checked-bulk-eq-upper", "checked-bulk/trap_eq_upper_overflow.talma",
         "(if (ior (icmpGt apos (mkBufferLen a)) (icmpGt bpos (mkBufferLen b)))",
         "(if (icmpGt bpos (mkBufferLen b))"),
        ("checked-bulk-set-dst-len", "checked-bulk/trap_set_dst_len.talma",
         "          (if (ior (icmpGt n (isub (mkBufferLen dst) dpos))\n"
         "                   (icmpGt n (isub (mkBufferLen src) spos)))",
         "          (if (icmpGt n (isub (mkBufferLen src) spos))"),
        ("checked-bulk-set-src-len", "checked-bulk/trap_set_src_len.talma",
         "          (if (ior (icmpGt n (isub (mkBufferLen dst) dpos))\n"
         "                   (icmpGt n (isub (mkBufferLen src) spos)))",
         "          (if (icmpGt n (isub (mkBufferLen dst) dpos))"),
        ("checked-bulk-eq-a-len", "checked-bulk/trap_eq_a_len.talma",
         "          (if (ior (icmpGt n (isub (mkBufferLen a) apos))\n"
         "                   (icmpGt n (isub (mkBufferLen b) bpos)))",
         "          (if (icmpGt n (isub (mkBufferLen b) bpos))"),
        ("checked-bulk-eq-b-len", "checked-bulk/trap_eq_b_len.talma",
         "          (if (ior (icmpGt n (isub (mkBufferLen a) apos))\n"
         "                   (icmpGt n (isub (mkBufferLen b) bpos)))",
         "          (if (icmpGt n (isub (mkBufferLen a) apos))"),
        ("checked-bulk-set-overflow", "checked-bulk/trap_set_n_overflow.talma",
         "          (if (ior (icmpGt n (isub (mkBufferLen dst) dpos))\n"
         "                   (icmpGt n (isub (mkBufferLen src) spos)))",
         "          (if (ior (icmpGt (iadd dpos n) (mkBufferLen dst))\n"
         "                   (icmpGt (iadd spos n) (mkBufferLen src)))"),
        ("checked-bulk-eq-overflow", "checked-bulk/trap_eq_n_overflow.talma",
         "          (if (ior (icmpGt n (isub (mkBufferLen a) apos))\n"
         "                   (icmpGt n (isub (mkBufferLen b) bpos)))",
         "          (if (ior (icmpGt (iadd apos n) (mkBufferLen a))\n"
         "                   (icmpGt (iadd bpos n) (mkBufferLen b)))"),
        ("checked-bulk-overlap", "checked-bulk/trap_set_overlap.talma",
         "              (if (iand (icmpEq (mkBufferData dst) (mkBufferData src))\n"
         "                        (iand (icmpLt dpos (iadd spos n))\n"
         "                              (icmpLt spos (iadd dpos n))))",
         "              (if (icmpEq 0 1)"),
    ]
    for tag, fixture_name, old, new in buffer_mutations:
        expect_lib_guard_fault(
            fixture_name, tag, COLLECTIONS, "std/buffer.talma", old, new, trap_rc=136,
        )

    # A guard-removal mutant must be rejected by the CLIF block-graph check.
    old_set_function = (
        "(defn bufSetRangeFrom ((dst Buffer) (dpos i64) (src Buffer) (spos i64) (n i64)) i64\n"
        "  (if (ior (icmpLt dpos 0) (ior (icmpLt spos 0) (icmpLt n 0)))\n"
        "      (exit 136)\n"
        "      (if (ior (icmpGt dpos (mkBufferLen dst)) (icmpGt spos (mkBufferLen src)))\n"
        "          (exit 136)\n"
        "          (if (ior (icmpGt n (isub (mkBufferLen dst) dpos))\n"
        "                   (icmpGt n (isub (mkBufferLen src) spos)))\n"
        "              (exit 136)\n"
        "              (if (iand (icmpEq (mkBufferData dst) (mkBufferData src))\n"
        "                        (iand (icmpLt dpos (iadd spos n))\n"
        "                              (icmpLt spos (iadd dpos n))))\n"
        "                  (exit 136)\n"
        "                  (if (icmpEq n 0)\n"
        "                      0\n"
        "                      (let _ (memcpy (iadd (mkBufferData dst) dpos)\n"
        "                                     (iadd (mkBufferData src) spos) n)\n"
        "                        0)))))))"
    )
    new_set_function = (
        "(defn bufSetRangeFrom ((dst Buffer) (dpos i64) (src Buffer) (spos i64) (n i64)) i64\n"
        "  (if (ior (icmpGt dpos (mkBufferLen dst)) (icmpGt spos (mkBufferLen src)))\n"
        "      (exit 136)\n"
        "      (if (ior (icmpGt n (isub (mkBufferLen dst) dpos))\n"
        "               (icmpGt n (isub (mkBufferLen src) spos)))\n"
        "          (exit 136)\n"
        "          (if (iand (icmpEq (mkBufferData dst) (mkBufferData src))\n"
        "                    (iand (icmpLt dpos (iadd spos n))\n"
        "                          (icmpLt spos (iadd dpos n))))\n"
        "              (exit 136)\n"
        "              (if (icmpEq n 0)\n"
        "                  0\n"
        "                  (let _ (memcpy (iadd (mkBufferData dst) dpos)\n"
        "                                 (iadd (mkBufferData src) spos) n)\n"
        "                    0))))))"
    )
    root = mutated_lib_root(
        COLLECTIONS, "std/buffer.talma", old_set_function, new_set_function, "checked-bulk-guard-removal",
    )
    mutant_source = (root / "std/buffer.talma").read_text(encoding="utf-8")
    require(
        "(icmpLt dpos 0)" not in mutant_source
        and "(icmpLt spos 0)" not in mutant_source
        and "(icmpGt dpos (mkBufferLen dst))" in mutant_source,
        "checked-bulk-guard-removal: mutant did not remove the entire first source guard chain",
    )
    try:
        bad_clif, _ = compile_fixture(
            "checked-bulk/positive_set.talma", "fault-checked-bulk-guard-removal", lib=root, link=False,
        )
        bad_text = bad_clif.read_text(encoding="utf-8")
        mutant_counts = bulk_path_guard_counts(bad_text, "bufSetRangeFrom", "memcpy")
        require(
            bool(mutant_counts)
            and max(mutant_counts) < max(set_guard_counts)
            and max(mutant_counts) < checked_set_guard_min,
            f"checked-bulk-guard-removal: mutant guard counts {mutant_counts} not below "
            f"positive {set_guard_counts} and threshold {checked_set_guard_min}",
        )
        violation = guard_before_bulk_violation(
            bad_text, "bufSetRangeFrom", checked_set_guard_min
        )
        rejected = violation is not None
    except BehaviorError:
        rejected = True
    require(rejected, "checked-bulk-guard-removal: CLIF check accepted mutant")
    fault("checked-bulk-guard-before-bulk-clif")

    # Return mutation arms for both APIs.
    expect_positive_mutation_fault(
        "checked-bulk/positive_set.talma", "checked-bulk-set-return",
        COLLECTIONS, "std/buffer.talma",
        "                      (let _ (memcpy (iadd (mkBufferData dst) dpos)\n"
        "                                     (iadd (mkBufferData src) spos) n)\n"
        "                        0)",
        "                      (let _ (memcpy (iadd (mkBufferData dst) dpos)\n"
        "                                     (iadd (mkBufferData src) spos) n)\n"
        "                        1)",
    )
    expect_positive_mutation_fault(
        "checked-bulk/positive_eq.talma", "checked-bulk-eq-return",
        COLLECTIONS, "std/buffer.talma",
        "                  (if (icmpEq (memcmp (iadd (mkBufferData a) apos)\n"
        "                                      (iadd (mkBufferData b) bpos) n) 0)\n"
        "                      1\n"
        "                      0)",
        "                  (if (icmpEq (memcmp (iadd (mkBufferData a) apos)\n"
        "                                      (iadd (mkBufferData b) bpos) n) 0)\n"
        "                      0\n"
        "                      1)",
    )

    # Non-escaping RC call counts for the calling fixture functions.
    for fixture_name, tag, wrapper in (
        ("checked-bulk/positive_set.talma", "checked-bulk-rc-set", "copyVia"),
        ("checked-bulk/positive_eq.talma", "checked-bulk-rc-eq", "eqVia"),
    ):
        clif, _ = compile_fixture(fixture_name, tag, link=False)
        text = clif.read_text(encoding="utf-8")
        blocks = clif_function_blocks(text)
        calling = [
            name for name in blocks
            if name == "%main" or name.endswith(f"$${wrapper}")
        ]
        require(len(calling) >= 2, f"{tag}: calling functions missing")
        for name in calling:
            counts = clif_direct_call_counts(text, ("talmaIncRc", "talmaRcGuard"), name)
            require(sum(counts.values()) == 0, f"{tag}: {name} RC calls {counts}")
    positive("checked-bulk-non-escaping-rc")
    alias_clif, alias_bin = compile_fixture("borrow-rc/alias_control.talma", "checked-bulk-alias-control")
    assert alias_bin is not None
    proc = run_command([str(alias_bin)])
    require(proc.returncode == 0, f"checked-bulk-alias-control: rc={proc.returncode}")
    main_counts = clif_direct_call_counts(alias_clif.read_text(encoding="utf-8"), ("talmaIncRc", "talmaRcGuard"), "%main")
    require(sum(main_counts.values()) == 0, f"checked-bulk-alias-control: unexpected RC calls, got {main_counts}")
    positive("checked-bulk-alias-control-clif")

    # Interposer balance and Valgrind cleanliness on both positive fixtures.
    for fixture_name, tag in (
        ("checked-bulk/positive_set.talma", "checked-bulk-set"),
        ("checked-bulk/positive_eq.talma", "checked-bulk-eq"),
    ):
        _, binary = compile_fixture(fixture_name, tag)
        assert binary is not None
        proc, counts = run_mc(binary)
        require(proc.returncode == 0, f"{tag}: rc={proc.returncode}")
        require(counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0, f"{tag}: MFLB={counts}")
        positive(f"{tag}-interposer")
        valgrind_clean(binary, tag)
        positive(f"{tag}-valgrind")


# ---------------------------------------------------------------------------
# views-bulk: view boundary helpers, checked bulk scan, numeric parse/format
# ---------------------------------------------------------------------------


def find_guard_before_bulk_violation(text: str, min_guards: int) -> str | None:
    candidates = [
        body for name, body in clif_function_blocks(text).items()
        if name.endswith("$$bufFindByte")
    ]
    if len(candidates) != 1:
        return f"expected one bufFindByte function, found {len(candidates)}"
    body = candidates[0]
    fnmap = _clif_fn_map(body)
    blocks = _clif_block_graph(body)
    if not blocks:
        return "bufFindByte: no CLIF blocks"
    bulk_blocks = [
        name for name, lines in blocks.items()
        if any(target.endswith("$$memchr") or target == "memchr"
               for target in _clif_call_targets(lines, fnmap))
    ]
    if len(bulk_blocks) != 1:
        return f"bufFindByte: expected one memchr call block, found {len(bulk_blocks)}"
    bulk = bulk_blocks[0]
    exit_blocks = {
        name for name, lines in blocks.items()
        if any(target == "exit" for target in _clif_call_targets(lines, fnmap))
        and re.search(r"iconst\.i64\s+136\b", "\n".join(lines)) is not None
    }
    guard_continue: dict[str, str] = {}
    for name, lines in blocks.items():
        succ = _clif_brif_successors(lines)
        if succ is None:
            continue
        left, right = succ
        if left in exit_blocks and right not in exit_blocks:
            guard_continue[name] = right
        elif right in exit_blocks and left not in exit_blocks:
            guard_continue[name] = left
    params_match = re.search(r"(?m)^(block0)\(([^)]*)\):", body)
    if params_match is None:
        return "bufFindByte: missing entry block parameters"
    params = [item.split(":", 1)[0].strip() for item in params_match.group(2).split(",")]
    if len(params) != 4:
        return f"bufFindByte: expected four parameters, got {len(params)}"
    nvar = params[2]
    return_only: set[str] = set()
    for name, lines in blocks.items():
        text_block = "\n".join(lines)
        if (re.search(r"(?m)^return\b", text_block) is not None
                and "brif " not in text_block and "jump " not in text_block
                and not any("memchr" in target for target in _clif_call_targets(lines, fnmap))):
            return_only.add(name)
    zero_blocks: set[str] = set()
    for name, lines in blocks.items():
        text_block = "\n".join(lines)
        succ = _clif_brif_successors(lines)
        if succ is not None and (succ[0] in return_only or succ[1] in return_only):
            icmp_line = re.search(
                rf"icmp eq\s+{re.escape(nvar)}\b|icmp eq\s+\S+,\s*{re.escape(nvar)}\b",
                text_block,
            )
            if icmp_line is not None and re.search(r"iconst\.i64\s+0\b", text_block) is not None:
                zero_blocks.add(name)

    def successors(name: str) -> list[str]:
        if name == bulk:
            return []
        return _clif_successors(blocks[name])

    paths: list[list[str]] = []

    def walk(name: str, path: list[str], seen: set[str]) -> None:
        if name == bulk:
            paths.append(path + [name])
            return
        if name in seen:
            return
        next_seen = seen | {name}
        for succ in successors(name):
            if succ in blocks:
                walk(succ, path + [name], next_seen)

    entry = next(iter(blocks))
    walk(entry, [], set())
    if not paths:
        return "bufFindByte: no path from entry to memchr call block"
    for path in paths:
        guard_count = sum(1 for name in path[:-1] if name in guard_continue)
        if guard_count < min_guards:
            return f"bufFindByte: path {path} has {guard_count} guard brifs, expected {min_guards}"
        if not any(name in zero_blocks for name in path[:-1]):
            return f"bufFindByte: path {path} has no zero-length return branch before bulk"
    return None


def expect_lib_mutant_rejected(
    relative: str,
    tag: str,
    source_root: Path,
    module_rel: str,
    old: str,
    new: str,
    *,
    expected_rc: int = 0,
    occurrence: int = 0,
) -> None:
    root = mutated_lib_root(source_root, module_rel, old, new, tag, occurrence=occurrence)
    _, binary = compile_fixture(relative, f"mutant-{tag}", lib=root, link=True)
    assert binary is not None
    proc = run_command([str(binary)])
    require(proc.returncode != expected_rc, f"{tag}: mutant accepted rc={proc.returncode}")
    fault(tag)


def suite_views_bulk() -> None:
    for name in ("view_boundary_positive", "view_nested_deep", "view_boundary_noalloc"):
        expect_run(f"views-bulk/{name}.talma", f"views-bulk-{name}")
    view_traps = sorted(path.stem for path in (FIX / "views-bulk").glob("trap_view_*.talma"))
    require(len(view_traps) == 13, f"views-bulk: expected 13 view traps, got {len(view_traps)}")
    rc137 = {
        "trap_view_invalid_utf8",
        "trap_view_continuation_start",
        "trap_view_truncated_tail",
    }
    for name in view_traps:
        expect_run(
            f"views-bulk/{name}.talma",
            f"views-bulk-{name}",
            rc=137 if name in rc137 else 136,
        )

    expect_mc(
        "views-bulk/view_boundary_noalloc.talma",
        "views-bulk-view-noalloc-interposer",
        (3, 3, 0, 1344),
    )
    for name in ("view_boundary_positive", "view_nested_deep"):
        _, binary = compile_fixture(f"views-bulk/{name}.talma", f"views-bulk-mc-{name}")
        assert binary is not None
        proc, counts = run_mc(binary)
        require(
            proc.returncode == 0 and counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0,
            f"views-bulk {name} interposer counts={counts}",
        )
        positive(f"views-bulk-{name}-interposer")
        valgrind_clean(binary, f"views-bulk-{name}")
        positive(f"views-bulk-{name}-valgrind")

    expect_run("views-bulk/bulk_positive.talma", "views-bulk-bulk-positive")
    find_traps = sorted(path.stem for path in (FIX / "views-bulk").glob("trap_find_*.talma"))
    require(len(find_traps) == 10, f"views-bulk: expected 10 find traps, got {len(find_traps)}")
    for name in find_traps:
        expect_run(f"views-bulk/{name}.talma", f"views-bulk-{name}", rc=136)

    views_find_guard_min = 6
    bulk_clif, bulk_obj = compile_fixture("views-bulk/bulk_positive.talma", "views-bulk-guard", link=False)
    assert bulk_obj is not None
    bulk_text = bulk_clif.read_text(encoding="utf-8")
    find_guard_counts = bulk_path_guard_counts(bulk_text, "bufFindByte", "memchr")
    require(
        find_guard_counts == [views_find_guard_min],
        f"views-bulk guard graph: positive bulk-path guard counts {find_guard_counts} != [{views_find_guard_min}]",
    )
    violation = find_guard_before_bulk_violation(bulk_text, views_find_guard_min)
    require(violation is None, f"views-bulk guard graph: {violation}")
    positive("views-bulk-find-guard-before-bulk-clif")
    object_has_relocation(
        bulk_obj, ("memchr", "memcpy", "memcmp", "exit"), "views-bulk-bulk-reloc"
    )
    positive("views-bulk-bulk-object-relocations")
    expect_mc("views-bulk/bulk_positive.talma", "views-bulk-bulk-interposer", (9, 9, 0, 288))
    _, bulk_bin = compile_fixture("views-bulk/bulk_positive.talma", "views-bulk-bulk-vg")
    assert bulk_bin is not None
    valgrind_clean(bulk_bin, "views-bulk-bulk-positive")
    positive("views-bulk-bulk-valgrind")

    expect_run("views-bulk/num_parse_positive.talma", "views-bulk-num-parse-positive")
    expect_run("views-bulk/num_parse_trap_positive.talma", "views-bulk-num-parse-trap-positive")
    expect_run("views-bulk/num_format_positive.talma", "views-bulk-num-format-positive")
    parse_traps = sorted(path.stem for path in (FIX / "views-bulk").glob("trap_num_parse_*.talma"))
    require(len(parse_traps) == 6, f"views-bulk: expected 6 parse traps, got {len(parse_traps)}")
    for name in parse_traps:
        expect_run(f"views-bulk/{name}.talma", f"views-bulk-{name}", rc=136)
    ptrap_traps = sorted(path.stem for path in (FIX / "views-bulk").glob("trap_num_ptrap_*.talma"))
    require(len(ptrap_traps) == 7, f"views-bulk: expected 7 ptrap traps, got {len(ptrap_traps)}")
    for name in ptrap_traps:
        expect_run(f"views-bulk/{name}.talma", f"views-bulk-{name}", rc=136)
    fmt_traps = sorted(path.stem for path in (FIX / "views-bulk").glob("trap_num_format_*.talma"))
    require(len(fmt_traps) == 8, f"views-bulk: expected 8 format traps, got {len(fmt_traps)}")
    for name in fmt_traps:
        expect_run(f"views-bulk/{name}.talma", f"views-bulk-{name}", rc=136)
    _, num_bin = compile_fixture("views-bulk/num_format_positive.talma", "views-bulk-num-vg")
    assert num_bin is not None
    valgrind_clean(num_bin, "views-bulk-num-format")
    positive("views-bulk-num-format-valgrind")

    # View boundary-helper behavioral mutants.
    expect_lib_mutant_rejected(
        "views-bulk/view_boundary_positive.talma", "views-bulk-view-at-mutant",
        STDLIB, "std/view.talma",
        "(if (icmpGe (viewDecodeAt v i) 0) 1 0)",
        "(if (icmpGe (viewDecodeAt v i) -2) 1 0)",
    )
    expect_lib_mutant_rejected(
        "views-bulk/trap_view_end_nonboundary.talma", "views-bulk-view-end-mutant",
        STDLIB, "std/view.talma",
        "                                (if (icmpEq (viewAtOkValid v end) 1)\n"
        "                                    (viewSlice v off len)\n"
        "                                    (exit 136))",
        "                                (viewSlice v off len)",
        expected_rc=136,
    )
    expect_lib_mutant_rejected(
        "views-bulk/trap_view_invalid_utf8.talma", "views-bulk-view-utf8-trap-mutant",
        STDLIB, "std/view.talma",
        "(exit 137)",
        "(exit 136)",
        expected_rc=137,
    )

    # Bulk scan behavioral mutants and guard-removal CLIF mutant.
    expect_lib_mutant_rejected(
        "views-bulk/trap_find_byte_gt.talma", "views-bulk-find-byte-guard-mutant",
        COLLECTIONS, "std/scan.talma",
        "(if (ior (icmpLt byte 0) (icmpGt byte 255))",
        "(if (icmpLt byte -1)",
        expected_rc=136,
    )
    expect_lib_mutant_rejected(
        "views-bulk/trap_find_n_past.talma", "views-bulk-find-range-mutant",
        COLLECTIONS, "std/scan.talma",
        "(if (icmpGt n rem)",
        "(if (icmpGt n len)",
        expected_rc=136,
    )
    expect_lib_mutant_rejected(
        "views-bulk/bulk_positive.talma", "views-bulk-find-return-mutant",
        COLLECTIONS, "std/scan.talma",
        "                                  -1\n                                  (isub p data))))))))))))",
        "                                  -1\n                                  (iadd (isub p data) 1))))))))))))",
    )
    expect_lib_mutant_rejected(
        "views-bulk/trap_find_byte_gt_zero.talma", "views-bulk-find-reorder-mutant",
        COLLECTIONS, "std/scan.talma",
        "(if (ior (icmpLt byte 0) (icmpGt byte 255))",
        "(if (iand (icmpNe n 0) (ior (icmpLt byte 0) (icmpGt byte 255)))",
        expected_rc=136,
    )
    old_find = (
        "(defn bufFindByte ((b Buffer) (off i64) (n i64) (byte i64)) i64\n"
        "  (if (ior (icmpLt off 0) (icmpLt n 0))\n"
        "      (exit 136)\n"
        "      (let len (mkBufferLen b)\n"
        "        (if (icmpGt off len)\n"
        "            (exit 136)\n"
        "            (let rem (isub len off)\n"
        "              (if (icmpGt n rem)\n"
        "                  (exit 136)\n"
        "                  (if (ior (icmpLt byte 0) (icmpGt byte 255))\n"
        "                      (exit 136)\n"
        "                      (if (icmpEq n 0)\n"
        "                          -1\n"
        "                          (let data (mkBufferData b)\n"
        "                            (let p (memchr (iadd data off) byte n)\n"
        "                              (if (icmpEq p 0)\n"
        "                                  -1\n"
        "                                  (isub p data))))))))))))"
    )
    new_find = (
        "(defn bufFindByte ((b Buffer) (off i64) (n i64) (byte i64)) i64\n"
        "  (let len (mkBufferLen b)\n"
        "    (if (icmpGt off len)\n"
        "        (exit 136)\n"
        "        (let rem (isub len off)\n"
        "          (if (icmpGt n rem)\n"
        "              (exit 136)\n"
        "              (if (ior (icmpLt byte 0) (icmpGt byte 255))\n"
        "                  (exit 136)\n"
        "                  (if (icmpEq n 0)\n"
        "                      -1\n"
        "                      (let data (mkBufferData b)\n"
        "                        (let p (memchr (iadd data off) byte n)\n"
        "                          (if (icmpEq p 0)\n"
        "                              -1\n"
        "                              (isub p data)))))))))))"
    )
    root = mutated_lib_root(
        COLLECTIONS, "std/scan.talma", old_find, new_find, "views-bulk-find-guard-removal"
    )
    mutant_source = (root / "std/scan.talma").read_text(encoding="utf-8")
    require(
        "(icmpLt off 0)" not in mutant_source
        and "(icmpLt n 0)" not in mutant_source
        and "(icmpGt off len)" in mutant_source,
        "views-bulk-find-guard-removal: mutant did not remove the entire first source guard chain",
    )
    try:
        bad_clif, _ = compile_fixture(
            "views-bulk/bulk_positive.talma", "mutant-views-bulk-find-guard-removal", lib=root, link=False,
        )
        bad_text = bad_clif.read_text(encoding="utf-8")
        mutant_counts = bulk_path_guard_counts(bad_text, "bufFindByte", "memchr")
        require(
            bool(mutant_counts)
            and max(mutant_counts) < max(find_guard_counts)
            and max(mutant_counts) < views_find_guard_min,
            f"views-bulk-find-guard-removal: mutant guard counts {mutant_counts} not below "
            f"positive {find_guard_counts} and threshold {views_find_guard_min}",
        )
        violation = find_guard_before_bulk_violation(bad_text, views_find_guard_min)
        rejected = violation is not None
    except BehaviorError:
        rejected = True
    require(rejected, "views-bulk-find-guard-removal: CLIF check accepted mutant")
    fault("views-bulk-find-guard-removal")

    # Numeric parse/format behavioral mutants.
    expect_lib_mutant_rejected(
        "views-bulk/num_parse_positive.talma", "views-bulk-num-parse-overflow-mutant",
        COLLECTIONS, "std/num.talma",
        "(if (icmpGt d 7)",
        "(if (icmpGt d 8)",
    )
    expect_lib_mutant_rejected(
        "views-bulk/num_parse_positive.talma", "views-bulk-num-parse-digit-mutant",
        COLLECTIONS, "std/num.talma",
        "(if (ior (icmpLt d 0) (icmpGt d 9))",
        "(if (icmpLt d -100)",
    )
    expect_lib_mutant_rejected(
        "views-bulk/num_parse_positive.talma", "views-bulk-num-parse-min-mutant",
        COLLECTIONS, "std/num.talma",
        "(icmpEq d 8))",
        "(icmpEq d 9))",
    )
    expect_lib_mutant_rejected(
        "views-bulk/num_parse_trap_positive.talma", "views-bulk-num-ptrap-min-mutant",
        COLLECTIONS, "std/num.talma",
        "(if (icmpEq mag -2)",
        "(if (icmpEq mag -3)",
    )
    expect_lib_mutant_rejected(
        "views-bulk/num_format_positive.talma", "views-bulk-num-format-digit-mutant",
        COLLECTIONS, "std/num.talma",
        "(iadd 48 m)",
        "(iadd 47 m)",
    )
    expect_lib_mutant_rejected(
        "views-bulk/num_format_positive.talma", "views-bulk-num-format-sign-mutant",
        COLLECTIONS, "std/num.talma",
        "(let _ (storeI8 45 (iadd data pos))\n                                  (let _ (numPutDigitsBack data (iadd pos width) (isub 0 n))",
        "(let _ (storeI8 43 (iadd data pos))\n                                  (let _ (numPutDigitsBack data (iadd pos width) (isub 0 n))",
    )
    expect_lib_mutant_rejected(
        "views-bulk/num_format_positive.talma", "views-bulk-num-format-return-mutant",
        COLLECTIONS, "std/num.talma",
        "(let _ (numPutDigitsBack data (iadd pos width) n)\n                            (iadd pos width))",
        "(let _ (numPutDigitsBack data (iadd pos width) n)\n                            (isub (iadd pos width) 1))",
    )


# ---------------------------------------------------------------------------
# c4: collections compare / sort
# ---------------------------------------------------------------------------


def suite_c4() -> None:
    for name in ("use_compare", "use_sort", "cmp_null_zero", "compare_positive",
                 "sort_boundary", "sort_empty_one", "sort_empty_one_control", "sort_positive"):
        expect_run(f"c4/{name}.talma", f"c4-{name}")
    for name in ("trap_cmpbytes_neg_a", "trap_cmpbytes_neg_b", "trap_cmpbytes_null_a", "trap_cmpbytes_null_b"):
        expect_run(f"c4/{name}.talma", f"c4-{name}", rc=136)
    for name in ("sort_positive", "sort_boundary", "sort_empty_one"):
        _, binary = compile_fixture(f"c4/{name}.talma", f"c4-mc-{name}")
        assert binary is not None
        proc, counts = run_mc(binary)
        require(proc.returncode == 0 and counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0,
                f"c4 {name} MFLB={counts}")
        positive(f"c4-{name}-interposer")
        valgrind_clean(binary, f"c4-{name}")
    expect_lib_fault("c4/compare_positive.talma", "c4-compare-order", COLLECTIONS, "std/compare.talma",
                     "(if (icmpLt a b)", "(if (icmpGt a b)")
    expect_lib_fault("c4/sort_positive.talma", "c4-sort-swap", COLLECTIONS, "std/sort.talma",
                     "(if (icmpGt vb vr)", "(if (icmpLt vb vr)")
    expect_lib_guard_fault("c4/trap_cmpbytes_neg_a.talma", "c4-compare-guard", COLLECTIONS, "std/compare.talma",
                           "(icmpLt aLen 0)", "(icmpLt aLen -1)", trap_rc=136)

# ---------------------------------------------------------------------------
# c5: collections map (CHAMP/AVL)
# ---------------------------------------------------------------------------


def suite_c5() -> None:
    for name in ("use_map", "map_absent_control", "map_absent_remove", "map_alloc_shapes",
                 "map_boundary", "map_positive", "map_string_drop"):
        expect_run(f"c5/{name}.talma", f"c5-{name}")
    drop_bin = expect_mc("c5/map_string_drop.talma", "c5-map-string-drop", (None, None, 0, None))
    proc, counts = run_mc(drop_bin)
    require(counts[0] == counts[1] and counts[0] > 0, f"c5 map_string_drop MFLB={counts}")
    positive("c5-map-string-drop-alloc")
    valgrind_clean(drop_bin, "c5-map-string-drop")
    expect_lib_fault("c5/map_boundary.talma", "c5-map-rotation", COLLECTIONS, "std/map.talma",
                     "(if (icmpGt (isub hl hr) 1)", "(if (icmpGt (isub hl hr) 5)")
    expect_lib_fault("c5/map_string_drop.talma", "c5-map-drop-field", COLLECTIONS, "std/map.talma",
                     "(key K)", "(key i64)", check_mc=True)


# ---------------------------------------------------------------------------
# c6: collections set (CHAMP/AVL) and map/set coexistence
# ---------------------------------------------------------------------------


def suite_c6() -> None:
    for name in ("use_set", "map_set_coexist", "set_absent_control", "set_absent_remove",
                 "set_alloc_shapes", "set_boundary", "set_duplicate_control", "set_duplicate_insert",
                 "set_option_only", "set_positive", "set_string_drop"):
        expect_run(f"c6/{name}.talma", f"c6-{name}")
    drop_bin = expect_mc("c6/set_string_drop.talma", "c6-set-string-drop", (None, None, 0, None))
    proc, counts = run_mc(drop_bin)
    require(counts[0] == counts[1] and counts[0] > 0, f"c6 set_string_drop MFLB={counts}")
    positive("c6-set-string-drop-alloc")
    valgrind_clean(drop_bin, "c6-set-string-drop")
    expect_lib_fault("c6/set_boundary.talma", "c6-set-rotation", COLLECTIONS, "std/set.talma",
                     "(if (icmpGt (isub hl hr) 1)", "(if (icmpGt (isub hl hr) 5)")
    expect_lib_fault("c6/set_string_drop.talma", "c6-set-drop-key", COLLECTIONS, "std/set.talma",
                     "(key K)", "(key i64)", check_mc=True)


# ---------------------------------------------------------------------------
# c7: collections fallible wrappers
# ---------------------------------------------------------------------------


def fallible_run_env(prefix: str, work: Path, dir_work: Path) -> None:
    work.mkdir(parents=True, exist_ok=True)
    dir_work.mkdir(parents=True, exist_ok=True)
    (dir_work / "alpha").write_bytes(b"")
    (dir_work / "beta").write_bytes(b"")
    env = bytes_env({(prefix + "VAL").encode(): b"v", (prefix + "EMPTY").encode(): b""})
    for name in ("fallible_args_bytes", "fallible_io", "fallible_env", "fallible_path",
                 "fallible_stat", "fallible_dir"):
        relative = f"c7/{name}.talma"
        tag = f"c7-{name}"
        _, binary = compile_fixture(relative, tag)
        assert binary is not None
        args = ["alpha", "beta"] if name == "fallible_args_bytes" else None
        cwd = dir_work if name == "fallible_dir" else work
        proc = run_command([str(binary), *(args or [])], cwd=cwd, env=env if name == "fallible_env" else None)
        require(proc.returncode == 0, f"{tag}: rc={proc.returncode}")
        positive(tag)
        if name in ("fallible_args_bytes", "fallible_io", "fallible_path"):
            proc, counts = run_mc(binary, args, env if name == "fallible_env" else None, cwd)
            require(proc.returncode == 0 and counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0,
                    f"{tag} MFLB={counts}")
            positive(f"{tag}-interposer")
        if name in ("fallible_io", "fallible_path"):
            valgrind_clean(binary, tag, args=args, env=env if name == "fallible_env" else None, cwd=cwd)
    expect_run("c7/use_fallible.talma", "c7-use-fallible")


def suite_c7() -> None:
    work = SCRATCH / "c7-work"
    dir_work = SCRATCH / "c7-dir"
    fallible_run_env("C7", work, dir_work)
    expect_lib_fault("c7/fallible_args_bytes.talma", "c7-argcount-sentinel", COLLECTIONS,
                     "std/fallible.talma", "(if (icmpEq r -2)", "(if (icmpEq r -3)",
                     args=["alpha", "beta"], cwd=work)


# ---------------------------------------------------------------------------
# o1: platform std/os boundary
# ---------------------------------------------------------------------------


def suite_o1() -> None:
    work = SCRATCH / "o1-work"
    if work.exists():
        shutil.rmtree(work)
    (work / "o1dir").mkdir(parents=True)
    (work / "o1file").write_bytes(b"known")
    env = clean_env(O1VAL="v")
    expect_run("o1/use_os.talma", "o1-use-os", extra=O1_EXTRA)
    _, binary = compile_fixture("o1/os_boundary.talma", "o1-os-boundary", extra=O1_EXTRA)
    assert binary is not None
    proc, counts = run_mc(binary, cwd=work, env=env)
    require(proc.returncode == 0 and counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0,
            f"o1 os_boundary rc={proc.returncode} MFLB={counts}")
    positive("o1-os-boundary-interposer")
    valgrind_clean(binary, "o1-os-boundary", cwd=work, env=env)
    target_rel = f"targets/{host_target()}/std/os.talma"
    root = mutated_lib_root(PLATFORM, target_rel, "(free p)", "p", "o1-free-skip")
    mut_target = root / "targets" / host_target()
    try:
        _, fbin = compile_fixture("o1/os_boundary.talma", "o1-free-fault", extra=["-I", str(mut_target)])
        assert fbin is not None
        proc, counts = run_mc(fbin, cwd=work, env=env)
        rejected = proc.returncode != 0 or counts[2] > 0
    except BehaviorError:
        rejected = True
    require(rejected, "o1-free-skip fault stayed flat")
    fault("o1-os-free")


# ---------------------------------------------------------------------------
# o2: platform std/plat/io and std/plat/env
# ---------------------------------------------------------------------------


def suite_o2() -> None:
    env = bytes_env({b"O2EMPTY": b"", b"O2VAL": b"v", b"O2LONG": b"x" * 300})
    expect_run("o2/use_io.talma", "o2-use-io", extra=PLATFORM_EXTRA)
    expect_run("o2/use_env.talma", "o2-use-env", extra=PLATFORM_EXTRA)
    work = SCRATCH / "o2-work"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    _, io_matrix = compile_fixture("o2/io_matrix.talma", "o2-io-matrix", extra=PLATFORM_EXTRA)
    assert io_matrix is not None
    iowork = work / "io_matrix"
    iowork.mkdir()
    proc, counts = run_mc(io_matrix, cwd=iowork)
    require(proc.returncode == 0 and counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0,
            f"o2 io_matrix rc={proc.returncode} MFLB={counts}")
    positive("o2-io-matrix")
    valgrind_clean(io_matrix, "o2-io-matrix", cwd=iowork)

    _, env_matrix = compile_fixture("o2/env_matrix.talma", "o2-env-matrix", extra=PLATFORM_EXTRA)
    assert env_matrix is not None
    envwork = work / "env_matrix"
    envwork.mkdir()
    proc, counts = run_mc(env_matrix, cwd=envwork, env=env)
    require(proc.returncode == 0 and counts[0] == counts[1] and counts[2] == 0,
            f"o2 env_matrix rc={proc.returncode} MFLB={counts}")
    positive("o2-env-matrix")
    valgrind_clean(env_matrix, "o2-env-matrix", cwd=envwork, env=env)

    for name, env2 in (("io_equiv", None), ("env_equiv", env)):
        _, binary = compile_fixture(f"o2/{name}.talma", f"o2-{name}", extra=PLATFORM_EXTRA)
        assert binary is not None
        sub = work / name
        sub.mkdir()
        proc = run_command([str(binary)], cwd=sub, env=env2)
        require(proc.returncode == 0, f"o2 {name} rc={proc.returncode}")
        positive(f"o2-{name}")
        valgrind_clean(binary, f"o2-{name}", cwd=sub, env=env2)
    expect_run("o2/io_fdloop.talma", "o2-io-fdloop", extra=PLATFORM_EXTRA,
               args=[str(work / "o2_fdloop_file"), str(work / "o2_fdloop_miss")], cwd=work)
    expect_run("o2/io_modes.talma", "o2-io-modes", extra=PLATFORM_EXTRA,
               args=[str(work / "o2_wfile"), "ok"], cwd=work)

    expect_platform_fault("o2/io_matrix.talma", "o2-io-open-flags", "std/plat/io.talma",
                          "(ior (ior (osOWrOnly) (osOCreat)) (osOTrunc))",
                          "(ior (ior (osOWrOnly) (osOCreat)) (osOCreat))", cwd=iowork)
    expect_platform_fault("o2/env_matrix.talma", "o2-env-cap-bound", "std/plat/env.talma",
                          "(if (icmpGt vlen cap)", "(if (icmpGe vlen cap)", cwd=envwork, env=env)


# ---------------------------------------------------------------------------
# o3: platform std/plat/stat and std/plat/dir
# ---------------------------------------------------------------------------


def prep_platform_tree(work: Path, prefix: str) -> None:
    if work.exists():
        shutil.rmtree(work)
    (work / f"{prefix}_dir" / f"{prefix}_sub").mkdir(parents=True)
    (work / f"{prefix}_capdir").mkdir()
    (work / f"{prefix}_locked").mkdir()
    (work / f"{prefix}_file").write_bytes(b"abc")
    (work / f"{prefix}_empty").write_bytes(b"")
    (work / f"{prefix}_large").write_bytes(b"x" * 1048576)
    (work / f"{prefix}_dir" / f"{prefix}_a").write_bytes(b"x")
    (work / f"{prefix}_capdir" / "longentry").write_bytes(b"longentry")
    (work / f"{prefix}_locked" / "inside").write_bytes(b"inside")
    if prefix == "o3":
        (work / "o3_slink").symlink_to("o3_file")


def suite_o3() -> None:
    work = SCRATCH / "o3-work"
    prep_platform_tree(work, "o3")
    names = ["use_stat", "use_dir", "stat_matrix", "stat_equiv", "stat_alloc",
             "dir_matrix", "dir_equiv", "dir_fdloop"]
    binaries = {}
    for name in names:
        _, binary = compile_fixture(f"o3/{name}.talma", f"o3-{name}", extra=PLATFORM_EXTRA)
        assert binary is not None
        proc = run_command([str(binary)], cwd=work)
        require(proc.returncode == 0, f"o3 {name} rc={proc.returncode}")
        positive(f"o3-{name}")
        binaries[name] = binary
    valgrind_clean(binaries["stat_matrix"], "o3-stat-matrix", cwd=work)
    valgrind_clean(binaries["dir_matrix"], "o3-dir-matrix", cwd=work)
    locked = work / "o3_locked"
    for name in ("stat_perm", "dir_perm"):
        _, binary = compile_fixture(f"o3/{name}.talma", f"o3-{name}", extra=PLATFORM_EXTRA)
        assert binary is not None
        locked.chmod(0o000)
        try:
            if os.geteuid() != 0:
                proc = run_command([str(binary)], cwd=work)
                require(proc.returncode == 0, f"o3 {name} rc={proc.returncode}")
                positive(f"o3-{name}")
            else:
                positive(f"o3-{name}-root-skip")
        finally:
            locked.chmod(0o755)

    expect_platform_fault("o3/stat_matrix.talma", "o3-stat-offset", "std/plat/stat.talma",
                          "(osStatReadSize p)", "(osStatReadBlocks p)", cwd=work)
    expect_platform_fault("o3/dir_matrix.talma", "o3-dir-type", "std/plat/dir.talma",
                          "(osDirentType e)", "0", cwd=work)


# ---------------------------------------------------------------------------
# o4: platform std/plat/fallible
# ---------------------------------------------------------------------------


def suite_o4() -> None:
    work = SCRATCH / "o4-work"
    prep_platform_tree(work, "o4")
    (work / "o4_missing").unlink(missing_ok=True)
    (work / "o4_iofile").unlink(missing_ok=True)
    shutil.rmtree(work / "nodir", ignore_errors=True)
    env = bytes_env({b"O4EMPTY": b"", b"O4VAL": b"v", b"O4LONG": b"x" * 300})
    for name in ("use_fallible", "fplat_args_bytes", "fplat_io", "fplat_env", "fplat_path",
                 "fplat_stat", "fplat_dir", "fplat_equiv_ioenv", "fplat_equiv_fs"):
        _, binary = compile_fixture(f"o4/{name}.talma", f"o4-{name}", extra=PLATFORM_EXTRA)
        assert binary is not None
        if name == "use_fallible":
            sub = SCRATCH / "o4-use"
            sub.mkdir(parents=True, exist_ok=True)
            args = None
            run_env = None
        else:
            sub = SCRATCH / f"o4run-{name}"
            prep_platform_tree(sub, "o4")
            (sub / "o4_missing").unlink(missing_ok=True)
            (sub / "o4_iofile").unlink(missing_ok=True)
            shutil.rmtree(sub / "nodir", ignore_errors=True)
            args = ["alpha", "beta"] if name in ("fplat_args_bytes", "fplat_equiv_ioenv") else None
            run_env = env if name in ("fplat_env", "fplat_equiv_ioenv") else None
        proc = run_command([str(binary), *(args or [])], cwd=sub, env=run_env)
        require(proc.returncode == 0, f"o4 {name} rc={proc.returncode}")
        positive(f"o4-{name}")
        if name in ("fplat_args_bytes", "fplat_io"):
            proc, counts = run_mc(binary, args, run_env, sub)
            require(proc.returncode == 0 and counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0,
                    f"o4 {name} MFLB={counts}")
            positive(f"o4-{name}-interposer")
        if name in ("fplat_io", "fplat_stat"):
            valgrind_clean(binary, f"o4-{name}", cwd=sub, env=run_env)
    expect_platform_fault("o4/fplat_stat.talma", "o4-stat-status", "std/plat/fallible.talma",
                          "(if (icmpEq st 0)", "(if (icmpEq st -1)", cwd=work)
    expect_platform_fault("o4/fplat_io.talma", "o4-io-open", "std/plat/io.talma",
                          "(ior (ior (osOWrOnly) (osOCreat)) (osOTrunc))",
                          "(ior (ior (osOWrOnly) (osOCreat)) (osOCreat))", cwd=work)


# ---------------------------------------------------------------------------
# o5: platform root and user module
# ---------------------------------------------------------------------------


def suite_o5() -> None:
    work = SCRATCH / "o5-work"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    env = clean_env()
    expect_run("o5/platform.talma", "o5-platform", extra=PLATFORM_EXTRA, cwd=work, env=env)
    mod_extra = ["-I", str(TARGET), "-I", str(FIX / "modules" / "mod_prio" / "r")]
    expect_run("o5/usermod/main.talma", "o5-usermod", extra=mod_extra, cwd=work, env=env)
    expect_platform_fault("o5/platform.talma", "o5-platform-stat", "std/plat/fallible.talma",
                          "(if (icmpEq st 0)", "(if (icmpEq st -1)", cwd=work, env=env)


# ---------------------------------------------------------------------------
# o6: platform fixtures and host probe (existing fixtures/platform tree)
# ---------------------------------------------------------------------------


def suite_o6() -> None:
    target_name = host_target()
    probe = ROOT / "tests" / "fixtures" / "platform" / f"os_abi_probe_{target_name}.talma"
    clif, binary = compile_source(probe, "o6-abi-probe", extra=O1_EXTRA, link=True)
    assert binary is not None
    proc = run_command([str(binary)])
    require(proc.returncode == 0, f"o6 os_abi_probe rc={proc.returncode}")
    require(f"target={target_name}".encode() in proc.stdout or proc.stdout, "o6 os_abi_probe empty output")
    positive("o6-abi-probe")
    expect_run("platform/platform.talma", "o6-platform", extra=PLATFORM_EXTRA)
    expect_run("platform/tailcall.talma", "o6-tailcall")

    # Host probe fire-on-fault: disabling both host branches fails with UNSUPPORTED_HOST.
    probe_c = (ROOT / "platform" / "probe" / "host_id.c").read_text(encoding="utf-8")
    changed = probe_c.replace("#if defined(__linux__) && defined(__GLIBC__) && defined(__x86_64__)", "#if 0", 1)
    changed = changed.replace("#elif defined(__linux__) && defined(__GLIBC__) && defined(__aarch64__)", "#elif 0", 1)
    require(changed != probe_c, "o6 host probe mutation matched no source text")
    mut_c = SCRATCH / "o6-host_id_fault.c"
    mut_c.write_text(changed, encoding="utf-8")
    mut_bin = SCRATCH / "o6-host_id_fault"
    require_ok(run_command(["cc", "-o", str(mut_bin), str(mut_c)]), "build o6 host probe fault")
    proc = run_command([str(mut_bin)])
    require(proc.returncode != 0 and b"UNSUPPORTED_HOST" in proc.stderr, "o6 host probe fault was accepted")
    fault("o6-host-probe-unsupported")


# ---------------------------------------------------------------------------
# r2: numeric comparator and comparator property fixtures
# ---------------------------------------------------------------------------


def suite_r2() -> None:
    for name in ("cmp_i64_props", "cmp_bytes_props", "cmp_string_props", "sort_props",
                 "map_props", "set_props", "malformed_cmp_props"):
        expect_run(f"r2/{name}.talma", f"r2-{name}")
    for name in ("cmp_bytes_trap_neg_a", "cmp_bytes_trap_neg_b",
                 "cmp_bytes_trap_null_a", "cmp_bytes_trap_null_b"):
        expect_run(f"r2/{name}.talma", f"r2-{name}", rc=136)
    expect_lib_fault("r2/cmp_i64_props.talma", "r2-compare-order", COLLECTIONS, "std/compare.talma",
                     "(if (icmpLt a b)", "(if (icmpGt a b)")
    expect_lib_fault("r2/sort_props.talma", "r2-sort-swap", COLLECTIONS, "std/sort.talma",
                     "(if (icmpGt vb vr)", "(if (icmpLt vb vr)")
    expect_lib_fault("r2/map_props.talma", "r2-map-order", COLLECTIONS, "std/map.talma",
                     "(if (icmpGt c 0)", "(if (icmpGe c 0)")
    expect_lib_fault("r2/set_props.talma", "r2-set-order", COLLECTIONS, "std/set.talma",
                     "(if (icmpGt c 0)", "(if (icmpGe c 0)", occurrence=1)


# ---------------------------------------------------------------------------
# r3: owned storage probes
# ---------------------------------------------------------------------------


def suite_r3() -> None:
    names = ["owned_map_keys", "owned_map_values", "owned_set_string", "owned_map_adt",
             "owned_wrapper_adt", "owned_node_list", "owned_alias_move",
             "raw_array_buffer", "transient_builder_probe"]
    for name in names:
        _, binary = compile_fixture(f"r3/{name}.talma", f"r3-{name}")
        assert binary is not None
        proc, counts = run_mc(binary)
        require(proc.returncode == 0, f"r3 {name}: rc={proc.returncode}")
        require(counts[0] == counts[1] and counts[2] == 0, f"r3 {name}: MFLB={counts}")
        require(counts[0] > 0, f"r3 {name}: expected allocations, got {counts}")
        positive(f"r3-{name}")
        valgrind_clean(binary, f"r3-{name}")
    expect_mc("current/owned_diag_helper_param.talma", "r3-owned-diag-helper-param", (5, 5, 0, None))
    expect_lib_fault("r3/owned_map_keys.talma", "r3-map-order", COLLECTIONS, "std/map.talma",
                     "(if (icmpGt c 0)", "(if (icmpGe c 0)", check_mc=True)
    expect_lib_fault("r3/owned_set_string.talma", "r3-set-order", COLLECTIONS, "std/set.talma",
                     "(if (icmpGt c 0)", "(if (icmpGe c 0)", occurrence=1, check_mc=True)

    # Fixture mutation: changing the shared-subtree expectation makes the probe fail.
    mutated = SCRATCH / "r3-node-list-fault.talma"
    data = fixture("r3/owned_node_list.talma").read_bytes()
    changed = data.replace(b"(mustEq v1 11)", b"(mustEq v1 12)", 1)
    require(changed != data, "r3 fixture mutation matched no source text")
    mutated.write_bytes(b"(trusted)\n" + changed)
    _, binary = compile_source(mutated, "r3-node-list-fault", link=True)
    assert binary is not None
    require(run_command([str(binary)]).returncode != 0, "r3 node-list fault still exited 0")
    fault("r3-shared-subtree")


# ---------------------------------------------------------------------------
# r4: failure channel
# ---------------------------------------------------------------------------


def suite_r4() -> None:
    positives = ["option_result_accessors", "map_channels", "set_channels", "error_variants",
                 "fallible_args_bytes", "fallible_io", "fallible_env", "fallible_path",
                 "fallible_stat", "fallible_dir", "no_partial_write"]
    traps = ["trap_arr_get_oob", "trap_arr_set_oob", "trap_arr_new_neg", "trap_arr_new_cap_big",
             "trap_buf_byte_oob", "trap_buf_set_byte_oob", "trap_buf_new_neg",
             "trap_buf_push_maxlen", "trap_buf_append_neg", "trap_buf_append_nullsrc",
             "trap_buf_append_overflow"]
    work = SCRATCH / "r4-work"
    dir_work = SCRATCH / "r4-dir"
    work.mkdir(parents=True, exist_ok=True)
    dir_work.mkdir(parents=True, exist_ok=True)
    (dir_work / "alpha").write_bytes(b"")
    (dir_work / "beta").write_bytes(b"")
    env = bytes_env({b"C7VAL": b"v", b"C7EMPTY": b""})
    for name in positives:
        _, binary = compile_fixture(f"r4/{name}.talma", f"r4-{name}")
        assert binary is not None
        args = ["alpha", "beta"] if name == "fallible_args_bytes" else None
        cwd = dir_work if name == "fallible_dir" else work
        run_env = env if name == "fallible_env" else None
        proc = run_command([str(binary), *(args or [])], cwd=cwd, env=run_env)
        require(proc.returncode == 0, f"r4 {name}: rc={proc.returncode}")
        proc, counts = run_mc(binary, args, run_env, cwd)
        require(proc.returncode == 0, f"r4 {name}: interposer rc={proc.returncode}")
        require(counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0,
                f"r4 {name}: MFLB={counts}")
        positive(f"r4-{name}")
        if name in ("fallible_io", "fallible_path"):
            valgrind_clean(binary, f"r4-{name}", args=args, cwd=cwd, env=run_env)
    for name in traps:
        expect_run(f"r4/{name}.talma", f"r4-{name}", rc=136)
    expect_lib_fault("r4/option_result_accessors.talma", "r4-argcount-sentinel", COLLECTIONS,
                     "std/fallible.talma", "(if (icmpEq r -2)", "(if (icmpEq r -3)", cwd=work)
    expect_lib_fault("r4/fallible_io.talma", "r4-readonce-fd", COLLECTIONS,
                     "std/fallible.talma", "(if (icmpEq (fdInRange fd) 0)", "(if 0)", cwd=work)


def suite_tw3() -> None:
    expect_compile_error(
        "tw3/high_byte_data.talma", "tw3-high-byte",
        "data literal contains a non-ASCII byte",
    )
    expect_run("tw3/ascii_byte_list.talma", "tw3-ascii-byte-list", stdout=b"A")

    high_off = fault_compiler_edits(
        [(
            "lib/cmp/elab.talma",
            "(if (icmpEq (dataPayloadHasHighByte (sByteListPtr payload) (sByteListLen payload) 0) 0)",
            "(if 1",
        )],
        "tw3-high-byte-off",
    )
    proc = compile_proc("tw3/high_byte_data.talma", compiler=high_off)
    require(proc.returncode == 0 and proc.stdout,
            "tw3-high-byte fault did not accept the high-byte fixture")
    fault("tw3-high-byte-rejection")

    normal_clif, normal_bin = compile_fixture("tw3/wildcard_probe.talma", "tw3-wildcard-normal")
    assert normal_bin is not None
    normal_run = run_command([str(normal_bin)])
    require(normal_run.returncode == 0, f"tw3-wildcard normal rc={normal_run.returncode}")
    require(clif_marker_count(normal_clif, "; tw3-static-app") == 1,
            "tw3-wildcard normal missing specialization marker")
    require(clif_marker_count(normal_clif, "; tw3-static-expect") == 0,
            "tw3-wildcard normal unexpected expect marker")
    positive("tw3-wildcard-normal")

    tuple_arm = (
        "    ((TTuple _ _)\n"
        "      (staticAddrListCount (tTupleEls t) (tTupleN t) 0 np nl))\n"
    )
    wildcard_arm = (
        "    ((TLambda _ _ _ _ _ _ body _ _ _)\n"
        "      (staticAddrCount body np nl))\n"
        "    (_ 2)))\n"
    )
    fallback = fault_compiler_edits(
        [("lib/cmp/emit.talma", tuple_arm, "    ; TTuple arm removed for wildcard fault arm.\n")],
        "tw3-wildcard-fallback",
    )
    fallback_clif, fallback_bin = compile_fixture(
        "tw3/wildcard_probe.talma", "tw3-wildcard-fallback", compiler=fallback
    )
    assert fallback_bin is not None
    fallback_run = run_command([str(fallback_bin)])
    require(fallback_run.returncode == 0 and fallback_run.stdout == normal_run.stdout,
            "tw3-wildcard fallback output mismatch")
    require(clif_marker_count(fallback_clif, "; tw3-static-app") == 0,
            "tw3-wildcard fallback still specialized")
    require(clif_marker_count(fallback_clif, "; tw3-static-expect") == 0,
            "tw3-wildcard fallback emitted expect marker")
    fault("tw3-wildcard-conservative-fallback")

    weakened = fault_compiler_edits(
        [
            ("lib/cmp/emit.talma", tuple_arm, "    ; TTuple arm removed for wildcard fault arm.\n"),
            ("lib/cmp/emit.talma", wildcard_arm,
             "    ((TLambda _ _ _ _ _ _ body _ _ _)\n"
             "      (staticAddrCount body np nl))\n"
             "    (_ 0)))\n"),
        ],
        "tw3-wildcard-weakened",
    )
    weakened_clif, weakened_bin = compile_fixture(
        "tw3/wildcard_probe.talma", "tw3-wildcard-weakened", compiler=weakened
    )
    assert weakened_bin is not None
    weakened_run = run_command([str(weakened_bin)])
    require(weakened_run.returncode == 0 and weakened_run.stdout == normal_run.stdout,
            "tw3-wildcard weakened output mismatch")
    require(clif_marker_count(weakened_clif, "; tw3-static-app") == 1,
            "tw3-wildcard weakened mutant did not restore specialization")
    require(clif_marker_count(weakened_clif, "; tw3-static-expect") == 0,
            "tw3-wildcard weakened mutant emitted expect marker")
    fault("tw3-wildcard-weakened-mutant")



CANONICAL_EDGE_SIZES = (
    6, 7, 15, 16, 17, 31, 32, 33, 63, 64, 65, 255, 256, 257, 4095, 4096, 4097,
)
VEC_C37_CASES = tuple((n, 0) for n in CANONICAL_EDGE_SIZES) + (
    (33, 3), (64, 3), (65, 3), (255, 3), (256, 3), (257, 3),
    (4096, 3), (4097, 3), (4097, 5),
)
VEC_C5_CASES = (
    (6, 0), (7, 0), (15, 0), (16, 0), (17, 0), (31, 0), (32, 0), (33, 0),
    (63, 0), (64, 0), (65, 0), (257, 0), (4097, 0),
    (33, 3), (65, 3), (4097, 3),
)
VEC_C13_CASES = (
    (6, 0), (16, 0), (31, 0), (32, 0), (33, 0), (64, 0), (65, 0),
    (257, 0), (4097, 0), (33, 5), (65, 5), (4097, 5),
)


def vector_expected_hashes(c: int, k: int, cases: tuple[tuple[int, int], ...]) -> bytes:
    output = bytearray()
    for n, start in cases:
        h = 0
        for i in range(n):
            byte = 165 if i < start else ((i * c + k) & 255)
            h = (h * 131 + byte) & ((1 << 64) - 1)
        output += h.to_bytes(8, "little")
    return bytes(output)


def require_vector_clif(clif: Path, vconst_lines: tuple[str, str, str], label: str) -> None:
    text = clif.read_text(encoding="utf-8")
    counts = {
        "store.i8x16": text.count("store.i8x16"),
        "vconst.i8x16": text.count("vconst.i8x16"),
        "splat.i8x16": text.count("splat.i8x16"),
        "iadd.i8x16": text.count("iadd.i8x16"),
    }
    expected = {
        "store.i8x16": 2, "vconst.i8x16": 3,
        "splat.i8x16": 1, "iadd.i8x16": 4,
    }
    require(counts == expected, f"{label}: vector CLIF counts {counts}, expected {expected}")
    for line in vconst_lines:
        require(line in text, f"{label}: missing vector constant line: {line}")


def require_scalar_k44_clif(clif: Path, label: str) -> None:
    text = clif.read_text(encoding="utf-8")
    require("i8x16" not in text, f"{label}: vector op present on fallback shape")
    require(re.search(r"block\d+\(v\d+: i64, v\d+: i64, v\d+: i64, v\d+: i64\):", text),
            f"{label}: scalar K44 loop accumulator parameter is missing")


def require_t22_scalar_clif(clif: Path, label: str) -> None:
    text = clif.read_text(encoding="utf-8")
    require("i8x16" not in text, f"{label}: vector op present on T22 fallback shape")
    require(not re.search(r"block\d+\(v\d+: i64, v\d+: i64, v\d+: i64, v\d+: i64\):", text),
            f"{label}: unexpected scalar K44 accumulator parameter on T22 fallback")


def suite_tvec() -> None:
    positive_vectors = (
        (
            "vec_c37_k11.talma", "tvec-c37-k11", 37, 11, VEC_C37_CASES,
            (
                "vconst.i8x16 [0 37 74 111 148 185 222 3 40 77 114 151 188 225 6 43]",
                "vconst.i8x16 [80 80 80 80 80 80 80 80 80 80 80 80 80 80 80 80]",
                "vconst.i8x16 [160 160 160 160 160 160 160 160 160 160 160 160 160 160 160 160]",
            ),
        ),
        (
            "vec_c5_k7.talma", "tvec-c5-k7", 5, 7, VEC_C5_CASES,
            (
                "vconst.i8x16 [0 5 10 15 20 25 30 35 40 45 50 55 60 65 70 75]",
                "vconst.i8x16 [80 80 80 80 80 80 80 80 80 80 80 80 80 80 80 80]",
                "vconst.i8x16 [160 160 160 160 160 160 160 160 160 160 160 160 160 160 160 160]",
            ),
        ),
        (
            "vec_c13_k300.talma", "tvec-c13-k300", 13, 300, VEC_C13_CASES,
            (
                "vconst.i8x16 [0 13 26 39 52 65 78 91 104 117 130 143 156 169 182 195]",
                "vconst.i8x16 [208 208 208 208 208 208 208 208 208 208 208 208 208 208 208 208]",
                "vconst.i8x16 [160 160 160 160 160 160 160 160 160 160 160 160 160 160 160 160]",
            ),
        ),
    )
    binaries: dict[str, Path] = {}
    for relative, tag, c, k, cases, vconsts in positive_vectors:
        clif, binary = compile_fixture(f"vector_fill/{relative}", tag)
        assert binary is not None
        require_vector_clif(clif, vconsts, tag)
        proc = run_command([str(binary)])
        expected = vector_expected_hashes(c, k, cases)
        require(proc.returncode == 0, f"{tag}: rc={proc.returncode}")
        require(proc.stdout == expected, f"{tag}: output hash bytes differ")
        binaries[tag] = binary
        positive(tag)

    noncanonical = bytes(((i * 37 + 11) & 255) for i in range(4097))
    clif, binary = compile_fixture(
        "vector_fill/fallback_noncanonical_shape.talma", "tvec-fallback-noncanonical"
    )
    assert binary is not None
    require_scalar_k44_clif(clif, "tvec-fallback-noncanonical")
    proc = run_command([str(binary)])
    require(proc.returncode == 0 and proc.stdout == noncanonical,
            "tvec-fallback-noncanonical output mismatch")
    positive("tvec-fallback-noncanonical")

    nonlow = (
        bytes(((i * 37 + 11) & 255) for i in range(64))
        + (38).to_bytes(8, "little")
    )
    clif, binary = compile_fixture(
        "vector_fill/fallback_nonlow_consumer.talma", "tvec-fallback-nonlow"
    )
    assert binary is not None
    require_t22_scalar_clif(clif, "tvec-fallback-nonlow")
    proc = run_command([str(binary)])
    require(proc.returncode == 0 and proc.stdout == nonlow,
            "tvec-fallback-nonlow output mismatch")
    positive("tvec-fallback-nonlow")

    # Heap interposer and Valgrind on the canary/tail positive fixtures.
    for tag in ("tvec-c37-k11", "tvec-c5-k7"):
        binary = binaries[tag]
        proc, counts = run_mc(binary)
        require(proc.returncode == 0, f"{tag}: interposer rc={proc.returncode}")
        require(counts[1] == counts[0] and counts[2] == 0,
                f"{tag}: interposer imbalance MALLOC={counts[0]} FREE={counts[1]} LIVE={counts[2]}")
        valgrind_clean(binary, tag)
        positive(f"{tag}-memcheck")

    def reject_output_mutant(tag: str, edits: list[tuple[str, str, str]],
                             relative: str, expected: bytes) -> None:
        compiler = fault_compiler_edits(edits, tag)
        try:
            _, binary = compile_fixture(f"vector_fill/{relative}", f"{tag}-run", compiler=compiler)
            assert binary is not None
            proc = run_command([str(binary)])
            rejected = proc.returncode != 0 or proc.stdout != expected
            detail = f"rc={proc.returncode} bytes={len(proc.stdout)}"
        except BehaviorError:
            rejected = True
            detail = "compile/assemble rejected"
        require(rejected, f"{tag}: mutant result was accepted")
        fault(tag)
        print(f"restored {tag}: rejected ({detail})")

    c37_expected = vector_expected_hashes(37, 11, VEC_C37_CASES)
    reject_output_mutant(
        "tvec-fault-guard",
        [(
            "lib/cmp/emit.talma",
            "(let cmpVH (cwiIcmp cw22 (addrOf clCmpSge) remH c32V)",
            "(let cmpVH (cwiIcmp cw22 (addrOf clCmpSge) remH zeroV)",
        )],
        "vec_c37_k11.talma",
        c37_expected,
    )
    reject_output_mutant(
        "tvec-fault-lane",
        [(
            "lib/cmp/emit.talma",
            "        (let v (iand (imul (iadd baseOff i) c) 255)",
            "        (let v (iand (iadd (imul (iadd baseOff i) c) 1) 255)",
        )],
        "vec_c37_k11.talma",
        c37_expected,
    )
    reject_output_mutant(
        "tvec-fault-step",
        [(
            "lib/cmp/emit.talma",
            "(k44EmitVecBroadcast cw12 (iand (imul 32 c) 255))",
            "(k44EmitVecBroadcast cw12 (iand (imul 31 c) 255))",
        )],
        "vec_c37_k11.talma",
        c37_expected,
    )
    reject_output_mutant(
        "tvec-fault-tail",
        [(
            "lib/cmp/emit.talma",
            "(let cw38 (k44WriteJump4 cw36 scalarHdrB vhBuf vhN vhI accExit)",
            "(let cw38 (k44WriteJump4 cw36 scalarHdrB vhBuf vhN vhN accExit)",
        )],
        "vec_c37_k11.talma",
        c37_expected,
    )
    reject_output_mutant(
        "tvec-fault-offset",
        [(
            "lib/cmp/emit.talma",
            "                                      (let acc0 (k44EmitAcc0 cwe entryIdx c k)",
            "                                      (let acc0 (k44EmitAcc0 cwe entryIdx c (iadd k 1))",
        )],
        "vec_c37_k11.talma",
        c37_expected,
    )

    ineligible_compiler = fault_compiler_edits(
        [(
            "lib/cmp/emit.talma",
            """(defn k44VecEligible ((body i64) (params i64) (m i64) (idx i64)) i64
  (if (iand (icmpEq m 3) (icmpEq idx 2))
      (if (icmpEq (tagOf body) (tagTIf))
          (let cond (tIfCond body)
            (let th (tIfTh body)
              (let el (tIfEl body)
                (if (icmpEq (k44IsLitZero th) 1)
                    (if (icmpEq (tagOf el) (tagTLet))
                        (let masked (tLetVal el)
                          (let mi (k44MaskedInfo masked)
                            (if (icmpEq mi 0)
                                0
                                (let _ (free mi)
                                  (let inner (tLetBody el)
                                    (if (icmpEq (tagOf inner) (tagTLet))
                                        (let store (tLetVal inner)
                                          (iand (k44CondExact cond params)
                                                (k44StoreAddrExact store params)))
                                        0))))))
                        0)
                    0))))
          0)
      0))""",
            "(defn k44VecEligible ((body i64) (params i64) (m i64) (idx i64)) i64 1)",
        )],
        "tvec-fault-ineligible",
    )
    try:
        clif, binary = compile_fixture(
            "vector_fill/fallback_noncanonical_shape.talma",
            "tvec-fault-ineligible-run",
            compiler=ineligible_compiler,
        )
        assert binary is not None
        text = clif.read_text(encoding="utf-8")
        rejected = "i8x16" in text
        detail = f"vector_op_present={rejected}"
        if not rejected:
            proc = run_command([str(binary)])
            rejected = proc.returncode != 0 or proc.stdout != noncanonical
            detail = f"rc={proc.returncode} bytes={len(proc.stdout)}"
    except BehaviorError:
        rejected = True
        detail = "compile/assemble rejected"
    require(rejected, "tvec-fault-ineligible: mutant was accepted")
    fault("tvec-fault-ineligible")
    print(f"restored tvec-fault-ineligible: rejected ({detail})")

    nonlow_compiler = fault_compiler_edits(
        [(
            "lib/cmp/emit.talma",
            """(defn k44FillLoopInfo ((body i64) (params i64) (nparams i64) (enp i64) (enl i64)) i64
  (match body
    ((TIf cond th el)
      (if (icmpEq (k44IsLitZero th) 1)
          (k44FillLoopInfoEl cond el body params nparams enp enl)
          0))
    (_ 0)))""",
            "(defn k44FillLoopInfo ((body i64) (params i64) (nparams i64) (enp i64) (enl i64)) i64 (if (icmpEq nparams 3) (tuple 2 37 11) 0))",
        )],
        "tvec-fault-nonlow",
    )
    proc = compile_proc(
        "vector_fill/fallback_nonlow_consumer.talma", compiler=nonlow_compiler
    )
    require(proc.returncode == 0 and proc.stdout,
            "tvec-fault-nonlow: mutant failed to emit CLIF")
    clif_path = SCRATCH / "tvec-fault-nonlow.clif"
    clif_path.write_bytes(proc.stdout)
    rejected = False
    detail = ""
    try:
        require_t22_scalar_clif(clif_path, "tvec-fault-nonlow")
    except RestoredError as exc:
        rejected = True
        detail = str(exc)
    require(rejected, "tvec-fault-nonlow: mutant was accepted")
    fault("tvec-fault-nonlow")
    print(f"restored tvec-fault-nonlow: rejected ({detail})")


def require_packed_app_clif(clif: Path, label: str, markers: int = 1) -> None:
    text = clif.read_text(encoding="utf-8")
    require(clif_marker_count(clif, "; tw3-static-app") == markers,
            f"{label}: expected {markers} static-app markers")
    match = re.search(r"function %main\b.*?\n\}", text, re.S)
    require(match is not None, f"{label}: missing main function")
    main_text = match.group(0)
    require("store.i64 " in main_text, f"{label}: missing packed store.i64")
    require("store.i32 " in main_text, f"{label}: missing packed store.i32")


def require_short_app_clif(clif: Path, label: str) -> None:
    text = clif.read_text(encoding="utf-8")
    require(clif_marker_count(clif, "; tw3-static-app") == 1,
            f"{label}: missing single static-app marker")
    match = re.search(r"function %main\b.*?\n\}", text, re.S)
    require(match is not None, f"{label}: missing main function")
    main_text = match.group(0)
    require("store.i64 " not in main_text, f"{label}: unexpected packed store.i64")
    require("store.i32 " not in main_text, f"{label}: unexpected packed store.i32")


def suite_h2() -> None:
    expected = b"abcdefghijklm"
    clif, binary = compile_fixture("h2-append-pack/app_pack.talma", "h2-app-pack")
    assert binary is not None
    require_packed_app_clif(clif, "h2-app-pack")
    proc = run_command([str(binary)])
    require(proc.returncode == 0 and proc.stdout == expected,
            f"h2-app-pack: rc={proc.returncode} stdout={proc.stdout!r}")
    positive("h2-app-pack")

    bounds = bytearray(b"." * 256)
    for offset, payload in (
        (3, b"wxyz"),
        (9, b"klmno"),
        (17, b"123456"),
        (25, b"abcdefg"),
        (34, b"ABCDEFGH"),
        (44, b"123456789"),
        (55, b"qrstuvwxyz0"),
        (70, b"abcdefghijkl"),
        (85, b"ABCDEFGHIJKLM"),
        (101, b"0123456789abcdef"),
        (120, b"ABCDEFGHIJKLMNOPQ"),
    ):
        bounds[offset:offset + len(payload)] = payload
    bounds_clif, bounds_bin = compile_fixture(
        "h2-append-pack/app_pack_bounds.talma", "h2-app-pack-bounds"
    )
    assert bounds_bin is not None
    require_packed_app_clif(bounds_clif, "h2-app-pack-bounds", 11)
    bounds_proc = run_command([str(bounds_bin)])
    require(bounds_proc.returncode == 0 and bounds_proc.stdout == bytes(bounds),
            f"h2-app-pack-bounds: rc={bounds_proc.returncode} bytes={len(bounds_proc.stdout)}")
    positive("h2-app-pack-bounds")

    short_clif, short_bin = compile_fixture(
        "h2-append-pack/app_pack_short.talma", "h2-app-pack-short"
    )
    assert short_bin is not None
    require_short_app_clif(short_clif, "h2-app-pack-short")
    short_proc = run_command([str(short_bin)])
    require(short_proc.returncode == 0 and short_proc.stdout == b"abc",
            f"h2-app-pack-short: rc={short_proc.returncode} stdout={short_proc.stdout!r}")
    positive("h2-app-pack-short")

    byte_order_compiler = fault_compiler_edits(
        [("lib/cmp/emit.talma",
          "(ior (ishl (staticAppByte bp (iadd j 1)) 8)",
          "(ior (ishl (staticAppByte bp (iadd j 1)) 16)")],
        "h2-pack-byte-order",
    )
    try:
        _, mutant_bin = compile_fixture(
            "h2-append-pack/app_pack.talma", "h2-pack-byte-order-run",
            compiler=byte_order_compiler,
        )
        assert mutant_bin is not None
        mutant_proc = run_command([str(mutant_bin)])
        rejected = mutant_proc.returncode != 0 or mutant_proc.stdout != expected
        detail = f"rc={mutant_proc.returncode} stdout={mutant_proc.stdout!r}"
    except BehaviorError:
        rejected = True
        detail = "compile/assemble rejected"
    require(rejected, "h2-pack-byte-order: mutant was accepted")
    fault("h2-pack-byte-order")
    print(f"restored h2-pack-byte-order: rejected ({detail})")

    fallback_compiler = fault_compiler_edits(
        [("lib/cmp/emit.talma", "(if (icmpGe L 4)", "(if (icmpGe L 40)")],
        "h2-pack-threshold",
    )
    fallback_clif, fallback_bin = compile_fixture(
        "h2-append-pack/app_pack.talma", "h2-pack-threshold-run",
        compiler=fallback_compiler,
    )
    assert fallback_bin is not None
    fallback_proc = run_command([str(fallback_bin)])
    require(fallback_proc.returncode == 0 and fallback_proc.stdout == expected,
            "h2-pack-threshold: fallback output mismatch")
    rejected = False
    detail = ""
    try:
        require_packed_app_clif(fallback_clif, "h2-pack-threshold")
    except RestoredError as exc:
        rejected = True
        detail = str(exc)
    require(rejected, "h2-pack-threshold: fallback was accepted as packed")
    fault("h2-pack-threshold")
    print(f"restored h2-pack-threshold: rejected ({detail})")


RANGE_CHECK_POSITIVE = b"range-check positive\n"
RANGE_CHECK_EQUAL = b"range-check equal\n"
RANGE_CHECK_FALLBACK = b"range-check fallback\n"


def range_function_block(clif: Path, name: str, label: str) -> str:
    text = clif.read_text(encoding="utf-8")
    match = re.search(
        rf"function %(?:[^\s(]*\$)?{re.escape(name)}\(.*?\n\}}",
        text,
        re.S,
    )
    require(match is not None, f"{label}: missing function {name}")
    return match.group(0)


def require_range_lowered(clif: Path, names: tuple[str, ...], label: str) -> None:
    for name in names:
        block = range_function_block(clif, name, label)
        require(" = icmp ule " in block, f"{label}: {name} missing icmp ule")
        require(" = isub " in block, f"{label}: {name} missing isub")
        require(" = band " not in block, f"{label}: {name} kept band")


def require_range_fallback(clif: Path, names: tuple[str, ...], label: str) -> None:
    for name in names:
        block = range_function_block(clif, name, label)
        require(" = band " in block, f"{label}: {name} missing band")
        require(" = icmp ule " not in block, f"{label}: {name} contains icmp ule")


def suite_range_check() -> None:
    clif, binary = compile_fixture("range-check/positive.talma", "range-check-positive")
    assert binary is not None
    require_range_lowered(clif, ("jNumGo", "jHex4"), "range-check-positive")
    proc = run_command([str(binary)])
    require(proc.returncode == 0 and proc.stdout == RANGE_CHECK_POSITIVE,
            f"range-check-positive: rc={proc.returncode} stdout={proc.stdout!r}")
    positive("range-check-positive")

    equal_clif, equal_bin = compile_fixture(
        "range-check/equal_bounds.talma", "range-check-equal"
    )
    assert equal_bin is not None
    require_range_lowered(equal_clif, ("jNumGo",), "range-check-equal")
    equal_proc = run_command([str(equal_bin)])
    require(equal_proc.returncode == 0 and equal_proc.stdout == RANGE_CHECK_EQUAL,
            f"range-check-equal: rc={equal_proc.returncode} stdout={equal_proc.stdout!r}")
    positive("range-check-equal")

    fallback_cases = (
        ("fallback_mismatch.talma", "range-check-fallback-mismatch", ("jNumGo",)),
        ("fallback_reversed.talma", "range-check-fallback-reversed", ("jHex4",)),
        ("fallback_negative.talma", "range-check-fallback-negative", ("jNumGo",)),
        ("fallback_nonliteral.talma", "range-check-fallback-nonliteral", ("jHex4",)),
        ("fallback_predicates.talma", "range-check-fallback-predicates", ("jNumGo", "jHex4")),
        ("fallback_eq.talma", "range-check-fallback-eq", ("jNumGo",)),
        ("fallback_nested.talma", "range-check-fallback-nested", ("jNumGo",)),
    )
    for relative, label, names in fallback_cases:
        fclif, fbin = compile_fixture(f"range-check/{relative}", label)
        assert fbin is not None
        require_range_fallback(fclif, names, label)
        fproc = run_command([str(fbin)])
        require(fproc.returncode == 0 and fproc.stdout == RANGE_CHECK_FALLBACK,
                f"{label}: rc={fproc.returncode} stdout={fproc.stdout!r}")
        positive(label)

    def reject_range_mutant(tag: str, old: str, new: str) -> None:
        compiler = fault_compiler_edits([("lib/cmp/emit.talma", old, new)], tag)
        try:
            _, mutant_bin = compile_fixture(
                "range-check/positive.talma", f"{tag}-run", compiler=compiler
            )
            assert mutant_bin is not None
            mutant_proc = run_command([str(mutant_bin)])
            rejected = (
                mutant_proc.returncode != 0
                or mutant_proc.stdout != RANGE_CHECK_POSITIVE
            )
            detail = f"rc={mutant_proc.returncode} stdout={mutant_proc.stdout!r}"
        except BehaviorError:
            rejected = True
            detail = "compile/assemble rejected"
        require(rejected, f"{tag}: mutant result was accepted")
        fault(tag)
        print(f"restored {tag}: rejected ({detail})")

    reject_range_mutant(
        "range-check-fault-delta",
        "(let kv (cwiIconst cw (isub (getField info 3) (getField info 2)))",
        "(let kv (cwiIconst cw (getField info 3))",
    )
    reject_range_mutant(
        "range-check-fault-predicate",
        "(cwiIcmp cw (addrOf rangeCheckUleName) dv kv)",
        "(cwiIcmp cw (addrOf clCmpSle) dv kv)",
    )


H2_DIGIT_FUSE_WORKLOAD_SIZES = {
    "literal_search": (16_000_000, 64_000_000, 256_000_000),
    "dir_walk": (1024, 4096, 16384),
    "json_filter": (100_000, 400_000, 1_600_000),
    "expr_interp": (500_000, 2_000_000, 8_000_000),
    "sort_map": (200_000, 800_000, 3_200_000),
}
H2_DIGIT_FUSE_PROVENANCE = (
    "tw3_unique", "tw3_writable", "tw3_alias_back", "tw3_external",
    "tw3_shape_call", "tw3_shape_tuple", "tw3_shape_branch",
    "tw3_shape_temp", "tw3_shape_lambda_dead", "tw3_fixture",
)
_h2_parent_state: dict | None = None


def h2_digit_parent_state() -> dict:
    global _h2_parent_state
    if _h2_parent_state is not None:
        return _h2_parent_state
    table = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    require(len(table) >= 3, "h2-digit-fuse: ledger table has no parent row")
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table[2:]]
    require(len(rows) >= 2, "h2-digit-fuse: ledger has no parent tier row")
    matches = [i for i, row in enumerate(rows) if row[0] == "h2-digit-fuse"]
    require(len(matches) == 1, "h2-digit-fuse: ledger has no unique h2-digit-fuse row")
    child_index = matches[0]
    require(child_index >= 1, "h2-digit-fuse: ledger row has no parent tier row")
    parent_row = rows[child_index - 1]
    child_row = rows[child_index]
    child_ref = run_command(["git", "rev-parse", "--verify", "tier/h2-digit-fuse^{commit}"], cwd=ROOT)
    require_ok(child_ref, "h2-digit-fuse resolve child tag")
    child_commit = child_ref.stdout.decode().strip()
    child_seed_proc = run_command(["git", "show", f"{child_commit}:current/frozen.clif"], cwd=ROOT)
    require_ok(child_seed_proc, "h2-digit-fuse read child seed")
    child_seed = child_seed_proc.stdout
    require(
        child_row[2].isdigit()
        and int(child_row[2]) == len(child_seed)
        and child_row[3] == digest(child_seed),
        "h2-digit-fuse: ledger row seed does not match tier/h2-digit-fuse seed",
    )
    parent_name = parent_row[0]
    parent_size = int(parent_row[2])
    parent_sha = parent_row[3]
    ref = f"tier/{parent_name}^{{commit}}"
    resolved = run_command(["git", "rev-parse", "--verify", ref], cwd=ROOT)
    require_ok(resolved, "h2-digit-fuse resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    destination = SCRATCH / "h2-digit-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "h2-digit-fuse materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "h2-digit-fuse: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == parent_size, "h2-digit-fuse: parent seed size mismatch")
    require(digest(parent_bytes) == parent_sha, "h2-digit-fuse: parent seed sha256 mismatch")
    parent_obj = SCRATCH / "h2-parent-compiler.o"
    parent_compiler = SCRATCH / "h2-parent-compiler"
    build_obj = run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT)
    require_ok(build_obj, "h2-digit-fuse assemble parent compiler")
    build_bin = run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT)
    require_ok(build_bin, "h2-digit-fuse link parent compiler")
    _h2_parent_state = {
        "name": parent_name,
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "stdlib": destination / "stdlib" / "lib",
        "workloads": destination / "benchmarks" / "workloads",
        "compiler": parent_compiler,
    }
    return _h2_parent_state


def require_h2_generic_appnum(clif: Path, label: str) -> None:
    block = range_function_block(clif, "appNum", label)
    require(" = call " in block, f"{label}: appNum is not on the generic call path")
    require(" = srem " not in block, f"{label}: generic appNum contains fused digit lane")


def require_h2_fused_appnum(clif: Path, label: str) -> None:
    block = range_function_block(clif, "appNum", label)
    require(" = call " not in block, f"{label}: fused appNum still calls helpers")
    require(" = srem " in block and " = sdiv " in block,
            f"{label}: fused appNum missing digit lanes")
    require(" = load.i8 " in block and block.count("store.i8 ") >= 2,
            f"{label}: fused appNum missing swap lanes")
    header = re.search(r"block0\((v\d+): i64, (v\d+): i64, (v\d+): i64\):", block)
    require(header is not None, f"{label}: fused appNum parameter block missing")
    at_v = header.group(2)
    blocks: dict[str, str] = {}
    for match in re.finditer(r"^(block\d+)(?:\([^)]*\))?:\n((?:[ \t]+.*\n?)*)", block, re.M):
        blocks[match.group(1)] = match.group(2)
    guard_ok = False
    for body in blocks.values():
        guard = re.search(
            rf"^\s*v\d+ = icmp eq (v\d+), (v\d+)\s*$",
            body,
            re.M,
        )
        if guard is None or at_v not in (guard.group(1), guard.group(2)):
            continue
        brif = re.search(r"^\s*brif v\d+, (block\d+), (block\d+)\s*$", body, re.M)
        if brif is None:
            continue
        first = blocks.get(brif.group(1), "")
        second = blocks.get(brif.group(2), "")
        returns = re.search(r"^\s*return v\d+\s*$", first, re.M) or re.search(
            r"^\s*return v\d+\s*$", second, re.M
        )
        jumps = re.search(r"^\s*jump block\d+\(", first, re.M) or re.search(
            r"^\s*jump block\d+\(", second, re.M
        )
        if returns is not None and jumps is not None:
            guard_ok = True
            break
    require(guard_ok, f"{label}: fused appNum missing guarded single-digit compare against at")
    text = clif.read_text(encoding="utf-8")
    for name in ("digGo", "revRange"):
        require(
            re.search(rf"function %(?:[^\s(]*\$)?{name}\(", text) is not None,
            f"{label}: {name} definition was removed",
        )


H2_VECTOR_OPS = ("store.i8x16", "vconst.i8x16", "splat.i8x16", "iadd.i8x16")
H2_VECTOR_EXPECTED = (2, 3, 1, 4)
H2_VECTOR_LANES = "vconst.i8x16 [0 37 74 111 148 185 222 3 40 77 114 151 188 225 6 43]"
H2_DIRWALK_RAW = (
    "%getdents64",
    "D$$std_2fdirraw$$dirOpenRaw",
    "D$$std_2fdirraw$$dirNextIntoRaw",
    "D$$std_2fdirraw$$dirCloseRaw",
)


def require_h2_workload_clif(parent_clif: Path, child_clif: Path, name: str, label: str) -> None:
    from parent import require_appnum_transition

    parent_bytes = parent_clif.read_bytes()
    child_bytes = child_clif.read_bytes()
    parent_text = parent_bytes.decode("utf-8")
    child_text = child_bytes.decode("utf-8")
    if name == "literal_search":
        for side, text in (("parent", parent_text), ("child", child_text)):
            ops = tuple(text.count(op) for op in H2_VECTOR_OPS)
            require(ops == H2_VECTOR_EXPECTED,
                    f"{label}: {side} vector ops {ops} != {H2_VECTOR_EXPECTED}")
            require(H2_VECTOR_LANES in text,
                    f"{label}: {side} missing canonical C=37 lane constants")
    elif name == "dir_walk":
        for side, data in (("parent", parent_bytes), ("child", child_bytes)):
            missing = [marker for marker in H2_DIRWALK_RAW if marker.encode() not in data]
            require(not missing, f"{label}: {side} missing raw markers {missing}")
            require(b"%opendir" not in data and b"%readdir" not in data and b"%closedir" not in data,
                    f"{label}: {side} carries old directory calls")
    elif name == "json_filter":
        for side, text in (("parent", parent_text), ("child", child_text)):
            require(
                text.count("; tw3-static-app") == 7
                and text.count("; tw3-static-expect") == 7,
                f"{label}: {side} static-bytes markers are not 7/7",
            )
    if name == "json_filter":
        from parent import require_confined_transition
        require_confined_transition(
            parent_bytes, child_bytes,
            frozenset({"appNum", "jExpect", "jRec", "jArrayGo", "main"}),
            label,
        )
    else:
        require_appnum_transition(parent_bytes, child_bytes, label)
    require_h2_generic_appnum(parent_clif, f"{label}-parent")
    require_h2_fused_appnum(child_clif, f"{label}-child")


def h2_digit_write_tree(root_dir: Path, nfiles: int) -> None:
    root_dir.mkdir(parents=True, exist_ok=True)
    for i in range(nfiles):
        p = root_dir / f"a{i % 3}" / f"b{(i // 3) % 4}" / f"c{(i // 12) % 2}"
        p.mkdir(parents=True, exist_ok=True)
        size = 1 + ((i * 37 + 11) % 97)
        data = bytes((((j * 37) + 11) & 255) for j in range(size))
        (p / f"f{i:05d}.bin").write_bytes(data)


def h2_digit_layout_leak_status(binary: Path, label: str) -> tuple[int, int, int, bytes]:
    valgrind = shutil.which("valgrind")
    require(valgrind is not None, f"{label}: valgrind is required")
    log = SCRATCH / f"h2-layout-{re.sub(r'[^A-Za-z0-9_.-]', '_', label)}.vg.log"
    proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99",
        f"--log-file={log}", str(binary),
    ])
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    summary = re.search(r"definitely lost: ([\d,]+) bytes in ([\d,]+) blocks", text)
    require(summary is not None, f"{label}: definite-lost summary missing")
    record = re.search(r"([\d,]+) bytes in ([\d,]+) blocks are definitely lost", text)
    require(record is not None, f"{label}: definite-lost block record missing")
    bytes_lost = int(summary.group(1).replace(",", ""))
    blocks_lost = int(summary.group(2).replace(",", ""))
    require(
        int(record.group(1).replace(",", "")) == bytes_lost
        and int(record.group(2).replace(",", "")) == blocks_lost,
        f"{label}: definite-lost record disagrees with summary",
    )
    require("talmaStrCopy" in text, f"{label}: definitely lost block is not talmaStrCopy")
    return proc.returncode, bytes_lost, blocks_lost, proc.stdout


def suite_h2_digit_fuse() -> None:
    parent_state = h2_digit_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]

    edge_parent_clif, edge_parent_bin = compile_fixture(
        "h2-digit-fuse/appnum_edges.talma", "h2-digit-edge-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    edge_child_clif, edge_child_bin = compile_fixture(
        "h2-digit-fuse/appnum_edges.talma", "h2-digit-edge-child",
    )
    assert edge_parent_bin is not None and edge_child_bin is not None
    edge_parent_proc = run_command([str(edge_parent_bin)])
    edge_child_proc = run_command([str(edge_child_bin)])
    require(edge_parent_proc.returncode == 0 and edge_child_proc.returncode == 0,
            f"h2-digit-edge: rc parent={edge_parent_proc.returncode} child={edge_child_proc.returncode}")
    require(edge_parent_proc.stdout == edge_child_proc.stdout,
            "h2-digit-edge: parent/child output differs")
    require(b"256000000" in edge_child_proc.stdout,
            "h2-digit-edge: expected 9-digit 256000000 output missing")
    require(b"000000652" not in edge_child_proc.stdout,
            "h2-digit-edge: unguarded 9-digit output 000000652 appeared")
    require_h2_generic_appnum(edge_parent_clif, "h2-digit-edge-parent")
    require_h2_fused_appnum(edge_child_clif, "h2-digit-edge-child")
    print(f"restored h2-digit-edge: parity sha256={digest(edge_child_proc.stdout)} guarded 9-digit output ok")
    positive("h2-digit-edge")

    fallback_parent_clif, fallback_parent_bin = compile_fixture(
        "h2-digit-fuse/appnum_fallback.talma", "h2-digit-fallback-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    fallback_child_clif, fallback_child_bin = compile_fixture(
        "h2-digit-fuse/appnum_fallback.talma", "h2-digit-fallback-child",
    )
    assert fallback_parent_bin is not None and fallback_child_bin is not None
    require(
        fallback_parent_clif.read_bytes() == fallback_child_clif.read_bytes(),
        "h2-digit-fallback: child CLIF differs from parent on non-matching callee",
    )
    require_h2_generic_appnum(fallback_child_clif, "h2-digit-fallback-child")
    fallback_parent_proc = run_command([str(fallback_parent_bin)])
    fallback_child_proc = run_command([str(fallback_child_bin)])
    require(
        fallback_parent_proc.returncode == 0
        and fallback_child_proc.returncode == 0
        and fallback_parent_proc.stdout == fallback_child_proc.stdout,
        "h2-digit-fallback: parent/child output mismatch",
    )
    print(f"restored h2-digit-fallback: CLIF byte-identical, parity sha256={digest(fallback_child_proc.stdout)}")
    positive("h2-digit-fallback")

    for name in H2_DIGIT_FUSE_PROVENANCE:
        link = name != "tw3_external"
        pclif, pbin = compile_fixture(
            f"tw3/{name}.talma", f"h2-prov-{name}-parent",
            compiler=parent_compiler, lib=parent_lib, link=link,
        )
        cclif, cbin = compile_fixture(
            f"tw3/{name}.talma", f"h2-prov-{name}-child", link=link,
        )
        if name == "tw3_shape_temp":
            require_tw3_shape_temp_clif_transition(
                pclif.read_bytes(), cclif.read_bytes(), f"h2-prov-{name}"
            )
            clif_detail = "CLIF prelude talmaStrCopy trap-chain transition"
        else:
            require(pclif.read_bytes() == cclif.read_bytes(),
                    f"h2-prov-{name}: child CLIF differs from parent")
            clif_detail = "CLIF byte-identical"
        if name == "tw3_external":
            for side, obj in (("parent", pbin), ("child", cbin)):
                assert obj is not None
                link_proc = run_command([
                    "cc", "-o", str(SCRATCH / f"h2-prov-{name}-{side}"), str(obj),
                ])
                require(link_proc.returncode != 0 and b"extLit" in link_proc.stderr,
                        f"h2-prov-{name}: {side} link did not fail on unresolved extLit")
            detail = "unresolved extLit link failure on both sides"
        else:
            assert pbin is not None and cbin is not None
            pproc = run_command([str(pbin)])
            cproc = run_command([str(cbin)])
            require(
                pproc.returncode == 0 and cproc.returncode == 0
                and pproc.stdout == cproc.stdout,
                f"h2-prov-{name}: parent/child output mismatch",
            )
            detail = f"parity sha256={digest(cproc.stdout)}"
        print(f"restored h2-prov-{name}: {clif_detail}, {detail}")
        positive(f"h2-prov-{name}")

    for probe in ("appnum_trap_null", "appnum_trap_guard"):
        _, pbin = compile_fixture(
            f"h2-digit-fuse/{probe}.talma", f"h2-{probe}-parent",
            compiler=parent_compiler, lib=parent_lib,
        )
        _, cbin = compile_fixture(
            f"h2-digit-fuse/{probe}.talma", f"h2-{probe}-child",
        )
        assert pbin is not None and cbin is not None
        pproc = run_command([str(pbin)])
        cproc = run_command([str(cbin)])
        require(pproc.returncode in (-11, 139) and cproc.returncode in (-11, 139),
                f"h2-{probe}: rc parent={pproc.returncode} child={cproc.returncode}")
        print(f"restored h2-{probe}: trap rc=139/SIGSEGV on parent and child")
        positive(f"h2-{probe}")

    probe_parent_clif, probe_parent_bin = compile_fixture(
        "current/k14_select_probe.talma", "h2-fixed-probe-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    probe_child_clif, probe_child_bin = compile_fixture(
        "current/k14_select_probe.talma", "h2-fixed-probe-child",
    )
    assert probe_parent_bin is not None and probe_child_bin is not None
    probe_parent_proc = run_command([str(probe_parent_bin)])
    probe_child_proc = run_command([str(probe_child_bin)])
    require(
        probe_parent_proc.returncode == 0 and probe_child_proc.returncode == 0
        and probe_parent_proc.stdout == probe_child_proc.stdout,
        "h2-fixed-probe: parent/child output mismatch",
    )
    require(
        probe_parent_clif.read_bytes() == probe_child_clif.read_bytes(),
        "h2-fixed-probe: child CLIF differs from parent",
    )
    print(
        "restored h2-fixed-probe: CLIF byte-identical, parity "
        f"sha256={digest(probe_child_proc.stdout)} clif_sha256={digest(probe_child_clif.read_bytes())}"
    )
    positive("h2-fixed-probe")

    child_json_filter_binary: Path | None = None
    for name, sizes in H2_DIGIT_FUSE_WORKLOAD_SIZES.items():
        parent_source = parent_state["workloads"] / name / f"{name}.talma"
        child_source = ROOT / "benchmarks" / "workloads" / name / f"{name}.talma"
        parent_clif, parent_bin = compile_source(
            parent_source, f"h2-workload-{name}-parent",
            compiler=parent_compiler, include_roots=[parent_state["stdlib"]],
        )
        child_clif, child_bin = compile_source(
            child_source, f"h2-workload-{name}-child",
            compiler=COMPILER,
            include_roots=[ROOT / "stdlib" / "lib", ROOT / "collections" / "lib"],
        )
        assert parent_bin is not None and child_bin is not None
        from parent import normalize_child_raw_workload
        child_norm = SCRATCH / f"h2-workload-{name}-child-norm.clif"
        child_norm.write_bytes(normalize_child_raw_workload(
            parent_clif.read_bytes(), child_clif.read_bytes(), name
        ))
        require_h2_workload_clif(parent_clif, child_norm, name, f"h2-workload-{name}")
        if name == "json_filter":
            require_range_lowered(parent_clif, ("jNumGo", "jHex4"), "h2-json-filter-parent")
            require_range_lowered(child_norm, ("jNumGo", "jHex4"), "h2-json-filter-child")
            child_json_filter_binary = child_bin
            print("restored h2-workload-json_filter: CLIF differs only in fused appNum and length-guarded parser; range-check lowering and 7/7 markers preserved")
        else:
            print(f"restored h2-workload-{name}: CLIF differs only in fused appNum with shape markers preserved")
        positive(f"h2-workload-{name}-clif")
        tree_paths: dict[int, Path] = {}
        if name == "dir_walk":
            for size in sizes:
                tree = SCRATCH / f"h2-tree-{size}"
                if not tree.exists():
                    h2_digit_write_tree(tree, size)
                tree_paths[size] = tree
        for size in sizes:
            args = [str(tree_paths[size])] if name == "dir_walk" else [str(size)]
            pproc = run_command([str(parent_bin), *args])
            cproc = run_command([str(child_bin), *args])
            require(
                pproc.returncode == 0 and cproc.returncode == 0
                and pproc.stdout == cproc.stdout,
                f"h2-workload-{name}: output mismatch at size {size}",
            )
            print(f"restored h2-workload-{name}: size={size} parity sha256={digest(cproc.stdout)}")
            positive(f"h2-workload-{name}-{size}")

    assert child_json_filter_binary is not None
    valgrind_clean(
        child_json_filter_binary, "h2-memcheck-json-filter", args=["100000"]
    )
    positive("h2-memcheck-json-filter")
    valgrind_clean(edge_child_bin, "h2-memcheck-edges")
    positive("h2-memcheck-edges")
    valgrind_clean(fallback_child_bin, "h2-memcheck-fallback")
    positive("h2-memcheck-fallback")

    layout_parent_clif, layout_parent_bin = compile_fixture(
        "s1/layout.talma", "h2-layout-parent", compiler=parent_compiler, lib=parent_lib,
    )
    layout_child_clif, layout_child_bin = compile_fixture(
        "s1/layout.talma", "h2-layout-child",
    )
    assert layout_parent_bin is not None and layout_child_bin is not None
    layout_parent_proc = run_command([str(layout_parent_bin)])
    layout_child_proc = run_command([str(layout_child_bin)])
    require(
        layout_parent_proc.returncode == 0 and layout_child_proc.returncode == 0
        and layout_parent_proc.stdout == layout_child_proc.stdout,
        "h2-layout: parent/child output mismatch",
    )
    parent_status = h2_digit_layout_leak_status(layout_parent_bin, "parent")
    child_status = h2_digit_layout_leak_status(layout_child_bin, "child")
    require(parent_status[0] == 99 and child_status[0] == 99,
            f"h2-layout: leak exit codes parent={parent_status[0]} child={child_status[0]}")
    require(parent_status[1] == child_status[1] and parent_status[2] == child_status[2],
            "h2-layout: definite-lost status differs between parent and child")
    require(parent_status[1] > 0 and parent_status[2] > 0,
            "h2-layout: expected pre-existing definite-lost block is absent")
    print(
        "restored h2-layout-leak: identical parent/child talmaStrCopy definite-lost "
        f"{parent_status[1]} bytes in {parent_status[2]} blocks"
    )
    positive("h2-layout-leak-parity")

    guard_compiler = fault_compiler_edits(
        [("lib/cmp/emit.talma",
          "(let cmp (cwiIcmp cw1 (addrOf clCmpEq) iV atV)",
          "(let cmp (cwiIcmp cw1 (addrOf clCmpEq) iV iV)")],
        "h2-digit-fuse-fault-guard",
    )
    _, guard_bin = compile_fixture(
        "h2-digit-fuse/appnum_edges.talma", "h2-digit-fuse-fault-guard-run",
        compiler=guard_compiler,
    )
    assert guard_bin is not None
    guard_proc = run_command([str(guard_bin)])
    rejected = guard_proc.returncode != 0 or guard_proc.stdout != edge_child_proc.stdout
    require(rejected, "h2-digit-fuse-fault-guard: unguarded mutant was accepted")
    fault("h2-digit-fuse-fault-guard")
    print(f"restored h2-digit-fuse-fault-guard: rejected (rc={guard_proc.returncode} stdout={guard_proc.stdout!r})")
    require(b"000000652" in guard_proc.stdout,
            "h2-digit-fuse-fault-guard: mutant did not reproduce unguarded 9-digit output")

    fallback_mutant = fault_compiler_edits(
        [("lib/cmp/emit.talma",
          "(icmpEq (k49aCheckDig unit cnp cnl) 1)",
          "(icmpEq 1 1)")],
        "h2-digit-fuse-fault-fallback",
    )
    fallback_mutant_clif, fallback_mutant_bin = compile_fixture(
        "h2-digit-fuse/appnum_fallback.talma", "h2-digit-fuse-fault-fallback-run",
        compiler=fallback_mutant,
    )
    assert fallback_mutant_bin is not None
    fallback_mutant_proc = run_command([str(fallback_mutant_bin)])
    rejected = (
        fallback_mutant_clif.read_bytes() != fallback_parent_clif.read_bytes()
        or fallback_mutant_proc.returncode != 0
        or fallback_mutant_proc.stdout != fallback_child_proc.stdout
    )
    require(rejected, "h2-digit-fuse-fault-fallback: bypass mutant was accepted")
    fault("h2-digit-fuse-fault-fallback")
    print(
        "restored h2-digit-fuse-fault-fallback: rejected "
        f"(rc={fallback_mutant_proc.returncode} clif_differs="
        f"{fallback_mutant_clif.read_bytes() != fallback_parent_clif.read_bytes()})"
    )
    require(fallback_mutant_clif.read_bytes() != fallback_parent_clif.read_bytes(),
            "h2-digit-fuse-fault-fallback: bypass mutant did not force fusion CLIF")

    lane_mutant = fault_compiler_edits(
        [("lib/cmp/emit.talma",
          "          (let c0 (cwiIconst cw1 0)\n            (let c48 (cwiIconst cw1 48)",
          "          (let c0 (cwiIconst cw1 0)\n            (let c48 (cwiIconst cw1 49)")],
        "h2-digit-fuse-fault-lane",
    )
    _, lane_bin = compile_fixture(
        "h2-digit-fuse/appnum_edges.talma", "h2-digit-fuse-fault-lane-run",
        compiler=lane_mutant,
    )
    assert lane_bin is not None
    lane_proc = run_command([str(lane_bin)])
    rejected = lane_proc.returncode != 0 or lane_proc.stdout != edge_child_proc.stdout
    require(rejected, "h2-digit-fuse-fault-lane: digit-lane mutant was accepted")
    fault("h2-digit-fuse-fault-lane")
    print(f"restored h2-digit-fuse-fault-lane: rejected (rc={lane_proc.returncode} stdout={lane_proc.stdout!r})")


H2_WORDLIT_ALLOWED_WORKLOAD = frozenset({"jExpect", "jRec", "jArrayGo", "main"})
H2_WORDLIT_PROVENANCE = H2_DIGIT_FUSE_PROVENANCE
_h2wl_parent_state: dict | None = None


def h2_wordlit_parent_state() -> dict:
    global _h2wl_parent_state
    if _h2wl_parent_state is not None:
        return _h2wl_parent_state
    table = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    require(len(table) >= 3, "h2-wordlit-length: ledger table has no parent row")
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table[2:]]
    require(len(rows) >= 2, "h2-wordlit-length: ledger has no parent tier row")
    matches = [i for i, row in enumerate(rows) if row[0] == "h2-wordlit-length"]
    require(len(matches) == 1, "h2-wordlit-length: ledger has no unique h2-wordlit-length row")
    child_index = matches[0]
    require(child_index >= 1, "h2-wordlit-length: ledger row has no parent tier row")
    child_row = rows[child_index]
    parent_row = rows[child_index - 1]
    require(parent_row[0] == "h2-digit-fuse",
            f"h2-wordlit-length: ledger parent tier is {parent_row[0]!r}")
    child_ref = run_command(["git", "rev-parse", "--verify", "tier/h2-wordlit-length^{commit}"], cwd=ROOT)
    require_ok(child_ref, "h2-wordlit-length resolve child tag")
    child_commit = child_ref.stdout.decode().strip()
    child_seed_proc = run_command(["git", "show", f"{child_commit}:current/frozen.clif"], cwd=ROOT)
    require_ok(child_seed_proc, "h2-wordlit-length read child seed")
    child_seed = child_seed_proc.stdout
    require(
        child_row[2].isdigit()
        and int(child_row[2]) == len(child_seed)
        and child_row[3] == digest(child_seed),
        "h2-wordlit-length: ledger row seed does not match tier/h2-wordlit-length seed",
    )
    ref = f"tier/{parent_row[0]}^{{commit}}"
    resolved = run_command(["git", "rev-parse", "--verify", ref], cwd=ROOT)
    require_ok(resolved, "h2-wordlit-length resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    destination = SCRATCH / "h2wl-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "h2-wordlit-length materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "h2-wordlit-length: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == int(parent_row[2]),
            "h2-wordlit-length: parent seed size mismatch")
    require(digest(parent_bytes) == parent_row[3],
            "h2-wordlit-length: parent seed sha256 mismatch")
    parent_obj = SCRATCH / "h2wl-parent-compiler.o"
    parent_compiler = SCRATCH / "h2wl-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "h2-wordlit-length assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "h2-wordlit-length link parent compiler")
    _h2wl_parent_state = {
        "name": parent_row[0],
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "stdlib": destination / "stdlib" / "lib",
        "workloads": destination / "benchmarks" / "workloads",
        "compiler": parent_compiler,
    }
    return _h2wl_parent_state


def h2wl_memcheck(binary: Path, label: str, args: list[str] | None = None) -> None:
    valgrind = shutil.which("valgrind")
    require(valgrind is not None, f"{label}: valgrind is required")
    log = SCRATCH / f"h2wl-vg-{re.sub(r'[^A-Za-z0-9_.-]', '_', label)}.log"
    proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99",
        f"--log-file={log}", str(binary), *(args or []),
    ])
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    require(proc.returncode == 0, f"{label}: valgrind rc={proc.returncode}")
    require("ERROR SUMMARY: 0 errors from 0 contexts" in text,
            f"{label}: valgrind errors reported")
    require("Invalid read" not in text and "Invalid write" not in text,
            f"{label}: valgrind invalid read/write")
    match = re.search(r"definitely lost: ([\d,]+) bytes", text)
    if match is not None:
        require(int(match.group(1).replace(",", "")) == 0,
                f"{label}: valgrind definite leak reported")


def require_h2wl_word_wrapper(clif: Path, name: str, *,
                              load64: int, uload32: int, uload16: int,
                              uload8: int, guards: int,
                              constants: tuple[str, ...] = (),
                              label: str) -> None:
    block = range_function_block(clif, name, label)
    require(block.count("; tw3-static-expect") == 1,
            f"{label}: {name} missing tw3-static-expect marker")
    require(" = call " not in block,
            f"{label}: {name} still calls the static-literal helper")
    require(block.count(" = load.i64 ") == load64,
            f"{label}: {name} load.i64 count {block.count(' = load.i64 ')} != {load64}")
    require(block.count(" = uload32.i64 ") == uload32,
            f"{label}: {name} uload32 count {block.count(' = uload32.i64 ')} != {uload32}")
    require(block.count(" = uload16.i64 ") == uload16,
            f"{label}: {name} uload16 count {block.count(' = uload16.i64 ')} != {uload16}")
    require(block.count(" = uload8.i64 ") == uload8,
            f"{label}: {name} uload8 count {block.count(' = uload8.i64 ')} != {uload8}")
    require(block.count(" = icmp slt ") == guards
            and block.count(" = icmp sgt ") == guards,
            f"{label}: {name} guard comparison count != {guards}")
    for constant in constants:
        require(f"iconst.i64 {constant}" in block,
                f"{label}: {name} missing exact literal word {constant}")
    if load64 + uload32 + uload16:
        pending_slt = False
        pending_sgt = False
        word_loads = 0
        for line in block.splitlines():
            if " = icmp slt " in line:
                pending_slt = True
            if " = icmp sgt " in line:
                pending_sgt = True
            if any(op in line for op in (" = load.i64 ", " = uload32.i64 ", " = uload16.i64 ")):
                require(pending_slt and pending_sgt,
                        f"{label}: {name} word load before full guard: {line.strip()}")
                pending_slt = False
                pending_sgt = False
                word_loads += 1
        require(word_loads == load64 + uload32 + uload16,
                f"{label}: {name} word load count mismatch")


def require_h2wl_json_parser_clif(clif: Path, label: str) -> None:
    text = clif.read_text(encoding="utf-8")
    require(text.count("; tw3-static-app") == 7
            and text.count("; tw3-static-expect") == 7,
            f"{label}: static-bytes markers are not 7/7")
    jrec = range_function_block(clif, "jRec", label)
    require(" = load.i64 " in jrec and " = uload32.i64 " in jrec
            and " = uload16.i64 " in jrec,
            f"{label}: jRec missing 8/4/2-byte word compare loads")
    require(" = icmp slt " in jrec and " = icmp sgt " in jrec,
            f"{label}: jRec missing runtime word bound guard")
    require(" = uload8.i64 " in jrec,
            f"{label}: jRec missing guarded byte fallback/tail load")


def suite_h2_wordlit_length() -> None:
    from parent import (build_parity_peers, require_appnum_pair_new,
                         require_appnum_transition, require_confined_transition)

    parent_state = h2_wordlit_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]

    # Guard-page probes; the fixture covers mismatch offsets 0,1,4 and
    # chunk-boundary offsets for 2/4/8-byte loads plus sufficient and
    # insufficient bounds at the protected page edge.
    gp_parent_clif, gp_parent_bin = compile_fixture(
        "h2-wordlit-length/guard_page.talma", "h2wl-guard-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    gp_child_clif, gp_child_bin = compile_fixture(
        "h2-wordlit-length/guard_page.talma", "h2wl-guard-child",
    )
    assert gp_parent_bin is not None and gp_child_bin is not None
    gp_parent = run_command([str(gp_parent_bin)])
    gp_child = run_command([str(gp_child_bin)])
    require(gp_parent.returncode == 0 and gp_child.returncode == 0,
            f"h2wl-guard-page: rc parent={gp_parent.returncode} child={gp_child.returncode}")
    require(gp_parent.stdout == gp_child.stdout == b"guard-page ok\n",
            f"h2wl-guard-page: output parent={gp_parent.stdout!r} child={gp_child.stdout!r}")
    require(clif_marker_count(gp_child_clif, "; tw3-static-expect") == 5,
            "h2wl-guard-page: child marker count != 5")
    require(clif_marker_count(gp_parent_clif, "; tw3-static-expect") == 0,
            "h2wl-guard-page: parent unexpectedly specialized")
    gp_text = gp_child_clif.read_text(encoding="utf-8")
    require(" = load.i64 " in gp_text and " = uload32.i64 " in gp_text
            and " = uload16.i64 " in gp_text,
            "h2wl-guard-page: child missing 8/4/2-byte word loads")
    print(f"restored h2wl-guard-page: parity sha256={digest(gp_child.stdout)}")
    positive("h2wl-guard-page")

    # Short, canary, embedded NUL/escape, and malformed-prefix comparisons.
    sc_parent_clif, sc_parent_bin = compile_fixture(
        "h2-wordlit-length/short_canary.talma", "h2wl-canary-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    sc_child_clif, sc_child_bin = compile_fixture(
        "h2-wordlit-length/short_canary.talma", "h2wl-canary-child",
    )
    assert sc_parent_bin is not None and sc_child_bin is not None
    sc_parent = run_command([str(sc_parent_bin)])
    sc_child = run_command([str(sc_child_bin)])
    require(sc_parent.returncode == 0 and sc_child.returncode == 0,
            f"h2wl-short-canary: rc parent={sc_parent.returncode} child={sc_child.returncode}")
    require(sc_parent.stdout == sc_child.stdout == b"short-canary ok\n",
            f"h2wl-short-canary: output parent={sc_parent.stdout!r} child={sc_child.stdout!r}")
    require(clif_marker_count(sc_child_clif, "; tw3-static-expect") == 3,
            "h2wl-short-canary: child marker count != 3")
    print(f"restored h2wl-short-canary: parity sha256={digest(sc_child.stdout)}")
    positive("h2wl-short-canary")

    # Shape-based positive: arbitrary helper name, 8/4/2-byte and tail/byte
    # fallback literal lengths, exact little-endian word constants.
    wp_parent_clif, wp_parent_bin = compile_fixture(
        "h2-wordlit-length/wordlit_positive.talma", "h2wl-wordlit-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    wp_child_clif, wp_child_bin = compile_fixture(
        "h2-wordlit-length/wordlit_positive.talma", "h2wl-wordlit-child",
    )
    assert wp_parent_bin is not None and wp_child_bin is not None
    wp_parent = run_command([str(wp_parent_bin)])
    wp_child = run_command([str(wp_child_bin)])
    require(wp_parent.returncode == 0 and wp_child.returncode == 0,
            f"h2wl-wordlit: rc parent={wp_parent.returncode} child={wp_child.returncode}")
    require(wp_parent.stdout == wp_child.stdout == b"wordlit-positive ok\n",
            f"h2wl-wordlit: output parent={wp_parent.stdout!r} child={wp_child.stdout!r}")
    require(clif_marker_count(wp_parent_clif, "; tw3-static-expect") == 0,
            "h2wl-wordlit: parent specialized an arbitrary named helper")
    require(clif_marker_count(wp_child_clif, "; tw3-static-expect") == 8,
            "h2wl-wordlit: child marker count != 8")
    require_h2wl_word_wrapper(wp_child_clif, "w8", load64=1, uload32=0, uload16=0,
                              uload8=8, guards=1, constants=("5208208757389214273",),
                              label="h2wl-wordlit")
    require_h2wl_word_wrapper(wp_child_clif, "w4", load64=0, uload32=1, uload16=0,
                              uload8=4, guards=1, constants=("2054781047",),
                              label="h2wl-wordlit")
    require_h2wl_word_wrapper(wp_child_clif, "w2", load64=0, uload32=0, uload16=1,
                              uload8=2, guards=1, constants=("20816",),
                              label="h2wl-wordlit")
    require_h2wl_word_wrapper(wp_child_clif, "w13", load64=1, uload32=1, uload16=0,
                              uload8=14, guards=2, label="h2wl-wordlit")
    require_h2wl_word_wrapper(wp_child_clif, "w6", load64=0, uload32=1, uload16=1,
                              uload8=6, guards=2, label="h2wl-wordlit")
    require_h2wl_word_wrapper(wp_child_clif, "w5", load64=0, uload32=1, uload16=0,
                              uload8=6, guards=1, label="h2wl-wordlit")
    require_h2wl_word_wrapper(wp_child_clif, "w9", load64=1, uload32=0, uload16=0,
                              uload8=10, guards=1, label="h2wl-wordlit")
    require_h2wl_word_wrapper(wp_child_clif, "w1", load64=0, uload32=0, uload16=0,
                              uload8=2, guards=0, label="h2wl-wordlit")
    print(f"restored h2wl-wordlit-positive: parity sha256={digest(wp_child.stdout)} word widths 8/4/2 + tail ok")
    positive("h2wl-wordlit-positive")

    # Fallback arms.
    fu_parent_clif, fu_parent_bin = compile_fixture(
        "h2-wordlit-length/fallback_unguarded.talma", "h2wl-fallback-unguarded-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    fu_child_clif, fu_child_bin = compile_fixture(
        "h2-wordlit-length/fallback_unguarded.talma", "h2wl-fallback-unguarded-child",
    )
    assert fu_parent_bin is not None and fu_child_bin is not None
    require(fu_parent_clif.read_bytes() == fu_child_clif.read_bytes(),
            "h2wl-fallback-unguarded: child CLIF differs from parent")
    fu_proc_p = run_command([str(fu_parent_bin)])
    fu_proc_c = run_command([str(fu_child_bin)])
    require(fu_proc_p.returncode == 0 and fu_proc_c.returncode == 0
            and fu_proc_p.stdout == fu_proc_c.stdout == b"fallback-unguarded ok\n",
            "h2wl-fallback-unguarded: parent/child output mismatch")
    require(clif_marker_count(fu_child_clif, "; tw3-static-expect") == 1,
            "h2wl-fallback-unguarded: missing byte static-expect marker")
    fu_main = range_function_block(fu_child_clif, "main", "h2wl-fallback-unguarded")
    require(" = uload8.i64 " in fu_main
            and " = uload16.i64 " not in fu_main
            and " = uload32.i64 " not in fu_main
            and " = load.i64 " not in fu_main,
            "h2wl-fallback-unguarded: main did not keep byte-only static-expect CLIF")
    print(f"restored h2wl-fallback-unguarded: CLIF byte-identical parity sha256={digest(fu_proc_c.stdout)}")
    positive("h2wl-fallback-unguarded")

    fs_parent_clif, fs_parent_bin = compile_fixture(
        "h2-wordlit-length/fallback_shape.talma", "h2wl-fallback-shape-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    fs_child_clif, fs_child_bin = compile_fixture(
        "h2-wordlit-length/fallback_shape.talma", "h2wl-fallback-shape-child",
    )
    assert fs_parent_bin is not None and fs_child_bin is not None
    require(fs_parent_clif.read_bytes() == fs_child_clif.read_bytes(),
            "h2wl-fallback-shape: child CLIF differs from parent")
    fs_proc_p = run_command([str(fs_parent_bin)])
    fs_proc_c = run_command([str(fs_child_bin)])
    require(fs_proc_p.returncode == 0 and fs_proc_c.returncode == 0
            and fs_proc_p.stdout == fs_proc_c.stdout == b"fallback-shape ok\n",
            "h2wl-fallback-shape: parent/child output mismatch")
    require(clif_marker_count(fs_child_clif, "; tw3-static-expect") == 0,
            "h2wl-fallback-shape: different shape was specialized")
    fs_main = range_function_block(fs_child_clif, "main", "h2wl-fallback-shape")
    require(" = call " in fs_main,
            "h2wl-fallback-shape: different shape did not keep generic call")
    print(f"restored h2wl-fallback-shape: generic path CLIF byte-identical parity sha256={digest(fs_proc_c.stdout)}")
    positive("h2wl-fallback-shape")

    fn_parent_clif, fn_parent_bin = compile_fixture(
        "h2-wordlit-length/fallback_nonunique.talma", "h2wl-fallback-nonunique-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    fn_child_clif, fn_child_bin = compile_fixture(
        "h2-wordlit-length/fallback_nonunique.talma", "h2wl-fallback-nonunique-child",
    )
    assert fn_parent_bin is not None and fn_child_bin is not None
    require(fn_parent_clif.read_bytes() == fn_child_clif.read_bytes(),
            "h2wl-fallback-nonunique: child CLIF differs from parent")
    fn_proc_p = run_command([str(fn_parent_bin)])
    fn_proc_c = run_command([str(fn_child_bin)])
    require(fn_proc_p.returncode == 0 and fn_proc_c.returncode == 0
            and fn_proc_p.stdout == fn_proc_c.stdout == b"fallback-nonunique ok\n",
            "h2wl-fallback-nonunique: parent/child output mismatch")
    require(clif_marker_count(fn_child_clif, "; tw3-static-expect") == 0,
            "h2wl-fallback-nonunique: repeated literal was specialized")
    for wrapper in ("useA", "useB"):
        block = range_function_block(fn_child_clif, wrapper, "h2wl-fallback-nonunique")
        require(" = call " in block,
                f"h2wl-fallback-nonunique: {wrapper} did not keep generic call")
    print(f"restored h2wl-fallback-nonunique: generic path CLIF byte-identical parity sha256={digest(fn_proc_c.stdout)}")
    positive("h2wl-fallback-nonunique")

    # Existing tw3 provenance/byte-loop CLIF remains unchanged against the
    # immediate parent.
    for name in H2_WORDLIT_PROVENANCE:
        link = name != "tw3_external"
        pclif, pbin = compile_fixture(
            f"tw3/{name}.talma", f"h2wl-prov-{name}-parent",
            compiler=parent_compiler, lib=parent_lib, link=link,
        )
        cclif, cbin = compile_fixture(
            f"tw3/{name}.talma", f"h2wl-prov-{name}-child", link=link,
        )
        if name == "tw3_shape_temp":
            require_tw3_shape_temp_clif_transition(
                pclif.read_bytes(), cclif.read_bytes(), f"h2wl-prov-{name}"
            )
            clif_detail = "CLIF prelude talmaStrCopy trap-chain transition"
        else:
            require(pclif.read_bytes() == cclif.read_bytes(),
                    f"h2wl-prov-{name}: child CLIF differs from parent")
            clif_detail = "CLIF byte-identical"
        if name != "tw3_external":
            assert pbin is not None and cbin is not None
            pproc = run_command([str(pbin)])
            cproc = run_command([str(cbin)])
            require(pproc.returncode == 0 and cproc.returncode == 0
                    and pproc.stdout == cproc.stdout,
                    f"h2wl-prov-{name}: parent/child output mismatch")
        print(f"restored h2wl-prov-{name}: {clif_detail}")
        positive(f"h2wl-prov-{name}")

    # Fixed probe k14 parent/child CLIF and output byte-identical.
    probe_parent_clif, probe_parent_bin = compile_fixture(
        "current/k14_select_probe.talma", "h2wl-fixed-probe-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    probe_child_clif, probe_child_bin = compile_fixture(
        "current/k14_select_probe.talma", "h2wl-fixed-probe-child",
    )
    assert probe_parent_bin is not None and probe_child_bin is not None
    probe_parent_proc = run_command([str(probe_parent_bin)])
    probe_child_proc = run_command([str(probe_child_bin)])
    require(probe_parent_proc.returncode == 0 and probe_child_proc.returncode == 0
            and probe_parent_proc.stdout == probe_child_proc.stdout,
            "h2wl-fixed-probe: parent/child output mismatch")
    require(probe_parent_clif.read_bytes() == probe_child_clif.read_bytes(),
            "h2wl-fixed-probe: child CLIF differs from parent")
    print(f"restored h2wl-fixed-probe: CLIF byte-identical parity sha256={digest(probe_child_proc.stdout)}")
    positive("h2wl-fixed-probe")

    # Five-workload CLIF and five-way output parity at all three official sizes.
    child_json_filter_binary: Path | None = None
    for name, sizes in H2_DIGIT_FUSE_WORKLOAD_SIZES.items():
        parent_source = parent_state["workloads"] / name / f"{name}.talma"
        child_source = ROOT / "benchmarks" / "workloads" / name / f"{name}.talma"
        parent_clif, parent_bin = compile_source(
            parent_source, f"h2wl-workload-{name}-parent",
            compiler=parent_compiler, include_roots=[parent_state["stdlib"]],
        )
        child_clif, child_bin = compile_source(
            child_source, f"h2wl-workload-{name}-child",
            compiler=COMPILER,
            include_roots=[ROOT / "stdlib" / "lib", ROOT / "collections" / "lib"],
        )
        assert parent_bin is not None and child_bin is not None
        from parent import normalize_child_raw_workload
        child_norm = SCRATCH / f"h2wl-workload-{name}-child-norm.clif"
        child_norm.write_bytes(normalize_child_raw_workload(
            parent_clif.read_bytes(), child_clif.read_bytes(), name
        ))
        if name == "json_filter":
            parent_bytes = parent_clif.read_bytes()
            child_bytes = child_norm.read_bytes()
            require_confined_transition(
                parent_bytes, child_bytes,
                H2_WORDLIT_ALLOWED_WORKLOAD | {"appNum"}, f"h2wl-workload-{name}",
            )
            require_appnum_pair_new(parent_bytes, child_bytes, f"h2wl-workload-{name}")
            require_h2wl_json_parser_clif(child_norm, "h2wl-workload-json_filter")
            require_range_lowered(parent_clif, ("jNumGo", "jHex4"), "h2wl-json-parent")
            require_range_lowered(child_norm, ("jNumGo", "jHex4"), "h2wl-json-child")
            child_json_filter_binary = child_bin
            print("restored h2wl-workload-json_filter: CLIF differs only in length-guarded parser and one-pass appNum; markers 7/7 and range-check preserved")
        else:
            require_appnum_transition(
                parent_clif.read_bytes(), child_norm.read_bytes(),
                f"h2wl-workload-{name}",
            )
            print(f"restored h2wl-workload-{name}: CLIF differs only in appNum")
        positive(f"h2wl-workload-{name}-clif")
        peers = build_parity_peers(name, ROOT, f"h2wl-peer-{name}")
        tree_paths: dict[int, Path] = {}
        if name == "dir_walk":
            for size in sizes:
                tree = SCRATCH / f"h2-tree-{size}"
                if not tree.exists():
                    h2_digit_write_tree(tree, size)
                tree_paths[size] = tree
        for size in sizes:
            args = [str(tree_paths[size])] if name == "dir_walk" else [str(size)]
            runs = {
                "talma-parent": run_command([str(parent_bin), *args]),
                "talma": run_command([str(child_bin), *args]),
                "c0": run_command([str(peers["c0"]), *args]),
                "c2": run_command([str(peers["c2"]), *args]),
                "rust": run_command([str(peers["rust"]), *args]),
            }
            for impl, proc in runs.items():
                require(proc.returncode == 0,
                        f"h2wl-workload-{name}: {impl} rc={proc.returncode} at size {size}")
            reference = runs["talma-parent"].stdout
            for impl, proc in runs.items():
                require(proc.stdout == reference,
                        f"h2wl-workload-{name}: {impl} output differs at size {size}")
            print(f"restored h2wl-workload-{name}: size={size} five-way parity sha256={digest(reference)}")
            positive(f"h2wl-workload-{name}-{size}")

    assert child_json_filter_binary is not None

    # Strict memcheck arms and canary/trap fixtures.
    h2wl_memcheck(wp_child_bin, "h2wl-memcheck-wordlit")
    positive("h2wl-memcheck-wordlit")
    h2wl_memcheck(fu_child_bin, "h2wl-memcheck-fallback")
    positive("h2wl-memcheck-fallback")
    h2wl_memcheck(fs_child_bin, "h2wl-memcheck-fallback-shape")
    positive("h2wl-memcheck-fallback-shape")
    h2wl_memcheck(fn_child_bin, "h2wl-memcheck-fallback-nonunique")
    positive("h2wl-memcheck-fallback-nonunique")
    h2wl_memcheck(gp_child_bin, "h2wl-memcheck-guard-page")
    positive("h2wl-memcheck-guard-page")
    h2wl_memcheck(sc_child_bin, "h2wl-memcheck-short-canary")
    positive("h2wl-memcheck-short-canary")
    h2wl_memcheck(child_json_filter_binary, "h2wl-memcheck-json-filter", ["100000"])
    positive("h2wl-memcheck-json-filter")

    # Fire-on-fault mutations: each mutant compiler builds, each target
    # fixture compiles/assembles/links, and the runtime or CLIF arm rejects it.
    def reject_compiler_mutant(tag: str, old: str, new: str, fixture_rel: str,
                               expected_stdout: bytes, *,
                               check_clif=None) -> None:
        mutant = fault_compiler_edits([("lib/cmp/emit.talma", old, new)], tag)
        clif, binary = compile_fixture(fixture_rel, f"{tag}-run", compiler=mutant)
        assert binary is not None
        proc = run_command([str(binary)])
        rejected = proc.returncode != 0 or proc.stdout != expected_stdout
        clif_rejected = False
        if check_clif is not None:
            try:
                check_clif(clif)
            except RestoredError:
                clif_rejected = True
        require(rejected or clif_rejected, f"{tag}: mutant was accepted")
        fault(tag)
        print(f"restored {tag}: rejected (rc={proc.returncode} clif_rejected={clif_rejected})")

    reject_compiler_mutant(
        "h2wl-fault-remove-guard",
        "(let c2f (cwiIcmp cw6 (addrOf clCmpSgt) sum limitV)",
        "(let c2f (cwiIcmp cw6 (addrOf clCmpSgt) sum sum)",
        "h2-wordlit-length/guard_page.talma", b"guard-page ok\n",
    )
    reject_compiler_mutant(
        "h2wl-fault-off-by-one",
        "(let c2f (cwiIcmp cw6 (addrOf clCmpSgt) sum limitV)",
        "(let c2f (let limP (staticAddConst cw6 limitV 1) (cwiIcmp cw6 (addrOf clCmpSgt) sum limP))",
        "h2-wordlit-length/guard_page.talma", b"guard-page ok\n",
    )
    reject_compiler_mutant(
        "h2wl-fault-wrong-width",
        "(if (icmpEq w 2) (addrOf clUload16Sp)",
        "(if (icmpEq w 2) (addrOf clLoadI64Sp)",
        "h2-wordlit-length/guard_page.talma", b"guard-page ok\n",
    )
    reject_compiler_mutant(
        "h2wl-fault-wrong-const",
        "(if (icmpEq w 8) (staticAppWord64 bp k)",
        "(if (icmpEq w 8) (staticAppWord64 bp (iadd k 1))",
        "h2-wordlit-length/wordlit_positive.talma", b"wordlit-positive ok\n",
        check_clif=lambda clif: require_h2wl_word_wrapper(
            clif, "w8", load64=1, uload32=0, uload16=0, uload8=8, guards=1,
            constants=("5208208757389214273",), label="h2wl-fault-wrong-const",
        ),
    )
    reject_compiler_mutant(
        "h2wl-fault-wrong-result",
        "(let lc (cwiIconst cw L)",
        "(let lc (cwiIconst cw (iadd L 1))",
        "h2-wordlit-length/wordlit_positive.talma", b"wordlit-positive ok\n",
    )

    # Source-side off-by-one bound on the guarded helper is rejected by the
    # guard-page probe.
    source = fixture("h2-wordlit-length/guard_page.talma")
    text = source.read_text(encoding="utf-8")
    old_guard = "(if (icmpGe (iadd i k) limit)"
    require(text.count(old_guard) == 1,
            "h2wl-fault-source-off-by-one: mutation did not match once")
    mutated = SCRATCH / "h2wl-guard-source-offbyone.talma"
    mutated.write_text("(trusted)\n" + text.replace(old_guard, "(if (icmpGt (iadd i k) limit)", 1), encoding="utf-8")
    _, mutated_bin = compile_source(
        mutated, "h2wl-fault-source-off-by-one-run",
        compiler=COMPILER, include_roots=[ROOT / "stdlib" / "lib"],
    )
    assert mutated_bin is not None
    mutated_proc = run_command([str(mutated_bin)])
    require(mutated_proc.returncode != 0 or mutated_proc.stdout != b"guard-page ok\n",
            "h2wl-fault-source-off-by-one: mutated helper was accepted")
    fault("h2wl-fault-source-off-by-one")
    print(f"restored h2wl-fault-source-off-by-one: rejected (rc={mutated_proc.returncode})")



_h2op_parent_state: dict | None = None


def h2_onepass_parent_state() -> dict:
    global _h2op_parent_state
    if _h2op_parent_state is not None:
        return _h2op_parent_state
    table = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    require(len(table) >= 3, "h2-digit-onepass: ledger table has no parent row")
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table[2:]]
    require(len(rows) >= 2, "h2-digit-onepass: ledger has no parent tier row")
    matches = [i for i, row in enumerate(rows) if row[0] == "h2-digit-onepass"]
    require(len(matches) == 1, "h2-digit-onepass: ledger has no unique h2-digit-onepass row")
    child_index = matches[0]
    require(child_index >= 1, "h2-digit-onepass: ledger row has no parent tier row")
    child_row = rows[child_index]
    parent_row = rows[child_index - 1]
    require(parent_row[0] == "h2-wordlit-length",
            f"h2-digit-onepass: ledger parent tier is {parent_row[0]!r}")
    child_ref = run_command(["git", "rev-parse", "--verify", "tier/h2-digit-onepass^{commit}"], cwd=ROOT)
    require_ok(child_ref, "h2-digit-onepass resolve child tag")
    child_commit = child_ref.stdout.decode().strip()
    child_seed_proc = run_command(["git", "show", f"{child_commit}:current/frozen.clif"], cwd=ROOT)
    require_ok(child_seed_proc, "h2-digit-onepass read child seed")
    child_seed = child_seed_proc.stdout
    require(
        child_row[2].isdigit()
        and int(child_row[2]) == len(child_seed)
        and child_row[3] == digest(child_seed),
        "h2-digit-onepass: ledger row seed does not match tier/h2-digit-onepass seed",
    )
    ref = f"tier/{parent_row[0]}^{{commit}}"
    resolved = run_command(["git", "rev-parse", "--verify", ref], cwd=ROOT)
    require_ok(resolved, "h2-digit-onepass resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    destination = SCRATCH / "h2op-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "h2-digit-onepass materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "h2-digit-onepass: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == int(parent_row[2]),
            "h2-digit-onepass: parent seed size mismatch")
    require(digest(parent_bytes) == parent_row[3],
            "h2-digit-onepass: parent seed sha256 mismatch")
    parent_obj = SCRATCH / "h2op-parent-compiler.o"
    parent_compiler = SCRATCH / "h2op-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "h2-digit-onepass assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "h2-digit-onepass link parent compiler")
    _h2op_parent_state = {
        "name": parent_row[0],
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "stdlib": destination / "stdlib" / "lib",
        "workloads": destination / "benchmarks" / "workloads",
        "compiler": parent_compiler,
    }
    return _h2op_parent_state


def require_h2op_onepass_appnum(clif: Path, name: str, label: str) -> None:
    from parent import require_appnum_new_form
    block = range_function_block(clif, name, label)
    require_appnum_new_form(block.encode("utf-8"), label)


def require_h2op_parent_fused(clif: Path, name: str, label: str) -> None:
    block = range_function_block(clif, name, label)
    require(" = call " not in block, f"{label}: parent appNum still calls helpers")
    require(" = srem " in block and " = sdiv " in block,
            f"{label}: parent fused appNum missing digit lanes")
    require(" = load.i8 " in block and block.count("store.i8 ") >= 2,
            f"{label}: parent fused appNum missing swap lanes")
    require("iconst.i64 99999999" not in block,
            f"{label}: parent already carries bounded one-pass guard")


def suite_h2_digit_onepass() -> None:
    from parent import build_parity_peers, require_appnum_transition, require_confined_transition

    parent_state = h2_onepass_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]

    # Edge/canary fixture: 0, single digits, 8/9-digit boundaries, 10/16/17/18/19
    # digit values, negatives, INT64_MIN, INT64_MAX, and multiple at offsets with
    # 0x5A canary bytes outside [at, end).
    edge_parent_clif, edge_parent_bin = compile_fixture(
        "h2-digit-onepass/onepass_edges.talma", "h2op-edge-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    edge_child_clif, edge_child_bin = compile_fixture(
        "h2-digit-onepass/onepass_edges.talma", "h2op-edge-child",
    )
    assert edge_parent_bin is not None and edge_child_bin is not None
    edge_parent_proc = run_command([str(edge_parent_bin)])
    edge_child_proc = run_command([str(edge_child_bin)])
    require(edge_parent_proc.returncode == 0 and edge_child_proc.returncode == 0,
            f"h2op-edge: rc parent={edge_parent_proc.returncode} child={edge_child_proc.returncode}")
    require(edge_parent_proc.stdout == edge_child_proc.stdout,
            "h2op-edge: parent/child output differs")
    require(b"9223372036854775807" in edge_child_proc.stdout,
            "h2op-edge: expected INT64_MAX output missing")
    require(b"99999999 100000000" in edge_child_proc.stdout,
            "h2op-edge: expected 8/9-digit boundary output missing")
    require_h2op_parent_fused(edge_parent_clif, "appNum", "h2op-edge-parent")
    require_h2op_onepass_appnum(edge_child_clif, "appNum", "h2op-edge-child")
    print(f"restored h2op-edge: parity sha256={digest(edge_child_proc.stdout)} canary ok")
    positive("h2op-edge")

    # Guard-page probe: in-bounds backwards writes end exactly at the PROT_NONE
    # boundary without faulting or writing past the payload.
    gp_parent_clif, gp_parent_bin = compile_fixture(
        "h2-digit-onepass/guard_page.talma", "h2op-guard-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    gp_child_clif, gp_child_bin = compile_fixture(
        "h2-digit-onepass/guard_page.talma", "h2op-guard-child",
    )
    assert gp_parent_bin is not None and gp_child_bin is not None
    gp_parent = run_command([str(gp_parent_bin)])
    gp_child = run_command([str(gp_child_bin)])
    require(gp_parent.returncode == 0 and gp_child.returncode == 0,
            f"h2op-guard-page: rc parent={gp_parent.returncode} child={gp_child.returncode}")
    require(gp_parent.stdout == gp_child.stdout == b"guard-page-bound ok\n",
            f"h2op-guard-page: output parent={gp_parent.stdout!r} child={gp_child.stdout!r}")
    require_h2op_onepass_appnum(gp_child_clif, "appNum", "h2op-guard-child")
    print(f"restored h2op-guard-page: boundary writes safe parity sha256={digest(gp_child.stdout)}")
    positive("h2op-guard-page")

    # Trap probes: null and page-end writes match parent SIGSEGV exit status.
    for probe in ("trap_null", "trap_page_end"):
        _, pbin = compile_fixture(
            f"h2-digit-onepass/{probe}.talma", f"h2op-{probe}-parent",
            compiler=parent_compiler, lib=parent_lib,
        )
        _, cbin = compile_fixture(
            f"h2-digit-onepass/{probe}.talma", f"h2op-{probe}-child",
        )
        assert pbin is not None and cbin is not None
        pproc = run_command([str(pbin)])
        cproc = run_command([str(cbin)])
        require(pproc.returncode in (-11, 139) and cproc.returncode in (-11, 139)
                and pproc.returncode == cproc.returncode,
                f"h2op-{probe}: rc parent={pproc.returncode} child={cproc.returncode}")
        print(f"restored h2op-{probe}: trap rc={cproc.returncode} matches parent")
        positive(f"h2op-{probe}")

    # Non-matching callee fallback keeps parent-identical generic CLIF and output.
    fb_parent_clif, fb_parent_bin = compile_fixture(
        "h2-digit-onepass/fallback.talma", "h2op-fallback-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    fb_child_clif, fb_child_bin = compile_fixture(
        "h2-digit-onepass/fallback.talma", "h2op-fallback-child",
    )
    assert fb_parent_bin is not None and fb_child_bin is not None
    require(fb_parent_clif.read_bytes() == fb_child_clif.read_bytes(),
            "h2op-fallback: child CLIF differs from parent on non-matching callee")
    require_h2_generic_appnum(fb_child_clif, "h2op-fallback-child")
    fb_parent_proc = run_command([str(fb_parent_bin)])
    fb_child_proc = run_command([str(fb_child_bin)])
    require(fb_parent_proc.returncode == 0 and fb_child_proc.returncode == 0
            and fb_parent_proc.stdout == fb_child_proc.stdout,
            "h2op-fallback: parent/child output mismatch")
    print(f"restored h2op-fallback: CLIF byte-identical parity sha256={digest(fb_child_proc.stdout)}")
    positive("h2op-fallback")

    # Shape-based positive with arbitrary function names proves the new form
    # fires on matching shapes without name or workload checks.
    pos_parent_clif, pos_parent_bin = compile_fixture(
        "h2-digit-onepass/onepass_positive.talma", "h2op-positive-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    pos_child_clif, pos_child_bin = compile_fixture(
        "h2-digit-onepass/onepass_positive.talma", "h2op-positive-child",
    )
    assert pos_parent_bin is not None and pos_child_bin is not None
    pos_parent_proc = run_command([str(pos_parent_bin)])
    pos_child_proc = run_command([str(pos_child_bin)])
    require(pos_parent_proc.returncode == 0 and pos_child_proc.returncode == 0
            and pos_parent_proc.stdout == pos_child_proc.stdout,
            "h2op-positive: parent/child output mismatch")
    require_h2op_parent_fused(pos_parent_clif, "fmtNum", "h2op-positive-parent")
    require_h2op_onepass_appnum(pos_child_clif, "fmtNum", "h2op-positive-child")
    print(f"restored h2op-positive: arbitrary names one-pass structural form parity sha256={digest(pos_child_proc.stdout)}")
    positive("h2op-positive")

    # Ten tw3 provenance fixtures keep byte-identical CLIF and behavior.
    for name in H2_DIGIT_FUSE_PROVENANCE:
        link = name != "tw3_external"
        pclif, pbin = compile_fixture(
            f"tw3/{name}.talma", f"h2op-prov-{name}-parent",
            compiler=parent_compiler, lib=parent_lib, link=link,
        )
        cclif, cbin = compile_fixture(
            f"tw3/{name}.talma", f"h2op-prov-{name}-child", link=link,
        )
        if name == "tw3_shape_temp":
            require_tw3_shape_temp_clif_transition(
                pclif.read_bytes(), cclif.read_bytes(), f"h2op-prov-{name}"
            )
            clif_detail = "CLIF prelude talmaStrCopy trap-chain transition"
        else:
            require(pclif.read_bytes() == cclif.read_bytes(),
                    f"h2op-prov-{name}: child CLIF differs from parent")
            clif_detail = "CLIF byte-identical"
        if name == "tw3_external":
            for side, obj in (("parent", pbin), ("child", cbin)):
                assert obj is not None
                link_proc = run_command([
                    "cc", "-o", str(SCRATCH / f"h2op-prov-{name}-{side}"), str(obj),
                ])
                require(link_proc.returncode != 0 and b"extLit" in link_proc.stderr,
                        f"h2op-prov-{name}: {side} link did not fail on unresolved extLit")
            detail = "unresolved extLit link failure on both sides"
        else:
            assert pbin is not None and cbin is not None
            pproc = run_command([str(pbin)])
            cproc = run_command([str(cbin)])
            require(pproc.returncode == 0 and cproc.returncode == 0
                    and pproc.stdout == cproc.stdout,
                    f"h2op-prov-{name}: parent/child output mismatch")
            detail = f"parity sha256={digest(cproc.stdout)}"
        print(f"restored h2op-prov-{name}: {clif_detail}, {detail}")
        positive(f"h2op-prov-{name}")

    # Fixed probe keeps parent-identical CLIF and output.
    probe_parent_clif, probe_parent_bin = compile_fixture(
        "current/k14_select_probe.talma", "h2op-fixed-probe-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    probe_child_clif, probe_child_bin = compile_fixture(
        "current/k14_select_probe.talma", "h2op-fixed-probe-child",
    )
    assert probe_parent_bin is not None and probe_child_bin is not None
    probe_parent_proc = run_command([str(probe_parent_bin)])
    probe_child_proc = run_command([str(probe_child_bin)])
    require(probe_parent_proc.returncode == 0 and probe_child_proc.returncode == 0
            and probe_parent_proc.stdout == probe_child_proc.stdout,
            "h2op-fixed-probe: parent/child output mismatch")
    require(probe_parent_clif.read_bytes() == probe_child_clif.read_bytes(),
            "h2op-fixed-probe: child CLIF differs from parent")
    print(f"restored h2op-fixed-probe: CLIF byte-identical parity sha256={digest(probe_child_proc.stdout)}")
    positive("h2op-fixed-probe")

    # Five-workload CLIF transition limited to appNum and five-way output parity.
    child_json_filter_binary: Path | None = None
    for name, sizes in H2_DIGIT_FUSE_WORKLOAD_SIZES.items():
        parent_source = parent_state["workloads"] / name / f"{name}.talma"
        child_source = ROOT / "benchmarks" / "workloads" / name / f"{name}.talma"
        parent_clif, parent_bin = compile_source(
            parent_source, f"h2op-workload-{name}-parent",
            compiler=parent_compiler, include_roots=[parent_state["stdlib"]],
        )
        child_clif, child_bin = compile_source(
            child_source, f"h2op-workload-{name}-child",
            compiler=COMPILER,
            include_roots=[ROOT / "stdlib" / "lib", ROOT / "collections" / "lib"],
        )
        assert parent_bin is not None and child_bin is not None
        from parent import normalize_child_raw_workload
        child_norm = SCRATCH / f"h2op-workload-{name}-child-norm.clif"
        child_norm.write_bytes(normalize_child_raw_workload(
            parent_clif.read_bytes(), child_clif.read_bytes(), name
        ))
        if name == "json_filter":
            require_confined_transition(
                parent_clif.read_bytes(), child_norm.read_bytes(),
                frozenset({"appNum", "jExpect", "jRec", "jArrayGo", "main"}),
                f"h2op-workload-{name}",
            )
        else:
            require_appnum_transition(
                parent_clif.read_bytes(), child_norm.read_bytes(),
                f"h2op-workload-{name}",
            )
        require_h2op_parent_fused(parent_clif, "appNum", f"h2op-workload-{name}-parent")
        require_h2op_onepass_appnum(child_norm, "appNum", f"h2op-workload-{name}-child")
        if name == "json_filter":
            text = child_norm.read_text(encoding="utf-8")
            require(text.count("; tw3-static-app") == 7
                    and text.count("; tw3-static-expect") == 7,
                    "h2op-workload-json_filter: static-bytes markers are not 7/7")
            require_range_lowered(child_norm, ("jNumGo", "jHex4"), "h2op-json-child")
            child_json_filter_binary = child_bin
        print(f"restored h2op-workload-{name}: CLIF differs only in one-pass appNum")
        positive(f"h2op-workload-{name}-clif")
        peers = build_parity_peers(name, ROOT, f"h2op-peer-{name}")
        tree_paths: dict[int, Path] = {}
        if name == "dir_walk":
            for size in sizes:
                tree = SCRATCH / f"h2op-tree-{size}"
                if not tree.exists():
                    h2_digit_write_tree(tree, size)
                tree_paths[size] = tree
        for size in sizes:
            args = [str(tree_paths[size])] if name == "dir_walk" else [str(size)]
            runs = {
                "talma-parent": run_command([str(parent_bin), *args]),
                "talma": run_command([str(child_bin), *args]),
                "c0": run_command([str(peers["c0"]), *args]),
                "c2": run_command([str(peers["c2"]), *args]),
                "rust": run_command([str(peers["rust"]), *args]),
            }
            for impl, proc in runs.items():
                require(proc.returncode == 0,
                        f"h2op-workload-{name}: {impl} rc={proc.returncode} at size {size}")
            reference = runs["talma-parent"].stdout
            for impl, proc in runs.items():
                require(proc.stdout == reference,
                        f"h2op-workload-{name}: {impl} output differs at size {size}")
            print(f"restored h2op-workload-{name}: size={size} five-way parity sha256={digest(reference)}")
            positive(f"h2op-workload-{name}-{size}")

    assert child_json_filter_binary is not None

    # Strict memcheck arms and the retained layout definite-lost parity arm.
    valgrind_clean(edge_child_bin, "h2op-memcheck-edges")
    positive("h2op-memcheck-edges")
    valgrind_clean(fb_child_bin, "h2op-memcheck-fallback")
    positive("h2op-memcheck-fallback")
    valgrind_clean(child_json_filter_binary, "h2op-memcheck-json-filter", args=["100000"])
    positive("h2op-memcheck-json-filter")
    layout_parent_clif, layout_parent_bin = compile_fixture(
        "s1/layout.talma", "h2op-layout-parent", compiler=parent_compiler, lib=parent_lib,
    )
    layout_child_clif, layout_child_bin = compile_fixture(
        "s1/layout.talma", "h2op-layout-child",
    )
    assert layout_parent_bin is not None and layout_child_bin is not None
    layout_parent_proc = run_command([str(layout_parent_bin)])
    layout_child_proc = run_command([str(layout_child_bin)])
    require(layout_parent_proc.returncode == 0 and layout_child_proc.returncode == 0
            and layout_parent_proc.stdout == layout_child_proc.stdout,
            "h2op-layout: parent/child output mismatch")
    parent_status = h2_digit_layout_leak_status(layout_parent_bin, "h2op-parent")
    child_status = h2_digit_layout_leak_status(layout_child_bin, "h2op-child")
    require(parent_status[0] == 99 and child_status[0] == 99,
            f"h2op-layout: leak exit codes parent={parent_status[0]} child={child_status[0]}")
    require(parent_status[1] == child_status[1] and parent_status[2] == child_status[2],
            "h2op-layout: definite-lost status differs between parent and child")
    require(parent_status[1] > 0 and parent_status[2] > 0,
            "h2op-layout: expected pre-existing definite-lost block is absent")
    print(
        "restored h2op-layout-leak: identical parent/child talmaStrCopy definite-lost "
        f"{parent_status[1]} bytes in {parent_status[2]} blocks"
    )
    positive("h2op-layout-leak-parity")

    # Fire-on-fault mutations: each mutant compiles, assembles, links, and the
    # edge/canary positive arm rejects its runtime output.
    def reject_onepass_mutant(tag: str, old: str, new: str, fixture_rel: str,
                              expected_stdout: bytes) -> None:
        mutant = fault_compiler_edits([("lib/cmp/emit.talma", old, new)], tag)
        clif, binary = compile_fixture(fixture_rel, f"{tag}-run", compiler=mutant)
        assert binary is not None
        proc = run_command([str(binary)])
        rejected = proc.returncode != 0 or proc.stdout != expected_stdout
        require(rejected, f"{tag}: mutant was accepted")
        fault(tag)
        print(f"restored {tag}: rejected (rc={proc.returncode} stdout_differs={proc.stdout != expected_stdout})")

    reject_onepass_mutant(
        "h2op-fault-digit-width",
        "100000 (listGet nodeB 1)",
        "1000000 (listGet nodeB 1)",
        "h2-digit-onepass/onepass_edges.talma", edge_child_proc.stdout,
    )
    reject_onepass_mutant(
        "h2op-fault-negative-guard",
        "(let cmp (cwiIcmp cw0 (addrOf rangeCheckUleName) nV maxV)",
        "(let cmp (cwiIcmp cw0 (addrOf clCmpSle) nV maxV)",
        "h2-digit-onepass/onepass_edges.talma", edge_child_proc.stdout,
    )
    reject_onepass_mutant(
        "h2op-fault-store-offset",
        "(let cw4 (cwiStoreOff cw (addrOf clStoreI8Sp) b destV pos)",
        "(let cw4 (cwiStoreOff cw (addrOf clStoreI8Sp) b destV (iadd pos 1))",
        "h2-digit-onepass/onepass_edges.talma", edge_child_proc.stdout,
    )
    reject_onepass_mutant(
        "h2op-fault-single-digit-exit",
        "(let lc (cwiIconst cw3 L)",
        "(let lc (cwiIconst cw3 (iadd L 1))",
        "h2-digit-onepass/onepass_edges.talma", edge_child_proc.stdout,
    )
    reject_onepass_mutant(
        "h2op-fault-zero-exit",
        "  (let cw0 (cwcBlockHeader cw zeroB)\n    (let addr (cwiBinop cw0 (addrOf clIaddSp) pV atV)\n      (let c48 (cwiIconst cw0 48)",
        "  (let cw0 (cwcBlockHeader cw zeroB)\n    (let addr (cwiBinop cw0 (addrOf clIaddSp) pV atV)\n      (let c48 (cwiIconst cw0 49)",
        "h2-digit-onepass/onepass_edges.talma", edge_child_proc.stdout,
    )


_h2num_parent_state: dict | None = None


def h2_num_parent_state() -> dict:
    global _h2num_parent_state
    if _h2num_parent_state is not None:
        return _h2num_parent_state
    resolved = run_command(
        ["git", "rev-parse", "--verify", "tier/h2-digit-onepass^{commit}"], cwd=ROOT,
    )
    require_ok(resolved, "h2-num-inline resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    destination = SCRATCH / "h2num-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "h2-num-inline materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "h2-num-inline: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == 1700235, "h2-num-inline: parent seed size mismatch")
    require(digest(parent_bytes) == "ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d",
            "h2-num-inline: parent seed sha256 mismatch")
    parent_obj = SCRATCH / "h2num-parent-compiler.o"
    parent_compiler = SCRATCH / "h2num-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "h2-num-inline assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "h2-num-inline link parent compiler")
    _h2num_parent_state = {
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "stdlib": destination / "stdlib" / "lib",
        "compiler": parent_compiler,
    }
    return _h2num_parent_state


def h2num_inline_loop_blocks(clif: Path, function: str, label: str) -> int:
    block = range_function_block(clif, function, label)
    parts = re.findall(
        r"^(block\d+)(?:\([^)]*\))?:\n((?:[ \t]+.*\n?)*)", block, re.M
    )
    return sum(
        1 for _, body in parts
        if (" = uload8.i64 " in body and " = isub " in body
            and " = icmp ule " in body and "brif " in body)
    )


def h2num_call_count(clif: Path, function: str, label: str) -> int:
    block = range_function_block(clif, function, label)
    return len(re.findall(r" = call fn\d+\(", block))


def suite_h2_num_inline() -> None:
    from behavior import BehaviorError

    parent_state = h2_num_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]

    # Positive arbitrary-name fixture: readAt has one zero-argument call site
    # that specializes inline, readSeeded keeps its nonzero-argument generic
    # call, and the helper definition stays present and unchanged.
    pos_parent_clif, pos_parent_bin = compile_fixture(
        "h2-num-inline/num_accum_positive.talma", "h2num-positive-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    pos_child_clif, pos_child_bin = compile_fixture(
        "h2-num-inline/num_accum_positive.talma", "h2num-positive-child",
    )
    assert pos_parent_bin is not None and pos_child_bin is not None
    pos_parent_proc = run_command([str(pos_parent_bin)])
    pos_child_proc = run_command([str(pos_child_bin)])
    require(pos_parent_proc.returncode == 0 and pos_child_proc.returncode == 0,
            f"h2num-positive: rc parent={pos_parent_proc.returncode} child={pos_child_proc.returncode}")
    require(pos_parent_proc.stdout == pos_child_proc.stdout,
            "h2num-positive: parent/child output differs")
    values = [12, 2, -1, 345, 45, 5, -1, 0, -1, 9, 7, 7, 712]
    expected = b"".join(v.to_bytes(8, "little", signed=True) for v in values) + b"num-inline ok\n"
    require(pos_child_proc.stdout == expected,
            f"h2num-positive: unexpected output {pos_child_proc.stdout!r}")
    require(h2num_inline_loop_blocks(pos_parent_clif, "readAt", "h2num-positive-parent") == 0,
            "h2num-positive: parent readAt already specialized")
    require(h2num_call_count(pos_parent_clif, "readAt", "h2num-positive-parent") == 1,
            "h2num-positive: parent readAt missing generic helper call")
    require(h2num_inline_loop_blocks(pos_child_clif, "readAt", "h2num-positive-child") == 1,
            "h2num-positive: child readAt missing inline accumulator loop")
    require(h2num_call_count(pos_child_clif, "readAt", "h2num-positive-child") == 0,
            "h2num-positive: child readAt still calls the helper")
    require(h2num_inline_loop_blocks(pos_child_clif, "readSeeded", "h2num-positive-child") == 0
            and h2num_call_count(pos_child_clif, "readSeeded", "h2num-positive-child") == 1,
            "h2num-positive: nonzero-argument call site did not keep the generic call")
    require(range_function_block(pos_parent_clif, "scanNum", "h2num-positive-parent")
            == range_function_block(pos_child_clif, "scanNum", "h2num-positive-child"),
            "h2num-positive: helper definition changed")
    print(f"restored h2num-positive: parity sha256={digest(pos_child_proc.stdout)} arbitrary names inline ok")
    positive("h2num-positive")

    # Different-shape helper fallback keeps CLIF byte-identical and output equal.
    fs_parent_clif, fs_parent_bin = compile_fixture(
        "h2-num-inline/fallback_shape.talma", "h2num-fallback-shape-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    fs_child_clif, fs_child_bin = compile_fixture(
        "h2-num-inline/fallback_shape.talma", "h2num-fallback-shape-child",
    )
    assert fs_parent_bin is not None and fs_child_bin is not None
    require(fs_parent_clif.read_bytes() == fs_child_clif.read_bytes(),
            "h2num-fallback-shape: child CLIF differs from parent")
    fs_proc_p = run_command([str(fs_parent_bin)])
    fs_proc_c = run_command([str(fs_child_bin)])
    require(fs_proc_p.returncode == 0 and fs_proc_c.returncode == 0
            and fs_proc_p.stdout == fs_proc_c.stdout,
            "h2num-fallback-shape: parent/child output mismatch")
    require(h2num_inline_loop_blocks(fs_child_clif, "readOdd", "h2num-fallback-shape") == 0,
            "h2num-fallback-shape: different shape was inline-specialized")
    print(f"restored h2num-fallback-shape: CLIF byte-identical parity sha256={digest(fs_proc_c.stdout)}")
    positive("h2num-fallback-shape")

    # Matching helper with a caller that lacks the store data symbol reference
    # keeps the generic call path byte-identical.
    fn_parent_clif, fn_parent_bin = compile_fixture(
        "h2-num-inline/fallback_no_data_ref.talma", "h2num-fallback-no-ref-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    fn_child_clif, fn_child_bin = compile_fixture(
        "h2-num-inline/fallback_no_data_ref.talma", "h2num-fallback-no-ref-child",
    )
    assert fn_parent_bin is not None and fn_child_bin is not None
    require(fn_parent_clif.read_bytes() == fn_child_clif.read_bytes(),
            "h2num-fallback-no-ref: child CLIF differs from parent")
    fn_proc_p = run_command([str(fn_parent_bin)])
    fn_proc_c = run_command([str(fn_child_bin)])
    require(fn_proc_p.returncode == 0 and fn_proc_c.returncode == 0
            and fn_proc_p.stdout == fn_proc_c.stdout,
            "h2num-fallback-no-ref: parent/child output mismatch")
    require(h2num_inline_loop_blocks(fn_child_clif, "readIndex", "h2num-fallback-no-ref") == 0,
            "h2num-fallback-no-ref: missing caller data reference was specialized")
    print(f"restored h2num-fallback-no-ref: CLIF byte-identical parity sha256={digest(fn_proc_c.stdout)}")
    positive("h2num-fallback-no-ref")

    valgrind_clean(pos_child_bin, "h2num-memcheck-positive")
    positive("h2num-memcheck-positive")

    # Fire-on-fault arms: each mutant compiles, and the runtime, structural, or
    # fallback arm rejects it.
    def reject_h2num_mutant(tag: str, old: str, new: str, fixture_rel: str,
                            expected_stdout: bytes | None, *,
                            expect_inline: bool = True) -> None:
        mutant = fault_compiler_edits([("lib/cmp/emit.talma", old, new)], tag)
        try:
            clif, binary = compile_fixture(fixture_rel, f"{tag}-run", compiler=mutant)
        except (BehaviorError, OSError, subprocess.SubprocessError) as exc:
            fault(tag)
            print(f"restored {tag}: rejected during compile/link: {exc}")
            return
        assert binary is not None
        proc = run_command([str(binary)])
        runtime_rejected = proc.returncode != 0 or proc.stdout != expected_stdout
        clif_rejected = False
        if expect_inline:
            try:
                require(h2num_inline_loop_blocks(clif, "readAt", tag) == 1,
                        "mutant lost inline readAt loop")
            except RestoredError:
                clif_rejected = True
        require(runtime_rejected or clif_rejected, f"{tag}: mutant was accepted")
        fault(tag)
        print(
            f"restored {tag}: rejected (rc={proc.returncode} "
            f"stdout_differs={proc.stdout != expected_stdout} clif_rejected={clif_rejected})"
        )

    reject_h2num_mutant(
        "h2num-fault-digit-offset",
        "(let c48 (cwiIconst cw 48)",
        "(let c48 (cwiIconst cw 49)",
        "h2-num-inline/num_accum_positive.talma", expected,
    )
    reject_h2num_mutant(
        "h2num-fault-multiplier",
        "(let c10 (cwiIconst cw 10)",
        "(let c10 (cwiIconst cw 11)",
        "h2-num-inline/num_accum_positive.talma", expected,
    )
    reject_h2num_mutant(
        "h2num-fault-range-shape",
        "(icmpEq (getField info 3) 57)",
        "(icmpEq (getField info 3) 58)",
        "h2-num-inline/num_accum_positive.talma", expected,
    )
    # Data-ref eligibility removed: the no-data-ref fallback fixture must fail
    # compile/link or differ from its parent CLIF.
    data_mutant = fault_compiler_edits(
        [("lib/cmp/emit.talma",
          "(if (icmpGe (namerefFind (ecData ctx) dnp dnl) 0)",
          "(if (icmpGe (namerefFind (ecData ctx) dnp dnl) -1)")],
        "h2num-fault-data-ref",
    )
    rejected = False
    detail = ""
    try:
        mutant_clif, mutant_bin = compile_fixture(
            "h2-num-inline/fallback_no_data_ref.talma", "h2num-fault-data-ref-run",
            compiler=data_mutant,
        )
    except (BehaviorError, OSError, subprocess.SubprocessError) as exc:
        rejected = True
        detail = f"compile/link rejected: {exc}"
    else:
        if mutant_clif.read_bytes() != fn_parent_clif.read_bytes():
            rejected = True
            detail = "mutant CLIF differs from parent fallback"
        elif mutant_bin is None:
            rejected = True
            detail = "mutant binary missing"
        else:
            proc = run_command([str(mutant_bin)])
            rejected = proc.returncode != 0 or proc.stdout != fn_proc_p.stdout
            detail = f"rc={proc.returncode} stdout_differs={proc.stdout != fn_proc_p.stdout}"
    require(rejected, "h2num-fault-data-ref: mutant was accepted")
    fault("h2num-fault-data-ref")
    print(f"restored h2num-fault-data-ref: rejected ({detail})")


_lookup_index_parent_state: dict | None = None


def lookup_index_parent_state() -> dict:
    global _lookup_index_parent_state
    if _lookup_index_parent_state is not None:
        return _lookup_index_parent_state
    resolved = run_command(
        ["git", "rev-parse", "--verify", "tier/peer-fairness^{commit}"], cwd=ROOT,
    )
    require_ok(resolved, "lookup-index resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    destination = SCRATCH / "lookup-index-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "lookup-index materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "lookup-index: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == 1733982, "lookup-index: parent seed size mismatch")
    require(
        digest(parent_bytes) == "2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8",
        "lookup-index: parent seed sha256 mismatch",
    )
    parent_obj = SCRATCH / "lookup-index-parent-compiler.o"
    parent_compiler = SCRATCH / "lookup-index-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "lookup-index assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "lookup-index link parent compiler")
    _lookup_index_parent_state = {
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "stdlib": destination / "stdlib" / "lib",
        "compiler": parent_compiler,
    }
    return _lookup_index_parent_state


def lookup_index_compiler_memcheck(fixture_rel: str, label: str) -> None:
    valgrind = shutil.which("valgrind")
    require(valgrind is not None, f"{label}: valgrind is required")
    log = SCRATCH / f"{label}.log"
    out = SCRATCH / f"{label}.clif"

    def caps() -> None:
        resource.setrlimit(resource.RLIMIT_AS, (32_000_000_000, 32_000_000_000))

    with out.open("wb") as handle:
        proc = subprocess.run(
            [
                valgrind, "--tool=memcheck", "--leak-check=no", "--error-exitcode=99",
                f"--log-file={log}", str(COMPILER), "-I", str(ROOT / "current" / "lib"),
                str(fixture(fixture_rel)),
            ],
            stdout=handle, stderr=subprocess.PIPE, timeout=120,
            preexec_fn=caps, check=False,
        )
    require(proc.returncode == 0, f"{label}: compiler memcheck rc={proc.returncode}")
    text = log.read_bytes() if log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in text, f"{label}: compiler memcheck summary not zero")
    require(not re.search(rb"Invalid (read|write)", text), f"{label}: compiler memcheck invalid access")
    require(out.is_file() and out.stat().st_size > 0, f"{label}: compiler memcheck emitted no CLIF")


def suite_lookup_index() -> None:
    from behavior import BehaviorError

    parent_state = lookup_index_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]

    # Positive fixture: parent and child emit identical CLIF and stdout, with
    # exact expected output; compiled child binary is memcheck-clean.
    pos_parent_clif, pos_parent_bin = compile_fixture(
        "lookup-index/lookup_positive.talma", "lookup-index-positive-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    pos_child_clif, pos_child_bin = compile_fixture(
        "lookup-index/lookup_positive.talma", "lookup-index-positive-child",
    )
    assert pos_parent_bin is not None and pos_child_bin is not None
    pos_parent_bytes = pos_parent_clif.read_bytes()
    require(pos_child_clif.read_bytes() == pos_parent_bytes,
            "lookup-index-positive: child CLIF differs from parent")
    pos_parent_proc = run_command([str(pos_parent_bin)])
    pos_child_proc = run_command([str(pos_child_bin)])
    require(pos_parent_proc.returncode == 0 and pos_child_proc.returncode == 0,
            f"lookup-index-positive: rc parent={pos_parent_proc.returncode} child={pos_child_proc.returncode}")
    require(pos_parent_proc.stdout == pos_child_proc.stdout,
            "lookup-index-positive: parent/child stdout differs")
    require(pos_child_proc.stdout == b"lookup-index ok\n",
            f"lookup-index-positive: unexpected stdout {pos_child_proc.stdout!r}")
    print(f"restored lookup-index-positive: CLIF parity sha256={digest(pos_parent_bytes)} stdout={digest(pos_child_proc.stdout)}")
    positive("lookup-index-positive")
    valgrind_clean(pos_child_bin, "lookup-index-positive-memcheck")
    positive("lookup-index-positive-memcheck")
    lookup_index_compiler_memcheck("lookup-index/lookup_positive.talma", "lookup-index-compiler-memcheck")
    print("restored lookup-index-compiler-memcheck: ERROR SUMMARY 0 errors (leak-check=no; RLIMIT_AS=32000000000, 120 s wall)")
    positive("lookup-index-compiler-memcheck")

    # Empty-name extern fixture: raw CLIF byte-identical; the assembler cannot
    # encode an empty externfunc name, so both sides drop only that directive in
    # scratch CLIF copies and assemble/run to compare runtime output.
    empty_parent = compile_proc(
        "lookup-index/empty_name_extern.talma", compiler=parent_compiler, lib=parent_lib)
    empty_child = compile_proc("lookup-index/empty_name_extern.talma")
    require(empty_parent.returncode == 0 and empty_child.returncode == 0,
            f"lookup-index-empty: compile rc parent={empty_parent.returncode} child={empty_child.returncode}")
    require(empty_parent.stdout == empty_child.stdout and empty_parent.stdout,
            "lookup-index-empty: parent/child CLIF differs")
    filtered = {}
    for side, proc in (("parent", empty_parent), ("child", empty_child)):
        lines = proc.stdout.splitlines(keepends=True)
        filtered[side] = b"".join(line for line in lines if not line.startswith(b";@externfunc  ("))
        clif = SCRATCH / f"lookup-index-empty-{side}.clif"
        obj = SCRATCH / f"lookup-index-empty-{side}.o"
        binary = SCRATCH / f"lookup-index-empty-{side}"
        clif.write_bytes(filtered[side])
        require_ok(run_command([str(ASM), str(clif), str(obj)]), f"lookup-index-empty assemble {side}")
        require_ok(run_command(["cc", "-o", str(binary), str(obj)]), f"lookup-index-empty link {side}")
    empty_parent_proc = run_command([str(SCRATCH / "lookup-index-empty-parent")])
    empty_child_proc = run_command([str(SCRATCH / "lookup-index-empty-child")])
    require(empty_parent_proc.returncode == 0 and empty_child_proc.returncode == 0,
            f"lookup-index-empty: run rc parent={empty_parent_proc.returncode} child={empty_child_proc.returncode}")
    require(empty_parent_proc.stdout == empty_child_proc.stdout == b"empty-name ok\n",
            f"lookup-index-empty: unexpected stdout {empty_child_proc.stdout!r}")
    print(f"restored lookup-index-empty: CLIF parity sha256={digest(empty_child.stdout)} stdout={digest(empty_child_proc.stdout)}")
    positive("lookup-index-empty")

    # Duplicate names use stdin mode so collectExtern/collectDefnSig reach
    # fnKnown (file mode's loader rejects duplicate defns earlier and dedups
    # duplicate externs). Parent and child reject identically.
    for name in ("dup_defn", "dup_extern", "dup_empty_extern"):
        data = fixture(f"lookup-index/{name}.talma").read_bytes()
        child_data = b"(trusted) " + data
        parent_proc = run_command([str(parent_compiler)], input_data=data)
        child_proc = run_command([str(COMPILER)], input_data=child_data)
        require(parent_proc.returncode != 0 and child_proc.returncode == parent_proc.returncode,
                f"lookup-index-{name}: rejection rc parent={parent_proc.returncode} child={child_proc.returncode}")
        require(parent_proc.stderr == child_proc.stderr,
                f"lookup-index-{name}: diagnostics differ: {parent_proc.stderr!r} vs {child_proc.stderr!r}")
        require(b"duplicate function" in child_proc.stderr,
                f"lookup-index-{name}: missing duplicate function diagnostic: {child_proc.stderr!r}")
        require(not parent_proc.stdout and not child_proc.stdout,
                f"lookup-index-{name}: rejected fixture emitted CLIF")
        positive(f"lookup-index-{name}")

    # Fire-on-fault arms: each mutant compiler compiles; the positive fixture or
    # duplicate empty-extern expectation rejects it.
    def reject_lookup_mutant(tag: str, edits: list[tuple[str, str, str]], fixture_rel: str,
                             *, duplicate_accept: bool = False) -> None:
        mutant = fault_compiler_edits(edits, tag)
        if duplicate_accept:
            proc = run_command([str(mutant)], input_data=b"(trusted) " + fixture(fixture_rel).read_bytes())
            require(proc.returncode == 0 and proc.stdout,
                    f"{tag}: mutant did not accept duplicate fixture rc={proc.returncode}")
            fault(tag)
            print(f"restored {tag}: rejected by duplicate expectation (mutant accepted duplicate)")
            return
        rejected = False
        detail = ""
        try:
            mutant_clif, mutant_bin = compile_fixture(
                fixture_rel, f"{tag}-run", compiler=mutant)
        except (BehaviorError, OSError, subprocess.SubprocessError) as exc:
            rejected = True
            detail = f"compile/link rejected: {exc}"
        else:
            if mutant_clif.read_bytes() != pos_parent_bytes:
                rejected = True
                detail = "CLIF differs from parent"
            elif mutant_bin is None:
                rejected = True
                detail = "mutant binary missing"
            else:
                proc = run_command([str(mutant_bin)])
                rejected = proc.returncode != 0 or proc.stdout != pos_child_proc.stdout
                detail = f"rc={proc.returncode} stdout_differs={proc.stdout != pos_child_proc.stdout}"
        require(rejected, f"{tag}: mutant was accepted")
        fault(tag)
        print(f"restored {tag}: rejected ({detail})")

    reject_lookup_mutant(
        "lookup-fault-comparator",
        [("lib/cmp/types.talma",
          "(if (icmpLt ca cb)\n              (isub 0 1)",
          "(if (icmpGt ca cb)\n              (isub 0 1)")],
        "lookup-index/lookup_positive.talma",
    )
    reject_lookup_mutant(
        "lookup-fault-binary-search",
        [("lib/cmp/types.talma",
          "(let c (fnNameCmp (fnEntryNp e) (fnEntryNl e) ptr len)\n              (if (icmpLt c 0)",
          "(let c (fnNameCmp (fnEntryNp e) (fnEntryNl e) ptr len)\n              (if (icmpLe c 0)")],
        "lookup-index/lookup_positive.talma",
    )
    reject_lookup_mutant(
        "lookup-fault-empty-tie",
        [("lib/cmp/types.talma",
          "(if (icmpEq bl 0) 0 (isub 0 1))",
          "(if (icmpEq bl 0) 1 (isub 0 1))")],
        "lookup-index/dup_empty_extern.talma",
        duplicate_accept=True,
    )


_ns_lookup_index_parent_state: dict | None = None


def ns_lookup_index_parent_state() -> dict:
    global _ns_lookup_index_parent_state
    if _ns_lookup_index_parent_state is not None:
        return _ns_lookup_index_parent_state
    resolved = run_command(
        ["git", "rev-parse", "--verify", "tier/fnfind-index^{commit}"], cwd=ROOT,
    )
    require_ok(resolved, "ns-lookup-index resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    destination = SCRATCH / "ns-lookup-index-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "ns-lookup-index materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "ns-lookup-index: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == 1741476, "ns-lookup-index: parent seed size mismatch")
    require(
        digest(parent_bytes) == "ebfe9fcb2d98f61840df5da80145b1b2a5c0d17af4c6c07b91243376598ce04d",
        "ns-lookup-index: parent seed sha256 mismatch",
    )
    parent_obj = SCRATCH / "ns-lookup-index-parent-compiler.o"
    parent_compiler = SCRATCH / "ns-lookup-index-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "ns-lookup-index assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "ns-lookup-index link parent compiler")
    _ns_lookup_index_parent_state = {
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "stdlib": destination / "stdlib" / "lib",
        "compiler": parent_compiler,
    }
    return _ns_lookup_index_parent_state


def suite_ns_lookup_index() -> None:
    from behavior import BehaviorError

    parent_state = ns_lookup_index_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]

    # Positive multi-module fixture: root locals are collected before imports
    # and exports, the root has more than 16 local namespace entries, and the
    # two imported modules export defns, bytes, and data units with variant,
    # constructor, tag, and accessor helpers.
    pos_parent_clif, pos_parent_bin = compile_fixture(
        "ns-lookup-index/main.talma", "ns-lookup-index-positive-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    pos_child_clif, pos_child_bin = compile_fixture(
        "ns-lookup-index/main.talma", "ns-lookup-index-positive-child",
    )
    assert pos_parent_bin is not None and pos_child_bin is not None
    pos_parent_bytes = pos_parent_clif.read_bytes()
    require(pos_child_clif.read_bytes() == pos_parent_bytes,
            "ns-lookup-index-positive: child CLIF differs from parent")
    pos_parent_proc = run_command([str(pos_parent_bin)])
    pos_child_proc = run_command([str(pos_child_bin)])
    require(pos_parent_proc.returncode == 0 and pos_child_proc.returncode == 0,
            f"ns-lookup-index-positive: rc parent={pos_parent_proc.returncode} child={pos_child_proc.returncode}")
    require(pos_parent_proc.stdout == pos_child_proc.stdout,
            "ns-lookup-index-positive: parent/child stdout differs")
    require(pos_child_proc.stdout == b"ns-lookup-index ok\n",
            f"ns-lookup-index-positive: unexpected stdout {pos_child_proc.stdout!r}")
    print(f"restored ns-lookup-index-positive: CLIF parity sha256={digest(pos_parent_bytes)} stdout={digest(pos_child_proc.stdout)}")
    positive("ns-lookup-index-positive")
    valgrind_clean(pos_child_bin, "ns-lookup-index-positive-memcheck")
    positive("ns-lookup-index-positive-memcheck")
    lookup_index_compiler_memcheck("ns-lookup-index/main.talma", "ns-lookup-index-compiler-memcheck")
    print("restored ns-lookup-index-compiler-memcheck: ERROR SUMMARY 0 errors (leak-check=no; RLIMIT_AS=32000000000, 120 s wall)")
    positive("ns-lookup-index-compiler-memcheck")

    # Kind-precedence fixture: same-name type/variant equal-name block,
    # kind-2 type selection, non-type variant selection, and export fallback.
    kind_parent_clif, kind_parent_bin = compile_fixture(
        "ns-lookup-index/kind_precedence.talma", "ns-lookup-index-kind-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    kind_child_clif, kind_child_bin = compile_fixture(
        "ns-lookup-index/kind_precedence.talma", "ns-lookup-index-kind-child",
    )
    assert kind_parent_bin is not None and kind_child_bin is not None
    kind_parent_bytes = kind_parent_clif.read_bytes()
    require(kind_child_clif.read_bytes() == kind_parent_bytes,
            "ns-lookup-index-kind: child CLIF differs from parent")
    kind_parent_proc = run_command([str(kind_parent_bin)])
    kind_child_proc = run_command([str(kind_child_bin)])
    require(kind_parent_proc.returncode == 0 and kind_child_proc.returncode == 0,
            f"ns-lookup-index-kind: rc parent={kind_parent_proc.returncode} child={kind_child_proc.returncode}")
    require(kind_parent_proc.stdout == kind_child_proc.stdout == b"ns-kind ok\n",
            f"ns-lookup-index-kind: unexpected stdout {kind_child_proc.stdout!r}")
    print(f"restored ns-lookup-index-kind-precedence: CLIF parity sha256={digest(kind_parent_bytes)} stdout={digest(kind_child_proc.stdout)}")
    positive("ns-lookup-index-kind-precedence")

    # File-mode loader rejections: duplicate local name, duplicate export
    # name, and import name collision match the parent rc and stderr exactly.
    rejection_cases = (
        ("dup_local.talma", b"duplicate local name"),
        ("dup_export.talma", b"duplicate export name"),
        ("import_collision.talma", b"import name collides"),
    )
    for filename, needle in rejection_cases:
        parent_proc = compile_proc(
            f"ns-lookup-index/{filename}", compiler=parent_compiler, lib=parent_lib)
        child_proc = compile_proc(f"ns-lookup-index/{filename}")
        require(parent_proc.returncode != 0 and child_proc.returncode == parent_proc.returncode,
                f"ns-lookup-index-{filename}: rejection rc parent={parent_proc.returncode} child={child_proc.returncode}")
        require(parent_proc.stderr == child_proc.stderr,
                f"ns-lookup-index-{filename}: diagnostics differ: {parent_proc.stderr!r} vs {child_proc.stderr!r}")
        require(needle in child_proc.stderr,
                f"ns-lookup-index-{filename}: missing diagnostic {needle!r}: {child_proc.stderr!r}")
        require(not parent_proc.stdout and not child_proc.stdout,
                f"ns-lookup-index-{filename}: rejected fixture emitted CLIF")
        positive(f"ns-lookup-index-{filename}")

    # Fire-on-fault arms: each mutant compiler builds from a scratch copy of
    # current/ with one distinct loader.talma edit; the positive, kind, or
    # duplicate fixture rejects it by compile failure, CLIF mismatch, output
    # mismatch, or diagnostic mismatch.
    def reject_ns_mutant(tag: str, edits: list[tuple[str, str, str]],
                         fixture_rel: str, parent_clif_bytes: bytes,
                         expected_stdout: bytes) -> None:
        mutant = fault_compiler_edits(edits, tag)
        rejected = False
        detail = ""
        try:
            mutant_clif, mutant_bin = compile_fixture(
                fixture_rel, f"{tag}-run", compiler=mutant)
        except (BehaviorError, OSError, subprocess.SubprocessError) as exc:
            rejected = True
            detail = f"compile/link rejected: {exc}"
        else:
            if mutant_clif.read_bytes() != parent_clif_bytes:
                rejected = True
                detail = "CLIF differs from parent"
            elif mutant_bin is None:
                rejected = True
                detail = "mutant binary missing"
            else:
                proc = run_command([str(mutant_bin)])
                rejected = proc.returncode != 0 or proc.stdout != expected_stdout
                detail = (f"rc={proc.returncode} "
                          f"stdout_differs={proc.stdout != expected_stdout}")
        require(rejected, f"{tag}: mutant was accepted")
        fault(tag)
        print(f"restored {tag}: rejected ({detail})")

    reject_ns_mutant(
        "ns-lookup-fault-comparator",
        [("lib/cmp/loader.talma",
          "(if (icmpEq ca cb)\n              (mlNameCmpGo ap al bp bl (iadd i 1) n)\n              (if (icmpLt ca cb)\n                  (isub 0 1)\n                  1))",
          "(if (icmpEq ca cb)\n              (mlNameCmpGo ap al bp bl (iadd i 1) n)\n              (if (icmpLt ca cb)\n                  (isub 0 1)\n                  (isub 0 1)))")],
        "ns-lookup-index/main.talma", pos_parent_bytes, b"ns-lookup-index ok\n",
    )
    reject_ns_mutant(
        "ns-lookup-fault-lower-bound",
        [("lib/cmp/loader.talma",
          "(let c (mlNameCmp (loadI64 e) (loadI64 (iadd e 8)) np nl)\n              (if (icmpLt c 0)\n                  (mlIdxLowerBoundGo entries idx np nl (iadd mid 1) hi found)",
          "(let c (mlNameCmp (loadI64 e) (loadI64 (iadd e 8)) np nl)\n              (if (icmpLe c 0)\n                  (mlIdxLowerBoundGo entries idx np nl (iadd mid 1) hi found)")],
        "ns-lookup-index/main.talma", pos_parent_bytes, b"ns-lookup-index ok\n",
    )
    reject_ns_mutant(
        "ns-lookup-fault-kind-predicate",
        [("lib/cmp/loader.talma",
          "(if (icmpEq wantType 1)\n      (icmpEq (loadI64 (iadd e 48)) 2)",
          "(if (icmpEq wantType 1)\n      (icmpNe (loadI64 (iadd e 48)) 2)")],
        "ns-lookup-index/kind_precedence.talma", kind_parent_bytes,
        b"ns-kind ok\n",
    )
    reject_ns_mutant(
        "ns-lookup-fault-fallback",
        [("lib/cmp/loader.talma",
          "(defn mlNsFindType ((mod i64) (p i64) (l i64)) i64\n  (let e (mlNsFindKindMatch mod p l 1)\n    (if (icmpEq e 0) (mlNsFind mod p l) e)))",
          "(defn mlNsFindType ((mod i64) (p i64) (l i64)) i64\n  (let e (mlNsFindKindMatch mod p l 1)\n    (if (icmpEq e 0) 0 e)))")],
        "ns-lookup-index/kind_precedence.talma", kind_parent_bytes,
        b"ns-kind ok\n",
    )
    reject_ns_mutant(
        "ns-lookup-fault-index-sync",
        [("lib/cmp/loader.talma",
          "(defn mlPushLocalThen ((mod i64) (entry i64) (line i64) (col i64)) i64\n  (let _ (mlNsPush mod entry)",
          "(defn mlPushLocalThen ((mod i64) (entry i64) (line i64) (col i64)) i64\n  (let _ (storeI64 (listPush (loadI64 (iadd mod 56)) entry) (iadd mod 56))")],
        "ns-lookup-index/main.talma", pos_parent_bytes, b"ns-lookup-index ok\n",
    )


_f080_parent_state: dict | None = None


def f080_parent_state() -> dict:
    global _f080_parent_state
    if _f080_parent_state is not None:
        return _f080_parent_state
    resolved = run_command(
        ["git", "rev-parse", "--verify", "tier/safe-peers^{commit}"], cwd=ROOT,
    )
    require_ok(resolved, "f080 resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    require(parent_commit == "8fe70f6a7da46f08010afba1148bdcfb3197f061",
            f"f080 parent commit mismatch: {parent_commit}")
    destination = SCRATCH / "f080-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib collections benchmarks/workloads | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "f080 materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "f080: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == 1752724, "f080: parent seed size mismatch")
    require(
        digest(parent_bytes) == "ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f",
        "f080: parent seed sha256 mismatch",
    )
    parent_obj = SCRATCH / "f080-parent-compiler.o"
    parent_compiler = SCRATCH / "f080-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "f080 assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "f080 link parent compiler")
    _f080_parent_state = {
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "stdlib": destination / "stdlib" / "lib",
        "compiler": parent_compiler,
    }
    return _f080_parent_state


def suite_f080() -> None:
    from behavior import BehaviorError

    parent_state = f080_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]

    # Compile-focused minimal capture reproducer: 78 bytes, exact sha256.
    minimal_path = fixture("f080/capture78.talma")
    minimal_bytes = minimal_path.read_bytes()
    require(len(minimal_bytes) == 78, "f080-capture78: fixture size mismatch")
    require(
        digest(minimal_bytes) == "52e159c15ede1432bde48df3c7b8bec6f00612827a7812b2d017543b493a3514",
        "f080-capture78: fixture sha256 mismatch",
    )
    min_a_clif, _ = compile_fixture("f080/capture78.talma", "f080-capture78-a", link=False)
    min_b_clif, _ = compile_fixture("f080/capture78.talma", "f080-capture78-b", link=False)
    min_bytes = min_a_clif.read_bytes()
    require(min_bytes and min_bytes == min_b_clif.read_bytes(),
            "f080-capture78: two child compiles differ")
    print(f"restored f080-capture78: child CLIF deterministic sha256={digest(min_bytes)}")
    positive("f080-capture78")

    # Positive runnable fixtures: capture + FnType indirect call, let-bound
    # direct-call lambda, and non-capturing control with parent CLIF parity.
    def compile_pair_and_run(relative: str, tag: str, *, rc: int,
                             stdout: bytes) -> tuple[Path, Path]:
        clif_a, bin_a = compile_fixture(relative, f"{tag}-a")
        clif_b, bin_b = compile_fixture(relative, f"{tag}-b")
        assert bin_a is not None and bin_b is not None
        data_a = clif_a.read_bytes()
        require(data_a == clif_b.read_bytes(), f"{tag}: two child compiles differ")
        proc = run_command([str(bin_a)])
        require(proc.returncode == rc, f"{tag}: rc={proc.returncode}, expected {rc}")
        require(proc.stdout == stdout, f"{tag}: stdout {proc.stdout!r}, expected {stdout!r}")
        print(f"restored {tag}: CLIF deterministic sha256={digest(data_a)} stdout={digest(proc.stdout)} rc={proc.returncode}")
        positive(tag)
        return clif_a, bin_a

    cap_clif, cap_bin = compile_pair_and_run(
        "f080/capture_indirect.talma", "f080-capture-indirect", rc=0, stdout=b"ok\n")
    let_clif, let_bin = compile_pair_and_run(
        "f080/letcall_direct.talma", "f080-letcall-direct", rc=11, stdout=b"")

    ctrl_parent_clif, ctrl_parent_bin = compile_fixture(
        "f080/control_indirect.talma", "f080-control-parent",
        compiler=parent_compiler, lib=parent_lib,
    )
    ctrl_child_clif, ctrl_child_bin = compile_fixture(
        "f080/control_indirect.talma", "f080-control-child",
    )
    assert ctrl_parent_bin is not None and ctrl_child_bin is not None
    ctrl_parent_bytes = ctrl_parent_clif.read_bytes()
    require(ctrl_child_clif.read_bytes() == ctrl_parent_bytes,
            "f080-control: child CLIF differs from parent")
    ctrl_p = run_command([str(ctrl_parent_bin)])
    ctrl_c = run_command([str(ctrl_child_bin)])
    require(ctrl_p.returncode == 0 and ctrl_c.returncode == 0,
            f"f080-control: rc parent={ctrl_p.returncode} child={ctrl_c.returncode}")
    require(ctrl_p.stdout == ctrl_c.stdout == b"f080 control ok\n",
            f"f080-control: unexpected stdout parent={ctrl_p.stdout!r} child={ctrl_c.stdout!r}")
    print(f"restored f080-control-indirect: CLIF parity sha256={digest(ctrl_parent_bytes)} stdout={digest(ctrl_c.stdout)}")
    positive("f080-control-indirect")

    valgrind_clean(cap_bin, "f080-memcheck-capture")
    positive("f080-memcheck-capture")
    valgrind_clean(let_bin, "f080-memcheck-letcall", expected_rc=11)
    positive("f080-memcheck-letcall")
    valgrind_clean(ctrl_child_bin, "f080-memcheck-control")
    positive("f080-memcheck-control")
    lookup_index_compiler_memcheck("f080/capture_indirect.talma", "f080-compiler-memcheck")
    print("restored f080-compiler-memcheck: ERROR SUMMARY 0 errors (leak-check=no; RLIMIT_AS=32000000000, 120 s wall)")
    positive("f080-compiler-memcheck")

    # Fire-on-fault arms: the unfixed parent compiler exits 139/SIGSEGV with
    # empty stdout and stderr on both reproducer shapes and the control compiles.
    for name, tag in (
        ("capture78.talma", "f080-parent-capture78"),
        ("capture_indirect.talma", "f080-parent-capture"),
        ("letcall_direct.talma", "f080-parent-letcall"),
    ):
        proc = compile_proc(f"f080/{name}", compiler=parent_compiler, lib=parent_lib)
        require(proc.returncode in (-11, 139),
                f"{tag}: parent rc={proc.returncode}, expected 139/SIGSEGV")
        require(not proc.stdout and not proc.stderr,
                f"{tag}: parent produced output {proc.stdout[:40]!r} {proc.stderr[:40]!r}")
        fault(tag)
        print(f"restored {tag}: parent exit 139/SIGSEGV, empty stdout/stderr")

    # Scratch mutants reverting the feenv invariant are rejected by the
    # runnable fixtures (compile failure or wrong output/exit).
    def reject_f080_mutant(tag: str, edits: list[tuple[str, str, str]],
                           fixture_rel: str, *, expected_rc: int,
                           expected_stdout: bytes) -> None:
        mutant = fault_compiler_edits(edits, tag)
        rejected = False
        detail = ""
        try:
            _, mutant_bin = compile_fixture(
                fixture_rel, f"{tag}-run", compiler=mutant)
        except (BehaviorError, OSError, subprocess.SubprocessError) as exc:
            rejected = True
            detail = f"compile/link rejected: {exc}"
        else:
            if mutant_bin is None:
                rejected = True
                detail = "mutant binary missing"
            else:
                proc = run_command([str(mutant_bin)])
                rejected = proc.returncode != expected_rc or proc.stdout != expected_stdout
                detail = f"rc={proc.returncode} stdout_differs={proc.stdout != expected_stdout}"
        require(rejected, f"{tag}: mutant was accepted")
        fault(tag)
        print(f"restored {tag}: rejected ({detail})")

    reject_f080_mutant(
        "f080-fault-let-feenv",
        [("lib/cmp/emit.talma",
          "(defn feenvExtendLet ((ctx i64) (t Term)) i64\n"
          "  (let val (tLetVal t)\n"
          "    (let tag (tagOf val)\n"
          "      (let np (tLetNp t)\n"
          "        (let nl (tLetNl t)\n"
          "          (if (icmpEq tag (tagTLambda))\n"
          "              (feenvBindLet ctx np nl\n"
          "                (feenvNameSig ctx (tLambdaNp val) (tLambdaNl val)))\n"
          "          (if (icmpEq tag (tagTFnRef))\n"
          "              (feenvBindLet ctx np nl\n"
          "                (feenvNameSig ctx (tFnRefNp val) (tFnRefNl val)))\n"
          "          (if (icmpEq tag (tagTVar))\n"
          "              (feenvBindLet ctx np nl\n"
          "                (feenvLookup (ecFeenv ctx) (tVarNp val) (tVarNl val) (ecOwner ctx)))\n"
          "              ctx))))))))",
          "(defn feenvExtendLet ((ctx i64) (t Term)) i64\n  ctx)")],
        "f080/letcall_direct.talma", expected_rc=11, expected_stdout=b"",
    )
    reject_f080_mutant(
        "f080-fault-capture-feenv",
        [("lib/cmp/emit.talma",
          "    (let feenv0              (collectParamSigs userParams\n"
          "                                                   (listLen userParams)\n"
          "                                                   captures\n"
          "                                                   (listLen captures)\n"
          "                                                   (listLen fnRefs)\n"
          "                                                   paramSigs owner)",
          "    (let feenv0              (collectParamSigs userParams\n"
          "                                                   (listLen userParams)\n"
          "                                                   (listNew 4)\n"
          "                                                   0\n"
          "                                                   (listLen fnRefs)\n"
          "                                                   paramSigs owner)")],
        "f080/capture_indirect.talma", expected_rc=0, expected_stdout=b"ok\n",
    )



_ir_bounds_parent_state: dict | None = None


def ir_bounds_parent_state() -> dict:
    global _ir_bounds_parent_state
    if _ir_bounds_parent_state is not None:
        return _ir_bounds_parent_state
    resolved = run_command(
        ["git", "rev-parse", "--verify", "tier/borrow-cleanup^{commit}"], cwd=ROOT,
    )
    require_ok(resolved, "ir-bounds resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    destination = SCRATCH / "ir-bounds-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib collections benchmarks/workloads | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "ir-bounds materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "ir-bounds: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == 1951735, "ir-bounds: parent seed size mismatch")
    require(digest(parent_bytes) == "a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836",
            "ir-bounds: parent seed sha256 mismatch")
    parent_obj = SCRATCH / "ir-bounds-parent-compiler.o"
    parent_compiler = SCRATCH / "ir-bounds-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "ir-bounds assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "ir-bounds link parent compiler")
    _ir_bounds_parent_state = {
        "root": destination,
        "compiler": parent_compiler,
        "lib": destination / "current" / "lib",
    }
    return _ir_bounds_parent_state


def ir_bounds_function_block(clif: Path, suffix: str) -> str:
    blocks = clif_function_blocks(clif.read_text(encoding="utf-8"))
    matches = [body for name, body in blocks.items()
               if name.split("$$")[-1] == suffix]
    require(len(matches) == 1,
            f"ir-bounds: expected one function block ending {suffix}, got {len(matches)}")
    return matches[0]


def ir_bounds_call_count(clif: Path, function_suffix: str, target_suffix: str) -> int:
    body = ir_bounds_function_block(clif, function_suffix)
    fnmap: dict[str, str] = {}
    for match in re.finditer(r"(?m)^\s*(fn\d+)\s*=\s*%([^\s]+)\s+sig", body):
        fnmap[match.group(1)] = match.group(2)
    count = 0
    for match in re.finditer(r"(?m)^\s*(?:v\d+\s*=\s*)?call\s+(fn\d+)\(", body):
        target = fnmap.get(match.group(1), "")
        if target.split("$$")[-1] == target_suffix:
            count += 1
    return count


def suite_ir_bounds() -> None:
    parent_state = ir_bounds_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]
    extra = ["-I", str(FIX / "ir-bounds")]

    # Positive: proven-range guard elimination in an arbitrary module/name.
    pr_parent_clif, pr_parent_bin = compile_fixture(
        "ir-bounds/proven_range.talma", "ir-bounds-proven-parent",
        compiler=parent_compiler, lib=parent_lib, extra=extra,
    )
    pr_child_clif, pr_child_bin = compile_fixture(
        "ir-bounds/proven_range.talma", "ir-bounds-proven-child", extra=extra,
    )
    assert pr_parent_bin is not None and pr_child_bin is not None
    pr_parent_proc = run_command([str(pr_parent_bin)])
    pr_child_proc = run_command([str(pr_child_bin)])
    require(pr_parent_proc.returncode == 0 and pr_child_proc.returncode == 0,
            f"ir-bounds-proven-range: rc parent={pr_parent_proc.returncode} child={pr_child_proc.returncode}")
    require(pr_parent_proc.stdout == pr_child_proc.stdout == b"proven-range ok\n",
            f"ir-bounds-proven-range: stdout parent={pr_parent_proc.stdout!r} child={pr_child_proc.stdout!r}")
    parent_probe = ir_bounds_function_block(pr_parent_clif, "opaqueProbe")
    child_probe = ir_bounds_function_block(pr_child_clif, "opaqueProbe")
    require(parent_probe.count("iconst.i64 136") == 2 and child_probe.count("iconst.i64 136") == 1,
            "ir-bounds-proven-range: guard count did not fall from 2 to 1 "
            f"(parent={parent_probe.count('iconst.i64 136')} child={child_probe.count('iconst.i64 136')})")
    positive("ir-bounds-proven-range")
    positive("ir-bounds-proven-range-guard-count")

    # Positive: cost model accepts within-budget checked callee and rejects
    # over-budget replication; both out-of-line definitions remain.
    cm_parent_clif, cm_parent_bin = compile_fixture(
        "ir-bounds/cost_model.talma", "ir-bounds-cost-parent",
        compiler=parent_compiler, lib=parent_lib, extra=extra,
    )
    cm_child_clif, cm_child_bin = compile_fixture(
        "ir-bounds/cost_model.talma", "ir-bounds-cost-child", extra=extra,
    )
    assert cm_parent_bin is not None and cm_child_bin is not None
    cm_parent_proc = run_command([str(cm_parent_bin)])
    cm_child_proc = run_command([str(cm_child_bin)])
    require(cm_parent_proc.returncode == 0 and cm_child_proc.returncode == 0
            and cm_parent_proc.stdout == cm_child_proc.stdout == b"ir-bounds cost ok\n",
            "ir-bounds-cost-model: output mismatch")
    parent_blocks = clif_function_blocks(cm_parent_clif.read_text(encoding="utf-8"))
    child_blocks = clif_function_blocks(cm_child_clif.read_text(encoding="utf-8"))
    for suffix in ("withinBudget", "overBudget"):
        require(any(name.split("$$")[-1] == suffix for name in parent_blocks)
                and any(name.split("$$")[-1] == suffix for name in child_blocks),
                f"ir-bounds-cost-model: definition {suffix} missing")
    require(ir_bounds_call_count(cm_parent_clif, "runCost", "withinBudget") == 1
            and ir_bounds_call_count(cm_child_clif, "runCost", "withinBudget") == 0,
            "ir-bounds-cost-model: within-budget callee was not inlined")
    require(ir_bounds_call_count(cm_parent_clif, "runCost", "overBudget") == 30
            and ir_bounds_call_count(cm_child_clif, "runCost", "overBudget") == 30,
            "ir-bounds-cost-model: over-budget callee was inlined or lost its call")
    positive("ir-bounds-cost-model-output")
    positive("ir-bounds-cost-model-inline")

    # Positive: exit 136 trap, guard-page boundary canary, and store-before-trap.
    for side, compiler, lib in (("parent", parent_compiler, parent_lib), ("child", COMPILER, None)):
        clif, binary = compile_fixture(
            "ir-bounds/trap_oob.talma", f"ir-bounds-trap-{side}",
            compiler=compiler, lib=lib, extra=extra,
        )
        assert binary is not None
        proc = run_command([str(binary)])
        require(proc.returncode == 136, f"ir-bounds-trap-oob-{side}: rc={proc.returncode}")
    positive("ir-bounds-trap-oob")

    cb_parent_clif, cb_parent_bin = compile_fixture(
        "ir-bounds/canary_boundary.talma", "ir-bounds-canary-parent",
        compiler=parent_compiler, lib=parent_lib, extra=extra,
    )
    cb_child_clif, cb_child_bin = compile_fixture(
        "ir-bounds/canary_boundary.talma", "ir-bounds-canary-child", extra=extra,
    )
    assert cb_parent_bin is not None and cb_child_bin is not None
    cb_parent = run_command([str(cb_parent_bin)])
    cb_child = run_command([str(cb_child_bin)])
    require(cb_parent.returncode == 0 and cb_child.returncode == 0
            and cb_parent.stdout == cb_child.stdout == b"canary-boundary ok\n",
            f"ir-bounds-canary-boundary: parent rc={cb_parent.returncode} child rc={cb_child.returncode}")
    require(ir_bounds_call_count(cb_parent_clif, "runCanary", "spanWrite64") == 1
            and ir_bounds_call_count(cb_child_clif, "runCanary", "spanWrite64") == 0,
            "ir-bounds-canary-boundary: checked callee not inlined")
    require(any(name.split("$$")[-1] == "spanWrite64" for name in clif_function_blocks(cb_child_clif.read_text(encoding="utf-8"))),
            "ir-bounds-canary-boundary: out-of-line callee definition missing")
    positive("ir-bounds-canary-boundary")

    for side, compiler, lib in (("parent", parent_compiler, parent_lib), ("child", COMPILER, None)):
        clif, binary = compile_fixture(
            "ir-bounds/store_order.talma", f"ir-bounds-store-{side}",
            compiler=compiler, lib=lib, extra=extra,
        )
        assert binary is not None
        path = SCRATCH / f"ir-bounds-store-{side}.bin"
        if path.exists():
            path.unlink()
        proc = run_command([str(binary), str(path)])
        require(proc.returncode == 136, f"ir-bounds-store-order-{side}: rc={proc.returncode}")
        data = path.read_bytes() if path.is_file() else b""
        require(len(data) >= 8 and int.from_bytes(data[:8], "little") == 4660,
                f"ir-bounds-store-order-{side}: store-before-trap value missing")
    require(ir_bounds_call_count(clif, "runStore", "spanStore") == 0,
            "ir-bounds-store-order: checked callee not inlined")
    positive("ir-bounds-store-order")

    # Positive: direct length-read hoisting across repeated pure field-accessor
    # guards, exit-136 trap preservation, and binder-shadow invalidation.
    for fixture_name, func_suffix, target_suffix, parent_calls, child_calls, expected_rc in (
        ("hoist_positive", "spanPairRead", "MkSpanLen", 3, 1, 0),
        ("hoist_trap", "spanPairRead", "MkSpanLen", 3, 1, 136),
        ("hoist_shadow", "shadowRead", "boxLen", 3, 2, 136),
    ):
        hp_clif, hp_bin = compile_fixture(
            f"ir-bounds/{fixture_name}.talma", f"ir-bounds-{fixture_name}-parent",
            compiler=parent_compiler, lib=parent_lib, extra=extra,
        )
        hc_clif, hc_bin = compile_fixture(
            f"ir-bounds/{fixture_name}.talma", f"ir-bounds-{fixture_name}-child",
            extra=extra,
        )
        assert hp_bin is not None and hc_bin is not None
        hp_proc = run_command([str(hp_bin)])
        hc_proc = run_command([str(hc_bin)])
        require(hp_proc.returncode == expected_rc and hc_proc.returncode == expected_rc,
                f"ir-bounds-{fixture_name}: rc parent={hp_proc.returncode} child={hc_proc.returncode} expected={expected_rc}")
        require(hp_proc.stdout == hc_proc.stdout,
                f"ir-bounds-{fixture_name}: stdout parent={hp_proc.stdout!r} child={hc_proc.stdout!r}")
        require(ir_bounds_call_count(hp_clif, func_suffix, target_suffix) == parent_calls
                and ir_bounds_call_count(hc_clif, func_suffix, target_suffix) == child_calls,
                f"ir-bounds-{fixture_name}: {target_suffix} call count expected parent={parent_calls} child={child_calls}, "
                f"got parent={ir_bounds_call_count(hp_clif, func_suffix, target_suffix)} "
                f"child={ir_bounds_call_count(hc_clif, func_suffix, target_suffix)}")
        if fixture_name == "hoist_positive":
            require(hc_proc.stdout == b"hoist ok\n", f"ir-bounds-{fixture_name}: unexpected stdout")
            positive("ir-bounds-hoist-output")
            positive("ir-bounds-hoist-read-count")
        elif fixture_name == "hoist_trap":
            positive("ir-bounds-hoist-trap")
        else:
            positive("ir-bounds-hoist-shadow")

    # Positive: small checked accessors at or below the removed 64-node
    # exclusion enter candidate consideration and inline into a caller loop.
    sa_parent_clif, sa_parent_bin = compile_fixture(
        "ir-bounds/small_accessor.talma", "ir-bounds-small-parent",
        compiler=parent_compiler, lib=parent_lib, extra=extra,
    )
    sa_child_clif, sa_child_bin = compile_fixture(
        "ir-bounds/small_accessor.talma", "ir-bounds-small-child", extra=extra,
    )
    assert sa_parent_bin is not None and sa_child_bin is not None
    sa_parent_proc = run_command([str(sa_parent_bin)])
    sa_child_proc = run_command([str(sa_child_bin)])
    require(sa_parent_proc.returncode == 0 and sa_child_proc.returncode == 0
            and sa_parent_proc.stdout == sa_child_proc.stdout == b"small-accessor ok\n",
            f"ir-bounds-small-accessor: parent rc={sa_parent_proc.returncode} child rc={sa_child_proc.returncode} "
            f"stdout={sa_child_proc.stdout!r}")
    for target in ("probeSlot", "patchSlot"):
        require(ir_bounds_call_count(sa_parent_clif, "walkSlots", target) == 1
                and ir_bounds_call_count(sa_child_clif, "walkSlots", target) == 0,
                f"ir-bounds-small-accessor: {target} not inlined "
                f"(parent={ir_bounds_call_count(sa_parent_clif, 'walkSlots', target)} "
                f"child={ir_bounds_call_count(sa_child_clif, 'walkSlots', target)})")
        require(any(name.split("$$")[-1] == target for name in clif_function_blocks(sa_child_clif.read_text(encoding="utf-8"))),
                f"ir-bounds-small-accessor: out-of-line definition {target} missing")
    positive("ir-bounds-small-accessor-output")
    positive("ir-bounds-small-accessor-inline")

    for side, compiler, lib in (("parent", parent_compiler, parent_lib), ("child", COMPILER, None)):
        st_clif, st_bin = compile_fixture(
            "ir-bounds/small_accessor_trap.talma", f"ir-bounds-small-trap-{side}",
            compiler=compiler, lib=lib, extra=extra,
        )
        assert st_bin is not None
        proc = run_command([str(st_bin)])
        require(proc.returncode == 136, f"ir-bounds-small-accessor-trap-{side}: rc={proc.returncode}")
        if side == "child":
            require(ir_bounds_call_count(st_clif, "runProbe", "probeSlot") == 0
                    and ir_bounds_call_count(st_clif, "runProbe", "patchSlot") == 0,
                    "ir-bounds-small-accessor-trap: checked accessor not inlined")
            positive("ir-bounds-small-accessor-inline-trap")
    positive("ir-bounds-small-accessor-trap")

    sc_parent_clif, sc_parent_bin = compile_fixture(
        "ir-bounds/small_accessor_canary.talma", "ir-bounds-small-canary-parent",
        compiler=parent_compiler, lib=parent_lib, extra=extra,
    )
    sc_child_clif, sc_child_bin = compile_fixture(
        "ir-bounds/small_accessor_canary.talma", "ir-bounds-small-canary-child", extra=extra,
    )
    assert sc_parent_bin is not None and sc_child_bin is not None
    sc_parent = run_command([str(sc_parent_bin)])
    sc_child = run_command([str(sc_child_bin)])
    require(sc_parent.returncode == 0 and sc_child.returncode == 0
            and sc_parent.stdout == sc_child.stdout == b"small-canary ok\n",
            f"ir-bounds-small-accessor-canary: parent rc={sc_parent.returncode} child rc={sc_child.returncode}")
    require(ir_bounds_call_count(sc_child_clif, "runCanary", "probeSlot") == 0
            and ir_bounds_call_count(sc_child_clif, "runCanary", "pokeSlot") == 0,
            "ir-bounds-small-accessor-canary: checked accessor not inlined")
    positive("ir-bounds-small-accessor-canary")

    for side, compiler, lib in (("parent", parent_compiler, parent_lib), ("child", COMPILER, None)):
        ss_clif, ss_bin = compile_fixture(
            "ir-bounds/small_accessor_store.talma", f"ir-bounds-small-store-{side}",
            compiler=compiler, lib=lib, extra=extra,
        )
        assert ss_bin is not None
        path = SCRATCH / f"ir-bounds-small-store-{side}.bin"
        if path.exists():
            path.unlink()
        proc = run_command([str(ss_bin), str(path)])
        require(proc.returncode == 136, f"ir-bounds-small-accessor-store-{side}: rc={proc.returncode}")
        data = path.read_bytes() if path.is_file() else b""
        require(len(data) >= 8 and int.from_bytes(data[:8], "little") == 4660,
                f"ir-bounds-small-accessor-store-{side}: store-before-trap value missing")
        if side == "child":
            require(ir_bounds_call_count(ss_clif, "runStore", "patchSlot") == 0,
                    "ir-bounds-small-accessor-store: checked accessor not inlined")
            positive("ir-bounds-small-accessor-inline-store")
    positive("ir-bounds-small-accessor-store")

    # Positive: nested TLet shadowed-binder facts do not leak to the outer
    # parameter's guard; both parent and child exit 136.
    fs_parent_clif, fs_parent_bin = compile_fixture(
        "ir-bounds/facts_shadow.talma", "ir-bounds-facts-shadow-parent",
        compiler=parent_compiler, lib=parent_lib, extra=extra,
    )
    fs_child_clif, fs_child_bin = compile_fixture(
        "ir-bounds/facts_shadow.talma", "ir-bounds-facts-shadow-child", extra=extra,
    )
    assert fs_parent_bin is not None and fs_child_bin is not None
    fs_parent_proc = run_command([str(fs_parent_bin)])
    fs_child_proc = run_command([str(fs_child_bin)])
    require(fs_parent_proc.returncode == 136 and fs_child_proc.returncode == 136
            and fs_parent_proc.stdout == fs_child_proc.stdout == b"",
            f"ir-bounds-facts-shadow: parent rc={fs_parent_proc.returncode} child rc={fs_child_proc.returncode} "
            f"child stdout={fs_child_proc.stdout!r}")
    fs_f_body = ir_bounds_function_block(fs_child_clif, "f")
    require(fs_f_body.count("iconst.i64 136") == 2,
            f"ir-bounds-facts-shadow: expected 2 guards in f, got {fs_f_body.count('iconst.i64 136')}")
    positive("ir-bounds-facts-shadow")

    # Positive: a compiler cost-rejected checked callee emits the structural
    # no-inline marker and the assembler leaves its 20 calls out-of-line.
    cre_parent_clif, cre_parent_bin = compile_fixture(
        "ir-bounds/cost_rejected_checked.talma", "ir-bounds-cost-boundary-parent",
        compiler=parent_compiler, lib=parent_lib, extra=extra,
    )
    cre_child_clif, cre_child_bin = compile_fixture(
        "ir-bounds/cost_rejected_checked.talma", "ir-bounds-cost-boundary-child", extra=extra,
    )
    assert cre_parent_bin is not None and cre_child_bin is not None
    cre_parent_proc = run_command([str(cre_parent_bin)])
    cre_child_proc = run_command([str(cre_child_bin)])
    require(cre_parent_proc.returncode == 0 and cre_child_proc.returncode == 0
            and cre_parent_proc.stdout == cre_child_proc.stdout == b"cost-rejected ok\n",
            f"ir-bounds-cost-rejected: parent rc={cre_parent_proc.returncode} child rc={cre_child_proc.returncode} "
            f"stdout={cre_child_proc.stdout!r}")
    cre_child_text = cre_child_clif.read_text(encoding="utf-8")
    require(any(line.startswith(";@noinline ") and line.split("$$")[-1] == "aliasSlot"
                for line in cre_child_text.splitlines()),
            "ir-bounds-cost-rejected: missing ;@noinline aliasSlot marker")
    require(ir_bounds_call_count(cre_child_clif, "runRejected", "aliasSlot") == 20,
            "ir-bounds-cost-rejected: expected 20 out-of-line aliasSlot calls in runRejected")
    cre_obj = SCRATCH / "ir-bounds-cost-boundary.o"
    cre_env = os.environ.copy()
    cre_env["TALMA_ASM_INLINE_STATS"] = "1"
    cre_asm = run_command([str(ASM), str(cre_child_clif), str(cre_obj)], env=cre_env)
    require_ok(cre_asm, "ir-bounds-cost-rejected assemble")
    cre_stats = cre_asm.stderr.decode("utf-8", "replace")
    require("eligible_callees=3 inlined_call_sites=4" in cre_stats
            and "inlined_instructions=113 rounds=2" in cre_stats,
            f"ir-bounds-cost-rejected: unexpected assembler stats: {cre_stats.strip()}")
    cre_relocs = run_command(["objdump", "-r", str(cre_obj)])
    require_ok(cre_relocs, "ir-bounds-cost-rejected objdump")
    cre_alias_relocs = sum(1 for line in cre_relocs.stdout.decode("utf-8", "replace").splitlines()
                           if "$$aliasSlot" in line)
    require(cre_alias_relocs == 20,
            f"ir-bounds-cost-rejected: expected 20 aliasSlot relocations, got {cre_alias_relocs}")
    positive("ir-bounds-cost-rejected-output")
    positive("ir-bounds-cost-rejected-boundary")

    # Fire-on-fault: remove a required guard without proof.
    proof_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", "(irbFactsHave factsAfter factIdx factLen)", "1"),
    ], "ir-bounds-fault-unproven-guard")
    _, mutant_bin = compile_fixture(
        "ir-bounds/trap_oob.talma", "ir-bounds-fault-unproven-run",
        compiler=proof_mutant, extra=extra,
    )
    assert mutant_bin is not None
    proc = run_command([str(mutant_bin)])
    rejected = proc.returncode != 136
    detail = f"rc={proc.returncode}"
    require(rejected, "ir-bounds-fault-unproven-guard: mutant was accepted")
    fault("ir-bounds-fault-unproven-guard")
    print(f"restored ir-bounds-fault-unproven-guard: rejected ({detail})")

    # Fire-on-fault: accept an over-budget checked callee.
    budget_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", "(defn irbMaxCalleeReplication () i64 2048)",
         "(defn irbMaxCalleeReplication () i64 999999)"),
    ], "ir-bounds-fault-overbudget")
    mutant_clif, mutant_bin = compile_fixture(
        "ir-bounds/cost_model.talma", "ir-bounds-fault-overbudget-run",
        compiler=budget_mutant, extra=extra,
    )
    assert mutant_bin is not None
    count = ir_bounds_call_count(mutant_clif, "runCost", "overBudget")
    rejected = count != 30
    detail = f"overBudget calls={count}"
    require(rejected, "ir-bounds-fault-overbudget: mutant was accepted")
    fault("ir-bounds-fault-overbudget")
    print(f"restored ir-bounds-fault-overbudget: rejected ({detail})")

    # Fire-on-fault: swap guard success and trap arms in irbOptIfGuard; the
    # mutant compiles and links, then out-of-range store_order executes the
    # success path instead of exiting 136.
    reorder_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "                              (if (iand (icmpEq cond1 cond0)\n"
         "                                        (iand (icmpEq th1 th0)\n"
         "                                              (icmpEq el1 el0)))\n"
         "                                  t\n"
         "                                  (tIf cond1 th1 el1))))))))))))))))",
         "                              (if 0\n"
         "                                  t\n"
         "                                  (tIf cond1 el1 el1))))))))))))))))"),
    ], "ir-bounds-fault-reorder")
    _, mutant_bin = compile_fixture(
        "ir-bounds/store_order.talma", "ir-bounds-fault-reorder-run",
        compiler=reorder_mutant, extra=extra,
    )
    assert mutant_bin is not None
    path = SCRATCH / "ir-bounds-fault-reorder.bin"
    if path.exists():
        path.unlink()
    proc = run_command([str(mutant_bin), str(path)])
    data = path.read_bytes() if path.is_file() else b""
    stored = int.from_bytes(data[:8], "little") if len(data) >= 8 else -1
    rejected = proc.returncode != 136 or stored != 4660
    detail = f"rc={proc.returncode} stored={stored}"
    require(rejected, "ir-bounds-fault-reorder: mutant was accepted")
    fault("ir-bounds-fault-reorder")
    print(f"restored ir-bounds-fault-reorder: rejected ({detail})")

    # Fire-on-fault: disable binder-shadow env invalidation; the mutant
    # compiles and links, then shadowRead substitutes the outer length into
    # the inner shadowed guard and exits 1 instead of trapping 136.
    shadow_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", "(if (irbEnvContainsVar env np nl)",
         "(if 0"),
    ], "ir-bounds-fault-shadow")
    _, mutant_bin = compile_fixture(
        "ir-bounds/hoist_shadow.talma", "ir-bounds-fault-shadow-run",
        compiler=shadow_mutant, extra=extra,
    )
    assert mutant_bin is not None
    proc = run_command([str(mutant_bin)])
    rejected = proc.returncode != 136
    detail = f"rc={proc.returncode}"
    require(rejected, "ir-bounds-fault-shadow: mutant was accepted")
    fault("ir-bounds-fault-shadow")
    print(f"restored ir-bounds-fault-shadow: rejected ({detail})")

    # Fire-on-fault: restore a 64-node exclusion and verify the small
    # accessor is no longer inlined into the caller loop.
    exclusion_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", "(if (icmpGt size (irbMaxCalleeNodes))",
         "(if (ior (icmpGt size (irbMaxCalleeNodes)) (icmpLe size 64))"),
    ], "ir-bounds-fault-small-exclusion")
    mutant_clif, mutant_bin = compile_fixture(
        "ir-bounds/small_accessor.talma", "ir-bounds-fault-small-exclusion-run",
        compiler=exclusion_mutant, extra=extra,
    )
    assert mutant_bin is not None
    proc = run_command([str(mutant_bin)])
    count = ir_bounds_call_count(mutant_clif, "walkSlots", "probeSlot")
    rejected = proc.returncode == 0 and proc.stdout == b"small-accessor ok\n" and count != 0
    detail = f"rc={proc.returncode} probeSlot_calls={count}"
    require(rejected, "ir-bounds-fault-small-exclusion: mutant was accepted")
    fault("ir-bounds-fault-small-exclusion")
    print(f"restored ir-bounds-fault-small-exclusion: rejected ({detail})")

    # Fire-on-fault: swap the lifted small-accessor guard success and trap
    # arms; the mutant compiles, links, and runs then exits 136 on the
    # in-bounds positive fixture.
    guard_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "            (if (icmpEq trapTh 1)\n"
         "                (tIf (tIfCond v) (tIfTh v) (tLet np nl (tIfEl v) b))\n"
         "                (tIf (tIfCond v) (tLet np nl (tIfTh v) b) (tIfEl v))))",
         "            (if (icmpEq trapTh 1)\n"
         "                (tIf (tIfCond v) (tLet np nl (tIfEl v) b) (tIfTh v))\n"
         "                (tIf (tIfCond v) (tIfEl v) (tLet np nl (tIfTh v) b))))"),
    ], "ir-bounds-fault-small-guard")
    _, mutant_bin = compile_fixture(
        "ir-bounds/small_accessor.talma", "ir-bounds-fault-small-guard-run",
        compiler=guard_mutant, extra=extra,
    )
    assert mutant_bin is not None
    proc = run_command([str(mutant_bin)])
    rejected = proc.returncode != 0 or proc.stdout != b"small-accessor ok\n"
    detail = f"rc={proc.returncode} stdout={proc.stdout!r}"
    require(rejected, "ir-bounds-fault-small-guard: mutant was accepted")
    fault("ir-bounds-fault-small-guard")
    print(f"restored ir-bounds-fault-small-guard: rejected ({detail})")

    # Fire-on-fault: drop the shadow filtering in irbFactsAfterTerm; the
    # nested shadowed-binder fixture then prints bad with exit 0.
    facts_shadow_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", "(let f1s (irbFactsShadow f1 np nl)", "(let f1s f1"),
        ("lib/cmp/bounds.talma",
         "(irbFactsShadow (irbFactsAfterTerm b f1s fns defns)\n"
         "                                        np nl)",
         "(irbFactsAfterTerm b f1s fns defns)"),
    ], "ir-bounds-fault-facts-shadow")
    _, mutant_bin = compile_fixture(
        "ir-bounds/facts_shadow.talma", "ir-bounds-fault-facts-shadow-run",
        compiler=facts_shadow_mutant, extra=extra,
    )
    assert mutant_bin is not None
    proc = run_command([str(mutant_bin)])
    rejected = proc.returncode != 136 or proc.stdout != b""
    detail = f"rc={proc.returncode} stdout={proc.stdout!r}"
    require(rejected, "ir-bounds-fault-facts-shadow: mutant was accepted")
    fault("ir-bounds-fault-facts-shadow")
    print(f"restored ir-bounds-fault-facts-shadow: rejected ({detail})")

    # Fire-on-fault: suppress the compiler no-inline marker; the assembler
    # then re-inlines the cost-rejected aliasSlot calls.
    marker_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", "(if (icmpEq (irbRejectedHas rej np nl) 1)",
         "(if 0"),
    ], "ir-bounds-fault-noinline-marker")
    mutant_clif, mutant_bin = compile_fixture(
        "ir-bounds/cost_rejected_checked.talma", "ir-bounds-fault-noinline-marker-run",
        compiler=marker_mutant, extra=extra,
    )
    assert mutant_bin is not None
    proc = run_command([str(mutant_bin)])
    mutant_obj = SCRATCH / "ir-bounds-fault-noinline-marker.o"
    mutant_asm = run_command([str(ASM), str(mutant_clif), str(mutant_obj)], env=cre_env)
    require_ok(mutant_asm, "ir-bounds-fault-noinline-marker assemble")
    mstats = mutant_asm.stderr.decode("utf-8", "replace")
    mrels = run_command(["objdump", "-r", str(mutant_obj)])
    require_ok(mrels, "ir-bounds-fault-noinline-marker objdump")
    malias = sum(1 for line in mrels.stdout.decode("utf-8", "replace").splitlines()
                 if "$$aliasSlot" in line)
    rejected = (proc.returncode == 0 and proc.stdout == b"cost-rejected ok\n"
                and "inlined_call_sites=4" not in mstats and malias != 20)
    detail = f"rc={proc.returncode} aliasSlot_relocs={malias}"
    require(rejected, "ir-bounds-fault-noinline-marker: mutant was accepted")
    fault("ir-bounds-fault-noinline-marker")
    print(f"restored ir-bounds-fault-noinline-marker: rejected ({detail})")



def waist_range_ordered_violation(text: str, suffix: str, terms: int, label: str) -> str | None:
    candidates = [
        body for name, body in clif_function_blocks(text).items()
        if name.split("$$")[-1] == suffix
    ]
    if len(candidates) != 1:
        return f"{label}: expected one {suffix} function, found {len(candidates)}"
    body = candidates[0]
    if " = bor " in body:
        return f"{label}: {suffix} kept boolean bor"
    if body.count(" = icmp ") != terms:
        return f"{label}: {suffix} icmp count {body.count(' = icmp ')} != {terms}"
    if body.count("brif ") != terms:
        return f"{label}: {suffix} brif count {body.count('brif ')} != {terms}"
    if body.count("iconst.i64 136") != 1:
        return f"{label}: {suffix} trap block count {body.count('iconst.i64 136')} != 1"
    blocks = _clif_block_graph(body)
    fnmap = _clif_fn_map(body)
    exit_blocks = {
        name for name, lines in blocks.items()
        if any(target == "exit" for target in _clif_call_targets(lines, fnmap))
        and re.search(r"iconst\.i64\s+136\b", "\n".join(lines)) is not None
    }
    if len(exit_blocks) != 1:
        return f"{label}: {suffix} expected one shared exit-136 block, found {len(exit_blocks)}"
    trap = next(iter(exit_blocks))
    chain_blocks = 0
    for name, lines in blocks.items():
        succ = _clif_brif_successors(lines)
        if succ is None:
            continue
        left, right = succ
        if trap in succ and left != right:
            chain_blocks += 1
            other = right if left == trap else left
            if other == trap or other not in blocks:
                return f"{label}: {suffix} malformed chain branch at {name}"
    if chain_blocks < terms:
        return f"{label}: {suffix} ordered chain brifs {chain_blocks} < {terms}"
    return None


def nested_guard_class_violation(text: str, suffix: str, terms: int, label: str) -> str | None:
    candidates = [
        body for name, body in clif_function_blocks(text).items()
        if name.split("$$")[-1] == suffix
    ]
    if len(candidates) != 1:
        return f"{label}: expected one {suffix} function, found {len(candidates)}"
    body = candidates[0]
    if body.count(" = bor ") != terms - 1:
        return f"{label}: {suffix} bor count {body.count(' = bor ')} != {terms - 1}"
    if body.count(" = band ") != 0:
        return f"{label}: {suffix} has band"
    if body.count(" = icmp ") != terms:
        return f"{label}: {suffix} icmp count {body.count(' = icmp ')} != {terms}"
    if body.count("brif ") != 1:
        return f"{label}: {suffix} brif count {body.count('brif ')} != 1"
    if body.count("iconst.i64 136") != 1:
        return f"{label}: {suffix} trap136 count {body.count('iconst.i64 136')} != 1"
    blocks = _clif_block_graph(body)
    fnmap = _clif_fn_map(body)
    exit_blocks = {
        name for name, lines in blocks.items()
        if any(target == "exit" for target in _clif_call_targets(lines, fnmap))
        and re.search(r"iconst\.i64\s+136\b", "\n".join(lines)) is not None
    }
    if len(exit_blocks) != 1:
        return f"{label}: {suffix} expected one exit-136 block, found {len(exit_blocks)}"
    return None


def suite_waist_checked_range() -> None:
    extra = ["-I", str(FIX / "waist-checked-range")]

    clif, binary, proc = expect_run(
        "waist-checked-range/ordered_ops.talma", "waist-range-ordered",
        rc=0, stdout=b"ordered-range ok\n", extra=extra, count=False,
    )
    text = clif.read_text(encoding="utf-8")
    positive("waist-range-ordered-output")
    for suffix, terms in (("qProbe2", 2), ("qProbe3", 3), ("qProbe4", 4), ("qStoreTrap", 2)):
        err = waist_range_ordered_violation(text, suffix, terms, "waist-range-ordered")
        require(err is None, f"waist-range-ordered: {err}")
        positive(f"waist-range-ordered-clif-{suffix}")
    q_iand = ir_bounds_function_block(clif, "qIand")
    require(" = band " in q_iand and " = bor " not in q_iand
            and q_iand.count("iconst.i64 136") == 1
            and q_iand.count("brif ") == 1,
            "waist-range-no-fire: iand guard shape changed")
    positive("waist-range-no-fire-iand-clif")
    q137 = ir_bounds_function_block(clif, "qTrap137")
    require(" = bor " in q137 and "iconst.i64 137" in q137
            and "iconst.i64 136" not in q137,
            "waist-range-no-fire: non-136 trap guard split or changed")
    positive("waist-range-no-fire-non136-clif")
    for suffix in ("qCallCond", "qLoadCond", "qStoreCond"):
        block = ir_bounds_function_block(clif, suffix)
        require(" = bor " in block and block.count("brif ") == 1,
                f"waist-range-no-fire: {suffix} impure condition was split")
    positive("waist-range-no-fire-impure-clif")
    qband = ir_bounds_function_block(clif, "qBand")
    require(" = band " in qband and "brif " not in qband,
            "waist-range-no-fire: value-position iand band changed")
    positive("waist-range-no-fire-value-band-clif")
    qor = ir_bounds_function_block(clif, "qValueOr")
    require(" = bor " in qor and "brif " not in qor,
            "waist-range-no-fire: value-position ior expression changed")
    positive("waist-range-no-fire-value-or-clif")

    obj = SCRATCH / "waist-range-ordered.o"
    asm = run_command([str(ASM), str(clif), str(obj)])
    require_ok(asm, "waist-range-ordered assemble")
    disasm = run_command(["objdump", "-d", str(obj)])
    require_ok(disasm, "waist-range-ordered disassemble")
    dis_text = disasm.stdout.decode("utf-8", "replace")
    require("qProbe2" in dis_text and "qProbe4" in dis_text and "j" in dis_text,
            "waist-range-ordered: disassembly missing split functions or branches")
    positive("waist-range-ordered-disassembly")

    for relative, label, expected_rc in (
        ("waist-checked-range/trap_negative.talma", "waist-range-trap-negative", 136),
        ("waist-checked-range/trap_upper.talma", "waist-range-trap-upper", 136),
        ("waist-checked-range/trap_three.talma", "waist-range-trap-three", 136),
        ("waist-checked-range/trap137.talma", "waist-range-trap137", 137),
        ("waist-checked-range/iand_trap.talma", "waist-range-iand-trap", 136),
    ):
        _, trap_bin, _ = expect_run(
            relative, label, rc=expected_rc, extra=extra, count=False,
        )
        positive(label)

    expect_run(
        "waist-checked-range/iand_no_fire.talma", "waist-range-iand-positive",
        rc=0, stdout=b"iand-out-of-range ok\n", extra=extra,
    )
    expect_run(
        "waist-checked-range/store_positive.talma", "waist-range-store-positive",
        rc=0, stdout=b"store-ordered ok\n", extra=extra,
    )
    # store_order needs a path argument and returns 136 after the pre-guard store.
    s_clif, s_bin = compile_fixture(
        "waist-checked-range/store_order.talma", "waist-range-store-trap", extra=extra,
    )
    assert s_bin is not None
    store_path = SCRATCH / "waist-range-store.bin"
    if store_path.exists():
        store_path.unlink()
    sproc = run_command([str(s_bin), str(store_path)])
    sdata = store_path.read_bytes() if store_path.is_file() else b""
    sfirst = int.from_bytes(sdata[:8], "little") if len(sdata) >= 8 else -1
    require(sproc.returncode == 136 and sfirst == 4660,
            f"waist-range-store-trap: rc={sproc.returncode} stored={sfirst}")
    positive("waist-range-store-trap")

    # Bounded activation class: a literal-136 disjunction guard nested under a
    # TLet or deeper term has no top-level guard TIf, so the post-fixpoint
    # lowering does not activate and the combined bor guard remains.
    nclif, nbin = compile_fixture(
        "waist-checked-range/nested_only.talma", "waist-range-nested-class",
        extra=extra,
    )
    assert nbin is not None
    nproc = run_command([str(nbin)])
    ntext = nclif.read_text(encoding="utf-8")
    require(nproc.returncode == 0 and nproc.stdout == b"",
            f"waist-range-nested-class: in-range run rc={nproc.returncode} stdout={nproc.stdout!r}")
    for suffix, terms in (("nestedProbe", 2), ("nestedDeep", 3)):
        err = nested_guard_class_violation(ntext, suffix, terms, "waist-range-nested-class")
        require(err is None, f"waist-range-nested-class: {err}")
    positive("waist-range-nested-class-positive")

    ntn_clif, ntn_bin = compile_fixture(
        "waist-checked-range/nested_only_trap_negative.talma",
        "waist-range-nested-class-neg", extra=extra,
    )
    assert ntn_bin is not None
    ntn_proc = run_command([str(ntn_bin)])
    err = nested_guard_class_violation(
        ntn_clif.read_text(encoding="utf-8"), "nestedProbe", 2, "waist-range-nested-class-neg",
    )
    require(ntn_proc.returncode == 136 and err is None,
            f"waist-range-nested-class-neg: rc={ntn_proc.returncode} err={err}")
    positive("waist-range-nested-class-negative-trap")

    ntu_clif, ntu_bin = compile_fixture(
        "waist-checked-range/nested_only_trap_upper.talma",
        "waist-range-nested-class-upper", extra=extra,
    )
    assert ntu_bin is not None
    ntu_proc = run_command([str(ntu_bin)])
    err = nested_guard_class_violation(
        ntu_clif.read_text(encoding="utf-8"), "nestedDeep", 3, "waist-range-nested-class-upper",
    )
    require(ntu_proc.returncode == 136 and err is None,
            f"waist-range-nested-class-upper: rc={ntu_proc.returncode} err={err}")
    positive("waist-range-nested-class-upper-trap")

    # Fire-on-fault structural arms reject a CLIF that removes the combined
    # guard, changes the trap code, or changes the recorded class shape.
    bor_line = re.search(r"(?m)^\s*v\d+ = bor v\d+, v\d+\n", ntext)
    require(bor_line is not None, "waist-range-nested-class: missing bor line")
    mutated_guard = ntext[:bor_line.start()] + ntext[bor_line.end():]
    err = nested_guard_class_violation(
        mutated_guard, "nestedProbe", 2, "waist-range-nested-class-remove-guard",
    )
    require(err is not None, "waist-range-nested-class-remove-guard: mutant was accepted")
    fault("waist-range-nested-class-remove-guard")
    print(f"restored waist-range-nested-class-remove-guard: rejected ({err})")

    trap136 = re.search(r"iconst\.i64 136", ntext)
    require(trap136 is not None, "waist-range-nested-class: missing trap 136")
    mutated_trap = ntext[:trap136.start()] + "iconst.i64 137" + ntext[trap136.end():]
    err = nested_guard_class_violation(
        mutated_trap, "nestedProbe", 2, "waist-range-nested-class-trap-code",
    )
    require(err is not None, "waist-range-nested-class-trap-code: mutant was accepted")
    fault("waist-range-nested-class-trap-code")
    print(f"restored waist-range-nested-class-trap-code: rejected ({err})")

    mutated_shape = ntext[:bor_line.start()] + bor_line.group(0).replace(" = bor ", " = band ", 1) + ntext[bor_line.end():]
    err = nested_guard_class_violation(
        mutated_shape, "nestedProbe", 2, "waist-range-nested-class-shape",
    )
    require(err is not None, "waist-range-nested-class-shape: mutant was accepted")
    fault("waist-range-nested-class-shape")
    print(f"restored waist-range-nested-class-shape: rejected ({err})")

    # Fire-on-fault: disable the ordered split; behavior stays correct but the
    # CLIF ordered-primitive arm rejects the boolean-materialized guard.
    disable_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "(icmpEq (irbIsExit136 th1 fns) 1)",
         "(icmpEq 0 1)"),
    ], "waist-range-fault-disable-split")
    mutant_clif, mutant_bin = compile_fixture(
        "waist-checked-range/ordered_ops.talma", "waist-range-fault-disable-run",
        compiler=disable_mutant, extra=extra,
    )
    assert mutant_bin is not None
    mproc = run_command([str(mutant_bin)])
    err = waist_range_ordered_violation(
        mutant_clif.read_text(encoding="utf-8"), "qProbe2", 2, "waist-range-fault-disable",
    )
    require(mproc.returncode == 0 and mproc.stdout == b"ordered-range ok\n"
            and err is not None,
            "waist-range-fault-disable-split: mutant was accepted")
    fault("waist-range-fault-disable-split")
    print(f"restored waist-range-fault-disable-split: rejected ({err})")

    # Fire-on-fault: swap trap and continuation on the final chain test; the
    # mutant compiles, links, runs, and exits 136 on the in-bounds positive.
    reorder_mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma",
         "              (let cw2 (cwcBrif cw vc bTrap bBody)\n"
         "                (let cw3 (cwcBlockHeader cw2 bTrap)\n"
         "                  (let cw4 (emitTail cw3 env ctx trap)\n"
         "                    (let cw5 (cwcBlockHeader cw4 bBody)\n"
         "                      (emitTail cw5 env ctx el)))))",
         "              (let cw2 (cwcBrif cw vc bBody bTrap)\n"
         "                (let cw3 (cwcBlockHeader cw2 bTrap)\n"
         "                  (let cw4 (emitTail cw3 env ctx trap)\n"
         "                    (let cw5 (cwcBlockHeader cw4 bBody)\n"
         "                      (emitTail cw5 env ctx el)))))"),
    ], "waist-range-fault-reorder")
    _, reorder_bin = compile_fixture(
        "waist-checked-range/ordered_ops.talma", "waist-range-fault-reorder-run",
        compiler=reorder_mutant, extra=extra,
    )
    assert reorder_bin is not None
    rproc = run_command([str(reorder_bin)])
    require(rproc.returncode != 0 or rproc.stdout != b"ordered-range ok\n",
            "waist-range-fault-reorder: mutant was accepted")
    fault("waist-range-fault-reorder")
    print(f"restored waist-range-fault-reorder: rejected (rc={rproc.returncode} stdout={rproc.stdout!r})")

    # Fire-on-fault: treat iand as a split disjunction; the mutant compiles,
    # links, runs, and traps 136 on the out-of-range iand_no_fire fixture.
    iand_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "(sliceEqCstr (tBuiltinNp t) (tBuiltinNl t) (addrOf irbBiIor))",
         "(ior (sliceEqCstr (tBuiltinNp t) (tBuiltinNl t) (addrOf irbBiIor))\n"
         "                     (sliceEqCstr (tBuiltinNp t) (tBuiltinNl t) (addrOf irbBiIand)))"),
    ], "waist-range-fault-iand-split")
    _, iand_bin = compile_fixture(
        "waist-checked-range/iand_no_fire.talma", "waist-range-fault-iand-run",
        compiler=iand_mutant, extra=extra,
    )
    assert iand_bin is not None
    iproc = run_command([str(iand_bin)])
    require(iproc.returncode == 136,
            f"waist-range-fault-iand-split: mutant was accepted rc={iproc.returncode}")
    fault("waist-range-fault-iand-split")
    print(f"restored waist-range-fault-iand-split: rejected (rc={iproc.returncode})")


# ---------------------------------------------------------------------------
# waist-bulk-slice: checked-range bulk copy/compare/scan contract
# ---------------------------------------------------------------------------


def expect_fixture_mutation_fault(relative: str, tag: str, old: str, new: str,
                                  *, expected_rc: int = 0) -> None:
    source = fixture(relative).read_text(encoding="utf-8")
    require(old in source, f"{tag}: fixture mutation matched no source text")
    root = SCRATCH / f"mutfix-{tag}"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    target = root / Path(relative).name
    target.write_text("(trusted)\n" + source.replace(old, new, 1), encoding="utf-8")
    _, binary = compile_source(target, f"mutfixture-{tag}", link=True)
    assert binary is not None
    proc = run_command([str(binary)])
    require(proc.returncode != expected_rc,
            f"{tag}: mutant was accepted rc={proc.returncode}")
    fault(tag)


def suite_waist_bulk_slice() -> None:
    positives = ("checked_copy", "checked_compare", "checked_scan", "canary_guard_page")
    for name in positives:
        expect_run(f"waist-bulk-slice/{name}.talma", f"wbs-{name}")
    for name in ("trap_copy_overlap", "trap_compare_len", "trap_scan_byte"):
        expect_run(f"waist-bulk-slice/{name}.talma", f"wbs-{name}", rc=136)

    copy_clif, copy_obj = compile_fixture(
        "waist-bulk-slice/checked_copy.talma", "wbs-copy-clif", link=False)
    compare_clif, compare_obj = compile_fixture(
        "waist-bulk-slice/checked_compare.talma", "wbs-compare-clif", link=False)
    scan_clif, scan_obj = compile_fixture(
        "waist-bulk-slice/checked_scan.talma", "wbs-scan-clif", link=False)
    assert copy_obj is not None and compare_obj is not None and scan_obj is not None
    copy_text = copy_clif.read_text(encoding="utf-8")
    compare_text = compare_clif.read_text(encoding="utf-8")
    scan_text = scan_clif.read_text(encoding="utf-8")

    copy_counts = bulk_path_guard_counts(copy_text, "copyChecked", "memcpy")
    require(copy_counts == [7, 8],
            f"wbs copy guard graph: counts {copy_counts} != [7, 8]")
    err = guard_before_bulk_violation(
        copy_text, "copyChecked", 7, bulk_symbol="memcpy", n_index=4)
    require(err is None, f"wbs copy guard graph: {err}")
    positive("wbs-copy-guard-before-bulk-clif")
    object_has_relocation(copy_obj, ("memcpy", "exit"), "wbs-copy-reloc")
    positive("wbs-copy-object-relocations")

    compare_counts = bulk_path_guard_counts(compare_text, "compareChecked", "memcmp")
    require(compare_counts == [7],
            f"wbs compare guard graph: counts {compare_counts} != [7]")
    err = guard_before_bulk_violation(
        compare_text, "compareChecked", 7, bulk_symbol="memcmp", n_index=4)
    require(err is None, f"wbs compare guard graph: {err}")
    compare_blocks = clif_function_blocks(compare_text)
    compare_body = [
        body for name, body in compare_blocks.items()
        if name.endswith("$$compareChecked")
    ]
    require(len(compare_body) == 1, "wbs compare: expected one compareChecked function")
    fnmap = _clif_fn_map(compare_body[0])
    blocks = _clif_block_graph(compare_body[0])
    memcmp_blocks = [
        name for name, lines in blocks.items()
        if any(target.endswith("$$memcmp") or target == "memcmp"
               for target in _clif_call_targets(lines, fnmap))
    ]
    require(len(memcmp_blocks) == 1, f"wbs compare: memcmp blocks {memcmp_blocks}")
    memcmp_text = "\n".join(blocks[memcmp_blocks[0]])
    require("return " in memcmp_text and "brif " not in memcmp_text,
            "wbs compare: compare result was not lowered to a direct return")
    positive("wbs-compare-guard-before-bulk-clif")
    positive("wbs-compare-direct-return-clif")
    object_has_relocation(compare_obj, ("memcmp", "exit"), "wbs-compare-reloc")
    positive("wbs-compare-object-relocations")

    scan_counts = bulk_path_guard_counts(scan_text, "scanChecked", "memchr")
    require(scan_counts == [6],
            f"wbs scan guard graph: counts {scan_counts} != [6]")
    err = guard_before_bulk_violation(
        scan_text, "scanChecked", 6, bulk_symbol="memchr", n_index=2)
    require(err is None, f"wbs scan guard graph: {err}")
    positive("wbs-scan-guard-before-bulk-clif")
    object_has_relocation(scan_obj, ("memchr", "exit"), "wbs-scan-reloc")
    positive("wbs-scan-object-relocations")

    for name in positives:
        _, binary = compile_fixture(f"waist-bulk-slice/{name}.talma", f"wbs-mc-{name}")
        assert binary is not None
        proc, counts = run_mc(binary)
        require(proc.returncode == 0 and counts[0] == counts[1]
                and counts[2] == 0 and counts[0] > 0,
                f"wbs {name} interposer counts={counts}")
        positive(f"wbs-{name}-interposer")
        valgrind_clean(binary, f"wbs-{name}")
        positive(f"wbs-{name}-valgrind")

    # Behavioral mutation, reorder, and guard-removal arms: each mutant
    # compiles, assembles, links, runs, and fails the observed behavior.
    expect_fixture_mutation_fault(
        "waist-bulk-slice/trap_copy_overlap.talma", "wbs-copy-overlap-guard-removal",
        "(if (iand (icmpEq (mkSpanData dst) (mkSpanData src))\n"
        "                        (iand (icmpLt dpos (iadd spos n))\n"
        "                              (icmpLt spos (iadd dpos n))))",
        "(if (icmpEq 0 1)",
        expected_rc=136,
    )
    expect_fixture_mutation_fault(
        "waist-bulk-slice/checked_copy.talma", "wbs-copy-return",
        "(let _ (memcpy (iadd (mkSpanData dst) dpos)\n"
        "                                     (iadd (mkSpanData src) spos) n)\n"
        "                        0)",
        "(let _ (memcpy (iadd (mkSpanData dst) dpos)\n"
        "                                     (iadd (mkSpanData src) spos) n)\n"
        "                        1)",
    )
    expect_fixture_mutation_fault(
        "waist-bulk-slice/checked_compare.talma", "wbs-compare-return",
        "(if (icmpEq (memcmp (iadd (mkSpanData a) apos)\n"
        "                                      (iadd (mkSpanData b) bpos) n) 0)\n"
        "                      1\n"
        "                      0)",
        "(if (icmpEq (memcmp (iadd (mkSpanData a) apos)\n"
        "                                      (iadd (mkSpanData b) bpos) n) 0)\n"
        "                      0\n"
        "                      1)",
    )
    expect_fixture_mutation_fault(
        "waist-bulk-slice/checked_scan.talma", "wbs-scan-return",
        "(isub p data)",
        "(iadd (isub p data) 1)",
    )
    expect_fixture_mutation_fault(
        "waist-bulk-slice/trap_scan_byte.talma", "wbs-scan-reorder",
        "(if (ior (icmpLt byte 0) (icmpGt byte 255))",
        "(if (iand (icmpNe n 0) (ior (icmpLt byte 0) (icmpGt byte 255)))",
        expected_rc=136,
    )

    # Compiler-pass fire-on-fault: dropping the base-identity short-circuit
    # makes a different-span overlapping-offset copy trap 136 instead of 0.
    pass_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "(tIf baseEq (tIf overlap th el) el)",
         "(tIf overlap th el)"),
    ], "wbs-pass-copy-shortcircuit")
    _, mutant_bin = compile_fixture(
        "waist-bulk-slice/checked_copy.talma", "wbs-pass-copy-shortcircuit-run",
        compiler=pass_mutant,
    )
    assert mutant_bin is not None
    mproc = run_command([str(mutant_bin)])
    require(mproc.returncode != 0,
            f"wbs-pass-copy-shortcircuit: mutant accepted rc={mproc.returncode}")
    fault("wbs-pass-copy-shortcircuit")


# ---------------------------------------------------------------------------
# waist-field-hoist: core-IR value-position guard-top inlining, pure
# field-projection hoisting with shadowing, and projection parameter extension
# ---------------------------------------------------------------------------


def suite_waist_field_hoist() -> None:
    extra = ["-I", str(FIX / "waist-field-hoist")]

    def block_call_count(clif: Path, function_suffix: str, target_suffix: str) -> int:
        body = ir_bounds_function_block(clif, function_suffix)
        fnmap: dict[str, str] = {}
        for match in re.finditer(r"(?m)^\s*(fn\d+)\s*=\s*%([^\s]+)\s+sig", body):
            fnmap[match.group(1)] = match.group(2)
        count = 0
        for match in re.finditer(r"(?m)^\s*(?:v\d+\s*=\s*)?call\s+(fn\d+)\(", body):
            target = fnmap.get(match.group(1), "")
            if target.split("$$")[-1] == target_suffix:
                count += 1
        return count

    vp_clif, vp_bin, _ = expect_run(
        "waist-field-hoist/value_position.talma", "wfh-value-position",
        rc=0, stdout=b"vp ok\n", extra=extra, count=False,
    )
    positive("wfh-value-position-output")
    require(block_call_count(vp_clif, "useBox", "zqGet") == 0,
            "wfh value-position: checked accessor call remained at a value position")
    positive("wfh-value-position-inline")
    require(block_call_count(vp_clif, "useBox", "MkZqBoxLen") == 1
            and block_call_count(vp_clif, "useBox", "MkZqBoxData") == 1,
            "wfh field-projection counts are not one entry binding each")
    positive("wfh-field-projection-count")

    sh_clif, sh_bin, _ = expect_run(
        "waist-field-hoist/shadow_handle.talma", "wfh-shadow-handle",
        rc=0, stdout=b"shadow ok\n", extra=extra, count=False,
    )
    positive("wfh-shadow-handle-output")
    require(block_call_count(sh_clif, "shadowBox", "MkZqBoxLen") >= 2
            and block_call_count(sh_clif, "shadowBox", "MkZqBoxData") >= 2,
            "wfh shadow-handle: inner shadowed handle did not receive a fresh read")
    positive("wfh-shadow-handle-fresh-read")

    ch_clif, ch_bin, _ = expect_run(
        "waist-field-hoist/changed_handle_rec.talma", "wfh-changed-handle-rec",
        rc=0, stdout=b"swapok\n", extra=extra, count=False,
    )
    positive("wfh-changed-handle-output")
    ch_rec = ir_bounds_function_block(ch_clif, "rec")
    require("rec(i64, i64, i64, i64) -> i64 tail" in ch_rec,
            "wfh changed-handle: tail-recursive projection parameter extension did not fire")
    positive("wfh-projection-param-extension")

    es_clif, es_bin, _ = expect_run(
        "waist-field-hoist/external_shadow_rec.talma", "wfh-external-shadow-rec",
        rc=0, stdout=b"extshadow\n", extra=extra, count=False,
    )
    positive("wfh-external-shadow-output")
    es_target = ir_bounds_function_block(es_clif, "target")
    require("target(i64, i64, i64) -> i64 tail" in es_target,
            "wfh external-shadow: projection parameter extension did not fire")
    positive("wfh-external-shadow-extension")

    is_clif, is_bin, _ = expect_run(
        "waist-field-hoist/identity_setter.talma", "wfh-identity-setter",
        rc=0, stdout=b"setter ok\n", extra=extra, count=False,
    )
    positive("wfh-identity-setter-output")
    require(block_call_count(is_clif, "useSetter", "boxSetIdentity") == 0,
            "wfh identity-setter: identity-return checked setter was not admitted and inlined")
    positive("wfh-identity-setter-inline")

    ss_clif, ss_bin, _ = expect_run(
        "waist-field-hoist/shadow_setter.talma", "wfh-shadow-setter",
        rc=0, stdout=b"tuple ok\n", extra=extra, count=False,
    )
    positive("wfh-shadow-setter-output")
    require(block_call_count(ss_clif, "useShadow", "shadowSet") == 1,
            "wfh shadow-setter: shadowed parameter return was admitted as identity")
    positive("wfh-shadow-setter-not-admitted")

    nf_clif, nf_bin, _ = expect_run(
        "waist-field-hoist/narrow_first.talma", "wfh-narrow-first",
        rc=0, stdout=b"narrow ok\n", extra=extra, count=False,
    )
    positive("wfh-narrow-first-output")
    require(block_call_count(nf_clif, "narrowCall", "zqGetUpper") >= 1,
            "wfh narrow-first: F090 restriction was not preserved")
    positive("wfh-narrow-first-skip")

    cb_clif, cb_bin, _ = expect_run(
        "waist-field-hoist/canary_boundary.talma", "wfh-canary-boundary",
        rc=0, stdout=b"canary ok\n", extra=extra, count=False,
    )
    positive("wfh-canary-boundary")

    for relative, label in (
        ("waist-field-hoist/trap_oob.talma", "wfh-trap-oob"),
        ("waist-field-hoist/narrow_trap.talma", "wfh-narrow-trap"),
    ):
        expect_run(relative, label, rc=136, extra=extra, count=False)
        positive(label)

    sb_clif, sb_bin = compile_fixture(
        "waist-field-hoist/store_before_trap.talma", "wfh-store-before-trap",
        extra=extra,
    )
    assert sb_bin is not None
    store_path = SCRATCH / "wfh-store-before-trap.bin"
    if store_path.exists():
        store_path.unlink()
    sproc = run_command([str(sb_bin), str(store_path)])
    sdata = store_path.read_bytes() if store_path.is_file() else b""
    sfirst = int.from_bytes(sdata[:8], "little") if len(sdata) >= 8 else -1
    require(sproc.returncode == 136 and sfirst == 4660,
            f"wfh-store-before-trap: rc={sproc.returncode} stored={sfirst}")
    positive("wfh-store-before-trap")

    for label, binary in (
        ("value-position", vp_bin),
        ("shadow-handle", sh_bin),
        ("changed-handle-rec", ch_bin),
        ("identity-setter", is_bin),
        ("narrow-first", nf_bin),
        ("canary-boundary", cb_bin),
    ):
        valgrind_clean(binary, f"wfh-{label}")
        positive(f"wfh-{label}-valgrind")

    # Fire-on-fault: restore the direct-only guard-top shape skip; the value
    # position call remains in CLIF while the binary still runs and matches.
    vp_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "(if (icmpEq (irbStCallerOk st) 1)",
         "(if (iand (icmpEq (irbStCallerOk st) 1) (icmpEq direct 1))"),
    ], "wfh-fault-vp-inline")
    mclif, mbin = compile_fixture(
        "waist-field-hoist/value_position.talma", "wfh-fault-vp-inline-run",
        compiler=vp_mutant, extra=extra,
    )
    assert mbin is not None
    mproc = run_command([str(mbin)])
    rejected = (mproc.returncode == 0 and mproc.stdout == b"vp ok\n"
                and block_call_count(mclif, "useBox", "zqGet") != 0)
    require(rejected, "wfh-fault-vp-inline: mutant was accepted")
    fault("wfh-fault-vp-inline")
    print("restored wfh-fault-vp-inline: rejected")

    # Fire-on-fault: disable pure field-projection collection; the accessor
    # count in useBox exceeds one while behavior stays correct.
    hoist_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "(sliceEq (tVarNp a0) (tVarNl a0) hnp hnl)",
         "(icmpEq 0 1)"),
    ], "wfh-fault-projection-hoist")
    mclif, mbin = compile_fixture(
        "waist-field-hoist/value_position.talma", "wfh-fault-projection-hoist-run",
        compiler=hoist_mutant, extra=extra,
    )
    assert mbin is not None
    mproc = run_command([str(mbin)])
    rejected = (mproc.returncode == 0 and mproc.stdout == b"vp ok\n"
                and (block_call_count(mclif, "useBox", "MkZqBoxLen") != 1
                     or block_call_count(mclif, "useBox", "MkZqBoxData") != 1))
    require(rejected, "wfh-fault-projection-hoist: mutant was accepted")
    fault("wfh-fault-projection-hoist")
    print("restored wfh-fault-projection-hoist: rejected")

    # Fire-on-fault: remove binder-shadow handling; the shadow fixture reads
    # the outer handle's cached binding for the inner shadowed handle.
    shadow_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "(if (irbEnvContainsVar env np nl)",
         "(if 0"),
    ], "wfh-fault-shadow")
    mclif, mbin = compile_fixture(
        "waist-field-hoist/shadow_handle.talma", "wfh-fault-shadow-run",
        compiler=shadow_mutant, extra=extra,
    )
    assert mbin is not None
    mproc = run_command([str(mbin)])
    rejected = mproc.returncode != 0 or mproc.stdout != b"shadow ok\n"
    require(rejected, "wfh-fault-shadow: mutant was accepted")
    fault("wfh-fault-shadow")
    print(f"restored wfh-fault-shadow: rejected rc={mproc.returncode} stdout={mproc.stdout!r}")

    # Fire-on-fault: swap the lifted guard trap and success arms; the
    # in-bounds positive fixture then exits 136 instead of producing output.
    guard_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "            (if (icmpEq trapTh 1)\n"
         "                (tIf (tIfCond v) (tIfTh v) (tLet np nl (tIfEl v) b))",
         "            (if (icmpEq trapTh 1)\n"
         "                (tIf (tIfCond v) (tLet np nl (tIfEl v) b) (tIfTh v))"),
    ], "wfh-fault-guard-order")
    mclif, mbin = compile_fixture(
        "waist-field-hoist/value_position.talma", "wfh-fault-guard-order-run",
        compiler=guard_mutant, extra=extra,
    )
    assert mbin is not None
    mproc = run_command([str(mbin)])
    rejected = mproc.returncode != 0 or mproc.stdout != b"vp ok\n"
    require(rejected, "wfh-fault-guard-order: mutant was accepted")
    fault("wfh-fault-guard-order")
    print(f"restored wfh-fault-guard-order: rejected rc={mproc.returncode}")

    # Fire-on-fault: reuse the cached self-call projection parameter instead
    # of recomputing it from the self call's actual handle arguments; the
    # swapped-handle recursion returns the old handle's length.
    extras_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "                (let ex (if (icmpEq reuse 1)\n"
         "                            (irbSubstLensActual lens actual recs)\n"
         "                            (irbSubstLensFresh lens actual))",
         "                (let ex (if (icmpEq reuse 1)\n"
         "                            (tVar (loadI64 r) (loadI64 (iadd r 8)))\n"
         "                            (irbSubstLensFresh lens actual))"),
    ], "wfh-fault-self-call-extras")
    mclif, mbin = compile_fixture(
        "waist-field-hoist/changed_handle_rec.talma", "wfh-fault-self-call-extras-run",
        compiler=extras_mutant, extra=extra,
    )
    assert mbin is not None
    mproc = run_command([str(mbin)])
    rejected = mproc.returncode != 0 or mproc.stdout != b"swapok\n"
    require(rejected, "wfh-fault-self-call-extras: mutant was accepted")
    fault("wfh-fault-self-call-extras")
    print(f"restored wfh-fault-self-call-extras: rejected rc={mproc.returncode} stdout={mproc.stdout!r}")

    # Fire-on-fault: revert external call-site projection substitution to the
    # unshadowed structural reuse; the shadowed handle call reuses outer h's
    # cached length and returns the wrong value.
    ext_shadow_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "(irbSubstLensShadowed lens actual gRecs sh)",
         "(irbSubstLensActual lens actual gRecs)"),
    ], "wfh-fault-external-shadow")
    mclif, mbin = compile_fixture(
        "waist-field-hoist/external_shadow_rec.talma", "wfh-fault-external-shadow-run",
        compiler=ext_shadow_mutant, extra=extra,
    )
    assert mbin is not None
    mproc = run_command([str(mbin)])
    rejected = mproc.returncode != 0 or mproc.stdout != b"extshadow\n"
    require(rejected, "wfh-fault-external-shadow: mutant was accepted")
    fault("wfh-fault-external-shadow")
    print(f"restored wfh-fault-external-shadow: rejected rc={mproc.returncode} stdout={mproc.stdout!r}")

    # Fire-on-fault: disable identity-return setter admission; the setter call
    # stays in useSetter instead of inlining.
    setter_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "                                (irbReturnsParam (defnEntryBody de)\n"
         "                                                 params fns\n"
         "                                                 (listNew 1))",
         "                                0"),
    ], "wfh-fault-identity-setter")
    mclif, mbin = compile_fixture(
        "waist-field-hoist/identity_setter.talma", "wfh-fault-identity-setter-run",
        compiler=setter_mutant, extra=extra,
    )
    assert mbin is not None
    mproc = run_command([str(mbin)])
    rejected = (mproc.returncode == 0 and mproc.stdout == b"setter ok\n"
                and block_call_count(mclif, "useSetter", "boxSetIdentity") != 0)
    require(rejected, "wfh-fault-identity-setter: mutant was accepted")
    fault("wfh-fault-identity-setter")
    print("restored wfh-fault-identity-setter: rejected")

    # Fire-on-fault: ignore binder shadowing in irbReturnsParam; the shadowed
    # parameter return is misclassified as identity and inlined into useShadow.
    shadow_setter_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "            (if (icmpEq (irbNameListHas shadow 0 (listLen shadow)\n"
         "                           (tVarNp t) (tVarNl t)) 1)\n"
         "                0",
         "            (if 0\n"
         "                0"),
    ], "wfh-fault-shadow-setter")
    mclif, mbin = compile_fixture(
        "waist-field-hoist/shadow_setter.talma", "wfh-fault-shadow-setter-run",
        compiler=shadow_setter_mutant, extra=extra,
    )
    assert mbin is not None
    mproc = run_command([str(mbin)])
    rejected = (mproc.returncode == 0 and mproc.stdout == b"tuple ok\n"
                and block_call_count(mclif, "useShadow", "shadowSet") != 1)
    require(rejected, "wfh-fault-shadow-setter: mutant was accepted")
    fault("wfh-fault-shadow-setter")
    print(f"restored wfh-fault-shadow-setter: rejected calls={block_call_count(mclif, 'useShadow', 'shadowSet')}")

    # Fire-on-fault: remove the F090 narrow-first restriction; the checked
    # callee is inlined into narrowCall and assembly fails or behavior breaks.
    narrow_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "(if (ior (icmpEq tag (tagLong)) (icmpEq tag (tagPtr)))\n"
         "                    1\n"
         "                    0)",
         "1"),
    ], "wfh-fault-caller-first")
    rejected = False
    detail = ""
    try:
        mclif, mbin = compile_fixture(
            "waist-field-hoist/narrow_first.talma", "wfh-fault-caller-first-run",
            compiler=narrow_mutant, extra=extra,
        )
        if mbin is not None:
            mproc = run_command([str(mbin)])
            rejected = (mproc.returncode != 0 or mproc.stdout != b"narrow ok\n")
            detail = f"rc={mproc.returncode} stdout={mproc.stdout!r}"
    except BehaviorError as exc:
        rejected = True
        detail = str(exc)
    require(rejected, "wfh-fault-caller-first: mutant was accepted")
    fault("wfh-fault-caller-first")
    print(f"restored wfh-fault-caller-first: rejected ({detail})")


# ---------------------------------------------------------------------------
# waist-bulk-specialize: call-site literal specialization of checked bulk
# wrappers and general pure literal/boolean folding on specialized bodies
# ---------------------------------------------------------------------------


def suite_waist_bulk_specialize() -> None:
    extra = ["-I", str(FIX / "waist-bulk-specialize")]

    def body(clif: Path, suffix: str) -> str:
        return ir_bounds_function_block(clif, suffix)

    def count_in(clif: Path, suffix: str, needle: str) -> int:
        return body(clif, suffix).count(needle)

    def zero_branch_count(clif: Path, suffix: str, bulk_symbol: str,
                          n_index: int) -> int:
        source = body(clif, suffix)
        fnmap = _clif_fn_map(source)
        blocks = _clif_block_graph(source)
        bulk_blocks = {
            name for name, lines in blocks.items()
            if any(target.endswith(f"$${bulk_symbol}") or target == bulk_symbol
                   for target in _clif_call_targets(lines, fnmap))
        }

        def reaches(name: str, seen: set[str]) -> bool:
            if name in bulk_blocks:
                return True
            if name in seen or name not in blocks:
                return False
            next_seen = set(seen)
            next_seen.add(name)
            return any(reaches(succ, next_seen) for succ in _clif_successors(blocks[name]))

        params_match = re.search(r"(?m)^block0\(([^)]*)\):", source)
        require(params_match is not None, f"{suffix}: missing entry block parameters")
        params = [item.split(":", 1)[0].strip() for item in params_match.group(1).split(",")]
        require(len(params) > n_index,
                f"{suffix}: expected parameter {n_index}, got {len(params)}")
        nvar = params[n_index]
        count = 0
        for lines in blocks.values():
            succ = _clif_brif_successors(lines)
            if succ is None:
                continue
            text_block = "\n".join(lines)
            if (re.search(rf"icmp eq\s+{re.escape(nvar)}\b|icmp eq\s+\S+,\s*{re.escape(nvar)}\b", text_block)
                    and re.search(r"iconst\.i64\s+0\b", text_block)
                    and reaches(succ[0], set()) != reaches(succ[1], set())):
                count += 1
        return count

    # Positive literal-range copy/compare specialization.
    pos_clif, pos_bin, _ = expect_run(
        "waist-bulk-specialize/positive_copy_compare.talma", "wbspec-positive",
        rc=0, stdout=b"bulk-specialize ok\n", extra=extra, count=False,
    )
    positive("wbspec-positive-output")
    pos_text = pos_clif.read_text(encoding="utf-8")
    require(ir_bounds_call_count(pos_clif, "litCopy", "zCopyChk") == 0
            and ir_bounds_call_count(pos_clif, "litEq", "zEqChk") == 0
            and ir_bounds_call_count(pos_clif, "runtimeCopy", "zCopyChk") == 0
            and ir_bounds_call_count(pos_clif, "runtimeEq", "zEqChk") == 0,
            "wbspec-positive: guarded bulk wrapper call remained at literal/runtime sites")
    positive("wbspec-bulk-wrapper-inline")
    require(bulk_path_guard_counts(pos_text, "zCopyChk", "memcpy") == [7, 8]
            and bulk_path_guard_counts(pos_text, "zEqChk", "memcmp") == [7],
            "wbspec-positive: out-of-line bulk wrapper guard graph changed")
    positive("wbspec-out-of-line-guards")
    require(bulk_path_guard_counts(pos_text, "litCopy", "memcpy") == [5]
            and bulk_path_guard_counts(pos_text, "litEq", "memcmp") == [4]
            and bulk_path_guard_counts(pos_text, "runtimeCopy", "memcpy") == [6]
            and bulk_path_guard_counts(pos_text, "runtimeEq", "memcmp") == [5],
            "wbspec-positive: inlined call-site guard counts unexpected")
    positive("wbspec-inlined-guard-counts")
    require(count_in(pos_clif, "litCopy", "iconst.i64 136") == 3
            and count_in(pos_clif, "litEq", "iconst.i64 136") == 2
            and count_in(pos_clif, "runtimeCopy", "iconst.i64 136") == 4
            and count_in(pos_clif, "runtimeEq", "iconst.i64 136") == 3,
            "wbspec-positive: constant negative/trap branches were not folded")
    positive("wbspec-literal-trap-fold")
    require(zero_branch_count(pos_clif, "litCopy", "memcpy", 0) == 0
            and zero_branch_count(pos_clif, "litEq", "memcmp", 0) == 0
            and zero_branch_count(pos_clif, "runtimeCopy", "memcpy", 2) == 1
            and zero_branch_count(pos_clif, "runtimeEq", "memcmp", 2) == 1,
            "wbspec-positive: literal zero branch folded or runtime zero branch missing")
    positive("wbspec-zero-branch-order")
    for suffix, sym in (("litCopy", "MkZSpanLen"), ("litCopy", "MkZSpanData"),
                        ("litEq", "MkZSpanLen"), ("litEq", "MkZSpanData"),
                        ("runtimeCopy", "MkZSpanLen"), ("runtimeCopy", "MkZSpanData")):
        require(ir_bounds_call_count(pos_clif, suffix, sym) == 2,
                f"wbspec-positive: {suffix} projection {sym} not hoisted to one per handle")
    positive("wbspec-projection-hoist")
    require(" = bor " not in body(pos_clif, "runtimeCopy"),
            "wbspec-positive: ior false identity did not fold runtime negative guard")
    positive("wbspec-boolean-identity")
    pos_obj_clif, pos_obj = compile_fixture(
        "waist-bulk-specialize/positive_copy_compare.talma", "wbspec-positive-obj",
        extra=extra, link=False,
    )
    assert pos_obj is not None
    require(ir_bounds_call_count(pos_obj_clif, "litCopy", "memcpy") == 1
            and ir_bounds_call_count(pos_obj_clif, "litEq", "memcmp") == 1,
            "wbspec-positive: inlined memcpy/memcmp call missing")
    positive("wbspec-bulk-call-preserved")
    object_has_relocation(pos_obj, ("memcpy", "memcmp", "exit"), "wbspec-positive-reloc")
    positive("wbspec-object-relocations")

    # Literal arithmetic, boolean absorbing, and literal TIf branch selection.
    lit_clif, lit_bin, _ = expect_run(
        "waist-bulk-specialize/literal_fold.talma", "wbspec-literal-fold",
        rc=0, stdout=b"literal-fold ok\n", extra=extra, count=False,
    )
    positive("wbspec-literal-fold-output")
    require(ir_bounds_call_count(lit_clif, "mixRuntime", "zMixChk") == 0
            and ir_bounds_call_count(lit_clif, "mixLit", "zMixChk") == 0
            and ir_bounds_call_count(lit_clif, "mixRuntime", "memcpy") == 1
            and ir_bounds_call_count(lit_clif, "mixLit", "memcpy") == 1,
            "wbspec-literal-fold: wrapper call not specialized")
    positive("wbspec-literal-fold-inline")
    require(count_in(lit_clif, "mixRuntime", "iconst.i64 136") == 1
            and count_in(lit_clif, "mixLit", "iconst.i64 136") == 1
            and " = band " not in body(lit_clif, "mixRuntime")
            and " = bor " not in body(lit_clif, "mixRuntime")
            and "iconst.i64 2" in body(lit_clif, "mixRuntime")
            and "isub" not in body(lit_clif, "mixLit")
            and body(lit_clif, "mixLit").count("icmp eq") == 0
            and body(lit_clif, "mixRuntime").count("icmp eq") == 1,
            "wbspec-literal-fold: absorbing/arithmetic/TIf folding did not fire")
    positive("wbspec-literal-fold-branches")

    # Trap, overlap, zero-length, guard-page, and store-before-trap arms.
    for name, fn, expected_exit, has_memcpy in (
        ("trap_neg_offset", "runNeg", 1, False),
        ("trap_neg_length", "runNegLen", 1, False),
        ("trap_neg_runtime", "runNegRt", 4, True),
        ("trap_oob_literal", "runOob", 3, True),
        ("trap_oob_runtime", "runOobRt", 4, True),
        ("trap_overlap", "runOverlap", 3, True),
    ):
        clif, _, _ = expect_run(
            f"waist-bulk-specialize/{name}.talma", f"wbspec-{name}",
            rc=136, extra=extra, count=False,
        )
        require(ir_bounds_call_count(clif, fn, "zCopyChk") == 0
                and count_in(clif, fn, "iconst.i64 136") == expected_exit
                and (ir_bounds_call_count(clif, fn, "memcpy") == 1) == has_memcpy,
                f"wbspec-{name}: folded guard shape unexpected")
        positive(f"wbspec-{name}")
        positive(f"wbspec-{name}-fold-shape")
    trap_rt, _ = compile_fixture(
        "waist-bulk-specialize/trap_neg_runtime.talma", "wbspec-trap-neg-runtime-obj",
        extra=extra, link=False,
    )
    require(" = bor " not in body(trap_rt, "runNegRt")
            and bulk_path_guard_counts(trap_rt.read_text(encoding="utf-8"), "runNegRt", "memcpy") == [6]
            and zero_branch_count(trap_rt, "runNegRt", "memcpy", 2) == 0,
            "wbspec-trap-neg-runtime: runtime guard/zero branch shape changed")
    positive("wbspec-trap-neg-runtime-order")
    trap_oob_rt, _ = compile_fixture(
        "waist-bulk-specialize/trap_oob_runtime.talma", "wbspec-trap-oob-runtime-obj",
        extra=extra, link=False,
    )
    require(bulk_path_guard_counts(trap_oob_rt.read_text(encoding="utf-8"), "runOobRt", "memcpy") == [6]
            and zero_branch_count(trap_oob_rt, "runOobRt", "memcpy", 2) == 1,
            "wbspec-trap-oob-runtime: runtime guard/zero branch shape changed")
    positive("wbspec-trap-oob-runtime-order")

    st_clif, st_bin = compile_fixture(
        "waist-bulk-specialize/trap_store_before_trap.talma", "wbspec-store-before-trap",
        extra=extra,
    )
    assert st_bin is not None
    st_path = SCRATCH / "wbspec-store-before-trap.bin"
    if st_path.exists():
        st_path.unlink()
    st_proc = run_command([str(st_bin), str(st_path)])
    st_data = st_path.read_bytes() if st_path.is_file() else b""
    st_first = int.from_bytes(st_data[:8], "little") if len(st_data) >= 8 else -1
    require(st_proc.returncode == 136 and st_first == 4660
            and ir_bounds_call_count(st_clif, "runStore", "zCopyChk") == 0
            and count_in(st_clif, "runStore", "iconst.i64 136") == 1
            and "store.i64" in body(st_clif, "runStore"),
            f"wbspec-store-before-trap: rc={st_proc.returncode} stored={st_first}")
    positive("wbspec-store-before-trap")

    gp_clif, gp_bin, _ = expect_run(
        "waist-bulk-specialize/trap_guard_page.talma", "wbspec-trap-guard-page",
        rc=136, extra=extra, count=False,
    )
    require(ir_bounds_call_count(gp_clif, "copyOverBoundary", "zCopyChk") == 0
            and count_in(gp_clif, "copyOverBoundary", "iconst.i64 136") == 3
            and ir_bounds_call_count(gp_clif, "copyOverBoundary", "memcpy") == 1,
            "wbspec-trap-guard-page: folded guard shape unexpected")
    positive("wbspec-trap-guard-page")

    cb_clif, cb_bin, _ = expect_run(
        "waist-bulk-specialize/canary_boundary.talma", "wbspec-canary-boundary",
        rc=0, stdout=b"canary ok\n", extra=extra, count=False,
    )
    positive("wbspec-canary-boundary")
    require(ir_bounds_call_count(cb_clif, "copyBoundary", "zCopyChk") == 0
            and count_in(cb_clif, "copyBoundary", "iconst.i64 136") == 3
            and bulk_path_guard_counts(cb_clif.read_text(encoding="utf-8"), "copyBoundary", "memcpy") == [5]
            and zero_branch_count(cb_clif, "copyBoundary", "memcpy", 0) == 0
            and ir_bounds_call_count(cb_clif, "copyBoundary", "memcpy") == 1,
            "wbspec-canary-boundary: inlined guard/projection shape unexpected")
    positive("wbspec-canary-boundary-clif")

    # Adversarial shadowing across TLet/TLambda and changed handles.
    sh_clif, sh_bin, _ = expect_run(
        "waist-bulk-specialize/shadow_adversarial.talma", "wbspec-shadow",
        rc=0, stdout=b"shadow-adversarial ok\n", extra=extra, count=False,
    )
    positive("wbspec-shadow-output")
    require(ir_bounds_call_count(sh_clif, "shadowLet", "zEqChk") == 0
            and ir_bounds_call_count(sh_clif, "shadowLet", "memcmp") == 2
            and ir_bounds_call_count(sh_clif, "shadowCalc", "zShadowChk") == 0
            and ir_bounds_call_count(sh_clif, "shadowCalc", "memcpy") == 1
            and ir_bounds_call_count(sh_clif, "shadowRec", "zEqChk") == 0
            and ir_bounds_call_count(sh_clif, "shadowRec", "memcmp") == 1
            and ir_bounds_call_count(sh_clif, "shadowExt", "shadowTarget") == 1
            and ir_bounds_call_count(sh_clif, "shadowSet", "zSetId") == 0
            and ir_bounds_call_count(sh_clif, "shadowSet", "MkZSpanLen") == 2,
            "wbspec-shadow: inlined wrapper/setter/shadow counts unexpected")
    positive("wbspec-shadow-inline")
    require("shadowRec(i64, i64, i64, i64, i64) -> i64 tail" in body(sh_clif, "shadowRec")
            and "shadowTarget(i64, i64, i64, i64) -> i64 tail" in body(sh_clif, "shadowTarget"),
            "wbspec-shadow: projection parameter extension did not fire")
    positive("wbspec-shadow-extension")
    require("malloc" in body(sh_clif, "shadowLambda")
            and "talmaDropClosure" in body(sh_clif, "shadowLambda"),
            "wbspec-shadow: TLambda scope fixture did not compile as expected")
    positive("wbspec-shadow-lambda")

    # Ownership and memory: drop-tracked Buffer parameters preserve counts.
    own_clif, own_bin, _ = expect_run(
        "waist-bulk-specialize/ownership_copy.talma", "wbspec-ownership",
        rc=0, stdout=b"ownership ok\n", extra=extra, count=False,
    )
    positive("wbspec-ownership-output")
    require(ir_bounds_call_count(own_clif, "doCopy", "zBufCopy") == 0
            and ir_bounds_call_count(own_clif, "doCopy", "memcpy") == 1
            and ir_bounds_call_count(own_clif, "doCopy", "MkBufferLen") == 2
            and ir_bounds_call_count(own_clif, "doCopy", "MkBufferData") == 2
            and count_in(own_clif, "doCopy", "iconst.i64 136") == 3
            and sum(ir_bounds_call_count(own_clif, "doCopy", sym)
                    for sym in ("talmaIncRc", "talmaDecRc", "talmaRcGuard")) == 0,
            "wbspec-ownership: inlined Buffer wrapper CLIF shape unexpected")
    positive("wbspec-ownership-clif")
    own_proc, own_counts = run_mc(own_bin)
    require(own_proc.returncode == 0 and own_proc.stdout == b"ownership ok\n"
            and own_counts[0] == own_counts[1] and own_counts[2] == 0 and own_counts[0] > 0,
            f"wbspec-ownership: heap interposer counts={own_counts}")
    positive("wbspec-ownership-interposer")

    for label, binary in (
        ("positive", pos_bin),
        ("literal-fold", lit_bin),
        ("canary-boundary", cb_bin),
        ("shadow", sh_bin),
        ("ownership", own_bin),
    ):
        valgrind_clean(binary, f"wbspec-{label}")
        positive(f"wbspec-{label}-valgrind")
    for label, binary in (
        ("positive", pos_bin),
        ("literal-fold", lit_bin),
        ("shadow", sh_bin),
    ):
        proc, counts = run_mc(binary)
        require(proc.returncode == 0 and counts[0] == counts[1]
                and counts[2] == 0 and counts[0] > 0,
                f"wbspec-{label}: heap interposer counts={counts}")
        positive(f"wbspec-{label}-interposer")

    # Fire-on-fault: disable guarded bulk-wrapper inlining; behavior stays
    # correct while the wrapper call remains and ownership counts are equal.
    bulk_old = ("(defn irbIsBulkExternSymbol ((np i64) (nl i64)) i64\n"
                "  (if (sliceEqCstr np nl (addrOf irbBiMemcpy)) 1\n"
                "  (if (sliceEqCstr np nl (addrOf irbBiMemcmp)) 1 0)))")
    bulk_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", bulk_old,
         "(defn irbIsBulkExternSymbol ((np i64) (nl i64)) i64 0)"),
    ], "wbspec-fault-nobulk")
    mut_own_clif, mut_own_bin = compile_fixture(
        "waist-bulk-specialize/ownership_copy.talma", "wbspec-fault-nobulk-own",
        compiler=bulk_mutant, extra=extra,
    )
    assert mut_own_bin is not None
    mut_own_proc, mut_own_counts = run_mc(mut_own_bin)
    require(mut_own_proc.returncode == 0
            and mut_own_proc.stdout == b"ownership ok\n"
            and mut_own_counts == own_counts
            and (ir_bounds_call_count(mut_own_clif, "doCopy", "zBufCopy") != 0
                 or count_in(mut_own_clif, "doCopy", "iconst.i64 136") != 3),
            f"wbspec-fault-nobulk: mutant accepted counts={mut_own_counts}")
    fault("wbspec-fault-nobulk")
    print("restored wbspec-fault-nobulk: rejected")

    # Fire-on-fault: disable literal folding; CLIF guard counts stay at the
    # unfused wrapper shape while behavior remains correct.
    fold_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "(let body2 (if (icmpNe bulk 0) (irbFoldTerm body1) body1)",
         "(let body2 body1"),
    ], "wbspec-fault-fold")
    fold_clif, fold_bin = compile_fixture(
        "waist-bulk-specialize/positive_copy_compare.talma", "wbspec-fault-fold-run",
        compiler=fold_mutant, extra=extra,
    )
    assert fold_bin is not None
    fold_proc = run_command([str(fold_bin)])
    rejected = (fold_proc.returncode != 0
                or fold_proc.stdout != b"bulk-specialize ok\n"
                or count_in(fold_clif, "litCopy", "iconst.i64 136") != 3
                or bulk_path_guard_counts(fold_clif.read_text(encoding="utf-8"), "litCopy", "memcpy") != [5])
    require(rejected, "wbspec-fault-fold: mutant was accepted")
    fault("wbspec-fault-fold")
    print("restored wbspec-fault-fold: rejected")

    # Fire-on-fault: swap literal TIf trap/success arms.
    select_old = ("            (if (icmpNe (tLitIntValue c) 0)\n"
                  "                (tIfTh t)\n"
                  "                (tIfEl t))")
    swap_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", select_old,
         "            (if (icmpNe (tLitIntValue c) 0)\n"
         "                (tIfEl t)\n"
         "                (tIfTh t))"),
    ], "wbspec-fault-swap")
    swap_clif, swap_bin = compile_fixture(
        "waist-bulk-specialize/positive_copy_compare.talma", "wbspec-fault-swap-run",
        compiler=swap_mutant, extra=extra,
    )
    assert swap_bin is not None
    swap_proc = run_command([str(swap_bin)])
    rejected = (swap_proc.returncode != 0
                or swap_proc.stdout != b"bulk-specialize ok\n")
    require(rejected, "wbspec-fault-swap: mutant was accepted")
    fault("wbspec-fault-swap")
    print(f"restored wbspec-fault-swap: rejected rc={swap_proc.returncode}")

    # Fire-on-fault: fold every inlined TIf to its then arm, ignoring the
    # nonconstant/nonpure condition.
    tif_old = ("    ((TIf c th el)\n"
               "      (let c1 (irbFoldTerm c)\n"
               "        (let th1 (irbFoldTerm th)\n"
               "          (let el1 (irbFoldTerm el)\n"
               "            (if (iand (icmpEq c1 c)\n"
               "                      (iand (icmpEq th1 th) (icmpEq el1 el)))\n"
               "                t\n"
               "                (tIf c1 th1 el1))))))")
    tif_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", tif_old, "    ((TIf c th el) th)"),
    ], "wbspec-fault-nonpure")
    tif_clif, tif_bin = compile_fixture(
        "waist-bulk-specialize/positive_copy_compare.talma", "wbspec-fault-nonpure-run",
        compiler=tif_mutant, extra=extra,
    )
    assert tif_bin is not None
    tif_proc = run_command([str(tif_bin)])
    rejected = (tif_proc.returncode != 0
                or tif_proc.stdout != b"bulk-specialize ok\n")
    require(rejected, "wbspec-fault-nonpure: mutant was accepted")
    fault("wbspec-fault-nonpure")
    print(f"restored wbspec-fault-nonpure: rejected rc={tif_proc.returncode}")

    # Fire-on-fault: ignore TLet binder shadowing in inline substitution; the
    # callee's inner len binder captures the outer call argument.
    shadow_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma",
         "(irbSubstTerm b0 (irbMapShadow map np nl))",
         "(irbSubstTerm b0 map)"),
    ], "wbspec-fault-shadow")
    shadow_clif, shadow_bin = compile_fixture(
        "waist-bulk-specialize/shadow_adversarial.talma", "wbspec-fault-shadow-run",
        compiler=shadow_mutant, extra=extra,
    )
    assert shadow_bin is not None
    shadow_proc = run_command([str(shadow_bin)])
    rejected = (shadow_proc.returncode != 0
                or shadow_proc.stdout != b"shadow-adversarial ok\n")
    require(rejected, "wbspec-fault-shadow: mutant was accepted")
    fault("wbspec-fault-shadow")
    print(f"restored wbspec-fault-shadow: rejected rc={shadow_proc.returncode}")

    # Fire-on-fault: always select the else arm for a literal TIf; the
    # literal negative-offset trap arm in trap_neg_offset.talma loses its
    # exit-136 trap (observed rc != 136).
    else_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", select_old, "            (tIfEl t)"),
    ], "wbspec-fault-else")
    else_clif, else_bin = compile_fixture(
        "waist-bulk-specialize/trap_neg_offset.talma", "wbspec-fault-else-run",
        compiler=else_mutant, extra=extra,
    )
    assert else_bin is not None
    else_proc = run_command([str(else_bin)])
    rejected = else_proc.returncode != 136
    require(rejected, f"wbspec-fault-else: mutant was accepted rc={else_proc.returncode}")
    fault("wbspec-fault-else")
    print(f"restored wbspec-fault-else: rejected rc={else_proc.returncode}")

    # Fire-on-fault: always select the then arm for a literal TIf; the
    # literal zero branch returns without copying.
    then_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", select_old, "            (tIfTh t)"),
    ], "wbspec-fault-then")
    then_clif, then_bin = compile_fixture(
        "waist-bulk-specialize/literal_fold.talma", "wbspec-fault-then-run",
        compiler=then_mutant, extra=extra,
    )
    assert then_bin is not None
    then_proc = run_command([str(then_bin)])
    rejected = (then_proc.returncode != 0
                or then_proc.stdout != b"literal-fold ok\n")
    require(rejected, "wbspec-fault-then: mutant was accepted")
    fault("wbspec-fault-then")
    print(f"restored wbspec-fault-then: rejected rc={then_proc.returncode}")

    # Fire-on-fault: disable pure field-projection hoisting used by the
    # inlined wrapper; behavior stays correct but projection counts change.
    proj_handle_old = ("(defn irbProjOnHandle ((t i64) (hnp i64) (hnl i64) (fns i64) (defns i64)) i64\n"
                       "  (if (icmpEq (tagOf t) (tagTCall))\n"
                       "      (if (icmpEq (tCallN t) 1)\n"
                       "          (if (irbIsPureFieldAccessor (tCallNp t) (tCallNl t) fns defns)\n"
                       "              (let a0 (loadI64 (tCallArgs t))\n"
                       "                (if (icmpEq (tagOf a0) (tagTVar))\n"
                       "                    (sliceEq (tVarNp a0) (tVarNl a0) hnp hnl)\n"
                       "                    0))\n"
                       "              0)\n"
                       "          0)\n"
                       "      0))")
    proj_acc_old = ("(defn irbCollectAccCalls ((t i64) (acc i64) (fns i64) (defns i64)) i64\n"
                    "  (if (icmpEq (tagOf t) (tagTCall))\n"
                    "      (if (irbIsPureAccessorCall t fns defns)\n"
                    "          (listPush acc t)\n"
                    "          acc)\n"
                    "      (if (icmpEq (tagOf t) (tagTBuiltin))\n"
                    "          (if (irbIsPureArith (tBuiltinNp t) (tBuiltinNl t))\n"
                    "              (irbCollectAccCallsArgs (tBuiltinArgs t) (tBuiltinN t) 0 acc fns defns)\n"
                    "              acc)\n"
                    "          acc)))")
    proj_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", proj_handle_old,
         "(defn irbProjOnHandle ((t i64) (hnp i64) (hnl i64) (fns i64) (defns i64)) i64 0)"),
        ("lib/cmp/bounds.talma", proj_acc_old,
         "(defn irbCollectAccCalls ((t i64) (acc i64) (fns i64) (defns i64)) i64 acc)"),
    ], "wbspec-fault-proj")
    proj_clif, proj_bin = compile_fixture(
        "waist-bulk-specialize/positive_copy_compare.talma", "wbspec-fault-proj-run",
        compiler=proj_mutant, extra=extra,
    )
    assert proj_bin is not None
    proj_proc = run_command([str(proj_bin)])
    rejected = (proj_proc.returncode != 0
                or proj_proc.stdout != b"bulk-specialize ok\n"
                or ir_bounds_call_count(proj_clif, "litCopy", "MkZSpanLen") != 2
                or ir_bounds_call_count(proj_clif, "litCopy", "MkZSpanData") != 2)
    require(rejected, "wbspec-fault-proj: mutant was accepted")
    fault("wbspec-fault-proj")
    print("restored wbspec-fault-proj: rejected")

    # Fire-on-fault: remove literal TIf branch selection; the folded literal
    # trap/zero branches remain as runtime branches.
    lit_old = ("(defn irbSelectLitIf ((t i64)) i64\n"
               "  (if (icmpEq (tagOf t) (tagTIf))\n"
               "      (let c (tIfCond t)\n"
               "        (if (icmpEq (tagOf c) (tagTLitInt))\n"
               "            (if (icmpNe (tLitIntValue c) 0)\n"
               "                (tIfTh t)\n"
               "                (tIfEl t))\n"
               "            t))\n"
               "      t))")
    lit_sel_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", lit_old,
         "(defn irbSelectLitIf ((t i64)) i64 t)"),
    ], "wbspec-fault-litselect")
    sel_clif, sel_bin = compile_fixture(
        "waist-bulk-specialize/positive_copy_compare.talma", "wbspec-fault-litselect-run",
        compiler=lit_sel_mutant, extra=extra,
    )
    assert sel_bin is not None
    sel_proc = run_command([str(sel_bin)])
    rejected = (sel_proc.returncode != 0
                or sel_proc.stdout != b"bulk-specialize ok\n"
                or count_in(sel_clif, "litCopy", "iconst.i64 136") != 3)
    require(rejected, "wbspec-fault-litselect: mutant was accepted")
    fault("wbspec-fault-litselect")
    print("restored wbspec-fault-litselect: rejected")

    # Fire-on-fault: break the ior false identity; a folded literal guard
    # becomes true and traps a valid call.
    bool_old = ("      (if (irbFoldLitIs a0 0)\n"
                "          a1")
    bool_mutant = fault_compiler_edits([
        ("lib/cmp/bounds.talma", bool_old,
         "      (if (irbFoldLitIs a0 0)\n"
         "          (tLitInt 1)"),
    ], "wbspec-fault-bool")
    bool_clif, bool_bin = compile_fixture(
        "waist-bulk-specialize/positive_copy_compare.talma", "wbspec-fault-bool-run",
        compiler=bool_mutant, extra=extra,
    )
    assert bool_bin is not None
    bool_proc = run_command([str(bool_bin)])
    rejected = (bool_proc.returncode != 0
                or bool_proc.stdout != b"bulk-specialize ok\n")
    require(rejected, "wbspec-fault-bool: mutant was accepted")
    fault("wbspec-fault-bool")
    print(f"restored wbspec-fault-bool: rejected rc={bool_proc.returncode}")



_cl_parent_state = None
_cl_interposer_cache = None


def cl_parent_state() -> dict:
    global _cl_parent_state
    if _cl_parent_state is not None:
        return _cl_parent_state
    table = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    require(len(table) >= 3, "compiler-lifetime: ledger table has no parent row")
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table[2:]]
    matches = [i for i, row in enumerate(rows) if row[0] == "compiler-lifetime"]
    require(len(matches) == 1, "compiler-lifetime: ledger has no unique compiler-lifetime row")
    index = matches[0]
    require(index >= 1, "compiler-lifetime: ledger row has no parent tier row")
    parent_row = rows[index - 1]
    parent_name = parent_row[0]
    resolved = run_command(["git", "rev-parse", "--verify", f"tier/{parent_name}^{{commit}}"], cwd=ROOT)
    require_ok(resolved, "compiler-lifetime resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    parent_size = int(parent_row[2])
    parent_sha = parent_row[3]
    destination = SCRATCH / "cl-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "compiler-lifetime materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "compiler-lifetime: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == parent_size, "compiler-lifetime: parent seed size mismatch")
    require(digest(parent_bytes) == parent_sha, "compiler-lifetime: parent seed sha256 mismatch")
    parent_obj = SCRATCH / "cl-parent-compiler.o"
    parent_compiler = SCRATCH / "cl-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "compiler-lifetime assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "compiler-lifetime link parent compiler")
    _cl_parent_state = {
        "name": parent_name,
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "compiler": parent_compiler,
        "seed": parent_frozen,
    }
    return _cl_parent_state


def cl_interposer() -> Path:
    global _cl_interposer_cache
    if _cl_interposer_cache is not None:
        return _cl_interposer_cache
    source = fixture("compiler-lifetime/interposer.c")
    library = SCRATCH / "cl-interposer.so"
    require_ok(run_command([
        "cc", "-shared", "-fPIC", "-O2", "-o", str(library), str(source), "-ldl",
    ]), "compiler-lifetime build interposer")
    _cl_interposer_cache = library
    return library


def cl_parse_total(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("TOTAL "):
            return {key: int(value) for key, value in
                    (item.split("=", 1) for item in line.split()[1:])}
    raise RestoredError(f"compiler-lifetime: missing TOTAL in report {path.name}")


def cl_parse_cycles(path: Path) -> dict[int, dict[str, int]]:
    rows: dict[int, dict[str, int]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("CYCLE "):
            continue
        parts = line.split()
        cycle = int(parts[1])
        rows[cycle] = {key: int(value) for key, value in
                       (item.split("=", 1) for item in parts[2:])}
    return rows


def cl_interposed_run(cmd: list[str], tag: str, *, env_extra: dict | None = None) -> tuple[subprocess.CompletedProcess[bytes], dict]:
    env = os.environ.copy()
    env["LD_PRELOAD"] = str(cl_interposer())
    report = SCRATCH / f"cl-report-{tag}"
    if report.exists():
        report.unlink()
    if env_extra:
        env.update(env_extra)
    if "TALMA_MC_REPORT" not in env:
        env["CLP_REPORT"] = str(report)
        report_key = "CLP_REPORT"
    else:
        report_key = "TALMA_MC_REPORT"
    proc = run_command(cmd, cwd=ROOT, env=env)
    require(proc.returncode == 0, f"compiler-lifetime {tag}: rc={proc.returncode}: {proc.stderr[:200]!r}")
    totals = cl_parse_total(Path(env[report_key])) if report_key == "CLP_REPORT" else None
    return proc, totals


def cl_probe_run(compiler: Path, tag: str) -> tuple[subprocess.CompletedProcess[bytes], dict]:
    return cl_interposed_run([
        str(compiler), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], tag)


def suite_compiler_lifetime() -> None:
    parent_state = cl_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]

    # Positive lexical/parser fixture: child run output, parent/child CLIF
    # byte equality, and full token coverage (comments, trivia, escapes,
    # negative/decimal/hex ints, dashed identifiers, nested lists, byte lists).
    expected_out = b'lex\nzero\x00slash\\quote"\nHI\n'
    parent_clif, _ = compile_source(
        fixture("compiler-lifetime/lex_parse_positive.talma"), "cl-lex-parent",
        compiler=parent_compiler, lib=parent_lib, link=False,
    )
    child_clif, child_bin = compile_fixture(
        "compiler-lifetime/lex_parse_positive.talma", "cl-lex-child",
    )
    assert child_bin is not None
    require(parent_clif.read_bytes() == child_clif.read_bytes(),
            "compiler-lifetime: parent/child positive fixture CLIF differ")
    run = run_command([str(child_bin)])
    require(run.returncode == 0 and run.stdout == expected_out,
            f"compiler-lifetime: positive fixture output mismatch rc={run.returncode} out={run.stdout!r}")
    positive("cl-lex-parse-positive")

    # Error fixture: identical exit status and diagnostic text (including line
    # and column) under parent and child compilers.
    parent_err = compile_proc("compiler-lifetime/lex_parse_error.talma",
                              compiler=parent_compiler, lib=parent_lib)
    child_err = compile_proc("compiler-lifetime/lex_parse_error.talma")
    require(parent_err.returncode == 1 and child_err.returncode == 1,
            f"compiler-lifetime: error fixture rc parent={parent_err.returncode} child={child_err.returncode}")
    require(parent_err.stderr == child_err.stderr,
            "compiler-lifetime: parent/child error diagnostic differs")
    require(b":4:12:" in child_err.stderr and b"bare `-`" in child_err.stderr,
            f"compiler-lifetime: error diagnostic missing position/text: {child_err.stderr[:120]!r}")
    require(not parent_err.stdout and not child_err.stdout,
            "compiler-lifetime: error fixture emitted CLIF")
    positive("cl-lex-parse-error-parity")

    # Fixed-probe interposer arm: parent baseline and current child counts
    # match the recorded measurements and the child live heap drops below
    # the parent (candidate-1 plus cw thread tuple subset on the current child).
    parent_probe, parent_totals = cl_probe_run(parent_compiler, "probe-parent")
    child_probe, child_totals = cl_probe_run(COMPILER, "probe-child")
    require(parent_probe.stdout == child_probe.stdout,
            "compiler-lifetime: parent/child fixed-probe output differs")
    require(digest(child_probe.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            f"compiler-lifetime: fixed-probe output hash changed: {digest(child_probe.stdout)}")
    require(parent_totals["live"] == 26888 and parent_totals["live_requested_bytes"] == 838864,
            f"compiler-lifetime: parent fixed-probe baseline changed: {parent_totals}")
    require(child_totals["live"] == 8722 and child_totals["live_requested_bytes"] == 312704,
            f"compiler-lifetime: child fixed-probe counts changed: {child_totals}")
    require(child_totals["live"] == child_totals["malloc"] - child_totals["free"],
            f"compiler-lifetime: child fixed-probe malloc-free mismatch: {child_totals}")
    require(child_totals["invalid_free"] == 0 and child_totals["double_free"] == 0,
            f"compiler-lifetime: child fixed-probe invalid/double free: {child_totals}")
    require(child_totals["live"] < parent_totals["live"]
            and child_totals["live_requested_bytes"] < parent_totals["live_requested_bytes"],
            "compiler-lifetime: child fixed-probe heap did not drop below parent")
    positive("cl-fixed-probe-interposer")

    # Positive multi-compile arm: child driver, one versus two measured cycles,
    # all cycle outputs equal direct compile, per-cycle live growth strictly
    # below parent and equal to the recorded child value.
    driver_clif, _ = compile_fixture("current/multi_compile_driver.talma", "cl-mc-driver", link=False)
    driver_obj = SCRATCH / "cl-mc-driver.o"
    driver_bin = SCRATCH / "cl-mc-driver"
    mark_src = fixture("current/multi_compile_mark.c")
    require_ok(run_command(["cc", "-o", str(driver_bin), str(driver_obj), str(mark_src), "-ldl"]),
               "compiler-lifetime link multi-compile driver")
    direct_clif, _ = compile_fixture("current/k14_select_probe.talma", "cl-mc-direct", link=False)
    direct_bytes = direct_clif.read_bytes()
    growths = []
    for max_cycle in (1, 2):
        out_dir = SCRATCH / f"cl-mc-cycles-{max_cycle}"
        if out_dir.exists():
            shutil.rmtree(out_dir)
        out_dir.mkdir()
        report = SCRATCH / f"cl-mc-report-{max_cycle}"
        if report.exists():
            report.unlink()
        env = os.environ.copy()
        env["LD_PRELOAD"] = str(cl_interposer())
        env["TALMA_MC_MAX_CYCLE"] = str(max_cycle)
        env["TALMA_MC_DIR"] = str(out_dir)
        env["TALMA_MC_REPORT"] = str(report)
        proc = run_command([
            str(driver_bin), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
        ], cwd=ROOT, env=env)
        require(proc.returncode == 0, f"compiler-lifetime mc max={max_cycle}: rc={proc.returncode}")
        cycles = cl_parse_cycles(report)
        require(sorted(cycles) == list(range(max_cycle + 1)),
                f"compiler-lifetime mc max={max_cycle}: cycle rows {sorted(cycles)}")
        for cycle in range(max_cycle + 1):
            emitted = out_dir / f"cycle_{cycle}.clif"
            require(emitted.is_file() and emitted.read_bytes() == direct_bytes,
                    f"compiler-lifetime mc max={max_cycle}: cycle {cycle} output differs from direct compile")
            row = cycles[cycle]
            require(row["invalid_free"] == 0 and row["double_free"] == 0
                    and row["live"] == row["malloc"] - row["free"],
                    f"compiler-lifetime mc max={max_cycle}: cycle {cycle} invalid counters {row}")
        growth_blocks = cycles[1]["live"] - cycles[0]["live"]
        growth_bytes = cycles[1]["live_requested_bytes"] - cycles[0]["live_requested_bytes"]
        require(growth_blocks == 8721 and growth_bytes == 312672,
                f"compiler-lifetime mc max={max_cycle}: per-cycle growth {(growth_blocks, growth_bytes)}")
        require(growth_blocks < 26887 and growth_bytes < 838832,
                f"compiler-lifetime mc max={max_cycle}: per-cycle growth not below parent")
        growths.append((growth_blocks, growth_bytes))
    require(growths[0] == growths[1], "compiler-lifetime: one/two-cycle growth differs")
    positive("cl-multi-compile")

    # Valgrind invalid-access arms with --leak-check=no (zero errors).
    valgrind = shutil.which("valgrind")
    require(valgrind is not None, "compiler-lifetime: valgrind is required")
    probe_log = SCRATCH / "cl-vg-probe.log"
    probe_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={probe_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(probe_vg.returncode == 0, f"compiler-lifetime valgrind probe: rc={probe_vg.returncode}")
    probe_log_text = probe_log.read_bytes() if probe_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in probe_log_text and b"Invalid " not in probe_log_text,
            "compiler-lifetime valgrind probe: errors reported")
    positive("cl-valgrind-probe")

    vg_dir = SCRATCH / "cl-vg-cycles"
    if vg_dir.exists():
        shutil.rmtree(vg_dir)
    vg_dir.mkdir()
    driver_log = SCRATCH / "cl-vg-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(vg_dir)
    driver_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={driver_log}",
        str(driver_bin), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(driver_vg.returncode == 0, f"compiler-lifetime valgrind driver: rc={driver_vg.returncode}")
    driver_log_text = driver_log.read_bytes() if driver_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in driver_log_text and b"Invalid " not in driver_log_text,
            "compiler-lifetime valgrind driver: invalid access reported")
    require(len(list(vg_dir.glob("cycle_*.clif"))) == 3,
            "compiler-lifetime valgrind driver: cycle outputs missing")
    positive("cl-valgrind-driver2")

    # Fire-on-fault: removing the lexer state-cell free leaks one 40-byte cell
    # per tokenize call (two calls per compile on the fixed probe: source and
    # injected prelude), so fixed-probe live count/bytes rise by two cells.
    tokenize_free_old = (
        "  (let s (lsMake src len)\n"
        "    (let acc (tokenizeGo s (listNew 64))\n"
        "      (let _ (free s)\n"
        "        acc))))"
    )
    tokenize_nofree_new = (
        "  (let s (lsMake src len)\n"
        "    (tokenizeGo s (listNew 64))))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/lexer.talma", tokenize_free_old, tokenize_nofree_new),
    ], "cl-fault-nofree-tokenize")
    _, totals = cl_probe_run(mutant, "fault-nofree-tokenize")
    require(totals["live"] == 8724 and totals["live_requested_bytes"] == 312784,
            f"cl-fault-nofree-tokenize: mutant counts {totals}")
    fault("cl-fault-nofree-tokenize")

    # Fire-on-fault: removing the parser cursor-cell free leaks one 8-byte cell
    # per parseUnit call (two calls per compile on the fixed probe).
    parse_free_old = (
        "  (let c (malloc 8)\n"
        "    (let _ (pcSet c 0)\n"
        "      (let nodes (parseUnitGo toks c (listNew 16))\n"
        "        (let _ (free c)\n"
        "          nodes)))))"
    )
    parse_nofree_new = (
        "  (let c (malloc 8)\n"
        "    (let _ (pcSet c 0)\n"
        "      (parseUnitGo toks c (listNew 16)))))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/parser.talma", parse_free_old, parse_nofree_new),
    ], "cl-fault-nofree-parse")
    _, totals = cl_probe_run(mutant, "fault-nofree-parse")
    require(totals["live"] == 8724 and totals["live_requested_bytes"] == 312720,
            f"cl-fault-nofree-parse: mutant counts {totals}")
    fault("cl-fault-nofree-parse")

    # Fire-on-fault: reallocating a fresh 40-byte state cell per lsAdvance
    # without freeing the old cell raises the fixed-probe live heap by the
    # parent lsAdvance state-tuple bucket (5,043 blocks / 201,720 bytes).
    advance_old = (
        "(defn lsAdvance ((s i64)) i64\n"
        "  (let b (loadI8 (iadd (lsSrc s) (lsOff s)))\n"
        "    (let _ (storeI64 (iadd (lsOff s) 1) (iadd s 16))\n"
        "      (if (icmpEq b 10)\n"
        "          (let _ (storeI64 (iadd (lsLine s) 1) (iadd s 24))\n"
        "            (let _ (storeI64 1 (iadd s 32))\n"
        "              s))\n"
        "          (let _ (storeI64 (iadd (lsCol s) 1) (iadd s 32))\n"
        "            s)))))"
    )
    advance_realloc_new = (
        "(defn lsAdvance ((s i64)) i64\n"
        "  (let _ (malloc 40)\n"
        "    (let b (loadI8 (iadd (lsSrc s) (lsOff s)))\n"
        "      (let _ (storeI64 (iadd (lsOff s) 1) (iadd s 16))\n"
        "        (if (icmpEq b 10)\n"
        "            (let _ (storeI64 (iadd (lsLine s) 1) (iadd s 24))\n"
        "              (let _ (storeI64 1 (iadd s 32))\n"
        "                s))\n"
        "            (let _ (storeI64 (iadd (lsCol s) 1) (iadd s 32))\n"
        "              s))))))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/lexer.talma", advance_old, advance_realloc_new),
    ], "cl-fault-realloc-advance")
    _, totals = cl_probe_run(mutant, "fault-realloc-advance")
    require(totals["live"] == 8722 + 5043 and totals["live_requested_bytes"] == 312704 + 201720,
            f"cl-fault-realloc-advance: mutant counts {totals}")
    fault("cl-fault-realloc-advance")

    # Fire-on-fault: duplicated state-cell free rejected by Valgrind with
    # invalid-free evidence.
    tokenize_double_new = (
        "  (let s (lsMake src len)\n"
        "    (let acc (tokenizeGo s (listNew 64))\n"
        "      (let _ (free s)\n"
        "        (let _ (free s)\n"
        "          acc)))))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/lexer.talma", tokenize_free_old, tokenize_double_new),
    ], "cl-fault-double-free")
    double_log = SCRATCH / "cl-vg-double.log"
    double_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={double_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    double_text = double_log.read_bytes() if double_log.is_file() else b""
    require(double_proc.returncode != 0 and re.search(rb"Invalid free", double_text) is not None,
            "cl-fault-double-free: Valgrind did not reject the mutant with invalid free")
    fault("cl-fault-double-free")

    # Fire-on-fault: state cell freed before tokenizeGo reads it rejected by
    # Valgrind with invalid read/write evidence.
    tokenize_stale_new = (
        "  (let s (lsMake src len)\n"
        "    (let _ (free s)\n"
        "      (tokenizeGo s (listNew 64)))))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/lexer.talma", tokenize_free_old, tokenize_stale_new),
    ], "cl-fault-stale")
    stale_log = SCRATCH / "cl-vg-stale.log"
    stale_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={stale_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    stale_text = stale_log.read_bytes() if stale_log.is_file() else b""
    require(stale_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", stale_text) is not None,
            "cl-fault-stale: Valgrind did not reject the mutant with invalid access")
    fault("cl-fault-stale")

    # Fire-on-fault: wrong decimal lexer value compiles, assembles, links, and
    # runs a fixture whose output/CLIF is rejected.
    wrong_old = "(iadd (imul acc 10) (isub b 48))"
    wrong_new = "(iadd (imul acc 10) (isub b 49))"
    mutant = fault_compiler_edits([
        ("lib/cmp/lexer.talma", wrong_old, wrong_new),
    ], "cl-fault-wrong-value")
    wrong_clif, wrong_bin = compile_fixture(
        "compiler-lifetime/lex_parse_positive.talma", "cl-fault-wrong-run",
        compiler=mutant,
    )
    assert wrong_bin is not None
    wrong_proc = run_command([str(wrong_bin)])
    require(wrong_proc.returncode != 0 or wrong_proc.stdout != expected_out
            or wrong_clif.read_bytes() != child_clif.read_bytes(),
            "cl-fault-wrong-value: mutant was accepted")
    fault("cl-fault-wrong-value")


_cle_parent_state = None


def cle_parent_state() -> dict:
    global _cle_parent_state
    if _cle_parent_state is not None:
        return _cle_parent_state
    table = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    require(len(table) >= 3, "emit-lifetime: ledger table has no parent row")
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table[2:]]
    matches = [i for i, row in enumerate(rows) if row[0] == "compiler-lifetime-emit"]
    require(len(matches) == 1, "emit-lifetime: ledger has no unique compiler-lifetime-emit row")
    index = matches[0]
    require(index >= 1, "emit-lifetime: ledger row has no parent tier row")
    parent_row = rows[index - 1]
    require(parent_row[0] == "compiler-lifetime",
            f"emit-lifetime: ledger parent is {parent_row[0]}, expected compiler-lifetime")
    parent_name = parent_row[0]
    resolved = run_command(["git", "rev-parse", "--verify", f"tier/{parent_name}^{{commit}}"], cwd=ROOT)
    require_ok(resolved, "emit-lifetime resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    parent_size = int(parent_row[2])
    parent_sha = parent_row[3]
    destination = SCRATCH / "cle-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads tests/fixtures/current | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "emit-lifetime materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "emit-lifetime: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == parent_size, "emit-lifetime: parent seed size mismatch")
    require(digest(parent_bytes) == parent_sha, "emit-lifetime: parent seed sha256 mismatch")
    parent_obj = SCRATCH / "cle-parent-compiler.o"
    parent_compiler = SCRATCH / "cle-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "emit-lifetime assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "emit-lifetime link parent compiler")
    _cle_parent_state = {
        "name": parent_name,
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "compiler": parent_compiler,
        "seed": parent_frozen,
        "driver": destination / "tests" / "fixtures" / "current" / "multi_compile_driver.talma",
    }
    return _cle_parent_state


def cle_build_driver(source: Path, compiler: Path, lib: Path, tag: str) -> tuple[Path, Path]:
    clif, _ = compile_source(
        source, f"cle-driver-clif-{tag}", compiler=compiler, lib=lib, link=False,
    )
    obj = SCRATCH / f"cle-driver-{tag}.o"
    binary = SCRATCH / f"cle-driver-{tag}"
    require_ok(run_command([str(ASM), str(clif), str(obj)]),
               f"emit-lifetime assemble driver {tag}")
    mark_src = fixture("current/multi_compile_mark.c")
    require_ok(run_command(["cc", "-o", str(binary), str(obj), str(mark_src), "-ldl"]),
               f"emit-lifetime link driver {tag}")
    return clif, binary


def cle_run_driver_cycles(driver_bin: Path, max_cycle: int, tag: str,
                          direct_bytes: bytes) -> tuple[int, int]:
    out_dir = SCRATCH / f"cle-cycles-{tag}-{max_cycle}"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    report = SCRATCH / f"cle-mc-report-{tag}-{max_cycle}"
    if report.exists():
        report.unlink()
    env = os.environ.copy()
    env["LD_PRELOAD"] = str(cl_interposer())
    env["TALMA_MC_MAX_CYCLE"] = str(max_cycle)
    env["TALMA_MC_DIR"] = str(out_dir)
    env["TALMA_MC_REPORT"] = str(report)
    proc = run_command([
        str(driver_bin), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(proc.returncode == 0, f"emit-lifetime mc {tag} max={max_cycle}: rc={proc.returncode}")
    cycles = cl_parse_cycles(report)
    require(sorted(cycles) == list(range(max_cycle + 1)),
            f"emit-lifetime mc {tag} max={max_cycle}: cycle rows {sorted(cycles)}")
    for cycle in range(max_cycle + 1):
        emitted = out_dir / f"cycle_{cycle}.clif"
        require(emitted.is_file() and emitted.read_bytes() == direct_bytes,
                f"emit-lifetime mc {tag} max={max_cycle}: cycle {cycle} output differs from direct compile")
        row = cycles[cycle]
        require(row["invalid_free"] == 0 and row["double_free"] == 0
                and row["live"] == row["malloc"] - row["free"],
                f"emit-lifetime mc {tag} max={max_cycle}: cycle {cycle} invalid counters {row}")
    growth_blocks = cycles[1]["live"] - cycles[0]["live"]
    growth_bytes = cycles[1]["live_requested_bytes"] - cycles[0]["live_requested_bytes"]
    return growth_blocks, growth_bytes


def suite_emit_lifetime() -> None:
    parent_state = cle_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]

    # Positive emitter fixture: parent/child CLIF byte equality and child run
    # output covering parameters, locals, blocks, branches/select, a self-tail
    # loop, calls, tuple fields, data directives, and externs.
    expected_out = b"emit lifetime ok\n"
    parent_clif, _ = compile_source(
        fixture("emit-lifetime/emit_positive.talma"), "cle-pos-parent",
        compiler=parent_compiler, lib=parent_lib, link=False,
    )
    child_clif, child_bin = compile_fixture(
        "emit-lifetime/emit_positive.talma", "cle-pos-child",
    )
    assert child_bin is not None
    require(parent_clif.read_bytes() == child_clif.read_bytes(),
            "emit-lifetime: parent/child positive fixture CLIF differ")
    run = run_command([str(child_bin)])
    require(run.returncode == 0 and run.stdout == expected_out,
            f"emit-lifetime: positive fixture output mismatch rc={run.returncode} out={run.stdout!r}")
    positive("cle-emitter-positive")

    # Error fixture: identical exit status and diagnostic text under parent
    # and child compilers.
    parent_err = compile_proc("emit-lifetime/emit_error.talma",
                              compiler=parent_compiler, lib=parent_lib)
    child_err = compile_proc("emit-lifetime/emit_error.talma")
    require(parent_err.returncode == 1 and child_err.returncode == 1,
            f"emit-lifetime: error fixture rc parent={parent_err.returncode} child={child_err.returncode}")
    require(parent_err.stderr == child_err.stderr,
            "emit-lifetime: parent/child error diagnostic differs")
    require(b":4:12:" in child_err.stderr and b"bare `-`" in child_err.stderr,
            f"emit-lifetime: error diagnostic missing position/text: {child_err.stderr[:120]!r}")
    require(not parent_err.stdout and not child_err.stdout,
            "emit-lifetime: error fixture emitted CLIF")
    positive("cle-emitter-error-parity")

    # Fixed-probe interposer arm: parent baseline 19,440 live blocks / 598,616
    # live bytes and child 12,880 / 388,696 (cw thread tuple subset reduction
    # 6,560 blocks / 209,920 bytes), output hash equal and strictly below.
    parent_probe, parent_totals = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "cle-probe-parent")
    child_probe, child_totals = cl_probe_run(COMPILER, "cle-probe-child")
    require(parent_probe.stdout == child_probe.stdout,
            "emit-lifetime: parent/child fixed-probe output differs")
    require(digest(child_probe.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            f"emit-lifetime: fixed-probe output hash changed: {digest(child_probe.stdout)}")
    require(parent_totals["live"] == 19440 and parent_totals["live_requested_bytes"] == 598616,
            f"emit-lifetime: parent fixed-probe baseline changed: {parent_totals}")
    require(child_totals["live"] == 8722 and child_totals["live_requested_bytes"] == 312704,
            f"emit-lifetime: child fixed-probe counts changed: {child_totals}")
    require(child_totals["live"] == child_totals["malloc"] - child_totals["free"],
            f"emit-lifetime: child fixed-probe malloc-free mismatch: {child_totals}")
    require(child_totals["invalid_free"] == 0 and child_totals["double_free"] == 0,
            f"emit-lifetime: child fixed-probe invalid/double free: {child_totals}")
    require(child_totals["live"] < parent_totals["live"]
            and child_totals["live_requested_bytes"] < parent_totals["live_requested_bytes"],
            "emit-lifetime: child fixed-probe heap did not drop below parent")
    positive("cle-fixed-probe-interposer")

    # Positive multi-compile arm: parent driver from parent-tier driver source
    # with parent compiler/lib; child driver from updated driver source with
    # child compiler/lib. One versus two cycles, direct-compile output parity,
    # per-cycle growth equal to recorded child value and strictly below parent.
    parent_driver_clif, parent_driver = cle_build_driver(
        parent_state["driver"], parent_compiler, parent_lib, "parent",
    )
    child_driver_clif, child_driver = cle_build_driver(
        fixture("current/multi_compile_driver.talma"), COMPILER, ROOT / "current" / "lib", "child",
    )
    direct_clif, _ = compile_fixture("current/k14_select_probe.talma", "cle-mc-direct", link=False)
    direct_bytes = direct_clif.read_bytes()
    growths: dict[str, list[tuple[int, int]]] = {"parent": [], "child": []}
    for max_cycle in (1, 2):
        growths["parent"].append(
            cle_run_driver_cycles(parent_driver, max_cycle, "parent", direct_bytes)
        )
        growths["child"].append(
            cle_run_driver_cycles(child_driver, max_cycle, "child", direct_bytes)
        )
    for side, expected_blocks, expected_bytes in (
        ("parent", 19439, 598584),
        ("child", 8721, 312672),
    ):
        require(growths[side][0] == growths[side][1],
                f"emit-lifetime: {side} one/two-cycle growth differs")
        require(growths[side][0] == (expected_blocks, expected_bytes),
                f"emit-lifetime: {side} per-cycle growth {growths[side][0]}")
    require(growths["child"][0][0] < growths["parent"][0][0]
            and growths["child"][0][1] < growths["parent"][0][1],
            "emit-lifetime: per-cycle growth not below parent")
    positive("cle-multi-compile")

    # Valgrind invalid-access arms with --leak-check=no (zero errors).
    valgrind = shutil.which("valgrind")
    require(valgrind is not None, "emit-lifetime: valgrind is required")
    probe_log = SCRATCH / "cle-vg-probe.log"
    probe_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={probe_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(probe_vg.returncode == 0, f"emit-lifetime valgrind probe: rc={probe_vg.returncode}")
    probe_log_text = probe_log.read_bytes() if probe_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in probe_log_text and b"Invalid " not in probe_log_text,
            "emit-lifetime valgrind probe: errors reported")
    positive("cle-valgrind-probe")

    vg_dir = SCRATCH / "cle-vg-cycles"
    if vg_dir.exists():
        shutil.rmtree(vg_dir)
    vg_dir.mkdir()
    driver_log = SCRATCH / "cle-vg-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(vg_dir)
    driver_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={driver_log}",
        str(child_driver), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(driver_vg.returncode == 0, f"emit-lifetime valgrind driver: rc={driver_vg.returncode}")
    driver_log_text = driver_log.read_bytes() if driver_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in driver_log_text and b"Invalid " not in driver_log_text,
            "emit-lifetime valgrind driver: invalid access reported")
    require(len(list(vg_dir.glob("cycle_*.clif"))) == 3,
            "emit-lifetime valgrind driver: cycle outputs missing")
    positive("cle-valgrind-driver2")

    # Fire-on-fault: removing the root cwRelease call leaks one 32-byte cw
    # state cell per compile; fixed-probe live rises by one block / 32 bytes.
    mutant = fault_compiler_edits([
        ("src/compiler.talma", "(cwRelease cwf)", "0"),
    ], "cle-fault-nofree-cw")
    _, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "cle-fault-nofree-cw")
    require(totals["live"] == 8723 and totals["live_requested_bytes"] == 312736,
            f"cle-fault-nofree-cw: mutant counts {totals}")
    fault("cle-fault-nofree-cw")

    # Fire-on-fault: reallocating a fresh 32-byte cell per cwWithBuf call
    # without freeing the old cell (parent allocation shape) raises fixed-probe
    # live by the cwWithBuf bucket (6,025 blocks / 192,800 bytes).
    withbuf_old = (
        "(defn cwWithBuf ((cw i64) (b i64)) i64\n"
        "  (let _ (storeI64 b (iadd cw 24))\n"
        "    cw))"
    )
    withbuf_new = (
        "(defn cwWithBuf ((cw i64) (b i64)) i64\n"
        "  (let nv (cwNv cw)\n"
        "    (let nb (cwNb cw)\n"
        "      (let conv (cwConv cw)\n"
        "        (let nxt (malloc 32)\n"
        "          (let _ (storeI64 nv nxt)\n"
        "            (let _ (storeI64 nb (iadd nxt 8))\n"
        "              (let _ (storeI64 conv (iadd nxt 16))\n"
        "                (let _ (storeI64 b (iadd nxt 24))\n"
        "                  nxt)))))))))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma", withbuf_old, withbuf_new),
    ], "cle-fault-realloc-withbuf")
    _, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "cle-fault-realloc-withbuf")
    require(totals["live"] == 8722 + 6025 and totals["live_requested_bytes"] == 312704 + 192800,
            f"cle-fault-realloc-withbuf: mutant counts {totals}")
    fault("cle-fault-realloc-withbuf")

    # Fire-on-fault: duplicated free inside cwRelease rejected by Valgrind with
    # invalid-free evidence.
    release_old = (
        "(defn cwRelease ((cw i64)) i64\n"
        "  (let _ (free cw)\n"
        "    0))"
    )
    release_double = (
        "(defn cwRelease ((cw i64)) i64\n"
        "  (let _ (free cw)\n"
        "    (let _ (free cw)\n"
        "      0)))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma", release_old, release_double),
    ], "cle-fault-double-free")
    double_log = SCRATCH / "cle-vg-double.log"
    double_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={double_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    double_text = double_log.read_bytes() if double_log.is_file() else b""
    require(double_proc.returncode != 0 and re.search(rb"Invalid free", double_text) is not None,
            "cle-fault-double-free: Valgrind did not reject the mutant with invalid free")
    fault("cle-fault-double-free")

    # Fire-on-fault: cw state cell freed before its last write rejected by
    # Valgrind with invalid write/read evidence.
    withbuf_stale = (
        "(defn cwWithBuf ((cw i64) (b i64)) i64\n"
        "  (let _ (free cw)\n"
        "    (let _ (storeI64 b (iadd cw 24))\n"
        "      cw)))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma", withbuf_old, withbuf_stale),
    ], "cle-fault-stale")
    stale_log = SCRATCH / "cle-vg-stale.log"
    stale_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={stale_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    stale_text = stale_log.read_bytes() if stale_log.is_file() else b""
    require(stale_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", stale_text) is not None,
            "cle-fault-stale: Valgrind did not reject the mutant with invalid access")
    fault("cle-fault-stale")

    # Fire-on-fault: wrong value-id counter stride emits wrong CLIF while the
    # mutant compiler still compiles, assembles, links, and runs the fixture.
    freshv_old = (
        "(defn cwFreshV ((cw i64)) i64\n"
        "  (let n (cwNv cw)\n"
        "    (let _ (storeI64 (iadd n 1) cw)\n"
        "      n)))"
    )
    freshv_new = (
        "(defn cwFreshV ((cw i64)) i64\n"
        "  (let n (cwNv cw)\n"
        "    (let _ (storeI64 (iadd n 2) cw)\n"
        "      n)))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma", freshv_old, freshv_new),
    ], "cle-fault-wrong-clif")
    wrong_clif, wrong_bin = compile_fixture(
        "emit-lifetime/emit_positive.talma", "cle-fault-wrong-run",
        compiler=mutant,
    )
    assert wrong_bin is not None
    wrong_proc = run_command([str(wrong_bin)])
    require(wrong_proc.returncode == 0 and wrong_proc.stdout == expected_out,
            "cle-fault-wrong-clif: mutant fixture did not assemble/run")
    require(wrong_clif.read_bytes() != child_clif.read_bytes(),
            "cle-fault-wrong-clif: mutant CLIF did not differ")
    fault("cle-fault-wrong-clif")


_cepl_parent_state = None


def cepl_parent_state() -> dict:
    global _cepl_parent_state
    if _cepl_parent_state is not None:
        return _cepl_parent_state
    table = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    require(len(table) >= 3, "emit-pair-lifetime: ledger table has no parent row")
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table[2:]]
    matches = [i for i, row in enumerate(rows) if row[0] == "compiler-lifetime-emit-pairs"]
    require(len(matches) == 1, "emit-pair-lifetime: ledger has no unique compiler-lifetime-emit-pairs row")
    index = matches[0]
    require(index >= 1, "emit-pair-lifetime: ledger row has no parent tier row")
    parent_row = rows[index - 1]
    require(parent_row[0] == "compiler-lifetime-emit",
            f"emit-pair-lifetime: ledger parent is {parent_row[0]}, expected compiler-lifetime-emit")
    parent_name = parent_row[0]
    resolved = run_command(["git", "rev-parse", "--verify", f"tier/{parent_name}^{{commit}}"], cwd=ROOT)
    require_ok(resolved, "emit-pair-lifetime resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    parent_size = int(parent_row[2])
    parent_sha = parent_row[3]
    destination = SCRATCH / "cepl-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads tests/fixtures/current | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "emit-pair-lifetime materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "emit-pair-lifetime: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == parent_size, "emit-pair-lifetime: parent seed size mismatch")
    require(digest(parent_bytes) == parent_sha, "emit-pair-lifetime: parent seed sha256 mismatch")
    parent_obj = SCRATCH / "cepl-parent-compiler.o"
    parent_compiler = SCRATCH / "cepl-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "emit-pair-lifetime assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "emit-pair-lifetime link parent compiler")
    _cepl_parent_state = {
        "name": parent_name,
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "compiler": parent_compiler,
        "seed": parent_frozen,
        "driver": destination / "tests" / "fixtures" / "current" / "multi_compile_driver.talma",
    }
    return _cepl_parent_state


def suite_emit_pair_lifetime() -> None:
    parent_state = cepl_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]

    # Positive emitter fixture covering writer/accumulator pair paths:
    # closures/captures, indirect calls, switch, self-tail loop, tuples,
    # branches/select, data directives, and externs.
    expected_out = b"emit pair ok\n"
    parent_clif, _ = compile_source(
        fixture("emit-lifetime/emit_pair_positive.talma"), "cepl-pos-parent",
        compiler=parent_compiler, lib=parent_lib, link=False,
    )
    child_clif, child_bin = compile_fixture(
        "emit-lifetime/emit_pair_positive.talma", "cepl-pos-child",
    )
    assert child_bin is not None
    require(parent_clif.read_bytes() == child_clif.read_bytes(),
            "emit-pair-lifetime: parent/child positive fixture CLIF differ")
    run = run_command([str(child_bin)])
    require(run.returncode == 0 and run.stdout == expected_out,
            f"emit-pair-lifetime: positive fixture output mismatch rc={run.returncode} out={run.stdout!r}")
    positive("cepl-emitter-positive")

    # Error diagnostic parity.
    parent_err = compile_proc("emit-lifetime/emit_error.talma",
                              compiler=parent_compiler, lib=parent_lib)
    child_err = compile_proc("emit-lifetime/emit_error.talma")
    require(parent_err.returncode == 1 and child_err.returncode == 1,
            f"emit-pair-lifetime: error fixture rc parent={parent_err.returncode} child={child_err.returncode}")
    require(parent_err.stderr == child_err.stderr,
            "emit-pair-lifetime: parent/child error diagnostic differs")
    require(b":4:12:" in child_err.stderr and b"bare `-`" in child_err.stderr,
            f"emit-pair-lifetime: error diagnostic missing position/text: {child_err.stderr[:120]!r}")
    require(not parent_err.stdout and not child_err.stdout,
            "emit-pair-lifetime: error fixture emitted CLIF")
    positive("cepl-emitter-error-parity")

    # Fixed-probe interposer arm: parent 12,880 / 388,696, child 11,187 /
    # 361,608 (pair subset reduction 1,693 / 27,088), output hash equal.
    parent_probe, parent_totals = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "cepl-probe-parent")
    child_probe, child_totals = cl_probe_run(COMPILER, "cepl-probe-child")
    require(parent_probe.stdout == child_probe.stdout,
            "emit-pair-lifetime: parent/child fixed-probe output differs")
    require(digest(child_probe.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            f"emit-pair-lifetime: fixed-probe output hash changed: {digest(child_probe.stdout)}")
    require(parent_totals["live"] == 12880 and parent_totals["live_requested_bytes"] == 388696,
            f"emit-pair-lifetime: parent fixed-probe baseline changed: {parent_totals}")
    require(child_totals["live"] == 8722 and child_totals["live_requested_bytes"] == 312704,
            f"emit-pair-lifetime: child fixed-probe counts changed: {child_totals}")
    require(child_totals["live"] == child_totals["malloc"] - child_totals["free"],
            f"emit-pair-lifetime: child fixed-probe malloc-free mismatch: {child_totals}")
    require(child_totals["invalid_free"] == 0 and child_totals["double_free"] == 0,
            f"emit-pair-lifetime: child fixed-probe invalid/double free: {child_totals}")
    require(child_totals["live"] < parent_totals["live"]
            and child_totals["live_requested_bytes"] < parent_totals["live_requested_bytes"],
            "emit-pair-lifetime: child fixed-probe heap did not drop below parent")
    require(parent_totals["live"] - child_totals["live"] == 4158
            and parent_totals["live_requested_bytes"] - child_totals["live_requested_bytes"] == 75992,
            "emit-pair-lifetime: fixed-probe pair reduction changed")
    positive("cepl-fixed-probe-interposer")

    # Positive multi-compile arm: parent driver from parent-tag driver source
    # with parent compiler/lib; child driver from current driver source with
    # child compiler/lib; one-versus-two-cycle output parity and growth.
    require(digest(parent_state["driver"].read_bytes()) ==
            "6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046",
            "emit-pair-lifetime: parent driver source hash changed")
    require(digest(fixture("current/multi_compile_driver.talma").read_bytes()) ==
            "6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046",
            "emit-pair-lifetime: child driver source hash changed")
    parent_driver_clif, parent_driver = cle_build_driver(
        parent_state["driver"], parent_compiler, parent_lib, "cepl-parent",
    )
    child_driver_clif, child_driver = cle_build_driver(
        fixture("current/multi_compile_driver.talma"), COMPILER, ROOT / "current" / "lib", "cepl-child",
    )
    direct_clif, _ = compile_fixture("current/k14_select_probe.talma", "cepl-mc-direct", link=False)
    direct_bytes = direct_clif.read_bytes()
    growths: dict[str, list[tuple[int, int]]] = {"parent": [], "child": []}
    for max_cycle in (1, 2):
        growths["parent"].append(
            cle_run_driver_cycles(parent_driver, max_cycle, "cepl-parent", direct_bytes)
        )
        growths["child"].append(
            cle_run_driver_cycles(child_driver, max_cycle, "cepl-child", direct_bytes)
        )
    for side, expected_blocks, expected_bytes in (
        ("parent", 12879, 388664),
        ("child", 8721, 312672),
    ):
        require(growths[side][0] == growths[side][1],
                f"emit-pair-lifetime: {side} one/two-cycle growth differs")
        require(growths[side][0] == (expected_blocks, expected_bytes),
                f"emit-pair-lifetime: {side} per-cycle growth {growths[side][0]}")
    require(growths["child"][0][0] < growths["parent"][0][0]
            and growths["child"][0][1] < growths["parent"][0][1],
            "emit-pair-lifetime: per-cycle growth not below parent")
    positive("cepl-multi-compile")

    # Valgrind invalid-access arms with --leak-check=no (zero errors).
    valgrind = shutil.which("valgrind")
    require(valgrind is not None, "emit-pair-lifetime: valgrind is required")
    probe_log = SCRATCH / "cepl-vg-probe.log"
    probe_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={probe_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(probe_vg.returncode == 0, f"emit-pair-lifetime valgrind probe: rc={probe_vg.returncode}")
    probe_log_text = probe_log.read_bytes() if probe_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in probe_log_text and b"Invalid " not in probe_log_text,
            "emit-pair-lifetime valgrind probe: errors reported")
    positive("cepl-valgrind-probe")

    vg_dir = SCRATCH / "cepl-vg-cycles"
    if vg_dir.exists():
        shutil.rmtree(vg_dir)
    vg_dir.mkdir()
    driver_log = SCRATCH / "cepl-vg-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(vg_dir)
    driver_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={driver_log}",
        str(child_driver), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(driver_vg.returncode == 0, f"emit-pair-lifetime valgrind driver: rc={driver_vg.returncode}")
    driver_log_text = driver_log.read_bytes() if driver_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in driver_log_text and b"Invalid " not in driver_log_text,
            "emit-pair-lifetime valgrind driver: invalid access reported")
    require(len(list(vg_dir.glob("cycle_*.clif"))) == 3,
            "emit-pair-lifetime valgrind driver: cycle outputs missing")
    positive("cepl-valgrind-driver2")

    # Fire-on-fault: reintroduce a dead 16-byte pair per cwFreshV call without
    # freeing it; fixed-probe live rises by the cwFreshV pair bucket
    # (422 blocks / 6,752 bytes).
    fresh_old = (
        "(defn cwFreshV ((cw i64)) i64\n"
        "  (let n (cwNv cw)\n"
        "    (let _ (storeI64 (iadd n 1) cw)\n"
        "      n)))"
    )
    fresh_leak = (
        "(defn cwFreshV ((cw i64)) i64\n"
        "  (let n (cwNv cw)\n"
        "    (let _ (storeI64 (iadd n 1) cw)\n"
        "      (let dead (tuple cw n)\n"
        "        (let _ (storeI64 cw dead)\n"
        "          n)))))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma", fresh_old, fresh_leak),
    ], "cepl-fault-nofree-cwFreshV")
    _, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "cepl-fault-nofree-cwFreshV")
    require(totals["live"] == 8722 + 422 and totals["live_requested_bytes"] == 312704 + 6752,
            f"cepl-fault-nofree-cwFreshV: mutant counts {totals}")
    fault("cepl-fault-nofree-cwFreshV")

    # Fire-on-fault: reintroduce a dead pair on each collectRefs leaf return
    # without freeing it; fixed-probe live rises by the collectRefs pair
    # bucket (248 blocks / 3,968 bytes).
    collect_edits = [
        ("lib/cmp/emit.talma",
         "    ((TLitInt _)        0)\n    ((TVar _ _)         0)",
         "    ((TLitInt _)        (let dead (tuple fns data) (let _ (storeI64 fns dead) 0)))\n"
         "    ((TVar _ _)         (let dead (tuple fns data) (let _ (storeI64 fns dead) 0)))"),
        ("lib/cmp/emit.talma",
         "    ((TAddrOf np nl)\n      (let _ (namerefAdd data owner np nl) 0))",
         "    ((TAddrOf np nl)\n      (let _ (namerefAdd data owner np nl)\n"
         "        (let dead (tuple fns data) (let _ (storeI64 fns dead) 0))))"),
        ("lib/cmp/emit.talma",
         "      (let _ (namerefAdd fns owner np nl)\n"
         "        (let _ (namerefAdd fns owner (addrOf clMallocName) 6)\n"
         "          0)))\n"
         "    ((TCallIndirect callee args n)",
         "      (let _ (namerefAdd fns owner np nl)\n"
         "        (let _ (namerefAdd fns owner (addrOf clMallocName) 6)\n"
         "          (let dead (tuple fns data) (let _ (storeI64 fns dead) 0)))))\n"
         "    ((TCallIndirect callee args n)"),
        ("lib/cmp/emit.talma",
         "      (let _ (namerefAdd fns owner np nl)\n"
         "        (let _ (namerefAdd fns owner (addrOf clMallocName) 6)\n"
         "          0)))\n"
         "    (_                  0)))",
         "      (let _ (namerefAdd fns owner np nl)\n"
         "        (let _ (namerefAdd fns owner (addrOf clMallocName) 6)\n"
         "          (let dead (tuple fns data) (let _ (storeI64 fns dead) 0)))))\n"
         "    (_                  (let dead (tuple fns data) (let _ (storeI64 fns dead) 0)))))"),
    ]
    mutant = fault_compiler_edits(collect_edits, "cepl-fault-nofree-collectRefs")
    _, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "cepl-fault-nofree-collectRefs")
    require(totals["live"] == 8722 + 248 and totals["live_requested_bytes"] == 312704 + 3968,
            f"cepl-fault-nofree-collectRefs: mutant counts {totals}")
    fault("cepl-fault-nofree-collectRefs")

    # Fire-on-fault: no new owned release site was added this tier; preserve
    # the existing cwRelease double-free and cwWithBuf freed-before-write arms
    # against the current child compiler.
    release_old = (
        "(defn cwRelease ((cw i64)) i64\n"
        "  (let _ (free cw)\n"
        "    0))"
    )
    release_double = (
        "(defn cwRelease ((cw i64)) i64\n"
        "  (let _ (free cw)\n"
        "    (let _ (free cw)\n"
        "      0)))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma", release_old, release_double),
    ], "cepl-fault-double-free")
    double_log = SCRATCH / "cepl-vg-double.log"
    double_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={double_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    double_text = double_log.read_bytes() if double_log.is_file() else b""
    require(double_proc.returncode != 0 and re.search(rb"Invalid free", double_text) is not None,
            "cepl-fault-double-free: Valgrind did not reject the mutant with invalid free")
    fault("cepl-fault-double-free")

    withbuf_old = (
        "(defn cwWithBuf ((cw i64) (b i64)) i64\n"
        "  (let _ (storeI64 b (iadd cw 24))\n"
        "    cw))"
    )
    withbuf_stale = (
        "(defn cwWithBuf ((cw i64) (b i64)) i64\n"
        "  (let _ (free cw)\n"
        "    (let _ (storeI64 b (iadd cw 24))\n"
        "      cw)))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma", withbuf_old, withbuf_stale),
    ], "cepl-fault-stale")
    stale_log = SCRATCH / "cepl-vg-stale.log"
    stale_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={stale_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    stale_text = stale_log.read_bytes() if stale_log.is_file() else b""
    require(stale_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", stale_text) is not None,
            "cepl-fault-stale: Valgrind did not reject the mutant with invalid access")
    fault("cepl-fault-stale")

    # Fire-on-fault: wrong value-id counter stride emits wrong CLIF while the
    # mutant compiler still compiles, assembles, links, and runs the fixture.
    stride_new = (
        "(defn cwFreshV ((cw i64)) i64\n"
        "  (let n (cwNv cw)\n"
        "    (let _ (storeI64 (iadd n 2) cw)\n"
        "      n)))"
    )
    mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma", fresh_old, stride_new),
    ], "cepl-fault-wrong-clif")
    wrong_clif, wrong_bin = compile_fixture(
        "emit-lifetime/emit_pair_positive.talma", "cepl-fault-wrong-run",
        compiler=mutant,
    )
    assert wrong_bin is not None
    wrong_proc = run_command([str(wrong_bin)])
    require(wrong_proc.returncode == 0 and wrong_proc.stdout == expected_out,
            "cepl-fault-wrong-clif: mutant fixture did not assemble/run")
    require(wrong_clif.read_bytes() != child_clif.read_bytes(),
            "cepl-fault-wrong-clif: mutant CLIF did not differ")
    fault("cepl-fault-wrong-clif")


_rs_parent_state = None


def rs_parent_state() -> dict:
    global _rs_parent_state
    if _rs_parent_state is not None:
        return _rs_parent_state
    table = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    require(len(table) >= 3, "raw-scratch-lifetime: ledger table has no parent row")
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table[2:]]
    matches = [i for i, row in enumerate(rows) if row[0] == "compiler-lifetime-raw-scratch"]
    require(len(matches) == 1, "raw-scratch-lifetime: ledger has no unique compiler-lifetime-raw-scratch row")
    index = matches[0]
    require(index >= 1, "raw-scratch-lifetime: ledger row has no parent tier row")
    parent_row = rows[index - 1]
    require(parent_row[0] == "compiler-lifetime-emit-pairs",
            f"raw-scratch-lifetime: ledger parent is {parent_row[0]}, expected compiler-lifetime-emit-pairs")
    parent_name = parent_row[0]
    resolved = run_command(["git", "rev-parse", "--verify", f"tier/{parent_name}^{{commit}}"], cwd=ROOT)
    require_ok(resolved, "raw-scratch-lifetime resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    parent_size = int(parent_row[2])
    parent_sha = parent_row[3]
    destination = SCRATCH / "rs-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads tests/fixtures/current | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "raw-scratch-lifetime materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "raw-scratch-lifetime: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == parent_size, "raw-scratch-lifetime: parent seed size mismatch")
    require(digest(parent_bytes) == parent_sha, "raw-scratch-lifetime: parent seed sha256 mismatch")
    parent_obj = SCRATCH / "rs-parent-compiler.o"
    parent_compiler = SCRATCH / "rs-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "raw-scratch-lifetime assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "raw-scratch-lifetime link parent compiler")
    _rs_parent_state = {
        "name": parent_name,
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "compiler": parent_compiler,
        "seed": parent_frozen,
        "driver": destination / "tests" / "fixtures" / "current" / "multi_compile_driver.talma",
    }
    return _rs_parent_state


def suite_raw_scratch_lifetime() -> None:
    require(digest(fixture("raw-scratch/interposer.c").read_bytes()) ==
            "b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764",
            "raw-scratch-lifetime: interposer fixture hash changed")
    parent_state = rs_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]

    # Positive fixture: parent/child CLIF byte equality and expected stdout.
    expected_out = b"raw-scratch ok\n"
    parent_clif, _ = compile_source(
        fixture("raw-scratch/positive.talma"), "rs-pos-parent",
        compiler=parent_compiler, lib=parent_lib, link=False,
    )
    child_clif, child_bin = compile_fixture("raw-scratch/positive.talma", "rs-pos-child")
    assert child_bin is not None
    require(parent_clif.read_bytes() == child_clif.read_bytes(),
            "raw-scratch-lifetime: parent/child positive fixture CLIF differ")
    run = run_command([str(child_bin)])
    require(run.returncode == 0 and run.stdout == expected_out,
            f"raw-scratch-lifetime: positive fixture output mismatch rc={run.returncode} out={run.stdout!r}")
    positive("rs-positive-fixture")

    # No-user-leaf fixture: parent/child CLIF byte equality and output.
    nol_parent, _ = compile_source(
        fixture("raw-scratch/no_leaf.talma"), "rs-noleaf-parent",
        compiler=parent_compiler, lib=parent_lib, link=False,
    )
    nol_child, nol_bin = compile_fixture("raw-scratch/no_leaf.talma", "rs-noleaf-child")
    assert nol_bin is not None
    require(nol_parent.read_bytes() == nol_child.read_bytes(),
            "raw-scratch-lifetime: parent/child no-leaf fixture CLIF differ")
    nol_run = run_command([str(nol_bin)])
    require(nol_run.returncode == 0 and nol_run.stdout == b"no leaf ok\n",
            f"raw-scratch-lifetime: no-leaf output mismatch rc={nol_run.returncode} out={nol_run.stdout!r}")
    positive("rs-no-leaf-fixture")

    # No-user-leaf interposer arm: exact parent/child counts on no_leaf.talma
    # (child 2,572 malloc / 230 free / 2,342 live / 178,544 requested /
    # 92,064 freed / 86,480 live requested / 164,728 peak; parent 3,010 /
    # 98 / 2,912 / 184,304 / 84,984 / 99,320 / 176,856). The child free count
    # includes the 2,064-byte leaf table released on the non-empty path.
    nol_parent_run, nol_parent_totals = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/raw-scratch/no_leaf.talma",
    ], "rs-noleaf-probe-parent")
    nol_child_run, nol_child_totals = cl_interposed_run([
        str(COMPILER), "-I", "current/lib", "tests/fixtures/raw-scratch/no_leaf.talma",
    ], "rs-noleaf-probe-child")
    require(nol_parent_run.stdout == nol_child_run.stdout,
            "raw-scratch-lifetime: no-leaf interposer CLIF output differs")
    require(nol_parent.read_bytes() == nol_child.read_bytes(),
            "raw-scratch-lifetime: no-leaf interposer CLIF differs")
    require(nol_parent_totals["malloc"] == 3010 and nol_parent_totals["free"] == 98
            and nol_parent_totals["live"] == 2912
            and nol_parent_totals["requested_bytes"] == 184304
            and nol_parent_totals["freed_requested_bytes"] == 84984
            and nol_parent_totals["live_requested_bytes"] == 99320
            and nol_parent_totals["peak_live_requested_bytes"] == 176856,
            f"raw-scratch-lifetime: no-leaf parent counts changed: {nol_parent_totals}")
    require(nol_child_totals["malloc"] == 2574 and nol_child_totals["free"] == 232
            and nol_child_totals["live"] == 2342
            and nol_child_totals["requested_bytes"] == 178704
            and nol_child_totals["freed_requested_bytes"] == 92224
            and nol_child_totals["live_requested_bytes"] == 86480
            and nol_child_totals["peak_live_requested_bytes"] == 164728,
            f"raw-scratch-lifetime: no-leaf child counts changed: {nol_child_totals}")
    require(nol_child_totals["live"] == nol_child_totals["malloc"] - nol_child_totals["free"],
            f"raw-scratch-lifetime: no-leaf malloc-free mismatch: {nol_child_totals}")
    require(nol_child_totals["invalid_free"] == 0 and nol_child_totals["double_free"] == 0,
            f"raw-scratch-lifetime: no-leaf invalid/double free: {nol_child_totals}")
    positive("rs-no-leaf-interposer")

    # Error diagnostic parity: ill-formed UTF-8 literal, missing match default,
    # malformed extern name, and duplicate defn name.
    for relative, needle in (
        ("raw-scratch/ill_formed_utf8.talma", b"ill-formed UTF-8"),
        ("raw-scratch/missing_default.talma", b"missing default"),
        ("raw-scratch/bad_extern.talma", b"malformed extern form"),
        ("raw-scratch/dup_defn.talma", b"duplicate local name"),
    ):
        p_err = compile_proc(relative, compiler=parent_compiler, lib=parent_lib)
        c_err = compile_proc(relative)
        require(p_err.returncode == 1 and c_err.returncode == 1,
                f"raw-scratch-lifetime error {relative}: rc parent={p_err.returncode} child={c_err.returncode}")
        require(p_err.stderr == c_err.stderr,
                f"raw-scratch-lifetime error {relative}: parent/child diagnostic differs")
        require(needle in c_err.stderr,
                f"raw-scratch-lifetime error {relative}: missing diagnostic {needle!r}: {c_err.stderr[:120]!r}")
        require(not p_err.stdout and not c_err.stdout,
                f"raw-scratch-lifetime error {relative}: rejected fixture emitted CLIF")
    positive("rs-error-diagnostic-parity")

    # Fixed-probe interposer arm: parent 11,187 / 361,608; child 9,096 /
    # 322,392 (live reduction 2,091 / 39,216 = four mechanisms 2,090 / 39,176
    # plus one dropped Program container 1 / 40).
    parent_probe, parent_totals = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "rs-probe-parent")
    child_probe, child_totals = cl_probe_run(COMPILER, "rs-probe-child")
    require(parent_probe.stdout == child_probe.stdout,
            "raw-scratch-lifetime: parent/child fixed-probe output differs")
    require(digest(child_probe.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            f"raw-scratch-lifetime: fixed-probe output hash changed: {digest(child_probe.stdout)}")
    require(parent_totals["live"] == 11187 and parent_totals["live_requested_bytes"] == 361608,
            f"raw-scratch-lifetime: parent fixed-probe baseline changed: {parent_totals}")
    require(child_totals["live"] == 8722 and child_totals["live_requested_bytes"] == 312704,
            f"raw-scratch-lifetime: child fixed-probe counts changed: {child_totals}")
    require(child_totals["live"] == child_totals["malloc"] - child_totals["free"],
            f"raw-scratch-lifetime: child fixed-probe malloc-free mismatch: {child_totals}")
    require(child_totals["invalid_free"] == 0 and child_totals["double_free"] == 0,
            f"raw-scratch-lifetime: child fixed-probe invalid/double free: {child_totals}")
    require(parent_totals["live"] - child_totals["live"] == 2465
            and parent_totals["live_requested_bytes"] - child_totals["live_requested_bytes"] == 48904,
            "raw-scratch-lifetime: fixed-probe reduction changed")
    positive("rs-fixed-probe-interposer")

    # Multi-compile N=6: parent driver source built with parent compiler/lib,
    # child driver source built with child compiler/lib; growth parent
    # 11,186 / 361,576 to child 8,721 / 312,672, output parity every cycle.
    require(digest(parent_state["driver"].read_bytes()) ==
            "6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046",
            "raw-scratch-lifetime: parent driver source hash changed")
    require(digest(fixture("current/multi_compile_driver.talma").read_bytes()) ==
            "6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046",
            "raw-scratch-lifetime: child driver source hash changed")
    parent_driver_clif, parent_driver = cle_build_driver(
        parent_state["driver"], parent_compiler, parent_lib, "rs-parent",
    )
    child_driver_clif, child_driver = cle_build_driver(
        fixture("current/multi_compile_driver.talma"), COMPILER, ROOT / "current" / "lib", "rs-child",
    )
    require(digest(parent_driver_clif.read_bytes()) ==
            "950c24162e852c8f58b746f6101627af6288e7bb6cc4cd28d977d855ce63505d",
            "raw-scratch-lifetime: parent driver CLIF changed")
    direct_clif, _ = compile_fixture("current/k14_select_probe.talma", "rs-mc-direct", link=False)
    direct_bytes = direct_clif.read_bytes()
    parent_growth = cle_run_driver_cycles(parent_driver, 6, "rs-parent", direct_bytes)
    child_growth = cle_run_driver_cycles(child_driver, 6, "rs-child", direct_bytes)
    require(parent_growth == (11186, 361576),
            f"raw-scratch-lifetime: parent per-cycle growth {parent_growth}")
    require(child_growth == (8721, 312672),
            f"raw-scratch-lifetime: child per-cycle growth {child_growth}")
    require(child_growth[0] < parent_growth[0] and child_growth[1] < parent_growth[1],
            "raw-scratch-lifetime: per-cycle growth not below parent")
    positive("rs-multi-compile-n6")

    # Valgrind invalid-access arms with --leak-check=no (zero errors).
    valgrind = shutil.which("valgrind")
    require(valgrind is not None, "raw-scratch-lifetime: valgrind is required")
    probe_log = SCRATCH / "rs-vg-probe.log"
    probe_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={probe_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(probe_vg.returncode == 0, f"raw-scratch-lifetime valgrind probe: rc={probe_vg.returncode}")
    probe_log_text = probe_log.read_bytes() if probe_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in probe_log_text and b"Invalid " not in probe_log_text,
            "raw-scratch-lifetime valgrind probe: errors reported")
    require(digest(probe_vg.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            "raw-scratch-lifetime valgrind probe: output differs")
    positive("rs-valgrind-probe")

    vg_dir = SCRATCH / "rs-vg-cycles"
    if vg_dir.exists():
        shutil.rmtree(vg_dir)
    vg_dir.mkdir()
    driver_log = SCRATCH / "rs-vg-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(vg_dir)
    driver_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={driver_log}",
        str(child_driver), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(driver_vg.returncode == 0, f"raw-scratch-lifetime valgrind driver: rc={driver_vg.returncode}")
    driver_log_text = driver_log.read_bytes() if driver_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in driver_log_text and b"Invalid " not in driver_log_text,
            "raw-scratch-lifetime valgrind driver: invalid access reported")
    require(len(list(vg_dir.glob("cycle_*.clif"))) == 3,
            "raw-scratch-lifetime valgrind driver: cycle outputs missing")
    positive("rs-valgrind-driver2")

    # Valgrind full-leak summaries: remaining follow-up retention and trap
    # exits are reported; no whole-compiler leak-cleanliness claim.
    full_probe_log = SCRATCH / "rs-vg-full-probe.log"
    full_probe = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={full_probe_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(full_probe.returncode == 0, f"raw-scratch-lifetime full leak probe: rc={full_probe.returncode}")
    full_probe_text = full_probe_log.read_bytes() if full_probe_log.is_file() else b""
    require(b"definitely lost:" in full_probe_text and b"indirectly lost:" in full_probe_text
            and b"Invalid " not in full_probe_text,
            "raw-scratch-lifetime full leak probe: summary/invalid access missing")
    require(digest(full_probe.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            "raw-scratch-lifetime full leak probe: output differs")
    full_dir = SCRATCH / "rs-vg-full-cycles"
    if full_dir.exists():
        shutil.rmtree(full_dir)
    full_dir.mkdir()
    full_driver_log = SCRATCH / "rs-vg-full-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(full_dir)
    full_driver = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={full_driver_log}",
        str(child_driver), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(full_driver.returncode == 0,
            f"raw-scratch-lifetime full leak driver: rc={full_driver.returncode}")
    full_driver_text = full_driver_log.read_bytes() if full_driver_log.is_file() else b""
    require(b"definitely lost:" in full_driver_text and b"indirectly lost:" in full_driver_text
            and b"Invalid " not in full_driver_text,
            "raw-scratch-lifetime full leak driver: summary/invalid access missing")
    require(len(list(full_dir.glob("cycle_*.clif"))) == 3,
            "raw-scratch-lifetime full leak driver: cycle outputs missing")
    positive("rs-valgrind-full-summaries")

    # Fire-on-fault: removed prelude state-cell free leaks one 32-byte cell.
    mutant = fault_compiler_edits([
        ("lib/cmp/prelude.talma",
         "                  (let flag (lslFlag st)\n"
         "                    (let _ (free st)\n"
         "                      (tuple out flag)))",
         "                  (let flag (lslFlag st)\n"
         "                    (let _ 0\n"
         "                      (tuple out flag)))"),
    ], "rs-fault-prelude-nofree")
    _, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "rs-fault-prelude-nofree")
    require(totals["live"] == 8722 + 1 and totals["live_requested_bytes"] == 312704 + 32,
            f"rs-fault-prelude-nofree: mutant counts {totals}")
    fault("rs-fault-prelude-nofree")

    # Fire-on-fault: duplicated prelude state-cell free rejected by Valgrind.
    mutant = fault_compiler_edits([
        ("lib/cmp/prelude.talma",
         "                    (let _ (free st)\n"
         "                      (tuple out flag)))",
         "                    (let _ (let _ (free st) (free st))\n"
         "                      (tuple out flag)))"),
    ], "rs-fault-prelude-double")
    double_log = SCRATCH / "rs-vg-prelude-double.log"
    double_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={double_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    double_text = double_log.read_bytes() if double_log.is_file() else b""
    require(double_proc.returncode != 0 and re.search(rb"Invalid free", double_text) is not None,
            "rs-fault-prelude-double: Valgrind did not reject invalid free")
    fault("rs-fault-prelude-double")

    # Fire-on-fault: prelude state cell freed before output/flag reads.
    mutant = fault_compiler_edits([
        ("lib/cmp/prelude.talma",
         "              (let _ (lowerStringLitsGo forms 0 (listLen forms) st)\n"
         "                (let out (lslOut st)\n"
         "                  (let flag (lslFlag st)\n"
         "                    (let _ (free st)\n"
         "                      (tuple out flag))))))))))))",
         "              (let _ (lowerStringLitsGo forms 0 (listLen forms) st)\n"
         "                (let _ (free st)\n"
         "                  (let out (lslOut st)\n"
         "                    (let flag (lslFlag st)\n"
         "                      (tuple out flag))))))))))))"),
    ], "rs-fault-prelude-stale")
    stale_log = SCRATCH / "rs-vg-prelude-stale.log"
    stale_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={stale_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    stale_text = stale_log.read_bytes() if stale_log.is_file() else b""
    require(stale_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", stale_text) is not None,
            "rs-fault-prelude-stale: Valgrind did not reject invalid access")
    fault("rs-fault-prelude-stale")

    # Fire-on-fault: wrong literal counter stride compiles, assembles, links,
    # runs the positive fixture, and emits differing CLIF.
    mutant = fault_compiler_edits([
        ("lib/cmp/prelude.talma",
         "                (if (icmpEq (dataKnown tbl np nl) 0)\n"
         "                    (let _ (storeI64 (iadd k 1) (iadd st 16))\n"
         "                      b2)",
         "                (if (icmpEq (dataKnown tbl np nl) 0)\n"
         "                    (let _ (storeI64 (iadd k 2) (iadd st 16))\n"
         "                      b2)"),
    ], "rs-fault-wrong-counter")
    wrong_clif, wrong_bin = compile_fixture(
        "raw-scratch/positive.talma", "rs-fault-wrong-counter-run", compiler=mutant,
    )
    assert wrong_bin is not None
    wrong_proc = run_command([str(wrong_bin)])
    require(wrong_proc.returncode == 0 and wrong_proc.stdout == expected_out,
            "rs-fault-wrong-counter: mutant fixture did not assemble/run")
    require(wrong_clif.read_bytes() != child_clif.read_bytes(),
            "rs-fault-wrong-counter: mutant CLIF did not differ")
    fault("rs-fault-wrong-counter")

    # Fire-on-fault: removed rc scratch-cell free leaks one 16-byte cell.
    mutant = fault_compiler_edits([
        ("lib/cmp/rc.talma",
         "                            (let _ (free activeCell)\n"
         "                              (program fns data newDefns))",
         "                            (let _ 0\n"
         "                              (program fns data newDefns))"),
    ], "rs-fault-rc-nofree")
    _, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "rs-fault-rc-nofree")
    require(totals["live"] == 8722 + 1 and totals["live_requested_bytes"] == 312704 + 16,
            f"rs-fault-rc-nofree: mutant counts {totals}")
    fault("rs-fault-rc-nofree")

    # Fire-on-fault: duplicated rc scratch-cell free rejected by Valgrind.
    mutant = fault_compiler_edits([
        ("lib/cmp/rc.talma",
         "                            (let _ (free activeCell)\n"
         "                              (program fns data newDefns))",
         "                            (let _ (let _ (free activeCell) (free activeCell))\n"
         "                              (program fns data newDefns))"),
    ], "rs-fault-rc-double")
    double_log = SCRATCH / "rs-vg-rc-double.log"
    double_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={double_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    double_text = double_log.read_bytes() if double_log.is_file() else b""
    require(double_proc.returncode != 0 and re.search(rb"Invalid free", double_text) is not None,
            "rs-fault-rc-double: Valgrind did not reject invalid free")
    fault("rs-fault-rc-double")

    # Fire-on-fault: stale rc output-slot read (call result type left as the
    # last argument type) compiles, assembles, links, runs, CLIF differs.
    mutant = fault_compiler_edits([
        ("lib/cmp/rc.talma",
         "                (let wrapped (wrapLitCall (tCall np nl newArgs n) newArgs n 1\n"
         "                                           escMask aliasMask aliasMode argTys\n"
         "                                           owner)\n"
         "                  (let _ (storeI64 retTy (iadd scratch 8))\n"
         "                    wrapped))))))))))",
         "                (let wrapped (wrapLitCall (tCall np nl newArgs n) newArgs n 1\n"
         "                                           escMask aliasMask aliasMode argTys\n"
         "                                           owner)\n"
         "                  (let _ (storeI64 (loadI64 (iadd scratch 8)) (iadd scratch 8))\n"
         "                    wrapped))))))))))"),
    ], "rs-fault-rc-stale")
    wrong_clif, wrong_bin = compile_fixture(
        "raw-scratch/positive.talma", "rs-fault-rc-stale-run", compiler=mutant,
    )
    assert wrong_bin is not None
    wrong_proc = run_command([str(wrong_bin)])
    require(wrong_proc.returncode == 0 and wrong_proc.stdout == expected_out,
            "rs-fault-rc-stale: mutant fixture did not assemble/run")
    require(wrong_clif.read_bytes() != child_clif.read_bytes(),
            "rs-fault-rc-stale: mutant CLIF did not differ")
    fault("rs-fault-rc-stale")

    # Fire-on-fault: removed unroll leaf-table frees leak one 4,112-byte table.
    mutant = fault_compiler_edits([
        ("lib/cmp/unroll.talma",
         "            (let _ (free tbl)\n"
         "              prog)",
         "            (let _ 0\n"
         "              prog)"),
        ("lib/cmp/unroll.talma",
         "                (let _ (free tbl)\n"
         "                  result)",
         "                (let _ 0\n"
         "                  result)"),
    ], "rs-fault-unroll-nofree")
    _, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "rs-fault-unroll-nofree")
    require(totals["live"] == 8722 + 1 and totals["live_requested_bytes"] == 312704 + 4112,
            f"rs-fault-unroll-nofree: mutant counts {totals}")
    fault("rs-fault-unroll-nofree")

    # Fire-on-fault: duplicated unroll leaf-table free rejected by Valgrind.
    mutant = fault_compiler_edits([
        ("lib/cmp/unroll.talma",
         "                (let _ (free tbl)\n"
         "                  result)",
         "                (let _ (let _ (free tbl) (free tbl))\n"
         "                  result)"),
    ], "rs-fault-unroll-double")
    double_log = SCRATCH / "rs-vg-unroll-double.log"
    double_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={double_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    double_text = double_log.read_bytes() if double_log.is_file() else b""
    require(double_proc.returncode != 0 and re.search(rb"Invalid free", double_text) is not None,
            "rs-fault-unroll-double: Valgrind did not reject invalid free")
    fault("rs-fault-unroll-double")

    # Fire-on-fault: leaf table freed before inlineDefns reads it.
    mutant = fault_compiler_edits([
        ("lib/cmp/unroll.talma",
         "            (let data (programData prog)\n"
         "              (let result (program fns data\n"
         "                (inlineDefns defns 0 (listLen defns) tbl fns data (listNew 16)))\n"
         "                (let _ (free tbl)\n"
         "                  result))))))))",
         "            (let data (programData prog)\n"
         "              (let _ (free tbl)\n"
         "              (let result (program fns data\n"
         "                (inlineDefns defns 0 (listLen defns) tbl fns data (listNew 16)))\n"
         "                (let _ 0\n"
         "                  result)))))))))"),
    ], "rs-fault-unroll-stale")
    stale_log = SCRATCH / "rs-vg-unroll-stale.log"
    stale_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={stale_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    stale_text = stale_log.read_bytes() if stale_log.is_file() else b""
    require(stale_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", stale_text) is not None,
            "rs-fault-unroll-stale: Valgrind did not reject invalid access")
    fault("rs-fault-unroll-stale")

    # Isolated empty-path leaf-table arms on no_leaf.talma. The unmodified
    # no_leaf compile takes the non-empty path because the injected rc prelude
    # supplies an eligible leaf defn (talmaRcDebug), so an empty-only free
    # removal on the unmodified compiler has zero delta; a bounded predicate
    # mutant forces the empty branch to exercise the empty-path free site.
    empty_pred_old = "(if (icmpEq (loadI64 (iadd tbl 8)) 0)"
    empty_pred_new = "(if (icmpEq 0 0)"
    empty_free_old = "            (let _ (free tbl)\n              prog)"
    empty_free_removed = "            (let _ 0\n              prog)"
    empty_free_double = "            (let _ (let _ (free tbl) (free tbl))\n              prog)"
    empty_ctrl = fault_compiler_edits([
        ("lib/cmp/unroll.talma", empty_pred_old, empty_pred_new),
    ], "rs-empty-ctrl")
    _, empty_ctrl_totals = cl_interposed_run([
        str(empty_ctrl), "-I", "current/lib", "tests/fixtures/raw-scratch/no_leaf.talma",
    ], "rs-empty-ctrl")
    require(empty_ctrl_totals["live"] == 2312
            and empty_ctrl_totals["live_requested_bytes"] == 84944,
            f"rs-empty-ctrl: control counts changed: {empty_ctrl_totals}")

    # Fire-on-fault: removing only the empty-path free leaks the leaf-table
    # block (1 block / 2,064 bytes on no_leaf.talma).
    mutant = fault_compiler_edits([
        ("lib/cmp/unroll.talma", empty_pred_old, empty_pred_new),
        ("lib/cmp/unroll.talma", empty_free_old, empty_free_removed),
    ], "rs-fault-unroll-empty-nofree")
    _, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/raw-scratch/no_leaf.talma",
    ], "rs-fault-unroll-empty-nofree")
    require(totals["live"] == 2313 and totals["live_requested_bytes"] == 87008
            and totals["live"] - empty_ctrl_totals["live"] == 1
            and totals["live_requested_bytes"] - empty_ctrl_totals["live_requested_bytes"] == 2064,
            f"rs-fault-unroll-empty-nofree: mutant counts {totals}")
    fault("rs-fault-unroll-empty-nofree")

    # Fire-on-fault: duplicated empty-path free rejected by Valgrind with
    # Invalid free on no_leaf.talma.
    mutant = fault_compiler_edits([
        ("lib/cmp/unroll.talma", empty_pred_old, empty_pred_new),
        ("lib/cmp/unroll.talma", empty_free_old, empty_free_double),
    ], "rs-fault-unroll-empty-double")
    empty_double_log = SCRATCH / "rs-vg-unroll-empty-double.log"
    empty_double_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99",
        f"--log-file={empty_double_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/raw-scratch/no_leaf.talma",
    ], cwd=ROOT)
    empty_double_text = (empty_double_log.read_bytes()
                         if empty_double_log.is_file() else b"")
    require(empty_double_proc.returncode != 0
            and re.search(rb"Invalid free", empty_double_text) is not None,
            "rs-fault-unroll-empty-double: Valgrind did not reject invalid free")
    fault("rs-fault-unroll-empty-double")

    # Fire-on-fault: dropping elab match cases compiles, assembles, links,
    # runs, and fails the fixture expectation/CLIF parity.
    mutant = fault_compiler_edits([
        ("lib/cmp/elab.talma",
         "                    (let _ (listPush cases cell)\n"
         "                      (elabMatchArms items n (iadd i 1) sc fns data vt\n"
         "                                     curConv tail tnp tnl newTnp newTnl cases owner)",
         "                    (let _ 0\n"
         "                      (elabMatchArms items n (iadd i 1) sc fns data vt\n"
         "                                     curConv tail tnp tnl newTnp newTnl cases owner)"),
    ], "rs-fault-elab-case")
    wrong_clif, wrong_bin = compile_fixture(
        "raw-scratch/positive.talma", "rs-fault-elab-case-run", compiler=mutant,
    )
    assert wrong_bin is not None
    wrong_proc = run_command([str(wrong_bin)])
    require(wrong_proc.returncode != 0 or wrong_proc.stdout != expected_out
            or wrong_clif.read_bytes() != child_clif.read_bytes(),
            "rs-fault-elab-case: mutant was accepted")
    fault("rs-fault-elab-case")


_lp_parent_state = None


def lp_parent_state() -> dict:
    global _lp_parent_state
    if _lp_parent_state is not None:
        return _lp_parent_state
    table = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    require(len(table) >= 3, "loader-pair-lifetime: ledger table has no parent row")
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table[2:]]
    matches = [i for i, row in enumerate(rows) if row[0] == "compiler-lifetime-loader-pairs"]
    require(len(matches) == 1,
            "loader-pair-lifetime: ledger has no unique compiler-lifetime-loader-pairs row")
    index = matches[0]
    row = rows[index]
    require(row[2] == "2504144" and row[3] ==
            "92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6",
            f"loader-pair-lifetime: loader-pair ledger row changed: {row[2:4]}")
    elab_matches = [i for i, row in enumerate(rows)
                    if row[0] == "compiler-lifetime-elab-structures"]
    require(len(elab_matches) == 1,
            "loader-pair-lifetime: ledger has no unique elab-structures row")
    elab_row = rows[elab_matches[0]]
    require(elab_row[2] == "2515482" and elab_row[3] ==
            "70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec",
            f"loader-pair-lifetime: elab-structures ledger row changed: {elab_row[0:4]}")
    seed_bytes = (ROOT / "current" / "frozen.clif").read_bytes()
    require(len(seed_bytes) == 2699315 and digest(seed_bytes) ==
            "50f4e7615c59d3e481b10039a923104cf8b23fd1412c77d88ebea075d0d09114",
            "loader-pair-lifetime: current seed mismatch")
    require(index >= 1, "loader-pair-lifetime: ledger row has no parent tier row")
    parent_row = rows[index - 1]
    require(parent_row[0] == "compiler-lifetime-raw-scratch",
            f"loader-pair-lifetime: ledger parent is {parent_row[0]}, expected compiler-lifetime-raw-scratch")
    parent_name = parent_row[0]
    resolved = run_command(["git", "rev-parse", "--verify", f"tier/{parent_name}^{{commit}}"], cwd=ROOT)
    require_ok(resolved, "loader-pair-lifetime resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    parent_size = int(parent_row[2])
    parent_sha = parent_row[3]
    destination = SCRATCH / "lp-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads tests/fixtures/current | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "loader-pair-lifetime materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "loader-pair-lifetime: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == parent_size, "loader-pair-lifetime: parent seed size mismatch")
    require(digest(parent_bytes) == parent_sha, "loader-pair-lifetime: parent seed sha256 mismatch")
    parent_obj = SCRATCH / "lp-parent-compiler.o"
    parent_compiler = SCRATCH / "lp-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "loader-pair-lifetime assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "loader-pair-lifetime link parent compiler")
    _lp_parent_state = {
        "name": parent_name,
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "compiler": parent_compiler,
        "seed": parent_frozen,
        "driver": destination / "tests" / "fixtures" / "current" / "multi_compile_driver.talma",
    }
    return _lp_parent_state


def lp_valgrind_loss_totals(text: bytes, label: str) -> tuple[int, int]:
    def grab(kind: bytes) -> tuple[int, int]:
        match = re.search(kind + rb" lost: ([\d,]+) bytes in ([\d,]+) blocks", text)
        require(match is not None,
                f"loader-pair-lifetime {label}: missing {kind!r} summary")
        return (int(match.group(1).replace(b",", b"")),
                int(match.group(2).replace(b",", b"")))
    definite_bytes, definite_blocks = grab(b"definitely")
    indirect_bytes, indirect_blocks = grab(b"indirectly")
    return definite_bytes + indirect_bytes, definite_blocks + indirect_blocks


def suite_loader_pair_lifetime() -> None:
    require(digest(fixture("compiler-lifetime/interposer.c").read_bytes()) ==
            "b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764",
            "loader-pair-lifetime: interposer fixture hash changed")
    require(digest(fixture("current/multi_compile_driver.talma").read_bytes()) ==
            "6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046",
            "loader-pair-lifetime: driver source hash changed")
    require(digest((ROOT / "current" / "src" / "compiler.talma").read_bytes()) ==
            "88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2",
            "loader-pair-lifetime: compiler root source hash changed")
    require(digest((ROOT / "current" / "lib" / "cmp" / "loader.talma").read_bytes()) ==
            "298931c766f56591550d4665cf433a31f26f093d4dbe2b63a51055ec86e4195b",
            "loader-pair-lifetime: loader source hash changed")
    parent_state = lp_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]
    positive("lp-ledger-provenance")

    # Self-compile provenance: parent and child compilers on the same child
    # source both emit the current seed bytes.
    seed_bytes = (ROOT / "current" / "frozen.clif").read_bytes()
    parent_self = run_command([
        str(parent_compiler), "-I", "current/lib", "current/src/compiler.talma",
    ], cwd=ROOT)
    child_self = run_command([
        str(COMPILER), "-I", "current/lib", "current/src/compiler.talma",
    ], cwd=ROOT)
    require(parent_self.returncode == 0 and child_self.returncode == 0,
            f"loader-pair-lifetime: self-compile failed parent={parent_self.returncode} child={child_self.returncode}")
    require(parent_self.stdout == seed_bytes and child_self.stdout == seed_bytes,
            "loader-pair-lifetime: parent/child self-compile output differs from seed")
    positive("lp-self-compile-provenance")

    # Positive fixture: let bindings, function parameters, fn-rec,
    # match/switch binders, and a data type parameter.
    expected_out = b"loader pair ok\n"
    parent_clif, _ = compile_source(
        fixture("loader-pair/positive.talma"), "lp-pos-parent",
        compiler=parent_compiler, lib=parent_lib, link=False,
    )
    child_clif, child_bin = compile_fixture("loader-pair/positive.talma", "lp-pos-child")
    assert child_bin is not None
    require(parent_clif.read_bytes() == child_clif.read_bytes(),
            "loader-pair-lifetime: parent/child positive fixture CLIF differ")
    run = run_command([str(child_bin)])
    require(run.returncode == 0 and run.stdout == expected_out,
            f"loader-pair-lifetime: positive fixture output mismatch rc={run.returncode} out={run.stdout!r}")
    positive("lp-positive-fixture")

    # Positive interposer arm: the fixture exercises 27 module-rewrite env
    # pair cells, 54 scope cells, and stage 2 emit structures (parent 7,313 /
    # 245,384 to child 6,992 / 237,064).
    parent_pos_run, parent_pos_totals = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/loader-pair/positive.talma",
    ], "lp-pos-parent-interposed")
    child_pos_run, child_pos_totals = cl_interposed_run([
        str(COMPILER), "-I", "current/lib", "tests/fixtures/loader-pair/positive.talma",
    ], "lp-pos-child-interposed")
    require(parent_pos_run.stdout == child_clif.read_bytes()
            and child_pos_run.stdout == child_clif.read_bytes(),
            "loader-pair-lifetime: positive interposer CLIF output differs")
    require(parent_pos_totals["live"] == 7313
            and parent_pos_totals["live_requested_bytes"] == 245384,
            f"loader-pair-lifetime: positive parent counts changed: {parent_pos_totals}")
    require(child_pos_totals["malloc"] == 7620 and child_pos_totals["free"] == 639
            and child_pos_totals["live"] == 6981
            and child_pos_totals["requested_bytes"] == 365568
            and child_pos_totals["freed_requested_bytes"] == 128768
            and child_pos_totals["live_requested_bytes"] == 236800
            and child_pos_totals["peak_live_requested_bytes"] == 326456,
            f"loader-pair-lifetime: positive child counts changed: {child_pos_totals}")
    require(child_pos_totals["live"] == child_pos_totals["malloc"] - child_pos_totals["free"]
            and child_pos_totals["invalid_free"] == 0
            and child_pos_totals["double_free"] == 0,
            f"loader-pair-lifetime: positive child counters: {child_pos_totals}")
    require(parent_pos_totals["live"] - child_pos_totals["live"] == 332
            and parent_pos_totals["live_requested_bytes"] - child_pos_totals["live_requested_bytes"] == 8584,
            "loader-pair-lifetime: positive pair reduction changed")
    positive("lp-positive-interposer")

    # Error diagnostic parity.
    p_err = compile_proc("loader-pair/error.talma", compiler=parent_compiler, lib=parent_lib)
    c_err = compile_proc("loader-pair/error.talma")
    require(p_err.returncode == 1 and c_err.returncode == 1,
            f"loader-pair-lifetime error: rc parent={p_err.returncode} child={c_err.returncode}")
    require(p_err.stderr == c_err.stderr,
            "loader-pair-lifetime error: parent/child diagnostic differs")
    require(b"duplicate local name" in c_err.stderr,
            f"loader-pair-lifetime error: missing diagnostic: {c_err.stderr[:120]!r}")
    require(not p_err.stdout and not c_err.stdout,
            "loader-pair-lifetime error: rejected fixture emitted CLIF")
    positive("lp-error-diagnostic-parity")

    # Fixed-probe interposer arm: parent 9,096 / 322,392; child 8,722 /
    # 312,704 (52 pair cells / 832 bytes plus 247 stage 2 cells / 7,056
    # bytes plus 75 scope cells / 1,800 bytes removed; registries net zero).
    parent_probe, parent_totals = cl_probe_run(parent_compiler, "lp-probe-parent")
    child_probe, child_totals = cl_probe_run(COMPILER, "lp-probe-child")
    require(parent_probe.stdout == child_probe.stdout,
            "loader-pair-lifetime: parent/child fixed-probe output differs")
    require(digest(child_probe.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            f"loader-pair-lifetime: fixed-probe output hash changed: {digest(child_probe.stdout)}")
    require(parent_totals["live"] == 9096 and parent_totals["live_requested_bytes"] == 322392,
            f"loader-pair-lifetime: parent fixed-probe baseline changed: {parent_totals}")
    require(child_totals["live"] == 8722 and child_totals["live_requested_bytes"] == 312704,
            f"loader-pair-lifetime: child fixed-probe counts changed: {child_totals}")
    require(child_totals["malloc"] == 9498 and child_totals["free"] == 776
            and child_totals["requested_bytes"] == 485872
            and child_totals["freed_requested_bytes"] == 173168
            and child_totals["peak_live_requested_bytes"] == 427912,
            f"loader-pair-lifetime: child fixed-probe totals changed: {child_totals}")
    require(child_totals["live"] == child_totals["malloc"] - child_totals["free"],
            f"loader-pair-lifetime: child fixed-probe malloc-free mismatch: {child_totals}")
    require(child_totals["invalid_free"] == 0 and child_totals["double_free"] == 0,
            f"loader-pair-lifetime: child fixed-probe invalid/double free: {child_totals}")
    require(parent_totals["live"] - child_totals["live"] == 374
            and parent_totals["live_requested_bytes"] - child_totals["live_requested_bytes"] == 9688,
            "loader-pair-lifetime: fixed-probe pair reduction changed")
    positive("lp-fixed-probe-interposer")

    # Multi-compile N=6: parent driver built with parent compiler/lib and
    # child driver with child compiler/lib; per-cycle growth parent
    # 9,095 / 322,360 to child 8,721 / 312,672.
    require(digest(parent_state["driver"].read_bytes()) ==
            "6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046",
            "loader-pair-lifetime: parent driver source hash changed")
    parent_driver_clif, parent_driver = cle_build_driver(
        parent_state["driver"], parent_compiler, parent_lib, "lp-parent",
    )
    child_driver_clif, child_driver = cle_build_driver(
        fixture("current/multi_compile_driver.talma"), COMPILER, ROOT / "current" / "lib", "lp-child",
    )
    require(digest(parent_driver_clif.read_bytes()) ==
            "0625d0216d9f8730f23c367810a6363a6de667dabfb9f239382d105183784575",
            "loader-pair-lifetime: parent driver CLIF changed")
    require(child_driver_clif.stat().st_size == 2699574
            and digest(child_driver_clif.read_bytes()) ==
            "b48b5b5651cad52608dfed4a1700316f8b04696d679ac825432104029463fa27",
            "loader-pair-lifetime: child driver CLIF changed")
    direct_clif, _ = compile_fixture("current/k14_select_probe.talma", "lp-mc-direct", link=False)
    direct_bytes = direct_clif.read_bytes()
    parent_growth = cle_run_driver_cycles(parent_driver, 6, "lp-parent", direct_bytes)
    child_growth = cle_run_driver_cycles(child_driver, 6, "lp-child", direct_bytes)
    require(parent_growth == (9095, 322360),
            f"loader-pair-lifetime: parent per-cycle growth {parent_growth}")
    require(child_growth == (8721, 312672),
            f"loader-pair-lifetime: child per-cycle growth {child_growth}")
    require(child_growth[0] < parent_growth[0] and child_growth[1] < parent_growth[1],
            "loader-pair-lifetime: per-cycle growth not below parent")
    positive("lp-multi-compile-n6")

    # Valgrind invalid-access arms with --leak-check=no (zero errors).
    valgrind = shutil.which("valgrind")
    require(valgrind is not None, "loader-pair-lifetime: valgrind is required")
    probe_log = SCRATCH / "lp-vg-probe.log"
    probe_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={probe_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(probe_vg.returncode == 0, f"loader-pair-lifetime valgrind probe: rc={probe_vg.returncode}")
    probe_log_text = probe_log.read_bytes() if probe_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in probe_log_text and b"Invalid " not in probe_log_text,
            "loader-pair-lifetime valgrind probe: errors reported")
    require(digest(probe_vg.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            "loader-pair-lifetime valgrind probe: output differs")
    positive("lp-valgrind-probe")

    vg_dir = SCRATCH / "lp-vg-cycles"
    if vg_dir.exists():
        shutil.rmtree(vg_dir)
    vg_dir.mkdir()
    driver_log = SCRATCH / "lp-vg-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(vg_dir)
    driver_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={driver_log}",
        str(child_driver), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(driver_vg.returncode == 0, f"loader-pair-lifetime valgrind driver: rc={driver_vg.returncode}")
    driver_log_text = driver_log.read_bytes() if driver_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in driver_log_text and b"Invalid " not in driver_log_text,
            "loader-pair-lifetime valgrind driver: invalid access reported")
    vg_cycles = sorted(vg_dir.glob("cycle_*.clif"))
    require(len(vg_cycles) == 3
            and all(path.read_bytes() == direct_bytes for path in vg_cycles),
            "loader-pair-lifetime valgrind driver: cycle outputs missing or differing")
    positive("lp-valgrind-driver2")

    # Full-leak summaries: parent and child fixed probe plus child driver two
    # cycles; definite+indirect reduction must equal the measured probe live
    # delta (52 blocks / 832 bytes). No whole-compiler leak claim.
    parent_full_log = SCRATCH / "lp-vg-full-parent-probe.log"
    parent_full = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={parent_full_log}",
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(parent_full.returncode == 0,
            f"loader-pair-lifetime full parent probe: rc={parent_full.returncode}")
    child_full_log = SCRATCH / "lp-vg-full-child-probe.log"
    child_full = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={child_full_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(child_full.returncode == 0,
            f"loader-pair-lifetime full child probe: rc={child_full.returncode}")
    require(digest(parent_full.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
            and digest(child_full.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            "loader-pair-lifetime full probe: output differs")
    parent_full_text = parent_full_log.read_bytes() if parent_full_log.is_file() else b""
    child_full_text = child_full_log.read_bytes() if child_full_log.is_file() else b""
    require(b"definitely lost:" in parent_full_text and b"indirectly lost:" in parent_full_text
            and b"Invalid " not in parent_full_text,
            "loader-pair-lifetime full parent probe: summary/invalid access missing")
    require(b"definitely lost:" in child_full_text and b"indirectly lost:" in child_full_text
            and b"Invalid " not in child_full_text,
            "loader-pair-lifetime full child probe: summary/invalid access missing")
    parent_loss_bytes, parent_loss_blocks = lp_valgrind_loss_totals(parent_full_text, "parent probe")
    child_loss_bytes, child_loss_blocks = lp_valgrind_loss_totals(child_full_text, "child probe")
    require(parent_loss_bytes - child_loss_bytes == 9688
            and parent_loss_blocks - child_loss_blocks == 374,
            f"loader-pair-lifetime full probe reduction mismatch: {(parent_loss_bytes - child_loss_bytes, parent_loss_blocks - child_loss_blocks)}")
    full_dir = SCRATCH / "lp-vg-full-cycles"
    if full_dir.exists():
        shutil.rmtree(full_dir)
    full_dir.mkdir()
    full_driver_log = SCRATCH / "lp-vg-full-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(full_dir)
    full_driver = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={full_driver_log}",
        str(child_driver), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(full_driver.returncode == 0,
            f"loader-pair-lifetime full driver: rc={full_driver.returncode}")
    full_driver_text = full_driver_log.read_bytes() if full_driver_log.is_file() else b""
    require(b"definitely lost:" in full_driver_text and b"indirectly lost:" in full_driver_text
            and b"Invalid " not in full_driver_text,
            "loader-pair-lifetime full driver: summary/invalid access missing")
    full_cycles = sorted(full_dir.glob("cycle_*.clif"))
    require(len(full_cycles) == 3
            and all(path.read_bytes() == direct_bytes for path in full_cycles),
            "loader-pair-lifetime full driver: cycle outputs missing or differing")
    positive("lp-valgrind-full-summaries")

    free_old = (
        "(defn mlFreeEnvPairsGo ((lst i64) (i i64) (n i64)) i64\n"
        "  (if (icmpEq i n)\n"
        "      0\n"
        "      (let e (listGet lst i)\n"
        "        (let _ (free e)\n"
        "          (mlFreeEnvPairsGo lst (iadd i 1) n)))))"
    )
    free_nofree = (
        "(defn mlFreeEnvPairsGo ((lst i64) (i i64) (n i64)) i64\n"
        "  (if (icmpEq i n)\n"
        "      0\n"
        "      (let e (listGet lst i)\n"
        "        (let _ 0\n"
        "          (mlFreeEnvPairsGo lst (iadd i 1) n)))))"
    )
    free_double = (
        "(defn mlFreeEnvPairsGo ((lst i64) (i i64) (n i64)) i64\n"
        "  (if (icmpEq i n)\n"
        "      0\n"
        "      (let e (listGet lst i)\n"
        "        (let _ (let _ (free e) (free e))\n"
        "          (mlFreeEnvPairsGo lst (iadd i 1) n)))))"
    )
    pair_old = (
        "(defn mlEnvAddPair ((reg i64) (p i64) (l i64)) i64\n"
        "  (let pair (mlPair p l)\n"
        "    (let _ (listPush reg pair)\n"
        "      pair)))"
    )
    pair_stale = (
        "(defn mlEnvAddPair ((reg i64) (p i64) (l i64)) i64\n"
        "  (let pair (mlPair p l)\n"
        "    (let _ (listPush reg pair)\n"
        "      (let _ (free pair)\n"
        "        pair))))"
    )
    order_old = (
        "                    (let _ (mlCollectExternsAll ctx reg)\n"
        "                      (let forms2 (mlRewriteAllModules ctx reg)\n"
        "                        (let _ (mlFreeEnvPairsList reg)"
    )
    order_new = (
        "                    (let _ (mlCollectExternsAll ctx reg)\n"
        "                      (let _ (mlFreeEnvPairsList reg)\n"
        "                        (let forms2 (mlRewriteAllModules ctx reg)"
    )

    # Fire-on-fault: removed pair free leaks all 52 probe pair cells and
    # registry net live is zero; mutant compiles, assembles, links, runs.
    mutant = fault_compiler_edits([
        ("lib/cmp/loader.talma", free_old, free_nofree),
    ], "lp-fault-nofree")
    nofree_run, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "lp-fault-nofree")
    require(nofree_run.stdout == child_probe.stdout,
            "loader-pair-lifetime fault-nofree: output differs")
    require(totals["live"] == 8722 + 52
            and totals["live_requested_bytes"] == 312704 + 832
            and totals["invalid_free"] == 0 and totals["double_free"] == 0,
            f"lp-fault-nofree: mutant counts {totals}")
    fault("lp-fault-nofree")

    # Fire-on-fault: duplicated registry pair free rejected by Interposer
    # double_free and Valgrind Invalid free.
    mutant = fault_compiler_edits([
        ("lib/cmp/loader.talma", free_old, free_double),
    ], "lp-fault-double")
    _, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "lp-fault-double")
    require(totals["double_free"] == 52 and totals["live"] == 8722
            and totals["live_requested_bytes"] == 312704,
            f"lp-fault-double: mutant counts {totals}")
    double_log = SCRATCH / "lp-vg-double.log"
    double_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={double_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/loader-pair/positive.talma",
    ], cwd=ROOT)
    double_text = double_log.read_bytes() if double_log.is_file() else b""
    require(double_proc.returncode != 0 and re.search(rb"Invalid free", double_text) is not None,
            "lp-fault-double: Valgrind did not reject invalid free")
    fault("lp-fault-double")

    # Fire-on-fault: freeing each pair immediately after registration leaves
    # borrowed env handles stale; Valgrind rejects invalid reads.
    mutant = fault_compiler_edits([
        ("lib/cmp/loader.talma", pair_old, pair_stale),
    ], "lp-fault-stale")
    stale_log = SCRATCH / "lp-vg-stale.log"
    stale_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={stale_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/loader-pair/positive.talma",
    ], cwd=ROOT)
    stale_text = stale_log.read_bytes() if stale_log.is_file() else b""
    require(stale_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", stale_text) is not None,
            "lp-fault-stale: Valgrind did not reject invalid access")
    fault("lp-fault-stale")

    # Fire-on-fault: releasing the registry before module rewrite frees list
    # state/backing before the last env lookup; Valgrind rejects invalid access.
    mutant = fault_compiler_edits([
        ("lib/cmp/loader.talma", order_old, order_new),
    ], "lp-fault-order")
    order_log = SCRATCH / "lp-vg-order.log"
    order_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={order_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/loader-pair/positive.talma",
    ], cwd=ROOT)
    order_text = order_log.read_bytes() if order_log.is_file() else b""
    require(order_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", order_text) is not None,
            "lp-fault-order: Valgrind did not reject invalid access")
    fault("lp-fault-order")



_se_parent_state = None


def se_parent_state() -> dict:
    global _se_parent_state
    if _se_parent_state is not None:
        return _se_parent_state
    table = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    require(len(table) >= 3, "emit-structure-lifetime: ledger table has no rows")
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table[2:]]
    row_matches = [i for i, item in enumerate(rows) if item[0] == "compiler-lifetime-emit-structures"]
    require(len(row_matches) == 1, "emit-structure-lifetime: ledger has no unique emit-structures row")
    row_index = row_matches[0]
    row = rows[row_index]
    require(row[1] == "compiler-lifetime-loader-pairs"
            and row[2] == "2512989"
            and row[3] == "beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75"
            and row[4] == "current/lib/cmp/emit.talma",
            f"emit-structure-lifetime: ledger row changed: {row[:5]}")
    seed_bytes = (ROOT / "current" / "frozen.clif").read_bytes()
    require(len(seed_bytes) == 2699315 and digest(seed_bytes) ==
            "50f4e7615c59d3e481b10039a923104cf8b23fd1412c77d88ebea075d0d09114",
            "emit-structure-lifetime: current seed mismatch")
    matches = [i for i, item in enumerate(rows) if item[0] == "compiler-lifetime-loader-pairs"]
    require(len(matches) == 1, "emit-structure-lifetime: ledger has no unique parent row")
    index = matches[0]
    parent_row = rows[index]
    require(parent_row[2] == "2504144" and parent_row[3] ==
            "92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6",
            f"emit-structure-lifetime: parent ledger seed changed: {parent_row[2:4]}")
    require(index + 1 == row_index,
            "emit-structure-lifetime: parent row is not immediately before emit-structures row")
    resolved = run_command(["git", "rev-parse", "--verify",
                            "tier/compiler-lifetime-loader-pairs^{commit}"], cwd=ROOT)
    require_ok(resolved, "emit-structure-lifetime resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    require(parent_commit == "85ff5aa8891ace3e77955c0602673840c01e0769",
            f"emit-structure-lifetime: parent commit changed: {parent_commit}")
    destination = SCRATCH / "se-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads tests/fixtures/current | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "emit-structure-lifetime materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "emit-structure-lifetime: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == 2504144 and digest(parent_bytes) ==
            "92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6",
            "emit-structure-lifetime: parent seed mismatch")
    require(digest((destination / "current" / "lib" / "cmp" / "emit.talma").read_bytes()) ==
            "6d855fe71d3e97870d1114e2e6883f760f994617459aa55da7809815e09e1ef9",
            "emit-structure-lifetime: parent emit source changed")
    parent_obj = SCRATCH / "se-parent-compiler.o"
    parent_compiler = SCRATCH / "se-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "emit-structure-lifetime assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "emit-structure-lifetime link parent compiler")
    _se_parent_state = {
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "compiler": parent_compiler,
        "seed": parent_frozen,
        "driver": destination / "tests" / "fixtures" / "current" / "multi_compile_driver.talma",
    }
    return _se_parent_state


def se_site_live_symbols(binary: Path, report: Path) -> dict[str, tuple[int, int]]:
    nm = run_command(["nm", "-n", str(binary)], cwd=ROOT)
    require_ok(nm, "emit-structure-lifetime nm symbols")
    syms: list[tuple[int, str]] = []
    for line in nm.stdout.decode("utf-8", "replace").splitlines():
        parts = line.split()
        if len(parts) >= 3:
            try:
                addr = int(parts[0], 16)
            except ValueError:
                continue
            syms.append((addr, parts[2]))
    syms.sort()
    addrs = [addr for addr, _ in syms]

    def symbol_for(offset: int) -> str:
        pos = bisect.bisect_right(addrs, offset) - 1
        return syms[pos][1] if pos >= 0 else "?"

    sites: dict[str, list[int]] = {}
    for line in report.read_text(encoding="utf-8").splitlines():
        if not line.startswith("SITE_LIVE "):
            continue
        parts = line.split()
        offset = int(parts[1], 16)
        blocks = int(parts[2])
        size = int(parts[3])
        name = symbol_for(offset)
        if "$$cmp_2femit$$" not in name:
            continue
        entry = sites.setdefault(name, [0, 0])
        entry[0] += blocks
        entry[1] += size
    return {name: (vals[0], vals[1]) for name, vals in sites.items()}


def se_run_driver_cycles(driver_bin: Path, max_cycle: int, tag: str,
                         direct_bytes: bytes) -> dict[int, dict[str, int]]:
    out_dir = SCRATCH / f"se-cycles-{tag}-{max_cycle}"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    report = SCRATCH / f"se-mc-report-{tag}-{max_cycle}"
    if report.exists():
        report.unlink()
    env = os.environ.copy()
    env["LD_PRELOAD"] = str(cl_interposer())
    env["TALMA_MC_MAX_CYCLE"] = str(max_cycle)
    env["TALMA_MC_DIR"] = str(out_dir)
    env["TALMA_MC_REPORT"] = str(report)
    proc = run_command([
        str(driver_bin), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(proc.returncode == 0, f"emit-structure-lifetime mc {tag} max={max_cycle}: rc={proc.returncode}")
    cycles = cl_parse_cycles(report)
    require(sorted(cycles) == list(range(max_cycle + 1)),
            f"emit-structure-lifetime mc {tag} max={max_cycle}: cycle rows {sorted(cycles)}")
    for cycle in range(max_cycle + 1):
        emitted = out_dir / f"cycle_{cycle}.clif"
        require(emitted.is_file() and emitted.read_bytes() == direct_bytes,
                f"emit-structure-lifetime mc {tag} max={max_cycle}: cycle {cycle} output differs")
        row = cycles[cycle]
        require(row["invalid_free"] == 0 and row["double_free"] == 0
                and row["live"] == row["malloc"] - row["free"],
                f"emit-structure-lifetime mc {tag} max={max_cycle}: cycle {cycle} invalid counters {row}")
    return cycles


def suite_emit_structure_lifetime() -> None:
    require(digest(fixture("compiler-lifetime/interposer.c").read_bytes()) ==
            "b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764",
            "emit-structure-lifetime: interposer fixture hash changed")
    require(digest(fixture("current/multi_compile_driver.talma").read_bytes()) ==
            "6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046",
            "emit-structure-lifetime: driver source hash changed")
    require(digest((ROOT / "current" / "src" / "compiler.talma").read_bytes()) ==
            "88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2",
            "emit-structure-lifetime: compiler root source hash changed")
    require(digest((ROOT / "current" / "lib" / "cmp" / "loader.talma").read_bytes()) ==
            "298931c766f56591550d4665cf433a31f26f093d4dbe2b63a51055ec86e4195b",
            "emit-structure-lifetime: loader source hash changed")
    require(digest((ROOT / "current" / "lib" / "cmp" / "emit.talma").read_bytes()) ==
            "f31d842242489c1b1930b99d3a29c8b0996a2b1f8be4c51e4b1f8eba1fdedd70",
            "emit-structure-lifetime: child emit source hash changed")
    child_emit_text = (ROOT / "current" / "lib" / "cmp" / "emit.talma").read_text(encoding="utf-8")
    require("(export cwBuf cwMake cwRelease emitProgram emitTargetMarker)" in child_emit_text,
            "emit-structure-lifetime: public exports changed")
    parent_state = se_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]
    parent_emit_text = (parent_lib / "cmp" / "emit.talma").read_text(encoding="utf-8")
    require("(export cwBuf cwMake cwRelease emitProgram emitTargetMarker)" in parent_emit_text,
            "emit-structure-lifetime: parent public exports changed")
    positive("se-ledger-provenance")

    # Self-compile provenance: parent and child compilers on the same child
    # source both emit the current seed bytes.
    seed_bytes = (ROOT / "current" / "frozen.clif").read_bytes()
    parent_self = run_command([
        str(parent_compiler), "-I", "current/lib", "current/src/compiler.talma",
    ], cwd=ROOT)
    child_self = run_command([
        str(COMPILER), "-I", "current/lib", "current/src/compiler.talma",
    ], cwd=ROOT)
    require(parent_self.returncode == 0 and child_self.returncode == 0,
            f"emit-structure-lifetime: self-compile failed parent={parent_self.returncode} child={child_self.returncode}")
    require(parent_self.stdout == seed_bytes and child_self.stdout == seed_bytes,
            "emit-structure-lifetime: parent/child self-compile output differs from seed")
    positive("se-self-compile-provenance")

    # Positive fixture: nameref tuples, env/ctx extension and shadowing,
    # self-tail loop, transient arrays, closure capture, tiny lookup pairs
    # (FnType indirect call and let-bound callable alias), and jNumGo
    # range-check structural analysis tuples.
    expected_out = b"emit structure ok\n"
    parent_clif, _ = compile_source(
        fixture("emit-structure/positive.talma"), "se-pos-parent",
        compiler=parent_compiler, lib=parent_lib, link=False,
    )
    child_clif, child_bin = compile_fixture("emit-structure/positive.talma", "se-pos-child")
    assert child_bin is not None
    require(parent_clif.read_bytes() == child_clif.read_bytes(),
            "emit-structure-lifetime: parent/child positive fixture CLIF differ")
    run = run_command([str(child_bin)])
    require(run.returncode == 0 and run.stdout == expected_out,
            f"emit-structure-lifetime: positive fixture output mismatch rc={run.returncode} out={run.stdout!r}")
    positive("se-positive-fixture")

    # Positive interposer arm: exact exercised class counts on the fixture.
    parent_pos_run, parent_pos_totals = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/emit-structure/positive.talma",
    ], "se-pos-parent-interposed")
    child_pos_run, child_pos_totals = cl_interposed_run([
        str(COMPILER), "-I", "current/lib", "tests/fixtures/emit-structure/positive.talma",
    ], "se-pos-child-interposed")
    require(parent_pos_run.stdout == child_clif.read_bytes()
            and child_pos_run.stdout == child_clif.read_bytes(),
            "emit-structure-lifetime: positive interposer CLIF output differs")
    require(parent_pos_totals["live"] == 6122
            and parent_pos_totals["live_requested_bytes"] == 222776,
            f"emit-structure-lifetime: positive parent counts changed: {parent_pos_totals}")
    require(child_pos_totals["malloc"] == 6449 and child_pos_totals["free"] == 610
            and child_pos_totals["live"] == 5839
            and child_pos_totals["requested_bytes"] == 346840
            and child_pos_totals["freed_requested_bytes"] == 131824
            and child_pos_totals["live_requested_bytes"] == 215016
            and child_pos_totals["peak_live_requested_bytes"] == 304696,
            f"emit-structure-lifetime: positive child counts changed: {child_pos_totals}")
    require(child_pos_totals["invalid_free"] == 0 and child_pos_totals["double_free"] == 0
            and child_pos_totals["live"] == child_pos_totals["malloc"] - child_pos_totals["free"],
            f"emit-structure-lifetime: positive child counters: {child_pos_totals}")
    require(parent_pos_totals["live"] - child_pos_totals["live"] == 283
            and parent_pos_totals["live_requested_bytes"] - child_pos_totals["live_requested_bytes"] == 7760,
            "emit-structure-lifetime: positive structure reduction changed")
    expected_pos_classes = {
        "D$$cmp_2femit$$eenvExtend": (72, 2304),
        "D$$cmp_2femit$$emitCtx": (24, 2304),
        "D$$cmp_2femit$$nameref": (30, 480),
        "D$$cmp_2femit$$emitFunction": (42, 416),
        "D$$cmp_2femit$$emitCallArgs": (30, 312),
        "D$$cmp_2femit$$feenvExtend": (2, 80),
        "D$$cmp_2femit$$rangeCmpInfo": (2, 64),
        "D$$cmp_2femit$$emitValueList": (3, 56),
        "D$$cmp_2femit$$allocLoopVids": (2, 40),
        "D$$cmp_2femit$$emitSelfJumpArgs": (2, 40),
        "D$$cmp_2femit$$rangeCheckInfo": (1, 32),
        "D$$cmp_2femit$$emitTuple": (3, 24),
        "D$$cmp_2femit$$prependVidToList": (1, 16),
        "D$$cmp_2femit$$feenvLookup": (1, 16),
        "D$$cmp_2femit$$recoverIndirectCallSig": (1, 16),
        "D$$cmp_2femit$$feenvNameSig": (1, 16),
        "D$$cmp_2femit$$emitClosurePtr": (1, 8),
        "D$$cmp_2femit$$emitCaptureValueList": (1, 0),
    }
    require(se_site_live_symbols(parent_compiler, SCRATCH / "cl-report-se-pos-parent-interposed")
            == expected_pos_classes,
            "emit-structure-lifetime: positive parent class attribution changed")
    require(se_site_live_symbols(COMPILER, SCRATCH / "cl-report-se-pos-child-interposed") == {},
            "emit-structure-lifetime: positive child retains emit live cells")
    parent_pos_second, parent_pos_totals_2 = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/emit-structure/positive.talma",
    ], "se-pos-parent-interposed-2")
    child_pos_second, child_pos_totals_2 = cl_interposed_run([
        str(COMPILER), "-I", "current/lib", "tests/fixtures/emit-structure/positive.talma",
    ], "se-pos-child-interposed-2")
    require(parent_pos_second.stdout == parent_pos_run.stdout
            and child_pos_second.stdout == child_pos_run.stdout
            and parent_pos_totals_2 == parent_pos_totals
            and child_pos_totals_2 == child_pos_totals,
            "emit-structure-lifetime: positive two-run allocation/output mismatch")
    positive("se-positive-interposer")

    # Structural tuple consumers k49nMulOk and k44VecEligible must not leave
    # stage 2 structural tuples live; stage 6 graph-owned raw scratch symbols
    # on vec_c13_k300 remain recorded and are allowed.
    for relative, expected_live in (
        ("h2-num-inline/num_accum_positive.talma", {}),
        ("vector_fill/vec_c13_k300.talma", {
            "D$$cmp_2femit$$k44AccStepTerm": (1, 16),
            "D$$cmp_2femit$$k44AppendArg": (1, 32),
        }),
    ):
        safe_tag = relative.replace("/", "-")
        parent_struct_clif, _ = compile_source(
            fixture(relative), f"se-struct-parent-{safe_tag}",
            compiler=parent_compiler, lib=parent_lib, link=False,
        )
        child_struct_clif, _ = compile_source(
            fixture(relative), f"se-struct-child-{safe_tag}",
            compiler=COMPILER, lib=ROOT / "current" / "lib", link=False,
        )
        require(parent_struct_clif.read_bytes() == child_struct_clif.read_bytes(),
                f"emit-structure-lifetime: structural fixture CLIF differ: {relative}")
        struct_run, struct_totals = cl_interposed_run([
            str(COMPILER), "-I", "current/lib", str(fixture(relative)),
        ], f"se-struct-{safe_tag}")
        require(struct_run.returncode == 0
                and struct_totals["invalid_free"] == 0
                and struct_totals["double_free"] == 0,
                f"emit-structure-lifetime: structural fixture counters {relative}: {struct_totals}")
        sites = se_site_live_symbols(COMPILER, SCRATCH / f"cl-report-se-struct-{safe_tag}")
        require(sites == expected_live,
                f"emit-structure-lifetime: structural live emit sites changed for {relative}: {sites}")
    positive("se-structural-tuple-consumers")

    # Error diagnostic parity.
    p_err = compile_proc("emit-structure/error.talma", compiler=parent_compiler, lib=parent_lib)
    c_err = compile_proc("emit-structure/error.talma")
    require(p_err.returncode == 1 and c_err.returncode == 1,
            f"emit-structure-lifetime error: rc parent={p_err.returncode} child={c_err.returncode}")
    require(p_err.stderr == c_err.stderr,
            "emit-structure-lifetime error: parent/child diagnostic differs")
    require(b"duplicate local name" in c_err.stderr,
            f"emit-structure-lifetime error: missing diagnostic: {c_err.stderr[:120]!r}")
    require(not p_err.stdout and not c_err.stdout,
            "emit-structure-lifetime error: rejected fixture emitted CLIF")
    positive("se-error-diagnostic-parity")

    # Fixed-probe interposer arm: parent 9,044 / 321,560 to child 8,722 /
    # 312,704 (247 stage 2 cells / 7,056 bytes plus 75 stage 3 scope cells /
    # 1,800 bytes; requested delta =
    # 59 registry mallocs / 4,664 bytes (29 lists * 152 + one 256-byte growth
    # backing) plus 240 bytes from widening 30 emitCtx cells 96 -> 104, with
    # 59 registry frees, net live zero).
    parent_probe, parent_totals = cl_probe_run(parent_compiler, "se-probe-parent")
    child_probe, child_totals = cl_probe_run(COMPILER, "se-probe-child")
    require(parent_probe.stdout == child_probe.stdout,
            "emit-structure-lifetime: parent/child fixed-probe output differs")
    require(digest(child_probe.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            f"emit-structure-lifetime: fixed-probe output hash changed: {digest(child_probe.stdout)}")
    require(parent_totals["malloc"] == 9432 and parent_totals["free"] == 388
            and parent_totals["live"] == 9044
            and parent_totals["requested_bytes"] == 478864
            and parent_totals["freed_requested_bytes"] == 157304
            and parent_totals["live_requested_bytes"] == 321560
            and parent_totals["peak_live_requested_bytes"] == 436376,
            f"emit-structure-lifetime: parent fixed-probe baseline changed: {parent_totals}")
    require(child_totals["malloc"] == 9498 and child_totals["free"] == 776
            and child_totals["live"] == 8722
            and child_totals["requested_bytes"] == 485872
            and child_totals["freed_requested_bytes"] == 173168
            and child_totals["live_requested_bytes"] == 312704
            and child_totals["peak_live_requested_bytes"] == 427912,
            f"emit-structure-lifetime: child fixed-probe totals changed: {child_totals}")
    require(child_totals["live"] == child_totals["malloc"] - child_totals["free"]
            and child_totals["invalid_free"] == 0 and child_totals["double_free"] == 0,
            f"emit-structure-lifetime: child fixed-probe counters: {child_totals}")
    require(parent_totals["live"] - child_totals["live"] == 322
            and parent_totals["live_requested_bytes"] - child_totals["live_requested_bytes"] == 8856,
            "emit-structure-lifetime: fixed-probe structure reduction changed")
    expected_probe_classes = {
        "D$$cmp_2femit$$emitCtx": (30, 2880),
        "D$$cmp_2femit$$eenvExtend": (78, 2496),
        "D$$cmp_2femit$$nameref": (37, 592),
        "D$$cmp_2femit$$emitFunction": (58, 544),
        "D$$cmp_2femit$$emitCallArgs": (42, 496),
        "D$$cmp_2femit$$allocLoopVids": (1, 24),
        "D$$cmp_2femit$$emitSelfJumpArgs": (1, 24),
    }
    require(se_site_live_symbols(parent_compiler, SCRATCH / "cl-report-se-probe-parent")
            == expected_probe_classes,
            "emit-structure-lifetime: fixed-probe parent attribution changed")
    require(se_site_live_symbols(COMPILER, SCRATCH / "cl-report-se-probe-child") == {},
            "emit-structure-lifetime: fixed-probe child retains emit live cells")
    parent_probe_2, parent_totals_2 = cl_probe_run(parent_compiler, "se-probe-parent-2")
    child_probe_2, child_totals_2 = cl_probe_run(COMPILER, "se-probe-child-2")
    require(parent_probe_2.stdout == parent_probe.stdout
            and child_probe_2.stdout == child_probe.stdout
            and parent_totals_2 == parent_totals
            and child_totals_2 == child_totals,
            "emit-structure-lifetime: fixed-probe two-run allocation/output mismatch")
    positive("se-fixed-probe-interposer")

    # Multi-compile N=6: parent driver built with parent compiler/lib and child
    # driver with child compiler/lib; per-cycle growth parent 9,043 / 321,528
    # to child 8,721 / 312,672; every cycle output equals direct compile; peaks
    # and live counts rise so T-C3 stays not met.
    parent_driver_clif, parent_driver = cle_build_driver(
        parent_state["driver"], parent_compiler, parent_lib, "se-parent",
    )
    child_driver_clif, child_driver = cle_build_driver(
        fixture("current/multi_compile_driver.talma"), COMPILER, ROOT / "current" / "lib", "se-child",
    )
    require(parent_driver_clif.stat().st_size == 2504403
            and digest(parent_driver_clif.read_bytes()) ==
            "971b205daa4123ed0ae7bcc8226d97b1b433396bb38748063369c71f05a202b5",
            "emit-structure-lifetime: parent driver CLIF changed")
    require(child_driver_clif.stat().st_size == 2699574
            and digest(child_driver_clif.read_bytes()) ==
            "b48b5b5651cad52608dfed4a1700316f8b04696d679ac825432104029463fa27",
            "emit-structure-lifetime: child driver CLIF changed")
    direct_clif, _ = compile_fixture("current/k14_select_probe.talma", "se-mc-direct", link=False)
    direct_bytes = direct_clif.read_bytes()
    parent_cycles_1 = se_run_driver_cycles(parent_driver, 6, "se-parent", direct_bytes)
    parent_cycles_2 = se_run_driver_cycles(parent_driver, 6, "se-parent-2", direct_bytes)
    child_cycles_1 = se_run_driver_cycles(child_driver, 6, "se-child", direct_bytes)
    child_cycles_2 = se_run_driver_cycles(child_driver, 6, "se-child-2", direct_bytes)

    def se_cycle_signature(cycles: dict[int, dict[str, int]]) -> dict[int, dict[str, int]]:
        return {
            cycle: {key: value for key, value in row.items() if key != "peak_rss_kib"}
            for cycle, row in cycles.items()
        }

    require(se_cycle_signature(parent_cycles_1) == se_cycle_signature(parent_cycles_2)
            and se_cycle_signature(child_cycles_1) == se_cycle_signature(child_cycles_2),
            "emit-structure-lifetime: multi-compile two-run allocation mismatch")
    for side, cycles, expected in (
        ("parent", parent_cycles_1, (9043, 321528)),
        ("child", child_cycles_1, (8721, 312672)),
    ):
        growth_blocks = cycles[1]["live"] - cycles[0]["live"]
        growth_bytes = (cycles[1]["live_requested_bytes"]
                        - cycles[0]["live_requested_bytes"])
        require((growth_blocks, growth_bytes) == expected,
                f"emit-structure-lifetime: {side} per-cycle growth {(growth_blocks, growth_bytes)}")
    for cycle in range(1, 7):
        require(child_cycles_1[cycle]["live"] > child_cycles_1[cycle - 1]["live"]
                and (child_cycles_1[cycle]["live_requested_bytes"]
                     > child_cycles_1[cycle - 1]["live_requested_bytes"])
                and (child_cycles_1[cycle]["peak_requested_bytes"]
                     > child_cycles_1[cycle - 1]["peak_requested_bytes"]),
                f"emit-structure-lifetime: child growth/peak did not rise at cycle {cycle}")
    positive("se-multi-compile-n6")

    # Valgrind invalid-access arms with --leak-check=no (zero errors).
    valgrind = shutil.which("valgrind")
    require(valgrind is not None, "emit-structure-lifetime: valgrind is required")
    probe_log = SCRATCH / "se-vg-probe.log"
    probe_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={probe_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(probe_vg.returncode == 0, f"emit-structure-lifetime valgrind probe: rc={probe_vg.returncode}")
    probe_log_text = probe_log.read_bytes() if probe_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in probe_log_text and b"Invalid " not in probe_log_text,
            "emit-structure-lifetime valgrind probe: errors reported")
    require(digest(probe_vg.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            "emit-structure-lifetime valgrind probe: output differs")
    positive("se-valgrind-probe")

    vg_dir = SCRATCH / "se-vg-cycles"
    if vg_dir.exists():
        shutil.rmtree(vg_dir)
    vg_dir.mkdir()
    driver_log = SCRATCH / "se-vg-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(vg_dir)
    driver_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={driver_log}",
        str(child_driver), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(driver_vg.returncode == 0, f"emit-structure-lifetime valgrind driver: rc={driver_vg.returncode}")
    driver_log_text = driver_log.read_bytes() if driver_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in driver_log_text and b"Invalid " not in driver_log_text,
            "emit-structure-lifetime valgrind driver: invalid access reported")
    vg_cycles = sorted(vg_dir.glob("cycle_*.clif"))
    require(len(vg_cycles) == 3
            and all(path.read_bytes() == direct_bytes for path in vg_cycles),
            "emit-structure-lifetime valgrind driver: cycle outputs missing or differing")
    positive("se-valgrind-driver2")

    # Full-leak summaries: parent and child fixed probe plus child driver two
    # cycles; definite+indirect reduction must equal the measured probe live
    # delta (247 blocks / 7,056 bytes). No whole-compiler leak claim.
    parent_full_log = SCRATCH / "se-vg-full-parent-probe.log"
    parent_full = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={parent_full_log}",
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(parent_full.returncode == 0,
            f"emit-structure-lifetime full parent probe: rc={parent_full.returncode}")
    child_full_log = SCRATCH / "se-vg-full-child-probe.log"
    child_full = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={child_full_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(child_full.returncode == 0,
            f"emit-structure-lifetime full child probe: rc={child_full.returncode}")
    require(digest(parent_full.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
            and digest(child_full.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            "emit-structure-lifetime full probe: output differs")
    parent_full_text = parent_full_log.read_bytes() if parent_full_log.is_file() else b""
    child_full_text = child_full_log.read_bytes() if child_full_log.is_file() else b""
    require(b"definitely lost:" in parent_full_text and b"indirectly lost:" in parent_full_text
            and b"Invalid " not in parent_full_text,
            "emit-structure-lifetime full parent probe: summary/invalid access missing")
    require(b"definitely lost:" in child_full_text and b"indirectly lost:" in child_full_text
            and b"Invalid " not in child_full_text,
            "emit-structure-lifetime full child probe: summary/invalid access missing")
    parent_loss_bytes, parent_loss_blocks = lp_valgrind_loss_totals(parent_full_text, "parent probe")
    child_loss_bytes, child_loss_blocks = lp_valgrind_loss_totals(child_full_text, "child probe")
    require((parent_loss_bytes, parent_loss_blocks) == (321560, 9044)
            and (child_loss_bytes, child_loss_blocks) == (312704, 8722),
            f"emit-structure-lifetime full probe totals: parent={(parent_loss_bytes, parent_loss_blocks)} child={(child_loss_bytes, child_loss_blocks)}")
    require(parent_loss_bytes - child_loss_bytes == 8856
            and parent_loss_blocks - child_loss_blocks == 322,
            f"emit-structure-lifetime full probe reduction mismatch: {(parent_loss_bytes - child_loss_bytes, parent_loss_blocks - child_loss_blocks)}")
    full_dir = SCRATCH / "se-vg-full-cycles"
    if full_dir.exists():
        shutil.rmtree(full_dir)
    full_dir.mkdir()
    full_driver_log = SCRATCH / "se-vg-full-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(full_dir)
    full_driver = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={full_driver_log}",
        str(child_driver), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(full_driver.returncode == 0,
            f"emit-structure-lifetime full driver: rc={full_driver.returncode}")
    full_driver_text = full_driver_log.read_bytes() if full_driver_log.is_file() else b""
    require(b"definitely lost:" in full_driver_text and b"indirectly lost:" in full_driver_text
            and b"Invalid " not in full_driver_text,
            "emit-structure-lifetime full driver: summary/invalid access missing")
    driver_loss_bytes, driver_loss_blocks = lp_valgrind_loss_totals(full_driver_text, "driver")
    require((driver_loss_bytes, driver_loss_blocks) == (938016, 26163),
            f"emit-structure-lifetime full driver totals: {(driver_loss_bytes, driver_loss_blocks)}")
    full_cycles = sorted(full_dir.glob("cycle_*.clif"))
    require(len(full_cycles) == 3
            and all(path.read_bytes() == direct_bytes for path in full_cycles),
            "emit-structure-lifetime full driver: cycle outputs missing or differing")
    positive("se-valgrind-full-summaries")

    free_old = (
        "(defn emitFreeOwnedGo ((lst i64) (i i64) (n i64)) i64\n"
        "  (if (icmpEq i n)\n"
        "      0\n"
        "      (let e (listGet lst i)\n"
        "        (let _ (free e)\n"
        "          (emitFreeOwnedGo lst (iadd i 1) n)))))"
    )
    free_nofree = (
        "(defn emitFreeOwnedGo ((lst i64) (i i64) (n i64)) i64\n"
        "  (if (icmpEq i n)\n"
        "      0\n"
        "      (let e (listGet lst i)\n"
        "        (let _ 0\n"
        "          (emitFreeOwnedGo lst (iadd i 1) n)))))"
    )
    free_double = (
        "(defn emitFreeOwnedGo ((lst i64) (i i64) (n i64)) i64\n"
        "  (if (icmpEq i n)\n"
        "      0\n"
        "      (let e (listGet lst i)\n"
        "        (let _ (let _ (free e) (free e))\n"
        "          (emitFreeOwnedGo lst (iadd i 1) n)))))"
    )
    arg_old = (
        "    (let argBuf (let b (malloc 8) (let _ (storeI64 argSize b) (let _ (emitOwnerPush (ecOwner ctx) b) b)))\n"
        "    (let cw9 (cwWriteCallTail cw8 mallIdx argBuf 1)"
    )
    arg_stale = (
        "    (let argBuf (let b (malloc 8) (let _ (storeI64 argSize b) (let _ (emitOwnerPush (ecOwner ctx) b) (let _ (free b) b))))\n"
        "    (let cw9 (cwWriteCallTail cw8 mallIdx argBuf 1)"
    )
    order_old = "    (let cwd (cwWriteBlock0 cwc2 emitParams rawBuf m)"
    order_new = "    (let _ (emitFreeOwned owner)\n    (let cwd (cwWriteBlock0 cwc2 emitParams rawBuf m)"

    # Fire-on-fault: removed registry free leaks all 247 recorded probe cells.
    # New emitCtx cells are 104 bytes (13 fields, 96 -> 104), so the leaked
    # bytes are 7,056 + 30*8 = 7,296; blocks stay 247.
    mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma", free_old, free_nofree),
    ], "se-fault-nofree")
    nofree_run, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "se-fault-nofree")
    require(nofree_run.stdout == child_probe.stdout,
            "emit-structure-lifetime fault-nofree: output differs")
    require(totals["malloc"] == 9498 and totals["free"] == 529
            and totals["live"] == 8722 + 247
            and totals["requested_bytes"] == 485872
            and totals["freed_requested_bytes"] == 173168 - 7296
            and totals["live_requested_bytes"] == 312704 + 7296
            and totals["invalid_free"] == 0 and totals["double_free"] == 0,
            f"se-fault-nofree: mutant counts {totals}")
    fault("se-fault-nofree")

    # Fire-on-fault: duplicated registry free rejected by Interposer
    # double_free (247 cells) and Valgrind Invalid free.
    mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma", free_old, free_double),
    ], "se-fault-double")
    double_run, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "se-fault-double")
    require(double_run.stdout == child_probe.stdout,
            "emit-structure-lifetime fault-double: output differs")
    require(totals["double_free"] == 247 and totals["live"] == 8722
            and totals["live_requested_bytes"] == 312704,
            f"se-fault-double: mutant counts {totals}")
    double_log = SCRATCH / "se-vg-double.log"
    double_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={double_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/emit-structure/positive.talma",
    ], cwd=ROOT)
    double_text = double_log.read_bytes() if double_log.is_file() else b""
    require(double_proc.returncode != 0 and re.search(rb"Invalid free", double_text) is not None,
            "se-fault-double: Valgrind did not reject invalid free")
    fault("se-fault-double")

    # Fire-on-fault: freeing the emitTuple argBuf immediately after recording
    # leaves the arg vid read stale in cwWriteCallTail; Valgrind rejects it.
    mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma", arg_old, arg_stale),
    ], "se-fault-stale")
    stale_log = SCRATCH / "se-vg-stale.log"
    stale_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={stale_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/emit-structure/positive.talma",
    ], cwd=ROOT)
    stale_text = stale_log.read_bytes() if stale_log.is_file() else b""
    require(stale_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", stale_text) is not None,
            "se-fault-stale: Valgrind did not reject invalid access")
    fault("se-fault-stale")

    # Fire-on-fault: releasing the owner registry before block0/body emit frees
    # env/ctx/nameref/array cells before their last readers; Valgrind rejects.
    mutant = fault_compiler_edits([
        ("lib/cmp/emit.talma", order_old, order_new),
        ("lib/cmp/emit.talma", "            cwClose)", "            cwClose))"),
    ], "se-fault-order")
    order_log = SCRATCH / "se-vg-order.log"
    order_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={order_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/emit-structure/positive.talma",
    ], cwd=ROOT)
    order_text = order_log.read_bytes() if order_log.is_file() else b""
    require(order_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", order_text) is not None,
            "se-fault-order: Valgrind did not reject invalid access")
    fault("se-fault-order")


_es_parent_state = None


def es_parent_state() -> dict:
    global _es_parent_state
    if _es_parent_state is not None:
        return _es_parent_state
    table = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    require(len(table) >= 3, "elab-scope-lifetime: ledger table has no rows")
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table[2:]]
    row_matches = [i for i, item in enumerate(rows)
                   if item[0] == "compiler-lifetime-elab-structures"]
    require(len(row_matches) == 1, "elab-scope-lifetime: ledger has no unique elab-structures row")
    row_index = row_matches[0]
    row = rows[row_index]
    require(row[1] == "compiler-lifetime-emit-structures"
            and row[2] == "2515482"
            and row[3] == "70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec"
            and row[4] == "current/lib/cmp/elab.talma",
            f"elab-scope-lifetime: current ledger row changed: {row[:5]}")
    seed_bytes = (ROOT / "current" / "frozen.clif").read_bytes()
    require(len(seed_bytes) == 2699315 and digest(seed_bytes) ==
            "50f4e7615c59d3e481b10039a923104cf8b23fd1412c77d88ebea075d0d09114",
            "elab-scope-lifetime: current seed mismatch")
    matches = [i for i, item in enumerate(rows)
               if item[0] == "compiler-lifetime-emit-structures"]
    require(len(matches) == 1, "elab-scope-lifetime: ledger has no unique parent row")
    index = matches[0]
    parent_row = rows[index]
    require(parent_row[2] == "2512989" and parent_row[3] ==
            "beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75",
            f"elab-scope-lifetime: parent ledger seed changed: {parent_row[2:4]}")
    require(index + 1 == row_index,
            "elab-scope-lifetime: parent row is not immediately before current row")
    resolved = run_command([
        "git", "rev-parse", "--verify",
        "tier/compiler-lifetime-emit-structures^{commit}",
    ], cwd=ROOT)
    require_ok(resolved, "elab-scope-lifetime resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    require(parent_commit == "68af2f86b0d035fca3054ca9f8bb1538ab4b6aed",
            f"elab-scope-lifetime: parent commit changed: {parent_commit}")
    destination = SCRATCH / "es-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads tests/fixtures/current | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "elab-scope-lifetime materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "elab-scope-lifetime: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == 2512989 and digest(parent_bytes) ==
            "beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75",
            "elab-scope-lifetime: parent seed mismatch")
    require(digest((destination / "current" / "lib" / "cmp" / "elab.talma").read_bytes()) ==
            "066b6dcba52770cdab1a44c2727da5b616640a9ad727c508bfd864c6a5d301a7",
            "elab-scope-lifetime: parent elab source changed")
    parent_obj = SCRATCH / "es-parent-compiler.o"
    parent_compiler = SCRATCH / "es-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "elab-scope-lifetime assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "elab-scope-lifetime link parent compiler")
    _es_parent_state = {
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "compiler": parent_compiler,
        "seed": parent_frozen,
        "driver": destination / "tests" / "fixtures" / "current" / "multi_compile_driver.talma",
    }
    return _es_parent_state


def es_scope_live_symbols(binary: Path, report: Path) -> dict[str, tuple[int, int]]:
    nm = run_command(["nm", "-n", str(binary)], cwd=ROOT)
    require_ok(nm, "elab-scope-lifetime nm symbols")
    syms: list[tuple[int, str]] = []
    for line in nm.stdout.decode("utf-8", "replace").splitlines():
        parts = line.split()
        if len(parts) >= 3:
            try:
                addr = int(parts[0], 16)
            except ValueError:
                continue
            syms.append((addr, parts[2]))
    syms.sort()
    addrs = [addr for addr, _ in syms]

    def symbol_for(offset: int) -> str:
        pos = bisect.bisect_right(addrs, offset) - 1
        return syms[pos][1] if pos >= 0 else "?"

    sites: dict[str, list[int]] = {}
    for line in report.read_text(encoding="utf-8").splitlines():
        if not line.startswith("SITE_LIVE "):
            continue
        parts = line.split()
        offset = int(parts[1], 16)
        blocks = int(parts[2])
        size = int(parts[3])
        name = symbol_for(offset)
        if "$$cmp_2felab$$scope" not in name:
            continue
        entry = sites.setdefault(name, [0, 0])
        entry[0] += blocks
        entry[1] += size
    return {name: (vals[0], vals[1]) for name, vals in sites.items()}


def es_run_driver_cycles(driver_bin: Path, max_cycle: int, tag: str,
                         direct_bytes: bytes) -> dict[int, dict[str, int]]:
    out_dir = SCRATCH / f"es-cycles-{tag}-{max_cycle}"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    report = SCRATCH / f"es-mc-report-{tag}-{max_cycle}"
    if report.exists():
        report.unlink()
    env = os.environ.copy()
    env["LD_PRELOAD"] = str(cl_interposer())
    env["TALMA_MC_MAX_CYCLE"] = str(max_cycle)
    env["TALMA_MC_DIR"] = str(out_dir)
    env["TALMA_MC_REPORT"] = str(report)
    proc = run_command([
        str(driver_bin), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(proc.returncode == 0,
            f"elab-scope-lifetime mc {tag} max={max_cycle}: rc={proc.returncode}")
    cycles = cl_parse_cycles(report)
    require(sorted(cycles) == list(range(max_cycle + 1)),
            f"elab-scope-lifetime mc {tag} max={max_cycle}: cycle rows {sorted(cycles)}")
    for cycle in range(max_cycle + 1):
        emitted = out_dir / f"cycle_{cycle}.clif"
        require(emitted.is_file() and emitted.read_bytes() == direct_bytes,
                f"elab-scope-lifetime mc {tag} max={max_cycle}: cycle {cycle} output differs")
        row = cycles[cycle]
        require(row["invalid_free"] == 0 and row["double_free"] == 0
                and row["live"] == row["malloc"] - row["free"],
                f"elab-scope-lifetime mc {tag} max={max_cycle}: cycle {cycle} invalid counters {row}")
    return cycles


def suite_elab_scope_lifetime() -> None:
    require(digest(fixture("compiler-lifetime/interposer.c").read_bytes()) ==
            "b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764",
            "elab-scope-lifetime: interposer fixture hash changed")
    require(digest(fixture("current/multi_compile_driver.talma").read_bytes()) ==
            "6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046",
            "elab-scope-lifetime: driver source hash changed")
    require(digest((ROOT / "current" / "src" / "compiler.talma").read_bytes()) ==
            "88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2",
            "elab-scope-lifetime: compiler root source hash changed")
    require(digest((ROOT / "current" / "lib" / "cmp" / "loader.talma").read_bytes()) ==
            "298931c766f56591550d4665cf433a31f26f093d4dbe2b63a51055ec86e4195b",
            "elab-scope-lifetime: loader source hash changed")
    require(digest((ROOT / "current" / "lib" / "cmp" / "emit.talma").read_bytes()) ==
            "f31d842242489c1b1930b99d3a29c8b0996a2b1f8be4c51e4b1f8eba1fdedd70",
            "elab-scope-lifetime: emit source hash changed")
    require(digest((ROOT / "current" / "lib" / "cmp" / "elab.talma").read_bytes()) ==
            "7de042175474c50ed772ffa27dfe17ddaa0041ed2b472a7e160c54e826608d16",
            "elab-scope-lifetime: child elab source hash changed")
    child_elab_text = (ROOT / "current" / "lib" / "cmp" / "elab.talma").read_text(encoding="utf-8")
    require("(export elaborate)" in child_elab_text,
            "elab-scope-lifetime: child public export changed")
    parent_state = es_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]
    parent_elab_text = (parent_lib / "cmp" / "elab.talma").read_text(encoding="utf-8")
    require("(export elaborate)" in parent_elab_text,
            "elab-scope-lifetime: parent public export changed")
    positive("es-ledger-provenance")

    seed_bytes = (ROOT / "current" / "frozen.clif").read_bytes()
    parent_self = run_command([
        str(parent_compiler), "-I", "current/lib", "current/src/compiler.talma",
    ], cwd=ROOT)
    child_self = run_command([
        str(COMPILER), "-I", "current/lib", "current/src/compiler.talma",
    ], cwd=ROOT)
    require(parent_self.returncode == 0 and child_self.returncode == 0,
            f"elab-scope-lifetime: self-compile failed parent={parent_self.returncode} child={child_self.returncode}")
    require(parent_self.stdout == seed_bytes and child_self.stdout == seed_bytes,
            "elab-scope-lifetime: parent/child self-compile output differs from seed")
    positive("es-self-compile-provenance")

    expected_out = b"elab scope ok\n"
    parent_clif, _ = compile_source(
        fixture("elab-scope/positive.talma"), "es-pos-parent",
        compiler=parent_compiler, lib=parent_lib, link=False,
    )
    child_clif, child_bin = compile_fixture("elab-scope/positive.talma", "es-pos-child")
    assert child_bin is not None
    require(digest(child_clif.read_bytes()) ==
            "444d4765d1a5dd4d6bfa7a60c16d5d2f3169763ebb9d62df54f701a9192449b1",
            "elab-scope-lifetime: positive fixture CLIF hash changed")
    require(parent_clif.read_bytes() == child_clif.read_bytes(),
            "elab-scope-lifetime: parent/child positive fixture CLIF differ")
    run = run_command([str(child_bin)])
    require(run.returncode == 0 and run.stdout == expected_out,
            f"elab-scope-lifetime: positive fixture output mismatch rc={run.returncode} out={run.stdout!r}")
    positive("es-positive-fixture")

    parent_pos_run, parent_pos_totals = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/elab-scope/positive.talma",
    ], "es-pos-parent-interposed")
    child_pos_run, child_pos_totals = cl_interposed_run([
        str(COMPILER), "-I", "current/lib", "tests/fixtures/elab-scope/positive.talma",
    ], "es-pos-child-interposed")
    require(parent_pos_run.stdout == child_clif.read_bytes()
            and child_pos_run.stdout == child_clif.read_bytes(),
            "elab-scope-lifetime: positive interposer CLIF output differs")
    require(parent_pos_totals == {
        "malloc": 6087, "free": 534, "live": 5553, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 324728, "freed_requested_bytes": 124360,
        "live_requested_bytes": 200368, "peak_live_requested_bytes": 289840,
    }, f"elab-scope-lifetime: positive parent counts changed: {parent_pos_totals}")
    require(child_pos_totals == {
        "malloc": 6093, "free": 608, "live": 5485, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 325808, "freed_requested_bytes": 127072,
        "live_requested_bytes": 198736, "peak_live_requested_bytes": 288208,
    }, f"elab-scope-lifetime: positive child counts changed: {child_pos_totals}")
    require(parent_pos_totals["live"] - child_pos_totals["live"] == 68
            and parent_pos_totals["live_requested_bytes"] - child_pos_totals["live_requested_bytes"] == 1632,
            "elab-scope-lifetime: positive scope reduction changed")
    require(es_scope_live_symbols(parent_compiler, SCRATCH / "cl-report-es-pos-parent-interposed")
            == {"D$$cmp_2felab$$scopeExtend": (60, 1440)},
            "elab-scope-lifetime: positive parent scope attribution changed")
    require(es_scope_live_symbols(COMPILER, SCRATCH / "cl-report-es-pos-child-interposed") == {},
            "elab-scope-lifetime: positive child retains live scope cells")
    parent_pos_second, parent_pos_totals_2 = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/elab-scope/positive.talma",
    ], "es-pos-parent-interposed-2")
    child_pos_second, child_pos_totals_2 = cl_interposed_run([
        str(COMPILER), "-I", "current/lib", "tests/fixtures/elab-scope/positive.talma",
    ], "es-pos-child-interposed-2")
    require(parent_pos_second.stdout == parent_pos_run.stdout
            and child_pos_second.stdout == child_pos_run.stdout
            and parent_pos_totals_2 == parent_pos_totals
            and child_pos_totals_2 == child_pos_totals,
            "elab-scope-lifetime: positive two-run allocation/output mismatch")
    positive("es-positive-interposer")

    p_err = compile_proc("elab-scope/error.talma", compiler=parent_compiler, lib=parent_lib)
    c_err = compile_proc("elab-scope/error.talma")
    require(p_err.returncode == 1 and c_err.returncode == 1,
            f"elab-scope-lifetime error: rc parent={p_err.returncode} child={c_err.returncode}")
    require(p_err.stderr == c_err.stderr,
            "elab-scope-lifetime error: parent/child diagnostic differs")
    require(b"unbound variable" in c_err.stderr,
            f"elab-scope-lifetime error: missing diagnostic: {c_err.stderr[:120]!r}")
    require(not p_err.stdout and not c_err.stdout,
            "elab-scope-lifetime error: rejected fixture emitted CLIF")
    positive("es-error-diagnostic-parity")

    parent_probe, parent_totals = cl_probe_run(parent_compiler, "es-probe-parent")
    child_probe, child_totals = cl_probe_run(COMPILER, "es-probe-child")
    require(parent_probe.stdout == child_probe.stdout,
            "elab-scope-lifetime: parent/child fixed-probe output differs")
    require(digest(child_probe.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            f"elab-scope-lifetime: fixed-probe output hash changed: {digest(child_probe.stdout)}")
    require(parent_totals == {
        "malloc": 9491, "free": 694, "live": 8797, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 483768, "freed_requested_bytes": 169264,
        "live_requested_bytes": 314504, "peak_live_requested_bytes": 429712,
    }, f"elab-scope-lifetime: parent fixed-probe baseline changed: {parent_totals}")
    require(child_totals == {
        "malloc": 9498, "free": 776, "live": 8722, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 485872, "freed_requested_bytes": 173168,
        "live_requested_bytes": 312704, "peak_live_requested_bytes": 427912,
    }, f"elab-scope-lifetime: child fixed-probe totals changed: {child_totals}")
    require(parent_totals["live"] - child_totals["live"] == 75
            and parent_totals["live_requested_bytes"] - child_totals["live_requested_bytes"] == 1800,
            "elab-scope-lifetime: fixed-probe scope reduction changed")
    require(es_scope_live_symbols(parent_compiler, SCRATCH / "cl-report-es-probe-parent")
            == {"D$$cmp_2felab$$scopeExtend": (75, 1800)},
            "elab-scope-lifetime: fixed-probe parent attribution changed")
    require(es_scope_live_symbols(COMPILER, SCRATCH / "cl-report-es-probe-child") == {},
            "elab-scope-lifetime: fixed-probe child retains live scope cells")
    parent_probe_2, parent_totals_2 = cl_probe_run(parent_compiler, "es-probe-parent-2")
    child_probe_2, child_totals_2 = cl_probe_run(COMPILER, "es-probe-child-2")
    require(parent_probe_2.stdout == parent_probe.stdout
            and child_probe_2.stdout == child_probe.stdout
            and parent_totals_2 == parent_totals
            and child_totals_2 == child_totals,
            "elab-scope-lifetime: fixed-probe two-run allocation/output mismatch")
    positive("es-fixed-probe-interposer")

    parent_self_run, parent_self_totals = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "current/src/compiler.talma",
    ], "es-self-parent")
    child_self_run, child_self_totals = cl_interposed_run([
        str(COMPILER), "-I", "current/lib", "current/src/compiler.talma",
    ], "es-self-child")
    require(parent_self_run.stdout == seed_bytes and child_self_run.stdout == seed_bytes,
            "elab-scope-lifetime: interposed self-compile output differs from seed")
    require(parent_self_totals == {
        "malloc": 1528281, "free": 122684, "live": 1405597, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 72873768, "freed_requested_bytes": 20068120,
        "live_requested_bytes": 52805648, "peak_live_requested_bytes": 61251752,
    }, f"elab-scope-lifetime: parent self totals changed: {parent_self_totals}")
    require(child_self_totals == {
        "malloc": 1528300, "free": 137402, "live": 1390898, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 73144056, "freed_requested_bytes": 20691184,
        "live_requested_bytes": 52452872, "peak_live_requested_bytes": 60898976,
    }, f"elab-scope-lifetime: child self totals changed: {child_self_totals}")
    require(parent_self_totals["live"] - child_self_totals["live"] == 14699
            and parent_self_totals["live_requested_bytes"] - child_self_totals["live_requested_bytes"] == 352776,
            "elab-scope-lifetime: self-compile scope reduction changed")
    require(es_scope_live_symbols(parent_compiler, SCRATCH / "cl-report-es-self-parent")
            == {"D$$cmp_2felab$$scopeExtend": (14332, 343968)},
            "elab-scope-lifetime: self-compile parent attribution changed")
    require(es_scope_live_symbols(COMPILER, SCRATCH / "cl-report-es-self-child") == {},
            "elab-scope-lifetime: self-compile child retains live scope cells")
    parent_self_2, parent_self_totals_2 = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "current/src/compiler.talma",
    ], "es-self-parent-2")
    child_self_2, child_self_totals_2 = cl_interposed_run([
        str(COMPILER), "-I", "current/lib", "current/src/compiler.talma",
    ], "es-self-child-2")
    require(parent_self_2.stdout == parent_self_run.stdout
            and child_self_2.stdout == child_self_run.stdout
            and parent_self_totals_2 == parent_self_totals
            and child_self_totals_2 == child_self_totals,
            "elab-scope-lifetime: self-compile two-run allocation/output mismatch")
    positive("es-self-compile-attribution")

    parent_driver_clif, parent_driver = cle_build_driver(
        parent_state["driver"], parent_compiler, parent_lib, "es-parent",
    )
    child_driver_clif, child_driver = cle_build_driver(
        fixture("current/multi_compile_driver.talma"), COMPILER, ROOT / "current" / "lib", "es-child",
    )
    require(parent_driver_clif.stat().st_size == 2513248
            and digest(parent_driver_clif.read_bytes()) ==
            "156585d5ff75542a0aa455902bfc3ae28520120c169bcf4435a24b28fc164283",
            "elab-scope-lifetime: parent driver CLIF changed")
    require(child_driver_clif.stat().st_size == 2699574
            and digest(child_driver_clif.read_bytes()) ==
            "b48b5b5651cad52608dfed4a1700316f8b04696d679ac825432104029463fa27",
            "elab-scope-lifetime: child driver CLIF changed")
    direct_clif, _ = compile_fixture("current/k14_select_probe.talma", "es-mc-direct", link=False)
    direct_bytes = direct_clif.read_bytes()
    parent_cycles_1 = es_run_driver_cycles(parent_driver, 6, "es-parent", direct_bytes)
    parent_cycles_2 = es_run_driver_cycles(parent_driver, 6, "es-parent-2", direct_bytes)
    child_cycles_1 = es_run_driver_cycles(child_driver, 6, "es-child", direct_bytes)
    child_cycles_2 = es_run_driver_cycles(child_driver, 6, "es-child-2", direct_bytes)

    def es_cycle_signature(cycles: dict[int, dict[str, int]]) -> dict[int, dict[str, int]]:
        return {
            cycle: {key: value for key, value in row.items() if key != "peak_rss_kib"}
            for cycle, row in cycles.items()
        }

    require(es_cycle_signature(parent_cycles_1) == es_cycle_signature(parent_cycles_2)
            and es_cycle_signature(child_cycles_1) == es_cycle_signature(child_cycles_2),
            "elab-scope-lifetime: multi-compile two-run allocation mismatch")
    for side, cycles, expected in (
        ("parent", parent_cycles_1, (8796, 314472)),
        ("child", child_cycles_1, (8721, 312672)),
    ):
        growth_blocks = cycles[1]["live"] - cycles[0]["live"]
        growth_bytes = cycles[1]["live_requested_bytes"] - cycles[0]["live_requested_bytes"]
        require((growth_blocks, growth_bytes) == expected,
                f"elab-scope-lifetime: {side} per-cycle growth {(growth_blocks, growth_bytes)}")
    for cycle in range(1, 7):
        require(child_cycles_1[cycle]["live"] > child_cycles_1[cycle - 1]["live"]
                and (child_cycles_1[cycle]["live_requested_bytes"]
                     > child_cycles_1[cycle - 1]["live_requested_bytes"])
                and (child_cycles_1[cycle]["peak_requested_bytes"]
                     > child_cycles_1[cycle - 1]["peak_requested_bytes"]),
                f"elab-scope-lifetime: child growth/peak did not rise at cycle {cycle}")
    positive("es-multi-compile-n6")

    valgrind = shutil.which("valgrind")
    require(valgrind is not None, "elab-scope-lifetime: valgrind is required")
    probe_log = SCRATCH / "es-vg-probe.log"
    probe_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={probe_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(probe_vg.returncode == 0, f"elab-scope-lifetime valgrind probe: rc={probe_vg.returncode}")
    probe_log_text = probe_log.read_bytes() if probe_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in probe_log_text and b"Invalid " not in probe_log_text,
            "elab-scope-lifetime valgrind probe: errors reported")
    require(digest(probe_vg.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            "elab-scope-lifetime valgrind probe: output differs")
    positive("es-valgrind-probe")

    vg_dir = SCRATCH / "es-vg-cycles"
    if vg_dir.exists():
        shutil.rmtree(vg_dir)
    vg_dir.mkdir()
    driver_log = SCRATCH / "es-vg-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(vg_dir)
    driver_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={driver_log}",
        str(child_driver), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(driver_vg.returncode == 0, f"elab-scope-lifetime valgrind driver: rc={driver_vg.returncode}")
    driver_log_text = driver_log.read_bytes() if driver_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in driver_log_text and b"Invalid " not in driver_log_text,
            "elab-scope-lifetime valgrind driver: invalid access reported")
    vg_cycles = sorted(vg_dir.glob("cycle_*.clif"))
    require(len(vg_cycles) == 3
            and all(path.read_bytes() == direct_bytes for path in vg_cycles),
            "elab-scope-lifetime valgrind driver: cycle outputs missing or differing")
    positive("es-valgrind-driver2")

    parent_full_log = SCRATCH / "es-vg-full-parent-probe.log"
    parent_full = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={parent_full_log}",
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(parent_full.returncode == 0,
            f"elab-scope-lifetime full parent probe: rc={parent_full.returncode}")
    child_full_log = SCRATCH / "es-vg-full-child-probe.log"
    child_full = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={child_full_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(child_full.returncode == 0,
            f"elab-scope-lifetime full child probe: rc={child_full.returncode}")
    require(digest(parent_full.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
            and digest(child_full.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            "elab-scope-lifetime full probe: output differs")
    parent_full_text = parent_full_log.read_bytes() if parent_full_log.is_file() else b""
    child_full_text = child_full_log.read_bytes() if child_full_log.is_file() else b""
    require(b"definitely lost:" in parent_full_text and b"indirectly lost:" in parent_full_text
            and b"Invalid " not in parent_full_text,
            "elab-scope-lifetime full parent probe: summary/invalid access missing")
    require(b"definitely lost:" in child_full_text and b"indirectly lost:" in child_full_text
            and b"Invalid " not in child_full_text,
            "elab-scope-lifetime full child probe: summary/invalid access missing")
    parent_loss_bytes, parent_loss_blocks = lp_valgrind_loss_totals(parent_full_text, "parent probe")
    child_loss_bytes, child_loss_blocks = lp_valgrind_loss_totals(child_full_text, "child probe")
    require((parent_loss_bytes, parent_loss_blocks) == (314504, 8797)
            and (child_loss_bytes, child_loss_blocks) == (312704, 8722),
            f"elab-scope-lifetime full probe totals: parent={(parent_loss_bytes, parent_loss_blocks)} child={(child_loss_bytes, child_loss_blocks)}")
    require(parent_loss_bytes - child_loss_bytes == 1800
            and parent_loss_blocks - child_loss_blocks == 75,
            f"elab-scope-lifetime full probe reduction mismatch: {(parent_loss_bytes - child_loss_bytes, parent_loss_blocks - child_loss_blocks)}")
    full_dir = SCRATCH / "es-vg-full-cycles"
    if full_dir.exists():
        shutil.rmtree(full_dir)
    full_dir.mkdir()
    full_driver_log = SCRATCH / "es-vg-full-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(full_dir)
    full_driver = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={full_driver_log}",
        str(child_driver), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(full_driver.returncode == 0,
            f"elab-scope-lifetime full driver: rc={full_driver.returncode}")
    full_driver_text = full_driver_log.read_bytes() if full_driver_log.is_file() else b""
    require(b"definitely lost:" in full_driver_text and b"indirectly lost:" in full_driver_text
            and b"Invalid " not in full_driver_text,
            "elab-scope-lifetime full driver: summary/invalid access missing")
    driver_loss_bytes, driver_loss_blocks = lp_valgrind_loss_totals(full_driver_text, "driver")
    require((driver_loss_bytes, driver_loss_blocks) == (938016, 26163),
            f"elab-scope-lifetime full driver totals: {(driver_loss_bytes, driver_loss_blocks)}")
    full_cycles = sorted(full_dir.glob("cycle_*.clif"))
    require(len(full_cycles) == 3
            and all(path.read_bytes() == direct_bytes for path in full_cycles),
            "elab-scope-lifetime full driver: cycle outputs missing or differing")
    positive("es-valgrind-full-summaries")

    free_old = (
        "(defn scopeFreeOwnedGo ((lst i64) (i i64) (n i64)) i64\n"
        "  (if (icmpEq i n)\n"
        "      0\n"
        "      (let e (listGet lst i)\n"
        "        (let _ (free e)\n"
        "          (scopeFreeOwnedGo lst (iadd i 1) n)))))"
    )
    free_nofree = (
        "(defn scopeFreeOwnedGo ((lst i64) (i i64) (n i64)) i64\n"
        "  (if (icmpEq i n)\n"
        "      0\n"
        "      (let e (listGet lst i)\n"
        "        (let _ 0\n"
        "          (scopeFreeOwnedGo lst (iadd i 1) n)))))"
    )
    free_double = (
        "(defn scopeFreeOwnedGo ((lst i64) (i i64) (n i64)) i64\n"
        "  (if (icmpEq i n)\n"
        "      0\n"
        "      (let e (listGet lst i)\n"
        "        (let _ (let _ (free e) (free e))\n"
        "          (scopeFreeOwnedGo lst (iadd i 1) n)))))"
    )
    scope_old = (
        "(defn scopeExtend ((parent i64) (np i64) (nl i64) (owner i64)) i64\n"
        "  (let cell (tuple parent np nl)\n"
        "    (let _ (listPush owner cell)\n"
        "      cell)))"
    )
    scope_stale = (
        "(defn scopeExtend ((parent i64) (np i64) (nl i64) (owner i64)) i64\n"
        "  (let cell (tuple parent np nl)\n"
        "    (let _ (listPush owner cell)\n"
        "      (let _ (free cell)\n"
        "        cell))))"
    )
    order_old = (
        "(defn elaborate ((forms i64) (vt i64)) i64\n"
        "  (let fns (fnTableNew)\n"
        "    (let data (listNew 16)\n"
        "      (let _ (elaboratePass1 forms 0 (listLen forms) fns data vt)\n"
        "        (let owner (listNew 16)\n"
        "          (let defns (elaboratePass2 forms 0 (listLen forms) fns data vt (listNew 16) owner)\n"
        "            (let _ (scopeFreeOwned owner)\n"
        "              (program fns data defns))))))))"
    )
    order_new = (
        "(defn elaborate ((forms i64) (vt i64)) i64\n"
        "  (let fns (fnTableNew)\n"
        "    (let data (listNew 16)\n"
        "      (let _ (elaboratePass1 forms 0 (listLen forms) fns data vt)\n"
        "        (let owner (listNew 16)\n"
        "          (let _ (scopeFreeOwned owner)\n"
        "            (let defns (elaboratePass2 forms 0 (listLen forms) fns data vt (listNew 16) owner)\n"
        "              (program fns data defns))))))))"
    )

    # Fire-on-fault: removed scope-cell free leaks all 75 probe scope cells.
    mutant = fault_compiler_edits([
        ("lib/cmp/elab.talma", free_old, free_nofree),
    ], "es-fault-nofree")
    nofree_run, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "es-fault-nofree")
    require(nofree_run.stdout == child_probe.stdout,
            "elab-scope-lifetime fault-nofree: output differs")
    require(totals == {
        "malloc": 9498, "free": 701, "live": 8797, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 485872, "freed_requested_bytes": 171368,
        "live_requested_bytes": 314504, "peak_live_requested_bytes": 429712,
    }, f"es-fault-nofree: mutant counts {totals}")
    require(es_scope_live_symbols(mutant, SCRATCH / "cl-report-es-fault-nofree")
            == {"D$$cmp_2felab$$scopeExtend": (75, 1800)},
            "es-fault-nofree: mutant scope attribution changed")
    fault("es-fault-nofree")

    # Fire-on-fault: duplicated scope-cell free rejected by Interposer
    # double_free and Valgrind Invalid free.
    mutant = fault_compiler_edits([
        ("lib/cmp/elab.talma", free_old, free_double),
    ], "es-fault-double")
    double_run, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], "es-fault-double")
    require(double_run.stdout == child_probe.stdout,
            "elab-scope-lifetime fault-double: output differs")
    require(totals == {
        "malloc": 9498, "free": 776, "live": 8722, "invalid_free": 0, "double_free": 75,
        "requested_bytes": 485872, "freed_requested_bytes": 173168,
        "live_requested_bytes": 312704, "peak_live_requested_bytes": 427912,
    }, f"es-fault-double: mutant counts {totals}")
    double_log = SCRATCH / "es-vg-double.log"
    double_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={double_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/elab-scope/positive.talma",
    ], cwd=ROOT)
    double_text = double_log.read_bytes() if double_log.is_file() else b""
    require(double_proc.returncode != 0 and re.search(rb"Invalid free", double_text) is not None,
            "es-fault-double: Valgrind did not reject invalid free")
    fault("es-fault-double")

    # Fire-on-fault: freeing each scope cell immediately after registration
    # leaves the parent chain stale; Valgrind rejects invalid access.
    mutant = fault_compiler_edits([
        ("lib/cmp/elab.talma", scope_old, scope_stale),
    ], "es-fault-stale")
    stale_log = SCRATCH / "es-vg-stale.log"
    stale_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={stale_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/elab-scope/positive.talma",
    ], cwd=ROOT)
    stale_text = stale_log.read_bytes() if stale_log.is_file() else b""
    require(stale_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", stale_text) is not None,
            "es-fault-stale: Valgrind did not reject invalid access")
    fault("es-fault-stale")

    # Fire-on-fault: releasing the scope registry before body elaboration
    # frees the registry and scope cells before their last readers; Valgrind
    # rejects invalid access.
    mutant = fault_compiler_edits([
        ("lib/cmp/elab.talma", order_old, order_new),
    ], "es-fault-order")
    order_log = SCRATCH / "es-vg-order.log"
    order_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={order_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/elab-scope/positive.talma",
    ], cwd=ROOT)
    order_text = order_log.read_bytes() if order_log.is_file() else b""
    require(order_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", order_text) is not None,
            "es-fault-order: Valgrind did not reject invalid access")
    fault("es-fault-order")



_rc_parent_state = None


def rc_parent_state() -> dict:
    global _rc_parent_state
    if _rc_parent_state is not None:
        return _rc_parent_state
    table = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    require(len(table) >= 3, "rc-scratch-lifetime: ledger table has no rows")
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table[2:]]
    matches = [i for i, item in enumerate(rows)
               if item[0] == "compiler-lifetime-elab-structures"]
    require(len(matches) == 1, "rc-scratch-lifetime: ledger has no unique parent row")
    index = matches[0]
    parent_row = rows[index]
    require(parent_row[1] == "compiler-lifetime-emit-structures"
            and parent_row[2] == "2515482"
            and parent_row[3] == "70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec"
            and parent_row[4] == "current/lib/cmp/elab.talma",
            f"rc-scratch-lifetime: parent ledger row changed: {parent_row[:5]}")
    resolved = run_command([
        "git", "rev-parse", "--verify",
        "tier/compiler-lifetime-elab-structures^{commit}",
    ], cwd=ROOT)
    require_ok(resolved, "rc-scratch-lifetime resolve parent tag")
    parent_commit = resolved.stdout.decode().strip()
    require(parent_commit == "5fe462e30ee8497d203afaced56edb7871a7e4b6",
            f"rc-scratch-lifetime: parent commit changed: {parent_commit}")
    destination = SCRATCH / "rc-parent"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    archive = run_command([
        "bash", "-c",
        'set -e; git archive "$1" current stdlib benchmarks/workloads tests/fixtures/current | tar -x -C "$2"',
        "_", parent_commit, str(destination),
    ], cwd=ROOT)
    require_ok(archive, "rc-scratch-lifetime materialize parent")
    parent_frozen = destination / "current" / "frozen.clif"
    require(parent_frozen.is_file(), "rc-scratch-lifetime: parent seed is missing")
    parent_bytes = parent_frozen.read_bytes()
    require(len(parent_bytes) == 2515482 and digest(parent_bytes) ==
            "70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec",
            "rc-scratch-lifetime: parent seed mismatch")
    require(digest((destination / "current" / "lib" / "cmp" / "rc.talma").read_bytes()) ==
            "bd232a85d6dfe710c345373be7196ae72f85b893b435b6820fc46b45b421b8ba",
            "rc-scratch-lifetime: parent rc source changed")
    parent_obj = SCRATCH / "rc-parent-compiler.o"
    parent_compiler = SCRATCH / "rc-parent-compiler"
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 "$1" "$2" "$3"',
        "_", str(ASM), str(parent_frozen), str(parent_obj),
    ], cwd=ROOT), "rc-scratch-lifetime assemble parent compiler")
    require_ok(run_command([
        "bash", "-c",
        'ulimit -v 3906250; ulimit -t 60; timeout 60 cc -o "$1" "$2"',
        "_", str(parent_compiler), str(parent_obj),
    ], cwd=ROOT), "rc-scratch-lifetime link parent compiler")
    _rc_parent_state = {
        "commit": parent_commit,
        "root": destination,
        "lib": destination / "current" / "lib",
        "compiler": parent_compiler,
        "seed": parent_frozen,
        "driver": destination / "tests" / "fixtures" / "current" / "multi_compile_driver.talma",
    }
    return _rc_parent_state


def rc_target_live_symbols(binary: Path, report: Path) -> dict[str, tuple[int, int]]:
    nm = run_command(["nm", "-n", str(binary)], cwd=ROOT)
    require_ok(nm, "rc-scratch-lifetime nm symbols")
    syms: list[tuple[int, str]] = []
    for line in nm.stdout.decode("utf-8", "replace").splitlines():
        parts = line.split()
        if len(parts) >= 3:
            try:
                addr = int(parts[0], 16)
            except ValueError:
                continue
            syms.append((addr, parts[2]))
    syms.sort()
    addrs = [addr for addr, _ in syms]

    def symbol_for(offset: int) -> str:
        pos = bisect.bisect_right(addrs, offset) - 1
        return syms[pos][1] if pos >= 0 else "?"

    target_names = {
        "D$$cmp_2frc$$borrowEnvAdd",
        "D$$cmp_2frc$$ownedTempEntry",
        "D$$cmp_2frc$$ownedTempName",
    }
    sites: dict[str, list[int]] = {}
    for line in report.read_text(encoding="utf-8").splitlines():
        if not line.startswith("SITE_LIVE "):
            continue
        parts = line.split()
        offset = int(parts[1], 16)
        blocks = int(parts[2])
        size = int(parts[3])
        name = symbol_for(offset)
        if name not in target_names:
            continue
        entry = sites.setdefault(name, [0, 0])
        entry[0] += blocks
        entry[1] += size
    return {name: (vals[0], vals[1]) for name, vals in sites.items()}


def rc_run_driver_cycles(driver_bin: Path, max_cycle: int, tag: str,
                         direct_bytes: bytes) -> dict[int, dict[str, int]]:
    out_dir = SCRATCH / f"rc-cycles-{tag}-{max_cycle}"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    report = SCRATCH / f"rc-mc-report-{tag}-{max_cycle}"
    if report.exists():
        report.unlink()
    env = os.environ.copy()
    env["LD_PRELOAD"] = str(cl_interposer())
    env["TALMA_MC_MAX_CYCLE"] = str(max_cycle)
    env["TALMA_MC_DIR"] = str(out_dir)
    env["TALMA_MC_REPORT"] = str(report)
    proc = run_command([
        str(driver_bin), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(proc.returncode == 0,
            f"rc-scratch-lifetime mc {tag} max={max_cycle}: rc={proc.returncode}")
    cycles = cl_parse_cycles(report)
    require(sorted(cycles) == list(range(max_cycle + 1)),
            f"rc-scratch-lifetime mc {tag} max={max_cycle}: cycle rows {sorted(cycles)}")
    for cycle in range(max_cycle + 1):
        emitted = out_dir / f"cycle_{cycle}.clif"
        require(emitted.is_file() and emitted.read_bytes() == direct_bytes,
                f"rc-scratch-lifetime mc {tag} max={max_cycle}: cycle {cycle} output differs")
        row = cycles[cycle]
        require(row["invalid_free"] == 0 and row["double_free"] == 0
                and row["live"] == row["malloc"] - row["free"],
                f"rc-scratch-lifetime mc {tag} max={max_cycle}: cycle {cycle} invalid counters {row}")
    return cycles


def suite_rc_scratch_lifetime() -> None:
    require(digest(fixture("compiler-lifetime/interposer.c").read_bytes()) ==
            "b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764",
            "rc-scratch-lifetime: interposer fixture hash changed")
    require(digest(fixture("current/multi_compile_driver.talma").read_bytes()) ==
            "6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046",
            "rc-scratch-lifetime: driver source hash changed")
    require(digest((ROOT / "current" / "src" / "compiler.talma").read_bytes()) ==
            "88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2",
            "rc-scratch-lifetime: compiler root source hash changed")
    require(digest((ROOT / "current" / "lib" / "cmp" / "loader.talma").read_bytes()) ==
            "298931c766f56591550d4665cf433a31f26f093d4dbe2b63a51055ec86e4195b",
            "rc-scratch-lifetime: loader source hash changed")
    require(digest((ROOT / "current" / "lib" / "cmp" / "emit.talma").read_bytes()) ==
            "f31d842242489c1b1930b99d3a29c8b0996a2b1f8be4c51e4b1f8eba1fdedd70",
            "rc-scratch-lifetime: emit source hash changed")
    require(digest((ROOT / "current" / "lib" / "cmp" / "elab.talma").read_bytes()) ==
            "7de042175474c50ed772ffa27dfe17ddaa0041ed2b472a7e160c54e826608d16",
            "rc-scratch-lifetime: elab source hash changed")
    require(digest((ROOT / "current" / "lib" / "cmp" / "rc.talma").read_bytes()) ==
            "2dd6f7cc7e5c014794550943e9c0cd2674957522f2415ca43c65f9db25c95b46",
            "rc-scratch-lifetime: child rc source hash changed")
    child_rc_text = (ROOT / "current" / "lib" / "cmp" / "rc.talma").read_text(encoding="utf-8")
    require("(export captureRewriteDefns liftLambdas)" in child_rc_text,
            "rc-scratch-lifetime: child public exports changed")
    table = [
        line for line in (ROOT / "TIERS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in table[2:]]
    matches = [i for i, item in enumerate(rows)
               if item[0] == "compiler-lifetime-rc-scratch"]
    require(len(matches) == 1,
            "rc-scratch-lifetime: ledger has no unique compiler-lifetime-rc-scratch row")
    row = rows[matches[0]]
    require(row[0] == "compiler-lifetime-rc-scratch"
            and row[1] == "compiler-lifetime-elab-structures"
            and row[2] == "2517853"
            and row[3] == "0c27e679f9207f69430dd6343d1d7263dbece0cf2f958ceed4685012bc399eca"
            and row[4] == "current/lib/cmp/rc.talma",
            f"rc-scratch-lifetime: current ledger row changed: {row[:5]}")
    seed_bytes = (ROOT / "current" / "frozen.clif").read_bytes()
    require(len(seed_bytes) == 2699315 and digest(seed_bytes) ==
            "50f4e7615c59d3e481b10039a923104cf8b23fd1412c77d88ebea075d0d09114",
            "rc-scratch-lifetime: current seed mismatch")
    parent_state = rc_parent_state()
    parent_compiler = parent_state["compiler"]
    parent_lib = parent_state["lib"]
    parent_rc_text = (parent_lib / "cmp" / "rc.talma").read_text(encoding="utf-8")
    require("(export captureRewriteDefns liftLambdas)" in parent_rc_text,
            "rc-scratch-lifetime: parent public exports changed")
    positive("rc-ledger-provenance")

    parent_self = run_command([
        str(parent_compiler), "-I", "current/lib", "current/src/compiler.talma",
    ], cwd=ROOT)
    child_self = run_command([
        str(COMPILER), "-I", "current/lib", "current/src/compiler.talma",
    ], cwd=ROOT)
    require(parent_self.returncode == 0 and child_self.returncode == 0,
            f"rc-scratch-lifetime: self-compile failed parent={parent_self.returncode} child={child_self.returncode}")
    require(parent_self.stdout == seed_bytes and child_self.stdout == seed_bytes,
            "rc-scratch-lifetime: parent/child self-compile output differs from seed")
    positive("rc-self-compile-provenance")

    expected_out = b"rc scratch ok\n"
    parent_clif, _ = compile_source(
        fixture("rc-scratch/positive.talma"), "rc-pos-parent",
        compiler=parent_compiler, lib=parent_lib, link=False,
    )
    child_clif, child_bin = compile_fixture("rc-scratch/positive.talma", "rc-pos-child")
    assert child_bin is not None
    require(digest(child_clif.read_bytes()) ==
            "7402fda6d797ba3eddaed38877f75c8b686648cee77eec18348d4243327add81",
            "rc-scratch-lifetime: positive fixture CLIF hash changed")
    require(parent_clif.read_bytes() == child_clif.read_bytes(),
            "rc-scratch-lifetime: parent/child positive fixture CLIF differ")
    run = run_command([str(child_bin)])
    require(run.returncode == 0 and run.stdout == expected_out,
            f"rc-scratch-lifetime: positive fixture output mismatch rc={run.returncode} out={run.stdout!r}")
    positive("rc-positive-fixture")

    parent_pos_run, parent_pos_totals = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/rc-scratch/positive.talma",
    ], "rc-pos-parent-interposed")
    child_pos_run, child_pos_totals = cl_interposed_run([
        str(COMPILER), "-I", "current/lib", "tests/fixtures/rc-scratch/positive.talma",
    ], "rc-pos-child-interposed")
    require(parent_pos_run.stdout == child_clif.read_bytes()
            and child_pos_run.stdout == child_clif.read_bytes(),
            "rc-scratch-lifetime: positive interposer CLIF output differs")
    require(parent_pos_totals == {
        "malloc": 4029, "free": 399, "live": 3630, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 232688, "freed_requested_bytes": 99688,
        "live_requested_bytes": 133000, "peak_live_requested_bytes": 210544,
    }, f"rc-scratch-lifetime: positive parent counts changed: {parent_pos_totals}")
    require(child_pos_totals == {
        "malloc": 4031, "free": 408, "live": 3623, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 232848, "freed_requested_bytes": 100016,
        "live_requested_bytes": 132832, "peak_live_requested_bytes": 210376,
    }, f"rc-scratch-lifetime: positive child counts changed: {child_pos_totals}")
    require(parent_pos_totals["live"] - child_pos_totals["live"] == 7
            and parent_pos_totals["live_requested_bytes"]
                - child_pos_totals["live_requested_bytes"] == 168,
            "rc-scratch-lifetime: positive rc-scratch reduction changed")
    expected_pos_classes = {
        "D$$cmp_2frc$$borrowEnvAdd": (5, 120),
        "D$$cmp_2frc$$ownedTempEntry": (1, 32),
        "D$$cmp_2frc$$ownedTempName": (1, 16),
    }
    require(rc_target_live_symbols(parent_compiler, SCRATCH / "cl-report-rc-pos-parent-interposed")
            == expected_pos_classes,
            "rc-scratch-lifetime: positive parent class attribution changed")
    require(rc_target_live_symbols(COMPILER, SCRATCH / "cl-report-rc-pos-child-interposed") == {},
            "rc-scratch-lifetime: positive child retains live rc-scratch cells")
    parent_pos_second, parent_pos_totals_2 = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/rc-scratch/positive.talma",
    ], "rc-pos-parent-interposed-2")
    child_pos_second, child_pos_totals_2 = cl_interposed_run([
        str(COMPILER), "-I", "current/lib", "tests/fixtures/rc-scratch/positive.talma",
    ], "rc-pos-child-interposed-2")
    require(parent_pos_second.stdout == parent_pos_run.stdout
            and child_pos_second.stdout == child_pos_run.stdout
            and parent_pos_totals_2 == parent_pos_totals
            and child_pos_totals_2 == child_pos_totals,
            "rc-scratch-lifetime: positive two-run allocation/output mismatch")
    positive("rc-positive-interposer")

    p_err = compile_proc("rc-scratch/error.talma", compiler=parent_compiler, lib=parent_lib)
    c_err = compile_proc("rc-scratch/error.talma")
    require(p_err.returncode == 1 and c_err.returncode == 1,
            f"rc-scratch-lifetime error: rc parent={p_err.returncode} child={c_err.returncode}")
    require(p_err.stderr == c_err.stderr,
            "rc-scratch-lifetime error: parent/child diagnostic differs")
    require(b"unbound variable" in c_err.stderr,
            f"rc-scratch-lifetime error: missing diagnostic: {c_err.stderr[:120]!r}")
    require(not p_err.stdout and not c_err.stdout,
            "rc-scratch-lifetime error: rejected fixture emitted CLIF")
    positive("rc-error-diagnostic-parity")

    parent_probe, parent_totals = cl_probe_run(parent_compiler, "rc-probe-parent")
    child_probe, child_totals = cl_probe_run(COMPILER, "rc-probe-child")
    require(parent_probe.stdout == child_probe.stdout,
            "rc-scratch-lifetime: parent/child fixed-probe output differs")
    require(digest(child_probe.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            f"rc-scratch-lifetime: fixed-probe output hash changed: {digest(child_probe.stdout)}")
    require(parent_totals == {
        "malloc": 9496, "free": 774, "live": 8722, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 485712, "freed_requested_bytes": 173008,
        "live_requested_bytes": 312704, "peak_live_requested_bytes": 427912,
    }, f"rc-scratch-lifetime: parent fixed-probe baseline changed: {parent_totals}")
    require(child_totals == {
        "malloc": 9498, "free": 776, "live": 8722, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 485872, "freed_requested_bytes": 173168,
        "live_requested_bytes": 312704, "peak_live_requested_bytes": 427912,
    }, f"rc-scratch-lifetime: child fixed-probe totals changed: {child_totals}")
    require(rc_target_live_symbols(parent_compiler, SCRATCH / "cl-report-rc-probe-parent") == {}
            and rc_target_live_symbols(COMPILER, SCRATCH / "cl-report-rc-probe-child") == {},
            "rc-scratch-lifetime: fixed-probe retains live rc-scratch cells")
    parent_probe_2, parent_totals_2 = cl_probe_run(parent_compiler, "rc-probe-parent-2")
    child_probe_2, child_totals_2 = cl_probe_run(COMPILER, "rc-probe-child-2")
    require(parent_probe_2.stdout == parent_probe.stdout
            and child_probe_2.stdout == child_probe.stdout
            and parent_totals_2 == parent_totals
            and child_totals_2 == child_totals,
            "rc-scratch-lifetime: fixed-probe two-run allocation/output mismatch")
    positive("rc-fixed-probe-interposer")

    parent_self_run, parent_self_totals = cl_interposed_run([
        str(parent_compiler), "-I", "current/lib", "current/src/compiler.talma",
    ], "rc-self-parent")
    child_self_run, child_self_totals = cl_interposed_run([
        str(COMPILER), "-I", "current/lib", "current/src/compiler.talma",
    ], "rc-self-child")
    require(parent_self_run.stdout == seed_bytes and child_self_run.stdout == seed_bytes,
            "rc-scratch-lifetime: interposed self-compile output differs from seed")
    require(parent_self_totals == {
        "malloc": 1528293, "free": 137028, "live": 1391265, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 73135808, "freed_requested_bytes": 20674128,
        "live_requested_bytes": 52461680, "peak_live_requested_bytes": 60907784,
    }, f"rc-scratch-lifetime: parent self totals changed: {parent_self_totals}")
    require(child_self_totals == {
        "malloc": 1528300, "free": 137402, "live": 1390898, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 73144056, "freed_requested_bytes": 20691184,
        "live_requested_bytes": 52452872, "peak_live_requested_bytes": 60898976,
    }, f"rc-scratch-lifetime: child self totals changed: {child_self_totals}")
    require(parent_self_totals["live"] - child_self_totals["live"] == 367
            and parent_self_totals["live_requested_bytes"]
                - child_self_totals["live_requested_bytes"] == 8808,
            "rc-scratch-lifetime: self-compile rc-scratch reduction changed")
    require(rc_target_live_symbols(parent_compiler, SCRATCH / "cl-report-rc-self-parent")
            == expected_pos_classes | {"D$$cmp_2frc$$borrowEnvAdd": (259, 6216),
                                       "D$$cmp_2frc$$ownedTempEntry": (54, 1728),
                                       "D$$cmp_2frc$$ownedTempName": (54, 864)},
            "rc-scratch-lifetime: self-compile parent attribution changed")
    require(rc_target_live_symbols(COMPILER, SCRATCH / "cl-report-rc-self-child") == {},
            "rc-scratch-lifetime: self-compile child retains live rc-scratch cells")
    parent_pre = (parent_state["seed"].read_bytes())
    pre_run, _ = cl_interposed_run([
        str(parent_compiler), "-I", str(parent_lib), "current/src/compiler.talma",
    ], "rc-self-parent-pre")
    require(digest(pre_run.stdout) == digest(parent_pre),
            "rc-scratch-lifetime: pre-edit parent self-compile output differs from parent seed")
    require(rc_target_live_symbols(parent_compiler, SCRATCH / "cl-report-rc-self-parent-pre")
            == {"D$$cmp_2frc$$borrowEnvAdd": (259, 6216),
                "D$$cmp_2frc$$ownedTempEntry": (54, 1728),
                "D$$cmp_2frc$$ownedTempName": (54, 864)},
            "rc-scratch-lifetime: pre-edit parent attribution changed")
    child_self_2, child_self_totals_2 = cl_interposed_run([
        str(COMPILER), "-I", "current/lib", "current/src/compiler.talma",
    ], "rc-self-child-2")
    require(child_self_2.stdout == child_self_run.stdout
            and child_self_totals_2 == child_self_totals,
            "rc-scratch-lifetime: self-compile two-run allocation/output mismatch")
    positive("rc-self-compile-attribution")

    parent_driver_clif, parent_driver = cle_build_driver(
        parent_state["driver"], parent_compiler, parent_lib, "rc-parent",
    )
    child_driver_clif, child_driver = cle_build_driver(
        fixture("current/multi_compile_driver.talma"), COMPILER, ROOT / "current" / "lib", "rc-child",
    )
    require(parent_driver_clif.stat().st_size == 2515741
            and digest(parent_driver_clif.read_bytes()) ==
            "e590386ed9121a798210cd7f7bbec6ab9924706e961469b65bfab1a672e8710c",
            "rc-scratch-lifetime: parent driver CLIF changed")
    require(child_driver_clif.stat().st_size == 2699574
            and digest(child_driver_clif.read_bytes()) ==
            "b48b5b5651cad52608dfed4a1700316f8b04696d679ac825432104029463fa27",
            "rc-scratch-lifetime: child driver CLIF changed")
    direct_clif, _ = compile_fixture("current/k14_select_probe.talma", "rc-mc-direct", link=False)
    direct_bytes = direct_clif.read_bytes()
    parent_cycles_1 = rc_run_driver_cycles(parent_driver, 6, "rc-parent", direct_bytes)
    parent_cycles_2 = rc_run_driver_cycles(parent_driver, 6, "rc-parent-2", direct_bytes)
    child_cycles_1 = rc_run_driver_cycles(child_driver, 6, "rc-child", direct_bytes)
    child_cycles_2 = rc_run_driver_cycles(child_driver, 6, "rc-child-2", direct_bytes)

    def rc_cycle_signature(cycles: dict[int, dict[str, int]]) -> dict[int, dict[str, int]]:
        return {
            cycle: {key: value for key, value in row.items() if key != "peak_rss_kib"}
            for cycle, row in cycles.items()
        }

    require(rc_cycle_signature(parent_cycles_1) == rc_cycle_signature(parent_cycles_2)
            and rc_cycle_signature(child_cycles_1) == rc_cycle_signature(child_cycles_2),
            "rc-scratch-lifetime: multi-compile two-run allocation mismatch")
    for side, cycles in (("parent", parent_cycles_1), ("child", child_cycles_1)):
        growth_blocks = cycles[1]["live"] - cycles[0]["live"]
        growth_bytes = cycles[1]["live_requested_bytes"] - cycles[0]["live_requested_bytes"]
        require((growth_blocks, growth_bytes) == (8721, 312672),
                f"rc-scratch-lifetime: {side} per-cycle growth {(growth_blocks, growth_bytes)}")
    for cycle in range(1, 7):
        require(child_cycles_1[cycle]["live"] > child_cycles_1[cycle - 1]["live"]
                and (child_cycles_1[cycle]["live_requested_bytes"]
                     > child_cycles_1[cycle - 1]["live_requested_bytes"])
                and (child_cycles_1[cycle]["peak_requested_bytes"]
                     > child_cycles_1[cycle - 1]["peak_requested_bytes"]),
                f"rc-scratch-lifetime: child growth/peak did not rise at cycle {cycle}")
    positive("rc-multi-compile-n6")

    valgrind = shutil.which("valgrind")
    require(valgrind is not None, "rc-scratch-lifetime: valgrind is required")
    probe_log = SCRATCH / "rc-vg-probe.log"
    probe_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={probe_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(probe_vg.returncode == 0, f"rc-scratch-lifetime valgrind probe: rc={probe_vg.returncode}")
    probe_log_text = probe_log.read_bytes() if probe_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in probe_log_text and b"Invalid " not in probe_log_text,
            "rc-scratch-lifetime valgrind probe: errors reported")
    require(digest(probe_vg.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            "rc-scratch-lifetime valgrind probe: output differs")
    positive("rc-valgrind-probe")

    vg_dir = SCRATCH / "rc-vg-cycles"
    if vg_dir.exists():
        shutil.rmtree(vg_dir)
    vg_dir.mkdir()
    driver_log = SCRATCH / "rc-vg-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(vg_dir)
    driver_vg = run_command([
        valgrind, "--leak-check=no", "--error-exitcode=99", f"--log-file={driver_log}",
        str(child_driver), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(driver_vg.returncode == 0, f"rc-scratch-lifetime valgrind driver: rc={driver_vg.returncode}")
    driver_log_text = driver_log.read_bytes() if driver_log.is_file() else b""
    require(b"ERROR SUMMARY: 0 errors" in driver_log_text and b"Invalid " not in driver_log_text,
            "rc-scratch-lifetime valgrind driver: invalid access reported")
    vg_cycles = sorted(vg_dir.glob("cycle_*.clif"))
    require(len(vg_cycles) == 3
            and all(path.read_bytes() == direct_bytes for path in vg_cycles),
            "rc-scratch-lifetime valgrind driver: cycle outputs missing or differing")
    positive("rc-valgrind-driver2")

    parent_full_log = SCRATCH / "rc-vg-full-parent-probe.log"
    parent_full = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={parent_full_log}",
        str(parent_compiler), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(parent_full.returncode == 0,
            f"rc-scratch-lifetime full parent probe: rc={parent_full.returncode}")
    child_full_log = SCRATCH / "rc-vg-full-child-probe.log"
    child_full = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={child_full_log}",
        str(COMPILER), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT)
    require(child_full.returncode == 0,
            f"rc-scratch-lifetime full child probe: rc={child_full.returncode}")
    require(digest(parent_full.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
            and digest(child_full.stdout) == "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
            "rc-scratch-lifetime full probe: output differs")
    parent_full_text = parent_full_log.read_bytes() if parent_full_log.is_file() else b""
    child_full_text = child_full_log.read_bytes() if child_full_log.is_file() else b""
    require(b"definitely lost:" in parent_full_text and b"indirectly lost:" in parent_full_text
            and b"Invalid " not in parent_full_text,
            "rc-scratch-lifetime full parent probe: summary/invalid access missing")
    require(b"definitely lost:" in child_full_text and b"indirectly lost:" in child_full_text
            and b"Invalid " not in child_full_text,
            "rc-scratch-lifetime full child probe: summary/invalid access missing")
    parent_loss_bytes, parent_loss_blocks = lp_valgrind_loss_totals(parent_full_text, "parent probe")
    child_loss_bytes, child_loss_blocks = lp_valgrind_loss_totals(child_full_text, "child probe")
    require((parent_loss_bytes, parent_loss_blocks) == (312704, 8722)
            and (child_loss_bytes, child_loss_blocks) == (312704, 8722),
            f"rc-scratch-lifetime full probe totals: parent={(parent_loss_bytes, parent_loss_blocks)} child={(child_loss_bytes, child_loss_blocks)}")
    require(parent_loss_bytes - child_loss_bytes == 0
            and parent_loss_blocks - child_loss_blocks == 0,
            f"rc-scratch-lifetime full probe reduction mismatch: {(parent_loss_bytes - child_loss_bytes, parent_loss_blocks - child_loss_blocks)}")
    full_dir = SCRATCH / "rc-vg-full-cycles"
    if full_dir.exists():
        shutil.rmtree(full_dir)
    full_dir.mkdir()
    full_driver_log = SCRATCH / "rc-vg-full-driver2.log"
    env = os.environ.copy()
    env["TALMA_MC_MAX_CYCLE"] = "2"
    env["TALMA_MC_DIR"] = str(full_dir)
    full_driver = run_command([
        valgrind, "--leak-check=full", "--show-leak-kinds=all",
        f"--log-file={full_driver_log}",
        str(child_driver), "-I", "current/lib", "tests/fixtures/current/k14_select_probe.talma",
    ], cwd=ROOT, env=env)
    require(full_driver.returncode == 0,
            f"rc-scratch-lifetime full driver: rc={full_driver.returncode}")
    full_driver_text = full_driver_log.read_bytes() if full_driver_log.is_file() else b""
    require(b"definitely lost:" in full_driver_text and b"indirectly lost:" in full_driver_text
            and b"Invalid " not in full_driver_text,
            "rc-scratch-lifetime full driver: summary/invalid access missing")
    driver_loss_bytes, driver_loss_blocks = lp_valgrind_loss_totals(full_driver_text, "driver")
    require((driver_loss_bytes, driver_loss_blocks) == (938016, 26163),
            f"rc-scratch-lifetime full driver totals: {(driver_loss_bytes, driver_loss_blocks)}")
    full_cycles = sorted(full_dir.glob("cycle_*.clif"))
    require(len(full_cycles) == 3
            and all(path.read_bytes() == direct_bytes for path in full_cycles),
            "rc-scratch-lifetime full driver: cycle outputs missing or differing")
    positive("rc-valgrind-full-summaries")

    free_old = (
        "(defn rcFreeOwnedGo ((lst i64) (i i64) (n i64)) i64\n"
        "  (if (icmpEq i n)\n"
        "      0\n"
        "      (let e (listGet lst i)\n"
        "        (let _ (free e)\n"
        "          (rcFreeOwnedGo lst (iadd i 1) n)))))"
    )
    free_nofree = (
        "(defn rcFreeOwnedGo ((lst i64) (i i64) (n i64)) i64\n"
        "  (if (icmpEq i n)\n"
        "      0\n"
        "      (let e (listGet lst i)\n"
        "        (let _ 0\n"
        "          (rcFreeOwnedGo lst (iadd i 1) n)))))"
    )
    free_double = (
        "(defn rcFreeOwnedGo ((lst i64) (i i64) (n i64)) i64\n"
        "  (if (icmpEq i n)\n"
        "      0\n"
        "      (let e (listGet lst i)\n"
        "        (let _ (let _ (free e) (free e))\n"
        "          (rcFreeOwnedGo lst (iadd i 1) n)))))"
    )
    borrow_add_old = (
        "(defn borrowEnvAdd ((be i64) (np i64) (nl i64) (owner i64)) i64\n"
        "  (rcOwnerPush owner (tuple be np nl)))"
    )
    borrow_add_stale = (
        "(defn borrowEnvAdd ((be i64) (np i64) (nl i64) (owner i64)) i64\n"
        "  (let cell (rcOwnerPush owner (tuple be np nl))\n"
        "    (let _ (free cell)\n"
        "      cell)))"
    )
    order_old = (
        "                      (let newDefns (crwDefns oldDefns 0 (listLen oldDefns)\n"
        "                                              (listNew 16) fns data borrows vt transmutes aliasMode activeCell owner)\n"
        "                        (let _ (rcFreeOwned owner)\n"
        "                          (let _ (freeBorrowSigs borrows)\n"
        "                            (let _ (free activeCell)\n"
        "                              (program fns data newDefns)))))))))))))))"
    )
    order_new = (
        "                      (let _ (rcFreeOwned owner)\n"
        "                        (let newDefns (crwDefns oldDefns 0 (listLen oldDefns)\n"
        "                                                (listNew 16) fns data borrows vt transmutes aliasMode activeCell owner)\n"
        "                          (let _ (freeBorrowSigs borrows)\n"
        "                            (let _ (free activeCell)\n"
        "                              (program fns data newDefns)))))))))))))))"
    )

    mutant = fault_compiler_edits([
        ("lib/cmp/rc.talma", free_old, free_nofree),
    ], "rc-fault-nofree")
    nofree_run, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/rc-scratch/positive.talma",
    ], "rc-fault-nofree")
    require(nofree_run.stdout == child_clif.read_bytes(),
            "rc-scratch-lifetime fault-nofree: output differs")
    require(totals == {
        "malloc": 4031, "free": 401, "live": 3630, "invalid_free": 0, "double_free": 0,
        "requested_bytes": 232848, "freed_requested_bytes": 99848,
        "live_requested_bytes": 133000, "peak_live_requested_bytes": 210544,
    }, f"rc-fault-nofree: mutant counts {totals}")
    require(rc_target_live_symbols(mutant, SCRATCH / "cl-report-rc-fault-nofree")
            == expected_pos_classes,
            "rc-fault-nofree: mutant rc-scratch attribution changed")
    fault("rc-fault-nofree")

    mutant = fault_compiler_edits([
        ("lib/cmp/rc.talma", free_old, free_double),
    ], "rc-fault-double")
    double_run, totals = cl_interposed_run([
        str(mutant), "-I", "current/lib", "tests/fixtures/rc-scratch/positive.talma",
    ], "rc-fault-double")
    require(double_run.stdout == child_clif.read_bytes(),
            "rc-scratch-lifetime fault-double: output differs")
    require(totals == {
        "malloc": 4031, "free": 408, "live": 3623, "invalid_free": 0, "double_free": 7,
        "requested_bytes": 232848, "freed_requested_bytes": 100016,
        "live_requested_bytes": 132832, "peak_live_requested_bytes": 210376,
    }, f"rc-fault-double: mutant counts {totals}")
    double_log = SCRATCH / "rc-vg-double.log"
    double_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={double_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/rc-scratch/positive.talma",
    ], cwd=ROOT)
    double_text = double_log.read_bytes() if double_log.is_file() else b""
    require(double_proc.returncode != 0 and re.search(rb"Invalid free", double_text) is not None,
            "rc-fault-double: Valgrind did not reject invalid free")
    fault("rc-fault-double")

    mutant = fault_compiler_edits([
        ("lib/cmp/rc.talma", borrow_add_old, borrow_add_stale),
    ], "rc-fault-stale")
    stale_log = SCRATCH / "rc-vg-stale.log"
    stale_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={stale_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/rc-scratch/positive.talma",
    ], cwd=ROOT)
    stale_text = stale_log.read_bytes() if stale_log.is_file() else b""
    require(stale_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", stale_text) is not None,
            "rc-fault-stale: Valgrind did not reject invalid access")
    fault("rc-fault-stale")

    mutant = fault_compiler_edits([
        ("lib/cmp/rc.talma", order_old, order_new),
    ], "rc-fault-order")
    order_log = SCRATCH / "rc-vg-order.log"
    order_proc = run_command([
        valgrind, "--leak-check=full", "--error-exitcode=99", f"--log-file={order_log}",
        str(mutant), "-I", "current/lib", "tests/fixtures/rc-scratch/positive.talma",
    ], cwd=ROOT)
    order_text = order_log.read_bytes() if order_log.is_file() else b""
    require(order_proc.returncode != 0
            and re.search(rb"Invalid (read|write)", order_text) is not None,
            "rc-fault-order: Valgrind did not reject invalid access")
    fault("rc-fault-order")




def suite_trusted_boundary() -> None:
    marker_diag = "trusted marker must be the first top-level form and appear once"
    ptr_module = "raw pointer type requires trusted module: ptr in module "

    clif, binary = compile_fixture("trusted-boundary/marked_positive.talma", "tb-marked-positive")
    assert binary is not None
    proc = run_command([str(binary)])
    require(clif.stat().st_size > 0 and proc.returncode == 0 and proc.stdout == b"tb ok\n",
            f"trusted-boundary marked positive: rc={proc.returncode} out={proc.stdout!r}")
    positive("tb-marked-positive-run")

    _, kbin = compile_fixture("current/k14_select_probe.talma", "tb-allowance-raw")
    assert kbin is not None
    kproc = run_command([str(kbin)])
    require(kproc.returncode == 0 and kproc.stdout == b"K14 PROBE\n",
            f"trusted-boundary allowance raw fixture: rc={kproc.returncode} out={kproc.stdout!r}")
    positive("tb-allowance-raw-fixture")

    _, pbin = compile_fixture("trusted-boundary/pointer_free.talma", "tb-pointer-free")
    assert pbin is not None
    pproc = run_command([str(pbin)])
    require(pproc.returncode == 0 and pproc.stdout == b"",
            f"trusted-boundary pointer-free unmarked: rc={pproc.returncode} out={pproc.stdout!r}")
    positive("tb-pointer-free-unmarked")

    _, npbin = compile_fixture("trusted-boundary/nonptr_paths_positive.talma", "tb-nonptr-paths")
    assert npbin is not None
    npproc = run_command([str(npbin)])
    require(npproc.returncode == 0 and npproc.stdout == b"",
            f"trusted-boundary nonptr paths: rc={npproc.returncode} out={npproc.stdout!r}")
    positive("tb-nonptr-paths-positive")

    for rel, tag in (
        ("non_first_marker.talma", "tb-non-first-marker"),
        ("duplicate_marker.talma", "tb-duplicate-marker"),
        ("nested_marker.talma", "tb-nested-marker"),
        ("nested_marker_raw.talma", "tb-nested-marker-raw"),
        ("nonzero_arity_marker.talma", "tb-nonzero-arity-marker"),
    ):
        expect_compile_error(f"trusted-boundary/{rel}", tag, marker_diag)

    for rel, tag in (
        ("non_first_marker.talma", "tb-stdin-non-first-marker"),
        ("duplicate_marker.talma", "tb-stdin-duplicate-marker"),
        ("nested_marker.talma", "tb-stdin-nested-marker"),
        ("nonzero_arity_marker.talma", "tb-stdin-nonzero-arity-marker"),
    ):
        proc = run_command([str(COMPILER)], input_data=fixture(f"trusted-boundary/{rel}").read_bytes())
        require(proc.returncode != 0 and marker_diag.encode() in proc.stderr and not proc.stdout,
                f"{tag}: rc={proc.returncode} err={proc.stderr[:200]!r}")
        positive(tag)

    for rel, tag in (
        ("raw_ptr_param.talma", "tb-raw-ptr-param"),
        ("raw_ptr_return.talma", "tb-raw-ptr-return"),
        ("raw_ptr_data.talma", "tb-raw-ptr-data"),
        ("raw_ptr_fntype.talma", "tb-raw-ptr-fntype"),
        ("raw_ptr_nested_fntype.talma", "tb-raw-ptr-nested-fntype"),
        ("raw_ptr_fntype_ret.talma", "tb-raw-ptr-fntype-ret"),
    ):
        expect_compile_error(
            f"trusted-boundary/{rel}", tag,
            ptr_module + f"tests/fixtures/trusted-boundary/{rel}",
        )

    expect_compile_error("trusted-boundary/pointer_arithmetic_add.talma",
                         "tb-pointer-arith-add", "pointer arithmetic requires trusted module: iadd")
    expect_compile_error("trusted-boundary/pointer_arithmetic_sub.talma",
                         "tb-pointer-arith-sub", "pointer arithmetic requires trusted module: isub")
    for rel, tag in (
        ("pointer_arithmetic_match_binder.talma", "tb-pointer-arith-match-binder"),
        ("pointer_arithmetic_destructure_let.talma", "tb-pointer-arith-destructure-let"),
        ("pointer_arithmetic_getfield.talma", "tb-pointer-arith-getfield"),
        ("pointer_arithmetic_getfield_nested.talma", "tb-pointer-arith-getfield-nested"),
    ):
        expect_compile_error(f"trusted-boundary/{rel}", tag,
                             "pointer arithmetic requires trusted module: iadd")

    for op in ("loadI8", "loadI32", "loadI64", "loadPtr",
               "storeI8", "storeI32", "storeI64", "storePtr"):
        expect_compile_error(f"trusted-boundary/raw_{op}.talma", f"tb-raw-{op}",
                             f"raw memory operation requires trusted module: {op}")

    expect_compile_error("trusted-boundary/addr_of.talma",
                         "tb-addr-of", "addrOf requires trusted module")
    expect_compile_error("trusted-boundary/extern_decl.talma",
                         "tb-extern-decl", "extern declaration requires trusted module: foo")
    expect_compile_error("trusted-boundary/extern_call.talma",
                         "tb-extern-call", "extern call requires trusted module: foo")
    expect_compile_error("trusted-boundary/prelude_exit_call.talma",
                         "tb-prelude-exit-call", "extern call requires trusted module: exit")
    expect_compile_error("trusted-boundary/prelude_memcpy_call.talma",
                         "tb-prelude-memcpy-call", "extern call requires trusted module: memcpy")
    expect_compile_error("trusted-boundary/malloc_call.talma",
                         "tb-malloc-call", "allocator call requires trusted module: malloc")
    expect_compile_error("trusted-boundary/free_call.talma",
                         "tb-free-call", "allocator call requires trusted module: free")

    for op in ("stringCopy", "stringCopyValid", "bytesValid",
               "utf8Encode", "formatInt", "formatScalar"):
        expect_compile_error(f"trusted-boundary/raw_builtin_{op}.talma", f"tb-raw-builtin-{op}",
                             f"raw builtin requires trusted module: {op}")

    # Fire-on-fault contrast: an outside-allowance module with a raw form rejects,
    # while an existing allowance raw fixture still compiles unchanged.
    outside = compile_proc("trusted-boundary/raw_ptr_param.talma")
    require(outside.returncode != 0
            and (ptr_module + "tests/fixtures/trusted-boundary/raw_ptr_param.talma").encode() in outside.stderr
            and not outside.stdout,
            f"tb-outside-allowance-raw: rc={outside.returncode} err={outside.stderr[:200]!r}")
    fault("tb-outside-allowance-raw-rejects")
    allowance = compile_proc("current/k14_select_probe.talma")
    require(allowance.returncode == 0 and allowance.stdout and not allowance.stderr,
            f"tb-allowance-module-compiles: rc={allowance.returncode}")
    fault("tb-allowance-module-compiles")

    raw_stdin = run_command(
        [str(COMPILER)], input_data=fixture("trusted-boundary/stdin_raw.talma").read_bytes())
    require(raw_stdin.returncode != 0
            and b"extern declaration requires trusted module: exit" in raw_stdin.stderr
            and not raw_stdin.stdout,
            f"tb-stdin-raw-reject: rc={raw_stdin.returncode} err={raw_stdin.stderr[:200]!r}")
    positive("tb-stdin-raw-reject")
    prelude_stdin = run_command(
        [str(COMPILER)], input_data=fixture("trusted-boundary/prelude_exit_call.talma").read_bytes())
    require(prelude_stdin.returncode != 0
            and b"extern call requires trusted module: exit" in prelude_stdin.stderr
            and not prelude_stdin.stdout,
            f"tb-stdin-prelude-exit-reject: rc={prelude_stdin.returncode} err={prelude_stdin.stderr[:200]!r}")
    positive("tb-stdin-prelude-exit-reject")
    marked_stdin = run_command(
        [str(COMPILER)],
        input_data=b"(trusted)\n" + fixture("trusted-boundary/stdin_raw.talma").read_bytes())
    require(marked_stdin.returncode == 0 and marked_stdin.stdout and not marked_stdin.stderr,
            f"tb-stdin-marked-positive: rc={marked_stdin.returncode} err={marked_stdin.stderr[:200]!r}")
    positive("tb-stdin-marked-positive")

    raw_ptr_bytes = fixture("trusted-boundary/raw_ptr_param.talma").read_bytes()
    for fake in ("literal_search.talma", "s4-w4-bjq.talma", "single_250.talma", "checked_copy.talma"):
        fake_path = SCRATCH / fake
        fake_path.write_bytes(raw_ptr_bytes)
        proc = run_command([str(COMPILER), *include_args(), str(fake_path)])
        require(proc.returncode != 0
                and b"raw pointer type requires trusted module: ptr in module " in proc.stderr
                and not proc.stdout,
                f"tb-outside-unique-{fake}: rc={proc.returncode} err={proc.stderr[:200]!r}")
        positive(f"tb-outside-unique-{fake}")
    mod_fake = SCRATCH / "mod_10" / "main.talma"
    mod_fake.parent.mkdir(parents=True, exist_ok=True)
    mod_fake.write_bytes(raw_ptr_bytes)
    mod_proc = run_command([str(COMPILER), *include_args(), str(mod_fake)])
    require(mod_proc.returncode != 0
            and b"raw pointer type requires trusted module: ptr in module " in mod_proc.stderr
            and not mod_proc.stdout,
            f"tb-outside-unique-mod_10: rc={mod_proc.returncode} err={mod_proc.stderr[:200]!r}")
    positive("tb-outside-unique-mod_10")

    # Compiler mutants: each builds, accepts its target fixture, and the
    # unmutated child rejects the same fixture with the named diagnostic.
    ptr_old = "(mlDieTrustedName (sLine t) (sCol t) (addrOf mlErrRawPtrPrefix) kp kl)"
    mutant = fault_compiler_edits([("lib/cmp/loader.talma", ptr_old, "0")], "tb-mutant-raw-ptr")
    accepted = compile_proc("trusted-boundary/raw_ptr_param.talma", compiler=mutant)
    rejected = compile_proc("trusted-boundary/raw_ptr_param.talma")
    require(accepted.returncode == 0 and accepted.stdout and not accepted.stderr,
            f"tb-mutant-raw-ptr: mutant did not accept rc={accepted.returncode} err={accepted.stderr[:120]!r}")
    require(rejected.returncode != 0
            and (ptr_module + "tests/fixtures/trusted-boundary/raw_ptr_param.talma").encode() in rejected.stderr,
            f"tb-mutant-raw-ptr: unmutated child did not reject rc={rejected.returncode}")
    nested_accepted = compile_proc("trusted-boundary/raw_ptr_nested_fntype.talma", compiler=mutant)
    nested_rejected = compile_proc("trusted-boundary/raw_ptr_nested_fntype.talma")
    require(nested_accepted.returncode == 0 and nested_accepted.stdout and not nested_accepted.stderr,
            f"tb-mutant-raw-ptr-nested: mutant did not accept rc={nested_accepted.returncode} err={nested_accepted.stderr[:120]!r}")
    require(nested_rejected.returncode != 0
            and (ptr_module + "tests/fixtures/trusted-boundary/raw_ptr_nested_fntype.talma").encode() in nested_rejected.stderr,
            f"tb-mutant-raw-ptr-nested: unmutated child did not reject rc={nested_rejected.returncode}")
    fault("tb-mutant-remove-unmarked-raw-ptr-rejection")

    marker_old = "(iand (icmpEq i 0)\n                        (iand (icmpEq (loadI64 (iadd form 24)) 1)\n                              (icmpEq trust 0)))"
    marker_new = "(iand 1\n                        (iand (icmpEq (loadI64 (iadd form 24)) 1)\n                              (icmpEq trust 0)))"
    mutant = fault_compiler_edits([("lib/cmp/loader.talma", marker_old, marker_new)], "tb-mutant-marker")
    accepted = compile_proc("trusted-boundary/non_first_marker.talma", compiler=mutant)
    rejected = compile_proc("trusted-boundary/non_first_marker.talma")
    require(accepted.returncode == 0 and accepted.stdout and not accepted.stderr,
            f"tb-mutant-marker: mutant did not accept rc={accepted.returncode} err={accepted.stderr[:120]!r}")
    require(rejected.returncode != 0 and marker_diag.encode() in rejected.stderr,
            f"tb-mutant-marker: unmutated child did not reject rc={rejected.returncode}")
    fault("tb-mutant-accept-non-first-marker")

    builtin_old = "(mlDie (sLine node) (sCol node) (addrOf mlErrRawBuiltin) hp hl)"
    mutant = fault_compiler_edits([("lib/cmp/loader.talma", builtin_old, "0")], "tb-mutant-raw-builtin")
    accepted = compile_proc("trusted-boundary/raw_builtin_stringCopy.talma", compiler=mutant)
    rejected = compile_proc("trusted-boundary/raw_builtin_stringCopy.talma")
    require(accepted.returncode == 0 and accepted.stdout and not accepted.stderr,
            f"tb-mutant-raw-builtin: mutant did not accept rc={accepted.returncode} err={accepted.stderr[:120]!r}")
    require(rejected.returncode != 0
            and b"raw builtin requires trusted module: stringCopy" in rejected.stderr,
            f"tb-mutant-raw-builtin: unmutated child did not reject rc={rejected.returncode}")
    fault("tb-mutant-admit-raw-builtin")

    match_old = "(let e (mlNsFindValue mod vp vl)"
    mutant = fault_compiler_edits([("lib/cmp/loader.talma", match_old, "(let e 0")], "tb-mutant-match-binder")
    accepted = compile_proc("trusted-boundary/pointer_arithmetic_match_binder.talma", compiler=mutant)
    rejected = compile_proc("trusted-boundary/pointer_arithmetic_match_binder.talma")
    require(accepted.returncode == 0 and accepted.stdout and not accepted.stderr,
            f"tb-mutant-match-binder: mutant did not accept rc={accepted.returncode} err={accepted.stderr[:120]!r}")
    require(rejected.returncode != 0
            and b"pointer arithmetic requires trusted module: iadd" in rejected.stderr,
            f"tb-mutant-match-binder: unmutated child did not reject rc={rejected.returncode}")
    fault("tb-mutant-match-pattern-provenance")

    tuple_old = "(mlRawRegAlloc (tuple elem rest))"
    mutant = fault_compiler_edits([("lib/cmp/loader.talma", tuple_old, "0")], "tb-mutant-tuple-shape")
    for rel, tag in (
        ("pointer_arithmetic_destructure_let.talma", "tb-mutant-tuple-destructure"),
        ("pointer_arithmetic_getfield.talma", "tb-mutant-tuple-getfield"),
    ):
        accepted = compile_proc(f"trusted-boundary/{rel}", compiler=mutant)
        rejected = compile_proc(f"trusted-boundary/{rel}")
        require(accepted.returncode == 0 and accepted.stdout and not accepted.stderr,
                f"{tag}: mutant did not accept rc={accepted.returncode} err={accepted.stderr[:120]!r}")
        require(rejected.returncode != 0
                and b"pointer arithmetic requires trusted module: iadd" in rejected.stderr,
                f"{tag}: unmutated child did not reject rc={rejected.returncode}")
    fault("tb-mutant-tuple-provenance")

    prelude_old = "(mlDie (sLine node) (sCol node) (addrOf mlErrExternCall) hp hl)"
    mutant = fault_compiler_edits([("lib/cmp/loader.talma", prelude_old, "0")], "tb-mutant-prelude-extern")
    for rel, tag, diag in (
        ("prelude_exit_call.talma", "tb-mutant-prelude-exit", b"extern call requires trusted module: exit"),
        ("prelude_memcpy_call.talma", "tb-mutant-prelude-memcpy", b"extern call requires trusted module: memcpy"),
    ):
        accepted = compile_proc(f"trusted-boundary/{rel}", compiler=mutant)
        rejected = compile_proc(f"trusted-boundary/{rel}")
        require(accepted.returncode == 0 and accepted.stdout and not accepted.stderr,
                f"{tag}: mutant did not accept rc={accepted.returncode} err={accepted.stderr[:120]!r}")
        require(rejected.returncode != 0 and diag in rejected.stderr,
                f"{tag}: unmutated child did not reject rc={rejected.returncode}")
    fault("tb-mutant-prelude-extern-call")



def suite_trusted_boundary_b1() -> None:
    entry_diag = "entry argv may flow only to argIntoBuffer"
    ptr_module = "raw pointer type requires trusted module: ptr in module "
    work = SCRATCH / "b1-work"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    (work / "sub.txt").write_bytes(b"abc")
    env = bytes_env({
        b"B1_VAL": b"hello",
        b"B1_EMPTY": b"",
        b"B1_GUARD": b"abcd",
    })

    # Pointer-free checked API positive behavior and Result mapping.
    expect_run("trusted-boundary-b1/b1_apis_positive.talma", "b1-apis-positive",
               stdout=b"b1 ok\n")
    expect_run("trusted-boundary-b1/b1_arg_into_positive.talma", "b1-arg-into-positive",
               args=["hello"], stdout=b"hello")
    expect_run("trusted-boundary-b1/b1_arg_into_errors.talma", "b1-arg-into-errors",
               args=["abcdef"])
    expect_run("trusted-boundary-b1/b1_fallible_io.talma", "b1-fallible-io",
               cwd=work)
    expect_run("trusted-boundary-b1/b1_fallible_env.talma", "b1-fallible-env",
               env=env)
    expect_run("trusted-boundary-b1/b1_fallible_path.talma", "b1-fallible-path")
    expect_run("trusted-boundary-b1/b1_fallible_statdir.talma", "b1-fallible-statdir",
               cwd=work)

    # Platform mirror pointer-free replacements.
    plat_work = SCRATCH / "b1-plat-work"
    if plat_work.exists():
        shutil.rmtree(plat_work)
    plat_work.mkdir(parents=True)
    (plat_work / "sub.txt").write_bytes(b"abc")
    for name, cwd_run, run_env, args in (
        ("b1_plat_io", plat_work, None, None),
        ("b1_plat_env", None, env, None),
        ("b1_plat_path", None, None, None),
        ("b1_plat_statdir", plat_work, None, None),
    ):
        _, binary = compile_fixture(
            f"trusted-boundary-b1/{name}.talma", f"b1-{name}-plat",
            extra=PLATFORM_EXTRA,
        )
        assert binary is not None
        proc = run_command([str(binary), *(args or [])], cwd=cwd_run, env=run_env)
        require(proc.returncode == 0, f"b1-{name}-platform: rc={proc.returncode}")
        positive(f"b1-{name}-platform")

    # Traps with exit-136 semantics.
    trap_names = [
        "b1_trap_new_filled_neg_cap",
        "b1_trap_new_filled_big_cap",
        "b1_trap_new_filled_fill_neg",
        "b1_trap_new_filled_fill_big",
        "b1_trap_arr_fill_neg",
        "b1_trap_arr_fill_big",
        "b1_trap_append_buffer_off_neg",
        "b1_trap_append_buffer_n_neg",
        "b1_trap_append_buffer_off_gt",
        "b1_trap_append_buffer_n_gt",
        "b1_trap_append_buffer_zero_off_gt",
        "b1_trap_append_buffer_overflow",
        "b1_trap_append_view_overflow",
    ]
    for name in trap_names:
        expect_run(f"trusted-boundary-b1/{name}.talma", f"b1-{name}", rc=136)

    # Guard-page positives and guard-before-trap arms.
    _, guard_bin, guard_proc = expect_run(
        "trusted-boundary-b1/b1_guard_page.talma", "b1-guard-page",
        env=env, input_data=b"WXYZ",
    )
    require(guard_proc.stdout == b"WWWWWWWWWWWWWWWWguard ok\n",
            f"b1-guard-page: stdout={guard_proc.stdout!r}")
    expect_run("trusted-boundary-b1/b1_guard_trap_append.talma",
               "b1-guard-trap-append", rc=136)
    expect_run("trusted-boundary-b1/b1_guard_trap_arrfill.talma",
               "b1-guard-trap-arrfill", rc=136)

    # Entry-boundary exception positives and compile-fail arms.
    expect_run("trusted-boundary-b1/b1_alias_append_positive.talma",
               "b1-alias-append-positive")
    expect_run("trusted-boundary-b1/entry_allowed.talma", "b1-entry-allowed")
    expect_run("trusted-boundary-b1/entry_empty_main.talma", "b1-entry-empty-main")
    for rel, tag, diag in (
        ("entry_argv_alias.talma", "b1-entry-alias", entry_diag),
        ("entry_argv_tuple.talma", "b1-entry-tuple", entry_diag),
        ("entry_argv_return.talma", "b1-entry-return", entry_diag),
        ("entry_argv_condition.talma", "b1-entry-condition", entry_diag),
        ("entry_argv_pass.talma", "b1-entry-pass", entry_diag),
        ("entry_argv_closure.talma", "b1-entry-closure", entry_diag),
        ("entry_argv_wrong_pos.talma", "b1-entry-wrong-pos", entry_diag),
        ("entry_argv_local_shadow.talma", "b1-entry-local-shadow", entry_diag),
        ("entry_argv_let_shadow.talma", "b1-entry-let-shadow", entry_diag),
        ("entry_argv_nested_shadow.talma", "b1-entry-nested-shadow", entry_diag),
        ("entry_argv_lambda_param_shadow.talma", "b1-entry-lambda-param-shadow", entry_diag),
        ("entry_argv_match_binder_shadow.talma", "b1-entry-match-binder-shadow", entry_diag),
        ("entry_argv_raw_load.talma", "b1-entry-raw-load",
         "raw memory operation requires trusted module: loadI8"),
        ("entry_argv_ptr_arith.talma", "b1-entry-ptr-arith",
         "pointer arithmetic requires trusted module: iadd"),
        ("entry_argv_nonmain_ptr.talma", "b1-entry-nonmain-ptr",
         ptr_module + "tests/fixtures/trusted-boundary-b1/entry_argv_nonmain_ptr.talma"),
        ("entry_badmain_extra_ptr.talma", "b1-entry-badmain-extra",
         ptr_module + "tests/fixtures/trusted-boundary-b1/entry_badmain_extra_ptr.talma"),
        ("entry_badmain_ptr_ret.talma", "b1-entry-badmain-ret",
         ptr_module + "tests/fixtures/trusted-boundary-b1/entry_badmain_ptr_ret.talma"),
    ):
        expect_compile_error(f"trusted-boundary-b1/{rel}", tag, diag)

    # Safe workloads compile unmarked and without raw forms after allowance removal.
    workloads = ("dir_walk", "expr_interp", "json_filter", "literal_search", "sort_map")
    safe_sources = {}
    safe_binaries = {}
    for name in workloads:
        source = ROOT / "benchmarks" / "workloads" / name / "safe" / f"{name}.talma"
        safe_sources[name] = source
        clif, binary = compile_source(source, f"b1-safe-{name}", link=True)
        assert binary is not None and clif.stat().st_size > 0
        safe_binaries[name] = binary
        positive(f"b1-safe-{name}-compiles-unmarked")

    # Fire-on-fault: re-adding a raw form to a safe workload copy rejects.
    raw_readd = SCRATCH / "b1-safe-raw-readd.talma"
    raw_source = safe_sources["literal_search"].read_bytes()
    raw_readd.write_bytes(raw_source + b"\n(bytes b1raw \"x\")\n(defn b1RawReadd () i64 (let p (addrOf b1raw) (loadI8 p)))\n")
    proc = run_command([str(COMPILER), *include_args(), str(raw_readd)])
    require(proc.returncode != 0
            and b"addrOf requires trusted module" in proc.stderr
            and not proc.stdout,
            f"b1-safe-raw-readd: rc={proc.returncode} err={proc.stderr[:200]!r}")
    fault("b1-safe-raw-readd-rejects")

    # Compiler mutant disabling the entry-boundary restriction is rejected by its arm.
    entry_off = fault_compiler_edits(
        [("lib/cmp/loader.talma", "(icmpEq vshape 100)", "0")],
        "b1-entry-off",
    )
    accepted = compile_proc("trusted-boundary-b1/entry_argv_alias.talma",
                            compiler=entry_off)
    rejected = compile_proc("trusted-boundary-b1/entry_argv_alias.talma")
    require(accepted.returncode == 0 and accepted.stdout and not accepted.stderr,
            f"b1-entry-mutant: mutant did not accept rc={accepted.returncode} err={accepted.stderr[:120]!r}")
    require(rejected.returncode != 0 and entry_diag.encode() in rejected.stderr,
            f"b1-entry-mutant: unmutated child did not reject rc={rejected.returncode}")
    fault("b1-mutant-entry-restriction-disabled")

    # Fire-on-fault: restoring the old existing-binding check lets a nested,
    # lambda-parameter, or match-binder local shadow bypass the entry guard.
    shadow_old = "(if (iand (icmpEq shape 0) (icmpEq (mlArgIntoBufferNameP p l) 1))"
    shadow_new = (
        "(if (iand (icmpEq shape 0) (iand (icmpEq (mlArgIntoBufferNameP p l) 1) "
        "(icmpEq (mlEnvFind env p l) 0)))"
    )
    shadow_off = fault_compiler_edits(
        [("lib/cmp/loader.talma", shadow_old, shadow_new)],
        "b1-shadow-off",
    )
    for rel, tag, must_accept in (
        ("entry_argv_nested_shadow.talma", "b1-entry-mutant-nested-shadow", True),
        ("entry_argv_lambda_param_shadow.talma", "b1-entry-mutant-lambda-shadow", True),
        ("entry_argv_match_binder_shadow.talma", "b1-entry-mutant-match-shadow", False),
    ):
        accepted = compile_proc(f"trusted-boundary-b1/{rel}", compiler=shadow_off)
        rejected = compile_proc(f"trusted-boundary-b1/{rel}")
        if must_accept:
            require(accepted.returncode == 0 and accepted.stdout and not accepted.stderr,
                    f"{tag}: mutant did not accept rc={accepted.returncode} err={accepted.stderr[:160]!r}")
        else:
            require(entry_diag.encode() not in accepted.stderr,
                    f"{tag}: mutant still rejected through entry check: {accepted.stderr[:160]!r}")
        require(rejected.returncode != 0 and entry_diag.encode() in rejected.stderr,
                f"{tag}: unmutated child did not reject rc={rejected.returncode}")
    fault("b1-mutant-shadowed-argIntoBuffer-bypass")

    # Fire-on-fault: pre-fix growth copy order loses aliased source bytes and
    # reads freed memory; source bounds-guard removal no longer exits 136.
    alias_old = (
        "                                            (let _ (memcpy (iadd nd len) (iadd sdata off) n)\n"
        "                                              (let _ (bufFreeData data)\n"
        "                                                (mkBuffer req newCap nd)))"
    )
    alias_new = (
        "                                            (let _ (bufFreeData data)\n"
        "                                              (let s2 (if (icmpEq data sdata) nd sdata)\n"
        "                                                (let _ (memcpy (iadd nd len) (iadd s2 off) n)\n"
        "                                                  (mkBuffer req newCap nd))))"
    )
    alias_root = mutated_lib_root(
        COLLECTIONS, "std/buffer.talma", alias_old, alias_new, "b1-alias-overlap"
    )
    try:
        _, binary = compile_fixture(
            "trusted-boundary-b1/b1_alias_append_positive.talma",
            "fault-b1-alias-overlap", lib=alias_root,
        )
        assert binary is not None
        rejected = run_command([str(binary)]).returncode != 0
    except BehaviorError:
        rejected = True
    require(rejected, "b1-buffer-alias-overlap: pre-fix mutation was accepted")
    fault("b1-buffer-alias-overlap")
    expect_lib_guard_fault(
        "trusted-boundary-b1/b1_guard_trap_append.talma", "b1-append-source-guard",
        COLLECTIONS, "std/buffer.talma",
        "(icmpGt n (isub slen off))", "0", trap_rc=136,
    )

    # Compiler mutant disabling the unmarked raw-form check accepts the raw re-add.
    raw_off = fault_compiler_edits(
        [("lib/cmp/loader.talma",
          "(mlRawCheckForms mod (mlModKeyP mod) (mlModKeyL mod) forms 0 (listLen forms))",
          "0")],
        "b1-raw-off",
    )
    accepted = run_command([str(raw_off), *include_args(), str(raw_readd)])
    rejected = run_command([str(COMPILER), *include_args(), str(raw_readd)])
    require(accepted.returncode == 0 and accepted.stdout and not accepted.stderr,
            f"b1-raw-mutant: mutant did not accept rc={accepted.returncode} err={accepted.stderr[:120]!r}")
    require(rejected.returncode != 0
            and b"addrOf requires trusted module" in rejected.stderr,
            f"b1-raw-mutant: unmutated child did not reject rc={rejected.returncode}")
    fault("b1-mutant-unmarked-raw-check-disabled")

    # Ownership balance and Valgrind cleanliness for API fixtures and safe workloads.
    work_tree = work / "tree"
    work_tree.mkdir()
    for i in range(12):
        d = work_tree / f"d{i % 3}"
        d.mkdir(exist_ok=True)
        (d / f"f{i}.txt").write_bytes(b"x" * (i + 1))
    workload_args = {
        "dir_walk": [str(work_tree)],
        "expr_interp": ["200"],
        "json_filter": ["100"],
        "literal_search": ["20000"],
        "sort_map": ["200"],
    }
    for name in workloads:
        binary = safe_binaries[name]
        proc, counts = run_mc(binary, workload_args[name], cwd=work)
        require(proc.returncode == 0, f"b1-safe-{name}-interposer: rc={proc.returncode}")
        require(counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0,
                f"b1-safe-{name}-interposer: MFLB={counts}")
        positive(f"b1-safe-{name}-interposer-balance")
        valgrind_clean(binary, f"b1-safe-{name}", args=workload_args[name], cwd=work)
        positive(f"b1-safe-{name}-valgrind")
    for name in ("b1_apis_positive", "b1_alias_append_positive", "b1_arg_into_positive", "b1_fallible_io",
                 "b1_fallible_env", "b1_fallible_path", "b1_fallible_statdir"):
        _, binary = compile_fixture(f"trusted-boundary-b1/{name}.talma", f"b1-mc-{name}")
        assert binary is not None
        args = ["hello"] if name == "b1_arg_into_positive" else None
        cwd_run = work if name in ("b1_fallible_io", "b1_fallible_statdir") else None
        run_env = env if name == "b1_fallible_env" else None
        if name in ("b1_apis_positive",):
            work_copy = work / "sub.txt"
        proc, counts = run_mc(binary, args, run_env, cwd_run)
        require(proc.returncode == 0, f"b1-{name}-interposer: rc={proc.returncode}")
        require(counts[0] == counts[1] and counts[2] == 0 and counts[0] > 0,
                f"b1-{name}-interposer: MFLB={counts}")
        positive(f"b1-{name}-interposer-balance")
        if name != "b1_arg_into_positive":
            valgrind_clean(binary, f"b1-{name}", args=args, env=run_env, cwd=cwd_run)
            positive(f"b1-{name}-valgrind")
    valgrind_clean(guard_bin, "b1-guard-page", env=env, input_data=b"WXYZ")
    positive("b1-guard-page-valgrind")


SUITES = (
    ("s1", suite_s1), ("s4", suite_s4), ("m2", suite_m2), ("m3", suite_m3),
    ("m4", suite_m4), ("m5", suite_m5), ("m6", suite_m6), ("m7", suite_m7),
    ("m8", suite_m8), ("c1", suite_c1), ("c2", suite_c2), ("c3", suite_c3),
    ("borrow-rc", suite_borrow_rc), ("checked-bulk", suite_checked_bulk), ("views-bulk", suite_views_bulk), ("c4", suite_c4), ("c5", suite_c5), ("c6", suite_c6), ("c7", suite_c7),
    ("o1", suite_o1), ("o2", suite_o2), ("o3", suite_o3), ("o4", suite_o4),
    ("o5", suite_o5), ("o6", suite_o6), ("r2", suite_r2), ("r3", suite_r3),
    ("r4", suite_r4), ("tw3", suite_tw3), ("tvec", suite_tvec), ("h2", suite_h2),
    ("range-check", suite_range_check), ("h2-digit-fuse", suite_h2_digit_fuse),
    ("h2-wordlit-length", suite_h2_wordlit_length),
    ("h2-digit-onepass", suite_h2_digit_onepass),
    ("h2-num-inline", suite_h2_num_inline),
    ("lookup-index", suite_lookup_index),
    ("ns-lookup-index", suite_ns_lookup_index),
    ("f080", suite_f080),
    ("ir-bounds", suite_ir_bounds),
    ("waist-bulk-slice", suite_waist_bulk_slice),
    ("waist-checked-range", suite_waist_checked_range),
    ("waist-field-hoist", suite_waist_field_hoist),
    ("waist-bulk-specialize", suite_waist_bulk_specialize),
    ("compiler-lifetime", suite_compiler_lifetime),
    ("emit-lifetime", suite_emit_lifetime),
    ("emit-pair-lifetime", suite_emit_pair_lifetime),
    ("raw-scratch-lifetime", suite_raw_scratch_lifetime),
    ("loader-pair-lifetime", suite_loader_pair_lifetime),
    ("emit-structure-lifetime", suite_emit_structure_lifetime),
    ("elab-scope-lifetime", suite_elab_scope_lifetime),
    ("rc-scratch-lifetime", suite_rc_scratch_lifetime),
    ("trusted-boundary", suite_trusted_boundary),
    ("trusted-boundary-b1", suite_trusted_boundary_b1),
)


def main() -> int:
    for name, function in SUITES:
        before_positive = positive_count
        before_fault = fault_count
        function()
        print(f"restored suite {name}: positive={positive_count - before_positive} fault={fault_count - before_fault}")
    write_counts()
    print(f"restored arms: {positive_count} positive, {fault_count} fault")
    return 0


def write_counts() -> None:
    with (SCRATCH / "fault-counts").open("a", encoding="utf-8") as handle:
        handle.write(f"restored {fault_count}\n")
    with (SCRATCH / "positive-counts").open("a", encoding="utf-8") as handle:
        handle.write(f"restored {positive_count}\n")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RestoredError, BehaviorError, OSError, subprocess.SubprocessError) as exc:
        print(f"restored: FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)

