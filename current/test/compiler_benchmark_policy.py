#!/usr/bin/env python3
"""Static compiler benchmark record policy checker for the talma_k54 tier.

Checks the benchmark runner presence, executable bit, and bash syntax; the
benchmark README protocol tokens; the unchanged baseline RESULTS record whose
seed/source provenance is verified against retained tiers/talma_k1 baseline
files (not mutable current/); the current parent k8 and child k9 seed facts;
the k9 changed compiler source allowlist and unchanged compiler sources against
retained tiers/talma_k8; current/COMPILER_BENCHMARK.md parent seed, child
seed/source facts, self-compile and six scaling delta rows, 10% margin, and no
numeric timing threshold; and the talma_k53 immediate-parent compiler benchmark
policy in copy-identity mode (this tier) or numeric mode (future
compiler-changing tiers) across current/COMPILER_BENCHMARK_PARENT.md and
current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md.
"""

import argparse
import ast
import hashlib
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

RUN_REQUIRED_TOKENS = (
    "--seed", "--src", "--lib", "--out", "--parent-seed", "--check",
    "time.perf_counter", "RLIMIT_AS", "RLIMIT_CPU", "LD_PRELOAD",
    "ru_maxrss", "cmp", "250", "500", "1000",
    "signal.setitimer", "SIGALRM", "subprocess.Popen", "proc.wait()",
    "proc.communicate()", "TIME_CAP = 60",
    "/proc/loadavg", "scaling_cur_freq", "/proc/cpuinfo",
    "host_loadavg", "cpu_frequency_mhz", "| host loadavg |",
    "| cpu frequency |",
)

README_REQUIRED_TOKENS = (
    "# Compiler-performance baseline",
    "benchmarks/compiler/run.sh",
    "benchmarks/compiler/RESULTS.md",
    "current/frozen.clif",
    "current/src/compiler.talma",
    "current/lib",
    "--seed", "--src", "--lib", "--out", "--parent-seed", "--check",
    "5% CPU", "ulimit -v 4000000", "RLIMIT_AS", "60 s", "talma_assembler",
    "cc", "python3 time.perf_counter", "blocking `Popen` wait",
    "no timeout polling", "SIGALRM", "N=9", "warm-up", "min", "median",
    "max", "population variance", "ru_maxrss", "os.fork", "os.wait4",
    "LD_PRELOAD", "malloc", "free", "live", "requested bytes", "cmp",
    "250", "500", "1000", "K=10", "K=20", "K=40", "per=25", "25 definitions",
    "byte-identical", "same host and session", "above 10%",
    "Pre-stated regression margin", "No timing threshold is a pass/fail rule",
    "no CI job asserts a wall-clock value", "performs no timing",
    "no compiler source", "no loader pass", "no performance claim",
    "not a phase-2 tool benchmark", "copy identity 20/20", "seed delta 0",
    "process start", "cannot separate read, load, parse",
    "no phase attribution", "cannot attribute allocation sites", "overreads",
    "reference-count imbalance", "determinism and self-reproduction only",
    "not runtime correctness", "Three sizes per shape",
    "not an isolated loader bound", "host loadavg", "cpu frequency",
    "/proc/loadavg", "scaling_cur_freq", "/proc/cpuinfo",
)

RESULTS_SECTIONS = (
    "## Summary", "## Conditions", "## Self-compile", "## Scaling: single-file",
    "## Scaling: modules", "## Output equality", "## Parent-versus-child delta",
    "## Instrument limits",
)

RESULTS_REQUIRED_TOKENS = (
    "| host |", "| kernel |", "| cpu |", "| cores |", "| distro |",
    "| python |", "| compiler toolchain |", "| assembler |", "| seed path |",
    "| seed size |", "| seed sha256 |", "| source path |", "| source sha256 |",
    "| caps |", "| best-of | N=9 |", "| warm-up | 1 |",
    "| timing instrument |", "| quiet check |", "| empty-process floor |",
    "| peak RSS instrument |", "| allocation instrument |", "4 GB vmem",
    "60 s per process", "time.perf_counter", "min (s)", "median (s)",
    "max (s)", "variance (s^2)", "population variance", "clif bytes",
    "clif sha256", "seed equality", "equal (`cmp` exit 0)", "Peak RSS",
    "ru_maxrss", "malloc count", "free count", "live count",
    "requested bytes", "malloc=", "total definitions", "step median ratio",
    "Step median ratios:", "byte-for-byte", "byte-identical",
    "do not verify runtime correctness", "Parent-versus-child delta",
    "--parent-seed", "same host and session", "10%", "0 (derived)",
    "Instrument limits", "Timing includes process start",
    "cannot separate read, load, parse, typecheck, or emit",
    "user from system time",
    "Peak RSS includes the loader and runtime and has no phase attribution",
    "interposer sees libc",
    "cannot attribute allocation sites, see overreads, or detect reference-count imbalance",
    "determinism and self-reproduction only, not runtime correctness",
    "Three sizes per shape support an observation of scaling, not an isolated loader bound",
    "no timing pass/fail threshold",
)

CURRENT_RECORD_SECTIONS = RESULTS_SECTIONS

