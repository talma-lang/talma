# talma_r4 freeze-readiness: collection failure channel

Built from the `talma_r3` seed, with inherited c1-c7, O1a-O6d, R1a-R1e,
R2a-R2f, and R3a-R3f gates and the model corpus green on the x86_64 host. This
is the as-built record for `talma_r4/PROPOSAL.md` and the `talma_r4` row of
`talma_prereqs/ARC-PROPOSAL.md` §8.2. The tier freezes the collection failure
channel decision in `talma_prereqs/FAILURE-CHANNEL.md`: option (a) retains
trapping accessors with `exit 136` for bounds and capacity, keeps recoverable
`Option`/`Result` values, keeps the 21 `std/fallible` wrapper precondition
order and sentinel-to-error mapping pinned, and records the no-partial-write
contract and the existing `Error` variant set. It changes no compiler, library,
assembler, driver, or platform behavior, adds no `.talma` module under
`talma_prereqs/lib/`, and makes no performance claim and no compile-time
scaling claim.

**Evidence labels.** A claim is measured when it names the command,
instrument, conditions, and output; derived when it names premises and the
step; hypothesis when it names the observation that would settle it;
provisional when a later tier owns the observation. Load-bearing claims carry
a falsifier. The fire-on-fault table records each mutation mechanism and its
required failure.

- Source: `talma_r4/src/compiler.talma`, 12208 lines, 629075 bytes, sha256
  `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`,
  byte-identical to `talma_r3/src/compiler.talma` (`cmp -s` exit 0).
- Frozen seed: `talma_r4/frozen.clif`, 1111902 bytes, sha256
  `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`,
  byte-identical to `talma_r3/frozen.clif` (`cmp -s` exit 0); parent seed
  `talma_r3/frozen.clif` has the same size and hash.
- Decision record: `talma_prereqs/FAILURE-CHANNEL.md`, 38260 bytes, sha256
  `e543680ef9fefaf80e072e8a3d84047136e551731faac46afd8301c24a47a9c2`.
- Parent gate facts: `talma_r3/check-step.sh` is 14624 lines, 826984 bytes,
  sha256 `bcb69b641101f68744b13af418f8cbb4acfc3ada26783218574b2ea6167dea1d`;
  `talma_r3/FREEZE_READINESS.md` sha256
  `e2157431141cab5a0d89ee2e9cf31ab46c02584691c540ce00a58979238f82fd`.
- Gate command: `bash talma_r4/check-step.sh` on the x86_64 host; final line
  `all checks passed (.clif size: 1111902 bytes)`.
- Platform gate: `bash talma_o6/check-platform.sh` on any supported host,
  unchanged.
