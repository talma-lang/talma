# Chapter 9. Tier three, positional destructuring let

T3 is the first tier after the bootstrap dust settled that adds something to the language.

T0 was the bootstrap. T1 brought Talma into existence. T2 dogfooded a feature that already existed in T1's IR. None of those tiers added a surface construct that did not already exist in some form at T0. T3 does. After T3, Talma's surface has one form it did not have before:

```talma
(let (a b c) <expr-yielding-3-tuple> <body>)
```

A `let` whose binder is a list of identifiers, instead of a single identifier. The expression is evaluated; its result is a tuple; each named slot binds to one positional element; the body runs in the extended scope.

The construct is small. Picking it as the next tier's feature was not.

## Why this, not something else

The honest version of where T3 came from is worth saying first, because the temptation to retrofit a clean architectural narrative is strongest at exactly this point.

T2's dogfood pass converted seven if-chain dispatch sites to `switch`. While doing those rewrites, a different shape of verbosity in the same file came into focus. T1's emitter threads its `CodeWriter` as a value (Chapter 7), so any operation that needs a fresh value-id has to unpack a tuple-of-state-and-result every time:

```talma
(let p (cw-fresh-v cw)
  (let cw0 (get-field p 0)
    (let r (get-field p 1)
      ... body using cw0 and r)))
```

Three lines of bookkeeping per multi-return call. Approximately 80 occurrences across the emitter. The repetition was visible at T1; T2's `switch` rewrites brought it to the front of attention because removing one kind of verbosity made another kind of verbosity stand out. By the time T2 was frozen, the implementer had a clear sense that the next coherent diff was *something* about the cw-and-result unpacking pattern.

"Destructuring `let`" was one answer among several to that verbosity. A different answer would have been a macro-like sugar specific to `cw-fresh-v` (something like `(with-fresh-v cw0 r cw ...)`). Another would have been to introduce mutation, so the `CodeWriter` could be threaded implicitly. Another would have been to add a small monad and make threading invisible. Each of those would have been a defensible tier; each would have led the chain in a different direction.

The reason positional destructuring won was structural, not aesthetic. Pattern matching is already on the ladder (T5, per DESIGN.md §13). When T5 lands, `(let (a b c) v body)` will become a special case of `(match v ((tuple a b c) body))` over a one-arm match. Introducing positional destructuring at T3 means the surface form already exists when T5 generalizes it, rather than being introduced and then immediately rephrased. Destructuring preserved the option of pattern matching as a later generalization; the alternatives (the macro, the mutation, the monad) would have foreclosed that option or competed with it.

That reasoning is real, and it is also the kind of reasoning that is much easier to write up after the fact than it was to produce in the moment. The decision was not made by lining up four candidates on a whiteboard and weighing them. It was made by looking at the same code three times across a couple of conversations and noticing which way the pattern wanted to move. The structural argument is what the journey can teach; the texture of the deciding is harder to teach, but it should not be erased.

## What T3 does, exactly

T3's surface diff is one new shape:

```
(let <binder> <value> <body>)
```

where `<binder>` was previously required to be an identifier and is now allowed to be either an identifier (the existing path) or a list of identifiers (the new path).

```talma
; Old shape, unchanged:
(let x (some-call) (use x))

; New shape:
(let (a b c) (some-call-returning-3-tuple) (use a b c))
```

The new shape is *equivalent* to a chain of single-binding `let`s with positional access via `get-field`:

```talma
; (let (a b c) v body) means:
(let __t v
  (let a (get-field __t 0)
    (let b (get-field __t 1)
      (let c (get-field __t 2) body))))
```

where `__t` is a fresh temporary name that does not collide with any user-visible identifier or with any other destructuring let in the same file.

That's it. No new core IR node, no new emit case, no change to the lexer or the parser. The lexer accepts the form because S-expressions already permit lists in any position. The parser accepts the form because `let`'s second item was already an `SExpr` (any node), not specifically an `SIdent`. The change is entirely in *what the elaborator does* when the second item happens to be an `SList`.

