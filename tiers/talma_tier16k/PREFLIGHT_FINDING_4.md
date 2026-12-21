# T16K pre-flight (round 4) — throwaway implementation: site-2 pre-tail drop WORKS and is sound, but closes NOTHING on the list churn (site 3 co-required); site 1 is not this mechanism

**Status: pre-flight, throwaway implementation fired and reverted (git — source
is back to clean T16i, byte-identical).** Rather than reason further about whether
sites 1 and 2 are one mechanism, I implemented the inc-bypassing pre-tail drop as
a ~15-line throwaway, measured it against the churn probe and the soundness
baselines, and reverted. This is the strongest fired instrument available and the
arc's own method (the T16e/g throwaway param-drops). The result is decisive and
**refines the re-scoped prompt's central premise.**

## The throwaway

Two edits to `placeDeadDrop` (the T16c dead-path placement, which crwTerm's TLet
arm already routes to when `inTail=1`):
1. A `preTailDrop` helper: `(let _ (buildDropCall ty (tVar np nl)) body)` — injects
   the drop **before** `body` via `buildDropCall` (off the arg-inc path, per
   finding-1; verified it does not self-cancel).
2. Refined the TLet-descent rule: when a let-val uses the name but the
   continuation `b` does not (the name's last use is the non-tail consume in val),
   inject `preTailDrop` at the start of `b`; and a default-arm pre-drop when the
   name is absent from a non-value-emittable (tail-call) node.

## What it proved (all fired)

### 1. The pre-tail drop is SOUND — strong fixed point, baselines green

- **Self-hosts at a strong fixed point**: T16k.A's self-emit, built into B,
  B's self-emit == A's self-emit (byte-identical). The throwaway compiles the
  entire compiler stably — the load-bearing no-UAF/no-double-free signal.
- **Soundness baselines stay sound**: tail-transfer (`passer`→`sink`) unchanged
  (exit 7, no double-free); factorial 120; flat control flat. The discard-vs-
  transfer distinction held — no transferred value was dropped.

### 2. The pre-tail drop WORKS — it makes the single-allocation tail-churn flat

`box_borrow_tail` (a Box-churn tail loop, `b` consumed by a borrowing reader,
dead before the tail call — the exact shape that leaked under T16i,
`box_tail_leak.talma`, frees=0): **under the throwaway it is FLAT — 10 000 frees,
live_final=0, peak=24.** The pre-tail drop fires and reclaims. This closes the
original Condition A (tail-position drop suppression) for the let-bound-dead case.

### 3. But it closes NOTHING on the list churn — site 3 is CO-REQUIRED, not subsequent

`churn_list.talma` at 1000 iters under the throwaway: **frees=0, live_final=peak=
6 432 000 — byte-identical to T16i. Zero delta.** The drop IS emitted (CLIF shows
`talmaDropLst(v7)` for xs and `talmaDropLst(v9)` for ys), and it correctly brings
the head rc from 3 to 2 (measured). But **every list node carries TWO unbalanced
incs** — site 2 (caller arg-inc) AND site 3 (callee match-scrutinee inc) — so
closing site 2 alone leaves rc≥1 → no node reaches 0 → nothing frees.

**This refutes the re-scoped premise.** The prompt (and the auditor's round-3
inversion) held that "site 2 is load-bearing, the prerequisite that lets any
consumed structure reclaim" and expected "a significant measured delta." Fired:
**site 2 alone reclaims nothing on the list churn.** Sites 2 and 3 are
**co-required** — both unbalanced incs on a node must be closed for it to reach
rc 0. There is no intermediate win from landing site 2 first; the consumed-list
delta is zero until site 3 also lands.

### 4. Site 1 is genuinely NOT this mechanism (confirms round 3)

`build`'s emit under the throwaway still shows `talmaIncRc` with **no drop**: `xs`
is a param consumed *inside* the tail-call expression `(build (k-1) (cons k xs))`,
so `usedBelow(tailbody, xs)=1` and every branch of the placement (correctly,
conservatively) declines. Site 1 needs param-level + consumed-by-nested-call
reasoning the let-continuation pre-tail drop does not supply. Site 1 ≠ site 2
mechanism — fired-confirmed, not just structurally argued.

## What this means for scope (routed — the re-scope is above my lane)

The fired throwaway lands three things the prompt's framing did not anticipate:

1. **Site 2's pre-tail drop is correct, sound, and self-hosting** — the mechanism
   works and is ready. It delivers a real win on the **single-allocation
   tail-churn** shape (box loop: leak → flat). That is a genuine, measurable,
   destination-relevant result (it's the rumil "build-and-discard small nodes"
   shape when the node is a leaf).
2. **But it delivers ZERO on the multi-node list churn** — because list nodes
   carry a second unbalanced inc (site 3 scrutinee). Site 2 and site 3 are
   **co-required for list reclamation**, not orderable with an intermediate
   memory win. The auditor's round-3 inversion ("site 2 prerequisite, site 3
   after") is correct about *dependency direction* (site 3 alone also frees
   nothing — round 3 finding (c)) but wrong about *separability*: **neither
   frees the list alone; they must land together.**
