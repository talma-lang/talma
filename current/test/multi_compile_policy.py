#!/usr/bin/env python3
"""Static and report policy checker for the talma_k54 tier.

Checks current/MULTI_COMPILE_BASELINE.md sections and required tokens, the
exact replacement T-C3 target wording in docs/PERFORMANCE_MILESTONE.md, the
absence of an active T-C4 row and old magic-number target cells, the carried
F049/F070 fields in docs/FINDINGS.md, persistent-state enumeration, instrument
limits, and falsifier. With --validate-report it validates a rendered
multi-compile report from current/test/multi_compile.py: cycle arithmetic,
live deltas, positive allocation, output equality, zero invalid/double frees,
peak and spread fields, named Valgrind result or skip, persistent state, and
OUTCOME T-C3=not met, rejecting any positive met claim. Reads static files or
one report; performs no timing and no measurement writes.
"""

import argparse
import pathlib
import re
import sys

BASELINE = "current/MULTI_COMPILE_BASELINE.md"
MILESTONE = "docs/PERFORMANCE_MILESTONE.md"
FINDINGS = "docs/FINDINGS.md"
REPLACEMENT_TARGET = (
    "After one warm-up compile, every subsequent in-process compile of the "
    "fixed input returns live blocks and live requested bytes to the "
    "post-warm-up baseline with zero per-cycle growth; peak requested bytes "
    "return to the post-warm-up value and peak RSS does not grow above the "
    "recorded same-binary control spread; every cycle emits byte-identical "
    "CLIF; no invalid free, double-free, or invalid access occurs in the "
    "multi-compile path; every measured cycle performs positive allocation "
    "(malloc count delta > 0 and requested-byte delta > 0); and persistent "
    "compiler state is enumerated in `current/MULTI_COMPILE_BASELINE.md` and "
    "bounded separately."
)
REVISED_FALSIFIER = (
    "measured live-block or live-requested-byte growth on any post-warm-up cycle, "
    "cycle output differing from cycle 1 or from the production compiler output, "
    "peak requested-byte growth or peak RSS growth above the recorded same-binary control spread, "
    "zero allocation on a measured cycle, free count exceeding malloc count, "
    "invalid free/double-free/invalid access reported, missing persistent-state enumeration, "
    "or a target marked met without the recorded command and conditions under the protocol"
)
OLD_MAGIC_STRINGS = (
    "live at or below 1000",
    "malloc greater than free",
    "at or above 3600000",
)
BASELINE_SECTIONS = (
    "# Multi-compile steady-state baseline",
    "## Status and target revision",
    "## Fixed input and driver pass sequence",
    "## Persistent compiler state enumeration",
    "## Conditions and commands",
    "## Measured baseline series",
    "## Instrument limits",
    "## Falsifier",
    "## talma_k20 candidate 1 growth release baseline",
    "## talma_k21 output and source-buffer release baseline",
    "## talma_k22 invalid-read guard-fix multi-compile baseline",
    "## talma_k23 live-heap classification baseline",
    "## talma_k24 vt_tables release multi-compile baseline",
    "## talma_k25 borrow-signature release multi-compile baseline",
    "## talma_k26 borrow-signature list release multi-compile baseline",
    "## talma_k27 readAll tuple release multi-compile baseline",
    "## talma_k28 mlTryReadZ tuple release multi-compile baseline",
    "## talma_k37 stored loader record tuple cell release multi-compile baseline",
    "## talma_k38 loader allocation record release multi-compile baseline",
    "## talma_k40 mlLoadProgram return tuple release multi-compile baseline",
    "## talma_k41 per-module localAll pair and list release multi-compile baseline",
    "## talma_k42 loader root and include-dir pair and list release multi-compile baseline",
    "## talma_k43 loader context internal-list release multi-compile baseline",
    "## talma_k44 L2 byte-induction fill peephole",
    "## talma_k45 L4 STOP record and json_filter profiling tier",
    "## talma_k46 T-W3 append-copy unroll peephole",
    "## talma_k47 T-W3 literal-match lowering",
    "## talma_k48 STOP record and latency-bound analysis",
    "## talma_k49 T-W3 combined lowering",
    "## talma_k50 STOP record and root-cause analysis",
    "## talma_k51 immediate-parent compiler benchmark policy",
    "## talma_k52 gate-cost reduction",
    "## talma_k53 layout-sensitivity policy tier",
    "## talma_k54 record-only STOP tier",
)
K40_BASELINE_TOKENS = (
    'talma_k40', 'caller-owned mlLoadProgram return tuple release', 'mlLoadProgram return tuple release',
    'tiers/talma_k39/', 'copy identity 84/84', '84 pinned sha256 rows', '93 retained tiers',
    '85 files', '1 changed compiler-source file', '18 unchanged compiler source files',
    '19 compiler source files', 'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/lib/cmp/loader.talma',
    '1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609',
    'current/test/multi_compile_driver.talma',
    '5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec',
    'current/test/loader_return_tuple_release.py', 'K40 RELEASE OK', 'K40a', 'B-LOADER-RETURN-TUPLE',
    'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md', 'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py', 'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py', 'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py', 'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    '1366982', 'dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae',
    '1367066', '28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce',
    '1365668', '14f518ccad80d6a707a72f45493b5894eab2cb8dbfdefcea564b858eb0d9ac13',
    'clif_A != clif_B', 'clif_A == clif_B == clif_C == current/frozen.clif',
    'mlLoadProgram', '1/32', '0/0', 'mlPair', '8,267/132,272', '8,269/132,304',
    'mlAlloc', 'stored rows remain 0/0', '1 block / 32 bytes',
    'removed_caller_free', 'removed_driver_free', 'double_free', 'before_read',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790', '16491',
    '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3', '28336',
    '1/1', '21/5', '30811/52', '0 errors from 0 contexts', '--leak-check=no',
    'leak-check trigger', 'no leak cleanliness is claimed', 'single-input limitation',
    'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma',
    'current/test/k11_inline_probe.talma', 'pre-cleanup snapshot', 'no post-cleanup snapshot',
    '0.190886', '0.177739', '-6.89%', '+57856.36%', 'self-compile free',
    'no compiler pass or translation rule changed', 'no non-free metric above 10%',
    'OUTCOME T-C3=not met', 'no target is marked met', 'T-C3 is not met',
    'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved',
    'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis',
    'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena', 'no timing threshold', 'no CI timing assertion',
    'no workload rerun in k40', 'k31 workload record preserved',
)
K41_CORE_TOKENS = (
    'talma_k41', 'per-module localAll pair and list release', 'localAll pair and list release',
    'tiers/talma_k40/', 'copy identity 85/85', '85 pinned sha256 rows', '94 retained tiers',
    '86 files', '1 changed compiler-source file', '18 unchanged compiler source files',
    '19 compiler source files', 'current/lib/cmp/loader.talma',
    '238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5',
    '1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/test/multi_compile_driver.talma',
    '5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec',
    'current/test/loader_local_pairs_release.py', 'K41 RELEASE OK', 'K41a', 'B-LOADER-LOCAL-PAIRS',
    'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md', 'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py', 'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py', 'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py', 'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    '1367066', '28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce',
    '1368403', 'db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df',
    '1367005', '51d896f60f3b78081e52ff01cd8108b6c65a7f768d5dde6279d8ee8742003b69',
    'clif_A != clif_B', 'clif_A == clif_B == clif_C == current/frozen.clif',
    'mlPair', '8,269/132,304', '6,634/106,144',
    'listNew', '195,598/5,803,184', '195,844/5,810,360',
    'listGrow', '7,372/2,062,784', '7,356/2,043,520',
    'mlLoadProgram', '0/0', 'mlAlloc', 'stored rows remain 0/0',
    '1,645/26,320', '38/19,880', '1,683/46,200', '20/488', '18/19392',
    'removed_pair_frees', 'removed_list_frees', 'removed_both', 'double_free', 'before_read',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790', '16491',
    '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3', '28336',
    '19/1', '21/5', '30811/52', '0 errors from 0 contexts', '--leak-check=no',
    'leak-check trigger', 'no leak cleanliness is claimed', 'single-input limitation',
    'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma',
    'current/test/k11_inline_probe.talma', 'pre-cleanup snapshot', 'no post-cleanup snapshot',
    '0.224035', '0.211851', '-5.44%', '+60949.09%', 'self-compile free',
    'no compiler pass or translation rule changed', 'no non-free metric above 10%',
    'OUTCOME T-C3=not met', 'no target is marked met', 'T-C3 is not met',
    'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved',
    'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis',
    'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena', 'no timing threshold', 'no CI timing assertion',
    'no workload rerun in k41', 'k31 workload record preserved',
    'local_all_ownership', 'mod + 72', 'mlFreeLocalPairsList', 'mlPushLocalThen', 'mlModNew',
    '`mlParseCliArgs` include-dir pairs', 'mlFinishRoot', 'mlEnvAdd', 'mlTypeParamEnvGo',
    'raw_buf_list', 'raw_tuple_scratch', 'other_raw', 'transmutes', 'ctNameCell',
)
K41_BASELINE_TOKENS = K41_CORE_TOKENS

