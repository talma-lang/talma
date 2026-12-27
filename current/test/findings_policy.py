#!/usr/bin/env python3
"""Findings register policy checker for the talma_k51 tier.

Parses the two frozen closure records read-only and the tracked register
docs/FINDINGS.md, then requires every carried closure row to be mapped exactly
once with the required columns and enum values, and requires closure-arc source
keys to be unique and contiguous from closure:1, requires F077 source closure:1,
F078 source closure:2, resolved closure row F079 source closure:3, checks the
seven bottleneck rows resolved, preserves their carried dispositions, and
requires F049/F070 carried open debt for the long-lived cleanup objective with
historical k1/k18 text, reproducer pointers, instrument limits, and falsifier.
"""

import argparse
import pathlib
import re
import sys

REQUIRED_COLUMNS = (
    "id",
    "kind",
    "owner",
    "reproducer or pointer",
    "trigger",
    "status",
    "closure criterion",
    "source",
)
KINDS = ("leak", "performance", "correctness", "diagnostic", "compatibility")
CLOSURES = (
    ("prereqs", "arcs/prereqs/ARC-CLOSURE.md", "## 7. Findings disposition", 51),
    ("compiler", "arcs/compiler/ARC-CLOSURE.md", "## 7. Findings and risks disposition", 25),
)
SOURCE_RE = re.compile(r"^(?:(prereqs|compiler):7:([1-9][0-9]*)|closure:([1-9][0-9]*))$")


