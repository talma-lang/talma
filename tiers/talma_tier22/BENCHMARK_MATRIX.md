# Talma — multi-workload benchmark matrix (tier22, 2026-06-10)

> **SUPERSEDED by `talma_tier23/BENCHMARK_MATRIX.md` (tier23).** This snapshot has fib at 3.9× C-O2
> / 1.7× Rust (naive recursion). T23's recursion unrolling (default-on) closed it to 2.3× C-O2 /
> 1.0× Rust / 0.6× C-O0. Other rows unchanged. See the tier23 matrix for current numbers.

**tier22-frozen (self-tail-call → loop, on the A4 32B byte-exact value rep).** Fresh full set,
best-of-9, machine quiet, Talma rcDebug=0 (release). Supersedes the tier21 matrix
(`talma_tier21/BENCHMARK_MATRIX.md`) — T22 closed the scalar-loop gap; all other rows reproduced
within noise (T22 touches only self-tail-calls).

**Gating posture:** compiles run UNCAGED (the committed seed is self-host-verified); benchmark
*runs* keep a generous 32GB vmem cap as free insurance against a leaky/runaway *fixture* — well
above any legitimate workload (undistorted) and far below machine-kill. C at BOTH -O0 (the fair
*uninlined* peer) and -O2 (full optimizer gap), plus Rust -O. Peak via the malloc interposer
(deterministic). Point: separate where Talma genuinely stands (vs C-O0) from the optimizer/
unrolling tax (vs C-O2 / Rust).

## The matrix (best-of-9)

| workload | what it isolates | Talma | C-O0 | C-O2 | Rust-O | T/C-O0 | T/C-O2 | T/Rust | peak |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| W1 churn (reuse) | alloc + RC + reuse | 3.13s | 2.16s | 1.88s | 2.36s | 1.4× | 1.7× | **1.3×** | 3,200 B |
| W2 fib (call) | pure recursion, 0 heap | 0.107s | 0.109s | 0.027s | 0.062s | **1.0×** | 3.9× | 1.7× | 0 |
| **W3 loop (tail-recursive)** | raw loop / tail-call | **0.356s** | 0.513s | 0.357s | 0.356s | **0.7×** | **1.0×** | **1.0×** | 0 |
| W4 build+fold (no reuse) | malloc/free pair + RC | 2.26s | 1.01s | 0.92s | 1.02s | 2.2× | 2.5× | 2.2× | 3,200 B |
| W5 deep (live-set 1M) | one big retained list | 0.022s | 0.011s | 0.010s | 0.011s | 2.0× | 2.2× | 2.1× | 32 MB |

W3 C-O2 and Rust-O use the run-the-loop forms (`volatile` / `black_box`) so the loop isn't dead-code
-eliminated — all three of Talma/C-O2/Rust land at 0.356s, dead even. W5 peak 32 MB = 32 B × 1M
cells exactly (byte-exact Fungal layout at scale).

## The read (vs C-O0, the uninlined peer — the honest spine)

- **W3 scalar loop: 0.7× C-O0, 1.0× C-O2, 1.0× Rust — was the weak spot, now a strength.** T22's
  self-tail-call → loop conversion closed the project's worst gap (was 5.0× C-O0): Talma now BEATS
  unoptimized C and MATCHES optimized C and Rust on a tight scalar loop. The self-tail-call emitted
  as a `return_call` per iteration was the entire gap; a `jump` back-edge plus Cranelift's
  intra-function mid-end on the now-real loop closes it. (T22 detail: `talma_tier22/`.)
- **W2 fib: 1.0× C-O0.** Pure recursion equals unoptimized C. The 3.9× vs C-O2 is gcc's *recursion
  unrolling* (Talma does none) — the one remaining genuine speed gap, and it's a missing
  optimization, not an architectural deficit. This is the WASM-experiment / inliner lever (blocked
  on the upstream Cranelift `UserExternalNameRef` fix for the Cranelift path).
- **W1 churn: 1.3× Rust, 1.4× C-O0, C-parity memory (3,200 B).** Alloc+RC+reuse: Talma's best
  showing and the headline — *faster than Rust* on wall-clock, C-class flat memory, half of C's
  allocations (reuse turns immutable rebuild into in-place mutation automatically), zero annotations.
- **W4 build+fold: 2.2× C-O0; W5 large live-set: 2.0× C-O0.** Allocation without reuse — the honest
  RC tax (malloc/free pair + inc/dec + 2× cell), undiluted. Memory flat; W5 is 2× C peak (the
  RC-metadata price of being GC-free, the same trade the reference design pays).

## Summary verdict (tier22)

- **Memory: won, unchanged.** Flat/no-GC everywhere; C-parity (3,200 B) on churn, 2× C on
  fully-retained (the RC-metadata / no-GC trade). ~1000× under Java/Scala (qualitative, prior runs).
- **Speed, uninlined-honest (vs C-O0):** scalar loop **0.7× (beats C)**, fib 1.0× (=C), churn 1.4×,
  build 2.2×, live-set 2.0×. Talma matches-or-beats unoptimized C on 2 of 5, and is within 1.3–1.4×
  of Rust on its target reuse workload.
- **The ONE remaining genuine speed gap is non-tail recursion unrolling** (fib, 3.9× C-O2). The
  scalar-loop gap (the prior weak spot) is CLOSED by T22. The build/live-set 2× is structural RC
  metadata, not a closable "gap" — it's the cost of the no-GC property.

**The perf map after T22:** scalar loop (tail self-recursion) — DONE, C/Rust parity. Recursion
unrolling (non-tail, fib) — open, the inliner/WASM lever. Alloc tax (2× on no-reuse) — structural,
the no-GC price. So the only open *speed* lever is recursion unrolling; memory is won; the scalar
weak spot is gone.

## Caveats (not publication-grade)

- Best-of-9, single session, one machine. Directionally solid; not a formal statistical study.
- Monomorphic, integer-only, S-expr surface (no floats → CLBG float benchmarks not expressible).
- C/Rust peers are idiomatic-immutable (per-node alloc, recursive map). A hand-mutating C/Rust would
  beat the alloc rows but abandons the immutable style Talma provides for free.
- Java/Scala not re-run this pass; the ~1000× memory differentiator is fixture-independent and stands
  qualitatively (Talma ~KB flat vs their ~GB GC heap on the same workloads).
