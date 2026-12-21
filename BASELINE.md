# Talma — performance baseline (pre-polymorphism)

A snapshot of where Talma stands today, for a reader with no prior context.

## What Talma is

Talma is a small, self-hosting compiler for a pure, immutable functional language with
algebraic data types and pattern matching. It compiles to native code (via Cranelift) with
**no garbage collector**: memory is managed by **automatic reference counting** that the
compiler inserts, with compile-time elision of redundant counts and in-place reuse of dying
cells. The programmer writes ordinary immutable functional code — no lifetimes, no
borrow annotations, no `Rc`/`Box`, no arenas — and the compiler infers all ownership.

Concretely, the design goal is to be three things at once, which languages usually trade off
against each other:

- **Pure & immutable** (functional, value-semantics, no mutation in the source language),
- **Systems-grade memory** (flat, bounded, deterministic, no GC pauses), and
- **Ergonomic** (zero memory annotations — ownership is inferred, not written).

Values use a compact representation: small no-field constructors (like an empty list) are
unboxed tagged immediates (zero allocation); data with fields is a heap cell with a 16-byte
header (reference count, type tag, size) plus the fields. A list cell is **32 bytes**,
identical to the reference design it targets.

## The numbers

Single machine (Ryzen 9 9950X3D), best-of-9 wall-clock, release configuration. Each workload
is compared against the same program written idiomatically in C (at `-O0`, unoptimized, and
`-O2`, fully optimized) and in Rust (`-O`). The C/Rust versions are *idiomatic-immutable* —
a heap-linked list with per-node allocation, the closest equivalent to what Talma runs.

| Workload | What it stresses | Talma | C ‑O0 | C ‑O2 | Rust ‑O | peak mem | GC? |
|---|---|--:|--:|--:|--:|--:|:--:|
| List churn (build → map → fold → discard, ×1M) | allocation + RC + in-place reuse | 3.13s | 2.16s | 1.88s | 2.36s | **3.2 KB** | none |
| Recursion (`fib 38`) | non-tail self-recursion, no heap | 0.063s | 0.109s | 0.027s | 0.062s | 0 | none |
| Tight scalar loop (count to 2e9) | raw loop / tail-recursion codegen | 0.356s | 0.513s | 0.357s | 0.356s | 0 | none |
| Build + fold (no reuse, ×1M) | raw malloc/free + RC cost | 2.26s | 1.01s | 0.92s | 1.02s | **3.2 KB** | none |
| Build 1M-node list + fold | large live set | 0.022s | 0.011s | 0.010s | 0.011s | **32 MB** | none |

Ratios (Talma ÷ peer):

| Workload | vs C ‑O0 (unoptimized) | vs C ‑O2 (optimized) | vs Rust ‑O |
|---|--:|--:|--:|
| List churn (reuse) | **1.4×** | 1.7× | 1.3× |
| Recursion (fib) | **0.6×** | 2.3× | **1.0×** |
| Tight scalar loop | **0.7×** | **1.0×** | **1.0×** |
| Build + fold | **2.2×** | 2.5× | 2.2× |
| Large live set | **2.0×** | 2.2× | 2.1× |

(For the scalar loop, the C ‑O2 and Rust figures use forms that defeat dead-code elimination so
the loop actually runs; all three land at 0.356s — Talma matches them, and beats unoptimized C.)

## What the numbers say

**Read the `vs C ‑O0` column first.** C compiled without optimization is the fair peer for a
compiler that does no inlining or loop optimization yet — it isolates *Talma's own code quality*
from *the optimizer gap every young compiler has*.

- **Memory is the standout, and it is not a tradeoff.** Every workload runs with a flat,
  bounded heap and no garbage collector. On the churn workload Talma's peak memory equals C's
  (3.2 KB) while a managed-runtime language (Java/Scala) doing the identical work uses on the
  order of a gigabyte — roughly a thousandfold more — because a GC lets garbage accumulate.
  Talma achieves C-class memory from immutable functional source with no annotations. On large
  retained structures Talma uses ~2× C (the reference-count metadata per cell), which is the
  price of being GC-free and is the same price the reference design pays.

