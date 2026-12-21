# talma_r1 freeze-readiness: policy, registry, and module-root decision

Built from the `talma_o6` seed, with inherited c1-c7, O1a-O6d gates and the
model corpus green on the x86_64 host. This is the as-built record for
`talma_r1/PROPOSAL.md` and the `talma_r1` row of
`talma_prereqs/ARC-PROPOSAL.md` §8.2. The tier freezes the structure and
mutability policy, the structure registry contract and initial rows, and the
prerequisite module root and namespace decision. It changes no compiler,
library, assembler, driver, or platform behavior, and makes no performance
claim.

**Evidence labels.** A claim is measured when it names the command,
instrument, conditions, and output; derived when it names premises and the
step; hypothesis when it names the observation that would settle it;
provisional when it waits on a later tier. Load-bearing claims carry a
falsifier. The fire-on-fault table records each mutation mechanism and its
required failure.

- Source: `talma_r1/src/compiler.talma`, 12208 lines, 629075 bytes, sha256
  `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`,
  byte-identical to `talma_o6/src/compiler.talma` (`cmp -s` exit 0).
- Frozen seed: `talma_r1/frozen.clif`, 1111902 bytes, sha256
  `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`,
  byte-identical to `talma_o6/frozen.clif` (`cmp -s` exit 0); parent seed
  `talma_o6/frozen.clif` has the same size and hash.
- Staged proposal: `talma_prereqs/ARC-PROPOSAL.md`, sha256
  `cc7fee881ed072b7ffa6531204f461ed3ab2b6c144a97ace38cf84fade09d6a3`,
  unchanged from the staged baseline and pinned in the old-root manifest and
  the R1 gate.
- Gate command: `bash talma_r1/check-step.sh` on the x86_64 host; final line
  `all checks passed (.clif size: 1111902 bytes)`.
- Platform gate: `bash talma_o6/check-platform.sh` on any supported host,
  unchanged.
