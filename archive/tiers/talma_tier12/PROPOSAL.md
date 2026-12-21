# T12 proposal: lambda-as-introducer (no capture)

T12 is the second tier of the closures arc, scoped per the
arc-shape PROPOSAL (`../talma_tier11/ARC-PROPOSAL.md`) and the
audit's split decision (2026-05-19): T11 = indirect-call
refinement (Candidate D, frozen); T12 = lambda-as-introducer
(Candidate A); T13 = closure capture; T14 = bulk dogfood.

> **Audit resolutions (2026-05-20).** Five decision points
> resolved by the T12 audit:
>
> 1. **(§2.3) E2 — emit-tEnv shadow** for TVar-callee FnType
>    recovery at emit time. Light extension that preserves F1.
> 2. **(§3.2) V2 — TLambda survives through emit.** Lifting
>    happens at emit time, not elab time. Localized cost in
>    three arms (tcExpr, emit, collectRefs) rather than spread
>    across the elab\* family. Eliminates audit ask 3 entirely.
> 3. **(§5.1) Accumulator threading: moot under V2.** No defns
>    accumulator to thread. The decision space (N1.a/b/c)
>    collapses.
> 4. **(§4.1, §4.2) L1 — `(fn (params) ret-type body)`** with
>    deferrals: FnType-as-declared-ret deferred, recursive
>    lambdas deferred to a future tier with self-name binder.
> 5. **(§8) D1 — synthetic structural-existence-proof dogfood**
>    that **exercises FnType-typed parameters**, so the
>    typeToEmitTag/cwAnyTy FnType branches go live at T12's
>    freeze rather than landing as dead code (the
>    branch-coverage gap from T10b2a does not recur). The
>    closures-arc cost of splitting A from B is paid honestly
>    here: T12 is structural, T13 lands the ergonomic payoff.
>
> **Bridge.** Stage a `bootstrap/` directory under T12.
> First bootstrap-style bridge in nine tiers; introducer-tier
> precedent matches T7. Under V2 the bridge surface is narrow:
> dogfood site rewrites back to direct calls; the elab\* family
> stays unchanged.
>
> **Two findings the D1+FnType-typed-parameter dogfood
> requires** (see §13, §14): parseType extension for an FnType
> surface form, and elabCall scope-fallback for variable-bound
> callees. Both substrate extensions T12 owes; surfaced before
> code lands per the established protocol.

T12 is one feature: introduce a surface form `(fn (params)
ret-type body)` that elaborates to a new Term node `TLambda`
(or similar — substrate audit decides). The lambda's body
captures NOTHING from enclosing scope: it can reference its own
parameters and top-level names only. Lowering: each TLambda
becomes a synthesized top-level defn (lambda-lifting per N1);
the lambda *expression* evaluates to a function pointer that
flows through T11's indirect-call shape (TFnRef +
TCallIndirect / TTailCallIndirect).

> **Decisions against current state.** T12 is decided against
> T11.A's source. The basic-checking arc is closed; T11's IR
> refinement is substrate. The reroute invariant established at
> T10b2a is preserved across the basic-checking arc; T12's
> typeToEmitTag / cwAnyTy extension for FnType is the
> precondition T11 anticipated and deferred.

> **Bug vs limitation.** T11's `emitCallIndirectValue` is
> right for T11's conditions: every TCallIndirect callee is
> a TFnRef whose name names a known top-level defn, so emit-time
> sigref recovery walks the callee's name field via fnFind.
> T12's F1 commitment (first-class function values flow
> anywhere a value can) surfaces a substrate gap — the callee
> Term may be a TVar resolving (at emit time) to a
> function-pointer vid whose underlying FnType is no longer
> statically recoverable from the callee's syntactic shape.
> Frame as stage-of-development feature gap, not defect T11
> shipped with. Same protocol shape as T10b's splits.

## 1. Goal restated

After T12:

- Surface accepts `(fn (params) ret-type body)` where `params`
  is a list of `(name type)` items matching `(defn ...)` shape
  and `body` is an expression. The form may appear anywhere a
  value can.
- A new Term variant TLambda carries the lambda's params, ret
  type, body, and the gensym'd lifted-name slice.
- Each TLambda lowers to two things: (a) a synthesized
  top-level defn `(defn __lambda_<gensym> ((p1 T1) ...) Ret
  body)` registered in the program's fn-table and defns list,
  and (b) the lambda expression elaborates to a TFnRef pointing
  at the lifted name.
- tcExpr's TLambda arm builds the FnType from the lambda's
  declared params and return; checks the body against the
  declared return type in the lambda's parameter env (no
  enclosing-scope captures).
- The body of the synthesized lifted defn type-checks like any
  other defn (typeCheckGo iterates over all defns including
  lifted ones).
- typeToEmitTag and cwAnyTy extend to handle FnType values:
  emit-tag = (tagLong); rendered text = "i64". Same shape as
  T10b2a's DataType extension.
- Dogfood: at least one site in T11.A's source rewrites
  through a no-capture lambda — see §8 for the open question
  on which site honestly exercises the new shape.

T12 does NOT introduce:
- Capture from enclosing scope. T13.
- Lambda surface variants beyond L1 (single-arg `(fn x . body)`,
  curried `(λ ...)`, etc.). Per ARC-PROPOSAL §6.1, L1
  preserves options.
- Bulk migration of direct calls to indirect. T14.
- Currying. Per [[project-no-currying]], malformed today.
- Polymorphic function types. Polymorphism arc.

## 2. Substrate audit (against T11.A)

### 2.1 What T11.A already provides

T11.A landed substantial machinery T12 reuses directly:

- **Three Term variants are in place:** TFnRef
  (line 390), TCallIndirect (line 391), TTailCallIndirect
  (line 392). Their accessors (tFnRefNp, tFnRefNl,
  tCallIndirectCallee/Args/N, tTailCallIndirectCallee/Args/N)
  are synthesizer-generated.
- **FnType carries (params, nParams, ret, conv)** (line 449).
  The synthesizer regenerates fnTypeConv automatically.
- **fnSigToFnType** (line 2423) builds an FnType from an FnSig
  by extracting param types from the Param 3-tuple list and
  copying into a Type-only array. T12 reuses this at the
  TLambda type-check site to construct the FnType the lambda
  expression evaluates to.
- **callOrTailcallIndirect** (line 2206) builds the indirect
  call given an FnSig, callee name, args, and tail-position
  flags. T12's lambda-lifted defns get FnSigs at registration
  time; for an *immediate* lambda call (rare; usually a lambda
  is bound first via let), the same callOrTailcallIndirect
  path applies after the lambda is lifted.
- **emitCallIndirectValue** (line 3976) and
  **emitTailTailcallIndirect** (line 4028) lower TCallIndirect
  / TTailCallIndirect against a TFnRef callee. **They assume
  the callee is TFnRef.** Lines 3983-3985 walk
  `(tFnRefNp callee) (tFnRefNl callee)` to recover the
  callee's FnSig via fnFind; lines 3988 and 4037 recover the
  sigref index from the same name.
- **emitFnRef** (line 3940) lowers TFnRef to
  `vR = func_addr.i64 fnN`. T12 reuses this directly: a
  lambda value IS a TFnRef pointing at its lifted name.
