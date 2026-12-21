# talma_tier9 — basic type checker (first tier of the type-system arc)

T9 is the first tier of the type-system arc per DESIGN.md §13. It
introduces a basic type checker that walks every defn body validating
declared annotations: call argument types, return types, if-branch
agreement, switch-scrutinee types, and per-builtin operand and result
types. Together with a paired surface extension allowing variant-type
names from `(data ...)` declarations as parameter and field types, T9
establishes the type-tracking infrastructure the rest of the type-
system arc builds on.

> **Status:** frozen.

See `PROPOSAL.md` for the audit-of-record. This README is the
architectural summary for readers walking the chain.

## What landed

Six deliberate moves, in dependency order:

1. **`(data CoreType ...)`** declared at the top level. Sixteen
   variants covering Fungal's eventual primitive vocabulary
   (Byte/Short/Int/Long, the unsigned siblings, Float/Double, the
   misc primitives Boolean/Char/String/Unit, and the Talma-specific
   Ptr/Noreturn). Hand-rolled `tyI8`/`tyI32`/`tyI64`/`tyPtr`/
   `tyNoreturn` defns from T8 are deleted; the synthesizer regenerates
   tag accessors and zero-arg constructors from the data declaration.

2. **`(data Type ...)`** — the type checker's internal type
   representation. Three variants: `(Prim (kind i64))`,
   `(DataType (np i64) (nl i64))`, `(FnType (params i64) (nParams
   i64) (ret i64))`. `Prim` wraps a CoreType heap value. `DataType`
   identifies a named `(data ...)` type by its declaration-name
   slice. `FnType` is declared but unused at T9 (signatures live
   in the existing `FnSig` slot during type checking).

3. **`parseType` rename and extension**. `parseCoretype` becomes
   `parseType`; it now consults the variant table built during
   `(data ...)` desugaring and returns `(DataType np nl)` when the
   identifier names a parent type registered in `vt`. Threaded through
   parser/elaborator pass-1 (~9 functions widened to take `vt`).

4. **`(data Unit ...)` → `(data Program ...)`** rename. The
   compilation-unit type collided with `Unit` in CoreType's
   vocabulary; renamed to `Program` to free `Unit` permanently for
   its primitive-type meaning. Touched ~30 sites (`unitFns`/
   `unitData`/`unitDefns` → `programFns`/etc.; `emitUnit` →
   `emitProgram`; local `unit` parameters → `prog`).

5. **`cwTy` dogfood**. The renderer that converts a CoreType to
   surface text (`i8`/`i32`/`i64`/`ptr`/`noreturn`) is rewritten
   from a five-arm `(switch ty ...)` on hand-rolled numeric tags to
   a six-arm `(match ty ((Byte) ...) ((Int) ...) ((Long) ...)
   ((Ptr) ...) ((Noreturn) ...) (_ ...))` on the new CoreType. The
   rendered surface text is unchanged (audit fold-in (A) — diagnostics
   stay on the user's surface vocabulary, not the internal CoreType
   names).

6. **`typeCheck` pass** wired between `elaborate` and `emitProgram`
   in `main`. Walks every defn body Term tree:

   | Term | Rule |
   |---|---|
   | `TLitInt` | `(Prim Long)` |
   | `TVar` | tEnv lookup |
   | `TLet` | bind val's type, check body |
   | `TIf` | cond is `(Prim Long)`; branches agree |
   | `TCall` | callee signature lookup; per-position arg types match |
   | `TTailCall` | as TCall plus return-type matches enclosing defn |
   | `TSwitch` | scrutinee is `(Prim Long)`; arms agree with default |
   | `TTuple` | walks elements; returns `(Prim Long)` (escape hatch) |
   | `TGetField` | walks tuple; returns `(Prim Long)` (escape hatch) |
   | `TAddrOf` | `(Prim Ptr)` |
   | `TBuiltin` | per-builtin signature lookup with arity + arg types |

## The i64-as-untyped escape hatch

T8's source declares every variant-typed parameter as `i64`. A strict
type checker would have to reject hundreds of sites — but the source
is morally correct (the elaborator-level variant dispatch works) and
T9 doesn't ship the bulk migration that would retype declarations to
their morally-correct `(t Token)`/`(t Surface)`/etc. shapes.

The migration tool: tEq treats `(Prim Long)` as universal. Any value
unifies with i64, and i64 unifies with anything. This makes T9's
source pass cleanly without weakening the checker's structural rules.

