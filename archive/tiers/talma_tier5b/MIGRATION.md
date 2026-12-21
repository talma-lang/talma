# T5b migration table — kebab-case to camelCase

This document describes the T5b sweep. It is staged in the tier directory because the rationale and the judgment calls are durable artifacts: T5c, T5+ readers will need the rule and the override list, not just the diff.

## Scope

T5b is a source-level convention migration. T5a's lexer accepts both kebab and camelCase identifiers (`is-ident-start` matches `[a-zA-Z_]`, `is-ident-char` adds `[0-9-]`), so the lexer is permissive in both directions; T5c stays equally permissive. The convention is enforced by reviewer discipline, not by the lexer.

The lexer's permissiveness alone is not enough to let T5a.A compile T5b's source directly. T5a's elaborator dispatches keywords and builtins by `slice-eq-cstr` against the kebab data symbols (`kw-getfield` → `"get-field"`, `bi-icmp-eq` → `"icmp-eq"`, etc.). When T5b's source uses `(getField ...)`, T5a.A treats it as a function call to a function named `getField`, which doesn't exist, and dies with "unknown function." A bootstrap bridge is required for the same structural reason as T5a's: an introducer-shape transition, even though no language feature is added.

The sweep changes:
- All function, parameter, let-binding, and data-symbol names in `src/compiler.talma` from kebab-case to camelCase.
- The string contents of `kw-*` and `bi-*` constants — the surface keyword/builtin names the parser/elaborator looks up — to camelCase. So `(bytes biIcmpEq "icmpEq\0")`. Surface programs use `icmpEq`, not `icmp-eq`.
- The `cl-*` string contents do NOT change. They are Cranelift IR mnemonics (`iadd`, `icmp`, `load.i64`, etc.) which are external text format, not a Talma convention.
- The `op-*-cstr` mapping functions (`op-binary-cstr`, `op-icmp-cstr`, `op-load-kind`, `op-store-kind`) require no logic change — they map the renamed `bi-*` constants to the unchanged `cl-*` constants.
- Golden tests update their builtin/keyword usages to the new surface names.

The sweep does NOT change:
- Cranelift mnemonic strings (the `cl-*` data block contents) — these are the text that goes into emitted .clif and is consumed by Cranelift, not Talma.
- File-header comment, `err-prefix`, `err-no-input` — same carry-forward rule as T5a.
- Frozen tiers (T1–T5a). They stay in their original kebab form per the immutability invariant.

## The mechanical rule

Hyphen is the only word boundary. For each kebab identifier:

1. Split on `-`.
2. The first segment is lowercased as-is.
3. Each subsequent segment has its first character uppercased; the rest of the segment is unchanged.
4. Digits do NOT introduce a word boundary within a segment. `i32` stays a single segment.

Examples:

| kebab | camelCase |
|---|---|
| `addr-of` | `addrOf` |
| `parse-list-go` | `parseListGo` |
| `bi-icmp-eq` | `biIcmpEq` |
| `cl-load-i32-sp` | `clLoadI32Sp` |
| `ty-i8-name` | `tyI8Name` |
| `ls-skip-line-comment` | `lsSkipLineComment` |

This matches fungal's lowerCamelCase convention (see `mycelium/src/Compiler/Driver.fungal`: `compileModule`, `buildSymbolTable`, `parseModule`).

## Builtin/keyword string contents — surface vs Cranelift mnemonic split

The compiler holds two parallel constant tables for arithmetic/comparison/memory ops:

- `bi-*` — Talma surface names. T5b: `"icmp-eq\0"` → `"icmpEq\0"`, `"load-i8\0"` → `"loadI8\0"`, `"extern-data\0"` → `"externData\0"`. These are what user programs write.
- `cl-*` — Cranelift IR mnemonics. T5b: unchanged. `"icmp eq"`, `"load.i64"`, `"iadd"` are Cranelift's text format.

The two tables have always been distinct; T5a/earlier just happened to use the same casing for both because the surface convention matched Cranelift's. T5b breaks that coincidence cleanly: the surface and the IR are now visibly different artifacts.

| `bi-*` constant rename (identifier) | `bi-*` string content (surface name) | `cl-*` constant (Cranelift mnemonic, UNCHANGED) |
|---|---|---|
| `bi-iadd` → `biIadd` | `"iadd\0"` (no change; one segment) | `"iadd\0"` |
| `bi-icmp-eq` → `biIcmpEq` | `"icmp-eq\0"` → `"icmpEq\0"` | `"eq"` (cl-cmp-eq → clCmpEq, content unchanged) |
| `bi-load-i8` → `biLoadI8` | `"load-i8\0"` → `"loadI8\0"` | `"load.i8"` (cl-load-i8-sp → clLoadI8Sp, content unchanged) |
| `bi-store-ptr` → `biStorePtr` | `"store-ptr\0"` → `"storePtr\0"` | `"store"` (no change) |

