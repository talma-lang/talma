# Gate architecture

This record defines the active gate architecture for `talma_k54` and later
tiers. The active gate has three layers over one consolidated policy suite.

## Three layers

1. Current behavioral regression suite. The 269 legacy feature and arc step
   labels remain active with their assertions and fire-on-fault arms, because
   they exercise the current compiler, standard library, platform, collections,
   assembler, driver, and arc invariants. The behavioral assertions formerly
   carried by per-tier K arms are re-homed here under step labels `B-*`. The
   stored loader record tuple cell release is carried by `B-STORED-RECORDS`,
   which runs the capability-named runner
   `current/test/loader_stored_records_release.py` with its fault compilers and
   report fire-on-fault arms. The loader allocation record release is carried
   by `B-LOADER-ALLOC-RECORDS`, which runs the capability-named runner
   `current/test/loader_alloc_records_release.py` with its fault compilers and
   report fire-on-fault arms. The caller-owned `mlLoadProgram` return tuple
   release is carried by `B-LOADER-RETURN-TUPLE`, which runs the
   capability-named runner `current/test/loader_return_tuple_release.py` with
   its fault compilers and report fire-on-fault arms. The per-module `localAll`
   pair and list release is carried by `B-LOADER-LOCAL-PAIRS`, which runs the
   capability-named runner `current/test/loader_local_pairs_release.py` with
   its fault compilers and report fire-on-fault arms. The loader root and
   include-dir pair and list release is carried by `B-LOADER-ROOT-PAIRS`,
   which runs the capability-named runner
   `current/test/loader_root_pairs_release.py` with its fault compilers and
   report fire-on-fault arms. The loader context internal-list release is
   carried by `B-LOADER-CONTEXT-LISTS`, which runs the capability-named runner
   `current/test/loader_context_lists_release.py` with its fault compilers and
   report fire-on-fault arms. The L2 byte-induction fill peephole is carried by
   `B-BYTE-INDUCTION-FILL`, which runs the capability-named runner
   `current/test/byte_induction_fill.py` with its positive invariant, probe,
   parity, fault-compiler, Valgrind, and report fire-on-fault arms. The T-W3
   append-copy unroll peephole is carried by `B-DIGIT-APPEND-LOWERING`, which
   runs `current/test/t_w3_digit_append.py` with its positive invariant,
   before-failing parent evidence, edge-case probes, parity, output guard,
   fault compilers, Valgrind, and report fire-on-fault arms. The T-W3
   literal-match loop lowering is carried by `B-PARSE-LOWERING`, which runs
   `current/test/t_w3_parse_lowering.py` with its positive invariant,
   before-failing parent evidence, literal-match edge-case probes, parity,
   output guard, fault compilers, Valgrind, and report fire-on-fault arms. The
   T-W3 combined lowering is carried by `B-COMBINED-LOWERING`, which runs
   `current/test/t_w3_combined_lowering.py` with its positive digGo, appStr,
   and revRange invariants, before-failing parent evidence, semantic edge-case
   probes, fallback guards, three fault compilers, json_filter parity,
   Valgrind, and report fire-on-fault arms. The
   six loader capability runners are generated in two bounded parallel groups of
   three (`B-LOADER-PAR-1` and `B-LOADER-PAR-2`) with every step assertion
   unchanged. The `talma_k48` tier is a record-only tier that adds no new behavioral label
   and no compiler source or seed change; the `talma_k49` tier adds the single
   behavioral label `B-COMBINED-LOWERING` for the combined T-W3 lowering; the
   `talma_k50` tier is a record-only tier that adds no new behavioral label and
   no compiler source or seed change, and active behavioral labels remain as at
   k49 including `B-COMBINED-LOWERING`. The `talma_k51` tier is a record-only
   gate/policy tier that adds no new behavioral label, no ownership release
   rung, and no compiler source or seed change; its immediate-parent compiler
   benchmark policy records `current/COMPILER_BENCHMARK_PARENT.md` and
   `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` are enforced by
   `current/test/compiler_benchmark_policy.py` and the consolidated policy
   suite, and active behavioral labels remain as at k50 including all existing
   `B-*` labels. The suite work is fixed and does not depend on the number of
   retained tiers. The `talma_k52` tier is a record-only gate-cost tier that adds no new behavioral label, no ownership release rung, and no compiler source or seed change; it adds bounded background gate-cost groups (`B-LOADER-PAR-1`, `B-LOADER-PAR-2`, and `K52-BG-SECTIONS`) with record-only timing instrumentation, deterministic output ordering, identical assertions, child failure propagation, isolated scratch and cache paths, and no timing pass/fail threshold or CI timing assertion; active behavioral labels remain as at k51 including all existing `B-*` labels. The `talma_k53` tier is a record-only layout-policy tier that adds no new behavioral label, no ownership release rung, and no compiler source or seed change; it records the layout-sensitivity policy in `docs/PERFORMANCE_DISCIPLINE.md` and `current/test/layout_policy.py`, keeps the strict child-below-parent rule, the 10% non-free margin and scaling rule, and the k14 record checks unchanged, and keeps the k52 bounded background gate-cost groups (`B-LOADER-PAR-1`, `B-LOADER-PAR-2`, and `K52-BG-SECTIONS`) active; active behavioral labels remain as at k52 including all existing `B-*` labels. The `talma_k54` tier is a record-only STOP tier: the stopped L3 vectorized-fill tier adds no new behavioral label, no ownership release rung, and no compiler source or seed change; the strict child-below-parent rule, the 10% non-free margin, the 10% scaling margin, the k14 record checks, and the layout-sensitivity policy remain unchanged; no `talma_k54` performance tier landed and PR #59 remains parked draft; active behavioral labels remain as at k53 including all existing `B-*` labels. The suite work is fixed and does not depend on the number of retained tiers.
2. Current-tier certification. Step `K54a` certifies only `talma_k54`: rotation
   copy identity for `tiers/talma_k53/` (95 files, copy identity 95/95, 95
   pinned sha256 rows; 107 retained tiers), exact current file list (95 files,
   including `current/test/layout_policy.py`), all 19 compiler source files and seed
   byte-identical to `tiers/talma_k53/` with 0 changed compiler-source files
   (`9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`
   compiler source, `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`
   emit, `current/src/compiler.talma`, `current/lib/cmp/emit.talma`, unchanged
   `current/frozen.clif` 1535983 bytes sha256
   `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`),
   immediate-parent fixed point `clif_A == clif_B == clif_C == current/frozen.clif`
   from `tiers/talma_k53/frozen.clif`, and eight fire-on-fault arms for changed
   seed, changed source, extra or missing current files, changed mode, changed
   copy bytes, immediate-parent mismatch, and retired `K53a` rejection. `K53a`
   certified the prior `talma_k53` tier over 106 retained tiers and is now
   retired manifest-verified frozen evidence.
3. Frozen-history manifest audit. `current/test/frozen_history_audit.py`
   verifies `current/frozen_history_manifest.json` against `tiers/` by hashing
   all 107 retained tiers, including the 95 new `tiers/talma_k53/` files,
   checking every file size and mode, checking the 107-tier seed chain, checking
   `tier_count`, and checking recorded report tokens. The audit runs no compiler
   build and re-runs no historical release runner. Its `--self-test` arm checks
   mutated bytes, missing and additional files, wrong modes, wrong seed hashes,
   wrong tier counts, manifest drift, and recorded token drift.

The consolidated policy suite `current/test/gate_policy_suite.py` runs one
positive check and one fire-on-fault set per live policy invariant: docs,
findings, root, license, compiler benchmark, workload benchmark, CI policy,
changed-file classifier, closure, bottleneck, milestone, multi-compile,
instruction cost, buffer release, gate architecture, gate cost, historical
evidence, current tier record, the deterministic manifest generator, and the
frozen-history manifest audit. Active policy scripts are
`current/test/historical_evidence_policy.py`,
`current/test/gate_cost_policy.py`, and `current/test/layout_policy.py`; the
deterministic manifest generator is `current/test/build_frozen_history_manifest.py`.

## Retired-arm coverage policy

Every retired historical assertion has a one-to-one replacement named in the
ledger below. A historical certification assertion is preserved by a manifest
entry that fixes the file bytes, size, mode, seed hash, report tokens, and
fixed-record tokens; a behavioral assertion is preserved as an active `B-*`
test with its fault arms; a policy or document invariant is preserved in the
consolidated policy suite with a positive and fire-on-fault arm; and gate
mechanism checks are preserved by `B-GATE-MECH`, which runs the active
parallel replay, child failure propagation, and policy cache recovery arms. No
assertion is dropped and no threshold is weakened.

