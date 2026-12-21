# T16F proposal: borrow-inference (Perceus/RC arc)

This tier supplies the **borrow/own distinction** the arc's verdict named as the
watershed: caller-side reclamation (A + C + arg-inc) is as far as RC goes
without it. Borrow-inference is *Perceus's borrow analysis*, adapted to Talma's
tree-walk substrate. It distinguishes, per callee parameter, whether the callee
**borrows** the value (reads it, the caller retains ownership) or lets it
**escape** (returns/stores/transfers it). At a non-tail arg-pass, a proven-borrow
param's arg-inc is **elided** — eliminating arg-inc's named +1 over-inc leak and
turning a leak into reclamation.

> **One feature:** a structural per-parameter escape analysis (`paramEscapes`),
> a borrow-signature table precomputed over all defn bodies, and the arg-inc
> elision it enables (don't-inc-a-proven-borrow at the call site). No new gate,
> no new RC fn, no emit change, no drop-placement change. Conservative-to-borrow:
> only *removes* incs where borrow is proven; never adds one on a guess.

> **Decisions against current state.** Decided against T16d (`tier16d-frozen`,
> f626e04): scheme (a) owned-args (caller incs-and-drops; callees borrow), the
> single `tyIsDropTracked` gate, `incIfBorrow` at the call-arg site, C's
> dead-path placement. All injection stays in crwTerm; emit stays type-free
> ([[project-t15-rc-injection-architecture]]). Borrow-inference is a crwTerm
> consume-site *refinement*: it gates the existing arg-inc on a precomputed
> per-callee escape-mask. T16e (param-drop) produced a finding, not a freeze —
> there is no tier16e tag; this tier subsumes param-drop's purpose (see §5).

> **Bug vs limitation.** The +1 borrow-leak this tier reduces is arg-inc's named
> stage-of-development cost (scheme (a)'s "inc unless provably a move" over-incs
> borrows). Framed as the leak-reduction landing now, not a defect.

---

## 0. The analysis is settled from substrate, against fired instruments

Per the arc's six-corrections discipline ([[feedback-verify-inc-before-drop]]),
I did not scope from the described model. I built the analysis as a throwaway
and probed every ownership claim with a fired instrument before committing.

**The inherited pre-flight (verified at runtime, as the prompt required).** The
roadmap's Perceus-dogfood gate claimed (by grep+reasoning) that the compiler's
rewrite passes *borrow* their input trees. I verified it with a fired probe
(`probe/rewrite_borrows.talma`): a rewrite-shaped fn `rebuild` that reads a
Node's field and builds a new Node, with the caller reading the input *after*
the rewrite. Result: **exit 15 (8+7) — the input survives**; `rebuild`'s emit
reads the field and contains **no `talmaDropNode`** (it borrows, does not
consume). The claim holds: rewrite passes borrow their inputs. (Consequence for
the next tier confirmed: Perceus's self-compile reuse is near-vacuous because
the rewrites borrow; its dogfood needs a constructed program. Not this tier's
to scope.)

**The +1 leak is real and attributable.** Probe `borrow_leak`/`reclaim`: a heap
value passed to a read-only callee in a non-tail scope is inc'd at the pass (rc
1→2) then dropped at scope-end (rc 2→1) → parks at rc 1, leaks. The inc is pure
overhead — the callee only borrows. 785 such inc sites exist in the
self-compile.

---

## 1. The analysis (substrate-verified, not assumed)

### 1.1 What "borrow" means here, and the one provably-borrow position

A callee parameter `p` is **borrowed** if every occurrence of `p` in the
callee's body is in a position that neither retains, returns, nor transfers it.
The conservative first cut recognizes exactly **one** provably-borrow position:
the direct target of a `TGetField` — `(getField p i)` reads a field of `p`'s
heap value without retaining `p` itself. Verified: `getField` elaborates to
`TGetField` (via `elabGetfield`, 2577); `mkX`-class accessors compile to
`load p+off; return` (pure read, `probe/borrow_direct.talma`).

**Every other occurrence of `p` is treated as ESCAPE:**
- returned as a tail leaf (bare `TVar p` in tail position) — escapes as result;
- passed to any call (`TCall`/`TTailCall`/indirect) as an arg — transfers (the
  callee may own/retain it; the conservative cut does not yet trace through);
- stored via a builtin — **`storeI64`/`storePtr` RETAIN** (the donation
  mechanism); so *all* `TBuiltin` operands are escape (verified necessary:
  `probe/escape_via_store.talma` — a getField-read param that is also stored
  must keep its inc, exit 7 not 170);
- a `TTuple` element / `TLambda` capture — retain/capture.

### 1.2 `paramEscapes` — the structural predicate (mirrors `usedBelow`)