- Gate artifacts: `talma_r4/check-step.sh`, 15212 lines, 863112 bytes, mode 755,
  `bash -n` clean, sha256 `e980475d020b50b2c969fb83976f6d0952f6c5906b39fce3dd87d173db960013`;
  `talma_r4/test/decision_check.py`, mode 755, sha256
  `96eef4c288e7ab5c007679ea7c01899051b9994b1f9154c0dffa0d07ee0e73d8`;
  `talma_r4/test/ci_policy.py`, mode 755, sha256
  `1597d54ceb74f4bd112e6521dd1b3ea1b7eb292a099732cf3d15ec5c46b72e33`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `cc (Solus) 15.2.1
  20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; `ldd (Solus) 2.44`;
  `Python 3.14.11`; `valgrind-3.28.1`; `perf 7.3.9`; no `heaptrack`.

## Frozen files and hashes

| file | sha256 |
|---|---|
| `talma_prereqs/FAILURE-CHANNEL.md` | `e543680ef9fefaf80e072e8a3d84047136e551731faac46afd8301c24a47a9c2` |
| `talma_r4/PROPOSAL.md` | `da147f40d4dc9bd3b30f29ae6c46afc507b7f4fc4d7449acaae81d87eeae141a` |
| `talma_r4/RESULTS.md` | `44e0e1752e84ecf2b608cd3749b50c221d40a2ce46b50220c2ac1dbd451b44ef` |
| `talma_r4/src/compiler.talma` | `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77` |
| `talma_r4/frozen.clif` | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| `talma_r4/test/decision_check.py` | `96eef4c288e7ab5c007679ea7c01899051b9994b1f9154c0dffa0d07ee0e73d8` |
| `talma_r4/test/ci_policy.py` | `1597d54ceb74f4bd112e6521dd1b3ea1b7eb292a099732cf3d15ec5c46b72e33` |
| `talma_r4/test/error_variants.talma` | `202c99c214ac390d246705ebdf221f12c3375890d2c373ae74b441bc6a7c2e9b` |
| `talma_r4/test/fallible_args_bytes.talma` | `fa09670720fb5b2090ab55b9f760fdc1cf3b66b2fb2d6e462a3b160b2028390a` |
| `talma_r4/test/fallible_dir.talma` | `e42189b0d25bfb264d79393703a26975c7a4aa7dc8aeb844e6d2a43df2db37a3` |
| `talma_r4/test/fallible_env.talma` | `b460e1bb04d76da891e2e8af2fd81c0358508104aa2355404acb088f727c83f2` |
| `talma_r4/test/fallible_io.talma` | `089f9d9c871ac26aa807a105a3e0d3d5a3f6a0027229debc1ab0ec87a309e690` |
| `talma_r4/test/fallible_path.talma` | `81e486f19c8090907f6b9f9ce6db97528a591cb55c84da7b15a69ea8472a26f7` |
| `talma_r4/test/fallible_stat.talma` | `3d0aaaad0210fbe949d18fbca757feaec63f1966b883a67fa94bb8c342612da0` |
| `talma_r4/test/map_channels.talma` | `5a77d2b2f5772baa108098aeb1ad16f63624eb59e3eebebf4bd9174e17ad7e26` |
| `talma_r4/test/no_partial_write.talma` | `cffe989041ee2010a1e9d554faf2bf956da9c41f56057c0aa6bf4372bf02d477` |
| `talma_r4/test/option_result_accessors.talma` | `3c20440e4581d6e31dec6cbcb252a336aa0309d4695cd3a54926894cea56085f` |
| `talma_r4/test/set_channels.talma` | `06cd85b17e175ea488ca99b529fe0be6b66da4e48645bbdf4c0d8f77d95ec690` |
| `talma_r4/test/trap_arr_get_oob.talma` | `577953a51ace7beb2c8e6e36c643facbe7f8279ea3e3fb85a15f4ed3cd84b794` |
| `talma_r4/test/trap_arr_new_cap_big.talma` | `cf577de62a64d26620059471fa5d9e2f3e0abc23128c8aca471ea70c77dc1e9c` |
| `talma_r4/test/trap_arr_new_neg.talma` | `5ab75442816ab26627cbd6246ae97430ddb4098562830860a8a1a64d613a2586` |
| `talma_r4/test/trap_arr_set_oob.talma` | `f7102232eddff31c112961ae92a6d6d80b5a663f2a7457ef9cc65787b1c8fc54` |
| `talma_r4/test/trap_buf_append_neg.talma` | `5e5c61f7d2c418cf03cf4e1015f124ecc02d1ce07749e887670f4c86a8759105` |
| `talma_r4/test/trap_buf_append_nullsrc.talma` | `84098fcb201ccc7a2372879454c596e0a30d6d378b4ad975116b3e2523135a97` |
| `talma_r4/test/trap_buf_append_overflow.talma` | `703662454d1f080088cf567412bd1f25ebd708da3c15e1b07df0a206fac30095` |
| `talma_r4/test/trap_buf_byte_oob.talma` | `53c6e4387d3ed634c1489b7e200cc70a598b13ecfb379c088775a3f31e9964d5` |
| `talma_r4/test/trap_buf_new_neg.talma` | `5554623d0e02fb8e5691b610098d562b3e8319ed073bb47fd602d4ae488e5a0f` |
| `talma_r4/test/trap_buf_push_maxlen.talma` | `59391141e34ca7454b1089aaab4b6fe2b7de4fa65f2068dfe9c93f04706745d4` |
| `talma_r4/test/trap_buf_set_byte_oob.talma` | `18f5ad7367cf9149f58d4ff1354c539ee914ab1ffec3fc85b7859b13e13098b7` |
| `talma_r3/check-step.sh` | `bcb69b641101f68744b13af418f8cbb4acfc3ada26783218574b2ea6167dea1d` |
| `talma_r3/FREEZE_READINESS.md` | `e2157431141cab5a0d89ee2e9cf31ab46c02584691c540ce00a58979238f82fd` |
| `talma_r3/PROPOSAL.md` | `69f4d540a679e1d1f6e39382d17ceab3b8f8567ae729a411b4aed8f9dc554d24` |
| `talma_r3/RESULTS.md` | `60cabc566e1a561cce37d4884cb5bfc05cde082a5a58009292c597d35e5ec5ef` |
| `talma_prereqs/OWNED-STORAGE.md` | `ff6dfb3de792e9c5e6e84ffc99752c3a91756f72ec2b5baf13fce484b9df9957` |
| `talma_prereqs/NUMERIC-COMPARATOR.md` | `365e2cf5f0048b1786bd164e154c30047de80193cd4e03f6999c09195ab5abb8` |
| `talma_prereqs/POLICY.md` | `d5684134a186fa8a7808185c944d192045efde33768720980cec2f166c0e43c6` |
| `talma_prereqs/STRUCTURE-REGISTRY.md` | `fc86c1965dbe8c236f179d2657c6e684ed622c0573a577febd704a3da1ee490c` |
| `talma_prereqs/ARC-PROPOSAL.md` | `cc7fee881ed072b7ffa6531204f461ed3ab2b6c144a97ace38cf84fade09d6a3` |
| `talma_prereqs/lib/std/pre/README.md` | `8700ddb9488cdfcb3dbf509c43586a6fa30e43d83d38b379c175c2f4d0e6fd40` |
| `talma_r1/test/old_roots_manifest.tsv` | `edd6e1b5819c3c036117ddb158c0fa0be5e8c19b4ceaf27e6e518236f8ebcd72` |
| `talma_r2/check-step.sh` | `3bc208b71e9b04caeb8b644463794140f95b96337fcd86fcbb51e153a277d312` |
| `talma_r1/check-step.sh` | `c424e60765ea1a6a40c01e93bdeb9481f7f27bb8f78bbdac56e970fec74524f6` |

The old-root manifest `talma_r1/test/old_roots_manifest.tsv` pins the exact
file sets and hashes for `talma_stdlib/lib/std/` (8 files),
`talma_collections/lib/std/` (10 files), `talma_platform/` (14 files), and the
staged proposal (33 entries total). The o6 fixture hash list keeps all seven o6
hashes, the r1 `ci_policy.py` hash, the r2 `ci_policy.py` hash, and the r3
`ci_policy.py` hash unchanged, and adds the r4 `ci_policy.py` hash. The r1
`R1_HASHES`, r2 `R2_HASHES`, and r3 `R3_HASHES` lists stay unchanged.

## Exact inherited adaptations in `talma_r4/check-step.sh`

Compared with `talma_r3/check-step.sh`, these are the only inherited changes;
every other inherited assertion, hash list, old-root list, policy block,
model-corpus call, and fixture is unchanged. The appended R4 block starts
after the R3 block.

1. Header paths and labels: `SRC` now names `talma_r4/src/compiler.talma`;
   `PARENT_FROZEN` now names `talma_r3/frozen.clif`; the banner and steps
   (1)-(7) labels were updated from r3 parent/r2 bootstrap to r4 child/r3
   bootstrap; gate (5) same message names r4 with unchanged emission from r3.
2. The 37 seed comparison lines in the inherited M1-M8, C1-C7, and O1-O4
   blocks retargeted from `$ROOT/talma_r3/frozen.clif` to
   `$ROOT/talma_r4/frozen.clif`: 19 frozen-seed comparisons and 18
   self-reproduction comparisons at the same locations the r2 and r3 records
   listed. `R1SEED`, `R2SEED`, `O5SEED`, `O6SEED`, and `R3SEED` keep their
   tier paths and the r1, r2, and r3 blocks keep their identity checks.
3. Current-doc and current-gate checks in inherited O5d, R1e, R2f, and R3f
   retargeted from r3 to r4: README gate and seed, BENCHMARKS gate,
   PERFORMANCE_DISCIPLINE gate, BACKEND_ASSEMBLER_NOTE gate and seed, archive
   README gate, and CI positive gate line. O5d, R1e, R2f, and R3f add or
   update the negative CI check that CI carries no `bash talma_r3/check-step.sh`
   line; the `talma_o6/check-platform.sh` check and older negative checks stay
   green. The `linux-glibc-aarch64`, `POLICY.md`, `STRUCTURE-REGISTRY.md`,
   `NUMERIC-COMPARATOR.md`, `OWNED-STORAGE.md`, `talma_prereqs/lib/`, and
   `std/pre/` token checks stay unchanged and green.
4. O6d CI policy invocations retargeted from `talma_r3/test/ci_policy.py` to
   `talma_r4/test/ci_policy.py`; the r4 `ci_policy.py` hash line is added to
   `O6_FIXTURE_HASHES` after the unchanged r3 hash line. In inherited R2f and
   R3f, the positive CI policy invocation and the stale-gate fault use
   `talma_r4/test/ci_policy.py` with the stale mutation replacing
   `bash talma_r4/check-step.sh` with `bash talma_r3/check-step.sh`; the r2 and
   r3 `ci_policy.py` file hashes and executable checks stay unchanged.
5. Inherited R2a-R2e and R3a-R3e checks, r2 and r3 fixture/token checks,
   `R2_HASHES`, `R3_HASHES`, and the R2c/R3c/R3f `talma_prereqs/lib` no-`.talma`
   assertions stay unchanged and green.

## Probe measurements and fire-on-fault evidence table

The positive probe `MFL` lines and Valgrind summaries are recorded in
`talma_r4/RESULTS.md`: `option_result_accessors` `MFL 15 15 0`,
`map_channels` `MFL 21 21 0`, `set_channels` `MFL 9 9 0`,
`error_variants` `MFL 12 12 0`, `fallible_args_bytes` `MFL 35 35 0`,
`fallible_io` `MFL 82 82 0`, `fallible_env` `MFL 45 45 0`,
`fallible_path` `MFL 74 74 0`, `fallible_stat` `MFL 37 37 0`,
`fallible_dir` `MFL 52 52 0`, and `no_partial_write` `MFL 101 101 0`. Every
positive fixture exited 0 with `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`,
and Valgrind memcheck `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0
from 0)`, with no `Invalid read`, no `Invalid write`, and no `definitely lost:
[1-9]`. Every trap fixture exited `136` with `ulimit -c 0` and is not treated
as a Valgrind-clean arm.

All scratch mutations use a match-nonempty sed copy or a scratch path set;
the real old roots, fixtures, decision record, policy, registry, manifest,
marker, proposal, and r3 records are not modified.

| arm | mechanism | required failure | observed |
|---|---|---|---|
| R4 source/seed identity | `cmp -s` against r3 copies, size and sha256 | mismatch exits nonzero | identity, size, hashes, gate (5) same and gate (8) fixed point passed |
| R4 seed self-reproduction | `B` emits `R4SRC`, `cmp -s` with seed | mismatch exits nonzero | B emit matched seed and self-reproduction |
| R4 source mutation | sed renames `main` definition to `mainMut` | `cmp -s` detects mutated copy | sed changed `main` to `mainMut`; `cmp -s` detected the copy |
| R4 seed mutation | sed renames `%main(i32, i64)` to `%mainMut(i32, i64)` | `cmp -s` detects mutated copy | sed changed `%main` to `%mainMut`; `cmp -s` detected the copy |
| R4b decision selected option | sed removes selected option (a) statement | validator fails missing selected option | validator failed missing selected option statement |
| R4b decision trap/recoverable clause | sed removes `trapping accessors` and `recoverable collection channels` tokens | validator fails missing required clause token | validator failed missing required token `trapping accessors` |
| R4b decision precondition-order clause | sed removes `precondition order` tokens | validator fails missing section/token | validator failed missing required section `## 5. Precondition order and sentinel-to-error mapping` |
| R4b decision sentinel mapping clause | sed removes `sentinel-to-error mapping` tokens | validator fails missing section/token | validator failed missing required section `## 5. Precondition order and sentinel-to-error mapping` |
| R4b decision no-partial-write clause | sed removes `no-partial-write` tokens | validator fails missing section/token | validator failed missing required section `## 6. Error variants and no-partial-write behavior` |
| R4b decision error-variant relation | sed removes exact existing-`Error`-variants relation sentence | validator fails missing required token | validator failed missing required token `existing Error variants are pinned and unchanged` |
| R4b decision falsifier | sed removes `falsifier` tokens | validator fails missing section/token | validator failed missing required section `## 10. Compiler-change trigger and falsifiers` |
| R4b decision named tool | sed removes `bdu` | validator fails missing named tool token | validator failed missing required token `bdu` |
| R4b decision registry amendment | sed removes `talma_r10` | validator fails missing token | validator failed missing required token `talma_r10` |
| R4b decision `talma_r9` trigger | sed removes `talma_r9` | validator fails missing token | validator failed missing required token `talma_r9` |
| R4c `stringToBytesR` capacity mapping | scratch `fallible.talma` maps `stringToBytesR` `insufficientCapacity` to `invalidArgument` | `fallible_args_bytes` fails nonzero | fixture failed rc=1 under mutation |
| R4c `readOnceR` fd precheck | scratch `fallible.talma` removes `fdInRange` precheck | `fallible_io` fails nonzero | fixture failed rc=1 under mutation |
| R4c fixture sentinel assertion | scratch `fallible_io.talma` changes `readOnceC -1` expected `-103` to `-101` | fixture exits nonzero | fixture exited rc=1 under mutation |
| R4c `Array` trap guard | scratch `array.talma` changes `arrGet`/`arrSet` guard `icmpGe` to `icmpGt` | `trap_arr_get_oob` stops exiting 136 | trap fixture exited rc=0 under mutation |
| R4c `Buffer` trap guard | scratch `buffer.talma` changes `bufByte`/`bufSetByte` guard `icmpGe` to `icmpGt` | `trap_buf_byte_oob` stops exiting 136 | trap fixture exited rc=0 under mutation |
| R4c no-partial-write wrapper path | scratch `fallible.talma` `pathJoinR` capacity error writes a byte to `out` before `Err` | `no_partial_write` fails nonzero | fixture failed rc=1 under mutation |
| R4f CI stale gate | scratch CI replaces r4 gate line with `bash talma_r3/check-step.sh` | r4 `ci_policy.py` fails | policy failed with `CI POLICY FAIL` |
| R4d before-failing | parent-like scratch path set lacks FAILURE-CHANNEL.md, r4 gate/validators/fixtures; r3 gate lacks R4 block | presence check nonzero with `R4 PRESENCE FAIL`; decision validator nonzero with missing record | presence check and decision validator failed with diagnostics |
| Inherited marker, platform, closure, CI, policy/registry, comparator, owned-storage, poison, and dec-below-zero faults | unchanged from `talma_r3/check-step.sh` | unchanged inherited failures | unchanged inherited arms passed |

