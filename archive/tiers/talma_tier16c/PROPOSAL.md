# T16C proposal: caller-side dead-path drop (Perceus/RC arc, tier C)

T16C is the **last-use** tier of the Perceus/RC arc — but re-derived
three times during scoping (each against verified substrate) down to its
sound core: **caller-side dead-path drop**.

> **One feature:** place a drop where a tracked heap binding is **totally
> absent** on a branch — no occurrence anywhere on the arm (no use, no
> call-arg, no return) — reclaiming the inTail-suppressed leak T15 leaves
> on the non-tail branches of tail-position bodies. The drop is a **single
> owner dropping a value that never left its frame on that branch**: if the
> name doesn't appear, nothing could have retained, escaped, or transferred
> it, so the drop is the one and only release.

This is sound **without** arg-inc (verified, §1.4) and needs **zero
knowledge of callee retain-vs-borrow behavior** (the wall every prior
finding hit) precisely because total absence means the value never entered
any callee on that path. It reclaims the genuinely-dead-branch leak T15
leaves, and subsumes the §5-deferred transparent-recurse and precise-tail
refinements (all three are "drop where the value is actually dead").
The predicate is a single structural one — `¬usedBelow(arm)` — not the
three-part transfer-aware condition an earlier draft proposed (§0 finding 5
records why that was unsound).

> **Decisions against current state.** Decided against T16a
> (`tier16a-frozen`, 825b7fb): single-allocation RC, DataType + closure-
> record tracking, the owned-reference convention, `tyIsDropTracked` the
> single gate. T15's RC-injection architecture is the anchor — **all
> injection in crwTerm, emit stays type-free** ([[project-t15-rc-injection-architecture]]).
> C is a crwTerm placement change; it adds no inc, no gate change, no emit
> type-dependence.
>
> **Bug vs limitation.** The leaks C reclaims are T15 stage-of-development
> limitations (inTail over-suppression), framed as the deferred placement
> work landing now — not defects.

---

## 0. How this tier reached its scope (six substrate findings, all verified)

Scoping C surfaced six findings against source/runtime, each narrowing the
tier (and one — finding 6 — a pre-existing bug surfaced as a by-product).
They are the spine of the design, so they lead:

1. **Param-drop (B) is not standalone and does not ride C** (prior tier,
   relayed). Its binding-site (the function body) is always tail-position;
   a sound param-drop needs tail-leaf placement, which looked like C's job.
2. **Param-drop requires arg-inc, not C** (verified, fired instrument).
   `incIfBorrow` fires at exactly one site — the TLet binding (3624) —
   **never at arg-pass** (`crwTermArgs`, 3745, only sets inTail=0). Args
   are never inc'd. A callee that drops its param assumes an ownership the
   un-inc'd caller never transferred: a value aliased to N param-dropping
   callees gives N drops of rc=1 → double-free. **Verified: a param-
   dropping callee called twice on the same un-inc'd box exits 170 =
   0xAA**, the poison byte — a use-after-free caught by the poison
   instrument. So param-drop depends on arg-inc (a separate deferred
   feature), not on C.
3. **C is caller-side dead-path drop only** (verified sound). A *caller*
   dropping a value on a branch where it is dead is one owner's one drop —
   sound with no arg-inc. **Verified: the `pick`/dead-branch shape exits
   42 (dead-branch drops) / 7 (transfer branch suppressed), both clean.**
