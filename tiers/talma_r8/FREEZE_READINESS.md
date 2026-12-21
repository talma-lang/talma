# talma_r8 freeze-readiness: single-sourced ownership model and compiler as customer

Built from `talma_r7/frozen.clif` byte-identically; inherited s1-s4, m1-m8, c1-c7, o1-o6, r1-r7 gates, the model corpus, old-root hashes, platform gate, and fixed point remain green on the x86_64 host. This is the as-built record for `talma_r8/PROPOSAL.md` and the `talma_r8` row of `talma_prereqs/ARC-PROPOSAL.md` §8.2. The tier freezes the single-sourced ownership model, the generic/JSON ownership probes, the conservative T18 reuse-gate contract, the compiler-as-customer contract, and the read-only compiler inventory in `talma_prereqs/OWNERSHIP-MODEL.md` and `talma_r8/COMPILER-INVENTORY.md`. It changes no compiler, seed, pinned root, runtime, assembler, driver, or old-tier behavior, adds no new `.talma` module under `talma_prereqs/lib/`, and makes no performance claim and no compile-time scaling set. No item 5 library, no JSON parser or serializer, no float type or operation, no regex or glob library, no item 6 performance primitive, no phase-2 tool benchmark, no quiet-machine gate assertion, no new shared module under `talma_prereqs/lib/std/pre/`, no surface decision, no concurrency or region work, and no general-purpose feature is included.

**Evidence labels.** A claim is `(measured)` when it names the command, instrument, conditions, and output; `(derived)` when it names premises and the step; `(hypothesis)` when it names the observation that would settle it. Load-bearing claims carry a falsifier. The fire-on-fault and before-failing table records each mutation mechanism, its required failure, and the observed result.

## Baseline facts

- Baseline commit: `3886a6915dd73d2dbbede7be87b704be61253924` on `main`. `STATE.md` is unchanged from `main` (`Open findings: None.`); no `Updated` line, merge-row, or trailing-blank-line change is made. The r7 ledger-rule retarget is carried into the r8 gate: inherited R3c already asserts only on `talma_r3/RESULTS.md` and `talma_r3/FREEZE_READINESS.md` and never on the merge-maintained ledger file; R7f's non-comment gate-line rule now checks `talma_r8/check-step.sh` instead of `talma_r7/check-step.sh` (the self-exclusion for the rule line remains), and R8h repeats the rule on the whole r8 gate. No gate line asserts on `STATE.md`.
- Source: `talma_r8/src/compiler.talma`, 12208 lines, 629075 bytes, sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`, byte-identical to `talma_r7/src/compiler.talma` (`cmp -s` exit 0).
- Frozen seed: `talma_r8/frozen.clif`, 1111902 bytes, sha256 `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`, byte-identical to `talma_r7/frozen.clif` (`cmp -s` exit 0); parent seed `talma_r7/frozen.clif` has the same size and hash.
- Decision record: `talma_prereqs/OWNERSHIP-MODEL.md`; validation `DECISION CHECK OK`. Compiler inventory: `talma_r8/COMPILER-INVENTORY.md`; validation `INVENTORY CHECK OK` (139 symbols, 142 rows, source 12208 lines).
- Parent (r7) gate facts pinned: `talma_r7/check-step.sh` is 16459 lines, 964521 bytes, sha256 `a013581acaf638906f3458176e23182d20086b7f9407123a2952af9bc68f5067`; `talma_r7/FREEZE_READINESS.md` is unchanged. `talma_r7/R7_HASHES` is unchanged and self-pinning-exempt (a file cannot contain its own hash row); its 14 rows and r7 records stay pinned.
- Gate command: `bash talma_r8/check-step.sh` on the x86_64 host; final line `all checks passed (.clif size: 1111902 bytes)`. Observed local gate duration: `/usr/bin/time -p` `real 3m22s` (`201.56 s`) on the recorded host; it stays within the 15-minute CI budget without a wall-clock assertion.
- Platform gate: `bash talma_o6/check-platform.sh` on the supported host, unchanged; `bash assembler/check-step.sh` exits 0 with `assembler checks passed`.
- Gate artifacts: `talma_r8/check-step.sh`, 16959 lines, 1004978 bytes, mode 755, `bash -n` clean, sha256 `cc011c21964a6fd5831b99d8f955df58091fba911b19f3d006ceb56bef3e2989`; `talma_r8/test/decision_check.py`, `talma_r8/test/inventory_check.py`, `talma_r8/test/ci_policy.py`, all executable.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; Solus 4.9 Serenity; 32 cores; `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; `ldd (Solus) 2.44`; `Python 3.14.11`; `valgrind-3.28.1`; `perf version 7.3.9`; `heaptrack` absent. Default stack limit before capping: 16384 KB.

