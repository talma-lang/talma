# T10a proposal: elabMatch lowering update for T10's checker conditions

T10a is the immediate next tier in the type-system arc. It updates
elabMatch's match-arm-binder lowering from raw `tGetField` to calls
to the synthesized variant-field accessors. Under T9's existing
typeCheck, the synthesized accessor's declared signature
(`((v Term)) Term` etc.) flows through `tcCall`'s return-type rule
into the binder, so post-T10a binders carry their declared variant
field types — without any change to typeCheck itself.

T10a is one feature: change how match lowers binders. T10b (the
bulk migration tier) follows in its own PROPOSAL.md after T10a
freezes; T10a is the prerequisite that makes the bulk migration
mechanical.

> **Numbering note.** Both "T9b" and "T10" were on the table per
> PROPOSAL T9 §3. T10 is chosen, paralleling T8's relationship to
> T7 (introducer + bulk dogfood pair, distinct numbers). The split
> into T10a + T10b follows the §4.1 default policy because the
> work has two structurally distinct shapes — same precedent as
> T5a/T5b/T5c.

> **Audit resolved 2026-05-17.** Decisions are in §10 at the
> bottom. This proposal is the design-of-record for T10a only;
> sections 5-9 describe T10b's shape for context, but T10b's
> binding scope-of-record stages fresh in talma_tier10b/PROPOSAL.md
> after T10a freezes (audit fold-in (C)).

## 1. The load-bearing scope question

The substrate audit (§2 below) surfaces a structural problem the
brief did not pre-anticipate: **T7's match-lowering convention
prevents the bulk migration as currently scoped.** Every match arm's
binders are bound via raw `tGetField` per T7 PROPOSAL §2 — under
T10's strict type checker (with the i64-as-untyped escape hatch
deleted from `tEq`), those binders type-check to `(Prim Long)`
because TGetField on any value returns Long under T9's rules. The
binders then flow into recursive calls (`(collectRefs val ...)`,
`(tcExpr val ...)`, etc.) where the recursive parameter is now
declared variant-typed (`(t Term)`). `tEq Long Term` fails.

This is the load-bearing scope question. Three paths, surfaced for
audit decision in §3.

## 2. Substrate audit

### 2.1 Variant-typed parameter sites

Counting `(name i64)` parameter declarations across T9's source by
the type they're morally typed at:

| Variant type | Count | Sites |
|---|---|---|
| **Term** | ~17 defns | `tcExpr`, `collectRefs`, the eight `emitValue*` defns, the eight `emitTail*` defns |
| **Surface** | ~32 defns | All `elab*` (25), `parseType`, `expectIdent`, `isFormNamed`, `formItem`, `sidentEqCstr`, `scopeContains`, `isUnderscore`, plus a handful of helpers |
| **Token** | ~0 explicit defns | `tokAt` returns `i64` (would become `Token`); local lets in `parseExpr`/`parseList*`/`parseByteList*` are inferred |
| **CoreType** | 1 (cwTy) | Already migrated at T9 |
| **CallConv** | 19 sites | `(curConv i64)`, `(conv i64)`, `(cv i64)` — requires `(data CallConv ...)` declaration |
| **Type** | varies | tcExpr/tcCall family — `(retTy i64)`, `(ty i64)` for type-checker-internal uses |
| **Program** | 1 | `typeCheck` takes `(prog i64)` |
| **FnSig** | 4 sites | `callOrTailcall`, `emitCtx`, `emitReturnCoerced`, `emitCallValue` |
| **FnEntry / DataEntry / DefnEntry** | scattered | mostly local lets bound via `fnFind`/`dataFind`/`listGet`-from-defns-list |

False positives that should NOT migrate:

- **`(s i64)` in lexer state** — 27 of the 52 `(s i64)` sites are
  `LexState` 5-tuples (an opaque heterogeneous tuple, not a
  `(data ...)` declaration). Stays `i64` unless T10 also declares
  `(data LexState ...)` (out of scope per the brief's parallel-
  migrations note).
- **`(sc i64)` (scope)** — cons-list with heterogeneous cells.
  Stays `i64`.
- **`(toks i64)`, `(args i64)`, `(cases i64)`, `(els i64)`,
  `(params i64)`, `(fns i64)`, `(data i64)`, `(vt i64)`,
  `(seen i64)`, `(acc i64)`, etc.** — all heterogeneous lists or
  arrays. Their *elements* may be variant-typed but the list
  itself isn't.
