#!/usr/bin/env python3
"""Static policy and report validator for the talma_k30 mlLoadModule label-tuple release.

Checks the k30 record, the one-file compiler-source allowlist against retained
tiers/talma_k29/, the retained k29 90-file copy and 90 pins, the current 92-file
list, the preserved F049/F070 carried rows with historical k1/k18..k30 evidence,
F079 resolved closure:3, rows=79, closure=3, no active T-C4 row, no positive
T-C3 met claim, no candidate 3 drop path, the loader label release contract, and
the remaining open debt record. With --validate-report it validates a rendered
k30_release.py report. Reads only static files or one report.
"""

import argparse
import hashlib
import math
import pathlib
import re
import sys

RECORD = "current/OWNERSHIP_RELEASE.md"
LIVE = "current/LIVE_HEAP_CLASSIFICATION.md"
MULTI = "current/MULTI_COMPILE_BASELINE.md"
FINDINGS = "docs/FINDINGS.md"
MILESTONE = "docs/PERFORMANCE_MILESTONE.md"
RUNNER = "current/test/k30_release.py"
POLICY = "current/test/k30_release_policy.py"

SEED_SIZE = 1360269
SEED_SHA = "0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75"
K29_SEED_SIZE = 1360245
K29_SEED_SHA = "fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7"
LOADER_SHA = "b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d"
K29_LOADER_SHA = "399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728"
BASE_SHA = "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54"
BORROW_SHA = "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77"
RC_SHA = "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0"
COMPILER_SHA = "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c"
DRIVER_SHA = "0d7617479ef04061698ce47376c662f902bf61c84ee65828a850144951c92bd8"
K14_CLIF_A_SIZE = 1358871
K14_CLIF_A_SHA = "f414c481c329734b1212c1f164736141a07094ccb5de94064d1a0a03ac8b0628"
K29_FILE_COUNT = 90
CURRENT_FILE_COUNT = 92
RETAINED_TIER_COUNT = 89
CMP_MODULES = 18
COMPILER_SOURCES = 19
CHANGED_SOURCES = {
    "lib/cmp/loader.talma": LOADER_SHA,
}
K28_SEED_SIZE = 1360245
K28_SEED_SHA = "fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7"
K28_LOADER_SHA = K29_LOADER_SHA
K29_PINS = {
    'BOTTLENECK_RESULTS.md': '89c905759889ee5ae598318a56404255c38ed57c83e9eb9e6f396a7ed478d032',
    'BUFFER_RELEASE_PROPOSAL.md': '0d6e358a6f1131944ec27c3f3e66c6fb053c6b520d5d7d82a293911ceedb79f1',
    'COMPILER_BENCHMARK.md': 'f474dd284aa4d7d3c8dc4d4d821d2a23b7be2151e133113699206132991ebb82',
    'FREEZE_READINESS.md': 'c51c940e845f3eacc8123838c69a5103be893a47907ba053fbe36111115ddadd',
    'GATE_COST.md': 'bd6f45e80edebe0160fc265e5d6efc841a41c13d6e9d65b3ae31712bafc4d47d',
    'INSTRUCTION_COST.md': '3cd84fa9fe7e09054431463c148bcc4a74db1e1a375eeaddca0240d7f4c01492',
    'INVALID_READ_TRIAGE.md': '9e733a462e4c2e6a7fe88c306d8d931edd1bd477f108b3b6ced096665d77c743',
    'LIVE_HEAP_CLASSIFICATION.md': '2d27276052ca52318ad25071e63cdc6298f34615ba5d61face544e7e5465c570',
    'MULTI_COMPILE_BASELINE.md': 'af14d56a4396845f8544fb8c031f536a1180992905ce25fb1b06b7415b435df7',
    'OWNERSHIP_RELEASE.md': 'a4ecf5453c06a698f43bf716c9e509d55d94df6d4036a4c4fe1a2d0e4095bb4c',
    'PROPOSAL.md': '3f60bcee5d42256d10e5f4658c2fd43795c1b1bc16b9963ab2c098de59e3ee27',
    'check-docs.sh': 'ac6a29af68067e2b84ff90215082fa041715dd49ae11abef68bc0b777fe39d30',
    'check-step.sh': 'd64a6dff0193654570dc1c6ad1400b7f77dab00c8863b47178b2844cd1583d9e',
    'frozen.clif': 'fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7',
    'lib/cmp/base.talma': 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54',
    'lib/cmp/borrow.talma': '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77',
    'lib/cmp/bytes.talma': '468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d',
    'lib/cmp/data.talma': 'a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2',
    'lib/cmp/diag.talma': 'b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f',
    'lib/cmp/elab.talma': '87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb',
    'lib/cmp/emit.talma': '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    'lib/cmp/lexer.talma': 'df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1',
    'lib/cmp/loader.talma': '399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728',
    'lib/cmp/mono.talma': '3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072',
    'lib/cmp/names.talma': '67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6',
    'lib/cmp/parser.talma': 'e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a',
    'lib/cmp/prelude.talma': 'ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160',
    'lib/cmp/rc.talma': 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0',
    'lib/cmp/reuse.talma': '4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56',
    'lib/cmp/typecheck.talma': '255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39',
    'lib/cmp/types.talma': '1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16',
    'lib/cmp/unroll.talma': 'ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5',
    'src/compiler.talma': 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c',
    'test/bottleneck_policy.py': 'd65d8d8c15b9f43ab612848ebd35273924baf98fc91db595912530fd97319657',
    'test/buffer_release_policy.py': '2e3f74864334c8de8914000a9d02de0ec3c99e243402ec3cd9c6ca24caa47483',
    'test/change_policy.py': '24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4',
    'test/ci_policy.py': '31ef129d1dc6dfe5c6b2ec72362e2454b6bd832b5e0829585cb89396f50a68cf',
    'test/closure_policy.py': '567e2f6f65f15ad964b7670c2a9a25ce3142cd54e7379d1ff07e90020a7edafd',
    'test/compiler_benchmark_policy.py': '19824c944d4915585f25efb61edc3aef46aea09d3647736a18a81bbe875018f7',
    'test/dir_walk_extended.py': '14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c',
    'test/docs_policy.py': '449da2a677d44cf38272afa6fefc5ab82cce10d02732d3971c9e74e9d6a2162f',
    'test/f013_data_no_malloc.talma': '4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b',
    'test/f020_literal_temp.talma': '95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233',
    'test/f027_errcode_min.talma': 'b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca',
    'test/f045_tail_builder.talma': 'b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6',
    'test/f061_raw_ptr_field.talma': '8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45',
    'test/f069_i64min.talma': 'cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5',
    'test/f077_tuple_no_malloc.talma': 'adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb',
    'test/f078_nested_let_control.talma': '1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f',
    'test/f078_stat_binding_drop.talma': 'f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5',
    'test/f079_buffer_rebuild_control.talma': 'db9215b9ae0c6c445a22b8d90fe46609b64f58dfbea9f8c7d91fadf0a739cc39',
    'test/f079_buffer_rebuild_drop.talma': '26c47fbd7dc27faea69afb2fddc5cb51c5ad7fd4278af2c68ada749481286c1d',
    'test/findings_policy.py': 'cfd87fd9e121ac9c026109cd6b124be8388da33805ef1f39d7969f4dd3c86074',
    'test/heap_attribution.py': '6108de4eefe4aa2598a9af227aa9648e30ab62e6d4a91b866cadde4176018ba7',
    'test/instruction_cost_policy.py': '195fd0489e15b0f09b9831c34b971e749ef8dcb52048e6ae07279f8e0ffd95eb',
    'test/k10_dir_walk_probe.talma': '9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82',
    'test/k11_inline_probe.talma': '6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382',
    'test/k12_inline_probe.talma': 'cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542',
    'test/k13_byte_mask_probe.talma': '5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b',
    'test/k14_select_probe.talma': 'c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2',
    'test/k20_growth_ownership.talma': 'a236266eaefe1858c2be224ee4a4bc87cb069ff24a93063416084f5e04587b27',
    'test/k20_growth_policy.py': '1166f217111b3506f53f63bdbe0e1a481b00bdacf967f70bd6bed9fd71a96ff8',
    'test/k20_growth_release.py': 'd2d818f26e01c3324a1f53cd42209c91a6b27872042503e8b50feb2466df9480',
    'test/k21_release.py': 'f596515af6c587d8d402dff3a8bec94e1fa97135caa15651031f24acc178f5fe',
    'test/k21_release_policy.py': '067da0ab8e2184aaa2bb8234763e871d4ef7d2233e0a6735d9d2d00f1a5bd45f',
    'test/k22_valgrind_policy.py': 'c9acaaadf6c342bfeaf57d23311c93d9587b0a76dcb67eee9e23f6317e398dbc',
    'test/k22_valgrind_triage.py': '22326b0302bd2af26aefdf5c8714010c37b71f6d11efc43fc27c2edc8058605d',
    'test/k23_heap_classification.py': 'e1f563deafd6a2bb151c9ed2c75c837863e91d1fa310ecb23c826ceb918d90e8',
    'test/k24_release.py': 'edba1ed72343a74e5aa88b256786372e76862f0ca12418c4bd031169e3eff76f',
    'test/k24_release_policy.py': '2f03b7f3d282f3e1f5b8c7a16564dedaadb3527a0f36def497e1b55d4ea278fc',
    'test/k25_release.py': '486e172f4917c882126c9f76a5064f1067f5dfadd03ea3971ee2589731062c82',
    'test/k25_release_policy.py': '030af5ab012a058655a2dcb216cbe0a8e14e49e75662b790e9b0da683001c772',
    'test/k26_release.py': '735b2481089ae3e59c42d03994c285c42e2015bef34e7f411b36a495d0e97197',
    'test/k26_release_policy.py': '13363984cea10c1ddce280ec2f397ae4700e6d213b4027526d7766897900c287',
    'test/k27_release.py': '4792419938bc40873585294f99e191a248dc06233739900ead245d852c6e47d4',
    'test/k27_release_policy.py': '75d4ad9de5a44d895f493c1d4a62c7cb03d5b3a5e7643ce6b5489913d8ff6818',
    'test/k28_release.py': '4b2c73c93df425d3a30b2300fecb0d7844ccba69436021d8d4ba4992ce23940d',
    'test/k28_release_policy.py': 'fb4c0f1d65c9e7095c406b0f1d3bf53337c86e493b5fbcce392052e64b96a935',
    'test/k29_gate_cost_policy.py': '2c5d8923d70e156d62f6c195347522501155d149dcf7ee7bb0f4fd76c8ea1ee4',
    'test/k8_compiler_probe.talma': 'c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109',
    'test/k9_compiler_probe.talma': '175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0',
    'test/license_policy.py': 'a4b31e225e928a945015033b157d39ae035b21cfdfed44d44a90906e13a33234',
    'test/milestone_policy.py': '807a5b03fa5e9161cef94d1a0314b45981445c51c7548c8a62bc5cf018823f03',
    'test/multi_compile.py': '9a3295a54dd13d29187db20a2c2808c5c939e7b75343e3b46cf681d2869716b0',
    'test/multi_compile_driver.talma': '0d7617479ef04061698ce47376c662f902bf61c84ee65828a850144951c92bd8',
    'test/multi_compile_mark.c': '865de7a286208693f4357158f1bc9b8b7564edcf8ab36aaf1cf65ab762358f5f',
    'test/multi_compile_policy.py': '8dae5857b063540955a53a57ed708f162f054ee9632bf45fe8ad2bae88b0f4b1',
    'test/owned_diag_helper_param.talma': '62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f',
    'test/perf_instructions.py': 'd99e7dec8300091d3e31f8b50628093043430e2558c4007c182711ede4d4185f',
    'test/workload_benchmark_policy.py': '91028364187b5f412a4ab84086267ac6617c182a447815745974bbeab8755b0b',
}

