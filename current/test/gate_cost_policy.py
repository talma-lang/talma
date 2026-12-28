#!/usr/bin/env python3
"""Active gate-cost and CI-preservation policy for the talma_k51 tier.

Replaces the retired k29_gate_cost_policy checks with live checks: the k29
gate-cost record sections and timing arithmetic, the inherited CI jobs,
timeouts, runners, commands and non-timing constraints, and the current k36
gate-architecture gate-cost record. Reads static files only; --self-test
executes fire-on-fault arms in a temporary tree.
"""

import argparse
import math
import pathlib
import re
import shutil
import sys
import tempfile

RECORD = "current/GATE_COST.md"
CI_REL = ".github/workflows/ci.yml"
K29_SECTIONS = (
    "## k29 scope and rotation",
    "## k29 mechanisms",
    "## k29 local baseline and final timing",
    "## k29 per-step timing table",
    "## k29 projection arithmetic",
    "## k29 CI durations and timeouts",
    "## k29 mechanism evidence and fire-on-fault arms",
    "## k29 instrument, conditions, and non-claims",
)
K29_TOKENS = (
    "talma_k29", "tiers/talma_k28/", "copy identity 88/88",
    "88 pinned sha256 rows", "82 retained tiers", "90 files",
    "0 changed compiler-source files", "unchanged seed",
    "current/GATE_COST.md", "current/test/k29_gate_cost_policy.py",
    "GATE COST POLICY OK", "K29a", "K29b", "K29c", "K29d",
    "1360245", "fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7",
    "1358847", "b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5",
    "current/lib/cmp/loader.talma",
    "399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728",
    "19 compiler source files", "18 `current/lib/cmp/*.talma` modules",
    "17 `current/lib/cmp/*.talma` modules",
    "warm assembler target reuse", "bounded parallel release-runner group",
    "validated heap and multi-compile cache", "immutable-report Valgrind pin reuse",
    "no compiler pass or translation rule changed", "timing record only",
    "no timing threshold", "no CI timing assertion", "rows=79", "closure:3",
    "F049", "F070", "carried", "F079", "resolved", "T-C3 is not met",
    "no target is marked met", "instrument=/usr/bin/time -p",
    "command=bash current/check-step.sh", "before_real=", "after_real=",
    "reduction_seconds=", "projected_check_seconds=",
    "baseline_check_seconds=1139", "2.3", "ceil",
    "projection_below_1020=yes", "projection_below_960=yes",
    "check_ci_observed_seconds=", "platform_arm64_ci_observed_seconds=",
    "host=", "session=", "conditions=", "instrument_limits=",
    "serial", "byte-identical", "child failure propagation",
    "cache hit", "cache miss", "stale", "poison", "concurrency-safe",
    "immutable-report", "scratch manifest", "warm target",
    "no timing pass/fail threshold", "not a pass/fail threshold",
    "O5b", "K24c", "K25c", "K26c", "K27c", "K28c",
)
CHANGED_ARMS = ("O5b", "K21c", "K22c", "K23c", "K24c", "K25c", "K26c", "K27c", "K28c")
EXPECTED_TIMEOUTS = {"check": "20", "platform-arm64": "15"}
EXPECTED_RUNNERS = {"check": "ubuntu-latest", "platform-arm64": "ubuntu-24.04-arm"}
REQUIRED_CI_RUNS = (
    "bash current/check-docs.sh",
    "bash assembler/check-step.sh",
    "bash current/check-step.sh",
    "bash tiers/talma_o6/check-platform.sh",
    "cargo build --release --locked --manifest-path assembler/Cargo.toml",
)
CI_FORBIDDEN = (
    "continue-on-error", "qemu", "emulat", "cross-compil", "perf_counter",
    "date +%s", "wall-clock", "wall clock", "timing", "elapsed", "threshold",
    "pass/fail", "SECONDS",
)
K36_HEADING = "## k36 gate architecture and gate-cost record"
K36_TOKENS = (
    "talma_k36", "gate architecture tier", "tiers/talma_k35/",
    "copy identity 102/102", "102 pinned sha256 rows", "89 retained tiers",
    "82 files", "0 changed compiler-source files", "19 compiler source files",
    "current/GATE_ARCHITECTURE.md", "current/frozen_history_manifest.json",
    "current/test/frozen_history_audit.py", "current/test/gate_policy_suite.py",
    "current/test/gate_architecture_policy.py", "current/test/current_tier_policy.py",
    "current/test/historical_evidence_policy.py", "current/test/gate_cost_policy.py",
    "current/test/build_frozen_history_manifest.py", "K36a", "B-GATE-MECH",
    "current behavioral regression suite", "no compiler source or seed changed",
    "no ownership release rung", "no compiler pass or translation rule changed",
    "no timing threshold", "no CI timing assertion", "F049", "F070", "carried",
    "F079", "resolved", "rows=79", "closure:3", "OUTCOME T-C3=not met",
)
MET_CLAIM_PATTERN = re.compile(
    r"(?i)\bT-C3\b[^\n]{0,80}\b(?:is|are|was|were)\s+(?:now\s+)?met\b"
    r"|\bT-C3\s*=\s*met\b|\bT-C3\s+met\b"
)


class PolicyError(Exception):
    pass


def fail(message):
    raise PolicyError(message)


def read(root, rel):
    try:
        return (root / rel).read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {rel}: {exc}")


def normalize(text):
    return re.sub(r"\s+", " ", text)


def require_tokens(label, text, tokens):
    norm = normalize(text)
    for token in tokens:
        if normalize(token) not in norm:
            fail(f"{label} missing required token: {token}")


