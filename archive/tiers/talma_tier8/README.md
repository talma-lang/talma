# talma_tier8 — bulk `(match ...)` dogfood

T8 introduces nothing new. It exercises T7's `(match ...)` form on the
six remaining variant-tag dispatch sites in the compiler. The language
T8 accepts is identical to T7's; T7's binary already parses
`(match ...)`, so T8 has no bridge.

> **Status:** frozen.

## What landed

Six switch-on-variant-tag sites in T7's source rewritten as `(match
<scrutinee> ...)`:

| Site | Scrutinee | T7 dispatch | T8 dispatch |
|---|---|---|---|
| `parseExpr` | Token (8 variants) | helper `parseExprGo` with `(switch tag ...)` | inlined `(match t ...)` |
| `parseListGo` | Token (3 + default) | `(switch (getField t 0) ...)` | `(match t ...)` |
| `parseByteListGo` | Token (4 + default) | `(switch (getField t 0) ...)` | `(match t ...)` |
| `elabExpr` | Surface (4 + default) | `(switch (sTag s) ...)` | `(match s ...)` |
| `emitValue` | Term (11 + default) | `(switch (termTag t) ...)` | `(match t ...)` |
| `emitTail` | Term (5 + leaf-default) | `(switch (termTag t) ...)` | `(match t ...)` |

All six rewrites preserve byte-identical compilation behaviour on the
smoke tests and on the compiler's own source (the freeze-gate fixed-
point check holds).

## What stayed switch

Three categories of switch site stayed as `switch`:

- **`lexOneGo`**: dispatches on a raw byte value from the source
  buffer. There is no `(data ...)` type backing the bytes.
- **`cwTy`**: dispatches on a CoreType integer tag (`tyI8`/`tyI32`/
  `tyI64`/`tyPtr`/`tyNoreturn`). CoreType is hand-rolled integer
  constants, not a `(data ...)` type at this tier.
- **`lk`/`sk` switches**: dispatch on raw integer kind codes (1 = i8,
  2 = i32, 3 = i64, 4 = ptr) chosen by an earlier resolver step. Same
  shape as `cwTy`.

Each of these becomes a candidate only if a future tier earns
`(data CoreType ...)` and `(data LoadKind ...)` etc. T8 doesn't.

## Helper inline-vs-keep: the "size, not site count" rule

T7's `collectRefs` rewrite inlined five 1-3 line helpers because each
was a small fold. T8's `emitValue` rewrite **kept** most of its
helpers because they're 5-22 LOC of CodeWriter threading; inlining
would push individual match arms past 20 lines and bury the dispatch
structure.

The rule is **"size, not site count"**: large helpers stay separate,
small ones inline. T8 inlined two:

- `emitLitint` (single line `(cwiIconst cw value)`) — folded into the
  TLitInt arm.
- `emitGetfield` (two lines reading `tup` and `idx` then calling
  `cwiLoadOff`) — folded into the TGetField arm with the binders
  named.

T8 also folded `parseExprGo` into `parseExpr` because the helper
existed only because the original switch needed `tag` as a separately
let-bound parameter; the match form reads tag internally, so the
two-function shape no longer earned its keep. Surface symmetry with
`parseListGo`/`parseByteListGo` doesn't apply because those helpers
recurse with state (which `parseExpr` doesn't).

## `termTag` deletion

After T8, `termTag` is unreferenced — both call sites (the `emitValue`
and `emitTail` switches) are gone. T8 deletes the defn. `sTag` stays
because it has 28 non-match guard-style call sites in the parser,
elaborator, and `(data ...)` expander; those are unaffected by T8.

The asymmetry between `sTag` (kept) and `termTag` (deleted) reflects
T6's universal-alias rule: keep the alias when the slot's *meaning* is
variant-independent across many call sites. After T8, `sTag` has many
guard-style users; `termTag` has none.

## Four flavors of `_` arm

The mandatory `_` default arm rule (T7 §2b) takes four shapes across
the six rewrites, each driven by the existing semantics:

- **No-op safe** (precedent: T7's `collectRefs`): the body is the
  identity-on-accumulator shape. Used at no T8 site (no fold-style
  sites in scope).
- **Forward to existing default body**: `elabExpr`'s `_` calls
  `elabForm` because the existing switch's default was already that.
- **Sentinel-position trap**: `parseExpr`'s `_` calls `(lexDie 0 0
  ...)` — runtime-unreachable, sentinel position because there's no
  scrutinee position to draw from inside the unreached arm. Same
  shape as T7's `elabMatchArms` errMissingDefault fallback.
- **Real-position trap**: `parseByteListGo`'s `_` reads `(getField t
  1) (getField t 2)` because the variant is unknown but Token's slot-
  1/slot-2 layout is uniform across every variant the `_` catches
  (TLParen, TLBracket, TString, TIdent in this position). Safe by
  the data-layout invariant.

`emitValue`'s `_` arm is structurally unreachable but distinct from
its TTailCall arm (which is an elaborator-bug guard). Both have body
`(tuple (cwcTrap cw) 0)` but mean different things; source comments
distinguish the two so a reader doesn't think they're redundant.

`emitTail`'s `_` arm is the cleanest illustration of the mandate
paying off: six leaf shapes (TLitInt, TVar, TTuple, TGetField,
TAddrOf, TBuiltin) collapse into one `_` arm that delegates to
`emitTailLeaf` — instead of enumerating six identical delegations
explicitly. This is the kind of pattern the T7 mandate was designed
to enable.

## `parseByteListGo` `_` arm reads raw `getField`

This is the only site in the bulk dogfood that retains a raw
`(getField t 1) (getField t 2)` read on a Token value. The reason is
that the `_` pattern can't bind across multiple variants, but the
diagnostic needs line/col. Token's slot-1/slot-2 layout is uniform
(every variant has line/col there by design), so the reads are safe;
the only loss is that the read isn't variant-tagged at the source
level.

A future tier could add `tokLine`/`tokCol` universal aliases
(mirroring `sLine`/`sCol` for Surface) if this site or a similar one
becomes load-bearing for another reason. T8 doesn't.

## Scope

In:

- Six switch-to-match rewrites at the sites listed above.
- `parseExprGo` deletion (folded into `parseExpr`).
- `emitLitint` and `emitGetfield` inlining.
- `termTag` deletion.

Out:

- `lexOneGo` byte-switch, `cwTy` CoreType-switch, `lk`/`sk` integer-
  switches: not backed by `(data ...)` types at T8.
- Inlining the kept emit helpers (`emitValueLet`/`If`/`Switch`,
  `emitCallValue`, `emitTuple`, `emitAddrof`, `emitBuiltin`, the
  emitTail family): possible refactor for a future tier.
- Match-form features (nested patterns, or-patterns, guards, literal
  patterns, exhaustiveness): T9+ as established in T7's PROPOSAL.

## Bootstrap

No bridge. T7's binary already parses `(match ...)`, so T8 builds
directly:

```
talma_tier8/
├── PROPOSAL.md
├── README.md
├── frozen.clif
├── src/compiler.talma
└── test/golden/
    ├── factorial.talma
    └── hello.talma
