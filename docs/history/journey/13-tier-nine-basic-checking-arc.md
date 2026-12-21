# Chapter 13. Tier nine, the basic-checking arc, T9 through T10b2b

Five tiers. Two mid-flight splits. The chain's first restrictive tier and the longest mid-arc reframing the project has produced. This is the basic-checking arc, and it is the chapter where the tier-discipline rules from Chapter 5 get their hardest test.

What lands at the end is small to describe: a basic type checker, a richer surface, the variant-types-as-parameters that the type checker needs, and the bulk migration that retypes the compiler's hand-rolled `(... i64)` declarations to their morally-correct shapes. What lands during the work is large: an original two-tier plan (T9, T10) that grew into a five-tier arc (T9, T10a, T10b1, T10b2a, T10b2b), each split surfacing a real precondition the previous framing did not have.

The chapter walks the tiers in order. The splits are the substance. The arc's other gift to the methodology, named at the end, is *what a restrictive tier is and how it differs from every prior tier*.

## A new shape of tier: restrictive

DESIGN.md §4.1 names a category the chain has not encountered before: a *restrictive* tier. Every tier so far has been *additive* (T1 through T8 each accepted a strict superset of the previous tier's language, except for T5a/T5b's keyword renames where the bridge pattern absorbed the non-additive transitions). A restrictive tier is different: T_N narrows the set of programs accepted. Source that worked in T_(N-1) might not work in T_N because the new tier rejects programs the previous tier compiled.

The methodology has had this on its radar since DESIGN.md §4.1: a restrictive tier is going to break the *strict superset* version of the self-hosting contract, and the arc that introduces one will need to handle it carefully. The options DESIGN.md named in advance:

- **Split the tier.** "T_N: feature warns" then "T_(N+1): feature errors." Self-hosting at T_N is normal because warnings do not reject programs.
- **Budget for two-to-three times a normal tier** and do the checker plus the source migration in one tier.
- **Add an opt-out escape hatch** that the tier's own source uses, deleted incrementally in later tiers.

The arc that follows uses *all three* in different combinations across its splits. T9 uses option three (an explicit escape hatch named at every dependent site). T10a/T10b1/T10b2a/T10b2b together form a worked example of option one (split the tier, then split it again when new preconditions surface). The split discipline is the chain learning what the methodology suggested it would have to learn.

## T9: the checker, plus a surface extension, plus an escape hatch

T9 is an introducer tier and the first restrictive tier. Three load-bearing pieces land together, because each is a precondition for the others:

- A basic type checker (`typeCheck`) that walks every defn body validating declared annotations: call argument types, return types, if-branch agreement, switch-scrutinee types, per-builtin operand and result types.
- A surface extension allowing variant-type names from `(data ...)` declarations as parameter and field types. `parseCoretype` was renamed `parseType`; the parser now consults the variant table built during `(data ...)` desugaring and returns `(DataType np nl)` when the identifier names a parent type registered in `vt`.
- The compiler's existing hand-rolled annotations stay as they are. Every `(t i64)`, `(s i64)`, `(sig i64)` continues to mean "untyped slot, i64-shaped." The migration to morally-correct types comes later.

The escape hatch is the trick that holds the three pieces together. T9's `tEq` (the type-equality check) treats `(Prim Long)` as universal: any value unifies with `i64`, and `i64` unifies with anything. Three classes of site depend on this: `TGetField` results (raw tuples are unityped at T9), `TTuple` results (same), and store-builtin value slots (the source passes `i64` into `Byte`/`Int` slots; the elaborator and emitter handle the narrowing). Each carries a `; T9 escape hatch:` comment naming the migration target.

The escape hatch is *the migration tool, not a permanent feature*. T9 ships with it. T9b (the originally-planned bulk-migration tier) was supposed to delete it incrementally as `(t i64)` declarations migrated to their morally-correct shapes. When no live use remained, the `Long`-as-universal clause from `tEq` would go away.

That is the original plan. What happened instead is the rest of this chapter.

## T9 also brings up the question that makes T10 hard

T9's `cwTy` dogfood is one site: the renderer that converts a CoreType to surface text (`i8`, `i32`, `i64`, `ptr`, `noreturn`). Before T9, this was a five-arm switch on hand-rolled numeric tags. After T9, it is a six-arm match on the new `(data CoreType ...)` declaration with sixteen variants (covering the reference project's eventual primitive vocabulary: `Byte`/`Short`/`Int`/`Long`, the unsigned siblings, `Float`/`Double`, the misc primitives `Boolean`/`Char`/`String`/`Unit`, and Talma-specific `Ptr`/`Noreturn`). The mandatory `_` arm is structurally unreachable for the five surface-emitted variants, but renders `Noreturn` defensively.