K42_CORE_TOKENS = (
    'talma_k42', 'loader root and include-dir pair and list release',
    'root and include-dir pair and list release', 'tiers/talma_k41/', 'copy identity 86/86',
    '86 pinned sha256 rows', '95 retained tiers', '87 files', '1 changed compiler-source file',
    '18 unchanged compiler source files', '19 compiler source files',
    'current/lib/cmp/loader.talma',
    '2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d',
    '238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/test/multi_compile_driver.talma',
    '5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec',
    'current/test/loader_root_pairs_release.py', 'K42 RELEASE OK', 'K42a', 'B-LOADER-ROOT-PAIRS',
    'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md', 'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py', 'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py', 'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py', 'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py', '1368403',
    'db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df', '1369806',
    'cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a', '1368408',
    'd22489e6506be7ca5a79325245c24ce478abb8f4330eec4b5f0cc4a5839e6c41', 'clif_A != clif_B',
    'clif_A == clif_B == clif_C == current/frozen.clif', 'mlPair', '6,634/106,144', '6,640/106,240',
    'listNew', '195,844/5,810,360', '196,112/5,817,984', 'listGrow', '7,356/2,043,520',
    '7,358/2,043,648', 'mlLoadProgram', '0/0', 'mlAlloc', 'stored rows remain 0/0', '6/208', '2/32',
    '2/88', '6 blocks / 208 bytes', 'removed_pair_frees', 'removed_idirs_list_free',
    'removed_roots_list_free', 'removed_all', 'double_free', 'before_read',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790', '16491',
    '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3', '28336', '2/1', '1/1',
    '21/5', '30811/52', '0 errors from 0 contexts', '--leak-check=no', 'leak-check trigger',
    'no leak cleanliness is claimed', 'single-input limitation',
    'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma',
    'current/test/k11_inline_probe.talma', 'pre-cleanup snapshot', 'no post-cleanup snapshot',
    '0.192757', '0.175919', '-8.74%', '+60996.36%', 'self-compile free',
    'no compiler pass or translation rule changed', 'no non-free metric above 10%',
    'OUTCOME T-C3=not met', 'no target is marked met', 'T-C3 is not met', 'rows=79', 'closure:3',
    'F049', 'F070', 'carried', 'F079', 'resolved', 'candidate 2 slice 2',
    'non-escaping transient builders', 'escape analysis', 'explicitly deferred',
    'remaining-debt note', 'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena', 'no timing threshold', 'no CI timing assertion',
    'no workload rerun in k42', 'k31 workload record preserved', 'root_pairs_ownership',
    'mlFreeRootPairsGo', 'mlFreeListStateAndBacking', 'mlAppendPairs', 'mlParseCliArgs',
    'mlFinishRoot', 'mlFreeContextRecord', 'mlEnvAdd', 'mlTypeParamEnvGo', 'mlPushCopy',
    'raw_buf_list', 'raw_tuple_scratch', 'other_raw', 'transmutes', 'ctNameCell',
)
K42_BASELINE_TOKENS = K42_CORE_TOKENS
K43_CORE_TOKENS = (
    'talma_k43', 'loader context internal-list release', 'context internal-list release',
    'tiers/talma_k42/', 'copy identity 87/87', '87 pinned sha256 rows',
    '96 retained tiers', '88 files', '1 changed compiler-source file',
    '18 unchanged compiler source files', '19 compiler source files',
    'current/lib/cmp/loader.talma',
    '711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc',
    '2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/test/multi_compile_driver.talma',
    '5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec',
    'current/test/loader_context_lists_release.py', 'K43 RELEASE OK', 'K43a',
    'B-LOADER-CONTEXT-LISTS', 'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md', 'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py', 'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py', 'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py', 'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py', '1369806',
    'cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a', '1370177',
    'a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef', '1368779',
    'f74f9203d6d05182409420cc2a6ff33960e1afb7aa97a8e7c8820124310f0167', 'clif_A != clif_B',
    'clif_A == clif_B == clif_C == current/frozen.clif', 'mlPair', '6,640/106,240',
    'listNew', '196,112/5,817,984', '196,251/5,822,112', 'listGrow', '7,358/2,043,648',
    '7,355/2,043,008', 'mlLoadProgram', '0/0', 'mlAlloc', 'stored rows remain 0/0',
    '8/864', '4/560', '4/304', '2/48', '2/512', '3/176', '1/128', '5/224', '3/640',
    '8 blocks / 864 bytes', 'removed_loaded_order_list_frees',
    'removed_ext_forms_list_frees', 'removed_all', 'double_free', 'before_read',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790', '16491',
    '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3', '28336', '3/3',
    '22/6', '21/5', '30811/52', '0 errors from 0 contexts', '--leak-check=no',
    'leak-check trigger', 'no leak cleanliness is claimed', 'single-input limitation',
    'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma',
    'current/test/k11_inline_probe.talma', 'pre-cleanup snapshot',
    'no post-cleanup snapshot', '0.192666', '0.178312', '-7.45%', '+61010.91%',
    'self-compile free', 'no compiler pass or translation rule changed',
    'no non-free metric above 10%', 'OUTCOME T-C3=not met', 'no target is marked met',
    'T-C3 is not met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079',
    'resolved', 'candidate 2 slice 2', 'non-escaping transient builders',
    'escape analysis', 'explicitly deferred', 'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena', 'no timing threshold', 'no CI timing assertion',
    'no workload rerun in k43', 'k31 workload record preserved', 'context_lists_ownership',
    'mlFreeContextRecord', 'mlFreeListStateAndBacking', 'mlReleaseStoredRecords',
    'mlReleaseAllocRecords', 'mlFreeStoredCells', 'mlCtxNew', 'mlEnvAdd',
    'mlTypeParamEnvGo', 'mlPushCopy', 'raw_buf_list', 'raw_tuple_scratch', 'other_raw',
    'transmutes', 'ctNameCell', '8/416', '8/384',
)

