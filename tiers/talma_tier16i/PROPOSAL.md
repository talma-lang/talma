# T16I proposal: param-drop (eighth attempt — first on a complete ownership signal)

A callee drops a parameter it **owns**, on a path where the param is **dead and
does not escape**. This completes RC-for-params — the nominal milestone of the
Perceus/RC arc. param-drop was refuted seven times (T16e ×1, T16g ×1, and the
five arc-regraphs before), every time because it rode an ownership signal that
was one short of complete. T16h's borrow fixpoint produced the first
per-call-site-complete signal; this tier consumes it for the drop.

> **One feature:** in `crwDefns`, after the body rewrite, drop param `p` of the
> defn iff (1) `tyIsDropTracked(p)`, (2) `calleeParamEscapes(borrows, self, j)
> == 1` (the fixpoint proved the callee OWNS `p`, not a borrow-through-a-call),
> and (3) `placeDeadDrop` finds a dead-not-escaping value-emittable sub-position.
> Reuses C's `placeDeadDrop`/`usedBelow`/`valueEmittable` unchanged. No new gate,
> no new RC fn, no new analysis, no emit change.

> **Decisions against current state.** Decided against T16h (`tier16h-frozen`,
> 5b2ebbd): the borrow fixpoint + `calleeParamEscapes` ownership signal, scheme
> (a) owned-args, C's dead-path placement, the single `tyIsDropTracked` gate.
> All injection in crwTerm; emit stays type-free
> ([[project-t15-rc-injection-architecture]]). param-drop is a crwDefns post-pass
> reusing C's placement, gated by the fixpoint signal.

> **Bug vs limitation.** Heap params arrived owned-but-never-dropped since T15 (a
> sound leak). param-drop reclaims the *owned, dead, value-emittable* subset;
> the rest stays the characterized leak regime. Framed as the milestone closing,
> not a defect.

---

## 0. Why this attempt is different, and the pre-flight that confirmed it (fired)

The prior seven refutations ([[feedback-verify-inc-before-drop]]) all reduce to:
param-drop rode the *current* ownership refinement when it needed the *next,
per-call-site-complete* one. arg-inc made the **caller** own (T16e); borrow-
inference's `paramEscapes` was caller-blind and conservative-to-borrow — wrong
bias for the callee-ownership question (T16g). **T16h's fixpoint is the first
complete signal.** But the signal was verified for the *elision* decision; "sound
for elision" ≠ "sound under a drop" is exactly the prose-true/accounting-false
gap that bit eight times. So I verified the **drop** with fired instruments
before scoping:

- **(a) fresh-owned caller** (`drop_owned`/`gFresh`): passes a fresh `(mk 7)`, no
  inc, callee owns it directly; param-drop on the dead branch reclaims it. Clean.
- **(b) borrow caller** (`drop_owned`/`gBorrow`): `b` live after the call →
  scheme (a) incs it (rc 2); the callee owns the +1 ref and param-drops it (rc
  2→1); the caller's scope-end binding-drop consumes the *caller's* count (rc
  1→0). **Two drops, two references** — the inc created the callee's, the binding
  owns the caller's. Balanced. Both forms together: **exit 106**, clean.
- **(c) borrow-classified param NOT dropped** (`loopborrow`): a borrow-through-a-
  call param (read via `rd` + tail-recursion) is `==0` → excluded; clean exit 7.

The per-caller-form balance (b) is the load-bearing accounting the prompt
demanded: the caller-binding-drop and the callee-param-drop are **different
references**, proven by the clean 106 across both caller forms.

---

## 1. The drop rule (substrate-verified, drop-sound not just elision-sound)

### 1.1 Drop p iff owned AND dead-not-escaping

`paramDropOwned` folds over the defn's params; for each:
- **`tyIsDropTracked(pTy p) == 0`** → skip (non-heap param carries no refcount).
- **`calleeParamEscapes(borrows, selfNp, selfNl, j) == 0`** → **EXCLUDE** (the
  fixpoint proved the callee *borrows* p — a borrow-through-a-call it now sees;
  the caller owns p; dropping it is the recurring UAF). This is the
  eighth-attempt guard.
- **`== 1`** (owned) → `placeDeadDrop (pNp p) (pNl p) (pTy p) body` — inject the
  drop only where p is totally absent (`usedBelow == 0`) and value-emittable (no
  tail call). C's machinery, unchanged, applied to the param binding-site.

### 1.2 Why `==1` is a sound DROP license (not just elision)

