# talma_tier6 — bulk `(data ...)` dogfood

T6 introduces nothing new. It exercises T5c's `(data ...)` form on the
seven hand-rolled types still present after T5c's Token dogfood: Surface,
Term, FnSig, FnEntry, DataEntry, DefnEntry, Unit. The language T6 accepts
is identical to the language T5c accepted; T5c's binary already parses
`(data ...)` declarations, so T6 has no bridge directory.

> **Status:** frozen.

## What landed

The seven hand-rolled type-fragment groups in `talma_tier5c/src/compiler.talma`
became seven `(data ...)` declarations in `src/compiler.talma`:

```
(data Surface
  (SInt      (line i64) (col i64) (value i64))
  (SIdent    (line i64) (col i64) (ptr i64) (len i64))
  (SString   (line i64) (col i64) (ptr i64) (len i64))
  (SByteList (line i64) (col i64) (ptr i64) (len i64))
  (SList     (line i64) (col i64) (items i64) (count i64)))

(data Term
  (TLitInt   (value i64))
  (TVar      (np i64) (nl i64))
  (TLet      (np i64) (nl i64) (val i64) (body i64))
  ; ... 8 more variants
  (TBuiltin  (np i64) (nl i64) (args i64) (n i64)))

(data FnSig      (FnSig (params i64) (ret i64) (conv i64)))
(data FnEntry    (FnEntry (np i64) (nl i64) (sig i64) (isExtern i64)))
(data DataEntry  (DataEntry (np i64) (nl i64) (bp i64) (bl i64) (isExtern i64)))
(data DefnEntry  (DefnEntry (np i64) (nl i64) (body i64)))
(data Unit       (Unit (fns i64) (data i64) (defns i64)))
```

The desugarer (unchanged from T5c) synthesizes per-variant tag accessors,
constructors, and per-field accessors for each. Hand-rolled equivalents
are deleted; consumers were rewritten to use the synthesized names.

## What stayed hand-rolled

Three type-shapes stayed hand-rolled because they fall outside T6's scope:

- **`Param`, `caseCell`** — emit-internal aggregates whose conversion
  would manufacture churn for no information win.
- **`pp` (parser pair), `nameref`, `emitCtx`, `cwriter`, `eenv`** —
  internal tuple shapes that aren't part of the "language data model"
  the brief enumerated. Out of scope for T6.
- **`CoreType`, `CallConv`** — referenced as tags only; never constructed
  via a hand-rolled constructor or read field-by-field. A `(data ...)`
  declaration would manufacture unused boilerplate.

Conversion of any of these is a future-tier decision to surface, not
T6's pre-emptive sweep.

## Universal alias rule

The synthesizer always generates per-variant per-field accessors. The
question is whether to *additionally* keep hand-written aliases that span
variants. The rule applied throughout T6 (see `PROPOSAL.md` §3):

> Keep the alias when the slot's *meaning* is variant-independent (every
> variant uses that slot for the same conceptual thing). Drop it when the
> slot is shared only by accident of layout — i.e. when several variants
> happen to put a field at the same index but the field means different
> things across them.

Surviving universal aliases:

- `sTag`, `sLine`, `sCol` for Surface — slots 0/1/2 carry tag and source
  position for every variant by design.
- `termTag` for Term — slot 0 is the tag for every variant.

Dropped accident-of-layout aliases:

- Surface: `sStrPtr`/`sStrLen` (became `sStringPtr`/`sStringLen`),
  `sBytePtr`/`sByteLen` (became `sByteListPtr`/`sByteListLen`). These
  pretended "SString and SByteList share a `ptr` field semantically" when
  the only thing they actually shared was a slot index.
- Term: nothing aliased slots 1+; the existing code used raw `(getField
  t N)` direct reads, which the rewrite replaced with synthesized
  variant-specific accessors at every call site.

## Naming changes

A handful of accessors were renamed to follow the synthesizer's naming
convention (`<lowercaseVariant><FieldName>`):

| Before | After |
|---|---|
| `fnsig` (constructor) | `fnSig` |
| `sigParams`/`sigRet`/`sigConv` | `fnSigParams`/`fnSigRet`/`fnSigConv` |
| `feNp`/`feNl`/`feSig`/`feExtn` | `fnEntryNp`/`fnEntryNl`/`fnEntrySig`/`fnEntryIsExtern` |
| `deNp`/`deNl`/`deBp`/`deBl`/`deExtn` | `dataEntryNp`/`dataEntryNl`/`dataEntryBp`/`dataEntryBl`/`dataEntryIsExtern` |
| `dnNp`/`dnNl`/`dnBody` | `defnEntryNp`/`defnEntryNl`/`defnEntryBody` |
| `uFns`/`uData`/`uDefns` | `unitFns`/`unitData`/`unitDefns` |
| `sint`/`sident`/`sstring`/`sbytelist`/`slist` | `sInt`/`sIdent`/`sString`/`sByteList`/`sList` |

