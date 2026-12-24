#!/usr/bin/env python3
"""Root hygiene checker for the talma_k19 tier.

Checks the repository root against an explicit allowlist, checks the README
layout and front door facts, checks the archive mapping, and rejects stray
temporary or log files. It reads README.md, archive/README.md, root entries,
and the allowlist; it never reads or asserts the contents of STATE.md.
"""

import argparse
import pathlib
import re
import sys

ACTIVE_TIERS = (
    "talma_s1", "talma_s2", "talma_s3", "talma_s4",
    "talma_m1", "talma_m2", "talma_m3", "talma_m4",
    "talma_m5", "talma_m6", "talma_m7", "talma_m8",
    "talma_c1", "talma_c2", "talma_c3", "talma_c4",
    "talma_c5", "talma_c6", "talma_c7",
    "talma_o1", "talma_o2", "talma_o3", "talma_o4",
    "talma_o5", "talma_o6",
    "talma_r1", "talma_r2", "talma_r3", "talma_r4",
    "talma_r5", "talma_r6", "talma_r7", "talma_r8", "talma_r10",
    "talma_x1", "talma_l1", "talma_x2", "talma_x3",
    "talma_x4", "talma_x5", "talma_x6", "talma_x7",
    "talma_d1", "talma_h1", "talma_h2", "talma_h3", "talma_k1", "talma_k2",
    "talma_k3", "talma_k4", "talma_k5", "talma_k6", "talma_k7", "talma_k8",
    "talma_k9", "talma_k10", "talma_k11", "talma_k12", "talma_k13", "talma_k14", "talma_k16", "talma_k17", "talma_k18",
    "talma_tier16i", "talma_tier16k", "talma_tier17",
    "talma_tier18", "talma_tier21", "talma_tier22", "talma_tier23",
    "talma_p1a", "talma_p1b",
)
ACTIVE_ARCS = ("compiler", "prereqs", "strings", "surface", "closure")
LIVE_ROOTS = ("benchmarks", "collections", "current", "platform", "stdlib")
SUPPORTING_DIRS = ("assembler", "docs", "tools", ".github")
SUPPORTING_FILES = (
    "README.md", "BENCHMARKS.md", "STATE.md", "DESIGN.md", "BASELINE.md",
    "LICENSE", "talma_build.sh", "rust-toolchain.toml", ".gitignore",
)
ALLOWED_DIRS = {"tiers", "arcs"} | set(LIVE_ROOTS) | set(SUPPORTING_DIRS) | {"archive"}
ALLOWED_FILES = set(SUPPORTING_FILES)
VCS_METADATA = {".git"}
STRAY_SUFFIXES = (".log", ".tmp", ".swp", ".swo", ".bak", ".orig", ".rej", "~")