CURRENT_RECORD_REQUIRED_TOKENS = (
    "# Compiler-performance baseline",
    "| host |", "| kernel |", "| cpu |", "| cores |", "| distro |",
    "| python |", "| compiler toolchain |", "| assembler |", "| seed path |",
    "| seed size |", "| seed sha256 |", "| source path |", "| source sha256 |",
    "| caps |", "| best-of | N=9 |", "| warm-up | 1 |",
    "| timing instrument |", "| quiet check |", "| host loadavg |",
    "| cpu frequency |", "| empty-process floor |",
    "| peak RSS instrument |", "| allocation instrument |", "| parent seed |",
    "tiers/talma_k14/frozen.clif", "1338739",
    "032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337",
    "4 GB vmem", "60 s per process", "time.perf_counter", "min (s)",
    "median (s)", "max (s)", "variance (s^2)", "population variance",
    "clif bytes", "clif sha256", "seed equality", "equal (`cmp` exit 0)",
    "Peak RSS", "ru_maxrss", "malloc count", "free count", "live count",
    "requested bytes", "malloc=", "total definitions", "step median ratio",
    "Step median ratios:", "byte-for-byte", "byte-identical",
    "do not verify runtime correctness", "Parent-versus-child delta",
    "same host and session", "10%", "Instrument limits",
    "no timing pass/fail threshold", "no performance claim",
    "child minus parent", "relative",
    "| record | `current/COMPILER_BENCHMARK.md` |",
    "| self-compile median wall time (s) |",
    "| self-compile peak RSS (KiB) |",
    "| self-compile malloc |", "| self-compile free |",
    "| self-compile live |", "| self-compile requested_bytes |",
    "| single M=250 median (s) |", "| single M=500 median (s) |",
    "| single M=1000 median (s) |",
    "| modules K=10 per=25 median (s) |",
    "| modules K=20 per=25 median (s) |",
    "| modules K=40 per=25 median (s) |",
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
CHANGED_SOURCES = {
    "lib/cmp/base.talma": "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54",
    "lib/cmp/loader.talma": "711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc",
    "src/compiler.talma": "9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f",
    "lib/cmp/types.talma": "1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16",
    "lib/cmp/rc.talma": "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
    "lib/cmp/borrow.talma": "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77",
    "lib/cmp/reuse.talma": "4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56",
    "lib/cmp/emit.talma": "bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991",
}
PARENT_SEED_SIZE = 1338739
PARENT_SEED_SHA = "032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337"
CURRENT_SEED_SIZE = 1535983
CURRENT_SEED_SHA = "e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641"

FIXTURE_ROWS = (
    "| single M=250 | 250 |", "| single M=500 | 500 |",
    "| single M=1000 | 1000 |",
    "| modules K=10 per=25 | 10 | 25 | 250 |",
    "| modules K=20 per=25 | 20 | 25 | 500 |",
    "| modules K=40 per=25 | 40 | 25 | 1000 |",
)

THRESHOLD_PATTERNS = (
    re.compile(
        r"(?i)\b(?:must|required|threshold|limit)\b[^\n]{0,40}\b\d+(?:\.\d+)?\s*(?:s|ms|seconds|%)\b"
    ),
    re.compile(r"(?i)\b(?:pass|fail)\s+(?:if|when)\b"),
    re.compile(r"(?i)\b(?:timing|wall-clock)\s+(?:threshold|pass/fail)\s*(?:is|:)\s*\d"),
)

EXPECTED_PARENT_TIER = "talma_k53"
EXPECTED_PARENT_FILE_COUNT = 95
EXPECTED_CURRENT_FILE_COUNT = 95
PARENT_RECORD_REL = "current/COMPILER_BENCHMARK_PARENT.md"
PARENT_EVIDENCE_REL = "current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md"
NUMERIC_DELTA_LABELS = (
    "self-compile median wall time (s)",
    "self-compile peak RSS (KiB)",
    "self-compile malloc",
    "self-compile free",
    "self-compile live",
    "self-compile requested_bytes",
    "single M=250 median (s)",
    "single M=500 median (s)",
    "single M=1000 median (s)",
    "modules K=10 per=25 median (s)",
    "modules K=20 per=25 median (s)",
    "modules K=40 per=25 median (s)",
)
SCALING_DELTA_LABELS = (
    "single M=250 median (s)",
    "single M=500 median (s)",
    "single M=1000 median (s)",
    "modules K=10 per=25 median (s)",
    "modules K=20 per=25 median (s)",
    "modules K=40 per=25 median (s)",
)


class ImmediateParentError(Exception):
    pass


def ip_fail(message):
    raise ImmediateParentError(message)


def parse_key_values(text):
    values = {}
    for line in text.splitlines():
        match = re.match(r"^([A-Za-z0-9_]+)=(.*)$", line.strip())
        if match:
            values[match.group(1)] = match.group(2).strip()
    return values


def require_kv(label, values, key, expected):
    if key not in values:
        ip_fail(f"{label} missing required token: {key}={expected}")
    if values[key] != expected:
        ip_fail(f"{label} {key} differs: {values[key]!r} expected {expected!r}")


def require_numeric_field(label, values, key):
    if key not in values or not re.fullmatch(
            r"-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?", values[key]):
        ip_fail(f"{label} missing or non-numeric field: {key}")
    return float(values[key])


def require_nonempty_field(label, values, key):
    if key not in values or not values[key]:
        ip_fail(f"{label} missing non-empty field: {key}")
    return values[key]


def parse_delta_rows(record_text):
    delta_section = record_text.split("## Parent-versus-child delta\n", 1)
    if len(delta_section) != 2:
        ip_fail("immediate-parent parent record missing Parent-versus-child delta section")
    delta_text = delta_section[1].split("## Instrument limits\n", 1)[0]
    rows = {}
    for line in delta_text.splitlines():
        match = re.match(
            r"^\| (.+?) \| ([0-9]+(?:\.[0-9]+)?) \| ([0-9]+(?:\.[0-9]+)?) \| "
            r"(-?[0-9]+(?:\.[0-9]+)?) \| ([+-][0-9]+\.[0-9]+)% \|$",
            line,
        )
        if match:
            rows[match.group(1)] = (
                float(match.group(2)),
                float(match.group(3)),
                float(match.group(5)),
            )
    return rows


def validate_numeric_parent_record(record_text, expected_parent_tier,
                                   parent_seed_size, parent_seed_sha,
                                   child_seed_size, child_seed_sha,
                                   child_src_sha):
    for section in CURRENT_RECORD_SECTIONS:
        count = record_text.count(section + "\n")
        if count != 1:
            ip_fail(
                "immediate-parent parent record section "
                f"{section} count is {count} expected 1"
            )
    record_rows = [
        line.strip() for line in record_text.splitlines()
        if line.startswith("| record |")
    ]
    if record_rows != ["| record | `current/COMPILER_BENCHMARK_PARENT.md` |"]:
        ip_fail(
            "immediate-parent parent record path differs from "
            f"current/COMPILER_BENCHMARK_PARENT.md: {record_rows!r}"
        )
    if "immediate_parent_delta=0 (derived by copy identity)" in record_text:
        ip_fail("numeric mode parent record carries copy-identity derivation")
    required = (
        f"tiers/{expected_parent_tier}/frozen.clif",
        str(parent_seed_size),
        parent_seed_sha,
        "current/frozen.clif",
        str(child_seed_size),
        child_seed_sha,
        "current/src/compiler.talma",
        child_src_sha,
        "current/lib",
        "same host and session",
        "10%",
        "no timing pass/fail threshold",
        "Parent-versus-child delta",
        "Instrument limits",
    )
    for token in required:
        if token not in record_text:
            ip_fail(f"immediate-parent parent record missing required token: {token}")
    for row in FIXTURE_ROWS:
        if row not in record_text:
            ip_fail(f"immediate-parent parent record missing scaling fixture row: {row}")
    rows = parse_delta_rows(record_text)
    for label in NUMERIC_DELTA_LABELS:
        if label not in rows:
            ip_fail(f"immediate-parent parent record delta row missing or unparsed: {label}")
    parent_median, child_median, _ = rows["self-compile median wall time (s)"]
    if child_median >= parent_median:
        ip_fail(
            "immediate-parent parent record child self-compile median is not below parent: "
            f"parent={parent_median} child={child_median}"
        )
    for label in NUMERIC_DELTA_LABELS:
        if label in ("self-compile median wall time (s)", "self-compile free"):
            continue
        _pval, _cval, rel = rows[label]
        if rel > 10.0:
            if label in SCALING_DELTA_LABELS:
                ip_fail(
                    f"immediate-parent parent record scaling row {label} relative "
                    f"increase {rel:+.2f}% exceeds the 10% margin"
                )
            ip_fail(
                f"immediate-parent parent record non-free metric {label} relative "
                f"increase {rel:+.2f}% exceeds the 10% margin"
            )
    for pattern in THRESHOLD_PATTERNS:
        if pattern.search(record_text):
            ip_fail("immediate-parent parent record carries a numeric timing threshold")


def validate_numeric_evidence_record(evidence_text, expected_parent_tier,
                                     parent_seed_size, parent_seed_sha,
                                     child_seed_size, child_seed_sha):
    values = parse_key_values(evidence_text)
    require_kv("immediate-parent evidence", values, "record_mode", "numeric")
    for key, expected in (
        ("immediate_parent_tier", expected_parent_tier),
        ("parent_seed_path", f"tiers/{expected_parent_tier}/frozen.clif"),
        ("child_seed_path", "current/frozen.clif"),
        ("parent_seed_size", str(parent_seed_size)),
        ("parent_seed_sha256", parent_seed_sha),
        ("child_seed_size", str(child_seed_size)),
        ("child_seed_sha256", child_seed_sha),
        (
            "parent_record_command",
            "bash benchmarks/compiler/run.sh "
            f"--parent-seed tiers/{expected_parent_tier}/frozen.clif "
            "--out current/COMPILER_BENCHMARK_PARENT.md --lib current/lib",
        ),
        ("unmodified_runner", "yes"),
        ("all_runs_reported", "yes"),
        ("same_session", "yes"),
        ("quiet_host", "yes"),
        ("sub_noise_or_positive_is_stop", "yes"),
        ("no_timing_threshold", "yes"),
        ("no_ci_timing_assertion", "yes"),
    ):
        require_kv("immediate-parent evidence", values, key, expected)
    require_nonempty_field("immediate-parent evidence", values, "run_order")
    for token in (
        "benchmarks/compiler/run.sh", "--parent-seed", "--out", "--lib",
        "same-session", "quiet-host", "all runs reported including failures",
        "## Repeated runs", "## Interleaved pairs",
        "## Variance and layout note",
    ):
        if token not in evidence_text:
            ip_fail(f"immediate-parent evidence missing required token: {token}")

    runs_part = evidence_text.split("## Repeated runs", 1)
    if len(runs_part) != 2:
        ip_fail("immediate-parent evidence missing Repeated runs section")
    runs_body = runs_part[1].split("## Interleaved pairs", 1)[0]
    run_rows = []
    for line in runs_body.splitlines():
        match = re.match(
            r"^\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*"
            r"([0-9]+(?:\.[0-9]+)?)\s*\|\s*([0-9]+(?:\.[0-9]+)?)\s*\|\s*"
            r"(yes|no)\s*\|\s*([0-9]+(?:\.[0-9]+)?)\s*\|\s*"
            r"([0-9]+(?:\.[0-9]+)?)\s*\|\s*(pass|fail)\s*\|$",
            line.strip(),
        )
        if match:
            run_rows.append(match.groups())
    if len(run_rows) < 3:
        ip_fail(
            "immediate-parent evidence has fewer than 3 repeated runs: "
            f"{len(run_rows)}"
        )
    for row in run_rows:
        run_no, order, conditions, pval, cval, below, non_free, scaling, result = row
        p = float(pval)
        c = float(cval)
        if c >= p or below != "yes":
            ip_fail(
                "immediate-parent evidence repeat run child median is not below parent: "
                f"run={run_no} parent={p} child={c} child_below_parent={below}"
            )
        if float(non_free) > 10.0:
            ip_fail(
                "immediate-parent evidence repeat run non-free margin exceeds 10%: "
                f"run={run_no} margin={non_free}"
            )
        if float(scaling) > 10.0:
            ip_fail(
                "immediate-parent evidence repeat run scaling margin exceeds 10%: "
                f"run={run_no} margin={scaling}"
            )
        if result != "pass":
            ip_fail(
                "immediate-parent evidence reports a failed repeat run: "
                f"run={run_no} result={result}"
            )
        if not conditions.strip():
            ip_fail(f"immediate-parent evidence repeat run missing conditions: run={run_no}")

    inter_part = evidence_text.split("## Interleaved pairs", 1)
    if len(inter_part) != 2:
        ip_fail("immediate-parent evidence missing Interleaved pairs section")
    inter_body = inter_part[1].split("## Variance and layout note", 1)[0]
    inter = parse_key_values(inter_body)
    if "pairs" not in inter or not re.fullmatch(r"[0-9]+", inter["pairs"]):
        ip_fail("immediate-parent evidence missing or non-numeric pairs field")
    pairs = int(inter["pairs"])
    if pairs < 21:
        ip_fail(f"immediate-parent evidence has fewer than 21 interleaved pairs: {pairs}")
    require_kv("immediate-parent interleaved pairs", inter, "alternating_order", "parent-child")
    require_kv("immediate-parent interleaved pairs", inter, "negative_median_pair_delta", "yes")
    require_kv("immediate-parent interleaved pairs", inter, "child_median_below_parent", "yes")
    p_median = require_numeric_field("immediate-parent interleaved pairs", inter, "parent_median_s")
    c_median = require_numeric_field("immediate-parent interleaved pairs", inter, "child_median_s")
    p_mean = require_numeric_field("immediate-parent interleaved pairs", inter, "parent_mean_s")
    c_mean = require_numeric_field("immediate-parent interleaved pairs", inter, "child_mean_s")
    p_var = require_numeric_field("immediate-parent interleaved pairs", inter, "parent_variance_s2")
    c_var = require_numeric_field("immediate-parent interleaved pairs", inter, "child_variance_s2")
    require_numeric_field("immediate-parent interleaved pairs", inter, "parent_interval_s")
    require_numeric_field("immediate-parent interleaved pairs", inter, "child_interval_s")
    delta = require_numeric_field("immediate-parent interleaved pairs", inter, "median_pair_delta_s")
    require_nonempty_field("immediate-parent interleaved pairs", inter, "conditions")
    if c_median >= p_median:
        ip_fail(
            "immediate-parent evidence interleaved median child is not below parent: "
            f"parent={p_median} child={c_median}"
        )
    if delta >= 0:
        ip_fail(
            "immediate-parent evidence interleaved median pair delta is not negative: "
            f"delta={delta}"
        )
    if p_var < 0 or c_var < 0:
        ip_fail("immediate-parent evidence interleaved variance is negative")
    if p_mean <= 0 or c_mean <= 0:
        ip_fail("immediate-parent evidence interleaved mean is not positive")

    layout_part = evidence_text.split("## Variance and layout note", 1)
    if len(layout_part) != 2:
        ip_fail("immediate-parent evidence missing variance/layout note")
    layout_body = layout_part[1]
    layout = parse_key_values(layout_body)
    for key in (
        "seed_size_delta_bytes", "compiler_text_size_delta_bytes",
        "layout_address_shift_bytes", "layout_variants",
        "layout_wall_spread_percent", "layout_cycles_spread_percent",
        "layout_seed_delta_bytes", "layout_text_delta_bytes",
    ):
        require_numeric_field("immediate-parent variance/layout note", layout, key)
    require_kv(
        "immediate-parent variance/layout note", layout, "layout_method",
        "padding-function insertion",
    )
    for key in (
        "layout_output_equality", "layout_instructions_note",
        "layout_sensitivity", "layout_instrument_limits", "instrument_limits",
    ):
        require_nonempty_field("immediate-parent variance/layout note", layout, key)
    if float(layout["layout_address_shift_bytes"]) < 64.0:
        ip_fail(
            "immediate-parent variance/layout note layout_address_shift_bytes is below 64: "
            f"{layout['layout_address_shift_bytes']}"
        )
    if float(layout["layout_variants"]) < 5.0:
        ip_fail(
            "immediate-parent variance/layout note layout_variants is fewer than 5: "
            f"{layout['layout_variants']}"
        )
    for token in (
        "layout sensitivity", "instrument limits", "variance",
        "padding-function insertion", "byte-identical",
    ):
        if token not in layout_body:
            ip_fail(f"immediate-parent variance/layout note missing token: {token}")


def validate_immediate_parent_records(*, record_text, evidence_text,
                                     expected_parent_tier, parent_seed_size,
                                     parent_seed_sha, child_seed_size,
                                     child_seed_sha, child_src_sha,
                                     copy_identical, k14_record_identical):
    evidence_values = parse_key_values(evidence_text)
    mode = evidence_values.get("record_mode")
    if mode not in ("copy-identity", "numeric"):
        ip_fail(
            "immediate-parent evidence record_mode is "
            f"{mode!r} expected copy-identity or numeric"
        )
    record_values = parse_key_values(record_text)
    if mode == "copy-identity":
        if not copy_identical:
            ip_fail(
                "copy-identity mode claimed when compiler source or seed differs "
                f"from tiers/{expected_parent_tier}/"
            )
        if not k14_record_identical:
            ip_fail(
                "current/COMPILER_BENCHMARK.md is not byte-identical to "
                f"tiers/{expected_parent_tier}/COMPILER_BENCHMARK.md"
            )
        required = (
            ("record_mode", "copy-identity"),
            ("immediate_parent_tier", expected_parent_tier),
            ("parent_seed_path", f"tiers/{expected_parent_tier}/frozen.clif"),
            ("child_seed_path", "current/frozen.clif"),
            ("parent_seed_size", str(parent_seed_size)),
            ("parent_seed_sha256", parent_seed_sha),
            ("child_seed_size", str(child_seed_size)),
            ("child_seed_sha256", child_seed_sha),
            ("compiler_sources_identical", "19/19"),
            ("changed_compiler_sources", "0"),
            ("immediate_parent_delta", "0 (derived by copy identity)"),
            ("no_timing_run_required", "yes"),
            ("k14_record_byte_identical", "yes"),
            ("no_compiler_source_or_seed_change", "yes"),
        )
        for label, values in (
            ("immediate-parent parent record", record_values),
            ("immediate-parent evidence", evidence_values),
        ):
            for key, expected in required:
                require_kv(label, values, key, expected)
        for token in (
            "benchmarks/compiler/run.sh", "--parent-seed", "--out", "--lib",
            "strict child self-compile median below parent",
        ):
            if token not in record_text:
                ip_fail(f"immediate-parent parent record missing required token: {token}")
        for token in (
            "compiler_benchmark_parent_byte_identical=yes",
            "no_timing_threshold=yes",
            "no_ci_timing_assertion=yes",
            "repeated_runs_minimum=3",
            "interleaved_pairs_minimum=21",
        ):
            if token not in evidence_text:
                ip_fail(f"immediate-parent evidence missing required token: {token}")
        return
    if copy_identical:
        ip_fail(
            "numeric mode claimed when compiler sources and seed are byte-identical "
            f"to tiers/{expected_parent_tier}/; copy-identity mode required"
        )
    if record_values.get("record_mode") not in (None, "numeric"):
        ip_fail(
            "immediate-parent parent record record_mode differs from numeric: "
            f"{record_values.get('record_mode')!r}"
        )
    validate_numeric_parent_record(
        record_text, expected_parent_tier, parent_seed_size, parent_seed_sha,
        child_seed_size, child_seed_sha, child_src_sha,
    )
    validate_numeric_evidence_record(
        evidence_text, expected_parent_tier, parent_seed_size, parent_seed_sha,
        child_seed_size, child_seed_sha,
    )


def check_immediate_parent(root):
    parent = root / "tiers" / EXPECTED_PARENT_TIER
    if not parent.is_dir():
        ip_fail(f"missing retained immediate-parent tier: tiers/{EXPECTED_PARENT_TIER}")
    parent_files = sorted(p for p in parent.rglob("*") if p.is_file())
    if len(parent_files) != EXPECTED_PARENT_FILE_COUNT:
        ip_fail(
            f"immediate-parent tier tiers/{EXPECTED_PARENT_TIER} file count is "
            f"{len(parent_files)} expected {EXPECTED_PARENT_FILE_COUNT}"
        )
    record_path = root / PARENT_RECORD_REL
    evidence_path = root / PARENT_EVIDENCE_REL
    if not record_path.is_file():
        ip_fail(f"missing immediate-parent record: {PARENT_RECORD_REL}")
    if not evidence_path.is_file():
        ip_fail(f"missing immediate-parent evidence record: {PARENT_EVIDENCE_REL}")
    try:
        record_text = record_path.read_text(encoding="utf-8")
        evidence_text = evidence_path.read_text(encoding="utf-8")
    except OSError as exc:
        ip_fail(f"cannot read immediate-parent record: {exc}")
    compiler_rels = ["src/compiler.talma"] + sorted(
        f"lib/cmp/{p.name}"
        for p in (root / "current" / "lib" / "cmp").glob("*.talma")
    )
    if len(compiler_rels) != 19:
        ip_fail(f"immediate-parent compiler source count is {len(compiler_rels)} expected 19")
    identical = 0
    changed = 0
    for rel in compiler_rels:
        cur = root / "current" / rel
        par = parent / rel
        try:
            if cur.read_bytes() == par.read_bytes():
                identical += 1
            else:
                changed += 1
        except OSError as exc:
            ip_fail(f"cannot compare immediate-parent compiler source {rel}: {exc}")
    try:
        cur_seed = (root / "current" / "frozen.clif").read_bytes()
        par_seed = (parent / "frozen.clif").read_bytes()
        cur_src = (root / "current" / "src" / "compiler.talma").read_bytes()
        cur_record = (root / "current" / "COMPILER_BENCHMARK.md").read_bytes()
        par_record = (parent / "COMPILER_BENCHMARK.md").read_bytes()
    except OSError as exc:
        ip_fail(f"cannot read immediate-parent identity files: {exc}")
    copy_identical = identical == 19 and changed == 0 and cur_seed == par_seed
    validate_immediate_parent_records(
        record_text=record_text,
        evidence_text=evidence_text,
        expected_parent_tier=EXPECTED_PARENT_TIER,
        parent_seed_size=len(par_seed),
        parent_seed_sha=hashlib.sha256(par_seed).hexdigest(),
        child_seed_size=len(cur_seed),
        child_seed_sha=hashlib.sha256(cur_seed).hexdigest(),
        child_src_sha=hashlib.sha256(cur_src).hexdigest(),
        copy_identical=copy_identical,
        k14_record_identical=cur_record == par_record,
    )
    return {
        "mode": parse_key_values(evidence_text)["record_mode"],
        "identical": identical,
        "changed": changed,
    }


def fail(message):
    print(f"COMPILER BENCHMARK POLICY FAIL: {message}")
    sys.exit(1)


def read(root, rel):
    path = root / rel
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {rel}: {exc}")


def require_tokens(label, text, tokens):
    normalized = re.sub(r"\s+", " ", text)
    for token in tokens:
        wanted = re.sub(r"\s+", " ", token)
        if wanted not in normalized:
            fail(f"{label} missing required token: {token}")


def validate_host_condition_rows(record):
    lines = record.splitlines()
    load_rows = [line.strip() for line in lines if line.startswith("| host loadavg |")]
    if not load_rows:
        fail("missing host loadavg condition row")
    if len(load_rows) != 1:
        fail(f"host loadavg condition row count is {len(load_rows)} expected 1")
    cells = [cell.strip() for cell in load_rows[0].strip().strip("|").split("|")]
    if len(cells) != 2 or cells[0] != "host loadavg":
        fail(f"malformed host loadavg condition row: {load_rows[0]!r}")
    value = cells[1].strip()
    fields = value.split()
    if len(fields) != 5:
        fail(f"malformed host loadavg row: {value!r}")
    if not all(re.fullmatch(r"[0-9]+\.[0-9]+", field) for field in fields[:3]):
        fail(f"malformed host loadavg row: {value!r}")
    if not re.fullmatch(r"[0-9]+/[0-9]+", fields[3]):
        fail(f"malformed host loadavg row: {value!r}")
    if not re.fullmatch(r"[0-9]+", fields[4]):
        fail(f"malformed host loadavg row: {value!r}")
    freq_rows = [line.strip() for line in lines if line.startswith("| cpu frequency |")]
    if not freq_rows:
        fail("missing cpu frequency condition row")
    if len(freq_rows) != 1:
        fail(f"cpu frequency condition row count is {len(freq_rows)} expected 1")
    cells = [cell.strip() for cell in freq_rows[0].strip().strip("|").split("|")]
    if len(cells) != 2 or cells[0] != "cpu frequency":
        fail(f"malformed cpu frequency condition row: {freq_rows[0]!r}")
    value = cells[1].strip()
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?) MHz", value)
    if match is None:
        fail(f"malformed cpu frequency value: {value!r}")
    if float(match.group(1)) <= 0:
        fail(f"malformed cpu frequency value: {value!r}")
    return value


