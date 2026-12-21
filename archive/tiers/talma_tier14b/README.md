# talma_tier14b — C2 / TCO through variable callees (closes closures arc)

T14b is the **sixth and closing tier of the closures arc**
(DESIGN.md §13; ARC-PROPOSAL.md §2.B; T14 PROPOSAL substrate
finding 2026-05-22; T14b PROPOSAL substrate-honest reframe
2026-05-23). It promotes a `TCallIndirect` in tail position
to `return_call_indirect` when the four-condition rule holds:
caller `ccTail`, callee `ccTail`, callee non-noreturn,
tail-position implicit from `emitTail` dispatch. Closes the
C2 carry-forward T13 deferred and T14a's recursive self-call
exercises.

> **Status:** frozen.

The closures arc's final shape:

- T11 indirect-call refinement (substrate-only)
- T12 lambda-as-introducer (no capture)
- T13 closure capture
- T14a L1 self-name binder for recursive lambdas
- **T14b** C2 / TCO through variable callees — closes the arc

**Five tiers**, not the 4-tier or 7-tier shapes the audit
considered along the way. See "Arc-shape provenance" below
for the messier honest version.

## What landed

### Helper extraction: `emitReturnCallIndirectShape`

Per E-2 audit-resolution: the post-`recoverIndirectCallSig`
body of T13's `emitTailTailcallIndirect` (the closure-extract
+ closure-pointer-prepend + `return_call_indirect` emit
sequence) extracted into a shared helper. Two callers
post-T14b:

- `emitTailTailcallIndirect` for IR-level TTailCallIndirect
  (T11's bufGrowCap by-name dogfood path, where elab knew
  the FnSig at elab time and made the four-condition check
  via `callOrTailcallIndirect`).
- `emitTailCallIndirect`'s C2 branch for IR-level
  TCallIndirect-in-tail-position when the four conditions
  hold at emit time (TVar callees: lambda parameters,
  self-name binders from T14a's `fn-rec`).

The shared `return_call_indirect` shape lives in one place;
the two emit sites differ only in their dispatch decision.

### Four-condition check at emit

The four-condition rule for tail-call promotion is now
encoded in three places — all at the same call-shape
decision level:

- `callOrTailcall` (line 2659) — direct-call elab decision
  for TCall vs TTailCall.
- `callOrTailcallIndirect` (line 2638) — TFnRef-callee
  indirect-call elab decision for TCallIndirect vs
  TTailCallIndirect.
- **T14b new**: `emitTailCallIndirect`'s C2 branch — TVar-callee
  indirect-call emit-time promotion of TCallIndirect (in tail
  position) to the `return_call_indirect` shape. The check
  uses the same conditions read from existing emit-time state:
  - **(1)** Tail-position implicit from `emitTail` dispatch.
  - **(2)** Caller `ccTail` via `fnSigConv (ecSig ctx)`.
  - **(3)** Callee `ccTail` via `fnSigConv csig` from
    `recoverIndirectCallSig`.
  - **(4)** Callee non-noreturn via
    `typeToEmitTag (fnSigRet csig)`.

When all hold, dispatch to the helper; else fall through to
the existing call-and-return + noreturn-trap path.

### No new IR, no elab change, no typeCheck change

T14b's substrate footprint is bounded:

- No new Term variant. `TCallIndirect` and `TTailCallIndirect`
  shapes are unchanged.
- No new keyword. No new error string.
- No `elabCallIndirectVar` change. C1 (always emit
  `TCallIndirect`) stays at elab; the promotion happens at
  emit.
- No `tcCallIndirect` change. typeCheck still validates
  TCallIndirect with `isTail=0` and TTailCallIndirect with
  `isTail=1`; the new emit-side promotion of TCallIndirect
  doesn't bypass typeCheck (it doesn't change what typeCheck
  rejects).
- No new ctx field. `ecSig ctx` already carries the caller's
  FnSig.