README_SECTIONS = (
    "## Source and architecture",
    "## Current state",
    "## Build and run",
    "## Where documents live",
    "## Repository layout",
    "## Update rule",
)
README_TOKENS = (
    "bash current/check-step.sh",
    "bash current/check-docs.sh",
    "current/frozen.clif",
    "current/src/compiler.talma",
    "current/lib/cmp/",
    "stdlib/lib/std/",
    "collections/lib/std/",
    "platform/lib/",
    "docs/ARCHITECTURE.md",
    "arcs/compiler/ARC-CLOSURE.md",
    "tiers/talma_x1/test/module_manifest.tsv",
    "tiers/talma_r8/COMPILER-INVENTORY.md",
    "1232448",
    "85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4",
    "docs/FINDINGS.md",
    "arcs/prereqs/ARC-CLOSURE.md",
    "arcs/compiler/ARC-CLOSURE.md",
    "current/PROPOSAL.md",
    "current/FREEZE_READINESS.md",
    "arcs/surface/SURFACE-DECISION.md",
    "keep s-expressions for the first tools",
    "named-tool-need rule",
    "bdu",
    "bfd",
    "bjq",
    "bgrep",
    "20-minute timeout",
    "15-minute timeout",
    "no performance claim",
    "tools/root_hygiene.py",
    "talma_s4",
    "talma_m8",
    "talma_c7",
    "talma_o6",
    "talma_r10",
    "talma_x7",
    "talma_h3",
    "talma_k1",
    "talma_k2",
    "tiers/talma_h2/",
    "tiers/talma_h3/",
    "tiers/talma_k1/",
    "1266105",
    "38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27",
    "current/COMPILER_BENCHMARK.md",
    "F020",
    "F027",
    "F045",
    "F065",
    "K2a",
    "arcs/closure/",
    "arcs/closure/ARC-PROPOSAL.md",
    "benchmarks/compiler/",
    "benchmarks/compiler/RESULTS.md",
    "current/test/compiler_benchmark_policy.py",
    "current/test/closure_policy.py",
    "CHAMP",
    "exit 136",
    "151192",
    "114703032",
    "bufGrow",
    "listGrow",
    "56 previous retained tiers",
    "linux-glibc-aarch64",
    "Repository layout",
    "Current state",
    "talma_k3",
    "tiers/talma_k2/",
    "1275431",
    "b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60",
    "F069",
    "F077",
    "F013",
    "F061",
    "K3a",
    "K3f",
    "57 previous retained tiers",
    "talma_k4",
    "tiers/talma_k3/",
    "58 previous retained tiers",
    "40 files",
    "benchmarks/workloads/",
    "benchmarks/workloads/README.md",
    "benchmarks/workloads/RESULTS.md",
    "benchmarks/workloads/run.sh",
    "F037",
    "F051",
    "K4a",
    "K4b",
    "K4c",
    "K4d",
    "current/test/workload_benchmark_policy.py",
    "talma_k5",
    "tiers/talma_k4/",
    "59 previous retained tiers",
    "42 files",
    "1277522",
    "4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8",
    "F078",
    "closure:2",
    "K5a",
    "K5b",
    "K5c",
    "arcs/closure/ARC-AMENDMENT.md",
    "talma_k6",
    "borrow.talma",
    "tiers/talma_k4/PROPOSAL.md",
    "tiers/talma_k4/FREEZE_READINESS.md",
    "tiers/talma_k4/COMPILER_BENCHMARK.md",
    "tiers/talma_k4/frozen.clif",
    'talma_k6',
    'tiers/talma_k5/',
    '60 previous retained tiers',
    '44 files',
    'BOTTLENECK_RESULTS.md',
    'ARC-CLOSURE.md',
    'K6a',
    'K6b',
    'K6c',
    'K6d',
    'copy identity 42/42',
    '42/42',
    'seed delta 0',
    'F004',
    'F008',
    'F011',
    'F029',
    'F035',
    'F072',
    'F074',
    'current/test/bottleneck_policy.py',
    'current/BOTTLENECK_RESULTS.md',
    'arcs/closure/ARC-CLOSURE.md',
    '1277522',
    '4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8',
    'F079',
    'closure:3',
    'MFL 3 2 1',
    'MFL 3 3 0',
    'definitely lost: 40 bytes in 1 blocks',
    'rows=79',
    'closure=3',
    'talma_k7',
    'tiers/talma_k6/',
    '61 previous retained tiers',
    '45 files',
    'copy identity 44/44',
    '44/44',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'K7a',
    'K7b',
    'K7c',
    'K7d',
    'current/test/milestone_policy.py',
    'MILESTONE POLICY OK',
    'no timing threshold',
    'no performance improvement claim',
    'talma_k8',
    'tiers/talma_k7/',
    '62 previous retained tiers',
    '47 files',
    'copy identity 45/45',
    '45/45',
    'docs/PERFORMANCE_PROGRESS.md',
    'current/test/dir_walk_extended.py',
    'current/test/k8_compiler_probe.talma',
    '1278610',
    'fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c',
    'K8a',
    'K8b',
    'K8c',
    'K8d',
    'bounded compiler buffer/list',
    'T-C1',
    'T-C3',
    'no CI timing assertion',
    'talma_k9',
    'tiers/talma_k8/',
    'copy identity 47/47',
    '63 previous retained tiers',
    '48 files',
    '1281727',
    '41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e',
    'current/test/k9_compiler_probe.talma',
    'K9a',
    'K9b',
    'K9c',
    'K9d',
    'bounded compiler hot-accessor',
    'T-C1',
    'T-C2',
    'T-C4',
    'T-C5',
    'talma_k10',
    'tiers/talma_k9/',
    'copy identity 48/48',
    '64 previous retained tiers',
    '49 files',
    '1281727',
    '41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e',
    'current/test/k10_dir_walk_probe.talma',
    'stdlib/lib/std/dir.talma',
    'stdlib/lib/std/path.talma',
    'stdlib/lib/std/stat.talma',
    'c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0',
    '2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e',
    'aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd',
    'T-W2',
    'T-D1',
    'T-D2',
    'T-D3',
    'K10a',
    'K10b',
    'K10c',
    'K10d',
    'bounded stdlib direct-load/store',
    'docs/PERFORMANCE_PROGRESS.md',
    'no CI timing assertion',
    'talma_k11',
    'tiers/talma_k10/',
    'copy identity 49/49',
    '65 previous retained tiers',
    '50 files',
    '1312916',
    '17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894',
    'current/test/k11_inline_probe.talma',
    'current/src/compiler.talma',
    'current/lib/cmp/unroll.talma',
    '04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212',
    '6e82ec9c22092e514704e68fa6609c5ecb4e59930f859dbd4a06f45ede7065a9',
    'post-RC leaf-call inlining',
    'T-W1',
    'K11a',
    'K11b',
    'K11c',
    'K11d',
    'clif_A != clif_B',
    'docs/PERFORMANCE_PROGRESS.md',
    'no CI timing assertion',
    'talma_k12',
    'tiers/talma_k11/',
    'copy identity 50/50',
    '66 previous retained tiers',
    '51 files',
    '1324308',
    '4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3',
    'current/test/k12_inline_probe.talma',
    'ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5',
    'single-use pure-argument',
    'T-W4',
    'T-W3',
    'K12a',
    'K12b',
    'K12c',
    'K12d',
    'talma_k13',
    'tiers/talma_k12/',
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
    'masked byte-load peephole',
    'K13a',
    'K13b',
    'K13c',
    'K13d',
    'clif_A != clif_B',
    'docs/PERFORMANCE_PROGRESS.md',
    'no CI timing assertion',
    'talma_k14',
    'tiers/talma_k13/',
    'copy identity 52/52',
    '68 previous retained tiers',
    '54 files',
    '1338739',
    '032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337',
    'current/test/k14_select_probe.talma',
    'current/lib/cmp/emit.talma',
    'current/lib/cmp/bytes.talma',
    '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    '468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d',
    'branchless select lowering',
    'T-W5',
    'K14a',
    'K14b',
    'K14c',
    'K14d',
    'current/test/license_policy.py',
    'LICENSE POLICY OK',
    '2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a',
    'LICENSE',
    'clif_A != clif_B',
    'docs/PERFORMANCE_PROGRESS.md',
    'no CI timing assertion',
    'talma_k16',
    'tiers/talma_k14/',
    'copy identity 54/54',
    '69 previous retained tiers',
    '56 files',
    '1338739',
    '032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337',
    '1351823',
    '9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc',
    '1350425',
    'e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e',
    'current/test/f079_buffer_rebuild_drop.talma',
    'current/test/f079_buffer_rebuild_control.talma',
    'current/lib/cmp/rc.talma',
    '32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca',
    'current/lib/cmp/borrow.talma',
    'f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3',
    'F079',
    'closure:3',
    'compiler/RC ownership tier',
    'before-failing',
    'MFL 3 2 1',
    'definitely lost: 40 bytes in 1 blocks',
    'after-passing',
    'MALLOC == FREE',
    'LIVE == 0',
    'MALLOC > 0',
    'MFL 3 3 0',
    'Valgrind clean',
    'byte-identical output',
    'fire-on-fault `K16b`',
    'K16a',
    'K16b',
    'K16c',
    'K16d',
    'clif_A != clif_B',
    'docs/PERFORMANCE_PROGRESS.md',
    'no CI timing assertion',
    'talma_k17',
    'tiers/talma_k16/',
    'copy identity 56/56',
    '70 previous retained tiers',
    '59 files',
    'current/INSTRUCTION_COST.md',
    'current/test/perf_instructions.py',
    'current/test/instruction_cost_policy.py',
    'INSTRUCTION COST POLICY OK',
    'K17a',
    'K17b',
    'K17c',
    'K17d',
    '3646226141',
    '2913376611',
    '-732849530',
    '-20.0989%',
    '0.000001%',
    'not emission-neutral',
    '0.193249',
    '0.177639',
    '-8.08%',
    'single-event',
    'instructions:u',
    'record-only',
    'no timing threshold',
    'no CI timing assertion',
    'talma_k18',
    'talma_k17',
    'tiers/talma_k17/',
    'copy identity 59/59',
    '59 pinned sha256 rows',
    '71 previous retained tiers',
    '62 files',
    'current/BUFFER_RELEASE_PROPOSAL.md',
    'current/test/heap_attribution.py',
    'current/test/buffer_release_policy.py',
    'BUFFER RELEASE POLICY OK',
    '2468649',
    '2468593',
    '88864584',
    '2467593',
    '3600000',
    'T-C3',
    'T-C4',
    'F049',
    'F070',
    'closure:3',
    'rows=79',
    'K18a',
    'K18b',
    'K18c',
    'K18d',
    'LICENSE POLICY OK',
    'no timing threshold',
    'no CI timing assertion',
    'human decision request',
    'talma_k19',
    'tiers/talma_k18/',
    'copy identity 62/62',
    '62 pinned sha256 rows',
    '72 previous retained tiers',
    '67 files',
    'current/test/multi_compile_driver.talma',
    'current/test/multi_compile_mark.c',
    'current/test/multi_compile.py',
    'current/test/multi_compile_policy.py',
    'current/MULTI_COMPILE_BASELINE.md',
    'MULTI_COMPILE POLICY OK',
    'K19a',
    'K19b',
    'K19c',
    'K19d',
    'OUTCOME T-C3=not met',
    'T-C3',
    'F049',
    'F070',
    'carried',
    '791eacca6a482a0f22971a2c8311e1f7ab39025a',
    'LICENSE POLICY OK',
    'BUFFER RELEASE POLICY OK',
    'no timing threshold',
    'no CI timing assertion',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790',
    '63 errors from 5 contexts',
    '27169',
    '163014',
    '987664',
    '5925984',
)
ARCHIVE_TOKENS = (
    "talma_h2",
    "talma_h3",
    "talma_k1",
    "talma_k2",
    "tiers/talma_h2/",
    "tiers/talma_h3/",
    "tiers/talma_k1/",
    "1266105",
    "38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27",
    "current/COMPILER_BENCHMARK.md",
    "F020",
    "F027",
    "F045",
    "F065",
    "K2a",
    "arcs/closure/",
    "arcs/closure/ARC-PROPOSAL.md",
    "56 previous retained tiers",
    "benchmarks/compiler/",
    "bash current/check-step.sh",
    "current/check-step.sh",
    "current/PROPOSAL.md",
    "current/FREEZE_READINESS.md",
    "docs/FINDINGS.md",
    "talma_h1",
    "tiers/talma_h1/check-step.sh",
    "talma_d1",
    "talma_x7",
    "talma_k3",
    "tiers/talma_k2/",
    "1275431",
    "b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60",
    "F069",
    "F077",
    "F013",
    "F061",
    "K3a",
    "K3f",
    "57 previous retained tiers",
    "talma_k4",
    "tiers/talma_k3/",
    "58 previous retained tiers",
    "benchmarks/workloads/",
    "F037",
    "F051",
    "K4a",
    "K4b",
    "K4c",
    "K4d",
    "current/test/workload_benchmark_policy.py",
    "talma_k5",
    "tiers/talma_k4/",
    "59 previous retained tiers",
    "42 files",
    "1277522",
    "4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8",
    "F078",
    "closure:2",
    "K5a",
    "K5b",
    "K5c",
    "arcs/closure/ARC-AMENDMENT.md",
    "talma_k6",
    "borrow.talma",
    "58 previous retained tiers",
    'talma_k6',
    'tiers/talma_k5/',
    '60 previous retained tiers',
    '44 files',
    'BOTTLENECK_RESULTS.md',
    'ARC-CLOSURE.md',
    'K6a',
    'K6b',
    'K6c',
    'K6d',
    'copy identity 42/42',
    '42/42',
    'seed delta 0',
    'F004',
    'F008',
    'F011',
    'F029',
    'F035',
    'F072',
    'F074',
    'current/test/bottleneck_policy.py',
    'current/BOTTLENECK_RESULTS.md',
    'arcs/closure/ARC-CLOSURE.md',
    '1277522',
    '4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8',
    'F079',
    'closure:3',
    'MFL 3 2 1',
    'MFL 3 3 0',
    'definitely lost: 40 bytes in 1 blocks',
    'rows=79',
    'closure=3',
    'talma_k7',
    'tiers/talma_k6/',
    '61 previous retained tiers',
    '45 files',
    'copy identity 44/44',
    '44/44',
    'docs/PERFORMANCE_MILESTONE.md',
    'docs/PERFORMANCE_BASELINE.md',
    'K7a',
    'K7b',
    'K7c',
    'K7d',
    'current/test/milestone_policy.py',
    'MILESTONE POLICY OK',
    'no timing threshold',
    'no performance improvement claim',
    'talma_k8',
    'tiers/talma_k7/',
    '62 previous retained tiers',
    '47 files',
    'copy identity 45/45',
    '45/45',
    'docs/PERFORMANCE_PROGRESS.md',
    'K8a',
    'K8b',
    'K8c',
    'K8d',
    '1278610',
    'fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c',
    'talma_k9',
    'tiers/talma_k8/',
    '63 previous retained tiers',
    '48 files',
    'copy identity 47/47',
    '1281727',
    '41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e',
    'K9a',
    'K9b',
    'K9c',
    'K9d',
    'bounded compiler hot-accessor',
    'T-C1',
    'T-C2',
    'T-C3',
    'T-C4',
    'T-C5',
    'no CI timing assertion',
    'talma_k10',
    'tiers/talma_k9/',
    'copy identity 48/48',
    '64 previous retained tiers',
    '49 files',
    '1281727',
    '41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e',
    'current/test/k10_dir_walk_probe.talma',
    'stdlib/lib/std/dir.talma',
    'stdlib/lib/std/path.talma',
    'stdlib/lib/std/stat.talma',
    'c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0',
    '2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e',
    'aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd',
    'T-W2',
    'T-D1',
    'T-D2',
    'T-D3',
    'K10a',
    'K10b',
    'K10c',
    'K10d',
    'bounded stdlib direct-load/store',
    'docs/PERFORMANCE_PROGRESS.md',
    'no CI timing assertion',
    'talma_k13',
    'tiers/talma_k12/',
    'copy identity 51/51',
    '67 previous retained tiers',
    '52 files',
    '1327650',
    'ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a',
    'current/test/k13_byte_mask_probe.talma',
    'masked byte-load peephole',
    'K13a',
    'K13b',
    'K13c',
    'K13d',
    'clif_A != clif_B',
    'docs/PERFORMANCE_PROGRESS.md',
    'no CI timing assertion',
    'talma_k14',
    'tiers/talma_k13/',
    'copy identity 52/52',
    '68 previous retained tiers',
    '54 files',
    '1338739',
    '032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337',
    'current/test/k14_select_probe.talma',
    'current/lib/cmp/emit.talma',
    'current/lib/cmp/bytes.talma',
    '3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495',
    '468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d',
    'branchless select lowering',
    'T-W5',
    'K14a',
    'K14b',
    'K14c',
    'K14d',
    'current/test/license_policy.py',
    'LICENSE POLICY OK',
    '2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a',
    'clif_A != clif_B',
    'docs/PERFORMANCE_PROGRESS.md',
    'no CI timing assertion',
    'talma_k16',
    'tiers/talma_k14/',
    'copy identity 54/54',
    '69 previous retained tiers',
    '56 files',
    '1338739',
    '032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337',
    '1351823',
    '9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc',
    '1350425',
    'e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e',
    'current/test/f079_buffer_rebuild_drop.talma',
    'current/test/f079_buffer_rebuild_control.talma',
    'current/lib/cmp/rc.talma',
    '32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca',
    'F079',
    'closure:3',
    'compiler/RC ownership tier',
    'before-failing',
    'MFL 3 2 1',
    'definitely lost: 40 bytes in 1 blocks',
    'after-passing',
    'MALLOC == FREE',
    'LIVE == 0',
    'MALLOC > 0',
    'MFL 3 3 0',
    'Valgrind clean',
    'byte-identical output',
    'fire-on-fault `K16b`',
    'K16a',
    'K16b',
    'K16c',
    'K16d',
    'clif_A != clif_B',
    'docs/PERFORMANCE_PROGRESS.md',
    'no CI timing assertion',
    'talma_k17',
    'tiers/talma_k16/',
    'copy identity 56/56',
    '70 previous retained tiers',
    '59 files',
    'current/INSTRUCTION_COST.md',
    'current/test/perf_instructions.py',
    'current/test/instruction_cost_policy.py',
    'INSTRUCTION COST POLICY OK',
    'K17a',
    'K17b',
    'K17c',
    'K17d',
    '3646226141',
    '2913376611',
    '-732849530',
    '-20.0989%',
    '0.000001%',
    'not emission-neutral',
    '0.193249',
    '0.177639',
    '-8.08%',
    'single-event',
    'instructions:u',
    'record-only',
    'no timing threshold',
    'no CI timing assertion',
    'talma_k18',
    'talma_k17',
    'tiers/talma_k17/',
    'copy identity 59/59',
    '59 pinned sha256 rows',
    '71 previous retained tiers',
    '62 files',
    'current/BUFFER_RELEASE_PROPOSAL.md',
    'current/test/heap_attribution.py',
    'current/test/buffer_release_policy.py',
    'BUFFER RELEASE POLICY OK',
    '2468649',
    '2468593',
    '88864584',
    '2467593',
    '3600000',
    'T-C3',
    'T-C4',
    'F049',
    'F070',
    'closure:3',
    'rows=79',
    'K18a',
    'K18b',
    'K18c',
    'K18d',
    'LICENSE POLICY OK',
    'no timing threshold',
    'no CI timing assertion',
    'human decision request',
    'talma_k19',
    'tiers/talma_k18/',
    'copy identity 62/62',
    '62 pinned sha256 rows',
    '72 previous retained tiers',
    '67 files',
    'current/test/multi_compile_driver.talma',
    'current/test/multi_compile_mark.c',
    'current/test/multi_compile.py',
    'current/test/multi_compile_policy.py',
    'current/MULTI_COMPILE_BASELINE.md',
    'MULTI_COMPILE POLICY OK',
    'K19a',
    'K19b',
    'K19c',
    'K19d',
    'OUTCOME T-C3=not met',
    'T-C3',
    'F049',
    'F070',
    'carried',
    '791eacca6a482a0f22971a2c8311e1f7ab39025a',
    'LICENSE POLICY OK',
    'BUFFER RELEASE POLICY OK',
    'no timing threshold',
    'no CI timing assertion',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790',
    '63 errors from 5 contexts',
    '27169',
    '163014',
    '987664',
    '5925984',
)
REQUIRED_ARCHIVE_ROWS = (
    "| `talma_tier1/` | `archive/tiers/talma_tier1/` |",
    "| `talma_p1/` | `archive/arcs/talma_p1/` |",
    "| `docs/journey/` | `docs/history/journey/` |",
)