## Before-failing parent evidence

The parent `talma_r3` tree has no r4 fixture files in `talma_r3/test/`, its
`talma_r3/check-step.sh` carries no R4 block and no reference to
`talma_r4/test`, and the r3 tree contains no `talma_prereqs/FAILURE-CHANNEL.md`
or r4 gate/validator under `talma_r3/`. R4d checks those absences and runs the
presence check against a scratch parent-like path set with the r4 paths absent;
the check exits nonzero with `R4 PRESENCE FAIL` diagnostics, and
`decision_check.py` fails with `DECISION CHECK FAIL: missing decision record`.
The inherited R3d before-failing arm and O6 parent-CI before-failing arm stay
unchanged and pass.

## Carried r3 notes and findings disposition

No finding is deleted. The three carried r3 notes are recorded here and in
`talma_r4/PROPOSAL.md` without editing frozen r3 files or
`talma_prereqs/OWNED-STORAGE.md`:

1. `talma_prereqs/OWNED-STORAGE.md` §4 wording about empty `Array`/`Buffer`
   explicit free conflicts with pinned `arrFree`/`bufFree` behavior; carried
   for `talma_r10` consolidation.
2. `talma_r3/RESULTS.md` overstates the `raw_array_buffer.talma` growth pointer
   assertion; the fixture asserts shared backing pointers while capacity
   remains and does not assert a growth pointer change after reallocation;
   carried for `talma_r10` consolidation.
