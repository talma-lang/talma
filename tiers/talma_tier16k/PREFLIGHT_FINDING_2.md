# T16K site-1 deciding probe — all three sites are dec-side drop-suppression; the convention is NOT implicated

**Status: the deciding probe the auditor and `PREFLIGHT_FINDING.md` (Finding 5)
owed.** Question: is site 1 (interior nodes born rc=2 at construction) a *spurious
over-inc* (would require touching arg-inc → convention-adjacent) or a
*correct-inc-with-a-starved/suppressed-dec* (pure drop-completion, no convention
implication)? The auditor and I both leaned toward the latter. **Fired
instruments confirm it: correct inc, suppressed dec. All three leak sites are the
same kind of thing — a scope-end drop that exists in the scheme but is
tail-suppressed. None is a wrong inc. Borrow-default / arg-inc is not implicated.**

## The deciding measurement

`build` (the leaking tail-recursive accumulator form) vs `buildNT` (same
construction, but the recursive result `rest` bound so its scope-end drop is NOT
tail-suppressed):

| construction | interior-node rc (fresh build(3), inline non-perturbing read) | head-drop frees whole chain? |
|---|---|---|
| `build` (tail-recursive accumulator — the leak shape) | **2** | no — walker decs interior 2→1, stalls, leaks (frees=1 of 6) |
| `buildNT` (recursive result non-tail-bound) | **1** | **YES — frees=6 of 6, live_final=0** |

**The `cons` tail arg-inc is correct.** It pairs with `rest`'s scope-end drop:
the inc (1→2) accounts for the new parent node taking a reference to the tail; the
scope-end drop of the `rest` binding (2→1) releases the local binding's reference;
the interior ends at rc=1, held by exactly one real holder (its parent node). When
that parent is later freed, the walker's recursive dec (1→0) frees it and
cascades. **In the leak shape, that `rest` scope-end drop is tail-suppressed** (the
`cons` sits in the accumulator-passing tail call), so the inc survives unbalanced
and the interior is stuck at rc=2 — starving the walker. *The inc is right; the
dec is missing because it's in tail position.*

So **site 1 is Condition A (tail-position drop suppression) applied to the
construction's tail argument** — not an over-inc. Confirmed: build the list
non-tail (interiors rc=1) + a frame-end drop → the entire chain frees
(`build_nontail_drop`: 6 mallocs, 6 frees, live_final=0).

## The unified diagnosis (all three sites, one mechanism)

Every leak site is a `talmaIncRc` whose **matching scope-end drop is suppressed by
being in tail position** (`inTail==1`, crwTerm gates the drop off there because you
can't place a drop after a tail call / noreturn — the verifier-error constraint):

| site | the inc (correct) | the suppressed dec |
|---|---|---|
| 1 — construction | `cons` arg-inc of the stored tail | `rest`'s scope-end drop, suppressed when `cons` is in tail position |
| 2 — caller arg-pass | arg-inc passing the list to an escape-classified consumer | the caller-frame scope-end drop — present but **self-cancels via the same arg-inc** (Finding 1), i.e. the drop is emitted but nets to zero because it goes through the arg-inc path |
| 3 — callee scrutinee | `match` incs its scrutinee at entry | the scrutinee's scope-end drop, suppressed when the match body is in tail position |

Sites 1 and 3 are the *same bug* (a tail-suppressed scope-end drop) at two
syntactic locations; site 2 is the frame-end drop the prompt named, with Finding
1's twist (it must bypass arg-inc or it self-cancels). **All three are dec-side
incompleteness. The inc side (arg-inc, borrow-inference, the fixpoint) is correct
as built** — the borrow elision banked 785→124 incs, and the *surviving* incs are
all genuinely-needed ownership incs whose drops are tail-suppressed.

This is consistent with — and explains — the probe's flat control: a single node
in non-tail position with no escape-consumer hits none of the three suppressions,
so its one scope-end drop fires and it stays flat (24 bytes, 10M iters). A
fundamentally-leaky *convention* could not produce that; a *drop-placement* gap
that the flat control happens to avoid, can. **The convention reaches systems-
grade; the dec-placement is half-built.**

## What this means for scope (routed to the user/auditor — not mine to settle)

T16K is **drop-completion, three-headed**, all dec-side, no convention change:

1. **Frame-end drop that bypasses arg-inc** (site 2) — must use the injection
   path (`buildDropCall`/`wrapScopeEndDrop` shape), never a source-level call, per
   Finding 1. This is the prompt's named mechanism, corrected.
2. **Tail-suppressed scope-end drop completion** (sites 1 + 3) — place the
   scope-end drop where it's currently suppressed by tail position, i.e. *before*
   the tail call when the value is dead-not-transferred. This is the
   last-use / pre-tail-drop analysis (R-d-last-use), and it is the load-bearing
   one for the 1M-flat gate (sites 1+3 scale with structure size and recursion
   depth; site 2 is one drop per frame).

The hard invariant is unchanged and now sharper: **place the (currently-
suppressed) scope-end drop before a tail call iff the value is dead-not-
transferred there** — a value that is *itself the tail-call argument* (transfer)
must NOT be dropped (the callee owns it); a value dead-before-the-tail-call
(discard) SHOULD be. `tailEscapes` already distinguishes "reaches a tail leaf as
the result"; the new analysis needs "is this binding an argument of the tail call"
(transfer) vs "absent from the tail call" (dead → drop before it). That is the
discard-escape-vs-transfer distinction the prompt flagged, now located precisely:
it lives at the tail-call boundary, and `tailEscapes` + a tail-call-argument check
is the substrate to derive it from.

**Recommendation:** scope T16K as drop-completion with two mechanisms — (2)
inc-bypassing frame-end drop and (1+3) pre-tail-call drop for dead-not-transferred
values — and **explicitly confirm the convention is not touched** (the deciding
probe shows the inc side is correct). Likely a split (the closures /
borrow-inference→fixpoint precedent): the pre-tail-drop analysis (sites 1+3, the
substantial one) and the frame-end-drop (site 2) could land as separate
fired-verified tiers. The 1M-flat freeze gate is now *reachable* — `buildNT` +
frame-end drop already demonstrates a list freeing completely — but only if sites
1+3 are closed, which the prompt's site-2-only framing would have missed.

## Calibration (firm vs extrapolated)

- **Firm (fired, CLIF-confirmed):** the `cons` tail-inc is correct (non-tail build
  → interiors rc=1, full-chain free); the leak is tail-suppressed scope-end drops
  at three sites; a frame-end drop self-cancels through arg-inc unless injected
  off the arg-inc path; with the construction drop firing and a frame-end drop, a
  list frees completely (live_final=0).
- **Strong but not proof:** "closing sites 1+3+2 makes `churn_list.talma` flat at
  1M." Demonstrated on the components (full chain frees; flat control flat at
  10M); not yet assembled into the actual churn loop under a real T16K
  implementation — that *is* the freeze gate, to be fired once the tier lands.
- **Not implicated (now fired, was open):** arg-inc / borrow-default. The site-1
  probe was the deciding instrument; it lands on correct-inc-starved-dec, so the
  convention fork stays a *post-tier* question, not a T16K prerequisite.

Probes persisted in `talma_tier16k/probe_dropcompletion/` (build_nontail,
build_nontail_drop, check_bnt added). No T16K injection code written; source is a
clean T16i copy; no tag.
