# T16D proposal: arg-pass ownership accounting (arg-inc) (Perceus/RC arc)

This tier makes **argument-pass ownership accounting** real: a heap value
passed as a call argument where the caller's binding stays live is INC'd on
pass, so the callee can soundly own (and a later tier, drop) its parameters.
It is the inc half of the ownership-transfer the enumeration **described but
never implemented** (RC_INJECTION_ENUMERATION.md §2's "arg-pass is an inc'd
consume" — verified aspirational, §0 below). It is the precondition for
param-drop (the next tier) and it resolves a UAF **already live in frozen
T16c** (finding 4's transfer-blind drop, which this arc recorded as "latent"
but which **fires today** on retaining callees — verified, §1).

> **One feature:** at a heap-value arg-pass to a call whose caller-binding
> stays live, emit `(talmaIncRc arg)`. The existing T15 scope-end drop is the
> balancing consumer. No new gate, no new RC fn, no emit change — the inc
> rides `incIfBorrow` (the single `tyIsDropTracked`+TVar predicate already
> used at TLet) at the call-arg consume site.

> **Decisions against current state.** Decided against T16c
> (`tier16c-frozen`, c34d910): single-allocation RC, DataType + closure-record
> tracking, the owned-reference convention, `tyIsDropTracked` the single gate,
> T16c's caller-side dead-path drop. T15's RC-injection architecture is the
> anchor — **all injection in crwTerm, emit stays type-free**
> ([[project-t15-rc-injection-architecture]]). Arg-inc is a crwTerm consume-site
> change at the call-arg position; it adds no gate, no RC fn, no emit
> type-dependence.
>
> **Bug vs limitation.** The retain-case UAF this tier resolves (§1) is a T15
> stage-of-development limitation — the transfer-blind scope-end drop was sound
> *only* under the mutual-absence balance, and that balance breaks the instant
> a callee retains. Arg-inc completes the balance. Framed as the deferred
> ownership-accounting landing now, not a defect introduced by an earlier tier.

---

## 0. The scheme is settled from substrate, against fired instruments

The prompt named two sound schemes and warned that pre-picking from the
*described* model is the arc's repeated error ([[feedback-verify-inc-before-drop]]).
I did not pick from the description. I built the parent (T16c) compiler and a
throwaway arg-inc child, and ran an adversarial probe matrix. The matrix
**decided** scheme (a), and incidentally proved the change self-hosts.

**The two schemes (prompt §"design space"):**
- **(a) Owned-args convention** (Perceus-standard): caller incs a heap value
  when passing it as an arg where the caller's binding stays live; the callee
  owns it; T15's existing scope-end drop becomes *balanced by that inc* (not
  retrofitted to suppress). Tail-transfer is a move (frame gone, no inc).
- **(b) Borrowed-args + suppress-on-transfer**: caller does not inc; callee
  borrows; the scope-end drop is made transfer-*aware* (suppressed on transfer
  paths). The auditor's earlier "retrofit the transfer-blind drop to be
  transfer-aware" relay presumed (b).

**The substrate decides (a), for three verified reasons:**

1. **The balancing drop already exists; (a) is additive, (b) is a rewrite.**
   T15's `inTail=0` scope-end drop already fires on the binding. Under (a) the
   inc *consumes* the reference that drop releases — the drop is left exactly
   as-is. Under (b) the scope-end drop must be made transfer-aware: a new
   transfer-detection predicate that, per finding 5, **cannot be computed**
   (retain-vs-borrow is undeterminable from call position — `listPush` retains,
   `useBox` borrows, both non-tail). (b) would have to suppress on *every* call
   arg-pass to stay safe, which re-leaks every transferred value and still
   leaves the param-drop double-free (no inc to balance N callee-drops).
   Scheme (b) is both harder and weaker.

2. **The retain case is sound under (a) and unconstructible under (b).** The
   sharp test the prompt named: a heap value passed to a callee that *retains*
   it (`listPush` does `storeI64 x`; a `(data)` constructor stores its field).
   Under (a), the pass incs (the container now holds a reference); the
   scope-end drop balances the caller's own copy; the container's reference
   survives. **Verified (§1): under (a) the retain case is clean (exit 7);
   under frozen T16c — which is (b)-by-absence, no inc — it UAFs (exit 170).**

3. **(a) self-hosts; the donation-into-raw-containers extension does not.** The
   call-arg inc compiles the compiler to a fixed point first try (§3). A
   probe that *also* inc'd raw `(tuple ...)` elements **segfaulted the
   self-compile** (§2.4) — the same bridged-non-heap-value hazard class that
   broke T15's accessor-inc. So the scope boundary between *call-arg transfer*
   (in) and *raw-container donation* (out) is drawn by what self-hosts, not by
   assertion.

