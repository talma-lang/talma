# talma_r3 freeze-readiness: owned and drop-tracked element storage

Built from the `talma_r2` seed, with inherited c1-c7, O1a-O6d, R1a-R1e, and
R2a-R2f gates and the model corpus green on the x86_64 host. This is the
as-built record for `talma_r3/PROPOSAL.md` and the `talma_r3` row of
`talma_prereqs/ARC-PROPOSAL.md` §8.2. The tier freezes the owned and
drop-tracked element storage decision, the alias/move/drop contract, and the
pinned `Array`/`Buffer` migration constraint in
`talma_prereqs/OWNED-STORAGE.md`. It changes no compiler, library, assembler,
driver, or platform behavior, adds no `.talma` module under
`talma_prereqs/lib/`, and makes no performance claim and no compile-time
scaling claim.

**Evidence labels.** A claim is measured when it names the command,
instrument, conditions, and output; derived when it names premises and the
step; hypothesis when it names the observation that would settle it;
provisional when a later tier owns the observation. Load-bearing claims carry
a falsifier. The fire-on-fault table records each mutation mechanism and its
required failure.

- Source: `talma_r3/src/compiler.talma`, 12208 lines, 629075 bytes, sha256
  `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`,
  byte-identical to `talma_r2/src/compiler.talma` (`cmp -s` exit 0).
- Frozen seed: `talma_r3/frozen.clif`, 1111902 bytes, sha256
  `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`,
  byte-identical to `talma_r2/frozen.clif` (`cmp -s` exit 0); parent seed
  `talma_r2/frozen.clif` has the same size and hash.
- Decision record: `talma_prereqs/OWNED-STORAGE.md`, 28657 bytes, sha256
  `ff6dfb3de792e9c5e6e84ffc99752c3a91756f72ec2b5baf13fce484b9df9957`.
- Gate command: `bash talma_r3/check-step.sh` on the x86_64 host; final line
  `all checks passed (.clif size: 1111902 bytes)`.
- Platform gate: `bash talma_o6/check-platform.sh` on any supported host,
  unchanged.