- **`(ctx i64)` (emit context)** — 4-tuple, not a `(data ...)`
  declaration yet. Stays.
- **`(env i64)` (typeCheck env, emit env)** — cons-list. Stays.
- **`(cw i64)` (CodeWriter)** — 4-tuple, not declared. Stays.
- **`(buf i64)` (buf), `(b i64)`** — buffer state tuples. Stay.

### 2.2 (data ...) field-type sites

The seven `(data ...)` declarations carrying variant-typed fields:

| Declaration | Field migrations |
|---|---|
| `Term :: TLet` | `(val i64) (body i64)` → `(val Term) (body Term)` |
| `Term :: TIf` | `(cond i64) (th i64) (el i64)` → all `Term` |
| `Term :: TCall / TTailCall / TBuiltin` | `args` is an array — stays i64. `(np i64) (nl i64)` are slice ptrs/lens — stay |
| `Term :: TSwitch` | `(scr i64) (def i64)` → `Term`; `cases` is array, stays |
| `Term :: TGetField` | `(tup i64)` → `Term`; `idx` is integer, stays |
| `Surface :: SInt/SIdent/SString/SByteList` | All fields are slices or integers — no migration |
| `Surface :: SList` | `(items i64)` is array (of Surface); stays |
| `Token :: *` | All fields are slices or integers — no migration |
| `FnSig` | `(ret i64) (conv i64)` → `(ret Type) (conv CallConv)`; `params` is array of Param 3-tuples, stays |
| `FnEntry` | `(sig i64)` → `FnSig`; others stay |
| `DataEntry` | All slices/integers, stays |
| `DefnEntry` | `(body i64)` → `Term`; line/col/np/nl stay integers |
| `Program` | All three fields are arrays/lists, stay |
| `Type :: Prim` | `(kind i64)` → `(kind CoreType)` |
| `Type :: DataType` | `(np i64) (nl i64)` are slices, stay |
| `Type :: FnType` | `(params i64) (ret i64)` — params is array, stays; ret would be `Type` |

The `(kind CoreType)` migration on `Prim` is the most subtle: T9
declared it `i64` to keep the bridge bootstrap simple. T10's bridge
is unnecessary (per the brief's "no bridge needed" note), so this
becomes safely declarable.

### 2.3 Match-lowering interaction (the load-bearing finding)

T7's elabMatch produces match-arm binders via raw `tGetField` (T7
PROPOSAL §2 audit decision). The lowered shape:

```
(let __sN scr
  (tSwitch (tGetField __sN 0)
    [tag0  (let b0_0 (tGetField __sN 1)
            (let b0_1 (tGetField __sN 2)
              <body>))
     ...]
    <default>))
```

Under T9's typeCheck:
- `__sN` has the scrutinee's declared type. With the escape hatch, that's whatever (often Long).
- `(tGetField __sN N)` returns Long (the TGetField escape-hatch rule in tcExpr).
- Each `bN_M` binds Long.

When the surrounding declaration is `(t i64)` (current T9 source), Long
flows fine. When T10 retypes to `(t Term)`:
- `__sN : Term` (after migration)
- `(tGetField __sN 0) : Long` (always — slot 0 is the tag, an integer)
- `(tGetField __sN N) : Long` for N>0 — under T9's rule, but the
  field is morally typed (e.g. `val : Term`)
- The arm body uses `val` in `(collectRefs val fns data)` where
  `collectRefs` is now declared `((t Term) ...)`
- `tEq Long Term` fails under strict comparison

55 match-arm binder bindings across 9 match sites are affected.

### 2.4 Escape-hatch sites in T9's typeCheck

The `; T9 escape hatch:` comments mark 12 sites (across both bootstrap
and src — 6 unique semantic sites doubled). Per the brief's
disposition:

| Site | Disposition |
|---|---|
| tEq Long-as-universal (the master clause) | Delete iff §3 path Y or Z taken; stays under path X |
| TTuple result → Long | Stays — raw tuples still unityped at T10. The (data ...)-typed values come from synthesized constructors which already declare their return type as the variant type. |
| TGetField result → Long | THE LOAD-BEARING ONE per §3. Under path Y/Z this becomes variant-field-typed; under path X it stays Long. |
| store-builtin val slot Long-as-universal | Tighten under path Y/Z (storeI8 val must be Byte etc.); stays under path X |
| cwTy declaration `(ty i64)` | Comment is residual at T9 (cwTy was the dogfood; ty IS already CoreType-typed). Delete the comment regardless of which path. |
| cwFnRet/cwDirRet primKind unwrap | Same — already correctly typed; delete the residual comment |

