# Chapter 2. What is a runtime?

A *runtime* is the body of code that a compiled program needs in order to actually run. The compiler emits instructions that say things like "allocate memory," "start a thread," "schedule this coroutine," but most of those instructions cannot be a single machine operation. They have to call out to code that knows how to do the work. That body of code, packaged with the program (or available on the system the program runs on), is the runtime.

Every compiled program has *some* runtime in this sense, even if it is just the bit of operating-system glue that hands control to the program's `main` function. The interesting question is how big the runtime is and what it does. The answer varies enormously across languages.

## Languages with substantial runtimes

Some languages are designed around a runtime that does heavy work for the program at every moment.

**Java and the JVM.** A Java program does not run directly on the CPU. It runs on the **Java Virtual Machine**, which is itself a large, sophisticated program: it parses Java bytecode, interprets or *just-in-time* compiles it (translates the bytecode into machine code on the fly as the program runs, sometimes abbreviated **JIT**), manages a garbage-collected heap, runs threads, handles class loading, enforces a security model. The JVM is the runtime. Removing it leaves the bytecode unable to do anything. The runtime is so substantive that it is treated as its own platform: the same bytecode runs anywhere a JVM runs, regardless of the underlying machine.

**Python and the CPython interpreter.** A Python program is read by an interpreter (most commonly CPython, written in C) that translates each line into bytecode and executes it. The interpreter handles reference counting, garbage collection, dynamic dispatch on every method call, the global interpreter lock, and the import system. The interpreter is the runtime; the Python program is data fed into it.

**Erlang and the BEAM.** Erlang's runtime (called the BEAM, the Bogdan/Björn Erlang Abstract Machine) schedules millions of lightweight processes, handles message passing between them, supervises crashes, and rewrites code on the fly to allow updates without taking the system down. None of those features exist in the Erlang source as primitives the CPU could execute directly; they are runtime services.

The pattern is the same in all three cases. The language defines abstractions, and the runtime is the program that *implements* those abstractions on whatever real machine the program is running on. The user writes Java; the JVM does the work that the Java semantics promised would happen.

## Languages with minimal runtimes

Other languages aim for the opposite: emit instructions that the CPU can execute directly, with as little intermediary code as possible.

**C.** A C program compiles to machine code that runs on the CPU. Its "runtime" is essentially the C standard library (`libc`), which provides functions like `malloc`, `printf`, and `strlen`, plus a small piece of startup code (`_start`, on Unix-like systems) that sets up the stack and calls `main`. Everything else, every loop, every function call, every memory access, is direct CPU instructions. There is no garbage collector. There is no scheduler. If the program wants threads, it asks the operating system.

**Rust.** Similar to C in this respect. A Rust program compiles to machine code, links against `libc` (or against the OS directly in the `no_std` configuration), and runs. There is a small standard library that provides allocation, panic handling, and a minimal startup, but these are libraries the program calls into, not a virtual machine the program runs on top of. Rust's whole memory-management model is designed to push runtime decisions back to compile time, so very little is left to do at run time.

**Go.** Substantially larger than Rust's runtime, but with a different deployment model from Java's. Go's runtime includes a concurrent garbage collector, a goroutine scheduler with work-stealing, channels with full queue semantics, a network poller, panic-and-recover machinery, and (in instrumented builds) race-detector machinery. It is several megabytes per binary. The crucial difference from the JVM is that Go's runtime is *statically linked into the executable*, written in Go itself, rather than installed separately on the user's machine. A Go program does not need a separate VM installed on the target machine; it brings its runtime with it. Two distinct properties (size of runtime, where the runtime lives) get conflated in casual descriptions, and they are worth keeping straight: Go has a moderate-sized runtime that ships statically. The JVM has a large runtime that ships separately. Rust has a tiny runtime that ships statically. C has effectively no runtime beyond `libc`.

The pattern here is also consistent. The language is designed so that what the user writes maps closely to what the CPU can actually do, with a thin layer of supporting code rather than a thick one.

