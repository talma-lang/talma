# RC injection — clauses (2) & (3) enumeration (T15 baseline, T16A closure + T16C dead-path extensions)

Static, closed case-tables over the `Term` tag set. This is the soundness
artifact: the freeze bar rests on these enumerations being exhaustive and
correct, **not** on tests-green. Reviewed before injection code lands.

Anchored to: `(data Term ...)` (compiler.talma line ~532), `crwTerm` (the
rewrite site, ~3481), `emitTail` (the tail-position predicate, ~5730).

> **T16A extension (closure-record drop).** This artifact was authored at
> T15 covering **DataType only**; closures were the §5 leak-by-omission
> deferral. T16A adds **FnType (closure-record) values to the tracked
> set** — the single gate `tyIsDropTracked` (3500) now returns 1 for both
> DataType and FnType, flowing atomically to both the consume-inc
> (`incIfBorrow`, 3561) and scope-end-drop (crwTerm TLet arm, 3611) halves.
> The extension is marked inline below: §1 (producer footnote 2
> discharged), §2 (FnType in the consume tracked set), §3 (the
> FnType-returning-set discharge — **empty, verified against source**),
> §4 (suppression cases are type-agnostic), §5 (the FnType bullet:
> record-drop lands, capture-recursion stays deferred). **Captured heap
> values are NOT reclaimed** — they park at rc ≥ 1 in the same
> characterized donation-leak regime (§7), because `talmaDropClosure`
> frees the record and leaves capture refcounts untouched (T16A
> PROPOSAL §3). The standing-invariant symmetry is preserved by
> construction: one predicate, both halves.

---

## 0. The complete `Term` tag set

```
TLitInt   TVar   TLet   TIf   TCall   TTailCall   TSwitch   TTuple
TGetField   TAddrOf   TBuiltin   TFnRef   TCallIndirect
TTailCallIndirect   TLambda
```
15 variants. Every case-table below is total over these.

## 1. Which Terms produce a HEAP (RC-tracked) value

A value is RC-tracked iff its static type is a **DataType** OR a **FnType**
(closure record). `tyIsDropTracked` (3500) gates on both tags.
[T16A: FnType added — was DataType-only at T15.] `crwTerm` computes the type
of each node; the heap-producing nodes and their producer class:

| Term | crwTerm type | heap? | producer class |
|---|---|---|---|
| TLitInt | Long | no | — |
| TVar | tEnvFind (decl type) | iff DataType | **borrow** (reads a binding; binding still owns) |
| TLet | body's type | iff body heap | transparent (= body's producer) |
| TIf | then-branch type | iff heap | transparent (= arms' producers) |
| TCall | callee's fnSigRet | iff DataType | **owned** (by owned-return contract, §4) |
| TTailCall | callee's fnSigRet | iff DataType | owned (tail — escapes frame) |
| TSwitch | default's type | iff heap | transparent (= arms' producers) |
| TTuple | Long (raw tuple) | no¹ | owned (construction) — but raw tuples are Long, untracked |
| TGetField | Long | no | — (returns Long; not a typed heap value) |
| TAddrOf | Ptr | no | — |
| TBuiltin | Long | no | — |
| TFnRef | FnType | yes² | owned (closure record construction) |
| TCallIndirect | fnTypeRet | iff DataType or FnType | owned |
| TTailCallIndirect | fnTypeRet | iff DataType or FnType | owned |
| TLambda | FnType (ownFnType) | yes² | owned (closure construction) |

¹ A `(data ...)` constructor body is a TTuple, but it's reached via a TCall
to the synthesized constructor — at the *call site* it's a TCall (owned).
The bare TTuple node types as Long (raw scratch tuple) and is not RC-tracked.
² **[T16A — footnote 2 discharged.]** FnType heap values (closures) are now
tracked. TFnRef and TLambda construct a closure record (`emitClosurePtr`,
[refcount|fn_ptr|captures...], born rc=1) and are **owned** producers — same
class as a fresh constructor TCall. A TCallIndirect/TTailCallIndirect whose
callee returns FnType (an FnType `fnTypeRet`) is likewise an owned heap
producer (drop-tracked); at T15 these were tracked only when `fnTypeRet` was
DataType. Per §3 the FnType-returning-defn set is **empty** in this compiler,
so the indirect-FnType-return case is reachable only in principle here, but the
classification is stated for completeness and forward-correctness.

---

## 2. CLAUSE (3): consume-site classification

> **[T16D status of the consume sites.]** This clause names three consume
> sites: (i) TLet binding, (ii) a value passed as a call arg, (iii) a value
> stored into a constructor field or container. At T15/T16a/T16c only (i) was
> implemented (`incIfBorrow` at the TLet arm); (ii) and (iii) were
> **aspirational** (verified: zero call-arg incs in frozen T16c). **T16D
> implements (ii) — the call-arg-transfer position** (non-tail TCall /
> TCallIndirect), via the same `incIfBorrow` predicate; tail-transfer is a move.
> Site (iii) for **raw** containers (TTuple/TBuiltin) stays unimplemented and
> out of scope — incing it does not self-host (the bridged-non-heap-value
> hazard; see the [T16D] arg-inc section in §4). Site (iii) for a `(data)`
> constructor is reached via a TCall to the synthesized constructor, so it IS
> covered by (ii) as of T16D (a ctor-field retention is now inc'd — verified
> 170→7).

**Rule (two outcomes):** at every site that *consumes* a heap-typed value
(TLet binding a value, a value passed as a call arg, a value stored into a
constructor field or container), INC the value iff its producing Term is
**not** in `{TCall, TTailCall, TTuple, TLambda, TFnRef, TCallIndirect,
TTailCallIndirect}` (the owned set) — equivalently, INC iff the producer is
**TVar** or resolves through a **transparent** node (TLet/TIf/TSwitch) to a
TVar leaf.

Soundness is asymmetric: under-inc a borrow → UAF; over-inc → leak. So
"inc unless provably owned" is conservative-safe.

**[T16A.]** This table is **type-agnostic above the gate** and needs no
structural change for FnType. `incIfBorrow` (3561) first checks
`tyIsDropTracked` (now true for FnType), then incs iff the producer is a TVar
(3564) — the owned set below already lists every FnType producer (TLambda,
TFnRef, TCallIndirect, TTailCallIndirect) as **move**. So: a borrow-consumed
closure (an FnType `TVar` re-bound, passed as an arg, or stored) now INCs via
the same generic `talmaIncRc`; a freshly-constructed closure (TLambda/TFnRef)
moves. No inc-site code changes beyond the one-predicate gate. The asymmetry
argument (under-inc → UAF, over-inc → leak) holds identically for FnType.

| producer Term | classification | action |
|---|---|---|
| TVar | borrow | **INC** |
| TCall / TTailCall | owned (contract §4) | move |
| TTuple | owned/raw | move (untracked anyway) |
| TLambda / TFnRef | owned (closure ctor) | move |
| TCallIndirect / TTailCallIndirect | owned (contract §4) | move |
| TLet / TIf / TSwitch | transparent | recurse to producer; INC iff leaf is borrow³ |
| TLitInt/TGetField/TAddrOf/TBuiltin | non-heap | n/a (never RC-consumed) |

³ Conservative simplification: a transparent node MAY be treated as borrow
(INC) unconditionally — over-inc of a definitely-owned conditional leaks, never
UAF. The recurse-to-leaf refinement reduces that leak; it is an optimization,
not required for soundness. **Initial implementation: transparent → INC**
(simplest sound rule), refine later if leak-accounting demands.

