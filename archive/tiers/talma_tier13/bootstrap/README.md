# talma_tier13/bootstrap — bridge source

T13 is the second bridge tier in nine (T12 was the first; T11
was bridge-free). The bootstrap source compiles cleanly under
T12.A and produces a T13-bootstrap binary capable of compiling
the full T13 source (with the D2 capturing-lambda dogfood).

`src/compiler.talma` is a hand-edited variant of
`../src/compiler.talma` with one specific deviation:

The D2 dogfood site at main is **omitted**. The full T13 source
has:

```
(let stride 0
  (applyI64Fn (fn ((t i64)) i64
                 (iadd (parseUnit t) stride))
              toks))
```

The bootstrap source uses T12's no-capture form:

```
(applyI64Fn (fn ((t i64)) i64 (parseUnit t)) toks)
```

T12.A's elab + lift don't populate the `captures` field on
TLambda — the captures stay empty. If the bootstrap source
contained the capturing lambda, the lifted body's reference
to `stride` would die at type-check time with errTcEnvLookup
(stride is in the user-visible scope at elab but not in the
lifted defn's tEnv).

Everything else in `src/compiler.talma` is parseable AND
elaboratable by T12.A:
- The `captureRewriteDefns` pass and helpers — T12.A treats
  these as ordinary defns (it doesn't run them, but the
  source compiles).
- DefnEntry's new `captures` and `takesClosure` fields — the
  synthesizer regenerates accessors automatically.
- TLambda's new `captures` field — same shape.
- emitFunction's `__closure` synthesis logic — T12.A treats
  the `if takesClosure` branches as ordinary control flow;
  with takesClosure=0 everywhere (T12.A's defaults), the
  synthesis branches don't fire when T12.A executes the
  resulting binary.

Wait — the bootstrap source contains the new (P2) emit logic
that synthesizes `__closure` when takesClosure=1. T12.A
compiles this source into the T13-bootstrap binary. When
T13-bootstrap *runs*, its `liftLambdas` Phase 2 sets
takesClosure=1 on bufGrowCap (T11's TFnRef-reachable user
defn), so emitFunction's synthesis fires correctly. The
bootstrap binary IS a T13 compiler.

The bootstrap source's only deviation from full T13 is the
dogfood site's capture — once T12.A produces the
T13-bootstrap binary, the binary handles capture correctly
when it compiles the full T13 source.

## Build chain

```
T12.A binary
    │
    │ compiles bootstrap/src/compiler.talma  (no capture)
    ▼
T13-bootstrap binary  (= a T13 compiler)
    │
    │ compiles ../src/compiler.talma  (with D2 dogfood)
    ▼
T13.A binary
    │
    │ self-emits ../src/compiler.talma byte-identically to
    │ ../frozen.clif — strong fixed-point holds
    ▼
T13 frozen
```

`tools/freeze-gate.sh 13` runs the verification using
`../frozen.clif` as a single bootstrap point. It does NOT
re-run the T12.A → T13-bootstrap → T13.A chain at every
freeze — that path is the historical record of how T13.A first
came into existence; the freeze gate verifies T13 self-hosts
from its own frozen.clif from then on.

## Diff vs ../src/compiler.talma

The single deviation lives at the dogfood site in main:

```
$ diff ../src/compiler.talma src/compiler.talma | head -30
```

The diff is concentrated at the let-binding around
`applyI64Fn` in main (the let-stride wrapper omitted; the
lambda body is `(parseUnit t)` instead of `(iadd (parseUnit
t) stride)`). Total deviation: ~10 lines.