## 3. Decision: P1 / P2 / P3 (the three paths)

### Path P1: synthesized-accessor lowering at match

elabMatch is updated to lower match-arm binders via calls to the
synthesized variant-field accessors (`tIntValue`, `tLetVal`, etc.)
instead of raw `tGetField`. The synthesized accessors carry the
variant field's declared type; binders bound from accessor calls
acquire that type via TCall's return-type rule.

**What changes:**
- elabMatch's `buildMatchBinds` rewrites: each binder N for variant
  V binds via `(tCall <synthAccessorName V N> <__sN>)` instead of
  `(tGetField <__sN> N)`.
- Field accessors gain proper signatures: `((v Term)) Term` for
  `tLetVal` etc. The synthesizer already emits these.
- Variant-typed parameters across the source migrate cleanly because
  binders carry their field-declared types.

**Cost:**
- elabMatch lowering changes (~30-50 LOC).
- .clif output grows: each match-arm binder becomes a tCall instead
  of a tGetField — ~6-8 lines of CLIF per binder vs ~3 lines.
  Roughly +5-15% on frozen.clif size.

**Per [[feedback-decisions-against-current-state]]:** T7's audit fit
T7's conditions — no type checker existed, parameters weren't
variant-typed, raw `tGetField` was the right shape because the
synthesized-accessor "lower back to the same shape" rationale was
correct then. T10 is a different question against a different state
— typeCheck is active, the migration retypes parameters, and the
synthesized-accessor call is the right shape because the accessor's
declared variant-field type now flows through TCall's signature
lookup. Both decisions are correct for their tier's conditions; this
is not an appeal of T7's audit, it's T10 making its own decision.

**Diff budget:** Bulk migration of all variant-typed parameters and
field types + elabMatch lowering change + escape-hatch deletions ≈
**900-1100 LOC** of net change as a single tier. Per
[[feedback-loc-as-soft-bound]] LOC is signal not gate, but ~1100 is
worth surfacing as the "consider splitting" threshold the brief
itself flagged.

### Path P2: tcExpr context-tracking in match-lowered shapes

T9's elaboration is unchanged. typeCheck gains a "we're inside
match arm V" context tracker; when TGetField at slot N appears
inside such a context, look up V's slot-N declared type via vt.

**What changes:**
- typeCheck threads a "current-match-context" parameter (which
  variant we're inside, plus the match scrutinee's type) through
  tcExpr.
- Detecting "we're inside a match arm" requires recognizing the
  lowering shape: an outer TSwitch with `(tGetField __sN 0)`
  scrutinee and a known per-arm tag value; inside each arm's body,
  TGetField on `__sN` is variant-field-typed.

**Cost:**
- typeCheck infrastructure grows (~80-120 LOC for the context
  tracker).
- The detection is fragile: if the elaborator ever changes the
  lowering shape (e.g. to add intermediate lets), the context
  tracker breaks. Coupling typeCheck to elabMatch's specific
  lowering shape is option-precluding.
- elabMatch can never change its lowering without breaking
  typeCheck. That's a real future-tier constraint.

**Verdict:** Doesn't cleanly preserve options. The audit's
option-preservation discipline argues against this path.

### Path P3: defer Term/Surface/Token migration to a later tier

T10 migrates only the cleanly-migratable sites:
- `(data CallConv ...)` declaration + the 19 `curConv`/`conv` sites
- `(ret Type)` on FnSig + the ret-handling sites (cwFnRet,
  cwDirRet, emitReturnCoerced, callOrTailcall) — already use
  primKind unwrap correctly
- `(kind CoreType)` on Prim — declarable now without bootstrap
  issue
- The handful of non-match-flowing variant-typed sites that don't
  touch match-bound binders (e.g. `(prog Program)` on typeCheck;
  `(sig FnSig)` on emitCtx)
- Residual escape-hatch comment cleanup in cwTy/cwFnRet/cwDirRet
  (these are already correctly typed; the comments are stale)

