# talma_l1 proposal: module loader same-name type/variant fix

As-built proposal for the prerequisite tier `talma_l1` inserted between
`talma_x1` and `talma_x2` by `talma_compiler/ARC-AMENDMENT.md`. The baseline
is `main` at `aabe566dcf0379606f9b72164dc67a9a392e1d4f`, clean tree, with
`talma_x1` as the parent tier. The baseline tree has no `talma_l1/` directory
and no `talma_compiler/ARC-AMENDMENT.md`.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier. Tier evidence is recorded in
`talma_l1/FREEZE_READINESS.md`; the ladder amendment is
`talma_compiler/ARC-AMENDMENT.md`; the approved arc plan is
`talma_compiler/ARC-PROPOSAL.md` (sha256
`b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8`).

## Scope and baseline

`(measured)` The parent source `talma_x1/src/compiler.talma` is 12208 lines,
629075 bytes, sha256
`f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`; the parent
seed `talma_x1/frozen.clif` is 1111902 bytes, sha256
`2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`. The
baseline gate `talma_x1/check-step.sh` is 17804 lines, 1065738 bytes, sha256
`4bc55f038b81ddb242eaf5833482479f85ac358b4c43b1ce45fe9649cad947c4`.

`(measured)` At baseline, the x1 seed in file-root mode rejects
`(data Box (Box (x i64)))` with `duplicate local name: Box` and rejects
`talma_x1/src/compiler.talma` with
`talma_x1/src/compiler.talma:642:4: duplicate local name: FnSig`; the same
source compiles through stdin exit 0 and reproduces `talma_x1/frozen.clif`
byte for byte. The same-name declaration with a `malloc` extern compiles in
stdin mode exit 0.

Scope as built: `talma_l1/{src/compiler.talma,frozen.clif,PROPOSAL.md,FREEZE_READINESS.md,L1_HASHES,check-step.sh}`,
`talma_l1/test/{ci_policy.py,l1_check.py}`, the committed fixtures under
`talma_l1/test/modsame/` (including `manifest.tsv`),
`talma_compiler/ARC-AMENDMENT.md`, `.github/workflows/ci.yml`, `README.md`,
`BENCHMARKS.md`, `archive/README.md`, `docs/PERFORMANCE_DISCIPLINE.md`,
`docs/BACKEND_ASSEMBLER_NOTE.md`, and `docs/TOOL_LANGUAGE_PLAN.md`.
`(measured)` `talma_x1/`, older tiers, `talma_prereqs/`,
`talma_compiler/ARC-PROPOSAL.md`, `STATE.md`, `docs/history/`, archive
contents other than `archive/README.md`, `assembler/`, `talma_build.sh`, and
`talma_benchmarks/` are unchanged. No `talma_x2` through `talma_x7` directory
exists.

## Defect classification and rule change

`(measured)` The m1 §3.3 duplicate rule names two distinct top-level
declarations sharing a name; it does not forbid a variant equal to its own
data type name. Single-file stdin mode accepts the shape. The failure is a
loader defect: `mlAddLocal` rejects duplicate original names by name only, and
`mlResolveGlobal`/`mlTargetIdentFor` resolve type and value positions through
one name-only lookup.

The loader fix in `talma_l1/src/compiler.talma` is bounded to listed loader
functions and new kind-aware helpers:

- Same-unit type/own-variant pair is allowed in `mlAddLocal` and
  `mlMergeEntryList` only when the namespace has no other same-name entry.
  Every other duplicate keeps `duplicate local name` or `import name collides
  with local or earlier import`; the `main` rules are unchanged.
- Type positions use a type-preferring lookup and value positions use a
  value-preferring lookup, each falling back to the first name match when no
  preferred-kind match exists. `mlBuildExportMap` uses the type-preferring
  lookup for export-unit resolution. `mlRewritePatternBinders` and
  `mlRewritePattern` take the type-parameter count from the value lookup.
- `mlCollectDataEntry`, `mlCollectDataVariants`, `mlExportDataUnit`,
  `mlExportFind`, `mlAddExportEntry`, the `mlOther*Has*` helpers,
  `mlListHasPair`, `mlNsFind`, `mlNsFindList`, and all non-loader functions are
  unchanged. All 42 inherited source sed literals remain matching nonempty; the two
  literals textually inside changed functions (`mlAddLocal` main guard and
  `mlMergeEntryList` collision guard) are preserved byte-for-byte on their
  original lines, and the inherited call-site literals are preserved because
  the kind-aware helpers leave the original call lines intact.

`(measured)` `talma_l1/src/compiler.talma` is 12282 lines, 632261 bytes, sha256
`4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`; the new
seed `talma_l1/frozen.clif` is 1120553 bytes, sha256
`b5ee717ca4faef4ebc0cb1f616c709446e05f053aaf975413bfaacc07399c024` (8651
bytes larger than the x1 seed, not byte-identical to earlier seeds). The
emitted CLIF has 1133 `^function %` declarations (1124 in the x1 seed plus 9
added helper declarations); `grep -c 'function %'` reports 1134 (the x1 count
1125 includes the `clFnPct` data literal). Zero prelude/marker functions and
no top-level `use`/`export` forms are present.