**Donation needs NO special case.** A store into an untracked Long container
(listPush/caseCell/bufPush/raw tuple slot) is just a consume:
- donated-by-name `(listPush l x)`, x a TVar → INC → parks at rc≥1 in the
  leak regime (never dec'd by the untracked container; never dangles).
- donated-fresh `(listPush l (ctor..))`, arg a TCall → move → rc=1, leaks.
Both sound under the uniform rule. The container's tracked-ness affects only
the LEAK PROFILE (MT-2 accounting), not UAF-safety.

## 3. CLAUSE (3): the OWNED-RETURN CONTRACT (makes "TCall → owned" true)

"TCall result is owned" holds only if every heap-returning function returns
fresh (rc=1) or incs its borrow before return. Closed obligation — the
complete set of heap-returning defns:

| defn | returns | class | status |
|---|---|---|---|
| `tokAt` → Token | `(listGet toks i)` | borrow | **FIXED**: inlined inc (can't call prelude — hand-written source, refDrop wall) |
| `fnSigToFnType` → Type | `(fnType ...)` | fresh ctor (rc=1) | owned ✓ |
| `fnTypeToParamFnSig` → FnSig | `(fnSig ...)` | fresh ctor (rc=1) | owned ✓ |
| synthesized field accessors → field DataType | `(getField v slot)` borrow | INC'd by accessor-inc ✓ |

**STANDING:** any future heap-returning defn must be audited into this table.

### [T16A] FnType-returning defn set: EMPTY (verified against source)

The contract's hazard is a defn that **returns** a heap value as a borrow
without inc'ing it (the tokAt class). For FnType this hazard is discharged
**pre-flight, not deferred**: the set of defns declaring an FnType **return**
is empty.

Verification (against `talma_tier16a/src/compiler.talma`): `grep "(FnType"`
yields every `(FnType ...)` occurrence. The only one in a defn **signature** is
`applyI64Fn` (946), `((f (FnType (i64) i64)) (x i64)) i64` — FnType in
**parameter** position, return type `i64`. No defn declares an FnType return.
`crwTerm` types a TCall as the callee's **declared** `fnSigRet` (3622–3628), so
only a declared-FnType-return defn could carry the owned-return obligation —
and there are none. Closures in this compiler are produced inline
(TLambda/TFnRef, owned-by-construction rc=1) and consumed locally; none is
threaded out through a function return.

**Consequence:** §3's contract is **vacuously satisfied for FnType** — there is
no tokAt-class borrow-return hazard for closures, because no function returns a
closure. CROSS-LINK A's "value threaded through a returning function" path is
unreachable for FnType. A future tier that introduces an FnType-returning defn
re-opens this row and owes the same fresh-or-inc audit.

| defn returning FnType | — | — | **none (set empty, verified)** |

## 4. CLAUSE (2): scope-end drop

**Rule:** at every `TLet` binding a heap value (DataType **or**, [T16A],
FnType), drop the binding at the let-body's end — UNLESS one of THREE
suppression cases (A: `_` binder, B: tail-spine escape, C: tail-position body).
Drops live in `crwTerm` (where the binding's type is available to name the drop
fn — type is NOT recoverable at emit: TLet has no type field, eenv is
name→vid, feenv is function-typed-only). Placement (suppress-vs-drop) is gated
by `inTail`, a boolean threaded through `crwTerm` exactly as
`elabExpr`/`elabLet`/`elabIf` thread their `tail` param (val→0, body→inherit,
if→fork). See case C.

**[T16A] The three suppression cases are type-agnostic** — they are
name/position predicates (`_`-binder, `tailEscapes`, `inTail`), none of which
inspects the bound type. So they apply to an FnType binding exactly as to a
DataType binding, with no structural change. The only type-dependent step is
which drop fn is named: `buildDropCall` (3507) branches on the type tag —
DataType → `talmaDrop<TypeName>` (per-type walker), FnType →
`talmaDropClosure` (the generic record-drop prelude defn). See §5's FnType
bullet for why the FnType drop is generic (no per-type name is recoverable from
the nameless static `FnType`) and why captures are left untouched.

### Suppression case A — the `_` discard binder
If the binding name is `_` (`sliceEqCstr np nl kwUnderscore`), do NOT inject a
drop. `_` has no referenceable name, and a `_`-bound heap value was already
consumed (donated/moved) at the binding — its RC obligation ended there.

### Suppression case B — escape via the body's tail spine
If the bound value ESCAPES as the let-body's result, dropping it frees the
value the let returns → UAF. Detected by `tailEscapes(body, np, nl)`: walk
the body's tail spine — **the same tree-recursion `emitTail` performs** — and
return 1 iff some tail-leaf is `(TVar np nl)`.

`tailEscapes` recursion (MUST match emitTail's shape exactly, ~5730):

| Term (in tail position) | emitTail does | tailEscapes does |
|---|---|---|
| TLet _ _ _ body | recurse body | recurse body |
| TIf _ th el | recurse th, el | recurse th OR el |
| TSwitch _ cases def | recurse all cases + def | recurse all cases OR def |
| TCall / TTailCall / *Indirect | tail-emit (leaf) | leaf → 0 (see CROSS-LINK A) |
| TVar np' nl' | leaf | leaf → (np',nl') == (np,nl) |
| all other leaves | leaf | leaf → 0 |

**Invariant (the UAF-safety condition the auditor named):** a value `emitTail`
would tail-emit is a value that escapes the frame. `tailEscapes` and
`emitTail` must NOT diverge on what is in tail position — divergence is a UAF
(drop on escaping) or leak (suppress on non-escaping). They cannot share code
(emitTail emits CLIF; tailEscapes is a pure predicate), so the proof is
**structural identity of the recursion shape**: both match the same tags with
the same fork/recurse/leaf structure (table above). This identity is the
review obligation.

**CROSS-LINK A — §4 case B's `TCall → leaf → 0` depends on §3's owned-return
contract.** When the body's tail leaf is a TCall `(f ... x ...)`, `tailEscapes`
returns 0 — "x does not escape as the result." That is sound for x-as-argument
(x consumed as an arg is inc'd by §2 if it's a borrow). But consider a value
threaded THROUGH a function that returns it: `(let y (f x) y)` where `f`
returns its argument (a borrow-returning callee). The let-body's tail leaf is
`(tVar y)`, and y's producer is the TCall `(f x)`. §2 classifies the TCall
result as **owned → move** (no inc); §4 would drop y at scope-end. Both are
sound ONLY IF `(f x)` actually returns an OWNED value — which is **exactly
what §3's owned-return contract guarantees** (every heap-returning fn returns
fresh or incs its borrow before return). If a future heap-returning defn
violates the contract (returns a borrow un-inc'd, as `tokAt` did before its
fix), it breaks BOTH §2 (move of a non-owned value → the value's true owner
and the move-target both later dec → double-free) AND §4 (drop of a value the
true owner still holds → UAF) — at once. **§2's `TCall→move` and §4's
`TCall→leaf→0` are the same single obligation on §3.** A new heap-returning
defn must be audited into §3's table, and that audit discharges both §2 and §4
simultaneously. The contract is not a §3-local concern; it is the shared
precondition of the entire consume+drop discipline.

### Suppression case C — the let-body is in TAIL POSITION
If the let-body is in tail position (`inTail=1`), do NOT inject a drop.
**Why it's not optional — it's a structural impossibility, not a choice:** a
drop must run AFTER the body computes its value but BEFORE the frame is
destroyed. A tail-position body's arms are tail calls (`return_call`) and
noreturn traps (`lexDie`) — they destroy/leave the frame AS they produce
control flow, with no value-merge. Wrapping such a body in a drop
(`(let __t body (let _ drop (tVar __t)))`) forces it into VALUE position,
which demands a merge block every arm jumps to with a result — but a
noreturn arm has no value and a tail-call arm has left the frame. Cranelift
**verifier error** (observed: `Verifier errors in %parseExpr`, where the body
is a tail-position `(match t ...)` with tail-call and trap arms). So a binding
live across a tail call CANNOT be dropped by post-body wrapping; it is
suppressed and LEAKS (extends the donation/leak regime — "values live across
tail calls also leak in T15"; T16 Perceus reclaims them via proper
drop-in-tail-position). Detected by the threaded `inTail` flag, NOT by
inspecting the body (crwTerm sets inTail as it descends, mirroring elab).

**INVARIANT — `inTail` must agree with emit's `emitTail` on what is tail
(the auditor's three-pass precision).** There are now THREE tail-position
computations: elab's threaded `tail`, crwTerm's new `inTail`, emit's
`emitTail` dispatch (~5730). If crwTerm's `inTail` DISAGREES with emit's
actual tail-emission:
- crwTerm says value (inTail=0) → injects a drop; emit tail-emits the body →
  **verifier error returns** (drop-wrap forced value-position onto a tail body).
- crwTerm says tail (inTail=1) → suppresses; emit value-emits → **leak** (a
  droppable binding never dropped).
So crwTerm's `inTail` propagation MUST be structurally identical to
`emitTail`'s tail-position walk: TLet→body is tail iff the let is tail;
TIf→both arms inherit; TSwitch→all arms+def inherit; the let-VALUE and all
non-tail sub-positions are inTail=0. This is the SAME obligation as
tailEscapes-vs-emitTail (case B), now at a second site. Both crwTerm's
`inTail` thread and `tailEscapes` are pinned to emit's tail predicate; all
three structures must match. **Review obligation: confirm crwTerm's inTail
propagation == emitTail's recursion == elab's tail propagation.**

### The transformation (when no suppression applies)
`(let x val body)` with x:DataType, x ≠ `_`, not tail-escaping, **inTail=0** →
```
(let x val
  (let __t-L-C body                      ; bind body's result
    (let _ (talmaDrop<TypeName> (tVar x)) ; drop x
      (tVar __t-L-C))))                  ; yield body's result
```
The injected `talmaDrop<TypeName>` resolves at emit time (synthesized by
appendDropWalkers into forms before crwTerm). No bootstrap wall — generated
by crwTerm at runtime, not present in source text.

**CROSS-LINK B — the injector's own temp `__t-L-C` must not receive its own
scope-end drop (else double-free).** `__t-L-C` binds `body`'s result, which is
heap-typed (`bty` is DataType) — so it IS a heap binding and WOULD be a
drop candidate if classified. Its disposition:

1. **Exempt by construction (primary).** `crwTerm` is single-pass: the TLet
   arm recurses on the ORIGINAL `val`/`body`, then the injector wraps the
   already-rewritten `newBody` post-recursion. The `__t-L-C` binding is built
   fresh by the injector and is **never re-fed to `crwTerm`** — there is no
   re-entrant walk over injected output, so `__t-L-C` is never classified and
   never receives a drop. (Verified: no crwTerm path re-processes its own
   output; injection happens after the recursive crwTerm calls return.)
2. **Self-consistent even if re-walked (secondary).** Were `__t-L-C` ever
   classified, its let-body is `(let _ (talmaDrop<T> (tVar x)) (tVar __t-L-C))`,
   whose tail leaf is `(tVar __t-L-C)` — a TVar-name-match → suppression case B
   → no drop. So the rule does not double-drop its own temp even under
   hypothetical re-entrancy.

The `(let _ (talmaDrop<T> (tVar x)) ...)` inner binding uses `_` → suppression
case A → no drop on it either. So every binding the injector introduces is
drop-exempt: `__t-L-C` by construction (1)/rule (2), the inner `_` by case A.
No injected binding receives a scope-end drop. **Disposition on the record.**

### Function-body params
Heap-typed params drop at function-body-end, except tail-transferred (the
function-result tail-transfer the discipline already excepts, same emitTail
predicate). **Deferred to a follow-on step** — this artifact covers TLet
scope-end drop first; param-drop reuses tailEscapes on the function body.

**STANDING INVARIANT (the leak-by-omission symmetry):** consume-inc
(`incIfBorrow`, ~3562) and scope-end-drop (~3611) MUST stay gated by the
SAME predicate `tyIsDropTracked` (3500). Anything outside the gate is omitted
from BOTH halves and therefore cannot imbalance (no inc without a matching
dec-path, no dec without a matching inc-path). This is what makes
closure/param leak-by-omission sound *unconditionally* (§5). When a future
tier adds FnType (or any type) to the tracked set, it must join BOTH halves
atomically — extend the one predicate, not one call site — or the symmetry
breaks and the omitted-set soundness argument fails.

**[T16A — discharged correctly.]** FnType joined the tracked set exactly as
this invariant requires: `tyIsDropTracked` (3500) extended to
`(ior DataType FnType)` — the one predicate, edited once. Verified it is
referenced at exactly three sites (3500 def, 3562 inc gate, 3611 drop gate), so
the extension flips BOTH halves with no third site to forget. Param-drop
remains the omitted half for params (still leak-by-omission sound, deferred to
tier B); captures remain omitted (closure-drop frees the record only — §5
FnType bullet). The symmetry holds at the closure-record level.

### [T16C] Caller-side dead-path drop (total absence)

T15 places a scope-end drop only when `inTail=0` (the TLet drop above). When
`inTail=1` (every function body; every tail-position let-body), the drop is
SUPPRESSED — so a binding **dead on a non-tail branch** of a tail-position
body never drops and leaks. T16C reclaims that leak with a second placement,
**purely additive** to the T15 path:

**Rule (total absence).** For a tracked, non-`_` binding `(np,nl)` whose T15
scope-end drop is suppressed, descend the body and inject a drop at each
**maximal sub-position where `(np,nl)` is TOTALLY ABSENT** — `¬usedBelow(node)`
— AND the node is **value-emittable** (no tail call in its tail position).
`usedBelow` (the structural occurrence predicate) and `valueEmittable` are the
two new predicates; `placeDeadDrop` is the descent.

**Why total absence, not "dead after last use" (finding 5, verified UAF).**
Retain-vs-borrow is **undeterminable from call position**: `listPush` does
`storeI64 x` into the list it returns (RETAINS its arg); `useBox` reads and
discards (BORROWS); **both are non-tail calls.** A drop placed after a value
was passed to a call — on the theory the callee borrowed — double-frees when
the callee actually retained (verified: box stored into a cell then dropped,
read back via the cell → exit 170 = 0xAA poison-UAF). So a drop is sound ONLY
where the name does not appear at all on the path: total absence subsumes
¬use, ¬return, ¬tail-transfer, AND ¬retain, and needs ZERO callee knowledge.
The descent enforces this by NOT descending past a sub-term where the name
appears (TLet-val use, TIf-cond/TSwitch-scr use → stop; the construct keeps
the value).

**`valueEmittable` (the precise-tail guard).** `wrapScopeEndDrop` forces the
wrapped node into VALUE position (`(let __t node ...)`), and `emitValue` TRAPS
on TTailCall/TTailCallIndirect (they belong only in tail position) — the T15
precise-tail / verifier-error finding. So a drop wraps a node only when the
node's tail positions contain no tail call; an absent-but-tail-call node is
left undropped (leak, sound, as T15). This is the §5 precise-tail refinement
landing as part of C (a tail-position *leaf* body is drop-placeable; a
tail-CALL arm is not).

**`usedBelow` totality (the no-double-free core).** Mirrors `collectFreeVars`'s
tag coverage reduced to a single-name boolean, **but recurses TLambda bodies**
(a value captured by a lambda on the arm is live — verified exit 7) where
`collectFreeVars` skips them for capture-dedup. Sound because C runs inside
`captureRewriteDefns`, BEFORE `liftLambdas`, so the lambda body is still inline
(the captured TVar is a literal sub-term). Bias-to-over-detect: a false "used"
leaks (sound); a false "absent" UAFs — so `usedBelow` counts when uncertain
(recursing the lambda body may false-match a shadowed param → leak, never
under-detects).

**No double-drop.** C's placement runs ONLY on the path where T15's scope-end
drop did NOT fire (the `inTail≠0`-or-tail-escapes else-branch of the TLet arm),
so the two placements are disjoint by construction — no binding is dropped by
both.

### STANDING PRECONDITION FOR THE ARG-INC / PARAM-DROP TIER (finding 4, latent UAF)

**T15's `inTail=0` scope-end drop is TRANSFER-BLIND.** It drops a heap binding
at scope-end whenever `inTail=0 ∧ tracked ∧ ¬_ ∧ ¬tailEscapes`, and
`tailEscapes` only checks tail-leaf-reach — a value passed to a callee **as a
call arg** is not detected. So T15 already emits `call useBox(b); call
talmaDropBox(b)` (verified in IR). This is sound **only** while no callee drops
its params (the mutual-absence balance: callees borrow). **The tier that
introduces arg-inc — and thereby param-drop (a callee dropping its own param) —
MUST first retrofit this T15 drop to be transfer-aware** (suppress the
scope-end drop on a path where the value was transferred), or the existing drop
double-frees. T16C does NOT fix this (it cannot fire until arg-inc exists;
fixing ahead of the activating feature is the inverse of verify-inc-before-
drop). Recorded here so the hazard is an inherited precondition, not a UAF
rediscovered as a crash later. (Same shelf as finding 6 below.)

### [T16D] ARG-PASS OWNERSHIP ACCOUNTING (arg-inc) — discharges §2, RESOLVES finding 4

This section discharges §2's aspirational "arg-pass is an inc'd consume" line
(verified **unimplemented** in frozen T16c — zero `talmaIncRc` calls in any
call's arg position) and resolves the standing precondition above. The
precondition's framing — "MUST retrofit this T15 drop to be transfer-aware" —
**presumed scheme (b) (suppress-on-transfer). That presumption is corrected
here: T16D fixes the hazard by scheme (a) (balance-by-inc), leaving the T15
drop unchanged.** Both schemes were on the table; substrate (and a fired-
instrument probe matrix) decided (a). See T16D PROPOSAL §0.

**The hazard fires TODAY (not merely latent — re-characterized).** The
precondition said the transfer-blind drop is "sound only while no callee drops
its params." Verified stronger: it is unsound *today* whenever a callee
**retains** its arg (no param-drop needed). `stash`/`listPush`/`(data)`-ctor
all `storeI64` their arg into a container they return; with the arg un-inc'd,
the scope-end drop frees a value the container still holds. **Fired: exit 170 =
0xAA poison-UAF under frozen T16c** (PROPOSAL §1.2). So finding 4 was a live
UAF in the frozen tier, not a future one.

**Rule (CLAUSE (3) extended to the arg-transfer consume site).** At a heap-
typed value passed as an argument to a **non-tail** call (`TCall` /
`TCallIndirect`) where the caller's binding stays live, INC the value iff its
producer is a borrow (TVar) — i.e. apply `incIfBorrow` (the SAME single-gate
predicate used at the TLet consume site: `tyIsDropTracked` AND TVar-producer).
Owned producers (a fresh ctor TCall, a TLambda, …) move. The inc's balancing
consumer is **T15's existing `inTail=0` scope-end drop on that binding** — the
inc creates exactly the reference the drop releases. No drop change.

**Move (no inc) cases:**
- **Tail-transfer** (`TTailCall` / `TTailCallIndirect` args): the frame is gone
  after the tail call; the caller's scope-end drop is already suppressed
  (`inTail=1`); the callee owns the sole reference. Incing would leak.
- **Raw-container donation** (`TTuple` elements, `TBuiltin` operands): OUT OF
  SCOPE, and the boundary is **empirical, not asserted**. A probe that inc'd
  TTuple elements **segfaulted the self-compile** — raw-tuple elements in the
  compiler's own source carry bridged non-heap Long values (the
  [project-t15-rc-injection-architecture] hazard class: RC-op on a bridged
  non-heap word corrupts p-8). So raw-container donation stays in the §7
  donation leak regime; only genuine typed-heap-ref call-arg transfer is inc'd.

**Closed disposition table over the six arg-bearing Term positions:**

| Term position | incArgs | class |
|---|---|---|
| TCall (direct call) | INC borrows | transfer — callee owns |
| TCallIndirect | INC borrows | transfer — callee owns |
| TTailCall | move (0) | tail-transfer; frame gone |
| TTailCallIndirect | move (0) | tail-transfer; frame gone |
| TTuple (raw tuple elem) | move (0) | donation (§7); does not self-host if inc'd |
| TBuiltin (operand) | move (0) | Long/ptr scratch, not an owned heap ref |

**Soundness (verified against fired instruments, PROPOSAL §1.4):**
- retain into a container, non-tail scope: T16c **170 UAF** → T16D **7 sound**
  (inc balances the scope-end drop; container holds a live ref).
- heap value into a `(data)` field via ctor: T16c **170** → T16D **7**.
- same box → two param-dropping callees (the param-drop precondition): T16c
  **177 double-free** → T16D **14** (each callee-drop balanced by a pass-inc).
- borrow, non-tail scope: T16c **42 reclaim** → T16D **42 but leaks +1** (the
  owned-args tradeoff: "inc unless provably a move" can't know the callee
  borrows; over-inc → leak, sound; reclaimed by a future borrow-inference tier).
- tail-transfer move: **7 → 7** (untouched).

**STANDING-INVARIANT preservation.** Arg-inc adds NO gate and NO RC fn — it
reuses `incIfBorrow`, so consume-inc (both at TLet and now at the arg-transfer
site) and scope-end drop remain gated by the SINGLE `tyIsDropTracked` predicate.
The inc-and-its-balancing-drop-land-together discipline holds **by
construction**: arg-inc creates no new consumer; every reference it creates is
consumed by an already-present scope-end drop or a container-lifecycle release
(PROPOSAL §2.3). It is balanced standalone — not waiting on param-drop.

**RESOLVES the precondition; param-drop now rides this.** Finding 4 is closed.
Param-drop (next tier) is a clean rider: a callee may now soundly drop its own
param because the caller inc'd on pass. Param-drop adds a callee-side drop and
must NOT inc (it consumes arg-inc's references); it redirects a subset of
arg-inc's already-balanced consumers to the callee side without adding
unbalanced incs.

**FnType (closures) covered for free.** A borrowed-closure arg is inc'd by the
same `incIfBorrow` (FnType is in `tyIsDropTracked`), balanced by the same
`talmaDropClosure` scope-end drop. No closure-specific arg-inc code.

### [T16F] BORROW-INFERENCE — the borrow/own distinction; elides arg-inc on proven borrows

The arc's watershed (PERCEUS_RC_ARC_ROADMAP fourth form): caller-side
reclamation (A + C + arg-inc) is as far as RC goes without distinguishing
borrowed from owned. T16F supplies that distinction as a structural per-parameter
escape analysis, and uses it to **elide** arg-inc where a callee provably only
borrows — eliminating arg-inc's named +1 over-inc leak (turning it into
reclamation). This is Perceus's borrow analysis on Talma's tree-walk substrate.

**The classification rule (`paramEscapes`, a Term-tag walk mirroring `usedBelow`).**
A callee parameter `p` is BORROWED iff every occurrence of `p` in the callee body
is in a provably-borrow position. The conservative first cut recognizes exactly
ONE such position:

| occurrence of `p` | class |
|---|---|
| `(TGetField (TVar p) i)` — direct field read | **BORROW** (the only proven-borrow position) |
| bare `(TVar p)` anywhere else (returned / let-val / etc.) | escape |
| `p` as an arg to any TCall/TTailCall/indirect | escape (transfer; no fixpoint yet) |
| `p` in any `TBuiltin` operand | escape — **`storeI64`/`storePtr` RETAIN** |
| `p` as a TTuple element / TLambda capture | escape (retain/capture) |

`paramEscapes(body, p) → 1` (escape) if ANY occurrence is non-borrow; a param is
borrowed iff it returns 0.

**CONSERVATIVE-TO-BORROW (the hard invariant — sound-relative-to-T16d by
construction).** The asymmetry is the arc's: under-counting ownership UAFs,
over-counting leaks. So the analysis classifies **escape** whenever uncertain —
`paramEscapes` returns 0 (elide the inc) ONLY for the unambiguous
TGetField-target read; every other position, and every unknown callee
(extern/indirect/not-in-table → escape-mask 0 → inc all), keeps the inc exactly
as T16d. The tier therefore only ever **removes** an inc it can **prove** is a
borrow; it never adds one on a guess. Worst case it proves nothing and is
byte-identical to T16d (still self-hosts). A borrow-as-owned misclassification
(eliding an escaping param's inc) would UAF — verified it does NOT happen across
return / store-retain / let-alias / tail-transfer / shadow escape forms (gate
15b + probe matrix).

**The elision and its balance (leak → reclamation, the scope-end drop
unchanged).** A borrow-signature table (`buildBorrowSigs`, run before crwDefns
over the original bodies) maps each callee `(np,nl)` → a per-param escape-mask.
Threaded as `borrows` through crwTerm; at a non-tail `TCall`, `crwTermArgsGo`
incs arg `i` iff the callee's `escMask[i]==1` (or the callee is unknown). Eliding
a borrow param's inc leaves the caller's scope-end drop intact:
- T16d: bind `b` rc1 → inc-at-pass rc2 → callee borrows → scope-end drop rc2→1 →
  **leak +1**.
- T16F: bind `b` rc1 → **no inc** → callee borrows → scope-end drop rc1→0 →
  **reclaimed.**
No reference is left without a consumer; one is avoided. The
inc-and-balancing-drop discipline holds — the tier removes incs, never decs; no
drop is added, so no over-drop is possible (dec-below-zero / MT-2 green).

**No call-graph fixpoint yet (named conservatism, a clean following refinement).**
The cut does not trace borrow *through* a call: `(mkX b)` passes `b` to the
accessor call, so `b` is escape even though `mkX` borrows. The fixpoint (prove
`mkX` borrows → its callers' args borrow) strictly widens the proven-borrow set
without changing the soundness argument. The single-pass cut already elides 533
of 785 self-compile inc sites (−68%) via direct slot/field-read params.

**Disposition unchanged for non-call sites:** tail-call args still move (no inc);
TTuple/TBuiltin still never inc (donation/scratch, the T16d self-host boundary).
FnType params are covered by the same mask (no closure-specific code).

**Rides this (named, not in T16F):** param-drop (the own side — a callee
dropping a genuinely-owned param, the feature T16e found had no home under scheme
(a)); Perceus reuse (needs an owned predecessor — borrow-inference is what could
let a pass own-and-consume its input; constructed-program dogfood per the
inherited finding).

### [T16H] BORROW-THROUGH-A-CALL FIXPOINT — call-graph borrow analysis; the ownership signal

T16f's `paramEscapes` is single-pass and caller-blind: it calls `(mkX b)` an
escape because it cannot see that `mkX` only borrows `b`. T16H generalizes it to
a **call-graph fixpoint** (`paramEscapesFix` iterated to convergence): a param
passed only to borrowing callees (transitively, through recursion) is itself
proven borrow. Two jobs: (1) reclaim the borrow-through-a-call over-inc beyond
T16f (252→124 self-emit inc sites, −51%); (2) expose the **per-call-site
callee-ownership signal** param-drop needs (the T16g finding).

**The rule (one change from `paramEscapes`).** Identical to T16f's escape
predicate EXCEPT the call-arg arms: a param passed as arg `j` to a KNOWN callee
`C` escapes iff `calleeParamEscapes(sigs, C, j)` (the current signature),
instead of "any call-arg escapes". This holds for **both TCall and TTailCall** —
the tail-call "move" is about inc-at-pass disposition, NOT about whether the
value escapes the current frame; a value tail-passed to a borrowing callee does
not escape (`useBox=(mkX b)` borrows; `useBox=(idBox b)` escapes — idBox returns
its arg). Indirect/extern/unknown callees → escape (no signature).

**Convergence (greatest fixpoint, optimistic).** Masks start all-0 (borrow);
each iteration recomputes every param's bit, flipping only 0→1 (escape) as
evidence forces (monotone OR-accumulation). Terminates (finite bits). A
self/mutually-recursive borrow that no evidence forces STAYS borrow (the point);
a recursive escape is forced to escape and propagates around the cycle.
Conservative-at-convergence = escape (unknown callee forces escape, never a
borrow guess). Sound ONLY because iteration runs to convergence before the table
is consumed.

**EVERY param's bit is computed, regardless of declared type** (the T16H bug
fix). A callee's param-escape is a property of the BODY; the declared type lies
under the Long-bridge — a synthesized drop-walker declares `(p i64)` yet returns
/ frees its arg (escape). Gating signature construction on `tyIsDropTracked`
left such a param at the optimistic borrow default → a caller passing a heap
value to it (`consumeBox → talmaDropBox`) wrongly elided its inc → double-free
(fired: alias_paramdrop 177). The `tyIsDropTracked` gate belongs at the CALLER's
elision (`incIfBorrow`), NOT at signature construction.

**THE OWNERSHIP SIGNAL (exposed for param-drop, verified per-call-site-complete).**
The converged signature is the complete callee-ownership signal:
`calleeParamEscapes(sigs, C, j) == 0` ⟹ callee BORROWS param j ⟹ param-drop must
NOT drop it; `== 1` ⟹ callee OWNS it ⟹ droppable where dead-and-not-escaping.
Per-call-site-complete because the fixpoint makes caller behavior UNIFORM: a
param any caller borrows is *classified* borrow (signal 0), so the only params
signalled owned (1) are owned at ALL call sites — a fresh-owned caller passes an
owned value (no inc), a borrow caller incs under scheme (a); both give the callee
an owned reference (verified: ownsig, both caller forms, exit 106). This closes
the T16g gap (escape-classification ≠ ownership): the fixpoint's classification
IS ownership, because borrow-through-a-call is now seen.

**Reclamation/soundness (fired):** borrow-through-a-call elided (252→124);
recursive-escape stays escape (rec_escape, inc kept); the T16g refuting shape
converges to borrow (nameshape, inc 1→0); all arg-inc/borrow-inference
regressions green. Elision turns the over-inc into reclamation exactly as T16f
(the scope-end drop, unchanged, reclaims rc 1→0 instead of 2→1).

### [T16I] PARAM-DROP — a callee drops an owned dead param (RC-for-params closed)

The arc's nominal milestone, landed on the eighth attempt — the first on a
per-call-site-complete ownership signal (T16h's fixpoint). A callee drops param
`p` iff: (1) `tyIsDropTracked(p)`; (2) `calleeParamEscapes(borrows, self, j)==1`
(the fixpoint proved the callee OWNS p — not a borrow-through-a-call); and (3)
`placeDeadDrop` finds a dead-not-escaping value-emittable sub-position (C's
machinery, reused unchanged, applied to the param binding-site).

**The borrow-class exclusion (the eighth-attempt UAF guard).** `==0` params are
EXCLUDED: the fixpoint proved the callee borrows them (the caller owns them);
dropping one frees a value the caller still holds — the UAF that refuted
param-drop seven times (T16e: callee borrows under scheme a; T16g: escape-
classified-but-unowned, a borrow-through-a-call the single-pass couldn't see).
The fixpoint now SEES those borrows and classifies them `==0`, so the `==1` gate
excludes exactly the dangerous params. Verified: a borrow-through param (read via
an accessor + tail-recursion) is `==0`, not dropped (gate 17b, clean exit 7).

**Why `==1` is a sound DROP license (per-caller-form balance, fired).** Under the
fixpoint + scheme (a), an `==1` param receives an OWNED reference from EVERY
caller form: a fresh-owned caller passes an owned value (no inc); a borrow caller
incs under scheme (a). param-drop drops on a path where p is DEAD (placeDeadDrop
absence) — so that owned reference is consumed by nothing else there. The
caller-binding-drop and the callee-param-drop are DIFFERENT references (the inc
created the callee's; the binding owns the caller's) — verified by a clean run
across both caller forms (drop_owned, exit 106). On p's escape (live) paths
placeDeadDrop does not fire.

**The value-emittable guard.** A drop wraps only a value-emittable node (frame
survives to run the drop before returning). An owned param dead only on a
tail-call path stays a leak (sound, as T15/C) — verified: dead-branch=`(mk 99)`
tail-call → no drop; dead-branch=literal leaf → drop fires (pd_fires vs
pd_fires2, exit 99).

**Classification stability.** param-drop injects after the fixpoint ran on the
original bodies. The injected drop lands only on a DEAD path, adding no escape on
a live path, and is itself a consuming call — so an `==1` param stays `==1` under
re-analysis. The self-host fixed-point (gate 8) confirms.

**Honest reclamation: VACUOUS on the self-compile** (23→23 drop call sites; cA==cB)
— the compiler's owned params rarely have a value-emittable dead branch (they
escape on value paths; dead branches tend to be tail-calls). Real (gate 17a fires
on a constructed program) but the milestone is RC-for-params CLOSED soundly, not
a self-compile number — same character as T16c. Residual leaks (owned params dead
only on tail-call paths; borrow params by design; donations) are the unchanged
characterized non-balancing set.

**RC-for-params is now closed:** A (closure-record) + C (caller dead-path) +
arg-inc + borrow-inference + fixpoint + param-drop close the tracked-set
lifecycle for the params the analysis proves owned-and-dead. Remaining: Perceus
reuse (same fixpoint ownership analysis; constructed-program dogfood) and
capture-recurse (the layout change).

### KNOWN LATENT BUG: nested lambda-in-lambda capture-through (finding 6)

A value captured by an **inner** lambda nested inside an **outer** lambda emits
an invalid vid in frozen T16a — the outer lambda's closure construction does
`store.i64 v-1, v3+16` (`v-1` is not a real vid); the capture-through doesn't
thread, producing malformed CLIF that fails to link. Single-level capture works
(verified exit 7); only nested-through is broken. Consistent with
`collectFreeVars`'s deliberate nested-TLambda skip (T13: "doesn't exercise
nested lambdas") — the compiler self-hosts because its own source has no
nested capture-through, so the bug is gated out of the self-compile. **Not
T16C's to fix** (it predates C; C adds no nested lambdas, and C's `usedBelow`
recurses lambda bodies so it over-detects safely even on the unsupported nested
case — a leak, never a UAF). Recorded for whichever future tier surfaces nested
closures.

## 5. Deferred (not in this enumeration) — each a SOUND leak-by-omission

- **FnType/closure RECORD drop** — **[T16A] LANDED.** `tyIsDropTracked` now
  gates FnType too, so the closure record is fully tracked: consume-inc on a
  borrowed closure, scope-end drop via `talmaDropClosure` (the generic prelude
  record-drop: dec the `p-8` refcount, free the allocation at zero). Record-
  level inc/drop symmetry is complete; sharing is handled (dec-below-zero
  guards the missed-inc). The closure sharing test (T16A check-step step) fires
  the instrument on an induced missed-closure-inc.
  - **Capture-recursive drop — STILL DEFERRED** (the residual leak this tier
    leaves). `talmaDropClosure` is **generic** — it frees the record and
    **leaves every capture's refcount untouched**. It must: a captured heap
    value's true owner (the enclosing binding, or another sharing closure)
    still holds and will dec at its own scope-end, so a closure-drop dec
    without recursion would be a double-free. Freeing the record discards the
    capture-pointer copies stored in the record's slots (`emitClosureCaptureStores`
    stores pointers by value), NOT the pointed-to allocations — those park at
    rc ≥ 1, in the same characterized donation-leak regime (§7). No dangle, no
    double-free, shared or not.
  - **Why generic, not per-type.** A per-defn capture-recursive walker is **not
    dispatchable from the drop site**: `buildDropCall` derives the DataType
    walker name from `synthDropName(getField ty 1, getField ty 2)` — name
    slices for a `DataType`, but `params`/`nParams` for a nameless `FnType`
    (Type decl 668/669). Two lambdas with the same signature but different
    captures share one `FnType`; no per-defn/per-signature name is recoverable
    at the drop site. Capture recursion needs per-VALUE dispatch info (a
    scan/drop fn-ptr stored IN the record) — a layout change shifting the `p-8`
    refcount convention and `fn_ptr@payload-0` (T13 R1 / T14b
    recoverIndirectCallSig). That is a substrate-distinct later refinement
    (parallel to transparent-recurse-to-leaf), recorded in
    `docs/PERCEUS_RC_ARC_ROADMAP.md`, NOT a tier-A fold-in.
  - Still verified: NO `(data ...)` field is FnType-typed (decision 2), so the
    DataType walkers never recurse into a closure — the DataType drop paths are
    untouched by this tier.
- **Param-drop at function-body-end** — DEFERRED, sound-but-leaky, and
  **re-scoped (2026-06-03): rides arg-inc, NOT T16C.** A callee dropping its
  own param assumes ownership; args are never inc'd (`incIfBorrow` fires only
  at the TLet binding), so a value aliased to N param-dropping callees gives N
  drops of rc=1 → double-free (verified exit 170). Param-drop therefore depends
  on a separate arg-inc feature, not on the last-use/dead-path tier. Until then
  a heap param leaks (sound, donation regime). See the STANDING PRECONDITION in
  §4 — arg-inc must also retrofit the transfer-blind T15 drop.
- **Transparent-node recurse-to-leaf** (§2) — **[T16C] SUBSUMED.** C's
  total-absence placement drops a value on any branch where it's absent,
  which covers the transparent-over-inc-leak's drop-where-dead intent. Leak
  reduction, not soundness; landed as part of C's dead-path placement.
- **inTail over-suppression** (§4 case C) — **[T16C] SUBSUMED for the
  dead-branch case.** C places a drop at value-emittable absent sub-positions
  of a tail-position body (the precise-tail LEAF case: a tail-position leaf is
  drop-placeable, a tail-CALL arm is not — `valueEmittable` guards this). The
  remaining over-suppression (a binding live across a genuine tail call) stays
  a leak, sound, and is the drop-in-tail-position case last-use-after-arg-inc
  or Perceus reclaims.
- **Last-use refinement (R-d-last-use)** — **[T16C] PARTIAL.** C lands the
  caller-side dead-path half (drop where totally absent on a branch). The
  pre-transfer last-use half (drop right after the genuine last *use*, even
  when the value appeared earlier on the path) needs arg-inc / callee retain
  knowledge and is deferred with param-drop.

## 6. Soundness summary (the closed argument)
- (1) heap-ness totality: RC ops fire only on DataType **and FnType** values
  (§1), all headered — DataType via emitTuple's header (F-1 audit +
  speculative-accessor sweep), FnType via `emitClosurePtr`'s
  [refcount|fn_ptr|captures] header (born rc=1). [T16A]
- (2) every owned binding drops exactly once: dropped at scope-end unless
  it escapes (tail spine, suppression B) or has no name (`_`, suppression A).
  Escaping values are dropped by their eventual owner (caller, via the
  contract §3) or leak in the untracked regime (donation, §2). [T16A: holds
  for FnType bindings — suppression cases are type-agnostic (§4); the FnType-
  returning-defn set is empty (§3), so the escape-through-return path is
  closed for closures.]
- (3) every borrow-consume incs (§2), every heap-returning fn yields owned
  (§3) → no consume frees a value another holder still owns.
- Donations leak (rc parked ≥1), never dangle. MT-2 asserts balance over the
  tracked-and-reclaimed set; donations + transparent-over-inc **+ [T16A]
  closure captures** are the statically-characterized non-balancing set.
- [T16A] **closure-record reclamation balances** (inc on borrow, dec at
  scope-end, free at zero); **closure captures leak** (record-drop leaves them
  untouched — §5 FnType bullet), a characterized non-balancing set excluded
  from MT-2's balance assertion exactly like donations.

## 7. Test-expectation note (so MT-2 / the sharing test don't red on by-design leaks)

The KNOWN non-balancing set — values that intentionally end the run with
rc ≥ 1 — is statically characterized, not fuzzy:
- **Donations**: any heap value stored into an untracked Long container
  (listPush/caseCell/bufPush/raw tuple slot). The container never dec's;
  the value parks at rc ≥ 1. (Pervasive in this compiler — most IR.)
- **Transparent-over-inc**: a definitely-owned value consumed through a
  TLet/TIf/TSwitch producer, INC'd by §2's conservative transparent→INC
  rule, leaks the extra ref. (Rare; removed by the recurse-to-leaf
  refinement, §5.)
- **[T16A] Closure captures**: a heap value captured into a closure record
  parks at rc ≥ 1 — `talmaDropClosure` frees the record but leaves capture
  refcounts untouched (§5 FnType bullet). The closure RECORD itself balances
  (tracked); its captured heap values are the leak. Reclaimed by the deferred
  capture-recursion refinement. Donation-shaped: rc parked, never dangles.

**MT-2 (refcount balance) therefore asserts balance over the
TRACKED-AND-RECLAIMED set, not all allocations.** It must NOT assert
"all rc == 0 at exit" — that reds by design. The correct MT-2 invariant:
no refcount goes NEGATIVE (caught unconditionally by dec-below-zero, the
load-bearing instrument), and the inc/dec totals over reclaimed values
balance. By-design leaks (above) are excluded from the balance assertion.

**The sharing test (built on dec-below-zero as primary):** drives the
two-parents/one-drops/other-reads UAF shape against a hand-constructed
double-referenced headered value. Its PASS condition is: dec-below-zero does
NOT fire under correct sharing (both owners inc'd, balanced decs), and DOES
fire (exit 135) when an inc is artificially removed (proving the instrument
catches the missed-inc the discipline exists to prevent). The test asserts
the INSTRUMENT'S discrimination, not whole-program rc==0. Expected-balance is
defined over the test's tracked values only, with donations excluded.

---

## §7 [T16K] Pre-tail drop-completion (sites 2 + 3) — the dec side the `inTail=1` gate suppressed

T15's scope-end drop is gated `(icmpEq inTail 0)`: a drop cannot be *wrapped after*
a tail call (`wrapScopeEndDrop` evaluates the body, captures its result, drops, then
yields — impossible past a `return_call`, the verifier-error finding). That gate is
correct about *placement* but too broad: a heap value that is **owned, dead before
the tail call, and not transferred** can be dropped *before* the tail call fires.
T16K completes that dec side for two locations of the same cause.

**Mechanism — `placeDeadDropPT`, the pre-tail variant of C's `placeDeadDrop`,
used ONLY by the crwTerm TLet scope-end path (param-drop's `placeDeadDrop`
untouched — params are a separate site).** It descends the continuation and injects
`(let _ (buildDropCall ty (tVar x)) below)` — a PRE-drop, run before `below`.
`buildDropCall` emits the `talmaDrop<T>` call directly into the AST *after* the
crwTerm arg-inc walk, so the drop is NOT re-walked and NOT arg-inc'd. (A
source-level or re-walked drop SELF-CANCELS: its argument is escape-classified and
gets inc'd before the drop, netting zero — the finding-1 trap. The post-crwTerm
injection is the only sound mechanism.)

- **Site 2** — a let-bound value consumed by a non-tail call, dead before the tail
  call: the descent walks the continuation's TLet chain and pre-drops at the let
  whose body no longer uses the name.
- **Site 3** — the match scrutinee. The match lowers to
  `(tLet t scr (tSwitch (getField t 0) arms def))`; `t` is live at the tag-read and
  the arm's field accessors, dead after. `scrIsTagReadOnly` recognizes
  `(getField (tVar t) 0)` as a pure tag-read borrow, so the descent enters the arms
  and pre-drops `t` after the last accessor.

**THE NO-DOUBLE-FREE CORE — the transfer guard (stop at the first transfer,
total over the descent).** At every intervening let-val the descent checks
`paramEscapesFix(val, x, sigs)`:
- **escape (transfer)** — the val retains `x` (a `TTuple`/store/ctor-arg/`TCall`-arg
  that holds it, or a tail-transfer): the name is OWNED DOWNSTREAM by the new holder
  → **STOP, no drop**. Dropping here double-frees against the holder's reclamation.
- **0 (borrow)** — the val reads `x` without retaining (`TGetField`-of-bare-`TVar`,
  a non-retaining accessor): descend past it.

The check is on EVERY continuation val, so the descent stops AT the transfer step —
it never walks past a live transfer and drops later (the ninth refutation). The
oracle is `paramEscapesFix`, the same conservative-to-escape predicate the borrow
fixpoint uses: when unsure it returns escape → stop → leak → sound. This is the
original `placeDeadDrop`'s `usedBelow(val)→stop` guard, loosened precisely from
"stop on any use" to "stop only on transfer," so borrowing accessor chains are
descended while a store is not.

**What this reclaims, and the KNOWN residual (honest):**
- Reclaims: any owned, dead-before-tail-call, NOT-transferred heap value consumed
  only by borrows. Fired flat: single-allocation tail churn (box loop:
  480KB-unbounded → peak 24); unconsumed lists; **borrow-consumed** lists
  (`justHead`/`consH`-style: 1.6MB-unbounded → live_final=0).
- KNOWN residual (NOT this tier): a structure consumed by a RECURSIVE consumer
  (`mapInc`/`sumList`, which recurse on the destructured sub-value `(getField xs 1)`)
  is escape-CLASSIFIED by the current fixpoint → a spurious arg-inc pins it at rc≥1,
  so the frame-end drop reaches 1 not 0. This is a borrow-CLASSIFICATION gap (the
  fixpoint doesn't yet prove borrow-through-a-recursive-destructure), NOT a missing
  drop — fired-proven by the `justHead` flat result (when borrow IS proven, the inc
  elides and this same drop takes the list to 0). Deferred to T16L (the
  borrow-fixpoint tightening — a different mechanism, the escape-classification
  analysis, in a different part of the compiler).

**Soundness summary.** Inc and drop stay gated by the same `tyIsDropTracked`
predicate (the standing invariant). T16K adds DROPS only — no new inc, no new
tracked type, no gate change. The drops land only on the dead-AND-not-transferred
conjunction; the transfer guard's conservative-to-escape bias means an unprovable
case leaks (sound), never double-frees. Self-host strong fixed point + all standing
gates (sharing/MT-2/dec-below-zero/poison) green confirm no imbalance introduced.

---

## §8 [T16L] Consume-side borrow-tightening — M1 alias-rebind + M2 borrowed-accessor-inc elision

T16k closed the DROP side (a dead, not-transferred owned value reclaims at frame
end). But the consume-side immutable churn still leaked because the consumer was
escape-CLASSIFIED — a spurious arg-inc pinned the structure, and the spine carried
an unbalanced accessor-inc. T16L tightens the CLASSIFICATION (not more dropping):
prove the consumer borrows, then elide the two inc sites that pin the structure.
The inc side stays the only thing changed; drops are untouched.

### M1 — `paramEscapesFix` alias-rebind

A `match xs` lowers to `(tLet g (tVar xs) (tSwitch (getField g 0) ...))`. The bare
`(tVar xs)` rebind read as ESCAPE (the bare-TVar arm), spuriously escape-classifying
EVERY matched param — fired: a match-without-recursion (`matchHead`) escaped, while a
recursion-without-match (`sumIf`) borrowed, so the recursion was never the cause; the
scrutinee rebind was. Fix: in the TLet arm, a pure rebind (`val == (tVar np nl)`)
transfers the escape question to the alias — the name escapes iff the alias
`(bnp,bnl)` escapes in the body. A pure rebind aliases without retaining (g is
read/accessor-used and dropped by T16k's scrutinee drop), so the transfer is sound.
M1 is a classification refinement: it tightens a bit that GATES the existing arg-inc
elision and T16k drop; it does not itself remove an inc, so a wrong tightening is
caught by the existing UAF gates (lower stakes, standard conservative-to-escape).

### M2 — borrowed-accessor-inc elision (the inc side, DataType-gated)

A heap-field accessor (`consT`) incs the value it returns (the T15 borrow-producer-
returns-owned contract, §1). In a TAIL-recursive consumer the tail `t = consT(g)` is
tail-moved into the (now borrow, via M1) recursive call, which never drops that inc →
every spine node sits at rc 2, the head's walker cascade decs once to 1, leak. The
inc must be PREVENTED, not undone (Option A): `t` is the tail-call argument, so no
pre-tail drop can fire on it (it is used in the tail call). M2 rewrites the accessor
call to a raw `(tGetField (tVar g) slot)` (structural read, no inc) at exactly the
sites the gate proves safe.

**INVARIANT:** `t = consT(g)` points into `g`'s spine and is freed when `g`'s
refcount cascades to 0; so eliding the inc is sound iff **`g` is never the target of
a frame-drop-to-zero across `t`'s use** — i.e. `g` is a pure borrow this frame
neither owns nor drops.

**THE GATE (a well-founded fixpoint on the let-binding chain):** elide `consT(g)`'s
inc ⟺
- **C1** `t` is borrow-tail-passed-only: every occurrence of `t` in the body is a
  bare-TVar argument at a position whose callee param the fixpoint proves borrow
  (`calleeParamEscapes==0`); absent everywhere else (`tailPassedToBorrowOnly`). AND
- **C2** `aliasSafe(g)`, where
  - (base-1) g is a param the fixpoint proves borrow **AND `tyIsDropTracked(g)`** —
    the DataType gate (see soundness below);
  - (base-2) g is a pure rebind `(tLet g (tVar y) ..)` with `aliasSafe(y)` (M1 shape);
  - (rec) g is an accessor result whose OWN inc is elided under this same gate
    (C1(g) ∧ aliasSafe(g')) — **not** merely "source is borrow-derived" (that
    conflates derivation with never-dropped; an accessor result whose inc is KEPT is
    frame-owned and droppable, full stop).

Implemented as a threaded `borrowEnv` (alias-safe name set): seeded per-defn with the
DataType borrow params (base-1), extended at each TLet by base-2 / (rec) — the
env-extension test IS the elision test (the (rec) self-reference is one decision
computed once at the binding site, not circular).

**COMPLETENESS over BOTH T16k drop sites** (the audit gap, closed):
- *Site 2* (frame-end/pre-tail drop): within C1, `g` cannot tail-escape (one tail
  position per frame), so a frame-OWNED `g` would be dropped → `aliasSafe(g)`
  (¬frame-owned) is exactly "g not site-2-dropped". The two counterexamples are the
  frame-owned-`g` cases this excludes.
- *Site 3* (match scrutinee drop): when `g` is a match scrutinee (the headline
  base-2 shape), T16k emits a scrutinee drop of `g`, but it is the second half of the
  scrutinee INC/DROP PAIR (`incRc(g) … talmaDrop(g)`) — inc-balanced, bumps `g` R→R+1
  for the arm and unbumps to R, NEVER drops `g` to zero. So site 3 does not free the
  elided alias's target. This does not rely on M1 suppressing site 3 (it does not —
  the pair is emitted structurally, M1 only changes the caller's classification).

**SOUNDNESS — the DataType gate (the airtight-gate fix).** A first M2 build broke the
self-host fixed point (exit 134, UAF during self-compile): it elided the accessor-inc
inside the compiler's own i64-bridged Term/Type walkers (`valueEmittable((t i64))`,
`usedBelow`, …), where the value is a heap Term node but the consuming param is i64 —
the donation/bridge regime, where the inc is load-bearing differently. The fix
restricts base-1 to `tyIsDropTracked(pTy)` params, so alias-safety covers only
genuinely RC-tracked DataType values (the churn/rumil `Lst` shape) — matching the T15
STANDING INVARIANT that inc/drop are DataType-gated. After the fix: strong fixed point
restored, all gates green, both counterexamples T16k-identical (inc kept, no UAF).

**What this reclaims, and the residual.** Closes TAIL-recursive consume churn
(fold/traverse — `sumList`): fully flat (102K/102K, live_final=0). Does NOT close the
`mapInc`-style RECONSTRUCT (non-tail recursion nested in `cons`, building a new
structure) — C1 correctly does not fire (the recursion is non-tail); that is the
FBIP/Perceus reuse shape (T16J), not consume-side. Site-1 construction over-inc (T16M)
is also out of scope. Inc side only — no drop change, no new tracked type, conservative-
to-keep-inc on every unproven case (worst case reclaims nothing new, sound).

## §9 [T17] Reconstruct inc-elision — C1′ widens M2 past the tail-only gate

T16L §8 closed TAIL-recursive consume churn but left the NON-TAIL reconstruct shape
(`(cons (f h) (mapInc t))`, `(node (mapT l) (mapT r))`, and even the construction-
free `(iadd h (sumNT t))`) leaking HALF: the consumed spine is pinned at rc≥1 by the
recursive-tail accessor-inc, and the consumed cell NEVER reaches rc 0 (fired:
drop-site partition — 52000 of 104000 `talmaDropLst` entries early-return alive). M2
does not fire because its gate conjunct **C1 = `tailPassedToBorrowOnly`** requires the
accessor result `t` be passed only as a TAIL-call argument; in the reconstruct, `t`
feeds a NON-TAIL recursive call nested in the construct. T17 widens C1 → C1′ so the
non-tail borrow-pass is eligible. The win is purely memory (leak-½ → fully flat); no
reuse, no reorder, no new constructor — that is the separate tier-2 (reconstruct-fast).

### The widening — C1′ = `borrowConsumedOnly`

C1′ replaces `tailPassedToBorrowOnly` in `m2Decide`'s (rec)/elision branch. It is the
tier's OWN audited escape oracle:

>     borrowConsumedOnly(body, t, borrows)  ≜  (paramEscapesFix(body, t, borrows) == 0)

`paramEscapesFix == 0` ⟺ `t` NEVER ESCAPES `body` — every use is a non-retaining
borrow (a borrow-classified call arg, TAIL **or NON-TAIL** — the oracle makes no
tail/non-tail distinction, which is precisely the relaxation; or a `TGetField`-of-bare-
TVar read; or absent). It returns 1 (escape, → keep inc) for any retain: a bare-TVar
value/return, a `TTuple`/store-builtin/ctor-arg retain, an OWNED-param call position,
an indirect/unknown callee, a lambda capture. Reusing `paramEscapesFix` (the same
predicate placeDeadDropPT's transfer guard and the per-call-site fixpoint use) means
the elision's "borrow" is the SAME notion the rest of the RC arc is built on — no
second, drifting definition. Conservative-to-keep-inc is inherited (the oracle is
conservative-to-escape). C2 = `aliasSafe(g)` is UNCHANGED (still gates on `g ∈
borrowEnv`); the only change in the gate is C1 → C1′.

### F1 is NOT the whole soundness condition — F2 is the boundary (the §2 flag, fired)

`paramEscapesFix == 0` (call it F1: "every use of `t` is a borrow, so eliding `t`'s
inc is balanced") holds for the `worker` UAF shape TOO:

>     worker:  (match g ((Cons h t) (let s (sumList t 0) (iadd h s))) ...)

Here `t = consT(g)` is borrow-consumed by `sumList` (F1 holds), BUT `t` dies mid-frame
and T16k pre-tail-DROPS it (`v10 = talmaDropLst(t)`). Eliding `t`'s inc while that drop
fires decs `g`'s spine → **use-after-free** (fired: exit 134, rc-guard dec-below-zero,
on iteration 1). So the boundary is **F2: an elided binding must NEVER be DROPPED.**

M2 got F2 for free — a tail-passed `t` is live exactly at the tail, so `inTail==1` /
`tailEscapes` suppressed the scope-end drop and `placeDeadDropPT`'s transfer guard
stopped at the tail-transfer. The non-tail widening LOSES that structural guarantee
(the `worker` shape drops `t` because it dies before the tail call), so F2 is enforced
EXPLICITLY:

>     elided  ≜  isSafe ∧ (newVal2 ≠ newVal)        [the (rec) elision rewrote val to a raw getField]

When `elided`, BOTH drop paths in the crwTerm TLet arm are suppressed (a new
suppression case D, conjoined to the existing inTail / `_`-binder / tailEscapes
cases, and to the placeDeadDropPT dead-path branch). An elided binding owns nothing —
the inc that would have made it own a reference was removed — so any drop on it is a
spurious dec on `g`'s spine. **Elision and drop-suppression are ONE atomic decision.**
base-2 (M1 rebind: `newVal2 == newVal`) is unaffected — it was never dropped (it
aliases an in-env borrow), so the guard is a no-op there; only the genuinely-rewritten
(rec) elision is suppressed.

### The airtight gate (the three conjoined guards)

- **C2 = `aliasSafe(g)`** (unchanged): `g`'s spine outlives the frame, so the borrow
  reads of `t` (into `g`'s spine) are valid. Excludes the OWNED-`g` alias hazard
  (`cex_owned`: `g = buildLA n`, frame-owned, whose drop cascades to zero — eliding
  there UAFs; fired exit 134 under a C2-dropped build, clean exit 4 under the real gate
  which KEEPS the inc, `f()` still `call consT`).
- **F1 = `borrowConsumedOnly` = C1′**: every use of `t` is a non-retaining borrow, so
  eliding `t`'s inc is balanced.
- **F2 = elided-drop-suppression**: `t` (owning nothing post-elision) is never
  dropped, so `g`'s spine is never spuriously dec'd (`worker`: clean flat, exit 243;
  fired exit 134 under an F2-dropped build — the live-boundary backstop, gate 19d).

### What this reclaims, fired

- `mapinc` reconstruct: leak-½ → **FLAT** (102000/102000, live_final=0, peak ≈ 2
  transient lists).
- `maptree` reconstruct (two-child): leak-most → **FLAT** (254000/254000,
  live_final=0).
- `sumNT` construction-free non-tail fold (the isolation control): **FLAT**
  (51000/51000) — confirming the fix is C1, construction plays no role.
- `worker` (non-tail-consumed then dead): **FLAT** + sound (the F2 case).
- Consume side (`sumList` tail fold) and all standing gates: unchanged, green.
- **Self-host strong fixed point holds**, and the self-emit clif SHRANK
  570822 → 567108 bytes — the elision fires on the compiler's OWN non-tail accessor
  uses, removing inc instructions (the airtight-gate signal: a wrong C1′/F2 that
  elided a needed inc in the compiler's i64-bridge walkers would break self-compile,
  as it caught T16L's bridge UAF — here it holds because the DataType gate on `borrowEnv`
  seeding, inherited from M2, keeps i64-bridged params out of the elision).

### Scope / residual

Inc side only — no drop change (F2 SUPPRESSES a drop, adds none), no new tracked
type, conservative-to-keep-inc on every unproven case (worst case reclaims nothing
new = T16L behaviour, sound, self-hosts). Does NOT do reuse/reorder/token (tier 2 —
the now-rc-0 cell gives tier 2 something to fire on). Site-1 construction over-inc
(T16M) and the polymorphic/GADT rumil re-probe remain out of scope.

## §10 [T18] Reuse — intercept-and-transmute (static frame-limited reuse)

The Perceus/Lorenzen in-place-reuse half (see `[[reference-rc-reuse-lineage]]`),
static-gated on the borrow-default substrate. The blueprint is Lorenzen & Leijen,
"Reference Counting with Frame Limited Reuse" (ICFP 2022); Talma does the
**static-unconditional** variant — no `dropru` runtime unique-check, no token: a
consume-transfer defn repurposes its param cell as the result cell (overwrite the
fields in place, rc untouched, no malloc, no free). "Static reuse on borrow-default"
is the novel combination (Lorenzen is dynamic-on-owned-default; Morphic is
elision-not-reuse).

### The mechanism

A defn is CONSUME-TRANSFER iff it consumes its single borrow-classified drop-tracked
param into a SAME-VARIANT reconstruct on every value path. The map arm
`(cons (f h) (mapInc t))` (a TTailCall to the `cons` synth-ctor, in tail position)
is rewritten to:
```
v6 = load g+16            ; tail — borrow out (SSA-materialize, BEFORE any store)
…  = mapInc(v6)           ; recurse on the tail VALUE
store (f h), g+8          ; overwrite head slot in place
store (mapInc v6), g+16   ; overwrite tail slot in place
return g                  ; the repurposed cell, rc untouched
```
The nullary-variant arm (`(_ (nil))` terminator) returns `g` in place too (the Nil
cell has no fields; otherwise the input terminator leaks — fired: 1 cell/iter).
**Substructure safety = SSA-materialize**: every field is read into an SSA value
before any slot is overwritten (`v6` independent of `g+16` once loaded), so the
recursion is unaffected by the later store — the static analogue of Lorenzen's
dup-fields-before-`dropru`. Multi-field (tree `mapT`, two child slots) generalizes:
both children materialized before either store.

### The two-part gate (consume-transfer = a THIRD ownership class)

The fixpoint's borrow/owned dichotomy does not model transmute (borrow → caller
drops both arg and result → double-free; owned-escaping → caller arg-incs →
over-count). Consume-transfer is the third class: no arg-inc, caller's arg-drop
SUPPRESSED, result IS the arg.

- **GATE-A (`defnConsumeTransfers`, per-defn structural):** ONE param, drop-tracked,
  BORROW-classified (`calleeParamEscapes==0`); body =
  `TLet g (TVar param) (TSwitch (TGetField g 0) cases def)`; every matched arm's
  result (after stripping the accessor-let chain) is a (tail-)call to
  `synthCtorName(variant-of-this-case)` — SAME variant ⇒ SAME size class (the
  in-place write can't overflow, `minArityOf`); the default arm is a same-type ctor
  or a non-heap leaf. Conservative-to-no-transmute on any deviation.
- **GATE-B (`gateBHolds`, whole-program call-site precondition):** EVERY call to the
  candidate in the program passes its arg either (a) as a non-TVar (owned, no alias)
  or (b) as a bare TVar occurring EXACTLY ONCE in its enclosing defn body. occurs-once
  ⟹ read nowhere else ⟹ no live alias (an alias would be a 2nd occurrence) ⟹
  dead-after-the-call and not-aliased = consumed-into-output. One violating call site
  disqualifies the whole defn (the callee can't be specialized per-caller).
- **Caller-side consequence (`consumedByTransmute`, crwTerm TLet drop gate, case E):**
  a binding consumed as the single arg of a consume-transfer call has its drop
  SUPPRESSED (its cells are repurposed into the result, whose own drop reclaims them;
  else double-free). The no-inc is automatic (the param stays borrow-masked).

### Soundness — frame-limited, the fired boundaries

Frame-limited (peak ≤ const × stack-frame-depth, Lorenzen's guarantee): the transmute
reuses one cell per consumed cell at the same depth ⇒ peak bounded by the structure's
own size (fired: peak = one list/tree, flat). The static gate establishes what
Lorenzen's runtime `dropru` does dynamically — unique ownership at the reuse point.

Every boundary fired (the gate must hold each; gate-dropped → the instrument fires):
- **Double-free** (caller drops arg and result): GATE-B case-E drop-suppression.
  Fired gate-dropped → exit 134.
- **Stale-read / shared input** (arg read after the map): GATE-B occurs-once excludes
  it. Fired wrongful transmute → exit 134 / wrong answer.
- **Size overflow** (Leaf→Node): GATE-A same-variant ⇒ same size class.
- **Substructure strand** (the recursive-walker hazard): DISSOLVED — the cell never
  dies (no rc-0, no free-walk); fields SSA-materialized before overwrite.

### Reclaim, fired

- `mapInc` reconstruct: mallocs 102000→51000 (map allocates ZERO), flat.
- `mapT` tree (two-field): 254000→127000, flat.
- Alias controls (`alias_consT`/`cex_owned`/`cex_chain`): NOT transmuted (GATE-B),
  exit 40/4/3 = T17-identical, no UAF.
- Self-host strong fixed point holds — the compiler's own rewrites are
  borrow-and-keep (not consume-transfer), so transmute fires on NONE of the
  self-compile (vacuous-on-self, as reuse always is; the win is the constructed rumil
  program). A wrong GATE-A/B that transmuted a borrowed-and-kept param would break
  self-compile (the airtight-gate signal).

### Scope / residual

Inc/alloc side only (the transmute removes a malloc + a free-walk; it adds no drop —
GATE-B SUPPRESSES one). Conservative-to-no-transmute: an unproven candidate, a
read-after, a shape-change, a multi-param defn, an indirect/unknown callee → build
fresh (= T17 behaviour, sound). Does NOT do the dynamic-`dropru` fallback (the
not-statically-unique case — a possible later tier). Site-1 over-inc (T16M),
cross-size-class reuse, and the polymorphic/GADT re-probe remain out of scope.