What stays unmigrated:
- 17 Term-typed defns (collectRefs, emitValue family, emitTail
  family, tcExpr)
- 32 Surface-typed defns (elab* family)
- Token-typed local lets in the parser
- TLet/TIf/TSwitch/TGetField field types (still i64)
- The tEq Long-as-universal master clause

T11 (or whatever number) does the elabMatch lowering change as its
own tier (small, focused) followed by T12 doing the bulk migration.

**Cost:** ~150-300 LOC for T10. The "T10 migration tier" framing
is preserved but at a much smaller scope than the brief envisioned.
T11/T12 split honestly: the elabMatch change is a real feature
change (the .clif output differs), so it earns its own tier.

**What this surfaces about T9's audit:** The audit's argument that
"the goal is the type-tracking infrastructure that T9b's bulk
migration validates against" assumed match-arm binders would be
migratable. They're not, because of T7's lowering decision. The
honest reading is that T9's escape hatch covers more than the audit
realized — and T10 can't delete the master clause without first
fixing the match lowering.

## 4. Decision (audit 2026-05-17): P1.b — split into T10a + T10b

**T10a** lands the elabMatch lowering update (~50-80 LOC,
concentrated in `buildMatchBinds`). One feature per tier: the
lowering shape changes, the .clif output grows, the synthesized
accessors carry field types into match-arm binders.

**T10b** lands the bulk migration: variant-typed parameter
declarations, field-type updates, the `(data CallConv ...)` parallel
declaration, the master `tEq` Long-as-universal clause deletion,
and per-site escape-hatch tightening.

The split matches the §4.1 default policy. T10a is structurally one
feature (change how elabMatch lowers binders). T10b is structurally
a different kind of work (bulk rewriting hundreds of declaration
sites). Combining them gives a 900-1100 LOC tier whose diff includes
both a lowering change and a bulk rewrite and the master tEq
deletion. Splitting gives two clean tiers.

**Important property of T10a (audit-confirmed):** T10a does NOT
change typeCheck. Under T9's existing typeCheck, `tcCall` looks up
the callee's signature; the synthesized accessor's signature is
`((v Term)) Term` (etc.); the binder's type derived through tcCall
is the field's declared variant type. The checker naturally
produces better types post-T10a with no checker code change.

The cumulative effect on T10b is that most of the bulk migration
becomes mechanical because the checker is already validating the
new types correctly post-T10a. The bulk migration's substantive
work concentrates in: the four field-type migrations
(TLet/TIf/TSwitch/TGetField), the CallConv parallel, and the
eventual master `tEq` strict-comparison deletion.

**This proposal scopes T10a only.** T10b's scope will be staged in
its own PROPOSAL.md after T10a freezes — T10a's freeze may surface
adjustments to the bulk-migration scope (some sites may have
become trivially type-correct via post-T10a checker improvements;
other sites may surface unanticipated interactions). Sections 5-9
below describe both tiers' shape for context, but only T10a's
content drives the immediate next implementation cycle.

## 5. Per-site migration tables (under P1)

### 5.1 Parameter migrations

Mechanical list. Site → current → new.

**Term-typed (P1.b):**
- `tcExpr ((t i64) ...)` → `(t Term)`
- `collectRefs ((t i64) (fns i64) (data i64))` → `(t Term)` (others stay; fns/data are heterogeneous lists)
- 8 `emitValue*` defns: `(t i64)` → `(t Term)`
- 8 `emitTail*` defns: same
- TGetField/TLet/TCall etc. field reads inside these defns: untouched (already use synthesized accessors per T6)

**Surface-typed (P1.b):**
- 25 elab* defns: `(s i64)` → `(s Surface)`
- `parseType ((s i64) (vt i64))` → `(s Surface)`
- `expectIdent ((s i64))` → `(s Surface)`
- `isFormNamed ((s i64) (cstr i64))` → `(s Surface)`
- `formItem ((s i64) (i i64))` → `(s Surface)`
- `sidentEqCstr ((s i64) (cstr i64))` → `(s Surface)`
- `isUnderscore ((s i64))` → `(s Surface)`

**Token-typed (P1.b):**
- `tokAt ((toks i64) (i i64)) i64` → `tokAt ((toks i64) (i i64)) Token`
- Local `(let t (tokAt toks i) ...)` automatically infers Token