def fail(message):
    print(f"ROOT HYGIENE FAIL: {message}")
    sys.exit(1)


def read(path, label):
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {label}: {exc}")


def parse_mappings(archive_text):
    mappings = []
    for line in archive_text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 2:
            continue
        old, new = cells
        if old in ("old path", "---") or set(old) <= set("-: "):
            continue
        match = re.fullmatch(r"`([^`]+)`", old)
        new_match = re.fullmatch(r"`([^`]+)`", new)
        if match and new_match:
            mappings.append((match.group(1), new_match.group(1)))
    return mappings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()

    entries = sorted(root.iterdir(), key=lambda p: p.name)
    if not entries:
        fail("empty root")

    for entry in entries:
        name = entry.name
        if name in VCS_METADATA:
            continue
        if name.endswith(STRAY_SUFFIXES) or name.startswith("#"):
            fail(f"stray temporary or log file at root: {name}")
        if entry.is_dir():
            if name.startswith("talma_"):
                fail(f"rejected root talma_* directory: {name}/")
            if name not in ALLOWED_DIRS:
                fail(f"undocumented root directory: {name}/")
        else:
            if name not in ALLOWED_FILES:
                fail(f"undocumented root file: {name}")

    readme = read(root / "README.md", "README.md")
    positions = []
    for heading in README_SECTIONS:
        count = readme.count(heading + "\n")
        if count != 1:
            fail(f"README section {heading} count is {count} expected 1")
        positions.append(readme.index(heading + "\n"))
    if positions != sorted(positions):
        fail("README sections are not in required order")
    for token in README_TOKENS:
        if token not in readme:
            fail(f"README missing required token: {token}")

    tiers_dir = root / "tiers"
    arcs_dir = root / "arcs"
    if not tiers_dir.is_dir():
        fail("missing tiers/ directory")
    if not arcs_dir.is_dir():
        fail("missing arcs/ directory")
    for tier in ACTIVE_TIERS:
        if not (tiers_dir / tier).is_dir():
            fail(f"missing tier directory under tiers/: {tier}/")
    for arc in ACTIVE_ARCS:
        if not (arcs_dir / arc).is_dir():
            fail(f"missing arc directory under arcs/: {arc}/")
    for child in sorted(tiers_dir.iterdir()):
        if child.is_dir() and child.name not in ACTIVE_TIERS:
            fail(f"unexpected tier directory under tiers/: {child.name}/")
    for child in sorted(arcs_dir.iterdir()):
        if child.is_dir() and child.name not in ACTIVE_ARCS:
            fail(f"unexpected arc directory under arcs/: {child.name}/")

    current = root / "current"
    for rel in (
        "src/compiler.talma",
        "frozen.clif",
        "check-step.sh",
        "check-docs.sh",
        "PROPOSAL.md",
        "FREEZE_READINESS.md",
    ):
        if not (current / rel).is_file():
            fail(f"missing current/ file: current/{rel}")
    for rel in ("lib/cmp", "test"):
        if not (current / rel).is_dir():
            fail(f"missing current/ directory: current/{rel}/")
    if not any((current / "lib" / "cmp").glob("*.talma")):
        fail("current/lib/cmp/ has no compiler module files")
    for rel in ("stdlib/lib/std", "collections/lib/std", "platform/lib/targets", "benchmarks/strings", "benchmarks/compiler", "benchmarks/workloads"):
        if not (root / rel).is_dir():
            fail(f"missing live root directory: {rel}/")
    for rel in ("benchmarks/workloads/README.md", "benchmarks/workloads/run.sh", "benchmarks/workloads/RESULTS.md"):
        if not (root / rel).is_file():
            fail(f"missing required workload file: {rel}")

    layout_start = readme.index("## Repository layout\n")
    layout_end = readme.find("\n## ", layout_start + 1)
    layout = readme[layout_start:] if layout_end == -1 else readme[layout_start:layout_end]
    active_dirs = [entry.name for entry in entries if entry.is_dir() and entry.name not in VCS_METADATA]
    checked_layout = 0
    for name in active_dirs:
        if name == "archive":
            continue
        if f"{name}/" not in layout:
            fail(f"active or gate-referenced directory omitted from README layout: {name}/")
        checked_layout += 1
    for required in (
        "tiers/", "arcs/", "archive/", "assembler/", "docs/", "tools/", ".github/",
        "benchmarks/", "benchmarks/compiler/", "benchmarks/workloads/", "collections/", "current/", "platform/", "stdlib/",
        "LICENSE",
        "current/src/compiler.talma", "current/lib/cmp/",
        "stdlib/lib/std/", "collections/lib/std/", "platform/lib/",
        "arcs/compiler/", "arcs/prereqs/", "arcs/strings/", "arcs/surface/",
        "arcs/closure/",
    ):
        if required not in layout:
            fail(f"README layout missing required directory token: {required}")
    for tier in ACTIVE_TIERS:
        if f"tiers/{tier}/" not in layout:
            fail(f"README layout missing tier directory token: tiers/{tier}/")
    for arc in ACTIVE_ARCS:
        if f"arcs/{arc}/" not in layout:
            fail(f"README layout missing arc directory token: arcs/{arc}/")

    archive_text = read(root / "archive" / "README.md", "archive/README.md")
    for token in ARCHIVE_TOKENS:
        if token not in archive_text:
            fail(f"archive/README.md missing required token: {token}")
    for row in REQUIRED_ARCHIVE_ROWS:
        if row not in archive_text:
            fail(f"archive/README.md missing required mapping row: {row}")
    mappings = parse_mappings(archive_text)
    if not mappings:
        fail("archive/README.md has no mapping rows")
    mapped_old = {old.rstrip("/") for old, _new in mappings if old.startswith("talma_")}
    mapped_dirs = set()
    for old, new in mappings:
        if old.startswith("talma_") and old.endswith("/"):
            if (root / old.rstrip("/")).exists():
                fail(f"retired tier left at repository root: {old}")
            target = root / new.rstrip("/")
            if target.is_dir():
                mapped_dirs.add(target.name.rstrip("/"))
            else:
                fail(f"archive mapping target missing: {new}")
    for archive_group in ("tiers", "arcs"):
        group = root / "archive" / archive_group
        if not group.is_dir():
            fail(f"missing archive directory: archive/{archive_group}/")
        for child in sorted(group.iterdir()):
            if child.is_dir() and child.name not in mapped_dirs:
                fail(f"archive/{archive_group}/{child.name}/ missing from archive/README.md mapping")
    if not mapped_old:
        fail("archive/README.md has no archived tier mappings")

    if (root / "talma_x8").exists():
        fail("talma_x8 directory exists")

    print(
        f"ROOT HYGIENE OK: root_entries={len(entries)} "
        f"tiers={len(ACTIVE_TIERS)} arcs={len(ACTIVE_ARCS)} "
        f"layout_dirs={checked_layout} archive_mappings={len(mappings)} "
        f"readme_sections={len(README_SECTIONS)} readme_tokens={len(README_TOKENS)} "
        f"archive_tokens={len(ARCHIVE_TOKENS)}"
    )


if __name__ == "__main__":
    main()
