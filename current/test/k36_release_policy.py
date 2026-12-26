#!/usr/bin/env python3
"""Static policy and report validator for the talma_k36 stored loader record tuple release.

Checks the k36 record, the one-file compiler-source allowlist against retained
tiers/talma_k35/, the retained k35 102-file copy and 102 pins, the current
104-file list, the preserved F049/F070 carried rows with historical k1/k18..k36
evidence, F079 resolved closure:3, rows=79, closure=3, no active T-C4 row, no
positive T-C3 met claim, no candidate 3 drop path, no candidate 2 slice 2
implementation, the loader stored export-name, extern-name, and external-table
record cleanup contract, the k36 gate-cost record arithmetic with the observed
2.52x projection and 444 s local budget, and the remaining open debt record.
With --validate-report it validates a rendered k36_release.py report. Reads
only static files or one report.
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
RUNNER = "current/test/k35_release.py"
POLICY = "current/test/k35_release_policy.py"

SEED_SIZE = 1364180
SEED_SHA = "1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e"
K35_SEED_SIZE = 1361698
K35_SEED_SHA = "9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd"
LOADER_SHA = "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a"
K35_LOADER_SHA = "f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f"
BASE_SHA = "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54"
BORROW_SHA = "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77"
RC_SHA = "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0"
COMPILER_SHA = "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c"
DRIVER_SHA = "0d7617479ef04061698ce47376c662f902bf61c84ee65828a850144951c92bd8"
K14_CLIF_A_SIZE = 1362782
K14_CLIF_A_SHA = "86352356e0217aa48604e217729513940d65f004aa53ae8bed11960d70c17fda"
K35_FILE_COUNT = 102
CURRENT_FILE_COUNT = 104
RETAINED_TIER_COUNT = 89
CMP_MODULES = 18
COMPILER_SOURCES = 19
CHANGED_SOURCES = {
    "lib/cmp/loader.talma": LOADER_SHA,
}
K35_PINS = {
    'BOTTLENECK_RESULTS.md': '89c905759889ee5ae598318a56404255c38ed57c83e9eb9e6f396a7ed478d032',
    'BUFFER_RELEASE_PROPOSAL.md': '0d6e358a6f1131944ec27c3f3e66c6fb053c6b520d5d7d82a293911ceedb79f1',
    'COMPILER_BENCHMARK.md': '27417f1fe4a5ea418e238b3807d9acf1e8c489469f102af0588e927d8692b097',
    'FREEZE_READINESS.md': 'a586f89153034f32faab9b7af980e58aa7e68cb1a8e2938f76bf79dca277276e',
    'GATE_COST.md': '1a55a4afc8e2e48e31c452c4b395843f5c4dfdfaec0772a432eb01ec0162ed78',
    'INSTRUCTION_COST.md': 'a358519f987a8d7dd9443dda9fdccd7b5ff69f107231cc5edf8e0640d524f848',
    'INVALID_READ_TRIAGE.md': '9e733a462e4c2e6a7fe88c306d8d931edd1bd477f108b3b6ced096665d77c743',
    'LIVE_HEAP_CLASSIFICATION.md': 'a9f761045fabeb6014c814e021d8e2a17a2296071f9ee14a2f8378adae3a8749',
    'MULTI_COMPILE_BASELINE.md': '39350cd790c5583ad764fad13786170ff51f69b1047a3db0be43065c7e86f021',
    'OWNERSHIP_RELEASE.md': '397bf0a99520cb526da832f3ea40626bae9f1420027a21b025608605594a9d47',
    'PROPOSAL.md': '8d4b12f720f9b64d1d6c8900777859179790190ca15cef3c9bd4757ff0895b0f',
    'check-docs.sh': 'ac6a29af68067e2b84ff90215082fa041715dd49ae11abef68bc0b777fe39d30',
    'check-step.sh': '6f7415713e4ebfe5595ea2e6ed0d5f46bc3c2a3fd522ba679e240e07c3955d28',
    'frozen.clif': '9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd',
    'lib/cmp/base.talma': 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54',
    'lib/cmp/borrow.talma': '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77',
    'lib/cmp/bytes.talma': '468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d',
    'lib/cmp/data.talma': 'a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2',
    'lib/cmp/diag.talma': 'b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f',
    'lib/cmp/elab.talma': '87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb',
    'lib/cmp/emit.talma': '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    'lib/cmp/lexer.talma': 'df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1',
    'lib/cmp/loader.talma': 'f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f',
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
    'test/compiler_benchmark_policy.py': '33c04e1375ab47153f5419bf8b90168a85ef0795f8714f4df7434db5160e488f',
    'test/dir_walk_extended.py': '14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c',
    'test/docs_policy.py': 'ff9309d95deb27b881271351527762bc9555efebf24c541c09da1d0219ece08c',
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
    'test/findings_policy.py': '950b4bb932b54e373e2c5a0885266e0f0efa9979a7ca348e5f3129694b9bb8c8',
    'test/heap_attribution.py': '6108de4eefe4aa2598a9af227aa9648e30ab62e6d4a91b866cadde4176018ba7',
    'test/instruction_cost_policy.py': '195fd0489e15b0f09b9831c34b971e749ef8dcb52048e6ae07279f8e0ffd95eb',
    'test/k10_dir_walk_probe.talma': '9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82',
    'test/k11_inline_probe.talma': '6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382',
    'test/k12_inline_probe.talma': 'cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542',
    'test/k13_byte_mask_probe.talma': '5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b',
    'test/k14_select_probe.talma': 'c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2',
    'test/k20_growth_ownership.talma': 'a236266eaefe1858c2be224ee4a4bc87cb069ff24a93063416084f5e04587b27',
    'test/k20_growth_policy.py': '0358c53b1e2ff73abe76345410fe24a4cb8786546c1bd9706757b3a2af84e9fe',
    'test/k20_growth_release.py': 'd2d818f26e01c3324a1f53cd42209c91a6b27872042503e8b50feb2466df9480',
    'test/k21_release.py': 'f596515af6c587d8d402dff3a8bec94e1fa97135caa15651031f24acc178f5fe',
    'test/k21_release_policy.py': '94f8af9e7288270af9a86bcbd59a80d9a37d33cf6072b8cb26635f8283b9be9d',
    'test/k22_valgrind_policy.py': 'e7bca249f74aa0028d72f6c4840356c2dabc7fc27dd948fc4c776755167d8a3a',
    'test/k22_valgrind_triage.py': '22326b0302bd2af26aefdf5c8714010c37b71f6d11efc43fc27c2edc8058605d',
    'test/k23_heap_classification.py': '781783c23d4cb8afe68976da781061fa4c5fef5283c16a2470affcd2db26eab6',
    'test/k24_release.py': 'edba1ed72343a74e5aa88b256786372e76862f0ca12418c4bd031169e3eff76f',
    'test/k24_release_policy.py': '9e880521b51eff4d98ea153ee86f4bc281360f99f99bd61d53b181af87d906f5',
    'test/k25_release.py': '486e172f4917c882126c9f76a5064f1067f5dfadd03ea3971ee2589731062c82',
    'test/k25_release_policy.py': '93d7f8bb8b5d04aee91fcfcf2941b9fafecae84c1b4e8a1456377c21c71a7cc9',
    'test/k26_release.py': '735b2481089ae3e59c42d03994c285c42e2015bef34e7f411b36a495d0e97197',
    'test/k26_release_policy.py': '418c7fa1c8a9abf6c08b4962590a32273cac9545022168cbde4cac6555b6bdac',
    'test/k27_release.py': '4792419938bc40873585294f99e191a248dc06233739900ead245d852c6e47d4',
    'test/k27_release_policy.py': '70a9c7e1f68c56afe61c961cba638d3b086910ff1b465b0a44105751be57d9bd',
    'test/k28_release.py': '5ff02ff35f505d63db9466bb9bea6687661bfae1f68f77ee9ebad9f26658497c',
    'test/k28_release_policy.py': '3e25ca2f1416e30a1bd19b1b6e2787a33b81943a3f48e29c881ef890eea2511b',
    'test/k29_gate_cost_policy.py': '42987e88fd0a1bba562d94d9ddde11643c75d42908edd6d5dc5f69d3effff6ad',
    'test/k30_release.py': '8ee878bdf353ab099574e559c21ff8adc7937944f960d3cd1c896cf292f27a4a',
    'test/k30_release_policy.py': 'c0e70231489f3423e8b6db2de102516267666367e20d27b547753b3b1fc559f9',
    'test/k31_release.py': '7407eaff10e5274fda7e29803cd9c076cc11f3ca07bb19790c8eb28421961cfe',
    'test/k31_release_policy.py': 'df29ec1bfa45cc4f8432b2eb6d8bd80db8aed90f70bce43ca357eb1b2e5d6e18',
    'test/k32_release.py': '4caf04fca4c3b687567dede06109668b4dd8a3def5e647917f372da72aadfa3c',
    'test/k32_release_policy.py': '89b6130d421941d6f946ef98fc8cc3a5fbcd24255099f62fc41127764ecf1f4d',
    'test/k33_release.py': 'b962e7a5164cb40794e40b23370b3de1926ce5c770584a157ddee42bf26c6d95',
    'test/k33_release_policy.py': '438ef9905ee8bd73540fc897f3f2d51a91862a9a7f1503af092ed70f4181c67f',
    'test/k34_release.py': 'b57356c53c05c8940f7408fe66a6344ca40c8d01fb9fbeda65887655e7c90905',
    'test/k34_release_policy.py': 'cb7f17d9e4d27518091c0f1a7db146ea6ef12f33231fb0c1938f414152b66d83',
    'test/k35_release.py': '59db6a0d52d3a62b760884dae2ea7915e19d4485906ced3576d3fd86ba0f2369',
    'test/k35_release_policy.py': '4e51cd45d016b608ca96bcfd2ec96be076960250d1fa061107508dd3b0e9dc58',
    'test/k8_compiler_probe.talma': 'c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109',
    'test/k9_compiler_probe.talma': '175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0',
    'test/license_policy.py': 'e7e2300d15514f98ba0dbbc8c4028165d5dfa5f0e452fc14f36a0811c6f5052d',
    'test/milestone_policy.py': 'd48389017e0ee7a031abe2f999ddff83d7c7787dd60bee078bd8ce87eed8163a',
    'test/multi_compile.py': '9a3295a54dd13d29187db20a2c2808c5c939e7b75343e3b46cf681d2869716b0',
    'test/multi_compile_driver.talma': '0d7617479ef04061698ce47376c662f902bf61c84ee65828a850144951c92bd8',
    'test/multi_compile_mark.c': '865de7a286208693f4357158f1bc9b8b7564edcf8ab36aaf1cf65ab762358f5f',
    'test/multi_compile_policy.py': '8dae5857b063540955a53a57ed708f162f054ee9632bf45fe8ad2bae88b0f4b1',
    'test/owned_diag_helper_param.talma': '62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f',
    'test/perf_instructions.py': 'd99e7dec8300091d3e31f8b50628093043430e2558c4007c182711ede4d4185f',
    'test/workload_benchmark_policy.py': 'ed42518f0461d67fc2d639a07c861356c6ea5486c7d588814c4534f5435189ef',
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
    'test/k34_release.py',
    'test/k34_release_policy.py',
    'test/k35_release.py',
    'test/k35_release_policy.py',
    'test/k36_release.py',
    'test/k36_release_policy.py',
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

K31_CORE_TOKENS = ('talma_k31', 'tiers/talma_k30/', 'copy identity 92/92', '92 pinned sha256 rows', '84 retained tiers', '94 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', 'a036436732513d8837cf94bd3b76a8d60c825c505925991ebf66f12efa0b8835', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k31_release.py', 'current/test/k31_release_policy.py', 'K31 RELEASE OK', 'K31 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1360293', '7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa', '1358895', 'e22caa171cd708c1643c7117445a5e94f73ded8fabc42738b29d523c00781bfd', '2489044', '11796', '2477248', '89567160', '7799800', '81767360', '2489876', '11815', '2478061', '89598240', '7800104', '81798136', '2477229', '81767056', '2478080', '81798440', 'mlEncodeId', 'mlLoadProgram', '19/304', '0/0', '1/16', '0 blocks / 0 bytes', 'loader_records', 'raw_buf_list', 'stale element pointers', '`raw_buf_list` process-lifetime owner contract', '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441', '19/2', '38/6', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', '0.189392', '0.174710', '-7.75%', '+21381.82%', 'self-compile free', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K31a', 'K31b', 'K31c', 'K31d', 'bounded parallel release-runner group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion')
K32_CORE_TOKENS = ('talma_k32', 'tiers/talma_k31/', 'copy identity 94/94', '94 pinned sha256 rows', '85 retained tiers', '96 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', 'fd25cdcac6cb54ecaf0269a52d82d7be95f133a0db750f2d54aabd2c197cf071', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k32_release.py', 'current/test/k32_release_policy.py', 'K32 RELEASE OK', 'K32 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1360608', 'ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559', '1359210', '4940d74729b3531e593a3c17209b9a6b3ee9cf110d0560a150bd8e5c1e22e5c5', '2489876', '11815', '2478061', '89598240', '7800104', '81798136', '2491833', '13219', '2478614', '89667112', '7822584', '81844528', '2476658', '81775688', '2480017', '81866976', 'mlMangleName', 'mlCollectDefnEntry', 'mlLoadProgram', '1402/22432', '1/16', '0/0', '1403/22448', '973/15568', '364/5824', '11/176', '55/880', '22/352', '36/576', '31/496', '2/32', 'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776', '364/1', '728/2', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K32a', 'K32b', 'K32c', 'K32d', 'bounded parallel release-runner group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion', '0.188742', '0.171405', '-9.19%', '+23934.55%', 'self-compile free')
K33_CORE_TOKENS = ('talma_k33', 'tiers/talma_k32/', 'copy identity 96/96', '96 pinned sha256 rows', '86 retained tiers', '98 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', 'baff08bb00dbdd5234fdf723279d479ecc1a631412ef935c1d69a2beabfca171', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k33_release.py', 'current/test/k33_release_policy.py', 'K33 RELEASE OK', 'K33 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1360923', 'dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1', '1359525', '869c967e9d049e5cacd4474e5db21e6903dd518612bf7dab479841a65fbe46b3', '2491833', '13219', '2478614', '89667112', '7822584', '81844528', '2495803', '15913', '2479890', '89810064', '7908968', '81901096', '2475918', '81758080', '2482586', '81987544', 'mlDefnName', 'mlBytesName', 'mlDataTypeName', 'mlLoadProgram', '1946/62272', '728/23296', '22/880', '1/32', '0/0', '2696/86448', '973/31136', '364/11648', '11/440', '44/1408', '68/2208', '31/992', '1/32', '2/80', 'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776', '364/1', '1456/4', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K33a', 'K33b', 'K33c', 'K33d', 'bounded parallel release-runner group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion', '0.194420', '0.175729', '-9.61%', '+28832.73%', 'self-compile free')
K34_CORE_TOKENS = (
    'talma_k34', 'tiers/talma_k33/', 'copy identity 98/98',
    '98 pinned sha256 rows', '87 retained tiers', '100 files',
    '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules',
    '17 `current/lib/cmp/*.talma` modules', '19 compiler source files',
    'current/lib/cmp/loader.talma',
    '07b2e9e0268e37a409c5ec8db2f1898ed47aacadd22e22061c7ffb38ea59261c',
    'current/lib/cmp/base.talma',
    'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54',
    'current/lib/cmp/borrow.talma',
    '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77',
    'current/lib/cmp/rc.talma',
    'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0',
    'current/src/compiler.talma',
    'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c',
    'current/test/k34_release.py', 'current/test/k34_release_policy.py',
    'K34 RELEASE OK', 'K34 RELEASE POLICY OK',
    'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md',
    'current/GATE_COST.md',
    '1361279', '41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623',
    '1359881', '63e8a2cd3f91d912ca216842ba453f56cfa00eaa65d23b2f1c49e7f6d13c1259',
    '2495803', '15913', '2479890', '89810064', '7908968', '81901096',
    '2499060', '17907', '2481153', '89927824', '7940872', '81986952',
    '2477896', '81869192', '2483147', '82018856',
    'mlRewriteParamsGo', 'mlRewriteParams', 'mlLoadProgram',
    '997/15952', '1/32', '0/0', '1994/31904', '1/16', '973/15568', '23/368',
    '48/768', '24/384', '21/336', '3/48',
    '78/1248', '39/624', '31/496', '8/128',
    '106/1696', '53/848', '44/704',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d',
    '28776', 'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3',
    '28336', '973/1', '1946/2', '21 errors from 5 contexts',
    '30811 errors from 52 contexts', '0 errors from 0 contexts',
    'leak-check trigger', '--leak-check=no', 'single-input limitation',
    'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma',
    'current/test/k11_inline_probe.talma', 'fault_per_cycle_malloc_equality=yes',
    'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis',
    'explicitly deferred', 'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'OUTCOME T-C3=not met', 'no target is marked met',
    'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved',
    'K34a', 'K34b', 'K34c', 'K34d',
    'bounded parallel policy group', 'bounded parallel release-runner group',
    'concurrency-safe policy cache', 'no timing threshold',
    'no CI timing assertion',
)

K35_CORE_TOKENS = (
    'talma_k35', 'tiers/talma_k34/', 'copy identity 100/100',
    '100 pinned sha256 rows', '88 retained tiers', '102 files',
    '1 changed compiler-source file',
    '18 `current/lib/cmp/*.talma` modules',
    '17 `current/lib/cmp/*.talma` modules',
    '19 compiler source files',
    'current/lib/cmp/loader.talma',
    'f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f',
    'current/lib/cmp/base.talma',
    'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54',
    'current/lib/cmp/borrow.talma',
    '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77',
    'current/lib/cmp/rc.talma',
    'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0',
    'current/src/compiler.talma',
    'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c',
    'current/test/k35_release.py', 'current/test/k35_release_policy.py',
    'K35 RELEASE OK', 'K35 RELEASE POLICY OK',
    'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md',
    'current/GATE_COST.md',
    '1361698',
    '9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd',
    '1360300',
    '3b1df0a9f2ca9e72521d68a4297d755a2b0530fb672a12ff8f3cadbc0b7c57dc',
    '2499060', '17907', '2481153', '89927824', '7940872', '81986952',
    '2503394', '18512', '2484882', '90085344', '7950640', '82134704',
    '2480548', '81977248', '2485487', '82144408',
    'mlBuildExportMap', 'mlExtractUsePath', 'mlExternNameOf', 'mlFinishRoot',
    'mlCollectExternName', 'mlMergeExternForm', 'mlLoadProgram',
    '454/7264', '81/1296', '69/1104', '1/40', '23/368', '9/216', '1/32', '0/0',
    '605/9704', '10/184', '3/48',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d',
    '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3',
    '28336', '43/712',
    '23/1', '46/2', '21 errors from 5 contexts',
    '30811 errors from 52 contexts', '0 errors from 0 contexts',
    'leak-check trigger', '--leak-check=no', 'single-input limitation',
    'current/test/k14_select_probe.talma',
    'current/test/k9_compiler_probe.talma',
    'current/test/k11_inline_probe.talma',
    'fault_per_cycle_malloc_equality=yes',
    'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis',
    'explicitly deferred', 'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'OUTCOME T-C3=not met', 'no target is marked met',
    'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved',
    'K35a', 'K35b', 'K35c', 'K35d',
    'bounded parallel policy group', 'bounded parallel release-runner group',
    'concurrency-safe policy cache', 'no timing threshold',
    'no CI timing assertion',
)
K36_CORE_TOKENS = (
    'talma_k36', 'tiers/talma_k35/', 'copy identity 102/102',
    '102 pinned sha256 rows', '89 retained tiers', '104 files',
    '1 changed compiler-source file',
    '18 `current/lib/cmp/*.talma` modules',
    '17 `current/lib/cmp/*.talma` modules',
    '19 compiler source files',
    'current/lib/cmp/loader.talma',
    '78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a',
    'current/lib/cmp/base.talma',
    'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54',
    'current/lib/cmp/borrow.talma',
    '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77',
    'current/lib/cmp/rc.talma',
    'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0',
    'current/src/compiler.talma',
    'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c',
    'current/test/k36_release.py', 'current/test/k36_release_policy.py',
    'K36 RELEASE OK', 'K36 RELEASE POLICY OK',
    'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md',
    'current/GATE_COST.md',
    '1364180',
    '1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e',
    '1362782',
    '86352356e0217aa48604e217729513940d65f004aa53ae8bed11960d70c17fda',
    '2503394', '18512', '2484882', '90085344', '7950640', '82134704',
    '2508929', '19031', '2489898', '90264696', '7966712', '82297984',
    '2484396', '82119592', '2490384', '82313096',
    'mlCollectExportNamesGo', 'mlCollectExternName', 'mlMergeExternForm',
    'mlLoadProgram', 'mlAlloc', 'mlPair', 'mlBuildExportMap', 'mlExtractUsePath',
    'mlExternNameOf', 'mlFinishRoot',
    '454/14528', '23/368', '9/216', '1/32', '0/0', '486/15112', '6/120',
    '3/48', '3/72', '12788/1023824', '12792/1024144', '8231/131696',
    '8249/131984', '4/320', '18/288', '17/544', '8/128', '7/168', '6/144',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d',
    '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3',
    '28336', '32/840', '31/816', '1/1', '2270/5',
    '21 errors from 5 contexts', '30811 errors from 52 contexts',
    '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no',
    'single-input limitation', 'current/test/k14_select_probe.talma',
    'current/test/k9_compiler_probe.talma',
    'current/test/k11_inline_probe.talma',
    'fault_per_cycle_malloc_equality=yes',
    'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis',
    'explicitly deferred', 'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'OUTCOME T-C3=not met', 'no target is marked met',
    'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved',
    'K36a', 'K36b', 'K36c', 'K36d',
    'bounded parallel policy group', 'bounded parallel release-runner group',
    'concurrency-safe policy cache', 'no timing threshold',
    'no CI timing assertion',
)
RECORD_TOKENS = K36_CORE_TOKENS + (
    'loader_records',
    'stored loader export and extern record tuple cell release',
    'no escaping pointer', 'no duplicate pointer',
    'no process-exit registry or arena',
    '486 blocks / 15112 bytes', '6 blocks / 120 bytes',
    'fault_removed_all', 'fault_removed_export_names',
    'fault_removed_extern_names', 'fault_removed_extern_table',
    'fault_double_free', 'fault_before_read',
    'valgrind_child_self=0/0', 'valgrind_child_fixed_input=0/0',
    'valgrind_child_stdin=0/0', 'valgrind_child_k9=0/0',
    'valgrind_child_k11=0/0', 'valgrind_k14_parent=21/5',
    'valgrind_reverted_k22=30811/52', 'no leak-clean claim',
    'post-cleanup residual status is not measured by this rung',
    'k14 is the only fixed multi-compile input',
    'k9 and k11 are single-compile file arms',
    'Rationale:', 'Owner:', 'Trigger:', 'Remaining-debt note:',
    'Candidate 2 status:', 'Candidate 3 status:', 'Falsifier:',
)
LIVE_TOKENS = K36_CORE_TOKENS + (
    'loader_records', 'raw_buf_list', 'stale element pointers',
    '`raw_buf_list` process-lifetime owner contract',
)
MULTI_TOKENS = K36_CORE_TOKENS + (
    'loader_records', 'raw_buf_list', 'stale element pointers',
    '`raw_buf_list` process-lifetime owner contract',
)
FINDINGS_K36_TOKENS = K36_CORE_TOKENS
K36_GATE_TOKENS = (
    'talma_k36', 'tiers/talma_k35/', 'copy identity 102/102',
    '102 pinned sha256 rows', '89 retained tiers', '104 files',
    '1 changed compiler-source file', 'K36 RELEASE OK', 'K36 RELEASE POLICY OK',
    'current/GATE_COST.md', '1364180',
    '1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e',
    'mlCollectExportNamesGo', 'mlCollectExternName', 'mlMergeExternForm',
    '486/15112', '6/120', 'loader_records',
    'K36a', 'K36b', 'K36c', 'K36d',
    'bounded parallel policy group', 'bounded parallel release-runner group',
    'concurrency-safe policy cache', 'no timing threshold',
    'no CI timing assertion', 'observed_main_merge_ratio_2.52x',
    '2.52', '2.519', '2.506', 'ceil(2.52 * k36_after_real)',
    'k36_local_budget_seconds=444',
    'check 20 minutes', 'platform-arm64 15 minutes',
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
STDIN_GOOD_ROWS = (
    (0, 0), (0, 0), (0, 0), (1, 32), (1, 104), (0, 0),
    (0, 0), (0, 0), (0, 0), (0, 0),
)
STDIN_FAULT_ROWS = {"removed_all": (
    (0, 0), (0, 0), (0, 0), (1, 32), (1, 104), (0, 0),
    (0, 0), (0, 0), (0, 0), (0, 0),
)}
PARENT_ROWS = (
    (454, 14528), (23, 368), (9, 216), (1, 32), (12788, 1023824), (8231, 131696),
    (0, 0), (0, 0), (0, 0), (0, 0),
)
CHILD_ROWS = (
    (0, 0), (0, 0), (0, 0), (1, 32), (12792, 1024144), (8249, 131984),
    (0, 0), (0, 0), (0, 0), (0, 0),
)
X1_ROWS = (
    (0, 0), (0, 0), (0, 0), (1, 32), (12788, 1023824), (8231, 131696),
    (0, 0), (0, 0), (0, 0), (0, 0),
)
X2_ROWS = (
    (454, 14528), (23, 368), (9, 216), (1, 32), (12792, 1024144), (8249, 131984),
    (0, 0), (0, 0), (0, 0), (0, 0),
)
EXPECTED_OUTPUT_SHA = "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790"
EXPECTED_OUTPUT_BYTES = 16491
STDIN_OUTPUT_SHA = "280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985"
STDIN_OUTPUT_BYTES = 15441
K9_OUTPUT_SHA = "b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d"
K9_OUTPUT_BYTES = 28776
K11_OUTPUT_SHA = "f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3"
K11_OUTPUT_BYTES = 28336
CHILD_SEED_SIZE = SEED_SIZE
CHILD_SEED_SHA = SEED_SHA
FAULT_NAMES = ("removed_all", "removed_export_names", "removed_extern_names",
               "removed_extern_table")
FAULT_SITE_NAMES = ("removed_export_names", "removed_extern_names",
                    "removed_extern_table")
FAULT_SELF_ROWS = {
    "removed_all": ((454, 14528), (23, 368), (9, 216), (1, 32), (12792, 1024144), (8249, 131984), (0, 0), (0, 0), (0, 0), (0, 0)),
    "removed_export_names": ((454, 14528), (0, 0), (0, 0), (1, 32), (12792, 1024144), (8249, 131984), (0, 0), (0, 0), (0, 0), (0, 0)),
    "removed_extern_names": ((0, 0), (23, 368), (0, 0), (1, 32), (12792, 1024144), (8249, 131984), (0, 0), (0, 0), (0, 0), (0, 0)),
    "removed_extern_table": ((0, 0), (0, 0), (9, 216), (1, 32), (12792, 1024144), (8249, 131984), (0, 0), (0, 0), (0, 0), (0, 0)),
}
FAULT_SELF_DELTAS = {
    "removed_all": (486, 15112),
    "removed_export_names": (454, 14528),
    "removed_extern_names": (23, 368),
    "removed_extern_table": (9, 216),
}
PROBE_PER_CYCLE = (6, 120)
PROBE_FAULT_DELTAS = {
    "removed_all": (6, 120),
    "removed_export_names": (0, 0),
    "removed_extern_names": (3, 48),
    "removed_extern_table": (3, 72),
}
K9_GOOD_ROWS = ((0, 0), (0, 0), (0, 0), (1, 32), (80, 6504), (170, 2720), (0, 0), (0, 0), (0, 0), (0, 0))
K9_FAULT_ROWS = {
    "removed_all": ((17, 544), (8, 128), (7, 168), (1, 32), (80, 6504), (170, 2720), (0, 0), (0, 0), (0, 0), (0, 0)),
    "removed_export_names": ((17, 544), (0, 0), (0, 0), (1, 32), (80, 6504), (170, 2720), (0, 0), (0, 0), (0, 0), (0, 0)),
    "removed_extern_names": ((0, 0), (8, 128), (0, 0), (1, 32), (80, 6504), (170, 2720), (0, 0), (0, 0), (0, 0), (0, 0)),
    "removed_extern_table": ((0, 0), (0, 0), (7, 168), (1, 32), (80, 6504), (170, 2720), (0, 0), (0, 0), (0, 0), (0, 0)),
}
K9_FAULT_DELTAS = {
    "removed_all": (32, 840),
    "removed_export_names": (17, 544),
    "removed_extern_names": (8, 128),
    "removed_extern_table": (7, 168),
}
K11_GOOD_ROWS = ((0, 0), (0, 0), (0, 0), (1, 32), (87, 7064), (193, 3088), (0, 0), (0, 0), (0, 0), (0, 0))
K11_FAULT_ROWS = {
    "removed_all": ((17, 544), (8, 128), (6, 144), (1, 32), (87, 7064), (193, 3088), (0, 0), (0, 0), (0, 0), (0, 0)),
    "removed_export_names": ((17, 544), (0, 0), (0, 0), (1, 32), (87, 7064), (193, 3088), (0, 0), (0, 0), (0, 0), (0, 0)),
    "removed_extern_names": ((0, 0), (8, 128), (0, 0), (1, 32), (87, 7064), (193, 3088), (0, 0), (0, 0), (0, 0), (0, 0)),
    "removed_extern_table": ((0, 0), (0, 0), (6, 144), (1, 32), (87, 7064), (193, 3088), (0, 0), (0, 0), (0, 0), (0, 0)),
}
K11_FAULT_DELTAS = {
    "removed_all": (31, 816),
    "removed_export_names": (17, 544),
    "removed_extern_names": (8, 128),
    "removed_extern_table": (6, 144),
}
EXPECTED_HEAP_LINES = {
    "parent": "malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704",
    "child": "malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 freed_requested_bytes=7966712 live_requested_bytes=82297984",
    "x1": "malloc=2503394 free=18998 live=2484396 requested_bytes=90085344 freed_requested_bytes=7965752 live_requested_bytes=82119592",
    "x2": "malloc=2508929 free=18545 live=2490384 requested_bytes=90264696 freed_requested_bytes=7951600 live_requested_bytes=82313096",
}
FAULT_SELF_TOTALS = {
    "removed_all": "malloc=2508929 free=18545 live=2490384",
    "removed_export_names": "malloc=2508929 free=18577 live=2490352",
    "removed_extern_names": "malloc=2508929 free=19008 live=2489921",
    "removed_extern_table": "malloc=2508929 free=19022 live=2489907",
}
FAULT_DOUBLE_FREE_PIN = (1, 1)
FAULT_BEFORE_READ_PIN = (2270, 5)
VG_SKIP_REASON = "valgrind_not_installed"

class ReportError(Exception):
    pass

def fail(message):
    print(f"K36 RELEASE POLICY FAIL: {message}")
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

RECORD_TITLE = "# talma_k36 stored loader record tuple release"
LIVE_HEADING = "## talma_k36 stored loader record tuple release"
MULTI_HEADING = "## talma_k36 stored loader record tuple release multi-compile baseline"
GATE_HEADING = "## k36 gate-cost reduction"
RECORD_SECTIONS = (
    "## k36 scope and rotation",
    "## k36 stored record ownership and cleanup contract",
    "## k36 fixed-point protocols",
    "## k36 release evidence and fault isolation",
    "## k36 valgrind, leak-check trigger, and instrument limits",
    "## k36 compiler benchmark",
    "## k36 outcome, findings, and falsifier",
)


def k36_body(record):
    start = record.find(RECORD_TITLE + "\n")
    if start == -1:
        fail("k36 release record heading missing")
    if record.count(RECORD_TITLE) != 1:
        fail("k36 release record heading count is not 1")
    return record[start:]


def check_record(root):
    record = read(root, RECORD)
    body = k36_body(record)
    for section in RECORD_SECTIONS:
        if body.count(section + "\n") != 1:
            fail(f"k36 release record section {section} count is not 1")
    order = [body.index(section + "\n") for section in RECORD_SECTIONS]
    if order != sorted(order):
        fail("k36 release record sections are not in order")
    require_tokens("k36 release record", body, RECORD_TOKENS)
    if MET_CLAIM_PATTERN.search(body):
        fail("k36 release record carries a positive T-C3 met claim")
    for field in ("Rationale:", "Owner:", "Trigger:",
                  "Remaining-debt note:", "Candidate 2 status:",
                  "Candidate 3 status:"):
        if field not in body:
            fail(f"deferral field missing: {field}")
    if "3600000" in body or re.search(r"\b1000\b", body) or "t_c3_live_window" in body:
        fail("k36 release record carries T-C3 magic-number wording")
    if "process-exit registry" in body and "no process-exit registry" not in body:
        fail("k36 release record carries affirmative process-exit registry wording")
    if "arena" in body and "no process-exit registry or arena" not in body:
        fail("k36 release record carries affirmative arena wording")
    for marker in FORBIDDEN_DROP_MARKERS:
        if marker in body:
            fail(f"k36 release record carries forbidden candidate 3 drop marker: {marker}")
    if "/tmp/" in body:
        fail("k36 release record carries a /tmp/ path")
    live = read(root, LIVE)
    if live.count(LIVE_HEADING + "\n") != 1:
        fail("k36 live-heap release heading count is not 1")
    live_sec = live[live.find(LIVE_HEADING):]
    require_tokens("k36 live-heap release section", live_sec, LIVE_TOKENS)
    multi = read(root, MULTI)
    if multi.count(MULTI_HEADING + "\n") != 1:
        fail("k36 multi-compile heading count is not 1")
    multi_sec = multi[multi.find(MULTI_HEADING):]
    require_tokens("k36 multi-compile section", multi_sec, MULTI_TOKENS)
    gate = read(root, "current/GATE_COST.md")
    if gate.count(GATE_HEADING + "\n") != 1:
        fail("k36 gate-cost section heading count is not 1")
    gate_sec = gate[gate.find(GATE_HEADING):]
    require_tokens("k36 gate-cost section", gate_sec, K36_GATE_TOKENS)
    gate_fields = {}
    fields = (
        "k36_before_real=", "k36_after_run1=", "k36_after_run2=",
        "k36_after_real=", "k36_reduction_seconds=", "k36_local_delta=",
        "k36_projection_model=", "k36_projection_check=",
        "k36_projection_under_1120=", "k36_projection_under_1200=",
        "k36_local_budget_seconds=", "k36_local_budget_met=",
        "k36_parallel_groups_saved=", "instrument=", "host=", "session=",
        "conditions=", "command=", "observed_pr_check_seconds=",
        "observed_pr_platform_arm64_seconds=",
        "observed_main_check_seconds=",
        "observed_main_platform_arm64_seconds=",
        "observed_prior_main_check_seconds=",
    )
    for field in fields:
        m = re.search(rf"(?m)^{re.escape(field)}(.+)$", gate_sec)
        if not m or not m.group(1).strip():
            fail(f"k36 gate-cost section missing non-empty field: {field}")
        gate_fields[field] = m.group(1).strip()
    try:
        before = float(gate_fields["k36_before_real="])
        after1 = float(gate_fields["k36_after_run1="])
        after2 = float(gate_fields["k36_after_run2="])
        after = float(gate_fields["k36_after_real="])
        reduction = float(gate_fields["k36_reduction_seconds="])
        local_delta = float(gate_fields["k36_local_delta="])
        projected = int(gate_fields["k36_projection_check="])
        budget = int(gate_fields["k36_local_budget_seconds="])
        saved = float(gate_fields["k36_parallel_groups_saved="])
        int(gate_fields["observed_pr_check_seconds="])
        int(gate_fields["observed_pr_platform_arm64_seconds="])
        int(gate_fields["observed_main_check_seconds="])
        int(gate_fields["observed_main_platform_arm64_seconds="])
        int(gate_fields["observed_prior_main_check_seconds="])
    except ValueError as exc:
        fail(f"k36 gate-cost malformed numeric field: {exc}")
    if abs(after - max(after1, after2)) > 0.02:
        fail(f"k36 after_real {after} differs from max of two same-session runs {max(after1, after2):.2f}")
    if abs(reduction - (before - after)) > 0.02:
        fail(f"k36 reduction_seconds {reduction} differs from before_real - after_real {before - after:.2f}")
    if abs(local_delta - (after - before)) > 0.02:
        fail(f"k36 local_delta {local_delta} differs from after_real - before_real {after - before:.2f}")
    if gate_fields["k36_projection_model="] != "observed_main_merge_ratio_2.52x":
        fail("k36 projection model differs from observed_main_merge_ratio_2.52x")
    expected_projected = math.ceil(2.52 * after)
    if projected != expected_projected:
        fail(f"k36 projection check {projected} differs from ceil(2.52 * k36_after_real) {expected_projected}")
    if budget != 444:
        fail(f"k36 local budget seconds is {budget} expected 444")
    expected_under_1120 = "yes" if projected <= 1120 else "no"
    if gate_fields["k36_projection_under_1120="] != expected_under_1120:
        fail(
            f"k36 projection_under_1120 claim "
            f"{gate_fields['k36_projection_under_1120=']} differs from "
            f"computed {expected_under_1120}"
        )
    expected_under_1200 = "yes" if projected <= 1200 else "no"
    if gate_fields["k36_projection_under_1200="] != expected_under_1200:
        fail(
            f"k36 projection_under_1200 claim "
            f"{gate_fields['k36_projection_under_1200=']} differs from "
            f"computed {expected_under_1200}"
        )
    expected_budget_met = "yes" if after <= budget else "no"
    if gate_fields["k36_local_budget_met="] != expected_budget_met:
        fail(
            f"k36 local_budget_met claim "
            f"{gate_fields['k36_local_budget_met=']} differs from "
            f"computed {expected_budget_met}"
        )
    if saved < 0:
        fail("k36 parallel_groups_saved is negative")
    if "2.519" not in gate_sec or "2.506" not in gate_sec:
        fail("k36 gate-cost section missing observed ratio values 2.519 and 2.506")
    return body

def check_rotation_and_sources(root):
    current = root / "current"
    current_files = sorted(p.relative_to(current).as_posix()
                           for p in current.rglob("*") if p.is_file())
    if len(current_files) != CURRENT_FILE_COUNT:
        fail(f"current file count is {len(current_files)} expected {CURRENT_FILE_COUNT}")
    if tuple(current_files) != CURRENT_FILES:
        missing = sorted(set(CURRENT_FILES) - set(current_files))
        extra = sorted(set(current_files) - set(CURRENT_FILES))
        fail(f"current exact file list differs: missing={missing[:3]} extra={extra[:3]}")
    for needed in ("test/k35_release.py", "test/k35_release_policy.py",
                   "test/k36_release.py", "test/k36_release_policy.py",
                   "OWNERSHIP_RELEASE.md", "LIVE_HEAP_CLASSIFICATION.md",
                   "GATE_COST.md"):
        if needed not in current_files:
            fail(f"missing k35/k36 file: current/{needed}")
    tiers = root / "tiers"
    tier_dirs = sorted(p for p in tiers.iterdir() if p.is_dir())
    if len(tier_dirs) != RETAINED_TIER_COUNT:
        fail(f"retained tier count is {len(tier_dirs)} expected {RETAINED_TIER_COUNT}")
    k35 = tiers / "talma_k35"
    if not k35.is_dir():
        fail("missing retained tiers/talma_k35/")
    k35_files = sorted(p.relative_to(k35).as_posix()
                       for p in k35.rglob("*") if p.is_file())
    if len(k35_files) != K35_FILE_COUNT:
        fail(f"tiers/talma_k35 file count is {len(k35_files)} expected {K35_FILE_COUNT}")
    if set(k35_files) != set(K35_PINS):
        fail("tiers/talma_k35 exact file list differs from 102 pin rows")
    if len(K35_PINS) != K35_FILE_COUNT:
        fail(f"k35 pin row count is {len(K35_PINS)} expected {K35_FILE_COUNT}")
    for rel, want in K35_PINS.items():
        got = hashlib.sha256((k35 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"k35 pin drift: tiers/talma_k35/{rel} hash {got} expected {want}")
    k35_seed = (k35 / "frozen.clif").read_bytes()
    if len(k35_seed) != K35_SEED_SIZE or hashlib.sha256(k35_seed).hexdigest() != K35_SEED_SHA:
        fail("retained k35 seed identity differs")
    if not (k35 / "check-step.sh").stat().st_mode & 0o111:
        fail("retained k35 check-step.sh not executable")
    if not (k35 / "check-docs.sh").stat().st_mode & 0o111:
        fail("retained k35 check-docs.sh not executable")
    cur_seed = (current / "frozen.clif").read_bytes()
    if len(cur_seed) != SEED_SIZE or hashlib.sha256(cur_seed).hexdigest() != SEED_SHA:
        fail("current/frozen.clif size or sha256 differs from k36 seed")
    if cur_seed == k35_seed:
        fail("current/frozen.clif unchanged from retained k35 seed")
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
        old = k35 / rel
        if not old.is_file():
            fail(f"retained k35 missing compiler source: {rel}")
        if cur.read_bytes() != old.read_bytes():
            changed[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if changed != CHANGED_SOURCES:
        fail(f"k36 compiler source allowlist changed files: {sorted(changed)}")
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
    for token in (
        "mlRewriteParamsGo returns a caller-owned raw 2-tuple (acc env) cell; the",
        "top-level caller mlRewriteParams copies both scalar fields and frees the cell",
        "Recursive frames return the same cell and do not free it.",
        "mlRewriteParams returns a caller-owned raw 2-tuple (params env) cell; each of",
        "its four callers copies both scalar fields and frees the cell once.",
        "result is a caller-owned raw 2-tuple from mlRewriteParamsGo: copy both",
        "result is a caller-owned raw 2-tuple from mlRewriteParams: copy both",
        "(tuple acc env)",
        "(let res (mlRewriteParamsGo mod ctx (sListItems paramsE) 0 (sListCount paramsE)",
        "(let acc (getField res 0)",
        "(let env (getField res 1)",
        "(tuple (makeSList (sLine paramsE) (sCol paramsE) acc) env)",
        "(let res (mlRewriteParams mod ctx paramsE venv tenv)",
        "(let res (mlRewriteParams mod ctx paramsE venv1 tenv)",
        "(let res (mlRewriteParams mod ctx (formItem form 2) tenv tenv)",
        "(let res (mlRewriteParams mod ctx paramsE (listNew 4) (listNew 4))",
        "(let p2 (getField res 0)",
        "(let params2 (getField res 0)",
        "(let env2 (getField res 1)",
    ):
        if normalize(token) not in loader_norm:
            fail(f"loader.talma missing k35 release token: {token}")
    if loader_text.count("(defn mlRewriteParamsGo ") != 1:
        fail("loader.talma mlRewriteParamsGo definition count differs from 1")
    if loader_text.count("(defn mlRewriteParams ") != 1:
        fail("loader.talma mlRewriteParams definition count differs from 1")
    if loader_text.count("(let _ (free res)") != 5 or loader_text.count("(free res)") != 5:
        fail("loader.talma rewrite-parameter tuple free statement count differs from 5")
    if loader_text.count("(getField res 0)") != 5 or loader_text.count("(getField res 1)") != 5:
        fail("loader.talma rewrite-parameter tuple field read count differs from 5+5")
    if loader_text.count("(mlRewriteParamsGo mod ctx") != 3:
        fail("loader.talma mlRewriteParamsGo call-site count differs from 3")
    if loader_text.count("(mlRewriteParams mod ctx") != 4:
        fail("loader.talma mlRewriteParams call-site count differs from 4")
    go_start = loader_text.index("; mlRewriteParamsGo returns")
    go_text = loader_text[go_start:loader_text.index("; mlRewriteParams returns", go_start)]
    if "(tuple acc env)" not in go_text or "(free " in go_text or "getField" in go_text:
        fail("loader.talma mlRewriteParamsGo definition contract differs")
    wrap_start = loader_text.index("; mlRewriteParams returns")
    wrap_text = loader_text[wrap_start:loader_text.index("(defn mlTypeParamEnvList", wrap_start)]
    if not ("(let res (mlRewriteParamsGo" in wrap_text
            and wrap_text.index("(let res (mlRewriteParamsGo")
            < wrap_text.index("(let acc (getField res 0)")
            < wrap_text.index("(let env (getField res 1)")
            < wrap_text.index("(let _ (free res)")
            < wrap_text.index("(tuple (makeSList (sLine paramsE) (sCol paramsE) acc) env)")):
        fail("loader.talma mlRewriteParams go-consumer release ordering differs")
    if not (wrap_text.index("(let res (mlRewriteParamsGo")
            < wrap_text.index("(let acc (getField res 0)")
            and wrap_text.index("(let _ (free res)")
            < wrap_text.index("(tuple (makeSList (sLine paramsE) (sCol paramsE) acc) env)")):
        fail("loader.talma mlRewriteParams release ordering differs")
    for name, start_marker, end_marker, call in (
        ("mlRewriteFn", "(defn mlRewriteFn ", "(defn mlRewriteFnRec", "(let res (mlRewriteParams mod ctx paramsE venv tenv)"),
        ("mlRewriteFnRec", "(defn mlRewriteFnRec", "(defn mlRewriteCases", "(let res (mlRewriteParams mod ctx paramsE venv1 tenv)"),
        ("mlRewriteDefnForm", "(defn mlRewriteDefnForm", "(defn mlRewriteDataFields", "(let res (mlRewriteParams mod ctx (formItem form 2) tenv tenv)"),
        ("mlRewriteExternForm", "(defn mlRewriteExternForm", "(defn mlSurfaceEqList", "(let res (mlRewriteParams mod ctx paramsE (listNew 4) (listNew 4))"),
    ):
        st = loader_text.index(start_marker)
        tx = loader_text[st:loader_text.find(end_marker, st)]
        free_idx = tx.index("(let _ (free res)")
        zeros = tx.index("(getField res 0)")
        ones = tx.index("(getField res 1)")
        if not (tx.index(call) < zeros < ones < free_idx):
            fail(f"loader.talma {name} rewrite-param release ordering differs")
        if tx.count("(free res)") != 1:
            fail(f"loader.talma {name} rewrite-param free count differs from 1")
        after = tx[free_idx + len("(let _ (free res)"):]
        if re.search(r"\bres\b", after):
            fail(f"loader.talma {name} reads or stores the result cell after free")

    if loader_text.count("caller-owns-return") != 10:
        fail(f"loader.talma caller-owns-return comment count is {loader_text.count('caller-owns-return')} expected 10")
    if loader_text.count("(free fr)") != 1 or loader_text.count("(free up)") != 1 or loader_text.count("(free ep)") != 1 or loader_text.count("(free en)") != 3:
        fail("loader.talma helper tuple free statement count differs")
    if loader_text.count("(getField fr 0)") != 1 or loader_text.count("(getField fr 1)") != 1 or loader_text.count("(getField fr 2)") != 1 or loader_text.count("(getField fr 3)") != 1 or loader_text.count("(getField fr 4)") != 1:
        fail("loader.talma finish-root tuple field read count differs from 1+1+1+1+1")
    if loader_text.count("(getField up 0)") != 1 or loader_text.count("(getField up 1)") != 1:
        fail("loader.talma extract-use tuple field read count differs from 1+1")
    if loader_text.count("(getField en 0)") != 2 or loader_text.count("(getField en 1)") != 2:
        fail("loader.talma extern-name tuple field read count differs from 2+2")
    if loader_text.count("(getField ep 0)") != 1 or loader_text.count("(getField ep 1)") != 1:
        fail("loader.talma export-map tuple field read count differs from 1+1")
    for token in (
        "caller-owns-return: mlFinishRoot returns a fresh raw 5-tuple",
        "caller-owns-return: mlExtractUsePath returns a fresh raw 2-tuple",
        "caller-owns-return: mlExternNameOf returns a fresh raw 2-tuple",
        "caller-owns-return: mlBuildExportMap allocates a fresh raw 2-tuple",
        "caller-owns-return: fr is a fresh raw 5-tuple from",
        "caller-owns-return: up is a fresh raw 2-tuple from",
        "caller-owns-return: en is a fresh raw 2-tuple from mlExternNameOf discarded",
        "caller-owns-return: ep is the fresh raw 2-tuple for this iteration;",
    ):
        if normalize(token) not in loader_norm:
            fail(f"loader.talma missing k35 helper release token: {token}")
    pi_start = loader_text.index("(defn mlParseCliArgs")
    pi_text = loader_text[pi_start:loader_text.find("(defn mlFinishRoot", pi_start)]
    if not (pi_text.index("(let fr (mlFinishRoot rootP rootL idirs)")
            < pi_text.index("(getField fr 0)")
            < pi_text.index("(getField fr 1)")
            < pi_text.index("(getField fr 2)")
            < pi_text.index("(getField fr 3)")
            < pi_text.index("(getField fr 4)")
            < pi_text.index("(free fr)")
            < pi_text.index("(mlCtxNew roots rp rl ridP ridL)")):
        fail("loader.talma mlParseCliArgs finish-root release ordering differs")
    if re.search(r"\bfr\b", pi_text[pi_text.index("(free fr)") + len("(free fr)"):]):
        fail("loader.talma mlParseCliArgs uses finish-root tuple after free")
    scan_start = loader_text.index("(defn mlScanModuleForms")
    scan_text = loader_text[scan_start:loader_text.find("; mlLoadModule returns", scan_start)]
    if not (scan_text.index("(getField up 0)")
            < scan_text.index("(getField up 1)")
            < scan_text.index("(free up)")
            < scan_text.index("(mlFindModByIdentity (loadI64 (iadd mod 40)) idP idL)")):
        fail("loader.talma mlScanModuleForms extract-use release ordering differs")
    if re.search(r"\bup\b", scan_text[scan_text.index("(free up)") + len("(free up)"):]):
        fail("loader.talma mlScanModuleForms uses extract-use tuple after free")
    col_start = loader_text.index("(defn mlCollectExternName")
    col_text = loader_text[col_start:loader_text.find("(defn mlScanModuleForms", col_start)]
    if not (col_text.index("(getField en 0)")
            < col_text.index("(getField en 1)")
            < col_text.index("(free en)")
            < col_text.index("(tuple np nl)", col_text.index("(free en)"))
            < col_text.rindex("np")):
        fail("loader.talma mlCollectExternName extern-name release ordering differs")
    if re.search(r"\ben\b", col_text[col_text.index("(free en)") + len("(free en)"):]):
        fail("loader.talma mlCollectExternName uses extern-name tuple after free")
    rw_start = loader_text.index("(defn mlRewriteExternForm")
    rw_text = loader_text[rw_start:loader_text.find("(defn mlSurfaceEqList", rw_start)]
    if not (rw_text.index("(let en (mlExternNameOf form)")
            < rw_text.index("(free en)")
            < rw_text.index("(let nameE (formItem form 1)")):
        fail("loader.talma mlRewriteExternForm extern-name release ordering differs")
    if re.search(r"\ben\b", rw_text[rw_text.index("(free en)") + len("(free en)"):]):
        fail("loader.talma mlRewriteExternForm uses extern-name tuple after free")
    mg_start = loader_text.index("(defn mlMergeExternForm")
    mg_text = loader_text[mg_start:loader_text.find("(defn mlCollectExternsModule", mg_start)]
    if not (mg_text.index("(getField en 0)")
            < mg_text.index("(getField en 1)")
            < mg_text.index("(free en)")
            < mg_text.index("(mlExtTableFind (loadI64 (iadd ctx 56)) np nl)")
            < mg_text.index("(tuple np nl form)", mg_text.index("(mlExtTableFind"))):
        fail("loader.talma mlMergeExternForm extern-name release ordering differs")
    if re.search(r"\ben\b", mg_text[mg_text.index("(free en)") + len("(free en)"):]):
        fail("loader.talma mlMergeExternForm uses extern-name tuple after free")
    be_start = loader_text.index("(defn mlBuildExportMap")
    be_text = loader_text[be_start:loader_text.find("(defn mlBuildModuleMapping", be_start)]
    if not (be_text.index("(let ep (tuple (getField item 0) (getField item 1))")
            < be_text.index("(getField ep 0)")
            < be_text.index("(getField ep 1)")
            < be_text.index("(free ep)")
            < be_text.index("(let line (getField item 2)")
            < be_text.index("(let col (getField item 3)")
            < be_text.index("(mlNsFindType mod np nl)")):
        fail("loader.talma mlBuildExportMap export-map release ordering differs")
    if re.search(r"\bep\b", be_text[be_text.index("(free ep)") + len("(free ep)"):]):
        fail("loader.talma mlBuildExportMap uses export-map tuple after free")

    rel_start = loader_text.index("; --- Stored loader record release ---")
    rel_text = loader_text[rel_start:loader_text.index("; --- Entry point for the loader pass ---", rel_start)]
    for defn in ("(defn mlFreeStoredCellsGo ", "(defn mlFreeStoredCells ",
                 "(defn mlFreeModuleStoredCellsGo ", "(defn mlReleaseStoredRecords "):
        if loader_text.count(defn) != 1:
            fail(f"loader.talma cleanup definition count differs from 1: {defn}")
    if rel_text.count("(free e)") != 1:
        fail("loader.talma cleanup element free count differs from 1")
    if rel_text.count("(free ") != 1:
        fail("loader.talma cleanup frees more than the element tuple cell")
    for forbidden in ("getField", "listData", "listPush", "sTag", "sIdent",
                      "sList", "(free m)", "(free mods)", "(free ctx)",
                      "(free lst)", "(free tbl)"):
        if forbidden in rel_text:
            fail(f"loader.talma cleanup contains forbidden token: {forbidden}")
    for off, label in (("(iadd m 48)", "export-name list"),
                       ("(iadd m 80)", "extern-name list"),
                       ("(iadd ctx 56)", "external-table list"),
                       ("(iadd ctx 8)", "loaded-module list")):
        if rel_text.count(off) != 1:
            fail(f"loader.talma cleanup {label} offset count differs from 1")
    if rel_text.count("(iadd m ") != 2 or rel_text.count("(iadd ctx ") != 2:
        fail("loader.talma cleanup touches an offset outside m+48/m+80/ctx+8/ctx+56")
    if not (rel_text.index("(iadd m 48)") < rel_text.index("(iadd m 80)")
            < rel_text.index("(iadd ctx 8)")
            < rel_text.index("(iadd ctx 56)")):
        fail("loader.talma cleanup list walk ordering differs")
    lp_start = loader_text.index("(defn mlLoadProgram")
    lp_text = loader_text[lp_start:]
    if lp_text.count("(mlReleaseStoredRecords ctx)") != 1:
        fail("loader.talma mlLoadProgram cleanup call count differs from 1")
    ordering = (
        "(let forms2 (mlRewriteAllModules ctx)",
        "(mlValidateRootMain forms2 0 (listLen forms2))",
        "(mlDiagSet 0 0)",
        "(let tp (loadI64 (iadd ctx 80))",
        "(let tl (loadI64 (iadd ctx 88))",
        "(let srcs (loadI64 (iadd ctx 96))",
        "(let _ (mlReleaseStoredRecords ctx)",
        "(tuple forms2 tp tl srcs)",
    )
    positions = [lp_text.index(tok) for tok in ordering]
    if positions != sorted(positions):
        fail("loader.talma mlLoadProgram cleanup ordering differs")
    tail = lp_text[positions[-2] + len("(let _ (mlReleaseStoredRecords ctx)"):]
    for forbidden in ("(iadd mod 48)", "(iadd mod 80)", "(iadd ctx 56)",
                      "(iadd ctx 8)", "mlBuildExportMap", "mlRewriteAllModules",
                      "mlCollectExternsAll"):
        if forbidden in tail:
            fail(f"loader.talma mlLoadProgram reads a cleaned list after cleanup: {forbidden}")
    stdin_part = lp_text[:lp_text.index("(let rootIdP (loadI64 (iadd ctx 40))")]
    if "mlReleaseStoredRecords" in stdin_part:
        fail("loader.talma stdin branch unexpectedly calls cleanup")
    if loader_text.count("mlReleaseStoredRecords ctx") != 1:
        fail("loader.talma cleanup call outside mlLoadProgram")
    if loader_text.count("stale element pointers") != 1:
        fail("loader.talma cleanup stale element pointer note count differs from 1")
    for token in (
        "Free the element tuple cell of each stored list entry once without reading",
        "The list backing block and state cell remain allocated in",
        "open raw_buf_list debt with stale element pointers never read after cleanup",
        "Release the stored export-name 4-tuple cells, extern-name 2-tuple cells, and",
        "external-table 3-tuple cells after their last reads at the end of",
        "mlLoadProgram. Only the element tuple cells are freed; module records,",
        "context records, list backing blocks, list state cells, form pointers, and",
        "source slices remain allocated.",
        "Release the stored loader record tuple cells after",
        "their last reads and after the returned fields are",
        "captured; return the captured tuple unchanged.",
    ):
        if normalize(token) not in loader_norm:
            fail(f"loader.talma missing k36 cleanup token: {token}")

    for fixture in ("test/k14_select_probe.talma",
                    "test/k9_compiler_probe.talma",
                    "test/k11_inline_probe.talma",
                    "test/multi_compile_driver.talma",
                    "test/multi_compile_mark.c",
                    "test/multi_compile.py"):
        if (current / fixture).read_bytes() != (k35 / fixture).read_bytes():
            fail(f"current/{fixture} differs from retained tiers/talma_k35/{fixture}")
    for rel in ("src/compiler.talma", "lib/cmp/base.talma",
                "lib/cmp/borrow.talma", "lib/cmp/rc.talma"):
        if (current / rel).read_bytes() != (k35 / rel).read_bytes():
            fail(f"current/{rel} changed from retained tiers/talma_k35/{rel}")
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
        for token in K34_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k34 token: {token}")
        for token in K35_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k35 token: {token}")
        for token in K36_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k36 token: {token}")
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


LABELS = (
    "mlCollectExportNamesGo", "mlCollectExternName", "mlMergeExternForm",
    "mlLoadProgram", "mlAlloc", "mlPair",
    "mlBuildExportMap", "mlExtractUsePath", "mlExternNameOf", "mlFinishRoot",
)


def _row_tokens(prefix, r):
    return tuple(
        f"{prefix}{lbl}={v[0]}/{v[1]}"
        for lbl, v in zip(LABELS, r)
    )


def validate_report_text(text):
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K36 RELEASE OK: "):
        raise ReportError("missing K36 RELEASE OK line")
    first = lines[0]
    rows = lambda r: f"{r[0]}/{r[1]}"
    required = (
        f"child_seed_size={CHILD_SEED_SIZE}",
        f"child_seed_sha256={CHILD_SEED_SHA}",
        f"output_sha256={EXPECTED_OUTPUT_SHA}",
        f"output_bytes={EXPECTED_OUTPUT_BYTES}",
        f"stdin_output_sha256={STDIN_OUTPUT_SHA}",
        f"stdin_output_bytes={STDIN_OUTPUT_BYTES}",
        "release_blocks=486 release_bytes=15112",
        "parent_source_release=486/15112",
        "fixed_per_cycle_release=6/120",
        f"k9_output_sha256={K9_OUTPUT_SHA}",
        f"k9_output_bytes={K9_OUTPUT_BYTES}",
        "k9_release_delta=32/840",
        "k9_good_fault_output_equal=yes",
        f"k11_output_sha256={K11_OUTPUT_SHA}",
        f"k11_output_bytes={K11_OUTPUT_BYTES}",
        "k11_release_delta=31/816",
        "k11_good_fault_output_equal=yes",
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
    for prefix, r in (
        ("parent_", PARENT_ROWS),
        ("child_", CHILD_ROWS),
        ("k9_good_", K9_GOOD_ROWS),
        ("k9_removed_all_", K9_FAULT_ROWS["removed_all"]),
        ("k11_good_", K11_GOOD_ROWS),
        ("k11_removed_all_", K11_FAULT_ROWS["removed_all"]),
        ("stdin_good_", STDIN_GOOD_ROWS),
        ("stdin_removed_all_", STDIN_FAULT_ROWS["removed_all"]),
    ):
        for token in _row_tokens(prefix, r):
            if token not in first:
                raise ReportError(f"report missing token: {token}")
    for name in FAULT_NAMES:
        fr = FAULT_SELF_ROWS[name]
        d = FAULT_SELF_DELTAS[name]
        tok = (
            f"fault_{name}=[mlCollectExportNamesGo={rows(fr[0])} "
            f"mlCollectExternName={rows(fr[1])} "
            f"mlMergeExternForm={rows(fr[2])} "
            f"mlLoadProgram={rows(fr[3])} "
            f"mlAlloc={rows(fr[4])} "
            f"mlPair={rows(fr[5])} "
            f"mlBuildExportMap={rows(fr[6])} "
            f"mlExtractUsePath={rows(fr[7])} "
            f"mlExternNameOf={rows(fr[8])} "
            f"mlFinishRoot={rows(fr[9])} "
            f"release_delta={d[0]}/{d[1]} assertion=failed-as-expected]"
        )
        if tok not in first:
            raise ReportError(f"report missing fault token: {tok}")
        fd = PROBE_FAULT_DELTAS[name]
        fixed_token = f"fixed_{name}_delta={fd[0]}/{fd[1]}"
        if fixed_token not in first:
            raise ReportError(f"report missing fixed-site token: {fixed_token}")
    full_vg = (
        "valgrind_child_self=0/0",
        "valgrind_child_fixed_input=0/0",
        "valgrind_child_stdin=0/0",
        "valgrind_child_k9=0/0",
        "valgrind_child_k11=0/0",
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
        f"valgrind_child_k11={skip}",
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
        "HEAP ": 4, "SOURCE_TEXT ": 1, "ISOLATED ": 1,
        "MC parent ": 7, "MC child ": 7,
        "FIXED ": 1,
        "FAULT ": len(FAULT_NAMES) + 2,
        "K9 ": len(FAULT_NAMES) + 1,
        "K11 ": len(FAULT_NAMES) + 1,
        "STDIN ": 2,
        "VALGRIND ": 1, "INSTRUMENT_LIMITS ": 1,
    }
    for name in FAULT_NAMES:
        counts[f"MC fault_{name} "] = 7
    for prefix, count in counts.items():
        if sum(1 for line in lines if line.startswith(prefix)) != count:
            raise ReportError(f"report line {prefix.strip()} count is not {count}")
    heap_rows = {
        "parent": _row_tokens("", PARENT_ROWS),
        "child": _row_tokens("", CHILD_ROWS),
        "x1": _row_tokens("", X1_ROWS),
        "x2": _row_tokens("", X2_ROWS),
    }
    for tag in ("parent", "child", "x1", "x2"):
        prefix = f"HEAP {tag} "
        line = next((l for l in lines if l.startswith(prefix)), None)
        if line is None:
            raise ReportError(f"report missing HEAP {tag} line")
        expected = EXPECTED_HEAP_LINES[tag]
        if expected not in line:
            raise ReportError(f"HEAP {tag} totals differ from recorded k35 values")
        for token in heap_rows[tag]:
            if token not in line:
                raise ReportError(f"HEAP {tag} caller rows differ from recorded k35 rows")
    src_line = next((l for l in lines if l.startswith("SOURCE_TEXT ")), None)
    if src_line is None:
        raise ReportError("report missing SOURCE_TEXT line")
    for token in (
        "parent_mlAlloc=12788/1023824", "child_mlAlloc=12792/1024144",
        "parent_mlPair=8231/131696", "child_mlPair=8249/131984",
        "mlAlloc_delta=4/320", "mlPair_delta=18/288",
        "scope=added_helper_definitions_and_comments_not_released_tuples",
    ):
        if token not in src_line:
            raise ReportError(f"SOURCE_TEXT line missing token: {token}")
    for tag in FAULT_NAMES:
        token = f"FAULT {tag} "
        line = next((l for l in lines if l.startswith(token)), None)
        if line is None:
            raise ReportError(f"report missing FAULT {tag} line")
        fr = FAULT_SELF_ROWS[tag]
        for tok in _row_tokens("", fr):
            if tok not in line:
                raise ReportError(f"FAULT {tag} rows differ from recorded k35 rows")
        expected_total = FAULT_SELF_TOTALS[tag]
        if expected_total not in line:
            raise ReportError(f"FAULT {tag} totals differ from recorded k35 values")
        d = FAULT_SELF_DELTAS[tag]
        if f"release_delta={d[0]}/{d[1]}" not in line:
            raise ReportError(f"FAULT {tag} release delta differs")
        if "assertion=failed-as-expected" not in line:
            raise ReportError(f"FAULT {tag} assertion marker differs")
    site_blocks = sum(FAULT_SELF_DELTAS[n][0] for n in FAULT_SITE_NAMES)
    site_bytes = sum(FAULT_SELF_DELTAS[n][1] for n in FAULT_SITE_NAMES)
    if (site_blocks, site_bytes) != FAULT_SELF_DELTAS["removed_all"]:
        raise ReportError("per-site fault delta sum differs from removed_all")
    if (FAULT_SELF_DELTAS["removed_export_names"],
            FAULT_SELF_DELTAS["removed_extern_names"],
            FAULT_SELF_DELTAS["removed_extern_table"]) != (
            (454, 14528), (23, 368), (9, 216)):
        raise ReportError("stored loader site delta rows differ from recorded pins")
    m_stdin = re.search(r"stdin_output_sha256=([0-9a-f]{64}) stdin_output_bytes=(\d+)", first)
    if m_stdin is None:
        raise ReportError("report stdin output identity missing")
    if m_stdin.group(1) != STDIN_OUTPUT_SHA or int(m_stdin.group(2)) != STDIN_OUTPUT_BYTES:
        raise ReportError("report stdin output identity differs from recorded pin")
    if not re.search(r"STDIN good .*output_sha256=" + m_stdin.group(1) + r" output_bytes=" + m_stdin.group(2), text):
        raise ReportError("report STDIN good output identity differs")
    for key in ("k9_output_sha256=" + K9_OUTPUT_SHA + " k9_output_bytes=" + str(K9_OUTPUT_BYTES),
                "k11_output_sha256=" + K11_OUTPUT_SHA + " k11_output_bytes=" + str(K11_OUTPUT_BYTES)):
        if key not in first:
            raise ReportError("report file-arm output identity missing")
    if "delta_explained=mlCollectExportNamesGo_mlCollectExternName_mlMergeExternForm" not in text:
        raise ReportError("isolated delta explanation missing")
    if "single_input_limitation=current_test_k14_select_probe_only" not in text:
        raise ReportError("single-input limitation missing")
    if "stdin_control_only=yes" not in text:
        raise ReportError("stdin control-only marker missing")
    if "k9_data_arm=yes" not in text:
        raise ReportError("k9 data-arm marker missing")
    if "k11_inline_arm=yes" not in text:
        raise ReportError("k11 inline-arm marker missing")
    if "k14_fixed_input_no_export_names=yes" not in text:
        raise ReportError("k14 row limitation marker missing")
    if "k14_exercises_extern_and_table_only=yes" not in text:
        raise ReportError("k14 exercise marker missing")
    if "k9_k11_single_compile_only=yes" not in text:
        raise ReportError("k9/k11 single-compile limitation marker missing")
    if "no_multi_module_fixed_multi_compile_claim=yes" not in text:
        raise ReportError("multi-module fixed-input claim boundary missing")
    if "all_three_rows_self_compile=yes" not in text:
        raise ReportError("self-compile coverage marker missing")
    if "snapshot=pre-cleanup-before-mlFreeOutputBuffer-mlFreeSourceBuffers-freeVtEntries,no-post-cleanup-claim" not in text:
        raise ReportError("snapshot limitation marker missing")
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
    for tag in ("parent", "child") + tuple(f"fault_{n}" for n in FAULT_NAMES):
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
    for cycle in range(1, 7):
        cb = mc["child"][cycle - 1]
        cf = mc["child"][cycle]
        pb = mc["parent"][cycle - 1]
        pf = mc["parent"][cycle]
        g_free = cf["free"] - cb["free"]
        p_free = pf["free"] - pb["free"]
        g_bytes = (cf["freed_requested_bytes"]
                   - cb["freed_requested_bytes"])
        p_bytes = (pf["freed_requested_bytes"]
                   - pb["freed_requested_bytes"])
        if (g_free - p_free, g_bytes - p_bytes) != PROBE_PER_CYCLE:
            raise ReportError(
                f"MC child-parent cycle {cycle} release delta differs from {PROBE_PER_CYCLE}")
    def parse_fields(lines_, prefix, tags):
        out = {}
        for line in lines_:
            if not line.startswith(prefix):
                continue
            parts = line.split()
            tag = parts[1]
            fields = {}
            for item in parts[2:]:
                if "=" in item:
                    key, value = item.split("=", 1)
                    fields[key] = value
            out[tag] = fields
        if sorted(out) != sorted(tags):
            raise ReportError(f"{prefix.strip()} arm tags missing")
        return out
    k9 = parse_fields(lines, "K9 ", ("good",) + FAULT_NAMES)
    k11 = parse_fields(lines, "K11 ", ("good",) + FAULT_NAMES)
    for label, table, good_rows, rows_map, deltas, sha, nbytes in (
        ("K9", k9, K9_GOOD_ROWS, K9_FAULT_ROWS, K9_FAULT_DELTAS, K9_OUTPUT_SHA, K9_OUTPUT_BYTES),
        ("K11", k11, K11_GOOD_ROWS, K11_FAULT_ROWS, K11_FAULT_DELTAS, K11_OUTPUT_SHA, K11_OUTPUT_BYTES),
    ):
        g = table["good"]
        for lbl, v in zip(LABELS, good_rows):
            if g[lbl] != f"{v[0]}/{v[1]}":
                raise ReportError(f"{label} good rows differ")
        if g["output_sha256"] != sha or g["output_bytes"] != str(nbytes):
            raise ReportError(f"{label} good output identity differs")
        if g["output_equals_good"] != "yes" or g["zero_invalid_double_free"] != "yes":
            raise ReportError(f"{label} good output/validity marker differs")
        for tag in FAULT_NAMES:
            fr = rows_map[tag]
            for lbl, v in zip(LABELS, fr):
                if table[tag][lbl] != f"{v[0]}/{v[1]}":
                    raise ReportError(f"{label} {tag} rows differ")
            if table[tag]["release_delta"] != f"{deltas[tag][0]}/{deltas[tag][1]}":
                raise ReportError(f"{label} {tag} release delta differs")
            if table[tag]["output_equals_good"] != "yes":
                raise ReportError(f"{label} {tag} output equality missing")
            if table[tag]["zero_invalid_double_free"] != "yes":
                raise ReportError(f"{label} {tag} zero invalid/double free missing")
            if table[tag]["output_sha256"] != sha or table[tag]["output_bytes"] != str(nbytes):
                raise ReportError(f"{label} {tag} output identity differs")
    stdin = parse_fields(lines, "STDIN ", ("good", "removed_all"))
    if stdin["good"]["output_sha256"] != STDIN_OUTPUT_SHA or stdin["good"]["output_bytes"] != str(STDIN_OUTPUT_BYTES):
        raise ReportError("STDIN good output identity differs")
    for tag, expected_rows in (("good", STDIN_GOOD_ROWS),
                               ("removed_all", STDIN_FAULT_ROWS["removed_all"])):
        for lbl, v in zip(LABELS, expected_rows):
            if stdin[tag][lbl] != f"{v[0]}/{v[1]}":
                raise ReportError(f"STDIN {tag} rows differ")
        if stdin[tag]["output_equals_good"] != "yes":
            raise ReportError(f"STDIN {tag} output equality missing")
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
                              "fault_double_free=", "fault_before_read=",
                              "child_k11=0/0"):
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
        print("K36 RELEASE POLICY OK: report_valid=yes release_blocks=486 "
              "release_bytes=15112 faults=6 sites=3 k9_delta=32/840 "
              "k11_delta=31/816 stdin_delta=0/0 outcome=not_met")
        return 0
    root = pathlib.Path(args.root).resolve()
    check_record(root)
    check_rotation_and_sources(root)
    check_findings(root)
    print(
        "K36 RELEASE POLICY OK: "
        f"sections={len(RECORD_SECTIONS)} tokens={len(RECORD_TOKENS)} "
        "candidate2_slice2=deferred candidate3=not_started "
        "allowlist=1 changed=loader unchanged_cmp=17 "
        "k35_files=102 k35_pins=102 current_files=104 retained_tiers=89 "
        "seed=1364180 release=486/15112 rows=79 closure=3 "
        "f049_f070=carried f079=resolved t_c3=not_met"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
