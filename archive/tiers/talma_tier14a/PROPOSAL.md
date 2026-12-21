# T14a proposal: L1 self-name binder for recursive lambdas

T14a is the fifth tier of the closures arc, scoped per the
arc-shape PROPOSAL (`../talma_tier11/ARC-PROPOSAL.md`), the
T14 PROPOSAL substrate finding (`../talma_tier14/PROPOSAL.md`)
and the audit-resolved sub-tier expansion (2026-05-21):
T11 = indirect-call refinement (frozen); T12 = lambda-as-
introducer no-capture (frozen); T13 = closure capture
(frozen); **T14a = L1 self-name binder**; T14b = letrec /
mutual recursion; T14c = C2 TCO through variable callees;
T14d = M-A bulk migration of the elab\* family (closes the
arc).

T14a's one feature: extend the lambda surface so a recursive
lambda can reference itself. Surface form:
`(fn-rec name (params) ret-type body)` — the `name` binds in
the lambda's body and resolves at runtime to the lambda's
own closure pointer. Existing `(fn ...)` form unchanged
(simple-lambda case).

> **Audit resolutions (2026-05-23).** All six audit asks
> resolved. Cleared for code staging. Substrate confirmed
> against T13.A: elabLambda (line 2109) builds bodySc as
> `(scopeFromParamsGo params 0 (listLen params) sc)` — the
> fn-rec extension threads cleanly through this path; T13's
> substrate carries L1 with the §2.2 extensions.
>
> 1. **(§3) T-1 confirmed.** Extend TLambda in place with
>    selfNp/selfNl; sentinel-0 for non-recursive. Substrate-
>    symmetric with T13's option-via-empty-list captures.
> 2. **(§4.2) R-a confirmed.** Self-name binds in eenv to
>    closureVid; emitTVarValue unchanged. No new ctx field;
>    no new emit machinery.
> 3. **(§4.4) TC-a confirmed.** DefnEntry carries selfNp/selfNl
>    alongside captures; typeCheckGo seeds tEnv with both
>    before iterating the lifted body.
> 4. **(§7) Bridge confirmed.** Third bridge in the closures
>    arc; bootstrap rewrites only the dogfood site.
> 5. **(§8) D-y confirmed**, with one substrate refinement
>    surfaced by the audit: D-y's body as drafted (limit=5)
>    yields 0+1+2+3+4+5=15, byte-coincident with D-x's
>    5+4+3+2+1=15. The freeze observable doesn't distinguish
>    "capture works" from "capture broken but recursion
>    converges to the same answer." **Pick a limit that
>    produces a result distinct from the un-captured sum**
>    (e.g. limit=7 → 0+1+...+7=28). Trivial change; substrate-
>    clean.
> 6. **Single tier confirmed.** ~100-110 LOC; one feature; no
>    precondition forces a split.
>
> **Calibration for implementation.** The closures arc
> through T11/T12/T13 has consistently surfaced emit-side
> substrate detail audit-time framing didn't fully anticipate.
> T14a's mechanics are bounded (reuses eenv,
> capturesTable-fallback, emitFunction's `__closure`
> synthesis) so the pattern may not surface — but per
> [[feedback-strict-audit-is-the-point]] expect mid-flight
> findings; surface them rather than retreat per
> [[feedback-bug-vs-limitation]] and [[feedback-decisions-
> against-current-state]].
>
> **Optional substrate-symmetry comment.** T14a's typeCheck
> path seeds tEnv with self-name → ownFnType. Top-level
> `(defn ...)` already has analogous self-naming via
> tcCall's fnFind name lookup. The two paths exist for
> structural reasons (top-level lives in fns; lambda lives
> in tEnv via captures-and-self seeding). If the substrate
> naturally invites it during implementation, a brief comment
> in typeCheckGo or tcCall noting the symmetry helps future-
> tier readers (T14b, T14d) understand why both paths exist.
> Optional; not gating.

