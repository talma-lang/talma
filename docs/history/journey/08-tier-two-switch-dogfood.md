# Chapter 8. Tier two, switch dogfood

T2 adds nothing to the language.

That sentence is the chapter's whole frame, and it deserves to land before any of the mechanics. T2's accepted language is exactly T1's accepted language. There is no new lexer rule, no new parser case, no new term in the elaborator's IR, no new branch in the emitter. A reader looking only at what T2's compiler *can compile* will not be able to tell T2 from T1.

What changes is what T2's compiler is *written like*. Specifically: every place T1's compiler dispatched on an integer tag with a chain of `if`-`icmp-eq` tests, T2 rewrites to use the `(switch ...)` form. The IR's `switch` core node already existed in T1; it had two real call sites; T2 walks the rest of the compiler and converts the rest of the if-chains over.

That is the entire tier.

## How this happened

T1 was frozen on the evening of 2026-05-15. The next thing on the implementer's desk was T2. The natural question was: what is the smallest coherent diff over T1?

The answer was not arrived at top-down. The DESIGN.md illustrative ladder (§13) had named "Switch dogfooding pass" as T2's slot, but that line was always provisional. What actually decided T2 was looking at T1's source after the freeze. The `switch` core node had been part of T1 since the elaborator stage (Chapter 7), motivated by the eventual need for T5's pattern matching to lower into something that did not generate quadratic code. T1 had used `switch` in two places (`lex-one-go` for token-byte dispatch, `parse-expr-go` for token-tag dispatch), enough to satisfy the dogfood criterion at T1, but the rest of the compiler was full of the same shape T1 had not yet rewritten:

```talma
(let tag (term-tag t)
  (if (icmp-eq tag (tag-tlitint))   (tuple fns data)
  (if (icmp-eq tag (tag-tvar))      (tuple fns data)
  (if (icmp-eq tag (tag-tlet))      (collect-refs-let t fns data)
  (if (icmp-eq tag (tag-tif))       (collect-refs-if t fns data)
  ...))))
```

Eleven `if` levels deep, each testing `icmp-eq` against a tag constant, each with the next branch nested in the false position. This is what tag dispatch looks like in a language that has neither `match` nor `case` and where `switch` exists in the IR but has not been adopted at the source level.

The natural move was: rewrite those sites. The result *would happen to be* a tier with no new language feature. That is the discovery, and it is worth keeping the discovery in the journey rather than retrofitting "we knew there would be a class of pure-adoption tiers from the start." The rule was *one feature per tier, smallest coherent diff*. The rule, applied honestly to T1's just-frozen state, named the diff. It happened to be a diff that adds nothing new. That fact is what taught the project that tiers come in different shapes.

## The shape that emerged: a dogfood tier

The phrase "dogfood tier," used in earlier chapters and codified in the methodology chapter, is a name applied after the fact to the shape T2 turned out to have. T1 had been an introducer tier (it introduced `switch` as a core IR node). T2 was a tier that introduced nothing and only consolidated adoption of a previous tier's introduction. Two distinct shapes, both legitimate, both small enough to read and review as a single increment.

The pattern, named:

- An **introducer tier** adds a feature and uses it in at least one site. The freeze criteria are fixed point plus dogfooding-of-the-new-feature.
- A **dogfood tier** introduces no new feature. It rewrites existing sites to use a feature that some earlier tier already introduced. The freeze criteria are still fixed point; the dogfooding criterion is what the tier *is*, not what it adds.

Both shapes self-host. Both freeze. Neither is special. The reason a dogfood tier earns the same status as an introducer tier is that the chain's purpose is the chain itself: each tier is a state worth preserving, regardless of whether it added a new construct or only spread an existing one. A compiler that has the feature but does not use it carries an awkwardness future readers (and future tiers) can stub their toes on. A dogfood tier removes that awkwardness, freezes the cleaner state, and makes the next tier inherit it.

This is one of the project's actual learnings, and it would have been retconned into invisibility if T2 had been pre-classified. The journey records the shape T2 turned out to have, not the shape T2 was destined for.

## The conversion, concretely

The dispatch sites converted in T2 (per the commit message of `555e39c`):

