# talma_r2 freeze-readiness: numeric/float model and comparator total order

Built from the `talma_r1` seed, with inherited c1-c7, O1a-O6d, and R1a-R1e
gates and the model corpus green on the x86_64 host. This is the as-built
record for `talma_r2/PROPOSAL.md` and the `talma_r2` row of
`talma_prereqs/ARC-PROPOSAL.md` §8.2. The tier freezes the numeric and float
model statement and the comparator total-order contract in
`talma_prereqs/NUMERIC-COMPARATOR.md`. It changes no compiler, library,
assembler, driver, or platform behavior, implements no float type or
operation, and makes no performance claim.

**Evidence labels.** A claim is measured when it names the command,
instrument, conditions, and output; derived when it names premises and the
step; hypothesis when it names the observation that would settle it;
provisional when it waits on a later tier. Load-bearing claims carry a
falsifier. The fire-on-fault table records each mutation mechanism and its
required failure.

- Source: `talma_r2/src/compiler.talma`, 12208 lines, 629075 bytes, sha256
  `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`,
  byte-identical to `talma_r1/src/compiler.talma` (`cmp -s` exit 0).
- Frozen seed: `talma_r2/frozen.clif`, 1111902 bytes, sha256
  `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`,
  byte-identical to `talma_r1/frozen.clif` (`cmp -s` exit 0); parent seed
  `talma_r1/frozen.clif` has the same size and hash.
- Decision record: `talma_prereqs/NUMERIC-COMPARATOR.md`, 347 lines, 22997
  bytes, sha256
  `365e2cf5f0048b1786bd164e154c30047de80193cd4e03f6999c09195ab5abb8`.
- Gate command: `bash talma_r2/check-step.sh` on the x86_64 host; final line
  `all checks passed (.clif size: 1111902 bytes)`.
- Platform gate: `bash talma_o6/check-platform.sh` on any supported host,
  unchanged.
