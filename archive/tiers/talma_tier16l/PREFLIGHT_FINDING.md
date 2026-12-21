# T16L pre-flight — the churn_list close is THREE fired mechanisms, not "borrow-through-a-recursive-call"

**Status: pre-flight, throwaways fired and reverted (source back to clean T16k
copy, byte-identical).** Per the discipline, I probed the actual escape
classification before scoping — and the root cause is different from (and simpler
than) the scoping sentence ("tighten the fixpoint to prove
borrow-through-a-recursive-call on a derived value"). The recursion was never the
problem. Three independent mechanisms compose to close `churn_list`, each
fired-isolated.

## The fired diagnosis (each step an instrument, not reasoning)

### Mechanism 1 — the match scrutinee rebind spuriously escapes the param

`justHead` (non-tail `consH xs`) classifies **borrow** (no arg-inc); `matchHead`
(`match xs` reading the head only, **no recursion**) classifies **escape** (arg-inc
fires); `sumIf` (recurses on `consT(xs)`, **no match**, `if`+accessors) classifies
**borrow**. So:
- **Recursion on the derived tail is ALREADY proven borrow** by the T16h fixpoint
  (the `TGetField`-of-TVar arm returns 0). The auditor's "borrow-through-a-
  recursive-call" was aimed at a mechanism that already works.
- **The escape is the `match` scrutinee rebind.** `match xs` lowers to
  `(tLet g (tVar xs) (tSwitch (getField g 0) ...))`; the bare `(tVar xs)` bound to
  the gensym `g` reads as escape (`paramEscapesFix` line 3542: bare TVar → escape).
  Every `match xs` escape-classifies `xs`, recursion or not.

This is spurious: `g` is a borrow-alias of `xs` (read via `getField`/accessors,
then DROPPED by T16k's scrutinee drop), never retained. **Fix (fired):** in
`paramEscapesFix`'s TLet arm, when `val` is exactly `(tVar np nl)` (a pure rebind),
the name escapes iff the ALIAS `(bnp,bnl)` escapes in the body — recurse on the
alias name, don't count the bare rebind as escape. Self-hosts at strong fixed
point, all gates green. Makes `sumList`/`mapInc` classify borrow.

### Mechanism 2 — the accessor-inc on the recursed tail (the spine)

With Mechanism 1, `sumList` is borrow and the caller frame-drops the head — but a
single `sumList` over a clean N-list frees **exactly 1 node** (the head) regardless
of N; the spine leaks. Cause: `consT` returns `(talmaIncRc (getField p 16))` — it
**incs the tail it returns** (the T15 "borrow-producer returns owned" accessor
contract). In a recursive consumer the tail is tail-moved into the (now borrow)
recursive call, which never drops that inc → every spine node sits at rc 2 (born 1
+ accessor-inc 1), the head's walker cascade decs once to 1, leak.

**Fired proof:** disabling the accessor-inc entirely + Mechanism 1 → a single
`sumList` over an N-list frees **all N+1 nodes** (live_final=0). So eliding the
accessor-inc when the result is borrowed closes the spine. **But globally disabling
it BREAKS the self-host fixed point** — some accessor results are genuinely owned
and need the inc. So the elision must be **surgical: elide the accessor-inc only
where the result flows to a borrow** (the borrow analysis applied to accessor
result-use, the `paramEscapesFix` shape). This is the substantial mechanism.

### Mechanism 3 — site 1 (the construction over-inc), round-3 deferred

With Mechanisms 1+2, a `buildLA`-built churn (cons-in-tail, interiors rc=1) goes
**FULLY FLAT** (102K frees, live_final=0). But the REAL `churn_list.talma` uses
tail-recursive `build` (`(build (k-1) (cons k xs))`), where `cons` is a non-tail
arg of the recursive call → its `xs` arg is inc'd → interiors born rc=2 (site 1,
the round-3 finding). Under M1+M2 the real churn frees the mapInc-output spine
(102K) but the build-input spine leaks (3.18MB). `buildLA` avoids site 1 by
construction (cons-in-tail = move, no inc); the accumulator-passing `build` hits it.

## The composition (fired, exhaustive)

| build form | M1+M2 | result |
|---|---|---|
| `buildLA` (cons-in-tail, interiors rc=1) | applied | **FULLY FLAT** (102K/102K, live_final=0) |
| `build` (accumulator, interiors rc=2, site 1) | applied | mapInc spine reclaims (102K), build spine leaks (site 1) |

So **`churn_list.talma` fully flat = M1 (alias-rebind) + M2 (borrowed-accessor-inc
elision) + M3 (site 1, build's non-tail-cons over-inc).** M1+M2 close the consume
side; M3 closes the construction side. Each is fired-isolated; each is sound only
in its surgical (borrow-analysis-gated) form.

## What this means for scope (the real decision)

The auditor's one-sentence scope ("borrow-through-a-recursive-call on a derived
value") doesn't match the substrate — that path already works. The actual close is
three mechanisms:

1. **M1 — alias-rebind in `paramEscapesFix`** (the match scrutinee). Small, sound,
   fired (strong fixed point + gates). Self-contained. **Could ship alone** but
   delivers only ~1% churn delta (head nodes), because M2 gates the spine.
2. **M2 — borrowed-accessor-inc elision.** The substantial mechanism: elide the
   accessor's `talmaIncRc` when its result flows only to borrow positions (borrow
   analysis on accessor-result-use). Globally-unsound (breaks self-host), so
   surgical. M1+M2 fully close any consume-churn on rc-1-built lists.
3. **M3 — site 1** (round-3): build's accumulator-into-non-tail-cons over-inc.
   Needed for the real `build`; `buildLA` sidesteps it. A construction-side drop
   or an arg-inc-elision-through-non-tail-cons.

**Recommendation:** M1 and M2 are the consume-side pair that the headline gate
(`churn_list` flat) actually needs together — like the T16k site-2+3 pairing, they
co-require (M1 alone is ~1%, M2 needs M1's borrow classification to know what to
elide). M3 is the construction side, separable (and `buildLA`-shaped programs don't
need it). The honest tiering:
- **T16L = M1 + M2** (consume-side: alias-rebind + borrowed-accessor-inc elision),
  gate = churn flat on rc-1-built lists (`buildLA`/combinator shape — the rumil
  shape), fired 102K/0.
- **T16M = M3** (construction-side site 1), gate = accumulator-built churn flat.

OR fold all three if "churn_list.talma exactly flat" is the required headline —
but that's three borrow-analysis-adjacent mechanisms in one freeze (M2 and M3 are
both inc-elisions with UAF-on-over-elision risk), which is the doubled-surface
concern the arc has split on before.

