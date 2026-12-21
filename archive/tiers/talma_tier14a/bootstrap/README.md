# talma_tier14a/bootstrap — bridge source

T14a is the third bridge tier in the closures arc (T11 was
bridge-free; T12 and T13 each shipped one bridge). The
bootstrap source compiles cleanly under T13.A and produces a
T14a-bootstrap binary capable of compiling the full T14a
source (with the D-y `(fn-rec ...)` dogfood).

`src/compiler.talma` is a hand-edited variant of
`../src/compiler.talma` with one specific deviation: the
D-y dogfood site at main is rewritten to a top-level
recursive `(defn ...)` plus by-name TCall — T13's
no-fn-rec shape — because T13.A's parser doesn't recognize
the `fn-rec` keyword.

## The deviation

`../src/compiler.talma` carries:

```
(let limit 7
  (let _dySum (applyI64Fn (fn-rec sumDown ((n i64)) i64
                             (if (icmpEq n limit)
                                 n
                                 (iadd n (sumDown (iadd n 1)))))
                           0)
    ...))
```

The bootstrap source uses T13's no-fn-rec shape: a top-level
recursive defn plus a by-name TCall.

```
(defn sumDownBoot ((n i64) (limit i64)) i64
  (if (icmpEq n limit)
      n
      (iadd n (sumDownBoot (iadd n 1) limit))))

...

(let limit 7
  (let _dySum (sumDownBoot 0 limit)
    ...))
```

T13.A's elabFormGo dispatches `fn` but not `fn-rec`; without
the rewrite the bootstrap source would route `(fn-rec ...)`
to elabCall as a function call to a name `fn-rec`, fail at
fnFind, and `errUnknownFn`. The top-level recursive defn
shape is structurally equivalent (same 0+1+...+7 = 28
runtime answer); the closure-record + self-name machinery
that T14a's substrate adds is exercised by the bridge
binary T14a-bootstrap.A only when it compiles the full
T14a source.

## Why everything else compiles under T13.A

- TLambda's new `selfNp/selfNl` fields and DefnEntry's new
  `selfNp/selfNl` fields are added to the `data`
  declarations. T13.A's synthesizer regenerates accessors
  (`tLambdaSelfNp`, `tLambdaSelfNl`, `defnEntrySelfNp`,
  `defnEntrySelfNl`) automatically. Variant arity in match
  patterns uses 10 placeholders for TLambda (8 → 10) — the
  `data` declaration in the same source file fixes the
  arity, and T13.A's elabMatch validates against that.
- `elabLambdaRec`, `kwFnRec`, `errFnRecArity`,
  `errFnRecName` — T13.A treats these as ordinary helpers
  / strings; they don't fire in the bootstrap source (no
  `fn-rec` form to dispatch through them).
- `captureRewriteDefns` extended to thread selfNp/selfNl
  into bodyEnv when non-zero — T13.A executes this; for
  the bootstrap source's TLambdas (none, since the only
  TLambda site was the dogfood and it's been rewritten)
  the new branch is dormant. T13's D2 dogfood lambda is
  also gone (replaced by D-y in the full T14a source);
  applyI64Fn remains as a defn but has no caller in the
  bootstrap.
- `typeCheckGo`'s selfNp tEnv-seeding — same dormancy
  under selfNp=0 default for any user defn.
- `emitFunction`'s eenv self-binding + paramSigs/feenv
  self-entry — same dormancy under selfNp=0 default.

The bootstrap source's only structural deviation from the
full T14a source is the dogfood-site rewrite. Once T13.A
produces the T14a-bootstrap binary, the binary handles
fn-rec correctly when it compiles the full T14a source.

## Build chain

```
T13.A binary
    │
    │ compiles bootstrap/src/compiler.talma  (no fn-rec)
    ▼
T14a-bootstrap binary  (= a T14a compiler)
    │
    │ compiles ../src/compiler.talma  (with D-y fn-rec dogfood)
    ▼
T14a.A binary
    │
    │ self-emits ../src/compiler.talma byte-identically to
    │ ../frozen.clif — strong fixed-point holds
    ▼
T14a frozen
```

`tools/freeze-gate.sh 14a` runs the verification using
`../frozen.clif` as a single bootstrap point. It does NOT
re-run the T13.A → T14a-bootstrap → T14a.A chain at every
freeze — that path is the historical record of how T14a.A
first came into existence; the freeze gate verifies T14a
self-hosts from its own frozen.clif from then on.

## Diff vs ../src/compiler.talma

```
$ diff ../src/compiler.talma src/compiler.talma | head -40
```

The diff is concentrated at the dogfood site in main (the
`(fn-rec ...)` form replaced by a `(sumDownBoot ...)`
TCall) plus the added `(defn sumDownBoot ...)` next to
`applyI64Fn`. Total deviation: ~25 lines.
