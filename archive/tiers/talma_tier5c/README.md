# talma_tier5c — `(data ...)` as tagged-tuple type declaration

T5c completes the data-keyword arc. T5a renamed the byte-data form to `(bytes ...)`; T5b camelCased everything; T5c reintroduces `data` as a top-level form for declaring tagged sum types. The keyword now means what `data` means in fungal: a type whose values are tuples of (tag, fields...) tagged by variant.

The Token type — eight variants covering paren-likes, integers, strings, identifiers, and end-of-input — is the dogfood. The hand-rolled `tagT*` defns and `tok*` constructors/accessors are gone, replaced by a single `(data Token ...)` declaration that the compiler desugars into the same set of defns automatically.

> **Status:** frozen.

## What's in the form

```
(data <Name>
  (<V0> (<f01> <t01>) (<f02> <t02>) ...)
  (<V1>)
  (<V2> (<f21> <t21>) ...))
```

The top-level form declares a type `<Name>` with N variants, each of which has zero or more typed fields. Names obey one rule: variant names must start with an uppercase ASCII letter (PascalCase). The lexer is case-permissive; the rule is enforced where it's load-bearing, in the elab.

For each variant, the desugarer synthesizes:

- A **tag accessor** `tag<Vi>` returning the variant's index in declaration order.
- A **constructor** `<vi>` (variant name with first letter lowercased) that takes the field list and returns a tuple `(tag, f1, f2, ...)`.
- A **per-field accessor** `<vi><Fname>` (variant name lowercased + field name uppercased + appended) for each field, returning the field at slot `<i+1>` (slot 0 is the tag).

So `(data Token (TInt (line i64) (col i64) (value i64)) ...)` synthesizes:
- `tagTInt () i64` — returns 4 (TInt is variant index 4)
- `tInt ((line i64) (col i64) (value i64)) i64` — returns `(tuple (tagTInt) line col value)`
- `tIntLine ((v i64)) i64` — returns `(getField v 1)`
- `tIntCol  ((v i64)) i64` — returns `(getField v 2)`
- `tIntValue ((v i64)) i64` — returns `(getField v 3)`