**Calibration honored.** Every UAF-critical claim below is backed by a fired
instrument (poison exit 170 / double-free 177 / clean 7/14/42), not by reading
the enumeration. The enumeration's §2 "arg-pass is an inc'd consume" was
verified **false in frozen T16c** (zero `talmaIncRc` call sites in any call's
arg position — §1) before being made true here.

---

## 1. Substrate audit (against frozen T16c) — the hazard is LIVE, not latent

### 1.1 Args are never inc'd in T16c (the aspirational §2 line, verified false)

`incIfBorrow` (3768) is called at exactly one site in T16c: the TLet binding
(`crwTerm` TLet arm, 3810). `crwTermArgs`/`crwTermArgsGo` (3940/3945) rewrite
each arg with `crwTerm ... 0` and **never inc**. Verified at the IR level: the
emitted CLIF for a function passing a heap TVar as a call arg contains **zero**
`talmaIncRc` calls on that arg (probe `retain_nontail`, parent emit).

### 1.2 The transfer-blind scope-end drop UAFs TODAY on a retaining callee

Finding 4 recorded T15's `inTail=0` scope-end drop as transfer-blind and "sound
only while no callee drops its params." That framing **understates it**: the
drop is unsound *today* whenever a callee **retains** its arg, with no
param-drop required. Verified (probe `retain_nontail`, run under frozen T16c):

```
(defn stash ((cell i64) (b Box)) i64 (let _ (storeI64 b cell) 0))
(defn g ((c i64)) i64
  (let cell (malloc 8)
    (let r (let b (mk 7)            ; b: rc 1
              (let _ (stash cell b) ; stash RETAINS b into cell (no inc)
                42))
            ; scope-end: talmaDropBox(b) fires (inTail=0) → rc 1→0 → FREED
      (mkX (loadI64 cell)))))       ; read freed b via cell → poison
```

Emitted `g` under T16c contains `v5 = call %stash(v2, v4); v7 = call
%talmaDropBox(v4); v8 = load.i64 v2; return_call %mkX(v8)` — the drop frees the
value the cell holds. **Exit 170 = 0xAA, the poison instrument firing on a UAF
in frozen T16c.** (This is not a regression introduced here; it is a hazard the
arc carried. Arg-inc is what closes it.)

The same shape via a `(data)` constructor (which stores its field) — probe
`ctor_retain` — also UAFs under T16c (exit 170): a heap value stored into a
constructed record's field is freed by the scope-end drop.

### 1.3 Aliasing to a param-dropping callee double-frees without arg-inc

The param-drop precondition (finding 2, re-verified): a callee that drops its
own param, called twice on the same un-inc'd binding, double-frees. Probe
`alias_paramdrop` (a `consumeBox` that `talmaDropBox`es its param, called twice
on one box) **exits 177 under T16c** — the second callee-drop frees an
already-freed block (poison-detected double-free).

### 1.4 Why (a) is sound — verified, not reasoned

Under (a), at a heap arg-pass where the caller-binding stays live, `incIfBorrow`
emits `(talmaIncRc arg)` (rc n→n+1). The callee owns that incremented
reference: it either borrows (the extra ref leaks at scope-end — sound,
over-inc), retains it into a container (the container holds the ref; the
caller's scope-end drop releases the caller's own count — balanced), or, in a
later tier, drops it (callee-drop releases the pass-inc — balanced). The arg
**asymmetry** is the same one §2 states for TLet consume: under-inc → UAF,
over-inc → leak, so "inc unless provably a move" is conservative-safe.

The move case (no inc) is **tail-transfer**: a value passed as a tail-call arg.
The frame is gone after the tail call; the caller's scope-end drop is already
suppressed (`inTail=1`); the callee owns the sole reference and reclaims it. An
inc here would leak (verified: `tail_move_inc` exits 7 but parks rc 1).

**Verified matrix (parent T16c "P" vs child T16D "B", all via fired
instruments):**

| probe | meaning | T16c | T16D |
|---|---|---|---|
| `retain_nontail` | callee retains arg, non-tail scope | **170 UAF** | **7 sound** |
| `ctor_retain` | heap value into `(data)` field via ctor | **170 UAF** | **7 sound** |
| `alias_paramdrop` | same box → 2 param-dropping callees | **177 2×free** | **14 sound** |
| `borrow_nontail` | callee borrows arg, non-tail scope | 42 | 42 (leaks rc1) |
| `tail_move` | sole tail-call arg (move, no inc) | 7 | 7 |
| `inc_tailscope` | borrow arg, binding in tail scope | 14 | 14 (leaks rc1) |
| `rawtuple_donate` | heap TVar into raw `(tuple …)` | **170** | **170 (out of scope, §2.4)** |

