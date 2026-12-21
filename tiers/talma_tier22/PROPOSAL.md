# T22 proposal — self-tail-call → loop back-edge (scalar-loop perf)

Staged for substrate audit. **No emit change is made until the audit clears this.**
Parent: `tier21-frozen` @ 3c13d89 (32B byte-exact Fungal cell, value-rep arc closed).
Builds on `talma_tier21/src/compiler.talma` (8605 LOC).

This is a standalone performance tier, NOT part of an arc. One feature: a
self-recursive *direct* tail call (`return_call` to the enclosing function) is
semantically a loop; lower it to a `jump` back-edge so it reuses the frame and
exposes the body to Cranelift's intra-function mid-end. The probe
(`talma_tier21/SCALAR_LOOP_PERF_AVENUES.md`) measured the win at 6.9× (2.48s →
0.357s, C-O2 parity) on a hand-converted scalar loop. The probe is decisive on
*that the lever works*; this tier's risk is entirely *self-host correctness
across the compiler's own RC-carrying self-tail-recursive functions*, plus three
substrate details the all-i64 probe could not surface (§2).

---

## 0. The claim, and what the probe does / does not establish

**Claim.** For a tail call whose callee is the *enclosing* function, emitting a
`jump` to a loop-header block carrying the new argument values is semantically
identical to the current `return_call` (a tail call reuses the frame; a loop
back-edge reuses the frame; both rebind the parameters and re-enter the body),
and is faster because it drops the call/return marshalling and lets Cranelift's
egraph optimize a real intra-function loop.

**The probe established** (hand-edited CLIF, assembled, run caged, best-of-5):
the `block0(params) → jump blockL(params); blockL: <body>; jump blockL(newargs)`
shape is accepted by Cranelift, the prologue-stays-in-block0 structure keeps
one-time setup out of the loop, and the speedup is real and large (6.9×, C-O2
parity). That was ONE function, all-i64, no RC.

**The probe did NOT establish** (this tier's actual work):
- correctness across the compiler's own self-tail-recursive functions, *many
  RC-carrying* — the self-host fixed point is the gate (§5, and unlike R1 this
  gate is genuinely discriminating, §5.1);
- that a value drop-tracked *across* loop iterations stays balanced under
  repetition (the RC-under-loop fire-test, §4 — fired, not reasoned);
- the two emit-mechanics details an all-i64 probe structurally cannot reach: the
  enclosing-function identity is not where the relay assumed, and narrow params
  introduce a widening mismatch (§2).

---

## 1. The three substrate findings (verified against source 2026-06-10)

The relay framed the change as "one additive branch in `emitTailTailcall`,
detection local via `ctx`/`ecSig`." Reading the source, the *shape* of the relay
is right and the win is real, but the *location* needs correcting — the
audit-time-underspecifies-emit-mechanics pattern the closures arc logged
(T11/T12/T13). Three findings, each verified at a cited line:

### 1a. Self-detection is NOT local to `ctx` — `ecSig` is the signature, not the identity.

`emitCtx` (`:6925`) builds `ec` as `(tuple sig unit fns data feenv paramSigs
capturesTable closureVid vt)`; `ecSig` (`:6928`) returns slot 0 = the **FnSig**.
A FnSig carries params/ret/conv — **not the function's name**. The `TTailCall`
node carries the *callee* `(np, nl)` (`:7685-7686`). To decide "this tail call
targets the enclosing function" I must compare the callee `(np, nl)` against the
*enclosing* `(np, nl)`, and the enclosing name is bound in `emitFunction`
(`:8306-8307`), not reachable from `ec`. So self-detection requires threading the
enclosing `(np, nl)` into `ec` (or deciding in `emitFunction` and passing down).
The relay's "already in scope via ctx/ecSig" is not accurate; the fix is a
one-field `ec` extension, cheap, but it is a real plumbing change, not a local
read.

### 1b. The arg-coercion / param-widening mismatch (the all-i64 probe could not see this).

`emitCallArgs` (`:7360`) coerces each emitted arg to the **declared narrow param
type** via `cwiCoerceFromI64` (`:7002`): an `Int` param arg becomes
`ireduce.i32`, a `Byte` arg `ireduce.i8`. But block0 binds **widened** vids: a
narrow param is `sextend.i64`'d in the prologue (`cwWritePrologue :8282`) and the
body env binds the *widened i64* vid (`bindParamVidsGo :8163-8166`). The
loop-carried variables are therefore i64. A back-edge `jump blockL(...)` whose
block params are i64 must carry **i64** argument vids — feeding `emitCallArgs`'s
*ireduced narrow* vids would be an `i32`/`i8`-into-`i64`-block-param type
mismatch and Cranelift would reject the CLIF.

`%sum` (the probe) has only i64 params, so `cwiCoerceFromI64` is the identity
(`:7004-7005`) and the mismatch is invisible. **The fix:** the self-jump path
emits its arguments *without* the narrow coercion — emit each arg value as a
plain i64 (the body always works in widened i64), then `jump
blockL(i64-vids...)`. This is a distinct arg-emit path from `emitCallArgs`, not a
reuse of it. (The non-self path is byte-unchanged: it keeps `emitCallArgs` +
`return_call`.)

**This is load-bearing for self-host, not hypothetical — confirmed in the
compiler's own emitted CLIF.** The compiler has exactly one narrow-param
self-tail-recursive function: `readAllGo ((fd i32) ...)` (`:8527`). Its T21 emit
(verified by building T21.A from `frozen.clif` and dumping the self-emit) is:

```
function %readAllGo(i32, i64, i64, i64) -> i64 tail {
block0(v0: i32, ...):
    v4 = sextend.i64 v0        ; fd widened to i64; body works in v4
    ...
block3:
    v21 = ireduce.i32 v4       ; re-narrowed to match the i32 callee sig
    return_call fn3(v21, v19, v18, v14)
block4:
    v22 = ireduce.i32 v4
    return_call fn3(v22, v1, v2, v14)
```

A `blockL` carrying the loop variable as i64 (= `v4`) requires the self-jump to
pass `v4` directly: `jump blockL(v4, ...)`. A naive `emitCallArgs`-reuse would
emit `jump blockL(v21, ...)` with `v21: i32` into an i64 block param — Cranelift
rejects it, and the **self-host fixed point fails**. So the §3.3 coercion-free
i64 self-jump is required for the gate to pass; this finding is exercised by the
compiler on itself.

### 1c. It is a function-level restructure, not solely an `emitTailTailcall` branch.

The loop-header block must open *before* the body and *after* the one-time
prologue. That is `emitFunction`'s territory (`:8434-8438`: `cwWriteBlock0` →
`cwWritePrologue` → `emitTail ... body`). So the change has four touch-points,
not one:
- **emitFunction** (`:8434-8438`): after the prologue, if the body contains a
  self-direct-tail-call (pre-scan, §3.1), allocate a fresh loop-header block
  `blockL`, emit `jump blockL(widened-param-vids)`, emit the `blockL(...)` header
  declaring the loop-carried params, then `emitTail` the body into `blockL`;