3. `talma_r3/check-step.sh` size, line count, and sha256 are recorded and
   pinned when copying the gate: 14624 lines, 826984 bytes, sha256
   `bcb69b641101f68744b13af418f8cbb4acfc3ada26783218574b2ea6167dea1d`.

Carried findings remain in `STATE.md` Open findings and
`talma_prereqs/ARC-PROPOSAL.md` §10 with their owners and triggers: c1/c2
heap-data helper parameter and drop-placement behavior (`MFL 5 1 4`, owner
`compiler/RC ownership tier`), `vtFindByTag` cross-type tag collision with
map/set root separation, `Map String (Result String Error)` monomorphization
depth, the `writeAllR` zero-progress and missing partial-write count limit,
`envGetR` pointer lifetime, closed-handle behavior, the c7 `envGetIntoR`
empty-value mapping, c7 `exit`/`free` extern shapes, G5 Valgrind host
condition, lexer/poison/fault-algebra findings, `Stat` allocation cost, T18
reuse non-fire, and the map/set algorithm verdicts pending `talma_r5`.

## Old-root preservation evidence

The old-root manifest `talma_r1/test/old_roots_manifest.tsv` records the exact
file sets and `sha256` values for `talma_stdlib/lib/std/` (8 files),
`talma_collections/lib/std/` (10 files), `talma_platform/` (14 files), and the
staged `talma_prereqs/ARC-PROPOSAL.md` (33 entries). R4f checks all 33 entries
against the real tree; R1b validates the real manifest; R1d mutates scratch
manifest copies for hash and list drift and requires failure. The inherited
O5a/O5d hash and exact-list checks stay green and unchanged. No `.talma`
module exists under `talma_prereqs/lib/`. The pinned `std/option`,
`std/result`, `std/error`, `std/fallible`, `std/array`, `std/buffer`,
`std/map`, and `std/set` modules keep their names, signatures, variants,
traps, and hashes unchanged.

