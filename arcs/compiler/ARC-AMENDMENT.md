# Compiler self-modularization ladder amendment: prerequisite tier `talma_l1`

**Status:** recorded amendment to `talma_compiler/ARC-PROPOSAL.md` §4.5, §4.6,
and the tier ladder. The approved proposal stays byte-identical at sha256
`b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8` because
that hash is pinned in `talma_x1/X1_HASHES` and checked by the `talma_x1`
gate (`X1f`). This file carries the amendment instead of editing the approved
proposal.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and
the step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Measured defect at baseline `aabe566`

Baseline `main` at `aabe566dcf0379606f9b72164dc67a9a392e1d4f`, clean tree. The
parent compiler `P` was assembled and linked from `talma_x1/frozen.clif`
(1111902 bytes, sha256
`2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`).
Commands ran under `ulimit -c 0; ulimit -v 4000000; timeout 60`.

`(measured)` Minimal reproducer `(data Box (Box (x i64)))` plus
`(defn main () i32 0)` and `(extern "malloc" ((size i64)) ptr)` compiled with
`P` in file-root mode exited 1 with
`tier11: box.talma:1:12: duplicate local name: Box` (line number in the
minimal fixture depends on the extern line; the recorded run placed the data
form at line 2 and printed `box.talma:2:12: duplicate local name: Box`).

`(measured)` The unmodified single-file `talma_x1/src/compiler.talma` compiled
with `P` in file-root mode exited 1 with
`tier11: talma_x1/src/compiler.talma:642:4: duplicate local name: FnSig`; line
642 is the `(FnSig (params i64) (ret Type) (conv CallConv))` variant of the
`(data FnSig ...)` declaration at line 641.

`(measured)` The same `talma_x1/src/compiler.talma` compiled through stdin
exited 0 and its emit matched `talma_x1/frozen.clif` byte for byte (`cmp -s`
exit 0). Stdin mode skips `mlLoadProgram`, so the module loader is the only
difference between the two modes.

`(measured)` `(extern "malloc" ((size i64)) ptr)` plus
`(data Box (Box (x i64)))` compiled in stdin mode with the x1 seed exited 0 and
emitted 5649 bytes; the same fixture without the `malloc` extern segfaulted in
stdin mode (carried F3 data-without-malloc finding), so every loader fixture
declares the `malloc` extern.

`(measured)` The compiler source uses the same-name type/variant idiom in five
declarations: `FnSig` lines 641/642, `FnEntry` 644/645, `DataEntry` 647/648,
`DefnEntry` 692/693, and `Program` 700/701.

## Recorded m1 rule and single-file validity

`(measured)` `talma_m1/PROPOSAL.md` §3.3 records: "duplicate `defn`, `data`, or
`bytes` in one module fail with `duplicate local name` (`M1d`)." That rule
names two distinct top-level declarations sharing a name; it does not forbid a
variant name equal to its own data type name within one valid `data`
declaration. `talma_m1/PROPOSAL.md` §5 records the data export unit:
`mlCollectDataEntry` adds the type entry, then `mlCollectDataVariants` adds the
variant, constructor, tag, and accessor entries, all sharing the type's
original `(unitP, unitL)` key and module id; `mlExportDataUnit` publishes every
entry matching that key. No m1 rule requires the type entry and its own variant
entry to have different original names.

`(measured)` Single-file stdin mode accepts `(extern "malloc" ((size i64)) ptr)`
plus `(data Box (Box (x i64)))` and compiles it exit 0. File-root mode with the
same source and the same parent seed exits 1 with `duplicate local name: Box`.
The difference is the loader, not a recorded language restriction.

`(derived)` The defect is a module-loader defect. Premises: one valid `data`
declaration with a variant named like its type compiles in stdin mode; the same
syntax fails only through `mlLoadProgram`; `mlCollectDataEntry` and
`mlCollectDataVariants` add both entries to one flat local namespace; and
`mlAddLocal` rejects any duplicate original name without checking kind or unit.
Falsifier: a recorded m1 rule or single-file measurement rejects the same-name
type/variant declaration in isolation. No such rule or measurement was found.

## Loader cause and new rule

`(measured)` Baseline `mlAddLocal` (`talma_x1/src/compiler.talma:11052`) calls
`mlNsFind` (`:11041`) by original name only and dies with `mlErrDupLocal` on
any match. `mlCollectDataEntry` (`:11204`) adds the type entry first;
`mlCollectDataVariants` (`:11164`) adds the variant entry next. Both entries
share the module and unit key but have the same original name.

`(measured)` The loader also resolves names through one name-only lookup:
`mlResolveGlobal` (`:11377`) calls `mlNsFind`; `mlTargetIdentFor` (`:11776`)
calls `mlNsFind`; `mlRewriteVariantForm` (`:11831`) and `mlRewriteDataForm`
(`:11854`) use it for variant and type heads. Relaxing the duplicate check
without kind-aware lookup would return the first entry (the type, added first)
for variant and pattern positions, so the variant would be rewritten to the
`T$$...` target instead of the `V$$...` target.

