# Compiler self-modularization arc closure

**Status:** frozen by `talma_x7`. This record is the closure record for the
compiler self-modularization arc under `talma_compiler/ARC-PROPOSAL.md` §4.9
and the cross-cutting arc in `docs/TOOL_LANGUAGE_PLAN.md`. The approved
proposal `talma_compiler/ARC-PROPOSAL.md` stays byte-identical at sha256
`b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8`; the
ladder amendment `talma_compiler/ARC-AMENDMENT.md` stays byte-identical at
sha256 `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16`.
This record carries the delivered tiers and ladder amendment, the module DAG,
partition, reassignments, exports, and externs, the discriminating self-host
fixed point, the seed chain and old-tier reproductions, inherited gate
preservation and CI timeout, findings and risks disposition, closure criteria
and evidence, and the plan pointer and non-claims.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier. Every measured number below matches the
frozen tier file cited for it.

## 1. Status and scope

`(measured)` This record is frozen by `talma_x7`; `talma_x7` is the closure
record tier of the compiler self-modularization arc. The parent seed is `talma_x6/frozen.clif`. All
nineteen source files of `talma_x6` and `talma_x6/frozen.clif` are copied
byte-identically into `talma_x7/`; `cmp -s` exits 0 for all 20 pairs and every
sha256 equals its `talma_x6` counterpart. `talma_x7/frozen.clif` is 1232448
bytes with sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`, delta 0
from `talma_x6/frozen.clif` and equal to `talma_x5/frozen.clif`. The arc closes
at `talma_x7/frozen.clif`. No compiler source, seed, loader semantics, or
runtime behavior change is made in `talma_x7`; no performance claim is made.
`talma_compiler/ARC-PROPOSAL.md` and `talma_compiler/ARC-AMENDMENT.md` are
unchanged. Scope falsifier: any diff to `talma_compiler/ARC-PROPOSAL.md`,
`talma_compiler/ARC-AMENDMENT.md`, a frozen tier `talma_x1` through
`talma_x6` or `talma_l1`, `STATE.md`, `talma_prereqs/`, an old root, the
assembler, `talma_build.sh`, or a new `talma_x8/` directory; any new committed
`.talma` fixture under `talma_x7/test/`; any performance claim without the
full `docs/PERFORMANCE_DISCIPLINE.md` record.

## 2. Delivered tiers and ladder amendment

`(measured)` The delivered tier table records exact source, seed, and gate
facts from the frozen files and recorded merge commits from git history. The
x7 row claims no merge commit pre-merge; the merge-maintained ledger records
it post-merge.

| tier | decision and record paths | gate record path | merge commit | parent seed | seed size | seed sha256 | seed delta | source lines | source bytes | source sha256 | gate lines | gate bytes | gate sha256 | status |
|---|---|---|---|---|---:|---|---:|---:|---:|---|---:|---:|---|---|
| `talma_x1` | `talma_x1/PROPOSAL.md`, `talma_x1/FREEZE_READINESS.md` | `talma_x1/check-step.sh` | `ac5f2951387edad2d2f99a2c8c1b1f620e6603ae` | `talma_r10/frozen.clif` | 1111902 | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` | 0 | 12208 | 629075 | `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77` | 17804 | 1065738 | `4bc55f038b81ddb242eaf5833482479f85ac358b4c43b1ce45fe9649cad947c4` | delivered; parent-support and gate-adaptation verification |
| `talma_l1` | `talma_l1/PROPOSAL.md`, `talma_l1/FREEZE_READINESS.md` | `talma_l1/check-step.sh` | `a72bd0942768ab8c8adddcc37bc0db01d8ec32bb` | `talma_x1/frozen.clif` | 1120553 | `b5ee717ca4faef4ebc0cb1f616c709446e05f053aaf975413bfaacc07399c024` | +8651 | 12282 | 632261 | `4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b` | 18259 | 1104677 | `876b04497a40737f824ec13dc3eb3c48e7e3222af800ad61965d5bf496cc4aee` | delivered; single-file loader same-name type/variant rule |
| `talma_x2` | `talma_x2/PROPOSAL.md`, `talma_x2/FREEZE_READINESS.md` | `talma_x2/check-step.sh` | `0a21d7651a648d1fc5b69d1c03263c6c15287bfb` | `talma_l1/frozen.clif` | 1225483 | `54bdc3d13d2b331d1128d48c690146ef574a5ce431fb1cfbab49c44d88a793ae` | +104930 | 11037 | 519166 | `a0948206a25dfad616ca5c42d70ea582dfcf75444f7ebcb0507d25eee54d932e` | 18920 | 1152116 | `01af6de9845f24c26e3bedd765b0a397ca4e8b507595d357b9023672305f1f73` | delivered; leaf extraction `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` |
| `talma_x3` | `talma_x3/PROPOSAL.md`, `talma_x3/FREEZE_READINESS.md` | `talma_x3/check-step.sh` | `de012603f33d71cf989134c773bfb1954dee116e` | `talma_x2/frozen.clif` | 1227801 | `560f8f9f7198386026c533723d471fad0c9fa8598c8613d00650af118f38b9da` | +2318 | 7533 | 353326 | `3360a5480c77f232f0b0c5a77d9728860ef12725b7f26bf401d616d88dc87118` | 19598 | 1202478 | `6f27490deddbab53f45b116a8b841e1d60faf6c77ae49009e0d3c197b36bf410` | delivered; front-end extraction `cmp/lexer`, `cmp/parser`, `cmp/data`, `cmp/prelude`, `cmp/mono`, `cmp/elab` |
| `talma_x4` | `talma_x4/PROPOSAL.md`, `talma_x4/FREEZE_READINESS.md` | `talma_x4/check-step.sh` | `07d648473785564a942c01be2b0e0e92e6cee5a8` | `talma_x3/frozen.clif` | 1230571 | `60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d` | +2770 | 1974 | 84432 | `1a58497597bb974ae8911a660f5f1ca8d64af34b1fdff06153d7d29edf7e25ad` | 20345 | 1256048 | `f54184796ad2dcb256c969b0f966d5324c6867b470a033e031dd02003e738cd8` | delivered; middle/back-end extraction `cmp/unroll`, `cmp/borrow`, `cmp/reuse`, `cmp/rc`, `cmp/typecheck`, `cmp/emit` |
| `talma_x5` | `talma_x5/PROPOSAL.md`, `talma_x5/FREEZE_READINESS.md` | `talma_x5/check-step.sh` | `b4ccb520666bfa2c0601df3e1ff1a441570185e9` | `talma_x4/frozen.clif` | 1232448 | `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` | +1877 | 96 | 5164 | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` | 21115 | 1313212 | `64479376ebaf37e5b1d1fb3c76177a4e7b40904ded155d7f745d7037359e6e3e` | delivered; loader extraction, root keeps only `main`, complete 18-module DAG |
| `talma_x6` | `talma_x6/PROPOSAL.md`, `talma_x6/FREEZE_READINESS.md` | `talma_x6/check-step.sh` | `91ae3708d5b6e4596cd320e845623ae77a59105f` | `talma_x5/frozen.clif` | 1232448 | `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` | 0 | 96 | 5164 | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` | 21968 | 1378467 | `a43dc9d673e3814ab3105b8a52708bc8969273bf09066a6f3147d5d91fb45923` | delivered; loader-discriminating self-host fixed-point byte-identical copy tier, four loader arms |
| `talma_x7` | `talma_compiler/ARC-CLOSURE.md`, `talma_x7/PROPOSAL.md`, `talma_x7/FREEZE_READINESS.md` | `talma_x7/check-step.sh` | not claimed pre-merge; recorded post-merge in the merge-maintained ledger | `talma_x6/frozen.clif` | 1232448 | `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` | 0 | 96 | 5164 | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` | 22850 | 1443773 | `bd42e4252ec8237459bae869398b68b33d7e61fcc9eb1406d70d7eb029cdee97` | closing tier; closure record and validator, source and seed byte-identical to `talma_x6` |

`(measured)` Ladder amendment provenance: `talma_compiler/ARC-AMENDMENT.md`
sha256 `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16`
inserted `talma_l1` between `talma_x1` and `talma_x2`. The proposal was staged
and merged at `4a06caf6d5a95e3e32ec6e351e8c141d9a59ade9`; the amendment
introduced with `talma_l1` records that `talma_x2` through `talma_x7` labels
and module assignments are retained unchanged from `talma_compiler/ARC-PROPOSAL.md`
§4.6. The x1 and l1 single-file source hashes are `f6f836b8...` and
`4d121a76...`; the root source hash at x5, x6, and x7 is `e357c7f2...`.
Falsifier: a merge commit differs from git history, a seed or source size or
sha256 differs from the frozen file, a gate record is absent or not
executable, or the amendment hash differs.

## 3. Module boundary DAG, partition, reassignments, exports, and externs

`(measured)` `talma_x7/test/module_manifest.tsv` has 19 rows: eighteen
`cmp/*` modules with tier `talma_x7` and the root `compiler` with tier `root`.
Ranks are `0:2,1:2,2:5,3:5,4:4,root:5`; every dependency edge goes to a
strictly lower rank, and the graph has 0 cycles. `x7_check.py --root .`
checks the exact manifest order, ranks, dependencies, exports, form counts,
and the acyclic order. Exact export lists are in the manifest; the exported
surface count and representative names are recorded per module below.

| module | rank | direct dependencies | forms | exported surface |
|---|---:|---|---:|---|
| `cmp/base` | 0 | none | 26 | 17 names: `applyI64Fn`, `bufData`, `bufLen`, `bufNew`, `bufPush`, `bufPushBytes`, `bufPushCstr`, `bufPushDec`, `cstrLen`, `listData`, `listGet`, `listLen`, `listNew`, `listPush`, `readAll`, `sliceEq`, `sliceEqCstr` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/bytes` | 0 | none | 340 | 318 names: byte, lexer, emit, and loader literals including `biBytesValid`, `biFormatInt`, `clFnName`, `clMallocName`, `mlErrPrivate`, `mlKwUse`, `strlitPrefix` (exact 318-name list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/types` | 1 | `cmp/base`, `cmp/bytes` | 71 | 52 names: type, term, surface, token, entry, layout, and tag helpers including `CallConv`, `CoreType`, `FnSig`, `Program`, `Term`, `Type`, `fnFind`, `prependClosureParam`, `tEq`, `tagOf`, `typeToEmitTag`, `vtFindByTag` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/diag` | 1 | `cmp/base`, `cmp/bytes` | 7 | 5 names: `lexDie`, `mlDiagClear`, `mlDiagSet`, `mlDiagSetMod`, `mlDie` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/names` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 22 | 17 names: `defnConv`, `expectIdent`, `formItem`, `isBuiltin`, `isFormNamed`, `isHeapTypeName`, `isPascal`, `isUnderscore`, `makeSList`, `sidentEqCstr`, `synthAccessorName`, `synthCstrIdent`, `synthCtorName`, `synthDropName`, `synthIdent`, `synthParamList`, `synthTagName` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/lexer` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 37 | 1 name: `tokenize` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/unroll` | 2 | `cmp/base`, `cmp/types` | 16 | 1 name: `unrollDefns` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/borrow` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types` | 29 | 5 names: `borrowMaskFor`, `buildBorrowSigsFix`, `calleeParamEscapes`, `paramEscapesFix`, `scrIsTagReadOnly` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/emit` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types` | 172 | 4 names: `cwBuf`, `cwMake`, `emitProgram`, `emitTargetMarker` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/parser` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 11 | 1 name: `parseUnit` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/data` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | 35 | 4 names: `appendDropWalkers`, `emitTagReadTerm`, `expandDataDecls`, `immediateTagExpr` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/prelude` | 4 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names`, `cmp/lexer`, `cmp/parser` | 47 | 11 names: `formsUseFmt`, `formsUseS3`, `formsUseString`, `formsUseView`, `injectFmtPrelude`, `injectRcPrelude`, `injectStrPrelude`, `injectUtf8Prelude`, `injectViewPrelude`, `lowerStringLits`, `mergePreludeForms` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/mono` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | 95 | 1 name: `monoForms` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/reuse` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/names`, `cmp/borrow` | 35 | 4 names: `buildTransmuteSet`, `consumedByTransmute`, `transmuteBody`, `transmuteSetHas` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/typecheck` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 18 | 2 names: `tEnvFromParams`, `typeCheck` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/elab` | 4 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names`, `cmp/data` | 62 | 1 name: `elaborate` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/rc` | 4 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/names`, `cmp/borrow`, `cmp/reuse`, `cmp/typecheck` | 51 | 2 names: `captureRewriteDefns`, `liftLambdas` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `cmp/loader` | 4 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/lexer`, `cmp/parser`, `cmp/names` | 159 | 1 name: `mlLoadProgram` (exact list in `talma_x7/test/module_manifest.tsv`) |
| `compiler` (root) | 5 | `cmp/base`, `cmp/types`, `cmp/unroll`, `cmp/emit`, `cmp/data`, `cmp/prelude`, `cmp/mono`, `cmp/typecheck`, `cmp/elab`, `cmp/rc`, `cmp/loader` | 1 | none; root exports no name (exact list in `talma_x7/test/module_manifest.tsv`) |

`(measured)` Partition evidence: the parent single-file source
`talma_l1/src/compiler.talma` is 12282 lines, 632261 bytes, sha256
`4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`, with
1244 top-level forms. The 19-file partition holds 1234 non-extern parent
forms verbatim once and 10 parent externs as 19 byte-identical copies.
`talma_x7/test/expected_module_forms.tsv` is byte-identical to
`talma_x6/test/expected_module_forms.tsv` at sha256
`92e61129cdf105c5300f859686dc5a938324dff93117607fd3d2a795250da8b8`,
1344 lines = 1 header + 99 `module_form` + 10 `extern` + 1234 `form`. The
sum of per-module form counts is 1234. No module imports `std/*` or
`std/pre/*`; all 19 module paths are usable normalized relative module ids.
Falsifier: a form is added, changed, duplicated, or lost; an extern copy count
differs; a manifest rank, dependency, export, or form count differs; or any
module form is altered.

`(derived)` Recorded reassignments from the parent single-file source are:
`mlDiagState` bytes to `cmp/diag`; `expectIdent` defn to `cmp/names`;
`typeToEmitTag` defn to `cmp/types`; `prependClosureParam` and
`prependClosureParamGo` defn to `cmp/types`, adding the `cmp/bytes` edge to
`cmp/types`; `isUnderscore` defn to `cmp/names`; the five
`inject*Prelude` defns (`injectRcPrelude`, `injectStrPrelude`,
`injectViewPrelude`, `injectUtf8Prelude`, `injectFmtPrelude`) to `cmp/prelude`
at rank 4 with `cmp/lexer` and `cmp/parser` edges; `cmp/loader` holds 159
forms at rank 4 with seven dependencies and exports `mlLoadProgram`; the root
module holds only `main`, 11 `(use ...)` headers, and the `write` extern;
`cmp/bytes` is not root-imported (the root dependency list has no
`cmp/bytes`). Falsifier: a reassigned form resolves to a different module, a
rank edge is not strictly lower, or a root form beyond `main`, uses, and the
`write` extern appears.

`(measured)` Extern target sets in the 10 parent extern rows: `malloc` 10
copies in `cmp/base`, `cmp/types`, `cmp/unroll`, `cmp/borrow`, `cmp/emit`,
`cmp/data`, `cmp/reuse`, `cmp/elab`, `cmp/rc`, `cmp/loader`; `free` 0 copies
(none); `memcpy` 1 copy in `cmp/base`; `memcmp` 2 copies in `cmp/base` and
`cmp/loader`; `read` 1 copy in `cmp/base`; `write` 2 copies in `cmp/diag`
and the root `compiler`; `open` 1 copy in `cmp/loader`; `close` 1 copy in
`cmp/loader`; `exit` 1 copy in `cmp/diag`; `fputs` 0 copies (none); total
19 byte-identical extern copies. Falsifier: an extern target set differs, a
copy differs in bytes, or the total copy count is not 19.

## 4. Discriminating self-host fixed point

`(measured)` The four `talma_x6` fire-on-fault arms in
`talma_x6/FREEZE_READINESS.md` and the X6d/X6e blocks of
`talma_x6/check-step.sh` discriminate the modular loader and mangling path.
Each arm copies the 19-file x6 tree to scratch, applies a match-nonempty
mutation to scratch `lib/cmp/loader.talma`, builds a fault compiler from the
parent seed `talma_x5/frozen.clif` in file-root mode with `-I <scratch>/lib`
(compile, assemble, and link must succeed), and requires the named failure
against the positive control `B` (unfaulted x6 compiler):

| arm | mutation in scratch `lib/cmp/loader.talma` | observed fault failure | positive control |
|---|---|---|---|
| `loader_mapping` | replace `(mlAddExportEntry mod e line col)` with `0` in `mlBuildExportMap` (1 match) | fault compile exits 1 with `private or unimported name: listLen` on `cmp/types.talma:337:25`; fault compiler compile/assemble/link succeeded | unfaulted `B` self-emit equals `talma_x6/frozen.clif` |
| `loader_mangle` | replace `(mlMangleName 68 ` with `(mlMangleName 69 ` in `mlMangleDefn` (1 match) | fault emit differs from seed (1232448 bytes), has 881 `E$$` defn declarations, and lacks `D$$cmp_2floader$$mlLoadProgram`; fault compiler compile/assemble/link succeeded | unfaulted `B` self-emit equals seed with `D$$cmp_2floader$$mlLoadProgram` and no `E$$` |
| `loader_search` | replace `(mlAppendPairs roots1 idirs)` with `(mlAppendPairs idirs roots1)` in `mlFinishRoot` (1 match) | fault binary on `talma_m1/test/mod_prio/r/main.talma` with `-I talma_m1/test/mod_prio/i` exits 1 (wrong root order picks `v()=11`); fault compiler compile/assemble/link succeeded | unfaulted `B` binary exits 0 (root `v()=33`) |
| `loader_cycle` | replace `(if (icmpNe cyc 0)` with `(if 0` in `mlLoadModule` (1 match) | fault compile on `talma_m1/test/err_cycle_direct/main.talma` exits 0 with 4305-byte CLIF and no `import cycle:`; fault compiler compile/assemble/link succeeded | unfaulted `B` exits 1 with `tier11: b.talma:1:1: import cycle: a` |

`(measured)` Before-failing x5 evidence: `talma_x5/` lacks the 28-file
`talma_x6/` path set, `x6_check.py`, `X6_HASHES`, the X6a-X6f block, and the
four arm labels; a presence check over the x6 path set against a parent-like
x5 path set fails with `X6 PRESENCE FAIL: missing .../talma_x6/check-step.sh`;
`x6_check.py` against the x5 manifest fails with `X6 CHECK FAIL: tier differs
for cmp/base: talma_x5`; against a parent-like path set it fails with
`X6 CHECK FAIL: missing manifest`; the x5 gate has `mlHexChar` X5d only and
none of `loader_mapping`, `loader_mangle`, `loader_search`, `loader_cycle`;
x5 and x6 root source and seed are byte-identical (`cmp -s` exit 0), so the
discriminator is the x6 gate, records, four arms, and manifest tier
`talma_x6`, not source bytes. Falsifier for the arms: any mutation matches
nothing; any fault compiler fails to compile, assemble, or link; any fault
outcome equals the positive control; any positive control fails; or the
before-failing x5 check passes. Pointers: `talma_x6/FREEZE_READINESS.md`,
`talma_x6/check-step.sh` X6d and X6e.

## 5. Seed chain and old-tier reproductions

`(measured)` Per-tier seed chain: `talma_x1` copies `talma_r10/frozen.clif`
(1111902 bytes, `2ac2c6d1...`) and reproduces it; `talma_l1` builds from
`talma_x1/frozen.clif` to 1120553 bytes (`b5ee717c...`, delta +8651) and
self-reproduces; `talma_x2` builds from `talma_l1/frozen.clif` to 1225483
bytes (`54bdc3d1...`, delta +104930); `talma_x3` builds from
`talma_x2/frozen.clif` to 1227801 bytes (`560f8f9f...`, delta +2318);
`talma_x4` builds from `talma_x3/frozen.clif` to 1230571 bytes
(`60d8ce6e...`, delta +2770); `talma_x5` builds from `talma_x4/frozen.clif`
to 1232448 bytes (`85ee4933...`, delta +1877); `talma_x6` copies
`talma_x5/frozen.clif` byte-identically (1232448 bytes, `85ee4933...`, delta
0); `talma_x7` copies `talma_x6/frozen.clif` byte-identically (1232448 bytes,
`85ee4933...`, delta 0, 20/20 `cmp -s` identity). Each modular tier chain
`P -I talma_xN/lib talma_xN/src/compiler.talma` satisfies `clif_A == clif_B`
(gate (5) signal `same` for the byte-identical copy tiers x6 and x7),
`clif_B == clif_C` (hard fixed point), and self-reproduction equals its own
`frozen.clif`. Falsifier: any chain step differs, a self-emit differs from its
seed, or any copy identity pair differs.

`(measured)` Seed symbol counts for x6 and x7: 1133 `^function %` lines,
1134 `function %` occurrences, 1 `%main(`, 881 `^function %D$$`
source-defn declarations with distribution `cmp/base` 26, `cmp/bytes` 0,
`cmp/types` 60, `cmp/diag` 6, `cmp/names` 22, `cmp/lexer` 37, `cmp/unroll` 16,
`cmp/borrow` 29, `cmp/emit` 172, `cmp/parser` 11, `cmp/data` 35,
`cmp/prelude` 47, `cmp/mono` 95, `cmp/reuse` 35, `cmp/typecheck` 18,
`cmp/elab` 62, `cmp/rc` 51, `cmp/loader` 159, root 0; zero `^;@target `
lines; zero checked prelude/marker functions; `D$$cmp_2floader$$mlLoadProgram`
present; root-mangled `D$$compiler$$` declarations absent. Falsifier: any
count or symbol differs.

`(measured)` 18/18 old-tier reproductions reproduce their frozen seeds: the
12 adjacent single-file tiers `o5`, `o6`, `r1`, `r2`, `r3`, `r4`, `r5`, `r6`,
`r7`, `r8`, `r10`, `x1`, the single-file tier `l1`, and the modular frozen
trees `x2`, `x3`, `x4`, `x5`, `x6`. Old-tier single-file self-emits share one
emit keyed by the x1 source hash; modular tree reproductions are cached once
each; x7 self-reproduction is added. Falsifier: any reproduction differs from
its frozen seed or any old-tier emit is missing.

## 6. Inherited gate preservation, gate adaptations, and CI timeout

`(measured)` `talma_x7/check-step.sh` preserves the inherited assertions,
fixtures, old-root list and hashes, frozen records, model corpus call
(`bash talma_strings/model/run.sh`, 6 `PASS` and 3 rule-dropped faults), and
no-`STATE.md` / no-timing-assertion rules. Preserved counts on x7:
56 top-level `use`/`export` token lines; 19 inherited current-tree
module-form scan sites plus X7a arms behind the memoized
`x7_module_forms_ok`; 42-row current-source sed table (7 root arms, 34 module
arms, and the `m1_fault_comp` helper on `$X7SRC_LOADER`); 23 frozen-source
sed lines; 67 fault-helper lines (44 `s1faultcomp` plus 23 `m1_fault_comp`);
49 literal current-seed `cmp -s` lines retargeted to
`talma_x7/frozen.clif`; 12 old-tier single-file self-emits; 1 `l1` self-emit;
cached `x2`/`x3`/`x4`/`x5`/`x6` tree reproductions; 19 stale-gate sed arms
(16 inherited plus X5f, X6f, X7f); 14 inherited doc/CI seed grep lines plus X7
checks; 33 old-root hashes; 11 frozen prerequisite records. Assertion-preserving
reuse and cache plan: one shared current-source self-emit; one old-tier
single-file shared emit keyed by the x1 source hash; cached tree
reproductions; one current-tree module-form memo; content-keyed
fault-compiler cache keyed by builder/P binary hash, target path, original
content hash, and mutated content hash, with exact-key hits only; runtime and
fault outcomes are never cached; allocations and early exit are not used to
skip assertions; no timing assertion is added. Falsifier: any inherited
assertion, fixture, count, old-root hash, or frozen record is deleted,
skipped, or weakened; a changed input hits a fault-compiler cache; or a
match-empty mutation or build failure is accepted as a fault.

`(derived)` Gate adaptation history: `talma_x1` added parent-support and
gate-adaptation verification; `talma_l1` added the single-file same-name
loader rule; `talma_x2` extracted leaf modules, added the module-form helper,
retargeted seed comparisons, sed arms, and helpers, and froze the first
modular seed; `talma_x3` extracted six front-end modules and
retargeted moved sed arms; `talma_x4` extracted six middle/back-end modules
and kept carry findings fixtures green; `talma_x5` extracted `cmp/loader`,
left the root with `main` only, completed the DAG, and added X5d loader
arms; `talma_x6` added four loader-discriminating arms with positive and
before-failing evidence; `talma_x7` adds the closure validator, closure
mutation arms, x6 before-failing arms, and closure record checks while
keeping the x6 block green against frozen x6 artifacts. Falsifier: a tier
removes an inherited block or a tier adaptation is unrecorded.

`(derived)` CI timeout decision: `.github/workflows/ci.yml` `check`
`timeout-minutes` changes `from 15 to 20`; `platform-arm64` stays at 15. The
measured spread supporting the change is x5 `check` `9m20s`-`14m20s`
(`9m34s`, `12m28s`, `14m20s`, `9m20s`, post-merge `11m00s`, `10m27s`), x6
`check` `9m20s`, `9m52s`, `13m24s`, and post-merge `12m44s`, `13m31s`;
`platform-arm64` measured `1m44s`-`2m49s`. The `14m00s` warning reference
stays a warning/reporting threshold, not a reason to weaken assertions. The
gate is correctness-only with no timing assertion. Falsifier: `check` exceeds
20 minutes, an assertion is dropped, skipped, or weakened to fit, or a
timeout-minutes value changes beyond 20 for `check` or 15 for
`platform-arm64`.

`(measured)` Gate facts pinned by the gates: `talma_r10` 17384 lines /
1034262 bytes / `c2122d6d...`; `talma_r8` 16959 / 1004978 / `cc011c21...`;
`talma_r7` 16459 / 964521 / `a013581a...`; `talma_x1` 17804 / 1065738 /
`4bc55f03...`; `talma_l1` 18259 / 1104677 / `876b0449...`; `talma_x2` 18920 /
1152116 / `01af6de9...`; `talma_x3` 19598 / 1202478 / `6f27490d...`;
`talma_x4` 20345 / 1256048 / `f5418479...`; `talma_x5` 21115 / 1313212 /
`64479376...`; `talma_x6` 21968 / 1378467 / `a43dc9d6...`. `talma_x7` gate fact is 22850 lines / 1443773 bytes / `bd42e4252ec8237459bae869398b68b33d7e61fcc9eb1406d70d7eb029cdee97`, pinned by
`talma_x7/X7_HASHES` and the `talma_x7/FREEZE_READINESS.md` pin table.

## 7. Findings and risks disposition

`(derived)` Every row has a finding, disposition, owner, reproducer or
pointer, trigger, and falsifier. No finding is deleted; carried findings keep
their recorded disposition.

| finding | disposition | owner | reproducer or pointer | trigger | falsifier |
|---|---|---|---|---|---|
| blind m1 fixed point; pre-split source has no top-level `use`/`export` | resolved by modular root and x5/x6 discriminating arms | compiler self-modularization arc | `talma_m1/FREEZE_READINESS.md`; `talma_x6/check-step.sh` X6d | first modular tier; fault arms at `talma_x6` | a named loader or mangling fault leaves fixed point, seed, or fixture unchanged |
| 56 top-level `use`/`export` token lines, 19 current-source scan sites, 42-row sed table, 23 frozen sed lines, 67 fault-helper lines | preserved and adapted to exact module forms and scratch trees | gate adaptation tiers `talma_x2`-`talma_x7` | `talma_x7/check-step.sh`; counts in section 6 | each module extraction | a token line or helper invocation is deleted, a mutation matches nothing, or an injected form passes |
| 873 source defns and 1125 emitted functions renamed; seed changes in names, size, and hash | settled policy: record each tier seed; behavior, fixed point, and self-reproduction comparisons; no normalized symbol map gate | `talma_x2` and each source-changing tier | `talma_compiler/ARC-PROPOSAL.md` §4.3; `talma_x7/frozen.clif` | first modular seed at `talma_x2` | an inherited fixture differs, `clif_B != clif_C`, self-reproduction differs, or a seed is unrecorded |
| stdin `use` rejection contract | preserved: file-root plus explicit `-I` for bootstrap; stdin mode stays for user programs | bootstrap tiers `talma_x2`-`talma_x7` | `tier11: 1:1: use requires a file root`; M1a stdin identity fixture | any bootstrap or fixture change | parent seed fails file-root load or stdin identity differs |
| post-loader diagnostics missing a module file label | carried limit; own bounded diagnostics decision needed to change | later diagnostics tier | M1k `err_late_arity`: `tier11: 3:26: arity mismatch` with no file label | named tool or debugging need for module attribution in later-pass errors | a tier claims module-path diagnostics without a bounded decision or changes M1k format |
| `externData` pass-through and privacy limit | carried; 0 compiler forms; no new semantics | later C-data or loader tier | `grep -c '^(externData '` = 0; m1 `externData` limit | named tool need for C data globals | a compiler module uses `externData` without a bounded decision or privacy rule |
| builtin, core-type, and prelude-extern precedence exemptions | preserved unchanged | gate maintainer; `talma_x2`-`talma_x7` | M1j fixtures `mod_prec_*`; `mlIsReservedLookupName` | any module name colliding with a builtin, core-type, or prelude-extern name | an M1j fixture changes behavior or a module definition shadows such a name |
| F1 lexer `errNonAscii` unreachable | carried; no lexer change | next lexer or literal tier | `talma_prereqs/ARC-CLOSURE.md`; strings proposal §2.1 | next lexer or literal tier | a tier claims F1 fixed without a lexer change and fixture |
| F2 UTF-8-only byte transport | carried fixture constraint; source literals stay valid UTF-8 | assembler or lexer tier | strings proposal §2.2 | assembler or lexer tier | a compiler module uses non-UTF-8 source literals or a fixture changes byte transport |
| F3 data-without-malloc latent crash and `ptr` drop rule | carried; every data module declares `malloc`; raw `ptr` fields unowned | compiler or F3 tier | `talma_prereqs/OWNERSHIP-MODEL.md` §3 rule 8; module manifest externs | compiler or F3 tier | a new module with `data` lacks `malloc` or a raw `ptr` field is dropped |
| M9a poison byte-tail fix and M9b poison cost | carried; no runtime prelude or poison change | runtime or performance tier | `talma_prereqs/ARC-CLOSURE.md`; `talma_s2/PROPOSAL.md` §11 | runtime or performance tier | a tier changes poison behavior and breaks inherited M9 or V fixtures |
| G10 fault algebra | carried; no compiler cell, type, or drop change | RC or fault-test tier | `talma_prereqs/ARC-CLOSURE.md`; inherited G10 and V9 fixtures | RC or fault-test tier | an inherited G10 or V9 fixture fails |
| prelude-scan conservatism (`formsUse*`) | carried; scans stay conservative; no new prelude name in this arc | compiler or surface tier | `formsUseString`, `formsUseView`, `formsUseS3`, `formsUseFmt`; `talma_r8/COMPILER-INVENTORY.md` | a new prelude builtin or an unscanned name | a new prelude name is not recognized by a scan or a runtime helper is missing |
| c1/c2 heap-data helper parameter and drop-placement leak `MFL 5 1 4` | carried open; no compiler change | compiler or RC ownership tier | `talma_r3/test/owned_diag_helper_param.talma` | named tool or ownership tier | a measured clean fixture leaks or has a use-after-free; compiler change is outside this arc |
| CHAMP collision/list path-copy leak `MFL 17 14 3` | carried open; fail-closed trap retained | compiler or RC ownership tier | `talma_r5/test/diagnostics/champ_collision_leak/` | conditional compiler tier when a named tool needs it | a clean fixture leaks without the recorded carried exception |
| `vtFindByTag` cross-type tag collision and second-instantiation reuse non-fire | carried open; root separation and non-nullary JSON end variant remain fixture rules | compiler monomorphization or reuse tier | `talma_r8/test/reuse/reuse_generic_poly_nofire.talma`; mixed-root reproducer in records | named tool need for mixed recursive nullary local data or second-instantiation reuse | a mixed-root fixture crashes or a required reuse fires or rejects unexpectedly |
| `Map String (Result String Error)` monomorphization depth | carried; fixtures avoid the shape and use `Option String` or `Result String i64` | compiler monomorphization tier | `talma_r3/RESULTS.md` reproducer | compiler monomorphization tier | the shape compiles only after a recorded compiler change or a fixture uses it without decision |
| `bufPushDec` `i64`-min literal defect | carried; no lexer or literal change | next lexer or literal tier | `bufPushDec` in `cmp/base`; baseline line record | next lexer or literal tier | formatting `i64` min through `bufPushDec` is claimed fixed without a lexer change and fixture |
| compiler buffer process-lifetime exceptions (`bufGrow`, `listGrow`, `readAll`, source and output buffers) | carried; module split preserves raw backing ownership; no release change | later compiler-buffer release tier | `talma_prereqs/ARC-CLOSURE.md`; `talma_r8/COMPILER-INVENTORY.md`; `talma_prereqs/OWNERSHIP-MODEL.md` §3 rule 10 | named tool compile-memory bound or later compiler-buffer release tier | a module split changes raw backing ownership or a tier claims release without a bounded record |
| deep-stack compiler continuations trigger | carried; trigger does not fire; no continuation or limit feature in this arc | deep-stack or compiler tier | `talma_r7/test/{bdu_deep,bjq_deep,bfd_deep,bgrep_deep}.talma`; `talma_prereqs/DEEP-STACK.md` | named tool requirement needing unbounded nested ADT drop or continuations | a tier adds continuations without a named trigger and bounded record |
| CI check duration variance | carried; `check` timeout 20 minutes and `platform-arm64` timeout 15 minutes; measured spread `9m20s`-`14m20s` plus x6 `9m20s`/`9m52s`/`13m24s` and post-merge `12m44s`/`13m31s`; `14m00s` warning reference; correctness-only, no timing assertion | gate maintainer | section 6; `.github/workflows/ci.yml` | `check` exceeds 20 minutes or an assertion would be dropped or weakened to fit | a timeout failure occurs, an assertion is weakened, or `timeout-minutes` changes beyond 20 or 15 |
| proposed DAG cycle or unrecorded loader change | resolved for delivered DAG; retained guard: any future cycle or unrecorded loader change stops and surfaces | loader and extraction tiers | `x7_check.py` acyclicity and rank checks; `import cycle:` fixtures | a later extraction tier needing a cycle or new loader rule | a tier ships a cyclic DAG or an undocumented loader change |
| module loader scaling with more modules | derived `O(M^2)` graph and `O(N)` lookup/rewrite bounds; no throughput claim; 18 modules bound `18^2 = 324` per full scan | loader tier or measurement owner | `talma_compiler/ARC-PROPOSAL.md` §4.4; `talma_x7/test/module_manifest.tsv` | any performance claim or measured superlinear bound violation | a claim without the full `docs/PERFORMANCE_DISCIPLINE.md` record or a measured bound violation |
| x7 no merge commit claimed pre-merge | recorded post-merge in the merge-maintained ledger | merge-maintained ledger | section 2 x7 merge commit cell | post-merge ledger update | a pre-merge claim of a merge commit or an edited `STATE.md` in the x7 diff |
| x7 closure-record consistency and owner trigger | closure record checked by `x7_check.py` and X7d mutation arms; inconsistencies block closure | closure record owner | `talma_compiler/ARC-CLOSURE.md`; `talma_x7/test/x7_check.py`; `talma_x7/check-step.sh` X7d | any tree, manifest, gate, or record fact contradicting this record | a closure mutation arm passes or a required fact is missing |

## 8. Closure criteria and evidence

`(derived)` Every `talma_compiler/ARC-PROPOSAL.md` §4.9 closure criterion maps
to evidence in this repository:

| closure criterion | evidence pointer |
|---|---|
| every ladder tier `talma_x1` through `talma_x7` has a committed `check-step.sh` gate record and `PROPOSAL.md` and `FREEZE_READINESS.md`, and each gate exits 0 (exit 0) | section 2 table; `talma_x1` through `talma_x6` frozen records; `talma_x7/PROPOSAL.md`, `talma_x7/FREEZE_READINESS.md`, `talma_x7/check-step.sh` |
| inherited gates, the model corpus (`6 PASS`, `3` rule-drops), old-root lists and hashes, prerequisite pins, and the fixed point are green on the final tier | `talma_x7/check-step.sh` inherited blocks; `bash talma_strings/model/run.sh`; `talma_r1/test/old_roots_manifest.tsv` 33 hashes; `talma_prereqs/ARC-CLOSURE.md` 11 frozen records; `talma_r5/test/pre_root_check.py`; fixed point gates (5) and (8) |
| the module boundary DAG and export surface are delivered in the final tier with 18 `cmp/*` modules plus the root, no cycle, and exact manifest and export checks | section 3 table; `x7_check.py --root .`; `talma_x7/test/module_manifest.tsv`; `talma_x7/test/expected_module_forms.tsv` |
| the self-host fixed point is discriminating under the four named `talma_x6` fault arms (`loader_mapping`, `loader_mangle`, `loader_search`, `loader_cycle`), with match-nonempty, fault compiler compile/link success, required failure or emit change, and the before-failing pre-split arm | section 4 table; `talma_x6/FREEZE_READINESS.md`; `talma_x6/check-step.sh` X6d and X6e; `talma_x7/check-step.sh` X7e |
| every source-changing tier records exact source and module sizes and sha256 and the new seed size and sha256; every tier records the exact seed and parent seed | section 2 table; section 5 chain; `talma_x7/X7_HASHES`; `talma_x7/FREEZE_READINESS.md` pin table |
| findings disposition carries every row of §4.8 and every finding from `talma_prereqs/ARC-CLOSURE.md` with no finding deleted | section 7 table; x7 closure validator mandatory finding rows |
| no performance claim lacks the full `docs/PERFORMANCE_DISCIPLINE.md` record | section 1 and section 9 non-claims; `talma_x7/PROPOSAL.md` and `talma_x7/FREEZE_READINESS.md` no performance claim statements |
| the closure record is `talma_compiler/ARC-CLOSURE.md`, with delivered tiers, seeds, module DAG and export manifest, decisions and falsifiers, measurements, findings disposition, old-root verification, closure criteria and falsifier, and the plan pointer | this record sections 1-9; `talma_x7/test/x7_check.py --root . --closure talma_compiler/ARC-CLOSURE.md` |

`(derived)` Closure falsifier: a missing tier gate, a red inherited gate or
model corpus, a changed old-root hash or set, a module DAG cycle, an export
surface name missing or a private name exported without record, a self-host
check that passes under a named loader fault, a source-changing tier with no
recorded seed, a decision without a falsifier or evidence, a finding deleted
or unowned, or a performance claim without the full record.

## 9. Plan pointer and non-claims

`(derived)` Plan pointer: `docs/TOOL_LANGUAGE_PLAN.md` marks the compiler
self-modularization arc closed through `talma_x7` with pointer
`talma_compiler/ARC-CLOSURE.md`. The next work is phase 1 item 5 under the
named-tool-need rule. The phase-2 order is retained as `bdu`, `bfd`, `bjq`,
`bgrep`. Falsifier: the plan does not point to this closure record, claims
the arc open after x7, or changes the phase-2 order.

Explicit non-claims: `talma_x7` makes no compiler source or seed change, no
loader semantics change, no performance claim, no runtime benchmark row, no
item 4, item 5, or item 6 implementation, no phase-2 implementation, no
module semantics beyond m1, no `externData` change, no post-loader diagnostic
change, no compiler-buffer release, and no deep-stack continuation change; it
adds no new `.talma` under `talma_prereqs/lib/`; `STATE.md` is not edited;
`talma_compiler/ARC-PROPOSAL.md` and `talma_compiler/ARC-AMENDMENT.md` are
unchanged; no `talma_x8/` is created.
