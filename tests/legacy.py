#!/usr/bin/env python3
"""Retained view and UTF-8/JSON behavioral inventory with fault arms."""

from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from behavior import (
    ASM, COMPILER, ROOT, BehaviorError, compile_source, include_args,
    require_ok, require_tw3_shape_temp_clif_transition, run_binary, run_command,
)

SCRATCH = Path(os.environ.get("TALMA_GATE_SCRATCH", "/tmp/talma-legacy-gate"))
SCRATCH.mkdir(parents=True, exist_ok=True)
VIEW = ROOT / "tests" / "fixtures" / "legacy" / "view"
STRING = ROOT / "tests" / "fixtures" / "legacy" / "string"
JSON_LIB = ROOT / "tests" / "fixtures" / "legacy" / "json_escape.talma"
STRINGS_BENCH = ROOT / "benchmarks" / "strings"


class LegacyError(RuntimeError):
    pass


positive_count = 0
fault_count = 0
_fault_compilers: dict[tuple, Path] = {}
_mc_library: Path | None = None


def require(condition: bool, label: str) -> None:
    if not condition:
        raise LegacyError(label)


def positive(label: str) -> None:
    global positive_count
    positive_count += 1
    print(f"legacy {label}: positive arm ok")


def fault(label: str) -> None:
    global fault_count
    fault_count += 1
    print(f"legacy {label}: fire-on-fault arm ok")


def source_path(group: str, name: str) -> Path:
    return (VIEW if group == "view" else STRING) / name


def build(source: Path, tag: str, *, compiler: Path = COMPILER, lib: Path | None = None, link: bool = True):
    return compile_source(source, tag, compiler=compiler, lib=lib, link=link)


def run(binary: Path, args: list[str] | None = None, *, env: dict[str, str] | None = None):
    return run_binary(binary, args, env=env)


def expect_run(binary: Path, code: int = 0, *, args: list[str] | None = None, stdout: bytes | None = None, label: str = "run"):
    proc = run(binary, args)
    require(proc.returncode == code, f"{label}: rc={proc.returncode}, expected {code}")
    if stdout is not None:
        require(proc.stdout == stdout, f"{label}: stdout differs: {proc.stdout!r}")
    return proc


def compile_rejection(compiler: Path, source: Path, tag: str, needle: bytes | None = None):
    proc = run_command([str(compiler), *include_args(), str(source)])
    require(proc.returncode != 0, f"{tag}: fault source compiled")
    if needle is not None:
        require(needle in proc.stderr, f"{tag}: missing diagnostic {needle!r}")
    return proc


def mutate_file(path: Path, old: bytes, new: bytes, tag: str, *, all_occurrences: bool = False) -> Path:
    data = path.read_bytes()
    changed = data.replace(old, new) if all_occurrences else data.replace(old, new, 1)
    require(changed != data, f"{tag}: mutation matched no source text")
    destination = SCRATCH / f"{tag}.talma"
    destination.write_bytes(changed)
    return destination


def parent_compiler() -> Path:
    existing = SCRATCH / "parent-compiler"
    if existing.is_file():
        return existing
    from parent import build_compiler, check_parent_commit, main_ref, materialize_parent, parent_from_ledger
    commit = parent_from_ledger()
    ref = main_ref()
    check_parent_commit(commit, ref)
    parent = materialize_parent(commit)
    return build_compiler(parent / "frozen.clif", "parent-compiler")


def fault_compiler(relative: str, old: bytes, new: bytes, tag: str, *, all_occurrences: bool = False) -> Path:
    key = (relative, old, new, all_occurrences)
    if key in _fault_compilers:
        return _fault_compilers[key]
    tree = SCRATCH / f"fault-tree-{tag}"
    if tree.exists():
        shutil.rmtree(tree)
    shutil.copytree(ROOT / "current", tree)
    target = tree / relative
    data = target.read_bytes()
    changed = data.replace(old, new) if all_occurrences else data.replace(old, new, 1)
    require(changed != data, f"{tag}: fault mutation matched no source text")
    target.write_bytes(changed)
    clif, obj = build(
        tree / "src" / "compiler.talma", f"fault-compiler-{tag}",
        compiler=parent_compiler(), lib=tree / "lib", link=False,
    )
    require(obj is not None, f"{tag}: fault compiler object missing")
    binary = SCRATCH / f"fault-compiler-{tag}"
    require_ok(run_command(["cc", "-o", str(binary), str(obj)]), f"link {tag} fault compiler")
    _fault_compilers[key] = binary
    return binary


def spliced_json(fixture: Path, tag: str, library: Path = JSON_LIB) -> Path:
    destination = SCRATCH / f"{tag}.talma"
    destination.write_bytes(b"(trusted)\n" + library.read_bytes() + b"\n" + fixture.read_bytes())
    return destination


def build_mc() -> Path:
    global _mc_library
    if _mc_library is not None:
        return _mc_library
    source = SCRATCH / "legacy-mc.c"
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
    library = SCRATCH / "legacy-mc.so"
    require_ok(run_command(["cc", "-shared", "-fPIC", "-o", str(library), str(source), "-ldl"]), "build legacy interposer")
    _mc_library = library
    return library


def run_mc(binary: Path, args: list[str] | None = None):
    env = os.environ.copy()
    env["LD_PRELOAD"] = str(build_mc())
    proc = run(binary, args, env=env)
    match = re.search(rb"^MFB (\d+) (\d+) (\d+) (\d+)$", proc.stderr, re.M)
    require(match is not None, f"interposer output missing for {binary.name}")
    counts = tuple(int(value) for value in match.groups())
    return proc, counts