- **ec extension** (`:6925`): carry the enclosing `(np, nl)` and the loop-header
  block id (or -1 sentinel when this function is not loop-converted);
- **emitTailTailcall** (`:7684`): if the callee `(np,nl)` equals the enclosing
  `(np,nl)` *and* the loop-header id is not -1, emit the coercion-free `jump
  blockL(args)` (§1b) instead of `return_call`;
- **a body pre-scan** (§3.1) to decide whether this function gets a loop header
  at all (so non-self-recursive functions are byte-unchanged).

None of these touch the RC model, the type checker, the layout, or any other
call path. It is contained to emit. But it is four coordinated edits, and the
audit should hold the framing at "function-level emit restructure," not "local
branch."

---

## 2. Why this is RC-orthogonal at the value level (the relay's analysis, re-verified)

The relay's soundness argument, checked against source: RC inc/drop is injected
at the **Term** level (`crwDefns`/`crwTerm`), before emit — confirmed, emit is
type-free and `emitCallArgs` does no inc (`:7360`, no `talmaIncRc` call). So the
RC ops in a tail-recursive body are already Term nodes positioned *in the loop
body*. Loop-conversion changes only the final control-flow instruction of the
self-tail-call (`return_call` → `jump`); it does not move, add, or remove any
body instruction. The loop body — including its injected inc/drop Term nodes —
emits **identically** under both paths; each iteration runs exactly the RC ops it
runs today under `return_call`. There is no "RC prologue re-runs per iteration"
hazard from the *RC injection*, because that injection is in the body, which
repeats correctly by construction.

The one-time setup that must stay out of the loop is **emit-time function
setup** — block0 param binding, the sextend prologue, and the `__closure: Ptr`
param for closures. The `block0 → jump blockL` structure keeps all of that in
block0, *before* the back-edge target. This is exactly what the probe confirmed
structurally and what §1c's restructure preserves: the loop-header opens *after*
`cwWritePrologue`.

**This is an argument, and §4 fires it.** §1 of the value-rep arc's discipline
(verify against a fired instrument, never a source hand-test) governs here: the
analysis says the RC ops repeat correctly; the §4 fixture *proves* it under the
malloc/free interposer. If the fixture leaks or double-frees, the analysis missed
something and we surface it, not patch around it.

---

## 3. The mechanism