The `K53a` certification arm of the prior record-only `talma_k53` layout-sensitivity policy tier, which certified `talma_k53` over 106 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k53/` (95 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K52a` certification arm of the prior record-only `talma_k52` gate-cost tier, which certified `talma_k52` over 105 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k52/` (94 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K51a` certification arm of the prior record-only `talma_k51` gate/policy tier, which certified `talma_k51` over 104 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k51/` (94 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K50a` certification arm of the prior record-only `talma_k50` STOP record and root-cause analysis tier, which certified `talma_k50` over 103 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k50/` (92 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K49a` certification arm of the prior T-W3 combined lowering tier, which certified `talma_k49` over 102 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k49/` (92 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K48a` certification arm of the record-only `talma_k48` STOP record and latency-bound analysis tier, which certified `talma_k48` over 101 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k48/` (91 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K47a` certification arm of the prior T-W3 literal-match lowering tier, which certified `talma_k47` over 100 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k47/` (91 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K46a` certification arm of the prior T-W3 append-copy unroll peephole tier, which certified `talma_k46` over 99 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k46/` (90 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K45a` certification arm of the prior L4 STOP record and json_filter profiling tier, which certified `talma_k45` over 98 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k45/` (89 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K44a` certification arm of the prior L2 byte-induction fill peephole tier, which certified `talma_k44` over 97 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k44/` (89 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K42a` certification arm of the prior loader root and include-dir pair and list release tier, which certified `talma_k42` over 95 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k42/` (87 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K43a` certification arm of the prior loader context internal-list release tier, which certified `talma_k43` over 96 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k43/` (88 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K41a` certification arm of the prior per-module localAll pair and list release tier, which certified `talma_k41` over 94 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k41/` (86 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K39a` certification arm of the prior measurement and docs tier, which certified `talma_k39` over 92 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k39/` (84 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K40a` certification arm of the prior caller-owned mlLoadProgram return tuple release tier, which certified `talma_k40` over 93 retained tiers, is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k40/` (85 file rows plus seed-chain link) with its one-to-one replacement `K54a` and the consolidated policy suite. The `K38a` certification arm of the prior loader allocation record release tier, which
certified `talma_k38` over 91 retained tiers, is retired from the active path and preserved as
manifest-verified frozen evidence for `tiers/talma_k38/` (84 file rows plus
seed-chain link) with its one-to-one replacement `K54a` and the consolidated
policy suite. The `K37a` certification arm of the prior stored-loader-record tier, which
certified `talma_k37`, is retired from the active path and preserved as
manifest-verified frozen evidence for `tiers/talma_k37/` (83 file rows plus
seed-chain link) with its one-to-one replacement `K54a` and the consolidated
policy suite. The `K36a` certification arm of the prior gate architecture tier,
which certified `talma_k36` over 89 retained tiers, is retired from the active
path and preserved as manifest-verified frozen evidence for `tiers/talma_k36/`
(82 file rows plus seed-chain link) with its one-to-one replacement `K54a`
and the consolidated policy suite. Historical release policy assertions that validated a transient rendered
release report through `--validate-report` are retired historical evidence
under the approved rotation rule: their frozen runner and policy scripts are
hashed in the manifest under `tiers/talma_k35/test/` and their record contract
tokens are fixed in `fixed_records`; no historical report is regenerated or
re-executed in the active gate. The live semantic checks that do not depend on
historical reruns are active in `historical_evidence_policy.py` and
`gate_cost_policy.py`, and every fixed record byte/token is audited by the
manifest audit with fire-on-fault arms. The inventory classified 269 legacy labels as kept current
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
from `current/test/`. Fixed historical records are pinned under
`fixed_records` in the manifest; the generator rebuilds their sizes, hashes,
modes, and recorded evidence tokens deterministically.

## Growth invariant

Active gate work is bounded and does not grow with tier count. The active gate
contains one current-tier certification, the fixed behavioral regression suite,
one consolidated policy suite with one fire-on-fault set per invariant, and one
frozen-history manifest audit. A new tier adds one certification arm and one
manifest update, not a replay of every earlier tier. The `talma_k37` tier adds
the single behavioral label `B-STORED-RECORDS`, the `talma_k38` tier adds
the single behavioral label `B-LOADER-ALLOC-RECORDS`, and the `talma_k40` tier
adds the single behavioral label `B-LOADER-RETURN-TUPLE`, and the `talma_k41` tier
adds the single behavioral label `B-LOADER-LOCAL-PAIRS` for the per-module localAll pair and list release, and the `talma_k42` tier adds the single behavioral label `B-LOADER-ROOT-PAIRS` for the loader root and include-dir pair and list release, the `talma_k43` tier adds the single behavioral label `B-LOADER-CONTEXT-LISTS` for the loader context internal-list release, and the `talma_k44` tier adds the single behavioral label `B-BYTE-INDUCTION-FILL` for the L2 byte-induction fill peephole, with no per-tier
replay. The `talma_k39` tier is a measurement and docs tier that adds no new behavioral label and no ownership release rung; it records the fresh k31 workload rerun and the extended `dir_walk` N=21 values with no compiler source or seed change. The `talma_k45` tier is the L4 STOP record and json_filter profiling tier that adds no new behavioral label and no ownership release rung; it records the L4 STOP evidence and fresh `json_filter` baseline and profiling with no compiler source or seed change. The `talma_k46` tier adds the single behavioral label `B-DIGIT-APPEND-LOWERING` for the T-W3 append-copy unroll peephole, with no per-tier replay. The `talma_k47` tier adds the single behavioral label `B-PARSE-LOWERING` for the T-W3 literal-match loop lowering, with no per-tier replay. The `talma_k48` tier is a record-only STOP record and latency-bound analysis tier that adds no new behavioral label, no ownership release rung, and no compiler source or seed change, with no per-tier replay. The `talma_k49` tier adds the single behavioral label `B-COMBINED-LOWERING` for the combined T-W3 digit-conversion and append-copy lowering, with no per-tier replay. The `talma_k50` tier is a record-only STOP tier that adds no new behavioral label, no ownership release rung, and no compiler source or seed change, with no per-tier replay. The `talma_k51` tier is a record-only gate/policy tier for the immediate-parent compiler benchmark policy that adds no new behavioral label, no ownership release rung, and no compiler source or seed change, with no per-tier replay. The `talma_k52` tier is a record-only gate-cost tier that adds bounded background gate-cost groups (`B-LOADER-PAR-1`, `B-LOADER-PAR-2`, `K52-BG-SECTIONS`) and record-only timing instrumentation, with no new behavioral label, no ownership release rung, no compiler source or seed change, and no per-tier replay; active gate work stays bounded and independent of retained tier count. The `talma_k53` tier is a record-only layout-policy tier that adds the layout-sensitivity policy and `current/test/layout_policy.py` with no new behavioral label, no ownership release rung, no compiler source or seed change, and no per-tier replay; active gate work stays bounded and independent of retained tier count. The `talma_k54` tier is a record-only STOP tier for the stopped L3 vectorized-fill tier that adds no new behavioral label, no ownership release rung, no compiler source or seed change, and no per-tier replay; active gate work stays bounded and independent of retained tier count. The frozen-history
manifest verification cost is linear in retained bytes with a fixed algorithm
and performs no compiler build or release run. Active step labels must not
reintroduce retired `K1a`-`K53d` arms or historical release reruns; the gate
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
new frozen evidence is added at rotation, run `current/test/build_frozen_history_manifest.py --root . --write`, then verify `--check` reproduces the committed manifest byte-for-byte and run `--self-test` and the manifest audit self-test.

## Active labels

Active current-tier label: `K54a`. Active re-homed behavioral labels are listed
in the ledger replacement column as `B-*`, including `B-COMBINED-LOWERING`,
`B-PARSE-LOWERING`, `B-DIGIT-APPEND-LOWERING`, and `B-BYTE-INDUCTION-FILL`. Active policy and mechanism labels
are the consolidated suite, `B-GATE-MECH`, the layout policy checker, the manifest audit, and the
deterministic manifest generator check.

## Coverage ledger

Class codes: C current behavioral regression, H historical certification,
P policy or document validation, R retained-tier rotation or identity check,
G gate mechanism self-test. Mixed rows name both classes.

| retired label or group | class | replacement |
|---|---|---|
| `K1a` | R/H | manifest + K54a |
| `K1b` | P | consolidated policy suite (compiler benchmark, CI) |
| `K1c` | C | B-COMPETCH |
| `K1c (2)` | P | consolidated policy suite (change_policy) |
| `K1c (3)` | C | B-CHAMP |
| `K1d` | P | consolidated policy suite (docs) |
| `K1d (2)` | P | consolidated policy suite (closure) |
| `K1e` | P | consolidated policy suite (findings) |
| `K1b (2)` | P | consolidated policy suite (root) |
| `K1b (3)` | P | consolidated policy suite (closure) |
| `K1f` | R/P | manifest + consolidated policy suite (docs/root) + K41a |
| `K2a` | R/H | manifest + K54a |
| `K2b` | C | B-F027/F065 |
| `K2c` | C | B-F020 |
| `K2d` | C | B-F045 |
| `K2e` | P | consolidated policy suite (compiler benchmark) |
| `K2f` | P | consolidated policy suite (findings/docs/root) |
| `K3a` | R/H | manifest + K54a |
| `K3b` | C | B-F069 |
| `K3c` | C | B-F077 |
| `K3d` | C | B-F013/F061 |
| `K3e` | P | consolidated policy suite (compiler benchmark) |
| `K3f` | P | consolidated policy suite (findings/closure/docs/root) |
| `K4a` | R/H | manifest + K54a |
| `K4b` | P | consolidated policy suite (workload benchmark) |
| `K4c` | C | B-WORKLOAD-EQ |
| `K4d` | P | consolidated policy suite (findings/closure/docs/root) |
| `K5a` | R/H | manifest + K54a |
| `K5b` | P | consolidated policy suite (closure/benchmark) + manifest |
| `K5c` | C/P | B-F078 + consolidated policy suite (findings/docs/root) + manifest |
| `K6a` | R/H | manifest + K54a |
| `K6b` | P | consolidated policy suite (bottleneck/closure/findings) |
| `K6c` | C | B-F078-STAT/DIRWALK |
| `K6d` | P | consolidated policy suite (findings/docs/root/closure/bottleneck) |
| `K7a` | R/H | manifest + K54a |
| `K7b` | P | consolidated policy suite (milestone) |
| `K7c` | P/G | consolidated policy suite (milestone) + gate architecture policy |
| `K7d` | P | consolidated policy suite (findings/docs/root/milestone) |
| `K8a` | R/H | manifest + K54a |
| `K8b` | P | consolidated policy suite (compiler benchmark) |
| `K8c` | H | manifest (tiers/talma_k8) + B-K11..B-K16 probe parity |
| `K8d` | P | consolidated policy suite (docs/findings/root/benchmark) |
| `K9d` | P | consolidated policy suite (docs/findings/root/benchmark) |
| `K10d` | P | consolidated policy suite (docs/findings/root/benchmark/workload) |
| `K8d-K10d` | G | legacy X5c-D1c parallel group retained; replay/failure in B-GATE-MECH |
| `K9a` | R/H | manifest + K54a |
| `K9b` | P | consolidated policy suite (compiler benchmark) |
| `K9c` | C | B-K9-PROBE |
| `K10a` | R/H | manifest + K54a |
| `K10b` | C | B-K10-STRUCT |
| `K10c` | C | B-K10-PROBE |
| `K11a` | R/H | manifest + K54a |
| `K11b` | C/P | B-K11-STRUCT + consolidated policy suite (compiler benchmark) |
| `K11c` | C | B-K11-PROBE |
| `K11d` | P | consolidated policy suite (all live policies) |
| `K12d` | P | consolidated policy suite (all live policies) |
| `K13d` | P | consolidated policy suite (all live policies) |
| `K14d` | P | consolidated policy suite (all live policies) |
| `K11d-K14d` | G | consolidated policy suite + B-GATE-MECH replay/failure |
| `K12a` | R/H | manifest + K54a |
| `K12b` | C/P | B-K12-STRUCT + consolidated policy suite (compiler benchmark) |
| `K12c` | C | B-K12-PROBE |
| `K13a` | R/H | manifest + K54a |
| `K13b` | C | B-K13-STRUCT |
| `K13c` | C | B-K13-PROBE |
| `K14a` | R/H | manifest + K54a |
| `K14b` | C | B-K14-STRUCT |
| `K14c` | C | B-K14-PROBE |
| `K16a` | R/H | manifest + K54a |
| `K16b` | C | B-F079-STRUCT |
| `K16c` | C | B-K16-PARITY |
| `K16d` | P | consolidated policy suite (all live policies) |
| `K17a` | R/H | manifest + K54a |
| `K17b` | P | consolidated policy suite (instruction cost) |
| `K17c` | C | B-PERF-SKIP |
| `K17d` | P | consolidated policy suite (all live policies) |
| `K18a` | R/H | manifest + K54a |
| `K18b` | P | consolidated policy suite (buffer release) |
| `K18c` | C | B-HEAP-ATTR |
| `K18d` | P | consolidated policy suite (all live policies) |
| `K19a` | R/H | manifest + K54a |
| `K19b` | P | consolidated policy suite (multi-compile, findings) |
| `K19c` | C | B-MULTI-COMPILE |
| `K19d` | P | consolidated policy suite (all live policies) |
| `K16d-K19d` | G | consolidated policy suite + B-GATE-MECH |
| `K20a` | R/H | manifest + K54a |
| `K20b` | C/P | B-GROWTH + historical_evidence_policy (k20 record, allowlist, fixture/runner) + manifest fixed_records current/OWNERSHIP_RELEASE.md + manifest tiers/talma_k19,k20 + findings_policy |
| `K20c` | C | B-HEAP-MC-BASELINE |
| `K20d` | P | consolidated policy suite (all live policies) |
| `K21a` | R/H | manifest + K54a |
| `K22a` | R/H | manifest + K54a |
| `K23a` | R/H | manifest + K54a |
| `K21b` | P | historical_evidence_policy (record hygiene) + manifest fixed_records current/OWNERSHIP_RELEASE.md + manifest tiers/talma_k20,k21 (k21_release.py, k21_release_policy.py) + findings_policy |
| `K22b` | P | historical_evidence_policy (k22 guard shapes, runner tokens, triage record) + manifest fixed_records current/INVALID_READ_TRIAGE.md + manifest tiers/talma_k21,k22 and tiers/talma_k35/test/k22_valgrind_triage.py + findings_policy |
| `K23b` | P | historical_evidence_policy (k23 walker scan and live-heap tokens) + manifest fixed_records current/LIVE_HEAP_CLASSIFICATION.md + manifest tiers/talma_k22,k23 + findings_policy |
| `K21c` | H | manifest (tiers/talma_k21 release evidence) |
| `K22c` | H | manifest (tiers/talma_k22 release evidence) |
| `K23c` | H | manifest (tiers/talma_k23 release evidence) |
| `K21c-K23c` | G | manifest + B-GATE-MECH |
| `K21d` | P | consolidated policy suite (all live policies) |
| `K22d` | P | consolidated policy suite (all live policies) |
| `K23d` | P | consolidated policy suite (all live policies) |
| `K20d-K23d` | G | consolidated policy suite + B-GATE-MECH |
| `K24a` | R/H | manifest + K54a |
| `K25a` | R/H | manifest + K54a |
| `K26a` | R/H | manifest + K54a |
| `K27a` | R/H | manifest + K54a |
| `K28a` | R/H | manifest + K54a |
| `K24b` | P/H | historical_evidence_policy (record hygiene, candidate 3 markers) + gate_architecture_policy + manifest fixed_records current/OWNERSHIP_RELEASE.md,current/LIVE_HEAP_CLASSIFICATION.md,current/MULTI_COMPILE_BASELINE.md,current/COMPILER_BENCHMARK.md,current/GATE_COST.md + manifest tiers/talma_k23,talma_k24 (k24_release.py, k24_release_policy.py hashes; report validator retired historical evidence) + findings_policy |
| `K25b` | P/H | historical_evidence_policy (record hygiene, candidate 3 markers) + gate_architecture_policy + manifest fixed_records current/OWNERSHIP_RELEASE.md,current/LIVE_HEAP_CLASSIFICATION.md,current/MULTI_COMPILE_BASELINE.md,current/COMPILER_BENCHMARK.md,current/GATE_COST.md + manifest tiers/talma_k24,talma_k25 (k25_release.py, k25_release_policy.py hashes; report validator retired historical evidence) + findings_policy |
| `K26b` | P/H | historical_evidence_policy (record hygiene, candidate 3 markers) + gate_architecture_policy + manifest fixed_records current/OWNERSHIP_RELEASE.md,current/LIVE_HEAP_CLASSIFICATION.md,current/MULTI_COMPILE_BASELINE.md,current/COMPILER_BENCHMARK.md,current/GATE_COST.md + manifest tiers/talma_k25,talma_k26 (k26_release.py, k26_release_policy.py hashes; report validator retired historical evidence) + findings_policy |
| `K27b` | P/H | historical_evidence_policy (record hygiene, candidate 3 markers) + gate_architecture_policy + manifest fixed_records current/OWNERSHIP_RELEASE.md,current/LIVE_HEAP_CLASSIFICATION.md,current/MULTI_COMPILE_BASELINE.md,current/COMPILER_BENCHMARK.md,current/GATE_COST.md + manifest tiers/talma_k26,talma_k27 (k27_release.py, k27_release_policy.py hashes; report validator retired historical evidence) + findings_policy |
| `K28b` | P/H | historical_evidence_policy (record hygiene, candidate 3 markers) + gate_architecture_policy + manifest fixed_records current/OWNERSHIP_RELEASE.md,current/LIVE_HEAP_CLASSIFICATION.md,current/MULTI_COMPILE_BASELINE.md,current/COMPILER_BENCHMARK.md,current/GATE_COST.md + manifest tiers/talma_k27,talma_k28 (k28_release.py, k28_release_policy.py hashes; report validator retired historical evidence) + findings_policy |
| `K30b` | P/H | historical_evidence_policy (record hygiene, candidate 3 markers) + gate_architecture_policy + manifest fixed_records current/OWNERSHIP_RELEASE.md,current/LIVE_HEAP_CLASSIFICATION.md,current/MULTI_COMPILE_BASELINE.md,current/COMPILER_BENCHMARK.md,current/GATE_COST.md + manifest tiers/talma_k29,talma_k30 (k30_release.py, k30_release_policy.py hashes; report validator retired historical evidence) + findings_policy |
| `K31b` | P/H | historical_evidence_policy (record hygiene, candidate 3 markers) + gate_architecture_policy + manifest fixed_records current/OWNERSHIP_RELEASE.md,current/LIVE_HEAP_CLASSIFICATION.md,current/MULTI_COMPILE_BASELINE.md,current/COMPILER_BENCHMARK.md,current/GATE_COST.md + manifest tiers/talma_k30,talma_k31 (k31_release.py, k31_release_policy.py hashes; report validator retired historical evidence) + findings_policy |
| `K32b` | P/H | historical_evidence_policy (record hygiene, candidate 3 markers) + gate_architecture_policy + manifest fixed_records current/OWNERSHIP_RELEASE.md,current/LIVE_HEAP_CLASSIFICATION.md,current/MULTI_COMPILE_BASELINE.md,current/COMPILER_BENCHMARK.md,current/GATE_COST.md + manifest tiers/talma_k31,talma_k32 (k32_release.py, k32_release_policy.py hashes; report validator retired historical evidence) + findings_policy |
| `K33b` | P/H | historical_evidence_policy (record hygiene, candidate 3 markers) + gate_architecture_policy + manifest fixed_records current/OWNERSHIP_RELEASE.md,current/LIVE_HEAP_CLASSIFICATION.md,current/MULTI_COMPILE_BASELINE.md,current/COMPILER_BENCHMARK.md,current/GATE_COST.md + manifest tiers/talma_k32,talma_k33 (k33_release.py, k33_release_policy.py hashes; report validator retired historical evidence) + findings_policy |
| `K34b` | P/H | historical_evidence_policy (record hygiene, candidate 3 markers) + gate_architecture_policy + manifest fixed_records current/OWNERSHIP_RELEASE.md,current/LIVE_HEAP_CLASSIFICATION.md,current/MULTI_COMPILE_BASELINE.md,current/COMPILER_BENCHMARK.md,current/GATE_COST.md + manifest tiers/talma_k33,talma_k34 (k34_release.py, k34_release_policy.py hashes; report validator retired historical evidence) + findings_policy |
| `K35b` | P/H | historical_evidence_policy (record hygiene, candidate 3 markers) + gate_architecture_policy + manifest fixed_records current/OWNERSHIP_RELEASE.md,current/LIVE_HEAP_CLASSIFICATION.md,current/MULTI_COMPILE_BASELINE.md,current/COMPILER_BENCHMARK.md,current/GATE_COST.md + manifest tiers/talma_k34,talma_k35 (k35_release.py, k35_release_policy.py hashes; report validator retired historical evidence) + findings_policy |
| `K24b-K34b` | G | consolidated policy suite + manifest + B-GATE-MECH |
| `K30a` | R/H | manifest + K54a |
| `K31a` | R/H | manifest + K54a |
| `K32a` | R/H | manifest + K54a |
| `K33a` | R/H | manifest + K54a |
| `K34a` | R/H | manifest + K54a |
| `K35a` | R/H | manifest + K54a |
| `K36a` | R/H | manifest + K54a |
| `K37a` | R/H | manifest + K54a |
| `K38a` | R/H | manifest + K54a |
| `K39a` | R/H | manifest + K54a |
| `K40a` | R/H | manifest + K54a |
| `K42a` | R/H | manifest + K54a |
| `K43a` | R/H | manifest + K54a |
| `K44a` | R/H | manifest + K54a |
| `K45a` | R/H | manifest + K54a |
| `K46a` | R/H | manifest + K54a |
| `K47a` | R/H | manifest + K54a |
| `K48a` | R/H | manifest + K54a |
| `K49a` | R/H | manifest + K54a |
| `K50a` | R/H | manifest + K54a |
| `K52a` | R/H | manifest + K54a |
| `K53a` | R/H | manifest + K54a |
| `K51a` | R/H | manifest + K54a |
| `K41a` | R/H | manifest + K54a |
| `K24c` | H | manifest (tiers/talma_k24 release evidence; scripts in tiers/talma_k35/test) |
| `K25c` | H | manifest (tiers/talma_k25 release evidence; scripts in tiers/talma_k35/test) |
| `K26c` | H | manifest (tiers/talma_k26 release evidence; scripts in tiers/talma_k35/test) |
| `K24c-K26c` | G | consolidated policy suite + manifest + B-GATE-MECH |
| `K27c` | H | manifest (tiers/talma_k27 release evidence; scripts in tiers/talma_k35/test) |
| `K28c` | H | manifest (tiers/talma_k28 release evidence; scripts in tiers/talma_k35/test) |
| `K30c` | H | manifest (tiers/talma_k30 release evidence; scripts in tiers/talma_k35/test) |
| `K31c` | H | manifest (tiers/talma_k31 release evidence; scripts in tiers/talma_k35/test) |
| `K32c` | H | manifest (tiers/talma_k32 release evidence; scripts in tiers/talma_k35/test) |
| `K33c` | H | manifest (tiers/talma_k33 release evidence; scripts in tiers/talma_k35/test) |
| `K34c` | H | manifest (tiers/talma_k34 release evidence; scripts in tiers/talma_k35/test) |
| `K35c` | H | manifest (tiers/talma_k35 release evidence; scripts in tiers/talma_k35/test) |
| `K27c-K35c` | G | consolidated policy suite + manifest + B-GATE-MECH |
| `K24d` | P/G | consolidated policy suite + gate architecture policy + B-GATE-MECH |
| `K25d` | P/G | consolidated policy suite + gate architecture policy + B-GATE-MECH |
| `K26d` | P/G | consolidated policy suite + gate architecture policy + B-GATE-MECH |
| `K27d` | P/G | consolidated policy suite + gate architecture policy + B-GATE-MECH |
| `K28d` | P/G | consolidated policy suite + gate architecture policy + B-GATE-MECH |
| `K24d-K28d` | G | consolidated policy suite + manifest + B-GATE-MECH |
| `K29a` | R/H | manifest + K54a |
| `K29b` | P | gate_cost_policy (k29 record/arithmetic/CI and k36 record, positive and fire-on-fault) + manifest fixed_records current/GATE_COST.md + manifest tiers/talma_k28,k29 + findings_policy |
| `K29c` | G | B-GATE-MECH mechanism self-test (parallel replay, child failure, cache recovery) + gate_cost_policy + manifest fixed_records current/GATE_COST.md + manifest tiers/talma_k35/test/k29_gate_cost_policy.py (historical warm/cache probes preserved as historical evidence) |
| `K29d` | P | consolidated policy suite (all live policies) |
| `K30d` | P/G | consolidated policy suite + gate architecture policy + B-GATE-MECH |
| `K31d` | P/G | consolidated policy suite + gate architecture policy + B-GATE-MECH |
| `K32d` | P/G | consolidated policy suite + gate architecture policy + B-GATE-MECH |
| `K33d` | P/G | consolidated policy suite + gate architecture policy + B-GATE-MECH |
| `K34d` | P/G | consolidated policy suite + gate architecture policy + B-GATE-MECH |
| `K29d-K34d` | G | consolidated policy suite + B-GATE-MECH |
| `K35d` | P/G | consolidated policy suite + gate architecture policy + B-GATE-MECH |


## talma_k44 L2 byte-induction fill peephole gate architecture record

The `talma_k44` tier is the L2 byte-induction fill peephole tier. It adds the single behavioral label `B-BYTE-INDUCTION-FILL` and current-tier certification `K45a`, retires `K43a` from the active path with one-to-one replacement `K45a`, and preserves the three layers, the six `B-LOADER-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` with 97 retained tiers. No per-tier policy script is added, no historical replay is added, no timing pass/fail threshold is added, and no CI timing assertion is added.

## talma_k45 L4 STOP record and json_filter profiling tier gate architecture record

The `talma_k45` tier is the L4 STOP record and json_filter profiling tier. It rotates `talma_k44` into retained `tiers/talma_k44/` (89 files, copy identity 89/89, 89 pinned sha256 rows; the repository holds 98 retained tiers), keeps 89 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`), and `current/frozen.clif` (1408892 bytes, sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70`) are byte-identical to `tiers/talma_k44/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k44/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K45a`, retires `K44a` with one-to-one replacement `K45a`, and keeps the three-layer gate architecture, `(B-BYTE-INDUCTION-FILL)`, the six `B-LOADER-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k44/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k45`; the `matched json_filter baseline is recorded in k45 evidence` and the `k31 workload record preserved` values and conditions stay unchanged. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`.

The L4 STOP Phase 1 evidence on `dir_walk` with output `16384 40 802777` is: baseline `v0` parent k44 CLIF `65,593` B, `.text` `11,387` B, matched N=9 median `0.011655` s, pinned interleaved median `10.591` ms, N=21 median `0.011534` s; `vA word-8 loops` CLIF `68,869` B (`+3,276 B`), `.text` `11,747` B (`+360 B`), matched N=9 median `0.010857` s (`-6.85%`), pinned median `10.081` ms (`-4.8%`), N=21 `0.010926` s (`-5.27%`), exact parity, rejected for missing the 10% payoff and for CLIF and `.text` moving opposite the study estimate; `vB` word loops with NUL scans disabled CLIF `+5,894 B`, `.text` `+152 B`, `-6.7%`, rejected for broken NUL semantics and still below 10%; `vC` 32-byte unrolled copies CLIF `+6,369 B`, `.text` `+568 B`, instruction count `25,826,253` vs `vA` `25,824,358`, unpinned `0.010337` s, rejected for no instruction reduction and no gain; `vH` skip stat copy CLIF `+2,966 B`, `.text` `+288 B`, pinned `10.080` vs `10.591` ms (`-4.8%`), rejected for API overreach and out-of-bounds write; `vMax` maximal broken diagnostic CLIF `+2,658 B`, `.text` `-8 B`, pinned `9.840` vs `10.738` ms (`-8.36%`), rejected as the semantics-breaking upper bound that still misses 10%; `vG` no-libc-stat floor CLIF `+2,074 B`, `.text` `+144 B`, pinned `1.964` ms, cycles `4.47M` vs `vA` `7.16M` and parent `9.68M`, instrument floor only with parity failing by construction. The `2026-12-25` study attribution records that `dir_walk` retires `12.3x` C-O2 user instructions (`44.7M` vs `3.63M`), identical libc call counts, warm-cache stat floor about `7.7 ms`, and the study gap decomposition; the study estimated CLIF `-2 to -5 KB` and `.text` `-150 to -400 B`, which the tested candidates did not reproduce. Falsifier result: matched `-6.85%` and pinned `-4.8%`, with the broken `vMax` upper bound at `-8.36%`, `refute` the pre-stated 10% payoff claim for the `tested stdlib-only candidates`. Conclusion: the tested stdlib-only candidates do not meet the `10% threshold` under the `M6/M7/API constraints` and `no talma_k45 performance tier landed`; this is `not a proof` that no stdlib-only design could ever pass. `untested legal candidates` are `Stat representation/allocation removal` (expected cost: a compiler data-layout/constructor or API change touching all callers and M6/M7 shape checks), `compiler-side RC/drop/accessor work` (expected cost: a compiler-source change with fixed-point and seed rebuild and possible effects on F049/F070 and other workloads), a `new stdlib API` (expected cost: a public export/API change with M6/M7/export guard updates and caller updates), and `relaxing M6/M7 declarations` (expected cost: a policy and structural-guard change with revalidation of the stat/dir fault tests); these require a `separate charter` and decision.

Fresh matched k44-tree `json_filter` baseline: commands `bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload json_filter --out /tmp/k45_json_baseline.md` and `bash benchmarks/workloads/run.sh --check`; conditions host `hakim-linux`, AMD Ryzen 9 9950X3D, 32 cores, gcc 15.2.1, rustc 1.99.1, Python 3.14.11, seed `current/frozen.clif`, N=9 with one warm-up, `quiet host` at start (no process above 5% CPU), caps `32 GB vmem` run and `4 GB compile`, `60 s watchdog`, `output equality` checked with `cmp` before timing, empty-process floor `0.000798` s, peak RSS at 1600000 Talma `107296` KiB, C-O0 `107792` KiB, C-O2 `107556` KiB, Rust `108160` KiB. Largest size 1600000 medians: Talma `0.140644` s, C-O0 `0.243268` s, C-O2 `0.070222` s, Rust `0.050229` s, ratios T/C-O0 `0.58x`, T/C-O2 `2.00x`, T/Rust `2.80x`, output `145600 39028`; min and variance rows: Talma min `0.137152` var `2.902e-06`; C-O0 min `0.241427` var `1.984e-06`; C-O2 min `0.069819` var `9.927e-08`; Rust min `0.049507` var `1.023e-07`. Size 400000 medians: Talma `0.034968`, C-O0 `0.061321`, C-O2 `0.018250`, Rust `0.013184`, ratios `0.57x`, `1.92x`, `2.65x`, output `36400 16383`, mins `0.033932`, `0.060292`, `0.017804`, `0.012652`, variances `3.286e-07`, `2.157e-07`, `4.890e-08`, `1.283e-07`. Size 100000 medians: Talma `0.009274`, C-O0 `0.016015`, C-O2 `0.005059`, Rust `0.003915`, ratios `0.58x`, `1.83x`, `2.37x`, output `9100 8082`, mins `0.009036`, `0.015780`, `0.004954`, `0.003805`, variances `4.213e-08`, `1.815e-08`, `3.099e-08`, `1.971e-08`. Scaling step ratios `3.77x` and `4.02x`.

Profiling with `perf version 7.3.9` and `perf_event_paranoid=2`: `LC_ALL=C perf stat -e instructions:u,cycles:u -- <binary> 1600000` on `/tmp/k45_prof/json_talma`, `/tmp/k45_prof/json_c2`, and `/tmp/k45_prof/json_rs` (five runs each) had no skip and no scaling metadata. Median counts: Talma `instructions:u` `3,172,584,692` and `cycles:u` `742,556,370`; C-O2 `instructions:u` `2,090,897,343` and `cycles:u` `360,612,526`; Rust `instructions:u` `1,397,727,920` and `cycles:u` `251,576,501`; ratios Talma/C-O2 `1.52x` instructions and `2.06x` cycles, Talma/Rust `2.27x` instructions and `2.95x` cycles; user/sys medians Talma `0.136432`/`0.002003` s, C-O2 `0.065400`/`0.004279` s, Rust `0.045519`/`0.004035` s; `page-faults:u` `446`, `452`, `465`. `LC_ALL=C perf record -o /tmp/k45_prof/talma.perf.data -- /tmp/k45_prof/json_talma 1600000` captured `563 samples`, event count approx `752,742,585`, lost samples 0; `perf report --stdio --no-children` shares: `jExpect` `21.10%`, `jNumGo` `17.11%`, `digGo` `16.56%`, `appStr` `16.07%`, `appNum` `8.67%`, `jRec` `5.59%`, `revRange` `3.90%`, `jStrGo` `3.43%`, `genGo` `3.32%`, `jHex4` `3.07%`, `jArrayGo` `0.72%`, giving generation `48.52%` and parse/filter `51.02%`. A scratch phase clock copy `/tmp/k45_prof/json_filter_phase2.talma` is a scratch instrument whose totals are `not production timing`; output parity is exact `145600 39028`, production median `0.139842` s, scratch median `0.138417` s (`-1.02%`), and `instrumentation overhead` is `+3,325` instructions; phase medians over 11 runs: init `0.000240` ms, alloc `0.003080` ms, `generation` `69.658059` ms, `parse/filter` `68.607643` ms, `output` `0.016110` ms, dealloc `0.164919` ms, total inside main `137.908784` ms, process start/loader about `0.508` ms. The `heap interposer` `HEAPCOUNT` run reports Talma `2 malloc` and `2 free`, `204,800,128` malloc bytes, C-O2 malloc=2 free=1, Rust malloc=10 free=11 calloc=1 realloc=2; allocation/drop is about 0.12% and no RC samples appear, so `allocation/RC/drop` is small in the split; `libc` and `syscall` work is bounded by the measured user/sys split and the heap call counts. Instruments `cannot see`: user instruction counts exclude `kernel time`; sampling gives no `line-level` cost without symbols and inlines C-O2/Rust phases; the scratch clock adds clock reads and code-layout change; the heap interposer sees libc malloc/free only and cannot see compiler-generated `scalar/stack` work, RC imbalance, or `overreads`. Ranked `dominant` components are `generation` (about half; digit conversion and string append) and `parse/filter` (about half; literal match and number parse), while start/loader, allocation, drop, and output are small and `not separated` page-touch cost inside generation remains mixed with byte-loop work; a future `T-W3` charter should target those two dominant components, with candidates: digit conversion/append lowering in `T-W3` (expected cost compiler or stdlib helper work, modest CLIF/.text change; falsifier: below 10% json_filter median reduction or instruction-count gain with output mismatch); literal match and number parse optimization in `T-W3` (expected cost parser/codegen work, higher complexity; falsifier: below 10% json_filter median reduction, regression on another workload, or output mismatch); allocation/RC/drop removal is not a ranked T-W3 candidate because the measured share is about 0.12% and its upper bound is far below the dominant gap. `no T-W3 code change in k45`.

## talma_k46 T-W3 append-copy unroll peephole gate architecture record

The `talma_k46` tier is the T-W3 append-copy unroll peephole increment. It rotates `talma_k45` into retained `tiers/talma_k45/` (89 files, copy identity 89/89, 89 pinned sha256 rows; the repository holds 99 retained tiers), keeps 90 files in `current/`, changes 1 changed compiler-source file among 19 compiler source files (`current/lib/cmp/emit.talma`, sha256 `ee9a73efcfa1f7614064b87705b44081312e47ef3de7c955654e839c1486cd99` replacing parent `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`), leaves 18 unchanged compiler source files including `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), and regenerates `current/frozen.clif` to `1439400` bytes sha256 `67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35` from parent `1408892` bytes sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70`; the immediate-parent fixed point from `tiers/talma_k45/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/t_w3_digit_append.py` (emitting `K46 T-W3 DIGIT-APPEND OK`), adds the `B-DIGIT-APPEND-LOWERING` step, adds `K46a`, retires `K45a` one-to-one, and keeps the three-layer architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. Phase 1 tested candidate 1 constant-divisor strength reduction (rejected: no measurable gain; multiply-high/shift was already strength-reduced by Cranelift), candidate 2 shared quotient/remainder (rejected: already merged by Cranelift GVN) and selected candidate 3 append-copy unroll (8 byte lanes, no word-size read, no out-of-bounds read); the matched N=9 `json_filter` median moved from `0.140971` s parent to `0.124945` s child (`-11.37%`) with output parity `9100 8082`, `36400 16383`, `145600 39028` at 100000/400000/1600000 records; the interleaved prototype median moved from `0.139005` s to `0.123478` s (`-11.17%`), instructions:u from `3,172,584,692` to `2,943,784,665`, cycles:u from `742,960,209` to `656,172,619`; json_filter CLIF bytes `29,379` to `30,934` (`+1,555`), appStr `631` to `2,186`, host `.text` `6,087` to `6,287` (`+200`). Guards cover empty, one-byte, embedded-escape, long, non-NUL, `INT64_MIN`, and `INT64_MAX` probes; `T-W3` remains `not met` with thresholds unchanged (`1.77x` T/C-O2, `2.49x` T/Rust, median above 0.080 s). Other workload targets remain met (`T-W1`, `T-W2`, `T-W4`, `T-W5`); matched `literal_search`, `dir_walk`, `expr_interp`, and `sort_map` deltas are recorded. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child self-compile median `0.207853` s to `0.188251` s (`-9.43%`), peak RSS `126332` to `120452` KiB, malloc `2663086` to `2651623`, free `55` to `34517` (`self-compile free` exemption), live `2663031` to `2617106`, requested `95133680` to `95085944`, with no non-free metric above 10% and no scaling fixtures regression; the same-session k45 parent self-compile is `0.191173` s to `0.188135` s (`-1.59%`) with peak RSS `120216` to `120100` KiB. Valgrind `--leak-check=no` reports `0 errors from 0 contexts` and no leak cleanliness is claimed. `linux-glibc-x86_64` is assembled on this host; `linux-glibc-aarch64` is not assembled on this host and aarch64 execution is not measured on the x86_64 host; CLIF is target-independent. The falsifier is a matched `json_filter` median reduction below the 10% payoff, output mismatch, semantic edge-case failure, another workload target regression, self-compile strict child-below-parent failure, or fixed-point failure; none occurred. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena; no timing threshold; no CI timing assertion; no committed workload record rewrite in k46; matched parent/child json_filter rerun is recorded; k31 workload record preserved. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`.

The k42 control-spread assertion correction is recorded in k46. The before literal was `parent_control_spread_kib=420 child_control_spread_kib=324`; the tier history: k42 428/552, k43 156/584, k44 420/324, k45 420/324 uses the fixed parent `tiers/talma_k41/frozen.clif`. The same-tree rerun evidence: spread 384 and 164 KiB with identical deterministic series in `multi_compile.py`; implementer observed samples: 300/452, 272/368, 460, 148, 268. Exact equality on these two fields is not a deterministic invariant; this correction is independent of the T-W3 lowering candidate. The replacement assertion is numeric presence in gate and validator: `parent_control_spread_kib=[0-9]+ child_control_spread_kib=[0-9]+` in `current/check-step.sh`, and validator diagnostic `FIXED line missing or non-numeric parent_control_spread_kib` or `FIXED line missing or non-numeric child_control_spread_kib` in `current/test/loader_root_pairs_release.py`. New fault arms missing_control_spread and nonnumeric_control_spread are added; k42faults count 9 -> 11. The peak_rss_growth_above_control_spread and series_identical remain unchanged and are still executed. The FIXED deterministic fields, cycle counts, release deltas, heap/source/isolated tokens, all other K42 tokens and fault arms remain byte-identical except the two new fault arms and count updates; no other inherited assertion, pin, or fault arm was changed except the two new arms and their counts. Frozen `tiers/talma_k45/check-step.sh` and earlier tiers retain the literal as historical evidence and were not rewritten.

## talma_k47 T-W3 literal-match lowering

The `talma_k47` tier is the T-W3 literal-match lowering increment. It rotates `talma_k46` into retained `tiers/talma_k46/` (90 files, copy identity 90/90, 90 pinned sha256 rows; the repository holds 100 retained tiers), keeps 91 files in `current/`, changes 1 changed compiler-source file among 19 compiler source files (`current/lib/cmp/emit.talma`, sha256 `875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb` replacing parent `ee9a73efcfa1f7614064b87705b44081312e47ef3de7c955654e839c1486cd99`), leaves 18 unchanged compiler source files including `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), and regenerates `current/frozen.clif` to `1478585` bytes sha256 `a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46` from parent `1439400` bytes sha256 `67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35`; the immediate-parent fixed point from `tiers/talma_k46/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/t_w3_parse_lowering.py` (emitting `K47 T-W3 PARSE-LOWERING OK`), adds the `B-PARSE-LOWERING` step, adds `K47a`, retires `K46a` one-to-one, and keeps the three-layer architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The selected `literal-match loop lowering` recognizes the `jExpect`-shaped NUL-terminated literal-match loop and emits `8 sequential byte lanes` with each lane testing the literal byte for zero before the corresponding input load and before any later lane load, `no word-size read`, and `no read past the literal terminator`; the load order keeps `overlapping literal/input` behavior exact, and any shape outside the preconditions falls back to the existing T22 emission unchanged. Guards cover `empty`, `one-byte`, `seven`, `eight`, `nine`, `sixteen`, `long`, `NUL terminator`, `mismatch at each lane`, `overlapping literal/input`, and `high-bit bytes` probes.