- **gensymName** (line 1801) mints "__t-LINE-COL" slices.
  Already used by elabDestructureLet (line 1820) and elabMatch
  (line 2118). T12 reuses this for the lambda-lifted defn name
  — though the prefix needs to be different (see §3.3) to
  avoid collisions with destructuring temps.
- **collectRefs** (line 3283) accumulates fn refs and data
  refs by walking a Term. TFnRef adds (np, nl) to fnRefs;
  TCallIndirect / TTailCallIndirect recurse through the
  callee. T12's TLambda variant needs a collectRefs arm — see
  §3.4.
- **typeCheckGo** (line 2447) walks defns and runs tcExpr on
  each body. Lifted lambda defns added to `programDefns` are
  picked up automatically.

### 2.2 What T12 needs to add

- **Term variant TLambda.** Carries the lifted name slice
  (np, nl), the params (the same Param 3-tuple list shape
  parseParams produces), the declared return type, and the
  body Term. See §3 for field details.
- **Surface form parser hook.** elabFormGo (line 1778) gains
  one branch: `(if (sidentEqCstr head (addrOf kwFn))
  (elabLambda s vt) (elabCall ...))`. See §4 for L1's surface
  details.
- **elabLambda.** Parses `(fn (params) ret-type body)`,
  validates parameter shapes (parseParams already does this),
  parses the return type (parseType), gensyms a lifted name,
  elaborates the body in a *lambda-only* scope (params only,
  no enclosing scope — N1's no-capture restriction), returns
  a TLambda Term. Pure (no side-effects on programDefns under
  V2; the lift pre-pass §5.1 handles registration).
- **parseType FnType extension.** New surface form for FnType
  parameter type declarations. See §13.
- **elabCall scope fallback.** When the call head is a
  variable-bound name (in scope), route through TCallIndirect
  with a TVar callee. See §14.
- **liftLambdas pre-pass.** Walks programDefns collecting
  TLambda nodes from each body; registers their FnEntries
  into programFns and DefnEntries into programDefns. See §5.1.
- **tcExpr TLambda arm.** Returns FnType from the lambda's
  params + ret + ccTail. Body is checked through typeCheckGo's
  iteration over the lifted defn (registered by the pre-pass).
  See §7.
- **typeToEmitTag and cwAnyTy FnType branches.** Add the
  (tagFnType) check before the Prim fallthrough. See §6.
- **emit TLambda arm.** Sibling-emit infrastructure: when
  emitFunction visits a defn whose body contains TLambdas,
  emit each lifted lambda as a sibling CLIF function; the
  TLambda nodes in the enclosing defn's body emit
  func_addr.i64 against the lifted fnN. See §3.2.
- **collectRefs TLambda arm.** Adds the lifted name to fnRefs
  so the enclosing defn's emitFnDecls produces the
  corresponding sigN/fnN pair. See §3.4.
- **emit-tEnv shadow.** Parallel to eenv for tracking the
  underlying-name-of-lambda for TVar callees. See §2.3.

### 2.3 TVar-callee at emit time (audit-resolved E2)

T11.A's emit path has a load-bearing assumption named honestly
in the comment at lines 3970-3975:

```
; The callee's signature is recovered by walking the callee Term
; to find the underlying name (T11: TFnRef provides it directly).
; The general case (callee is an arbitrary FnType-typed Term, e.g.
; a lambda value or a function-typed parameter) lands at T12 with
; lambda introducers and properly threaded sigrefs.
```

T12 is that future tier. F1 (first-class function values) means
the callee can be a TVar resolving to a function-typed binding,
not just a TFnRef. T11.A's `emitCallIndirectValue` at line 3984
walks `(tFnRefNp callee) (tFnRefNl callee)` — reading
TFnRef-shaped fields off a TVar Term reads wrong slots.

**Resolution: E2 — emit-tEnv shadow.** Maintain a parallel
emit-tEnv (`name → underlying-name-of-lambda`) alongside the
existing value-id eenv (line 3354+). Populate at the binding
sites where a TFnRef value gets bound to a name:

- emitTailLet / emitValueLet on `(TLet f-np f-nl (TFnRef Lnp
  Lnl) body)`: extend emit-tEnv with `(f-np, f-nl) → (Lnp,
  Lnl)`. Recurse into body with the extended emit-tEnv.
- Function-typed parameter binding (when a defn is declared
  with an FnType-typed parameter and called with a TFnRef arg):
  the param's underlying name is the TFnRef's name; bind in
  emit-tEnv at the defn entry site. (Implementation: extend
  bindParamVidsGo at line 4105 to also seed emit-tEnv when a
  param is FnType-typed.)

emitCallIndirectValue on a TVar callee:
1. Read the underlying name from emit-tEnv via the TVar's (np,
   nl).
2. Look up that name's FnEntry / FnSig from programFns (which
   contains lifted defns post-lift).
3. Compute sigref index via namerefFind on fnRefs (which
   already includes the underlying name because collectRefs
   adds it via the TFnRef arm at line 3316).
4. Emit `call_indirect sigN, vCallee, args` as today.

The TVar's value-id (function pointer i64) comes from the
ordinary eenv lookup as for any TVar. The emit-tEnv only
supplies the *name* used for sigref/FnSig recovery.

Structural cost: parallel to eenv (~30 LOC across emit-tEnv
helpers, emitTailLet/emitValueLet hooks, bindParamVidsGo
extension, emitCallIndirectValue/emitTailTailcallIndirect
TVar-callee branch). The breadcrumb at lines 3970-3975 names
this exact extension; T12 acts on it.

What E2 does NOT pre-decide: the closure record format at T13.
A closure-captured variable becomes a slot read in T13's
representation; emit-tEnv stays scoped to the no-capture case
at T12. T13's substrate may extend or replace emit-tEnv when
captures land.

### 2.4 Dogfood site (audit-resolved D1, FnType-parameter-exercising)

ARC-PROPOSAL §2.A anticipated: "If T12 surfaces no honest
no-capture dogfood site, that's a finding worth surfacing —
may suggest A and B want bundling."

The substrate audit confirms the anticipation: T11.A has no
naturally-arising no-capture lambda site that would make the
source meaningfully better. Recursive `Go`-suffix helpers
can't be lambda-lifted (no self-name binder at L1). The 24
elab\* family threads `(sc fns data vt curConv tail)` —
capture-heavy. The cwiUnop / cwiBinop / cwiIcmp helpers
already exist by name; wrapping them in a let-bound lambda
adds nothing.

**Resolution: D1 — synthetic structural-existence-proof dogfood
that exercises FnType-typed parameters.** Documented openly in
the freeze README as substrate-only, not ergonomic. The
ergonomic payoff lands at T13 with capture.

The audit's caveat names the additional discipline that
narrow D1 candidates fail: a dogfood like
`(let cl (fn (s) i64 (cstrLen s)) (cl X))` exercises lambda
introducer + lambda-lifting + TCallIndirect, but **does NOT
exercise FnType-typed parameters in any defn signature**.
The typeToEmitTag/cwAnyTy FnType branches added in §6 don't
go live at T12's freeze under such a narrow site —
cwWriteParamTypes never reaches the FnType branch.

