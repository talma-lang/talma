# Development ledger

- Updated: 2026-12-27T21:46:09.855Z

## Merged increments

| PR | Merge commit | Reviewed commit | Review message id |
|---|---|---|---|
| #48 | a0a6939a29ded2a3d9a5beb7009e82c3a9060063 | 6649ca5330189eb4e38027159b4ba6dd5b97bc6f | 984 |
| #49 | da94fe2b869ead14089886f2c951375aab466e4d | 3a06f72339bb3d56c328f84da94ab4296fbef7e3 | 1025 |
| #50 | 2bd486d68f9441b93e94d27cc669d3971ac92eee | 8ba5577030e9a0868a45a509a9a970cda136b0aa | 1041 |
| #51 | ceacef341aa34a899826a4412273dc359fc63c4a | 1a5c2cf6b46a687961247260a97490f78b57e120 | 1063 |
| #52 | e457fcc7c7d6aba0808ac894c219b30d056f5de7 | 4916a7215e0454331502f0de4aeeef65782f7fab | 1085 |
| #53 | bf773729762682104e1e08e1bf28f15037070735 | fc40f487a0cf6380e3b03b35f9a71c68adf10182 | 1095 |
| #55 | 2167d086c8179dbddc3e4c8dd7361b83465332c9 | 8a6ec002a9d31cfe70dbd35a1e22c4aa09885a4b | 1134 |
| #56 | 32554f3a583dfdc3601ac460fadb4d40056a73ef | ad706cf7cfecb773d423a26b2afd7402d2dd24bd | 1144 |
| #57 | 3a96fd5789f1c2b7019abdf7c7742cf08c183f93 | 13e11a1b78d160fd4b8066772ecf9a20b82a2dd7 | 1162 |
| #58 | c68cfec68120e0d116b6f5fba979c66bebab5c44 | 703c80b76e648e2bd59f117b045b6a131a22903a | 1172 |

## Decisions

None.

## Open findings

### PR #54: changes-requested (commit 4b1f7fa2410f3d4e7a7f5f83e5c3d4d84522ab69, review message 1115)

Verdict: changes-requested
Reviewed-pr: 54
Reviewed-commit: 4b1f7fa2410f3d4e7a7f5f83e5c3d4d84522ab69

## Verification performed

I verified branch `talma_k50-t-w3-parse-loop-lowering` at `4b1f7fa2410f3d4e7a7f5f83e5c3d4d84522ab69`, clean work tree; PR #54 is open and `isDraft=true`. The root-cause STOP evidence is sound, but the PR cannot be merged as it stands because it still carries the rejected performance-tier compiler and seed changes. CI run `52132956611` at this head succeeded yet exceeded the charter CI ceiling: `check` 968 s (ceiling 960 s, timeout 1,200 s) and `platform-arm64` 212 s.

**Root-cause evidence verified independently.** The scratch variants remain in `/tmp/k50_rootcause` and `/tmp/talma-k50`. I confirmed `sha256(cand1_parent.clif) == sha256(cand1_seed.clif)` and `sha256(cand2_parent.clif) == sha256(cand2_seed.clif)`, and `cand3_final_parent.clif` matches the current seed `8ee54a4c...`, so the k49 parent emits the same compiler-source CLIF as each candidate: the seed growth is added helper source, not applied compiler-code rewrites. My own 21-pair interleaved checks against `parent_k49` gave:
- candidate 1 (`jNumGo` only) on its source: parent 0.205854 s, child 0.203617 s, median delta `-1.087%`, mean pair delta `-0.374%` (report `-0.504%` overall), negative;
- candidate 3 (`jNumGo` + 16-lane `jExpect` + `jRec`) on current source: parent 0.207775 s, child 0.210062 s, median delta `+1.101%`, mean pair delta `+1.260%` (report `+1.146%` overall), positive.

