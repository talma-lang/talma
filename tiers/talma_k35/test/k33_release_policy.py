#!/usr/bin/env python3
"""Static policy and report validator for the talma_k33 loader name-extractor result-tuple release.

Checks the k33 record, the one-file compiler-source allowlist against retained
tiers/talma_k32/, the retained k32 96-file copy and 96 pins, the current 98-file
list, the preserved F049/F070 carried rows with historical k1/k18..k33 evidence,
F079 resolved closure:3, rows=79, closure=3, no active T-C4 row, no positive
T-C3 met claim, no candidate 3 drop path, the loader mlMangleName/root-main
release contract, and the remaining open debt record. With --validate-report it
validates a rendered k33_release.py report. Reads only static files or one report.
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
RUNNER = "current/test/k33_release.py"
POLICY = "current/test/k33_release_policy.py"

SEED_SIZE = 1360923
SEED_SHA = "dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1"
K32_SEED_SIZE = 1360608
K32_SEED_SHA = "ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559"
LOADER_SHA = "baff08bb00dbdd5234fdf723279d479ecc1a631412ef935c1d69a2beabfca171"
K32_LOADER_SHA = "fd25cdcac6cb54ecaf0269a52d82d7be95f133a0db750f2d54aabd2c197cf071"
BASE_SHA = "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54"
BORROW_SHA = "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77"
RC_SHA = "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0"
COMPILER_SHA = "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c"
DRIVER_SHA = "0d7617479ef04061698ce47376c662f902bf61c84ee65828a850144951c92bd8"
K14_CLIF_A_SIZE = 1359525
K14_CLIF_A_SHA = "869c967e9d049e5cacd4474e5db21e6903dd518612bf7dab479841a65fbe46b3"
K32_FILE_COUNT = 96
CURRENT_FILE_COUNT = 98
RETAINED_TIER_COUNT = 88
CMP_MODULES = 18
COMPILER_SOURCES = 19
CHANGED_SOURCES = {
    "lib/cmp/loader.talma": LOADER_SHA,
}
K32_PINS = {
    'BOTTLENECK_RESULTS.md': '89c905759889ee5ae598318a56404255c38ed57c83e9eb9e6f396a7ed478d032',
    'BUFFER_RELEASE_PROPOSAL.md': '0d6e358a6f1131944ec27c3f3e66c6fb053c6b520d5d7d82a293911ceedb79f1',
    'COMPILER_BENCHMARK.md': '9cb63754fb23fa66fb0309d3b0ab5b4852d481cc576680a369917a2db498c53a',
    'FREEZE_READINESS.md': 'ce05e92bf3ddd93ad7ce63fde85b24c78e7a4c08d56177a9b11bd4d6dd4296e3',
    'GATE_COST.md': '77dd95640b6b153e4576e6a4a6a6da8722bbdf1f73e0eaa072c8c0df64ce2212',
    'INSTRUCTION_COST.md': '3cd84fa9fe7e09054431463c148bcc4a74db1e1a375eeaddca0240d7f4c01492',
    'INVALID_READ_TRIAGE.md': '9e733a462e4c2e6a7fe88c306d8d931edd1bd477f108b3b6ced096665d77c743',
    'LIVE_HEAP_CLASSIFICATION.md': 'fe47e597a08e4dbbcde2f03e7d0c01e36ecf951c7c08a542cb230791126d9146',
    'MULTI_COMPILE_BASELINE.md': 'e6a6957ba932f05944504fac2a51826727035b5abee0e3920a941c4aeb6cf1a1',
    'OWNERSHIP_RELEASE.md': 'f6eab20a5c0b878f1d89e2e0c4eff8b03bf46d15f618ec94d71de54841ce32b5',
    'PROPOSAL.md': 'dda8d51361b05b253141e4410f4f04d160eb3b6ac5ea253ade3d79d33abe5a41',
    'check-docs.sh': 'ac6a29af68067e2b84ff90215082fa041715dd49ae11abef68bc0b777fe39d30',
    'check-step.sh': '66a6b9adc432db03ab86520dae4bec092e475872801c3417071e8175429d83a6',
    'frozen.clif': 'ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559',
    'lib/cmp/base.talma': 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54',
    'lib/cmp/borrow.talma': '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77',
    'lib/cmp/bytes.talma': '468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d',
    'lib/cmp/data.talma': 'a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2',
    'lib/cmp/diag.talma': 'b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f',
    'lib/cmp/elab.talma': '87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb',
    'lib/cmp/emit.talma': '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    'lib/cmp/lexer.talma': 'df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1',
    'lib/cmp/loader.talma': 'fd25cdcac6cb54ecaf0269a52d82d7be95f133a0db750f2d54aabd2c197cf071',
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
    'test/compiler_benchmark_policy.py': '857f33b7cc0eb4d4e958d9be0865d6e90ff57a5b95c5c048be538eb1bbca4534',
    'test/dir_walk_extended.py': '14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c',
    'test/docs_policy.py': 'c56efb230cfe6ad93f51e25bea22a382655d12550b05c27f993611a2f3130abd',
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
    'test/findings_policy.py': 'acab999d82ea9b069fe21966687e60215667edee6f871ab79422c1c8b5d82643',
    'test/heap_attribution.py': '6108de4eefe4aa2598a9af227aa9648e30ab62e6d4a91b866cadde4176018ba7',
    'test/instruction_cost_policy.py': '195fd0489e15b0f09b9831c34b971e749ef8dcb52048e6ae07279f8e0ffd95eb',
    'test/k10_dir_walk_probe.talma': '9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82',
    'test/k11_inline_probe.talma': '6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382',
    'test/k12_inline_probe.talma': 'cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542',
    'test/k13_byte_mask_probe.talma': '5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b',
    'test/k14_select_probe.talma': 'c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2',
    'test/k20_growth_ownership.talma': 'a236266eaefe1858c2be224ee4a4bc87cb069ff24a93063416084f5e04587b27',
    'test/k20_growth_policy.py': '7c0590e44394226b2056a505bca6eb3a98ccde525872bdf6d1fb856fdc09f3e8',
    'test/k20_growth_release.py': 'd2d818f26e01c3324a1f53cd42209c91a6b27872042503e8b50feb2466df9480',
    'test/k21_release.py': 'f596515af6c587d8d402dff3a8bec94e1fa97135caa15651031f24acc178f5fe',
    'test/k21_release_policy.py': '9a41ab6442195552523a689e412cf7e1ead708d6fd8bcb3841c1d0ebf1d135f8',
    'test/k22_valgrind_policy.py': 'b54a0df39558ef69323fbff13d57e8c6fab21a64eb545b8083549e0630faa44e',
    'test/k22_valgrind_triage.py': '22326b0302bd2af26aefdf5c8714010c37b71f6d11efc43fc27c2edc8058605d',
    'test/k23_heap_classification.py': '7b673417662d9e7f135345fbc3b549628e9cc552b695e934c982230a88abee91',
    'test/k24_release.py': 'edba1ed72343a74e5aa88b256786372e76862f0ca12418c4bd031169e3eff76f',
    'test/k24_release_policy.py': '2b27fe86b0c50289e6c3f8aded89612ac0582a94caf96ccf64720f22c0d75fd7',
    'test/k25_release.py': '486e172f4917c882126c9f76a5064f1067f5dfadd03ea3971ee2589731062c82',
    'test/k25_release_policy.py': 'dad2a3be653e83ff25bb838f1989a215bb3b50483a3de76078baed806c0a1290',
    'test/k26_release.py': '735b2481089ae3e59c42d03994c285c42e2015bef34e7f411b36a495d0e97197',
    'test/k26_release_policy.py': '56ee25a43e9eae05b985ac12af0213edfbe505e3725154b8fecbaf02ebbabcbc',
    'test/k27_release.py': '4792419938bc40873585294f99e191a248dc06233739900ead245d852c6e47d4',
    'test/k27_release_policy.py': 'eff94028e67ed5f55ac32f8d3ec2d47b8b8ed7eed4e5db92e099fd936f4caeae',
    'test/k28_release.py': '5ff02ff35f505d63db9466bb9bea6687661bfae1f68f77ee9ebad9f26658497c',
    'test/k28_release_policy.py': '248a11b955e0b740777e8bf3aba3070e40fea835239b1c5f8b5fec49e49b36ec',
    'test/k29_gate_cost_policy.py': '8e2a5d8f6bb4493fcc7af12a35194af1c6c6ea397c2e25ff7ceacce853abbb2f',
    'test/k30_release.py': '8ee878bdf353ab099574e559c21ff8adc7937944f960d3cd1c896cf292f27a4a',
    'test/k30_release_policy.py': 'a065332ab8fafbfdd145c782ae9e915d33d5e72ce91e63b957a10ede1f50bb66',
    'test/k31_release.py': '7407eaff10e5274fda7e29803cd9c076cc11f3ca07bb19790c8eb28421961cfe',
    'test/k31_release_policy.py': '1d68b69c92ca78a539c0b153c17831286d59fbafa974bb784b2a01dcc1332efd',
    'test/k32_release.py': '6d05f9eb3a6da117bb7eff7b8a7a45a7cb2c9c3dae23454702c57e85b468ee3f',
    'test/k32_release_policy.py': 'b3c4a1772902057160368b3315b8be50cb58c04120686f284415182001e691b5',
    'test/k8_compiler_probe.talma': 'c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109',
    'test/k9_compiler_probe.talma': '175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0',
    'test/license_policy.py': '3be5277d161ce3e67216abfc92f2e45898ba13822a6a9cf0e3c0e26368f95139',
    'test/milestone_policy.py': 'd48389017e0ee7a031abe2f999ddff83d7c7787dd60bee078bd8ce87eed8163a',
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
    'test/k31_release.py',
    'test/k31_release_policy.py',
    'test/k32_release.py',
    'test/k32_release_policy.py',
    'test/k33_release.py',
    'test/k33_release_policy.py',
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

RECORD_TITLE = "# talma_k33 loader name-extractor result-tuple release"
RECORD_SECTIONS = (
    "## k33 scope and rotation",
    "## k33 name-extractor result-tuple ownership and escape contract",
    "## k33 fixed-point protocols",
    "## k33 release evidence and fault isolation",
    "## k33 valgrind, leak-check trigger, and instrument limits",
    "## k33 compiler benchmark",
    "## k33 outcome, findings, and falsifier",
)
K31_CORE_TOKENS = ('talma_k31', 'tiers/talma_k30/', 'copy identity 92/92', '92 pinned sha256 rows', '84 retained tiers', '94 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', 'a036436732513d8837cf94bd3b76a8d60c825c505925991ebf66f12efa0b8835', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k31_release.py', 'current/test/k31_release_policy.py', 'K31 RELEASE OK', 'K31 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1360293', '7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa', '1358895', 'e22caa171cd708c1643c7117445a5e94f73ded8fabc42738b29d523c00781bfd', '2489044', '11796', '2477248', '89567160', '7799800', '81767360', '2489876', '11815', '2478061', '89598240', '7800104', '81798136', '2477229', '81767056', '2478080', '81798440', 'mlEncodeId', 'mlLoadProgram', '19/304', '0/0', '1/16', '0 blocks / 0 bytes', 'loader_records', 'raw_buf_list', 'stale element pointers', '`raw_buf_list` process-lifetime owner contract', '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441', '19/2', '38/6', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', '0.189392', '0.174710', '-7.75%', '+21381.82%', 'self-compile free', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K31a', 'K31b', 'K31c', 'K31d', 'bounded parallel release-runner group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion')
K32_CORE_TOKENS = ('talma_k32', 'tiers/talma_k31/', 'copy identity 94/94', '94 pinned sha256 rows', '85 retained tiers', '96 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', 'fd25cdcac6cb54ecaf0269a52d82d7be95f133a0db750f2d54aabd2c197cf071', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k32_release.py', 'current/test/k32_release_policy.py', 'K32 RELEASE OK', 'K32 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1360608', 'ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559', '1359210', '4940d74729b3531e593a3c17209b9a6b3ee9cf110d0560a150bd8e5c1e22e5c5', '2489876', '11815', '2478061', '89598240', '7800104', '81798136', '2491833', '13219', '2478614', '89667112', '7822584', '81844528', '2476658', '81775688', '2480017', '81866976', 'mlMangleName', 'mlCollectDefnEntry', 'mlLoadProgram', '1402/22432', '1/16', '0/0', '1403/22448', '973/15568', '364/5824', '11/176', '55/880', '22/352', '36/576', '31/496', '2/32', 'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776', '364/1', '728/2', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K32a', 'K32b', 'K32c', 'K32d', 'bounded parallel release-runner group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion', '0.188742', '0.171405', '-9.19%', '+23934.55%', 'self-compile free')
K33_CORE_TOKENS = ('talma_k33', 'tiers/talma_k32/', 'copy identity 96/96', '96 pinned sha256 rows', '86 retained tiers', '98 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', 'baff08bb00dbdd5234fdf723279d479ecc1a631412ef935c1d69a2beabfca171', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k33_release.py', 'current/test/k33_release_policy.py', 'K33 RELEASE OK', 'K33 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1360923', 'dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1', '1359525', '869c967e9d049e5cacd4474e5db21e6903dd518612bf7dab479841a65fbe46b3', '2491833', '13219', '2478614', '89667112', '7822584', '81844528', '2495803', '15913', '2479890', '89810064', '7908968', '81901096', '2475918', '81758080', '2482586', '81987544', 'mlDefnName', 'mlBytesName', 'mlDataTypeName', 'mlLoadProgram', '1946/62272', '728/23296', '22/880', '1/32', '0/0', '2696/86448', '973/31136', '364/11648', '11/440', '44/1408', '68/2208', '31/992', '1/32', '2/80', 'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776', '364/1', '1456/4', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K33a', 'K33b', 'K33c', 'K33d', 'bounded parallel release-runner group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion', '0.194420', '0.175729', '-9.61%', '+28832.73%', 'self-compile free')
RECORD_TOKENS = K33_CORE_TOKENS + (
    'loader_records',
    'mlDefnName, mlBytesName, and mlDataTypeName raw result-tuple release',
    'loader.talma:741-757', 'loader.talma:760-769', 'loader.talma:772-795',
    'loader.talma:798-817', 'loader.talma:820-836', 'loader.talma:908-926',
    'loader.talma:1590-1610', 'loader.talma:1656-1672', 'loader.talma:1675-1686',
    'caller-owned raw 4-tuple', 'caller-owned raw 5-tuple', 'caller-owns-return',
    'no escaping pointer', 'no duplicate pointer',
    'no process-exit registry or arena', '2696 blocks / 86448 bytes',
    '44 blocks / 1408 bytes', 'fault_removed_all',
    'fault_removed_defn_collect', 'fault_removed_defn_rewrite',
    'fault_removed_bytes_collect', 'fault_removed_bytes_rewrite',
    'fault_removed_data_collect', 'fault_removed_data_rewrite',
    'fault_double_free', 'fault_before_read',
    'valgrind_child_self=0/0', 'valgrind_child_fixed_input=0/0',
    'valgrind_child_stdin=0/0', 'valgrind_child_k9=0/0',
    'valgrind_k14_parent=21/5', 'valgrind_reverted_k22=30811/52',
    'no leak-clean claim', 'Rationale:', 'Owner:', 'Trigger:',
    'Remaining-debt note:', 'Candidate 2 status:', 'Candidate 3 status:',
    'Falsifier:',
)
LIVE_TOKENS = K33_CORE_TOKENS + (
    'loader_records', 'raw_buf_list', 'stale element pointers',
    '`raw_buf_list` process-lifetime owner contract',
)
MULTI_TOKENS = K33_CORE_TOKENS + (
    'loader_records', 'raw_buf_list', 'stale element pointers',
    '`raw_buf_list` process-lifetime owner contract',
)
FINDINGS_K33_TOKENS = K33_CORE_TOKENS
K33_GATE_TOKENS = (
    'talma_k33', 'tiers/talma_k32/', 'copy identity 96/96',
    '96 pinned sha256 rows', '86 retained tiers', '98 files',
    '1 changed compiler-source file', 'K33 RELEASE OK', 'K33 RELEASE POLICY OK',
    'current/GATE_COST.md', '1360923',
    'dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1',
    '2491833', '13219', '2478614', '2495803', '15913', '2479890',
    'mlDefnName', 'mlBytesName', 'mlDataTypeName', 'mlLoadProgram',
    '1946/62272', '728/23296', '22/880', '1/32', '0/0',
    '2696/86448', '973/31136', '364/11648', '11/440', '44/1408',
    '68/2208', '31/992', '2/80', 'loader_records',
    'K33a', 'K33b', 'K33c', 'K33d',
    'bounded parallel release-runner group', 'concurrency-safe policy cache',
    'no timing threshold', 'no CI timing assertion',
    '1148 s', '52 s margin', 'check 20 minutes', 'platform-arm64 15 minutes',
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
K9_OUTPUT_SHA = "b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d"
K9_OUTPUT_BYTES = 28776
CHILD_SEED_SIZE = SEED_SIZE
CHILD_SEED_SHA = SEED_SHA
FAULT_NAMES = ("removed_all", "removed_defn_collect", "removed_defn_rewrite",
               "removed_bytes_collect", "removed_bytes_rewrite",
               "removed_data_collect", "removed_data_rewrite")
PROBE_FAULT_DELTAS = {"removed_all": (44, 1408)}
K9_FAULT_DELTAS = {
    "removed_all": (68, 2208),
    "removed_defn_collect": (31, 992),
    "removed_defn_rewrite": (31, 992),
    "removed_bytes_collect": (1, 32),
    "removed_bytes_rewrite": (1, 32),
    "removed_data_collect": (2, 80),
    "removed_data_rewrite": (2, 80),
}
EXPECTED_HEAP_LINES = {
    "parent": "malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528",
    "child": "malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096",
    "x1": "malloc=2491833 free=15915 live=2475918 requested_bytes=89667112 freed_requested_bytes=7909032 live_requested_bytes=81758080",
    "x2": "malloc=2495803 free=13217 live=2482586 requested_bytes=89810064 freed_requested_bytes=7822520 live_requested_bytes=81987544",
}
FAULT_SELF_DELTAS = {
    "removed_all": (2696, 86448),
    "removed_defn_collect": (973, 31136),
    "removed_defn_rewrite": (973, 31136),
    "removed_bytes_collect": (364, 11648),
    "removed_bytes_rewrite": (364, 11648),
    "removed_data_collect": (11, 440),
    "removed_data_rewrite": (11, 440),
}
FAULT_SELF_TOTALS = {
    "removed_all": "malloc=2495803 free=13217 live=2482586",
    "removed_defn_collect": "malloc=2495803 free=14940 live=2480863",
    "removed_defn_rewrite": "malloc=2495803 free=14940 live=2480863",
    "removed_bytes_collect": "malloc=2495803 free=15549 live=2480254",
    "removed_bytes_rewrite": "malloc=2495803 free=15549 live=2480254",
    "removed_data_collect": "malloc=2495803 free=15902 live=2479901",
    "removed_data_rewrite": "malloc=2495803 free=15902 live=2479901",
}
FAULT_DOUBLE_FREE_PIN = (364, 1)
FAULT_BEFORE_READ_PIN = (1456, 4)
VG_SKIP_REASON = "valgrind_not_installed"

class ReportError(Exception):
    pass

def fail(message):
    print(f"K33 RELEASE POLICY FAIL: {message}")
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


def k33_body(record):
    start = record.find(RECORD_TITLE + "\n")
    if start == -1:
        fail("k33 release record heading missing")
    if record.count(RECORD_TITLE) != 1:
        fail("k33 release record heading count is not 1")
    return record[start:]


def check_record(root):
    record = read(root, RECORD)
    body = k33_body(record)
    for section in RECORD_SECTIONS:
        if body.count(section + "\n") != 1:
            fail(f"k33 release record section {section} count is not 1")
    order = [body.index(section + "\n") for section in RECORD_SECTIONS]
    if order != sorted(order):
        fail("k33 release record sections are not in order")
    require_tokens("k33 release record", body, RECORD_TOKENS)
    if MET_CLAIM_PATTERN.search(body):
        fail("k33 release record carries a positive T-C3 met claim")
    for field in ("Rationale:", "Owner:", "Trigger:",
                  "Remaining-debt note:", "Candidate 2 status:",
                  "Candidate 3 status:"):
        if field not in body:
            fail(f"deferral field missing: {field}")
    if "3600000" in body or re.search(r"\b1000\b", body) or "t_c3_live_window" in body:
        fail("k33 release record carries T-C3 magic-number wording")
    if "process-exit registry" in body and "no process-exit registry" not in body:
        fail("k33 release record carries affirmative process-exit registry wording")
    if "arena" in body and "no process-exit registry or arena" not in body:
        fail("k33 release record carries affirmative arena wording")
    for marker in FORBIDDEN_DROP_MARKERS:
        if marker in body:
            fail(f"k33 release record carries forbidden candidate 3 drop marker: {marker}")
    if "/tmp/" in body:
        fail("k33 release record carries a /tmp/ path")
    live = read(root, LIVE)
    if live.count("## talma_k33 loader name-extractor result-tuple release\n") != 1:
        fail("k33 live-heap release heading count is not 1")
    live_sec = live[live.find("## talma_k33 loader name-extractor result-tuple release"):]
    require_tokens("k33 live-heap release section", live_sec, LIVE_TOKENS)
    multi = read(root, MULTI)
    if multi.count("## talma_k33 loader name-extractor result-tuple release multi-compile baseline\n") != 1:
        fail("k33 multi-compile heading count is not 1")
    multi_sec = multi[multi.find("## talma_k33 loader name-extractor result-tuple release multi-compile baseline"):]
    require_tokens("k33 multi-compile section", multi_sec, MULTI_TOKENS)
    gate = read(root, "current/GATE_COST.md")
    if gate.count("## k33 gate-cost reduction\n") != 1:
        fail("k33 gate-cost section heading count is not 1")
    gate_sec = gate[gate.find("## k33 gate-cost reduction"):]
    require_tokens("k33 gate-cost section", gate_sec, K33_GATE_TOKENS)
    gate_fields = {}
    for field in ("k33_before_real=", "k33_after_real=", "k33_reduction_seconds=",
                  "k33_local_delta=", "k33_projection_check=",
                  "k33_projection_under_1200=",
                  "k33_parallel_groups_saved=", "instrument=", "command="):
        m = re.search(rf"(?m)^{re.escape(field)}(.+)$", gate_sec)
        if not m or not m.group(1).strip():
            fail(f"k33 gate-cost section missing non-empty field: {field}")
        gate_fields[field] = m.group(1).strip()
    try:
        before = float(gate_fields["k33_before_real="])
        after = float(gate_fields["k33_after_real="])
        reduction = float(gate_fields["k33_reduction_seconds="])
        local_delta = float(gate_fields["k33_local_delta="])
        projected = int(gate_fields["k33_projection_check="])
    except ValueError as exc:
        fail(f"k33 gate-cost malformed numeric field: {exc}")
    expected_reduction = before - after
    if abs(reduction - expected_reduction) > 0.02:
        fail(f"k33 reduction_seconds {reduction} differs from before_real - after_real {expected_reduction:.2f}")
    expected_delta = after - before
    if abs(local_delta - expected_delta) > 0.02:
        fail(f"k33 local_delta {local_delta} differs from after_real - before_real {expected_delta:.2f}")
    expected_projected = 1139 + math.ceil((after - before) * 2.3)
    if projected != expected_projected:
        fail(f"k33 projection check {projected} differs from 1139 + ceil(d * 2.3) {expected_projected}")
    if gate_fields["k33_projection_under_1200="] != "yes":
        fail("k33 projection_under_1200 claim expected yes")
    return body


def check_rotation_and_sources(root):
    current = root / "tiers" / "talma_k33"
    current_files = sorted(p.relative_to(current).as_posix()
                           for p in current.rglob("*") if p.is_file())
    if len(current_files) != CURRENT_FILE_COUNT:
        fail(f"current file count is {len(current_files)} expected {CURRENT_FILE_COUNT}")
    if tuple(current_files) != CURRENT_FILES:
        missing = sorted(set(CURRENT_FILES) - set(current_files))
        extra = sorted(set(current_files) - set(CURRENT_FILES))
        fail(f"current exact file list differs: missing={missing[:3]} extra={extra[:3]}")
    for needed in ("test/k33_release.py", "test/k33_release_policy.py",
                   "OWNERSHIP_RELEASE.md", "LIVE_HEAP_CLASSIFICATION.md",
                   "GATE_COST.md"):
        if needed not in current_files:
            fail(f"missing k33 file: current/{needed}")
    tiers = root / "tiers"
    tier_dirs = sorted(p for p in tiers.iterdir() if p.is_dir())
    if len(tier_dirs) != RETAINED_TIER_COUNT:
        fail(f"retained tier count is {len(tier_dirs)} expected {RETAINED_TIER_COUNT}")
    k32 = tiers / "talma_k32"
    if not k32.is_dir():
        fail("missing retained tiers/talma_k32/")
    k32_files = sorted(p.relative_to(k32).as_posix()
                       for p in k32.rglob("*") if p.is_file())
    if len(k32_files) != K32_FILE_COUNT:
        fail(f"tiers/talma_k32 file count is {len(k32_files)} expected {K32_FILE_COUNT}")
    if set(k32_files) != set(K32_PINS):
        fail("tiers/talma_k32 exact file list differs from 96 pin rows")
    if len(K32_PINS) != K32_FILE_COUNT:
        fail(f"k32 pin row count is {len(K32_PINS)} expected {K32_FILE_COUNT}")
    for rel, want in K32_PINS.items():
        got = hashlib.sha256((k32 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"k32 pin drift: tiers/talma_k32/{rel} hash {got} expected {want}")
    k32_seed = (k32 / "frozen.clif").read_bytes()
    if len(k32_seed) != K32_SEED_SIZE or hashlib.sha256(k32_seed).hexdigest() != K32_SEED_SHA:
        fail("retained k32 seed identity differs")
    if not (k32 / "check-step.sh").stat().st_mode & 0o111:
        fail("retained k32 check-step.sh not executable")
    if not (k32 / "check-docs.sh").stat().st_mode & 0o111:
        fail("retained k32 check-docs.sh not executable")
    cur_seed = (current / "frozen.clif").read_bytes()
    if len(cur_seed) != SEED_SIZE or hashlib.sha256(cur_seed).hexdigest() != SEED_SHA:
        fail("current/frozen.clif size or sha256 differs from k33 seed")
    if cur_seed == k32_seed:
        fail("current/frozen.clif unchanged from retained k32 seed")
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
        old = k32 / rel
        if not old.is_file():
            fail(f"retained k32 missing compiler source: {rel}")
        if cur.read_bytes() != old.read_bytes():
            changed[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if changed != CHANGED_SOURCES:
        fail(f"k33 compiler source allowlist changed files: {sorted(changed)}")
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
    base_text = read(root, "current/lib/cmp/base.talma")
    for token in ("(defn readAll ((fd i32)) i64", "(defn readAllGo",
                  "(tuple off buf)"):
        if token not in base_text:
            fail(f"base.talma missing readAll token: {token}")
    loader_text = read(root, "current/lib/cmp/loader.talma")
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
                  "(defn mlEncodeId",
                  "mlEncodeId returns a caller-owned raw 2-tuple (pointer, length) cell",
                  "enc is a caller-owned raw 2-tuple: copy both scalar",
                  "(let enc (mlEncodeId idP idL)",
                  "(let encP (getField enc 0)",
                  "(let encL (getField enc 1)",
                  "(let _ (free enc)",
                  "(let mod (mlModNew idP idL encP encL forms isRoot)",
                  "mlMangleName returns a caller-owned raw 2-tuple (pointer, length) cell",
                  "target is a caller-owned raw 2-tuple in both branches: copy both scalar",
                  "target is a caller-owned raw 2-tuple: copy both scalar fields and free",
                  "vTar is a caller-owned raw 2-tuple: copy both",
                  "(let _ (free target)",
                  "(let _ (free vTar)",
                  "(let tP (getField target 0)",
                  "(let tL (getField target 1)",
                  "(let vTarP (getField vTar 0)",
                  "(let vTarL (getField vTar 1)",
                  "(defn mlMangleName",
                  "(tuple (bufData b7) (bufLen b7))",
                  "raw 2-tuple lab"):
        if normalize(token) not in loader_norm:
            fail(f"loader.talma missing release token: {token}")
    if loader_text.count("(readAll fd)") != 1 or loader_text.count("(readAll 0)") != 1:
        fail("loader.talma readAll call-site count differs from 1/1")
    if loader_text.count("(free pair)") != 2:
        fail("loader.talma free pair statement count differs from 2")
    if loader_text.count("caller-owned raw 2-tuple") != 16:
        fail("loader.talma caller-owns 2-tuple contract comment count differs from 16")
    if loader_text.count("(free r)") != 3 or loader_text.count("(free rr)") != 1:
        fail("loader.talma mlTryReadZ tuple free count differs from 3+1")
    if loader_text.count("caller-owned raw 3-tuple") < 3:
        fail("loader.talma caller-owns 3-tuple contract comment count differs")
    if loader_text.count("(free lab)") != 1:
        fail("loader.talma mlLoadModule label free statement count differs from 1")
    if loader_text.count("(defn mlEncodeId ") != 1 or loader_text.count("(defn mlEncodeIdGo") != 1:
        fail("loader.talma mlEncodeId definition count differs from 1/1")
    if loader_text.count("(mlEncodeId idP idL)") != 1:
        fail("loader.talma mlEncodeId call-site count differs from 1")
    if loader_text.count("(free enc)") != 1 or loader_text.count("(let _ (free enc)") != 1:
        fail("loader.talma mlEncodeId tuple free statement count differs from 1")
    if loader_text.count("(defn mlMangleName ") != 1:
        fail("loader.talma mlMangleName definition count differs from 1")
    for call in ("(mlMangleDefn mod np nl)", "(mlMangleBytes mod np nl)",
                 "(mlMangleType mod np nl)", "(mlMangleVariant mod vOrigP vOrigL)"):
        if loader_text.count(call) != 1:
            fail(f"loader.talma mangle call {call} count differs from 1")
    if loader_text.count("(free target)") != 3 or loader_text.count("(let _ (free target)") != 3:
        fail("loader.talma mangle target free statement count differs from 3")
    if loader_text.count("(free vTar)") != 1 or loader_text.count("(let _ (free vTar)") != 1:
        fail("loader.talma mangle vTar free statement count differs from 1")
    def_start = loader_text.index("(defn mlEncodeId")
    def_text = loader_text[def_start:loader_text.find("; Fresh marker", def_start)]
    if "(tuple (bufData b) (bufLen b))" not in def_text or "caller-owned raw 2-tuple" not in def_text:
        fail("loader.talma mlEncodeId definition contract differs")
    mangle_start = loader_text.index("; mlMangleName returns")
    mangle_text = loader_text[mangle_start:loader_text.find("; Category bytes", mangle_start)]
    if "(tuple (bufData b7) (bufLen b7))" not in mangle_text or "caller-owned raw 2-tuple" not in mangle_text or "(defn mlMangleName" not in mangle_text:
        fail("loader.talma mlMangleName definition contract differs")
    defn_start = loader_text.index("(defn mlCollectDefnEntry")
    defn_text = loader_text[defn_start:loader_text.find("(defn mlCollectBytesEntry", defn_start)]
    if not (defn_text.index("(getField target 0)")
            < defn_text.index("(getField target 1)")
            < defn_text.index("(free target)")
            < defn_text.index("(mlEntryNew np nl tP tL 0 0 0 0 0 0)")
            < defn_text.index("(mlAddLocal mod entry ln cl)")):
        fail("loader.talma mlCollectDefnEntry release ordering differs")
    bytes_start = loader_text.index("(defn mlCollectBytesEntry")
    bytes_text = loader_text[bytes_start:loader_text.find("(defn mlCollectDataFields", bytes_start)]
    if not (bytes_text.index("(getField target 0)")
            < bytes_text.index("(getField target 1)")
            < bytes_text.index("(free target)")
            < bytes_text.index("(mlEntryNew np nl tP tL 0 0 1 0 0 0)")
            < bytes_text.index("(mlAddLocal mod entry ln cl)")):
        fail("loader.talma mlCollectBytesEntry release ordering differs")
    entries_start = loader_text.index("(defn mlCollectDataEntry")
    entries_text = loader_text[entries_start:loader_text.find("(defn mlCollectLocalMappings", entries_start)]
    if not (entries_text.index("(getField target 0)")
            < entries_text.index("(getField target 1)")
            < entries_text.index("(free target)")
            < entries_text.index("(mlEntryNew np nl tP tL np nl 2 0 tpc mod)")
            < entries_text.index("(mlAddLocal mod entry ln cl)")
            < entries_text.index("(mlCollectDataVariants mod form np nl tpc 2")):
        fail("loader.talma mlCollectDataEntry release ordering differs")
    var_start = loader_text.index("(defn mlCollectDataVariants")
    var_text = loader_text[var_start:loader_text.find("(defn mlCollectDataEntry", var_start)]
    if not (var_text.index("(mlMangleVariant mod vOrigP vOrigL)")
            < var_text.index("(getField vTar 0)")
            < var_text.index("(getField vTar 1)")
            < var_text.index("(free vTar)")
            < var_text.index("(let arity (isub (sListCount v) 1)")
            < var_text.index("(mlEntryNew vOrigP vOrigL vTarP vTarL")
            < var_text.index("(synthCtorName vTarP vTarL)")
            < var_text.index("(synthTagName vTarP vTarL)")
            < var_text.index("(mlCollectDataFields mod v")
            < var_text.index("(mlCollectDataVariants mod form")):
        fail("loader.talma mlCollectDataVariants release ordering differs")

    if loader_text.count("caller-owned raw 4-tuple") != 6:
        fail("loader.talma caller-owns 4-tuple contract comment count differs from 6")
    if loader_text.count("caller-owned raw 5-tuple") != 3:
        fail("loader.talma caller-owns 5-tuple contract comment count differs from 3")
    if loader_text.count("(defn mlDefnName ") != 1:
        fail("loader.talma mlDefnName definition count differs from 1")
    if loader_text.count("(defn mlBytesName ") != 1:
        fail("loader.talma mlBytesName definition count differs from 1")
    if loader_text.count("(defn mlDataTypeName ") != 1:
        fail("loader.talma mlDataTypeName definition count differs from 1")
    if loader_text.count("(let _ (free name)") != 6 or loader_text.count("(free name)") != 6:
        fail("loader.talma name free statement count differs from 6")
    for call in ("(let name (mlDefnName form)", "(let name (mlBytesName form)",
                 "(let name (mlDataTypeName form)"):
        if loader_text.count(call) != 2:
            fail(f"loader.talma extractor call {call} count differs from 2")
    for token in ("mlDefnName returns a caller-owned raw 4-tuple (pointer, length, line, column)",
                  "mlBytesName returns a caller-owned raw 4-tuple (pointer, length, line, column)",
                  "mlDataTypeName returns a caller-owned raw 5-tuple (pointer, length, line,",
                  "name is a caller-owned raw 4-tuple: copy all four scalar fields and free",
                  "name is a caller-owned raw 5-tuple: copy all five scalar fields and free",
                  "result is a caller-owned raw 4-tuple discarded after validation; free the",
                  "result is a caller-owned raw 5-tuple discarded after validation; free the"):
        if normalize(token) not in loader_norm:
            fail(f"loader.talma missing extractor release token: {token}")
    for name, start_marker, end_marker in (
        ("mlCollectDefnEntry", "(defn mlCollectDefnEntry", "(defn mlCollectBytesEntry"),
        ("mlCollectBytesEntry", "(defn mlCollectBytesEntry", "(defn mlCollectDataFields"),
        ("mlCollectDataEntry", "(defn mlCollectDataEntry", "(defn mlCollectLocalMappings"),
    ):
        st = loader_text.index(start_marker)
        tx = loader_text[st:loader_text.find(end_marker, st)]
        if name == "mlCollectDataEntry":
            ok = (tx.index("(getField name 0)") < tx.index("(getField name 1)")
                  < tx.index("(getField name 2)") < tx.index("(getField name 3)")
                  < tx.index("(getField name 4)") < tx.index("(free name)")
                  < tx.index("(mlMangleType mod np nl)")
                  < tx.index("(mlEntryNew np nl tP tL np nl 2 0 tpc mod)")
                  < tx.index("(mlAddLocal mod entry ln cl)")
                  < tx.index("(mlCollectDataVariants mod form np nl tpc 2"))
        elif name == "mlCollectDefnEntry":
            ok = (tx.index("(getField name 0)") < tx.index("(getField name 1)")
                  < tx.index("(getField name 2)") < tx.index("(getField name 3)")
                  < tx.index("(free name)")
                  < tx.index("(mlEntryNew np nl tP tL 0 0 0 0 0 0)")
                  < tx.index("(mlAddLocal mod entry ln cl)"))
        else:
            ok = (tx.index("(getField name 0)") < tx.index("(getField name 1)")
                  < tx.index("(getField name 2)") < tx.index("(getField name 3)")
                  < tx.index("(free name)")
                  < tx.index("(mlEntryNew np nl tP tL 0 0 1 0 0 0)")
                  < tx.index("(mlAddLocal mod entry ln cl)"))
        if not ok:
            fail(f"loader.talma {name} release ordering differs")
    for name, start_marker, end_marker, call in (
        ("mlRewriteDefnForm", "(defn mlRewriteDefnForm", "(defn mlRewriteDataFields", "(let name (mlDefnName form)"),
        ("mlRewriteDataForm", "(defn mlRewriteDataForm", "(defn mlRewriteBytesForm", "(let name (mlDataTypeName form)"),
        ("mlRewriteBytesForm", "(defn mlRewriteBytesForm", "; --- Extern rewriting", "(let name (mlBytesName form)"),
    ):
        st = loader_text.index(start_marker)
        tx = loader_text[st:loader_text.find(end_marker, st)]
        if not (tx.index(call) < tx.index("(let _ (free name)") < tx.index("(let nameE (formItem form 1)")):
            fail(f"loader.talma {name} release ordering differs")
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
            < load_text.index("(let enc (mlEncodeId idP idL)")
            < load_text.index("(getField enc 0)")
            < load_text.index("(getField enc 1)")
            < load_text.index("(free enc)")
            < load_text.index("(mlModNew idP idL encP encL forms isRoot)")):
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
        text = read(root, "current/" + rel)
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
        for token in K31_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k31 token: {token}")
        for token in K32_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k32 token: {token}")
        for token in K33_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k33 token: {token}")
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
    if not lines or not lines[0].startswith("K33 RELEASE OK: "):
        raise ReportError("missing K33 RELEASE OK line")
    first = lines[0]
    required = (
        f"child_seed_size={CHILD_SEED_SIZE}",
        f"child_seed_sha256={CHILD_SEED_SHA}",
        f"output_sha256={EXPECTED_OUTPUT_SHA}",
        f"output_bytes={EXPECTED_OUTPUT_BYTES}",
        f"stdin_output_sha256={STDIN_OUTPUT_SHA}",
        f"stdin_output_bytes={STDIN_OUTPUT_BYTES}",
        "parent_mlDefnName=1946/62272",
        "parent_mlBytesName=728/23296",
        "parent_mlDataTypeName=22/880",
        "child_mlDefnName=0/0",
        "child_mlBytesName=0/0",
        "child_mlDataTypeName=0/0",
        "release_blocks=2696 release_bytes=86448",
        "parent_source_release=2696/86448",
        "fault_removed_all=[mlDefnName=1946/62272 mlBytesName=728/23296 mlDataTypeName=22/880 release_delta=2696/86448 assertion=failed-as-expected]",
        "fault_removed_defn_collect=[mlDefnName=973/31136 mlBytesName=0/0 mlDataTypeName=0/0 release_delta=973/31136 assertion=failed-as-expected]",
        "fault_removed_defn_rewrite=[mlDefnName=973/31136 mlBytesName=0/0 mlDataTypeName=0/0 release_delta=973/31136 assertion=failed-as-expected]",
        "fault_removed_bytes_collect=[mlDefnName=0/0 mlBytesName=364/11648 mlDataTypeName=0/0 release_delta=364/11648 assertion=failed-as-expected]",
        "fault_removed_bytes_rewrite=[mlDefnName=0/0 mlBytesName=364/11648 mlDataTypeName=0/0 release_delta=364/11648 assertion=failed-as-expected]",
        "fault_removed_data_collect=[mlDefnName=0/0 mlBytesName=0/0 mlDataTypeName=11/440 release_delta=11/440 assertion=failed-as-expected]",
        "fault_removed_data_rewrite=[mlDefnName=0/0 mlBytesName=0/0 mlDataTypeName=11/440 release_delta=11/440 assertion=failed-as-expected]",
        "fixed_per_cycle_release=44/1408",
        "fixed_removed_all_delta=44/1408",
        f"k9_output_sha256={K9_OUTPUT_SHA}",
        f"k9_output_bytes={K9_OUTPUT_BYTES}",
        "k9_good_mlDefnName=0/0",
        "k9_good_mlBytesName=0/0",
        "k9_good_mlDataTypeName=0/0",
        "k9_removed_all_mlDefnName=62/1984",
        "k9_removed_all_mlBytesName=2/64",
        "k9_removed_all_mlDataTypeName=4/160",
        "k9_release_delta=68/2208",
        "k9_good_fault_output_equal=yes",
        "stdin_good_mlDefnName=0/0",
        "stdin_good_mlBytesName=0/0",
        "stdin_good_mlDataTypeName=0/0",
        "stdin_good_mlLoadProgram=1/32",
        "stdin_removed_all_mlDefnName=0/0",
        "stdin_removed_all_mlBytesName=0/0",
        "stdin_removed_all_mlDataTypeName=0/0",
        "stdin_release_delta=0/0",
        "stdin_removed_all_delta=0/0",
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
        "valgrind_child_k9=0/0",
        "valgrind_k14_parent=21/5",
        "valgrind_reverted_k22=30811/52",
        f"fault_double_free=[heap_failed=yes valgrind={FAULT_DOUBLE_FREE_PIN[0]}/{FAULT_DOUBLE_FREE_PIN[1]} assertion=failed-as-expected]",
        f"fault_before_read=[valgrind={FAULT_BEFORE_READ_PIN[0]}/{FAULT_BEFORE_READ_PIN[1]} assertion=failed-as-expected]",
    )
    skip = f"skip-reason-{VG_SKIP_REASON}"
    skip_vg = (
        f"valgrind_child_self={skip}",
        f"valgrind_child_fixed_input={skip}",
        f"valgrind_child_stdin={skip}",
        f"valgrind_child_k9={skip}",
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
        "MC fault_removed_all ": 7,
        "FIXED ": 1, "FAULT ": 9, "K9 ": 8, "STDIN ": 2,
        "VALGRIND ": 1, "INSTRUMENT_LIMITS ": 1,
    }
    for prefix, count in counts.items():
        if sum(1 for line in lines if line.startswith(prefix)) != count:
            raise ReportError(f"report line {prefix.strip()} count is not {count}")
    heap_rows = {
        "parent": "mlDefnName=1946/62272 mlBytesName=728/23296 mlDataTypeName=22/880 mlLoadProgram=1/32",
        "child": "mlDefnName=0/0 mlBytesName=0/0 mlDataTypeName=0/0 mlLoadProgram=1/32",
        "x1": "mlDefnName=0/0 mlBytesName=0/0 mlDataTypeName=0/0 mlLoadProgram=1/32",
        "x2": "mlDefnName=1946/62272 mlBytesName=728/23296 mlDataTypeName=22/880 mlLoadProgram=1/32",
    }
    for tag in ("parent", "child", "x1", "x2"):
        prefix = f"HEAP {tag} "
        line = next((l for l in lines if l.startswith(prefix)), None)
        if line is None:
            raise ReportError(f"report missing HEAP {tag} line")
        expected = EXPECTED_HEAP_LINES[tag]
        if expected not in text:
            raise ReportError(f"HEAP {tag} totals differ from recorded k33 values")
        if heap_rows[tag] not in line:
            raise ReportError(f"HEAP {tag} caller rows differ from recorded k33 rows")
    for tag in FAULT_NAMES:
        expected = FAULT_SELF_TOTALS[tag]
        if expected not in text:
            raise ReportError(f"FAULT {tag} totals differ from recorded k33 values")
        d = FAULT_SELF_DELTAS[tag]
        token = f"FAULT {tag} "
        line = next((l for l in lines if l.startswith(token)), None)
        if line is None:
            raise ReportError(f"report missing FAULT {tag} line")
        if f"release_delta={d[0]}/{d[1]}" not in line:
            raise ReportError(f"FAULT {tag} release delta differs")
    m_stdin = re.search(r"stdin_output_sha256=([0-9a-f]{64}) stdin_output_bytes=(\d+)", first)
    if m_stdin is None:
        raise ReportError("report stdin output identity missing")
    if m_stdin.group(1) != STDIN_OUTPUT_SHA or int(m_stdin.group(2)) != STDIN_OUTPUT_BYTES:
        raise ReportError("report stdin output identity differs from recorded pin")
    if not re.search(r"STDIN good .*output_sha256=" + m_stdin.group(1) + r" output_bytes=" + m_stdin.group(2), text):
        raise ReportError("report STDIN good output identity differs")
    if "delta_explained=mlDefnName_mlBytesName_mlDataTypeName" not in text:
        raise ReportError("isolated delta explanation missing")
    if "single_input_limitation=current_test_k14_select_probe_only" not in text:
        raise ReportError("single-input limitation missing")
    if "stdin_control_only=yes" not in text:
        raise ReportError("stdin control-only marker missing")
    if "k9_data_arm=yes" not in text:
        raise ReportError("k9 data-arm marker missing")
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
    for tag in ("parent", "child", "fault_removed_all"):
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
    k9 = {}
    for line in lines:
        if line.startswith("K9 "):
            parts = line.split()
            tag = parts[1]
            fields = {}
            for item in parts[2:]:
                if "=" in item:
                    key, value = item.split("=", 1)
                    fields[key] = value
            k9[tag] = fields
    if sorted(k9) != sorted(("good",) + FAULT_NAMES):
        raise ReportError("K9 arm tags missing")
    for tag in FAULT_NAMES:
        if k9[tag]["release_delta"] != f"{K9_FAULT_DELTAS[tag][0]}/{K9_FAULT_DELTAS[tag][1]}":
            raise ReportError(f"K9 {tag} release delta differs")
        if k9[tag]["output_equals_good"] != "yes":
            raise ReportError(f"K9 {tag} output equality missing")
        if k9[tag]["zero_invalid_double_free"] != "yes":
            raise ReportError(f"K9 {tag} zero invalid/double free missing")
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
        print("K33 RELEASE POLICY OK: report_valid=yes release_blocks=2696 "
              "release_bytes=86448 faults=9 sites=6 k9_delta=68/2208 "
              "stdin_delta=0/0 outcome=not_met")
        return 0
    root = pathlib.Path(args.root).resolve()
    check_record(root)
    check_rotation_and_sources(root)
    check_findings(root)
    print(
        "K33 RELEASE POLICY OK: "
        f"sections={len(RECORD_SECTIONS)} tokens={len(RECORD_TOKENS)} "
        "candidate2_slice2=deferred candidate3=not_started "
        "allowlist=1 changed=loader unchanged_cmp=17 "
        "k32_files=96 k32_pins=96 current_files=98 retained_tiers=88 "
        "seed=1360923 release=2696/86448 rows=79 closure=3 "
        "f049_f070=carried f079=resolved t_c3=not_met"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
