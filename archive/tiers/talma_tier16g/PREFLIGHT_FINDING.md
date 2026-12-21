# T16G param-drop pre-flight finding — escape-classification is NOT ownership

**Status: pre-flight, before scoping the PROPOSAL.** Per the prompt ("do not
scope until a probe confirms the ownership accounting holds; this is the exact
'rides C' hypothesis refuted before"), I built the throwaway and probed it with
fired instruments. It **refutes** the escape-only param-drop hypothesis, with a
mechanism that sharpens the arc's central lesson one turn further.

## What I built (the throwaway)

`paramDropEscaping`: in `crwDefns`, fold C's `placeDeadDrop` over each
**escape-classified** param (`paramEscapes(body) == 1`), **excluding**
borrow-classified params (the ones whose inc T16f elided — dropping those is the
known T16e double-free). The hypothesis the prompt named: escape-classified
params were inc'd by the caller, so the callee owns a +1 reference and may drop
it where dead-and-not-escaping. Recorded at
`probe/THROWAWAY_paramdrop_escape_only.talma.txt`. It passed `check.py`.

## What broke (fired, not reasoned)

Self-host **segfaults at step (7)** — exactly as T16e did, the **same 25
elab/tc functions** gaining a `talmaDrop*` (`checkNoDupParamGo`, `tcExpr`,
`elabCall`, …). Excluding borrow-classified params did **not** save it.

## The mechanism — escape-classification ≠ ownership (the precise refinement)

Take `checkNoDupParamGo ((seen i64) (nameE Surface) (i i64) (n i64))`:

```
(defn checkNoDupParamGo ((seen i64) (nameE Surface) (i i64) (n i64)) i64
  (if (icmpEq i n)
      0                                   ; base: nameE ABSENT → T16G drops it here
      (let p (listGet seen i)
        (if (sliceEq (sIdentPtr nameE) (sIdentLen nameE) (pNp p) (pNl p))
            (lexDie (sLine nameE) (sCol nameE) (addrOf errDupParam))
            (checkNoDupParamGo seen nameE (iadd i 1) n)))))   ; TAIL-recursion
```

- `nameE` is used via `(sIdentPtr nameE)`, `(sLine nameE)`, … — **accessor
  CALLS**. `paramEscapes` sees `nameE` as a call-arg → returns 1 (**escape-
  classified**). So the throwaway treats it as owned-and-droppable.
- But every pass of `nameE` is a **borrow that is never inc'd**: the recursive
  self-call is a **tail-call** (arg-inc never incs tail args), and the original
  caller `checkNoDupParam`'s body is *also* just that tail-call. **Verified: 0
  `talmaIncRc` anywhere on `nameE`** (parent T16f emit). `nameE` is a pure
  borrow threaded through tail-recursion; the caller (`elabParams`-side) owns it.
- On the base arm `nameE` is absent → `placeDeadDrop` drops it → **frees a value
  the caller still owns → UAF → broken self-compile.**

**The crux:** `paramEscapes == 1` ("appears in a non-getField position") is
**not** "the callee owns a reference." It conflates two very different things:
1. the param escapes by **transfer/retain/return** (caller gave up the ref, or
   inc'd to share) — *droppable when dead*, and
2. the param is passed to a **borrowing callee** (`sIdentPtr nameE`, `mkX b`) —
   *the accessor borrows it, no ownership moved, NOT droppable*.

`paramEscapes` was built (T16f) to answer "may the caller elide the inc?" — and
for that, conservative-escape (keep the inc) is the safe direction. But for
param-drop the question is the **opposite**: "did the callee receive ownership?"
— and there, escape-classification is conservative in the **wrong direction**:
it over-claims ownership (a borrowing-accessor pass looks like escape), and
dropping on that false-ownership is a UAF, not a leak.

## Why this is the same lesson, one turn deeper ([[feedback-verify-inc-before-drop]])

The arc's recurring trap: an "X enables Y" framing resting on an ownership claim
that reads fine in prose, false in the accounting. Here: "borrow-inference's
classification is the owned/borrowed distinction param-drop needs" — **prose-true,
accounting-false.** Borrow-inference classifies *the caller's elision decision*
(borrow → safe to skip inc), under conservative-to-**borrow**. param-drop needs
*the callee's ownership* (did a reference actually transfer in), which wants
conservative-to-**not-owned** — the opposite bias. The single `paramEscapes`
boolean cannot serve both: a param can be escape-classified (inc kept) and still
be a never-inc'd borrow (passed only to borrowing accessor-calls / tail-threaded).

The **actual** ownership signal param-drop needs is **at the call site, not the
param**: a callee owns a param reference iff the caller **inc'd it at the pass**
(a shared borrow, scheme a) **or passed a fresh owned value** (TCall producer).
That is per-call-site, per-arg information — and `nameE`'s case shows the answer
is "no inc, tail-move borrow" precisely where escape-classification says "escape."

## Bisect / confirmation

- The break is the **escape-classified-but-not-owned** params (Surface/Term/Type
  threaded read-only through tail-recursion and borrowing accessors), the same
  class as T16e. Excluding borrow-classified params removed nothing here, because
  these params are escape-classified, not borrow-classified.
- Minimal repro `probe/escape_not_owned.talma`: a `Box` param passed to a
  borrowing accessor call (`rd b`, escape-classified) and tail-threaded (never
  inc'd); the throwaway drops it on the dead base-case arm; the caller reads it
  after → UAF (T16f baseline of the same shape: clean exit 7).

## My recommendation to the auditor

param-drop is **still** unsound under the current substrate, for a reason
borrow-inference did not resolve: **there is no per-call-site ownership signal.**
`paramEscapes` answers the caller's elision question, not the callee's ownership
question. Three coherent ways forward, all the user's/auditor's call:

1. **param-drop rides a callee-ownership signal that does not yet exist.** The
   sound rule is "drop a param on a dead-not-escaping path iff the callee was
   given an owned reference *at every call site that reaches this body*" — i.e.
   the param is inc'd-on-pass (shared) or fresh-owned at **all** callers, and
   never a never-inc'd borrow. Computing that is a **call-site ownership
   summary** (which callers inc which args), a different analysis than
   `paramEscapes`. It may be the borrow-through-a-call **fixpoint** (the named
   next refinement) in a stronger form: the fixpoint that proves "callee borrows
   param p" is *exactly* the signal that says "do NOT drop p" — and its negation
   ("p is owned at all call sites") is the drop precondition. **param-drop may
   ride the fixpoint, not the single-pass borrow analysis.** This is the
   option-preservation-clean reading and rhymes with the whole arc: param-drop
   keeps riding the *next* ownership refinement, not the current one.

2. **Reframe param-drop to a provably-owned subset that needs no new analysis.**
   The only params provably owned with today's signal are those inc'd-on-pass at
   *all* call sites — but a tail-call pass never incs, so any param ever
   tail-threaded (most recursive helpers) is excluded. The bisect suggests this
   subset is near-empty in the compiler (the elab/tc/lexer helpers are all
   borrow-threaded). Likely reclaims almost nothing — verify before scoping.

3. **param-drop waits on the owned-args scheme question.** A deeper option: a
   param is owned by the callee under a *different* convention (callee-owns /
   move-on-pass), but that is a scheme change to arg-inc (scheme a→ owned-params),
   re-opening T16d. Out of scope here; named for completeness.

**Recommendation: (1).** The fixpoint that borrow-inference deferred is not just
a leak-reduction refinement — it is the **callee-ownership signal param-drop
requires.** "Callee borrows param p" (fixpoint-proven) ⟹ never drop p; "p owned
at all call sites" ⟹ droppable when dead. param-drop folds into / rides the
fixpoint tier, exactly as it once rode arg-inc and then borrow-inference. The
arc's shape holds: each ownership refinement reveals param-drop needs the *next*
one.

I have NOT scoped a PROPOSAL — surfacing this first, per the discipline. Probes
in `probe/`; the throwaway recorded at
`probe/THROWAWAY_paramdrop_escape_only.talma.txt`.
