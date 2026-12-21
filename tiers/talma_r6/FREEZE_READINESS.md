# talma_r6 freeze-readiness: StringView, slice, and boundary-aware view semantics

Built from `talma_r5/frozen.clif` byte-identically; inherited s1-s4, m1-m8, c1-c7, o1-o6, r1-r5 gates, the model corpus, old-root hashes, platform gate, and fixed point remain green on the x86_64 host. This is the as-built record for `talma_r6/PROPOSAL.md` and the `talma_r6` row of `talma_prereqs/ARC-PROPOSAL.md` §8.2. The tier freezes the view/slice and boundary-aware semantics decision in `talma_prereqs/VIEW-SEMANTICS.md` (option (a): inherited s2 byte views unchanged; boundary-aware helpers `viewBoundaryAt`, `viewBoundaryScan`, `viewBoundarySlice` over `viewDecodeAt`/`viewValid` in a fixture-local prototype). It changes no compiler, seed, pinned root, runtime, assembler, driver, or old-tier behavior, adds no new `.talma` module under `talma_prereqs/lib/`, and makes no performance claim and no compile-time scaling set. No item 5 library, no JSON parser or serializer, no float type or operation, no regex or glob library, no phase-2 tool benchmark, no quiet-machine gate assertion, no new shared module under `talma_prereqs/lib/std/pre/`, no new `CoreType`/`Type` cell, no view reuse/transmute, and no inline `viewByte` change.

**Evidence labels.** A claim is `(measured)` when it names the command, instrument, conditions, and output; `(derived)` when it names premises and the step; `(hypothesis)` when it names the observation that would settle it. Load-bearing claims carry a falsifier. The fire-on-fault and before-failing table records each mutation mechanism, its required failure, and the observed result.

## Baseline facts

- Baseline commit: `1e0548b1af3464850f1e9f0b8d3fe14e73873706`. The charter baseline named `STATE.md` Open findings as carrying the c1/c2 helper-parameter/drop-placement finding and the CHAMP collision/list path-copy finding; the checked-out baseline had `None.` under Open findings after the ledger update commit, so the two carried factual open findings were restored from `8cad04e` without changing the `Updated` line or merge rows. This is a baseline repair recorded as a deviation; it keeps inherited R3c's diagnostic measured line check green and weakens no assertion.
- Source: `talma_r6/src/compiler.talma`, 12208 lines, 629075 bytes, sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`, byte-identical to `talma_r5/src/compiler.talma` (`cmp -s` exit 0).
- Frozen seed: `talma_r6/frozen.clif`, 1111902 bytes, sha256 `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`, byte-identical to `talma_r5/frozen.clif` (`cmp -s` exit 0); parent seed `talma_r5/frozen.clif` has the same size and hash.
- Decision record: `talma_prereqs/VIEW-SEMANTICS.md`, 28100+ bytes, sha256 in the frozen hashes below; summary `DECISION CHECK OK` (option=a).
- Parent (r5) gate facts pinned: `talma_r5/check-step.sh` is 15603 lines, 897996 bytes, sha256 `0dfeb2fdc0f23004bca5d108ae8f2a3aa08bc401cf57ec83e69d832ef3293baa`; `talma_r5/FREEZE_READINESS.md` is unchanged.
- Gate command: `bash talma_r6/check-step.sh` on the x86_64 host; final line `all checks passed (.clif size: 1111902 bytes)`.
- Platform gate: `bash talma_o6/check-platform.sh` on any supported host, unchanged; `bash assembler/check-step.sh` exits 0 with `assembler checks passed`.
- Gate artifacts: `talma_r6/check-step.sh`, 15972 lines, 930298 bytes, mode 755, `bash -n` clean, sha256 `dbc8c09289ca19744c8da86d4124eee15fbf4f72140384484b552a6ae8459f2b`; `talma_r6/test/decision_check.py`, mode 755, sha256 `8cfd233fc7b69bae0839edfefc0d7ab515124cfd6477ac01ceb481ec313a6f25`; `talma_r6/test/ci_policy.py`, mode 755, sha256 `4251a7944c193b47397ff9a146a20de8392f2e718b06cca9ff3934307211bcb9`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; Solus 4.9 Serenity; 32 cores; `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; `ldd (Solus) 2.44`; `Python 3.14.11`; `valgrind-3.28.1`; `perf version 7.3.9`; `heaptrack` absent.