def expect_mc(binary: Path, code: int, counts: tuple[int, int, int, int], label: str):
    proc, actual = run_mc(binary)
    require(proc.returncode == code, f"{label}: rc={proc.returncode}, expected {code}")
    require(actual == counts, f"{label}: MFLB={actual}, expected {counts}")
    return proc, actual


def function_block(clif: Path, name: str) -> bytes:
    data = clif.read_bytes()
    marker = f"function %{name}(".encode()
    start = data.find(marker)
    if start < 0:
        pattern = re.compile(rb"function %[^\n]*\$\$" + re.escape(name.encode()) + rb"\(")
        matches = list(pattern.finditer(data))
        require(len(matches) == 1, f"missing or ambiguous function {name} in {clif.name}")
        start = matches[0].start()
    end = data.find(b"\n}", start)
    require(end >= 0, f"unterminated function {name}")
    return data[start:end + 2]


def valgrind_clean(binary: Path, label: str) -> None:
    valgrind = shutil.which("valgrind")
    require(valgrind is not None, f"{label}: valgrind is required for the retained memcheck arm")
    proc = run_command([valgrind, "--leak-check=full", "--error-exitcode=99", str(binary)])
    require(proc.returncode == 0, f"{label}: valgrind rc={proc.returncode}")
    require(b"ERROR SUMMARY: 0 errors" in proc.stderr, f"{label}: valgrind error summary")
    require(not re.search(rb"Invalid (read|write)", proc.stderr), f"{label}: invalid access")
    require(not re.search(rb"definitely lost: [1-9]", proc.stderr), f"{label}: definite leak")


def fixed_point_clifs() -> tuple[bytes, bytes, bytes]:
    if not all((SCRATCH / f"clif_{name}.clif").is_file() for name in ("A", "B", "C")):
        for name, compiler in (("A", parent_compiler()), ("B", COMPILER), ("C", COMPILER)):
            proc = run_command([str(compiler), *include_args(), str(ROOT / "current" / "src" / "compiler.talma")])
            require(proc.returncode == 0 and proc.stdout, f"fixed-point self emit {name} failed")
            (SCRATCH / f"clif_{name}.clif").write_bytes(proc.stdout)
    values = tuple((SCRATCH / f"clif_{name}.clif").read_bytes() for name in ("A", "B", "C"))
    require(values[0] == values[1] == values[2] == (ROOT / "current" / "frozen.clif").read_bytes(), "fixed-point CLIF mismatch")
    return values


def v1() -> None:
    fixed_point_clifs()
    clif, _ = build(ROOT / "current" / "src" / "compiler.talma", "legacy-v1-compiler", link=False)
    data = clif.read_bytes()
    for name in (b"talmaStrView", b"talmaViewSlice", b"talmaViewByte", b"talmaDropStringView", b"talmaStrCopy", b"talmaStrByte", b"talmaDropString"):
        require(b"function %" + name not in data, f"V1: compiler emitted {name.decode()}")
    positive("V1 fixed point/prelude scan")
    compiler = fault_compiler(
        "src/compiler.talma", b"(let usesView (formsUseView formsL)", b"(let usesView 1", "v1",
    )
    proc = run_command([str(compiler), *include_args(), str(ROOT / "current" / "src" / "compiler.talma")])
    require(proc.returncode == 0 and b"function %talmaStrView" in proc.stdout, "V1: usesView fault did not inject view prelude")
    fault("V1 usesView")


def v2() -> None:
    expected = b"1 0 24 0 2 0 0 \n"
    _, binary = build(source_path("view", "view_layout.talma"), "legacy-v2")
    expect_run(binary, stdout=expected, label="V2 view layout")
    positive("V2 view layout")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma", b"(storeI32 24 (iadd base 8))", b"(storeI32 16 (iadd base 8))", "v2",
    )
    _, fault_binary = build(source_path("view", "view_layout.talma"), "legacy-v2-fault", compiler=compiler)
    proc = run(fault_binary)
    require(not (proc.returncode == 0 and proc.stdout == expected), "V2: size fault was accepted")
    fault("V2 size bias")


def v3() -> None:
    for name, code in (("view_bounds_ok.talma", 0), ("view_bytes.talma", 0), ("view_byte_empty.talma", 136)):
        _, binary = build(source_path("view", name), f"legacy-v3-{name}")
        expect_run(binary, code, label=f"V3 {name}")
    _, binary = build(source_path("view", "view_trap_alloc.talma"), "legacy-v3-trap")
    proc, counts = run_mc(binary)
    require(proc.returncode == 136 and counts[0] == 1 and counts[3] == 27, f"V3 trap allocation: {proc.returncode} {counts}")
    for name in ("view_off_neg", "view_len_neg", "view_off_gt", "view_sum_gt", "view_off_max", "view_len_max", "view_off_min"):
        _, binary = build(source_path("view", name + ".talma"), f"legacy-v3-{name}")
        expect_run(binary, 136, label=f"V3 {name}")
    positive("V3 construction bounds")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma",
        b"(if (icmpGt len (isub (loadI64 s) off)) (exit 136)",
        b"(if 0 (exit 136)", "v3",
    )
    _, binary = build(source_path("view", "view_sum_gt.talma"), "legacy-v3-fault", compiler=compiler)
    require(run(binary).returncode != 136, "V3: bounds fault still trapped")
    fault("V3 bounds")