The three bolded fixes (170→7, 170→7, 177→14) are the hazards this tier
resolves. `rawtuple_donate` staying 170 is the honest scope boundary (§2.4):
raw-tuple donation is a *different* consume site this tier does not touch, and
incing it does not self-host.

---

## 2. The change (a crwTerm consume-site refinement)

### 2.1 What lands (the whole diff)

`crwTermArgs`/`crwTermArgsGo` gain an `incArgs` flag. When set, each rewritten
arg is passed through `incIfBorrow` (the existing single-gate predicate: heap
type via `tyIsDropTracked`, AND producer is a TVar → inc; else unchanged). The
six `crwTermArgs` call sites are tagged with their transfer disposition:

| call site | producer | incArgs | rationale |
|---|---|---|---|
| TCall | direct call | **1** | non-tail transfer; caller binding live; callee owns |
| TCallIndirect | indirect call | **1** | same — transfer to callee |
| TTailCall | tail call | **0** | move: frame gone, scope-end drop suppressed |
| TTailCallIndirect | tail indirect | **0** | move |
| TTuple | raw tuple element | **0** | donation into untracked Long container (§2.4) |
| TBuiltin | builtin operand | **0** | builtins take Long/ptr scratch, not owned heap refs |

That is the entire feature: one new threaded param, one `incIfBorrow` call, six
dispositions. No new gate, no new RC fn, no emit change, no new Term variant.

### 2.2 Why it rides `incIfBorrow` exactly (single-gate atomicity)

`incIfBorrow` already encodes the consume-inc rule §2 states: `tyIsDropTracked`
(the single gate — DataType ∨ FnType) AND TVar-producer → inc; owned producers
(TCall/TLambda/ctor/…) move. Reusing it at the arg position means **arg-inc and
the scope-end drop are gated by the identical predicate** — the standing
invariant (RC_INJECTION_ENUMERATION §4 STANDING INVARIANT) is preserved by
construction. There is no second gate to drift. A closure (FnType) borrow arg
is inc'd by the same call, balanced by the same `talmaDropClosure` scope-end
drop — arg-inc covers FnType for free, no extra code.

### 2.3 The inc-and-its-balancing-drop-land-together invariant (the hard one)

The prompt's single hard invariant: an inc and its balancing consumer must land
together; every created reference has exactly one consumer. **Honored by
construction, because arg-inc creates no new consumer — it feeds references to
consumers that already exist:**

- **Borrow arg, binding in `inTail=0` scope:** the inc's consumer is T15's
  *existing* scope-end drop on that binding (already emitted by T16c). The inc
  raises rc by 1; the drop lowers it by 1. The callee's borrow neither holds
  nor releases. Net: the value parks at its original rc (leaks +1 vs the
  pre-inc reclaim if the callee borrowed — see §4).