```

Build sequence:

```sh
ASM=../assembler/target/release/talma_assembler

# 1. Build T7.A from T7 frozen.clif.
$ASM ../talma_tier7/frozen.clif /tmp/t7A.o
cc -o /tmp/t7A /tmp/t7A.o

# 2. T7.A compiles T8's source directly.
/tmp/t7A < src/compiler.talma > /tmp/t8.clif

# 3. Self-hosting check (also what tools/freeze-gate.sh 8 does):
$ASM /tmp/t8.clif /tmp/t8A.o; cc -o /tmp/t8A /tmp/t8A.o
/tmp/t8A < src/compiler.talma > /tmp/t8A.self.clif
cmp /tmp/t8.clif /tmp/t8A.self.clif       # T8 fixed-point
```

This is the second tier whose bootstrap path contains no bridge —
T6 was the first (after the `(data ...)` introducer at T5c). T8 just
uses the form T7 introduced.

## Freeze gate

`tools/freeze-gate.sh 8` runs the standard six checks:

1. Build T8.A from `frozen.clif`.
2. T8.A self-emit on `src/compiler.talma` equals `frozen.clif`.
3. Build T8.B from T8.A's self-emit.
4. T8.B self-emit equals T8.A's (stronger fixed-point).
5. `factorial.talma` compiles, runs, exits 120.
6. `hello.talma` compiles, runs, prints "hello, world\n", exits 0.

## Size

`frozen.clif`: 285219 bytes (T7 was 286402 — incidental **shrink** of
1183 bytes). Match-lowered switch chains are slightly more compact in
.clif than the explicit hand-rolled switches they replaced, even
counting the new TLet for the gensym'd scrutinee binding. The shrink
is incidental, not a goal — T8's framing matches T5b's
incidental-shrink note.

`src/compiler.talma`: 3244 lines (T7 was 3223 — +21 lines net). The
new comments distinguishing the four `_`-arm flavors and the dual-
trap-arm invariant in `emitValue` account for most of the addition;
the actual rewrite is roughly LOC-neutral.

Net source diff: ~100 lines added, ~100 lines removed (mostly
mechanical at the six sites, plus the helper deletions). 207 lines of
unified diff total.

## Verification

- `tools/check.py talma_tier8/src/compiler.talma` → balanced.
- `tools/freeze-gate.sh 8` → all six checks pass.
- T8.A self-emit equals `frozen.clif` byte-for-byte; T8.B self-emit
  equals T8.A's self-emit (the stronger fixed-point criterion).
- Factorial smoke test exits 120; hello smoke test prints "hello,
  world" and exits 0.
- One-iteration convergence: T7.A's emit on T8 source equals T8.A's
  self-emit on the same source on the first build, no extra round
  needed.