def v4() -> None:
    _, binary = build(source_path("view", "view_bytes.talma"), "legacy-v4")
    expect_run(binary, label="V4 view bytes")
    for name in ("view_oob_len", "view_oob_len5", "view_oob_neg1", "view_oob_neg100"):
        _, binary = build(source_path("view", name + ".talma"), f"legacy-v4-{name}")
        expect_run(binary, 136, label=f"V4 {name}")
    positive("V4 view byte access")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma",
        b"(if (iand (icmpGe i 0) (icmpLt i (loadI64 (iadd v 16))))",
        b"(if 1", "v4-bounds",
    )
    _, binary = build(source_path("view", "view_oob_len.talma"), "legacy-v4-fault", compiler=compiler)
    require(run(binary).returncode != 136, "V4: byte bounds fault still trapped")
    fault("V4 byte bounds")
    compiler = fault_compiler(
        "lib/cmp/emit.talma",
        b"(cwiLoadOff cw (addrOf clLoadI64Sp) base 16)",
        b"(cwiLoadOff cw (addrOf clLoadI64Sp) base 8)", "v4-offset",
    )
    _, binary = build(source_path("view", "view_bytes.talma"), "legacy-v4-offset-fault", compiler=compiler)
    require(run(binary).returncode != 0, "V4: viewLen offset fault was accepted")
    fault("V4 viewLen offset")


def v5() -> None:
    _, binary = build(source_path("view", "view_nested.talma"), "legacy-v5")
    expect_run(binary, label="V5 nested views")
    for name in ("view_slice_off_neg", "view_slice_len_neg", "view_slice_off_gt", "view_slice_sum_gt", "view_slice_off_max", "view_slice_len_max"):
        _, binary = build(source_path("view", name + ".talma"), f"legacy-v5-{name}")
        expect_run(binary, 136, label=f"V5 {name}")
    positive("V5 nested view bounds")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma",
        b"(storeI64 (iadd (loadI64 (iadd v 8)) off) (iadd base 24))",
        b"(storeI64 (loadI64 (iadd v 8)) (iadd base 24))", "v5",
    )
    _, binary = build(source_path("view", "view_nested.talma"), "legacy-v5-fault", compiler=compiler)
    require(run(binary).returncode != 0, "V5: child offset fault was accepted")
    fault("V5 child offset")


def v6() -> None:
    original = source_path("view", "view_nocopy.talma").read_bytes()
    for size in (16, 256, 4096):
        changed = original if size == 16 else original.replace(b"(let n 16", f"(let n {size}".encode(), 1)
        require(size == 16 or changed != original, f"V6: size substitution failed for {size}")
        source = SCRATCH / f"legacy-v6-{size}.talma"
        source.write_bytes(b"(trusted)\n" + changed)
        _, binary = build(source, f"legacy-v6-{size}")
        proc, counts = run_mc(binary)
        require(proc.returncode == 0 and counts[0] == 4 and counts[3] - 2 * size - 24 == 80,
                f"V6: n={size} counts={counts}")
    positive("V6 no-copy allocation")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma", b"(malloc 40)", b"(malloc (iadd 40 len))", "v6", all_occurrences=True,
    )
    changed = original.replace(b"(let n 16", b"(let n 256", 1)
    source = SCRATCH / "legacy-v6-fault.talma"
    source.write_bytes(b"(trusted)\n" + changed)
    _, binary = build(source, "legacy-v6-fault", compiler=compiler)
    _, counts = run_mc(binary)
    require(counts[3] - 2 * 256 - 24 != 80, "V6: malloc-size fault was accepted")
    fault("V6 malloc size")


def v7() -> None:
    _, binary = build(source_path("view", "view_owner_live.talma"), "legacy-v7-owner")
    proc, counts = run_mc(binary)
    require(proc.returncode == 0 and counts[:3] == (2, 2, 0), f"V7 owner counts={counts}")
    for name in ("view_poison_view.talma", "view_poison_owner.talma", "view_share_balanced.talma"):
        _, binary = build(source_path("view", name), f"legacy-v7-{name}")
        expect_run(binary, label=f"V7 {name}")
    _, binary = build(source_path("view", "view_share_fault.talma"), "legacy-v7-share-fault")
    expect_run(binary, 135, label="V7 share fault fixture")
    positive("V7 ownership and sharing")
    mutations = [
        ("owner-inc", b"(let _ (talmaIncRc s) (let base (malloc 40)", b"(let _ 0 (let base (malloc 40)", False),
        ("owner-drop", b"(let _ (talmaDropString owner) (talmaFree (isub p 16) 40)", b"(let _ 0 (talmaFree (isub p 16) 40)", False),
        ("view-free", b"(talmaFree (isub p 16) 40)", b"0", False),
    ]
    for label, old, new, all_occurrences in mutations:
        compiler = fault_compiler("lib/cmp/bytes.talma", old, new, "v7-" + label, all_occurrences=all_occurrences)
        _, binary = build(source_path("view", "view_owner_live.talma"), f"legacy-v7-{label}-fault", compiler=compiler)
        if label == "owner-inc":
            require(run(binary).returncode != 0, "V7: owner-inc fault was accepted")
        else:
            _, counts = run_mc(binary)
            require(counts[2] > 0, f"V7: {label} fault stayed flat")
        fault("V7 " + label)


