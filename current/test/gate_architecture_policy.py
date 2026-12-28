#!/usr/bin/env python3
"""Static policy checker for the talma_k50 gate architecture and growth rule."""

import argparse
import hashlib
import pathlib
import re
import shutil
import sys
import tempfile

ARCH = "current/GATE_ARCHITECTURE.md"
CHECK_STEP = "current/check-step.sh"
CHECK_DOCS = "current/check-docs.sh"
MANIFEST = "current/frozen_history_manifest.json"
RETIRED_TEST_FILES = (
    "k20_growth_policy.py",
    "k21_release.py", "k21_release_policy.py",
    "k22_valgrind_policy.py", "k22_valgrind_triage.py",
    "k23_heap_classification.py",
    "k24_release.py", "k24_release_policy.py",
    "k25_release.py", "k25_release_policy.py",
    "k26_release.py", "k26_release_policy.py",
    "k27_release.py", "k27_release_policy.py",
    "k28_release.py", "k28_release_policy.py",
    "k29_gate_cost_policy.py",
    "k30_release.py", "k30_release_policy.py",
    "k31_release.py", "k31_release_policy.py",
    "k32_release.py", "k32_release_policy.py",
    "k33_release.py", "k33_release_policy.py",
    "k34_release.py", "k34_release_policy.py",
    "k35_release.py", "k35_release_policy.py",
    "k36_release.py", "k36_release_policy.py",
    "k37_release.py", "k37_release_policy.py",
    "k38_release.py", "k38_release_policy.py",
    "k39_release.py", "k39_release_policy.py",
    "k40_release.py", "k40_release_policy.py",
    "k41_release.py", "k41_release_policy.py",
    "k42_release.py", "k42_release_policy.py",
    "k43_release.py", "k43_release_policy.py",
    "k44_release.py", "k44_release_policy.py",
    "k45_release.py", "k45_release_policy.py",
)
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

