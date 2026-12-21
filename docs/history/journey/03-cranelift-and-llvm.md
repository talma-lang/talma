# Chapter 3. What is Cranelift, and why this and not LLVM?

A compiler's frontend produces an intermediate representation. Something else has to turn that representation into actual machine code, the real x86_64 or ARM64 instructions that the CPU executes. That something else is called a **code generator** (Chapter 1 introduced the term). For Talma, the code generator is **Cranelift**.

This chapter answers two questions. What is Cranelift? And why use it rather than the much more famous **LLVM**? Both are real options. The choice between them was driven by one specific feature Talma needs, and by some other factors that are real but secondary.

## What Cranelift is

Cranelift is a code generator written in Rust, originally developed at Mozilla as the backend for Wasmtime (a WebAssembly runtime) and now maintained by the Bytecode Alliance. It does the work covered by the second half of Chapter 1: it accepts a low-level intermediate representation, runs a small set of optimizations on it, allocates registers, and emits real machine instructions for x86_64, ARM64, and a few other architectures.

Cranelift's IR is called CLIF (Cranelift IR Format). It is an SSA-form IR, meaning every value is assigned exactly once. (The acronym SSA stands for "static single assignment." It is one of the field's standard ways of structuring an IR; the property that each value has a single defining instruction makes many compiler analyses easier to write. SSA is a topic in its own right and will get more attention when the IR work in later tiers calls for it.) CLIF can be written as a textual format, parsed back, and handed to Cranelift's code generator. That round-trip property turns out to matter for Talma, as the next section will explain.

The way Talma uses Cranelift is split across two programs:

- The Talma compiler itself (T0 in Dart, then T1 onward in Talma) emits CLIF as **text**. It writes lines of CLIF to stdout or to a file.
- A separate small Rust program, the **assembler**, reads that CLIF text, hands it to Cranelift's parser (`cranelift-reader`), and then to Cranelift's object-file emitter (`cranelift-object`). The output is a normal `.o` file, which the system linker (`ld`) joins with `libc` to produce an executable.

The split exists because the Talma compiler itself, especially in its early tiers, has no business linking a large Rust library directly. Emitting text is something a small compiler can do without depending on Cranelift at all. The assembler is small enough to read end to end in a single sitting; it does no compiler work, only translation at the I/O boundary. It is the only place Cranelift is linked.

Cranelift's text round-trip is officially documented as "primarily for testing." In Talma it is load-bearing. The DESIGN.md notes this and pins specific Cranelift crate versions across the emitter and the assembler so the text format does not drift between them.

## Why a code generator at all?

A compiler could in principle emit machine code directly. Some compilers do; older C compilers, smaller toolchains, and educational projects often skip the IR-and-codegen-library step and write x86 instructions out by hand.

The reason most modern compilers use a code generator like Cranelift or LLVM is leverage. Generating correct machine code for a single CPU is hard. Generating *good* machine code for several CPUs, with register allocation, instruction scheduling, calling-convention compliance, and at least basic optimization, is much harder. Code generators package that work so language implementers do not have to redo it for every new language.

The trade is: the compiler depends on the code generator, and the code generator's choices shape what the compiler can express. For Talma, this trade is acceptable. The whole point of the project is to learn what each tier costs, and the cost of "writing a CPU backend from scratch" is not a cost the project is trying to learn this round.

## The commitment that drives the choice

DESIGN.md §2, invariant 6, says:

> TCO is Day-1 semantics. A `TailCall` AST node exists from T1 and lowers to Cranelift `return_call`.

TCO stands for **tail call optimization**. A *tail call* is a function call that happens as the last action of its caller, with no work left to do after the call returns. In a language with tail call optimization, those calls do not consume stack space; instead of pushing a new stack frame, the call reuses the caller's frame.

Tail calls matter because functional-style code uses recursion the way imperative code uses loops. A program that walks a list by recursing 10,000 times has to stay flat in stack usage or the runtime will exhaust the stack and crash. With TCO the recursion is as cheap as a loop. Without it, recursion deep enough to be useful is a way to crash the program.

For Talma, TCO is not a "performance optimization" the compiler might or might not perform. It is a *language-level promise*. The language guarantees that a tail call uses no extra stack. Code can be written assuming this. The compiler must deliver on it, or the language is broken.

This is what the design calls a **commitment**, in contrast to a **choice**. A commitment is something the language promises; a choice is how the implementation delivers on the commitment. TCO is a commitment. Cranelift is a choice. Backends that cannot deliver hardware tail calls are not Talma backends, no matter how well they work otherwise.

## What "hardware tail calls" actually require

The CPU does not have a single "tail call" instruction. What it does have is a `jmp` instruction that transfers control without saving a return address, and a way to discard the current stack frame before the jump. Together these can implement a tail call: tear down the current frame, then jump to the callee. When the callee eventually returns, control goes back not to the caller but to the caller's caller, exactly as if the original call had returned its callee's value directly.