Step 0 profile refresh on the merged k46 tree used `LC_ALL=C perf stat -e instructions:u,cycles:u -- /tmp/k47_prof/json_talma 1600000` five times and `LC_ALL=C perf record -o /tmp/k47_prof/talma.perf.data -- /tmp/k47_prof/json_talma 1600000`, with `perf version 7.3.9` and `perf_event_paranoid=2`. `488 samples` with `lost samples 0` gave `jExpect 23.09%`, `digGo 19.23%`, `jNumGo 15.68%`, `appStr 13.32%`, `jRec 7.84%`, `revRange 6.05%`, `appNum 5.06%`, `jStrGo 4.53%`, `genGo 2.95%`, `jHex4 2.04%`, and `jArrayGo 0.20%`, for `generation 46.61%` and `parse/filter 53.38%`; median instruction count was `2,943,784,662` and median cycle count was `657,411,682`. This profile is measurement evidence, not a production timing record; user instructions exclude kernel time, sampling has no line-level cost and inlines C peers, and the profile is x86_64 only.

| profile symbol | share |
|---|---:|
| jExpect | 23.09% |
| digGo | 19.23% |
| jNumGo | 15.68% |
| appStr | 13.32% |
| jRec | 7.84% |
| revRange | 6.05% |
| appNum | 5.06% |
| jStrGo | 4.53% |
| genGo | 2.95% |
| jHex4 | 2.04% |
| jArrayGo | 0.20% |
| generation total | 46.61% |
| parse/filter total | 53.38% |