- Gate artifacts: `talma_r2/check-step.sh`, 14108 lines, 797167 bytes, mode
  755, `bash -n` clean, sha256
  `3bc208b71e9b04caeb8b644463794140f95b96337fcd86fcbb51e153a277d312`;
  `talma_r2/test/decision_check.py`, 183 lines, 4841 bytes, mode 755, sha256
  `3245bf6ea68d0a3ac9c576b8d66cb9eae874bcf84aa38183dd86e760adca045f`;
  `talma_r2/test/ci_policy.py`, 105 lines, 3813 bytes, mode 755, sha256
  `5f7058dcd16c131c22fd659861df417a7a8e1c22c80d991ec615411a9b7034be`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `cc (Solus) 15.2.1
  20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; `ldd (Solus) 2.44`;
  `Python 3.14.11`.

## Frozen files and hashes

| file | sha256 |
|---|---|
| `talma_prereqs/NUMERIC-COMPARATOR.md` | `365e2cf5f0048b1786bd164e154c30047de80193cd4e03f6999c09195ab5abb8` |
| `talma_r2/PROPOSAL.md` | `155ca1baf62d722ad71df19e077fae31a19de28f4cae0a41511d7269cba93f93` |
| `talma_r2/src/compiler.talma` | `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77` |
| `talma_r2/frozen.clif` | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| `talma_r2/test/decision_check.py` | `3245bf6ea68d0a3ac9c576b8d66cb9eae874bcf84aa38183dd86e760adca045f` |
| `talma_r2/test/ci_policy.py` | `5f7058dcd16c131c22fd659861df417a7a8e1c22c80d991ec615411a9b7034be` |
| `talma_r2/test/cmp_i64_props.talma` | `a736d3752ccb8127c5617d287a2f80f9fb3c047dacfc69aaed661c948ec95cdd` |
| `talma_r2/test/cmp_bytes_props.talma` | `8ccec3e034be2f54da6aaa649b5a33d22cd41678853b1a0fe461b802127ebb8d` |
| `talma_r2/test/cmp_bytes_trap_neg_a.talma` | `16963a6456db8601d5dda83bbb57953fc893ac3e8cee83a28370df8b1d78bd07` |
| `talma_r2/test/cmp_bytes_trap_neg_b.talma` | `9ed9daf580f80cabdea30fe20fde4403a9a551a4de25361fccc132c9327e697b` |
| `talma_r2/test/cmp_bytes_trap_null_a.talma` | `22aa49426d5150d26a4d7d57bc4712f25eec20d287a0ad065f74170577396f18` |
| `talma_r2/test/cmp_bytes_trap_null_b.talma` | `5d31340686925a8c4a6bdbf53b480d72598925f131db000158d59308116a22d6` |
| `talma_r2/test/cmp_string_props.talma` | `35cbf8f36ae242425882d93ba2c61ecfbccb24dba895c0a8493c9256b730ca35` |
| `talma_r2/test/sort_props.talma` | `79ddac9841f752c0298b098c54552cd488514a7037f01f3c30cfb70a7c570b20` |
| `talma_r2/test/map_props.talma` | `a6084eda6e9833d2dedd0db32ff3c5516cfe5d2ae4792c84bf0fd0fa3ff4aa0f` |
| `talma_r2/test/set_props.talma` | `6c36104ce32544024f8f13963c1cd4ebecd1c31b1d4e3815c0eaaff40647cd4e` |
| `talma_r2/test/malformed_cmp_props.talma` | `36272beebb4bb55ad15266d67956f72746b8586c87abdcdb698141ee84ea3d1f` |
| `talma_r1/check-step.sh` | `c424e60765ea1a6a40c01e93bdeb9481f7f27bb8f78bbdac56e970fec74524f6` |
| `talma_r1/FREEZE_READINESS.md` | `2c5b96fc26cee723a548a17b098e26db4bd0dfc43dc22f0f30c51c8e7dadc65c` |
| `talma_r1/frozen.clif` | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| `talma_r1/PROPOSAL.md` | `569fb7d3d63ded9a1dd9dd7494ab3c54005216891f9ca0075a0095ad529e5798` |
| `talma_r1/src/compiler.talma` | `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77` |
| `talma_r1/test/ci_policy.py` | `e6c4a0150eb7e1129c6cd7e8c0a3be8b33ca6b92b4f82c1d6f6c916e0f227fa0` |
| `talma_r1/test/old_roots_manifest.tsv` | `edd6e1b5819c3c036117ddb158c0fa0be5e8c19b4ceaf27e6e518236f8ebcd72` |
| `talma_r1/test/registry_check.py` | `b753e8774785ac66fddc1a015ba78501d9adbf941c57c9c46540d316dfe04b29` |
| `talma_prereqs/ARC-PROPOSAL.md` | `cc7fee881ed072b7ffa6531204f461ed3ab2b6c144a97ace38cf84fade09d6a3` |
| `talma_prereqs/POLICY.md` | `d5684134a186fa8a7808185c944d192045efde33768720980cec2f166c0e43c6` |
| `talma_prereqs/STRUCTURE-REGISTRY.md` | `fc86c1965dbe8c236f179d2657c6e684ed622c0573a577febd704a3da1ee490c` |
| `talma_prereqs/lib/std/pre/README.md` | `8700ddb9488cdfcb3dbf509c43586a6fa30e43d83d38b379c175c2f4d0e6fd40` |

The old-root manifest `talma_r1/test/old_roots_manifest.tsv` pins the exact
file sets and hashes for `talma_stdlib/lib/std/` (8 files),
`talma_collections/lib/std/` (10 files), `talma_platform/` (14 files), and the
staged proposal (33 entries total). The o6 fixture hash list keeps all seven o6
hashes and the r1 `ci_policy.py` hash unchanged and adds the r2 `ci_policy.py`
hash. The r1 `R1_HASHES` list stays unchanged.

## Exact inherited adaptations in `talma_r2/check-step.sh`

Compared with `talma_r1/check-step.sh`, these are the only inherited changes;
every other inherited assertion, hash list, old-root list, policy block,
model-corpus call, and fixture is unchanged. The appended R2 block starts at
line 13712.

1. Header paths and labels:
   - line 48: `SRC="$ROOT/talma_r1/src/compiler.talma"` ->
     `SRC="$ROOT/talma_r2/src/compiler.talma"`.
   - line 49: `PARENT_FROZEN="$ROOT/talma_o6/frozen.clif"` ->
     `PARENT_FROZEN="$ROOT/talma_r1/frozen.clif"`.
   - line 63 banner:
     `talma_r1 step check (structure/mutability policy, structure registry,
     and module-root decision; bootstrap from talma_o6/frozen.clif)` ->
     `talma_r2 step check (numeric/float model and comparator total order;
     bootstrap from talma_r1/frozen.clif)`.
   - line 70: `(1) build P (o6) from talma_o6/frozen.clif` ->
     `(1) build P (r1) from talma_r1/frozen.clif`.
   - line 71: assembler fail message `talma_o6/frozen.clif` ->
     `talma_r1/frozen.clif`.
   - line 75: `(2) P (o6) emits r1 source -> clif_A` ->
     `(2) P (r1) emits r2 source -> clif_A`.
   - line 80: `(3) build A (r1) from clif_A` ->
     `(3) build A (r2) from clif_A`.
   - line 85: `(4) A (r1) emits r1 source -> clif_B` ->
     `(4) A (r2) emits r2 source -> clif_B`.
   - line 92 gate (5) same expectation now names r2 and unchanged from r1;
     line 94 gate (5) differ message changes `changed o6 emit path` to
     `changed r1 emit path`.
   - line 97: `(6) build B (r1) from clif_B` ->
     `(6) build B (r2) from clif_B`.
   - line 102: `(7) B (r1) emits r1 source -> clif_C` ->
     `(7) B (r2) emits r2 source -> clif_C`.
2. Thirty-seven seed comparison lines retargeted from
   `$ROOT/talma_r1/frozen.clif` to `$ROOT/talma_r2/frozen.clif`:
   - 19 frozen-seed comparisons against `$SCRATCH/clif_B`: lines 3031 (M1i),
     3344 (M2c), 3518 (M3c), 4111 (M4e), 4374 (M5c), 4733 (M6c), 5274 (M7c),
     5826 (M8c), 6174 (C1d), 6535 (C2d), 6923 (C3d), 7296 (C4d), 7678 (C5d),
     8158 (C6d), 8668 (C7d), 9425 (O1d), 10277 (O2d), 11078 (O3d), 11863
     (O4d).
   - 18 self-reproduction comparisons: lines 3352 (M2c), 3545 (M3c), 4128
     (M4e), 4391 (M5c), 4750 (M6c), 5291 (M7c), 5843 (M8c), 6194 (C1d), 6576
     (C2d), 6965 (C3d), 7341 (C4d), 7724 (C5d), 8205 (C6d), 8716 (C7d), 9481
     (O1d), 10335 (O2d), 11138 (O3d), 11924 (O4d).
   - `O5SEED` at line 11959, `O6SEED` at line 13149, and `R1SEED` at line
     13385 stay on their tiers; the `R1SEED` assignment and r1 hash pins are
     unchanged.
3. Inherited O5d and R1e current-doc/current-gate retargets:
   - O5d: lines 13118, 13119, 13121, 13122-13123, and 13124-13125 retarget
     README gate/seed, BENCHMARKS, PERFORMANCE_DISCIPLINE, and CI checks from
     r1 to r2; line 13120 keeps the README `linux-glibc-aarch64` check.
     Lines 13134-13136 add the negative check that CI does not carry
     `bash talma_r1/check-step.sh`; the o4, o5, and o6 negative checks stay
     unchanged.
   - R1e: lines 13667-13668 retarget README gate/seed checks to r2; line
     13669 keeps `linux-glibc-aarch64`; lines 13670-13671 keep the
     `POLICY.md` and `STRUCTURE-REGISTRY.md` README pointers; line 13672
     retargets BENCHMARKS to r2; lines 13673-13674 retarget
     PERFORMANCE_DISCIPLINE to r2 and line 13676 keeps the o6 platform gate
     check; lines 13677-13680 retarget BACKEND_ASSEMBLER_NOTE gate/seed to
     r2; line 13681 retargets the CI gate check to r2 and line 13682 keeps
     the o6 platform gate check; lines 13686-13688 add the negative check
     that CI does not carry `bash talma_r1/check-step.sh`; lines 13689-13692
     retarget archive README to r2 and keep the `talma_prereqs/` workspace
     check. The R1 `R1_HASHES` list at lines 13697-13708 stays unchanged.
4. Inherited O6d CI policy adaptation:
   - line 13298 positive invocation, line 13302 parent before-failing
     invocation, and lines 13317, 13327, and 13337 fault invocations
     retarget from `talma_r1/test/ci_policy.py` to
     `talma_r2/test/ci_policy.py`.
   - line 13372 adds
     `5f7058dcd16c131c22fd659861df417a7a8e1c22c80d991ec615411a9b7034be talma_r2/test/ci_policy.py`
     to the inherited `O6_FIXTURE_HASHES` list after the unchanged r1
     `ci_policy.py` hash line 13371.
   - `talma_o6/test/parent/ci.yml`, `talma_o6/test/platform_policy.py`, O6a,
     O6b, and O6c checks stay unchanged.
5. Added R2 block lines 13712-14107 with R2a at 13750, R2b at 13794, R2c at
   13827, R2d at 13888, R2e at 13940, and R2f at 13999. The inherited o5,
   o6, and r1 executable and `bash -n` checks stay unchanged; R2f adds
   `talma_r2/check-step.sh`, `decision_check.py`, and `ci_policy.py`
   executable and `bash -n` checks.

## Fixture hashes and baseline snapshots

| file | sha256 |
|---|---|
| `talma_r2/test/decision_check.py` | `3245bf6ea68d0a3ac9c576b8d66cb9eae874bcf84aa38183dd86e760adca045f` |
| `talma_r2/test/ci_policy.py` | `5f7058dcd16c131c22fd659861df417a7a8e1c22c80d991ec615411a9b7034be` |
| `talma_r2/test/cmp_i64_props.talma` | `a736d3752ccb8127c5617d287a2f80f9fb3c047dacfc69aaed661c948ec95cdd` |
| `talma_r2/test/cmp_bytes_props.talma` | `8ccec3e034be2f54da6aaa649b5a33d22cd41678853b1a0fe461b802127ebb8d` |
| `talma_r2/test/cmp_bytes_trap_neg_a.talma` | `16963a6456db8601d5dda83bbb57953fc893ac3e8cee83a28370df8b1d78bd07` |
| `talma_r2/test/cmp_bytes_trap_neg_b.talma` | `9ed9daf580f80cabdea30fe20fde4403a9a551a4de25361fccc132c9327e697b` |
| `talma_r2/test/cmp_bytes_trap_null_a.talma` | `22aa49426d5150d26a4d7d57bc4712f25eec20d287a0ad065f74170577396f18` |
| `talma_r2/test/cmp_bytes_trap_null_b.talma` | `5d31340686925a8c4a6bdbf53b480d72598925f131db000158d59308116a22d6` |
| `talma_r2/test/cmp_string_props.talma` | `35cbf8f36ae242425882d93ba2c61ecfbccb24dba895c0a8493c9256b730ca35` |
| `talma_r2/test/sort_props.talma` | `79ddac9841f752c0298b098c54552cd488514a7037f01f3c30cfb70a7c570b20` |
| `talma_r2/test/map_props.talma` | `a6084eda6e9833d2dedd0db32ff3c5516cfe5d2ae4792c84bf0fd0fa3ff4aa0f` |
| `talma_r2/test/set_props.talma` | `6c36104ce32544024f8f13963c1cd4ebecd1c31b1d4e3815c0eaaff40647cd4e` |
| `talma_r2/test/malformed_cmp_props.talma` | `36272beebb4bb55ad15266d67956f72746b8586c87abdcdb698141ee84ea3d1f` |

## Fire-on-fault evidence table

All scratch mutations use a match-nonempty sed copy or a scratch path set; the
real old roots, comparator modules, fixtures, decision record, policy,
registry, manifest, marker, proposal, and r1 records are not modified.

| arm | mechanism | required failure | observed |
|---|---|---|---|
| R2 source/seed identity | `cmp -s` against r1 copies, size and sha256 | mismatch exits nonzero | identity, size, hashes, gate (5)/(8) fixed point passed |
| R2 seed self-reproduction | `B` emits `R2SRC`, `cmp -s` with seed | mismatch exits nonzero | B emit matched seed and self-reproduction |
| R2 source mutation | sed renames `main` definition to `mainMut` | `cmp -s` detects mutated copy | sed changed `main` to `mainMut`; `cmp -s` detected the copy |
| R2 seed mutation | sed renames `%main(i32, i64)` to `%mainMut(i32, i64)` | `cmp -s` detects mutated copy | sed changed `%main` to `%mainMut`; `cmp -s` detected the copy |
| R2b decision axiom | sed removes `irreflexivity` token | validator fails missing required token | validator failed missing required token `irreflexivity` |
| R2b decision option | sed removes selected option (a) statement | validator fails missing selected option | validator failed missing selected option statement |
| R2b decision float statement | sed changes the no-float/no-operation statement | validator fails option (a) statement | validator failed option (a) missing required no-float/boundary statement |
| R2b decision falsifier | sed removes `falsifier` tokens | validator fails missing section/token | validator failed missing required section `## 9. Evidence and falsifiers` |
| R2b decision field | sed removes `talma_r10` registry consolidation | validator fails missing token | validator failed missing required token `talma_r10` |
| R2c comparator `cmpI64` order | scratch `compare.talma` flips `icmpLt` to `icmpGt` | `cmp_i64_props` fails | fixture exited nonzero under mutation |
| R2c comparator `cmpI64` equality | scratch `compare.talma` returns 0 for the first `-1` branch | `cmp_i64_props` fails | fixture exited nonzero under mutation |
| R2c sort comparator branch | scratch `sort.talma` flips `(icmpGt vb vr)` to `icmpLt` | `sort_props` fails | fixture exited nonzero under mutation |
| R2c map equal-key branch | scratch `map.talma` changes `mapInsertGo` `icmpGt c 0` to `icmpGe c 0` | `map_props` fails duplicate count | fixture exited nonzero under mutation |
| R2c set equal-key branch | scratch `set.talma` changes `setContains` `icmpGt c 0` to `icmpGe c 0` | `set_props` fails membership/duplicate check | fixture exited nonzero under mutation |
| R2e inconsistent comparator fixture | scratch `cmp_i64_props` replaces `(cmpI64 a b)` with `(if (icmpEq a b) 0 -1)` | property check fails | fixture exited nonzero under mutation |
| R2e malformed sort sign-only fixture | scratch `sort_props` swaps sign-only `-2` and `2` branches | ordered output check fails | fixture exited nonzero under mutation |
| R2e malformed map/set comparator fixture | scratch `malformed_cmp_props` changes equal result 0 to 1 | equal-key boundary check fails | fixture exited nonzero under mutation |
| R2e CI stale gate | scratch CI replaces r2 gate line with `bash talma_r1/check-step.sh` | r2 `ci_policy.py` fails | policy failed with `CI POLICY FAIL` |
| R2d before-failing | parent-like scratch path set lacks NUMERIC-COMPARATOR.md, r2 gate/validators/fixtures, and r1 tree lacks r2 paths | presence check nonzero with `R2 PRESENCE FAIL`; decision validator nonzero with missing record | presence check and decision validator failed with diagnostics |
| Inherited marker, platform, closure, CI, policy/registry, and target-naming faults | unchanged from `talma_r1/check-step.sh` | unchanged inherited failures | unchanged inherited arms passed |

