#!/usr/bin/env python3
"""Static compiler benchmark record policy checker for the talma_k49 tier.

Checks the benchmark runner presence, executable bit, and bash syntax; the
benchmark README protocol tokens; the unchanged baseline RESULTS record whose
seed/source provenance is verified against retained tiers/talma_k1 baseline
files (not mutable current/); the current parent k8 and child k9 seed facts;
the k9 changed compiler source allowlist and unchanged compiler sources against
retained tiers/talma_k8; and current/COMPILER_BENCHMARK.md parent seed, child
seed/source facts, self-compile and six scaling delta rows, 10% margin, and no
numeric timing threshold.
"""

import argparse
import ast
import hashlib
import pathlib
import re
import subprocess
import sys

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
    'T-W3 parse-loop lowering',
    'tiers/talma_k49/',
    'copy identity 92/92',
    '92 pinned sha256 rows',
    '103 retained tiers',
    '93 files',
    '2 changed compiler-source files',
    '17 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    '367b7c89bbbfeb7fde653bdd08165995b1d3af6d7473169e3f9f4e9c3dc4ee28',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/lib/cmp/bytes.talma',
    'e1ecd451970aedee8b5cafc82a08876793540a81fd9f3ad8c51179cc24b592ac',
    '468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1599409',
    '8ee54a4c00caef808a3ab0c74f4e2610a63ef7fe607e3f04ea0a833da5ff7d3b',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'current/test/t_w3_parse_loop_lowering.py',
    'K50 T-W3 PARSE-LOOP-LOWERING OK',
    'B-PARSE-LOOP-LOWERING',
    'K50a',
    'K49a',
    'K48a',
    'K47a',
    'k50nNumParseLoopInfo',
    'k50nEmitNumParseLoop',
    'k50CalleeOk',
    'k50TrySpecial',
    'k50RewriteCalls',
    'k50LitChain',
    '16 lanes',
    'jNumGo strength reduction',
    'jRec local literal-call specialization',
    '428 samples',
    'Total Lost Samples: 0',
    'perf version 7.3.9',
    'perf_event_paranoid=2',
    'jNumGo',
    'jExpect',
    'jRec',
    'digGo',
    'appStr',
    '38,712',
    '53,486',
    '14,774',
    '7,575',
    '8,879',
    '1,304',
    '1,088',
    '941',
    '3,058',
    '5,848',
    '4,671',
    '16,735',
    '0.096175',
    '0.083319',
    '-13.37%',
    '6%',
    '0.0904045',
    '0.080',
    '1.18x',
    '1.68x',
    'T-W3',
    'not met',
    'thresholds unchanged',
    '2,672,328,321',
    '2,225,510,094',
    '499,302,465',
    '429,264,987',
    '9100 8082',
    '36400 16383',
    '145600 39028',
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
    '0.232293',
    '0.209050',
    '-10.01%',
    '0.208568',
    '0.208361',
    '-0.10%',
    '140180',
    '133180',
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
    'no committed workload record rewrite in k50',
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
    'Root-cause experiment and STOP record',
    'byte-identical compiler-source CLIF',
    '1,567,553',
    '332,055',
    '1,599,409',
    '338,983',
    '+1.146%',
    '+0.348%',
    'STOP: no bounded precondition or emission change',
)


CHANGED_SOURCES = {
    "lib/cmp/base.talma": "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54",
    "lib/cmp/loader.talma": "711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc",
    "src/compiler.talma": "9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f",
    "lib/cmp/types.talma": "1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16",
    "lib/cmp/rc.talma": "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
    "lib/cmp/borrow.talma": "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77",
    "lib/cmp/reuse.talma": "4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56",
    "lib/cmp/emit.talma": "367b7c89bbbfeb7fde653bdd08165995b1d3af6d7473169e3f9f4e9c3dc4ee28",
    "lib/cmp/bytes.talma": "e1ecd451970aedee8b5cafc82a08876793540a81fd9f3ad8c51179cc24b592ac",
}
PARENT_SEED_SIZE = 1338739
PARENT_SEED_SHA = "032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337"
CURRENT_SEED_SIZE = 1599409
CURRENT_SEED_SHA = "8ee54a4c00caef808a3ab0c74f4e2610a63ef7fe607e3f04ea0a833da5ff7d3b"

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()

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
    k44 = root / "tiers" / "talma_k44"
    k44_changed = set()
    for rel in compiler_rels:
        try:
            if (k44 / rel).read_bytes() != (k43 / rel).read_bytes():
                k44_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k44 source identity for {rel}: {exc}")
    if k44_changed != {"lib/cmp/emit.talma"}:
        fail(f"k44 source allowlist changed files: {sorted(k44_changed)}")
    if (k44 / "frozen.clif").read_bytes() == (k43 / "frozen.clif").read_bytes():
        fail("k44/frozen.clif unchanged from k43 seed")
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
    k46_child = root / "tiers" / "talma_k46"
    k46_changed = set()
    for rel in compiler_rels:
        try:
            if (k46_child / rel).read_bytes() != (k46_parent / rel).read_bytes():
                k46_changed.add(rel)
        except OSError as exc:
            fail(f"cannot compare k46 source identity for {rel}: {exc}")
    if k46_changed != {"lib/cmp/emit.talma"}:
        fail(f"k46 source changed files: {sorted(k46_changed)}")
    try:
        if (k46_child / "frozen.clif").read_bytes() == (k46_parent / "frozen.clif").read_bytes():
            fail("k46/frozen.clif unchanged from tiers/talma_k45/frozen.clif")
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
        if cur_record.read_bytes() == k50_parent.joinpath("COMPILER_BENCHMARK.md").read_bytes():
            fail("k50 compiler benchmark record unchanged from tiers/talma_k49")
    except OSError as exc:
        fail(f"cannot compare k50 compiler benchmark record: {exc}")
    for token in K50_CORE_TOKENS:
        if token not in cur_record_text and token not in progress:
            fail(f"k50 compiler benchmark record missing token: {token}")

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
        f"fixture_rows={len(FIXTURE_ROWS)}"
    )


if __name__ == "__main__":
    main()
