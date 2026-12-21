# T15 RC injection — clauses (2) & (3) enumeration

Static, closed case-tables over the `Term` tag set. This is the soundness
artifact: the freeze bar rests on these enumerations being exhaustive and
correct, **not** on tests-green. Reviewed before injection code lands.

Anchored to: `(data Term ...)` (compiler.talma line ~532), `crwTerm` (the
rewrite site, ~3481), `emitTail` (the tail-position predicate, ~5730).

---

## 0. The complete `Term` tag set

```
TLitInt   TVar   TLet   TIf   TCall   TTailCall   TSwitch   TTuple
TGetField   TAddrOf   TBuiltin   TFnRef   TCallIndirect
TTailCallIndirect   TLambda
```
15 variants. Every case-table below is total over these.

## 1. Which Terms produce a HEAP (RC-tracked) value

A value is RC-tracked iff its static type is a **DataType** (FnType/closure
drop is a deferred sub-step — see §5). `crwTerm` computes the type of each
node; the heap-producing nodes and their producer class:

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
| TFnRef | FnType | iff FnType² | owned (closure record construction) |
| TCallIndirect | fnTypeRet | iff DataType | owned |
| TTailCallIndirect | fnTypeRet | iff DataType | owned |
| TLambda | FnType (ownFnType) | FnType² | owned (closure construction) |

¹ A `(data ...)` constructor body is a TTuple, but it's reached via a TCall
to the synthesized constructor — at the *call site* it's a TCall (owned).
The bare TTuple node types as Long (raw scratch tuple) and is not RC-tracked.
² FnType heap values (closures) are deferred to §5; this enumeration tracks
DataType only for now.

---

## 2. CLAUSE (3): consume-site classification

**Rule (two outcomes):** at every site that *consumes* a heap-typed value
(TLet binding a value, a value passed as a call arg, a value stored into a
constructor field or container), INC the value iff its producing Term is
**not** in `{TCall, TTailCall, TTuple, TLambda, TFnRef, TCallIndirect,
TTailCallIndirect}` (the owned set) — equivalently, INC iff the producer is
**TVar** or resolves through a **transparent** node (TLet/TIf/TSwitch) to a
TVar leaf.

Soundness is asymmetric: under-inc a borrow → UAF; over-inc → leak. So
"inc unless provably owned" is conservative-safe.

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

## 4. CLAUSE (2): scope-end drop

**Rule:** at every `TLet` binding a heap (DataType) value, drop the binding
at the let-body's end — UNLESS one of THREE suppression cases (A: `_` binder,
B: tail-spine escape, C: tail-position body). Drops live in `crwTerm` (where
the binding's type is available to name `talmaDrop<T>` — type is NOT
recoverable at emit: TLet has no type field, eenv is name→vid, feenv is
function-typed-only). Placement (suppress-vs-drop) is gated by `inTail`, a
boolean threaded through `crwTerm` exactly as `elabExpr`/`elabLet`/`elabIf`
thread their `tail` param (val→0, body→inherit, if→fork). See case C.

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

## 5. Deferred (not in this enumeration) — each a SOUND leak-by-omission

- **FnType/closure drop** — DEFERRED, and sound UNCONDITIONALLY (not
  contingent on a closure-sharing check). `tyIsDropTracked` gates BOTH
  consume-inc (`incIfBorrow`) AND scope-end-drop on `tagDataType` only;
  FnType ≠ DataType, so a closure is touched by NEITHER inc NOR dec. Born
  rc=1 (emitClosurePtr's header), never inc'd, never dec'd → leaks at rc=1.
  No imbalance (MT-2 sees zero closure RC ops), no UAF, no double-free —
  whether or not the closure is shared (a shared closure just has multiple
  holders of a value nobody ever dec's). Also verified: NO `(data ...)` field
  is FnType-typed (decision 2), so the DataType walkers never recursively
  drop a closure either. Closure reclamation is T16-adjacent (needs a
  per-defn closure walker reading DefnEntry.captures). The symmetric gate is
  what makes the deferral sound, not an absence of sharing.
- **Param-drop at function-body-end** — DEFERRED, sound-but-leaky
  (separable from closure-drop): a heap param arrives owned and is never
  dropped → leaks, like the donation regime. No imbalance (no dec without
  inc), no UAF. Follow-on; reuses tailEscapes/inTail on the function body.
- **Transparent-node recurse-to-leaf** (§2) — leak reduction, not soundness.
- **inTail over-suppression** (§4 case C) — RATIFIED to leave: inTail=1
  suppresses ALL tail-position let-drops, but a tail-position LEAF body
  (iadd/getField/literal → emitTailLeaf) is drop-placeable. Leaving it
  over-suppresses (more leak, soundness-identical); refining adds a third
  emitTail-matching invariant against the fewer-suppression-cases principle.
  T16 Perceus owns drop-in-tail-position reclamation.
- **Last-use refinement (R-d-last-use)** — T16.

## 6. Soundness summary (the closed argument)
- (1) heap-ness totality: RC ops fire only on DataType values (§1), all
  headered (F-1 audit + speculative-accessor sweep — done).
- (2) every owned binding drops exactly once: dropped at scope-end unless
  it escapes (tail spine, suppression B) or has no name (`_`, suppression A).
  Escaping values are dropped by their eventual owner (caller, via the
  contract §3) or leak in the untracked regime (donation, §2).
- (3) every borrow-consume incs (§2), every heap-returning fn yields owned
  (§3) → no consume frees a value another holder still owns.
- Donations leak (rc parked ≥1), never dangle. MT-2 asserts balance over the
  tracked-and-reclaimed set; donations + transparent-over-inc are the
  statically-characterized non-balancing set.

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
