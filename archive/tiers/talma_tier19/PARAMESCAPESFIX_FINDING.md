# R1 mid-implementation finding — paramEscapesFix is a THIRD scrutinee-shape dependency

**Surfaced by firing the instrument, 2026-06-08.** A genuine audit-time + implementer
miss, recorded honestly (not smoothed) per the project's retroactive-coherence discipline.
The fire-the-instrument rule caught it; a source-level hand-test would not have.

## What the audit and I both missed

The R1 audit re-trace established two scrutinee-shape dependencies of §3b's match-lowering
change:
- `ctBodyShape` (transmute detector) — **cleared** (ignores the scrutinee).
- `scrIsTagReadOnly` (T16k site-3 drop placement) — **the §3c′ obligation** (extended).

Both the auditor's re-trace and my build scoped these as THE set. They are not. There is a
**third** site with the identical `(TGetField (TVar t) 0)` dependency:

**`paramEscapesFix`'s `TSwitch` arm (:3666)** walks the scrutinee via
`(paramEscapesFix scr np nl sigs)` to decide whether the matched name escapes. Pre-R1 the
scrutinee is `(getField (TVar t) 0)`, which the `TGetField` arm scores **0 (borrow)**.
Under R1, for an immediate-eligible type the scrutinee is the §3b tag-expr
`(if (iand t 1) (ishr t 1) (getField t 0))` — and its `(iand t 1)`/`(ishr t 1)` sub-terms
each hold a **bare `(TVar t)`** as a builtin arg, which `paramEscapesFixArgsAny` scores
**escape**. So the match scrutinee flips the consumer's param from **borrow → owned**.

## How it fired (not asserted — measured)

`churn_consume.talma` (1000× build-then-`sumList` a 50-element `Lst`), tier19 BEFORE the fix:

```
MALLOC=50000 FREE=0 LIVE=50000      ← catastrophic leak (tier18: 50000/50000/0, flat)
```

The emitted `loop` clif showed the mechanism exactly: `sumList`'s param, now classified
owned, induced a **spurious `talmaIncRc(xs)`** at the call site with no matching drop —
`v7 = call talmaIncRc(v6)` appeared, and the T16k `talmaDropLst(xs)` that tier18 emits
before the tail call was **gone** (drop count 4→3). Unbalanced inc → every list pinned at
rc≥1 → never freed.

