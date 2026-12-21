# Chapter 7. Tier one, self-hosting

T1 is the moment Talma starts being written in Talma.

T0 was a Dart program that knew how to translate the Talma surface into CLIF. T1 is a Talma program that does the same job. Same surface, same target, same output. The thing that changes is the language the *compiler itself* is written in.

This is the moment the chain begins. Every later tier (T2, T3, T4, and onward) is a Talma program built by the previous tier's binary. T1 is the first link.

## What T1 has to be

The constraints on T1 are tighter than the constraints on T0, in three different directions at once.

**Same surface as T0.** T1 cannot extend the language. The whole point of the bootstrap contract is that T0 accepted T1's surface; if T1 needed something T0 did not provide, T0 would have to grow to compile it. T1 stays exactly at the surface DESIGN.md §7 specifies. Anything tempting (pattern matching, named tuple fields, closures, type checking, prettier errors) gets deferred to a later tier.

**Same output as T0.** T1 does not just have to produce *correct* CLIF; it has to produce the *same* CLIF that T0 produces, byte for byte, on the same input. This is what makes T0 useful as an oracle during T1's development: any divergence is a T1 bug. Once T1 is finished and frozen, T0 is no longer needed for cross-check; the fixed-point check (T1 against itself) takes over.

**Written in T0's surface, the very surface T1 is implementing.** T1's source is a Talma program. The language T1 accepts is the language T1 is written in. This is the textbook self-hosting condition. It also means writing T1 means writing 349 functions of S-expression code with no closures, no pattern matching, no mutation, every value an `i64`. The discipline shows in every line.

## One file, in sections

T1 lives in one file: `talma_tier1/src/compiler.talma`. The whole compiler, ordered top-to-bottom in eleven sections (libc imports, static data, tag constants, byte/integer/buffer helpers, string helpers, list helpers, lexer, parser, elaborator, emitter, `main`).

The single-file decision is forced by the bootstrap interface. T0 takes one input file and produces one output file (Chapter 6). Multi-file T1 would either need an out-of-band linker step (one `.o` per `.talma`, then `ld`) or an extension to T0's surface for declaring Talma-internal externs that use the tail-call calling convention. Both expand T0 to make T1 ergonomic, which violates the rule that T0's scope is derived from what T1 needs to express its own compiler. The answer was to forgo internal modularity in favor of a single file.

The price paid is real but bounded: a single source file the size of T1 is harder to navigate than the same code split into modules. The price is paid by adding section markers and a section index at the top of the file. The reader (or implementer) navigates by section, not by file.

## Stages, with T0 as oracle

T1 was not written all at once. It was grown in six stages, each with a runnable `main` exercising only what had been written. Each stage produced output cross-checked against T0:

| Stage | Adds | Cross-check |
|---|---|---|
| A | Scaffold and architecture README | none |
| B | Lexer plus helpers | T0's tokens, byte-identical |
| C | Parser | T0's surface dump, byte-identical |
| D | Elaborator | T0's term dump, byte-identical |
| E | Emitter | T0's CLIF, byte-identical |
| F | Fixed-point and freeze | T1.A's CLIF == T1.B's CLIF |

The pattern is worth naming because it recurs. When you have a known-good reference that produces a known-good output, you can use it as an *oracle*: build the new system, run both on the same input, and require the outputs to match exactly. The new system is correct (in the sense that matters) when the oracle and the new system agree. T0 played the role of oracle through stages B, C, D, and E. Each stage had its own dump format (tokens for B, surface for C, terms for D, CLIF for E), and T0 grew small dump shims (`bin/lex_dump.dart`, `bin/parse_dump.dart`, `bin/elab_dump.dart`) so its intermediate output could be diffed against T1's.

The stage-E oracle (CLIF) is the only one that has to match exactly for a real reason: CLIF is what the assembler consumes. Token dumps and surface dumps and term dumps are not part of the build pipeline; they exist purely as cross-check artifacts. But it is much easier to find a divergence at the token stage than at the CLIF stage, because tokens are simpler than CLIF. So each stage's cross-check exists to catch its bugs *at that stage*, before they compound.

This is one of the pedagogical wins of incremental self-hosting. A reader who tries to write a self-hosted compiler all-at-once and only check the CLIF will find that, when CLIF differs, the bug could be anywhere in lex, parse, elab, or emit. Staged cross-check pins each layer down before the next one is written.

## The fixed-point check, in practice