T10b2a accepted that branch-coverage gap explicitly because
the synthesizer change was deferred to T10b2b. T12 has no
such reason: the introducer can produce FnType-typed defns
directly, so the helpers' FnType branches should be
exercised at T12's freeze, not deferred again.

**Dogfood shape:** add a defn declared with an FnType-typed
parameter, called from a site that passes a TFnRef value:

```
(defn applyI64ToI64 ((f FnType[(i64) i64]) (x i64)) i64
  (f x))                              ; TCallIndirect on TVar f
```

```
(applyI64ToI64 (fn (n i64) i64 (iadd n 1)) 41)
                                       ; passes a TFnRef value
                                       ; into an FnType param slot
```

(Notation tentative — the FnType surface form is one of
the implementation findings T12 owes; see §13.)

The introducing site lives in `compiler.talma` as a real
helper. Candidate placement: a helper that takes a function
parameter and applies it to a single i64 — used at one
existing site that currently calls a fixed function by name.
The site choice has to be honest: the helper has to be
*used* somewhere in the compiler source, not declared and
never called. Picking the site is implementation work; the
substrate audit can't pre-pick it because the question is
"which existing direct call site benefits from being routed
through an FnType-parameter-taking helper" — judgment call
during implementation, surfaced if no honest site emerges.

What the dogfood exercises end-to-end:

- elabLambda parses `(fn ...)` and emits TLambda + TFnRef.
- collectRefs walks TLambda (V2 arm) and the TFnRef arg.
- elabCall on `(applyI64ToI64 ...)` resolves applyI64ToI64
  as a known direct call (per existing elabCall path); the
  TFnRef value flows as one of its args.
- typeCheck: the lifted lambda's defn type-checks under
  typeCheckGo. tcCall on applyI64ToI64 reads its
  declared FnType-typed parameter type and validates the
  argument's FnType matches via tEqFnType.
- emit: applyI64ToI64's signature emit goes through
  cwWriteParamTypes → cwAnyTy → **FnType branch live**.
- emit: the call site's argument coercion goes through
  emitCallArgs, which hits cwiCoerceFromI64 → typeToEmitTag
  → **FnType branch live**.
- emit: applyI64ToI64's body has a TCallIndirect with a TVar
  callee (the parameter f), which exercises **E2's emit-tEnv
  TVar-callee path**.

**Three live branches at T12's freeze.** The dogfood is
structural, but every introduced extension is exercised. The
T10b2a branch-coverage gap does not recur.

The §11 bridge surface stays narrow under V2 + this dogfood:
T12.A's source contains the `applyI64ToI64` defn (with FnType
parameter) plus its call site and the synthetic lambda
literal at the call site. The bridge rewrites these back to
direct calls; the elab\* family stays unchanged.

### 2.5 What stays in existing rules

- **The reroute invariant** is preserved by extension. T12's
  typeToEmitTag and cwAnyTy gain FnType branches that map
  FnType to (tagLong) / "i64" (the same physical lowering as
  Long/Ptr/DataType — function pointers are i64 at the CLIF
  level). All existing emit sites that route through these
  helpers continue to work; no new direct primKind sites
  introduced.
- **The narrowed structural bridge** (T10b2b's tEq Long↔X
  clause for heterogeneous-array element loads) doesn't
  participate. Lambda values don't flow through `(loadI64
  ...)` over an args/cases/els array in any T12 path the
  audit has surfaced; the bridge stays scoped to the same
  case as T10b2b.
- **The noreturn-as-bottom rule** (T10b1) covers
  noreturn-returning lambdas in the same way it covers any
  noreturn return. tcExpr's TLambda arm needs to allow the
  lambda body's type to be noreturn or equal to the declared
  return — same predicate as tcCall's tail-call return rule
  at line 2587-2589.
- **Cranelift `func_addr.i64` and `call_indirect`** are
  already T11's lowering targets. T12 reuses them.

## 3. The TLambda variant choice

### 3.1 Field shape

```
(data Term
  ...
  (TLambda  (np i64) (nl i64) (params i64) (ret Type) (body Term)))
```

Where:
- `(np, nl)` is the lifted name slice (gensym'd at elab).
  Stored on the TLambda Term so collectRefs can add it to
  fnRefs at the introducer site (parallel to TFnRef's
  collectRefs arm). Also so the elaborator's lifting pass
  can register the synthesized defn against the same name.
- `params` is a list of Param 3-tuples — same shape
  parseParams produces and same shape FnSig.params holds.
- `ret` is the declared return Type.
- `body` is the lambda's body Term.

### 3.2 TLambda survives elaboration (audit-resolved V2)

**Resolution: V2 — TLambda is a Term variant carried through
type-check and emit.** elabLambda builds a TLambda Term and
returns it. tcExpr's TLambda arm builds the FnType and checks
the body. emit's TLambda arm performs the lift at emit time:
the body becomes a sibling CLIF function and the TLambda
expression evaluates to func_addr.i64 against the synthesized
fnN.

Why V2 over V1:

- **Locality of cost.** V1 forces elabExpr to thread a
  defns-accumulator through every elab\* defn (~24 sites,
  ~80 LOC of mechanical churn) and changes elab's contract
  for the entire closures arc and beyond. V2 concentrates
  cost in three arms (tcExpr, emit, collectRefs).
- **Per-tier independence.** Per
  [[feedback-option-preservation-not-deferral]], a deferral
  that imposes ongoing threading cost across tiers is the
  failure mode. V1's accumulator stays in elabExpr's
  signature for T13 + T14 + every later tier touching elab.
  V2's three arms don't propagate.
- **Eliminates a decision-space class.** Under V2 the entire
  N1.a/b/c question (ARC-PROPOSAL audit ask 3, originally
  this PROPOSAL's §5.1) becomes moot — there's no defns
  accumulator because lifting is per-defn at emit time, not
  during elab.

V2's substrate cost:

- **tcExpr TLambda arm.** Builds FnType from params + ret;
  checks body against declared ret in lambda-only env (no
  enclosing scope captures); returns the FnType. ~10 LOC.
  See §7.
- **emit TLambda arm.** Two sub-paths — value position emits
  the func_addr.i64 result; tail position can emit
  func_addr.i64 then return-coerce, falling through
  emitTailLeaf (TLambda is a leaf in tail position, like
  TFnRef). The lift itself: emit walks the enclosing defn's
  body, finds TLambda nodes, emits a sibling CLIF function
  per TLambda before / after the enclosing defn's emit.
  Implementation question (resolved below in §5): pre-pass
  collects all TLambda subtrees from the enclosing defn,
  emits each as a sibling, then emits the enclosing defn
  with TLambda arms emitting func_addr.i64 against the
  pre-collected lifted name. ~50-60 LOC.
- **collectRefs TLambda arm.** Adds the lifted name to fnRefs
  (so the enclosing defn's preamble emits the corresponding
  sigN/fnN pair); recurses into the lambda body to collect
  refs that cross into the enclosing defn's preamble.
  ~5 LOC.

V2 surfaces one substrate question the audit's V2 framing
gestured at but didn't resolve: **where does the lifted
defn's FnSig get registered for fnFind / FnEntry lookups?**
The post-elab program has only the user-written defns in
programDefns / programFns. tcExpr's TFnRef arm at line 2555
uses fnFind to recover an FnSig — but the lifted defn isn't
in programFns at type-check time under V2 (no elab-time
registration).

**V2 sub-resolution — register lifted FnSigs at type-check
time:** typeCheckGo gets a pre-pass that walks each defn's
body collecting TLambda subtrees and registering their
FnSigs into programFns. The lifted defn's body is also
queued for typeCheckGo's main pass so the body's own
type-checking happens. Registration is keyed by the
TLambda's gensym'd (np, nl). Cost: ~25 LOC for the pre-pass
walker; a parallel pre-pass at emit time can refer to the
same gensym'd names (programFns is shared; one
side-effecting pre-pass writes to it once and both
type-check and emit consume it).

Concretely the typeCheck driver becomes:

1. **Pre-pass.** Walk every user-written defn's body
   collecting TLambda nodes; for each, push a synthesized
   FnEntry into programFns and a synthesized DefnEntry into
   programDefns. The lifted defns appear in programDefns
   AFTER the user-written ones, so they're processed at the
   end of typeCheckGo's main loop.
2. **Main pass (existing).** typeCheckGo iterates over
   programDefns including the lifted ones; tcExpr type-checks
   each body. tcExpr's TLambda arm checks the lambda's body
   AGAIN — redundant. Choose one of:
   - Skip the TLambda arm during the main pass when the
     enclosing defn is a *user* defn (the lifted defn's body
     check happens through typeCheckGo's lifted-defn arm).
     Requires distinguishing user vs lifted defns; cheap (a
     flag on DefnEntry, or check by name prefix).
   - tcExpr's TLambda arm just returns the FnType without
     re-checking the body; rely on typeCheckGo's lifted-defn
     iteration for body checking.

The second sub-option is cleaner. tcExpr's TLambda arm
becomes:

```
((TLambda np nl params ret body)
  (fnSigToFnType (fnSig params ret (ccTail))))
