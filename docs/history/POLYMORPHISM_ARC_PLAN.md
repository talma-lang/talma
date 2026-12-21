# Talma next-arc plan — the bounded polymorphism arc: "the last proof"

**Status:** strategic plan, 2026-06-06, post-T18 (reuse pillar closed). Frames the
next Talma arc. Not a tier PROPOSAL — the per-tier PROPOSALs are staged when the arc
opens. This records the MISSION-NARROWING and the arc's justification so the next
session (implementer or auditor) starts from the settled framing, not a cold re-derive.

## The mission, narrowed (the decision this arc serves)

Talma is NOT racing the reference project to host rumil. the reference project already expresses and type-checks
rumil (the sequencing GADT type-checks; generics + typeclasses codegen-complete;
GADTs/existentials landed) — verified against the reference project source 2026-06-06, see
[[reference-the reference project-current-state]]. What the reference project LACKS is RC codegen: its RC runtime
library exists but codegen emits zero retain/release, so generated programs leak
(the reference project corrected its own "RC landed" overstatement 2026-06-05; chartered as
`codegen_rc_wiring.md` — the the reference project auditor explicitly calls it "the Talma-recipe
slot").

So the two projects are COMPLEMENTARY: the reference project is type-system-ahead / RC-behind; Talma
(T18) is RC-ahead (borrow-default inference + static frame-limited reuse, built +
measured: C/Rust memory class, beats idiomatic C on allocation count, 1.7×C
alloc-bound) / type-system-not-started.

**Talma's remaining mission is the narrowest thing that closes the last open seam:**
every piece of the reference project's trifecta vision is proven IN ISOLATION (type system: the reference project
shipped it; speed bar: rumil-dart clears 4–14 MB/s with a CEK machine + GC, so the bar
is low and known-clearable; no-GC RC runtime: Talma T18 proved it monomorphically).
The ONE thing unproven is that **two proven things COMPOSE** — that borrow-default RC +
static reuse survives the polymorphic, GADT-cell shapes the type system produces. That
composition is the last proof. Demonstrating it converts "high confidence the reference project can
fulfil its vision" into "demonstrated end-to-end."

## The proof, scoped TIGHT (this is the key sizing decision)

The naive scope is "build generics → prove reuse under polymorphism." But the reference project's
**monomorphization** (cross-module generic mono at AOT codegen — CLOSED, verified)
DISSOLVES most of it: a monomorphized generic cell is concrete-sized again, so the
same-size-class static reuse gate already proven monomorphically just works — no
boxing, no dynamic fallback. Monomorphization can't avoid only ONE thing: **existential
GADT cells** (rumil's `Bind` node hides a type the program deliberately conceals; you
can't specialize away a hidden type). So:

**The last proof narrows to: does borrow-default RC + static reuse survive EXISTENTIAL
GADT cells** (the one shape monomorphization cannot flatten to concrete size)? That is
a far smaller, sharper question than "all of polymorphism."

**SHARPENED by the the reference project auditor (2026-06-07, verified against the reference project codegen):** an
existential cell is NOT a structurally different runtime object. the reference project lowers every
reference type — ADT, Custom, Variable, Skolem(existential) — uniformly to a boxed
`i64` pointer to the standard `[RefCount|TypeTag|Size|payload]` cell
(`the reference project_type_to_cranelift`, context.rs:733). So the existential difference is **purely
STATIC**: the runtime cell is identical to a concrete one; what changes is that the
**same-size-class uniqueness proof is BLINDED by the opaque type** — the compiler can't
see the size/shape through the hidden type. So the last proof is precisely: **can the
static uniqueness/size-class proof be discharged when the type is opaque, or must it
fall back to a runtime rc==1 check (Lorenzen dropru) for that one blinded case?** Note
the reference project's header already carries both RefCount and Size fields — so a runtime fallback
*can* check size dynamically if the static proof can't (the header has what's needed).
This means the re-probe should stress the **boxed-i64 cell where the static proof is
blinded**, not hunt for a weird cell shape — a cleaner, more targeted experiment.

Two outcomes, both valuable:
- **Static holds for existentials too** → the clean "static reuse on borrow-default"
  story scales fully; strongest possible recipe for the reference project.
