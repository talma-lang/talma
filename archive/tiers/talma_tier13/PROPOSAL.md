# T13 proposal: closure capture

T13 is the third tier of the closures arc, scoped per the
arc-shape PROPOSAL (`../talma_tier11/ARC-PROPOSAL.md`) and the
audit-resolved sequence (2026-05-19): T11 = indirect-call
refinement (frozen); T12 = lambda-as-introducer no-capture
(frozen); T13 = closure capture (Candidate B); T14 = bulk
dogfood.

T13's one feature: extend `(fn (params) ret-type body)` so the
body can reference names from the enclosing scope that aren't
parameters. Lowering produces a closure record — a heap-
allocated tuple `(fn-ptr, captured-val-1, captured-val-2, ...)`
— and the call site supplies the closure record as a sidecar
argument the lifted defn unpacks.

> **Audit resolutions (2026-05-21).** Six decision points
> resolved by the T13 audit:
>
> 1. **(§3) B4 — type-check the lifted body in place** against
>    a tEnv pre-seeded with capture types. Honest typing; no
>    structural-bridge expansion.
> 2. **(§5) R1 — uniform representation, with the
>    no-capture-vs-capture refinement (mid-implementation,
>    2026-05-21).** Every FnType-typed value is a closure-
>    record pointer (1-slot for no-capture, N+1 slots for N
>    captures). emitFnRef and emitLambdaValue both allocate
>    closures. **Lifted FnSigs prepend `__closure: Ptr` only
>    when captures are non-empty** — no-capture lifted defns
>    keep T12.A's shape. User defns (bufGrowCap, applyI64Fn)
>    keep their source signatures unchanged. Call-site emit
>    dispatches on whether the callee's FnSig has __closure.
>    See §5 for the refinement detail; the "T11 regression"
>    framing is fully rescinded.
> 3. **(§4) C-f — typeCheck-returning-rewritten-Terms.**
>    Sub-decision: parallel walker (`captureRewriteDefns`),
>    not tcExpr signature extension. Pass order:
>    `elab → captureRewriteDefns → liftLambdas → typeCheck →
>    emit`.
> 4. **(§7) C2 deferral stays deferred.** T13's structural
>    single-site dogfood doesn't surface deep variable-callee
>    tail recursion. T14 or later earns C2 if substrate
>    surfaces it.
> 5. **(§8) D2 — let-bound capture dogfood.** Forces typeCheck-
>    time capture-typing at T13 instead of deferring tangled
>    with bulk migration at T14. Synthetic structural site;
>    freeze README documents structural-only nature (T12
>    precedent).
> 6. **Single tier.** Carry-forwards compose at ~330 LOC; no
>    precondition forces a split. If implementation surfaces
>    substrate the audit-time framing missed, revisit
>    mid-flight per [[feedback-surface-resistance]].
>
> **Bridge.** Second bridge tier in nine — `bootstrap/`
> directory; T12.A parses T13's source structurally but its
> elab + lift don't populate captures, so the dogfood site
> rewrites back to no-capture forms in the bootstrap source.
>
> **Framing correction the audit caught.** R1's bufGrowCap
> signature change is not a "T11 regression" — T11.A stays
> read-only and untouched per §2 invariant 8. T13.A inherits
> T12.A's source as a starting point and rewrites bufGrowCap's
> signature for T13's conditions. Per [[feedback-decisions-
> against-current-state]] this is the normal shape every tier
> takes; not a reversal.

> **Decisions against current state.** T13 is decided against
> T12.A's source. T12 is substrate now: TLambda variant exists
> with line/col fields, the lift pre-pass between elaborate and
> typeCheck is established, feenv keys on (sigIdx, FnSig) at
> emit, paramSigs preamble is parallel to fnRefs, the elabCall
> scope fallback routes variable callees through TCallIndirect
> with TVar callees. Per [[feedback-decisions-against-current-
> state]]: T12's V2 + lift-pre-pass + tcExpr-TLambda-just-
> returns-FnType strategy was right for T12's no-capture
> conditions. T13 extends the strategy for capture conditions;
> not a reversal — a new decision for new conditions.

> **Bug vs limitation.** T12.A's `elabLambda` at line 2008
> elaborates the lambda body in `bodySc = (scopeFromParams
> params)`, deliberately discarding the enclosing `sc`. Per the
> T12 PROPOSAL §5.3 commitment, "T13 will remove the discard
> once capture lands." That removal is exactly T13's scope.
> Frame as stage-of-development feature gap T12 named openly,
> not a defect T12 shipped with.

## 1. Goal restated

After T13:

- `elabLambda`'s body elaboration runs against the enclosing
  scope `sc` extended with the lambda's params, not just the
  params-only scope. Free variables in the body resolve to
  enclosing-scope bindings.
- A capture analysis identifies which enclosing-scope names
  the body actually references (free variables minus params
  minus top-level names).
- TLambda carries the capture list (the (np, nl) slices for
  each captured name) alongside its existing fields.
- The lifted defn synthesized by liftLambdas takes an extra
  closure-pointer parameter `__closure` (a `Ptr`); the body's
  references to captured names are rewritten to
  `(getField __closure i)` reads.
- The lambda *expression* lowers to a closure-record allocation
  (`malloc + per-slot store`) producing a heap pointer. The
  pointer is the closure value.
- `applyI64Fn`-shape direct calls of a captured-FnType-typed
  callee become two-stage: read the function pointer from the
  closure (slot 0); pass the closure pointer alongside the
  user-supplied args. This requires a representation extension:
  the runtime value of a function-typed binding is no longer a
  bare i64 function pointer, it's a closure-record pointer. A
  uniform-representation choice (every lambda — capturing or
  not — becomes a closure record with slot 0 = fn-ptr) is the
  audit-asked decision (§5).
- The dogfood site captures at least one enclosing-scope
  binding so emit-time closure-record allocation, sidecar
  passing, and slot-read in the lifted body are all live at
  freeze.

T13 does NOT introduce:
- Bulk migration of recursive helpers to closures. T14.
- Recursive lambdas at the surface (still no L1 self-name
  binder). Future tier.
