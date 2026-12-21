# talma_r10 freeze-readiness: consolidation, policy/registry freeze, and closure record

Built from `talma_r8/frozen.clif` byte-identically; inherited s1-s4, m1-m8, c1-c7, o1-o6, r1-r8 gates, the model corpus, old-root hashes, platform gate, and fixed point remain green on the x86_64 host. This is the as-built record for `talma_r10/PROPOSAL.md` and the `talma_r10` row of `talma_prereqs/ARC-PROPOSAL.md` §8.2 and §8.3. The tier freezes `talma_prereqs/ARC-CLOSURE.md`, the final consolidated policy and registry, the closure record checks, and the r10 records. It changes no compiler, seed, pinned root, runtime, assembler, driver, or old-tier behavior, adds no new `.talma` module under `talma_prereqs/lib/`, and makes no performance claim, no new runtime measurement, and no compile-time scaling set. No item 5 library, no JSON parser or serializer, no float type or operation, no regex or glob library, no item 6 performance primitive, no phase-2 tool benchmark, no quiet-machine gate assertion, no new shared module under `talma_prereqs/lib/std/pre/`, no surface decision, no concurrency or region work, and no general-purpose feature is included. `talma_r9` is skipped with the recorded no-trigger decision in `talma_prereqs/OWNERSHIP-MODEL.md` §8 and `talma_r9/` does not exist; the parent seed chain is `talma_r8/frozen.clif` -> `talma_r10/frozen.clif`. `STATE.md` is merge-maintained and is not edited.

**Evidence labels.** A claim is `(measured)` when it names the command, instrument, conditions, and output; `(derived)` when it names premises and the step; `(hypothesis)` when it names the observation that would settle it. Load-bearing claims carry a falsifier. No `talma_r10/RESULTS.md` exists; `talma_prereqs/ARC-CLOSURE.md` is the results record.

## Baseline facts

- Baseline commit: `15d01aeb0967567f8587172ee1ce87b4a659c533` on `main`, clean tree.
- Parent seed: `talma_r8/frozen.clif`, 1111902 bytes, sha256 `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`; `talma_r9/` does not exist and `talma_r9` is skipped with the no-trigger decision in `talma_prereqs/OWNERSHIP-MODEL.md` §8.
- Source: `talma_r10/src/compiler.talma`, 12208 lines, 629075 bytes, sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`, byte-identical to `talma_r8/src/compiler.talma` (`cmp -s` exit 0).
- Frozen seed: `talma_r10/frozen.clif`, 1111902 bytes, sha256 `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`, byte-identical to `talma_r8/frozen.clif` (`cmp -s` exit 0).
- Decision/closure record: `talma_prereqs/ARC-CLOSURE.md`, validated by `talma_r10/test/closure_check.py` with `CLOSURE CHECK OK`.
- Parent gate facts pinned: `talma_r8/check-step.sh` is 16959 lines, 1004978 bytes, sha256 `cc011c21964a6fd5831b99d8f955df58091fba911b19f3d006ceb56bef3e2989`; `talma_r8/R8_HASHES` is unchanged and its 29 rows stay pinned. `talma_r7/check-step.sh` remains 16459 lines, 964521 bytes, sha256 `a013581acaf638906f3458176e23182d20086b7f9407123a2952af9bc68f5067`; both parent gates remain unchanged.
- Gate artifacts: `talma_r10/check-step.sh`, 17384 lines, 1034262 bytes, mode 755, `bash -n` clean, sha256 `c2122d6d97ea03de52972cfca7d0ef9e31e58938600c5dcb089866050e79c2bb`; `talma_r10/test/closure_check.py` and `talma_r10/test/ci_policy.py`, executable.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; Solus 4.9 Serenity; 32 cores; `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; `ldd (Solus) 2.44`; `Python 3.14.11`; `valgrind-3.28.1`; `perf version 7.3.9`; `heaptrack` absent. Default stack limit before capping: 16384 KB.