| Site | Dispatch | Width |
|---|---|---|
| `collect-refs` | Term tag | 10-way |
| `emit-value` | Term tag | 11-way |
| `emit-tail` | Term tag | 5-way (default = leaf) |
| `elab-expr` | Surface tag | 4-way (default = SList) |
| `parse-list-go` | Token tag | 3-way (default = expr) |
| `parse-byte-list-go` | Token tag | 4-way (default = bad-byte) |
| `cw-ty` | CoreType tag | 4-way (default = noreturn) |
| `emit-builtin-load` | load-kind | 2-way (default = i64/ptr) |
| `emit-builtin-store` | store-kind | two 2-way dispatches |

A representative before-and-after pair, from `elab-expr`:

```talma
; T1: nested if-icmp-eq chain.
(let tag (s-tag s)
  (if (icmp-eq tag (tag-sint))
      (t-litint (s-int-value s))
      (if (icmp-eq tag (tag-sident))
          (elab-var s sc)
          (if (icmp-eq tag (tag-sstring))
              (lex-die (s-line s) (s-col s) (addr-of err-string-pos))
              (if (icmp-eq tag (tag-sbytelist))
                  (lex-die (s-line s) (s-col s) (addr-of err-bytes-pos))
                  ; SList -- must classify by head
                  (elab-form s sc fns data cur-conv tail))))))
```

```talma
; T2: switch with default-as-SList.
(switch (s-tag s)
  ((0 (t-litint (s-int-value s)))                                   ; SInt
   (1 (elab-var s sc))                                              ; SIdent
   (2 (lex-die (s-line s) (s-col s) (addr-of err-string-pos)))      ; SString
   (3 (lex-die (s-line s) (s-col s) (addr-of err-bytes-pos))))      ; SByteList
  (elab-form s sc fns data cur-conv tail))                          ; SList
```

What changed line-for-line is small, but two things compound across the file. First, the indentation collapses: an 11-deep `if` chain that staircased rightward becomes a flat list of cases under one `switch`. Second, the *default* branch becomes named, separately and visibly, instead of being whichever branch happened to be at the bottom of the staircase. The eyeball cost of figuring out "what does this fall through to" drops from "find the innermost else and read it" to "look at the form after the case list."

This is the kind of qualitative gain that does not show up in any test and does not appear in the IR (Cranelift's `br_table` lowers from both shapes equivalently in this size range). It shows up only in the source, when a future implementer or reader needs to understand what a dispatch is doing.

## Out of scope, intended and actual

What T2 *intended* to leave out and what T2 *actually* left out are not the same thing. Both versions of the scope are in the repo, and they disagree.

The intended scope is in `talma_tier2/README.md`, which names two categories of dispatch as out-of-scope:

**String/keyword dispatch.** Sites like `elab-form-go`, `parse-coretype`, and `is-builtin` dispatch on a *string* (the head identifier of a list, the name of a type, the name of a builtin). They currently use `slice-equal` checks against static byte data. `switch` accepts an integer scrutinee, not a slice. Lowering these sites to `switch` would need a separate tier first that interns keyword strings as integers (a "keyword interning" tier, somewhere later on the ladder).

**Two-way if-chains.** The README scopes these out explicitly, naming the kind selectors in `emit-builtin-store` as the example: an `if` chooses between two cases, and `(switch k ((0 ...)) (...))` would be the same shape with extra syntax. The README's reasoning: the boilerplate cost of a `switch` form on a 2-way dispatch is larger than the gain.

The *actual* scope is in `talma_tier2/src/compiler.talma`, and it differs from the README on the second point. The string/keyword sites are indeed left as `slice-equal` chains (matching the README). But the source contains converted 2-way switches at `emit-builtin-load` and at two sites inside the `emit-builtin-store` family. Those are exactly the kind the README claimed it did not touch.

The journey reports this disagreement rather than picking the side that reads cleaner. Two honest reads are available, and neither is verified from outside the source-and-README pair:

- The README was written before the conversion sweep finished and was not updated when the implementer found that some 2-way conversions read well enough in context to land. The "boilerplate cost" argument was a soft preference, and on inspection three sites came out under it.
- The conversions were drift, not deliberate, and would have been caught by a stricter audit pass at freeze time.

Without further substrate it is not possible to tell which of these is the case from the artifacts alone. What is clear is that the table earlier in this chapter (which lists the converted sites) is the *source-truth* picture. The "intended scope" version above describes the README. A reader who only reads either one will get a partial story; the disagreement itself is the part worth knowing.

The general rule the README states ("convert a site if `switch` is unambiguously the better shape; if it is the same shape with extra syntax, leave it") is consistent with the wider dispatches getting converted. The 2-way borderline cases sit inside the ambiguity that rule named without resolving.

## The fixed-point check, again

T2 inherits T1's `frozen.clif` as the bootstrap input. The build path:

1. The assembler turns `talma_tier1/frozen.clif` into a T1 binary.
2. That T1 binary compiles `talma_tier2/src/compiler.talma` to T2's CLIF.
3. The assembler turns T2's CLIF into a T2 binary `A`.
4. `A` compiles `talma_tier2/src/compiler.talma` to a second CLIF, building binary `B`.
5. `cmp` reports zero between the two CLIFs.

When step 5 holds, T2 is at a fixed point. The chain has crossed its first proper joint: T2 was built from T1's source via T1's compiler, and now compiles itself.

One subtlety worth flagging because it is the kind of thing a learner could trip on. T2's own CLIF on T2's source is *not* expected to equal T1's `frozen.clif`. The two compilers compile *different* sources (T1's source vs T2's source), and the conversion-to-`switch` produces different CLIF output for the rewritten sites because `switch` lowers via Cranelift's `br_table` while the `if`-chain lowered via a series of `icmp_eq` and `brif`. These produce different value-id sequences, different block layouts, different bytes. That is fine; it is what the conversion was for. The freeze contract is the *fixed point* (T2 compiled by T1 equals T2 compiled by itself), not equality with T1's output. Future tiers will hit this same point repeatedly: tier-to-tier CLIF equality is not the test. Within-tier fixed point is.

## What did not break

It is worth pausing on the bugs T2 did *not* surface, because the absence is teaching too.

T1's bug-finding chapter (Chapter 7's stage E) named two byte-identicality bugs in the emitter. T2 did not surface anything comparable. Three reasons compound:

First, T2 did not change the emitter. The emitter's logic is the same as T1's; what changed is what the elaborator delivers to it. The elaborator's `Term` output for a `switch` source form was already correct in T1 (T1 compiled its own `(switch ...)` sites, and the existing logic round-tripped those through to CLIF). Converting more sites to use that same form exercises a code path that was already exercised.

Second, the conversion is mechanical. Every if-chain on an integer tag has a single canonical rewrite: cases come from the chain's branches; the default comes from the chain's innermost else. There is no design choice per site, only a translation. Mechanical translations have fewer places to go wrong than original implementations.

Third, the fixed-point check is catching the same class of bug it always catches. If T2's emit-from-`switch` had differed from T2's emit-from-the-original-if-chain (in some site that should have been semantically equivalent), the fixed point would have diverged: T1 compiles T2's source and sees the `switch` sites; T2 compiles its own source and also sees the `switch` sites; both compilers emit `switch`-shaped CLIF for those sites; the byte comparison is on `switch`-shaped CLIF in both cases. The check is not sensitive to the difference between an if-chain and a switch in the *source*. It is sensitive to the same compiler treating the same source two different ways.

The teaching point: the kind of bug a tier surfaces depends on what the tier does. Introducer tiers (T1) surface bugs in code paths that did not exist before. Dogfood tiers (T2) exercise existing code paths more thoroughly. Both kinds of testing matter; they are not the same kind.

## The freeze, and what does *not* delete this time

T2 freezes by the standard protocol: snapshot `frozen.clif`, tag `tier2-frozen`. Two things differ from T1's freeze.

There is no introducer-side dogfooding work to fold in, because T2 *is* the dogfooding work. The freeze gate has two parts (fixed point, smoke tests pass), and the third clause from later tiers ("dogfood site uses the new feature") is satisfied trivially because the entire tier is the dogfooding.

T1 does not delete. The deletion at T1 freeze was the bootstrap exception (DESIGN.md §4.3): T0 was in Dart and could not stay in the chain. T1-to-T2 is a normal additive transition. T1's source stays in tree as an earlier checked-in point on the chain. Anyone who wants to read T1 later does not need a git tag; the directory is still there, alongside `talma_tier2/`. Each later tier will accumulate the same way. The repo grows tier-by-tier, every previous tier preserved as a directory, with the freeze tags marking each transition's snapshot commit.

This is a small piece of the methodology that only becomes visible at the second tier. T1's deletion was a one-time artifact of the bootstrap. From T2 forward, no tier deletes; the chain is its own historical record.

---

The next chapter is the first introducer tier after the bootstrap dust settles. T3 adds positional destructuring let, the first surface-language feature that did not already exist in some form at T0. The pattern of "a tier introduces a feature, the next tier dogfoods it" starts there, and it is the rhythm the rest of the chain plays out in.