- Gate artifacts: `talma_r3/check-step.sh`, mode 755, `bash -n` clean;
  `talma_r3/test/decision_check.py`, mode 755, sha256
  `5910f1b4ae52e8a32f6868be98ade962b4ea36f31e42c48c713e29e925a28786`;
  `talma_r3/test/ci_policy.py`, mode 755, sha256
  `87a34acfc0e6d9cf814ff0ccf9cc1441cf9ed6429057dffc19d2889bd7f73ffa`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `cc (Solus) 15.2.1
  20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; `ldd (Solus) 2.44`;
  `Python 3.14.11`; `valgrind-3.28.1`; `perf 7.3.9`; no `heaptrack`.

## Frozen files and hashes

| file | sha256 |
|---|---|
| `talma_prereqs/OWNED-STORAGE.md` | `ff6dfb3de792e9c5e6e84ffc99752c3a91756f72ec2b5baf13fce484b9df9957` |
| `talma_r3/PROPOSAL.md` | `69f4d540a679e1d1f6e39382d17ceab3b8f8567ae729a411b4aed8f9dc554d24` |
| `talma_r3/RESULTS.md` | `60cabc566e1a561cce37d4884cb5bfc05cde082a5a58009292c597d35e5ec5ef` |
| `talma_r3/src/compiler.talma` | `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77` |
| `talma_r3/frozen.clif` | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| `talma_r3/test/decision_check.py` | `5910f1b4ae52e8a32f6868be98ade962b4ea36f31e42c48c713e29e925a28786` |
| `talma_r3/test/ci_policy.py` | `87a34acfc0e6d9cf814ff0ccf9cc1441cf9ed6429057dffc19d2889bd7f73ffa` |
| `talma_r3/test/owned_map_keys.talma` | `32aa9f5f1bbc326f778c33ac3a95991075417e902f51fb2191260d7136da1b5b` |
| `talma_r3/test/owned_map_values.talma` | `7fb9c9a21436c9f056c0e1b711e793d49fc38d56132464fe8e795da26cf2c3c0` |
| `talma_r3/test/owned_set_string.talma` | `d2ac850176a62ab61dba4cb12cc83c8a7221d353e1297031e8d4bcdead6aaeec` |
| `talma_r3/test/owned_map_adt.talma` | `8cb4968715140189ff844b4f23b9763f84e9202dc57bd1f93bcfc893812c3ddd` |
| `talma_r3/test/owned_wrapper_adt.talma` | `163e9a20960fce11870891b49d8000ccdd51c0af8c22d64874248c0561cad616` |
| `talma_r3/test/owned_node_list.talma` | `fdbca150e51f7834c50ae6a886d5692e5b79bb02b295a2a4348ef00dc04bf333` |
| `talma_r3/test/owned_alias_move.talma` | `b70cf7d6be00adde68824e63fb5c8f884c9ea295a345b7997e7e9d48df43764f` |
| `talma_r3/test/owned_diag_helper_param.talma` | `62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f` |
| `talma_r3/test/raw_array_buffer.talma` | `8b77f8de95d5eeabe6cd21c0594a75c2206b22fba90be3b18a63b1a76e3461cb` |
| `talma_r3/test/transient_builder_probe.talma` | `1a399f33777def7eab610ea503549fa34cc32331caff05e6ca1d35cdb64b8cee` |
| `talma_r2/check-step.sh` | `3bc208b71e9b04caeb8b644463794140f95b96337fcd86fcbb51e153a277d312` |
| `talma_r2/FREEZE_READINESS.md` | `b9816f8141bf65ba9cb1ae3c3508b54eee73943c92cfadc922fee59390820306` |
| `talma_r1/check-step.sh` | `c424e60765ea1a6a40c01e93bdeb9481f7f27bb8f78bbdac56e970fec74524f6` |
| `talma_r2/frozen.clif` | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| `talma_r1/test/old_roots_manifest.tsv` | `edd6e1b5819c3c036117ddb158c0fa0be5e8c19b4ceaf27e6e518236f8ebcd72` |
| `talma_prereqs/ARC-PROPOSAL.md` | `cc7fee881ed072b7ffa6531204f461ed3ab2b6c144a97ace38cf84fade09d6a3` |
| `talma_prereqs/POLICY.md` | `d5684134a186fa8a7808185c944d192045efde33768720980cec2f166c0e43c6` |
| `talma_prereqs/STRUCTURE-REGISTRY.md` | `fc86c1965dbe8c236f179d2657c6e684ed622c0573a577febd704a3da1ee490c` |
| `talma_prereqs/lib/std/pre/README.md` | `8700ddb9488cdfcb3dbf509c43586a6fa30e43d83d38b379c175c2f4d0e6fd40` |

The old-root manifest `talma_r1/test/old_roots_manifest.tsv` pins the exact
file sets and hashes for `talma_stdlib/lib/std/` (8 files),
`talma_collections/lib/std/` (10 files), `talma_platform/` (14 files), and the
staged proposal (33 entries total). The o6 fixture hash list keeps all seven o6
hashes, the r1 `ci_policy.py` hash, and the r2 `ci_policy.py` hash unchanged,
and adds the r3 `ci_policy.py` hash. The r1 `R1_HASHES` and r2 `R2_HASHES`
lists stay unchanged.

## Exact inherited adaptations in `talma_r3/check-step.sh`

Compared with `talma_r2/check-step.sh`, these are the only inherited changes;
every other inherited assertion, hash list, old-root list, policy block,
model-corpus call, and fixture is unchanged. The appended R3 block starts at
line 14119.

1. Header paths and labels:
   - line 48: `SRC="$ROOT/talma_r2/src/compiler.talma"` ->
     `SRC="$ROOT/talma_r3/src/compiler.talma"`.
   - line 49: `PARENT_FROZEN="$ROOT/talma_r1/frozen.clif"` ->
     `PARENT_FROZEN="$ROOT/talma_r2/frozen.clif"`.
   - line 63 banner:
     `talma_r2 step check (numeric/float model and comparator total order;
     bootstrap from talma_r1/frozen.clif)` ->
     `talma_r3 step check (owned and drop-tracked element storage; bootstrap
     from talma_r2/frozen.clif)`.
   - line 70: `(1) build P (r1) from talma_r1/frozen.clif` ->
     `(1) build P (r2) from talma_r2/frozen.clif`; line 71 assembler fail
     message `talma_r1/frozen.clif` -> `talma_r2/frozen.clif`.
   - line 75: `(2) P (r1) emits r2 source -> clif_A` ->
     `(2) P (r2) emits r3 source -> clif_A`.
   - line 80: `(3) build A (r2) from clif_A` ->
     `(3) build A (r3) from clif_A`.
   - line 85: `(4) A (r2) emits r2 source -> clif_B` ->
     `(4) A (r3) emits r3 source -> clif_B`.
   - lines 91-95 gate (5) same expectation now names r3 and unchanged from r2;
     the differ message names changed r2 emit path.
   - line 97: `(6) build B (r2) from clif_B` ->
     `(6) build B (r3) from clif_B`.
   - line 102: `(7) B (r2) emits r2 source -> clif_C` ->
     `(7) B (r3) emits r3 source -> clif_C`.
2. Thirty-seven seed comparison lines retargeted from
   `$ROOT/talma_r2/frozen.clif` to `$ROOT/talma_r3/frozen.clif`:
   - 19 frozen-seed comparisons against `$SCRATCH/clif_B`: lines 3031 (M1i),
     3344 (M2c), 3518 (M3c), 4111 (M4e), 4374 (M5c), 4733 (M6c), 5274 (M7c),
     5826 (M8c), 6174 (C1d), 6535 (C2d), 6923 (C3d), 7296 (C4d), 7678 (C5d),
     8158 (C6d), 8668 (C7d), 9425 (O1d), 10277 (O2d), 11078 (O3d), 11863
     (O4d).
   - 18 self-reproduction comparisons: lines 3352 (M2c), 3545 (M3c), 4128
     (M4e), 4391 (M5c), 4750 (M6c), 5291 (M7c), 5843 (M8c), 6194 (C1d), 6576
     (C2d), 6965 (C3d), 7341 (C4d), 7724 (C5d), 8205 (C6d), 8716 (C7d), 9481
     (O1d), 10335 (O2d), 11138 (O3d), 11924 (O4d).
   - `O5SEED`, `O6SEED`, `R1SEED`, and `R2SEED` keep their tier paths and the
     r2 block keeps its r2 identity checks.
3. Current-doc and current-gate checks in inherited O5d, R1e, and R2f
   retargeted from r2 to r3: README gate and seed, BENCHMARKS gate,
   PERFORMANCE_DISCIPLINE gate, BACKEND_ASSEMBLER_NOTE gate and seed, archive
   README gate, and CI positive gate line. O5d, R1e, and R2f each add the
   negative CI check that CI carries no `bash talma_r2/check-step.sh` line;
   the `linux-glibc-aarch64`, `POLICY.md`, `STRUCTURE-REGISTRY.md`,
   `NUMERIC-COMPARATOR.md`, `talma_prereqs/lib/`, and `std/pre/` token checks
   stay unchanged and green, as do the older o4, o5, o6, and r1 negative
   checks.
4. O6d CI policy invocations retargeted from `talma_r2/test/ci_policy.py` to
   `talma_r3/test/ci_policy.py`; the r3 `ci_policy.py` hash line is added to
   `O6_FIXTURE_HASHES` after the unchanged r2 hash line. In inherited R2f, the
   positive CI policy invocation and the stale-gate fault use
   `talma_r3/test/ci_policy.py` with the stale mutation replacing
   `bash talma_r3/check-step.sh` with `bash talma_r2/check-step.sh`; the r2
   `ci_policy.py` file hash and executable check stay unchanged.
5. Inherited R2a-R2e checks, R2 fixture/token checks, `R2_HASHES`, and the R2c
   `talma_prereqs/lib` no-`.talma` assertion stay unchanged and green.

## Probe measurements and fire-on-fault evidence table

The positive probe `MFL` lines and Valgrind summaries are recorded in
`talma_r3/RESULTS.md`: `owned_map_keys` `MFL 29 29 0` (`WATCH 3`),
`owned_map_values` `MFL 70 70 0` (`WATCH 2`), `owned_set_string`
`MFL 14 14 0` (`WATCH 2`), `owned_map_adt` `MFL 44 44 0` (`WATCH 3`),
`owned_wrapper_adt` `MFL 20 20 0` (`WATCH 1`), `owned_node_list`
`MFL 6 6 0` (`WATCH 1`), `owned_alias_move` `MFL 53 53 0` (`WATCH 4`),
`raw_array_buffer` `MFL 17 17 0` (`WATCH 1`), and
`transient_builder_probe` `MFL 7 7 0` (`WATCH 2`). Every positive fixture
exited 0 with `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, and Valgrind
memcheck `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`,
with no `Invalid read`, no `Invalid write`, and no `definitely lost: [1-9]`.
The diagnostic fixture `owned_diag_helper_param.talma` exits 0 with
`MFL 5 1 4` (`LIVE > 0`) and is recorded in `talma_r3/RESULTS.md`,
`STATE.md`, and here with owner `compiler/RC ownership tier`.