def v8() -> None:
    for name in ("view_nested_owner.talma", "view_overlap.talma"):
        _, binary = build(source_path("view", name), f"legacy-v8-{name}")
        proc, counts = run_mc(binary)
        require(proc.returncode == 0 and counts[:3] == (3, 3, 0), f"V8 {name}: {counts}")
    positive("V8 nested ownership")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma", b"(let _ (talmaIncRc owner) (let base (malloc 40)",
        b"(let _ 0 (let base (malloc 40)", "v8",
    )
    _, binary = build(source_path("view", "view_nested_owner.talma"), "legacy-v8-fault", compiler=compiler)
    require(run(binary).returncode != 0, "V8: owner-inc fault was accepted")
    fault("V8 owner inc")


def v9() -> None:
    clif, binary = build(source_path("view", "view_field.talma"), "legacy-v9-field")
    drop_blocks = re.findall(rb"function %talmaDropT[^\n]*\n.*?\n\}", clif.read_bytes(), re.S)
    require(any(b"talmaDropStringView" in block for block in drop_blocks), "V9: missing StringView drop")
    proc, counts = run_mc(binary)
    require(proc.returncode == 0 and counts[:3] == (3, 3, 0), f"V9 field counts={counts}")
    _, binary = build(source_path("view", "view_field_fault.talma"), "legacy-v9-field-fault-control")
    proc, counts = run_mc(binary)
    require(proc.returncode == 0 and counts[2] == 0, "V9: control fixture was not flat")
    _, binary = build(source_path("view", "view_param.talma"), "legacy-v9-param")
    proc, counts = run_mc(binary)
    require(proc.returncode == 0 and counts[:3] == (2, 2, 0), f"V9 param counts={counts}")
    positive("V9 StringView fields")
    compiler = fault_compiler(
        "lib/cmp/names.talma",
        b"(sliceEqCstr tp tl (addrOf tyI8Name))",
        b"(ior (sliceEqCstr tp tl (addrOf tyStringViewName)) (sliceEqCstr tp tl (addrOf tyI8Name)))", "v9",
    )
    _, binary = build(source_path("view", "view_field_fault.talma"), "legacy-v9-fault", compiler=compiler)
    _, counts = run_mc(binary)
    require(counts[2] > 0, "V9: StringView type fault stayed flat")
    fault("V9 type name")


def v10() -> None:
    _, binary = build(source_path("view", "view_result.talma"), "legacy-v10")
    proc, counts = run_mc(binary)
    require(proc.returncode == 0 and counts[:3] == (3, 3, 0), f"V10 counts={counts}")
    positive("V10 view result typing")
    compiler = fault_compiler(
        "lib/cmp/rc.talma", b"                           (prim (stringView))",
        b"                           (tLong)", "v10",
    )
    _, binary = build(source_path("view", "view_result.talma"), "legacy-v10-fault", compiler=compiler)
    _, counts = run_mc(binary)
    require(counts[2] > 0, "V10: result-type fault stayed flat")
    fault("V10 result type")


def v11() -> None:
    clif, binary = build(source_path("view", "view_only.talma"), "legacy-v11-only")
    require(b"function %talmaStrView" in clif.read_bytes() and b"function %talmaDropStringView" in clif.read_bytes(), "V11: view prelude missing")
    expect_run(binary, label="V11 view only")
    _, binary = build(source_path("view", "view_nosupply.talma"), "legacy-v11-nosupply")
    expect_run(binary, label="V11 no supply")
    child_clif, binary = build(source_path("view", "view_nontrigger.talma"), "legacy-v11-nontrigger")
    parent = parent_compiler()
    parent_proc = run_command([str(parent), *include_args(), str(source_path("view", "view_nontrigger.talma"))])
    require(parent_proc.returncode == 0 and parent_proc.stdout == child_clif.read_bytes(), "V11: non-view parent/child CLIF differs")
    for name in (b"talmaStrView", b"talmaDropStringView", b"talmaStrCopy"):
        require(b"function %" + name not in child_clif.read_bytes(), f"V11: non-view fixture gained {name.decode()}")
    expect_run(binary, label="V11 nontrigger")
    positive("V11 conditional prelude")
    compiler = fault_compiler(
        "src/compiler.talma", b"(injectViewPrelude formsP)", b"formsP", "v11",
    )
    compile_rejection(compiler, source_path("view", "view_field.talma"), "V11 injection fault", b"unknown function")
    fault("V11 injection")


def v12() -> None:
    clif, binary = build(source_path("view", "view_transmute.talma"), "legacy-v12-transmute")
    require(b"store.i64" not in function_block(clif, "f"), "V12: view entered transmute")
    proc, counts = run_mc(binary)
    require(proc.returncode == 0 and counts[2] == 0, "V12: transmute fixture failed")
    clif, binary = build(source_path("view", "view_unroll.talma"), "legacy-v12-unroll")
    require(len(re.findall(rb"call fn[0-9]+\(", function_block(clif, "recV"))) == 1, "V12: view was unrolled")
    proc, counts = run_mc(binary)
    require(proc.returncode == 0 and counts[:3] == (2, 2, 0), "V12: unroll control failed")
    positive("V12 transmute and unroll exclusion")
    compiler = fault_compiler(
        "lib/cmp/reuse.talma", b"(icmpEq (tagOf pty) (tagDataType))", b"1", "v12",
    )
    clif, binary = build(source_path("view", "view_transmute.talma"), "legacy-v12-fault", compiler=compiler)
    stores = function_block(clif, "f").count(b"store.i64")
    proc = run(binary)
    require(not (stores == 0 and proc.returncode == 0), "V12: tagDataType fault was accepted")
    fault("V12 tagDataType")


def v13() -> None:
    for name in ("view_poison_view.talma", "view_poison_owner.talma"):
        _, binary = build(source_path("view", name), f"legacy-v13-{name}")
        expect_run(binary, label=f"V13 {name}")
    for name in ("view_owner_live.talma", "view_nested_owner.talma", "view_field.talma"):
        _, binary = build(source_path("view", name), f"legacy-v13-vg-{name}")
        valgrind_clean(binary, "V13 " + name)
    _, binary = build(STRINGS_BENCH / "view_ops" / "view_ops.talma", "legacy-v13-view-ops")
    valgrind_clean(binary, "V13 view_ops")
    positive("V13 poison and memcheck")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma", b"(talmaFree (isub p 16) 40)", b"(talmaFree (isub p 16) 24)", "v13",
    )
    _, binary = build(source_path("view", "view_poison_view.talma"), "legacy-v13-fault", compiler=compiler)
    require(run(binary).returncode != 0, "V13: view extent fault was accepted")
    fault("V13 view extent")


