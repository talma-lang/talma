# T11 proposal: indirect-call refinement

T11 is the first tier of the closures arc, scoped per the
arc-shape PROPOSAL (`ARC-PROPOSAL.md` in this directory) and the
audit's split decision (2026-05-19): T11 = indirect-call
refinement (Candidate D); T12 = lambda-as-introducer; T13 =
closure capture; T14 = bulk dogfood.

T11 is one feature: extend the Term IR to support **indirect
calls** — calls whose callee is a value rather than a known
name. The lambda introducer does NOT land at T11; the dogfood
proves the new IR shape composes with existing direct-call code
by exercising indirect-call lowerings against function-pointer
values addressed by name (via `func_addr` / `tAddrOfFn`-style
shape).

> **Decisions against current state.** T11 is decided against
> T10b2b.A. The basic-checking arc is closed; the type checker,
> the reroute invariant, the narrowed structural bridge are
> substrate. T10b2a's emit-path extension already names FnType
> as a future-tier extension at lines 2805-2809; T11 begins
> populating that anticipated branch.

> **Bug vs limitation.** T10b2b's `tcCall` and `emitCallValue`
> are right for T10b2b's conditions: every call goes by name and
> the callee's signature is found via the fn-table. T11 extends
> the call path for the closures-arc conditions. Same protocol
> shape as the basic-checking arc's splits.

## 1. Goal restated

After T11:

- The Term IR has at least one indirect-call shape that takes a
  Term-typed callee (function pointer value) instead of a
  name-slice callee.
- `tcCall`'s sibling rule (or extended rule) type-checks indirect
  calls against the callee value's FnType.
- `tEq`'s FnType arm is a structural comparison (param count +
  per-position param tEq + return tEq), not the
  unconditional-zero stub at line 2273.
- The emit path lowers indirect calls to Cranelift's
  `call_indirect` (and `return_call_indirect` for tail position)
  with the callee value as the function-pointer argument.
- The dogfood site exercises the new IR shape against an
  existing direct-call call site whose semantics don't change.

T11 does NOT introduce:
- Lambda surface form. T12.
- Closure records / capture. T13.
- Bulk migration of direct calls to indirect calls. T14.
- FnType emit-path extension (`typeToEmitTag` / `cwAnyTy`
  branches for FnType). Deferred — see §6 audit ask.

## 2. Substrate audit (against T10b2b.A)

### 2.1 The current call shape

Term:
```
(TCall     (np i64) (nl i64) (args i64) (n i64))
(TTailCall (np i64) (nl i64) (args i64) (n i64))
```

Both carry a name slice `(np, nl)`. The elaborator builds them
via `callOrTailcall` (line 2121) given a target `(np, nl)`
known at elab time. `tcCall` (line 2404) looks the name up in
the fn-table; `emitCallValue` (line 3439) looks it up in
`programFns` and emits `call fnN(...)`; `emitTailTailcall` /
`emitTailCall` similarly.

There is no call shape today that takes a Term-typed callee.

### 2.2 What FnType already supports in the type checker

`(data Type (FnType (params i64) (nParams i64) (ret Type)))` at
line 371. The variant exists but:

- `parseType` (line 1413) does not produce FnType. Source
  type-annotations parse Prim variants and DataType lookups via
  vt; FnType is unreachable from the surface.
- `tEq`'s FnType arm at line 2273 returns 0 unconditionally:
  ```
  (if (icmpEq (getField a 0) (tagDataType))
      ...
      0)))))                ; FnType / unknown: not equal
  ```
- `tcCall` reads `(fnSigParams sig)` and `(fnSigRet sig)` from
  an FnSig found by name; an indirect call wouldn't have an
  FnSig — it would have an FnType pulled from the callee
  expression's type.

### 2.3 What the emit path lacks

- No emit-path branch for FnType in `typeToEmitTag` and
  `cwAnyTy`. The helpers at lines 2810 and 2820 currently
  handle DataType and Prim; FnType falls through to the
  Prim-via-primKind path, which would mis-dispatch.