All scratch mutations use a match-nonempty sed copy or a scratch path set;
the real old roots, fixtures, decision record, policy, registry, manifest,
marker, proposal, and r2 records are not modified.

| arm | mechanism | required failure | observed |
|---|---|---|---|
| R3 source/seed identity | `cmp -s` against r2 copies, size and sha256 | mismatch exits nonzero | identity, size, hashes, gate (5) same and gate (8) fixed point passed |
| R3 seed self-reproduction | `B` emits `R3SRC`, `cmp -s` with seed | mismatch exits nonzero | B emit matched seed and self-reproduction |
| R3 source mutation | sed renames `main` definition to `mainMut` | `cmp -s` detects mutated copy | sed changed `main` to `mainMut`; `cmp -s` detected the copy |
| R3 seed mutation | sed renames `%main(i32, i64)` to `%mainMut(i32, i64)` | `cmp -s` detects mutated copy | sed changed `%main` to `%mainMut`; `cmp -s` detected the copy |
| R3b decision selected option | sed removes selected option (a) statement | validator fails missing selected option | validator failed missing selected option statement |
| R3b decision alias/drop clause | sed removes `alias bindings` tokens | validator fails missing required alias token | validator failed missing required token `Alias bindings` |
| R3b decision migration constraint | sed removes `migration constraint` | validator fails missing section/token | validator failed missing required section `## 6. Raw backing storage and pinned Array and Buffer migration constraint` |
| R3b decision falsifier | sed removes `falsifier` tokens | validator fails missing section/token | validator failed missing required section `## 10. Compiler-change trigger and falsifiers` |
| R3b decision named tool | sed removes `bdu` | validator fails missing named tool token | validator failed missing required token `bdu` |
| R3b decision registry amendment | sed removes `talma_r10` | validator fails missing token | validator failed missing required token `talma_r10` |
| R3b decision `talma_r9` trigger | sed removes `talma_r9` | validator fails missing token | validator failed missing required token `talma_r9` |
| R3c wrapper field type change | scratch fixture copy changes local `Wrap` `name` field `String` to `i64` | interposer `LIVE > 0` | `MFL 20 18 2` under interposer |
| R3c `arrFree` removal | scratch copy replaces `(arrFree a5)` with `(iadd 0 0)` | interposer `LIVE > 0` | `MFL 17 16 1` under interposer |
| R3c `bufFree` removal | scratch copy replaces `(bufFree b5)` with `(iadd 0 0)` | interposer `LIVE > 0` | `MFL 17 16 1` under interposer |
| R3c map module equal-key branch | scratch `map.talma` changes `mapInsertGo` `icmpGt c 0` to `icmpGe c 0` | owned map probe fails or leaks | map probe exited nonzero under mutation |
| R3c set module equal-key branch | scratch `set.talma` changes `setContains` `icmpGt c 0` to `icmpGe c 0` | owned set probe fails or leaks | set probe exited nonzero under mutation |
| R3c shared-subtree assertion | scratch `owned_node_list` changes `(mustEq v1 11)` to 12 | fixture exits nonzero | fixture exited nonzero under mutation |
| R3c duplicate-key assertion | scratch `owned_alias_move` changes `(mustEq o4 6)` to 5 | fixture exits nonzero | fixture exited nonzero under mutation |
| R3c alias-binding assertion | scratch `owned_alias_move` changes `(mustEq o12 5)` to 4 | fixture exits nonzero | fixture exited nonzero under mutation |
| R3f CI stale gate | scratch CI replaces r3 gate line with `bash talma_r2/check-step.sh` | r3 `ci_policy.py` fails | policy failed with `CI POLICY FAIL` |
| R3d before-failing | parent-like scratch path set lacks OWNED-STORAGE.md, r3 gate/validators/fixtures; r2 gate lacks R3 block | presence check nonzero with `R3 PRESENCE FAIL`; decision validator nonzero with missing record | presence check and decision validator failed with diagnostics |
| Inherited marker, platform, closure, CI, policy/registry, comparator, target-naming, poison, and dec-below-zero faults | unchanged from `talma_r2/check-step.sh` | unchanged inherited failures | unchanged inherited arms passed |

