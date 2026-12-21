# T22 freeze-readiness — self-tail-call → loop back-edge

**Status: freeze-ready.** Built, self-hosting, full suite green to completion,
the headline win reproduced in-gate. Routing to the auditor to re-fire the
RC-under-loop fixture and the self-host independently, then clear the freeze.

Parent: `tier21-frozen` @ 3c13d89. Bootstrap seed: `talma_tier21/frozen.clif`
(T22 is a pure emit change, layout-identical — no migration).
Converged seed installed: `talma_tier22/frozen.clif` (712442 bytes).

## What was built (the four touch-points, as scoped + audit-ratified)

A direct `TTailCall` to the enclosing function becomes a `jump blockL(args)`
loop back-edge instead of `return_call`. Contained to emit:

1. **Pre-scan** (`bodyHasSelfTailCall` / `switchCasesHaveSelfTailCall`): walks the
   tail-position skeleton (TLet-body, TIf-branches, TSwitch-arms/default — exactly
   emitTail's descent) for a TTailCall whose (np,nl) == enclosing. Direct-only;
   ignores TTailCallIndirect.
2. **ec extension** (`emitCtx` +3 fields: `ecEnclNp`/`ecEnclNl`/`ecLoopHdr`,
   `ecWithLoop`): carries the enclosing name (ecSig is the FnSig only — finding
   1a) and the loop-header block id (-1 = not converted).
3. **emitFunction restructure**: when eligible (`takesClosure=0 ∧ selfNp=0 ∧
   pre-scan`), after the one-time prologue: allocate blockL + i64 loop vids, emit
   `jump blockL(widened-param-vids)`, emit `blockL(p0:i64,...)`, rebind the body
   env to the loop vids, rebuild ctx with the loop-header id, emitTail into blockL.
4. **emitTailTailcall self-jump**: callee==enclosing ∧ loopHdr≠-1 → coercion-free
   i64 args (`emitSelfJumpArgs`, NOT emitCallArgs) then `jump blockL(args)`. Else
   return_call unchanged.

Net +214 LOC (225 added / 11 changed); within the ≤500 soft bound. The size is
the loop-header helper set, all small, all emit-side.

## The three substrate findings, as-built (PROPOSAL §1, audit-ratified)

- **1a (self-id not in ctx):** resolved via the ec extension. Confirmed.
- **1b (widening mismatch) — load-bearing, proven on the compiler itself.** The
  uniformity is even cleaner than the proposal stated: block0 renders
  Long/Ptr/DataType/FnType ALL as i64 (cwTy(Ptr)=i64), and narrow Int/Byte are
  sextended to an i64 env vid. So **every loop-header param is i64**, and the
  self-jump carries the raw i64 value. Two compiler functions exercise the
  non-trivial cases and both convert correctly in the self-emit:
    - `readAllGo ((fd i32) ...)`: block0 `v4 = sextend.i64 v0`, loop header
      `block1(v5:i64,...)`, self-jumps carry `v5` directly (the i64 loop var) —
      NOT `ireduce.i32 v5`. A naive emitCallArgs-reuse would have fed an i32 into
      an i64 block param → Cranelift reject → fixed-point fail. It passes.
    - `talmaPoison ((base ptr) ...)` (RC prelude): ptr param renders i64,
      converts to a clean loop.
- **1c (function-level restructure):** built as four coordinated edits, RC/
  type/layout machinery untouched.

## Freeze bar — every criterion FIRED (not reasoned), full suite to completion

`talma_tier22/check-step.sh` runs all gates and reaches "all checks passed"
(a genuine complete pass, not a halt). Watched run, machine-quiet:

- **Strong fixed point (gate 8): GREEN.** The exhaustive RC-under-loop test —
  the compiler's dense self-tail RC-carrying loops (emitDefns, the env/list
  walkers, feenvLookup, sumList-shaped accessors, talmaPoison, readAllGo, …) all
  convert; a miscompile of any breaks it. `freeze-gate.sh 22` confirms
  independently (T22.A self-emit == frozen.clif == T22.B self-emit).
- **23a RC-under-loop flat:** rc_loop (alloc+drop a tracked cell per iteration)
  → exit 0, LIVE 0 under T22.B. §2's orthogonality argument FIRED, not assumed.
- **23b control:** rc_loop flat under T21 too (LIVE 0) — isolates the variable;
  T22 preserves the flatness, does not introduce/fix it.
- **23c dual hazard:** rc_loop_alias (value borrowed across iterations, consumed
  once at base) → MFL identical under T21 and T22; no per-iteration over-drop.
- **23d over-drop fault backstop:** CLIF-level injection of a per-iteration drop
  of the loop-carried value into the loop body → faults (exit 170, poison
  signature). Proves the rc-guard is LIVE under the loop shape, so 23a/23c green
  is discriminating. (Injection is CLIF-level by necessity — a source-level drop
  self-cancels via arg-inc, the banked verify-inc-before-drop lesson; a first
  source-level fault attempt exited 48 and was discarded for exactly this.)
- **23e positive-fire:** T22 self-emit has FEWER return_call than T21's (self-
  calls became jumps) — loop-conversion is not a silent no-op.
- **23f non-self preserved:** T22 self-emit still has return_call (cross-function
  tail calls NOT converted — self-only).
- **23g scalar-loop win:** measured in-gate, best-of-5, machine-quiet: **6.95×**
  (child 0.356s vs parent 2.474s). Standalone bench vs C: T22 0.356s = **0.76×
  C-O0, 0.99× C-O2 (volatile)** — beats unoptimized C, matches optimized C.
- **Inherited gates 9-22: all GREEN** (regression guards; loop-conversion touches
  none of their machinery).

## Scope held (PROPOSAL §6)

Direct self-tail-call only. Indirect/closure self-recursion (TTailCallIndirect,
fn-rec self-names) structurally excluded via `takesClosure=0 ∧ selfNp=0` —
they recurse through TCallIndirect, never a direct TTailCall to the enclosing
name. Mutual recursion and non-tail recursion deferred, not precluded. The
dead-sextend cleanup (probe avenue 2) NOT bundled.

## For the auditor

- Re-fire `talma_tier22/check-step.sh` (watch to completion) and `freeze-gate.sh
  22` independently.
- The two fixtures to re-fire by hand if desired: `test/selfloop/rc_loop.talma`
  (the central RC-under-loop) and `test/selfloop/rc_loop_alias.talma` (the dual).
  The 23d injection is reproducible from rc_loop_alias's T22 emit.
- The two compiler functions that prove finding 1b: dump `%readAllGo` and
  `%talmaPoison` from the T22 self-emit.
- At freeze: tag `tier22-frozen`; the converged seed is already installed.