- No CLIF emission shape for `call_indirect`. The opcode is
  available in Cranelift (verified: `addr = func_addr.i64 FN`,
  `rvals = call_indirect SIG, callee, args`,
  `return_call_indirect SIG, callee, args`).
- No emitter helper for "get a function pointer from a known
  fnN reference" — the closures arc's no-capture case (and T11's
  dogfood) needs this to construct an indirect-call argument
  from a known function name.

### 2.4 The reroute invariant carry-forward

T10b2a's invariant: every emit-time `primKind` access goes
through `typeToEmitTag` or `cwAnyTy`. T11's new emit-time sites
(indirect call dispatch, function-pointer rendering) MUST honor
this invariant.

The helpers' commentary at lines 2805-2809 already names FnType
as a future-tier extension. T11 either (a) extends the helpers
inline or (b) defers the extension to T12 (which is when lambda
introducers actually produce FnType values that flow through
emit). See §6 audit ask.

### 2.5 What composes from existing substrate

- Cranelift `call_indirect` is supported and well-documented.
- `func_addr.i64 fnN` produces a function pointer from a known
  function reference — already valid in the CLIF text format.
- T10b2b's existing `emitCallArgs` / `cwWriteCallTail` / signature
  writing infrastructure can be reused for indirect calls; only
  the dispatch and the callee rendering differ.

### 2.6 What the dogfood site looks like

T11 needs a dogfood site that genuinely exercises the indirect-call
IR shape. The most honest candidate against T10b2b.A: rewrite
*one* existing direct call to use the indirect path. Concretely,
construct a function pointer from a known name (via
`tAddrOfFn`-shaped or similar Term node) and use it through the
new indirect-call shape.

Candidate dogfood sites:
- A simple internal-only direct call where the indirection adds
  no observable behaviour change at runtime — e.g. a call inside
  the type checker or emitter that's not on a hot path.
- The `lexDie` call in error paths — every error site is a
  direct call to `lexDie` by name. Rewriting one (or all) to
  use an indirect call through a function-pointer-bound name is
  measurable in `.clif` size but not in runtime semantics.

Recommendation deferred to §6 audit ask 4. The dogfood needs to
exercise the new shape, but the choice of *which* site shapes
the proposal's substrate audit and diff budget.

## 3. The IR refinement choice

Two viable shapes for extending the Term IR:

### Shape S1: new variants `TCallIndirect` / `TTailCallIndirect`

Per audit ask 2 resolution (R2 below): `sig` is NOT carried as a
Term-node field — it's reconstructed from the callee's FnType
at emit time, which now carries `conv` per R2.

```
(data Term
  ...
  (TCall              (np i64) (nl i64) (args i64) (n i64))
  (TTailCall          (np i64) (nl i64) (args i64) (n i64))
  (TCallIndirect      (callee Term) (args i64) (n i64))
  (TTailCallIndirect  (callee Term) (args i64) (n i64))
  ...)
```

`callee` carries the Term that evaluates to a function pointer.
The sigref shape is reconstructed from `(tcExpr callee ...)`'s
FnType result at emit time.

**Pro:** clean separation — every Term-handling site
(tcExpr, collectRefs, emitValue, emitTail) gets a new arm with
its own dispatch. Direct-call code paths stay untouched.

**Con:** doubles the call-handling surface across tcExpr arms,
collectRefs arms, emitValue arms, emitTail arms — four
sites × two new variants = eight new arms. Not large, but it
fragments call-handling logic.

### Shape S2: discriminated `TCall` with optional callee

```
(data Term
  ...
  (TCall     (callee Term) (np i64) (nl i64) (args i64) (n i64))
  (TTailCall (callee Term) (np i64) (nl i64) (args i64) (n i64))
  ...)
```

`callee` is `0` for direct calls (then `(np, nl)` names the
function), non-zero for indirect calls (then `callee` is the
Term that evaluates to a function pointer; `(np, nl)` is unused
or carries a sigref name).

**Pro:** call-handling logic stays in one arm; the dispatch
between direct and indirect is a one-line check inside each
existing call arm.