The Step 0 profile refresh table is above.

The Phase 1 experiment table is:

| variant | mechanism | CLIF bytes | .text bytes | matched N=9 median | instructions:u and cycles:u | parity and guards | decision |
|---|---|---:|---:|---|---|---|---|
| parent k46 baseline | `tiers/talma_k46/frozen.clif` and pre-edit `current/` | `30,934` json_filter | `6,287` | `0.123934` s matched parent | `2,943,784,658` instructions, `656,693,281` cycles | output `9100 8082`, `36400 16383`, `145600 39028` exact | baseline |
| candidate 1 paired signed range-check lowering | exact `(isub x C1) ule (C2 - C1)` for `(iand (icmpGe x C1) (icmpLe x C2))`, signed constants in either operand order, `C1 <= C2` | `30,714` json_filter (`-220`) | `6,247` (`-40`) | `0.123876` s parent vs `0.125016` s variant (`+0.92%`) | `2,943,784,658` parent vs `2,836,020,884` variant instructions, `656,693,281` parent vs `662,776,876` variant cycles | exact output parity at all three sizes; wrap and boundary probes exact | rejected: `below 10%` payoff, median slightly above parent |
| candidate 2 literal-match loop lowering | 8-lane sequential byte unroll of the `jExpect`-shaped loop with literal zero test before input load and fallback unchanged | `33,228` json_filter (`+2,294`), jExpect `764` to `3,058` (`+2,294`) | `6,567` (`+280`) | `0.123836` s parent vs `0.105048` s variant (`-15.17%`) | `2,943,784,658` parent vs `2,759,784,624` variant instructions, `655,708,644` parent vs `547,536,074` variant cycles | exact output parity at all three sizes; empty/one-byte/seven/eight/nine/sixteen/long/mismatch/alias/high-bit probes exact; fallback unchanged | `selected` and landed |
| candidate 2 compiler-source lowering | conservative `k47mExpectLoopInfo` precondition matcher and `k47mEmitExpectLoop` emitter in `current/lib/cmp/emit.talma` with existing T22 fallback | `33,228` json_filter (`+2,294`) | `6,567` (`+280`) | `0.123934` s parent vs `0.104698` s child (`-15.52%`) | `2,943,784,662` parent vs `2,759,784,624` child instructions | exact output parity at 100000/400000/1600000 records; probes exact; fallback CLIF unchanged | `selected` and landed |


