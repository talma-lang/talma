# Talma capability matrix

**Derived view, not a source of truth.** The **Have** column is fact — frozen, self-hosting, in-tree. The **Planned** column is derived from `DESIGN.md` (§1.5 target surface, §1.6 engine commitments, §13 themed-arc ladder); DESIGN.md is authoritative for anything planned. If this matrix and DESIGN.md disagree, DESIGN.md wins and this file is stale.

**Update trigger:** any tier freeze (move rows Have-ward, bump the state line) or any DESIGN.md directional change (re-derive the Planned column). Owner: whichever lane freezes the tier updates the Have column at freeze; directional changes flow from DESIGN.md.

**State:** `tier23-frozen` (f088713, 2026-06-10) plus the parked P2 checkpoint `p2-checkpoint-step1` @ 207e771 (2026-06-13, Skolem variant + tEq chokepoint, fixed point green); current HEAD `3bd2154` ("Park the polymorphism arc at the P2 pause"). Tags run through `tier-p1b-frozen` @ 3277c36 and `p2-checkpoint-step1` @ 207e771. The P2 pause lift condition is retired (direction reset 2026-12-18).

**Direction note (2026-12-18):** The Planned column below is superseded by `docs/TOOL_LANGUAGE_PLAN.md` until re-derived. Where the Planned column and the plan disagree, the plan wins. The Have column remains fact for the frozen tiers and the parked P2 checkpoint.

**Two caveats that bound the Planned column:**
- *Planned ordering is not committed.* Only the next tier (T16) is sequenced. Everything past it is candidate-not-ordered per [[feedback-no-skipping-ahead]] — all foundational arcs land, ordering is decided against compiler state when each arc opens. Grouping below is by arc, not timeline.
- *Planned ≠ promised featureset.* Per invariant 7, specific type-system features (GADTs, HKT, variance, effect rows) are each discovered-or-rejected by the tier that proposes them. They are the §1.5 destination *target* under an option-preservation discipline, not committed deliverables — any may be reshaped when its substrate is reached.

---

## Surface & syntax

| Capability | Status | Notes |
|---|---|---|
| S-expression surface | Have | Working surface T1–T15; a deliberate placeholder (invariant 7). |
| Top-level: `defn`, `extern`, `externData`, `data`, top-level `let` | Have | |
| Expressions: `let`, `if`, `switch`, `match`, `tuple`, `getField`, builtins | Have | `match` desugars to `switch`+`getField` (T7/T8). |
| Lambdas: `fn`, recursive `fn-rec` | Have | T12 / T14a. |
| Brace-scoped ML-family surface (§1.5) | Planned | Surface-shift arc; big-bang vs incremental open (§15). The destination syntax. |
| `typeclass` / `impl` / `import` / visibility | Planned | Polymorphism arc (typeclass/impl) + module arc (import/visibility: public/internal/private). |

## Types

| Capability | Status | Notes |
|---|---|---|
| Primitive vocabulary (`Byte Short Int Long` + unsigned, `Float Double Boolean Char String Unit`, `Ptr Noreturn`) | Have (named) | CoreType variants exist as type vocabulary. `String` is a name only — no runtime type yet (see Runtime). |
| `data` sum types (tagged tuples, per-variant) | Have | T5c / T6. |
| Basic type checking (param/return, `data` fields, match-variant agreement) | Have | T9–T10b2b. No inference. |
| `FnType` carrying calling convention | Have | T11; compares conv structurally — ready for ccSysv / effects later. |
| Long structural bridge (heterogeneous-array element loads) | Have (transitional) | One remaining `tEq` bridge case; eliminated by polymorphic array typing in the polymorphism arc. |
| Type inference | Planned | Not a named arc; emerges with polymorphism. |
| Generics / type parameters, variance, HKT | Planned | Polymorphism arc. |
| GADTs (per-variant result-type refinement) | Planned | Polymorphism arc; `data` syntax already shaped to host it. Prereq for the eventual parser ([[reference-rumil-pratt-blueprint]]). |
| Associated types | Planned | Polymorphism arc; sole abstraction-over-types form (no MPTC + fundeps). |
| Sound strong typing, no escape hatches, no casts | Planned (endpoint) | Invariant 7; basic-checking is the earliest stage, soundness the destination. |

## Evaluation & control

