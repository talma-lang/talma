# Chapter 6. Tier zero, the bootstrap

T0 is the smallest Dart program that can compile T1. That is its entire purpose.

It is a working compiler. It has a lexer, a parser, an elaborator, an emitter. It accepts the surface defined in DESIGN.md §7, the surface T1 will be written in. It produces CLIF text that the assembler turns into an object file. It existed long enough to do its job, and was deleted.

This chapter watches it work.

## What T0 has to compile

Before any code, the question of *which language* T0 compiles. The answer is fixed by the bootstrap contract from Chapter 5: T0 has to compile whatever T1's source is going to be written in. T1's source is going to be written in T1's surface. So T0 has to accept T1's surface, exactly. No more, no less.

"No more" matters as much as "no less." T0 is exempt from self-hosting (it is in Dart, not in Talma), so any feature added to T0 to make T1's source easier to write would not propagate forward. T0 would carry it, T1 would have to re-implement it from scratch, and the asymmetry would be a hidden cost in every later tier. The DESIGN.md rule is specific: T0's scope is *derived from* what T1 needs, not chosen.

Concretely, T0 accepts:

- Top-level forms: `extern`, `extern-data`, `data`, `defn`.
- Expressions: integer literals, identifiers, `let`, `if`, `switch`, `tuple`, `get-field`, `addr-of`, builtin calls (`iadd`, `icmp-eq`, `load-i64`, etc.), function calls.
- Types in signatures: `i8`, `i32`, `i64`, `ptr`, `noreturn`.
- One unityped runtime: every value at runtime is an `i64`. Declared types are advisory.

That list is also the list of constructs the reader will see in T1's compiler source in the next chapter. Everything T1 needs to express itself, T0 has to translate. Nothing else.

## The pipeline

T0 is invoked as one source file in, one CLIF file out:

```
dart run bin/tier0.dart <input.talma> -o <output.clif>
```

Multi-file programs are not T0's problem. They get compiled file by file, each producing an object, and the system linker (`ld`) joins them at the end. This single-file interface is the same one T1 inherits, and the same one every later tier inherits. Multi-file orchestration is a build-system concern, not a compiler concern.

Internally T0 is the four-stage frontend introduced in Chapter 1, plus an emitter, in source-file order:

```
<input.talma>
   |
   v   lex.dart        bytes  ->  tokens
   v   parse.dart      tokens ->  Surface (S-expression AST)
   v   elab.dart       Surface -> Term (resolved, two-pass, tail-position threading)
   v   emit.dart       Term   ->  CLIF text via the CodeWriter
<output.clif>
   |
   v   ../assembler    cranelift-reader + cranelift-object
<output.o>
   |
   v   ld -lc          system linker
<executable>
```

Each Dart module corresponds to one stage. The split is mechanical: each stage takes the previous stage's output type and returns the next one. Anything that does not fit that pattern (the CodeWriter, which holds buffer state, and the persistent Env, which threads names down) lives in its own module.

The two stages worth slowing down on are elaboration and emission.

## Two passes through the elaborator

The elaborator's job is everything the parser could not do. It resolves names, distinguishes calls from builtins, classifies which calls are in tail position, and produces `Term` nodes ready for the emitter.

It runs in two passes over the parsed file:

**Pass 1 collects headers.** Walk the top-level forms. Recognize `extern`, `extern-data`, `data`, and `defn`. Record signatures and data payloads in tables. Do not look inside `defn` bodies.

**Pass 2 elaborates bodies.** For each `defn`, walk the body. Resolve identifiers against pass-1's tables. Thread the `inTailPosition` flag down: it starts true at the body of each function, propagates through the result positions of `let`, `if`, and `switch`, and is forced false inside arguments to calls and builtins. Produce a `Term` for each body.

The reason for two passes is forward references. Real T1 source has functions that call each other (mutual recursion in the parser, for example), so a body might call a function defined later in the file. Pass 1 finishes before any body is elaborated, so by the time pass 2 needs to resolve a name, every name in the file is already in the table. One pass would force forward declarations, which is a source-language burden and an unnecessary one when two passes cost nothing on files this size.

The tail-position flag deserves a word, because it is the implementation of the commitment from Chapter 3. T1 has no `tailcall` keyword. Whether a call is a tail call is a property of *where it appears in the tree*: the body of a function, the result expression of a `let`, the matching arm of an `if` or `switch`. The elaborator walks the tree and tracks the flag as it descends. When it produces a `Call`, if the flag is true and the callee uses Talma's internal calling convention, the elaborator emits `TailCall` instead. If the callee is an extern (using the C convention), it emits `Call` even in tail position, because cross-convention tail calls are not legal (Chapter 2 explained why).

