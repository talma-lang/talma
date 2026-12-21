# T16K pre-tail-drop pre-flight (round 3) — sites 1 and 3 are NOT the same mechanism; site 1 is tail-call-position-dependent, site 3 needs a per-arm drop

**Status: pre-flight on the scoped T16K (pre-tail-call drop for dead-not-
transferred values, sites 1+3), before writing the PROPOSAL.** The prompt scopes
this tier as "refine the `inTail=1` blanket suppression into drop-before-the-
tail-call iff dead AND not a tail-call argument," asserting sites 1 and 3 are "the
same bug at two locations." Per the discipline (`feedback-verify-inc-before-drop`)
and the prompt's explicit ninth-refutation warning to fire-verify the discard-vs-
transfer distinction *total* before scoping, I probed the exact structure of each
site against `tier16i-frozen`. **Finding: sites 1 and 3 are different mechanisms,
and my own PREFLIGHT_FINDING_2 over-claimed them as "the same bug." The
`(icmpEq inTail 0)` suppression is the shared *cause* in prose, but the *fix* is
not one refinement.** Correcting before scoping, because it changes what this
tier can close.

## What I verified (fired against tier16i-frozen)

### Site 3 (match scrutinee) — real, but NOT a `placeDeadDrop`/inTail-refinement case

`match` lowers to `(tLet t scr (tSwitch (getField t 0) <arms>))`. The scrutinee
binds to a gensym `t`. With the match in tail position (`inTail=1`), `t`'s
scope-end drop is suppressed — confirmed: `sumList` emits **1 inc (scrutinee),
0 drops**; the scrutinee is inc'd at entry and never released.

But the fix is **not** lifting the `inTail` suppression and calling
`placeDeadDrop(t, switchBody)`. `placeDeadDrop`'s placement is *absence-based*
(`usedBelow==0`), and `t` **is used** in the switch scrutinee `(getField t 0)`
(the tag dispatch) — so `usedBelow(switchBody, t)=1`, and `placeDeadDrop` declines
at both its top-level wrap and its TSwitch arm (`if (usedBelow scr) body`). `t` is
*live at the dispatch*, dead only *after* each arm's field extractions. **Site 3
needs a new per-arm, post-extraction drop** (drop `t` inside each arm once its
fields are extracted), not a refinement of the existing absence-based placement.
That is a genuinely new placement mechanism.

### Site 1 (construction over-inc) — tail-call-position-dependent; ALREADY CORRECT when `cons` is the tail call

This is the over-claim correction. The interior-node rc=2 in `build` is **not** a
general construction property — it depends on whether `cons` is the tail call:

| construction shape | `cons` position | interior rc | leak? |
|---|---|---|---|
| `build (k-1) (cons k xs)` — accumulator param, `cons` nested in the recursive tail-arg | **non-tail** (arg of `build`'s tail call) | **2** | yes |
| `buildLA k = let xs0 = buildLA(k-1) in cons k xs0` — `cons` IS the tail call | **tail** | **1** | **no — fully frees, 6/6** |
| `buildNT` — `cons` wrapped in a non-tail `let r`, `xs0` let-bound | non-tail call but let-governed | 1 | no |

When `cons` is the **tail call** (`return_call cons`), its args are **moves
(no arg-inc)** — line 4137 — so `xs0` is moved in, never inc'd, needs no drop;
interior comes out rc=1 and the structure frees completely today (`buildLA_drop`:
6 mallocs, 6 frees, live_final=0). **The site-1 leak is specifically the
accumulator-passing form** `(build (k-1) (cons k xs))`, where `cons` is a
*non-tail argument-position* call (so its `xs` arg IS inc'd) AND `xs` is a *param*
(so the TLet scope-end machinery never governs it) AND param-drop (T16i) declines
because `xs` escapes into `cons`.

**So site 1 is not a dead-let-binding pre-tail-drop.** It is a non-tail
`cons`-call whose inc'd argument (a param, transferred into the construction) is
never dropped. Closing it is one of:
- **param-drop extension** — drop the dead param after its transfer; but it
  escapes, and param-drop's gate excludes escape (the eighth-refutation guard); or
- a transform that let-binds the cons result so the param becomes absent-below
  (I tested `(let a (cons k xs) (build (k-1) a))` — still rc=2, because `xs` is
  still a param param-drop declines on, and the inc is at the non-tail cons); or
- **site 2's frame-end drop** (T16L) reframed to cover dead-owned-params-after-
  transfer.

It is **not** reachable by "refine the `inTail` suppression for dead-not-
transferred let-bindings," because the leaking value is a transferred param, not
a dead let-binding.

### The interaction: closing site 3 alone does NOT free the consumed list (site 2 dominates the head)

On a clean rc=1 list (`buildNT`) consumed by a scrutinee-balanced `sumNT`
(1 inc + 1 drop), the list **still leaks** (`frees=0`). The caller arg-incs the
list before the consumer (site 2: rc 1→2) and the caller frame-end drop only
returns it to 1. So even a perfect site-3 closure leaves the consumed list pinned
by site 2. Site 3's drop balances the *scrutinee's transient* inc but does not
reclaim the structure — the structure's fate is decided by site 2 (the caller).

### Finding-1 is pervasive and blocks ALL source-level hand-tests

Every attempt to hand-inject a frame-end or pre-tail drop via a source-level
`(talmaDrop<T> v)` self-cancels: the drop's argument is escape-classified, so
crwTerm arg-incs `v` before the drop, netting zero. Confirmed across handdrop,
site1_handfix, sumDrop. **Only the compiler's *injected* drops (via
`placeDeadDrop`/`wrapScopeEndDrop`, emitted post-crwTerm-walk) bypass arg-inc** —
so the only valid evidence for any drop-placement claim is the compiler's own
injection (verified working in `buildNT`/`buildLA_drop`), not source simulation.
This means the tier's mechanism must be verified by *implementing the injection*
and measuring — there is no source-level shortcut.

## What this means for scope (routed — the re-scope is above the implementer lane)

The tier as scoped ("pre-tail-drop for dead-not-transferred values, sites 1+3, one
mechanism") does not match the substrate:

1. **Site 3 is real and in the spirit of this tier**, but its fix is a **new
   per-arm post-extraction scrutinee drop**, not a refinement of the
   `inTail`/`placeDeadDrop` absence test (the scrutinee is live at the tag
   dispatch). This is the cleanest, most-defensible piece — and it IS
   "drop-completion for a tail-suppressed scope-end drop," just placed per-arm.
2. **Site 1 is a different mechanism** — a dead owned *param* transferred into a
   non-tail construction call, which param-drop declines (escape) and the TLet
   machinery doesn't govern. It is closer to site 2 (frame-end drop of a
   dead-owned value) than to site 3. **It is not a pre-tail-drop of a dead
   let-binding.** And when the construction is written `cons`-in-tail-position
   (`buildLA`), site 1 doesn't exist at all (moves, no inc) — so it's a
   narrower, shape-specific leak than "the dominant size-scaling part."
3. **Neither site 1 nor site 3 alone frees the consumed list** — site 2 (caller
   arg-inc, T16L) pins the head, and the per-iteration churn leak is genuinely
   multi-site. The honest freeze expectation for a site-3-only (or site-3 + a
   site-1 attempt) tier is "the scrutinee transient incs balance" — which may
   **not** show as a large `churn_list.talma` reduction, because site 2 still
   pins every structure the consumer is passed.

**Recommendation:** re-scope to **site 3 only — the per-arm post-extraction
scrutinee drop** — as the clean, one-mechanism, fired-verifiable tier (it is the
genuine "complete a tail-suppressed scope-end drop" feature). Treat **site 1 as
part of T16L** (or its own tier): it is a dead-owned-value-after-transfer drop,
the same *family* as site 2's frame-end drop, not a pre-tail-drop. And **state the
freeze gate honestly**: a site-3 tier closes the scrutinee-inc imbalance (real,
fired-verifiable: `sumList` goes 1-inc-0-drop → 1-inc-1-drop and the scrutinee's
transient is reclaimed), but `churn_list.talma` may **not** show a large memory
reduction until site 2 lands, because the caller arg-inc pins the structures
regardless. The prompt's "sites 1+3 close the dominant scaling part, leak
substantially reduced" is, by the fired accounting, **not what a pre-tail-drop
tier delivers** — site 2 is load-bearing for the consumed-list reclamation.

Whether to (i) scope site-3-only now and fold site 1 into T16L, (ii) keep sites
1+3 but with two distinct mechanisms (per-arm scrutinee drop + a
transferred-param drop), or (iii) reconsider the T16K/T16L split given that site 2
turns out load-bearing for the freeze gate — is the re-scope decision, above my
lane. I have written no injection code; source is a clean T16i copy; no tag.

## Calibration (firm vs extrapolated)

- **Firm (fired, CLIF-confirmed):** site 3's scrutinee is inc'd-not-dropped and is
  live at the tag dispatch (placeDeadDrop can't place it; needs per-arm drop);
  site 1's interior rc=2 only when `cons` is a non-tail call (rc=1 and fully-frees
  when `cons` is the tail call); closing site 3 alone leaves the consumed list
  leaking (site 2 pins it); source-level drops self-cancel via arg-inc.
- **Strong but not proof:** "site 2 dominates the consumed-list reclamation." Shown
  on the clean-list-through-one-consumer case; not swept across consumer depths,
  but the mechanism (caller arg-inc + single caller drop → rc stuck at 1) is
  general.
- **Owed once implemented:** the actual `churn_list.talma` delta under a real
  site-3 injection — I cannot get it from source simulation (finding-1), so the
  freeze measurement requires the implementation. I flag that the expected delta
  is *smaller than the prompt implies*, pending that measurement.

Probes persisted in `talma_tier16k/probe_dropcompletion/` (added: buildLA,
buildLA_drop, site1_handfix, site1_letbound, site1_letaccum, site3_isolated,
site3_close, build_param_nontail, realchurn_rc/head).