- Capture-by-reference / mutable cells. C1 (capture-by-value)
  per ARC-PROPOSAL §6.2, audit-resolved.
- Allocation-strategy migration (RC, arena). M1 per ARC-
  PROPOSAL §3, audit-resolved — closure records use
  `malloc + leak` until the runtime-semantics arc.
- TTailCallIndirect for variable-bound callees. T12 carry-
  forward C2 deferred; substrate audit re-evaluates whether
  T13's bulk-dogfood-adjacent capture-heavy patterns surface
  the case (§7).
- Polymorphic / extern-conv / nested-lambda-returning surface
  extensions. Out of scope per ARC-PROPOSAL §9 + T12 PROPOSAL
  §15.

## 2. Substrate audit (against T12.A)

### 2.1 What T12.A already provides (capture-relevant)

T12 landed substantial machinery T13 reuses directly:

- **TLambda variant** at line 438+ carries (np, nl, line,
  col, params, ret, body). Capturing lambdas need a `captures`
  field — extension of an existing variant's field list, the
  synthesizer regenerates accessors automatically.
- **liftLambdas pre-pass** at line 2715 already walks every
  user defn body collecting TLambdas and registering FnEntry
  + DefnEntry pairs. Capture extends the registration: the
  lifted FnEntry's signature gains a `__closure` parameter;
  the lifted DefnEntry's body is the rewritten body (free
  vars become closure-slot reads).
- **emitLambdaValue** at line 4431 currently emits
  `func_addr.i64 fnN` against the lifted name. Capture
  extends to emit a closure-record allocation (the existing
  TTuple lowering at line 3768 with a malloc call is the
  template). The fn-ptr is stored at slot 0.
- **paramSigs preamble** at line 4654 emits sigref-only
  declarations for FnType-typed parameters. The closure
  record format means the paramSig's first element is now
  always `Ptr` (closure pointer) plus the user-declared
  param types — see §5 audit ask on the representation.
- **feenv** at line 3811+ keys on (sigIdx, FnSig). Capture
  doesn't change the keying but does change what the FnSig
  represents (one extra param: the closure pointer).
- **recoverIndirectCallSig** at line 4470 dispatches on
  TFnRef vs TVar. Capture's call-site shape is similar to
  T12's TVar-callee path; extension is in *what's passed*
  (closure pointer + user args) not the dispatch.
- **scopeContains** / **scopeExtend** / scope cons-list at
  line ~1882 already supports the capture analysis: walking
  the body's free variables, intersecting with the enclosing
  scope minus params minus top-level.
- **TGetField** Term variant + emit (line 3961, value-position
  arm and the existing `(loadI64 (iadd base (imul idx 8)))`
  shape) is the closure-slot read mechanism.
- **typeCheckGo** at line 2814 iterates over programDefns
  including lifted ones with their signatures' Param lists
  building the tEnv. Adding a `__closure: Ptr` parameter to
  the lifted FnSig and the corresponding tEnv binding gives
  the lifted body's tcExpr access to `__closure` for the
  rewritten getField reads — but the captured names'
  *original types* still need to flow through somehow (§3).

### 2.2 What T13 needs to add

- **Capture analysis at elab time.** A new helper walks the
  body Term collecting (np, nl, type) for each free variable
  resolving to an enclosing-scope (non-top-level non-param)
  binding. Output: a captures list attached to the TLambda.
- **TLambda variant extension.** Add a `captures` field
  (parallel array of (np, nl, type) 3-tuples). Synthesizer
  regenerates `tLambdaCaptures` automatically.
- **Body rewrite at lift time.** Each TVar in the body that
  resolves to a captured name rewrites to a TGetField
  reading `__closure` at the captured-name's slot. Rewritten
  body is what the lifted DefnEntry stores.
- **Lifted FnSig signature extension.** Lifted defn's params
  list grows from `params` to `((__closure Ptr) params...)`.
  ccTail conv. The closure pointer always lives at param 0.
- **Closure record allocation at emit time.** TLambda's emit
  no longer just lowers to func_addr.i64. It allocates a
  heap tuple `(malloc N*8)`, stores fn-ptr at slot 0, stores
  each captured value's vid at slot i+1, and returns the
  tuple's pointer.
- **Call-site bundling.** TCallIndirect / TTailCallIndirect
  emit must (a) extract the fn-ptr from the closure pointer
  via a load at offset 0, (b) pass the closure pointer as
  the first call arg, (c) follow with the user-supplied args.
- **Uniform representation decision (§5).** Whether to
  unify capturing and no-capture lambdas under one closure-
  record shape, or keep no-capture lambdas as bare function
  pointers and require dispatch-on-shape at every call site.
- **Capture-list type info threading through tcExpr.** The
  capture analysis happens at elab; the lifted defn's
  type-checking needs to know each capture's original type
  to type-check `(getField __closure i+1)` reads against
  that type. Either (a) the rewrite at lift time produces
  `(getField __closure i+1)` and the type checker sees
  i64-shaped reads (escape-hatch through the structural
  bridge) — sub-optimal because it loses captured types in
  the body's tcExpr; or (b) the captured types flow into
  the lifted defn's tEnv directly via a tEnv-extension
  point in typeCheckGo. See §3 and §6.

### 2.3 The four T12 carry-forwards

The relay prompt names four substantive carry-forwards. Each
one's substrate landing is named here; the audit asks in §9
formalize which decisions T13 owes.

**(CF1) Lifted-defn body type-checking under capture.**
T12.A's tcExpr-TLambda arm at line 2779 returns the FnType
without re-checking the body. Body checking happens through
typeCheckGo's iteration over the lifted defn at line 2814,
which builds the tEnv from the lifted FnSig's params list
only (no enclosing-scope tEnv). At T12 this is fine because
no-capture means the body needs nothing beyond its params.
At T13 the body references captured names; the lifted
defn's tEnv must include them.

The substrate landing has two viable shapes. Both are
detailed in §3; the resolution lives in §9 audit ask 1.

