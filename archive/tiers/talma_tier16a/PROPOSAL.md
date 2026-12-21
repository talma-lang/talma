# T16A proposal: closure (FnType) record drop (Perceus/RC arc, tier A)

T16A opens the Perceus/RC arc (`docs/PERCEUS_RC_ARC_ROADMAP.md`). It
is **tier A: closure-drop** — the first of the RC-completion tiers
that finish the tracked set T15 left partial. One feature:

> **Add FnType (closure-record) values to the RC-tracked set** — give
> them consume-inc AND scope-end drop, landed **atomically** through the
> single gate, completing inc/drop symmetry at the closure-record level.

Captured heap values are NOT reclaimed by this tier — they leak at
rc ≥ 1, in exactly T15's characterized donation-leak regime. Capture-
recursive reclamation is a substrate-distinct later refinement (§6);
this tier is the modest closures-only step the arc's dependency
structure calls for.

> **Decisions against current state.** This tier is decided against
> T15.A (`tier15-frozen`, caad54f). T15's substrate is the anchor:
> single-allocation RC with `[refcount|payload]` headers, per-type
> `talmaDrop<T>` walkers, the owned-reference convention (consume-inc +
> inTail-gated scope-end drop), and the RC prelude injection. The
> standing invariant T15 established — **inc and drop gated by the same
> predicate `tyIsDropTracked`** — is the precondition this tier acts
> within, per the roadmap's standing-invariant section.
>
> **Bug vs limitation.** The capture leak this tier leaves is a
> stage-of-development limitation, not a defect — it is the same sound
> leak-by-parking T15 ships for donated and tail-suppressed values,
> now extended to closure captures. Framed as deferred to the capture-
> recursion refinement (§6), not as something to "fix in polish."

---

## 0. Scope correction resolved pre-flight (the dispatch finding)

The arc roadmap's candidate-decomposition row A and the implementer
prompt both described a **per-defn closure walker** reading
`DefnEntry.captures` to recurse into heap-typed capture slots. Verified
against source, **that walker is not dispatchable from the drop site**,
and the correction was ratified before this PROPOSAL was written:

- A scope-end drop is emitted by `wrapScopeEndDrop → buildDropCall(ty,
  argTerm)` (compiler.talma 3548, 3507). `buildDropCall` derives the
  walker name from `synthDropName(getField ty 1, getField ty 2)` — the
  static type's fields 1/2.
- For a `DataType np nl` (Type decl line 668) those fields ARE the
  type's name slice, so `synthDropName` yields `talmaDrop<TypeName>`
  and the runtime tag inside the value selects the variant arm. The
  name is recoverable because a DataType static type *names the type*.
- For a closure the drop-site static type is `FnType (params nParams
  ret conv)` (line 669). Fields 1/2 are `params`/`nParams` — a
  signature, **not a name**. Two distinct lambdas with the same
  signature but different captures share one `FnType`. No per-defn and
  no per-signature name is recoverable at the drop site.
- Capture-recursive drop therefore needs per-*value* dispatch info — a
  scan/drop fn-ptr stored *in the closure record* — which is a
  **layout change**: `emitClosurePtr` (5943) lays the record out as
  `[refcount@base+0 | fn_ptr@base+8 | captures@base+16+]`, and an extra
  header slot shifts the `p-8` refcount convention every prelude RC fn
  depends on (`talmaIncRc`/`talmaDecRc`/`talmaFree`, rcPrelude line 803)
  AND the `fn_ptr@payload-0` that T13 R1 dispatch and T14b
  `recoverIndirectCallSig` (6067) read. That is far more than a
  closures-only tier.

`DefnEntry.captures` being available at lift/synthesis time is not the
same as being reachable at the drop site, which sees only the nameless
static `FnType`. The prompt conflated the two; the miss was caught
pre-PROPOSAL, which is the right place.

**Resolution (ratified): Option A — generic closure-record drop.** This
is the correct realization of the standing invariant, not a compromise:
inc/drop symmetry is completed at the *record* level, and the capture
leak is the same sound leak T15 already ships. Capture-recursion is
revealed to require the layout change, so it is not a tier-A fold-in
but a later substrate-distinct refinement (§6), parallel to
transparent-recurse-to-leaf.

---

## 1. Substrate audit (against T15.A)

### 1.1 The single gate, and that it flows to both halves

`tyIsDropTracked` (3500) is the one predicate. Verified it is called by
**both** halves and nothing else couples them:

- **Drop half:** `crwTerm`'s TLet arm (3610–3613) gates the scope-end
  drop on `(iand (icmpEq inTail 0) (iand (tyIsDropTracked vty) (iand
  ¬`_`-binder ¬tailEscapes)))`.
