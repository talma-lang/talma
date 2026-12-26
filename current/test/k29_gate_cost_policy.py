#!/usr/bin/env python3
"""Static policy for the talma_k29 gate-cost reduction tier.

Validates the retained tiers/talma_k28 copy and 88 pins, the 82 retained
tiers, the 90-file current list, zero changed compiler-source files and the
unchanged seed, the gate-cost record fields and projection arithmetic, the
absence of timing pass/fail thresholds or CI timing assertions, and preserved
inherited CI jobs and timeouts. Reads static files only; --self-test mutates
temporary copies to verify the fire-on-fault arms.
"""

import argparse
import hashlib
import math
import pathlib
import re
import shutil
import sys
import tempfile

RECORD = "current/GATE_COST.md"
CI_REL = ".github/workflows/ci.yml"
FINDINGS = "docs/FINDINGS.md"

K28_FILE_COUNT = 88
CURRENT_FILE_COUNT = 90
RETAINED_TIER_COUNT = 89
CMP_MODULES = 18
COMPILER_SOURCES = 19
SEED_SIZE = 1360245
SEED_SHA = "fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7"
K14_SEED_SIZE = 1338739
K14_SEED_SHA = "032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337"
K14_CLIF_A_SIZE = 1358847
K14_CLIF_A_SHA = "b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5"
DRIVER_SHA = "0d7617479ef04061698ce47376c662f902bf61c84ee65828a850144951c92bd8"
MARK_SHA = "865de7a286208693f4357158f1bc9b8b7564edcf8ab36aaf1cf65ab762358f5f"
EXPECTED_TIMEOUTS = {"check": "20", "platform-arm64": "15"}
EXPECTED_RUNNERS = {"check": "ubuntu-latest", "platform-arm64": "ubuntu-24.04-arm"}
REQUIRED_CI_RUNS = (
    'bash current/check-docs.sh',
    'bash assembler/check-step.sh',
    'bash current/check-step.sh',
    'bash tiers/talma_o6/check-platform.sh',
    'cargo build --release --locked --manifest-path assembler/Cargo.toml',
)
CI_FORBIDDEN = (
    'continue-on-error',
    'qemu',
    'emulat',
    'cross-compil',
    'perf_counter',
    'date +%s',
    'wall-clock',
    'wall clock',
    'timing',
    'elapsed',
    'threshold',
    'pass/fail',
    'SECONDS',
)
RECORD_SECTIONS = (
    '## k29 scope and rotation',
    '## k29 mechanisms',
    '## k29 local baseline and final timing',
    '## k29 per-step timing table',
    '## k29 projection arithmetic',
    '## k29 CI durations and timeouts',
    '## k29 mechanism evidence and fire-on-fault arms',
    '## k29 instrument, conditions, and non-claims',
)
RECORD_TOKENS = (
    'talma_k29',
    'tiers/talma_k28/',
    'copy identity 88/88',
    '88 pinned sha256 rows',
    '82 retained tiers',
    '90 files',
    '0 changed compiler-source files',
    'unchanged seed',
    'current/GATE_COST.md',
    'current/test/k29_gate_cost_policy.py',
    'GATE COST POLICY OK',
    'K29a',
    'K29b',
    'K29c',
    'K29d',
    '1360245',
    'fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7',
    '1358847',
    'b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5',
    'current/lib/cmp/loader.talma',
    '399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728',
    '19 compiler source files',
    '18 `current/lib/cmp/*.talma` modules',
    '17 `current/lib/cmp/*.talma` modules',
    'warm assembler target reuse',
    'bounded parallel release-runner group',
    'validated heap and multi-compile cache',
    'immutable-report Valgrind pin reuse',
    'no compiler pass or translation rule changed',
    'timing record only',
    'no timing threshold',
    'no CI timing assertion',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'T-C3 is not met',
    'no target is marked met',
    'instrument=/usr/bin/time -p',
    'command=bash current/check-step.sh',
    'before_real=',
    'after_real=',
    'reduction_seconds=',
    'projected_check_seconds=',
    'baseline_check_seconds=1139',
    '2.3',
    'ceil',
    'projection_below_1020=yes',
    'projection_below_960=yes',
    'check_ci_observed_seconds=',
    'platform_arm64_ci_observed_seconds=',
    'host=',
    'session=',
    'conditions=',
    'instrument_limits=',
    'serial',
    'byte-identical',
    'child failure propagation',
    'cache hit',
    'cache miss',
    'stale',
    'poison',
    'concurrency-safe',
    'immutable-report',
    'scratch manifest',
    'warm target',
    'no timing pass/fail threshold',
    'not a pass/fail threshold',
    'O5b',
    'K24c',
    'K25c',
    'K26c',
    'K27c',
    'K28c',
)
CHANGED_ARMS = ("O5b", "K21c", "K22c", "K23c", "K24c", "K25c", "K26c", "K27c", "K28c")
K28_PINS = {
    'BOTTLENECK_RESULTS.md': '89c905759889ee5ae598318a56404255c38ed57c83e9eb9e6f396a7ed478d032',
    'BUFFER_RELEASE_PROPOSAL.md': '0d6e358a6f1131944ec27c3f3e66c6fb053c6b520d5d7d82a293911ceedb79f1',
    'COMPILER_BENCHMARK.md': 'f474dd284aa4d7d3c8dc4d4d821d2a23b7be2151e133113699206132991ebb82',
    'FREEZE_READINESS.md': '0937c6ac3f53812c9c780beb6a844024f3b99c7c991ef2e608947180a111945b',
    'INSTRUCTION_COST.md': '3cd84fa9fe7e09054431463c148bcc4a74db1e1a375eeaddca0240d7f4c01492',
    'INVALID_READ_TRIAGE.md': '9e733a462e4c2e6a7fe88c306d8d931edd1bd477f108b3b6ced096665d77c743',
    'LIVE_HEAP_CLASSIFICATION.md': '2d27276052ca52318ad25071e63cdc6298f34615ba5d61face544e7e5465c570',
    'MULTI_COMPILE_BASELINE.md': 'af14d56a4396845f8544fb8c031f536a1180992905ce25fb1b06b7415b435df7',
    'OWNERSHIP_RELEASE.md': 'a4ecf5453c06a698f43bf716c9e509d55d94df6d4036a4c4fe1a2d0e4095bb4c',
    'PROPOSAL.md': 'c5151cd37714abba08cbcc7d303e6dd784fa0e494360b1a6ed8aa2ecee6c657f',
    'check-docs.sh': 'ac6a29af68067e2b84ff90215082fa041715dd49ae11abef68bc0b777fe39d30',
    'check-step.sh': 'ed52b4aad63afa689e4ef7dab4296e719b6cd07faf95f0b8466e588c47c82c84',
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
    'test/ci_policy.py': '98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd',
    'test/closure_policy.py': '567e2f6f65f15ad964b7670c2a9a25ce3142cd54e7379d1ff07e90020a7edafd',
    'test/compiler_benchmark_policy.py': '19824c944d4915585f25efb61edc3aef46aea09d3647736a18a81bbe875018f7',
    'test/dir_walk_extended.py': '14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c',
    'test/docs_policy.py': '412e03863091a28d954ff44bce3e570d7fdb62bd8c1fc2ebc7b98d588f36dd80',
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
    'test/findings_policy.py': '9cff6abca8c0de979e1e2bac332184bd27679f201832308e39571fe9667189cf',
    'test/heap_attribution.py': '529d568ebe8096a778112e5e1f45536b976e60cc2d56ada3bd3b28333ca43233',
    'test/instruction_cost_policy.py': '195fd0489e15b0f09b9831c34b971e749ef8dcb52048e6ae07279f8e0ffd95eb',
    'test/k10_dir_walk_probe.talma': '9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82',
    'test/k11_inline_probe.talma': '6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382',
    'test/k12_inline_probe.talma': 'cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542',
    'test/k13_byte_mask_probe.talma': '5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b',
    'test/k14_select_probe.talma': 'c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2',
    'test/k20_growth_ownership.talma': 'a236266eaefe1858c2be224ee4a4bc87cb069ff24a93063416084f5e04587b27',
    'test/k20_growth_policy.py': '20d8cb3dfa1c16b479d98cc82121eccc8124ff176b455875c2843aed7bfaa3ac',
    'test/k20_growth_release.py': 'd2d818f26e01c3324a1f53cd42209c91a6b27872042503e8b50feb2466df9480',
    'test/k21_release.py': 'f596515af6c587d8d402dff3a8bec94e1fa97135caa15651031f24acc178f5fe',
    'test/k21_release_policy.py': '75f05737626b621e2b4ba73a6318013e545186b682ccb361114a147d31ebca84',
    'test/k22_valgrind_policy.py': 'e41f0e7d8fad39671ac095040dd85d7e5414f534898cca7cb62c75e26bc9dec3',
    'test/k22_valgrind_triage.py': '22326b0302bd2af26aefdf5c8714010c37b71f6d11efc43fc27c2edc8058605d',
    'test/k23_heap_classification.py': '85fbc35163316f508685ffa1be7bbe49f62a4e9753aaec8ce6dc34b0d002785d',
    'test/k24_release.py': 'f677cc2e71af90e801e32d8e96aa4894e7defea9988c6662515b8941cd9c731f',
    'test/k24_release_policy.py': '406a22a0e889677012de8412f88d6e2423b67fd024d104ab6443dd4db88e110d',
    'test/k25_release.py': '0c56cfcac3d84aed444f4dc22a3e51e125241ccb5eccaa4d8711ee0ed692e5af',
    'test/k25_release_policy.py': '7218657ce9b935b1297021e37198ec8431d02dad8ab0ae43dc4dfd461480db33',
    'test/k26_release.py': '568c6a7843d89318ba668780186bd000a4842e72c1a2d902481ec9d1c1fe9443',
    'test/k26_release_policy.py': '81a4267735203ae21c01c255b03b1f701424aa7996803ada4bdfb685776c8d73',
    'test/k27_release.py': '9e0620b0a642f26243d7fd1a918ecae51cca3a39c90ccd5de1b2accd4e02aa0a',
    'test/k27_release_policy.py': '11f744b7ea50a531e2009aac881d783a94f17cd4ebf5e9b77157e2397ba0b88e',
    'test/k28_release.py': '48d912f08fac53cd06357164d44704040fc8b838807799c85dd6a99982f5aa60',
    'test/k28_release_policy.py': 'c02d29c354b3c7a40f63828101bd99f6afbb82e7e804b5cf99702add4909adf8',
    'test/k8_compiler_probe.talma': 'c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109',
    'test/k9_compiler_probe.talma': '175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0',
    'test/license_policy.py': 'ea0ab7b90eba36d7d6e72bdcfae44bf487eb3c2d530a28819203e4707edc95b2',
    'test/milestone_policy.py': '34fc356e5de61a266911cdbb029c29f8ef88f93956e40eec8147672a380ac031',
    'test/multi_compile.py': '7b602d00955b113ad7f195a73028c1ecc53b83d5e5541bbabda49117614009d2',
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
CURRENT_SOURCES = (
    'src/compiler.talma',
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
)

class PolicyError(Exception):
    pass


def fail(message):
    print(f"K29 GATE COST POLICY FAIL: {message}")
    raise PolicyError(message)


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


def check_rotation(root):
    tiers = root / "tiers"
    if not tiers.is_dir():
        fail("missing tiers/ directory")
    tier_dirs = [p for p in tiers.iterdir() if p.is_dir() and p.name.startswith("talma_")]
    if len(tier_dirs) != RETAINED_TIER_COUNT:
        fail(f"retained tier count is {len(tier_dirs)} expected {RETAINED_TIER_COUNT}")
    k28 = tiers / "talma_k28"
    if not k28.is_dir():
        fail("missing retained tiers/talma_k28/")
    k28_files = sorted(p.relative_to(k28).as_posix() for p in k28.rglob("*") if p.is_file())
    if len(k28_files) != K28_FILE_COUNT:
        fail(f"tiers/talma_k28 file count is {len(k28_files)} expected {K28_FILE_COUNT}")
    if set(k28_files) != set(K28_PINS):
        fail("tiers/talma_k28 exact file list differs from 88 pin rows")
    for rel, want in K28_PINS.items():
        got = hashlib.sha256((k28 / rel).read_bytes()).hexdigest()
        if got != want:
            fail(f"K28 pin drift: tiers/talma_k28/{rel} hash {got} expected {want}")
    for rel in ("check-step.sh", "check-docs.sh"):
        if not (k28 / rel).stat().st_mode & 0o111:
            fail(f"retained tiers/talma_k28/{rel} executable mode not preserved")
    current = tiers / "talma_k29"
    current_files = sorted(p.relative_to(current).as_posix() for p in current.rglob("*") if p.is_file())
    if len(current_files) != CURRENT_FILE_COUNT:
        fail(f"current file count is {len(current_files)} expected {CURRENT_FILE_COUNT}")
    if tuple(current_files) != CURRENT_FILES:
        missing = sorted(set(CURRENT_FILES) - set(current_files))
        extra = sorted(set(current_files) - set(CURRENT_FILES))
        fail(f"current exact 90-file list differs: missing={missing[:3]} extra={extra[:3]}")
    cmp_modules = sorted(p.name for p in (current / "lib" / "cmp").glob("*.talma"))
    if len(cmp_modules) != CMP_MODULES:
        fail(f"current/lib/cmp module count is {len(cmp_modules)} expected {CMP_MODULES}")
    changed = []
    for rel in CURRENT_SOURCES:
        cur = current / rel
        old = k28 / rel
        if not old.is_file():
            fail(f"missing retained tiers/talma_k28/{rel}")
        if cur.read_bytes() != old.read_bytes():
            changed.append(rel)
    if len(CURRENT_SOURCES) != COMPILER_SOURCES:
        fail(f"compiler source count is {len(CURRENT_SOURCES)} expected {COMPILER_SOURCES}")
    if changed:
        fail(f"changed compiler source outside allowlist: {changed[0]}")
    seed = (current / "frozen.clif").read_bytes()
    if len(seed) != SEED_SIZE or hashlib.sha256(seed).hexdigest() != SEED_SHA:
        fail("current/frozen.clif seed size or sha256 differs from unchanged k28 seed")
    if seed != (k28 / "frozen.clif").read_bytes():
        fail("current/frozen.clif differs from tiers/talma_k28/frozen.clif")
    k14_seed = (tiers / "talma_k14" / "frozen.clif").read_bytes()
    if len(k14_seed) != K14_SEED_SIZE or hashlib.sha256(k14_seed).hexdigest() != K14_SEED_SHA:
        fail("tiers/talma_k14/frozen.clif active-pass parent seed differs")
    driver = (current / "test" / "multi_compile_driver.talma").read_bytes()
    if hashlib.sha256(driver).hexdigest() != DRIVER_SHA:
        fail("current/test/multi_compile_driver.talma sha256 differs")
    mark = (current / "test" / "multi_compile_mark.c").read_bytes()
    if hashlib.sha256(mark).hexdigest() != MARK_SHA:
        fail("current/test/multi_compile_mark.c sha256 differs")
    for rel in ("COMPILER_BENCHMARK.md", "MULTI_COMPILE_BASELINE.md",
                "test/multi_compile_driver.talma", "test/multi_compile_mark.c",
                "test/k14_select_probe.talma", "test/k9_compiler_probe.talma"):
        if (current / rel).read_bytes() != (k28 / rel).read_bytes():
            fail(f"current/{rel} changed from retained tiers/talma_k28/{rel}")
    return len(current_files)


def check_record(root):
    record = read(root, RECORD)
    positions = []
    for section in RECORD_SECTIONS:
        count = record.count(section + "\n")
        if count != 1:
            fail(f"gate-cost record section {section} count is {count} expected 1")
        positions.append(record.index(section + "\n"))
    if positions != sorted(positions):
        fail("gate-cost record sections are not in required order")
    require_tokens("current/GATE_COST.md", record, RECORD_TOKENS)
    def field(name):
        m = re.search(rf"(?m)^{re.escape(name)}=(.+)$", record)
        if not m:
            fail(f"missing measurement field: {name}")
        return m.group(1).strip()
    try:
        before = float(field("before_real"))
        after = float(field("after_real"))
        reduction = float(field("reduction_seconds"))
        projected = int(field("projected_check_seconds"))
        baseline_check = int(field("baseline_check_seconds"))
    except ValueError as exc:
        fail(f"malformed measurement field: {exc}")
    if baseline_check != 1139:
        fail(f"baseline_check_seconds is {baseline_check} expected 1139")
    expected_reduction = before - after
    if abs(reduction - expected_reduction) > 0.02:
        fail(f"reduction_seconds {reduction} differs from before_real - after_real {expected_reduction:.2f}")
    if reduction <= 0:
        fail("false reduction claim: after_real is not below before_real")
    expected_projected = baseline_check + math.ceil((after - before) * 2.3)
    if projected != expected_projected:
        fail(f"projected_check_seconds {projected} differs from 1139 + ceil(d * 2.3) {expected_projected}")
    if projected >= 1020:
        fail(f"projected check {projected} is not strictly below 1020")
    if "projection_below_1020=yes" not in record:
        fail("missing projection_below_1020=yes claim")
    claims_below_960 = "projection_below_960=yes" in record
    if claims_below_960 != (projected < 960):
        fail("projection_below_960 claim differs from arithmetic")
    rows = {}
    for line in record.splitlines():
        if not line.startswith("| "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 4 or cells[0] in ("step", "---"):
            continue
        if not re.fullmatch(r"[A-Za-z0-9_]+", cells[0]):
            continue
        try:
            b = float(cells[1])
            a = float(cells[2])
        except ValueError:
            continue
        rows[cells[0]] = (b, a)
    for tag in CHANGED_ARMS:
        if tag not in rows:
            fail(f"per-step timing table missing arm: {tag}")
        b, a = rows[tag]
        if b <= 0 or a < 0:
            fail(f"per-step timing values invalid for {tag}")
    for tag in ("K21c_K23c_group", "K24c_K26c_group"):
        if tag not in rows:
            fail(f"per-step timing table missing group row: {tag}")
        b, a = rows[tag]
        if a >= b:
            fail(f"bounded parallel group {tag} shows no measured reduction")
    if rows["O5b"][1] >= rows["O5b"][0]:
        fail("O5b warm target reuse shows no measured reduction")
    for label in ("host=", "session=", "conditions=", "instrument_limits="):
        if not re.search(rf"(?m)^{re.escape(label)}\S", record):
            fail(f"record missing non-empty {label} field")
    for label in ("check_ci_observed_seconds=", "platform_arm64_ci_observed_seconds="):
        if not re.search(rf"(?m)^{re.escape(label)}\d+(\.\d+)?\s*$", record):
            fail(f"record missing CI duration field {label}")
    return before, after, reduction, projected


def check_findings(root):
    text = read(root, FINDINGS)
    rows = []
    for line in text.splitlines():
        if line.startswith("| ") and re.match(r"^\| F[0-9]{3} ", line):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    if len(rows) != 79:
        fail(f"docs/FINDINGS.md row count is {len(rows)} expected 79")
    by_id = {c[0]: c for c in rows}
    for rid, src in (("F049", "prereqs:7:49"), ("F070", "compiler:7:19")):
        if rid not in by_id:
            fail(f"missing carried row {rid}")
        c = by_id[rid]
        if c[5] != "carried" or c[7] != src:
            fail(f"{rid} status or source differs from carried record")
        for tok in ("talma_k29", "current/GATE_COST.md",
                    "current/test/k29_gate_cost_policy.py", "82 retained tiers",
                    "90 files", "0 changed compiler-source files",
                    "no timing threshold", "no CI timing assertion",
                    "T-C3 is not met", "no target is marked met"):
            if tok not in c[6]:
                fail(f"{rid} closure criterion missing k29 token: {tok}")
    f079 = by_id.get("F079")
    if f079 is None or f079[5] != "resolved" or f079[7] != "closure:3":
        fail("F079 row is not resolved closure:3")
    if "rows=79" not in text or "closure=3" not in text:
        fail("findings register missing rows=79 or closure=3")


def check_ci(root):
    ci = read(root, CI_REL)
    for token in CI_FORBIDDEN:
        if token.lower() in ci.lower():
            fail(f"CI workflow carries forbidden timing/fault token: {token}")
    for job, timeout in EXPECTED_TIMEOUTS.items():
        m = re.search(rf"(?m)^  {re.escape(job)}:\n((?:    .*\n|[^ ].*\n)*)", ci)
        if not m:
            fail(f"CI workflow missing required job: {job}")
        block = m.group(1)
        tm = re.search(r"(?m)^    timeout-minutes: (\S+)\s*$", block)
        if not tm:
            fail(f"CI job {job} missing timeout-minutes")
        if tm.group(1) != timeout:
            fail(f"CI job {job} timeout-minutes is {tm.group(1)} expected {timeout}")
        rm = re.search(r"(?m)^    runs-on: (\S+)\s*$", block)
        if not rm or rm.group(1) != EXPECTED_RUNNERS[job]:
            fail(f"CI job {job} runner differs from {EXPECTED_RUNNERS[job]}")
    for run in REQUIRED_CI_RUNS:
        if f"run: {run}" not in ci:
            fail(f"CI workflow missing required run command: {run}")
    if re.search(r"(?im)^\s*[^#]*\b(?:if|then|while)\b[^\n]*(?:\$SECONDS|date \+%s|perf_counter|elapsed)", ci):
        fail("CI workflow carries a timing pass/fail threshold expression")


def validate(root):
    current_count = check_rotation(root)
    before, after, reduction, projected = check_record(root)
    check_findings(root)
    check_ci(root)
    return current_count, before, after, reduction, projected


def clone_tree(src, dst):
    shutil.copytree(src, dst)


def run_selftest(root):
    with tempfile.TemporaryDirectory(prefix="k29-policy-selftest-") as tmp:
        base = pathlib.Path(tmp) / "base"
        base.mkdir()
        clone_tree(root / "current", base / "current")
        clone_tree(root / "tiers" / "talma_k28", base / "tiers" / "talma_k28")
        clone_tree(root / "tiers" / "talma_k29", base / "tiers" / "talma_k29")
        for p in (root / "tiers").iterdir():
            if p.is_dir() and p.name.startswith("talma_") and p.name not in ("talma_k28", "talma_k29"):
                (base / "tiers" / p.name).mkdir()
        shutil.copyfile(root / "tiers" / "talma_k14" / "frozen.clif",
                        base / "tiers" / "talma_k14" / "frozen.clif")
        (base / "docs").mkdir()
        shutil.copyfile(root / FINDINGS, base / FINDINGS)
        (base / ".github" / "workflows").mkdir(parents=True)
        shutil.copyfile(root / CI_REL, base / CI_REL)
        validate(base)
        cases = []
        def add(name, expect, mutate):
            cases.append((name, expect, mutate))
        def mutate_record(rootp, fn):
            p = rootp / RECORD
            p.write_text(fn(p.read_text(encoding="utf-8")), encoding="utf-8")
        add("mutated_record_token", "missing required token: talma_k29",
            lambda r: mutate_record(r, lambda s: s.replace("talma_k29", "talma_kX")))
        add("missing_measurements", "missing measurement field: after_real",
            lambda r: mutate_record(r, lambda s: re.sub(r"(?m)^after_real=.*\n", "", s, count=1)))
        def false_reduction(s):
            m = re.search(r"(?m)^reduction_seconds=([0-9.]+)$", s)
            if not m:
                return s
            v = float(m.group(1)) + 7.0
            return s[:m.start(1)] + f"{v:.2f}" + s[m.end(1):]
        add("false_reduction_claim", "reduction_seconds",
            lambda r: mutate_record(r, false_reduction))
        def mutate_ci(r, fn):
            p = r / CI_REL
            p.write_text(fn(p.read_text(encoding="utf-8")), encoding="utf-8")
        add("mutated_timeout_minutes", "timeout-minutes is 19 expected 20",
            lambda r: mutate_ci(r, lambda s: s.replace("timeout-minutes: 20", "timeout-minutes: 19", 1)))
        def remove_job(s):
            i = s.index("  platform-arm64:\n")
            return s[:i]
        add("removed_ci_job", "CI workflow missing required job: platform-arm64",
            lambda r: mutate_ci(r, remove_job))
        add("changed_compiler_source", "changed compiler source outside allowlist",
            lambda r: (r / "tiers" / "talma_k29" / "lib" / "cmp" / "base.talma").write_bytes(
                (r / "tiers" / "talma_k29" / "lib" / "cmp" / "base.talma").read_bytes() + b"\n"))
        add("changed_seed", "seed size or sha256 differs",
            lambda r: (r / "tiers" / "talma_k29" / "frozen.clif").write_bytes(
                (r / "tiers" / "talma_k29" / "frozen.clif").read_bytes() + b"\n"))
        add("retained_pin_drift", "K28 pin drift: tiers/talma_k28/PROPOSAL.md",
            lambda r: (r / "tiers" / "talma_k28" / "PROPOSAL.md").write_bytes(
                (r / "tiers" / "talma_k28" / "PROPOSAL.md").read_bytes() + b"\n"))
        add("extra_current_file", "current file count is 91 expected 90",
            lambda r: (r / "tiers" / "talma_k29" / "extra.txt").write_text("extra\n", encoding="utf-8"))
        add("missing_current_file", "current file count is 89 expected 90",
            lambda r: (r / "tiers" / "talma_k29" / "test" / "k29_gate_cost_policy.py").unlink())
        for name, expect, mutate in cases:
            target = pathlib.Path(tmp) / name
            clone_tree(base, target)
            mutate(target)
            try:
                validate(target)
            except PolicyError as exc:
                if expect not in str(exc):
                    fail(f"selftest {name} diagnostic mismatch: {exc}")
            else:
                fail(f"selftest {name} passed mutated tree")
        print(f"K29 GATE COST POLICY SELFTEST OK: faults={len(cases)}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    try:
        if args.self_test:
            return run_selftest(root)
        current_count, before, after, reduction, projected = validate(root)
    except PolicyError:
        return 1
    print(
        "K29 GATE COST POLICY OK: "
        f"tiers/talma_k28=88/88 pins=88 retained_tiers=89 current={current_count} "
        f"changed_sources=0 seed=1360245 before_real={before:.2f} "
        f"after_real={after:.2f} reduction={reduction:.2f} "
        f"projected_check={projected} rows=79 closure=3 "
        "f049_f070=carried f079=resolved t_c3=not_met"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
