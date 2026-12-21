# T14b proposal: C2 — TCO through variable callees (closes closures arc)

T14b is the sixth and closing tier of the closures arc, scoped
per the arc-shape PROPOSAL (`../talma_tier11/ARC-PROPOSAL.md`),
the T14 PROPOSAL substrate finding (`../talma_tier14/PROPOSAL.md`),
and the audit-resolved final-shape decision (2026-05-23). The
arc-sequence in its final form: T11 = indirect-call refinement
(frozen); T12 = lambda-as-introducer no-capture (frozen);
T13 = closure capture (frozen); T14a = L1 self-name binder
(frozen); **T14b = C2 (TTailCallIndirect promotion for variable
callees)**, closing the arc.

T14b's one feature: at emit time, recognize a `TCallIndirect`
in tail position whose recovered callee FnSig satisfies the
four conditions (caller ccTail; callee ccTail; callee
non-noreturn; tail-position implicit from `emitTail` dispatch)
and lower it to `return_call_indirect` instead of the current
call-and-return pattern. No surface change. No new IR node.
No new elab work. The change lives entirely inside
`emitTailCallIndirect`.

> **Audit-resolved framing (2026-05-23).** The closures arc's
> shape went through two substrate reframes:
>
> 1. **The arc-shape PROPOSAL anticipated 4 tiers** (T11 / T12 /
>    T13 / T14 bulk dogfood per ARC-PROPOSAL §2.A's "elab\*
>    family threadings become closures over the shared
>    environment" vision).
> 2. **T14's substrate audit (2026-05-22)** surfaced that
>    §2.A's vision was specifically value-level — converting
>    each elab\* helper into a closure value let-bound in
>    `elaborate`'s body, capturing `(fns data vt)`. That shape
>    preconditioned L1 + letrec + C2 + the migration itself.
>    The audit grew the arc to 7 tiers (T14a L1 → T14b letrec
>    → T14c C2 → T14d migration).
> 3. **T14b's substrate audit (2026-05-23, this PROPOSAL)**
>    surfaced that step (2)'s "value-level migration is
>    required" premise was itself substrate-conditional. With
>    Fungal-side substrate verification (no letrec, no
>    let rec, anonymous lambdas only — `simple_lexer.rs:16-39`
>    and `ast_definitions.rs`) and T14a.A's substrate in hand,
>    the bulk migration's option-space includes (α) module-
>    level cross-referencing — Talma's pre-T14a shape — which
>    has carried 14 tiers and doesn't precondition letrec at
>    all. The "letrec is required" finding doesn't hold
>    against the corrected substrate read.
>
> Per [[feedback-decisions-against-current-state]]: each reframe
> is a new decision against new conditions, not a reversal.
> Per [[feedback-retroactive-coherence]]: don't smooth this
> into "we always knew it was 5 tiers" — the messier honest
> version is that T14's substrate audit anticipated 4 tiers,
> revealed a value-level-migration premise we couldn't justify
> against Fungal-side substrate verification, and the arc
> closes at 5 tiers with C2 instead of bulk migration. The
> value-level-migration's ergonomic value is a future-arc
> question without substrate predetermination per
> [[feedback-no-skipping-ahead]].
>
> **Why C2 lands in T14b instead of being deferred.** C2 is a
> real T13 carry-forward that T14a's recursive self-call
> exercises (the recursive call goes through TCallIndirect
> with TVar callee, stack-grows on deep recursion). Closing
> the closures arc with C2 unaddressed would leave a substrate
> gap every future arc using closures inherits. T14b-as-C2
> closes the gap cleanly without inflating the arc's scope.
> Per [[feedback-tier-philosophy]]: one feature per tier;
> bridge-free; narrow scope; IR / emit refinement only.

## 1. Goal restated

After T14b:

- A `TCallIndirect` node reaching `emitTailCallIndirect` (i.e.,
  in tail position) whose recovered callee FnSig is `ccTail`
  with non-noreturn return AND whose enclosing emitFunction's
  caller-conv is `ccTail` lowers to `return_call_indirect`
  instead of the current `call_indirect → return_value`
  pattern. The function frame is reused; the stack does not
  grow.
- Deep recursive calls through a variable-bound callee in
  tail position run in O(1) stack space.
- `TTailCallIndirect` (the existing IR node, used by T11's
  bufGrowCap by-name dogfood) stays as-is: it carries the
  always-tail meaning at the IR level for by-name callees
  where elab knew the FnSig and made the four-condition check
  itself. T14b's emit-time promotion doesn't rewrite IR; it
  refines emit dispatch.
- One in-source dogfood site exercises the path: a tail-
  recursive recursive lambda invoked at depth ≥ 1024 succeeds
  (would stack-overflow under T14a).
- The closures arc closes at T14b. Substrate is complete:
  T11 indirect-call refinement, T12 lambda-as-introducer,
  T13 closure capture, T14a self-name binder, T14b TCO
  through variable callees.

T14b does NOT introduce:
- New IR nodes. The existing `TCallIndirect` and
  `TTailCallIndirect` shape stays.
- Surface changes. No new keyword, no new form.
- Elab changes. `elabCallIndirectVar` keeps emitting
  `TCallIndirect` (per existing C1).
- typeCheck changes. The four-condition check moves to emit;
  typeCheck stays as validation.
- New ctx fields. `ecSig ctx` already carries the caller's
  FnSig (and thus curConv).
- Bridge work. No surface change; T14a.A parses T14b's source
  cleanly (the data declarations, IR shapes, and surface
  forms are unchanged).

## 2. Substrate audit (against T14a.A)

### 2.1 What T14a.A provides

T14a (and ancestors T11/T12/T13) landed all the substrate T14b
reuses:

- **`TCallIndirect` and `TTailCallIndirect` IR nodes** (lines
  524-525). T14b doesn't extend either; the existing shapes
  carry the meaning.
- **`emitTail` dispatch** (line 5156) — the tail-position
  emit driver. `TCallIndirect` reaches `emitTailCallIndirect`
  when in tail position; this is the C2 lowering site.
- **`emitTailCallIndirect`** (line 5500) — the current C1
  call-and-return pattern. Calls `emitCallIndirectValue` to
  do the indirect call, then `emitReturnCoerced` to return
  the value (or trap on noreturn). This is what T14b
  refines.
- **`emitTailTailcallIndirect`** (line 5517) — the
  existing `return_call_indirect` lowering for IR-level
  TTailCallIndirect (T11's bufGrowCap path, T13's P2
  closure-extraction + closure-pointer-prepend). T14b's emit
  promotion produces the same instruction shape from a
  different IR-level starting point (TCallIndirect-in-tail-
  position with conditions met).
- **`recoverIndirectCallSig`** (line 5266) — recovers the
  callee `(csig, sigIdx)` for both TFnRef and TVar callees.
  T14b's four-condition check reads `fnSigConv csig` and
  `fnSigRet csig` from this. No new helper needed.
- **`ecSig ctx`** (line 4385) — yields the enclosing
  function's FnSig. `fnSigConv (ecSig ctx)` gives the caller's
  conv; condition (2) of the C2 check.
- **`tagCcTail` / `tagNoreturn`** — existing tag accessors,
  used by `callOrTailcallIndirect` (line 2638) for the
  same four-condition check at elab time for by-name TFnRef
  callees.
- **`clRetCallIndSp`** (line 4001) — the `return_call_indirect `
  mnemonic c-string, already used by `emitTailTailcallIndirect`.
- **Closure-extract + closure-pointer-prepend pattern** (lines
  5523-5530 in `emitTailTailcallIndirect`). Under T13's P2,
  every TCallIndirect emit (value or tail) loads slot 0 to
  recover vFnPtr and prepends the closure pointer to the user
  args. T14b's C2 promotion emits identically — same
  closure-record handling.

### 2.2 What T14b needs to add

The change is bounded:

- **Condition check inside `emitTailCallIndirect`.** Before
  falling through to the call-and-return pattern, test the
  four conditions:
  1. **(implicit)** Tail position: we're in `emitTail`, so
     condition (1) holds by dispatch.
  2. **Caller ccTail:** `(icmpEq (getField (fnSigConv (ecSig ctx)) 0) (tagCcTail))`.
  3. **Callee ccTail:** `(icmpEq (getField (fnSigConv csig) 0) (tagCcTail))`.
  4. **Callee non-noreturn:** `(icmpNe (typeToEmitTag (fnSigRet csig)) (tagNoreturn))` — already present in the current code; just stays in the C2 path.
- **C2 emit branch.** When all four conditions hold, emit
  `return_call_indirect` with the same closure-extract +
  closure-pointer-prepend shape as `emitTailTailcallIndirect`.
  Refactor `emitTailTailcallIndirect`'s post-recoverIndirectCallSig
  body into a helper, OR inline the same emit sequence in
  `emitTailCallIndirect`'s C2 branch. See §3 for the shape
  choice.
- **C1 fallback.** When any condition fails, the existing
  call-and-return pattern stays. Compatibility: a noreturn
  callee always falls through to the trap arm; a ccSysv
  callee (extern called via TVar — not currently producible
  by T14a.A's elab) falls through; a non-tail caller can't
  reach `emitTailCallIndirect` so this branch isn't a
  concern.

That's the substrate change. ≤30 LOC of net source change at
the emit site, plus the dogfood, plus comment blocks.

## 3. Emit refactor shape

The audit calls between two shapes for the C2 emit branch:

### (E-1) Inline the return_call_indirect emit in emitTailCallIndirect

Duplicate the post-recoverIndirectCallSig body of
`emitTailTailcallIndirect` directly in `emitTailCallIndirect`'s
C2 branch:

```
(defn emitTailCallIndirect ((cw i64) (env i64) (ctx i64) (t Term)) i64
  (let callee (tCallIndirectCallee t)
    (let args   (tCallIndirectArgs t)
    (let n      (tCallIndirectN t)
    (let (csig sigIdx) (recoverIndirectCallSig ctx callee)
    ; Four-condition check (T14b C2 promotion).
    (let cTail   (icmpEq (getField (fnSigConv csig) 0) (tagCcTail))
    (let myConv  (fnSigConv (ecSig ctx))
    (let cMy     (icmpEq (getField myConv 0) (tagCcTail))
    (let cNoret  (icmpNe (typeToEmitTag (fnSigRet csig)) (tagNoreturn))
    (if (iand cMy (iand cTail cNoret))
        ; C2 path: return_call_indirect.
        (let (cw1 vCallee) (emitValue cw env ctx callee)
          (let (cw2 vids)    (emitCallArgs cw1 env ctx csig args n)
          (let (cwL vFnPtr)  (cwiLoadOff cw2 (addrOf clLoadI64Sp) vCallee 0)
          (let vidsWithClosure (prependVidToList vCallee vids n)
          (let nWithClosure    (iadd n 1)
          (let cw3 (cwCstr (cwInd cwL) (addrOf clRetCallIndSp))
          (let cw4 (cwWriteCallIndirectTail cw3 sigIdx vFnPtr
                                              vidsWithClosure
                                              nWithClosure)
            (cwByte cw4 10))))))))
        ; C1 fallback: existing call-and-return.
        (let (cw1 v) (emitCallIndirectValue cw env ctx t)
          (if (icmpEq (typeToEmitTag (fnSigRet csig)) (tagNoreturn))
              (cwcTrap cw1)
              (emitReturnCoerced cw1 v (ecSig ctx))))))))))))))
```

**Pro.** Self-contained; the C2 dispatch lives at the C2 site.

**Con.** Duplicates ~10 LOC with `emitTailTailcallIndirect`.
A future audit reading might cross-reference and wonder why
both sites carry identical post-recoverIndirectCallSig code.

### (E-2) Extract a shared helper for the return_call_indirect emit

```
(defn emitReturnCallIndirectShape ((cw i64) (env i64) (ctx i64)
                                     (callee Term) (args i64) (n i64)
                                     (csig FnSig) (sigIdx i64)) i64
  (let (cw0 vCallee) (emitValue cw env ctx callee)
    ; ... existing body ...))
```

Then both `emitTailTailcallIndirect` and the C2 branch in
`emitTailCallIndirect` call it.

**Pro.** No duplication; the `return_call_indirect` shape lives
in one place.

**Con.** Helper-extraction adds a new defn (~12 LOC) for a
shape currently used at one site. After T14b it's used at
two sites, so the extraction earns its place — but it's
substantively a refactor of T13.A's existing
`emitTailTailcallIndirect`, not strictly C2 work.

### Recommendation: E-2

Extract the helper. Two callers post-T14b (the existing
TTailCallIndirect path and the new C2 branch); the duplication
in (E-1) becomes a real maintenance cost as the closures arc's
post-T14b emit substrate gets read. Per [[feedback-edit-
discipline]] structurally-clean local refactor; per
[[feedback-loc-as-soft-bound]] LOC delta is signal not gate.

The audit calls — E-2 over E-1 unless audit prefers the
self-contained shape at the C2 site.

## 4. The four-condition rule, restated for emit

Currently encoded twice in elab (`callOrTailcall` line 2659
for direct calls; `callOrTailcallIndirect` line 2638 for
TFnRef-callee indirect calls). T14b adds a third encoding at
emit for TVar-callee indirect calls. The rule everywhere:

```
canTailcall =
   tail            ; (1) tail-position
&& curConv == ccTail ; (2) caller's calling convention
&& calleeConv == ccTail ; (3) callee's calling convention
&& calleeRet ≠ noreturn ; (4) callee can return (return_call rejects noreturn callees)
```

For C2, T14b's emit-time check:
- (1) implicit: dispatch through `emitTail` already fixed
  tail-position.
- (2) `(ecSig ctx)` → `fnSigConv` → tag check.
- (3) `recoverIndirectCallSig` → `csig` → `fnSigConv` → tag check.
- (4) `recoverIndirectCallSig` → `csig` → `fnSigRet` → noreturn check (already in current code).

All four are recoverable from existing emit-time state. No new
ctx field; no new typeCheck pass; no new IR node.

## 5. The closure-extract / closure-pointer-prepend invariant

Per T13's P2 audit-resolution: every TCallIndirect callee at
emit is a closure-record pointer (slot 0 = fn-ptr, slots 1..N
= captured-value vids). The call-site emit:

1. Emit callee value → `vCallee` (closure pointer).
2. Load slot 0 → `vFnPtr` (function pointer).
3. Prepend `vCallee` to user args (the `__closure` synthetic
   first arg).
4. Emit call shape.

T14b's C2 path follows identically:

1. Same — `emitValue cw env ctx callee` yields the closure
   pointer.
2. Same — `cwiLoadOff` slot 0.
3. Same — `prependVidToList`.
4. **Differs only at step 4**: emit `return_call_indirect` (C2)
   instead of `call_indirect → return_value` (C1).

The closure-record handling is invariant under C1 → C2
promotion. R1's uniform representation guarantees this.

## 6. Diff budget

Audit-time estimate by site:

- `emitTailCallIndirect` C2 branch (E-1 inline OR E-2 helper
  call): ~25 LOC including comment.
- `emitReturnCallIndirectShape` helper (under E-2): ~12 LOC.
- `emitTailTailcallIndirect` simplification (under E-2 — calls
  the helper): ~−8 LOC.
- Comment block at `emitTailCallIndirect` documenting C2
  promotion + the four-condition rule's third encoding: ~20 LOC.
- Dogfood site (D-c2): ~10-15 LOC.
- Per-defn breadcrumb commentary: ~15 LOC.

**Total estimate: ~60-80 LOC** of net source change. Well
under the soft cap (DESIGN.md §2 invariant 1: ~500 LOC). Per
[[feedback-loc-as-soft-bound]] this is signal not gate.

## 7. Bridge required (audit-resolved: no)

T14a.A's parser, elab, typeCheck all handle T14b's source
cleanly:

- No new keyword. T14a.A's lexer has every keyword T14b uses.
- No new IR node. The data declarations are unchanged.
- No new emit ctx field. `ecSig ctx` already carries the
  caller FnSig.
- The C2 emit branch is purely additive logic inside an
  existing emit defn; T14a.A elaborating T14b's source
  produces a binary that performs the C2 promotion. The
  binary's behavior on its own source is what the freeze
  gate checks.

**Bridge-free.** The build chain is just T14a.A → T14b.A; no
intermediate bridge binary. Per the closures arc's bridge
inventory: T11 was bridge-free (substrate-only), T12 was the
first bridge (kwFn), T13 was the second bridge (D2 capture),
T14a was the third bridge (kwFnRec), T14b is bridge-free again
(no surface change).

## 8. Dogfood site

Per [[feedback-strict-audit-is-the-point]]: the freeze
observable should distinguish "C2 fires" from "C2 doesn't fire
but recursion happens to converge anyway." A tail-recursive
site at sufficient depth either succeeds (C2 active) or
stack-overflows (C1 only).

### 8.1 Candidate D-c2: tail-recursive accumulator via fn-rec

```
(let depth 1024
  (let _c2Sum (applyI64Fn (fn-rec sumAcc ((acc i64)) i64
                              (if (icmpGt acc depth)
                                  acc
                                  (sumAcc (iadd acc 1))))
                            0)
    ...))
```

The recursive `(sumAcc (iadd acc 1))` is in tail position
(it's the body of the if-arm; if-arms in tail position
preserve tail position per `emitTail`'s dispatch). The
callee `sumAcc` is a TVar (the self-name binding from T14a's
fn-rec, eenv-bound to closureVid). All four conditions hold:
- Tail position: yes.
- Caller `sumAcc`'s lifted defn has `ccTail` conv (every
  lifted lambda is internal-only).
- Callee `sumAcc`'s FnType has `ccTail` conv (T14a's elabLambdaRec
  hardcodes `ccTail`).
- Return type `i64` ≠ noreturn.

Under T14a.A: `TCallIndirect` reaches `emitTailCallIndirect`,
gets emitted as `call_indirect → return_value`, frame
preserved, **stack grows by ~16 bytes per recursion**. At
depth 1024, ~16KB of stack; at depth 1M, ~16MB — would crash
on a default stack.

Under T14b.A: `TCallIndirect` reaches `emitTailCallIndirect`,
the four-condition check fires, emits `return_call_indirect`,
**frame reused**. Depth 1024, depth 1M, depth ∞ — runs in
constant stack.

**Discriminating observable.** A standalone test program
running the same lambda at depth 1M:
- Under T14a.A binary: SIGSEGV from stack overflow.
- Under T14b.A binary: returns the accumulated sum (e.g.
  exit (1M mod 256) = 64 if depth=1M-1).

**Limit choice for the in-source dogfood.** depth=1024 keeps
the in-source freeze observable bounded (1KB compile-time
recursion is trivially fast and has no GC concerns). The
exit code is `1024 mod 256 = 0` — too coincident with normal
exit-0 to discriminate. Pick depth such that `(depth+1) mod
256 ≠ 0`: `depth=42` → exit 43 mod 256 = 43, but depth 42 is
trivial and would pass under C1 too.

**Substrate-honest discriminator.** The in-source dogfood at
modest depth (42) doesn't discriminate at the freeze observable
level — any depth that's small enough to not stack-overflow
under C1 also doesn't exercise C2's value over C1. The
discrimination has to come from a separate test program
running at large depth.

### 8.2 Two-track dogfood

**(D-c2-source) In-source dogfood.** A modest-depth
tail-recursive lambda at main, replacing T14a's D-y site. Same
shape as D-y (recursive lambda capturing a let-bound value)
but with the recursive call in tail position. Limit chosen
so the runtime answer is non-trivial (`depth=42` →
`((depth+1) mod 256) = 43`, exit 43). Verifies emit produces
return_call_indirect; doesn't itself stack-overflow under C1
(depth 42 is fine).

**(D-c2-test) Standalone deep-recursion test.** A test
program in `test/golden/` (e.g. `deep_tail.talma`) with
depth 1M. Under T14b.A binary: succeeds. Under T14a.A binary
(if compared): would SIGSEGV. The freeze gate's smoke tests
extend to include `deep_tail.talma → exit X` (where X is the
expected mod-256 result).

**Discrimination.** D-c2-test discriminates "C2 fires" from
"C1 only" via stack overflow vs success. D-c2-source verifies
the emit shape (the freeze .clif must contain a
`return_call_indirect` instruction at the dogfood site).

**Recommendation.** Both. D-c2-source is the in-source dogfood
per closures arc precedent; D-c2-test is the deep-recursion
discriminator per [[feedback-strict-audit-is-the-point]] —
without a depth-discriminating test, the freeze observable
can't distinguish C2 firing from C1 producing the same
runtime answer at modest depth.

The audit calls — D-c2-source alone, D-c2-test alone, or both.

## 9. Audit asks

Three decisions to settle before T14b implementation begins:

1. **(§3) Emit refactor shape: E-1 inline vs E-2 helper.**
   Recommendation: **E-2**. Two callers post-T14b; helper
   extraction earns its place and reduces duplication. E-1 if
   audit prefers the self-contained shape at the C2 site.

2. **(§8) Dogfood scope: D-c2-source alone, D-c2-test alone,
   or both.** Recommendation: **both**. D-c2-test is the
   discrimination observable; D-c2-source is the in-source
   precedent per the closures arc's dogfood pattern (T11
   bufGrowCap, T12 D1, T13 D2, T14a D-y).