```

— pure FnType construction; body is checked via typeCheckGo's
iteration over the lifted defn registered in programDefns.

**This is the V2 finding that the audit-time framing didn't
explicitly call out.** The pre-pass against programFns /
programDefns is the price V2 pays. It's a small price; the
substrate is local; the cost doesn't propagate.

**Audit-resolved (2026-05-20):** the lift pre-pass between
elab and typeCheck is the structural consequence of V2's
settlement, not a separate decision. The "small elab-time
side-effect" alternative would reopen V1's threading
question (any registration from inside elabLambda's
recursion through elabExpr is either accumulator threading,
mutable-cell side-effect, or pass-2 return-shape threading —
all V1-flavored regressions). The pre-pass is committed.

### 3.3 Gensym prefix

T11's `gensymPrefix` is `"__t-"` (line 182), used by
elabDestructureLet's temporaries and elabMatch's scrutinee
binding. Lambda lifts need a distinct prefix to avoid name
collisions at the fn-table level — destructuring temporaries
are TVar names (in scope), lambda lifts are top-level defn
names. In practice they don't collide today (destructuring
temps don't reach programFns), but if future tier work
ever exposes destructuring temps to programFns, the prefix
collision would surface a hard-to-debug bug. Cheap to prevent.

Recommendation: add `(bytes lambdaPrefix "__lambda-\0")` and
mint lambda-lifted names as `__lambda-LINE-COL`.

### 3.4 collectRefs for TLambda

Under V2, TLambda appears in the enclosing defn's Term tree.
collectRefs is invoked from emitFunction (line 4189) on each
defn's body to build that defn's fnRefs / dataRefs.

Two sub-shapes:

- **Lambda body refs cross into the enclosing defn's
  preamble.** Anything the lambda body references (data
  symbols, fn names) needs an entry in some preamble. Under
  V2 lift-at-emit, the lambda body becomes its own CLIF
  function with its own preamble, so ITS refs go in ITS
  preamble. The enclosing defn's preamble only needs the
  lifted defn's name (so func_addr.i64 fnN works in the
  enclosing emit).
- **What collectRefs adds at TLambda site:** the lifted name
  (np, nl), so the enclosing defn's emitFnDecls produces
  `fnN = %__lambda-X sigN` and the func_addr.i64 reference
  resolves.

```
((TLambda np nl _ _ _)
  (let fns2 (namerefAdd fns np nl)
    (tuple fns2 data)))
```

The lambda's BODY is NOT walked from the enclosing defn's
collectRefs. The body has its own collectRefs invocation when
emit visits the lifted defn (which is in programDefns, picked
up by emitDefns at line 4275).

## 4. Lambda surface form (L1 details)

### 4.1 Spelling

```
(fn (<param>...) <ret-type> <body>)
```

Where:
- `<param>` is `(<name> <type>)` — same shape as `(defn ...)`
  parameters (line 1593, parseOneParam).
- `<ret-type>` is an SIdent naming a primitive type
  (`i8`/`i32`/`i64`/`ptr`/`noreturn`) or a user-declared
  `(data ...)` type (handled by parseType, line 1495).
- `<body>` is any expression.

T12's surface choice for a *lambda whose return type is
itself FnType* (e.g. higher-order functions returning
functions) is a downstream question — parseType doesn't
currently produce FnType at the surface. T12 doesn't need
this case (no higher-order returns at T12; the basic-checking
arc surfaced no FnType-as-declared-ret-type sites). Defer.

If the audit reads this as too restrictive, it's worth
surfacing whether T12 lands a `parseType` extension producing
FnType from a `(<param>...) -> <ret>` shape — but note this
interacts with the surface-shift arc (§13 of DESIGN.md).
Recommendation: defer.

### 4.2 What it does NOT pre-decide

Per [[feedback-option-preservation-is-goal-directed]]: L1
preserves the path to DESIGN.md §1.5's target lambda shape
`(x: T) => body`. The S-expression spelling is a placeholder
that the surface-shift arc (DESIGN.md §13) will swap. L1's
*structural* commitments (multi-arg-explicit, ret-type
explicit at the surface, params-with-types) are
shape-preserving for the target. Currying-by-default
(DESIGN.md §1.5) is downstream of the closures arc and earns
its own decision later — L1 doesn't preclude it.

### 4.3 The kwFn keyword

Add `(bytes kwFn "fn\0")` to the keyword table (around line
246). Add the `(if (sidentEqCstr head (addrOf kwFn))
(elabLambda s sc fns data vt curConv) ...)` branch to
elabFormGo (line 1778) before the elabCall fallthrough.

Caveat: `fn` is a short identifier and may collide with
user-chosen names. T11.A's source uses `fns` (the function
table) but no top-level defn or data symbol named `fn`.
sliceEqCstr is exact-match, so `fn` doesn't collide with `fns`,
`fnFind`, `fnEntry`, etc. **No collision at T11.A.**

## 5. Lambda-lifting strategy (under V2)

Under V2 the elab\* family stays unchanged. Lifting happens at
type-check time (registering the lifted FnSigs / DefnEntries
into programFns / programDefns via a pre-pass) and at emit
time (emitting each lifted defn as a sibling CLIF function
before / after its enclosing defn).

### 5.1 The lift pre-pass

Run between elab and typeCheck, called from `main` at line
4316 between `elaborate` and `typeCheck`:

```
(let u0 (elaborate forms vt)
  (let u1 (liftLambdas u0)               ; new pre-pass
    (let u (typeCheck u1 vt)
      ...)))
