# talma_tier14a — L1 self-name binder

T14a is the fifth tier of the closures arc (DESIGN.md §13;
ARC-PROPOSAL.md §2.B; T14 PROPOSAL substrate finding 2026-05-22)
and the first sub-tier of the closures arc's expanded sequence
(T14a → T14b letrec → T14c C2 → T14d bulk migration). It extends
T13's lambda introducer with a recursive-lambda surface form —
`(fn-rec name (params) ret-type body)` — where `name` binds in
the body and resolves at runtime to the lambda's own closure
pointer. The simple-lambda case `(fn ...)` is unchanged.

> **Status:** frozen.

T11 was the indirect-call refinement (substrate-only); T12
introduced the lambda surface form (no-capture); T13 lands
capture; T14a lands the L1 self-name binder; T14b extends to
mutual recursion; T14c lands C2 (TTailCallIndirect for
variable callees); T14d closes the arc with the M-A bulk
migration of the elab\* family.

## What landed

### Surface: `kwFnRec` keyword

```
(fn-rec <name> (<params>) <ret-type> <body>)
```

A distinct keyword from `kwFn` per audit-resolved L1.a
(2026-05-23). The simple-lambda case stays unchanged:
`(fn (params) ret-type body)` produces a TLambda with
`selfNp/selfNl = 0/0`. The fn-rec form populates them with
the parsed name slice. Surface symmetry with `defn`'s
declared-name + params + ret + body shape; reading
`(fn-rec name ...)` is unambiguous about the name slot vs
`(fn ...)`'s param list.

L1.b (overload `fn` to take an optional name) was rejected
because `(fn x ...)` would become ambiguous between "lambda
with single named binder x" and "two-arg lambda pattern"
depending on later items. L1.c (implicit `__self`) was
rejected because every lambda body would see `__self`,
recursive or not — hard-couples the surface to one closure-
self semantic. L1.a is option-preserving and
substrate-symmetric.

### TLambda + DefnEntry extensions

```
(data Term ...
  (TLambda (np i64) (nl i64) (line i64) (col i64)
            (params i64) (ret Type) (body Term)
            (captures i64)
            (selfNp i64) (selfNl i64)))             ; T14a

(data DefnEntry
  (DefnEntry (np i64) (nl i64) (line i64) (col i64)
             (body Term)
             (captures i64) (takesClosure i64)
             (selfNp i64) (selfNl i64)))            ; T14a
```

`selfNp/selfNl` is the source-level self-binding name from a
`(fn-rec ...)` form. Sentinel-0 (`selfNp=0`) means the
lambda is non-recursive (a plain `(fn ...)` form) or the
defn isn't a lifted recursive lambda (user defns and
non-recursive lifted lambdas). Substrate-symmetric with
T13's `captures` (option-via-empty-list) and `takesClosure`
(option-via-flag) — every consumer arm tests the sentinel
and skips the seed when 0.

### `elabLambdaRec` parses fn-rec; bodySc adds the self-name

`elabLambdaRec` validates the fn-rec arity (5 items including
the head — one more than `(fn ...)`) and the name slot is an
SIdent. Builds bodySc by extending the enclosing scope with
both the lambda's params AND the self-name, so TVar reads to
the self-name in the body resolve at elab time.
`elabFormGo` dispatches `(fn-rec ...)` to `elabLambdaRec`;
`(fn ...)` continues to dispatch to `elabLambda` unchanged.

### `crwTerm` seeds the body-walk's tEnv with the self-name

When the source TLambda has `selfNp != 0`, crwTerm's TLambda
arm extends bodyEnv with `(selfNp, selfNl, ownFnType)` before
recursively walking body. The lambda's own FnType is computed
identically to tcExpr's TLambda arm
(`fnSigToFnType (fnSig params ret (ccTail))`).

The asymmetry: bodyEnv (rewrite walk) gets the self-binding
so nested lambdas correctly see the self-name; enclosingEnv
(capture-collection) stays `env`, so the self-name doesn't
leak into THIS lambda's captures list. An inner lambda inside
body that captures the self-name flows through the regular
capture-by-value path — the outer lambda's closure pointer
ends up in the inner lambda's closure-record slot.