| matched run | parent k46 | child k47 | delta | note |
|---|---:|---:|---:|---|
| json_filter 1,600,000 Talma median | `0.123934` s | `0.104698` s | `-15.52%` | output byte-equal |
| json_filter 1,600,000 T/C-O2 | `1.78x` | `1.49x` | `-0.29x` | `T-W3` threshold `1.25x` |
| json_filter 1,600,000 T/Rust | `2.50x` | `2.10x` | `-0.40x` | `T-W3` threshold `1.50x` |
| json_filter CLIF bytes | `30,934` | `33,228` | `+2,294` | jExpect `764` to `3,058` |
| json_filter host .text bytes | `6,287` | `6,567` | `+280` | size command, host cc |

Matched N=9 `json_filter` runs at 1,600,000 records moved from `0.123934` s parent to `0.104698` s child (`-15.52%`) with byte-identical output `9100 8082`, `36400 16383`, and `145600 39028` at 100000/400000/1600000 records; ratios are `1.49x` T/C-O2 and `2.10x` T/Rust. `T-W3` remains `not met` with `thresholds unchanged`: median `0.104698` s is above `0.080` s, T/C-O2 is above `1.25x`, and T/Rust is above `1.50x`. The new runner emits `K47 T-W3 PARSE-LOWERING OK`, records before-failing parent evidence, checks the 8-lane positive invariant, covers the semantic edge probes above, runs the `json_filter` parity check at all three sizes, runs a `Valgrind` child `--leak-check=no` arm reporting `0 errors from 0 contexts` with `no leak cleanliness is claimed`, and fires fault compilers `disabled`, `wrong_exit`, and `wrong_stride`. The other workload matched runs into `/tmp` showed `literal_search` `0.136083` s to `0.136874` s (`+0.58%`, `T-W1` met), `dir_walk` `0.011603` s to `0.011378` s (`-1.94%`, `T-W2` met), `expr_interp` `0.088066` s to `0.087268` s (`-0.91%`, `T-W4` met), and `sort_map` `0.184741` s to `0.246127` s (`+33.20%`) with a rerun `0.194925` s to `0.226564` s (`+16.23%`) and identical compiled CLIF; direct interleaved timing of the two identical-code binaries gave medians `0.208793` s and `0.204825` s, so the sort_map difference is session noise and `T-W5` remains met. The four non-json_filter workloads compile to byte-identical CLIF parent and child. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child self-compile median `0.207305` s to `0.187963` s (`-9.33%`), peak RSS `130744` to `123964` KiB, malloc `2737170` to `2725402`, free `55` to `35088` under the `self-compile free` exemption, live `2737115` to `2690314`, requested bytes `97470960` to `97421840`, with `no non-free metric above 10%` and all scaling fixtures within the margin; maximum scaling fixture increase `+1.03%`; the same-session k46 parent comparison records `0.189011` s to `0.187436` s (`-0.83%`), peak RSS `123528` to `123704` KiB, identical allocation counts, and maximum scaling increase `+4.44%`. `linux-glibc-x86_64` is assembled on this host; `linux-glibc-aarch64` is not assembled on this host and `aarch64 execution is not measured on the x86_64 host`; CLIF is target-independent. Instrument limits: workload timing includes process start and cannot separate generation, parsing, and output phases; the profile user instruction count excludes kernel time and sampling has no line-level cost and inlines C peers; Valgrind uses `--leak-check=no` and cannot assert leak cleanliness.

The falsifier is a matched `json_filter` median reduction below the `10% payoff`, output mismatch, semantic edge-case failure, another workload target regression, compiler self-compile strict child-below-parent failure, or fixed-point failure; none occurred. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`; `no committed workload record rewrite in k47`; `matched parent/child json_filter rerun is recorded`; `k31 workload record preserved`. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`.

## talma_k48 STOP record and latency-bound analysis

The `talma_k48` tier is the record-only STOP record and latency-bound analysis tier. It rotates `talma_k47` into retained `tiers/talma_k47/` (91 files, copy identity 91/91, 91 pinned sha256 rows; the repository holds 101 retained tiers), keeps 91 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb`), and `current/frozen.clif` (1478585 bytes, sha256 `a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46`) are byte-identical to `tiers/talma_k47/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k47/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K48a`, retires `K47a` with one-to-one replacement `K48a`, and keeps the three-layer gate architecture, all inherited `B-*` steps including `B-PARSE-LOWERING` and `current/test/t_w3_parse_lowering.py`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k47/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k48`; the `k31 workload record preserved` values and conditions stay unchanged.

Step 0 accepted post-k47 profile refresh used `perf version 7.3.9`, `perf_event_paranoid=2`, x86_64, 32 logical CPUs; five `LC_ALL=C perf stat -e instructions:u,cycles:u -- /tmp/k48_prof/json_talma 1600000` runs had median `instructions:u` `2,759,784,624` (runs `2759784614, 2759784620, 2759784624, 2759784626, 2759784638`) and median `cycles:u` `548,819,557` (runs `548466507, 548676009, 548819557, 552208950, 556215627`); `LC_ALL=C perf record -o /tmp/k48_prof/talma.perf.data -- /tmp/k48_prof/json_talma 1600000` captured `422 samples`, event count approx `551,152,856`, `Total Lost Samples: 0`. Accepted per-symbol shares are:

| profile symbol | share |
|---|---:|
| digGo | 21.07% |
| appStr | 17.40% |
| jNumGo | 16.57% |
| jExpect | 12.46% |
| jRec | 9.54% |
| appNum | 7.44% |
| revRange | 6.74% |
| jStrGo | 3.18% |
| jHex4 | 2.69% |
| genGo | 2.36% |
| jArrayGo | 0.49% |
| unknown | 0.06% |
| generation total | 55.01% |
| parse/filter total | 44.93% |

Sampling-noise caveat: per-symbol shares vary run-to-run at `422 samples`. An independent rerun with the same `422 samples` produced `digGo` `20.32%`, `appStr` `14.77%`, `jNumGo` `16.70%`, `jExpect` `12.99%`, `jRec` `6.17%`, `appNum` `11.08%`, `revRange` `5.43%`, `jStrGo` `3.93%`, `jHex4` `4.91%`, `genGo` `3.69%`, and `generation` about `55.3%` / `parse/filter` about `44.7%`. The robust conclusion is the ~55/45 generation/parse split and dominance of `digGo`, `appStr`, `jNumGo`, and `jExpect`, not individual percentages to 0.01%.

Parent baseline command `bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload json_filter --out /tmp/k48_json_parent.md`; matched N=9 median `0.106065` s (min `0.105395`, var `8.392e-07`), T/C-O2 `1.48x`, T/Rust `2.06x`, byte-equal output `9100 8082`, `36400 16383`, `145600 39028` and byte-equal peers. The pre-stated 10% threshold corrected to `<= 0.0954585` s (`0.106065 * 0.9`); the rounded boundary `<= 0.095459` s differs by 0.5 µs and no decision changes.

| variant | mechanism | json_filter CLIF bytes | host `.text` bytes | matched N=9 median | instructions:u / cycles:u | parity and guards | decision |
|---|---|---:|---:|---|---|---|---|
| parent k47 baseline | `current/frozen.clif` and pre-edit `current/` | `33,228` | `6,567` | `0.106065` s | `2,759,784,624` / `548,819,557` | output `9100 8082`, `36400 16383`, `145600 39028`, byte-equal peers | baseline |
| candidate 1 `jNumGo` 8-lane unroll | `k48nNumParseLoopInfo` matcher and `k48nEmitNumParseLoop` emitter in scratch `emit.talma`; 8 sequential lanes, masked byte load per lane, 48..57 test before accumulate, per-lane finish path with `storeI64` to matched address, T22 fallback unchanged | `36,588` (`+3,360`); `jNumGo` `1,088` -> `4,448` | `7,695` (`+1,128`) | `0.107000` s (`+0.88%`) | `2,818,161,791` / `553,338,347` | exact parity at all three sizes; only `jNumGo` changed in CLIF; assembler accepted | rejected: median above parent; objdump shows five callee-saved register spills and duplicated per-exit accumulate sequences; instructions +2.12% |
| candidate 2 `digGo` 8-lane + pointer carry | `k48dDigitLoopInfo` matcher and `k48dEmitDigitLoop` emitter; 8 sequential lanes carrying `q = p+i`, `n==0` test before each store, same `srem`/`sdiv` by 10, `ireduce.i8`/`store.i8`, T22 fallback unchanged | `35,159` (`+1,931`); `digGo` `615` -> `2,546` | `7,063` (`+496`) | `0.101238` s (`-4.55%`) | `2,686,757,175` / `523,334,891` | exact parity at all three sizes; only `digGo` changed in CLIF; assembler accepted | rejected: below the 10% payoff |
| candidate 3 `appStr` 8->16 lane extension | extend k46 append-copy unroll in scratch `emit.talma` from 8 to 16 lanes; same zero-before-store and later-load order, no word-size read, no out-of-bounds read, T22 fallback unchanged | `35,129` (`+1,901`); `appStr` `2,122` -> `4,023` | `6,807` (`+240`) | `0.103923` s (`-2.02%`) | `2,745,384,618` / `541,101,587` | exact parity at all three sizes; only `appStr` changed in CLIF; assembler accepted | rejected: below the 10% payoff |

Each candidate was a scratch compiler under `/tmp/talma-k48/` compiled from modified `emit.talma` with the k47 compiler, assembled with the unmodified `assembler/target/release/talma_assembler`, and timed via `bash benchmarks/workloads/run.sh --seed <candidate_clif_A> --workload json_filter --out /tmp/k48_json_candN.md`; parity was checked via `cmp` before timing at all three sizes, the quiet-host check passed, and caps were `32 GB run / 4 GB compile / 60 s watchdog`. Per-candidate synthetic edge-probe suites were not run because no candidate passed the payoff gate. The prototype scratch trees were discarded and `no /tmp evidence remains`; `no PR or branch from the k48 attempt exists`. The discarded prototype CLIF/instruction claims are recorded as reported and verified by internal consistency and arithmetic; independent verification confirmed the baseline, profile split, corrected arithmetic, and internal consistency, but could not re-derive the discarded prototype CLIF/instruction claims because the scratch trees were discarded.

Instrument limits: single-host `time.perf_counter` process-lifecycle timings, one warm-up, N=9; perf excludes kernel time, has no line-level cost, inlines C peers, and is x86_64 only; the workload timing includes process start and cannot separate generation, parsing, and output phases; no leak-check or semantic-probe claim is made for the unlanded prototypes.

Falsifier result: all three tested candidates missed the 10% threshold; best was candidate 2 at `-4.55%` (`0.106065` -> `0.101238` s), so the pre-stated 10% payoff claim is `refute`d for the tested single-shape prototypes; a differently structured emission or a combined increment was not tested. Labeled latency-bound hypothesis: the surviving hot loops are latency-bound (`jNumGo` accumulator multiply chain, `digGo` divide-by-10 chain about `4-6 cycles per digit`) or close to the per-byte branch/store floor (`appStr` about `1.1 cycles per byte`); falsifier: a chartered exact implementation reaching `<= 0.0954585` s with byte parity and semantic probes passing. Conclusion: `no talma_k48 performance tier landed`; no compiler source, stdlib, seed, or benchmark source/runner/record change occurred; T-W3 remains `not met` at `0.104698` s with `thresholds unchanged`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`; `no committed workload record rewrite in k48`; `k31 workload record preserved`. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/FREEZE_READINESS.md`, `current/PROPOSAL.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k49 T-W3 combined lowering

The `talma_k49` tier is the T-W3 combined lowering tier. It rotates `talma_k48` into retained `tiers/talma_k48/` (91 files, copy identity 91/91, 91 pinned sha256 rows; the repository holds 102 retained tiers), keeps 92 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`, parent k48 sha256 `875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb`) adds `k49dDigitLoopInfo` and `k49dEmitDigitLoop` for the digGo 8 sequential lanes pointer-carry lowering, `k49rRevLoopInfo` and `k49rEmitRevLoop` for revRange 8-lane byte-swap loop unrolling, and extends the k46 append-copy unroll to 16 byte lanes; the other 18 unchanged compiler source files including `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) are byte-identical to `tiers/talma_k48/`. `current/frozen.clif` is 1535983 bytes sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641` from parent seed `tiers/talma_k48/frozen.clif` (1478585 bytes sha256 `a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46`); the immediate-parent fixed point holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/t_w3_combined_lowering.py` emitting `K49 T-W3 COMBINED-LOWERING OK`, adds `B-COMBINED-LOWERING`, adds `K49a`, retires `K48a` one-to-one with replacement `K49a` (and preserves `K47a` ledger), keeps the three-layer gate architecture, all inherited `B-*` steps including `B-PARSE-LOWERING` and `B-DIGIT-APPEND-LOWERING`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active.

Phase 1 selected the combined T-W3 digit-conversion and append-copy lowering at the 6% threshold: json_filter CLIF bytes moved from 33,228 to 38,712 (delta 5,484; digGo 678 to 2,571, appStr 2,186 to 4,087, revRange 821 to 2,511), and host .text bytes moved from 6,567 to 7,575 (delta 1,008). Candidate 1 combined digGo plus appStr moved matched N=9 json_filter from 0.104724 s parent to 0.099709 s variant (-4.79%), instructions:u 2,759,784,620 to 2,672,357,180, cycles:u 551,562,190 to 522,717,259; candidate 2 added revRange and moved 0.104131 s parent to 0.095428 s variant (-8.36%), cycles median 498,421,988; the landed matched parent/child run moved 0.105498 s parent to 0.095273 s child (-9.69%) with the 6% payoff boundary <= 0.09916812 s, parity exact 9100 8082, 36400 16383, and 145600 39028 at 100000/400000/1600000 records. `T-W3` remains `not met` with `thresholds unchanged`: 0.095273 s is above 0.080 s, T/C-O2 is 1.36x, and T/Rust is 1.92x. Other matched workloads were literal_search 0.138943 s to 0.135792 s, dir_walk 0.011423 s to 0.011356 s, expr_interp 0.087922 s to 0.087720 s, and sort_map 0.193686 s to 0.183559 s, all with byte-equal output and changed compiled CLIF from the digGo lowering.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child self-compile 0.217934 s to 0.197631 s (-9.32%), peak RSS 127872 KiB, no non-free metric above 10%, and scaling fixtures within the margin; the same-session k48 parent comparison records 0.198452 s to 0.198313 s (-0.07%). The runner covers positive digGo, appStr, and revRange invariants, k48 parent before-failing evidence, semantic edge probes, fallback guards, three fault compilers, json_filter parity, and a Valgrind `--leak-check=no` arm reporting `0 errors from 0 contexts` with `no leak cleanliness is claimed`; emitted CLIF is target-independent for `linux-glibc-x86_64` and `linux-glibc-aarch64`, and `aarch64 execution is not measured on the x86_64 host`. Instrument limits: single-host process-lifecycle timing and size command; perf excludes kernel time and has no line-level cost; Valgrind cannot assert leak cleanliness; the falsifier is a matched reduction below 6%, output mismatch, semantic failure, another workload target regression, compiler self-compile failure, or fixed-point failure. `OUTCOME T-C3=not met`; `T-C3 is not met`; `no target is marked met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena; no timing threshold; no CI timing assertion; `no committed workload record rewrite in k49`; `matched parent/child json_filter rerun is recorded`; `k31 workload record preserved`. Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k50 STOP record and root-cause analysis

The `talma_k50` tier is the record-only STOP record tier. It rotates `talma_k49` into retained `tiers/talma_k49/` (92 files, copy identity 92/92, 92 pinned sha256 rows; the repository holds 103 retained tiers), keeps 92 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k49/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k49/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K50a`, retires `K49a` with one-to-one replacement `K50a`, and keeps the three-layer gate architecture, all inherited `B-*` steps including `B-COMBINED-LOWERING`, `B-PARSE-LOWERING`, and `B-DIGIT-APPEND-LOWERING`, `current/test/t_w3_combined_lowering.py`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k49/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k50`; the `k31 workload record preserved` values and conditions stay unchanged; `no matched parent/child json_filter rerun is recorded in k50`.

Root-cause experiment and STOP record. The rejected k50 implementation from unlanded PR #54 measured matched `json_filter` at 1,600,000 records from k49 parent `0.096175` s to candidate 3 `0.083319` s (`-13.37%`), with byte-equal output `9100 8082`, `36400 16383`, and `145600 39028`; candidate 1 `jNumGo` strength reduction measured `-0.61%` and candidate 2 with the 16-lane `jExpect` measured `-1.05%`; candidate 3 changed json_filter CLIF bytes from `38,712` to `53,486` and host `.text` bytes from `7,575` to `8,879`; matched other workloads were `literal_search` `0.135628` s to `0.134083` s, `dir_walk` `0.011482` s to `0.011441` s, `expr_interp` `0.088207` s to `0.088206` s, and `sort_map` `0.189516` s to `0.186513` s, all byte-equal with identical compiled CLIF and targets met. `T-W3` remains `not met` with `thresholds unchanged`: `0.083319` s is above `0.080` s, T/Rust is `1.68x` above `1.50x`, and T/C-O2 is `1.18x` below `1.25x`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met. The unlanded PR #54 `current/COMPILER_BENCHMARK.md` recorded parent k14 to child self-compile `0.232293` s to `0.209050` s (`-10.01%`), peak RSS `140180` to `133180` KiB, `no non-free metric above 10%`, and `scaling fixtures` within the margin; that cumulative k14 comparison does not discharge the charter's immediate-parent strict requirement. Same-session k49 strict child-below-parent checks failed: three benchmark-protocol runs measured `0.208568` s to `0.208361` s (`-0.10%`), `0.207700` s to `0.208862` s (`+0.56%`), and `0.208040` s to `0.210328` s (`+1.10%`); an interleaved 21-pair direct check measured `0.236475` s to `0.237635` s (`+0.49%`). The performance tier is not accepted or merged while this strict check fails, and `no talma_k50 performance tier landed`.