After stage E, T0 and T1 produce byte-identical CLIF on factorial, hello-world, and (the important one) `compiler.talma` itself. So far this is still oracle-based: T0 is one of the two compilers being compared.

Stage F drops T0. The check is now:

1. Build T1 binary `A` by running T0 against `compiler.talma`. (This is the last time T0 runs.)
2. Build T1 binary `B` by running `A` against `compiler.talma`.
3. Compare `A`'s CLIF output and `B`'s CLIF output on the same input (`compiler.talma`).

If they match, T1 has reached a fixed point: T1 compiled by T0 produces the same compiler as T1 compiled by itself. The compiler converges.

The mechanics are in the README's build-and-test section. The check is `cmp` between two CLIF files. When `cmp` reports no difference, the freeze gate holds.

## Two byte-identicality bugs in the emitter

Stage E (emitter) was the longest stage and the most fragile. The reason is that "byte-identical to T0" is a much stricter requirement than "produces a working binary." A T1 emitter could produce CLIF that the assembler accepts, that links, that runs correctly, and *still* differ from T0's output by a single character. Either both compilers agree, or there is a bug.

Two such bugs surfaced during stage E. Both were caught by the byte-identicality check; neither would have been caught by "the produced binary runs correctly."

**Bug 1: block-id 0.** Cranelift's CLIF format names the entry block `block0` and subsequent blocks `block1`, `block2`, and so on. T0 allocates the entry block via the same `freshBlock()` counter that allocates inner blocks, so by the time the first inner block is allocated, the counter is already at 1. T1's first cut printed `block0:` for the entry block as a literal string, without consuming a fresh block-id. The counter started at 0 instead of 1, which meant every inner block in every function had a number one lower than T0's. Functionally identical. Byte-different.

The fix: T1 calls `cw-fresh-b` before printing `block0:`, mirroring T0's order of operations. The counter is now aligned. Inner blocks number `block1`, `block2`, ..., as T0 produces them.

**Bug 2: parameter value-id order with narrow types.** T0's emitter does two things to set up a function's parameters. First, it allocates SSA value-ids `v0`, `v1`, ..., `v(N-1)` for the raw block parameters (one per declared parameter, in order). Second, it walks the parameters again and, for any whose declared type is narrower than `i64` (so `i32` or `i8`), it allocates a *widened* value-id and emits a `sextend.i64` from the narrow id to the widened one. The widened id is what the body uses.

The order matters. T0's walk produces all the raw vids first, then all the widened vids. T1's first cut interleaved the two passes: for each parameter, it allocated the raw vid, and (if narrow) allocated the widened vid right after, before moving to the next parameter. Take a function with four parameters where the first is `i32` and the rest are `i64`. T0 produces `v0, v1, v2, v3, v4` (raw, raw, raw, raw, then `v4 = sextend.i64 v0`). T1's first cut produced `v0, v1, v2, v3` (raw, then `v1 = sextend.i64 v0`, then `v2, v3` as the next two raws). Functionally identical: the body's reference to the narrow parameter resolved to a widened i64 in both cases. Byte-different: the value-ids in the printed CLIF were not the same.

The fix: split T1's parameter setup into two passes (`alloc-raw-vids-go` and `bind-param-vids-go`), matching T0's two-walk shape exactly. Now the vid sequence agrees on every defn.

Both bugs are textbook teaching cases for what byte-identicality buys. Each was a real ordering difference in the compiler's logic; each produced a perfectly working program at runtime; each was invisible to the smoke tests. The fixed-point check is the only thing that demands "T1's logic must follow the same path as T0's, exactly." That demand is what surfaces these bugs.

## The emitter without mutation

T0's CodeWriter (Chapter 6) was a mutable Dart object. The emitter walked the term tree and called methods on the writer; the writer's internal state (counters, buffer) accumulated as the walk progressed. That pattern needs mutation: `cw.freshValue()` modifies a counter; `cw.write(...)` appends to a buffer.

T1 has no mutation. Talma at T1 has `let` (which creates a binding for the body of an expression) but no `set!` or any other primitive that changes a previously-bound value. So the CodeWriter pattern cannot be a mutable object.

T1's solution: thread the writer through the recursion as a value. The writer is a 4-tuple `(next-value-id, next-block-id, current-conv, output-buffer)`. Every emit step takes a writer and returns either a pair `(writer', value-id)` for value-position emission or just `writer'` for tail-position emission. The "fresh" operations now read out the current counter, return it, and bundle a new writer with the counter incremented. The "write" operation appends to the buffer and returns a new writer with the appended buffer.

