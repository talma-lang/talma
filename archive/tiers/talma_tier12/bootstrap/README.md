# talma_tier12/bootstrap — bridge source

T12 is the first introducer tier in nine that requires a
bootstrap bridge (the previous bridge tier was T7's match
introducer). T11.A can't parse T12's source: `(fn ...)` lambda
literals and `(FnType ...)` type forms are unrecognized.

`src/compiler.talma` here is a **hand-edited variant** of
`../src/compiler.talma` with two specific deviations so T11.A
can parse it:

1. The `applyI64Fn` helper (the T12 dogfood) is **omitted**.
   T11.A's `parseOneParam` can't handle the `(FnType (i64) i64)`
   parameter type slot (it expects an SIdent, not an SList).
2. The `main` function's `parseUnit` call site uses the
   **direct call** rather than routing through `applyI64Fn`
   with a lambda value. T11.A's `elabFormGo` doesn't recognize
   `(fn ...)` as a surface form.

Everything else stays the same — the lift pre-pass, the feenv
emit-tEnv, paramSigs preamble, recoverIndirectCallSig, the
TLambda variant declaration, parseType's FnType extension, and
all the supporting infrastructure. T11.A parses these as
ordinary defns / data declarations / expressions; their
semantic effect is exercised when the resulting T12-bootstrap
binary compiles the full T12 source.

## Build chain

```
T11.A binary
    │
    │ compiles bootstrap/src/compiler.talma
    ▼
T12-bootstrap binary
    │
    │ compiles ../src/compiler.talma  (the full T12 source)
    ▼
T12.A binary
    │
    │ self-emits ../src/compiler.talma byte-identically to
    │ ../frozen.clif — strong fixed-point holds
    ▼
T12 frozen
```

`tools/freeze-gate.sh 12` runs the verification using
`../frozen.clif` as a single bootstrap point. It does NOT
re-run the T11.A → T12-bootstrap → T12.A chain at every
freeze — that path is the historical record of how T12.A first
came into existence; the freeze gate verifies T12 self-hosts
from its own frozen.clif from then on.

## When this directory matters

- **Now (post-freeze).** Reading `bootstrap/src/compiler.talma`
  shows the exact two-line deviation that lets T11.A parse the
  rest. Useful for understanding the bootstrap shape.
- **If T12.A's source is ever rebuilt from scratch.** The
  build chain above describes how to bootstrap from T11.A
  again. The freeze gate's `frozen.clif` is the canonical
  output once the chain has been run; the bootstrap directory
  is the record of how to reproduce the chain.
- **At T13 or later.** Whether T13 inherits the bootstrap
  shape depends on whether T13's source uses the dogfood
  helper (or some equivalent) directly. If T13 does, the
  bootstrap directory pattern continues; if T12 → T13 happens
  to be a no-bridge tier, this directory becomes a historical
  record only.

## Diff vs ../src/compiler.talma

```
$ diff ../src/compiler.talma src/compiler.talma | head -40
```

The diff is concentrated at:
- The `applyI64Fn` declaration block (~30 lines around the
  helper omission).
- The `main` function (one expression rewrite around line 4916).

Total deviation: ~30 lines.
