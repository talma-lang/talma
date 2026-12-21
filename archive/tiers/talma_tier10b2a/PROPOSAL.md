# T10b2a proposal: emit-path extension for DataType-tagged Type values

T10b2a is the first half of the T10b2a/T10b2b split, recognised
as a tier of its own per audit 2026-05-17 mid-implementation.
T10b2b (the bulk migration tier proper) follows after T10b2a
freezes.

T10b2a is one feature: extend the emitter's nine `primKind`-based
dispatch sites so they handle `DataType`-tagged Type values in
addition to the existing `Prim`-tagged ones. DataType values
lower physically to heap-pointer-shaped 64-bit values (CLIF
`i64`); rendering and dispatch should treat them as such. T10b1
neither produces nor consumes DataType-tagged Type values at any
emit-time site, so the existing `(primKind ty)` unwrap is safe
under T10b1's conditions; T10b2b's synthesizer change introduces
the new shape and the emit path needs to handle it before that
change can land.

## 1. Framing: stage-of-development feature gap, not a bug

Per [[feedback-bug-vs-limitation]] and
[[feedback-decisions-against-current-state]]: this is **not**
a bug T10b1 shipped with. T10b1's `cwFnRet`, `cwDirRet`, and the
seven sibling primKind-dispatch sites were correct for T10b1's
conditions:

- The synthesizer at T10b1 hardcodes `i64` on every constructor's
  declared return.
- No hand-coded defn in T10b1's source declares a variant return
  type either.
- `parseType` only produces DataType values when invoked on
  identifiers registered in `vt`, and at T10b1 only hand-coded
  parameter declarations could choose what `parseType` returns
  — and none of them name a registered variant type.

Every Type value flowing into `cwFnRet`, `cwDirRet`, etc. at
T10b1 is therefore guaranteed to be `(Prim ...)`. The unwrap is
total and correct under T10b1's conditions.

T10b2b's synthesizer change — `synthCtorDefn` and
`synthFieldAccessor` threading `tNp/tNl` for return / parameter
type slots — turns synthesized constructors and accessors into
defns whose declared return / parameter types are DataType.
Once that lands, the emit path's primKind-based dispatch sites
encounter inputs they don't currently handle. **This is a feature
gap T10b2b's preconditions surface, not a defect T10b1 shipped
with.** The same shape as the noreturn-rule precondition that
produced the T10b1 / original-T10b2 split: a precondition for
the bulk migration that has to land in its own tier first.

The protocol response is the same: surface, frame the work as a
new feature for the new conditions, land it as a tier.

## 2. Substrate audit: the nine sites

`grep -n primKind talma_tier10b1/src/compiler.talma` surfaces 17
matches across 12 distinct dispatch contexts. Three are
**structurally safe** because they `iand`-guard on `tagPrim`
first (1502 parseOneParam, 2186 tIsLong, 2191 tIsNoreturn) or
on tagPrim-tag-equality (2207-2208 tEq Prim-vs-Prim). Nine
remaining unguarded sites need extension.

| Line | Site | Kind | Triggered by |
|---|---|---|---|
| 2086 | `callOrTailcall` noreturn check on callee return | dispatch | T10b2b synthesizer change + FnSig.ret migration |
| 2718 | `cwFnRet` function-header return rendering | render | T10b2b synthesizer change |
| 2724 | `cwDirRet` extern directive return rendering | render | T10b2b synthesizer change |
| 3014 | `cwiCoerceFromI64` target-type dispatch | dispatch | T10b2b parameter migrations (callee-arg coercion) |
| 3041 | `cwWriteParamTypes` callee param rendering | render | T10b2b parameter migrations |
| 3305 | `emitCallValue` callee-return dispatch | dispatch | T10b2b synthesizer change + FnSig.ret migration |
| 3535 | `emitTailCall` callee-return dispatch | dispatch | same |
| 3550 | `emitReturnCoerced` enclosing-return dispatch | dispatch | T10b2b parameter migrations on defns declaring variant returns |
| 3607 | `bindParamVidsGo` parameter dispatch | dispatch | T10b2b parameter migrations |
| 3646 | `cwWriteBlock0Params` block0 param rendering | render | T10b2b parameter migrations |

The 10 entries break into 4 **render** sites (cwFnRet, cwDirRet,
cwWriteParamTypes, cwWriteBlock0Params) — they emit type names
into `.clif` text — and 6 **dispatch** sites (callOrTailcall,
cwiCoerceFromI64, emitCallValue, emitTailCall, emitReturnCoerced,
bindParamVidsGo) — they branch on the inner CoreType tag to
produce different code shapes.