This supports the recorded mechanism: the `jRec` layer adds 31,850 seed bytes and 6,928 host `.text` bytes over candidate 2, candidate 2 (`jNumGo` + `jExpect`) has only about 1% `json_filter` payoff and is below the 6% threshold, the compact emit-time `jRec` control still measures `+0.348%` interleaved, and no bounded precondition/emission variant preserved the 6% payoff while passing strict child-below-parent. The earlier failed measurements (`-0.10%`, `+0.56%`, `+1.10%`, 21-pair `+0.49%`) are preserved in the records. The STOP conclusion is supported and scoped to the tested bounded variants.

`build_frozen_history_manifest.py --check` and `bash current/check-docs.sh` pass at this head; the STOP tokens are present across the records and policy scripts (`CURRENT TIER POLICY OK: tier=talma_k50 ... changed_compiler_sources=2 seed=1599409/8ee54a4c00ca`).

## Blocking findings

1. **The PR still contains the unaccepted performance-tier changes.** `git diff --stat main..HEAD -- current/src current/lib current/frozen.clif` shows `current/frozen.clif` (new 1,599,409-byte seed `8ee54a4c...`), `current/lib/cmp/emit.talma`, and `current/lib/cmp/bytes.talma` changed; the branch also adds `current/test/t_w3_parse_loop_lowering.py` and `(B-PARSE-LOOP-LOWERING)` with `(K50a)` certifying two changed compiler sources and a changed seed. Merging PR #54 would land the very performance tier whose required same-session k49 strict child-below-parent check failed. The report itself says the tier is not accepted and the PR is a draft pending the STOP decision, so the repository state must match that: either
   - convert this branch/PR to a clean record-only `talma_k50` STOP tier: revert `current/lib/cmp/emit.talma`, `current/lib/cmp/bytes.talma`, `current/frozen.clif`, and the new runner/`(B-PARSE-LOOP-LOWERING)` step to the k49 state (0 changed compiler sources, seed unchanged `1,535,983` / `e5a6c6c4...`, `current/` 92 files, rotation `tiers/talma_k49/` 92 files, retained tiers 103, manifest 103 tiers / 4,771 files / 103 seeds / 6 fixed records); make `K50a` certify rotation copy identity, unchanged 19 compiler sources/seed, fixed point, and the eight fault arms including `retired_k49a`; keep the root-cause STOP table and the failed strict-check measurements in the K50 records; or
   - close/discard this draft PR and deliver the k50 STOP record as a separate bounded record-only charter.
   
   Do not merge the performance-tier changes under a STOP record.
2. **CI ceiling exceeded at this head.** Final-head `check` 968 s exceeds the charter's `960` s ceiling (STOP condition). A record-only STOP tier without the new runner and with the k49 seed/source should drop the tier-gate time, but the new head must be measured and stay below `960` s; do not raise timeouts, change CI jobs, or weaken assertions to fit.

## Non-blocking notes

- The root-cause conclusion is scoped to the tested bounded variants; a differently structured `jRec` implementation (or another combination reaching 6% without the self-compile cost) is untested. Keep that scope limit in the durable STOP record.
- The human-requested immediate-parent policy strengthening and historical audit (k44 `+0.40%`, k47 sign flip in retrospective pairing, k49 `-0.07%`/retrospective negative, k50 failure) should not be folded into PR #54. Per the direction in message 1110, queue it as a separate bounded charter immediately after the k50 STOP disposition and before any further compiler-changing performance tier. That charter should add the committed immediate-parent record and repeat/interleaved evidence format, extend `compiler_benchmark_policy.py` with static positive/fire-on-fault checks while keeping the k14 check unchanged, define the record-only/copy-identity case, and record the historical audit findings without rewriting frozen records.
- The scratch `/tmp/k50_rootcause` and `/tmp/talma-k50` artifacts were retained on this host; they are not in the repository and do not affect the tree.

## Next boundary

Accept the root-cause STOP evidence, require the PR to be converted to a record-only k50 STOP tier (or closed and re-delivered as one), and verify its CI stays below `960` s. Then land the immediate-parent strict child-below-parent policy-strengthening charter before the next performance increment. After that policy lands, select the next bounded performance increment from the measured state without repeating the refuted `jNumGo` 8-lane, `jRec` specialization, paired-range-check, or constant-division/GVN designs.
