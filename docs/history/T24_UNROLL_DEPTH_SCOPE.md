# T24 scope — tunable unroll depth (the `unrollDepth` flip, + the body-size budget)

**Status: scoped, spike-proven, NOT built. Banked for a fresh implementer — buildable any time
(before or after the polymorphism arc; it does not block or de-risk polymorphism).** Parent:
`tier23-frozen` @ f088713.

## What it is

T23 unrolls non-tail self-recursion **one level** (`unrollDepth` is defined at compiler.talma
:4422 but DEAD — consumed nowhere; depth-1 is hardcoded by `inlineSelfCalls`'s structure, which
`substTerm`-copies the body verbatim so the copy's self-calls stay calls). T24 makes depth a real
tunable: inline N levels by re-inlining the substituted copy at depth−1, **plus** a per-function
body-size budget so deep unroll can't explode IR on a large eligible body.

## The spike (already done — `/tmp/depthtest`, throwaway, the proving evidence)

A scratch depth-threaded compiler was built and measured (NOT in the frozen tree). Findings, real:

- **The depth mechanism is ~12 lines:** thread a `depth` param through `inlineSelfCalls` /
  `inlineSelfCallsArgs` / `inlineSelfCallsArgsGo`; at the self-`TCall` site, `(let copy (substTerm
  …) (if (icmpGt depth 1) (inlineSelfCalls copy … (isub depth 1)) copy))`; wire `(unrollDepth)`
  into the one call site in `unrollDefnsGo`. Compiled, self-bootstrapped, correct at depths 1/2/3
  first try (fib(13)=233 at all three).
- **Depth matrix (fib 40, best-of-9, caged, real depth-N compilers — above noise):**

  | depth | wall | self-calls | clif | .text | vs C-O0 | vs C-O2 |
  |---|--:|--:|--:|--:|--:|--:|
  | 1 (T23 today) | 0.162s | 4 | 5.6KB | 2182B | 0.57× | 2.3× |
  | 2 | 0.120s | 8 | 8.1KB | 2368B | 0.42× | 1.7× |
  | 3 | 0.103s | 16 | 14.6KB | 2721B | 0.36× | 1.5× |

  (C-O0 0.286s, C-O2 0.071s at fib 40.)
- **Depth 2 is the sweet spot:** 1→2 buys 1.35× (2.3×→1.7× C-O2); 2→3 buys only 1.16× (→1.5×) —
  diminishing returns. Already beats C-O0 1.7–2.8× at every depth.
- **The cost is COMPILE-TIME IR, not binary.** `.text` grows ~+25% at depth 3 (negligible);
  clif grows ~2^depth (self-calls 4→8→16) — that's the real cost, and it's why the budget matters.

## What T24 is BEYOND the 12-line spike (the actual tier content — do not ship the spike as the tier)

1. **The body-size budget (the harder half, the real design).** The spike applied depth blind —
   safe for fib (tiny) but a large eligible body at depth 3 explodes IR 2^3×. T24 must gate the
   *effective* depth per function as `min(unrollDepth, budget-allows)`: count the eligible body's
   Term size, and cap or skip depth above a threshold. Design questions for the PROPOSAL: the
   Term-size metric, the threshold value, whether it's "skip entirely above N Terms" or "reduce
   depth proportionally." The budget is the safety floor; `unrollDepth` is the ceiling.
2. **RC-safety re-fired at depth N (not depth 1).** T23 proved RC-vacuity at one level. E2′∧E4
   *should* keep it vacuous at any depth (binder-free stays binder-free across N copies), but that
   is an ARGUMENT — fire it: an RC-carrying-shaped fixture (there is none eligible by the gate, so
   this is really "confirm the gate still excludes them at depth N") + the fib-depth-N flat run
   under the interposer. The depth-N copies must not strand a value.
3. **Self-host fixed point at the shipped depth.** The spike built depth-N compilers and ran fib;
   it did NOT verify clif_B==clif_C at depth 2/3. T24's freeze needs the depth-N compiler to be a
   fixed point on its own output (it will be R1-blind to the feature like T23 — no compiler fn is
   eligible — so the fixed point is the gate-too-loose backstop, and the freeze rests on external
   fixtures + the depth matrix reproduced in-gate).

## `unrollDepth` as a build cap (the user's framing — the reference project-side, not Talma infra)

The eventual home for *setting* the depth is **`cap` (the reference project's build tool)** as a passthrough build
flag — a dev build caps at 0/1 (fast compiles, no IR bloat), a release build sets it higher. This is
NOT a Talma concern: Talma proves the dial exists and what it's worth (this doc); `cap` exposes it
when worth it on the reference project's side. Talma ships `unrollDepth` as a source constant (default 1 or 2 —
the PROPOSAL decides) + the body-size budget as the non-negotiable floor.

## Freeze bar

- Self-host strong fixed point at the shipped depth (gate-too-loose backstop, R1-blind to feature).
- The depth matrix reproduced in-gate (fib win at the shipped depth, caged, machine-quiet, best-of-N).
- Body-size budget fired: a constructed large-eligible-body fixture is NOT unrolled past the budget
  (assert its IR stays bounded) — the budget is the load-bearing safety addition, so its gate is the
  crux, the way E4/the gate-is-live were T23's.
- RC: confirm the gate still excludes binder/heap/drop-param shapes at depth N (byte-identical).
- All inherited 9-24 gates green.

## Honest scoping

- **Small tier, bounded:** the mechanism is spike-proven (~12 LOC); the real content is the
  body-size budget (~10-15 LOC + its gate) and re-firing the freeze bar at depth N. Call it ~30-40
  LOC, RC-safety unchanged (E-gate vacuity holds at any depth).
- **Least goal-urgent of the perf tiers:** T22/T23 closed *gaps* (scalar loop 5×, recursion 3.9×);
  T24 *deepens* an axis already at Rust-parity (fib is 1.0× Rust; T24 improves vs C-O2 only). So it
  is a strong candidate to **bank-and-do-after-polymorphism** rather than be a fourth perf tier
  before the architecture-deciding proof. The spike preserves the evidence; nothing is lost by
  waiting. (User's sequencing call — recorded open, not pre-decided.)
- Spike numbers are best-of-9 at fib(40), above the noise floor; solid trend + sweet-spot, not
  publication-grade (single session).