## 3. The extension shape

Every DataType-tagged Type value in T10b2b's source describes a
heap-pointer-shaped runtime value (a tagged tuple allocated by
malloc). At the CLIF level, all such values are 64-bit pointers
addressed with `i64` registers. So:

- **Render sites (4)** emit `i64` for any DataType input —
  identical to how `(Ptr)` already renders today (line 2705 of
  `cwTy`: `((Ptr) (cwCstr cw (addrOf clI64Name)))`). The
  rendering does not need a new CLIF type; it reuses `i64`.
- **Dispatch sites (6)** treat a DataType input as the
  Long/Ptr-equivalent path. Existing dispatches branch on
  Long-vs-Int/Byte width (e.g. emitCallValue's
  `(iand (icmpNe rt (tagInt)) (icmpNe rt (tagByte)))`
  distinguishes "single-fresh-vid" wide types from
  "ireduce-needing" narrow types). DataType joins the
  Long/Ptr branch.

Two viable shapes:

### Shape A: per-site dispatch on `tagDataType`

At each of the 9 sites, add an upfront check:

```
(if (icmpEq (getField ty 0) (tagDataType))
    <DataType-handling>
    <existing-Prim-handling>)
```

Where `<DataType-handling>` is whatever the Long/Ptr arm of the
existing dispatch does (for renderers, emit `i64`; for dispatch
sites, take the wide-type branch). Mechanical, repeats the
shape 9 times, ~5-15 LOC each plus per-site comments.

### Shape B: shared helper + reroute

Introduce a helper that maps any Type to its **emit-relevant
CoreType tag**, treating DataType as Long:

```
(defn typeToEmitTag ((ty i64)) i64
  (if (icmpEq (getField ty 0) (tagDataType))
      (tagLong)
      (getField (primKind ty) 0)))
```

Reroute the 6 dispatch sites' `(getField (primKind ty) 0)` reads
through `(typeToEmitTag ty)`. For the 4 render sites, introduce
a separate helper `cwAnyTy` that pattern-matches:

```
(defn cwAnyTy ((cw i64) (ty i64)) i64
  (if (icmpEq (getField ty 0) (tagDataType))
      (cwCstr cw (addrOf clI64Name))
      (cwTy cw (primKind ty))))
```

Reroute the 4 render sites through `cwAnyTy` instead of
`(cwTy ... (primKind ty))`. The cwFnRet / cwDirRet noreturn
checks dispatch against `typeToEmitTag` so the noreturn-only
branch fires only when the input is genuinely
`(Prim Noreturn)`.

Shape B concentrates the new behaviour in two helpers; the 9
call sites become ~2-3 LOC changes each plus the helpers.
Shape A spreads the new behaviour across the 9 sites.

### Recommendation: Shape B

Concentrating the extension in two helpers means future tier
changes to the emit-path's Type handling have one site to
update (the helpers) rather than nine. A future tier that
introduces, say, structural tuple types or polymorphic types
extends the helpers; the 9 call sites don't change.

Shape A would scatter the extension across the file. Per
[[feedback-option-preservation]], concentrating the extension
in helpers preserves the option of richer Type handling later;
scattering pre-decides that "every emit-path Type access knows
about DataType inline."

## 4. What T10b2a does NOT change

- The synthesizer signature change. T10b2b.
- Any `(data ...)` field declarations. T10b2b.
- Any parameter declarations. T10b2b.
- The `(data CallConv ...)` declaration. T10b2b.
- The master `tEq` Long-as-universal clause's commentary. T10b2b.
- Any `; T9 escape hatch:` comments. T10b2b.
- Any `tcExpr` rules. T10b1 already had the noreturn rule;
  T10b2a touches only the emitter.

## 5. Bridge required? No.

T10b1.A parses everything T10b2a's source uses:

- The new helpers `typeToEmitTag` and `cwAnyTy` use forms T10b1.A
  already accepts (`if`, `getField`, `icmpEq`, `cwCstr`, `cwTy`).
- The 9 site rewrites replace `(getField (primKind ty) 0)` with
  `(typeToEmitTag ty)` or replace `(cwTy cw (primKind ty))` with
  `(cwAnyTy cw ty)` — both use existing forms.