```

`liftLambdas`:
1. Walks each existing DefnEntry in `programDefns`.
2. For each defn body, walks the Term tree via
   `collectLambdas` collecting TLambda nodes (in encounter
   order; gensym names are already unique by line/col).
3. For each TLambda found, pushes a new FnEntry into
   programFns: `(fnEntry __lambda-np __lambda-nl (fnSig
   params ret (ccTail)) 0)`.
4. For each TLambda found, pushes a new DefnEntry into
   programDefns with the lambda body: `(defnEntry
   __lambda-np __lambda-nl line col body)`. The DefnEntry's
   line/col come from the TLambda surface form's position.
5. Returns the new Program.

Cost: ~30 LOC for the pre-pass walker plus the per-Term-variant
collector. The collector's shape parallels collectRefs — a
match on every Term variant, recursing into sub-Terms,
accumulating TLambda nodes seen along the way.

The typeCheckGo main pass (line 2447) then iterates over the
extended programDefns; the lifted defn bodies type-check
exactly as user-written ones. tcExpr's TLambda arm at the
*enclosing* defn's body just returns the FnType (per §3.2's
sub-resolution).

### 5.2 The lifted defn's signature

Each TLambda lifts to a defn whose signature is built from
the lambda's params + ret + ccTail (lambdas are
internal-only; never extern; never main; conv is always
Tail). The FnEntry registration:

```
(fnEntry __lambda-np __lambda-nl
         (fnSig params ret (ccTail))
         0)                            ; not extern
```

Pushed onto programFns. The DefnEntry registration:

```
(defnEntry __lambda-np __lambda-nl line col body)
```

Pushed onto programDefns. typeCheckGo (line 2447) iterates
over programDefns; the lifted defn gets type-checked
automatically with the lambda's params as its tEnv.

### 5.3 Body elaboration scope

Per N1, the lambda's body type-checks against ONLY the
lambda's parameters and top-level names. The elaborator's
scope (the cons-list of bound names) at the lambda
introduction site must be DISCARDED for the body
elaboration. elabLambda calls:

```
(let lambdaSc (scopeFromParams params)
  (let body (elabExpr bodyExpr lambdaSc fns data vt
                         (ccTail) 1)             ; tail=1 for lambda body
    ...))
```

NOT:

```
(let lambdaSc (scopeExtend sc <each param>)    ; WRONG: includes enclosing scope
  ...)
```

The discarded `sc` is what makes T12 a no-capture tier. T13
removes the discard.

### 5.4 The recursive-self-reference question

A lambda's body cannot reference its own gensym'd name (the
gensym is generated *at* elab time; the body has already been
parsed at that point). Recursive lambdas don't compose under
N1 — they need either (a) a fixpoint encoding the user writes
explicitly, or (b) an explicit self-name binder at the
surface (`(fn-rec self (params) ret body)` — but this is L4,
out of scope for L1). T12 explicitly does NOT support
recursive lambdas.

This is consistent with the dogfood-site finding (§2.4): the
recursive `Go`-suffix helpers in T11.A's source can't be
rewritten to no-capture lambdas at T12.

## 6. typeToEmitTag / cwAnyTy FnType extension

T11.A's helpers at lines 3015-3019 already name the future-
tier extension. T12 lands it.

### 6.1 typeToEmitTag

Current (line 3020-3023):

```
(defn typeToEmitTag ((ty Type)) i64
  (if (icmpEq (getField ty 0) (tagDataType))
      (tagLong)
      (getField (primKind ty) 0)))
```

T12 extension:

```
(defn typeToEmitTag ((ty Type)) i64
  (if (ior (icmpEq (getField ty 0) (tagDataType))
           (icmpEq (getField ty 0) (tagFnType)))
      (tagLong)
      (getField (primKind ty) 0)))
```

FnType lowers physically as i64 (a function pointer
address). Same emit-tag as DataType / Long / Ptr.

### 6.2 cwAnyTy

Current (line 3040-3043):

```
(defn cwAnyTy ((cw i64) (ty Type)) i64
  (if (icmpEq (getField ty 0) (tagDataType))
      (cwCstr cw (addrOf clI64Name))
      (cwTy cw (primKind ty))))
```

T12 extension:

```
(defn cwAnyTy ((cw i64) (ty Type)) i64
  (if (ior (icmpEq (getField ty 0) (tagDataType))
           (icmpEq (getField ty 0) (tagFnType)))
      (cwCstr cw (addrOf clI64Name))
      (cwTy cw (primKind ty))))
```

FnType renders as "i64" — same CLIF text as DataType / Long /
Ptr.

### 6.3 Branch coverage at T12 freeze

Per the audit-resolved D1 dogfood requirement (§2.4), T12's
dogfood includes a defn declared with an FnType-typed
parameter (the `applyI64ToI64` shape). That defn's signature
emit goes through cwWriteParamTypes (line 3403) → cwAnyTy →
the new FnType branch. The call site's argument coercion
goes through emitCallArgs → cwiCoerceFromI64 (line 3375) →
typeToEmitTag → the new FnType branch.

**Both branches go live at T12's freeze.** Same shape as
T10b2a's DataType extension would have had at T10b2a's freeze
*if* T10b2a had landed both the helper change and a defn
declaring a DataType return — T10b2a deferred the live use to
T10b2b explicitly. T12 has no equivalent reason to defer; the
helper extension and the FnType-using defn both ship in T12
because the dogfood requires it.

The future-tier breadcrumb pattern is preserved: the comment
at lines 3015-3019 evolves to describe the now-live FnType
branch and document the next-tier extension shape (e.g.
polymorphism's type-parameter rendering). Adding live cases
to the helpers does not delete their forward-extensibility
shape.

## 7. Type-checker rules (under V2)

### 7.1 tcExpr TLambda arm

Per §3.2's V2 sub-resolution, tcExpr's TLambda arm just
returns the FnType — body type-checking is handled by
typeCheckGo's iteration over the lifted defn registered in
programDefns by the lift pre-pass (§5.1).

```
((TLambda np nl params ret body)
  (fnSigToFnType (fnSig params ret (ccTail))))
```

The lifted defn's body type-checks under typeCheckGo's main
loop with the lambda's params as its tEnv, against the
lambda's declared `ret` as the enclosing-defn return type
(per the existing pattern at line 2459). All existing
tcCall / tcCallIndirect / tEq rules apply naturally.

### 7.2 tcExpr TFnRef arm continues to serve lifted names

T11.A's tcExpr TFnRef arm (line 2555) does:

```
((TFnRef np nl)
  (let entry (fnFind fns np nl)
    (if (icmpEq entry 0)
        (lexDie line col (addrOf errTcUnknownFn))
        (fnSigToFnType (fnEntrySig entry)))))
