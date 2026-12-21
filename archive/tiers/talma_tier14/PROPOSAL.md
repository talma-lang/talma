# T14 proposal: bulk dogfood through capture (closes closures arc)

T14 is the fourth and closing tier of the closures arc, scoped
per the arc-shape PROPOSAL (`../talma_tier11/ARC-PROPOSAL.md`)
and the audit-resolved sequence (2026-05-19): T11 = indirect-
call refinement (frozen); T12 = lambda-as-introducer no-capture
(frozen); T13 = closure capture (frozen); T14 = bulk dogfood
(Candidate C). Same precedent as T6 (bulk dogfood after T5c's
`(data ...)` introducer) and T8 (bulk dogfood after T7's
`(match ...)` introducer).

> **Decisions against current state.** T14 is decided against
> T13.A's source. T13 is substrate now: TLambda variant with
> captures field, captureRewriteDefns parallel walker, lift
> Phase 2 takesClosure propagation, B4 typeCheck-with-captures
> path through typeCheckGo, R1 uniform closure-record
> representation across all TFnRef-reachable callables, P2
> emit-time `__closure` synthesis (user source stays clean),
> DefnEntry.takesClosure flag, C1 capture-by-value, M1 leak-
> alongside. T14 likely adds little new mechanics — bulk
> dogfood per the introducer/dogfood pattern is exercising
> existing substrate at scale. The substrate audit asks below
> are about which sites migrate and what the migrated shape
> looks like, not about new emit machinery.
>
> Per [[feedback-decisions-against-current-state]]: T13's
> audit-resolved decisions (B4, R1, C-f, C1, M1, P2) stay
> substrate. T14 doesn't revisit them; new decisions for new
> conditions.

> **Bug vs limitation.** T13's freeze named two carry-forwards
> as deferred: C2 (TTailCallIndirect for variable-bound callees
> in tail position) and L1 (self-name binder for recursive
> lambdas). T14's bulk migration is exactly the case where
> these carry-forwards may surface — recursive helpers
> migrating to closures may exercise deep variable-callee tail
> recursion (C2) and may require self-reference (L1). Per
> [[feedback-bug-vs-limitation]], frame any surfacings as
> stage-of-development feature gaps the bulk-dogfood tier
> surfaces, not defects T13 shipped with. Same protocol shape
> as T10b1/T10b2a/T10b2b, T11/T12/T13 mid-tier findings.

> **Substrate finding flagged in advance (§4 below).** The
> ARC-PROPOSAL §2.A vision — "the 24 elab\* family defns thread
> `(sc fns data vt curConv tail)` through every recursive call;
> after Candidate B those threadings become closures over the
> shared environment" — preconditions substrate T13 did NOT
> deliver: L1 self-name binder for recursive lambdas, AND a
> mutual-recursion mechanism (letrec or explicit knot-tying)
> that lets each elab\* closure reference its mutually-
> recursive peers. The elab\* family is mutually recursive
> across ~26 defns; without L1 + letrec, the family cannot
> become a coherent set of closure values where the threadings
> disappear into shared capture. This is the load-bearing
> substrate question T14's audit owes. See §4 for the analysis;
> §8 for the migration-scope candidates the finding produces;
> §9 for the tier-sequencing question.
>
> The closures arc's pattern through three tiers: emit-side
> substrate has detail audit-time framing tends to miss; the
> protocol relies on the implementer surfacing rather than the
> audit catching pre-flight per [[feedback-strict-audit-is-the-
> point]]. T14's pre-flight finding here surfaces in the
> opposite direction — substrate audit reads the migration
> target as preconditioning more than the ARC-PROPOSAL framing
> committed. Surfaced before code lands; audit calls.

## 1. Goal restated

After T14 (in the ARC-PROPOSAL §2.A vision):

- The recursive helpers in `compiler.talma` that thread
  `(sc fns data vt curConv tail)` through every recursive call
  rewrite to use closures over the shared environment. The
  threadings disappear from each call site; the helpers' bodies
  read `fns`, `data`, `vt` etc. from captured scope.