T10b2a's source compiles under T10b1.A's checker because every
new helper returns `i64` (CoreType-tag values are i64; cwAnyTy
returns the cw thread). T10b1.A's master tEq Long-as-universal
clause covers any incidental Long↔X comparisons.

T10b1.A → T10b2a.A direct build path. **Sixth no-bridge tier in
a row** (T6, T8, T10a, T10b1, T10b2a = sixth).

## 6. Verification

`tools/freeze-gate.sh 10b2a` runs the standard six checks. The
extension is structurally inert under T10b2a's own source —
T10b2a still doesn't *produce* any DataType-tagged Type values
at emit time (that's T10b2b's synthesizer change). So
`typeToEmitTag` always falls through to the Prim path, and
`cwAnyTy` always falls through to `(cwTy cw (primKind ty))`.
The existing fixed-point holds because for every Type input the
new helpers produce identical output to the existing inline
code.

This is a slightly unusual property: T10b2a lands a feature
whose behaviour-changing branches are not exercised by T10b2a's
own source. The justification is that the feature is a
precondition for T10b2b: T10b2b can't land synthesized DataType
return types without T10b2a's emit-path extension. The
branch-coverage gap is intentional and named here so future
readers don't read it as an oversight.

The branches *are* exercised at T10b2b's freeze-gate, when the
synthesizer change starts producing DataType values that flow
through the new helpers.

No adversarial test at T10b2a (no checker rejection to
demonstrate). The adversarial test lands at T10b2b alongside
the master tEq commentary rewrite.

## 7. Diff budget

- Two new helper defns (`typeToEmitTag`, `cwAnyTy`): ~10 LOC.
- 10 call-site reroutes through the helpers: ~2-3 LOC each net,
  ~25-30 LOC across all sites.
- Comment blocks at the helpers and at the rerouted sites
  explaining the extension and naming the bridge framing:
  ~20 LOC.

**Total estimate: 55-70 LOC.** Well under the soft cap.

## 8. Out of scope (deferred to T10b2b)

Per [[feedback-option-preservation]]:

- `(data CallConv (CcTail) (CcSysv))` declaration + the five
  caller rewrites.
- Synthesizer signature change (`synthCtorDefn` and
  `synthFieldAccessor` parent-type threading).
- (data ...) field-decl migrations: Term, FnSig, FnEntry,
  DefnEntry, Type.
- Parameter declaration migrations across the ~78 defns
  enumerated in T10b2's earlier substrate audit.
- Master `tEq` clause commentary rewrite.
- Store-builtin val-slot rule tightening.
- Residual `; T9 escape hatch:` comment cleanup at sites that
  are correctly typed.
- Adversarial test for the bulk migration.

T10b2b's PROPOSAL stages fresh after T10b2a freezes, with the
substrate audit re-anchored against T10b2a's extended emit
path.

## 9. Carry-forwards

After T10b2a freeze:

- The bulk migration scope listed in §8.
- The pre-existing data-decl-with-accessor compilation crash
  inherited from T10a. Disposition unchanged.
- Per-Term-position diagnostics. Same status.

## 10. Audit asks

Two narrow decision points:

1. **Shape A vs Shape B.** §3 recommends Shape B (two shared
   helpers, `typeToEmitTag` + `cwAnyTy`). Concentrates the new
   behaviour; future tier changes to Type handling have one
   site to update. Shape A scatters across nine sites.
2. **Branch-coverage gap at freeze.** §6 acknowledges T10b2a's
   own source never produces DataType-tagged Type values at
   emit time, so the new branches in `typeToEmitTag` /
   `cwAnyTy` are not exercised by T10b2a's freeze-gate. The
   branches ARE exercised at T10b2b's freeze. The justification
   is that the feature is a precondition for T10b2b. The
   alternative would be to bundle T10b2a and T10b2b into one
   tier so the branches get exercised at one freeze; that's
   what the audit decided against.

Substrate findings worth flagging back, beyond the table in §2:

- **The "primKind sites" in tEq** (lines 2207-2208) and **tIsLong** (2186) **/ tIsNoreturn** (2191) **are tagPrim-guarded** and remain on the Prim-only path. They don't need extension; tEq's existing structural comparison already handles DataType-vs-DataType via the `tagDataType` arm at line 2209-2211. Confirms the audit's "structurally safe" classification for these three.
- **`parseOneParam`'s noreturn-as-param check** (line 1502) is also tagPrim-guarded; it correctly rejects only `(Prim Noreturn)` parameters and accepts `(DataType ...)` parameters. T10b2a doesn't touch it.