T9b (the bulk migration tier) sweeps `(t i64)` declarations to
their morally-correct types one site at a time. As each declaration
migrates, the escape hatch's load decreases. When no live use
remains, T9b deletes the hatch from `tEq`.

Every site that depends on the hatch carries a comment `; T9 escape
hatch: …` naming the migration target. There are three classes:

- **`TGetField` and `TTuple` results.** Raw tuples are unityped at
  T9 per PROPOSAL §6 path (a). T9b's structural-tuple refinement
  removes this when hand-rolled tuples migrate to `(data ...)`
  declarations.
- **Store-builtin value slots.** `storeI8` declares value as `Byte`;
  the source passes `i64`. The elaborator/emitter ireduces before
  storing. The hatch accepts the wider value here.
- **Existing site declarations.** Every defn that takes `(t i64)`
  for what is morally a `Term` value continues to compile because
  `i64` accepts any value-typed argument.

`grep` for `T9 escape hatch:` to find every site, and check whether
that site's surrounding declaration is morally-typed today
(unmigrated) or genuinely takes any type (migration won't change it).

## What the checker actually rejects

Even with the escape hatch, the checker has real bite on the
following classes of mismatch:

- **Extern call argument width.** Calling `(exit (addrOf X))` is
  rejected because `exit` declares `(code i32)` and `(addrOf X)`
  produces `(Prim Ptr)`. The hatch only covers Long; Ptr-to-Int is
  a real mismatch.
- **Builtin operand types** at non-Long boundaries. `(loadI8 (iadd
  ...))` is rejected because `loadI8` declares its arg as `(Prim
  Ptr)` and `iadd` returns `(Prim Long)`.
- **Tail-call return-type agreement.** A defn declared `i32` whose
  tail call returns `i64` is rejected.
- **If-branch and switch-arm agreement** in result type.
- **Function-call arity.** Already enforced at elab; redundant safety
  net at typecheck time.

The `data Foo`-tagged DataType comparison cases also hold: when a
parameter is declared `(t Token)` (not yet a thing in T9 source but
expressible after Phase B), arguments must be Token-typed. T9b
gradually exercises this.

## Diagnostics

Per PROPOSAL §11 audit refinement (8), diagnostics use **per-defn
position** as the floor: any error inside `defnFoo` reports at
defnFoo's source declaration line/col. A per-call-site Surface-
position thread-through is deferred to a later tier; that refactor
extends Term nodes themselves to carry positions.

Error vocabulary stays on the surface form (`i8`/`i32`/`i64`/`ptr`/
`noreturn`) per audit fold-in (A), not the internal CoreType
constructor names (`Byte`/`Int`/etc.). When the surface-shift arc
lands, both update together.

The eleven new error strings:

```
errTcArgType        "argument type mismatch"
errTcRetType        "return type mismatch"
errTcIfBranch       "if branches differ in type"
errTcCondType       "if condition must be i64"
errTcSwitchScr      "switch scrutinee must be i64"
errTcSwitchArm      "switch arms differ in type"
errTcBuiltinArg     "builtin operand type mismatch"
errTcUnknownData    "addrOf references unknown data symbol"
errTcUnknownFn      "call to unknown function in type checker"
errTcArityMismatch  "arity mismatch (typeCheck)"
errTcEnvLookup      "internal: name not in type env"
```

`errTcUnknownData` is declared but unreachable at T9 — the
elaborator already rejects unknown `(addrOf ...)` names. Kept for
when typeCheck takes ownership of the validation in a later tier.

## What stayed unmigrated at T9

Three classes of work the audit explicitly deferred to T9b or later:

1. **Bulk migration of `(t i64)` declarations.** Every defn taking
   what is morally a Term, Surface, or Token value still declares
   the parameter as `i64`. T9b sweeps these. Estimated ~150 sites
   based on a spot count of the source.
2. **`(data CallConv ...)`**. The hand-rolled `ccTail`/`ccSysv`
   defns at lines 326-327 stay hand-rolled. T9b sweeps them
   alongside the bulk migration.
3. **Hand-rolled tuple refactoring.** ~10-15 hand-rolled tuple sites
   (the readAll/list/buf state shapes) stay tuples. T9b/T10 owns
   the structural-tuple refinement per PROPOSAL §6.

## Bootstrap

Bridge required: T8 cannot parse `(ty CoreType)` as a parameter type.

```
talma_tier9/
├── PROPOSAL.md
├── README.md
├── frozen.clif
├── bootstrap/compiler.talma   (T8 source + T9 additions; identical
│                               content to src/compiler.talma)
├── src/compiler.talma
└── test/golden/
    ├── factorial.talma
    └── hello.talma
```

Build sequence:

```sh
ASM=../assembler/target/release/talma_assembler

# 1. Build T8.A from T8 frozen.clif.
$ASM ../talma_tier8/frozen.clif /tmp/t8A.o
cc -o /tmp/t8A /tmp/t8A.o

# 2. T8.A compiles T9's bootstrap into a working T9 binary.
/tmp/t8A < bootstrap/compiler.talma > /tmp/t9bridge.clif
$ASM /tmp/t9bridge.clif /tmp/t9bridge.o
cc -o /tmp/t9bridge /tmp/t9bridge.o

# 3. T9 bridge compiles src/ to produce the canonical .clif.
/tmp/t9bridge < src/compiler.talma > /tmp/t9.clif

# 4. Self-hosting check (also what tools/freeze-gate.sh 9 does):
$ASM /tmp/t9.clif /tmp/t9A.o; cc -o /tmp/t9A /tmp/t9A.o
/tmp/t9A < src/compiler.talma > /tmp/t9A.self.clif
cmp /tmp/t9.clif /tmp/t9A.self.clif       # T9 fixed-point
```

Bootstrap and src have identical content at T9 freeze. Once
freeze-gate is green, the bridge is throwaway — frozen.clif is the
canonical artifact, and any future build runs T9.A directly from it.

## Freeze gate

`tools/freeze-gate.sh 9` runs the standard six checks:

1. Build T9.A from `frozen.clif`.
2. T9.A self-emit on `src/compiler.talma` equals `frozen.clif`.
3. Build T9.B from T9.A's self-emit.
4. T9.B self-emit equals T9.A's (stronger fixed-point).
5. `factorial.talma` compiles, runs, exits 120.
6. `hello.talma` compiles, runs, prints "hello, world\n", exits 0.

T9 adds no seventh check explicitly — the typeCheck pass is part of
`main`'s normal pipeline, so any rejection surfaces as a non-zero
exit during compile attempts. A failing typeCheck on the source
itself would cause the freeze-gate's "T9.A self-emit" step to fail.

## Size

`frozen.clif`: 321397 bytes (T8 was 285219 — +36178 bytes, +12.7%).
The growth is the new typeCheck infrastructure: the type
representation declarations, the per-builtin signature dispatcher,
the per-Term-variant rules, and the new error strings.

`src/compiler.talma`: 3731 lines (T8 was 3244 — +487 lines net).
The typeCheck pass is the largest single addition since T7's
elabMatch.

Net source diff: ~600 lines added (data CoreType + Type, parseType
extension, vt-threading, typeCheck pass, error strings, README/
PROPOSAL), ~150 lines removed (hand-rolled tag defns; renames
account for most "edits" not "additions").

## Verification

- `tools/check.py talma_tier9/src/compiler.talma` → balanced.
- `tools/freeze-gate.sh 9` → all six checks pass.
- T9.A self-emit equals `frozen.clif` byte-for-byte; T9.B self-emit
  equals T9.A's (stronger fixed-point criterion).
- Factorial smoke test exits 120; hello smoke test prints "hello,
  world" and exits 0.
- Adversarial test: `(exit (addrOf <bytes>))` rejected with
  `tier9: <line>:<col>: argument type mismatch`. Confirms the
  checker has bite at extern boundaries and that position threading
  works.
- T8.A's emit on T9's bootstrap source compiles cleanly (the bridge
  step); T9 bridge's emit on T9 src/ matches T9.A's self-emit.

## Why this matters for the type-system arc

T9 is the first tier where the strong-typing endpoint per invariant 7
of DESIGN.md becomes load-bearing. The basic checker doesn't
cover much of T8's source today because the escape hatch absorbs
most slack — but the infrastructure is what T9b/T10 validates against
as the bulk migration deletes the slack one site at a time. Each
migrated declaration becomes a load-bearing check the moment its
escape-hatch coverage disappears. The infrastructure has to exist
first; that's what this tier ships.

Future arcs build on this. Polymorphism extends `Type` with a
`Variable` variant. Closures extend with `Closure`. Effect rows
extend with row variables. The 3-variant skeleton scales additively
per [[reference-fungal-type-representation]].
