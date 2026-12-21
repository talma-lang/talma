# T11+ proposal: arc-shape for first-class functions and closures

This is an **arc-shape** PROPOSAL for the closures arc named in
DESIGN.md §13. It frames the work that lies between T10b2b's
freeze and the eventual landing of first-class function values
with capture, but it does NOT commit to a per-tier sequence. The
introducer tier's per-tier PROPOSAL stages after this arc-shape
discussion resolves.

DESIGN.md §13 names the arc:

> **The first-class-functions and closures arc.** Lambda values,
> closure capture (eventually with explicit RC or arena, see
> runtime arcs below). Calls become curried by default with
> multi-argument call-site sugar; partial application becomes
> natural. This is the largest single ergonomic shift in the
> post-bootstrap chain — the place where `compiler.talma` stops
> being recursive-helper-heavy and starts looking fluid.

Five questions the arc-shape proposal answers, the audit
resolves before per-tier scoping begins.

> **Decisions against current state.** This arc is decided
> against T10b2b.A. The basic-checking arc's gains — type
> checker, T10b2a's reroute invariant, the narrowed structural
> bridge in tEq — are now substrate, not commitments to revisit.
>
> **Bug vs limitation.** Closures may surface places in T10b2b.A
> where some shape doesn't compose with first-class function
> values. Frame those as stage-of-development feature gaps the
> arc surfaces, not defects T10b2b shipped with — same protocol
> shape that produced the T10b1 / T10b2a / T10b2b splits in the
> basic-checking arc.

## 1. Substrate audit (what T10b2b.A has and lacks)

### 1.1 What the substrate already has

- **`Term::TCall (np i64) (nl i64) (args i64) (n i64)`** — calls
  go by name slice. The callee is identified by `(np, nl)`, not
  by a value. `tcCall` and `emitCallValue` look the name up in
  the program's fn-table.
- **`Term::TTailCall`** with the same shape — tail calls also
  go by name.
- **`(data FnSig (FnSig (params i64) (ret Type) (conv CallConv)))`**
  declares the signature shape: param list, return type, calling
  convention. Per-FnEntry, attached to a name in the fn-table.
- **`(data Type)` with three variants:** `Prim (kind CoreType)`,
  `DataType (np) (nl)`, `FnType (params) (nParams) (ret)`. The
  `FnType` variant exists in the type representation (line 371)
  but is constructively unreachable today — `parseType` does not
  emit it, and tEq's structural-comparison arm at line 2273
  notes "FnType / unknown: not equal."
- **`scopeFromParams` / `scopeExtend`** (line 1486+) — the
  elaborator maintains a lexical scope of bound names; it tracks
  *names* (cons-list of np/nl slices), not values.
- **`eenvExtend` / `eenvLookup`** — the emitter's value
  environment maps bound names to Cranelift SSA value-ids. Also
  cons-list-shaped.
- **Cranelift `return_call`** as the lowering target for
  TTailCall (DESIGN.md §11). `CallConv::Tail` is internal-only,
  not ABI-stable.

### 1.2 What it lacks

- A Surface form for lambda. No `(fn ...)` or `(lambda ...)`
  introducer; the parser doesn't recognise one.
- A Term node for lambda values. Calls are by-name today; no
  Term node carries a function value.
- A Term node for indirect call (call by value rather than by
  name).
- An emit-time mechanism for closure environments. Cranelift's
  `call_indirect` is the lowering target for indirect calls but
  the source-side capture-and-store machinery isn't there.
- Type-checker rules for FnType-typed values. tEq's FnType arm
  at line 2273 returns 0 unconditionally — fine while FnType is
  unreachable, but load-bearing once introducers produce FnType
  values.
- An emit-path branch for FnType in `typeToEmitTag` and
  `cwAnyTy`. Both helpers' comments at lines 2805-2809 already
  flag this: "FnType is constructively unreachable from any
  current emit site (no defn declares an FnType-typed parameter
  or return) but falls through to the Prim path which would
  mis-dispatch; if a future tier introduces FnType emit sites,
  this helper extends." This arc is that future tier.

## 2. Tier breakdown — candidates, not commitments