Term constructors (`tLitInt` ... `tBuiltin`) already matched the
synthesizer's convention; no rename needed.

One collision required attention: `dataEntryIsExtern` is both the
synthesized DataEntry accessor and the name of an existing hand-written
helper that takes `(tbl np nl)`, looks the entry up, and returns its
`isExtern` flag (with 0 for a missing name). The helper was renamed to
`isDataExtern` to follow the predicate-shaped convention used by
`isBuiltin`, `isDigit`, `isFormNamed`. The synthesized accessor takes
the slot.

## Scope

In:

- The seven `(data ...)` declarations and their consumers' rewrites.
- Universal-alias retention for `sTag`/`sLine`/`sCol`/`termTag` per the
  rule above.
- The `dataEntryIsExtern` collision rename to `isDataExtern`.

Out:

- T-prefix overlap (`tagTLParen` for Token vs `tagTLitInt` for Term):
  synthesized identifiers are unambiguous; the overlap is a documentation
  concern only. A future tier can rename one set if a third T-prefixed
  type ever joins the chain.
- Match expressions over `(data ...)` types — T7.
- Type-checking, exhaustiveness analysis — T9+.
- Type parameters and per-variant return-type annotations.
- Conversion of Param, caseCell, and the emit-internal tuple shapes.
- A general `getTagOf` accessor or `<Name>VariantCount` constants.

## Bootstrap

T5c's binary already parses `(data ...)`, so T6 builds directly:

```
talma_tier6/
├── PROPOSAL.md
├── README.md
├── frozen.clif
├── src/compiler.talma
└── test/golden/
    ├── factorial.talma
    └── hello.talma
```

Build sequence:

```sh
ASM=../assembler/target/release/talma_assembler

# 1. Build T5c.A from T5c frozen.clif.
$ASM ../talma_tier5c/frozen.clif /tmp/t5cA.o
cc -o /tmp/t5cA /tmp/t5cA.o

# 2. T5c.A compiles T6's source directly.
/tmp/t5cA < src/compiler.talma > /tmp/t6.clif

# 3. Self-hosting check (also what tools/freeze-gate.sh 6 does):
$ASM /tmp/t6.clif /tmp/t6A.o; cc -o /tmp/t6A /tmp/t6A.o
/tmp/t6A < src/compiler.talma > /tmp/t6A.self.clif
cmp /tmp/t6.clif /tmp/t6A.self.clif       # T6 fixed-point
```

This is the first tier whose bootstrap path contains no bridge — `(data
...)` was the introducer's job (T5c), T6 just uses it.

## Freeze gate

`tools/freeze-gate.sh 6` runs the standard six checks:

1. Build T6.A from `frozen.clif`.
2. T6.A self-emit on `src/compiler.talma` equals `frozen.clif`.
3. Build T6.B from T6.A's self-emit.
4. T6.B self-emit equals T6.A's (stronger fixed-point).
5. `factorial.talma` compiles, runs, exits 120.
6. `hello.talma` compiles, runs, prints "hello, world\n", exits 0.

## Size

`frozen.clif`: 266237 bytes (T5c was 257374 bytes — ~8.6 KB growth). The
growth is incidental, not a goal: synthesized per-variant accessors
expand into one tiny `(getField v N)` defn each, plus one tag accessor
and one constructor per variant. Term alone produces 11 tag accessors,
11 constructors, and 33 per-field accessors — most of which are reads of
slots 1-4 with one-line bodies. The growth came in well under the
PROPOSAL §9 estimate of 30-50 KB; the synthesized `.clif` for a
single-line `(getField v N)` accessor is genuinely small.

`src/compiler.talma`: 2983 lines (T5c was 3016 lines — net source
shrinkage of 33 lines). The seven `(data ...)` declarations are slightly
more compact than the hand-rolled type-fragment groups they replace;
call-site rewrites are a wash on LOC because they're mostly
identifier substitutions of the same length.

Net source diff: ~450 LOC of churn (mostly identifier renames at call
sites). Well under the PROPOSAL §6 soft signal of 400-600 LOC and far
under the >800 LOC split threshold; T6 stayed a single tier as planned.

## Verification

- `tools/check.py talma_tier6/src/compiler.talma` → balanced.
- `tools/freeze-gate.sh 6` → all six checks pass.
- T6.A self-emit equals `frozen.clif` byte-for-byte; T6.B self-emit
  equals T6.A's self-emit (the stronger fixed-point criterion).
- Factorial smoke test exits 120; hello smoke test prints "hello, world"
  and exits 0.
