# T9 proposal: basic type checker (first tier of the type-system arc)

T9 is the first tier of the type-system arc. The brief frames it as the
"earliest meaningful stage" of strong typing per DESIGN.md §1 and
invariant 7: validate the type annotations the source already carries,
no inference, no polymorphism, no escape hatches; reject mismatches
with line/column diagnostics.

T9 is the first restrictive tier (DESIGN.md §4.1). The substrate audit
in §2 below is the load-bearing piece of this proposal — what the
checker can actually reject depends on what the source actually
declares.

**Audit resolved 2026-05-16.** Decisions are in §17 at the bottom;
this proposal is now the design-of-record for code work. Sections
where the audit refined the recommendation are marked inline.

## 1. Restate the goal

A basic checker walks the elaborated Term tree and rejects mismatches
between declared and actual types. Specifically:

- Function call argument types match the callee's declared parameter
  types.
- Function return value type matches the declared return type.
- `(data ...)` constructor calls have argument types matching the
  declared field types.
- Match patterns name variants of the type the scrutinee was declared
  to be (in addition to the cross-type check T7 already does at the
  variant table).
- `(getField ...)` and synthesized per-variant accessors are applied
  to values of the right variant type.
- Builtin operators receive operand types matching their signature.

What it does NOT do (deferred to later type-system arcs): inference,
polymorphism, generic types, subtyping/coercion beyond what the
emitter's current widening already handles, type-aliased newtypes,
effect tracking. Each is a future arc per §13 of DESIGN.md.

## 2. Substrate audit (load-bearing)

A "validate what the source carries" checker can only reject what the
source declares. T8's `compiler.talma` carries the following kinds of
type annotations:

- **Defn parameter types and return types.** Each `(defn name (params)
  ret body)` declares each param as one of the five CoreTypes (`i8`,
  `i32`, `i64`, `ptr`, `noreturn`). 305 defns; spot-checked, **every
  single parameter type and return type in T8's source is a CoreType.**
- **Extern declarations.** 9 externs with full CoreType signatures
  (e.g. `(read (fd i32) (buf ptr) (n i64)) i64`).