## Frozen file hashes

| file | sha256 |
|---|---|
| `talma_prereqs/ARC-CLOSURE.md` | `57333718437c4d3068b936c1b3ead173e8506a20964a675921de0a462b539b89` |
| `talma_r10/PROPOSAL.md` | `7941b4d33134e19a28f7ed2e7cec59dd688c0286e9d52cdda5682c1c31fb770e` |
| `talma_r10/check-step.sh` | `c2122d6d97ea03de52972cfca7d0ef9e31e58938600c5dcb089866050e79c2bb` |
| `talma_r10/src/compiler.talma` | `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77` |
| `talma_r10/frozen.clif` | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| `talma_r10/test/closure_check.py` | `0a9f6eb0a74355f3b6245af115f8386d927a722301aa824a428cc7db226c82c8` |
| `talma_r10/test/ci_policy.py` | `3b6cfce8e4371891abc098ddc2f108243a181dc171e4c97e085daf45063b80fb` |

`talma_r10/R10_HASHES` pins `talma_prereqs/ARC-CLOSURE.md`, `talma_r10/PROPOSAL.md`, `talma_r10/FREEZE_READINESS.md`, `talma_r10/check-step.sh`, `talma_r10/src/compiler.talma`, `talma_r10/frozen.clif`, `talma_r10/test/closure_check.py`, and `talma_r10/test/ci_policy.py` (8 rows). `talma_r10/R10_HASHES` is self-pinning-exempt: its own hash cannot live inside itself. It pins every other r10 artifact including `talma_r10/FREEZE_READINESS.md`; its integrity is carried by the committed file, PR review, and the closure record. `talma_r10/FREEZE_READINESS.md` is pinned by `R10_HASHES` (`pinned by \`R10_HASHES\``); its own hash row lives in `R10_HASHES` because a file cannot contain its own sha256 row, and this table records exact rows for every other pinned file. R10e checks every `R10_HASHES` row against the tree and requires the exact row in this table for every pinned file except `FREEZE_READINESS.md`, whose row is the `R10_HASHES` row; it also records the self-pin exemption and pin-file integrity statement here.

## Exact inherited gate adaptations in `talma_r10/check-step.sh`

Compared with `talma_r8/check-step.sh` (16959 lines, 1004978 bytes, sha256 `cc011c21964a6fd5831b99d8f955df58091fba911b19f3d006ceb56bef3e2989`), the inherited prefix has these documented changes; all other inherited assertions, old-root lists, model-corpus call, fixtures, and fixed-point checks stay unchanged; gate (5) reports `same` and gate (8) is the hard `clif_B == clif_C` fixed point. `diff -u talma_r8/check-step.sh talma_r10/check-step.sh` reports 160 deleted lines and 575 inserted lines, including the appended R10a-R10h block; the new gate size is 17384 lines and 1034262 bytes.