> **Audit resolution (carried from T14 PROPOSAL).** Surface
> choice L1.a (`fn-rec`) over L1.b (overload `fn`) and L1.c
> (implicit `__self`):
>
> - L1.a uses a distinct keyword. Simple-lambda case
>   unchanged. Surface symmetry with `defn`'s declared-name +
>   params + ret + body shape.
> - L1.b conflates two surface shapes under one keyword
>   (parser lookahead on whether item-1 is an SIdent or
>   SList). Reading `(fn x ...)` becomes ambiguous between
>   "lambda with single named binder x" and "two-arg lambda
>   pattern" depending on later items.
> - L1.c (implicit `__self`) introduces a magic name. Every
>   lambda body sees `__self`, recursive or not. Per
>   [[feedback-option-preservation]] this hard-couples the
>   surface to one closure-self semantic; future tiers wanting
>   different self-reference semantics (e.g. mutual recursion
>   under T14b's letrec) face cleanup.
>
> L1.a is option-preserving and substrate-symmetric.

> **Decisions against current state.** T14a is decided
> against T13.A's source. T13's audit-resolved decisions
> (B4 typeCheck-with-captures, R1 uniform closure-record
> representation, C-f parallel walker, C1 capture-by-value,
> M1 leak-alongside, P2 emit-time `__closure` synthesis) stay
> substrate. T14a doesn't revisit them. The mechanics
> extending into T14a are: elabLambda's bodySc construction,
> tcExpr's TLambda arm, and emitFunction's closure-pointer
> self-reference path. Per [[feedback-decisions-against-
> current-state]] this is a new decision for T14a's conditions
> (recursive lambdas at the surface), not a revision of T13's
> decisions (no recursive lambdas at the surface).

> **Bug vs limitation.** T13's elabLambda at line 2117 builds
> `bodySc = (scopeFromParamsGo params 0 (listLen params) sc)`
> — the lambda's params extend the enclosing scope, but no
> self-name is added. T13 named L1 deferred and didn't
> surface a need (the D2 dogfood was non-recursive). T14a's
> surface introduction adds the self-name to bodySc; it is
> not a fix for a T13 defect. Per [[feedback-bug-vs-
> limitation]] frame as stage-of-development feature gap T13
> named openly.

## 1. Goal restated

After T14a:

- Surface accepts `(fn-rec name (params) ret-type body)`
  where `name` is an SIdent that binds in `body`. The form
  is otherwise structurally identical to `(fn ...)` — same
  param-list shape, same return-type slot, same body
  position.
- elabLambda dispatches on the head keyword (`fn` or
  `fn-rec`); on `fn-rec`, the bodySc construction adds the
  self-name to the scope alongside the lambda's params (and
  the enclosing scope per T13).
- The TLambda variant carries the self-name (an extra
  optional (np, nl) pair, or 0/0 sentinel for non-recursive
  lambdas). One field-extension change; synthesizer
  regenerates accessors.
- captureRewriteDefns walks `body` with the self-name in its
  tEnv, populated with the lambda's own FnType. Free-variable
  references to `name` resolve at capture-analysis time as
  bindings of the lambda's FnType, NOT as captures (the
  self-name is not external to the lambda; it's the lambda's
  own value). The captures field is unchanged for the
  self-name case.
- typeCheckGo, on entering the lifted defn, seeds the
  body's tEnv with the self-name → lambda's FnType (in
  addition to existing captures + params). The lifted body
  type-checks naturally: `name`'s use sites resolve to its
  FnType.
- emitFunction, when the lifted defn carries a self-name,
  binds the self-name in the body-emit eenv to the
  `__closure` parameter's vid. emitTVarValue's existing
  TVar dispatch handles `name` reads: the self-name is in
  emit's eenv (not captures table), so the regular eenv
  lookup returns the closure-pointer vid.
- One in-source recursive-lambda site exercises the path
  end-to-end at freeze (per §8 D dogfood).

T14a does NOT introduce:
- Mutual recursion. T14b lands letrec.
- TCO through variable callees. T14c lands C2.
- Bulk migration of recursive helpers. T14d closes the arc.
- New emit machinery — the closure pointer is already
  allocated as block0's `__closure` parameter under T13's
  P2 synthesis. T14a wires the self-name in the body's eenv
  to the existing vid; no new allocation, no new dispatch.

## 2. Substrate audit (against T13.A)

### 2.1 What T13.A provides

T13 landed substantial machinery T14a reuses directly:

- **TLambda variant** (line 524) carries (np, nl, line, col,
  params, ret, body, captures). T14a adds a `selfNp/selfNl`
  pair (or extends the existing variant — see §3 for shape
  choice).
- **kwFn keyword** (line 354) for `(fn ...)`. T14a adds
  `kwFnRec` as a parallel keyword.
- **elabLambda** (line 2109) is the elab arm. T14a extends
  it to handle `kwFnRec` — either by branching inside
  elabLambda or by adding a sibling `elabLambdaRec`. See §4.