3. **Tier scope: T14b is C2 only.** Per [[feedback-tier-
   philosophy]] one feature per tier; ≤500 LOC. Diff budget
   §6 estimates ~60-80 LOC. Closes the closures arc.

   No precondition forces a split. If implementation surfaces
   substrate the audit-time framing missed (the closures arc
   pattern: emit-side substrate detail audit-time framing
   tends to underspecify, per T11/T12/T13/T14a precedent),
   resolve in-tier per [[feedback-stop-point-pushback]].

Plus the meta-question:

4. **Closures arc closure ceremony.** T14b is the closures
   arc's last tier. Once T14b freezes, the arc's substrate is
   complete: T11 (indirect-call refinement) + T12 (lambda-as-
   introducer) + T13 (closure capture) + T14a (self-name
   binder) + T14b (C2 / TCO through variable callees). The
   bulk-dogfood / value-level-migration question (originally
   T14, then T14d under the 7-tier framing) is **deferred to
   a future arc** that earns its own substrate against the
   complete closures-arc foundation. Per [[feedback-no-
   skipping-ahead]]: deferral is not skipping; bulk migration
   surfaces in the right arc.

   Recommendation: **frame T14b's freeze as the closures arc
   closure**. Update AUDITOR_HANDOVER.md's "What's mid-flight"
   to reflect arc closure post-T14b. The next-arc question
   becomes the active design conversation; per
   [[feedback-no-skipping-ahead]] all foundational arcs land
   in time.

