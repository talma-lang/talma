# talma_tier5a — `data` keyword renamed to `bytes`

T5 is split into three sub-tiers because the data-keyword arc has three independent steps that fit the one-feature-per-tier discipline only when split: T5a renames `(data ...)` to `(bytes ...)` to free the keyword; T5b is the kebab-to-camel-case migration; T5c reintroduces `data` with a new meaning (tagged-tuple type declarations).

T5a's contribution is the rename and nothing else. The accepted language is exactly T4's accepted language with one keyword swap: every `(data <name> <bytes>)` top-level form becomes `(bytes <name> <bytes>)`. No surface, parser, elaborator, or emit changes beyond what that rename requires.

> **Status:** frozen.

## Why a separate tier

`data` was always misnamed. The form declares a static block of bytes at a named address; T1 needed it because Talma has no string primitive (DESIGN.md §7.4). Calling it `data` blocks the keyword from carrying its more useful meaning — a tagged-tuple type declaration, which T5c will introduce. Renaming first means T5c can land cleanly without overloading or backward-compat hacks.

The rename is not additive: a T5a binary cannot accept the old keyword, and T4 cannot accept the new one. That makes T5a structurally similar to an introducer tier even though it adds no language feature. The bootstrap-bridge pattern below is required for that reason.

## Scope

In:

- Add `kw-bytes` to the keyword table; rename `kw-data` away.
- Top-level form dispatcher recognizes `(bytes ...)` instead of `(data ...)`.
- All ~176 byte-data declarations in `src/compiler.talma` use the new form.
- The hello smoke test uses the new form.

Out:

- Any new surface or core feature. The grammar in DESIGN.md §7.1 changes only by substituting the keyword.
- `err-prefix`, the file-header comment, and `err-no-input` retain their inherited "tier1" strings. They get cleaned up in a single polish commit between T5c freeze and T6 work, alongside any other carry-forward nits the arc surfaces. T5a, T5b, T5c all run on inherited tier-identity strings.
- Cleanup of unrelated dead code (e.g. `err-no-input` is declared but never referenced).

## Bootstrap

T4 cannot parse T5a's source — `(bytes ...)` is unknown to T4's top-level dispatcher. The bridge is `bootstrap/compiler.talma`: a copy of T4's compiler with two added lines so it accepts both `data` and `bytes` as byte-data top-level forms.

The bootstrap is a real, debuggable artifact. It lives alongside the tier's own source so the directory structure makes the distinction visible:

```
talma_tier5a/
├── bootstrap/compiler.talma    # T4 + kw-bytes patch; one-shot bridge
├── src/compiler.talma          # T5a's compiler, in T5a surface (uses (bytes ...))
├── frozen.clif
└── test/golden/
```

Build sequence:

```sh
ASM=../assembler/target/release/talma_assembler

# 1. Build T4.A from T4 frozen.clif.
$ASM ../talma_tier4/frozen.clif /tmp/t4A.o
cc -o /tmp/t4A /tmp/t4A.o

# 2. T4.A compiles the bootstrap source. The bootstrap accepts (data ...)
#    in its own definition (so T4 can parse it) and accepts both (data ...)
#    and (bytes ...) in the language it compiles.
/tmp/t4A < bootstrap/compiler.talma > /tmp/bootstrap.clif
$ASM /tmp/bootstrap.clif /tmp/bootstrap.o
cc -o /tmp/bootstrap-bin /tmp/bootstrap.o

# 3. Bootstrap binary compiles T5a's real source.
/tmp/bootstrap-bin < src/compiler.talma > /tmp/t5a.clif
# Save as frozen.clif; from here the tier is self-sufficient.

# 4. Self-hosting check (also what tools/freeze-gate.sh 5a does):
$ASM /tmp/t5a.clif /tmp/t5aA.o
cc -o /tmp/t5aA /tmp/t5aA.o
/tmp/t5aA < src/compiler.talma > /tmp/t5a.B.clif
cmp /tmp/t5a.clif /tmp/t5a.B.clif       # T5a fixed-point
```

The bridge runs once. Once `frozen.clif` exists, the tier compiles its own source byte-identically without involving T4 or the bridge again.

## Freeze gate

`tools/freeze-gate.sh 5a` automates the post-freeze verification:

1. Build T5a.A from `frozen.clif`.
2. T5a.A self-emit on `src/compiler.talma` equals `frozen.clif`.
3. Build T5a.B from T5a.A's self-emit; T5a.B self-emit equals T5a.A's (stronger fixed-point).
4. `factorial.talma` compiles, runs, exits 120.
5. `hello.talma` compiles, runs, prints "hello, world\n", exits 0.

## Dogfooding

The dogfood claim mirrors T2's: T5a's feature is a keyword rename, and `src/compiler.talma` is rewritten end-to-end to use it. Every byte-data declaration in the tier's compiler — 176 sites — uses the new form. By construction, the tier's compiler exhaustively dogfoods what the tier introduces.

When `freeze-gate.sh 5a` is green and the README is in this state, tag `tier5a-frozen`.
