# Chapter 5. What is self-hosting, and what does "tier" mean here?

This is the last chapter before any actual code lands. It explains how the project is structured: not the file layout (that comes when it matters), but the *methodology*, the rules the project follows from one increment to the next.

The reader who finishes this chapter has the rules of the game. The next chapter watches T0 play it.

## Self-hosting

A compiler is *self-hosting* when it is written in the language it compiles. The C compiler `gcc` is self-hosting: it is written in C, and a working `gcc` can compile its own source code. Rust's compiler `rustc` is self-hosting: it is written in Rust. Many serious languages are self-hosting, eventually.

The reason self-hosting matters is double. First, it is a hard correctness test: a compiler that cannot compile itself is failing on at least one program (its own source) and that program is the one its authors look at most. Second, it is a hard usability test: writing a compiler in a language exposes every weakness of the language for serious code. Missing features show up first when the people building the compiler want to use those features in the compiler itself.

Self-hosting always begins outside itself. No first compiler ever materialized in its own language; somewhere upstream, an existing compiler in some other language compiled the first version of any self-hosting compiler. This first compiler is called the **bootstrap**. Once the bootstrap has produced a working binary of the new compiler, the bootstrap can be retired (or kept around for cross-checks).

For Talma, the bootstrap is T0, written in Dart. T0's job is to compile T1's source. Once T1 can compile itself, T0 has done its job and is deleted (DESIGN.md §4.3). The Dart code never runs again.

## Why bootstrap-and-delete instead of bootstrap-and-keep

Other projects keep their bootstrap forever. The original `gcc` was written in B and bootstrapped from there; modern `gcc` releases include scripts to bootstrap from a smaller C compiler. Keeping the bootstrap path lets people build the compiler on platforms where a previous version is not yet available.

Talma deletes its bootstrap because the project's identity is the chain of *self-hosted* tiers. Once T1 is self-hosting, T0 is no longer load-bearing: every later tier T_N is built by T_(N-1), and T1 is built by itself. There is no platform-portability concern (the project is not trying to bootstrap on platforms where Talma does not yet exist), and there is no nostalgic concern about preserving early code (the early state is preserved by git tags, not by working build paths).

Deleting the bootstrap is a forcing function. As long as Dart is still in the build graph, there is a temptation to fix things in Dart that should be fixed in Talma. Once Dart is gone, that temptation is gone too.

## What a tier is

Every increment of work in Talma is a **tier**. T0, T1, T2, T3, T4, and onward. Each tier is a compiler. Each tier compiles a slightly different version of the language; the exact size of the difference is governed by the rules below.

The numbering convention: T_(N-1) compiles T_N. So T0 compiles T1. T1 compiles T2. T2 compiles T3. The previous tier is the one that *built* the current one. (The current tier may also compile itself, once it is self-hosting; that is the fixed-point check below.)

Each tier has rules from DESIGN.md §2 (the core invariants), reproduced briefly here so the reader has them in one place:

1. **A tier is a diff.** One feature, ideally. Each tier should be small enough to read and review as a single increment.
2. **A tier is written in the previous tier's source language.** T_N's compiler binary does not exist yet at the moment T_N is being authored.
3. **A tier self-hosts.** Once T_N exists as a binary, it can compile its own source.
4. **A tier dogfoods.** At least one site in T_N's compiler source is rewritten to use the new feature T_N adds. Adding a feature without using it is not a complete tier.
5. **No host runtime.** Output is self-contained machine code. No host-language helpers under the surface.
6. **TCO is Day-1 semantics.** Tail calls work from T1 forward; this is a commitment, not a future optimization.
7. **A tier is read-only after freeze.** Bug fixes go in the next tier or in a named point release of this one.

Some of these matter more in some tiers than others. The first four (diff, previous-language, self-host, dogfood) are the rhythm. The middle two (no runtime, TCO) are durable commitments inherited from T1. The last (read-only after freeze) is what makes the chain a chain rather than a moving target.

## The fixed-point check

Self-hosting does not just mean "the new compiler compiles its own source." It means something stronger: **the new compiler compiles its own source to the same binary that compiled it.**

The procedure (DESIGN.md §3, the self-hosting protocol):

1. Implement T_N by editing the source. The source is in T_(N-1)'s language.
2. Run T_(N-1)'s binary against T_N's source. The output is a T_N binary, call it A.
3. Run A against T_N's source. The output is another T_N binary, call it B.
4. **A and B must be byte-identical.**