- **elabFormGo** (line 2031) dispatches keywords to elab
  arms. T14a adds one branch for `kwFnRec`.
- **captureRewriteDefns / crwTerm** (line 2870, 2901) walks
  body Term trees building tEnv. The TLambda arm in crwTerm
  recursively walks the lambda's body in the
  `params + sc + tEnv` frame, computes captures, returns the
  rewritten TLambda. T14a's self-name extension threads the
  self-binding into this walk.
- **liftLambdas** (line 3161) handles Phase 1 (collect
  TLambdas, register lifted FnEntry + DefnEntry) and Phase 2
  (takesClosure propagation). The lifted DefnEntry carries
  captures; T14a extends it to also carry the self-name.
- **typeCheckGo** (line 3392) seeds tEnv with captures
  before tcExpr runs on the lifted body. T14a extends to
  also seed the self-name.
- **tcExpr's TLambda arm** (line 3533) returns the lambda's
  FnType from params + ret + ccTail. T14a doesn't change
  this — the lambda's own FnType is what `name` resolves to
  inside the body, computed identically.
- **emitFunction** synthesizes `__closure` as block0's first
  parameter when DefnEntry has takesClosure=1. The
  closure-pointer vid is recorded in `ctx`'s closureVid
  slot. T14a binds the self-name in the body-emit eenv to
  this vid before emitting the body.
- **emitTVarValue** (line 4673) dispatches TVar reads:
  capturesTable lookup first, eenv lookup fallback. T14a's
  self-name lives in eenv (not captures); the existing
  fallback path handles it without modification.

### 2.2 What T14a needs to add

- **TLambda variant extension.** A `selfNp/selfNl` pair (or
  a single optional `selfBinder` field carrying both, or a
  parallel TLambdaRec variant — see §3).
- **`kwFnRec` keyword bytes** (line ~355).
- **elabFormGo branch** for `kwFnRec` dispatching to
  elabLambdaRec (or a unified elabLambda extended).
- **elabLambda extension or sibling elabLambdaRec.** Parses
  `(fn-rec name (params) ret-type body)`. Validates `name`
  is an SIdent. Builds bodySc with the self-name added
  alongside params + sc.
- **TLambda accessors for the self-name.** Synthesizer-
  regenerated.
- **DefnEntry self-name field** (or extension via captures-
  with-self-marker — see §4 for shape).
- **liftLambdas extension.** Lifted DefnEntry carries the
  self-name from the source TLambda.
- **typeCheckGo extension.** Seed tEnv with self-name →
  own FnType before iterating the body.
- **emitFunction extension.** Bind self-name in body-emit
  eenv to closureVid before emitting body.