## Before-failing parent evidence

The parent `talma_r2` tree has no r3 fixture files and its `check-step.sh`
carries no R3 block. R3d checks those absences and runs the presence check
against a scratch parent-like path set with the r3 paths absent; the check
exits nonzero with `R3 PRESENCE FAIL` diagnostics, and `decision_check.py`
fails with `DECISION CHECK FAIL: missing decision record`. The inherited R2d
before-failing arm and O6 parent-CI before-failing arm stay unchanged and
pass.

## Old-root preservation evidence

The old-root manifest `talma_r1/test/old_roots_manifest.tsv` records the exact
file sets and `sha256` values for `talma_stdlib/lib/std/` (8 files),
`talma_collections/lib/std/` (10 files), `talma_platform/` (14 files), and the
staged `talma_prereqs/ARC-PROPOSAL.md` (33 entries). R3f checks all 33 entries
against the real tree; R1b validates the real manifest; R1d mutates scratch
manifest copies for hash and list drift and requires failure. The inherited
O5a/O5d hash and exact-list checks stay green and unchanged. No `.talma`
module exists under `talma_prereqs/lib/`, and the r1, r2, policy, registry,
marker, proposal, and old-root pins are unchanged.

## Derived complexity and measurement status

All bounds in `talma_prereqs/OWNED-STORAGE.md` §8 are derived from the pinned
module source and kept separate from fixture correctness results: node and
wrapper construction and access are O(1); String cell allocation is O(1) cell
of `24 + len` bytes and copy is O(len); `Map` and `Set` operations use
`O(log n)` comparator calls with persistent path-copy allocation; shared
subtree drop is O(last-reference nodes); raw backing `Array`/`Buffer` push
and append are amortized O(1) inside capacity with O(n) growth copy and O(1)
free; owned
container drop is O(reached cells) and O(1) empty. Each derived bound carries a
falsifier in the record.