### `typeCheckGo` seeds tEnv with the self-name (TC-a)

For every DefnEntry with `selfNp != 0`, typeCheckGo seeds
tEnv with `(selfNp, selfNl, ownFnType)` after the
captures-seeded tEnv. The lifted body's TVar reads to the
self-name resolve to the lambda's own FnType. `ownFnType` is
recoverable from the lifted defn's FnSig directly via
`fnSigToFnType` — same shape tcExpr's TLambda arm computes.

User defns and non-recursive lifted lambdas have `selfNp=0`
and skip the seed.

### `emitFunction` binds the self-name in eenv to closureVid (R-a)

When the lifted defn has `selfNp != 0`, emitFunction extends
the body-emit eenv with `(selfNp, selfNl) → closureVid`
before emitting the body. The closure pointer IS the
self-value — the body's TVar reads to the self-name
dispatch via emitTVarValue's existing capturesTable→eenv-
fallback path: capturesTableSlot returns -1 (the self-name
isn't in the captures table — it's not an enclosing-scope
capture; it has no slot in the closure record), the lookup
falls through to eenvLookup, which returns closureVid.

No new emit dispatch arm; no new ctx field. The self-name
binding lives where every other binding lives (eenv).

### Mid-implementation substrate finding: paramSigs/feenv extension

Audit-time R-a addressed the **vid lookup** (eenv binds
self-name to closureVid; emitTVarValue's TVar arm returns
it). It did not address the **sigref lookup** that
`recoverIndirectCallSig`'s TVar branch performs via
`feenvLookup` for indirect-call sites. The self-recursive
TVar callee in the body needs both: a vid for the
call_indirect's value position AND a (sigIdx, sig) for the
sigref shape.

Without a feenv entry, `recoverIndirectCallSig` returns 0
(the sentinel meaning "elab/typecheck bug") and the
call_indirect emits with an undefined sigref. Surfaced
during T14a implementation. The framing was right for the
vid lookup but didn't extend to the sigref dispatch.

**Resolution extends R-a** rather than reversing it: when
`selfNp != 0`, emitFunction adds a paramSigs entry for the
lifted defn's own sig and a feenv binding with
`sigIdxSelf = listLen fnRefs + listLen paramSigs0`. The
paramSigs entry renders via the existing
`cwWriteCallSigWithPtr` path (lifted recursive lambdas
always have `takesClosure=1` so the sig matches the
call_indirect shape). The feenv binding uses the existing
`(sigIdx, sig)` pair shape.

Both extensions reuse existing infrastructure:
- paramSigs grows by one entry, the lifted defn's own sig.
- feenv grows by one binding, parallel to FnType-typed-
  parameter callees (D1 / D-y both go through feenv →
  recoverIndirectCallSig (b) branch — the self-name is now
  symmetric with that path).
- No new ctx field; no new emit dispatch arm.

This is closures-arc-pattern-consistent. Four tiers in:
T11 lexDie→bufGrowCap pivot, T12 feenv keying revision,
T13 R1 representation iteration + (P1)→(P2) course-
correction, T14a self-name sigref-vs-vid asymmetry. The
pattern is durable: emit-side substrate has detail
audit-time framing tends to underspecify; the implementer
surfacing rather than retreating is the protocol working.

### D-y dogfood: recursive lambda capturing one let-bound value

Per PROPOSAL §8 D-y, replacing T13's D2 site at main:

```
(let limit 7
  (let _dySum (applyI64Fn (fn-rec sumDown ((n i64)) i64
                              (if (icmpEq n limit)
                                  n
                                  (iadd n (sumDown (iadd n 1)))))
                            0)
    ...))
```

The lambda captures `limit` (capture slot 1) AND
self-recurses via `sumDown` (eenv-bound to the closure
pointer). End-to-end coverage: capture slot read + self-call
via TCallIndirect against eenv-bound closure pointer.

`limit=7` was chosen so the freeze observable
(`0+1+...+7 = 28`) is distinct from a plausible un-captured
sum (e.g. limit=5 yields 15, byte-coincident with
`5+4+3+2+1=15`) — discriminating "capture works" from
"capture broken but recursion converges to coincidental
answer."