def v14() -> None:
    work = STRINGS_BENCH / "view_ops"
    _, binary = build(work / "view_ops.talma", "legacy-v14-talma")
    talma = run(binary)
    require(talma.returncode == 0, "V14: Talma view_ops failed")
    peers = []
    for label, command in (
        ("c0", ["gcc", "-O0", "-o", str(SCRATCH / "legacy-v14-c0"), str(work / "view_ops.c")]),
        ("c2", ["gcc", "-O2", "-o", str(SCRATCH / "legacy-v14-c2"), str(work / "view_ops.c")]),
        ("rust", ["rustc", "-O", "-o", str(SCRATCH / "legacy-v14-rust"), str(work / "view_ops.rs")]),
    ):
        require_ok(run_command(command), f"V14 build {label}")
        peer = Path(command[command.index("-o") + 1])
        proc = run(peer, ["200000"])
        require(proc.returncode == 0 and proc.stdout == talma.stdout, f"V14: {label} output mismatch")
        peers.append(peer)
    proc, counts = run_mc(binary)
    require(proc.returncode == 0 and counts[0] == 5 and counts[3] - 2 * 200000 - 24 - 64 == 80,
            f"V14: interposer counts={counts}")
    positive("V14 view benchmark parity")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma", b"(malloc 40)", b"(malloc (iadd 40 len))", "v14", all_occurrences=True,
    )
    _, binary = build(work / "view_ops.talma", "legacy-v14-fault", compiler=compiler)
    _, counts = run_mc(binary)
    require(counts[3] - 2 * 200000 - 24 - 64 != 80, "V14: malloc-size fault was accepted")
    fault("V14 malloc size")


def s3_model() -> None:
    source = spliced_json(source_path("string", "json_escape_s3.talma"), "legacy-s3-model")
    _, binary = build(source, "legacy-s3-model")
    expect_run(binary, label="s3-model JSON escape")
    positive("s3-model spliced JSON")
    changed = mutate_file(
        JSON_LIB,
        b"(if (iand (icmpGe hi 56320) (icmpLe hi 57343))",
        b"(if 0", "s3-model-lone-low",
    )
    source = spliced_json(source_path("string", "json_escape_s3.talma"), "legacy-s3-model-fault", changed)
    _, binary = build(source, "legacy-s3-model-fault")
    require(run(binary).returncode != 0, "s3-model: lone-low fault was accepted")
    fault("s3-model lone-low")


def u1() -> None:
    _, binary = build(source_path("string", "u1_valid.talma"), "legacy-u1")
    expect_run(binary, label="U1 valid matrix")
    positive("U1 validator matrix")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma", b"(icmpLe b1 143)", b"(icmpLe b1 191)", "u1", all_occurrences=True,
    )
    _, binary = build(source_path("string", "u1_valid.talma"), "legacy-u1-fault", compiler=compiler)
    require(run(binary).returncode != 0, "U1: F4-bound fault was accepted")
    fault("U1 F4 bound")


def u2() -> None:
    for name in ("u2_wrappers.talma", "u12_trunc.talma"):
        _, binary = build(source_path("string", name), f"legacy-u2-{name}")
        expect_run(binary, label=f"U2 {name}")
    positive("U2 wrappers and truncation")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma",
        b"(if (iand (icmpGe i 0) (icmpLt i len))",
        b"(if (icmpLt i len)", "u2", all_occurrences=True,
    )
    _, binary = build(source_path("string", "u2_wrappers.talma"), "legacy-u2-fault", compiler=compiler)
    require(run(binary).returncode != 0, "U2: negative-index fault was accepted")
    fault("U2 negative index")


def u3() -> None:
    _, binary = build(source_path("string", "u3_copy_ok.talma"), "legacy-u3-ok")
    expect_mc(binary, 0, (1, 1, 0, 26), "U3 copy valid")
    _, binary = build(source_path("string", "u3_copy_empty.talma"), "legacy-u3-empty")
    expect_mc(binary, 0, (1, 1, 0, 24), "U3 copy empty")
    _, binary = build(source_path("string", "u3_copy_invalid.talma"), "legacy-u3-invalid")
    proc, counts = run_mc(binary)
    require(proc.returncode == 137 and counts[0] == 1 and counts[3] == 2, f"U3 invalid: {proc.returncode} {counts}")
    for name in ("u3_copy_neg.talma", "u3_copy_big.talma"):
        _, binary = build(source_path("string", name), f"legacy-u3-{name}")
        expect_run(binary, 136, label=f"U3 {name}")
    positive("U3 copy validation")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma",
        b"(if (icmpEq (talmaBytesValid p n) 0) (exit 137) (talmaStrCopy p n))",
        b"(if 0 (exit 137) (talmaStrCopy p n))", "u3",
    )
    _, binary = build(source_path("string", "u3_copy_invalid.talma"), "legacy-u3-fault", compiler=compiler)
    proc, counts = run_mc(binary)
    require(not (proc.returncode == 137 and counts[0] == 1 and counts[3] == 2), "U3: validation fault was accepted")
    fault("U3 validation")


