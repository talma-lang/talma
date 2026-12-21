# talma_tier10a — elabMatch lowering update

T10a is one feature: change how elabMatch lowers match-arm binders.
Pre-T10a, each binder N for variant V was bound via
`(tGetField __sN N)` — a raw slot read. Post-T10a, each binder
binds via `(tCall <synthAccessorName V fieldName_at_slot_N> __sN)`,
so the binder picks up the field's declared variant type via the
synthesized accessor's signature. Under T9's existing typeCheck,
`tcCall`'s return-type rule does this lookup automatically; T10a
does not change typeCheck.

> **Status:** frozen.

T10a is the prerequisite for T10b (the bulk migration tier).
Without T10a, T10b couldn't bulk-retype variant-typed parameters
because match-arm binders would type to `(Prim Long)` — the
recursive-call pattern (`(collectRefs val ...)`,
`(tcExpr val ...)`, etc.) would fail. With T10a, binders carry
their declared field types, and T10b's bulk migration becomes
mechanical.

## What landed

Three substantive changes:

1. **`vEntry` widened from a 6-tuple to a 7-tuple.** New 7th slot
   carries the variant's `fieldList` (the alternating `(nameSI,
   typeSI)` flat list collected during expansion). New accessor
   `veFields`. Old slots and accessors unchanged.
2. **`expandVariant` passes `fieldList` to `vEntry`.** Single
   call-site change.
3. **`buildMatchBinds` rewritten.** Now takes the variant entry as
   a sibling parameter; for each non-`_` binder at slot N, derives
   the synthesized accessor name via `synthAccessorName (vNp, vNl,
   fieldName_at_slot_(N-1))`, builds a 1-element args array, and
   emits `(tLet bN (tCall accNp accNl args 1) rest)`.

The synthesized field-accessor defns themselves (already produced by
`expandVariantFields` since T6) carry signatures like
`((v Term)) Term` — these are what flow through tcCall's lookup. No
synthesizer change needed.

## What it does NOT change

- **typeCheck.** T9's existing tcCall already looks up the callee's
  signature and returns its declared return type. Post-T10a,
  match-arm binders are bound from tCall, so binder types come from
  the accessor's declared signature. The "i64-as-untyped escape
  hatch" (PROPOSAL T9 §8) is still in tEq; T10b removes it.
- **Variant-typed parameter declarations across the source.** Every
  `(t i64)` for a morally-Term parameter, every `(s i64)` for
  Surface, etc. — all stay i64 at T10a. T10b retypes them.
- **Field-type declarations on `(data Term ...)` etc.** — also T10b.
- **The TGetField type-check rule.** Still returns `(Prim Long)`;
  raw tuples remain unityped. T10b refines this to
  variant-field-type lookup for DataType scrutinees.
- **Anything in T7's PROPOSAL that wasn't the lowering shape.** The
  match form's surface, the cross-type variant agreement check, the
  mandatory `_` arm, all still hold. T10a is the single shape
  change in the lowering, nothing else.

## Why now (not at T7)

Per [[feedback-decisions-against-current-state]]: T7's audit fit
T7's conditions. At T7, no type checker existed, parameters
weren't variant-typed, raw `tGetField` was the right shape because
the synthesized-accessor "lower back to the same shape" rationale
was correct then — and the .clif growth would have paid for
nothing.

T10's conditions are different. typeCheck is active, the bulk
migration in T10b retypes parameters, and the synthesized-accessor
call is the right shape because the accessor's declared variant-
field type now flows through the checker. The .clif growth pays
for real type-information-in-the-IR.

This is not a reversal of T7's audit. It's T10a making T10's
decision for T10's conditions. Both decisions are correct for
their tier's conditions; the chain working as designed.

## Bootstrap

No bridge needed. T9's binary already parses everything T10a's
source uses (the variant-table widening is a hand-rolled struct
change, not a surface change; the `buildMatchBinds` body change
uses only forms T9 already accepts). T10a builds directly:

```
talma_tier10a/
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

# 1. Build T9.A from T9 frozen.clif.
$ASM ../talma_tier9/frozen.clif /tmp/t9A.o
cc -o /tmp/t9A /tmp/t9A.o

# 2. T9.A compiles T10a's source directly.
/tmp/t9A < src/compiler.talma > /tmp/t10a-via-t9.clif

# 3. Build T10a.A from /tmp/t10a-via-t9.clif and self-emit.
$ASM /tmp/t10a-via-t9.clif /tmp/t10aA.o
cc -o /tmp/t10aA /tmp/t10aA.o
/tmp/t10aA < src/compiler.talma > /tmp/t10a.self.clif

