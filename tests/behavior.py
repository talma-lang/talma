#!/usr/bin/env python3
"""Compile, run, and fault-check the retained current behavior fixtures."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ASM = ROOT / "assembler" / "target" / "release" / "talma_assembler"
COMPILER = Path(os.environ.get("TALMA_COMPILER", ROOT / "assembler" / "target" / "release" / "talma_compiler"))
FIXTURES = ROOT / "tests" / "fixtures" / "current"
SCRATCH = Path(os.environ.get("TALMA_GATE_SCRATCH", tempfile.mkdtemp(prefix="talma-behavior-")))
SCRATCH.mkdir(parents=True, exist_ok=True)

# The expected streams were measured with the compiler built from current/frozen.clif.
EXPECTED = {
    "f013_data_no_malloc.talma": "231f646df5be21ea6893a826608079e272860d5331f90ab27843c4dff27881cc",
    "f020_literal_temp.talma": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "f027_errcode_min.talma": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "f045_tail_builder.talma": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "f061_raw_ptr_field.talma": "e12e115acf4552b2568b55e93cbd39394c4ef81c82447fafc997882a02d23677",
    "f069_i64min.talma": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "f077_tuple_no_malloc.talma": "8af4872ca556d3d4923dd823596208e82a985ce6b73bc9a8366ef30722733fc8",
    "f078_nested_let_control.talma": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "f078_stat_binding_drop.talma": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "f079_buffer_rebuild_control.talma": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "f079_buffer_rebuild_drop.talma": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "k10_dir_walk_probe.talma": "481b6ded5e66e1f6f5a694ee66267204ea9de6d168a7e9bc7970cf9065078382",
    "k11_inline_probe.talma": "62fb3598631daa91ab6008418cb7822858aa61a7940556cafe64f4b1c2dc062e",
    "k12_inline_probe.talma": "794af62d8455ab9909341d5352448f8d3460358f0b399bd984230dfe5ddb9419",
    "k13_byte_mask_probe.talma": "bd6ca7c65a8820141d1df8b8348049a992d92556f1fc4849edd316f9dc4b7158",
    "k14_select_probe.talma": "350b5452bffb60224fb8ae2850a4ccb373be0bde8f8a995b634de0affb94b0f1",
    "k20_growth_ownership.talma": "c13f902ab71c4664284efa8de7ae8e334355ea8b08530d09e1093d2037a9aa91",
    "k8_compiler_probe.talma": "425ef27117d49e6f0920b81a7ef2c2d2fbe653efb98a887c66713cba6c324cde",
    "k9_compiler_probe.talma": "718c75156df614e566ad539a0c102ec269500dcefa42f2bac2ea9cbca7726a72",
    "owned_diag_helper_param.talma": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
}


class BehaviorError(RuntimeError):
    pass


positive_count = 0


def positive() -> None:
    global positive_count
    positive_count += 1


def include_args(lib: Path | None = None) -> list[str]:
    roots = [lib or ROOT / "current" / "lib", ROOT / "stdlib" / "lib", ROOT / "collections" / "lib", ROOT / "arcs" / "prereqs" / "lib"]
    return [part for root in roots for part in ("-I", str(root))]


def run_command(args: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None, input_data: bytes | None = None) -> subprocess.CompletedProcess[bytes]:
    try:
        return subprocess.run(args, cwd=cwd, env=env, input=input_data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise BehaviorError(f"cannot run {args[0]}: {exc}") from exc


def require_ok(proc: subprocess.CompletedProcess[bytes], label: str) -> None:
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", "replace").splitlines()
        raise BehaviorError(f"{label} failed rc={proc.returncode}: {detail[:2]}")


def compiler_assembler(compiler: Path) -> Path:
    marker = compiler.with_name(f"{compiler.name}.assembler")
    if not marker.is_file():
        return ASM
    value = marker.read_text(encoding="utf-8").strip()
    if not value:
        raise BehaviorError(f"compiler assembler marker is empty: {marker}")
    return Path(value)


def compile_source(
    source: Path,
    tag: str,
    *,
    compiler: Path = COMPILER,
    lib: Path | None = None,
    link: bool = True,
    extra: list[str] | None = None,
    asm: Path | None = None,
    include_roots: list[Path] | None = None,
) -> tuple[Path, Path | None]:
    asm = asm or compiler_assembler(compiler)
    clif = SCRATCH / f"{tag}.clif"
    obj = SCRATCH / f"{tag}.o"
    includes = (
        include_args(lib)
        if include_roots is None
        else [part for root in include_roots for part in ("-I", str(root))]
    )
    proc = run_command([str(compiler), *includes, *(extra or []), str(source)])
    require_ok(proc, f"compile {source.name}")
    if not proc.stdout:
        raise BehaviorError(f"compile {source.name} produced empty CLIF")
    clif.write_bytes(proc.stdout)
    require_ok(run_command([str(asm), str(clif), str(obj)]), f"assemble {tag}")
    binary = None
    if link:
        binary = SCRATCH / tag
        require_ok(run_command(["cc", "-o", str(binary), str(obj)]), f"link {tag}")
    return clif, binary if link else obj


def run_binary(binary: Path, args: list[str] | None = None, *, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[bytes]:
    return run_command([str(binary), *(args or [])], env=env)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fault_source(source: Path, tag: str) -> Path:
    data = source.read_bytes()
    changed = data.replace(b"(defn main", b"(defn main_fault", 1)
    if changed == data:
        raise BehaviorError(f"fault mutation matched no root main in {source.name}")
    path = SCRATCH / f"{tag}.fault.talma"
    path.write_bytes(changed)
    return path


def assembler_wrapper(label: str) -> tuple[Path, Path]:
    log = SCRATCH / f"{label}.assembler.log"
    wrapper = SCRATCH / f"{label}-assembler.sh"
    wrapper.write_text(
        "#!/bin/sh\n"
        f"printf '%s\\n' \"$0\" >> {shlex.quote(str(log))}\n"
        f"exec {shlex.quote(str(ASM))} \"$@\"\n",
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    return wrapper, log


def check_current_fixtures() -> int:
    faults = 0
    for name, expected in sorted(EXPECTED.items()):
        source = FIXTURES / name
        if not source.is_file():
            raise BehaviorError(f"missing fixture {source}")
        _, binary = compile_source(source, f"positive-{name}")
        assert binary is not None
        proc = run_binary(binary)
        if proc.returncode != 0 or digest(proc.stdout) != expected:
            raise BehaviorError(f"positive fixture {name}: rc={proc.returncode} stdout={digest(proc.stdout)} expected={expected}")
        positive()
        mutated = fault_source(source, name)
        try:
            _, fault_binary = compile_source(mutated, f"fault-{name}")
            assert fault_binary is not None
            fault = run_binary(fault_binary)
            accepted = fault.returncode == 0 and digest(fault.stdout) == expected
        except BehaviorError:
            accepted = False
        if accepted:
            raise BehaviorError(f"fault fixture {name} was accepted")
        faults += 1
        print(f"behavior {name}: positive and fault arms ok")
    return faults


MODULES = ROOT / "tests" / "fixtures" / "modules"
EMPTY = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
MODULE_POSITIVE = {
    "basic_root": ("basic_root.talma", (), "dc51b8c96c2d745df3bd5590d990230a482fd247123599548e0632fdbf97fc22"),
    "mod_chain": ("mod_chain/main.talma", (), EMPTY),
    "mod_diamond": ("mod_diamond/main.talma", (), EMPTY),
    "mod_shadow": ("mod_shadow/main.talma", (), EMPTY),
    "mod_reexport": ("mod_reexport/main.talma", (), EMPTY),
    "mod_prio": ("mod_prio/r/main.talma", ("mod_prio/i",), EMPTY),
    "mod_search": ("mod_search/r/main.talma", ("mod_search/d1", "mod_search/d2"), EMPTY),
    "mod_after": ("mod_after/r/main.talma", ("mod_after/i",), EMPTY),
    "mod_enc": ("mod_enc/main.talma", (), EMPTY),
    "mod_extdedup": ("mod_extdedup/main.talma", (), EMPTY),
    "mod_empty": ("mod_empty/main.talma", (), EMPTY),
    "mod_data": ("mod_data/main.talma", (), EMPTY),
    "mod_redata": ("mod_redata/main.talma", (), EMPTY),
    "mod_gen": ("mod_gen/main.talma", (), EMPTY),
    "mod_bytes": ("mod_bytes/main.talma", (), "2689367b205c16ce32ed4200942b8b8b1e262dfc70d9bc9fbc77c49699a4f1df"),
    "root_export": ("root_export_main.talma", (), EMPTY),
    "prec_exit": ("mod_prec_exit/main.talma", (), EMPTY),
    "prec_builtin": ("mod_prec_builtin/main.talma", (), EMPTY),
    "prec_export": ("mod_prec_export/main.talma", (), EMPTY),
    "prec_type": ("mod_prec_type/main.talma", (), EMPTY),
    "prec_local": ("mod_prec_local/main.talma", (), EMPTY),
    "prec_single_exit": ("prec_single_exit.talma", (), EMPTY),
    "prec_single_builtin": ("prec_single_builtin.talma", (), EMPTY),
}


def module_negative() -> dict[str, str]:
    cases = {
        "err_collision/main.talma": "import name collides",
        "err_two/main.talma": "import name collides",
        "err_dup_defn.talma": "duplicate local name",
        "err_dup_data.talma": "duplicate local name",
        "err_dup_bytes.talma": "duplicate local name",
        "err_priv_defn/main.talma": "private or unimported name",
        "err_priv_bytes/main.talma": "private or unimported name",
        "err_priv_data/main.talma": "private or unimported name",
        "mod_extconf/main.talma": "conflicting extern signature",
        "mod_extprivate/main.talma": "private extern name",
        "err_main_nonroot/main.talma": "non-root module may not define or export main",
        "err_main_export/main.talma": "non-root module may not define or export main",
        "err_main_dup.talma": "duplicate main",
        "mod_self/selfroot.talma": "import cycle",
        "err_cycle_direct/main.talma": "import cycle",
        "err_cycle_indirect/main.talma": "import cycle",
        "err_baduse/use_arity.talma": "malformed use form",
        "err_baduse/use_ident.talma": "malformed use form",
        "err_baduse/export_zero.talma": "export form needs at least one name",
        "err_baduse/export_dup.talma": "duplicate export name",
        "err_baduse/export_unknown.talma": "unknown export name",
        "err_baduse/export_str.talma": "malformed export form",
        "mod_missing/main.talma": "module not found",
        "mod_parse/main.talma": "unterminated",
        "err_late_arity/main.talma": "arity mismatch",
    }
    for path in (MODULES / "err_paths").glob("*.talma"):
        cases[path.relative_to(MODULES).as_posix()] = "invalid module path"
    return cases


def expect_compile_error(source: Path, needle: str) -> None:
    proc = run_command([str(COMPILER), *include_args(), str(source)])
    if proc.returncode == 0:
        raise BehaviorError(f"negative fixture compiled: {source}")
    error = proc.stderr.decode("utf-8", "replace")
    if needle not in error:
        raise BehaviorError(f"negative fixture {source.name} lacks diagnostic {needle!r}: {error[:200]}")


def check_modules() -> int:
    faults = 0
    fault_modules = SCRATCH / "modules-fault"
    shutil.copytree(MODULES, fault_modules)
    for name, (relative, include_dirs, expected) in sorted(MODULE_POSITIVE.items()):
        source = MODULES / relative
        extra = [part for directory in include_dirs for part in ("-I", str(MODULES / directory))]
        _, binary = compile_source(source, f"module-{name}", extra=extra)
        assert binary is not None
        proc = run_binary(binary)
        if proc.returncode != 0 or digest(proc.stdout) != expected:
            raise BehaviorError(f"module positive {name}: rc={proc.returncode} stdout={digest(proc.stdout)}")
        positive()
        fault_path = fault_modules / relative
        data = fault_path.read_bytes()
        changed = data.replace(b"(defn main", b"(defn main_fault", 1)
        if changed == data:
            raise BehaviorError(f"module fault mutation matched no main: {name}")
        fault_path.write_bytes(changed)
        fault_extra = [part for directory in include_dirs for part in ("-I", str(fault_modules / directory))]
        try:
            _, fault_binary = compile_source(fault_path, f"module-fault-{name}", extra=fault_extra)
            assert fault_binary is not None
            fault = run_binary(fault_binary)
            accepted = fault.returncode == 0 and digest(fault.stdout) == expected
        except BehaviorError:
            accepted = False
        if accepted:
            raise BehaviorError(f"module fault was accepted: {name}")
        faults += 1

    for relative, needle in sorted(module_negative().items()):
        source = MODULES / relative
        expect_compile_error(source, needle)
        faults += 1
        try:
            expect_compile_error(MODULES / "basic_root.talma", needle)
        except BehaviorError:
            pass
        else:
            raise BehaviorError(f"negative control was accepted for {relative}")

    root_no_main = MODULES / "root_no_main.talma"
    clif, _ = compile_source(root_no_main, "module-root-no-main", link=False)
    if b"function %main(" in clif.read_bytes():
        raise BehaviorError("root without main emitted a main symbol")
    positive()
    fault_root = SCRATCH / "root-no-main-fault.talma"
    fault_root.write_bytes(root_no_main.read_bytes() + b"\n(defn main () i32 0)\n")
    fault_clif, _ = compile_source(fault_root, "module-root-no-main-fault", link=False)
    if b"function %main(" not in fault_clif.read_bytes():
        raise BehaviorError("root-main fault was accepted")
    faults += 1

    good_stdin = run_command([str(COMPILER)], input_data=(MODULES / "stdin_repr.talma").read_bytes())
    if good_stdin.returncode != 0 or not good_stdin.stdout:
        raise BehaviorError("stdin positive fixture failed")
    positive()
    bad_stdin = run_command([str(COMPILER)], input_data=(MODULES / "err_stdin_use.talma").read_bytes())
    if bad_stdin.returncode == 0 or b"use requires a file root" not in bad_stdin.stderr:
        raise BehaviorError("stdin use rejection failed")
    faults += 1
    for args in (["--bad"], ["--"], ["-I"], [str(MODULES / "basic_root.talma"), str(MODULES / "basic_root.talma")]):
        proc = run_command([str(COMPILER), *args], input_data=b"")
        if proc.returncode == 0:
            raise BehaviorError(f"compiler CLI fault was accepted: {args}")
        faults += 1
    print(f"module fixtures: {len(MODULE_POSITIVE)} positive, {len(module_negative())} negative, CLI, stdin and root-main arms ok")
    return faults


def check_multi_compile() -> int:
    driver_source = FIXTURES / "multi_compile_driver.talma"
    mark_source = FIXTURES / "multi_compile_mark.c"
    input_source = FIXTURES / "k14_select_probe.talma"
    driver_clif, driver_obj = compile_source(driver_source, "multi-driver", link=False)
    assert driver_obj is not None
    driver = SCRATCH / "multi-driver"
    require_ok(run_command(["cc", "-o", str(driver), str(driver_obj), str(mark_source), "-ldl"]), "link multi-compile driver")
    direct_clif, _ = compile_source(input_source, "multi-direct", link=False)
    direct = direct_clif.read_bytes()

    def run_cycles(tag: str, mark: Path) -> tuple[subprocess.CompletedProcess[bytes], Path]:
        binary = SCRATCH / tag
        require_ok(run_command(["cc", "-o", str(binary), str(driver_obj), str(mark), "-ldl"]), f"link {tag}")
        out_dir = SCRATCH / f"{tag}-cycles"
        out_dir.mkdir()
        env = os.environ.copy()
        env["TALMA_MC_MAX_CYCLE"] = "1"
        env["TALMA_MC_DIR"] = str(out_dir)
        proc = run_binary(binary, [*include_args(), str(input_source)], env=env)
        return proc, out_dir

    proc, cycles = run_cycles("multi-positive", mark_source)
    require_ok(proc, "run multi-compile driver")
    produced = [cycles / "cycle_0.clif", cycles / "cycle_1.clif"]
    if any(not path.is_file() or path.read_bytes() != direct for path in produced):
        raise BehaviorError("multi-compile cycle output differs from the production compiler")
    positive()

    fault_mark = SCRATCH / "multi-mark-fault.c"
    mark_bytes = mark_source.read_bytes()
    changed = mark_bytes.replace(b"return cycle_limit;", b"return -1;", 1)
    if changed == mark_bytes:
        raise BehaviorError("multi-compile fault mutation matched nothing")
    fault_mark.write_bytes(changed)
    fault_proc, fault_cycles = run_cycles("multi-fault", fault_mark)
    fault_files = list(fault_cycles.glob("cycle_*.clif"))
    if fault_proc.returncode == 0 and fault_files and all(path.read_bytes() == direct for path in fault_files):
        raise BehaviorError("multi-compile fault was accepted")
    print("behavior multi-compile: positive cycle parity and fault arm ok")
    return 1


def check_benchmark_policy() -> int:
    output = SCRATCH / "benchmark-check-result.md"
    runner = str(ROOT / "benchmarks" / "compiler" / "run.sh")
    seed = str(ROOT / "current" / "frozen.clif")
    command = ["bash", runner, "--check", "--out", str(output)]
    proc = run_command(command)
    require_ok(proc, "compiler benchmark check-only arm")
    if output.exists():
        raise BehaviorError("check-only benchmark wrote a result record")
    check_text = proc.stdout.decode("utf-8", "replace")
    if (
        "Callgrind single M=250 child total Ir" not in check_text
        or "two-run identical" not in check_text
    ):
        raise BehaviorError(
            "compiler benchmark check-only arm did not report bounded Callgrind fixture total and two-run equality"
        )
    positive()

    child_asm, child_log = assembler_wrapper("compiler-child")
    parent_asm, parent_log = assembler_wrapper("compiler-parent")
    split_command = [
        "bash", runner, "--check",
        "--asm", str(child_asm),
        "--parent-asm", str(parent_asm),
        "--parent-seed", seed,
        "--out", str(output),
    ]
    proc = run_command(split_command)
    require_ok(proc, "compiler benchmark split-assembler check-only arm")
    split_text = proc.stdout.decode("utf-8", "replace")
    if "controlled-input self-compile CLIF equals seed" not in split_text:
        raise BehaviorError(
            "compiler benchmark split-assembler check did not report controlled-input CLIF equality"
        )
    if (
        "Callgrind single M=250 child total Ir" not in split_text
        or "two-run identical" not in split_text
        or "Callgrind single M=250 parent total Ir" not in split_text
        or "delta" not in split_text
    ):
        raise BehaviorError(
            "compiler benchmark split-assembler check did not report bounded Callgrind child and parent totals"
        )
    for wrapper, log in ((child_asm, child_log), (parent_asm, parent_log)):
        if not log.is_file() or str(wrapper) not in log.read_text(encoding="utf-8"):
            raise BehaviorError(f"compiler benchmark did not use selected assembler: {wrapper}")
    positive()

    faults = 0
    missing_seed = SCRATCH / "missing-benchmark-seed.clif"
    fault = run_command([*command[:-2], "--seed", str(missing_seed), "--out", str(output)])
    if fault.returncode == 0 or b"missing seed" not in fault.stderr:
        raise BehaviorError("benchmark missing-input fault was accepted")
    faults += 1

    missing_asm = SCRATCH / "missing-benchmark-assembler"
    fault = run_command([
        "bash", runner, "--check", "--asm", str(missing_asm), "--out", str(output),
    ])
    if fault.returncode == 0 or b"missing assembler" not in fault.stderr:
        raise BehaviorError("benchmark missing child assembler fault was accepted")
    faults += 1

    fault = run_command([
        "bash", runner, "--check",
        "--asm", str(child_asm), "--parent-asm", str(missing_asm),
        "--parent-seed", seed, "--out", str(output),
    ])
    if fault.returncode == 0 or b"missing parent assembler" not in fault.stderr:
        raise BehaviorError("benchmark missing parent assembler fault was accepted")
    faults += 1

    for label, tool, script in (
        (
            "malformed callgrind_annotate",
            "callgrind_annotate",
            "#!/bin/sh\nprintf 'not a callgrind annotation\\n'\nexit 0\n",
        ),
        (
            "failing valgrind",
            "valgrind",
            "#!/bin/sh\nprintf 'valgrind stub failure\\n' >&2\nexit 1\n",
        ),
    ):
        stub_dir = SCRATCH / f"benchmark-fault-path-{tool}"
        stub_dir.mkdir(parents=True, exist_ok=True)
        stub = stub_dir / tool
        stub.write_text(script, encoding="utf-8")
        stub.chmod(0o755)
        env = os.environ.copy()
        env["PATH"] = f"{stub_dir}:{env.get('PATH', '')}"
        fault = run_command(command, env=env)
        detail = fault.stderr.decode("utf-8", "replace")
        if fault.returncode == 0 or "instrument error" not in detail:
            raise BehaviorError(
                f"benchmark {label} fault was accepted: {detail[:200]}"
            )
        faults += 1
        print(f"benchmark fault: {label} rejected with instrument error")
    print(
        "benchmark check: Callgrind positive, no-timing/no-record positive, and "
        "selected-assembler/missing-input/instrument fault arms ok"
    )
    return faults


def check_build_driver() -> int:
    env = os.environ.copy()
    env["TALMA_COMPILER"] = str(COMPILER)
    output = SCRATCH / "driver-program"
    source = FIXTURES / "f013_data_no_malloc.talma"
    proc = run_command(["bash", str(ROOT / "talma_build.sh"), str(source), "-o", str(output)], env=env)
    require_ok(proc, "talma_build positive arm")
    run = run_binary(output)
    if run.returncode != 0 or digest(run.stdout) != EXPECTED[source.name]:
        raise BehaviorError("talma_build positive output differs")
    positive()
    faults = 0
    bad_args = [
        ["--bad", str(source)],
        [str(source), str(source)],
        ["-I"],
        ["--target", "bad", str(source)],
    ]
    for args in bad_args:
        fault = run_command(["bash", str(ROOT / "talma_build.sh"), *args], env=env)
        if fault.returncode == 0:
            raise BehaviorError(f"talma_build fault was accepted: {args}")
        faults += 1
    print("talma_build: positive and four failure arms ok")
    return faults


def check_workloads() -> int:
    positive_out = SCRATCH / "workloads-positive.md"
    asm, asm_log = assembler_wrapper("workload")
    proc = run_command([
        "bash", str(ROOT / "benchmarks" / "workloads" / "run.sh"),
        "--check", "--asm", str(asm), "--out", str(positive_out),
    ])
    require_ok(proc, "workload output parity")
    if not asm_log.is_file() or str(asm) not in asm_log.read_text(encoding="utf-8"):
        raise BehaviorError("workload benchmark did not use selected assembler")
    print(proc.stdout.decode("utf-8", "replace"), end="")
    check_text = proc.stdout.decode("utf-8", "replace")
    if "talma/c0/c2/clang/rust" not in check_text:
        raise BehaviorError("workload check mode did not report clang peer parity")
    if "talma-safe/rust-safe/talma/c0/c2/clang/rust" not in check_text:
        raise BehaviorError("workload check mode did not report safe peer parity")
    positive()

    raw_out = SCRATCH / "workloads-raw-positive.md"
    raw_proc = run_command([
        "bash", str(ROOT / "benchmarks" / "workloads" / "run.sh"),
        "--check", "--profile", "raw", "--workload", "literal_search",
        "--out", str(raw_out),
    ])
    require_ok(raw_proc, "workload raw profile parity")
    raw_text = raw_proc.stdout.decode("utf-8", "replace")
    if "talma/c0/c2/clang/rust" not in raw_text or "talma-safe" in raw_text:
        raise BehaviorError("workload raw profile check mode reported wrong peer set")
    positive()

    faults = 0
    missing_asm = SCRATCH / "missing-workload-assembler"
    fault = run_command([
        "bash", str(ROOT / "benchmarks" / "workloads" / "run.sh"),
        "--check", "--workload", "literal_search", "--asm", str(missing_asm),
        "--out", str(positive_out),
    ])
    if fault.returncode == 0 or b"missing assembler" not in fault.stderr:
        raise BehaviorError("workload missing assembler fault was accepted")
    faults += 1

    def clang_path(label: str, broken: bool) -> tuple[Path, dict[str, str]]:
        bin_dir = SCRATCH / f"workload-path-{label}"
        if bin_dir.exists():
            shutil.rmtree(bin_dir)
        bin_dir.mkdir(parents=True)
        for tool in ("bash", "python3", "dirname", "readlink", "cc", "gcc", "rustc", "cmp", "as", "ld"):
            target = shutil.which(tool)
            if target is None:
                raise BehaviorError(f"required host tool is missing for clang PATH arm: {tool}")
            (bin_dir / tool).symlink_to(target)
        if broken:
            stub = bin_dir / "clang"
            stub.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            stub.chmod(0o755)
        env = os.environ.copy()
        env["PATH"] = str(bin_dir)
        return bin_dir, env

    _, missing_env = clang_path("missing", False)
    missing_clang = run_command([
        "bash", str(ROOT / "benchmarks" / "workloads" / "run.sh"),
        "--check", "--workload", "literal_search",
        "--out", str(positive_out),
    ], env=missing_env)
    if missing_clang.returncode == 0 or b"missing clang" not in missing_clang.stderr:
        raise BehaviorError("workload missing clang fault was accepted")
    faults += 1
    print("behavior workloads: missing clang fails closed")

    _, broken_env = clang_path("broken", True)
    broken_clang = run_command([
        "bash", str(ROOT / "benchmarks" / "workloads" / "run.sh"),
        "--check", "--workload", "literal_search",
        "--out", str(positive_out),
    ], env=broken_env)
    if broken_clang.returncode == 0 or (
        b"clang -O2 failed" not in broken_clang.stderr and b"missing clang" not in broken_clang.stderr
    ):
        raise BehaviorError("workload broken clang fault was accepted")
    faults += 1
    print("behavior workloads: broken clang fails closed")

    clang_fault_root = SCRATCH / "workloads-clang-fault"
    if clang_fault_root.exists():
        shutil.rmtree(clang_fault_root)
    shutil.copytree(ROOT / "benchmarks" / "workloads", clang_fault_root)
    clang_c = clang_fault_root / "literal_search" / "literal_search.c"
    clang_data = clang_c.read_text(encoding="utf-8")
    marker = "    printf(\"%zu %llu %lld %llu\\n\", n, matches, first, sumpos);"
    if clang_data.count(marker) != 1:
        raise BehaviorError("clang divergent output mutation matched nothing")
    clang_c.write_text(
        clang_data.replace(
            marker,
            "#ifdef __clang__\n    printf(\"clang-only-diff\\n\");\n#endif\n" + marker,
            1,
        ),
        encoding="utf-8",
    )
    clang_divergent = run_command([
        "bash", str(ROOT / "benchmarks" / "workloads" / "run.sh"),
        "--check", "--workloads-root", str(clang_fault_root),
        "--workload", "literal_search", "--out", str(SCRATCH / "workloads-clang-fault.md"),
    ])
    clang_stderr = clang_divergent.stderr.decode("utf-8", "replace")
    if clang_divergent.returncode == 0 or "output mismatch" not in clang_stderr or "clang" not in clang_stderr:
        raise BehaviorError("workload clang output divergence fault was accepted")
    faults += 1
    print("behavior workloads: clang-only output divergence fails before timing")

    fault_root = SCRATCH / "workloads-fault"
    shutil.copytree(ROOT / "benchmarks" / "workloads", fault_root)
    source = fault_root / "literal_search" / "literal_search.talma"
    data = source.read_bytes()
    changed = data.replace(b"(storeI8 110 (iadd buf p))", b"(storeI8 111 (iadd buf p))", 1)
    if changed == data:
        raise BehaviorError("workload fault mutation matched nothing")
    source.write_bytes(changed)
    fault_out = SCRATCH / "workloads-fault.md"
    fault = run_command(["bash", str(ROOT / "benchmarks" / "workloads" / "run.sh"), "--check", "--workloads-root", str(fault_root), "--workload", "literal_search", "--out", str(fault_out)])
    if fault.returncode == 0:
        raise BehaviorError("workload output fault was accepted")
    faults += 1
    safe_fault_root = SCRATCH / "workloads-safe-fault"
    if safe_fault_root.exists():
        shutil.rmtree(safe_fault_root)
    shutil.copytree(ROOT / "benchmarks" / "workloads", safe_fault_root)
    safe_talma = safe_fault_root / "literal_search" / "safe" / "literal_search.talma"
    safe_talma.unlink()
    missing_safe_talma = run_command([
        "bash", str(ROOT / "benchmarks" / "workloads" / "run.sh"),
        "--check", "--workload", "literal_search",
        "--workloads-root", str(safe_fault_root),
        "--out", str(SCRATCH / "workloads-safe-fault.md"),
    ])
    if missing_safe_talma.returncode == 0 or b"missing safe Talma source" not in missing_safe_talma.stderr:
        raise BehaviorError("workload missing safe Talma source fault was accepted")
    faults += 1
    print("behavior workloads: missing safe Talma source fails closed")

    shutil.copytree(ROOT / "benchmarks" / "workloads", safe_fault_root, dirs_exist_ok=True)
    safe_rs = safe_fault_root / "literal_search" / "safe" / "literal_search.rs"
    safe_rs.unlink()
    missing_safe_rs = run_command([
        "bash", str(ROOT / "benchmarks" / "workloads" / "run.sh"),
        "--check", "--workload", "literal_search",
        "--workloads-root", str(safe_fault_root),
        "--out", str(SCRATCH / "workloads-safe-fault.md"),
    ])
    if missing_safe_rs.returncode == 0 or b"missing safe Rust source" not in missing_safe_rs.stderr:
        raise BehaviorError("workload missing safe Rust source fault was accepted")
    faults += 1
    print("behavior workloads: missing safe Rust source fails closed")

    # restore safe sources, then mutate safe Rust output for parity arm
    shutil.rmtree(safe_fault_root)
    shutil.copytree(ROOT / "benchmarks" / "workloads", safe_fault_root)
    safe_rs = safe_fault_root / "literal_search" / "safe" / "literal_search.rs"
    safe_data = safe_rs.read_text(encoding="utf-8")
    marker_safe = '    println!("{} {} {} {}", n, matches, first, sumpos);'
    if safe_data.count(marker_safe) != 1:
        raise BehaviorError("safe Rust output mutation matched nothing")
    safe_rs.write_text(
        safe_data.replace(marker_safe, '    println!("{} {} {} {}", n, matches, first, sumpos + 1);', 1),
        encoding="utf-8",
    )
    safe_divergent = run_command([
        "bash", str(ROOT / "benchmarks" / "workloads" / "run.sh"),
        "--check", "--workload", "literal_search",
        "--workloads-root", str(safe_fault_root),
        "--out", str(SCRATCH / "workloads-safe-fault.md"),
    ])
    safe_stderr = safe_divergent.stderr.decode("utf-8", "replace")
    if safe_divergent.returncode == 0 or "output mismatch" not in safe_stderr or "talma-safe" not in safe_stderr:
        raise BehaviorError("workload safe peer output divergence fault was accepted")
    faults += 1
    print("behavior workloads: safe peer output divergence fails before timing")

    shutil.rmtree(safe_fault_root)
    shutil.copytree(ROOT / "benchmarks" / "workloads", safe_fault_root)
    safe_rs = safe_fault_root / "literal_search" / "safe" / "literal_search.rs"
    safe_data = safe_rs.read_text(encoding="utf-8")
    if "fn main() {" not in safe_data:
        raise BehaviorError("safe Rust unsafe injection point matched nothing")
    safe_rs.write_text(
        safe_data.replace("fn main() {", "fn main() {\n    unsafe { }", 1),
        encoding="utf-8",
    )
    unsafe_fault = run_command([
        "bash", str(ROOT / "benchmarks" / "workloads" / "run.sh"),
        "--check", "--workload", "literal_search",
        "--workloads-root", str(safe_fault_root),
        "--out", str(SCRATCH / "workloads-safe-fault.md"),
    ])
    unsafe_stderr = unsafe_fault.stderr.decode("utf-8", "replace")
    if unsafe_fault.returncode == 0 or "unsafe" not in unsafe_stderr.lower():
        raise BehaviorError("workload unsafe Rust injection fault was accepted")
    faults += 1
    print("behavior workloads: unsafe Rust injection rejected by forbid(unsafe_code)")

    safe_record = run_command([
        sys.executable, "-c",
        "import sys; sys.path.insert(0, sys.argv[1]); import parent; "
        "parent.behavior_malformed_safe_record_arm()",
        str(ROOT / "tests"),
    ])
    require_ok(safe_record, "parent gate malformed safe record arm")
    faults += 1
    print("behavior workloads: malformed safe record rejected by parent gate")

    print("behavior workloads: positive parity, selected-assembler, and fault arms ok")
    faults += check_parent_workload_roots()
    return faults


def check_parent_workload_roots() -> int:
    scratch = SCRATCH / "parent-workload-roots"
    if scratch.exists():
        shutil.rmtree(scratch)
    parent_stdlib = scratch / "parent-stdlib"
    child_stdlib = scratch / "child-stdlib"
    parent_workloads = scratch / "parent-workloads"
    child_workloads = scratch / "child-workloads"
    for root, module, function in (
        (parent_stdlib, "parent_only", "parentOnly"),
        (child_stdlib, "child_only", "childOnly"),
    ):
        directory = root / "std"
        directory.mkdir(parents=True)
        (directory / f"{module}.talma").write_text(
            f"(export {function})\n(defn {function} () i64 42)\n", encoding="utf-8"
        )
    for root, module, function in (
        (parent_workloads, "parent_only", "parentOnly"),
        (child_workloads, "child_only", "childOnly"),
    ):
        directory = root / "literal_search"
        directory.mkdir(parents=True)
        (directory / "literal_search.talma").write_text(
            f'(use "std/{module}")\n'
            '(extern "write" ((fd i32) (buf ptr) (n i64)) i64)\n'
            '(bytes out "ok")\n'
            '(defn main ((argc i32) (argv ptr)) i32\n'
            f'  (let _ ({function})\n'
            '    (let _ (write 1 (addrOf out) 2)\n'
            '      0)))\n',
            encoding="utf-8",
        )
    (child_workloads / "literal_search" / "literal_search.c").write_text(
        '#include <stdio.h>\nint main(void) { fputs("ok", stdout); return 0; }\n',
        encoding="utf-8",
    )
    (child_workloads / "literal_search" / "literal_search.rs").write_text(
        'fn main() { print!("ok"); }\n', encoding="utf-8"
    )
    child_asm, child_log = assembler_wrapper("workload-parent-child")
    parent_asm, parent_log = assembler_wrapper("workload-parent-parent")
    output = scratch / "old-api-output.md"
    command = [
        "bash", str(ROOT / "benchmarks" / "workloads" / "run.sh"),
        "--check", "--workload", "literal_search",
        "--seed", str(ROOT / "current" / "frozen.clif"),
        "--asm", str(child_asm),
        "--stdlib-root", str(child_stdlib),
        "--workloads-root", str(child_workloads),
        "--parent-seed", str(ROOT / "current" / "frozen.clif"),
        "--parent-asm", str(parent_asm),
        "--parent-stdlib-root", str(parent_stdlib),
        "--parent-workloads-root", str(parent_workloads),
        "--profile", "raw",
        "--out", str(output),
    ]
    proc = run_command(command)
    require_ok(proc, "parent/child old-API workload parity")
    if output.exists():
        raise BehaviorError("parent/child check mode wrote a record")
    for wrapper, log in ((child_asm, child_log), (parent_asm, parent_log)):
        if not log.is_file() or str(wrapper) not in log.read_text(encoding="utf-8"):
            raise BehaviorError(f"parent/child workload did not use selected assembler: {wrapper}")
    text = proc.stdout.decode("utf-8", "replace")
    if "talma/talma-parent/c0/c2/clang/rust" not in text or "no timing performed no record written" not in text:
        raise BehaviorError("parent/child check mode did not report six-way parity without timing")
    positive()
    print("behavior parent workloads: parent-only and child-only stdlib symbols accepted")

    faults = 0

    def with_option(args: list[str], option: str, value: Path) -> list[str]:
        changed = args.copy()
        changed[changed.index(option) + 1] = str(value)
        return changed

    def reject(label: str, args: list[str], needle: str) -> None:
        nonlocal faults
        fault = run_command(args)
        if fault.returncode == 0 or needle not in fault.stderr.decode("utf-8", "replace"):
            raise BehaviorError(f"parent/child fault {label} was accepted: {fault.stderr.decode('utf-8', 'replace')[:200]}")
        faults += 1
        print(f"behavior parent workload fault: {label} rejected")

    reject(
        "cross-root stdlib mix",
        with_option(command, "--parent-stdlib-root", child_stdlib),
        "module not found",
    )
    bad_workloads = scratch / "bad-workloads"
    shutil.copytree(child_workloads, bad_workloads)
    (bad_workloads / "literal_search" / "literal_search.c").write_text(
        '#include <stdio.h>\nint main(void) { fputs("bad", stdout); return 0; }\n',
        encoding="utf-8",
    )
    reject(
        "peer output mismatch",
        with_option(command, "--workloads-root", bad_workloads),
        "output mismatch",
    )
    reject(
        "missing parent seed",
        with_option(command, "--parent-seed", scratch / "missing-parent-seed.clif"),
        "missing parent seed",
    )
    reject(
        "missing parent assembler",
        with_option(command, "--parent-asm", scratch / "missing-parent-assembler"),
        "missing parent assembler",
    )
    reject(
        "missing parent stdlib",
        with_option(command, "--parent-stdlib-root", scratch / "missing-parent-stdlib"),
        "missing parent stdlib root",
    )
    reject(
        "missing parent workloads",
        with_option(command, "--parent-workloads-root", scratch / "missing-parent-workloads"),
        "missing parent workloads root",
    )
    missing_source_root = scratch / "missing-parent-source"
    (missing_source_root / "literal_search").mkdir(parents=True)
    reject(
        "missing parent Talma source",
        with_option(command, "--parent-workloads-root", missing_source_root),
        "missing parent Talma source",
    )
    return faults


def main() -> int:
    if not COMPILER.is_file() or not os.access(COMPILER, os.X_OK):
        raise BehaviorError(f"compiler missing or not executable: {COMPILER}")
    if not ASM.is_file() or not os.access(ASM, os.X_OK):
        raise BehaviorError(f"assembler missing or not executable: {ASM}")
    faults = check_current_fixtures()
    faults += check_modules()
    faults += check_multi_compile()
    faults += check_build_driver()
    faults += check_benchmark_policy()
    faults += check_workloads()
    count_file = SCRATCH / "fault-counts"
    with count_file.open("a", encoding="utf-8") as handle:
        handle.write(f"behavior {faults}\n")
    with (SCRATCH / "positive-counts").open("a", encoding="utf-8") as handle:
        handle.write(f"behavior {positive_count}\n")
    print(f"behavior arms run: {positive_count} positive, {faults} fault")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BehaviorError as exc:
        print(f"behavior: FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
