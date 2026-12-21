# T16K pre-flight (round 5) — site-2+site-3 throwaway: the frame-end drop WORKS and frees structures; the residual churn leak is a SPURIOUS arg-inc (borrow-classification gap), not a missing drop

**Status: site-2 + site-3 throwaway implemented, fired, reverted (git — source back
to clean T16i, byte-identical). Strong fixed point, all standing gates green.**
Proceeding on scope (A) (site 2 + site 3 together), I implemented both and measured
against the churn probe and the soundness baselines. The result is decisive and
locates the remaining leak precisely — it is **not** in this tier's mechanism.

## The throwaway (both sites, sound)

- **Site 2** — `placeDeadDropPT`: a copy of `placeDeadDrop` used ONLY by the
  crwTerm TLet scope-end path (param-drop's `placeDeadDrop` left untouched — params
  are a separate site, round 3). It descends the continuation and injects a
  **pre-tail drop** (`(let _ (buildDropCall ty (tVar)) body)`, off the arg-inc path
  per finding-1) where a let-bound value is dead before a tail call.
- **Site 3** — `scrIsTagReadOnly`: recognizes the match-lowering scrutinee
  `(getField t 0)` as a pure tag-read borrow, letting `placeDeadDropPT` descend the
  switch arms and drop the scrutinee `t` AFTER the arm's field accessors (verified
  placement: in `sumList`, `consH(t); consT(t); talmaDropLst(t)` then the tail call
  — the drop lands post-extraction, correct).

**Sound:** strong fixed point (B's self-emit == A's self-emit, byte-identical —
compiles the whole compiler stably); every standing gate matches clean T16i
(sharing balanced=0/fault=135, mt2 balanced=0/fault=1, factorial 120, hello 0);
the transfer baseline (`passer`→`sink`) unchanged (no double-free).

## What it proved — the frame-end drop frees structures, for the borrow case

Three fired measurements, same list shape, three consumer dispositions:

| consumer | arg-inc'd? | result |
|---|---|---|
| **none** (built, dead, dropped) | no | **FLAT — 51 000 frees, live_final=0, peak=1 list** |
| **direct borrow** (`justHead = consH xs`, no escape) | **no** (fixpoint proves borrow) | **FLAT — 51 000 frees, live_final=0** |
| **recursive** (`sumList`, `headOr0` — recurses on `consT xs`) | **yes** (escape-classified) | leaks — frees=0 |

**The site-2 frame-end drop reaches rc 0 and frees the entire spine whenever the
value is NOT arg-inc'd** (no consumer, or a consumer the borrow fixpoint proves
borrow). The mechanism is correct and complete for the borrow case. This is a real,
fired win — and it directly serves the rumil shape when the combinator borrows.

## Where the residual leak actually is — a spurious arg-inc, not a missing drop