- The closure feature gets exercised against real code (not
  T13's structural-existence-proof D2 dogfood).
- `compiler.talma` becomes meaningfully shorter and more
  legible at the rewritten sites.

After T14 (in the substrate-honest reframing this PROPOSAL
surfaces — see §8): the actual scope is bounded by what
T13.A's substrate supports without preconditioning L1 + letrec.
The audit's call on which framing T14 lands.

T14 does NOT introduce (in either framing):
- New emit-side mechanics. T13's substrate covers everything
  needed.
- Recursive lambdas at the surface unless §4's L1 finding
  forces L1 to land here.
- Mutual-recursion through closures unless §5's letrec
  finding forces it.
- Allocation-strategy migration (RC, arena). M1 stays.
- Polymorphic / extern-conv / nested-lambda-returning surface
  extensions. Out of scope per ARC-PROPOSAL §9.

## 2. Substrate audit (against T13.A)

### 2.1 What T13.A provides

T13 landed substantial machinery T14 reuses directly:

- **TLambda variant with captures field** (line 438+) carries
  (np, nl, line, col, params, ret, body, captures). The
  captures field is a list of (np, nl, type) Param 3-tuples.
  Synthesizer-generated accessors.
- **DefnEntry with captures + takesClosure** (line 558+).
  Captures populated from the source TLambda for lifted defns;
  takesClosure flag set by liftLambdas Phase 2.
- **`elabLambda` (line 2109)** layers the lambda's params on
  top of the enclosing scope `sc`, producing a body scope where
  free-variable references resolve at elab time. Capture
  analysis happens in `captureRewriteDefns`.
- **`captureRewriteDefns` (line 2870)** — the parallel walker
  per audit-resolved C-f. Walks each user defn body Term tree
  threading a tEnv mirroring tcExpr's tEnv-building shape;
  populates each TLambda's captures field with each captured
  name's (np, nl, type) 3-tuple. Pure functional rewrite.
- **`liftLambdas` (line 3161)** runs Phase 1 (collect TLambdas,
  register lifted FnEntry + DefnEntry pairs) and Phase 2
  (walk programDefns, collect (np, nl) names from every
  TFnRef, set takesClosure=1 on user DefnEntries whose names
  appear).
- **`typeCheckGo` (line 3392)** seeds tEnv with each captured
  name's original type before tcExpr runs on the lifted body.
  No structural-bridge expansion; lifted body type-checks
  naturally.
- **`emitFnRef` and `emitLambdaValue`** both allocate closure
  records (R1 uniform representation). emitFunction synthesizes
  `__closure: Ptr` as block0's first parameter when DefnEntry
  has takesClosure=1.
- **Call-site bundling** at every TCallIndirect /
  TTailCallIndirect: load slot 0 for the fn-ptr; pass the
  closure pointer as args[0]; user args follow.
- **`elabCall` scope fallback** (line 2518): variable-bound
  callees route through TCallIndirect with TVar callee. Per
  C1, always TCallIndirect — TTailCallIndirect for variable-
  bound callees deferred (C2 carry-forward).

### 2.2 What T13.A does NOT provide

The ARC-PROPOSAL §2.A migration vision exposes substrate gaps
T13 explicitly deferred:

- **L1 self-name binder.** A `(fn (x) ... (selfRecur x))` site
  has no syntactic binder for `selfRecur`. T12 PROPOSAL §5.4
  named this as deferred; T13 didn't surface a need (the D2
  dogfood was non-recursive). T14's bulk migration of mutually-
  recursive elab\* helpers makes self-reference load-bearing
  — see §4.
- **Mutual-recursion through closures.** Today's let-binding
  shape `(let f (fn ... ) body)` binds `f` only inside `body`
  — `f`'s own body cannot reference `f`, and a sequence
  `(let f ... (let g (fn ... (f ...)) ...))` binds `g` after
  `f` so `g` can reference `f` but `f` cannot reference `g`.
  Mutual recursion needs either letrec, an explicit fixpoint
  combinator built on top of closure capture, or a different
  binding shape — see §5.
- **TTailCallIndirect for variable-bound callees (C2).**
  T12/T13's elabCall scope fallback always emits TCallIndirect,
  never TTailCallIndirect. Deep recursive calls through a
  variable-bound callee in tail position will stack-grow. Not a
  T13 correctness issue per [[feedback-bug-vs-limitation]];
  becomes load-bearing if T14's migration produces deeply
  recursive sites — see §6.