## Frozen file hashes

| file | sha256 |
|---|---|
| `talma_prereqs/VIEW-SEMANTICS.md` | `430183587d82af34b1d3147027f669b225aace5ecf9dc9eee3a28bfdc7573d27` |
| `talma_r6/PROPOSAL.md` | `bb55a716cec140c26994693265a4458f2271ae62e11d10fd0a4b0b4d63ee74ee` |
| `talma_r6/RESULTS.md` | `c83293a6e894c42ac3699c9944272d939f238da851fe2211f3d47603835826bf` |
| `talma_r6/src/compiler.talma` | `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77` |
| `talma_r6/frozen.clif` | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| `talma_r6/test/decision_check.py` | `8cfd233fc7b69bae0839edfefc0d7ab515124cfd6477ac01ceb481ec313a6f25` |
| `talma_r6/test/ci_policy.py` | `4251a7944c193b47397ff9a146a20de8392f2e718b06cca9ff3934307211bcb9` |
| `talma_r6/test/lib/std/viewprobe.talma` | `88efc08703fa010a5d4d3b346f1ecd0e219a657e600bcc10fc84bfe0459eb04a` |
| `talma_r6/test/boundary_noalloc_large.talma` | `843580d9ea4d76d0f5f33ded9069229652b2a33ac34a059bb3a693f6b629d4b4` |
| `talma_r6/test/boundary_noalloc_small.talma` | `fb1cae2616c99d533ad6f345333afbc4fd168e4d79fe0cd44ae2b914f74b69b8` |
| `talma_r6/test/boundary_scalar_valid.talma` | `25a50ed05d28a552b2c986df3fda00da1ebda723f9baf0258093f72ab131d8f1` |
| `talma_r6/test/byte_view_probe.talma` | `41686255c9c9ed8ee8be4f0b23e0f03766b47245d29724c11abfb646646153e9` |
| `talma_r6/test/copy_view_contract.talma` | `9b042b289a72f7ad65b6e318bf002d9f1bc96dc0baa8e4235eb27febe0aa9076` |
| `talma_r6/test/trap_boundary_continuation_off.talma` | `ec9d12f0dd8a7baddee0eac98cc971639a6d70bfaac0311022112953b820a18e` |
| `talma_r6/test/trap_boundary_continuation_start.talma` | `2a2b0ab1306e8c1f8ac6a6e0612909b217989118afd5aa7521b291d879138081` |
| `talma_r6/test/trap_boundary_end_nonboundary.talma` | `df2a79c3246fa0e876640bf0bdd5dee912e9ebdf69c09737e157d81f0af8c668` |
| `talma_r6/test/trap_boundary_invalid_utf8.talma` | `e44e7d8548b237c0d31f3b61935d4913049243f1d34d08448643489db2f8ccd5` |
| `talma_r6/test/trap_boundary_len_i64max.talma` | `7746ca166b890f16b4962cbd270fdcb6d830788f0d036432b27c0ce10c7676b2` |
| `talma_r6/test/trap_boundary_len_neg.talma` | `b28b3cde7ea11248dd5eab65cf30ad30ae6a9c991fb950ca89bdeed2d886f871` |
| `talma_r6/test/trap_boundary_len_past.talma` | `f4a98f1c96bf84ccde2020ce0efd236d96e8f37b3771ddf01cbefd743993e8f0` |
| `talma_r6/test/trap_boundary_off_gt.talma` | `f6ebc62589418f2a7db3357374bc96e34622ccd93c220e3bc7caeeda21b24ac8` |
| `talma_r6/test/trap_boundary_off_i64max.talma` | `4433f9f5f67c94e28688379f81c9b841f2147193dc09fa51998f5c6ef7a20e59` |
| `talma_r6/test/trap_boundary_off_i64min.talma` | `5952f79ddc8e5a606beacebabacfb5dfc4f117991d6f77248af34759787a676b` |
| `talma_r6/test/trap_boundary_off_neg.talma` | `2969ee24dc73b2a4e0a52b3ff96d53c64c7e7ee71fc0633fe4c9f83b4cec6f4c` |
| `talma_r6/test/trap_boundary_overflow_pair.talma` | `7056d08945f0153f402facd4de49ed507dba0e65d6446c2f13a204028f2d841b` |
| `talma_r6/test/trap_boundary_truncated_tail.talma` | `062d8e74827554f3fa26aa077cc8078ffa0e53defe17cbc6f134c13a7ed4a1fd` |
| `talma_r6/test/trap_copyvalid_invalid.talma` | `9845a6096fbdf5361c245809560a10d2519b1439e6a20eb11d432de4f2b5a827` |
| `talma_r6/test/trap_copyvalid_neg.talma` | `21676e5a85643026995a5755fa17d41d4329c261a7db61787c3132f259f56caf` |
| `talma_r6/test/trap_copyvalid_too_long.talma` | `075cb5f3f9ecaa75eeb67703251340508d28f6aadb202c13b68e4a2ebb0c7907` |
| `talma_r6/test/trap_slice_len_i64max.talma` | `2cda03124bc8b4debd21bbf96726f517301088592706043dc554cae9e5df98a3` |
| `talma_r6/test/trap_slice_len_i64min.talma` | `d32e534095f2ef5fbc63c6ac54ca53ac780f79199816eca45cf76b27a1cc12b1` |
| `talma_r6/test/trap_slice_len_neg.talma` | `ad50fdefe235c85562f17abe71cfe81315edd8aa09e1b891216558e843e04d78` |
| `talma_r6/test/trap_slice_len_past.talma` | `7d9fd6088cbc2205a21a24e5ec75676d29401208bfcb05de7c4d58a3626c39f2` |
| `talma_r6/test/trap_slice_off_gt.talma` | `ec81970d6e333ecfe2e83d41f358d63c3fbbf6dc476ba54501a3b6551040a089` |
| `talma_r6/test/trap_slice_off_i64max.talma` | `28d0211ef34689954fa1854aa974e40991f31ce9f2d6d73190cc017329425bcb` |
| `talma_r6/test/trap_slice_off_i64min.talma` | `0b8abf42324aad98ff5d7ef9cf3a04f26a23e36f2073f8522f0f94907dcd97c6` |
| `talma_r6/test/trap_slice_off_neg.talma` | `e3794113eaff3d9f283fbcaa0bc43f116fa84ba9c64ecc7edd215b8738ea44f0` |
| `talma_r6/test/trap_slice_overflow_pair.talma` | `57436fb3a83ff845f77b85a7de3131055c7e0e8c1478d0a4ff2c510285508a4b` |
| `talma_r6/test/trap_view_slice_len_i64max.talma` | `4e721d2e38bc531850f9a209a333ea98b01b80be593ba58f84a4402729780aad` |
| `talma_r6/test/trap_view_slice_len_i64min.talma` | `351de60b833d96a0c07f4d067386f0f07fdefba112fd5d34784e8a823b322c4c` |
| `talma_r6/test/trap_view_slice_len_neg.talma` | `0b195ef1a626049871df5424789e91ce3d8f1648b1e36800f3277a1c8d131122` |
| `talma_r6/test/trap_view_slice_len_past.talma` | `d080bb14806c5dc4a736d3e78c12fdb9bf90c7f6a9cc5ad756ca999ea9137e81` |
| `talma_r6/test/trap_view_slice_off_gt.talma` | `accf65f52203131798d72c0912af0b6123fd3ffc5b714a7b3edc35d26166e234` |
| `talma_r6/test/trap_view_slice_off_i64max.talma` | `65b6779bd7db038d8e35ff2b8a1b05804c2c11f3ee6f9e11c778b168c7aeb556` |
| `talma_r6/test/trap_view_slice_off_i64min.talma` | `28b6fbab5427cee63ec6a0592a16af952ac220d4ffa02982cd83bb95bb061f15` |
| `talma_r6/test/trap_view_slice_off_neg.talma` | `8eb881aa8bd016b6f09b14bffb4cd6651eafe7db456be645c0d9c061472dc6f1` |
| `talma_r6/test/trap_view_slice_overflow_pair.talma` | `e462e6f6d8634668344cef553b42aeed2daaf34ece2871eb30f8c58707e7eb59` |
| `talma_r6/test/view_alias_overlap.talma` | `eaafd0b416bd75e124d52b0e01afaa4219153d6c9880a977ce82855682a8b966` |
| `talma_r6/test/view_deep_nested.talma` | `ec752440cbca7647db1bd75ac97141fc9dae3d66112f3c7643eb3d9052872020` |
| `talma_r6/test/view_lifetime_owner.talma` | `402230c2d9529ff08443a9c1b625468ad7926bd258c46087051071c4a5365afb` |
| `talma_r6/test/view_lifetime_owner_first.talma` | `cda34635c186ce13293ccbb8baf783e949c5389128c6e0f8f837a0abfa633b52` |
| `talma_r6/test/view_lifetime_parent.talma` | `7f836da665b88b059951ce08b28888b31baf5817150d664157735523120799da` |
| `talma_r6/test/view_no_copy_large.talma` | `7e3571643556ed74849f957bb1b0ed0c0e61e8cc18289dd563359b54670f8ecb` |
| `talma_r6/test/view_no_copy_small.talma` | `f11e42fb1213672bd765c933a64ce64b7ba4b6239b0f5900b6f632e45ae59f7b` |
| `talma_r6/check-step.sh` | `dbc8c09289ca19744c8da86d4124eee15fbf4f72140384484b552a6ae8459f2b` |