**(CF2) Closure record lowering.** The shape question splits
along the uniform-representation axis: every lambda is a
closure record, or only capturing lambdas are. §5 details
the two shapes; §9 audit ask 2 calls.

**(CF3) TCO through variable callees (C2 deferral).** T12's
C1 emits TCallIndirect for variable-bound callees even in
tail position. T13's bulk-adjacent dogfood may surface deep
recursive sites that stack-grow because of C1's deferral.
The substrate audit reads this empirically: if T13's
chosen dogfood is deep-recursive, the case lands in T13;
otherwise it stays deferred. §7 details.

**(CF4) Extern-conv FnType surface.** Not T13's concern
unless capture interacts with the extern surface. The
substrate audit at this stage doesn't see an interaction —
captures are over Talma values; extern functions are
top-level by-name calls. No T13 work. Stays deferred.

## 3. Lifted-defn body type-checking under capture (audit ask 1)

T12.A's tcExpr-TLambda at line 2779:

```
((TLambda _ _ _ _ params ret _)
  (fnSigToFnType (fnSig params ret (ccTail))))
```

The body is ignored at the introducer site; it's checked
through typeCheckGo's iteration over the lifted defn. But the
lifted defn at T12 has only the lambda's params as its
declared signature. T13 needs the captured-name *types*
visible to the lifted body's tcExpr.

Two shapes:

**(B1) Type-check the body at the introducer site, not in
the lifted defn.** tcExpr's TLambda arm extends:

```
((TLambda _ _ _ _ params ret body)
  (let bodyEnv (tEnvExtendCaptures
                  (tEnvFromParams params 0 (listLen params) 0)
                  enclosingEnv captures)
    (let bodyTy (tcExpr body bodyEnv fns vt ret line col)
      (let _ (tcRequire (ior (tIsNoreturn bodyTy)
                              (tEq bodyTy ret))
                          (addrOf errTcLambdaBody) line col)
        (fnSigToFnType (fnSig params ret (ccTail)))))))
```

`tEnvExtendCaptures` builds a tEnv with the captures at their
original types. The lifted defn body, when typeCheckGo runs
it, sees `__closure` as Ptr and the rewritten getField reads
yield Long via the structural bridge — escape-hatched.

The body type-checks **before** the lift rewrite. The lifted
DefnEntry's body (post-rewrite) doesn't need re-checking —
the rewrite is mechanical and preserves types modulo the
escape hatch.

**Cost.** tcExpr gains an arm that closes over enclosing-
scope tEnv. typeCheckGo must thread the enclosing tEnv into
tcExpr's TLambda arm, which T12.A does *not* do (tcExpr's
signature has no enclosing-tEnv parameter — the params-only
tEnv is built fresh per defn).

**(B2) Type-check both at introducer and in the lifted
defn, with explicit per-capture type annotation in the
lifted FnSig.** The lifted defn's signature carries the
captured names AS additional parameters with their original
types. The body rewrite replaces TVar reads with — wait, no
— if captures become explicit parameters then the body
references them by name (no rewrite needed) and the lifted
body's tEnv naturally includes them.

But this conflicts with the closure-record lowering: at
emit time the closure record is *one* heap tuple, not N
separate parameters. The signature would need to declare
N+1 parameters but the call site passes one closure
pointer. CLIF doesn't support that mismatch.

**Reject B2.** The signature has to match the call site.
Either captures are explicit params (no closure record;
trampoline or curried-style), or captures are slots of one
closure-record arg.

**(B3) Lifted FnSig has `__closure: ClosureRecord<Ts>`
parameter; the lifted body type-checks against an extended
tEnv that maps each captured name to its original type.**
The mapping is established by typeCheckGo — when iterating
to a lifted defn, it reads the TLambda's captures list (or
a parallel structure on the DefnEntry) and seeds the tEnv
with `(captureName → captureType)` *before* iterating the
body. The body's TVar reads to captured names resolve to
their original types in tEnv; the body's TGetField reads of
`__closure` (post-rewrite) yield Long via the structural
bridge.

Wait — under B3 the body has both kinds of reads: TVar
(captured-name reads, original type) AND TGetField
(rewrite). That's a double-handling problem. **Either rewrite
the body so all captured-name reads become TGetField
(loses original-type info, escape-hatch), OR don't rewrite
and let the body keep TVar reads against an extended tEnv
that knows the captured types.**

**(B4 — corrected B3) Don't rewrite. Lifted defn carries
the closure pointer as `__closure: Ptr`; lifted body keeps
its captured-name TVars; typeCheckGo, on entering a lifted
defn, seeds tEnv with the captures' original types from
the TLambda's captures list. Emit, on visiting a captured-
name TVar, reads the closure-record slot via `(loadI64
(iadd __closureVid (slot * 8)))`.**

Under B4:
- Type-check sees natural types (no escape hatch).
- Emit knows captured-name resolution: it walks the
  captures list to find slot index, emits a slot read
  against the `__closure` vid.
- The TVar Term node is unchanged; **the resolution
  happens at emit time, looking up the name in a captures
  table (per-defn) instead of (or in addition to) the
  eenv vid lookup**.

**Recommendation: B4.** Type-check sees natural types;
emit handles the closure-slot resolution. The lifted defn
needs a per-defn captures table at emit time (parallel to
how feenv tracks function-typed bindings).

The audit calls — B1 and B4 are both viable. B1 keeps the
lifted body's tEnv narrow but type-checks the body away
from its lifted location (slightly less local). B4 keeps
the lifted body's tEnv wide and type-checks it in place.

## 4. Capture analysis (free variable computation)

A walker over the lambda body Term computing the set of
TVar names that:
- Don't match any of the lambda's own params, AND
- Aren't top-level (i.e. don't resolve to programFns or
  programData), AND
- DO match a name in the enclosing scope `sc` at the
  introducer site.

Output: a list of (np, nl, type) 3-tuples — the captured
names and their declared types from the enclosing scope.

The walker runs at **elab time** because:
- Elab has the enclosing scope `sc` available.
- The body Term's structure is post-elab, so TVar nodes
  exist.