`talma_r3` is a decision and probe tier. It changes no runtime or
compiler-pass complexity; compiler source and seed are byte-identical to
`talma_r2`, so no compile-time scaling set applies and no runtime benchmark row
is added. It makes no performance claim. No item 5 library, no JSON parser or
serializer, no float type or operation, and no new `.talma` module under
`talma_prereqs/lib/` is added. The gate checks the fixed point gate (5) and
gate (8), the inherited model corpus, the o6 platform gate, the inherited
closure checks, the adapted CI policy, and the r3 fixtures, validator, and
fire-on-fault arms.

## Gate and CI evidence

Host conditions for the gate run: `Linux 7.3.8-378.current x86_64`, `cc
(Solus) 15.2.1 20260604`, `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, `ldd
(Solus) 2.44`, `Python 3.14.11`, `valgrind-3.28.1`, `perf 7.3.9`, no
`heaptrack`.

Local gates observed on the final tree:

```
$ time bash assembler/check-step.sh
assembler checks passed
real 0m32.120s
$ time bash talma_r3/check-step.sh
all checks passed (.clif size: 1111902 bytes)
real 2m37.068s
$ time bash talma_o6/check-platform.sh
check-platform: all checks passed host=linux-glibc-x86_64
real 0m0.413s
```

Gate (5) reported `same (EXPECTED for r3 — compiler source and no-flag
emission unchanged from r2; parent==child fixed point on the same source)`;
gate (8) reported `ok`; the model-corpus line reported `(s1-model)
talma_strings/model/run.sh: exit 0, six PASS, three rule-drops caught`. The
R3 evidence lines were:

```
(R3a) r3/r2 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b, source sha256 f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77, self-reproduction, zero marker/prelude, no top-level use/export, source/seed mutations detected ok
(R3b) DECISION CHECK OK: .../talma_prereqs/OWNED-STORAGE.md (28657 bytes, option=a)
(R3b) decision record validated; option/alias/migration/falsifier/tool/r10/r9 mutations rejected; sha256 ff6dfb3de792e9c5e6e84ffc99752c3a91756f72ec2b5baf13fce484b9df9957
(R3c owned_map_keys) MFL 29 29 0 WATCH 3
(R3c owned_map_values) MFL 70 70 0 WATCH 2
(R3c owned_set_string) MFL 14 14 0 WATCH 2
(R3c owned_map_adt) MFL 44 44 0 WATCH 3
(R3c owned_wrapper_adt) MFL 20 20 0 WATCH 1
(R3c owned_node_list) MFL 6 6 0 WATCH 1
(R3c owned_alias_move) MFL 53 53 0 WATCH 4
(R3c raw_array_buffer) MFL 17 17 0 WATCH 1
(R3c transient_builder_probe) MFL 7 7 0 WATCH 2
(R3c Valgrind) valgrind-3.28.1 clean on owned_map_keys owned_map_values owned_set_string owned_map_adt owned_wrapper_adt owned_node_list owned_alias_move raw_array_buffer transient_builder_probe; ERROR SUMMARY: 0 errors, no Invalid read/write, no definitely lost
(R3c diagnostic) MFL 5 1 4 WATCH 1; inherited poison/dec-below-zero and sharing arms unchanged and green
(R3d before-failing) DECISION CHECK FAIL: missing decision record: .../r3_parent/talma_prereqs/OWNED-STORAGE.md
(R3d) r2 tree lacks r3 decision/fixtures/validator; parent-like presence check nonzero: R3 PRESENCE FAIL: missing talma_prereqs/OWNED-STORAGE.md R3 PRESENCE FAIL: missing talma_r3/check-step.sh
(R3e fault wrapper_field) MFL 20 18 2 under interposer
(R3e fault arr_free) MFL 17 16 1 under interposer
(R3e fault buf_free) MFL 17 16 1 under interposer
(R3e fault map_eq) map probe rc=1 MFL 22 1 21 under mutation
(R3e fault set_eq) set probe rc=1 MFL 13 1 12 under mutation
(R3e fault shared_subtree) fixture failed rc=1 under mutation
(R3e fault duplicate_key) fixture failed rc=1 under mutation
(R3e fault alias_binding) fixture failed rc=1 under mutation
(R3e) wrapper field, arrFree, bufFree, map/set module, shared-subtree, duplicate-key, and alias fixture mutations all fail or leak as required
(R3f) r3 executable/bash -n, PROPOSAL/FREEZE tokens, README/BENCHMARKS/PERFORMANCE/BACKEND/TOOL_LANGUAGE/CI/archive tokens, r3 CI policy positive and stale-gate fault, 33-entry old-root manifest, pinned hashes (owned-storage/proposal/results/source/seed/fixtures/validators/ci_policy/r2 records) ok; no runtime/compiler-pass complexity change, no compile-time scaling set, no runtime benchmark row, no performance claim, no new .talma module under talma_prereqs/lib, no item 5 library
```

CI (`.github/workflows/ci.yml`) has two active jobs with 15-minute timeouts:
`check` on `ubuntu-latest` runs Rust 1.99.1, assembler build, `bash
assembler/check-step.sh`, and `bash talma_r3/check-step.sh`;
`platform-arm64` on `ubuntu-24.04-arm` runs the same setup with `bash
talma_o6/check-platform.sh` unchanged. Both jobs are correctness gates with no
quiet-machine timing assertion.

## Findings disposition

No finding is deleted. Carried findings remain in
`talma_prereqs/ARC-PROPOSAL.md` §10 with their owners and triggers. The
`talma_r3` result resolves the owned and drop-tracked element storage decision
for the named tool shapes and records the pinned `Array`/`Buffer` migration
constraint. The c1/c2 heap-data helper parameter and drop-placement finding
remains open: `owned_diag_helper_param.talma` reports `MFL 5 1 4` and the
transient initializer shape reports `MFL 7 5 2`; owner `compiler/RC ownership
tier`. The `vtFindByTag` cross-type tag collision remains open: combining
`std/map` or `std/set` with `std/error` or a local non-generic `data`
declaration loses the immediate-aware guard and crashes with invalid read at
`0xfffffffffffffffd`; owner `compiler/monomorphization` tag lookup tier. The
`Map String (Result String Error)` monomorphization depth failure is recorded
for the same compiler owner. No algorithm verdict, failure channel, view
semantics, deep-stack strategy, or single-sourced compiler ownership decision
is claimed settled beyond this decision.
