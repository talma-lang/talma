# T16E param-drop pre-flight finding — "rides C" REFUTED for borrowed/aliased params

**Status: pre-flight, before scoping the PROPOSAL.** Per the prompt's
instruction ("do not scope until you have probed these against fired
instruments; the clean-rider framing is a hypothesis to verify"), I built a
throwaway param-drop riding C's `placeDeadDrop` and probed it. It **refutes the
clean-rider hypothesis**, with a fired mechanism. Surfacing before scoping.

## What I built (the throwaway)

`placeDeadDropParams`: in `crwDefns`, after rewriting the body, fold C's
`placeDeadDrop` over each tracked (DataType/FnType) param — drop the param on
branches where it is totally absent and value-emittable, exactly as C drops
let-bindings. Preserved at `probe/THROWAWAY_paramdrop_ridesC.talma`. It passed
`check.py`.

## What broke (fired, not reasoned)

The two-build self-host **fails at step (7)**: the child compiler T16E.B, built
from T16E.A's emit, **cannot compile its own source** —
`tier11: 951:1: callee expression is not a function type` (line 951 is
`applyI64Fn`, an FnType-param defn whose body `(f x)` is an indirect call).

- The emit **diverges**: clif_A (parent emits) 545845 bytes ≠ clif_B (child
  emits) 548568 bytes — not a fixed point.
- 25 functions diverge, all in the elab/tc family (`tcExpr`, `tcCall`,
  `tcCallArgs`, `tcCallIndirect`, `elabCall`, `elabExpr`, …).
- The smoking gun: `tcExpr`/`tcCall`/`tcCallArgs` in B emit a **`talmaDropType`**
  that A does not. Param-drop is dropping the `retTy : Type` param of the
  typechecker.

## The mechanism (precise, soundness — not instability)

`retTy` originates at line 4417 as `(fnSigRet sig)` — a **borrow** read from the
long-lived FnSig table entry (the sig still owns it). It is threaded read-only
through the *entire recursive* typecheck of a function body (`tcExpr` →
`tcExpr` at 4466/4467/4469/4478/4479/4574/4586…), all non-tail, so arg-inc incs
it at each recursive pass. But `tcExpr`'s `TLitInt` arm returns `(tLong)` —
`retTy` is **absent** there — so `placeDeadDrop` drops it.

The imbalance: `retTy` is **one physical Type object aliased across the whole
recursion AND owned by the FnSig table**, whose lifecycle never participates in
the per-call inc/drop. The cumulative param-drops on absent arms drive the
shared Type's refcount to 0 → freed → re-read as garbage when typechecking
`applyI64Fn`'s indirect call → "not a function type". A genuine UAF on a
shared/borrowed value, data-dependent (B compiles small programs and even the
FnType-param shape fine; it only breaks at the scale of the full compiler,
where the shared `retTy` is decremented enough times to hit zero while live).

## Why C is sound for let-bindings but NOT for params (the real distinction)

- A **let-binding's value is born owned in this frame** (a fresh ctor, or an
  owned-return TCall). Dropping it on a dead branch is the sole owner releasing
  it. C is sound.
- A **borrowed param is owned by the caller** (and, for `(fnSigRet sig)`, by a
  long-lived table). arg-inc incs *non-tail-passed* args, which balances a
  callee that *owns and drops*. But a param like `retTy` is **borrowed and
  aliased**: the caller keeps using it, the table owns it, and the same object
  is shared across N recursive frames. Dropping it on a textually-absent arm is
  NOT "the sole owner releasing" — it decrements a reference others still hold.
  The total-absence predicate (`usedBelow`) guarantees no *use on this arm*, but
  for a param it does NOT guarantee *sole ownership* — that is the gap.

This is the same class as `feedback-verify-inc-before-drop`: arg-inc made
callees own *non-tail-transferred* args, but it did **not** make every param
owned — a borrowed param the caller reuses is inc'd at the pass (balanced by the
caller-side scope-end drop, scheme a), and the callee dropping it too is a
second consumer of a single reference.

## What this means for scoping (the recommendation)

The prompt's strong hypothesis ("param-drop is C's dead-path placement applied
to params, a near-rider") is **refuted by substrate**. Param-drop needs an
**ownership precondition C does not check**: a param may be dropped by the
callee only if the callee *owns* it — i.e. the param is not a borrow the caller
still holds. Candidate framings to settle (all need verification, none assumed):

