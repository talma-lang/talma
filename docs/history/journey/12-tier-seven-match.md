# Chapter 12. Tier seven, `match`, and tier eight, the bulk match dogfood

Two tiers, one rhythm. T7 introduces `(match ...)` and dogfoods one site. T8 sweeps the bulk. The pattern is the third instance of introducer-then-dogfood (after T1/T2 and T3/T4), and the second time the rhythm shows up the way the methodology imagines, with one small tier proving the feature and a follow-up tier spreading it.

What is different at T7/T8 from the previous instances: the introducer is heavier than T3 was, the bulk dogfood at T8 is smaller than T4 was, and the form of `match` itself opened a new design surface that earned a written proposal of comparable depth to T5c's. Match is the first surface form where the lowering question (where does the new form become old IR) had a non-trivial answer. The previous introducers had obvious lowerings; this one did not.

The chapter walks T7's design first, T7's dogfood second, then T8 in proportion to its smaller weight.

## What `match` is, in T7's surface

```
(match s
  ((SInt n)            (handleInt n))
  ((SIdent ptr len)    (lookup ptr len))
  ((SString ptr len)   (storeString ptr len))
  ((SByteList _ _)     0)
  (_                   (lexDie (sLine s) (sCol s) (addrOf errBad))))
```

A `(match ...)` expression takes a scrutinee, then a sequence of arms. Each arm is `(<pattern> <body>)`. A pattern is either `(<VName> <binder>...)` for a variant with field bindings, `(<VName>)` for a nullary variant, or the literal `_` for the default arm. Each binder is either an identifier (bound to the field value in the arm body's scope) or `_` to ignore the field.

The default arm is *mandatory* at T7. Every match expression must terminate with a `_` arm. This is one of T7's load-bearing design choices and the chapter will return to it.

What the form is *not* at T7, recorded so the option-preservation lens applies:

- No nested patterns. `(match t ((TLet (TVar n) val body) ...))` is rejected.
- No or-patterns. `((TInt | TLitInt n) ...)`.
- No guard clauses. `((TInt n) when (icmpGt n 0) ...)`.
- No literal patterns. `((SInt 0) ...)`.
- No as-patterns. `((SInt n) @ s ...)`.
- No refutable patterns in `let` position. `let` keeps its T2 shape.

Each is something a future tier could earn. None are precluded by T7's design. The grammar is the simplest one that lets `match` earn its keep against the synthesized accessor convention T6 established.

## Why T7 earned a proposal

T7 is the second tier with a written `PROPOSAL.md` (T5c was the first). The proposal is in `talma_tier7/PROPOSAL.md`; it ran longer than T5c's. The reason was that match has more design surface than `(data ...)` did. Five questions had genuine alternatives:

1. **Where does match lower?** Parser, elaborator, term, or somewhere in between. Same question Chapter 9 walked for destructuring let, but `match`'s answer is not obvious.
2. **Should the lowering produce calls to T6's synthesized field accessors, or raw `tGetField` reads?**
3. **How does the elaborator resolve variant names?** T6's `expandDataDecls` had thrown away the structured information about each `(data ...)` declaration in favor of a flat list of synthesized defns.
4. **Is exhaustiveness enforced at T7, or deferred?**
5. **Is the default `_` arm mandatory, or auto-synthesized when missing?**

Each was settled by the proposal before any code landed. The chapter walks each in the order they were resolved.

### Lowering location

The proposal's first beat: lowering happens at elab, not at parse and not as a new IR node. Same precedent Chapter 9 established for destructuring let. The form is purely surface; no new core IR is introduced. A `(match s arm0 arm1 _)` becomes the existing `TLet`-then-`TSwitch`-with-`TGetField`-bound-fields shape that T1 already handles. Match is desugaring, not extension.

The argument against introducing a new term node was the same as Chapter 9's against `TLetTuple`: every consumer of the IR (the emitter, future passes, anything that walks `Term`) would have to handle the new node, which is a wider blast radius than a surface feature deserves. The argument *for* lowering at parse time was even weaker than for destructuring let, because match's variant-resolution logic is genuinely semantic (it needs the variant table that the pre-pass builds), and parsers should not be doing semantic resolution.

### Synthesized accessors versus raw `tGetField`

This is the more interesting design beat, because it surfaced a tension between two pieces of prior work.

T6 established a hand-written-call-site convention: read variant fields via the synthesized accessor (`tStringPtr t`), not raw `(getField t 3)`. The accessor carries variant identity, which a future T9+ type-checker can use. The hand-rolled `tokStrPtr` shape (slot 3 of either TString or TIdent) cannot.

T3 established a different convention for compiler-generated lowerings: `elabDestructureLet` (Chapter 9) emits raw `tGetField` Term nodes to bind destructured fields. No accessor calls.

The proposal's audit walked through both. The conclusion: T7 follows T3's precedent, not T6's. The reasoning has two parts.

First, by the time the elaborator is emitting `tGetField` for a match arm, it has already validated the variant identity at the pattern site (via the variant table). The synthesized accessor's type-information property exists for *hand-written call sites* where the variant is implicit in the source's choice of accessor; in compiler-generated lowering, the variant is known by construction. There is no additional type information to carry.

Second, lowering through synthesized accessor calls would be one extra indirection per binder for no semantic gain. The synthesized accessors are themselves one-line `(defn <name> ((v i64)) i64 (getField v N))` defns that Cranelift would inline anyway. Raw `tGetField` produces the same machine code with shorter `.clif` and matches the destructuring-let precedent.

The proposal is explicit about the audit history here: an early hint pointed toward synthesized accessors, but the hint did not survive contact with `elabDestructureLet`. The chapter records this because the surfaced-then-resolved tension is part of how design decisions actually get made, and the cleaned-up version (just "we use raw `tGetField`") would erase the work that produced it.

### Variant-name resolution

T6's `expandDataDecls` consumed `(data ...)` forms and replaced them with a flat list of synthesized `(defn ...)` Surface nodes. After that, the elaborator had no structured way to ask "what is the tag of variant V of type T?" or "what arity does variant V have?" The answers existed in the synthesized defns, but parsing them back out would have been brittle.

The resolution: extend the pre-pass to build a variant table alongside the new form list. While `expandDataDecl` walks each declaration, it already has the variant name, tag (declaration order), field arity, and parent type name. Push them into a sibling list. The pre-pass returns both the new form list and the variant table; the elaborator threads the variant table alongside `fns` and `data`.

```
expandDataDecls : forms -> (forms', vTable)
elabExpr        : ... vTable ... (sixth sibling parameter)
```

The proposal flagged a risk and a fallback: if threading the table as a sixth sibling parameter ballooned past about fifty lines of churn during implementation, that would be the genuine signal to bundle `(fns data vTable)` into a single unit-metadata structure. The decision was to thread for now, watch for the signal, and bundle if and when it arrived. (It did not. Three sibling tables proved manageable; the bundle stayed deferred.)

The proposal also surfaced and resolved a uniqueness question. T6 had deferred the cross-type variant-name collision question because no language-level collision existed (T6's hand-written sites used unambiguous synthesized names). T7 has to make variant names globally unique across all `(data ...)` declarations, because the elaborator's lookup is keyed only on the variant name. The proposal verified against T6's source that the existing seven types declared 28 variants with no collisions across declarations. The pre-pass enforces uniqueness at variant-table construction time; future declarations that introduce a collision produce a diagnostic at the second `(data ...)` site, positioned at the second `V` identifier (not the wrapping `data` keyword and not the first declaration). The diagnostic points at the new code that needs to change.

### Exhaustiveness, deferred to T9+

The proposal's reasoning, distilled: full exhaustiveness checking needs the type system to know the variant set of the scrutinee's static type. Talma does not have that until T9+. T7 cannot meaningfully check exhaustiveness without either solving a problem out of scope or producing a check that is wrong.

The proposal frames this as option-preserving. If T7 hard-coded a "must enumerate all variants" check, the rule would either be too strict (rejecting valid programs that intend wildcard fallthrough) or too lax (a false sense of safety). The right tier to introduce the check is T9+, when the variant set is recoverable from a static type. T7 stays permissive; a future tier earns the check.

This is the second concrete invocation of invariant 7's option-preservation discipline (Chapter 11's per-field accessor decision was the first). The chapter records this because the discipline is now load-bearing: T7's exhaustiveness deferral is *because* a stricter rule now would foreclose the path to a sounder rule later.

### The mandatory `_` arm

The most surface-facing decision in the proposal. Should every match expression require a default arm at T7?

The argument for mandatory: the writer states the failure mode explicitly. If a variant goes unmatched and the source has no `_` arm, T1's existing `Switch` lowering would take whichever default body the elaborator synthesized. Auto-synthesizing a trap fallback would fabricate a shape T9+ might want to revisit. Mandating the arm at T7 makes the writer's intent visible.

The argument against: when every variant of a `(data ...)` type is enumerated, the `_` arm is runtime-unreachable. Mandating it adds a line of source for nothing.

The proposal chose mandatory. The reasoning: T7 does not know enough to elide the `_` requirement. The elaborator could in principle special-case "every variant is enumerated and the `_` is therefore unreachable," but that is exactly the kind of judgment the not-yet-built type system is supposed to make. T7's mandate is uniform; T9+'s exhaustiveness pass will relax it uniformly.

The mandate even applies to single-variant types. `(match p ((Point x y z) <body>))` against `(data Point (Point (x i64) (y i64) (z i64)))` still requires a `_` arm, runtime-unreachable but syntactically present. The diagnostic message names the tier-current-ness of the rule explicitly: *T7 requires every match to terminate with a `_` arm; T9+ may relax this once exhaustiveness checking arrives*.

The chapter records this because it is one of the cleanest examples of an explicit option-preserving choice in the chain. The mandate has a real source-size cost. The cost is paid because the alternative would be a tier-current heuristic that a later tier would have to walk back. T7 chooses the boring, uniform, safe rule and lets the exhaustiveness pass handle the exception case when it lands.

## T7's dogfood: `collectRefs`

T7 dogfoods one site: `collectRefs`, the function that walks a `Term` pre-order accumulating function-reference and data-reference tables for the per-defn preamble.

The site was picked over the alternatives (`elabExpr`'s 4-arm Surface dispatch, `parseExprGo`'s Token dispatch, the larger emit-side dispatchers in `emitValue` and `emitTail`) for three reasons. It dispatches on `(termTag t)` over all eleven Term variants, exercising the lowering's full surface in one site. Its body is small and the rewrite reads cleanly. It uses synthesized accessors post-T6, so the rewritten site's `.clif` is directly comparable to the pre-rewrite output for sanity-checking during freeze-gate iteration.

The pre-T7 shape was an 11-arm switch on `termTag` with most arms farming work out to small `collectRefs*` helpers. The post-T7 shape:

```talma
(defn collectRefs ((t i64) (fns i64) (data i64)) i64
  (match t
    ((TLitInt _)             (tuple fns data))
    ((TVar _ _)              (tuple fns data))
    ((TLet _ _ val body)
      (let (fns1 data1) (collectRefs val fns data)
        (collectRefs body fns1 data1)))
    ((TIf cond th el)
      (let (fns1 data1) (collectRefs cond fns data)
        (let (fns2 data2) (collectRefs th fns1 data1)
          (collectRefs el fns2 data2))))
    ((TCall np nl args n)
      (let fns2 (namerefAdd fns np nl)
        (collectRefsArgs args n 0 fns2 data)))
    ((TTailCall np nl args n)
      (let fns2 (namerefAdd fns np nl)
        (collectRefsArgs args n 0 fns2 data)))
    ((TSwitch scr cases n def)
      (let (fns1 data1) (collectRefs scr fns data)
        (let (fns2 data2) (collectRefsCases cases n 0 fns1 data1)
          (collectRefs def fns2 data2))))
    ((TTuple els n)
      (let fns2 (namerefAdd fns (addrOf clMallocName) 6)
        (collectRefsArgs els n 0 fns2 data)))
    ((TGetField tup _)        (collectRefs tup fns data))
    ((TAddrOf np nl)          (tuple fns (namerefAdd data np nl)))
    ((TBuiltin _ _ args n)    (collectRefsArgs args n 0 fns data))
    (_                        (tuple fns data))))
```

The five smallest helpers (`collectRefsLet`, `collectRefsIf`, `collectRefsSwitch`, `collectRefsCall`, `collectRefsTuple`) are deleted; their bodies inline cleanly into the match arms. The two list-walking helpers (`collectRefsCases`, `collectRefsArgs`) stay, because they walk lists rather than `Term` values and the dispatch-rewrite does not affect them.

The trailing `_` arm is mandatory per T7's rule and runtime-unreachable: every Term variant is enumerated above. The body `(tuple fns data)` is a no-op pass-through. T7's rule says it has to be there; the writer chose what it does.

## The bridge

T6 cannot parse `(match ...)`. The bridge in `talma_tier7/bootstrap/compiler.talma` is T6's source plus `kwMatch`, `kwUnderscore`, the dispatch arm in `elabFormGo`, `elabMatch` itself, the helpers it needs, and the `expandDataDecls` extension that builds and returns the variant table. The bridge's own source uses pre-match shapes throughout (every existing switch site stays untouched in the bridge source). The bridge runs once: T6.A compiles bridge to bridge binary; bridge binary compiles `src/compiler.talma` to `t7.clif` to `frozen.clif`. From there the tier self-hosts.

The bridge for T7 was the largest in the chain so far. T5a's bridge added two lines. T5b's added parallel data symbols and dispatch arms for seventeen surface forms. T7's bridge added a complete keyword, a lowering function with helpers, and the variant-table extension to a pre-existing pass. The size is proportional to what the introducer is introducing; T5a was a one-keyword rename, T7 is the introduction of pattern matching.

## T8: the bulk dogfood, with a kept-helpers rule

T8 walks the six switch-on-variant-tag sites still in the compiler after T7's `collectRefs` dogfood. The sites and their dispatch shapes:

| Site | Type | Variants enumerated |
|---|---|---|
| `parseExprGo` | Token | 8 (every variant) |
| `parseListGo` | Token | 3 explicit + default |
| `parseByteListGo` | Token | 4 explicit + default |
| `elabExpr` | Surface | 4 explicit + default |
| `emitValue` | Term | 11 enumerated + default (`TTailCall` = trap) |
| `emitTail` | Term | 5 enumerated + leaf-default |

Same shape as T2, T4, T6: the previous tier introduced the form, this tier exercises it across the rest of the codebase. T7's binary already accepts `(match ...)`, so T8 has no bridge.

What is interesting at T8 is the *inlining decision*. T7's `collectRefs` rewrite inlined five small helpers because each was a one-to-three-line fold. T8's emit-side helpers are different: most are five to twenty-two lines of `CodeWriter` threading. Inlining them into match arms would push individual arms past twenty lines and bury the dispatch structure.

The rule that emerged: inline by *size*, not by site count. T8 inlines two small helpers (`emitLitint` is one line, `emitGetfield` is two) and folds one redundant helper (`parseExprGo`, which existed only because the original switch needed `tag` as a separately let-bound parameter; match reads tag internally so the two-function shape no longer earns its keep). The thirteen mid-to-large emit helpers (`emitValueLet`, `emitValueIf`, `emitCallValue`, `emitValueSwitch`, `emitTuple`, `emitAddrof`, `emitBuiltin`, and the `emitTail*` family) stay as named helpers. The match arms call them with `t` as before; the rewrite earns its keep at the dispatch site even when the helpers stay.

This is a small piece of design judgment that the chain has not produced before. T2's switch sweep had no helpers to consider (it converted top-level dispatch in place). T4's destructuring sweep had a side benefit (eliminating wrapper accessors in three parser sites, Chapter 10) but no comparable inline-or-extract decision. T8's rule is reusable: when a bulk dogfood walks a dispatch and its arms call out to helpers, inline the small ones, keep the substantive ones. The match form earns its keep in either case.

## Four flavors of `_` arm

T7's mandatory `_` arm rule meets six rewrites. The rule was uniform; the *bodies* of the six `_` arms split into four shapes:

**Forward to existing default body.** `elabExpr`'s `_` calls `elabForm`, matching what the original switch's default was already doing. The existing semantics are preserved verbatim; the `_` arm just renames the default position.

**Sentinel-position trap.** `parseExprGo`'s `_` calls `(lexDie 0 0 (addrOf errBadByte))`. Runtime-unreachable, because every Token variant is enumerated above. The position info `0 0` is a deliberate sentinel: there is no scrutinee position to draw from inside the unreached arm. If the trap ever fires (it cannot, with an enumerated set), the sentinel position would still produce a parseable diagnostic.

**Real-position trap.** `parseByteListGo`'s `_` reads `(getField t 1)` and `(getField t 2)`. Three Token variants are enumerated explicitly; everything else falls through to a real diagnostic (`errByteNonInt`). The variant is unknown at the `_` arm, but Token's slot-1 and slot-2 layout is uniform across every variant the `_` catches, so the raw `getField` is safe. The chapter notes this as the only site in the bulk dogfood that retains a raw `getField` read on a Token value, and names why: the `_` pattern cannot bind across multiple variants. A future tier could add `tokLine`/`tokCol` universal aliases mirroring `sLine`/`sCol`'s role for Surface, if a similar site became load-bearing for another reason. T8 does not.

**Structural-impossibility backstop.** `emitValue`'s `_` and `emitTail`'s `_` both fall here. `emitValue`'s `_` is paired with an explicit `TTailCall` arm; the explicit arm guards an elaborator bug (a `TTailCall` should never appear in value position), and the `_` arm guards every other shape that should not occur. Both bodies are `(cwcTrap cw)` but mean different things, and the source comments distinguish them.

`emitTail`'s `_` arm is the cleanest illustration of the mandate paying off. Six leaf shapes (`TLitInt`, `TVar`, `TTuple`, `TGetField`, `TAddrOf`, `TBuiltin`) collapse into one `_` arm that delegates to `emitTailLeaf`, instead of enumerating six identical delegations explicitly. The mandate forced the implementer to think about what the default *meant*; the answer turned out to be a pleasant collapse rather than a tax.

The four-way split is texture worth preserving because it shows that the mandatory `_` rule does not produce uniform output across sites. The same syntactic constraint produces sentinel traps, real traps, forwarders, and structural backstops, depending on what the dispatch is doing. The rule is the same; the meaning at each site is different.

## What T8 deleted

`termTag` is genuinely unreferenced after T8. Both call sites (the `emitValue` and `emitTail` switches) are gone; the helper at line 1240 of T7's source is removed. The chapter notes this because it is the kind of accumulated dead code that bulk dogfood passes incidentally clean up. T2, T4, and T6 each had similar small deletions; the pattern is now familiar enough to record as such rather than to flag specifically.

`sTag` stays. It has 28 non-match guard-style sites in the parser, elaborator, and expander that match did not touch. Different patterns of use survive the bulk-dogfood pass differently; the rule is "delete what is unreferenced, keep what is still load-bearing."

## The fixed-point check, and what did not surface

T7 and T8 each freeze by the standard protocol. T7's freeze-gate has the introducer-tier wrinkle from Chapter 9 (T6 cannot compile T7's dogfooded source, so the bridge handles the bootstrap). T8's freeze-gate has no wrinkle: T7's binary already accepts every form T8's source uses.