`talma_r6/FREEZE_READINESS.md` is not in `R6_HASHES` (a file cannot contain its own hash row) and neither is `talma_r6/check-step.sh` (the gate records its own line/byte/sha facts above and in this table). `R6_HASHES` pins `talma_prereqs/VIEW-SEMANTICS.md`, all r6 records other than FREEZE, the source and seed, the fixture-local helper, all 46 fixtures, and both validators; R6f checks every row against the tree and requires the exact row in this table.

## Exact inherited gate adaptations in `talma_r6/check-step.sh`

Compared with `talma_r5/check-step.sh` (15603 lines, 897996 bytes, sha256 `0dfeb2fdc0f23004bca5d108ae8f2a3aa08bc401cf57ec83e69d832ef3293baa`), the inherited prefix has these documented changes; all other inherited assertions, old-root lists, model-corpus call, fixtures, and fixed-point checks stay unchanged; gate (5) reports `same` and gate (8) is the hard `clif_B == clif_C` fixed point.

1. Header/chain: `SRC="$ROOT/talma_r6/src/compiler.talma"`, `PARENT_FROZEN="$ROOT/talma_r5/frozen.clif"`, banner `talma_r6 step check (StringView, slice, and boundary-aware view semantics; bootstrap from talma_r5/frozen.clif)`, step (1) `build P (r5) from talma_r5/frozen.clif`, steps (2)-(7) r6 child/r5 parent labels, gate (5) `same` expectation names r6 unchanged from r5 (10 changed lines).
2. 37 current-seed comparison lines in the inherited M1-M8, C1-C7, and O1-O4 blocks retargeted from `$ROOT/talma_r5/frozen.clif` to `$ROOT/talma_r6/frozen.clif`; `R5SEED`, `R4SEED`, `R3SEED`, `R2SEED`, `R1SEED`, `O5SEED`, `O6SEED`, and the r5 block identity checks keep their tier paths.
3. Restored `R4SRC="$ROOT/talma_r4/src/compiler.talma"` in the inherited R4 block (carried r5 review note; r5 had left it at r5 source); `talma_r5/` is not edited.
4. Current-doc/CI retargets in inherited O5d, R1e, R2f, R3f, R4f, and R5f: README gate/seed, BENCHMARKS gate/RESULTS pointer, PERFORMANCE_DISCIPLINE gate, BACKEND_ASSEMBLER_NOTE gate/seed, TOOL_LANGUAGE_PLAN r6 status, archive README gate/root, and CI positive gate tokens moved to r6. Positive and negative CI checks require `bash talma_r6/check-step.sh` and reject `bash talma_r5/check-step.sh` in O5d/R1e/R2f/R3f/R4f/R5f (16 inserted negative-check lines). Frozen-record tokens (`linux-glibc-aarch64`, POLICY.md, STRUCTURE-REGISTRY.md, NUMERIC-COMPARATOR.md, OWNED-STORAGE.md, FAILURE-CHANNEL.md, MAP-SET-VERDICT.md, `talma_prereqs/lib/`, `std/pre/`) stay unchanged and green; historical r5 record pins stay intact.
5. 11 inherited `ci_policy.py` invocations retargeted to `talma_r6/test/ci_policy.py` (O6d, R2f, R3f, R4f, R5f); one r6 validator hash row added to `O6_FIXTURE_HASHES` after the unchanged r5 row. Four stale-gate mutations retargeted to replace `bash talma_r6/check-step.sh` with `bash talma_r5/check-step.sh`; R6e/R6f repeat the stale-gate fault with the r6 validator.
6. Appended R6a-R6f block (new; source/seed identity and mutation, decision-record validation and mutations, fixtures/traps/interposer/Valgrind/pre_root, before-failing parent tree, fire-on-fault arms, pins/docs/CI/old-root/non-claims). The gate has no wall-clock timing assertion.

