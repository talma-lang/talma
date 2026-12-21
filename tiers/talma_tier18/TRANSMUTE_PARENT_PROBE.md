# T18 reuse — transmute-in-place vs the construct-then-drop parent (fired)

**Probe in response to the auditor's reframe.** The 2a/2b split collapses (reuse is
one tier); the mechanism is **intercept-and-transmute**, not drop-then-construct +
token. Open question held for firing: does in-place transmute compose with the
construct-then-drop parent, or does the parent's pending drop double-free / stale-read
the mutated cell? **Fired answer: it composes IFF the caller's drop of the consumed
input is suppressed (input consumed-into-output) AND the input is dead-into-the-map
(not read after).** Both are gate conditions, both fired. Source byte-identical to T17;
no injection code. Compiler under test `tier17-frozen` (9cb7c8b).

## The mechanism, hand-built and fired

The cell layout (from `cons` emit, payload pointer `p`): `p-8`=rc, `p+0`=tag,
`p+8`=head, `p+16`=tail. Transmuting `mapInc` (hand-built CLIF) on the Cons arm:

```
v5  = load v0+8         ; head (borrow out)
v6  = load v0+16        ; tail (borrow out)
v9  = iadd v5, 1        ; new head value
v10 = call mapInc(v6)   ; recurse on tail -> new tail chain
store v9,  v0+8         ; OVERWRITE head in place
store v10, v0+16        ; OVERWRITE tail-slot in place
return v0               ; SAME cell, repurposed — rc untouched (stays 1)
```

The Nil arm likewise returns the input nil cell in place (`return v0`) rather than
allocating a fresh nil. **The cell never dies** — no rc-0, no recursive free-walk, no
malloc. The rc-0-pinning problem (the prior finding) *dissolves*: we don't free the
cell, we repurpose it.

## The parent interaction — three fired states

Reconstruct churn `(let xs (buildLA 50) (let ys (mapInc xs) ...))`, 1000×50. Caller
emits `v8 = drop(xs); v9 = drop(ys)`. Baseline T17: 102000/102000, peak 3232, exit 247.

| variant | mallocs | frees | live_final | exit | verdict |
|---|---|---|---|---|---|
| transmute, caller drops BOTH xs and ys | 52 | 51 | 16 | **134** | **double-free** — crashes iter 1 |
| transmute + suppress caller's xs-drop (Cons arm only) | 52000 | 51000 | 16000 | 247 | clean, but **1 cell/iter leaks** (the nil terminator) |
| transmute Cons+Nil in place + suppress xs-drop | **51000** | **51000** | **0** | 247 | **FLAT + allocation-halved** ✓ |

**The win, fired:** mallocs 102000 → 51000 — the map allocates **zero** cells (only
`buildLA` allocates; `mapInc` reuses every cell in place). Flat (live_final=0, peak =
one list), clean exit. This is the allocation win the reuse tier is for.

## What the parent interaction actually requires (the gate, fired)

1. **The caller must drop the consumed input ONCE, not twice.** After transmute, `ys`
   IS `xs` (same cells, repurposed). The caller's `drop(xs); drop(ys)` double-frees the
   one structure → exit 134 (row 1). Suppressing the input drop fixes it (rows 2-3):
   the input is **consumed-into** the output, so the caller owns one structure, not two.
   This is the parent-drop-interaction the auditor flagged — **resolved by recognizing
   the input as consumed (its drop transfers to the output's drop), NOT by reordering
   the parent's drop.** The parent's drop of `ys` is the single correct reclaim.

2. **The input must be dead-into-the-map (no read after).** Danger fixture: `xs` read
   after the map (`(let ys (mapInc xs) (let a (sumList ys)) (let b (sumList xs) ...))`).
   Baseline (no transmute) exit 5 (correct: sum(ys)−sum(xs) = 5). Wrongly transmuting it
   → **exit 134**: `sumList xs` walks cells whose head/tail were overwritten, and the rc
   accounting collapses (the shared spine is dropped twice / read stale). So transmute
   MUST be gated on `xs` being dead after `mapInc` — the same dead-into-the-consumer
   ownership property, now load-bearing for *mutation* safety, not just reclaim.

## Consequence for scoping (the answer to "hold until parent-interaction is fired")

**Transmute-in-place is sound and composes with the construct-then-drop parent** — it
does NOT need the parent's drop reordered. It needs two things the existing substrate
can express:
- **input-consumed-into-output:** suppress the caller's drop of the transmuted input
  (its ownership transfers to the output). This is a drop-suppression keyed on "this
  value was consumed by a transmuting call" — the same *shape* as T17's F2 elided-drop-
  suppression (suppress a drop because the value's ownership moved), one level out at
  the call site.
- **input-dead-into-the-map:** the transmuting call fires only where the argument is
  provably dead after the call (the borrow/ownership fixpoint already computes
  liveness/escape; `paramEscapesFix` + last-use). A read-after → no transmute (keep the
  fresh-allocating mapInc).

Neither requires a reorder across the `return_call` TCO boundary (the prior framing's
hazard); the transmute writes the fields *before* the `return cons-cell`, in the same
positions the recursion already produced. The dangerous reorder the 2a/2b split was
protecting against **is not in this mechanism** — intercept-and-transmute sidesteps it.

**Still owed before scoping the tier (not yet fired):**
- **The recursive-result ordering.** My hand-build does `v10 = mapInc(v6)` (recurse)
  THEN `store v10, v0+16`. The recursion runs on the tail BEFORE the parent cell is
  overwritten — so the tail is read out (v6) before the parent's tail-slot is clobbered.
  Verify this holds structurally for the compiler-generated version (the borrow of v6
  must complete before the store). Fired here (flat, clean), but confirm it's not
  hand-build luck.
- **Tree / multi-field shape** (`mapT`, two child slots): transmute must overwrite BOTH
  child slots, and both children's recursions must read out before either store. Fire
  the maptree transmute.
- **The same-shape constraint** (Cons→Cons size match) and the non-self-referential-
  recursion case. And whether the input-dead + input-consumed gate is exactly T17's
  borrowEnv/escape machinery or needs an extension.

## Recommendation

Scope reuse as **one tier: intercept-and-transmute**, gated on (input dead-into-map) ∧
(input consumed-into-output, drop transferred). The parent interaction is sound without
a drop-reorder — the fired double-free and stale-read are both excluded by the
dead-into-map + consumed-into-output gate, which sits on existing
ownership/drop-suppression substrate (T17 F2 shape). Next probe before the PROPOSAL: the
recursive-result ordering and the tree/multi-field shape. Held at the probe per the
instruction; no tier scoped, no injection code, no tag.

Fixtures: `talma_tier18/probe/` (PAIR/NOPAIR shapes); the transmute CLIF-builds and the
shared-case danger fixture are reproducible with the heaptrack instrument.