**CallConv-typed (P1.a or T10 directly):**
- New declaration: `(data CallConv (CcTail) (CcSysv))`
- Delete hand-rolled `ccTail`/`ccSysv` defns
- 19 sites: `(curConv i64)` / `(conv i64)` / `(cv i64)` → `CallConv`
- callOrTailcall, elabExpr, all elab* with curConv, cwConvName

**Type-typed (mixed):**
- `tcExpr ((retTy i64) ...)` → `(retTy Type)` (already morally typed inside typeCheck)
- `tcCall (... (retTy i64) ...)` → `(retTy Type)`
- All tc* helpers: `(retTy i64)` → `(retTy Type)`
- `tcBuiltinUnary/Binary ((paramTy i64) (resultTy i64))` → both `Type`

**Other variant-typed (small):**
- `typeCheck ((prog i64) ...)` → `(prog Program)`
- `emitCtx ((sig i64) ...)` → `(sig FnSig)`
- `callOrTailcall ((sig i64) ...)` → `(sig FnSig)`
- `emitReturnCoerced ((sig i64) ...)` → `(sig FnSig)`
- `emitCallValue` and friends use `csig` — local let, infers from fnEntrySig

### 5.2 Field migrations (under P1)

```
(data Term
  (TLitInt   (value i64))                                  ; unchanged
  (TVar      (np i64) (nl i64))                            ; unchanged
  (TLet      (np i64) (nl i64) (val Term) (body Term))     ; val/body migrated
  (TIf       (cond Term) (th Term) (el Term))              ; all migrated
  (TCall     (np i64) (nl i64) (args i64) (n i64))         ; args is array, stays
  (TTailCall (np i64) (nl i64) (args i64) (n i64))         ; same
  (TSwitch   (scr Term) (cases i64) (n i64) (def Term))    ; scr/def migrated
  (TTuple    (els i64) (n i64))                            ; els is array, stays
  (TGetField (tup Term) (idx i64))                         ; tup migrated
  (TAddrOf   (np i64) (nl i64))                            ; slices, unchanged
  (TBuiltin  (np i64) (nl i64) (args i64) (n i64)))        ; same as TCall
```

```
(data FnSig
  (FnSig (params i64) (ret Type) (conv CallConv)))
```

```
(data FnEntry
  (FnEntry (np i64) (nl i64) (sig FnSig) (isExtern i64)))
```

```
(data DefnEntry
  (DefnEntry (np i64) (nl i64) (line i64) (col i64) (body Term)))
```

```
(data Type
  (Prim     (kind CoreType))
  (DataType (np i64) (nl i64))
  (FnType   (params i64) (nParams i64) (ret Type)))     ; ret migrated
```

`Surface`, `Token`, `DataEntry`, `Program` field declarations
stay unchanged — their fields are slices/integers/arrays, not
variant-typed values.

### 5.3 Tier split and within-tier sequencing

The migration is two atomic tiers (T10a, T10b), each with its own
internal sub-phases.

**T10a — elabMatch lowering update (one tier, one freeze-gate).**

`buildMatchBinds` switches from emitting `(tGetField __sN N)` to
`(tCall <synthAccessorName V N> __sN)` for each non-`_` binder N
of variant V. T9's typeCheck is unchanged. Per the audit
observation in §4, the binder's type derived through tcCall is the
field's declared variant type — the checker naturally produces
better types post-T10a with no checker code change.

T10a's freeze-gate runs the standard six checks. The .clif output
grows ~5-15%. Smoke tests still pass; the emitter's TCall lowering
already handles synthesized-accessor calls (T6 introduced them).

**T10b — bulk migration (one tier, multi-step internal
sequencing).**

The internal sub-phases of T10b run in dependency order so each
step is on stable ground:

- **Phase B.1 (preconditions, anytime-safe)**: declare
  `(data CallConv (CcTail) (CcSysv))`; migrate `(ret Type)` on
  FnSig; migrate `(kind CoreType)` on Prim. None of these depend
  on the master `tEq` clause; they can land in any order before
  the rest.
- **Phase B.2 (parameter migrations)**: bulk-migrate
  Term/Surface/Token/etc.-typed parameter declarations per §5.1.
  Each migrated site narrows the escape hatch's coverage.
- **Phase B.3 (field migrations)**: bulk-migrate `(data ...)` field
  types per §5.2.