## Frozen file hashes

| file | sha256 |
|---|---|
| `talma_prereqs/OWNERSHIP-MODEL.md` | `8cc7f560d38ffe6eefd225e82a2589210a92b64aaff948e74313feacc5f0348d` |
| `talma_r8/PROPOSAL.md` | `370e082166cb0b8d90f41992fe4108367aedd1c8cc8323c28f2aed957eb75258` |
| `talma_r8/RESULTS.md` | `3231a235507dae441b8655ebe00a105508731b5fc1d9a02858e3194b931c4c67` |
| `talma_r8/COMPILER-INVENTORY.md` | `d3955aeb8fd5b4091c53e27699d81955fc9fc09fceb97d8845c9a7ecae30a4a1` |
| `talma_r8/check-step.sh` | `cc011c21964a6fd5831b99d8f955df58091fba911b19f3d006ceb56bef3e2989` |
| `talma_r8/src/compiler.talma` | `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77` |
| `talma_r8/frozen.clif` | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| `talma_r8/test/decision_check.py` | `a95834d592812c1e3c5350c19c78a3561e6ebbe62059ff4c8776c152fdcbbf15` |
| `talma_r8/test/inventory_check.py` | `67b7a2f27360d752e0bae41473e69124eb2ffe5755e789d35e2e49618bd69d28` |
| `talma_r8/test/ci_policy.py` | `b898a5738f969ece80489f8b81db4dfd1d87df3538ff9c62b6af3787c5fed9d0` |
| `talma_r8/test/lib/std/r8out.talma` | `95bb4c288244950996de55f996a8429ba90caa1125303a21bf8ae0b8d7214e8e` |
| `talma_r8/test/generic_box_pair.talma` | `99f6aa58db2275d3d8c9558d522867a307aa914b86c8607e7c05c3c768aca57b` |
| `talma_r8/test/generic_list.talma` | `a0ce9f06b779b43f5e8b555c3fee541cbba86e4ceb8a9807d644f1056ebe3f62` |
| `talma_r8/test/generic_tree.talma` | `658ee9fee87520ba691edd9447e89e72767603ec835a559117c6bf64e310b37c` |
| `talma_r8/test/owned_map_roots.talma` | `3a323851b924a245edf24c50918c8bae7ca2907ec5d01041f11ad896085fc811` |
| `talma_r8/test/owned_set_roots.talma` | `2ffcd22a180d5bdb6c5f3c97cd40d67d3fdbaece6b25a063a94a3e609c39be12` |
| `talma_r8/test/json_surrogate.talma` | `100ce31ab58c77b89144e7a542384c64acef029ad89d4c305718fca73ae04d95` |
| `talma_r8/test/compiler_mixed_record.talma` | `e45f0324a83b5ac6f0495245f8edd05a6ca141f989421035cbcc32c39882fd3f` |
| `talma_r8/test/reuse/reuse_generic_fire.talma` | `3af9f710356035461daa994316065058d9f5863e3422a74b2d305add97dd0efc` |
| `talma_r8/test/reuse/reuse_generic_control.talma` | `9246335240311c918b8dbd4f200b81eaab9524e6f36590d9d3e4a064a0cdad3c` |
| `talma_r8/test/reuse/reuse_json_fire.talma` | `806ab2a28dff4fbbc886c23144b66e0a2adcb9eea01473e29da028a171186bc2` |
| `talma_r8/test/reuse/reuse_json_control.talma` | `faf0a308660f3c83e0dd4363563e772e6570c227de89a1dcf27d6d752f4c8a36` |
| `talma_r8/test/reuse/reuse_shared_alias_nofire.talma` | `cce8991a3213dc5067e0ca6daea89918ddca1d2e767988fa37e1a4acb19a3321` |
| `talma_r8/test/reuse/reuse_escape_nofire.talma` | `c2e973026b44e47546319b3d06523b826fa398da2f9ea4e66831dd0b71978811` |
| `talma_r8/test/reuse/reuse_variant_change_nofire.talma` | `aeab3f898342c22fb9f7f02eb2eb94ba3275924b0057b5a02ab7335f38d27a74` |
| `talma_r8/test/reuse/reuse_multi_param_nofire.talma` | `16136bc17729949c89639ec1a05e244abb1f87c0497c6b416475e78188d424f7` |
| `talma_r8/test/reuse/reuse_generic_poly_nofire.talma` | `0a7a54b7bdf779dc5ef84ceda7e8a0fa7ae145dcbfba3204123e6437840ea723` |
| `talma_r8/test/reuse/reuse_buffer_nofire.talma` | `429a1551eda62d3496388d85fdd26ee692a03f271a8ce09f42b0d3229769265b` |