The closures arc is the largest single shape change in the
post-bootstrap chain (DESIGN.md §13 calls it "the largest single
ergonomic shift"). It does NOT land in one tier. Plausible tier
candidates, framed by what each delivers and what it
preconditions:

### Candidate A: lambda-as-introducer (no capture)

A surface form `(fn (params) ret-type body)` that elaborates to
a new Term node `TLambda` (or similar). The lambda's body
elaborates in scope but **captures nothing** — it can only
reference its own parameters and top-level names. Source-level
syntax for lambda values exists; first-class function values
exist in the Term IR; the type checker tracks them as FnType.

Lowering: each TLambda creates a synthesized top-level defn (a
"lambda lifting" rather than a closure record), and the
expression evaluates to a function pointer. `tCall` extends to a
new variant `TCallIndirect` (or refines `TCall` to dispatch on
"name vs value"); the emitter emits Cranelift `call_indirect`
when the callee is a value rather than a known name.

**What this delivers:** first-class function values (passable as
arguments, returnable from defns, bindable in let). `compiler.talma`
sites that are recursive-helper-heavy and only need to pass
"behaviour" (e.g. `collectRefs` walking Term variants with a
visitor) become eligible for fluid rewrites — but only those
that don't capture.

**What this preconditions:** Cranelift `call_indirect` lowering;
type-checker FnType handling; emit-path FnType handling
(typeToEmitTag, cwAnyTy extension).

**What it precludes:** nothing the chain hasn't earned. The
no-capture restriction is what makes it tractable as a first
step; the next tier earns capture.

### Candidate B: closure capture

The lambda body can reference names from its enclosing scope
that are not parameters. The lowering produces a closure record
— a heap-allocated tuple containing (function pointer, captured
values) — and emits `call_indirect` against the function-pointer
slot with the closure record as a sidecar argument.

**What this delivers:** lambdas that reference enclosing-scope
bindings. `compiler.talma`'s recursive-helper-heavy patterns
(closures over `fns`, `data`, `vt` etc. that are threaded down
every elab\* recursive call) become eligible.

**What this preconditions:** a memory model decision (§3 below)
— where do closure environments live? Today's leak-everything
strategy works for one-time allocations but closures multiply
the allocation rate.

**What it precludes:** nothing intrinsic. The decision space for
how to represent the closure record (boxed vs unboxed, RC vs
arena vs leak, monomorphised vs uniform) intersects with the
runtime-semantics arcs (DESIGN.md §13). The introducer-tier
choice should not pre-decide that intersection.

### Candidate C: bulk dogfood

`compiler.talma` rewrites recursive-helper-heavy patterns to use
closures. The 24 elab\* family defns thread `(sc fns data vt
curConv tail)` through every recursive call; after Candidate B
those threadings become closures over the shared environment.
Same shape as the T6 `(data ...)` bulk dogfood after T5c
introduced the form, or the T8 `(match ...)` bulk dogfood after
T7 introduced the form.

**What this delivers:** the source becomes meaningfully shorter
and more legible at the rewritten sites; the closure feature
gets exercised against real code.

**What this preconditions:** Candidate B (capture).

### Candidate D: indirect-call refinement

`(data Term)`'s `TCall` and `TTailCall` today carry name slices.
First-class calls need either a new Term variant
(`TCallIndirect`, `TTailCallIndirect`) or a discriminated `TCall`
that holds either a name or a Term. The choice matters for
option preservation: a flat new-variant approach lands cleanly
but doubles the call-handling surface in tcExpr / collectRefs /
emitValue / emitTail.

This candidate is more an internal-IR refinement than a
user-visible feature. It's a sub-decision under Candidate A but
worth surfacing separately so the question of how to extend the
call shape doesn't get absorbed silently.

### Candidate E: currying / partial application

DESIGN.md §13 names "calls become curried by default with
multi-argument call-site sugar; partial application becomes
natural." This is a downstream shape question, not a precondition
for first-class values. The chain's current call shape is
multi-arg-explicit (per [[project-no-currying]]); the question
of currying is malformed today and becomes meaningful only after
Candidates A/B land. The arc-shape proposal does NOT pre-decide
currying; it surfaces that the question opens once first-class
functions exist.

### Candidate sequencing (audit-resolved 2026-05-19)

Per audit: split (D) from (A). The basic-checking arc taught
that splitting precondition-from-introducer is often the cleaner
shape (T10b1 noreturn rule precondition → T10b2; T10b2a emit-path
extension → T10b2b). The split lets each tier earn its scope
honestly and makes the substrate-audit asks more focused.

Resolved sequence:

1. **T11**: indirect-call refinement (D) — extend the Term IR
   for indirect calls (TCallIndirect, TTailCallIndirect, or
   refined TCall), extend tcCall path, extend
   emitValue/emitTail dispatch. Lambda introducer NOT in scope.
   Dogfood: direct calls being indistinguishable in IR shape
   from indirect calls — exercise the new IR shape against
   existing direct-call code and prove it composes.
2. **T12**: lambda-as-introducer (A) without capture — surface
   form, TLambda Term node, lambda-lifting lowering to
   synthesized top-level defns, FnType propagation through tEq's
   structural rule, typeToEmitTag/cwAnyTy extension. Dogfood: at
   least one site that genuinely benefits from no-capture
   lambdas. If T12 surfaces no honest no-capture dogfood site,
   that's a finding worth surfacing — may suggest A and B want
   bundling.
3. **T13**: closure capture (B). New shape (closure records);
   the introducer-as-extension framing fits.
4. **T14**: bulk dogfood (C). Same precedent as T6 / T8.
5. **Currying decision (E)** opens once T12/T13 land; may earn
   its own tier or fold into a later shape.

The split is a recommendation, not a commitment — if the T11
substrate audit surfaces that the IR change is mechanically
small and the introducer needs it inseparably, the bundling can
be revisited. Default to splitting unless substrate forces
bundling.

## 3. Memory model for closure environments

Today's strategy is **leak everything** — `(data ...)`
constructors call `malloc` and never `free`; the compiler runs
to completion and the OS reaps. The synthesized constructor body
`(tuple ...)` lowers to malloc-and-store per DESIGN.md §6.

Closure capture introduces a new heap shape: a closure record
tuple containing (function pointer, captured value 1, captured
value 2, ...). Every lambda evaluation allocates one closure
record. The allocation rate goes up — every call to a function
that returns a closure allocates; every let-binding of a lambda
allocates; every passing of a lambda as an argument allocates.

Three options:

### Option M1: leak alongside, defer to runtime-semantics arc

The introducer / capture tiers use `malloc` for closure records
just like the existing `(data ...)` constructors. The compiler
keeps running to completion; the allocation rate goes up but the
strategy is the same. The runtime-semantics arc (DESIGN.md §13:
"Memory model: arena allocator with explicit scope reset, then
RC via injection pass") handles the migration when it lands.

**Why this preserves options.** The closure record's *shape* (a
heap tuple) is independent of the *allocation strategy*. Choosing
"malloc + leak" today doesn't pre-decide arena-vs-RC later; it
just defers. The runtime-semantics arc is also where the
existing `(data ...)` allocations would migrate, so coupling
closures to that arc rather than to the closures arc keeps the
migrations together.

**What this requires from the closures arc.** The closure record
shape stays simple: `(tuple <fn-ptr> <captured-val-1> ...)`. The
runtime arc can later wrap this in an RC header or move it into
an arena without the closures arc having to know.

### Option M2: couple with memory-model arc

Land closures and the runtime-semantics arc together, or
sequence them tightly. The first closure tier introduces a real
allocation strategy (arena or RC) at the same time it introduces
the closure shape.

**Cost.** Multi-feature tier. Closures are already large; adding
runtime-semantics work doubles the substrate audit and the
diff. Per [[project-strong-typing-commitment]] and option
preservation, packing arcs together when they're separable is
a pre-commitment.

### Option M3: stack-allocate non-escaping closures

Lambdas whose closure record is provably non-escaping (the
lambda is called but never stored or returned) can stack-allocate
the record. This is an optimisation, not a memory-model commitment.
Could land in the closures arc as an optional refinement, or
defer entirely.

**Cost.** Requires escape analysis — a static analysis pass over
elaborated Term trees. Substantive work; not aligned with
"introducer earns its tier" discipline.

### Recommendation: M1.

Closure records use `malloc + leak` until the runtime-semantics
arc lands. The closures arc focuses on the shape change
(first-class function values, capture, bulk dogfood); the memory
model migration belongs to a later arc and migrates closures
alongside the existing `(data ...)` allocations.

Per [[feedback-option-preservation]]: M1 preserves the option
for both M2-style coupling and M3-style refinement to land in
later tiers. Choosing M1 doesn't preclude either; choosing M2 or
M3 now would pre-commit the closures arc to runtime-semantics
work it doesn't need.

The audit may surface counter-arguments — e.g. closure
allocations being substantial enough that leak isn't viable for
self-hosting at all, or RC's interaction with closure capture
being subtle enough that designing the closure record without RC
in mind locks bad choices. Surface those if the substrate
suggests them; otherwise M1 is the option-preserving call.

## 4. Type-system implications

### 4.1 What the basic-checking arc already supports

T10b2b's checker has all the infrastructure to track function
values:

- `(data Type (FnType (params i64) (nParams i64) (ret Type)))`
  exists.
- tEq has an FnType arm at line 2273; today returns 0 because
  no FnType values flow through, but extending it to a structural
  comparison (param count match, per-position param-type match,
  return-type match) is mechanical.
- `tcCall` looks up signatures by name. A future
  `tcCallIndirect` (or extended `tcCall`) would type-check the
  callee expression to an FnType and compare it against the
  argument types' shape.

So the type-system implications are **bounded extensions** to
existing rules, not a new rule family. The basic-checking arc's
shape stays intact:

- Direct calls by name: existing `tcCall`.
- Indirect calls by value: new (or extended) `tcCallIndirect`
  reading FnType from the callee expression's type.
- TLambda introduces a value of FnType; `tcExpr`'s TLambda arm
  builds the FnType from the lambda's params and return.

### 4.2 What this surfaces vs what it surfaces tightening

**Surfaces tightening:**

- tEq's FnType arm currently returns 0; needs structural
  comparison. **Adding** a rule the checker shipped without is
  the same shape as T10b1's noreturn-as-bottom — not a defect
  T10b2b shipped with, a precondition the closures arc surfaces.
- The synthesizer (`synthCtorDefn`, `synthFieldAccessor`) declares
  parent variant types. Closure records are NOT declared via
  `(data ...)`; they're synthesized internally. The synthesizer
  doesn't need extension.

**Stays within existing rules:**

- The structural bridge for heterogeneous-array element loads
  (the narrowed bridge from T10b2b) covers Long↔FnType the same
  way it covers Long↔DataType: `(loadI64 ...)` returns Long, the
  result flows into a function-typed callee parameter, the
  bridge mediates. No new bridge case introduced.
- The noreturn-as-bottom rule (T10b1) covers
  `noreturn`-returning lambdas (e.g. a lambda that calls
  `lexDie` in its body) the same way it covers any noreturn
  return.

### 4.3 The substrate audit T11+'s introducer tier owes

When the introducer-tier PROPOSAL stages, its substrate audit
should answer:

- What does tEq's FnType structural comparison rule look like?
  Recommendation: param count + per-position param tEq + return
  tEq, with a sub-rule for noreturn-aware return comparison
  matching tcCall's existing tail-call shape.
- Where does TLambda land in tcExpr's match? Probably alongside
  TCall as a sibling arm.
- How do indirect-call types propagate? `(let f (fn (x i64) i64
  (iadd x 1)) (f 3))` — `f` binds to FnType; the call site
  type-checks `f` to FnType, then checks `args` against the
  FnType's param-type list.

These belong in the introducer-tier PROPOSAL, not the arc-shape
PROPOSAL.

## 5. Reroute invariant carry-forward

T10b2a established the invariant: every emit-time `primKind`
access goes through `typeToEmitTag` or `cwAnyTy`. T10b2b
preserved it through the bulk migration.

The closures arc introduces FnType values flowing through the
emit path:

- A defn that takes a function-typed parameter: `(defn higher
  ((f FnType[(i64) i64])) i64 ...)` (notation tentative).
  `cwWriteParamTypes` renders the param type via cwAnyTy.
- A defn that returns a function-typed value: `(defn make-add
  ((x i64)) FnType[(i64) i64] ...)`. `cwFnRet` renders the
  return type via cwAnyTy.
- A call to a function-typed value: `(callIndirect f args)`.
  `emitCallValue` (or the indirect-call sibling) dispatches on
  the callee's return type.

Today's `typeToEmitTag` handles `Prim` and `DataType`:

```
(defn typeToEmitTag ((ty Type)) i64
  (if (icmpEq (getField ty 0) (tagDataType))
      (tagLong)
      (getField (primKind ty) 0)))
```

FnType values are heap-pointer-shaped at runtime — function
pointers in `call_indirect` lower to `i64` values (Cranelift
addresses). So the helpers' extension is structurally identical
to T10b2a's DataType extension:

```
(defn typeToEmitTag ((ty Type)) i64
  (if (ior (icmpEq (getField ty 0) (tagDataType))
           (icmpEq (getField ty 0) (tagFnType)))
      (tagLong)
      (getField (primKind ty) 0)))
```

And `cwAnyTy` extends symmetrically: FnType renders as `i64`.

**The reroute invariant carry-forward is mechanical.** The
helpers' commentary at T10b2a already names this — "if a future
tier introduces FnType emit sites, this helper extends." The
closures arc is that future tier. Same shape change as T10b2a
made for DataType.

**No additional emit-time primKind sites have appeared since
T10b2a.** Verified against T10b2b.A: the five non-helper
primKind sites are tEq's Prim-vs-Prim arm, tIsLong, tIsNoreturn,
parseOneParam's noreturn-as-param check, and the helpers
themselves. All type-checker, all tagPrim-guarded. The reroute
invariant is preserved.

The introducer-tier PROPOSAL spells out:
1. The `typeToEmitTag` extension to handle FnType.
2. The `cwAnyTy` extension to render FnType as `i64`.
3. Whether the extension lands as a precondition tier
   (T11a-style) or inline within the introducer tier.

The branch-coverage gap precedent from T10b2a applies: the
introducer tier likely produces FnType values that exercise the
new branches at its freeze, so the precondition split that was
needed for T10b2a (where T10b2a's own source produced no
DataType returns at emit time) may not be needed here.

## 6. Option-preservation discipline at the introducer

The introducer tier's surface choices commit shape. Per
[[feedback-option-preservation]] the discipline is: ask "what
does this preclude later?", not "what is Talma?" or "what is
Talma not?"

### 6.1 Lambda surface form

The introducer-tier PROPOSAL picks one of:

- **(L1) `(fn (params) ret-type body)`** — explicit-args-explicit-return,
  multi-arg, matching `(defn ...)` shape. Most option-preserving:
  the call shape is multi-arg-explicit (per
  [[project-no-currying]]); a future surface-shift to
  curried-by-default (DESIGN.md §13) is a separate decision
  later.
- **(L2) `(λ params . body)`** — single-arg, curried, ML-shape.
  Pre-commits the call shape to currying. Per
  [[project-no-currying]], currying is malformed today; choosing
  L2 at the introducer pre-decides a shape the chain hasn't
  earned.
- **(L3) `(fn arg body)`** — single-arg, curried, S-expr
  surface. Same pre-commitment.

**L1 is the option-preserving choice.** Currying becomes
meaningful at the surface-shift arc when first-class functions
exist *and* the surface shifts to ML-family. Choosing L1 today
doesn't preclude L2/L3 later (the surface-shift can change the
spelling); choosing L2/L3 today pre-decides the call shape.