This is one of the few places in T0 where the work is genuinely in the elaborator and not in the parser or the emitter. The parser does not know what tail position is. The emitter does not know what the source tree looked like. The elaborator is the only stage that has both pieces of information.

## The CodeWriter pattern

The emitter walks `Term` and produces CLIF text. The interesting design choice is *how* it produces text.

A naive emitter would have each function return a string. The body of `iadd` would compute the strings for its two arguments, then return `"  v3 = iadd v1, v2\n"` plus the strings for the children. The strings get concatenated as they bubble up.

T0 does it differently. The emitter does not return strings. It calls methods on a `CodeWriter` object that owns the output buffer, and returns a *value-id* (a string like `v3`) referring to the SSA value the emitted instructions will produce. The shape:

```dart
String emitTerm(Term t, Env env, CodeWriter cw) {
  switch (t) {
    case TLitInt(:final value):
      final v = cw.freshValue();
      cw.write('  $v = iconst.i64 $value\n');
      return v;
    case TBuiltin(op: 'iadd', args: [a, b]):
      final va = emitTerm(a, env, cw);
      final vb = emitTerm(b, env, cw);
      final v = cw.freshValue();
      cw.write('  $v = iadd $va, $vb\n');
      return v;
    // ...
  }
}
```

The `CodeWriter` owns three pieces of state: an integer counter for fresh value-ids, an integer counter for fresh basic blocks, and the output buffer itself. `freshValue()` returns the next `vN` and increments. `freshBlock()` does the same for blocks.

Why this shape rather than the naive one. The reason is that CLIF (like every SSA IR introduced in Chapter 1) requires that every value have a unique name in the function. A naive concatenation approach has to thread a counter through every recursive call, returning both a string and an updated counter. With the CodeWriter the counter is implicit state. The recursion stays clean: each `emitTerm` call returns one thing (the value-id of its result), and the side effects on the buffer happen as instructions are emitted.

This pattern (a side-effecting builder threaded through a tree-walk that returns just the result handle) is borrowed from doxa's `eval.dart` driver loop, retargeted from beta-reduction to text emission. It comes up wherever a tree walk produces a linear stream of output: SSA emitters, bytecode emitters, debug-info encoders.

## Smoke tests, in order

T0 has two reference programs that drove its development. Together they cover the surface T1 will need.

**Factorial.** Tail-recursive accumulator-pass-style factorial. Exercises `defn`, `let`, `if`, `icmp-eq`, `isub`, `imul`, both tail and non-tail recursion, and the `extern exit` for termination. No data sections.

```talma
(extern "exit" ((code i32)) noreturn)

(defn fact-go ((n i64) (acc i64)) i64
  (if (icmp-eq n 0)
      acc
      (fact-go (isub n 1) (imul n acc))))

(defn fact ((n i64)) i64
  (fact-go n 1))

(defn main () i32
  (let r (fact 5)
    (exit r)))
```

The result `fact(5) = 120` fits in a `u8` exit code, so the harness can verify it without printing anything. The point of factorial first is that if tail-call lowering is broken, larger inputs will exhaust the stack and crash. Once factorial works, recursion is real.

**Hello world.** Static byte data plus libc I/O. Exercises `data`, `addr-of`, `extern fputs`, `extern-data stdout`, `extern exit`. No tail recursion.

```talma
(data hello-msg "hello, world\n\0")

(extern "fputs" ((s ptr) (stream ptr)) i32)
(extern-data "stdout" ptr)
(extern "exit" ((code i32)) noreturn)

(defn main () i32
  (let _ (fputs (addr-of hello-msg) (load-ptr (addr-of stdout)))
    (exit 0)))
```

The point of hello after factorial is that data and externs are a separate code path. Factorial never touches the data section; hello never recurses. Both paths have to work before T0 can compile a real T1, which uses both.

Both programs went through the full pipeline: T0 produced CLIF text, the assembler produced a `.o`, `ld` linked it against `libc`, and running the binary gave the expected output. When both passed, T0 was considered ready to point at T1's source.

## Three bugs surfaced by real T1 source

This is the part of the chapter worth slowing down on, because it teaches something the smoke tests cannot: *passing a smoke test is not the same as being correct*.

T0's two smoke tests passed. Both binaries ran, produced the right output, exited with the right codes. By any reasonable test bar, T0 was finished. The implementer pointed it at T1's actual source (as much of it as had been written so far, the lexer phase) and three bugs surfaced immediately. None of them were caught by either smoke test, because neither smoke test exercised the shape that surfaced them.

The three bugs, in the order they surfaced (commit `25d67d2`):

