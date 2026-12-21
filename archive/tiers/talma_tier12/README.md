# talma_tier12 — lambda-as-introducer (no capture)

T12 is the second tier of the closures arc (DESIGN.md §13). It
introduces the lambda surface form `(fn (params) ret-type body)`
as a term-level introducer of FnType-typed values, with no
capture from enclosing scope (per ARC-PROPOSAL §6.5 N1).
Lambdas lower via lambda-lifting to synthesized top-level defns;
the lambda expression evaluates to a function pointer that flows
through T11's indirect-call shape.

> **Status:** frozen.

T11 was the indirect-call refinement (substrate-only); T12 is
the introducer (substrate + dogfood). T13 adds capture; T14 is
the bulk dogfood.

## What landed

### L1 lambda surface form

```
(fn ((p1 T1) (p2 T2) ...) RetType <body>)
```

Multi-arg-explicit; ret-type explicit; body is an expression.
Per ARC-PROPOSAL §6.1: L1 doesn't pre-decide the curry-vs-multi-
arg call shape. Recognized by elabFormGo before the elabCall
fallthrough.

### P1 FnType surface form

Per PROPOSAL §13:

```
(FnType (<paramType>...) <retType>)
```

S-expression-shaped; conv defaults to ccTail. Recognized by
parseType when the type slot is an SList. Future-tier extension
points: extern-conv FnType (the ccTail hardcoding earns
extension when substrate demands it).

### TLambda Term variant

Carries `(np, nl, line, col, params, ret, body)`. The lifted
name lives on the variant so collectRefs adds it to fnRefs at
the introducer site; the lift pre-pass reads it when registering
the synthesized FnEntry / DefnEntry. Per PROPOSAL §3.1 V2:
TLambda survives elaboration through tcExpr / collectRefs /
emit, rather than being erased at elab.

### liftLambdas pre-pass