1. Header/chain: `SRC="$ROOT/talma_r10/src/compiler.talma"`, `PARENT_FROZEN="$ROOT/talma_r8/frozen.clif"`, banner `talma_r10 step check (consolidation, policy/registry freeze, and closure record; bootstrap from talma_r8/frozen.clif)`, step (1) `build P (r8) from talma_r8/frozen.clif` with failure message naming `talma_r8/frozen.clif`, steps (2)-(7) r10 child/r8 parent labels, gate (5) `same` expectation names r10 unchanged from r8, and the gate (5) else message names the r8 emit path.
2. 37 current-seed comparison lines in the inherited M1-M8, C1-C7, and O1-O4 blocks retargeted from `$ROOT/talma_r8/frozen.clif` to `$ROOT/talma_r10/frozen.clif`; `R8SEED`, `R7SEED`, `R6SEED`, `R5SEED`, `R4SEED`, `R3SEED`, `R2SEED`, `R1SEED`, `O5SEED`, `O6SEED`, and the r8 block identity checks keep their tier paths pinned.
3. Current-doc/CI retargets in inherited O5d, R1e, R2f, R3f, R4f, R5f, R6f, R7f, and R8h: README gate/seed, BENCHMARKS gate and `talma_prereqs/ARC-CLOSURE.md` record pointer, PERFORMANCE_DISCIPLINE gate, BACKEND_ASSEMBLER_NOTE gate/seed, TOOL_LANGUAGE_PLAN r10 status and `ARC-CLOSURE.md` pointer, archive README gate/root, and CI positive gate tokens moved to r10. Positive and negative CI checks require `bash talma_r10/check-step.sh` and reject `bash talma_r8/check-step.sh` in O5d/R1e/R2f/R3f/R4f/R5f/R6f/R7f/R8h (9 negative-check lines inserted, keeping existing r7 and older rejections). Frozen-record tokens (`linux-glibc-aarch64`, POLICY.md, STRUCTURE-REGISTRY.md, NUMERIC-COMPARATOR.md, OWNED-STORAGE.md, FAILURE-CHANNEL.md, MAP-SET-VERDICT.md, VIEW-SEMANTICS.md, DEEP-STACK.md, OWNED-STORAGE.md, `talma_prereqs/lib/`, `std/pre/`, retained r5/r6/r7/r8 records) stay unchanged and green; historical r5/r6/r7/r8 record and fixture pins stay intact. The R8h README token list gains `talma_prereqs/ARC-CLOSURE.md`, `talma_r10/PROPOSAL.md`, and `talma_r10/FREEZE_READINESS.md`.
4. 22 inherited `ci_policy.py` invocations retargeted to `talma_r10/test/ci_policy.py` (O6d 5, R2f/R3f/R4f 2 each, R5e 1, R5f 1, R6e 1, R6f 2, R7e 1, R7f 2, R8g 1, R8h 2). One r10 validator hash row added to `O6_FIXTURE_HASHES` after the unchanged r8 row (`3b6cfce8e4371891abc098ddc2f108243a181dc171e4c97e085d45063b80fb talma_r10/test/ci_policy.py`). Stale-gate mutation arms retargeted to replace `bash talma_r10/check-step.sh` with `bash talma_r8/check-step.sh` in R2f/R3f/R4f/R5e/R6e/R6f/R7e/R7f/R8g/R8h (10 arms).
5. R7f and R8h gate ledger-rule lines scanned path changed to `$ROOT/talma_r10/check-step.sh`; the non-comment `STATE''.md` rule and self-exclusion stay unchanged. R10f repeats the ledger rule on the whole r10 gate.
6. Appended R10a-R10h block (new; source/seed identity and mutation, closure record positive and 17 fire-on-fault mutations, before-failing parent and boundary/failure arms, final policy/registry/findings consistency, docs/CI/pins/frozen-record/old-root/gate-facts, ledger rule, report and pin counts, correctness-only/non-claims). The gate has no wall-clock timing assertion.

## Fire-on-fault and before-failing table

