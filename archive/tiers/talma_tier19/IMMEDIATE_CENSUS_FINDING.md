# R1 build-time findings (pre-code, traced against tier18-frozen source)

Two findings surfaced while scoping the build. Neither changes the cleared scope
(Option B / B-i); the second is a refinement of §3b that the ratified B-i implies,
recorded here so the freeze-readiness disclosure is honest and the auditor can re-fire it.

## Finding 1 — the immediate-eligibility census (confirms §5's "vacuous-on-self" possibility)

Classified every `(data ...)` type in the compiler by (recursive?) × (has a nullary variant?):

| type | recursive | nullary variants |
|---|---|---|
| Token | no | — |
| Surface | no | — |
| Term | **yes** | none |
| FnSig | yes | none |
| FnEntry | yes | none |
| DataEntry | yes | none |
| DefnEntry | yes | none |
| Program | yes | none |
| Type | **yes** | none |
| CoreType | no | **all 16** |
| CallConv | no | **both** |

(recursive = some variant has a field whose type-name is the parent type.)

**The two axes never coincide in the compiler.** The only nullary-variant types
(CoreType, CallConv) are non-recursive → NOT immediate-eligible under B-i. The recursive
types (Term, Type, …) have zero nullary variants. So under B-i:

- **No compiler constructor becomes an immediate.** §3a's immediate-emit path fires on
  ZERO self-compile constructors. This is exactly the "vacuous-on-self" §5 flagged as
  possible — now confirmed, not just possible.
- **Consequence for the freeze bar:** self-host is a pure REGRESSION guard (it proves R1
  didn't perturb the non-eligible paths), NOT a feature test. 100% of R1's feature
  verification rests on the external mixed-value fixture, which defines a
  recursive-with-nullary type (`Lst = Cons(h,t:Lst) | Nil`). This is the same posture the
  reuse arc took (reuse was vacuous-on-self; the win was on the constructed program). The
  freeze-readiness must state this sharply — do NOT claim self-host exercised mixed values.

This also vindicates the B-i discriminator's safety from the opposite direction: since
CoreType/CallConv are trivially non-recursive (no self-referential field), a
**direct-self-reference** recursion test can NEVER misclassify them as immediate-eligible.
The 13 hand-read `(getField v 0)` sites are safe by construction under B-i.

## Finding 2 — §3b's lowering is gated on the SAME B-i discriminator (refinement, within scope)

§3b as written ("the tag expression becomes immediate-aware") reads as unconditional. The
substrate refines it: `elabMatch` already knows the matched type (`expectedTnp/expectedTnl`,
captured from the first arm via `vtFind` at :2945/:2990-2996). So the immediate-aware
tag-expr should be emitted **only when the matched type has an immediate-eligible variant**
(recursive ∧ ≥1 nullary variant) — the type-level form of B-i. For all other matches
(every match in the compiler), the lowering stays the bare `(getField t 0)`.

Why this is correct and not a scope change:

- **Behaviourally equivalent for non-eligible types** either way: a non-eligible type never
  produces an immediate, so `(iand t 1)` is always 0 (pointers are 8-aligned) and the
  `(getField t 0)` branch is always taken. Gating just avoids emitting the dead branch.
- **Rep-by-shape, the faithful reading.** Fungal's match lowering for a type with no
  immediate variants is a plain pointer dispatch; only types with immediate variants carry
  the LSB test. Gating §3b matches that. Emitting a dead LSB test on every pointer-only
  match would be an altitude regression (extra branch per match, compiler-wide) for zero
  benefit.
- **Self-compile stays byte-identical to tier18-frozen.** Because no compiler type is
  eligible, gating §3b means `elabMatch` emits exactly today's lowering for every compiler
  match → the fixed-point gate (8) stays byte-identical (a stronger regression signal than
  "changed-but-still-fixed-point"). Under the ungated reading, every compiler match would
  gain a dead `TIf` and self-compile would diverge from tier18 for no reason.
- **§3c′ still needed, still exercised — but only by the fixture.** `scrIsTagReadOnly` keys
  on the scrutinee Term SHAPE. Under gated §3b, only eligible-type matches (the fixture's
  `Lst` match) produce the `TIf` tag-expr; self-compile matches stay bare `getField`. So
  the §3c′ extension fires on the fixture's `Lst` match (exercising the T16k site-3 leak
  arm) and is inert on self-compile. The leak arm is genuinely tested — by the fixture.

**The discriminator predicate** (`typeHasImmediateVariant(vt, tNp, tNl)`): type is
**directly recursive** (some variant of T has a field type-name == T) AND has ≥1 nullary
variant (arity 0). Direct-recursion (not transitive) is the sound conservative choice:
under-detection (missing a transitively-recursive type) leaves its nullary ctors headered =
missed optimization, always sound; over-detection can't happen for CoreType/CallConv (no
self-reference). Transitive/mutual recursion with a nullary variant is a deferred
refinement (none exists in the compiler; the fixtures are directly recursive). Computed
form-based at `expandDataDecl` for §3a (vt incomplete mid-expansion; the dataForm carries
T's full field structure), vt-based at `elabMatch` for §3b (vt complete by elab time).
