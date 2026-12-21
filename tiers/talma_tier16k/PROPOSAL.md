# T16K proposal: inc-bypassing frame-end + per-arm scrutinee drop (drop-completion, sites 2 + 3)

The churn probe proved borrow-default RC is half-built: inc-elision landed
(785→124), but a heap value that is **owned, dead at frame end, and consumed only
by a borrow** never reaches rc 0 — the scope-end drop that would release it is
suppressed by the blanket `(icmpEq inTail 0)` gate (it can't wrap *after* a tail
call). This tier completes the dec side for two locations of that one cause:
**(site 2)** a let-bound value dead before a tail call, and **(site 3)** the match
scrutinee, dead after its arm extracts the fields. Both inject the drop **before**
the tail call, **off the arg-inc path** (finding-1), reusing `buildDropCall`.

> **One feature:** in the crwTerm TLet scope-end path only (NOT param-drop), refine
> the `inTail=1` blanket drop-suppression into "drop the dead value *before* the
> tail call where it is genuinely dead and not transferred." A new
> `placeDeadDropPT` (the pre-tail variant of C's `placeDeadDrop`) descends the
> continuation past **borrowing** uses and injects `(let _ (drop) body)` at the
> death point; site 3 is the same descent through a match's switch arms (the
> scrutinee tag-read `(getField t 0)` recognized as a pure borrow). Param-drop's
> `placeDeadDrop` is untouched — params are a separate site (round 3).

> **Decisions against current state.** Decided against T16i (`tier16i-frozen`,
> 96a07b5): the borrow fixpoint + `calleeParamEscapes`/`paramEscapesFix` (reused as
> the transfer guard), C's `placeDeadDrop`/`usedBelow`/`valueEmittable`,
> `wrapScopeEndDrop`/`buildDropCall` (the post-crwTerm injection that bypasses
> arg-inc), scheme (a) owned-args. All injection in crwTerm; emit stays type-free
> ([[project-t15-rc-injection-architecture]]).