- **captureRewriteDefns extension.** crwTerm's TLambda arm
  threads the self-binding into the body walk's tEnv. The
  self-name is in tEnv (so a self-call's TVar resolves) but
  is NOT a capture (it's the lambda's own value, available
  through __closure at emit, not stored in the closure
  record's slots).
- **One dogfood site** exercising recursive-lambda
  self-call.
- **Bridge directory** for T14a (third bridge in the
  closures arc; T13 was the second).

## 3. Surface and Term shape

The audit calls between three Term-shape options:

### (T-1) Extend TLambda variant in place

Add `selfNp/selfNl` fields to TLambda:

```
(TLambda (np i64) (nl i64) (line i64) (col i64)
          (params i64) (ret Type) (body Term)
          (captures i64)
          (selfNp i64) (selfNl i64))      ; T14a
```

Non-recursive lambdas have selfNp=0, selfNl=0 (the 0/0
sentinel — slices can't have ptr=0 because every other
slice is allocated). All TLambda emit / typeCheck / capture-
analysis call sites stay structurally similar; the
selfNp/selfNl pair is simply 0 most of the time.

**Pro.** One Term variant; minimum machinery growth. The
emit / type-check arms test selfNp ≠ 0 to know whether to
seed self-binding.

**Con.** Sentinel-0 dispatch couples non-recursive and
recursive cases at every consumption site. Each consumer
arm tests the sentinel.

### (T-2) Parallel TLambdaRec variant

Add a new Term variant TLambdaRec carrying the same fields
as TLambda plus selfNp/selfNl. emitValue, tcExpr,
collectRefs, capturesTable's TLambda arm all fork:
TLambda → existing path; TLambdaRec → new path.

**Pro.** Cleanly separates the cases. Existing TLambda
consumers stay unchanged.

**Con.** Doubles the TLambda surface in every consumer
(tcExpr, emitValue, crwTerm, collectRefs, liftLambdas).
Most arms would dispatch identically modulo the self-name
binding — duplicating ~6 arms.

### (T-3) Encode self-name as a captures-list entry

Add the self-name to the captures field with a special
sentinel type (or as a marker entry consumed at typeCheck /
emit). The lifted defn's body sees `name` as a captures-
table entry; emit dispatches the self-name as a closure-slot
load — but the closure pointer IS the value, not stored in
a slot.

**Reject T-3.** The self-name is structurally different
from a capture (it's the lambda's own pointer, not a
captured external value). Encoding it in captures forces
either a slot read returning a pointer to the closure
itself (a redundant indirection) or a special-case
dispatch in capturesTableSlot for the self-marker.
Sentinels in lists are precisely the shape T-1's sentinel-0
already pays for, with worse locality (the captures list is
now polymorphic in entry semantics).

### Recommendation: T-1

Per [[feedback-edit-discipline]] and [[feedback-loc-as-soft-
bound]]: T-1 grows TLambda by two i64 fields. The
sentinel-0 dispatch is a small cost; T-2 forces ~6 arms of
parallel structure for what is structurally one variant
with an optional self-binding. T13's captures field is
already optional (empty list = no captures); selfNp/selfNl
follow the same option-via-sentinel pattern.

The audit calls — T-1 over T-2 unless the implementer's
substrate audit surfaces that the parallel variant cost is
lower than expected.

## 4. The self-name resolution path

The audit-time recommendation in the relay prompt (`b` —
self-name resolves directly to `__closure` without a slot)
needs verification against T13.A's emit substrate.

### 4.1 Current dispatch (T13.A)

`emitTVarValue` at line 4673:

```
(defn emitTVarValue ((cw i64) (env i64) (ctx i64) (np i64) (nl i64)) i64
  (let captures (ecCapturesTable ctx)
    (let slot (capturesTableSlot captures np nl 0 (listLen captures))
      (if (icmpGe slot 0)
          ; Captured name → closure-slot load.
          (let closureVid (ecClosureVid ctx)
            (cwiLoadOff cw (addrOf clLoadI64Sp) closureVid
                         (imul (iadd slot 1) 8)))
          ; Regular eenv binding.
          (tuple cw (eenvLookup env np nl))))))
```

The dispatch reads: capturesTable lookup → if found, slot
load; else fall back to eenv lookup.

### 4.2 The audit-time choice

Two viable shapes for self-name resolution at emit:

- **(R-a) Self-name in eenv, bound to closureVid.** Before
  emitting the body, emitFunction binds the self-name in
  eenv: `eenvExtend env selfNp selfNl closureVid`. The
  body's TVar reads to `name` fall through capturesTable
  lookup (not in captures), reach eenv lookup, find
  closureVid. emit_TVarValue is unchanged.
- **(R-b) Self-name dispatched specially in
  emitTVarValue.** Add a self-name check before the captures
  lookup: if `(np, nl)` matches the ctx's selfName field,
  return `closureVid` directly. emit_TVarValue gains one
  branch.

**Recommendation: R-a.** The self-name is a binding of the
closure-pointer vid; eenv is precisely the binding-vid
mechanism. R-b adds a special-case dispatch that R-a's
eenv reuse avoids. R-a also doesn't require an additional
ctx field — the self-name binding is in eenv where every
other binding lives.

The relay prompt's audit-time recommendation (b — the
closure pointer IS the self-value; no extra slot) maps to
R-a in the substrate: the closure pointer is in eenv via
the self-name; emit's TVar dispatch reaches it through the
existing eenv path. R-a delivers the audit-time intent
(no extra slot, the self-value is `__closure`) using
existing infrastructure.

### 4.3 The captures interaction

The self-name must NOT appear in the captures list. captures
populates from free-variable analysis in captureRewriteDefns;
crwTerm's TLambda arm walks the body's free variables. The
self-name IS a free variable from the body's perspective
(the body references `name`; `name` isn't a param). If the
walker treats it as a free variable, captures gains a self-
entry — wrong.

**Resolution.** crwTerm's TLambda arm threads the
self-binding into the body-walk's tEnv: the body-walk sees
`name → own FnType` as if it were a binding of the lambda's
own type, not a free variable. This is symmetric to how
crwTerm's TLambda arm already extends tEnv with the
lambda's params before walking the body — params aren't
captures because they're bound; the self-name isn't a
capture because it's bound (to the closure pointer at
runtime).

The implementation: crwTerm's TLambda arm, when the source
TLambda has selfNp ≠ 0, extends tEnv with `(selfNp, selfNl,
ownFnType)` before recursively walking body. The lambda's
own FnType is computed from its params and ret — same shape
as tcExpr's TLambda arm (line 3533).

### 4.4 The typeCheck path

typeCheckGo seeds tEnv with captures before iterating the
body. T14a extends to also seed the self-name → own FnType.

But self-name is not in captures. Two shapes:

- **(TC-a) DefnEntry carries selfNp/selfNl** alongside
  captures. typeCheckGo reads both, seeds tEnv with both.
- **(TC-b) Add self-name to captures** with a marker.
  Conflicts with §4.3 — captures is for closure-record
  slots; self-name doesn't get a slot.

**Recommendation: TC-a.** DefnEntry extension parallel to
captures field. The lifted DefnEntry's selfNp/selfNl come
from the source TLambda's selfNp/selfNl via liftLambdas.

## 5. Capture analysis interaction

Per §4.3, the self-name in the body is bound (via tEnv
seeding in crwTerm), not free. So:

- The lambda body reads `name` → resolves in tEnv to
  ownFnType. Not a capture; not added to captures field.
- The lambda body reads other names → existing crwTerm
  free-variable logic determines whether they're params,
  enclosing-scope captures, or top-level.
- A nested lambda inside body that captures `name` →
  the inner lambda's captures field includes (selfNp,
  selfNl, ownFnType). At runtime the inner lambda's
  closure record stores the outer lambda's closure-pointer
  vid in a slot.

