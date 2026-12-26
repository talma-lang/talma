#!/usr/bin/env python3
"""Static policy and report validator for the talma_k27 readAll tuple release under talma_k28.

Checks the k27 record, the one-file compiler-source allowlist against retained
tiers/talma_k26/, the retained k26 84-file copy and 84 pins, the current 86-file
list, the preserved F049/F070 carried rows with historical k1/k18..k27 evidence,
F079 resolved closure:3, rows=79, closure=3, no active T-C4 row, no positive
T-C3 met claim, no magic-number or process-exit registry/arena implementation,
no candidate 3 drop path, the loader release contract, and the remaining open
debt record. With --validate-report it validates a rendered k27_release.py
report. Reads only static files or one report.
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
RUNNER = "current/test/k27_release.py"
POLICY = "current/test/k27_release_policy.py"

SEED_SIZE = 1359982
SEED_SHA = "7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c"
K26_SEED_SIZE = 1359822
K26_SEED_SHA = "eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed"
K28_SEED_SIZE = 1364180
K28_SEED_SHA = "1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e"
K28_LOADER_SHA = "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a"
LOADER_SHA = "23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7"
K26_LOADER_SHA = "51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb"
BASE_SHA = "bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54"
BORROW_SHA = "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77"
RC_SHA = "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0"
COMPILER_SHA = "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c"
DRIVER_SHA = "0d7617479ef04061698ce47376c662f902bf61c84ee65828a850144951c92bd8"
K14_CLIF_A_SIZE = 1358584
K14_CLIF_A_SHA = "f64b5b742e90f93144fa2711b21f0d31ab41414d42b0ff7fecbbfa30704bab5e"
K26_FILE_COUNT = 84
K27_FILE_COUNT = 86
CURRENT_FILE_COUNT = 104
RETAINED_TIER_COUNT = 89
CMP_MODULES = 18
COMPILER_SOURCES = 19
CHANGED_SOURCES = {
    "lib/cmp/loader.talma": LOADER_SHA,
}

K26_PINS = {
    'BOTTLENECK_RESULTS.md': '89c905759889ee5ae598318a56404255c38ed57c83e9eb9e6f396a7ed478d032',
    'BUFFER_RELEASE_PROPOSAL.md': '0d6e358a6f1131944ec27c3f3e66c6fb053c6b520d5d7d82a293911ceedb79f1',
    'COMPILER_BENCHMARK.md': '09f9637dbb27f9029b2faf1e80aedf1bf4da0149fcfb2793e3498b22ee19e65e',
    'FREEZE_READINESS.md': '637e6d47addb4d5e868ed0d93085f7a3aee31f42705777fc1b55c266336af2ef',
    'INSTRUCTION_COST.md': '3cd84fa9fe7e09054431463c148bcc4a74db1e1a375eeaddca0240d7f4c01492',
    'INVALID_READ_TRIAGE.md': '9e733a462e4c2e6a7fe88c306d8d931edd1bd477f108b3b6ced096665d77c743',
    'LIVE_HEAP_CLASSIFICATION.md': '3fd7cfa51a2b2e04ec0e72c1b6d3ce35d1450b9833c863bea98af2c70a696643',
    'MULTI_COMPILE_BASELINE.md': '5ec1a5051fc3f4e5e0b0defc4fbed6816c8c1285d4e6d08ad1a5652288bc2462',
    'OWNERSHIP_RELEASE.md': 'b715c9c55c4c4b275cbe8b1ae62e0ef6e951847172188e25267883f13f93eea6',
    'PROPOSAL.md': 'cc52f42dcc7b009f6b978c86b818cb90e55e35180066281f72f6ee7204183ab1',
    'check-docs.sh': '68dc470e7737bbfbeb760bb2b7e69640eb7e2f592ba73796dbdbe0e37f26f4c2',
    'check-step.sh': '115c57072bb8b277d68461c1901fd5bd140269269b0a7ec5d7278f3ec4f53c27',
    'frozen.clif': 'eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed',
    'lib/cmp/base.talma': 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54',
    'lib/cmp/borrow.talma': '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77',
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
    'test/buffer_release_policy.py': '3e509da896916b65646911c1533ffb71e01ed35e98adb9b1e15f0aea9e82eb06',
    'test/change_policy.py': '24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4',
    'test/ci_policy.py': '98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd',
    'test/closure_policy.py': '567e2f6f65f15ad964b7670c2a9a25ce3142cd54e7379d1ff07e90020a7edafd',
    'test/compiler_benchmark_policy.py': '0f7c22f88f056c4ba10a7f435ba3c8c2a59fc9ca877b8b55896bec10bdce642e',
    'test/dir_walk_extended.py': '14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c',
    'test/docs_policy.py': '1b6c9792134264a8fcce282a94ab4b1a400ee0a37cf4c58e50694fa22dc4f934',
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
    'test/findings_policy.py': '90afed4cd006750fc6c78a9bf8410bd5ce40ffee63837587553e987d5606a260',
    'test/heap_attribution.py': '529d568ebe8096a778112e5e1f45536b976e60cc2d56ada3bd3b28333ca43233',
    'test/instruction_cost_policy.py': '29cf10e9f26d6dbcbffabf49ef79ba20fcc0975124815ebe8d6dcfcd090af6f7',
    'test/k10_dir_walk_probe.talma': '9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82',
    'test/k11_inline_probe.talma': '6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382',
    'test/k12_inline_probe.talma': 'cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542',
    'test/k13_byte_mask_probe.talma': '5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b',
    'test/k14_select_probe.talma': 'c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2',
    'test/k20_growth_ownership.talma': 'a236266eaefe1858c2be224ee4a4bc87cb069ff24a93063416084f5e04587b27',
    'test/k20_growth_policy.py': 'dbfff23a30c0392795e85aa56961869a5d4d9836a081b0be7e0a57c419be1bbe',
    'test/k20_growth_release.py': 'd2d818f26e01c3324a1f53cd42209c91a6b27872042503e8b50feb2466df9480',
    'test/k21_release.py': 'f596515af6c587d8d402dff3a8bec94e1fa97135caa15651031f24acc178f5fe',
    'test/k21_release_policy.py': '3ed8c2f79c6c4318fadaaddf788928bc5c5206f2e9b52b834357344187d6226f',
    'test/k22_valgrind_policy.py': '322abd9af0f102c45ccca51909b5e16772f4b536e24f920880624cfe8dfcfdb2',
    'test/k22_valgrind_triage.py': '22326b0302bd2af26aefdf5c8714010c37b71f6d11efc43fc27c2edc8058605d',
    'test/k23_heap_classification.py': 'fe7cc165bde55c79c3014ffb5cecb64e9cf9f41a1c0452e1956919d06a6c5066',
    'test/k24_release.py': 'f677cc2e71af90e801e32d8e96aa4894e7defea9988c6662515b8941cd9c731f',
    'test/k24_release_policy.py': '96abd66551b1a769487d14fbb387624957661f3ff3811b94de889d60bdd189bc',
    'test/k25_release.py': '0c56cfcac3d84aed444f4dc22a3e51e125241ccb5eccaa4d8711ee0ed692e5af',
    'test/k25_release_policy.py': 'fc653c82ffbdc79fe8145878a95fce30f93b16292e502b28ca5aa717d4a5c5c4',
    'test/k26_release.py': 'bf1d0d4ff9b48890f40b21759211696eea7caed5746b7137ba95d0f3144fa221',
    'test/k26_release_policy.py': 'f9731af9a507de144666c55e2306e0c93c0acdc98dc27381345cd1fd8855ac2d',
    'test/k8_compiler_probe.talma': 'c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109',
    'test/k9_compiler_probe.talma': '175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0',
    'test/license_policy.py': '517f3d774af041cfa44dab06c1afb019e634e45f7147f58678a219a2a38e4ec2',
    'test/milestone_policy.py': '39fb08fabc556d72b2a3a1965e54bbc96e4857c581543f538f027f2597613178',
    'test/multi_compile.py': '7b602d00955b113ad7f195a73028c1ecc53b83d5e5541bbabda49117614009d2',
    'test/multi_compile_driver.talma': '0d7617479ef04061698ce47376c662f902bf61c84ee65828a850144951c92bd8',
    'test/multi_compile_mark.c': '865de7a286208693f4357158f1bc9b8b7564edcf8ab36aaf1cf65ab762358f5f',
    'test/multi_compile_policy.py': '38a7d4718554e1b136498b8b96b5a613662b273860e213145b651c3425f1f013',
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

RECORD_TITLE = "# talma_k27 readAll result-tuple release"
RECORD_SECTIONS = (
    "## k27 scope and rotation",
    "## k27 readAll tuple ownership and escape contract",
    "## k27 fixed-point protocols",
    "## k27 release evidence and fault isolation",
    "## k27 valgrind, leak-check trigger, and instrument limits",
    "## k27 compiler benchmark",
    "## k27 outcome, findings, and falsifier",
)
RECORD_TOKENS = (
    "talma_k27",
    "tiers/talma_k26/",
    "copy identity 84/84",
    "84 pinned sha256 rows",
    "80 retained tiers",
    "86 files",
    "1 changed compiler-source file",
    "18 `current/lib/cmp/*.talma` modules",
    "17 `current/lib/cmp/*.talma` modules",
    "19 compiler source files",
    "current/lib/cmp/loader.talma",
    LOADER_SHA,
    "current/lib/cmp/base.talma",
    BASE_SHA,
    "current/lib/cmp/borrow.talma",
    BORROW_SHA,
    "current/lib/cmp/rc.talma",
    RC_SHA,
    "current/src/compiler.talma",
    COMPILER_SHA,
    "current/test/k27_release.py",
    "current/test/k27_release_policy.py",
    "K27 RELEASE OK",
    "K27 RELEASE POLICY OK",
    "current/OWNERSHIP_RELEASE.md",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/MULTI_COMPILE_BASELINE.md",
    "current/COMPILER_BENCHMARK.md",
    "1359982",
    SEED_SHA,
    "1359822",
    K26_SEED_SHA,
    "1358584",
    K14_CLIF_A_SHA,
    "base.talma:278-281",
    "base.talma:284-296",
    "mlTryReadZ",
    "mlLoadProgram",
    "(readAll fd)",
    "(readAll 0)",
    "caller-owns-return",
    "no escaping pointer",
    "no duplicate pointer",
    "no process-exit registry or arena",
    "2485215",
    "11718",
    "2473497",
    "89426544",
    "7798112",
    "81628432",
    "2486446",
    "11738",
    "2474708",
    "89470584",
    "7798448",
    "81672136",
    "2485215",
    "11737",
    "2473478",
    "7798416",
    "81628128",
    "2486446",
    "11719",
    "2474727",
    "7798144",
    "81672440",
    "readAllGo",
    "D$$cmp_2fbase$$readAllGo",
    "19/304",
    "0/0",
    "1/16",
    "280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985",
    "15441",
    "0 blocks / 0 bytes",
    "source_output_released",
    "21 errors from 5 contexts",
    "30811 errors from 52 contexts",
    "38/4",
    "19/2",
    "0 errors from 0 contexts",
    "leak-check trigger",
    "--leak-check=no",
    "benchmark host-row follow-up",
    "no finding row change",
    "raw_buf_list",
    "loader_records",
    "stale element pointers",
    "`raw_buf_list` process-lifetime owner contract",
    "single-input limitation",
    "current/test/k14_select_probe.talma",
    "fault_per_cycle_malloc_equality=yes",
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
    "0.189790",
    "0.171655",
    "-9.56%",
    "+21241.82%",
    "self-compile free",
)
LIVE_TOKENS = (
    "talma_k27",
    "tiers/talma_k26/",
    "copy identity 84/84",
    "84 pinned sha256 rows",
    "80 retained tiers",
    "86 files",
    LOADER_SHA,
    BASE_SHA,
    BORROW_SHA,
    RC_SHA,
    COMPILER_SHA,
    "1359982",
    SEED_SHA,
    "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
    "2486446", "11738", "2474708", "89470584", "7798448", "81672136",
    "11737", "2473478", "7798416", "81628128",
    "11719", "2474727", "7798144", "81672440",
    "readAllGo", "19/304", "0/0",
    "source_output_released", "0 blocks / 0 bytes",
    "raw_buf_list", "loader_records", "stale element pointers",
    "`raw_buf_list` process-lifetime owner contract",
    "candidate 2 slice 2", "explicitly deferred",
    "candidate 3 root-drop implementation has not started",
    "OUTCOME T-C3=not met",
)
MULTI_TOKENS = (
    "talma_k27",
    "tiers/talma_k26/",
    "copy identity 84/84",
    "84 pinned sha256 rows",
    "80 retained tiers",
    "86 files",
    "current/test/k27_release.py",
    "K27 RELEASE OK",
    "1359982",
    SEED_SHA,
    LOADER_SHA,
    BASE_SHA,
    BORROW_SHA,
    RC_SHA,
    COMPILER_SHA,
    "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
    "2486446", "11738", "2474708", "89470584", "7798448", "81672136",
    "1/16", "0/0",
    "stdin", "280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985", "15441",
    "fault_per_cycle_malloc_equality=yes",
    "single-input limitation",
    "current/test/k14_select_probe.talma",
    "0 errors from 0 contexts",
    "OUTCOME T-C3=not met",
    "no target is marked met",
    "candidate 2 slice 2",
    "candidate 3 root-drop implementation has not started",
)
FINDINGS_K27_TOKENS = (
    "talma_k27",
    "current/OWNERSHIP_RELEASE.md",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/test/k27_release.py",
    "current/test/k27_release_policy.py",
    "2486446", "11738", "2474708", "89470584", "7798448", "81672136",
    "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
    "19/304", "0/0", "1/16",
    "0 blocks / 0 bytes",
    "1359982", "86 files", "80 retained tiers", "1 changed compiler-source file",
    "current/lib/cmp/loader.talma", LOADER_SHA,
    "candidate 2 slice 2", "explicitly deferred",
    "candidate 3 root-drop implementation has not started",
    "no target is marked met", "T-C3 is not met",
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
    print(f"K27 RELEASE POLICY FAIL: {message}")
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


def k27_body(record):
    start = record.find(RECORD_TITLE + "\n")
    if start == -1:
        fail("k27 release record heading missing")
    if record.count(RECORD_TITLE) != 1:
        fail("k27 release record heading count is not 1")
    return record[start:]


def check_record(root):
    record = read(root, RECORD)
    body = k27_body(record)
    for section in RECORD_SECTIONS:
        if body.count(section + "\n") != 1:
            fail(f"k27 release record section {section} count is not 1")
    order = [body.index(section + "\n") for section in RECORD_SECTIONS]
    if order != sorted(order):
        fail("k27 release record sections are not in order")
    require_tokens("k27 release record", body, RECORD_TOKENS)
    if MET_CLAIM_PATTERN.search(body):
        fail("k27 release record carries a positive T-C3 met claim")
    for field in ("Rationale:", "Owner:", "Trigger:",
                  "Remaining-debt note:", "Candidate 2 status:",
                  "Candidate 3 status:"):
        if field not in body:
            fail(f"deferral field missing: {field}")
    if "3600000" in body or re.search(r"\b1000\b", body) or "t_c3_live_window" in body:
        fail("k27 release record carries T-C3 magic-number wording")
    if "process-exit registry" in body and "no process-exit registry" not in body:
        fail("k27 release record carries affirmative process-exit registry wording")
    if "arena" in body and "no process-exit registry or arena" not in body:
        fail("k27 release record carries affirmative arena wording")
    for marker in FORBIDDEN_DROP_MARKERS:
        if marker in body:
            fail(f"k27 release record carries forbidden candidate 3 drop marker: {marker}")
    if "/tmp/" in body:
        fail("k27 release record carries a /tmp/ path")
    live = read(root, LIVE)
    if live.count("## talma_k27 readAll tuple release\n") != 1:
        fail("k27 live-heap release heading count is not 1")
    live_sec = live[live.find("## talma_k27 readAll tuple release"):]
    require_tokens("k27 live-heap release section", live_sec, LIVE_TOKENS)
    multi = read(root, MULTI)
    if multi.count("## talma_k27 readAll tuple release multi-compile baseline\n") != 1:
        fail("k27 multi-compile heading count is not 1")
    multi_sec = multi[multi.find("## talma_k27 readAll tuple release multi-compile baseline"):]
    require_tokens("k27 multi-compile section", multi_sec, MULTI_TOKENS)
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
    for needed in ("test/k27_release.py", "test/k27_release_policy.py",
                   "test/k28_release.py", "test/k28_release_policy.py",
                   "OWNERSHIP_RELEASE.md", "LIVE_HEAP_CLASSIFICATION.md"):
        if needed not in current_files:
            fail(f"missing k27 file: current/{needed}")
    tiers = root / "tiers"
    tier_dirs = sorted(p for p in tiers.iterdir() if p.is_dir())
    if len(tier_dirs) != RETAINED_TIER_COUNT:
        fail(f"retained tier count is {len(tier_dirs)} expected {RETAINED_TIER_COUNT}")
    k26 = tiers / "talma_k26"
    if not k26.is_dir():
        fail("missing retained tiers/talma_k26/")
    k26_files = sorted(p.relative_to(k26).as_posix()
                       for p in k26.rglob("*") if p.is_file())
    if len(k26_files) != K26_FILE_COUNT:
        fail(f"tiers/talma_k26 file count is {len(k26_files)} expected {K26_FILE_COUNT}")
    if set(k26_files) != set(K26_PINS):
        fail("tiers/talma_k26 exact file list differs from 84 pin rows")
    if len(K26_PINS) != K26_FILE_COUNT:
        fail(f"k26 pin row count is {len(K26_PINS)} expected {K26_FILE_COUNT}")
    for rel, want in K26_PINS.items():
        got = hashlib.sha256((k26 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"k26 pin drift: tiers/talma_k26/{rel} hash {got} expected {want}")
    k26_seed = (k26 / "frozen.clif").read_bytes()
    if len(k26_seed) != K26_SEED_SIZE or hashlib.sha256(k26_seed).hexdigest() != K26_SEED_SHA:
        fail("retained k26 seed identity differs")
    if not (k26 / "check-step.sh").stat().st_mode & 0o111:
        fail("retained k26 check-step.sh not executable")
    if not (k26 / "check-docs.sh").stat().st_mode & 0o111:
        fail("retained k26 check-docs.sh not executable")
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
    if len(k27_seed) != SEED_SIZE or hashlib.sha256(k27_seed).hexdigest() != SEED_SHA:
        fail("retained k27 seed identity differs from recorded k27 seed")
    if not (k27 / "check-step.sh").stat().st_mode & 0o111:
        fail("retained k27 check-step.sh not executable")
    if not (k27 / "check-docs.sh").stat().st_mode & 0o111:
        fail("retained k27 check-docs.sh not executable")
    cur_seed = (current / "frozen.clif").read_bytes()
    if len(cur_seed) != K28_SEED_SIZE or hashlib.sha256(cur_seed).hexdigest() != K28_SEED_SHA:
        fail("current/frozen.clif size or sha256 differs from k28 seed")
    if cur_seed == k27_seed:
        fail("current/frozen.clif unchanged from retained k27 seed")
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
        cur = k27 / rel
        old = k26 / rel
        if not old.is_file():
            fail(f"retained k26 missing compiler source: {rel}")
        if cur.read_bytes() != old.read_bytes():
            changed[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if changed != CHANGED_SOURCES:
        fail(f"k27 compiler source allowlist changed files: {sorted(changed)}")
    for rel, want in CHANGED_SOURCES.items():
        got = hashlib.sha256((k27 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"tiers/talma_k27/{rel} sha256 is {got} expected {want}")
    current_changed = {}
    for rel in expected_sources:
        cur = current / rel
        old = k27 / rel
        if cur.read_bytes() != old.read_bytes():
            current_changed[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if current_changed != {"lib/cmp/loader.talma": K28_LOADER_SHA}:
        fail(f"k27 compiler source allowlist changed files: {sorted(current_changed)}")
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
    for token in ("(extern \"free\"", "(readAll fd)", "(readAll 0)",
                  "(let pair (readAll fd)", "(let pair (readAll 0)",
                  "(getField pair 0)", "(getField pair 1)",
                  "caller-owned raw 2-tuple", "(free pair)"):
        if token not in loader_text:
            fail(f"loader.talma missing release token: {token}")
    if loader_text.count("(readAll fd)") != 1 or loader_text.count("(readAll 0)") != 1:
        fail("loader.talma readAll call-site count differs from 1/1")
    if loader_text.count("(free pair)") != 2:
        fail("loader.talma free pair statement count differs from 2")
    if loader_text.count("caller-owned raw 2-tuple") != 16:
        fail("loader.talma caller-owns contract comment count differs from 16")
    file_start = loader_text.index("(defn mlTryReadZ")
    file_end = loader_text.find("(defn mlMissingDetail", file_start)
    file_text = loader_text[file_start:file_end]
    if not (file_text.index("(getField pair 0)")
            < file_text.index("(getField pair 1)")
            < file_text.index("(free pair)")
            < file_text.index("(close fd)")
            < file_text.index("(tuple 1 len src)")):
        fail("loader.talma mlTryReadZ release ordering differs")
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
            "k1", "k18", "k19", "k20", "k21", "k22", "k23", "k24", "k25", "k26",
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
            "no target is marked met",
            "T-C3 is not met",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing historical token: {token}")
        for token in FINDINGS_K27_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k27 token: {token}")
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
    if not lines or not lines[0].startswith("K27 RELEASE OK: "):
        fail("release report missing K27 RELEASE OK line")
    first = lines[0]
    required = (
        "output_sha256=3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
        "output_bytes=16491",
        "child_seed_size=1359982",
        "child_seed_sha256=7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c",
        "parent_readAllGo=19/304",
        "child_readAllGo=0/0",
        "release_blocks=19 release_bytes=304",
        "parent_source_release=19/304",
        "fault_removed_all=[readAllGo=19/304 release_delta=19/304 assertion=failed-as-expected]",
        "fault_removed_file=[readAllGo=19/304 release_delta=19/304 assertion=failed-as-expected]",
        "fault_removed_stdin=[readAllGo=0/0 release_delta=0/0 assertion=failed-as-expected]",
        "fixed_per_cycle_release=1/16",
        "fixed_removed_all_delta=1/16",
        "fixed_removed_file_delta=1/16",
        "fixed_removed_stdin_delta=0/0",
        "stdin_good_readAllGo=0/0",
        "stdin_removed_all_readAllGo=1/16",
        "stdin_removed_file_readAllGo=0/0",
        "stdin_removed_stdin_readAllGo=1/16",
        "stdin_release_delta=1/16",
        "stdin_removed_all_delta=1/16",
        "stdin_removed_file_delta=0/0",
        "stdin_good_fault_output_equal=yes",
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
        "valgrind_child_stdin=0/0",
        "valgrind_k14_parent=21/5",
        "valgrind_reverted_k22=30811/52",
        "fault_before_read=[valgrind=38/4 assertion=failed-as-expected]",
    )
    skip = "skip-reason-valgrind_not_installed"
    skip_vg = tuple(
        f"{name}={skip}"
        for name in ("valgrind_child_self", "valgrind_child_fixed_input",
                     "valgrind_child_stdin", "valgrind_k14_parent",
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
                          ("MC fault_removed_file ", 7),
                          ("MC fault_removed_stdin ", 7),
                          ("FIXED ", 1), ("FAULT ", 5), ("STDIN ", 4),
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
        "fault_removed_all": (1, 16),
        "fault_removed_file": (1, 16),
        "fault_removed_stdin": (0, 0),
    }
    for tag in ("parent", "child", "fault_removed_all",
                "fault_removed_file", "fault_removed_stdin"):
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
    if "delta_explained=readAllGo" not in text:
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
                for token in ("0/0", "21/5", "30811/52", "38/4",
                              "0 errors from 0 contexts"):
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
        print("K27 RELEASE POLICY OK: report_valid=yes release_blocks=19 "
              "release_bytes=304 faults=5 stdin_delta=1/16 outcome=not_met")
        return 0
    root = pathlib.Path(args.root).resolve()
    check_record(root)
    check_rotation_and_sources(root)
    check_findings(root)
    print(
        "K27 RELEASE POLICY OK: "
        f"sections={len(RECORD_SECTIONS)} tokens={len(RECORD_TOKENS)} "
        "candidate2_slice2=deferred candidate3=not_started "
        "allowlist=1 changed=loader unchanged_cmp=17 "
        "k26_files=84 k26_pins=84 k27_files=86 current_files=90 retained_tiers=82 "
        "seed=1360245 release=19/304 rows=79 closure=3 "
        "f049_f070=carried f079=resolved t_c3=not_met"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
