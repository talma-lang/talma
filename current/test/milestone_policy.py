#!/usr/bin/env python3
"""Static pre-application performance milestone policy checker for talma_k30.

Checks docs/PERFORMANCE_MILESTONE.md, docs/PERFORMANCE_BASELINE.md,
docs/PERFORMANCE_PROGRESS.md, the current tier records, the five workload
targets and baseline rows, the compiler self-compile metrics and post-change
baseline, the progress target outcomes and T-C3/T-C4 tradeoff, the extended
dir_walk protocol and baseline, the frozen record hashes, the findings register
expectations (rows=79, closure=3, open F079, seven resolved k6 rows with
unchanged carried dispositions), and the absence of a numeric timing threshold,
CI timing assertion, or performance improvement claim in this increment. Reads
only static files; performs no timing and no writes.
"""

import argparse
import hashlib
import pathlib
import re
import sys

MILESTONE_SECTIONS = (
    "# Pre-application performance milestone proposal",
    "## Status and authority",
    "## Scope",
    "## Pre-application decision gate",
    "## Non-claims",
    "## Measurement protocol",
    "### Quiet host and caps",
    "### Workload protocol",
    "### Compiler self-compile protocol",
    "### Extended dir_walk protocol",
    "### Conditions and instruments",
    "## Improvement targets",
    "### Workload targets",
    "### Compiler self-compile targets",
    "### Compile-cycle steady-state target revision",
    "### Extended dir_walk targets",
    "## Instrument limits",
    "## Falsifiers",
    "## CI non-assertion",

)
MILESTONE_TOKENS = (
    "talma_k7", "0facd40edd2bea296cf62bb54cfbc51fac0d3d3b", "talma_k6",
    "44 files", "1277522",
    "4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8",
    "benchmarks/workloads/RESULTS.md", "benchmarks/compiler/RESULTS.md",
    "docs/FINDINGS.md", "rows=79", "F079", "closure:3",
    "recorded proposal", "recorded goals",
    "No performance improvement is claimed", "no phase-2 tool claim",
    "talma_k8", "docs/PERFORMANCE_PROGRESS.md",
    "bounded compiler buffer and list state-cell",
    "post-change compiler baseline",
    "No timing value is a shared-CI pass/fail rule",
    "no CI job gains a timing assertion",
    "quiet-host", "5% CPU", "RLIMIT_AS", "4000000000", "32000000000",
    "60 s", "N=9", "N=21", "one warm-up", "population variance",
    "statistics.pvariance", "empty-process floor", "output equality", "cmp",
    "byte-for-byte", "current/frozen.clif", "current/src/compiler.talma",
    "Instrument limits", "falsifier", "pre-application decision gate",
    "bdu", "bfd", "bjq", "bgrep",
    "literal_search", "256000000", "dir_walk", "16384", "json_filter",
    "1600000", "expr_interp", "8000000", "sort_map", "3200000",
    "extended `dir_walk`", "allocation-drop gap", "requested bytes",
    "peak RSS", "malloc", "free", "live",
    "0.415021", "0.032148", "0.264744", "0.164724", "0.314836",
    "0.665344", "151192", "3668348", "55", "3668293", "114703032",
    "0.001700",
    "baseline value", "comparison and goal", "T-W1", "T-W2", "T-W3",
    "T-W4", "T-W5", "T-C1", "T-C2", "T-C3", "T-C4", "T-C5",
    "T-D1", "T-D2", "T-D3",
    "talma_k9", "bounded compiler hot-accessor and call-overhead reduction",
    "1281727", "41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e",
    "talma_k10", "459a619c32fdbaac05dbba304fa39a6b7ac9065e",
    "tiers/talma_k9/", "48 files", "copy identity 48/48",
    "64 previous retained tiers", "49 files",
    "bounded stdlib direct-load/store", "current/test/k10_dir_walk_probe.talma",
    "stdlib/lib/std/dir.talma", "stdlib/lib/std/path.talma",
    "stdlib/lib/std/stat.talma",
    "c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0",
    "2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e",
    "aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd",
    "K10a", "K10b", "K10c", "K10d", "no CI timing assertion",
    "talma_k11", "7b427439cc472341db1d8dc7f2539a58822cee54", "tiers/talma_k10/",
    "49 files", "copy identity 49/49", "65 previous retained tiers", "50 files",
    "1312916", "17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894",
    "current/test/k11_inline_probe.talma", "current/src/compiler.talma",
    "current/lib/cmp/unroll.talma",
    "04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212",
    "6e82ec9c22092e514704e68fa6609c5ecb4e59930f859dbd4a06f45ede7065a9",
    "post-RC leaf-call inlining", "T-W1", "K11a", "K11b", "K11c", "K11d",
    "clif_A != clif_B", "no CI timing assertion",
    'talma_k12',
    'd388143b599c0ef8922b3378672e9abf3438f56e',
    'tiers/talma_k11/',
    '50 files',
    'copy identity 50/50',
    '66 previous retained tiers',
    '51 files',
    '1324308',
    '4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3',
    '17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894',
    '1312916',
    'current/test/k12_inline_probe.talma',
    'current/lib/cmp/unroll.talma',
    'ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5',
    'single-use pure-argument',
    'K12a',
    'K12b',
    'K12c',
    'K12d',
    'clif_A != clif_B',
    'no CI timing assertion',
    'blocking `Popen` wait',
    'one-shot 60 s `SIGALRM` watchdog',
    'no timeout polling',
    'Instrument-correction note',
    'talma_k13',
    'e351501538f23155b84202b3fb65e4f940d20a43',
    'tiers/talma_k12/',
    '51 files',
    'copy identity 51/51',
    '67 previous retained tiers',
    '52 files',
    '1324308',
    '4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3',
    '1327650',
    'ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a',
    'current/test/k13_byte_mask_probe.talma',
    'current/lib/cmp/emit.talma',
    'current/lib/cmp/bytes.talma',
    '59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b',
    '6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517',
    'current/src/compiler.talma',
    '04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212',
    'masked byte-load peephole',
    'K13a',
    'K13b',
    'K13c',
    'K13d',
    'clif_A != clif_B',
    '1328552',
    '1d890abe0107e87c009614a247730d5d1a133cfafc8ef433bc8d7078480594fd',
    'T-W1',
    'T-W3',
    'T-W5',
    '0.160059',
    '1.76x',
    '0.81x',
    '0.186682',
    '2.04x',
    '0.140290',
    '2.79x',
    '0.277455',
    '1.08x',
    '1.06x',
    '0.011706',
    '13.73x',
    '0.182140',
    '0.184092',
    '11360',
    '69b2477a19a236ab71c318439ca75dfead46b29e937d9f43f0bef356ebebff99',
    '10358',
    '21aead14aaafe14ad6bc2cc404463e00777e8673be4ddcde40e665707b2c1076',
    'talma_k14',
    'f25418a9b84b75246e45baef16e42c952beddbc8',
    '7bd8885e94fa6da219506120473cdc637c6648e9',
    'tiers/talma_k13/',
    'copy identity 52/52',
    '68 previous retained tiers',
    '54 files',
    '1327650',
    'ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a',
    '1338739',
    '032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337',
    'current/test/k14_select_probe.talma',
    'current/test/license_policy.py',
    '2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a',
    'AGPL-3.0-only',
    'LICENSE POLICY OK',
    'current/lib/cmp/emit.talma',
    'current/lib/cmp/bytes.talma',
    '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    '468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d',
    'current/src/compiler.talma',
    '04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212',
    'branchless select lowering',
    'K14a',
    'K14b',
    'K14c',
    'K14d',
    'clif_A != clif_B',
    '1339587',
    '398a1d83be77710ac8d7bf36a88a33456a711cd7af12e8af70d0344d525da031',
    'T-W5',
    '0.183057',
    '0.71x',
    '0.70x',
    'T-W3',
    '0.141501',
    '1.99x',
    '2.81x',
    '0.011575',
    '14.30x',
    '0.186240',
    '0.185602',
    '16861',
    '54afc0ebcef271c06f5479afc5398c806a12be06160807ead00104464a164c7e',
    '16491',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790',
)


K16_TOKENS = (
    'talma_k16', 'talma_k14', 'tiers/talma_k14/', 'copy identity 54/54',
    '69 previous retained tiers', '56 files', '1338739',
    '032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337',
    '1351823', '9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc',
    '1350425', 'e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e',
    'current/test/f079_buffer_rebuild_drop.talma',
    'current/test/f079_buffer_rebuild_control.talma',
    'current/lib/cmp/rc.talma',
    '32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca',
    'current/lib/cmp/borrow.talma',
    'f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3',
    'F079', 'closure:3', 'compiler/RC ownership tier',
    'before-failing', 'MFL 3 2 1', 'definitely lost: 40 bytes in 1 blocks',
    'after-passing', 'MALLOC == FREE', 'LIVE == 0', 'MALLOC > 0',
    'MFL 3 3 0', 'Valgrind clean', 'byte-identical output',
    'fire-on-fault', 'K16a', 'K16b', 'K16c', 'K16d',
    'clif_A != clif_B', 'docs/PERFORMANCE_PROGRESS.md',
    'no timing threshold', 'no CI timing assertion',
    '0.177639', '117884', '2468649', '2468593', '88864584',
    '0.005291', '0.012302', '0.034138', '0.005216', '0.010158', '0.025041',
    'MFL 4 4 0 136', 'LICENSE POLICY OK',
)
K17_TOKENS = (
    'talma_k17', 'talma_k16', 'tiers/talma_k16/', 'copy identity 56/56',
    '56 pinned sha256 rows', '70 previous retained tiers', '59 files',
    'current/INSTRUCTION_COST.md', 'current/test/perf_instructions.py',
    'current/test/instruction_cost_policy.py', 'INSTRUCTION COST POLICY OK',
    'instructions:u', 'record-only', 'K17a', 'K17b', 'K17c', 'K17d',
    '3646226141', '2913376611', '-732849530', '-20.0989%',
    '0.000000%', '0.000001%', 'not emission-neutral',
    '0.193249', '0.177639', '-8.08%', 'clif_A != clif_B',
    '1351823', '9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc',
    '1338739', '032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337',
    '1350425', 'e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e',
    'F079', 'closure:3', 'rows=79', 'F049', 'F070', 'LICENSE POLICY OK',
    'no timing threshold', 'no CI timing assertion',
)
K17_BASELINE_SECTIONS = (
    "## talma_k17 instruction cost record",
)
K17_PROGRESS_SECTIONS = (
    "## talma_k17 summary",
    "## talma_k17 conditions and commands",
    "## talma_k17 compiler fixed point and source allowlist",
    "## talma_k17 before and after compiler self-compile measurements",
    "## talma_k17 target outcomes",
    "## talma_k17 probe, helper, and instrument evidence",
    "## talma_k17 fire-on-fault and gate evidence",
    "## talma_k17 remaining gaps and next step",
    "## talma_k17 non-claims",
)
K18_TOKENS = (
    'talma_k18', 'talma_k17', 'tiers/talma_k17/', 'copy identity 59/59',
    '59 pinned sha256 rows', '71 previous retained tiers', '62 files',
    'current/BUFFER_RELEASE_PROPOSAL.md', 'current/test/heap_attribution.py',
    'current/test/buffer_release_policy.py', 'BUFFER RELEASE POLICY OK',
    '1351823', '9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc',
    '1338739', '032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337',
    '1350425', 'e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e',
    'clif_A != clif_B', '2468649', '2468593', '88864584', '2467593',
    '2467649', '3600000', 'T-C3', 'T-C4', 'F049', 'F070', 'closure:3',
    'rows=79', 'K18a', 'K18b', 'K18c', 'K18d', 'LICENSE POLICY OK',
    'no timing threshold', 'no CI timing assertion', 'human decision request',
    'size-class', 'caller-symbol', 'ownership constraints', 'release candidate',
    'instrument limits', 'falsifier', 'decision request',
)
K18_BASELINE_SECTIONS = (
    "## talma_k18 buffer release baseline",
)
K18_PROGRESS_SECTIONS = (
    "## talma_k18 summary",
    "## talma_k18 conditions and commands",
    "## talma_k18 compiler fixed point and source allowlist",
    "## talma_k18 exit-heap attribution",
    "## talma_k18 target outcomes",
    "## talma_k18 probe, helper, and instrument evidence",
    "## talma_k18 fire-on-fault and gate evidence",
    "## talma_k18 remaining gaps and next step",
    "## talma_k18 non-claims",
)