- **Per-Term-position diagnostics.** Closure-converted recursive
  helpers may produce errors that surface at lifted-defn
  positions rather than user-source positions; T13.A's
  enclosing-defn `(line, col)` shim doesn't extend cleanly to
  lifted bodies. Pre-existing project-level carry-forward; T14
  doesn't escalate it absent specific findings.

### 2.3 The migration target — the elab\* family

The ARC-PROPOSAL §2.A target is the elab\* family threading
`(sc fns data vt curConv tail)`. T13.A's source has this
family in §9 of compiler.talma. The 26 elab-prefixed defns:

```
elabExpr        elabVar         elabForm        elabFormGo
elabLambda      elabDestructureLet              destructScopeExtend
buildDestructBinds              elabLet         elabIf
elabSwitch      elabCases       elabCasesGo     elabOneCase
checkNoDupTag   checkNoDupTagGo isUnderscore    checkPatternBinders
checkPatternBindersAfter        matchScopeExtend buildMatchBinds
isDefaultArm    elabMatchArm    elabMatchArms   elabMatch
elabTuple       elabArgs        elabGetfield    elabAddrof
elabBuiltin     elabCall        elabCallIndirectVar
elabDefnBody    elaborate       elaboratePass1  elaboratePass2
```

(The relay prompt's "24" is approximate; the precise count
above is read from T13.A. Either way, the family is large.)

The threading shape: every defn in `elabExpr`'s recursive
fanout takes `(sc fns data vt curConv tail)` (or a subset) and
threads them down. `fns`, `data`, and `vt` are constant
across the entire elaboration of a single defn body. `sc`
changes at every let / param / pattern binder. `curConv` and
`tail` are call-site contextual.

The migration vision: closure over `(fns data vt)` (the
constants); thread only `(sc curConv tail)` and call-specific
args. Per-call-site thread savings: 3 of the 6-7 args
disappear at every recursive call. ~150 call sites, ~3 args
each → ~450 arg-tokens removed across the family.

But making this happen means converting each elab\* defn into
a closure value (or a closure-equipped variant of itself).
The mutually-recursive callees inside the closures must be
referenceable from within the closure bodies. Today's elab\*
defns are top-level by-name calls; converting them to
closures changes the call shape — which is the substrate
question §4 and §5 address.

## 3. Migration target — what the rewrites look like

Three concrete migration sketches exist for the elab\* family.
Each preconditions different substrate; the audit calls on
which is feasible without T14 first preconditioning new
substrate work.

### 3.1 (M-A) Full closure migration — the ARC-PROPOSAL vision

`elaborate` introduces a let-binding chain that creates a
closure for each elab\* helper, capturing `(fns data vt)`.
Each closure body references the others by their captured
let-bound names. The recursive call threadings disappear:

```
(defn elaborate ((forms i64) (vt i64)) i64
  (let (fns data) (elaboratePass1 forms 0 (listLen forms) ...)
    (let elabExprL  (fn (s sc curConv tail) i64
                       ; references elabFormL, elabVarL, ...)
      (let elabFormL (fn (s sc curConv tail) i64 ...)
        (let elabLetL (fn (s sc curConv tail) i64 ...)
          ...
          (elabPass2L forms 0 ...))))))
```

**Preconditions M-A:**

- **L1 self-name binder.** Each closure must reference itself
  for recursive calls (e.g. `elabExprL` calling itself when
  the surface form is an SList recursing into another SList).
  The let-binding `(let elabExprL (fn ... (elabExprL s sc ...)))`
  doesn't work — `elabExprL` is bound only in the let's body,
  not in the lambda's body that defines it.
- **Letrec or knot-tying.** `elabExprL` calls `elabFormL`;
  `elabFormL` calls `elabExprL`. Sequential let-bindings can't
  produce mutually-visible closures.

Without these preconditions, M-A doesn't compile — it's not
a stage-of-development limitation, it's a design-space
prerequisite the migration would have to invent.

### 3.2 (M-B) Top-level shim with closure-only at user-defns

Keep the top-level elab\* defns as-is (still threading the
full args). Add a thin closure shim at sites where the elab\*
helpers are passed as values — but they're not currently
passed as values, they're called by name.

This shape doesn't actually migrate anything. The closures-
arc dogfood would be vacuous: the closures wrap nothing the
direct calls couldn't do.

### 3.3 (M-C) Partial closure migration — leaf helpers only

