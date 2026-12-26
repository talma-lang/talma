#!/usr/bin/env python3
"""Static policy and report validator for the talma_k26 borrow-signature list release under talma_k28.

Checks the k26 record, the one-file compiler-source allowlist against retained
tiers/talma_k25/, the retained k25 82-file copy and 82 pins, the retained k26 84-file copy, the current 86-file
list, the preserved F049/F070 carried rows with historical k1/k18..k27 evidence,
F079 resolved closure:3, rows=79, closure=3, no active T-C4 row, no positive
T-C3 met claim, no magic-number or process-exit registry/arena implementation,
no candidate 3 drop path, and the remaining raw_buf_list debt. With
--validate-report it validates a rendered k26_release.py report. Reads only
static files or one report.
"""

import argparse
import hashlib
import pathlib
import re
import sys

RECORD = "current/OWNERSHIP_RELEASE.md"
LIVE = "current/LIVE_HEAP_CLASSIFICATION.md"
MULTI = "current/MULTI_COMPILE_BASELINE.md"
FINDINGS = "docs/FINDINGS.md"
MILESTONE = "docs/PERFORMANCE_MILESTONE.md"
RUNNER = "current/test/k26_release.py"
POLICY = "current/test/k26_release_policy.py"

SEED_SIZE = 1359822
SEED_SHA = "eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed"
K25_SEED_SIZE = 1359508
K25_SEED_SHA = "a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90"
K24_SEED_SIZE = 1358090
K24_SEED_SHA = "7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1"
BORROW_SHA = "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77"
K25_BORROW_SHA = "819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a"
RC_SHA = "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0"
COMPILER_SHA = "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c"
DRIVER_SHA = "0d7617479ef04061698ce47376c662f902bf61c84ee65828a850144951c92bd8"
K14_CLIF_A_SIZE = 1358424
K14_CLIF_A_SHA = "fbfbd1d699c7b954f92f3dce0718dafdfc300201eb0f5a878568e689238db861"
K24_FILE_COUNT = 80
K25_FILE_COUNT = 82
K26_FILE_COUNT = 84
K27_FILE_COUNT = 86
CURRENT_FILE_COUNT = 104
RETAINED_TIER_COUNT = 89
K27_SEED_SIZE = 1359982
K27_SEED_SHA = "7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c"
K27_LOADER_SHA = "23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7"
K28_SEED_SIZE = 1364180
K28_SEED_SHA = "1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e"
K28_LOADER_SHA = "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a"
CMP_MODULES = 18
COMPILER_SOURCES = 19
CHANGED_SOURCES = {
    "lib/cmp/borrow.talma": BORROW_SHA,
}
K25_CHANGED_SOURCES = {
    "lib/cmp/borrow.talma": K25_BORROW_SHA,
    "lib/cmp/rc.talma": RC_SHA,
}