4. **T15's existing inTail=0 scope-end drop is transfer-blind — a latent
   UAF already frozen in T15** (verified in IR). T15 drops a heap binding
   at scope-end whenever `inTail=0 ∧ tracked ∧ not-_ ∧ ¬tailEscapes`, and
   `tailEscapes` only checks tail-leaf-reach — a TCall-arg occurrence
   returns 0. So T15 already emits `call useBox(v2); call talmaDropBox(v2)`
   (verified: function `f`, exit 10 clean **only because `useBox` borrows,
   doesn't drop**). Sound today by mutual absence; a double-free the
   instant arg-inc or param-drop lands. **C does not fix this** (ruling:
   purely additive); it records it as a precondition the arg-inc tier
   inherits (§4), and C's *own* new drops are absence-gated (§1.3) so C
   adds no new instance of the hazard.

5. **"Dead-but-passed-to-a-non-tail-call" is NOT drop-safe — retain-vs-
   borrow is undeterminable from call position** (verified, fired
   instrument). An earlier draft's three-part condition (¬used ∧ ¬escape ∧
   ¬tail-transfer) permitted dropping a value that was passed to a *non-
   tail* call as an arg, on the theory that non-tail callees borrow. **That
   is false:** `listPush` (981) does `storeI64 x` into the list it returns
   — it **retains** its arg; so do `caseCell`, every constructor/container-
   store. `useBox` borrows, `listPush` retains, **both non-tail** — call
   position does not tell them apart. **Verified: a box stored into a cell
   (retain) then dropped per the three-part condition, then read back via
   the cell, exits 170 = 0xAA** (poison-UAF). The three-part condition
   smuggled the unverified arg-inc model back in one level deeper — exactly
   what [[feedback-verify-inc-before-drop]] names. **The sound predicate is
   total absence alone:** drop `b` on an arm only where `b` does not occur
   anywhere on it (`¬usedBelow`). Absence subsumes ¬escape and ¬transfer
   and ¬retain — if the name never appears, nothing on that branch could
   have done anything with it. `escapesBranch` and the tail-transfer spine-
   walk collapse out; C is one structural predicate, no retain-analysis.
   (Verified the survivor: `pick`/42-arm where `b` is totally absent drops
   clean, exit 42.)

6. **Nested lambda-in-lambda capture-through is broken in frozen T16a — a
   pre-existing bug, out of C's scope, surfaced while verifying `usedBelow`'s
   TLambda handling** (verified in IR). A value captured by an *inner*
   lambda nested in an *outer* lambda emits an invalid vid: the outer
   lambda's closure construction does `store.i64 v-1, v3+16` (`v-1` is not
   a real vid) — the capture-through doesn't thread. Single-level capture
   works (exit 7, no `v-1`); nested produces malformed CLIF that doesn't
   link. Consistent with `collectFreeVars`'s deliberate nested-TLambda skip
   (3830, T13 "doesn't exercise nested lambdas") — the compiler self-hosts
   because its own source has no nested-capture-through. **Not C's to fix**
   (it predates C; C adds no nested lambdas). Recorded for whichever tier
   surfaces nested closures. C's `usedBelow` recurses lambda bodies (§2.1),
   so it over-detects safely even on the unsupported nested case (a leak,
   never a UAF).

**Calibration ([[feedback-verify-inc-before-drop]]):** six findings, one
wall — **anything beyond "value totally absent on this branch" needs callee
retain/borrow knowledge, which needs arg-inc.** The whole RC scheme is
balanced by *mutual absence* (values passed to calls are neither inc'd nor
soundly dropped; donation parks them at rc≥1). C's sound-without-arg-inc
scope IS the totally-absent-branch case — narrower than any of us first
framed, provably sound, and still real (it's the dead-branch leak T15's
inTail suppression leaves).

---

## 1. Substrate audit (against T16a)

### 1.1 What T15 places today, and the leak C targets

`crwTerm`'s TLet arm (3621–3637): a tracked, non-`_`, non-tail-escaping
binding gets a `wrapScopeEndDrop` **only when `inTail=0`** (3631). When
`inTail=1` — which includes **every function body** (`crwDefns` passes
inTail=1, 3480) and every tail-position let-body — the drop is suppressed
entirely (RC_INJECTION_ENUMERATION §4 case C). That suppression is total:
a binding dead on a *non-tail branch* of a tail-position body never drops.