- The captures list is part of the TLambda variant; needs
  to be present at elab output.

But the **types** the captures need (for B4) come from the
enclosing tEnv, which doesn't exist at elab time —
type-checking runs after elab. Two sub-options:

**(C-a) Capture analysis at elab produces (np, nl) pairs;
type-check fills in types when iterating the lifted defn.**
typeCheckGo, on entering a lifted defn, reads the TLambda's
captures-name list, looks each up in the enclosing-defn's
tEnv at the *originating* introducer site, and seeds the
lifted body's tEnv with (np, nl, type). But this requires
the lifted defn to know which user-defn introduced it AND
where in that user-defn's tEnv the captures live —
information typeCheckGo doesn't natively carry across
lifted-defn iteration.

**(C-b) Defer the entire capture-analysis-and-rewrite to a
new pass between elab and lift, type-checking once for the
whole user-defn (gathering types into a per-introducer
captures-with-types list), then a separate lift pass that
records those types into the TLambda's captures field.**

Heavy: requires running type-checking twice (once before
lift, once after) or restructuring the pass order.

**(C-c) Capture analysis at elab produces (np, nl) only.
typeCheckGo, when visiting a *user* defn whose body
contains TLambdas, type-checks the user defn body normally
AND seeds a per-introducer captures-with-types side table
that liftLambdas reads to populate the TLambda captures
list.**

C-c needs typeCheckGo to participate in the lift pre-pass —
breaking the current ordering (elab → lift → typeCheck).

Actually there's a simpler shape:

**(C-d) Capture analysis at elab produces both name and
type. Elab maintains a parallel name→type "capture
context" passed alongside `sc`** — same shape as `sc`
itself but typed.

Wait — does T12.A already track types in scope? Let me
check. T12.A's `scopeExtend` at the elaborator level just
records names (np, nl), not types. The type information is
the type checker's domain.

But the **declared** types at parameter binding sites are
known at elab — `parseOneParam` produces a Param 3-tuple
(np, nl, ty), and the param's tEnv binding at type-check
time is just `(pNp p, pNl p, pTy p)`.

For captures inside a lambda body, the captured names are
either:
- Other params of the enclosing defn — types known via
  Param.
- Let-bound names in the enclosing defn — types come from
  the let value's tcExpr result, NOT statically available
  at elab.

That second case is the load-bearing one. Let-bound
captured names *can't* have their types known at elab time
without running tcExpr.

This argues against C-d. Captures from let-bound enclosing
names can only be typed during typeCheck.

**(C-e) Capture analysis at elab produces a name list
only. T13 augments typeCheck-vs-lift ordering: typeCheck
runs FIRST on the user-written defns (with TLambda nodes
in their bodies returning FnType per T12.A's existing
arm); during that pass, when tcExpr encounters a TLambda,
it computes the captures-with-types using the current
tEnv (which knows let-bound types because typeCheck has
already iterated past the let). The captures-with-types
get recorded onto the TLambda variant via a side-table
keyed by TLambda position. THEN liftLambdas runs, reading
the side-table to know each capture's type. THEN
typeCheck iterates over the lifted defns to verify their
bodies (with the capture types in tEnv).**

This restructures the pass order: `elab → typeCheckUserDefns
→ liftLambdas → typeCheckLiftedDefns`. The user-defn pass
populates the captures-with-types side table; lift reads
it; lifted-defn pass type-checks the lifted bodies with
the right tEnv.

**Cost.** Side table keyed by TLambda position. typeCheck
splits into two phases. liftLambdas reads the side table.

**(C-f) Capture analysis at type-check time, with the
captures recorded directly onto a (mutated) TLambda
variant — but T1+ has no mutation. So instead: typeCheck's
TLambda arm rewrites the TLambda Term into a new TLambda
with the captures field populated.**

Functional rewrite. The user-defn body passes through
tcExpr returning a *new* user-defn body Term tree with
TLambda's captures populated. The new tree is what
liftLambdas walks.

