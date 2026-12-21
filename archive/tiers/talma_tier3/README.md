# talma_tier3 — Destructuring let

T3 adds one surface form: positional destructuring in `let`.

```
(let (a b c) <expr-yielding-3-tuple> <body>)
```

Equivalent to:

```
(let __t-L-C <expr>
  (let a (get-field __t-L-C 0)
    (let b (get-field __t-L-C 1)
      (let c (get-field __t-L-C 2) <body>))))
```

where `__t-L-C` is a position-derived temporary minted from the source line and column of the destructuring `let`. Two destructuring lets cannot share a position, so collisions are impossible.

> **Status:** in progress.

## Why this is a tier

The threaded-CodeWriter pattern in T1's emitter created ~80 occurrences of:

```
(let p (cw-fresh-v cw)
  (let cw1 (get-field p 0)
    (let r (get-field p 1)
      ... body using cw1 and r)))
```

Three lines of bookkeeping per multi-return call. Destructuring collapses each instance to:

```
(let (cw1 r) (cw-fresh-v cw)
  ... body using cw1 and r)
```

The `p` binding disappears and the line count drops by two per site.

T3 *introduces* the feature and dogfoods one site as the existence proof. Bulk conversion of the remaining sites is a separate later tier — combining "introduce X" and "rewrite the codebase to use X everywhere" violates the tier-per-feature contract (DESIGN.md §2 invariant 1, §13).

## Scope

In:

- Surface form `(let (<ident>...) <expr> <body>)` — purely a parse-time desugaring inside the elaborator.
- Reject non-SIdent inside the binder list. No recursive destructuring (`(let ((a b) c) ...)`) — that's a future tier.
- 1-element binders `(let (x) v body)` are legal and treat `v` as a 1-tuple.
- One dogfood site to prove the feature works.

Out:

- Bulk conversion of T1/T2 emit sites (later tier).
- Pattern-matching in let position (T5 territory; needs sum types and exhaustiveness).
- Type annotations on bindings (T9+).

## Implementation

The change lives entirely in `elab-let`:

- If `(form-item s 1)` is an SIdent, the existing single-name path runs unchanged.
- If it's an SList, every item must be an SIdent. Build a chain of TLets: outer binds a fresh `__t-L-C` to the value; inner binds each named slot to `(get-field __t-L-C i)` against the body.
- Anything else (SInt, SString, nested SList) is a parse-time error.

No lexer / parser / term / emit changes. The desugaring produces ordinary Term nodes T2 already handles.

## Bootstrap

T3 inherits T2's frozen.clif:

```sh
../assembler/target/release/talma_assembler ../talma_tier2/frozen.clif /tmp/t2.o
cc -o /tmp/t2.A /tmp/t2.o
/tmp/t2.A < src/compiler.talma > /tmp/t3.clif
../assembler/target/release/talma_assembler /tmp/t3.clif /tmp/t3.o
cc -o /tmp/t3.A /tmp/t3.o
/tmp/t3.A < src/compiler.talma > /tmp/t3.B.clif
cmp /tmp/t3.clif /tmp/t3.B.clif       # T3 fixed-point
```

## Freeze gate

1. T2.A compiles `src/compiler.talma` → T3 binary A.
2. A self-emit must equal T2.A's emit-of-T3/src.
3. Build T3.B from A's output; T3.B self-emit equals A's self-emit (stronger fixed-point).
4. Smoke tests run correctly.
5. The dogfood site uses the new form.

When all five hold, save `frozen.clif`, tag `tier3-frozen`.