Migrate only the elab\* helpers that DON'T recurse back into
the family. From §2.3's enumeration, the leaves include:
`isUnderscore`, `isDefaultArm`, `checkNoDupTag` /
`checkNoDupTagGo` (recurse only into themselves, not the
family), `destructScopeExtend`, `matchScopeExtend`,
`gensymName`, `lambdaName`. These are utilities, not the
recursive heart.

**Cost.** Migration of leaf helpers doesn't deliver the
ARC-PROPOSAL §2.A ergonomic payoff — the threading argument
pattern is in the recursive fanout (`elabExpr`,
`elabFormGo`, `elabLet`, `elabIf`, ...), not the leaves.
Migrating leaves leaves the ergonomic motivation untouched.

**What M-C delivers.** A genuine bulk dogfood of the closure
substrate — multiple sites, real captures, exercised in the
compiler's own source. But not the visible ergonomic shift
the ARC-PROPOSAL framing promised.

### 3.4 (M-D) Re-target the bulk dogfood entirely

If M-A is preconditioned by L1+letrec and M-C delivers
underwhelming ergonomic payoff, the bulk-dogfood site choice
itself becomes audit-relevant. T13.A's source has other
recursive-helper-heavy sites that thread fewer args and don't
require mutual-recursion-through-closures:

- **`captureRewriteDefns` family** (T13's own additions):
  `crwTerm`, `crwTermArgs`, `crwTermArgsGo`, `crwTermCases`,
  `crwTermCasesGo`. Thread `(env fns data)`. Mutually
  recursive — same precondition issue as elab\*.
- **`typeCheckGo` family**: tcExpr, tcCall, tcCallArgs,
  tcCallIndirect, tcCallArgsTypes. Thread `(env fns vt retTy
  line col)`. Mutually recursive — same issue.
- **`emit*` family**: emitValue, emitTail, emitCallArgs,
  emitCallArgsGo. Thread `(ctx eenv fns data feenv)`. Same
  issue.

Every recursive-helper-heavy family in T13.A's source has the
same mutual-recursion-through-closures shape. M-D doesn't
sidestep the precondition; it just relocates the same question.

### 3.5 (M-E) Migrate the constants subset only

Keep the elab\* defns top-level and recursive by name (as today),
but introduce a closure-captured form for sites where ONLY
the constant subset `(fns data vt)` is needed as a unit
without surrounding `sc curConv tail`. Candidates: the
`isFormNamed` checks in `elaboratePass2`, the `expectIdent`
helper, defn-body validation routines.

This is migration-by-helper-introduction rather than
migration-by-rewrite. The original threading shape is
unchanged; new closure-using helpers replace specific call
patterns.

**Cost.** Tiny scope. Likely doesn't qualify as "bulk" by
T6/T8 precedent. The closure feature gets exercised at a
handful of new sites; the ergonomic visible shift is small.

## 4. Substrate finding: L1 self-name binder

T13's freeze documented L1 as deferred ("Lambdas can't
reference themselves at the surface"). T13's structural D2
dogfood didn't surface a need.

T14's bulk migration target — the elab\* family per ARC-
PROPOSAL §2.A — DOES surface the need. Every recursive elab\*
helper that becomes a closure must reference itself for the
recursive call. Without L1, the let-binding shape doesn't
admit self-reference:

```
(let elabExprL (fn (s sc curConv tail) i64
                 ...
                 (elabExprL s sc curConv tail))   ; <-- error
  ...)
```

Inside the lambda body, `elabExprL` is unbound — it's bound
only in the let's body, not in the lambda's body. The
lambda's `bodySc` (under T13's `scopeFromParamsGo params 0
listLen sc`) extends the enclosing scope `sc` with the
lambda's params — but `elabExprL` isn't in `sc` until the
let-binding completes, and the lambda body elaborates BEFORE
the let-binding completes (elabLet elaborates the val term
first, then extends scope, then elaborates the body term).

Three viable L1 surfaces:

- **(L1.a) `(fn-rec name (params) ret-type body)`** — explicit
  named-lambda introducer. The name binds in the body.
  Distinct keyword from `fn` keeps the simple-lambda case
  unchanged. Surface symmetry with `defn`: declared name +
  params + ret + body.