T9 also renames `(data Unit ...)` (the compilation-unit type) to `(data Program ...)`. Reason: the name `Unit` collided with the new primitive-type vocabulary, and freeing it for its primitive-type meaning was the option-preserving choice. About thirty sites: the data declaration, the `unitFns`/`unitData`/`unitDefns` accessor calls, `emitUnit` to `emitProgram`, `ecUnit` to `ecProg`, local `unit` parameters to `prog`. The audit recognized this as the right resolution; the alternative (deferring the rename to a future tier) would have been more disruptive when the collision did become live.

This is the first place in the chain where a directional commitment from DESIGN.md §1.5 (Talma's surface target on the reference project) shows up as a *concrete* design pressure on a tier. T9's `(data CoreType ...)` could have used Talma-specific names (the existing `i8`/`i32`/`i64`/`ptr`/`noreturn` from §7), and at T9 that would have been smaller. The implementer chose the the reference project-aligned vocabulary instead, because every later tier would have to migrate at some point. Doing it at T9 made T9 bigger; not doing it would have made every later tier carry a rename.

T9's rendered surface text in diagnostics stays on the user's surface vocabulary (`i8`, `i32`, `i64`, `ptr`, `noreturn`), not on the new the reference project-aligned primitive names. Per audit fold-in: error messages should track what the user typed, and what the user types at T9 is still the T1 surface. The internal vocabulary diverges from the rendered vocabulary; the surface-shift arc, when it lands, will move both together. This is one of the small option-preserving choices that does not show up in any feature list: keep the diagnostics on the surface the user can read today, even when the internals already use the surface the user will read tomorrow.

## The escape hatch's job

T9 ships with an explicit escape hatch in `tEq` because the alternative was either much more work in T9 or much less safety. The shape of the hatch:

```talma
; tEq: the type-equality check
; T9 escape hatch: (Prim Long) is treated as universal.
; Any value unifies with i64, and i64 unifies with anything.
; This is the migration tool, not a permanent type-system feature.
; T9b deletes it as (t i64) declarations migrate to morally-correct types.
```

Three things to notice. First, the hatch is named at the site that defines it. Second, every dependent site (the `TGetField` result rule, the `TTuple` rule, the store-builtin value slots) carries a `; T9 escape hatch:` comment naming the migration target. Third, the hatch is named *to itself*: the comment in `tEq` does not just say "this is here for T9." It says "this is the migration tool, not a permanent feature, T9b deletes it as (t i64) declarations migrate." The comment encodes its own deletion plan.

This is what option three from DESIGN.md §4.1 looks like in practice. The tier ships with an escape hatch; the source is annotated at every dependent site; the deletion plan is written down. The rule the chain learned: *escape hatches are legitimate when their lifecycle is named*. An escape hatch that just exists is a debt; an escape hatch that names its deletion target is scaffolding.

## The audit-approved size override

T9 is the first tier in the chain that exceeds the size discipline DESIGN.md sets for normal additive tiers. The override was audit-approved on the basis of §4.1's allowance: a restrictive-and-introducer combined tier is expected to run two-to-three times a normal tier's size, and the alternative (splitting the checker introduction from the surface extension) would have produced two tiers neither of which could self-host on its own. T9 is bigger than the chain's earlier tiers; the size is a recorded decision, not silent drift.

The chapter records this because the rule the chain learned is more interesting than the override itself. The size discipline is not a correctness gate. It is scaffolding to keep the implementer's tier-by-tier work bounded enough to read in a sitting. When a tier's audit-approved scope genuinely needs more, the override happens explicitly and is named. T9's size is one such named override. T10a and the four T10b sub-tiers that follow each stay within their own independent budgets, because the splits are what made the smaller-piece-per-tier discipline possible.

## T10a: the first split, in service of T10b

T10's original plan was: bulk-migrate the variant-typed annotations across the compiler. Take every `(t i64)` that was morally a `Term`, retype it to `(t Term)`. Same for `(s i64)` to `(s Surface)`. About 150 sites estimated. With the migration, T9's escape hatch becomes deletable and the `Long`-as-universal clause in `tEq` goes away.

That plan did not survive contact with T7's match lowering.

T7's `elabMatch` lowered match-arm binders to `(tGetField __sN N)` Term nodes. Under T7's conditions, this was right: there was no type checker yet; raw `tGetField` produced shorter `.clif`; the synthesized accessor would have been a function-call wrapper that Cranelift would inline anyway (Chapter 12 walked the reasoning). Under T10's conditions, the same lowering is wrong. Once T9's checker is active and the bulk migration retypes parameters as variant types, match-arm binders type to `(Prim Long)` (because `tGetField` from `__sN` produces an `i64`-typed value), and recursive call patterns (`(collectRefs val ...)`, `(tcExpr val ...)`) fail `tEq`'s strict comparison once the escape hatch is deleted.

The fix: change `elabMatch` to lower binders through synthesized accessor calls instead of raw `tGetField`. Each binder at slot N becomes `(tCall <synthAccessorName V fieldName> __sN)`. The synthesized accessor's declared signature (`((v Term)) Term`, etc.) flows through `tcCall`'s return-type rule, and the binder carries its declared variant field type without any change to `typeCheck` itself.

This is one of the most carefully-recorded decisions in the project. The T10a commit message names it explicitly: *T7's audit fit T7's conditions; T10a is making T10's decision for T10's conditions; both decisions are correct for their tier's conditions*. Not a reversal. Not a bug T7 shipped with. The chain's invariant is that *each tier is decided against the conditions at its time*, and conditions changed between T7 and T10.

The chapter records this because the easy version of the story would be "T7 was wrong, T10a fixed it." That version would be wrong. T7 was right at T7. T10a is right at T10a. The change is in what the conditions select for, not in whether T7's choice was correct when it was made.

T10a's dogfood is the change to `elabMatch` itself, plus the supporting widening of `vEntry` from a 6-tuple to a 7-tuple (the new slot carries the variant's field list, used by `synthAccessorName`), plus a single call-site change in `expandVariant`. Three substantive pieces. T10a freezes; the bulk migration that T10a was a precondition for is the next tier.

