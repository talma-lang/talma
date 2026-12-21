# T6 proposal: bulk `(data ...)` dogfood across the seven hand-rolled types

T6 introduces nothing new. It exercises T5c's `(data ...)` form on the seven
hand-rolled types still in the compiler after T5c's Token dogfood: Surface,
Term, FnSig, FnEntry, DataEntry, DefnEntry, Unit. Same shape as T2 (Switch
dogfood) and T4 (destructuring-let bulk): the tier *is* the dogfooding.

T5c's binary already accepts `(data ...)` declarations, so T6 has no bridge.
The build path is `T5c.A -> t6.clif -> t6 binary -> frozen.clif` directly.

This is the design-audit pass; nothing is implemented until it lands. The
load-bearing work for the auditor is in §3 (per-type alias decisions) and §6
(carrying-out scope).

## 1. Per-type breakdown

All seven types declared as `(data ...)`. Field-type vocabulary is unchanged
from the existing hand-rolled forms (`i64` everywhere; one `i32` does not
appear in this group).

### Surface (5 variants)

```
(data Surface
  (SInt      (line i64) (col i64) (value i64))
  (SIdent    (line i64) (col i64) (ptr i64) (len i64))
  (SString   (line i64) (col i64) (ptr i64) (len i64))
  (SByteList (line i64) (col i64) (ptr i64) (len i64))
  (SList     (line i64) (col i64) (items i64) (count i64)))
```

Synthesized: 5 tag accessors (`tagSInt` ... `tagSList`), 5 constructors
(`sInt` ... `sList`), 17 per-field accessors (3 + 4 + 4 + 4 + 4 - reusing
nothing across variants by design).

### Term (11 variants)

```
(data Term
  (TLitInt   (value i64))
  (TVar      (np i64) (nl i64))
  (TLet      (np i64) (nl i64) (val i64) (body i64))
  (TIf       (cond i64) (th i64) (el i64))
  (TCall     (np i64) (nl i64) (args i64) (n i64))
  (TTailCall (np i64) (nl i64) (args i64) (n i64))
  (TSwitch   (scr i64) (cases i64) (n i64) (def i64))
  (TTuple    (els i64) (n i64))
  (TGetField (tup i64) (idx i64))
  (TAddrOf   (np i64) (nl i64))
  (TBuiltin  (np i64) (nl i64) (args i64) (n i64)))
```