Keywords:

| identifier | string content |
|---|---|
| `kw-extern` → `kwExtern` | `"extern\0"` (one segment) |
| `kw-extern-d` → `kwExternD` | `"extern-data\0"` → `"externData\0"` |
| `kw-bytes` → `kwBytes` | `"bytes\0"` |
| `kw-defn` → `kwDefn` | `"defn\0"` |
| `kw-let` → `kwLet` | `"let\0"` |
| `kw-if` → `kwIf` | `"if\0"` |
| `kw-switch` → `kwSwitch` | `"switch\0"` |
| `kw-tuple` → `kwTuple` | `"tuple\0"` |
| `kw-getfield` → `kwGetfield` | `"get-field\0"` → `"getField\0"` |
| `kw-addrof` → `kwAddrof` | `"addr-of\0"` → `"addrOf\0"` |
| `kw-main` → `kwMain` | `"main\0"` |

## Judgment calls

The mechanical rule produces awkward output for one identifier family: tag accessors. The kebab form encodes a "tag-then-tagged-prefix-then-name" structure that a single hyphen can't separate.

### Tag accessors: tag-t* and tag-s*

The current source has three tag families:

- Token tags (lines 203-210): `tag-tlparen` … `tag-teof` — the `t` stands for Token.
- Surface tags (lines 213-217): `tag-sint` … `tag-slist` — the `s` stands for Surface.
- Term tags (lines 220-230): `tag-tlitint` … `tag-tbuiltin` — the `t` stands for Term.

The corresponding string-name constants (used for printing in stage-B token dump and surface-name table) already use the conventional capitalization:

| tag accessor (identifier) | corresponding string constant content |
|---|---|
| `tag-tlparen` | `"TLParen "` (in `name-lparen`) |
| `tag-tlitint` | (no string; term tags are not printed) |
| `tag-sint` | `"SInt "` (in `sname-int`) |

The mechanical rule gives `tagTlparen`, `tagTlitint`, `tagSint` — which loses the printed-form parallel. **Override**: hand-camelize these to match the printed form.

| kebab | mechanical | overridden (chosen) |
|---|---|---|
| `tag-tlparen` | `tagTlparen` | `tagTLParen` |
| `tag-trparen` | `tagTrparen` | `tagTRParen` |
| `tag-tlbracket` | `tagTlbracket` | `tagTLBracket` |
| `tag-trbracket` | `tagTrbracket` | `tagTRBracket` |
| `tag-tint` | `tagTint` | `tagTInt` |
| `tag-tstring` | `tagTstring` | `tagTString` |
| `tag-tident` | `tagTident` | `tagTIdent` |
| `tag-teof` | `tagTeof` | `tagTEof` |
| `tag-sint` | `tagSint` | `tagSInt` |
| `tag-sident` | `tagSident` | `tagSIdent` |
| `tag-sstring` | `tagSstring` | `tagSString` |
| `tag-sbytelist` | `tagSbytelist` | `tagSByteList` |
| `tag-slist` | `tagSlist` | `tagSList` |
| `tag-tlitint` | `tagTlitint` | `tagTLitInt` |
| `tag-tvar` | `tagTvar` | `tagTVar` |
| `tag-tlet` | `tagTlet` | `tagTLet` |
| `tag-tif` | `tagTif` | `tagTIf` |
| `tag-tcall` | `tagTcall` | `tagTCall` |
| `tag-ttailcall` | `tagTtailcall` | `tagTTailCall` |
| `tag-tswitch` | `tagTswitch` | `tagTSwitch` |
| `tag-ttuple` | `tagTtuple` | `tagTTuple` |
| `tag-tgetfield` | `tagTgetfield` | `tagTGetField` |
| `tag-taddrof` | `tagTaddrof` | `tagTAddrOf` |
| `tag-tbuiltin` | `tagTbuiltin` | `tagTBuiltin` |

T5c will introduce PascalCase variant names (`TLParen`, `SInt`, `TLitInt`, etc.) as type-declared variants. These overrides position T5b's identifiers to read naturally with that future syntax — `(get-tag-of Term TLitInt)` against an accessor `tagTLitInt` reads cleanly; `tagTlitint` would not.

### Term-tag short accessors: t-*

`t-litint`, `t-call`, `t-tailcall`, `t-getfield`, `t-addrof`, etc. are getter-style accessors over Term values that mirror `tag-t*`. Apply the same override:

| kebab | overridden |
|---|---|
| `t-litint` | `tLitInt` |
| `t-var` | `tVar` |
| `t-let` | `tLet` |
| `t-if` | `tIf` |
| `t-call` | `tCall` |
| `t-tailcall` | `tTailCall` |
| `t-switch` | `tSwitch` |
| `t-tuple` | `tTuple` |
| `t-getfield` | `tGetField` |
| `t-addrof` | `tAddrOf` |
| `t-builtin` | `tBuiltin` |