The substrate finding pre-implementation: `recoverIndirectCallSig`
(T12's E2 + 2026-05-20 mid-implementation finding) already
provides the callee FnSig at emit time for both TFnRef and
TVar callees. T14a extended it with self-name → (sigIdx, sig)
in feenv. T14b's four-condition check just reads the
recovered FnSig's conv and ret. No elab-time scope-with-types
extension was needed; no post-typeCheck IR-rewrite pass was
needed.

### D-c2-source dogfood at main

Per PROPOSAL §8.2, replacing T14a's D-y site at the same
position: a tail-recursive lambda capturing a let-bound
value.

```
(let depth 42
  (let _c2Sum (applyI64Fn (fn-rec sumAcc ((acc i64)) i64
                              (if (icmpEq acc depth)
                                  acc
                                  (sumAcc (iadd acc 1))))
                            0)
    ...))
```

The recursive call `(sumAcc (iadd acc 1))` is in **tail
position** (it's the else-arm of the if; the if is the
lambda body's tail). The callee `sumAcc` is a TVar (the
self-name binding from T14a's `fn-rec`, eenv-bound to
`closureVid` per R-a). All four conditions hold at the
emit site:

- Tail position: yes (`emitTail` dispatched here).
- Caller conv: lifted lambda has `ccTail`.
- Callee conv: T14a's `elabLambdaRec` builds `(fnSig params
  ret (ccTail))`.
- Return type: `i64` ≠ noreturn.

Under T14b: emits `return_call_indirect`. Frame reused.

The depth value (42) is chosen so the byte-content emitted
in the .clif is distinct from any plausible coincidence —
T14a's D-y site used `limit=7` → 28; T14b's D-c2-source uses
`depth=42` → 42 (returned, then discarded into `_c2Sum`).
The freeze observable for D-c2-source is the .clif
fixed-point: T14b's frozen.clif contains
`return_call_indirect` at this site where T14a's would have
contained `call_indirect → return v`.

### D-c2-test deep-recursion discriminator

Per PROPOSAL §8.2 D-c2-test: a standalone test program at
`test/golden/deep_tail.talma` running a tail-recursive lambda
at depth 1M.

```
(let depth 1000000
  (let result (applyI64Fn (fn-rec loop ((n i64)) i64
                              (if (icmpEq n 0)
                                  depth
                                  (loop (isub n 1))))
                            depth)
    (exit result)))