```

Under V2 + the lift pre-pass, lifted FnSigs are in programFns
before typeCheckGo runs. So when typeCheckGo iterates over
the *enclosing* defn (the user-written one containing the
TLambda) and reaches a `(let f (TFnRef Lnp Lnl) body)`,
fnFind for (Lnp, Lnl) succeeds and yields the lifted FnSig.
TFnRef's existing arm carries through unchanged.

This is the load-bearing reason for the lift pre-pass: it
guarantees programFns is closed under all referenceable
function names *before* tcExpr runs.

### 7.3 No new error string under V2

The existing `errTcRetType` from tcCall covers the
lambda-body-vs-declared-ret case, since the lifted defn's
body type-checks against its declared ret through the same
tcCall tail-call return rule (line 2587-2589). No new
errTcLambdaBody required.

## 8. Dogfood site (audit-resolved D1)

Per §2.4 the audit resolved D1 with a defn declared with an
FnType-typed parameter. The site choice (which existing
direct call benefits from being routed through an
FnType-parameter-taking helper) is implementation work, not
a substrate decision.

**Candidate placement direction.** A handful of T11.A's
non-recursive helpers take a fixed function name and apply
it. Rewriting one site to take an FnType parameter and pass
the function as a value exercises the new shape end-to-end
without distorting the surrounding code.

The honest constraint per [[feedback-decisions-against-current-state]]:
the rewrite must be a real change to T11.A's source, not a
declared-but-never-called helper. The freeze README will
document the structural-only nature explicitly (T12 lands the
introducer; ergonomic improvements wait for T13's capture).

If during implementation no honest site emerges that can be
rewritten without contortion, that's a substrate finding to
surface — not silently absorbed.

## 9. Audit resolutions (2026-05-20)

The five initial decision points plus the two PROPOSAL-rewrite
audit asks, all resolved:

1. **(§2.3) E2 — emit-tEnv shadow.** Maintain `(name →
   underlying-name-of-lambda)` parallel to eenv; populate at
   let-binding sites and FnType-typed-parameter binding sites;
   look up at TVar-callee emit sites.
2. **(§3.2) V2 — TLambda survives through emit.** Lifting
   happens at type-check pre-pass time (registering lifted
   FnSigs / DefnEntries) and at emit time (synthesizing
   sibling CLIF functions). Three localized arms: tcExpr,
   emit, collectRefs.
3. **(§5.1) Accumulator-threading: moot under V2.** No
   defns-accumulator question to answer.
4. **(§4.1, §4.2) L1 — `(fn (params) ret-type body)`** with
   FnType-as-declared-ret and recursive-lambda-surface
   deferred.
5. **(§8) D1 — synthetic structural-existence-proof dogfood
   that exercises FnType-typed parameters.** Branches in
   typeToEmitTag / cwAnyTy go live at T12's freeze.
6. **(§3.2) Lift pre-pass between elab and typeCheck.** Pure
   function from Program → Program; no elab-time mutation.
   The "small elab-time side-effect" alternative reopens
   V1's threading question and is rejected.
7. **(§14) C1 — TCallIndirect-only for variable callees at
   T12.** TTailCallIndirect-from-variable-callee earns its
   own future tier (or a polish tier between T13 and T14).
   The deferred decision is "add an IR rewrite pass at some
   future point," not "thread an extra concern through every
   tier" — genuine option-preservation.

## 9.5 Substrate findings the FnType-typed-parameter dogfood
demands

D1 with an FnType-typed parameter (`applyI64ToI64`-shape
helper) requires two T11.A substrate extensions the
audit-time framing didn't surface explicitly. Both are
mechanical and bounded but worth naming before code lands.

**See §13** for parseType extension (the surface needs a way
to express FnType in a parameter type slot).

**See §14** for elabCall handling of variable-bound function
names (the call site `(f x)` where `f` is a parameter, not a
known function name).

## 9.6 Other findings worth surfacing

The protocol expects mid-implementation findings. Surfaced so
far:

- **(Surfaced 2026-05-20 mid-implementation.) emit-tEnv keys
  on `(sigIdx, FnSig)`, not `(underlying-name-of-lambda)`.**
  The audit-resolved E2 framed emit-tEnv as a name-trace, which
  works for let-bound TFnRef values where there IS an underlying
  lifted name. The FnType-typed-parameter case (which D1's
  dogfood requires) has NO underlying name — the parameter `f`
  IS the function pointer. Keying emit-tEnv directly on
  `(sigIdx, FnSig)` makes both cases resolve uniformly: a
  let-bound TFnRef value extends with its lifted name's
  (sigIdx, FnSig); an FnType-typed parameter extends with the
  paramSig's (sigIdx, FnSig). emitCallIndirectValue on a TVar
  callee reads (sigIdx, FnSig) directly without a trace step.
  Renamed in source as `feenv` (function-type emit env) to
  distinguish from the value-id eenv.

- **(Surfaced 2026-05-20 mid-implementation.) emit needs a
  paramSigs preamble alongside fnRefs.** T11.A's emit
  infrastructure pairs every sigref with a fnref in the
  preamble (`sigN = ... fnN = %name sigN`). An FnType-typed
  parameter needs a sigref with NO paired fnref (the parameter
  IS the function pointer; there's no named-symbol target to
  bind). T12's emitFunction collects `paramSigs` from the
  declared parameter types alongside fnRefs from collectRefs;
  the preamble emits both, the combined namespace defines the
  sigref index space. Mechanical extension; surfacing because
  the audit-time framing in §2.3 named only the existing
  fnRefs + emitFnDecls path. ~30 LOC additional substrate.

- **Specific dogfood site.** §8 names the constraint (must
  exercise FnType parameter end-to-end) but defers the
  specific site to implementation. Substrate may suggest no
  honest site exists; surface immediately if so.

- **Precise feenv shape under future capture.** T13
  extends or replaces feenv when lambdas capture. T12's
  shape choice should not pre-decide T13's. The
  `name → (sigIdx, FnSig)` keying is tight enough that T13
  can extend (e.g. `name → (sigIdx, FnSig, captureSlot?)`)
  without restructuring.

- **The lift pre-pass's interaction with the
  data-decl-without-malloc-extern crash.** The pre-pass
  adds DefnEntries to programDefns; the existing crash is
  gated on `(extern "malloc" ...)` absence. Lift's added
  defns don't trigger the crash (compiler.talma has the
  extern), but a pathological user program with lambdas and
  no malloc could surface it. Carry-forward; not T12's
  concern.

## 10. Diff budget

Rough estimate under V2 + E2 + L1 + D1:

- New keywords `kwFn` + `lambdaPrefix`: ~3 LOC.
- `kwFn` dispatch arm in `elabFormGo`: ~3 LOC.
- New TLambda variant in `(data Term ...)`: ~2 LOC.
  Synthesizer regenerates its accessors automatically; the
  variant carries through tcExpr / emit / collectRefs as the
  V2 sub-resolution requires.
- `elabLambda` defn: ~25 LOC.
- parseType FnType surface extension (§13): ~25 LOC for the
  parser, plus ~5 LOC for the new surface form / keyword.
- elabCall scope fallback for function-typed parameters
  (§14): ~30 LOC.
- Lift pre-pass (`liftLambdas` + `collectLambdas`): ~50 LOC.
- tcExpr TLambda arm: ~5 LOC.
- typeToEmitTag and cwAnyTy FnType branches: ~6 LOC.
- emit-tEnv shadow extension: ~25 LOC across helpers and
  emitTailLet / emitValueLet hooks + bindParamVidsGo
  extension.
- emit TLambda arm + sibling emit infrastructure: ~50 LOC
  (the per-defn pre-walk that emits each lifted lambda as a
  sibling CLIF function, plus the TLambda → func_addr.i64
  emission in the enclosing defn's body).
- emitCallIndirectValue / emitTailTailcallIndirect: TVar
  callee branch ~30 LOC across both.
- Dogfood site (`applyI64ToI64`-shape helper + call site):
  ~15-25 LOC.
- Comment blocks and rationale: ~50 LOC.

**Total estimate: 320-390 LOC** of net source change, under
the soft cap (DESIGN.md §2 invariant 1: ~500 LOC). Per
[[feedback-loc-as-soft-bound]] this is signal not gate.

## 11. Bridge required (audit-resolved: yes)

T12 introduces `(fn ...)` surface forms that T11.A can't
parse. The dogfood under §8 + §13 uses both `(fn ...)` (the
lambda value) and the new FnType surface form (the
`applyI64ToI64` helper's parameter declaration). T11.A's
parser doesn't recognize either.

**Stage `talma_tier12/bootstrap/`.** Introducer-tier precedent
matches T7 (which has a `bootstrap/` subdirectory).

T12.A-bootstrap's source carries:
- The full T12.A compiler (TLambda, lift pre-pass, emit-tEnv,
  parseType FnType extension, elabCall scope fallback,
  typeToEmitTag/cwAnyTy FnType branches, `(fn ...)` parser
  arm in elabFormGo).
- The dogfood site rewritten back to direct calls so the
  bootstrap source itself uses no `(fn ...)` and no FnType
  surface declarations. T11.A can parse this.

Build chain:
1. T11.A binary compiles T12.A-bootstrap source → T12.A-bootstrap binary.
2. T12.A-bootstrap binary compiles T12.A source → T12.A binary
   A. T12.A's source contains the dogfood with `(fn ...)` and
   FnType parameters; T12.A-bootstrap can parse it because it
   IS a T12 compiler.
3. T12.A binary A compiles T12.A source → T12.A binary B.
4. Fixed-point: A == B byte-identical. This is T12's freeze
   gate.

Under V2 + the §8 narrow dogfood, the bootstrap-source
deviation from the regular T12.A source is small: just the
dogfood site reverted. The elab\* family is unchanged
(V2's locality benefit). Estimated bootstrap-vs-main
divergence: ~30 LOC at the dogfood site.

**This is the first bridge tier in nine** (T6, T8, T10a,
T10b1, T10b2a, T10b2b, T11 all bridge-free). The closures arc
is the largest shape change since T7; a bridge here is
consistent with introducer-tier precedent.

The freeze-gate.sh script may need extension to handle the
bootstrap step before T12's self-host fixed-point. Implementer
work; surface if the existing script doesn't compose.

## 12. Out of scope (deferred to T13+)

Per [[feedback-option-preservation]]:

- Capture from enclosing scope. T13.
- Closure records. T13.
- Capture mode decisions (by-value, by-reference, explicit
  capture lists). Per ARC-PROPOSAL §6.2, the audit-resolved
  C1 (capture-by-value, all enclosing names) lands at T13.
- Mutable bindings. Pre-empts capture-by-reference; not
  earned today.
- Recursive lambdas at the surface. Future tier, possibly
  L4 with explicit self-name binder.
- Higher-order returns (lambdas returning FnType-typed
  values). T12's parseType doesn't accept FnType at the
  surface. Future tier.
- Polymorphic function types. Polymorphism arc.
- Effect rows. Effect-rows arc.
- Currying. Per [[project-no-currying]], malformed today.
- Memory model decisions for closure records. Runtime-
  semantics arc; closures arc defers per ARC-PROPOSAL §3 M1.
- Bulk migration of direct calls to indirect / lambda.
  T14 (or post-T13).

## 13. Substrate finding: parseType extension for FnType

The audit-resolved D1 dogfood requires a defn with an
FnType-typed parameter:

```
(defn applyI64ToI64 ((f FnType[(i64) i64]) (x i64)) i64
  (f x))