(`t-builtin` is two segments and the mechanical rule gives `tBuiltin` already; listed for completeness.)

### sname-* string-name constants

`sname-int` → `snameInt`, `sname-bytelist` → `snameByteList` (override), `sname-list` → `snameList`. The override matches the printed-form content `"SByteList "` and the corresponding `tagSByteList` accessor.

| kebab | mechanical | chosen |
|---|---|---|
| `sname-int` | `snameInt` | `snameInt` |
| `sname-ident` | `snameIdent` | `snameIdent` |
| `sname-string` | `snameString` | `snameString` |
| `sname-bytelist` | `snameBytelist` | `snameByteList` (override) |
| `sname-list` | `snameList` | `snameList` |

### Token-name string constants name-*

| kebab | mechanical | chosen |
|---|---|---|
| `name-lparen` | `nameLparen` | `nameLParen` (override) |
| `name-rparen` | `nameRparen` | `nameRParen` (override) |
| `name-lbracket` | `nameLbracket` | `nameLBracket` (override) |
| `name-rbracket` | `nameRbracket` | `nameRBracket` (override) |
| `name-int` | `nameInt` | `nameInt` |
| `name-string` | `nameString` | `nameString` |
| `name-ident` | `nameIdent` | `nameIdent` |
| `name-eof` | `nameEof` | `nameEof` |

### `cw-*` codewriter accessors — single-letter prefix

The mechanical rule already handles these cleanly: `cw-fresh-v` → `cwFreshV`, `cw-bid` → `cwBid`. No override.

### `cwi-*` instruction emitters — three-letter prefix

`cwi-iconst` → `cwiIconst`, `cwi-binop` → `cwiBinop`, `cwi-load-off` → `cwiLoadOff`. These are functions emitting Cranelift instructions with names like `iconst`, `binop`, etc. The leading `cwi` prefix is an acronym ("CodeWriter Instruction"). Mechanical output is consistent with fungal's lowerCamelCase-with-acronym-as-segment convention. No override.

### Two-letter prefixes (bi, cl, kw, ls, ty, fn, de, fe, dn, pp, pn, p)

All become two-letter lowercase prefixes followed by a capitalized segment: `biIadd`, `clCmpEq`, `kwExtern`, `lsSrc`, `tyPtr`, `fnTbl`, `deBl`, `feSig`, `dnNp`, `ppNext`. No override needed.

## Total impact

- 452 distinct kebab identifiers in T5a's source.
- ~30 of those receive overrides (tag-t*, tag-s*, t-*, plus a handful of sname-*/name-* compound-acronym sites).
- The remaining ~420 follow the mechanical rule.
- Plus: ~35 string-content changes inside `kw-*` and `bi-*` data declarations.
- LOC budget: well under 500 (the rename touches many lines but the tree structure is unchanged).

## Application

A Python script applies the substitution in one pass:

1. Build the rename map: mechanical rule for all 452 identifiers, then merge in the override list above.
2. Walk `compiler.talma` token-by-token (mirroring T1's lexer). For each identifier token, look up in the rename map; emit the camelCase form if present.
3. Separately update the string contents of `kw-*` and `bi-*` constants per the table above.
4. Verify with `tools/check.py`. Verify the byte-for-byte token-tree shape is preserved (same number of tokens, same nesting, only identifier and selected string contents differ).

The script is `tools/t5b-sweep.py` (added in the T5b commit so the transformation is reproducible from the T5a frozen state).

## Bootstrap bridge

`talma_tier5b/bootstrap/compiler.talma` is T5a's compiler with parallel data symbols and dispatch arms added for the 17 multi-segment forms that change under the migration:

- 3 keywords: `kw-extern-d-c`, `kw-getfield-c`, `kw-addrof-c`.
- 6 icmp builtins: `bi-icmp-{eq,ne,lt,le,gt,ge}-c`.
- 4 load builtins: `bi-load-{i8,i32,i64,ptr}-c`.
- 4 store builtins: `bi-store-{i8,i32,i64,ptr}-c`.

Each `-c` symbol holds the camelCase string. Each existing dispatch site in the bridge gains a parallel arm that routes the camelCase variant to the same handler. Single-segment names (`extern`, `defn`, `bytes`, `let`, `if`, `switch`, `tuple`, `iadd` … `iushr`) and type names (`i8`, `i32`, `i64`, `ptr`, `noreturn`) survive the migration unchanged and don't need bridge entries.

The bridge's own source remains in T5a kebab form so T5a.A can parse it. It runs once: T5a.A compiles bridge → bridge binary; bridge binary compiles `src/compiler.talma` → `frozen.clif`. From there the tier self-hosts.
