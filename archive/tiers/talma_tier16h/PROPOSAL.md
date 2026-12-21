# T16H proposal: borrow-through-a-call fixpoint (Perceus/RC arc)

This tier extends T16f's per-param borrow analysis to a **call-graph fixpoint**:
a param passed only to *borrowing* callees (transitively, through the whole call
graph, including recursion) is itself proven borrow. It carries two jobs:

1. **Leak-reduction beyond T16f's single-pass.** A borrow-through-a-call arg no
   longer needs its inc — reclaiming the over-inc T16f left because it was
   caller-blind (it called `(mkX b)` an escape, unable to see `mkX` borrows `b`).
2. **The per-call-site callee-ownership signal param-drop needs** (the T16g
   finding): the converged signature tells param-drop, per callee param, whether
   the callee *borrows* it (never drop) or *owns* it (droppable when dead). This
   is the first **complete** ownership signal — param-drop kept riding the
   *current* refinement (arg-inc, then borrow-inference) when it needed the
   *next, per-call-site-complete* one. This is it.

> **One feature:** a call-graph borrow-signature fixpoint (`paramEscapesFix`
> iterated to convergence) replacing T16f's single-pass signature, feeding the
> SAME elision point (`crwTermArgs`) and exposing the converged signature as the
> ownership signal. No new gate, no new RC fn, no emit change, no drop-placement
> change.

> **Decisions against current state.** Decided against T16f (`tier16f-frozen`,
> e542dbd): the borrow-signature table + `crwTermArgs` elision, scheme (a)
> owned-args, the single `tyIsDropTracked` gate. All injection stays in crwTerm;
> emit stays type-free ([[project-t15-rc-injection-architecture]]). The fixpoint
> is a bigger *precompute* (iterate-to-convergence over the call graph) feeding
> the unchanged elision. T16g (param-drop) produced a finding, no tag — this
> tier supplies the signal that refutation said was missing.

---

## 0. Settled from substrate, against fired instruments (eight corrections in)

Per [[feedback-verify-inc-before-drop]], I verified every ownership claim with a
fired instrument — and the discipline caught a real bug mid-implementation (§2).

**The inherited Perceus-dogfood claim, re-confirmed (fired):** T16f's
`probe/rewrite_borrows.talma` already showed rewrite passes borrow their inputs;
the fixpoint does not change that (it reclaims *incs*, not reuse). Perceus's
dogfood remains a constructed program — next tier's concern.

**The convergence bias verified (fired):** optimistic-borrow start, monotone
weakening to escape. A genuine escape forces escape even through recursion
(`probe/rec_escape.talma`: a recursive param returned on the base case stays
escape, inc kept, exit 7 — the cycle does NOT spuriously prove borrow). The
T16g refuting shape (`probe/nameshape.talma`: borrow-through-a-borrowing-call +
tail-recursion) converges to **borrow** (T16f inc=1 → T16H inc=0, clean) — the
test the tier exists to pass.

---

## 1. The fixpoint (substrate-verified, not assumed)

### 1.1 `paramEscapesFix` — the call-graph-aware escape predicate

Identical to T16f's `paramEscapes` (bare-TVar use / store / tuple / capture /
return → escape; direct `(TGetField (TVar p) _)` → borrow) **except the
call-arg arms**: a param passed as arg `j` to a *known* callee `C` escapes iff
`C`'s param `j` escapes (consulting the current signature table), instead of
T16f's blanket "any call-arg escapes". This holds for **both TCall and
TTailCall** — the tail-call "move" disposition is about inc-at-pass, NOT about
whether the value escapes the current frame; a value tail-passed to a *borrowing*
callee does not escape (verified: `useBox=(mkX b)` borrows `b`; `useBox=(idBox
b)` escapes `b` because `idBox` returns its arg — `probe/tail_returns_arg.talma`).
Indirect/extern/unknown callees stay escape (no signature → conservative).

### 1.2 Convergence — greatest fixpoint, optimistic start

Masks start all-0 (borrow); each iteration recomputes every param's bit and can
only flip 0→1 (escape) as evidence forces (`fixUpdateMask` ORs the new bit into
the old — monotone). Termination: finite bits, monotone, so it reaches a fixed
point in at most (total params) iterations (a generous guard cap backstops).
**Recursion/mutual-recursion converge correctly:** a self/mutually-recursive
borrow that no escape evidence forces STAYS borrow (the whole point); a recursive
escape is forced to escape by its escape occurrence and propagates around the
cycle (verified `rec_escape`). Conservative-at-convergence = escape: an unknown
callee forces escape, never a borrow guess.