def extract_embedded_python(label, text):
    marker = "<<'PY'\n"
    start = text.find(marker)
    if start < 0:
        fail(f"{label} polling-timeout guard failed: missing embedded python heredoc")
    start += len(marker)
    end = text.find("\nPY\n", start)
    if end < 0:
        end = text.find("\nPY", start)
    if end < 0:
        fail(f"{label} polling-timeout guard failed: unterminated embedded python heredoc")
    return text[start:end]


def guard_polling_instrument(label, py_source):
    try:
        tree = ast.parse(py_source, filename=label)
    except SyntaxError as exc:
        fail(f"{label} polling-timeout guard failed: python parse error: {exc}")
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    for need in ("run_capped", "timed_once"):
        if need not in funcs:
            fail(f"{label} polling-timeout guard failed: missing function {need}")
    time_cap_ok = False
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "TIME_CAP":
                    if isinstance(node.value, ast.Constant) and node.value.value == 60:
                        time_cap_ok = True
    if not time_cap_ok:
        fail(f"{label} polling-timeout guard failed: TIME_CAP = 60 missing")

    def attr_name(call):
        f = call.func
        if isinstance(f, ast.Attribute):
            return f.attr
        if isinstance(f, ast.Name):
            return f.id
        return ""

    def full_name(call):
        try:
            return ast.unparse(call.func)
        except Exception:
            return attr_name(call)

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        fn = attr_name(node)
        name = full_name(node)
        kws = {kw.arg for kw in node.keywords if kw.arg}
        if name == "subprocess.run" and "timeout" in kws:
            fail(
                f"{label} polling-timeout guard failed: subprocess.run with timeout= "
                f"at line {node.lineno}"
            )
        if fn in ("wait", "communicate") and (node.args or kws):
            fail(
                f"{label} polling-timeout guard failed: {fn} with arguments "
                f"at line {node.lineno}"
            )
        if fn == "sleep":
            fail(
                f"{label} polling-timeout guard failed: sleep call at line {node.lineno}"
            )

    def calls_in(func_name):
        rows = []
        for node in ast.walk(funcs[func_name]):
            if isinstance(node, ast.Call):
                rows.append((attr_name(node), full_name(node)))
        return rows

    if "_alarm_handler" not in funcs:
        fail(f"{label} polling-timeout guard failed: missing _alarm_handler watchdog")
    handler_calls = calls_in("_alarm_handler")
    if "kill" not in {a for a, _ in handler_calls}:
        fail(f"{label} polling-timeout guard failed: watchdog missing kill")
    all_calls = [
        (attr_name(n), full_name(n))
        for n in ast.walk(tree)
        if isinstance(n, ast.Call)
    ]
    if "signal.signal" not in {f for _, f in all_calls}:
        fail(f"{label} polling-timeout guard failed: missing signal.signal handler registration")
    run_calls = calls_in("run_capped")
    timed_calls = calls_in("timed_once")
    run_attrs = {a for a, _ in run_calls}
    run_full = {f for _, f in run_calls}
    if "Popen" not in run_attrs:
        fail(f"{label} polling-timeout guard failed: run_capped missing Popen")
    if "signal.setitimer" not in run_full:
        fail(f"{label} polling-timeout guard failed: run_capped missing signal.setitimer watchdog")
    if not ({"wait", "communicate"} & run_attrs):
        fail(f"{label} polling-timeout guard failed: run_capped missing blocking wait")
    timed_attrs = {a for a, _ in timed_calls}
    timed_full = {f for _, f in timed_calls}
    if "run_capped" not in timed_attrs:
        fail(f"{label} polling-timeout guard failed: timed_once missing run_capped call")
    if "time.perf_counter" not in timed_full:
        fail(f"{label} polling-timeout guard failed: timed_once missing time.perf_counter")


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