### 6.2 Capture shape

Where can lambdas appear, what shape do captures take?

- **(C1) Capture-by-value, all enclosing names.** The closure
  record stores copies of every captured value. Most option-
  preserving today (no mutation in T10b2b, so by-value is the
  only consistent shape).
- **(C2) Capture-by-reference.** Pre-commits to a mutable cell
  shape that doesn't exist yet. The chain has no mutable bindings;
  C2 surfaces a feature the chain hasn't earned.
- **(C3) Explicit capture lists.** Lambda surface includes a
  `[capture-name1 capture-name2 ...]` clause. Pre-commits to a
  Rust-closures shape; C++/Rust have it because they have
  multiple capture modes; T10b2b has only one mode (immutable
  copy).

**C1 is the option-preserving choice.** No mutation today means
no capture-mode decision; C1 with implicit by-value capture
leaves the door open for C3 if a future tier adds mutability and
needs to disambiguate. C2 pre-commits to mutability the chain
hasn't earned.

### 6.3 Function-value flow

How do function values flow through the language?

- **(F1) First-class — anywhere a value can appear.** Most
  option-preserving. Function values can be let-bound, passed as
  arguments, returned from defns, stored in tuples, returned
  from match arms. Symmetric with every other value type.
- **(F2) Restricted — only as call arguments / direct call
  positions.** Pre-commits to a "function value can be passed
  but not stored." Restricts what bulk dogfood can rewrite. Per
  [[feedback-option-preservation]] this is a hard exclusion of a
  shape the chain otherwise supports.