If A and B differ, something is wrong. Either the compiler is non-deterministic (a bug), or the two compilers (the one used to build A, and A itself) actually compile T_N's source slightly differently (also a bug). The fixed-point check catches a class of regression that "all the tests pass" does not, because it asks the strongest possible question: does the compiler agree with itself, exactly?

Talma does the fixed-point check at the level of the CLIF text, not the final `.o` file. The reasoning is about *what each layer controls*, not folklore about object-file determinism. CLIF text is the artifact the Talma compiler emits; comparing CLIF tests Talma's output alone. Comparing object files would also fold in Cranelift's lowering and the assembler's emission, mixing two layers' determinism into one comparison. If that comparison ever failed, it would not be obvious which layer was at fault. Comparing CLIF keeps the test focused on the layer the tier is changing. So the comparison is `cmp file.A.clif file.B.clif`. When that says equal, the fixed point holds.

This is what DESIGN.md calls a tier's **freeze criterion**, alongside dogfooding. A tier is not done until the fixed point holds and the new feature has been used inside the compiler itself.

## Dogfooding

*Dogfood* the verb comes from the phrase "eating your own dog food," meaning a company should use its own products. In compiler-writing, dogfooding means: when you add a feature to the language, use it inside the compiler.

Talma's invariant 4 makes dogfooding a freeze criterion, not a polish step. T_N adds feature F. T_N's compiler source must contain at least one place where F is used to express something that was previously expressed without it. After dogfooding, the fixed-point check is run again; the dogfooded form must still self-host to the same binary.

This is more demanding than it sounds. A feature added but not used costs almost nothing: the compiler implements it, the test suite covers it, but no real code exercises it under load. A feature used inside the compiler is exercised by every later tier, by the fixed-point check, and by every reader of the source. Bugs surface fast.

Dogfooding also forces an ergonomics question early. If the user finds, after adding a feature, that the new form is not actually nicer to write than the old one, that is information. The feature might need refinement, or it might not have been worth a tier at all. Better to find this out at T_N than at T_N+10.

## Introducer tier vs dogfood tier

A pattern that has shown up early in Talma: some tiers introduce a feature and use it in one site (call this an **introducer tier**). Some tiers are *entirely* about converting old code to use a previously-introduced feature (call this a **dogfood tier**, sometimes also "conversion pass" or "cleanup tier"). T2 was a dogfood tier for `switch`: T1 already had `switch` in its IR, and T2's whole job was to convert T1's tag-dispatch chains to use it. T4 is similar: a dogfood tier for the destructuring let introduced in T3.

The pattern is legitimate. A dogfood tier is still under the diff-size budget, still self-hosts, still freezes. It adds no *new* feature. What it adds instead is *adoption*: the compiler now uses the previously-added feature consistently, and the next tier inherits a cleaner baseline. Without dogfood tiers, the compiler accumulates layers of "we have this feature but the code does not yet use it," which defeats the point of dogfooding in the first place.

## Freeze

When a tier's freeze criteria hold (fixed point, dogfooding, the diff is what it is), the tier is **frozen**. Mechanically, this means the source is tagged in git as `tierN-frozen` and treated as read-only. Bug fixes after that point go into a subsequent tier or a named point release; the frozen tier itself does not move.

The freeze policy serves the journey. The point of the chain is that each tier's state is preserved as a self-contained artifact, so the project at T17 can show what the project looked like at T1, T2, T3 in their actual forms, not in a smoothed-over reconstruction. Branches drift; tags do not. Talma uses immutable tags (DESIGN.md §15 leaves the layout open for re-evaluation, but the `tierN-frozen` tagging convention is locked in as of `tier1-frozen` on 2026-05-15).

A small but important point: the tag goes on the commit where the freeze artifacts are present, not on a "looks ready" milestone. For T1, that meant tagging the commit that contained `talma_tier1/frozen.clif` and still had T0 in the tree. The next commit deleted T0. The tag preserves the moment the freeze gate genuinely held.

## What this gives the reader

By the end of the chapter, the reader knows:

- A compiler is self-hosting when it is written in the language it compiles.
- Talma's bootstrap (T0, in Dart) exists only to produce T1; it is deleted at T1 freeze.
- A tier is a small diff over the previous tier, written in the previous tier's source.
- The fixed-point check (A and B must be byte-identical) is the strongest correctness test the chain has.
- Dogfooding is part of every freeze: a feature added is a feature used.
- Frozen tiers are read-only and preserved as immutable git tags.

These are the rules the rest of the journey plays by. The reader who has them in hand can watch T0 happen in the next chapter and know what the work is for: not "build a compiler in Dart" but "build the smallest Dart compiler that lets T1 stand up by itself."