This is a value-level expression of the same pattern. The teaching point: the *shape* of the algorithm is the same. A tree walk produces a linear stream of output; the bookkeeping (counters, buffer) lives somewhere; the recursion stays clean. T0 and T1 differ in *where* that bookkeeping lives (mutable object vs. threaded value), but the overall structure is the same.

This is also one of the moments T1's surface bites. Threading a 4-tuple through 349 functions is more verbose than calling methods on a mutable object. T1's source is harder to read in places where the threading dominates. That cost is bounded (the emitter is one section out of eleven), and it pays for itself: the discipline of immutability removes a class of bugs (a counter incremented twice, a buffer mutated from two places) that a mutable design would let through.

## Dogfooding at T1

Chapter 5 introduced dogfooding as a freeze criterion: when a tier adds a feature, the tier's compiler source must use that feature. So what does T1 dogfood?

T1 is a special case. The "feature" T1 adds is *the language itself*. T0 was the bootstrap; T1 is the first tier where Talma exists at all. There is no narrower feature to dogfood, because every line of T1's source already exercises Talma. The dogfood criterion is satisfied trivially by writing the compiler in the language.

Later tiers will be more pointed. T2 will add a feature and rewrite specific T1 sites to use it (Chapter 8). T3 and beyond follow the same pattern. But T1 has nothing earlier to dogfood against. The freeze criterion that bites at T1 is not dogfooding; it is the fixed-point check.

This is worth naming because it is one of the places where the methodology is shaped by where it sits in the chain. T1's freeze is special. T2 onward, dogfooding is non-trivial and load-bearing.

## The freeze, the snapshot, the deletion

When the fixed point holds, T1 is frozen. The mechanics are three commits:

**`542ff31` T1 freeze snapshot: talma_tier1/frozen.clif.** The CLIF that T1 produces from its own source, committed to the tree as a stable artifact. From here on, this file is the reproducible starting point for building T1: anyone can take `frozen.clif`, run the assembler against it, link, and have a working T1 binary without needing T0. The file is also what the next freeze gate verifies against (`cmp T1.A frozen.clif`); if a future change to `compiler.talma` produces a different CLIF, that is information.

**`tier1-frozen` git tag (on the freeze commit).** The tag is placed on the commit where T0 still exists in tree, not on the deletion commit. This preserves the historical state in which the cross-check between T0 and T1 was a real comparison. Anyone who wants to read T0 later can `git show tier1-frozen:talma_tier0/lib/lex.dart` and get the file as it was.

**`1596fc2` Delete T0; T1 stands alone.** The next commit removes the entire `talma_tier0/` directory, plus the dump shims (`bin/lex_dump.dart`, `bin/parse_dump.dart`, `bin/elab_dump.dart`) that T0 had grown for cross-checking. From this commit forward, the project is Talma all the way down. Dart never runs again.

Three commits, three meanings. The snapshot makes T1's output reproducible without T0. The tag preserves T0 as an artifact. The deletion forces the chain to stand on its own. None of them is mechanically necessary; the fixed-point check is what makes T1 self-hosting. They exist to make the chain *legible* later, when future readers want to understand what was true at the moment T1 was frozen.

## What changes from here on

After T1, the project's shape is different in ways worth naming:

- **Every tier is a diff against the previous one.** T2's source is T1's source plus the smallest coherent addition. T3's source is T2's plus another. The chain is the project.
- **Cross-checks are now within the chain.** Where T1 used T0 as oracle, T2 will use T1; T3 will use T2; and so on. The fixed-point check at each tier still holds (T_N compiled by itself produces the same CLIF as T_N compiled by T_(N-1)).
- **Dogfooding becomes load-bearing.** Each tier from T2 onward has a specific feature it adds, and a specific site (or sites) in the compiler that gets rewritten to use it. The freeze criterion now has two parts: fixed point, plus dogfood.
- **Tier diffs stay small.** The discipline of "small enough to read and review as a single increment" applies, and each tier is a single commit (or a small handful) of Talma, not a re-implementation.

The next chapter watches T2 happen: a tier whose entire purpose is dogfooding a feature T1 already had. The pattern that section introduces (a "dogfood tier" that adds no new feature, only adoption) is what gives the chain its accretive property going forward.

---

The point of this chapter is the moment the bootstrap is no longer load-bearing. T1 self-hosts. T0 deletes. From here, Talma is built by Talma.