3. **Site 1 remains a third, distinct mechanism** (param consumed in a tail
   expr), closed by neither.

**Recommendation:** the honest scope choices are:
- **(A) Land site 2 + site 3 together as T16k** (the co-required pair), with the
  freeze gate "list churn reclaims" — since neither alone moves the list number.
  Site 2 is the `placeDeadDrop` refinement above (done, sound); site 3 is the
  per-arm post-extraction scrutinee drop (round-3: a new placement, the scrutinee
  is live at the tag dispatch). Two mechanisms, one tier, because the gate needs
  both. Defensible as "one feature = close the consumed-structure leak," the way
  borrow-inference bundled its analysis.
- **(B) Land site 2 alone as T16k** with the honest gate "single-allocation
  tail-churn flat" (the box-loop win, fired), explicitly NOT claiming a
  list-churn delta, and make site 3 T16L with the list-churn gate. This keeps
  strict one-mechanism-per-tier but means T16k's freeze evidence is the box loop,
  not `churn_list.talma` (which stays leaked until T16L).
- Site 1 is a later tier either way (param-after-nested-consume; site-2-family in
  spirit but a distinct placement).

My lean: **(A)** — the prompt's and the arc's goal is "the consumed structure
reclaims," and the fired result says that needs both site 2 and site 3; splitting
them produces a T16k whose headline gate (`churn_list.talma`) shows zero, which is
exactly the "balanced scrutinee with no memory win to show" failure the auditor
wanted to avoid by inverting — it just relocates to site-2-alone. But this is the
re-scope decision, above my lane, and it rests on the fired fact that **site 2 and
site 3 are co-required, neither sufficient alone.**

## Calibration (firm vs extrapolated)

- **Firm (fired throwaway, reverted):** the pre-tail drop is sound (strong fixed
  point, baselines green, tail-transfer not double-freed); it makes box-tail-churn
  flat (10k frees, peak 24); it produces ZERO delta on `churn_list.talma` (nodes
  carry two unbalanced incs, site 2 closes one); site 1 (`build` param) gets no
  drop.
- **Strong but not proof:** "site 2 + site 3 together free the list." I implemented
  and fired only site 2; the site-3 half (per-arm scrutinee drop) is not yet
  implemented, so "both together → flat" is the natural inference from the
  two-incs accounting (head 3 → site2 → 2 → site3 → 1 → frame-drop → 0) but not
  yet a fired result. Implementing site 3 on top is the next throwaway if scope (A)
  is chosen.
- **Method note:** per finding-1 only injected drops are valid evidence; the
  throwaway IS the injected drop, so these are real measurements, not source
  simulations.

Throwaway source saved at `probe_dropcompletion/THROWAWAY_site2_impl.talma.txt`
(reverted from `src/`); the clean-win probe at `probe_dropcompletion/
box_borrow_tail.talma`. Source is back to clean T16i (byte-identical), no tag, no
frozen.clif change.
