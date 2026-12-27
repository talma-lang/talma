#!/usr/bin/env python3
"""Consolidated live policy suite for the talma_k54 active gate.

Runs one positive check per live policy invariant and one fire-on-fault set per
invariant in a temporary tree. No historical per-tier release runner is invoked.
"""

import argparse
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

POLICY_SCRIPTS = (
    ("docs", "current/test/docs_policy.py", "DOCS POLICY OK:"),
    ("compiler_benchmark", "current/test/compiler_benchmark_policy.py", "COMPILER BENCHMARK POLICY OK:"),
    ("workload_benchmark", "current/test/workload_benchmark_policy.py", "WORKLOAD BENCHMARK POLICY OK:"),
    ("findings", "current/test/findings_policy.py", "FINDINGS POLICY OK:"),
    ("closure", "current/test/closure_policy.py", "CLOSURE POLICY OK:"),
    ("bottleneck", "current/test/bottleneck_policy.py", "BOTTLENECK POLICY OK:"),
    ("milestone", "current/test/milestone_policy.py", "MILESTONE POLICY OK:"),
    ("license", "current/test/license_policy.py", "LICENSE POLICY OK:"),
    ("instruction_cost", "current/test/instruction_cost_policy.py", "INSTRUCTION COST POLICY OK:"),
    ("buffer_release", "current/test/buffer_release_policy.py", "BUFFER RELEASE POLICY OK:"),
    ("multi_compile", "current/test/multi_compile_policy.py", "MULTI_COMPILE POLICY OK:"),
    ("root", "tools/root_hygiene.py", "ROOT HYGIENE OK:"),
    ("gate_architecture", "current/test/gate_architecture_policy.py", "GATE ARCHITECTURE POLICY OK:"),
    ("gate_cost", "current/test/gate_cost_policy.py", "GATE COST POLICY OK:"),
    ("historical_evidence", "current/test/historical_evidence_policy.py", "HISTORICAL EVIDENCE POLICY OK:"),
    ("current_tier", "current/test/current_tier_policy.py", "CURRENT TIER POLICY OK:"),
    ("layout", "current/test/layout_policy.py", "LAYOUT POLICY OK:"),
)
FAULTS = (
    ("docs", "DOCS POLICY FAIL:", lambda t: replace_text(t, "README.md", "talma_k37", "talma_kX")),
    ("compiler_benchmark", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "current/COMPILER_BENCHMARK.md", "| record | `current/COMPILER_BENCHMARK.md` |", "| record | `/tmp/k36_compbench.md` |")),
    ("workload_benchmark", "WORKLOAD BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "benchmarks/workloads/RESULTS.md", "### dir_walk\n", "### dir_walkX\n")),
    ("workload_k31_value", "WORKLOAD BENCHMARK POLICY FAIL: benchmarks/workloads/RESULTS.md fresh k31 record missing required token: 0.163000", lambda t: replace_text(
        t, "benchmarks/workloads/RESULTS.md", "0.163000", "0.163001")),
    ("workload_k31_seed", "WORKLOAD BENCHMARK POLICY FAIL: benchmarks/workloads/RESULTS.md fresh k31 record missing required token: 1360293", lambda t: replace_text(
        t, "benchmarks/workloads/RESULTS.md", "1360293", "1360294")),
    ("workload_k31_false_current_seed", "WORKLOAD BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "benchmarks/workloads/RESULTS.md", "not on the `talma_k39` or `talma_k38` seed", "measured on the `talma_k39` seed")),
    ("workload_k31_dirwalk_value", "WORKLOAD BENCHMARK POLICY FAIL: benchmarks/workloads/RESULTS.md fresh k31 record missing required token: 0.011309", lambda t: replace_text(
        t, "benchmarks/workloads/RESULTS.md", "0.011309", "0.011310")),
    ("findings", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "K35 RELEASE OK", "K35 RELEASE BAD")),
    ("closure", "CLOSURE POLICY FAIL:", lambda t: replace_text(
        t, "arcs/closure/ARC-PROPOSAL.md", "## Objective and authority", "## Objective")),
    ("bottleneck", "BOTTLENECK POLICY FAIL:", lambda t: replace_text(
        t, "current/BOTTLENECK_RESULTS.md", "## At a glance", "## Glance")),
    ("milestone", "MILESTONE POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_BASELINE.md", "0.020448", "0.000000")),
    ("license", "LICENSE POLICY FAIL:", lambda t: (t / "LICENSE").unlink()),
    ("instruction_cost", "INSTRUCTION COST POLICY FAIL:", lambda t: replace_text(
        t, "current/INSTRUCTION_COST.md", "## Protocol", "## Proto")),
    ("buffer_release", "BUFFER RELEASE POLICY FAIL:", lambda t: replace_text(
        t, "current/BUFFER_RELEASE_PROPOSAL.md", "## Baseline and conditions", "## Baseline")),
    ("multi_compile", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "OUTCOME T-C3=not met", "OUTCOME T-C3=met")),
    ("ci", "CI POLICY FAIL:", lambda t: replace_text(
        t, ".github/workflows/ci.yml", "timeout-minutes: 20", "timeout-minutes: 15")),
    ("root", "ROOT HYGIENE FAIL:", lambda t: replace_text(t, "README.md", "talma_k37", "talma_kX")),
    ("gate_architecture", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "## Rotation rule", "## Rotation")),
    ("gate_cost", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "## k29 scope and rotation\n", "## k29 scope\n")),
    ("historical_evidence", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/test/k20_growth_ownership.talma", "K20 GROWTH OK", "K20 GROWTH BAD")),
    ("current_tier", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "talma_k37", "talma_kX")),
    ("findings_k37", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "talma_k37", "talma_kX")),
    ("gate_cost_k37", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "## k37 stored loader record tuple cell release gate-cost record\n",
        "## k37 stored loader record tuple cell release gate-cost\n")),
    ("historical_k37", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/lib/cmp/loader.talma", "(defn mlReleaseStoredRecords ((ctx i64)) i64",
        "(defn mlReleaseStoredRecordX ((ctx i64)) i64")),
    ("compiler_benchmark_k37", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "current/COMPILER_BENCHMARK.md", "1560078", "1560079")),
    ("docs_k38", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "loader allocation record release", "loader allocation record X")),
    ("findings_k38", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "K38 RELEASE OK", "K38 RELEASE BAD")),
    ("gate_cost_k38", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k38_no_timing_threshold", "k38_old")),
    ("historical_k38", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/lib/cmp/loader.talma", "(defn mlReleaseAllocRecords ((ctx i64)) i64",
        "(defn mlReleaseAllocRecordX ((ctx i64)) i64")),
    ("current_tier_k38", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "loader allocation record release", "loader allocation record X")),
    ("compiler_benchmark_k38", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "current/COMPILER_BENCHMARK.md", "1560078", "1560079")),
    ("multi_compile_k38", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md",
        "## talma_k38 loader allocation record release multi-compile baseline",
        "## talma_k38 loader allocation record release multi-compile")),
    ("docs_k39", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k39", "talma_kX")),
    ("findings_k39", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "no workload rerun performed in k39", "no workload X")),
    ("gate_cost_k39", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k39_no_timing_threshold", "k39_old")),
    ("historical_k39", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "fresh k31 workload rerun", "fresh k31 workload X")),
    ("compiler_benchmark_k39", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "fresh k31 workload rerun", "fresh k31 workload X")),
    ("multi_compile_k39", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "per-cycle 1/32", "per-cycle 1/99")),
    ("root_k39", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k39", "talma_kX")),
    ("current_tier_k39", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "fresh k31 workload rerun", "fresh k31 workload X")),
    ("gate_architecture_k39", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K39a", "K39X")),
    ("docs_k40", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "caller-owned mlLoadProgram return tuple release", "caller-owned mlLoadProgram return tuple X")),
    ("findings_k40", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "no workload rerun in k40", "no workload X")),
    ("gate_cost_k40", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k40_no_timing_threshold", "k40_old")),
    ("historical_k40", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/src/compiler.talma", "(let _ (free loaded)", "(let _ 0")),
    ("compiler_benchmark_k40", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "0.190886", "0.190887")),
    ("multi_compile_k40", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "caller-owned mlLoadProgram return tuple release", "caller-owned mlLoadProgram return tuple X")),
    ("root_k40", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k40", "talma_kX")),
    ("current_tier_k40", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "caller-owned mlLoadProgram return tuple release", "caller-owned mlLoadProgram return tuple X")),
    ("gate_architecture_k40", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K40a", "K40X")),
    ("docs_k41", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "per-module localAll pair and list release", "per-module localAll pair and list X")),
    ("findings_k41", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "no workload rerun in k41", "no workload X")),
    ("gate_cost_k41", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k41_no_timing_threshold", "k41_old")),
    ("historical_k41", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/lib/cmp/loader.talma", "(defn mlFreeLocalPairsList ((lst i64)) i64",
        "(defn mlFreeLocalPairsListX ((lst i64)) i64")),
    ("compiler_benchmark_k41", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "per-module localAll pair and list release", "per-module localAll pair and list X")),
    ("multi_compile_k41", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "copy identity 85/85", "copy identity 85/86")),
    ("root_k41", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k41", "talma_kX")),
    ("current_tier_k41", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "per-module localAll pair and list release", "per-module localAll pair and list X")),
    ("gate_architecture_k41", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K41a", "K41X")),
    ("docs_k42", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "loader root and include-dir pair and list release", "loader root and include-dir pair and list X")),
    ("findings_k42", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "no workload rerun in k42", "no workload X")),
    ("gate_cost_k42", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k42_no_timing_threshold", "k42_old")),
    ("historical_k42", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/lib/cmp/loader.talma", "(defn mlFreeRootPairsGo ((lst i64) (i i64) (n i64)) i64",
        "(defn mlFreeRootPairsGoX ((lst i64) (i i64) (n i64)) i64")),
    ("compiler_benchmark_k42", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "loader root and include-dir pair and list release", "loader root and include-dir pair and list X")),
    ("multi_compile_k42", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "copy identity 86/86", "copy identity 86/87")),
    ("root_k42", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k42", "talma_kX")),
    ("current_tier_k42", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "loader root and include-dir pair and list release", "loader root and include-dir pair and list X")),
    ("gate_architecture_k42", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K42a", "K42X")),
    ("docs_k43", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "loader context internal-list release", "loader context internal-list X")),
    ("findings_k43", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "no workload rerun in k43", "no workload X")),
    ("gate_cost_k43", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k43_no_timing_threshold", "k43_old")),
    ("historical_k43", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/lib/cmp/loader.talma", "(defn mlFreeContextRecord ((ctx i64)) i64",
        "(defn mlFreeContextRecordX ((ctx i64)) i64")),
    ("compiler_benchmark_k43", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "loader context internal-list release", "loader context internal-list X")),
    ("multi_compile_k43", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "copy identity 87/87", "copy identity 87/88")),
    ("root_k43", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k43", "talma_kX")),
    ("current_tier_k43", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "loader context internal-list release", "loader context internal-list X")),
    ("gate_architecture_k43", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K43a", "K43X")),
    ("docs_k44", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "L2 byte-induction fill peephole", "L2 byte-induction fill X")),
    ("findings_k44", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "no committed workload record rewrite in k44", "no committed workload record rewrite in kX")),
    ("gate_cost_k44", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k44_no_timing_threshold", "k44_old")),
    ("historical_k44", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/lib/cmp/emit.talma", "(defn k44EmitFillLoop ((cwe i64)", "(defn k44EmitFillLoopX ((cwe i64)")),
    ("compiler_benchmark_k44", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "L2 byte-induction fill peephole", "L2 byte-induction fill X")),
    ("multi_compile_k44", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "copy identity 88/88", "copy identity 88/89")),
    ("root_k44", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k44", "talma_kX")),
    ("current_tier_k44", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "L2 byte-induction fill peephole", "L2 byte-induction fill X")),
    ("gate_architecture_k44", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K44a", "K44X")),
    ("docs_k45", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "L4 STOP record and json_filter profiling tier", "L4 STOP record and json_filter profiling X")),
    ("findings_k45", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "no committed workload record rewrite in k45", "no committed workload record rewrite in kX")),
    ("gate_cost_k45", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k45_no_timing_threshold", "k45_old")),
    ("historical_k45", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/OWNERSHIP_RELEASE.md", "L4 STOP record and json_filter profiling tier", "L4 STOP record and json_filter profiling X")),
    ("compiler_benchmark_k45", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "no compiler benchmark rerun", "no compiler benchmark X")),
    ("multi_compile_k45", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "copy identity 89/89", "copy identity 89/90")),
    ("root_k45", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k45", "talma_kX")),
    ("current_tier_k45", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "talma_k45", "talma_kX")),
    ("gate_architecture_k45", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K45a", "K45X")),
    ("docs_k46", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "T-W3 append-copy unroll peephole", "T-W3 append-copy unroll X")),
    ("findings_k46", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "no committed workload record rewrite in k46", "no committed workload record rewrite in kX")),
    ("gate_cost_k46", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k46_no_timing_threshold", "k46_old")),
    ("historical_k46", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/OWNERSHIP_RELEASE.md", "T-W3 append-copy unroll peephole", "T-W3 append-copy unroll X")),
    ("compiler_benchmark_k46", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "matched parent/child json_filter rerun is recorded", "matched parent/child json_filter rerun X")),
    ("multi_compile_k46", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "copy identity 89/89", "copy identity 89/90")),
    ("root_k46", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k46", "talma_kX")),
    ("current_tier_k46", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "talma_k46", "talma_kX")),
    ("gate_architecture_k46", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K46a", "K46X")),
    ("docs_k47", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "T-W3 literal-match lowering", "T-W3 literal-match X")),
    ("findings_k47", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "no committed workload record rewrite in k47", "no committed workload record rewrite in kX")),
    ("gate_cost_k47", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k47_no_timing_threshold", "k47_old")),
    ("historical_k47", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/OWNERSHIP_RELEASE.md", "T-W3 literal-match lowering", "T-W3 literal-match X")),
    ("compiler_benchmark_k47", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "talma_k47", "talma_kX")),
    ("multi_compile_k47", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "copy identity 90/90", "copy identity 90/91")),
    ("root_k47", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k47", "talma_kX")),
    ("current_tier_k47", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "talma_k47", "talma_kX")),
    ("gate_architecture_k47", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K47a", "K47X")),
    ("architecture_ledger_missing", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K47a` | R/H | manifest + K54a |\n", "")),
    ("docs_k48", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "no talma_k48 performance tier landed", "no talma_k48 performance X")),
    ("findings_k48", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "no committed workload record rewrite in k48", "no committed workload record rewrite in kX")),
    ("gate_cost_k48", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k48_no_timing_threshold", "k48_old")),
    ("historical_k48", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/OWNERSHIP_RELEASE.md", "STOP record and latency-bound analysis", "STOP record and latency-bound X")),
    ("compiler_benchmark_k48", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "talma_k48", "talma_kX")),
    ("multi_compile_k48", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "copy identity 91/91", "copy identity 91/92")),
    ("root_k48", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k48", "talma_kX")),
    ("current_tier_k48", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "talma_k48", "talma_kX")),
    ("gate_architecture_k48", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K48a", "K48X")),
    ("architecture_active_label", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "Active current-tier label: `K54a`",
        "Active current-tier label: `K53a`")),
    ("architecture_layer2_stale", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "Step `K54a` certifies only `talma_k54`",
        "Step `K53a` certifies only `talma_k53`")),
    ("architecture_ledger_k47a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K47a` | R/H | manifest + K54a |",
        "| `K47a` | R/H | manifest + K47a |")),
    ("architecture_ledger_other_k47a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K1a` | R/H | manifest + K54a |",
        "| `K1a` | R/H | manifest + K47a |")),
    ("architecture_prose_k47a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md",
        "(82 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
        "(82 file rows plus seed-chain link) with its one-to-one replacement `K47a`")),
    ("architecture_ledger_k1a_k46a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K1a` | R/H | manifest + K54a |",
        "| `K1a` | R/H | manifest + K46a |")),
    ("architecture_prose_k46a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md",
        "(82 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
        "(82 file rows plus seed-chain link) with its one-to-one replacement `K46a`")),
    ("architecture_ledger_k48a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K48a` | R/H | manifest + K54a |",
        "| `K48a` | R/H | manifest + K48a |")),
    ("architecture_ledger_other_k48a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K1a` | R/H | manifest + K54a |",
        "| `K1a` | R/H | manifest + K48a |")),
    ("architecture_prose_k48a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md",
        "(91 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
        "(91 file rows plus seed-chain link) with its one-to-one replacement `K48a`")),
    ("architecture_missing_k48a_row", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K48a` | R/H | manifest + K54a |\n", "")),
    ("architecture_layer1_combined", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "`B-COMBINED-LOWERING`", "`B-OTHER`")),
    ("docs_k49", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "T-W3 combined lowering", "T-W3 combined X")),
    ("findings_k49", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "combined T-W3 digit-conversion and append-copy lowering", "combined T-W3 digit-conversion and append-copy X")),
    ("gate_cost_k49", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k49_no_timing_threshold", "k49_old")),
    ("historical_k49", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/OWNERSHIP_RELEASE.md", "T-W3 combined lowering", "T-W3 combined X")),
    ("compiler_benchmark_k49", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "T-W3 combined lowering", "T-W3 combined X")),
    ("multi_compile_k49", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "combined T-W3 digit-conversion and append-copy lowering", "combined T-W3 digit-conversion and append-copy X")),
    ("root_k49", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k49", "talma_kX")),
    ("current_tier_k49", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "talma_k49", "talma_kX")),
    ("gate_architecture_k49", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K49a", "K49X")),
    ("architecture_ledger_k49a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K49a` | R/H | manifest + K54a |",
        "| `K49a` | R/H | manifest + K49a |")),
    ("architecture_ledger_other_k49a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K1a` | R/H | manifest + K54a |",
        "| `K1a` | R/H | manifest + K49a |")),
    ("architecture_prose_k49a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md",
        "(92 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
        "(92 file rows plus seed-chain link) with its one-to-one replacement `K49a`")),
    ("architecture_missing_k49a_row", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K49a` | R/H | manifest + K54a |\n", "")),
    ("docs_k50", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "no talma_k50 performance tier landed", "no talma_k50 performance X")),
    ("findings_k50", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "no committed workload record rewrite in k50", "no committed workload record rewrite in kX")),
    ("gate_cost_k50", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k50_no_timing_threshold", "k50_old")),
    ("historical_k50", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/OWNERSHIP_RELEASE.md", "STOP record and root-cause analysis", "STOP record and root-cause X")),
    ("compiler_benchmark_k50", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "talma_k50", "talma_kX")),
    ("multi_compile_k50", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "copy identity 92/92", "copy identity 92/93")),
    ("root_k50", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k50", "talma_kX")),
    ("current_tier_k50", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "talma_k50", "talma_kX")),
    ("gate_architecture_k50", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K50a", "K50X")),
    ("docs_k51", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "immediate-parent compiler benchmark policy tier", "immediate-parent compiler benchmark policy X")),
    ("findings_k51", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "immediate_parent_tier=talma_k50", "immediate_parent_tier=talma_k49")),
    ("gate_cost_k51", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "k51_no_timing_threshold", "k51_old")),
    ("historical_k51", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/OWNERSHIP_RELEASE.md", "immediate-parent compiler benchmark policy tier", "immediate-parent compiler benchmark policy X")),
    ("compiler_benchmark_k51", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "talma_k51", "talma_kX")),
    ("multi_compile_k51", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "immediate-parent compiler benchmark policy tier", "immediate-parent compiler benchmark policy X")),
    ("root_k51", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k51", "talma_kX")),
    ("current_tier_k51", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "talma_k51", "talma_kX")),
    ("gate_architecture_k51", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K51a", "K51X")),
    ("gate_architecture_k52", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K52a", "K52X")),
    ("architecture_layer1_k51", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md",
        "`current/test/compiler_benchmark_policy.py`",
        "`current/test/other_checker.py`")),
    ("architecture_ledger_k50a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K50a` | R/H | manifest + K54a |",
        "| `K50a` | R/H | manifest + K50a |")),
    ("architecture_ledger_other_k50a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K1a` | R/H | manifest + K54a |",
        "| `K1a` | R/H | manifest + K50a |")),
    ("architecture_prose_k50a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md",
        "(92 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
        "(92 file rows plus seed-chain link) with its one-to-one replacement `K50a`")),
    ("architecture_missing_k50a_row", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K50a` | R/H | manifest + K54a |\n", "")),
    ("immediate_parent_child_median_ge", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_numeric_mode_tree(
        t, parent_kwargs={"child_median": 0.200000, "parent_median": 0.199000})),
    ("immediate_parent_wrong_tier", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_numeric_mode_tree(
        t, evidence_fault="wrong_parent_tier")),
    ("immediate_parent_nonfree_gt_10", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_numeric_mode_tree(
        t, parent_kwargs={"nonfree_rel": 11.0})),
    ("immediate_parent_scaling_gt_10", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_numeric_mode_tree(
        t, parent_kwargs={"scaling_rel": 11.0})),
    ("immediate_parent_fewer_than_3_repeats", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_numeric_mode_tree(
        t, evidence_kwargs={"repeats": 2})),
    ("immediate_parent_repeat_child_ge_parent", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_numeric_mode_tree(
        t, evidence_kwargs={"repeat_bad_child": True})),
    ("immediate_parent_fewer_than_21_pairs", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_numeric_mode_tree(
        t, evidence_kwargs={"pairs": 20})),
    ("immediate_parent_interleaved_median_ge_parent", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_numeric_mode_tree(
        t, evidence_kwargs={"interleaved_bad": True})),
    ("immediate_parent_missing_variance_layout_note", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_numeric_mode_tree(
        t, evidence_kwargs={"layout_missing": True})),
    ("immediate_parent_missing_evidence_record", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_numeric_mode_tree(
        t, evidence_fault="missing_evidence_record")),
    ("immediate_parent_copy_identity_claimed_source_differs", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_copy_identity_source_diff_tree(t)),
    ("retained_k14_strict_ordering", "COMPILER BENCHMARK POLICY FAIL:", lambda t: mutate_k14_strict_ordering(t)),
    ("docs_k52", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "record-only gate-cost tier", "record-only gate cost X")),
    ("findings_k52", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "immediate_parent_tier=talma_k51", "immediate_parent_tier=talma_k50")),
    ("gate_cost_k52", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "talma_k52_no_timing_threshold=", "talma_k52_old=")),
    ("historical_k52", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/OWNERSHIP_RELEASE.md", "record-only gate-cost tier", "record-only gate cost X")),
    ("compiler_benchmark_k52", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "talma_k52", "talma_kX")),
    ("multi_compile_k52", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "record-only gate-cost tier", "record-only gate cost X")),
    ("root_k52", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k52", "talma_kX")),
    ("current_tier_k52", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "talma_k52", "talma_kX")),
    ("architecture_layer1_k52", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md",
        "The `talma_k52` tier is a record-only gate-cost tier",
        "The `talma_k52` tier is a record-only tier")),
    ("architecture_ledger_k51a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K51a` | R/H | manifest + K54a |",
        "| `K51a` | R/H | manifest + K51a |")),
    ("architecture_ledger_other_k51a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K1a` | R/H | manifest + K54a |",
        "| `K1a` | R/H | manifest + K51a |")),
    ("architecture_prose_k51a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md",
        "(94 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
        "(94 file rows plus seed-chain link) with its one-to-one replacement `K51a`")),
    ("architecture_missing_k51a_row", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K51a` | R/H | manifest + K54a |\n", "")),
    ("gate_parallel_group_token_k52", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/check-step.sh", "K52-BG-SECTIONS", "K52-BG-REMOVED")),
    ("gate_parallel_loader_token_k52", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/check-step.sh", "B-LOADER-PAR-1", "B-LOADER-PAR-X")),
    ("gate_timing_instrument_token_k52", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/check-step.sh", "TALMA_GATE_TIMING_DIR", "TALMA_GATE_TIMING_X")),
    ("check_step_retired_k51a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/check-step.sh", "step \"(K54a)", "step \"(K51a)\nstep \"(K54a)")),
    ("check_step_retired_k52a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/check-step.sh", "step \"(K54a)", "step \"(K52a)\nstep \"(K54a)")),
    ("docs_k53", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "record-only layout-policy tier", "record-only layout-policy X")),
    ("findings_k53", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "record-only layout-policy tier", "record-only layout-policy X")),
    ("gate_cost_k53", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "talma_k53_no_timing_threshold=", "talma_k53_old=")),
    ("historical_k53", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/OWNERSHIP_RELEASE.md", "record-only layout-policy tier", "record-only layout-policy X")),
    ("compiler_benchmark_k53", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "talma_k53", "talma_kX")),
    ("multi_compile_k53", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "record-only layout-policy tier", "record-only layout-policy X")),
    ("root_k53", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k53", "talma_kX")),
    ("current_tier_k53", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "talma_k53", "talma_kX")),
    ("gate_architecture_k53", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K53a", "K53X")),
    ("architecture_layer1_k53", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md",
        "The `talma_k53` tier is a record-only layout-policy tier",
        "The `talma_k53` tier is a record-only tier")),
    ("architecture_ledger_k52a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K52a` | R/H | manifest + K54a |",
        "| `K52a` | R/H | manifest + K52a |")),
    ("architecture_ledger_other_k52a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K1a` | R/H | manifest + K54a |",
        "| `K1a` | R/H | manifest + K52a |")),
    ("architecture_prose_k52a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md",
        "(94 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
        "(94 file rows plus seed-chain link) with its one-to-one replacement `K52a`")),
    ("architecture_missing_k52a_row", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K52a` | R/H | manifest + K54a |\n", "")),
    ("docs_k54", "DOCS POLICY FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k54", "talma_kX")),
    ("findings_k54", "FINDINGS POLICY FAIL:", lambda t: replace_text(
        t, "docs/FINDINGS.md", "K54 L3 VECTOR-FILL OK", "K54 L3 VECTOR-FILL X")),
    ("gate_cost_k54", "GATE COST POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_COST.md", "talma_k54_no_timing_threshold=", "talma_k54_old=")),
    ("historical_k54", "HISTORICAL EVIDENCE POLICY FAIL:", lambda t: replace_text(
        t, "current/OWNERSHIP_RELEASE.md", "L3 vectorized-fill lowering", "L3 vectorized-fill X")),
    ("compiler_benchmark_k54", "COMPILER BENCHMARK POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_PROGRESS.md", "talma_k54", "talma_kX")),
    ("multi_compile_k54", "MULTI_COMPILE POLICY FAIL:", lambda t: replace_text(
        t, "current/MULTI_COMPILE_BASELINE.md", "L3 vectorized-fill lowering", "L3 vectorized-fill X")),
    ("root_k54", "ROOT HYGIENE FAIL:", lambda t: replace_text(
        t, "README.md", "talma_k54", "talma_kX")),
    ("current_tier_k54", "CURRENT TIER POLICY FAIL:", lambda t: replace_text(
        t, "current/FREEZE_READINESS.md", "talma_k54", "talma_kX")),
    ("gate_architecture_k54", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "K54a", "K54X")),
    ("architecture_b_vector_fill", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "B-VECTOR-FILL", "B-OTHER")),
    ("architecture_layer1_k54", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md",
        "The `talma_k54` tier is the L3 vectorized-fill lowering tier",
        "The `talma_k54` tier is a record-only tier")),
    ("architecture_ledger_k53a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K53a` | R/H | manifest + K54a |",
        "| `K53a` | R/H | manifest + K53a |")),
    ("architecture_ledger_other_k53a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K1a` | R/H | manifest + K54a |",
        "| `K1a` | R/H | manifest + K53a |")),
    ("architecture_missing_k53a_row", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/GATE_ARCHITECTURE.md", "| `K53a` | R/H | manifest + K54a |\n", "")),
    ("check_step_retired_k53a", "GATE ARCHITECTURE POLICY FAIL:", lambda t: replace_text(
        t, "current/check-step.sh", "step \"(K54a)", "step \"(K53a)\nstep \"(K54a)")),
    ("layout_policy_missing_field", "LAYOUT POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_DISCIPLINE.md", "layout_method=padding-function insertion",
        "layout_metod=padding-function insertion")),
    ("layout_policy_missing_evidence", "LAYOUT POLICY FAIL:", lambda t: replace_text(
        t, "current/PROPOSAL.md", "layout_wall_spread_percent=", "layout_wall_spread_percentX=")),
    ("layout_policy_waiver", "LAYOUT POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_DISCIPLINE.md", "no waiver or normalization is permitted",
        "layout waiver: drift is ignored")),
    ("layout_policy_timing_threshold", "LAYOUT POLICY FAIL:", lambda t: replace_text(
        t, "current/PROPOSAL.md", "layout_instrument_limits=single host and session",
        "The timing threshold is 2% for layout noise. layout_instrument_limits=single host and session")),
    ("layout_policy_missing_strict", "LAYOUT POLICY FAIL:", lambda t: replace_text(
        t, "docs/PERFORMANCE_DISCIPLINE.md", "strict child-below-parent",
        "child-below-parent")),
    ("immediate_parent_missing_layout_method", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_numeric_mode_tree(
        t, evidence_fault="missing_layout_method")),
    ("immediate_parent_invalid_layout_shift", "COMPILER BENCHMARK POLICY FAIL:", lambda t: make_numeric_mode_tree(
        t, evidence_fault="invalid_layout_shift")),
    ("manifest", "FROZEN HISTORY AUDIT FAIL: tier_count", lambda t: mutate_manifest_count(t)),
    ("manifest_generator", "FROZEN HISTORY MANIFEST FAIL:", lambda t: mutate_manifest_count(t)),
)