Between `elaborate` and `typeCheck`. Walks every existing
DefnEntry's body collecting TLambda nodes; registers each as an
FnEntry in programFns and a DefnEntry in programDefns. Pure
function from Program → Program; no elab-time mutation. Per
PROPOSAL §5.1 + audit-resolved 2026-05-20: the pre-pass is the
structural consequence of V2's settlement, not a separate
decision (the alternative reopens V1's threading question).

### tcExpr TLambda arm + collectRefs TLambda arm

tcExpr returns FnType from the lambda's params + ret + ccTail.
The lambda body type-checks through typeCheckGo's iteration over
the lifted DefnEntry — same path as user-written defns.
collectRefs adds the lifted name to fnRefs.

### elabCall scope fallback

PROPOSAL §14: when the call head is in scope (a parameter or
let-bound name), route through TCallIndirect with a TVar
callee. Per audit-resolved C1: variable callees always emit
TCallIndirect at T12 — TTailCallIndirect-from-variable-callee
earns its own future tier. The bufGrowCap by-name special case
(T11 dogfood artifact) stays distinct from T12's by-binding
path; both cohabit cleanly.

### typeToEmitTag / cwAnyTy FnType branches

Per PROPOSAL §6: FnType maps to (tagLong) emit-tag and "i64"
rendered text — same physical lowering as DataType / Long /
Ptr. The future-tier breadcrumb T11 left at lines 3015-3019,
3030-3043 is acted on. Both branches go live at T12's freeze
through the dogfood (no T10b2a-style branch-coverage gap).

### emit-tEnv shadow (feenv) + TVar-callee emit path

PROPOSAL §2.3 E2 + 2026-05-20 mid-implementation finding: the
feenv keys on `(sigIdx, FnSig)` rather than the audit-time-
framed `name-of-underlying-lambda` trace. The FnType-typed-
parameter case has no underlying name; uniform keying handles
both let-bound TFnRef values and FnType-typed parameters.

`recoverIndirectCallSig (ctx, callee)` dispatches on callee
shape:
- TFnRef callee → fnRefs/programFns lookup (T11 path).
- TVar callee → feenv lookup yielding (sigIdx, FnSig) directly.

### paramSigs preamble

PROPOSAL §9.6 + audit-resolved 2026-05-20 (N1 shared sigref
numbering): T11.A's emitFnDecls produces paired (sigN, fnN)
entries from fnRefs. T12 adds a parallel paramSigs list of
sigref-only declarations (FnType-typed parameters have no
fnref partner). emitFunction emits both preambles; their
combined index space follows N1 (fnRefs first, paramSigs
offset by `listLen fnRefs`).

### Sibling-emit infrastructure for lifted lambdas

The lift pre-pass populates programDefns with lifted defns
AFTER user-written ones. emitDefns emits them as ordinary
sibling CLIF functions; the enclosing defn's emit lowers TLambda
via `func_addr.i64 fnN` against the lifted name (registered in
fnRefs by collectRefs).

### Dogfood: applyI64Fn at parseUnit call site

Per PROPOSAL §8 D1 + audit caveat (FnType-typed parameter
exercising). Helper:

```
(defn applyI64Fn ((f (FnType (i64) i64)) (x i64)) i64
  (f x))
```

Call site in main:

```
(applyI64Fn (fn ((t i64)) i64 (parseUnit t)) toks)
```

End-to-end coverage at T12 freeze:
- `applyI64Fn`'s signature: `(i64, i64) -> i64 tail` — the
  FnType param renders as `i64` via cwAnyTy's FnType branch.
- `applyI64Fn`'s preamble: `sig0 = (i64) -> i64 tail` — paramSigs
  preamble emit (sigref-only, no fnN partner).
- `applyI64Fn`'s body: `v2 = call_indirect sig0, v0(v1)` — TVar
  callee emit through feenv.
- Lifted lambda `__lambda-4916-38` is a sibling top-level CLIF
  function whose body is `return_call fn0(v0)` (a tail call to
  parseUnit).
- main's preamble has `fn4 = %__lambda-4916-38 sig4` alongside
  the other fnref pairings.

The dogfood is **structural-existence-proof**, not ergonomic
improvement. T11.A had no naturally-arising no-capture lambda
site; the closures-arc cost of splitting introducer (T12) from
capture (T13) is paid honestly here. The ergonomic payoff
lands at T13 when capture removes the no-capture restriction.

## Findings surfaced during implementation

Two substrate findings the audit-time framing didn't surface
explicitly:

**Finding 1 (PROPOSAL §9.6 first entry).** The audit-resolved
E2 framed emit-tEnv as a name-trace
(`name → underlying-lambda-name`). The FnType-typed-parameter
case has NO underlying name — the parameter IS the function
pointer. Keying directly on `(sigIdx, FnSig)` resolves both
cases uniformly. Renamed in source as `feenv` (function-type
emit env) to distinguish from the value-id eenv.

**Finding 2 (PROPOSAL §9.6 second entry).** T11.A's
`emitFnDecls` pairs every sigref with a fnref. FnType-typed
parameters need sigref-only declarations with no fnref partner
(the parameter IS the function pointer; there's no fixed-name
function symbol). T12 adds a parallel `paramSigs` list emitted
alongside fnRefs. Per N1 audit resolution: shared sigref
numbering with `paramSigs` indices offset by `listLen fnRefs`
(CLIF has one flat sigref namespace).

Both findings are bounded and mechanical. The protocol worked:
the implementer's substrate-grounded reading caught what the
audit-time framing missed. The resolutions were confirmed by
the audit before code landed.

## What it does NOT change

- Capture from enclosing scope. T13.
- Closure records. T13.
- Bulk migration of recursive helpers to lambdas. T14.
- TTailCallIndirect for variable-bound callees. Deferred per
  PROPOSAL §14 C1; future tier earns it (TCO through variable
  callees becomes load-bearing once T13's bulk-dogfood-through-
  capture surfaces deep recursive sites).
- Recursive lambdas at the surface. L1 has no self-name binder;
  future tier introduces one.
- Currying / partial application. Per [[project-no-currying]]
  malformed today.
- Polymorphic function types. Polymorphism arc.
- Memory model decisions. Lambda-lifted defns allocate no
  closure record (no captures); T13 capture lands closure
  records and the runtime-semantics arc handles allocation
  strategy.

## Caller invariants

- The `typeToEmitTag` / `cwAnyTy` reroute invariant established
  at T10b2a is preserved. Verified against T12.A's source: the
  five non-helper primKind sites are all type-checker
  (parseTypeIdent noreturn-as-param check, tIsLong,
  tIsNoreturn, tEq's Prim-vs-Prim arm), all tagPrim-guarded.
  The new emit-path additions (paramSigs preamble, TVar callee
  branch in `recoverIndirectCallSig`) read FnType internal
  pieces (params, ret, conv) which route through cwAnyTy /
  cwFnRet / cwConvName via existing paths.
- The narrowed structural bridge in tEq stays scoped to the
  same case as T10b2b (heterogeneous-array element loads at
  type-check time). T12's dogfood doesn't introduce any new
  bridge case.
- The noreturn-as-bottom rule (T10b1) covers noreturn-returning
  lambdas naturally — the lifted defn type-checks against its
  declared ret through the same tcCall tail-call return rule.

## Bootstrap

T12 is the **first bridge tier in nine** (T6, T8, T10a, T10b1,
T10b2a, T10b2b, T11 all bridge-free). T11.A can't parse T12's
source: the new `(fn ...)` lambda form and the
`(FnType ...)` type form are unrecognized surface.

`bootstrap/src/compiler.talma` is a hand-edited variant that
omits the `applyI64Fn` helper and routes main's parseUnit call
directly. T11.A can parse this. The bootstrap-built T12-
bootstrap binary then compiles the full T12.A source.

Build chain:

1. T11.A binary compiles `bootstrap/src/compiler.talma` →
   T12-bootstrap binary.
2. T12-bootstrap binary compiles `src/compiler.talma` → T12.A
   binary A.
3. T12.A binary A compiles `src/compiler.talma` → T12.A binary
   B.
4. T12.A binary B self-emit equals T12.A binary A self-emit
   (fixed-point).

`tools/freeze-gate.sh 12` runs the steps using `frozen.clif` as
the single bootstrap point (consistent with introducer-tier
precedent: T7 has the same shape).

See `bootstrap/README.md` for the bootstrap source's specific
deviations from `src/compiler.talma`.

## Verification

`tools/freeze-gate.sh 12` passes all six checks:

1. Build T12.A from frozen.clif.
2. T12.A self-emit equals frozen.clif (byte-identical).
3. Build T12.B from T12.A's self-emit.
4. T12.B self-emit equals T12.A's self-emit (strong fixed-point).
5. factorial.talma → exit 120.
6. hello.talma → "hello, world\n", exit 0.

## Sizes

- `src/compiler.talma`: 4920 lines (T11 was 4322; +598 lines).
  Concentrated in: feenv + paramSigs + recoverIndirectCallSig
  emit infrastructure (~120 LOC), liftLambdas pre-pass +
  collectLambdas walker (~80 LOC), elabLambda + parseFnTypeForm +
  parseTypeIdent split (~60 LOC), elabCall scope fallback +
  elabCallIndirectVar (~30 LOC), TLambda Term variant + tcExpr
  arm + collectRefs arm (~25 LOC), typeToEmitTag/cwAnyTy FnType
  branches (~10 LOC), TLambda emit (emitLambdaValue,
  emitFnRefByName refactor) (~20 LOC), file-header rewrite
  (~110 LOC), per-defn substrate / breadcrumb commentary
  throughout (~140 LOC).
- `frozen.clif`: 382809 bytes (T11 was 354137; +28672 bytes,
  +8.1%). Growth is concentrated in (a) the dogfood site and
  the lifted lambda's CLIF function, (b) extra preamble lines
  per emit-time-augmented defn, and (c) general source-size
  growth from the new infrastructure.

## Carry-forwards

After T12 freeze:

- T13's closure-capture work (closure record format, capture
  mode, allocation strategy alignment with ARC-PROPOSAL §3 M1
  deferral).
- **T13 carry-forward: lifted-defn body type-checking under
  capture.** T12's V2 sub-resolution has tcExpr's TLambda arm
  return the FnType without re-checking the body; the body is
  checked through typeCheckGo's iteration over the lifted defn,
  which iterates with the lambda's params as its tEnv and no
  enclosing-scope access. This works at T12 because no-capture
  means the lambda body needs no enclosing tEnv. At T13,
  captured names live in the enclosing scope and the lifted
  defn's iteration won't see them; the body-check strategy
  needs extension. V2's locality benefit at T12 is not
  preserved across the closures arc unchanged.
- **T13/T14 carry-forward: TCO through variable callees (C2
  from PROPOSAL §14).** T12 emits TCallIndirect for variable-
  bound function calls even in tail position. Per DESIGN.md §2
  invariant 6 ("TCO is Day-1 semantics"), tail-call
  optimization through variable-bound callees becomes
  load-bearing when capture-heavy higher-order recursive
  helpers land — a closure-converted fold over a list, for
  example, is a recursive call through a variable-bound
  function value in tail position. If T13's bulk-dogfood
  surfaces deep recursive sites that stack-grow because of
  C1's deferral, that's the substrate finding that earns C2.
- **Extern-conv FnType surface form.** T12's parseType FnType
  arm defaults to ccTail; future tier may extend the surface
  to take an explicit conv when a source site needs SystemV-
  conv FnType values. tEqFnType already compares conv tags
  structurally, so future ccSysv FnType values type-check
  correctly the moment the parser produces them.
- The pre-existing data-decl-without-malloc-extern crash.
  Latent across seven tiers (T10a, T10b1, T10b2a, T10b2b, T11,
  T12). Disposition unchanged.
- Per-Term-position diagnostics. Same status.
- The future-tier breadcrumbs at lines 3015-3019 (typeToEmitTag)
  and 3030-3043 (cwAnyTy). T12 acts on them — the comments
  evolve to describe the now-live FnType branch and document
  the next-tier extension shape.
