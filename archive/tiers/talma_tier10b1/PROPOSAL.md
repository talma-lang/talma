# T10b1 proposal: noreturn-as-bottom-type rule

T10b1 is the first half of the original T10b split, recognised as
a tier of its own per audit 2026-05-17. T10b2 (the bulk migration
tier) follows after T10b1 freezes.

T10b1 is one feature: the **noreturn-as-bottom-type rule** in
typeCheck's TIf and TSwitch handling. Branches that return
`noreturn` (i.e. `lexDie`-style functions that don't return) unify
with branches of any other type. This is a real type-system rule
the checker should always have had; T9's master `tEq`
Long-as-universal clause covered the case implicitly because every
branch typed to `Long`, so `Long↔Noreturn` flowed through the
universal clause. At T10b2's conditions, with the synthesizer
change and field-decl migrations tightening branch types from
`Long` to their declared variant types (e.g. `Type`, `CoreType`),
the `Type↔Noreturn` case becomes load-bearing and the master
clause does not cover it.

> **Audit-discovered scope reduction.** This proposal originally
> bundled `(data CallConv (CcTail) (CcSysv))` alongside the
> noreturn rules as "purely additive." Substrate verification
> during implementation showed it isn't: the synthesizer produces
> constructors returning tagged-tuple heap pointers, while the
> five callers (`(icmpEq curConv (ccTail))`, `(fnSig ...
> (ccSysv))`, `(cwMake (ccTail) ...)`, etc.) all consume integer-
> shape values into i64-typed slots. The CallConv migration moves
> to T10b2 where the matching `(curConv i64) → (curConv CallConv)`
> parameter rewrites and the `icmpEq → tag-accessor` rewrites
> land together. Same family of error as the original B.1 "anytime-
> safe" claim that triggered the T10b1/T10b2 split; same fix
> shape (defer until the dependents migrate together).

Per [[feedback-decisions-against-current-state]]: T9's checker
shipped without the noreturn rule because T9 didn't need it — the
master clause covered the `Long↔Noreturn` case implicitly. At
T10b2's conditions the rule becomes load-bearing; T10b1 adds the
rule for T10b1's conditions. Both decisions are correct for their
tier's conditions; T10b1's rule is not a fix for a T9 bug.

## 1. Background and the load-bearing finding

The original T10b PROPOSAL framed B.1 as "anytime-safe under T9's
existing master tEq clause." That framing was wrong. During
implementation:

- B.1 included migrating `(ret Type)` on `FnSig` and updating the
  synthesizer so constructors and accessors declare parent variant
  types. After these changes, `parseType` returns `Type` (via
  `(prim ...)` and `(dataType ...)` constructors), `(fnSigRet sig)`
  returns `Type`, and several other sites yield `Type` or
  `CoreType` values.
- These values flow into if-branches against `lexDie`-style
  functions whose declared return is `noreturn`. Concrete example:
  `tcCall`'s body has `(if (icmpEq entry 0) (lexDie ...) (let
  ... (fnSigRet sig) ...))` — left branch is noreturn, right
  branch is now Type.
- T9's `tEq` master clause is `(if (ior (tIsLong a) (tIsLong b))
  1 ...)`. Neither side is Long; falls through to structural
  comparison. Tags differ (`tagPrim` vs `tagDataType`); returns 0.
  The if-branch type-check rejects.
- The bootstrap binary running the type-check is T10a.A, frozen.
  T10a.A's type checker uses T9's rules. Even if the source
  contains the new noreturn rule, T10a.A's *own* checker doesn't.

So the bulk migration's preconditions cannot land directly on
T10a.A's source: T10a.A's checker rejects them.

The audit (2026-05-17) recognised this as structurally a separate
tier: the rule addition is one feature; the bulk migration is
another feature; each should land against its own state. T10b1 is
the rule; T10b2 is the migration.

## 2. What T10b1 lands

### 2.1 The TIf noreturn-as-bottom-type rule

Replace `tcExpr`'s TIf rule (line 2298 in T10a/src/compiler.talma)
from:

```
(let _ (tcRequire (tEq tty ety) (addrOf errTcIfBranch) line col)
  tty)
