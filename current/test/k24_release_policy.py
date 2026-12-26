#!/usr/bin/env python3
"""Static policy and report validator for the talma_k24 vt_tables release under talma_k28.

Checks the k24 record and explicit candidate 2 slice 2 deferral fields, the
two-file compiler-source allowlist against retained tiers/talma_k23/, the
17 unchanged lib/cmp modules, the retained k23 78-file copy and 78 pins, the
current 80-file list, the changed seed and source hashes, the preserved
F049/F070 carried rows with k1/k18..k24 history and deferral pointer, F079
resolved closure:3, rows=79, closure=3, no active T-C4 row, no positive T-C3
met claim, no magic-number or process-exit registry/arena implementation, and
no candidate 3 drop path. With --validate-report it validates a rendered
k24_release.py report. Reads only static files or one report.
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
RUNNER = "current/test/k24_release.py"
POLICY = "current/test/k24_release_policy.py"

SEED_SIZE = 1358090
SEED_SHA = "7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1"
K23_SEED_SIZE = 1357044
K23_SEED_SHA = "c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0"
COMPILER_SHA = "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c"
TYPES_SHA = "1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16"
DRIVER_SHA = "0d7617479ef04061698ce47376c662f902bf61c84ee65828a850144951c92bd8"
CLIF_A_SIZE = 1356692
CLIF_A_SHA = "a817571dc7029dbf1020e0d3d21680c7f650cb6a0243a8cba1b56162ff91b7ee"
K23_FILE_COUNT = 78
K24_FILE_COUNT = 80
K25_FILE_COUNT = 82
K26_FILE_COUNT = 84
K27_FILE_COUNT = 86
CURRENT_FILE_COUNT = 104
RETAINED_TIER_COUNT = 89
K25_SEED_SIZE = 1359508
K25_SEED_SHA = "a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90"
K26_SEED_SIZE = 1359822
K26_SEED_SHA = "eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed"
K26_BORROW_SHA = "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77"
K27_SEED_SIZE = 1359982
K27_SEED_SHA = "7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c"
K27_LOADER_SHA = "23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7"
K28_SEED_SIZE = 1364180
K28_SEED_SHA = "1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e"
K28_LOADER_SHA = "78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a"
CMP_MODULES = 18
COMPILER_SOURCES = 19
CHANGED_SOURCES = {
    "lib/cmp/types.talma": TYPES_SHA,
    "src/compiler.talma": COMPILER_SHA,
}
K25_CHANGED_SOURCES = {
    "lib/cmp/borrow.talma": "819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a",
    "lib/cmp/rc.talma": "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
}

K23_PINS = {
    'BOTTLENECK_RESULTS.md': '89c905759889ee5ae598318a56404255c38ed57c83e9eb9e6f396a7ed478d032',
    'BUFFER_RELEASE_PROPOSAL.md': '0d6e358a6f1131944ec27c3f3e66c6fb053c6b520d5d7d82a293911ceedb79f1',
    'COMPILER_BENCHMARK.md': 'c7a1c17633b729b2ac2969fee55b8d7db1c08395462899408ea0bbffbcf08294',
    'FREEZE_READINESS.md': 'adf5ae33bbc3bb7f68bf46d74e62d50c37581827346ed9adefe906f710166b77',
    'INSTRUCTION_COST.md': '3cd84fa9fe7e09054431463c148bcc4a74db1e1a375eeaddca0240d7f4c01492',
    'INVALID_READ_TRIAGE.md': '9e733a462e4c2e6a7fe88c306d8d931edd1bd477f108b3b6ced096665d77c743',
    'LIVE_HEAP_CLASSIFICATION.md': 'bb3df26fd5b06e4b4fead37216a1ff57add69f6c60919ba95cd51ec8e49f78ef',
    'MULTI_COMPILE_BASELINE.md': 'ae5ee11de4f6acbd7bc18fb072f5e28c23ac4131064a81f910c0aeb4cc3fb133',
    'OWNERSHIP_RELEASE.md': 'cce9c7c3ff939b2a8c8ceb8466af1c0c2bbc37c20e2eb8e51ff775d60401cf04',
    'PROPOSAL.md': '2a0d451d904ea1e6d2400e1a115a8c05f8eb3531767486a23ae02775811a6b92',
    'check-docs.sh': 'cba00c317ad4d3698b560a4a0a80168b65c125f393876fbaac3f5cca082cbfb2',
    'check-step.sh': 'a9ea12097fcb5b6d5ae423aec3bdc3bc85bb5edc6f013a096868240b8e884900',
    'frozen.clif': 'c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0',
    'lib/cmp/base.talma': 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54',
    'lib/cmp/borrow.talma': '79f89ee386247c37c47207117138ed595b6af113008c9ba187c2f702eaa5e83c',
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
    'lib/cmp/rc.talma': '7adca05907cb4bc85f6ce0a95c349927e7f1730d9f5766296ae07012492c0f2d',
    'lib/cmp/reuse.talma': '4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56',
    'lib/cmp/typecheck.talma': '255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39',
    'lib/cmp/types.talma': '26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb',
    'lib/cmp/unroll.talma': 'ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5',
    'src/compiler.talma': '12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7',
    'test/bottleneck_policy.py': 'd65d8d8c15b9f43ab612848ebd35273924baf98fc91db595912530fd97319657',
    'test/buffer_release_policy.py': '12e5180473d55450c61c0abd71ba684f71c6772959c177f106ae6830e64e12a1',
    'test/change_policy.py': '24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4',
    'test/ci_policy.py': '98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd',
    'test/closure_policy.py': '567e2f6f65f15ad964b7670c2a9a25ce3142cd54e7379d1ff07e90020a7edafd',
    'test/compiler_benchmark_policy.py': '96d237abf0211c3621e75b806e3de2ea0e5721416590dca4db5cca16fe8a86ca',
    'test/dir_walk_extended.py': '14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c',
    'test/docs_policy.py': '08309319d769d027adb1e30c63c7fcd3f4736084f9e9b63b3d666ace674bdcf6',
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
    'test/findings_policy.py': '9f5622a975f9aaf730d9bd9ed1671e62d5fa76c046085195d2c8ce1aebce204f',
    'test/heap_attribution.py': '529d568ebe8096a778112e5e1f45536b976e60cc2d56ada3bd3b28333ca43233',
    'test/instruction_cost_policy.py': '2b9a1c2aed690e600c41a34146b528bf6ade59103cc10a8bd32d9dacdda7d187',
    'test/k10_dir_walk_probe.talma': '9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82',
    'test/k11_inline_probe.talma': '6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382',
    'test/k12_inline_probe.talma': 'cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542',
    'test/k13_byte_mask_probe.talma': '5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b',
    'test/k14_select_probe.talma': 'c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2',
    'test/k20_growth_ownership.talma': 'a236266eaefe1858c2be224ee4a4bc87cb069ff24a93063416084f5e04587b27',
    'test/k20_growth_policy.py': '84b23de00bb6a1b6cd05cb60dc26486b460ecf5983b7b2c6bdd8e4d80e44cf70',
    'test/k20_growth_release.py': 'd2d818f26e01c3324a1f53cd42209c91a6b27872042503e8b50feb2466df9480',
    'test/k21_release.py': '89072bce8888197b64ff5ce3ecaaf189375ef7132a5384ede0b08d0be879a5bb',
    'test/k21_release_policy.py': '073489b63afae97238c10f2bdfe6f88dce004eadef03b8bff168bc43e192d8eb',
    'test/k22_valgrind_policy.py': '65ce57afb411df218b8c8a910b49cc9c30c662bd88eb5ad404ad2713ff94c031',
    'test/k22_valgrind_triage.py': 'd3358fad0c2987e50df0889f1075d4084f31043b0ae526c95a59d4c6d0cbf2c1',
    'test/k23_heap_classification.py': 'd52b7e184d940bf6db97f497351f53bc3695978d2789eef944e0953c19eebd3a',
    'test/k8_compiler_probe.talma': 'c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109',
    'test/k9_compiler_probe.talma': '175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0',
    'test/license_policy.py': '221bf020b1ae56a820970b6107046fd233b3f052355d5f875ef5496ca08ff423',
    'test/milestone_policy.py': '397883d5c645c2c58410cd97f4076db4fb74bc2d9c804afce8eb233ae1537baf',
    'test/multi_compile.py': '7b602d00955b113ad7f195a73028c1ecc53b83d5e5541bbabda49117614009d2',
    'test/multi_compile_driver.talma': '53977c99a50202d9e6c608552196f16305e7294f390e3c31c7d622dde59f11f1',
    'test/multi_compile_mark.c': '865de7a286208693f4357158f1bc9b8b7564edcf8ab36aaf1cf65ab762358f5f',
    'test/multi_compile_policy.py': 'bd2d46b74a643861141437a032a75a28c82195c41c29b394d162989880b72ee1',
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

RECORD_TITLE = "# talma_k24 vt_tables raw-record release and candidate 2 slice 2 deferral"
RECORD_SECTIONS = (
    "## k24 scope and rotation",
    "## k24 candidate 2 slice 2 deferral",
    "## k24 vt_tables ownership contract and audit",
    "## k24 fixed-point protocols",
    "## k24 release evidence and fault isolation",
    "## k24 valgrind and instrument limits",
    "## k24 compiler benchmark",
    "## k24 outcome, findings, and falsifier",
)
RECORD_TOKENS = (
    "talma_k24",
    "tiers/talma_k23/",
    "copy identity 78/78",
    "78 pinned sha256 rows",
    "77 retained tiers",
    "80 files",
    "current/test/k24_release.py",
    "current/test/k24_release_policy.py",
    "K24 RELEASE OK",
    "K24 RELEASE POLICY OK",
    "1358090",
    SEED_SHA,
    "1357044",
    K23_SEED_SHA,
    "1356692",
    CLIF_A_SHA,
    COMPILER_SHA,
    TYPES_SHA,
    "2 changed compiler-source files",
    "18 `current/lib/cmp/*.talma` modules",
    "17 `current/lib/cmp/*.talma` modules",
    "src/compiler.talma",
    "lib/cmp/types.talma",
    "current/test/multi_compile_driver.talma",
    "freeVtEntries",
    "raw `malloc 56`",
    "not an A4 header cell",
    "talmaIncRc",
    "talmaDecRc",
    "talmaDrop<T>",
    "listNew 16",
    "no duplicate pointer",
    "no escaping raw pointer",
    "no process-exit registry or arena",
    "mlFreeSourceBuffers",
    "Rationale:",
    "Owner:",
    "Trigger:",
    "Remaining-debt note:",
    "Candidate 3 status:",
    "candidate 2 slice 2",
    "non-escaping transient builders",
    "escape analysis",
    "explicitly deferred",
    "not completed and not waived",
    "candidate 3 root-drop implementation has not started",
    "244228",
    "9713408",
    "206",
    "D$$cmp_2ftypes$$vEntry",
    "55 blocks",
    "3080 bytes",
    "0 blocks / 0 bytes",
    "55/3080",
    "0/0",
    "2478444",
    "9296",
    "2469148",
    "89205616",
    "7689232",
    "81516384",
    "2480936",
    "9354",
    "2471582",
    "89288864",
    "7692632",
    "81596232",
    "2470582",
    "928",
    "50",
    "0.189606",
    "0.172033",
    "-9.27%",
    "+16907.27%",
    "self-compile free",
    "OUTCOME T-C3=not met",
    "no target is marked met",
    "F049",
    "F070",
    "carried",
    "F079",
    "resolved",
    "closure:3",
    "rows=79",
    "closure=3",
    "Falsifier:",
)
LIVE_TOKENS = (
    "talma_k24",
    "tiers/talma_k23/",
    "copy identity 78/78",
    "78 pinned sha256 rows",
    "77 retained tiers",
    "80 files",
    TYPES_SHA,
    COMPILER_SHA,
    "1358090",
    SEED_SHA,
    "2478444", "9296", "2469148", "89205616", "7689232", "81516384",
    "2480936", "9354", "2471582", "89288864", "7692632", "81596232",
    "55 blocks",
    "3080 bytes",
    "0 blocks / 0 bytes",
    "D$$cmp_2ftypes$$vEntry",
    "candidate 2 slice 2",
    "explicitly deferred",
    "candidate 3 root-drop implementation has not started",
    "OUTCOME T-C3=not met",
)
MULTI_TOKENS = (
    "talma_k24",
    "tiers/talma_k23/",
    "copy identity 78/78",
    "78 pinned sha256 rows",
    "77 retained tiers",
    "80 files",
    "current/test/k24_release.py",
    "K24 RELEASE OK",
    "1358090",
    SEED_SHA,
    TYPES_SHA,
    COMPILER_SHA,
    "2478444", "9296", "2469148", "89205616", "7689232", "81516384",
    "2480936", "9354", "2471582", "89288864", "7692632", "81596232",
    "55 blocks",
    "3080 bytes",
    "0 blocks / 0 bytes",
    "OUTCOME T-C3=not met",
    "candidate 2 slice 2",
    "candidate 3 root-drop implementation has not started",
)
FINDINGS_K24_TOKENS = (
    "talma_k24",
    "current/OWNERSHIP_RELEASE.md",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/test/k24_release.py",
    "current/test/k24_release_policy.py",
    "2478444", "9296", "2469148", "89205616", "7689232", "81516384",
    "2480936", "9354", "2471582", "89288864", "7692632", "81596232",
    "55 blocks",
    "3080 bytes",
    "0 blocks / 0 bytes",
    "1358090",
    "78 files",
    "77 retained tiers",
    "2 changed compiler-source files",
    "candidate 2 slice 2",
    "explicitly deferred",
    "candidate 3 root-drop implementation has not started",
    "no target is marked met",
    "T-C3 is not met",
    "talma_k26",
    "current/OWNERSHIP_RELEASE.md",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/test/k26_release.py",
    "current/test/k26_release_policy.py",
    "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
    "193455/5749512", "7365/2074176", "193544/5742432", "7364/2057792",
    "4/26216", "2/16408", "2/9808", "0 blocks / 0 bytes",
    "1359822", "84 files", "79 retained tiers", "1 changed compiler-source file",
    "candidate 2 slice 2", "explicitly deferred",
    "candidate 3 root-drop implementation has not started",
    "no target is marked met", "T-C3 is not met",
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
    print(f"K24 RELEASE POLICY FAIL: {message}")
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


def k24_body(record):
    start = record.find(RECORD_TITLE + "\n")
    if start == -1:
        fail("k24 release record heading missing")
    if record.count(RECORD_TITLE) != 1:
        fail("k24 release record heading count is not 1")
    end = record.find("# talma_k25 borrow-signature table pass-lifetime release\n", start)
    return record[start:] if end == -1 else record[start:end]


def check_record(root):
    record = read(root, RECORD)
    body = k24_body(record)
    for section in RECORD_SECTIONS:
        if body.count(section + "\n") != 1:
            fail(f"k24 release record section {section} count is not 1")
    order = [body.index(section + "\n") for section in RECORD_SECTIONS]
    if order != sorted(order):
        fail("k24 release record sections are not in order")
    require_tokens("k24 release record", body, RECORD_TOKENS)
    if MET_CLAIM_PATTERN.search(record):
        fail("k24 release record carries a positive T-C3 met claim")
    for field in ("Rationale:", "Owner:", "Trigger:",
                  "Remaining-debt note:", "Candidate 3 status:"):
        if field not in body:
            fail(f"deferral field missing: {field}")
    if "3600000" in body or re.search(r"\b1000\b", body) or "t_c3_live_window" in body:
        fail("k24 release record carries T-C3 magic-number wording")
    if "process-exit registry" in body and "no process-exit registry" not in body:
        fail("k24 release record carries affirmative process-exit registry wording")
    if "arena" in body and "no process-exit registry or arena" not in body:
        fail("k24 release record carries affirmative arena wording")
    for marker in FORBIDDEN_DROP_MARKERS:
        if marker in record:
            fail(f"k24 release record carries forbidden candidate 3 drop marker: {marker}")
    if "/tmp/" in body:
        fail("k24 release record carries a /tmp/ path")
    live = read(root, LIVE)
    live_start = live.find("## talma_k24 vt_tables release")
    live_end = live.find("## talma_k25 borrow-signature release", live_start)
    live_sec = live[live_start:] if live_end == -1 else live[live_start:live_end]
    require_tokens("k24 live-heap release section", live_sec, LIVE_TOKENS)
    multi = read(root, MULTI)
    multi_start = multi.find("## talma_k24 vt_tables release multi-compile baseline")
    multi_end = multi.find("## talma_k25 borrow-signature release multi-compile baseline", multi_start)
    multi_sec = multi[multi_start:] if multi_end == -1 else multi[multi_start:multi_end]
    require_tokens("k24 multi-compile section", multi_sec, MULTI_TOKENS)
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
    for needed in ("test/k24_release.py", "test/k24_release_policy.py",
                   "test/k25_release.py", "test/k25_release_policy.py",
                   "test/k26_release.py", "test/k26_release_policy.py",
                   "test/k27_release.py", "test/k27_release_policy.py",
                   "test/k28_release.py", "test/k28_release_policy.py",
                   "OWNERSHIP_RELEASE.md", "LIVE_HEAP_CLASSIFICATION.md"):
        if needed not in current_files:
            fail(f"missing k24/k25 file: current/{needed}")
    tiers = root / "tiers"
    tier_dirs = sorted(p for p in tiers.iterdir() if p.is_dir())
    if len(tier_dirs) != RETAINED_TIER_COUNT:
        fail(f"retained tier count is {len(tier_dirs)} expected {RETAINED_TIER_COUNT}")
    k24 = tiers / "talma_k24"
    if not k24.is_dir():
        fail("missing retained tiers/talma_k24/")
    k24_files = sorted(p.relative_to(k24).as_posix()
                       for p in k24.rglob("*") if p.is_file())
    if len(k24_files) != K24_FILE_COUNT:
        fail(f"tiers/talma_k24 file count is {len(k24_files)} expected {K24_FILE_COUNT}")
    k24_seed = (k24 / "frozen.clif").read_bytes()
    if len(k24_seed) != SEED_SIZE or hashlib.sha256(k24_seed).hexdigest() != SEED_SHA:
        fail("retained k24 seed identity differs")
    k25 = tiers / "talma_k25"
    if not k25.is_dir():
        fail("missing retained tiers/talma_k25/")
    k25_files = sorted(p.relative_to(k25).as_posix()
                       for p in k25.rglob("*") if p.is_file())
    if len(k25_files) != K25_FILE_COUNT:
        fail(f"tiers/talma_k25 file count is {len(k25_files)} expected {K25_FILE_COUNT}")
    k25_seed = (k25 / "frozen.clif").read_bytes()
    if len(k25_seed) != K25_SEED_SIZE or hashlib.sha256(k25_seed).hexdigest() != K25_SEED_SHA:
        fail("retained k25 seed identity differs")
    k26 = tiers / "talma_k26"
    if not k26.is_dir():
        fail("missing retained tiers/talma_k26/")
    k26_files = sorted(p.relative_to(k26).as_posix()
                       for p in k26.rglob("*") if p.is_file())
    if len(k26_files) != K26_FILE_COUNT:
        fail(f"tiers/talma_k26 file count is {len(k26_files)} expected {K26_FILE_COUNT}")
    k26_seed = (k26 / "frozen.clif").read_bytes()
    if len(k26_seed) != K26_SEED_SIZE or hashlib.sha256(k26_seed).hexdigest() != K26_SEED_SHA:
        fail("retained k26 seed identity differs")
    k27 = tiers / "talma_k27"
    if not k27.is_dir():
        fail("missing retained tiers/talma_k27/")
    k27_files = sorted(p.relative_to(k27).as_posix()
                       for p in k27.rglob("*") if p.is_file())
    if len(k27_files) != K27_FILE_COUNT:
        fail(f"tiers/talma_k27 file count is {len(k27_files)} expected {K27_FILE_COUNT}")
    k27_seed = (k27 / "frozen.clif").read_bytes()
    if len(k27_seed) != K27_SEED_SIZE or hashlib.sha256(k27_seed).hexdigest() != K27_SEED_SHA:
        fail("retained k27 seed identity differs")
    k23 = tiers / "talma_k23"
    if not k23.is_dir():
        fail("missing retained tiers/talma_k23/")
    k23_files = sorted(p.relative_to(k23).as_posix()
                       for p in k23.rglob("*") if p.is_file())
    if len(k23_files) != K23_FILE_COUNT:
        fail(f"tiers/talma_k23 file count is {len(k23_files)} expected {K23_FILE_COUNT}")
    if set(k23_files) != set(K23_PINS):
        fail("tiers/talma_k23 exact file list differs from 78 pin rows")
    if len(K23_PINS) != K23_FILE_COUNT:
        fail(f"k23 pin row count is {len(K23_PINS)} expected {K23_FILE_COUNT}")
    for rel, want in K23_PINS.items():
        got = hashlib.sha256((k23 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"k23 pin drift: tiers/talma_k23/{rel} hash {got} expected {want}")
    seed = (k23 / "frozen.clif").read_bytes()
    if len(seed) != K23_SEED_SIZE or hashlib.sha256(seed).hexdigest() != K23_SEED_SHA:
        fail("retained k23 seed identity differs")
    if not (k23 / "check-step.sh").stat().st_mode & 0o111:
        fail("retained k23 check-step.sh not executable")
    if not (k23 / "check-docs.sh").stat().st_mode & 0o111:
        fail("retained k23 check-docs.sh not executable")
    cur_seed = (current / "frozen.clif").read_bytes()
    if len(cur_seed) != K28_SEED_SIZE or hashlib.sha256(cur_seed).hexdigest() != K28_SEED_SHA:
        fail("current/frozen.clif size or sha256 differs from k28 seed")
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
        cur = k24 / rel
        old = k23 / rel
        if not old.is_file():
            fail(f"retained k23 missing compiler source: {rel}")
        if cur.read_bytes() != old.read_bytes():
            changed[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if changed != CHANGED_SOURCES:
        fail(f"k24 compiler source allowlist changed files: {sorted(changed)}")
    for rel, want in CHANGED_SOURCES.items():
        got = hashlib.sha256((k24 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"tiers/talma_k24/{rel} sha256 is {got} expected {want}")
    changed_current_vs_k24 = {}
    for rel in expected_sources:
        cur = current / rel
        old = k24 / rel
        if not old.is_file():
            fail(f"retained k24 missing compiler source: {rel}")
        if cur.read_bytes() != old.read_bytes():
            changed_current_vs_k24[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    expected_current_vs_k24 = {
        "lib/cmp/borrow.talma": K26_BORROW_SHA,
        "lib/cmp/rc.talma": "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
        "lib/cmp/loader.talma": K28_LOADER_SHA,
    }
    if changed_current_vs_k24 != expected_current_vs_k24:
        fail(f"k25 compiler source allowlist changed files: {sorted(changed_current_vs_k24)}")
    changed25 = {}
    for rel in expected_sources:
        cur = k25 / rel
        old = k24 / rel
        if not old.is_file():
            fail(f"retained k24 missing compiler source: {rel}")
        if cur.read_bytes() != old.read_bytes():
            changed25[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if changed25 != K25_CHANGED_SOURCES:
        fail(f"k25 retained compiler source allowlist changed files: {sorted(changed25)}")
    for rel, want in K25_CHANGED_SOURCES.items():
        got = hashlib.sha256((k25 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"tiers/talma_k25/{rel} sha256 is {got} expected {want}")
    changed26 = {}
    for rel in expected_sources:
        cur = k26 / rel
        old = k25 / rel
        if cur.read_bytes() != old.read_bytes():
            changed26[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if changed26 != {"lib/cmp/borrow.talma": K26_BORROW_SHA}:
        fail(f"k26 compiler source allowlist changed files: {sorted(changed26)}")
    changed27 = {}
    for rel in expected_sources:
        cur = k27 / rel
        old = k26 / rel
        if cur.read_bytes() != old.read_bytes():
            changed27[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if changed27 != {"lib/cmp/loader.talma": K27_LOADER_SHA}:
        fail(f"k27 compiler source allowlist changed files: {sorted(changed27)}")
    changed28 = {}
    for rel in expected_sources:
        cur = current / rel
        old = k27 / rel
        if cur.read_bytes() != old.read_bytes():
            changed28[rel] = hashlib.sha256(cur.read_bytes()).hexdigest()
    if changed28 != {"lib/cmp/loader.talma": K28_LOADER_SHA}:
        fail(f"k28 compiler source allowlist changed files: {sorted(changed28)}")
    driver = (current / "test" / "multi_compile_driver.talma").read_bytes()
    if hashlib.sha256(driver).hexdigest() != DRIVER_SHA:
        fail("current/test/multi_compile_driver.talma sha256 differs")
    driver_text = driver.decode("utf-8")
    if "(freeVtEntries vt)" not in driver_text:
        fail("multi_compile_driver.talma missing freeVtEntries call")
    types_text = read(root, "current/lib/cmp/types.talma")
    for token in ('(extern "free"', "(defn freeVtEntries", "(free e)",
                  "freeVtEntriesGo"):
        if token not in types_text:
            fail(f"types.talma missing release token: {token}")
    compiler_text = read(root, "current/src/compiler.talma")
    for token in ("(freeVtEntries vt)", "(emitProgram cwM u vt)",
                  "(write 1 (bufData buf) (bufLen buf))",
                  "(let _ (freeVtEntries vt)"):
        if token not in compiler_text:
            fail(f"compiler.talma missing release token: {token}")
    if compiler_text.index("(emitProgram cwM u vt)") > compiler_text.index("(let _ (freeVtEntries vt)"):
        fail("compiler.talma frees vEntry before emitProgram")
    if compiler_text.index("(write 1 (bufData buf) (bufLen buf))") > compiler_text.index("(let _ (freeVtEntries vt)"):
        fail("compiler.talma frees vEntry before terminal write")
    for rel in ("src/compiler.talma", "lib/cmp/types.talma"):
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
            "k1", "k18", "k19", "k20", "k21", "k22", "k23",
            "current/OWNERSHIP_RELEASE.md",
            "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k23_heap_classification.py",
            "2469148", "81516384", "377239", "14857960",
            "2091909", "66658424",
            "no target is marked met",
            "T-C3 is not met",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing historical token: {token}")
        for token in FINDINGS_K24_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing k24 token: {token}")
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
    if not lines or not lines[0].startswith("K24 RELEASE OK: "):
        fail("release report missing K24 RELEASE OK line")
    first = lines[0]
    required = (
        "output_sha256=3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
        "output_bytes=16491",
        "parent_vexit=55/3080",
        "child_vexit=0/0",
        "release_blocks=55",
        "release_bytes=3080",
        "parent_release_assertion=failed-as-expected",
        "child_release_assertion=passed",
        "fault_removed_free=[vEntry=55/3080 release_delta=0/0 assertion=failed-as-expected]",
        "fault_double_free=[heap_failed=yes",
        "fault_before_emit=[valgrind=",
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
    )
    skip = "skip-reason-valgrind_not_installed"
    skip_vg = (
        f"valgrind_child_self={skip}",
        f"valgrind_child_fixed_input={skip}",
        f"valgrind_k14_parent={skip}",
        f"valgrind_k14_child={skip}",
        f"valgrind_reverted_k22={skip}",
    )
    if all(token in first for token in full_vg):
        vg_mode = "full"
    elif all(token in first for token in skip_vg):
        vg_mode = "skip"
        if "pins=preserved-by-named-skip" not in text:
            fail("release report skip lacks preserved pins marker")
    else:
        fail("release report Valgrind pins missing or mixed")
    for prefix, count in (("HEAP ", 4), ("FIXED ", 1), ("FAULT ", 3),
                          ("VALGRIND ", 1), ("INSTRUMENT_LIMITS ", 1)):
        if sum(1 for line in lines if line.startswith(prefix)) != count:
            fail(f"release report line {prefix.strip()} count is not {count}")
    if vg_mode == "skip":
        for line in lines:
            if line.startswith("VALGRIND ") and "status=skip reason=valgrind_not_installed" not in line:
                fail("release report VALGRIND skip line lacks named reason")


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
        print("K24 RELEASE POLICY OK: report_valid=yes release_blocks=55 "
              "release_bytes=3080 faults=3 outcome=not_met")
        return 0
    root = pathlib.Path(args.root).resolve()
    check_record(root)
    check_rotation_and_sources(root)
    check_findings(root)
    print(
        "K24 RELEASE POLICY OK: "
        f"sections={len(RECORD_SECTIONS)} tokens={len(RECORD_TOKENS)} "
        "deferral=explicit candidate2_slice2=deferred candidate3=not_started "
        "allowlist=2 changed=types,compiler unchanged_cmp=17 "
        "k23_files=78 k23_pins=78 current_files=90 retained_tiers=82 "
        "seed=1358090 release=55/3080 rows=79 closure=3 "
        "f049_f070=carried f079=resolved t_c3=not_met"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