def check_k29(root):
    record = read(root, RECORD)
    positions = []
    for section in K29_SECTIONS:
        count = record.count(section + "\n")
        if count != 1:
            fail(f"gate-cost record section {section} count is {count} expected 1")
        positions.append(record.index(section + "\n"))
    if positions != sorted(positions):
        fail("gate-cost record sections are not in required order")
    require_tokens("current/GATE_COST.md k29", record, K29_TOKENS)

    def field(name):
        match = re.search(rf"(?m)^{re.escape(name)}=(.+)$", record)
        if not match:
            fail(f"missing measurement field: {name}")
        return match.group(1).strip()

    try:
        before = float(field("before_real"))
        after = float(field("after_real"))
        reduction = float(field("reduction_seconds"))
        projected = int(field("projected_check_seconds"))
        baseline_check = int(field("baseline_check_seconds"))
    except ValueError as exc:
        fail(f"malformed measurement field: {exc}")
    if baseline_check != 1139:
        fail(f"baseline_check_seconds is {baseline_check} expected 1139")
    expected_reduction = before - after
    if abs(reduction - expected_reduction) > 0.02:
        fail(f"reduction_seconds {reduction} differs from before_real - after_real {expected_reduction:.2f}")
    if reduction <= 0:
        fail("false reduction claim: after_real is not below before_real")
    expected_projected = baseline_check + math.ceil((after - before) * 2.3)
    if projected != expected_projected:
        fail(f"projected_check_seconds {projected} differs from 1139 + ceil(d * 2.3) {expected_projected}")
    if projected >= 1020:
        fail(f"projected check {projected} is not strictly below 1020")
    if "projection_below_1020=yes" not in record:
        fail("missing projection_below_1020=yes claim")
    claims_below_960 = "projection_below_960=yes" in record
    if claims_below_960 != (projected < 960):
        fail("projection_below_960 claim differs from arithmetic")
    rows = {}
    for line in record.splitlines():
        if not line.startswith("| "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 4 or cells[0] in ("step", "---"):
            continue
        if not re.fullmatch(r"[A-Za-z0-9_]+", cells[0]):
            continue
        try:
            b = float(cells[1])
            a = float(cells[2])
        except ValueError:
            continue
        rows[cells[0]] = (b, a)
    for tag in CHANGED_ARMS:
        if tag not in rows:
            fail(f"per-step timing table missing arm: {tag}")
        b, a = rows[tag]
        if b <= 0 or a < 0:
            fail(f"per-step timing values invalid for {tag}")
    for tag in ("K21c_K23c_group", "K24c_K26c_group"):
        if tag not in rows:
            fail(f"per-step timing table missing group row: {tag}")
        b, a = rows[tag]
        if a >= b:
            fail(f"bounded parallel group {tag} shows no measured reduction")
    if rows["O5b"][1] >= rows["O5b"][0]:
        fail("O5b warm target reuse shows no measured reduction")
    for label in ("host=", "session=", "conditions=", "instrument_limits="):
        if not re.search(rf"(?m)^{re.escape(label)}\S", record):
            fail(f"record missing non-empty {label} field")
    for label in ("check_ci_observed_seconds=", "platform_arm64_ci_observed_seconds="):
        if not re.search(rf"(?m)^{re.escape(label)}\d+(\.\d+)?\s*$", record):
            fail(f"record missing CI duration field {label}")


def check_ci(root):
    ci = read(root, CI_REL)
    for token in CI_FORBIDDEN:
        if token.lower() in ci.lower():
            fail(f"CI workflow carries forbidden timing/fault token: {token}")
    for job, timeout in EXPECTED_TIMEOUTS.items():
        match = re.search(rf"(?m)^  {re.escape(job)}:\n((?:    .*\n|[^ ].*\n)*)", ci)
        if not match:
            fail(f"CI workflow missing required job: {job}")
        block = match.group(1)
        tm = re.search(r"(?m)^    timeout-minutes: (\S+)\s*$", block)
        if not tm:
            fail(f"CI job {job} missing timeout-minutes")
        if tm.group(1) != timeout:
            fail(f"CI job {job} timeout-minutes is {tm.group(1)} expected {timeout}")
        rm = re.search(r"(?m)^    runs-on: (\S+)\s*$", block)
        if not rm or rm.group(1) != EXPECTED_RUNNERS[job]:
            fail(f"CI job {job} runner differs from {EXPECTED_RUNNERS[job]}")
    for run in REQUIRED_CI_RUNS:
        if f"run: {run}" not in ci:
            fail(f"CI workflow missing required run command: {run}")
    if re.search(r"(?im)^\s*[^#]*\b(?:if|then|while)\b[^\n]*(?:\$SECONDS|date \+%s|perf_counter|elapsed)", ci):
        fail("CI workflow carries a timing pass/fail threshold expression")


K37_HEADING = "## k37 stored loader record tuple cell release gate-cost record"
K37_TOKENS = (
    "talma_k37", "stored loader record tuple cell release", "tiers/talma_k36/",
    "copy identity 82/82", "82 pinned sha256 rows", "90 retained tiers", "83 files",
    "1 changed compiler-source file", "current/lib/cmp/loader.talma",
    "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a",
    "1364180", "1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e",
    "current/test/loader_stored_records_release.py", "K37 RELEASE OK", "K37a",
    "B-STORED-RECORDS", "486/15112", "6/120",
    "k37_local_full_gate_command=", "k37_local_wall_seconds=",
    "k37_local_user_seconds=", "k37_local_sys_seconds=",
    "k37_local_conditions=", "k37_local_instrument_limits=",
    "k37_expected_increment=", "k37_ci_pr_check_observed_seconds=",
    "k37_ci_pr_platform_arm64_observed_seconds=", "k37_ci_conditions=",
    "k37_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
    "OUTCOME T-C3=not met", "no target is marked met", "rows=79", "closure:3",
    "F049", "F070", "carried", "F079", "resolved",
)


def check_k37(root):
    record = read(root, RECORD)
    count = record.count(K37_HEADING + "\n")
    if count != 1:
        fail(f"k37 gate-cost heading count is {count} expected 1")
    body = record[record.index(K37_HEADING + "\n"):]
    for token in K37_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k37 missing required token: {token}")
    for field in ("k37_local_wall_seconds", "k37_local_user_seconds", "k37_local_sys_seconds",
                  "k37_ci_pr_check_observed_seconds", "k37_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k37 gate-cost record missing numeric field: {field}")
    for field in ("k37_local_full_gate_command", "k37_local_conditions",
                  "k37_local_instrument_limits", "k37_expected_increment", "k37_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k37 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k37 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


def check_k36(root):
    record = read(root, RECORD)
    count = record.count(K36_HEADING + "\n")
    if count != 1:
        fail(f"k36 gate-cost heading count is {count} expected 1")
    body = record[record.index(K36_HEADING + "\n"):]
    require_tokens("current/GATE_COST.md k36", record, K36_TOKENS)
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k36 gate-cost record carries positive T-C3 met claim: {match.group(0)}")



K38_HEADING = "## k38 loader allocation record release gate-cost record"
K38_TOKENS = (
    "talma_k38", "loader allocation record release", "tiers/talma_k37/",
    "copy identity 83/83", "83 pinned sha256 rows", "91 retained tiers", "84 files",
    "1 changed compiler-source file", "current/lib/cmp/loader.talma",
    "1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609",
    "1366982", "dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae",
    "current/test/loader_alloc_records_release.py", "K38 RELEASE OK", "K38a",
    "B-LOADER-ALLOC-RECORDS", "12797/1024544", "24/1984",
    "k38_local_full_gate_command=", "k38_local_wall_seconds=",
    "k38_local_user_seconds=", "k38_local_sys_seconds=",
    "k38_local_conditions=", "k38_local_instrument_limits=",
    "k38_expected_increment=", "k38_ci_pr_check_observed_seconds=",
    "k38_ci_pr_platform_arm64_observed_seconds=", "k38_ci_conditions=",
    "k38_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
    "OUTCOME T-C3=not met", "no target is marked met", "rows=79", "closure:3",
    "F049", "F070", "carried", "F079", "resolved",
)


def check_k38(root):
    record = read(root, RECORD)
    count = record.count(K38_HEADING + "\n")
    if count != 1:
        fail(f"k38 gate-cost heading count is {count} expected 1")
    body = record[record.index(K38_HEADING + "\n"):]
    for token in K38_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k38 missing required token: {token}")
    for field in ("k38_local_wall_seconds", "k38_local_user_seconds", "k38_local_sys_seconds",
                  "k38_ci_pr_check_observed_seconds", "k38_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k38 gate-cost record missing numeric field: {field}")
    for field in ("k38_local_full_gate_command", "k38_local_conditions",
                  "k38_local_instrument_limits", "k38_expected_increment", "k38_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k38 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k38 gate-cost record carries positive T-C3 met claim: {match.group(0)}")

K39_HEADING = "## k39 workload measurement record tier gate-cost record"
K39_TOKENS = (
    "talma_k39", "measurement and docs tier", "fresh k31 workload rerun",
    "tiers/talma_k38/", "copy identity 84/84", "84 pinned sha256 rows",
    "92 retained tiers", "84 files", "0 changed compiler-source files",
    "19 compiler source files", "current/frozen.clif", "1366982",
    "dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae",
    "no compiler source or seed change", "no ownership release rung",
    "no workload rerun", "no compiler benchmark rerun", "K39a",
    "k39_local_full_gate_command=", "k39_local_wall_seconds=",
    "k39_local_user_seconds=", "k39_local_sys_seconds=",
    "k39_local_conditions=", "k39_local_instrument_limits=",
    "k39_expected_increment=", "k39_ci_pr_check_observed_seconds=",
    "k39_ci_pr_platform_arm64_observed_seconds=", "k39_ci_conditions=",
    "k39_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
    "OUTCOME T-C3=not met", "no new target is marked met", "rows=79", "closure:3",
    "F049", "F070", "carried", "F079", "resolved",
)


def check_k39(root):
    record = read(root, RECORD)
    count = record.count(K39_HEADING + "\n")
    if count != 1:
        fail(f"k39 gate-cost heading count is {count} expected 1")
    body = record[record.index(K39_HEADING + "\n"):]
    for token in K39_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k39 missing required token: {token}")
    for field in ("k39_local_wall_seconds", "k39_local_user_seconds", "k39_local_sys_seconds",
                  "k39_ci_pr_check_observed_seconds", "k39_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k39 gate-cost record missing numeric field: {field}")
    for field in ("k39_local_full_gate_command", "k39_local_conditions",
                  "k39_local_instrument_limits", "k39_expected_increment", "k39_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k39 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k39 gate-cost record carries positive T-C3 met claim: {match.group(0)}")



K40_HEADING = "## k40 loader return tuple release gate-cost record"
K40_TOKENS = (
    "talma_k40", "caller-owned mlLoadProgram return tuple release", "tiers/talma_k39/",
    "copy identity 84/84", "84 pinned sha256 rows", "93 retained tiers", "85 files",
    "1 changed compiler-source file", "current/src/compiler.talma",
    "9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f",
    "1367066", "28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce",
    "current/test/loader_return_tuple_release.py", "K40 RELEASE OK", "K40a",
    "B-LOADER-RETURN-TUPLE", "1/32",
    "k40_local_full_gate_command=", "k40_local_wall_seconds=",
    "k40_local_user_seconds=", "k40_local_sys_seconds=",
    "k40_local_conditions=", "k40_local_instrument_limits=",
    "k40_expected_increment=", "k40_ci_pr_check_observed_seconds=",
    "k40_ci_pr_platform_arm64_observed_seconds=", "k40_ci_conditions=",
    "k40_ci_pr_check_steps=", "k40_ci_pr_platform_arm64_steps=",
    "k40_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
    "OUTCOME T-C3=not met", "no target is marked met", "rows=79", "closure:3",
    "F049", "F070", "carried", "F079", "resolved",
)


def check_k40(root):
    record = read(root, RECORD)
    count = record.count(K40_HEADING + "\n")
    if count != 1:
        fail(f"k40 gate-cost heading count is {count} expected 1")
    body = record[record.index(K40_HEADING + "\n"):]
    for token in K40_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k40 missing required token: {token}")
    for field in ("k40_local_wall_seconds", "k40_local_user_seconds", "k40_local_sys_seconds",
                  "k40_ci_pr_check_observed_seconds", "k40_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k40 gate-cost record missing numeric field: {field}")
    for field in ("k40_local_full_gate_command", "k40_local_conditions",
                  "k40_local_instrument_limits", "k40_expected_increment", "k40_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k40 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k40 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K41_HEADING = "## k41 per-module localAll pair and list release gate-cost record"
K41_TOKENS = (
    "talma_k41", "per-module localAll pair and list release", "tiers/talma_k40/",
    "copy identity 85/85", "85 pinned sha256 rows", "94 retained tiers", "86 files",
    "1 changed compiler-source file", "current/lib/cmp/loader.talma",
    "238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5",
    "1368403", "db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df",
    "current/test/loader_local_pairs_release.py", "K41 RELEASE OK", "K41a",
    "B-LOADER-LOCAL-PAIRS", "1683/46200", "24/632",
    "k41_local_full_gate_command=", "k41_local_wall_seconds=",
    "k41_local_user_seconds=", "k41_local_sys_seconds=",
    "k41_local_conditions=", "k41_local_instrument_limits=",
    "k41_expected_increment=", "k41_ci_pr_check_observed_seconds=",
    "k41_ci_pr_platform_arm64_observed_seconds=", "k41_ci_conditions=",
    "k41_ci_pr_check_steps=", "k41_ci_pr_platform_arm64_steps=",
    "k41_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
    "OUTCOME T-C3=not met", "no target is marked met", "rows=79", "closure:3",
    "F049", "F070", "carried", "F079", "resolved",
)


def check_k41(root):
    record = read(root, RECORD)
    count = record.count(K41_HEADING + "\n")
    if count != 1:
        fail(f"k41 gate-cost heading count is {count} expected 1")
    body = record[record.index(K41_HEADING + "\n"):]
    for token in K41_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k41 missing required token: {token}")
    for field in ("k41_local_wall_seconds", "k41_local_user_seconds", "k41_local_sys_seconds",
                  "k41_ci_pr_check_observed_seconds", "k41_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k41 gate-cost record missing numeric field: {field}")
    for field in ("k41_local_full_gate_command", "k41_local_conditions",
                  "k41_local_instrument_limits", "k41_expected_increment", "k41_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k41 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k41 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K42_HEADING = "## k42 loader root and include-dir pair and list release gate-cost record"
K42_TOKENS = (
    "talma_k42", "loader root and include-dir pair and list release",
    "tiers/talma_k41/", "copy identity 86/86", "86 pinned sha256 rows",
    "95 retained tiers", "87 files", "1 changed compiler-source file",
    "current/lib/cmp/loader.talma",
    "2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d",
    "1369806", "cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a",
    "current/test/loader_root_pairs_release.py", "K42 RELEASE OK", "K42a",
    "B-LOADER-ROOT-PAIRS", "6/208", "6 blocks / 208 bytes",
    "k42_local_full_gate_command=", "k42_local_wall_seconds=",
    "k42_local_user_seconds=", "k42_local_sys_seconds=",
    "k42_local_conditions=", "k42_local_instrument_limits=",
    "k42_expected_increment=", "k42_ci_pr_check_observed_seconds=",
    "k42_ci_pr_platform_arm64_observed_seconds=", "k42_ci_conditions=",
    "k42_ci_pr_check_steps=", "k42_ci_pr_platform_arm64_steps=",
    "k42_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
    "OUTCOME T-C3=not met", "no target is marked met", "rows=79", "closure:3",
    "F049", "F070", "carried", "F079", "resolved",
)


def check_k42(root):
    record = read(root, RECORD)
    count = record.count(K42_HEADING + "\n")
    if count != 1:
        fail(f"k42 gate-cost heading count is {count} expected 1")
    body = record[record.index(K42_HEADING + "\n"):]
    for token in K42_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k42 missing required token: {token}")
    for field in ("k42_local_wall_seconds", "k42_local_user_seconds", "k42_local_sys_seconds",
                  "k42_ci_pr_check_observed_seconds", "k42_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k42 gate-cost record missing numeric field: {field}")
    for field in ("k42_local_full_gate_command", "k42_local_conditions",
                  "k42_local_instrument_limits", "k42_expected_increment", "k42_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k42 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k42 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K43_HEADING = "## k43 loader context internal-list release gate-cost record"
K43_TOKENS = (
    "talma_k43", "loader context internal-list release", "context internal-list release",
    "tiers/talma_k42/", "copy identity 87/87", "87 pinned sha256 rows",
    "96 retained tiers", "88 files", "1 changed compiler-source file",
    "current/lib/cmp/loader.talma",
    "711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc",
    "1370177", "a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef",
    "current/test/loader_context_lists_release.py", "K43 RELEASE OK", "K43a",
    "B-LOADER-CONTEXT-LISTS", "8/864", "8/384", "8 blocks / 864 bytes",
    "k43_local_full_gate_command=", "k43_local_wall_seconds=",
    "k43_local_user_seconds=", "k43_local_sys_seconds=",
    "k43_local_conditions=", "k43_local_instrument_limits=",
    "k43_parallel_group_serial_sum_seconds=", "k43_parallel_group_wall_seconds=",
    "k43_parallel_group_saved_seconds=", "k43_parallel_group_conditions=",
    "k43_expected_increment=", "k43_ci_pr_check_observed_seconds=",
    "k43_ci_pr_platform_arm64_observed_seconds=", "k43_ci_conditions=",
    "k43_ci_pr_check_steps=", "k43_ci_pr_platform_arm64_steps=",
    "k43_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
    "OUTCOME T-C3=not met", "no target is marked met", "rows=79", "closure:3",
    "F049", "F070", "carried", "F079", "resolved",
)


def check_k43(root):
    record = read(root, RECORD)
    count = record.count(K43_HEADING + "\n")
    if count != 1:
        fail(f"k43 gate-cost heading count is {count} expected 1")
    body = record[record.index(K43_HEADING + "\n"):]
    for token in K43_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k43 missing required token: {token}")
    for field in ("k43_local_wall_seconds", "k43_local_user_seconds", "k43_local_sys_seconds",
                  "k43_parallel_group_serial_sum_seconds", "k43_parallel_group_wall_seconds",
                  "k43_parallel_group_saved_seconds",
                  "k43_ci_pr_check_observed_seconds", "k43_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k43 gate-cost record missing numeric field: {field}")
    for field in ("k43_local_full_gate_command", "k43_local_conditions",
                  "k43_local_instrument_limits", "k43_parallel_group_conditions",
                  "k43_expected_increment", "k43_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k43 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k43 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K44_HEADING = "## k44 L2 byte-induction fill peephole gate-cost record"
K44_TOKENS = (
    "talma_k44", "L2 byte-induction fill peephole", "byte-induction fill peephole",
    "tiers/talma_k43/", "copy identity 88/88", "88 pinned sha256 rows",
    "97 retained tiers", "89 files", "1 changed compiler-source file",
    "current/lib/cmp/emit.talma",
    "1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc",
    "1408892", "6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70",
    "current/test/byte_induction_fill.py", "K44 BYTE-INDUCTION OK", "K44a",
    "B-BYTE-INDUCTION-FILL", "21193", "21211", "4007", "3999", "688", "706",
    "k44_local_full_gate_command=", "k44_local_wall_seconds=",
    "k44_local_user_seconds=", "k44_local_sys_seconds=",
    "k44_local_conditions=", "k44_local_instrument_limits=",
    "k44_new_step_wall_seconds=",
    "k44_expected_increment=", "k44_ci_pr_check_observed_seconds=",
    "k44_ci_pr_platform_arm64_observed_seconds=", "k44_ci_conditions=",
    "k44_ci_pr_check_steps=", "k44_ci_pr_platform_arm64_steps=",
    "k44_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
    "OUTCOME T-C3=not met", "no target is marked met", "rows=79", "closure:3",
    "F049", "F070", "carried", "F079", "resolved",
)
K45_CORE_TOKENS = (
    'talma_k45', 'L4 STOP record and json_filter profiling tier', 'json_filter profiling tier',
    'tiers/talma_k44/', 'copy identity 89/89', '89 pinned sha256 rows',
    '98 retained tiers', '89 files', '0 changed compiler-source files',
    '19 unchanged compiler source files', '19 compiler source files', 'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f', 'current/lib/cmp/emit.talma', '1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc',
    'current/frozen.clif', '1408892', '6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70',
    'clif_A == clif_B == clif_C == current/frozen.clif', 'K45a', 'K44a',
    'no compiler source or seed change', 'no compiler pass or translation rule changed', 'no new B-* step',
    'no compiler benchmark rerun', 'current/COMPILER_BENCHMARK.md stays unchanged', 'no committed workload record rewrite in k45',
    'matched json_filter baseline is recorded in k45 evidence', 'k31 workload record preserved', 'current/GATE_ARCHITECTURE.md',
    'current/GATE_COST.md', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/frozen_history_manifest.json', 'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py', 'current/test/gate_architecture_policy.py', 'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py', 'current/test/gate_cost_policy.py', 'current/test/build_frozen_history_manifest.py',
    '65,593', '11,387', '0.011655',
    '10.591', '0.011534', '16384 40 802777',
    'vA', 'vB', 'vC',
    'vH', 'vMax', 'vG',
    '68,869', '+3,276 B', '11,747',
    '+360 B', '0.010857', '-6.85%',
    '10.081', '-4.8%', '0.010926',
    '-5.27%', 'vA word-8 loops', '+5,894 B',
    '+152 B', '-6.7%', '+6,369 B',
    '+568 B', '25,826,253', '25,824,358',
    '0.010337', '+2,966 B', '+288 B',
    '10.080', '+2,658 B', '-8 B',
    '9.840', '10.738', '-8.36%',
    '+2,074 B', '+144 B', '1.964',
    '4.47M', '7.16M', '9.68M',
    '12.3x', '44.7M', '3.63M',
    '7.7 ms', '-2 to -5 KB', '-150 to -400 B',
    '2026-12-25', 'falsifier', 'refute',
    'tested stdlib-only candidates', '10% threshold', 'M6/M7/API constraints',
    'no talma_k45 performance tier landed', 'not a proof', 'untested legal candidates',
    'Stat representation/allocation removal', 'compiler-side RC/drop/accessor work', 'new stdlib API',
    'relaxing M6/M7 declarations', 'separate charter', '0.140644',
    '0.243268', '0.070222', '0.050229',
    '0.58x', '2.00x', '2.80x',
    '0.009036', '0.009274', '4.213e-08',
    '0.015780', '0.016015', '1.815e-08',
    '0.004954', '0.005059', '3.099e-08',
    '0.003805', '0.003915', '1.971e-08',
    '0.57x', '1.92x', '2.65x',
    '0.033932', '0.034968', '3.286e-07',
    '0.060292', '0.061321', '2.157e-07',
    '0.017804', '0.018250', '4.890e-08',
    '0.012652', '0.013184', '1.283e-07',
    '0.137152', '2.902e-06', '0.241427',
    '1.984e-06', '0.069819', '9.927e-08',
    '0.049507', '1.023e-07', '107296',
    '107792', '107556', '108160',
    '9100 8082', '36400 16383', '145600 39028',
    '0.000798', '3.77x', '4.02x',
    '1.83x', '2.37x', 'quiet host',
    'output equality', 'cmp', '32 GB vmem',
    '4 GB compile', '60 s watchdog', 'perf version 7.3.9',
    'perf_event_paranoid=2', 'instructions:u', 'cycles:u',
    '3,172,584,692', '2,090,897,343', '1,397,727,920',
    '742,556,370', '360,612,526', '251,576,501',
    '1.52x', '2.27x', '2.06x',
    '2.95x', '0.136432', '0.002003',
    '0.065400', '0.004279', '0.045519',
    '0.004035', '446', '452',
    '465', '563 samples', '752,742,585',
    '21.10%', '17.11%', '16.56%',
    '16.07%', '8.67%', '5.59%',
    '3.90%', '3.43%', '3.32%',
    '3.07%', '0.72%', '48.52%',
    '51.02%', 'jExpect', 'jNumGo',
    'digGo', 'appStr', 'appNum',
    'jRec', 'revRange', 'jStrGo',
    'genGo', 'jHex4', 'jArrayGo',
    'scratch phase clock', 'json_filter_phase2.talma', 'not production timing',
    'instrumentation overhead', '0.139842', '0.138417',
    '-1.02%', '69.658059', '68.607643',
    '137.908784', '0.003080', '0.016110',
    '0.164919', '0.000240', '0.508',
    'heap interposer', 'HEAPCOUNT', '2 malloc',
    '2 free', '204,800,128', 'libc',
    'syscall', 'allocation/RC/drop', 'generation',
    'parse/filter', 'output', 'cannot see',
    'kernel time', 'line-level', 'scalar/stack',
    'overreads', 'T-W3', 'no T-W3 code change in k45',
    'ranked', 'dominant', 'not separated',
    'OUTCOME T-C3=not met', 'no target is marked met', 'T-C3 is not met',
    'rows=79', 'closure:3', 'F049',
    'F070', 'carried', 'F079',
    'resolved', 'candidate 2 slice 2', 'non-escaping transient builders',
    'escape analysis', 'explicitly deferred', 'remaining-debt note',
    'candidate 3 root-drop implementation has not started', 'no process-exit registry or arena', 'no timing threshold',
    'no CI timing assertion',
)


K46_CORE_TOKENS = (
    'talma_k46',
    'T-W3 append-copy unroll peephole',
    'append-copy unroll peephole',
    'tiers/talma_k45/',
    'copy identity 89/89',
    '89 pinned sha256 rows',
    '99 retained tiers',
    '90 files',
    '1 changed compiler-source file',
    '18 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'ee9a73efcfa1f7614064b87705b44081312e47ef3de7c955654e839c1486cd99',
    '1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1439400',
    '67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35',
    '1408892',
    '6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'current/test/t_w3_digit_append.py',
    'K46 T-W3 DIGIT-APPEND OK',
    'B-DIGIT-APPEND-LOWERING',
    'K46a',
    'K45a',
    'current/GATE_ARCHITECTURE.md',
    'current/GATE_COST.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'candidate 1 constant-divisor strength reduction',
    'candidate 2 shared quotient/remainder',
    'candidate 3 append-copy unroll',
    'rejected',
    'selected',
    'no measurable gain',
    'already strength-reduced by Cranelift',
    'already merged by Cranelift GVN',
    '8 byte lanes',
    'no word-size read',
    'no out-of-bounds read',
    'empty',
    'one-byte',
    'embedded-escape',
    'long',
    'non-NUL',
    'INT64_MIN',
    'INT64_MAX',
    '0.140971',
    '0.124945',
    '-11.37%',
    '0.139005',
    '0.123478',
    '-11.17%',
    '3,172,584,692',
    '2,943,784,665',
    '742,960,209',
    '656,172,619',
    '29,379',
    '30,934',
    '+1,555',
    '631',
    '2,186',
    '6,087',
    '6,287',
    '+200',
    '9100 8082',
    '36400 16383',
    '145600 39028',
    'T-W3',
    'not met',
    'thresholds unchanged',
    '1.77x',
    '2.49x',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'literal_search',
    'dir_walk',
    'expr_interp',
    'sort_map',
    '0.207853',
    '0.188251',
    '-9.43%',
    '126332',
    '120452',
    '2663086',
    '2651623',
    '55',
    '34517',
    'self-compile free',
    '2663031',
    '2617106',
    '95133680',
    '95085944',
    'no non-free metric above 10%',
    'scaling fixtures',
    '0.191173',
    '0.188135',
    '-1.59%',
    '120216',
    '120100',
    'Valgrind',
    '--leak-check=no',
    '0 errors from 0 contexts',
    'no leak cleanliness is claimed',
    'linux-glibc-x86_64',
    'linux-glibc-aarch64',
    'aarch64 execution is not measured on the x86_64 host',
    'falsifier',
    '10% payoff',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'no timing threshold',
    'no CI timing assertion',
    'no committed workload record rewrite in k46',
    'matched parent/child json_filter rerun is recorded',
    'k31 workload record preserved',
)

def check_k44(root):
    record = read(root, RECORD)
    count = record.count(K44_HEADING + "\n")
    if count != 1:
        fail(f"k44 gate-cost heading count is {count} expected 1")
    body = record[record.index(K44_HEADING + "\n"):]
    for token in K44_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k44 missing required token: {token}")
    for field in ("k44_local_wall_seconds", "k44_local_user_seconds", "k44_local_sys_seconds",
                  "k44_new_step_wall_seconds",
                  "k44_ci_pr_check_observed_seconds", "k44_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k44 gate-cost record missing numeric field: {field}")
    for field in ("k44_local_full_gate_command", "k44_local_conditions",
                  "k44_local_instrument_limits", "k44_expected_increment", "k44_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k44 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k44 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K45_HEADING = "## k45 L4 STOP record and json_filter profiling tier gate-cost record"
K45_TOKENS = K45_CORE_TOKENS + (
    "k45_local_full_gate_command=", "k45_local_wall_seconds=",
    "k45_local_user_seconds=", "k45_local_sys_seconds=",
    "k45_local_conditions=", "k45_local_instrument_limits=",
    "k45_new_step_wall_seconds=",
    "k45_expected_increment=", "k45_ci_pr_check_observed_seconds=",
    "k45_ci_pr_platform_arm64_observed_seconds=", "k45_ci_conditions=",
    "k45_ci_pr_check_steps=", "k45_ci_pr_platform_arm64_steps=",
    "k45_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
)


def check_k45(root):
    record = read(root, RECORD)
    count = record.count(K45_HEADING + "\n")
    if count != 1:
        fail(f"k45 gate-cost heading count is {count} expected 1")
    body = record[record.index(K45_HEADING + "\n"):]
    for token in K45_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k45 missing required token: {token}")
    for field in ("k45_local_wall_seconds", "k45_local_user_seconds", "k45_local_sys_seconds",
                  "k45_new_step_wall_seconds",
                  "k45_ci_pr_check_observed_seconds", "k45_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k45 gate-cost record missing numeric field: {field}")
    for field in ("k45_local_full_gate_command", "k45_local_conditions",
                  "k45_local_instrument_limits", "k45_expected_increment", "k45_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k45 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k45 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K46_CONTROL_SPREAD_TOKENS = (
    'parent_control_spread_kib=420 child_control_spread_kib=324',
    'tier history: k42 428/552, k43 156/584, k44 420/324, k45 420/324',
    'same-tree rerun evidence: spread 384 and 164 KiB',
    'identical deterministic series',
    'implementer observed samples: 300/452, 272/368, 460, 148, 268',
    'Exact equality on these two fields is not a deterministic invariant',
    'correction is independent of the T-W3 lowering candidate',
    'numeric presence in gate and validator',
    'FIXED line missing or non-numeric parent_control_spread_kib',
    'missing_control_spread and nonnumeric_control_spread',
    'k42faults count 9 -> 11',
    'peak_rss_growth_above_control_spread and series_identical remain unchanged and are still executed',
    'all other K42 tokens and fault arms remain byte-identical except the two new fault arms and count updates',
    'no other inherited assertion, pin, or fault arm was changed except the two new arms and their counts',
)

K47_CORE_TOKENS = (
    'talma_k47',
    'T-W3 literal-match lowering',
    'literal-match loop lowering',
    'tiers/talma_k46/',
    'copy identity 90/90',
    '90 pinned sha256 rows',
    '100 retained tiers',
    '91 files',
    '1 changed compiler-source file',
    '18 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    '875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb',
    'ee9a73efcfa1f7614064b87705b44081312e47ef3de7c955654e839c1486cd99',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1478585',
    'a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46',
    '1439400',
    '67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'current/test/t_w3_parse_lowering.py',
    'K47 T-W3 PARSE-LOWERING OK',
    'B-PARSE-LOWERING',
    'K47a',
    'K46a',
    'current/GATE_ARCHITECTURE.md',
    'current/GATE_COST.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'candidate 1 paired signed range-check lowering',
    'candidate 2 literal-match loop lowering',
    'rejected',
    'selected',
    'below 10%',
    '8 sequential byte lanes',
    'no word-size read',
    'no read past the literal terminator',
    'empty',
    'one-byte',
    'seven',
    'eight',
    'nine',
    'sixteen',
    'long',
    'NUL terminator',
    'mismatch at each lane',
    'overlapping literal/input',
    'high-bit bytes',
    '2,943,784,662',
    '657,411,682',
    '488 samples',
    'lost samples 0',
    'perf version 7.3.9',
    'perf_event_paranoid=2',
    'parse/filter total',
    'generation total',
    'jExpect',
    'jNumGo',
    'digGo',
    '0.123934',
    '0.104698',
    '-15.52%',
    '1.49x',
    '2.10x',
    '0.080',
    '9100 8082',
    '36400 16383',
    '145600 39028',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'literal_search',
    'dir_walk',
    'expr_interp',
    'sort_map',
    '0.207305',
    '0.187963',
    '-9.33%',
    '0.189011',
    '0.187436',
    '-0.83%',
    '123964',
    '123704',
    '2725402',
    '35088',
    '2690314',
    '97421840',
    'no non-free metric above 10%',
    'scaling fixtures',
    'Valgrind',
    '--leak-check=no',
    '0 errors from 0 contexts',
    'no leak cleanliness is claimed',
    'linux-glibc-x86_64',
    'linux-glibc-aarch64',
    'aarch64 execution is not measured on the x86_64 host',
    'falsifier',
    '10% payoff',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'no timing threshold',
    'no CI timing assertion',
    'no committed workload record rewrite in k47',
    'matched parent/child json_filter rerun is recorded',
    'k31 workload record preserved',
)
K47_HEADING = "## k47 T-W3 literal-match lowering gate-cost record"
K47_TOKENS = K47_CORE_TOKENS + (
    "k47_local_full_gate_command=", "k47_local_wall_seconds=",
    "k47_local_user_seconds=", "k47_local_sys_seconds=",
    "k47_local_conditions=", "k47_local_instrument_limits=",
    "k47_new_step_wall_seconds=",
    "k47_expected_increment=", "k47_ci_pr_check_observed_seconds=",
    "k47_ci_pr_platform_arm64_observed_seconds=", "k47_ci_conditions=",
    "k47_ci_pr_check_steps=", "k47_ci_pr_platform_arm64_steps=",
    "k47_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
)


def check_k47(root):
    record = read(root, RECORD)
    count = record.count(K47_HEADING + "\n")
    if count != 1:
        fail(f"k47 gate-cost heading count is {count} expected 1")
    body = record[record.index(K47_HEADING + "\n"):]
    for token in K47_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k47 missing required token: {token}")
    for field in ("k47_local_wall_seconds", "k47_local_user_seconds", "k47_local_sys_seconds",
                  "k47_new_step_wall_seconds",
                  "k47_ci_pr_check_observed_seconds", "k47_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k47 gate-cost record missing numeric field: {field}")
    for field in ("k47_local_full_gate_command", "k47_local_conditions",
                  "k47_local_instrument_limits", "k47_expected_increment", "k47_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k47 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k47 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K48_CORE_TOKENS = (
    'talma_k48',
    'STOP record and latency-bound analysis',
    'tiers/talma_k47/',
    'copy identity 91/91',
    '91 pinned sha256 rows',
    '101 retained tiers',
    '91 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    '875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1478585',
    'a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K48a',
    'K47a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'no compiler benchmark rerun',
    'current/COMPILER_BENCHMARK.md stays unchanged',
    'no committed workload record rewrite in k48',
    'k31 workload record preserved',
    'no talma_k48 performance tier landed',
    'no /tmp evidence remains',
    'no PR or branch from the k48 attempt exists',
    'perf version 7.3.9',
    'perf_event_paranoid=2',
    '2,759,784,624',
    '548,819,557',
    '2759784614, 2759784620, 2759784624, 2759784626, 2759784638',
    '548466507, 548676009, 548819557, 552208950, 556215627',
    '422 samples',
    '551,152,856',
    'Total Lost Samples: 0',
    'digGo',
    'appStr',
    'jNumGo',
    'jExpect',
    'jRec',
    'appNum',
    'revRange',
    'jStrGo',
    'jHex4',
    'genGo',
    'jArrayGo',
    'unknown',
    '21.07%',
    '17.40%',
    '16.57%',
    '12.46%',
    '9.54%',
    '7.44%',
    '6.74%',
    '3.18%',
    '2.69%',
    '2.36%',
    '0.49%',
    '0.06%',
    '55.01%',
    '44.93%',
    '20.32%',
    '14.77%',
    '16.70%',
    '12.99%',
    '6.17%',
    '11.08%',
    '5.43%',
    '3.93%',
    '4.91%',
    '3.69%',
    '55.3%',
    '44.7%',
    'Sampling-noise caveat',
    '~55/45',
    '0.106065',
    '0.105395',
    '8.392e-07',
    '1.48x',
    '2.06x',
    '0.0954585',
    '0.095459',
    '0.107000',
    '+0.88%',
    '0.101238',
    '-4.55%',
    '0.103923',
    '-2.02%',
    'k48nNumParseLoopInfo',
    'k48nEmitNumParseLoop',
    '36,588',
    '+3,360',
    '1,088',
    '4,448',
    '7,695',
    '+1,128',
    '2,818,161,791',
    '553,338,347',
    'k48dDigitLoopInfo',
    'k48dEmitDigitLoop',
    '35,159',
    '+1,931',
    '615',
    '2,546',
    '7,063',
    '+496',
    '2,686,757,175',
    '523,334,891',
    '35,129',
    '+1,901',
    '2,122',
    '4,023',
    '6,807',
    '+240',
    '2,745,384,618',
    '541,101,587',
    '8->16 lane extension',
    '8-lane unroll',
    'pointer carry',
    '9100 8082',
    '36400 16383',
    '145600 39028',
    '/tmp/talma-k48/',
    'assembler/target/release/talma_assembler',
    '32 GB run / 4 GB compile / 60 s watchdog',
    'prototype scratch trees were discarded',
    'could not re-derive the discarded prototype CLIF/instruction claims',
    'internal consistency and arithmetic',
    'all three tested candidates missed the 10% threshold',
    'best was candidate 2 at `-4.55%`',
    'differently structured emission or a combined increment was not tested',
    'latency-bound hypothesis',
    '`jNumGo` accumulator multiply chain',
    '`digGo` divide-by-10 chain',
    '4-6 cycles per digit',
    '1.1 cycles per byte',
    '<= 0.0954585',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'no timing threshold',
    'no CI timing assertion',
    'current/GATE_ARCHITECTURE.md',
    'current/GATE_COST.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'current/test/t_w3_parse_lowering.py',
    'B-PARSE-LOWERING',
)

K49_CORE_TOKENS = (
    'talma_k49',
    'T-W3 combined lowering',
    'combined T-W3 digit-conversion and append-copy lowering',
    'tiers/talma_k48/',
    'copy identity 91/91',
    '91 pinned sha256 rows',
    '102 retained tiers',
    '92 files',
    '1 changed compiler-source file',
    '18 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    '875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    '1478585',
    'a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'current/test/t_w3_combined_lowering.py',
    'K49 T-W3 COMBINED-LOWERING OK',
    'B-COMBINED-LOWERING',
    'K49a',
    'K48a',
    'K47a',
    'k49dDigitLoopInfo',
    'k49dEmitDigitLoop',
    'k49rRevLoopInfo',
    'k49rEmitRevLoop',
    '16 byte lanes',
    '8 sequential lanes',
    '8-lane byte-swap loop unrolling',
    '33,228',
    '38,712',
    '5,484',
    '6,567',
    '7,575',
    '1,008',
    '678',
    '2,571',
    '2,186',
    '4,087',
    '821',
    '2,511',
    '0.104724',
    '0.099709',
    '-4.79%',
    '0.104131',
    '0.095428',
    '-8.36%',
    '0.105498',
    '0.095273',
    '-9.69%',
    '6%',
    '0.09916812',
    '0.080',
    '1.36x',
    '1.92x',
    'T-W3',
    'not met',
    'thresholds unchanged',
    '2,759,784,620',
    '2,672,357,180',
    '551,562,190',
    '522,717,259',
    '498,421,988',
    '9100 8082',
    '36400 16383',
    '145600 39028',
    'literal_search',
    'dir_walk',
    'expr_interp',
    'sort_map',
    '0.138943',
    '0.135792',
    '0.011423',
    '0.011356',
    '0.087922',
    '0.087720',
    '0.193686',
    '0.183559',
    '0.217934',
    '0.197631',
    '-9.32%',
    '0.198452',
    '0.198313',
    '-0.07%',
    'no non-free metric above 10%',
    'scaling fixtures',
    'Valgrind',
    '--leak-check=no',
    '0 errors from 0 contexts',
    'no leak cleanliness is claimed',
    'linux-glibc-x86_64',
    'linux-glibc-aarch64',
    'aarch64 execution is not measured on the x86_64 host',
    'falsifier',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'no timing threshold',
    'no CI timing assertion',
    'no committed workload record rewrite in k49',
    'matched parent/child json_filter rerun is recorded',
    'k31 workload record preserved',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'docs/PERFORMANCE_PROGRESS.md',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'docs/FINDINGS.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/START_HERE.md',
    'docs/ARCHITECTURE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'BENCHMARKS.md',
    'README.md',
)
K48_HEADING = "## talma_k48 STOP record and latency-bound analysis"
K48_TOKENS = K48_CORE_TOKENS + (
    "k48_local_full_gate_command=", "k48_local_wall_seconds=",
    "k48_local_user_seconds=", "k48_local_sys_seconds=",
    "k48_local_conditions=", "k48_local_instrument_limits=",
    "k48_new_step_wall_seconds=",
    "k48_expected_increment=", "k48_ci_pr_check_observed_seconds=",
    "k48_ci_pr_platform_arm64_observed_seconds=", "k48_ci_conditions=",
    "k48_ci_pr_check_steps=", "k48_ci_pr_platform_arm64_steps=",
    "k48_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
)


def check_k48(root):
    record = read(root, RECORD)
    count = record.count(K48_HEADING + "\n")
    if count != 1:
        fail(f"k48 gate-cost heading count is {count} expected 1")
    body = record[record.index(K48_HEADING + "\n"):]
    for token in K48_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k48 missing required token: {token}")
    for field in ("k48_local_wall_seconds", "k48_local_user_seconds", "k48_local_sys_seconds",
                  "k48_new_step_wall_seconds",
                  "k48_ci_pr_check_observed_seconds", "k48_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k48 gate-cost record missing numeric field: {field}")
    for field in ("k48_local_full_gate_command", "k48_local_conditions",
                  "k48_local_instrument_limits", "k48_expected_increment", "k48_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k48 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k48 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K49_HEADING = "## talma_k49 T-W3 combined lowering gate-cost record"
K49_TOKENS = K49_CORE_TOKENS + (
    "k49_local_full_gate_command=", "k49_local_wall_seconds=",
    "k49_local_user_seconds=", "k49_local_sys_seconds=",
    "k49_local_conditions=", "k49_local_instrument_limits=",
    "k49_new_step_wall_seconds=",
    "k49_expected_increment=", "k49_ci_pr_check_observed_seconds=",
    "k49_ci_pr_platform_arm64_observed_seconds=", "k49_ci_conditions=",
    "k49_ci_pr_check_steps=", "k49_ci_pr_platform_arm64_steps=",
    "k49_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
)


def check_k49(root):
    record = read(root, RECORD)
    count = record.count(K49_HEADING + "\n")
    if count != 1:
        fail(f"k49 gate-cost heading count is {count} expected 1")
    body = record[record.index(K49_HEADING + "\n"):]
    for token in K49_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k49 missing required token: {token}")
    for field in ("k49_local_wall_seconds", "k49_local_user_seconds", "k49_local_sys_seconds",
                  "k49_new_step_wall_seconds",
                  "k49_ci_pr_check_observed_seconds", "k49_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k49 gate-cost record missing numeric field: {field}")
    for field in ("k49_local_full_gate_command", "k49_local_conditions",
                  "k49_local_instrument_limits", "k49_expected_increment", "k49_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k49 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k49 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K50_CORE_TOKENS = (
    'talma_k50',
    'STOP record and root-cause analysis',
    'Root-cause experiment and STOP record',
    'tiers/talma_k49/',
    'copy identity 92/92',
    '92 pinned sha256 rows',
    '103 retained tiers',
    '92 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K50a',
    'K49a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'no compiler benchmark rerun',
    'current/COMPILER_BENCHMARK.md stays unchanged',
    'no committed workload record rewrite in k50',
    'no matched parent/child json_filter rerun is recorded in k50',
    'k31 workload record preserved',
    'no talma_k50 performance tier landed',
    '0.096175',
    '0.083319',
    '-13.37%',
    '0.080',
    '1.68x',
    '1.18x',
    '1.50x',
    '1.25x',
    '0.232293',
    '0.209050',
    '-10.01%',
    '140180',
    '133180',
    'no non-free metric above 10%',
    'scaling fixtures',
    '0.208568',
    '0.208361',
    '-0.10%',
    '0.207700',
    '0.208862',
    '+0.56%',
    '0.208040',
    '0.210328',
    '+1.10%',
    '0.236475',
    '0.237635',
    '+0.49%',
    '1,535,983',
    '1,567,553',
    '1,567,559',
    '1,599,409',
    '1,582,591',
    '+31,570',
    '+31,576',
    '+63,426',
    '+46,608',
    '+8,504',
    '+15,432',
    '+11,696',
    '0.204296',
    '0.202712',
    '-0.78%',
    '0.201480',
    '0.203102',
    '+0.81%',
    '0.206546',
    '0.208474',
    '+0.93%',
    '0.206850',
    '0.207563',
    '+0.34%',
    '-0.504%',
    '-0.120%',
    '+1.146%',
    '+0.348%',
    'byte-identical compiler-source CLIF',
    'jNumGo',
    'jExpect',
    'jRec',
    '31,850',
    '6,928',
    'compact emit-time `jRec` control',
    'differently structured `jRec` implementation',
    'immediately after this k50 STOP record tier',
    'separate bounded gate and policy charter',
    'no quiet-host gating or layout control',
    'k16 through k43 carry only the k14 comparison',
    '-0.09%',
    '+1.24%',
    '+0.54%',
    '-0.64%',
    '-0.95%',
    '-0.83%',
    '+0.89%',
    '+1.55%',
    '-0.07%',
    '-0.54%',
    '-0.28%',
    'objective 2 paused at `talma_k43`',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'no timing threshold',
    'no CI timing assertion',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'literal_search',
    'dir_walk',
    'expr_interp',
    'sort_map',
    '0.135628',
    '0.134083',
    '0.011482',
    '0.011441',
    '0.088207',
    '0.088206',
    '0.189516',
    '0.186513',
    '38,712',
    '53,486',
    '7,575',
    '8,879',
    '9100 8082',
    '36400 16383',
    '145600 39028',
    '-0.61%',
    '-1.05%',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'docs/PERFORMANCE_PROGRESS.md',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'docs/FINDINGS.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/START_HERE.md',
    'docs/ARCHITECTURE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'BENCHMARKS.md',
    'README.md',
)
K51_CORE_TOKENS = (
    'talma_k51',
    'immediate-parent compiler benchmark policy tier',
    'record-only gate/policy tier',
    'tiers/talma_k50/',
    'copy identity 92/92',
    '92 pinned sha256 rows',
    '104 retained tiers',
    '94 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K51a',
    'K50a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k50/COMPILER_BENCHMARK.md',
    'current/COMPILER_BENCHMARK_PARENT.md',
    'current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md',
    'immediate_parent_tier=talma_k50',
    'copy-identity mode',
    'numeric mode',
    'compiler_sources_identical=19/19',
    'changed_compiler_sources=0',
    'immediate_parent_delta=0 (derived by copy identity)',
    'no_timing_run_required=yes',
    'current/test/compiler_benchmark_policy.py',
    'no live timing in CI',
    'no timing threshold',
    'no CI timing assertion',
    'historical audit of k44-k49 and k50',
    'k16 through k43 carry only the k14 comparison',
    'k44 +0.40% versus k43',
    '-0.09% median delta',
    '+1.24% mean pair',
    '+0.54% median pair',
    'noise-level, unproven',
    'k45 and k48 record-only derived 0 by copy identity',
    'k46 report -1.59%',
    '-0.64% median',
    '-0.95% mean',
    'k47 report -0.83%',
    '+0.89% median',
    '+1.55% mean pair',
    'k49 report -0.07%',
    '-0.54% median',
    '-0.28% mean',
    'k50 failed strict',
    'current host/session',
    'both compilers compiling the child source/lib',
    '21 alternating pairs',
    'no quiet-host gating or layout control',
    'rule applies to all future compiler-changing tiers',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'objective 2 paused at `talma_k43`',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'docs/PERFORMANCE_PROGRESS.md',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'docs/FINDINGS.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/START_HERE.md',
    'docs/ARCHITECTURE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'BENCHMARKS.md',
    'README.md',
)

K52_CORE_TOKENS = (
    'talma_k52',
    'record-only gate-cost tier',
    'tiers/talma_k51/',
    'copy identity 94/94',
    '94 pinned sha256 rows',
    '105 retained tiers',
    '94 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K52a',
    'K51a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k51/COMPILER_BENCHMARK.md',
    'current/COMPILER_BENCHMARK_PARENT.md',
    'current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md',
    'immediate_parent_tier=talma_k51',
    'copy-identity mode',
    'numeric mode',
    'compiler_sources_identical=19/19',
    'changed_compiler_sources=0',
    'immediate_parent_delta=0 (derived by copy identity)',
    'no_timing_run_required=yes',
    'current/test/compiler_benchmark_policy.py',
    'bounded background gate-cost groups',
    'B-LOADER-PAR-1',
    'B-LOADER-PAR-2',
    'K52-BG-SECTIONS',
    'record-only timing instrumentation',
    'TALMA_GATE_TIMING_DIR',
    'no live timing in CI',
    'no timing threshold',
    'no CI timing assertion',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'objective 2 paused at `talma_k43`',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'docs/PERFORMANCE_PROGRESS.md',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'docs/FINDINGS.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/START_HERE.md',
    'docs/ARCHITECTURE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'BENCHMARKS.md',
    'README.md',
)
K53_CORE_TOKENS = (
    'talma_k53',
    'record-only layout-policy tier',
    'tiers/talma_k52/',
    'copy identity 94/94',
    '94 pinned sha256 rows',
    '106 retained tiers',
    '94 files',
    '95 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K53a',
    'K52a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k52/COMPILER_BENCHMARK.md',
    'current/COMPILER_BENCHMARK_PARENT.md',
    'current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md',
    'immediate_parent_tier=talma_k52',
    'copy-identity mode',
    'numeric mode',
    'compiler_sources_identical=19/19',
    'changed_compiler_sources=0',
    'immediate_parent_delta=0 (derived by copy identity)',
    'no_timing_run_required=yes',
    'current/test/compiler_benchmark_policy.py',
    'layout-sensitivity policy',
    'current/test/layout_policy.py',
    'LAYOUT POLICY OK',
    'layout_method=',
    'layout_address_shift_bytes=',
    'layout_variants=',
    'layout_output_equality=',
    'layout_instructions_note=',
    'layout_wall_spread_percent=',
    'layout_cycles_spread_percent=',
    'layout_seed_delta_bytes=',
    'layout_text_delta_bytes=',
    'layout_instrument_limits=',
    'layout padding-function insertion',
    'strict child-below-parent',
    '10% non-free margin',
    '10% scaling margin',
    'k14 record checks',
    'no live timing in CI',
    'no timing threshold',
    'no CI timing assertion',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'objective 2 paused at `talma_k43`',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'docs/PERFORMANCE_PROGRESS.md',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'docs/FINDINGS.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/START_HERE.md',
    'docs/ARCHITECTURE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'BENCHMARKS.md',
    'README.md',
)



K51_HEADING = "## talma_k51 immediate-parent compiler benchmark policy gate-cost record"
K51_TOKENS = K51_CORE_TOKENS + (
    "k51_local_full_gate_command=", "k51_local_wall_seconds=",
    "k51_local_user_seconds=", "k51_local_sys_seconds=",
    "k51_local_conditions=", "k51_local_instrument_limits=",
    "k51_new_step_wall_seconds=",
    "k51_expected_increment=", "k51_ci_pr_check_observed_seconds=",
    "k51_ci_pr_platform_arm64_observed_seconds=", "k51_ci_conditions=",
    "k51_ci_pr_check_steps=", "k51_ci_pr_platform_arm64_steps=",
    "k51_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
)


def check_k51(root):
    record = read(root, RECORD)
    count = record.count(K51_HEADING + "\n")
    if count != 1:
        fail(f"k51 gate-cost heading count is {count} expected 1")
    body = record[record.index(K51_HEADING + "\n"):]
    for token in K51_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k51 missing required token: {token}")
    for field in ("k51_local_wall_seconds", "k51_local_user_seconds", "k51_local_sys_seconds",
                  "k51_new_step_wall_seconds",
                  "k51_ci_pr_check_observed_seconds", "k51_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k51 gate-cost record missing numeric field: {field}")
    for field in ("k51_local_full_gate_command", "k51_local_conditions",
                  "k51_local_instrument_limits", "k51_expected_increment", "k51_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k51 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k51 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K52_HEADING = "## talma_k52 gate-cost reduction gate-cost record"
K52_TOKENS = K52_CORE_TOKENS + (
    "talma_k52_local_full_gate_command=", "talma_k52_local_before_wall_seconds=",
    "talma_k52_local_after_wall_seconds=", "talma_k52_local_reduction_percent=",
    "talma_k52_local_before_user_seconds=", "talma_k52_local_before_sys_seconds=",
    "talma_k52_local_after_user_seconds=", "talma_k52_local_after_sys_seconds=",
    "talma_k52_local_conditions=", "talma_k52_local_instrument_limits=",
    "talma_k52_profile=", "talma_k52_mechanisms=",
    "talma_k52_fire_on_fault_arms=", "talma_k52_ci_baseline=",
    "talma_k52_ci_after_run=",
    "talma_k52_ci_after_check_observed_seconds=",
    "talma_k52_ci_after_platform_arm64_observed_seconds=",
    "talma_k52_ci_after_check_steps=", "talma_k52_ci_after_platform_arm64_steps=",
    "talma_k52_ci_after_conditions=",
    "talma_k52_ci_conditions=", "talma_k52_no_timing_threshold=",
    "no timing threshold", "no CI timing assertion",
)


def check_k52(root):
    record = read(root, RECORD)
    count = record.count(K52_HEADING + "\n")
    if count != 1:
        fail(f"k52 gate-cost heading count is {count} expected 1")
    body = record[record.index(K52_HEADING + "\n"):]
    for token in K52_TOKENS:
        if token not in record:
            fail(f"current/GATE_COST.md k52 missing required token: {token}")
    for field in (
        "talma_k52_local_before_wall_seconds", "talma_k52_local_after_wall_seconds",
        "talma_k52_local_reduction_percent",
        "talma_k52_local_before_user_seconds", "talma_k52_local_before_sys_seconds",
        "talma_k52_local_after_user_seconds", "talma_k52_local_after_sys_seconds",
        "talma_k52_ci_after_check_observed_seconds",
        "talma_k52_ci_after_platform_arm64_observed_seconds",
    ):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k52 gate-cost record missing numeric field: {field}")
    for field in (
        "talma_k52_local_full_gate_command", "talma_k52_local_conditions",
        "talma_k52_local_instrument_limits", "talma_k52_profile",
        "talma_k52_mechanisms", "talma_k52_fire_on_fault_arms",
        "talma_k52_ci_baseline", "talma_k52_ci_conditions",
        "talma_k52_ci_after_run", "talma_k52_ci_after_check_steps",
        "talma_k52_ci_after_platform_arm64_steps", "talma_k52_ci_after_conditions",
    ):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k52 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k52 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K53_HEADING = "## talma_k53 layout-sensitivity policy gate-cost record"
K53_TOKENS = K53_CORE_TOKENS + (
    "talma_k53_local_full_gate_command=", "talma_k53_local_before_wall_seconds=",
    "talma_k53_local_after_wall_seconds=", "talma_k53_local_reduction_percent=",
    "talma_k53_local_before_user_seconds=", "talma_k53_local_before_sys_seconds=",
    "talma_k53_local_after_user_seconds=", "talma_k53_local_after_sys_seconds=",
    "talma_k53_local_conditions=", "talma_k53_local_instrument_limits=",
    "talma_k53_profile=", "talma_k53_mechanisms=",
    "talma_k53_fire_on_fault_arms=", "talma_k53_ci_baseline=",
    "talma_k53_ci_after_run=",
    "talma_k53_ci_after_check_observed_seconds=",
    "talma_k53_ci_after_platform_arm64_observed_seconds=",
    "talma_k53_ci_after_check_steps=", "talma_k53_ci_after_platform_arm64_steps=",
    "talma_k53_ci_after_conditions=",
    "talma_k53_ci_conditions=", "talma_k53_no_timing_threshold=",
    "105-tier to 106-tier",
    "no timing threshold", "no CI timing assertion",
)


def check_k53(root):
    record = read(root, RECORD)
    count = record.count(K53_HEADING + "\n")
    if count != 1:
        fail(f"k53 gate-cost heading count is {count} expected 1")
    body = record[record.index(K53_HEADING + "\n"):]
    for token in K53_TOKENS:
        if token not in record:
            fail(f"current/GATE_COST.md k53 missing required token: {token}")
    for field in (
        "talma_k53_local_before_wall_seconds", "talma_k53_local_after_wall_seconds",
        "talma_k53_local_reduction_percent",
        "talma_k53_local_before_user_seconds", "talma_k53_local_before_sys_seconds",
        "talma_k53_local_after_user_seconds", "talma_k53_local_after_sys_seconds",
        "talma_k53_ci_after_check_observed_seconds",
        "talma_k53_ci_after_platform_arm64_observed_seconds",
    ):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k53 gate-cost record missing numeric field: {field}")
    for field in (
        "talma_k53_local_full_gate_command", "talma_k53_local_conditions",
        "talma_k53_local_instrument_limits", "talma_k53_profile",
        "talma_k53_mechanisms", "talma_k53_fire_on_fault_arms",
        "talma_k53_ci_baseline", "talma_k53_ci_conditions",
        "talma_k53_ci_after_run", "talma_k53_ci_after_check_steps",
        "talma_k53_ci_after_platform_arm64_steps", "talma_k53_ci_after_conditions",
    ):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k53 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k53 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K54_CORE_TOKENS = (
    'talma_k54',
    'record-only STOP tier',
    'stopped L3 vectorized-fill tier',
    'no talma_k54 performance tier landed',
    'L3 vectorized-fill performance candidate',
    'PR #59',
    'talma_k54-l3-vector-fill',
    '9f59449c600264a6955093aa78fac698fe623d86',
    'parked draft',
    'tiers/talma_k53/',
    'copy identity 95/95',
    '95 pinned sha256 rows',
    '107 retained tiers',
    '95 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K54a',
    'K53a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k53/COMPILER_BENCHMARK.md',
    'current/COMPILER_BENCHMARK_PARENT.md',
    'current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md',
    'immediate_parent_tier=talma_k53',
    'copy-identity mode',
    'numeric mode',
    'compiler_sources_identical=19/19',
    'changed_compiler_sources=0',
    'immediate_parent_delta=0 (derived by copy identity)',
    'no_timing_run_required=yes',
    'current/test/compiler_benchmark_policy.py',
    'layout-sensitivity policy',
    'current/test/layout_policy.py',
    'strict child-below-parent',
    '10% non-free margin',
    '10% scaling margin',
    'k14 record checks',
    'no live timing in CI',
    'no timing threshold',
    'no CI timing assertion',
    'eight fire-on-fault arms',
    'retired_k53a',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'T-C3 is not met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'objective 2 paused at `talma_k43`',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/build_frozen_history_manifest.py',
    'docs/PERFORMANCE_PROGRESS.md',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'docs/FINDINGS.md',
    'docs/TIERS.md',
    'docs/INDEX.md',
    'docs/START_HERE.md',
    'docs/ARCHITECTURE.md',
    'docs/BACKEND_ASSEMBLER_NOTE.md',
    'docs/PERFORMANCE_DISCIPLINE.md',
    'docs/TOOL_LANGUAGE_PLAN.md',
    'BENCHMARKS.md',
    'README.md',
    '24,794 -> 25,317 (+523)',
    '706 -> 1,229 (+523)',
    '4,775 -> 4,871 (+96)',
    '0.057190 -> 0.013753 s (-75.95%)',
    '0.139529 -> 0.132082 s (-5.34%; ratio 0.9465x); interleaved -6.46%',
    'below 10% payoff, layout-sensitive',
    '24,794 -> 25,451 (+657)',
    '706 -> 1,363 (+657)',
    '4,775 -> 4,903 (+128)',
    '325,102 -> 331,038 (+5,936) / seed 1,535,983 -> 1,560,078 (+24,095)',
    '0.056455 -> 0.011312 s (-79.96%)',
    '0.140605 -> 0.099504 s (-29.23%; ratio 0.7077x); T/C-O2 1.06x; T/Rust 0.48x',
    '16,000,000, 64,000,000 and 256,000,000 bytes',
    '13 edge cases with canary, unaligned, nonzero index, negative and constant probes passed',
    'host-match-rejected',
    'local five arms `self`/`fixed`/`stdin`/`k9`/`k11` 0 errors from 0 contexts with `--leak-check=no` and `leak_cleanliness=not_asserted`',
    'raw -29.23% payoff and the controlled -24.00% comparison do not satisfy the pre-stated layout rule',
    '0.238658',
    '0.227361',
    '-0.011297',
    '-4.73%',
    '0.205627',
    '0.204470',
    '-0.001157',
    '-0.56%',
    '0.205012',
    '0.206247',
    '+0.001235',
    '+0.60%',
    '0.205863',
    '0.205815',
    '-0.000048',
    '-0.02%',
    '0.206241',
    '0.206187',
    '-0.000054',
    '-0.03%',
    '0.206502',
    '0.209211',
    '+0.002709',
    '+1.31%',
    '0.206610',
    '0.204416',
    '-0.002194',
    '-1.06%',
    '0.208520',
    '0.207181',
    '-0.001339',
    '-0.64%',
    '0.206927',
    '0.205303',
    '-0.001624',
    '-0.78%',
    '0.215041',
    '0.206500',
    '-0.008541',
    '-3.97%',
    'cb_run2.md',
    'cb_new2.md',
    '-0.64% to -3.97%',
    'all_runs_reported=yes',
    'sub_noise_or_positive_is_stop=yes',
    'pairs=61',
    'alternating_order=parent-child',
    'parent_median_s=0.223469',
    'child_median_s=0.221631',
    'parent_mean_s=0.224192',
    'child_mean_s=0.222222',
    'parent_variance_s2=1.452e-4',
    'child_variance_s2=1.393e-4',
    'parent_interval_s=0.020000',
    'child_interval_s=0.020000',
    'median_pair_delta_s=-0.001990',
    'child_wins=39/61',
    'negative_median_pair_delta=yes',
    'padding-function insertion',
    'instructions:u',
    'cycles:u',
    '325,102',
    '3,495,197,105',
    '1,036,353,099',
    '0.219007',
    '0.205812',
    '3,495,197,100',
    '974,544,165',
    '325,118',
    '3,495,197,093',
    '983,216,529',
    '331,054',
    '970,797,926',
    '0.211557',
    '0.202042',
    '3,495,197,091',
    '325,142',
    '3,495,197,107',
    '1,001,894,579',
    '331,078',
    '1,091,998,724',
    '0.216547',
    '0.223380',
    '3,495,197,128',
    '325,174',
    '3,495,197,117',
    '1,094,289,507',
    '331,110',
    '1,169,169,652',
    '0.217947',
    '0.220316',
    '3,495,197,124',
    '325,286',
    '3,495,197,134',
    '1,117,006,084',
    '331,222',
    '1,057,445,982',
    '0.234066',
    '0.222696',
    '3,495,197,115',
    '325,510',
    '3,495,197,099',
    '999,556,093',
    '331,446',
    '1,026,140,687',
    '0.220160',
    '0.219562',
    '4,775',
    '4,903',
    '0x1400 / 0x1476 / 0x1507 / 0x1ab2',
    '0x1400 / 0x14f2 / 0x1583 / 0x1b32',
    '0.141880',
    '700,216,066',
    '0.099877',
    '490,528,096',
    '4,791',
    '4,919',
    '0x1410 / 0x1486 / 0x1517 / 0x1ac2',
    '0x1410 / 0x1502 / 0x1593 / 0x1b42',
    '0.166349',
    '847,768,752',
    '0.123151',
    '623,576,970',
    '4,807',
    '4,935',
    '0x141f / 0x1495 / 0x1526 / 0x1ad2',
    '0x1420 / 0x1512 / 0x15a3 / 0x1b52',
    '0.170755',
    '893,660,135',
    '0.130352',
    '655,821,108',
    '4,831',
    '4,967',
    '0x1433 / 0x14a9 / 0x153a / 0x1aea',
    '0x1440 / 0x1532 / 0x15c3 / 0x1b72',
    '0.165735',
    '847,086,598',
    '0.097738',
    '473,803,568',
    '4,871',
    '4,999',
    '0x145b / 0x14d1 / 0x1562 / 0x1b12',
    '0x1460 / 0x1552 / 0x15e3 / 0x1b92',
    '0.171511',
    '894,717,237',
    '0.130234',
    '652,951,128',
    '5,111',
    '5,239',
    '0x154b / 0x15c1 / 0x1652 / 0x1c02',
    '0x1550 / 0x1642 / 0x16d3 / 0x1c82',
    '0.161840',
    '849,914,394',
    '0.119578',
    '593,268,024',
    '13.62% wall and 13.61% cycles',
    '18.39% wall and 20.43% cycles',
    '23.53% wall and 27.78% cycles',
    '33.72% wall and 38.42% cycles',
    '3,495,197,093 to 3,495,197,134',
    '3,495,197,091 to 3,495,197,128',
    '4,613,198,295 to 4,613,198,366',
    '3,181,198,214 to 3,181,198,273',
    '13.52% parent compiler wall spread',
    'all-18-medians basis',
    'N=16 median 0.171511 s',
    'N=4 median 0.130352 s',
    '0.130352 / 0.171511 = 0.7599 (-24.00%)',
    '0x1562',
    '0x15a3',
    '65 bytes apart',
    'matched-address nor a bracketed-address comparison',
    'keep `scanGo` address fixed and remeasure',
    'Fixed same-session run count',
    'pre-stated schedule',
    'Every same-session trial counted and reported',
    'Pre-stated STOP on any positive or equal child self-compile trial',
    'matched or bracketed layout control',
    'holds or brackets `scanGo`, `matchAt`, `fillGo`, and `main` addresses',
    'Separate evaluation of executed-work reduction versus total-wall payoff',
    'T-C4` dropped',
)

K54_HEADING = "## talma_k54 record-only STOP tier gate-cost record"
K54_TOKENS = K54_CORE_TOKENS + (
    "talma_k54_local_full_gate_command=", "talma_k54_local_before_wall_seconds=",
    "talma_k54_local_after_wall_seconds=", "talma_k54_local_reduction_percent=",
    "talma_k54_local_before_user_seconds=", "talma_k54_local_before_sys_seconds=",
    "talma_k54_local_after_user_seconds=", "talma_k54_local_after_sys_seconds=",
    "talma_k54_local_conditions=", "talma_k54_local_instrument_limits=",
    "talma_k54_profile=", "talma_k54_mechanisms=",
    "talma_k54_fire_on_fault_arms=", "talma_k54_ci_baseline=",
    "talma_k54_ci_after_run=",
    "talma_k54_ci_after_check_observed_seconds=",
    "talma_k54_ci_after_platform_arm64_observed_seconds=",
    "talma_k54_ci_after_check_steps=", "talma_k54_ci_after_platform_arm64_steps=",
    "talma_k54_ci_after_conditions=",
    "talma_k54_ci_conditions=", "talma_k54_no_timing_threshold=",
    "107-tier", "no timing threshold", "no CI timing assertion",
)


def check_k54(root):
    record = read(root, RECORD)
    count = record.count(K54_HEADING + "\n")
    if count != 1:
        fail(f"k54 gate-cost heading count is {count} expected 1")
    body = record[record.index(K54_HEADING + "\n"):]
    for token in K54_TOKENS:
        if token not in record:
            fail(f"current/GATE_COST.md k54 missing required token: {token}")
    for field in (
        "talma_k54_local_before_wall_seconds", "talma_k54_local_after_wall_seconds",
        "talma_k54_local_reduction_percent",
        "talma_k54_local_before_user_seconds", "talma_k54_local_before_sys_seconds",
        "talma_k54_local_after_user_seconds", "talma_k54_local_after_sys_seconds",
        "talma_k54_ci_after_check_observed_seconds",
        "talma_k54_ci_after_platform_arm64_observed_seconds",
    ):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k54 gate-cost record missing numeric field: {field}")
    for field in (
        "talma_k54_local_full_gate_command", "talma_k54_local_conditions",
        "talma_k54_local_instrument_limits", "talma_k54_profile",
        "talma_k54_mechanisms", "talma_k54_fire_on_fault_arms",
        "talma_k54_ci_baseline", "talma_k54_ci_conditions",
        "talma_k54_ci_after_run", "talma_k54_ci_after_check_steps",
        "talma_k54_ci_after_platform_arm64_steps", "talma_k54_ci_after_conditions",
    ):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k54 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k54 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K50_HEADING = "## talma_k50 STOP record and root-cause analysis gate-cost record"
K50_TOKENS = K50_CORE_TOKENS + (
    "k50_local_full_gate_command=", "k50_local_wall_seconds=",
    "k50_local_user_seconds=", "k50_local_sys_seconds=",
    "k50_local_conditions=", "k50_local_instrument_limits=",
    "k50_new_step_wall_seconds=",
    "k50_expected_increment=", "k50_ci_pr_check_observed_seconds=",
    "k50_ci_pr_platform_arm64_observed_seconds=", "k50_ci_conditions=",
    "k50_ci_pr_check_steps=", "k50_ci_pr_platform_arm64_steps=",
    "k50_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
)


def check_k50(root):
    record = read(root, RECORD)
    count = record.count(K50_HEADING + "\n")
    if count != 1:
        fail(f"k50 gate-cost heading count is {count} expected 1")
    body = record[record.index(K50_HEADING + "\n"):]
    for token in K50_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k50 missing required token: {token}")
    for field in ("k50_local_wall_seconds", "k50_local_user_seconds", "k50_local_sys_seconds",
                  "k50_new_step_wall_seconds",
                  "k50_ci_pr_check_observed_seconds", "k50_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k50 gate-cost record missing numeric field: {field}")
    for field in ("k50_local_full_gate_command", "k50_local_conditions",
                  "k50_local_instrument_limits", "k50_expected_increment", "k50_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k50 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k50 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


K46_HEADING = "## k46 T-W3 append-copy unroll peephole gate-cost record"
K46_TOKENS = K46_CORE_TOKENS + (
    "k46_local_full_gate_command=", "k46_local_wall_seconds=",
    "k46_local_user_seconds=", "k46_local_sys_seconds=",
    "k46_local_conditions=", "k46_local_instrument_limits=",
    "k46_new_step_wall_seconds=",
    "k46_expected_increment=", "k46_ci_pr_check_observed_seconds=",
    "k46_ci_pr_platform_arm64_observed_seconds=", "k46_ci_conditions=",
    "k46_ci_pr_check_steps=", "k46_ci_pr_platform_arm64_steps=",
    "k46_no_timing_threshold=", "no timing threshold", "no CI timing assertion",
)


def check_k46(root):
    record = read(root, RECORD)
    count = record.count(K46_HEADING + "\n")
    if count != 1:
        fail(f"k46 gate-cost heading count is {count} expected 1")
    body = record[record.index(K46_HEADING + "\n"):]
    for token in K46_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k46 missing required token: {token}")
    for token in K46_CONTROL_SPREAD_TOKENS:
        if token not in body:
            fail(f"current/GATE_COST.md k46 missing control-spread token: {token}")
    for field in ("k46_local_wall_seconds", "k46_local_user_seconds", "k46_local_sys_seconds",
                  "k46_new_step_wall_seconds",
                  "k46_ci_pr_check_observed_seconds", "k46_ci_pr_platform_arm64_observed_seconds"):
        if not re.search(rf"(?m)^{re.escape(field)}=(?:\d+(?:\.\d+)?)\s*$", body):
            fail(f"k46 gate-cost record missing numeric field: {field}")
    for field in ("k46_local_full_gate_command", "k46_local_conditions",
                  "k46_local_instrument_limits", "k46_expected_increment", "k46_ci_conditions"):
        if not re.search(rf"(?m)^{re.escape(field)}=\S", body):
            fail(f"k46 gate-cost record missing non-empty field: {field}")
    match = MET_CLAIM_PATTERN.search(body)
    if match:
        fail(f"k46 gate-cost record carries positive T-C3 met claim: {match.group(0)}")


def validate(root):
    check_k29(root)
    check_ci(root)
    check_k36(root)
    check_k37(root)
    check_k38(root)
    check_k39(root)
    check_k40(root)
    check_k41(root)
    check_k42(root)
    check_k43(root)
    check_k44(root)
    check_k45(root)
    check_k46(root)
    check_k47(root)
    check_k48(root)
    check_k49(root)
    check_k50(root)
    check_k51(root)
    check_k52(root)
    check_k53(root)
    check_k54(root)
    return len(K29_SECTIONS)


def make_base(root):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-gate-cost-policy-"))
    for entry in root.iterdir():
        if entry.name == ".git":
            continue
        if entry.name == "current":
            shutil.copytree(entry, tmp / "current", symlinks=True)
        elif entry.name == ".github":
            (tmp / ".github" / "workflows").mkdir(parents=True)
            shutil.copy2(entry / "workflows" / "ci.yml", tmp / ".github" / "workflows" / "ci.yml")
        else:
            (tmp / entry.name).symlink_to(entry)
    return tmp


def replace_file(path, old, new):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        fail(f"self-test mutation target missing in {path.name}: {old}")
    path.write_text(text.replace(old, new), encoding="utf-8")


def self_test(root):
    faults = [
        ("k29_section_missing", lambda t: replace_file(
            t / RECORD, "## k29 scope and rotation\n", "## k29 scope\n"),
         "gate-cost record section"),
        ("k29_false_reduction", lambda t: replace_file(
            t / RECORD, "reduction_seconds=86.88", "reduction_seconds=99.99"),
         "reduction_seconds"),
        ("ci_timeout_changed", lambda t: replace_file(
            t / ".github" / "workflows" / "ci.yml", "timeout-minutes: 20", "timeout-minutes: 19"),
         "timeout-minutes is 19 expected 20"),
        ("k36_missing_token", lambda t: replace_file(
            t / RECORD, "B-GATE-MECH", "G-OLD"),
         "current/GATE_COST.md k36 missing required token: B-GATE-MECH"),
        ("k37_missing_token", lambda t: replace_file(
            t / RECORD, "k37_no_timing_threshold", "k37_old"),
         "current/GATE_COST.md k37 missing required token: k37_no_timing_threshold"),
        ("k38_missing_token", lambda t: replace_file(
            t / RECORD, "k38_no_timing_threshold", "k38_old"),
         "current/GATE_COST.md k38 missing required token: k38_no_timing_threshold"),
        ("k39_missing_token", lambda t: replace_file(
            t / RECORD, "k39_no_timing_threshold", "k39_old"),
         "current/GATE_COST.md k39 missing required token: k39_no_timing_threshold"),
        ("k40_missing_token", lambda t: replace_file(
            t / RECORD, "k40_no_timing_threshold", "k40_old"),
         "current/GATE_COST.md k40 missing required token: k40_no_timing_threshold"),
        ("k41_missing_token", lambda t: replace_file(
            t / RECORD, "k41_no_timing_threshold", "k41_old"),
         "current/GATE_COST.md k41 missing required token: k41_no_timing_threshold"),
        ("k42_missing_token", lambda t: replace_file(
            t / RECORD, "k42_no_timing_threshold", "k42_old"),
         "current/GATE_COST.md k42 missing required token: k42_no_timing_threshold"),
        ("k43_missing_token", lambda t: replace_file(
            t / RECORD, "k43_no_timing_threshold", "k43_old"),
         "current/GATE_COST.md k43 missing required token: k43_no_timing_threshold"),
        ("k44_missing_token", lambda t: replace_file(
            t / RECORD, "k44_no_timing_threshold", "k44_old"),
         "current/GATE_COST.md k44 missing required token: k44_no_timing_threshold"),
        ("k45_missing_token", lambda t: replace_file(
            t / RECORD, "k45_no_timing_threshold", "k45_old"),
         "current/GATE_COST.md k45 missing required token: k45_no_timing_threshold"),
        ("k46_missing_token", lambda t: replace_file(
            t / RECORD, "k46_no_timing_threshold", "k46_old"),
         "current/GATE_COST.md k46 missing required token: k46_no_timing_threshold"),
        ("k47_missing_token", lambda t: replace_file(
            t / RECORD, "k47_no_timing_threshold", "k47_old"),
         "current/GATE_COST.md k47 missing required token: k47_no_timing_threshold"),
        ("k48_missing_token", lambda t: replace_file(
            t / RECORD, "k48_no_timing_threshold", "k48_old"),
         "current/GATE_COST.md k48 missing required token: k48_no_timing_threshold"),
        ("k49_missing_token", lambda t: replace_file(
            t / RECORD, "k49_no_timing_threshold", "k49_old"),
         "current/GATE_COST.md k49 missing required token: k49_no_timing_threshold"),
        ("k50_missing_token", lambda t: replace_file(
            t / RECORD, "k50_no_timing_threshold", "k50_old"),
         "current/GATE_COST.md k50 missing required token: k50_no_timing_threshold"),
        ("k51_missing_token", lambda t: replace_file(
            t / RECORD, "k51_no_timing_threshold", "k51_old"),
         "current/GATE_COST.md k51 missing required token: k51_no_timing_threshold"),
        ("k52_missing_token", lambda t: replace_file(
            t / RECORD, "talma_k52_no_timing_threshold=", "talma_k52_old="),
         "current/GATE_COST.md k52 missing required token: talma_k52_no_timing_threshold="),
        ("k53_missing_token", lambda t: replace_file(
            t / RECORD, "talma_k53_no_timing_threshold=", "talma_k53_old="),
         "current/GATE_COST.md k53 missing required token: talma_k53_no_timing_threshold="),
        ("k54_missing_token", lambda t: replace_file(
            t / RECORD, "talma_k54_no_timing_threshold=", "talma_k54_old="),
         "current/GATE_COST.md k54 missing required token: talma_k54_no_timing_threshold="),
    ]
    for name, mutate, expect in faults:
        tmp = make_base(root)
        try:
            mutate(tmp)
            try:
                validate(tmp)
            except PolicyError as exc:
                if expect not in str(exc):
                    fail(f"self-test {name} diagnostic differs: {exc}")
            else:
                fail(f"self-test {name} passed mutated tree")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    return len(faults)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    try:
        if args.self_test:
            faults = self_test(root)
            print(f"GATE COST POLICY SELFTEST OK: faults={faults}")
            return
        sections = validate(root)
        print(
            "GATE COST POLICY OK: "
            f"k29_sections={sections} k29_fields=ok k29_arithmetic=ok "
            "ci_jobs=2 ci_timeouts=20/15 k36_record=ok k37_record=ok k38_record=ok k39_record=ok k40_record=ok k41_record=ok k42_record=ok k43_record=ok k44_record=ok k45_record=ok k46_record=ok k47_record=ok k48_record=ok k49_record=ok k50_record=ok k51_record=ok k52_record=ok k53_record=ok k54_record=ok rows=79 closure=3 t_c3=not_met"
        )
    except PolicyError as exc:
        print(f"GATE COST POLICY FAIL: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
