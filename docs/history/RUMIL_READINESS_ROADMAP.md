# Rumil-readiness roadmap

**Derived view, not a source of truth.** The destination, the pillars, and the rumil-critical-path reasoning live in `DESIGN.md` §1.6 ("The concrete destination test: hosting rumil as it was meant to be"); that is authoritative. This file is the cross-arc planning view toward that test — it spans the RC/Perceus, polymorphism, and surface-shift arcs. If this and DESIGN.md disagree, DESIGN.md wins and this is stale.

**Tier numbers are tentative-illustrative, not pinned.** Per §13 (tier numbering is decided when the chain gets there) and the arc's own history (closures 4→7→5; the T16 series ran a/c/d/f/h/i plus findings-without-tiers; param-drop took eight attempts). The numbering below is the *plan shape*; intra-tier splits are substrate-decided per the per-tier PROPOSAL. Recording it does not pin it.

**The destination test:** host a rumil parser-combinator as it was meant to be — an immutable `data` sum of parser-node variants with GADT-refined result types, a `typeclass`/`impl` Functor/Applicative/Monad algebra over it, fast under heavy small-node churn, stack-safe by *direct recursion* (no CEK machine, no trampoline — Talma's TCO deletes that apparatus both existing rumils were forced to build).

---

## Pillars and status

| Pillar | rumil needs it for | Status |
|---|---|---|
| **True TCO** | Stack-safety by direct recursion — *deletes* the CEK/trampoline machinery (the subtractive pillar; the thing that hurt Scala/Dart rumil most) | ✅ Done, Day-1 (T1) |
| **Closures / first-class fns** | Higher-order combinators (`map`/`flatMap`/`f: A => Parser[B]`) | ✅ Done (closures arc, T11–T14b) |
| **RC lifecycle (correctness)** | Deterministic reclamation of immutable nodes, no GC | ✅ Done (T15–T16i; tracked-set lifecycle closed) |
| **Perceus reuse (the "fast" half)** | Immutable build-and-discard-many-small-nodes is *fast* — makes immutable rumil viable instead of forcing mutation | 🔜 **T16J (pairing analysis, NEXT) + T16K (reorder+token)** — a fusion pass, two tiers (see below) |
| **Generics** | `Parser[E, A]` is parametric; foundational, both below rest on it | ⬜ **T17** |
| **GADTs** | Per-variant result refinement on the `data` node sum (the typed parser, where Dart erases to `Object?`) — a *type-checker* capability | ⬜ **T18 / T19** (see order note) |
| **Typeclass / impl** | The Functor/Applicative/Monad algebra over the typed parser (Scala's `given Monad`) — an *abstraction-and-dispatch* capability | ⬜ **T18 / T19** (see order note) |
| **Brace-scoped ML surface** | rumil as it's meant to be *read* (low-ceremony combinator/Pratt surface) — **preferred, not technically required** | ⬜ **T20** (the finish, not the proof) |

**GADTs and typeclasses are independent siblings on generics — verified against the reference project (mycelium + `the reference project_core`).** the reference project's GADT refinement is local type-variable substitution from constructor return types (`(param_idx, refined_type)` witnesses, arm-local σ), with *zero* reference to the typeclass/dictionary machinery; associated types exist in the typeclass struct but are NOT the GADT mechanism. Dependency: `generics → {GADTs, typeclasses}`, the two not ordered relative to each other. So **the T18/T19 order is a free choice**, settled when the arc opens on grounds *other* than dependency (which is the cleaner standalone tier; which the dogfood wants first) — not "GADTs need typeclasses" or vice versa (both were wrong intermediate guesses; the the reference project source refuted them).

**Conformance clause (lab-era, per §1.6).** Because Talma's purpose here includes *proving rumil-in-the reference project viable*, the type-system tiers (GADTs, typeclasses, generics) **conform to the reference project's shipped mechanism**, verified against `the reference project_core` + mycelium — so "rumil works on Talma" is real evidence "rumil works on the reference project." This is the the reference project→Talma direction (live, now). It is scoped to the laboratory era (§1.6 sunset): if Talma is later retired as the reference project's lab and runs free, the conformance constraint lifts.

## Off the critical path

- **Effect rows** — NOT required to prove rumil. Memoization (packrat / left-recursion) is a *performance* feature, not correctness; neither existing rumil has effect rows. Memo-as-effect (truly-FP memoization) is a later refinement. Stays latest on §13.
- **capture-recurse** — the deferred closure-capture reclamation (RC arc); independent small refinement, not rumil-blocking.

## Planned sequence

**Perceus is TWO tiers, not one (re-scoped T16J pre-flight, 2026-06-04).** Talma's drops are scope-end `construct-then-drop` (`wrapScopeEndDrop`, verified); Perceus reuse needs `drop-then-construct` (free the cell to a reuse token, build the new value into it) — opposite orders. So reuse is a **fusion pass** (detect owned-dropped + same-shape-construct on a forward path, reorder, thread a token through a reuse-aware constructor), not an "rc==1 check at the construction site" (the prompt's wrong intuited shape; real Perceus uses a reuse token, never textual drop/malloc adjacency — Koka/Lean confirm). Borrow-inference-sized, split per the borrow-inference→fixpoint precedent:
- **T16J — reuse-pairing analysis.** Reports reorder-safe reuse pairs (owned-dropped value + same-shape construct, reorder crosses no use, preserves observable order). No behavior change; fired-verifiable. Consumes the layout (reuse target), the fixpoint (rc-1 eligibility), param-drop/dead-path (token locations).
- **T16K — reorder + token.** Consumes the verified pairs: the crwTerm reorder into drop-to-token-then-construct, the additive `CReuse` constructor variant (ABI-safe; `mk`/closures/indirect untouched), the rc==1 in-place emit. The "fast immutable" pillar completes here.

R-r-narrow (same (tNp,tNl) size class) per Koka/Lean; R-r-wide (cross-size-class slab) out of scope. Dogfood is a constructed rumil-shaped program (self-compile is vacuous — rewrites borrow, drops are scope-end).

```
   [DONE]  TCO · closures · RC-lifecycle (T1 … T16i)
              │
   T16J         Perceus reuse-pairing analysis  ← reports reorder-safe pairs (no
              │                                   behavior change, fired-verifiable)
   T16K         Perceus reorder + token         ← consumes the pairs; "fast
              │                                   immutable" pillar completes here
   T17          Generics             ← Parser[E,A] exists; both below rest on it
              │
              ├─ GADTs  ─────────────← typed data-sum nodes (per-variant result
              │  (T18 or T19)          refinement) — a type-checker capability
              │                        INDEPENDENT of typeclasses (the reference project-verified)
              ├─ Typeclass / impl ────← Functor/Applicative/Monad algebra over the
              │  (T18 or T19)          typed parser — abstraction-and-dispatch
              │                        INDEPENDENT of GADTs (the reference project-verified)
              │   ── AFTER BOTH: rumil is TECHNICALLY HOSTABLE ──
              │      (immutable · typed · fast · stack-safe-by-direct-recursion)
              │      (order between the two is a free choice — see order note)
              │
   T20          Surface-shift        ← rumil as it's meant to be READ
              │                        (preferred finish; proof already at T18/T19)
              ▼
        rumil-ready
```

**The line that matters:** after generics + GADTs + typeclass/impl (the T18/T19 pair, on top of T16 Perceus), Talma hosts a rumil that is immutable, typed, fast, and stack-safe-by-direct-recursion — the version Scala and Dart *couldn't* build, because what stopped them (no TCO → trampolines; weak/erased types → `Object?`; GC vs deterministic reclamation) is exactly what Talma has by then. That is the technical proof. T20 (surface) makes it *read* like rumil rather than S-expressions — the finish, not the proof.

## Watch-points (known, not pre-decided)

1. **GADTs and typeclass/impl are split because they are different kinds of feature AND independent (the reference project-verified).** GADTs is a *type-checker* capability (per-variant result refinement via local substitution; tightens what the checker proves), typeclass/impl is an *abstraction-and-dispatch* capability (a new declaration form + impl resolution). the reference project ships them as independent siblings on generics — GADT refinement uses none of the typeclass/dictionary machinery (verified mycelium + `the reference project_core`). So splitting is genuine one-feature-per-tier, and **the order between them is free** (settled on standalone-cleanliness / dogfood grounds, not dependency). My two prior intermediate guesses — "GADTs need typeclasses, so typeclasses first" and "type the nodes then build the algebra, so GADTs first" — were both wrong; the the reference project source refuted both (the dependency reasoning ran from the surface, not the substrate; the lesson is [[feedback-verify-inc-before-drop]]'s shape applied to type-system dependencies: verify against the shipped implementation, don't reason the dependency). Either of T18/T19 may itself split further (the polymorphism arc is the project's biggest type-system jump).
2. **T17 generics may itself surface prerequisites.** The basic-checking arc's `tEq` carries a Long-as-universal structural bridge (the one remaining bridge case) whose elimination is "polymorphic array typing" — plausibly part of or prerequisite to generics. The T17 PROPOSAL audits whether generics subsumes it.
3. **The Perceus dogfood is a constructed program**, not the self-compile (the compiler's own rewrites borrow — verified T16h — so no self-compile reuse-pairs). Opportunity: make that constructed program *rumil-shaped* (combinator-style build-and-discard-many-small-nodes), so Perceus's dogfood directly evidences the destination.
4. **The rumil port is a separate project, not a Talma tier.** Talma reaches rumil-ready; *writing* rumil-on-Talma is what readiness enables — and where the §1.6 laboratory work pays back to the reference project (the truly-FP rumil shape informs the reference project's parser).

## Construct-vocabulary note (target ≠ Scala spelling)

When mapping the Scala rumil's shape (the ML-family reference) into the target, strip the OOP/JVM half:
- Scala `enum` (sum) → Talma **`data` sum form** (`data Name = V1(...) | V2(...)`).
- Scala `case class` (product) → Talma **`data` product form** (`data Name { f: T; ... }`) — but `case class` is an OOP construct; only its record-of-fields shape survives, Talma builds no `class`/`extends`/inheritance (§1.5 omissions). `data` is the *general* ADT (sum or product), not "the sum-type keyword."
- Scala `given`/typeclass-instance → Talma **`typeclass`/`impl`**.
- Scala `extends`/traits/linearization → **nothing** (OOP, no target).
- Scala's `TrampolineOpt`/CEK heap-continuations/boxing → **nothing** (JVM stack/erasure accidents; Talma's TCO + unboxed Cranelift values delete them).

Scala 3 is a strong *type-level-shape* reference (GADTs, variance); its *construct vocabulary* is half-OOP and that half is noise for the target. Per [[feedback-subagent-findings-have-no-standing]]: shape reference, not requirements; strip the host accidents on sight.