## The inverted soundness direction (the auditor's pin, confirmed)

Both M2 and M3 are **inc elisions** — eliding a NEEDED inc is a UAF (the global
accessor-inc disable broke the self-host fixed point, the fired proof that the inc
is load-bearing somewhere). Conservative-to-escape stays the bias: elide only on
PROVEN borrow, keep the inc when unsure. The freeze bar must fire the UAF
instrument (poison/dec-below-zero) on the elision, not just measure the leak close
— exactly the pin. M1 (alias-rebind) is NOT an elision (it refines a classification
that then gates existing elision/drop), so it carries the standard
conservative-to-escape risk, lower stakes.

## Calibration (firm vs extrapolated)

- **Firm (fired, reverted throwaways):** the escape is the match scrutinee rebind
  (matchHead escapes, sumIf borrows — recursion is not the cause); M1 alias-fix
  makes sumList borrow, self-hosts, gates green; the spine leak is the accessor-inc
  (disabling it + M1 → full spine reclaim); globally disabling the accessor-inc
  breaks the self-host (so M2 must be surgical); M1+M2 make buildLA-churn fully flat
  (102K/0); the real `build` residual is site 1 (M3).
- **Strong but not proof:** "surgical M2 (borrow-gated accessor-inc elision)
  self-hosts and closes the spine without the global unsoundness." I fired the
  global disable (proves the mechanism + that it must be surgical); the surgical
  version is not yet built — that's the T16L implementation.
- **Method:** all measurements are injected drops/incs (finding-1), not source
  simulation. Source reverted to clean T16k, no tag.

Probes in `talma_tier16l/probe_borrowtighten/` (cmp, matchHead, sumIf, sumList
single-N, buildLA-churn flat, mapInc-churn flat; throwaways as `.txt`).