- **Inc half:** `incIfBorrow` (3561) returns `valTerm` unchanged when
  `(icmpEq (tyIsDropTracked vty) 0)`, else inc's a heap-typed TVar.

So extending `tyIsDropTracked` to return 1 for FnType flips **both** the
drop-gate and the inc-gate in one edit — the atomic single-gate
extension the standing invariant requires. There is no third call site
that would need separate updating (grep confirms `tyIsDropTracked` is
referenced only at 3503 def, 3562 inc, 3611 drop).

Current definition:
```
(defn tyIsDropTracked ((ty Type)) i64
  (if (icmpEq ty 0)
      0
      (icmpEq (getField ty 0) (tagDataType))))
```

### 1.2 The closure record is already headered

`emitClosurePtr` (5943) already allocates `[refcount@base+0 |
fn_ptr@base+8 | captures@base+16+]` and stores initial refcount 1
(5964–5967), returning the payload pointer base+8. Every FnType value
(both `emitFnRef`'s 1-slot record and `emitLambdaValue`'s captured
record) goes through it. So **the header half of layout is done** —
this tier adds drop + inc, not the header. The `p-8` refcount slot the
prelude RC fns operate on is exactly the `base+0` slot
`emitClosurePtr` writes; `talmaDecRc`/`talmaFree` work on a closure
payload pointer with no change.

### 1.3 FnType lowers to i64 identically to DataType (the bridge)

`typeToEmitTag` (4751) and `cwAnyTy` (4776) both map FnType **and**
DataType to `i64`. The DataType walkers declare `((p i64))` precisely so
a DataType-typed `TVar` argument bridges into the i64 param (synth note
at 2017–2020). A FnType-typed `TVar` bridges the same way, so a generic
`talmaDropClosure ((p i64)) i64` receives a closure payload pointer with
no coercion — same mechanism, verified at the same emit site.

### 1.4 No DataType field is FnType-typed (no cross-recursion to add)

