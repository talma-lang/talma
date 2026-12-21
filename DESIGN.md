# Talma — Design

**Direction update (2026-12-18).** `docs/TOOL_LANGUAGE_PLAN.md` is authoritative where this document conflicts with it. Talma is a small, self-hosting functional programming language; the current plan builds a family of command-line data tools as the first practical target for library and performance work, not as a definition of the language. The reference project laboratory role (§1.6) and the P2 pause lift condition are retired; the §13 arc ladder is superseded by the plan's phase order. The sections below are kept as history and the earlier destination framing.

**Talma** is the language and the compiler. The name is Quenya, meaning *base, foundation, root* (from ✶talam, "flat space, platform"). Source files use the `.talma` extension.

## 1. Premise

Build a compiler as an **unbounded chain of minimal tiers**. Each tier is a small diff over the previous one, written in the previous tier's source language, and required to compile its own source. The Dart bootstrap is a scaffold, not a tier — it gets deleted once T1 stands on its own.

The aim is to walk the chain and learn what each increment costs. The work itself is held to the same quality bar as any other project here — readable code, intentional design, careful tests at boundaries — and that bar doesn't move because the project is exploratory. What *is* relaxed is external pressure: there's no deadline, no shipping obligation, and the project can be put on hiatus and resumed without penalty.

### What Talma is becoming

The destination matters as much as the methodology. Talma's eventual surface and featureset target a particular ML-family shape: the discipline of strongly typed pure FP languages like Haskell (sum types over class hierarchies, exhaustive pattern matching, no nulls, no exceptions, immutability default, typeclasses for abstraction over types) carried in a syntax close to Scala 3 (brace-scoped, no significant whitespace, low ceremony at the call site). The combination should read as familiar to programmers from either tradition, and to programmers from broader curly-brace-language families.

These preferences are the designer's, not derivations from the methodology. The methodology — the chain of self-hosting tier diffs — could in principle deliver other shapes. The ones it's aimed at delivering here are these. A reader with different preferences could re-run the same methodology with different choices and produce a different language; the methodology and the destination are independent.

The strong-typing commitment in invariant 7 is one specific instance of these preferences: the destination featureset reaches what Haskell-like languages support at the type level (variance, HKTs, GADTs, associated types, effect rows). The path is incremental per the methodology; the strength of the endpoint is the commitment.

### What the chain is exploring

Tier discipline forces feature interactions into a serial order: each tier introduces or adopts one piece, freezes, and the next tier builds on top. An integrated design pass resolves interactions simultaneously: every feature is considered against every other before any of them ship. The two approaches reach different conclusions sometimes. Whether tier discipline can deliver some degree of additional separation between feature landings than an integrated pass permits — enough that some individual features land more cleanly than they would under integrated design, even if some still surface interactions — is one of the things the chain is exploring. The bet is for marginal improvement on some features, not clean serialization across all of them. If interactions surface that genuinely require revisiting an earlier tier, the read-only-after-freeze invariant forces the revisit into a new tier rather than back-edits to the frozen one. That path is part of the experiment, not a failure mode.

## 1.5. Target surface and featureset

**Direction update (2026-12-18):** the target below is narrowed to the tool-language featureset in `docs/TOOL_LANGUAGE_PLAN.md`; this section is kept as the earlier anchor.

The methodology is what the chain explores; the target is what the chain is converging toward. Both belong here in concrete form so neither has to be reconstructed from elsewhere.

### Target surface

Brace-scoped, ML-family, no significant whitespace. Specifically:

**Top-level forms.** File-as-module (no `module Name` declaration; the file path is the module name).

```
fun name(params): ReturnType { body }                          function definition
fun name[A: Constraint](params): T where A: ...                with constraints
external fun name(params): ReturnType                          FFI declaration
val name: Type = expr                                          immutable binding
type Alias = Existing                                          type alias (only)
data Name = Variant1(...): Name | Variant2(...): Name          sum type (per-variant result-type
                                                                annotation required; doubles as
                                                                GADT mechanism when it specializes
                                                                a type parameter)
data Name { field1: T1; field2: T2 }                           product type
typeclass Name[A] { fun method(...): ... }                     typeclass declaration
impl Name[T] { fun method(...) { body } }                      typeclass implementation
import Name.{a, b}                                             selective import
import Name.*                                                  wildcard import
import Name as Alias                                           aliased import
```

**Expression forms.**

```
if cond { then } else { else }               if expression
match scrutinee { case Pat => body, ... }    pattern match
val name = expr; expr                        local binding
{ expr1; expr2; expr3 }                      block (last expression is value)
(x: T) => body                               lambda
expr.field                                   field access
expr(args)                                   function application
```

**Symbols (one symbol, one meaning):**
- `:` — has type
- `->` — function type at the type level (`Int -> Bool`)
- `=>` — produces this value at the term level (lambda body, match arm)
- `=` — binding or sum-variant separator inside `data`
- `|` — sum-type alternative
- `&` — constraint intersection at parameter-bound level only (`[A: Show & Eq]`); not used at the value level

**Patterns.** Wildcards (`_`), variant constructors with positional binders (`Some(x)`), nested patterns, tuple patterns. Guards, or-patterns, range patterns are future-tier extensions.

**Visibility.** Three states: `public` / `internal` / `private` (default).

### Target featureset

The target shape is **the ML-family peer of Haskell, OCaml, Gleam, and Rust** — distinctive where principled, conformant where sensible. The eventual type system reaches what the strongly typed pure FP family supports at the type level:

- **Strong typing.** Sound, no escape hatches, types carry real guarantees.
- **Immutable by default.** `val` bindings; no `var` keyword. Mutation lives in scoped builder patterns (mutable collections that convert to immutable; locally-scoped imperative shells around pure cores). The functional core / imperative shell separation is principled, not aesthetic.
- **Sum types and pattern matching** as the primary abstraction (no class hierarchies; no inheritance; no subtyping-as-dispatch).
- **Variance** (covariant / contravariant / invariant) on type parameters.
- **Higher-kinded types** (`F[_]`, `Bifunctor[F[_, _]]`).
- **Full GADT refinement** — per-variant result-type annotations enable type-parameter refinement at pattern-match sites.
- **Typeclasses with associated types** as the abstraction-over-types form (no MPTC + functional dependencies; associated types is the sole form).
- **Effect rows** with handler-based control. Algebraic effects with CPS compilation. Effects are capabilities tracked in function types (e.g. `fun greet(name: String): Unit / IO`); handlers are user-definable library code rather than keyword/built-in constructs. The direction is decided; the surface syntax (separator spelling, perform/resume operations, handler block shape) is open until the arc lands.
- **Currying by default** with multi-argument call-site sugar. `add(3, 4)` is sugar for `add(3)(4)`; partial application is natural rather than a library function. The semantic model is OCaml/Haskell-style curry-underneath; the call surface is `add(3, 4)`-style developer-voice.
- **Constraint syntax.** Inline `[A: Show & Eq]` for the common case; `where` clauses for complex multi-constraint signatures.
- **Primitive types:** `Int` (32-bit signed), `Long` (64-bit), `Short`, `Byte`, unsigned siblings, `Float`/`Double`, `Boolean`, `Char`, `String`, `Unit`. Per invariant 7.

The deliberate omissions from this target:
- No null. No exceptions. No subtyping outside variance on generics.
- **No casting mechanisms.** No `asInstanceOf`, no `cast<T>(x)`, no unchecked downcasts. Casts assert types the checker couldn't verify; that's a lie at the language level. GADT refinement carries proofs through pattern matching where casts would otherwise be tempting.
- No JVM/class-based machinery: `class`, `case class`, `case object`, `given`, `extends`, linearization, mixin composition. Sum types, typeclasses, and pattern matching cover the use cases.
- No value-level union types (`String | Int`) or value-level intersection types (`A & B`). Use sum types and constraint composition respectively.
- No refinement types at the surface. (A future project — or a future tier of Talma if and when the prerequisites converge — could explore them.)
- No monad transformers. Effect rows replace them.

### How this guides the project, and how it doesn't

This target is an **architectural anchor**, not a tier prescription. The chain converges to this shape; individual tiers do not work backwards from it.