- **Static does NOT hold for existentials** (the cell's size isn't statically known) →
  reuse falls back to Lorenzen's DYNAMIC dropru (runtime rc==1 check) FOR EXISTENTIALS
  ONLY; everything else stays static. Still the trifecta, slightly less clean — and
  this is exactly what the reference project needs to know before wiring RC codegen.

Either way the proof is the deliverable. The arc is bounded: build enough type system
to PRODUCE an existential cell, then re-probe reuse on it. NOT typeclasses, NOT
surface-shift, NOT a hosted rumil — those are off this mission.

## Proposed arc shape (tier numbering decided when the arc opens, per §13)

Justified by "stress the RC recipe," not "march to rumil":
1. **Generics (the bulk).** Type parameters, `data Foo[A]`. Conformance reference:
   the reference project's shipped generics (verified, exec-tested) — Talma's type-system tiers
   conform to the reference project's mechanism per the §1.6 lab framing, which DE-RISKS this (matching
   a working implementation, not inventing). Likely surfaces the polymorphic-array-typing
   bridge case (basic-checking-arc carry-forward). May split (the project's biggest
   type-system jump).
   - **Monomorphization decision:** Talma must decide mono vs uniform-repr. the reference project mono's;
     if Talma mono's too, most cells stay concrete and the RC recipe transfers cleanly.
     This decision IS part of the proof (it determines which cells reach the existential
     hard case).
2. **The GADT-existential slice.** Only enough GADT to express an existential cell (the
   `Bind`-node shape), since that's the one case that stresses reuse. NOT full GADTs if
   less suffices. Conformance reference: the reference project's just-landed skolem/escape-gate
   existential machinery (verify against it).
3. **The re-probe (the actual proof).** Re-run the reuse fork measurement on an
   existential-cell reconstruct workload: does static same-size-class reuse fire, or is
   the dynamic dropru fallback needed for existentials? Fired, instrumented, per the arc
   discipline ([[feedback-verify-inc-before-drop]]). THIS is the tier the whole arc
   exists for; the generics/GADT tiers are the substrate it needs.

## The bidirectional exchange (record it — it's mutual, not one-way)

the reference project→Talma improvements to the RC model, both verified-feasible:
- **Monomorphization** (the reference project has it) shrinks the hard reuse case from "all
  polymorphism" to "just existentials" — improves the model's reach for free.
- ~~Symbol discipline (the reference project PR #11415)~~ — **RETRACTED (Talma-side misattribution,
  caught by the the reference project auditor 2026-06-07): #11415 is a WASMTIME PR, not the reference project; the reference project
  has no inliner (TCO via return_call).** The inliner-namespace fix is Talma's to solve
  against upstream Cranelift (the `UserExternalNameRef` remap limitation, PR #11389);
  the reference embedder pattern is wasmtime's `FuncKey`↔`ir::UserExternalName` mapping,
  studied from wasmtime directly. Not a the reference project contribution. So the the reference project→Talma leg is
  monomorphization ONLY (which is real and landed).

Talma→the reference project: the borrow-default + static-reuse recipe (enumeration §1–§10, benchmark
evidence, Morphic/Lorenzen placement) — for the reference project's `codegen_rc_wiring` charter. See
the the reference project relay note.

## Off this mission (explicitly deferred / not Talma's job under the narrowing)

- Typeclasses, surface-shift, hosting rumil independently — the reference project owns these / already
  has them. Talma stops when the existential-reuse proof lands.
- The inliner / call-bound ~8×C axis — real, motivated (1.75× fib measured), known fix
  (symbol remap), but OPTIMIZATION not the proof. A later tier if wanted, off critical
  path. rumil-dart shows the speed bar is comfortably clearable without it.
- Dynamic-dropru fallback as a general feature — build it ONLY if the existential
  re-probe shows static doesn't hold (don't pre-build).

## Open decision for the user (not the audit lane's to make)

Whether, after the existential-reuse proof lands, Talma CONTINUES (toward its own rumil
host) or STOPS (mission accomplished: recipe transfer-complete, the reference project carries it home).
The narrowing makes "stop after the proof" a legitimate, arguably-primary option — a
NARROWING of Talma's identity from parallel-language to RC-proving-ground. Recorded as
the user's call; this arc is the same work either way (the proof is needed for both).