class SuiteError(Exception):
    pass


def fail(message):
    raise SuiteError(message)


def replace_text(root, rel, old, new):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    if old not in s:
        fail(f"mutation target missing in {rel}: {old}")
    p.write_text(s.replace(old, new), encoding="utf-8")


def load_compiler_benchmark_policy():
    import importlib.util
    path = pathlib.Path(__file__).resolve().parent / "compiler_benchmark_policy.py"
    spec = importlib.util.spec_from_file_location("talma_compiler_benchmark_policy_impl", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def copy_tiers_with_mutable_parent(root):
    tiers = root / "tiers"
    target = tiers.resolve() if tiers.is_symlink() else tiers
    if tiers.is_symlink() or tiers.is_file():
        tiers.unlink()
    elif tiers.is_dir():
        shutil.rmtree(tiers)
    tiers.mkdir()
    for child in sorted(target.iterdir()):
        if child.name == "talma_k53":
            shutil.copytree(child, tiers / "talma_k53")
        elif child.is_dir():
            (tiers / child.name).symlink_to(child)
    return tiers / "talma_k53"


def make_numeric_mode_tree(root, parent_kwargs=None, evidence_kwargs=None, evidence_fault=None):
    parent_dir = copy_tiers_with_mutable_parent(root)
    seed_path = parent_dir / "frozen.clif"
    seed_path.write_bytes(seed_path.read_bytes() + b"\n")
    parent_bytes = seed_path.read_bytes()
    child_bytes = (root / "current" / "frozen.clif").read_bytes()
    child_src = (root / "current" / "src" / "compiler.talma").read_bytes()
    parent_sha = hashlib.sha256(parent_bytes).hexdigest()
    child_sha = hashlib.sha256(child_bytes).hexdigest()
    child_src_sha = hashlib.sha256(child_src).hexdigest()
    mod = load_compiler_benchmark_policy()
    parent_text = mod.build_numeric_parent_text(
        "talma_k53", len(parent_bytes), parent_sha, len(child_bytes),
        child_sha, child_src_sha, **(parent_kwargs or {}),
    )
    evidence_text = mod.build_numeric_evidence_text(
        "talma_k53", len(parent_bytes), parent_sha, len(child_bytes),
        child_sha, **(evidence_kwargs or {}),
    )
    if evidence_fault == "wrong_parent_tier":
        evidence_text = evidence_text.replace(
            "immediate_parent_tier=talma_k53", "immediate_parent_tier=talma_k52", 1,
        )
    if evidence_fault == "missing_layout_method":
        evidence_text = evidence_text.replace(
            "layout_method=padding-function insertion", "layout_method=function-order permutation", 1,
        )
    if evidence_fault == "invalid_layout_shift":
        evidence_text = evidence_text.replace(
            "layout_address_shift_bytes=408", "layout_address_shift_bytes=abc", 1,
        )
    (root / "current" / "COMPILER_BENCHMARK_PARENT.md").write_text(parent_text, encoding="utf-8")
    evidence_path = root / "current" / "COMPILER_BENCHMARK_PARENT_EVIDENCE.md"
    if evidence_fault == "missing_evidence_record":
        if evidence_path.exists():
            evidence_path.unlink()
    else:
        evidence_path.write_text(evidence_text, encoding="utf-8")


def make_copy_identity_source_diff_tree(root):
    parent = root / "tiers" / "talma_k53"
    for rel in ("COMPILER_BENCHMARK_PARENT.md", "COMPILER_BENCHMARK_PARENT_EVIDENCE.md"):
        data = (parent / rel).read_bytes().decode("utf-8")
        data = data.replace("immediate_parent_tier=talma_k52", "immediate_parent_tier=talma_k53")
        data = data.replace("tiers/talma_k52/", "tiers/talma_k53/")
        (root / "current" / rel).write_text(data, encoding="utf-8")


def mutate_k14_strict_ordering(root):
    p = root / "current" / "COMPILER_BENCHMARK.md"
    text = p.read_text(encoding="utf-8")
    old = "| self-compile median wall time (s) | 0.231917 | 0.221778 | -0.010138 | -4.37% |"
    new = "| self-compile median wall time (s) | 0.231917 | 0.245000 | 0.013083 | +5.64% |"
    if old not in text:
        fail("mutation target missing in current/COMPILER_BENCHMARK.md: self-compile median row")
    p.write_text(text.replace(old, new, 1), encoding="utf-8")


def mutate_manifest_count(root):
    p = root / "current" / "frozen_history_manifest.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    data["tier_count"] = data["tier_count"] - 1
    p.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def run(cmd, root, expect_rc=0, expect_text=None, label=None, env=None):
    run_env = None
    if env:
        run_env = dict(os.environ)
        run_env.update(env)
    proc = subprocess.run(
        cmd, cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, check=False, env=run_env,
    )
    out = proc.stdout + proc.stderr
    if proc.returncode != expect_rc:
        fail(f"{label} rc={proc.returncode} expected {expect_rc}: {out.strip()[:400]}")
    if expect_text and expect_text not in out:
        fail(f"{label} output missing {expect_text!r}: {out.strip()[:400]}")
    return out


def change_policy_arms(root):
    script = root / "current/test/change_policy.py"
    out = run([sys.executable, "-B", str(script), "--repo", str(root), "--files", "README.md"], root, label="change_policy docs")
    if "heavy=false" not in out:
        fail(f"change_policy docs-only classification differs: {out.strip()}")
    out = run([sys.executable, "-B", str(script), "--repo", str(root), "--files", "current/src/compiler.talma"], root, label="change_policy code")
    if "heavy=true" not in out:
        fail(f"change_policy code classification differs: {out.strip()}")
    out = run([sys.executable, "-B", str(script), "--repo", str(root), "--files", "README.md,current/src/compiler.talma"], root, label="change_policy mixed")
    if "heavy=true" not in out:
        fail(f"change_policy mixed classification differs: {out.strip()}")
    out = run([sys.executable, "-B", str(script), "--repo", str(root), "--files", "/etc/passwd"], root, label="change_policy absolute")
    if "heavy=true" not in out:
        fail(f"change_policy absolute path classification differs: {out.strip()}")
    out = run([sys.executable, "-B", str(script), "--repo", str(root), "--files", "../README.md"], root, label="change_policy parent")
    if "heavy=true" not in out:
        fail(f"change_policy parent path classification differs: {out.strip()}")
    # Git event classification in a small temporary repository.
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-change-policy-"))
    try:
        def git(*args):
            proc = subprocess.run(["git", "-C", str(tmp)] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            return proc.stdout.strip()
        git("init", "-q")
        git("config", "user.email", "test@example.com")
        git("config", "user.name", "test")
        git("checkout", "-q", "-b", "main")
        (tmp / "README.md").write_text("base\n", encoding="utf-8")
        git("add", "-A")
        git("commit", "-q", "-m", "base")
        base = git("rev-parse", "HEAD")
        (tmp / "README.md").write_text("docs\n", encoding="utf-8")
        git("add", "-A")
        git("commit", "-q", "-m", "docs")
        head = git("rev-parse", "HEAD")
        event = tmp / "event_docs.json"
        event.write_text(json.dumps({"pull_request": {"base": {"sha": base}, "head": {"sha": head}}}), encoding="utf-8")
        out = run([sys.executable, "-B", str(script), "--repo", str(tmp), "--event-path", str(event)], tmp, label="change_policy docs event", env={"GITHUB_EVENT_NAME": "pull_request"})
        if "heavy=false" not in out:
            fail(f"change_policy docs event differs: {out.strip()}")
        (tmp / "src").mkdir()
        (tmp / "src" / "compiler.talma").write_text("code\n", encoding="utf-8")
        git("add", "-A")
        git("commit", "-q", "-m", "code")
        code = git("rev-parse", "HEAD")
        event2 = tmp / "event_code.json"
        event2.write_text(json.dumps({"pull_request": {"base": {"sha": base}, "head": {"sha": code}}}), encoding="utf-8")
        out = run([sys.executable, "-B", str(script), "--repo", str(tmp), "--event-path", str(event2)], tmp, label="change_policy code event", env={"GITHUB_EVENT_NAME": "pull_request"})
        if "heavy=true" not in out:
            fail(f"change_policy code event differs: {out.strip()}")
        event3 = tmp / "event_missing.json"
        out = run([sys.executable, "-B", str(script), "--repo", str(tmp), "--event-path", str(event3)], tmp, label="change_policy missing event", env={"GITHUB_EVENT_NAME": "pull_request"})
        if "heavy=true" not in out:
            fail(f"change_policy missing event differs: {out.strip()}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 4


def copy_or_link(src, dst):
    if src.name in ("current", "docs", "arcs", "benchmarks"):
        shutil.copytree(src, dst, symlinks=True)
    elif src.name in ("README.md", "BENCHMARKS.md", "LICENSE"):
        shutil.copy2(src, dst)
    elif src.name == "archive":
        dst.mkdir()
        shutil.copy2(src / "README.md", dst / "README.md")
        os.symlink(src / "tiers", dst / "tiers")
        os.symlink(src / "arcs", dst / "arcs")
    elif src.name == "assembler":
        dst.mkdir()
        shutil.copy2(src / "Cargo.toml", dst / "Cargo.toml")
    elif src.name == "tools":
        dst.mkdir()
        shutil.copy2(src / "root_hygiene.py", dst / "root_hygiene.py")
    elif src.name == ".github":
        (dst / "workflows").mkdir(parents=True)
        shutil.copy2(src / "workflows" / "ci.yml", dst / "workflows" / "ci.yml")
    else:
        os.symlink(src, dst)


def make_base(root):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-policy-suite-"))
    for entry in sorted(root.iterdir()):
        if entry.name == ".git":
            continue
        copy_or_link(entry, tmp / entry.name)
    return tmp


def positive(root):
    count = 0
    for name, script, token in POLICY_SCRIPTS:
        run([sys.executable, "-B", str(root / script), "--root", str(root)], root, expect_text=token, label=f"positive {name}")
        count += 1
    run([sys.executable, "-B", str(root / "current/test/ci_policy.py"), "--root", str(root)], root, expect_text="CI POLICY OK:", label="positive ci")
    count += 1
    run([sys.executable, "-B", str(root / "current/test/frozen_history_audit.py"), "--root", str(root)], root, expect_text="FROZEN HISTORY AUDIT OK:", label="positive manifest")
    count += 1
    run(
        [sys.executable, "-B", str(root / "current/test/build_frozen_history_manifest.py"), "--root", str(root), "--check"],
        root, expect_text="FROZEN HISTORY MANIFEST CHECK OK:", label="positive manifest_generator_check",
    )
    count += 1
    for name, script, token in (
        ("compiler_benchmark_selftest", "current/test/compiler_benchmark_policy.py", "COMPILER BENCHMARK POLICY SELFTEST OK:"),
        ("gate_architecture_selftest", "current/test/gate_architecture_policy.py", "GATE ARCHITECTURE POLICY SELFTEST OK:"),
        ("current_tier_selftest", "current/test/current_tier_policy.py", "CURRENT TIER POLICY SELFTEST OK:"),
        ("manifest_selftest", "current/test/frozen_history_audit.py", "FROZEN HISTORY AUDIT SELFTEST OK:"),
        ("manifest_generator_selftest", "current/test/build_frozen_history_manifest.py", "FROZEN HISTORY MANIFEST SELFTEST OK:"),
        ("historical_evidence_selftest", "current/test/historical_evidence_policy.py", "HISTORICAL EVIDENCE POLICY SELFTEST OK:"),
        ("gate_cost_selftest", "current/test/gate_cost_policy.py", "GATE COST POLICY SELFTEST OK:"),
    ):
        run([sys.executable, "-B", str(root / script), "--root", str(root), "--self-test"], root, expect_text=token, label=f"positive {name}")
        count += 1
    change_policy_arms(root)
    count += 1
    return count


def faults(root):
    count = 0
    for name, expect, mutate in FAULTS:
        tmp = make_base(root)
        try:
            mutate(tmp)
            policy = {
                "docs": "current/test/docs_policy.py",
                "compiler_benchmark": "current/test/compiler_benchmark_policy.py",
                "workload_benchmark": "current/test/workload_benchmark_policy.py",
                "workload_k31_value": "current/test/workload_benchmark_policy.py",
                "workload_k31_seed": "current/test/workload_benchmark_policy.py",
                "workload_k31_false_current_seed": "current/test/workload_benchmark_policy.py",
                "workload_k31_dirwalk_value": "current/test/workload_benchmark_policy.py",
                "findings": "current/test/findings_policy.py",
                "closure": "current/test/closure_policy.py",
                "bottleneck": "current/test/bottleneck_policy.py",
                "milestone": "current/test/milestone_policy.py",
                "license": "current/test/license_policy.py",
                "instruction_cost": "current/test/instruction_cost_policy.py",
                "buffer_release": "current/test/buffer_release_policy.py",
                "multi_compile": "current/test/multi_compile_policy.py",
                "ci": "current/test/ci_policy.py",
                "root": "tools/root_hygiene.py",
                "gate_architecture": "current/test/gate_architecture_policy.py",
                "gate_cost": "current/test/gate_cost_policy.py",
                "historical_evidence": "current/test/historical_evidence_policy.py",
                "current_tier": "current/test/current_tier_policy.py",
                "findings_k37": "current/test/findings_policy.py",
                "gate_cost_k37": "current/test/gate_cost_policy.py",
                "historical_k37": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k37": "current/test/compiler_benchmark_policy.py",
                "docs_k38": "current/test/docs_policy.py",
                "findings_k38": "current/test/findings_policy.py",
                "gate_cost_k38": "current/test/gate_cost_policy.py",
                "historical_k38": "current/test/historical_evidence_policy.py",
                "current_tier_k38": "current/test/current_tier_policy.py",
                "compiler_benchmark_k38": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k38": "current/test/multi_compile_policy.py",
                "docs_k39": "current/test/docs_policy.py",
                "findings_k39": "current/test/findings_policy.py",
                "gate_cost_k39": "current/test/gate_cost_policy.py",
                "historical_k39": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k39": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k39": "current/test/multi_compile_policy.py",
                "root_k39": "tools/root_hygiene.py",
                "current_tier_k39": "current/test/current_tier_policy.py",
                "gate_architecture_k39": "current/test/gate_architecture_policy.py",
                "docs_k40": "current/test/docs_policy.py",
                "findings_k40": "current/test/findings_policy.py",
                "gate_cost_k40": "current/test/gate_cost_policy.py",
                "historical_k40": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k40": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k40": "current/test/multi_compile_policy.py",
                "root_k40": "tools/root_hygiene.py",
                "current_tier_k40": "current/test/current_tier_policy.py",
                "gate_architecture_k40": "current/test/gate_architecture_policy.py",
                "docs_k41": "current/test/docs_policy.py",
                "findings_k41": "current/test/findings_policy.py",
                "gate_cost_k41": "current/test/gate_cost_policy.py",
                "historical_k41": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k41": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k41": "current/test/multi_compile_policy.py",
                "root_k41": "tools/root_hygiene.py",
                "current_tier_k41": "current/test/current_tier_policy.py",
                "gate_architecture_k41": "current/test/gate_architecture_policy.py",
                "docs_k42": "current/test/docs_policy.py",
                "findings_k42": "current/test/findings_policy.py",
                "gate_cost_k42": "current/test/gate_cost_policy.py",
                "historical_k42": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k42": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k42": "current/test/multi_compile_policy.py",
                "root_k42": "tools/root_hygiene.py",
                "current_tier_k42": "current/test/current_tier_policy.py",
                "gate_architecture_k42": "current/test/gate_architecture_policy.py",
                "docs_k43": "current/test/docs_policy.py",
                "findings_k43": "current/test/findings_policy.py",
                "gate_cost_k43": "current/test/gate_cost_policy.py",
                "historical_k43": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k43": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k43": "current/test/multi_compile_policy.py",
                "root_k43": "tools/root_hygiene.py",
                "current_tier_k43": "current/test/current_tier_policy.py",
                "gate_architecture_k43": "current/test/gate_architecture_policy.py",
                "docs_k44": "current/test/docs_policy.py",
                "findings_k44": "current/test/findings_policy.py",
                "gate_cost_k44": "current/test/gate_cost_policy.py",
                "historical_k44": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k44": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k44": "current/test/multi_compile_policy.py",
                "root_k44": "tools/root_hygiene.py",
                "current_tier_k44": "current/test/current_tier_policy.py",
                "gate_architecture_k44": "current/test/gate_architecture_policy.py",
                "docs_k45": "current/test/docs_policy.py",
                "findings_k45": "current/test/findings_policy.py",
                "gate_cost_k45": "current/test/gate_cost_policy.py",
                "historical_k45": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k45": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k45": "current/test/multi_compile_policy.py",
                "root_k45": "tools/root_hygiene.py",
                "current_tier_k45": "current/test/current_tier_policy.py",
                "gate_architecture_k45": "current/test/gate_architecture_policy.py",
                "docs_k46": "current/test/docs_policy.py",
                "findings_k46": "current/test/findings_policy.py",
                "gate_cost_k46": "current/test/gate_cost_policy.py",
                "historical_k46": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k46": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k46": "current/test/multi_compile_policy.py",
                "root_k46": "tools/root_hygiene.py",
                "current_tier_k46": "current/test/current_tier_policy.py",
                "gate_architecture_k46": "current/test/gate_architecture_policy.py",
                "docs_k47": "current/test/docs_policy.py",
                "findings_k47": "current/test/findings_policy.py",
                "gate_cost_k47": "current/test/gate_cost_policy.py",
                "historical_k47": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k47": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k47": "current/test/multi_compile_policy.py",
                "root_k47": "tools/root_hygiene.py",
                "current_tier_k47": "current/test/current_tier_policy.py",
                "gate_architecture_k47": "current/test/gate_architecture_policy.py",
                "architecture_active_label": "current/test/gate_architecture_policy.py",
                "architecture_layer2_stale": "current/test/gate_architecture_policy.py",
                "architecture_ledger_missing": "current/test/gate_architecture_policy.py",
                "docs_k48": "current/test/docs_policy.py",
                "findings_k48": "current/test/findings_policy.py",
                "gate_cost_k48": "current/test/gate_cost_policy.py",
                "historical_k48": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k48": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k48": "current/test/multi_compile_policy.py",
                "root_k48": "tools/root_hygiene.py",
                "current_tier_k48": "current/test/current_tier_policy.py",
                "gate_architecture_k48": "current/test/gate_architecture_policy.py",
                "architecture_ledger_k47a": "current/test/gate_architecture_policy.py",
                "architecture_ledger_other_k47a": "current/test/gate_architecture_policy.py",
                "architecture_prose_k47a": "current/test/gate_architecture_policy.py",
                "architecture_ledger_k1a_k46a": "current/test/gate_architecture_policy.py",
                "architecture_prose_k46a": "current/test/gate_architecture_policy.py",
                "architecture_ledger_k48a": "current/test/gate_architecture_policy.py",
                "architecture_ledger_other_k48a": "current/test/gate_architecture_policy.py",
                "architecture_prose_k48a": "current/test/gate_architecture_policy.py",
                "architecture_missing_k48a_row": "current/test/gate_architecture_policy.py",
                "architecture_layer1_combined": "current/test/gate_architecture_policy.py",
                "docs_k49": "current/test/docs_policy.py",
                "findings_k49": "current/test/findings_policy.py",
                "gate_cost_k49": "current/test/gate_cost_policy.py",
                "historical_k49": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k49": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k49": "current/test/multi_compile_policy.py",
                "root_k49": "tools/root_hygiene.py",
                "current_tier_k49": "current/test/current_tier_policy.py",
                "gate_architecture_k49": "current/test/gate_architecture_policy.py",
                "architecture_ledger_k49a": "current/test/gate_architecture_policy.py",
                "architecture_ledger_other_k49a": "current/test/gate_architecture_policy.py",
                "architecture_prose_k49a": "current/test/gate_architecture_policy.py",
                "architecture_missing_k49a_row": "current/test/gate_architecture_policy.py",
                "docs_k50": "current/test/docs_policy.py",
                "findings_k50": "current/test/findings_policy.py",
                "gate_cost_k50": "current/test/gate_cost_policy.py",
                "historical_k50": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k50": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k50": "current/test/multi_compile_policy.py",
                "root_k50": "tools/root_hygiene.py",
                "current_tier_k50": "current/test/current_tier_policy.py",
                "gate_architecture_k50": "current/test/gate_architecture_policy.py",
                "docs_k51": "current/test/docs_policy.py",
                "findings_k51": "current/test/findings_policy.py",
                "gate_cost_k51": "current/test/gate_cost_policy.py",
                "historical_k51": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k51": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k51": "current/test/multi_compile_policy.py",
                "root_k51": "tools/root_hygiene.py",
                "current_tier_k51": "current/test/current_tier_policy.py",
                "gate_architecture_k51": "current/test/gate_architecture_policy.py",
                "architecture_layer1_k51": "current/test/gate_architecture_policy.py",
                "architecture_ledger_k50a": "current/test/gate_architecture_policy.py",
                "architecture_ledger_other_k50a": "current/test/gate_architecture_policy.py",
                "architecture_prose_k50a": "current/test/gate_architecture_policy.py",
                "architecture_missing_k50a_row": "current/test/gate_architecture_policy.py",
                "immediate_parent_child_median_ge": "current/test/compiler_benchmark_policy.py",
                "immediate_parent_wrong_tier": "current/test/compiler_benchmark_policy.py",
                "immediate_parent_nonfree_gt_10": "current/test/compiler_benchmark_policy.py",
                "immediate_parent_scaling_gt_10": "current/test/compiler_benchmark_policy.py",
                "immediate_parent_fewer_than_3_repeats": "current/test/compiler_benchmark_policy.py",
                "immediate_parent_repeat_child_ge_parent": "current/test/compiler_benchmark_policy.py",
                "immediate_parent_fewer_than_21_pairs": "current/test/compiler_benchmark_policy.py",
                "immediate_parent_interleaved_median_ge_parent": "current/test/compiler_benchmark_policy.py",
                "immediate_parent_missing_variance_layout_note": "current/test/compiler_benchmark_policy.py",
                "immediate_parent_missing_evidence_record": "current/test/compiler_benchmark_policy.py",
                "immediate_parent_copy_identity_claimed_source_differs": "current/test/compiler_benchmark_policy.py",
                "retained_k14_strict_ordering": "current/test/compiler_benchmark_policy.py",
                "docs_k52": "current/test/docs_policy.py",
                "findings_k52": "current/test/findings_policy.py",
                "gate_cost_k52": "current/test/gate_cost_policy.py",
                "historical_k52": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k52": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k52": "current/test/multi_compile_policy.py",
                "root_k52": "tools/root_hygiene.py",
                "current_tier_k52": "current/test/current_tier_policy.py",
                "gate_architecture_k52": "current/test/gate_architecture_policy.py",
                "architecture_layer1_k52": "current/test/gate_architecture_policy.py",
                "architecture_ledger_k51a": "current/test/gate_architecture_policy.py",
                "architecture_ledger_other_k51a": "current/test/gate_architecture_policy.py",
                "architecture_prose_k51a": "current/test/gate_architecture_policy.py",
                "architecture_missing_k51a_row": "current/test/gate_architecture_policy.py",
                "gate_parallel_group_token_k52": "current/test/gate_architecture_policy.py",
                "gate_parallel_loader_token_k52": "current/test/gate_architecture_policy.py",
                "gate_timing_instrument_token_k52": "current/test/gate_architecture_policy.py",
                "check_step_retired_k51a": "current/test/gate_architecture_policy.py",
                "docs_k53": "current/test/docs_policy.py",
                "findings_k53": "current/test/findings_policy.py",
                "gate_cost_k53": "current/test/gate_cost_policy.py",
                "historical_k53": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k53": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k53": "current/test/multi_compile_policy.py",
                "root_k53": "tools/root_hygiene.py",
                "current_tier_k53": "current/test/current_tier_policy.py",
                "gate_architecture_k53": "current/test/gate_architecture_policy.py",
                "architecture_layer1_k53": "current/test/gate_architecture_policy.py",
                "architecture_ledger_k52a": "current/test/gate_architecture_policy.py",
                "architecture_ledger_other_k52a": "current/test/gate_architecture_policy.py",
                "architecture_prose_k52a": "current/test/gate_architecture_policy.py",
                "architecture_missing_k52a_row": "current/test/gate_architecture_policy.py",
                "docs_k54": "current/test/docs_policy.py",
                "findings_k54": "current/test/findings_policy.py",
                "gate_cost_k54": "current/test/gate_cost_policy.py",
                "historical_k54": "current/test/historical_evidence_policy.py",
                "compiler_benchmark_k54": "current/test/compiler_benchmark_policy.py",
                "multi_compile_k54": "current/test/multi_compile_policy.py",
                "root_k54": "tools/root_hygiene.py",
                "current_tier_k54": "current/test/current_tier_policy.py",
                "gate_architecture_k54": "current/test/gate_architecture_policy.py",
                "architecture_b_vector_fill": "current/test/gate_architecture_policy.py",
                "architecture_layer1_k54": "current/test/gate_architecture_policy.py",
                "architecture_ledger_k53a": "current/test/gate_architecture_policy.py",
                "architecture_ledger_other_k53a": "current/test/gate_architecture_policy.py",
                "architecture_missing_k53a_row": "current/test/gate_architecture_policy.py",
                "check_step_retired_k53a": "current/test/gate_architecture_policy.py",
                "layout_policy_missing_field": "current/test/layout_policy.py",
                "layout_policy_missing_evidence": "current/test/layout_policy.py",
                "layout_policy_waiver": "current/test/layout_policy.py",
                "layout_policy_timing_threshold": "current/test/layout_policy.py",
                "layout_policy_missing_strict": "current/test/layout_policy.py",
                "immediate_parent_missing_layout_method": "current/test/compiler_benchmark_policy.py",
                "immediate_parent_invalid_layout_shift": "current/test/compiler_benchmark_policy.py",
                "check_step_retired_k52a": "current/test/gate_architecture_policy.py",
                "manifest": "current/test/frozen_history_audit.py",
                "manifest_generator": "current/test/build_frozen_history_manifest.py",
            }[name]
            run([sys.executable, "-B", str(tmp / policy), "--root", str(tmp)], tmp, expect_text=expect, label=f"fault {name}", expect_rc=1)
            count += 1
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    return count


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    try:
        inv = positive(root)
        fault = faults(root)
        print(
            "CONSOLIDATED POLICY SUITE OK: "
            f"invariants={inv} faults={fault} "
            f"positive_checks={inv} fault_sets={fault} no_historical_reruns=yes"
        )
    except SuiteError as exc:
        print(f"CONSOLIDATED POLICY SUITE FAIL: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
