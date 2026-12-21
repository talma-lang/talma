# T7 proposal: `(match ...)` as pattern-match introducer

T7 introduces a top-level expression form `(match <scrutinee> <arm>...)`
that pattern-matches a scrutinee against the variants of a `(data ...)`
type and binds variant fields to names in the arm body. The form is
purely surface — it lowers to T1's existing `Switch` core IR node plus
field reads through the synthesized per-variant accessors T6 just built
across `compiler.talma`.

T7 introduces the form and dogfoods it at one site. T8 (named in the
post-T7 plan) sweeps the bulk of the existing `(switch (termTag t) ...)`
and `(switch (sTag s) ...)` sites. Don't pull T8 work into T7.

This proposal is the design audit; nothing is implemented until it's
accepted. Per the introducer-tier rule (DESIGN.md §2 invariant 1), T7
introduces the form and dogfoods one type. T8 is the bulk dogfood.

## 1. Surface form

```
<match> ::= ( match <expr> <arm>... )
<arm>   ::= ( <pattern> <expr> )
<pattern> ::= ( <VName> <binder>... )    ; named variant, fields bound
            | ( <VName> )                ; nullary variant
            | _                          ; default arm (catches any unmatched variant)
<binder>  ::= <ident>                    ; bind field at this position to <ident>
            | _                          ; ignore field at this position
```

Constraints:

- Each non-default arm pattern names a variant by its `<VName>` (the
  PascalCase name from a `(data ...)` declaration). The variant's
  declared field-arity must equal the number of binders in the pattern.
- A binder may be `_` to ignore the corresponding field; otherwise it's
  an `<ident>` bound to the field value in the arm body's scope.
- The default arm's pattern is the single underscore token `_`. The
  body of the default arm sees the scrutinee's bindings only through
  whatever surrounding scope already provided — match doesn't expose
  the scrutinee directly under any name.
- At most one default arm; if present, must be the last arm.
- All non-default arm patterns must name variants of the same `(data
  ...)` type (the elaborator enforces this; see §3).

**Exhaustiveness is NOT enforced at T7.** Reasoning: full exhaustiveness
checking needs the type system to know the variant set of the
scrutinee's static type, which Talma doesn't have until T9+. T7 trusts
the writer to either enumerate every variant or include a wildcard
default. If a variant is unmatched and there's no `_` arm at runtime,
T1's `Switch` lowering already takes the default path; T7 inserts a
`(cwcTrap ...)`-equivalent default body when the source omits one (§5
spells out which trap shape matches the existing switch convention). A
T9+ exhaustiveness pass can later promote that runtime trap into a
compile-time error.

**Why no exhaustiveness now is option-preserving:** soft exclusion via
not-building-prerequisites is the rule (DESIGN.md §2 invariant 7;
[[feedback-option-preservation]]). If T7 hard-coded a "must enumerate
all variants" check, the rule would either be too strict (rejecting
valid programs that intend wildcard fallthrough) or too lax (false
sense of safety). The right tier to introduce the check is T9+, when
the variant set is recoverable from a static type. T7 stays
permissive; a future tier earns the check.

### 1a. Concrete example

```
(match s
  ((SInt n)            (handleInt n))
  ((SIdent ptr len)    (lookup ptr len))
  ((SString ptr len)   (storeString ptr len))
  ((SByteList _ _)     0)                  ; ignore both fields
  (_                   (lexDie (sLine s) (sCol s) (addrOf errBad)))) 
```

### 1b. What patterns NOT supported at T7

Out-of-scope, recorded explicitly so the option-preservation lens
applies: each is something a future tier could earn, none are precluded
by T7's design.

- **Nested patterns.** `(match t ((TLet (TVar n) val body) ...))` —
  patterns inside binders. Not supported. T7 binders are plain
  identifiers (or `_`).
- **Or-patterns.** `((TInt | TLitInt n) ...)`. Not supported.
- **Guard clauses.** `((TInt n) when (icmpGt n 0) ...)`. Not supported.
- **Refutable patterns in `let` position.** `let` keeps its T2 shape;
  match is the only refutable form at T7.