| Capability | Status | Notes |
|---|---|---|
| TCO — `TailCall` → Cranelift `return_call` | Have (Day 1) | Invariant 6. Hardware tail calls, not trampolines — the §1.6 advantage over JVM hosts. |
| Indirect / variable-callee tail calls (`return_call_indirect`) | Have | T11 / T14b (C2). |
| First-class functions, closures, capture | Have | T12 / T13. Single-allocation closure records (§1.6 shape). |
| Recursive lambdas (self-name binding) | Have | T14a. |
| Pattern matching (`match`) | Have | T7 / T8. Wildcards, variant binders, nested, tuple patterns. Guards / or-patterns / ranges future-tier. |
| Currying-by-default + multi-arg call-site sugar | Planned | First-class-fns prerequisite landed; currying itself malformed-to-ask until surface supports it ([[project-no-currying]]). |
| Algebraic effects + handlers (effect rows) | Planned | Effect-rows arc — latest on the ladder; needs polymorphism + closures + CPS lowering. |

## Runtime & memory

| Capability | Status | Notes |
|---|---|---|
| Cranelift codegen, self-contained machine code, no host runtime | Have | Invariant 5. Multi-arch via assembler (x86_64 + aarch64 viable). |
| Single-allocation reference counting (`[refcount\|payload]`, per-type drop walkers, consume-inc + scope-end drop) | Have | **T15.** The §1.6 engine model, conservative baseline. |
| RC for `data` (DataType) values | Have | Tracked set = DataType, single-gate (`tyIsDropTracked`). **Standing invariant: inc and drop must stay gated by the same predicate** — a future tier adding FnType to the tracked set joins both halves atomically, or imbalance returns. |
| RC for closures (FnType) record | Have | T16a. Closure records get inc + generic record-drop atomically via the single gate. Captures leak (capture-recurse awaits a layout change). |
| Caller-side dead-path drop | Have | T16c. Drops a tracked binding on a branch where it is totally absent (`usedBelow`) and value-emittable — reclaims dead-branch leaks; transfer paths untouched. |
| Arg-pass ownership accounting (arg-inc) | Have | T16d. Heap borrow args inc'd at non-tail call sites (scheme a / owned-args); tail-call args move. Makes callee-ownership sound; resolved the transfer-blind-drop hazard by balancing. Borrow case over-incs +1 (named tradeoff, reclaimed by future borrow-inference). |
| Param-drop at function-body-end | In flight (T16e) | Callees drop owned dead params; rides arg-inc. Tail-transferred params must NOT be dropped (move). |
| Perceus reuse-on-refcount-one, last-use (R-d-last-use) | Planned | The §1.6 trilemma-refusal payoff, sits on the drop-placement machinery. Dogfood pre-flight owed before it commits (does compiler.talma contain reuse-pairs Perceus can fire on, given most IR leaks by design). |
| Borrow-inference | Planned | Eliminates arg-inc's +1 over-inc by detecting borrow-only callees. The owned-args tradeoff's resolution. |
| Real strings (length-prefixed, immutable) | Planned | Real-strings runtime-semantics arc. `String` name exists; runtime type doesn't. Will ride RC (`[refcount\|length\|bytes]`). |
| Arena allocation | Planned (option-space) | Memory-model arc; RC is committed direction, arena on the option-space. |
| Deliberate-leak strategy (raw tuples, donated / tail-position values) | Have (by design) | The honest T15 cost — most compiler IR still leaks; reclamation is for target programs + T16, not "the compiler stops leaking." |

## Tooling & infrastructure

| Capability | Status | Notes |
|---|---|---|
| Self-hosting fixed-point gate | Have | Every tier. |
| Memory-behavior verification (triad header-guard / dec-below-zero / poison + sharing test + MT-2) | Have | T15; §4.2 runtime-semantics requirement. Replaces absent valgrind. |
| External-program gate (fixed-point ≠ general correctness) | Have | T15 meta-finding, standing. |
| Module system / multi-file compiler source | Planned | Module arc; lands when the monolith genuinely bites. |
| Pretty error messages, REPL | Planned (blocked) | §16: blocked on stable surface + resilient parser, needing closures (landed) + GADTs (planned). |
| Combinator / Pratt parser (rumil-modeled) | Planned | Prereqs closures (landed) + GADT (planned). The eventual real parser; gap analysis owed against the pure target. |
| Build system, LSP, package manager | Out of scope | §16, until the language has a final surface. |

---

## Arc sequence (§13)

**Landed:** bootstrap + core-calculus (T0–T8) → basic-checking (T9–T10b2b) → closures (T11–T14b) → RC introducer (T15) → Perceus/RC-completion: closure-record drop (T16a), caller-side dead-path drop (T16c), arg-inc (T16d).

**In flight:** param-drop (T16e, rides arg-inc).

**Remaining in this arc:** Perceus reuse-on-refcount-one (sits on the drop-placement machinery; dogfood pre-flight owed first), borrow-inference (eliminates arg-inc's +1 over-inc).

**Unordered candidates (after the Perceus/RC arc, ordering decided when each opens):** real-strings, surface-shift, polymorphism / typeclass, module system, effect-rows (gated last by its prerequisites). Per [[feedback-no-skipping-ahead]] all land in time; none is skipped for a shinier one.