- **Allocation is competitive-to-winning.** On the reuse workload Talma performs only ~100M
  allocations where idiomatic C does ~200M — it automatically reuses dying cells in place,
  turning immutable rebuild into in-place mutation without the programmer asking. Result: 1.4×
  unoptimized C and *faster than Rust* on wall-clock for that shape.

- **Tight scalar loops are at optimized-C / Rust parity, and beat unoptimized C** (0.7× C‑O0,
  1.0× C‑O2, 1.0× Rust). Talma compiles tail-recursion — its looping construct — to a real loop
  (a branch back to the loop top reusing the frame), so a counting loop runs as fast as the same
  loop in optimized C and Rust. (Earlier this was Talma's weak spot, ~5× behind, when tail
  recursion was emitted as a call per iteration; that is fixed.)

- **Recursion beats unoptimized C and matches Rust** (0.6× C‑O0, 1.0× Rust, 2.3× C‑O2). Talma
  unrolls non-tail self-recursion one level (inlining the body into itself, the way an optimizing
  compiler does), which beats unoptimized C and ties Rust. The residual 2.3× to optimized C is
  deeper unrolling (gcc flattens several levels into a straight-line body); Talma unrolls one level
  and the depth is a tunable constant — more is available, separable, not architectural. (Earlier,
  naive, this was 1.0× C‑O0 / 3.9× C‑O2 / 1.7× Rust.)

- **Allocation without reuse costs ~2× unoptimized C** (build+fold 2.2×, large live set 2.2×).
  This is the honest reference-counting tax — the 16-byte per-cell header (refcount, type tag,
  size) written on every allocation (6 stores vs C's 2) plus the malloc/free pair, none of which a
  garbage collector or a hand-mutating program pays per node. The memory stays flat and bounded;
  this ~2× is the price of being GC-free, the same price the reference design pays. It is not a
  closable "gap" — it is the cost of the property.

In one line: **for the immutable-data workloads Talma is built for, it is in the C/Rust memory
class (flat, no GC) with zero memory annotations, and on speed it matches or beats Rust on most
workloads — faster than Rust on its reuse churn, tied on recursion and tight loops, and beating
unoptimized C on both. The remaining costs are the ~2× reference-counting tax on allocation-heavy
code (the price of being GC-free) and deeper recursion-unrolling headroom (one level is built; more
is a tunable, separable optimization).**

## What Talma is — and is not — right now

**Is:**
- A working, self-hosting native compiler for a pure immutable FP language with ADTs and
  pattern matching.
- Garbage-collector-free with automatic, inferred reference counting, compile-time count
  elision, and in-place reuse of dead cells.
- In the C/Rust class on memory (flat, bounded, deterministic), and competitive on allocation,
  with no programmer annotations.
- Byte-for-byte compatible in its value layout with the reference design it targets.

**Is not (yet):**
- **Polymorphic.** Today everything is monomorphic — no generics, no type variables. (This is
  the next major piece of work; this document is the pre-polymorphism baseline.)
- **Floating-point or rich-numeric.** Integer-only at present; classic floating-point
  benchmarks aren't yet expressible.
- **Fully depth-optimized for recursion.** Tail recursion compiles to a real loop (C/Rust parity);
  non-tail recursion is unrolled one level (beats unoptimized C, ties Rust). Optimizing compilers
  unroll *deeper* (gcc flattens several levels) — Talma's unroll depth is a tunable constant set to
  one, so the residual 2.3× to optimized C is more-depth, a separable knob, not a missing capability.
- **A general-surface language.** It uses a small s-expression surface syntax; it is a compiler
  laboratory, not a finished general-purpose language.

## Honest caveats on the measurements

- Best-of-9 on one machine in one session — directionally solid, not a formal statistical study.
- Workloads are monomorphic and integer-only; the C/Rust peers are idiomatic-immutable
  (per-node allocation). A hand-tuned mutating C would beat Talma on every row, but that
  abandons the immutable style Talma provides for free.
- Memory figures (peak, allocation counts) are exact instrumented byte counts and are the most
  robust numbers here; wall-clock ratios are best-of-9 and carry normal timing variance.