## 10. Out of scope (deferred to future arcs)

Per [[feedback-option-preservation]] and ARC-PROPOSAL §9:

- **Bulk migration of recursive helpers (T14d / M-A vision).**
  Future arc; no substrate predetermination.
- **Mutual recursion through closures (letrec / Y-combinator /
  back-patching).** Per [[project-talma-fungal-coupling]] and
  the corrected T14b framing: not closures-arc-internal. If a
  future arc surfaces an ergonomic gap that closures-as-
  currently-substrated can't carry, the substrate-forcing
  argument earns its hearing then.
- **Currying / partial application.** Per [[project-no-
  currying]] malformed today.
- **Polymorphic / extern-conv / nested-lambda-returning
  surface extensions.**
- **Allocation-strategy migration (RC, arena).** M1 (malloc +
  leak) stays.
- **Stack-allocated non-escaping closures (M3).** Optimisation;
  future tier.
- **Polymorphic array typing.** Project-level carry-forward.
- **Per-Term-position diagnostics.** Project-level carry-
  forward.
- **Pre-existing data-decl-without-malloc-extern crash.**
  Latent across eleven tiers (T10a → T14a). Disposition
  unchanged.

## 11. Carry-forwards

After T14b freeze (closes the closures arc):

- **The closures-arc-internal carry-forwards close.** L1, C2,
  capture, indirect-call refinement, lambda-as-introducer
  all delivered. The takesClosure discriminator imprecision
  (T13 carry-forward) stays as-is; T14b doesn't change its
  behavior.