1. **Owned-param-only drop.** Drop only params that are provably owned by the
   callee — but "owned vs borrowed param" is not currently tracked anywhere
   (arg-inc incs at the *call site* based on the *arg* producer, not the
   *callee param's* borrow status). Determining it needs either a callee-side
   borrow annotation or whole-program escape analysis — which is
   **borrow-inference**, explicitly OUT OF SCOPE for this tier (the named
   owned-args-tradeoff resolution tier).
2. **Move-only param-drop.** Drop a param only where it is *moved into* this
   frame as the sole owner — but a non-tail arg-pass already inc'd it for the
   callee, and the caller's scope-end drop balances that; the callee dropping
   it would need the inc to be a *transfer* (caller does NOT drop), which is the
   opposite of scheme (a)'s borrow-share. This collides with arg-inc's chosen
   scheme.
3. **The honest reading:** with scheme (a) (owned-args = caller incs and the
   *caller* drops), the callee does NOT own its params — it borrows them, and
   the caller's arg-inc+scope-end-drop is the complete accounting. **Param-drop
   as "callee drops its param" may be the wrong frame under scheme (a)** — the
   reference the callee would drop was already balanced caller-side. Param-drop
   would earn its place only for params that are *moved* (tail-transfer — but
   those must NOT be dropped, they go to the tail-callee) or genuinely owned via
   a future borrow-inference pass.

## Bisect evidence (decisive, narrows the finding)

Restricting `placeDeadDropParams` to **FnType params only** (skip DataType
params) → **self-host returns (gate 8 green)**. So the breakage is *exactly*
the DataType-param class (`Term`/`Type`/`Surface` — the borrowed-aliased
typechecker/elaborator params), not FnType.

But FnType-param-drop is **vacuous on this compiler**: the only FnType param
anywhere is `applyI64Fn`'s `f` (line 951), whose body `(f x)` is a tail-call →
`placeDeadDrop` correctly does not drop a tail-transferred param. So
FnType-param-drop fires on **nothing** in the self-compile (talmaDropClosure
count unchanged 3→3). The params param-drop *would* reclaim are all DataType,
and those are precisely the ones that break.

So the two sound subsets are:
- **FnType params**: safe, but empty/vacuous here (only tail-transferred ones
  exist) — nothing to reclaim.
- **DataType params**: the real reclamation target, but **unsound under C's
  placement** — they are borrowed-and-aliased (the typechecker/elaborator thread
  read-only Term/Type/Surface values shared across recursion and owned by
  long-lived tables); dropping them on a textually-absent arm frees a still-held
  reference → UAF → broken self-compile.

## My recommendation to the auditor

This is a genuine dependency finding of the same shape as the three that
reshaped this arc, and the bisect makes it sharp: **param-drop, as "the callee
drops its dead heap param via C's dead-path placement," has no sound, non-empty
target under scheme (a).** The droppable-and-safe subset (FnType) is empty; the
non-empty subset (DataType) is unsound without an ownership signal C does not
have.

The root reason is scheme (a) itself: with owned-args = *caller* incs and
*caller* drops at scope-end, **the callee borrows its params; the accounting is
already complete caller-side.** A callee dropping a borrowed param is a second
consumer of a single reference. Param-drop only becomes sound for params the
callee genuinely *owns and the caller does not* — which requires distinguishing
owned from borrowed params, i.e. **borrow-inference** (explicitly out of scope,
the named owned-args-tradeoff resolution tier).

Two coherent ways forward, both the user's/auditor's call:
1. **Param-drop rides borrow-inference** (it moves behind that tier, exactly as
   it once moved behind arg-inc). The RC-completion-for-params milestone is then
   the borrow-inference tier, not this one. This is the option-preservation-clean
   reading: scheme (a) made the caller-side accounting complete, so the param
   binding-site is *already balanced* for borrowed params; the only unreclaimed
   case is the borrow-leak (+1), whose resolution IS borrow-inference. Param-drop
   and borrow-leak-elimination may be the same tier.
2. **Reframe this tier** to whatever provably-owned param subset is non-empty
   and safe without borrow-inference — pending substrate showing such a subset
   exists. The bisect suggests it may not (FnType is empty; DataType needs the
   ownership signal).

I have NOT scoped a PROPOSAL — per the prompt ("do not scope until you have
probed; the clean-rider framing is a hypothesis to verify, and if substrate
shows it needs more than riding C, that is a finding to surface"). Surfacing
this first. Probes preserved in `probe/`; the throwaway at
`probe/THROWAWAY_paramdrop_ridesC.talma`.