### 1.3 Soundness direction (the hard invariant)

**Prove-borrow only on complete evidence; default escape.** A 0 bit at
convergence = "borrow proven on complete call-graph evidence" → elide the inc
AND signal param-drop "never drop". A 1 bit = "escapes or unproven" → keep the
inc, callee owns. Misproving borrow → elided inc → UAF (severe); missing a
borrow → kept inc → leak (sound). The optimistic start is sound **only because
the iteration runs to convergence** — a temporarily-borrow param that should
escape gets corrected before the table is used. Verified: all escape forms
(return / store / tuple / capture / tail-to-returning-callee / recursive-escape)
stay escape at convergence.

---

## 2. The bug the discipline caught (recorded, per the arc's texture)

First implementation **self-host-broke gate 14c** (`alias_paramdrop` → 177
double-free): the fixpoint mis-classified synthesized drop-walkers
(`talmaDropBox`) as **borrow**, so `consumeBox`'s `(talmaDropBox b)` elided its
inc → two callee-drops of an un-inc'd box → double-free.

**Root cause (fired-instrument-traced):** `fixUpdateMask` skipped params failing
`tyIsDropTracked` — and a walker declares its param `(p i64)` (Long, under the
T10b2b bridge), so `talmaDropBox`'s param was never recomputed and stayed at the
optimistic borrow default. `talmaDropBox` actually **returns `p`** (escape) — the
analysis would have caught it, but the skip prevented the computation.

**Fix:** compute the escape bit for **every** param regardless of declared type.
A callee's param-escape is a property of the *body*; the declared type lies
under the Long-bridge. The `tyIsDropTracked` gate belongs at the **caller's
elision** (`incIfBorrow` already applies it), NOT at signature construction. With
the fix, `talmaDropBox`'s param correctly converges to escape; `alias_paramdrop`
→ 14 (sound). This is the same prose-true/accounting-false trap class as the
arc's seven prior corrections, caught by the fired gate, not reasoning.

---

## 3. The change (a crwTerm-adjacent precompute refinement)

- `paramEscapesFix` + `paramEscapesFixArgs`/`paramEscapesFixArgsAny`/
  `paramEscapesFixCases`: the call-graph-aware escape predicate (§1.1).
- `calleeParamEscapes(sigs, C, j)`: the signature lookup (escape default for
  unknown callees) — also THE ownership signal exposed for param-drop (§5).
- `buildBorrowSigsZero` + `zeroMask`: optimistic all-borrow init.
- `fixIterate` + `fixUpdateMask` + `fixConverge` + `buildBorrowSigsFix`: the
  iterate-to-convergence driver.
- `captureRewriteDefns` calls `buildBorrowSigsFix` (was T16f's single-pass
  `buildBorrowSigs`); the elision point (`crwTermArgs`) is **unchanged** — it
  still consults `calleeParamEscapes` via the mask.
- **Removed** T16f's now-superseded single-pass `paramEscapes` / `buildBorrowSigs`
  / `buildEscapeMask` (the fixpoint is strictly more precise at the same point).

Net ~202 lines (a call-graph fixpoint; bounded by the iterate-over-defns shape,
not CFG dataflow). Emit stays type-free; the fixpoint is a precompute over the
original bodies, exactly like T16f's table but iterated.

---

## 4. Self-hosting and the soundness bar (§4.2 / arc standard)

`talma_tier16h/check-step.sh`, 25 gates:

- **Fixed-point holds** (gate 8) at **542953 bytes** (T16f 542731 — the fixpoint
  *code* enlarges the compiler, but the RC injection is much leaner; net ≈flat).
- **All standing gates green**: external (9/9b), sharing (10), MT-2 (11), closure
  sharing (12), C dead-path (13), arg-inc regressions (14a/b/c — including the
  `alias_paramdrop` double-free guard, now 14 after the §2 fix), borrow-inference
  regressions (15a/b/c — borrow elision / escape-kept / reclamation all hold).