`calleeParamEscapes == 1` means the callee body escapes p on some path — and
under the fixpoint + scheme (a), **every caller gives the callee an owned
reference**: a fresh-owned caller passes an owned value (no inc), a borrow caller
incs under scheme (a). This is the T16h per-call-site-completeness, now verified
to license a *drop* (§0 (a)(b), exit 106), not only an elision. param-drop drops
on a path where p is **dead** (placeDeadDrop's absence) — so the owned reference
is consumed by nothing else there; the drop is the sole release. On p's *escape*
paths (where it's live) placeDeadDrop does not fire (p is present). Verified:
`pd_fires2` drops on the dead leaf branch (exit 99), not the retain branch.

### 1.3 The value-emittable guard (inherited from C, load-bearing here)

A drop can only wrap a **value-emittable** node (no tail call in tail position —
the frame must survive to run the drop before returning). `pd_fires` (dead branch
is a tail-call `(mk 99)`) gets **no drop** — correctly suppressed; `pd_fires2`
(dead branch is a literal leaf) gets the drop. So param-drop fires on owned dead
params whose dead path is value-emittable; an owned param dead only on a
tail-call path stays a leak (sound, as T15/C).

### 1.4 Classification stability (the injected drop does not break the fixpoint)

param-drop injects drops *after* the fixpoint computed signatures on the original
bodies. Concern: does injecting a drop change a param's classification? No: an
owned param is `==1` because it escapes on a **live** path; the injected drop
lands only on a **dead** path (placeDeadDrop's absence condition), adding no
escape on a live path — and the drop is itself a consuming call, keeping the
param escape-classified. So re-running the fixpoint on the post-drop body keeps
`==1`. **The self-host fixed-point is the empirical confirmation** (gate 8: the
compiler compiles its own param-drop-injected source to a fixed point).

---

## 2. The change (a crwDefns post-pass)

`paramDropOwned ((params) (i) (n) (selfNp) (selfNl) (body) (borrows))`: the fold
above. `crwDefns` calls it on `newBody0` (the RC-rewritten body) with the defn's
own `(np,nl)` and the converged `borrows` table, producing the param-dropped
`newBody`. That is the entire change — ~41 lines, no new analysis (reuses the
fixpoint signal and C's placement). Emit unchanged; `frozen.clif` stays T16h's.

### 2.1 §1.6 imperative-shell diagnostic

param-drop adds drop *calls* via crwTerm/placeDeadDrop (sanctioned shell); it
introduces **no new mutable structure** (it reads the existing `borrows` table,
calls the existing placeDeadDrop). Mutate-in-place density holds steady — debt
not increased, per the §1.6 commitment.

---

## 3. Self-hosting and the soundness bar (§4.2 / arc standard)

`talma_tier16i/check-step.sh`, 27 gates:

- **Fixed-point holds** (gate 8) at **544747 bytes** (T16h 542953; +1794 from the
  `paramDropOwned` code). The eighth attempt's foundation is sound — self-host,
  where the prior attempts broke.
- **All standing gates green**, including the T16e/g UAF baselines: 13b
  (retain-not-dropped), 14c (alias_paramdrop → 14), borrow elision (15), fixpoint
  (16) — param-drop re-broke none.
- **New fire-on-fault (gate 17, parent T16h vs child T16I):**
  - (17a) **param-drop fires**: an owned param dead on a value-emittable branch
    is dropped (parent f() no drop → child f() drops, structural), exit 99 — the
    reclamation moved.
  - (17b) **borrow param NOT dropped** (the eighth-attempt UAF guard): a
    borrow-through-a-call param is excluded (child loopB() no drop), clean exit 7
    (170/177 would mean a caller-owned param was dropped).

### 3.1 Honest reclamation delta

**param-drop fires on NOTHING in the self-compile** (23 → 23 drop call sites; cA
== cB). The compiler's owned params rarely have a value-emittable dead branch —
owned params escape on their value paths, and dead branches tend to be tail-calls
(suppressed by §1.3). The feature is **real** (gate 17a fires on a constructed
program) but **vacuous on this compiler**, exactly as the prompt anticipated and
as T16c's dead-path drop was modest. **The milestone is RC-for-params CLOSED
soundly** — the owned-dead-value-emittable subset is now reclaimed wherever it
arises — not a self-compile reclamation number. Named, not hidden: the residual
leaks (owned params dead only on tail-call paths; borrow params by design; the
donation regime) are the characterized non-balancing set, unchanged.

---

## 4. The arc milestone (what RC-for-params closing means)

With closure-record drop (A), caller-side dead-path drop (C), arg-inc, borrow-
inference, the fixpoint, and now param-drop, the tracked-set lifecycle closes for
the params the analysis proves owned-and-dead. The remaining open work is
**Perceus reuse** (rides the same fixpoint ownership analysis; constructed-program
dogfood per the inherited finding) and **capture-recurse** (the layout change) —
both out of scope here.

---

## 5. Enumeration extension (RC_INJECTION_ENUMERATION.md)

Reviewed before injection lands. Adds: the param-drop rule (owned `==1` AND
dead-not-escaping value-emittable, reusing C's placeDeadDrop); the borrow-class
(`==0`) exclusion as the eighth-attempt UAF guard; the per-caller-form balance
(caller-binding-drop vs callee-param-drop are different references, verified exit
106); the value-emittable guard (owned param dead on a tail-call path stays a
leak); classification stability under injection; and the honest delta (vacuous on
self-compile, real on constructed programs).

---

## 6. Scope boundaries (sharp)

- **param-drop only** — dropping owned (`==1`) dead-not-escaping value-emittable
  params. Reuses C's placement and the fixpoint signal; adds no analysis.
- **NOT Perceus reuse** (rides the same ownership analysis; separate tier;
  constructed-program dogfood).
- **NOT** capture-recurse (the layout change).
- Conservative: drop only on the proven-owned-AND-dead conjunction; never on a
  guess. Worst case (the self-compile) it reclaims nothing — still sound, still
  self-hosts.

---

## 7. Discipline / freeze criteria

- One feature (param-drop for owned dead params); ~41-line diff (one fold + the
  hook), reusing C's placement and the fixpoint signal.
- `tools/check.py` + two-build gate after every save — green.
- Dogfood: the compiler's own owned dead params now drop where they arise
  (vacuous here, §3.1); fixed-point holds after.
- `frozen.clif` stays T16h's (542953) until freeze; immutable `tier16i-frozen`
  tag only once the §3 bar holds.
- No AI-attribution trailer.
- `check-step.sh` repointed at this tier's source + T16h seed (done); step labels
  T16I; gate 17 (param-drop fire-on-fault) added; gates 14/15/16 reframed as
  standing regressions against the T16h parent.

The auditor substrate-audits when it stages — scrutiny: the borrow-class-excluded
guarantee (no eighth-attempt UAF regression — gate 17b, 13b, 14c) and the
per-caller-form drop-balance (caller-binding-drop / callee-param-drop are
different references — §0(b)/§1.2, exit 106), both against fired instruments.