`pick` (verified): `(let b (mk 7) (if c (useBox b) 42))` as a function
body. `b` is tail-position (inTail=1) → T15 suppresses its drop. On the
`useBox b` branch, `b` transfers (tail-emitted call). On the `42` branch,
**`b` is dead and leaks** — this is C's target.

### 1.2 The placement C adds

On a branch arm where the binding is **totally absent** — `¬usedBelow(arm)`,
i.e. the name does not occur anywhere on that arm — wrap the arm's value
with a drop: `(let __t arm (let _ (drop b) (tVar __t)))` — the same
`wrapScopeEndDrop` shape, applied to the **branch arm** instead of the
whole let-body.

This is placeable even under inTail=1 **because the branch arm is a
value-returning leaf, not a tail call**: §5's precise-tail note already
established a tail-position *leaf* body is drop-placeable (the verifier
error only arises wrapping a tail-CALL / noreturn arm). The `42` arm is
`emitTailLeaf` (literal → emit value → return) — a drop can run before that
return. **Verified the mechanism assembles:** `call drop; return v` and
`call drop; return_call` are both valid CLIF (hand-CLIF probe, assembled
clean).

### 1.3 The total-absence condition (the no-double-free core)

C drops `b` on an arm **iff `b` does not occur anywhere on that arm**
(`¬usedBelow(arm, np, nl)`). That single predicate is the whole guarantee:

- It subsumes **¬escape** (a value that never appears can't be the arm's
  result), **¬tail-transfer** (can't reach a tail-callee arg), and
  **¬retain** (can't be stored into any container) — all three are special
  cases of "the name appears."
- It requires **zero knowledge of callee behavior.** Finding 5 verified
  that retain-vs-borrow is undeterminable from call position (`listPush`
  retains, `useBox` borrows, both non-tail), so any condition that permits
  "dead-but-passed-to-a-call" is unsound (drops a retained value → UAF,
  exit 170). Total absence sidesteps this entirely: if `b` entered no
  callee on this arm, no callee retained it.

So C drops `b` on an arm precisely when `b` was **bound before the branch
but is unused on this arm** — the value lives into the branch point, then
this arm doesn't touch it. The other arm(s) may use it; that's fine, each
arm is analyzed independently (the value is dropped only on arms where it's
absent). The classic shape: `(let b (mk 7) (if c (useBox b) 42))` — `b`
present on the `useBox` arm (no drop), absent on the `42` arm (drop).

### 1.4 Why sound without arg-inc (verified)

C's drop is **one owner dropping a value that never left its frame on this
arm**. Because `b` is absent on the arm, nothing on the arm used it,
returned it, transferred it to a tail-callee, or retained it into a
container — the binding is the sole live holder, at whatever rc it was born
(rc=1 fresh ctor / owned ref). Dropping it brings rc 1→0 → free, with no
second holder to dangle. Verified two directions: total-absence arm drops
clean (`pick`/42, exit 42); the **un**sound alternative — dropping a value
retained into a container — UAFs (exit 170, finding 5). The boundary
between them is exactly `usedBelow`.

### 1.5 The occurrence-walk shape already exists

`collectFreeVars` (3783) is the structural Term-tree walk C mirrors for
"does this arm use/transfer this name": it already covers every Term tag,
recursing TLet/TIf/TSwitch/TCall/args/etc. and matching TVar by name. C's
"dead below this point on this branch" is a specialization of that shape —
a recursive predicate, **not** CFG dataflow.

---

## 2. The change (a crwTerm placement refinement)

### 2.1 The one predicate

A single new pure predicate `usedBelow(term, np, nl) → 1/0` — mirrors
`collectFreeVars`'s (3783) tag coverage, returns 1 iff `(np,nl)` occurs
anywhere in `term`. This is `collectFreeVars` reduced to a single-name
boolean; I will factor it to share the tag-walk shape rather than
duplicate it. **Its totality is the entire no-double-free guarantee** (§3)
— it must catch every occurrence form: TVar use, every call/tailcall/
builtin/indirect **arg**, the callee position of indirect calls, TTuple
elements, TGetField target, TIf/TSwitch sub-terms, and **occurrences
inside a TLambda body** (a captured value is live — verified: exit 7).

**The TLambda arm: recurse the body (verified against pass order).** This
is the load-bearing precision, and the pass ordering decides it:
`captureRewriteDefns` (C's pass) runs at **6786, BEFORE `liftLambdas`
(6787)**, so at C's injection point a TLambda is **still inline with its
original body** — the captured `TVar b` is literally a sub-term of the
lambda body. So `usedBelow`'s TLambda arm **recurses the body** and finds
the occurrence directly. This is:
- **Complete** — verified single-level capture records/emits `b` correctly
  (exit 7); the inline body contains the TVar before lifting.
- **Over-detection-biased (the auditor's tie-breaker)** — recursing the
  body may match a TVar shadowed by the lambda's *own* param of the same
  name (false "used" → suppress drop → leak, which is **safe**; a false
  "absent" → UAF, which is not). Recursing is the safe side.
- **Order-robust** — it does NOT depend on the lambda's `captures` field
  being populated yet (checking captures would be the fragile choice: it
  couples to crwTerm's TLambda-arm population order). The inline body is
  always present.

`collectFreeVars` itself *skips* nested-TLambda bodies (3830, capture-dedup
reasons) — **`usedBelow` must NOT** copy that skip; it recurses lambda
bodies. This divergence is the explicit verify obligation. (Note: nested
lambda-in-lambda capture-through is independently broken in frozen T16a —
finding 6 below — but that's out of C's scope; C's recurse-the-body
handles every case the compiler actually supports, and over-detects
safely on any it doesn't.)

No `escapesBranch`, no tail-transfer spine-walk — total absence subsumes
both (§1.3). The transfer-aware machinery the earlier draft proposed is
deleted as unsound-and-unnecessary (finding 5).

### 2.2 Where C injects

At each TIf / TSwitch arm: for each tracked heap binding `b` in scope that
is currently inTail=1-suppressed (the leak set, §1.1), if `¬usedBelow(arm,
b)`, wrap the arm with `buildDropCall(bty, (tVar b))`.

The architecture question — *how does the TIf/TSwitch arm know which
heap bindings are live-but-dead-here* — is the design's load-bearing
mechanism. **Recommended shape:** thread a *droppable-set* (the tracked,
inTail-suppressed bindings in scope with their types) down crwTerm
alongside `env`/`inTail`; at each branch arm, drop those that die on the
arm. This keeps placement in crwTerm (types available), preserves emit
type-freedom, and is the natural analog of how `inTail` threads. The
PROPOSAL commits to this shape; I will verify it composes with the existing
TLet drop (no double-drop of a binding that both this mechanism and the
TLet arm would drop) during implementation, before code lands.

### 2.3 What does NOT change

- `tyIsDropTracked` (the gate) — unchanged; C adds no tracked types.
- `incIfBorrow` — unchanged; C adds no inc.
- T15's existing inTail=0 scope-end drop — **unchanged** (ruling: purely
  additive; its transfer-blindness is a recorded precondition for arg-inc,
  §4, not C's to retrofit).
- emit — unchanged; C is a crwTerm transform.

---

## 3. The invariants C preserves (verify obligations)

- **`usedBelow` totality (the no-double-free core).** A drop C adds is
  sound iff `b` is *genuinely* absent on the arm — so `usedBelow` must
  return 1 for **every** occurrence form (use, every call/builtin/indirect
  arg, indirect-callee position, tuple element, getField target, **and
  occurrences inside a TLambda body**, which `usedBelow` reaches by
  recursing the body — sound because C runs before liftLambdas so the body
  is inline, §2.1). A missed occurrence form = a dropped-but-live value =
  UAF. **This is the invariant the auditor scrutinizes hardest** (it
  replaces the deleted transfer-aware condition as C's whole guarantee).
  Verified at runtime that the boundary is exactly absence: total-absence
  arm drops clean (exit 42), retained-value drop UAFs (exit 170), captured
  value is live (exit 7). The bias-to-over-detect tie-breaker (a false
  "used" leaks; a false "absent" UAFs — so count when uncertain) is the
  governing rule, and recurse-the-body honors it (over-detects on shadowed
  params, never under-detects).
- **Tail-position agreement with emitTail.** The placement wraps a branch
  arm; the wrap must compose with emitTail's arm emission (the inTail
  three-pass invariant, RC_INJECTION_ENUMERATION §4). A drop wrapping a
  value-returning leaf arm is placeable; a drop must NOT wrap a tail-CALL
  or noreturn arm (frame gone → verifier error). Since C only drops on an
  arm where `b` is **absent**, and a tail-call arm that transferred `b`
  would contain `b` (caught by usedBelow), the absent-arm case is exactly
  the placeable-leaf case — but verify the wrap still composes when the arm
  is itself a tail call that doesn't mention `b` (b absent, arm is
  `return_call f(other)`): the drop runs *before* the tail call, which the
  hand-CLIF probe confirmed assembles (`call drop; return_call`).
- **No double-drop.** A binding dropped by C's branch mechanism must not
  also be dropped by the TLet scope-end path (and vice versa). Since C
  targets exactly the inTail=1-suppressed bindings (where the TLet path
  places nothing), the sets are disjoint by construction — verify this
  holds at the injection point.
- **Single-gate symmetry / MT-2.** C adds drops, no incs; each added drop
  is of a value that reached rc≥1 and is absent-below (so unreferenced),
  so MT-2 balance over the reclaimed set improves and dec-below-zero must
  not fire.

---

## 4. Latent-hazard precondition recorded for the arg-inc tier (load-bearing, not a footnote)

Finding 4 (§0): **T15's inTail=0 scope-end drop is transfer-blind.** It
drops a heap binding passed to a callee, sound today only because callees
borrow (never drop) params. I will record in RC_INJECTION_ENUMERATION.md
§4 as an explicit precondition:

> **STANDING PRECONDITION FOR ARG-INC/PARAM-DROP.** T15's inTail=0 scope-
> end drop (crwTerm TLet arm) is transfer-blind: it drops a binding even
> when that binding was passed to a callee as a borrow. This is sound only
> while no callee drops its params (mutual-absence balance). The tier that
> introduces arg-inc (and thereby param-drop) **MUST** retrofit this drop
> to be transfer-aware — suppress the scope-end drop on a path where the
> value was transferred — or the existing drop double-frees. C does not fix
> this (it cannot fire until arg-inc exists; fixing ahead of the activating
> feature is the inverse of [[feedback-verify-inc-before-drop]]); C records
> it so the hazard is an inherited precondition, not a UAF rediscovered
> later.

This makes the latent UAF an explicit obligation on a named future tier.

---

## 5. Enumeration extension (RC_INJECTION_ENUMERATION.md)

Reviewed before injection code lands. C extends §4 (clause 2, drop
placement):
- The **total-absence branch drop** rule: per TIf/TSwitch arm, drop a
  tracked in-scope binding that does not occur anywhere on the arm
  (`¬usedBelow`). The single structural predicate, per Term tag, with the
  explicit note that it scans nested TLambda bodies (verified: a captured
  value is live, exit 7) — diverging from `collectFreeVars`'s capture-dedup
  skip.
- **Why total-absence and not "dead-after-last-use":** record finding 5 —
  retain-vs-borrow is undeterminable from call position (`listPush` retains,
  `useBox` borrows, both non-tail; verified UAF exit 170), so any drop of a
  value that *appeared* on the arm (even just as a call arg) needs callee
  retain knowledge = needs arg-inc. C's sound-without-arg-inc scope is
  exactly the totally-absent case.
- **Subsumes** the §5-deferred transparent-recurse and precise-tail
  refinements (rewrite those §5 bullets: "landed at T16C as total-absence
  placement"). The precise-tail case (a tail-position *leaf* body is drop-
  placeable) is exactly C's absent-arm-leaf drop.
- **Explicit non-scope:** arg-inc and param-drop are NOT in C (§0 findings
  2/5); §2's "arg-pass is an inc'd consume" stays aspirational; the §4
  latent-hazard precondition (§4 above) is added.

---

## 6. Soundness bar (§4.2 / T15 standard)

Fixed-point necessary, not sufficient. C owes:
- The placement rule as the **written enumeration** addition above
  (reviewed before code).
- Standing triad + both sharing tests + MT-2 stay green; no spurious dec-
  below-zero (every C drop is of a dead, owned, non-escaping value).
- **An absent-branch-drop-fires test:** a value reclaimed on an arm where
  it's totally absent and that T15 leaked (observable: the drop runs).
  Demonstrates placement **actually moved** (not scope-end-in-disguise, the
  no-op trap B revealed). The `pick`/42-arm shape (verified exit 42).
- **A present-on-arm-not-dropped test:** a value that *appears* on an arm
  (used, OR passed to a call as an arg, OR captured by a lambda) is NOT
  dropped on that arm — the poison instrument stays **silent** where the
  unsound three-part condition would have fired it (the retained-into-
  container case, verified exit 170 under the bad rule; must be clean under
  C). Includes the lambda-capture case (verified the value is live, exit 7)
  to pin the `usedBelow`-scans-TLambda obligation. This is the no-double-
  free guarantee, by the fired-instrument standard that caught findings 2/5.
- **Measurable reclamation delta** over T15 on self-compile (more drops
  fire). **Measured: +4 drop call sites** in the compiler's own self-emit
  (T16a 19 → T16C 23 talmaDrop* calls) — the dead-branch-absent drops C
  reclaims that T15 leaked. Modest, as expected: most of the compiler's IR
  is donated to untracked containers (the characterized leak regime), so
  the totally-absent-on-a-branch case is relatively rare here — but it
  fires, on the compiler's own code, and fixed-point holds after (the
  dogfood). NOT leak-free: donations, params, captures, and the legacy
  transfer-blind paths all still leak by design.

---

## 7. Scope boundaries (sharp)

- **Includes:** caller-side dead-path drop; subsumes transparent-recurse +
  precise-tail.
- **NOT** arg-inc (deferred separate feature; finding 2).
- **NOT** param-drop (rides arg-inc, not C; finding 2).
- **NOT** retrofitting T15's transfer-blind legacy drop (finding 4 ruling:
  recorded as arg-inc's precondition, not C's work).
- **NOT** Perceus reuse (D — sits on C).
- **NOT** capture-recurse (awaits the layout change).
- If C wants splitting (e.g. `usedBelow` + TIf placement first, TSwitch
  second), I will surface it (closures-arc precedent) rather than force one
  tier or pad to several. (Now that the predicate collapsed to a single
  `usedBelow`, splitting looks unlikely — the tier is smaller than framed.)

---

## 8. Discipline / freeze criteria

- One feature (caller-side dead-path drop); diff bounded by the tree-walk
  scope (two structural predicates + branch-injection threading), not CFG
  dataflow.
- `tools/check.py` after every save; two-build gate (`clif_B == clif_C`)
  after every save.
- Dogfood: the compiler's own dead-branch heap values now drop; fixed-point
  holds after, which is the dogfood.
- `frozen.clif` stays T16a's until freeze; immutable `tier16c-frozen` tag
  only once the §6 bar holds.
- No AI-attribution trailer.
- check-step.sh repointed at this tier's source + T16a seed as the first
  implementation step.

The auditor substrate-audits this PROPOSAL when it stages — the transfer-
aware condition on C's new drops (§3, the no-double-free guarantee) is the
scrutiny focus, verified against the actual call/tail-call arms.
