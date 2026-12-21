# T23 proposal — recursion unrolling (non-tail self-recursion speed lever)

Staged for substrate audit. **No transform is built until the audit clears this.**
Parent: `tier22-frozen` @ 2e52d9b (self-tail-call → loop, scalar-loop gap closed).
Builds on `talma_tier22/src/compiler.talma` (8819 LOC).

This is a standalone performance tier, the complement of T22. One feature: a
**non-tail** self-recursive call (`TCall` to the enclosing function, in value
position — e.g. `fib`) is inlined into the enclosing body N levels, so one
physical call covers more logical levels. T22 did tail self-recursion → loop;
T23 does non-tail self-recursion → unroll. The relay measured the win by
hand-unrolling `fib` one level and compiling with the current compiler: 0.107s →
0.045s, 2.4×, correct output — a real measured number on Talma's own codegen.

The relay's framing is the starting point; the asks below are the substrate
corrections to it. The headline finding (§1a) reshapes the tier: **the safe
transform is not "inline-and-alpha-rename any self-recursion," it is
"inline-the-bodies-that-cannot-collide," because Talma has no fresh-name
counter.** That makes the RC obligation discharged by *structural exclusion*, not
by a new hygiene machine — a smaller, more honest first tier.

---

## 0. The claim, and what the relay's measurement does / does not establish

**Claim.** For a `TCall` whose callee is the *enclosing* function, replacing the
call with a copy of the callee's body (parameters substituted by the call's
arguments) is semantically identical to the call (it is β-reduction of a known
function applied to known arguments), and is faster because it removes call
overhead and exposes a larger straight-line body to Cranelift.

**The relay's hand-unroll established** (source-edited fib, current compiler,
caged): the unrolled shape compiles correctly and runs 2.4× faster at one level,
approaching gcc -O2's 4× at deeper levels. That was ONE function, **pure, no
heap, no internal binders.**