## Derived complexity and measurement status

All bounds in `talma_prereqs/FAILURE-CHANNEL.md` §8 are derived from the pinned
cell layout records and module source and kept separate from fixture
correctness results: `Option` `None` 16-byte and `Some` 24-byte cells,
`Result` 24-byte `Ok`/`Err` cells plus payload/error cells, `Error` 16-byte
nullary and 24-byte `IoError` cells, `Stat` 48-byte cell per stat call and
error-path drop, wrapper cell allocation per call, trapping accessor O(1)
guard before `exit 136`, and no-partial-write precheck cost. Each derived
bound carries a falsifier in the record.

`talma_r4` is a decision and probe tier. It changes no runtime or
compiler-pass complexity; compiler source and seed are byte-identical to
`talma_r3`, so no compile-time scaling set applies and no runtime benchmark row
is added to `BENCHMARKS.md`. It makes no performance claim. It adds no item 5 library, no JSON parser or serializer, no float type or operation, and no new `.talma` module under `talma_prereqs/lib/`; the contract records no error variant addition. The gate checks gate (5) and gate (8), the inherited model corpus, the o6 platform gate, the inherited closure checks, the adapted CI policy, and the r4 fixtures, validator, and fire-on-fault arms.

## Gate and CI evidence

Host conditions for the gate run: `Linux 7.3.8-378.current x86_64`, `cc
(Solus) 15.2.1 20260604`, `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, `ldd
(Solus) 2.44`, `Python 3.14.11`, `valgrind-3.28.1`, `perf 7.3.9`, no
`heaptrack`.

Local gates observed on the final tree:

```
$ time bash assembler/check-step.sh
assembler checks passed
real 0m32s
$ time bash talma_r4/check-step.sh
all checks passed (.clif size: 1111902 bytes)
real 2m41s
$ time bash talma_o6/check-platform.sh
check-platform: all checks passed host=linux-glibc-x86_64
real 0m0.410s
```

Gate (5) reported `same (EXPECTED for r4 — compiler source and no-flag
emission unchanged from r3; parent==child fixed point on the same source)`;
gate (8) reported `ok`; the model-corpus line reported `(s1-model)
talma_strings/model/run.sh: exit 0, six PASS, three rule-drops caught`. The R4
evidence lines were:

```
(R4a) r4/r3 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b, source sha256 f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77, self-reproduction, zero marker/prelude, no top-level use/export, source/seed mutations detected ok
(R4b) DECISION CHECK OK: .../talma_prereqs/FAILURE-CHANNEL.md (38260 bytes, option=a)
(R4b) decision record validated; option/trap-recoverable/precondition/sentinel/no-partial-write/error-variant/falsifier/tool/r10/r9 mutations rejected; sha256 e543680ef9fefaf80e072e8a3d84047136e551731faac46afd8301c24a47a9c2
(R4c option_result_accessors) MFL 15 15 0
(R4c map_channels) MFL 21 21 0
(R4c set_channels) MFL 9 9 0
(R4c error_variants) MFL 12 12 0
(R4c fallible_args_bytes) MFL 35 35 0
(R4c fallible_io) MFL 82 82 0
(R4c fallible_env) MFL 45 45 0
(R4c fallible_path) MFL 74 74 0
(R4c fallible_stat) MFL 37 37 0
(R4c fallible_dir) MFL 52 52 0
(R4c no_partial_write) MFL 101 101 0
(R4c trap_arr_get_oob) exit 136 (trap fixture; not a memcheck arm)
(R4c trap_buf_append_overflow) exit 136 (trap fixture; not a memcheck arm)
(R4c Valgrind) valgrind-3.28.1 clean on option_result_accessors map_channels set_channels error_variants fallible_args_bytes fallible_io fallible_env fallible_path fallible_stat fallible_dir no_partial_write; ERROR SUMMARY: 0 errors, no Invalid read/write, no definitely lost
(R4d before-failing) DECISION CHECK FAIL: missing decision record: .../r4_parent/talma_prereqs/FAILURE-CHANNEL.md
(R4d) r3 tree lacks r4 decision/fixtures/validator; parent-like presence check nonzero: R4 PRESENCE FAIL: missing talma_prereqs/FAILURE-CHANNEL.md R4 PRESENCE FAIL: missing talma_r4/check-step.sh
(R4e fault bytes_cap_map) fallible_args_bytes failed rc=1 under mutation
(R4e fault readonce_fd) fallible_io failed rc=1 under mutation
(R4e fault fixture_sentinel) fixture failed rc=1 under mutation
(R4e fault arr_guard) trap_arr_get_oob exited rc=0 under guard mutation (expected not 136)
(R4e fault buf_guard) trap_buf_byte_oob exited rc=0 under guard mutation (expected not 136)
(R4e fault partial_wrapper) no_partial_write failed rc=1 under wrapper error-path mutation
(R4f) r4 executable/bash -n, PROPOSAL/FREEZE tokens, README/BENCHMARKS/PERFORMANCE/BACKEND/TOOL_LANGUAGE/CI/archive tokens, r4 CI policy positive and stale-gate fault, 33-entry old-root manifest, R4_HASHES pins, r3 gate facts and carried r3 notes, talma_prereqs/lib no-.talma ok; no runtime/compiler-pass complexity change, no compile-time scaling set, no runtime benchmark row, no performance claim, no new .talma module under talma_prereqs/lib, no item 5 library
```

CI (`.github/workflows/ci.yml`) has two active jobs with 15-minute timeouts:
`check` on `ubuntu-latest` runs Rust 1.99.1, assembler build, `bash
assembler/check-step.sh`, and `bash talma_r4/check-step.sh`; `platform-arm64`
on `ubuntu-24.04-arm` runs the same setup with `bash
talma_o6/check-platform.sh` unchanged. Both jobs are correctness gates with no
quiet-machine timing assertion.