### 3.1 The pre-scan (decides loop-header eligibility)

A function gets a loop header iff its body (in tail position) contains at least
one `TTailCall` whose `(np, nl)` equals the enclosing `(np, nl)`. A pre-scan
walks the tail-position skeleton (the same shape `emitTail` descends:
`TLet`-body, `TIf`-branches, `TSwitch`-arms/default — the positions where a
`TTailCall` can legally sit) and returns 1 if any self-`TTailCall` is found, else
0. Functions with no self-tail-call (the vast majority) are byte-identical to
T21 — block0 flows straight into the body as today.

The pre-scan ignores `TTailCallIndirect` (§6, direct-only) and ignores
`TTailCall`s to *other* functions (those stay `return_call`).

### 3.2 emitFunction restructure (when pre-scan = 1)

```
block0(v0: t0, ...):                 ; one-time: param decls
    <sextend prologue>               ; one-time: narrow→i64 widening
    jump blockL(w0, w1, ...)         ; w_i = widened (i64) param vid for param i
blockL(p0: i64, p1: i64, ...):       ; loop header; p_i are fresh i64 vids
    <body emitted with env rebound: param name -> p_i>
```

The body's env must bind each parameter name to the *loop-header* vid `p_i`
(not the original widened vid `w_i`), so that a self-jump's new values flow into
the next iteration. `w_i` is used only for the initial `jump blockL(w...)` from
block0.

### 3.3 emitTailTailcall self-jump (when callee == enclosing && loop-header present)

Emit each argument as a plain i64 value (coercion-free, §1b), then `jump
blockL(a0, a1, ...)`. No `return_call`, no arg marshalling, no narrow ireduce.
The arg count and order match the loop-header params 1:1 (same as the function's
param list — a self-call has the same arity).

The non-self and indirect paths are untouched.

---

## 4. The RC-under-loop fire-test (the freeze crux — FIRED, not assumed)

§2's orthogonality argument is fired with a fixture that does exactly the thing
the analysis claims is safe: a **self-direct-tail-recursive function that carries
a drop-tracked value across iterations, allocating per-iteration and letting the
value die per-iteration.** Run the built binary under the same inline
malloc/free interposer `check-step.sh` already uses (the `mc.so` LD_PRELOAD that
prints `MFL malloc free live`):

- **Pass:** `LIVE = 0` (flat — every per-iteration allocation is freed; no
  per-iteration leak) AND exit 0 (no exit-134 rc-guard dec-below-zero, i.e. no
  double-free).
- **Fail (leak):** `LIVE` grows with iteration count → the per-iteration drop
  stopped firing under loop-conversion (the body's RC ops did not repeat as the
  analysis claims). Surface it.
- **Fail (double-free):** exit 134 → the body's drop ran more often than its inc
  under repetition. Surface it.

Fixture (`test/selfloop/rc_loop.talma`, §8): a list-consuming tail loop that
builds and immediately consumes a per-iteration cell, drop-tracked, over N
iterations. The control is the *same fixture compiled under T21* (return_call):
it must already be flat — if T21 leaks it, the fixture is wrong (it must isolate
the loop-conversion variable, not a pre-existing leak). So the gate is
**T22-built rc_loop flat AND T21-built rc_loop flat** (loop-conversion preserves
the flatness, it does not introduce or fix a leak).

A second fixture (`rc_loop_alias.talma`) carries a value that is *aliased and
retained* across one iteration then dropped, to catch an over-eager drop under
repetition (the dual hazard) — must be flat and exit 0, and a fault-injected
variant (drop the retained value) must die exit 134, pinning the guard as live.

---

## 5. Freeze bar (§4.2 — measured, fired, full-suite)

All of these are gates in `talma_tier22/check-step.sh`, run to completion (no
"green through N" claim behind a halt-on-first-fail — the banked process rule):

1. **Self-host strong fixed point** (the backstop). `clif_B == clif_C`. The
   compiler is full of self-tail-recursive RC-carrying functions; if
   loop-conversion miscompiles any of them, self-compile breaks. §5.1.
2. **RC-under-loop fixture flat** (§4): `rc_loop` LIVE=0 exit 0 under T22 *and*
   under T21 (isolates the variable); `rc_loop_alias` flat exit 0; the
   fault-injected alias variant exit 134 (guard-is-live backstop).
3. **Positive-fire gate** (loop-conversion is not a silent no-op): T22's
   self-emit contains `jump blockL` back-edges where T21's contained
   `return_call` to the same function — assert ≥1 self-`return_call` in T21's
   self-emit became a `jump` in T22's (a CLIF-diff count, the §5.1 discriminator
   made observable).