The trickiness is in the details: arguments have to be placed in the right registers and stack slots for the callee, the caller's frame has to be unwound, and the calling convention has to permit the whole arrangement. Not every calling convention does. The conventions C and most other languages use (`SystemV` on Linux and macOS) were not designed for tail calls and do not support them in general.

Cranelift handles this with a dedicated calling convention called `CallConv::Tail`. A function declared with `CallConv::Tail` can be the source or the target of a tail call (called `return_call` in CLIF). The convention rearranges the stack discipline so the unwind-and-jump pattern is safe.

There is one catch worth flagging early because Talma hit it during T0 bringup. As of the Cranelift versions Talma pins, on x86_64, the implementation of `CallConv::Tail` requires a flag called `preserve_frame_pointers` to be enabled. Without it, the assembler panics with a message about frame pointers not being fundamentally required but the current implementation relying on them. This is a property of one implementation at a point in time, not a permanent mathematical fact: it was not always required, and it may not always be required. The assembler sets the flag explicitly (see `assembler/src/main.rs`). It is the kind of detail that costs an afternoon if you don't know about it and is invisible if you do.

A related detail: the program's `main` function cannot use `CallConv::Tail`. It is called by `libc`'s `_start`, which uses `SystemV`, and cross-convention tail calls are illegal in both directions. So `main` is `SystemV`, and any tail-position call from `main` into a Talma-internal function gets emitted as a plain `call` rather than a `return_call`. The elaborator tracks the current function's convention and emits the right form. This is one of the few places where the "no host runtime" invariant has a visible cost in the IR shape: the boundary between `libc` and Talma is a calling-convention boundary, and the compiler has to know it.

## Why not LLVM?

LLVM is the dominant code generator in industry. Clang uses it. Rust uses it. Swift uses it. Many smaller languages use it. If you read about a new compiler in 2025, the odds are good its backend is LLVM. So the natural question is: why not Talma too?

LLVM *can* do hardware tail calls. The LLVM IR has a `musttail` annotation that, on x86_64 and ARM64 with prototype-matching constraints, guarantees the call is emitted as a tail call. So the commitment Talma needs is technically deliverable by LLVM as well. The choice between LLVM and Cranelift is therefore not "one can do TCO and the other cannot." It is between two backends that both can.

The factors that tipped the choice toward Cranelift are real but secondary. None of them is load-bearing on its own; they add up.

**Rust integration.** The Talma assembler is a Rust program. Cranelift is a Rust library with a clean API. Adding Cranelift to a Rust program is `cargo add cranelift-codegen cranelift-object cranelift-reader`. LLVM has Rust bindings (the `inkwell` crate is the most popular), but the underlying library is C++, the bindings are inevitably shaped by that, and the build story is more involved.

**Smaller surface area.** Cranelift is much smaller than LLVM in conceptual surface, meaning the set of constructs, optimization passes, and quirks a user has to learn. For a project whose explicit goal is for the user to understand what is happening at every layer, a smaller backend is easier to read into. LLVM is a serious production system with decades of accumulated complexity; Cranelift is younger, more focused, and easier to keep in one head.

**Compilation speed.** Cranelift is faster to run than LLVM, sometimes by a wide margin, because it does less optimization. For a self-hosting compiler that will be invoked many times during development (every tier compiles itself, then itself again to check the fixed point), this is a small but real ergonomic win.

**Simple text round-trip.** Cranelift's CLIF text format and `cranelift-reader` make the "compiler emits text, separate tool reads text and assembles" architecture easy. LLVM also has a text IR (`.ll` files) and a tool to read them (`llc`), so this is not a Cranelift exclusive, but Cranelift's version is smaller and more direct.

What is *not* a reason: Cranelift is not "better" than LLVM. LLVM produces faster code, supports more architectures, has more optimizations, has more battle-testing. If Talma's goal were "ship the fastest binary possible," LLVM would be the right answer. The goal is different.

## What the reader is not learning

Choosing Cranelift means the reader of this journey will become familiar with Cranelift, not with LLVM. The CLIF IR, Cranelift's calling conventions, Cranelift's optimization passes, Cranelift's quirks. LLVM is the dominant industry backend, and a reader who follows this journey to the end will know one but not the other. That is a real cost of the choice. It is named here so the reader can decide whether to read up on LLVM separately at some point. The vocabulary mostly transfers (SSA, basic blocks, calling conventions are field-wide concepts), but specific tool knowledge does not.

There is also one constraint of `CallConv::Tail` worth mentioning so the reader is not surprised later: the convention is documented as **not ABI-stable**. This means Cranelift reserves the right to change the convention's details across versions. If a Talma binary tried to expose a `CallConv::Tail` function as part of a public library API, that promise could break across Cranelift versions. In practice, Talma produces a single self-contained executable and never exposes a library boundary, so this constraint never bites. It would matter if Talma ever started shipping shared libraries; that is not on the road map and may never be.

---

The next chapter steps back from tools and asks why the project uses the languages it does. Dart for T0, Rust for the assembler, Talma for itself. Some of those choices are principled. Some are not. The honest version of both is the point.