The recursive self-call goes through TCallIndirect (per C1;
TTailCallIndirect for variable-bound callees is C2's earn at
T14c). Stack-grows on deep recursion; not a T14a correctness
issue.

End-to-end coverage at T14a freeze, verified independently
by compiling a standalone test program through T14a.A and
running the resulting binary: **exit 28**. The D-y site in
main is bound to `_dySum` and discarded; the substrate
exercise happens at compile time (the emit must handle
capture + self-name composition correctly, producing
byte-identical clif at every freeze gate).

The dogfood is **structural-existence-proof**, not bulk
migration. T14d earns the bulk dogfood after T14b and T14c
land their preconditions.

## What it does NOT change

- Mutual recursion. T14b lands letrec / mutual binding;
  T14a's self-name is single-binding.
- TTailCallIndirect for variable-bound callees. T14c lands
  C2; T14a's recursive self-call goes through TCallIndirect
  per C1. Stack-grows on deep recursion. Not a correctness
  issue at T14a; load-bearing under T14d's bulk migration.
- Bulk migration of recursive helpers. T14d closes the
  closures arc.
- Recursive lambdas in mutually-recursive families. Composes
  from T14a (self-name) + T14b (letrec); both preconditions
  for T14d.
- Currying / partial application. Per `project-no-currying`
  malformed today.
- Polymorphic / extern-conv / nested-lambda-returning
  surface extensions.
- Allocation-strategy migration. M1 (malloc + leak) stays.
- Stack-allocated non-escaping closures (M3). Future tier.

## Caller invariants

- T13's `typeToEmitTag` / `cwAnyTy` reroute invariant
  preserved. Verified: no new emit-time `primKind` sites
  introduced; the self-name binding doesn't change physical
  representation (closureVid is still a heap pointer,
  Long-equivalent emit).
- T13's body type-checking at lifted defns uses the
  user-visible FnSig + captures-seeded tEnv; T14a extends
  with the self-name binding when applicable. No
  structural-bridge expansion.
- T13's R1 uniform closure-record representation carries
  through. The self-name's value at runtime is the closure
  pointer (slot 0 = fn-ptr, slots 1..N = captures); reads
  go through eenv (vid) and the call-site bundling extracts
  slot 0 for the function pointer at indirect-call sites.
- T12's feenv keying on `(sigIdx, FnSig)` carries through
  with the T14a addition: the self-name binding is now in
  feenv parallel to FnType-typed-parameter bindings.

## Bootstrap

T14a is the **third bridge tier in the closures arc** (T12
was the first; T13 was the second; T11 was bridge-free).

T13.A parses T14a's source structurally — every new field,
defn, error string is parseable. But T13.A's elabFormGo
doesn't dispatch `fn-rec`, so a `(fn-rec ...)` form would
route through elabCall as a function call to a name `fn-rec`
and fail at fnFind. The bootstrap source rewrites the D-y
dogfood site to a top-level recursive defn plus a by-name
TCall (T13's no-fn-rec shape).

Build chain:

1. T13.A binary compiles `bootstrap/src/compiler.talma`
   (no fn-rec) → T14a-bootstrap binary.
2. T14a-bootstrap binary compiles `src/compiler.talma`
   (with the D-y fn-rec dogfood) → T14a.A binary.
3. T14a.A binary self-emits `src/compiler.talma` byte-
   identically to step 2's output (strong fixed-point).

`tools/freeze-gate.sh 14a` runs the verification using
`frozen.clif` as a single bootstrap point. It does NOT
re-run the T13.A → T14a-bootstrap → T14a.A chain at every
freeze — that path is the historical record of how T14a.A
first came into existence.

See `bootstrap/README.md` for the bootstrap source's
specific deviations from `src/compiler.talma`.

## Verification

`tools/freeze-gate.sh 14a` passes all six checks:

1. Build T14a.A from frozen.clif.
2. T14a.A self-emit equals frozen.clif (byte-identical).
3. Build T14a.B from T14a.A's self-emit.
4. T14a.B self-emit equals T14a.A's self-emit (strong
   fixed-point).
5. factorial.talma → exit 120.
6. hello.talma → "hello, world\n", exit 0.

Plus the D-y observable, verified independently by
compiling a standalone test program through T14a.A: a
`(fn-rec ...)` capturing a let-bound `limit=7` and
self-recursing returns exit 28.