## Before-failing parent evidence

The parent `talma_r1` tree has no `talma_r1/NUMERIC-COMPARATOR.md`, no
`talma_r1/test/decision_check.py`, and none of the r2 fixture files. Its
`check-step.sh` carries no R2 block. R2d checks those absences and runs the
presence check against a scratch parent-like path set with the r2 paths
absent; the check exits nonzero with `R2 PRESENCE FAIL` diagnostics, and
`decision_check.py` fails with `DECISION CHECK FAIL: missing decision record`.
The inherited R1c before-failing arm and O6 parent-CI before-failing arm stay
unchanged and pass.

## Old-root preservation evidence

The old-root manifest `talma_r1/test/old_roots_manifest.tsv` records the exact
file sets and `sha256` values for `talma_stdlib/lib/std/` (8 files),
`talma_collections/lib/std/` (10 files), `talma_platform/` (14 files), and the
staged `talma_prereqs/ARC-PROPOSAL.md` (33 entries). R2f checks all 33 entries
against the real tree; R1b validates the real manifest; R1d mutates scratch
manifest copies for hash and list drift and requires failure. The inherited
O5a/O5d hash and exact-list checks stay green and unchanged. No `.talma`
module exists under `talma_prereqs/lib/`, and the r1, policy, registry,
marker, proposal, and old-root pins are unchanged.

