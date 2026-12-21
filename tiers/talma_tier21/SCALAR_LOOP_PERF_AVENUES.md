# The scalar-loop perf gap (5× C-O0) — root cause and avenues

**Finding, 2026-06-10 (post-A4-freeze, eyes-open benchmarking).** The one workload where
Talma is genuinely behind uninlined C is the tight scalar loop (W3: count to 2e9) — **5.0×
C-O0**. Dumped the emitted CLIF; the root cause is specific and the fix is well-scoped, NOT
"loose codegen" in the vague sense.

## Root cause (from the emitted CLIF, not reasoning)

The loop is a tail-recursive `sum`. Its body emits (W3, `%sum`):

```
block0(v0, v1):
    v2 = iconst.i64 0;  v3 = icmp eq v0, v2;  v4 = sextend.i64 v3;  brif v4, block1, block2
block1: return v1
block2:
    v5 = iconst.i64 1;  v6 = isub v0, v5;  v7 = iconst.i64 1;  v8 = iadd v1, v7
    return_call fn0(v6, v8)        ← fn0 IS %sum: a self-tail-call, emitted as a CALL
```

The arithmetic is already minimal. The cost is **structural: each iteration is a full
`return_call` (a self-recursive tail call emitted as a call)** — arg marshalling + call/return
— where C compiles the identical tail recursion to a `br` back to the loop top with the
loop variables in registers. That call-per-iteration is the 5×. (Minor secondary: the
`icmp → sextend.i64 → brif` widens the i8 compare result before branching — a dead
instruction per iteration; `brif` could test the i8 directly.)

## Avenues, by leverage / independence (the big one is NOT inlining)

1. **Self-tail-call → loop back-edge (THE lever).** A `return_call` to the *enclosing*
   function is semantically a loop. Lower it to `jump block0(args)` — reuse the frame, no
   call/return. **Verified local:** `emitTailTailcall` (~:7689) already has the callee name
   `(np,nl)` and `ctx` (enclosing-fn identity via `ecSig`) in scope; the transform is one
   additive branch — `if (np,nl) names the enclosing fn → jump block0(vargs); else →
   return_call as now`. The args are already coerced; Cranelift block params are the
   loop-carried variables (standard SSA loop). **Independent of the RC model, the layout, the
   type checker, every other call path.** Small emit-side tier.
   - **Subtlety to verify before building:** any one-time function prologue (RC setup,
     param-drop injection) emitted at entry must NOT re-run per iteration — the jump target
     must be after the prologue, or a dedicated loop-header block is needed. For pure scalar
     functions (no heap, like W3) there is no RC prologue, so it works immediately; the care
     is for tail-recursive functions that ALSO carry RC ops. This decides "trivial
     pattern-match" vs "needs a loop-header block."

2. **`icmp → brif` directly (drop the dead `sextend`).** Trivial emit cleanup, small
   per-iteration win, pure win, independent.

3. **Cranelift mid-end unlock (free, once #1 lands).** opt=speed's egraph (GVN/LICM/
   instcombine) works WITHIN a function but can't cross the `return_call` boundary today.
   Avenue 1 turns the loop into a real intra-function loop, exposing the body to LICM etc. —
   so #1 COMPOUNDS into #3 for free. (Unlike the primitive-inline experiment, which deleted
   leaf calls without merging bodies and so unlocked no cascade — here the loop body becomes
   genuinely intra-function.)

4. **WASM backend (the planned experiment) — partial/uncertain for THIS axis.** WASM engines
   inline well, but a tail-self-call lowered to a loop is what's actually wanted, and whether
   V8/Wasmtime do that for the `return_call` shape is open. WASM is the clean answer for *fib*
   (non-tail recursion → unrolling), NOT obviously for the scalar loop. Avenue 1 is the clean
   answer here.

## PROBE RESULT (2026-06-10) — hand-converted, measured, decisive

Hand-edited the emitted W3 `%sum` CLIF: `block0(params) → jump blockL(params)`, body in a
loop-header block `blockL`, self-`return_call` → `jump blockL(newargs)` (also dropped the dead
`sextend`). Assembled + ran caged, best-of-5:

```
Talma today (return_call self-loop):  2.48s   (5.0× C-O0, 6.9× C-O2)
Talma loop-converted:                 0.357s  (0.72× C-O0, 1.0× C-O2)  ← 6.9× speedup
C-O0: 0.50s    C-O2 (volatile): 0.357s
```

**6.9× speedup, to C-O2 PARITY.** The self-tail-call was the ENTIRE gap. Loop-conversion puts
the tightest scalar workload at optimized-C parity — it beats C-O0 and matches C-O2 (Cranelift's
mid-end now optimizes a real intra-function loop = the compounding avenue 3 predicted, confirmed).
Cranelift accepts the `block0 → jump blockL; blockL: …; jump blockL` shape (the loop-header
sidesteps the entry-block-can't-be-a-jump-target constraint). The prologue caveat is SOLVED by
the structure: one-time prologue stays in block0 before the jump; only blockL repeats.

**What the probe does NOT establish (the real tier's risk, concentrated in self-host):** this is
ONE hand-edited function. The compiler change is `emitTailTailcall` detecting self-calls +
emitting the loop-header. The open question is whether SELF-HOST survives — the compiler is full
of tail-recursive functions, many RC-carrying; the loop-header must keep their prologues one-time
AND their per-iteration RC ops correct under repetition. So it is NOT fully RC-orthogonal: it
doesn't touch the RC *model*, but a value drop-tracked across loop iterations must be fired (the
loop body repeats; any per-iteration inc/drop must be correct). That fire-test IS the tier's
freeze bar. Verdict: the lever is real and large (6.9×, biggest single perf win measured); the
remaining risk is self-host correctness of loop-conversion across RC-carrying tail functions.

## How this reframes the perf map

The two-lever framing ("recursion unrolling + codegen density") refines to: both weak spots
are **"Talma emits self-recursion naively,"** split by tail-vs-non-tail:
- **fib (non-tail self-recursion):** wants unrolling/inlining → Cranelift inliner (blocked on
  the upstream `UserExternalNameRef` namespace fix) or WASM runtime inliners.
- **scalar loop (tail self-recursion):** wants loop-back-edge conversion → a **local emit
  transform, no inliner, RC-independent** (avenue 1).

So there is a THIRD perf lever, lower-risk than both inlining and any architecture work, that
attacks the worst measured gap directly. It is orthogonal to the polymorphism arc (touches
nothing the RC model cares about) and could land as a small standalone emit-side tier whenever
wanted. Sequencing stays: polymorphism first (it decides the model); this is available any time
after, or as an independent quick win.