**Bug 1 (elaborator).** A tail-position call into a callee whose return type was `noreturn` was being lowered to `TailCall`. Cranelift's verifier rejected this: the caller has a return slot in its stack frame, the `noreturn` callee does not, and the convention for unwinding the caller's frame before tail-calling does not match a callee that promises never to return. The fix: the elaborator now never tail-calls a `noreturn` callee. The existing `Call`-then-`trap` path was already correct for this case; the bug was that the tail-position branch had been blindly preferring `TailCall` whenever both flags lined up.

The smoke tests did not catch this because neither of them tail-calls into a `noreturn`. Factorial tail-calls itself (returns `i64`); hello-world calls `exit` from a non-tail position (after the `fputs`).

**Bug 2 (emitter).** A function with a parameter declared narrower than `i64` (for example, `(code i32)` on the `exit` extern) had the parameter's narrow value bound directly into the SSA env. Downstream uses then saw a 32-bit value where the rest of the emitter assumes everything in env is `i64`. The fix: a small entry-block prologue widens each narrow parameter via `sextend.i64` and binds the widened id in env. The narrow parameter id stays as the block parameter; the widened one is what the body sees.

This was *almost* caught by hello-world. Hello-world's `main` returns `i32`. But hello-world has no narrow *parameters*; the issue was specifically about narrow parameters being bound into env, and neither smoke test had any.

**Bug 3 (emitter).** The `TailCall` lowering emitted call arguments using their raw value-ids, without coercing them to the callee's declared parameter types. As long as everything was `i64`, this worked. As soon as a real Talma defn declared a narrow parameter (which it would, to mirror a libc signature like `fd: i32` for `read`), the tail call would be passing a 64-bit value where Cranelift expected a 32-bit one. The fix: the tail-call path now coerces per-arg using the callee's signature, the same way the non-tail call site does.

The smoke tests did not catch this for the same reason as bug 2: neither of them tail-calls into a function with a narrow parameter.

Three bugs in elaboration and emission, all of which would have been a coin-flip to find during T1's development. They surfaced in T0 in less than a day of pointing T0 at real T1 source. This is what self-hosting buys, even before T1 is self-hosting itself: the act of compiling a non-trivial program written in the bootstrap's surface stresses the bootstrap in ways no curated smoke test will.

There was a fourth fix in the same commit, this one to the assembler rather than to T0. Until that point, when Cranelift's verifier rejected a function, the assembler reported only `Compilation error: Verifier errors` with no indication of which function. With 87 functions in T1's compiler, that error was useless. The fix added the function name to the error: `in <name>: Compilation error: Verifier errors`. Without this change, the bug-finding loop on bug 1 would have been considerably slower; with it, the trace pointed to the function in question on the first try.

This is a small change with a large ergonomic payoff, and it is worth naming as such. It is not part of any tier diff. It went into the assembler, the small permanent tool, where improvements like this can be applied without invalidating any tier's freeze. Future tiers benefit from it forever.

## What T0 deliberately does not do

For completeness, the things T0 does not implement, all of which are scope decisions named in DESIGN.md §8.5:

- **No type checking.** T1 is unityped `i64`; declared types are advisory until T9.
- **No optimization.** Cranelift handles it.
- **No error recovery.** First error halts.
- **No pretty errors.** `<file>:<line>:<col>: <reason>` is the bar.

Each of these is a deliberate non-feature, not an oversight. Type checking belongs in a later tier (T9, currently). Optimization belongs in the backend, not in the frontend. Error recovery (continuing past an error to find more) is a dev-loop ergonomic that T1's authors do not need; the first error is always the most informative one. Pretty errors will start to matter around T6.

## Deletion

When T1 reached its fixed point (the next chapter walks through what that means), T0 had done its job. The next commit, `1596fc2 Delete T0; T1 stands alone`, removed the entire `talma_tier0/` directory from the working tree. Dart never runs in this project again.

Two things kept the deletion from being lossy. First, the freeze tag (`tier1-frozen`) points at the commit immediately before deletion, so T0's source is preserved as historical record at that exact point. Anyone who wants to read T0 later can `git show tier1-frozen:talma_tier0/lib/lex.dart` and get the file as it was. Second, T0's job was specifically to bring T1 into existence, and bringing things into existence is the kind of work that happens once. Once T1 self-hosts, T0 is not load-bearing for any future tier; it would just be drift.

The deletion is a moment in the project's life, not a regret. It is the literal proof that the bootstrap has succeeded.

---

The next chapter is the chapter where the chain becomes the chain. T1 compiles itself. The fixed-point check holds. T0 deletes. From here on, every tier is built by the previous tier, with no Dart in sight.