- **`(data ...)` field types.** 8 data declarations totalling 28
  variants; every field type is declared. Spot-checked: **every field
  type in T8's source is `i64`.** Variants like `(TLet (np i64) (nl
  i64) (val i64) (body i64))` morally have variant-typed fields (`val`
  and `body` are `Term`-shaped) but are declared `i64`.
- **Match patterns.** T7 enforces cross-type variant agreement at the
  variant table (vt) build site; the patterns themselves are validated
  against `vt` lookups during elabMatch. **This is already done at
  T7.**

The load-bearing fact this surfaces: **T8's surface for type
annotations is CoreType-only.** `parseCoretype` (line 1292 of
`talma_tier8/src/compiler.talma`) is the gatekeeper; it accepts the
five CoreTypes and dies with `errUnknownType` on anything else. There
is no surface form by which the source could declare `(t Term)` or
`(s Surface)` as a parameter type. There is no surface form by which a
`(data ...)` field could be typed as another `(data ...)` variant.

This is the discovery T9 makes about T8's substrate. It's not a bug
T8 should have caught — T7's match form is the first time the
elaborator looks at `(data ...)` types as named entities at all, and
even there the use is only at pattern-resolution time, not at
parameter-typing time. Per the bug-vs-limitation distinction
([[feedback-bug-vs-limitation]]): this is a stage-of-development
limitation, deferred to T9.

What this means for the basic checker:

- **The checker has very little to reject under T8's existing
  declarations.** Most of what the brief lists for T9 to check is not
  expressible in T8's surface yet. Constructor calls type-check
  trivially because every constructor takes `i64` arguments and
  returns `i64`. Synthesized accessors take `i64` and return `i64`
  (their declared return type is the field's type, which is always
  `i64`). Match patterns are already checked at T7.
- **What the checker CAN reject under T8's existing declarations:**
  extern call argument widths (e.g. `(exit 1)` where `1` is `i64` and
  `exit` takes `i32`), builtin operand widths, function call argument
  counts (already checked at T7's `errArity`), narrow-typed return
  paths from extern calls.

A pure-checker T9 — no surface change, just validate what's there —
would reject roughly **0 sites** in T8's source, because the emitter's
existing width-coercion (`cwiCoerceFromI64`, `cwiSextend`,
`cwiIreduce`) already handles every narrow-extern-boundary case the
elaborator emits. The source is annotation-clean under T8's surface
because T8's surface doesn't permit anything that could mismatch.

This is the load-bearing audit fact. T9's value depends on the answer
to a scope question this proposal cannot decide unilaterally.

## 3. The scope question

Two paths, surfaced for audit decision:

### Path P1: pure checker, no surface change

T9 introduces a type-checking pass over the elaborated Term tree.
Every Term node carries an inferred type derived from declarations
already in the source. Mismatches between operands, call arguments,
return values, and declared types produce diagnostics. The source as
written passes the checker because T8's surface admits no annotation
that the basic checker can disprove.

**What this delivers:** the type-tracking infrastructure (a Type
representation, environment threading, propagation rules) is in
place. Future tiers that introduce surface for richer annotations
(variant-typed params, polymorphism, etc.) can build on it directly.

**What this is NOT:** a tier where the checker rejects anything in
T8's substrate. The checker exists; it has no work to do on T8's
declarations.

**Tier shape under P1:** not actually restrictive. The "restrictive"
property of §4.1 only kicks in when the new check rejects existing
source; under P1 it doesn't, so option-1/2/3 from §4.1 are moot.

**Honesty caveat per [[feedback-retroactive-coherence]]:** a tier
whose freeze criterion is "checker passes on existing source" when
the existing source can't fail the check is methodologically thin.
The dogfood criterion (§4 below) recovers some of this — converting
`cwTy` to use a new `(data CoreType ...)` declaration is a real
language-level change that exercises some of T9's substrate. But the
checker proper rejects nothing.

### Path P2: checker + surface extension for variant-typed annotations

T9 introduces both:
1. A surface extension allowing variant-type names (the names
   registered in `vt` from `(data ...)` declarations) as param types
   in defns and as field types in data declarations.
2. A type checker that rejects mismatches against this richer
   surface.

Now `collectRefs ((t Term) (fns i64) (data i64)) i64` is expressible.
The checker can reject calls that pass `Surface` values where `Term`
is expected, etc. The checker has real work to do.

**What the substrate audit predicts under P2:** a great many sites in
T8's source currently declare `(t i64)` or `(s i64)` for what is
morally `Term` or `Surface`. Spot count: `collectRefs`, `emitValue`,
`emitTail`, `elabExpr`, every `*Tag` and `*Line`-style synthesized
accessor's declared input type — most are `i64` today.

A P2-style sweep that rewrites every variant-typed parameter and
field declaration is a several-hundred-edit change touching most of
the file. That's well over the 500-LOC tier soft cap from invariant
1.

**Tier shape under P2:** restrictive AND introducer (it adds a
surface form AND rejects programs the prior tier accepted), and large.
Per §4.1, restrictive tiers split. The natural split:

- **T9 (this tier)**: introduce the surface extension to
  `parseCoretype` (now `parseType`); introduce the checker; migrate
  a small bounded set of sites (the dogfood, plus any sites that
  cleanly compile under the new annotations without further work).
  Under this conservative migration, the bulk of `(t i64)` declarations
  remain `i64`, and the checker treats `i64` as "untyped" — accepting
  any value-class.
- **T10 (or whatever number this becomes)**: bulk sweep of variant-
  typed annotations across `compiler.talma`. Mechanical, large, but
  one piece of work.

**Honesty caveat for P2:** treating `i64` as "untyped" is an escape
hatch (option 3 from §4.1). The bridge between "everything is i64"
and "every variant-typed value is properly typed" is gradual. The
escape hatch is the migration tool. It deletes itself when every
`(t i64)` for `Term`-typed values has become `(t Term)`.

### Decision (audit 2026-05-16): P2 with the split

P1 left T9 as scaffolding without a freeze-criterion forcing
function — the checker would exist but verify nothing T8 doesn't
already accept. P2 with the split delivers the surface extension
and the checker in T9; the bulk migration follows in the next
tier (T9b or T10 — numbering is a freeze-time decision).

**T9b is genuinely sequenced behind T9.** This is the explicit
auditor confirmation that the option-preservation argument
depends on. T9b is the bulk migration tier; same shape as T4
followed T3, T8 followed T7. The "i64 as untyped during
migration" escape hatch is the migration tool, not a permanent
type-system feature.

The remainder of the proposal assumes P2. Sections that previously
spelled out P1-vs-P2 divergence (§4 type rep, §10 bridge) collapse
to the P2 path.

## 4. Type representation

T9 introduces a Type as a `(data Type ...)` value, mirroring the
shape Fungal's `type_table.rs` uses but restricted to T9's actual
featureset.

Per audit decisions (2)+(3), `(data CoreType ...)` and `(data Type
...)` collapse into a unified shape: CoreType declares the surface
primitive vocabulary AND serves as `Prim`'s payload. The
CoreType variant set covers Fungal's eventual primitive vocabulary
now (forward-consistency per [[project-primitive-type-vocabulary]]
and [[reference-fungal-surface]]), even though Talma's surface at
T9 only emits 5 of these (Byte/Int/Long/Ptr/Noreturn from
i8/i32/i64/ptr/noreturn).

```
(data CoreType
  (Byte) (Short) (Int) (Long)               ; signed primitives (Talma surface i8/i32/i64 land here today)
  (UByte) (UShort) (UInt) (ULong)           ; unsigned (constructively unreachable at T9)
  (Float) (Double)                          ; floats (constructively unreachable at T9)
  (Boolean) (Char) (String) (Unit)          ; misc primitives (constructively unreachable at T9)
  (Ptr) (Noreturn))                         ; Talma-specific

(data Type
  (Prim     (kind CoreType))                       ; primitive
  (DataType (np i64) (nl i64))                     ; named (data ...) type, identified by name slice
  (FnType   (params i64) (nParams i64) (ret i64))) ; function signature
