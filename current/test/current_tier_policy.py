#!/usr/bin/env python3
"""Current-tier record and identity policy for the talma_k50 T-W3 parse-loop lowering tier."""

import argparse
import hashlib
import json
import os
import pathlib
import re
import shutil
import stat
import sys
import tempfile

CURRENT_TIER = "talma_k50"
PARENT_TIER = "talma_k49"
PARENT_FILE_COUNT = 92
CURRENT_FILE_COUNT = 93
RETAINED_TIER_COUNT = 103
SEED_SIZE = 1599409
SEED_SHA = "8ee54a4c00caef808a3ab0c74f4e2610a63ef7fe607e3f04ea0a833da5ff7d3b"
PARENT_SEED_SIZE = 1535983
PARENT_SEED_SHA = "e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641"
COMPILER_SOURCES = {
    "src/compiler.talma": "9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f",
    "lib/cmp/base.talma": "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54",
    "lib/cmp/borrow.talma": "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77",
    "lib/cmp/bytes.talma": "e1ecd451970aedee8b5cafc82a08876793540a81fd9f3ad8c51179cc24b592ac",
    "lib/cmp/data.talma": "a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2",
    "lib/cmp/diag.talma": "b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f",
    "lib/cmp/elab.talma": "87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb",
    "lib/cmp/emit.talma": "367b7c89bbbfeb7fde653bdd08165995b1d3af6d7473169e3f9f4e9c3dc4ee28",
    "lib/cmp/lexer.talma": "df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1",
    "lib/cmp/loader.talma": "711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc",
    "lib/cmp/mono.talma": "3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072",
    "lib/cmp/names.talma": "67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6",
    "lib/cmp/parser.talma": "e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a",
    "lib/cmp/prelude.talma": "ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160",
    "lib/cmp/rc.talma": "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
    "lib/cmp/reuse.talma": "4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56",
    "lib/cmp/typecheck.talma": "255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39",
    "lib/cmp/types.talma": "1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16",
    "lib/cmp/unroll.talma": "ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5",
}
CURRENT_FILES = (
    'BOTTLENECK_RESULTS.md',
    'BUFFER_RELEASE_PROPOSAL.md',
    'COMPILER_BENCHMARK.md',
    'FREEZE_READINESS.md',
    'GATE_ARCHITECTURE.md',
    'GATE_COST.md',
    'INSTRUCTION_COST.md',
    'INVALID_READ_TRIAGE.md',
    'LIVE_HEAP_CLASSIFICATION.md',
    'MULTI_COMPILE_BASELINE.md',
    'OWNERSHIP_RELEASE.md',
    'PROPOSAL.md',
    'check-docs.sh',
    'check-step.sh',
    'frozen.clif',
    'frozen_history_manifest.json',
    'lib/cmp/base.talma',
    'lib/cmp/borrow.talma',
    'lib/cmp/bytes.talma',
    'lib/cmp/data.talma',
    'lib/cmp/diag.talma',
    'lib/cmp/elab.talma',
    'lib/cmp/emit.talma',
    'lib/cmp/lexer.talma',
    'lib/cmp/loader.talma',
    'lib/cmp/mono.talma',
    'lib/cmp/names.talma',
    'lib/cmp/parser.talma',
    'lib/cmp/prelude.talma',
    'lib/cmp/rc.talma',
    'lib/cmp/reuse.talma',
    'lib/cmp/typecheck.talma',
    'lib/cmp/types.talma',
    'lib/cmp/unroll.talma',
    'src/compiler.talma',
    'test/bottleneck_policy.py',
    'test/buffer_release_policy.py',
    'test/build_frozen_history_manifest.py',
    'test/byte_induction_fill.py',
    'test/change_policy.py',
    'test/ci_policy.py',
    'test/closure_policy.py',
    'test/compiler_benchmark_policy.py',
    'test/current_tier_policy.py',
    'test/dir_walk_extended.py',
    'test/docs_policy.py',
    'test/f013_data_no_malloc.talma',
    'test/f020_literal_temp.talma',
    'test/f027_errcode_min.talma',
    'test/f045_tail_builder.talma',
    'test/f061_raw_ptr_field.talma',
    'test/f069_i64min.talma',
    'test/f077_tuple_no_malloc.talma',
    'test/f078_nested_let_control.talma',
    'test/f078_stat_binding_drop.talma',
    'test/f079_buffer_rebuild_control.talma',
    'test/f079_buffer_rebuild_drop.talma',
    'test/findings_policy.py',
    'test/frozen_history_audit.py',
    'test/gate_architecture_policy.py',
    'test/gate_cost_policy.py',
    'test/gate_policy_suite.py',
    'test/heap_attribution.py',
    'test/historical_evidence_policy.py',
    'test/instruction_cost_policy.py',
    'test/k10_dir_walk_probe.talma',
    'test/k11_inline_probe.talma',
    'test/k12_inline_probe.talma',
    'test/k13_byte_mask_probe.talma',
    'test/k14_select_probe.talma',
    'test/k20_growth_ownership.talma',
    'test/k20_growth_release.py',
    'test/k8_compiler_probe.talma',
    'test/k9_compiler_probe.talma',
    'test/license_policy.py',
    'test/loader_alloc_records_release.py',
    'test/loader_context_lists_release.py',
    'test/loader_local_pairs_release.py',
    'test/loader_root_pairs_release.py',
    'test/loader_return_tuple_release.py',
    'test/loader_stored_records_release.py',
    'test/milestone_policy.py',
    'test/multi_compile.py',
    'test/multi_compile_driver.talma',
    'test/multi_compile_mark.c',
    'test/multi_compile_policy.py',
    'test/owned_diag_helper_param.talma',
    'test/perf_instructions.py',
    'test/t_w3_combined_lowering.py',
    'test/t_w3_parse_loop_lowering.py',
    'test/t_w3_digit_append.py',
    'test/t_w3_parse_lowering.py',
    'test/workload_benchmark_policy.py',
)
K38_RECORD_TOKENS = (
    "talma_k38",
    "loader allocation record release",
    "tiers/talma_k37/",
    "copy identity 83/83",
    "83 pinned sha256 rows",
    "91 retained tiers",
    "84 files",
    "1 changed compiler-source file",
    "18 unchanged compiler source files",
    "19 compiler source files",
    "current/lib/cmp/loader.talma",
    "1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609",
    "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a",
    "current/test/loader_alloc_records_release.py",
    "K38 RELEASE OK",
    "K38a",
    "B-LOADER-ALLOC-RECORDS",
    "current/GATE_ARCHITECTURE.md",
    "current/frozen_history_manifest.json",
    "current/test/frozen_history_audit.py",
    "current/test/gate_policy_suite.py",
    "current/test/gate_architecture_policy.py",
    "current/test/current_tier_policy.py",
    "current/test/historical_evidence_policy.py",
    "current/test/gate_cost_policy.py",
    "current/test/build_frozen_history_manifest.py",
    "1366982",
    "dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae",
    "12797/1024544",
    "24/1984",
    "OUTCOME T-C3=not met",
    "no target is marked met",
    "rows=79",
    "closure:3",
    "F049",
    "F070",
    "carried",
    "F079",
    "resolved",
    "no timing threshold",
    "no CI timing assertion",
)
K39_RECORD_TOKENS = (
    'talma_k39', 'measurement and docs tier', 'fresh k31 workload rerun',
    'tiers/talma_k38/', 'copy identity 84/84', '84 pinned sha256 rows',
    '92 retained tiers', '84 files', '0 changed compiler-source files',
    '19 compiler source files', 'current/frozen.clif', '1366982',
    'dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae',
    'no compiler source or seed change', 'no ownership release rung',
    'performs no workload rerun', 'no compiler benchmark rerun', 'K39a', 'K38a',
    'tiers/talma_k31/frozen.clif', '1360293',
    '7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa',
    'not on the `talma_k39` or `talma_k38` seed',
    'no later workload rerun through `talma_k39` exists',
    '0.163000', '0.011635', '0.140291', '0.087715', '0.192703',
    '1.77x', '1.22x', '2.81x', '0.96x', '0.75x', '0.82x', '1.04x', '0.89x', '0.74x',
    '0.011309', '13.67x', '13.90x', '16384 40 802777',
    'T-W1', 'T-W2', 'T-W3', 'T-W4', 'T-W5', 'T-D1', 'T-D2', 'T-D3',
    'T-C3', 'T-C4', 'OUTCOME T-C3=not met', 'rows=79', 'closure:3',
    'F049', 'F070', 'carried', 'F079', 'resolved',
    'mlPair', '8,267/132,272', 'mlLoadProgram', '1/32',
    'candidate 2 slice 2', 'explicitly deferred',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena', 'no timing threshold',
    'no CI timing assertion', 'no phase-2 tool claim',
    'No new target is marked met', 'no target is changed',
    'timing includes process start',
    'cannot separate generation, parsing, scanning, or transformation phases',
    'filesystem and page-cache sensitive', 'peak RSS includes loader/runtime',
    'empty-process floor', 'output equality is checked with `cmp` before timing',
    'T-W1` and `T-W2` remain met under their recorded thresholds while trailing C-O2 at 1.77x and 1.22x',
    'T-W4` and `T-W5` beat C-O2 at 0.96x and 0.75x',
    'T-W3` is not met at 0.140291 s with ratios 1.98x/2.81x',
)
K40_RECORD_TOKENS = (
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
K41_RECORD_TOKENS = (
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
K42_RECORD_TOKENS = (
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

K43_RECORD_TOKENS = (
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

K44_RECORD_TOKENS = (
    'talma_k44', 'L2 byte-induction fill peephole', 'byte-induction fill peephole',
    'tiers/talma_k43/', 'copy identity 88/88', '88 pinned sha256 rows',
    '97 retained tiers', '89 files', '1 changed compiler-source file',
    '18 unchanged compiler source files', '19 compiler source files',
    'current/lib/cmp/emit.talma',
    '1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc',
    '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/test/byte_induction_fill.py', 'K44 BYTE-INDUCTION OK', 'K44a',
    'B-BYTE-INDUCTION-FILL', 'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md', 'current/frozen_history_manifest.json',
    'current/test/frozen_history_audit.py', 'current/test/gate_policy_suite.py',
    'current/test/gate_architecture_policy.py', 'current/test/current_tier_policy.py',
    'current/test/historical_evidence_policy.py', 'current/test/gate_cost_policy.py',
    'current/test/build_frozen_history_manifest.py',
    '1370177', 'a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef',
    '1408892', '6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    '21193', '21211', '4007', '3999', '688', '706',
    '0.170755', '0.139730', '-18.17%', '0.095306', '1.47x', '0.67x',
    '0.200397', '0.183567', '-8.40%', '+61909.09%',
    'self-compile free', 'no non-free metric above 10%', 'T-W1',
    'c2_masked_accumulator', 'band_retained', 'constant_entry_index',
    'full_width_band_removed', 'leak-check=no', 'no leak cleanliness is claimed',
    'no timing threshold', 'no CI timing assertion',
    '2026-12-25', 'refuted masked accumulator', 'target-independent CLIF',
    'linux-glibc-x86_64', 'linux-glibc-aarch64',
    'aarch64 execution is not measured on the x86_64 host',
    'OUTCOME T-C3=not met', 'no target is marked met', 'T-C3 is not met',
    'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved',
    'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis',
    'explicitly deferred', 'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena', 'no committed workload record rewrite in k44', 'matched parent/child literal_search rerun is recorded',
    'k31 workload record preserved',
)
K45_RECORD_TOKENS = (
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
K46_RECORD_TOKENS = K46_CORE_TOKENS + (
    '0.140149',
    '0.141159',
    '+0.72%',
    '3,172,584,691',
    '746,185,781',
    '0.138860',
    '0.140126',
    '+0.91%',
    '3,172,584,697',
    '745,588,227',
    '0.139923',
    '0.124371',
    '-11.11%',
    '2,943,784,662',
    '657,580,522',
    '30,840',
    '29,356',
    '+1,461',
    '-23',
    'fallback',
    'copyFallback',
    'disabled',
    'wrong_exit',
    'wrong_stride',
    'K46 T-W3 DIGIT-APPEND OK',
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
K47_RECORD_TOKENS = K47_CORE_TOKENS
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
)

K48_RECORD_TOKENS = K48_CORE_TOKENS

RECORD_TOKENS = K38_RECORD_TOKENS + K39_RECORD_TOKENS + K40_RECORD_TOKENS + K41_RECORD_TOKENS + K42_RECORD_TOKENS + K43_RECORD_TOKENS + K44_RECORD_TOKENS + K45_RECORD_TOKENS + K46_RECORD_TOKENS + K47_RECORD_TOKENS + K48_RECORD_TOKENS + K49_CORE_TOKENS + K50_CORE_TOKENS
ARCH_TOKENS = (
    "# Gate architecture",
    "## Three layers",
    "## Retired-arm coverage policy",
    "## Rotation rule",
    "## Growth invariant",
    "## Adding a new invariant without duplicating",
    "## Coverage ledger",
    "B-GATE-MECH",
    "historical_evidence_policy.py",
    "gate_cost_policy.py",
    "build_frozen_history_manifest.py",
    "fixed_records",
    "K41a",
    "K42a",
    "K43a",
    "K44a",
    "K45a",
    "K46a",
    "K47a",
    "K48a",
    "K49a",
    "K50a",
    "STOP record and latency-bound analysis",
    "T-W3 literal-match lowering",
    "T-W3 combined lowering",
    "T-W3 parse-loop lowering",
    "B-PARSE-LOWERING",
    "B-COMBINED-LOWERING",
    "B-PARSE-LOOP-LOWERING",
    "L4 STOP record and json_filter profiling tier",
    "json_filter profiling tier",
    "T-W3 append-copy unroll peephole",
    "B-DIGIT-APPEND-LOWERING",
    "B-LOADER-LOCAL-PAIRS",
    "B-LOADER-ROOT-PAIRS",
    "B-LOADER-CONTEXT-LISTS",
    "B-BYTE-INDUCTION-FILL",
    "byte-induction fill peephole",
    "per-module localAll pair and list release",
    "loader root and include-dir pair and list release",
    "loader context internal-list release",
    "K40a",
    "B-LOADER-RETURN-TUPLE",
    "caller-owned `mlLoadProgram` return tuple",
    "94 retained tiers",
    "95 retained tiers",
    "96 retained tiers",
    "97 retained tiers",
    "98 retained tiers",
    "99 retained tiers",
    "100 retained tiers",
    "101 retained tiers",
    "102 retained tiers",
    "103 retained tiers",
)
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


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def require_tokens(label, text, tokens):
    for token in tokens:
        if token not in text:
            fail(f"{label} missing required token: {token}")


def check_current_list(root):
    cur = root / "current"
    for name in RETIRED_TEST_FILES:
        if (cur / "test" / name).exists():
            fail(f"retired per-tier script remains in current/test: {name}")
    actual = sorted(
        p.relative_to(cur).as_posix()
        for p in cur.rglob("*")
        if p.is_file()
    )
    expected = sorted(CURRENT_FILES)
    if len(expected) != CURRENT_FILE_COUNT:
        fail(f"policy current file list count is {len(expected)} expected {CURRENT_FILE_COUNT}")
    if actual != expected:
        extra = sorted(set(actual) - set(expected))
        missing = sorted(set(expected) - set(actual))
        if extra:
            fail(f"current file list has extra file: {extra[0]}")
        fail(f"current file list missing file: {missing[0]}")
    for rel in ("check-step.sh", "check-docs.sh"):
        if not os.access(cur / rel, os.X_OK):
            fail(f"current/{rel} is not executable")


def check_rotation_copy(root):
    parent = root / "tiers" / PARENT_TIER
    if not parent.is_dir():
        fail(f"missing rotation copy tiers/{PARENT_TIER}")
    files = sorted(p for p in parent.rglob("*") if p.is_file())
    if len(files) != PARENT_FILE_COUNT:
        fail(f"rotation copy {PARENT_TIER} file count is {len(files)} expected {PARENT_FILE_COUNT}")
    manifest_path = root / "current" / "frozen_history_manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        fail(f"cannot read manifest for rotation identity: {exc}")
    entry = next((e for e in manifest.get("tiers", []) if e.get("tier") == PARENT_TIER), None)
    if entry is None:
        fail(f"manifest missing rotation tier entry: {PARENT_TIER}")
    if entry.get("file_count") != PARENT_FILE_COUNT:
        fail(f"manifest rotation file_count is {entry.get('file_count')} expected {PARENT_FILE_COUNT}")
    expected = {f["path"]: f for f in entry["files"]}
    actual = {p.relative_to(parent).as_posix(): p for p in files}
    if set(actual) != set(expected):
        extra = sorted(set(actual) - set(expected))
        missing = sorted(set(expected) - set(actual))
        if extra:
            fail(f"rotation copy has extra file: {extra[0]}")
        fail(f"rotation copy missing file: {missing[0]}")
    for rel, p in actual.items():
        f = expected[rel]
        if p.stat().st_size != f["size"]:
            fail(f"rotation copy size differs: {rel}")
        if sha256_file(p) != f["sha256"]:
            fail(f"rotation copy hash differs: {rel}")
        mode = f"{stat.S_IMODE(p.stat().st_mode):04o}"
        if mode != f["mode"]:
            fail(f"rotation copy mode differs: {rel}: {mode} expected {f['mode']}")


def check_identity(root):
    cur = root / "current"
    parent = root / "tiers" / PARENT_TIER
    if len(COMPILER_SOURCES) != 19:
        fail("policy compiler source count differs from 19")
    for rel, expected in COMPILER_SOURCES.items():
        p = cur / rel
        if not p.is_file():
            fail(f"missing current compiler source: {rel}")
        got = sha256_file(p)
        if got != expected:
            fail(f"compiler source hash differs: {rel}: {got} expected {expected}")
        q = parent / rel
        if not q.is_file():
            fail(f"missing parent compiler source: tiers/{PARENT_TIER}/{rel}")
        if rel in ("lib/cmp/emit.talma", "lib/cmp/bytes.talma"):
            if p.read_bytes() == q.read_bytes():
                fail(f"changed compiler source equals parent k49: {rel}")
        elif p.read_bytes() != q.read_bytes():
            fail(f"compiler source differs from parent k49: {rel}")
    seed = cur / "frozen.clif"
    if not seed.is_file():
        fail("missing current/frozen.clif")
    size = seed.stat().st_size
    digest = sha256_file(seed)
    if size != SEED_SIZE:
        fail(f"current seed size is {size} expected {SEED_SIZE}")
    if digest != SEED_SHA:
        fail(f"current seed hash differs: {digest} expected {SEED_SHA}")
    pseed = parent / "frozen.clif"
    if not pseed.is_file():
        fail(f"missing tiers/{PARENT_TIER}/frozen.clif")
    if pseed.stat().st_size != PARENT_SEED_SIZE or sha256_file(pseed) != PARENT_SEED_SHA:
        fail("parent seed does not match k49 pin")
    if seed.read_bytes() == pseed.read_bytes():
        fail("current seed equals parent k49 seed")
    if not (cur / "test" / "byte_induction_fill.py").is_file():
        fail("missing capability test current/test/byte_induction_fill.py")
    if not (cur / "test" / "t_w3_digit_append.py").is_file():
        fail("missing capability test current/test/t_w3_digit_append.py")
    if not (cur / "test" / "t_w3_parse_lowering.py").is_file():
        fail("missing capability test current/test/t_w3_parse_lowering.py")
    if not (cur / "test" / "t_w3_combined_lowering.py").is_file():
        fail("missing capability test current/test/t_w3_combined_lowering.py")
    if not (cur / "test" / "t_w3_parse_loop_lowering.py").is_file():
        fail("missing capability test current/test/t_w3_parse_loop_lowering.py")
    if not (cur / "test" / "loader_context_lists_release.py").is_file():
        fail("missing capability release test current/test/loader_context_lists_release.py")
    if not (cur / "test" / "loader_root_pairs_release.py").is_file():
        fail("missing capability release test current/test/loader_root_pairs_release.py")
    if not (cur / "test" / "loader_local_pairs_release.py").is_file():
        fail("missing capability release test current/test/loader_local_pairs_release.py")
    if not (cur / "test" / "loader_return_tuple_release.py").is_file():
        fail("missing capability release test current/test/loader_return_tuple_release.py")
    if not (cur / "test" / "loader_stored_records_release.py").is_file():
        fail("missing capability release test current/test/loader_stored_records_release.py")
    if not (cur / "test" / "loader_alloc_records_release.py").is_file():
        fail("missing capability release test current/test/loader_alloc_records_release.py")
    for bad in ("k48_release.py", "k48_release_policy.py", "k47_release.py", "k47_release_policy.py", "k46_release.py", "k46_release_policy.py", "k45_release.py", "k45_release_policy.py", "k44_release.py", "k44_release_policy.py", "k43_release.py", "k43_release_policy.py", "k42_release.py", "k42_release_policy.py", "k41_release.py", "k41_release_policy.py", "k40_release.py", "k40_release_policy.py", "k39_release.py", "k39_release_policy.py", "k38_release.py", "k38_release_policy.py", "k37_release.py", "k37_release_policy.py"):
        if (cur / "test" / bad).exists():
            fail(f"per-tier script not allowed: {bad}")
    return cur

def check_static(root):
    for rel in ("current/PROPOSAL.md", "current/FREEZE_READINESS.md"):
        require_tokens(rel, read(root, rel), RECORD_TOKENS)
    arch = read(root, "current/GATE_ARCHITECTURE.md")
    require_tokens("current/GATE_ARCHITECTURE.md", arch, ARCH_TOKENS)
    check_step = read(root, "current/check-step.sh")
    for token in ('(K50a)', '(B-COMBINED-LOWERING)', '(B-PARSE-LOOP-LOWERING)', '(B-PARSE-LOWERING)', '(B-DIGIT-APPEND-LOWERING)', '(B-BYTE-INDUCTION-FILL)', '(B-STORED-RECORDS)', '(B-LOADER-ALLOC-RECORDS)', '(B-LOADER-RETURN-TUPLE)', '(B-LOADER-LOCAL-PAIRS)', '(B-LOADER-ROOT-PAIRS)', '(B-LOADER-CONTEXT-LISTS)', '(M1)', '(P1)', '(B-GATE-MECH)', "frozen_history_audit.py", "gate_policy_suite.py", "historical_evidence_policy.py", "gate_cost_policy.py", "build_frozen_history_manifest.py"):
        if token not in check_step:
            fail(f"current/check-step.sh missing required certification token: {token}")
    for match in re.finditer(r'^\s*step\s+"\(K(\d+)([a-d])\)', check_step, re.M):
        if int(match.group(1)) < 50:
            fail(f"retired arm is still executed: K{match.group(1)}{match.group(2)}")
    tiers = sorted(
        p.name for p in (root / "tiers").iterdir() if p.is_dir()
    )
    if len(tiers) != RETAINED_TIER_COUNT:
        fail(f"retained tier count is {len(tiers)} expected {RETAINED_TIER_COUNT}")
    if PARENT_TIER not in tiers:
        fail(f"retained tier missing: {PARENT_TIER}")
    check_docs = read(root, "current/check-docs.sh")
    for name in RETIRED_TEST_FILES:
        if name in check_docs:
            fail(f"check-docs.sh references retired per-tier script: {name}")


def validate(root):
    require_tokens("current/PROPOSAL.md", read(root, "current/PROPOSAL.md"), RECORD_TOKENS)
    require_tokens("current/FREEZE_READINESS.md", read(root, "current/FREEZE_READINESS.md"), RECORD_TOKENS)
    require_tokens("current/FREEZE_READINESS.md", read(root, "current/FREEZE_READINESS.md"), K46_CONTROL_SPREAD_TOKENS)
    require_tokens("current/GATE_ARCHITECTURE.md", read(root, "current/GATE_ARCHITECTURE.md"), ARCH_TOKENS)
    check_current_list(root)
    check_rotation_copy(root)
    check_identity(root)
    check_static(root)
    return len(RECORD_TOKENS)


def make_base(root):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="talma-current-tier-"))
    for entry in root.iterdir():
        if entry.name == ".git":
            continue
        if entry.name == "current":
            shutil.copytree(entry, tmp / "current", symlinks=True)
        elif entry.name == "tiers":
            tiers = tmp / "tiers"
            tiers.mkdir()
            for child in sorted(entry.iterdir()):
                if not child.is_dir():
                    continue
                if child.name == PARENT_TIER:
                    shutil.copytree(child, tiers / child.name)
                else:
                    (tiers / child.name).symlink_to(child)
        else:
            (tmp / entry.name).symlink_to(entry)
    return tmp


def run_fault(root, name, mutate, expect):
    tmp = make_base(root)
    try:
        mutate(tmp)
        try:
            validate(tmp)
        except PolicyError as exc:
            if expect not in str(exc):
                fail(f"self-test {name} diagnostic differs: {exc}")
            return
        fail(f"self-test {name} passed mutated tree")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def self_test(root):
    def flip(path):
        data = bytearray(path.read_bytes())
        data[0] ^= 1
        path.write_bytes(bytes(data))

    faults = [
        ("changed_source", lambda t: (t / "current" / "lib" / "cmp" / "data.talma").write_bytes(
            (t / "current" / "lib" / "cmp" / "data.talma").read_bytes() + b"\n"), "compiler source hash differs"),
        ("changed_emit", lambda t: (t / "current" / "lib" / "cmp" / "emit.talma").write_bytes(
            (t / "current" / "lib" / "cmp" / "emit.talma").read_bytes() + b"\n"), "compiler source hash differs"),
        ("changed_seed", lambda t: flip(t / "current" / "frozen.clif"), "seed"),
        ("missing_record_token", lambda t: (t / "current" / "FREEZE_READINESS.md").write_text(
            (t / "current" / "FREEZE_READINESS.md").read_text(encoding="utf-8").replace("talma_k50", "talma_kX"),
            encoding="utf-8"), "missing required token"),
        ("current_extra_file", lambda t: (t / "current" / "extra.txt").write_text("x\n", encoding="utf-8"), "extra file"),
        ("current_missing_file", lambda t: (t / "current" / "test" / "gate_policy_suite.py").unlink(), "missing file"),
        ("retired_arm", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K2b) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_arm_k38", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K38a) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_arm_k39", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K39a) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_arm_k40", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K40a) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_arm_k41", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K41a) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_arm_k42", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K42a) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_arm_k43", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K43a) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_arm_k44", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K44a) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_arm_k45", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K45a) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_arm_k46", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K46a) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_arm_k47", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K47a) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_arm_k48", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K48a) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_arm_k49", lambda t: (t / "current" / "check-step.sh").write_text(
            (t / "current" / "check-step.sh").read_text(encoding="utf-8") + '\nstep "(K49a) retired"\n',
            encoding="utf-8"), "retired"),
        ("retired_script", lambda t: (t / "current" / "test" / "k24_release.py").write_text(
            "#!/usr/bin/env python3\n", encoding="utf-8"), "retired"),
        ("rotation_copy_changed", lambda t: (t / "tiers" / PARENT_TIER / "PROPOSAL.md").write_bytes(
            (t / "tiers" / PARENT_TIER / "PROPOSAL.md").read_bytes() + b"\n"), "rotation copy"),
        ("rotation_copy_mode", lambda t: (t / "tiers" / PARENT_TIER / "check-step.sh").chmod(0o644), "rotation copy mode"),
    ]
    for name, mutate, expect in faults:
        run_fault(root, name, mutate, expect)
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
            print(f"CURRENT TIER POLICY SELFTEST OK: faults={faults}")
            return
        tokens = validate(root)
        print(
            "CURRENT TIER POLICY OK: "
            f"tier={CURRENT_TIER} parent={PARENT_TIER} "
            f"current_files={CURRENT_FILE_COUNT} parent_files={PARENT_FILE_COUNT} "
            f"retained_tiers={RETAINED_TIER_COUNT} changed_compiler_sources=2 "
            f"seed={SEED_SIZE}/{SEED_SHA[:12]} tokens={tokens}"
        )
    except PolicyError as exc:
        print(f"CURRENT TIER POLICY FAIL: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
