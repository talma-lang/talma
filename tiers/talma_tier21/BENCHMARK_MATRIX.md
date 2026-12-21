# Talma A4 — multi-workload eyes-open status (2026-06-10)

> **SUPERSEDED by `talma_tier22/BENCHMARK_MATRIX.md` (tier22).** This tier21 snapshot recorded the
> scalar loop (W3) as the 5.0×-C-O0 weak spot; **T22 closed it to C/Rust parity** (self-tail-call →
> loop). Kept for the eyes-open analysis and the C-O0-is-the-fair-peer framing, which still hold;
> the W3 numbers and the "two remaining levers" verdict are stale — see the tier22 matrix.

**tier21-frozen (A4, 32B byte-exact Fungal).** Best-of-9, machine quiet, Talma rcDebug=0 (release).
**Gating posture (revised once the compiler was safe again):** compiles run UNCAGED (the committed
A4 seed is transition-verified, gate-0d-proven safe — capping it was ceremony); benchmark *runs*
keep a generous 32GB vmem cap as free insurance against a leaky/runaway *fixture* (a measured-thing
unknown, not a compiler risk) — well above any legitimate workload so peak/wall are undistorted, far
below machine-kill. C at BOTH -O0 (the fair *uninlined* peer) and -O2 (full gap), plus Rust -O.
Peak/allocs via the malloc interposer (deterministic). Point: separate where **uninlined Talma**
genuinely stands (vs C-O0) from the **optimizer/unrolling tax** (vs C-O2 / Rust).

## The matrix (best-of-9; corrected — see fixture notes)

| workload | what it isolates | Talma | C-O0 | C-O2 | Rust-O | T/C-O0 | T/C-O2 | T/Rust | peak | allocs |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| W1 churn (reuse) | alloc + RC + reuse | 3.21s | 2.17s | 1.89s | 2.36s | **1.5×** | 1.7× | 1.4× | 3,200 B | 100M |
| W2 fib (call) | pure recursion, 0 heap | 0.106s | 0.109s | 0.028s | 0.062s | **1.0×** | 3.8× | 1.7× | 0 | 0 |
| W3 loop (tail/arith) | raw loop + tail-call | 2.47s | 0.50s | 0.36s¹ | —¹ | **5.0×** | 6.9×¹ | —¹ | 0 | 0 |
| W4 build+sum (no reuse) | malloc/free pair cost | 2.27s | 1.02s | 0.91s | 1.03s | **2.2×** | 2.5× | 2.2× | 3,200 B | 100M |
| W5 deep (live-set 1M) | one big retained list | 0.024s | 0.011s | 0.009s | 0.011s | **2.3×** | 2.6× | 2.2× | 32 MB² | 1M |

¹ W3: BOTH C-O2 and Rust-O dead-code-eliminate the bare counting loop to nothing (~0.001s,
meaningless). C-O2 0.36s is the `volatile` peer that actually runs the loop — the honest -O2 number.
Rust-O DCE'd it too (no volatile-equiv written); the fair Rust-O3 loop ≈ C-O2's 0.36s, so T/Rust ≈
6.9×. The C-O0 column (0.50s, not DCE'd) is the unaffected honest spine for this row.
² W5 peak 32 MB = 32 B × 1M cells exactly — byte-exact Fungal layout confirmed at scale.
(W5 first written as non-tail `buildLA 1M` → stack-overflow segfault; that's a fixture artifact,
fixed to tail-build. The deep-recursion stack limit is itself a real Talma property to note,
separate from this measurement.)

## Eyes-open read — where uninlined Talma is GOOD, and where it's genuinely behind

**The honest discriminator is the C-O0 column (the uninlined peer).** Against it:

- **W2 fib: 1.0× C-O0.** On pure recursion Talma EQUALS unoptimized C. The 3.9× vs C-O2 is
  entirely gcc's recursion unrolling (Talma does none). This is not an architectural deficit —
  it's a missing optimization, and the WASM experiment's runtime inliners target exactly it.
- **W1 churn: 1.5× C-O0** (1.7× C-O2). Allocation+RC+reuse: Talma is close to uninlined C and not
  far off optimized C, because reuse claws back half the malloc traffic (100M allocs = half of
  idiomatic C's 200M). Memory: **3,200 B peak = C-parity**, flat, no-GC, zero annotations. This
  is Talma's best showing and the headline: systems-class on its target workload.
- **W4 build+sum: 2.2× C-O0.** Alloc WITHOUT reuse (build+consume, no reconstruct). Here the
  per-cell malloc+free pair + RC inc/dec shows undiluted — no reuse to hide it. 2.2× uninlined C
  is the honest "RC allocation tax" number. Memory still flat 3,200 B.
- **W5 deep: 2.4× C-O0**, peak 32 MB byte-exact. Building+retaining a large structure: the RC
  inc-per-cons + the 2× cell size (32 B vs C's 16 B) show. Memory is 2× C here (no reuse, fully
  retained) — the structural RC-metadata cost, the price of no-GC.
- **W3 loop: 5.0× C-O0** — THE GENUINELY-BEHIND ONE. A tight tail-recursive integer loop is 5×
  uninlined C. This is the real codegen-quality gap: every iteration is a function call
  (return_call) + the loop body emits as un-fused CLIF; C-O0 keeps it in registers with a tiny
  loop. This isn't RC (zero heap) and isn't unrolling — it's that Talma's per-operation codegen
  (every arith op a separate CLIF instr, every iteration a call) is loose vs even unoptimized C's
  straight-line loop. **This is where Talma is genuinely far behind, and it's not the
  inliner — it's baseline codegen density.**

## Summary verdict

- **Memory: won.** Flat/no-GC across all workloads; C-parity (3,200 B) on churn, 2× C on
  fully-retained (the RC-metadata price, the no-GC trade). ~1000× under Java/Scala (prior runs).
- **Allocation: competitive-to-winning.** Half of C on reuse shapes (automatic, from immutable
  source); the raw malloc/free+RC tax is 2.2× on no-reuse alloc.
- **Speed, uninlined-honest (vs C-O0):** fib 1.0× (equal), churn 1.5×, alloc 2.2×, deep 2.4×,
  **tight loop 5.0× (the weak spot).**
- **Speed gap to C-O2** is two distinct things: (a) recursion unrolling (fib 3.9× — WASM/inliner
  territory) and (b) baseline codegen density (loop — a deeper, separate lever, not the inliner).

**Where we're in a good place for an uninlined Talma:** alloc/RC/reuse workloads (1.5–2.4× C-O0,
C-parity memory) and recursion (= C-O0). **Where we're genuinely behind:** tight scalar loops
(5× C-O0) — loose per-op/per-iteration codegen, independent of both RC and inlining. That's the
honest map, and it says the next perf lever after the polymorphism arc is NOT only the inliner
(fib) but also baseline codegen density (the loop) — two separate gaps, now distinguished.

## Caveats (not publication-grade yet)

- Best-of-3/5, single session, one machine. Directionally solid; not statistical.
- Monomorphic, integer-only, S-expr surface (no floats → CLBG float benchmarks not expressible).
- C peers are idiomatic-immutable (malloc/free linked list); a hand-mutating C would beat all rows
  but abandons the immutable style Talma keeps for free.
- Cross-language (Rust/Java/Scala/Python) not re-run on A4 this pass — prior tier's table stands
  qualitatively (Talma in C/Rust memory class, ~1000× under the GC'd languages).