def build_numeric_parent_text(parent_tier, parent_size, parent_sha,
                              child_size, child_sha, child_src_sha, *,
                              child_median=0.197631, parent_median=0.198000,
                              nonfree_rel=1.0, scaling_rel=1.0):
    def row(label, pval, cval, rel):
        return (
            f"| {label} | {pval:.6f} | {cval:.6f} | "
            f"{cval - pval:.6f} | {rel:+.2f}% |"
        )
    lines = [
        "# Compiler-performance baseline",
        "",
        "## Summary",
        "",
        "Measured on `test-host` with the compiler built from "
        f"`current/frozen.clif` ({child_size} bytes, sha256 `{child_sha}`) "
        f"compiling `current/src/compiler.talma` with `-I current/lib` "
        f"(source sha256 `{child_src_sha}`). No timing pass/fail threshold is asserted.",
        "",
        "## Conditions",
        "",
        f"| parent seed | `tiers/{parent_tier}/frozen.clif` |",
        f"| parent seed size | {parent_size} |",
        f"| parent seed sha256 | `{parent_sha}` |",
        f"| seed path | `current/frozen.clif` |",
        f"| seed size | {child_size} bytes |",
        f"| seed sha256 | `{child_sha}` |",
        "| source path | `current/src/compiler.talma` |",
        f"| source sha256 | `{child_src_sha}` |",
        "| lib path | `current/lib` |",
        "| record | `current/COMPILER_BENCHMARK_PARENT.md` |",
        "",
        "## Self-compile",
        "",
        "| workload | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | seed equality |",
        "|---|---:|---:|---:|---:|---:|---|---|",
        f"| self-compile | 0.190000 | {child_median:.6f} | 0.200000 | 1.000e-06 | 1 | `{child_sha}` | equal (`cmp` exit 0) |",
        "",
        "## Scaling: single-file",
        "",
        "| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |",
        "|---|---:|---:|---:|---:|---:|---:|---|---:|",
        "| single M=250 | 250 | 0.005000 | 0.005500 | 0.006000 | 1.0e-08 | 1 | `x` | base |",
        "| single M=500 | 500 | 0.011000 | 0.012000 | 0.013000 | 1.0e-08 | 1 | `x` | 2.18x |",
        "| single M=1000 | 1000 | 0.032000 | 0.034000 | 0.035000 | 1.0e-08 | 1 | `x` | 2.83x |",
        "",
        "## Scaling: modules",
        "",
        "| fixture | modules | per module | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | clif sha256 | step median ratio |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|",
        "| modules K=10 per=25 | 10 | 25 | 250 | 0.005000 | 0.005200 | 0.005500 | 1.0e-08 | 1 | `x` | base |",
        "| modules K=20 per=25 | 20 | 25 | 500 | 0.010000 | 0.010500 | 0.011000 | 1.0e-08 | 1 | `x` | 2.02x |",
        "| modules K=40 per=25 | 40 | 25 | 1000 | 0.024000 | 0.025500 | 0.026000 | 1.0e-08 | 1 | `x` | 2.43x |",
        "",
        "## Output equality",
        "",
        "Self-compile output equals the seed byte-for-byte and fixtures are byte-identical.",
        "",
        "## Parent-versus-child delta",
        "",
        f"Parent seed `tiers/{parent_tier}/frozen.clif` ({parent_size} bytes, sha256 "
        f"`{parent_sha}`) and child seed `current/frozen.clif` ({child_size} bytes, "
        f"sha256 `{child_sha}`) were built and measured on the same host and session. "
        "Delta is child minus parent; relative is delta divided by parent times 100%. "
        "The pre-stated regression margin is 10% and this record asserts no timing pass/fail threshold.",
        "",
        "| metric | parent | child | delta (child-parent) | relative |",
        "|---|---:|---:|---:|---:|",
        row("self-compile median wall time (s)", parent_median, child_median,
            (child_median - parent_median) / parent_median * 100.0),
    ]
    def metric_row(label, pval, rel):
        lines.append(row(label, float(pval), float(pval) * (1.0 + rel / 100.0), rel))
    metric_row("self-compile peak RSS (KiB)", 127872, nonfree_rel)
    metric_row("self-compile malloc", 2828227, nonfree_rel)
    lines.append(row("self-compile free", 55.0, 35881.0, 65138.18))
    metric_row("self-compile live", 2792346, nonfree_rel)
    metric_row("self-compile requested_bytes", 100658856, nonfree_rel)
    for label, pval in (
        ("single M=250 median (s)", 0.005538),
        ("single M=500 median (s)", 0.012295),
        ("single M=1000 median (s)", 0.034171),
        ("modules K=10 per=25 median (s)", 0.005187),
        ("modules K=20 per=25 median (s)", 0.010463),
        ("modules K=40 per=25 median (s)", 0.025582),
    ):
        metric_row(label, pval, scaling_rel)
    lines += [
        "",
        "## Instrument limits",
        "",
        "Timing includes process start; peak RSS includes the loader and runtime.",
        "",
    ]
    return "\n".join(lines)


def build_numeric_evidence_text(parent_tier, parent_size, parent_sha,
                                child_size, child_sha, *, repeats=3,
                                repeat_bad_child=False, pairs=21,
                                interleaved_bad=False, layout_missing=False):
    lines = [
        "# Compiler benchmark immediate-parent evidence",
        "",
        "record_mode=numeric",
        f"immediate_parent_tier={parent_tier}",
        f"parent_seed_path=tiers/{parent_tier}/frozen.clif",
        "child_seed_path=current/frozen.clif",
        f"parent_seed_size={parent_size}",
        f"parent_seed_sha256={parent_sha}",
        f"child_seed_size={child_size}",
        f"child_seed_sha256={child_sha}",
        "parent_record_command=bash benchmarks/compiler/run.sh "
        f"--parent-seed tiers/{parent_tier}/frozen.clif "
        "--out current/COMPILER_BENCHMARK_PARENT.md --lib current/lib",
        "unmodified_runner=yes",
        "all_runs_reported=yes",
        "same_session=yes",
        "quiet_host=yes",
        "run_order=blocking repeated runs followed by alternating interleaved pairs",
        "sub_noise_or_positive_is_stop=yes",
        "no_timing_threshold=yes",
        "no_ci_timing_assertion=yes",
        "",
        "same-session quiet-host runs; all runs reported including failures.",
        "",
        "## Repeated runs",
        "",
        "| run | order | conditions | parent_median_s | child_median_s | child_below_parent | max_non_free_margin_pct | max_scaling_margin_pct | result |",
        "|---|---:|---|---:|---:|---|---:|---:|---|",
    ]
    for idx in range(1, repeats + 1):
        p = 0.200000
        c = 0.199000
        below = "yes"
        result = "pass"
        if repeat_bad_child and idx == 2:
            c = 0.201000
            below = "no"
            result = "fail"
        lines.append(
            f"| {idx} | {idx} | quiet-host same-session | {p:.6f} | {c:.6f} | "
            f"{below} | 2.00 | 3.00 | {result} |"
        )
    lines += [
        "",
        "## Interleaved pairs",
        "",
        f"pairs={pairs}",
        "alternating_order=parent-child",
        "conditions=quiet-host same-session alternating parent/child",
        "parent_median_s=0.200000",
        "child_median_s=0.199000" if not interleaved_bad else "child_median_s=0.201000",
        "parent_mean_s=0.200100",
        "child_mean_s=0.199100",
        "parent_variance_s2=1.0e-07",
        "child_variance_s2=1.0e-07",
        "parent_interval_s=0.000500",
        "child_interval_s=0.000500",
        "median_pair_delta_s=-0.001000",
        "negative_median_pair_delta=yes",
        "child_median_below_parent=yes",
        "",
    ]
    if not layout_missing:
        lines += [
            "## Variance and layout note",
            "",
            "seed_size_delta_bytes=31772",
            "compiler_text_size_delta_bytes=0",
            "layout_method=padding-function insertion",
            "layout_address_shift_bytes=408",
            "layout_variants=6",
            "layout_output_equality=byte-identical",
            "layout_instructions_note=instructions:u constant within repeat spread",
            "layout_wall_spread_percent=4.03",
            "layout_cycles_spread_percent=6.24",
            "layout_seed_delta_bytes=31772",
            "layout_text_delta_bytes=0",
            "layout_sensitivity=layout sensitivity is recorded with seed and .text deltas",
            "layout_instrument_limits=time.perf_counter process lifecycle, one warm-up; variance is recorded and instrument limits exclude kernel time",
            "instrument_limits=time.perf_counter process lifecycle, one warm-up; variance is recorded and instrument limits exclude kernel time",
            "",
        ]
    else:
        lines += [
            "## Variance and layout note",
            "",
            "seed_size_delta_bytes=31772",
            "",
        ]
    return "\n".join(lines)