K30_CORE_TOKENS = ('talma_k30', 'tiers/talma_k29/', 'copy identity 90/90', '90 pinned sha256 rows', '83 retained tiers', '92 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', 'b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k30_release.py', 'current/test/k30_release_policy.py', 'K30 RELEASE OK', 'K30 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1360269', '0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75', '1358871', 'f414c481c329734b1212c1f164736141a07094ccb5de94064d1a0a03ac8b0628', '2488148', '11777', '2476371', '89532712', '7799496', '81733216', '2489044', '11796', '2477248', '89567160', '7799800', '81767360', '2476352', '81732912', '2477267', '81767664', 'mlLoadModule', 'mlLoadProgram', '19/304', '0/0', '1/16', '18/288', '0 blocks / 0 bytes', 'loader_records', 'raw_buf_list', 'stale element pointers', '`raw_buf_list` process-lifetime owner contract', '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441', '19/2', '38/6', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', '0.188042', '0.170889', '-9.12%', '+21347.27%', 'self-compile free', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K30a', 'K30b', 'K30c', 'K30d', 'bounded parallel doc-policy group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion')
K31_CORE_TOKENS = ('talma_k31', 'tiers/talma_k30/', 'copy identity 92/92', '92 pinned sha256 rows', '84 retained tiers', '94 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', 'a036436732513d8837cf94bd3b76a8d60c825c505925991ebf66f12efa0b8835', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k31_release.py', 'current/test/k31_release_policy.py', 'K31 RELEASE OK', 'K31 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1360293', '7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa', '1358895', 'e22caa171cd708c1643c7117445a5e94f73ded8fabc42738b29d523c00781bfd', '2489044', '11796', '2477248', '89567160', '7799800', '81767360', '2489876', '11815', '2478061', '89598240', '7800104', '81798136', '2477229', '81767056', '2478080', '81798440', 'mlEncodeId', 'mlLoadProgram', '19/304', '0/0', '1/16', '0 blocks / 0 bytes', 'loader_records', 'raw_buf_list', 'stale element pointers', '`raw_buf_list` process-lifetime owner contract', '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441', '19/2', '38/6', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', '0.189392', '0.174710', '-7.75%', '+21381.82%', 'self-compile free', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K31a', 'K31b', 'K31c', 'K31d', 'bounded parallel release-runner group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion')
K32_CORE_TOKENS = ('talma_k32', 'tiers/talma_k31/', 'copy identity 94/94', '94 pinned sha256 rows', '85 retained tiers', '96 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', 'fd25cdcac6cb54ecaf0269a52d82d7be95f133a0db750f2d54aabd2c197cf071', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k32_release.py', 'current/test/k32_release_policy.py', 'K32 RELEASE OK', 'K32 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1360608', 'ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559', '1359210', '4940d74729b3531e593a3c17209b9a6b3ee9cf110d0560a150bd8e5c1e22e5c5', '2489876', '11815', '2478061', '89598240', '7800104', '81798136', '2491833', '13219', '2478614', '89667112', '7822584', '81844528', '2476658', '81775688', '2480017', '81866976', 'mlMangleName', 'mlCollectDefnEntry', 'mlLoadProgram', '1402/22432', '1/16', '0/0', '1403/22448', '973/15568', '364/5824', '11/176', '55/880', '22/352', '36/576', '31/496', '2/32', 'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776', '364/1', '728/2', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K32a', 'K32b', 'K32c', 'K32d', 'bounded parallel release-runner group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion', '0.188742', '0.171405', '-9.19%', '+23934.55%', 'self-compile free')
K33_CORE_TOKENS = ('talma_k33', 'tiers/talma_k32/', 'copy identity 96/96', '96 pinned sha256 rows', '86 retained tiers', '98 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', 'baff08bb00dbdd5234fdf723279d479ecc1a631412ef935c1d69a2beabfca171', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k33_release.py', 'current/test/k33_release_policy.py', 'K33 RELEASE OK', 'K33 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1360923', 'dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1', '1359525', '869c967e9d049e5cacd4474e5db21e6903dd518612bf7dab479841a65fbe46b3', '2491833', '13219', '2478614', '89667112', '7822584', '81844528', '2495803', '15913', '2479890', '89810064', '7908968', '81901096', '2475918', '81758080', '2482586', '81987544', 'mlDefnName', 'mlBytesName', 'mlDataTypeName', 'mlLoadProgram', '1946/62272', '728/23296', '22/880', '1/32', '0/0', '2696/86448', '973/31136', '364/11648', '11/440', '44/1408', '68/2208', '31/992', '1/32', '2/80', 'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776', '364/1', '1456/4', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K33a', 'K33b', 'K33c', 'K33d', 'bounded parallel release-runner group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion', '0.194420', '0.175729', '-9.61%', '+28832.73%', 'self-compile free')
K34_CORE_TOKENS = ('talma_k34', 'tiers/talma_k33/', 'copy identity 98/98', '98 pinned sha256 rows', '87 retained tiers', '100 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules', '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma', '07b2e9e0268e37a409c5ec8db2f1898ed47aacadd22e22061c7ffb38ea59261c', 'current/lib/cmp/base.talma', 'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma', '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma', 'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma', 'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k34_release.py', 'current/test/k34_release_policy.py', 'K34 RELEASE OK', 'K34 RELEASE POLICY OK', 'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1361279', '41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623', '1359881', '63e8a2cd3f91d912ca216842ba453f56cfa00eaa65d23b2f1c49e7f6d13c1259', '2495803', '15913', '2479890', '89810064', '7908968', '81901096', '2499060', '17907', '2481153', '89927824', '7940872', '81986952', '2477896', '81869192', '2483147', '82018856', 'mlRewriteParamsGo', 'mlRewriteParams', 'mlLoadProgram', '997/15952', '1/32', '0/0', '1994/31904', '1/16', '973/15568', '23/368', '48/768', '24/384', '21/336', '3/48', '78/1248', '39/624', '31/496', '8/128', '106/1696', '53/848', '44/704', 'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776', 'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3', '28336', '973/1', '1946/2', '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts', 'leak-check trigger', '--leak-check=no', 'single-input limitation', 'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma', 'current/test/k11_inline_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2', 'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note', 'candidate 3 root-drop implementation has not started', 'OUTCOME T-C3=not met', 'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K34a', 'K34b', 'K34c', 'K34d', 'bounded parallel policy group', 'bounded parallel release-runner group', 'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion')

K35_CORE_TOKENS = (
    'talma_k35', 'tiers/talma_k34/', 'copy identity 100/100', '100 pinned sha256 rows', '88 retained tiers',
    '102 files', '1 changed compiler-source file', '18 `current/lib/cmp/*.talma` modules',
    '17 `current/lib/cmp/*.talma` modules', '19 compiler source files', 'current/lib/cmp/loader.talma',
    'f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f', 'current/lib/cmp/base.talma',
    'bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54', 'current/lib/cmp/borrow.talma',
    '1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77', 'current/lib/cmp/rc.talma',
    'ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0', 'current/src/compiler.talma',
    'b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c', 'current/test/k35_release.py',
    'current/test/k35_release_policy.py', 'K35 RELEASE OK', 'K35 RELEASE POLICY OK',
    'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md', '1361698',
    '9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd', '1360300',
    '3b1df0a9f2ca9e72521d68a4297d755a2b0530fb672a12ff8f3cadbc0b7c57dc', '2499060', '17907', '2481153',
    '89927824', '7940872', '81986952', '2503394', '18512', '2484882', '90085344', '7950640', '82134704',
    '2480548', '81977248', '2485487', '82144408', 'mlBuildExportMap', 'mlExtractUsePath', 'mlExternNameOf',
    'mlFinishRoot', 'mlCollectExternName', 'mlMergeExternForm', 'mlLoadProgram', '454/7264', '81/1296',
    '69/1104', '1/40', '23/368', '9/216', '1/32', '0/0', '605/9704', '10/184', '3/48',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3', '28336', '43/712', '23/1', '46/2',
    '21 errors from 5 contexts', '30811 errors from 52 contexts', '0 errors from 0 contexts',
    'leak-check trigger', '--leak-check=no', 'single-input limitation',
    'current/test/k14_select_probe.talma', 'current/test/k9_compiler_probe.talma',
    'current/test/k11_inline_probe.talma', 'fault_per_cycle_malloc_equality=yes', 'candidate 2 slice 2',
    'non-escaping transient builders', 'escape analysis', 'explicitly deferred', 'remaining-debt note',
    'candidate 3 root-drop implementation has not started', 'OUTCOME T-C3=not met',
    'no target is marked met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'K35a',
    'K35b', 'K35c', 'K35d', 'bounded parallel policy group', 'bounded parallel release-runner group',
    'concurrency-safe policy cache', 'no timing threshold', 'no CI timing assertion',
)

K37_CORE_TOKENS = (
    'talma_k37', 'stored loader record tuple cell release', 'tiers/talma_k36/',
    'copy identity 82/82', '82 pinned sha256 rows', '90 retained tiers', '83 files',
    '1 changed compiler-source file', '18 unchanged compiler source files',
    '19 compiler source files', 'current/lib/cmp/loader.talma',
    '78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a',
    'f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f',
    'current/test/loader_stored_records_release.py', 'K37 RELEASE OK', 'K37a', 'B-STORED-RECORDS',
    'current/OWNERSHIP_RELEASE.md', 'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md', 'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md',
    '1364180', '1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e', '1361698',
    '9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd', '454/14528', '23/368',
    '9/216', '486/15112', '6/120', '32/840', '31/816', 'mlCollectExportNamesGo',
    'mlCollectExternName', 'mlMergeExternForm', 'mlFreeStoredCellsGo', 'mlFreeStoredCells',
    'mlFreeModuleStoredCellsGo', 'mlReleaseStoredRecords', '2503394', '18512', '2484882',
    '90085344', '7950640', '82134704', '2508929', '19031', '2489898', '90264696', '7966712',
    '82297984', '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790', '16491',
    '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3', '28336', '1/1', '2270/5',
    '21/5', '30811/52', '3/48', '3/72', '0.188478', '0.170555', '-9.51%', '+34501.82%',
    'self-compile free', 'OUTCOME T-C3=not met', 'no target is marked met', 'T-C3 is not met',
    'rows=79', 'closure:3', 'F049', 'F070', 'carried', 'F079', 'resolved', 'candidate 2 slice 2',
    'non-escaping transient builders', 'escape analysis', 'explicitly deferred',
    'remaining-debt note', 'candidate 3 root-drop implementation has not started',
    'single-input limitation', 'current/test/k14_select_probe.talma',
    'fault_per_cycle_malloc_equality=yes', 'leak-check trigger', '--leak-check=no',
    'stale element pointers', '`raw_buf_list` process-lifetime owner contract',
    'no timing threshold', 'no CI timing assertion',
    'no compiler pass or translation rule changed', 'current/GATE_ARCHITECTURE.md',
    'current/frozen_history_manifest.json', 'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py', 'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py', 'current/test/historical_evidence_policy.py',
    'current/test/gate_cost_policy.py', 'current/test/build_frozen_history_manifest.py',
)

K38_CORE_TOKENS = (
    'talma_k38', 'loader allocation record release', 'tiers/talma_k37/',
    'copy identity 83/83', '83 pinned sha256 rows', '91 retained tiers', '84 files',
    '1 changed compiler-source file', '18 unchanged compiler source files',
    '19 compiler source files', 'current/lib/cmp/loader.talma',
    '1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609',
    '78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a',
    'current/test/loader_alloc_records_release.py', 'K38 RELEASE OK', 'K38a',
    'B-LOADER-ALLOC-RECORDS', 'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md', 'current/MULTI_COMPILE_BASELINE.md',
    'current/COMPILER_BENCHMARK.md', 'current/GATE_COST.md',
    '1366982', 'dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae',
    '1364180', '1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e',
    '12792/1024144', '12797/1024544', '12777/1022160', '19/2280', '1/104',
    '24/1984', '22/1760', '1/120', '80/6504', '87/7064', 'source_entry_growth=5/400',
    '2508929', '19031', '2489898', '90264696', '7966712', '82297984',
    '2515635', '31868', '2483767', '90486688', '8992288', '81494400',
    '2477106', '2496564', 'mlFreeEntryCellsGo', 'mlFreeEntryCells',
    'mlFreeModuleAllocRecordsGo', 'mlFreeContextRecord', 'mlReleaseAllocRecords',
    '3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790', '16491',
    '280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985', '15441',
    'b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d', '28776',
    'f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3', '28336',
    '1/1', '21/5', '30811/52', '0 errors from 0 contexts',
    'pre-cleanup snapshot', 'no post-cleanup snapshot',
    '0.188823', '0.172013', '-8.90%', '+57841.82%',
    'self-compile free', 'OUTCOME T-C3=not met', 'no target is marked met',
    'T-C3 is not met', 'rows=79', 'closure:3', 'F049', 'F070', 'carried',
    'F079', 'resolved', 'candidate 2 slice 2', 'non-escaping transient builders',
    'escape analysis', 'explicitly deferred', 'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'single-input limitation', 'current/test/k14_select_probe.talma',
    'current/test/k9_compiler_probe.talma', 'current/test/k11_inline_probe.talma',
    'fault_per_cycle_malloc_equality=yes', 'leak-check trigger', '--leak-check=no',
    'stale element pointers', '`raw_buf_list` process-lifetime owner contract',
    'no timing threshold', 'no CI timing assertion',
    'no compiler pass or translation rule changed', 'current/GATE_ARCHITECTURE.md',
    'current/frozen_history_manifest.json', 'current/test/frozen_history_audit.py',
    'current/test/gate_policy_suite.py', 'current/test/gate_architecture_policy.py',
    'current/test/current_tier_policy.py', 'current/test/historical_evidence_policy.py',
    'current/test/gate_cost_policy.py', 'current/test/build_frozen_history_manifest.py',
)


K39_CORE_TOKENS = (
    'talma_k39', 'measurement and docs tier', '0 changed compiler-source files',
    'no compiler source or seed change', 'no ownership release rung',
    'no workload rerun performed in k39', 'no compiler benchmark rerun',
    'fresh k31 workload rerun', 'tiers/talma_k31/frozen.clif', '1360293',
    '7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa',
    'not on the `talma_k39` or `talma_k38` seed',
    'no later workload rerun through `talma_k39` exists',
    '0.163000', '1.77x', '0.011635', '1.22x', '0.140291', '1.98x',
    '0.087715', '0.96x', '0.192703', '0.75x', '0.011309', '1.20x', '13.67x',
    'T-W1', 'T-W2', 'T-W3', 'T-W4', 'T-W5', 'T-D1', 'T-D2', 'T-D3',
    'T-C3', 'T-C4', 'no new target is marked met', 'no target is changed',
    'OUTCOME T-C3=not met', 'F049', 'F070', 'carried', 'F079', 'resolved',
    'rows=79', 'closure:3', 'candidate 2 slice 2', 'explicitly deferred',
    'candidate 3 root-drop implementation has not started',
    'no timing threshold', 'no CI timing assertion',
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
K51_CORE_TOKENS = (
    'talma_k51',
    'immediate-parent compiler benchmark policy tier',
    'record-only gate/policy tier',
    'tiers/talma_k50/',
    'copy identity 92/92',
    '92 pinned sha256 rows',
    '104 retained tiers',
    '94 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K51a',
    'K50a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k50/COMPILER_BENCHMARK.md',
    'current/COMPILER_BENCHMARK_PARENT.md',
    'current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md',
    'immediate_parent_tier=talma_k50',
    'copy-identity mode',
    'numeric mode',
    'compiler_sources_identical=19/19',
    'changed_compiler_sources=0',
    'immediate_parent_delta=0 (derived by copy identity)',
    'no_timing_run_required=yes',
    'current/test/compiler_benchmark_policy.py',
    'no live timing in CI',
    'no timing threshold',
    'no CI timing assertion',
    'historical audit of k44-k49 and k50',
    'k16 through k43 carry only the k14 comparison',
    'k44 +0.40% versus k43',
    '-0.09% median delta',
    '+1.24% mean pair',
    '+0.54% median pair',
    'noise-level, unproven',
    'k45 and k48 record-only derived 0 by copy identity',
    'k46 report -1.59%',
    '-0.64% median',
    '-0.95% mean',
    'k47 report -0.83%',
    '+0.89% median',
    '+1.55% mean pair',
    'k49 report -0.07%',
    '-0.54% median',
    '-0.28% mean',
    'k50 failed strict',
    'current host/session',
    'both compilers compiling the child source/lib',
    '21 alternating pairs',
    'no quiet-host gating or layout control',
    'rule applies to all future compiler-changing tiers',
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
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'T-W3',
    'not met',
    'thresholds unchanged',
    'objective 2 paused at `talma_k43`',
    'candidate 2 slice 2',
    'non-escaping transient builders',
    'escape analysis',
    'explicitly deferred',
    'remaining-debt note',
    'candidate 3 root-drop implementation has not started',
    'no process-exit registry or arena',
    'current/PROPOSAL.md',
    'current/FREEZE_READINESS.md',
    'current/GATE_COST.md',
    'current/GATE_ARCHITECTURE.md',
    'current/OWNERSHIP_RELEASE.md',
    'current/LIVE_HEAP_CLASSIFICATION.md',
    'current/MULTI_COMPILE_BASELINE.md',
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
    'STOP record and root-cause analysis',
    'Root-cause experiment and STOP record',
    'tiers/talma_k49/',
    'copy identity 92/92',
    '92 pinned sha256 rows',
    '103 retained tiers',
    '92 files',
    '0 changed compiler-source files',
    '19 unchanged compiler source files',
    '19 compiler source files',
    'current/lib/cmp/emit.talma',
    'bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991',
    'current/src/compiler.talma',
    '9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f',
    'current/frozen.clif',
    '1535983',
    'e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641',
    'clif_A == clif_B == clif_C == current/frozen.clif',
    'K50a',
    'K49a',
    'no compiler source or seed change',
    'no compiler pass or translation rule changed',
    'no new B-* step',
    'no compiler benchmark rerun',
    'current/COMPILER_BENCHMARK.md stays unchanged',
    'no committed workload record rewrite in k50',
    'no matched parent/child json_filter rerun is recorded in k50',
    'k31 workload record preserved',
    'no talma_k50 performance tier landed',
    '0.096175',
    '0.083319',
    '-13.37%',
    '0.080',
    '1.68x',
    '1.18x',
    '1.50x',
    '1.25x',
    '0.232293',
    '0.209050',
    '-10.01%',
    '140180',
    '133180',
    'no non-free metric above 10%',
    'scaling fixtures',
    '0.208568',
    '0.208361',
    '-0.10%',
    '0.207700',
    '0.208862',
    '+0.56%',
    '0.208040',
    '0.210328',
    '+1.10%',
    '0.236475',
    '0.237635',
    '+0.49%',
    '1,535,983',
    '1,567,553',
    '1,567,559',
    '1,599,409',
    '1,582,591',
    '+31,570',
    '+31,576',
    '+63,426',
    '+46,608',
    '+8,504',
    '+15,432',
    '+11,696',
    '0.204296',
    '0.202712',
    '-0.78%',
    '0.201480',
    '0.203102',
    '+0.81%',
    '0.206546',
    '0.208474',
    '+0.93%',
    '0.206850',
    '0.207563',
    '+0.34%',
    '-0.504%',
    '-0.120%',
    '+1.146%',
    '+0.348%',
    'byte-identical compiler-source CLIF',
    'jNumGo',
    'jExpect',
    'jRec',
    '31,850',
    '6,928',
    'compact emit-time `jRec` control',
    'differently structured `jRec` implementation',
    'immediately after this k50 STOP record tier',
    'separate bounded gate and policy charter',
    'no quiet-host gating or layout control',
    'k16 through k43 carry only the k14 comparison',
    '-0.09%',
    '+1.24%',
    '+0.54%',
    '-0.64%',
    '-0.95%',
    '-0.83%',
    '+0.89%',
    '+1.55%',
    '-0.07%',
    '-0.54%',
    '-0.28%',
    'objective 2 paused at `talma_k43`',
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
    'T-W1',
    'T-W2',
    'T-W4',
    'T-W5',
    'T-W3',
    'not met',
    'thresholds unchanged',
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
    '38,712',
    '53,486',
    '7,575',
    '8,879',
    '9100 8082',
    '36400 16383',
    '145600 39028',
    '-0.61%',
    '-1.05%',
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


def fail(message):
    print(f"FINDINGS POLICY FAIL: {message}")
    sys.exit(1)


def read_text(path, label):
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {label}: {exc}")


def parse_closure_rows(root, label, rel, section, expected):
    text = read_text(root / rel, rel)
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.strip().startswith(section):
            start = index
            break
    if start is None:
        fail(f"{rel} missing section {section}")
    index = start
    while index < len(lines) and not lines[index].startswith("|"):
        index += 1
    if index >= len(lines):
        fail(f"{rel} section {section} has no table")
    header = [cell.strip() for cell in lines[index].strip().strip("|").split("|")]
    index += 2
    rows = []
    while index < len(lines) and lines[index].startswith("|"):
        cells = [cell.strip() for cell in lines[index].strip().strip("|").split("|")]
        if len(cells) != len(header):
            fail(f"{rel} section 7 row {len(rows) + 1} has {len(cells)} cells expected {len(header)}")
        rows.append(dict(zip(header, cells)))
        index += 1
    if len(rows) != expected:
        fail(f"{rel} section 7 row count is {len(rows)} expected {expected}")
    keys = [f"{label}:7:{i}" for i in range(1, expected + 1)]
    return keys


def parse_register(root):
    rel = "docs/FINDINGS.md"
    text = read_text(root / rel, rel)
    lines = text.splitlines()
    header = None
    header_index = None
    for index, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(column in cells for column in REQUIRED_COLUMNS):
            header = cells
            header_index = index
            break
    if header is None:
        fail(f"{rel} missing register table header with required columns")
    rows = []
    for index in range(header_index + 2, len(lines)):
        line = lines[index]
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != len(header):
            fail(f"{rel} row {len(rows) + 1} has {len(cells)} cells expected {len(header)}")
        rows.append(dict(zip(header, cells)))
    if not rows:
        fail(f"{rel} has no data rows")
    return header, rows


def check_source_cell(cell, row_label, valid_sources):
    if not cell:
        fail(f"{row_label} has empty source")
    parts = [part.strip() for part in re.split(r"[,;]", cell) if part.strip()]
    if not parts:
        fail(f"{row_label} has empty source")
    keys = []
    for part in parts:
        match = SOURCE_RE.match(part)
        if not match:
            fail(f"{row_label} has malformed source key: {part}")
        key = part
        if not key.startswith("closure:") and key not in valid_sources:
            fail(f"{row_label} references unknown source row: {key}")
        keys.append(key)
    return keys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()

    expected_sources = []
    for label, rel, section, expected in CLOSURES:
        expected_sources.extend(parse_closure_rows(root, label, rel, section, expected))
    valid_sources = set(expected_sources)

    header, rows = parse_register(root)
    ids = set()
    source_counts = {key: 0 for key in expected_sources}
    closure_counts = {}
    kinds = {kind: 0 for kind in KINDS}
    f077_source = None
    f078_source = None
    f079_source = None

    for index, row in enumerate(rows, 1):
        row_label = f"docs/FINDINGS.md row {index}"
        values = {name: row[name] for name in REQUIRED_COLUMNS}
        if not values["id"]:
            fail(f"{row_label} has empty id")
        if values["id"] in ids:
            fail(f"duplicate id: {values['id']}")
        ids.add(values["id"])
        row_label = f"docs/FINDINGS.md row {index} (id {values['id']})"
        kind = values["kind"]
        if kind not in KINDS:
            fail(f"{row_label} has invalid kind: {kind!r}")
        kinds[kind] += 1
        for field in ("owner", "reproducer or pointer", "trigger", "status", "closure criterion"):
            if not values[field]:
                fail(f"{row_label} has empty {field}")
        keys = check_source_cell(values["source"], row_label, valid_sources)
        for key in keys:
            if key.startswith("closure:"):
                closure_counts[key] = closure_counts.get(key, 0) + 1
            else:
                source_counts[key] += 1
        if values["id"] == "F077":
            f077_source = keys
        if values["id"] == "F078":
            f078_source = keys
        if values["id"] == "F079":
            f079_source = keys

    for key in expected_sources:
        count = source_counts[key]
        if count == 0:
            fail(f"carried row dropped or unmapped: {key}")
        if count > 1:
            fail(f"carried row mapped {count} times: {key}")

    if len(rows) != 79:
        fail(f"docs/FINDINGS.md row count is {len(rows)} expected 79")
    if "F077" not in ids:
        fail("F077 row missing")
    if f077_source != ["closure:1"]:
        fail(f"F077 source must be closure:1, got {f077_source!r}")
    if "F078" not in ids:
        fail("F078 row missing")
    if f078_source != ["closure:2"]:
        fail(f"F078 source must be closure:2, got {f078_source!r}")
    if "F079" not in ids:
        fail("F079 row missing")
    if f079_source != ["closure:3"]:
        fail(f"F079 source must be closure:3, got {f079_source!r}")
    closure_numbers = []
    for key, count in sorted(closure_counts.items(), key=lambda item: int(item[0].split(":")[1])):
        number = int(key.split(":")[1])
        if count != 1:
            fail(f"closure row mapped {count} times: {key}")
        closure_numbers.append(number)
    expected_numbers = list(range(1, len(closure_numbers) + 1))
    if closure_numbers != expected_numbers:
        fail(f"closure source keys not contiguous from 1: {sorted(closure_numbers)}")
    if closure_numbers != [1, 2, 3]:
        fail(f"closure source keys are {closure_numbers} expected [1, 2, 3]")

    by_id = {row["id"]: row for row in rows}
    for rid in ("F004", "F008", "F011", "F029", "F035", "F072", "F074"):
        row = by_id.get(rid)
        if row is None:
            fail(f"missing carried row {rid}")
        if row["status"] != "resolved":
            fail(f"{rid} status is {row['status']} expected resolved")
    carried_dispositions = {
        "F004": "deferred; owned by `talma_r5` measurement against B-tree/CHAMP; AVL retained",
        "F008": "carried/documented; one 48-byte `Stat` cell per call; no non-allocating carrier in this arc",
        "F011": "open; `talma_r5` re-probes chosen map/set shapes and `talma_r8` re-probes generic/JSON shapes; non-fire records mechanism, owner, trigger; no reuse claim without measured evidence",
        "F029": "carried/documented; `talma_r1` registry records one-cell `Stat` and single-threaded scratch; item 6 threads must revisit",
        "F035": "carried; no formatting trap or emission change; `talma_r4` failure channel does not silently change s4 builtins",
        "F072": "carried; `check` timeout 20 minutes and `platform-arm64` timeout 15 minutes; measured spread `9m20s`-`14m20s` plus x6 `9m20s`/`9m52s`/`13m24s` and post-merge `12m44s`/`13m31s`; `14m00s` warning reference; correctness-only, no timing assertion",
        "F074": "derived `O(M^2)` graph and `O(N)` lookup/rewrite bounds; no throughput claim; 18 modules bound `18^2 = 324` per full scan",
    }
    for rid, expected_disposition in carried_dispositions.items():
        row = by_id[rid]
        if row["carried disposition"] != expected_disposition:
            fail(
                f"{rid} carried disposition changed: {row['carried disposition']!r} "
                f"expected {expected_disposition!r}"
            )
    target_tokens = {
        "F020": (
            "current/FREEZE_READINESS.md", "current/COMPILER_BENCHMARK.md",
            "current/test/f020_literal_temp.talma",
            "tiers/talma_s3/test/u2_wrappers.talma",
            "tiers/talma_s3/test/u4_decode.talma",
            "MALLOC == FREE", "LIVE == 0", "Valgrind", "K2c",
        ),
        "F027": (
            "current/FREEZE_READINESS.md", "current/COMPILER_BENCHMARK.md",
            "current/test/owned_diag_helper_param.talma",
            "current/test/f027_errcode_min.talma",
            "MFL 5 1 4", "MFL 1 0 1", "MALLOC == FREE", "LIVE == 0",
            "Valgrind", "K2b",
        ),
        "F045": (
            "current/FREEZE_READINESS.md", "current/COMPILER_BENCHMARK.md",
            "current/test/f045_tail_builder.talma",
            "MFL 17 1 16", "MFL 17 17 0", "MALLOC == FREE", "LIVE == 0",
            "Valgrind", "K2d",
        ),
        "F065": (
            "current/FREEZE_READINESS.md", "current/COMPILER_BENCHMARK.md",
            "current/test/owned_diag_helper_param.talma",
            "current/test/f027_errcode_min.talma",
            "tiers/talma_r3/test/owned_diag_helper_param.talma",
            "MFL 5 1 4", "MFL 1 0 1", "MALLOC == FREE", "LIVE == 0",
            "Valgrind", "K2b",
        ),
        "F069": (
            "current/FREEZE_READINESS.md", "current/COMPILER_BENCHMARK.md",
            "current/test/f069_i64min.talma",
            "tiers/talma_k2/frozen.clif",
            "expected immediate 64-bit integer operand",
            "iconst.i64 -9223372036854775808",
            "K3b", "Valgrind", "10%",
        ),
        "F077": (
            "current/FREEZE_READINESS.md", "current/COMPILER_BENCHMARK.md",
            "current/test/f077_tuple_no_malloc.talma",
            "tiers/talma_k2/frozen.clif", "exit 139",
            "F077 ok", "%malloc", "MFL 3 0 3", "Valgrind", "K3c",
            "F013", "F061",
        ),
        "F013": (
            "current/FREEZE_READINESS.md", "current/COMPILER_BENCHMARK.md",
            "current/test/f013_data_no_malloc.talma",
            "tiers/talma_k2/frozen.clif", "exit 139",
            "F013 ok", "MALLOC == FREE", "LIVE == 0",
            "MALLOC > 0", "Valgrind", "K3d", "10%",
        ),
        "F061": (
            "current/FREEZE_READINESS.md", "current/COMPILER_BENCHMARK.md",
            "current/test/f061_raw_ptr_field.talma",
            "current/test/f013_data_no_malloc.talma",
            "tiers/talma_k2/frozen.clif", "exit 139",
            "ABCD", "MFL 2 2 0", "MALLOC == FREE", "LIVE == 0",
            "MALLOC > 0", "Valgrind", "raw `ptr` fields remain unowned",
            "K3d", "10%",
        ),
        "F037": (
            "current/FREEZE_READINESS.md",
            "benchmarks/workloads/README.md",
            "benchmarks/workloads/RESULTS.md",
            "benchmarks/workloads/run.sh",
            "benchmarks/workloads/literal_search/literal_search.talma",
            "benchmarks/workloads/dir_walk/dir_walk.talma",
            "benchmarks/workloads/json_filter/json_filter.talma",
            "benchmarks/workloads/expr_interp/expr_interp.talma",
            "benchmarks/workloads/sort_map/sort_map.talma",
            "benchmarks/workloads/literal_search/",
            "benchmarks/workloads/dir_walk/",
            "benchmarks/workloads/json_filter/",
            "benchmarks/workloads/expr_interp/",
            "benchmarks/workloads/sort_map/",
            "K4b", "K4c", "talma_k6", "arcs/closure/ARC-AMENDMENT.md", "not closed in `talma_k5`", "F008", "F029", "documented", "named-tool-need rule",
        ),
        "F051": (
            "current/FREEZE_READINESS.md",
            "benchmarks/workloads/README.md",
            "benchmarks/workloads/RESULTS.md",
            "benchmarks/workloads/run.sh",
            "benchmarks/workloads/literal_search/",
            "benchmarks/workloads/dir_walk/",
            "benchmarks/workloads/json_filter/",
            "benchmarks/workloads/expr_interp/",
            "benchmarks/workloads/sort_map/",
            "K4b", "K4c", "talma_k6", "arcs/closure/ARC-AMENDMENT.md", "not closed in `talma_k5`", "F008", "F029", "documented", "named-tool-need rule",
        ),
        "F078": (
            "current/FREEZE_READINESS.md",
            "current/COMPILER_BENCHMARK.md",
            "current/test/f078_stat_binding_drop.talma",
            "current/test/f078_nested_let_control.talma",
            "benchmarks/workloads/dir_walk/dir_walk.talma",
            "tiers/talma_k4/frozen.clif",
            "MFL 1 0 1", "MFL 1 1 0",
            "MFL 1108 45 1063", "MFL 1108 1108 0",
            "MFL 4180 4180 0", "MFL 16468 16468 0",
            "MALLOC == FREE", "LIVE == 0", "MALLOC > 0",
            "Valgrind", "48 bytes in 1 blocks",
            "51,024 bytes in 1,063 blocks", "146 errors from 146 contexts",
            "K5a", "K5b", "K5c", "10%", "talma_k6", "F008", "F029",
        ),
        "F004": (
            "current/BOTTLENECK_RESULTS.md", "arcs/closure/ARC-CLOSURE.md",
            "arcs/prereqs/MAP-SET-VERDICT.md", "tiers/talma_r5/RESULTS.md",
            "-16.26%", "-23.74%", "-15.87%", "-15.34%",
            "+37.60%", "+52.74%", "-8.45%", "+4.63%",
            "R5-CANON", "10%", "reopen", "phase-2", "bdu", "bjq",
        ),
        "F008": (
            "current/BOTTLENECK_RESULTS.md", "arcs/closure/ARC-CLOSURE.md",
            "arcs/prereqs/FAILURE-CHANNEL.md",
            "current/test/f078_stat_binding_drop.talma",
            "benchmarks/workloads/dir_walk/dir_walk.talma",
            "benchmarks/workloads/RESULTS.md",
            "MFL 1 1 0", "MFL 1108 1108 0", "48", "Stat",
            "reopen", "owner", "trigger",
        ),
        "F029": (
            "current/BOTTLENECK_RESULTS.md", "arcs/closure/ARC-CLOSURE.md",
            "platform/lib/targets/linux-glibc-x86_64/std/os.talma",
            "platform/lib/targets/linux-glibc-aarch64/std/os.talma",
            "osPathScratch", "osStatScratch", "single-threaded",
            "no thread-safety claim", "arcs/prereqs/STRUCTURE-REGISTRY.md",
            "MFL 1 1 0", "48", "reopen", "owner", "trigger",
        ),
        "F011": (
            "current/BOTTLENECK_RESULTS.md", "arcs/closure/ARC-CLOSURE.md",
            "current/lib/cmp/reuse.talma",
            "tiers/talma_c3/test/arr_rebuild.talma",
            "tiers/talma_r8/test/reuse/reuse_buffer_nofire.talma",
            "tiers/talma_tier18/test/reuse/reuse_fires_clean.talma",
            "store.i64", "MFL 4 4 0", "MFL 3 2 1", "exit 7",
            "reopen", "no reuse claim",
        ),
        "F035": (
            "current/BOTTLENECK_RESULTS.md", "arcs/closure/ARC-CLOSURE.md",
            "benchmarks/strings/format_ops/format_ops.talma",
            "benchmarks/strings/format_ops_raw.talma",
            "tiers/talma_s4/RESULTS.md", "w8_format_pure",
            "1701.0", "1725.000", "reopen",
        ),
        "F072": (
            "current/BOTTLENECK_RESULTS.md", "arcs/closure/ARC-CLOSURE.md",
            "51197663069", "51197675427", "51206474042", "51183798596",
            "602 s", "111 s", "20", "15", "reopen", "ci_policy.py",
        ),
        "F074": (
            "current/BOTTLENECK_RESULTS.md", "arcs/closure/ARC-CLOSURE.md",
            "arcs/compiler/ARC-PROPOSAL.md",
            "tiers/talma_x7/test/module_manifest.tsv",
            "current/COMPILER_BENCHMARK.md",
            "O(M^2)", "O(N)", "324", "0.096290", "0.094073", "0.096337",
            "0.98x", "1.02x", "reopen",
        ),
    }
    for rid, tokens in target_tokens.items():
        row = by_id.get(rid)
        if row is None:
            fail(f"missing target row {rid}")
        if row["status"] != "resolved":
            fail(f"{rid} status is {row['status']} expected resolved")
        for token in tokens:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing evidence token: {token}")
    f079 = by_id.get("F079")
    if f079 is None:
        fail("missing open tracking row F079")
    for field in ("owner", "reproducer or pointer", "trigger", "status", "closure criterion", "source", "carried disposition"):
        if not f079[field]:
            fail(f"F079 has empty {field}")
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
        "tiers/talma_r8/RESULTS.md", "tiers/talma_r8/FREEZE_READINESS.md",
        "current/test/f079_buffer_rebuild_drop.talma",
        "current/test/f079_buffer_rebuild_control.talma",
        "talma_k16", "before-failing", "MFL 3 2 1",
        "definitely lost: 40 bytes in 1 blocks", "Valgrind",
        "after-passing", "MALLOC == FREE", "LIVE == 0", "MALLOC > 0",
        "Valgrind clean", "MFL 3 3 0", "byte-identical output",
        "fire-on-fault", "K16b", "falsifier",
        "current/BOTTLENECK_RESULTS.md", "current/FREEZE_READINESS.md",
        "arcs/closure/ARC-CLOSURE.md",
    ):
        if token not in f079["closure criterion"]:
            fail(f"F079 closure criterion missing evidence token: {token}")


    met_claim_re = re.compile(
        r"(?i)\bT-C3\b[^\n]{0,80}\b(?:is|are|was|were)\s+(?:now\s+)?met\b"
        r"|\bT-C3\s+met\b"
    )
    for rid, source_key in (("F049", "prereqs:7:49"), ("F070", "compiler:7:19")):
        row = by_id.get(rid)
        if row is None:
            fail(f"missing carried row {rid}")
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
        ):
            if token not in row["reproducer or pointer"]:
                fail(f"{rid} reproducer pointer missing token: {token}")
        if row["owner"] != "long-lived compiler ownership, cleanup, and memory safety objective":
            fail(f"{rid} owner is {row['owner']} expected long-lived cleanup owner")
        if "any release implementation in the long-lived compiler ownership, cleanup, and memory safety objective" not in row["trigger"]:
            fail(f"{rid} trigger missing long-lived release trigger")
        for token in (
            "k1", "k18", "current/BUFFER_RELEASE_PROPOSAL.md",
            "2468649", "2468593", "88864584", "2467593", "3600000",
            "instrument limits", "falsifier", "decision request",
            "T-C3", "T-C4", "not met", "no target is marked met",
            "current/test/multi_compile_driver.talma",
            "current/test/multi_compile.py",
            "current/MULTI_COMPILE_BASELINE.md",
            "replacement `T-C3` steady-state invariant",
            "long-lived compiler ownership, cleanup, and memory safety objective",
            "talma_k20", "current/OWNERSHIP_RELEASE.md",
            "2468146", "9239", "2458907", "9180", "9183",
            "3949664", "3950016",
            "talma_k21", "2474395", "9276", "2465119",
            "7688592", "81388624", "3735856", "26 blocks",
            "98416", "5 blocks",
            "talma_k22", "current/INVALID_READ_TRIAGE.md",
            "current/test/k22_valgrind_triage.py",
            "30772", "30811", "2478444", "9296", "2469148",
            "89205616",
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
            "T-C3 is not met",
            "k25", "current/OWNERSHIP_RELEASE.md",
            "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k25_release.py", "current/test/k25_release_policy.py",
            "2484236", "11714", "2472522", "89395592", "7771896", "81623696",
            "2353/79024", "2357/79136", "2356/69352",
            "borrow_reuse_tables", "1221/39072", "1131/30184", "1/9768",
            "1223/39136", "1133/30216", "1/9784", "0 blocks / 0 bytes",
            "1359508", "82 files", "78 retained tiers", "2 changed compiler-source files",
            "candidate 2 slice 2", "explicitly deferred",
            "candidate 3 root-drop implementation has not started",
            "T-C3 is not met",
            "talma_k26", "current/OWNERSHIP_RELEASE.md",
            "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k26_release.py", "current/test/k26_release_policy.py",
            "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
            "193455/5749512", "7365/2074176",
            "193544/5742432", "7364/2057792",
            "4/26216", "2/16408", "2/9808", "0 blocks / 0 bytes",
            "1359822", "84 files", "79 retained tiers", "1 changed compiler-source file",
            "candidate 2 slice 2", "explicitly deferred",
            "candidate 3 root-drop implementation has not started",
            "no target is marked met", "T-C3 is not met",
            "talma_k27", "current/OWNERSHIP_RELEASE.md",
            "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k27_release.py", "current/test/k27_release_policy.py",
            "2486446", "11738", "2474708", "89470584", "7798448", "81672136",
            "2485215", "11718", "2473497", "89426544", "7798112", "81628432",
            "19/304", "0/0", "1/16", "0 blocks / 0 bytes",
            "1359982", "86 files", "80 retained tiers",
            "1 changed compiler-source file", "current/lib/cmp/loader.talma",
            "23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7",
            "candidate 2 slice 2", "explicitly deferred",
            "candidate 3 root-drop implementation has not started",
            "no target is marked met", "T-C3 is not met",
            "talma_k28", "current/OWNERSHIP_RELEASE.md",
            "current/LIVE_HEAP_CLASSIFICATION.md",
            "current/test/k28_release.py", "current/test/k28_release_policy.py",
            "2486446", "11738", "2474708", "89470584", "7798448", "81672136",
            "2488148", "11777", "2476371", "89532712", "7799496", "81733216",
            "37/888", "0/0", "19/456", "18/432", "1/24", "0 blocks / 0 bytes",
            "1360245", "88 files", "81 retained tiers",
            "1 changed compiler-source file", "current/lib/cmp/loader.talma",
            "399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728",
            "candidate 2 slice 2", "explicitly deferred",
            "candidate 3 root-drop implementation has not started",
            "no target is marked met", "T-C3 is not met",
            "talma_k29", "tiers/talma_k28/", "copy identity 88/88",
            "88 pinned sha256 rows", "82 retained tiers", "90 files",
            "0 changed compiler-source files", "unchanged seed",
            "current/GATE_COST.md", "current/test/k29_gate_cost_policy.py",
            "GATE COST POLICY OK", "K29a", "K29b", "K29c", "K29d",
            "warm assembler target reuse", "bounded parallel release-runner group",
            "validated heap and multi-compile cache",
            "immutable-report Valgrind pin reuse", "no timing threshold",
            "no CI timing assertion",
        ):
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K30_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K31_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K32_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K33_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K34_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K35_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K37_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K38_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K39_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K40_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K41_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K42_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K43_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K44_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K45_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K46_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K47_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K48_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K49_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K50_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        for token in K51_CORE_TOKENS:
            if token not in row["closure criterion"]:
                fail(f"{rid} closure criterion missing token: {token}")
        match = met_claim_re.search(row["closure criterion"])
        if match:
            fail(f"{rid} carries a positive T-C3 met claim: {match.group(0)}")

    kind_summary = ",".join(f"{kind}={kinds[kind]}" for kind in KINDS)
    print(
        f"FINDINGS POLICY OK: rows={len(rows)} "
        f"sources=prereqs={sum(1 for k in expected_sources if k.startswith('prereqs:'))}"
        f",compiler={sum(1 for k in expected_sources if k.startswith('compiler:'))}"
        f",closure={len(closure_numbers)} "
        f"kinds={kind_summary}"
    )


if __name__ == "__main__":
    main()
