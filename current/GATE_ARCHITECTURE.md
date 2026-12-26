# Gate architecture

This record defines the active gate architecture for `talma_k36` and later
tiers. The active gate has three layers over one consolidated policy suite.

## Three layers

1. Current behavioral regression suite. The 269 legacy feature and arc step
   labels remain active with their assertions and fire-on-fault arms, because
   they exercise the current compiler, standard library, platform, collections,
   assembler, driver, and arc invariants. The behavioral assertions formerly
   carried by per-tier K arms are re-homed here under step labels `B-*`. The
   suite work is fixed and does not depend on the number of retained tiers.
2. Current-tier certification. Step `K36a` certifies only `talma_k36`: rotation
   copy identity for `tiers/talma_k35/` (102 files), exact current file list,
   byte-identical compiler source and seed against `tiers/talma_k35/`,
   immediate-parent fixed point `clif_A == clif_B == clif_C == current/frozen.clif`,
   and fire-on-fault arms for changed seed, changed source, extra or missing
   current files, changed mode, changed copy bytes, and immediate-parent
   mismatch. This tier has no ownership release rung and changes no compiler
   source or seed.
3. Frozen-history manifest audit. `current/test/frozen_history_audit.py`
   verifies `current/frozen_history_manifest.json` against `tiers/` by hashing
   all 89 retained tiers and 3550 files, checking every file size and mode,
   checking the 89 tier seed chain, checking `tier_count`, and checking recorded
   report tokens. The audit runs no compiler build and re-runs no historical
   release runner. Its `--self-test` arm checks mutated bytes, missing and
   additional files, wrong modes, wrong seed hashes, wrong tier counts,
   manifest drift, and recorded token drift.

The consolidated policy suite `current/test/gate_policy_suite.py` runs one
positive check and one fire-on-fault set per live policy invariant: docs,
findings, root, license, compiler benchmark, workload benchmark, CI policy,
changed-file classifier, closure, bottleneck, milestone, multi-compile,
instruction cost, buffer release, gate architecture, current tier record, and
the frozen-history manifest audit.

## Retired-arm coverage policy

Every retired historical assertion has a one-to-one replacement named in the
ledger below. A historical certification assertion is preserved by a manifest
entry that fixes the file bytes, size, mode, seed hash, and report tokens; a
behavioral assertion is preserved as an active `B-*` test with its fault arms;
a policy or document invariant is preserved in the consolidated policy suite
with a positive and fire-on-fault arm; and gate mechanism checks are preserved
by `G1`, which runs the active parallel replay, child failure propagation, and
policy cache recovery arms. No assertion is dropped and no threshold is
weakened. The inventory classified 269 legacy labels as kept current
behavioral tests and 156 K labels or groups as retired: 66 policy (P), 35
rotation or identity (R), 29 current behavioral (C, re-homed), 15 historical
certification (H, replaced by manifest), and 11 gate mechanism (G).

## Rotation rule

When a tier is frozen, its executable certification arms leave the active gate
and become a manifest entry in `current/frozen_history_manifest.json` under
`tiers/<tier>/`; its behavioral assertions join the single current behavioral
suite; its record policy files move with the frozen tier; and the next tier
adds only its own certification step and its own record updates. Historical
per-tier release runners and per-tier policy scripts are never re-executed
from the active path. The retired scripts remain in the frozen tier that owned
them, for example `tiers/talma_k35/test/`, and their active copies are removed
from `current/test/`.

## Growth invariant

Active gate work is bounded and does not grow with tier count. The active gate
contains one current-tier certification, the fixed behavioral regression suite,
one consolidated policy suite with one fire-on-fault set per invariant, and one
frozen-history manifest audit. A new tier adds one certification arm and one
manifest update, not a replay of every earlier tier. The frozen-history
manifest verification cost is linear in retained bytes with a fixed algorithm
and performs no compiler build or release run. Active step labels must not
reintroduce retired `K1a`-`K35d` arms or historical release reruns; the gate
architecture policy self-test rejects a retired arm that is still executed and
a manifest-covered file that is not checked. No timing pass/fail threshold and
no CI timing assertion are introduced.