## Fire-on-fault and before-failing table

| arm | mechanism | required failure | observed |
|---|---|---|---|
| R6a source/seed mutations | `sed` mutates scratch r6 source and scratch seed (match-nonempty) | match nonempty; detected | both matches nonempty; source/seed identity pinned to r5 copies |
| R6b decision record | scratch mutations remove/alter required sections and boundary/lifetime/copy/deep/continuation/falsifier/non-claim/option/field tokens | `DECISION CHECK FAIL` | all ten mutations rejected with `DECISION CHECK FAIL` |
| R6d before-failing | scratch parent-like path set lacks VIEW-SEMANTICS.md, r6 records, fixtures, validators; r5 tree lacks r6 paths | `R6 PRESENCE FAIL`; `DECISION CHECK FAIL: missing decision record` | both diagnostics observed; r5 tree carries no r6 paths |
| R6e boundary check | scratch `std/viewprobe.talma` mutates continuation/end check `(viewDecodeAt v i) >= 0` to truthy `1` | `boundary_scalar_valid` nonzero | compile/link succeeded; fixture failed rc=1 under mutation |
| R6e remaining-length bounds | scratch `std/viewprobe.talma` mutates `len > rem` to `len >= rem` | `boundary_scalar_valid` nonzero | compile/link succeeded; fixture trapped rc=136 under mutation |
| R6e copy-versus-view oracle | scratch fixture mutates expected view byte (oracle) | copy/view fixture nonzero | compile/link succeeded; fixture failed rc=1 under mutation |
| R6e lifetime/alias oracle | scratch `view_lifetime_owner.talma` mutates expected view byte (oracle) | lifetime fixture nonzero | compile/link succeeded; fixture failed rc=1 under mutation |
| R6e decision validator | scratch record removes falsifier token | `DECISION CHECK FAIL` | mutated record rejected with diagnostic |
| R6e CI stale gate | scratch CI replaces r6 gate with r5 gate | `CI POLICY FAIL` | stale gate rejected by `talma_r6/test/ci_policy.py` |
| R6e inherited s2/s3 | inherited V3/V7/V13/V14 and U1-U13 blocks run unchanged in this gate; compiler source byte-identical to r5 | inherited blocks green; no r6 compiler mutation arm | inherited blocks green; no compiler mutation arm added |
| R6f CI stale gate | scratch CI replaces r6 gate with r5 gate | `CI POLICY FAIL` | stale gate rejected |
| R6f old-root/compiler | 33-entry old-root manifest hashes, `talma_prereqs/lib` module set, r6 source compared to r5 | mismatch rejected | all 33 hashes unchanged; pinned five prototype modules unchanged; compiler byte-identical |
| carried r5 `r5_run_mut` note | future arms must not accept compile/assemble/link failure as a rejected runtime arm; r6_run_fault fails closed on compile/assemble/link failure and asserts match nonempty before accepting a runtime nonzero | compile failure not accepted | r6 arms observed compile/link success and runtime failure |