- **(L1.b) `(fn name (params) ret-type body)`** — overload `fn`
  to accept an optional leading name. Subtle parser change
  (lookahead on whether item-1 is an SIdent or SList);
  conflates two surface shapes under one keyword.
- **(L1.c) Implicit self-binding via a special name.** Every
  lambda implicitly binds `__self` (or similar) in its body to
  its own closure value. Zero surface change; usage requires
  the magic name.

L1 alone is mechanically small. The body's TVar reference to
`name` (or `__self`) resolves at elab time to a binding that
didn't exist in T13 — at type-check time it must resolve to
the lambda's own FnType; at emit time the captured name must
resolve to the closure pointer (the same closure being
allocated at the lambda's value position). The implementation
sits in elabLambda's bodySc construction (extend scope with
the self-name), tcExpr's TLambda arm (seed tEnv with self →
own FnType), and emitFunction (the closure pointer is already
allocated as `__closure`; self-reference resolves to it).

But L1 alone doesn't unblock M-A. M-A also needs §5's mutual-
recursion shape.

## 5. Substrate finding: mutual recursion through closures

L1 lets a lambda reference itself. Mutual recursion requires
each lambda to reference its peers. The let-binding sequence

```
(let f (fn ... (... f ... g ...)))    ; <-- g not in scope
  (let g (fn ... (... f ... g ...))   ; <-- f in scope, g not
    ...))
```

binds names sequentially. Each lambda's body sees only the
names bound to its left. For a family of 26 mutually-recursive
elab\* helpers, no left-to-right ordering of let-bindings
produces a scope where every body sees every peer.

Three viable shapes for mutual recursion:

- **(LR-a) `(letrec (b1 v1) (b2 v2) ... body)`** — explicit
  letrec form that binds all names simultaneously. The values
  must all be lambda values (otherwise the binding has
  initialization-order issues). At emit time, all closures
  allocate first, then all closure-pointer captures wire up.
  Substantive parser + elab work; not currently in T13.
- **(LR-b) Top-level closure-binding via a register pass.**
  Each elab\* closure declares its peers as captured names
  resolved post-binding by a fixup pass. Source-level shape
  unchanged from let-chains; semantics: every closure in the
  letrec-equivalent block sees every peer because the fixup
  pass back-patches captures after all closures allocate.
  Heavier substrate machinery.
- **(LR-c) Y-combinator-style explicit fixpoint.** Each elab\*
  helper takes its peers as additional parameters; the
  fixpoint operator at the call site builds the
  mutually-recursive bundle. Requires no new surface, but
  each closure body grows its parameter list — defeats the
  argument-shrinkage motivation for the migration.

Without one of LR-a/b/c (or some variant), M-A doesn't
compile. T13.A doesn't have any of these. T14 implementing
M-A would have to deliver L1 + letrec — substantively more
work than "bulk dogfood."

## 6. Substrate finding: C2 (TCO through variable callees)

T13's freeze named C2 as deferred carry-forward: deep recursive
sites through variable-bound callees in tail position
stack-grow because elabCallIndirectVar always emits
TCallIndirect (never TTailCallIndirect).

T14's migration question: does the rewritten elab\* family
produce deep recursive sites through variable callees?

**If M-A lands.** Yes — every closure-self-call (the
recursive-call sites that were direct TTailCalls under T13.A's
elab\* family) now goes through TCallIndirect with a TVar
callee (the captured self-name from L1). Compilation depth
is bounded by the source AST nesting depth, which is
unbounded in principle. Real source files with deeply-nested
expressions WILL stack-grow.

C2 becomes load-bearing if M-A lands. Either C2 lands as
prerequisite work in T14 (or splits to a sub-tier), or M-A
produces a regression in T13.A's tail-call-correctness that
the chain has held since T1 (per DESIGN.md §2 invariant 6).

**If M-C lands (leaves only).** Probably no — leaf helpers
don't recurse deeply. C2 stays deferred without
load-bearingness from M-C.

**If M-D / M-E lands.** Depends on the scope. Substrate audit
during implementation reads empirically.

The C2 question's answer is bound to the migration scope
choice — the audit picks the migration framing, then the
sub-finding on whether C2 must land here resolves.

## 7. Substrate finding: takesClosure discriminator imprecision

