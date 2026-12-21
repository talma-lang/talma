# T5c proposal: `(data ...)` as tagged-tuple type declaration

T5c is the arc-completing tier. T5a renamed `(data ...)` byte-data to `(bytes ...)` to free the keyword; T5b camelCased everything. T5c reintroduces `data` as a top-level form for declaring tagged sum types.

This proposal is the design audit; nothing is implemented until it's accepted. Per the introducer-tier rule (DESIGN.md §2 invariant 1), T5c introduces the form and dogfoods one type. T6 (already named in the post-T5c plan) is the bulk dogfood that converts the rest.

## 1. Surface form

```
(data <Name> <variant>...)
<variant> ::= ( <VName> <field>... )
<field>   ::= ( <ident> <type> )
<type>    ::= i8 | i32 | i64 | ptr | noreturn
```

Constraints:

- `<Name>` and each `<VName>` must satisfy: first character is `[A-Z]`, remaining characters are `[a-zA-Z0-9_]`. No hyphens (already excluded by T5b's camelCase regime). The rule is "first letter uppercase," not "no double-uppercase runs": `TLParen`, `TLitInt`, `TString` (all from T5b's override list) are valid. Enforced at elab, not at the lexer; the lexer stays case-permissive.
- A nullary variant is just `(<VName>)` — empty field list.
- Field types are exactly the existing CoreType set used by `defn` parameters: `i8`, `i32`, `i64`, `ptr`, `noreturn`. T5c reuses `parseCoretype` and accepts whatever it accepts. **Pre-existing parameter-validation gap:** `parseCoretype` accepts `noreturn` because it's also the return-type parser, where `noreturn` is legal. Nothing currently validates that a *parameter* type isn't `noreturn`. Verified empirically (2026-05-16): T5b accepts `(defn foo ((x noreturn)) i64 0)` at parse and elab, emits `function %foo(noreturn) -> i64 tail`, and the Rust assembler rejects the resulting .clif at `cranelift_reader::parse_functions` with "expected parameter type". The diagnosis is correct (the program is invalid) but the error surfaces at the assembler stage, not in Talma. T5c inherits the gap on the `(data ...)` field path: `(data Foo (Foo (x noreturn)))` will fail the same way at the same stage. Fixing the gap requires adding a parameter-type validation step to `parseOneParam` (the existing reuse of `parseCoretype` is intentional, not buggy — the missing piece is a check). Out of scope for T5c; goes in the polish commit alongside the other carry-forwards.
- A product-type declaration uses one variant whose name matches the type name: `(data Point (Point (x i64) (y i64)))`. Mechanical, no parser special-casing.
- Variant tags are assigned 0..N-1 in declaration order, matching the existing hand-rolled convention (Token's `tagTLParen () i64 0` through `tagTEof () i64 7`).
- Empty variant list `(data Foo)` is a parse error: a sum type with no variants is meaningless and is more likely to indicate a typo.

Type parameters (`(data Option[A] = ...)`) and per-variant return-type annotations (`(data Token (TInt ...) -> Token)`) are **not** in T5c per the user's framing. Variant declarations are just `(VName fields...)`.

## 2. Desugaring

Pure Surface-level rewrite. A `(data Name (V1 (f11 t11) (f12 t12)) (V2) ...)` form expands to a sequence of equivalent `defn` Surface nodes which feed through the existing `collect-header` / `elab-form` pipeline unchanged.

For each declaration:

```
(data <Name>
  (<V0> (<f01> <t01>) (<f02> <t02>) ...)
  (<V1>)
  (<V2> (<f21> <t21>) ...))
```

T5c synthesizes:

### 2a. Tag accessors (one per variant)

```
(defn tag<Vi> () i64 <i>)
```

Naming: `tag<Vi>` where `<Vi>` is the variant name verbatim. PascalCase variant `TLParen` → identifier `tagTLParen`, matching T5b's override list.

### 2b. Constructors (one per variant)

For variant `<Vi>` with fields `(f1 t1) (f2 t2) ...`:

```
(defn <vi> ((f1 t1) (f2 t2) ...) i64
  (tuple (tag<Vi>) f1 f2 ...))
```

Naming: lowercase the first letter of `<Vi>`. `TLParen` → `tLParen`. `SInt` → `sInt`. `Point` → `point`.

For nullary variants:

```
(defn <vi> () i64 (tuple (tag<Vi>)))
```

The constructor's arity matches the variant's field count.

### 2c. Per-field accessors (one per field)

For each field `(<fname> <ftype>)` at slot `<j>` (0-indexed; slot 0 is the tag, so the first declared field is slot 1) of variant `<Vi>`:

```
(defn <vi><Fname> ((v i64)) <ftype> (getField v <j>))
```

**Naming rule:** the synthesized accessor name is the camelCased variant name, with the first letter of the field name uppercased and appended. Spelled out: lowercase the first letter of `<Vi>` to get `<vi>`; uppercase the first letter of `<fname>` to get `<Fname>`; concatenate. The rest of `<vi>` and `<Fname>` stay as written.

Examples:

| variant | field | accessor |
|---|---|---|
| `Point` | `x` | `pointX` |
| `TInt` | `value` | `tIntValue` |
| `TInt` | `lineNumber` | `tIntLineNumber` |
| `TLitInt` | `value` | `tLitIntValue` |
| `TLitInt` | `rawValue` | `tLitIntRawValue` |
| `TString` | `ptr` | `tStringPtr` |
| `TString` | `len` | `tStringLen` |

The synthesized accessor name always identifies the variant it belongs to. This is type information that the existing hand-rolled aliased accessors (e.g. `tokStrPtr` = "slot 3 of either TString or TIdent") were leaking. A future T9+ type-checker will be able to use `tStringPtr` safely (its parameter is statically a `TString` value); it cannot do that with `tokStrPtr` without recovering the variant from context. **This is the load-bearing reason to generate per-field accessors at T5c**, not the LOC arithmetic. Generating them at T5c earns its keep at T9+ even if the LOC at T5c is worse than the hand-rolled form.

**Aliased accessors are NOT generated.** The compiler.talma pattern of having one accessor name reach the same slot across multiple variants (e.g. `sIdentPtr`, `sStrPtr`, `sBytePtr` all read slot 3 because Surface's variants share a layout) is a **convention**, not a feature of `(data ...)`. The desugaring generates per-variant per-field accessors; if the source wants aliases, those stay hand-written. T6's dogfood will preserve any aliases that earn their keep.

### 2d. Tag count constant

Skipped. A `<Name>VariantCount` defn isn't load-bearing for any current site. Easy to add later as a purely additive change if a dogfood ever wants it.

### 2e. Generic getTagOf accessor

Skipped. The existing convention reads slot 0 directly via `getField v 0` or via a type-specific helper like `termTag`, `sTag`, `tokTag`. Adding a generic `(getTagOf v)` is an unrelated convenience and doesn't belong in T5c.

## 3. Worked example: Token

T5b currently has, hand-rolled:

```
; Token tags (lines 203-210)
(defn tagTLParen   () i64 0)
(defn tagTRParen   () i64 1)
(defn tagTLBracket () i64 2)
(defn tagTRBracket () i64 3)
(defn tagTInt      () i64 4)
(defn tagTString   () i64 5)
(defn tagTIdent    () i64 6)
(defn tagTEof      () i64 7)

; Token constructors (lines 528-542)
(defn tokParenLike ((tag i64) (line i64) (col i64)) i64
  (tuple tag line col))
(defn tokInt ((line i64) (col i64) (value i64)) i64
  (tuple (tagTInt) line col value))
(defn tokString ((line i64) (col i64) (ptr i64) (len i64)) i64
  (tuple (tagTString) line col ptr len))
(defn tokIdent ((line i64) (col i64) (ptr i64) (len i64)) i64
  (tuple (tagTIdent) line col ptr len))
(defn tokEof ((line i64) (col i64)) i64
  (tuple (tagTEof) line col))

; Token accessors (lines 544-555)
(defn tokTag  ((t i64)) i64 (getField t 0))
(defn tokLine ((t i64)) i64 (getField t 1))
(defn tokCol  ((t i64)) i64 (getField t 2))
(defn tokIntValue ((t i64)) i64 (getField t 3))
(defn tokStrPtr ((t i64)) i64 (getField t 3))
(defn tokStrLen ((t i64)) i64 (getField t 4))
```

The proposed declaration:

```
(data Token
  (TLParen   (line i64) (col i64))
  (TRParen   (line i64) (col i64))
  (TLBracket (line i64) (col i64))
  (TRBracket (line i64) (col i64))
  (TInt      (line i64) (col i64) (value i64))
  (TString   (line i64) (col i64) (ptr i64) (len i64))
  (TIdent    (line i64) (col i64) (ptr i64) (len i64))
  (TEof      (line i64) (col i64)))
```

This synthesizes (per the rules above):

- 8 tag accessors: `tagTLParen` through `tagTEof`. Identical to the hand-rolled forms, byte-equal where the tag is the same value.
- 8 constructors: `tLParen`, `tRParen`, `tLBracket`, `tRBracket`, `tInt`, `tString`, `tIdent`, `tEof`. Note `tInt` differs from the hand-rolled `tokInt`. **This is a rename** at every call site.
- 21 per-field accessors: 4 paren-likes × 2 fields (line, col) = 8; TInt has line/col/value = 3; TString has line/col/ptr/len = 4; TIdent has line/col/ptr/len = 4; TEof has line/col = 2. Total: 8 + 3 + 4 + 4 + 2 = 21. Replaces the current hand-rolled `tokLine`, `tokCol`, `tokIntValue`, `tokStrPtr`, `tokStrLen` plus the variant-anonymous `tokTag`.

Net diff for the dogfood site:

| Hand-rolled | Synthesized (from `(data Token ...)`) |
|---|---|
| 8 tag accessors | 8 tag accessors (identical) |
| 5 constructors (`tokParenLike`, `tokInt`, `tokString`, `tokIdent`, `tokEof`) | 8 constructors (`tLParen`, `tRParen`, `tLBracket`, `tRBracket`, `tInt`, `tString`, `tIdent`, `tEof`) |
| 6 accessors (`tokTag`, `tokLine`, `tokCol`, `tokIntValue`, `tokStrPtr`, `tokStrLen`) | 21 per-field accessors |

Trade-off: more accessor defns (21 vs 6), but each is a one-line `(defn X ((v i64)) <ty> (getField v <slot>))` so the LOC count of the synthesized form is bigger than the hand-rolled. **The dogfood is lossy on LOC.**

That's a real signal. There are three responses:

1. **Accept the loss for T5c.** Token's accessors are fanned out per variant, which is more verbose but more correct (the slot-aliasing pattern hides type information). The synthesized `tStringPtr` is unambiguously the ptr field of TString; the hand-rolled `tokStrPtr` is "slot 3, applies to TString or TIdent." Information density goes up.
2. **Don't generate per-field accessors.** Keeps the synthesized output to tag-accessor + constructor only. The dogfood drops 8+5 = 13 hand-rolled defns (tag accessors + constructors) and the field accessors stay hand-written. Smaller diff, but the synthesized form is then weakly motivating: if all `(data ...)` does is generate tags and constructors, the win is small.
3. **Pick a different dogfood site.** A single-variant product type like `Param` (3 fields: `np`, `nl`, `ty`) has 1 tag (unused, since there's only one variant — but generated anyway), 1 constructor, 3 per-field accessors. Hand-rolled is 1 constructor + 3 accessors = 4 defns; synthesized is 1+1+3 = 5 defns. Even less compelling.

Recommendation: **option 1**. The dogfood replaces 19 hand-rolled defns with `(data Token ...)` and 46 synthesized defns. The replacement is wins-on-correctness, breaks-even-on-readability, loses-on-LOC. The win is that T5c's compiler now contains at least one type expressed as a declaration rather than as scattered hand-rolled fragments — which is the entire point of `(data ...)`. T6's bulk conversion will hit the same trade-off across all the types and is the right place to evaluate whether per-field accessors should be opt-out.

## 4. Dogfood site: Token

**Picked:** Token (lines 200-210, 528-555 in T5b).

**Justification:**
- Smallest type with both nullary and field-bearing variants (4 of each). The other candidate, Surface (1 nullary + 4 field-bearing), is similar but its `SList` variant has 4 fields including a count — slightly more involved. Token is the cleanest demo.
- Token's hand-rolled form is a representative slice of the patterns `(data ...)` should subsume: per-variant tags, mixed-arity constructors (`tokParenLike` is a special "variant-by-tag-arg" shape), aliased payload accessors.
- Replacing Token exercises the desugaring's full surface in one tier: tag generation, constructor generation, field-accessor generation, with the constraint that the `lexOne` function consumes Token values throughout and must keep type-checking against the new accessor names.
- Surface, Term, FnSig, FnEntry, DataEntry, DefnEntry, Unit all stay hand-rolled in T5c. T6 sweeps them.

**Call-site audit (verified against T5b source):**

- `tokParenLike` has exactly four call sites — all in `lexOneDefault` at lines 580-583, one per paren character. Confirmed via `grep tokParenLike`. No external uses. After the dogfood, each line calls a distinct constructor (`tLParen`, `tRParen`, `tLBracket`, `tRBracket`); the runtime-tag indirection is gone. The `tokParenLike` constructor disappears.
- `tokStrPtr` and `tokStrLen` are read at exactly two sites, both inside the `parseExprGo` switch over `tokTag` (lines 778-782). At line 779-780 the static tag is 5 (`TString`), so the rewrite is `tokStrPtr t` → `tStringPtr t`. At line 781-782 the static tag is 6 (`TIdent`), so the rewrite is `tokStrPtr t` → `tIdentPtr t`. Variant is statically known at each site; aliasing was hiding a layout-sharing fact, not a runtime polymorphism.
- `tokTag`, `tokLine`, `tokCol`, `tokIntValue` similarly. Each call site knows its variant because it has dispatched on `tokTag` before reading further fields. The mechanical rewrite walks the lexer and parser, retypes each accessor to the variant-specific synthesized form.

The dogfood diff:

- **Removed:** 8 `tagT*` defns + 5 `tok*` constructors + 6 `tok*` accessors = 19 hand-rolled defns plus their comment headers and inter-line spacing.
- **Added:** 1 `(data Token ...)` declaration of ~13 lines.
- **Synthesized (transparent to the source):** 8 tag accessors + 8 constructors + 21 per-field accessors[^1] = 37 defns.
- **Call-site rewrites:** 29 `tok*` references in the lexer and parser, all renamed to the variant-specific synthesized form. Verified count via grep against T5b's source.

[^1]: TLParen/TRParen/TLBracket/TRBracket each have 2 fields (line, col) = 8; TInt has 3 (line, col, value); TString has 4 (line, col, ptr, len); TIdent has 4 (line, col, ptr, len); TEof has 2 (line, col). Total: 8 + 3 + 4 + 4 + 2 = 21.

Net source-LOC at the dogfood site: **roughly -6 lines** (19 hand-rolled defns at multi-line layout vs. 13-line declaration). The synthesized expansion is transparent to readers of `src/compiler.talma`; it shows up only as the .clif size growing slightly.

**Latent issue surfaced by the audit, not in scope:** the same hand-rolled aliasing pattern exists for `Surface` (lines 745-758 of T5b: `sIdentPtr`/`sStrPtr`/`sBytePtr` all read slot 3). T6's bulk dogfood will face the same trade-off across Surface, Term, FnSig, etc. T5c does not pre-decide T6's per-type calls; the T5c synthesizer just generates per-variant per-field accessors and trusts T6 to decide which types want hand-written aliases preserved alongside.

## 5. Bridge structure

**Synthesis location:** the desugaring is a pre-pass `expandDataDecls` over the parsed form list, run between `parseUnit` and `elaborate`. The pass walks the form list, replaces each `(data ...)` form with its sequence of synthesized `(defn ...)` Surface nodes, and returns a new form list. Both existing elab passes (`elaboratePass1` collecting signatures, `elaboratePass2` walking for `kwDefn` to elaborate bodies) walk the expanded list with no further changes. No `collectHeaderGo` change is needed — `(data ...)` forms have already been replaced before pass 1 runs.

The natural-fit alternative would be expanding inside `collectHeaderGo`, but `elaboratePass2` walks the original `forms` list independently looking for `kwDefn`. Side-channel coupling between the two passes via a synthesized-form list is structural complexity that the pre-pass approach avoids. The pre-pass also literally implements §2's "pure Surface-level rewrite" claim — one function takes parsed forms in, returns parsed forms out.

The synthesis subroutine builds Surface nodes via the existing `slist`, `sident`, `sint` constructors. The pattern to follow is `parseListGo` (T5b lines 797-807): `listNew <cap>` to start a buffer, `listPush acc node` to accumulate items, `slist line col (listData acc) (listLen acc)` to wrap the buffer in an SList node. The synthesizer should reuse this idiom directly — inventing a parallel SList-construction path is a sign of going off the rails.

Building each `(defn Foo ((x i64)) i64 BODY)` is 5+ nested SList constructions (the outer `(defn ...)` form, the parameter list, each parameter, the body subforms). Verbose but mechanical. Estimated 80-150 LOC for the full subroutine including a small helper that wraps `listNew + listPush + slist` for the common "build an SList from these N children" shape.

`talma_tier5c/bootstrap/compiler.talma` is T5b's source plus:

- A `kwData` data symbol holding `"data\0"`.
- A new dispatch arm in `collectHeaderGo` recognizing `(data ...)` at top level.
- The synthesis subroutine `expandDataDecl` (and its Surface-node-building helpers) which takes the `(data Name (V0 ...) (V1 ...) ...)` form and produces a sequence of equivalent `(defn ...)` Surface nodes.
- The bridge's own source is in T5b camelCase form (T5b can parse it). It does not use `(data ...)` itself.

The bridge runs once: T5b.A compiles bridge → bridge binary; bridge binary compiles `src/compiler.talma` → `frozen.clif`. From there the tier self-hosts.

`src/compiler.talma` contains the `(data ...)` implementation directly (in T5c surface, since at that point `kwData` exists in the binary's keyword table). The Token dogfood is one `(data Token ...)` declaration in place of the 19 hand-rolled defns it replaces; downstream call sites are rewritten to the synthesized constructor and accessor names.

The bridge does NOT need to handle PascalCase identifier validation strictly — the lexer already accepts uppercase letters (`is-ident-start` matches `[a-zA-Z_]`), so `TLParen` parses as an SIdent already. The desugarer enforces the PascalCase rule in elab.

## 6. Diff budget

DESIGN.md §2 invariant 1 caps tier diffs at ~500 LOC of compiler-source change. T5c's split:

- New `kwData` constant + new dispatch arm in `collectHeaderGo`: ~5 LOC.
- New `collectDataDecl` + helper for synthesizing each `defn` Surface node: estimated 80-150 LOC. The "synthesize a Surface (defn ...) form" subroutine is the biggest unknown — building Surface nodes programmatically without a quoting facility is verbose.
- PascalCase enforcement: ~10 LOC at parse-time.
- Token dogfood: replaces 19 hand-rolled defns with 1 `(data Token ...)` declaration (~13 LOC for the declaration itself). Net source LOC: -6 lines on the dogfood site, but every call site that says `tokInt`, `tokLine`, etc. has to be rewritten — 29 of them per the verified count in §4, mostly mechanical renames.

Total estimate: 150-250 LOC of net change in `src/compiler.talma`. Under budget.

If the synthesis subroutine balloons past 200 LOC, that's a signal to revisit the design — possibly by limiting the synthesis to tag accessors only and deferring constructors/field accessors to T6's bulk pass. The signal should surface during implementation, not be patched around.

## 7. Out of scope

- Bulk conversion of Surface, Term, FnSig, FnEntry, DataEntry, DefnEntry, Unit, CallConv, CoreType. T6. T6 will face the same per-variant-vs-aliased trade-off raised in §3-§4 and is the right place to evaluate it per-type — Surface's slot-3-aliasing across `SInt`/`SIdent`/`SString`/`SByteList` is a candidate to keep hand-written. **T5c does not pre-decide T6's hands on this:** the synthesizer always generates per-variant accessors; types that want aliases keep them hand-written alongside the `(data ...)` declaration. T6 decides.
- Fixing the latent `parseOneParam` bug that accepts `noreturn` as a parameter type. (Goes with the carry-forward polish list.)
- Match expressions over `(data ...)` types. T7 territory.
- Type-checking that constructor calls match the declared field types. T9+.
- Per-variant exhaustiveness analysis. T9+.
- Type parameters (`(data Option[A] = ...)`). Not committed to a syntax yet; T5c does not parse them.
- Per-variant return-type annotations. Same.
- A general `(getTagOf v)` accessor. Not load-bearing.
- A `<Name>VariantCount` constant. Not load-bearing.

## 8. Carry-forwards still deferred

These continue to wait for the post-T5c polish commit:

- `errPrefix "tier1: \0"` → `"tier5c: \0"` (or wherever the polish lands).
- File-header comment in `compiler.talma` still says "talma_tier1".
- `errNoInput` is dead.
- `errEdataArity`, `errGetfieldAr`, `errAddrofAr` still mention old kebab surface in their text.
- Tooling commit author email `hakim@ghoula.net` (cosmetic only).
- `freeze-gate.sh:98` exit-code capture pattern.
- The latent `parseOneParam` bug that accepts `noreturn` as a parameter type (surfaced by the (A) audit; affects `(data ...)` field types too, see §1).

The polish commit lands after T5c freezes, before T6 begins. T5c's diff stays scoped to the feature.

**Note on DESIGN.md invariants.** While this proposal was being drafted, DESIGN.md picked up invariant 7: strong typing as eventual endpoint (T9+), with an option-preservation discipline at every juncture and a primitive-type-vocabulary alignment with Fungal's surface. T5c is unaffected: it does not introduce a type-system change and keeps using the existing `i8`/`i32`/`i64`/`ptr`/`noreturn` vocabulary; the Fungal alignment is a future-tier concern. Read-only-after-freeze is invariant 8 (renumbered from 7).

## Resolved during audit

1. **Per-field accessor generation:** generate them. Reasoning is the type-information argument in §2c, not LOC: a synthesized `tStringPtr` carries variant identity in its name, which a future T9+ type-checker can use; the hand-rolled `tokStrPtr` cannot.
2. **Token dogfood drops `tokParenLike`:** four call sites tighten; the indirection was a workaround for the absence of per-variant constructors.
3. **PascalCase rule:** first character `[A-Z]`, remaining `[a-zA-Z0-9_]`. Enforced at elab. Lexer stays permissive.
4. **No generic `getTagOf`:** existing `tokTag`/`sTag`/`termTag` work for now; T6's bulk dogfood will likely subsume them.

## Audit findings folded in

- **(A) `noreturn` as a field type:** documented in §1 as inheriting an existing `parseOneParam` bug; deferred to polish.
- **(B) `tokParenLike` ripple:** verified — 4 call sites in `lexOneDefault`, no external uses. Documented in §4.
- **(C) Synthesis location:** `collectHeaderGo`, eagerly. No new pass. Documented in §5.
- **(D) `tokStrPtr`/`tokStrLen` ripple:** verified — 2 call sites in `parseExprGo`, both inside a `switch` on `tokTag` so variant is statically known. Documented in §4.
