# talma_tier7 — `(match ...)` as pattern-match introducer

T7 introduces a top-level expression form `(match <scrutinee> <arm>...)`
that pattern-matches a scrutinee against the variants of a `(data ...)`
type and binds variant fields to names in the arm body. The form is
purely surface — it lowers at elab time to T1's existing `Switch` core
IR node plus field reads through `tGetField`, the same lowering shape
T3's destructuring `let` already uses.

T7 introduces the form and dogfoods one site (`collectRefs` in the
emitter). T8 will sweep the bulk of the existing `(switch (termTag t)
...)` and `(switch (sTag s) ...)` sites in elab and emit.

> **Status:** frozen.

## What's in the form

```
(match <expr>
  ((<VName> <binder>...)  <body>)
  ((<VName>)              <body>)         ; nullary variant
  ...
  (_                       <body>))        ; default arm, mandatory
```

Each arm is `(<pattern> <body>)`. Patterns:

- `(<VName> <binder>...)` — match the named variant; the variant's
  declared field-arity must equal the number of binders. Each binder
  is either an identifier (bound to the field value in the arm body's
  scope) or `_` (ignore the field, no binding).
- `(<VName>)` — nullary variant; equivalent to a 0-binder pattern.
- `_` — default arm, catches any variant not matched above.

**The default `_` arm is mandatory at T7.** Every match expression
must terminate with a `_` arm. This is the option-preserving choice:
the writer states the failure mode explicitly. T9+'s exhaustiveness
pass can later relax this once the variant set is recoverable from a
static type — see `PROPOSAL.md` §1 and §2b for the option-preservation
argument and the worked example.

The mandate applies uniformly, including to single-variant `(data
...)` types where the `_` arm is runtime-unreachable. T7 doesn't know
enough to elide the requirement; T9+ relaxes it uniformly.

## Lowering

`elabMatch` produces, at elab time:

```
TLet __sN <elaborated scrutinee>
  TSwitch (TGetField (TVar __sN) 0)            ; tag = slot 0
    [ (tag0 TLet b0_0 (TGetField (TVar __sN) 1)
         TLet b0_1 (TGetField (TVar __sN) 2)
           <elabbed e0 in extended scope>)
      (tag1 <elabbed e1>)                       ; nullary V1: no binder lets
      ...
    ]
    <elabbed default body>
```

Mirrors `elabDestructureLet`'s gensym-and-thread-fields shape applied
per-arm. The scrutinee is evaluated once and bound to a gensym'd temp;
each arm reads its variant's fields from that temp via `tGetField`.

**Raw `tGetField` rather than synthesized accessor calls.** T6
established that hand-written call sites read `tStringPtr t` rather
than `getField t 3` because the synthesized name carries variant
identity which a future T9+ type-checker can use. T7's lowering is
compiler-generated code, not hand-written — by the time the
elaborator emits `tGetField`, it has already validated the variant
identity at the pattern site (via the variant table). The synthesized
accessor would be a function-call wrapper around the same `getField`,
inlined back to the same shape by Cranelift. T7 emits raw
`tGetField` to match `elabDestructureLet`'s precedent and produce
shorter `.clif`. See `PROPOSAL.md` §2 for the full rationale.

## Variant-name resolution

T6's `expandDataDecls` consumed `(data ...)` forms and replaced them
with synthesized defns, leaving no structured way to look up variant
metadata. T7 extends the pre-pass to also build a **variant table**
(`vTable`) alongside the new form list:

```
expandDataDecls : forms -> (forms', vTable)
```

Each entry is a 6-tuple `(vNp, vNl, tag, arity, tNp, tNl)` capturing
the variant's name slice, declaration-order tag, field arity, and
parent-type name slice. The variant table threads through `elabExpr`
as a sibling parameter alongside `fns` and `data`. Lookup is by
variant name; the parent-type info supports the cross-type pattern
check at match arms.

**Cross-declaration uniqueness check.** The variant table is built
incrementally in `expandDataDecls`; if a variant name is already
present when the pre-pass tries to add a new entry, it dies with
`errDupVariantDecl` positioned at the second `V` identifier (not at
the wrapping `data` keyword and not at the first declaration), so
the diagnostic points at the new code that needs to change.

## Diagnostics

All match-related diagnostics flow through the existing `lexDie`
mechanism (prepend `errPrefix`, write to stderr, exit 1):