K19_TARGET = (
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
K19_OLD_MAGIC = (
    "live at or below 1000",
    "malloc greater than free",
    "at or above 3600000",
)
K19_MILESTONE_TOKENS = (
    "talma_k19", "talma_k18", "tiers/talma_k18/", "copy identity 62/62",
    "62 pinned sha256 rows", "72 previous retained tiers", "67 files",
    "791eacca6a482a0f22971a2c8311e1f7ab39025a",
    "current/test/multi_compile_driver.talma",
    "current/test/multi_compile_mark.c",
    "current/test/multi_compile.py",
    "current/test/multi_compile_policy.py",
    "current/MULTI_COMPILE_BASELINE.md",
    "MULTI_COMPILE POLICY OK", "K19a", "K19b", "K19c", "K19d",
    "T-C3", "T-C4", "F049", "F070", "carried",
    "OUTCOME T-C3=not met", "no target is marked met",
    "27169", "163014", "987664", "5925984",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "63 errors from 5 contexts", "`T-C4` dropped as a stale absolute proxy",
    "No historical record rewritten", "Derivation", "Instrument",
    "Conditions", "Falsifier", "fixed input path and sha256", "N=6",
    "4 GB compile vmem", "60 s compile cap", "32 GB run vmem", "60 s run cap",
    "LC_ALL=C", "fixed-length scratch root", "single host and session",
    "two independent driver runs", "same-binary control spread",
    "cannot see non-libc storage or overreads", "cannot assert leak cleanliness",
    "LD_PRELOAD", "ru_maxrss", "zero allocation on a measured cycle",
    "free count exceeding malloc count",
    "invalid free/double-free/invalid access",
    "missing persistent-state enumeration",
    "LICENSE POLICY OK", "BUFFER RELEASE POLICY OK",
    "no timing threshold", "no CI timing assertion",
)
K19_BASELINE_SECTIONS = (
    "## talma_k19 multi-compile steady-state baseline",
)
K19_BASELINE_TOKENS = (
    "talma_k19", "talma_k18", "tiers/talma_k18/", "copy identity 62/62",
    "62 pinned sha256 rows", "72 previous retained tiers", "67 files",
    "791eacca6a482a0f22971a2c8311e1f7ab39025a",
    "current/MULTI_COMPILE_BASELINE.md",
    "current/test/multi_compile_driver.talma",
    "current/test/multi_compile_mark.c",
    "current/test/multi_compile.py",
    "current/test/multi_compile_policy.py",
    "current/test/k14_select_probe.talma",
    "c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2",
    "27169", "54338", "81507", "108676", "135845", "163014", "190183",
    "987664", "1975328", "2962992", "3950656", "4938320", "5925984", "6913648",
    "35636", "36660", "37940", "38964", "40244", "41524", "42804",
    "248", "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "16491", "63 errors from 5 contexts", "OUTCOME T-C3=not met",
    "no target is marked met", "mlDiagState", "read-only module `(bytes ...)` data",
    "driver scalar locals", "interposer", "libc `malloc`/`free`",
    "cannot see non-libc storage or overreads", "`--leak-check=no`",
    "cannot assert leak cleanliness", "falsifier",
)
K19_PROGRESS_SECTIONS = (
    "## talma_k19 target outcomes",
)
K19_PROGRESS_TOKENS = (
    "talma_k19", "talma_k18", "tiers/talma_k18/", "copy identity 62/62",
    "62 pinned sha256 rows", "72 previous retained tiers", "67 files",
    "current/MULTI_COMPILE_BASELINE.md",
    "current/test/multi_compile_driver.talma",
    "current/test/multi_compile_mark.c",
    "current/test/multi_compile.py",
    "current/test/multi_compile_policy.py",
    "K19a", "K19b", "K19c", "K19d", "MULTI_COMPILE POLICY OK",
    "F049", "F070", "carried", "k1", "k18",
    "2468649", "2468593", "88864584", "2467593", "3600000",
    "27169", "163014", "987664", "5925984", "42804", "248",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "16491", "63 errors from 5 contexts", "OUTCOME T-C3=not met",
    "no target is marked met", "LICENSE POLICY OK", "BUFFER RELEASE POLICY OK",
    "no timing threshold", "no CI timing assertion",
)
K19_RECORD_TOKENS = (
    "talma_k19", "talma_k18", "tiers/talma_k18/", "copy identity 62/62",
    "62 pinned sha256 rows", "72 previous retained tiers", "67 files",
    "current/MULTI_COMPILE_BASELINE.md",
    "current/test/multi_compile_driver.talma",
    "current/test/multi_compile_mark.c",
    "current/test/multi_compile.py",
    "current/test/multi_compile_policy.py", "MULTI_COMPILE POLICY OK",
    "K19a", "K19b", "K19c", "K19d",
    "791eacca6a482a0f22971a2c8311e1f7ab39025a",
    "copy identity 20/20", "seed delta 0", "F049", "F070", "carried",
    "T-C3", "not met", "no target is marked met",
    "no timing threshold", "no CI timing assertion",
)

K20_MILESTONE_TOKENS = (
    "talma_k20", "talma_k19", "tiers/talma_k19/", "copy identity 67/67",
    "67 pinned sha256 rows", "73 previous retained tiers", "71 files",
    "current/OWNERSHIP_RELEASE.md",
    "current/test/k20_growth_ownership.talma",
    "current/test/k20_growth_release.py",
    "current/test/k20_growth_policy.py", "K20 GROWTH POLICY OK",
    "K20a", "K20b", "K20c", "K20d",
    "1351978",
    "70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240",
    "3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667",
    "clif_A == clif_B == clif_C == current/frozen.clif",
    "clif_A != clif_B", "1350580",
    "8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92",
    "base-only source allowlist", "candidate 1",
    "frees old backing blocks", "malloc=26 free=0 live=26",
    "malloc=26 free=12 live=14", "fault compiler",
    "2468649", "56", "2468593", "88864584", "2240", "88862344",
    "2468146", "9239", "2458907", "88876856", "3952256", "84924600",
    "9180", "9183", "3949664", "3950016",
    "163014", "5925984", "162642", "5665440", "434", "43424",
    "63 errors from 5 contexts", "OUTCOME T-C3=not met",
    "no target is marked met", "F049", "F070", "carried",
    "rows=79", "closure=3", "F079", "resolved",
    "LICENSE POLICY OK", "BUFFER RELEASE POLICY OK",
    "MULTI_COMPILE POLICY OK", "no timing threshold",
    "no CI timing assertion",
)
K20_BASELINE_SECTIONS = (
    "## talma_k20 candidate 1 growth release baseline",
)
K20_BASELINE_TOKENS = (
    "talma_k20", "talma_k19", "tiers/talma_k19/", "copy identity 67/67",
    "67 pinned sha256 rows", "73 previous retained tiers", "71 files",
    "current/OWNERSHIP_RELEASE.md",
    "current/test/k20_growth_ownership.talma",
    "current/test/k20_growth_release.py",
    "current/test/k20_growth_policy.py", "K20 GROWTH POLICY OK",
    "3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667",
    "04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212",
    "1351978",
    "70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240",
    "1351823",
    "9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc",
    "clif_A == clif_B == clif_C == current/frozen.clif",
    "clif_A != clif_B", "1350580",
    "8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92",
    "base-only source allowlist", "bufData", "listData", "bufPushBytes",
    "0 live-alias", "0 source-alias",
    "malloc=26 free=0 live=26", "malloc=26 free=12 live=14",
    "fault compiler", "errors=0 contexts=0", "--leak-check=no",
    "27169", "62", "27107", "190183", "434", "189749", "162642",
    "987664", "944240", "6913648", "6609680", "5665440",
    "43424", "958944", "43940", "43308", "51108",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "16491", "63 errors from 5 contexts", "no new invalid access",
    "2468649", "2468593", "88864584", "2240", "88862344",
    "2468146", "9239", "2458907", "88876856", "3952256", "84924600",
    "72 size classes", "70 size classes", "169 caller symbols",
    "unknown_blocks=0 unknown_bytes=0", "9180", "9183",
    "3949664", "3950016", "7899328", "503",
    "OUTCOME T-C3=not met", "no target is marked met",
    "F049", "F070", "carried", "F079", "resolved",
    "rows=79", "closure=3", "single-host single-session",
)
K20_PROGRESS_SECTIONS = (
    "## talma_k20 candidate 1 release outcomes",
)
K20_PROGRESS_TOKENS = (
    "talma_k20", "talma_k19", "tiers/talma_k19/", "copy identity 67/67",
    "67 pinned sha256 rows", "73 previous retained tiers", "71 files",
    "K20a", "K20b", "K20c", "K20d", "K20 GROWTH POLICY OK",
    "current/OWNERSHIP_RELEASE.md",
    "current/test/k20_growth_ownership.talma",
    "current/test/k20_growth_release.py",
    "current/test/k20_growth_policy.py",
    "base-only source allowlist",
    "3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667",
    "1351978",
    "70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240",
    "clif_A == clif_B == clif_C == current/frozen.clif",
    "clif_A != clif_B", "1350580",
    "8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92",
    "bufData", "listData", "bufPushBytes", "0 live-alias", "0 source-alias",
    "malloc=26 free=0 live=26", "malloc=26 free=12 live=14",
    "fault compiler", "2468649", "56", "2468593", "88864584",
    "2468146", "9239", "2458907", "88876856", "3952256", "84924600",
    "9180", "9183", "3949664", "3950016", "7899328",
    "163014", "5925984", "162642", "5665440", "434", "43424",
    "63 errors from 5 contexts", "errors=0 contexts=0",
    "OUTCOME T-C3=not met", "no target is marked met",
    "F049", "F070", "carried", "k1", "k18", "F079", "resolved",
    "rows=79", "closure=3", "LICENSE POLICY OK",
    "BUFFER RELEASE POLICY OK", "MULTI_COMPILE POLICY OK",
    "no timing threshold", "no CI timing assertion",
)
K20_RECORD_TOKENS = (
    "talma_k20", "talma_k19", "tiers/talma_k19/", "copy identity 67/67",
    "67 pinned sha256 rows", "73 previous retained tiers", "71 files",
    "current/OWNERSHIP_RELEASE.md",
    "current/test/k20_growth_ownership.talma",
    "current/test/k20_growth_release.py",
    "current/test/k20_growth_policy.py", "K20 GROWTH POLICY OK",
    "K20a", "K20b", "K20c", "K20d",
    "3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667",
    "1351978",
    "70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240",
    "clif_A == clif_B == clif_C == current/frozen.clif",
    "clif_A != clif_B", "1350580",
    "8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92",
    "base-only source allowlist", "F049", "F070", "carried",
    "T-C3", "not met", "no target is marked met",
    "F079", "closure:3", "rows=79",
    "LICENSE POLICY OK", "BUFFER RELEASE POLICY OK",
    "MULTI_COMPILE POLICY OK", "no timing threshold",
    "no CI timing assertion",
)

K21_CORE_TOKENS = (
    "talma_k21", "talma_k20", "tiers/talma_k20/", "copy identity 71/71",
    "71 pinned sha256 rows", "74 previous retained tiers", "73 files",
    "18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `src/compiler.talma`)",
    "the other 16 modules are byte-identical to `tiers/talma_k20/`",
    "current/OWNERSHIP_RELEASE.md",
    "current/test/k21_release.py",
    "current/test/k21_release_policy.py",
    "K21 RELEASE POLICY OK",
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
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "16491", "63 errors from 5 contexts", "OUTCOME T-C3=not met",
    "0.185792", "0.171022", "-7.95%", "+16765.45%", "self-compile free",
    "F049", "F070", "carried", "F079", "resolved", "closure:3", "rows=79",
    "K21a", "K21b", "K21c", "K21d",
    "LICENSE POLICY OK", "BUFFER RELEASE POLICY OK", "MULTI_COMPILE POLICY OK",
    "no timing threshold", "no CI timing assertion",
    "no target is marked met",
)
K21_MILESTONE_TOKENS = K21_CORE_TOKENS
K21_BASELINE_SECTIONS = (
    "## talma_k21 output and source-buffer release baseline",
)
K21_BASELINE_TOKENS = K21_CORE_TOKENS
K21_PROGRESS_SECTIONS = (
    "## talma_k21 output and source-buffer release outcomes",
)
K21_PROGRESS_TOKENS = K21_CORE_TOKENS
K21_RECORD_TOKENS = K21_CORE_TOKENS

K22_CORE_TOKENS = (
    "talma_k22", "tiers/talma_k21/", "copy identity 73/73",
    "73 pinned sha256 rows", "76 files",
    "current/INVALID_READ_TRIAGE.md",
    "current/test/k22_valgrind_triage.py",
    "current/test/k22_valgrind_policy.py",
    "K22 VALGRIND TRIAGE OK", "K22 INVALID READ POLICY OK",
    "1357044",
    "c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0",
    "30772 errors from 52 contexts", "30811 errors from 52 contexts",
    "0 errors from 0 contexts", "63 errors from 5 contexts",
    "2478444", "9296", "2469148", "89205616",
    "3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790",
    "OUTCOME T-C3=not met", "no target is marked met",
)
K23_CORE_TOKENS = (
    "talma_k23", "tiers/talma_k22/", "copy identity 76/76",
    "76 pinned sha256 rows", "76 retained tiers", "78 files",
    "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/test/k23_heap_classification.py",
    "K23 HEAP CLASSIFICATION OK", "K23 HEAP CLASSIFICATION FAIL",
    "0 changed compiler-source files", "unchanged seed",
    "1357044",
    "c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0",
    "12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7",
    "1355646",
    "618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334",
    "2478444", "9296", "2469148", "89205616", "7689232", "81516384",
    "69 size classes", "168 caller symbols",
    "unknown_blocks=0 unknown_bytes=0",
    "377239", "14857960", "2091909", "66658424",
    "18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)",
    "F049", "F070", "carried", "F079", "resolved",
    "closure:3", "rows=79", "OUTCOME T-C3=not met",
    "no target is marked met", "no timing threshold",
    "no CI timing assertion", "K23a", "K23b", "K23c", "K23d",
)
K24_CORE_TOKENS = (
    "talma_k24", "tiers/talma_k23/", "copy identity 78/78",
    "78 pinned sha256 rows", "77 retained tiers", "80 files",
    "current/test/k24_release.py", "current/test/k24_release_policy.py",
    "K24 RELEASE OK", "K24 RELEASE POLICY OK",
    "current/OWNERSHIP_RELEASE.md", "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/MULTI_COMPILE_BASELINE.md", "current/COMPILER_BENCHMARK.md",
    "2 changed compiler-source files",
    "18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)",
    "1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16",
    "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c",
    "1358090",
    "7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1",
    "1356692",
    "a817571dc7029dbf1020e0d3d21680c7f650cb6a0243a8cba1b56162ff91b7ee",
    "vt_tables", "D$$cmp_2ftypes$$vEntry",
    "55 blocks", "3080 bytes", "0 blocks / 0 bytes",
    "2478444", "9296", "2469148", "89205616", "7689232", "81516384",
    "2480936", "9354", "2471582", "89288864", "7692632", "81596232",
    "21 errors from 5 contexts", "30811 errors from 52 contexts",
    "0 errors from 0 contexts",
    "candidate 2 slice 2", "non-escaping transient builders",
    "explicitly deferred", "remaining-debt note",
    "candidate 3 root-drop implementation has not started",
    "0.189606", "0.172033", "-9.27%", "+16907.27%", "self-compile free",
    "OUTCOME T-C3=not met", "no target is marked met",
    "F049", "F070", "carried", "F079", "resolved",
    "closure:3", "rows=79", "no timing threshold",
    "no CI timing assertion", "K24a", "K24b", "K24c", "K24d",
)
K25_CORE_TOKENS = (
    "talma_k25", "tiers/talma_k24/", "copy identity 80/80",
    "80 pinned sha256 rows", "78 retained tiers", "82 files",
    "current/test/k25_release.py", "current/test/k25_release_policy.py",
    "K25 RELEASE OK", "K25 RELEASE POLICY OK",
    "current/OWNERSHIP_RELEASE.md", "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/MULTI_COMPILE_BASELINE.md", "current/COMPILER_BENCHMARK.md",
    "2 changed compiler-source files",
    "18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)",
    "current/lib/cmp/borrow.talma",
    "819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a",
    "current/lib/cmp/rc.talma",
    "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
    "1359508",
    "a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90",
    "1358110",
    "23dcf2ed27a6fbc4694690b6b6fe2f4a605cdd8284df1366add0dfc6c5befd85",
    "borrow_reuse_tables", "borrowSigEntry", "buildBorrowSigsZero",
    "sortBorrowSigs", "freeBorrowSigs", "freeBorrowSigsGo",
    "1221/39072", "1131/30184", "1/9768", "1223/39136", "1133/30216",
    "1/9784", "2353/79024", "2357/79136", "2356/69352",
    "0 blocks / 0 bytes",
    "2480936", "9354", "2471582", "89288864", "7692632", "81596232",
    "2484236", "11714", "2472522", "89395592", "7771896", "81623696",
    "11707", "2469229", "7771656", "81517208",
    "9357", "2474879", "7692760", "81702832",
    "48", "1432", "47", "1200", "232", "29", "272",
    "21 errors from 5 contexts", "30811 errors from 52 contexts",
    "0 errors from 0 contexts", "281822", "100 contexts",
    "leak-check trigger", "--leak-check=no", "raw_buf_list",
    "stale element pointers",
    "single-input limitation", "current/test/k14_select_probe.talma",
    "candidate 2 slice 2", "non-escaping transient builders",
    "explicitly deferred", "remaining-debt note",
    "candidate 3 root-drop implementation has not started",
    "0.196529", "0.179630", "-8.60%", "+21198.18%", "self-compile free",
    "OUTCOME T-C3=not met", "no target is marked met",
    "F049", "F070", "carried", "F079", "resolved",
    "closure:3", "rows=79", "no timing threshold",
    "no CI timing assertion", "K25a", "K25b", "K25c", "K25d",
)
K25_MILESTONE_TOKENS = K25_CORE_TOKENS
K25_BASELINE_TOKENS = K25_CORE_TOKENS
K25_PROGRESS_TOKENS = K25_CORE_TOKENS
K25_RECORD_TOKENS = K25_CORE_TOKENS
K26_CORE_TOKENS = (
    "talma_k26", "tiers/talma_k25/", "copy identity 82/82",
    "82 pinned sha256 rows", "79 retained tiers", "84 files",
    "current/test/k26_release.py", "current/test/k26_release_policy.py",
    "K26 RELEASE OK", "K26 RELEASE POLICY OK",
    "current/OWNERSHIP_RELEASE.md", "current/LIVE_HEAP_CLASSIFICATION.md",
    "current/MULTI_COMPILE_BASELINE.md", "current/COMPILER_BENCHMARK.md",
    "1 changed compiler-source file",
    "18 `current/lib/cmp/*.talma` modules",
    "17 `current/lib/cmp/*.talma` modules",
    "19 compiler source files",
    "current/lib/cmp/borrow.talma",
    "1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77",
    "current/lib/cmp/rc.talma",
    "ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0",
    "current/src/compiler.talma",
    "b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c",
    "1359822",
    "eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed",
    "1358424",
    "fbfbd1d699c7b954f92f3dce0718dafdfc300201eb0f5a878568e689238db861",
    "193455/5749512", "7365/2074176", "193544/5742432", "7364/2057792",
    "2484236", "11714", "2472522", "89395592", "7771896", "81623696",
    "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
    "2472518", "2473501",
    "4/26216", "2/16408", "2/9808", "4/536", "2/280", "2/256",
    "0 blocks / 0 bytes",
    "2446", "3 contexts",
    "21 errors from 5 contexts", "30811 errors from 52 contexts",
    "0 errors from 0 contexts",
    "leak-check trigger", "--leak-check=no",
    "raw_buf_list", "stale element pointers",
    "`raw_buf_list` process-lifetime owner contract",
    "single-input limitation", "current/test/k14_select_probe.talma",
    "fault_per_cycle_malloc_equality=yes",
    "candidate 2 slice 2", "non-escaping transient builders",
    "escape analysis", "explicitly deferred", "remaining-debt note",
    "candidate 3 root-drop implementation has not started",
    "0.193663", "0.177332", "-8.43%", "+21205.45%", "self-compile free",
    "OUTCOME T-C3=not met", "no target is marked met",
    "F049", "F070", "carried", "F079", "resolved",
    "closure:3", "rows=79", "no timing threshold",
    "no CI timing assertion", "K26a", "K26b", "K26c", "K26d",
)
K26_MILESTONE_TOKENS = K26_CORE_TOKENS
K26_BASELINE_TOKENS = K26_CORE_TOKENS
K26_PROGRESS_TOKENS = K26_CORE_TOKENS
K26_RECORD_TOKENS = K26_CORE_TOKENS
K27_CORE_TOKENS = (
    'talma_k27', 'tiers/talma_k26/', 'copy identity 84/84', '84 pinned sha256 rows',
    '80 retained tiers', '86 files', '1 changed compiler-source file',
    '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules',
    '19 compiler source files', 'current/lib/cmp/loader.talma',
    '23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7',
    'current/lib/cmp/base.talma',
    'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54',
    'current/lib/cmp/borrow.talma',
    '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77',
    'current/lib/cmp/rc.talma',
    'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0',
    'current/src/compiler.talma',
    'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c',
    'current/test/k27_release.py', 'current/test/k27_release_policy.py',
    'K27 RELEASE OK', 'K27 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md', '1359982',
    '7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c', '1358584',
    'f64b5b742e90f93144fa2711b21f0d31ab41414d42b0ff7fecbbfa30704bab5e', '2485215',
    '11718', '2473497', '89426544', '7798112', '81628432', '2486446', '11738', '2474708',
    '89470584', '7798448', '81672136', '11737', '2473478', '7798416', '81628128',
    '11719', '2474727', '7798144', '81672440', 'readAllGo', '19/304', '0/0', '1/16',
    '0 blocks / 0 bytes', 'source_output_released',
    '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441', '19/2',
    '38/4', '21 errors from 5 contexts', '30811 errors from 52 contexts',
    '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'raw_buf_list',
    'loader_records', 'stale element pointers',
    '`raw_buf_list` process-lifetime owner contract', 'single-input limitation',
    'current/test/k14_select_probe.talma', 'fault_per_cycle_malloc_equality=yes',
    'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis',
    'explicitly deferred', 'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'benchmark host-row follow-up', '/proc/loadavg', 'scaling_cur_freq', '/proc/cpuinfo',
    '0.189790', '0.171655', '-9.56%', '+21241.82%', 'self-compile free',
    'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049',
    'F070', 'carried', 'F079', 'resolved', 'K27a', 'K27b', 'K27c', 'K27d',
    'no timing threshold', 'no CI timing assertion',
)
K28_CORE_TOKENS = (
    'talma_k28',
    'tiers/talma_k27/',
    'copy identity 86/86',
    '86 pinned sha256 rows',
    '81 retained tiers',
    '88 files',
    '1 changed compiler-source file',
    '18 `current/lib/cmp/*.talma` modules',
    '17 `current/lib/cmp/*.talma` modules',
    '19 compiler source files',
    'current/lib/cmp/loader.talma',
    '399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728',
    'current/lib/cmp/base.talma',
    'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54',
    'current/lib/cmp/borrow.talma',
    '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77',
    'current/lib/cmp/rc.talma',
    'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0',
    'current/src/compiler.talma',
    'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c',
    'current/test/k28_release.py',
    'current/test/k28_release_policy.py',
    'K28 RELEASE OK',
    'K28 RELEASE POLICY OK',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md',
    '1360245',
    'fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7',
    '1358847',
    'b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5',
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
    '11775',
    '2474671',
    '7799336',
    '81671248',
    '11740',
    '2476408',
    '7798608',
    '81734104',
    'mlTryReadZ',
    'mlLoadProgram',
    '37/888',
    '0/0',
    '19/456',
    '18/432',
    '1/24',
    '0 blocks / 0 bytes',
    'loader_records',
    'raw_buf_list',
    'stale element pointers',
    '`raw_buf_list` process-lifetime owner contract',
    '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985',
    '15441',
    '19/2',
    '38/6',
    '21 errors from 5 contexts',
    '30811 errors from 52 contexts',
    '0 errors from 0 contexts',
    'leak-check trigger',
    '--leak-check=no',
    'single-input limitation',
    'current/test/k14_select_probe.talma',
    'fault_per_cycle_malloc_equality=yes',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    '0.188849',
    '0.172731',
    '-8.53%',
    '+21312.73%',
    'self-compile free',
    'OUTCOME T-C3=not met',
    'no target is marked met',
    'rows=79',
    'closure:3',
    'F049',
    'F070',
    'carried',
    'F079',
    'resolved',
    'K28a',
    'K28b',
    'K28c',
    'K28d',
    'no timing threshold',
    'no CI timing assertion',
)
K28_MILESTONE_TOKENS = K28_CORE_TOKENS
K29_CORE_TOKENS = (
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
)
K29_MILESTONE_TOKENS = K29_CORE_TOKENS
K30_CORE_TOKENS = ('talma_k30', 'tiers/talma_k29/', 'copy identity 90/90', '90 pinned sha256 rows', '83 retained tiers', '92 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', 'b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k30_release.py', 'current/test/k30_release_policy.py', 'K30 RELEASE OK', 'K30 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1360269', '0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75', '1358871', 'f414c481c329734b1212c1f164736141a07094ccb5de94064d1a0a03ac8b0628', '2488148', '11777', '2476371', '89532712', '7799496', '81733216', '2489044', '11796', '2477248', '89567160', '7799800', '81767360', '2476352', '81732912', '2477267', '81767664', 'mlLoadModule', 'mlLoadProgram', '19/304', '0/0', '1/16', '18/288', '0 blocks / 0 bytes', 'loader_records', 'raw_buf_list', 'stale element pointers', '`raw_buf_list` process-lifetime owner contract', '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441', '19/2', '38/6', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', '0.188042', '0.170889', '-9.12%', '+21347.27%', 'self-compile free', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K30a', 'K30b', 'K30c', 'K30d', 'bounded parallel doc-policy group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion')
K30_MILESTONE_TOKENS = K30_CORE_TOKENS
K30_BASELINE_TOKENS = K30_CORE_TOKENS
K30_PROGRESS_TOKENS = K30_CORE_TOKENS
K30_RECORD_TOKENS = K30_CORE_TOKENS

K29_BASELINE_TOKENS = K29_CORE_TOKENS
K29_PROGRESS_TOKENS = K29_CORE_TOKENS
K29_RECORD_TOKENS = K29_CORE_TOKENS
K28_BASELINE_TOKENS = K28_CORE_TOKENS
K28_PROGRESS_TOKENS = K28_CORE_TOKENS
K28_RECORD_TOKENS = K28_CORE_TOKENS
K27_MILESTONE_TOKENS = K27_CORE_TOKENS
K27_BASELINE_TOKENS = K27_CORE_TOKENS
K27_PROGRESS_TOKENS = K27_CORE_TOKENS
K27_RECORD_TOKENS = K27_CORE_TOKENS
K24_MILESTONE_TOKENS = K24_CORE_TOKENS
K24_BASELINE_TOKENS = K24_CORE_TOKENS
K24_PROGRESS_TOKENS = K24_CORE_TOKENS
K24_RECORD_TOKENS = K24_CORE_TOKENS
K22_MILESTONE_TOKENS = K22_CORE_TOKENS
K22_BASELINE_TOKENS = K22_CORE_TOKENS
K22_PROGRESS_TOKENS = K22_CORE_TOKENS
K22_RECORD_TOKENS = K22_CORE_TOKENS
K23_MILESTONE_TOKENS = K23_CORE_TOKENS
K23_BASELINE_TOKENS = K23_CORE_TOKENS
K23_PROGRESS_TOKENS = K23_CORE_TOKENS
K23_RECORD_TOKENS = K23_CORE_TOKENS
K16_BASELINE_SECTIONS = (
    "## talma_k16 ownership temporary closure baseline",
)
K16_PROGRESS_SECTIONS = (
    "## talma_k16 summary",
    "## talma_k16 conditions and commands",
    "## talma_k16 compiler fixed point and source allowlist",
    "## talma_k16 before and after compiler self-compile measurements",
    "## talma_k16 target outcomes",
    "## talma_k16 probe, helper, and instrument evidence",
    "## talma_k16 fire-on-fault and gate evidence",
    "## talma_k16 remaining gaps and next step",
    "## talma_k16 non-claims",
)

BASELINE_SECTIONS = (
    "# Pre-application performance baseline measurement record",
    "## At a glance",
    "## Conditions",
    "## Commands and frozen records",
    "## Workload baseline",
    "### literal_search",
    "### dir_walk",
    "### json_filter",
    "### expr_interp",
    "### sort_map",
    "## talma_k11 leaf-call inlining baseline",
    "## Compiler self-compile baseline",
    "## Post-change compiler baseline",
    "## talma_k9 post-change compiler baseline",
    "## talma_k10 dir_walk baseline",
    "## Extended dir_walk baseline",
    "## Instrument limits",
    "## Non-claims",
    "## talma_k12 pure-argument inlining baseline",
    "## talma_k13 masked byte-load peephole baseline",
    "## talma_k14 branchless select lowering baseline",
) + K16_BASELINE_SECTIONS + K17_BASELINE_SECTIONS + K18_BASELINE_SECTIONS + K19_BASELINE_SECTIONS + K20_BASELINE_SECTIONS + K21_BASELINE_SECTIONS
BASELINE_TOKENS = (
    "docs/PERFORMANCE_MILESTONE.md", "talma_k7", "talma_k6",
    "hakim-linux", "Linux 7.3.8-378.current",
    "AMD Ryzen 9 9950X3D 16-Core Processor", "32",
    "Solus 4.9 Serenity", "gcc (Solus) 15.2.1 20260604",
    "rustc 1.99.1", "3.14.11", "current/frozen.clif", "1277522",
    "4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8",
    "current/src/compiler.talma",
    "e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b",
    "4 GB vmem", "32 GB vmem", "60 s", "N=9", "N=21", "one warm-up",
    "quiet check", "empty-process floor", "0.001524", "0.001869",
    "0.000594", "0.000775", "min", "median", "variance", "peak RSS",
    "Ratios", "output equality", "cmp` exit 0",
    "benchmarks/workloads/run.sh --seed current/frozen.clif",
    "benchmarks/compiler/run.sh --seed current/frozen.clif",
    "/tmp/talma_k7_ext_dirwalk.py",
    "34650d82e9eabeb99c0b393bcb6a9637ecaffe6f88e9e520b216c88dd96f582d",
    "frozen and were not rewritten",
    "arcs/closure/ARC-PROPOSAL.md", "arcs/closure/ARC-AMENDMENT.md",
    "benchmarks/workloads/RESULTS.md",
    "benchmarks/workloads/dir_walk/dir_walk.talma",
    "benchmarks/compiler/RESULTS.md",
    "3f98a657601d7d3051f2a004507555c41cad8b7ccea368b7d52e1c72612cff35",
    "8da9be3b5810c97dd612a0ec8127f767b4030b5c029828f8f3ebfd05f00879a8",
    "10240e074d43dfe69503d957e55c0a28915c2c01b3cf6e1eaa6b3261e3256d7e",
    "03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7",
    "4053e87d97bef6d9d24f1ada7e83c451981a4293b6ef0bdf82e3a482b67c793b",
    "0.465266", "0.031886", "0.264774", "0.214826", "0.415175",
    "0.765880", "158624", "3849383", "3849328", "119980344",
    "0.020448", "0.011302", "0.010797", "0.012367", "1.89x", "1.65x",
    "251496", "16684", "107300", "501504", "26440",
    "16384 40 802777", "a{i % 3}", "No target", "No performance improvement is claimed",
    "No timing value", "no CI job gains a timing assertion",
    "F079", "rows=79", "closure=3", "seven `talma_k6` rows stay resolved",
    "bdu", "bfd", "bjq", "bgrep", "Instrument limits",
    "cannot separate", "no phase attribution", "interposer",
    "filesystem and page-cache sensitive",
    "## Post-change compiler baseline", "tiers/talma_k7/frozen.clif",
    "1278610", "fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c",
    "0.765946", "156992", "3856972", "3856917", "120198960",
    "0.716012", "0.715829", "0.716514", "5.991e-08", "109680",
    "2308582", "2308527", "83115760", "0.001856",
    "5599a4d0bde97f0157f7ff36d24e835d59726f0ed282d10320f2de54f39fcda4",
    "2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381",
    "ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160",
    "f497c18b647578abe560d8728ea16a4d21603ea8707b315fdc31af88bd886dc3",
    "docs/PERFORMANCE_PROGRESS.md",
    "talma_k9", "tiers/talma_k8/frozen.clif", "1281727",
    "41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e",
    "0.615349", "0.214759", "0.214512", "0.214906", "1.127e-08",
    "0.615107", "0.615028", "0.615267", "7.216e-09", "110716", "110696", "110460",
    "2320927", "2320872", "83488752", "0.001781",
    "e44d65dddcf23e642ad0566665108ee2195897fcdd00db848ddf08d46e2b06f5",
    "talma_k10", "459a619c32fdbaac05dbba304fa39a6b7ac9065e", "tiers/talma_k9/",
    "48 files", "copy identity 48/48", "64 previous retained tiers", "49 files",
    "current/test/k10_dir_walk_probe.talma",
    "stdlib/lib/std/dir.talma", "stdlib/lib/std/path.talma", "stdlib/lib/std/stat.talma",
    "0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553",
    "8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667",
    "8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392",
    "c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0",
    "2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e",
    "aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd",
    "0.032215", "0.016018", "0.016098", "0.016028", "0.016100", "0.016090",
    "0.032218", "0.016682", "0.016084", "0.016363", "0.016052", "0.015843",
    "0.016086", "0.015900", "0.001811", "0.001783", "0.001805", "0.001851",
    "16304", "16456", "15736", "15540", "9.01x", "9.23x", "17.85x",
    "0.001828", "0.018510", "T-W2", "T-D1", "T-D2", "T-D3",
    "K10a", "K10b", "K10c", "K10d", "no CI timing assertion",
    "talma_k11", "7b427439cc472341db1d8dc7f2539a58822cee54", "tiers/talma_k10/",
    "49 files", "copy identity 49/49", "65 previous retained tiers", "50 files",
    "1312916", "17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894",
    "current/test/k11_inline_probe.talma", "current/src/compiler.talma",
    "current/lib/cmp/unroll.talma",
    "04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212",
    "6e82ec9c22092e514704e68fa6609c5ecb4e59930f859dbd4a06f45ede7065a9",
    "post-RC leaf-call inlining", "T-W1", "K11a", "K11b", "K11c", "K11d",
    "clif_A != clif_B", "no CI timing assertion",
    'talma_k12',
    'd388143b599c0ef8922b3378672e9abf3438f56e',
    'tiers/talma_k11/',
    '50 files',
    'copy identity 50/50',
    '66 previous retained tiers',
    '51 files',
    '1324308',
    '4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3',
    '17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894',
    '1312916',
    'current/test/k12_inline_probe.talma',
    'current/lib/cmp/unroll.talma',
    'ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5',
    'single-use pure-argument',
    'T-W4',
    'T-W3',
    'K12a',
    'K12b',
    'K12c',
    'K12d',
    'clif_A != clif_B',
    'no CI timing assertion',
    '0.214865',
    '0.214888',
    '0.164616',
    '0.114805',
    '0.314915',
    '0.016102',
    '0.016103',
    '0.016050',
    '0.016113',
    '8.89x',
    '8.86x',
    '0.002087',
    '0.018200',
    '0.214790',
    '0.214823',
    '2427910',
    '2429000',
    '2427855',
    '2428945',
    '87060280',
    '87088224',
    '116432',
    '57883',
    '57877',
    '2089656',
    '2089352',
    '70 errors from 14 contexts',
    '74 errors from 14 contexts',
    '133 errors from 17 contexts',
    '1323178',
    '4fa70ef5f03c4cf43d1d486a2cca0dc90c28fd7f2d210034a0851a3405166975',
    'Instrument-correction note',
    'blocking `Popen` wait',
    'one-shot 60 s `SIGALRM` watchdog',
    'no timeout polling',
    '0.1667',
    '0.2027',
    '0.186682',
    '0.138698',
    '0.085256',
    '0.273971',
    '0.185182',
    '0.188528',
    '0.011416',
    '0.011506',
    '14.04x',
    '13.99x',
    'talma_k13',
    'e351501538f23155b84202b3fb65e4f940d20a43',
    'tiers/talma_k12/',
    '51 files',
    'copy identity 51/51',
    '67 previous retained tiers',
    '52 files',
    '1324308',
    '4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3',
    '1327650',
    'ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a',
    'current/test/k13_byte_mask_probe.talma',
    'current/lib/cmp/emit.talma',
    'current/lib/cmp/bytes.talma',
    '59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b',
    '6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517',
    'current/src/compiler.talma',
    '04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212',
    'masked byte-load peephole',
    'K13a',
    'K13b',
    'K13c',
    'K13d',
    'clif_A != clif_B',
    '1328552',
    '1d890abe0107e87c009614a247730d5d1a133cfafc8ef433bc8d7078480594fd',
    'T-W1',
    'T-W3',
    'T-W5',
    '0.160059',
    '1.76x',
    '0.81x',
    '0.186682',
    '2.04x',
    '0.140290',
    '2.79x',
    '0.277455',
    '1.08x',
    '1.06x',
    '0.011706',
    '13.73x',
    '0.182140',
    '0.184092',
    '11360',
    '69b2477a19a236ab71c318439ca75dfead46b29e937d9f43f0bef356ebebff99',
    '10358',
    '21aead14aaafe14ad6bc2cc404463e00777e8673be4ddcde40e665707b2c1076',
    'talma_k14',
    'f25418a9b84b75246e45baef16e42c952beddbc8',
    '7bd8885e94fa6da219506120473cdc637c6648e9',
    'tiers/talma_k13/',
    'copy identity 52/52',
    '68 previous retained tiers',
    '54 files',
    '1327650',
    'ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a',
    '1338739',
    '032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337',
    'current/test/k14_select_probe.talma',
    'current/test/license_policy.py',
    '2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a',
    'AGPL-3.0-only',
    'LICENSE POLICY OK',
    'current/lib/cmp/emit.talma',
    'current/lib/cmp/bytes.talma',
    '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    '468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d',
    'current/src/compiler.talma',
    '04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212',
    'branchless select lowering',
    'K14a',
    'K14b',
    'K14c',
    'K14d',
    'clif_A != clif_B',
    '1339587',
    '398a1d83be77710ac8d7bf36a88a33456a711cd7af12e8af70d0344d525da031',
    'T-W5',
    '0.183057',
    '0.71x',
    '0.70x',
    'T-W3',
    '0.141501',
    '1.99x',
    '2.81x',
    '0.011575',
    '14.30x',
    '0.186240',
    '0.185602',
    '16861',
    '54afc0ebcef271c06f5479afc5398c806a12be06160807ead00104464a164c7e',
    '16491',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790',
)

PROGRESS_SECTIONS = (
    "# Pre-application performance milestone progress record",
    "## Summary",
    "## Conditions and commands",
    "## Compiler fixed point and source allowlist",
    "## Before and after compiler self-compile measurements",
    "## Target outcomes",
    "## Probe, helper, and instrument evidence",
    "## Fire-on-fault and gate evidence",
    "## talma_k11 rejected pre-RC design",
    "## Remaining gaps and next step",
    "## Non-claims",
    "## talma_k12 summary",
    "## talma_k12 conditions and commands",
    "## talma_k12 compiler fixed point and source allowlist",
    "## talma_k12 before and after compiler self-compile measurements",
    "## talma_k12 target outcomes",
    "## talma_k12 probe, helper, and instrument evidence",
    "## talma_k12 fire-on-fault and gate evidence",
    "## talma_k12 remaining gaps and next step",
    "## talma_k12 non-claims",
    "## talma_k13 summary",
    "## talma_k13 conditions and commands",
    "## talma_k13 compiler fixed point and source allowlist",
    "## talma_k13 before and after compiler self-compile measurements",
    "## talma_k13 target outcomes",
    "## talma_k13 probe, helper, and instrument evidence",
    "## talma_k13 fire-on-fault and gate evidence",
    "## talma_k13 remaining gaps and next step",
    "## talma_k13 non-claims",
    "## talma_k14 summary",
    "## talma_k14 conditions and commands",
    "## talma_k14 compiler fixed point and source allowlist",
    "## talma_k14 before and after compiler self-compile measurements",
    "## talma_k14 target outcomes",
    "## talma_k14 probe, helper, and instrument evidence",
    "## talma_k14 fire-on-fault and gate evidence",
    "## talma_k14 remaining gaps and next step",
    "## talma_k14 non-claims",
) + K16_PROGRESS_SECTIONS + K17_PROGRESS_SECTIONS + K18_PROGRESS_SECTIONS + K19_PROGRESS_SECTIONS + K20_PROGRESS_SECTIONS + K21_PROGRESS_SECTIONS
PROGRESS_TOKENS = (
    "talma_k8", "0cb5ed7fc8173d9a7a61b6e67e2e12114481416e",
    "tiers/talma_k7/frozen.clif", "1277522",
    "4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8",
    "current/frozen.clif", "1278610",
    "fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c",
    "5599a4d0bde97f0157f7ff36d24e835d59726f0ed282d10320f2de54f39fcda4",
    "2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381",
    "ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160",
    "e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b",
    "current/test/k8_compiler_probe.talma", "K8 PROBE\\n",
    "4f1268fc5931f4e77197a81bcc3d0704a143ca6cce800d21ca320b9cb42fac28",
    "31434", "17881", "980624", "655216",
    "0.765880", "0.765946", "0.716012", "0.715829", "0.716514",
    "0.550", "0.166012", "109680", "140000", "83115760", "100000000",
    "2308527", "3849328", "1000", "3600000",
    "F049", "F070", "process-lifetime", "Owner", "Trigger",
    "Closure criterion", "not met", "met", "T-C1", "T-C2", "T-C3", "T-C4",
    "T-C5", "K8a", "K8b", "K8c", "K8d",
    "current/test/dir_walk_extended.py",
    "bbc12fe4fc957181fd84aaab38efa7fd4b0cce5b68eb7cce7fda75a522765167",
    "N=21", "16384 40 802777", "ERROR SUMMARY: 0 errors",
    "51 errors from 12 contexts", "host skip", "workloads=5 sizes=3",
    "No timing threshold is asserted", "no CI job", "no new primitive",
    "talma_k9", "f18a2f7d55120df8db69815e7fc100cdcaa9dfee",
    "tiers/talma_k8/frozen.clif", "1281727",
    "41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e",
    "d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6",
    "afb0b2e268fffa715656e14a9bdaec0c3a886cbea73cea6437b88a86b4b48b79",
    "daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711",
    "26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb",
    "current/test/k9_compiler_probe.talma", "K9 PROBE\\n",
    "0.615349", "0.214759", "0.214512", "0.214906", "1.127e-08",
    "110716", "110696", "83488752", "2320927", "2320872", "0.550", "140000",
    "100000000", "2320872", "K9a", "K9b", "K9c", "K9d",
    "175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0",
    "133 errors from 17 contexts",
    "talma_k10", "459a619c32fdbaac05dbba304fa39a6b7ac9065e", "tiers/talma_k9/",
    "48 files", "copy identity 48/48", "64 previous retained tiers", "49 files",
    "current/test/k10_dir_walk_probe.talma",
    "9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82",
    "8f7987af13e5593f3a10a447931e9dd87a3c138b366b2e1eaeab34354ae1c417",
    "97489", "162802", "162801", "5800152", "4 allocs", "4 frees",
    "ERROR SUMMARY: 0 errors from 0 contexts",
    "stdlib/lib/std/dir.talma", "stdlib/lib/std/path.talma", "stdlib/lib/std/stat.talma",
    "c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0",
    "2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e",
    "aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd",
    "0.032215", "0.016018", "0.016098", "0.016028", "0.016100", "0.016090",
    "0.032218", "0.016682", "0.016084", "0.016363", "0.016052", "0.015843",
    "0.016086", "0.015900", "0.001811", "0.001783", "0.001805", "0.001851",
    "16304", "16456", "15736", "15540", "9.01x", "9.23x", "17.85x",
    "0.001828", "0.018510", "T-W2", "T-D1", "T-D2", "T-D3",
    "K10a", "K10b", "K10c", "K10d", "not met", "met",
    "pathCopyRange", "dirOpen", "compiler-binary host skip",
    "talma_k11", "tiers/talma_k10/", "49 files", "copy identity 49/49",
    "65 previous retained tiers", "50 files", "1312916",
    "17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894",
    "current/test/k11_inline_probe.talma",
    "current/src/compiler.talma", "current/lib/cmp/unroll.talma",
    "04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212",
    "6e82ec9c22092e514704e68fa6609c5ecb4e59930f859dbd4a06f45ede7065a9",
    "post-RC leaf-call inlining", "1330267",
    "5453c9124c2ea55886fc985d6b701f2f46ced27be0841c6565dbe9f5d54da8a8",
    "0.214863", "0.214869", "115664", "114044", "2412694", "2403322",
    "2412639", "2403267", "86585808", "86154808",
    "0.214807", "0.214775", "0.164742", "0.314896", "0.016057", "0.016044",
    "1.87x", "3.33x", "1.44x", "1.19x", "8.88x",
    "K11a", "K11b", "K11c", "K11d", "T-W1", "T-W3", "T-W4", "T-W5",
    "clif_A != clif_B", "placeDeadDrop", "paramDropOwned", "crwDefns",
    "applyI64Fn", "FnType", "tcCallIndirect", "Invalid read of size 4",
    "11 errors/5 contexts", "10/4", "callee expression is not a function type",
    "k2 precedent", "rejected-design", "compiler/RC ownership tier",
    "pre-RC", "post-RC", "talma_k11 rejected pre-RC design",
    "55660/1/55659/2006360", "55791/1/55790/2016472",
    "9827656af9d5c64bc955157621f064f96d6ebecb399b6ebbb2e91d0c8dfd620a",
    "5e04fe03d0758a59854cc5c7588e14310d65fe46a7919bf1191ace7f09b570bc",
    "74 errors from 14 contexts", "scanGo",
    'talma_k12',
    'd388143b599c0ef8922b3378672e9abf3438f56e',
    'tiers/talma_k11/',
    '50 files',
    'copy identity 50/50',
    '66 previous retained tiers',
    '51 files',
    '1312916',
    '17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894',
    '1324308',
    '4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3',
    'current/test/k12_inline_probe.talma',
    'current/lib/cmp/unroll.talma',
    'ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5',
    'current/src/compiler.talma',
    '04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212',
    'single-use pure-argument',
    'K12a',
    'K12b',
    'K12c',
    'K12d',
    'clif_A != clif_B',
    'T-W4',
    'T-W3',
    '1323178',
    '4fa70ef5f03c4cf43d1d486a2cca0dc90c28fd7f2d210034a0851a3405166975',
    '0.214790',
    '0.214823',
    '116432',
    '2427910',
    '2429000',
    '2427855',
    '2428945',
    '87060280',
    '87088224',
    '0.214865',
    '0.214888',
    '0.214741',
    '0.164616',
    '0.164866',
    '0.114805',
    '0.315282',
    '0.314915',
    '0.016102',
    '0.016103',
    '0.016050',
    '0.016113',
    '8.89x',
    '8.86x',
    '0.001805',
    '0.001820',
    '0.084616',
    '0.034915',
    '0.002087',
    '0.018200',
    '57883',
    '57877',
    '2089656',
    '2089352',
    '70 errors from 14 contexts',
    '74 errors from 14 contexts',
    '133 errors from 17 contexts',
    '29027',
    '28913',
    'd9fc33ffbd7a2f4edcefd15421421387c10eb46201697a87b3412329c6a70d49',
    '8b4fe1842a8dd0367338dffe5211fbfd5d28a3910c147905bb800d083db0c370',
    'blocking `Popen` wait',
    'one-shot 60 s `SIGALRM` watchdog',
    'no timeout polling',
    'Instrument-correction note',
    '0.2139',
    '0.1667',
    '0.000862',
    '0.000813',
    '0.000822',
    '0.185182',
    '0.188528',
    '0.186682',
    '0.138698',
    '0.085256',
    '0.273971',
    '0.011662',
    '0.011416',
    '0.011506',
    '14.04x',
    '13.99x',
    '0.058698',
    '0.70x',
    '1.26x',
    '0.0046x',
    '0.04x',
    '0.02x',
    'talma_k13',
    'e351501538f23155b84202b3fb65e4f940d20a43',
    'tiers/talma_k12/',
    '51 files',
    'copy identity 51/51',
    '67 previous retained tiers',
    '52 files',
    '1324308',
    '4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3',
    '1327650',
    'ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a',
    'current/test/k13_byte_mask_probe.talma',
    'current/lib/cmp/emit.talma',
    'current/lib/cmp/bytes.talma',
    '59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b',
    '6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517',
    'current/src/compiler.talma',
    '04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212',
    'masked byte-load peephole',
    'K13a',
    'K13b',
    'K13c',
    'K13d',
    'clif_A != clif_B',
    '1328552',
    '1d890abe0107e87c009614a247730d5d1a133cfafc8ef433bc8d7078480594fd',
    'T-W1',
    'T-W3',
    'T-W5',
    '0.160059',
    '1.76x',
    '0.81x',
    '0.186682',
    '2.04x',
    '0.140290',
    '2.79x',
    '0.277455',
    '1.08x',
    '1.06x',
    '0.011706',
    '13.73x',
    '0.182140',
    '0.184092',
    '11360',
    '69b2477a19a236ab71c318439ca75dfead46b29e937d9f43f0bef356ebebff99',
    '10358',
    '21aead14aaafe14ad6bc2cc404463e00777e8673be4ddcde40e665707b2c1076',
    'talma_k14',
    'f25418a9b84b75246e45baef16e42c952beddbc8',
    '7bd8885e94fa6da219506120473cdc637c6648e9',
    'tiers/talma_k13/',
    'copy identity 52/52',
    '68 previous retained tiers',
    '54 files',
    '1327650',
    'ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a',
    '1338739',
    '032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337',
    'current/test/k14_select_probe.talma',
    'current/test/license_policy.py',
    '2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a',
    'AGPL-3.0-only',
    'LICENSE POLICY OK',
    'current/lib/cmp/emit.talma',
    'current/lib/cmp/bytes.talma',
    '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    '468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d',
    'current/src/compiler.talma',
    '04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212',
    'branchless select lowering',
    'K14a',
    'K14b',
    'K14c',
    'K14d',
    'clif_A != clif_B',
    '1339587',
    '398a1d83be77710ac8d7bf36a88a33456a711cd7af12e8af70d0344d525da031',
    'T-W5',
    '0.183057',
    '0.71x',
    '0.70x',
    'T-W3',
    '0.141501',
    '1.99x',
    '2.81x',
    '0.011575',
    '14.30x',
    '0.186240',
    '0.185602',
    '16861',
    '54afc0ebcef271c06f5479afc5398c806a12be06160807ead00104464a164c7e',
    '16491',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790',
)
PROGRESS_OUTCOMES = {
    "T-C1": "met", "T-C2": "met", "T-C3": "not met",
    "T-C4": "not met", "T-C5": "met",
    "T-W1": "met", "T-W2": "met", "T-W3": "not met",
    "T-W4": "met", "T-W5": "met",
    "T-D1": "met", "T-D2": "met", "T-D3": "met",
}

RECORD_TOKENS = (
    "talma_k7", "tiers/talma_k6/", "44 files", "copy identity 44/44",
    "44/44", "61 previous retained tiers", "45 files",
    "current/test/milestone_policy.py",
    "docs/PERFORMANCE_MILESTONE.md", "docs/PERFORMANCE_BASELINE.md",
    "K7a", "K7b", "K7c", "K7d", "20/20", "seed delta 0", "1277522",
    "4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8",
    "0facd40edd2bea296cf62bb54cfbc51fac0d3d3b",
    "F079", "closure:3", "rows=79",
    "no timing threshold", "no performance improvement claim",
    "talma_k8", "tiers/talma_k7/", "copy identity 45/45", "45/45",
    "62 previous retained tiers", "47 files",
    "current/test/k8_compiler_probe.talma", "current/test/dir_walk_extended.py",
    "docs/PERFORMANCE_PROGRESS.md", "K8a", "K8b", "K8c", "K8d",
    "1278610", "fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c",
    "5599a4d0bde97f0157f7ff36d24e835d59726f0ed282d10320f2de54f39fcda4",
    "2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381",
    "ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160",
    "0.716012", "109680", "83115760", "T-C1", "T-C2", "T-C5",
    "56 previous retained tiers", "57 previous retained tiers",
    "58 previous retained tiers", "59 previous retained tiers",
    "60 previous retained tiers", "current/COMPILER_BENCHMARK.md",
    "no phase-2 tool claim",
    "talma_k9", "tiers/talma_k8/", "copy identity 47/47", "47/47",
    "63 previous retained tiers", "48 files",
    "current/test/k9_compiler_probe.talma",
    "K9a", "K9b", "K9c", "K9d",
    "1281727", "41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e",
    "d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6",
    "afb0b2e268fffa715656e14a9bdaec0c3a886cbea73cea6437b88a86b4b48b79",
    "daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711",
    "26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb",
    "0.214759", "110696", "83488752",
    "talma_k10", "tiers/talma_k9/", "48 files", "copy identity 48/48",
    "64 previous retained tiers", "49 files",
    "current/test/k10_dir_walk_probe.talma",
    "stdlib/lib/std/dir.talma", "stdlib/lib/std/path.talma", "stdlib/lib/std/stat.talma",
    "c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0",
    "2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e",
    "aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd",
    "K10a", "K10b", "K10c", "K10d", "459a619c32fdbaac05dbba304fa39a6b7ac9065e",
    "T-W2", "T-D1", "T-D2", "T-D3", "not met",
    "talma_k11", "tiers/talma_k10/", "49 files", "copy identity 49/49",
    "65 previous retained tiers", "50 files", "1312916",
    "17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894",
    "current/test/k11_inline_probe.talma", "current/src/compiler.talma",
    "current/lib/cmp/unroll.talma",
    "04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212",
    "6e82ec9c22092e514704e68fa6609c5ecb4e59930f859dbd4a06f45ede7065a9",
    "post-RC leaf-call inlining", "K11a", "K11b", "K11c", "K11d",
    "clif_A != clif_B", "T-W1", "applyI64Fn", "FnType", "tcCallIndirect",
    "rejected-design", "compiler/RC ownership tier", "pre-RC",
    'talma_k12',
    'd388143b599c0ef8922b3378672e9abf3438f56e',
    'tiers/talma_k11/',
    '50 files',
    'copy identity 50/50',
    '66 previous retained tiers',
    '51 files',
    '1312916',
    '17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894',
    '1324308',
    '4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3',
    'current/test/k12_inline_probe.talma',
    'current/lib/cmp/unroll.talma',
    'ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5',
    'current/src/compiler.talma',
    '04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212',
    'single-use pure-argument',
    'K12a',
    'K12b',
    'K12c',
    'K12d',
    'clif_A != clif_B',
    'T-W4',
    'T-W3',
    '1323178',
    '4fa70ef5f03c4cf43d1d486a2cca0dc90c28fd7f2d210034a0851a3405166975',
    'blocking `Popen` wait',
    'one-shot 60 s `SIGALRM` watchdog',
    'no timeout polling',
    '0.185182',
    '0.188528',
    '0.186682',
    '0.138698',
    '0.085256',
    '0.273971',
    '0.011416',
    '14.04x',
    '4fa70ef5f03c4cf43d1d486a2cca0dc90c28fd7f2d210034a0851a3405166975',
    '1323178',
    'talma_k13',
    'e351501538f23155b84202b3fb65e4f940d20a43',
    'tiers/talma_k12/',
    '51 files',
    'copy identity 51/51',
    '67 previous retained tiers',
    '52 files',
    '1324308',
    '4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3',
    '1327650',
    'ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a',
    'current/test/k13_byte_mask_probe.talma',
    'current/lib/cmp/emit.talma',
    'current/lib/cmp/bytes.talma',
    '59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b',
    '6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517',
    'current/src/compiler.talma',
    '04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212',
    'masked byte-load peephole',
    'K13a',
    'K13b',
    'K13c',
    'K13d',
    'clif_A != clif_B',
    '1328552',
    '1d890abe0107e87c009614a247730d5d1a133cfafc8ef433bc8d7078480594fd',
    'T-W1',
    'T-W3',
    'T-W5',
    '0.160059',
    '1.76x',
    '0.81x',
    '0.186682',
    '2.04x',
    '0.140290',
    '2.79x',
    '0.277455',
    '1.08x',
    '1.06x',
    '0.011706',
    '13.73x',
    '0.182140',
    '0.184092',
    '11360',
    '69b2477a19a236ab71c318439ca75dfead46b29e937d9f43f0bef356ebebff99',
    '10358',
    '21aead14aaafe14ad6bc2cc404463e00777e8673be4ddcde40e665707b2c1076',
    'talma_k14',
    'f25418a9b84b75246e45baef16e42c952beddbc8',
    '7bd8885e94fa6da219506120473cdc637c6648e9',
    'tiers/talma_k13/',
    'copy identity 52/52',
    '68 previous retained tiers',
    '54 files',
    '1327650',
    'ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a',
    '1338739',
    '032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337',
    'current/test/k14_select_probe.talma',
    'current/test/license_policy.py',
    '2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a',
    'AGPL-3.0-only',
    'LICENSE POLICY OK',
    'current/lib/cmp/emit.talma',
    'current/lib/cmp/bytes.talma',
    '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    '468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d',
    'current/src/compiler.talma',
    '04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212',
    'branchless select lowering',
    'K14a',
    'K14b',
    'K14c',
    'K14d',
    'clif_A != clif_B',
    '1339587',
    '398a1d83be77710ac8d7bf36a88a33456a711cd7af12e8af70d0344d525da031',
    'T-W5',
    '0.183057',
    '0.71x',
    '0.70x',
    'T-W3',
    '0.141501',
    '1.99x',
    '2.81x',
    '0.011575',
    '14.30x',
    '0.186240',
    '0.185602',
    '16861',
    '54afc0ebcef271c06f5479afc5398c806a12be06160807ead00104464a164c7e',
    '16491',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790',
)

K40_CORE_TOKENS = (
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


FROZEN_RECORD_HASHES = {
    "arcs/closure/ARC-PROPOSAL.md": "3f98a657601d7d3051f2a004507555c41cad8b7ccea368b7d52e1c72612cff35",
    "arcs/closure/ARC-AMENDMENT.md": "8da9be3b5810c97dd612a0ec8127f767b4030b5c029828f8f3ebfd05f00879a8",
    "benchmarks/workloads/RESULTS.md": "ed5bf3580ebc4c2f3675ec383af2594655f6d1c070b102f041951afecdafe316",
    "benchmarks/workloads/dir_walk/dir_walk.talma": "03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7",
    "benchmarks/compiler/RESULTS.md": "4053e87d97bef6d9d24f1ada7e83c451981a4293b6ef0bdf82e3a482b67c793b",
}

CARRIED_DISPOSITIONS = {
    "F004": "deferred; owned by `talma_r5` measurement against B-tree/CHAMP; AVL retained",
    "F008": "carried/documented; one 48-byte `Stat` cell per call; no non-allocating carrier in this arc",
    "F011": "open; `talma_r5` re-probes chosen map/set shapes and `talma_r8` re-probes generic/JSON shapes; non-fire records mechanism, owner, trigger; no reuse claim without measured evidence",
    "F029": "carried/documented; `talma_r1` registry records one-cell `Stat` and single-threaded scratch; item 6 threads must revisit",
    "F035": "carried; no formatting trap or emission change; `talma_r4` failure channel does not silently change s4 builtins",
    "F072": "carried; `check` timeout 20 minutes and `platform-arm64` timeout 15 minutes; measured spread `9m20s`-`14m20s` plus x6 `9m20s`/`9m52s`/`13m24s` and post-merge `12m44s`/`13m31s`; `14m00s` warning reference; correctness-only, no timing assertion",
    "F074": "derived `O(M^2)` graph and `O(N)` lookup/rewrite bounds; no throughput claim; 18 modules bound `18^2 = 324` per full scan",
}
TARGET_IDS = ("T-W1", "T-W2", "T-W3", "T-W4", "T-W5",
              "T-C1", "T-C2", "T-C3", "T-C4", "T-C5",
              "T-D1", "T-D2", "T-D3")

REGISTER_COLUMNS = (
    "id", "kind", "owner", "reproducer or pointer", "trigger", "status",
    "closure criterion", "source", "carried disposition",
)

TIMING_PATTERNS = (
    re.compile(
        r"(?i)\b(?:timing|wall-clock|wall clock)\s+(?:threshold|pass/fail)"
        r"\s*(?:is|:)\s*\d"
    ),
    re.compile(r"(?i)\b(?:pass|fail)\s+(?:if|when)\b"),
    re.compile(
        r"(?i)\b(?:must|required|threshold|limit)\b[^\n]{0,40}"
        r"\b\d+(?:\.\d+)?\s*(?:s|ms|seconds|%)\b"
    ),
)
CI_PATTERNS = (
    re.compile(
        r"(?i)\bCI\b[^\n]{0,40}\b(?:asserts?|requires?|enforces?|"
        r"fails?\s+on|passes?\s+on)\b[^\n]{0,30}"
        r"\b(?:timing|wall[- ]clock|\d+(?:\.\d+)?\s*s)\b"
    ),
)
CLAIM_PATTERNS = (
    re.compile(
        r"(?i)(?<!no )(?<!No )\bperformance improvement\s+(?:is|was)\s+claimed\b"
    ),
    re.compile(r"(?i)\bT-[A-Z]\d+\s+(?:is|was)\s+met\b"),
    re.compile(r"(?i)\bmilestone\s+(?:is|was)\s+met\b"),
)


K39_CORE_TOKENS = (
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

def fail(message):
    print(f"MILESTONE POLICY FAIL: {message}")
    sys.exit(1)


def read(root, rel):
    try:
        return (root / rel).read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {rel}: {exc}")


def require_tokens(label, text, tokens):
    normalized = re.sub(r"\s+", " ", text)
    for token in tokens:
        wanted = re.sub(r"\s+", " ", token)
        if wanted not in normalized:
            fail(f"{label} missing required token: {token}")


def parse_register(text):
    lines = text.splitlines()
    header = None
    header_index = None
    for index, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(column in cells for column in REGISTER_COLUMNS):
            header = cells
            header_index = index
            break
    if header is None:
        fail("docs/FINDINGS.md missing register header")
    rows = []
    for line in lines[header_index + 2:]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != len(header):
            fail("docs/FINDINGS.md row cell count differs from header")
        rows.append(dict(zip(header, cells)))
    return rows


def check_target_rows(milestone):
    active_ids = ("T-W1", "T-W2", "T-W3", "T-W4", "T-W5",
                  "T-C1", "T-C2", "T-C3", "T-C5",
                  "T-D1", "T-D2", "T-D3")
    for tid in active_ids:
        lines = [line for line in milestone.splitlines()
                 if line.startswith(f"| {tid} |")]
        if len(lines) != 1:
            fail(f"milestone target row {tid} count is {len(lines)} expected 1")
        cells = [cell.strip() for cell in lines[0].strip().strip("|").split("|")]
        if len(cells) != 5 or any(not cell for cell in cells):
            fail(f"milestone target row {tid} missing baseline value, comparison, or falsifier")
        if "under the protocol" not in cells[4]:
            fail(f"milestone target row {tid} falsifier missing protocol condition")
    if any(line.startswith("| T-C4 |") for line in milestone.splitlines()):
        fail("milestone active target table carries a T-C4 row")
    c3 = [line for line in milestone.splitlines() if line.startswith("| T-C3 |")]
    cells = [cell.strip() for cell in c3[0].strip().strip("|").split("|")]
    if re.sub(r"\s+", " ", cells[3]) != re.sub(r"\s+", " ", K19_TARGET):
        fail("milestone active T-C3 goal is not the exact replacement target")
    for cell in cells:
        for magic in K19_OLD_MAGIC:
            if magic in cell:
                fail(f"milestone active T-C3 row carries old magic wording: {magic}")


def check_progress_table(progress):
    for tid, expected in PROGRESS_OUTCOMES.items():
        lines = [line for line in progress.splitlines()
                 if line.startswith(f"| {tid} |")]
        if len(lines) != 1:
            fail(f"progress target row {tid} count is {len(lines)} expected 1")
        cells = [cell.strip() for cell in lines[0].strip().strip("|").split("|")]
        if len(cells) != 8 or any(not cell for cell in cells):
            fail(f"progress target row {tid} missing metric, baseline, parent, child, goal, outcome, or falsifier")
        if cells[6] != expected:
            fail(f"progress target row {tid} outcome is {cells[6]!r} expected {expected!r}")
        if "under the protocol" not in cells[7]:
            fail(f"progress target row {tid} falsifier missing protocol condition")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()

    for rel, expected in FROZEN_RECORD_HASHES.items():
        try:
            data = (root / rel).read_bytes()
        except OSError as exc:
            fail(f"cannot read frozen record {rel}: {exc}")
        got = hashlib.sha256(data).hexdigest()
        if got != expected:
            fail(f"frozen record {rel} changed: sha256 {got} expected {expected}")

    milestone = read(root, "docs/PERFORMANCE_MILESTONE.md")
    for section in MILESTONE_SECTIONS:
        count = milestone.count(section + "\n")
        if count != 1:
            fail(f"milestone section {section} count is {count} expected 1")
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K16_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K17_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K18_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K19_MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K20_MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K21_MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K22_MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K23_MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K24_MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K25_MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K26_MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K27_MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K28_MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K29_MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K30_MILESTONE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K39_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K40_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K41_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K42_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K43_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K44_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K45_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K46_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, K47_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_MILESTONE.md", milestone, (K19_TARGET,))
    if milestone.count(K19_TARGET) < 2:
        fail("milestone missing revision target wording")
    check_target_rows(milestone)

    baseline = read(root, "docs/PERFORMANCE_BASELINE.md")
    for section in BASELINE_SECTIONS:
        count = baseline.count(section + "\n")
        if count != 1:
            fail(f"baseline section {section} count is {count} expected 1")
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K16_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K17_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K18_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K19_BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K20_BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K21_BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K22_BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K23_BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K24_BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K25_BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K26_BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K27_BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K28_BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K29_BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K30_BASELINE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K39_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K40_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K41_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K42_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K43_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K44_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K45_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K46_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_BASELINE.md", baseline, K47_CORE_TOKENS)
    if "No timing value" not in baseline or "pass/fail rule" not in baseline:
        fail("baseline missing no-timing-rule statement")
    if "no performance improvement is claimed" not in baseline.lower():
        fail("baseline missing no-improvement-claim statement")

    progress = read(root, "docs/PERFORMANCE_PROGRESS.md")
    for section in PROGRESS_SECTIONS:
        count = progress.count(section + "\n")
        if count != 1:
            fail(f"progress section {section} count is {count} expected 1")
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K16_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K17_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K18_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K19_PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K20_PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K21_PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K22_PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K23_PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K24_PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K25_PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K26_PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K27_PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K28_PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K29_PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K30_PROGRESS_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K39_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K40_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K41_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K42_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K43_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K44_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K45_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K46_CORE_TOKENS)
    require_tokens("docs/PERFORMANCE_PROGRESS.md", progress, K47_CORE_TOKENS)
    check_progress_table(progress)
    if "No timing threshold is asserted" not in progress:
        fail("progress missing no-timing-threshold statement")
    if "no CI job" not in progress or "timing assertion" not in progress:
        fail("progress missing no-CI-timing-assertion statement")
    for token in ("F049", "F070", "process-lifetime", "not met", "Owner",
                  "Trigger", "Closure criterion", "later compiler-buffer release tier"):
        if token not in progress:
            fail(f"progress missing T-C3/T-C4 tradeoff token: {token}")

    for rel in ("current/PROPOSAL.md", "current/FREEZE_READINESS.md"):
        text = read(root, rel)
        require_tokens(rel, text, RECORD_TOKENS)
        require_tokens(rel, text, K16_TOKENS)
        require_tokens(rel, text, K17_TOKENS)
        require_tokens(rel, text, K18_TOKENS)
        require_tokens(rel, text, K19_RECORD_TOKENS)
        require_tokens(rel, text, K20_RECORD_TOKENS)
        require_tokens(rel, text, K21_RECORD_TOKENS)
        require_tokens(rel, text, K22_RECORD_TOKENS)
        require_tokens(rel, text, K23_RECORD_TOKENS)
        require_tokens(rel, text, K24_RECORD_TOKENS)
        require_tokens(rel, text, K25_RECORD_TOKENS)
        require_tokens(rel, text, K26_RECORD_TOKENS)
        require_tokens(rel, text, K27_RECORD_TOKENS)
        require_tokens(rel, text, K28_RECORD_TOKENS)
        require_tokens(rel, text, K29_RECORD_TOKENS)
        require_tokens(rel, text, K30_RECORD_TOKENS)
        require_tokens(rel, text, K40_CORE_TOKENS)
        require_tokens(rel, text, K41_CORE_TOKENS)
        require_tokens(rel, text, K42_CORE_TOKENS)
        require_tokens(rel, text, K43_CORE_TOKENS)
        require_tokens(rel, text, K44_CORE_TOKENS)
        require_tokens(rel, text, K45_CORE_TOKENS)
        require_tokens(rel, text, K46_CORE_TOKENS)
        require_tokens(rel, text, K47_CORE_TOKENS)
    freeze = read(root, "current/FREEZE_READINESS.md")
    pin_lines = [
        line for line in freeze.splitlines()
        if re.match(r"^[0-9a-f]{64}  tiers/talma_k6/", line)
    ]
    if len(pin_lines) != 44:
        fail(f"current/FREEZE_READINESS.md tiers/talma_k6 pin rows is {len(pin_lines)} expected 44")
    k7_pin_lines = [
        line for line in freeze.splitlines()
        if re.match(r"^[0-9a-f]{64}  tiers/talma_k7/", line)
    ]
    if len(k7_pin_lines) != 45:
        fail(f"current/FREEZE_READINESS.md tiers/talma_k7 pin rows is {len(k7_pin_lines)} expected 45")
    k8_pin_lines = [
        line for line in freeze.splitlines()
        if re.match(r"^[0-9a-f]{64}  tiers/talma_k8/", line)
    ]
    if len(k8_pin_lines) != 47:
        fail(f"current/FREEZE_READINESS.md tiers/talma_k8 pin rows is {len(k8_pin_lines)} expected 47")
    k9_pin_lines = [
        line for line in freeze.splitlines()
        if re.match(r"^[0-9a-f]{64}  tiers/talma_k9/", line)
    ]
    if len(k9_pin_lines) != 48:
        fail(f"current/FREEZE_READINESS.md tiers/talma_k9 pin rows is {len(k9_pin_lines)} expected 48")
    k10_pin_lines = [
        line for line in freeze.splitlines()
        if re.match(r"^[0-9a-f]{64}  tiers/talma_k10/", line)
    ]
    if len(k10_pin_lines) != 49:
        fail(f"current/FREEZE_READINESS.md tiers/talma_k10 pin rows is {len(k10_pin_lines)} expected 49")
    k11_pin_lines = [
        line for line in freeze.splitlines()
        if re.match(r"^[0-9a-f]{64}  tiers/talma_k11/", line)
    ]
    if len(k11_pin_lines) != 50:
        fail(f"current/FREEZE_READINESS.md tiers/talma_k11 pin rows is {len(k11_pin_lines)} expected 50")
    k12_pin_lines = [
        line for line in freeze.splitlines()
        if re.match(r"^[0-9a-f]{64}  tiers/talma_k12/", line)
    ]
    if len(k12_pin_lines) != 51:
        fail(f"current/FREEZE_READINESS.md tiers/talma_k12 pin rows is {len(k12_pin_lines)} expected 51")
    k13_pin_lines = [
        line for line in freeze.splitlines()
        if re.match(r"^[0-9a-f]{64}  tiers/talma_k13/", line)
    ]
    if len(k13_pin_lines) != 52:
        fail(f"current/FREEZE_READINESS.md tiers/talma_k13 pin rows is {len(k13_pin_lines)} expected 52")
    k14_pin_lines = [
        line for line in freeze.splitlines()
        if re.match(r"^[0-9a-f]{64}  tiers/talma_k14/", line)
    ]
    if len(k14_pin_lines) != 54:
        fail(f"current/FREEZE_READINESS.md tiers/talma_k14 pin rows is {len(k14_pin_lines)} expected 54")
    k16_pin_lines = [
        line for line in freeze.splitlines()
        if re.match(r"^[0-9a-f]{64}  tiers/talma_k16/", line)
    ]
    if len(k16_pin_lines) != 56:
        fail(f"current/FREEZE_READINESS.md tiers/talma_k16 pin rows is {len(k16_pin_lines)} expected 56")
    k17_pin_lines = [
        line for line in freeze.splitlines()
        if re.match(r"^[0-9a-f]{64}  tiers/talma_k17/", line)
    ]
    if len(k17_pin_lines) != 59:
        fail(f"current/FREEZE_READINESS.md tiers/talma_k17 pin rows is {len(k17_pin_lines)} expected 59")
    k18_pin_lines = [
        line for line in freeze.splitlines()
        if re.match(r"^[0-9a-f]{64}  tiers/talma_k18/", line)
    ]
    if len(k18_pin_lines) != 62:
        fail(f"current/FREEZE_READINESS.md tiers/talma_k18 pin rows is {len(k18_pin_lines)} expected 62")

    findings = read(root, "docs/FINDINGS.md")
    rows = parse_register(findings)
    if len(rows) != 79:
        fail(f"docs/FINDINGS.md row count is {len(rows)} expected 79")
    by_id = {row["id"]: row for row in rows}
    for rid in ("F004", "F008", "F011", "F029", "F035", "F072", "F074"):
        row = by_id.get(rid)
        if row is None:
            fail(f"docs/FINDINGS.md missing row {rid}")
        if row["status"] != "resolved":
            fail(f"{rid} status is {row['status']} expected resolved")
        if row["carried disposition"] != CARRIED_DISPOSITIONS[rid]:
            fail(f"{rid} carried disposition changed")
    f079 = by_id.get("F079")
    if f079 is None:
        fail("docs/FINDINGS.md missing F079")
    if f079["kind"] != "leak":
        fail(f"F079 kind is {f079['kind']} expected leak")
    if f079["owner"] != "compiler/RC ownership tier":
        fail(f"F079 owner is {f079['owner']}")
    if f079["status"] != "resolved":
        fail(f"F079 status is {f079['status']} expected resolved")
    if f079["source"] != "closure:3":
        fail(f"F079 source is {f079['source']} expected closure:3")
    for token in (
        "tiers/talma_r8/test/reuse/reuse_buffer_nofire.talma",
        "current/test/f079_buffer_rebuild_drop.talma",
        "current/test/f079_buffer_rebuild_control.talma",
        "talma_k16", "before-failing", "MFL 3 2 1",
        "definitely lost: 40 bytes in 1 blocks", "Valgrind",
        "after-passing", "MALLOC == FREE", "LIVE == 0", "MALLOC > 0",
        "Valgrind clean", "MFL 3 3 0", "byte-identical output",
        "fire-on-fault", "K16b", "falsifier",
        "current/BOTTLENECK_RESULTS.md", "arcs/closure/ARC-CLOSURE.md",
        "current/FREEZE_READINESS.md",
    ):
        if token not in f079["closure criterion"]:
            fail(f"F079 closure criterion missing token: {token}")

    for rid, source_key in (("F049", "prereqs:7:49"), ("F070", "compiler:7:19")):
        row = by_id.get(rid)
        if row is None:
            fail(f"docs/FINDINGS.md missing row {rid}")
        if row["status"] != "carried":
            fail(f"{rid} status is {row['status']} expected carried")
        if row["source"] != source_key:
            fail(f"{rid} source is {row['source']} expected {source_key}")
        if not row["carried disposition"].startswith(
            "carried open debt for the long-lived cleanup objective"
        ):
            fail(f"{rid} carried disposition missing carried open debt prefix")
        for token in (
            "current/test/multi_compile_driver.talma",
            "current/test/multi_compile.py",
            "current/MULTI_COMPILE_BASELINE.md",
            "replacement `T-C3` steady-state invariant",
            "not met",
            "no target is marked met",
            "k23", "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k23_heap_classification.py",
            "2469148", "81516384", "377239", "14857960",
            "2091909", "66658424", "78 files", "76 retained tiers",
            "0 changed compiler-source files", "unchanged seed",
            "k24", "current/OWNERSHIP_RELEASE.md",
            "current/test/k24_release.py", "current/test/k24_release_policy.py",
            "2480936", "9354", "2471582", "89288864", "7692632", "81596232",
            "55 blocks", "3080 bytes", "0 blocks / 0 bytes",
            "1358090", "77 retained tiers", "2 changed compiler-source files",
            "candidate 2 slice 2", "explicitly deferred",
            "remaining-debt note", "candidate 3 root-drop implementation has not started",
            "talma_k25", "current/OWNERSHIP_RELEASE.md",
            "current/test/k25_release.py", "current/test/k25_release_policy.py",
            "2484236", "11714", "2472522", "89395592", "7771896", "81623696",
            "2353/79024", "2357/79136", "2356/69352",
            "borrow_reuse_tables", "1221/39072", "1131/30184", "1/9768",
            "1223/39136", "1133/30216", "1/9784", "0 blocks / 0 bytes",
            "1359508", "82 files", "78 retained tiers", "2 changed compiler-source files",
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
            "talma_k29", "current/GATE_COST.md",
            "current/test/k29_gate_cost_policy.py", "K29a", "K29b", "K29c", "K29d",
            "82 retained tiers", "90 files", "0 changed compiler-source files",
            "no timing threshold", "no CI timing assertion",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing carried token: {token}")
        for token in K30_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing carried token: {token}")

    for rel, text in (
        ("docs/PERFORMANCE_MILESTONE.md", milestone),
        ("docs/PERFORMANCE_BASELINE.md", baseline),
        ("docs/PERFORMANCE_PROGRESS.md", progress),
        ("current/PROPOSAL.md", read(root, "current/PROPOSAL.md")),
        ("current/FREEZE_READINESS.md", freeze),
    ):
        for pattern in TIMING_PATTERNS:
            if pattern.search(text):
                fail(f"{rel} carries a numeric timing threshold or pass/fail rule")
        for pattern in CI_PATTERNS:
            for line in text.splitlines():
                if pattern.search(line) and not re.search(
                    r"(?i)\bno\s+CI\s+(?:job|check)\b", line
                ):
                    fail(f"{rel} carries a CI timing assertion")
        for pattern in CLAIM_PATTERNS:
            if pattern.search(text):
                fail(f"{rel} carries a performance improvement claim")

    print(
        "MILESTONE POLICY OK: "
        f"milestone_sections={len(MILESTONE_SECTIONS)} "
        f"baseline_sections={len(BASELINE_SECTIONS)} "
        f"targets={len(TARGET_IDS)} workloads=5 compiler_metrics=5 "
        f"extended_dir_walk=1 frozen_records={len(FROZEN_RECORD_HASHES)} "
        f"progress_sections={len(PROGRESS_SECTIONS)} "
        f"progress_targets={len(PROGRESS_OUTCOMES)} "
        f"post_change_baseline=1 "
        f"findings=79 closure=3 resolved=1 k6_pins=44 k7_pins=45 k8_pins=47 k9_pins=48 k10_pins=49 k11_pins=50 k12_pins=51 k13_pins=52 k14_pins=54 k16_pins=56 k17_pins=59 k18_pins=62"
    )


if __name__ == "__main__":
    main()