T13's lift Phase 2 marks user-defns whose name appears in any
TFnRef as takesClosure=1. The principle-level discriminator
is "called via TCallIndirect," not "appears as TFnRef." Sets
coincide in T13.A.

T14's bulk migration may surface TFnRef-reaching sites that
don't lead to TCallIndirect (e.g., a closure-captured helper
that's stored as a value and never called). Per [[feedback-
bug-vs-limitation]], frame as stage-of-development if surfaced
— either tighten the discriminator (walk for TCallIndirect
specifically) or accept over-flagging (the discriminator
over-approximates; over-flagged callables emit a `__closure`
parameter that's threaded but unused).

The audit-time read: M-A's closure-captured peers ARE called
via TCallIndirect (the closure-self-call mechanism), so the
sets continue to coincide under M-A. M-C's leaf-only
migration may or may not surface the divergence depending on
which leaves move. Not a load-bearing finding for T14's
scope choice; T14 documents disposition if migration
surfaces a divergence.

## 8. Migration scope — candidates the audit calls

The findings in §4-§7 produce several candidate scopes for
T14, distinguished by what substrate they precondition:

### (S-1) M-A: full elab\* migration. Preconditions L1 + letrec + C2

Preconditions: §4 L1, §5 letrec/knot-tying, §6 C2 (because the
recursive elab\* sites are deep tail calls). Each of L1,
letrec, and C2 is its own substantive substrate work.

If T14 lands S-1, T14's actual substantive scope is L1 +
letrec + C2 + bulk migration. By [[feedback-tier-philosophy]]
("one feature per tier; ≤500 LOC diff"), this is at minimum
4 tiers of work. Either:

- **Single mega-tier.** ~1000+ LOC; violates the soft cap by
  2× and does multiple distinct features. Not acceptable
  under tier discipline.
- **Pre-T14 tiers.** T14a = L1, T14b = letrec, T14c = C2,
  T14d = migration. The closures arc grows from 4 tiers to 7
  tiers. Per [[feedback-no-skipping-ahead]] this is fine —
  arcs grow when substrate demands.
- **Defer M-A.** T14 doesn't land M-A; the closures arc closes
  at the smaller scope. M-A becomes a future arc.

### (S-2) M-C: leaf-helper migration. No new preconditions

Migrate non-recursive elab\* leaves (and analogous leaves in
the tc\*, emit\*, crw\* families). Each migrated site captures
`(fns data vt)` — exercises capture; no L1 / letrec / C2
needed. Probably ~10-20 sites total across the families;
genuine bulk dogfood of the closure substrate.

The ergonomic payoff is bounded — the leaves don't carry the
threading-argument pain. But the dogfood is honest: closures
exist, captures live, captures fire at multiple sites in
self-source.

### (S-3) M-D: re-target to a different family

The crw\* / tc\* / emit\* families have the same mutual-recursion
issue per §3.4. M-D doesn't help.

### (S-4) M-E: constants-only helper introduction

Add closure-using helpers at scattered constant-needed sites.
Tiny scope; arguably not "bulk" by T6/T8 precedent.

### (S-5) Defer T14, close the closures arc at T13

Recognize that ARC-PROPOSAL §2.A's vision preconditions
substrate the arc didn't budget for. Close the closures arc
as a 3-tier arc (T11/T12/T13). The bulk-dogfood-of-closures
question becomes a future arc that includes L1, letrec, and
C2 as its first tiers — naturally, because that's a recursive-
abstraction arc, not a closures-introduction arc.

Per [[feedback-no-skipping-ahead]]: closing the arc at T13
does not skip the bulk-dogfood work. It surfaces in the
right arc — one that earns L1 + letrec + C2 first.

### Recommendation: S-2 (M-C) or S-5 (defer)

The audit calls. Two honest framings:

- **S-2 commits T14 as a small dogfood tier closing the arc.**
  The closures arc nominally completes per the ARC-PROPOSAL
  4-tier sequence. The ergonomic shift the §2.A vision named
  doesn't fully land here — it's documented as carry-forward
  for a future arc that earns L1 + letrec.
- **S-5 closes the arc at T13 with the bulk dogfood deferred.**
  Cleaner per [[feedback-tier-philosophy]] — the closures arc
  delivers what its substrate supports without packing
  precondition work into a single tier. T13 already includes
  the structural D2 dogfood; the closures-arc tier-count is
  3, not 4.

Per [[feedback-option-preservation]] and [[feedback-option-
preservation-is-goal-directed]]: S-1 hard-couples T14 to L1 +
letrec + C2 work. S-2 and S-5 preserve options for a future
recursive-abstraction arc to earn L1 / letrec / C2 in their
own tiers per substrate need. S-1 with sub-tiers is also
option-preserving but spends arc-budget on substrate the arc
didn't budget for.

Per [[feedback-loc-as-soft-bound]]: S-1's ~1000+ LOC across
sub-tiers is signal not gate, but the tier-discipline argument
isn't about LOC — it's about whether L1 + letrec belong in
the closures arc or a successor.

## 9. Tier sequencing — open question

The audit's substantive question is the migration-scope
choice in §8. The tier-sequencing question is downstream of
that choice:

- **If S-1.** Sub-tier sequence: T14a (L1), T14b (letrec),
  T14c (C2), T14d (M-A migration). Arc grows. Each sub-tier
  is its own one-feature-per-tier landing.
- **If S-2.** Single tier landing M-C. Arc closes at T14.
- **If S-5.** No T14. Closures arc closed at T13 (already
  done — T13 IS the freeze tier). The next tier opens a new
  arc per [[project-target-is-fungal]] alignment.

The closures arc's pattern through three tiers has been
"framing correction, not split" — T11, T12, T13 each landed
single tiers despite mid-flight findings. T14 surfaces a
finding of different shape: pre-implementation, the framing
itself is at issue. The ARC-PROPOSAL §2.A vision is
substrate-conditional in ways the arc-shape audit didn't
budget for.

Per [[feedback-bug-vs-limitation]] and [[feedback-decisions-
against-current-state]]: the ARC-PROPOSAL §2.A framing was
right for arc-shape conditions (no closure-capture substrate
to verify against; the migration was framed against "after
B those threadings become closures"). T14's substrate audit
against T13.A's actual capture substrate surfaces that "those
threadings become closures" elides L1 + letrec + C2. The
arc-shape framing wasn't wrong; it was incomplete in a way
that becomes visible only when the substrate is in hand.
This is the same shape as T13's (P1) → (P2) audit course-
correction (PROPOSAL §5 mid-implementation finding: source-
level threading was implicitly committed at audit-time but
emit-time synthesis was the substrate-honest call).

The audit ask in §13 below makes this explicit.

## 10. Diff budget

Estimate by scope choice:

- **S-1 (M-A with sub-tiers).** L1 ≈ 60 LOC; letrec ≈ 200 LOC
  (parser + elab + emit-time closure-bundle allocation +
  back-patching); C2 ≈ 80 LOC (IR rewrite pass on ccTail
  variable callees in tail position); migration ≈ 200 LOC
  (rewrite ~150 elab\* call sites). Total ~540 LOC across 4
  sub-tiers. Per sub-tier well under the soft cap.
- **S-2 (M-C leaves).** ~80-150 LOC: capture-using closure
  rewrites at 10-20 leaf sites, each ~5-10 LOC of source
  change. Significantly under the soft cap.
- **S-5 (defer).** 0 LOC for T14.

Per [[feedback-loc-as-soft-bound]]: signal not gate. The
diff-budget axis isn't load-bearing for the scope choice;
the tier-discipline + option-preservation axes are.

## 11. Bridge required?

By scope choice:

- **S-1.** Each sub-tier independently. T14a (L1) probably
  needs no bridge — the surface adds a new form, T13.A's
  parser doesn't recognize it; bridge writes self-recursive
  sites in the bridge with current-tier `(fn ...)` shape.
  T14b (letrec) likely needs a bridge — letrec is a new
  binding form. T14c (C2) is bridge-free (IR rewrite, no
  surface change). T14d (migration) likely bridge-free —
  pure source-level rewrites of existing forms.
- **S-2.** T13.A parses S-2's source if the migrations are
  done as ordinary captured-let-binding rewrites of leaf
  helpers. No new surface forms; bridge-free.
- **S-5.** N/A.

The bridge question for S-1's sub-tiers is non-trivial — each
sub-tier earns its own bridge analysis. For S-2, bridge-free
is the audit-time read; substrate confirms during
implementation.

## 12. Out of scope (deferred to future arcs)

Per [[feedback-option-preservation]] and ARC-PROPOSAL §9:

- **Currying / partial application.** Per [[project-no-
  currying]], malformed today.
- **Polymorphic closure types.** Polymorphism arc.
- **Effect rows over closures.** Effect-rows arc.
- **RC / arena migration.** Runtime-semantics arc.
- **Stack-allocated non-escaping closures (M3 from ARC-
  PROPOSAL §3).** Optimization; future tier.
- **Per-Term-position diagnostics.** Project-level carry-
  forward.
- **Polymorphic array typing.** Project-level carry-forward
  from the basic-checking arc.
- **Extern-conv FnType surface.** T12 carry-forward; no T14
  interaction expected unless migration touches an extern path.

## 13. Audit asks

The substantive audit question this PROPOSAL surfaces:

1. **(§4-§5, §8) Migration scope.** Which framing does T14
   land?
   - **S-1: M-A full migration.** Closures arc grows to ~7
     tiers (T14a L1, T14b letrec, T14c C2, T14d migration).
     Delivers ARC-PROPOSAL §2.A vision in full.
   - **S-2: M-C leaf migration.** Closures arc closes at T14
     with smaller dogfood scope. ARC-PROPOSAL §2.A vision
     deferred to a future recursive-abstraction arc that
     earns L1 + letrec + C2 first.
   - **S-5: defer T14, close arc at T13.** Closures arc
     closes as a 3-tier arc. Bulk migration deferred entirely
     to a future arc.

   Recommendation: **S-2 or S-5.** The recommendation
   doesn't decide between them — both are honest framings;
   the call is whose hands the arc-closure ceremony belongs
   in (T13's freeze already covered the substrate; T14 under
   S-5 would be a no-op tier).

2. **(§4) L1 surface choice if S-1 lands.** L1.a (`fn-rec`)
   vs L1.b (overload `fn`) vs L1.c (implicit `__self`).
   Recommendation: **L1.a.** Distinct keyword keeps simple
   case unchanged; surface symmetry with `defn`.

3. **(§5) Mutual-recursion shape if S-1 lands.** LR-a
   (explicit letrec) vs LR-b (back-patching) vs LR-c
   (Y-combinator). Recommendation: **LR-a.** Explicit
   surface form; symmetric with letrec in ML-family
   languages per DESIGN.md §1.5.

4. **(§6) C2 disposition.** Lands as T14c sub-tier under S-1;
   stays deferred under S-2 / S-5.

5. **(§7) takesClosure discriminator.** Stage-of-development
   per [[feedback-bug-vs-limitation]] if migration surfaces
   divergence; otherwise stays as-is. Not a scope-choice
   question.

The meta-question per [[feedback-strict-audit-is-the-point]]:
this PROPOSAL surfaces a substrate finding pre-implementation,
distinct from the closures arc's pattern of mid-implementation
revisions. The audit's call on whether the finding is
substrate-correct (M-A really does precondition L1 + letrec
+ C2 in the way §4-§6 claim) or whether the audit-time
substrate read elides options the implementation would
discover.

## 14. Carry-forwards

After T14 freeze (or after T14 = no-op under S-5):

**By scope:**

- **S-1.** T14a-d landing, then closures arc closes. C2
  resolves; L1 and letrec ship.
- **S-2.** Closures arc closes at T14. L1 / letrec / C2
  carry forward to a future recursive-abstraction arc. ARC-
  PROPOSAL §2.A's vision documented as inherited goal of
  that future arc.
- **S-5.** Closures arc closes at T13 (already done). Same
  L1 / letrec / C2 / bulk-migration carry-forwards as S-2.

**Project-level carry-forwards (independent of scope):**

- Pre-existing data-decl-without-malloc-extern crash. Latent
  across nine-or-ten tiers; disposition unchanged.
- Per-Term-position diagnostics. Same status.
- Polymorphic array typing (basic-checking-arc carry-forward).
- Extern-conv FnType surface (T12 carry-forward).

**Next-arc question after closures-arc closure** (per
AUDITOR_HANDOVER.md "What's mid-flight"): plausible
candidates are real-strings, surface-shift, runtime-
semantics, polymorphism/typeclass, module system. Per
[[feedback-no-skipping-ahead]], all foundational arcs land.
The user weighs candidates against compiler.talma's shape
post-arc; don't pre-decide here.