The recursive-consumer leak is fully accounted, fired. In `loop`:
```
v6 = buildLA(50)        ; xs, owned rc=1
v7 = talmaIncRc(v6)     ; arg-inc for sumList — rc 1→2  ← the pin
v9 = sumList(v7, 0)     ; BORROWS xs (scrutinee inc/drop self-balance via site 3)
v10 = talmaDropLst(v6)  ; site-2 frame-end drop — rc 2→1  ← reaches 1, not 0
```
Two references exist (the born ownership + the arg-inc), **one** frame-drop fires →
rc stuck at 1 → leak. The frame-end drop is doing its job (releasing one reference);
the structure doesn't reach 0 because the **arg-inc added a reference that the
borrowing callee never consumes** (it borrows, doesn't drop) and that the single
frame-drop can't also cover.

**The arg-inc is spurious here.** `sumList`/`headOr0` *borrow* their argument (they
read it via accessors; site 3 now balances the scrutinee inc; they don't retain it).
The owner (`loop`) outlives the call and drops after. A borrow with an outliving
owner needs **no inc**. The proof is the `justHead` row above: when the fixpoint
*does* prove borrow (a non-recursive reader), the arg-inc is elided and the list goes
flat. The recursive consumers are escape-**classified** only because the fixpoint
conservatively treats `consT(xs)=t` passed to the recursive call as an escape —
a borrow-through-a-recursive-call the current fixpoint doesn't prove borrow.

## What this means for scope

The fired result splits the original "sites 1+2+3" cleanly:

1. **Site 2 (frame-end drop) + Site 3 (per-arm scrutinee drop): DONE, sound, and
   they free structures** — for every value that is dead-at-frame-end and either
   unconsumed or consumed by a proven-borrow. This is a genuine, measurable,
   destination-relevant tier: it makes the borrow-consumed and unconsumed
   build-and-discard shapes FLAT. **This is shippable as T16k.**
2. **The recursive-consumer residual is NOT a drop-completion gap — it is a
   borrow-inference gap** (a spurious arg-inc on a borrow-through-a-recursive-call
   the fixpoint classifies escape). Closing it is *tightening the borrow fixpoint*
   (prove that a param passed only to borrowing positions — including its own
   recursive call — is borrow, so the arg-inc elides), NOT adding a drop. That is
   the T16f/h borrow-inference machinery, not T16k's frame-end drop.

So the honest `churn_list.talma` story: **T16k (site 2+3) makes it flat IFF the
consumers borrow; `mapInc`/`sumList` as written are escape-classified, so the
headline 1M-flat needs the borrow fixpoint to prove their recursive borrow** — a
borrow-inference refinement, separable from this tier and arguably its own tier
(call it the "borrow-through-recursive-call" tightening, a direct descendant of
T16h's fixpoint).

## Recommendation (routed — the scope call is the user's)

- **Land T16k as site 2 + site 3** (the frame-end drop + per-arm scrutinee drop).
  It is sound (fixed point + gates), and it delivers measurable flatness on the
  unconsumed and borrow-consumed churn shapes (the `box_borrow_tail`,
  `list_unconsumed`, `list_direct_borrow` probes go flat). Freeze gate, measured:
  these shapes reclaim; `churn_list.talma` (recursive `sumList`/`mapInc`) does NOT
  yet go flat — it needs the borrow-fixpoint tightening below.
- **The `churn_list.talma` 1M-flat headline needs a follow-on tier** that tightens
  the borrow fixpoint to prove borrow-through-a-recursive-call (eliding the spurious
  arg-inc). That is borrow-inference work (T16f/h family), not frame-end drop —
  fired-confirmed by the `justHead` flat result (when borrow IS proven, the existing
  arg-inc elision + this tier's frame-drop already make it flat).
- Site 1 (param-into-non-tail-cons in `build`) remains a separate later case
  (round 3).

This keeps each tier one mechanism, fired-verified, and honest about the gate:
T16k's frame-end drop is correct and frees structures; the recursive-consumer
churn needs a borrow-classification tightening, not more dropping.

## Calibration (firm vs extrapolated)

- **Firm (fired, reverted throwaway, strong fixed point, gates green):** site 2 +
  site 3 are sound; they make unconsumed and proven-borrow-consumed lists FLAT
  (51k frees, live_final=0); the recursive-consumer residual is a single spurious
  arg-inc pinning rc at 1, and when the fixpoint proves borrow (`justHead`) the
  list goes flat with no further change. Per-arm scrutinee drop lands
  post-extraction (CLIF-verified).
- **Strong but not proof:** "tightening the fixpoint to prove
  borrow-through-recursive-call closes `churn_list` fully." The `justHead` result
  proves the *shape* of the fix (prove borrow → flat); I have not implemented the
  fixpoint tightening, so the full `churn_list` flat is inferred from the
  component, not yet fired end-to-end.
- **Method:** all measurements are the injected drop (finding-1), not source
  simulation; the throwaway is reverted, source byte-identical to T16i.

Throwaway saved at `probe_dropcompletion/THROWAWAY_site2site3.talma.txt`; the
flat/leak probes at `probe_dropcompletion/list_{unconsumed,direct_borrow}_FLAT.talma`
and `list_{recursive_consumer,sumlist}_LEAK.talma`. Source clean, no tag, no
frozen.clif change.