`isHeapTypeName` (1502) classifies a field as heap iff its type name is
not one of the five surface primitives, and the T15 enumeration's
decision-2 audit established **no `(data ...)` field is FnType-typed**.
So the existing per-type DataType walkers never recurse into a closure,
and adding FnType to the tracked set does not require touching
`synthVariantDropChain` (1898) — the DataType walkers are unaffected.
(This also means the capture leak is isolated to closures captured into
*other closures*; DataType fields can't hold a closure to begin with.)

### 1.5 The inc half is automatic once the gate opens

`incIfBorrow` (3561) is entirely type-agnostic above the gate: it
checks `tyIsDropTracked`, then incs iff the producer Term is a `TVar`
(tag check at 3564), calling the generic `talmaIncRc` (rcPrelude). The
owned-vs-borrow producer split (RC_INJECTION_ENUMERATION §2) is by
producer-Term tag, and the owned set already lists `TLambda`, `TFnRef`,
`TCallIndirect`, `TTailCallIndirect` — the FnType producers — as
**move** (owned). So a borrow-consumed closure (a `TVar` of FnType
re-bound or passed) inc's via the same path, and a freshly-constructed
closure (TLambda/TFnRef) moves. **No inc-site code changes** beyond the
gate.

---

## 2. The change (closures-only, modest)

Three edits, all small:

### 2.1 Extend the single gate to FnType

```
(defn tyIsDropTracked ((ty Type)) i64
  (if (icmpEq ty 0)
      0
      (ior (icmpEq (getField ty 0) (tagDataType))
           (icmpEq (getField ty 0) (tagFnType)))))
```

This is the atomic move: it flows to both `incIfBorrow`'s gate (3562)
and the scope-end-drop gate (3611) simultaneously. The standing
invariant is preserved by construction — there is still exactly one
predicate, now covering both heap shapes.

### 2.2 Add `talmaDropClosure` to the RC prelude

A generic, program-independent closure-record drop (so it belongs in
`rcPrelude` as a hand-written prelude defn, NOT a synthesized per-type
walker — there is no per-type info to synthesize from):

```
(defn talmaDropClosure ((p i64)) i64
  (let n (talmaDecRc p)
    (if (icmpGt n 0)
        p
        (talmaFree (isub p 8) 16))))
```

- `talmaDecRc p` decs the `p-8` refcount (and fires dec-below-zero on
  underflow — the load-bearing instrument carries over unchanged).
- At zero, free the allocation base `p-8`. Poison size 16 = the minimum
  closure allocation `[refcount|fn_ptr]` (the 1-slot `emitFnRef` record:
  2 slots × 8). A captured record is larger; poisoning only the first 16
  bytes is conservative-safe (same best-effort poison stance as the
  DataType walker's min-arity bound, synthDropBody note 1982–1990).
- **Captures are NOT touched.** No `getField`, no recursive drop, no
  capture dec. (§3 holds this as the load-bearing soundness edge.)

This declares as a `defn` in `rcPrelude` (line 803), so it injects
unconditionally via `injectRcPrelude` (2075) before `appendDropWalkers`
and is in the fn-table for emit — the same no-bootstrap-wall path the
existing prelude fns use.

### 2.3 Branch `buildDropCall` on the type tag

`buildDropCall` (3507) currently always synthesizes a DataType walker
name. Branch it:

```
(defn buildDropCall ((ty Type) (argTerm i64)) i64
  (if (icmpEq (getField ty 0) (tagFnType))
      ; FnType → generic closure-record drop
      (let argBuf (let bf (malloc 8) (let _ (storeI64 argTerm bf) bf))
        (tCall (addrOf synthDropClosure) <len> argBuf 1))
      ; DataType → per-type walker (unchanged)
      (let (dNp dNl) (synthDropName (getField ty 1) (getField ty 2))
        (let argBuf (let bf (malloc 8) (let _ (storeI64 argTerm bf) bf))
          (tCall dNp dNl argBuf 1)))))
```

(`synthDropClosure` = a new `(bytes synthDropClosure "talmaDropClosure\0")`
in the bytes block near 415, so the name slice is addressable the same
way `synthIncRc`/`synthDecRc` are.) `wrapScopeEndDrop` (3548) calls
`buildDropCall` and otherwise needs no change — it wraps whatever drop
TCall comes back.

**That is the whole feature.** No new Term variant, no `crwTerm`
structural change (the TLet arm already drops any tracked type once the
gate admits FnType), no emit change, no layout change.

---

## 3. The captures-untouched soundness edge (load-bearing — held explicitly)

`talmaDropClosure` **must not touch captures at all**: free the record,
leave every capture's refcount untouched.

- "No capture recursion" means **captures-untouched**, NOT
  captures-dec'd-once. A half-measure that dec'd a capture's refcount
  without recursing would be the double-free: the capture's true owner
  (the enclosing binding that captured it, or another closure sharing
  it) still holds and will dec at its own scope-end, so a closure-drop
  dec would push toward zero behind the owner's back.
- The leak is sound **because** the capture's refcount is never
  decremented by closure drop. Freeing the closure record reclaims only
  the record's own slots (`[refcount|fn_ptr|captures...]` — the captures
  here are stored *values* / pointers, and freeing the record discards
  the pointer copies, not the pointed-to allocations). The pointed-to
  capture allocation parks at rc ≥ 1, owned by whoever else holds it,
  and is reclaimed (or leaks) on that owner's own lifecycle. No dangle,
  no double-free, whether or not the capture is shared.
- This is identical in shape to T15's donation leak (a heap value
  stored into an untracked Long container parks at rc ≥ 1; the container
  never decs it). The closure record here plays the role of the
  untracked container *with respect to its captures*, even as the
  record itself becomes fully tracked.

---

## 4. Enumeration extension (RC_INJECTION_ENUMERATION.md)

The freeze bar rests on the enumeration, not tests-green. This tier
extends T15's `RC_INJECTION_ENUMERATION.md` (which I will edit as part
of the implementation, reviewed before injection code lands):

- **§1 (producer table):** TLambda / TFnRef now produce a **tracked**
  FnType heap value (footnote 2's "deferred to §5" is discharged). The
  owned classification is unchanged — closure construction is owned.
- **§2 (consume-site):** FnType joins the tracked set. The owned-set
  membership of TLambda/TFnRef/TCallIndirect/TTailCallIndirect is
  unchanged; a borrow-consumed FnType `TVar` now inc's (it previously
  fell out at the gate). The asymmetry argument (under-inc → UAF,
  over-inc → leak; "inc unless provably owned" conservative-safe) holds
  identically.
- **§3 (owned-return contract):** add the obligation row — every
  FnType-returning defn must return a fresh closure (rc=1 from
  `emitClosurePtr`) or inc its borrow before return. Audit the
  FnType-returning defns into the table (the closures-arc lambda-
  returning sites; I will enumerate them against source during
  implementation).
- **§4 (scope-end drop):** the three suppression cases (A `_`, B
  tail-escape, C inTail) apply to FnType bindings unchanged — they are
  position/name predicates, type-agnostic. `tailEscapes` and the
  `inTail` thread already cover FnType-typed bindings structurally.