```

Discrimination at the freeze observable:

- Under T14b.A binary: succeeds, exit 64 (= 1_000_000 mod
  256). The recursive call runs in O(1) stack via
  `return_call_indirect`.
- Under T14a.A binary: SIGSEGVs, exit 139 (= 128 + 11). The
  recursive call uses the C1 `call_indirect → return` shape;
  the function frame is preserved across every recursion
  step; at depth 1M the stack overflows.

This is the empirical discriminator — modest-depth in-source
recursion (D-c2-source at depth 42) cannot distinguish "C2
fires" from "C1 only" because both succeed at modest depth.
D-c2-test forces the discrimination by reaching depth where
C1 stack-overflows.

The freeze gate's standard smoke tests (factorial, hello)
don't verify D-c2-test — it's a separate observable run
post-freeze. The implementer verified the discrimination
empirically: T14b.A → exit 64 (success); T14a.A → exit 139
(SIGSEGV).

## Arc-shape provenance — preserved messy

Per `feedback-retroactive-coherence`: the closures arc's
shape went through three substrate reframes worth preserving
in the historical record honestly.

**Reframe 1 (ARC-PROPOSAL, ~2026-05-15).** The closures arc
was anticipated as a 4-tier sequence: T11 indirect-call
refinement → T12 lambda introducer → T13 capture → T14 bulk
dogfood per ARC-PROPOSAL §2.A's "elab\* family threadings
become closures over the shared environment" vision.

**Reframe 2 (T14 PROPOSAL substrate audit, 2026-05-22).**
The audit surfaced that ARC-PROPOSAL §2.A's vision was
specifically *value-level* — converting each elab\* helper
into a closure value let-bound in `elaborate`'s body,
capturing `(fns data vt)`. That shape preconditioned L1
(self-name binder for recursive lambdas) AND a
mutual-recursion mechanism (letrec or knot-tying) AND C2
(TCO through variable callees) before the migration could
land. The arc grew from 4 tiers to 7: T14a (L1) → T14b
(letrec) → T14c (C2) → T14d (M-A migration). T14a froze
in this framing.

**Reframe 3 (T14b PROPOSAL substrate audit, 2026-05-23).**
The audit surfaced that step 2's "value-level migration is
required" premise was itself substrate-conditional. With
Fungal-side substrate verification (no `letrec`, no
`let rec`, anonymous lambdas only — `simple_lexer.rs:16-39`
and `ast_definitions.rs`) and T14a.A's substrate in hand,
the bulk migration's option-space includes (α) module-level
cross-referencing, which is Talma's pre-T14a shape and has
carried 14 tiers without preconditioning letrec at all.
Per `project-talma-fungal-coupling`: default to alignment
with Fungal's discipline (minimum vocabulary, implicit
mechanics over keywords) unless tier-substrate genuinely
forces it. The "letrec is required" finding doesn't hold
against the corrected substrate read.

The arc's final shape is **5 tiers**: T11/T12/T13/T14a/T14b.
The bulk-dogfood / value-level-migration question
(originally T14, then T14d under the 7-tier framing) is
deferred to a future arc with no substrate predetermination
per `feedback-no-skipping-ahead`. The arc's ergonomic
motivation (compiler.talma's recursive-helper-heavy
threadings) stays as a question; the surface route to that
ergonomic shift will be substrate-decided when it surfaces.

Per `feedback-decisions-against-current-state`: each reframe
is a new decision against new conditions, not a reversal.
The 4-tier framing was right against ARC-PROPOSAL conditions
(no closure-capture substrate to verify against). The 7-tier
framing was right against post-T13 conditions (capture
substrate in hand; value-level-migration premise un-verified).
The 5-tier framing is right against post-T14a conditions
(Fungal-side substrate verified; value-level-migration
premise's substrate-conditionality surfaced).

## What it does NOT change

- IR shape. `TCallIndirect` and `TTailCallIndirect`
  unchanged.
- Surface. No new keyword; no new form.
- Elab. `elabCallIndirectVar` keeps emitting
  `TCallIndirect` (per existing C1).
- typeCheck. Stays as validation, not transformation.
- Closure-record representation. T13's R1 (uniform
  closure-record under `__closure` synthesis) stays; the
  C2 promotion uses the same closure-extract +
  closure-pointer-prepend pattern at the call site.
- Bulk migration. The elab\* family stays as module-level
  recursive defns; no value-level conversion.

## Caller invariants

- T13's R1 uniform closure-record representation carries
  through. The C2 promotion's `vCallee` is the closure
  pointer; slot 0 load recovers `vFnPtr`; closure pointer
  is prepended as the synthetic `__closure` first arg.
  Identical mechanics to T13's existing TCallIndirect emit.
- T14a's `(sigIdxSelf, sig)` feenv binding carries through.
  Self-recursive TVar callees in tail position now promote
  to `return_call_indirect` with the same sigref the C1
  path would have used.
- The `cwiCoerceFromI64` / `cwAnyTy` reroute invariant from
  T10b2a is preserved — the C2 path emits the same arg
  coercion sequence as the C1 path (via shared
  `emitCallArgs`).
- T13's P2 emit-time `__closure` synthesis is unchanged.
  The C2 promotion doesn't affect lifted-defn block0
  declarations; it changes only the call-site instruction
  shape.

## Bridge

T14b is **bridge-free** (the third bridge-free closures-arc
tier; T11 was bridge-free, T12 / T13 / T14a each had a
bridge).

T14a.A's parser, elab, typeCheck, and emit all handle T14b's
source. The only substrate change is inside an existing emit
defn (`emitTailCallIndirect`) plus an extracted helper
(`emitReturnCallIndirectShape`). No new keyword, no new IR
node, no new ctx field. T14a.A → T14b.A is a single-step
build.

The historical build path (recorded for posterity, not
re-run at every freeze):

```
T14a.A binary
    │
    │ compiles ../talma_tier14b/src/compiler.talma
    │ (T14a.A's emit produces C1-shape: call_indirect →
    │  return v; T14b.A's source carries the C2 emit logic)
    ▼
T14b.A binary
    │
    │ self-emits ../talma_tier14b/src/compiler.talma
    │ (T14b.A's own emit fires the C2 promotion; produces
    │  return_call_indirect at the C2-eligible sites)
    ▼
T14b/frozen.clif  (= T14b.A's self-emit, NOT T14a.A's emit
                   of T14b's source)
```

Note the asymmetry vs T14a's bridge: T14a's bootstrap had
a separate source variant (the `bootstrap/src/compiler.talma`
deviation) because T13.A's parser couldn't recognize
`fn-rec`. T14b's T14a.A → T14b.A path doesn't need a source
variant because T14a.A elaborates T14b's source cleanly;
T14a.A's emit of that source produces *different* output
than T14b.A's self-emit, but the difference is exactly the
C2 promotion — that's the substrate change made manifest.
The frozen.clif seed is T14b.A's self-emit; freeze gate
verifies T14b self-hosts from there forward.

`tools/freeze-gate.sh 14b` runs the verification using
`frozen.clif` as a single bootstrap point.

## Verification

`tools/freeze-gate.sh 14b` passes all six checks:

1. Build T14b.A from frozen.clif.
2. T14b.A self-emit equals frozen.clif (byte-identical).
3. Build T14b.B from T14b.A's self-emit.
4. T14b.B self-emit equals T14b.A's self-emit (strong
   fixed-point).
5. factorial.talma → exit 120.
6. hello.talma → "hello, world\n", exit 0.

Plus the D-c2-test discrimination, verified independently:

- T14b.A binary running deep_tail.talma at depth 1M: **exit
  64** (success, frame-reuse).
- T14a.A binary running deep_tail.talma at depth 1M: **exit
  139** (SIGSEGV, stack overflow).

Plus the byte-content discrimination at the C2 sites:

- T14a frozen.clif: **2** `return_call_indirect` instructions
  (T11's bufGrowCap dogfood — recursive self-call site +
  outer call site through the lifted callable's path).
- T14b frozen.clif: **4** `return_call_indirect` instructions
  (the 2 from bufGrowCap + 2 new from D-c2-source's
  recursive-call site post-C2 promotion).

## Sizes

- `src/compiler.talma`: 6101 lines (T14a was 6028; **+73**
  net). Concentrated in:
  - `emitReturnCallIndirectShape` helper extraction (~12 LOC).
  - `emitTailTailcallIndirect` simplification (−8 LOC).
  - C2 branch in `emitTailCallIndirect` with four-condition
    check (~25 LOC including branch + helper-call).
  - Comment block at `emitTailCallIndirect` documenting
    the C2 promotion + the four-condition rule's third
    encoding (~18 LOC).
  - Comment block at `emitReturnCallIndirectShape`
    documenting the two-caller pattern (~16 LOC).
  - D-c2-source dogfood site replacing T14a's D-y (~30 LOC
    including substantial breadcrumb commentary).
  - Per-defn breadcrumb commentary at the changed sites
    (~8 LOC scattered).
- `frozen.clif`: 445326 bytes (T14a was 444114; +1212 bytes,
  **+0.27%**). Growth concentrates at the two C2 promotion
  sites in D-c2-source (the lifted-defn body's recursive call
  + the cross-emit at the same call's outer reachability),
  plus the new `emitReturnCallIndirectShape` defn body, plus
  the simplified `emitTailTailcallIndirect`'s smaller body.
  Net is small because the IR-shape change is local.
- Bridge deviation: **0** (bridge-free).

Per `feedback-loc-as-soft-bound`: 73 LOC vs the audit-time
60-80 estimate is spot-on. Total well under the 500 LOC soft
cap (DESIGN.md §2 invariant 1).

## Carry-forwards

After T14b freeze, **the closures arc closes**:

**Closures-arc-internal carry-forwards — closed:**
- L1 self-name binder. T14a delivered.
- C2 / TCO through variable callees. T14b delivered.
- Indirect-call refinement. T11 delivered.
- Lambda-as-introducer. T12 delivered.
- Closure capture. T13 delivered.

**Closures-arc-internal carry-forwards — preserved as
project-level:**
- The takesClosure discriminator imprecision (T13). Stays
  as-is; T14b doesn't change behavior. A future tier that
  surfaces TFnRef-reaching sites that don't lead to
  TCallIndirect either tightens the discriminator or
  accepts the over-flagging.

**Bulk migration — deferred to a future arc:**
- The original T14 / M-A vision (the elab\* family migration
  to closures over the shared environment) is deferred with
  no substrate predetermination. Per
  `feedback-no-skipping-ahead`: not skipped; surfaces in
  the right arc whenever an ergonomic gap that closures-as-
  currently-substrated can't carry forces it.
- Mutual recursion through closures (letrec / Y-combinator /
  back-patching). Same disposition. Per
  `project-talma-fungal-coupling`: default to alignment
  with Fungal's discipline; substrate-forcing argument
  earns its hearing when an ergonomic gap genuinely
  requires it.

**Project-level carry-forwards (independent of arc):**
- Pre-existing data-decl-without-malloc-extern crash.
  Latent across twelve tiers (T10a → T14b). Disposition
  unchanged.
- Per-Term-position diagnostics. Same status.
- Polymorphic array typing (basic-checking-arc carry-forward).
- Extern-conv FnType surface (T12 carry-forward).

**Closures-arc texture lessons:**

1. **The audit-time-framing-tends-to-underspecify pattern
   was real but not inevitable.** Five tiers in (T11, T12,
   T13, T14a, T14b), the pattern held through the first
   four; T14b broke it. The discriminating factor was
   pre-flight substrate verification: Fungal-side
   substrate verification (via the user's relay) +
   reading the parent tier's actual source against the
   proposed change + naming the framing-level (source vs
   IR vs emit) explicitly per
   `feedback-audit-framing-level`. The discipline that
   produced T14b's clean implementation is reproducible.
2. **Mid-implementation findings stay protocol-clean.**
   Per `feedback-strict-audit-is-the-point` and
   `feedback-decisions-against-current-state`: the
   implementer surfacing genuine substrate resistance is
   the right shape. Mid-implementation findings are a
   fallback, not the design intent. T11/T12/T13/T14a's
   findings landed as honest substrate corrections.
3. **Audit framing-level discipline is durable
   calibration.** When audit-time framing gestures at
   emit mechanics, name the level explicitly. T13's
   (P1)→(P2) audit course-correction landed by exactly
   this discipline. T14a's vid/sigref asymmetry surfaced
   because the audit's R-a framing didn't extend to the
   sigref dispatch path. T14b's emit-only mechanics held
   because the audit verified the substrate path
   (`recoverIndirectCallSig` → `csig` → conv/ret) before
   committing to "existing path handles it."

## Next-arc question — open

After T14b freeze the next-arc question opens. Per
AUDITOR_HANDOVER.md's "What's mid-flight" +
`feedback-no-skipping-ahead` + `reference-fungal-surface`:

- **Real strings.** Length-prefixed, immutable, with
  primitives for concatenation/comparison. Erases the
  byte-buffer-and-pointer plumbing currently threaded
  through the compiler. Runtime-semantics tier per
  DESIGN.md §4.2 — requires memory-behavior smoke tests
  beyond fixed-point.
- **Surface-shift.** Convert from S-expression syntax to
  brace-scoped ML-family surface (DESIGN.md §1.5).
  Big-bang vs incremental landing is open per §15.
- **Module system.** File-as-module, visibility, imports.
- **Polymorphism / typeclass.** Requires basic-checking
  (landed) plus first-class functions (landed across the
  closures arc). Could be the natural sequel given the
  closures arc's substrate is now complete.
- **Effect rows.** Algebraic effects with handler-based
  control. Latest arc on the ladder; preconditions
  polymorphism + closures + a CPS lowering pass.
- **Memory model.** Arena + RC migration. Runtime-semantics
  arc per DESIGN.md §4.2.

Per `feedback-no-skipping-ahead`: all foundational arcs
land in time. The user weighs candidates against
compiler.talma's post-T14b shape; the next implementer
prompt routes once the user names the next arc.