ARCH_TOKENS = (
    "## Three layers",
    "## Retired-arm coverage policy",
    "## Rotation rule",
    "## Growth invariant",
    "## Adding a new invariant without duplicating",
    "## Coverage ledger",
    "current/test/frozen_history_audit.py",
    "current/frozen_history_manifest.json",
    "current/test/gate_policy_suite.py",
    "current/test/historical_evidence_policy.py",
    "current/test/gate_cost_policy.py",
    "current/test/build_frozen_history_manifest.py",
    "B-GATE-MECH",
    "fixed_records",
    "current behavioral regression suite",
    "current-tier certification",
    "frozen-history manifest audit",
    "every retired historical assertion has a one-to-one replacement",
    "active gate work is bounded and does not grow with tier count",
    "no timing pass/fail threshold",
    "no CI timing assertion",
    "manifest-covered file that is not checked",
    "K36a",
    "K37a",
    "K38a",
    "K39a",
    "K40a",
    "K41a",
    "K42a",
    "K43a",
    "K44a",
    "K45a",
    "K46a",
    "L4 STOP record and json_filter profiling tier",
    "json_filter profiling tier",
    "T-W3 append-copy unroll peephole",
    "B-DIGIT-APPEND-LOWERING",
    "no new B-* step",
    "B-STORED-RECORDS",
    "B-LOADER-ALLOC-RECORDS",
    "B-LOADER-RETURN-TUPLE",
    "B-LOADER-LOCAL-PAIRS",
    "B-LOADER-ROOT-PAIRS",
    "B-LOADER-CONTEXT-LISTS",
    "B-BYTE-INDUCTION-FILL",
    "byte-induction fill peephole",
    "per-module localAll pair and list release",
    "loader root and include-dir pair and list release",
    "loader context internal-list release",
    "loader allocation record release",
    "caller-owned",
    "measurement and docs tier",
    "fresh k31 workload rerun",
    "89 retained tiers",
    "91 retained tiers",
    "92 retained tiers",
    "93 retained tiers",
    "94 retained tiers",
    "95 retained tiers",
    "96 retained tiers",
    "97 retained tiers",
    "98 retained tiers",
    "99 retained tiers",
    "100 retained tiers",
    "101 retained tiers",
    "K47a",
    "K48a",
    "K49a",
    "K50a",
    "STOP record and latency-bound analysis",
    "STOP record and root-cause analysis",
    "Root-cause experiment and STOP record",
    "T-W3 combined lowering",
    "B-COMBINED-LOWERING",
    "102 retained tiers",
    "103 retained tiers",
    "K53a",
    "K54a",
    "record-only STOP tier",
    "stopped L3 vectorized-fill tier",
    "record-only layout-policy tier",
    "layout-sensitivity policy",
    "current/test/layout_policy.py",
    "layout_method=",
    "106 retained tiers",
    "107 retained tiers",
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


RETIRED_STEP_RE = re.compile(r'^\s*step\s+"\(K(\d+)([a-d])\)', re.M)
ACTIVE_RETIRED_PATH_RE = re.compile(
    r"(?<!tiers/talma_k35/)current/test/(k\d+_(?:release|release_policy|gate_cost_policy|growth_policy)\.py|k2[12]_valgrind_(?:policy|triage)\.py|k23_heap_classification\.py)"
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


def check_arch_text(text):
    lowered = text.lower()
    for token in ARCH_TOKENS:
        if token.lower() not in lowered:
            fail(f"GATE_ARCHITECTURE missing required token: {token}")
    for token in K46_CONTROL_SPREAD_TOKENS:
        if token not in text:
            fail(f"GATE_ARCHITECTURE missing k46 control-spread token: {token}")
    for token in K47_CORE_TOKENS:
        if token not in text:
            fail(f"GATE_ARCHITECTURE missing k47 token: {token}")
    for token in K48_CORE_TOKENS:
        if token not in text:
            fail(f"GATE_ARCHITECTURE missing k48 token: {token}")
    for token in K49_CORE_TOKENS:
        if token not in text:
            fail(f"GATE_ARCHITECTURE missing k49 token: {token}")
    for token in K50_CORE_TOKENS:
        if token not in text:
            fail(f"GATE_ARCHITECTURE missing k50 token: {token}")
    for token in K51_CORE_TOKENS:
        if token not in text:
            fail(f"GATE_ARCHITECTURE missing k51 token: {token}")
    for token in K52_CORE_TOKENS:
        if token not in text:
            fail(f"GATE_ARCHITECTURE missing k52 token: {token}")
    for token in K53_CORE_TOKENS:
        if token not in text:
            fail(f"GATE_ARCHITECTURE missing k53 token: {token}")
    for token in K54_CORE_TOKENS:
        if token not in text:
            fail(f"GATE_ARCHITECTURE missing k54 token: {token}")
    check_arch_state(text)


def check_arch_state(text):
    if "Active current-tier label: `K54a`" not in text:
        fail("GATE_ARCHITECTURE active current-tier label differs from K54a")
    layers = text.split("## Three layers", 1)[1].split(
        "## Retired-arm coverage policy", 1)[0]
    layer1_norm = re.sub(r"\s+", " ", layers)
    if "`B-PARSE-LOWERING`" not in layers or (
            "current/test/t_w3_parse_lowering.py" not in layers):
        fail("GATE_ARCHITECTURE layer 1 missing B-PARSE-LOWERING active label")
    if "`B-COMBINED-LOWERING`" not in layers or (
            "current/test/t_w3_combined_lowering.py" not in layers):
        fail("GATE_ARCHITECTURE layer 1 missing B-COMBINED-LOWERING active label")
    if "record-only tier that adds no new behavioral label and no compiler source or seed change" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k48 record-only statement")
    if "the `talma_k49` tier adds the single behavioral label `B-COMBINED-LOWERING`" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k49 combined label statement")
    if "the `talma_k50` tier is a record-only tier that adds no new behavioral label and no compiler source or seed change" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k50 record-only statement")
    if "The `talma_k51` tier is a record-only gate/policy tier that adds no new behavioral label, no ownership release rung, and no compiler source or seed change" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k51 gate/policy record-only statement")
    if "enforced by `current/test/compiler_benchmark_policy.py` and the consolidated policy suite" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k51 immediate-parent policy enforcement statement")
    if "active behavioral labels remain as at k50 including all existing `B-*` labels" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k51 active behavioral label statement")
    if "The `talma_k52` tier is a record-only gate-cost tier that adds no new behavioral label, no ownership release rung, and no compiler source or seed change" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k52 gate-cost record-only statement")
    if "bounded background gate-cost groups (`B-LOADER-PAR-1`, `B-LOADER-PAR-2`, and `K52-BG-SECTIONS`)" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k52 bounded background groups statement")
    if "no timing pass/fail threshold or CI timing assertion" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k52 no-timing-threshold statement")
    if "active behavioral labels remain as at k51 including all existing `B-*` labels" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k52 active behavioral label statement")
    if "The `talma_k53` tier is a record-only layout-policy tier that adds no new behavioral label, no ownership release rung, and no compiler source or seed change" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k53 layout-policy record-only statement")
    if "layout-sensitivity policy in `docs/PERFORMANCE_DISCIPLINE.md` and `current/test/layout_policy.py`" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k53 layout policy statement")
    if "active behavioral labels remain as at k52 including all existing `B-*` labels" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k53 active behavioral label statement")
    if "The `talma_k54` tier is a record-only STOP tier: the stopped L3 vectorized-fill tier adds no new behavioral label, no ownership release rung, and no compiler source or seed change" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k54 STOP record-only statement")
    if "the strict child-below-parent rule, the 10% non-free margin, the 10% scaling margin, the k14 record checks, and the layout-sensitivity policy remain unchanged" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k54 unchanged policy statement")
    if "active behavioral labels remain as at k53 including all existing `B-*` labels" not in layer1_norm:
        fail("GATE_ARCHITECTURE layer 1 missing k54 active behavioral label statement")
    for stale in (
        "Step `K46a` certifies only",
        "Step `K47a` certifies only",
        "Step `K48a` certifies only",
        "Step `K49a` certifies only",
        "Step `K50a` certifies only",
        "Step `K51a` certifies only",
        "Step `K52a` certifies only",
        "Step `K53a` certifies only",
    ):
        if stale in text:
            label = stale.split("`")[1]
            fail(f"GATE_ARCHITECTURE stale active certification Step {label} certifies only")
    coverage = text.split("## Retired-arm coverage policy", 1)[1].split(
        "## Rotation rule", 1)[0]
    for stale in (
        "one-to-one replacement `K46a`",
        "one-to-one replacement `K47a`",
        "one-to-one replacement `K48a`",
        "one-to-one replacement `K49a`",
        "one-to-one replacement `K50a`",
        "one-to-one replacement `K51a`",
        "one-to-one replacement `K52a`",
        "one-to-one replacement `K53a`",
    ):
        if stale in coverage:
            label = stale.split("`")[1]
            fail(f"GATE_ARCHITECTURE active replacement prose uses retired {label}")
    if "Step `K54a` certifies only `talma_k54`" not in text:
        fail("GATE_ARCHITECTURE layer 2 missing K54a talma_k54 certification")
    layer2 = text.split("2. Current-tier certification.", 1)[1].split(
        "3. Frozen-history manifest audit.", 1)[0]
    layer2_norm = re.sub(r"\s+", " ", layer2)
    for token in (
        "`tiers/talma_k53/`", "copy identity 95/95",
        "95 pinned sha256 rows", "107 retained tiers", "95 files",
        "current/test/layout_policy.py",
        "all 19 compiler source files", "0 changed compiler-source files",
        "current/src/compiler.talma", "current/lib/cmp/emit.talma",
        "bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991",
        "9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f",
        "1535983", "e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641",
        "tiers/talma_k53/frozen.clif", "retired `K53a` rejection",
    ):
        if token not in layer2_norm:
            fail(f"GATE_ARCHITECTURE layer 2 missing K54a certification token: {token}")
    for stale in ("talma_k49", "talma_k50", "talma_k51", "talma_k52", "talma_k53"):
        if f"certifies only `{stale}`" in layer2_norm:
            fail(f"GATE_ARCHITECTURE layer 2 stale {stale} certification")
    ledger = text.split("## Coverage ledger", 1)[1]
    rows = {}
    for match in re.finditer(
            r"^\|\s*`([^`]+)`\s*\|\s*([^|]+)\|\s*([^|]*)\|\s*$", ledger, re.M):
        rows[match.group(1)] = (match.group(2).strip(), match.group(3).strip())
    for retired in ("K46a", "K47a", "K48a", "K49a", "K50a", "K51a", "K52a", "K53a"):
        if retired not in rows:
            fail(f"GATE_ARCHITECTURE missing retired {retired} ledger row")
        if "manifest + K54a" not in rows[retired][1]:
            fail(f"GATE_ARCHITECTURE {retired} ledger row lacks manifest + K54a replacement")
    if not any("manifest + K54a" in rep for _cls, rep in rows.values()):
        fail("GATE_ARCHITECTURE ledger missing manifest + K54a replacement row")
    for label, (_cls, rep) in rows.items():
        for bad in ("K53a", "K52a", "K51a", "K50a", "K46a", "K47a", "K48a", "K49a"):
            if f"manifest + {bad}" in rep:
                fail(f"GATE_ARCHITECTURE ledger replacement uses retired {bad}: {label}")


def check_check_step_text(text):
    stripped = "\n".join(
        line for line in text.splitlines() if not line.lstrip().startswith("#")
    )
    for match in RETIRED_STEP_RE.finditer(stripped):
        number = int(match.group(1))
        if number < 54:
            fail(f"retired arm is still executed: K{match.group(1)}{match.group(2)}")
    for match in ACTIVE_RETIRED_PATH_RE.finditer(stripped):
        fail(f"retired per-tier script is still referenced: current/test/{match.group(1)}")
    for token in (
        'step "(K54a)',
        'step "(B-COMBINED-LOWERING)',
        'step "(B-PARSE-LOWERING)',
        'step "(B-DIGIT-APPEND-LOWERING)',
        'step "(B-BYTE-INDUCTION-FILL)',
        'step "(B-STORED-RECORDS)',
        'step "(B-LOADER-ALLOC-RECORDS)',
        'step "(B-LOADER-RETURN-TUPLE)',
        'step "(B-LOADER-LOCAL-PAIRS)',
        'step "(B-LOADER-ROOT-PAIRS)',
        'step "(B-LOADER-CONTEXT-LISTS)',
        'step "(M1)',
        'step "(P1)',
        'step "(B-GATE-MECH)',
        "retired_k53a",
        "retired_k53a",
        "frozen_history_audit.py",
        "gate_policy_suite.py",
        "layout_policy.py",
        "K52-BG-SECTIONS",
        "B-LOADER-PAR-1",
        "B-LOADER-PAR-2",
        "TALMA_GATE_TIMING_DIR",
    ):
        if token not in stripped:
            fail(f"check-step.sh missing required active layer token: {token}")


def check_active_files(root):
    test_dir = root / "current" / "test"
    for name in RETIRED_TEST_FILES:
        if (test_dir / name).exists():
            fail(f"retired per-tier script remains in current/test: {name}")
    check_docs = read(root, CHECK_DOCS)
    for name in RETIRED_TEST_FILES:
        if name in check_docs:
            fail(f"check-docs.sh references retired per-tier script: {name}")
    if "gate_policy_suite.py" not in check_docs and "frozen_history_audit.py" not in check_docs:
        fail("check-docs.sh missing active policy suite or manifest audit")


def check_manifest_coverage(root, manifest_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "frozen_history_audit", root / "current" / "test" / "frozen_history_audit.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    import json
    manifest = json.loads(pathlib.Path(manifest_path).read_text(encoding="utf-8"))
    calls = []
    original = mod.sha256_file

    def spy(path):
        calls.append(str(pathlib.Path(path)))
        return original(path)

    mod.sha256_file = spy
    try:
        result = mod.audit(root, pathlib.Path(manifest_path))
    finally:
        mod.sha256_file = original
    expected = []
    for entry in manifest["tiers"]:
        for fentry in entry["files"]:
            expected.append(str(root / "tiers" / entry["tier"] / fentry["path"]))
    for fentry in manifest.get("fixed_records", []):
        expected.append(str(root / fentry["path"]))
    check_hashed_coverage(expected, calls, result)


def check_hashed_coverage(expected_paths, calls, result=None):
    if result is not None and len(calls) != result["files"] + result["tiers"] + result.get("fixed_records", 0):
        fail(
            "manifest-covered file is unchecked: hash calls "
            f"{len(calls)} expected {result['files'] + result['tiers'] + result.get('fixed_records', 0)}"
        )
    missing = sorted(set(expected_paths) - set(calls))
    if missing:
        fail(f"manifest-covered file is unchecked: {missing[0]}")


def validate(root):
    arch = read(root, ARCH)
    check_arch_text(arch)
    check_check_step_text(read(root, CHECK_STEP))
    check_active_files(root)
    check_manifest_coverage(root, root / MANIFEST)
    return len(ARCH_TOKENS)


def self_test(root):
    # Retired arm still executed.
    text = read(root, CHECK_STEP)
    try:
        check_check_step_text(text + '\nstep "(K2b) retired arm"\n')
    except PolicyError as exc:
        if "retired arm is still executed" not in str(exc):
            fail(f"self-test retired arm diagnostic differs: {exc}")
    else:
        fail("self-test retired arm still executed was accepted")
    for retired_label in ("K36a", "K37a", "K38a", "K39a", "K40a", "K41a", "K42a", "K43a", "K44a", "K45a", "K46a", "K47a", "K48a", "K49a", "K50a", "K51a", "K52a", "K53a"):
        try:
            check_check_step_text(text + f'\nstep "({retired_label}) retired arm"\n')
        except PolicyError as exc:
            if "retired arm is still executed" not in str(exc):
                fail(f"self-test {retired_label} retired arm diagnostic differs: {exc}")
        else:
            fail(f"self-test {retired_label} retired arm still executed was accepted")
    # Retired per-tier script still present.
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-gate-policy-"))
    try:
        for entry in root.iterdir():
            if entry.name == ".git":
                continue
            if entry.name == "current":
                shutil.copytree(entry, tmp / "current", symlinks=True)
            else:
                (tmp / entry.name).symlink_to(entry)
        (tmp / "current" / "test" / "k24_release.py").write_text(
            "#!/usr/bin/env python3\n", encoding="utf-8"
        )
        try:
            check_active_files(tmp)
        except PolicyError as exc:
            if "retired per-tier script remains" not in str(exc):
                fail(f"self-test retired script diagnostic differs: {exc}")
        else:
            fail("self-test retired per-tier script was accepted")
        # Manifest-covered file that is unchecked: drop one hash call.
        expected = [str(root / "tiers" / "talma_k35" / "PROPOSAL.md")]
        try:
            check_hashed_coverage(expected, [], {"files": 1, "tiers": 1})
        except PolicyError as exc:
            if "manifest-covered file is unchecked" not in str(exc):
                fail(f"self-test unchecked manifest diagnostic differs: {exc}")
        else:
            fail("self-test unchecked manifest file was accepted")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    arch_text = read(root, ARCH)
    def layer1_without_parse(text):
        start = text.index("## Three layers")
        end = text.index("## Retired-arm coverage policy")
        layer = text[start:end].replace("`B-PARSE-LOWERING`", "`B-OTHER`")
        return text[:start] + layer + text[end:]

    def layer1_without_combined(text):
        start = text.index("## Three layers")
        end = text.index("## Retired-arm coverage policy")
        layer = text[start:end].replace("`B-COMBINED-LOWERING`", "`B-OTHER`")
        return text[:start] + layer + text[end:]

    def change_k47_to_k46(text):
        return text.replace("| `K47a` | R/H | manifest + K48a |",
                            "| `K47a` | R/H | manifest + K46a |", 1)

    def replace_coverage_prose(text, old, new):
        start = text.index("## Retired-arm coverage policy")
        end = text.index("## Rotation rule", start)
        cov = text[start:end]
        if old not in cov:
            return text
        return text[:start] + cov.replace(old, new, 1) + text[end:]

    def layer1_without_k51(text):
        start = text.index("## Three layers")
        end = text.index("## Retired-arm coverage policy")
        layer = text[start:end].replace(
            "`current/test/compiler_benchmark_policy.py`",
            "`current/test/other_checker.py`",
        )
        return text[:start] + layer + text[end:]

    def layer1_without_k52(text):
        start = text.index("## Three layers")
        end = text.index("## Retired-arm coverage policy")
        layer = text[start:end].replace(
            "The `talma_k52` tier is a record-only gate-cost tier",
            "The `talma_k52` tier is a record-only tier",
        )
        return text[:start] + layer + text[end:]

    def layer1_without_k53(text):
        start = text.index("## Three layers")
        end = text.index("## Retired-arm coverage policy")
        layer = text[start:end].replace(
            "The `talma_k53` tier is a record-only layout-policy tier",
            "The `talma_k53` tier is a record-only tier",
        )
        return text[:start] + layer + text[end:]

    def layer1_without_k54(text):
        start = text.index("## Three layers")
        end = text.index("## Retired-arm coverage policy")
        layer = text[start:end].replace(
            "The `talma_k54` tier is a record-only STOP tier",
            "The `talma_k54` tier is a record-only tier",
        )
        return text[:start] + layer + text[end:]

    arch_faults = (
        ("active_label", lambda t: t.replace(
            "Active current-tier label: `K54a`",
            "Active current-tier label: `K53a`", 1),
         "active current-tier label differs from K54a"),
        ("layer2_stale_step", lambda t: t.replace(
            "Step `K54a` certifies only `talma_k54`",
            "Step `K53a` certifies only `talma_k53`", 1),
         "stale active certification Step K53a certifies only"),
        ("layer1_missing_k53", layer1_without_k53,
         "layer 1 missing k53 layout-policy record-only statement"),
        ("ledger_retired_k52a", lambda t: t.replace(
            "| `K52a` | R/H | manifest + K54a |",
            "| `K52a` | R/H | manifest + K52a |", 1),
         "K52a ledger row lacks manifest + K54a replacement"),
        ("ledger_other_k52a", lambda t: t.replace(
            "| `K1a` | R/H | manifest + K54a |",
            "| `K1a` | R/H | manifest + K52a |", 1),
         "ledger replacement uses retired K52a: K1a"),
        ("ledger_missing_k52a_row", lambda t: t.replace(
            "| `K52a` | R/H | manifest + K54a |\n", "", 1),
         "missing retired K52a ledger row"),
        ("prose_replacement_k52a", lambda t: replace_coverage_prose(
            t, "(94 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
            "(94 file rows plus seed-chain link) with its one-to-one replacement `K52a`"),
         "active replacement prose uses retired K52a"),
        ("layer1_missing_k51", layer1_without_k51,
         "layer 1 missing k51 immediate-parent policy enforcement statement"),
        ("layer1_missing_k52", layer1_without_k52,
         "layer 1 missing k52 gate-cost record-only statement"),
        ("layer1_missing_parse", layer1_without_parse,
         "layer 1 missing B-PARSE-LOWERING active label"),
        ("layer1_missing_combined", layer1_without_combined,
         "layer 1 missing B-COMBINED-LOWERING active label"),
        ("ledger_retired_k51a", lambda t: t.replace(
            "| `K51a` | R/H | manifest + K54a |",
            "| `K51a` | R/H | manifest + K51a |", 1),
         "K51a ledger row lacks manifest + K54a replacement"),
        ("ledger_other_k51a", lambda t: t.replace(
            "| `K1a` | R/H | manifest + K54a |",
            "| `K1a` | R/H | manifest + K51a |", 1),
         "ledger replacement uses retired K51a: K1a"),
        ("ledger_missing_k51a_row", lambda t: t.replace(
            "| `K51a` | R/H | manifest + K54a |\n", "", 1),
         "missing retired K51a ledger row"),
        ("prose_replacement_k51a", lambda t: replace_coverage_prose(
            t, "(94 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
            "(94 file rows plus seed-chain link) with its one-to-one replacement `K51a`"),
         "active replacement prose uses retired K51a"),
        ("ledger_retired_k50a", lambda t: t.replace(
            "| `K50a` | R/H | manifest + K54a |",
            "| `K50a` | R/H | manifest + K50a |", 1),
         "K50a ledger row lacks manifest + K54a replacement"),
        ("ledger_other_k50a", lambda t: t.replace(
            "| `K1a` | R/H | manifest + K54a |",
            "| `K1a` | R/H | manifest + K50a |", 1),
         "ledger replacement uses retired K50a: K1a"),
        ("ledger_missing_k50a_row", lambda t: t.replace(
            "| `K50a` | R/H | manifest + K54a |\n", "", 1),
         "missing retired K50a ledger row"),
        ("prose_replacement_k50a", lambda t: replace_coverage_prose(
            t, "(92 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
            "(92 file rows plus seed-chain link) with its one-to-one replacement `K50a`"),
         "active replacement prose uses retired K50a"),
        ("ledger_retired_k49a", lambda t: t.replace(
            "| `K49a` | R/H | manifest + K54a |",
            "| `K49a` | R/H | manifest + K49a |", 1),
         "K49a ledger row lacks manifest + K54a replacement"),
        ("ledger_other_k49a", lambda t: t.replace(
            "| `K1a` | R/H | manifest + K54a |",
            "| `K1a` | R/H | manifest + K49a |", 1),
         "ledger replacement uses retired K49a: K1a"),
        ("ledger_missing_k49a_row", lambda t: t.replace(
            "| `K49a` | R/H | manifest + K54a |\n", "", 1),
         "missing retired K49a ledger row"),
        ("prose_replacement_k49a", lambda t: replace_coverage_prose(
            t, "(92 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
            "(92 file rows plus seed-chain link) with its one-to-one replacement `K49a`"),
         "active replacement prose uses retired K49a"),
        ("ledger_retired_k48a", lambda t: t.replace(
            "| `K48a` | R/H | manifest + K54a |",
            "| `K48a` | R/H | manifest + K48a |", 1),
         "K48a ledger row lacks manifest + K54a replacement"),
        ("ledger_other_k48a", lambda t: t.replace(
            "| `K1a` | R/H | manifest + K54a |",
            "| `K1a` | R/H | manifest + K48a |", 1),
         "ledger replacement uses retired K48a: K1a"),
        ("ledger_missing_k48a_row", lambda t: t.replace(
            "| `K48a` | R/H | manifest + K54a |\n", "", 1),
         "missing retired K48a ledger row"),
        ("prose_replacement_k48a", lambda t: replace_coverage_prose(
            t, "(91 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
            "(91 file rows plus seed-chain link) with its one-to-one replacement `K48a`"),
         "active replacement prose uses retired K48a"),
        ("ledger_retired_k47a", lambda t: t.replace(
            "| `K47a` | R/H | manifest + K54a |",
            "| `K47a` | R/H | manifest + K47a |", 1),
         "K47a ledger row lacks manifest + K54a replacement"),
        ("ledger_other_k47a", lambda t: t.replace(
            "| `K1a` | R/H | manifest + K54a |",
            "| `K1a` | R/H | manifest + K47a |", 1),
         "ledger replacement uses retired K47a: K1a"),
        ("ledger_missing_k47a_row", lambda t: t.replace(
            "| `K47a` | R/H | manifest + K54a |\n", "", 1),
         "missing retired K47a ledger row"),
        ("prose_replacement_k47a", lambda t: replace_coverage_prose(
            t, "(82 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
            "(82 file rows plus seed-chain link) with its one-to-one replacement `K47a`"),
         "active replacement prose uses retired K47a"),
        ("ledger_other_k46a", lambda t: t.replace(
            "| `K1a` | R/H | manifest + K54a |",
            "| `K1a` | R/H | manifest + K46a |", 1),
         "ledger replacement uses retired K46a: K1a"),
        ("prose_replacement_k46a", lambda t: replace_coverage_prose(
            t, "(82 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
            "(82 file rows plus seed-chain link) with its one-to-one replacement `K46a`"),
         "active replacement prose uses retired K46a"),
        ("layer1_missing_k54", layer1_without_k54,
         "layer 1 missing k54 STOP record-only statement"),
        ("ledger_retired_k53a", lambda t: t.replace(
            "| `K53a` | R/H | manifest + K54a |",
            "| `K53a` | R/H | manifest + K53a |", 1),
         "K53a ledger row lacks manifest + K54a replacement"),
        ("ledger_other_k53a", lambda t: t.replace(
            "| `K1a` | R/H | manifest + K54a |",
            "| `K1a` | R/H | manifest + K53a |", 1),
         "ledger replacement uses retired K53a: K1a"),
        ("ledger_missing_k53a_row", lambda t: t.replace(
            "| `K53a` | R/H | manifest + K54a |\n", "", 1),
         "missing retired K53a ledger row"),
        ("prose_replacement_k53a", lambda t: replace_coverage_prose(
            t, "(95 file rows plus seed-chain link) with its one-to-one replacement `K54a`",
            "(95 file rows plus seed-chain link) with its one-to-one replacement `K53a`"),
         "active replacement prose uses retired K53a"),
    )
    for name, mutate, expect in arch_faults:
        mutated = mutate(arch_text)
        if mutated == arch_text:
            fail(f"self-test arch {name} mutation did not change text")
        try:
            check_arch_text(mutated)
        except PolicyError as exc:
            if expect not in str(exc):
                fail(f"self-test arch {name} diagnostic differs: {exc}")
        else:
            fail(f"self-test arch {name} accepted stale architecture state")
    return 3 + len(arch_faults)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    try:
        if args.self_test:
            faults = self_test(root)
            print(f"GATE ARCHITECTURE POLICY SELFTEST OK: faults={faults}")
            return
        tokens = validate(root)
        print(f"GATE ARCHITECTURE POLICY OK: tokens={tokens} retired_arms_rejected=yes")
    except PolicyError as exc:
        print(f"GATE ARCHITECTURE POLICY FAIL: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
