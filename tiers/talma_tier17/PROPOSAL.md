# T17 proposal — reconstruct-flat: extend M2 inc-elision past the tail-passed gate

**Workspace number:** `talma_tier17` (next free; numbering cosmetic per DESIGN §13).
T16M stays reserved for the deferred site-1 construction over-inc; this is the
RC-completion arc's reconstruct tier 1 (reconstruct-fast / reuse is tier 2, a
separate later tier per the corrected prompt).

**Class:** §4.2 runtime-semantics (fixed-point necessary but not sufficient;
memory-behaviour smoke test required; 2× budget). **PROPOSAL-first** — this doc is
staged for the substrate audit BEFORE any injection code. The auditor re-fires every
soundness claim against runtime instruments; source-level hand-tests are invalid
(drop/inc self-cancels via arg-inc — only compiler-injected ops bypass it), per
`[[feedback-verify-inc-before-drop]]`.

**Compiler under test / baseline:** `tier16l-frozen` (377eabf), verified
byte-identical to the tag. Probe compiler built from it. Instruments: heaptrack
malloc/free interposer, the rc-counter prelude patch, the drop-site partition patch,
and the consT-inc elision script — all from the cleared `REUSE_FORK_PROBE_FINDING.md`
work.

---

## 0. The one feature, and why it's tier 1 (not the reuse)

**Feature: the reconstruct shape (map / build-a-new-structure over an immutable
input) goes memory-flat.** Shipped T16l makes the *consume* shape (fold/traverse)
flat; this tier closes the *reconstruct* shape — the rumil build-churn pattern.

The corrected-prompt headline, re-fired here from scratch (§1): under T16l the
reconstruct **leaks half**, and the consumed cell **never reaches rc 0**, so a
"reuse the cell when its refcount hits 0" hook (the old single-tier framing) would
fire on nothing. The pin must be removed *first*. Removing it — extending M2's
call-site accessor-inc elision past its tail-passed gate — is a complete, measurable,
shippable feature on its own (leak-½ → fully flat), and it is the
**soundness-critical** half: eliding a needed inc is a use-after-free. The
reuse/reorder/token (tier 2) is a throughput optimization layered on top, with its
own distinct UAF surface. Two features, dependency-ordered, per
`[[feedback-feature-not-mechanism]]` — asked explicitly, not mechanism-counted.

---

## 1. The pre-flight, re-fired (the corrected scope's two facts, plus the isolating control)

All numbers fired against the T16l probe binary + heaptrack; fixtures staged under
`talma_tier17/probe/`.

**Fact 1 — reconstruct leaks half (the cell never reaches rc 0).**
`mapinc_reconstruct_LEAK.talma` (build 50-node list, `mapInc` to a fresh list,
discard both, ×1000):

| fixture | mallocs | frees | live_final | verdict |
|---|---|---|---|---|
| `sumlist_tail_FLAT` (tail consume — T16l M2 fires) | 102000 | 102000 | 0 | flat ✓ |
| `mapinc_reconstruct_LEAK` (non-tail reconstruct) | 102000 | 52000 | 1.58 MB | **leaks ½** |

Drop-site partition instrument on the reconstruct (counts `talmaDropLst` entries that
reach the free path vs early-return at rc>0): **dead(rc==0,free)=52000,
alive(rc>0,leak)=52000** — exactly half the drop entries early-return *alive*. The
consumed spine is pinned at rc≥1; it does not reach rc 0 today.

**Fact 2 — the pin is the recursive-tail accessor-inc, and M2's C1 is why it
survives.** `consT` (and `nodeL`/`nodeR` for trees) returns `(talmaIncRc (getField g
16))` — incs the tail it hands back. M2 elides that inc at call sites that satisfy
its gate, but the elision conjunct **C1 = `tailPassedToBorrowOnly`** requires the
accessor result `t` be passed *only as a tail-call argument*. In the reconstruct,
`t` feeds a **non-tail** recursive call (`v10 = call mapInc(v6)`, nested inside
`return_call cons(v9, v10)`), so C1 fails, M2 does not fire, the inc survives, the
cell stays pinned.

**The isolating control (new, the load-bearing one for the gate design).**
`nt_fold_NONTAIL_LEAK.talma` — a non-tail *fold* (`sumNT xs = (Cons h t) → (iadd h
(sumNT t))`), a **borrow param, zero construction**:

