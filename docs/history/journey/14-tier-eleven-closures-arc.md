# Chapter 14. The closures arc, T11 through T14b

The closures arc is the chain's longest reframing. The original plan named four tiers; the arc's mid-flight substrate audits grew the plan to seven; the arc closed at five. The arc is also where DESIGN.md §1.5 first becomes load-bearing for tier-level decisions, and where the methodology produces an *arc-shape proposal* (a written document scoping the whole arc, not just one tier) for the first time.

What the arc adds to the language: indirect calls, lambdas without capture, lambdas with capture, recursive lambdas, and TCO through variable-bound callees. What the arc taught the project: the methodology can scope an arc up front but cannot fix the tier count up front. Substrate-honesty wins over plan-honesty, every time the two come into tension.

The chapter walks the five tiers in order. The reframings are the substance.

## Before any tier: DESIGN.md §1.5 lands

Between T10b2b's freeze and T11's start, DESIGN.md picks up §1.5: *target surface and featureset*. The commit message is direct about what changed and what did not:

> §1.5 lands the directional commitments (target surface, target featureset, how this guides the project) in concrete form, so the methodology and the destination are both visible in DESIGN.md rather than reconstructed from memory.

What §1.5 says, distilled: Talma's eventual surface is brace-scoped, ML-family, no significant whitespace. Discipline of strongly typed pure functional languages (sum types over class hierarchies, exhaustive pattern matching, no nulls, no exceptions, immutability default, typeclasses for abstraction) carried in a syntax close to Scala 3 (low ceremony at the call site). The destination featureset reaches what Haskell-like languages support at the type level (variance, HKTs, GADTs, associated types, effect rows). The path is incremental per the methodology; the strength of the endpoint is the commitment.

What §1.5 explicitly does *not* claim: that this was always known, or that earlier tiers had been shaped by it. The commit is honest about its place in the chain. The directional commitment was always there in some form (Talma always targeted the reference project-the-language), but the *concrete* shape of the eventual surface was not in DESIGN.md until this commit. Earlier tiers' surface decisions (kebab-to-camelCase at T5b, the `(data ...)` form at T5c, the `(match ...)` form at T7) were made under the pre-§1.5 framing: methodology-driven plus the reference project-vocabulary-aligned, not the reference project-exact-surface.

The commit also restructures DESIGN.md §13's illustrative ladder around *themed arcs* instead of pinned tier numbers. The basic-checking arc, closures arc, surface-shift arc, runtime-semantics arc, polymorphism arc, effect-rows arc, module-system arc are now the units; tier numbers within an arc are not pinned. This is the methodology recognizing what Chapters 11 and 13 already showed in practice: tiers split mid-flight, and pinning tier numbers in advance had become a fiction the project had to keep walking back.

The closures arc is the first arc to land *under* the §1.5 framing. Every decision from T11 onward is option-preserving against §1.5's concrete target, not against an abstract design space. The chapter records this because every tier in the arc has at least one decision where §1.5's target is the load-bearing reason a particular shape was chosen.

A note on backward compatibility with the earlier chapters: the journey's chapters 4 and 5 predate §1.5's concrete commitment. Those chapters describe the project as the tier-discipline methodology converging toward the reference project-the-language without naming what *specifically* the reference project-the-language looked like as a surface. That description was accurate at chapter-write time. §1.5 makes the description more concrete; it does not invalidate the earlier framing. The chain's surface decisions through T10 honored the reference project *vocabulary* alignment; surface decisions from T11 onward honor the reference project *exact-surface* alignment. The earlier chapters do not need rewrites; this chapter is where the more concrete commitment becomes load-bearing for the work the journey is reporting on.

## The arc-shape proposal

Before T11 starts, the implementer writes `talma_tier11/ARC-PROPOSAL.md`. This is new: a written document scoping an entire arc, not just one tier. T5c, T7, T9, T10b1, and T10b2a each had per-tier `PROPOSAL.md` files (Chapter 11 and Chapter 13 walked through what each one resolved). The closures arc gets one *additional* document at the arc level, because the arc's scope question is bigger than any single tier could resolve alone.