- **Retain arg:** the inc's consumer is split — the caller's scope-end drop
  consumes the caller's count; the container holds the inc'd reference (released
  by the container's own lifecycle, or leaked in the donation regime). Balanced
  on the caller side; the donation leak is pre-existing and characterized.
- **Move (tail-transfer) arg:** no inc, so no reference to consume; the callee
  owns the sole count.
- **Param-drop (next tier):** the inc's consumer *will be* the callee's
  param-drop. This tier lands the inc such that param-drop is a clean rider
  (§5) — but the inc is **already balanced today** by the scope-end drop even
  without param-drop (the retain/borrow cases above), so no half-accounting
  ships. Verified: every gate green, MT-2 and dec-below-zero do not fire (§3).

The invariant is **not** "every inc is consumed by a param-drop" (that would be
half-shipping, waiting on the next tier). It is "every inc is consumed by an
already-present drop OR a container-lifecycle release." Arg-inc satisfies it
standalone; param-drop later *redirects* some of those consumers without adding
unbalanced incs.

### 2.4 Scope boundary, drawn by what self-hosts (not by assertion)

A throwaway probe set TTuple `incArgs=1` (incing raw-tuple elements). It passed
`check.py` and the parent→child build, but **segfaulted the child's
self-compile at the fixed-point step** (the compiler emitting its own source
crashed). This is the bridged-non-heap-value hazard class
([[project-t15-rc-injection-architecture]]: a value typed DataType-but-actually-
a-bridged-i64 flowing into a slot, then RC-op'd → corruption). Raw-tuple
elements in the compiler's own source carry bridged Long values that are not
real heap objects; incing them writes p-8 on a non-heap word → crash.

So raw-tuple donation (`rawtuple_donate`, still 170) is **out of scope, and the
reason is empirical**: incing it does not self-host. The donation leak regime
(§7 of the enumeration) is unchanged for raw containers. Call-arg transfer
(every arg to a real fn, where the value is a genuine typed heap ref) is in
scope and self-hosts. The boundary is the call/transfer site vs the
raw-container-store site, confirmed by the segfault.

### 2.5 What does NOT change

- `tyIsDropTracked` (the gate) — unchanged.
- `incIfBorrow` itself — unchanged (reused at a second call site).
- T15's `inTail=0` scope-end drop — **unchanged**. Scheme (a) balances it; it is
  not made transfer-aware (that was scheme (b), rejected §0).
- T16c's caller-side dead-path drop — unchanged. It runs on the `inTail=1`
  suppressed path (disjoint from arg-inc's balance, which is the `inTail=0`
  scope-end drop). Verified: test (13b) `dp_retain_not_dropped` stays sound (the
  dead-path drop's total-absence guard and arg-inc do not double-count —
  arg-inc incs the `stash` arg, the dead-path drop sees `b` used in the let-val
  and places nothing).
- emit — unchanged; arg-inc is a crwTerm transform.

---

## 3. Self-hosting and the soundness bar (§4.2 / arc standard)

Fixed-point necessary, not sufficient. Status (`talma_tier16d/check-step.sh`,
20 gates):

- **Fixed-point holds first try** (gate 8): clif_B == clif_C at **544480 bytes**
  (T16c was 518641; +25839 from arg-incs across the compiler's own heap
  arg-passes). The T15-accessor-inc hazard did **not** recur on call args.
- **Standing instruments all green**: external box/closure gates (9/9b),
  sharing dec-below-zero (10), MT-2 (11), closure sharing (12), the three C
  dead-path tests (13a/b/c). No spurious dec-below-zero — every inc has a
  consumer (§2.3).
- **Fire-on-fault tests for THIS tier (new gate 14, both arms):**
  - (14a) `retain_balanced`: parent T16c **170** (UAF fires) → T16D **7** (sound).
  - (14b) `ctor_retain`: parent **170** → T16D **7**.
  - (14c) `alias_paramdrop`: parent **177** (double-free fires) → T16D **14**.
  Both arms are checked against real binaries: the fault must FIRE under the
  parent (proving it is real, not hypothetical) AND be resolved under the child
  (proving arg-inc fixed it, not scope-end-in-disguise).
- **Dogfood (substantial):** the compiler's own self-emit goes from **13 → 785
  `talmaIncRc` call sites** — the compiler pervasively passes heap Terms/Types/
  Tokens/lists as call args, and every borrow arg-pass is now accounted. Fixed-
  point holds after, which is the dogfood. (Contrast T16c's modest +4 drops;
  arg-inc is heavily exercised by self-compile.)

---

## 4. Honest reclamation / balance accounting

What arg-inc changes about the leak profile, stated plainly:

- **Retain / ctor-field / aliased-param-drop cases: now SOUND** (were UAF/
  double-free). This is the tier's reason to exist.
- **Borrow case: now LEAKS +1 where it previously reclaimed.** A heap value
  passed to a borrowing callee in an `inTail=0` scope was *reclaimed* by T16c
  (scope-end drop, rc 1→0). Under arg-inc it is inc'd (rc 1→2) then dropped (rc
  2→1) → **parks at rc 1, leaks.** This is the cost of "inc unless provably a
  move": arg-inc cannot know `useBox` borrows rather than retains (finding 5 —
  undeterminable from call position), so it conservatively incs, trading a
  borrow-case reclaim for retain-case soundness. **This is the Perceus-standard
  owned-args tradeoff**, and it is exactly what a later borrow-inference /
  last-use tier exists to recover: elide the inc where the callee provably
  borrows. Named here as the characterized regression, sound (leak, never
  dangle), reclaimed by a future tier.
- **Donations into raw containers: unchanged** (still leak / still the
  `rawtuple_donate` hazard; out of scope §2.4).
- **MT-2 balance** still holds over the tracked-and-reclaimed set: the new incs
  are matched by existing drops (borrow/retain caller-side) or future
  param-drops; dec-below-zero does not fire. The borrow-case +1 leak joins the
  characterized non-balancing set (donations, captures, over-suppressed-tail),
  excluded from the balance assertion exactly as §7 prescribes.