| Error | Trigger |
|---|---|
| `errMatchArity` | `(match)` or `(match s)` — fewer than 2 args |
| `errMatchArm` | An arm is not a 2-element SList |
| `errPattern` | Pattern is not `(<VName> ...)` or `_` |
| `errUnknownVariant` | Pattern names a variant absent from `vTable` |
| `errVariantArity` | Pattern arity doesn't match variant's declared arity |
| `errVariantCrossType` | Subsequent arm names a variant from a different `(data ...)` type |
| `errDupBinder` | Same binder name appears twice in one pattern |
| `errMissingDefault` | No `_` arm at end of match (T7 requires one; T9+ may relax once exhaustiveness checking arrives) |
| `errDefaultNotLast` | `_` arm appears before another arm |
| `errDupVariantDecl` | A variant name is reused across two `(data ...)` declarations |

## Dogfood site

`collectRefs` in the emit section (the function that walks a Term
pre-order accumulating fn-ref and data-ref tables for the per-defn
preamble). T6's version dispatched on `(termTag t)` over an 11-arm
switch and farmed each non-trivial variant out to a `collectRefs*`
helper. T7's version is a single `(match t ...)` expression with all
11 variant arms inlined — the helpers `collectRefsLet`,
`collectRefsIf`, `collectRefsSwitch`, `collectRefsCall`,
`collectRefsTuple` go away. `collectRefsCases` and `collectRefsArgs`
stay because they walk lists, not Term values.

The default `_` arm is runtime-unreachable (every Term variant is
enumerated explicitly above), but the T7 mandate applies. The arm's
body is `(tuple fns data)` — the no-op-safe shape under the fold's
invariant, not a `lexDie` or `cwcTrap` (the latter is emitter-only;
`lexDie` is heavier than the unreachable case warrants). See
`PROPOSAL.md` §4.

## Scope

In:

- New top-level expression form `(match <scrutinee> <arm>...)`.
- Mandatory `_` default arm; `errMissingDefault` if absent.
- Variant-name resolution via vTable; cross-type pattern detection.
- Variant-table-build-time uniqueness check across `(data ...)` declarations.
- `collectRefs` dogfood: 11-arm switch becomes a single `(match ...)`,
  helpers `collectRefsLet`/`If`/`Switch`/`Call`/`Tuple` removed.

Out:

- Bulk conversion of existing switch-tag-dispatch sites (`elabExpr`
  Surface dispatch, `emitValue`/`emitTail` Term dispatch, parser Token
  dispatch) — T8.
- Nested patterns. Future tier; would require binders to be patterns themselves.
- Or-patterns, guard clauses, literal patterns, as-patterns. Future tiers.
- Exhaustiveness checking. T9+; needs the type system to know the
  variant set of the scrutinee's static type.
- Refutable patterns in `let` position. T2's `let` shape stays.
- Type-checking the scrutinee against the patterns' parent type. T9+.

## Bootstrap

T6 cannot parse `(match ...)`, so T7 needs a bridge. The bridge is T6
source plus the `kwMatch` keyword, the dispatch arm in `elabFormGo`,
the `elabMatch` implementation, and the `expandDataDecls` extension
that builds the variant table. The bridge's own source uses pre-match
shapes (every existing `switch` site stays untouched in the bridge).

```
talma_tier7/
├── PROPOSAL.md                  # design rationale, audit findings
├── README.md
├── frozen.clif
├── bootstrap/compiler.talma     # T6 source + kwMatch + elabMatch + vTable
├── src/compiler.talma           # T7 source: bootstrap + collectRefs dogfood
└── test/golden/
    ├── factorial.talma
    └── hello.talma
```

Build sequence:

```sh
ASM=../assembler/target/release/talma_assembler

# 1. Build T6.A from T6 frozen.clif.
$ASM ../talma_tier6/frozen.clif /tmp/t6A.o
cc -o /tmp/t6A /tmp/t6A.o

# 2. T6.A compiles the bridge source. Bridge implements (match ...) and vTable.
/tmp/t6A < bootstrap/compiler.talma > /tmp/bridge.clif
$ASM /tmp/bridge.clif /tmp/bridge.o
cc -o /tmp/bridge-bin /tmp/bridge.o

# 3. Bridge compiles T7's source (which uses (match ...) at one site).
/tmp/bridge-bin < src/compiler.talma > /tmp/t7.clif

# 4. Self-hosting check (also what tools/freeze-gate.sh 7 does):
$ASM /tmp/t7.clif /tmp/t7A.o; cc -o /tmp/t7A /tmp/t7A.o
/tmp/t7A < src/compiler.talma > /tmp/t7A.self.clif
cmp /tmp/t7.clif /tmp/t7A.self.clif       # T7 fixed-point
```