`talma_r8/R8_HASHES` pins `talma_prereqs/OWNERSHIP-MODEL.md`, `talma_r8/PROPOSAL.md`, `talma_r8/RESULTS.md`, `talma_r8/COMPILER-INVENTORY.md`, `talma_r8/FREEZE_READINESS.md`, `talma_r8/check-step.sh`, the source and seed, all three validators, the fixture-local helper, all seven ownership/generic/JSON/mixed fixtures, and all ten reuse fixtures. `talma_r8/R8_HASHES` is self-pinning-exempt: its own hash cannot live inside itself. It pins every other r8 artifact including `talma_r8/FREEZE_READINESS.md` and `talma_r8/check-step.sh`; its integrity is carried by the committed file, PR review, and a future tier or closure record. `talma_r8/FREEZE_READINESS.md` is pinned by `R8_HASHES` (`pinned by \`R8_HASHES\``); its own hash row lives in `R8_HASHES` because a file cannot contain its own sha256 row, and this table records exact rows for every other pinned file. R8h checks every `R8_HASHES` row against the tree and requires the exact row in this table for every pinned file except `FREEZE_READINESS.md`, whose row is the `R8_HASHES` row; it also records the self-pin exemption and pin-file integrity statement here.

## Exact inherited gate adaptations in `talma_r8/check-step.sh`

Compared with `talma_r7/check-step.sh` (16459 lines, 964521 bytes, sha256 `a013581acaf638906f3458176e23182d20086b7f9407123a2952af9bc68f5067`), the inherited prefix has these documented changes; all other inherited assertions, old-root lists, model-corpus call, fixtures, and fixed-point checks stay unchanged; gate (5) reports `same` and gate (8) is the hard `clif_B == clif_C` fixed point.