def u4() -> None:
    _, binary = build(source_path("string", "u4_decode.talma"), "legacy-u4")
    expect_run(binary, label="U4 decode")
    positive("U4 decode matrix")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma", b"(icmpLe b1 143)", b"(icmpLe b1 191)", "u1", all_occurrences=True,
    )
    _, binary = build(source_path("string", "u4_decode.talma"), "legacy-u4-fault", compiler=compiler)
    require(run(binary).returncode != 0, "U4: F4 decode fault was accepted")
    fault("U4 decode fault")


def u5() -> None:
    _, binary = build(source_path("string", "u5_iter.talma"), "legacy-u5")
    expect_run(binary, label="U5 iteration")
    positive("U5 iteration matrix")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma",
        b"(if (icmpLt b0 128) (ior (ishl b0 3) 1)",
        b"(if (icmpLt b0 128) (ior (ishl b0 3) 2)", "u5", all_occurrences=True,
    )
    _, binary = build(source_path("string", "u5_iter.talma"), "legacy-u5-fault", compiler=compiler)
    require(run(binary).returncode != 0, "U5: ASCII advance fault was accepted")
    fault("U5 ASCII advance")


def u6() -> None:
    _, binary = build(source_path("string", "u6_encode.talma"), "legacy-u6")
    expect_run(binary, label="U6 scalar encoding")
    positive("U6 scalar matrix")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma", b"(if (icmpLt sc 0) 0", b"(if 0 0", "u6", all_occurrences=True,
    )
    _, binary = build(source_path("string", "u6_encode.talma"), "legacy-u6-fault", compiler=compiler)
    require(run(binary).returncode != 0, "U6: scalar-range fault was accepted")
    fault("U6 scalar range")


def u7() -> None:
    source = spliced_json(source_path("string", "json_escape_s3.talma"), "legacy-u7-json")
    _, binary = build(source, "legacy-u7-json")
    expect_run(binary, label="U7 JSON escapes")
    source = spliced_json(source_path("string", "json_parse_only.talma"), "legacy-u7-parse")
    _, binary = build(source, "legacy-u7-parse")
    expect_mc(binary, 0, (0, 0, 0, 0), "U7 allocation-free parse")
    positive("U7 JSON bounds and allocation")
    changed = mutate_file(
        JSON_LIB, b"(if (icmpLt (isub n at) 4)", b"(if (icmpLt 100 4)", "u7-json",
    )
    source = spliced_json(source_path("string", "json_escape_s3.talma"), "legacy-u7-fault", changed)
    _, binary = build(source, "legacy-u7-fault")
    require(run(binary).returncode != 0, "U7: remaining-bound fault was accepted")
    fault("U7 JSON bound")


def u8() -> None:
    proc = run_command(["bash", str(ROOT / "arcs" / "strings" / "model" / "run.sh")])
    require_ok(proc, "U8 inherited model corpus")
    text = proc.stdout
    require(len(re.findall(rb" PASS$", text, re.M)) == 6, "U8: expected six model PASS lines")
    require(len(re.findall(rb"ok \(caught by ", text)) == 3, "U8: expected three rule drops")
    source = spliced_json(source_path("string", "json_escape_s3.talma"), "legacy-u8-json")
    _, binary = build(source, "legacy-u8-json")
    expect_run(binary, label="U8 inherited JSON")
    positive("U8 inherited model corpus")
    changed = mutate_file(
        JSON_LIB, b"(if (iand (icmpGe hi 56320) (icmpLe hi 57343))", b"(if 0", "u8-json",
    )
    source = spliced_json(source_path("string", "json_escape_s3.talma"), "legacy-u8-fault", changed)
    _, binary = build(source, "legacy-u8-fault")
    require(run(binary).returncode != 0, "U8: lone-low fault was accepted")
    fault("U8 lone-low")


def u9() -> None:
    clif, binary = build(source_path("string", "u9_s3_only.talma"), "legacy-u9")
    expect_run(binary, label="U9 s3-only")
    for name in (b"talmaBytesValid", b"talmaStrValid", b"talmaViewValid", b"talmaStrCopyValid", b"talmaUtf8DecodeAt", b"talmaViewDecodeAt", b"talmaUtf8ScalarLen", b"talmaUtf8Encode"):
        require(b"function %" + name in clif.read_bytes(), f"U9: missing {name.decode()}")
    for name in ("view_only.talma", "view_nontrigger.talma"):
        child_clif, _ = build(source_path("view", name), f"legacy-u9-{name}-child", link=False)
        parent_proc = run_command([str(parent_compiler()), *include_args(), str(source_path("view", name))])
        require(parent_proc.returncode == 0, f"U9: parent compile failed for {name}")
        if name == "view_only.talma":
            require_tw3_shape_temp_clif_transition(
                parent_proc.stdout, child_clif.read_bytes(), f"legacy-u9-{name}"
            )
        else:
            require(parent_proc.stdout == child_clif.read_bytes(), f"U9: parent identity failed for {name}")
    positive("U9 s3-only prelude and identity")
    compiler = fault_compiler(
        "src/compiler.talma",
        b"(if (icmpEq usesS3 1) (injectUtf8Prelude formsV) formsV)",
        b"(if (icmpEq usesS3 1) formsV formsV)", "u9",
    )
    proc = run_command([str(compiler), *include_args(), str(source_path("string", "u9_s3_only.talma"))])
    detected = proc.returncode != 0
    if proc.returncode == 0:
        detected = b"function %talmaBytesValid" not in proc.stdout
        if not detected:
            clif = SCRATCH / "legacy-u9-fault.clif"
            clif.write_bytes(proc.stdout)
            obj = SCRATCH / "legacy-u9-fault.o"
            require_ok(run_command([str(ASM), str(clif), str(obj)]), "U9 fault assemble")
            binary = SCRATCH / "legacy-u9-fault"
            require_ok(run_command(["cc", "-o", str(binary), str(obj)]), "U9 fault link")
            detected = run(binary).returncode != 0
    require(detected, "U9: injection-disabled fault was accepted")
    fault("U9 injection")


def token_scan() -> None:
    data = (ROOT / "current" / "src" / "compiler.talma").read_text(encoding="utf-8")
    for path in (ROOT / "current" / "lib" / "cmp").glob("*.talma"):
        data += "\n" + path.read_text(encoding="utf-8")
    output = []
    index = 0
    while index < len(data):
        char = data[index]
        if char == ";":
            while index < len(data) and data[index] != "\n":
                index += 1
            continue
        if char == '"':
            index += 1
            while index < len(data):
                if data[index] == "\\":
                    index += 2
                    continue
                if data[index] == '"':
                    index += 1
                    break
                index += 1
            output.append(" ")
            continue
        output.append(char)
        index += 1
    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_-]*", "".join(output))
    names = [
        "bytesValid", "stringValid", "viewValid", "stringCopyValid", "utf8DecodeAt", "viewDecodeAt",
        "utf8ScalarLen", "utf8Encode", "talmaBytesValid", "talmaStrValid", "talmaViewValid",
        "talmaStrCopyValid", "talmaUtf8DecodeAt", "talmaViewDecodeAt", "talmaUtf8ScalarLen", "talmaUtf8Encode",
    ]
    require(all(tokens.count(name) == 0 for name in names), "U10: executable s3/helper token found")
    require(tokens.count("String") == 1 and tokens.count("StringView") == 1, "U10: CoreType variant counts changed")
    require(tokens.count("utf8Valid") == 2, "U10: internal utf8Valid count changed")
    targets = (
        "(icmpEq (utf8Valid p len) 0)",
        "(iadd len 8) (iadd base 8)",
        "(iand (icmpGe i 0) (icmpLt i (loadI64 s)))",
        "(ior (icmpLt len 0) (icmpGt len 4294967287))",
        "(talmaStrPoisonTail (isub p 16) aligned (iadd 24 len))",
        "(paramEscapesFixArgsBorrow args n 0 np nl sigs)",
        "(injectStrPrelude formsP0)",
        "(icmpEq (tagOf pty) (tagDataType))",
        "(sliceEqCstr tp tl (addrOf tyI8Name))",
        "(let usesView (formsUseView formsL)",
        "(storeI32 24 (iadd base 8))",
        "(if (icmpGt len (isub (loadI64 s) off)) (exit 136)",
        "(if (iand (icmpGe i 0) (icmpLt i (loadI64 (iadd v 16))))",
        "(cwiLoadOff cw (addrOf clLoadI64Sp) base 16)",
        "(storeI64 (iadd (loadI64 (iadd v 8)) off) (iadd base 24))",
        "(malloc 40)",
        "(let _ (talmaIncRc s) (let base (malloc 40)",
        "(let _ (talmaDropString owner) (talmaFree (isub p 16) 40)",
        "(talmaFree (isub p 16) 40)",
        "(let _ (talmaIncRc owner) (let base (malloc 40)",
        "(prim (stringView))",
        "(injectViewPrelude formsP)",
    )
    for target in targets:
        require(target in data, f"U10: inherited mutation target missing: {target}")
    require("                           (prim (stringView))" in data, "U10: exact view result line missing")


