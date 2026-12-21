# Chapter 4. Why these languages?

Three different languages show up in Talma's plumbing. Dart for T0, the disposable bootstrap. Rust for the assembler, the small permanent tool that turns CLIF text into object files. Talma itself for everything from T1 onward. Each choice has a reason. Some of those reasons are principled. Some are pragmatic, in the literal sense of "this is what the user had on hand and using it kept the project moving."

This chapter is honest about which is which, because telling the two apart is one of the things this journey is supposed to teach.

## Dart for T0

The bootstrap compiler had to be written in some language. The constraints were real but loose:

- It had to be a language the user could write quickly and read clearly.
- It had to have a way to call into a code generator (or at least emit text that a code generator could consume).
- It would be deleted at T1 freeze, so any compounding cost of the choice was bounded.

Several languages would have satisfied these constraints. Haskell with the Parsec parser combinator library. OCaml with Menhir or hand-rolled recursive descent. Rust with `nom` or `pest`. Scala with FastParse or its built-in parser combinators. Python, even, for a quick first cut. None of these is a wrong answer.

The honest reason Talma's T0 is in Dart is that the user had already built **rumil-dart**, a Dart parser-combinator library with stack-safe trampolining and Warth-style left recursion handling. Reaching for rumil avoided two costs at once: writing a parser primitive layer from scratch, and bringing in the JVM that the closest Scala equivalents would have required. Dart is a small, fast-starting language with a clean syntax for sealed classes (which the AST uses), pattern matching, and immutable records. Its tooling is responsive. The user is fluent in it. The path of least resistance pointed to Dart, and the project followed.

Calling this principled would be overstating it. The principled framing would be "we picked the language with the best parser-combinator story for our problem domain." The honest framing is "the parser-combinator library happened to be in Dart because of prior work, and the prior work made Dart the cheap choice." Both are true. The honest framing is the more useful one.

A note on rumil. It is named here because it is the actual reason Dart was chosen, and pretending otherwise would erase a real fact about how the project came together. It does not become a character in this story. The reader does not need to understand rumil to follow Talma; Dart itself carries the bootstrap, and rumil is a library T0 uses inside its parser, the way a C program uses `libc`.

The choice is bounded. T0 is the only place Dart appears in Talma. The DESIGN.md is explicit (§4.3) that T0 is deleted at T1 freeze and Dart never runs again. So even if Dart turned out to be the wrong choice in some respect, the cost would not compound past T1. This is a legitimate way to make engineering decisions: pick the cheap option for things that will not survive, and reserve the careful deliberation for things that will.

What other reasonable choices the reader might have asked about:

- **Haskell with Parsec or Megaparsec.** Haskell has a strong tradition of compiler writing and parser combinators are native. Would have worked. Would have brought in GHC, a runtime the user did not need for T0, and was further from the user's daily working language.
- **OCaml with Menhir.** OCaml's whole toolchain is shaped for compiler writing; many real compilers (including parts of Rust's, historically) live there. Would have worked. Higher familiarity cost for the user; more friction in tooling on this machine.
- **Rust with `nom` or `pest`.** Same Rust used for the assembler, so no extra language. Plausible. Rejected because Rust at the bootstrap stage felt like over-engineering for a tool with a deletion date, and the parser-combinator ergonomics in Rust are notably more verbose than in Dart.
- **Scala.** The user's deepest fluency, and Scala 3 has excellent ADT and pattern-match support. Rejected because Scala on the JVM brings the JVM with it, and "no JVM in the toolchain" was a soft preference. Scala Native would have removed that, but Scala Native is its own ecosystem with its own friction.

None of those alternatives is wrong. The actual choice came down to path dependence: Dart was the cheap option *because* of work already done. That is a legitimate input to engineering decisions and it deserves to be named as such.

## Rust for the assembler