**It did NOT establish** (this tier's actual work):
- that the transform is RC-safe when applied to an RC-carrying recursion — the
  relay separately *fired* a naive hand-unroll of `mapInc` and it **leaked
  800KB** (75000 mallocs / 50000 frees), the stranded-value-branch hazard;
- that an automatic (not hand-written) unroller preserves single-consumption and
  binder hygiene by construction — that is the freeze crux, and §1a shows the
  hazard is concrete in this compiler's naming scheme;
- where in the pipeline the pass sits and how substitution interacts with the
  name-keyed RC passes that run after it (§1, §2).

---

## 1. The substrate findings (verified against source 2026-06-10)

### 1a. There is NO fresh-name counter — names are minted from `(line, col)`. This is the whole safety story.

`gensymName` (`:2710`) and `lambdaName` (`:2725`) mint fresh names by formatting
the **source `(line, col)`** into a string. There is no global counter; the code
explicitly relies on positions being unique ("Two lambdas at the same source
position is structurally impossible", `:2722`). These mints happen during
`elaborate`; downstream Terms carry baked-in `(np, nl)` name *slices*.

Every RC / ownership analysis is **name-keyed** — it walks a body looking for a
specific `(np, nl)`: `countVarUses` (`:4188`), `tailEscapes` (`:4701`),
`placeDeadDrop` (`:5116`), `placeDeadDropPT` (`:5069`), `paramEscapesFix`
(`:3741`), the scope-end-drop and dead-path-drop placement in `crwTerm`'s `TLet`
arm (`:5295-5359`). The RC injector decides "is `(np,nl)` dead on this branch /
does it escape / is it borrow-consumed-only" purely by name.

**Therefore: duplicating a body fragment duplicates its `(np,nl)` binders, and a
name-keyed RC pass cannot tell the two copies apart.** This is exactly the
relay's stranded-branch leak, named at the mechanism: the naive `mapInc`
hand-unroll re-matched the recursive sub-value into a *second* match with the
*same* binder names; the RC injector then saw one name with two binding sites and
placed the inc on one arm and the drop on the other, leaving a branch where a
cell was inc'd-but-not-dropped (the Nil arm bypassing its drop). The leak is not
incidental to hand-unrolling — it is what *any* unroller that duplicates binders
will do under a name-keyed RC pass with no alpha-renaming.

**Two ways out, and the recommended one:**

- **(Shape A — recommended, this tier) exclude colliding bodies from
  eligibility.** Only unroll a function whose body has **no binders at all** (no
  `TLet`, no `TSwitch`/match-arm pattern binds, no `TLambda`) and whose
  self-call arguments are **pure-cheap** (`TLitInt` / `TVar` / `TBuiltin` over
  those — no heap construction, no nested call). `fib` qualifies exactly; an
  RC-carrying reconstruct like `mapInc` does not (it has match-binders and builds
  heap). Under this gate the duplicated fragment contains **no binders to
  collide and no heap value to thread**, so single-consumption is preserved
  *vacuously* (there are no heap values in an eligible body) and the name-keyed
  RC passes inject nothing into it. The transform is RC-trivial by construction.

- **(Shape B — deferred, future tier) alpha-rename duplicated binders.** Handle
  match-/let-carrying bodies by minting collision-free copies of every binder in
  each duplicate. This requires inventing a counter-free fresh-name scheme
  (e.g. original-name + copy-index suffix, threaded through the substitution) and
  re-proving single-consumption under it. It is strictly more machinery and is
  where the relay's "general case obligation bites." **Not this tier** —
  option-preserving deferral, not exclusion (§6).

Shape A captures **100% of the measured win** — the 2.4× is entirely on `fib`,
which is binder-free and heap-free; the relay reports no measured win for
unrolling an RC-carrying recursion. So the narrow tier is also the
high-value tier, and it discharges the relay's RC crux by taking the first horn
of its own framing ("preserve single-consumption structurally") via exclusion.

### 1b. The pass sits pre-RC-injection: after `elaborate`, before `captureRewriteDefns`.

`captureRewriteDefns` (`:4381`) IS the RC-injection pass — it builds the borrow
fixpoint and transmute set, then calls `crwDefns`→`crwTerm` (`:4397`,
`:4401`, `:5283`) which inject all inc/drop ops. The `main` pipeline
(`:8807-8813`) is:

```
parseUnit → expandDataDecls → injectRcPrelude → appendDropWalkers
→ elaborate → captureRewriteDefns(RC) → liftLambdas → typeCheck → emitProgram
```

The unroll pass must run **between `elaborate` and `captureRewriteDefns`**, on the
`Program`'s `defns`, so the RC passes analyze and inject into the *unrolled*
shape (the relay's "pre-RC-injection so the RC passes analyze the unrolled
shape"). For Shape A this placement is also the *safe* one: an eligible body is
binder-free/heap-free, so it adds zero work for the RC passes; placing the pass
earlier than RC means we never hand RC a half-unrolled binder-aliased tree.

Lambdas are irrelevant to Shape A (an eligible body has no `TLambda` by the
eligibility gate), so running before `liftLambdas` is unproblematic — there are
no captures to disturb.

### 1c. Non-tail self-calls are `TCall` (not `TTailCall`), confirmed at the elaborator.

`callOrTailcall` (`:3306-3312`) emits `TTailCall` only when `tail=1` AND both
convs are ccTail AND non-noreturn; otherwise `TCall`. A self-call in value
position (an operand of `iadd`, an arg to another call) is elaborated with
`tail=0` (`elabArgs` `:3171` threads non-tail to operands), so it lands as
`TCall np nl args n` (`:552`). `fib`'s `(iadd (fib (isub n 1)) (fib (isub n
2)))` is two `TCall`s to `fib` in value position. **This is the node T23
rewrites; `TTailCall`-to-self is T22's territory (already a loop), untouched.**
The two features are at different nodes and different layers (T23 = Term-level
pre-RC; T22 = emit-level), so they compose by construction (§6).

### 1d. There is no existing inline/substitute pass — this is new machinery, but small.

There is no `copyTerm` / `substTerm` / `mapTerm` helper (grep: none). The closest
precedents are the read-only name-keyed walkers (`countVarUses`, `tailEscapes`)
and the rewriting walkers (`placeDeadDrop`, `transmuteBody`) — they show the
match-on-Term-rebuild idiom the unroller will follow. For Shape A the substitution
is the simplest possible: a body-copy that, at each `TVar (pnp,pnl)` matching a
parameter, returns the corresponding argument Term, and rebuilds every other node
structurally. Because eligible bodies have no binders, **the copy introduces no
new names and substitution is capture-free without any renaming** — `substTerm`
is a plain structural recursion with a param→arg lookup at `TVar`.

---

## 2. Why Shape A is RC-safe by construction (the relay's crux, answered)

The relay: "unrolling is RC-safe iff the unrolled Term preserves
single-consumption-per-path — the linearity the RC passes already assume." Shape
A satisfies this by **never producing a heap-threading branch at all**:

1. An eligible body (binder-free, pure-cheap self-call args) constructs no heap
   value (no `TTuple`/constructor reachable without a binder to hold it in an
   eligible body — verify in §3.1's gate), destructures none (no match), and
   binds none. So it threads **zero** drop-tracked values.
2. Substitution replaces `TVar(param)` with the original call's argument Term.
   The arguments are the *same Terms* that the un-unrolled call passed; they are
   pure-cheap by the gate, so duplicating them across the body's multiple param
   uses is semantically identical and allocates nothing.
3. The RC injector, running *after* the unroll on this body, finds no
   drop-tracked local, no match-scrutinee, no borrow param to classify — it
   injects nothing, exactly as it does for the un-unrolled eligible body. The
   unrolled and un-unrolled bodies receive **identical** (empty) RC treatment.

So the stranded-branch hazard is structurally absent: there is no branch where a
value is allocated/inc'd, because eligible bodies allocate/inc nothing. **This is
an argument; §4 fires it** — the discipline ([[feedback-verify-inc-before-drop]])
is that the malloc/free interposer proves it, both directions: fib-unrolled stays
flat (it always was — no heap), AND mapInc is provably *not* unrolled (the gate
excludes it) and stays byte-identical + flat. If a fixture leaks, the gate
admitted a body it shouldn't, and we surface it.

---

## 3. The mechanism

### 3.1 The eligibility gate (decides which functions unroll)

A top-level defn `F` is **unroll-eligible** iff ALL hold:

- **(E1) `F` is non-tail self-recursive:** its body contains ≥1 `TCall (np,nl)`
  with `(np,nl) == F`'s name. (A pre-scan, the read-only name-keyed walk shape of
  `countVarUses`.) Functions with no non-tail self-call are byte-identical to T22.
- **(E2′) heap-free, binder-free body** (TIGHTENED at audit — see note): the body
  contains no `TLet`, no `TSwitch` (match lowers to `TSwitch` with pattern-binding
  arms), no `TLambda`, **no `TTuple`, and no `TCall` except the self-recursive
  ones**. A structural predicate over the Term tree. This is what makes
  substitution capture-free without renaming (§1a) and guarantees no
  heap-threading (§2).

  **The audit tightening (load-bearing).** E2-as-originally-written (no
  TLet/TSwitch/TLambda) would permit a bare constructor or non-self call in
  operand position — e.g. `(iadd (someCtor x) 1)` has a heap-constructing
  `TTuple` and no `TLet`, so it would pass. Such a body constructs heap that the
  current RC would not even drop (no `TLet` scope-end to act on) — it leaks
  un-unrolled, and unrolling would duplicate/strand it. Constructors are `TTuple`
  nodes (`synthCtorBody` → `(tuple (tagV) …)`), so excluding `TTuple` *anywhere*
  in the body — plus non-self `TCall`/`TCallIndirect` anywhere — makes
  "binder-free ⇒ no heap-threading" airtight rather than load-bearing on an
  unstated assumption. `fib` passes E2′ cleanly (pure `TIf`/`TBuiltin`/`TVar`/
  `TLitInt`/self-`TCall`, zero heap).
- **(E3) pure-cheap self-call args** (subsumed by E2′ for the body, retained for
  clarity at the self-call site): every argument of every self-`TCall` is a
  `TLitInt`, a `TVar`, or a `TBuiltin` whose args are themselves pure-cheap (the
  arithmetic closure). E2′ already forbids `TTuple`/non-self-`TCall` everywhere, so
  a self-call arg cannot be a constructor or foreign call; E3 is the positive
  statement of what a self-call arg *may* be, so duplicating it across the
  substituted body is free and allocation-neutral.

- **(E4) no drop-tracked param** (IMPLEMENTER FINDING, pre-build — closes the
  second RC-injection site): every param's type satisfies `tyIsDropTracked(pTy)
  == 0`. The audit's vacuity argument named two drop-injection sites — "a
  drop-tracked value needs a `TLet` binding (scope-end) **or to be a param**" —
  and E2′ neutralizes only the `TLet`/scope-end half. The param half is a
  *separate* injector: `paramDropOwned` (`:4635`, called from `crwDefns` `:4423`)
  runs `placeDeadDrop` over every **owned drop-tracked param** independently of
  any `TLet`. A function like `(defn f ((xs Lst)) i64 (if (...) (f ...) 0))`
  could satisfy E2′ (no TLet/TTuple/TSwitch, self-`TCall` only) yet have a
  drop-tracked `Lst` param — `paramDropOwned` would inject a `placeDeadDrop` of
  `xs` on the unrolled body's dead branches, and unrolling duplicates the
  dead-path structure → the same name-keyed conflation §1a describes, on the
  param this time. E4 excludes it: a param that is not drop-tracked has no
  param-drop injected, so unrolling its body adds no drop to conflate. `fib`'s
  param is `i64` (`tyIsDropTracked` false), so fib passes E4 cleanly. **With E4,
  both injection sites the audit named are neutralized** — TLet/scope-end by E2′,
  param-drop by E4 — making "eligible ⇒ RC injection is vacuous on the body"
  airtight rather than half-stated.

E2′ ∧ E4 is the **load-bearing safety gate.** It is conservative-to-exclude: any
body the predicate is unsure about is left un-unrolled (byte-identical). The gate
must be proven to exclude every RC-carrying / binder-carrying / heap-constructing
/ drop-tracked-param shape — that is §5's freeze obligation, fired in both
directions, plus the E2′ completeness fixture (bare-`TTuple`-in-operand-position
must be excluded) and an E4 fixture (a drop-tracked-param self-recursion must be
excluded).

### 3.2 The substitution (one level)

For an eligible `F`, rewrite its body: walk it, and at each self-`TCall
(F, args)` in value position, **replace the call node with `substTerm(F-body,
F-params ↦ args)`** — a fresh structural copy of F's body in which each
`TVar(param_i)` is replaced by `args[i]`. Because the body is binder-free (E2),
`substTerm` is a plain recursion with no scope tracking and no renaming:

```
substTerm(t, subst):
  TVar(np,nl)        → if (np,nl) ∈ subst then subst[(np,nl)] else t
  TLitInt / TFnRef   → t
  TIf / TCall / TBuiltin / TGetField / TTuple / ...
                     → rebuild with substTerm applied to children
  (TLet/TSwitch/TLambda cannot occur in an eligible body — E2)
