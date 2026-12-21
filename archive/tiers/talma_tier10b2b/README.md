# talma_tier10b2b — bulk migration of variant-typed annotations

T10b2b retypes parameter and field declarations across
`compiler.talma` from the i64 placeholder to their morally-correct
variant types, declares `(data CallConv (CcTail) (CcSysv))`,
threads parent variant types through the synthesizer, and
reframes the master `tEq` Long-as-universal clause's commentary
as the now-narrowed structural bridge mediating only one shape:
heterogeneous-array element loads at type-check time.

> **Status:** frozen.

T10b2b is the bulk dogfood half of the T10b2a/T10b2b split.
T10b2a landed the emit-path extension (`typeToEmitTag`,
`cwAnyTy`) that lets DataType-tagged Type values flow through
the emitter. T10b2b lands the bulk migration that exercises
that extension.

## What landed

### Synthesizer signature change (B.1)

`synthCtorDefn` and `synthFieldAccessor` now thread `tNp/tNl`
from `expandVariant`. Constructors declare parent-type return;
field accessors declare parent-type parameter. The synthesizer
change is logically distinct from the bulk migration but is a
precondition: without it, the bulk migration's parameter
declarations have no source-level constructors / accessors that
agree on types.

### (data CallConv ...) declaration + tag-comparison rewrites (B.1)

```
(data CallConv (CcTail) (CcSysv))
```

retires the hand-rolled `(defn ccTail () i64 0)` and
`(defn ccSysv () i64 1)`. Numerical tag values align by
declaration order (CcTail=0, CcSysv=1).

Three tag-comparison sites rewrite to Path A
`(icmpEq (getField <X> 0) (tag<V>))`:
- `callOrTailcall`'s `(icmpEq curConv (ccTail))` →
  `(icmpEq (getField curConv 0) (tagCcTail))`
- `callOrTailcall`'s `(icmpEq (fnSigConv sig) (ccTail))` →
  `(icmpEq (getField (fnSigConv sig) 0) (tagCcTail))`
- `cwConvName`'s `(icmpEq cv (ccTail))` →
  `(icmpEq (getField cv 0) (tagCcTail))`

Mirrors T9's existing tag-extraction pattern at lines 2204,
2206 in tEq (Type tag dispatch).