This is structurally clean: the existing typeCheck driver
discards body return types (line 2826's `(let _
(tcExpr ...))` discards the result), so a new typeCheck
that *returns* rewritten bodies is a real change but
contained.

**Recommendation: C-f.** typeCheck (or a new pre-pass that
mirrors typeCheck's tEnv-building) returns rewritten Term
trees with TLambda's captures fully populated. liftLambdas
runs after, reading the captures field directly from each
TLambda.

But this is a larger restructure than the audit-time
framing anticipated. The relay prompt asks "if the
substrate audit finds the carry-forwards above land
cleanly together, T13 stays a single tier; if any of them
precondition the others or surface load-bearing
precondition work, propose the split." This is the kind
of finding that suggests a split.

**Audit ask 1's actual question:** is C-e (side-table) or
C-f (functional rewrite) the right shape? And does the
implementation cost suggest pre-T13 work — a precondition
tier that establishes the pre-pass scaffolding before
capture lands?

## 5. Closure record shape (audit ask 2)

Two viable representations:

**(R1) Uniform representation.** Every lambda — capturing or
not — produces a closure record `(fn-ptr, capture-1, ...,
capture-N)`. Even a no-capture lambda becomes
`(fn-ptr,)` (single-slot tuple containing just the function
pointer). Every TCallIndirect / TTailCallIndirect call site
loads slot 0 and passes the closure pointer.

**Pro.** One representation. Every FnType-typed value has
the same physical shape (Ptr-to-closure). emit-time call-
site dispatch is uniform: load slot 0, pass closure pointer
+ user args. feenv shape is unchanged.

**Con.** Breaks T12.A's freeze — T12 emits no-capture
lambdas as bare function pointers via emitFnRefByName at
line 4412. Under R1 every T12 lambda site grows: the lambda
allocates a 1-slot tuple, the call site loads-and-passes.
The bufGrowCap T11 dogfood (still using TFnRef + plain
TCallIndirect) would also need migration to the closure
shape — but bufGrowCap takes no captures, so it would
become a 1-slot closure for every call. That's significant
.clif growth at every existing indirect-call site.

**(R2) Bifurcated representation.** Capturing lambdas are
closure records; no-capture lambdas stay bare function
pointers (T12's path). FnType-typed values now have two
physical shapes: function-pointer i64 OR closure-record
pointer i64. The call site needs to know which.

**Pro.** T12.A's no-capture lambdas keep their existing
emit shape. T11's bufGrowCap dogfood stays unchanged.
Smaller .clif growth.

**Con.** Two shapes for FnType-typed values. The call
site has to dispatch — but on what? The FnType type
itself doesn't carry the bifurcation. Either:
- Add a flag to FnType (capturing vs not). Visible in
  type signatures; complicates tEqFnType.
- Always dispatch via the closure-record shape, with
  no-capture closures using a tagged i64 (low bit
  distinguishing). Tagging is fungal-style; T13 hasn't
  earned the tagging infrastructure.
- Always treat FnType-typed values as closure-record
  pointers, even when emit knows statically that a
  particular value is a bare function pointer — generate
  a wrapper closure at the use site. Defeats the
  bifurcation's purpose.

R2's "Con" is structural: bifurcating without a
disambiguator at the value level forces the disambiguator
into the type or the surrounding context. None of the
sub-options are cheap.

**(R3) Uniform representation, but with a scope reduction.**
Like R1 — every FnType value is a closure-record pointer —
BUT only TLambda emit produces closure records; T11's
TFnRef + bufGrowCap dogfood-style by-name indirect calls
stay bare function pointers and continue to work via the
existing emitFnRefByName path. The bifurcation is between
*how the value was produced* (TLambda → closure record;
TFnRef → bare fn-ptr), not what the type says.

emit-time TVar callee path: the feenv tells you whether the
TVar came from a TFnRef-let-binding (bare fn-ptr, T11
shape) or from a closure-record (T13 shape). The dispatch
is at emit, not in the type.

But T12's dogfood passes a `(fn ...)` value — TLambda —
into an applyI64Fn-style helper whose parameter is FnType.
If the same parameter could in principle receive a TFnRef
value, the helper's body can't know which to expect.

Concretely: under R3, `applyI64Fn` at T12.A would only
handle bare-fn-ptr values; T13's capturing-lambda-passing
sites would need a separate helper applyClosureFn. The
bifurcation re-enters at the user level.

**Reject R3.** It hides a representation choice the user
has to honor.

**Recommendation: R1 (uniform).** The cost is real (T12.A's
no-capture lambdas grow into 1-slot closures, bufGrowCap
sites grow into 1-slot closures), but the alternative
either bifurcates the type system or breaks user
ergonomics. R1 keeps representation honest and forward-
preserving (T13's capture extension is a natural slot-
count growth, not a shape change).

**Pre-existing T11/T12 sites under R1:**
- T11's bufGrowCap TCallIndirect / TTailCallIndirect path
  (callOrTailcallIndirect at line 2459+): bufGrowCap is
  registered in fnRefs by name; the call site allocates a
  1-slot closure with `func_addr.i64 bufGrowCap` as slot 0,
  passes the closure pointer. The lifted... wait —
  bufGrowCap ISN'T a lifted defn; it's a user-written
  defn. Under R1, every call to bufGrowCap through the
  indirect path needs the call site to wrap the
  `func_addr.i64` in a 1-slot closure. The wrap can happen
  at emit time inside callOrTailcallIndirect's lowering
  path — emit-time wrapping, not source-level rewrite.
- T12's no-capture TLambda path: same shape. emitLambdaValue
  becomes "allocate 1-slot tuple, store func_addr.i64 fnN
  at slot 0, return tuple ptr".

**However, every direct-call site (TCall / TTailCall) is
NOT affected.** Direct calls go to known fn-table entries
by name, calling-convention-tail; they don't pass closure
pointers because the callee is statically known and doesn't
unpack one. R1 only affects FnType-typed values flowing
indirectly.

So R1's scope is: every TCallIndirect / TTailCallIndirect
emit + every TFnRef / TLambda value-position emit + the
applyI64Fn-shape body's `(f x)` lowering. All emit-time;
no source-level rewrites of T11/T12 sites needed.

**However, bufGrowCap's signature at T12.A doesn't have a
__closure parameter.** Under R1, the indirect-call sigref
in T13.A's bufGrowCap path needs a leading Ptr param. That
means the *bufGrowCap user defn itself* in T13.A's source
needs a __closure parameter — OR the indirect path through
bufGrowCap needs a thunk wrapper.

Per [[feedback-decisions-against-current-state]] this is
substrate change in T13.A's own source — a descendant tier
extending what an ancestor tier shipped, which is the
normal shape every tier takes. T11.A stays read-only and
untouched (per §2 invariant 8); T13.A inherits T11.A's
source as a starting point and rewrites bufGrowCap's
signature for T13's conditions. R1 is the right decision
for T13's conditions; T11.A's bare-fn-ptr shape was right
for T11's conditions. Not a reversal — a new decision for
new conditions.

**Audit ask 2's actual question:** is R1 acceptable given
the T11.A regression to bufGrowCap's signature, or does
the substrate force a more careful design?

**Mid-audit reframe:** the regression is only in the
*indirect* call path. T11's bufGrowCap is called via
TCallIndirect (T11 dogfood). Under R1 that call path needs
a __closure param. But bufGrowCap's by-name direct-call
sites would still work without __closure, because T11's
dogfood routed *some* call sites through indirect — not
all. Two of bufGrowCap's three call sites are by-name
direct call (the recursive self-call at line 528 was the
TTailCallIndirect site).

Actually re-reading: T11's PROPOSAL §6.4 explicitly says
"Every (bufGrowCap cap need) call site in the source
elaborates to TFnRef + TCallIndirect ... Both sides of the
tail/value branch get exercised in a single freeze-gate
run." All bufGrowCap calls go through indirect. So under
R1, every bufGrowCap call needs the closure-pointer-passing
shape, and bufGrowCap's signature must accept a closure
param.

This means **R1 forces a T11 regression: bufGrowCap needs
its signature regrown**. That's substrate change to a
frozen tier.

The PROPOSAL framing in DESIGN.md §2 invariant 8 ("After
freeze, a tier is read-only") points to: T13 does NOT
edit T11's source. But T13's bufGrowCap *call sites* are
in T13.A's own source (which is descended from T11.A and
T12.A). T13 can rewrite its own copy of bufGrowCap's
signature without violating the freeze invariant — it's
T13's source, not T11's.

This is a shape question, not a freeze violation.

**Mid-implementation iteration (2026-05-21).** Two
substrate-reading passes converged on the final shape:

**First pass.** The audit-time framing said "every lifted
FnSig prepends __closure: Ptr under R1" and implied
bufGrowCap's source-level signature would gain __closure.
First substrate read suggested only capturing lambdas need
__closure, leaving bufGrowCap's signature unchanged.

**Second pass (the substrate forced this).** The "selective
FnSig extension" shape doesn't actually work for the D2
dogfood. Inside `applyI64Fn`'s body, the call `(f x)` emits
TCallIndirect through `f` (TVar callee). At runtime `f` could
hold either:
- A 1-slot closure wrapping a user defn / no-capture lambda
  (slot 0 only).
- An N+1-slot closure wrapping a capturing lambda
  (slot 0 = fn-ptr, slots 1..N = captures).

Whether the underlying defn takes __closure as a parameter is
determined statically by the underlying defn's signature, but
**applyI64Fn doesn't know which underlying defn `f` points
to** — that's the F1 first-class commitment. The call site
must use ONE shape that works for both, so EVERY indirect
call must pass the closure pointer as the first arg, and
EVERY callable reachable through indirect calls must accept
the closure pointer as its first parameter.

This is the standard closure-conversion shape (compare:
fungal `runtime/closure.rs`, OCaml's closure-converted IR, and
the C-equivalent `int (*fn)(void* env, int x); env...` pattern
where every closure-callable function takes env as its first
parameter regardless of whether it reads env). The audit's
"uniform R1" was on the right track; the first-pass
"selective extension" tried to optimize away the closure
pointer for no-capture cases and broke F1.

**Final shape: uniform __closure synthesis at emit, not in
FnSig.** The cleanest way to implement uniform R1 without
forcing source-level signature regrowth on user defns:

- **FnSig in programFns stays the user-visible shape.** What
  the user wrote, what typeCheck sees, what the FnType
  exposes. No __closure parameter visible.
- **emit synthesizes __closure** as an additional block0
  parameter when emitting a defn whose DefnEntry captures
  field is non-empty. The closure-pointer vid feeds the
  per-defn captures table for slot reads inside the body.
- **emit synthesizes __closure-passing** at every
  TCallIndirect call site, prepending the closure-pointer
  vid (= the value emitted for the callee Term — a closure
  record under R1) to the call_indirect args.
- **emit synthesizes a corresponding sigref** at the
  call site: the user-visible FnSig becomes
  `(Ptr, ...userParams) -> ret conv` for the sigref
  declaration. This means the paramSigs preamble at
  emitFunction needs to track this transformation when
  rendering FnType-typed parameters' sigref text.

**Under this final shape:**
- **bufGrowCap's source signature stays unchanged at T13.A**
  (T11.A is read-only; T13.A's source has identical
  bufGrowCap). T11's dogfood continues to work because emit's
  closure-extraction shape is uniform.
- **Lifted lambdas have user-visible FnSigs identical to
  the user-written `(fn ...)` form.** No __closure visible
  in the FnSig. The captures field on the DefnEntry is
  what tells emit to synthesize block0's __closure
  parameter.
- **applyI64Fn-style helpers see clean FnTypes.** The
  parameter `f: FnType((i64), i64)` describes the
  user-visible shape; the closure-pointer-passing is
  invisible to typeCheck.

The "T11 regression" framing is fully rescinded — T13.A's
bufGrowCap source is identical to T12.A's. The substrate
work is concentrated entirely in emit-side mechanics:
synthesizing __closure at block0, the per-defn captures
table for slot reads, and uniform closure-passing at
indirect call sites.

The substrate audit caught this in two passes — first
pass under-anticipated the capture-vs-no-capture
asymmetry; second pass surfaced that the asymmetry breaks
F1 at the indirect call site. Same protocol shape as T12's
two-pass feenv keying revision (PROPOSAL §9.6 finding 1).
Surfaced before code lands; no retreat.

## 6. Capture-list emit infrastructure

Under B4 + R1, emit needs:

- **Per-lifted-defn captures table.** When emit visits a
  lifted defn, it needs to know which TVar reads in the
  body resolve to closure-record slots vs which resolve to
  the lifted defn's own params. The captures-with-slots
  info comes from the TLambda's captures field (set by the
  type-check rewrite per §4 C-f).
- **Closure record allocation at TLambda emit.** Mirrors
  emitTuple's malloc-and-store shape. Ten lines of emit.
- **Closure unpack in lifted-defn body emit.** Each TVar
  read against a captured name lowers to
  `(loadI64 (iadd __closureVid (slot * 8)))`. This means
  emitValue's TVar arm dispatches: if the name is in the
  captures table, emit the slot read; else emit the
  ordinary eenv lookup.
- **__closure binding seeded into eenv at lifted-defn
  prologue.** The lifted defn's first param is __closure;
  bindParamVidsGo seeds eenv with `(__closureName →
  __closureVid)`.
- **Call-site pass-through: closure pointer first, then user
  args.** emitCallArgs grows a "prepend closureVid" hook
  at the indirect-call path.

## 7. TCO through variable callees (CF3)

T12 PROPOSAL §14 C1 deferral: variable-bound function calls
emit TCallIndirect even in tail position; never
TTailCallIndirect. The carry-forward says T13's capture-
heavy bulk-adjacent dogfood may surface deep recursive
sites that stack-grow.

The dogfood candidate space for T13 substrate-check:

- **Capturing recursive helper.** A `(fn (x) ... (selfRecur
  x))` — but L1 has no self-name binder, so the lambda
  can't reference itself. This is the recursive-lambda
  issue the L1 deferral named (T12 PROPOSAL §5.4).
- **Capturing closure that passes itself to a recursive
  helper that calls it via TCallIndirect.** A two-level
  shape: outer recursive defn `helper f n` calls `(f n)`
  in tail position; the closure `f` captures outer-scope
  state. Under T12.A's C1, that `(f n)` emits
  TCallIndirect — stack-grows on deep recursion of `helper
  f n`.

But "deep recursion of helper f n" only stack-grows if
helper itself doesn't tail-call. helper IS a top-level
direct-call target whose recursive call to itself is a
TTailCall (lowered to return_call). The `(f n)` inside it
is a TCallIndirect (lowered to call_indirect, NOT
return_call_indirect under C1). So the indirect call to f
allocates a stack frame.

Whether this matters depends on call depth. For the T13
dogfood — single capture site, structural existence proof
— the depth is one. C2 is deferred unless T14's bulk
dogfood surfaces deeper recursion.

**Recommendation: stay deferred.** T13's structural
dogfood doesn't exercise deep variable-callee tail calls;
C2 stays a T14-or-later carry-forward.

## 8. Dogfood site

Per the relay prompt: structural-existence-proof, not bulk.
One honest in-source capture site.

Candidate shapes:

**(D1) Capture an enclosing parameter.** Inside a defn
`(defn outer ((acc i64) (n i64)) i64 ...)`, body contains
a TLambda capturing `acc`. The lambda is passed to
applyI64Fn or similar.

```
(defn doubleAndAdd ((base i64) (k i64)) i64
  (applyI64Fn (fn ((x i64)) i64 (iadd x base)) k))