## Where the desugaring lives

There are four places this desugaring could have lived. The choice is not obvious, and naming the alternatives is the chapter's most pedagogically valuable section.

**At the lexer.** Reject. Lexers operate on bytes and produce tokens; they have no notion of "this token is an identifier playing the role of a binder." Pushing the desugaring this far down would mean inventing tokens for "destructuring binder list" and breaking the lexer's contract that tokens are surface-direct.

**At the parser.** Tempting, because the parser already has the SList-vs-SIdent distinction in hand. Rejected because doing the desugaring at parse time would mean the parser walks the binder list, validates that each entry is an identifier, gensyms a temporary name, and produces a Surface tree shaped as if the user had written the expanded form by hand. Three problems: validation requires the parser to understand the *role* of each list item (binder, not arbitrary expression), which tangles syntactic and semantic concerns; gensym at parse time would mint a name visible in the Surface tree, which obscures where the name came from for any later pass that wants to understand or report on it; and the rejection of unsupported binder shapes (nested SList for recursive destructuring, an SInt where an SIdent was expected) would have to throw a parser error from a position that does not have access to the elaborator's error-reporting machinery.

**At the elaborator.** Where it actually went. The elaborator is the first stage that reasons about a tree's *meaning*, and "this list-of-idents in binder position is a destructuring shape" is a meaning-level fact about the tree. The elaborator has the validation machinery (it already produces errors with line/column); it has the scope-extension machinery (each new binder shadows in scope); and it has the construction machinery (it already builds `TLet` chains for nested let bodies). The change lives entirely in `elab-let` plus three small helpers (`gensym-name`, `elab-destructure-let`, `destruct-scope-extend`, `build-destruct-binds`). Small enough to read in one sitting.

**At the term level (introduce a `TLetTuple` node).** Tempting if you think of the IR as the right place to encode every distinct construct. Rejected for the opposite reason as the parser: pushing the new shape into the IR means every consumer of the IR (the emitter, future passes, anything that walks `Term`) has to handle the new node. That is a wider blast radius than the new feature deserves. T3 is purely a surface-language feature; the IR was already adequate, because a chain of `TLet` plus `TGetField` is exactly the right semantic decomposition. Adding `TLetTuple` would solve nothing the existing nodes did not solve, and would add a new emit case to maintain in T3 and beyond.

The principle, which will recur: **localize the change to the layer that actually needs it.** A surface-only feature should land at the surface boundary (in this project, the elaborator, where Surface becomes Term). A feature that changes runtime semantics (RC replacing leak, arena replacing libc) lands deeper. A feature that changes what the lexer can recognize lands at the lexer. The discipline of "where does this need to be?" rather than "where could this go?" is what keeps tier diffs small.

## The position-derived gensym

`__t-L-C` is the temporary name minted for each destructuring let, where L is the line and C is the column of the source `let` form. Why this scheme.

A naive gensym would use a global counter: `__t0`, `__t1`, `__t2`, and so on. That works but breaks the byte-identicality property the project leans on. If the elaborator's gensym counter advances at all in response to source order, then any change to source order (inserting one destructuring let earlier in the file) renumbers every subsequent gensym and changes every emitter output that mentions one. The fixed-point check would still hold (the compiler agrees with itself), but tier-to-tier diffs would be obscured by counter renumbering.

A position-derived name avoids this. `__t-1734-12` is the destructuring let at line 1734, column 12. It is stable across reorderings of unrelated code (the line/column of *this* `let` does not change because some other `let` was added) and it is collision-free between distinct destructuring lets by construction: no two `let` forms can share a source position.

