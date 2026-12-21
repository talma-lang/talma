# RC benchmark baseline — pre-reuse (post-T17), same-machine cross-language

**Status: preliminary, internal. Captured 2026-06-06 at `tier17-frozen` (9cb7c8b),
BEFORE tier 2 (reuse). This is the baseline tier 2's allocation win is measured
against.** Not a published result — a comparison baseline + an honest read.

## Method

- **Machine:** AMD Ryzen 9 9950X3D, single-threaded runs, wall-clock via
  `/usr/bin/time -v`, peak RSS = "Maximum resident set size".
- **Workload (identical across all languages):** build a 100-node immutable
  singly-linked list (`Cons`/`Nil`), `mapInc` it to a **fresh** same-length list
  (allocates a second list, old one dies), fold the result to a scalar, discard
  both; repeat ×1,000,000. Accumulator threaded so nothing is dead-code-eliminated.
  This is the combinator/FBIP build-and-discard-many-small-nodes shape — the rumil
  churn pattern, monomorphic.
- Each language uses its *idiomatic immutable* spelling: C `malloc`/`free` linked
  struct, Rust `Box<enum>` (automatic drop), Java `record`, Scala 3 `case class`,
  Python tuples, Talma `(data Lst ...)`.
- **Talma caveats on this number:** (1) `rcDebug=1` build carries the rc-guard +
  poison safety instruments compiled in — the `rcDebug=0` row is the release-config
  number (instruments off, flipped via CLIF patch of `talmaRcDebug`, frozen source
  untouched). (2) **Pre-reuse:** every node is still `malloc`+`free`; tier 2 replaces
  that pair with in-place reuse. So this is Talma's allocator-bound floor, not its
  ceiling.

## Results (1M iters)

| config | wall (s) | peak RSS (KB) | memory behavior |
|---|---:|---:|---|
| C (gcc -O2, malloc/free) | 1.99 | 1,128 | flat (manual free) |
| Rust (-O, `Box` enum, auto drop) | 2.45 | 1,680 | flat, no GC |
| **Talma T17 (rcDebug=0, release-config)** | **10.12** | **1,128** | **FLAT, no GC, bounded** |
| Talma T17 (rcDebug=1, safety on) | 12.59 | 1,128 | flat + rc-guard/poison |
| Python3 (tuples, refcount) | 10.19 | 8,520 | refcount, ~flat |
| Java (records, G1 GC) | 0.67 | 1,298,212 | GC — ~1.3 GB peak |
| Scala 3 (case class, JVM GC) | 0.88 | 1,304,136 | GC — ~1.3 GB peak |

## The honest read

**Memory is the headline, and it's already in hand.** Talma holds the live heap
**flat at ~1.1 MB with no garbage collector** under unbounded churn (verified flat
across a 100K→2M iteration sweep: peak constant at 6432 B, RSS constant). Java and
Scala — idiomatic immutable, the rumil reference language among them — do the *same
workload* at **~1.3 GB peak**, ~1150× the footprint, because the GC lets garbage
accumulate to a collection threshold. That is the trilemma-refusal thesis cashed on
the memory axis: deterministic, bounded, GC-free, on plain immutable FP code with
**zero ownership annotations**.

**Talma's memory class == Rust's and C's** (flat, ~1 MB), **not** the GC'd
languages'. That is the company we keep on memory.