- **§5 (deferred set):** rewrite the FnType bullet from "DEFERRED, sound
  unconditionally" to "record-drop LANDED at T16A; **capture-recursive**
  drop deferred (needs stored-walker-ptr layout change, §6 here)." The
  symmetric-gate soundness argument is preserved — it now covers the
  record; captures are the named residual leak.
- **The single-gate extension argued explicitly:** §1.1 above is the
  argument that one predicate edit flows to both halves with no third
  site — this goes into the enumeration as the standing-invariant
  discharge for FnType.

---

## 5. Soundness bar (§4.2 / the T15 standard)

Fixed-point is necessary but not sufficient. This tier's freeze owes:

### 5.1 The standing instrument triad + MT-2 stay green
The check-step.sh gates (header-guard / dec-below-zero / poison,
external-program gate (9), sharing test (10), MT-2 (11)) must all stay
green with FnType in the tracked set. The DataType paths are unchanged
(§1.4), so these should pass untouched; running them confirms the gate
extension didn't perturb the DataType lifecycle.

### 5.2 A closure-specific sharing test that FIRES dec-below-zero
The "fired on induced fault, not just passes" standard (the T15 sharing
test's discriminator). I will add `test/sharing/closure_share_*.talma`:
- **balanced arm:** a closure value shared across two holders, both
  inc'd, both drop → exit 0 (dec-below-zero does NOT false-fire under
  correct closure sharing).
- **fault arm:** the same shape with one closure-inc artificially
  removed → the second holder's drop decs past zero → exit 135
  (dec-below-zero FIRES, proving the instrument catches the
  missed-closure-inc the discipline exists to prevent).

This is the closure analog of T15's `share_fault.talma`, and it is what
makes "FnType is in the tracked set" a *fired* claim, not an assumed
one. Per MEMORY, fixed-point proves self-hosting, not general
correctness, so this is owed.

### 5.3 External-program closure→RC gate stays green
A non-compiler program that constructs and drops closures, compiled by
T16A.B and run, exercising data-decl-free closure RC without
self-supplied runtime. I will add `test/golden/rc_closure_*.talma` and a
gate step mirroring (9). Owed, not optional.

### 5.4 MT-2 accounting note
The closure record now joins the tracked-and-reclaimed set (its inc/dec
balance over reclaimed records). Captured heap values remain in the
**characterized leak set** (donation-shaped, §3) — explicitly excluded
from the balance assertion, exactly as T15's §7 excludes donations and
transparent-over-inc. MT-2 asserts no-negative + balance-over-reclaimed;
the capture leak is statically characterized, not fuzzy.

---

## 6. What this tier does NOT do (scope boundaries + the named cost)

- **Not capture-recursive drop.** Captured heap values leak at rc ≥ 1
  (§3). Reclaiming them needs a stored scan/drop fn-ptr in the closure
  record — a layout change touching the `p-8` refcount convention and
  `fn_ptr@payload-0` (T13 R1 / T14b). That is **substrate-distinct from
  this tier**, not a fold-in. I will note in
  `docs/PERCEUS_RC_ARC_ROADMAP.md` that capture-recursion is revealed as
  its own refinement (parallel to transparent-recurse-to-leaf), not part
  of row A.
- **Not param-drop** (tier B — independent, reuses tailEscapes on the
  function body).
- **Not last-use** (tier C — flow analysis, Perceus prerequisite).
- **Not Perceus reuse** (tier D).
- **Not the leak-reduction refinements** (transparent-recurse,
  inTail-precise).

The honest cost, named up front: **this tier completes closure-record
RC but leaks closure captures.** That is the same sound leak-by-parking
T15 ships pervasively; it is the modest closures-only step, and the
capture-recursion refinement picks up the residual when its layout
prerequisite is paid.

---

## 7. Discipline / freeze criteria

- One feature (FnType into the tracked set, record-level).
- Diff well under the soft cap (gate edit + one prelude defn + one
  branch + one bytes literal; tests are separate from the source diff).
  Runtime-semantics class permits 2× per §4.2 but closures-only is
  modest — this should land comfortably under a normal tier's budget.
- `tools/check.py` after every save; per-step two-build gate
  (`clif_B == clif_C`, the fixed-point proxy) after every save.
- Dogfood: the compiler's own closures (the T11/T13 indirect-call and
  lambda dogfood sites) now receive RC — fixed-point must still hold
  after the gate admits them, which is the dogfood.
- `frozen.clif` stays T15's until freeze; immutable `tier16a-frozen`
  tag only once all of §5 holds.
- No AI-attribution trailer.
- check-step.sh will be repointed at this tier's source and the T15
  frozen.clif seed (the parent) — a mechanical update of the paths in
  the script, done as the first implementation step.

The auditor substrate-audits this PROPOSAL when it stages.