`paramEscapes(t, np, nl) → 1/0` walks the Term tree (same tag coverage as
`usedBelow`/`collectFreeVars`), returning 1 iff `(np,nl)` occurs in any
non-borrow position. The only arm that returns 0 for an occurrence is
`TGetField` whose target is exactly `(TVar np nl)`. A bare `TVar` match anywhere
else, or the name inside any call/builtin/tuple/lambda, → 1 (escape).

A param is **borrowed iff `paramEscapes(body) == 0`**.

### 1.3 Conservative-to-borrow — the hard invariant, sound-by-construction

The asymmetry (the whole arc's): under-counting ownership UAFs, over-counting
leaks. So when the analysis is uncertain it MUST classify **escape** (keep the
inc = T16d behavior, a leak at worst). `paramEscapes` returns 0 (borrow, elide)
*only* for the unambiguous TGetField-target read; **everything else, including
every builtin operand and every call-arg, is escape.** This makes the tier
sound-relative-to-T16d by construction: worst case it proves nothing and changes
nothing (still self-hosts). Verified across escape forms — return
(`escape_via_return`, inc kept), store/retain (`escape_via_store`, inc kept,
exit 7), let-alias-then-return (`alias_escape`, inc kept), tail-transfer
(`tailpass`, inc kept), and param shadowing (`shadow`, name-match biases to
escape = safe).

### 1.4 No fixpoint (yet) — the named conservatism, a clean split point

The cut does **not** trace borrow through a call: `(mkX b)` passes `b` to the
`mkX` accessor *call*, so `b` is classed escape even though `mkX` only borrows.
Proving `mkX` borrows (so its callers' args borrow) is the **call-graph
fixpoint** — the natural next refinement. The first cut still elides 533 of 785
self-compile inc sites (§3) via direct-getField/slot-read params, which the
compiler does pervasively. **If the auditor wants the fixpoint, it is a clean
following step** (closures-arc split precedent) — this tier delivers the sound
single-pass analysis and its elision; the fixpoint strictly widens the
proven-borrow set without changing the soundness argument (still
conservative-to-borrow).

---

## 2. The change (a crwTerm consume-site refinement)

### 2.1 Borrow-signature table, precomputed before the rewrite

`buildBorrowSigs` (run in `captureRewriteDefns` before `crwDefns`) builds one
entry per defn: `(np, nl, escapeMaskPtr, nParams)`, where `escapeMask[i] =
paramEscapes(body, param_i)`. Computed over the **original** (pre-rewrite)
bodies — `paramEscapes` reads inline structure, order-independent of the
rewrite. Threaded as `borrows` through `crwDefns → crwTerm →
crwTermArgs/crwTermCases` (the same threading shape as `inTail`, T15).

### 2.2 The elision at the arg-pass

`crwTermArgsGo` gains the callee's `escMask`. For each arg `i` at a non-tail
call (`incArgs=1`): inc iff `escMask == 0` (unknown callee → conservative inc)
OR `escMask[i] == 1` (param escapes). A proven-borrow param (`escMask != 0 ∧
escMask[i] == 0`) is **not** inc'd. `incIfBorrow` still gates on heap-type +
TVar-producer, so non-heap and owned-producer args never inc regardless.

Disposition by call site (unchanged master gate, refined inc):

| site | incArgs | escMask | effect |
|---|---|---|---|
| TCall (direct) | 1 | callee's mask | inc escaping params only (elide borrows) |
| TCallIndirect | 1 | 0 (unknown callee) | inc all (conservative) |
| TTailCall / TTailCallIndirect | 0 | — | move, never inc |
| TTuple / TBuiltin | 0 | — | donation/scratch, never inc (T16d) |

### 2.3 The balance — elision turns leak into reclamation

Eliding a borrow param's inc does **not** touch the scope-end drop. The result
(verified, `be_reclaim`):
- **T16d**: caller binds `b` (rc 1) → inc at pass (rc 2) → callee borrows →
  scope-end drop (rc 2→1) → **leaks rc 1**.
- **T16F**: caller binds `b` (rc 1) → **no inc** → callee borrows → scope-end
  drop (rc 1→0) → **freed, reclaimed.**

The inc-and-its-balancing-drop invariant is preserved because the tier only
*removes* an inc whose balancing scope-end drop then reclaims instead of
re-balancing. No reference is left without a consumer; one is *avoided*. Where
the binding is itself tail-position-suppressed (no scope-end drop), eliding the
inc removes a pure no-consumer leak (still an improvement, no behavior hazard).

### 2.4 What does NOT change

- `tyIsDropTracked`, `incIfBorrow`, the scope-end drop, C's dead-path placement,
  emit — all unchanged. Borrow-inference only gates *whether* `incIfBorrow` is
  called at an arg site, via the precomputed mask.

---

## 3. Self-hosting and the soundness bar (§4.2 / arc standard)

`talma_tier16f/check-step.sh`, 23 gates:

- **Fixed-point holds first try** (gate 8): clif_B == clif_C at **542731 bytes**
  (T16d 544480; −1749 from elided incs). The borrow analysis self-hosts; no
  hazard recurred.
- **All standing instruments green**: external box/closure (9/9b), sharing
  dec-below-zero (10), MT-2 (11), closure sharing (12), C dead-path (13a/b/c),
  arg-inc regressions (14a/b/c — retain/ctor/aliased-param all stay sound under
  the child, proving borrow-inference did not re-break arg-inc's balance).
- **Fire-on-fault for THIS tier (gate 15, parent-vs-child, structural+runtime):**
  - (15a) **elision fires**: a direct-getField param's inc is present in parent
    T16d g() and **absent** in child T16F g() (structural), runs clean.
  - (15b) **escape not elided** (soundness): a getField-read-AND-stored param
    keeps its inc in the child, exit 7 (not 170 — eliding it would UAF).
  - (15c) **+1-leak → reclamation**: parent g() has inc+drop; child g() has
    drop-**only** (the box reclaims rc 1→0), exit 42.
- **Reclamation delta (honest):** **785 → 252 inc call sites** in the
  self-compile (−533, −68%) — the borrow params the compiler passes pervasively
  (direct slot/field reads). The +1 leak is substantially eliminated; what
  remains is (a) params that escape (correctly kept), and (b) borrow-through-a-
  call params the no-fixpoint cut conservatively keeps (§1.4). Named, not hidden.

---

## 4. Honest accounting

- **What's reclaimed:** non-tail-bound heap values passed to direct-read callees
  now reclaim at scope-end instead of leaking +1 (gate 15c).
- **What's still conservative (kept-inc, sound leak):** params that escape; and
  params borrowed only *through a call* (`mkX b` — the no-fixpoint limit, §1.4).
  The fixpoint refinement would capture the latter; it is a clean following
  step, not required for soundness.
- **Donations / raw containers:** unchanged (out of scope, T16d boundary).
- **MT-2 / dec-below-zero:** green — the tier removes incs, never decs; every
  remaining inc keeps its consumer. No over-drop possible (no drop added).

---

## 5. How param-drop and Perceus ride this (named, not scoped here)

- **param-drop** (the feature T16e found had no sound home under scheme (a)):
  borrow-inference is the owned/borrowed distinction it needed. A param proven
  to **escape via being owned-and-consumed** (a future refinement of the
  analysis: distinguishing "escapes by transfer" from "escapes by being the
  sole owner") is one a callee could drop. This tier delivers the *borrow* side
  (elide inc on borrow); the *own* side (callee drops a genuinely-owned param)
  is the following tier that rides this analysis. **Not scoped here.**
- **Perceus reuse**: needs an owned predecessor dropping at rc=1. Borrow-
  inference is what could let a rewrite pass own-and-consume its input (the
  reuse predecessor). Its dogfood is a constructed program (the inherited
  finding, verified §0). **The tier after; not scoped here.**

---

## 6. Enumeration extension (RC_INJECTION_ENUMERATION.md)

Reviewed before injection lands. Adds the borrow/own classification rule
(`paramEscapes` per Term tag), the conservative-to-borrow default and its
sound-relative-to-T16d argument, the one provably-borrow position (TGetField
target) and why every other position (esp. `store*` retain) is escape, the
no-fixpoint conservatism named as a following refinement, and the elision's
balance (leak→reclamation, the scope-end drop unchanged).

---

## 7. Scope boundaries (sharp)

- **Includes:** the borrow/own analysis (`paramEscapes` + borrow-sig table) and
  the arg-inc elision it enables (don't-inc-a-proven-borrow).
- **NOT the call-graph fixpoint** (borrow-through-a-call) — a clean following
  refinement; the single-pass cut is sound and reclaims 68% of self-compile
  incs. Surface if the auditor wants it split in or kept separate.
- **NOT param-drop** (the following tier; rides this analysis, §5).
- **NOT Perceus reuse** (the tier after; constructed-program dogfood, §5).
- **NOT** raw-container donation, nested-capture (finding 6).

---

## 8. Discipline / freeze criteria

- One feature (the borrow/own analysis + its arg-inc elision); diff ~212 lines,
  bounded by the tree-walk (not CFG dataflow).
- `tools/check.py` + two-build gate after every save — both green.
- Dogfood: the compiler's own proven-borrow arg-passes shed their +1 inc
  (785→252); fixed-point holds after.
- `frozen.clif` stays T16d's (544480) until freeze; immutable `tier16f-frozen`
  tag only once the §3 bar holds.
- No AI-attribution trailer.
- `check-step.sh` repointed at this tier's source + T16d seed (done); gate 15
  (borrow-inference fire-on-fault) added; gate 14 reframed as a standing
  regression check against the T16d parent (arg-inc is now in the seed).

The auditor substrate-audits when it stages — the scrutiny (per the prompt) is
the conservative-to-borrow soundness (no inc elided on a guess; only the
TGetField-target read proves borrow) and every classification verified against a
fired instrument (gate 15 + the probe matrix in `probe/`).
