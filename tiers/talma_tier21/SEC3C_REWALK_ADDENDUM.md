# R2′ (tier21) PROPOSAL addendum — the §3c′ recognizer re-walk under the A4 tag-read shape

**Scope-audit gate, not a build.** This reopens the R1 recognizer surface (the leak/double-free
surface R1 spent multiple tiers on and the audit re-fired every recognizer), so per the standing
discipline it gets scope-audited before building. Routing the plan; build follows clearance.

## What's broken and the single root cause

The A4 self-hosting milestone (32B, s4==s5) is real, but a full end-to-end suite run (probe with
fail→warn-continue — the tool the process rule now mandates) surfaced **six red gates past the first
failure**, all one root cause:

`isTagGetField` (:4967) is the single matcher all three recognizers compose:
- `isImmediateTagExpr` (:4994) composes it for the pointer branch;
- `scrIsTagReadOnly` (:5013) composes it (drop-placement, T16k site-3);
- the borrow classifier `paramEscapesFix`'s TSwitch arm consults `isImmediateTagExpr`;
- the transmute gate `defnConsumeTransfers` requires the param BORROW-classified
  (`calleeParamEscapes==0`), which flows from `paramEscapesFix`.

`isTagGetField` matches `(TGetField tup 0)` — the **A5** scrutinee shape. Under A4 the match
scrutinee tag-read is `(loadI32 (isub t 4))` (what `tagOf`/`emitTagReadTerm` emit). So `isTagGetField`
returns 0 on every A4 match → every recognizer fails → the cascade:

| gate | symptom | path |
|---|---|---|
| 21a | `list_consume` LIVE=50 (leak) | scrIsTagReadOnly→0 → T16k drop not placed |
| 21c | `churn_consume` LIVE=50000 (leak) | same — the R1 LIVE=50000 signature, returned |
| 20a | transmute doesn't fire (mapId 0 stores) | paramEscapesFix mis-classifies the param non-borrow → defnConsumeTransfers rejects |
| 19a | reconstruct C1′ elision dead | same borrow-classification path |
| 19d | F2 backstop dead | guards a thing no longer recognized |
| 20c | GATE-B backstop dead | same |

**Verified one root:** `ctBodyShape` (the transmute detector) does NOT itself inspect the scrutinee
(it reads Term-node tags via `tagOf`, already A4-correct, and checks arms) — confirmed, consistent
with the R1 audit. So 20a is via the **borrow-gate** path (paramEscapesFix→isTagGetField), not
ctBodyShape. All six reduce to: `isTagGetField` doesn't know the A4 tag-read shape.

## The plan (one piece of work)

Teach `isTagGetField` the A4 shape, gated correctly, exactly — the same §3c′ discipline as R1:

1. **Add an A4 arm to `isTagGetField`** recognizing EXACTLY `(loadI32 (isub (TVar t) 4))` over the
   scrutinee name `t` — the precise shape `emitTagReadTerm`/`tagOf` emit (loadI32 builtin, 1 arg =
   isub builtin, 2 args = TVar-t + TLitInt-4). Keep the A5 `(TGetField t 0)` arm too (gated): under
   A5-read the scrutinee is still getField-0. Gate on the layout the scrutinee was emitted under.
2. **Exact-match, for the R1 reason (the no-UAF boundary).** A wider match classifies a *retaining*
   use of `t` as a borrow → `placeDeadDropPT` drops a live value → double-free. Match only the
   precise loadI32/isub/4-over-t shape; anything else → 0. Same bar R1 held and the audit re-fired.
3. **Layout-gating subtlety (scope-audit this explicitly).** The match-lowering tag-read is
   **emit-side** (compiled into the program, reads that program's cells = the compiler's emit layout).
   So the scrutinee shape in a `crwTerm`/`paramEscapesFix` walk reflects `emitLayout`, and
   `isTagGetField` should recognize the shape matching the layout those Terms were *built* under. In
   the converged A4 compiler emit==read==A4, so a single A4 arm suffices for the freeze; but the
   skew generation (emit=A4, read=A5) is where emit≠read — the recognizers run during the compiler's
   OWN type-check/rewrite of its input, reading Terms it elaborated under its own readLayout. The
   safe scope: `isTagGetField` recognizes BOTH the A5 and A4 shapes unconditionally (a tag-read is a
   tag-read regardless of which layout produced it; both shapes are unambiguous and neither is a
   retaining use). This avoids a gating-direction error and is still exact (two precise shapes, not a
   widened match). **Recommend the unconditional-both-shapes form; flag for the audit.**

## Freeze bar for this work (identical to R1's §3c′ — fired, both directions)

- **Leak arm green under the interposer:** 21a `list_consume` LIVE=0, 21c `churn_consume` LIVE=0
  (the mixed-value mapInc/sumList churn flat). Currently LIVE=50 / 50000.
- **Each backstop FIRES when its recognizer is reverted** (currently dead because the guarded thing
  isn't recognized): 19d (F2-dropped → worker UAF exit 134), 20c (GATE-B-dropped → shared UAF 134),
  and the R1 leak backstops (revert the isTagGetField A4 arm → churn leaks again).
- **Transmute fires** (20a): mapId in-place stores, reuse win restored.
- **Reconstruct elision fires** (19a). **Full suite green end-to-end** (the process rule: run to
  completion, no "green through N").

## 15a — held, not edited green (your call, recorded)

`be_elided` does `(getField b 0)` on a `Box (Mk (x i64))`, expecting exit 0 — encodes A5 semantics
where `getField b 0` reads the tag (=0). Under A4 `getField b 0` reads field x (=7). **The structural
point of 15a (inc-count=0, borrow elision holds) STILL PASSES under A4** (verified). So 15a is a
fixture-layout-assumption, NOT a masked bug. Disposition (your call): update the fixture to A4
semantics (mechanical), AND record the user-contract finding in the freeze doc — **raw `getField N`
on an ADT is layout-dependent; under A4 `getField b 0` is field 0, not the tag. It reaches under the
accessor/match abstraction (the supported, layout-correct interfaces), so any user program doing it
shifts.** This is the ONLY fixture-fix; the six recognizer gates are real bugs, fixed by the plan.

## Process correction banked

No gate-status claim without a full end-to-end suite run. The suite halts on first failure; "green
through N, rest are fixtures" is unknowable past the first red gate — 15a halted it and six real
regressions hid behind it. The probe-with-warn-continue (build, run to completion, characterize) is
the standing tool. This rule alone prevents the detour this episode took.

Route back for the build clearance on the §3c′ re-walk (recommend the unconditional-both-shapes
`isTagGetField`); then build; then the auditor re-fires the backstops both directions.
