# Route-back to auditor — T22 freeze-readiness (self-tail-call → loop)

Built, self-hosting, full suite green to completion, the headline win
reproduced in-gate. Routing for independent re-fire + freeze clearance. Full
detail in `FREEZE_READINESS.md`; the PROPOSAL (`PROPOSAL.md`) is the cleared
shape.

**What landed.** The four touch-points you ratified: pre-scan
(`bodyHasSelfTailCall`), ec-extension (`ecEnclNp`/`ecEnclNl`/`ecLoopHdr` +
`ecWithLoop`), emitFunction loop-header restructure, emitTailTailcall self-jump
(coercion-free i64). +214 LOC, all emit-side, RC/type/layout machinery
untouched. `tier22/frozen.clif` (converged seed) installed.

**Finding 1b paid off exactly where you said the probe-can't-see / self-host-can
boundary exists.** Two compiler functions exercise the non-trivial widening case
and both convert correctly in the self-emit:
- `readAllGo ((fd i32) ...)`: block0 sextends `v0` → `v4`, loop header is i64,
  and the self-jumps carry `v5` (the i64 loop var) **directly** — not
  `ireduce.i32 v5`. The naive emitCallArgs-reuse would have fed an i32 into an
  i64 block param and broken the fixed point. It passes.
- `talmaPoison ((base ptr) ...)`: ptr param → i64 loop, clean.

A clarifying simplification surfaced during the build: the loop-header params are
**uniformly i64** (cwTy(Ptr)=i64, so block0 already renders Long/Ptr/DataType/
FnType as i64; only narrow Int/Byte sextend to an i64 env vid). So the self-jump
is always coercion-free i64 — even cleaner than the proposal's per-type framing.

**Freeze bar — every criterion fired, full suite to completion** (reaches "all
checks passed", not a halt):
- Strong fixed point GREEN — the exhaustive RC-under-loop test (every dense
  self-tail RC loop in the compiler converts). `freeze-gate.sh 22` confirms
  independently.
- 23a RC-under-loop flat (rc_loop, LIVE 0) — §2's orthogonality argument FIRED.
- 23b control: rc_loop flat under T21 too — isolates the variable.
- 23c dual hazard: rc_loop_alias MFL identical T21/T22 — no per-iteration drop.
- 23d over-drop fault backstop: CLIF-level injection faults (exit 170, poison).
  Note the discipline catch: my first fault fixture was source-level and exited
  48 — the arg-inc self-cancellation from `verify-inc-before-drop`. Discarded it,
  moved to CLIF-level injection (bypasses the Term RC machinery), which faults
  correctly. The lesson held.
- 23e positive-fire / 23f non-self-preserved: conversion is real and self-only.
- 23g scalar-loop win: **6.95×** in-gate (0.356s vs 2.474s); standalone 0.76×
  C-O0, 0.99× C-O2 — beats unoptimized C, matches optimized C. The probe number,
  confirmed on the shipped compiler.
- Inherited gates 9-22 all green.

**For your re-fire** (the standing discipline — you fire, don't accept my runs):
re-run `talma_tier22/check-step.sh` watched to completion and `freeze-gate.sh
22`; re-fire `test/selfloop/rc_loop.talma` and `rc_loop_alias.talma` by hand if
you want; the 23d injection is reproducible from rc_loop_alias's T22 emit; dump
`%readAllGo` and `%talmaPoison` from the self-emit to see finding 1b. At freeze:
tag `tier22-frozen` (seed already installed).