```

T11.A's `parseType` (line 1495) handles only Prim primitives
(`i8`/`i32`/`i64`/`ptr`/`noreturn`) and DataType lookups via
vt. It produces `(Prim ...)` or `(DataType ...)` Type values;
it has no path producing `(FnType ...)` from the surface.

The PROPOSAL §4.1 originally framed this as: "T12's surface
choice for a *lambda whose return type is itself FnType* is a
downstream question." But D1's FnType-parameter dogfood
forces the related question — **how does the parameter type
slot accept a function type?** — to be answered now, not
deferred.

**Resolution: parseType gains an FnType-shape arm.** Surface
form options:

- **(P1) S-expr-style call shape** — `(FnType (param-types)
  ret-type)`:
  ```
  (defn applyI64ToI64 ((f (FnType (i64) i64)) (x i64)) i64 ...)
  ```
- **(P2) Bracket-style with arrow** — `[paramTypes -> retType]`:
  ```
  (defn applyI64ToI64 ((f [i64 -> i64]) (x i64)) i64 ...)
  ```
- **(P3) C/Rust-style fn-keyword** — `(fn paramTypes retType)`:
  ```
  (defn applyI64ToI64 ((f (fn (i64) i64)) (x i64)) i64 ...)
  ```

Per [[feedback-option-preservation-is-goal-directed]]: each
option preserves the path to DESIGN.md §1.5's target syntax
`Int -> Bool` differently. P2's arrow form is closest to the
target's `->` notation. P1's call-shape is most consistent
with the existing Lispy surface (every type form is a head
keyword + arguments). P3 reuses `kwFn` but at the type level,
mixing term- and type-level meaning of `fn`.

**Recommendation: P1.** Most consistent with the existing
S-expr surface. The surface-shift arc (DESIGN.md §13) will
swap the spelling to the target's `Int -> Bool` form
regardless. P3's reuse of `fn` for both term-level lambda
introducer and type-level function-type constructor is a
soft pre-commitment — `kwFn` becomes head-keyword for two
distinct things — that could complicate later parser work.

P1's parser arm in parseType:

```
; If `s` is an SList whose head is the SIdent "FnType":
;   (FnType (paramType...) retType)
;
; Build an FnType Type by recursively parseType-ing each
; param type and the ret type.
(if (isFormNamed s (addrOf kwFnType))
    (parseFnType s vt)
    ...)
