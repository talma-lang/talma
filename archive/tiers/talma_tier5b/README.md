# talma_tier5b — kebab-case to camelCase migration

T5 is split into three sub-tiers because the data-keyword arc has three independent steps that fit the one-feature-per-tier discipline only when split: T5a renamed the byte-data keyword to free `data` for a new meaning; T5b is the kebab-to-camelCase migration; T5c reintroduces `data` as a tagged-tuple type-declaration form.

T5b is the convention sweep. Every kebab-case identifier in `src/compiler.talma` becomes camelCase. The string contents of surface keyword/builtin constants migrate too (`(bytes biIcmpEq "icmpEq\0")`). Cranelift mnemonic strings (`cl-*` constants holding `"iadd"`, `"icmp eq"`, `"load.i64"`, etc.) stay unchanged: those are external IR text format, not Talma surface.

> **Status:** frozen.

## Why a separate tier

The convention shift was originally bundled as a freeze-boundary cleanup, but at 452 identifier renames plus 17 string-content changes plus a bootstrap bridge it's well over the threshold where "incidental" stops being honest. It's a tier on its own terms. The motivation is alignment with fungal's surface convention (lowerCamelCase for functions and locals, see `mycelium/src/Compiler/Driver.fungal`); doing it now means T5c's PascalCase variant declarations land on a consistent base.

The lexer change is zero — T5a's `is-ident-start` and `is-ident-char` already accepted both kebab and camelCase. T5b is purely a sweep; T5c will also stay permissive on case. The convention is reviewer discipline, not a language constraint.

## Scope

In:

- All ~420 mechanically-camelizable kebab identifiers in `src/compiler.talma`.
- ~30 hand-overridden identifiers (variant accessors like `tag-tlitint` → `tagTLitInt`, where the kebab encoding loses internal acronym structure).
- 17 surface-keyword/builtin string contents: `"icmp-eq\0"` → `"icmpEq\0"`, `"extern-data\0"` → `"externData\0"`, `"load-i8\0"` → `"loadI8\0"`, etc.
- Both golden tests updated to use the new surface names (`icmpEq`, `factGo`, `addrOf`, `externData`, `loadPtr`, `helloMsg`).
- A reproducible sweep script: `tools/t5b-sweep.py`.
- A bootstrap bridge: `bootstrap/compiler.talma`.

Out:

- Any language change. T5b's accepted language is exactly T5a's accepted language (lexer is permissive, elab dispatches against a different string set after the sweep).
- `cl-*` Cranelift mnemonic strings — these are IR external format, not subject to Talma conventions.
- `err-prefix`, the file-header comment, `err-no-input`, and other carry-forward tier-identity strings. Same rule as T5a: they get cleaned up in a single polish commit between T5c freeze and T6 work.
- Cleanup of error-message strings that mention the old kebab keywords (`"(get-field <tuple> ...)"` etc.). These are user-facing spec strings; updating them is a separate pass (also in the post-T5c polish window).
- Frozen tiers (T1–T5a) stay in original kebab form per the immutability invariant.

## Migration table

See `MIGRATION.md` for the complete rule, the override list, and the bootstrap-bridge structure.

## Bootstrap

T5a's elaborator dispatches keywords and builtins by string-comparing tokens against the kebab data symbols (`"get-field"`, `"icmp-eq"`, etc.). T5b's source uses camelCase tokens (`getField`, `icmpEq`), which T5a treats as unknown function names. The bootstrap bridge resolves this:

```
talma_tier5b/
├── bootstrap/compiler.talma    # T5a + 17 parallel kw/bi-*-c entries
├── src/compiler.talma          # T5b's compiler in camelCase
├── frozen.clif
├── MIGRATION.md
└── test/golden/
```

The bridge is T5a's source plus 17 new `-c` data symbols (camelCase strings) plus 17 parallel dispatch arms in `is-builtin`, `collect-header-go`, `elab-form-go`, `op-icmp-cstr`, `op-load-kind`, `op-store-kind`. Each new arm routes the camelCase variant to the same handler the kebab variant already used. Single-segment forms (`extern`, `defn`, `bytes`, `let`, `if`, `switch`, `tuple`, `iadd`, `isub`, etc.) need no bridge entries because they survive the rename unchanged.

Build sequence:

```sh
ASM=../assembler/target/release/talma_assembler

# 1. Build T5a.A from T5a frozen.clif.
$ASM ../talma_tier5a/frozen.clif /tmp/t5aA.o
cc -o /tmp/t5aA /tmp/t5aA.o

# 2. T5a.A compiles the bridge source. The bridge accepts both kebab
#    and camelCase keyword/builtin tokens.
/tmp/t5aA < bootstrap/compiler.talma > /tmp/bridge.clif
$ASM /tmp/bridge.clif /tmp/bridge.o
cc -o /tmp/bridge-bin /tmp/bridge.o

# 3. Bridge compiles T5b's full-camelCase source.
/tmp/bridge-bin < src/compiler.talma > /tmp/t5b.clif
# Save as frozen.clif; from here the tier is self-sufficient.

# 4. Self-hosting check (also what tools/freeze-gate.sh 5b does):
$ASM /tmp/t5b.clif /tmp/t5bA.o
cc -o /tmp/t5bA /tmp/t5bA.o
/tmp/t5bA < src/compiler.talma > /tmp/t5b.B.clif
cmp /tmp/t5b.clif /tmp/t5b.B.clif       # T5b fixed-point
```

The bridge runs once. Once `frozen.clif` exists, the tier compiles its own source byte-identically without the bridge.

## Reproducible sweep

`tools/t5b-sweep.py` applies the kebab-to-camelCase substitution to a `.talma` file. It walks token-by-token (mirroring T1's lexer) so identifiers inside string literals and comments are not touched. The override list is enumerated in the script source, matching `MIGRATION.md`. Re-running the script on T5a's source produces T5b's source bit-for-bit, modulo the 17 kw-*/bi-* string-content changes (which the script also handles).

## Freeze gate

`tools/freeze-gate.sh 5b` automates the post-freeze verification:

1. Build T5b.A from `frozen.clif`.
2. T5b.A self-emit on `src/compiler.talma` equals `frozen.clif`.
3. Build T5b.B from T5b.A's self-emit; T5b.B self-emit equals T5b.A's (stronger fixed-point).
4. `factorial.talma` compiles, runs, exits 120.
5. `hello.talma` compiles, runs, prints "hello, world\n", exits 0.

## Dogfooding

T5b's feature is the convention itself. `src/compiler.talma` is the dogfood: every identifier in the tier's compiler is now camelCase, every surface keyword/builtin lookup uses the new strings. By construction, the tier exhaustively dogfoods its own convention.

The .clif size went from 235326 bytes (T5a) to 232579 bytes (T5b). The shrink is incidental — camelCase identifiers are shorter than their kebab equivalents, which slightly reduces the size of the symbol-table portion of the emitted .clif text.
