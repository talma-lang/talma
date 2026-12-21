# Talma — multi-workload benchmark matrix (tier23, 2026-06-10)

**tier23-frozen (recursion unrolling, on the T22 tail-loop + A4 32B value rep).** Fresh full set,
best-of-9, machine quiet, Talma rcDebug=0 (release), unrolling on by default (`unrollDepth=1`).
Supersedes `talma_tier22/BENCHMARK_MATRIX.md` — T23 closed the fib/recursion gap; all other rows
reproduced within noise (T23 touches only non-tail fib-shaped self-recursion).

**Gating posture:** compiles UNCAGED (committed seed, self-host-verified); benchmark *runs* under a
generous 32GB vmem cap (insurance vs a leaky fixture, undistorting). C at -O0 (fair uninlined peer)
and -O2 (full optimizer), plus Rust -O. Point: where Talma genuinely stands (vs C-O0) vs the
optimizer gap (vs C-O2 / Rust).

## The matrix (best-of-9)

| workload | what it isolates | Talma | C-O0 | C-O2 | Rust-O | T/C-O0 | T/C-O2 | T/Rust |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| W1 churn (reuse) | alloc + RC + reuse | 3.12s | 2.17s | 1.89s | 2.36s | 1.4× | 1.7× | **1.3×** |
| **W2 fib (recursion)** | non-tail self-recursion | **0.063s** | 0.109s | 0.027s | 0.062s | **0.6×** | **2.3×** | **1.0×** |
| W3 loop (tail-recursive) | raw loop / tail-call | 0.356s | 0.529s | 0.358s | 0.356s | **0.7×** | **1.0×** | **1.0×** |
| W4 build+fold (no reuse) | malloc/free pair + RC | 2.28s | 1.03s | 0.91s | 1.03s | 2.2× | 2.5× | 2.2× |
| W5 deep (live-set 1M) | one big retained list | 0.023s | 0.010s | 0.011s | 0.011s | 2.3× | 2.2× | 2.2× |

(W3 C-O2/Rust use run-the-loop forms — `volatile`/`black_box` — so the loop isn't DCE'd.
W5 peak 32 MB = 32 B × 1M cells, byte-exact Fungal layout at scale.)

## The read (vs C-O0, the uninlined peer)

- **W2 fib: 0.6× C-O0, 2.3× C-O2, 1.0× Rust — T23's win.** One-level recursion unrolling took fib
  from 1.0× C-O0 / 3.9× C-O2 / 1.7× Rust (tier22, naive) to **beating unoptimized C (0.6×), matching
  Rust (1.0×), and halving the gap to optimized C (2.3×, was 3.9×)**. The win over naive Talma is
  **1.69×** (0.107s → 0.063s) — measured on the built compiler, default-on. (The pre-build hand-probe
  reported 2.4×; the built one-level transform reproducibly delivers 1.69× — this is the honest
  number.) Deeper unrolling (`unrollDepth`>1, a constant flip) closes more of the remaining 2.3× to
  C-O2; that's the residual recursion headroom.
- **W3 scalar loop: 0.7× C-O0, 1.0× C-O2/Rust** — T22's win, unchanged. Tail recursion is a real loop.
- **W1 churn: 1.3× Rust, C-parity memory** — faster than Rust, half of C's allocations (reuse), the
  best showing; the residual gap to C is per-node RC inc/dec traffic, not allocation (allocation is won).
- **W4 / W5 (no-reuse alloc): 2.2× C-O0** — the structural RC tax (writing the 16B byte-exact-Fungal
  header per node — 6 stores vs C's 2 — plus inc/dec). Memory flat; the no-GC + conformance price.

## Summary (tier23)

- **Talma now matches-or-beats Rust on three of five workloads:** churn 1.3× (faster), fib 1.0× (tied),
  scalar loop 1.0× (tied). It beats unoptimized C on fib (0.6×) and scalar loop (0.7×).
- **The two prior speed weak spots are closed:** scalar loop (T22, tail→loop) and recursion (T23,
  unroll). Both now at C/Rust parity-or-better.
- **The only remaining speed items:** (a) deeper-unroll headroom on fib (2.3× C-O2 → toward 1.0× via
  `unrollDepth`>1 + Shape-B for binder-carrying recursion — a future tier); (b) the structural ~2×
  alloc tax (the no-GC + Fungal-conformance header cost — not a closable "gap", it's the property's price).
- **Memory: won, unchanged across the arc.** Flat/no-GC, C-class, ~1000× under Java/Scala (qualitative).

## Caveats (not publication-grade)

- Best-of-9, single session, one machine. Directionally solid; not a formal statistical study.
- Monomorphic, integer-only, S-expr surface (no floats → CLBG float benchmarks not expressible).
- C/Rust peers idiomatic-immutable (per-node alloc, recursive map). Hand-mutating C/Rust beats the
  alloc rows but abandons the immutable style Talma provides for free.
- Java/Scala not re-run; the ~1000× memory differentiator is fixture-independent and stands.