- **Bulk migration becomes a future-arc question.** Per the
  audit-resolved framing, no substrate predetermination.
- **The closures-arc texture lesson.** Five tiers in: emit-
  side substrate has detail audit-time framing tends to
  underspecify (T11 lexDie pivot, T12 feenv keying revision,
  T13 R1 + (P1)→(P2) course-correction, T14a vid/sigref
  asymmetry). The pattern is durable. T14b's substrate
  finding (the value-level-migration premise's
  substrate-conditionality) is an audit-time finding, not a
  mid-implementation one — surfacing pre-flight per
  [[feedback-strict-audit-is-the-point]].
- **Project-level carry-forwards (independent of arc):**
  data-decl-without-malloc-extern crash, per-Term-position
  diagnostics, polymorphic array typing, extern-conv FnType
  surface. Same status.
- **Next-arc question.** Per AUDITOR_HANDOVER.md's "What's
  mid-flight" + [[feedback-no-skipping-ahead]]: real-strings,
  surface-shift, runtime-semantics, polymorphism/typeclass,
  module system are plausible candidates. The user weighs
  candidates against compiler.talma's shape post-T14b. The
  closures-arc-internal carry-forward of "bulk migration
  through closures" doesn't pre-decide which arc surfaces
  first; substrate need at the chosen arc's freeze surfaces
  the question if and when.
