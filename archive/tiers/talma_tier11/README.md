# talma_tier11 — indirect-call refinement

T11 is the first tier of the closures arc (DESIGN.md §13). It
extends the Term IR to support indirect calls — calls whose
callee is a value rather than a known name. The lambda
introducer does NOT land at T11; T11 is the indirect-call
refinement only.

> **Status:** frozen.

T11 is the substrate-only first half of the closures arc per
ARC-PROPOSAL.md §2 (audit-resolved 2026-05-19). T12 introduces
the lambda surface form; T13 adds capture; T14 is the bulk
dogfood.

## What landed

### FnType extended to carry conv (R2)

```
(data Type
  (Prim     (kind CoreType))
  (DataType (np   i64) (nl  i64))
  (FnType   (params i64) (nParams i64) (ret Type) (conv CallConv)))
```

Per audit ask 2 resolution: FnType now parallels FnSig with all
four pieces. R2 commits FnType to the fully-loaded function-type
shape — same path the polymorphism arc and effects arc (DESIGN.md
§1.5) will need. R1 (sig as a Term-node field) would compound
across T12-T14 and into later arcs.

### Three new Term variants

```
(data Term
  ...
  (TFnRef            (np i64) (nl i64))
  (TCallIndirect     (callee Term) (args i64) (n i64))
  (TTailCallIndirect (callee Term) (args i64) (n i64)))
```

- **TFnRef** builds a function pointer from a known name.
  Lowers to `func_addr.i64 fnN`.
- **TCallIndirect** is a non-tail call against a function-pointer
  value. Lowers to `call_indirect sigN, vCallee, args`.
- **TTailCallIndirect** is the tail-position counterpart. Lowers
  to `return_call_indirect sigN, vCallee, args`.

Per S1 (audit-resolved): new variants over a discriminated TCall.
Magic-value discriminators in variants compound rather than
compose; new variants is what `(data ...)` is for.

### tEq's FnType arm — structural comparison

Replaces T10b2b's unconditional-zero stub with structural
comparison: param count + per-position param tEq + return tEq +
conv tag equality. Adding a rule the checker shipped without is
the same precedent as T10b1's noreturn-as-bottom — not a defect
T10b2b shipped with, a precondition the closures arc surfaces.

### tcCallIndirect / tcTailCallIndirect rules

Mirror tcCall but pull params/ret from the callee's FnType
instead of an FnSig in the fn-table. New `errTcNotFnType`
diagnostic for callees that don't type to FnType.

### Helper: fnSigToFnType