1. Header/chain: `SRC="$ROOT/talma_r8/src/compiler.talma"`, `PARENT_FROZEN="$ROOT/talma_r7/frozen.clif"`, banner `talma_r8 step check (single-sourced ownership model and compiler as customer; bootstrap from talma_r7/frozen.clif)`, step (1) `build P (r7) from talma_r7/frozen.clif` with failure message naming `talma_r7/frozen.clif`, steps (2)-(7) r8 child/r7 parent labels, gate (5) `same` expectation names r8 unchanged from r7, and the gate (5) else message names the r7 emit path.
2. 37 current-seed comparison lines in the inherited M1-M8, C1-C7, and O1-O4 blocks retargeted from `$ROOT/talma_r7/frozen.clif` to `$ROOT/talma_r8/frozen.clif`; `R7SEED`, `R6SEED`, `R5SEED`, `R4SEED`, `R3SEED`, `R2SEED`, `R1SEED`, `O5SEED`, `O6SEED`, and the r7 block identity checks keep their tier paths pinned.
3. Current-doc/CI retargets in inherited O5d, R1e, R2f, R3f, R4f, R5f, R6f, and R7f: README gate/seed, BENCHMARKS gate/RESULTS pointer, PERFORMANCE_DISCIPLINE gate, BACKEND_ASSEMBLER_NOTE gate/seed, TOOL_LANGUAGE_PLAN status, archive README gate/root, and CI positive gate tokens moved to r8. Positive and negative CI checks require `bash talma_r8/check-step.sh` and reject `bash talma_r7/check-step.sh` in O5d/R1e/R2f/R3f/R4f/R5f/R6f/R7f (8 negative-check blocks). R7f README token list gains the r8 gate/seed; frozen-record tokens (`linux-glibc-aarch64`, POLICY.md, STRUCTURE-REGISTRY.md, NUMERIC-COMPARATOR.md, OWNED-STORAGE.md, FAILURE-CHANNEL.md, MAP-SET-VERDICT.md, VIEW-SEMANTICS.md, `talma_prereqs/lib/`, `std/pre/`, retained r5/r6/r7 records) stay unchanged and green; historical r5/r6/r7 record and fixture pins stay intact.
4. Inherited `ci_policy.py` invocations retargeted to `talma_r8/test/ci_policy.py`: O6d (5 invocations), R2f/R3f/R4f (2 each), R5e/R5f (2), R6e/R6f (2 each), R7e/R7f (2 each). One r8 validator hash row added to `O6_FIXTURE_HASHES` after the unchanged r7 row (`b898a5738f969ece80489f8b81db4dfd1d87df3538ff9c62b6af3787c5fed9d0 talma_r8/test/ci_policy.py`). Stale-gate mutations retargeted to replace `bash talma_r8/check-step.sh` with `bash talma_r7/check-step.sh` in R2f/R3f/R4f/R5e/R6e/R6f/R7e/R7f (8 arms).
5. R7f gate ledger-rule retarget: the inherited check line changed from `grep -vE '^[[:space:]]*#' "$ROOT/talma_r7/check-step.sh" | grep -Fq 'STATE''.md'` to `grep -vE '^[[:space:]]*#' "$ROOT/talma_r8/check-step.sh" | grep -Fq 'STATE''.md'`; the rule that non-comment gate lines must not assert on `STATE.md` and the self-exclusion for the rule line are kept. `talma_r7/` is not edited.
6. Appended R8a-R8h block (new; source/seed identity and mutation, decision-record validation and mutations, inventory validation and mutations, generic/JSON/mixed ownership probes with interposer and Valgrind and root separation, T18 reuse re-probe with fire/control/non-fire and Array/Buffer controls, before-failing parent r7, fire-on-fault arms, pins/docs/CI/old-root/ledger-rule/non-claims). The gate has no wall-clock timing assertion.

## Fire-on-fault and before-failing table