- Gate artifacts: `talma_r1/check-step.sh`, 13705 lines, 773692 bytes, mode
  755, `bash -n` clean, sha256
  `c424e60765ea1a6a40c01e93bdeb9481f7f27bb8f78bbdac56e970fec74524f6`;
  `talma_r1/test/registry_check.py`, 573 lines, 21870 bytes, mode 755,
  `bash -n` not applicable, sha256
  `b753e8774785ac66fddc1a015ba78501d9adbf941c57c9c46540d316dfe04b29`;
  `talma_r1/test/ci_policy.py`, 3813 bytes, mode 755, sha256
  `e6c4a0150eb7e1129c6cd7e8c0a3be8b33ca6b92b4f82c1d6f6c916e0f227fa0`;
  `talma_r1/test/old_roots_manifest.tsv`, 33 entries, 3493 bytes, sha256
  `edd6e1b5819c3c036117ddb158c0fa0be5e8c19b4ceaf27e6e518236f8ebcd72`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `cc (Solus) 15.2.1
  20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; `ldd (Solus) 2.44`;
  `Python 3.14.11`.

## Frozen files and hashes

| file | sha256 |
|---|---|
| `talma_prereqs/POLICY.md` | `d5684134a186fa8a7808185c944d192045efde33768720980cec2f166c0e43c6` |
| `talma_prereqs/STRUCTURE-REGISTRY.md` | `fc86c1965dbe8c236f179d2657c6e684ed622c0573a577febd704a3da1ee490c` |
| `talma_prereqs/lib/std/pre/README.md` | `8700ddb9488cdfcb3dbf509c43586a6fa30e43d83d38b379c175c2f4d0e6fd40` |
| `talma_prereqs/ARC-PROPOSAL.md` | `cc7fee881ed072b7ffa6531204f461ed3ab2b6c144a97ace38cf84fade09d6a3` |
| `talma_r1/PROPOSAL.md` | `569fb7d3d63ded9a1dd9dd7494ab3c54005216891f9ca0075a0095ad529e5798` |
| `talma_r1/src/compiler.talma` | `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77` |
| `talma_r1/frozen.clif` | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| `talma_r1/check-step.sh` | `c424e60765ea1a6a40c01e93bdeb9481f7f27bb8f78bbdac56e970fec74524f6` |
| `talma_r1/test/registry_check.py` | `b753e8774785ac66fddc1a015ba78501d9adbf941c57c9c46540d316dfe04b29` |
| `talma_r1/test/ci_policy.py` | `e6c4a0150eb7e1129c6cd7e8c0a3be8b33ca6b92b4f82c1d6f6c916e0f227fa0` |
| `talma_r1/test/old_roots_manifest.tsv` | `edd6e1b5819c3c036117ddb158c0fa0be5e8c19b4ceaf27e6e518236f8ebcd72` |

The manifest pins the exact file sets and hashes for the three old roots
(`talma_stdlib/lib/std/`, 8 files; `talma_collections/lib/std/`, 10 files;
`talma_platform/`, 14 files) and the staged proposal. The o6 fixture hash list
in `talma_o6/check-step.sh` is kept unchanged; the r1 `ci_policy.py` hash is
added to the inherited O6d fixture list and also pinned in the R1 block.

## Exact inherited adaptations in `talma_r1/check-step.sh`

Compared with `talma_o6/check-step.sh`, these are the only inherited changes;
every other inherited assertion, hash list, old-root list, policy block,
model-corpus call, and fixture is unchanged. The appended R1 block starts at
line 13375.

1. Header paths and labels:
   - line 48: `SRC="$ROOT/talma_o6/src/compiler.talma"` ->
     `SRC="$ROOT/talma_r1/src/compiler.talma"`.
   - line 49: `PARENT_FROZEN="$ROOT/talma_o5/frozen.clif"` ->
     `PARENT_FROZEN="$ROOT/talma_o6/frozen.clif"`.
   - line 63 banner:
     `talma_o6 step check (platform CI matrix and closure; bootstrap from
     talma_o5/frozen.clif)` ->
     `talma_r1 step check (structure/mutability policy, structure registry,
     and module-root decision; bootstrap from talma_o6/frozen.clif)`.
   - line 70: `(1) build P (o5) from talma_o5/frozen.clif` ->
     `(1) build P (o6) from talma_o6/frozen.clif`.
   - line 71: assembler fail message `talma_o5/frozen.clif` ->
     `talma_o6/frozen.clif`.
   - line 75: `(2) P (o5) emits o6 source -> clif_A` ->
     `(2) P (o6) emits r1 source -> clif_A`.
   - line 80: `(3) build A (o6) from clif_A` ->
     `(3) build A (r1) from clif_A`.
   - line 85: `(4) A (o6) emits o6 source -> clif_B` ->
     `(4) A (r1) emits r1 source -> clif_B`.
   - line 92 gate (5) info: same expectation now names r1 and unchanged from
     o6; compiler source and no-flag emission are identical.
   - line 94 gate (5) differ info: `changed o5 emit path` ->
     `changed o6 emit path`.
   - line 97: `(6) build B (o6) from clif_B` ->
     `(6) build B (r1) from clif_B`.
   - line 102: `(7) B (o6) emits o6 source -> clif_C` ->
     `(7) B (r1) emits r1 source -> clif_C`.
2. Thirty-seven seed comparison lines retargeted from
   `$ROOT/talma_o6/frozen.clif` to `$ROOT/talma_r1/frozen.clif`:
   - 19 frozen-seed comparisons against `$SCRATCH/clif_B`: lines 3031 (M1i),
     3344 (M2c), 3518 (M3c), 4111 (M4e), 4374 (M5c), 4733 (M6c), 5274 (M7c),
     5826 (M8c), 6174 (C1d), 6535 (C2d), 6923 (C3d), 7296 (C4d), 7678 (C5d),
     8158 (C6d), 8668 (C7d), 9425 (O1d), 10277 (O2d), 11078 (O3d), 11863
     (O4d).
   - 18 self-reproduction comparisons: lines 3352 (M2c), 3545 (M3c), 4128
     (M4e), 4391 (M5c), 4750 (M6c), 5291 (M7c), 5843 (M8c), 6194 (C1d), 6576
     (C2d), 6965 (C3d), 7341 (C4d), 7724 (C5d), 8205 (C6d), 8716 (C7d), 9481
     (O1d), 10335 (O2d), 11138 (O3d), 11924 (O4d).
   - `O5SEED` and `O6SEED` historical checks remain on `talma_o5` and
     `talma_o6`.
3. Inherited O5d current-doc/current-gate retargets:
   - line 13118: README `talma_r1/check-step.sh` check (message
     `missing r1 gate`).
   - line 13119: README `talma_r1/frozen.clif` check (message
     `missing r1 seed`).
   - line 13120: README `linux-glibc-aarch64` check unchanged.
   - line 13121: `BENCHMARKS.md` `talma_r1/check-step.sh` check.
   - line 13122-13123: `docs/PERFORMANCE_DISCIPLINE.md`
     `talma_r1/check-step.sh` check.
   - line 13124-13125: CI `bash talma_r1/check-step.sh` check.
   - lines 13132-13134: added negative check that CI does not carry
     `bash talma_o6/check-step.sh`; the existing o4 and o5 negative checks
     stay unchanged.
4. Inherited O6d CI policy adaptation:
   - line 13295 positive invocation: `python3 "$O6T/ci_policy.py" "$O6CI"` ->
     `python3 "$ROOT/talma_r1/test/ci_policy.py" "$O6CI"`.
   - line 13299 parent before-failing invocation: same script retarget to
     `talma_r1/test/ci_policy.py` on `$O6PARENTCI`.
   - lines 13314, 13324, 13334: the three CI sed-fault invocations retarget to
     `talma_r1/test/ci_policy.py`.
   - line 13368: added
     `e6c4a0150eb7e1129c6cd7e8c0a3be8b33ca6b92b4f82c1d6f6c916e0f227fa0 talma_r1/test/ci_policy.py`
     to the inherited `O6_FIXTURE_HASHES` list; all seven o6 fixture hashes
     stay unchanged.
   - `talma_o6/test/parent/ci.yml`, `talma_o6/test/platform_policy.py`, O6a,
     O6b, and O6c checks stay unchanged.
5. Added R1 executable check: `talma_r1/check-step.sh` executable and
   `bash -n` clean at R1e; the existing o5/o6 executable and `bash -n` checks
   stay unchanged.

## Fixture hashes and baseline snapshots

| file | sha256 |
|---|---|
| `talma_r1/test/registry_check.py` | `b753e8774785ac66fddc1a015ba78501d9adbf941c57c9c46540d316dfe04b29` |
| `talma_r1/test/ci_policy.py` | `e6c4a0150eb7e1129c6cd7e8c0a3be8b33ca6b92b4f82c1d6f6c916e0f227fa0` |
| `talma_r1/test/old_roots_manifest.tsv` | `edd6e1b5819c3c036117ddb158c0fa0be5e8c19b4ceaf27e6e518236f8ebcd72` |
| `talma_prereqs/POLICY.md` | `d5684134a186fa8a7808185c944d192045efde33768720980cec2f166c0e43c6` |
| `talma_prereqs/STRUCTURE-REGISTRY.md` | `fc86c1965dbe8c236f179d2657c6e684ed622c0573a577febd704a3da1ee490c` |
| `talma_prereqs/lib/std/pre/README.md` | `8700ddb9488cdfcb3dbf509c43586a6fa30e43d83d38b379c175c2f4d0e6fd40` |

## Fire-on-fault evidence table

All scratch mutations use a match-nonempty sed copy or a scratch path set;
the real old roots, policy, registry, manifest, marker, proposal, and fixtures
are not modified.

| arm | mechanism | required failure | observed |
|---|---|---|---|
| R1 source/seed identity | `cmp -s` against o6 copies, size and sha256 | mismatch exits nonzero | identity, size, hashes, and gate (5)/(8) fixed point passed |
| R1 seed self-reproduction | `B` emits `R1SRC`, `cmp -s` with seed | mismatch exits nonzero | B emit matched seed and self-reproduction |
| R1 source mutation | sed renames `main` definition to `mainMut` | `cmp -s` detects mutated copy | sed changed `main` to `mainMut`; `cmp -s` detected the copy |
| R1 seed mutation | sed renames `%main(i32, i64)` to `%mainMut(i32, i64)` | `cmp -s` detects mutated copy | sed changed `%main` to `%mainMut`; `cmp -s` detected the copy |
| R1c before-failing | parent-like scratch path set lacks policy, registry, marker, r1 gate, validator | validator exits nonzero with `REGISTRY CHECK FAIL` | validator failed with `missing policy` on scratch parent-like path set |
| R1d policy rule token | sed changes `Public collections are immutable by default.` | validator fails missing policy token | validator failed missing policy token `Public collections are immutable by default.` |
| R1d policy root/namespace | sed changes `std/pre/` to `std/legacy/` | validator fails missing policy root token | validator failed missing policy token `std/pre/` |
| R1d duplicate registry row | sed prints the `Array` row twice | validator fails duplicate structure | validator failed duplicate registry row structure `Array` |
| R1d duplicate public type | sed changes Buffer `type \`Buffer\`` to `type \`Array\`` | validator fails duplicate type name | validator failed duplicate public type declaration `Array` |
| R1d missing registry column | sed renames header column `role` to `purpose` | validator fails missing required column | validator failed missing required column `role` |
| R1d empty registry field | sed empties compare algorithm-verdict cell | validator fails empty field | validator failed empty field `algorithm verdict` in row `compare` |
| R1d missing old-root coverage | sed deletes `stdlib bytes` row | validator fails coverage for `stringToBytes` | validator failed coverage for `talma_stdlib/lib/std/bytes.talma: stringToBytes` |
| R1d Array freeze rule | sed changes `freeze rule: \`arrSet\`` to `note: \`arrSet\`` | validator fails exposed mutable freeze rule | validator failed exposed mutable row `Array` lacks explicit `freeze rule` |
| R1d Buffer mutability | sed changes Buffer `exposed mutable` to `mutable` | validator fails exposed mutable classification | validator failed Buffer row not marked exposed mutable |
| R1d old-root collision | validator run with new root set to `talma_stdlib/lib` | validator fails pinned old-root collision | validator failed new module root collision with `talma_stdlib/lib` |
| R1d module-name collision | scratch new root with `std/pre/map.talma` | validator fails namespace collision with `map` | validator failed namespace collision with existing `std` module `map` |
| R1d manifest hash drift | sed changes first manifest hash character | validator fails old-root hash drift | validator failed old-root hash drift for `talma_stdlib/lib/std/args.talma` |
| R1d manifest list drift | sed deletes `sys.talma` manifest row | validator fails old-root list drift | validator failed old-root list drift missing `talma_stdlib/lib/std/sys.talma` |
| R1d empty policy | scratch empty policy file | validator fails empty policy | validator failed empty policy |
| R1d missing registry | nonexistent registry path | validator fails missing registry | validator failed missing registry |
| R1d empty marker | scratch empty marker file | validator fails empty root marker | validator failed empty root marker |
| Inherited O5a/O5/O6 marker, platform, closure, CI, target-naming faults | unchanged from `talma_o6/check-step.sh` | unchanged inherited failures | unchanged inherited arms passed |