## Adding a new invariant without duplicating

Add a current behavioral assertion to the single behavioral suite when it
exercises current compiler or tree behavior, or add one live policy check to
its existing policy script and one positive and one fire-on-fault case to
`current/test/gate_policy_suite.py`. Do not add a per-tier copy of an existing
policy, do not re-run a frozen tier's certification arms, and do not weaken or
delete an existing assertion without a ledger replacement and fault proof. When
new frozen evidence is added at rotation, update the manifest with the
deterministic generator and run the manifest audit self-test.

## Active labels

Active current-tier label: `K36a`. Active re-homed behavioral labels are listed
in the ledger replacement column as `B-*`. Active policy and mechanism labels
are the consolidated suite, `G1`, and the manifest audit.

## Coverage ledger

Class codes: C current behavioral regression, H historical certification,
P policy or document validation, R retained-tier rotation or identity check,
G gate mechanism self-test. Mixed rows name both classes.

| retired label or group | class | replacement |
|---|---|---|
| `K1a` | R/H | manifest + K36a |
| `K1b` | P | consolidated policy suite (compiler benchmark, CI) |
| `K1c` | C | B-COMPETCH |
| `K1c (2)` | P | consolidated policy suite (change_policy) |
| `K1c (3)` | C | B-CHAMP |
| `K1d` | P | consolidated policy suite (docs) |
| `K1d (2)` | P | consolidated policy suite (closure) |
| `K1e` | P | consolidated policy suite (findings) |
| `K1b (2)` | P | consolidated policy suite (root) |
| `K1b (3)` | P | consolidated policy suite (closure) |
| `K1f` | R/P | manifest + consolidated policy suite (docs/root) + K36a |
| `K2a` | R/H | manifest + K36a |
| `K2b` | C | B-F027/F065 |
| `K2c` | C | B-F020 |
| `K2d` | C | B-F045 |
| `K2e` | P | consolidated policy suite (compiler benchmark) |
| `K2f` | P | consolidated policy suite (findings/docs/root) |
| `K3a` | R/H | manifest + K36a |
| `K3b` | C | B-F069 |
| `K3c` | C | B-F077 |
| `K3d` | C | B-F013/F061 |
| `K3e` | P | consolidated policy suite (compiler benchmark) |
| `K3f` | P | consolidated policy suite (findings/closure/docs/root) |
| `K4a` | R/H | manifest + K36a |
| `K4b` | P | consolidated policy suite (workload benchmark) |
| `K4c` | C | B-WORKLOAD-EQ |
| `K4d` | P | consolidated policy suite (findings/closure/docs/root) |
| `K5a` | R/H | manifest + K36a |
| `K5b` | P | consolidated policy suite (closure/benchmark) + manifest |
| `K5c` | C/P | B-F078 + consolidated policy suite (findings/docs/root) + manifest |
| `K6a` | R/H | manifest + K36a |
| `K6b` | P | consolidated policy suite (bottleneck/closure/findings) |
| `K6c` | C | B-F078-STAT/DIRWALK |
| `K6d` | P | consolidated policy suite (findings/docs/root/closure/bottleneck) |
| `K7a` | R/H | manifest + K36a |
| `K7b` | P | consolidated policy suite (milestone) |
| `K7c` | P/G | consolidated policy suite (milestone) + gate architecture policy |
| `K7d` | P | consolidated policy suite (findings/docs/root/milestone) |
| `K8a` | R/H | manifest + K36a |
| `K8b` | P | consolidated policy suite (compiler benchmark) |
| `K8c` | H | manifest (tiers/talma_k8) + B-K11..B-K16 probe parity |
| `K8d` | P | consolidated policy suite (docs/findings/root/benchmark) |
| `K9d` | P | consolidated policy suite (docs/findings/root/benchmark) |
| `K10d` | P | consolidated policy suite (docs/findings/root/benchmark/workload) |
| `K8d-K10d` | G | legacy X5c-D1c parallel group retained; replay/failure in G1 |
| `K9a` | R/H | manifest + K36a |
| `K9b` | P | consolidated policy suite (compiler benchmark) |
| `K9c` | C | B-K9-PROBE |
| `K10a` | R/H | manifest + K36a |
| `K10b` | C | B-K10-STRUCT |
| `K10c` | C | B-K10-PROBE |
| `K11a` | R/H | manifest + K36a |
| `K11b` | C/P | B-K11-STRUCT + consolidated policy suite (compiler benchmark) |
| `K11c` | C | B-K11-PROBE |
| `K11d` | P | consolidated policy suite (all live policies) |
| `K12d` | P | consolidated policy suite (all live policies) |
| `K13d` | P | consolidated policy suite (all live policies) |
| `K14d` | P | consolidated policy suite (all live policies) |
| `K11d-K14d` | G | consolidated policy suite + G1 replay/failure |
| `K12a` | R/H | manifest + K36a |
| `K12b` | C/P | B-K12-STRUCT + consolidated policy suite (compiler benchmark) |
| `K12c` | C | B-K12-PROBE |
| `K13a` | R/H | manifest + K36a |
| `K13b` | C | B-K13-STRUCT |
| `K13c` | C | B-K13-PROBE |
| `K14a` | R/H | manifest + K36a |
| `K14b` | C | B-K14-STRUCT |
| `K14c` | C | B-K14-PROBE |
| `K16a` | R/H | manifest + K36a |
| `K16b` | C | B-F079-STRUCT |
| `K16c` | C | B-K16-PARITY |
| `K16d` | P | consolidated policy suite (all live policies) |
| `K17a` | R/H | manifest + K36a |
| `K17b` | P | consolidated policy suite (instruction cost) |
| `K17c` | C | B-PERF-SKIP |
| `K17d` | P | consolidated policy suite (all live policies) |
| `K18a` | R/H | manifest + K36a |
| `K18b` | P | consolidated policy suite (buffer release) |
| `K18c` | C | B-HEAP-ATTR |
| `K18d` | P | consolidated policy suite (all live policies) |
| `K19a` | R/H | manifest + K36a |
| `K19b` | P | consolidated policy suite (multi-compile, findings) |
| `K19c` | C | B-MULTI-COMPILE |
| `K19d` | P | consolidated policy suite (all live policies) |
| `K16d-K19d` | G | consolidated policy suite + G1 |
| `K20a` | R/H | manifest + K36a |
| `K20b` | C/P | B-GROWTH + consolidated policy suite (gate architecture/growth) + manifest |
| `K20c` | C | B-HEAP-MC-BASELINE |
| `K20d` | P | consolidated policy suite (all live policies) |
| `K21a` | R/H | manifest + K36a |
| `K22a` | R/H | manifest + K36a |
| `K23a` | R/H | manifest + K36a |
| `K21b` | P | consolidated policy suite (gate architecture/growth) + manifest |
| `K22b` | P | consolidated policy suite (gate architecture/growth) + manifest |
| `K23b` | P | consolidated policy suite (gate architecture/growth) + manifest |
| `K21c` | H | manifest (tiers/talma_k21 release evidence) |
| `K22c` | H | manifest (tiers/talma_k22 release evidence) |
| `K23c` | H | manifest (tiers/talma_k23 release evidence) |
| `K21c-K23c` | G | manifest + G1 |
| `K21d` | P | consolidated policy suite (all live policies) |
| `K22d` | P | consolidated policy suite (all live policies) |
| `K23d` | P | consolidated policy suite (all live policies) |
| `K20d-K23d` | G | consolidated policy suite + G1 |
| `K24a` | R/H | manifest + K36a |
| `K25a` | R/H | manifest + K36a |
| `K26a` | R/H | manifest + K36a |
| `K27a` | R/H | manifest + K36a |
| `K28a` | R/H | manifest + K36a |
| `K24b` | P/H | manifest + consolidated policy suite (current tier record/gate architecture) |
| `K25b` | P/H | manifest + consolidated policy suite (current tier record/gate architecture) |
| `K26b` | P/H | manifest + consolidated policy suite (current tier record/gate architecture) |
| `K27b` | P/H | manifest + consolidated policy suite (current tier record/gate architecture) |
| `K28b` | P/H | manifest + consolidated policy suite (current tier record/gate architecture) |
| `K30b` | P/H | manifest + consolidated policy suite (current tier record/gate architecture) |
| `K31b` | P/H | manifest + consolidated policy suite (current tier record/gate architecture) |
| `K32b` | P/H | manifest + consolidated policy suite (current tier record/gate architecture) |
| `K33b` | P/H | manifest + consolidated policy suite (current tier record/gate architecture) |
| `K34b` | P/H | manifest + consolidated policy suite (current tier record/gate architecture) |
| `K35b` | P/H | manifest + consolidated policy suite (current tier record/gate architecture) |
| `K24b-K34b` | G | consolidated policy suite + manifest + G1 |
| `K30a` | R/H | manifest + K36a |
| `K31a` | R/H | manifest + K36a |
| `K32a` | R/H | manifest + K36a |
| `K33a` | R/H | manifest + K36a |
| `K34a` | R/H | manifest + K36a |
| `K35a` | R/H | manifest + K36a |
| `K24c` | H | manifest (tiers/talma_k24 release evidence; scripts in tiers/talma_k35/test) |
| `K25c` | H | manifest (tiers/talma_k25 release evidence; scripts in tiers/talma_k35/test) |
| `K26c` | H | manifest (tiers/talma_k26 release evidence; scripts in tiers/talma_k35/test) |
| `K24c-K26c` | G | consolidated policy suite + manifest + G1 |
| `K27c` | H | manifest (tiers/talma_k27 release evidence; scripts in tiers/talma_k35/test) |
| `K28c` | H | manifest (tiers/talma_k28 release evidence; scripts in tiers/talma_k35/test) |
| `K30c` | H | manifest (tiers/talma_k30 release evidence; scripts in tiers/talma_k35/test) |
| `K31c` | H | manifest (tiers/talma_k31 release evidence; scripts in tiers/talma_k35/test) |
| `K32c` | H | manifest (tiers/talma_k32 release evidence; scripts in tiers/talma_k35/test) |
| `K33c` | H | manifest (tiers/talma_k33 release evidence; scripts in tiers/talma_k35/test) |
| `K34c` | H | manifest (tiers/talma_k34 release evidence; scripts in tiers/talma_k35/test) |
| `K35c` | H | manifest (tiers/talma_k35 release evidence; scripts in tiers/talma_k35/test) |
| `K27c-K35c` | G | consolidated policy suite + manifest + G1 |
| `K24d` | P/G | consolidated policy suite + gate architecture policy + G1 |
| `K25d` | P/G | consolidated policy suite + gate architecture policy + G1 |
| `K26d` | P/G | consolidated policy suite + gate architecture policy + G1 |
| `K27d` | P/G | consolidated policy suite + gate architecture policy + G1 |
| `K28d` | P/G | consolidated policy suite + gate architecture policy + G1 |
| `K24d-K28d` | G | consolidated policy suite + manifest + G1 |
| `K29a` | R/H | manifest + K36a |
| `K29b` | P | consolidated policy suite (gate architecture/growth) |
| `K29c` | G | G1 mechanism self-test + gate architecture policy + manifest |
| `K29d` | P | consolidated policy suite (all live policies) |
| `K30d` | P/G | consolidated policy suite + gate architecture policy + G1 |
| `K31d` | P/G | consolidated policy suite + gate architecture policy + G1 |
| `K32d` | P/G | consolidated policy suite + gate architecture policy + G1 |
| `K33d` | P/G | consolidated policy suite + gate architecture policy + G1 |
| `K34d` | P/G | consolidated policy suite + gate architecture policy + G1 |
| `K29d-K34d` | G | consolidated policy suite + G1 |
| `K35d` | P/G | consolidated policy suite + gate architecture policy + G1 |