def self_test(root):
    faults = 0
    # Positive copy-identity arm on the committed tree.
    try:
        result = check_immediate_parent(root)
    except ImmediateParentError as exc:
        fail(f"self-test immediate_parent copy-identity positive failed: {exc}")
    if result["mode"] != "copy-identity" or result["identical"] != 19 or result["changed"] != 0:
        fail(f"self-test immediate_parent copy-identity result differs: {result}")
    faults += 1
    parent = root / "tiers" / EXPECTED_PARENT_TIER
    cur_seed = (root / "current" / "frozen.clif").read_bytes()
    par_seed = (parent / "frozen.clif").read_bytes()
    cur_src = (root / "current" / "src" / "compiler.talma").read_bytes()
    record_text = (root / PARENT_RECORD_REL).read_text(encoding="utf-8")
    evidence_text = (root / PARENT_EVIDENCE_REL).read_text(encoding="utf-8")
    parent_sha = hashlib.sha256(par_seed).hexdigest()
    child_sha = hashlib.sha256(cur_seed).hexdigest()
    child_src_sha = hashlib.sha256(cur_src).hexdigest()
    common = dict(
        expected_parent_tier=EXPECTED_PARENT_TIER,
        parent_seed_size=len(par_seed),
        parent_seed_sha=parent_sha,
        child_seed_size=len(cur_seed),
        child_seed_sha=child_sha,
        child_src_sha=child_src_sha,
    )

    def expect_ip(name, record, evidence, copy_identical, k14_identical, substring):
        nonlocal faults
        try:
            validate_immediate_parent_records(
                record_text=record, evidence_text=evidence, copy_identical=copy_identical,
                k14_record_identical=k14_identical, **common,
            )
        except ImmediateParentError as exc:
            if substring not in str(exc):
                fail(f"self-test immediate_parent {name} diagnostic differs: {exc}")
        else:
            fail(f"self-test immediate_parent {name} accepted mutated record")
        faults += 1

    expect_ip(
        "copy_identity_wrong_parent_tier", record_text,
        evidence_text.replace("immediate_parent_tier=talma_k53", "immediate_parent_tier=talma_k52"),
        True, True, "immediate_parent_tier differs",
    )
    expect_ip(
        "copy_identity_source_differs", record_text, evidence_text,
        False, True, "copy-identity mode claimed when compiler source or seed differs",
    )
    expect_ip(
        "copy_identity_k14_record_differs", record_text, evidence_text,
        True, False, "current/COMPILER_BENCHMARK.md is not byte-identical",
    )
    numeric_parent = build_numeric_parent_text(
        EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed),
        child_sha, child_src_sha,
    )
    numeric_evidence = build_numeric_evidence_text(
        EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed), child_sha,
    )
    try:
        validate_immediate_parent_records(
            record_text=numeric_parent, evidence_text=numeric_evidence,
            copy_identical=False, k14_record_identical=False, **common,
        )
    except ImmediateParentError as exc:
        fail(f"self-test immediate_parent numeric positive failed: {exc}")
    faults += 1
    expect_ip(
        "numeric_child_median_ge_parent",
        build_numeric_parent_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed),
            child_sha, child_src_sha, child_median=0.200000, parent_median=0.199000,
        ),
        numeric_evidence, False, False,
        "child self-compile median is not below parent",
    )
    expect_ip(
        "numeric_wrong_parent_tier", numeric_parent,
        numeric_evidence.replace("immediate_parent_tier=talma_k53", "immediate_parent_tier=talma_k52"),
        False, False, "immediate_parent_tier differs",
    )
    expect_ip(
        "numeric_nonfree_gt_10",
        build_numeric_parent_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed),
            child_sha, child_src_sha, nonfree_rel=11.0,
        ),
        numeric_evidence, False, False,
        "exceeds the 10% margin",
    )
    expect_ip(
        "numeric_scaling_gt_10",
        build_numeric_parent_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed),
            child_sha, child_src_sha, scaling_rel=11.0,
        ),
        numeric_evidence, False, False, "exceeds the 10% margin",
    )
    expect_ip(
        "numeric_fewer_than_3_repeats", numeric_parent,
        build_numeric_evidence_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed),
            child_sha, repeats=2,
        ),
        False, False, "fewer than 3 repeated runs",
    )
    expect_ip(
        "numeric_repeat_child_ge_parent", numeric_parent,
        build_numeric_evidence_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed),
            child_sha, repeat_bad_child=True,
        ),
        False, False, "repeat run child median is not below parent",
    )
    expect_ip(
        "numeric_fewer_than_21_pairs", numeric_parent,
        build_numeric_evidence_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed),
            child_sha, pairs=20,
        ),
        False, False, "fewer than 21 interleaved pairs",
    )
    expect_ip(
        "numeric_interleaved_median_ge_parent", numeric_parent,
        build_numeric_evidence_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed),
            child_sha, interleaved_bad=True,
        ),
        False, False, "interleaved median child is not below parent",
    )
    expect_ip(
        "numeric_missing_variance_layout_note", numeric_parent,
        build_numeric_evidence_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed),
            child_sha, layout_missing=True,
        ),
        False, False, "variance/layout note",
    )
    expect_ip(
        "numeric_missing_layout_method", numeric_parent,
        build_numeric_evidence_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed), child_sha,
        ).replace("layout_method=padding-function insertion", "layout_method=function-order permutation"),
        False, False, "layout_method",
    )
    expect_ip(
        "numeric_invalid_layout_address_shift", numeric_parent,
        build_numeric_evidence_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed), child_sha,
        ).replace("layout_address_shift_bytes=408", "layout_address_shift_bytes=abc"),
        False, False, "layout_address_shift_bytes",
    )
    expect_ip(
        "numeric_below_64_layout_address_shift", numeric_parent,
        build_numeric_evidence_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed), child_sha,
        ).replace("layout_address_shift_bytes=408", "layout_address_shift_bytes=32"),
        False, False, "below 64",
    )
    expect_ip(
        "numeric_invalid_layout_wall_spread", numeric_parent,
        build_numeric_evidence_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed), child_sha,
        ).replace("layout_wall_spread_percent=4.03", "layout_wall_spread_percent=abc"),
        False, False, "layout_wall_spread_percent",
    )
    expect_ip(
        "numeric_missing_layout_output_equality", numeric_parent,
        build_numeric_evidence_text(
            EXPECTED_PARENT_TIER, len(par_seed), parent_sha, len(cur_seed), child_sha,
        ).replace("layout_output_equality=byte-identical", "layout_output_equality="),
        False, False, "layout_output_equality",
    )
    # Missing evidence record arm in a temporary tree.
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-compbench-selftest-"))
    try:
        shutil.copytree(root / "current", tmp / "current", symlinks=True)
        (tmp / "tiers").symlink_to(root / "tiers")
        (tmp / PARENT_EVIDENCE_REL).unlink()
        try:
            check_immediate_parent(tmp)
        except ImmediateParentError as exc:
            if "missing immediate-parent evidence record" not in str(exc):
                fail(f"self-test immediate_parent missing_evidence_record diagnostic differs: {exc}")
        else:
            fail("self-test immediate_parent missing_evidence_record accepted missing evidence")
        faults += 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # Retained k14 strict-ordering arm through a mutated temporary tree.
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-compbench-k14-"))
    try:
        for entry in root.iterdir():
            if entry.name == ".git":
                continue
            if entry.name == "current":
                shutil.copytree(entry, tmp / "current", symlinks=True)
            else:
                (tmp / entry.name).symlink_to(entry)
        record_path = tmp / "current" / "COMPILER_BENCHMARK.md"
        text = record_path.read_text(encoding="utf-8")
        old = "| self-compile median wall time (s) | 0.217934 | 0.197631 | -0.020303 | -9.32% |"
        new = "| self-compile median wall time (s) | 0.217934 | 0.220000 | 0.002066 | +0.95% |"
        if old not in text:
            fail("self-test immediate_parent retained_k14_strict_ordering target row missing")
        record_path.write_text(text.replace(old, new, 1), encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "-B", __file__, "--root", str(tmp)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False,
        )
        output = proc.stdout + proc.stderr
        if proc.returncode == 0:
            fail("self-test immediate_parent retained_k14_strict_ordering accepted child >= parent")
        if "child self-compile median is not below the same-session parent" not in output:
            fail(
                "self-test immediate_parent retained_k14_strict_ordering diagnostic differs: "
                f"{output.strip()[:300]}"
            )
        faults += 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # K54 record token arm through a mutated temporary tree.
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-compbench-k54-"))
    try:
        for entry in root.iterdir():
            if entry.name == ".git":
                continue
            if entry.name in ("current", "docs"):
                shutil.copytree(entry, tmp / entry.name, symlinks=True)
            else:
                (tmp / entry.name).symlink_to(entry)
        progress_path = tmp / "docs" / "PERFORMANCE_PROGRESS.md"
        text = progress_path.read_text(encoding="utf-8")
        if "talma_k54" not in text:
            fail("self-test k54 token arm target missing")
        progress_path.write_text(text.replace("talma_k54", "talma_kX"), encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "-B", __file__, "--root", str(tmp)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False,
        )
        output = proc.stdout + proc.stderr
        if proc.returncode == 0:
            fail("self-test k54 token arm accepted missing k54 token")
        if "k54 compiler benchmark record missing token: talma_k54" not in output:
            fail(f"self-test k54 token arm diagnostic differs: {output.strip()[:300]}")
        faults += 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return faults


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    if args.self_test:
        faults = self_test(root)
        print(f"COMPILER BENCHMARK POLICY SELFTEST OK: faults={faults}")
        return

    runner = root / "benchmarks" / "compiler" / "run.sh"
    if not runner.is_file():
        fail("missing benchmarks/compiler/run.sh")
    if not (runner.stat().st_mode & 0o111):
        fail("benchmarks/compiler/run.sh is not executable")
    syntax = subprocess.run(
        ["bash", "-n", str(runner)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False,
    )
    if syntax.returncode != 0:
        fail(f"benchmarks/compiler/run.sh bash -n failed: {syntax.stderr.strip()}")
    run_text = read(root, "benchmarks/compiler/run.sh")
    require_tokens("benchmarks/compiler/run.sh", run_text, RUN_REQUIRED_TOKENS)
    guard_polling_instrument(
        "benchmarks/compiler/run.sh",
        extract_embedded_python("benchmarks/compiler/run.sh", run_text),
    )

    readme = read(root, "benchmarks/compiler/README.md")
    require_tokens("benchmarks/compiler/README.md", readme, README_REQUIRED_TOKENS)

    results = read(root, "benchmarks/compiler/RESULTS.md")
    for section in RESULTS_SECTIONS:
        count = results.count(section + "\n")
        if count != 1:
            fail(f"RESULTS section {section} count is {count} expected 1")
    require_tokens("benchmarks/compiler/RESULTS.md", results, RESULTS_REQUIRED_TOKENS)

    baseline_seed = root / "tiers" / "talma_k1" / "frozen.clif"
    baseline_src = root / "tiers" / "talma_k1" / "src" / "compiler.talma"
    try:
        baseline_seed_bytes = baseline_seed.read_bytes()
        baseline_src_bytes = baseline_src.read_bytes()
    except OSError as exc:
        fail(f"cannot read retained baseline files: {exc}")
    baseline_seed_sha = hashlib.sha256(baseline_seed_bytes).hexdigest()
    baseline_src_sha = hashlib.sha256(baseline_src_bytes).hexdigest()
    if baseline_seed_sha != "85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4":
        fail(f"retained baseline seed hash differs: {baseline_seed_sha}")
    if len(baseline_seed_bytes) != 1232448:
        fail(f"retained baseline seed size differs: {len(baseline_seed_bytes)}")
    if baseline_src_sha != "e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b":
        fail(f"retained baseline source hash differs: {baseline_src_sha}")
    for token in ("current/frozen.clif", str(len(baseline_seed_bytes)),
                  baseline_seed_sha):
        if token not in results:
            fail(f"RESULTS seed fact mismatch: missing {token}")
    for token in ("current/src/compiler.talma", baseline_src_sha):
        if token not in results:
            fail(f"RESULTS source fact mismatch: missing {token}")

    for row in FIXTURE_ROWS:
        if row not in results:
            fail(f"RESULTS missing fixture row: {row}")
    if "| self-compile |" not in results:
        fail("RESULTS missing self-compile table row")
    for pattern in THRESHOLD_PATTERNS:
        if pattern.search(results):
            fail("RESULTS carries a numeric timing threshold or wall-clock pass/fail rule")

    parent_seed = root / "tiers" / "talma_k14" / "frozen.clif"
    try:
        parent_seed_bytes = parent_seed.read_bytes()
    except OSError as exc:
        fail(f"cannot read parent seed: {exc}")
    parent_seed_sha = hashlib.sha256(parent_seed_bytes).hexdigest()
    if parent_seed_sha != PARENT_SEED_SHA:
        fail(f"retained parent k14 seed hash differs: {parent_seed_sha}")
    if len(parent_seed_bytes) != PARENT_SEED_SIZE:
        fail(f"retained parent k14 seed size differs: {len(parent_seed_bytes)}")

    try:
        current_seed_bytes = (root / "current" / "frozen.clif").read_bytes()
        current_src_bytes = (root / "current" / "src" / "compiler.talma").read_bytes()
    except OSError as exc:
        fail(f"cannot read current seed/source: {exc}")
    current_seed_sha = hashlib.sha256(current_seed_bytes).hexdigest()
    current_src_sha = hashlib.sha256(current_src_bytes).hexdigest()
    if current_seed_sha == baseline_seed_sha:
        fail("current/frozen.clif equals the retained baseline seed; new seed expected")
    if current_seed_sha == parent_seed_sha:
        fail("current/frozen.clif equals the retained parent k14 seed; new child seed expected")
    if len(current_seed_bytes) != CURRENT_SEED_SIZE or current_seed_sha != CURRENT_SEED_SHA:
        fail(f"current/frozen.clif differs from recorded k46 seed: size={len(current_seed_bytes)} sha256={current_seed_sha}")
    compiler_rels = ["src/compiler.talma"] + sorted(
        str(p.relative_to(root / "current"))
        for p in (root / "current" / "lib" / "cmp").glob("*.talma")
    )
    for rel in compiler_rels:
        cur_path = root / "current" / rel
        parent_path = root / "tiers" / "talma_k14" / rel
        try:
            cur_sha = hashlib.sha256(cur_path.read_bytes()).hexdigest()
            parent_sha = hashlib.sha256(parent_path.read_bytes()).hexdigest()
        except OSError as exc:
            fail(f"cannot read compiler source {rel}: {exc}")
        if rel in CHANGED_SOURCES:
            if cur_sha != CHANGED_SOURCES[rel]:
                fail(f"current/{rel} hash differs from recorded k20 change: {cur_sha}")
            if cur_sha == parent_sha:
                fail(f"current/{rel} unchanged from retained tiers/talma_k14")
        elif cur_sha != parent_sha:
            fail(f"unexpected changed compiler source {rel}: {cur_sha}")
    k23 = root / "tiers" / "talma_k23"
    k22 = root / "tiers" / "talma_k22"
    k24 = root / "tiers" / "talma_k24"
    for rel in compiler_rels + ["frozen.clif"]:
        k23_path = k23 / rel
        k22_path = k22 / rel
        try:
            if k23_path.read_bytes() != k22_path.read_bytes():
                fail(f"k23 source/seed identity differs from tiers/talma_k22/{rel}")
        except OSError as exc:
            fail(f"cannot compare historical k23 source/seed identity for {rel}: {exc}")
    k24_allowed = {
        "lib/cmp/types.talma",
        "src/compiler.talma",
    }
    k24_changed = set()
    for rel in compiler_rels:
        k24_path = k24 / rel
        k23_path = k23 / rel
        try:
            if k24_path.read_bytes() != k23_path.read_bytes():
                k24_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k24 source identity for {rel}: {exc}")
    if k24_changed != k24_allowed:
        fail(f"k24 source allowlist changed files: {sorted(k24_changed)}")
    k25_allowed = {
        "lib/cmp/borrow.talma",
        "lib/cmp/rc.talma",
    }
    k25 = root / "tiers" / "talma_k25"
    k25_changed = set()
    for rel in compiler_rels:
        k25_path = k25 / rel
        k24_path = k24 / rel
        try:
            if k25_path.read_bytes() != k24_path.read_bytes():
                k25_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k25 source identity for {rel}: {exc}")
    if k25_changed != k25_allowed:
        fail(f"k25 source allowlist changed files: {sorted(k25_changed)}")
    k26 = root / "tiers" / "talma_k26"
    k26_allowed = {"lib/cmp/borrow.talma"}
    k26_changed = set()
    for rel in compiler_rels:
        k26_path = k26 / rel
        k25_path = k25 / rel
        try:
            if k26_path.read_bytes() != k25_path.read_bytes():
                k26_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k26 source identity for {rel}: {exc}")
    if k26_changed != k26_allowed:
        fail(f"k26 source allowlist changed files: {sorted(k26_changed)}")
    k27 = root / "tiers" / "talma_k27"
    k27_allowed = {"lib/cmp/loader.talma"}
    k27_changed = set()
    for rel in compiler_rels:
        k27_path = k27 / rel
        k26_path = k26 / rel
        try:
            if k27_path.read_bytes() != k26_path.read_bytes():
                k27_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k27 source identity for {rel}: {exc}")
    if k27_changed != k27_allowed:
        fail(f"k27 source allowlist changed files: {sorted(k27_changed)}")
    k28 = root / "tiers" / "talma_k28"
    k28_allowed = {"lib/cmp/loader.talma"}
    k28_changed = set()
    for rel in compiler_rels:
        try:
            if (k28 / rel).read_bytes() != (k27 / rel).read_bytes():
                k28_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k28 source identity for {rel}: {exc}")
    if k28_changed != k28_allowed:
        fail(f"k28 source allowlist changed files: {sorted(k28_changed)}")
    if (k28 / "frozen.clif").read_bytes() == (k27 / "frozen.clif").read_bytes():
        fail("k28 frozen seed unchanged from k27 seed")
    if (root / "current" / "frozen.clif").read_bytes() == (k27 / "frozen.clif").read_bytes():
        fail("current/frozen.clif unchanged from k27 seed")
    k36 = root / "tiers" / "talma_k36"
    k37 = root / "tiers" / "talma_k37"
    k37_changed = set()
    for rel in compiler_rels:
        try:
            if (k37 / rel).read_bytes() != (k36 / rel).read_bytes():
                k37_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k37 source identity for {rel}: {exc}")
    if k37_changed != {"lib/cmp/loader.talma"}:
        fail(f"k37 source allowlist changed files: {sorted(k37_changed)}")
    if (k37 / "frozen.clif").read_bytes() == (k36 / "frozen.clif").read_bytes():
        fail("k37 frozen seed unchanged from k36 seed")
    k38 = root / "tiers" / "talma_k38"
    k38_changed = set()
    for rel in compiler_rels:
        try:
            if (k38 / rel).read_bytes() != (k37 / rel).read_bytes():
                k38_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k38 source identity for {rel}: {exc}")
    if k38_changed != {"lib/cmp/loader.talma"}:
        fail(f"k38 source allowlist changed files: {sorted(k38_changed)}")
    if (k38 / "frozen.clif").read_bytes() == (k37 / "frozen.clif").read_bytes():
        fail("k38 frozen seed unchanged from k37 seed")
    k39 = root / "tiers" / "talma_k39"
    k39_changed = set()
    for rel in compiler_rels:
        try:
            if (k39 / rel).read_bytes() != (k38 / rel).read_bytes():
                k39_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k39 source identity for {rel}: {exc}")
    if k39_changed:
        fail(f"k39 source changed files: {sorted(k39_changed)}")
    if (k39 / "frozen.clif").read_bytes() != (k38 / "frozen.clif").read_bytes():
        fail("k39 frozen seed differs from k38 seed")
    k40 = root / "tiers" / "talma_k40"
    k40_changed = set()
    for rel in compiler_rels:
        try:
            if (k40 / rel).read_bytes() != (k39 / rel).read_bytes():
                k40_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k40 source identity for {rel}: {exc}")
    if k40_changed != {"src/compiler.talma"}:
        fail(f"k40 source allowlist changed files: {sorted(k40_changed)}")
    if (k40 / "frozen.clif").read_bytes() == (k39 / "frozen.clif").read_bytes():
        fail("k40 frozen.clif unchanged from k39 seed")
    k41 = root / "tiers" / "talma_k41"
    k41_changed = set()
    for rel in compiler_rels:
        try:
            if (k41 / rel).read_bytes() != (k40 / rel).read_bytes():
                k41_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k41 source identity for {rel}: {exc}")
    if k41_changed != {"lib/cmp/loader.talma"}:
        fail(f"k41 source allowlist changed files: {sorted(k41_changed)}")
    if (k41 / "frozen.clif").read_bytes() == (k40 / "frozen.clif").read_bytes():
        fail("k41 frozen.clif unchanged from k40 seed")
    k42 = root / "tiers" / "talma_k42"
    k42_changed = set()
    for rel in compiler_rels:
        try:
            if (k42 / rel).read_bytes() != (k41 / rel).read_bytes():
                k42_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k42 source identity for {rel}: {exc}")
    if k42_changed != {"lib/cmp/loader.talma"}:
        fail(f"k42 source allowlist changed files: {sorted(k42_changed)}")
    if (k42 / "frozen.clif").read_bytes() == (k41 / "frozen.clif").read_bytes():
        fail("k42 frozen.clif unchanged from k41 seed")
    k43 = root / "tiers" / "talma_k43"
    k43_changed = set()
    for rel in compiler_rels:
        try:
            if (k43 / rel).read_bytes() != (k42 / rel).read_bytes():
                k43_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k43 source identity for {rel}: {exc}")
    if k43_changed != {"lib/cmp/loader.talma"}:
        fail(f"k43 source allowlist changed files: {sorted(k43_changed)}")
    if (k43 / "frozen.clif").read_bytes() == (k42 / "frozen.clif").read_bytes():
        fail("k43 frozen.clif unchanged from k42 seed")
    k44_changed = set()
    for rel in compiler_rels:
        try:
            if (root / "current" / rel).read_bytes() != (k43 / rel).read_bytes():
                k44_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k44 source identity for {rel}: {exc}")
    if k44_changed != {"lib/cmp/emit.talma"}:
        fail(f"k44 source allowlist changed files: {sorted(k44_changed)}")
    if (root / "current" / "frozen.clif").read_bytes() == (k43 / "frozen.clif").read_bytes():
        fail("current/frozen.clif unchanged from k43 seed")
    k45_parent = root / "tiers" / "talma_k44"
    k45_child = root / "tiers" / "talma_k45"
    k45_changed = set()
    for rel in compiler_rels:
        try:
            if (k45_child / rel).read_bytes() != (k45_parent / rel).read_bytes():
                k45_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k45 source identity for {rel}: {exc}")
    if k45_changed:
        fail(f"k45 source changed files: {sorted(k45_changed)}")
    try:
        if (k45_child / "frozen.clif").read_bytes() != (k45_parent / "frozen.clif").read_bytes():
            fail("k45 frozen seed differs from tiers/talma_k44/frozen.clif")
    except OSError as exc:
        fail(f"cannot compare k45 seed identity: {exc}")
    k45_record_frozen = k45_child / "COMPILER_BENCHMARK.md"
    k44_record_frozen = k45_parent / "COMPILER_BENCHMARK.md"
    try:
        if k45_record_frozen.read_bytes() != k44_record_frozen.read_bytes():
            fail("k45 compiler benchmark record differs from tiers/talma_k44")
    except OSError as exc:
        fail(f"cannot compare k45 compiler benchmark record: {exc}")
    k46_parent = root / "tiers" / "talma_k45"
    k46_changed = set()
    for rel in compiler_rels:
        try:
            if (root / "current" / rel).read_bytes() != (k46_parent / rel).read_bytes():
                k46_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k46 source identity for {rel}: {exc}")
    if k46_changed != {"lib/cmp/emit.talma"}:
        fail(f"k46 source changed files: {sorted(k46_changed)}")
    try:
        if (root / "current" / "frozen.clif").read_bytes() == (k46_parent / "frozen.clif").read_bytes():
            fail("current/frozen.clif unchanged from tiers/talma_k45/frozen.clif")
    except OSError as exc:
        fail(f"cannot compare k46 seed identity: {exc}")
    record = read(root, "current/COMPILER_BENCHMARK.md")
    for section in CURRENT_RECORD_SECTIONS:
        count = record.count(section + "\n")
        if count != 1:
            fail(f"COMPILER_BENCHMARK section {section} count is {count} expected 1")
    record_rows = [line.strip() for line in record.splitlines() if line.startswith("| record |")]
    if record_rows != ["| record | `current/COMPILER_BENCHMARK.md` |"]:
        fail(f"COMPILER_BENCHMARK record path differs from current/COMPILER_BENCHMARK.md: {record_rows!r}")
    validate_host_condition_rows(record)
    require_tokens("current/COMPILER_BENCHMARK.md", record, CURRENT_RECORD_REQUIRED_TOKENS)
    for token in (
        "tiers/talma_k14/frozen.clif",
        str(len(parent_seed_bytes)),
        parent_seed_sha,
        "current/frozen.clif",
        str(len(current_seed_bytes)),
        current_seed_sha,
        "current/src/compiler.talma",
        current_src_sha,
    ):
        if token not in record:
            fail(f"COMPILER_BENCHMARK missing required fact: {token}")
    for row in FIXTURE_ROWS:
        if row not in record:
            fail(f"COMPILER_BENCHMARK missing scaling fixture row: {row}")
    delta_section = record.split("## Parent-versus-child delta\n", 1)
    if len(delta_section) != 2:
        fail("COMPILER_BENCHMARK missing Parent-versus-child delta section")
    delta_text = delta_section[1].split("## Instrument limits\n", 1)[0]
    for row_token in (
        "| self-compile median wall time (s) |",
        "| self-compile peak RSS (KiB) |",
        "| self-compile malloc |", "| self-compile free |",
        "| self-compile live |", "| self-compile requested_bytes |",
        "| single M=250 median (s) |", "| single M=500 median (s) |",
        "| single M=1000 median (s) |",
        "| modules K=10 per=25 median (s) |",
        "| modules K=20 per=25 median (s) |",
        "| modules K=40 per=25 median (s) |",
    ):
        if row_token not in delta_text:
            fail(f"COMPILER_BENCHMARK delta section missing row: {row_token}")
    delta_rows = {}
    for line in delta_text.splitlines():
        m = re.match(
            r"^\| (.+?) \| ([0-9]+(?:\.[0-9]+)?) \| ([0-9]+(?:\.[0-9]+)?) \| "
            r"(-?[0-9]+(?:\.[0-9]+)?) \| ([+-][0-9]+\.[0-9]+)% \|$",
            line,
        )
        if m:
            delta_rows[m.group(1)] = (float(m.group(2)), float(m.group(3)), float(m.group(5)))
    required_delta_rows = (
        "self-compile median wall time (s)",
        "self-compile peak RSS (KiB)",
        "self-compile malloc", "self-compile free", "self-compile live",
        "self-compile requested_bytes",
        "single M=250 median (s)", "single M=500 median (s)",
        "single M=1000 median (s)", "modules K=10 per=25 median (s)",
        "modules K=20 per=25 median (s)", "modules K=40 per=25 median (s)",
    )
    for label in required_delta_rows:
        if label not in delta_rows:
            fail(f"COMPILER_BENCHMARK delta row missing or unparsed: {label}")
        pval, cval, rel = delta_rows[label]
        if label == "self-compile free":
            if cval <= pval:
                fail("COMPILER_BENCHMARK self-compile free count did not increase under the candidate 1 release")
            continue
        if rel > 10.0:
            fail(f"COMPILER_BENCHMARK {label} relative increase {rel:+.2f}% exceeds the 10% margin")
    if delta_rows["self-compile median wall time (s)"][1] >= delta_rows["self-compile median wall time (s)"][0]:
        fail("COMPILER_BENCHMARK child self-compile median is not below the same-session parent")
    for pattern in THRESHOLD_PATTERNS:
        if pattern.search(record):
            fail("COMPILER_BENCHMARK carries a numeric timing threshold or wall-clock pass/fail rule")

    if not k38.is_dir():
        fail("k39 check missing retained tiers/talma_k38")
    if not k39.is_dir():
        fail("k39 check missing retained tiers/talma_k39")
    for rel in compiler_rels + ["frozen.clif"]:
        frozen_path = k39 / rel
        par_path = k38 / rel
        try:
            if frozen_path.read_bytes() != par_path.read_bytes():
                fail(f"k39 compiler source or seed differs from tiers/talma_k38/{rel}")
        except OSError as exc:
            fail(f"cannot compare k39 source/seed identity for {rel}: {exc}")
    k39_record = k39 / "COMPILER_BENCHMARK.md"
    k38_record = k38 / "COMPILER_BENCHMARK.md"
    try:
        if k39_record.read_bytes() != k38_record.read_bytes():
            fail("k39 compiler benchmark record differs from tiers/talma_k38")
    except OSError as exc:
        fail(f"cannot compare k39 compiler benchmark record: {exc}")
    progress = read(root, "docs/PERFORMANCE_PROGRESS.md")
    for token in (
        "talma_k39", "measurement and docs tier", "no compiler benchmark rerun",
        "fresh k31 workload rerun", "tiers/talma_k31/frozen.clif",
        "7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa",
    ):
        if token not in progress:
            fail(f"docs/PERFORMANCE_PROGRESS.md k39 compiler benchmark record missing token: {token}")
    cur_record = root / "current" / "COMPILER_BENCHMARK.md"
    k39_record = k39 / "COMPILER_BENCHMARK.md"
    try:
        if cur_record.read_bytes() == k39_record.read_bytes():
            fail("k40 compiler benchmark record unchanged from tiers/talma_k39")
    except OSError as exc:
        fail(f"cannot compare k40 compiler benchmark record: {exc}")
    cur_record_text = read(root, "current/COMPILER_BENCHMARK.md")
    for token in (
        "talma_k40", "caller-owned mlLoadProgram return tuple release",
        "current/test/loader_return_tuple_release.py", "K40 RELEASE OK",
        "0.190886", "0.177739", "-6.89%", "+57856.36%",
        "no compiler pass or translation rule changed",
    ):
        if token not in cur_record_text and token not in progress:
            fail(f"k40 compiler benchmark record missing token: {token}")
    k40_record = root / "tiers" / "talma_k40" / "COMPILER_BENCHMARK.md"
    try:
        if cur_record.read_bytes() == k40_record.read_bytes():
            fail("k41 compiler benchmark record unchanged from tiers/talma_k40")
    except OSError as exc:
        fail(f"cannot compare k41 compiler benchmark record: {exc}")
    for token in (
        "talma_k41", "per-module localAll pair and list release",
        "current/test/loader_local_pairs_release.py", "K41 RELEASE OK",
        "0.224035", "0.211851", "-5.44%", "+60949.09%",
        "no compiler pass or translation rule changed",
    ):
        if token not in cur_record_text and token not in progress:
            fail(f"k41 compiler benchmark record missing token: {token}")
    k41_record = root / "tiers" / "talma_k41" / "COMPILER_BENCHMARK.md"
    try:
        if cur_record.read_bytes() == k41_record.read_bytes():
            fail("k42 compiler benchmark record unchanged from tiers/talma_k41")
    except OSError as exc:
        fail(f"cannot compare k42 compiler benchmark record: {exc}")
    for token in (
        "talma_k42", "loader root and include-dir pair and list release",
        "current/test/loader_root_pairs_release.py", "K42 RELEASE OK",
        "0.192757", "0.175919", "-8.74%", "+60996.36%",
        "no compiler pass or translation rule changed",
    ):
        if token not in cur_record_text and token not in progress:
            fail(f"k42 compiler benchmark record missing token: {token}")
    k42_record = root / "tiers" / "talma_k42" / "COMPILER_BENCHMARK.md"
    try:
        if cur_record.read_bytes() == k42_record.read_bytes():
            fail("k43 compiler benchmark record unchanged from tiers/talma_k42")
    except OSError as exc:
        fail(f"cannot compare k43 compiler benchmark record: {exc}")
    for token in (
        "talma_k43", "loader context internal-list release",
        "current/test/loader_context_lists_release.py", "K43 RELEASE OK",
        "0.192666", "0.178312", "-7.45%", "+61010.91%",
        "no compiler pass or translation rule changed",
    ):
        if token not in cur_record_text and token not in progress:
            fail(f"k43 compiler benchmark record missing token: {token}")
    k43_record = root / "tiers" / "talma_k43" / "COMPILER_BENCHMARK.md"
    try:
        if cur_record.read_bytes() == k43_record.read_bytes():
            fail("k44 compiler benchmark record unchanged from tiers/talma_k43")
    except OSError as exc:
        fail(f"cannot compare k44 compiler benchmark record: {exc}")
    for token in (
        "talma_k44", "L2 byte-induction fill peephole",
        "current/test/byte_induction_fill.py", "K44 BYTE-INDUCTION OK",
        "0.200397", "0.183567", "-8.40%", "+61909.09%",
    ):
        if token not in cur_record_text and token not in progress:
            fail(f"k44 compiler benchmark record missing token: {token}")
    k44_record = root / "tiers" / "talma_k44" / "COMPILER_BENCHMARK.md"
    k45_record = root / "tiers" / "talma_k45" / "COMPILER_BENCHMARK.md"
    try:
        if k45_record.read_bytes() != k44_record.read_bytes():
            fail("k45 compiler benchmark record differs from tiers/talma_k44")
    except OSError as exc:
        fail(f"cannot compare k45 compiler benchmark record: {exc}")
    for token in (
        "talma_k45", "L4 STOP record and json_filter profiling tier",
        "no compiler source or seed change", "no compiler pass or translation rule changed",
        "no compiler benchmark rerun", "current/COMPILER_BENCHMARK.md stays unchanged",
        "no committed workload record rewrite in k45", "0 changed compiler-source files",
        "19 unchanged compiler source files",
        "matched json_filter baseline is recorded in k45 evidence",
        "k31 workload record preserved",
    ):
        if token not in cur_record_text and token not in progress:
            fail(f"k45 compiler benchmark record missing token: {token}")
    try:
        if cur_record.read_bytes() == k46_parent.joinpath("COMPILER_BENCHMARK.md").read_bytes():
            fail("k46 compiler benchmark record unchanged from tiers/talma_k45")
    except OSError as exc:
        fail(f"cannot compare k46 compiler benchmark record: {exc}")
    for token in K46_CORE_TOKENS:
        if token not in cur_record_text and token not in progress:
            fail(f"k46 compiler benchmark record missing token: {token}")

    k47_parent = root / "tiers" / "talma_k46"
    try:
        if cur_record.read_bytes() == k47_parent.joinpath("COMPILER_BENCHMARK.md").read_bytes():
            fail("k47 compiler benchmark record unchanged from tiers/talma_k46")
    except OSError as exc:
        fail(f"cannot compare k47 compiler benchmark record: {exc}")
    for token in K47_CORE_TOKENS:
        if token not in cur_record_text and token not in progress:
            fail(f"k47 compiler benchmark record missing token: {token}")

    k48_parent = root / "tiers" / "talma_k47"
    k48_frozen = root / "tiers" / "talma_k48" / "COMPILER_BENCHMARK.md"
    try:
        if k48_frozen.read_bytes() != k48_parent.joinpath("COMPILER_BENCHMARK.md").read_bytes():
            fail("k48 frozen compiler benchmark record differs from tiers/talma_k47")
    except OSError as exc:
        fail(f"cannot compare k48 frozen compiler benchmark record: {exc}")
    for token in K48_CORE_TOKENS:
        if token not in cur_record_text and token not in progress:
            fail(f"k48 compiler benchmark record missing token: {token}")

    k49_parent = root / "tiers" / "talma_k48"
    try:
        if cur_record.read_bytes() == k49_parent.joinpath("COMPILER_BENCHMARK.md").read_bytes():
            fail("k49 compiler benchmark record unchanged from tiers/talma_k48")
    except OSError as exc:
        fail(f"cannot compare k49 compiler benchmark record: {exc}")
    for token in K49_CORE_TOKENS:
        if token not in cur_record_text and token not in progress:
            fail(f"k49 compiler benchmark record missing token: {token}")

    k50_parent = root / "tiers" / "talma_k49"
    try:
        if cur_record.read_bytes() != k50_parent.joinpath("COMPILER_BENCHMARK.md").read_bytes():
            fail("k50 compiler benchmark record differs from tiers/talma_k49")
    except OSError as exc:
        fail(f"cannot compare k50 compiler benchmark record: {exc}")
    for token in K50_CORE_TOKENS:
        if token not in cur_record_text and token not in progress:
            fail(f"k50 compiler benchmark record missing token: {token}")
    for token in K51_CORE_TOKENS:
        if token not in cur_record_text and token not in progress:
            fail(f"k51 compiler benchmark record missing token: {token}")
    for token in K52_CORE_TOKENS:
        if token not in cur_record_text and token not in progress:
            fail(f"k52 compiler benchmark record missing token: {token}")
    for token in K53_CORE_TOKENS:
        if token not in cur_record_text and token not in progress:
            fail(f"k53 compiler benchmark record missing token: {token}")
    for token in K54_CORE_TOKENS:
        if token not in cur_record_text and token not in progress:
            fail(f"k54 compiler benchmark record missing token: {token}")

    try:
        immediate = check_immediate_parent(root)
    except ImmediateParentError as exc:
        fail(str(exc))

    print(
        "COMPILER BENCHMARK POLICY OK: "
        f"run=executable bash_n=ok run_tokens={len(RUN_REQUIRED_TOKENS)} "
        f"polling_guard=ok "
        f"readme_tokens={len(README_REQUIRED_TOKENS)} "
        f"results_sections={len(RESULTS_SECTIONS)} "
        f"results_tokens={len(RESULTS_REQUIRED_TOKENS)} "
        f"baseline_seed={len(baseline_seed_bytes)}/{baseline_seed_sha[:12]} "
        f"parent_seed={len(parent_seed_bytes)}/{parent_seed_sha[:12]} "
        f"current_seed={len(current_seed_bytes)}/{current_seed_sha[:12]} "
        f"changed_sources={len(CHANGED_SOURCES)} "
        f"record_tokens={len(CURRENT_RECORD_REQUIRED_TOKENS)} "
        f"fixture_rows={len(FIXTURE_ROWS)} k51_tokens={len(K51_CORE_TOKENS)} k52_tokens={len(K52_CORE_TOKENS)} k53_tokens={len(K53_CORE_TOKENS)} k54_tokens={len(K54_CORE_TOKENS)} "
        f"immediate_parent_mode={immediate['mode']} "
        f"immediate_parent_sources_identical={immediate['identical']}/19 "
        f"immediate_parent_changed_sources={immediate['changed']}"
    )


if __name__ == "__main__":
    main()