**What it guides:**
- Whenever a tier introduces a new construct, the construct's eventual shape is informed by this target. If a tier introduces match patterns, they look like the target's match. If a tier introduces type declarations, they fit into `data` body shapes. The chain doesn't invent surface that conflicts with the target.
- Reference material stays grounded against the target. When the type checker arc tightens, it's tightening *toward* this featureset. When the parser is rebuilt, it's rebuilt for *this* surface.
- Decisions about ordering between arcs are informed by what the target needs. Closures before polymorphism (the latter has type-level features that need first-class functions to be meaningful). The surface-shift arc lands when the source shape genuinely benefits, not earlier.

**What it does NOT do:**
- Pre-decide tier boundaries. Each tier still earns its scope by what the previous tier's freeze surfaced. This target says *what* the chain is converging to, not *when* each piece arrives.
- Constrain how a piece is implemented. The methodology (small diffs, fixed-point checks, dogfooding) shapes implementation; this target shapes outcome.
- Override the option-preservation discipline. If a tier's substrate audit surfaces that some target featureset would preclude better options, the tier raises that — the target is not sacred, but diverging from it requires explicit justification, not implicit drift.

The methodology and the target are independent in principle: a different designer could run the same methodology toward a different target and produce a different language. They're paired here by the designer's preference, and the pairing is what makes the chain go somewhere specific rather than meandering.

## 1.6. Engine-level commitments

**Direction update (2026-12-18):** the the reference project laboratory framing and its sunset clause in this section are retired; see `docs/TOOL_LANGUAGE_PLAN.md` for the current direction.

§1.5 names what Talma is becoming at the surface and featureset levels. This section names what Talma is becoming at the engine level: the runtime model, the memory discipline, and the relationship to the reference project's substrate.

### The engine destination

The aim is pure FP, ergonomic, without performance tradeoffs. Each historical FP language has paid for the trilemma somewhere. Haskell takes purity and ergonomics, paying in lazy evaluation's predictability cost. OCaml takes purity and performance, paying in effect ergonomics. Rust takes performance and ergonomics-for-systems, paying in purity. The bet here is that 2026's accumulated work (Perceus reuse-on-refcount-one in Koka, FBIP in Lean 4, algebraic effects with handler-based control, modern linear/affine type machinery) reaches a point where the trilemma can be refused rather than chosen between. The chain is not claiming the bet is won. It is claiming the bet is worth running carefully, eyes open to both well-established ground truths and modern developments, willing to experiment when modern developments suggest a historical tradeoff was contingent on a context that no longer holds.

This is a claim about the destination, not about any individual tier. Each tier still earns its scope from substrate. The destination commitment guides which substrate questions are worth investigating when an arc surfaces them.

### The concrete destination test: hosting rumil as it was meant to be

The engine destination has a specific proving artifact: **a Talma that can host a `rumil` parser-combinator system implemented the way rumil was always supposed to be — truly FP, immutable, and fast.** The existing rumils (Dart at `rumil-dart/`, Scala at `Rumil/`) realize the combinator abstraction but compromise it against their hosts; the destination is the version with the compromises removed. This artifact is the confluence test for several arcs, and analysing it pins which arcs are on the rumil-critical-path and which are not.