The new rule in `talma_l1` is:

1. `mlAddLocal` allows a duplicate original name only when the existing entry
   and the new entry are a same-unit data type entry (kind 2) and its own
   variant entry (kind 3), with the same `unitMod` at entry offset 72, the
   variant's unit name equal to the type entry's original name, and no other
   same-name entry already in the namespace. The symmetric order is allowed
   defensively. Every other duplicate name keeps `duplicate local name`, and
   the `main` duplicate/reserved rules are unchanged.
2. `mlMergeEntryList` applies the same same-unit type/variant allowance for
   imported entries; every other import collision keeps
   `import name collides with local or earlier import`.
3. Resolution is context-aware: type positions use a type-preferring lookup
   that returns the first kind-2 name match if one exists, else the first name
   match; value positions use a value-preferring lookup that returns the first
   non-kind-2 name match if one exists, else the first name match. Type
   positions are type annotations and data declaration type heads; value
   positions are expressions, patterns, pattern binders, variant heads, `defn`
   names, `bytes` names, and `addrOf` names. `mlBuildExportMap` uses the
   type-preferring lookup so `(export T)` on a same-name type/variant resolves
   to the type entry and `mlExportDataUnit` publishes the whole unit.

`(derived)` The rule matches single-file semantics for the same-name
type/variant shape without extending single-file semantics. Falsifier: a
same-name type/variant declaration still fails in file-root mode, a genuine
duplicate (two defns, two data, defn plus data, two variants, a variant of
another type, or an import collision) is accepted, or type/pattern positions
resolve to the wrong entry target. The `talma_l1` gate checks all three with
positive, fault, and fire-on-fault arms.

`(measured)` Remaining single-file versus module difference carried as m1
module scope: single-file stdin mode also accepts a `defn` sharing a name with
a data type or variant, while the m1 loader's flat namespace rejects
`defn`/`data`/variant reuse with `duplicate local name` or `import name
collides with local or earlier import`. This amendment relaxes only the
same-unit type/own-variant pair; every other m1 module rejection keeps its
recorded diagnostic.

`(measured)` Generic same-name full usage was tested in single-file stdin mode
before adding a module fixture: `(data (BoxG A) (BoxG (x A)))` declaration
compiles, but a generic pattern `((BoxG i64 x) ...)` is rejected with
`wrong number of type arguments for generic type` and a generic accessor use
is rejected with `unknown function`. The module fixture is therefore omitted
rather than extending single-file semantics.

## Ladder amendment

`(derived)` Insert prerequisite tier `talma_l1` between `talma_x1` and
`talma_x2`. The baseline ladder had `talma_x2` leaf extraction starting from
`talma_x1/frozen.clif`; that seed rejects the modular tree's same-name data
declarations (`duplicate local name: FnSig` measured above), so a fixed loader
must exist in a seed before any modular bootstrap can run. One feature per tier
keeps the loader rule change separate from leaf extraction.

- `talma_l1` is a single-file compiler tier. Its source is the
  `talma_x1/src/compiler.talma` copy with the bounded loader rule above, and
  its seed is `talma_l1/frozen.clif`.
- `talma_l1`'s parent seed is `talma_x1/frozen.clif`.
- `talma_x2`'s parent seed becomes `talma_l1/frozen.clif`.
- The `talma_x2` through `talma_x7` rows keep their labels and module
  assignments from `talma_compiler/ARC-PROPOSAL.md` §4.6 unchanged.
- The approved `talma_compiler/ARC-PROPOSAL.md` stays byte-identical at
  `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8`; the
  ladder amendment lives in this durable record.

**Falsifier for the amendment.** A `talma_l1` seed still fails to compile the
file-root two-module `(data FnSig (FnSig ...))` fixture or
`talma_l1/src/compiler.talma` itself; a genuine duplicate is accepted; or the
approved `ARC-PROPOSAL.md` sha changes. `talma_l1/check-step.sh` L1a-L1f tests
the first two; `talma_l1/L1_HASHES` and inherited pins test the sha.

## Provenance and plan pointer

Provenance: the baseline measurements at `aabe566`, the recorded
`talma_x1/frozen.clif` rejection of same-name data declarations on the modular
tree (`duplicate local name: FnSig`), and the `talma_l1` records
(`talma_l1/PROPOSAL.md`, `talma_l1/FREEZE_READINESS.md`,
`talma_l1/check-step.sh`, `talma_l1/test/l1_check.py`).

Plan pointer: `docs/TOOL_LANGUAGE_PLAN.md`, cross-cutting arc "Compiler
self-modularization" and the working principles / documentation rules.
