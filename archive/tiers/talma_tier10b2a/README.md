# talma_tier10b2a — emit-path extension for DataType-tagged Type values

T10b2a extends the emitter's `primKind`-based dispatch sites so
they handle `DataType`-tagged Type values in addition to the
existing `Prim`-tagged ones. DataType values lower physically to
heap-pointer-shaped 64-bit values (CLIF `i64`); rendering and
dispatch should treat them as such.

> **Status:** frozen.

T10b2a is the first half of the T10b2a/T10b2b split, recognised
mid-implementation when the original T10b2 proposal's B.1
synthesizer signature change surfaced an unhandled emit-path
condition. T10b1 neither produced nor consumed DataType-tagged
Type values at any emit-time site, so the existing primKind
unwrap was correct under T10b1's conditions; T10b2b's
synthesizer change introduces the new shape and the emit path
needs to handle it before that change can land.

Per [[feedback-bug-vs-limitation]] and
[[feedback-decisions-against-current-state]]: this is a
**stage-of-development feature gap**, not a bug T10b1 shipped
with. Same protocol shape as the noreturn-rule precondition
that produced the T10b1 split.

## What landed

Two new helpers in section 11 (emitter), placed alongside `cwTy`:

1. **`typeToEmitTag`** — maps a Type to its emit-relevant
   CoreType tag. DataType maps to `(tagLong)`; Prim unwraps via
   `primKind`. Used by the six dispatch sites.
2. **`cwAnyTy`** — renders a Type as CLIF text. DataType emits
   `i64`; Prim unwraps via `primKind` and delegates to `cwTy`.
   Used by the four render sites.

Ten unguarded primKind-dispatch sites in T10b1's source rerouted
through these helpers:

| Kind | Site |
|---|---|
| dispatch | `callOrTailcall` callee-return noreturn check |
| dispatch | `cwiCoerceFromI64` target-type dispatch |
| dispatch | `emitCallValue` callee-return dispatch |
| dispatch | `emitTailCall` callee-return noreturn check |
| dispatch | `emitReturnCoerced` enclosing-return dispatch |
| dispatch | `bindParamVidsGo` parameter-type dispatch |
| render | `cwFnRet` function-header return rendering |
| render | `cwDirRet` extern directive return rendering |
| render | `cwWriteParamTypes` callee param rendering |
| render | `cwWriteBlock0Params` block0 param rendering |

Three structurally-safe primKind sites remain unchanged because
they `iand`-guard on `tagPrim` first: `parseOneParam`'s
noreturn-as-param check, `tIsLong`, `tIsNoreturn`. The two
`tEq` Prim-vs-Prim sites are guarded by tag-equality and stay
on the Prim-only path.

## What it does NOT change

- The synthesizer signature change (`synthCtorDefn`,
  `synthFieldAccessor` parent-type threading). T10b2b.
- Any `(data ...)` field declarations. T10b2b.
- Any parameter declarations. T10b2b.
- The `(data CallConv ...)` declaration. T10b2b.
- The master `tEq` Long-as-universal clause's commentary.
  T10b2b.
- Any `; T9 escape hatch:` comments. T10b2b sweeps the residual
  ones at correctly-typed sites.
- Any `tcExpr` rules. T10b1 already had the noreturn rule;
  T10b2a touches only the emitter.

## Branch-coverage gap acknowledged

T10b2a's own source produces no DataType-tagged Type values at
emit time. So the new branches in `typeToEmitTag` and `cwAnyTy`
(the `(icmpEq (getField ty 0) (tagDataType))` arms) are not
exercised by T10b2a's freeze-gate. The branches *are* exercised
at T10b2b's freeze when the synthesizer change starts producing
DataType returns that flow through the helpers.

This is intentional and named in the source comments at the
helpers and in PROPOSAL §6 so future readers don't read it as
oversight. The justification is that the feature is a
precondition for T10b2b: T10b2b can't land synthesized DataType
return types without T10b2a's emit-path extension, and bundling
the two would conflate "one feature per tier" discipline.

## Caller invariants

- `typeToEmitTag`: every emit-time site that reads `(primKind
  ty)` to dispatch on a CoreType tag MUST go through this
  helper. T10b2b's parameter migrations must not introduce a
  new emit-time site that reads primKind directly.
- `cwAnyTy`: callers that must NOT emit `noreturn` in their
  output context handle the noreturn case upstream of the
  cwAnyTy call. `cwFnRet` and `cwDirRet` check noreturn
  upstream; `cwWriteParamTypes` and `cwWriteBlock0Params` reach
  cwAnyTy for parameter positions where Prim-Noreturn is
  illegal-by-elaboration (parseOneParam rejects it).

Both invariants are recorded as comment blocks at the helper
defns. T10b2b's substrate audit verifies they hold across the
parameter migrations.

## Bootstrap

No bridge directory. T10b1.A compiles T10b2a's source directly:
- The new helpers use only forms T10b1.A accepts.
- The 10 site reroutes use existing forms.

T10b1.A → T10b2a.A direct build path. **Sixth no-bridge tier
in the chain** (T6, T8, T10a, T10b1, T10b2a).

## Verification

`tools/freeze-gate.sh 10b2a` passes all six checks:
1. Build T10b2a.A from frozen.clif.
2. T10b2a.A self-emit equals frozen.clif (byte-identical).
3. Build T10b2a.B from T10b2a.A's self-emit.
4. T10b2a.B self-emit equals T10b2a.A's self-emit.
5. factorial.talma → exit 120.
6. hello.talma → "hello, world\n", exit 0.

## Sizes

- `src/compiler.talma`: 3938 lines (T10b1 was 3812; +126 lines).
  The bulk of the increase is comment blocks at the two helper
  defns and at the 10 rerouted call sites; the actual code
  added is the two helpers (~5 lines each) plus 10 single-line
  reroutes.
- `frozen.clif`: 328672 bytes (T10b1 was 327996; +676 bytes,
  +0.2%). Concentrated at the 10 rerouted sites where the
  inline `(getField (primKind ty) 0)` pattern became a
  `(typeToEmitTag ty)` call (a function-call lowering replacing
  an inline tuple-slot read).