Except that the bulk migration tier did not survive contact with the substrate either.

## T10b1: the second split, in service of T10b2

T10b's original plan was: land the bulk migration as a single tier. Variant-typed parameters across about 80 defns. Field-decl migrations on five `(data ...)` declarations. The synthesizer signature change so constructors and accessors declare parent-type return and parameter types. The retirement of the hand-rolled `(defn ccTail () i64 0)` and `(defn ccSysv () i64 1)` in favor of `(data CallConv (CcTail) (CcSysv))`. All in one tier. Under T9's existing master `tEq` clause (the escape hatch), the migration was framed as "anytime-safe."

The framing was wrong. During implementation:

- The migration's first phase included migrating `(ret Type)` on `FnSig` and updating the synthesizer so constructors and accessors declared parent variant types.
- After these changes, `parseType` returned `Type` (via `(Prim ...)` and `(DataType ...)` constructors), `(fnSigRet sig)` returned `Type`, and several other sites yielded `Type` or `CoreType` values.
- These values flow into if-branches against `lexDie`-style functions whose declared return is `noreturn`. Concrete example: `tcCall`'s body has `(if (icmpEq entry 0) (lexDie ...) (let ... (fnSigRet sig) ...))`. The left branch is noreturn; the right branch is now `Type`.
- T9's `tEq` master clause is `(if (ior (tIsLong a) (tIsLong b)) 1 ...)`. Neither side is `Long`. Falls through to structural comparison. Tags differ (`tagPrim` vs `tagDataType`). Returns 0. The if-branch type-check rejects.
- The bootstrap binary running the type-check is T10a.A, frozen. T10a.A's type checker uses T9's rules. Even if the source contained the new noreturn rule, T10a.A's *own* checker doesn't.

So the bulk migration's preconditions could not land directly on T10a.A's source: T10a.A's checker would reject them.

The audit recognized this as structurally a separate tier: the rule addition is one feature; the bulk migration is another. T10b1 lands the rule first, against T10a.A's substrate where the master clause still covers all live cases (every branch types to `Long`). T10b2 lands the bulk migration against T10b1's substrate where the noreturn rule is already in force.

The rule itself, named at two sites:

- **TIf:** branches agree iff one is noreturn or both have equal type. Result type is the non-noreturn branch.
- **TSwitch:** an arm is acceptable iff its type is noreturn or matches the default's type. Switch's overall type stays as the default's.