What about collisions with user identifiers? T1's lexer accepts identifiers that begin with underscore (`is-ident-start` matches `[a-zA-Z_]`), so `__t-...` is *not* a name only the compiler can produce. A user could in principle write `__t-1734-12` as their own variable name. The safety story is therefore not "the lexer forbids these names." It is "the compiler's source happens not to use any `__t-...` identifier," a property verifiable by `grep` rather than enforced by the language. If a user did write a colliding `__t-...` in source, normal lexical-scoping would make it shadow correctly inside its own scope, the same as any other inner `let` shadowing an outer one. The collision is not a soundness issue; it is a hygiene convention that the compiler's source maintains by leaving these names alone.

This is one of the small design choices that does not show up in any feature list and is invisible to a reader who is only watching the language grow. It matters because the project's whole correctness story depends on byte-identical fixed points, and any source of nondeterminism in the compiler (counters, hash-table iteration order, system-clock-derived names) is a threat to that story. Positional gensyms are deterministic *and* stable to local edits, which is exactly the property the chain wants.

## Validation and what is rejected

Three invalid shapes return errors at elaboration:

- An empty binder list, `(let () v body)`. There is no useful meaning to assign and the user almost certainly typed it by mistake. Error: `destructuring let requires at least one binder`.
- A non-identifier in the binder list, like `(let (a 5 c) v body)` or `(let ((a b) c) v body)`. Error: `let binder must be an identifier or a list of identifiers`. The first case is a typing slip; the second is recursive destructuring, which is a future tier.
- The legitimate edge case `(let (x) v body)` is *legal*: a one-element binder list is a one-tuple destructure, equivalent to `(let x (get-field v 0) body)`. There is no special handling; the general rule produces the right code for N=1.

Recursive destructuring (`(let ((a b) c) v body)`) is named explicitly as out-of-scope. The reason is the same one that kept T0 from growing features for T1's ergonomics: a tier should add *one* coherent feature, not "the feature plus its closure under composition." Recursive destructuring is a real piece of work that requires walking the nested SList tree and gensyming temporaries at every level; it deserves its own tier (and its own dogfood pass) when it arrives.

## The dogfood, deliberately one site

T3 dogfoods exactly one site. The site is `cwi-iconst`, the helper that emits `iconst.i64 <N>` for a literal integer. T2's version of the function looked like this:

```talma
(defn cwi-iconst ((cw i64) (n i64)) i64
  (let p (cw-fresh-v cw)
    (let cw0 (get-field p 0)
    (let r   (get-field p 1)
      ; ... body using cw0 and r
      (tuple cw6 r)))))
```

T3's version, with destructuring:

```talma
(defn cwi-iconst ((cw i64) (n i64)) i64
  (let (cw0 r) (cw-fresh-v cw)
    ; ... body using cw0 and r
    (tuple cw6 r)))
```

Two lines shorter; the intermediate `p` binding disappears. That's the entire dogfood at T3.

Choosing one site rather than all eighty was deliberate. The design rule is the tier-per-feature contract from DESIGN.md §2: *introduce a feature*, *prove it works at one site*, and *defer the bulk rewrite to a separate tier*. Combining "introduce destructuring let" with "rewrite all eighty cw-fresh-v sites in the emitter" would have been a different tier with a different shape: a wider diff, more places for a byte-identicality bug to hide, and the dogfood signal mixed up with the introduction signal. If the introducer tier broke fixed point, the cause would be ambiguous between "the desugaring is wrong" and "one of the eighty rewrites was wrong."

This pattern (introduce at one site, defer the bulk rewrite to a follow-up dogfood tier) is itself a project learning. It is not in DESIGN.md as a named methodology. It came into focus during T3 because the bulk rewrite was visible and tempting, and the implementer (and auditor) had to actively decide not to do it in the same tier. The rule "one feature per tier" was the principle; "and only one site of dogfooding when the bulk rewrite would be a tier of its own work" is the corollary that emerged from applying it. T4 will be that bulk rewrite, and the next chapter watches it happen.

## The introducer-then-dogfood rhythm