## Before-failing parent evidence

At baseline commit `a1aef8b52a6594e26f54e9192488b7f678926e5e`,
`talma_prereqs/` held only `ARC-PROPOSAL.md`, and `talma_r1/` did not exist:
`talma_prereqs/POLICY.md`, `talma_prereqs/STRUCTURE-REGISTRY.md`,
`talma_prereqs/lib/std/pre/README.md`, `talma_r1/check-step.sh`, and
`talma_r1/test/registry_check.py` were absent. The R1c arm runs the validator
against a scratch parent-like path set with those paths absent and requires
nonzero exit with `REGISTRY CHECK FAIL`.

## Old-root preservation evidence

The old-root manifest `talma_r1/test/old_roots_manifest.tsv` records the exact
file sets and `sha256` values for `talma_stdlib/lib/std/` (8 files),
`talma_collections/lib/std/` (10 files), `talma_platform/` (14 files), and the
staged `talma_prereqs/ARC-PROPOSAL.md`. R1b validates the real manifest; R1d
mutates scratch manifest copies for hash and list drift and requires failure.
The inherited O5a/O5d hash and exact-list checks stay green and unchanged.

## Gate and CI evidence

Local x86_64 gates:

```
$ time bash assembler/check-step.sh
assembler checks passed
real 0m32.314s
$ time bash talma_r1/check-step.sh
all checks passed (.clif size: 1111902 bytes)
real 2m32.692s
```

