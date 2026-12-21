# T10b2b proposal: bulk migration of variant-typed annotations

T10b2b is the bulk dogfood half of the T10b2a/T10b2b split. T10b2a
landed the emit-path extension (typeToEmitTag, cwAnyTy) that lets
DataType-tagged Type values flow through the emitter as
heap-pointer-shaped 64-bit values. T10b2b retypes parameter and
field declarations across `compiler.talma` from the i64
placeholder to their morally-correct variant types, declares
`(data CallConv (CcTail) (CcSysv))` and rewrites the integer-shape
callers, threads parent variant types through the synthesizer
(`synthCtorDefn`, `synthFieldAccessor`), tightens store-builtin
val-slot rules, and reframes the master `tEq` clause's commentary
as the now-narrower structural bridge mediating only type-checker
comparisons.

> **Decisions against current state.** T10b2b is decided against
> T10b2a.A's checker AND extended emitter, not earlier tiers'.
> The noreturn-as-bottom rule (T10b1) is in place. The emit-path
> Type extension (T10b2a) handles DataType returns and parameters
> natively. The master `tEq` Long-as-universal clause stays
> structurally; only its commentary narrows.

## 1. Substrate audit (load-bearing)

Re-audited against T10b2a.A's source. The substrate has shifted
twice since T10b2's earlier estimates (T10b1 added the noreturn
rule; T10b2a added the emit-path helpers).

### 1.1 Parameter sites — Surface count reconciliation (audit ask 2)

T10b2's earlier proposal estimated 24 Surface-typed defns; T10b2a's
freeze message recorded 38 after a second walk. The actual count
against T10b2a.A is **44 Surface-typed defns**. Both earlier
counts undercounted parser/check helpers; **44 is a recount, not
a scope expansion** — none of these defns are new since T10b2's
substrate audit, the earlier walks just missed parser/collect/check
helpers.

Reconciled enumeration:

**Surface-typed first param `(s Surface)` (21 defns):**
sTag (892), sLine (893), sCol (894), sidentEqCstr (1373),
parseType (1413), expectIdent (1439), isFormNamed (1544),
formItem (1555), elabExpr (1671), elabVar (1683), elabForm (1688),
elabFormGo (1696), elabDestructureLet (1735), elabLet (1769),
elabIf (1790), elabSwitch (1798), isUnderscore (1867),
elabMatch (2032), elabTuple (2048), elabGetfield (2062),
elabAddrof (2074), elabBuiltin (2084), elabCall (2091).

(`scopeContains` at line 1487 has `(s i64)` syntactically but
takes a scope cons-cell; NOT Surface. Stays i64.)

**Surface-typed non-`(s)` first/early param (23 defns):**
expandVariant (1227, `variantForm`), expandDataDecl (1279,
`dataForm`), parseParams (1498, `sl`), parseOneParam (1511,
`item`), checkNoDupParam (1531, `nameE`),
checkNoDupParamGo (1534, `nameE`), collectExtern (1565, `form`),
collectExternData (1581, `form`), collectData (1594, `form`),
collectDataWithPayload (1605, `payload`), collectDefnSig (1615,
`form`), collectHeader (1632, `form`), collectHeaderGo (1639,
`form`), elabFormGo (1696, `head`), elabDestructureLet (1735,
`binders`), destructScopeExtend (1747, `binders`),
buildDestructBinds (1758, `binders`), elabOneCase (1822, `caseE`),
checkNoDupTag (1836, `tagE`), checkNoDupTagGo (1839, `tagE`),
isDefaultArm (1946, `armForm`), elabMatchArm (1956, `armForm`),
elabBuiltin (2084, `head`), elabCall (2091, `head`),
elabDefnBody (2126, `form`).

(elabFormGo, elabBuiltin, elabCall each carry both a Surface `(s)`
and a Surface `(head)`, so they appear in both lists; counted once
toward the 44 total.)

**Total Surface-typed defns: 44.**