## Derived complexity and measurement status

All bounds in `talma_prereqs/NUMERIC-COMPARATOR.md` §7 are derived from the
pinned module source and kept separate from fixture correctness results:
`cmpI64` is `O(1)`; `cmpBytes` and `cmpString` are `O(min(len))` worst case
with one byte pair per iteration; `sortI64` and `sortBy` are `O(n log n)` with
comparator calls; `map` and `set` operations are `O(log n)` comparator calls
under the AVL contract. Each derived bound carries a falsifier in the record.

`talma_r2` is a decision and probe tier. It changes no runtime or
compiler-pass complexity; the compiler source and seed are byte-identical to
`talma_r1`, so no compile-time scaling set applies and no runtime benchmark
row is added. It makes no performance claim. No float implementation exists,
no float type or operation is added, and the item 5 parsing/formatting
boundary and `talma_r9` trigger are recorded in the decision record. The gate
checks the fixed point gate (5) and gate (8), the inherited model corpus, the
o6 platform gate, the inherited closure checks, the adapted CI policy, and
the r2 fixtures and validator.

## Gate and CI evidence

Local x86_64 gates:

```
$ time bash assembler/check-step.sh
assembler checks passed
real 0m32.09s
$ time bash talma_r2/check-step.sh
all checks passed (.clif size: 1111902 bytes)
real 2m33.37s
```

