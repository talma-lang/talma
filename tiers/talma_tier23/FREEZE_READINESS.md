# T23 freeze-readiness — recursion unrolling (non-tail self-recursion → unroll)

Built, self-hosting, full suite green to completion, both directions of the
RC-under-unrolling fire-test fired by hand. Routing for independent re-fire +
freeze clearance. The cleared shape is `PROPOSAL.md` (with three in-line
corrections marked, §below); this doc is the as-built record.

Parent: `tier22-frozen` @ 2e52d9b. +212 LOC, all in one pre-RC pass (no RC/type/
layout/emit machinery touched). `frozen.clif` 712442 → 732906 bytes (the
unroll-pass defns; the compiler's own emit is byte-unchanged — no compiler fn is
eligible, §5.1). Converged seed installed and self-reproducing.

## What landed

The pass, between `elaborate` and `captureRewriteDefns` (the RC injector), per
the cleared §1b:

- `unrollDefns` / `unrollDefnsGo` — walk Program defns; rewrite each eligible
  defn's body via `inlineSelfCalls`. Non-eligible defns byte-untouched.
- `defnIsUnrollEligible` = E1 ∧ E2′ ∧ E4:
  - **E1** `bodyHasSelfCall` — body has ≥1 self-`TCall`.
  - **E2′** `bodyOnlyEligibleNodes` — WHITELIST: body contains only
    `TLitInt/TVar/TIf/TBuiltin/self-TCall`. (Implemented as a whitelist, ⊆ the
    audit's blacklist — it additionally rejects `TGetField/TFnRef/TCallIndirect/
    TAddrOf/TTailCall*`, so it can only exclude MORE than cleared, never admit.)
  - **E4** `paramsNoDropTracked` — no param is `tyIsDropTracked` (closes the
    param-drop injection site; see the implementer finding below).
- `inlineSelfCalls` — replace each self-`TCall` with `substTerm(origBody,
  params ↦ that call's args)`. One level (`unrollDepth = 1`).
- `substTerm` / `substArgs` — capture-free structural copy with a param→arg
  lookup at `TVar`. No scope tracking / renaming needed (eligible bodies are
  binder-free by E2′).

## Three corrections to the cleared PROPOSAL (surfaced during build)

All three are marked in `PROPOSAL.md` at the point they bear; flagged here so the
auditor re-fires the corrected claims, not the drafts.

1. **(implementer finding, pre-build) E4 added.** The audit's vacuity argument
   named two drop-injection sites — "a `TLet` binding (scope-end) OR a param" —
   and E2′ neutralized only the `TLet` half. `paramDropOwned` (`:4635`, from
   `crwDefns` `:4423`) is the second injector: it runs `placeDeadDrop` over owned
   drop-tracked **params** independently of any `TLet`. A body could pass E2′ yet
   carry a drop-tracked param → the same name-keyed conflation on the duplicated
   dead-path. **E4 (no drop-tracked param) closes it.** fib's `i64` param passes.
   Strict tightening — cannot make anything less safe than cleared. Fired: gate
   24e (drop-tracked-param fixture → byte-identical/excluded).

2. **(positive-fire direction) the static self-call count RISES, not falls.**
   The pre-build draft said unrolling makes "fewer self-`TCall`s." Wrong about the
   STATIC count: one-level unroll replaces each call with a body-copy containing
   the calls again, so fib goes 2→4 static call sites (fewer *dynamic* calls per
   logical level, more *static* sites). Gate 24f asserts child > parent.

3. **(gate-is-live method) forced-gate was vacuous; hand-witness used instead.**
   The draft's "bypass the gate to force mapInc eligible" is vacuous because the
   self-call walkers don't descend `TSwitch` (a second safety layer) — the forced
   build emits byte-SAME mapInc. The faithful backstop is the relay's own method:
   a hand-written `mapinc_naive_unrolled.talma` (recursive sub-value re-matched
   inline) compiled under the CORRECT T23.B — it FIRES, leaking strictly worse
   (malloc 80000→120000, LIVE 60000→80000, gate 24g). This reproduces the relay's
   stranded-branch hazard and proves E2′ is load-bearing.

Plus one harness recalibration (not a PROPOSAL change): T22's inherited
positive-fire/win gates (23e/f/g) were parent-vs-child DELTA gates that fired only
at the T22 boundary. At T23 both P (T22.A) and B (T23.B) loop-convert, so the
delta is gone (return_call 456==456). Recalibrated to ABSOLUTE regression checks:
23e child self-emit has jump back-edges (602); 23f child still has return_call
(456, cross-fn); 23g child scalar sum is a loop. All green.

## Freeze bar — every criterion fired, full suite to completion

Reaches "all checks passed (.clif size: 732906 bytes)", not a halt. Run twice,
deterministic.

- **Strong fixed point** (gate 8) GREEN — `clif_B == clif_C`. R1-SHAPED BLIND to
  the feature (no compiler fn is eligible — every compiler non-tail self-recursion
  carries match-binders, E2′ excludes all). Its role here is the gate-too-loose
  backstop: if E2′∧E4 wrongly admitted a compiler fn and miscompiled it, the child
  would break. It holds → the gate admits nothing it shouldn't. (5) `clif_A ==
  clif_B` SAME, as expected for the blindness.
- **24a** fib eligible: unrolled, exit 0 (fib 38 = 39088169), LIVE 0 (heap-free).
- **24b** fib correctness n=0,1,2,5,15,20 (incl base cases) — semantics preserved.
- **24c** mapInc (RC-carrying, excluded): child emit == parent emit BYTE-IDENTICAL,
  runs exit 0. T23 provably changes nothing about a non-eligible fn.
- **24d** E2′ tightening (bare TTuple in operand, no TLet): excluded, byte-identical.
- **24e** E4 (drop-tracked param, passes E2′): excluded, byte-identical.
- **24f** positive-fire: fib static self-calls parent=2 → child=4 (unroll fired).
- **24g** gate-is-live: naive-unrolled mapInc leaks worse (malloc 80000→120000,
  LIVE 60000→80000) — the excluded shape is genuinely dangerous.
- **24h** fib win: **1.71× on a CONTENDED machine** (firefox ~67% CPU; not quiet).
  Threshold ≥1.4× (conservative, noise-tolerant). Relay's quiet-machine number is
  2.4×. **Re-fire on a quiet machine to confirm.**
- **Inherited 9-23** all GREEN (regression guards; 23e/f/g recalibrated as above).

## The fib emit (one-level unroll, optimal shape)

Child `%fib` (T23): block0 tests `n<2`; block2 tests `n-1 < 2` and either jumps
the base value or makes 2 physical `call fn0` for `fib(n-2),fib(n-3)`; block5
tests `n-2 < 2` similarly; block8 sums. Each original `fib(n-1)`/`fib(n-2)` call
is replaced by an inlined body-copy carrying its own base-case guard → 4 physical
calls cover what was 2, call depth halved. This is exactly gcc-style one-level
unrolling; no redundant work, no stranded value (heap-free).

## For your re-fire (the standing discipline — you fire, don't accept my runs)

- Re-run `talma_tier23/check-step.sh` watched to completion.
- **Re-fire 24h on a quiet machine** (`ps aux --sort=-%cpu` clean; kill firefox) —
  confirm the win is ~2.4×, not my contended 1.71×.
- Re-fire 24g by hand (`mapinc_naive_unrolled.talma` vs `mapinc.talma` under the
  interposer) — confirm the excluded shape leaks worse, the gate-is-live claim.
- Independently confirm E4: that `paramDropOwned` is a real second injection site
  and that without E4 a drop-tracked-param self-recursion would be admitted (the
  finding that tightened the cleared gate).
- Confirm the fixed point is genuinely blind (no compiler fn eligible) — that the
  freeze rests on the external fixtures + positive-fire + non-regression, per §5.1.

At freeze: tag `tier23-frozen` (seed already installed at `talma_tier23/frozen.clif`).