| arm | mechanism | required failure | observed |
|---|---|---|---|
| R8a source/seed mutations | `sed` mutates scratch r8 source and scratch seed (match-nonempty) | match nonempty; detected | both matches nonempty; source/seed identity pinned to r7 copies; fixed point (5)/(8) same |
| R8b decision record | scratch mutations remove/alter required sections/tokens | `DECISION CHECK FAIL` | all 12 mutations rejected with `DECISION CHECK FAIL` |
| R8c inventory | scratch mutations remove `vtFindByTag` row, reader/mirror header token, alter line reference | `INVENTORY CHECK FAIL` | all three mutations rejected with `INVENTORY CHECK FAIL` |
| R8d ownership/generic/JSON positives | compile/link/run all seven fixtures under caps; exact output; interposer; Valgrind | exact output; `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`; `ERROR SUMMARY: 0 errors`; no invalid read/write; no definitely lost | all seven positives passed with recorded outputs and MFL lines; Valgrind clean |
| R8e T18 control | seed-derived compile/run `reuse_fires_clean`; function-scoped `mapId` store count | exactly 2 `store.i64`; exit 7 | mapId store.i64=2; exit=7 |
| R8e generic/JSON fire vs control | compile/link/run fire and read-after controls; function store counts; interposer; Valgrind; output equality | fire emits 2 vs control 0; fire allocation below control; output equal; clean soundness | generic fire `MFL 4 4 0 128` vs control `MFL 8 8 0 256`; JSON fire `MFL 7 7 0 224` vs control `MFL 14 14 0 448`; both `RESULT 10`/`RESULT 28` equal and Valgrind clean |
| R8e non-fire controls | shared/aliased/read-after, escaping, variant-changing, multi-param, second instantiation, Buffer, c3 Array | stores 0; no UAF; correct output; recorded carried helper exception | shared `RESULT 10` `MFL 8 8 0 256`; escape `RESULT 10` `MFL 4 4 0 128`; variant `RESULT 0` `MFL 4 4 0 128`; multi `RESULT 14` `MFL 8 8 0 256`; poly `RESULT 1` `MFL 9 9 0 288`; Buffer `MFL 3 2 1 82`; c3 Array `MFL 4 3 1 136`; all stores 0 and no invalid access |
| R8f before-failing | parent-like path set lacks OWNERSHIP-MODEL, r8 records/fixtures/validators; r7 tree lacks r8 paths and r8 block | `R8 PRESENCE FAIL`; `DECISION CHECK FAIL: missing decision record`; `INVENTORY CHECK FAIL: missing inventory` | all three diagnostics observed; r7 tree lacks r8 paths |
| R8g ownership release fault | scratch mixed record replaces `(free rawp)` with `(iadd 0 0)` | compile/link success; interposer leak (`MALLOC != FREE`/`LIVE > 0`) | compile/link ok; run exit 0; interposer `MFL 3 2 1 73` (leak detected) |
| R8g generic alias oracle | scratch `generic_list` changes `(mustEq tie2 9)` to 8 | compile/link success; fixture exit nonzero | compile/link ok; fixture exited nonzero |
| R8g reuse variant-change | scratch `reuse_generic_fire` changes `(gCons A h (gmap A t))` to `(gNil A)` | compile/link success; reuse evidence falls back to 0 and/or fixture fails | compile/link ok; `store.i64=0`; fixture failed nonzero |
| R8g reuse shared/read-after | scratch `reuse_generic_fire` adds read of `xs` after map | compile/link success; GATE-B rejects; fallback equals non-reuse control | compile/link ok; `store.i64=0`; `MFL 8 8 0 256`; output equals control `RESULT 10` |
| R8g inventory mutation | scratch inventory removes `vtFindByTag` row | `INVENTORY CHECK FAIL` | rejected with diagnostic |
| R8g decision mutation | scratch record replaces falsifier tokens | `DECISION CHECK FAIL` | rejected with diagnostic |
| R8g CI stale gate | scratch CI replaces r8 gate with r7 gate | `CI POLICY FAIL` | rejected with diagnostic |
| R8g source/seed and inherited arms | r8 source/seed compare r7; inherited V3/V7/V13/V14 and U1-U13 blocks unchanged | mismatch rejected; inherited blocks green; no compiler mutation arm | source/seed equal r7; inherited blocks green; no new compiler mutation arm |
| R8h CI stale gate | scratch CI replaces r8 gate with r7 gate | `CI POLICY FAIL` | rejected with diagnostic |
| R8h old-root/compiler | 33-entry old-root manifest hashes, `talma_prereqs/lib` module set, r8 source/seed compared to r7 | mismatch rejected | all 33 hashes unchanged; pinned five prototype modules unchanged; r8 source/seed byte-identical to r7 |
| R8h ledger rule | non-comment r8 gate lines checked for literal assertion on the merge-maintained ledger file | passes only with no ledger assertion | passes with `STATE.md` matching `main` (`Open findings: None.`) |

## Carried notes