## What "no host runtime" means for Talma

Talma is firmly in the second camp. One of its core invariants (DESIGN.md §2 invariant 5) reads:

> No host runtime. Output is self-contained Cranelift-emitted machine code. No Rust trampolines, no `Box<dyn Fn>`.

What this means in concrete terms: the binary that comes out of the Talma compiler is a normal executable that runs on the operating system the way any C or Rust binary does. There is no Talma virtual machine. There is no Talma interpreter sitting under it. The instructions in the binary are produced by Cranelift (Talma's code generator, introduced in the next chapter) and they are what the CPU executes.

The phrase "no Rust trampolines" deserves a short note. When a compiler is itself written in Rust (as many are), there is a temptation to leave certain operations to be implemented as Rust functions called from the generated code. For example, if the language has closures, the compiler could generate code that calls a Rust function `apply_closure(...)` to do the actual work. This is a *trampoline*: a piece of host-language code that the generated code bounces off of.

Trampolines are convenient. They are also a hidden runtime. Every time generated code calls into Rust, the Rust standard library, its allocator, and any other Rust support code becomes part of what the program needs to run. The Talma invariant rules this out: whatever the language promises, Cranelift-emitted code has to deliver it directly. If the language gets closures (in tier T7, by current planning), the closure mechanism has to be expressible in the IR Talma emits, not pushed off to a Rust helper.

## The libc trade

There is one piece of hosting Talma deliberately keeps: it links against `libc`, the C standard library. This is documented in DESIGN.md §7.6 as a deliberate trade. The compiler uses `libc` for memory allocation (`malloc`), I/O (`read`, `write`, `open`, `close`), termination (`exit`), and a handful of other essentials. The alternative would be writing per-architecture syscall stubs for every operating system Talma might run on. The cost of that work is high; the benefit is independence from `libc`'s presence.

What Talma chooses instead: assume `libc` is available (which it is on every mainstream Unix-like system and on Windows via similar conventions) and call into it. The Talma binary still runs on the CPU directly; some of its functions are simply provided by `libc` rather than by the compiler itself.

This trade has a real cost, and the cost is named explicitly in the design. Talma's internal calling convention is `CallConv::Tail`, a Cranelift convention designed to make tail calls work. `libc` functions use the standard C calling convention (`SystemV` on Linux and macOS). The two are not interchangeable. The reason they are not interchangeable is structural: a calling convention determines how the stack frame is laid out (which registers hold arguments, which slots hold callee-saved values, where the return address lives), and a tail call between two conventions would have to satisfy both layouts simultaneously, which is generally impossible. Cranelift's verifier rejects such constructions outright. So whenever Talma code calls into `libc`, the call has to go through the standard convention, which means it cannot be a tail call in the Talma sense. The elaborator handles this automatically: any call that crosses the boundary into `libc` is emitted as a regular call, even if the source put it in tail position.

The cost is bounded. `libc` calls are at the edges of programs, not in the recursive cores. For T1 specifically, `libc` is invoked at the top level (`read` the input file, `write` the output, `exit`) and in a few helpers (`malloc` for AST nodes, `memcpy` for buffer growth). The recursion-heavy parts of the compiler, the lexer, the parser, the elaborator, the emitter, all stay inside Talma's own calling convention and can use real tail calls.

## Why this matters for the rest of the journey

The "no host runtime" invariant is not a stylistic choice. It shapes what the language *can* be. A language with a substantial runtime can defer almost any decision to the runtime: closures, garbage collection, dynamic dispatch, exception handling, threads. A language without one has to express each of those features in terms the CPU can execute directly, with help only from its own emitted code.

This is harder up front. It is also more revealing. When Talma reaches the point of adding closures, or reference counting, or first-class records, the implementation cannot shortcut through "and then we ask the runtime to do it." Each feature has to be designed all the way down to instructions. That is part of what the project is for.

The next chapter introduces the tool that makes this practical: Cranelift, a code generator that takes Talma's intermediate representation and produces real machine code, without a VM in between.