This is the **borrow-classification analogue** of the §3c′ drop-placement finding — the same
root (a new scrutinee Term shape that the bare-`(TGetField t 0)` matchers don't recognize),
in a different predicate. The audit's relocation from `ctBodyShape` to `scrIsTagReadOnly`
was correct but incomplete: it found one of the two `(getField t 0)`-keyed RC predicates,
not both.

## The fix (mirror of §3c′, in paramEscapesFix)

In the `TSwitch` arm, when the scrutinee is EXACTLY the immediate-aware tag-expr over the
matched name (`isImmediateTagExpr scr np nl` — the same exact-shape recognizer §3c′ added),
skip the scrutinee walk (score it 0/borrow), since it reads the tag and retains nothing.
Kept exact for the same soundness reason as §3c′: a wider match could under-score a genuine
retaining use of the name as borrow → missing inc → use-after-free (the opposite, dangerous
direction). The narrow recognizer can only ever RESTORE the pre-R1 borrow classification for
the precise lowering §3b emits.

AFTER the fix, both fixtures flat:
```
list_consume:  MALLOC=50    FREE=50    LIVE=0   exit 0   (tier18: 51 mallocs — 1 Nil killed)
churn_consume: MALLOC=50000 FREE=50000 LIVE=0   exit 0   (tier18: 51000 — 1000 Nils killed)
```
`loop`'s `talmaDropLst` is restored (drop count back to 4); the spurious inc is gone.

## Consequence for the freeze bar and the PROPOSAL

- **The §3c′ matcher-extension is now TWO sites, not one:** `scrIsTagReadOnly` (drop
  placement, T16k site-3) AND `paramEscapesFix`'s `TSwitch` arm (borrow classification).
  Both recognize the immediate-aware tag-expr as a pure tag-read borrow; both are exact.
  These are the SAME obligation (recognize the new lowering shape as the same pure borrow)
  in the two `(getField t 0)`-keyed RC predicates. The PROPOSAL's §3c′ should name both.
- **Why it didn't show in the fixed-point gate:** no compiler type is immediate-eligible
  (census Finding 1), so the compiler's own matches never produce the tag-expr — the
  classification flip can't happen on self-compile. 100% of this hazard lives on the
  external fixture, which is exactly why the leak-arm fixture (heaptrack/interposer flat) is
  load-bearing and the fixed point is blind to it. The meta-finding (T15's "fixed point
  proves self-hosting not general correctness") repeats here, sharpened: a NON-eligible-on-
  self representation change is INVISIBLE to every self-compile gate.
- **Backstop owed:** reverting EITHER recognizer (scrIsTagReadOnly or the paramEscapesFix
  TSwitch skip) must make `churn_consume` leak under the interposer — two fire-on-fault
  backstops, pinning both as live boundaries.

## Could there be a FOURTH site? — the full sweep (done)

Don't trust "two is the set" any more than "one was." Swept every `TSwitch`-scrutinee
walker and `(TGetField (TVar _) 0)` special-caser. The question per predicate: does the
immediate-tag-expr `(if (iand t 1) (ishr t 1) (getField t 0))` — which holds `t` as a bare
TVar three times, vs once-inside-a-getField — change the predicate's answer in a
soundness/leak/correctness-relevant way?

| predicate | scr's role | effect of the new shape | verdict |
|---|---|---|---|
| `paramEscapesFix` (TSwitch) | escape classification (borrow vs owned) | bare TVar → escape → **flips consumer borrow→owned** | **FIXED** (this finding) |
| `scrIsTagReadOnly` | T16k site-3 drop placement | shape ≠ bare getField → 0 → **drop stops firing** | **FIXED** (§3c′) |
| `countVarUses` | only consumed via `gateBArgOk`, counting the consume-transfer **arg** | inflates the count of the SCRUTINEE name; the counted arg is the recursive tail `t`, never the scrutinee | SAFE — structural: transmute consumes the tail accessor, not the matched value (confirmed: reuse_mapinc transmutes, flat) |
| `usedBelow` | boolean "name appears below" | TVar present in scr either way → 1 | SAFE (1 pre and post) |
| `placeDeadDrop` (:4961, param-drop sibling of placeDeadDropPT) | T16i param-drop placement | gates only on `(usedBelow scr)`; has NO `scrIsTagReadOnly` special-case to descend past the tag-read, so it conservatively stops without dropping in BOTH regimes | SAFE — and it's the highest-stakes possible miss (drop-placement, the literal sibling of the fixed fn). Inert for the RIGHT reason: `placeDeadDropPT` needed the fix because it DESCENDS past the borrow; `placeDeadDrop` never descends, so R1 can't break it. (Flagged by the audit re-fire; checked specifically.) |
| `tailPassedToBorrowOnly` | gates `usedBelow(scr)==0` | scr always uses the name (bare getField did too) → 0 | SAFE (0 pre and post) |
| `gateBInBody` | TCall-shape walk, recurses scr | bare TVar hits the `(TVar _ _) → 1` arm | SAFE |
| `consumedByTransmute` | ior over consume-transfer calls in scr | tag-expr has no TCall → contributes 0 | SAFE |
| `collectFreeVars` / `collectRefs` / `collectLambdas` / `collectTFnRefs` | free-var / ref collection | `t` is free/referenced either way → same set | SAFE |
| `crwTerm` (TSwitch) | rewrite pass, rebuilds the node | copies scr faithfully | SAFE (structural) |
| `tcSwitch`, `emitValueSwitch`, `emitTailSwitch` | typecheck / emit | the `TIf` tag-expr is well-typed i64 and emits as a branch | SAFE (build + run confirm) |

**Verdict: exactly TWO predicates flip — the borrow/escape-classification pair
(`paramEscapesFix` + `scrIsTagReadOnly`). Both fixed, both via the SAME exact-shape
recognizer (`isImmediateTagExpr`). Every other walker is structurally inert to the shape
change.** The §3c′ obligation is therefore precisely "two borrow-classification predicates,"
not one — and the empirical backstop (churn flat / reuse transmuting) plus the structural
argument above close the sweep. No third flip exists.