### 1.2 Other parameter sites

| Variant type | Count | Sites |
|---|---|---|
| **Term** | 17 defns + 4 helpers | tcExpr, collectRefs, the eight `emitValue*` defns, the eight `emitTail*` defns. Plus tcSwitch's `(scr Term) (def Term)`, elabDestructureLet's `(valTerm Term)`, buildDestructBinds's `(inner Term)`, buildMatchBinds's `(inner Term)`. ~21 sites total. |
| **Token** | 1 return | `tokAt` returns Token; locals in parseExpr/parseList* infer. |
| **CallConv** | 22 sites | 19 elab*-family `(curConv i64)`; callOrTailcall `(curConv i64)`; cwMake `(conv i64)`; cwReset `(conv i64)`; cwConvName `(cv i64)`. (defnConv's return is CallConv after migration; not a parameter site itself.) |
| **Type** | 12 sites | tcExpr `(retTy)`, tcCall, tcCallArgs, tcSwitch, tcSwitchArms `(defTy)`, tcTuple, tcTupleEls, tcBuiltin, tcBuiltinUnary `(paramTy)(resultTy)`, tcBuiltinBinary `(p0Ty)(p1Ty)(resultTy)`, plus tEnvExtend `(ty)`, tIsLong `(ty)`, tIsNoreturn `(ty)`, tEq `(a)(b)`. |
| **Program** | 1 | typeCheck `(prog i64)`. |
| **FnSig** | 4 sites | callOrTailcall `(sig)`, emitCtx `(sig)`, emitReturnCoerced `(sig)`. (The fourth is a local `csig` in emitCallValue/emitTailTailcall/emitTailCall — locals infer.) |

False positives (verified, stay i64): LexState 5-tuples (29 sites
in lexer), scope cons-list (`sc`, scopeContains's `s`), env
cons-list, heterogeneous arrays (`toks`, `args`, `cases`, `els`,
`items`, `params`, `fns`, `data`, `vt`, `seen`, `acc`, `binders`-when-
used-as-array, `refs`, `tbl`, `defns`), 4-tuple state aggregates
(`ctx`, `cw`, `bufs`), buffer 3-tuples (`buf`, `b`), raw heap
pointers (`rawBuf`, `widBuf`, `argBuf`).

### 1.3 (data ...) field-decl migrations

Five declarations affected:

```
(data Term
  (TLitInt   (value i64))
  (TVar      (np i64) (nl i64))
  (TLet      (np i64) (nl i64) (val Term) (body Term))
  (TIf       (cond Term) (th Term) (el Term))
  (TCall     (np i64) (nl i64) (args i64) (n i64))    ; args is array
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

Surface, Token, DataEntry, Program field declarations stay
unchanged (slices, integers, arrays).

### 1.4 (data CallConv ...) declaration + caller rewrites

**Seven** call sites of `(ccTail)` / `(ccSysv)` in T10b2a.A's
source. Three are tag-comparison sites (need rewrite to Path A);
four are storage/return sites (flow through unchanged in
surface):

| Line | Site | Shape |
|---|---|---|
| 1562 | defnConv body | `(ccSysv)` — return value, flows into FnSig.conv slot |
| 1563 | defnConv body | `(ccTail)` — return value, same |
| 1578 | collectExtern | `(fnSig params ret (ccSysv))` — passes into FnSig.conv |
| 2113 | callOrTailcall | `(icmpEq curConv (ccTail))` — **tag comparison** |
| 2114 | callOrTailcall | `(icmpEq (fnSigConv sig) (ccTail))` — **tag comparison** |
| 2800 | cwConvName | `(icmpEq cv (ccTail))` — **tag comparison** |
| 3934 | main | `(cwMake (ccTail) out0)` — passes into cwMake's conv |

Path A rewrites for the three tag-comparison sites (per audit
ask 5):

```
(icmpEq (getField curConv 0) (tagCcTail))
(icmpEq (getField (fnSigConv sig) 0) (tagCcTail))
(icmpEq (getField cv 0) (tagCcTail))
```

Synthesized `tagCcTail` and `tagCcSysv` are zero-arg defns
returning the raw integer tag value (declaration-order: 0 and 1).
Pattern matches T9's existing tag-extraction at lines 2238-2240:
`(getField a 0)` reads slot 0 of a constructed variant value
(the tag), comparing against the synthesized tag-defn's i64
result.

The three storage sites (defnConv × 2, collectExtern, cwMake's
caller in main) flow `(ccTail)` / `(ccSysv)` as constructed
CallConv values into FnSig.conv slots and cwMake's conv
parameter; those slots become CallConv-typed in B.3 and B.2
respectively, so the data flow is consistent.

### 1.5 Synthesizer signature change

`synthCtorDefn` (line 1095 in T10b2a.A) and `synthFieldAccessor`
(line 1106) hardcode `(addrOf synthI64) 3` for return-type and
parameter-type slots. T10b2b threads `tNp/tNl` from
`expandVariant` through:

- `synthCtorDefn` signature gains `(tNp i64) (tNl i64)`; body's
  `synthDefnForm` call uses `tNp tNl` for the return slot.
- `synthFieldAccessor` signature gains `(tNp i64) (tNl i64)`;
  the body's `pInner1` push of the "v" identifier becomes the
  parameter name and `pInner2` carries the parent-type SIdent
  (built via `synthIdent line col tNp tNl`).
- `expandVariantFields` (line 1238) threads `tNp/tNl`.
- `expandVariant` (line 1227) already has `tNp/tNl` in scope;
  passes them into both calls.

`synthTagDefn` keeps return type i64 — tags genuinely are i64.

### 1.6 Heterogeneous-array element loads (the single live bridge case)

Sites where `(loadI64 ...)` over an array yields a value
immediately passed to a Term-typed (or other variant-typed)
callee. Per §1.7's correction, this is the **only** live bridge
case at T10b2b — emit-path Long↔DataType is handled natively by
T10b2a's helpers, and constructor body returns are not actually
checked against declared returns. Verified against T10b2a.A:

- collectRefsCases (line 3068): `(loadI64 (iadd cases ...))` then `(caseBody c)` then `(collectRefs ... fns data)`.
- collectRefsArgs (3076): `(loadI64 (iadd args ...))` then `(collectRefs a fns data)`.
- tcCallArgs (~2363): `(loadI64 ...)` then `(tcExpr arg ...)`.
- tcSwitchArms (~2406): `(loadI64 ...)` then `(caseBody c)` then `(tcExpr body ...)`.
- tcTupleEls (~2426): `(loadI64 ...)` then `(tcExpr e ...)`.
- emitCallArgsGo (~3370): `(loadI64 ...)` then `(emitValue cw env ctx a)`.
- emitValueListGo (~3460): `(loadI64 ...)` then `(emitValue cw env ctx e)`.
- emitSwitchCasesValue, emitSwitchCasesTail: load case → caseBody → emitValue/emitTail.

All flow `(Prim Long)` (loadI64's declared result) into
`(DataType Term)` callees. The master `tEq` clause's structural-
bridge role covers them.

### 1.7 Synthesized constructor body returns (NOT a live bridge case)

After B.1's synthesizer change, a constructor like
`(defn tLet ((np i64) (nl i64) (val Term) (body Term)) Term
  (tuple (tagTLet) np nl val body))` has declared return `Term`
but the body's `(tuple ...)` form types to `(Prim Long)` per
path-(a). The driver `typeCheckGo` does NOT compare the body's
return type to the declared return type (it discards the
tcExpr result; only tail-call returns are checked against
declared return). So this bridge case **doesn't actually trigger
a tEq comparison at type-check time**.

Re-audited finding: with the typeCheck driver discarding the
body return, the constructor-body bridge case from T10b2's
earlier proposal is **not load-bearing for any tEq comparison**
under T10b2a.A's checker. It's a case that *would* fail tEq if
the driver checked body return, but it doesn't.

The master tEq clause's bridge role narrows further than
T10b2's earlier framing claimed. Concretely, after T10b2b:

- **Heterogeneous-array element loads** (§1.6) — Long→Term/etc. via tEq's master clause. Real bridge case.
- **i64 literals into variant-typed slots** — e.g. `(tCall np nl args 1)` where 1 is a literal `(Prim Long)` flowing into args's count slot which is i64 — already i64 on both sides, no bridge needed.
- **Constructor-body returns** — would be bridge if checked; not checked, so not a bridge case in practice.

The bridge mediates a single shape: heterogeneous-array element
loads at type-check time. That's the narrowed framing T10b2b's
§5 commentary lands.

### 1.8 Disposition of escape-hatch comment sites

Twelve `; T9 escape hatch:` markers in T10b2a.A. Per-site:

| Line | Site | Disposition |
|---|---|---|
| 35 | top-of-file | Update to T10b2b's narrowed bridge framing |
| ~2168 | section 9 comment | Same |
| ~2226 | tEq comment block | **Rewrite** as narrowed structural-bridge framing per audit |
| ~2299 | tcExpr comment block | Rewrite as bridge framing |
| ~2444 | tcTuple result rule | Relabel as bridge mediator |
| ~2532 | store-builtin val slot | **Delete comment** + tighten rule (storeI8 expects Byte etc.) |
| ~2724 | cwTy declaration | **Delete** (cwTy is correctly typed; (ty CoreType) was T9's dogfood) |
| ~2806 | cwFnRet primKind unwrap | **Delete** (T10b2a routed through typeToEmitTag; correctly typed) |
| ~3410 | emitCallValue rt unwrap | **Already deleted** in T10b2a's reroute; no comment to remove |
| ~3659 | emitReturnCoerced rt unwrap | **Already deleted** in T10b2a's reroute |
| ~3725 | bindParamVidsGo tt unwrap | **Already deleted** in T10b2a's reroute |

Plus the comment lines at 35 and ~2168 update to reflect T10b2b's
narrowed bridge framing rather than the "T9 escape hatch" framing.

### 1.9 Reroute-invariant verification (audit ask 1)

`grep primKind talma_tier10b2a/src/compiler.talma` against T10b2a.A
shows five non-comment primKind sites outside the typeToEmitTag /
cwAnyTy helpers themselves:

- 1526 `parseOneParam` noreturn-as-param check — tagPrim-guarded at line 1525. Type-checker, not emit-time.
- 2215 `tIsLong` — tagPrim-guarded. Type-checker helper.
- 2220 `tIsNoreturn` — tagPrim-guarded. Type-checker helper.
- 2236-2237 `tEq` Prim-vs-Prim arm — guarded by tag-equality at 2235. Type-checker.

All five are **type-checker** sites, not emit-time. The reroute
invariant T10b2a established holds: every emit-time primKind
access goes through the helpers. T10b2b's parameter migrations
do not introduce new emit-time primKind reads; the parameter
migrations rewrite declaration types in defn signatures, not
primKind accesses.

The four type-checker sites stay primKind-direct because they
ARE the type-checker's tag-dispatch infrastructure — the
reroute invariant scopes to emit-time only. Comment at the
helpers names this scope correctly already.

### 1.10 Bulk-migration ordering safety (audit ask 3)

T10b2's earlier proposal claimed every intermediate state has
at least one Long on each tEq comparison until B.4. Verifying
against T10b2a.A's checker (rules unchanged from T10b1):

- **tcCallArgs `(tEq aty pty)`**: pty is from `(pTy par)`. After parameter migration to e.g. (t Term), pty = Term. aty is the type of the argument expression. If the argument is a TVar lookup of a binder bound from a constructor call, post-B.1 synthesizer change the binder's type is Term (constructor declared return). tEq Term Term — both sides match exactly, master clause not invoked but structural comparison succeeds. If the argument is a TCall to a non-constructor, the callee's signature determines the type — likely Long for heterogeneous-array reads, Term for migrated callees. tEq Long Term — master clause covers (tIsLong Long = 1).
- **tcCall isTail `(tEq cret retTy)`**: cret is the callee's declared return; retTy is the enclosing defn's declared return. If both are migrated to the same variant type, structural comparison succeeds. If only one is migrated, tEq Long X — master clause covers.
- **tcRequire `(tEq cty (tLong))` for if-cond / switch-scr**: second arg always Long; master clause always permits.
- **TIf `(ior tIsNoreturn ... (tEq tty ety))`**: noreturn rule from T10b1 handles `lexDie`-vs-X cases. Beyond noreturn, both branches type to either Long (heterogeneous-array reads, literal results, builtin results) or to migrated variant types. Pre-B.3 field-decl migration, getField on Term-typed value returns Long under TGetField rule. Master clause covers Long↔X.
- **TSwitch arm noreturn rule**: same shape.

**Verified safe through every intermediate state.** Within B.2,
parameter-family ordering does NOT matter for T10b2a.A's
checker acceptance.

### 1.11 The data-decl-with-accessor crash (audit ask 4)

Carry-forward from T10a, latent across T10b1 and T10b2a.
Probe-tested against T10b2a.A:

- A program with `(data Foo (Foo (val i64)))` and a non-empty
  body crashes the compiler at compile time, exit 139 (SIGSEGV),
  identical behaviour T9, T10a, T10b1, T10b2a.
- The crash also fires from a bare `(data ...)` declaration
  alone (no main, no use of synthesized accessors).
- The crash is **gated on the absence of `(extern "malloc" ...)`
  in the source**. Adding `(extern "malloc" ((size i64)) ptr)`
  to the program eliminates the crash.

Diagnosis: the synthesizer's constructor body
`(tuple (tagFoo) val)` lowers to `malloc + per-slot store` (the
core-calculus tuple lowering per DESIGN.md §6). The emitter's
`collectRefs` walks the synthesized constructor body and adds
`malloc` to the fn-refs list. `(fnFind fns "malloc" 6)` returns
0 if no extern is declared; `(fnEntrySig 0)` then reads slot 1
of a null pointer → SIGSEGV.

**T10b2b's bulk migration on the compiler's own source does NOT
trigger the crash** because the compiler always declares
`(extern "malloc" ((size i64)) ptr)` at line 64. Disposition
unchanged for T10b2b: latent, not load-bearing here. The
narrowed diagnosis ("data-decl in a program that doesn't extern
malloc") is recorded for future-tier reference; the fix belongs
in a later tier (probably alongside whichever tier introduces a
clearer error message for missing externs, or one that synthesises
an `(extern "malloc" ...)` automatically when a `(data ...)` decl
is present).

## 2. The narrowed bridge framing (audit ask: §5 reframe)

T10b2's earlier proposal §5 framed the master `tEq` clause as a
structural bridge mediating two shapes: synthesized constructor
body returns and heterogeneous-array element loads. With T10b2a's
emit-path extension in place, the bridge's role is **narrower**:

- **Emit-path Long↔DataType cases** (callee-return dispatch,
  parameter-type rendering, etc.) are now handled natively by
  `typeToEmitTag` and `cwAnyTy`. The bridge is no longer
  responsible.
- **Synthesized constructor body returns** are not actually
  compared against the declared return type at type-check time
  (typeCheckGo discards the body return; only tail-call returns
  are checked, and those go through tcCall's existing rule). So
  this case is not a live bridge case.
- **Heterogeneous-array element loads** at type-check time
  remain the bridge's role: `(loadI64 ...)` returns Long, the
  result flows into a Term-typed callee parameter, tEq's
  master clause mediates.

The bridge mediates **one shape**: type-checker comparisons at
heterogeneous-array element-load boundaries. T10b2b's §5
commentary lands this narrowed framing explicitly — future
readers should see the bridge's reduced role rather than
absorbing it silently.

Eliminating this last bridge case requires polymorphic array
typing (give `loadI64` over a typed array its element type).
Future arc; not in scope.

## 3. Phase ordering

Single tier, internal sub-phases for implementer pacing. Build
via T10b2a.A → T10b2b.A → T10b2b.B fixed-point check.

### B.1: Synthesizer signature change + (data CallConv ...) decl + tag-comparison rewrites

Bundled because the call-site rewrites depend on the
`(data CallConv ...)` declaration's synthesized `tagCcTail` /
`tagCcSysv` defns being available.

- Update `synthCtorDefn` to thread `tNp/tNl` for return type.
- Update `synthFieldAccessor` to thread `tNp/tNl` for parameter type.
- Update `expandVariantFields` to thread `tNp/tNl`.
- Update `expandVariant` call sites to pass `tNp/tNl`.
- Add `(data CallConv (CcTail) (CcSysv))` declaration; delete hand-rolled `ccTail` / `ccSysv` defns.
- Rewrite the three tag-comparison sites (callOrTailcall × 2, cwConvName) to Path A.
- Four storage sites (defnConv × 2, collectExtern, cwMake-in-main) flow through unchanged in surface.

After B.1: T10b2a.A still type-checks the result because every
parameter slot receiving a CallConv value is still declared
`i64` (B.2 retypes them). The structural bridge handles
`CallConv ↔ Long` at the slot writes via the master clause's
`tIsLong` arm.

### B.2: Parameter migrations

Walk each defn list and rewrite parameter declarations:

1. CallConv-typed parameters (22 sites) — coordinates with B.1's call-site changes.
2. Term-typed (~21 sites: 17 `(t)` defns + 4 helpers).
3. Surface-typed (44 defns per §1.1).
4. Token-typed: tokAt return.
5. Type-typed (~12 sites in tc* family).
6. Program-typed (typeCheck).
7. FnSig-typed (~3 sites).

Each migration narrows the master clause's coverage at the
declaration site without eliminating live use of the bridge at
heterogeneous-array load boundaries.

### B.3: Field migrations

The five `(data ...)` field updates per §1.3.

After B.3: declarations carry their declared types end-to-end;
constructors and accessors (synthesized in B.1) have matching
signatures.

### B.4: Rule tightening + comment relabel

Lands **after** B.2-B.3 confirm the bridge cases match §1.6-§1.7.
If B.2/B.3 surface an additional bridge case the substrate audit
missed, B.4's commentary reflects it.

- Tighten `storeI8` val-slot rule to expect Byte; `storeI32` val-slot to expect Int.
- Rewrite the master `tEq` clause's comment block to describe the narrowed structural bridge per §2 — single shape (heterogeneous-array element loads at type-check time), future-tier elimination is polymorphic array typing.
- Delete `; T9 escape hatch:` comments at sites that are correctly typed (cwTy, cwFnRet, cwDirRet primKind unwraps now routed through helpers).
- Relabel TGetField-result and TTuple-result rules as bridge mediators with their specific role.

### B.5: Adversarial validation + cleanup

Add `talma_tier10b2b/test/typeerror.talma` and
`talma_tier10b2b/test/run-adversarial.sh`. See §4 below.

freeze-gate.sh stays as-is; adversarial check runs alongside.

## 4. Adversarial test (audit ask 6)

**Test program** (`talma_tier10b2b/test/typeerror.talma`):

```
(extern "malloc"  ((size i64))                 ptr)
(extern "exit"    ((code i32))                 noreturn)

(data Foo (Foo (val i64)))
(data Bar (Bar (val i64)))

; useFoo declared to take Foo; the call site below passes Bar.
(defn useFoo ((x Foo)) i64 (fooVal x))

(defn main () i32
  (let b (bar 0)
    (let _ (useFoo b)
      0)))
```

Note: the program declares `(extern "malloc" ...)` to avoid the
T10a-inherited crash documented in §1.11.

The post-T10b2b checker rejects `(useFoo b)` with:
- exit code: non-zero
- stderr substring: `tier10b2b:` (the new error prefix) and
  `argument type mismatch` (errTcArgType's text)
- the .clif emission stops early (no complete `function %main`
  block in stdout)

**Why this is the right canary:**

- Strict per-call-site argument typing — what the bulk migration delivers.
- User-defined `(data ...)` parent-type tracking through synthesizer signatures (B.1's change).
- `tEq aty pty` rejects: aty is Bar (DataType), pty is Foo (DataType), tags equal but slice names differ → 0. Master clause not invoked (neither side is Long). Genuine strict structural comparison.

**Wrapper script** (`talma_tier10b2b/test/run-adversarial.sh`):

```bash
#!/usr/bin/env bash
set -uo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
TIER="${ROOT}/.."  # talma/
ASM="${TIER}/assembler/target/release/talma_assembler"
FROZEN="${ROOT}/frozen.clif"
TEST="${ROOT}/test/typeerror.talma"
SCRATCH=$(mktemp -d)
trap 'rm -rf "$SCRATCH"' EXIT

# Build T10b2b.A from frozen.clif.
"$ASM" "$FROZEN" "$SCRATCH/t.o" >/dev/null 2>&1 || { echo "assembler failed" >&2; exit 1; }
cc -o "$SCRATCH/t" "$SCRATCH/t.o" >/dev/null 2>&1 || { echo "cc failed" >&2; exit 1; }

# Run on the test program.
set +e
"$SCRATCH/t" < "$TEST" > "$SCRATCH/out.clif" 2> "$SCRATCH/err"
exit_code=$?
set -e

# Assert (a) compilation failed (non-zero exit).
if [ $exit_code -eq 0 ]; then
  echo "FAIL: expected non-zero exit, got 0" >&2
  exit 1
fi

# Assert (b) stderr contains the expected diagnostic substring.
if ! grep -q "tier10b2b:" "$SCRATCH/err" || ! grep -q "argument type mismatch" "$SCRATCH/err"; then
  echo "FAIL: stderr missing expected substring" >&2
  echo "stderr was:" >&2
  cat "$SCRATCH/err" >&2
  exit 1
fi

# Assert (c) compilation stopped before emitting a complete function block.
if grep -q "^function %main" "$SCRATCH/out.clif"; then
  echo "FAIL: stdout contains complete main function block; compilation should have stopped early" >&2
  exit 1
fi

echo "ok: adversarial test rejected with expected diagnostic"
```

The three assertions guard against:
1. Pure exit-code-only check would let runtime crashes pass.
2. Substring-only check would pass for unrelated rejections (parse error, OOM).
3. Stdout-empty check ensures the rejection happened before emit completed (compile-time, not runtime).

## 5. Bridge required? No.

T10b2a.A parses everything T10b2b's source uses:

- `(data CallConv ...)` is a T5c form already supported.
- Synthesizer signature changes are internal source rewrites.
- Parameter and field migrations use type names already
  registered in `vt` (Term, Surface, Token, Type, Program,
  FnSig, FnEntry, DefnEntry, CoreType) plus `CallConv` newly
  declared in this tier.
- T10b2a's emit-path extension correctly handles every
  DataType-tagged Type value that flows through codegen post-B.1.

T10b2a.A → T10b2b.A direct build path. **Seventh no-bridge tier
in a row** (T6, T8, T10a, T10b1, T10b2a, T10b2b).

## 6. Diff budget

- B.1 synthesizer signature change + CallConv decl + 3 tag-extraction rewrites: ~30 LOC source net.
- B.2 parameter migrations (~84 declarations): ~100 LOC.
- B.3 field migrations: ~10 lines across 5 declarations.
- B.4 rule tightening (storeI8/storeI32) + comment block rewrites and deletions: ~30 LOC source net.
- B.5 adversarial test: ~20 LOC test source + ~30 LOC wrapper script.

**Total estimate: 200-280 LOC of net source change** plus ~30 LOC of test scaffolding. Within T10b2's earlier 200-300 LOC estimate; with B.1's emit-path extension factored out into T10b2a (already +126 LOC there), T10b2b's net is in the lower end. Per [[feedback-loc-as-soft-bound]] this is signal not gate.

## 7. Out of scope

Per [[feedback-option-preservation]]:

- **Closure types, polymorphism, generic data structures, effect rows.** Future arcs.
- **Polymorphic array typing.** Would eliminate the last bridge case (heterogeneous-array element loads). Future arc.
- **Structural tuple types**, **TStructConstruct Term node.** No longer load-bearing for the bridge after the §1.7 finding (constructor body returns aren't checked). Future arcs nonetheless.
- **Per-Term-position diagnostics.** Term nodes still carry no source position.
- **Refinement of narrow-type policy.** The i32/i8-widened-to-i64-inside-bodies carve-out from T9 PROPOSAL §7 stays.
- **Subtyping.** No new rules.
- **Exhaustiveness checking on match.** Still T7's mandatory `_` arm.
- **`(data LexState ...)`, `(data EmitCtx ...)`, `(data Buf ...)`.** Container/state types whose useful declaration awaits polymorphism.
- **Hand-rolled `param`, `caseCell`.** Internal aggregates per T6 PROPOSAL §3.
- **Fix for the data-decl-without-malloc-extern crash** (§1.11). Belongs in a later tier alongside extern-validation work.

## 8. Carry-forwards

After T10b2b freeze:

- The narrowed bridge case (heterogeneous-array element loads at type-check time). Future arc: polymorphic array typing.
- The data-decl-without-malloc-extern crash. Latent disposition unchanged; narrowed diagnosis (§1.11) recorded for future-tier reference.
- Per-Term-position diagnostics. Same status.

## 9. Audit asks resolved (substrate audit)

1. **Reroute invariant verified (§1.9).** All five non-helper primKind sites in T10b2a.A are type-checker, not emit-time. T10b2b's parameter migrations don't introduce new emit-time primKind reads.
2. **Surface count = 44 (§1.1).** Recount, not scope expansion. Earlier counts (24, 38) undercounted parser/check helpers; substrate has not grown.
3. **Bulk migration ordering verified (§1.10).** T10b2a.A's checker accepts every intermediate state under B.1→B.5 sequencing. Within B.2, parameter-family ordering doesn't matter.
4. **Data-decl crash narrowed (§1.11).** Triggered by `(data ...)` declarations in programs that don't `(extern "malloc" ...)`. Compiler's own source declares malloc; bulk migration doesn't trigger. Disposition latent; carry-forward to future tier.
5. **CallConv tag-extraction shape Path A (§1.4).** Three tag-comparison sites rewrite to `(icmpEq (getField <X> 0) (tagCcTail))`. Four storage sites flow through unchanged in surface (defnConv × 2, collectExtern, main's cwMake call). Seven call sites total.
6. **Adversarial test (§4).** Foo/Bar user-defined data type mismatch with three-assertion wrapper (non-zero exit, stderr substring, stdout-empty for compile-time-not-runtime).

Substrate findings worth flagging back:

- **§1.7: the constructor-body bridge case isn't actually load-bearing.** typeCheckGo discards the body return type; only tail-call returns are checked. T10b2's earlier framing of "two bridge cases" was right at proposal-time substrate; T10b2b's narrowed framing reflects what the substrate actually requires.
- **§1.11 narrowing.** The T10a-inherited crash is more specific than originally documented: gated on `(data ...)` declarations in programs without an `(extern "malloc" ...)` declaration. Compiler self-source has malloc; user programs that declare data types must also.
- **Surface count 44, not 24 or 38.** Earlier audits undercounted. T10b2b walks the actual list during B.2.