R6c traps are exit-code arms only (30 fixtures at `exit 136`, 4 at `exit 137`), not interposer- or Valgrind-clean; the positive fixture set (12 fixtures) is interposer-clean (`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`) and Valgrind-clean (`ERROR SUMMARY: 0 errors`, no invalid read/write, no definitely lost where Valgrind is present; inherited host condition printed when absent). Exact MFL lines, Valgrind summaries, commands, caps, and instrument limits are in `talma_r6/RESULTS.md`.

## Carried notes

- r5 diagnostics README compile procedure note: to build the non-gate `talma_r5/test/diagnostics/champ_collision_leak/` reproducer, place `champ_map_draft.talma` as `std/pre/champ_map.talma` in an include root ahead of `talma_prereqs/lib`; the draft is not under `talma_prereqs/lib/` and is not a gate arm. Recorded without editing the r5 diagnostics README.
- r5 `r5_run_mut` compile-failure acceptance note: carried for future arms; compile/assemble/link failure must not be counted as a rejected runtime arm. r6 arms assert compile/link success before checking runtime failure.
- r3/r4 notes for `talma_r10` (frozen files not edited): `talma_prereqs/OWNED-STORAGE.md` §4 wording about empty `Array`/`Buffer` explicit free conflicts with pinned `arrFree`/`bufFree` behavior; `talma_r3/RESULTS.md` overstates the `raw_array_buffer.talma` growth-pointer assertion (it asserts shared backing pointers while capacity remains and does not assert a growth pointer change after reallocation); `talma_r2` `NUMERIC-COMPARATOR.md` path wording and pinned `talma_platform/ARC-PROPOSAL.md` wording are carried for consolidation in `talma_r10`.
- Carried open findings remain in `STATE.md` Open findings and `talma_prereqs/ARC-PROPOSAL.md` §10 with owners and triggers: c1/c2 heap-data helper parameter and drop-placement behavior (`MFL 5 1 4`, owner `compiler/RC ownership tier`), CHAMP collision/list path-copy leak (`MFL 17 14 3`, owner `compiler/RC ownership tier`, conditional `talma_r9` trigger), vtFindByTag cross-type tag collision, Map String (Result String Error) monomorphization depth, writeAllR partial-write, envGetR lifetime, closed-handle behavior, c7 shapes, G5 Valgrind host condition, Stat allocation, T18 reuse non-fire, and the recorded `talma_r10`/later-tier notes. None is deleted.