```

Three variants in `Type`, not four — TupleType drops out per the
audit-approved (a) tuple path (§6): under (a), raw tuples are
unityped and `(data ...)`-typed values carry their declared type,
so the checker never constructs a TupleType.

**Surface text → CoreType resolution map.** parseType maps T8's
surface primitive names directly to CoreType constructors:

| T8 surface text | CoreType |
|---              |---       |
| `i8`            | `(Byte)` |
| `i32`           | `(Int)`  |
| `i64`           | `(Long)` |
| `ptr`           | `(Ptr)`  |
| `noreturn`      | `(Noreturn)` |
| any other ident | DataType lookup against vt |

The unsigned/float/boolean/char/string/unit/short variants are
constructively unreachable at T9 — no surface syntax produces
them. They exist in the enum so the surface-shift tier (per
DESIGN.md §13's surface-shift arc) is purely a parser change: the
internal representation already holds the right shape.

**Type equality is structural.** For `Prim`, equality is on the
inner CoreType tag. For `DataType`, slice equality on `(np, nl)`.
For `FnType`, equality on signature shape (param count, per-
position param Types, return Type). No subtyping, no coercion
(modulo §7's narrow-as-i64 boundary rule).

### 4a. Interning

**Linear-search interning, not hash-consed.** Per
[[reference-fungal-type-representation]]: hash-consing earns its
keep at scale; T9's type vocabulary is small (5 primitives + at
most 8 declared `(data ...)` types + ~314 unique fn signatures =
under 350 unique types), and Talma has no hashmap primitive yet.
Building a hashmap primitive at T9 is its own work and out of
scope. Linear search across a small flat list of `(TypeNode,
TypeId)` pairs is the right shape now.

A future tier introduces hash-consing if perf shows it's needed.
At T9's scale Cranelift dominates compile time; type-table search
isn't a bottleneck.

**TypeIds are raw `i64`, not opaque newtype wrappers.** Talma at T9
has no newtype machinery; wrapping `(data TypeId (TypeId (id
i64)))` would add ceremony for no gain. A future tier with
newtypes can refine.

### 4b. Bootstrap-recursion check

The type representation is itself declared via `(data Type ...)`,
which means the type checker's own value-representation gets type-
checked when the checker passes over `compiler.talma`. This is
fine: the representation is a fixed shape, declared once, with no
recursive use of itself in field positions. The checker walks Term
nodes; `Type` values appear in the checker's environment, not in
Term nodes. There's no circular dependency.

Spell out explicitly because the recursion-via-self-hosting is
worth confirming: T9 typechecks itself, and that includes its own
type-representation declarations. The pass on those declarations
is straightforward (the data declaration synthesizes its own
constructors and accessors; the checker validates those defns
against their declared signatures).

### 4c. What this representation does NOT include

Per [[reference-fungal-type-representation]], explicitly NOT in T9:

- **Backend abstraction.** Fungal's `substrate.rs` Backend trait is
  for backend-independent code generation; Talma is single-backend
  (Cranelift) and doesn't need it. Don't pre-build.
- **Generic-param machinery.** `Variable`, `GenericParam`,
  `TypeClass`, variance — all post-polymorphism-arc.
- **Closure types.** Post-first-class-functions arc.
- **Hash-consing.** Linear-search interning; refine later if perf
  shows it.
- **Opaque newtype wrappers around TypeIds.** Plain i64 ids.
- **Variance, HKTs, associated types, effect rows.** All future
  arcs.

The skeleton scales additively: when later arcs land, they add
variants (`Closure`, `GenericParam`, etc.) without disturbing the
4-variant T9 baseline.

### 4d. Retiring hand-rolled tag defns

The hand-rolled `tyI8`/`tyI32`/`tyI64`/`tyPtr`/`tyNoreturn` defns
at lines 307-311 of T8's source produce numeric tags consumed by
parser/elab/emit dispatch. With the unified `(data CoreType ...)`
declaration in §4, the synthesized tag defns from desugaring
(`tagByte`, `tagShort`, `tagInt`, `tagLong`, …) replace them.

The migration:

- Add `(data CoreType (Byte) (Short) ... (Noreturn))` to the source.
- Delete hand-rolled `tyI8`..`tyNoreturn` defns (lines 307-311).
- Rename callers from `(tyI8)` etc. to the new accessors. Today's
  callers are: `parseCoretype` (renamed to `parseType` per §10) for
  the surface-text-to-tag map; `cwTy` for the dogfood; `cwFnRet` /
  `cwDirRet` for the noreturn check; `emitCallValue` and similar
  for the i32/i8/i64/ptr discriminator. ~10-15 call sites total
  for the rename.

The synthesized tag values from `(data CoreType ...)` are
declaration-order (Byte=0, Short=1, Int=2, Long=3, …, Ptr=14,
Noreturn=15). T8's hand-rolled values were (i8=0, i32=1, i64=2,
ptr=3, noreturn=4) — different numeric values. Every site that
compared against a hard-coded numeric tag (e.g. cwTy's switch arm
labels) gets rewritten to use the new constructor names rather than
numeric literals. This is the value of the (match ...) form — the
numbers move, the names don't.

`(data CallConv ...)` is a parallel candidate for retiring lines
315-316. Recommendation per §9: leave CallConv hand-rolled at T9
(one dogfood is sufficient per invariant 4); sweep during T9b.

## 5. Checking algorithm

The checker is a new pass run after `elaborate` and before `emit` in
`main`. Walk the elaborated Term tree top-down with an environment
mapping bound names to types. At each node, propagate or check.

The pipeline becomes:

```
(parseUnit toks) -> forms
(expandDataDecls forms) -> (forms', vt)
(elaborate forms' vt) -> u
(typeCheck u vt fns) -> u                ; new pass
(emitUnit cw0 u) -> cw'
```

The checker is purely additive: it consumes the elaborated Unit and
the variant table, validates, and either passes through or dies.
No new IR, no Term-tree mutation. If the checker accepts, the emitter
runs unchanged.

**Per-Term-variant rules:**

- `TLitInt` → `i64`. T9 has no narrow-integer literals; `(iadd 0 0)`
  uses two i64 zeros. (A future tier introduces narrow integer literals
  if needed.)
- `TVar np nl` → look up `(np, nl)` in the environment; if absent,
  die with `errUnboundType` (a typecheck-time spelling of `errUnbound`,
  but elab already rejects unbound variables, so this branch is
  unreachable for well-elaborated input — safe error nonetheless).
- `TLet np nl val body` → check val to get type T_val; bind (np, nl)
  to T_val; check body to get T_body; result is T_body.
- `TIf cond th el` → check cond is `i64` (Talma's only condition type
  at T9; no Boolean yet); check th and el; both must have the same
  type T; result is T.
- `TCall np nl args n` → look up callee's signature in `fns`; check
  n equals declared arity (already done at elab via errArity, so this
  is a redundant safety net); for each i in 0..n-1, check arg[i]'s
  type matches param[i]'s declared type; result is callee's declared
  return type.
- `TTailCall np nl args n` → same as TCall, plus check return type
  matches the enclosing defn's return type (tail call must return
  the right thing).
- `TSwitch scr cases n def` → check scr is `i64`; check every arm
  body's type T_arm equals def's type T_def; result is T_def. (T7
  match patterns lower to TSwitch, so this rule covers both.)
- `TTuple els n` → see §6 (tuple typing decision).
- `TGetField tup idx` → see §6.
- `TAddrOf np nl` → `ptr`. The checker confirms (np, nl) is in
  `data` table.
- `TBuiltin np nl args n` → look up the builtin's signature (a fixed
  table; iadd takes (i64, i64) → i64, icmp* take (i64, i64) → i64,
  load.i32 takes ptr → i32, etc.); check arity and arg types; result
  is signature's return type.

**Match arms (lowered to TSwitch + TGetField under T7).** The
elaborator at T7 already produces a `TLet __sN scr` followed by
`TSwitch (TBuiltin getField __sN 0) ...`. Under T9:

- The bound name `__sN` has the scrutinee's declared type T_scr.
- Each arm body is checked in an environment where the binders take
  types derived from variant-field declarations. T7's binders use
  the field's declared type (which after T9 may be a `DataType`
  variant-typed field); T9 propagates that type into the binder's
  environment entry.

This is where T9 strengthens what T7 enforced. T7 enforces variant-
name agreement (all arms name variants of the same `(data ...)`
type via vt's parent-type field). T9 additionally enforces that
the scrutinee's declared static type matches that variant type.
Under the i64-as-untyped escape hatch, an `i64`-declared scrutinee
is accepted regardless of the patterns' parent type — the hatch
defers the check to T9b's migration sweep at sites where the
scrutinee declaration becomes variant-typed.

**Environment threading.** The current elabExpr sibling parameters
are `(sc fns data vt curConv tail)`. The checker is a separate pass
with its own threading: `(env vt fns)` is sufficient. `env` is a
scope-like list mapping (np, nl) to Type. The checker doesn't share
elabExpr's threading.

**Order of checks.** Within a Term node, evaluate sub-trees first (so
errors point at the deepest failing site, not the surrounding form).
For a TCall, check each argument's type before reporting the
function-level mismatch. This matches T7's elabMatch, which reports
the deepest pattern failure first.

## 6. Tuple typing

The brief flags this as a real design question with two paths:

- **(a) Flat.** All tuples are `(tuple i64 i64 ... i64)`. `(data ...)`-
  typed values carry their declared type at the binder; `(getField v
  N)` against a `(data ...)`-typed value yields the declared field
  type at slot N (via vt lookup); `(getField v N)` against a raw
  tuple value yields `i64`.
- **(b) Structural.** Introduce structural tuple types `(tuple ty0
  ty1 ... tyN-1)` into the type checker; `(getField v N)` against
  any tuple yields the slot's structural type.

**Recommendation: path (a).**

Reasoning:

- The source's tuple use is dominated by `(data ...)` constructors.
  Almost every TTuple in T8's elaborated form is a synthesized
  constructor body: e.g. `(defn tLitInt ((value i64)) i64 (tuple
  (tagTLitInt) value))`. These are `(data Term)`-typed by the time
  control reaches the checker.
- Hand-rolled tuples that aren't constructors are rare. Cataloging
  T8's source: `lsMake` returns a 5-tuple (line/seg state); tuple-
  return defns like `readAll`'s `(tuple off buf)`; the destructuring-
  let gensym pattern produces a tuple `(tuple len src)` style for
  multi-return. There are perhaps 10-15 hand-rolled tuple sites
  total, most of them in the readAll/list/buf helpers and a few
  trap shapes in the emitter.
- Path (b) requires every tuple constructor to carry an i64 type
  per slot, which doubles the Type representation's complexity.
  Path (a) treats raw tuples as the equivalent of "untyped sequence
  of i64 slots" and lets the existing `(data ...)`-typed values
  carry the structure.

The hand-rolled tuples need handling. Two sub-options:

- **(a.1)** Refactor the larger ones into `(data ...)` declarations.
  E.g. `(data ReadResult (ReadResult (off i64) (buf i64)))` for
  readAll. Increases declaration count but each one becomes
  type-checkable. This is dogfood-shaped per the chain's pattern.
- **(a.2)** Allow raw `(tuple ...)` and raw `(getField ...)` on
  raw-tuple values to remain untyped — `(getField rawTuple N)`
  yields `i64` regardless of N. This is the escape hatch for
  hand-rolled tuples.

Recommend **(a.2) at T9, with a TODO for T9b/T10 to refactor large
hand-rolled tuples into `(data ...)`** as part of the bulk variant-
annotation sweep. (a.1) at T9 would expand scope past the soft cap
and isn't needed to land the checker.

## 7. Narrow-type policy at function entry

The brief surfaces this as a design choice. Restated:

> The narrow-to-wide widening at param entry is currently elaborator-
> side; the type checker would need to know about it (or the
> compiler would need to expose narrow-typed values internally,
> which is a larger change). Worth surfacing in the proposal whether
> the checker treats narrow params as i64 post-widening (simpler,
> matches existing semantics) or as their declared narrow type
> (more precise, but requires the rest of the elaborator to track
> narrow values).

**Recommendation: post-widening i64.**

Reasoning:

- Narrow types in T8's source appear at exactly two boundaries:
  extern declarations (function signatures) and the corresponding
  call sites. Inside any defn body, narrow params are sextend'd to
  i64 immediately; after that, they ARE i64 for every purpose.
- Treating narrow params as their declared narrow type inside bodies
  would require the checker to track that `(iadd fd 1)` is illegal
  when `fd` was declared `i32`, which would in turn require the
  source to either explicitly widen (e.g. `(iadd (sextend64 fd) 1)`)
  or bake widening into the checker's coercion rules (which is
  subtyping, deferred to a later type-system arc).
- Post-widening i64 matches the emitter's existing semantics. The
  checker's view of `(defn readAll ((fd i32)) i64 ...)` is: param
  `fd` has type `i64` inside the body; the i32 declaration is for
  the extern boundary only.
- The narrow declaration still matters at call sites: `(read fd buf
  n)` checks that `fd` is `i32` at the call site, which means the
  caller must arrange for an `i32` value at that argument position.
  In practice the only callers of narrow-typed externs use either
  literal integer args (which are `i64` and get coerced via the
  emitter's `cwiCoerceFromI64`) or pass through narrow-typed
  values from another extern call (where the callee returned a
  narrow-typed value and the caller forwards it).

**Concrete checker rule:** every defn parameter with a narrow type
(`i8` or `i32`) is bound in the body's environment as `i64`. The
declared narrow type is recorded in the defn's signature for call-
site arg checking; it is NOT recorded in the body's environment.

**At call sites:** an `i64` argument passed to an `i32` parameter is
accepted (the emitter's `cwiCoerceFromI64` handles the narrowing).
This is the one bit of subtyping-shaped behavior the checker
permits, scoped to integer-width relaxation. Spell out explicitly
because it preserves the existing semantics; option-preservation per
invariant 7 says don't pre-commit to general subtyping rules, but
this one is the boundary that's already in the elaborator.

This rule is deliberately small. A future tier that introduces
proper narrow-integer types could refine it.

## 8. Restrictive-tier strategy

T9 is restrictive and introducer combined. Per §4.1's three
options:

1. **Split (default policy).** T9 = surface extension + checker +
   conservative migration of bounded sites. T9b = bulk variant-typed
   annotation sweep across `compiler.talma`.
2. **Budget 2-3× a normal tier.** Land surface + checker + full
   sweep in one tier. Probably 800-1200 LOC of net change. Feasible
   in principle; rejects the one-feature-per-tier discipline the
   project is built on.
3. **Escape hatch.** Treat unmigrated `(t i64)` declarations as
   "untyped" — the checker accepts `i64`-declared params accepting
   any variant-typed value. The hatch deletes itself as later tiers
   migrate annotations.

**Decision (audit 2026-05-16): option 1 (split) plus option 3
(escape hatch during migration).** Concretely:

- T9 introduces the surface extension and the checker.
- The checker treats `i64` as the unannotated/escape-hatch type:
  `i64` accepts any variant-typed value, and any variant-typed
  value can flow into an `i64` slot. This is option 3 functioning
  as the migration scaffold.
- T9 migrates **only** the dogfood site(s) per §9 below — at most a
  handful of declarations. All other `(t i64)` sites remain `i64`
  and are accepted as escape-hatched.
- T9b (or T10 — numbering open per the new themed-arc framing in
  DESIGN.md §13) sweeps the rest. After T9b, no `i64` declarations
  remain at sites that are morally variant-typed; the escape hatch
  is no longer load-bearing for any source. A later tier can
  formally remove the hatch when no live use remains.

The rejection-site count under this strategy is small (the
migration tier owns the bulk). Budget for T9 itself stays under
500 LOC.

## 9. Dogfood site

**The "feature T9 adds" is type checking plus the surface
extension.** Per invariant 4, at least one site should exercise
the new feature.

**Dogfood (audit-approved): convert `cwTy` to use the new
`(data CoreType ...)` declaration via match.**

The `(data CoreType ...)` declaration is shared between two
purposes per audit decision (3): the surface primitive vocabulary
AND `Prim`'s payload in `(data Type ...)`. Adding the declaration
to the source AND using match on it in cwTy exercises both surface
extension and checker.

The current cwTy at lines 2142-2148 of `talma_tier8/src/compiler.talma`:

```
(defn cwTy ((cw i64) (ty i64)) i64
  (switch ty
    ((0 (cwCstr cw (addrOf clI8Name)))      ; i8
     (1 (cwCstr cw (addrOf clI32Name)))     ; i32
     (2 (cwCstr cw (addrOf clI64Name)))     ; i64
     (3 (cwCstr cw (addrOf clI64Name))))    ; ptr -> i64
    (cwCstr cw (addrOf clNoreturnName))))   ; noreturn
```

Becomes:

```
(defn cwTy ((cw i64) (ty CoreType)) i64
  (match ty
    ((Byte)     (cwCstr cw (addrOf clI8Name)))
    ((Int)      (cwCstr cw (addrOf clI32Name)))
    ((Long)     (cwCstr cw (addrOf clI64Name)))
    ((Ptr)      (cwCstr cw (addrOf clI64Name)))
    ((Noreturn) (cwCstr cw (addrOf clNoreturnName)))
    (_          (cwCstr cw (addrOf clNoreturnName)))))
```

(Note the rendered surface text is unchanged: `Byte` still emits
`i8`, etc. — diagnostic and CLIF output stay on T8's vocabulary
per audit fold-in (A). Only the internal CoreType constructor
names change.)

This rewrite exercises:

- The surface extension (the param is declared `(ty CoreType)`).
- The checker (every arm's body must return `i64`; the scrutinee
  must be `CoreType`-typed).
- Match form on a `(data ...)` type declared in T9 (CoreType).
- The `(data CoreType ...)` declaration replacing the hand-rolled
  tag defns at lines 307-311.

**Three callers** of cwTy at T8: `cwFnRet` (line 2156), `cwDirRet`
(line 2162), and the various per-type emitter sites that pass a tag
read from a `FnSig` or extern declaration. Their existing call-site
arg types are `i64` (from `fnSigRet sig` etc.). Under the escape-
hatch rule from §8, an `i64` value passed to a `CoreType`-typed
parameter is accepted. The migration is purely at the cwTy
declaration.

The other unmigrated CoreType-discriminator sites — `cwFnRet`,
`cwDirRet`, `emitCallValue`'s `(iand (icmpNe ret (tyI32)) (icmpNe
ret (tyI8)))` test, similar discriminators in emitTail/emitStore —
keep T8's icmpEq-against-tag shape at T9. They're folded into
T9b's bulk sweep alongside CallConv. Reasoning: the cwTy rewrite
exercises the new mechanism end-to-end (declaration + match +
checker); other call sites can convert mechanically later without
any per-site judgment work.

Similar `(data CallConv ...)` migration at lines 315-316 is a
candidate but not required; one dogfood is enough per invariant 4.
CallConv stays hand-rolled at T9; T9b sweeps it.

**Reject the alternative dogfood: rewrite a wider site.** The
brief mentions the cwTy conversion as a candidate, but a more
ambitious dogfood (e.g. typing every Term-typed parameter in the
emitter) would expand T9 well past the soft cap. The cwTy
conversion is the smallest dogfood that exercises both the surface
and the checker; pick the smallest one.

## 10. Bridge

T8 cannot parse:

- `(data CoreType (Byte) ...)` — actually T8 CAN parse this; `(data
  ...)` is a T5c-introduced form. Adding the declaration to T9's
  source doesn't break T8's parse.
- `(ty CoreType)` as a defn parameter type — T8's `parseCoretype`
  rejects `CoreType` (it's not in the i8/i32/i64/ptr/noreturn set)
  and dies with `errUnknownType`.

So bridge IS required.

`talma_tier9/bootstrap/compiler.talma` is T8's source plus:

- The `(data CoreType ...)` declaration (Byte/Short/Int/Long/...
  /Ptr/Noreturn). The synthesized tag-accessor (`tagByte`,
  `tagShort`, …) and constructor defns from the `(data ...)`
  desugarer replace the hand-rolled `tyI8`..`tyNoreturn` at lines
  307-311. Hand-rolled defns deleted; existing call sites that
  reference `(tyI8)` etc. by name get renamed to the new
  constructor names (most likely `(Byte)` directly, since with the
  unified declaration the constructors are zero-arg and named
  after the surface vocabulary).
- The `(data Type ...)` declaration with `Prim`, `DataType`, `FnType`.
- Surface extension to `parseCoretype` — accept any name registered
  in `vt` as a `DataType`-tagged Type, plus the five surface
  primitive names mapped to `(Prim (Byte))` / `(Prim (Int))` / etc.
  Renamed to `parseType` since CoreType is no longer the full type
  universe. (Per audit fold-in (C), one-grep at code time confirms
  no caller wants only-primitives-not-named-types.)
- The checker pass itself (`typeCheck` defn and helpers, including
  the per-Term-variant rules from §5 and the builtin signature
  table from §12).
- Wiring `typeCheck` into `main` between `elaborate` and `emitUnit`.
- New error strings for typecheck diagnostics (§11).

The bridge runs once: T8.A compiles bridge → bridge binary; bridge
binary compiles `src/compiler.talma` → `t9.clif`. From there the
tier self-hosts.

`src/compiler.talma` contains the same additions plus the cwTy
dogfood: param `(ty CoreType)`, body `match` instead of `switch`.

Bridge does NOT need to validate every annotation rigorously — its
job is to compile T9's source. The full rigour (all the diagnostics
in §11) ships in `src/compiler.talma`'s checker and gets exercised
at fixed-point check.

## 11. Diagnostics

Existing `lexDie` mechanism, prefix `tier9: `, format
`<file>:<line>:<col>: <reason>`. Per-error-class spellings:

- **Argument type mismatch.** `argument <i> of call to '<fn>': expected
  <T>, got <U>` (positioned at the argument expression). For builtins
  the same shape with the builtin name. Counting from 1 at the source
  level matches existing arity diagnostics.
- **Return type mismatch.** `return type of '<fn>': expected <T>, got
  <U>` (positioned at the return expression — for tail calls, at the
  tail call site; for fall-through, at the body's last expression).
- **If-branch mismatch.** `if branches differ: then has <T>, else has
  <U>` (positioned at the else branch; the else is the second-mover
  and the better source position for the user to fix).
- **Match arm mismatch.** Folds into "if-branch mismatch" since match
  lowers to TSwitch under T7. Diagnostic is `switch arms differ: arm
  has <T>, default has <U>`. Match-arm-vs-pattern: T7's
  `errVariantCrossType` already covers cross-variant; T9 adds
  `match scrutinee has type <T>; pattern names variant of <U>`
  (positioned at the variant name).
- **Accessor on wrong variant.** `accessor '<a>' applied to value of
  type <U>: expects <T>` (positioned at the call expression).
- **Builtin operand width.** `builtin '<op>' operand <i>: expected
  <T>, got <U>` (positioned at the operand).
- **Constructor field type mismatch (P2 only).** `field '<name>' of
  variant '<V>': expected <T>, got <U>` (positioned at the
  constructor argument).

Type-rendering for `<T>` and `<U>` in diagnostics uses the same names
the surface declares: `i8`, `i32`, `i64`, `ptr`, `noreturn` for
CoreTypes; the variant-type name for variant types. (This means
the diagnostic for `tyPtr` says `ptr`, not the synthesized internal
tag.)

All flow through existing `lexDie` (which prepends `errPrefix` and
writes to stderr).

**Diagnostic positioning.** Term nodes don't currently carry
line/col info — that lives on Surface nodes. The checker walks Term
trees, so getting source positions for a Term-level diagnostic
requires either:

- (a) Threading Surface positions through elaboration into Terms (a
  refactor across most of elabExpr's call graph).
- (b) Re-running the parse to recover positions for a failing Term.
- (c) Synthesizing a fresh per-elab gensym position the same way T7's
  match form does (every gensym position is unique within the
  source, so it can serve as a "checker error came from here"
  pointer, even if it doesn't match the user's exact source line).

**Decision (audit 2026-05-16):** (a) for the dogfood site (cwTy is
small, easily threaded), (c) elsewhere in T9 — with the audit's
per-diagnostic refinement: where a Surface position is genuinely
available at the diagnostic emit site without the broader Term-
position-threading refactor, use it. Concretely: defn parameter
type mismatches at call sites have the call's Surface position
available (the `s` parameter to elabExpr carries it, and the
checker can be invoked with the Surface tree alongside the Term
tree if useful). Threading that for the call-arg-mismatch and
return-type-mismatch diagnostics doesn't require the full refactor;
it's a per-diagnostic decision made at code time. The fall-through
for cases where no Surface position is available: gensym position
per (c).

A more thorough position-threading refactor is its own polish item,
deferred to T9b or later.

## 12. Diff budget

Soft cap is ~500 LOC per invariant 1. T9's split under the
recommended P2 + split + escape-hatch strategy:

- `(data CoreType ...)` declaration: 7 LOC (the data form). Hand-
  rolled tyI8..tyNoreturn defns deleted: -10 LOC.
- Type representation helpers (Type comparison, rendering for
  diagnostics): ~30-50 LOC.
- `parseType` (renamed from `parseCoretype`, extended to lookup
  variant-type names in vt): ~20 LOC of net change.
- Checker pass (`typeCheck` and per-Term-variant rule helpers):
  ~150-250 LOC. The biggest chunk; most of this is the per-variant
  Term-walk rules.
- Environment threading (a small scope-like type environment, only
  used inside the checker): ~30 LOC.
- Wiring `typeCheck` into `main`: ~5 LOC.
- New error-string declarations (per §11): ~15 LOC.
- Builtin signature table (the per-builtin operand and result
  types): ~30 LOC.
- cwTy dogfood: net +5 LOC (replace switch with match; replace
  hand-rolled tag defns with the synthesized ones from the data
  declaration).

**Total estimate: 280-410 LOC of net change.** Under the 500 LOC
soft cap. The biggest unknowns are the checker's per-Term-variant
rules (some may be shorter than estimated); the diagnostic
infrastructure (some position-threading work in cwTy may surface
churn).

The escape hatch (i64 as untyped during migration) is what keeps
the count this low. Without it, the migration sweep of every
variant-typed annotation would push T9 several hundred LOC over.

## 13. Out of scope

Recorded explicitly so option-preservation lens applies:

- **Type inference.** Future arc. Every binding's type is either
  declared or trivially propagated (literal, let-binding from a
  typed value).
- **Polymorphism.** Future arc. T9 has no type parameters.
- **Generic types.** No `List[A]`-style declarations.
- **Subtyping.** Beyond the integer-width relaxation in §7, no
  subtyping. The narrow-to-i64 widening is scoped to that one
  boundary.
- **Type-aliased newtypes.** Future arc.
- **Effect tracking.** Future arc.
- **Bulk migration of `(t i64)` to `(t Term)` etc. across
  compiler.talma.** T9b (or whatever number the migration tier
  takes). This is the deferred bulk under the P2 + split strategy.
- **Term-level position threading for full diagnostic accuracy.**
  Spelled out in §11 — current proposal accepts gensym-position
  fallback for non-dogfood sites.
- **Removing the i64-as-untyped escape hatch.** Lives until the
  bulk migration tier deletes the last unannotated site.
- **Polymorphism over CoreType vs variant types.** No `(ty CoreType
  | <Variant>)`-style unions. Each parameter's declared type is one
  thing.
- **Exhaustiveness checking on match.** Still T9+. The check
  becomes possible once the scrutinee's variant set is recoverable
  from a static type. P2 makes that recovery possible. Deciding
  whether to do exhaustiveness here or defer to a later tier:
  defer, per the option-preservation rule. T7's mandate of `_`
  arms remains in place.

## 14. Audit resolutions (2026-05-16)

All eight decision points resolved by audit:

1. **P1 vs P2.** P2 with the split. T9 = surface extension +
   checker + cwTy dogfood + bounded migration; T9b (or T10) =
   bulk migration sweep. T9b is genuinely sequenced — auditor
   confirmed.
2. **Type representation.** Approved with refinement: extend
   `Prim`'s discriminator to cover Fungal's eventual primitive
   vocabulary now (forward-consistency with the surface-shift
   arc).
3. **Layering between `(data Type ...)` and `(data CoreType
   ...)`.** Collapse them. CoreType declares the surface
   vocabulary AND serves as `Prim`'s payload. TupleType drops
   out under (a). See §4.
4. **Dogfood site.** Approved: cwTy via `(data CoreType ...)`
   and match.
5. **Tuple typing.** Approved: (a) flat with raw-tuple escape
   (a.2). Hand-rolled tuple count (~10-15) confirmed during
   code work; if it balloons, T9b's PROPOSAL surfaces it.
6. **Narrow-type policy at function entry.** Approved:
   post-widening i64 inside bodies; declared narrow type only
   at extern-call boundaries. The integer-width carve-out at
   call sites is the boundary that's already in the elaborator.
7. **Restrictive-tier strategy.** Approved: split + i64-as-
   untyped escape hatch.
8. **Position threading.** Approved with refinement: per-
   diagnostic positioning where Surface position is available
   without the broader refactor. Decided at code time per
   diagnostic.

Implementation-time fold-ins from the audit:

- **(A) Diagnostic vocabulary stays at the surface form.**
  Diagnostics render `i8`/`i32`/`i64`/`ptr`/`noreturn` (matching
  what the user wrote in source), even though the internal
  CoreType vocabulary is `Byte`/`Int`/`Long`/`Ptr`/`Noreturn`. A
  future surface-shift tier updates both. §11 already commits
  to this; reaffirmed.
- **(B) In-source comment marker for the i64 escape hatch.** At
  every checker site that accepts `i64` against a variant-typed
  parameter (or vice versa), include a comment of the form
  `; T9 escape hatch: i64 accepts any variant-typed value during
  migration; T9b removes`. This makes the migration tier's grep
  job trivial.
- **(C) parseType rename.** parseCoretype → parseType. Audit a
  one-grep at code time: do any of `collectExtern`,
  `parseOneParam`, etc. legitimately want only-primitives-not-
  named-types? Probably not (anywhere a type is parsed, named
  types should be valid), but worth confirming before the
  rename ripples.

## 15. Carry-forwards

Polish backlog at start of T9 is empty (no prior carry-forwards
known; T8's polish slot was the post-T5c cleanup). New limitations
surfaced during T9 work get journaled for the post-T9 polish slot.

Specifically, the i64-as-untyped escape hatch is its own
carry-forward to T9b; the position-threading gap (§11) is a
carry-forward likely to T9b or later. Those are deferred-by-design,
not unresolved-bugs.

## 16. Note on option-preservation framing

T9 is the tier where the strong-typing endpoint per invariant 7
becomes load-bearing. The basic-checking arc is the first non-trivial
type-system commitment. Decisions made here echo:

- **What does this preclude?** The narrow-as-i64-post-entry rule
  (§7) is a small subtyping carve-out. It's option-preserving
  because it scopes narrowly to the existing emitter behavior; a
  future tier that wants strict narrow-typed bodies can refine the
  rule (it's a carve-out, not a baseline subtyping commitment).
- **The i64-as-untyped escape hatch (§8)** is an explicit option-
  preservation move. The hatch is the migration tool, not a type
  system feature. A future tier deletes the hatch when no live use
  remains; it does not become a permanent type-system feature.
- **Tuple typing path (a) plus raw-tuple-escape (a.2)** preserves
  the option of a future structural-tuple type. The raw-tuple
  escape doesn't preclude later refinement; it scopes the i64-tuple
  treatment to the migration window.

The escape hatch is the migration tool: T9 lands the surface
extension and the checker, T9b sweeps the bulk, and the hatch
deletes itself when the last unannotated site migrates. Auditor
confirmed at audit time that T9b is genuinely sequenced behind T9
— same shape as T4 followed T3 and T8 followed T7. The
option-preservation argument holds.

This proposal is dense because the substrate audit in §2 surfaced
a load-bearing scope question that the brief did not pre-decide.
The audit picked P2 with the split.