The bridge runs once. From `frozen.clif`, the tier compiles its own
source byte-identically without the bridge.

## Freeze gate

`tools/freeze-gate.sh 7` runs the standard six checks:

1. Build T7.A from `frozen.clif`.
2. T7.A self-emit on `src/compiler.talma` equals `frozen.clif`.
3. Build T7.B from T7.A's self-emit.
4. T7.B self-emit equals T7.A's (stronger fixed-point).
5. `factorial.talma` compiles, runs, exits 120.
6. `hello.talma` compiles, runs, prints "hello, world\n", exits 0.

## Size

`frozen.clif`: 286402 bytes (T6 was 266237 — +20.2 KB). The growth
comes from new infrastructure: variant-table accessor defns,
`elabMatch` and helpers (`elabMatchArm`, `elabMatchArms`,
`buildMatchBinds`, `matchScopeExtend`, `checkPatternBinders`,
`isUnderscore`, `isDefaultArm`), the new error-string constants, the
widened `elab*` signatures (each adds one parameter, which adds a few
bytes per defn in the `.clif`), and the modified `expandDataDecl` /
`expandVariant` chain that builds the variant table.

`src/compiler.talma`: 3223 lines (T6 was 2983 — +240 lines net). The
match infrastructure is ~250 lines of new code; the dogfood site
shrinks slightly (collectRefs went from 7 defns to 1).

Net source diff: ~250 LOC of additions, ~50 LOC of removals (the five
deleted `collectRefs*` helpers), plus mechanical churn from the `vt`
parameter threading through ~15 elab callsites. Total under the 500
LOC soft cap.

## Why no exhaustiveness now is option-preserving

A worked example of the option-preservation rule (DESIGN.md §2
invariant 7) applied to a concrete tier call.

T7 could have hard-coded a "every variant of the scrutinee's type must
be matched" check. The choice was deferred. Reasoning:

- **Soft exclusion via not-building-prerequisites.** Exhaustiveness
  checking needs the type system to know the variant set of the
  scrutinee's static type. Talma doesn't have that until T9+. Soft
  exclusion (we will not check exhaustiveness because we will not be
  building the prerequisites for it yet) is the option-preserving
  shape — if T9+ earns the type system on its own terms, the
  exhaustiveness question becomes well-formed and a future tier can
  add the check then.
- **Hard exclusion would be the failure mode.** A T7 invariant that
  says "exhaustiveness is not part of Talma's match" pre-commits
  every future tier; T9+ couldn't add the check without contradicting
  the invariant.
- **The mandate isn't "no failure modes"; it's "no implicit failure
  modes".** Mandatory `_` makes the writer state the failure mode
  explicitly. Auto-synthesizing a trap fallback would fabricate a
  shape T9+ might want to revisit. Mandatory `_` is option-preserving
  because T9+ can elide the requirement once it has the variant set;
  T7's check is uniform, T9+'s relaxation is uniform.

DESIGN.md §2 invariant 7 states this rule abstractly; this section
shows it applied to a tier decision. Future tiers facing similar
calls (should T8 enforce X? should T9 require Y?) should apply the
same lens: what does this choice preclude later, and is the
exclusion soft (path not taken) or hard (claimed identity)?

## Verification

- `tools/check.py talma_tier7/src/compiler.talma` → balanced.
- `tools/check.py talma_tier7/bootstrap/compiler.talma` → balanced.
- `tools/freeze-gate.sh 7` → all six checks pass.
- T7.A self-emit equals `frozen.clif` byte-for-byte; T7.B self-emit
  equals T7.A's self-emit (the stronger fixed-point criterion).
- Factorial smoke test exits 120; hello smoke test prints "hello,
  world" and exits 0.
- A pre-commit smoke (a hand-written `Box` data type with
  field-bearing variants and a `match` that sums them) ran end-to-end
  through the bridge and produced exit code 42.