| variant | seed bytes | delta vs k49 | host `.text` bytes | `.text` delta vs k49 | benchmark protocol parent -> child median | interleaved 3-round deltas | overall interleaved |
|---|---:|---:|---:|---:|---|---|---|
| parent k49 | `1,535,983` | `0` | `323,551` | `0` | baseline | baseline | baseline |
| candidate 1 `jNumGo` only | `1,567,553` | `+31,570` | `332,055` | `+8,504` | `0.204296 -> 0.202712` s (`-0.78%`) | `-0.002%`, `-0.652%`, `-1.099%` | `-0.504%` |
| candidate 2 + 16-lane `jExpect` | `1,567,559` | `+31,576` (`+6` vs candidate 1) | `332,055` | `+8,504` (`+0` vs candidate 1) | `0.201480 -> 0.203102` s (`+0.81%`) | `-0.344%`, `+0.539%`, `-0.621%` | `-0.120%` |
| candidate 3 all three (`jRec`) | `1,599,409` | `+63,426` (`+31,850` vs candidate 2) | `338,983` | `+15,432` (`+6,928` vs candidate 2) | `0.206546 -> 0.208474` s (`+0.93%`) | `+1.676%`, `+1.247%`, `+0.752%` | `+1.146%` |
| compact emit-time `jRec` control | `1,582,591` | `+46,608` (`+15,032` vs candidate 2) | `335,247` | `+11,696` (`+3,192` vs candidate 2) | `0.206850 -> 0.207563` s (`+0.34%`) | `+0.729%`, `+0.716%`, `+0.047%` | `+0.348%` |

The k49 parent compiling each candidate source emits byte-identical compiler-source CLIF to that candidate seed (`cmp` exit 0; seed growth is helper source, not applied rewrites; growth splits `jNumGo +31,570`, `jExpect +6`, `jRec +31,850`). The `jRec` specialization layer adds `31,850` seed bytes and `6,928` host `.text` bytes and produces the `+0.93%` benchmark and `+1.146%` interleaved slowdown; the 16-lane `jExpect` layer adds 6 bytes and 0 `.text` bytes and is near parent at `-0.120%` interleaved; removing `jRec` drops the `json_filter` payoff to about 1%, below 6%; the compact `jRec` control still measures `+0.348%` interleaved because compiler-source codegen stays identical to k49 while the binary carries added helper code. No bounded precondition or emission change keeps the payoff at or above 6% while passing strict child-below-parent. Scope and uncertainty: a differently structured `jRec` implementation or another non-`jRec` combination reaching at least 6% is untested. Conclusion: `no talma_k50 performance tier landed`; compiler source, stdlib, seed, and benchmark corpus are unchanged from k49; `T-W3` remains `not met` with `thresholds unchanged`; `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; objective 2 paused at `talma_k43`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`; `no committed workload record rewrite in k50`; `k31 workload record preserved`.

Human immediate-parent concern and retrospective audit. Committed records k16 through k43 carry only the k14 comparison. Report-only same-session immediate-parent evidence records k44 `+0.40%` versus k43 with a retrospective 21-pair mixed result of `-0.09%` median delta, `+1.24%` mean pair, and `+0.54%` median pair (noise-level, unproven); k45 and k48 are record-only tiers that derive 0 by copy identity; k46 report `-1.59%` with retrospective median `-0.64%` and mean `-0.95%` negative; k47 report `-0.83%` with retrospective median `+0.89%` and mean `+1.55%` (sign flip; historical single-session result within noise and not robust); k49 report `-0.07%` with retrospective median `-0.54%` and mean `-0.28%` negative; k50 fails the strict check. Retrospective measurement limits: current host and session, both compilers compiling the child source and library, 21 alternating pairs, one warm-up, and no quiet-host gating or layout control. The durable immediate-parent policy strengthening and the full audit record are a separate bounded gate and policy charter to be chartered immediately after this k50 STOP record tier and before any further compiler-changing performance tier. Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k51 immediate-parent compiler benchmark policy

The `talma_k51` tier is a record-only gate/policy tier: an immediate-parent compiler benchmark policy tier that rotates `talma_k50` into retained `tiers/talma_k50/` (92 files, copy identity 92/92, 92 pinned sha256 rows; 104 retained tiers), keeps 94 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k50/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no live timing run, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k50/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k50/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` in copy-identity mode, adds current-tier certification `K51a`, retires `K50a` with one-to-one replacement `K51a`, and keeps the three-layer gate architecture, all inherited `B-*` steps including `B-COMBINED-LOWERING`, `B-PARSE-LOWERING`, and `B-DIGIT-APPEND-LOWERING`, `current/test/t_w3_combined_lowering.py`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged.

The copy-identity mode records `immediate_parent_tier=talma_k50`, `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, and `current/test/compiler_benchmark_policy.py` verifies the actual byte identity of the 19 compiler sources and `current/frozen.clif` against `tiers/talma_k50/` plus the byte identity of the k14 record. The numeric mode for future compiler-changing tiers requires `current/COMPILER_BENCHMARK_PARENT.md` generated by the unmodified runner `benchmarks/compiler/run.sh --parent-seed tiers/<immediate-parent>/frozen.clif --out current/COMPILER_BENCHMARK_PARENT.md --lib current/lib` and the evidence record in `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` with at least three independent same-session runs, at least 21 alternating interleaved pairs, and a variance/layout note naming seed size delta, compiler `.text` size delta, layout sensitivity, and instrument limits; the policy enforces strict child median below parent, non-free metrics at or below 10%, scaling rows at or below 10%, and rejects a sub-noise or positive result with no waiver. The policy is static with no live timing in CI, no timing threshold, and no CI timing assertion.

The historical audit of k44-k49 and k50 records that committed records k16 through k43 carry only the k14 comparison. Report-only same-session immediate-parent evidence records k44 +0.40% versus k43 with retrospective -0.09% median delta, +1.24% mean pair, and +0.54% median pair (noise-level, unproven); k45 and k48 record-only derived 0 by copy identity; k46 report -1.59% with retrospective -0.64% median and -0.95% mean; k47 report -0.83% with retrospective +0.89% median and +1.55% mean pair (sign flip, within noise, not robust); k49 report -0.07% with retrospective -0.54% median and -0.28% mean; k50 failed strict. Retrospective measurement limits are current host/session, both compilers compiling the child source/lib, 21 alternating pairs, one warm-up, and no quiet-host gating or layout control. This policy tier's own immediate-parent delta is derived 0 by copy identity, and the rule applies to all future compiler-changing tiers. The historical audit is recorded without rewriting historical tiers or claiming a tradeoff.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k52 gate-cost reduction

The `talma_k52` tier is a record-only gate-cost tier that rotates `talma_k51` into retained `tiers/talma_k51/` (94 files, copy identity 94/94, 94 pinned sha256 rows; 105 retained tiers), keeps 94 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k51/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k51/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k51/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds current-tier certification `K52a`, retires `K51a` with one-to-one replacement `K52a`, and keeps the three-layer gate architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active.

The gate-cost reduction adds bounded background gate-cost groups inside `current/check-step.sh`: the existing loader parallel groups `B-LOADER-PAR-1` and `B-LOADER-PAR-2` run in an isolated background pipeline, and the independent policy suite and lowering runners run in the bounded `K52-BG-SECTIONS` group, replayed at their original gate positions with deterministic output ordering, identical assertions, child failure propagation, and isolated scratch and cache paths. the record-only timing instrumentation is env-gated by `TALMA_GATE_TIMING_DIR` and writes timestamps only to scratch, with no default output change; no CI workflow, job, command, runner, or timeout changed. The `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` records use copy-identity mode for `immediate_parent_tier=talma_k51`, with `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, enforced by `current/test/compiler_benchmark_policy.py`; numeric mode is required for future compiler-changing tiers; the policy is static with no live timing in CI, no timing threshold, and no CI timing assertion.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

The `talma_k52` gate-cost measurement records bounded background gate-cost groups (`B-LOADER-PAR-1`, `B-LOADER-PAR-2`, `K52-BG-SECTIONS`) with deterministic output ordering, identical assertions, child failure propagation, and isolated scratch and cache paths; fire-on-fault arms cover `B-GATE-MECH` background replay, child failure, and isolated cache recovery plus `gate_policy_suite` and `gate_architecture_policy` arms. Same-session local full-gate `/usr/bin/time -v` moved from `380.18` s wall (`627.43` user, `51.36` sys) to `273.54` s wall (`664.76` user, `55.41` sys), a `28.05%` wall reduction; the largest profile gains were the policy suite `58.51` s step moving to a `67.27` s hidden background job and the loader group wait `47.11` s moving to hidden background group walls `23.03` s and `27.30` s, with the four lowering runner steps reduced from `2.41-2.83` s to `0.24-0.37` s validation. No timing pass/fail threshold or CI timing assertion is added. CI evidence from run `52159888336` on head `22bfdef6fd8ef1d6b98a05b3f4084294730d99e7` records `check` `739` s and `tier_gate` `499` s against merge baseline run `52152949918` head `32554f3a583dfdc3601ac460fadb4d40056a73ef` `check` `985` s and `tier_gate` `702` s, so `check` is `246` s (`24.97%`) lower and `221` s below the `960` s ceiling with unchanged CI jobs/commands/runners/timeouts.

## talma_k53 layout-sensitivity policy tier

The `talma_k53` tier is a record-only layout-policy tier that rotates `talma_k52` into retained `tiers/talma_k52/` (94 files, copy identity 94/94, 94 pinned sha256 rows; 106 retained tiers), keeps 95 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k52/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k52/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k52/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds current-tier certification `K53a`, retires `K52a` with one-to-one replacement `K53a`, and keeps the three-layer gate architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active.

The `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` records use copy-identity mode for `immediate_parent_tier=talma_k52`, with `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, enforced by `current/test/compiler_benchmark_policy.py`; numeric mode is required for future compiler-changing tiers with the same strict child-below-parent rule.

The tier adds the layout-sensitivity policy in `docs/PERFORMANCE_DISCIPLINE.md` and the static checker `current/test/layout_policy.py` (emitting `LAYOUT POLICY OK`), selected the layout padding-function insertion mechanism, and records the measured Phase 1 layout evidence. The numeric immediate-parent evidence requires `layout_method=`, `layout_address_shift_bytes=`, `layout_variants=`, `layout_output_equality=`, `layout_instructions_note=`, `layout_wall_spread_percent=`, `layout_cycles_spread_percent=`, `layout_seed_delta_bytes=`, `layout_text_delta_bytes=`, and `layout_instrument_limits=`. The strict child-below-parent rule, the 10% non-free margin, the 10% scaling margin, and the k14 record checks remain unchanged. The layout measurement is report-only evidence outside CI with no live timing in CI, no timing threshold, and no CI timing assertion.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/layout_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k54 record-only STOP tier

The `talma_k54` tier is a record-only STOP tier: the stopped L3 vectorized-fill tier is not accepted and no talma_k54 performance tier landed. It rotates `talma_k53` into retained `tiers/talma_k53/` (95 files, copy identity 95/95, 95 pinned sha256 rows; 107 retained tiers), keeps 95 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k53/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k53/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k53/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds current-tier certification `K54a`, retires `K53a` with one-to-one replacement `K54a`, and keeps the three-layer gate architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active. The parked PR #59 (`talma_k54-l3-vector-fill`, head `9f59449c600264a6955093aa78fac698fe623d86`) remains parked draft, unmerged, and is not used; no code from PR #59 is merged, cherry-picked, rebased, or copied.