The `talma_r1/check-step.sh` exit was 0, wall time 2m32.692s, final line
`all checks passed (.clif size: 1111902 bytes)`, model-corpus line
`(s1-model) talma_strings/model/run.sh: exit 0, six PASS, three rule-drops caught`.
The R1 evidence lines were:

```
(R1a) r1/o6 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b, source sha256 f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77, self-reproduction, zero marker/prelude, no top-level use/export, source/seed mutations detected ok
(R1b) REGISTRY CHECK OK: policy=<repo>/talma_prereqs/POLICY.md (9254 bytes) registry=<repo>/talma_prereqs/STRUCTURE-REGISTRY.md (29 rows) modules=25 manifest=33 files new_root=<repo>/talma_prereqs/lib proposal=cc7fee881ed072b7ffa6531204f461ed3ab2b6c144a97ace38cf84fade09d6a3
(R1c before-failing) REGISTRY CHECK FAIL: missing policy: .../r1_parent/talma_prereqs/POLICY.md
(R1d) policy rule/root, duplicate row/type, missing/empty field, missing coverage, Array freeze, Buffer mutability, old-root/namespace collision, manifest hash/list drift, empty policy, missing registry, empty marker ok
(R1e) r1 executable/bash -n, PROPOSAL/FREEZE tokens, README/BENCHMARKS/PERFORMANCE/BACKEND/CI/archive tokens, pinned hashes (policy/registry/marker/proposal/source/seed/tests) ok
```