K25_PINS = {
    'BOTTLENECK_RESULTS.md': '89c905759889ee5ae598318a56404255c38ed57c83e9eb9e6f396a7ed478d032',
    'BUFFER_RELEASE_PROPOSAL.md': '0d6e358a6f1131944ec27c3f3e66c6fb053c6b520d5d7d82a293911ceedb79f1',
    'COMPILER_BENCHMARK.md': '64e9fb5a5e1adecbc2ef443c6bed12cb5acc5e7f45d97ad079b5f5440915459e',
    'FREEZE_READINESS.md': '7631a2bd1223e94848a30027b187554b6f4e7f9060de888de9172f1da43ecc02',
    'INSTRUCTION_COST.md': '3cd84fa9fe7e09054431463c148bcc4a74db1e1a375eeaddca0240d7f4c01492',
    'INVALID_READ_TRIAGE.md': '9e733a462e4c2e6a7fe88c306d8d931edd1bd477f108b3b6ced096665d77c743',
    'LIVE_HEAP_CLASSIFICATION.md': '2a3b2d87762cba418f791d1d66e73570b74610485147f8dd969980b8eaf5b441',
    'MULTI_COMPILE_BASELINE.md': '2d5fc00fa4b6daafd429cda4a67797ca60944e2d9848e5df8bf2b78c00c25edb',
    'OWNERSHIP_RELEASE.md': '9ef40fe555682dd38bf46414ef41461bf2ed63ec39b55c8b38469b9013b7e636',
    'PROPOSAL.md': '57dc098717f0b7c58e5e404c6f2e0ec46b90dbc229dfe2c7317f6c187737fb0a',
    'check-docs.sh': 'f0167d9d4d698592b0a35ef89661f5c5a63ae8240047bcfe089e03e93abe273b',
    'check-step.sh': '9db021f3996548131fb10fbdcc82a6eec4044ade920d504ec315c36c9032f1f4',
    'frozen.clif': 'a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90',
    'lib/cmp/base.talma': 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54',
    'lib/cmp/borrow.talma': '819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a',
    'lib/cmp/bytes.talma': '468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d',
    'lib/cmp/data.talma': 'a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2',
    'lib/cmp/diag.talma': 'b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f',
    'lib/cmp/elab.talma': '87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb',
    'lib/cmp/emit.talma': '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    'lib/cmp/lexer.talma': 'df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1',
    'lib/cmp/loader.talma': '51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb',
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
    'test/buffer_release_policy.py': '1aea0755ae44909c7352686b0f24b59ef38ea069ef7a769845018b6e4a73b442',
    'test/change_policy.py': '24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4',
    'test/ci_policy.py': '98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd',
    'test/closure_policy.py': '567e2f6f65f15ad964b7670c2a9a25ce3142cd54e7379d1ff07e90020a7edafd',
    'test/compiler_benchmark_policy.py': '6372686cec89f53c9b3438b357ac9e8a1c521d4f44b859e9dcd5220da5ee6f13',
    'test/dir_walk_extended.py': '14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c',
    'test/docs_policy.py': 'd53b500420d84ad2d8dfb2c70338172a74371c1536e0e5eb182918c63b0b80b8',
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
    'test/findings_policy.py': 'a951230eab8d3a42f11cc59ef4797d76b6f8afa74abceb50b166bd8d31cbdf34',
    'test/heap_attribution.py': '529d568ebe8096a778112e5e1f45536b976e60cc2d56ada3bd3b28333ca43233',
    'test/instruction_cost_policy.py': '8416a130053e4dc8b7538e4af054ee78cf22e3197eda924bc976c83305e321ac',
    'test/k10_dir_walk_probe.talma': '9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82',
    'test/k11_inline_probe.talma': '6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382',
    'test/k12_inline_probe.talma': 'cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542',
    'test/k13_byte_mask_probe.talma': '5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b',
    'test/k14_select_probe.talma': 'c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2',
    'test/k20_growth_ownership.talma': 'a236266eaefe1858c2be224ee4a4bc87cb069ff24a93063416084f5e04587b27',
    'test/k20_growth_policy.py': 'd8f5ad8418d6fabcef45588f412f4957a7bf6619bfa04c316e80dc4c099ca9ae',
    'test/k20_growth_release.py': 'd2d818f26e01c3324a1f53cd42209c91a6b27872042503e8b50feb2466df9480',
    'test/k21_release.py': 'f596515af6c587d8d402dff3a8bec94e1fa97135caa15651031f24acc178f5fe',
    'test/k21_release_policy.py': '1e4fddf9cef27a1f899c222fa3b0d4d8eb94c37e44eb44ebbcd78eb2734d93e0',
    'test/k22_valgrind_policy.py': '878a436089e0d2c4913def6e4e8384065c1069438a9f5b97d4c6f4cf789c6c84',
    'test/k22_valgrind_triage.py': '22326b0302bd2af26aefdf5c8714010c37b71f6d11efc43fc27c2edc8058605d',
    'test/k23_heap_classification.py': '91e4f36f5a780f4d8e40eb53bee69c04c605c84095abd64f3875c62a81cfa502',
    'test/k24_release.py': 'f677cc2e71af90e801e32d8e96aa4894e7defea9988c6662515b8941cd9c731f',
    'test/k24_release_policy.py': 'e3a53015cdade128996cbada206c0d6193c71baafb9b55fc4ede9a4124f7129f',
    'test/k25_release.py': '56d538fa198b7b3eaf9d766ee2e1b01f1c1d77965fcbbce0a1c9371d41062bc8',
    'test/k25_release_policy.py': '0390437616018598d5636fdb25a8d9b901587d9a3b8d51f8ee6062f4b9eeaec5',
    'test/k8_compiler_probe.talma': 'c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109',
    'test/k9_compiler_probe.talma': '175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0',
    'test/license_policy.py': '0c5fcc345b64eb4707168fb7bf9428652a0d6a7155b71eecda1f20244fdd6db7',
    'test/milestone_policy.py': '413957e7b846e0bfcc299769fe68ffafaf05f07bab66b4ca444006cbecd2f243',
    'test/multi_compile.py': '7b602d00955b113ad7f195a73028c1ecc53b83d5e5541bbabda49117614009d2',
    'test/multi_compile_driver.talma': '0d7617479ef04061698ce47376c662f902bf61c84ee65828a850144951c92bd8',
    'test/multi_compile_mark.c': '865de7a286208693f4357158f1bc9b8b7564edcf8ab36aaf1cf65ab762358f5f',
    'test/multi_compile_policy.py': 'c3dba2734a2161b7f0ec312d4551c5a26186bfc70aaad21841cdfe0672ea5cb6',
    'test/owned_diag_helper_param.talma': '62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f',
    'test/perf_instructions.py': 'd99e7dec8300091d3e31f8b50628093043430e2558c4007c182711ede4d4185f',
    'test/workload_benchmark_policy.py': 'c07afbe94171061a25b3bbbd905c44036eff68aebf680de86d2b7ed6352d9a7e',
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

RECORD_TITLE = "# talma_k26 borrow-signature list backing and state release"
RECORD_SECTIONS = (
    "## k26 scope and rotation",
    "## k26 borrow-signature list ownership and escape contract",
    "## k26 fixed-point protocols",
    "## k26 release evidence and fault isolation",
    "## k26 valgrind, leak-check trigger, and instrument limits",
    "## k26 compiler benchmark",
    "## k26 outcome, findings, and falsifier",
)
RECORD_TOKENS = (
    "talma_k26",
    "tiers/talma_k25/",
    "copy identity 82/82",
    "82 pinned sha256 rows",
    "79 retained tiers",
    "84 files",
    "1 changed compiler-source file",
    "18 `current/lib/cmp/*.talma` modules",
    "17 `current/lib/cmp/*.talma` modules",
    "19 compiler source files",
    "src/compiler.talma",
    "lib/cmp/borrow.talma",
    "lib/cmp/rc.talma",
    "current/test/k26_release.py",
    "current/test/k26_release_policy.py",
    "K26 RELEASE OK",
    "K26 RELEASE POLICY OK",
    BORROW_SHA,
    K25_BORROW_SHA,
    RC_SHA,
    COMPILER_SHA,
    "1359822",
    SEED_SHA,
    "1359508",
    K25_SEED_SHA,
    "1358424",
    K14_CLIF_A_SHA,
    "freeBorrowSigs",
    "freeBorrowSigsGo",
    "sortBorrowSigs",
    "buildBorrowSigsFix",
    "buildBorrowSigsZero",
    "sigArrToList",
    "sigListToArr",
    "(listNew 16)",
    "(listNew n)",
    "listData",
    "listGrow",
    "(free (listData sigs))",
    "(free sigs)",
    "no escaping raw pointer",
    "no duplicate pointer",
    "no process-exit registry or arena",
    "193455/5749512",
    "7365/2074176",
    "193544/5742432",
    "7364/2057792",
    "193547/5752264",
    "193545/5742456",
    "193546/5752240",
    "2484236",
    "11714",
    "2472522",
    "89395592",
    "7771896",
    "81623696",
    "2485215",
    "11718",
    "2473497",
    "89426544",
    "7798112",
    "81628432",
    "2472518",
    "2473501",
    "4/26216",
    "2/16408",
    "2/9808",
    "4/536",
    "2/280",
    "2/256",
    "16384",
    "9784",
    "24",
    "29",
    "21",
    "0 errors from 0 contexts",
    "21 errors from 5 contexts",
    "30811 errors from 52 contexts",
    "2446",
    "3 contexts",
    "281822",
    "100 contexts",
    "raw_buf_list",
    "stale element pointers",
    "`raw_buf_list` process-lifetime owner contract",
    "single-input limitation",
    "current/test/k14_select_probe.talma",
    "--leak-check=no",
    "leak-check trigger",
    "leak_check_trigger",
    "Rationale:",
    "Owner:",
    "Trigger:",
    "Remaining-debt note:",
    "Candidate 2 status:",
    "Candidate 3 status:",
    "candidate 2 slice 2",
    "non-escaping transient builders",
    "escape analysis",
    "explicitly deferred",
    "not completed and not waived",
    "candidate 3 root-drop implementation has not started",
    "OUTCOME T-C3=not met",
    "no target is marked met",
    "F049",
    "F070",
    "carried",
    "F079",
    "resolved",
    "closure:3",
    "rows=79",
    "Falsifier:",
)
LIVE_TOKENS = (
    "talma_k26",
    "tiers/talma_k25/",
    "copy identity 82/82",
    "82 pinned sha256 rows",
    "79 retained tiers",
    "84 files",
    BORROW_SHA,
    RC_SHA,
    "1359822",
    SEED_SHA,
    "2484236", "11714", "2472522", "89395592", "7771896", "81623696",
    "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
    "2472518", "2473501",
    "193455/5749512", "7365/2074176",
    "193544/5742432", "7364/2057792",
    "4/26216", "2/16408", "2/9808",
    "raw_buf_list", "stale element pointers",
    "`raw_buf_list` process-lifetime owner contract",
    "candidate 2 slice 2", "explicitly deferred",
    "candidate 3 root-drop implementation has not started",
    "OUTCOME T-C3=not met",
)
MULTI_TOKENS = (
    "talma_k26",
    "tiers/talma_k25/",
    "copy identity 82/82",
    "82 pinned sha256 rows",
    "79 retained tiers",
    "84 files",
    "current/test/k26_release.py",
    "K26 RELEASE OK",
    "1359822",
    SEED_SHA,
    BORROW_SHA,
    RC_SHA,
    "2484236", "11714", "2472522", "89395592", "7771896", "81623696",
    "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
    "4/536", "2/280", "2/256",
    "fault_per_cycle_malloc_equality=yes",
    "single-input limitation",
    "current/test/k14_select_probe.talma",
    "0 errors from 0 contexts",
    "OUTCOME T-C3=not met",
    "no target is marked met",
    "candidate 2 slice 2",
    "candidate 3 root-drop implementation has not started",
)
FINDINGS_K26_TOKENS = (
    "talma_k26",
    "current/OWNERSHIP_RELEASE.md",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/test/k26_release.py",
    "current/test/k26_release_policy.py",
    "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
    "193455/5749512", "7365/2074176",
    "193544/5742432", "7364/2057792",
    "4/26216", "2/16408", "2/9808",
    "0 blocks / 0 bytes",
    "1359822",
    "84 files",
    "79 retained tiers",
    "1 changed compiler-source file",
    "candidate 2 slice 2",
    "explicitly deferred",
    "candidate 3 root-drop implementation has not started",
    "no target is marked met",
    "T-C3 is not met",
    'talma_k27', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/test/k27_release.py', 'current/test/k27_release_policy.py', '2486446',
    '11738', '2474708', '89470584', '7798448', '81672136', '2485215', '11718', '2473497',
    '89426544', '7798112', '81628432', '19/304', '0/0', '1/16', '0 blocks / 0 bytes',
    '1359982', '86 files', '80 retained tiers', '1 changed compiler-source file',
    'current/lib/cmp/loader.talma',
    '23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7',
    'candidate 2 slice 2', 'explicitly deferred',
    'candidate 3 root-drop implementation has not started', 'no target is marked met',
    'T-C3 is not met',
    'talma_k28',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/test/k28_release.py',
    'current/test/k28_release_policy.py',
    '2486446',
    '11738',
    '2474708',
    '89470584',
    '7798448',
    '81672136',
    '2488148',
    '11777',
    '2476371',
    '89532712',
    '7799496',
    '81733216',
    '37/888',
    '0/0',
    '19/456',
    '18/432',
    '1/24',
    '0 blocks / 0 bytes',
    '1360245',
    '88 files',
    '81 retained tiers',
    '1 changed compiler-source file',
    'current/lib/cmp/loader.talma',
    '399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728',
    'candidate 2 slice 2',
    'explicitly deferred',
    'candidate 3 root-drop implementation has not started',
    'no target is marked met',
    'T-C3 is not met',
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


def fail(message):
    print(f"K26 RELEASE POLICY FAIL: {message}")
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


def k26_body(record):
    start = record.find(RECORD_TITLE + "\n")
    if start == -1:
        fail("k26 release record heading missing")
    if record.count(RECORD_TITLE) != 1:
        fail("k26 release record heading count is not 1")
    return record[start:]


def check_record(root):
    record = read(root, RECORD)
    body = k26_body(record)
    for section in RECORD_SECTIONS:
        if body.count(section + "\n") != 1:
            fail(f"k26 release record section {section} count is not 1")
    order = [body.index(section + "\n") for section in RECORD_SECTIONS]
    if order != sorted(order):
        fail("k26 release record sections are not in order")
    require_tokens("k26 release record", body, RECORD_TOKENS)
    if MET_CLAIM_PATTERN.search(body):
        fail("k26 release record carries a positive T-C3 met claim")
    for field in ("Rationale:", "Owner:", "Trigger:",
                  "Remaining-debt note:", "Candidate 2 status:",
                  "Candidate 3 status:"):
        if field not in body:
            fail(f"deferral field missing: {field}")
    if "3600000" in body or re.search(r"\b1000\b", body) or "t_c3_live_window" in body:
        fail("k26 release record carries T-C3 magic-number wording")
    if "process-exit registry" in body and "no process-exit registry" not in body:
        fail("k26 release record carries affirmative process-exit registry wording")
    if "arena" in body and "no process-exit registry or arena" not in body:
        fail("k26 release record carries affirmative arena wording")
    for marker in FORBIDDEN_DROP_MARKERS:
        if marker in body:
            fail(f"k26 release record carries forbidden candidate 3 drop marker: {marker}")
    if "/tmp/" in body:
        fail("k26 release record carries a /tmp/ path")
    live = read(root, LIVE)
    live_sec = live[live.find("## talma_k26 borrow-signature list release"):]
    require_tokens("k26 live-heap release section", live_sec, LIVE_TOKENS)
    multi = read(root, MULTI)
    multi_sec = multi[multi.find("## talma_k26 borrow-signature list release multi-compile baseline"):]
    require_tokens("k26 multi-compile section", multi_sec, MULTI_TOKENS)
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
    for needed in ("test/k26_release.py", "test/k26_release_policy.py",
                   "test/k27_release.py", "test/k27_release_policy.py",
                   "test/k28_release.py", "test/k28_release_policy.py",
                   "OWNERSHIP_RELEASE.md", "LIVE_HEAP_CLASSIFICATION.md"):
        if needed not in current_files:
            fail(f"missing k26 file: current/{needed}")
    tiers = root / "tiers"
    tier_dirs = sorted(p for p in tiers.iterdir() if p.is_dir())
    if len(tier_dirs) != RETAINED_TIER_COUNT:
        fail(f"retained tier count is {len(tier_dirs)} expected {RETAINED_TIER_COUNT}")
    k25 = tiers / "talma_k25"
    if not k25.is_dir():
        fail("missing retained tiers/talma_k25/")
    k25_files = sorted(p.relative_to(k25).as_posix()
                       for p in k25.rglob("*") if p.is_file())
    if len(k25_files) != K25_FILE_COUNT:
        fail(f"tiers/talma_k25 file count is {len(k25_files)} expected {K25_FILE_COUNT}")
    if set(k25_files) != set(K25_PINS):
        fail("tiers/talma_k25 exact file list differs from 82 pin rows")
    if len(K25_PINS) != K25_FILE_COUNT:
        fail(f"k25 pin row count is {len(K25_PINS)} expected {K25_FILE_COUNT}")
    for rel, want in K25_PINS.items():
        got = hashlib.sha256((k25 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"k25 pin drift: tiers/talma_k25/{rel} hash {got} expected {want}")
    k25_seed = (k25 / "frozen.clif").read_bytes()
    if len(k25_seed) != K25_SEED_SIZE or hashlib.sha256(k25_seed).hexdigest() != K25_SEED_SHA:
        fail("retained k25 seed identity differs")
    if not (k25 / "check-step.sh").stat().st_mode & 0o111:
        fail("retained k25 check-step.sh not executable")
    if not (k25 / "check-docs.sh").stat().st_mode & 0o111:
        fail("retained k25 check-docs.sh not executable")
    k26 = tiers / "talma_k26"
    if not k26.is_dir():
        fail("missing retained tiers/talma_k26/")
    k26_files = sorted(p.relative_to(k26).as_posix()
                       for p in k26.rglob("*") if p.is_file())
    if len(k26_files) != K26_FILE_COUNT:
        fail(f"tiers/talma_k26 file count is {len(k26_files)} expected {K26_FILE_COUNT}")
    expected_k26_files = tuple(f for f in CURRENT_FILES
                               if f not in ("test/k27_release.py",
                                            "test/k27_release_policy.py",
                                            "test/k28_release.py",
                                            "test/k28_release_policy.py",
                                            "GATE_COST.md",
                                            "test/k29_gate_cost_policy.py",
                                            "test/k30_release.py",
                                            "test/k30_release_policy.py",
                                            "test/k31_release.py",
                                            "test/k31_release_policy.py",
                                            "test/k32_release.py",
                                            "test/k32_release_policy.py",
                                            "test/k33_release.py",
                                            "test/k33_release_policy.py",
                                            "test/k34_release.py",
                                            "test/k34_release_policy.py",
                                            "test/k35_release.py",
                                            "test/k35_release_policy.py",
                                            "test/k36_release.py",
                                            "test/k36_release_policy.py"))
    if tuple(k26_files) != expected_k26_files:
        fail("tiers/talma_k26 exact file list differs")
    k26_seed = (k26 / "frozen.clif").read_bytes()
    if len(k26_seed) != SEED_SIZE or hashlib.sha256(k26_seed).hexdigest() != SEED_SHA:
        fail("retained k26 seed identity differs")
    k27 = tiers / "talma_k27"
    if not k27.is_dir():
        fail("missing retained tiers/talma_k27/")
    k27_files = sorted(p.relative_to(k27).as_posix()
                       for p in k27.rglob("*") if p.is_file())
    if len(k27_files) != K27_FILE_COUNT:
        fail(f"tiers/talma_k27 file count is {len(k27_files)} expected {K27_FILE_COUNT}")
    expected_k27_files = tuple(f for f in CURRENT_FILES
                               if f not in ("test/k28_release.py",
                                            "test/k28_release_policy.py",
                                            "GATE_COST.md",
                                            "test/k29_gate_cost_policy.py",
                                            "test/k30_release.py",
                                            "test/k30_release_policy.py",
                                            "test/k31_release.py",
                                            "test/k31_release_policy.py",
                                            "test/k32_release.py",
                                            "test/k32_release_policy.py",
                                            "test/k33_release.py",
                                            "test/k33_release_policy.py",
                                            "test/k34_release.py",
                                            "test/k34_release_policy.py",
                                            "test/k35_release.py",
                                            "test/k35_release_policy.py",
                                            "test/k36_release.py",
                                            "test/k36_release_policy.py"))
    if tuple(k27_files) != expected_k27_files:
        fail("tiers/talma_k27 exact file list differs")
    k27_seed = (k27 / "frozen.clif").read_bytes()
    if len(k27_seed) != K27_SEED_SIZE or hashlib.sha256(k27_seed).hexdigest() != K27_SEED_SHA:
        fail("retained k27 seed identity differs")
    if not (k26 / "check-step.sh").stat().st_mode & 0o111:
        fail("retained k26 check-step.sh not executable")
    if not (k26 / "check-docs.sh").stat().st_mode & 0o111:
        fail("retained k26 check-docs.sh not executable")
    cur_seed = (current / "frozen.clif").read_bytes()
    if len(cur_seed) != K28_SEED_SIZE or hashlib.sha256(cur_seed).hexdigest() != K28_SEED_SHA:
        fail("current/frozen.clif size or sha256 differs from k28 seed")
    if cur_seed == k26_seed:
        fail("current/frozen.clif unchanged from retained k26 seed")
    cmp_modules = sorted((current / "lib" / "cmp").glob("*.talma"))
    if len(cmp_modules) != CMP_MODULES:
        fail(f"current/lib/cmp module count is {len(cmp_modules)} expected {CMP_MODULES}")
    expected_sources = ["src/compiler.talma"] + [
        f"lib/cmp/{p.name}" for p in cmp_modules
    ]
    if len(expected_sources) != COMPILER_SOURCES:
        fail(f"compiler source count is {len(expected_sources)} expected {COMPILER_SOURCES}")
    k26_changed = {}
    for rel in expected_sources:
        cur = k26 / rel
        old = k25 / rel
        if not old.is_file():
            fail(f"retained k25 missing compiler source: {rel}")
        if cur.read_bytes() != old.read_bytes():
            k26_changed[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if k26_changed != CHANGED_SOURCES:
        fail(f"k26 retained compiler source allowlist changed files: {sorted(k26_changed)}")
    for rel, want in CHANGED_SOURCES.items():
        got = hashlib.sha256((k26 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"tiers/talma_k26/{rel} sha256 is {got} expected {want}")
    k27_changed = {}
    for rel in expected_sources:
        cur = k27 / rel
        old = k26 / rel
        if cur.read_bytes() != old.read_bytes():
            k27_changed[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if k27_changed != {"lib/cmp/loader.talma": K27_LOADER_SHA}:
        fail(f"k27 compiler source allowlist changed files: {sorted(k27_changed)}")
    current_vs_k27 = {}
    for rel in expected_sources:
        cur = current / rel
        old = k27 / rel
        if cur.read_bytes() != old.read_bytes():
            current_vs_k27[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if current_vs_k27 != {"lib/cmp/loader.talma": K28_LOADER_SHA}:
        fail(f"k26 compiler source allowlist changed files: {sorted(current_vs_k27)}")
    current_vs_k26 = {}
    for rel in expected_sources:
        cur = current / rel
        old = k26 / rel
        if cur.read_bytes() != old.read_bytes():
            current_vs_k26[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if current_vs_k26 != {"lib/cmp/loader.talma": K28_LOADER_SHA}:
        fail(f"k26 compiler source allowlist changed files: {sorted(current_vs_k26)}")
    current_vs_k25 = {}
    for rel in expected_sources:
        cur = current / rel
        old = k25 / rel
        if cur.read_bytes() != old.read_bytes():
            current_vs_k25[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if current_vs_k25 != {"lib/cmp/borrow.talma": BORROW_SHA,
                          "lib/cmp/loader.talma": K28_LOADER_SHA}:
        fail(f"current compiler source allowlist changed files: {sorted(current_vs_k25)}")
    if (current / "lib" / "cmp" / "rc.talma").read_bytes() != (k25 / "lib" / "cmp" / "rc.talma").read_bytes():
        fail("current/lib/cmp/rc.talma changed from retained k25")
    if hashlib.sha256((current / "lib" / "cmp" / "rc.talma").read_bytes()).hexdigest() != RC_SHA:
        fail("current/lib/cmp/rc.talma sha256 differs from k25 hash")
    if hashlib.sha256((current / "src" / "compiler.talma").read_bytes()).hexdigest() != COMPILER_SHA:
        fail("current/src/compiler.talma sha256 differs from k25 hash")
    driver = (current / "test" / "multi_compile_driver.talma").read_bytes()
    if hashlib.sha256(driver).hexdigest() != DRIVER_SHA:
        fail("current/test/multi_compile_driver.talma sha256 differs")
    if "(freeVtEntries vt)" not in driver.decode("utf-8"):
        fail("multi_compile_driver.talma missing freeVtEntries call")
    borrow_text = read(root, "current/lib/cmp/borrow.talma")
    for token in ('(extern "free"', "(defn freeBorrowSigs",
                  "(defn freeBorrowSigsGo", "(free arr)",
                  "(let _ (free mask) 0)", "(let _ (free e)",
                  "(free (listData sigs))", "(free sigs)"):
        if token not in borrow_text:
            fail(f"borrow.talma missing release token: {token}")
    if borrow_text.count("(free (listData sigs))") != 2 or borrow_text.count("(free sigs)") != 2:
        fail("borrow.talma list release statement count differs from 2/2")
    sort_start = borrow_text.index("(defn sortBorrowSigs")
    sort_end = borrow_text.index("(defn freeBorrowSigsGo")
    sort_text = borrow_text[sort_start:sort_end]
    if not (sort_text.index("sigArrToList") < sort_text.index("(free arr)")
            < sort_text.index("(free (listData sigs))") < sort_text.index("(free sigs)")):
        fail("borrow.talma sortBorrowSigs release ordering differs")
    free_start = borrow_text.index("(defn freeBorrowSigs ")
    free_end = borrow_text.index("(defn freeBorrowSigsGo")
    free_text = borrow_text[free_start:free_end]
    if not (free_text.index("freeBorrowSigsGo") < free_text.index("(free (listData sigs))")
            < free_text.index("(free sigs)")):
        fail("borrow.talma freeBorrowSigs release ordering differs")
    rc_text = read(root, "current/lib/cmp/rc.talma")
    for token in ("(defn captureRewriteDefns", "(let _ (freeBorrowSigs borrows)",
                  "(crwDefns oldDefns", "(program fns data newDefns)"):
        if token not in rc_text:
            fail(f"rc.talma missing release token: {token}")
    if rc_text.index("(crwDefns oldDefns") > rc_text.index("(let _ (freeBorrowSigs borrows)"):
        fail("rc.talma frees borrows before crwDefns")
    if rc_text.index("(let _ (freeBorrowSigs borrows)") > rc_text.index("(program fns data newDefns)"):
        fail("rc.talma frees borrows after program return")
    for rel in ("src/compiler.talma", "lib/cmp/borrow.talma", "lib/cmp/rc.talma"):
        text = read(root, "current/" + rel)
        for marker in FORBIDDEN_DROP_MARKERS:
            if marker in text:
                fail(f"current/{rel} carries forbidden candidate 3 drop marker: {marker}")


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
            "k1", "k18", "k19", "k20", "k21", "k22", "k23", "k24", "k25",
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
            "no target is marked met",
            "T-C3 is not met",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing historical token: {token}")
        for token in FINDINGS_K26_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k26 token: {token}")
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


def validate_report_text(text):
    lines = text.splitlines()
    if not lines or not lines[0].startswith("K26 RELEASE OK: "):
        fail("release report missing K26 RELEASE OK line")
    first = lines[0]
    required = (
        "output_sha256=3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
        "output_bytes=16491",
        "child_seed_size=1359822",
        "child_seed_sha256=eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed",
        "parent_listNew=193455/5749512",
        "parent_listGrow=7365/2074176",
        "child_listNew=193544/5742432",
        "child_listGrow=7364/2057792",
        "parent_borrowSigEntry=0/0",
        "parent_buildBorrowSigsZero=0/0",
        "parent_sortBorrowSigs=0/0",
        "child_borrowSigEntry=0/0",
        "child_buildBorrowSigsZero=0/0",
        "child_sortBorrowSigs=0/0",
        "release_blocks=4 release_bytes=26216",
        "parent_source_release=4/26216",
        "fault_removed_all=[listNew=193547/5752264 listGrow=7365/2074176 "
        "release_delta=4/26216 assertion=failed-as-expected]",
        "fault_removed_original=[listNew=193545/5742456 listGrow=7365/2074176 "
        "release_delta=2/16408 assertion=failed-as-expected]",
        "fault_removed_returned=[listNew=193546/5752240 listGrow=7364/2057792 "
        "release_delta=2/9808 assertion=failed-as-expected]",
        "fixed_per_cycle_release=4/536",
        "fixed_removed_all_delta=4/536",
        "fixed_removed_original_delta=2/280",
        "fixed_removed_returned_delta=2/256",
        "fixed_release_decomposition=listGrow=1/256 listNew=3/280 states=24+24 backing=256+232",
        "self_release_decomposition=listGrow=1/16384 listNew=3/9832 states=24+24 backing=16384+9784",
        "fault_per_cycle_malloc_equality=yes",
        "fault_double_free=[heap_failed=yes",
        "fault_before_read=[valgrind=",
        "OUTCOME T-C3=not met",
    )
    for token in required:
        if token not in first:
            fail(f"release report missing token: {token}")
    full_vg = (
        "valgrind_child_self=0/0",
        "valgrind_child_fixed_input=0/0",
        "valgrind_k14_parent=21/5",
        "valgrind_k14_child=0/0",
        "valgrind_reverted_k22=30811/52",
        "fault_before_read=[valgrind=2446/3 assertion=failed-as-expected]",
    )
    skip = "skip-reason-valgrind_not_installed"
    skip_vg = tuple(
        f"{name}={skip}"
        for name in ("valgrind_child_self", "valgrind_child_fixed_input",
                     "valgrind_k14_parent", "valgrind_k14_child",
                     "valgrind_reverted_k22")
    )
    if all(token in first for token in full_vg):
        vg_mode = "full"
    elif all(token in first for token in skip_vg):
        vg_mode = "skip"
        if "pins=preserved-by-named-skip" not in text:
            fail("release report skip lacks preserved pins marker")
    else:
        fail("release report Valgrind pins missing or mixed")
    for prefix, count in (("HEAP ", 4), ("ISOLATED ", 1),
                          ("MC parent ", 7), ("MC child ", 7),
                          ("MC fault_removed_all ", 7),
                          ("MC fault_removed_original ", 7),
                          ("MC fault_removed_returned ", 7),
                          ("FIXED ", 1), ("FAULT ", 5),
                          ("VALGRIND ", 1), ("INSTRUMENT_LIMITS ", 1)):
        if sum(1 for line in lines if line.startswith(prefix)) != count:
            fail(f"release report line {prefix.strip()} count is not {count}")
    mc = {}
    for line in lines:
        if line.startswith("MC "):
            parts = line.split()
            tag = parts[1]
            cycle = int(parts[2].split("=", 1)[1])
            fields = {}
            for item in parts[3:]:
                if "=" in item:
                    key, value = item.split("=", 1)
                    fields[key] = int(value) if re.fullmatch(r"-?[0-9]+", value) else value
            mc.setdefault(tag, {})[cycle] = fields
    expected_fixed = {
        "fault_removed_all": (4, 536),
        "fault_removed_original": (2, 280),
        "fault_removed_returned": (2, 256),
    }
    for tag in ("parent", "child", "fault_removed_all",
                "fault_removed_original", "fault_removed_returned"):
        if sorted(mc.get(tag, {})) != list(range(0, 7)):
            fail(f"release report MC {tag} cycles are missing")
    for tag, expected in expected_fixed.items():
        for cycle in range(0, 7):
            if mc[tag][cycle]["malloc"] != mc["child"][cycle]["malloc"]:
                fail(f"release report MC {tag} cycle {cycle} malloc differs from child")
            if cycle > 0:
                cb = mc["child"][cycle - 1]
                fb = mc[tag][cycle - 1]
                cf = mc["child"][cycle]
                ff = mc[tag][cycle]
                delta = (cf["free"] - cb["free"] - (ff["free"] - fb["free"]),
                         cf["freed_requested_bytes"] - cb["freed_requested_bytes"]
                         - (ff["freed_requested_bytes"] - fb["freed_requested_bytes"]))
                if delta != expected:
                    fail(f"release report MC {tag} cycle {cycle} release delta {delta} expected {expected}")
    if "delta_explained=listNew+listGrow" not in text:
        fail("release report isolated delta explanation missing")
    if "single_input_limitation=current_test_k14_select_probe_only" not in text:
        fail("release report single-input limitation missing")
    if "leak_check_trigger=later_charter_or_named_tool_requirement_for_leak_check_enabled_instrument" not in text:
        fail("release report leak-check trigger missing")
    if vg_mode == "skip":
        for line in lines:
            if line.startswith("VALGRIND ") and "status=skip reason=valgrind_not_installed" not in line:
                fail("release report VALGRIND skip line lacks named reason")
    else:
        for line in lines:
            if line.startswith("VALGRIND "):
                for token in ("0/0", "21/5", "30811/52", "2446/3", "0 errors from 0 contexts"):
                    if token not in line:
                        fail(f"VALGRIND line missing token: {token}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--validate-report", default=None)
    args = ap.parse_args()
    if args.validate_report:
        try:
            text = pathlib.Path(args.validate_report).read_text(encoding="utf-8")
        except OSError as exc:
            fail(f"cannot read report: {exc}")
        validate_report_text(text)
        print("K26 RELEASE POLICY OK: report_valid=yes release_blocks=4 "
              "release_bytes=26216 faults=5 outcome=not_met")
        return 0
    root = pathlib.Path(args.root).resolve()
    check_record(root)
    check_rotation_and_sources(root)
    check_findings(root)
    print(
        "K26 RELEASE POLICY OK: "
        f"sections={len(RECORD_SECTIONS)} tokens={len(RECORD_TOKENS)} "
        "candidate2_slice2=deferred candidate3=not_started "
        "allowlist=1 changed=borrow unchanged_cmp=16 "
        "k25_files=82 k25_pins=82 k26_files=84 current_files=90 retained_tiers=82 "
        "seed=1359982 release=4/26216 rows=79 closure=3 "
        "f049_f070=carried f079=resolved t_c3=not_met"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