- **Literal patterns.** `((SInt 0) ...)`. Not supported; binders are
  identifiers or `_`.
- **As-patterns.** `((SInt n) @ s ...)`. Not supported.

Each of these would extend the pattern-language grammar; T7's grammar
is the simplest one that lets match earn its keep against the
synthesized accessor convention T6 established.

## 2. Lowering rule

`(match s ((V0 b0_0 b0_1) e0) ((V1) e1) (_ ed))` lowers at elab time to:

```
TLet __sN s
  TSwitch (variantTag <__sN>)
    [ (tag0 elab(e0, scope ∪ {b0_0 → __sN.field0, b0_1 → __sN.field1}))
      (tag1 elab(e1, scope))
    ]
    elab(ed, scope)
```

In Surface terms, the elaborator constructs:

```
TLet __sN <elaborated scrutinee>
  TSwitch (TBuiltin getField __sN 0)        ; read tag = slot 0
    [ (tag0 TLet b0_0 (TGetField __sN 1)
         TLet b0_1 (TGetField __sN 2)
           <elabbed e0 in extended scope>)
      (tag1 <elabbed e1>)                      ; nullary V1: no binder lets
    ]
    <elabbed ed>                              ; default
```

Confirmations against the brief's checklist:

- **Lowering happens at elab, not parse, not term.** New IR is *not*
  introduced; the lowering produces standard `tLet`, `tSwitch`,
  `tGetField` Term nodes. Same precedent as `elabDestructureLet` (T3's
  destructuring let lowering, lines 1511-1543 of T6 source).
- **Scrutinee evaluated once.** The outermost `tLet __sN <scrutinee>`
  binds the scrutinee to a gensym'd name; every arm reads via `tVar
  __sN`. `gensymName` already exists from T3.
- **Pattern's `<VName>` resolves against the `(data ...)` declarations.**
  The elaborator maintains a variant table — see §3. Resolving a
  variant name yields its tag (the i64 in the synthesized
  `(defn tag<V> () i64 <i>)`) and its arity (the field count in the
  declaration). Slot indices are simply 1..arity (the binder at
  position `i` reads slot `i+1`; slot 0 is the tag).
- **Synthesized accessor calls vs raw `(getField __sN N)`:** T7 emits
  raw `tGetField` Term nodes, NOT `tCall` to synthesized accessors.
  Rationale: this matches `elabDestructureLet`'s precedent (lines
  1539-1543) which also emits raw `tGetField`, not constructor-call
  field access. Lowering through synthesized accessor calls would be
  one extra indirection per binder for no semantic gain — synthesized
  accessors are themselves `(defn <name> ((v i64)) i64 (getField v N))`
  one-liners that Cranelift would inline anyway. Raw `tGetField`
  produces shorter `.clif` and matches the existing destructuring-let
  shape.

  **Distinguishing T6's source-level convention from T7's lowering.**
  T6 established that hand-written call sites read `tStringPtr t`
  rather than `getField t 3`, and that's right because the synthesized
  name carries variant identity which a future T9+ type-checker can
  use. T7's lowering is compiler-generated code, not hand-written. By
  the time the elaborator is emitting `tGetField`, it has already
  validated the variant identity at the pattern site (via the variant
  table; see §3). The synthesized accessor would be a function-call
  wrapper around the same `getField` and would lower back to the same
  shape. Approved by audit (2026-05-16): the brief's hint toward
  synthesized accessors did not survive contact with the
  elabDestructureLet precedent.

### 2a. Scope handling

For each arm, the elaborator builds an extended scope by adding each
non-`_` binder to the parent scope, and elaborates the arm body in that
scope. `_` binders are not added (the body cannot reference them).
Duplicate binder names within a single arm are an error (parallels
`checkNoDupParam` in `parseOneParam`).

### 2b. Default arm: mandatory at T7

Every match expression must have a `_` arm at T7. The writer states
the failure mode explicitly. Auto-synthesizing a trap fallback would
fabricate a shape T9+ might want to revisit; the option-preserving
choice is to mandate the arm and let the writer decide what the
fallback does.

**The mandate applies uniformly, including to single-variant `(data
...)` types.** A pattern `(match p ((Point x y z) <body>))` against
`(data Point (Point (x i64) (y i64) (z i64)))` still needs a `_` arm
even though it's runtime-unreachable. Reasoning: T7 doesn't know
enough to elide the `_` requirement (the elaborator could in
principle special-case single-variant types, but that's exactly the
kind of judgment the not-yet-built type system is supposed to make).
The mandate is uniform; T9+'s exhaustiveness pass relaxes it
uniformly. The collectRefs dogfood site at §4 is in the same shape:
TBuiltin is the explicit final variant arm, and the `_` default is
runtime-unreachable but still required.

Approved by audit (2026-05-16). The implementer should note in the
diagnostic message that the mandate is tier-current, so a reader
hitting the error understands it's not a permanent rule:

```
errMissingDefault: "match expression missing default arm
  (T7 requires every match to terminate with a _ arm; T9+ may relax
  this once exhaustiveness checking arrives)"