## Sizes

- `src/compiler.talma`: 6028 lines (T13 was 5845; +183
  lines net). Concentrated in:
  - TLambda + DefnEntry data-declaration extension (~4 LOC).
  - `kwFnRec` + `errFnRecArity` + `errFnRecName` (~5 LOC).
  - `elabLambdaRec` + `elabFormGo` dispatch (~25 LOC).
  - All `(tLambda ...)` / `(defnEntry ...)` constructor
    sites updated with `selfNp/selfNl` propagation (~10 LOC).
  - All `((TLambda ...))` match patterns extended from 8 to
    10 placeholders (~6 LOC).
  - `crwTerm` TLambda arm seeding bodyEnv with self-binding
    (~12 LOC including extended commentary).
  - `liftLambdas` collectLambdas TLambda arm propagating
    selfNp/selfNl into the lifted DefnEntry (~3 LOC).
  - `typeCheckGo` extension seeding tEnv with self-name
    (~10 LOC).
  - `emitFunction` extension binding self-name in eenv
    + paramSigs/feenv self-entry (~30 LOC including the
    substrate-finding comment block).
  - D-y dogfood site replacing T13's D2 (~12 LOC delta).
  - Per-defn breadcrumb commentary throughout (~60 LOC).
- `frozen.clif`: 444114 bytes (T13 was 437126; +6988 bytes,
  +1.6%). Growth concentrates in (a) the new conditional
  branches on `selfNp` in elabLambdaRec / crwTerm /
  typeCheckGo / emitFunction, (b) the paramSigs/feenv
  extension at every emitFunction invocation (cheap; one
  extra entry per recursive-lambda lifted defn), (c) the
  new defn shells for `elabLambdaRec`, `errFnRecArity`,
  etc., (d) the D-y dogfood site's recursive call shape.

Per `feedback-loc-as-soft-bound`: 183 LOC vs the audit-time
~100-110 estimate is signal not gate. The +73 LOC delta
accounts for the substrate finding's resolution
(sigIdxSelf computation, paramSigs/feenv extension, the
comment block documenting the finding) per
`feedback-decisions-against-current-state` — the audit-time
estimate was bounded by what the audit-time framing covered;
the resolved shape is what T14a's substrate now carries.

Total well under the 500 LOC soft cap (DESIGN.md §2
invariant 1).

## Carry-forwards

After T14a freeze:

- T14b's letrec / mutual-recursion shape. Substrate
  question space: explicit `(letrec ...)` surface form vs
  back-patching captures vs Y-combinator-equivalent. T14a's
  self-name binder is the single-binding precursor.
- T14c's C2 — TTailCallIndirect for variable-bound callees
  in tail position. Becomes load-bearing under T14d's bulk
  migration. T14a's recursive self-call goes through
  TCallIndirect (stack-grows on deep recursion); not a
  T14a correctness issue, but T14d's migration of the
  deeply-recursive elab\* family preconditions C2.
- T14d's M-A bulk migration of the elab\* family. Closes
  the closures arc. Preconditions T14a + T14b + T14c.
- The takesClosure discriminator imprecision (T13 carry-
  forward). T14a doesn't change behavior; T14b/c/d may
  surface divergence.
- The pre-existing data-decl-without-malloc-extern crash.
  Latent across ten tiers (T10a, T10b1, T10b2a, T10b2b,
  T11, T12, T13, T14a). Disposition unchanged.
- Per-Term-position diagnostics. Same status. Recursive-
  lambda errors at lifted-body positions surface against
  the enclosing-defn's `(line, col)` per T13's behavior;
  T14a doesn't escalate.
- L1 surface for top-level defns. T14a introduces `fn-rec`
  for lambda values; top-level `(defn ...)` already has
  self-naming via fnFind in elabCall. No extension to
  top-level forms.
- Closures-arc texture. The "audit-time framing of emit-
  side mechanics tends to underspecify substrate detail"
  pattern held through four tiers (T11, T12, T13, T14a).
  Future audit drafts (T14b, T14c, T14d) should preflight
  emit-side dispatch paths — vid, sigref, and any future
  variants — before committing to "existing path handles
  it" framings.