What did not surface, in the now-familiar shape: T7 produced no byte-identicality bugs, despite being a substantial introducer with a heavy bridge. The reasons are the same ones Chapter 9 named for destructuring let, and apply twice as forcefully here: the lowering is mechanical (every match expression has one canonical desugaring), the IR did not change (all match-produced terms are existing nodes T1 already handled), and the fixed-point check is sensitive to compiler self-disagreement, not to source shape.

T8 surfaced no bugs at all. The chapter notes this because the silence of T7 and T8 is itself worth understanding. Three substantial pieces landed (the variant table, `elabMatch`, the bulk site rewrites) without producing the byte-identicality bugs T1's stage E surfaced or the design-question-resolved-at-implementation finds T5c surfaced. The chain has learned how to introduce surface features cleanly: a written proposal that resolves design surface before implementation, a bridge that handles non-additive transitions, a mechanical lowering that produces existing IR shapes. The methodology is starting to pay back.

The next chapter is the basic-checking arc (T9, T10a, T10b1, T10b2a, T10b2b). It is the chain's first arc that splits twice mid-flight, both splits surfacing real preconditions the original framing did not have. The arc is also where invariant 7's strong-typing-as-endpoint commitment lands its first concrete tier of work. The neat rhythm of T7/T8 is the calm before the longest mid-flight reframing the chain has had so far.