| fixture | consT inc | mallocs | frees | live_final |
|---|---|---|---|---|
| `nt_fold_NONTAIL_LEAK` (non-tail fold) | KEPT (CLIF-fired) | 51000 | 1000 | 1.58 MB |
| same, consT-inc elided | elided | 51000 | 51000 | 0 |

The non-tail fold **leaks identically to the reconstruct, with no construction at
all** — and the elision flattens it (exit code matches baseline, no poison/guard
trap). This isolates tier 1's target cleanly: **the blocker is purely C1
(tail-vs-non-tail recursion); construction plays no role.** Tier 1 is a C1 extension,
nothing more. The reuse/construct work is genuinely tier 2.

**The boundary, fired against emitted CLIF (the only delta is tail-vs-non-tail):**
- `sumList` (tail recurse): M2 fires → `consT` elided to raw `load v2+16` → flat.
- `sumNT` / `mapInc` (non-tail recurse): C1 fails → `consT` inc kept → leaks ½.

---

## 2. The mechanism — C1 → C1′ (the minimal, derived extension)

The elision decision lives in `m2Decide` (compiler.talma:3772). Its (rec)/elision
branch fires iff **C2 ∧ C1**:

- **C2 = `aliasSafe(g)`** — the accessor's argument `g ∈ borrowEnv` (`g` is a pure
  borrow this frame neither owns nor drops-to-zero). **UNCHANGED.**
- **C1 = `tailPassedToBorrowOnly(body, t, borrows)`** — `t` is used only as a
  *tail*-call argument to a proven-borrow param. **This is the conjunct tier 1
  widens.**

**Re-fired: C2 already holds on the reconstruct shape.** In `sumNT`/`mapInc` the
accessor source `g` is the match scrutinee, whose only uses are `consH`/`consT`
field-reads → `paramEscapesFix` returns 0 → `g` is borrow-classified →
`seedBorrowEnv` admits it (base-1). I confirmed this by reading `paramEscapesFix`
(compiler.talma:3540) and `seedBorrowEnv` (3800), not by assuming it. So the gate
that needs to open is **C1 only**.

**The proposed predicate — `borrowConsumedOnly(body, np, nl, borrows)`** (replaces C1
in the elision branch; a strict generalization of `tailPassedToBorrowOnly`):

> Returns 1 iff **every** occurrence of `(np,nl)` in `body` is a bare `(TVar np nl)`
> argument at a **borrow-classified** param position (`calleeParamEscapes == 0`) of a
> **direct call — tail OR non-tail** — and `(np,nl)` appears **nowhere else**.

Concretely, relative to the existing `tailPassedToBorrowOnly`/`tpboArgs`:
- **Drop the tail-only restriction.** Where `tailPassedToBorrowOnly` requires the
  name ABSENT from non-tail sub-positions (`usedBelow == 0`), `borrowConsumedOnly`
  permits the name to appear in a non-tail sub-position **iff** that occurrence is a
  bare-`TVar` argument at a borrow param of a `TCall` (the non-tail recursive call) —
  reusing `tpboArgs`' exact arg-check (bare TVar at borrow position; absent from every
  other arg).