> **Honest gate (substrate-decided, not gate-wording).** This tier makes the
> **unconsumed** and **borrow-consumed** build-and-discard shapes go FLAT (fired:
> 51K frees, live_final=0). It does NOT make `churn_list.talma` (recursive
> `mapInc`/`sumList`) flat — those consumers are escape-**classified** (they recurse
> on the destructured sub-value `(getField xs 1)`), so a spurious arg-inc pins the
> structure at rc=1. That residual is a **borrow-classification** gap (T16L:
> tighten the fixpoint to prove borrow-through-a-recursive-destructure), **not a
> missing drop** — fired-proven by the `justHead` row (when borrow IS proven, the
> arg-inc elides and this tier's drop takes the list to 0, flat). Frame-end drop
> and borrow-tightening are different mechanisms in different parts of the
> compiler; folding them would double the UAF surface in one freeze (the
> param-drop / Perceus split precedent).

---

## 0. The five pre-flights that scoped this (all fired, all in `talma_tier16k/`)

This tier is the product of a probe + five fired pre-flights, each correcting the
last (`PREFLIGHT_FINDING.md` … `_5.md`):

1. **The leak is three `inTail`-suppressed incs, convention sound** (`_1`): not one
   missing frame-end drop; the convention is not implicated.
2. **Round-2 split (sites 1+3) was wrong** (`_2`/`_3`): sites 1 and 3 are *not* the
   same bug. Site 3 needs a per-arm post-extraction drop (the scrutinee is live at
   the tag dispatch, dead after extraction); site 1 is a param-into-non-tail-cons
   transfer, a different (later) case.
4. **Site-2-alone frees nothing on a list; sites are co-required** (`_4`): a
   throwaway site-2 drop self-hosts, is sound, and makes single-allocation
   tail-churn flat — but `churn_list` shows zero delta, because each list node
   carries *two* unbalanced incs (arg-inc + scrutinee-inc). So site 2 and site 3
   ship **together**.
5. **The site-2+3 throwaway frees structures; the residual is a spurious arg-inc**
   (`_5`): fired — unconsumed and **borrow-consumed** lists go FLAT (51K frees,
   live_final=0); the recursive-consumer residual is a borrow-classification gap
   (T16L), proven spurious by the `justHead` flat result.

The throwaway (saved at `probe_dropcompletion/THROWAWAY_site2site3.talma.txt`)
self-hosted at a **strong fixed point** and passed every standing gate — it is the
fired basis for this scope. **One soundness gap it exposed is fixed in §3 below**
(the transfer guard), and is the load-bearing review item.

## 1. The drop rule (substrate-verified)

A let-bound, drop-tracked, non-`_` heap value `x:ty` whose T15/T16c scope-end drop
is **suppressed** (`inTail=1`) is dropped **before the tail call** iff, at a
position in the continuation, `x` is:
- **dead below** (`usedBelow(below, x) == 0` — no live use, capture, or transfer
  on any path from here, the C totality predicate, conservative-to-leak), AND
- reached by descending only past uses that **borrow** `x`, never past a use that
  **transfers** it (§3 — the no-double-free core).

The drop is injected as `(let _ (buildDropCall ty (tVar x)) below)` — `buildDropCall`
emits the `talmaDrop<T>` call directly into the AST *after* the crwTerm arg-inc
walk, so it is **not** re-walked and **not** arg-inc'd (finding-1: a source-level
or re-walked drop self-cancels because the drop's argument is escape-classified and
gets inc'd first).

## 2. Sites 2 and 3 are one descent (`placeDeadDropPT`)

- **Site 2** — `(let xs <producer> <continuation>)` where `xs` is consumed by a
  non-tail call in the continuation and dead before the tail call. The descent
  walks the continuation's TLet chain; at the let whose body no longer uses `xs`,
  it pre-drops. (Fired: `box_borrow_tail`, `list_unconsumed_FLAT`,
  `list_direct_borrow_FLAT` → flat.)
- **Site 3** — the match lowering `(tLet t scr (tSwitch (getField t 0) arms def))`.
  The scrutinee `t` is live at the tag-read `(getField t 0)` and at each arm's
  field accessors, dead after. `scrIsTagReadOnly` recognizes `(getField (tVar t) 0)`
  as a pure tag-read borrow, so the descent enters the arms and pre-drops `t` after
  the last accessor (fired CLIF: `consH(t); consT(t); talmaDropLst(t); <tailcall>`).

Both are the same `placeDeadDropPT` descent — site 3 is just the TSwitch arm of it.
Confirmed one mechanism (the prompt's site-1+2 grouping was the wrong pairing;
site 2+3 share the descent, site 1 is the separate param case).

## 3. The no-double-free core — the transfer guard (THE review item)

**This is the soundness hazard the throwaway exposed and where review must focus.**
The descent must distinguish a use that **borrows** `x` (read/accessor — safe to
drop after) from one that **transfers** `x` (stores it into a heap value that
outlives the call, or tail-transfers it — the new owner reclaims it; dropping here
double-frees).

Fired hazard (`probe_dropcompletion`, the `transfer_store`/`sole` probes): `(let b
(mk n) (let p (mkP b) <use p>))` — `b` is transferred into the `Pair` `p`; `b` is
dead *by name* in the continuation (only `p` is used), so a naive `usedBelow`-only
descent would drop `b` → double-free against the `Pair`'s ownership. In the
throwaway this was masked by the arg-inc (mkP escape-classified → inc → the drop
left rc=1) — **a prose-true/accounting-false pass that must NOT be relied on.**

**The guard:** descend past a continuation `val` that uses `x` **only iff that use
does not transfer `x`** — reusing the existing escape oracle:
`paramEscapesFix(val, x, sigs) == 0` (the same conservative-to-escape predicate the
borrow fixpoint uses). If `val` escapes `x` (a ctor/store/tail-transfer), **stop —
no drop** (leak, sound). This restores the guard the original `placeDeadDrop` had
(`usedBelow(val) → stop`) but loosens it precisely: stop only on *transfer*, not on
every use, so borrowing accessor chains (site 3's `consH`/`consT`, site 2's `rd`)
are descended while a store is not. The `borrows`/`sigs` table is already in scope
at the crwTerm TLet call site and is threaded into `placeDeadDropPT`.

**Conservative direction:** when `paramEscapesFix` is uncertain it returns escape
(the standing bias) → no drop → leak → sound. Never drop a maybe-transferred value.

## 4. Fired verification (two-arm, the standing bar)

**Arm A — leak shapes reclaim (the win):**
- `box_borrow_tail`, `list_unconsumed_FLAT`, `list_direct_borrow_FLAT`: FLAT
  (51K frees, live_final=0, peak = one structure) — was frees=0 under T16i.

**Arm B — sound baselines stay sound (no double-free / no UAF):**
- `transfer_store` / `sole` (transfer into a structure): the §3 guard must yield
  **no drop of the transferred value** (the throwaway dropped it and survived only
  by the arg-inc — the corrected guard must not place the drop at all). **This is
  the load-bearing re-test for the corrected guard.**
- `passer`→`sink` (tail-transfer): no drop, no double-free.
- Standing gates: sharing balanced=0/fault=135, mt2 balanced=0/fault=1,
  closure-share 0/135, factorial 120, hello 0 — all match clean T16i.
- **Self-host strong fixed point** (the throwaway already cleared this; the
  guard-corrected version must re-clear it).

**Freeze gate (measured, per finding-1):** re-run the churn probe. Report:
unconsumed + borrow-consumed shapes flat (measured 51K/0); `churn_list.talma`
recursive case **not** flat (the T16L borrow-tightening residual), stated honestly,
not asserted as a magnitude.

## 5. Scope boundaries

- **Sites 2 + 3 only** (frame-end + per-arm scrutinee drop, the `placeDeadDropPT`
  descent with the §3 transfer guard). **NOT** site 1 (param-into-non-tail-cons —
  a separate later case). **NOT** the borrow-fixpoint tightening that closes the
  recursive-consumer `churn_list` residual (T16L — a different mechanism, the
  escape-classification analysis). **NOT** Perceus reuse. **NOT** the convention
  (refuted — the inc side is correct; the residual is *imprecision*, not a wrong
  convention).
- Conservative: never drop except on the dead-below-AND-not-transferred
  conjunction. Worst case reclaims nothing new — sound, self-hosts.

## 6. Soundness bar owed (§4.2)

- The `placeDeadDropPT` descent + §3 transfer guard as a written enumeration
  extension (recipe-quality, the Talma→Fungal transfer artifact) — extending
  `RC_INJECTION_ENUMERATION.md`.
- All standing gates green; self-host strong fixed point.
- The two-arm fired (arm A reclaims, arm B sound) — **especially the §3
  transfer-guard re-test** (`transfer_store`/`sole` must show no drop of the
  transferred value, verified independent of the arg-inc).
- Reviewed before injection code lands. Scrutiny: the transfer guard (§3 — a
  transferred value pre-tail-dropped is the ninth refutation) and the measured
  churn delta (honest: borrow-consumed flat, recursive-consumer deferred to T16L).