Symmetric to `tcCall`'s existing tail-call return-type rule, which already handled noreturn. T10b1 does *not* add the symmetric rule for the case where the default is noreturn but arms are not. T10b1's source does not exercise that case; if T10b2 surfaces a need, T10b2 can add it. The current shape is the minimum needed.

This is the second invocation of the *decisions-against-current-state* discipline. T10b1 is not a fix for a T9 bug. T9's checker shipped without the noreturn rule because T9 did not need it; the master `Long`-as-universal clause covered `Long`-vs-`Noreturn` implicitly when every branch typed to `Long`. At T10b2's conditions the rule becomes load-bearing; T10b1 adds it for T10b1's conditions. Both decisions are correct for their tier's conditions.

The chapter records this because the easy version of the story would be "T9 forgot a rule." That version would be wrong. T9 did not forget; T9 did not need the rule. The conditions changed.

## T10b2a: the third split, in service of T10b2b

T10b1 freezes. The bulk migration plan is still scoped as one tier. The implementer starts implementing T10b2.

Same shape happens again. Different surface, different precondition.

T10b2's first phase included the synthesizer signature change. `synthCtorDefn` and `synthFieldAccessor` would thread `tNp/tNl` from `expandVariant`, so synthesized constructors would declare parent-type returns and synthesized accessors would declare parent-type parameters. Without that change, the bulk migration's parameter declarations would have no source-level constructors and accessors that agreed on types. Logically a precondition.

Once that change lands, every `Type` value flowing through the emit path is no longer guaranteed to be `(Prim ...)`. `synthCtorDefn` produces defns whose declared return is `(DataType np nl)`. The emit path's `primKind`-based dispatch sites encounter inputs they do not currently handle. Specifically: ten unguarded primKind-dispatch sites (six render sites, four dispatch sites) assume every Type they see has the `Prim` tag and unwrap directly to the inner CoreType.

At T10b1, the unwrap was total and correct. The synthesizer hardcoded `i64` on every constructor's declared return; no hand-coded defn declared a variant return type either; `parseType` only produced DataType values when invoked on identifiers registered in `vt`, and at T10b1 only hand-coded parameter declarations could choose what `parseType` returned, none of which named a registered variant type. Every Type flowing into `cwFnRet`, `cwDirRet`, the dispatch sites, and so on was *guaranteed* to be `(Prim ...)`.

At T10b2 (still scoped as one tier), the synthesizer change breaks that guarantee. The unwrap is no longer total. The chapter could pretend the emit-path extension was a small follow-up edit; honestly, it was not. It was a feature gap that T10b2's preconditions surfaced, not a defect T10b1 shipped with. *Same shape as the noreturn-rule precondition that produced the T10b1 split: a precondition for the bulk migration that has to land in its own tier first.*

The split that emerged: T10b2a is the emit-path extension. Two new helpers: `typeToEmitTag` (maps a Type to its emit-relevant CoreType tag; `DataType` maps to `tagLong`; `Prim` unwraps via `primKind`) and `cwAnyTy` (renders a Type as CLIF text; `DataType` emits `i64`; `Prim` unwraps via `primKind` and delegates to `cwTy`). Ten primKind-dispatch sites in T10b1's source rerouted through these helpers. T10b2b is the bulk migration proper.

This is the third instance of the same protocol. Each time: the implementer starts implementing the next tier; the substrate audit surfaces a precondition the previous framing did not have; the implementer and auditor recognize the precondition as structurally a separate tier (one feature, decided against its own conditions); the work splits. The split is recorded as "structurally a separate tier" because *that is what the methodology says it is*.

## T10b2b: the bulk migration finally lands

T10b2b is the dogfood half of the T10b2a/T10b2b pair, and the long-deferred completion of the original T10b plan. The substrate audit surfaces some honest count corrections: T10b2's earlier proposal estimated 24 Surface-typed defns; T10b2a's freeze message recorded 38 after a second walk; the actual count against T10b2a.A is 44. The commit message names this explicitly: *44 is a recount, not a scope expansion. None of these defns are new since T10b2's substrate audit; the earlier walks just missed parser/check helpers.*

The migration's substantive pieces:

- **Parameter migrations across about 80 defns.** Surface (44), Term (17 plus 4 helpers via other names), CallConv (22), Type (12), plus a handful of others. False positives carefully verified to stay `i64`: lexer state 5-tuples, scope cons-cells, env cons-cells, heterogeneous arrays, 4-tuple state aggregates, raw heap pointers.
- **Field-decl migrations on five `(data ...)` declarations.** `Term`'s self-referential fields (`val`, `body`, `cond`, etc.) become `Term`. `FnSig.ret` becomes `Type` and `FnSig.conv` becomes `CallConv`. `Type.Prim.kind` becomes `CoreType`. Surface, Token, DataEntry, and Program field declarations stay unchanged (their fields are slices, integers, or arrays, not variant types).
- **The `(data CallConv (CcTail) (CcSysv))` declaration.** Retires the hand-rolled `(defn ccTail () i64 0)` and `(defn ccSysv () i64 1)`. Numerical tag values align by declaration order. Three tag-comparison sites rewrite to the `(icmpEq (getField <X> 0) (tag<V>))` pattern; four storage sites flow through unchanged in surface (their receivers become `CallConv`-typed via the parameter migrations).
- **The synthesizer signature change** (the precondition T10b2a surfaced). Constructors declare parent-type returns; accessors declare parent-type parameters.
- **The master `tEq` `Long`-as-universal clause** stays structurally; only its commentary narrows. The clause is not deleted at T10b2b. Most live uses migrate. The remaining live uses (raw tuples, store-builtin value slots) are tier-appropriate slack and stay covered. The clause's deletion is deferred to a future tier when the remaining slack itself can be retyped.

The chapter pauses on the last point. The original T9 plan said the escape hatch would be deleted incrementally as `(t i64)` declarations migrated, and *finally* deleted from `tEq` when no live use remained. T10b2b migrates most of the live uses, but not all. The hatch survives the arc.

The honest framing: T9's plan said "T9b deletes it incrementally"; the actual outcome is "T10b2b deletes most of the live uses; the clause survives because raw-tuple and store-builtin slots still need it." The plan was right in shape (incremental deletion as the migration proceeded) and approximately right in size (most of the live uses gone). The plan was wrong in finality: the arc does not end with the clause deleted. A future tier that retypes raw tuples would close the gap. T10b2b records this rather than smoothing it.

## What the arc taught the project

Five things came out of T9 through T10b2b that are now load-bearing for the rest of the chain:

- **A split is sometimes the right response to a substrate-surfaced precondition.** The original T10 plan was one tier; the T10a split was the first response; the T10b1 split was the second; the T10b2a split was the third. Each split was the *implementer plus auditor* recognizing that the precondition deserved its own tier rather than being patched into the in-progress one. The pattern is the same each time: surface, frame as a new feature for the new conditions, land it as a tier.
- **Decisions are made against current state, not against earlier states.** T10a's `elabMatch` change is not a reversal of T7's audit. T10b1's noreturn rule is not a fix for a T9 bug. T10b2a's emit-path extension is not a defect T10b1 shipped with. Each is a tier deciding against its own conditions, with the previous tier's decision having been correct against *its* conditions. This discipline gets a name in the project's feedback memory (`feedback-decisions-against-current-state`); the basic-checking arc is where it earns its keep.
- **Escape hatches are legitimate scaffolding when their lifecycle is named.** T9's `Long`-as-universal clause ships with comments naming its migration target at every dependent site, plus a comment in `tEq` itself naming the deletion plan. The hatch survives the arc longer than the plan claimed it would, and the chapter records that honestly. The discipline is not "the deletion plan must be exact"; it is "the deletion plan must be written down and visible at every dependent site."
- **Restrictive tiers can use audit-approved size overrides.** T9's diff went over the soft cap. The override is named in the commit. The rule is not that tiers cannot exceed the cap; it is that exceeding the cap is a recorded decision, not silent.
- **A bulk-migration tier's count is not stable.** T10b2 estimated 24 Surface-typed defns; T10b2a found 38; T10b2b's audit found 44. Each higher count was a recount, not a scope expansion. The chain accepts this as substrate-honest texture rather than as a budget violation. *The substrate is the source of truth; the proposal is the implementer's best estimate at proposal time, and a recount is information.*

The next chapter is the closures arc, T11 through T14b. Five tiers, three reframings (4 → 7 → 5), one introducer-tier proposal that earned the largest written design audit in the project. The rhythm of "split when a precondition surfaces" continues. The new wrinkle is that closures introduce capture, which interacts with calling conventions, tail-call discipline, and the type checker simultaneously, and the arc has to find a path through that does not foreclose the eventual surface-shift to the reference project-shaped code.