Synthesized: 11 tag accessors (replacing the existing hand-rolled ones byte-
identically since tag values match), 11 constructors (current
`tLitInt`/`tVar`/...; names already match the synthesizer's convention), 33
per-field accessors. The existing hand-rolled `tLitInt` ... `tBuiltin`
constructors are deleted in favour of the synthesized forms.

### FnSig (1 variant, product type)

```
(data FnSig
  (FnSig (params i64) (ret i64) (conv i64)))
```

Synthesized: 1 unused tag accessor `tagFnSig` (tax of one defn for a
product type; not load-bearing). 1 constructor `fnSig` - rename from the
current lowercase `fnsig`. 3 per-field accessors `fnSigParams` /
`fnSigRet` / `fnSigConv` - renames from `sigParams` / `sigRet` / `sigConv`.

### FnEntry (1 variant, product type)

```
(data FnEntry
  (FnEntry (np i64) (nl i64) (sig i64) (isExtern i64)))
```

Synthesized: tag `tagFnEntry`, constructor `fnEntry` (current name already
matches), accessors `fnEntryNp` / `fnEntryNl` / `fnEntrySig` /
`fnEntryIsExtern` - renames from `feNp` / `feNl` / `feSig` / `feExtn`.

### DataEntry (1 variant, product type)

```
(data DataEntry
  (DataEntry (np i64) (nl i64) (bp i64) (bl i64) (isExtern i64)))
```

Synthesized: tag `tagDataEntry`, constructor `dataEntry` (current name
matches), accessors `dataEntryNp` / `dataEntryNl` / `dataEntryBp` /
`dataEntryBl` / `dataEntryIsExtern` - renames from
`deNp` / `deNl` / `deBp` / `deBl` / `deExtn`.

**Collision:** `dataEntryIsExtern` is the synthesized accessor name AND the
name of an existing hand-written helper at line 2255 of T5c's source that
takes `(tbl np nl)` and does a table lookup before reading the `isExtern`
flag. The synthesized accessor reads slot 4 of an entry; the helper looks
the entry up first and returns 0 if the name is unknown.

Resolution: rename the helper to `isDataExtern`. Predicate-shaped (returns
0/1), and the lookup-by-name nature is clear from the call site - the only
caller is `emitDataDecls`, which has a name, not an entry. Affects 1 call
site. The alternative `dataExternByName` was rejected because it reads
more like a property than a query; `dataEntryIsExternByName` was rejected
on aesthetic grounds. The chosen name keeps the predicate convention used
elsewhere in the file (`isBuiltin`, `isDigit`, `isFormNamed`).

### DefnEntry (1 variant, product type)

```
(data DefnEntry
  (DefnEntry (np i64) (nl i64) (body i64)))
```

Synthesized: tag `tagDefnEntry`, constructor `defnEntry` (matches),
accessors `defnEntryNp` / `defnEntryNl` / `defnEntryBody` - renames from
`dnNp` / `dnNl` / `dnBody`.

### Unit (1 variant, product type)

```
(data Unit
  (Unit (fns i64) (data i64) (defns i64)))
```

Synthesized: tag `tagUnit`, constructor `unit` (matches), accessors
`unitFns` / `unitData` / `unitDefns` - renames from `uFns` / `uData` / `uDefns`.

## 2. Out-of-group types preserved as hand-rolled

These are NOT in T6's scope and stay hand-written:

- `Param` (3 fields): used internally by FnSig; small, single-variant. Could
  be done but adds churn for no information win. Defer.
- `caseCell` (2 fields): switch-case cell; used inside Term's TSwitch. Defer
  for the same reason.
- `pp` / `nameref` / `emitCtx` / `cwriter` and other emit-internal tuples:
  not part of the "language data model" the brief enumerates as the seven
  hand-rolled types. Out of scope.

If a later tier wants to convert these, that's its decision to surface, not
T6's pre-emptive sweep.

## 3. Per-type aliased-accessor decisions

The synthesizer always generates per-variant per-field accessors. The
question is whether to *additionally* keep hand-written aliases. Per the
brief's option-preservation framing: would the alias preclude or make
harder anything later, particularly T9+ type checking?

**The rule applied:** keep the alias when the slot's *meaning* is variant-
independent (every variant uses that slot for the same conceptual thing).
Drop it when the slot is shared only by accident of layout - i.e. when
several variants happen to put a field at the same index but the field
means different things.

| Type | Universal aliases kept | Variant-specific aliases kept | Rationale |
|---|---|---|---|
| Surface | `sTag`, `sLine`, `sCol` | none | Slot 0/1/2 are genuinely shared properties of every Surface (tag, source position). A future type checker types these as `Surface -> i64` cleanly; no variant identity is hidden because every variant has these fields by design. The variant-specific aliases that exist now (`sStrPtr`, `sBytePtr`, `sIdentPtr`) hide variant identity at slot 3 - they pretend "SString or SIdent or SByteList" share a `ptr` field semantically when in fact they share only a slot index. DROP those in favour of synthesized `sStringPtr` / `sByteListPtr` / `sIdentPtr`. |
| Term | `termTag` | none | Slot 0 (the tag) is universal. Slots 1+ are accident-of-layout: slot 1 is `np` for TVar/TCall/TTailCall/TAddrOf/TBuiltin but `cond` for TIf, `value` for TLitInt, `np` for TLet, `els` for TTuple, `tup` for TGetField, `scr` for TSwitch. A universal `termSlot1` alias would lie about what slot 1 means. The existing code already uses `(getField t N)` directly at switch arms where the variant is known; synthesized per-variant accessors replace those reads. |
| FnSig | none | none | Single variant; alias would just be a second name for the same accessor. Adopt synthesized names directly. |
| FnEntry | none | none | Same. |
| DataEntry | none | none | Same. |
| DefnEntry | none | none | Same. |
| Unit | none | none | Same. |

**Surface call-site audit, per current accessor:**

- `sTag` (22 sites): all are `(switch (sTag s) ...)` or `(icmpEq (sTag s) (tag<X>))` patterns. The reader cares only that `s` is some Surface; KEEP.
- `sLine` (55 sites), `sCol` (55 sites): all are `(lexDie (sLine s) (sCol s) ...)` calls in error reporting, where the caller has a Surface and wants its position regardless of variant. KEEP.
- `sIntValue` (3 sites): all inside `(switch (sTag s) ...)` arms where tag = SInt. Synthesized name is identical. Hand-rolled defn deleted; call sites unchanged.
- `sIdentPtr` (19 sites), `sIdentLen` (19 sites): all inside arms where tag = SIdent (parseCoretype, sidentEqCstr, parser identifier resolution). Synthesized name is identical. Hand-rolled defn deleted; call sites unchanged.
- `sStrPtr` (3 sites), `sStrLen` (3 sites): two sites in `collectExtern` (lines 1390-1391) read the c-name parameter, which `collectExtern` has just verified is an `SString` via `(icmpEq (sTag nameE) (tagSString))` at line 1388; one pair in `collectExternData` (lines 1406-1407), guarded the same way at line 1404; one pair in `collectDataWithPayload` (lines 1426-1427), guarded by the explicit `(if (icmpEq (sTag payload) (tagSString))` check at line 1425. All variant-confirmed before slot-3 read. **Rename to `sStringPtr` / `sStringLen`.** Hand-rolled aliases hid variant identity (the name said "Str" without committing); synthesized names spell out the variant. Verified 2026-05-16.
- `sBytePtr` (1 site), `sByteLen` (1 site): in `collectDataWithPayload` (lines 1430-1430), guarded by `(if (icmpEq (sTag payload) (tagSByteList))` at line 1428. Variant-confirmed. **Rename to `sByteListPtr` / `sByteListLen`.**
- `sListItems` (15 sites), `sListCount` (29 sites): inside SList arms (parser list traversal). Synthesized name is identical. Hand-rolled defn deleted; call sites unchanged.

**Term call-site audit, per current accessor:**

- `termTag` (3 sites, all in `(switch (termTag t) ...)`): KEEP as universal slot-0 reader.
- The 11 hand-rolled constructors (`tLitInt` ... `tBuiltin`): names match synthesized forms exactly. Hand-rolled defns deleted; call sites unchanged.
- Direct `(getField t N)` reads on Term values: precise count is **66** (verified 2026-05-16 by `grep -oE "\(getField t [0-9]+\)"` returning 96 total, of which 30 sit in Token-context functions `parseExprGo` / `parseListGo` / `parseByteListGo` / `parseUnitGo` between lines 770-840, and 66 sit in Term-context: 1 in the `termTag` defn at line 1217, 20 in the `collectRefs` family at lines 2147-2188, 45 in the `emitValue`/`emitTail`/`emitFn` family at lines 2358-2768). Each Term-context read sits inside a `(switch (termTag t) ...)` arm or is gated by an if-on-tag, so the variant is statically known; rewrites are mechanical: `(getField t 1)` inside a TLet arm becomes `(tLetNp t)`, and so on. This is the bulk of the renaming work for Term. The earlier draft cited 74; that figure was approximate. Updating to 66 reduces the §6 LOC estimate's Term-rewrite term from ~150 to ~130 LOC of diff churn but does not change the no-split decision.

## 4. T-prefix collision (deferred)

`tagTLParen` (Token) and `tagTLitInt` (Term) both begin with `tagT`. Both
are unambiguous because the synthesized identifiers carry the full variant
name verbatim - no actual collision exists at the language level. The
overlap is a documentation concern (a reader has to remember which `T*` is
Token and which is Term) and is **not addressed in T6**.

If a third T-prefixed `(data ...)` type ever joins the chain, a future tier
can rename one set. For T6 we don't preempt that decision. Record on the
out-of-scope list so the choice is on file.

## 5. Call-site impact estimate

Counted against `talma_tier5c/src/compiler.talma` post-polish:

| Type | Constructor sites | Accessor sites | Notes |
|---|---|---|---|
| Surface | sint 3, sident 3, sstring 1, sbytelist 1, slist 3 = 11 | sTag/sLine/sCol kept; sIntValue 3, sIdentPtr/Len 38, sStrPtr/Len 6, sBytePtr/Len 2, sListItems/Count 44 = 93 | sStrPtr->sStringPtr is the only true rename block; `sStrPtr`+`sStrLen`+`sBytePtr`+`sByteLen` = 8 call sites. The other 85 accessor sites just lose their hand-rolled defn but keep their identifier. |
| Term | 14 (one per ctor; tLet 3, tGetField 2, tVar 2, others 1) | termTag kept; 66 direct getField reads need per-variant rewrite (verified 2026-05-16) | The dominant rename surface in T6. Each `(getField t N)` inside a switch arm becomes a synthesized accessor call. |
| FnSig | fnsig 2 -> fnSig 2 | sigParams 8 -> fnSigParams 8; sigRet 7 -> fnSigRet 7; sigConv 3 -> fnSigConv 3 = 18 + 2 |
| FnEntry | fnEntry 2 (no rename) | feNp 2 + feNl 2 + feSig 10 + feExtn 2 = 16 (all renamed) |
| DataEntry | dataEntry 3 (no rename) | deNp 3 + deNl 3 + deBp 1 + deBl 1 + deExtn 2 = 10 (all renamed); plus the `dataEntryIsExtern` helper rename to `dataExternByName` (1 additional def + 1 call site) |
| DefnEntry | defnEntry 1 (no rename) | dnNp 1 + dnNl 1 + dnBody 1 = 3 (all renamed) |
| Unit | unit 7 (no rename) | uFns 8 + uData 3 + uDefns 1 = 12 (all renamed) |

**Total call sites touched:** roughly 240-270 identifier renames, dominated
by Term's 66 direct getField reads and Surface's 85 accessor calls (most of
which keep their identifier - the defn just goes away). True rename volume
where the identifier text changes: ~140 sites.

## 6. Soft size signal and split decision

The brief flags >800 LOC of net diff as grounds to split into T6a/T6b.
Estimate:

- 7 `(data ...)` declarations: ~70-80 LOC added.
- 52 hand-rolled defns deleted (5 + 11 + 4 + 5 + 6 + 4 + 4 + a few inline
  helpers): ~80-110 LOC removed at the type-declaration sites.
- ~140 call-site identifier renames: ~280 LOC of diff churn (each rename
  is one removed-and-added line in the diff).
- 66 direct-getField rewrites: ~130 LOC of diff churn.
- Comment-block updates in section headers: ~20-40 LOC.

**Estimated net diff: 400-600 LOC**, dominated by call-site churn rather
than added structure. Net source LOC at the type-declaration sites is
roughly -10 to -30 (the seven declarations are slightly more compact than
the hand-rolled equivalents, in the same proportion as Token at T5c).

**Decision: do not split.** A single T6 carries the seven types together.
Split would be artificial - the work is mechanical and uniform across
types, and bisecting between, say, Surface+Term and the unit/table types
yields two tiers each of which still has substantial call-site rename
volume. If implementation surprises us with diff growth past 800 LOC, the
split point would be: T6a = Surface + Term (the AST types touched by
parser/elab/emit), T6b = FnSig + FnEntry + DataEntry + DefnEntry + Unit
(the unit/table types). But planning for the split now is YAGNI; we'll
adjust if the signal demands it.

## 7. Synthesizer is unchanged from T5c

Confirmation: no synthesizer code changes are needed in T6. T5c's
`expandDataDecls` pre-pass and the `synth*` family already handle
multi-variant sums, single-variant products, and arbitrary field counts.
The only T5c-introduced limitation is the case-toggle rule
(`bufPushFirstLower` / `bufPushFirstUpper`) which assumes a single ASCII
letter prefix - all seven type and variant names in this proposal satisfy
that.

If implementation reveals a corner case the synthesizer doesn't handle
correctly (e.g., wrong tag emission for a product type, or a case-toggle
bug on names with leading underscores - none of which appear in T6's
inputs but might in a future tier), that is a real bug surfaced by the
dogfood, **not** a limitation - T5c's synthesizer promises to handle
arbitrary `(data ...)` declarations within the documented surface. A bug
fix to the synthesizer would be in scope for T6 because it is needed for
T6 to freeze.

Distinguishing the two cases is the bug-vs-limitation discipline: T5c's
PROPOSAL §1 documents the field-type vocabulary as `i8 | i32 | i64 | ptr |
noreturn`, so anything inside that contract is a defect if broken. Out-of-
contract behaviour (e.g., type parameters, per-variant return types) is a
future-tier concern.

## 8. Bootstrap layout

No bridge directory. T5c's binary already parses `(data ...)`, so T6
builds directly:

```
talma_tier6/
├── PROPOSAL.md           # this file
├── README.md
├── frozen.clif           # T6's self-emitted output, post-freeze
├── src/compiler.talma    # T5c-post-polish source + 7 (data ...) decls
│                         # + call-site rewrites
└── test/golden/
    ├── factorial.talma   # camelCase, unchanged from T5c
    └── hello.talma       # camelCase, unchanged from T5c
```

Build path:

```
T5c.A < talma_tier6/src/compiler.talma > /tmp/t6.clif
ASM /tmp/t6.clif /tmp/t6.o
cc -o /tmp/t6 /tmp/t6.o
/tmp/t6 < talma_tier6/src/compiler.talma > talma_tier6/frozen.clif
# Self-hosting check (also what tools/freeze-gate.sh 6 does):
ASM frozen.clif /tmp/t6A.o; cc -o /tmp/t6A /tmp/t6A.o
/tmp/t6A < talma_tier6/src/compiler.talma > /tmp/t6A.self.clif
cmp talma_tier6/frozen.clif /tmp/t6A.self.clif
```

This is the first tier whose bootstrap path contains no bridge - `(data
...)` was the introducer's job (T5c), T6 just uses it.

## 9. Verification

`tools/freeze-gate.sh 6` runs the standard six checks:

1. Build T6.A from `frozen.clif`.
2. T6.A self-emit on `src/compiler.talma` equals `frozen.clif`.
3. Build T6.B from T6.A's self-emit.
4. T6.B self-emit equals T6.A's (stronger fixed-point).
5. Factorial compiles, runs, exits 120.
6. Hello compiles, runs, prints "hello, world", exits 0.

Expected `frozen.clif` size: substantially larger than T5c's 257374 bytes.
Each of the seven types fully synthesized produces a noticeable amount of
boilerplate `.clif` text. Term alone has 11 tag accessors + 11
constructors + 33 per-field accessors = 55 synthesized defns. The total
across all seven types is roughly 100-130 synthesized defns net of
hand-rolled deletions. Rough estimate: +30-50kb growth, landing in the
285-310kb range. **The growth is incidental, not a goal**; the README
will frame it that way (mirroring T5b's incidental-shrink note).

## 10. Out of scope

- T-prefix collision between Token and Term (per §4).
- Match expressions over `(data ...)` types (T7 territory).
- Type-checking that constructor-argument types match field declarations (T9+).
- Per-variant exhaustiveness analysis (T9+).
- Per-variant return-type annotations.
- Type parameters on `(data ...)` declarations.
- Conversion of out-of-group internal tuple shapes (Param, caseCell, pp,
  nameref, emitCtx, cwriter and other emit-internal aggregates) - per §2.
- A general `(getTagOf v)` accessor - the universal `sTag` / `termTag`
  remain hand-written for those types where they're load-bearing; other
  types just use synthesized tag-position reads where needed.
- A `<Name>VariantCount` defn - not needed at any current site.

## 11. Carry-forwards

The polish commit 679f9b3 closed out the T5a/T5b/T5c carry-forward
backlog. T6 starts with no inherited deferred items. New limitations
surfaced during T6 (if any) get journaled as they come up; the post-T6
polish slot is open for them.