| arm | mechanism | required failure | observed |
|---|---|---|---|
| R10a source/seed mutations | `sed` mutates scratch r10 source and scratch seed (match-nonempty) | match nonempty; detected | both matches nonempty; r10 source/seed equal r8; fixed point (5)/(8) same; self-reproduction matched; `(R10a)` info emitted ok |
| R10b closure record | 17 scratch mutations (removed tier row, altered merge commit, removed r9 skip, removed policy rule, removed registry base/amendment row, blanked field, removed exposed-mutable freeze rule, removed decision falsifier, removed instrument limits, changed old-root hash, removed retained finding, removed plan pointer, removed closure criterion, duplicate registry row, omitted/claimed performance claim) | `CLOSURE CHECK FAIL` | 17/17 rejected with `CLOSURE CHECK FAIL`; exact diagnostics below |
| R10c before-failing | parent-like path set lacks closure/r10 records; r8 tree lacks r10 paths and R10 block; scratch root missing a tier gate record | `R10 PRESENCE FAIL`; `CLOSURE CHECK FAIL: missing closure record`; `CLOSURE CHECK FAIL: missing gate record` | `CLOSURE CHECK FAIL: missing closure record: /tmp/.../r10_parent_paths/talma_prereqs/ARC-CLOSURE.md`; `CLOSURE CHECK FAIL: missing gate record: talma_r3/check-step.sh`; missing tier, changed old-root hash, missing finding, and missing plan pointer each produced `CLOSURE CHECK FAIL` |
| R10d consistency | policy 7+10, registry 35 rows/29 base/6 new, decisions 9, criteria 6, findings keys, frozen hashes and old-root manifest | `R10D OK` | `R10D OK: policy=7+10 registry_rows=35 base_rows=29 amendment_rows=6 exposed_mutable_checked decisions=9 criteria=6 findings=51 frozen_records=11 old_root_manifest=33` |
| R10e docs/CI/pins | README/BENCHMARKS/PERFORMANCE/BACKEND/TOOL_LANGUAGE/archive/CI, stale CI gate fault, 33 old-root hashes, pre-root check, 11 frozen hashes, R10_HASHES/FREEZE rows, r7/r8 gate facts, source/seed identity | `CI POLICY OK`; `PRE ROOT CHECK OK`; mismatch rejected | `CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`; `PRE ROOT CHECK OK`; 33 old-root hashes unchanged; 11 frozen record hashes unchanged; R10_HASHES rows=8; FREEZE rows match; r7 gate 16459/964521/`a013581a...`; r8 gate 16959/1004978/`cc011c21...`; no new `.talma`; source/seed equal r8; no performance claim |
| R10f ledger rule | non-comment r10 gate lines checked for literal assertion on the merge-maintained ledger file | passes only with no ledger assertion | passes; `(R10f)` info emitted ok |
| R10g/R10h report | closure validator output, pin counts, no wall-clock non-comment line, non-claim tokens | `CLOSURE CHECK OK`; counts; tokens | `CLOSURE CHECK OK: ... 35 registry rows, 29 base rows, 7 policy rules, 10 ownership rules, 9 decisions, 51 findings, 33 old-root hashes, 11 frozen records`; `R10_HASHES rows=8 freeze_pinned_rows=7`; non-claims and no-timing checks ok |

## Carried notes

- `talma_r9` skip is carried from `talma_prereqs/OWNERSHIP-MODEL.md` §8 and `talma_r8/FREEZE_READINESS.md`; no `talma_r9/` directory is created.
- `R8_HASHES` self-pin note, r7 ledger-rule retarget, r7/r8 CI runtime margin, r8 carried findings, and the r3/r4/r6 wording notes are carried unchanged without editing frozen records; the r3/r4 wording notes are resolved by the consolidation amendments in `talma_prereqs/ARC-CLOSURE.md` §3.
- Carried open findings remain recorded in `talma_prereqs/ARC-CLOSURE.md` §7 and the frozen tier records; no finding is deleted.

### R10b observed diagnostics