K44_CORE_TOKENS = (
    'talma_k44',
    'L2 byte-induction fill peephole',
    'byte-induction fill peephole',
    'tiers/talma_k43/',
    'copy identity 88/88',
    '88 pinned sha256 rows',
    '97 retained tiers',
    '89 files',
    '1 changed compiler-source file',
    '18 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    '1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc',
    '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/test/byte_induction_fill.py',
    'K44 BYTE-INDUCTION OK',
    'K44a',
    'B-BYTE-INDUCTION-FILL',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py',
    'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    '1370177',
    'a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef',
    '1408892',
    '6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    '21193',
    '21211',
    '4007',
    '3999',
    '688',
    '706',
    '0.170755',
    '0.139730',
    '-18.17%',
    '0.095306',
    '1.47x',
    '0.67x',
    '0.200397',
    '0.183567',
    '-8.40%',
    '+61909.09%',
    'self-compile free',
    'no non-free metric above 10%',
    'T-W1',
    'c2_masked_accumulator',
    'band_retained',
    'constant_entry_index',
    'full_width_band_removed',
    'leak-check=no',
    'no leak cleanliness is claimed',
    'no timing threshold',
    'no CI timing assertion',
    '2026-12-25',
    'refuted masked accumulator',
    'target-independent CLIF',
    'linux-glibc-x86_64',
    'linux-glibc-aarch64',
    'aarch64 execution is not measured on the x86_64 host',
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
    'no committed workload record rewrite in k44', 'matched parent/child literal_search rerun is recorded',
    'k31 workload record preserved',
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
K45_BASELINE_TOKENS = K45_CORE_TOKENS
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
K46_BASELINE_TOKENS = K46_CORE_TOKENS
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
K47_BASELINE_TOKENS = K47_CORE_TOKENS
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
K48_BASELINE_TOKENS = K48_CORE_TOKENS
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

K50_BASELINE_TOKENS = K50_CORE_TOKENS
K51_BASELINE_TOKENS = K51_CORE_TOKENS
K52_BASELINE_TOKENS = K52_CORE_TOKENS
K53_BASELINE_TOKENS = K53_CORE_TOKENS
K54_BASELINE_TOKENS = K54_CORE_TOKENS
K49_BASELINE_TOKENS = K49_CORE_TOKENS
K44_BASELINE_TOKENS = K44_CORE_TOKENS
K43_BASELINE_TOKENS = K43_CORE_TOKENS
K38_BASELINE_TOKENS = (
    "talma_k38", "loader allocation record release", "tiers/talma_k37/",
    "copy identity 83/83", "83 pinned sha256 rows", "91 retained tiers", "84 files",
    "1 changed compiler-source file", "current/lib/cmp/loader.talma",
    "1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609",
    "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a",
    "current/test/loader_alloc_records_release.py", "K38 RELEASE OK",
    "1366982", "dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae",
    "24/1984", "1/120", "22/1760", "1/104", "80/6504", "87/7064",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790", "16491",
    "zero invalid free and zero double free", "series_identical=yes",
    "fault_per_cycle_malloc_equality=yes", "OUTCOME T-C3=not met",
    "pre-cleanup snapshot", "no post-cleanup snapshot",
    "F049", "F070", "carried", "F079", "resolved", "closure:3", "rows=79",
    "candidate 2 slice 2", "candidate 3 root-drop implementation has not started",
    "no timing threshold", "no CI timing assertion",
)
K37_BASELINE_TOKENS = (
    "talma_k37", "stored loader record tuple cell release", "tiers/talma_k36/",
    "copy identity 82/82", "82 pinned sha256 rows", "90 retained tiers", "83 files",
    "1 changed compiler-source file", "current/lib/cmp/loader.talma",
    "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a",
    "current/test/loader_stored_records_release.py", "K37 RELEASE OK",
    "1364180", "1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e",
    "6/120", "0/0", "3/48", "3/72",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790", "16491",
    "zero invalid free and zero double free", "series_identical=yes",
    "fault_per_cycle_malloc_equality=yes", "OUTCOME T-C3=not met",
    "F049", "F070", "carried", "F079", "resolved", "closure:3", "rows=79",
    "candidate 2 slice 2", "candidate 3 root-drop implementation has not started",
    "no timing threshold", "no CI timing assertion",
)

K22_BASELINE_TOKENS = (
    "talma_k22", "talma_k21", "tiers/talma_k21/", "copy identity 73/73",
    "73 pinned sha256 rows", "75 retained tiers", "76 files",
    "current/INVALID_READ_TRIAGE.md",
    "current/test/k22_valgrind_triage.py",
    "current/test/k22_valgrind_policy.py",
    "K22 VALGRIND TRIAGE OK", "K22 INVALID READ POLICY OK",
    "1357044",
    "c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0",
    "1355646",
    "618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334",
    "30772 errors from 52 contexts", "30811 errors from 52 contexts",
    "0 errors from 0 contexts", "63 errors from 5 contexts",
    "2474395", "9276", "2465119", "89077216", "7688592", "81388624",
    "2478444", "9296", "2469148", "89205616", "7689232", "81516384",
    "16491",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "OUTCOME T-C3=not met",
    "reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread",
    "27171", "62", "27109", "190197", "464", "189733",
    "162624", "5075568",
    "F049", "F070", "carried", "F079", "resolved", "closure:3", "rows=79",
)
K23_BASELINE_TOKENS = (
    "talma_k23", "tiers/talma_k22/", "copy identity 76/76",
    "76 pinned sha256 rows", "76 retained tiers", "78 files",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/test/k23_heap_classification.py",
    "K23 HEAP CLASSIFICATION OK",
    "0 changed compiler-source files", "unchanged seed",
    "1357044",
    "c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0",
    "2478444", "9296", "2469148", "89205616", "7689232", "81516384",
    "69 size classes", "168 caller symbols",
    "unknown_blocks=0 unknown_bytes=0",
    "377239", "14857960", "2091909", "66658424",
    "18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)",
    "OUTCOME T-C3=not met", "no target is marked met",
    "F049", "F070", "carried", "F079", "resolved",
    "closure:3", "rows=79",
)
K24_BASELINE_TOKENS = (
    "talma_k24", "tiers/talma_k23/", "copy identity 78/78",
    "78 pinned sha256 rows", "77 retained tiers", "80 files",
    "current/test/k24_release.py",
    "K24 RELEASE OK",
    "1358090",
    "7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1",
    "1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16",
    "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c",
    "2478444", "9296", "2469148", "89205616", "7689232", "81516384",
    "2480936", "9354", "2471582", "89288864", "7692632", "81596232",
    "55 blocks", "3080 bytes", "0 blocks / 0 bytes",
    "18 `current/lib/cmp/*.talma` modules, 17 others plus `base.talma`",
    "OUTCOME T-C3=not met", "no target is marked met",
    "candidate 2 slice 2",
    "candidate 3 root-drop implementation has not started",
    "F049", "F070", "carried", "F079", "resolved",
    "closure:3", "rows=79",
)
K25_BASELINE_TOKENS = (
    "talma_k25", "tiers/talma_k24/", "copy identity 80/80",
    "80 pinned sha256 rows", "78 retained tiers", "82 files",
    "current/test/k25_release.py", "K25 RELEASE OK",
    "1359508",
    "a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90",
    "819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a",
    "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
    "2480936", "9354", "2471582", "89288864", "7692632", "81596232",
    "2484236", "11714", "2472522", "89395592", "7771896", "81623696",
    "48", "1432", "47", "1200", "232",
    "single-input limitation", "current/test/k14_select_probe.talma",
    "0 errors from 0 contexts", "OUTCOME T-C3=not met",
    "no target is marked met", "candidate 2 slice 2",
    "candidate 3 root-drop implementation has not started",
    "F049", "F070", "carried", "F079", "resolved",
    "closure:3", "rows=79",
)
K26_BASELINE_TOKENS = (
    "talma_k26", "tiers/talma_k25/", "copy identity 82/82",
    "82 pinned sha256 rows", "79 retained tiers", "84 files",
    "current/test/k26_release.py", "K26 RELEASE OK",
    "1359822",
    "eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed",
    "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77",
    "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
    "2484236", "11714", "2472522", "89395592", "7771896", "81623696",
    "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
    "4/536", "2/280", "2/256",
    "fault_per_cycle_malloc_equality=yes",
    "single-input limitation", "current/test/k14_select_probe.talma",
    "0 errors from 0 contexts", "OUTCOME T-C3=not met",
    "no target is marked met", "candidate 2 slice 2",
    "candidate 3 root-drop implementation has not started",
    "F049", "F070", "carried", "F079", "resolved",
    "closure:3", "rows=79",
)
K27_BASELINE_TOKENS = (
    "talma_k27", "tiers/talma_k26/", "copy identity 84/84",
    "84 pinned sha256 rows", "80 retained tiers", "86 files",
    "current/test/k27_release.py", "K27 RELEASE OK",
    "1359982",
    "7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c",
    "23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7",
    "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54",
    "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77",
    "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
    "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c",
    "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
    "2486446", "11738", "2474708", "89470584", "7798448", "81672136",
    "1/16", "0/0",
    "stdin", "280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985", "15441",
    "fault_per_cycle_malloc_equality=yes",
    "single-input limitation", "current/test/k14_select_probe.talma",
    "0 errors from 0 contexts", "OUTCOME T-C3=not met",
    "no target is marked met", "candidate 2 slice 2",
    "candidate 3 root-drop implementation has not started",
    "F049", "F070", "carried", "F079", "resolved",
    "closure:3", "rows=79",
)
K28_BASELINE_TOKENS = (
    "talma_k28",
    "tiers/talma_k27/",
    "copy identity 86/86",
    "86 pinned sha256 rows",
    "81 retained tiers",
    "88 files",
    "current/test/k28_release.py",
    "K28 RELEASE OK",
    "1360245",
    "fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7",
    "399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728",
    "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54",
    "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77",
    "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
    "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c",
    "2486446",
    "11738",
    "2474708",
    "89470584",
    "7798448",
    "81672136",
    "2488148",
    "11777",
    "2476371",
    "89532712",
    "7799496",
    "81733216",
    "37/888",
    "0/0",
    "1/24",
    "19/456",
    "18/432",
    "stdin",
    "280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985",
    "15441",
    "fault_per_cycle_malloc_equality=yes",
    "single-input limitation",
    "current/test/k14_select_probe.talma",
    "stdin control",
    "0 errors from 0 contexts",
    "OUTCOME T-C3=not met",
    "no target is marked met",
    "candidate 2 slice 2",
    "candidate 3 root-drop implementation has not started",
)
K21_BASELINE_TOKENS = (
    "talma_k21", "talma_k20", "tiers/talma_k20/", "copy identity 71/71",
    "71 pinned sha256 rows", "74 previous retained tiers", "73 files",
    "current/OWNERSHIP_RELEASE.md",
    "current/test/k21_release.py",
    "current/test/k21_release_policy.py", "K21 RELEASE POLICY OK",
    "1354548",
    "46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3",
    "12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7",
    "51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb",
    "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54",
    "clif_A == clif_B == clif_C == current/frozen.clif",
    "clif_A != clif_B", "1353150",
    "af1ee3d94e6d297a68bfd64040d8e151504734641a9a40c82ea5d020040b2585",
    "mlFreeOutputBuffer", "mlFreeSourceBuffers", "readAllGo",
    "output buffer", "source buffer",
    "26 blocks", "3735856", "5 blocks", "98416",
    "2468146", "9239", "2458907", "88876856", "3952256", "84924600",
    "2474395", "9276", "2465119", "89077216", "7688592", "81388624",
    "2097176", "1638680",
    "27171", "62", "27109", "987768", "43424", "944344",
    "54342", "129", "54213", "190197", "464", "189733",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "16491", "63 errors from 5 contexts", "OUTCOME T-C3=not met",
    "no target is marked met",
    "0.185792", "0.171022", "-7.95%", "+16765.45%", "self-compile free",
    "F049", "F070", "carried", "F079", "resolved", "closure:3", "rows=79",
    "no timing threshold", "no CI timing assertion",
)
BASELINE_TOKENS = (
    "talma_k19", "talma_k18", "tiers/talma_k18/", "copy identity 62/62",
    "62 pinned sha256 rows", "72 previous retained tiers", "67 files",
    "791eacca6a482a0f22971a2c8311e1f7ab39025a",
    "current/test/multi_compile_driver.talma",
    "current/test/multi_compile_mark.c",
    "current/test/multi_compile.py",
    "current/MULTI_COMPILE_BASELINE.md",
    "current/test/k14_select_probe.talma",
    "c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2",
    "current/frozen.clif", "1351823",
    "9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc",
    "current/src/compiler.talma",
    "04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212",
    "mlLoadProgram", "expandDataDecls", "monoForms", "lowerStringLits",
    "formsUseView", "formsUseS3", "formsUseFmt", "injectRcPrelude",
    "injectStrPrelude", "injectViewPrelude", "injectUtf8Prelude",
    "injectFmtPrelude", "appendDropWalkers", "elaborate", "unrollDefns",
    "captureRewriteDefns", "inlineLeafCalls", "liftLambdas", "typeCheck",
    "bufNew", "cwMake", "emitProgram", "sumAcc", "dead self-test",
    "mlDiagState", "16 bytes", "Read-only module `(bytes ...)` data",
    "Driver scalar locals", "addrOf",
    "other per-cycle residual allocation is growth",
    "No numeric bound is used as a per-cycle allowance",
    "T-C3", "not met", "no target is marked met",
    "one warm-up", "N=6", "4 GB compile vmem", "60 s compile cap",
    "32 GB run vmem", "60 s run cap", "LC_ALL=C",
    "fixed-length scratch root", "LD_PRELOAD", "libc `malloc`/`free`",
    "cannot see non-libc storage", "overreads",
    "`--leak-check=no`", "cannot assert leak cleanliness",
    "ru_maxrss", "two independent driver runs",
    "27169", "987664", "54338", "1975328", "163014", "5925984",
    "190183", "6913648", "42804", "248",
    "Valgrind", "63 errors from 5 contexts", "invalid_access=reported",
    "Falsifier",
    "talma_k20", "talma_k19", "tiers/talma_k19/", "copy identity 67/67",
    "67 pinned sha256 rows", "73 previous retained tiers", "71 files",
    "current/OWNERSHIP_RELEASE.md", "K20 GROWTH POLICY OK",
    "3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667",
    "1351978",
    "70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240",
    "clif_A == clif_B == clif_C == current/frozen.clif",
    "clif_A != clif_B", "1350580",
    "8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92",
    "27107", "189749", "162642", "5665440", "434", "43424",
    "2468649", "2468593", "88864584", "2468146", "9239", "2458907",
    "88876856", "3952256", "84924600", "9180", "9183",
    "OUTCOME T-C3=not met", "no target is marked met",
)
FINDINGS_REQUIRED = (
    "current/BUFFER_RELEASE_PROPOSAL.md",
    "current/test/multi_compile_driver.talma",
    "current/test/multi_compile.py",
    "current/MULTI_COMPILE_BASELINE.md",
    "instrument limits", "falsifier", "T-C3", "not met",
    "no target is marked met",
    "long-lived compiler ownership",
)
CYCLE_FIELDS = (
    "malloc", "free", "live", "live_delta", "malloc_delta",
    "requested_bytes", "requested_delta", "freed_requested_bytes",
    "live_requested_bytes", "live_bytes_delta", "peak_requested_bytes",
    "peak_rss_kib", "invalid_free", "double_free", "out_sha256",
    "out_bytes", "live_ok", "free_ok", "requested_ok", "allocated_ok",
    "out_eq_prod", "out_eq_cycle1",
)
REQUIRED_LINES = (
    "CONDITIONS", "INPUT", "PERSISTENT_STATE", "CYCLE 0", "CYCLE 1",
    "CYCLE 2", "CYCLE 3", "CYCLE 4", "CYCLE 5", "CYCLE 6",
    "OUTPUT_EQUALITY", "VALIDITY", "SPREAD", "RERUN", "VALGRIND",
    "OUTCOME", "INSTRUMENT_LIMITS",
)
MET_CLAIM_PATTERN = re.compile(
    r"(?i)\bT-C3\b[^\n]{0,80}\b(?:is|are|was|were)\s+(?:now\s+)?met\b"
    r"|\bOUTCOME\s+T-C3\s*=\s*met\b"
    r"|\bT-C3\s+met\b"
)


def fail(message):
    print(f"MULTI_COMPILE POLICY FAIL: {message}")
    sys.exit(1)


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


def parse_findings(text):
    lines = text.splitlines()
    header = None
    header_index = None
    for index, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if "id" in cells and "closure criterion" in cells:
            header = cells
            header_index = index
            break
    if header is None:
        fail("docs/FINDINGS.md missing register table")
    rows = []
    for line in lines[header_index + 2:]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != len(header):
            fail("docs/FINDINGS.md row cell count differs from header")
        rows.append(dict(zip(header, cells)))
    return rows


def check_static(root):
    baseline = read(root, BASELINE)
    for section in BASELINE_SECTIONS:
        count = baseline.count(section + "\n")
        if count != 1:
            fail(f"baseline section {section} count is {count} expected 1")
    order = [baseline.index(section + "\n") for section in BASELINE_SECTIONS]
    if order != sorted(order):
        fail("baseline sections are not in order")
    require_tokens(BASELINE, baseline, BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, (REPLACEMENT_TARGET,))
    require_tokens(BASELINE, baseline, K21_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K22_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K23_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K24_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K25_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K26_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K27_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K28_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K37_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K38_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K40_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K41_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K42_BASELINE_TOKENS)
    require_tokens(BASELINE, baseline, K43_BASELINE_TOKENS)
    k22 = root / "tiers" / "talma_k22"
    k23 = root / "tiers" / "talma_k23"
    k24 = root / "tiers" / "talma_k24"
    k25 = root / "tiers" / "talma_k25"
    if k22.is_dir():
        for rel in ["src/compiler.talma", "frozen.clif"] + [
            f"lib/cmp/{p.name}" for p in sorted((k22 / "lib" / "cmp").glob("*.talma"))
        ]:
            try:
                if (k23 / rel).read_bytes() != (k22 / rel).read_bytes():
                    fail(f"k23 source/seed identity differs from tiers/talma_k22/{rel}")
            except OSError as exc:
                fail(f"cannot compare k23 source/seed identity for {rel}: {exc}")
    if k23.is_dir() and k24.is_dir():
        k24_changed = set()
        for rel in ["src/compiler.talma"] + [
            f"lib/cmp/{p.name}" for p in sorted((k23 / "lib" / "cmp").glob("*.talma"))
        ]:
            try:
                if (k24 / rel).read_bytes() != (k23 / rel).read_bytes():
                    k24_changed.add(rel)
            except OSError as exc:
                fail(f"cannot compare k24 source/seed identity for {rel}: {exc}")
        if k24_changed != {"lib/cmp/types.talma", "src/compiler.talma"}:
            fail(f"k24 source allowlist changed files: {sorted(k24_changed)}")
        k25_changed = set()
        for rel in ["src/compiler.talma"] + [
            f"lib/cmp/{p.name}" for p in sorted((k24 / "lib" / "cmp").glob("*.talma"))
        ]:
            try:
                if (k25 / rel).read_bytes() != (k24 / rel).read_bytes():
                    k25_changed.add(rel)
            except OSError as exc:
                fail(f"cannot compare k25 source/seed identity for {rel}: {exc}")
        if k25_changed != {"lib/cmp/borrow.talma", "lib/cmp/rc.talma"}:
            fail(f"k25 source allowlist changed files: {sorted(k25_changed)}")
        k26 = root / "tiers" / "talma_k26"
        k26_changed = set()
        for rel in ["src/compiler.talma"] + [
            f"lib/cmp/{p.name}" for p in sorted((k25 / "lib" / "cmp").glob("*.talma"))
        ]:
            try:
                if (k26 / rel).read_bytes() != (k25 / rel).read_bytes():
                    k26_changed.add(rel)
            except OSError as exc:
                fail(f"cannot compare k26 source/seed identity for {rel}: {exc}")
        if k26_changed != {"lib/cmp/borrow.talma"}:
            fail(f"k26 source allowlist changed files: {sorted(k26_changed)}")
        k27 = root / "tiers" / "talma_k27"
        k27_changed = set()
        for rel in ["src/compiler.talma"] + [
            f"lib/cmp/{p.name}" for p in sorted((k26 / "lib" / "cmp").glob("*.talma"))
        ]:
            try:
                if (k27 / rel).read_bytes() != (k26 / rel).read_bytes():
                    k27_changed.add(rel)
            except OSError as exc:
                fail(f"cannot compare k27 source/seed identity for {rel}: {exc}")
        if k27_changed != {"lib/cmp/loader.talma"}:
            fail(f"k27 source allowlist changed files: {sorted(k27_changed)}")
        k28 = root / "tiers" / "talma_k28"
        k28_changed = set()
        for rel in ["src/compiler.talma"] + [
            f"lib/cmp/{p.name}" for p in sorted((k27 / "lib" / "cmp").glob("*.talma"))
        ]:
            try:
                if (k28 / rel).read_bytes() != (k27 / rel).read_bytes():
                    k28_changed.add(rel)
            except OSError as exc:
                fail(f"cannot compare k28 source/seed identity for {rel}: {exc}")
        if k28_changed != {"lib/cmp/loader.talma"}:
            fail(f"k28 source allowlist changed files: {sorted(k28_changed)}")
        if (k28 / "frozen.clif").read_bytes() == (k27 / "frozen.clif").read_bytes():
            fail("k28 frozen seed unchanged from k27 seed")
        if (root / "current" / "frozen.clif").read_bytes() == (k27 / "frozen.clif").read_bytes():
            fail("current/frozen.clif unchanged from k27 seed")

    milestone = read(root, MILESTONE)
    if MET_CLAIM_PATTERN.search(milestone):
        fail("milestone carries a positive T-C3 met claim")
    target_lines = [
        line for line in milestone.splitlines() if line.startswith("| T-C3 |")
    ]
    if len(target_lines) != 1:
        fail(f"milestone active T-C3 row count is {len(target_lines)} expected 1")
    cells = [cell.strip() for cell in target_lines[0].strip().strip("|").split("|")]
    if len(cells) != 5:
        fail(f"milestone active T-C3 row has {len(cells)} cells expected 5")
    if normalize(cells[3]) != normalize(REPLACEMENT_TARGET):
        fail("milestone active T-C3 comparison-and-goal cell differs from replacement target")
    if "under the protocol" not in cells[4]:
        fail("milestone active T-C3 falsifier missing protocol condition")
    if normalize(cells[4]) != normalize(REVISED_FALSIFIER):
        fail("milestone active T-C3 falsifier cell differs from revised falsifier")
    for cell in cells:
        for magic in OLD_MAGIC_STRINGS:
            if magic in cell:
                fail(f"milestone active T-C3 row carries old magic wording: {magic}")
    t_c4_lines = [
        line for line in milestone.splitlines() if line.startswith("| T-C4 |")
    ]
    if t_c4_lines:
        fail("milestone active target table carries a T-C4 row")
    revision_sections = (
        "### Compile-cycle steady-state target revision",
    )
    for section in revision_sections:
        count = milestone.count(section + "\n")
        if count != 1:
            fail(f"milestone section {section} count is {count} expected 1")
    if milestone.count(REPLACEMENT_TARGET) < 2:
        fail("milestone revision record missing exact replacement target wording")
    rev_start = milestone.index(
        "### Compile-cycle steady-state target revision\n"
    )
    rev_end = milestone.find("\n### ", rev_start + 1)
    revision = milestone[rev_start:] if rev_end == -1 else milestone[rev_start:rev_end]
    require_tokens("milestone revision record", revision, (REPLACEMENT_TARGET,))
    for token in (
        "791eacca6a482a0f22971a2c8311e1f7ab39025a",
        "`T-C4` dropped as a stale absolute proxy",
        "No historical record rewritten",
        "no target marked met",
        "Derivation:", "Instrument:", "Conditions:", "Falsifier:",
        "current/test/multi_compile_driver.talma",
        "current/test/multi_compile_mark.c",
        "current/test/multi_compile.py",
        "LD_PRELOAD", "libc `malloc`/`free`",
        "cannot see non-libc storage or overreads",
        "cannot assert leak cleanliness",
        "fixed input path and sha256", "N=6", "4 GB compile vmem",
        "60 s compile cap", "32 GB run vmem", "60 s run cap",
        "LC_ALL=C", "fixed-length scratch root", "single host and session",
        "two independent driver runs",
        "same-binary control spread", "zero allocation on a measured cycle",
        "free count exceeding malloc count", "invalid free/double-free/invalid access",
        "missing persistent-state enumeration",
    ):
        if token not in revision:
            fail(f"milestone revision record missing required token: {token}")

    findings = read(root, FINDINGS)
    if MET_CLAIM_PATTERN.search(findings):
        fail("findings carries a positive T-C3 met claim")
    rows = parse_findings(findings)
    if len(rows) != 79:
        fail(f"docs/FINDINGS.md row count is {len(rows)} expected 79")
    by_id = {row["id"]: row for row in rows}
    for rid, source in (("F049", "prereqs:7:49"), ("F070", "compiler:7:19")):
        row = by_id.get(rid)
        if row is None:
            fail(f"docs/FINDINGS.md missing row {rid}")
        if row["status"] != "carried":
            fail(f"{rid} status is {row['status']!r} expected carried")
        if not row["carried disposition"].startswith(
            "carried open debt for the long-lived cleanup objective"
        ):
            fail(f"{rid} carried disposition missing carried open debt prefix")
        if row["source"] != source:
            fail(f"{rid} source is {row['source']!r} expected {source}")
        for field in ("owner", "reproducer or pointer", "trigger", "closure criterion"):
            if not row[field]:
                fail(f"{rid} has empty {field}")
        for token in FINDINGS_REQUIRED:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in (
            "k23", "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k23_heap_classification.py",
            "2469148", "81516384", "377239", "14857960",
            "2091909", "66658424", "78 files", "76 retained tiers",
            "0 changed compiler-source files", "unchanged seed",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k23 token: {token}")
        for token in (
            "k24", "current/OWNERSHIP_RELEASE.md",
            "current/test/k24_release.py", "current/test/k24_release_policy.py",
            "2480936", "9354", "2471582", "89288864", "7692632", "81596232",
            "55 blocks", "3080 bytes", "0 blocks / 0 bytes",
            "1358090", "77 retained tiers", "2 changed compiler-source files",
            "candidate 2 slice 2", "explicitly deferred",
            "remaining-debt note", "candidate 3 root-drop implementation has not started",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k24 token: {token}")
        for token in (
            "talma_k26", "current/OWNERSHIP_RELEASE.md",
            "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k26_release.py", "current/test/k26_release_policy.py",
            "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
            "193455/5749512", "7365/2074176", "193544/5742432", "7364/2057792",
            "4/26216", "2/16408", "2/9808", "0 blocks / 0 bytes",
            "1359822", "84 files", "79 retained tiers", "1 changed compiler-source file",
            "candidate 2 slice 2", "explicitly deferred",
            "candidate 3 root-drop implementation has not started",
            "no target is marked met", "T-C3 is not met",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k26 token: {token}")
        for token in (
            "talma_k27", "current/OWNERSHIP_RELEASE.md",
            "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k27_release.py", "current/test/k27_release_policy.py",
            "2486446", "11738", "2474708", "89470584", "7798448", "81672136",
            "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
            "19/304", "0/0", "1/16", "0 blocks / 0 bytes",
            "1359982", "86 files", "80 retained tiers", "1 changed compiler-source file",
            "current/lib/cmp/loader.talma",
            "23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7",
            "candidate 2 slice 2", "explicitly deferred",
            "candidate 3 root-drop implementation has not started",
            "no target is marked met", "T-C3 is not met",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k27 token: {token}")
        for token in (
            "talma_k28", "current/OWNERSHIP_RELEASE.md",
            "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k28_release.py", "current/test/k28_release_policy.py",
            "2486446", "11738", "2474708", "89470584", "7798448", "81672136",
            "2488148", "11777", "2476371", "89532712", "7799496", "81733216",
            "37/888", "0/0", "19/456", "18/432", "1/24", "0 blocks / 0 bytes",
            "1360245", "88 files", "81 retained tiers", "1 changed compiler-source file",
            "current/lib/cmp/loader.talma",
            "399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728",
            "candidate 2 slice 2", "explicitly deferred",
            "candidate 3 root-drop implementation has not started",
            "no target is marked met", "T-C3 is not met",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k28 token: {token}")
        for token in (
            "k25", "current/OWNERSHIP_RELEASE.md",
            "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k25_release.py", "current/test/k25_release_policy.py",
            "2484236", "11714", "2472522", "89395592", "7771896", "81623696",
            "2353/79024", "2357/79136", "2356/69352",
            "borrow_reuse_tables", "1221/39072", "1131/30184", "1/9768",
            "1223/39136", "1133/30216", "1/9784", "0 blocks / 0 bytes",
            "1359508", "82 files", "78 retained tiers", "2 changed compiler-source files",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k25 token: {token}")
        for token in (
            "k1", "k18", "2468649", "2468593", "88864584",
            "2467593", "3600000", "decision request",
            "replacement `T-C3` steady-state invariant",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} historical or carried field missing token: {token}")


def parse_cycle_lines(text):
    rows = {}
    for line in text.splitlines():
        if not line.startswith("CYCLE "):
            continue
        parts = line.split()
        cycle = int(parts[1])
        fields = {}
        for item in parts[2:]:
            if "=" not in item:
                fail(f"malformed CYCLE field: {item}")
            key, value = item.split("=", 1)
            fields[key] = value
        missing = [f for f in CYCLE_FIELDS if f not in fields]
        if missing:
            fail(f"CYCLE {cycle} missing fields: {','.join(missing)}")
        rows[cycle] = fields
    return rows


def validate_report_text(text):
    for required in REQUIRED_LINES:
        count = sum(
            1 for line in text.splitlines()
            if line == required or line.startswith(required + " ")
        )
        if count != 1:
            fail(f"report line {required} count is {count} expected 1")
    if MET_CLAIM_PATTERN.search(text):
        fail("report carries a positive T-C3 met claim")
    lines = text.splitlines()
    cond = next(l for l in lines if l.startswith("CONDITIONS "))
    for token in (
        "LC_ALL=C", "warmup=1", "measured_cycles=6", "runs=2",
        "caps=compile-4GB-vmem-60s/run-32GB-vmem-60s", "cap_root_length=33",
    ):
        if token not in cond:
            fail(f"CONDITIONS missing token: {token}")
    inp = next(l for l in lines if l.startswith("INPUT "))
    for token in (
        "path=current/test/k14_select_probe.talma", "sha256=", "bytes=",
    ):
        if token not in inp:
            fail(f"INPUT missing token: {token}")
    pstate = next(l for l in lines if l.startswith("PERSISTENT_STATE "))
    for token in (
        "mlDiagState", "readonly_module_bytes", "driver_scalars",
        "other_per_cycle_residual=growth_not_enumerated", "enumeration=closed",
    ):
        if token not in pstate:
            fail(f"PERSISTENT_STATE missing token: {token}")
    rows = parse_cycle_lines(text)
    if sorted(rows) != list(range(0, 7)):
        fail(f"report cycle rows are {sorted(rows)} expected 0..6")
    ints = (
        "malloc", "free", "live", "live_delta", "malloc_delta",
        "requested_bytes", "requested_delta", "freed_requested_bytes",
        "live_requested_bytes", "live_bytes_delta", "peak_requested_bytes",
        "peak_rss_kib", "invalid_free", "double_free", "out_bytes",
    )
    data = {}
    for cycle in range(0, 7):
        row = rows[cycle]
        parsed = {}
        for key in ints:
            try:
                parsed[key] = int(row[key])
            except ValueError as exc:
                fail(f"cycle {cycle} non-numeric {key}: {row[key]}")
        data[cycle] = parsed
        if parsed["live"] != parsed["malloc"] - parsed["free"]:
            fail(f"cycle {cycle} live != malloc - free")
        if parsed["free"] > parsed["malloc"]:
            fail(f"cycle {cycle} free exceeds malloc")
        if parsed["requested_bytes"] != (
            parsed["freed_requested_bytes"] + parsed["live_requested_bytes"]
        ):
            fail(
                f"cycle {cycle} requested_bytes != freed_requested_bytes + live_requested_bytes"
            )
        if parsed["live_delta"] != parsed["live"] - data[0]["live"]:
            fail(f"cycle {cycle} live_delta arithmetic mismatch")
        if parsed["live_bytes_delta"] != (
            parsed["live_requested_bytes"] - data[0]["live_requested_bytes"]
        ):
            fail(f"cycle {cycle} live_bytes_delta arithmetic mismatch")
        if cycle > 0:
            if parsed["malloc_delta"] != parsed["malloc"] - data[cycle - 1]["malloc"]:
                fail(f"cycle {cycle} malloc_delta arithmetic mismatch")
            if parsed["requested_delta"] != (
                parsed["requested_bytes"] - data[cycle - 1]["requested_bytes"]
            ):
                fail(f"cycle {cycle} requested_delta arithmetic mismatch")
            if parsed["malloc_delta"] <= 0 or parsed["requested_delta"] <= 0:
                fail(f"cycle {cycle} lacks positive allocation")
            if parsed["malloc_delta"] >= 0 and parsed["requested_delta"] >= 0:
                if row["allocated_ok"] != "yes":
                    fail(f"cycle {cycle} allocated_ok is not yes")
            if parsed["malloc_delta"] > 0 and parsed["requested_delta"] > 0:
                if row["allocated_ok"] != "yes":
                    fail(f"cycle {cycle} allocated_ok is not yes")
        if parsed["invalid_free"] != 0 or parsed["double_free"] != 0:
            fail(f"cycle {cycle} reports invalid or double free")
        if (row["live_ok"] != "yes" or row["free_ok"] != "yes"
                or row["requested_ok"] != "yes"):
            fail(f"cycle {cycle} validity field is not yes")
        if not re.fullmatch(r"[0-9a-f]{64}", row["out_sha256"]):
            fail(f"cycle {cycle} malformed out_sha256")
        if parsed["out_bytes"] <= 0:
            fail(f"cycle {cycle} out_bytes is not positive")
        if row["out_eq_prod"] != "yes" or row["out_eq_cycle1"] != "yes":
            fail(f"cycle {cycle} output equality field is not yes")
    hashes = {rows[c]["out_sha256"] for c in range(0, 7)}
    if len(hashes) != 1:
        fail("cycle output hashes differ")
    outeq = next(l for l in lines if l.startswith("OUTPUT_EQUALITY "))
    for token in (
        "all_cycles_match_production=yes", "all_cycles_match_cycle1=yes",
        f"production_sha256={next(iter(hashes))}",
    ):
        if token not in outeq:
            fail(f"OUTPUT_EQUALITY missing token: {token}")
    validity = next(l for l in lines if l.startswith("VALIDITY "))
    for token in (
        "per_cycle_positive_allocation=yes", "free_le_malloc=yes",
        "live_eq_malloc_minus_free=yes", "requested_eq_freed_plus_live=yes",
        "zero_invalid_free=yes", "zero_double_free=yes", "cycles_checked=6",
    ):
        if token not in validity:
            fail(f"VALIDITY missing token: {token}")
    spread = next(l for l in lines if l.startswith("SPREAD "))
    for token in (
        "live_delta_min=", "live_delta_max=", "live_delta_pvariance=",
        "live_bytes_delta_min=", "live_bytes_delta_max=",
        "live_bytes_delta_pvariance=", "peak_requested_min=",
        "peak_requested_max=", "peak_requested_pvariance=",
        "peak_rss_min=", "peak_rss_max=", "peak_rss_pvariance=",
    ):
        if token not in spread:
            fail(f"SPREAD missing token: {token}")
    rerun = next(l for l in lines if l.startswith("RERUN "))
    for token in (
        "series_identical=yes", "control_peak_rss_spread_kib=",
        "control_peak_requested_spread_bytes=",
    ):
        if token not in rerun:
            fail(f"RERUN missing token: {token}")
    vg = next(l for l in lines if l.startswith("VALGRIND "))
    if not (
        re.search(r"\bstatus=ran\b", vg)
        or (re.search(r"\bstatus=skip\b", vg) and re.search(r"\breason=\S+", vg))
    ):
        fail("VALGRIND line is neither a named result nor a named skip")
    outcome = next(l for l in lines if l.startswith("OUTCOME "))
    if "T-C3=not met" not in outcome:
        fail("OUTCOME is not T-C3=not met on the baseline report")
    if re.search(r"\bstatus=ran\b", vg):
        if "invalid_access=reported" in vg:
            if "errors=63 contexts=5" not in vg:
                fail("VALGRIND reported invalid access counts differ from 63/5")
            if "valgrind_invalid_access_reported" not in outcome:
                fail("OUTCOME missing valgrind_invalid_access_reported reason")
        elif "invalid_access=none" in vg:
            if "errors=0 contexts=0" not in vg:
                fail("VALGRIND reports invalid_access=none with nonzero counts")
            if "valgrind_invalid_access_reported" in outcome:
                fail("OUTCOME keeps valgrind_invalid_access_reported with clean Valgrind")
        else:
            fail("VALGRIND ran line missing invalid_access field")
    limits = next(l for l in lines if l.startswith("INSTRUMENT_LIMITS "))
    for token in (
        "libc-malloc/free-only", "cannot_see=", "--leak-check=no",
        "single-host-single-session",
    ):
        if token not in limits:
            fail(f"INSTRUMENT_LIMITS missing token: {token}")
    return rows, data


def check_k39_static(root):
    frozen = root / "tiers" / "talma_k39" / "MULTI_COMPILE_BASELINE.md"
    parent = root / "tiers" / "talma_k38" / "MULTI_COMPILE_BASELINE.md"
    try:
        if not frozen.is_file() or frozen.read_bytes() != parent.read_bytes():
            fail("k39 frozen multi-compile baseline differs from tiers/talma_k38")
    except OSError as exc:
        fail(f"cannot compare k39 multi-compile baseline: {exc}")
    progress = read(root, "docs/PERFORMANCE_PROGRESS.md")
    for token in (
        "talma_k39", "measurement and docs tier", "no ownership release rung",
        "no compiler source or seed change", "no workload rerun",
        "no timing threshold", "no CI timing assertion",
    ):
        if token not in progress:
            fail(f"docs/PERFORMANCE_PROGRESS.md k39 multi-compile record missing token: {token}")


def check_k40_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k39" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k40 multi-compile baseline unchanged from tiers/talma_k39")
    except OSError as exc:
        fail(f"cannot compare k40 multi-compile baseline: {exc}")
    for token in (
        "talma_k40", "per-cycle 1/32", "fixed-input multi-compile",
        "OUTCOME T-C3=not met", "pre-cleanup snapshot", "no post-cleanup snapshot",
        "no timing threshold", "no CI timing assertion",
    ):
        if token not in baseline:
            fail(f"k40 multi-compile record missing required token: {token}")


def check_k41_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k40" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k41 multi-compile baseline unchanged from tiers/talma_k40")
    except OSError as exc:
        fail(f"cannot compare k41 multi-compile baseline: {exc}")
    for token in (
        "talma_k41", "24/632", "fixed-input multi-compile",
        "OUTCOME T-C3=not met", "pre-cleanup snapshot", "no post-cleanup snapshot",
        "no timing threshold", "no CI timing assertion",
    ):
        if token not in baseline:
            fail(f"k41 multi-compile record missing required token: {token}")


def check_k42_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k41" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k42 multi-compile baseline unchanged from tiers/talma_k41")
    except OSError as exc:
        fail(f"cannot compare k42 multi-compile baseline: {exc}")
    for token in (
        "talma_k42", "6/208", "fixed-input multi-compile",
        "OUTCOME T-C3=not met", "pre-cleanup snapshot", "no post-cleanup snapshot",
        "no timing threshold", "no CI timing assertion",
    ):
        if token not in baseline:
            fail(f"k42 multi-compile record missing required token: {token}")


def check_k43_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k42" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k43 multi-compile baseline unchanged from tiers/talma_k42")
    except OSError as exc:
        fail(f"cannot compare k43 multi-compile baseline: {exc}")
    for token in (
        "talma_k43", "8/384", "8/416", "fixed-input multi-compile",
        "OUTCOME T-C3=not met", "pre-cleanup snapshot", "no post-cleanup snapshot",
        "no timing threshold", "no CI timing assertion",
    ):
        if token not in baseline:
            fail(f"k43 multi-compile record missing required token: {token}")


def check_k44_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k43" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k44 multi-compile baseline unchanged from tiers/talma_k43")
    except OSError as exc:
        fail(f"cannot compare k44 multi-compile baseline: {exc}")
    for token in K44_BASELINE_TOKENS:
        if token not in baseline:
            fail(f"k44 multi-compile record missing required token: {token}")


def check_k45_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k44" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k45 multi-compile baseline unchanged from tiers/talma_k44")
    except OSError as exc:
        fail(f"cannot compare k45 multi-compile baseline: {exc}")
    for token in K45_BASELINE_TOKENS:
        if token not in baseline:
            fail(f"k45 multi-compile record missing required token: {token}")


def check_k46_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k45" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k46 multi-compile baseline unchanged from tiers/talma_k45")
    except OSError as exc:
        fail(f"cannot compare k46 multi-compile baseline: {exc}")
    for token in K46_BASELINE_TOKENS:
        if token not in baseline:
            fail(f"k46 multi-compile record missing required token: {token}")


