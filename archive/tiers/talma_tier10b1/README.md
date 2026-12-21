# talma_tier10b1 — noreturn-as-bottom-type rule

T10b1 adds a single type-system rule to the checker: branches that
return `noreturn` (i.e. `lexDie`-style functions that don't
return) unify with branches of any other type. Applied to TIf
(both arms) and to TSwitch arms.

> **Status:** frozen.

T10b1 is the first half of the original T10b split. The split
arose during T10b implementation when the bulk migration's B.1
preconditions turned out not to be "anytime-safe under T9's master
tEq clause" as that proposal claimed. With FnSig.ret retyped to
`Type` and the synthesizer threading parent variant types, several
sites in the source flow `Type`-valued expressions into if-branches
against `lexDie`-style noreturn calls. The master clause covers
`Long↔X`, not `Type↔Noreturn`. T10a.A's checker rejects.

The audit's resolution: recognise the rule addition as its own
tier. T10b1 lands the rule against T10a's substrate where the
master clause still covers all live cases; T10b2 lands the bulk
migration against T10b1's substrate where the noreturn rule is
already in force.

## What landed

Two checker rules in `src/compiler.talma`:

1. **`tcExpr`'s TIf rule (lines 2297-2333).** Branches agree iff
   one is noreturn or both have equal type. Result type is the
   non-noreturn branch.
2. **`tcSwitchArms` (lines 2386-2407).** An arm is acceptable iff
   its type is noreturn or matches the default's type. The
   switch's overall type stays as `defTy`.

Symmetric to `tcCall`'s existing tail-call return rule which
already handles noreturn. Per
[[feedback-decisions-against-current-state]], this is not a fix
for a T9 bug — T9's checker shipped without the rule because T9
didn't need it (every branch typed to Long, covered by the master
clause); T10b1 adds the rule for T10b1's conditions where T10b2's
tightened branch types make the case load-bearing.

## What it does NOT change

- `(data CallConv ...)` declaration. Originally proposed for T10b1
  as "purely additive" but substrate verification showed the
  synthesizer produces tagged-tuple constructors while five
  callers consume integer-shape values. Moved to T10b2 where the
  matching parameter migrations land alongside.
- Synthesizer signature change.
- Any field-declaration migrations.
- Any parameter migrations.
- The master `tEq` Long-as-universal clause.
- Any `; T9 escape hatch:` comments.

The "i64-as-untyped" master clause from T9 is still in force at
T10b1. Search for `T9 escape hatch:` to find sites that depend on
it; T10b2 reframes the master clause as a documented structural
bridge between `(Prim Long)` and `(DataType ...)` and removes the
stale residue comments.

## Symmetric default-noreturn rule

T10b1 deliberately omits the symmetric rule for the case where a
switch's default is noreturn but its arms aren't. The current four
`(switch ...)` sites (lexOneGo, emitBuiltinLoad, two in
emitBuiltinStore) don't exercise the case; landing untested
checker code is the failure mode being avoided. A future tier
surfacing the case adds the rule together with the site that
exercises it. Source comment at the TSwitch site preserves the
deliberate-omission framing.

## Bootstrap

No bridge directory. T10a.A compiles T10b1's source directly:
- The new TIf rule's body uses only forms T10a.A accepts.
- The new TSwitch arm rule's predicate is i64-typed throughout.
- Inside tcExpr's tEnv, the binders `tty` and `ety` type as i64
  (because tcExpr's declared return is i64), so T10a.A's `tEq Long
  Long` rule covers the inner result-type `if`.

Fifth no-bridge tier in the chain (T6, T8, T10a, T10b1).

## Verification

`tools/freeze-gate.sh 10b1` passes all six checks:
1. Build T10b1.A from frozen.clif.
2. T10b1.A self-emit equals frozen.clif (byte-identical).
3. Build T10b1.B from T10b1.A's self-emit.
4. T10b1.B self-emit equals T10b1.A's self-emit.
5. factorial.talma → exit 120.
6. hello.talma → "hello, world\n", exit 0.

## Sizes

- `src/compiler.talma`: 3812 lines (T10a was 3769; +43 lines).
  The bulk of the increase is comment blocks at the two rule
  sites (the TIf/TSwitch rule explanations and the
  deliberate-omission note for the symmetric default-noreturn
  case); the actual rule code is ~6 lines added across both
  sites.
- `frozen.clif`: 327996 bytes (T10a was 327646; +350 bytes,
  +0.1%). Concentrated at TIf and TSwitch arm sites where the
  predicate widened from `(tEq tty ety)` to
  `(ior (tIsNoreturn tty) (ior (tIsNoreturn ety) (tEq tty ety)))`.