```

to:

```
(let _ (tcRequire (ior (tIsNoreturn tty)
                   (ior (tIsNoreturn ety)
                        (tEq tty ety)))
                    (addrOf errTcIfBranch) line col)
(if (tIsNoreturn tty) ety tty))
```

Branches agree iff one is noreturn or both have equal type. The
result type is the non-noreturn branch (or either branch if both
agree). Symmetric to `tcCall`'s existing tail-call return-type
rule at line 2347-2349 (`(ior (tIsNoreturn cret) (tEq cret
retTy))`).

### 2.2 The TSwitch noreturn-as-bottom-type rule

Replace `tcSwitchArms`'s per-arm check (line 2389) from:

```
(let _ (tcRequire (tEq armTy defTy) (addrOf errTcSwitchArm) line col)
```

to:

```
(let _ (tcRequire (ior (tIsNoreturn armTy) (tEq armTy defTy))
                    (addrOf errTcSwitchArm) line col)
```

An arm is acceptable iff its type is noreturn or matches the
default's type. The switch's overall type stays as `defTy` per
the existing tcSwitch driver.

A symmetric rule for the case where the **default** is noreturn
but arms aren't would compute the result type by scanning arms
for a non-noreturn type. T10b1's source does not exercise this
case (no current `(switch ...)` site has a noreturn default with
non-noreturn arms), so T10b1 omits it. If T10b2's bulk migration
surfaces a need, T10b2 can add the symmetric rule; the current
shape is the minimum needed.

### 2.3 What T10b1 does NOT touch

- `(data CallConv ...)` declaration. Deferred to T10b2 (audit-
  discovered scope reduction; see §1).
- Synthesizer signature change.
- Any `(data ...)` field declarations.
- Any parameter declarations.
- The master `tEq` Long-as-universal clause.
- Any `; T9 escape hatch:` comments.

## 3. Bridge required? No.

T10a.A parses everything T10b1's source uses. The TIf and TSwitch
rule changes are internal source rewriting using forms T10a.A
already accepts (`ior`, `tIsNoreturn`, `tcRequire`, `if`).

T10b1's source compiles under T10a.A's checker because:
- The new TIf rule's *body* contains its own inner `(if
  (tIsNoreturn tty) ety tty)`. Both branches (`ety`, `tty`) are
  i64-typed binders inside tcExpr — they are `let` bindings whose
  values are i64-typed under T10a.A's type env (because tcExpr's
  declared return is `i64`, so `let vty (tcExpr ...) ...` binds
  `vty` as i64). T10a.A's tEq: `tEq Long Long` → 1. OK.
- The new TSwitch arm rule's predicate `(ior (tIsNoreturn armTy)
  (tEq armTy defTy))` is i64-typed throughout; T10a.A accepts.

T10a.A → T10b1.A direct build path: standard. Fifth no-bridge
tier in the chain (T6, T8, T10a, T10b1).

## 4. Diff budget

- TIf rule rewrite: ~5 lines source change (the `tcRequire`
  predicate widens from `(tEq ...)` to `(ior (tIsNoreturn tty)
  (ior (tIsNoreturn ety) (tEq tty ety)))`; result expression
  changes from `tty` to `(if (tIsNoreturn tty) ety tty)`).
  Plus comment block (~15 lines).
- TSwitch arm rule rewrite: ~3 lines source change. Plus comment
  block including the deliberate-omission note for the symmetric
  default-noreturn rule (~10 lines).

**Total: ~35 LOC of net change.** T10b1 is a focused rule-addition
tier. The .clif grew from 327646 (T10a) to 327996 bytes (+0.1%) —
the noreturn rule adds two predicate calls in tcExpr and one in
tcSwitchArms; the bulk of the .clif is unchanged.

## 5. Verification

`tools/freeze-gate.sh 10b1` runs the standard six checks:
1. Build T10b1.A from frozen.clif.
2. T10b1.A self-emit equals frozen.clif.
3. Build T10b1.B from T10b1.A's self-emit.
4. T10b1.B self-emit equals T10b1.A's self-emit.
5. factorial.talma → exit 120.
6. hello.talma → "hello, world", exit 0.

The new noreturn rules are exercised at fixed-point: the type
checker pass over T10b1's own source contains TIf nodes with
noreturn branches (e.g. `(if (icmpEq entry 0) (lexDie ...) ...)`
in many sites) — these always existed in T9, but were covered by
the master clause. Post-T10b1, the noreturn rule fires at those
sites correctly; the master clause continues to cover the
remaining Long↔X cases.

No adversarial test at T10b1: that lands at T10b2 where the
master clause is reframed and the bulk migration validates the
rule against tightened branch types.

## 6. Out of scope (deferred to T10b2)

Per [[feedback-option-preservation]]:

- `(data CallConv (CcTail) (CcSysv))` declaration — moved to
  T10b2 per audit-discovered scope reduction (see §1). The
  five integer-shape callers must rewrite to use the synthesized
  tag accessors `(tagCcTail)` / `(tagCcSysv)`, or the
  `(curConv i64) → (curConv CallConv)` parameter migrations
  must land alongside so the receivers accept tagged-tuple
  values. Either way, package belongs with the bulk migration.
- Synthesizer signature change (`synthCtorDefn` and
  `synthFieldAccessor` parent-type threading).
- (data ...) field-decl migrations: `Term` (TLet/TIf/TSwitch
  /TGetField), `FnEntry` (sig), `DefnEntry` (body), `Type`
  (FnType.ret), `Type` (Prim.kind), `FnSig` (ret/conv).
- Parameter declaration migrations (Term-typed, Surface-typed,
  Token-typed, Type-typed, Program-typed, FnSig-typed).
- Master `tEq` clause commentary rewrite (the bridge framing).
- Store-builtin val-slot rule tightening.
- Residual `; T9 escape hatch:` comment cleanup at sites that
  are correctly typed.
- Adversarial test for the bulk migration.

T10b2's PROPOSAL stages fresh after T10b1 freezes, per the
audit-fold-in (C) precedent set at T10a.

## 7. Carry-forwards

Polish backlog at start of T10b1 is empty.

After T10b1 freeze, carry-forwards:

- The bulk migration as scoped in T10b's earlier draft (subject
  to T10b2's own substrate audit).
- The pre-existing data-decl-with-accessor compilation crash
  inherited from T10a. Disposition unchanged.
- Per-Term-position diagnostics. Same status.

## 8. Audit asks

One narrow decision point:

1. **Symmetric default-noreturn rule on TSwitch.** §2.2 omits the
   case where the switch's default is noreturn and arms aren't.
   T10b1's source has no such site; including it would add a
   tcSwitchScanResTy helper (~10 LOC) for completeness or be
   deferred to T10b2 if/when the migration surfaces a need.
   Recommendation: defer. The minimal rule is what T10b1 needs;
   completeness can earn its own tier when a use case emerges.

The rest of T10b1's scope follows audit 2026-05-17's guidance
directly: rule-addition tier (one feature), no bridge, additive
checker change, no master-clause manipulation.