CI run `50569629313` on functional head
`4db8dc73046885bb5e0d07807c2db2b027f8b457`, URL
`https://github.com/hakimjonas/talma/actions/runs/50569629313`:

| job | runner label | result | started | completed | duration |
|---|---|---|---|---|---|
| `check` | `ubuntu-latest` | success | 2026-12-20T02:18:47Z | 2026-12-20T02:30:05Z | 11m18s |
| `platform-arm64` | `ubuntu-24.04-arm` | success | 2026-12-20T02:18:45Z | 2026-12-20T02:21:25Z | 2m40s |

Both jobs passed. The final docs and evidence update reruns CI for the reported
PR head.

## Measurement and non-claims

`talma_r1` is a decision, policy, and registry tier. It changes no runtime or
compiler-pass complexity; the compiler source and seed are byte-identical to
`talma_o6`, so no compile-time scaling set applies and no runtime benchmark
row is added. It makes no performance claim. The gate checks the fixed point
gate (5) and gate (8), the inherited model corpus, the o6 platform gate, the
inherited closure checks, and the adapted CI policy. A proxy `bdu` or `bjq`
workload remains a measurement plan in `talma_prereqs/ARC-PROPOSAL.md` §6 and
is not a phase-2 tool benchmark.

## Findings disposition

No finding is deleted. Carried findings remain in
`talma_prereqs/ARC-PROPOSAL.md` §10 with their owners and triggers. The
`talma_r1` result adds no compiler or runtime finding; it freezes the policy,
policy classification, registry contract and rows, root/namespace decision,
and the old-root pins. Algorithm verdicts, storage contracts, failure
channels, view semantics, numeric or float models, deep-stack strategies, and
compiler ownership decisions remain assigned to later tiers.