The `talma_r2/check-step.sh` exit was 0, wall time 2m33.37s, final line
`all checks passed (.clif size: 1111902 bytes)`, gate (5) reported
`same (EXPECTED for r2 — compiler source and no-flag emission unchanged from
r1; parent==child fixed point on the same source)`, and the model-corpus line
was
`(s1-model) talma_strings/model/run.sh: exit 0, six PASS, three rule-drops caught`.
The R2 evidence lines were:

```
(R2a) r2/r1 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b, source sha256 f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77, self-reproduction, zero marker/prelude, no top-level use/export, source/seed mutations detected ok
(R2b) DECISION CHECK OK: .../talma_prereqs/NUMERIC-COMPARATOR.md (22997 bytes, option=a)
(R2b) decision record validated; axiom/option/float/falsifier/field mutations rejected; sha256 365e2cf5f0048b1786bd164e154c30047de80193cd4e03f6999c09195ab5abb8
(R2c) 7 property fixtures exit 0 under pinned roots and 4 GB compile cap; 4 trap fixtures exit 136; no new module under talma_prereqs/lib
(R2d before-failing) DECISION CHECK FAIL: missing decision record: .../r2_parent/talma_prereqs/NUMERIC-COMPARATOR.md
(R2d) r1 tree lacks r2 decision/fixtures/validator; parent-like presence check nonzero: R2 PRESENCE FAIL: missing talma_prereqs/NUMERIC-COMPARATOR.md R2 PRESENCE FAIL: missing talma_r2/check-step.sh
(R2e fault cmp_i64_flip) fixture failed rc=1 under mutation
(R2e fault cmp_i64_zero) fixture failed rc=1 under mutation
(R2e fault sort_swap) fixture failed rc=1 under mutation
(R2e fault map_eq) fixture failed rc=1 under mutation
(R2e fault set_eq) fixture failed rc=1 under mutation
(R2e fixture fault inconsistent) fixture failed rc=1 under mutation
(R2e fixture fault malformed_sort) fixture failed rc=1 under mutation
(R2e fixture fault malformed_equal) fixture failed rc=1 under mutation
(R2e) compare/sort/map/set scratch-module mutations and inconsistent/malformed fixture mutations all fail on the r2 property fixtures
(R2f) r2 executable/bash -n, PROPOSAL/FREEZE tokens, README/BENCHMARKS/PERFORMANCE/BACKEND/TOOL_LANGUAGE/CI/archive tokens, r2 CI policy positive and stale-gate fault, 33-entry old-root manifest, pinned hashes (decision/proposal/source/seed/fixtures/validators/ci_policy/r1/prereqs) ok; no runtime/compiler-pass complexity change, no compile-time scaling set, no runtime benchmark row, no float implementation, no performance claim
```

CI (`.github/workflows/ci.yml`) has two active jobs: `check` on
`ubuntu-latest` runs Rust 1.99.1, assembler build, `bash
assembler/check-step.sh`, and `bash talma_r2/check-step.sh`;
`platform-arm64` on `ubuntu-24.04-arm` runs the same setup with `bash
talma_o6/check-platform.sh`. Both jobs are correctness gates with no
quiet-machine timing assertion.

## Findings disposition

No finding is deleted. Carried findings remain in
`talma_prereqs/ARC-PROPOSAL.md` §10 with their owners and triggers. The
`talma_r2` result resolves the comparator contract error finding for the named
key domains and records the numeric/float model statement with its falsifier
and item 5 or `talma_r9` trigger. The `vtFindByTag` cross-type tag collision
finding remains carried: the r2 fixtures that use `std/map` or `std/set` do
not combine them with `std/sort` in one root. No algorithm verdict, storage
contract, failure channel, view semantics, deep-stack strategy, or compiler
ownership decision is claimed settled.