Four storage sites flow through unchanged in surface (defnConv
× 2, collectExtern, main's cwMake call); receivers become
CallConv-typed via the parameter migrations.

### Parameter migrations (B.2)

- 22 CallConv-typed sites: 19 elab*-family `(curConv)`,
  callOrTailcall, cwMake, cwReset, cwConvName.
- 17 Term-typed `(t i64)` sites + 4 helpers (tcSwitch's `(scr) (def)`,
  elabDestructureLet's `(valTerm)`, buildDestructBinds's `(inner)`,
  buildMatchBinds's `(inner)`).
- 44 Surface-typed sites (recount over earlier 24/38 estimates).
- 1 Token-typed site (tokAt's return).
- ~12 Type-typed sites in tc* family + tEnvExtend / tIsLong /
  tIsNoreturn / tEq.
- typeCheck's `(prog Program)`.
- 4 FnSig-typed sites (callOrTailcall, emitCtx, emitReturnCoerced,
  plus locals that infer).
- cwiCoerceFromI64's `(target Type)`.
- cwTy's `(ty CoreType)`, cwFnRet/cwDirRet/typeToEmitTag/cwAnyTy's
  `(ty Type)`.
- param's `(ty Type)`.

### Field-decl migrations (B.3)

```
(data Term
  (TLitInt   (value i64))
  (TVar      (np i64) (nl i64))
  (TLet      (np i64) (nl i64) (val Term) (body Term))
  (TIf       (cond Term) (th Term) (el Term))
  (TCall     (np i64) (nl i64) (args i64) (n i64))
  (TTailCall (np i64) (nl i64) (args i64) (n i64))
  (TSwitch   (scr Term) (cases i64) (n i64) (def Term))
  (TTuple    (els i64) (n i64))
  (TGetField (tup Term) (idx i64))
  (TAddrOf   (np i64) (nl i64))
  (TBuiltin  (np i64) (nl i64) (args i64) (n i64)))

(data FnSig (FnSig (params i64) (ret Type) (conv CallConv)))
(data FnEntry (FnEntry (np i64) (nl i64) (sig FnSig) (isExtern i64)))
(data DefnEntry (DefnEntry (np i64) (nl i64) (line i64) (col i64) (body Term)))
(data Type
  (Prim     (kind CoreType))
  (DataType (np i64) (nl i64))
  (FnType   (params i64) (nParams i64) (ret Type)))
```

### Master tEq commentary rewrite (B.4)

The clause stays structurally; the comment block reframes the
Long-as-universal arm as a documented **structural bridge**
mediating one shape: heterogeneous-array element loads at
type-check time. `(loadI64 ...)` returns `(Prim Long)`; the
result flows into a variant-typed callee parameter; tEq's
master clause mediates the comparison.

The bridge's role narrowed twice from T10b2's earlier framing:
- T10b2a's emit-path extension handles Long↔DataType natively
  at codegen.
- typeCheckGo discards the body return type, so synthesized
  constructor body returns aren't actually checked against
  declared returns. Constructor-body bridge case isn't live.

Eliminating the last bridge case requires polymorphic array
typing — give `loadI64` over a typed array its element type.
Future arc.

### Adversarial test (B.5)

`test/typeerror.talma` declares two unrelated user-defined data
types (`Foo`, `Bar`) and passes a `Bar`-typed value to a
function declared to take `Foo`. The post-T10b2b checker
rejects with `tier10b2b: argument type mismatch` at the call
site, before emit completes.

`test/run-adversarial.sh` asserts:
- (a) non-zero exit code (compilation failed)
- (b) stderr substring matches `tier10b2b:` and `argument type
  mismatch`
- (c) stdout has no complete `function %main` block (compile-
  time, not runtime)

Pure exit-code-only would pass for runtime crashes;
substring-only would pass for unrelated rejections (parse error,
OOM); the stdout-empty assertion ensures the rejection is from
the type checker.

## What it does NOT change

- Closure types, polymorphism, generic data structures, effect rows. Future arcs.
- Polymorphic array typing (would eliminate the last bridge case). Future arc.
- Per-Term-position diagnostics. Term nodes still carry no source position.
- Subtyping rules.
- Exhaustiveness checking on match (still T7's mandatory `_` arm).
- `(data LexState ...)`, `(data EmitCtx ...)`, `(data Buf ...)`. Polymorphism arc.
- Hand-rolled `param`, `caseCell`. Internal aggregates per T6 PROPOSAL §3.

## Carry-forwards

- The narrowed bridge case (heterogeneous-array element loads at
  type-check time). Future arc: polymorphic array typing.
- The pre-existing data-decl-without-malloc-extern crash
  inherited from T10a. Latent across five tiers (T10a, T10b1,
  T10b2a, T10b2b). Narrowed diagnosis (PROPOSAL §1.11): the
  trigger is `(data ...)` declarations in programs that don't
  declare `(extern "malloc" ...)`. The compiler's own source
  declares malloc; bulk migration doesn't trigger. Fix belongs
  in a later tier alongside extern-validation work.
- Per-Term-position diagnostics. Same status.

## Substrate findings recorded during T10b2b

- **Surface count is 44, not 24 or 38.** T10b2's earlier estimate (24) and T10b2a's freeze message (38) both undercounted parser/check helpers. Substrate has not grown since T9; the recount reflects a fuller enumeration. PROPOSAL §1.1 lists all 44 with line numbers.
- **The constructor-body bridge case is not live.** typeCheckGo discards body returns; only tail-call returns are checked. T10b2's earlier "two bridge cases" framing was right for that proposal's substrate but carried a slip the closer audit caught. The bridge mediates **one** shape now.
- **The data-decl-without-malloc crash is more pervasive than originally documented.** Even a bare `(data ...)` declaration without any accessor use triggers it. Disposition unchanged: latent across five tiers, fix belongs alongside extern-validation work.
- **The `scopeContains` parameter is NOT Surface-typed.** Original T10b PROPOSAL incorrectly listed it; corrected during T10b2's substrate audit and preserved in T10b2b's count.

## Bootstrap

No bridge directory. T10b2a.A compiles T10b2b's source directly:
- `(data CallConv ...)` is a T5c form already supported.
- Synthesizer signature changes are internal source rewrites.
- Parameter and field migrations use type names already
  registered in `vt`.
- T10b2a's emit-path extension handles every DataType-tagged
  Type value that flows through codegen post-B.1.

T10b2a.A → T10b2b.A direct build path. **Seventh no-bridge tier
in a row** (T6, T8, T10a, T10b1, T10b2a, T10b2b).

## Verification

`tools/freeze-gate.sh 10b2b` passes all six checks:
1. Build T10b2b.A from frozen.clif.
2. T10b2b.A self-emit equals frozen.clif (byte-identical).
3. Build T10b2b.B from T10b2b.A's self-emit.
4. T10b2b.B self-emit equals T10b2b.A's self-emit.
5. factorial.talma → exit 120.
6. hello.talma → "hello, world\n", exit 0.

Plus `test/run-adversarial.sh` passes the three-assertion canary.

## Sizes

- `src/compiler.talma`: 3976 lines (T10b2a was 3938; +38 lines).
  Bulk of the increase is the master `tEq` commentary rewrite
  and the (data CallConv ...) decl with its commentary; net
  parameter and field-decl edits are ~15 LOC because they're
  type-name swaps in existing signature lines.
- `frozen.clif`: 329337 bytes (T10b2a was 328672; +665 bytes,
  +0.2%). Concentrated at the synthesizer-output sites where
  parent-type-named return / parameter declarations now appear
  in synthesized constructor / accessor preambles, plus the
  three Path-A tag-extraction call sites.