def check_k47_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k46" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k47 multi-compile baseline unchanged from tiers/talma_k46")
    except OSError as exc:
        fail(f"cannot compare k47 multi-compile baseline: {exc}")
    for token in K47_BASELINE_TOKENS:
        if token not in baseline:
            fail(f"k47 multi-compile record missing required token: {token}")


def check_k48_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k47" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k48 multi-compile baseline unchanged from tiers/talma_k47")
    except OSError as exc:
        fail(f"cannot compare k48 multi-compile baseline: {exc}")
    for token in K48_BASELINE_TOKENS:
        if token not in baseline:
            fail(f"k48 multi-compile record missing required token: {token}")


def check_k49_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k48" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k49 multi-compile baseline unchanged from tiers/talma_k48")
    except OSError as exc:
        fail(f"cannot compare k49 multi-compile baseline: {exc}")
    for token in K49_BASELINE_TOKENS:
        if token not in baseline:
            fail(f"k49 multi-compile record missing required token: {token}")


def check_k50_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k49" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k50 multi-compile baseline unchanged from tiers/talma_k49")
    except OSError as exc:
        fail(f"cannot compare k50 multi-compile baseline: {exc}")
    for token in K50_BASELINE_TOKENS:
        if token not in baseline:
            fail(f"k50 multi-compile record missing required token: {token}")


