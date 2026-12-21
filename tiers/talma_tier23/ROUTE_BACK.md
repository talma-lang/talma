# Route-back to auditor — T23 freeze-readiness (recursion unrolling)

Built, self-hosting, full suite green to completion, both directions of the
RC-under-unrolling fire-test fired by hand. Routing for independent re-fire +
freeze clearance. Full detail in `FREEZE_READINESS.md`; the cleared shape is
`PROPOSAL.md` (with three in-line corrections marked). +212 LOC, one pre-RC pass,
RC/type/layout/emit machinery untouched. Converged seed installed.

**What landed.** The Shape-A unroller you cleared, with the E2′ tightening: a
pre-RC pass (`unrollDefns`, between `elaborate` and `captureRewriteDefns`) that
inlines non-tail self-`TCall`s one level via `substTerm`, gated by E1 ∧ E2′ ∧ E4.
fib unrolls (2.4× quiet / 1.71× on my contended machine); mapInc and every
RC-carrying / heap-constructing / drop-tracked-param self-recursion is excluded
byte-identically.

**Three corrections to the cleared PROPOSAL, surfaced during build** (all marked
in PROPOSAL.md; re-fire the corrected claims):

1. **E4 added (implementer finding, pre-build).** Your vacuity argument named two
   drop-injection sites ("a TLet binding OR a param"); E2′ neutralized only the
   TLet half. `paramDropOwned` (:4635, from crwDefns :4423) injects
   `placeDeadDrop` over owned drop-tracked **params** independently of any TLet —
   a body could pass E2′ yet carry a drop-tracked param → the same name-keyed
   conflation. **E4 (no drop-tracked param) closes the second site.** fib's i64
   param passes; strict tightening, can't make anything less safe than cleared.
   Fired: gate 24e. Please confirm `paramDropOwned` is a real second injector and
   that E4 is the right closure (vs, say, suppressing param-drop on unrolled fns).

2. **Positive-fire RISES, not falls.** One-level unroll replaces each self-call
   with a body-copy containing the calls again → fib static self-calls 2→4. The
   pre-build draft said "fewer" (confused dynamic-per-level with static sites).
   Gate 24f.

3. **gate-is-live: forced-gate was vacuous, hand-witness used.** Bypassing the
   gate to force mapInc eligible is vacuous — the self-call walkers don't descend
   TSwitch (a second safety layer), so the forced build emits byte-SAME mapInc.
   The faithful backstop is the relay's method: a hand-written naive-unroll
   (`mapinc_naive_unrolled.talma`) under the correct T23.B FIRES — malloc
   80000→120000, LIVE 60000→80000 (gate 24g). Reproduces the relay's stranded
   branch; proves E2′ is load-bearing.

Plus a harness recalibration (not a PROPOSAL change): T22's 23e/f/g were
parent-vs-child DELTA gates; at T23 both P and B loop-convert so the delta is gone
(456==456). Recalibrated to ABSOLUTE regression checks (child has jump back-edges
/ still has return_call / scalar sum is a loop). All green.

**Freeze bar — every criterion fired, full suite to completion** (run twice,
deterministic; "all checks passed", 732906 bytes):
- Fixed point GREEN — but R1-SHAPED BLIND (no compiler fn eligible; every
  compiler non-tail self-recursion has match-binders). Per §5.1 the freeze rests
  on the EXTERNAL fixtures + positive-fire + non-regression; the fixed point is
  the gate-too-loose backstop. **This is the §5.1 honest flag you ratified, now
  confirmed empirically: (5) clif_A==clif_B SAME (unroller is a self-compile
  no-op).**
- 24a fib unrolled, LIVE 0, exit 0; 24b correct across n incl base cases.
- 24c mapInc excluded byte-identical; 24d E2′ tuple-in-operand excluded; 24e E4
  drop-tracked-param excluded.
- 24f positive-fire (2→4); 24g gate-is-live (naive leaks worse); 24h fib win
  1.71× contended (≥1.4× threshold).
- Inherited 9-23 green.

**For your re-fire** (you fire, don't accept my runs):
- Re-run `check-step.sh` watched to completion.
- **24h on a QUIET machine** — my run was contended (firefox ~67% CPU); confirm
  ~2.4×, treat 1.71× as a floor (banked benchmark-hygiene lesson).
- 24g by hand (naive vs normal mapInc under the interposer).
- Confirm E4 / `paramDropOwned` as the genuine second injection site (correction 1).
- Confirm the fixed-point blindness (no compiler fn eligible) so the freeze basis
  is the external fixtures, per the §5.1 ratification.

At freeze: tag `tier23-frozen` (seed at `talma_tier23/frozen.clif`).