The assembler (DESIGN.md §9) is the small permanent tool that takes the CLIF text emitted by the Talma compiler and produces a `.o` file. It is small enough to read end to end in a single sitting. It links Cranelift (`cranelift-codegen`, `cranelift-reader`, `cranelift-object`, `cranelift-native`) and is the only place Cranelift is linked in the whole project.

Rust here is the principled choice. Cranelift is a Rust library. Its API is designed for Rust callers. Using Cranelift from any other language would mean either (a) wrapping it in C bindings and writing the assembler in something else, or (b) treating Cranelift as a black-box subprocess. Neither is sensible when a small Rust program will do.

The constraint is straightforward: the assembler reads text, calls Cranelift's parser, calls Cranelift's object writer, writes bytes. There is no compiler logic in it. It is a translation step at the I/O boundary. Rust is the right language for that step because Cranelift is.

This choice does compound, in the sense that the assembler is permanent (or close to it; DESIGN.md §15 leaves open the possibility of replacing it with self-emitted ELF in a much later tier, around T15+). But the compounding is small. The assembler does not grow. It does not have many failure modes. It is the quietest piece of code in the project.

## Talma for itself

From T1 onward, the Talma compiler is written in Talma. This is not a choice in the same sense as the previous two. It is the *whole point of the project*: the chain of self-hosting tier diffs IS Talma. A version of this project where the compiler is written in some other host language (Rust, say) for several tiers before switching to Talma is a different project. It might be a useful project, but it is not Talma.

This is what DESIGN.md §2, invariant 2, codifies:

> Each tier is written in T_(N-1)'s source language.

T1 is written in T0's surface language, which is Talma's surface (T0 is just the implementation; Dart is the language T0 is written *in*, not the language T0 *accepts*). T2 is written in T1's surface. T3 in T2's, and so on. Every tier has the previous tier's binary available to compile its source. This is what makes the chain a chain.

There is a real cost to this. T1's Talma source is *unityped* (every value is `i64`), uses *S-expressions* (parentheses everywhere), has *no closures*, has *no pattern matching*, has *no real strings*. Writing a 1500-line compiler in that surface is harder than writing the same compiler in any modern language. The discipline of this difficulty is part of what the project is for. If it stops being illuminating, the project should be reconsidered.

It is also what gives the chain its property as a learning artifact. Each tier's surface is the previous tier's surface plus exactly one increment. The reader can see, at any point, what the language is and is not. There is no hidden machinery in the implementation language that makes the source easier to read than the language itself would. T1's compiler is written in the language T1 accepts. That is the deal.

## The shape of "principled" vs "pragmatic"

Worth pausing on, because this distinction will recur throughout the journey.

A *principled* choice is one driven by what the project needs to be. "Talma is written in Talma from T1 onward" is principled. The project's identity depends on it. Changing it would change what the project is.

A *pragmatic* choice is one driven by what is cheapest given external constraints (what the user knows, what libraries exist, what runs fast on the available machine). "T0 is in Dart because rumil exists" is pragmatic. The project's identity does not depend on it. A version of Talma where T0 is in Haskell would still be Talma; it would just have taken a different first step.

Engineering work is full of both kinds of choice. Documentation that pretends every choice is principled is misleading. Documentation that pretends every choice is pragmatic is cynical. The honest version says, for each major choice, *which kind* it is. That way, when a reader encounters a similar choice in their own work, they can tell whether the precedent applies.

The convention in this journey: when a choice is principled, the reasoning will derive from one of the core invariants in DESIGN.md §2 or from a commitment named explicitly. When a choice is pragmatic, the reasoning will name the constraint (path dependence, library ecosystem, user familiarity) and the alternatives that were available.

---

The next chapter takes the methodology itself as its subject. What "self-hosting" means in practice, what a "tier" is, what "fixed-point check" measures, what "dogfooding" buys. By the end of Chapter 5 the reader has the rules of the game in hand. Chapter 6 then watches the first tier (T0) actually play it.