def check_k51_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k50" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k51 multi-compile baseline unchanged from tiers/talma_k50")
    except OSError as exc:
        fail(f"cannot compare k51 multi-compile baseline: {exc}")
    for token in K51_BASELINE_TOKENS:
        if token not in baseline:
            fail(f"k51 multi-compile record missing required token: {token}")


def check_k52_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k51" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k52 multi-compile baseline unchanged from tiers/talma_k51")
    except OSError as exc:
        fail(f"cannot compare k52 multi-compile baseline: {exc}")
    for token in K52_BASELINE_TOKENS:
        if token not in baseline:
            fail(f"k52 multi-compile record missing required token: {token}")


def check_k53_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k52" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k53 multi-compile baseline unchanged from tiers/talma_k52")
    except OSError as exc:
        fail(f"cannot compare k53 multi-compile baseline: {exc}")
    for token in K53_BASELINE_TOKENS:
        if token not in baseline:
            fail(f"k53 multi-compile record missing required token: {token}")


def check_k54_static(root):
    baseline = read(root, BASELINE)
    frozen = root / "tiers" / "talma_k53" / "MULTI_COMPILE_BASELINE.md"
    try:
        if baseline.encode("utf-8") == frozen.read_bytes():
            fail("k54 multi-compile baseline unchanged from tiers/talma_k53")
    except OSError as exc:
        fail(f"cannot compare k54 multi-compile baseline: {exc}")
    for token in K54_BASELINE_TOKENS:
        if token not in baseline:
            fail(f"k54 multi-compile record missing required token: {token}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=None)
    ap.add_argument("--validate-report", default=None)
    args = ap.parse_args()
    if args.validate_report:
        path = pathlib.Path(args.validate_report)
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            fail(f"cannot read report: {exc}")
        rows, data = validate_report_text(text)
        print(
            "MULTI_COMPILE POLICY OK: "
            f"report_cycles={len(rows)} measured=6 "
            f"live_delta_last={data[6]['live_delta']} "
            f"live_bytes_delta_last={data[6]['live_bytes_delta']} "
            "outcome=not_met"
        )
        return 0
    root = pathlib.Path(args.root or ".").resolve()
    check_static(root)
    check_k39_static(root)
    check_k40_static(root)
    check_k41_static(root)
    check_k42_static(root)
    check_k43_static(root)
    check_k44_static(root)
    check_k45_static(root)
    check_k46_static(root)
    check_k47_static(root)
    check_k48_static(root)
    check_k49_static(root)
    check_k50_static(root)
    check_k51_static(root)
    check_k52_static(root)
    check_k53_static(root)
    check_k54_static(root)
    print(
        "MULTI_COMPILE POLICY OK: "
        f"baseline_sections={len(BASELINE_SECTIONS)} "
        f"baseline_tokens={len(BASELINE_TOKENS)} "
        "target_revision=ok carried_findings=ok no_met_claim=ok"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