Builds an FnType from an FnSig at type-check time (extracts
param types from the FnSig's Param 3-tuple list and copies them
into a Type-only array for the FnType's params field).

### Emit lowerings

Four new emit defns:
- **emitFnRef**: emits `vR = func_addr.i64 fnN`.
- **emitCallIndirectValue**: emits `vR = call_indirect sigN,
  vCallee, args` (or `call_indirect ...` followed by trap for
  noreturn callees in value position).
- **emitTailCallIndirect**: non-tail call in tail position;
  emits the call then return / trap.
- **emitTailTailcallIndirect**: emits
  `return_call_indirect sigN, vCallee, args`.

The indirect-call sites reuse the existing `sigN` declarations
that `emitFnDecls` produces for the fn-refs preamble. T11
special-cases TCallIndirect-where-callee-is-TFnRef: the sigref
shape comes from the callee's known FnSig. The general case
(callee is an arbitrary FnType-typed Term) lands at T12 with
lambda introducers and properly threaded sigrefs.

### Dogfood: bufGrowCap calls go through the indirect-call IR

`elabCall` special-cases the callee name `bufGrowCap`; all three
call sites elaborate via TFnRef + TCallIndirect/TTailCallIndirect.
Coverage:
- Value-position (line 512 in `bufGrow`, line 622 in
  `listGrow`): `call_indirect`.
- Tail-position (line 523 in `bufGrowCap`'s recursive
  self-call): `return_call_indirect`.

Both opcodes exercised in a single freeze-gate run. Per audit
ask 4 resolution: lexDie was the original candidate but it's
noreturn, which precludes `return_call_indirect` (the SIG return
type would not match the enclosing defn's). bufGrowCap is
non-noreturn so both indirect-call lowerings are structurally
legal.

Verified in T11/frozen.clif: 2 plain `call_indirect`, 2
`return_call_indirect`, 4 `func_addr.i64` site emissions.

## What it does NOT change

- Lambda surface form. T12.
- Closure records / capture. T13.
- Bulk migration of direct calls to indirect. T14.
- `typeToEmitTag` / `cwAnyTy` FnType branches. T12 (when FnType
  values flow through emit as parameter / return types in defn
  signatures). T11's IR refinement passes only FnType internal
  pieces (params, ret, conv) through the existing emit-path
  helpers; FnType values themselves don't reach typeToEmitTag /
  cwAnyTy.
- Currying / partial application. Per
  [[project-no-currying]] malformed today.
- Polymorphic function types. Polymorphism arc.
- Memory model decisions for closure records. Runtime-semantics
  arc; closures arc defers per ARC-PROPOSAL §3 M1.

## Caller invariants

The `typeToEmitTag` / `cwAnyTy` reroute invariant established
at T10b2a is preserved. Verified against T11.A's source:
- Five non-helper primKind sites are all type-checker
  (parseOneParam noreturn-as-param check, tIsLong, tIsNoreturn,
  tEq's Prim-vs-Prim arm), all tagPrim-guarded.
- T11's emit-path additions read FnType *internal pieces*
  (params, ret, conv) which route through cwAnyTy / cwFnRet /
  cwConvName via existing paths. FnType *values* don't reach
  typeToEmitTag / cwAnyTy.

T12's lambda introducer extends the helpers to handle FnType
when lambda values start flowing as parameter / return types in
defn signatures. The future-tier breadcrumb at lines 2810-2814
of T10b2a's source already names this extension; T11 preserves
it intact.

## Bootstrap

No bridge directory. T10b2b.A parses everything T11's source
uses:
- New `(data Term ...)` variants are additive.
- New `tcCallIndirect` rule is internal to tcExpr.
- New emit-path defns use existing infrastructure
  (cwiSextend, cwFreshV, etc.).
- The FnType extension to carry conv is a `(data ...)` field
  addition — the synthesizer regenerates `fnTypeConv`
  automatically.

T10b2b.A → T11.A direct build path. **Eighth no-bridge tier in
a row** (T6, T8, T10a, T10b1, T10b2a, T10b2b, T11).

## Verification

`tools/freeze-gate.sh 11` passes all six checks:
1. Build T11.A from frozen.clif.
2. T11.A self-emit equals frozen.clif (byte-identical).
3. Build T11.B from T11.A's self-emit.
4. T11.B self-emit equals T11.A's self-emit.
5. factorial.talma → exit 120.
6. hello.talma → "hello, world\n", exit 0.

## Sizes

- `src/compiler.talma`: 4322 lines (T10b2b was 3976; +346
  lines). Concentrated in three areas: the four new emit defns
  with their commentary (~150 LOC), the tEq FnType structural
  rule + tEqTypeArray helper + tcCallIndirect + tcCallArgsTypes
  + fnSigToFnType (~80 LOC), and the file-header rewrite
  describing T11's scope (~80 LOC).
- `frozen.clif`: 354137 bytes (T10b2b was 329337; +24800 bytes,
  +7.5%). The growth concentrates at the bufGrowCap call sites
  where each direct call became `vCallee = func_addr.i64 fnN;
  vR = call_indirect sigN, vCallee(args)` — substantially more
  verbose than the direct call.

## Carry-forwards

- T12+'s closures-arc work (lambda introducer, capture, dogfood,
  currying decision).
- The `typeToEmitTag` / `cwAnyTy` extension to FnType (T12 when
  FnType values flow through emit).
- The pre-existing data-decl-without-malloc-extern crash. Latent
  across six tiers (T10a, T10b1, T10b2a, T10b2b, T11). Disposition
  unchanged: gated on the absence of `(extern "malloc" ...)` in
  user source; compiler's own source has it; bulk migration
  doesn't trigger.
- Per-Term-position diagnostics. Same status.
- The future-tier breadcrumbs at T10b2a's `typeToEmitTag` /
  `cwAnyTy` comments (lines 2810-2814). T11 preserves them; T12
  acts on them. The pattern of naming future-tier extensions in
  source comments is precedent worth preserving.