What the arc-shape proposal does:

- Identifies the arc's eventual shape. First-class functions and closures, with capture, sufficient for the elab-family threadings to dissolve into shared environments.
- Names candidate tier breakdowns. Four candidates were sketched (the proposal calls them Candidates A through D); each was a different way to land the arc's pieces.
- Names the memory-model question. Closures imply heap allocation (the lambda's environment outlives the lexical scope where the lambda was introduced). The arc-shape proposal scopes this to *malloc and leak alongside the existing leak runtime*, deferring the allocation-strategy question to the runtime-semantics arcs.
- Names the type-system implications. `FnType` becomes a real type with structural equality at every call site. T10b2b had `FnType` declared but unused (Chapter 13 noted it as the forward-consistent slot for closures); the closures arc fills that slot.
- Names what is out of scope for the *whole arc*, distinct from out of scope for any single tier within it. Polymorphism, effect rows, recursive types, and a number of other features that interact with closures but belong in their own future arcs.

The proposal then *picks* a tier breakdown: T11 (indirect-call refinement) → T12 (lambda introducer, no capture) → T13 (closure capture) → T14 (bulk dogfood). This is the original four-tier plan. It does not survive the arc.

The chapter records the original plan because the reframings only make sense against it.

## T11: indirect-call refinement, the lone preparatory piece

T11 is one feature. The Term IR gains three new variants: `TFnRef` (build a function pointer from a known name), `TCallIndirect` (call a value), `TTailCallIndirect` (tail-call a value). The lambda introducer does *not* land at T11. The dogfood routes `bufGrowCap` calls through the new IR shape, exercising both `call_indirect` and `return_call_indirect` end-to-end against a known name (so the precondition machinery works without yet introducing the surface form that produces variable callees).

The audit-time decision worth flagging: `FnType` extends to carry `conv` (the calling convention). `FnType` had three slots in T10b2b (`params`, `nParams`, `ret`); T11 adds the fourth (`conv`). The reasoning is option-preservation against §1.5's target: the polymorphism arc and effects arc will need a place for typeclass dictionaries and effect rows, and that place is the function-type record. Adding `conv` now commits `FnType` to the fully-loaded function-type shape; future arcs add their pieces in parallel, not retrofit. The alternative (threading `conv` separately at every call site) would have compounded across T12, T13, T14 and broken under the later arcs' pressure.

This is the closures arc's first *decision against §1.5*. The choice was made because §1.5's target featureset reaches typeclasses and effects at the type level. A pre-§1.5 closures arc could plausibly have skipped the `conv` extension (T10b2b's `FnType` would have been adequate for the closures arc alone). Post-§1.5, the option-preserving move is to set `FnType` up to carry what later arcs will need.

T11 also adds the structural-equality rule for `FnType` in `tEq`. T10b2b had stubbed `FnType` to "always equal zero" because no live use existed. T11's structural rule (param count + per-position param `tEq` + return `tEq` + conv tag equality) follows the same precedent the basic-checking arc set: a precondition the new arc surfaces, not a defect T10b2b shipped with.

T11 freezes by the standard protocol. No bridge needed: T10b2b cannot parse the new form because the new form is not a *surface* form; it is an IR-level extension exercised through the dogfood site (`bufGrowCap`) which the elaborator special-cases. The dogfood is the existence proof that the indirect-call shape works end-to-end at every level (elab through emit through assemble through link through run).

## T12: lambda-as-introducer (the first time the surface gains an expression form for first-class functions)

T12 introduces `(fn (params) ret-type body)` as a term-level introducer of `FnType`-typed values. Lambdas lift to synthesized top-level defns via a pre-pass between elaborate and typeCheck; the lambda expression flows as a function pointer through T11's indirect-call shape. Crucially, T12 does *not* support capture: the lambda body cannot reference names from the enclosing scope that aren't parameters. Capture is T13's job.

The proposal's substantive design decisions, condensed (the full audit ran across T12's `PROPOSAL.md` and resolved five major questions): Where does the lifting happen? At emit time, not elab time. Why? Localized cost in three arms (`tcExpr`, `emit`, `collectRefs`) rather than spread across the elab\* family. The choice was named V2 in the proposal and earned its keep when T13's capture work landed: V2's localization meant T13 only had to extend three sites, not retrofit the whole elab\* family.

What is worth pausing on at T12 is the *first bridge in nine tiers*. The chain has not needed a bridge since T9 (Chapter 13 named that bridge as the basic-checking arc's bootstrap aid). T1 through T10b2b accumulated nine consecutive tiers without bridging. T12 needs one because T11 cannot parse `(fn ...)`, and the dogfood site uses the new surface form. The bridge in `talma_tier12/bootstrap/compiler.talma` is T11's source plus the `(fn ...)` keyword, the lifting pass, and the dogfood-site extension. The bridge runs once; T12 self-hosts after.

The bridge accumulation is texture worth recording. T1 had no bridge (T0 was the bootstrap, not a bridge). T5a, T5b, T5c each needed one. T7 needed one. T9 needed one. T10a, T10b1, T10b2a, T10b2b did not (each was a refinement against the previous tier's surface, not an introduction of a new form). T12 needed one. T13 will need one. T14a will need one. T14b will not. The pattern: introducer tiers that introduce new surface forms need bridges; refinement tiers and dogfood tiers don't. The closures arc has more bridges than any prior arc because it has more introducers in sequence.

T12 also produces its first *mid-implementation finding accepted as substrate-honest*. The audit-time framing for the function-environment table (`feenv`) keyed entries on a name trace; the implementation discovered that the FnType-typed-parameter case has no underlying name (a parameter typed as `FnType` is a value, not a named function). The substrate-honest resolution: key `feenv` on `(sigIdx, FnSig)` rather than name. Same protocol as T10's mid-flight findings: the audit-time framing was right at audit time; the substrate surfaced a condition the framing did not anticipate; the resolution is a new decision against new conditions, not a defect.

## T13: closure capture (the first big substrate audit landing during implementation)

T13 extends T12's lambda so the body can reference names from the enclosing scope that aren't parameters. The audit resolution: capture-by-value, all enclosing names, implicit (no `[capture]` syntax), heap allocation via malloc-and-leak (the runtime-semantics arcs handle allocation strategy later).

T13 is also where the closures arc's pattern-of-substrate-finding solidifies. Three substantive findings landed during T13's implementation:

**Two-pass R1 substrate iteration.** The first pass under-anticipated capture-vs-no-capture asymmetry. The original framing had every closure-record carrying captures; the implementation discovered that the no-capture case (T12's lambdas, the existing `bufGrowCap` defn from T11) needed to share a uniform representation with the capture case, or every indirect call site would need a runtime check. The resolution: uniform `__closure` across all `TFnRef`-reachable callables. The closure pointer is always present, even for no-capture callables (where it points at a zero-slot record). The mid-implementation iteration is recorded honestly in the commit; the resolution preserves the F1 invariant (every indirect call site has the same shape) at the cost of a two-slot allocation per no-capture lambda.

**The (P1) → (P2) audit course-correction.** The implicit "bufGrowCap signature regrowth in T13.A's source" framing pre-committed to source-level threading: every defn that participated in a closure relationship would have its source signature widened to take a `__closure` parameter. The implementation discovered that this would require modifying user source for a transformation the user did not write. The resolution (P2): emit-time synthesis. `DefnEntry.takesClosure` flags `TFnRef`-reachable defns; `emitFunction` synthesizes `__closure` as a block0 parameter at emit time; `emitFnDecls` consults `takesClosure` to render the sigref shape including the synthetic Ptr leader. The user's source stays unchanged across the closures arc. This is one of the closures arc's load-bearing decisions: source cleanliness is preserved by pushing the closure-passing convention into the emitter, not the surface.

**The collectRefs malloc-registration bug surfaced at first self-emit.** T13.A's first attempt at self-emit produced `call fn-1` (a `namerefFind`-not-found) for malloc. The cause: closure-record allocation goes through malloc, but `collectRefs` (the function from Chapter 12 that builds the per-defn fn-ref and data-ref tables) did not register malloc at `TFnRef` and `TLambda` sites. The fix: those two arms now `namerefAdd clMallocName`. Small change; would have been silent until first self-emit; surfaced exactly because the fixed-point check forces the compiler to consume its own output.

The third finding is worth naming because it is the closures arc's first *fixed-point-check-caught* bug. The chain has had byte-identicality bugs surface at fixed-point checks before (T1's stage E was the canonical example, Chapter 7 walked it). T13's bug was a *different shape*: the source compiled, the dogfood produced the right runtime behavior, but the self-emit failed to assemble because a function reference was missing from the per-defn preamble. The fixed-point check caught it because the failure mode was at link time, not at runtime. The lesson: the freeze gate's "compiles its own source byte-identically" criterion catches a class of bug that no smoke test can.

T13 also requires its own bridge (the second in the closures arc, the eleventh in the chain). The bridge omits T13's dogfood site (the let-stride-wrapping capture); T12's elab and lift do not populate captures, so the bootstrap source uses the T12 D1 dogfood unchanged. The bridge-built T13 binary handles capture correctly when compiling the full T13 source.

## The substrate finding that grew the arc to seven tiers

T13 freezes. The original plan said T14 was the bulk dogfood: convert the elab\* family threadings (about 26 mutually recursive defns that thread `(sc fns data vt curConv tail)` through every recursive call) into closures over the shared environment. The arc-shape proposal had sketched this as the closing tier. With T13 frozen, the implementer began the substrate audit for T14.

The audit found something the arc-shape proposal had not anticipated. The "elab\* family threadings dissolve into shared capture" vision preconditioned two pieces of substrate that T13 had not delivered:

- **L1: a self-name binder for recursive lambdas.** The elab\* family is full of `parseListGo`, `parseExprGo`, `elabFormGo` and so on, where the function calls itself recursively. Without L1, a lambda has no way to refer to itself. T13's `(fn ...)` form binds parameters and captures, but the lambda has no name to recurse against.
- **letrec, or some equivalent mutual-recursion mechanism.** The elab\* family is *mutually* recursive across about 26 defns. `parseExprGo` calls `parseListGo` calls `parseByteListGo` calls back into `parseExpr`. Without letrec or knot-tying, the family cannot become a coherent set of closure values.

Neither was anticipated in the arc-shape proposal. The proposal had named "first-class functions and closures" without working through what the bulk dogfood would actually need. The audit named the gap.

The audit's response: the arc grows from four tiers to seven. T14a (L1 self-name binder) → T14b (letrec) → T14c (C2, TCO through variable callees, deferred from T13) → T14d (the bulk migration that closes the arc). Same protocol as the basic-checking arc's splits: a precondition the bulk-migration tier surfaces, framed as a new feature for new conditions, landed as its own tier.

The chapter records this because it is the methodology's clearest statement of *what an arc-shape proposal can and cannot promise*. The proposal can scope the arc's destination. The proposal cannot fix the tier count without admitting the count is provisional. Substrate audits at each tier boundary are how the arc's actual shape gets discovered.

## T14a: L1 self-name binder

T14a is the fifth tier of the closures arc and the first to land under the seven-tier plan. The surface form: `(fn-rec name (params) ret-type body)`, a recursive-lambda introducer where `name` binds in the body and resolves at runtime to the lambda's own closure pointer. The existing `(fn ...)` form is unchanged for the simple-lambda case.

The substantive design decision: T-1, extend the `TLambda` variant in place with `selfNp/selfNl`, sentinel-0 for non-recursive. A new variant (`TLambdaRec`) was the alternative; the audit chose T-1 because it kept the variant count down and let the existing `TLambda` arms in `tcExpr`, `collectRefs`, and `emit` extend with one branch each rather than duplicate.

T14a also produces another mid-implementation finding. The audit-time framing (R-a) addressed the vid lookup for the self-name: `emitFunction` binds the self-name in `eenv` to the closure-vid. The implementation discovered that this handled value-position uses but not call-site uses: the indirect-call sigref dispatch through `recoverIndirectCallSig`'s `TVar` branch reads `feenv`, not `eenv`. The audit-time framing addressed half the lookup.

The resolution extends R-a: `emitFunction` adds a `paramSigs` entry for the lifted defn's own sig and a `feenv` binding (`sigIdxSelf = listLen fnRefs + listLen paramSigs0`). Both extensions reuse existing infrastructure. No new ctx field. No new emit dispatch. The shape is the same as the closures arc's pattern through T11, T12, and T13: emit-side substrate has detail audit-time framing tends to miss; the framing extends rather than rewrites.

T14a's dogfood is small but discriminating: `(let limit 7 (applyI64Fn (fn-rec sumDown ((n i64)) i64 ...) 0))`. A recursive lambda captures `limit` and self-recurses via `sumDown`. With `limit = 7`, the expected result is 28, deliberately discriminating from any byte-coincidence with un-captured sum-style 5+4+3+2+1=15.

## T14b: TCO through variable callees, and the second reframe

T14a freezes. The plan now says T14b is letrec. The implementer begins T14b's substrate audit.

The audit finds something the seven-tier plan had not anticipated. The "letrec is required for the bulk migration" finding was substrate-conditional, not absolute. With the reference project-side substrate verification (the reference project's source has no letrec, no `let rec`, anonymous lambdas only, verified against `simple_lexer.rs:16-39` and `ast_definitions.rs`) and T14a.A's substrate in hand, the bulk migration's option-space includes another shape entirely: *module-level cross-referencing*, which is Talma's pre-T14a shape and has carried 14 tiers without preconditioning letrec at all.

The audit's recognition: the "letrec is required" finding doesn't hold against the corrected substrate read. The bulk migration *option-space* is wider than the seven-tier plan assumed. The bulk migration itself is therefore not a forced precondition for anything else in the closures arc. It can be deferred to a future arc, where the substrate will pre-decide what shape the migration takes.

What *is* still on the closures arc's table at T14b: C2, TCO through variable callees in tail position. T13 had deferred this as a carry-forward; T14a's recursive self-call exercised it; T14a's freeze named it as load-bearing for any deep-recursion site. C2 is a pure emit-time feature (no IR change, no surface change, no elab change) and lands cleanly at one tier.

The arc closes at T14b with C2. The seven-tier plan becomes a five-tier reality. T14c (the original C2 slot under the seven-tier plan) becomes T14b under the five-tier reality. T14d (bulk migration) is deferred to a future arc.

The chapter records *both* reframings (the 4 → 7 and the 7 → 5) because they are different shapes. The 4 → 7 grew the arc because preconditions surfaced. The 7 → 5 shrank the arc because a precondition turned out not to be one. Both are decisions against current state, not reversals. The audit-time framing was right at audit time; the substrate revealed a different option-space; the new shape is correct for the new conditions.

## T14b: the C2 mechanics

T14b's actual change is small. At emit time, recognize a `TCallIndirect` in tail position whose recovered callee `FnSig` satisfies four conditions (caller `ccTail`; callee `ccTail`; callee non-noreturn; tail-position implicit from `emitTail` dispatch) and lower it to `return_call_indirect` instead of the current call-and-return pattern.

The change lives entirely inside `emitTailCallIndirect`. No new IR node. No elab change. No `typeCheck` change. The four-condition check is recoverable from existing emit-time state via `recoverIndirectCallSig` (callee `FnSig`) and `ecSig` ctx (caller `FnSig`). The audit-resolved decision was E-2: helper extraction, with `emitReturnCallIndirectShape` shared between `emitTailTailcallIndirect`'s existing `TFnRef`-callee path and the new C2 branch.

T14b's dogfood is two-part: a modest-depth in-source dogfood (depth 42, exercising the rewrite at a real site) plus a standalone deep-recursion discriminator at `test/golden/deep_tail.talma` (depth 1M, exercising what happens *without* TCO). The discriminator's discrimination: depth 1M succeeds under T14b.A (exit 64); SIGSEGVs under T14a.A (exit 139). The same source runs cleanly with TCO and crashes without. That is what the C2 work is for; the discriminator makes the difference visible at a depth no smoke test would reach.

T14b is bridge-free: no surface change, T14a.A can compile T14b's source directly. It is the first introducer-shaped tier in the closures arc that does not need a bridge, because what it introduces is an emit-time recognition rule, not a surface form.

## What the closures arc taught the project

Six things came out of T11 through T14b that are now load-bearing for the rest of the chain:

- **An arc-shape proposal can scope an arc's destination but cannot fix its tier count.** The closures arc's tier count went 4 → 7 → 5. Both reframes were substrate-driven. The methodology recognizes this as a feature of how arcs work, not a failure of arc planning. DESIGN.md §13's restructuring around themed arcs (no pinned tier numbers) reflects this directly.
- **Bridge accumulation is texture worth tracking.** Introducer tiers that introduce new surface forms need bridges; refinement tiers and dogfood tiers don't. The closures arc has more bridges than any prior arc because it has more sequential introducers.
- **Mid-implementation findings extend audit-time framings rather than rewriting them.** T11, T12, T13, and T14a each surfaced findings the audit had not anticipated; in each case the resolution extended what the audit had specified rather than starting over. The pattern (audit specifies a level; substrate reveals adjacent levels need parallel handling) is now familiar enough to plan around.
- **Source cleanliness can be preserved by pushing transformations into the emitter.** T13's P2 decision (closure-passing as an emit-time synthesis, not a source-level signature widening) is the canonical example. The user's source stays the surface they can read; the closure-passing convention lives one layer down. This is option-preservation against §1.5: when the surface-shift arc lands, the surface is already clean.
- **The fixed-point check catches link-time bugs that no smoke test can.** T13's malloc-registration bug at `TFnRef`/`TLambda` sites surfaced because `collectRefs` did not register malloc, the dogfood ran fine, smoke tests passed, but self-emit failed at link time because a function reference was missing from the per-defn preamble. The freeze gate caught it; the chain learned that the freeze gate's bug-catching scope is wider than runtime correctness.
- **§1.5 is load-bearing from T11 onward.** Every tier in the closures arc has at least one decision where §1.5's target shape is the load-bearing reason a particular form was chosen (T11's `FnType` extension to carry `conv`; T13's source-cleanliness preservation; T14a's choice of `(fn-rec ...)` shape over alternatives that would have been harder to migrate to braces). The pre-§1.5 chapters (4 and 5) describe the project accurately for their tier-range; this arc is where the more concrete commitment becomes the discipline at every decision point.

The arc closes at T14b. The chain has first-class functions, closures with capture, recursive lambdas, and tail-call optimization through variable callees. The elab\* family bulk migration is deferred to a future arc with no substrate predetermination. The closures arc's destination, in §1.5 terms, is reached: Talma's surface can express function values, capture, and recursion in a shape that the surface-shift arc can carry into braces without re-litigating the closures decisions.

---

This chapter is the endpoint of the journey's catch-up to the present. T15 (the start of the runtime-semantics RC arc) and T16a are frozen as of this writing, but the RC arc is mid-flight. The brief that scoped this catch-up was explicit: stop here. Documenting T15 now would risk writing chapters the rest of the arc reframes. The RC arc gets its chapters when it closes.

The journey, as of this chapter, has caught up to where the closures arc itself was when its substrate stopped moving. From here, the next chapter waits.