The third case is structurally fine. The outer lambda's
self-binding is in eenv at the outer body's emit time; an
inner lambda's emit_LambdaValue retrieves outer's closure-
pointer vid via the regular eenv lookup; emitClosurePtr
stores it in the inner closure's capture slot. No special
machinery — the existing capture-by-value path handles it.

**One detail to verify during implementation.** crwTerm's
TLambda arm currently builds the captures list by walking
the body's free variables against the current tEnv. With
T14a, the self-name addition to tEnv happens at the
TLambda being processed; an inner TLambda's free-variable
walk sees the outer self-binding in tEnv and (correctly)
treats it as a capture-source. No code change beyond
tEnv-seeding inside the TLambda arm.

## 6. Diff budget

Audit-time estimate by site:

- TLambda variant extension (selfNp + selfNl fields): ~2
  LOC source change + synthesizer-regenerated accessors.
- DefnEntry extension (selfNp + selfNl fields): ~2 LOC.
- kwFnRec keyword + elabFormGo branch + elabLambdaRec /
  elabLambda extension: ~25 LOC.
- crwTerm TLambda arm extension (self-binding tEnv-seed):
  ~10 LOC.
- liftLambdas selfNp/selfNl propagation from source TLambda
  to lifted DefnEntry: ~5 LOC.
- typeCheckGo selfNp/selfNl seeding into lifted body's
  tEnv: ~10 LOC.
- emitFunction self-name eenv binding before body emit:
  ~5 LOC.
- Dogfood site (one in-source recursive lambda): ~10-20
  LOC.
- Comment blocks and rationale: ~30 LOC.

**Total estimate: ~100-110 LOC** of net source change. Well
under the soft cap (DESIGN.md §2 invariant 1: ~500 LOC).
Per [[feedback-loc-as-soft-bound]] this is signal not gate.

## 7. Bridge required (audit-resolved: yes)

T14a introduces a new surface form `(fn-rec ...)` that
T13.A's parser doesn't recognize — `kwFnRec` doesn't exist
in T13.A's keyword list. Without a bridge, T13.A's
elabFormGo would route `(fn-rec ...)` as a function call
to a name `fn-rec`, fail at fnFind, and `errUnknownFn`.

Bridge shape (third bridge in the closures arc):