def u10() -> None:
    _, b, _ = fixed_point_clifs()
    for name in (b"talmaBytesValid", b"talmaStrValid", b"talmaViewValid", b"talmaStrCopyValid", b"talmaUtf8DecodeAt", b"talmaViewDecodeAt", b"talmaUtf8ScalarLen", b"talmaUtf8Encode", b"talmaStrCopy", b"talmaStrByte", b"talmaDropString", b"talmaStrView", b"talmaViewSlice", b"talmaViewByte", b"talmaDropStringView"):
        require(b"function %" + name not in b, f"U10: compiler emitted {name.decode()}")
    token_scan()
    positive("U10 fixed point and token scan")
    compiler = fault_compiler(
        "src/compiler.talma", b"(let usesS3 (formsUseS3 formsL)", b"(let usesS3 1", "u10",
    )
    proc = run_command([str(compiler), *include_args(), str(ROOT / "current" / "src" / "compiler.talma")])
    require(proc.returncode == 0 and b"function %talmaBytesValid" in proc.stdout, "U10: usesS3 fault did not inject prelude")
    fault("U10 usesS3")


def u11() -> None:
    _, binary = build(source_path("string", "u11_pure.talma"), "legacy-u11-pure")
    expect_mc(binary, 0, (0, 0, 0, 0), "U11 pure validation")
    _, binary = build(source_path("string", "u11_decode_pure.talma"), "legacy-u11-decode")
    expect_mc(binary, 0, (1, 1, 0, 27), "U11 pure decode")
    _, binary = build(source_path("string", "u3_copy_ok.talma"), "legacy-u11-copy")
    expect_mc(binary, 0, (1, 1, 0, 26), "U11 copy")
    positive("U11 allocation matrix")
    compiler = fault_compiler(
        "lib/cmp/rc.talma", b"(addrOf biStringCopyValid)))", b"(addrOf biViewLen)))", "u11",
    )
    _, binary = build(source_path("string", "u3_copy_ok.talma"), "legacy-u11-fault", compiler=compiler)
    _, counts = run_mc(binary)
    require(counts[2] > 0, "U11: result-type fault stayed flat")
    fault("U11 result type")