CURRENT_FILES = (
    'BOTTLENECK_RESULTS.md',
    'BUFFER_RELEASE_PROPOSAL.md',
    'COMPILER_BENCHMARK.md',
    'FREEZE_READINESS.md',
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
    'test/change_policy.py',
    'test/ci_policy.py',
    'test/closure_policy.py',
    'test/compiler_benchmark_policy.py',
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
    'test/heap_attribution.py',
    'test/instruction_cost_policy.py',
    'test/k10_dir_walk_probe.talma',
    'test/k11_inline_probe.talma',
    'test/k12_inline_probe.talma',
    'test/k13_byte_mask_probe.talma',
    'test/k14_select_probe.talma',
    'test/k20_growth_ownership.talma',
    'test/k20_growth_policy.py',
    'test/k20_growth_release.py',
    'test/k21_release.py',
    'test/k21_release_policy.py',
    'test/k22_valgrind_policy.py',
    'test/k22_valgrind_triage.py',
    'test/k23_heap_classification.py',
    'test/k24_release.py',
    'test/k24_release_policy.py',
    'test/k25_release.py',
    'test/k25_release_policy.py',
    'test/k26_release.py',
    'test/k26_release_policy.py',
    'test/k27_release.py',
    'test/k27_release_policy.py',
    'test/k28_release.py',
    'test/k28_release_policy.py',
    'test/k29_gate_cost_policy.py',
    'test/k30_release.py',
    'test/k30_release_policy.py',
    'test/k8_compiler_probe.talma',
    'test/k9_compiler_probe.talma',
    'test/license_policy.py',
    'test/milestone_policy.py',
    'test/multi_compile.py',
    'test/multi_compile_driver.talma',
    'test/multi_compile_mark.c',
    'test/multi_compile_policy.py',
    'test/owned_diag_helper_param.talma',
    'test/perf_instructions.py',
    'test/workload_benchmark_policy.py',
)