- **New fire-on-fault (gate 16, parent T16f vs child T16H):**
  - (16a) **borrow-through-a-call reclamation**: `loop`'s `b` (borrowed through
    `rd` + tail-recursion) — parent incs (caller-blind), child elides
    (structural), clean. The new reclamation moved.
  - (16b) **recursive-escape stays escape** (convergence soundness): a returned
    recursive param keeps its inc, clean (the cycle doesn't over-optimize).
- **Reclamation delta (honest):** **252 → 124 inc call sites** in the self-emit
  (−51% beyond T16f; −84% from T16d's 785). The borrow-through-a-call over-inc
  is substantially reclaimed. What remains: genuine escapes (returned/stored/
  transferred), and params through indirect/unknown callees (conservative).

---

## 5. The ownership signal exposed for param-drop (verified per-call-site-complete)

The converged signature **IS** the per-call-site-complete callee-ownership
signal param-drop has been one-short-of seven times:

- `calleeParamEscapes(sigs, C, j) == 0` ⟹ callee `C` **borrows** param `j` ⟹
  param-drop must **NOT** drop it (dropping a borrowed param double-frees — the
  T16e/T16g UAF).
- `calleeParamEscapes(sigs, C, j) == 1` ⟹ callee **owns** param `j` ⟹
  droppable where dead-and-not-escaping.

**Verified per-call-site-complete (fired, `probe/ownsig.talma`):** an
escape-classified param receives an owned reference from **every** caller form —
a fresh-owned caller passes an owned value (no inc, `g1` inc=0); a borrow caller
incs it under scheme (a) (`g2` inc=1). A simulated param-drop on the dead branch
soundly consumes the owned ref in both (exit 106). The fixpoint made caller
behavior **uniform** (every caller acts on the same signature), which is exactly
what makes the signal complete — the gap the T16g finding identified
(escape-classification ≠ ownership, because a caller might tail-move a borrow
without inc) is closed: under the fixpoint a param that any caller borrows is
*classified* borrow (signal 0, not dropped), so the only params signalled
owned (1) are those owned at all call sites.

**param-drop (the following tier) rides this verified signal**, not an assumed
one — the arc's discipline applied to my own output.

---

## 6. Enumeration extension (RC_INJECTION_ENUMERATION.md)

Reviewed before injection lands. Adds: the call-graph fixpoint (lattice =
per-param borrow/escape bits; optimistic-borrow start, monotone-to-escape;
convergence over recursion); the call-arg rule (escape iff callee param escapes,
both tail and non-tail; the tail-move-is-inc-disposition-not-escape distinction);
the every-param-computed rule (the §2 bug: declared type lies under the bridge,
escape is a body property, the tyIsDropTracked gate belongs at the caller);
conservative-at-convergence = escape; and the ownership signal exposed for
param-drop (verified per-call-site-complete).

---

## 7. Scope boundaries (sharp)

- **The fixpoint + its arg-inc elision + exposing the ownership signal.**
- **NOT param-drop** (the following tier — rides the signal, verified when it
  lands).
- **NOT Perceus reuse** (the tier after; constructed-program dogfood).
- **NOT** capture-recurse.
- Conservative-at-convergence: never prove-borrow on insufficient evidence.

---

## 8. Discipline / freeze criteria

- One feature (the fixpoint + elision + signal); ~202-line diff, bounded by the
  iterate-over-defns shape.
- `tools/check.py` + two-build gate after every save — green.
- Dogfood: the compiler's own borrow-through-a-call arg-passes shed their inc
  (252→124); fixed-point holds after.
- `frozen.clif` stays T16f's (542731) until freeze; immutable `tier16h-frozen`
  tag only once the §4 bar holds.
- No AI-attribution trailer.
- `check-step.sh` repointed at this tier's source + T16f seed (done); step labels
  set to T16H (the stale "T16D"/"T16F" strings from prior copies fixed); gate 16
  (fixpoint fire-on-fault) added; gates 14/15 reframed as standing regression
  checks against the T16f parent.

The auditor substrate-audits when it stages — scrutiny: the convergence bias
(prove-borrow only on complete evidence, §1.3), termination over the
mutually-recursive elab/tc family (it self-hosts, §4), the §2 every-param-
computed fix (no walker-class param mis-proven borrow), and the per-call-site-
completeness of the ownership signal (§5) — so param-drop's eighth attempt
finally rides a verified signal.
