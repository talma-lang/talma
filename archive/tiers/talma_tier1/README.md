# talma_tier1 — T1 compiler source

T1's compiler, written in T1 surface syntax (`.talma`). The compiler self-hosts: feeding `frozen.clif` through the assembler produces a T1 binary that compiles `src/compiler.talma` to a byte-identical copy of `frozen.clif`. T0 has been removed (DESIGN.md §4.3); the freeze state is preserved at git tag `tier1-frozen`.

> **Status:** frozen. `src/compiler.talma` is read-only; bug fixes ship as T2 or a named point release (DESIGN.md §2 invariant 8).

## Why a single source file

T0 accepts one input file per invocation (DESIGN.md §8.1). Multi-file T1 source would either need an out-of-band linker step (one `.o` per `.talma`, then `ld`) or an extension to T0's surface for declaring Talma-internal externs that use `CallConv::Tail`. Both expand T0 to make T1 ergonomic, which violates the bootstrap contract: *"T0's scope is derived from what T1 needs to express its own compiler"* (DESIGN.md §8). 1500–2500 LOC of S-expressions in one file is comfortable.

`src/compiler.talma` contains the entire T1 compiler. Internal modularity is by section, not by file — see [Section ordering](#section-ordering) below.

## What T1 has to work with

The complete surface T1 inherits from T0 is in DESIGN.md §6 and §7. Every architectural decision below comes down to: *we have only what's there, no more.* Specifically T1 has:

- Unityped i64 (declared types are advisory, no checking).
- 7 core terms: `let`, `if`, `tuple`, `get-field`, `switch`, calls (tail and non-tail), and `Builtin` for direct Cranelift ops.
- Static `data` with `addr-of` for byte literals.
- libc via `extern` (SystemV).
- TCO via `return_call` for internal-to-internal calls — required to compile mutually recursive code without blowing the stack.

Things T1 *does not* have:
- Closures or first-class functions.
- Sum types with named constructors.
- Generic data structures — every container is hand-coded.
- A `free` of any kind (T1 leaks deliberately; arena/RC arrives in later tiers).
- Strings as primitives — only `data` + `addr-of` for static bytes, libc for everything else.

## Memory model

### Tagged tuples are the ADT

Every algebraic data type in T1 is a tagged tuple. Slot 0 is an integer tag; slots 1..N are the fields. Dispatch uses `switch` on slot 0 with `get-field` for the payload. Example:

```talma
; A Token::TInt with i64 value 42 is a 2-tuple:
(tuple TAG_TINT 42)

; A Token::TIdent with bytes "fact" is a 3-tuple, where slot 1 holds
; the byte-pointer and slot 2 the length:
(tuple TAG_TIDENT byte-ptr 4)
```

Reading the value of a Token, in idiomatic T1:

```talma
(switch (get-field tok 0)
  ((TAG_TINT   ...)
   (TAG_TIDENT ...))
  (... default))
```

### String representation

T1 has no string primitive. We represent a string as a heap-allocated 2-tuple `(tuple len byte-ptr)`. The byte-pointer points into a `malloc`'d block of bytes; the length counts bytes (not code points — T1 is byte-oriented).

Why `(len, ptr)` rather than null-terminated:

- The whole-file source buffer is sized by `read`'s return value, so we already have lengths everywhere.
- Embedded `\0` is legal in `data` payloads, so a null-terminator convention can't represent every Talma source string.
- Comparison without scanning to a sentinel is faster and simpler.

`malloc`'d byte buffers are owned-but-leaked — no `free`. T1's process exits and the OS reclaims memory.

### Source byte buffer

A whole input file is loaded into one contiguous `malloc`'d block via `read`. Tokens carry `(start-offset, length)` pointing into that block; they do **not** copy bytes. This keeps token allocation cheap and string-equality fast (compare offset+len ranges directly).

The byte buffer outlives every token, so the no-copy slicing is safe.

### Output (.clif emission) buffer

A single growable byte buffer. Initial allocation `malloc`s some chunk; grow by `malloc`-and-`memcpy`-double-the-size when full (we leak the old one). This avoids needing `realloc`, which T1 doesn't import. The whole emission is `write`'d to stdout (or a file if T1 grows `-o`) at the end.

### Symbol tables

The function table and data table from elaboration are cons-lists of `(name, sig-tuple)` cells. Lookup is linear scan — the compiler-side overhead is negligible (low hundreds of names in T1's own source) and a hash table would need T1 to grow string hashing first.

## Tag tables

Authoritative tag values for each ADT. T1's `compiler.talma` will reference these as constants near the top of the file.

### Token

| Tag | Constructor | Slots |
|---|---|---|
| 0 | `TLParen` | (tag, line, col) |
| 1 | `TRParen` | (tag, line, col) |
| 2 | `TLBracket` | (tag, line, col) |
| 3 | `TRBracket` | (tag, line, col) |
| 4 | `TInt` | (tag, line, col, value-i64) |
| 5 | `TString` | (tag, line, col, byte-ptr, len) |
| 6 | `TIdent` | (tag, line, col, byte-ptr, len) |
| 7 | `TEof` | (tag, line, col) |

### Surface

| Tag | Constructor | Slots |
|---|---|---|
| 0 | `SInt` | (tag, line, col, value-i64) |
| 1 | `SIdent` | (tag, line, col, byte-ptr, len) |
| 2 | `SString` | (tag, line, col, byte-ptr, len) |
| 3 | `SByteList` | (tag, line, col, bytes-ptr, len) |
| 4 | `SList` | (tag, line, col, items-ptr, item-count) |

`SList` items are stored contiguously in a heap block of i64 slots, each holding a Surface pointer.

### Term

DESIGN.md §6 calls T1's IR "seven nodes" — counting compound forms (Let, If, Call/TailCall, Tuple/GetField, Switch, Builtin). The table below enumerates the concrete tagged-tuple variants we actually allocate, which expands the count: leaf terms (`TLitInt`, `TVar`) and `TAddrOf` are spelled out as their own tags rather than being folded into "Builtin." This matches T0's `term.dart` exactly.

| Tag | Constructor | Slots |
|---|---|---|
| 0 | `TLitInt` | (tag, value) |
| 1 | `TVar` | (tag, name-ptr, name-len) |
| 2 | `TLet` | (tag, name-ptr, name-len, value-term, body-term) |
| 3 | `TIf` | (tag, cond, then, else) |
| 4 | `TCall` | (tag, fn-name-ptr, fn-name-len, args-ptr, arg-count) |
| 5 | `TTailCall` | (tag, fn-name-ptr, fn-name-len, args-ptr, arg-count) |
| 6 | `TSwitch` | (tag, scrutinee, cases-ptr, case-count, default) |
| 7 | `TTuple` | (tag, elements-ptr, count) |
| 8 | `TGetField` | (tag, tuple-term, index) |
| 9 | `TAddrOf` | (tag, name-ptr, name-len) |
| 10 | `TBuiltin` | (tag, op-ptr, op-len, args-ptr, arg-count) |

### Type / CallConv

| Tag | CoreType |
|---|---|
| 0 | `i8` |
| 1 | `i32` |
| 2 | `i64` |
| 3 | `ptr` |
| 4 | `noreturn` |

| Tag | CallConv |
|---|---|
| 0 | `tail` |
| 1 | `system_v` |

## Section ordering of `compiler.talma`

In source order. Forward references between sections are fine — T0's two-pass elaborator collects all signatures before resolving any body — but bottom-up reading helps the next person:

1. **`extern` declarations.** libc imports: `malloc`, `memcpy`, `memcmp`, `read`, `write`, `open`, `close`, `exit`, `fputs`, `fprintf`, plus `extern-data stdout` and `stderr`. All as listed in DESIGN.md §7.6.
2. **`data` declarations.** Static byte payloads — error message prefixes, builtin-name strings, type-name strings, etc.
3. **Tag constants.** Symbolic names for the integer tags above, defined as 0-arg `defn`s returning `i64`. (T1 has no `const` form; a 0-arg tail-callable function inlines well enough at the Cranelift level for now.)
4. **Byte-buffer helpers.** Output buffer push, growth, realloc-by-copy, integer-to-decimal, integer-to-hex, byte-equality.
5. **String helpers.** Compare two `(ptr, len)` slices for equality; check whether a slice equals a static `data` symbol's bytes.
6. **List helpers.** Make a tuple-backed array, push, length, indexed access. (Surface lists, switch case lists, and call argument lists all use this.)
7. **Lexer** — `lex.talma` analogue.
8. **Parser** — `parse.talma` analogue.
9. **Elaborator** — `elab.talma` analogue.
10. **Emitter** — `emit.talma` analogue.
11. **`main`.** Reads argv, opens input, runs lex → parse → elab → emit, writes output.

## Build and test workflow

T1 is self-hosting. The bootstrap path uses `frozen.clif` (the exact `.clif` T1 produces when compiling itself) as a reproducible starting point:

```sh
# Bootstrap: build a T1 binary directly from the checked-in frozen.clif.
../assembler/target/release/talma_assembler frozen.clif /tmp/t1.o
cc -o /tmp/t1.A /tmp/t1.o

# Self-compile: use T1.A to compile T1's source into a fresh .clif,
# then build T1.B from that .clif.
/tmp/t1.A < src/compiler.talma > /tmp/t1.B.clif
../assembler/target/release/talma_assembler /tmp/t1.B.clif /tmp/t1.B.o
cc -o /tmp/t1.B /tmp/t1.B.o

# Fixed-point check: T1.A and T1.B must produce identical .clif on the
# same source. (We compare .clif rather than .o because .o has
# nondeterministic bits; .clif is the artifact we control.)
/tmp/t1.A < src/compiler.talma > /tmp/check.A
/tmp/t1.B < src/compiler.talma > /tmp/check.B
cmp /tmp/check.A /tmp/check.B
cmp /tmp/check.A frozen.clif       # and matches the snapshot
```

When both `cmp` invocations say equal, T1's freeze gate (DESIGN.md §4.3) holds. The historical cross-check against T0 is preserved at git tag `tier1-frozen`, which still has T0 in tree.

## Stage history

`compiler.talma` was grown in stages; each stage was a self-contained commit that produced a runnable `main` exercising only what was written so far. T0's known-good output was the oracle until stage E.

| Stage | Adds | Status |
|---|---|---|
| A | Scaffold + this README | committed |
| B | Lexer + helpers | committed |
| C | Parser | committed |
| D | Elaborator | committed |
| E | Emitter | committed; byte-identical to T0 on factorial, hello, compiler.talma itself |
| F | Fixed-point + dogfood + freeze | committed; `frozen.clif` saved, `tier1-frozen` tagged, T0 deleted |

## Out of scope for T1

Per DESIGN.md §13 and the tier-philosophy memory, T1 stays *exactly* at the T0 surface. No new features sneak in. Specifically:

- No pattern matching (T5).
- No named tuple fields (T3).
- No closures (T7).
- No type checking (T9).
- No new error-message ergonomics — `<file>:<line>:<col>: <reason>` continues to be the bar.

Anything tempting belongs in its own later tier.