```

The copied body still contains self-`TCall`s (now to `F(n-2)`, `F(n-3)`, …);
those are **left as physical calls** at depth 1 (each original call now covers 2
logical levels). The duplicated base-case guard (`F`'s own `if n<2`) rides along
in each copy, so termination is preserved.

### 3.3 Depth

Depth is a named constant `unrollDepth` (precedent: T21's `emitLayout`/`readLayout`
layout constants — a source-level constant that the audit can reason about and
that a later tier flips). **This tier ships `unrollDepth = 1`** — the relay's
measured one-level case, which already captures most of the win (2.4× of the 4×
ceiling). Deeper unrolling = re-run §3.2 on the substituted copies `unrollDepth`
times; deferred-not-precluded by leaving the constant at 1. Scope the bound here,
not the mechanism.

### 3.4 What is byte-unchanged

Every non-eligible defn (E1∨E2∨E3 fails) is untouched. The RC machinery, the
type checker, the layout, emit, and T22's loop-conversion are all untouched (the
pass runs pre-RC on the Term tree and only rewrites eligible bodies). The
positive-fire and non-regression gates (§5) make this observable.

---

## 4. The RC-under-unrolling fire-test (the freeze crux — FIRED, both directions)

The relay's crux fixture, fired under the same inline malloc/free interposer
`check-step.sh` uses (the `mc.so` LD_PRELOAD printing `MFL malloc free live`):

- **Direction 1 — eligible (fib): unrolled, flat, faster.**
  `test/unroll/fib.talma` (pure, binder-free). T23-built: exit 0, **LIVE 0** (it
  never allocated), AND the positive-fire gate (§5.3) confirms the static
  self-`TCall` count ROSE (unrolling fired — see the §5.3 correction). Plus the
  headline timing (§5.4).

- **Direction 2 — RC-carrying (mapInc): NOT unrolled, byte-identical.**
  `test/unroll/mapinc.talma` (the relay's leak shape: non-tail reconstruct over a
  list, match-binders + heap construction). T23-built: exit 0, AND a gate
  asserting `mapInc`'s emitted body is **byte-identical to T22's** (the
  eligibility gate excluded it — E2′ fails on its match). **Correction vs the
  pre-build draft:** this fixture's absolute memory is NOT "LIVE 0 flat" — it is
  the T18 reconstruct-reuse property of this combinator shape (LIVE 60000 over
  20000 churn iterations, *identical* under T22 and T23 because the emit is
  byte-identical). Claiming "flat" conflated a T18 property with a T23 obligation.
  The dispositive T23 fact is **byte-identity parent==child** — T23 provably
  changes nothing about a non-eligible function. The relay's 800KB leak was the
  *naive-unrolled* shape; that shape is fired separately as the gate-is-live
  backstop (Direction 2′, §4 below), where it leaks strictly worse.

- **Direction 2′ — the negative backstop (gate-is-live).** **Correction vs the
  pre-build draft (a forced-gate approach was attempted and found vacuous).** The
  draft proposed forcing `mapInc` eligible by bypassing the gate in a patched
  build. That turned out vacuous: the self-call walkers (`bodyHasSelfCall`,
  `inlineSelfCalls`) only descend `TIf/TBuiltin/TCall`, **not `TSwitch`** — so a
  match-body self-call is invisible to the unroller even with E2′∧E4 bypassed (a
  *second* layer of safety, defense-in-depth). So the forced build emitted
  byte-SAME mapInc — it could not fire the hazard. The **faithful** backstop is
  the relay's own method: a hand-written `mapinc_naive_unrolled.talma` (the
  recursive sub-value re-matched inline — the exact shape unrolling a match-body
  *would* produce), compiled under the **correct** T23.B, FIRED and leaks strictly
  worse than the non-unrolled mapInc: malloc 80000→120000, **LIVE 60000→80000**
  (gate 24g). This is the relay's stranded-branch hazard reproduced at the
  mechanism (the relay measured 75000/50000 at a different N). It proves the
  excluded shape is genuinely dangerous, so E2′ is load-bearing. The shape is
  NEVER produced by T23's unroller (mapInc is excluded); it is the hand witness
  that the exclusion matters.

The control for Direction 1 is the **same fib compiled under T22** (no unroll):
also LIVE 0 (it has no heap), isolating that unrolling preserves flatness — it
does not introduce or fix a leak.

---

## 5. Freeze bar (§4.2 — measured, fired, full-suite)

All gates in `talma_tier23/check-step.sh`, run to completion (no "green through N"
behind a halt — the banked process rule, the A4 lesson):

1. **Self-host strong fixed point** (`clif_B == clif_C`). See §5.1 — for Shape A
   this is a **non-regression** backstop (likely R1-style blind to the feature),
   not the primary feature test. Its job: prove the eligibility gate does NOT
   wrongly fire on any compiler function and miscompile it.
2. **RC-under-unrolling, both directions** (§4): fib unrolled, LIVE 0, exit 0
   (24a); mapInc NOT unrolled, byte-identical to T22, exit 0 (24c); the
   hand-written naive-unroll shape reproduces the leak strictly worse (gate-is-
   live backstop, 24g).
3. **Positive-fire** (unrolling is not a silent no-op): **correction vs the
   pre-build draft** — one-level unrolling replaces each self-call with a
   body-copy that contains the self-calls *again*, so the STATIC self-call count
   *RISES* (fib: 2→4), it does not fall. The pre-build draft said "fewer" — that
   was wrong about the static count (it confused fewer *dynamic* calls per logical
   level with fewer *static* call sites). Gate 24f asserts child static self-call
   count > parent's (the unroll firing made observable).
4. **The fib win reproduced in-gate** (the headline): gate 24h, best-of-N via
   perf_counter. Measured **1.71× on a CONTENDED machine** (firefox at ~67% CPU
   during the run — `ps aux` checked, not quiet); the relay's **2.4×** is the
   quiet-machine number and the structural CLIF is optimal one-level unrolling
   (call depth halved, base-case guard inlined per subcall — §see the emit dump
   in FREEZE_READINESS). The gate threshold is a conservative **≥1.4×**
   (noise-tolerant; catches a regression that stops unrolling without flaking on
   contention). Correct output (fib(38) and n=0,1,2,5,15,20 all exact, 24a/24b).
   **Honest caveat per the banked benchmark-hygiene lesson:** the auditor should
   re-fire 24h on a quiet machine to confirm the ~2.4× — my run was contended and
   I did not kill firefox; 1.71× is a floor, not the figure.
5. **Non-eligible unchanged**: a fixture with a non-tail self-recursion that has
   match-binders (mapInc) AND one with a heap-constructing self-call arg both
   emit byte-identically to T22 (the gate excludes them).
6. **All inherited gates 9-23 green**: every R1/T15-T18/T22 gate (fixed-point,
   leak/UAF backstops, poison/dec-below-zero, loop-conversion) stays green —
   unrolling touches none of their machinery, so any red is a regression.

### 5.1 Self-host gate is likely BLIND to the feature here (R1-shaped, not T22-shaped) — flagged honestly

The compiler's own non-tail self-recursions (`countVarUses` `:4188`, `tEq`
`:3531`, the tree-walkers) **all carry match-binders** (they `match` on `Term`/
`Type` and bind pattern vars). Under Shape A's E2 gate, **none of them is
eligible** — so the self-host fixed point most likely never exercises unrolling
at all. This is the **inverse of T22** (where the fixed point was the exhaustive
test) and the **same shape as R1** (where the feature was vacuous on self-compile,
so 100% of the hazard lived on external fixtures, and the fixed point was
necessary-not-sufficient).

The consequence, stated cleanly so the audit holds it: **the freeze is carried by
the external fixtures (§4) + the positive-fire + non-regression gates, NOT by the
fixed point.** The fixed point's role here is purely the non-regression backstop
— if the eligibility gate has a bug that admits a compiler function it shouldn't,
the miscompiled child breaks the fixed point. So the fixed point catches
*gate-too-loose* errors; the external fixtures catch *transform-unsound* errors.
This split is the R1 meta-finding applied to T23, and the audit should ratify the
freeze on that basis (per [[feedback-r1-mutual-verification]]: the bar belongs on
the backstops and the completeness sweep, not the feature alone).

(If the audit wants the self-host to be discriminating — i.e. to broaden
eligibility until at least one compiler function unrolls — that is Shape B and a
larger tier. The recommendation is to keep Shape A narrow and carry the freeze on
external fixtures, accepting the R1-shaped blindness, exactly as R1 was frozen.)

---

## 6. Scope boundaries

ONE feature: non-tail **direct** self-recursion (`TCall` to the enclosing fn,
value position) → one-level body-substitution inline, **for binder-free/heap-free
eligible bodies only**. Explicitly OUT (deferred-not-precluded per
[[feedback-no-skipping-ahead]] and [[feedback-option-preservation]]):

- **RC-carrying / binder-carrying unroll (Shape B).** Unrolling a reconstruct
  like `mapInc` requires alpha-renaming duplicated binders under a counter-free
  fresh-name scheme + re-proving single-consumption. The relay's general-case
  obligation; a future tier. Excluded here by the E2 gate, not precluded — the
  gate is a predicate a later tier widens, exactly as `unrollDepth` is a constant
  a later tier flips.
- **Depth > 1.** The `unrollDepth` constant ships at 1; deeper is a constant
  flip, deferred.
- **Mutual recursion** (A calls B calls A in value position): cross-function
  inlining; harder; deferred.
- **Indirect / closure self-recursion** (`TCallIndirect` to a variable-bound
  self): the callee is not statically the enclosing function; direct-only, same
  exclusion shape as T22's.
- **The Cranelift `Context::inline` path:** explicitly NOT used — it miscompiles
  symbol-carrying bodies via the upstream `UserExternalNameRef` bug (per
  BASELINE.md and the handover). This is a Talma-side Term-level transform.

**Composition with T22 (confirmed):** a function can be both tail-self-recursive
(T22 converts `TTailCall`-to-self → loop, emit-side) and non-tail-self-recursive
(T23 unrolls `TCall`-to-self, Term-side pre-RC). They touch different nodes at
different layers and do not interact: T23 runs first (pre-RC, on Terms) and
introduces no new `TTailCall` (inlining a value-position call keeps it
value-position); T22 runs later (emit) on whatever `TTailCall`s remain. An
eligible T23 body is binder-free so it is unlikely to also be a meaningful T22
loop, but nothing forbids both — they compose cleanly.

---

## 7. Firm vs extrapolated

**Firm (verified against source or the relay's fires):** the win and correctness
at one level (relay, measured); the no-counter / position-derived naming and the
name-keyed RC passes (§1a, cited lines); the pass placement pre-RC at
`captureRewriteDefns` (§1b, pipeline read); non-tail self-calls are `TCall`
(§1c, `callOrTailcall`); no existing subst pass (§1d, grep); the relay's
mapInc-naive-leak as the concrete hazard (relay, fired 75000/50000).

**Extrapolated (the audit + the fires settle):** that the E2∧E3 gate excludes
*every* unsafe shape (extrapolated from "binder-free ⇒ no heap-threading ⇒
nothing for RC to mis-place"; §4 Direction 2 + 2′ fire it); that no compiler
function is wrongly admitted by the gate (the fixed point catches it if so); the
exact self-compile effect (likely nil — §5.1 blindness — and not claimed).

**Asks of the audit:**
1. Ratify (or correct) §1a — the no-counter naming finding and that it makes
   Shape A (exclude-colliding-bodies) the right first tier vs Shape B
   (alpha-rename everything). Re-verify `gensymName`/`lambdaName` at the cited
   lines and that the RC passes are name-keyed.
2. Confirm the E2∧E3 eligibility gate (§3.1) is sound and conservative-to-exclude
   — specifically that a binder-free body with pure-cheap self-call args cannot
   thread any drop-tracked value, so single-consumption is vacuous.
3. Independently re-fire §4 both directions (the discipline: the auditor
   re-fires, does not accept the implementer's run) — including the
   forced-eligible mapInc leak (Direction 2′) to confirm the gate is what
   prevents it.
4. Ratify the §5.1 honest flag: the self-host fixed point is R1-shaped blind here;
   the freeze is carried by the external fixtures + positive-fire + non-regression,
   and that is the correct freeze basis for an exclude-by-construction tier.
5. Confirm the §6 deferrals (Shape B, depth>1, mutual, indirect) are
   option-preserving — the E2 gate and `unrollDepth` constant are a predicate /
   constant a later tier widens, not a hard exclusion.