- `talma_tier14a/bootstrap/src/compiler.talma` is structurally
  the T14a source with the recursive-lambda dogfood site
  rewritten back to a top-level `(defn ...)` plus by-name
  recursive call (T13's no-fn-rec shape). T13.A elaborates
  this cleanly.
- The resulting T14a-bootstrap binary is a T14a compiler
  that handles `fn-rec`; it then compiles the T14a source
  with the dogfood's `(fn-rec ...)` form.

Build chain (parallel to T13's):

1. T13.A binary compiles `bootstrap/src/compiler.talma` →
   T14a-bootstrap binary.
2. T14a-bootstrap binary compiles `src/compiler.talma`
   (with the dogfood's `(fn-rec ...)`) → T14a.A binary.
3. T14a.A binary self-emits `src/compiler.talma` byte-
   identically to step 2's output (strong fixed-point).
4. `tools/freeze-gate.sh 14a` runs the verification.

**Bridge surface narrowness.** The bridge rewrites only
the recursive-lambda dogfood site, since `fn-rec` is the
only new surface form. If the dogfood site is the sole
`fn-rec` user in T14a.A's source, the bridge has one
deviation point.

## 8. Dogfood site

Per the relay prompt: structural existence proof, not bulk.
One in-source recursive-lambda site is enough; T14d earns
the bulk dogfood (after letrec lands at T14b).

### 8.1 Candidate sites

T13.A's source has many recursive top-level `(defn ...)`
forms. Most aren't naturally lambdas — they're top-level
helpers. T14a's dogfood needs a site where the recursive
helper is genuinely value-positioned (passed as a closure,
let-bound for use, etc.) — not a top-level defn rewritten
into a let-bound lambda for the sake of the dogfood.

Two candidate shapes:

**(D-x) Recursive lambda passed to applyI64Fn.** Synthetic
structural-existence-proof site at main, parallel to T12's
D1 and T13's D2:

```
(applyI64Fn (fn-rec sumDown ((n i64)) i64
              (if (icmpLe n 0)
                  0
                  (iadd n (sumDown (isub n 1)))))
            5)
```

The lambda `sumDown` references itself recursively; the
recursive call goes through C1 (TCallIndirect with TVar
callee) per T12; the closure record carries no captures
(the only "captured" name is `sumDown` itself, which is
bound to the closure pointer at emit time, not stored in
a slot). Result: 5 + 4 + 3 + 2 + 1 = 15.

**Pro.** Self-contained; one site; structural existence
proof.

**Con.** Synthetic. Doesn't exercise capture + self-name
together — the body has no enclosing-scope captures. The
audit's call on whether T14a's freeze should also exercise
the self-name + captures interaction (per §5, structurally
fine; verify in code).

**(D-y) Recursive lambda capturing one let-bound value.**
Extends D-x with a captured constant:

```
(let limit 7
  (applyI64Fn (fn-rec sumDown ((n i64)) i64
                (if (icmpEq n limit)
                    n
                    (iadd n (sumDown (iadd n 1)))))
              0))
```

The lambda captures `limit` (capture slot 1) AND references
itself (`sumDown` resolves to closure pointer via eenv).
End-to-end coverage: capture slot read + self-call via
TCallIndirect against eenv-bound closure pointer.

**Limit choice.** `limit=7` → 0+1+...+7 = 28. The audit
flagged that a `limit=5` value produces 0+1+...+5 = 15,
byte-coincident with D-x's 5+4+3+2+1 = 15 — the freeze
observable wouldn't distinguish "capture works" from
"capture broken but recursion converges to coincidental
answer." `limit=7` (or any value ≠ the un-captured sum's
result for the same upper bound) gives the freeze observable
discriminating power between the two failure modes.

**Pro.** Exercises both T13 capture machinery and T14a's
self-name binding in one site. Verifies §5's claim
empirically (the self-binding and the captured-value
binding don't interfere at emit).

**Con.** Slightly larger. Replaces T13's D2 dogfood at the
same call site (main's `(applyI64Fn (fn ...) toks)`),
which means T14a's source carries D-y instead of D2 — a
substrate change to the dogfood location, not addition.

### 8.2 Recommendation: D-y

D-y replaces T13's D2 dogfood inheritance at main. T14a's
D2 inheritance from T13 is a static structural artifact;
D-y is the natural T14a evolution of the same site
(adding self-recursion to the existing capturing lambda).

Per [[feedback-decisions-against-current-state]] this is
a new decision for new conditions: T13.A's source has
D2 because T13 didn't have `fn-rec`; T14a's source has
D-y because `fn-rec` is now substrate. The D2 → D-y
transition is the dogfood evolving with the substrate, not
a reversal.

The audit calls — D-y or D-x is the open question. D-y
is the recommendation; D-x if the audit prefers a
self-contained site that doesn't disturb the existing D2
location.

Synthetic/structural per the closures arc precedent
(T12 D1 / T13 D2) — neither site is ergonomically motivated;
both are structural-existence-proof. Document in the freeze
README per established pattern.

## 9. Audit asks

Five decisions to settle before T14a implementation begins:

1. **(§3) Term shape: T-1 vs T-2 vs T-3.** Recommendation:
   T-1 (extend TLambda in place with selfNp/selfNl). T-3
   rejected per §3; T-2 audit-callable if the parallel-
   variant cost is lower than expected.

2. **(§4.2) Self-name resolution: R-a vs R-b.**
   Recommendation: R-a (eenv binding to closureVid; no
   emit_TVarValue change). R-b adds a special-case dispatch
   the existing eenv path makes redundant.

3. **(§4.4) typeCheck self-name path: TC-a.** Recommendation:
   DefnEntry carries selfNp/selfNl alongside captures.
   typeCheckGo seeds tEnv with both.

4. **(§7) Bridge confirmed.** Third bridge in the closures
   arc.

5. **(§8) Dogfood: D-y vs D-x.** Recommendation: D-y
   (recursive lambda capturing let-bound `limit`, replacing
   T13's D2 site). Exercises self-name + capture together.
   D-x if audit prefers a self-contained site that doesn't
   disturb the D2 location.

Plus the meta-question:

6. **Tier scope.** T14a is one feature (L1 self-name binder).
   Per [[feedback-tier-philosophy]] one feature per tier;
   ≤500 LOC. Diff budget §6 estimates ~100-110 LOC. No
   precondition forces a split.

   Recommendation: single tier. If implementation surfaces
   substrate the audit-time framing missed (e.g. a
   bookkeeping interaction between selfNp threading and
   nested-lambda captures that doesn't fit T-1's sentinel-0
   dispatch), revisit per the closures arc's mid-flight
   reframe pattern (T11/T12/T13 precedent).

## 10. Out of scope (deferred to T14b+)

Per [[feedback-option-preservation]] and ARC-PROPOSAL §9:

- **Mutual recursion through closures.** T14b lands letrec
  (or knot-tying / Y-combinator-equivalent). T14a's
  self-name is single-binding; mutual-binding earns its own
  tier.
- **TTailCallIndirect for variable-bound callees (C2).**
  T14c. T14a's recursive self-call goes through
  TCallIndirect (per C1) — stack-grows on deep recursion.
  Not a T14a correctness issue; T14d's bulk migration
  preconditions C2 to land first.
- **Bulk migration of recursive helpers.** T14d.
- **Recursive lambdas in mutually-recursive families.**
  Composes from T14a (self-name) + T14b (letrec); both
  preconditions for T14d.
- **Currying / partial application.** Per [[project-no-
  currying]] malformed today.
- **Polymorphic / extern-conv / nested-lambda-returning
  surface extensions.**
- **Allocation-strategy migration.** M1 stays.

## 11. Carry-forwards

After T14a freeze:

- **T14b: letrec / mutual-recursion shape.** Extends T14a's
  self-name binder to bind a sequence of recursive lambdas
  simultaneously. Substrate question: explicit `(letrec ...)`
  surface form vs back-patching captures vs Y-combinator.
- **T14c: C2.** TTailCallIndirect for ccTail variable-
  callees in tail position. Becomes load-bearing under
  T14d's bulk migration.
- **T14d: M-A bulk migration.** Closes the closures arc.
  Preconditions T14a + T14b + T14c.
- **takesClosure discriminator imprecision.** T13 carry-
  forward; T14a's self-name binder doesn't change the
  discriminator's behavior (the lifted defn is still
  TFnRef-reachable; takesClosure stays 1).
- **L1 surface for top-level defns.** T14a introduces
  `fn-rec` for lambda values. Top-level `(defn ...)` already
  has self-naming (the defn's own name is in scope inside
  its body via fnFind). No extension to top-level forms in
  T14a.
- **Pre-existing data-decl-without-malloc-extern crash.**
  Latent across ten tiers; disposition unchanged.
- **Per-Term-position diagnostics.** Same status. Recursive-
  lambda errors at lifted-body positions surface against
  the enclosing-defn's `(line, col)` per T13's behavior;
  T14a doesn't escalate.