```

(Or a short version with a comment in the source where the check is
implemented; the principle is what matters, exact message wording is
implementer's call.)

## 3. Variant-name resolution

T6's `expandDataDecls` consumes `(data ...)` forms during the pre-pass
between `parseUnit` and `elaborate`, replacing each with a flat list of
synthesized `(defn ...)` Surface nodes. After that, the elaborator has
no structured way to ask "what's the tag of variant V of type T?" or
"what arity does variant V have?" The synthesized defns are present in
the form list but parsing them back out would be brittle.

**Resolution: build a variant table during the pre-pass.** While
`expandDataDecl` is walking each `(data Name (V0 ...) (V1 ...) ...)`
declaration, it already knows each variant's name, tag (declaration
order), field arity, and parent type name. Push that info into a
sibling list as a 5-tuple `(variantNamePtr, variantNameLen, tag,
arity, parentTypeNamePtr+Len)` per variant. The pre-pass returns both
the new form list AND the variant table; the elaborator threads the
variant table alongside the existing fns/data tables.

Implementation shape:

```
expandDataDecls : forms -> (forms', vTable)         ; signature widens
elabExpr        : ... vTable ... (additional parameter)
```

`vTable` is a list of variant entries. Lookup by variant name returns
the entry (or 0 if not found). The variant name uniquely identifies
both the parent type and the slot/tag info needed for lowering.

**Bridge implication.** T6's `expandDataDecls` returns just the form
list. T7's bridge widens that signature to return a 2-tuple `(forms',
vTable)`. The only caller is `main` (after `parseUnit`), so the
signature change is a single call-site adjustment in addition to the
internal threading. The bridge spec in §5 calls this out explicitly.

**Threading approach: sibling parameter for now, not a bundled
metadata struct.** The elaborator currently passes `(sc fns data
curConv tail)` through `elabExpr` and its helpers. Adding `vTable` as
a sixth sibling parameter is the simplest move; it parallels how
`fns` and `data` are already separately threaded. The "bundle into
one metadata struct" alternative is plausible but adds an indirection
layer without a clear payoff at this scale (3 sibling tables is not
yet enough to justify the refactor).

If during implementation the threading bloats past 50 LOC of churn —
because the parameter signature widens at every callsite of
`elabExpr` and its callees — that's the genuine signal to bundle. At
that point the bundle would group `(fns data vTable)` as a single
"unit metadata" structure and reduce per-call churn. Decide during
implementation, surface in the commit message if the refactor lands.
A 6th parameter that ends up modest is fine; a 6th parameter that
balloons into mass churn is the prompt to step back.

### 3a. Cross-type variant collision policy

Per T6 PROPOSAL §4, the T-prefix overlap between Token (`tagTLParen`)
and Term (`tagTLitInt`) was deferred — the synthesized identifiers are
unambiguous, so no collision exists at the language level. But for T7,
**variant names must be globally unique across all `(data ...)`
declarations.** If a future tier introduces two `(data ...)` types
with overlapping variant names (e.g. a hypothetical `(data Tag2 (TInt
...))` colliding with `(data Term (TInt ...))` — wait, Term doesn't
have TInt; using a hypothetical), the pre-pass would surface a
collision error when building `vTable`. The elaborator's lookup is
keyed only on the variant name, so duplicates would silently shadow.

**Verified against current T6 source (2026-05-16):** the existing
seven `(data ...)` types declare 28 variants with no collisions across
declarations. Token and Term both use the `T` prefix but their
variants are disjoint (TLParen/TRParen/TLBracket/TRBracket/TInt/TString/
TIdent/TEof for Token; TLitInt/TVar/TLet/TIf/TCall/TTailCall/TSwitch/
TTuple/TGetField/TAddrOf/TBuiltin for Term). Surface variants
(SInt/SIdent/SString/SByteList/SList) and the product-type variants
(FnSig/FnEntry/DataEntry/DefnEntry/Unit) are also disjoint from
everything else. T7 enforces uniqueness at variant-table construction
time so future declarations that introduce a collision produce a
diagnostic at the `(data ...)` site, not a confusing silent shadow at
the match-arm site.

### 3b. Diagnostics

Spelled out per the brief:

- **Unknown variant name.** `(match s ((NotAVariant ...) ...))` →
  `tier7: <line>:<col>: unknown variant 'NotAVariant'` (positioned at
  the variant identifier inside the pattern).
- **Wrong arity.** `(match s ((SInt) ...))` when `SInt` declares 3
  fields → `tier7: <line>:<col>: variant 'SInt' takes 3 fields, got 0`
  (positioned at the variant identifier).
- **Cross-type pattern.** `(match s ((SInt n) ...) ((TLitInt v) ...))`
  → `tier7: <line>:<col>: variant 'TLitInt' is not a variant of the
  same type as the previous arm patterns` (positioned at the offending
  variant identifier; the elaborator records the parent-type cstr from
  the first non-default arm and compares).
- **Duplicate binder.** `(match s ((SIdent x x) ...))` →
  `tier7: <line>:<col>: duplicate binder 'x' in match arm pattern`.
- **Missing default arm.** `(match s ((SInt n) ...))` with no `_` arm →
  `tier7: <line>:<col>: match expression missing default arm` (positioned
  at the `(match ...)` form). Per §2b's recommendation: T7 requires `_`.
- **Default not last.** `(match s (_ ed) ((SInt n) e0))` →
  `tier7: <line>:<col>: default arm must be last in match`.

Variant-table-build-time diagnostics:

- **Duplicate variant name across `(data ...)` declarations.**
  `(data A (V (x i64)))` `(data B (V (y i64)))` →
  `tier7: <line>:<col>: variant 'V' already declared by data type 'A'`
  positioned at **the second `V` identifier inside its `(data ...)`
  declaration** (not at the surrounding `data` keyword and not at the
  first declaration). Flagging the second occurrence points the
  writer at the new code that needs to change; positioning at the
  variant identifier itself rather than the wrapping `(data ...)`
  matches what's actually in conflict.

All errors flow through the existing `lexDie` mechanism (which prepends
`errPrefix` and writes to stderr).

## 4. Dogfood site

**Picked: `collectRefs` (lines 2111-2123 of `talma_tier6/src/compiler.talma`).**

Rationale:

- It dispatches on `(termTag t)` over all 11 Term variants, which
  exercises the full surface of the lowering: nullary-ish variants
  (TLitInt/TVar treat their fields as "ignore all"), variants with
  field bindings used in the body (TGetField, TAddrOf), and a default
  arm (currently TBuiltin, the implicit default in the existing
  switch).
- Its body is small (3-line switch with mostly delegating arms) and
  the rewrite reads cleanly. Other candidates (`emitValue` at 2333,
  `emitTail` at 2643) are larger and would mix the dogfood with more
  unrelated structure.
- It uses synthesized accessors (`tGetFieldTup`, `tAddrOfNp`,
  `tAddrOfNl`, `tBuiltinArgs`, `tBuiltinN`) post-T6 — match's lowering
  produces the same field reads via `tGetField`, so the `.clif` output
  for the rewritten site is directly comparable to the pre-rewrite
  output. Good for sanity-checking the lowering during freeze-gate
  iteration.
- It is NOT in the bridge's call path. The bridge needs to emit
  `(switch (termTag t) ...)` itself (because the bridge can't use
  match yet), so picking a site outside collectRefs (e.g. emitValue)
  wouldn't change that constraint, but picking collectRefs keeps the
  bridge minimally diverged from `src/compiler.talma`.

Rejected candidates and why:

- **`elabExpr` (line 1454, `(switch (sTag s) ...)`):** dispatches on
  Surface tags, would exercise nullary patterns (SInt's binders are
  not field-bearing in the same sense — `sIntValue` is a single field).
  Smaller switch (4 arms + default). A reasonable alternative; the
  argument for `collectRefs` is that it has more arms with field-
  binding shapes, so it exercises the binder-extension scope handling
  more thoroughly.
- **`parseExprGo` Token dispatch (line 789):** dispatches on raw
  `(getField t 0)` rather than a synthesized tag accessor. The dogfood
  would also need to demonstrate match works on Token, which is
  fine, but the surface is uglier (the existing code reads slots
  directly). Defer to T8.
- **`emitValue` (2333) and `emitTail` (2643):** large, and arms call
  out to many helpers. The rewrite would touch a lot of surrounding
  context unrelated to match. T8.

The proposed rewrite of `collectRefs`:

```
(defn collectRefs ((t i64) (fns i64) (data i64)) i64
  (match t
    ((TLitInt _)             (tuple fns data))
    ((TVar _ _)              (tuple fns data))
    ((TLet _ _ val body)
      (let (fns1 data1) (collectRefs val fns data)
        (collectRefs body fns1 data1)))
    ((TIf cond th el)
      (let (fns1 data1) (collectRefs cond fns data)
        (let (fns2 data2) (collectRefs th fns1 data1)
          (collectRefs el fns2 data2))))
    ((TCall np nl args n)
      (let fns2 (namerefAdd fns np nl)
        (collectRefsArgs args n 0 fns2 data)))
    ((TTailCall np nl args n)
      (let fns2 (namerefAdd fns np nl)
        (collectRefsArgs args n 0 fns2 data)))
    ((TSwitch scr cases n def)
      (let (fns1 data1) (collectRefs scr fns data)
        (let (fns2 data2) (collectRefsCases cases n 0 fns1 data1)
          (collectRefs def fns2 data2))))
    ((TTuple els n)
      (let fns2 (namerefAdd fns (addrOf clMallocName) 6)
        (collectRefsArgs els n 0 fns2 data)))
    ((TGetField tup _)        (collectRefs tup fns data))
    ((TAddrOf np nl)          (tuple fns (namerefAdd data np nl)))
    ((TBuiltin _ _ args n)    (collectRefsArgs args n 0 fns data))
    (_                        (tuple fns data))))           ; unreachable; mandatory _ per §2b
```

The five `collectRefs*` helpers (`collectRefsLet`, `collectRefsIf`,
`collectRefsSwitch`, `collectRefsCall`, `collectRefsTuple`) get
inlined back into the match. Net source-LOC change at the dogfood
site: roughly -10 lines (the helpers go away). The .clif size will
shift slightly (the lowered match produces the same `tSwitch` +
`tGetField` chain the existing helpers built by hand).

Note the rewrite drops `collectRefsCall`'s "TCall and TTailCall share
layout" observation in favour of two explicit arms — match handles each
variant by name, so the layout-coincidence comment becomes unnecessary.

**Trap shape at non-emitter sites.** The `_` arm in collectRefs is
runtime-unreachable (every Term variant is enumerated above). The
mandate from §2b still requires the arm. The body should be the
no-op-equivalent for this function's return type — `(tuple fns data)`,
which is what the existing T6 switch's implicit default
(`(collectRefsArgs (tBuiltinArgs t) (tBuiltinN t) 0 fns data)`)
already isn't quite — but since TBuiltin is now an explicit arm, the
`_` arm doesn't repeat that work. `(tuple fns data)` returns
unchanged accumulators, which is the correct no-op shape for a
fold-style traversal: if some hypothetical future variant slipped
through the explicit arms, the traversal would silently skip its
subtree without losing the in-progress fns/data lists. A `lexDie` or
`cwcTrap` would also be defensible (this point is unreachable, after
all), but `(tuple fns data)` is the lighter touch and matches the
fold's invariant. The implementer picks one consistent shape;
"unreachable but no-op-safe" is the chosen rule for collectRefs.

## 5. Bridge structure

T6 cannot parse `(match ...)` — `match` is unrecognized as a top-level
expression form in `elabFormGo`. Bridge required.

`talma_tier7/bootstrap/compiler.talma` is T6's source plus:

- A `kwMatch` data symbol holding `"match\0"`.
- A new dispatch arm in `elabFormGo` recognizing `(match ...)` and
  routing to `elabMatch`.
- The `elabMatch` implementation: parses arms, resolves variant names
  against `vTable`, builds the `tLet` + `tSwitch` lowering.
- The `expandDataDecls` extension that builds and returns `vTable`
  alongside the form list. `parseUnit` → `expandDataDecls` →
  `(forms', vTable)` → `elaborate(forms', vTable)`.
- Variant-table-build-time validation (cross-type duplicate variant
  detection per §3a).
- New error strings: `errMatchArity`, `errMatchArm`, `errPattern`,
  `errUnknownVariant`, `errVariantArity`, `errVariantCrossType`,
  `errDupBinder`, `errMissingDefault`, `errDefaultNotLast`,
  `errDupVariantDecl`.

The bridge's own source uses pre-match shapes — every existing `(switch
(termTag t) ...)` and `(switch (sTag s) ...)` site stays untouched in
the bridge (T6 form). The bridge runs once: T6.A compiles bridge →
bridge binary; bridge binary compiles `src/compiler.talma` → `t7.clif`.
From there the tier self-hosts.

`src/compiler.talma` contains the same additions as the bridge plus the
**dogfood**: the `collectRefs` rewrite into match form. Downstream
`collectRefs*` helpers are deleted. From this point on the source uses
match at one site; everything else stays in switch form for T8 to
sweep.

The bridge does NOT need to handle pattern-arity or scope-extension
strictness rigorously — its only job is to compile the T7 source. As
long as the `collectRefs` rewrite is well-formed, the bridge's `elabMatch`
needs to produce a working compilation of that one site. The full
rigour (the diagnostics in §3b) is in `src/compiler.talma`'s `elabMatch`
and gets exercised at fixed-point check.

## 6. Diff budget

DESIGN.md §2 invariant 1 caps tier diffs at ~500 LOC of compiler-source
change. T7's split:

- `kwMatch` + dispatch arm in `elabFormGo`: ~5 LOC.
- New error-string declarations: ~10 LOC.
- `vTable` collection in `expandDataDecl`: ~30-50 LOC (push a 4-tuple
  per variant alongside the existing variant expansion; thread the
  table out through `expandDataDeclsGo`).
- `vTable` lookup helper: ~15 LOC (pattern: `tableFind`, similar to
  `fnFind` at line 1305-1311 of T6).
- Cross-type duplicate-variant detection during table build: ~10 LOC.
- `elabMatch` itself (parse arms, validate, build the lowered `tLet`/
  `tSwitch` shape): ~80-150 LOC. The biggest chunk; it walks each arm,
  validates the pattern, builds the binder-let chain that wraps the
  arm body, and assembles the case list for `tSwitch`.
- Threading `vTable` through `elabExpr`'s parameter list and all its
  callers (~15-20 functions): ~30-40 LOC of churn.
- Dogfood site: collectRefs + 5 helpers replaced by one match
  expression: roughly -10 LOC net.

**Total estimate: 170-280 LOC of net change.** Under the 500 LOC soft
cap. The threading of `vTable` through `elabExpr` is the largest
unknown; per §3's threading-approach note, the plan is "sibling 6th
parameter, refactor to bundle if churn passes 50 LOC." The signal is
the diff itself, not a pre-emptive design call.

## 7. Out of scope

Recorded explicitly so option-preservation lens applies:

- **Bulk conversion of existing switch-tag-dispatch sites.** T8.
  Specific sites to sweep at T8: `elabExpr` (Surface tag dispatch,
  line 1454), `emitValue` and `emitTail` (Term tag dispatch, lines
  2333 + 2643), and a handful of smaller switches like `parseExprGo`
  Token dispatch. T8 decides per-site whether match is the right
  rewrite (some sites with very simple shapes may stay switch).
- **Nested patterns.** Future tier; would need binders to be patterns
  themselves.
- **Or-patterns, guard clauses, literal patterns, as-patterns.** Future
  tiers each.
- **Exhaustiveness checking.** T9+. Needs the type system to know the
  variant set of the scrutinee's static type.
- **Refutable patterns in `let` position.** T2's `let` shape stays;
  match is the only refutable form at T7.
- **Type-checking the scrutinee against the patterns' parent type.**
  T9+. T7 enforces all patterns are from the same `(data ...)` type
  (via vTable), but not that the scrutinee at runtime is a value of
  that type. (Talma is unityped i64; a "tag" read from a non-tagged
  i64 would silently take the default arm or trap.)
- **An exhaustiveness escape-hatch like `match!`** No need; `_` is
  always available.

## 8. Audit resolutions (2026-05-16)

All three open questions resolved by audit:

1. **§2 raw `tGetField` vs synthesized accessor calls.** Approved raw
   `tGetField`. The §2 rationale (elabDestructureLet precedent;
   compiler-generated lowering doesn't carry the same type-information
   payoff that hand-written T6 call sites do; synthesized accessors
   would lower back to the same shape) is correct.
2. **§2b mandatory default arm.** Approved mandatory `_` at T7,
   uniformly including single-variant types. Diagnostic message
   should signal that the mandate is tier-current and T9+ may relax.
3. **§4 dogfood site.** Approved `collectRefs`. Trap shape at the
   `_` arm (which is runtime-unreachable here): use `(tuple fns
   data)` as the no-op-safe default; not `cwcTrap` (which is
   emitter-only) or `lexDie` (which is heavier than the unreachable
   case warrants).

Four audit findings folded in:

- (A) Variant-table threading: §3 commits to "sibling 6th parameter,
  refactor if churn passes 50 LOC." Implementation-driven decision.
- (B) Bridge return-signature change: §3 + §5 explicit on the
  `expandDataDecls : forms -> (forms', vTable)` widening.
- (C) Single-variant types still require `_` arm: §2b spells out the
  uniform mandate.
- (D) Diagnostic position for duplicate variant: §3b explicit that
  the position is the second variant identifier inside its `(data
  ...)` declaration.

## 9. Carry-forwards

None. Polish backlog at start of T7 is empty (closed out at commit
679f9b3 post-T5c). New limitations surfaced during T7 work get
journaled for the post-T7 polish slot.

## 10. Note on the option-preservation framing

§1's "Why no exhaustiveness now is option-preserving" paragraph is a
worked example of the principle — soft exclusion via not-building-
prerequisites, hard exclusion as the failure mode, the right tier to
introduce a check is the one that earns it. The audit flagged this
framing as worth keeping visible at the freeze. The post-T7 README
should preserve it (probably under a "Why no exhaustiveness" subhead
mirroring the proposal's section). DESIGN.md §2 invariant 7 states
the rule abstractly; T7's README would show it applied to a concrete
tier decision.