- **Keep every other rejection.** A bare-`TVar` return/tail-return (escape), the name
  in a `TTuple`/`TBuiltin` store / non-borrow-param arg (retain), an **owned**-param
  position (the callee would drop it — double-free with `g`'s owner), or more than one
  use → return 0 (keep the inc). Conservative-to-keep-inc on anything unproven.

The elision rewrite itself is **identical to M2**: at a satisfying site, replace the
inc'ing accessor call `t = (tCall consT [TVar g])` with the raw structural read
`(tGetField (tVar g) slot)`. **No body elision of `consT`/`nodeL`/`nodeR`** — those
bodies stay (correct in general); the elision is per-call-site / data-flow-keyed,
the direct T16l-M2 lineage. **Additive and disjoint**: only the elision branch's C1
conjunct changes; the borrowEnv seeding, the `aliasSafe` fixpoint, the
DataType-gating, and every other path are untouched.

**Possible analysis/emit split (surfaced, not pre-judged).** The change is small
enough (one predicate) that I expect tier 1 is a single mechanism, not a
pairing-vs-rewrite split. If, building it, `borrowConsumedOnly` turns out to need a
forward-dataflow pass distinct from the existing syntactic `crwTerm` walk (e.g. to
prove "nowhere else" across `let` chains the current `usedBelow` can't see), I'll
surface that as the genuine split per `[[feedback-feature-not-mechanism]]`. The
probe evidence says it does not (the leak is one syntactic accessor-call class).

---

## 3. Soundness — the argument over the alias case (this is the whole audit)

**The inverted direction:** eliding a *needed* inc is a use-after-free (vs the
consume tiers, where a missing drop merely leaks). The widened C1′ must elide only
where the accessor result `t` is genuinely **dead-after-read AND not-aliased**.

**3a. Why C1′ is sound where it fires — the inc-balanced source, transitively.**
`t = consT(g)` points into `g`'s spine. Eliding the inc means `t` holds no reference
of its own; `t` stays valid only as long as `g`'s spine is not freed while `t` is
live. The fired path (`sumNT`/`mapInc` Cons arm):

```
v6 = consT(v1)         ; t = tail of g   (g = v1, the scrutinee — a BORROW param)
v7 = talmaDropLst(v1)  ; drop g
v8 = call sumNT(v6)    ; t used in a NON-TAIL borrow call
```

`v7` is the **scrutinee inc/drop pair's** drop half (matched with the entry
`v1 = talmaIncRc(v0)`): it undoes the arm's own bump and lands at the caller's
refcount `R ≥ 1` — it **does not free `g`'s spine** (M2 §2 site-3, re-verified: the
pair is structurally always emitted together and is inc-balanced). So `g`'s second
node — `t`'s target — survives the drop. Inside the non-tail call, `t` becomes a
borrow param: its own scrutinee pair bumps and unbumps, never to zero; borrow params
are never param-dropped (the eighth-attempt guard). The spine is finally freed by its
**owner** — the loop frame's drop of the `buildLA` result — which runs *after* every
borrow use completes. Hence flat (the cascade reaches 0 once the spurious inc is
gone) and no UAF (nothing freed while live). This is M2's site-3 argument, unchanged,
now reached through a **non-tail** recursive use of `t` rather than a tail one — and
the emit *order* (drop `g`, then use `t`) is the same in both the tail (`sumList`)
and non-tail (`sumNT`) cases, so C1′ inherits M2's proof rather than needing a new
one.

**3b. Why the alias case stays excluded — by C2, untouched (the exit-134 boundary).**
The probe's UAF was `alias_consT.talma`: `t = tl xs; sumList xs; sumList t`, where
`xs` is a **frame-local owned** value (`buildLA`) and `t` aliases its spine. The
hazard: `xs`'s frame-end drop (T16k) cascades to **zero** and frees `t`'s target,
then `sumList t` reads freed memory → exit 134. **C2 = `aliasSafe(g)` already excludes
this**: `g = xs` is an owned `let`-binding from an owned producer, not a borrow param
and not an alias-safe rebind → `¬aliasSafe(g)` → the elision branch does not fire →
the inc is **kept** → sound. The probe's exit-134 was produced by eliding
*universally* (the CLIF-edit script ignores the gate); under the real C2-gated
elision the inc is kept there. **The widened C1′ does not touch C2** — the alias
exclusion is inherited verbatim from M2. The two M2 audit counterexamples
(`cex_owned_g_alias_UAF` single-link, `cex_chain_g_alias_UAF` two-link) remain
excluded by the same `aliasSafe` chain.

**3c. What C1′ newly admits, and why it adds no hazard C2 doesn't already cover.**
C1′ only adds: *the borrow-consumed `t` may be passed to a **non-tail** recursive
borrow call* (and the frame continues afterward). The new questions:
- *Does the frame, continuing after the non-tail call, drop `g` or `t` a second
  time?* No — `g` is a borrow param (C2), dropped only by the inc-balanced scrutinee
  pair, never param-dropped; `t`'s inc is elided so `t` owns nothing to drop. No new
  drop site is introduced by going non-tail.