Chapter 8 named this rhythm forward-looking, in the sense that T2 had been the dogfood half of an earlier-tier introduction (T1 introduced `switch`, T2 swept). T3 is where the *introducer* half of the rhythm lands and gets confirmed: T3 adds the feature and proves it works; T4 will sweep. Each tier independently meets the freeze gate (fixed point plus dogfooding). Together they form a recurring rhythm.

The rhythm is not mandatory. A tier whose feature has only one or two natural use sites does not need a follow-up dogfood tier; the feature can be introduced and used in the same tier without exceeding what is small enough to read in one sitting. The rhythm appears specifically when a feature has *bulk-rewrite consequences*: when the new construct is going to displace an existing pattern that occurs in dozens of places. Destructuring is the first such feature where the introducer and the sweep are clearly different tiers; pattern matching at T5 will be another (every `switch` in the compiler will become a `match`); the move from leak to RC at T11 will be another (every allocation site will need to participate).

The journey records the rhythm now so later chapters can refer back to it. Each appearance of "introduce, prove, defer the sweep" gets a little easier to teach because the pattern has been named.

## The fixed-point check

T3's freeze gate has the standard shape, with one wrinkle worth flagging.

The wrinkle is which binary compiles which source. T2 cannot compile T3's dogfooded source: the `(let (cw0 r) (cw-fresh-v cw) ...)` form in `cwi-iconst` would be rejected by T2's elaborator, which only accepts an SIdent in binder position. So the bootstrap path is:

1. T2.A compiles a *pre-dogfood* version of T3's source (everything except the destructuring rewrite of `cwi-iconst`) to T3.A binary.
2. T3.A compiles the *full dogfooded* T3 source to T3's CLIF.
3. T3.B is built from that CLIF.
4. T3.B compiles the same source again; the two CLIFs are byte-identical.

Step 1 is what makes T3's bootstrap work without circularity. The dogfood site can use the new feature only because T3.A (built from a version that did not yet use the feature) can compile the dogfooded version. From T3.A onward, the feature exists in the binary, and the binary can compile sources that use it.

This is a one-time wrinkle at the introducer tier. It does not recur at the dogfood tier (T4), because T3 is already built and accepts the feature; T4 just rewrites more sites that already-accepted-feature can handle. It is a wrinkle that will recur at every introducer tier from now on, though, whenever the introducer tier's source dogfoods the new feature in itself.

When step 4 holds, T3 freezes: snapshot `frozen.clif`, tag `tier3-frozen`. T2 stays in tree alongside T3, the same way T1 stayed alongside T2. The chain accumulates.

## What T3 did not surface

T3 did not surface byte-identicality bugs the way T1's stage E did, and did not surface logic bugs the way T0 did against real source. The reasons compound, and they are the same reasons T2 stayed quiet:

- The desugaring is mechanical: every destructuring let has exactly one canonical expansion into `TLet` chains. There is no design choice per occurrence.
- The IR did not change. The emitter's behavior on `TLet` and `TGetField` was already correct in T2; the new code path produces those nodes in a particular shape that the existing emitter handles.
- The fixed-point check is sensitive to compiler-disagreement-with-itself, not to the difference between a destructuring let and its expansion. Both T3.A and T3.B handle the destructuring let by producing the same `TLet` chain, and the emitter produces the same CLIF for that chain in both compilers.

The introducer-tier teaching: a small, localized, surface-level desugaring is a quiet diff if the IR was right to begin with. The IR being right (in this case, having `TLet` and `TGetField` already in the core calculus) is what made T3 small. A different design that needed a `TLetTuple` node would have been a bigger tier with more places to break. The seven-node core calculus from DESIGN.md §6 is paying its dividends here.

---

The next chapter is T4, the dogfood tier that completes T3's work. Eighty-odd sites get the destructuring rewrite. The tier has the same shape as T2 (mechanical conversion of an existing pattern to a recently-introduced one) and the same freeze criteria (fixed point, smoke tests). The rhythm continues.