- r7 ledger-rule retarget carried without editing `talma_r7/`: the r7 gate removed the inherited R3c ledger dependency and added R7f ledger rule; the r8 gate retargets that rule to `talma_r8/check-step.sh` and keeps the rule for non-comment gate lines. `STATE.md` remains identical to `main`.
- r7 CI runtime margin and bounded probes carried: r7 `check` job ran about 10m0s against the 15-minute timeout; r8 adds seven small ownership fixtures, ten small reuse fixtures, bounded Valgrind cells, and validator/mutation arms; the observed local r8 gate time is recorded below and stays within budget without quiet-machine timing assertions.
- `R7_HASHES` self-pin note and `R8_HASHES` self-pin statement carried above: each pin file is self-pinning-exempt, pins every other artifact in its tier including FREEZE and gate, and relies on the committed file, PR review, and a future tier/closure record for its own integrity.
- r6 process wording and `VIEW-SEMANTICS.md` size mismatch remain noted without editing frozen r6 records.
- r5 diagnostics README compile procedure note: to build the non-gate `talma_r5/test/diagnostics/champ_collision_leak/` reproducer, place `champ_map_draft.talma` as `std/pre/champ_map.talma` in an include root ahead of `talma_prereqs/lib`; the draft is not under `talma_prereqs/lib/` and is not a gate arm.
- r5 `r5_run_mut` compile-failure note: compile/assemble/link failure must not be counted as a rejected runtime arm; all r8 runtime fault arms assert match nonempty and compile/link success before requiring runtime/interposer/output failure.
- r3/r4 notes for `talma_r10` (frozen files not edited): `talma_prereqs/OWNED-STORAGE.md` §4 wording about empty `Array`/`Buffer` explicit free conflicts with pinned `arrFree`/`bufFree` behavior; `talma_r3/RESULTS.md` overstates the `raw_array_buffer.talma` growth-pointer assertion (it asserts shared backing pointers while capacity remains and does not assert a growth pointer change after reallocation); `talma_r2` `NUMERIC-COMPARATOR.md` path wording and pinned `talma_platform/ARC-PROPOSAL.md` wording are carried for consolidation in `talma_r10`.
- Carried open findings remain recorded in `talma_prereqs/ARC-PROPOSAL.md` §10, the tier records, and `talma_r5/test/diagnostics/champ_collision_leak/`: c1/c2 heap-data helper parameter and drop-placement behavior (`MFL 5 1 4`), CHAMP collision/list path-copy leak (`MFL 17 14 3`), `vtFindByTag` cross-type tag collision (and the r8 second-instantiation reuse non-fire), `Map String (Result String Error)` monomorphization depth, `bufPushDec` i64-min defect, F1/F2/F3/M9/G10/prelude-scan findings, and r3/r4/r6 docs notes. No finding is deleted. The r8 probes record the carried c1/c2 helper cell leak in the Array/Buffer non-fire controls and record the `vtFindByTag`/second-instantiation and Array/Buffer non-fire hooks in `talma_prereqs/OWNERSHIP-MODEL.md` and the report; no new unfixed finding is discovered by the r8 official positive/reuse-fire probes, and the `talma_r9` trigger does not fire.

## Gate and CI evidence

- `bash talma_r8/check-step.sh`: exit 0, final line `all checks passed (.clif size: 1111902 bytes)`; inherited s1-s4, m1-m8, c1-c7, o1-o6, r1-r7 gates, model corpus, 33-entry old-root manifest, platform gate, and fixed point green; inserted r8 gate has no ledger assertion; verified with `STATE.md` matching `main` (`Open findings: None.`). Observed local duration: `real 3m22s` (`201.56 s`). Exact inherited diff against `talma_r7/check-step.sh`: `diff -u` reports 144 deleted lines and 635 inserted lines (779 changed lines), including the appended R8a-R8h block.
- `bash assembler/check-step.sh`: exit 0, `assembler checks passed`.
- `bash talma_o6/check-platform.sh`: exit 0, `check-platform: all checks passed host=linux-glibc-x86_64`.
- `python3 talma_r8/test/decision_check.py talma_prereqs/OWNERSHIP-MODEL.md`: `DECISION CHECK OK`; `python3 talma_r8/test/inventory_check.py talma_r8/COMPILER-INVENTORY.md talma_r7/src/compiler.talma`: `INVENTORY CHECK OK`; `python3 talma_r5/test/pre_root_check.py --root .`: `PRE ROOT CHECK OK`; `python3 talma_r8/test/ci_policy.py .github/workflows/ci.yml`: `CI POLICY OK` for jobs `check` and `platform-arm64`.
- CI two jobs: `check` on `ubuntu-latest` runs Rust 1.99.1, assembler check, `bash talma_r8/check-step.sh`; `platform-arm64` on `ubuntu-24.04-arm` runs Rust 1.99.1, assembler check, `bash talma_o6/check-platform.sh`; both 15-minute timeouts, correctness only, no quiet-machine timing assertion.
- No compiler source, seed, pinned-root, runtime, assembler, driver, old-tier, or archived-path change; no new `.talma` under `talma_prereqs/lib/` beyond the pinned five; no performance claim and no compile-time scaling set.