- `removed_tier_row`: `CLOSURE CHECK FAIL: delivered-tier table missing talma_r4`
- `altered_merge_commit`: `CLOSURE CHECK FAIL: talma_r1 merge commit differs from recorded history: 0000000000000000000000000000000000000000`
- `removed_r9_skip`: `CLOSURE CHECK FAIL: delivered-tier table missing talma_r9 skip row`
- `removed_policy_rule`: `CLOSURE CHECK FAIL: missing POLICY rule statement: persistent apis and linear or transient mutable builders sit behind module boundaries`
- `removed_registry_base_row`: `CLOSURE CHECK FAIL: registry missing base row: string`
- `removed_registry_amendment_row`: `CLOSURE CHECK FAIL: registry missing amendment row: conservative T18 reuse-gate contract`
- `blanked_registry_field`: `CLOSURE CHECK FAIL: registry row has blank field: \`Stat\``
- `removed_exposed_freeze`: `CLOSURE CHECK FAIL: exposed mutable row missing freeze rule: \`Array\``
- `removed_decision_falsifier`: `CLOSURE CHECK FAIL: decision entry missing falsifier: r5 map/set verdict and T18 re-probe`
- `removed_instrument_limits`: `CLOSURE CHECK FAIL: measurements section missing token: instrument limits`
- `changed_old_root_hash`: `CLOSURE CHECK FAIL: listed old-root hash differs from manifest: talma_stdlib/lib/std/args.talma`
- `removed_retained_finding`: `CLOSURE CHECK FAIL: findings table missing required finding: champ collision/list path-copy leak`
- `removed_plan_pointer`: `CLOSURE CHECK FAIL: plan pointer section missing token: docs/tool_language_plan.md`
- `removed_closure_criterion`: `CLOSURE CHECK FAIL: closure criteria missing: old-root hash and exact list unchanged`
- `duplicate_registry_row`: `CLOSURE CHECK FAIL: duplicate registry row: \`Array\``
- `omitted_no_performance_claim`: `CLOSURE CHECK FAIL: missing no performance claim statement`
- `claimed_performance`: `CLOSURE CHECK FAIL: performance claim stated without the full record`

## Gate and CI evidence

- `bash talma_r10/check-step.sh`: exit 0, final line `all checks passed (.clif size: 1111902 bytes)`; `/usr/bin/time -p` observed `real 3m19.33s` (`199.33 s`), `user 263.60 s`, `sys 16.65 s` on the recorded x86_64 host. R10a source/seed identity, fixed point (5)/(8), self-reproduction, exact file list, `talma_r9` skip/absence, and source/seed mutation arms passed; R10b positive `CLOSURE CHECK OK` plus 17 rejected record mutations; R10c before-failing and boundary diagnostics; R10d `R10D OK` counts; R10e docs/CI/pins/frozen/old-root/gate-facts; R10f ledger rule; R10g closure output and pin counts; R10h non-claims. Inherited s1-s4, m1-m8, c1-c7, o1-o6, r1-r8 gates, model corpus, old-root hashes, platform gate, and fixed point green.
- `python3 talma_r10/test/closure_check.py --root . --record talma_prereqs/ARC-CLOSURE.md`: `CLOSURE CHECK OK: talma_prereqs/ARC-CLOSURE.md (113558 bytes; 35 registry rows, 29 base rows, 7 policy rules, 10 ownership rules, 9 decisions, 51 findings, 33 old-root hashes, 11 frozen records)`.
- `python3 talma_r10/test/ci_policy.py .github/workflows/ci.yml`: `CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`.
- `python3 talma_r5/test/pre_root_check.py --root .`: `PRE ROOT CHECK OK`.
- `bash -n talma_r10/check-step.sh`: exit 0; `bash assembler/check-step.sh`: exit 0, `assembler checks passed`; `bash talma_o6/check-platform.sh`: exit 0, `check-platform: all checks passed host=linux-glibc-x86_64`.
- CI two jobs: `check` on `ubuntu-latest` runs Rust 1.99.1, assembler check, `bash talma_r10/check-step.sh`; `platform-arm64` on `ubuntu-24.04-arm` runs Rust 1.99.1, assembler check, `bash talma_o6/check-platform.sh`; both 15-minute timeouts, correctness only, no quiet-machine timing assertion.
- No compiler source, seed, pinned-root, runtime, assembler, driver, old-tier, or archived-path change; no new `.talma` under `talma_prereqs/lib/` beyond the pinned five; no performance claim and no compile-time scaling set. These records and carried probes are not phase-2 tool benchmarks.