- *Could the non-tail callee retain `t`?* No — `borrowConsumedOnly` admits `t` only at
  a `calleeParamEscapes == 0` (proven-borrow) position; a borrow callee does not retain
  its arg past the call (the fixpoint's guarantee). Owned-param positions are rejected.
- *The self-host i64-bridge UAF (the airtight-gate signal that caught T16l).* `borrowEnv`
  seeding is **DataType-gated** (`seedBorrowEnv` requires `tyIsDropTracked`): i64-bridged
  params (the compiler's own `Term`/`Type` walkers) never enter `borrowEnv`, so C2 fails
  for them and C1′ never fires on them. The gating that protected M2 protects C1′
  unchanged. A wrong C1′ that admitted a retaining use would break self-compile — the
  primary soundness signal, owed green at freeze.

**Conservative-to-keep-inc** remains the default: C1′ returns 0 (inc kept = today's
behavior, sound) on any non-tail use that is not a bare-TVar borrow-call arg, any
retain, any owned-param pass, any multi-use, or any unproven disposition.

---

## 4. Fired verification owed at freeze (two-arm, UAF-instrument on the elision)

**Arm A — the win (measured):** the reconstruct shapes go leak-½ → fully flat.
- `mapinc_reconstruct_LEAK` and `maptree_reconstruct`: `frees == mallocs`,
  `live_final = 0`, `peak ≈ 2 transient structures` — built, not CLIF-simulated.
- `nt_fold_NONTAIL_LEAK`: `51000/51000`, `live_final = 0` (the construction-free
  isolation also flattens, confirming C1′ is the whole fix).
- Drop-site partition: `alive(rc>0)` → 0 on these shapes (every drop reaches free).

**Arm B — sound (UAF instrument fired on the elision itself):**
- `alias_consT_UAF` and both `cex_*_alias_UAF`: poison + rc-guard **SILENT**, the
  elision does **not** fire there (C2 keeps the inc); program correct.
- **Gate-dropped control:** with C2 forced off (or C1′ forced to ignore aliasSafe),
  the same alias fixture **must fire exit 134** — proving the gate is the live
  boundary, not decoration (exactly the probe's universal-elision result).

**Self-host strong fixed point** — the airtight-gate signal; a wrong gate breaks
self-compile (as it caught T16l's i64-bridge UAF). Primary soundness check.

**All standing gates green** (`check-step.sh`: sharing, MT-2, dead-path, arg-inc,
borrow, fixpoint, param-drop, T16k transfer-guard 18a/b/c).

**`RC_INJECTION_ENUMERATION.md` §9** — recipe-quality: the C1→C1′ widening, the
`borrowConsumedOnly` predicate, the inc-balanced-source soundness, the C2-inherited
alias exclusion, the DataType-gate self-host protection. The Talma→Fungal transfer
artifact.

---

## 5. Scope boundaries

- **Tier 1 = reconstruct inc-elision (memory-flat) ONLY.** NOT the reuse/reorder/token
  (tier 2 — the cell now reaches rc 0, giving tier 2 something to fire on). NOT
  owned-default rc-1 (probe: unnecessary). NOT cross-frame (probe: ~0). NOT site-1
  construction over-inc (deferred since T16k round-3). NOT the polymorphic/GADT rumil
  re-probe (owed after generics; this arc is monomorphic/bounded, as the probe was).
- **Additive/disjoint:** only `m2Decide`'s C1 conjunct changes; `aliasSafe`/`borrowEnv`/
  DataType-gate/every other path untouched. Worst case (predicate proves nothing) →
  elides nothing new = current behavior, sound, self-hosts.

## 6. Firm vs extrapolated (calibration)

- **Firm (fired):** reconstruct + non-tail-fold leak ½ under T16l; the cell does not
  reach rc 0 (drop-site partition); the sole blocker is C1 tail-vs-non-tail (the
  construction-free `sumNT` isolates it, and `sumList` vs `sumNT` CLIF diff confirms
  it); eliding flattens with correctness preserved and no trap; the alias control is
  UAF only under *universal* elision and is excluded by the unchanged C2.
- **Strong but not yet built:** that `borrowConsumedOnly` as specified flattens via
  the compiler (not the CLIF-edit) with self-host green. The CLIF-edit proved the
  *target state* is flat-and-sound; the PROPOSAL claims the *gate* reaches exactly that
  state and no more. The audit re-fires; injection code follows approval.
- **Deferred:** tier 2 (reuse), site-1, polymorphic re-probe — all out of this tier.

Route back for the substrate audit before injection code. The thing to get right is
§2's predicate and §3's soundness over the alias case; everything else is inherited
from the cleared M2 and probe work.