**Required pillars (the rumil-critical-path), in dependency order:**
1. **Fast immutable RC — reuse of dead immutable cells.** A combinator builds and discards enormous numbers of small immutable nodes; without *reuse* (writing a fresh value into a cell whose last owner just died, in place of malloc+free), immutable construction is the thing that's too slow, which is *why* the Scala/Dart versions reach for mutation. In-place reuse of dead cells is the mechanism that makes immutable-and-fast non-contradictory. (The RC-completion arc; reuse is its optimization payoff.) **The flavor of reuse is a convention fork, not pre-decided — see "What the RC-completion arc actually built" below.** The arc *aimed* at Perceus reuse-on-refcount-one (Koka/Lean-4 FBIP) when it opened (2026-05-26), but what it built is borrow-default with annotation-free static inference, and the reuse reachable from *that* convention is **Lorenzen-style frame-limited** reuse (ICFP 2022 — gated on a static dead-into-consumer proof), not Perceus's dynamic owned-default rc-1 check. (Note: frame-limited reuse is Lorenzen/Koka-lineage, NOT Morphic — Morphic is the inc-elision half and explicitly did not implement reuse; see "What the RC-completion arc actually built" below.) Either flavor satisfies this pillar (fast immutable construction); which one Talma lands is the open destination bet recorded below. What is *required* here is the performance property (immutable construction not paying malloc-per-node), not a specific reuse algorithm.
2. **Generics.** The combinator type is parametric — `Parser[E, A]`. It does not exist without type parameters. (Polymorphism arc; prerequisite for GADTs.)
3. **GADTs.** rumil's typed-result refinement — each parser-node variant refines the result type (a `Succeed` variant resulting `Parser[Nothing, A]`, a `Many` variant resulting `Parser[E, List[A]]`). The Scala rumil expresses this as an `enum Parser[+E, +A]` with per-case `extends` refinement (`Types.scala:49–73`) — but **that is Scala's spelling, not the target shape.** The parser nodes are a *sum* of variants; in Talma/the reference project sums are expressed by **`data`** — the single algebraic-data-type declaration that covers *both* sum and product (§1.5: `data Name = V1(...) | V2(...)` for a sum, `data Name { f1: T1; f2: T2 }` for a product). Scala uses two constructs here — `enum` for sums and `case class` for products — and only the first maps cleanly: **`case class` is an OOP construct** (a `class` with object-machinery, FP affordances bolted on because the JVM is object-oriented underneath), and Talma builds no `class`/`case class`/`extends`/inheritance at all (§1.5 deliberate omissions — by not building the OOP prerequisites, not by choosing against them). A Talma `data` product is a **record / tagged tuple, not an object** — only the record-of-fields shape of a Scala `case class` survives the mapping; its object machinery has no target. (Scala reaching for `case class` for products is itself a JVM/OOP accident, the same category as its trampolines and boxing — Talma's `data` product is the non-OOP shape.) The parser-node type uses `data`'s sum form, and its **per-variant result-type annotation is the GADT mechanism** (§1.5: the per-variant `: T`-style annotation doubles as GADT refinement when it specializes a type parameter). The combinator algebra Scala writes as `given Monad[[A] =>> Parser[E, A]]` is, in the target, **`typeclass` + `impl`** — a separate abstraction-over-types layer, not part of the `data` declaration. So the target shape is: the node type as a **`data` sum with GADT-refining variant annotations**, plus **`typeclass`/`impl`** for the Functor/Applicative/Monad algebra — NOT a single enum, and `data` is the general ADT form (sum or product), not "the sum-type keyword." GADT refinement is exactly where the Dart version *compromises* (type-erases to `Object?` through its continuation chain, recovering types only at cast-heavy boundaries). Without it you get a stringly/untyped parser, not rumil-as-it-should-be. (Polymorphism + typeclass arc; the last *required* type-system pillars.)

**Already satisfied — and subtractively, the biggest one:** **true TCO (Cranelift `return_call`, Day-1 since T1).** This is the pillar Talma was born with, and it is the single most important one for rumil, because it *deletes machinery* both existing rumils were forced to build. The Dart rumil is a defunctionalized **CEK machine** — every sub-parse rides a *heap-allocated continuation chain* instead of the host call stack (`rumil-dart/.../interpreter.dart`); that machine exists *solely* to be stack-safe on a host without tail calls (5M sequential `~` without overflow). The Scala rumil builds the same workaround as a manual `Frame` array (`TrampolineOpt.scala`). **Both are host accidents, not the FP ideal — and Talma's TCO removes the need for either.** A Talma rumil with `return_call` is stack-safe by *direct recursion*; the CEK/trampoline apparatus vanishes. Per the strip-implementation-accidents discipline below: **a future rumil port must NOT port the CEK machine — it is the compromise, not the design.** The rumil-on-Talma is *simpler* than either existing version, not merely faster.

**Off the rumil-critical-path:**
- **Effect rows** — NOT required to prove rumil. Memoization (packrat / left-recursion seed-growth) is a *performance* feature of the parser, not a *correctness* feature of the combinator abstraction; neither existing rumil has effect rows and both realize the core. A truly-FP *memoized* rumil (memo-as-effect rather than mutable table) is a later refinement, not the proof. (Effect-rows arc stays latest on the ladder.)
- **Brace-scoped ML surface (§1.5)** — **preferred but not technically necessary to prove rumil.** Proving rumil is hostable (immutable, typed, fast) is a semantic/engine property — RC-with-reuse + generics + GADTs + TCO, all expressible in the current S-expression surface. An S-expression rumil *is* rumil, proven. The surface is required for rumil-as-it-was-meant-to-be-*read* (the low-ceremony combinator/Pratt operator surface per [[reference-rumil-pratt-blueprint]]) — it is the ergonomic finish, not the technical proof. Prefer-yes (completes "the way it should be"), necessary-no (the hard part — the part Scala/Dart couldn't do — lands without it).

**Priority stack toward the rumil destination:** RC-completion / reuse (now) → generics → GADTs → [surface-shift, preferred finish]. Effect-rows deferred off-path. This is an arc-ordering commitment toward the concrete destination test; per the ladder (§13) tier numbering and intra-arc shape stay substrate-decided, but the rumil-critical-path is what makes these arcs the priority ones after RC-completion.

### What the RC-completion arc actually built (and why it is not Perceus)

The RC-completion arc opened (2026-05-26) aiming at **Perceus** — owned-default precise reference counting with reuse-on-refcount-one (Koka, Lean 4 FBIP). That was the right call against the conditions at the time: no borrow inference existed, the ownership convention was open, and Perceus was the named modern mechanism for fast immutable RC. The arc then built borrow-inference-first, because that is what the measured leaks demanded — and borrow-inference-first is a *different system*. This subsection records the recognition (raised 2026-06-05) honestly, against the conditions that produced it, rather than smoothing it into a retrospective "we always meant this."

What the arc built, placed on three axes:

- **Mechanism: Swift/ARC-shaped.** Runtime `inc`/`dec` operations with compile-time elision of the ones proven unnecessary — *not* Perceus's owned-everywhere precise counting, and not a static-only scheme. Inc/dec-with-static-elision is ARC's shape.
- **Method: Morphic-shaped.** The ownership facts come from **whole-program, annotation-free static inference** (`paramEscapesFix`, the borrow fixpoint) — not from programmer annotations the way Swift gets them (`consuming`/`borrowing`). Annotation-free inference is Morphic's defining method, and it is the deeper commitment of the two — it is also *why the arc has been hard*: Talma infers what Swift makes the programmer declare.
- **Convention: borrow-default.** The default is *borrow* (a callee borrows; the owner up the frame stack reclaims), with transfer the marked exception. This was vindicated repeatedly across the arc — every leak traced to dec-side incompleteness or inc-imprecision, never to a wrong convention — and **owned-default was refuted, not deferred.** This is the axis where Perceus is the odd one out: Perceus is owned-default; Morphic and Swift both lean borrow-default.

Best single anchor: **Morphic-lineage** (method is the load-bearing commitment, and annotation-free inference is what the arc actually built). Swift is the mechanism cousin.

**Inc-elision and reuse are two SEPARATE halves — the literature splits them, and so must this framing (corrected 2026-06-06 against the primary papers; an earlier draft conflated them under "Morphic").**
- **Inc/dec ELISION** (eliminating rc operations via borrow inference) is **Morphic's** contribution (Brandon/Driscoll/…/Aiken, OOPSLA 2026): borrows-with-lifetimes + fully-automatic annotation-free inference, 75–100% of rc-increments eliminated, 1.48× geomean. **Morphic explicitly did NOT implement reuse** (its baseline is "Perceus minus reuse"). This is the half Talma's T16f–T17 borrow inference matches.
- **In-place REUSE** (destructor-then-constructor reuses the allocation, generalized rc-1) is **Perceus / Ullrich-de Moura / Lorenzen**, NOT Morphic. **Lorenzen & Leijen "Reference Counting with Frame Limited Reuse" (ICFP 2022)** is the robust form and Talma's reuse-tier blueprint: `dup` the fields out, `dropru` to a reuse token (address if unique at runtime, else NULL), `Cons@r` reuses-in-place-or-mallocs; drop-specialization inlines the token away when uniqueness is statically known; **frame-limited** = peak memory ≤ constant × stack-frame-depth (the safety guarantee). See [[reference-rc-reuse-lineage]].

**The reuse fork, restated correctly.** Perceus reuse-on-rc-1 is a *dynamic* runtime unique-check; it presumes owned-default (the cell is owned at the construct so the check can pass). Borrow-default means the combinator-churn cells are proven *borrowed*, so a naive dynamic rc-1 check finds them non-unique (the input spine is pinned at rc≥2 — fired, the T18 pinning probe) and reuse fires on nothing. **What's reachable from the built borrow-default convention is reuse gated on a STATIC dead-into-consumer proof** (Lorenzen's drop-specialization fast-path, made the default rather than a specialization) — fired sound by the transmute-in-place experiment (`talma_tier18/TRANSMUTE_PARENT_PROBE.md`: mallocs halved, flat, correct, gated on input-dead-into-map ∧ consumed-into-output). Frame-limited reuse (Lorenzen) is the published safety frame for it.

**The open destination bet (a §1.6-level commitment, recorded when made).** Is the reuse goal Perceus-aimed (convention must flip to owned-default, borrow-default was the *means*) — or is the real shape **both halves together: Morphic-style borrow-default inc-elision + Lorenzen-style frame-limited static reuse**, with owned-default Perceus surviving only as a fork? The current lean is the latter: that combination — borrow-default + annotation-free whole-program inference + static frame-limited reuse — is a point in the design space **no language ships as a default** (Morphic has elision-not-reuse; Perceus/Koka has reuse-but-owned-default-with-a-runtime-check; Swift needs annotations). A self-hosting compiler reaching it by inference, on the trilemma-refusal thesis, is the existence proof §1.6 aims at — and the fired transmute result suggests the static-reuse half is *more* aggressive than Lorenzen's dynamic dropru (no runtime check where uniqueness is statically proven). The bet is unsettled and the call is the project's to make, not the arc's to drift into.

(Arc-name housekeeping: "Perceus/RC arc" in working notes and §13 should be read as "RC-completion arc" pending this resolution. The tier work — drop-completion, borrow-tightening — is correctly named at the mechanism level regardless of which reuse fork lands.)

### Talma as a laboratory for the reference project's projected substrate

The Talma-the reference project coupling has previously been framed narrowly: Talma is a testing ground for the reference project's parser architecture. The expanded framing: Talma is a testing ground for parser architecture AND for runtime-semantics work that the reference project has either queued or not yet committed.

The discipline requires distinguishing where the reference project's substrate actually sits. the reference project has two layers: the Rust-side bootstrap (`the reference project_core/`) which exists to reach self-hosting, and the eventual mycelium-side self-hosted the reference project which is the destination. Bootstrap-shipped substrate is evidence about what works under Rust's constraints; it is not automatically a destination commitment. Many patterns the reference project carries on the Rust side are pragmatic implementation choices that mycelium-the reference project may or may not preserve once self-hosting frees the design from Rust's type-system shape. The distinction is load-bearing: anchoring Talma to the Rust-side bootstrap as if it were the destination silently inherits implementation accidents.

Five evidentiary anchor levels surface in audits, in roughly decreasing strength:

- **Mycelium-shipped.** the reference project's self-hosted code has this. Strongest anchor: the pattern survived the bootstrap-to-self-hosting transition, which means it was not a Rust artifact. Rare today because self-hosting is in progress, but the strongest signal when it exists.
- **Rust-shipped plus mycelium-design-committed.** The bootstrap has it AND the design docs commit to keeping it post-self-hosting. Strong anchor for treating it as destination shape, with the bootstrap as an early implementation of that shape.
- **Rust-shipped, mycelium-uncommitted.** The bootstrap has it but the design has not committed to its survival. Evidence about implementation feasibility under Rust's constraints, not a destination commitment. Talma should especially not silently inherit at this level, because the reference project itself has not decided.
- **Mycelium-design-queued.** Design docs commit to it but no implementation exists. Anchor is the design doc plus the predecessor work the doc cites. (**RC's anchor level refreshed 2026-06-06 against the reference project source — see the note below; RC has moved off "design-queued" toward "library-shipped, codegen-unwired."**)
- **Mycelium-design-intent, implementation-uncommitted.** The destination shape the reference project wants but has not drafted how to land. Frontier; predecessors' work in the broader field becomes the anchor.

The discipline asymmetry follows. Where the reference project has shipped on the mycelium side, Talma anchors to it. Where the reference project has shipped only on the Rust side AND the design has committed to the shape's survival, Talma anchors with the bootstrap-as-evidence-of-feasibility framing. Where the reference project has shipped on the Rust side but the destination is uncommitted, Talma can lead; the Talma experiment is exactly the kind of evidence the eventual mycelium decision will weigh. Where the reference project has design-queued but unshipped, Talma can land it earlier, principled, and feed lessons back. Where neither project has substrate, the predecessors' work is the verification anchor.

The lower ceremony of Talma's tier discipline (smaller diffs, fixed-point gates, dogfood every tier) is opportunity, not authority. Talma leading where the reference project has not is principled when substrate-honest audit can carry the work; it is rushing-ahead when audit cannot. The ambition is bounded by "where we can without rushing" rather than open-ended.

**The flow runs both ways, asymmetric by layer and by timing.** The laboratory is not one-directional. A concrete goal sharpens this: Talma exists, in part, to *prove that rumil-in-the reference project is viable* (§ "The concrete destination test"). For that proof to transfer, the two layers behave differently:

- **Type-system semantics (GADTs, typeclasses, generics): the reference project → Talma, live, now.** the reference project has *shipped* these (verified mycelium + `the reference project_core`: GADT refinement is local type-variable substitution from constructor return types, independent of the typeclass/dictionary machinery; generics → {GADTs, typeclasses} as independent siblings). Because the proof is "the reference project's type system can host rumil," it transfers only if Talma's type system works the *same way* — so on this layer Talma **conforms to the reference project's mechanism**, verified against `the reference project_core` + mycelium. This is the one place the audit question flips from "what does the destination want unconstrained" to "does this match how the reference project does it." Strip the reference project's *host* accidents (below); match the reference project's *type-system semantics* here.
- **Runtime/host (RC, reuse, closure layout): Talma → the reference project, implementation-only.** Talma's *worked implementation* — the mechanism, the soundness reasoning, the findings trail (this is why the RC arc's fired-instrument discipline and enumeration artifacts matter: they make the work a transferable *recipe*, not just running code) — is a candidate-promotion to *the reference project's roadmap*. **Implementation/mechanism only — never the reference project's surface** (Talma proves what's buildable underneath; it does not design what the reference project looks like), and Talma stays host-optimal (Cranelift single-allocation closures, etc.) — the reference project adapts the recipe to its host rather than Talma pre-fitting Rust. "Talma overtakes the reference project" means implementation-depth, explicitly not surface or language-identity leadership.
  - **the reference project-state refresh (verified against source 2026-06-06; supersedes the prior "the reference project has Perceus design-queued, unshipped" + "deferred until the reference project self-hosts" framing — those were stale by ~months).** Reality per [[reference-the reference project-current-state]]: the reference project's mycelium EXISTS and `cap build` compiles all 42 modules end-to-end (self-hosting meaning-1 complete); generics + cross-module monomorphization + typeclass dispatch are codegen-complete and exec-verified; GADTs/existentials are landing live. **RC, however, is library-only with codegen UNWIRED** — the reference project corrected its own "RC landed" overstatement on 2026-06-05 (`4bb0bc4`): the `RcPtr`/`the reference project_adt_release` runtime exists and is unit-tested but codegen emits ZERO retain/release, so generated programs allocate-and-leak; the gap is chartered (`codegen_rc_wiring.md`). **Consequence:** Talma and the reference project are *complementary*, not Talma-trails-the reference project — the reference project is type-system-ahead / RC-behind, Talma is RC-ahead (built + measured + reuse, T18) / type-system-not-started. The Talma→the reference project RC recipe is no longer a someday-deferred transfer: the reference project is approaching the point it can consume it. But Talma's RC is monomorphically-proven and the reference project is polymorphic, so it transfers as a **design/mechanism reference** (enumeration + benchmark + Morphic/Lorenzen placement + the explicit "polymorphic reuse is the open question"), not a drop-in port — which is itself an argument for Talma building its own generics next (to prove RC survives polymorphism before the recipe is relied on).

**This relationship is Talma's current mode, not its definition.** The conformance-to-the reference project constraint is scoped to the laboratory era. When the reference project is fully featured and self-hosting, the lab role can be retired and Talma may run free — diverge from the reference project, become its own language, follow wherever the methodology leads without the conformance constraint. That path is preserved, not foreclosed: per §1's methodology/destination independence and invariant 7's option-preservation, the the reference project pairing is a chosen current arrangement, not an identity claim. Nothing here defines Talma's limits; it describes what serves both projects now.

### Strip implementation accidents from inherited substrate

When Talma considers inheriting a the reference project pattern, the audit question is not "does the reference project have this." The question is "which anchor level is this at, and is this pattern destination-essential or bootstrap-pragmatic." the reference project compiles through Rust's type system; Talma compiles to Cranelift directly. Patterns the reference project's bootstrap carries because Rust required them (`Box<dyn Fn>`'s pointer-to-pointer composition, RC-as-separate-allocation-from-payload, object-safety constraints on closure types) are not what mycelium-the reference project will necessarily keep and are not what the destination wants. Talma's question is the natural-shape one: what does the destination want when neither Rust's type system nor any other implementation language constrains it?

**Closure layout is the worked example.** Rust forces `Box<RcPtr<T>>`-shaped composition because `dyn Fn` is unsized (so it needs `Box` for indirection), shared ownership of the captured environment needs `Rc`, and Rust's type-system-level constraints around object-safety and ownership prevent collapsing the layers. None of those constraints apply to Talma. Talma's typeCheck knows the FnSig at every `TCallIndirect` site (T11 substrate); there is no `dyn Fn`. Talma compiles to Cranelift directly; there is no object-safety. Talma can lay closures out as a single allocation: `[refcount | fn_ptr | captured_0 | captured_1 | ...]`. One malloc per closure. RC operations touch one cache line. Captured values dereferenced from known offsets. This is the natural shape — what C function pointers plus refcounted structs have always permitted — and it is the destination shape for Talma. The Rust-shaped composition is not on the option-space; the Talma-side question is decided. (How refcounting integrates into emit, whether reuse-on-refcount-one analysis lands in the same tier as plain RC or as a follow-up, and how the layout extends to other heap shapes like tagged tuples and eventual strings, are separate substrate questions for the runtime-semantics arc.)

For other inherited patterns, the question is open per arc. The default is conservative when no engine-level commitment in §1.6 settles it: when in doubt, take the reference project's shape, since the Rust-side bootstrap shipped it because it works, and rejecting "it works" without substrate is itself an accident. The audit's discipline is to name the framing level explicitly when divergence is on the table: which anchor level the inheritance claim is at, and whether the divergence-from-the reference project-shape is grounded in destination-essential reasoning or in stripping a Rust-shaped accident. Implicit framing pre-commits silently. Explicit framing lets the user see what is being weighted.

### The imperative shell is bootstrap debt, not a permanent floor

The compiler's own implementation is, today, an imperative shell: malloc'd tables mutated in place (the vt, the function table, the borrow-signature table), `storeI64` threading, hand-managed buffers. This is sanctioned by §1.5's functional-core / imperative-shell separation, and it is the only substrate the early tiers have — there is no immutable-collection library, no `val`/builder vocabulary, no surface-shift yet. Writing the RC and borrow-analysis tiers in this shell is correct: they are *building the machinery that will later let the compiler stop being imperative*, and imposing functional-iteration discipline on them now would be fighting the substrate for aesthetics.

But the shell is **debt to be discharged, not a permanent floor.** The failure mode this commitment guards against is *FP-surface-only*: doing the surface-shift arc (S-expression → brace-scoped ML) while leaving the imperative core intact underneath — `val`-looking bindings over still-mutated tables, pattern-matching over still-mutable state. Surface-shift converts syntax; it does **not** by itself discharge this debt. The strong-typing-and-immutability endpoint (invariant 7, §1.5) is FP-all-the-way-down, not FP-at-the-surface.

The forcing function is the dogfooding invariant (§2.4): every tier rewrites ≥1 site to use the feature it adds. So once the prerequisites exist — mature RC with in-place reuse making functional-update *performance-neutral* with hand-mutation (the §1.6 trilemma-refusal bet, cashed; whichever reuse fork lands per §1.6), plus immutable-collection and pattern-matching vocabulary — the later arcs' dogfood criteria should drive the compiler's own internals from mutate-in-place toward construct-and-reuse. At that point there is no performance excuse left for the imperative shell; if the self-hosted compiler still mutates its tables in place, that is the project having failed its own thesis, and it is visible, not hidden.

**The checked direction:** "the self-hosted compiler is FP-all-the-way-down" is a freeze-criterion-level goal for the arc that has the prerequisites (post-reuse, post-immutable-collections, post-surface-shift), not a standing aspiration. The diagnostic to watch in the interim: the compiler should hold steady or *decrease* in mutate-in-place density as RC matures, never increase. An arc that makes the core *more* imperative without a substrate-forcing reason is moving the wrong way and the audit names it. Until the prerequisites land, the shell stays — sanctioned, bounded, and recorded as debt with a named discharge point, not normalized as permanent.

### How this guides the project, and how it doesn't

**What it guides:**

- When a tier's substrate question hits memory management, allocation strategy, runtime representation, or effect lowering, the trilemma-refusal commitment shapes what counts as a good answer. Tiers that quietly accept the trilemma, picking two and writing off the third, surface as the failure mode the audit can name.
- When inherited substrate from the reference project carries Rust-shaped patterns, the auditor's question becomes which anchor level the pattern is at. Bootstrap-pragmatic patterns whose mycelium-side survival is uncommitted are candidates for divergence; design-committed patterns are candidates for inheritance with the bootstrap-as-feasibility framing.
- When an arc could land more ambitiously than the reference project currently has but the reference project has the design queued or open, the option to lead is on the table, weighed against the discipline cost of leading without source-anchoring.

**What it does NOT do:**

- Pre-decide tier shape. Each tier still earns its scope from substrate, including these engine-level questions. "Reuse is on the destination" does not mean "the next runtime-semantics tier ships reuse"; it means when the implementer's PROPOSAL drafts an RC tier, reuse-analysis (frame-limited or Perceus-flavored per the §1.6 fork) is on the option-space rather than out of scope.
- Override the option-preservation discipline. Engine-level ambition that would close off later moves is the failure mode, same as surface-level decisions that do.
- License rushing-ahead. Talma leads only where substrate-honest audit can be done. The bet is principled because predecessors have shown the way and historical tradeoffs are contingent; the bet is reckless if Talma claims to know the path before substrate confirms it.

## 2. Core invariants

These are non-negotiable. Everything else in this doc is derived from them.

1. **Each tier is a diff.** One feature, ideally. Soft cap: ~500 LOC of net change in the compiler source.
2. **Each tier is written in T_(N-1)'s source language.** T_N's compiler binary doesn't exist yet at authoring time.
3. **Each tier self-hosts.** T_N compiles its own source and produces a byte-identical binary to the one T_(N-1) produced from it (fixed-point check).
4. **Each tier dogfoods.** At least one site in T_N's compiler source is rewritten to use F, the feature T_N adds. This is part of the freeze criterion, not optional.
5. **No host runtime.** Output is self-contained Cranelift-emitted machine code. The compiled program does not depend on Rust runtime crutches — no Rust trampolines, no host-language `Box<dyn Fn>` machinery threaded into emit. (This is a statement about what gets emitted, not a pre-commitment about Talma's own closure representation. The natural-shape question for Talma's runtime — single-allocation closure layout vs pointer-to-pointer composition — is the kind §1.6 leaves open per arc.)
6. **TCO is Day-1 semantics.** A `TailCall` AST node exists from T1 and lowers to Cranelift `return_call`.
7. **Strong typing is the eventual endpoint, with an option-preservation discipline along the way.** Once the tier ladder reaches a type system (T9+), the endpoint is sound typing without escape hatches; types carry real guarantees. The specific featureset (GADTs, HKTs, variance, associated types, effect rows, etc.) is not pre-committed; each is discovered or rejected by the tier that proposes it. The discipline at every decision juncture is option-preservation: the question to ask is "what does this choice preclude or make harder later?", not "what is Talma?" or "what is Talma not?" Identity-claiming framings diverge the project from what it's meant to be; in early tiers the option-preservation answer should usually be "not much," because the prerequisites for most controversial features haven't been built yet. Soft exclusion via not-building-prerequisites is fine and expected (we will not build class inheritance or other OOP concepts because we will not be building the prerequisites for them). Hard exclusion via "Talma will not have X" is the failure mode. **Primitive-type vocabulary, however, aligns with the reference project's surface:** when Talma reaches a tier introducing a primitive type, the name and width match the reference project's — `Int` = 32-bit signed, `Long` = 64-bit signed, `Short` = 16-bit signed, `Byte` = 8-bit signed; unsigned siblings `UInt`/`ULong`/`UShort`/`UByte`; `Float` = 32-bit, `Double` = 64-bit; `Boolean`, `Char`, `String`, `Unit`. This is naming-and-width alignment, not featureset alignment. T1's lowercase `i8`/`i32`/`i64`/`ptr`/`noreturn` are CLIF-mnemonic-style placeholders that survive until the tier introducing the real surface vocabulary. **Note on the current surface:** the S-expression syntax visible at T1-T8 is a placeholder. The chain converges to the brace-scoped, ML-family surface described in §1; nothing in the current Lispy shape pre-commits Talma to staying Lispy. The surface-shift tier (or set of tiers) is on the illustrative ladder in §13; its specific shape is open per §15.
8. **After freeze, a tier is read-only.** Bug fixes ship as T_(N+1) or a named point release.

## 3. Self-hosting protocol

Per-tier rhythm:

1. Implement feature F by editing T_N's compiler source (a copy of T_(N-1)'s, in T_(N-1)'s language).
2. Build T_N: run T_(N-1)'s binary against T_N's source. Output: a T_N binary.
3. **Fixed-point check:** run T_N's binary against T_N's source. Output: a second T_N binary. The two binaries must be byte-identical.
4. **Dogfooding:** rewrite ≥1 site in T_N's compiler source to use F. Repeat steps 2 and 3 — fixed-point must still hold after dogfooding.
5. Snapshot. Tier is frozen.

## 4. Exceptions to self-hosting

Strict self-hosting works for additive tiers. There are three shapes of tier where it bends or breaks. Each one is named explicitly so we know what we're walking into.

### 4.1 Restrictive tiers (type checkers, exhaustiveness, totality)

**The problem:** T_N narrows what programs are accepted. T_(N-1)'s compiler source — which becomes T_N's compiler source — is unannotated and likely doesn't satisfy the new restriction.

**Options when we hit one:**
- **Split the tier.** "T_N: feature warns" then "T_(N+1): feature errors." Self-hosting at T_N is normal because warnings don't reject programs. The annotation work happens in T_(N+1) as part of its dogfooding.
- **Budget 2-3× a normal tier.** Implement the checker AND annotate the entire compiler in one tier. Acceptable when the annotation surface is small.
- **Add an opt-out escape hatch** (`@unchecked`, `unsafe`, etc.) that T_N's own source uses everywhere, deleted incrementally in later tiers.

**Default policy:** split, unless the annotation surface is genuinely tiny.

### 4.2 Runtime-semantics tiers (RC replacing leak, arena replacing libc, GC, etc.)

**The problem:** T_N changes how memory or syscalls work. The compiler's own allocation patterns must survive the change. Self-hosting still works — the source compiles fine — but verifying correctness requires more than fixed-point.

**Required additions for these tiers:**
- The fixed-point check is necessary but not sufficient. Add a memory-behavior smoke test (e.g., compile a non-trivial input and check no leaks/double-frees under the new regime).
- Budget 2× a normal tier.

### 4.3 The bootstrap exception (T0 → T1)

**The problem:** T0 is Dart. It does not self-host because it cannot — Dart is not the chain.

**Resolution:** T0 is a bootstrap, not a tier. The freeze criterion at T1 is different:
- T0 (Dart) compiles T1's source → T1 binary A.
- A compiles T1's source → T1 binary B.
- **A == B** (byte-identical).
- Once this holds, **T0 is deleted from the build graph.** Dart never runs again.

This is the only tier-transition that requires deleting the previous tier's compiler.

## 5. The bootstrap pipeline

```
[Dart T0]                 disposable scaffold; deleted at T1 freeze
   |
   |  produces .clif text
   v
[Rust assembler]          ~30 lines using cranelift-reader + cranelift-object
   |
   v
[T1 binary]               unityped i64, S-exprs, leak, recursive descent
   |
   |  builds itself; fixed-point holds
   v
[T2 binary]   one feature
[T3 binary]   one feature
[T4 binary]   ...
```

The Rust assembler is permanent (or replaced by self-emitted object writing in a much later tier). It contains zero compiler logic — purely `parse_functions(text) → ObjectModule::define_function → .o`.

## 6. The core calculus (T1)

Seven AST nodes. Every later language feature desugars into these.

1. **`Let(name, value, body)`** — variable shadowing, no mutation.
2. **`If(cond, then, else)`** — branching, lowers to block-arg merge.
3. **`Call(func, args)`** — non-tail call, Cranelift `call`.
4. **`TailCall(func, args)`** — Cranelift `return_call`. Required because tail-position detection is a tree-walk, not CFG analysis.
5. **`Tuple(...)` / `GetField(tuple, idx)`** — unboxed memory aggregation, positional access only. **Runtime dependency:** `Tuple` lowers to a `malloc` call followed by per-slot `store.i64`. The compiled program must import `malloc` via `(extern "malloc" ((size i64)) ptr)` for any tuple construction to succeed; the emitter looks up `malloc` in the program's function table and dereferences the result. T1+ self-source declares this extern; user programs using `(tuple ...)` must too.
6. **`Switch(scrutinee, [(tag, body), ...], default)`** — integer-tag dispatch, lowering directly to Cranelift's `br_table`. No fallthrough, no string matching, no destructuring — strictly "given an integer, jump to one of N blocks." Avoids forcing pattern matching to lower into a chain of nested `If(icmp_eq(GetField(x,0), tag_const), ...)` expressions.

   `Switch` is a **core IR node, not part of the surface language's identity.** Surface-level users write `if`; later tiers (T5+) add `match`. Both desugar to Switch internally. The only place `(switch ...)` is written by hand is T1's compiler dispatching on its own AST tags — a transient concession that goes away once T5's `match` exists and T1's compiler is rewritten to use it.
7. **`Builtin(op, args)`** — direct mapping to Cranelift numeric/comparison ops.

**Why Switch is in the core (not desugared to If-chains):** the original draft proposed nested `If`-chains as the only tag-dispatch mechanism. That works but makes pattern matching at T5/T6 generate quadratic code and forces the optimizer to recognize the pattern. Putting `Switch` in the core costs one Cranelift lowering case at T1 and pays off forever.

**What's deliberately absent:**
- No closures (T7 territory).
- No types (T9+).
- No named fields (sugar; later tier).
- No match expressions (sugar over Switch + GetField; T5).
- No strings as a primitive — bytes via libc `malloc`/`memcpy` until a later tier introduces a real type.

## 7. T1's surface

### 7.1 Top-level forms

```
(extern <c-name> (<param>...) <ret-type>)        ; libc function import
(extern-data <c-name> <type>)                    ; libc data symbol import (e.g., stdout)
(data <name> <bytes>)                            ; static byte data, in T1's namespace
(defn <name> (<param>...) <ret-type> <body>)     ; function definition
```

Where:

```
<param>    ::= ( <ident> <type> )
<type>     ::= i64 | i32 | i8 | ptr | noreturn
<bytes>    ::= "..." (string literal)  |  [ <int>... ] (raw byte list)
```

`noreturn` is only legal as a return type and only on functions that must not return (e.g., `exit`).

### 7.2 Expressions

```
<expr> ::= <integer-literal>
        |  <ident>
        |  (let <ident> <expr> <expr>)
        |  (if <expr> <expr> <expr>)
        |  (switch <expr> ((<int> <expr>)...) <expr>)   ; cases + default
        |  (tuple <expr>...)
        |  (get-field <expr> <int>)
        |  (addr-of <data-name>)
        |  (<builtin> <expr>...)
        |  (<fn-name> <expr>...)
```

Builtins (recognized by elaborator, mapped 1:1 to Cranelift):
- Integer arithmetic: `iadd`, `isub`, `imul`, `idiv`, `irem`, `ineg`
- Bitwise: `iand`, `ior`, `ixor`, `ishl`, `ishr`, `iushr`
- Comparisons: `icmp-eq`, `icmp-ne`, `icmp-lt`, `icmp-le`, `icmp-gt`, `icmp-ge` (signed by default; unsigned variants get `u` prefix later if needed)
- Memory: `load-i8`, `load-i32`, `load-i64`, `load-ptr`, `store-i8`, `store-i32`, `store-i64`, `store-ptr`

Anything not matching a special form or a builtin is a function call.

### 7.3 Tail calls

**Auto-detected by the elaborator.** A call is in tail position if it is:
- The body of a function, OR
- The `then` or `else` branch of an `if` whose result is itself in tail position, OR
- The body of a `let` whose result is itself in tail position, OR
- An arm or default of a `switch` whose result is itself in tail position.

Tail calls lower to Cranelift `return_call` with `CallConv::Tail`. Non-tail calls lower to `call` with `CallConv::Tail` for internal functions or `CallConv::SystemV` for externs.

No `tailcall` keyword. No `notail` escape — if it turns out we need one, it gets added in a later tier.

### 7.4 Strings and byte data

Static byte data is declared at the top level with `(data <name> ...)` and addressed with `(addr-of <name>)`. There is no inline string sugar in T1. A later tier can add `(cstr "...")` as a pure surface elaboration that gensyms a `data` declaration; T1's core does not need it.

String literals support exactly four escape sequences: `\n`, `\0`, `\\`, `\"`. Anything else is a parse error. Arbitrary bytes use the `[ <int>... ]` form. Additional escapes can be added in a later tier as a purely additive lexer change.

### 7.5 Calling conventions

- **Internal `defn` functions:** `CallConv::Tail`. Required to support `return_call`.
- **`extern` functions:** `CallConv::SystemV`. T1 emits explicit conv on each external call.
- **`main`:** `CallConv::SystemV`, called from libc's `_start`.

Cross-convention tail calls are not legal. The elaborator emits a non-tail `call` whenever an extern is invoked, even in tail position.

### 7.6 Runtime dependencies

T1 links libc and uses these symbols:

| Symbol | Use |
|---|---|
| `malloc` | AST node allocation (deliberate leak: never paired with `free`) |
| `memcpy`, `memcmp` | Byte manipulation |
| `read`, `write`, `open`, `close` | I/O for source files and `.clif` output |
| `exit` | Termination |
| `fputs`, `fprintf` | Error reporting |
| `stdout`, `stderr` | Default streams for messages |

Linking libc is a deliberate trade: it saves us writing per-arch syscall stubs in `.clif` and gives universal availability. The cost — extern calls using `SystemV`, not `Tail` — is acknowledged and bounded.

### 7.7 Parser strategy

Hand-rolled recursive descent on S-expressions. No combinator library — `rumil` is Dart and doesn't apply at T1. The lexer recognizes parens, integer literals (decimal, hex with `0x`), string literals with the four escapes, byte-list brackets, identifiers (kebab-case allowed), and whitespace/comments (`;` to end of line).

### 7.8 Size budget

LOC estimate for T1's compiler source: 1500–2500 lines. Hard ceiling: 3000. If we hit the ceiling, T1 is doing too much and should be split.

## 8. The Dart Tier 0 (bootstrap)

T0's scope is **derived from T1's surface in §7**: compile exactly that language, no more.

### 8.1 Invocation interface

T0 is a single-input, single-output compiler:

```
tier0 <input.talma> -o <output.clif>
```

One source file in, one `.clif` file out. Multi-source programs are handled by invoking T0 once per file and linking the resulting `.o` files with `ld`. This interface is the same one T1 inherits, and the same one every later tier inherits — multi-file orchestration is a build-system concern, not a compiler concern. When a future tier adds a real module system, it adds symbol resolution semantics on top of this interface; it does not change the interface.

**Unknown name policy at T1:** if a call references a name that is neither `defn`'d nor `extern`'d in the current file, T0 emits a hard error. Treating unknowns as implicit externs is a 5-line elaborator change in a future tier when we want it.

### 8.2 Module breakdown

```
talma_tier0/
├── bin/
│   └── tier0.dart           # entry: argv → read source → emit .clif → exit
├── lib/
│   ├── lex.dart             # bytes → tokens
│   ├── parse.dart           # tokens → Surface
│   ├── surface.dart         # Surface AST
│   ├── elab.dart            # Surface → Term, with tail-position threading
│   ├── term.dart            # Term AST (the 7 core nodes + literals/vars)
│   ├── env.dart             # persistent Env: name → SSA value-id
│   ├── codewriter.dart      # block + value id allocators, output buffer
│   └── emit.dart            # Term → .clif text via the CodeWriter
├── test/
│   ├── lex_test.dart
│   ├── parse_test.dart
│   ├── elab_test.dart
│   ├── emit_test.dart
│   └── golden/              # smoke-test sources + expected .clif
└── pubspec.yaml
```

| Module | Responsibility | Inspired by |
|---|---|---|
| `lex.dart` | byte stream → tokens; the four escapes, `;` line comments, kebab idents, hex/decimal ints, byte-list brackets | rumil primitives |
| `parse.dart` | tokens → Surface; recursive descent over S-exprs | — |
| `surface.dart` | sealed `SExpr` ADT: `SInt`, `SIdent`, `SString`, `SByteList`, `SList`, each with source-position | doxa `surface.dart` |
| `term.dart` | sealed `Term` ADT: `TLet`, `TIf`, `TCall`, `TTailCall`, `TSwitch`, `TTuple`, `TGetField`, `TAddrOf`, `TBuiltin`, `TLitInt`, `TVar` | doxa `term.dart` |
| `elab.dart` | two-pass: pass 1 collects function/data signatures from top-level forms; pass 2 elaborates bodies, threading the `inTailPosition` flag | doxa `elab.dart`, the reference project `expr.rs:2031` |
| `env.dart` | persistent linked-list Env mapping source names to allocated SSA value-ids | written from scratch |
| `codewriter.dart` | owns `int nextBlockId`, `int nextValueId`, the output `StringBuffer`, knows the current function's calling convention so emit can generate `return_call` correctly | — |
| `emit.dart` | walks Term, returns the value-id of the result; appends instructions to the CodeWriter as a side effect | doxa `eval.dart` `_drive` shape, retargeted to text |

### 8.3 Two-pass elaboration

**Pass 1 — header collection.** Walk top-level forms only. Build:
- A function table: `name → (param-types, return-type, calling-conv)`.
- A data table: `name → (size-in-bytes, payload)`.
- An extern table for both functions and extern-data.

**Pass 2 — body elaboration.** For each `defn`, walk its body. Resolve names against the tables from pass 1. Thread the `inTailPosition` flag down. Produce a `Term`.

Two passes means call sites can refer to functions defined later in the file, which T1's compiler will need.

### 8.4 The CodeWriter pattern

`emit.dart` does not return strings. It calls methods on a CodeWriter and returns the value-id of the result.

```dart
String emitTerm(Term t, Env env, CodeWriter cw) {
  switch (t) {
    case TLitInt(:final value):
      final v = cw.freshValue();
      cw.write('  $v = iconst.i64 $value\n');
      return v;
    case TBuiltin(op: 'iadd', args: [a, b]):
      final va = emitTerm(a, env, cw);
      final vb = emitTerm(b, env, cw);
      final v = cw.freshValue();
      cw.write('  $v = iadd $va, $vb\n');
      return v;
    // ...
  }
}
```

`If` and `Switch` allocate merge blocks via `cw.freshBlock()` and emit explicit `jump merge_block(result)` from each branch. Block parameters (not phis) handle the merge.

### 8.5 What T0 does *not* do

- No type checking. T1 is unityped i64; declared types are advisory until T9.
- No optimization. Cranelift handles it.
- No error recovery. First error stops compilation with a useful message.
- No pretty errors. `<file>:<line>:<col>: <reason>` is the bar.

### 8.6 Reference smoke tests

Two programs drive T0 development, in order:

1. **Factorial.** Exercises `defn`, `let`, `if`, `icmp-eq`, `isub`, `imul`, recursive call (both tail and non-tail), `extern exit`. No data sections. Verifies the control-flow + arithmetic + tail-call path. Expected behavior: compile, run, exit code is `fact(N)` mod 256.
2. **Hello world.** Exercises `data`, `addr-of`, `extern fputs`, `extern-data stdout`, `extern exit`. No tail recursion. Verifies the data-section + libc-extern path.

A passing smoke test means: T0 produces a `.clif`, the Rust assembler produces a `.o`, `ld` links it against libc, and running the binary gives the expected output. Both smoke tests must pass before T0 is considered ready to compile T1.

## 9. The Rust assembler

Permanent. Stable. ~30 lines.

```
fn main() -> Result<()> {
    let text = read_to_string("out.clif")?;
    let funcs = cranelift_reader::parse_functions(&text)?;
    let isa = cranelift_native::builder().unwrap().finish(...)?;
    let mut module = ObjectModule::new(ObjectBuilder::new(isa, "out", ...)?);
    for func in funcs {
        let id = module.declare_function(&func.name, Linkage::Export, &func.signature)?;
        let mut ctx = Context::for_function(func);
        module.define_function(id, &mut ctx)?;
    }
    let bytes = module.finish().emit()?;
    std::fs::write("out.o", bytes)?;
    Ok(())
}
```

**Constraint:** pin matching `cranelift-codegen` and `cranelift-reader` versions across the Dart emitter and the Rust assembler. The `.clif` text format is versioned with the codegen crate.

## 10. Verified thefts from existing projects

Each of these has been audited against the actual source.

| From | What | Where | Status |
|---|---|---|---|
| the reference project | `in_tail_position` flag threaded through codegen | `the reference project_core/src/codegen/expr.rs:2031` | ✓ Use as-is |
| the reference project | Tagged immediates `(val << 1) \| 1`, pointers stay aligned | `the reference project_core/src/codegen/compiler.rs:43` | ✓ Use when we need sum types (T4+) |
| the reference project | `substrate.rs` Backend trait — clean Cranelift isolation | `the reference project_core/src/types/substrate.rs:231` | Reference shape only. The Backend trait is at §1.6 anchor level 3 (Rust-shipped, mycelium-uncommitted): the reference project's bootstrap uses it to abstract over Cranelift; mycelium-the reference project hasn't committed to keeping the abstraction. Whether Talma adopts an analogous abstraction, lifts only specific patterns, or stays direct-against-Cranelift is per-arc. |
| doxa | Surface vs Term elaboration shape | `doxa/lib/src/elab.dart:758` and `doxa/lib/src/term.dart` | ✓ Architecture is the model for T0 |
| doxa | Defunctionalized `_drive` evaluator loop, easy to retarget to IR emission | `doxa/lib/src/eval.dart:1207` | ✓ Use as the shape for T0's emitter |
| rumil | Combinator parser library | `rumil-dart/rumil/lib/rumil.dart` | ✓ Use for T0's parser |

**Withdrawn from the original plan:**
- ~~the reference project RC as an "AST-transformation pass"~~ — the reference project's RC is a runtime mechanism (`RcPtr` in `runtime/closure.rs`), not an AST pass. When we get to an RC tier, we design that pass from scratch.
- ~~the reference project's SSA generation~~ — the reference project uses `cranelift_frontend`'s `use_var`/`def_var`. We're hand-emitting block args because we emit text. Different approach; no blueprint.
- ~~`lambe.Environment`~~ — doesn't exist. Roll our own ~10-line persistent Env or steal from doxa.

## 11. Cranelift specifics

- **`return_call` is real and works on x86_64 + aarch64** as of late 2025. Requires `CallConv::Tail`, which is **not ABI-stable**. Internal-only use. FFI shims marshal across to `SystemV`.
- **Block parameters, not phis** — Cranelift's native SSA merge mechanism. Hand-emitting is idiomatic.
- **`.clif` text round-trip via `cranelift-reader`** — supported but officially "primarily for testing." Pin crate versions.

## 12. On-disk layout (default; revisitable at T3)

```
talma/                       # repo root
├── DESIGN.md
├── talma_tier0/             # Dart bootstrap; deleted at T1 freeze
│   ├── bin/
│   ├── lib/
│   ├── test/golden/         # smoke tests in T1 surface (.talma)
│   ├── pubspec.yaml
│   └── README.md
├── archive/tiers/talma_tier1/  # T1 source (.talma) + frozen.clif snapshot
│   ├── src/
│   ├── frozen.clif
│   └── README.md
├── archive/tiers/talma_tier2/
│   └── ...
├── assembler/               # Rust .clif → .o tool (cranelift-reader + cranelift-object)
│   ├── Cargo.toml
│   └── src/main.rs
└── tools/                   # build scripts that walk the chain
```

Each tier owns its source and its frozen `.clif` snapshot. The `talma_` prefix matches the package-naming convention.

Each tier owns its source and its frozen `.clif` snapshot. Walking the chain rebuilds everything from Dart up. Browsable, diffable, version-control-friendly. Default until T3, at which point we reassess.

Historical tier and parked arc paths live under `archive/tiers/` and
`archive/arcs/` (`archive/README.md`); the tree above shows the moved tier
paths in that directory.

## 13. Path-to-destination, by themed arc

**Direction update (2026-12-18):** this arc ladder is superseded by the phase order in `docs/TOOL_LANGUAGE_PLAN.md`; kept as history.

The chain is illustrative, not committed. Tier numbers within an arc are not pinned; what is sketched is the *shape of the work*, organized around what each arc delivers from the destination described in §1. Arcs may interleave; tiers within an arc may split, merge, or reorder as the work surfaces decisions.

**The bootstrap and core-calculus arc** (T0-T8, landed). Tiers already in tree:
- T0: Dart bootstrap (deleted at T1 freeze).
- T1: i64-unityped S-expression core, seven-node IR, self-hosting.
- T2: Switch dogfood across tag-dispatch sites.
- T3-T4: positional destructuring let, then bulk dogfood.
- T5a-T5c: data-keyword arc (rename byte-data away, camelCase migration, reintroduce `data` as tagged-tuple type-declaration form).
- T6: bulk `(data ...)` dogfood across the seven hand-rolled types in the compiler.
- T7-T8: `(match ...)` introducer and bulk dogfood.

The IR floor (the seven core nodes from §6) is now stable; from here forward the work is at the surface, type system, and runtime layers above it.

**The basic-checking arc.** Validate the type annotations the source already carries: `defn` parameter and return types, `(data ...)` field types, match-pattern variant agreement. No inference, no polymorphism. The compiler source already type-checks under such a regime because the chain has caught real bugs at every freeze; a basic checker validates what's already written and rejects mismatches. Establishes the type-tracking infrastructure that every later type-system arc builds on. The "earliest meaningful stage" of strong typing per invariant 7.

**The first-class-functions and closures arc.** Lambda values, closure capture (eventually with explicit RC or arena, see runtime arcs below). Calls become curried by default with multi-argument call-site sugar; partial application becomes natural. This is the largest single ergonomic shift in the post-bootstrap chain — the place where `compiler.talma` stops being recursive-helper-heavy and starts looking fluid.

**The surface-shift arc.** Convert from S-expression syntax to the brace-scoped ML-family surface. Whether this lands as one big-bang tier or a sequence of incremental keyword-and-form introductions is open (§15).

**The runtime-semantics arcs.** Two distinct arcs, both per §4.2 (require memory-behavior smoke tests beyond fixed-point):
- Real strings: length-prefixed, immutable, with primitives for concatenation/comparison. Erases the byte-buffer-and-pointer plumbing currently threaded through the compiler.
- Memory model: a path from the current deliberate-leak strategy to a refcounted runtime, with in-place reuse of dead immutable cells on the option-space rather than excluded. **What the arc built is borrow-default RC with annotation-free static inference (Morphic-lineage / ARC-mechanism), not Perceus — see §1.6 "What the RC-completion arc actually built."** The reuse flavor is a convention fork: Lorenzen-style frame-limited reuse gated on a static dead-into-consumer proof (fits the built borrow-default convention — NB this is Lorenzen/Koka-lineage, the inc-elision half is the Morphic part) is the default path; Perceus's dynamic owned-default rc-1 reuse is held open as the owned-default fork (it would require flipping the convention). Per §1.6 this is one of the runtime-semantics arcs where Talma leads the reference project: as of 2026-06-06 the reference project's RC is library-only with codegen unwired (it leaks; chartered as `codegen_rc_wiring.md` — see the the reference project-state refresh in §1.6 and [[reference-the reference project-current-state]]), so Talma's worked borrow-default + static-reuse implementation — including the recognition that borrow-default inference is a *different and arguably better-for-the-default* path than Perceus — is a live design input for the reference project's imminent RC-codegen work, not a someday-deferred handoff.

**The polymorphism and typeclass arc.** Type parameters with kind/variance annotations, generic data structures (`List[A]`, `Buf[A]`, etc.), typeclass declarations and impl blocks, associated types. This is where the type system gains real expressive power; it follows basic-checking and first-class-functions because both are prerequisites.

**The effect-rows arc.** Algebraic effects with handler-based control. The latest arc on the ladder; landing it requires polymorphism plus closures plus a CPS lowering pass.

**The module-system arc.** File-as-module, visibility modifiers (public/internal/private), import statements with selective and wildcard forms. Could land earlier or later depending on when the compiler source genuinely benefits from being split across files.

### Restrictive and runtime-semantics tiers

Several arcs hit the exception cases in §4. Basic-checking is restrictive (rejects programs the previous tier accepted, even if Talma's existing source is annotation-clean enough to satisfy the new check). Real strings and the memory-model arc are runtime-semantics tiers per §4.2. Polymorphism and effect rows have restrictive tiers within them (typecheck propagation rules, effect-row inference). Plan accordingly when each arc arrives.

### What the ladder doesn't pin

Tier numbering. The order between independent arcs (e.g. surface-shift can come before or after basic-checking; module system can land at almost any point). Whether each arc is one tier or several. These are decisions the chain makes when it gets there, informed by what the compiler source actually wants by then.

## 14. Multi-architecture support

Cranelift's value proposition includes targeting multiple ISAs from a single IR, and we use that.

- **The `.clif` text we emit is target-agnostic.** No ISA-specific instructions or registers appear in the IR.
- **The Rust assembler picks the target ISA** via `cranelift_native::builder()` for the host, or `isa::lookup(triple)` for explicit cross-targets. Adding a target is a config change, not a tier.
- **`CallConv::Tail` is supported on x86_64 and aarch64.** Both are viable from T1.
- **`CallConv::SystemV` for libc** is handled per-arch by Cranelift; we don't write per-arch code.

What is *not* free: **running and testing** the produced binaries on each target. That needs either a matching host or a cross-runner (qemu-user, etc.). Practical policy:

- T1's test suite runs on whatever dev machine we have (likely x86_64 Linux).
- The build script accepts a `--target` flag and produces a `.o` for that target.
- "Tested on aarch64" becomes a freeze criterion for a tier only when we have access to that hardware (or a cross-runner) — not before.

This is a scope decision about *verification effort*, not a codegen limitation.

## 15. Open questions

- **Tier-storage layout** is provisional. As of T8 the layout has held: per-tier directory plus immutable `tierN-frozen` tag. Revisit if it stops working.
- **Whether the Rust assembler eventually goes away** (replaced by direct ELF emission from a future tier) is a question for late in the chain. Not committing now.
- **Surface-shift tier shape.** When the chain reaches the surface-shift arc (§13), it could land as one big-bang tier (clean cut from S-expression to brace-scoped form, larger single diff) or as a sequence of incremental keyword-and-form introductions (each tier adding one keyword or surface form, more in keeping with one-feature-per-tier discipline but more total tiers). The big-bang version may turn out smaller in total work; the incremental version preserves smaller per-tier diffs. Decide when the arc arrives, not now.

## 16. Scope limits

These are *scope* decisions — things we deliberately don't build now — not quality concessions. Every line of code that does land is held to the standard set by the rest of these projects.

Out of scope, indefinitely:
- **Performance tuning.** Cranelift gives us reasonable codegen and we accept its output.
- **A stable language spec across tiers.** Each tier's accepted language is whatever T_N parses; no compatibility promise across tiers.

In scope, but blocked on prerequisites:
- **Pretty error messages** richer than the current "line + column + short reason" bar, and **a REPL**. Both depend on the same set of prerequisites: a stable surface (per the surface-shift arc in §13), and a parser that emits resilient partial trees with diagnostic markers (which in turn depends on first-class closures and GADT support — both also on the ladder). The prerequisites are tractable and sequenced, not deferred indefinitely. The parser-substrate design is well-understood; landing it becomes natural once the prerequisites are in place.

Out of scope until the project takes a turn that needs them:
- **Build system, language server, package manager, IDE tooling.** None are part of the methodology being explored. They become natural projects to start once the language has a final surface shape and a parser/lexer to read it; until then they're scope, not omission.

What is *always* in scope:
- Readable, intentional code at each tier.
- Tests at meaningful boundaries (parser, elaborator, lowering, fixed-point check).
- Honest documentation of what each tier adds and what it costs.