## Gate and CI evidence

- `bash talma_r6/check-step.sh`: exit 0, final line `all checks passed (.clif size: 1111902 bytes)`; R6a source/seed identity and mutation; R6b decision validation and ten record mutations; R6c twelve positives with MFL/Valgrind and 34 trap exit codes plus `PRE ROOT CHECK OK`; R6d before-failing diagnostics; R6e fire-on-fault arms and inherited s2/s3 presence; R6f pins, docs, CI positive/stale fault, old-root manifest, `R6_HASHES`, r5 gate facts, no new `.talma` under `talma_prereqs/lib`.
- `bash assembler/check-step.sh`: exit 0, `assembler checks passed`.
- `bash talma_o6/check-platform.sh`: exit 0, `check-platform: all checks passed host=linux-glibc-x86_64`.
- `python3 talma_r6/test/decision_check.py talma_prereqs/VIEW-SEMANTICS.md`: `DECISION CHECK OK` (option=a); `python3 talma_r5/test/pre_root_check.py --root .`: `PRE ROOT CHECK OK`; `python3 talma_r6/test/ci_policy.py .github/workflows/ci.yml`: `CI POLICY OK` for jobs `check` and `platform-arm64`.
- CI two jobs: `check` on `ubuntu-latest` runs Rust 1.99.1, assembler check, `bash talma_r6/check-step.sh`; `platform-arm64` on `ubuntu-24.04-arm` runs Rust 1.99.1, assembler check, `bash talma_o6/check-platform.sh`; both 15-minute timeouts, correctness only, no quiet-machine timing assertion.
- No compiler source, seed, pinned-root, runtime, assembler, driver, old-tier, or archived-path change; no new `.talma` under `talma_prereqs/lib/` beyond the pinned five; no performance claim and no compile-time scaling set.