**Throughput, stated without spin:**
- vs **C/Rust** (the no-GC peers): ~4–5× slower (10.1 s vs 2.0–2.5 s), at identical
  flat memory. This gap is the cost of refcount inc/dec traffic + `malloc`/`free`
  per node. **Tier 2 (reuse) attacks it directly** — replacing the malloc+free pair
  (the dominant cost, since we're allocator-bound) with in-place writes. Target:
  approach C/Rust throughput while keeping flat memory.
- vs **Python** (the apples-to-apples refcount peer): ~equal-to-faster (10.1 s vs
  10.2 s) at **1/8 the memory** — and Talma is a native compiler vs CPython
  interpreted, so this is the "real native floor" check, passed.
- vs **Java/Scala**: 11–15× slower *on wall-clock* — but they pay ~1150× the memory
  and accept GC non-determinism to get it. Different point on the curve; ours is the
  point the managed-FP world does not offer.

**What this is NOT yet:** a published benchmark (needs a release build proper, more
shapes, more iters, statistical runs), and it is monomorphic/bounded (the polymorphic
rumil shape awaits generics). The throughput number is a *pre-reuse floor*; the
memory number is the *real, current* result.

## The one-line takeaway

**Pre-reuse, Talma does idiomatic immutable FP churn at flat ~1.1 MB / no-GC
(C-and-Rust memory class) and ~Python throughput, with zero annotations. Java/Scala
match C's *speed* but at ~1.3 GB. The open gap is throughput-vs-C (4–5×), and tier 2
reuse is the mechanism aimed straight at it.** The ergonomic differentiator: the
programmer wrote plain immutable FP — no lifetimes, no `consuming`/`borrowing`, no
`Rc`, no arenas — and got Rust-class memory. The compiler inferred all ownership.

## Why the throughput gap exists, and what closes it (measured 2026-06-06)

Diagnosed against emitted CLIF + fired experiments. The ~5x gap to C is NOT the RC
model, the borrow-default convention, or the no-GC design (those are free). It is
unbuilt optimization, in two parts, both measured:

1. Cranelift opt_level was unset (defaulted to "none"); now set to "speed" in
   assembler/src/main.rs. Measured ~2% on this workload, because Cranelift optimizes
   WITHIN a function (GVN, load/store elision, regalloc) but does NOT inline across
   functions, and our hot path is dominated by cross-function call overhead. Set it
   anyway: free, correct (self-host fixed point holds under it, verified), and it
   compounds once inlining exposes larger bodies.

2. Cross-function call overhead is the dominant cost; emit-time inlining is the lever
   (our job, not Cranelift's). Every RC primitive is a real call Cranelift won't
   inline: tagCons() (returns constant 1, per construct), talmaRcGuard (identity when
   rcDebug=0, per inc AND per dec), the drop chain talmaDropLst -> talmaDecRc ->
   talmaRcGuard -> talmaFree -> talmaRcDebug -> free (~5 nested calls per node death).
   Fired experiment, hand-inlining trivial primitives into the benchmark CLIF
   (rcDebug=0, 1M iters, same machine, all correct/same exit code):

     config                               wall(s)   vs C (1.99s)
     baseline (current emit, all calls)   9.77      4.9x
     + tagCons inlined (constant)         9.12      4.6x
     + talmaRcGuard inlined (identity)    7.92      4.0x

   Two trivial one-line primitives inlined = ~19% recovered, and the heavy drop chain
   is still untouched (more headroom). The gap is call overhead, recoverable by an
   emit-time pass that inlines trivial/constant-returning RC primitives at their call
   sites (a targeted emit change, not a general inliner). Plus tier 2 (reuse) deletes
   whole call chains (malloc + drop-chain) on the reconstruct path -- the single
   biggest lever, aimed at exactly this cost.

Conclusion: the speed gap is paving standard roads (inline trivial primitives, DCE
the rcDebug branch in release) plus the one RC-specific win (reuse), none of which
touch the engine. The memory win is already in hand; the speed is unbuilt-optimizer,
not architecture.

## Correction: the post-inline "cascade" hypothesis FAILED its test (measured 2026-06-06)

The auditor estimated that inlining trivial primitives would unlock a Cranelift
fold/DCE cascade (opt=speed compounding on inlined code), plausibly reaching 2-2.5x C.
Tested via a 2x2 matrix (base/inlined CLIF x opt=none/speed), 1M iters, rcDebug=0:

     config                       wall(s)
     base CLIF    @ opt=none      9.78
     base CLIF    @ opt=speed     9.51
     inlined CLIF @ opt=none      8.06
     inlined CLIF @ opt=speed     8.01   <- no compounding

opt=speed buys ~2-3% in both rows; inlining buys ~18% in both columns; THEY DO NOT
COMPOUND. The cascade did not materialize. Reason: the hand-inline only DELETED the
trivial calls (call tagCons -> iconst 1; guard dropped); it did not MERGE callee
bodies into callers. talmaDropLst/talmaDecRc/talmaFree remain separate functions, so
Cranelift still cannot see across them -- nothing new is exposed within a function to
fold. The cascade would require true body-merging inlining (paste callee bodies in),
which is the expensive general-inliner (Dart-VM-style), not the cheap targeted pass.

Corrected, measured picture:
- Delete trivial leaf-primitive calls (tagCons, rcGuard): ~18%, cheap, safe, narrow,
  does not need opt=speed. REAL.
- opt=speed: ~2-3%, free. Keep it.
- Body-merging + cascade: UNMEASURED. The 2-2.5x-C ceiling estimate is therefore
  UNSUPPORTED -- it rested on the cascade, which failed its test. Gating experiment
  before building any general inliner: hand-merge ONE drop-chain body, run opt=speed,
  measure. Only build the inliner if that shows a big number.

Strategic consequence: tier-2 reuse remains the biggest measured-credible lever (it
deletes whole call chains structurally on the reconstruct path). Leaf-call-deletion is
a cheap ~18% side win. A general inliner should NOT be built on the strength of the
(now-failed) cascade estimate.

## MAJOR FINDING: Cranelift HAS an inlining mechanism, already in our 0.131.1 (2026-06-06)

Checked against ground truth (the installed crate source, not memory). The earlier
claim "Cranelift won't inline, it's our job to build an inliner" was WRONG.

cranelift-codegen 0.131.1 (OUR installed version) ships src/inline.rs +
Context::inline(). It is "inlining as a library": Cranelift provides the
correctness-critical body-merging MECHANISM (SSA renaming, block layout, value/sig/
stack-slot remapping); the USER provides the POLICY via an `Inline` trait with one
hook per direct call returning InlineCommand::{KeepCall | Inline{body}}. Cranelift
deliberately does NOT define heuristics (it lacks whole-call-graph view) -- but our
assembler DOES have the whole call graph and all function bodies in one ObjectModule,
so supplying callee bodies is trivial.

API (verified in 0.131.1):
  - ctx.inline(impl Inline) -> CodegenResult<bool>   // run before ctx.compile()
  - trait Inline { fn inline(&self, call...) -> InlineCommand }

Why this matters: it dissolves the false fork (cheap-targeted-pass vs build-our-own-
inliner). The hard part (body-merge machinery) is provided; we write only a small
policy ("inline tagCons, the rc primitives, the drop chain"). AND it is the only way
to properly test the cascade hypothesis that the call-deletion experiment could not
(real body-merging exposes callee code to Cranelift's speed/egraph mid-end WITHIN the
merged function -- the fold/DCE that call-deletion alone did not trigger).

Hazard to verify: our load-bearing TCO (return_call). Inlining interacts with tail
calls; the self-host fixed-point freeze gate is the backstop (a TCO-breaking inline
would break self-compile). PR #13296 upstream shows they track such interactions.

Gating experiment (cheap, bounded): implement a minimal `Inline` in the assembler
that inlines the trivial RC primitives (tagCons, talmaRcGuard, maybe talmaDecRc),
re-run the churn benchmark + the self-host check. This measures the REAL body-merge
cascade and confirms TCO survives. Decision-relevant before committing to any perf
tier.

## CORRECTION (2026-06-06): throughput numbers above conflated two fixtures — re-measured

Auditor methodology error, recorded honestly. The throughput numbers earlier in this
doc mixed TWO different Talma benchmark programs, so the cross-language throughput
comparison and the "10.1s release baseline" / "opt=speed = 2x" claims are NOT
reliable as written. Re-measured cleanly, same machine, ONE fixture at a time,
rcDebug=0, opt=speed, 1M iters:

  - NON-tail build ("buildLA", interiors rc=1, the shape T17 makes flat):
    ~4.9s, FLAT (peak 6432 B, live_final=0). This is the reconstruct shape.
  - TAIL-recursive build (accumulator, interiors rc=2 = site-1, T16M-deferred):
    ~4.85s, but LEAKS 3.18 GB (live_final ~3.2e9). Site-1 construction over-inc.

Corrected, trustworthy findings:
  - opt_level=speed vs none on the SAME fixture: ~2% (4.95 -> 4.87s). NOT 2x. The
    earlier "2x from opt=speed" was an artifact of comparing across different
    fixtures. opt=speed is kept (free, correct, self-hosts) but it is a ~2% win.
  - Talma on the FLAT shape: ~4.9s vs C 1.99s, Rust 2.45s -> ~2-2.5x off the no-GC
    peers. This number is now clean.
  - The inliner experiment: general Context::inline miscompiles on symbol/call-
    carrying bodies (well-formed CLIF but semantically wrong; corrupt symbol refs);
    the sound constant-leaf-only subset self-hosts but shows NO measurable win over
    opt=speed. Inliner REVERTED. opt=speed + cranelift 0.132.1 upgrade KEPT.

What SURVIVES the error unchanged (robust, fixture-independent):
  - THE MEMORY DIFFERENTIATOR. On the flat shape, Talma ~1 MB vs Java/Scala ~1.3 GB
    (~1000x), no GC, deterministic, zero annotations. This is qualitative and held
    across both fixtures; it is the real result. Throughput is the attackable axis
    (tier-2 reuse), memory is the won axis.

Lesson: pin ONE fixture before cross-config/cross-language comparison. Re-running the
full cross-language table on a single fixed program is owed before any of these
throughput numbers are cited externally.

## CLEAN BASELINE (2026-06-06): single fixture, C vs Talma — the trustworthy number

After the fixture-conflation correction above, re-ran ONE identical fixture (recursive
head-cons build of a 100-node immutable list -> mapInc to a fresh list -> fold ->
discard, x1,000,000, accumulator threaded), same machine (Ryzen 9 9950X3D),
Talma rcDebug=0 + opt=speed. C and Talma both verified flat and same exit (72).
(Rust/Java/Scala/Python runs were started but the JVM/Python invocations hung in the
harness; C is the floor and the most informative peer, so this is the clean pair.)

  lang    wall(s)   peak heap   live_final
  C       1.95      3200 B      0 (flat)
  Talma   4.94      6432 B      0 (flat)
  ratio:  ~2.5x      ~2x         both flat, no GC

Both axes, honestly decomposed:
- TIME ~2.5x C: we are malloc/free-bound. Per reconstruct node = one malloc (new
  cell) + one free (drop old). This is the UNOPTIMIZED floor (opt=speed ~2%, no
  inliner, RC inc/dec fully present). 2.5x off C at the floor, with flat memory, is
  respectable (most GC'd "safe" languages are past 2.5x C and pay it in GC).
- PEAK MEM ~2x C: structural. Talma node = [refcount|tag|h|t] = 32 B vs C's
  {h,t} = 16 B (the 8B refcount header + 8B tag are the RC bookkeeping). PLUS ~2
  transient lists live at peak (old xs mid-drop + fresh ys).

Does tier-2 REUSE help both? (predictions from the mechanism, NOT yet measured --
the lever that turns drop-then-malloc into one in-place write):
- TIME: primary target. Reuse fuses malloc+free (~30ns/pair) into an in-place write
  (~few ns), deleting the dominant cost. Prediction: ~2.5x -> ~1.5x C or better;
  residual is genuine RC work (inc/dec, tag) C doesn't do.
- PEAK MEM: helped, partially. Reuse builds ys INTO xs's dying cells -> peak drops
  from ~2 live lists toward ~1. Prediction: 2x -> ~1.3-1.5x C. The per-node 2x
  (header+tag) is STRUCTURAL and stays -- it is the price of RC, and it is what buys
  the flat/no-GC property (Java pays 1.3 GB to avoid paying these 16 bytes/node).

Calibration: these are mechanism-estimates, marked as predictions. (Mechanism-
estimates were wrong twice this session -- the inline cascade, the opt=speed "2x".)
Tier 2 measures them; it now has a dead cell to fire on (T17 made the consumed cell
reach rc 0). The mature target: near-C time (via reuse) + small-constant-above-C
memory (the RC metadata, traded for no GC), no annotations.

## REUSE MEASURED (2026-06-06, T18 frozen @ 06d634a) — the prediction tested

Same fixture (recursive build 100-node + mapInc-to-fresh + fold + discard, 1M iters),
same machine, rcDebug=0, Talma T17 (pre-reuse) vs T18 (reuse):

  config            wall(s)   mallocs       peak heap
  T17 (pre-reuse)   4.91      202,000,000   6432 B
  T18 (reuse)       3.31      101,000,000   3216 B
  C (reference)     1.95      —             1128 B

Measured, no projection:
- Allocations HALVED (202M -> 101M): the map allocates zero cells (banked, = the
  static count). Not a projection — a counted property.
- Peak heap HALVED (6432 -> 3216 B): input becomes output (one list resident, not
  two). Banked.
- Time 4.91 -> 3.31s = 1.33x speedup. So 2.5xC -> 1.7xC (3.31/1.95).

The projection was 2.5xC -> ~1.5xC. Measured: 2.5x -> 1.7x. Directionally right,
optimistic on magnitude (the learned caution holds: fire, don't hope). Reuse deleted
half the malloc/free traffic and bought 1.33x; the residual gap to C is now the
per-node refcount inc/dec + call overhead (NOT allocation anymore — that's clawed
back). Coherent floor: what remains is the RC bookkeeping inherent to no-GC + the
call overhead opt=speed can't inline.

Measured headline: idiomatic immutable reconstruct churn at 1.7xC wall-clock, half
the peak memory of pre-reuse, flat, no GC, zero annotations — vs Java/Scala ~1.3 GB
on the same shape. The trifecta is a measured point on this workload, not a projection.

## C vs T18 — BOTH AXES on one table (2026-06-06) — the omitted finding: Talma allocates LESS than C

Earlier tables had C and Talma separately; putting both axes together surfaces a
fact that fell through the gap. Same fixture, 1M iters, same machine:

  lang     wall(s)   mallocs       peak heap
  C        1.96      200,000,000   3200 B
  T18      3.28      101,000,000   3216 B

- ALLOCATIONS: Talma WINS (101M vs 200M, half). Reuse makes the map allocate zero
  cells (only build allocates); idiomatic C allocates BOTH lists fresh. Talma got
  in-place reuse AUTOMATICALLY from immutable source — the C had to choose between
  idiomatic-immutable (200M allocs) and hand-optimized-mutation; Talma wrote
  immutable and got the mutation for free (the ergonomic thesis, measured).
- PEAK HEAP: tie (3216 vs 3200; Talma's +16B is the rc header on one resident list).
- WALL-CLOCK: C wins 1.7x (1.96 vs 3.28s). Residual = per-node RC inc/dec + call
  overhead (uninlined), NOT allocation — that's clawed back below C.

Honest scorecard on this workload: Talma matches C's memory, BEATS C's allocation
count (automatically, from immutable code), trails C's wall-clock by 1.7x. The
wall-clock gap is cleanly attributable to RC bookkeeping + uninlined calls. NB the C
is idiomatic-immutable, not hand-mutating C; a hand-mutating C would allocate once
and likely beat Talma on both — but that abandons the immutable style Talma keeps.

## CANONICAL CROSS-LANGUAGE TABLE (2026-06-06, T18, single fixture, all verified output=72)

Supersedes the earlier conflated/partial runs. One fixture (recursive build 100-node
immutable list -> map+1 to fresh -> fold -> discard, x1M), same machine (Ryzen 9
9950X3D), Talma rcDebug=0 + opt=speed, each language idiomatic-immutable. All six
produced output 72 (correctness cross-checked).

  lang                       wall(s)   peak RSS      vs C    memory class
  C (malloc/free)            1.97      1,128 KB      1.0x    flat
  Rust (Box, auto-drop)      2.58      1,680 KB      1.3x    flat, no GC
  Talma T18 (reuse)          3.27      1,128 KB      1.7x    flat, no GC, ZERO annotations
  Java (records, G1)         0.72      1,297,968 KB  0.37x   GC, ~1.3 GB
  Scala (case class)         0.91      1,305,068 KB  0.46x   GC, ~1.3 GB
  Python (tuples, refcount)  9.25      7,756 KB      4.7x    refcount

Allocations (both-axes run, same fixture): Talma 101M vs C 200M — Talma allocates
HALF of idiomatic C (reuse turns the immutable map into in-place mutation,
automatically).

Read:
- MEMORY: Talma is in the C/Rust class (~1.1MB flat, no GC), ~1150x under Java/Scala.
  Talma even edges Rust's peak RSS (1128 vs 1680 KB).
- WALL-CLOCK: Java/Scala are 4x FASTER but pay ~1.3GB (the GC trade, laid bare).
  Among no-GC deterministic-memory languages the order is C(1.97) < Rust(2.58) <
  Talma(3.27): Talma 1.7xC / 1.27xRust, slowest of the three but same class, and
  zero-annotation where Rust needs the borrow checker.
- Defensible one-liner: Talma is the ONLY entry simultaneously systems-class-fast,
  flat-memory-no-GC, AND annotation-free. C/Rust match memory but cost ceremony;
  Java/Scala beat speed but cost ~1000x heap; Python shares refcount but 4.7xC
  interpreted. The trifecta as a measured point — doesn't win every axis, occupies
  the corner nothing else does.

## "Java faster than C?" — investigated (2026-06-06): real, not artifact, and it's the GC-nursery bargain

The Java/Scala-beat-C result looked suspicious. Investigated:
- DCE ruled OUT: Java wall scales LINEARLY with iters (1M=0.74s, 10M=5.93s, clean
  8x for 8x work) — the loop does real work, not eliminated.
- Startup-corrected (slope between 1M and 10M removes fixed JVM startup):
    C    steady-state 1.95s/1M-equiv (startup ~0.03s)
    Java steady-state 0.57s/1M-equiv (startup ~0.14s)
  So Java's COMPUTE genuinely is ~3.4x faster than -O2 C here (the earlier "4x" was
  startup-inflated; 3.4x is the real steady-state figure).

WHY it's legitimate and NOT a threat to the thesis: this workload is allocation-
bound, and the allocators differ in KIND. C malloc/free does per-object bookkeeping
(200M malloc + 200M free). Java's young-gen is a BUMP-POINTER allocator — allocation
is a pointer increment, and dead objects are never individually freed (the GC sweeps
the whole nursery; most die before promotion). Bump-alloc + free-death beats
malloc/free on pure churn — at the cost of 1.3 GB headroom and non-deterministic
reclamation. That is the GC bargain, laid bare, not a Talma weakness.

The real apples-to-apples is the MEMORY REGIME, not raw wall-clock:
  deterministic-flat-memory (malloc/free class): C 1.95, Rust ~2.5, Talma ~3.2 /1M
  GC-nursery (bump + sweep, ~1.3 GB):             Java 0.57, Scala ~0.7 /1M
Java/Scala are faster BECAUSE they use a nursery and don't free promptly — the exact
property that's disqualifying for bounded/deterministic memory. Within the flat-memory
class, Talma is 1.6x C / 1.3x Rust, zero-annotation, and allocates HALF of C (reuse).
Correction to the earlier table: it said "Java 4x faster" without flagging startup-
inflation or the nursery cause; 3.4x steady-state, and the cause is the regime.

## SECOND AXIS: no-allocation recursion (fib 42) — exposes that the gap is CALL overhead, not RC (2026-06-06)

The user (rightly) asked for a multi-axis bench. fib(n) = naive recursive, ZERO heap
allocation (no RC, no malloc, no reuse) — pure recursion + integer arithmetic +
branches. fib(42) = ~866M calls. Same machine:

  lang     wall(s)   ratio
  C (-O2)  0.19      1.0x
  Talma    1.48      7.8x

Talma is ~8x C here — MUCH worse than the 1.7x on the allocation churn workload.

This CORRECTS the earlier "the 1.7x gap is RC bookkeeping" explanation. fib has no
heap at all, so RC can't be the cause. The dominant cost is CALL / CODEGEN overhead:
Talma emits every operation as a real function call with NO inlining (the inliner
experiment was reverted; opt=speed is ~2%). C inlines fib's leaves and keeps
everything in registers; Talma's per-call penalty x 866M calls, with no allocation
to amortize against, shows the real codegen floor.

The churn workload (1.7x) was HIDING this — allocation work (which Talma does
competitively, even allocating half of C via reuse) diluted the per-call penalty.

Corrected multi-axis headline:
- allocation-bound (churn): Talma 1.7x C  (reuse + competitive alloc carry it)
- call-bound (fib):         Talma ~8x C   (the real uninlined-codegen floor)
- the gap is uninlined CALL overhead, NOT RC.

Re-opens the inliner with real motivation: fib's body is pure arithmetic + self-call,
NO symbols/data — exactly the constant-leaf subset that DID self-host (the general
inliner failed only on symbol/call-carrying bodies). Inlining fib-shaped recursion is
where it would pay enormously. NB Talma is still integer-only/monomorphic/S-expr, so
the float CLBG benchmarks (n-body, mandelbrot, spectral-norm) are not yet expressible;
binary-trees (= our churn shape) and integer/recursion axes are.

## CORRECTION (2026-06-06): "inliner gave no uplift" was scoped to the WRONG workload

The user asked: was the inliner tested against an allocation-bound benchmark, hiding
its signal? Investigated — the answer reframes the earlier inliner conclusion.

fib's emitted body (T18): arithmetic (isub/iadd/icmp) is NATIVE Cranelift ops, NOT
calls. The ONLY calls are the two RECURSIVE fib calls. So:
- The earlier inliner test (constant-leaf primitive elision, e.g. tagCons) measured on
  the CHURN workload showed ~no uplift — CORRECT for what it tested, but it does NOT
  generalize to "inlining doesn't help."
- gcc -O2's fib has only 1 call in the body + a 184-byte frame: it UNROLLS the
  recursion (manually inlines several fib(n-1)+fib(n-2) levels before recursing).
  Talma does 2 calls/body every level, no unrolling. THAT is the ~8x fib gap.

So the available uplift is RECURSION UNROLLING, which:
- the churn benchmark could not reveal (allocation-bound, not call-recursion-bound);
- our constant-leaf inliner deliberately EXCLUDED (skips self-recursive fns to avoid
  infinite inlining);
- cranelift opt=speed does not do (per-function, no inlining).

Corrected statement: PRIMITIVE-LEAF inlining doesn't help CHURN (measured). RECURSION
UNROLLING would help CALL-BOUND code substantially (fib shows ~8x headroom, gcc proves
it reachable). It is harder/riskier than leaf-inlining: must bound unroll depth (can't
fully inline unbounded recursion) and interacts with the load-bearing TCO (return_call
frame story). A real optimization tier, NOT a flag — but now motivated by a measured 8x,
which it wasn't when tested only against churn. The user's instinct (wrong test surface)
was correct.

## INLINER RE-TESTED ON fib (2026-06-06) — uplift CONFIRMED real (1.75x), but the soundness bug persists

The user asked: test the inliner on fib (call-bound), not churn (alloc-bound). Built a
recursion-unrolling inliner variant (allows the recursive self-call to inline one level,
bounded by visit_callee:false). Result on fib 42 (3 runs each, dead consistent):

  baseline (no inline)  1.48s
  unrolled inliner      0.85s    -> 1.75x speedup, correct output

So fib goes 7.8x C -> 4.5x C (0.85/0.19). The user's hypothesis is CONFIRMED: inlining
DOES give real uplift; the earlier "no uplift" was measured on the wrong (alloc-bound)
workload. The uplift mechanism is RECURSION UNROLLING (inline the recursive call one
level), exactly what gcc -O2 does to fib.

BUT: this inliner variant still MISCOMPILES the compiler (self-host: exit 1, the same
"tier11: 1:3: <garbage>" symbol-corruption as the last-night general-inliner attempt).
The quick build dropped the data-safety guards; fib works because its body has no data
symbols, the compiler's functions do. So BOTH last-night conclusions hold in their
correct scope: "no uplift" was wrong (it was workload-scoped to churn); "the inliner
miscompiles symbol-carrying bodies" was right and still is.

Resolution of the inliner thread: a SOUND recursion-unrolling inliner is a real
optimization tier with a now-MEASURED 1.75x payoff on call-bound code (vs the earlier
speculative/dismissed hunch). It must inline the recursive call (the unroll win) while
correctly remapping/guarding data-symbol references (the corruption cause) and
respecting TCO (return_call). Not a flag, not free — but motivated by a confirmed
number. Deferred as a future perf tier; the reuse pillar (T18) stands as the shipped win.

## ROOT CAUSE of the inliner corruption (2026-06-06, found in upstream) — NOT broken, a known namespace-remap limitation

The user pushed: the Cranelift inliner ships and is used, so "inherently broken" is
suspicious. Searched upstream. Found the exact cause, documented by Cranelift's own
maintainer on PR #11389 ("Translate ir::UserExternalNameRefs into callers when
inlining"):

  alexcrichton: UserExternalNameRefs "only hold meaning within the function itself"
  — namespace 0 means "my local module" — so after inlining, calls "now mistakenly
  mean 'calls to my own local module' when actually they should be into the module
  that was inlined-from." A multi-module test "still fails to compile with inlining,"
  panicking "no entry found for key." Fix direction: "perform a 'map' over
  UserExternalNameRef during inlining or refactor what we're telling Cranelift the
  names of these functions are."

That IS our corruption. All Talma symbols are u0:N (namespace 0 = local module);
inlining a callee body reinterprets its u0:N references in the caller's context, so a
data/function ref like the "tier11" error string resolves to the WRONG u0:N → garbage
pointer. fib works because it has NO external refs to remap (pure arithmetic + a
self-call that maps to itself). The compiler's functions reference many other u0:N
functions + data symbols — exactly the case that breaks.

Status corrected: the inliner is NOT broken and NOT unsound-by-design. It is OPT-IN,
not default (#13214 "enable by default" closed as Draft, May 2026), precisely because
of this maturing namespace-remap limitation. A sound Talma inliner needs to remap
UserExternalNameRefs when handing a callee body to inline (the maintainer's stated
fix), OR structure our symbol namespace so the remap is identity. That is the real,
now-precisely-characterized work behind capturing the measured 1.75x fib uplift —
deferred as a future perf tier, no longer a mystery.

## CANONICAL clean re-run + measurement-hygiene correction (2026-06-07)

**Measurement-hygiene issue found and fixed:** three runaway processes were pinning
CPU cores during this session's earlier benchmarking — two `bin_rs` (from 2026-06-06,
~42min each at 100%) and, more significantly, a python3 spinner running 9 DAYS at 100%
(an orphaned heredoc from a 2026-05-29 snapshot shell). So earlier wall-clock numbers
were taken on a contended machine (1–3 cores pinned, non-uniformly across runs).
Memory numbers are unaffected (contention-independent); wall-clock ratios were
directionally right but not precise. All three killed; machine verified quiet
(load <1, nothing computational). The numbers below SUPERSEDE all earlier wall-clock
figures in this doc and are best-of-3 on the clean machine, Talma in RELEASE config
(rcDebug=0).

AXIS 1 — alloc-bound reconstruct churn, 1M iters:
  lang    wall    mallocs   peak
  C       1.91s   200M      3200 B
  Rust    2.56s   —         —
  Talma   3.19s   101M      3216 B
  => Talma 1.67x C, 1.25x Rust; HALF C's allocations; same memory class.

AXIS 2 — call-bound fib(42), zero heap:
  C 0.18s | Rust 0.41s | Talma 1.45s
  => Talma 8.1x C, 3.5x Rust. The uninlined-call floor. NB Rust is itself 2.3x C here
     (naive recursive fib without gcc-level unrolling is hard for everyone) — so the
     Talma-vs-Rust gap (3.5x) is the more honest peer comparison than 8x-vs-C.

The story survived the contention (relative orderings unchanged) — but these clean
best-of-3 release-config numbers are the ones to cite. Earlier ratios (1.7x, ~8x, the
loopification ~11%, the rcDebug ~25%) were contended-machine measurements; the loop/
rcDebug decomposition direction holds but its exact percentages should be re-taken
clean before being cited.