## Gate plan as built

`talma_l1/check-step.sh` copies the `talma_x1/check-step.sh` body with the
documented header, current-seed, old-tier clif_B, doc/CI, validator-invocation,
and ledger-scan adaptations and appends L1a-L1f before the final size line.
The bootstrap chain builds parent P (x1) from `talma_x1/frozen.clif`; P emits
the l1 source to `clif_A`; A emits to `clif_B`; B emits to `clif_C`; gate (5)
reports whether `clif_A == clif_B` as a signal (expected same) and gate (8) is
the hard fixed point `clif_B == clif_C`. The gate is correctness-only and
carries no wall-clock timing assertion.

- **L1a:** exact sorted `talma_l1/` file list; x1 source/seed/gate and
  `ARC-PROPOSAL.md` unchanged; `l1_check.py` prints `L1 CHECK OK`; fixed point
  (5)/(8); self-reproduction to `talma_l1/frozen.clif`; new seed size/sha256;
  emitted function counts; zero prelude/marker; no top-level module form;
  selector stdin emit equality between x1 and l1 seeds on a committed fixture;
  12 old-tier source self-emit reproductions compared to old seeds; source and
  seed mutation arms with match-nonempty detection; validator executables;
  `L1_HASHES` row count.
- **L1b:** positive file-root compile/link/run for the single-file
  `(data Box (Box ...))` fixture, the two-module `(data FnSig (FnSig ...))` tree
  with `-I`, and the re-export tree, each exit 0 with output `ok`; generic
  same-name full usage measured as rejected by single-file stdin mode and
  module fixture omitted; file-root compile of `talma_l1/src/compiler.talma`
  itself with the l1 seed, assembler/link, `T$$compiler$$FnSig` and
  `V$$compiler$$FnSig` targets plus constructor/accessor functions present,
  and the resulting binary compiles and runs the single-file fixture exit 0
  output `ok`.
- **L1c:** seven genuine-duplicate fault fixtures (two defns, two data, defn
  plus data, two variants, variant of another type, variant import collision,
  defn plus imported type) each rejected with its recorded diagnostic; the four
  inherited M1d duplicate fixtures also checked green.
- **L1d:** four fire-on-fault loader-bound arms on scratch copies of the l1
  source (match-nonempty), each fault compiler built from the x1 seed through
  stdin with compile/assemble/link success, the required failure observed, and
  the unfaulted l1 compiler passing the same fixture: (i) revert `mlAddLocal`
  allowance, (ii) disable type/value discriminator, (iii) revert
  `mlMergeEntryList` allowance, (iv) remove `mlBuildExportMap` type-preferring
  lookup.
- **L1e:** before-failing parent arms: `talma_x1/` lacks `talma_l1/`, `modsame/`,
  `l1_check.py`, `ARC-AMENDMENT.md`, and the L1 block; parent-like scratch path
  set gives `L1 PRESENCE FAIL`; x1 seed rejects positive fixtures (a) and (b)
  with `duplicate local name: Box` and `duplicate local name: FnSig`; x1 gate
  carries no `talma_l1` references.
- **L1f:** docs/CI/archive/plan tokens; l1 CI policy positive and stale-x1-gate
  fault; 33 old-root hashes; `PRE ROOT CHECK OK`; 11 frozen prerequisite
  record hashes; unchanged `CLOSURE CHECK OK` output; r10/r8/r7/x1 gate facts;
  `L1_HASHES` and FREEZE pin table with self-pin note; no new `.talma` under
  `talma_prereqs/lib/`; no performance claim and no timing assertion in
  non-comment gate lines.

**Falsifier for the gate plan.** A fixture shape or fault fixture passes with
the wrong result, a parent x1 seed accepts a positive fixture, a fault arm
does not fail after fault compiler build, an inherited assertion is weakened
or deleted, a pinned hash differs, or the gate carries a wall-clock timing
assertion.

## Non-claims

`talma_l1` is a single-file compiler loader-fix tier. It makes no language
feature change, no leaf extraction, no modular files, no new `.talma` module
under `talma_prereqs/lib/`, no performance claim, and no runtime benchmark row;
the gate is correctness-only with no quiet-machine timing assertion. No item
4, item 5, item 6, phase-2 tool implementation, or phase-2 tool benchmark is
included. `talma_compiler/ARC-PROPOSAL.md` is read-only; the ladder amendment
is in `talma_compiler/ARC-AMENDMENT.md`. Carried m1 module scope (single-file
accepts `defn` sharing a type/variant name while the module loader still
rejects cross-declaration reuse) is recorded as a carried note, not weakened.
`STATE.md` is merge-maintained and not edited.