# /tmp/t10a.self.clif is the canonical T10a frozen output. It
# differs from /tmp/t10a-via-t9.clif because T10a.A uses T10a's
# match lowering while T9.A used T7's. Strong fixed point holds:
$ASM /tmp/t10a.self.clif /tmp/t10aB.o; cc -o /tmp/t10aB /tmp/t10aB.o
/tmp/t10aB < src/compiler.talma > /tmp/t10aB.self.clif
cmp /tmp/t10a.self.clif /tmp/t10aB.self.clif       # T10a fixed-point
```

This is the third tier whose bootstrap path contains no bridge —
T6 was the first, T8 was the second.

## Freeze gate

`tools/freeze-gate.sh 10a` runs the standard six checks:

1. Build T10a.A from `frozen.clif`.
2. T10a.A self-emit on `src/compiler.talma` equals `frozen.clif`.
3. Build T10a.B from T10a.A's self-emit.
4. T10a.B self-emit equals T10a.A's (stronger fixed-point).
5. `factorial.talma` compiles, runs, exits 120.
6. `hello.talma` compiles, runs, prints "hello, world\n", exits 0.

## Size

`frozen.clif`: 327646 bytes (T9 was 321397 — +6249 bytes, +1.95%).

The growth is concentrated at match-arm-binder sites. There are
~55 binder bindings across 9 match sites in the compiler source
(parseExpr/parseListGo/parseByteListGo, elabExpr, tcExpr, cwTy,
collectRefs, emitValue, emitTail). Each tGetField that became a
tCall pulls in extra `sig` and `fn` declaration lines in its
enclosing function. Net: +98 `call` lines, -87 `load.i64` lines.

This is below the 5-15% PROPOSAL projected. The projection assumed
worst-case per-call growth; in practice many functions already
declared the relevant accessors for other call sites, so the
incremental sig/fn lines were sometimes shared.

`src/compiler.talma`: 3769 lines (T9 was 3731 — +38 lines net).
Concentrated in: vEntry's 7-tuple structure (4 lines change),
veFields accessor (1 line added), buildMatchBinds rewrite (~15
lines net), elabMatchArm passing entry (1-line edit). Plus
documentation comments explaining the lowering change.

Net source diff: ~50 lines added, ~12 lines removed. Well under
the 500 LOC soft cap. Same shape T8 had (one focused feature
change concentrated in one location).

## Verification

- `tools/check.py talma_tier10a/src/compiler.talma` → balanced.
- `tools/freeze-gate.sh 10a` → all six checks pass.
- T10a.A self-emit equals `frozen.clif` byte-for-byte; T10a.B
  self-emit equals T10a.A's (stronger fixed-point criterion).
- Factorial smoke test exits 120; hello smoke test prints "hello,
  world" and exits 0.
- T9.A produces a different .clif (322508 bytes vs T10a's
  327646) when given the same T10a source — because T9.A uses
  T7's lowering. T10a.A's lowering is what produces the canonical
  frozen.clif. This is the expected pattern for any tier that
  changes what the elaborator emits.

## Carry-forward

Polish backlog at start of T10b is empty modulo one pre-existing
limitation surfaced during T10a smoke testing: a minimal user
program that constructs a `(data ...)` value and reads it back
via the synthesized accessor (e.g.
`(let b (boxInt 42) (let n (boxIntN b) ...))`) crashes the T9 and
T10a binaries during compilation. The crash is pre-existing in T9
(same input crashes T9 identically) — it's not a T10a regression.
T10b owns whether to investigate as part of its own substrate
audit; if the bulk migration shakes loose the underlying cause,
no separate fix tier is needed.

This is the only carry-forward. Beyond T10b's scope, the
type-system arc continues with later tiers per DESIGN.md §13
(polymorphism, closures, effect rows, etc.).

## What T10b does next

Per PROPOSAL §5, T10b stages fresh in `talma_tier10b/PROPOSAL.md`
once T10a is frozen. The substantive work T10a unlocks:

1. Bulk-migrate ~75 variant-typed parameter declarations
   (Term/Surface/Token/CoreType/CallConv/etc.) across the
   compiler.
2. Migrate (data ...) field types: TLet's val/body, TIf's
   cond/th/el, TSwitch's scr/def, TGetField's tup, FnSig's ret
   and conv, DefnEntry's body, Prim's kind.
3. Declare `(data CallConv (CcTail) (CcSysv))` and migrate the
   19 hand-rolled tag-defn callers.
4. Delete the `(if (ior (tIsLong a) (tIsLong b)) 1 ...)` opening
   clause from `tEq`. The checker becomes strict.
5. Tighten the per-site escape-hatch rules: TGetField becomes
   variant-field-typed for DataType scrutinees; store-builtin
   value slots stop accepting Long-into-Byte.
6. Cleanup residual `; T9 escape hatch:` comments at sites that
   are now correctly typed.
7. Run an adversarial smoke test confirming the master tEq
   deletion makes the checker bite on a constructed type
   mismatch.

Each step lands within T10b's single freeze cycle.