**Con:** semantically heterogeneous Term node — one variant
encoding two distinct dispatch shapes. The convention "callee=0
means direct" is a magic-value pattern that the type checker
and emitter must consistently observe; option-precluding for
future variants (e.g. a third call shape).

### Recommendation: S1.

Per [[feedback-option-preservation]], S1 keeps each call shape
distinct in the IR. Adding new variants is what `(data ...)`
declarations are for; magic-value discriminators inside one
variant are an anti-pattern that fragments invariants across
sites.

The cost of S1 — ~8 new arms — is bounded and mechanical. Same
shape T7's introduction of `TSwitch` had against the existing
`TIf`-chain dispatch: a new variant with its own arms, not a
flag on an existing variant.

## 4. Type checker rules

### 4.0 FnType extension: carry `conv` (R2)

Per audit ask 2 resolution (2026-05-19): extend FnType's
declaration to carry `conv` alongside params and ret.

```
(data Type
  (Prim     (kind CoreType))
  (DataType (np   i64) (nl  i64))
  (FnType   (params i64) (nParams i64) (ret Type) (conv CallConv)))
```

Why R2 (extend FnType) over R1 (carry sig as a Term-node field):
the indirect-call sigref needs the conv at emit time;
`callOrTailcall`'s tail-position decision needs it at type-check
time (mirrors line 2124's existing `(fnSigConv sig)` check).
R1 would thread sig separately across T12-T14 and that threading
would compound when later arcs (effect rows per DESIGN.md §1.5,
typeclass dictionaries per the polymorphism arc) also need a
place to live in the function type. R2 commits FnType to the
fully-loaded function-type shape now, paralleling FnSig.

T10b2b's synthesizer regenerates the new accessor `fnTypeConv`
automatically from the field declaration (no manual intervention).
Same shape T10b2b's parent-type threading produces for any new
field.

### 4.1 tEq's FnType arm — structural comparison

Replace the unconditional-zero stub with structural comparison:

```
(if (icmpEq (getField a 0) (tagFnType))
    (iand (icmpEq (fnTypeNParams a) (fnTypeNParams b))
     (iand (tEqParams (fnTypeParams a) (fnTypeParams b)
                       (fnTypeNParams a))
      (iand (tEq (fnTypeRet a) (fnTypeRet b))
            (icmpEq (getField (fnTypeConv a) 0)
                    (getField (fnTypeConv b) 0)))))
    0)
```

where `tEqParams` walks two same-length param-type arrays and
calls `tEq` per-position. The conv comparison uses the Path A
tag-extraction pattern T10b2b established (read slot 0 of the
CallConv value, compare directly).

This is **adding a rule the checker shipped without** because
T10b2b had no FnType values to compare. Per
[[feedback-decisions-against-current-state]], not a defect
T10b2b shipped with — the closures arc surfaces the precondition.

### 4.2 tcCallIndirect rule

A new rule for the new Term variant:

```
((TCallIndirect callee args n)
  (let cTy (tcExpr callee env fns vt retTy line col)
    (let _ (tcRequire (icmpEq (getField cTy 0) (tagFnType))
                        (addrOf errTcNotFnType) line col)
      (let _ (tcCallArgs args n (fnTypeParams cTy) 0 env fns vt retTy line col)
        (fnTypeRet cTy)))))
```

Same shape as `tcCall` but pulling param-types and return-type
from the callee's FnType instead of the fn-table FnSig. Conv is
stored in the FnType but consulted only at emit time and at the
tail-position dispatch decision in elabCall (which mirrors
`callOrTailcall`'s existing `(fnSigConv sig)` check at line 2124).

`TTailCallIndirect` rule mirrors `TTailCall`: also checks return-type
matches the enclosing defn.

### 4.3 New error string

`errTcNotFnType` — "callee expression is not a function type".
Diagnostic at the call site if the callee Term type-checks to
something other than FnType.

## 5. Emit path

### 5.1 Where the indirect-call sites land

`emitValue`'s match arm gets a new case:
```
((TCallIndirect _ _ _ _) (emitCallIndirectValue cw env ctx t))
```

`emitTail`'s match arm gets:
```
((TCallIndirect _ _ _ _) (emitTailCallIndirect cw env ctx t))
((TTailCallIndirect _ _ _ _) (emitTailTailcallIndirect cw env ctx t))
```

### 5.2 The lowering shape

For `(TCallIndirect callee args n)`:

1. Type-check `callee` (or look up its type via the env in a
   pre-pass) to recover the FnType. Emit `callee` — produces
   `vCallee` (a function pointer i64). Note: at emit time we
   don't have the type checker's result; the FnType has to come
   from somewhere. Two viable shapes for the type recovery:
   either thread the FnType alongside the Term in the IR (via
   a sidecar binding), or re-derive it at emit time by
   re-walking the callee Term against the emit-env. Substrate
   note: for the T11 dogfood (TFnRef → TCallIndirect), the
   callee is always a TFnRef whose FnType is known by name
   lookup, so re-derivation is trivial. The general case lands
   at T12 with lambda introducers; T11 handles only the trivial
   case.
2. Emit `args` per the existing `emitCallArgs` shape, using
   the FnType's param types for coercion.
3. Emit a sigref declaration in the function's preamble: `sigN =
   (paramTypes) -> retType conv`. The existing
   `cwWriteCallSig` / `emitFnDecls` infrastructure handles this
   for direct calls; the indirect-call shape needs a sigref
   without a corresponding `fnN = %name sigN`.
4. Emit `vR = call_indirect sigN, vCallee, args`.

For tail position: `return_call_indirect sigN, vCallee, args`.

### 5.3 The reroute invariant question

T11's emit-path additions read FnType information from the
callee Term's type. Specifically:

- The sigref needs the param types and return type as CLIF
  type names. This goes through the existing
  `cwWriteParamTypes` (which already routes through `cwAnyTy`
  per T10b2a) and `cwFnRet` (which routes through `cwAnyTy`).
  ✓
- The "is the callee return noreturn?" question goes through
  `typeToEmitTag` per T10b2a's existing pattern. ✓

But one new check: **does an FnType's *internal* return type
flow through any emit-path primKind site?** T11's substrate
audit confirms it does not — the FnType return type is
extracted via `(fnTypeRet ctype)` and rendered via cwFnRet,
which already routes through cwAnyTy. The reroute invariant
is preserved automatically.

The helpers themselves (`typeToEmitTag`, `cwAnyTy`) currently
treat FnType as falling through to the Prim path. This is wrong
for FnType values (they should map to `tagLong` / render as
`i64`) but is **only a problem if FnType values are passed as
direct arguments to typeToEmitTag / cwAnyTy.**

T11's IR refinement does NOT pass FnType values to these
helpers. The callee Term's *value* lowers to a function pointer
(an i64 vid); only the FnType *shape information* (param types,
return type) is read at emit time, and those individual pieces
flow through the existing cwAnyTy / cwFnRet paths.

So T11 doesn't need to extend `typeToEmitTag` / `cwAnyTy`. The
FnType branches in those helpers stay deferred until T12 when
lambda introducers produce FnType *values* that flow as
parameter types and return types in defn signatures.

This is the audit ask in §6.3 — verify with the audit before
proceeding.

## 6. Audit resolutions (2026-05-19)

All five decision points resolved by audit:

1. **S1 (new variants)** over S2 (discriminated TCall).
   Magic-value discriminators in variants compound rather than
   compose; new variants is what `(data ...)` is for.
2. **R2: extend FnType to carry `conv`.** Not R1 (sig field on
   TCallIndirect). FnSig has four fields including conv; FnType
   parallels it now. The indirect-call sigref needs conv at
   emit time; `callOrTailcall`-shape tail-position dispatch
   needs it at type-check time. R2 commits FnType to the
   fully-loaded function-type shape — same path the polymorphism
   arc and effects arc will need. R1 would thread sig
   separately and that threading would compound across T12-T14
   and into later arcs. See §4.0 for the new declaration; §4.1
   extends tEq's FnType structural rule to compare conv via
   Path A. The synthesizer regenerates `fnTypeConv` automatically.
3. **FnType extension to `typeToEmitTag` / `cwAnyTy` deferred
   to T12.** §5.3's reasoning verified: FnType *values* don't
   flow through those helpers at T11 — only FnType *shape
   information* (params, ret, conv), which routes through the
   existing emit-path helpers (cwAnyTy, cwFnRet, cwConvName).
   T12 lands the helper extension when lambda introducers
   produce FnType-typed parameter types and return types in
   defn signatures.
4. **Dogfood: `lexDie` call rewrite.** Smallest honest exercise
   of the new IR shape end-to-end. Every error-path direct call
   to `lexDie` is a candidate; rewriting one through TFnRef +
   TCallIndirect exercises the IR without semantic change.
   Watch tail-position coverage during implementation: if the
   chosen lexDie site doesn't exercise `return_call_indirect`,
   pick a second site that does — surface as a substrate
   finding mid-implementation.
5. **TFnRef as a new variant** over extending TAddrOf. TAddrOf
   is for data symbols; conflating function-pointer construction
   with data-symbol address would compound in T13's closure
   record format choice.

## 7. Diff budget

Rough estimate:
- (data Term ...) field decl: +2 variants (TCallIndirect,
  TTailCallIndirect) + optional TFnRef = 3 new variants. ~5 LOC.
- tEq's FnType arm structural rule: ~10 LOC.
- New error strings (errTcNotFnType): ~3 LOC.
- `tcCallIndirect` and `tcTailCallIndirect` rules: ~30 LOC
  total.
- emitter: `emitCallIndirectValue`, `emitTailCallIndirect`,
  `emitTailTailcallIndirect` defns: ~80-100 LOC including
  sigref-only emission helper.
- Dogfood site rewrite: ~15-30 LOC depending on choice.
- Comment blocks and rationale: ~30 LOC.

**Total estimate: 170-220 LOC** of net source change. Well
under the soft cap. Per [[feedback-loc-as-soft-bound]] this is
signal not gate.

The .clif growth: a handful of new function preamble blocks
(emitFnDecls extends per call site) and the indirect-call sites
themselves. Probably +1-2% over T10b2b.

## 8. Bridge required? No.

T10b2b.A parses everything T11's source uses:
- New `(data Term ...)` variants are additive.
- New `tcCallIndirect` rule is internal to tcExpr.
- New emit-path defns use existing infrastructure.

T10b2b.A → T11.A direct build path. **Eighth no-bridge tier in
a row** (T6, T8, T10a, T10b1, T10b2a, T10b2b, T11).

## 9. Out of scope (deferred to T12+)

Per [[feedback-option-preservation]]:

- Lambda surface form `(fn ...)`. T12.
- TLambda Term node. T12.
- Lambda-lifting at no-capture introducer. T12.
- Closure records / capture. T13.
- Bulk migration of direct calls to indirect. T14.
- `typeToEmitTag` / `cwAnyTy` FnType branches. T12 (when FnType
  values actually flow through emit).
- Currying / partial application. Per [[project-no-currying]],
  malformed today.
- Polymorphic function types. Polymorphism arc.
- Effect rows. Effect-rows arc.
- Memory model decisions for closure records. Runtime-semantics
  arc; closures arc defers per ARC-PROPOSAL §3 M1.

## 10. Carry-forwards

After T11 freeze:

- T12+'s closures-arc work (lambda introducer, capture, dogfood,
  currying decision).
- The pre-existing data-decl-without-malloc-extern crash. Latent
  across six tiers (T10a, T10b1, T10b2a, T10b2b, T11). Disposition
  unchanged.
- Per-Term-position diagnostics. Same status.
- The future-tier breadcrumbs at T10b2a's `typeToEmitTag` /
  `cwAnyTy` comments (lines 2805-2809). T11 preserves them; T12
  acts on them. The pattern of naming future-tier extensions in
  source comments is precedent worth preserving.