RECORD_TITLE = "# talma_k30 mlLoadModule label-tuple release"
RECORD_SECTIONS = (
    "## k30 scope and rotation",
    "## k30 mlLoadModule label-tuple ownership and escape contract",
    "## k30 fixed-point protocols",
    "## k30 release evidence and fault isolation",
    "## k30 valgrind, leak-check trigger, and instrument limits",
    "## k30 compiler benchmark",
    "## k30 outcome, findings, and falsifier",
)
K30_CORE_TOKENS = ('talma_k30', 'tiers/talma_k29/', 'copy identity 90/90', '90 pinned sha256 rows', '83 retained tiers', '92 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', 'b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k30_release.py', 'current/test/k30_release_policy.py', 'K30 RELEASE OK', 'K30 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1360269', '0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75', '1358871', 'f414c481c329734b1212c1f164736141a07094ccb5de94064d1a0a03ac8b0628', '2488148', '11777', '2476371', '89532712', '7799496', '81733216', '2489044', '11796', '2477248', '89567160', '7799800', '81767360', '2476352', '81732912', '2477267', '81767664', 'mlLoadModule', 'mlLoadProgram', '19/304', '0/0', '1/16', '18/288', '0 blocks / 0 bytes', 'loader_records', 'raw_buf_list', 'stale element pointers', '`raw_buf_list` process-lifetime owner contract', '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441', '19/2', '38/6', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', '0.188042', '0.170889', '-9.12%', '+21347.27%', 'self-compile free', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K30a', 'K30b', 'K30c', 'K30d', 'bounded parallel doc-policy group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion')
RECORD_TOKENS = K30_CORE_TOKENS + ('loader_records', 'mlLoadModule label-tuple release', 'loader.talma:559-565', 'loader.talma:566-609', 'loader.talma:588-591', 'loader.talma:592-597', 'caller-owned module record', 'frame owns the raw 2-tuple lab', 'no escaping pointer', 'no duplicate pointer', 'no process-exit registry or arena', '19 blocks / 304 bytes', '1 block / 16 bytes', '18 blocks / 288 bytes', 'fault_removed_all', 'fault_removed_direct', 'fault_removed_import', 'fault_double_free', 'fault_before_read', 'valgrind_child_self=0/0', 'valgrind_child_fixed_input=0/0', 'valgrind_child_stdin=0/0', 'valgrind_k14_parent=21/5', 'valgrind_reverted_k22=30811/52', 'no leak-clean claim', 'Rationale:', 'Owner:', 'Trigger:', 'Remaining-debt note:', 'Candidate 2 status:', 'Candidate 3 status:', 'Falsifier:')
LIVE_TOKENS = ('talma_k30', 'tiers/talma_k29/', 'copy identity 90/90', '90 pinned sha256 rows', '83 retained tiers', '92 files', '1 changed compiler-source file', '19 compiler source files', 'current/lib/cmp/loader.talma', 'b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d', '1360269', '0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75', '2488148', '11777', '2476371', '89532712', '7799496', '81733216', '2489044', '11796', '2477248', '89567160', '7799800', '81767360', '2476352', '81732912', '2477267', '81767664', 'mlLoadModule', 'mlLoadProgram', '19/304', '0/0', '1/16', '18/288', '0 blocks / 0 bytes', 'loader_records', 'raw_buf_list', 'stale element pointers', '`raw_buf_list` process-lifetime owner contract', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', 'OUTCOME T-C3=not met', 'no target is marked met')
MULTI_TOKENS = ('talma_k30', 'tiers/talma_k29/', 'copy identity 90/90', '90 pinned sha256 rows', '83 retained tiers', '92 files', '1 changed compiler-source file', '19 compiler source files', 'current/lib/cmp/loader.talma', 'b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d', 'current/test/k30_release.py', 'K30 RELEASE OK', '1360269', '0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75', '2488148', '11777', '2476371', '89532712', '7799496', '81733216', '2489044', '11796', '2477248', '89567160', '7799800', '81767360', 'mlLoadModule', 'mlLoadProgram', '19/304', '0/0', '1/16', '18/288', 'loader_records', 'raw_buf_list', '`raw_buf_list` process-lifetime owner contract', '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441', '0 errors from 0 contexts', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', 'OUTCOME T-C3=not met', 'no target is marked met')
FINDINGS_K30_TOKENS = K30_CORE_TOKENS
K30_GATE_TOKENS = (
    'talma_k30', 'tiers/talma_k29/', 'copy identity 90/90', '90 pinned sha256 rows',
    '83 retained tiers', '92 files', '1 changed compiler-source file',
    'K30 RELEASE OK', 'K30 RELEASE POLICY OK', 'current/GATE_COST.md',
    '1360269', '0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75',
    '2488148', '11777', '2476371', '2489044', '11796', '2477248',
    'mlLoadModule', '19/304', '0/0', '1/16', '18/288', 'loader_records',
    'K30a', 'K30b', 'K30c', 'K30d',
    'bounded parallel doc-policy group', 'concurrency-safe policy cache',
    'no timing threshold', 'no CI timing assertion',
    'OUTCOME T-C3=not met', 'no target is marked met',
    'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved',
    'candidate 2 slice 2', 'explicitly deferred', 'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
)
MET_CLAIM_PATTERN = re.compile(
    r"(?i)\bT-C3\b[^\n]{0,80}\b(?:is|are|was|were)\s+(?:now\s+)?met\b"
    r"|\bT-C3\s*=\s*met\b"
    r"|\bT-C3\s+met\b"
)
FORBIDDEN_DROP_MARKERS = (
    "talmaDropProgram",
    "dropProgramRoot",
    "freeProgramRoot",
    "root_drop_impl",
    "candidate 3 root-drop path implemented",
    "candidate 3 root-drop implementation complete",
    "candidate 3 root-drop implementation landed",
)

# Report validator pins.
EXPECTED_OUTPUT_SHA = "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
EXPECTED_OUTPUT_BYTES = 16491
STDIN_OUTPUT_SHA = "280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985"
STDIN_OUTPUT_BYTES = 15441
CHILD_SEED_SIZE = SEED_SIZE
CHILD_SEED_SHA = SEED_SHA
FAULT_NAMES = ("removed_all", "removed_direct", "removed_import")
PROBE_FAULT_DELTAS = {
    "removed_all": (1, 16),
    "removed_direct": (1, 16),
    "removed_import": (0, 0),
}
EXPECTED_HEAP_LINES = {
    "parent": (
        "malloc=2488148 free=11777 live=2476371 "
        "requested_bytes=89532712 freed_requested_bytes=7799496 "
        "live_requested_bytes=81733216"
    ),
    "child": (
        "malloc=2489044 free=11796 live=2477248 "
        "requested_bytes=89567160 freed_requested_bytes=7799800 "
        "live_requested_bytes=81767360"
    ),
    "x1": (
        "malloc=2488148 free=11796 live=2476352 "
        "requested_bytes=89532712 freed_requested_bytes=7799800 "
        "live_requested_bytes=81732912"
    ),
    "x2": (
        "malloc=2489044 free=11777 live=2477267 "
        "requested_bytes=89567160 freed_requested_bytes=7799496 "
        "live_requested_bytes=81767664"
    ),
}
FAULT_SELF_TOTALS = {
    "removed_all": "malloc=2489044 free=11777 live=2477267",
    "removed_direct": "malloc=2489044 free=11795 live=2477249",
    "removed_import": "malloc=2489044 free=11778 live=2477266",
}
FAULT_BEFORE_READ_PIN = (38, 6)
VG_SKIP_REASON = "valgrind_not_installed"

class ReportError(Exception):
    pass

def fail(message):
    print(f"K30 RELEASE POLICY FAIL: {message}")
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


def k30_body(record):
    start = record.find(RECORD_TITLE + "\n")
    if start == -1:
        fail("k30 release record heading missing")
    if record.count(RECORD_TITLE) != 1:
        fail("k30 release record heading count is not 1")
    return record[start:]


def check_record(root):
    record = read(root, RECORD)
    body = k30_body(record)
    for section in RECORD_SECTIONS:
        if body.count(section + "\n") != 1:
            fail(f"k30 release record section {section} count is not 1")
    order = [body.index(section + "\n") for section in RECORD_SECTIONS]
    if order != sorted(order):
        fail("k30 release record sections are not in order")
    require_tokens("k30 release record", body, RECORD_TOKENS)
    if MET_CLAIM_PATTERN.search(body):
        fail("k30 release record carries a positive T-C3 met claim")
    for field in ("Rationale:", "Owner:", "Trigger:",
                  "Remaining-debt note:", "Candidate 2 status:",
                  "Candidate 3 status:"):
        if field not in body:
            fail(f"deferral field missing: {field}")
    if "3600000" in body or re.search(r"\b1000\b", body) or "t_c3_live_window" in body:
        fail("k30 release record carries T-C3 magic-number wording")
    if "process-exit registry" in body and "no process-exit registry" not in body:
        fail("k30 release record carries affirmative process-exit registry wording")
    if "arena" in body and "no process-exit registry or arena" not in body:
        fail("k30 release record carries affirmative arena wording")
    for marker in FORBIDDEN_DROP_MARKERS:
        if marker in body:
            fail(f"k30 release record carries forbidden candidate 3 drop marker: {marker}")
    if "/tmp/" in body:
        fail("k30 release record carries a /tmp/ path")
    live = read(root, LIVE)
    if live.count("## talma_k30 mlLoadModule label-tuple release\n") != 1:
        fail("k30 live-heap release heading count is not 1")
    live_sec = live[live.find("## talma_k30 mlLoadModule label-tuple release"):]
    require_tokens("k30 live-heap release section", live_sec, LIVE_TOKENS)
    multi = read(root, MULTI)
    if multi.count("## talma_k30 mlLoadModule label-tuple release multi-compile baseline\n") != 1:
        fail("k30 multi-compile heading count is not 1")
    multi_sec = multi[multi.find("## talma_k30 mlLoadModule label-tuple release multi-compile baseline"):]
    require_tokens("k30 multi-compile section", multi_sec, MULTI_TOKENS)
    gate = read(root, "current/GATE_COST.md")
    if gate.count("## k30 gate-cost reduction\n") != 1:
        fail("k30 gate-cost section heading count is not 1")
    gate_sec = gate[gate.find("## k30 gate-cost reduction"):]
    require_tokens("k30 gate-cost section", gate_sec, K30_GATE_TOKENS)
    gate_fields = {}
    for field in ("k30_before_real=", "k30_after_real=", "k30_reduction_seconds=",
                  "k30_local_delta=", "k30_projection_check=",
                  "k30_projection_under_1140=", "k30_parallel_groups_saved=",
                  "instrument=", "command="):
        m = re.search(rf"(?m)^{re.escape(field)}(.+)$", gate_sec)
        if not m or not m.group(1).strip():
            fail(f"k30 gate-cost section missing non-empty field: {field}")
        gate_fields[field] = m.group(1).strip()
    try:
        before = float(gate_fields["k30_before_real="])
        after = float(gate_fields["k30_after_real="])
        reduction = float(gate_fields["k30_reduction_seconds="])
        local_delta = float(gate_fields["k30_local_delta="])
        projected = int(gate_fields["k30_projection_check="])
    except ValueError as exc:
        fail(f"k30 gate-cost malformed numeric field: {exc}")
    expected_reduction = before - after
    if abs(reduction - expected_reduction) > 0.02:
        fail(f"k30 reduction_seconds {reduction} differs from before_real - after_real {expected_reduction:.2f}")
    if reduction <= 0:
        fail("k30 false reduction claim: after_real is not below before_real")
    expected_delta = after - before
    if abs(local_delta - expected_delta) > 0.02:
        fail(f"k30 local_delta {local_delta} differs from after_real - before_real {expected_delta:.2f}")
    expected_projected = 1139 + math.ceil((after - before) * 2.3)
    if projected != expected_projected:
        fail(f"k30 projection check {projected} differs from 1139 + ceil(d * 2.3) {expected_projected}")
    if projected >= 1140:
        fail(f"k30 projected check {projected} is not strictly below 1140")
    if gate_fields["k30_projection_under_1140="] != "yes":
        fail("k30 projection_under_1140 claim expected yes")
    return body


def check_rotation_and_sources(root):
    current = root / "tiers" / "talma_k30"
    current_files = sorted(p.relative_to(current).as_posix()
                           for p in current.rglob("*") if p.is_file())
    if len(current_files) != CURRENT_FILE_COUNT:
        fail(f"current file count is {len(current_files)} expected {CURRENT_FILE_COUNT}")
    if tuple(current_files) != CURRENT_FILES:
        missing = sorted(set(CURRENT_FILES) - set(current_files))
        extra = sorted(set(current_files) - set(CURRENT_FILES))
        fail(f"current exact file list differs: missing={missing[:3]} extra={extra[:3]}")
    for needed in ("test/k30_release.py", "test/k30_release_policy.py",
                   "OWNERSHIP_RELEASE.md", "LIVE_HEAP_CLASSIFICATION.md",
                   "GATE_COST.md"):
        if needed not in current_files:
            fail(f"missing k30 file: current/{needed}")
    tiers = root / "tiers"
    tier_dirs = sorted(p for p in tiers.iterdir() if p.is_dir())
    if len(tier_dirs) != RETAINED_TIER_COUNT:
        fail(f"retained tier count is {len(tier_dirs)} expected {RETAINED_TIER_COUNT}")
    k29 = tiers / "talma_k29"
    if not k29.is_dir():
        fail("missing retained tiers/talma_k29/")
    k29_files = sorted(p.relative_to(k29).as_posix()
                       for p in k29.rglob("*") if p.is_file())
    if len(k29_files) != K29_FILE_COUNT:
        fail(f"tiers/talma_k29 file count is {len(k29_files)} expected {K29_FILE_COUNT}")
    if set(k29_files) != set(K29_PINS):
        fail("tiers/talma_k29 exact file list differs from 90 pin rows")
    if len(K29_PINS) != K29_FILE_COUNT:
        fail(f"k29 pin row count is {len(K29_PINS)} expected {K29_FILE_COUNT}")
    for rel, want in K29_PINS.items():
        got = hashlib.sha256((k29 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"k29 pin drift: tiers/talma_k29/{rel} hash {got} expected {want}")
    k29_seed = (k29 / "frozen.clif").read_bytes()
    if len(k29_seed) != K29_SEED_SIZE or hashlib.sha256(k29_seed).hexdigest() != K29_SEED_SHA:
        fail("retained k29 seed identity differs")
    if not (k29 / "check-step.sh").stat().st_mode & 0o111:
        fail("retained k29 check-step.sh not executable")
    if not (k29 / "check-docs.sh").stat().st_mode & 0o111:
        fail("retained k29 check-docs.sh not executable")
    cur_seed = (current / "frozen.clif").read_bytes()
    if len(cur_seed) != SEED_SIZE or hashlib.sha256(cur_seed).hexdigest() != SEED_SHA:
        fail("retained k30 frozen.clif size or sha256 differs from k30 seed")
    if cur_seed == k29_seed:
        fail("current/frozen.clif unchanged from retained k29 seed")
    cmp_modules = sorted((current / "lib" / "cmp").glob("*.talma"))
    if len(cmp_modules) != CMP_MODULES:
        fail(f"current/lib/cmp module count is {len(cmp_modules)} expected {CMP_MODULES}")
    expected_sources = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in cmp_modules
    ]
    if len(expected_sources) != COMPILER_SOURCES:
        fail(f"compiler source count is {len(expected_sources)} expected {COMPILER_SOURCES}")
    changed = {}
    for rel in expected_sources:
        cur = current / rel
        old = k29 / rel
        if not old.is_file():
            fail(f"retained k29 missing compiler source: {rel}")
        if cur.read_bytes() != old.read_bytes():
            changed[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if changed != CHANGED_SOURCES:
        fail(f"k30 compiler source allowlist changed files: {sorted(changed)}")
    for rel, want in CHANGED_SOURCES.items():
        got = hashlib.sha256((current / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"current/{rel} sha256 is {got} expected {want}")
    for rel, want in (("lib/cmp/base.talma", BASE_SHA),
                      ("lib/cmp/borrow.talma", BORROW_SHA),
                      ("lib/cmp/rc.talma", RC_SHA),
                      ("src/compiler.talma", COMPILER_SHA)):
        got = hashlib.sha256((current / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"current/{rel} sha256 is {got} expected {want}")
    driver = (current / "test" / "multi_compile_driver.talma").read_bytes()
    if hashlib.sha256(driver).hexdigest() != DRIVER_SHA:
        fail("current/test/multi_compile_driver.talma sha256 differs")
    if "(freeVtEntries vt)" not in driver.decode("utf-8"):
        fail("multi_compile_driver.talma missing freeVtEntries call")
    base_text = read(root, "tiers/talma_k30/lib/cmp/base.talma")
    for token in ("(defn readAll ((fd i32)) i64", "(defn readAllGo",
                  "(tuple off buf)"):
        if token not in base_text:
            fail(f"base.talma missing readAll token: {token}")
    loader_text = read(root, "tiers/talma_k30/lib/cmp/loader.talma")
    loader_norm = normalize(re.sub(r"\n\s*;\s*", " ", loader_text))
    for token in ("(extern \"free\"", "(readAll fd)", "(readAll 0)",
                  "(let pair (readAll fd)", "(let pair (readAll 0)",
                  "(getField pair 0)", "(getField pair 1)",
                  "caller-owned raw 2-tuple", "(free pair)",
                  "caller-owned raw 3-tuple", "(tuple 0 0 0)",
                  "(tuple 1 len src)", "(free r)", "(free rr)",
                  "(tuple directP directL)",
                  "(tuple (bufData lb) (bufLen lb))",
                  "(getField lab 0)", "(getField lab 1)",
                  "(let _ (free lab)",
                  "raw 2-tuple lab",
                  "No label-tuple pointer is stored in a module record, surface form, source list, emitted tuple, or later-used structure",
                  "frees lab once in this frame after both field reads and before mlDiagSet",
                  "lab is frame-owned: free this raw 2-tuple once after both"):
        if normalize(token) not in loader_norm:
            fail(f"loader.talma missing release token: {token}")
    if loader_text.count("(readAll fd)") != 1 or loader_text.count("(readAll 0)") != 1:
        fail("loader.talma readAll call-site count differs from 1/1")
    if loader_text.count("(free pair)") != 2:
        fail("loader.talma free pair statement count differs from 2")
    if loader_text.count("caller-owned raw 2-tuple") != 2:
        fail("loader.talma caller-owns contract comment count differs from 2")
    if loader_text.count("(free r)") != 3 or loader_text.count("(free rr)") != 1:
        fail("loader.talma mlTryReadZ tuple free count differs from 3+1")
    if loader_text.count("caller-owned raw 3-tuple") < 3:
        fail("loader.talma caller-owns 3-tuple contract comment count differs")
    if loader_text.count("(free lab)") != 1:
        fail("loader.talma mlLoadModule label free statement count differs from 1")
    file_start = loader_text.index("(defn mlTryReadZ")
    file_text = loader_text[file_start:loader_text.find("(defn mlMissingDetail", file_start)]
    if not (file_text.index("(getField pair 0)")
            < file_text.index("(getField pair 1)")
            < file_text.index("(free pair)")
            < file_text.index("(close fd)")
            < file_text.index("(tuple 1 len src)")):
        fail("loader.talma mlTryReadZ release ordering differs")
    search_start = loader_text.index("(defn mlSearchRoots")
    search_text = loader_text[search_start:loader_text.find("; --- Module graph loading", search_start)]
    if not (search_text.index("(mlTryReadZ (bufData b))")
            < search_text.index("(getField r 0)")
            < search_text.index("(free r)")
            < search_text.rindex("(mlSearchRoots roots idP idL")):
        fail("loader.talma mlSearchRoots failed-path ordering differs")
    load_start = loader_text.index("(defn mlLoadModule")
    load_text = loader_text[load_start:loader_text.find("(defn mlCheckStdinUse", load_start)]
    if not (load_text.index("(getField r 1)")
            < load_text.index("(getField r 2)")
            < load_text.index("(free r)")
            < load_text.index("(let lab")
            < load_text.index("(tuple directP directL)")
            < load_text.index("(tuple (bufData lb) (bufLen lb))")
            < load_text.index("(getField lab 0)")
            < load_text.index("(getField lab 1)")
            < load_text.index("(free lab)")
            < load_text.index("(mlDiagSet labelP labelL)")
            < load_text.index("(listPush (loadI64 (iadd ctx 96)) src)")
            < load_text.index("(tokenize src len)")
            < load_text.index("(mlModNew")):
        fail("loader.talma mlLoadModule release ordering differs")
    if not (load_text.index("(let rr (mlTryReadZ directP)")
            < load_text.index("(free rr)")
            < load_text.index("(mlDie 0 0 (addrOf mlErrRootOpen)")):
        fail("loader.talma mlLoadModule direct-failure release ordering differs")
    stdin_start = loader_text.index("(defn mlLoadProgram")
    stdin_text = loader_text[stdin_start:]
    if not (stdin_text.index("(getField pair 0)")
            < stdin_text.index("(getField pair 1)")
            < stdin_text.index("(free pair)")
            < stdin_text.index("(tokenize src len)")):
        fail("loader.talma stdin release ordering differs")
    for rel in ("src/compiler.talma", "lib/cmp/loader.talma",
                "lib/cmp/base.talma", "lib/cmp/borrow.talma",
                "lib/cmp/rc.talma"):
        text = read(root, "tiers/talma_k30/" + rel)
        for marker in FORBIDDEN_DROP_MARKERS:
            if marker in text:
                fail(f"current/{rel} carries forbidden candidate 3 drop marker: {marker}")
    return loader_text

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


def check_findings(root):
    text = read(root, FINDINGS)
    if MET_CLAIM_PATTERN.search(text):
        fail("findings carries a positive T-C3 met claim")
    rows = parse_findings(text)
    if len(rows) != 79:
        fail(f"docs/FINDINGS.md row count is {len(rows)} expected 79")
    by_id = {row["id"]: row for row in rows}
    for rid, source in (("F049", "prereqs:7:49"), ("F070", "compiler:7:19")):
        row = by_id.get(rid)
        if row is None:
            fail(f"missing carried row {rid}")
        if row["status"] != "carried" or row["source"] != source:
            fail(f"{rid} status or source differs from carried record")
        if not row["carried disposition"].startswith(
            "carried open debt for the long-lived cleanup objective"
        ):
            fail(f"{rid} carried disposition prefix differs")
        if row["owner"] != "long-lived compiler ownership, cleanup, and memory safety objective":
            fail(f"{rid} owner differs")
        if "any release implementation in the long-lived compiler ownership, cleanup, and memory safety objective" not in row["trigger"]:
            fail(f"{rid} trigger missing long-lived release trigger")
        for token in (
            "k1", "k18", "k19", "k20", "k21", "k22", "k23", "k24", "k25", "k26", "k27",
            "current/OWNERSHIP_RELEASE.md",
            "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k23_heap_classification.py",
            "2469148", "81516384", "377239", "14857960",
            "2091909", "66658424",
            "2480936", "9354", "2471582", "89288864", "7692632", "81596232",
            "55 blocks", "3080 bytes",
            "2484236", "11714", "2472522", "89395592", "7771896", "81623696",
            "2353/79024", "2357/79136", "2356/69352",
            "borrow_reuse_tables", "1221/39072", "1131/30184", "1/9768",
            "1223/39136", "1133/30216", "1/9784",
            "1359508", "82 files", "78 retained tiers", "2 changed compiler-source files",
            "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
            "193455/5749512", "7365/2074176", "193544/5742432", "7364/2057792",
            "4/26216", "2/16408", "2/9808",
            "1359822", "84 files", "79 retained tiers", "1 changed compiler-source file",
            "1359982", "86 files", "80 retained tiers",
            "19/304", "1/16", "2486446", "2474708", "89470584", "7798448", "81672136",
            "talma_k28", "talma_k29", "37/888", "19/456", "18/432", "1/24", "82 retained tiers", "90 files", "GATE COST POLICY OK", "current/GATE_COST.md",
            "no target is marked met",
            "T-C3 is not met",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing historical token: {token}")
        for token in FINDINGS_K30_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k30 token: {token}")
        if MET_CLAIM_PATTERN.search(row["closure criterion"]):
            fail(f"{rid} carries a positive T-C3 met claim")
    f079 = by_id.get("F079")
    if f079 is None or f079["status"] != "resolved" or f079["source"] != "closure:3":
        fail("F079 row is not resolved closure:3")
    if "rows=79" not in text or "closure=3" not in text:
        fail("findings register missing rows=79 or closure=3")
    milestone = read(root, MILESTONE)
    if MET_CLAIM_PATTERN.search(milestone):
        fail("milestone carries a positive T-C3 met claim")
    if any(line.startswith("| T-C4 |") for line in milestone.splitlines()):
        fail("milestone active target table carries a T-C4 row")
    if len([line for line in milestone.splitlines() if line.startswith("| T-C3 |")]) != 1:
        fail("milestone active T-C3 row count is not 1")


def parse_mc_line(line):
    parts = line.split()
    tag = parts[1]
    cycle = int(parts[2].split("=", 1)[1])
    fields = {}
    for item in parts[3:]:
        if "=" in item:
            key, value = item.split("=", 1)
            fields[key] = int(value) if re.fullmatch(r"-?[0-9]+", value) else value
    return tag, cycle, fields


def validate_report_text(text):
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K30 RELEASE OK: "):
        raise ReportError("missing K30 RELEASE OK line")
    first = lines[0]
    required = (
        f"child_seed_size={CHILD_SEED_SIZE}",
        f"child_seed_sha256={CHILD_SEED_SHA}",
        f"output_sha256={EXPECTED_OUTPUT_SHA}",
        f"output_bytes={EXPECTED_OUTPUT_BYTES}",
        f"stdin_output_sha256={STDIN_OUTPUT_SHA}",
        f"stdin_output_bytes={STDIN_OUTPUT_BYTES}",
        "parent_mlLoadModule=19/304",
        "child_mlLoadModule=0/0",
        "release_blocks=19 release_bytes=304",
        "parent_source_release=19/304",
        "fault_removed_all=[mlLoadModule=19/304 release_delta=19/304 assertion=failed-as-expected]",
        "fault_removed_direct=[mlLoadModule=1/16 release_delta=1/16 assertion=failed-as-expected]",
        "fault_removed_import=[mlLoadModule=18/288 release_delta=18/288 assertion=failed-as-expected]",
        "fixed_per_cycle_release=1/16",
        "fixed_removed_all_delta=1/16",
        "fixed_removed_direct_delta=1/16",
        "fixed_removed_import_delta=0/0",
        "stdin_good_mlLoadModule=0/0",
        "stdin_good_mlLoadProgram=1/32",
        "stdin_removed_all_mlLoadModule=0/0",
        "stdin_removed_direct_mlLoadModule=0/0",
        "stdin_removed_import_mlLoadModule=0/0",
        "stdin_release_delta=0/0",
        "stdin_removed_all_delta=0/0",
        "stdin_removed_direct_delta=0/0",
        "stdin_removed_import_delta=0/0",
        "stdin_good_fault_output_equal=yes",
        "fault_per_cycle_malloc_equality=yes",
        "fault_double_free=[heap_failed=yes",
        "fault_before_read=[valgrind=",
        "leak_check=no",
        "OUTCOME T-C3=not met",
    )
    for token in required:
        if token not in first:
            raise ReportError(f"report missing token: {token}")
    full_vg = (
        "valgrind_child_self=0/0",
        "valgrind_child_fixed_input=0/0",
        "valgrind_child_stdin=0/0",
        "valgrind_k14_parent=21/5",
        "valgrind_reverted_k22=30811/52",
        f"fault_before_read=[valgrind={FAULT_BEFORE_READ_PIN[0]}/{FAULT_BEFORE_READ_PIN[1]} assertion=failed-as-expected]",
    )
    skip = f"skip-reason-{VG_SKIP_REASON}"
    skip_vg = (
        f"valgrind_child_self={skip}",
        f"valgrind_child_fixed_input={skip}",
        f"valgrind_child_stdin={skip}",
        f"valgrind_k14_parent={skip}",
        f"valgrind_reverted_k22={skip}",
    )
    if all(token in first for token in full_vg):
        vg_mode = "full"
    elif all(token in first for token in skip_vg):
        vg_mode = "skip"
    else:
        raise ReportError("report Valgrind pins missing or mixed")
    counts = {
        "HEAP ": 4, "ISOLATED ": 1,
        "MC parent ": 7, "MC child ": 7,
        "MC fault_removed_all ": 7, "MC fault_removed_direct ": 7,
        "MC fault_removed_import ": 7,
        "FIXED ": 1, "FAULT ": 5, "STDIN ": 4,
        "VALGRIND ": 1, "INSTRUMENT_LIMITS ": 1,
    }
    for prefix, count in counts.items():
        if sum(1 for line in lines if line.startswith(prefix)) != count:
            raise ReportError(f"report line {prefix.strip()} count is not {count}")
    heap_rows = {
        "parent": "mlLoadModule=19/304 mlLoadProgram=1/32",
        "child": "mlLoadModule=0/0 mlLoadProgram=1/32",
        "x1": "mlLoadModule=0/0 mlLoadProgram=1/32",
        "x2": "mlLoadModule=19/304 mlLoadProgram=1/32",
    }
    for tag in ("parent", "child", "x1", "x2"):
        prefix = f"HEAP {tag} "
        line = next((l for l in lines if l.startswith(prefix)), None)
        if line is None:
            raise ReportError(f"report missing HEAP {tag} line")
        expected = EXPECTED_HEAP_LINES[tag]
        if expected not in text:
            raise ReportError(f"HEAP {tag} totals differ from recorded k30 values")
        if heap_rows[tag] not in line:
            raise ReportError(f"HEAP {tag} caller rows differ from recorded k30 rows")
    for tag in FAULT_NAMES:
        expected = FAULT_SELF_TOTALS[tag]
        if expected not in text:
            raise ReportError(f"FAULT {tag} totals differ from recorded k30 values")
    m_stdin = re.search(r"stdin_output_sha256=([0-9a-f]{64}) stdin_output_bytes=(\d+)", first)
    if m_stdin is None:
        raise ReportError("report stdin output identity missing")
    if m_stdin.group(1) != STDIN_OUTPUT_SHA or int(m_stdin.group(2)) != STDIN_OUTPUT_BYTES:
        raise ReportError("report stdin output identity differs from k27 pin")
    if not re.search(r"STDIN good .*output_sha256=" + m_stdin.group(1) + r" output_bytes=" + m_stdin.group(2), text):
        raise ReportError("report STDIN good output identity differs")
    if "delta_explained=mlLoadModule" not in text:
        raise ReportError("isolated delta explanation missing")
    if "single_input_limitation=current_test_k14_select_probe_only" not in text:
        raise ReportError("single-input limitation missing")
    if "stdin_control_only=yes" not in text:
        raise ReportError("stdin control-only marker missing")
    if "leak_cleanliness=not_asserted" not in text:
        raise ReportError("leak-check instrument limit missing")
    if "libc-malloc-free-only" not in text:
        raise ReportError("interposer instrument limit missing")
    if "leak_check_trigger=later_charter_or_named_tool_requirement_for_leak_check_enabled_instrument" not in text:
        raise ReportError("leak-check trigger missing")
    mc = {}
    for line in lines:
        if line.startswith("MC "):
            tag, cycle, fields = parse_mc_line(line)
            mc.setdefault(tag, {})[cycle] = fields
    for tag in ("parent", "child", "fault_removed_all",
                "fault_removed_direct", "fault_removed_import"):
        if sorted(mc.get(tag, {})) != list(range(0, 7)):
            raise ReportError(f"MC {tag} cycles are missing")
    for tag, expected in PROBE_FAULT_DELTAS.items():
        mc_tag = f"fault_{tag}"
        for cycle in range(0, 7):
            cf = mc["child"][cycle]
            ff = mc[mc_tag][cycle]
            if ff["malloc"] != cf["malloc"]:
                raise ReportError(
                    f"MC {mc_tag} cycle {cycle} malloc differs from child")
            if cycle > 0:
                cb = mc["child"][cycle - 1]
                fb = mc[mc_tag][cycle - 1]
                g_free = cf["free"] - cb["free"]
                f_free = ff["free"] - fb["free"]
                g_bytes = (cf["freed_requested_bytes"]
                           - cb["freed_requested_bytes"])
                f_bytes = (ff["freed_requested_bytes"]
                           - fb["freed_requested_bytes"])
                delta = (g_free - f_free, g_bytes - f_bytes)
                if delta != expected:
                    raise ReportError(
                        f"MC {mc_tag} cycle {cycle} release delta {delta} "
                        f"expected {expected}")
    for line in lines:
        if line.startswith("FAULT double_free "):
            if vg_mode == "full":
                m = re.search(r"valgrind_errors=(\d+) valgrind_contexts=(\d+)", line)
                if m is None or int(m.group(1)) <= 0 or int(m.group(2)) <= 0:
                    raise ReportError("double-free fault lacks positive Valgrind errors")
                if "heap_failed=yes" not in line or "assertion=failed-as-expected" not in line:
                    raise ReportError("double-free fault lacks failed assertion")
            else:
                if f"valgrind=skip reason={VG_SKIP_REASON}" not in line:
                    raise ReportError("double-free fault skip lacks named reason")
                if "assertion=preserved-by-named-skip" not in line:
                    raise ReportError("double-free fault skip lacks preserved marker")
        if line.startswith("FAULT before_read "):
            if vg_mode == "full":
                m = re.search(r"valgrind_errors=(\d+) valgrind_contexts=(\d+)", line)
                if m is None or int(m.group(1)) <= 0 or int(m.group(2)) <= 0:
                    raise ReportError("before-read fault lacks positive Valgrind errors")
                if "assertion=failed-as-expected" not in line:
                    raise ReportError("before-read fault lacks failed assertion")
            else:
                if f"valgrind=skip reason={VG_SKIP_REASON}" not in line:
                    raise ReportError("before-read fault skip lacks named reason")
                if "assertion=preserved-by-named-skip" not in line:
                    raise ReportError("before-read fault skip lacks preserved marker")
        if line.startswith("VALGRIND "):
            if vg_mode == "full":
                for token in ("0/0", "21/5", "30811/52", "0 errors from 0 contexts",
                              "fault_double_free=", "fault_before_read="):
                    if token not in line:
                        raise ReportError(f"VALGRIND line missing token: {token}")
            else:
                if f"status=skip reason={VG_SKIP_REASON}" not in line:
                    raise ReportError("VALGRIND skip line lacks named reason")
                if "pins=preserved-by-named-skip" not in line:
                    raise ReportError("VALGRIND skip line lacks preserved pins marker")
    if "OUTCOME T-C3=not met" in text and re.search(
            r"(?i)\bT-C3\b[^\n]{0,80}\b(?:is|are|was|were)\s+(?:now\s+)?met\b"
            r"|\bT-C3\s*=\s*met\b|\bT-C3\s+met\b", text):
        raise ReportError("report carries a positive T-C3 met claim")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--validate-report", default=None)
    args = ap.parse_args()
    if args.validate_report:
        try:
            text = pathlib.Path(args.validate_report).read_text(encoding="utf-8")
            validate_report_text(text)
        except (OSError, ReportError) as exc:
            fail(f"cannot read report: {exc}" if isinstance(exc, OSError) else str(exc))
        print("K30 RELEASE POLICY OK: report_valid=yes release_blocks=19 "
              "release_bytes=304 faults=5 stdin_delta=0/0 outcome=not_met")
        return 0
    root = pathlib.Path(args.root).resolve()
    check_record(root)
    check_rotation_and_sources(root)
    check_findings(root)
    print(
        "K30 RELEASE POLICY OK: "
        f"sections={len(RECORD_SECTIONS)} tokens={len(RECORD_TOKENS)} "
        "candidate2_slice2=deferred candidate3=not_started "
        "allowlist=1 changed=loader unchanged_cmp=17 "
        "k29_files=90 k29_pins=90 current_files=92 retained_tiers=89 "
        "seed=1360269 release=19/304 rows=79 closure=3 "
        "f049_f070=carried f079=resolved t_c3=not_met"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