**F1 is the option-preserving choice.** Symmetry with other
values. The basic-checking arc treats every Type uniformly; F1
extends FnType into that uniformity.

### 6.4 Lambda-lifting vs closure-record at no-capture

Candidate A (no-capture introducer): even without capture, a
lambda needs *some* lowering. Two shapes:

- **(N1) Lambda-lifting to a synthesized top-level defn.** The
  lambda's body becomes a top-level `(defn __lambda_<gensym>
  ... body)` plus the lambda expression evaluates to a function
  pointer. No closure record needed (no captures).
- **(N2) Closure record with empty capture list.** The lambda
  always allocates a closure record, even with no captures, for
  uniformity with the capture case.

**N1 is more option-preserving for the no-capture introducer**
because it doesn't pre-decide the closure record shape. The
capture tier (Candidate B) chooses the closure record format
when it actually has captures to store; the no-capture introducer
gets away without that decision.

The trade-off: a future tier that wants ALL lambdas to use
closure records (e.g. for debugging uniformity, or for a future
runtime that walks closure records as roots) would have to
migrate N1's lambda-lifted shape to N2's closure-record shape.
That's a real cost. But it preserves the introducer-tier choice
to be small — N1 lands cleanly in T11; the closure record
format earns its own tier.

### 6.5 What the introducer-tier PROPOSAL spells out

The arc-shape PROPOSAL lands the option-preservation reasoning
as a frame; the introducer-tier PROPOSAL commits the specific
choices. Recommendations carried forward:

- L1 (multi-arg-explicit lambda surface).
- F1 (first-class function values).
- N1 (lambda-lifting at no-capture introducer; closure records
  earn the capture tier).
- Capture shape (C1) lands at the capture tier, not the
  introducer.

## 7. The closures arc may surface places in T10b2b.A's source

Per [[feedback-bug-vs-limitation]], any place where T10b2b.A's
shape doesn't compose with first-class function values is a
**stage-of-development feature gap**, not a defect T10b2b shipped
with. The same protocol shape that produced the basic-checking
arc's splits applies:

- If the introducer-tier substrate audit surfaces a place where,
  e.g., the elaborator's by-name call resolution can't accept a
  by-value caller, frame it as "T10b2b's elaborator was right
  for T10b2b's conditions; the introducer extends it for the
  closures-arc conditions." Not a fix.
- If `tcCall` requires extension to handle indirect calls, same
  framing.

The arc-shape PROPOSAL doesn't pre-empt these findings; it
acknowledges that the closures arc, like the basic-checking arc,
will encounter substrate that doesn't yet compose with the new
shape, and the protocol response is to surface and split.

## 8. Open questions for the audit

1. **Tier breakdown commitment.** §2's recommended sequence is
   T11 = indirect-call refinement + lambda-as-introducer (no
   capture); T12 = capture; T13 = bulk dogfood. Is this the
   right shape, or does the audit prefer a different
   decomposition (e.g. (A) without (D), or (A)+(B) bundled)?
2. **Memory model option M1 (leak alongside, defer).** §3
   recommends M1; the audit calls.
3. **Reroute invariant extension shape.** §5 spells out the
   helpers' extension. Should the extension land as a separate
   precondition tier (T11a-style) or inline within the
   introducer tier? §5 notes the branch-coverage gap precedent
   from T10b2a may not apply here.
4. **Option-preservation choices** (§6.5): L1, F1, N1, C1
   deferred to capture tier. The audit's call on each.
5. **Anything else the substrate audit surfaces** that the
   arc-shape framing missed. Same precedent: the closures arc
   may have load-bearing preconditions the arc-shape audit
   doesn't anticipate.

## 9. Out of scope for the closures arc

Per [[feedback-option-preservation]]:

- **Currying / partial application.** DESIGN.md §13 names this
  as part of the closures arc but it's downstream of (A)+(B);
  per [[project-no-currying]] the question is malformed today.
  Earns its own decision after first-class functions land.
- **Polymorphic function types.** A `(forall a. (a) -> a)`-
  shape is a polymorphism-arc concern. Function types in this
  arc are monomorphic (declared param and return types).
- **Effect rows / algebraic effects.** DESIGN.md §13's effect-
  rows arc requires polymorphism + closures + CPS lowering.
  Closures is a precondition; the effect-rows work belongs to
  its own arc.
- **Memory-model migration.** §3 defers to runtime-semantics
  arc.
- **Escape analysis** (M3 from §3). Optional refinement; not
  required.
- **Pretty error messages, REPL.** DESIGN.md §16 names these as
  blocked on closures + GADT support. Closures alone doesn't
  unblock.