The accessor name carries the variant identity (`tIntValue` is unambiguously "value field of TInt"). This is type information that hand-rolled aliased accessors (e.g. T5b's `tokStrPtr` = "slot 3 of TString or TIdent") were leaking. A future T9+ type checker can use `tIntValue` safely; it cannot do the same with `tokStrPtr` without recovering the variant from context. **Generating per-field accessors at T5c is the load-bearing decision** — it earns its keep at T9+ even if the LOC at T5c is worse than the hand-rolled form.

See `PROPOSAL.md` for the full design rationale, the §3 trade-off discussion, and the audit findings that shaped the implementation.

## Why a separate tier (and an introducer at that)

T5c introduces a new top-level keyword. T5b cannot parse `(data Foo ...)` — `data` is unknown to T5b's `collectHeaderGo`. That makes T5c structurally an introducer tier even though the desugaring is purely a Surface-level rewrite (no new core or IR shape). The bootstrap-bridge pattern is the same as T5a/T5b's: a one-shot intermediate that recognizes `data` and runs the desugarer, used once to compile T5c's source from T5b's binary.

Per the tier-per-feature contract (DESIGN.md §2 invariant 1), T5c introduces the form and dogfoods one type. T6 is the bulk dogfood that converts the rest of T5c's hand-rolled types (Surface, Term, FnSig, FnEntry, DataEntry, DefnEntry, Unit, CallConv, CoreType) using `(data ...)`.

## Scope

In:

- New top-level form `(data <Name> (<V> <field>...) ...)`. PascalCase enforcement on variant names.
- Pre-pass `expandDataDecls` between `parseUnit` and `elaborate` that walks the form list and replaces each `(data ...)` with synthesized `(defn ...)` Surface nodes.
- Synthesizer subroutines for tag accessors, constructors, and per-field accessors. Name composition (`tagPrefix`, case toggle, `bufPushFirstLower`, `bufPushFirstUpper`).
- Token dogfood: `(data Token (TLParen ...) (TRParen ...) (TLBracket ...) (TRBracket ...) (TInt ...) (TString ...) (TIdent ...) (TEof ...))`. Replaces 19 hand-rolled defns.
- 29 call sites in the lexer and parser rewritten to use synthesized constructor and accessor names. Universal field reads (`tokTag`, `tokLine`, `tokCol`) inlined as `(getField t 0/1/2)` because no shared accessor is synthesized; per-variant fields use the variant-specific accessor where the variant is statically known.

Out:

- Bulk conversion of Surface, Term, FnSig, FnEntry, DataEntry, DefnEntry, Unit, CallConv, CoreType. T6.
- Match expressions over `(data ...)` types. T7 territory.
- Type-checking. T9+.
- Type parameters and per-variant return-type annotations.
- Generic `getTagOf` accessor (existing per-type `sTag`/`termTag` etc. work for now; T6 will likely subsume them).

Carry-forwards still deferred to the post-T5c polish commit:

- `errPrefix "tier1: \0"`, `errNoInput`, the file-header comment.
- `errEdataArity`, `errGetfieldAr`, `errAddrofAr` mention old kebab surface in their text.
- The latent `parseOneParam` parameter-validation gap that lets `(x noreturn)` pass parse and elab; surfaces at the assembler stage as "expected parameter type".
- The `(tuple ...)` runtime dependency on `(extern "malloc" ((size i64)) ptr)` — DESIGN.md §6 doesn't disclose it. Decide between documenting and emitting a clearer error.
- Tooling commit author email, freeze-gate.sh:98 exit-code capture pattern.

## Bootstrap

T5b's elaborator does not recognize `data` as a top-level keyword, so it cannot parse T5c's source. The bridge is T5b's compiler with the same additions T5c's source has — `kwData`, the synthesizer block, and the `expandDataDecls` wiring — but with the bridge's own source still in T5b's surface (no `(data ...)` declarations), so T5b.A can compile it.

```
talma_tier5c/
├── PROPOSAL.md                  # design rationale, audit findings
├── bootstrap/compiler.talma     # T5b source + (data ...) desugarer
├── src/compiler.talma           # T5c source: T5b + desugarer + Token dogfood
├── frozen.clif
├── README.md
└── test/golden/
```

Build sequence:

```sh
ASM=../assembler/target/release/talma_assembler

# 1. Build T5b.A from T5b frozen.clif.
$ASM ../talma_tier5b/frozen.clif /tmp/t5bA.o
cc -o /tmp/t5bA /tmp/t5bA.o

# 2. T5b.A compiles the bridge source. The bridge implements (data ...).
/tmp/t5bA < bootstrap/compiler.talma > /tmp/bridge.clif
$ASM /tmp/bridge.clif /tmp/bridge.o
cc -o /tmp/bridge-bin /tmp/bridge.o

# 3. Bridge compiles T5c's source (which contains a (data Token ...) decl).
/tmp/bridge-bin < src/compiler.talma > /tmp/t5c.clif
# Save as frozen.clif; the tier is self-sufficient from here.

# 4. Self-hosting check (also what tools/freeze-gate.sh 5c does):
$ASM /tmp/t5c.clif /tmp/t5cA.o
cc -o /tmp/t5cA /tmp/t5cA.o
/tmp/t5cA < src/compiler.talma > /tmp/t5c.B.clif
cmp /tmp/t5c.clif /tmp/t5c.B.clif       # T5c fixed-point
```

The bridge runs once. Once `frozen.clif` exists, the tier compiles its own source byte-identically without the bridge.

## Synthesizer placement

The desugaring is a pre-pass `expandDataDecls` over the parsed form list, run between `parseUnit` and `elaborate`. The pass walks the form list, replaces each `(data ...)` form with its sequence of synthesized `(defn ...)` Surface nodes, and returns a new form list. Both elab passes (signature collection in pass 1, body elaboration in pass 2) walk the expanded list with no further changes.

The natural-fit alternative would have been expanding inside `collectHeaderGo`, but `elaboratePass2` walks the original `forms` list independently looking for `kwDefn`. Side-channel coupling would have been required. The pre-pass also literally implements the proposal's "pure Surface-level rewrite" claim — one function takes parsed forms in, returns parsed forms out.

The synthesizer constructs Surface nodes via the existing `slist`, `sident`, `sint` constructors plus the `listNew` / `listPush` / `listData` / `listLen` accumulator pattern from `parseListGo`. No new construction path, no new Term shape.

## Freeze gate

`tools/freeze-gate.sh 5c` automates the post-freeze verification:

1. Build T5c.A from `frozen.clif`.
2. T5c.A self-emit on `src/compiler.talma` equals `frozen.clif`.
3. Build T5c.B from T5c.A's self-emit; T5c.B self-emit equals T5c.A's (stronger fixed-point).
4. `factorial.talma` compiles, runs, exits 120.
5. `hello.talma` compiles, runs, prints "hello, world\n", exits 0.

## Dogfooding

T5c's feature is the `(data ...)` form; the dogfood is the Token type. The hand-rolled 19 defns (8 tag accessors + 5 constructors including `tokParenLike` + 6 accessors) are replaced by one `(data Token ...)` declaration. The desugarer synthesizes 37 defns from it (8 tag accessors + 8 per-variant constructors + 21 per-field accessors), and 29 call sites in the lexer and parser are rewritten to use the new names.

Net source-LOC at the dogfood site is roughly -6 lines. The synthesized expansion is transparent to readers of `src/compiler.talma`; it shows up only as the .clif size growing (T5b: 232579 bytes; T5c: 257034 bytes — ~25kb of synthesized defn text). Subsequent tiers (T6+) will widen this trade-off across all the hand-rolled types and is the right place to evaluate whether some types want hand-written aliases preserved alongside.

The trade-off is intentional. `tStringPtr` carries variant identity in its name; `tokStrPtr` did not. The information density goes up at the cost of LOC, which earns its keep when T9+ adds type checking.