- **Phase B.4 (master clause deletion + per-site tightening)**:
  delete the `(if (ior (tIsLong a) (tIsLong b)) 1 ...)` opening
  clause from `tEq`. Now strict comparison. The TGetField result
  rule becomes variant-field-typed (looking up the slot in the
  scrutinee's DataType). The store-builtin val slot stops
  accepting Long-into-Byte.
- **Phase B.5 (cleanup)**: delete residual `; T9 escape hatch:`
  comments at sites that are now correctly typed (cwTy, cwFnRet,
  cwDirRet, primKind unwraps).

Phases B.1-B.5 land within T10b's single freeze-gate. The TTuple
result → Long rule stays — raw tuples remain unityped at T10
(per PROPOSAL T9 §6 path (a)); structural tuple types are a later
arc.

**Adversarial validation at Phase B.4.** The master `tEq` clause
deletion is the single change that takes the checker from
"permissive infrastructure" to "actually biting." Worth a positive
validation rather than just "freeze-gate passed": construct a known
type mismatch (e.g. pass a Surface value to a Term-typed parameter,
or pass an i64 literal to a CallConv-typed slot) and confirm the
checker rejects with the expected diagnostic. T10b's PROPOSAL.md
will spell out the adversarial test cases it expects to reject.

## 6. Diff budget

**Under P1.b (the split):**

T10a (elabMatch lowering):
- Update `buildMatchBinds` to emit `tCall <synthAccessorName>` instead
  of `tGetField`: ~30-50 LOC of net change in elabMatch.
- Update field-accessor synthesizer to declare proper variant-typed
  signatures (already does at the surface level; verify the synthesized
  Surface forms): ~10 LOC.
- New error string if any: probably none.
- Smoke tests still pass; .clif size grows ~5-15%.
- **T10a estimate: 50-80 LOC, + ~15-25% .clif growth**

T10b (bulk migration):
- Param-site migrations (~75 defns): ~75 lines of mechanical
  declaration changes.
- Field-type migrations (~10 lines in 4 declarations).
- `(data CallConv ...)` declaration + 19 caller renames: ~25 LOC.
- escape-hatch deletions (4-5 sites, each 1-3 lines): ~10 LOC
  net (mostly removing the hatch clauses + their comments).
- TGetField rule rewrite to do field-type lookup: ~15-25 LOC.
- store-builtin val-slot rule tightening: trivial (delete the
  hatch path).
- T9b error strings if any: probably none.
- Net source diff: ~150-250 LOC additions, ~50-100 LOC removals
  (residual escape-hatch comments + the master tEq clause +
  hand-rolled CallConv defns).
- **T10b estimate: 200-350 LOC**

Combined T10a + T10b: ~250-450 LOC. Under the 500 LOC soft cap as
two tiers; the split is for tier-discipline reasons (one feature
per tier), not size.

**Under P3 (defer)**:

- `(data CallConv ...)` + 19 sites: ~25 LOC
- `(ret Type)` on FnSig + 4 caller sites: ~10 LOC
- `(kind CoreType)` on Prim: ~3 LOC
- Comment cleanup at residual escape-hatch sites: ~5 LOC
- **P3 T10 estimate: 50-80 LOC**

## 7. Verification

`tools/freeze-gate.sh 10` (and `10a` if P1.b is taken) runs the
standard six checks. Adversarial smoke tests after T10b complete
should reject:
- Passing a Surface value to a Term-typed parameter
- Passing a non-CallConv tag to a CallConv-typed slot
- Storing an i64 value to storeI8 (under tightened rule)

The factorial / hello golden tests continue to pass.

## 8. Out of scope

- Closure types, polymorphism, generic data structures: future arcs.
- Refinement of narrow-type policy beyond T9 (currently:
  i32/i8 widened-to-i64 inside bodies, declared narrow only at
  call sites).
- `(data LexState ...)` declaration. The 27 lexer-state `(s i64)`
  sites stay heterogeneous-tuple-typed at T10.
- `(data EmitCtx ...)` declaration. The emit-context 4-tuple stays
  hand-rolled.
- `(data Buf ...)` / `(data List ...)` declarations. These are
  generic containers; they need polymorphism to be usefully
  declared. Future arc.
- Per-Term-position diagnostics. Still per-defn at T10.
- Subtyping. The escape hatch's narrow-int-allowed-at-call-site
  carve-out from PROPOSAL T9 §7 stays.
- Exhaustiveness checking. Still T7's mandatory `_` arm.

## 9. Carry-forwards

Polish backlog at start of T10 is empty per T9's freeze. New
limitations surfaced during T10 work get journaled for the
post-T10 polish slot.

If P1.b lands fully, the only carry-forward is the genuinely-out-
of-scope items in §8.

If P3 lands instead, the carry-forwards are large: 17 Term-typed
sites + 32 Surface-typed sites + the field migrations + the
master tEq clause. Those become the work of a later tier (T12
or whenever the lowering change lands).

## 10. Audit resolutions (2026-05-17)

All five decision points resolved by audit:

1. **P1 vs P3 (and within P1, P1.a vs P1.b).** P1.b approved —
   split into T10a (elabMatch lowering update) + T10b (bulk
   migration). One feature per tier; each tier earns its own
   freeze-gate.
2. **Update to elabMatch lowering fit for T10's checker
   conditions.** Approved. T7's audit decision fit T7's conditions
   (no checker, parameters not variant-typed, raw `tGetField` was
   the right shape because the synthesized-accessor "lower back to
   the same shape" rationale was correct then). T10 is a different
   question against a different state — typeCheck is active, the
   migration retypes parameters, the synthesized-accessor call is
   the right shape because the accessor's declared variant-field
   type now flows through TCall's signature lookup. Both decisions
   are correct for their tier's conditions per
   [[feedback-decisions-against-current-state]].
3. **TTuple stays unityped.** Approved. Path (a) from T9 PROPOSAL
   §6 continues at T10. Structural-tuple types are a later-arc
   feature.
4. **The .clif size growth (~5-15%).** Approved. Don't optimize
   it. Don't add a TODO to "tighten this later." The growth
   reflects real per-binder type information now flowing through
   the IR — exactly the kind of growth the type-system arc
   justifies. Per [[feedback-loc-as-soft-bound]] size is signal
   not gate; the user's framing is direct: don't care about size
   as long as it's correct.
5. **CallConv migration in T10b.** Approved. The 19 sites are
   bounded; the work is mechanical (`(data CallConv (CcTail)
   (CcSysv))` declaration + rewriting hand-rolled tag-defn
   callers). Lands in Phase B.1 of T10b alongside the FnSig.ret
   and Prim.kind preconditions.

Audit fold-ins:

- **(A) Phase numbering clarity in §5.3.** Relabeled (above):
  T10a is one atomic tier; T10b is one atomic tier with internal
  sub-phases B.1-B.5.
- **(B) T10a doesn't change typeCheck.** Confirmed in §4. The
  lowering change alone produces correct binder types via tcCall's
  existing signature lookup — the checker is unchanged.
- **(C) Stage T10b's PROPOSAL.md fresh after T10a freezes.**
  Don't pre-commit T10b's exact scope at T10a freeze time. T10a's
  freeze may surface adjustments. Sections 5-9 above describe
  T10b's shape for context; the binding scope-of-record for T10b
  is a separate PROPOSAL.md after T10a.
- **(D) Adversarial test for the master tEq deletion.** When
  T10b's Phase B.4 deletes the Long-as-universal clause, run a
  positive validation that the checker rejects a constructed
  type mismatch with the expected diagnostic. Spelled out in
  §5.3.

## 11. Note on operating principles

The audit-implementer protocol depends on surfacing real resistance
rather than silently weakening checks. The match-lowering finding
(§2.3) is exactly that: the brief assumed the bulk migration was
straightforwardly mechanical, but the substrate audit shows it
isn't. T7's lowering decision interacts with T9's checker in a way
the T9 audit didn't fully resolve. Surfacing this here is the right
move per the post-Phase-C-of-T9 discipline reminder.

The decision (P1.b) costs an update to the elabMatch lowering and
~15% .clif growth. Both costs are real. Both are bounded. Both
deliver the option-preserving outcome the type-system arc actually
requires. T7's audit was correct for T7's conditions; T10a is
correct for T10's conditions. The chain working as designed.

This proposal is dense because §2.3 surfaced the load-bearing
finding. The audit's resolution shapes T10 as a 2-tier split that
delivers the migration cleanly: T10a handles the lowering, T10b
handles the bulk dogfood. Each one feature per tier.