---

## 5. Param-drop as the explicit next rider

Param-drop (the next tier, B) is now a **clean rider** on this inc:

- A callee dropping its own heap param at function-body-end is sound iff the
  caller inc'd on pass — which arg-inc now does (verified: `alias_paramdrop`
  177→14, the exact double-free param-drop would have triggered).
- Param-drop's binding-site is the always-tail function body; it reuses
  `tailEscapes` on the body (the §4 "Function-body params" deferral). It adds a
  callee-side drop whose balancing inc is **this tier's caller-side arg-inc**.
- Param-drop must NOT also inc — it consumes the references arg-inc creates. The
  inc-and-balancing-drop-land-together invariant is preserved across the tier
  boundary because arg-inc's incs are *already balanced today* (by scope-end
  drops); param-drop *redirects* a subset of those consumers (the move/owned
  args a callee receives) to a callee-side drop, without creating new incs.
- **Not in this tier** (per the hard invariant, an inc and its balancing drop
  cannot be split across a freeze — but arg-inc's incs are not split: they are
  balanced *now* by scope-end drops; param-drop is an *additional* sound
  consumer it enables, not the missing half of this tier's accounting).

---

## 6. Enumeration extension (RC_INJECTION_ENUMERATION.md)

Reviewed before injection code lands. The extension (landing in the same
commit):
- **§2 discharged**: "arg-pass is an inc'd consume" was aspirational
  (verified zero call-arg incs in T16c); it is now implemented for the
  transfer (non-tail call-arg) position via `incIfBorrow` at `crwTermArgsGo`.
- **Finding 4 (the standing precondition) RESOLVED by balancing, not
  suppression**: T15's transfer-blind scope-end drop is now *balanced* by the
  arg-inc (scheme a), not made transfer-aware (scheme b). The drop is unchanged;
  the inc creates the reference it consumes. The retain-case UAF (verified live
  in T16c, exit 170) is closed.
- **The move/inc disposition table** (§2.1 above) as a closed case-table over
  the six arg-bearing Term positions, with the self-hosting-derived scope
  boundary (call-arg-transfer in; raw-container donation out, §2.4).
- **The honest reclamation regression** (§4): borrow-case +1 leak, the
  owned-args tradeoff, reclaimed by future borrow-inference.

---

## 7. Scope boundaries (sharp)

- **Includes:** arg-pass ownership accounting (inc on heap borrow arg at
  non-tail call/indirect-call transfer); balances T15's existing scope-end drop
  (scheme a); resolves the live retain-UAF and the param-drop double-free
  precondition.
- **NOT param-drop** (the next tier; rides this inc, §5).
- **NOT raw-container donation inc** (TTuple/TBuiltin; out of scope — does not
  self-host, §2.4; donation leak regime unchanged).
- **NOT** retrofitting T15's drop to be transfer-aware (that was scheme b,
  rejected — (a) balances instead).
- **NOT** Perceus reuse (D — sits on C's placement; its dogfood pre-flight owed
  separately).
- **NOT** nested-capture (finding 6, separate bug).
- **NOT** borrow-inference / last-use (the future tier that recovers the
  borrow-case +1 leak, §4).
- If arg-inc itself wants splitting (e.g. inc mechanism first, then the
  disposition table), I would surface it — but the change is one minimal diff
  (§2.1) and the inc is balanced standalone (§2.3), so splitting is unwarranted;
  the tier is smaller than the arc framed it.

---

## 8. Discipline / freeze criteria

- One feature (arg-pass ownership accounting); diff is ~16 lines (§2.1 / the
  source diff), well under the soft bound.
- `tools/check.py` after every save; two-build gate (`clif_B == clif_C`) after
  every save. Both green.
- Dogfood: the compiler's own heap arg-passes now accounted (13→785 inc sites);
  fixed-point holds after.
- `frozen.clif` stays T16c's (518641) until freeze; immutable `tier16d-frozen`
  tag only once the §3 bar holds.
- No AI-attribution trailer.
- `check-step.sh` repointed at this tier's source + T16c seed (done, first
  step); gate 14 (arg-inc fire-on-fault) added.

The auditor substrate-audits this PROPOSAL when it stages — the scrutiny focus
(per the prompt) is the balance invariant (every created reference has exactly
one consumer, §2.3) and the retain-case soundness (§1.2/§1.4), verified against
the fired instruments in gate 14 (both arms: parent fires the fault, child
resolves it). The probe programs are preserved in `talma_tier16d/probe/` and the
standing tests in `talma_tier16d/test/arginc/`.