```

Where `kwFnType` is a new bytes literal `"FnType\0"`. The
parser walks `(formItem s 1)` (the param-types SList), maps
`parseType` over its items into a Type-only array, then
parses `(formItem s 2)` as the ret type. Constructs `(fnType
paramArr nParams ret (ccTail))` — hardcoding ccTail is
correct at T12 because all lambdas are ccTail (lambdas are
internal-only, never extern, never main).

**The (ccTail) hardcoding is a finding worth surfacing.** A
future tier might want extern function-type values
(SystemV-conv FnType) — e.g. a function taking a libc-style
callback as a parameter. T12 doesn't need this (no source
site uses it), and per [[feedback-option-preservation]] hard
exclusion is the failure mode. The parseType FnType arm
defaults to ccTail; a future tier can extend the surface to
take an explicit conv (`(FnType (i64) i64 sysv)`) when
substrate demands it. Soft exclusion via not-building-a-
prerequisite — the type-checker's tEqFnType already compares
conv tags structurally (line 2402), so future ccSysv FnType
values would type-check correctly the moment the parser
produces them.

Cost: ~25 LOC for parseFnType + the dispatch arm + the new
keyword.

## 14. Substrate finding: elabCall scope fallback for variable callees

T11.A's `elabCall` (line 2182) resolves the call head to an
FnEntry via fnFind:

```
(defn elabCall ((s Surface) (head Surface) ...) i64
  (let np (sIdentPtr head)
    (let nl (sIdentLen head)
      (let entry (fnFind fns np nl)
        (if (icmpEq entry 0)
            (lexDie (sLine head) (sCol head) (addrOf errUnknownFn))
            ...)))))
```

Under D1's dogfood, the lifted defn's body looks like:

```
(defn __lambda-X ((... params ...) ...) ret
  ...)

(defn applyI64ToI64 ((f (FnType (i64) i64)) (x i64)) i64
  (f x))                       ; <-- (f x): f is a parameter,
                               ;     not a known fn name
```

When elabCall reaches `(f x)`, the head identifier `f` is
NOT in the fn-table — it's a parameter binding. T11.A's path
fires `errUnknownFn` and dies.

**Resolution: elabCall checks scope first; if `f` is in
scope, route through the indirect-call path with a TVar
callee.**

```
(defn elabCall ((s Surface) (head Surface) (sc i64) ...) i64
  (let np (sIdentPtr head)
    (let nl (sIdentLen head)
      (if (scopeContains sc np nl)
          (elabCallIndirectVar s head sc fns data vt curConv tail)
          (let entry (fnFind fns np nl)
            ...)))))
```

`elabCallIndirectVar` builds the TCallIndirect (or
TTailCallIndirect) with the head as a TVar callee. The args
are elaborated normally. At elab time, the FnSig isn't
available (the variable could bind to any FnType-typed
value); type-checking handles arg-type validation through
tcCallIndirect's existing path (line 2608, reading FnType
from the callee's type).

**The tail-position decision shifts.** elabCall today
consults `(fnSigConv sig)` to decide whether the call can be
a tail call (callOrTailcall at line 2227). For a variable-
bound callee, the FnSig isn't known at elab time. The
emit-tEnv at type-check time DOES know the underlying
lambda's FnSig (the lift pre-pass populates programFns), but
elab runs before the lift pre-pass.

Two viable shapes:

- **(C1) Always emit TCallIndirect for variable callees,
  never TTailCallIndirect.** Sub-optimal — variable-bound
  lambdas in tail position miss the tail-call optimization.
  But it's correct: TCallIndirect-then-return works; the only
  cost is stack growth on deep recursion through variable
  callees.
- **(C2) Defer the tail-vs-non-tail decision to type-check
  time.** The lift pre-pass populates programFns; type-check
  then walks the IR and rewrites TCallIndirect →
  TTailCallIndirect at sites where the callee resolves to a
  ccTail FnSig and the position is tail. New pass; ~30 LOC.

**Recommendation: C1 at T12.** TCallIndirect is correct;
TTailCallIndirect is an optimization. T12 lands the
introducer; the optimization can be earned by a future tier
(possibly inside T13 or a polish tier between T13 and T14).
C2's IR rewrite is structurally heavy and the substrate cost
isn't earned by T12's dogfood (the dogfood's `(f x)` is in
the body of a one-liner, not a deep recursive site). Deferral
is honest — it doesn't preclude C2 later, and the failure
mode is suboptimal codegen, not incorrectness.

**However: this reverses one shape T11 established for direct
calls.** T11's bufGrowCap dogfood exercises
TTailCallIndirect explicitly (the recursive self-call lifts
to return_call_indirect). Variable callees taking the
TCallIndirect-only path means T12 has TTailCallIndirect alive
in the IR but no NEW site exercising it from a variable
callee. Branch-coverage observation: T11 already exercises
TTailCallIndirect at bufGrowCap; T12's variable-callee path
doesn't degrade existing coverage, just doesn't extend it.
Acceptable.

The audit calls on C1 vs C2 — recommendation is C1 for the
T12 scope.

Cost: ~30 LOC for elabCallIndirectVar + the scope-check arm
in elabCall.

**Implementation hygiene:** T11.A's elabCall always produces
TCall / TTailCall (or TCallIndirect via the bufGrowCap
special case at line 2194-2196). T12's elabCall produces
TCallIndirect with a TVar callee when the head is in scope —
a signature behavior change. Document at elabCall's
declaration so future-tier readers see the dispatch. The
bufGrowCap special case stays separate (it's a T11 dogfood
artifact, not part of T12's scope) — by-name and by-binding
paths cohabit.

## 15. Carry-forwards

After T12 freeze:

- T13's closure-capture work (closure record format, capture
  mode, allocation strategy alignment with ARC-PROPOSAL §3
  M1 deferral).
- **T13 carry-forward: lifted-defn body type-checking under
  capture.** T12's V2 sub-resolution has tcExpr's TLambda arm
  return the FnType without re-checking the body; the body is
  checked through typeCheckGo's iteration over the lifted
  defn, which iterates with the lambda's params as its tEnv
  and no enclosing-scope access. This works at T12 because
  no-capture means the lambda body needs no enclosing tEnv.
  At T13, captured names live in the enclosing scope and the
  lifted defn's iteration won't see them; the body-check
  strategy needs extension. Naming this here so T13's audit
  is alert to it — V2's locality benefit at T12 is not
  preserved across the closures arc unchanged.
- **T13/T14 carry-forward: TCO through variable callees (C2
  from §14).** T12 emits TCallIndirect for variable-bound
  function calls even in tail position. Per DESIGN.md §2
  invariant 6 ("TCO is Day-1 semantics"), tail-call
  optimization through variable-bound callees becomes
  load-bearing when capture-heavy higher-order recursive
  helpers land — a closure-converted fold over a list, for
  example, is a recursive call through a variable-bound
  function value in tail position. If T13's bulk-dogfood
  surfaces deep recursive sites that stack-grow because of
  C1's deferral, that's the substrate finding that earns C2.
- **Extern-conv FnType surface form (§13's hardcoded ccTail).**
  T12's parseType FnType arm defaults to ccTail; future tier
  may extend the surface to take an explicit conv when a
  source site needs SystemV-conv FnType values.
- The pre-existing data-decl-without-malloc-extern crash.
  Latent across seven tiers (T10a, T10b1, T10b2a, T10b2b,
  T11, T12). Disposition unchanged.
- Per-Term-position diagnostics. Same status.
- The future-tier breadcrumbs at lines 3015-3019 (typeToEmitTag)
  and 3030-3043 (cwAnyTy). T12 acts on them — the comments
  evolve to describe the now-live FnType branch and document
  the next-tier extension shape (e.g. polymorphism's type-
  parameter rendering).