```

The lambda captures `base`. Lifted body: `(iadd x base)`
where `base` resolves to `(loadI64 __closure[1])`.

**(D2) Capture an enclosing let-binding.** Inside a defn,
a let-bound value is captured by a lambda passed to
applyI64Fn.

```
(defn ... ()
  (let stride 8
    (applyI64Fn (fn ((x i64)) i64 (iadd x stride)) k)))
```

D2 exercises the let-bound capture path (which is the
load-bearing case for B4's typeCheck-time capture-with-
types resolution per §4).

**Recommendation: D2.** The let-bound capture is the
case that forces typeCheck-time capture-typing (§4 C-e/f);
D1's parameter-capture has its type known at elab time
and could in principle land under C-d. D2 forces the
substrate to handle the harder case. Per [[feedback-
option-preservation]] this is preserving the path to T14's
elab\* family migration, where most captures will be
let-bound or parameter-bound — testing only the easier
case at T13 would defer the harder case to T14, where
it's tangled with bulk dogfood concerns.

The dogfood site placement: replace T12's
`applyI64Fn (fn ((t i64)) i64 (parseUnit t)) toks` site at
main with a capturing-lambda variant. But main captures
nothing meaningful — the lambda body just calls parseUnit.
Need a site where capture is honest.

**Concrete candidate.** Identify or construct a defn that
naturally takes a let-bound i64 stride / shift / mask
constant and applies a function over it. The audit-time
substrate doesn't surface an obvious natural site (same
finding as T12's no-capture dogfood). Resolution: synthetic
structural dogfood, documented in the freeze README, same
pattern as T12 D1.

## 9. Audit asks

Five decisions to settle before T13 implementation begins:

1. **(§3) Body type-checking under capture: B1 vs B4.**
   B1 (type-check at the introducer site, lifted body
   gets escape-hatched i64 reads) or B4 (type-check the
   lifted body in place against a tEnv pre-seeded with
   capture types). Recommendation: B4 for natural typing.

2. **(§5) Closure record shape: R1 vs R2 vs R3.**
   Recommendation: R1 (uniform), accepting a T11
   bufGrowCap signature regrowth in T13.A's source.

3. **(§4) Capture-typing pass-order: C-f.** Audit-confirmed
   2026-05-21. typeCheck-returning-rewritten-Terms over
   side-table coupling.

   **Sub-decision (settled 2026-05-21): parallel walker
   over tcExpr-signature-extension.** A new pass
   `captureRewriteDefns` mirrors tcExpr's tEnv-building
   shape (no validation; just tEnv extension at TLet,
   lookup at TVar, recursion through every Term variant)
   and at each TLambda node populates the captures field
   from the current tEnv. tcExpr stays unchanged in shape.
   Pass order: `elab → captureRewriteDefns → liftLambdas
   → typeCheck → emit`.

   Why parallel walker over tcExpr-extension: the only
   Term that needs rewriting is TLambda — every other
   variant passes through structurally unchanged.
   Extending tcExpr to return (Type, Term) would force
   every arm to thread the tuple just to rebuild parent
   Terms unchanged. The parallel walker concentrates the
   capture logic in one defn; tcExpr stays a pure
   type-checker.

   Cost trade-off: parallel walker is ~80 LOC (its own
   match over Term variants). tcExpr-extension would be
   ~30 LOC of mechanical churn across existing arms. The
   parallel walker is structurally cleaner — one pass,
   one job.

   The captureRewrite pass runs BEFORE typeCheck because
   liftLambdas reads the TLambda's captures field to
   populate the lifted DefnEntry's `captures` field
   (DefnEntry extension), and typeCheckGo's lifted-defn
   arm reads defnEntryCaptures to seed the lifted body's
   tEnv with the captured names' original types.

4. **(§7) C2 (TCO through variable callees) deferral
   stays deferred.** Recommendation: stays deferred to
   T14 or later. Confirm.

5. **(§8) Dogfood: D2 (let-bound capture) over D1
   (parameter capture).** Recommendation: D2 forces the
   harder substrate path. Synthetic structural site;
   freeze README documents the structural-only nature.

Plus the meta-question the relay prompt names:

6. **Tier split or single tier?** The carry-forwards
   above (especially §3/§4) involve restructuring the
   pass order (typeCheck-then-lift vs lift-then-typeCheck)
   AND the TLambda variant extension AND the closure
   record shape AND the call-site bundling AND the lifted-
   body emit dispatch. If C-f's pass-order restructure is
   itself non-trivial substrate, it may earn its own
   precondition tier (T13a: pass-order restructure;
   T13b: capture). Substrate audit's call.

   **Empirical read.** The pass-order restructure under
   C-f is bounded: ~80 LOC for typeCheck returning
   rewritten bodies plus a parallel TLambda-rewrite pass.
   That alone doesn't precondition capture. The capture
   work itself is ~250 LOC (analysis, body rewrite,
   closure-record emit, call-site bundling). Bundled,
   ~330 LOC. T11 was 170-220; T12 was 320-390. T13 in
   the same range as T12.

   **Recommendation: single tier.** The carry-forwards
   compose; no precondition forces a split. If
   implementation surfaces substrate the audit-time
   framing missed (the way T12's feenv keying did), the
   split can be revisited mid-flight per [[feedback-
   surface-resistance]].

## 10. Diff budget

Rough estimate under R1 + B4 + C-f + D2:

- TLambda variant `captures` field extension: ~2 LOC
  (declaration) + synthesizer regenerates accessor.
- Capture-analysis walker (`collectFreeVars` over Term):
  ~50 LOC.
- typeCheck rewrite of TLambda nodes (returning rewritten
  bodies): ~30 LOC (typeCheck driver change + tcExpr
  TLambda arm extension).
- Closure-record allocation in emitLambdaValue: ~25 LOC
  (mirrors emitTuple shape).
- Lifted-defn signature extension (`__closure: Ptr` first
  param): ~10 LOC at liftLambdas.
- Lifted-body emit dispatch (per-defn captures table,
  TVar emit looking up in it): ~30 LOC.
- Call-site bundling (closure-pointer-first arg passing):
  ~25 LOC across emitCallIndirectValue,
  emitTailCallIndirect, emitTailTailcallIndirect.
- bufGrowCap signature extension (per R1) + dummy closure
  pointer at the three direct-call sites + emitFnRef
  closure-wrap (every TFnRef value-position emit allocates
  a 1-slot tuple): ~30 LOC across bufGrowCap declaration,
  bufGrow / bufGrowCap / listGrow call sites, and
  emitFnRef.
- T12 dogfood site (applyI64Fn) regrowth: applyI64Fn's
  body `(f x)` becomes a closure-record-shape call;
  emitCallIndirectValue handles the dispatch; ~5 LOC
  source change.
- New dogfood site (D2): ~20 LOC for the capturing
  lambda + helper.
- Comment blocks and rationale: ~80 LOC.

**Total estimate: ~300 LOC** of net source change. Under
the soft cap (DESIGN.md §2 invariant 1: ~500 LOC). Per
[[feedback-loc-as-soft-bound]] this is signal not gate.

## 11. Bridge required (audit-resolved: yes)

T13 introduces the captures field on TLambda and the
restructured typeCheck (returning rewritten Terms). T12.A
can parse T13's source AS LONG AS the new field is just
an additional field on an existing variant — synthesizer
regenerates the accessor.

But T12.A doesn't know to populate captures during elab,
and T12.A's typeCheck doesn't return rewritten bodies. So
T12.A *parses* T13's source but its semantic behavior is
T12's no-capture model. If T13's source contains a
capturing lambda the dogfood depends on, T12.A's
elaboration produces a TLambda with empty captures, and
the body's free-var TVar reads to enclosing names die at
type-check time with errTcEnvLookup.

This is a bridge requirement. The bootstrap source has the
dogfood site rewritten back to a no-capture lambda (or
direct call) that T12.A can elaborate cleanly.

`talma_tier13/bootstrap/src/compiler.talma` shape:
- Full T13 substrate (capture analysis, typeCheck rewrite,
  closure-record emit, etc.) is parseable by T12.A as
  ordinary defns / Term variants / functions.
- The dogfood site uses no-capture forms (or direct
  calls). T12.A elaborates and emits them under T12's
  semantics.
- The resulting T13-bootstrap binary is a T13 compiler
  that handles capture; it then compiles the full T13
  source with the capturing dogfood.

**This is the second bridge tier in nine** (T12 was the
first; T11 was bridge-free).

## 12. Out of scope (deferred to T14+)

Per [[feedback-option-preservation]]:

- Bulk migration of recursive elab\* helpers to closures.
  T14.
- Recursive lambdas at the surface (L1 self-name binder).
  Future tier.
- Capture-by-reference / mutable cells. C1 is the
  audit-resolved choice; reference semantics earn a
  future tier when mutability surfaces.
- Stack-allocated non-escaping closures (M3 from ARC-
  PROPOSAL §3). Optimisation; future tier.
- RC / arena migration for closure records. M1 defers to
  the runtime-semantics arc.
- TTailCallIndirect for variable callees (C2 from T12
  PROPOSAL §14). Carry-forward; T14 or later.
- Polymorphic closure types. Polymorphism arc.
- Effect rows over closures. Effect-rows arc.
- Currying / partial application. Per
  [[project-no-currying]] malformed today.

## 13. Carry-forwards

After T13 freeze:

- T14's bulk dogfood — the elab\* family migration becomes
  natural with capture available.
- The C2 / TCO-through-variable-callees question — if
  T14's bulk dogfood surfaces deep recursive sites that
  stack-grow because of the C1 deferral, the case earns
  its own tier.
- L1 self-name binder for recursive lambdas — deferred to
  a future tier; substrate may surface during T14.
- Extern-conv FnType surface — still deferred; no
  interaction with capture.
- The pre-existing data-decl-without-malloc-extern crash.
  Latent across eight tiers (T10a, T10b1, T10b2a, T10b2b,
  T11, T12, T13). Disposition unchanged.
- Per-Term-position diagnostics. Same status.
- The future-tier breadcrumbs at T12.A's typeToEmitTag /
  cwAnyTy comments. T13 preserves them — capture doesn't
  add new emit-tag dispatch cases (closure records are
  Ptr-shaped i64 like every other heap pointer).