4. **Scalar-loop win reproduced** (the headline): the W3-shape (or equivalent
   `test/selfloop/scalar_sum.talma`) shows ~6.9× / C-O2 parity post-conversion —
   measured caged (hard `ulimit -v`), machine-quiet-checked (`ps aux
   --sort=-%cpu` clean before timing), best-of-N.
5. **Non-self tail calls unchanged**: a fixture with a tail call to a *different*
   ccTail function still emits `return_call` (not converted) — and the self-emit
   CLIF still contains `return_call` for the compiler's genuine cross-function
   tail calls (loop-conversion is self-only).
6. **All standing gates green**: every inherited R1/T15-T18 gate
   (fixed-point, leak/UAF backstops, poison/dec-below-zero) stays green —
   loop-conversion touches none of their machinery, so any red is a regression.

### 5.1 Why the self-host gate is genuinely discriminating here (unlike R1)

R1's meta-finding: the fixed point was *blind* to R1's feature because no
compiler type was immediate-eligible, so 100% of the hazard lived on external
fixtures. **T22 is the opposite.** The compiler is densely self-tail-recursive
(`emitDefns`, `bindParamVidsGo`, `collectParamSigsGo`, the list/env walkers,
`feenvLookup`, `eenvLookup`, … — dozens of self-tail loops, many threading
DataType/RC-tracked values). Every one of them is loop-converted under T22.A. If
loop-conversion miscompiles the RC accounting or the loop-carried-variable
plumbing of any of them, the child compiler produces wrong output and the fixed
point breaks. So here the strong fixed point *is* the primary RC-under-loop test
at scale — gate (2)'s fixture is the *minimal isolating* witness, but the
self-host is the *exhaustive* one. This is the inverse of R1 and worth the audit
noting: T22's freeze is carried by the fixed point, with the fixtures as the
named-shape backstops.

---

## 6. Scope boundaries

ONE feature: self-**direct**-tail-call (`TTailCall` to the enclosing fn) → loop
back-edge. Explicitly OUT:

- **Indirect / closure self-recursion** (`TTailCallIndirect` →
  `return_call_indirect`, and T14a `fn-rec` self-names which recurse via
  `TCallIndirect`): a variable-bound callee cannot be statically known to be the
  enclosing function. **Direct-only.** Concretely the gate is `callee (np,nl) ==
  enclosing (np,nl) AND takesClosure == 0` — a `takesClosure=1` lifted lambda
  recurses through its closure value (indirect) and is never a direct
  `TTailCall` to itself, so it is structurally excluded; stating the
  `takesClosure=0` half makes the exclusion explicit rather than incidental.
- **Mutual recursion** (A→B→A): harder (needs cross-function loop fusion or a
  dispatch loop); deferred.
- **Non-tail self-recursion** (fib): that is the unrolling/inlining lever
  (different tier, blocked on the upstream Cranelift namespace fix per the
  baseline) — NOT this.
- **The dead-`sextend` cleanup** (avenue 2 in the probe doc: `icmp → brif`
  directly, dropping the widening of the i8 compare result): a separate trivial
  emit cleanup, independent, NOT bundled here. One feature per tier.

---

## 7. Firm vs extrapolated

**Firm (verified against source or the probe):** the win and the Cranelift-shape
acceptance (probe, measured); the four substrate touch-points and their line
numbers (§1, read); the RC-orthogonality-at-the-value-level argument (§2, Term-
level injection confirmed, `emitCallArgs` does no inc); the direct-only boundary
(`TTailCall` carries a static name, `TTailCallIndirect` does not).

**Extrapolated (the audit + the fires settle):** that *every* compiler self-tail
loop converts soundly (extrapolated from the orthogonality argument; the §5.1
self-host fixed point is what actually proves it — that is why it is the gate,
not a reasoned claim); that no self-tail-recursive function in the compiler
carries a loop-variable plumbing shape the §3.2 env-rebinding mishandles (the
fixed point catches it if so); the exact magnitude of the self-compile win (the
scalar fixture measures a clean case; the compiler's own loops are not tight
scalar loops, so the self-compile-time effect is unmeasured and not claimed).

**Asks of the audit:**
1. Ratify (or correct) the §1 relocation of self-detection and the §1b
   widening-mismatch finding — these are the substrate corrections to the relay;
   re-verify them at the cited lines.
2. Independently re-fire the §4 RC-under-loop fixture (the discipline: the
   auditor re-fires, does not accept the implementer's run).
3. Confirm the §6 direct-only + `takesClosure=0` gate is the right exclusion
   (option-preservation: it does not preclude a later mutual-recursion or
   indirect-self tier).
4. Confirm the §3.2 env-rebinding (param name → loop-header vid `p_i`, with `w_i`
   used only for the initial jump) is the correct loop-carried-variable shape.