def u12() -> None:
    _, binary = build(source_path("string", "u12_trunc.talma"), "legacy-u12-trunc")
    expect_run(binary, label="U12 truncation")
    for name in ("u1_valid.talma", "u12_trunc.talma", "u11_decode_pure.talma", "u12_iter.talma", "u3_copy_ok.talma"):
        _, binary = build(source_path("string", name), f"legacy-u12-vg-{name}")
        valgrind_clean(binary, "U12 " + name)
    source = spliced_json(source_path("string", "json_escape_s3.talma"), "legacy-u12-json")
    _, binary = build(source, "legacy-u12-json")
    valgrind_clean(binary, "U12 JSON")
    positive("U12 memcheck accept/reject/JSON/truncation")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma", b"(icmpLt rem 2) -1", b"(icmpLt 2 0) -1", "u12", all_occurrences=True,
    )
    _, binary = build(source_path("string", "u12_trunc.talma"), "legacy-u12-fault", compiler=compiler)
    require(run(binary).returncode != 0, "U12: remaining-bound fault was accepted")
    fault("U12 remaining bound")


def u13() -> None:
    utf8 = STRINGS_BENCH / "utf8_ops"
    json_dir = STRINGS_BENCH / "json_escape_ops"
    _, utf8_binary = build(utf8 / "utf8_ops.talma", "legacy-u13-utf8")
    _, raw_binary = build(utf8 / "utf8_ops_raw.talma", "legacy-u13-raw")
    json_source = spliced_json(json_dir / "json_escape_ops.talma", "legacy-u13-json-source")
    _, json_binary = build(json_source, "legacy-u13-json")
    utf8_output = run(utf8_binary)
    raw_output = run(raw_binary)
    json_output = run(json_binary)
    require(utf8_output.returncode == raw_output.returncode == json_output.returncode == 0, "U13: Talma peer run failed")
    require(raw_output.stdout == utf8_output.stdout, "U13: raw UTF-8 output mismatch")
    for prefix, source_c, source_rs, expected in (
        ("utf8-c0", utf8 / "utf8_ops.c", None, utf8_output.stdout),
        ("utf8-c2", utf8 / "utf8_ops.c", None, utf8_output.stdout),
        ("utf8-rust", None, utf8 / "utf8_ops.rs", utf8_output.stdout),
        ("json-c0", json_dir / "json_escape_ops.c", None, json_output.stdout),
        ("json-c2", json_dir / "json_escape_ops.c", None, json_output.stdout),
        ("json-rust", None, json_dir / "json_escape_ops.rs", json_output.stdout),
    ):
        binary = SCRATCH / f"legacy-u13-{prefix}"
        if source_rs is not None:
            command = ["rustc", "-O", "-o", str(binary), str(source_rs)]
        else:
            option = "-O0" if prefix.endswith("c0") else "-O2"
            command = ["gcc", option, "-o", str(binary), str(source_c)]
        require_ok(run_command(command), f"U13 build {prefix}")
        proc = run(binary, ["200000"])
        require(proc.returncode == 0 and proc.stdout == expected, f"U13: {prefix} output mismatch")
    proc, counts = run_mc(utf8_binary)
    require(proc.returncode == 0 and counts[:3] == (3, 3, 0) and counts[3] == 400088,
            f"U13: interposer counts={counts}")
    positive("U13 UTF-8/JSON benchmark parity")
    compiler = fault_compiler(
        "lib/cmp/bytes.talma",
        b"(if (icmpLt b0 128) (ior (ishl b0 3) 1)",
        b"(if (icmpLt b0 128) (ior (ishl b0 3) 2)", "u5", all_occurrences=True,
    )
    _, binary = build(utf8 / "utf8_ops.talma", "legacy-u13-fault", compiler=compiler)
    proc = run(binary)
    require(not (proc.returncode == 0 and proc.stdout == utf8_output.stdout), "U13: decode fault matched peer output")
    fault("U13 decode advance")


def main() -> int:
    for check in (v1, v2, v3, v4, v5, v6, v7, v8, v9, v10, v11, v12, v13, v14, s3_model, u1, u2, u3, u4, u5, u6, u7, u8, u9, u10, u11, u12, u13):
        check()
    with (SCRATCH / "fault-counts").open("a", encoding="utf-8") as handle:
        handle.write(f"legacy {fault_count}\n")
    with (SCRATCH / "positive-counts").open("a", encoding="utf-8") as handle:
        handle.write(f"legacy {positive_count}\n")
    print(f"legacy arms: {positive_count} positive, {fault_count} fault")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (LegacyError, BehaviorError, OSError, subprocess.SubprocessError) as exc:
        print(f"legacy: FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
