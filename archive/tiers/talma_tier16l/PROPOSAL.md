# T16L proposal: consume-side immutable-structure churn goes memory-flat (M1 alias-rebind + M2 borrowed-accessor-inc elision)

T16k closed the *drop* side: an owned, dead, not-transferred value reclaims at
frame end. But `churn_list` still leaks because the consumer never reaches
borrow-classification, so the structure is arg-inc-pinned and the spine carries an
unbalanced accessor-inc. This tier closes the *classification* side: prove the
consumer borrows, then elide the two inc sites that pin the structure — so a
combinator/FBIP consume (map/fold over an immutable list) is **memory-flat**.

> **One feature:** *consume-side immutable-structure churn is memory-flat.* Two
> co-required mechanisms (split would ship a tier that measures nothing — M1 alone
> is ~1%, M2 needs M1's classification to know what to elide):
> - **M1 — alias-rebind in `paramEscapesFix`.** A `match xs` lowers to
>   `(tLet g (tVar xs) ...)`; the bare `(tVar xs)` rebind reads as escape today,
>   spuriously escape-classifying every matched param. Fix: a pure rebind
>   (`val == (tVar np nl)`) transfers the escape question to the alias `(bnp,bnl)`,
>   it is not a retain.
> - **M2 — borrowed-accessor-inc elision.** A heap field accessor (`consT`) incs
>   the value it returns (the T15 borrow-producer-returns-owned contract). When the
>   result is bound and **tail-passed to a proven-borrow param** (the recursive
>   consumer), that inc is spurious — the callee borrows, the structural parent
>   still owns. Elide it (emit the raw `getField`, no inc) at exactly those sites.

> **Decisions against current state.** Decided against T16k (`tier16k-frozen`,
> b2825ba): the borrow fixpoint + `paramEscapesFix`/`calleeParamEscapes`, the
> accessor synthesis (`synthFieldAccessor`), T16k's pre-tail/scrutinee drop. All
> injection in crwTerm; emit stays type-free
> ([[project-t15-rc-injection-architecture]]). Per
> [[feedback-feature-not-mechanism]] the tier unit is the feature
> (consume-flat), not the mechanism count; M1+M2 are one feature.

> **Inverted soundness direction (the load-bearing pin).** T16k/T16i were "a
> missing drop leaks (safe)." M2 is an **inc elision — eliding a NEEDED inc is a
> use-after-free.** The global-disable throwaway broke the self-host fixed point
> (fired proof the accessor-inc is load-bearing somewhere), so M2's entire
> soundness rests on the borrow-gate being airtight. Conservative-to-escape:
> elide ONLY on proven borrow, keep the inc everywhere else. The freeze gate
> fires the UAF instrument (poison/dec-below-zero) on the elision itself, not just
> the leak close. M1 is a classification refinement (lower stakes, standard
> conservative-to-escape — it refines a bit that then gates existing
> elision/drop, it does not itself elide).

---

## 0. The pre-flight that scoped this (fired, in `talma_tier16l/`)

`PREFLIGHT_FINDING.md` + `probe_borrowtighten/`. The scoping sentence
("borrow-through-a-recursive-call on a derived value") was refuted by fired
probes: `callMH` (match, no recursion) incs its arg → escape; `callSI` (recursion
on `consT(xs)`, no match) does not → borrow. **Recursion was never the cause; the
T16h fixpoint already proves borrow-through-the-derived-tail.** The escape is the
match scrutinee rebind (M1). With M1, the spine still leaks via the accessor-inc
(M2). Fired composition:

| build form | M1+M2 | result |
|---|---|---|
| `buildLA` / combinator (cons-in-tail, rc=1 interiors) — **the rumil shape** | applied | **FULLY FLAT** (102K frees, live_final=0) |
| tail-recursive `build` (accumulator, rc=2 interiors) | applied | consume spine reclaims; construction spine leaks = **site 1, T16M** |

**The destination test settles the gate:** the rumil/combinator shape goes fully
flat under M1+M2. `churn_list.talma`'s residual is site 1 (the accumulator-passing
`build`, which the rumil shape doesn't use) — a *fixture artifact* of how that one
benchmark builds, deferred to T16M, not a T16L requirement.

## 1. M1 — alias-rebind (fired: self-hosts, gates green)

`paramEscapesFix`'s TLet arm currently: `(ior (escFix val) (escFix body))`. For a
match scrutinee `val = (tVar xs)`, `escFix(val) = 1` unconditionally — the spurious
escape. Refinement: when `val` is **exactly** `(tVar np nl)` (a pure rebind of the
tracked name to binding `(bnp,bnl)`), the name escapes iff the alias escapes:
recurse `paramEscapesFix(body, bnp, bnl, sigs)`. Don't add the bare-val escape.

Sound because a pure rebind aliases without retaining — `g` is read via
`getField`/accessors and dropped by T16k's scrutinee drop, never stored or
returned. The escape question genuinely transfers to `g`. Fired: makes
`sumList`/`mapInc` classify borrow; **self-hosts at a strong fixed point; all
standing gates match T16k.** (Lower stakes — it tightens a classification that
then gates the existing arg-inc elision and T16k drop; it does not itself remove
an inc, so a wrong tightening would over-drop/over-elide and be caught by the
existing UAF gates, not silently leak-or-crash a new path.)

## 2. M2 — borrowed-accessor-inc elision (the substantial, load-bearing mechanism)

**The leak (fired):** with M1, a single `sumList` over an N-list frees exactly 1
node (the head) regardless of N. `consT` returns `(talmaIncRc (getField p 16))`;
in the recursion the tail `t` is tail-moved into the (now borrow) recursive call,
which never drops that inc → every spine node sits at rc 2, the head's walker
cascade decs once to 1, leak.

**Why elision, not a dec (fired — Option A not B):** `t` is the tail-call
*argument*, so a pre-tail drop cannot fire on it (the name is used in the tail
call). The inc must be **prevented**, not undone. Confirmed: disabling the
accessor-inc + M1 → a single `sumList` frees all N+1 nodes (live_final=0).

**The surgical gate (TWO conjuncts — the airtight version, after the audit
finding).** Eliding `consT(g)`'s inc removes the decoupling between `t`'s lifetime
and `g`'s — the proposal's own "t carries only the structural-parent reference;
the parent reclaims it" is sound **only if the parent `g` actually outlives the
use of `t`.** The first-draft gate keyed only on `t`'s disposition and was NOT
airtight: it said nothing about `g`. So the gate has two conjuncts:

1. **(t's disposition)** `t` is used **only** as a tail-call argument to a
   parameter the fixpoint proves **borrow** (`calleeParamEscapes(C, j) == 0`), and
   nowhere else. AND
2. **(g's disposition — the audit finding)** `g`, the alias source, is itself a
   **borrow** — it must NOT be subject to a frame drop (T16k's pre-tail-drop or a
   scope-end drop) anywhere across `t`'s use. `t` inherits `g`'s ownership status:
   you may treat `t` as a pure borrow only if `g` is a pure borrow.

At a site satisfying BOTH, emit the raw `(tGetField (tVar g) slot)` (structural
read, no inc) in place of the inc'ing accessor call.

**Why conjunct 2 is load-bearing (fired counterexample, `cex_owned_g_alias_UAF`):**
`(let g (buildLA n) (let t (consT g) (useTail t)))` — `g` is a frame-local OWNED
value, `t` aliases its spine, `t` tail-passed to the borrow `useTail`. Under T16k
this emits `consT(g); talmaDropLst(g); return_call useTail(t)` — T16k **drops the
owned g before the tail call** (g dead below, consT is a borrow so the pre-tail
drop descends past it). Today sound *because* consT's inc kept `t` at rc1 across
g's cascade. Elide that inc under conjunct-1-only and the cascade frees the tail
node → `useTail` reads freed memory → **UAF** — the exact inverted-soundness
failure, reached through T16k's drop, not recursion. Conjunct 2 excludes it: `g`
is a let-bound owned binding, not a borrow, so the inc is KEPT. The `sumList` proof
satisfies conjunct 2 by construction — there `g` is the scrutinee gensym aliasing
the **borrow param** `xs` (owned upstream, never frame-dropped), which is *why* it
was sound, now encoded rather than accidental.

**Conjunct 2 (`g` alias-safe), DERIVED FROM THE INVARIANT — not patched.** Two
audit counterexamples hit the same hole one level out each time; that is the signal
the gate was being patched, not derived. So conjunct 2 is stated as the invariant
and the fired cases *confirm* it. **The invariant:** `t = consT(g)` points into
`g`'s spine and is freed when `g`'s refcount cascades to 0; so the inc may be elided
iff **`g` is never the target of a frame-drop-to-zero across `t`'s use** — i.e. `g`
is a pure borrow this frame neither owns nor drops.

**The `aliasSafe` predicate (a well-founded fixpoint on the let-binding chain):**

>     aliasSafe(b)  ⟺   (base-1) b is a param the fixpoint proves borrow
>                                 (calleeParamEscapes(self, b)==0), OR
>                       (base-2) b is a pure rebind (tLet b (tVar y) ..) and
>                                 aliasSafe(y)                        [the M1 shape], OR
>                       (rec)    b is an accessor result (tLet b (consT g') ..)
>                                 whose OWN inc is elided under this same gate
>                                 — i.e. C1(b) AND aliasSafe(g').

Conjunct 2 is `aliasSafe(g)`. **The (rec) case is the audit fix and the crux:** an
accessor result is alias-safe **iff its own inc is elided** — *not* merely if its
source is borrow-derived. An accessor result whose inc is KEPT is frame-owned and
droppable, full stop, regardless of where it came from. (The prior draft's "source
is borrow-sourced" conflated derivation with never-dropped — that was the second
hole.) The recursion walks the chain backward (finite: each step is an earlier
binding), bottoming at a true borrow param (base-1) or an M1 rebind of one
(base-2). `aliasSafe` is **conservative-to-keep-inc**: an unfound binding, an owned
producer (`buildLA`/ctor/`mk`), or any non-matching case → not alias-safe → inc
kept.

**Completeness — over BOTH T16k drop sites (the audit gap, closed).** The earlier
argument enumerated drop-causes against only **site 2** (`placeDeadDropPT`). T16k
has **two** drop sites; `g` could be dropped-to-zero by either, so both must be
covered. The invariant needed is `aliasSafe(g) ⟹ g not-dropped-to-zero across t's
use`, at site 2 AND site 3.

- **Site 2 (`placeDeadDropPT`, frame-end/pre-tail drop).** `g` is frame-end-dropped
  iff frame-owned and not drop-suppressed; the only suppression is tail-escape (`g`
  is the frame's tail *result*). Under C1, `t` is the tail-call *argument*, and a
  frame has ONE tail position — so `g` cannot also be the tail result. Within C1,
  `g`-escapes is impossible, and a frame-OWNED `g` would be dropped — so
  `aliasSafe(g)` (¬frame-owned: borrow param / M1 rebind of one / elided accessor)
  is exactly "`g` not site-2-dropped". The two counterexamples are precisely the
  frame-owned-`g` cases this excludes.

- **Site 3 (the match scrutinee drop).** When `g` is itself a *match scrutinee*
  (the base-2 case — the headline `sumList`/`mapInc` shape), T16k emits a site-3
  drop of `g`. But that drop is the **second half of the scrutinee inc/drop pair**:
  the match lowering emits `incRc(g)` at entry and `talmaDrop(g)` after the arm's
  accessors (verified emit: `v2=incRc(g) … v8=talmaDrop(g)`). The pair is
  **inc-balanced** — it bumps `g` from R to R+1 for the duration of the arm and
  unbumps to R; it **never drops `g` to zero** (R≥1, `g` held by its caller/parent).
  So site 3 does not free `g`'s spine, and `t = consT(g)` (M2-elided) stays valid.
  Crucially this does NOT rely on M1 *suppressing* site 3 — M1 leaves the scrutinee
  pair intact (verified: M1's sumList emit is byte-identical to T16k's; M1 only
  changes the *caller's* classification). The site-3 drop's inc-balance is what
  makes base-2 sound, and it is structural (the pair is always emitted together),
  not contingent on reclassification.

  **Fired (the audit's requested test):** base-2 `sumList` churn with `consT(g)`'s
  inc elided and site-3 active, under poison/dec-below-zero (instrument live,
  `talmaRcDebug=1`): **flat and clean** (51K/51K, live_final=0, no 134/135). The
  same instrument **does fire (exit 134)** on both `¬aliasSafe(g)` counterexamples
  when the elision is wrongly applied — so the instrument is discriminating, and
  the base-2 clean run is meaningful: site-3 does not free the elided alias's target.

So `aliasSafe(g) ⟹ g not-dropped-to-zero` holds at both sites (site 2 by the
frame-owned argument, site 3 by the inc-balanced scrutinee pair), and the hole
cannot recur a level further out: (rec) quantifies over the whole backward chain,
checking each link by the same invariant against both sites.

**Both fired counterexamples excluded BY CONSTRUCTION (confirmation):**
- *single-link* (`cex_owned_g_alias_UAF`): `g = (buildLA n)` — not base-1/2, not an
  elided accessor → `¬aliasSafe(g)` → C2 fails → inc KEPT → sound.
- *two-link chain* (`cex_chain_g_alias_UAF`): `g = consT(xs)` — `aliasSafe(g)`
  requires C1(g) ∧ aliasSafe(xs); but `g` is **non-tail-used** (it is the argument
  to `consT(g)`) → C1(g) fails → `g`'s inc kept → `¬aliasSafe(g)` → C2 fails for
  `t` → inc KEPT → sound. The chain test confirms the derived gate; it did not drive
  it.

**Inc KEPT (conservative) when** C1 fails (`t` scope-end-dropped / owned-param
tail-pass / multiply- or non-tail-used) OR C2 fails (`¬aliasSafe(g)` — owned `g`,
inc-kept-accessor `g`, unfound `g`) OR any disposition unknown. Default = keep the
inc (today's behavior, sound).

**Placement (emit-type-free, crwTerm).** Thread a `borrowEnv` (the set of
alias-safe names) alongside `env`/`borrows`: seed per-defn in `crwDefns` with the
borrow params (base-1); at each TLet, add the binder iff `aliasSafe` holds — base-2
(pure rebind of an in-env name) or (rec) (accessor result whose own inc this gate
elides). At a TLet `t = (heap accessor on g)`, elide (emit raw
`(tGetField (tVar g) slot)`) iff `g ∈ borrowEnv` (C2) AND
`tailPassedToBorrowOnly(body, t, borrows)` (C1). The self-reference is consistent:
`t` enters `borrowEnv` exactly when its own inc is elided — the env-extension test
and the elision test are the *same* predicate at the binding site, so (rec) is not
circular, just one decision computed once. (Needs accessor→slot recovery; if a
registry is cleaner than re-deriving the slot, surface it — but the invariant, the
`aliasSafe` fixpoint, and the completeness argument are the substrate-fixed part for
audit.)

## 3. Fired verification (two-arm, UAF-instrument on the elision)

**Arm A — consume-churn reclaims (the win):**
- rumil/combinator shape (`buildLA`-built map/fold churn): **FULLY FLAT** (fired
  102K/0 under the throwaway). This is the freeze headline.
- single `sumList`/`mapInc` over an N-list: frees all N+1 nodes (live_final=0).

**Arm B — the elision is sound (the load-bearing re-test, UAF instrument fired):**
- **The base-2 site-3 case (the audit's requested test — THE headline soundness):**
  `base2_sumlist_churn` — plain `sumList` churn where the M2-elided alias source `g`
  IS the match scrutinee (base-2), so T16k's site-3 drop fires on `g`. Under
  poison/dec-below-zero (instrument live): **flat and clean** (fired 51K/51K,
  live_final=0, no 134/135) — confirming the site-3 scrutinee inc/drop pair is
  inc-balanced and never frees the elided alias's target. This is the case the
  completeness gap was about; it is now fired, not asserted.
- **The C2 counterexamples — BOTH levels (the audit findings):**
  - *single-link* `cex_owned_g_alias_UAF` — owned frame-local `g` (`buildLA`),
    borrow-accessed, tail-passed to a borrow consumer, composed with T16k's pre-tail
    drop of `g`. Gate must **KEEP the inc** (`¬aliasSafe(g)`: owned producer).
  - *two-link chain* `cex_chain_g_alias_UAF` — `walk(xs) = let g=consT(xs) in let
    t=consT(g) in useTail(t)`; the intermediate `g` is frame-owned-and-dropped
    (non-tail-used → its own inc kept). Gate must **KEEP `t`'s inc**
    (`¬aliasSafe(g)`: an accessor result whose own inc is kept). This is the
    transitive case the single-link cex doesn't cover.
  - Under poison/dec-below-zero: both run clean (inc kept by construction). If the
    (rec) case reverted to "source borrow-derived", the chain case **fires the UAF**
    (`useTail` reads `g`'s cascade-freed tail). The tests confirm the derived gate.
- **Poison/dec-below-zero must NOT fire** on any *elided* site under the churn +
  the standing sharing/MT-2 suite — proving the elided inc was genuinely unneeded
  (the value was `aliasSafe`, parent-owned upstream).
- **The inc is KEPT where either conjunct fails:** owned-param tail-pass, a
  scope-end-dropped accessor result, a multiply-used result (C1), AND both
  `¬aliasSafe(g)` counterexamples (C2) — verify the inc still emits (structural grep
  + clean run).
- **Self-host strong fixed point** (the global-disable broke it — the surgical
  version must restore it; the primary soundness signal that the gate is airtight).
- **All standing gates green** + T16k's transfer-guard gates (18a/b/c) unchanged.

**Freeze gate (measured, per finding-1):** the rumil/combinator consume-churn flat
(live_final=0, frees track allocs); `churn_list.talma` residual = site 1 (T16M),
stated honestly. The UAF instrument fired on the elision is the soundness gate,
not the leak number alone.

## 4. Scope boundaries

- **M1 + M2 only** (consume-side: alias-rebind + borrowed-accessor-inc elision).
  **NOT** M3 / site 1 (construction-side, the accumulator `build` over-inc — T16M,
  deferred since T16k round-3; the rumil shape doesn't need it). **NOT** Perceus
  reuse. **NOT** the convention.
- Conservative: elide only on BOTH conjuncts (t borrow-tail-passed-only AND
  g ∈ borrowEnv); keep the inc everywhere else. Worst case reclaims nothing new —
  sound, self-hosts.
- One feature (consume-flat); the soundness-isolation question
  ([[feedback-feature-not-mechanism]]) is asked explicitly here: M1 is
  low-stakes (classification refinement caught by existing gates), M2 is the one
  UAF-instrument-gated elision — a single elision mechanism per freeze, so the
  gate fires one new UAF surface confidently, not two. M3 (a *second* elision) is
  correctly a separate freeze.

## 5. Soundness bar owed (§4.2)

- The M1 alias-rebind + M2 elision gate as a written enumeration extension
  (recipe-quality) — extending `RC_INJECTION_ENUMERATION.md` (§8).
- Self-host strong fixed point (the airtight-gate signal).
- The two-arm fired — **especially Arm B's UAF instrument on the elision**
  (poison/dec-below-zero silent on elided sites; inc kept where borrow unproven).
- All standing gates + T16k 18a/b/c green.
- Reviewed before injection code lands. Scrutiny: the M2 two-conjunct gate
  airtightness — BOTH `t` borrow-tail-passed-only AND `g ∈ borrowEnv` (the audit
  finding: `t` inherits `g`'s ownership; eliding a needed inc through T16k's drop
  of an owned `g` is the UAF), proven by the `cex_owned_g_alias_UAF` Arm-B case;
  and the destination-shape flat measurement (rumil/combinator, not the
  `churn_list` fixture literal).