The `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` records use copy-identity mode for `immediate_parent_tier=talma_k53`, with `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, enforced by `current/test/compiler_benchmark_policy.py`; numeric mode is required for future compiler-changing tiers with the same strict child-below-parent rule and layout-field validation. The strict child-below-parent rule, the 10% non-free margin, the 10% scaling margin, the k14 record checks, and the layout-sensitivity policy in `docs/PERFORMANCE_DISCIPLINE.md` and `current/test/layout_policy.py` remain unchanged, with no live timing in CI. The tier records eight fire-on-fault arms including retired `K53a` rejection labelled `retired_k53a`.

The stopped `talma_k54` L3 vectorized-fill performance candidate was parked as PR #59; the L3 vectorized-fill performance candidate is not accepted under the active immediate-parent and layout-sensitivity policies. The Phase 1 candidate table is:

| candidate | shape | literal_search CLIF / fillGo / .text | compiler .text / seed | fill-only median | matched literal_search 256M N=9 median | parity and probes | targets | Valgrind | outcome |
|---|---|---:|---:|---:|---:|---|---|---|---|---|
| 1 | 16-byte single vector store + scalar tail | 24,794 -> 25,317 (+523) / 706 -> 1,229 (+523) / 4,775 -> 4,871 (+96) | compiler `.text` and new seed not recorded; scratch binary only; seed delta not recorded | 0.057190 -> 0.013753 s (-75.95%) | 0.139529 -> 0.132082 s (-5.34%; ratio 0.9465x); interleaved -6.46% | matched 256M output byte-equal to parent (`cmp` exit 0); full edge/canary/fallback suite not run after payoff rejection | x86_64 scratch assembly recorded; no arm64 claim | not run | rejected: below 10% payoff, layout-sensitive |
| 2 | 32-byte loop, two `store.i8x16` stores, two `vconst.i8x16`, `splat.i8x16` low-byte broadcast, wrapping `iadd.i8x16`, signed `(n-i) >= 32` guard, exact scalar tail | 24,794 -> 25,451 (+657) / 706 -> 1,363 (+657) / 4,775 -> 4,903 (+128) | 325,102 -> 331,038 (+5,936) / seed 1,535,983 -> 1,560,078 (+24,095) | 0.056455 -> 0.011312 s (-79.96%) | 0.140605 -> 0.099504 s (-29.23%; ratio 0.7077x); T/C-O2 1.06x; T/Rust 0.48x | byte-equal output at 16,000,000, 64,000,000 and 256,000,000 bytes; 13 edge cases with canary, unaligned, nonzero index, negative and constant probes passed; fallback `fillOther`/`fullGo` unchanged | x86_64 native and explicit targets accepted; aarch64 assembled in Phase 1 with a scratch arm64-enabled assembler; in-repo x86_64 host contract rejects aarch64 execution with named `host-match-rejected`; no aarch64 execution or performance claim | local five arms `self`/`fixed`/`stdin`/`k9`/`k11` 0 errors from 0 contexts with `--leak-check=no` and `leak_cleanliness=not_asserted`; CI hosts have no Valgrind and exercised named skips | selected and landed on PR branch; acceptance criterion not met under layout rule |

Candidate 2 limitation to record: the fill-only reduction proves the lowering changes executed work, but the charter acceptance criterion applies to the `literal_search` total-wall payoff. The raw -29.23% payoff and the controlled -24.00% comparison do not satisfy the pre-stated layout rule.

Complete observed same-session self-compile trials, all observed same-host N=9 baseline/child self-compile medians from the scratch session, including trials 3 and 6 as positive/failed rows:

| trial | artifact | parent median s | child median s | delta s | relative | row status |
|---:|---|---:|---:|---:|---:|---|
| 1 | initial `COMPILER_BENCHMARK_PARENT.md` | 0.238658 | 0.227361 | -0.011297 | -4.73% | observed, not in passing rows |
| 2 | `cb_run1.md` | 0.205627 | 0.204470 | -0.001157 | -0.56% | observed, not in passing rows |
| 3 | `cb_run2.md` (positive, disclosed) | 0.205012 | 0.206247 | +0.001235 | +0.60% | positive/failed row |
| 4 | `cb_run3.md` | 0.205863 | 0.205815 | -0.000048 | -0.02% | observed, not in passing rows |
| 5 | `cb_new1.md` | 0.206241 | 0.206187 | -0.000054 | -0.03% | observed, not in passing rows |
| 6 | `cb_new2.md` (positive, disclosed) | 0.206502 | 0.209211 | +0.002709 | +1.31% | positive/failed row |
| 7 | `cb_new3.md` | 0.206610 | 0.204416 | -0.002194 | -1.06% | observed, not in passing rows |
| 8 | `cb_new4.md` (recorded row 1) | 0.208520 | 0.207181 | -0.001339 | -0.64% | recorded passing row |
| 9 | `cb_new5.md` (recorded row 2) | 0.206927 | 0.205303 | -0.001624 | -0.78% | recorded passing row |
| 10 | `cb_new6.md` (recorded row 3) | 0.215041 | 0.206500 | -0.008541 | -3.97% | recorded passing row |

The parked PR #59 evidence record retained only trials 8, 9, and 10 as its three passing rows and disclosed trials 3 and 6 as positive noise. The recorded `all_runs_reported=yes` and `sub_noise_or_positive_is_stop=yes` fields were false as written because trials 3 and 6 were excluded from the passing-row set. The passing self-compile improvements range only -0.64% to -3.97%, are sign-inconsistent, and are within measured compiler layout spreads (parent 13.62%, child 18.39% wall); positive same-session trials are present. Under the k53 layout policy this is STOP/sub-noise.

Interleaved pair result recorded in the parked evidence: `pairs=61`, `alternating_order=parent-child`, `parent_median_s=0.223469`, `child_median_s=0.221631`, `parent_mean_s=0.224192`, `child_mean_s=0.222222`, `parent_variance_s2=1.452e-4`, `child_variance_s2=1.393e-4`, `parent_interval_s=0.020000`, `child_interval_s=0.020000`, `median_pair_delta_s=-0.001990`, `child_wins=39/61`, `negative_median_pair_delta=yes`.

Full layout evidence tables. Padding method: padding-function insertion. `instructions:u` is a single perf user-only event; cycles are perf `cycles:u`.

Compiler padding variants (18 run medians: three N=9 runs per padding level):

| pad bytes | parent .text | parent median s | parent instructions:u | parent cycles:u | child .text | child median s | child instructions:u | child cycles:u |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 325,102 | 0.219007 | 3,495,197,105 | 1,036,353,099 | 331,038 | 0.205812 | 3,495,197,100 | 974,544,165 |
| 2 | 325,118 | 0.211557 | 3,495,197,093 | 983,216,529 | 331,054 | 0.202042 | 3,495,197,091 | 970,797,926 |
| 8 | 325,142 | 0.216547 | 3,495,197,107 | 1,001,894,579 | 331,078 | 0.223380 | 3,495,197,128 | 1,091,998,724 |
| 16 | 325,174 | 0.217947 | 3,495,197,117 | 1,094,289,507 | 331,110 | 0.220316 | 3,495,197,124 | 1,169,169,652 |
| 32 | 325,286 | 0.234066 | 3,495,197,134 | 1,117,006,084 | 331,222 | 0.222696 | 3,495,197,115 | 1,057,445,982 |
| 64 | 325,510 | 0.220160 | 3,495,197,099 | 999,556,093 | 331,446 | 0.219562 | 3,495,197,100 | 1,026,140,687 |

Workload `literal_search` padding variants and symbol addresses (`fillGo / matchAt / scanGo / main`):

| pad bytes | parent .text | parent addresses | parent median s | parent cycles:u | child .text | child addresses | child median s | child cycles:u |
|---:|---:|---|---:|---:|---:|---|---:|---:|
| 0 | 4,775 | 0x1400 / 0x1476 / 0x1507 / 0x1ab2 | 0.141880 | 700,216,066 | 4,903 | 0x1400 / 0x14f2 / 0x1583 / 0x1b32 | 0.099877 | 490,528,096 |
| 1 | 4,791 | 0x1410 / 0x1486 / 0x1517 / 0x1ac2 | 0.166349 | 847,768,752 | 4,919 | 0x1410 / 0x1502 / 0x1593 / 0x1b42 | 0.123151 | 623,576,970 |
| 4 | 4,807 | 0x141f / 0x1495 / 0x1526 / 0x1ad2 | 0.170755 | 893,660,135 | 4,935 | 0x1420 / 0x1512 / 0x15a3 / 0x1b52 | 0.130352 | 655,821,108 |
| 8 | 4,831 | 0x1433 / 0x14a9 / 0x153a / 0x1aea | 0.165735 | 847,086,598 | 4,967 | 0x1440 / 0x1532 / 0x15c3 / 0x1b72 | 0.097738 | 473,803,568 |
| 16 | 4,871 | 0x145b / 0x14d1 / 0x1562 / 0x1b12 | 0.171511 | 894,717,237 | 4,999 | 0x1460 / 0x1552 / 0x15e3 / 0x1b92 | 0.130234 | 652,951,128 |
| 64 | 5,111 | 0x154b / 0x15c1 / 0x1652 / 0x1c02 | 0.161840 | 849,914,394 | 5,239 | 0x1550 / 0x1642 / 0x16d3 / 0x1c82 | 0.119578 | 593,268,024 |

Spreads recomputed across all 18 run medians (not the six displayed level medians): compiler parent 13.62% wall and 13.61% cycles, compiler child 18.39% wall and 20.43% cycles; workload parent 23.53% wall and 27.78% cycles, workload child 33.72% wall and 38.42% cycles; compiler instructions range parent 3,495,197,093 to 3,495,197,134, child 3,495,197,091 to 3,495,197,128; workload instructions range parent 4,613,198,295 to 4,613,198,366, child 3,181,198,214 to 3,181,198,273. The parked PR #59 evidence reports a 13.52% parent compiler wall spread; the discrepancy is recorded here and the recomputed 13.62% is used in the durable record with the all-18-medians basis stated.

Controlled slow-`scanGo` comparison: parent padding 16 (`fillGo=0x145b`, `matchAt=0x14d1`, `scanGo=0x1562`, `main=0x1b12`, N=16 median 0.171511 s) versus child padding 4 (`fillGo=0x1420`, `matchAt=0x1512`, `scanGo=0x15a3`, `main=0x1b52`, N=4 median 0.130352 s), ratio 0.130352 / 0.171511 = 0.7599 (-24.00%).

Why the layout criterion is not met: child workload layout spread 33.72% exceeds both the -29.23% raw payoff and the -24.00% controlled comparison; the control used a deliberately slow parent padding variant at a different `scanGo` address (`0x1562` vs `0x15a3`, 65 bytes apart) with `fillGo`, `matchAt`, and `main` also shifted, so it is neither a matched-address nor a bracketed-address comparison; the study's stated falsifier "keep `scanGo` address fixed and remeasure" was not performed. Fill-only -79.96% supports that the lowering reduces executed fill work but does not establish the `literal_search` total-wall payoff under the pre-stated k53 layout rule.

Future L3 protocol requirements: any future L3 attempt needs a separate pre-registered bounded protocol from a clean baseline, not a retroactive rerun or selection of this session:

1. Fixed same-session run count and a pre-stated schedule before any trial is executed.
2. Every same-session trial counted and reported in the primary table, including failures and positive deltas; no exclusion of "exploratory" trials.
3. Pre-stated STOP on any positive or equal child self-compile trial, with no run-until-three-passes behavior.
4. A matched or bracketed layout control that holds or brackets `scanGo`, `matchAt`, `fillGo`, and `main` addresses, and whose result passes the k53 layout rule rather than using an unmatched slow-layout comparison.
5. Separate evaluation of executed-work reduction versus total-wall payoff so fill-only evidence is not substituted for the total-wall acceptance criterion.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `T-C4` dropped; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/layout_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.
