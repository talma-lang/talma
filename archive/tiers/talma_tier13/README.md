# talma_tier13 — closure capture

T13 is the third tier of the closures arc (DESIGN.md §13;
ARC-PROPOSAL.md §2.B). It extends T12's lambda introducer so
the body can reference names from the enclosing scope that
aren't parameters — closure capture per ARC-PROPOSAL §6.2 C1
(capture-by-value, all enclosing names, implicit). Lowering
produces a closure record — a heap-allocated tuple
`(fn-ptr, captured-val-1, ..., captured-val-N)` — and the
call site supplies the closure pointer as a sidecar first
argument the lifted defn unpacks via slot reads.

> **Status:** frozen.

T11 was the indirect-call refinement (substrate-only); T12
introduced the lambda surface form (no-capture); T13 lands
capture; T14 is the bulk dogfood.

## What landed

### Capture analysis (`captureRewriteDefns` parallel walker)

Per PROPOSAL §4 audit-resolved C-f + parallel-walker
sub-decision (2026-05-21): a new pass between elab and
liftLambdas. Walks each user defn body Term tree threading a
tEnv that mirrors `tcExpr`'s tEnv-building shape (without
validation). At every TLambda node, computes the free-variable
set (TVar names not in lambda's params, in current tEnv, not
top-level) with their tEnv-resolved types; returns a TLambda
Term with the captures field populated.

The parallel-walker form was chosen over `tcExpr`-signature-
extension: only TLambda needs rewriting; every other Term
variant passes through unchanged. Extending tcExpr to thread
(Type, Term) tuples would force every arm to thread the tuple
just to rebuild parent Terms unchanged.

Pass order: `elab → captureRewriteDefns → liftLambdas →
typeCheck → emit`.

### TLambda + DefnEntry extensions

```
(data Term ...
  (TLambda (np i64) (nl i64) (line i64) (col i64)
            (params i64) (ret Type) (body Term)
            (captures i64)))                      ; T13

(data DefnEntry
  (DefnEntry (np i64) (nl i64) (line i64) (col i64)
             (body Term)
             (captures i64) (takesClosure i64)))  ; T13
```

`captures` is a list of (np, nl, type) Param 3-tuples —
empty for user defns, populated for lifted defns whose
source TLambda had captures. `takesClosure` is a 1/0 flag
set by the lift pre-pass: 1 for every defn reachable via
TFnRef (lifted lambdas always; user defns whose name appears
in any TFnRef — bufGrowCap from T11's dogfood).

### `elabLambda` no longer discards enclosing scope

T12's `elabLambda` built `bodySc` from params only, deliberately
discarding the enclosing scope under N1 (no capture). T13
extends `bodySc` with the enclosing `sc`: `bodySc =
scopeFromParamsGo params 0 (listLen params) sc`. Free-variable
references in the body resolve at elab time; capture analysis
happens at `captureRewriteDefns`.

### `typeCheckGo` seeds tEnv with captures

For every DefnEntry with non-empty captures, typeCheckGo
seeds tEnv with `(captureName → captureType)` after the
user-visible param tEnv. The lifted body's TVar reads to
captured names resolve naturally to original capture types.
No structural-bridge expansion (PROPOSAL §3 B4).

### `liftLambdas` Phase 2: takesClosure propagation

The lift pre-pass runs in two phases:

1. **Phase 1** (existing T12): walk every user defn body,
   collect TLambdas, register lifted FnEntry + DefnEntry
   pairs. Lifted DefnEntries get `takesClosure=1`.
2. **Phase 2** (new T13): walk the now-lifted programDefns
   collecting (np, nl) names from every TFnRef node. For
   each user DefnEntry whose name appears, set
   `takesClosure=1`. This is what makes bufGrowCap's
   emit-side `__closure` synthesis trigger without
   source-level edits — T11's dogfood routes bufGrowCap
   calls through TFnRef + TCallIndirect, so bufGrowCap
   gets flagged.

Discriminator note: Phase 2 marks "appears in TFnRef" as a
proxy for "called via TCallIndirect." In T13.A's source the
two coincide (bufGrowCap is the only TFnRef target, and
every bufGrowCap call goes through TCallIndirect via the
kwBufGrowCap special-case in elabCall). The proxy diverges
in principle if a future tier introduces a TFnRef-reaching
site that doesn't lead to a TCallIndirect (e.g. let-bound
TFnRef stored for identity comparison and never called).
Not a T13 correctness issue.

### Closure record allocation at emit

Per PROPOSAL §5 R1 (uniform representation): every
FnType-typed value at runtime is a closure-record pointer.

- `emitFnRef` (TFnRef value-position emit) wraps the
  `func_addr.i64 fnN` in a 1-slot closure record (slot 0 =
  fn-ptr, no captures).
- `emitLambdaValue` (TLambda value-position emit) allocates
  an (1 + N)-slot record: slot 0 = fn-ptr to the lifted
  defn; slots 1..N = captured-value vids (read from the
  enclosing eenv via `emitCaptureValueList`).
- `emitClosurePtr` is the shared helper: malloc + per-slot
  store. Mirrors `emitTuple`'s shape.

### `__closure` synthesis at `emitFunction`

When a DefnEntry has `takesClosure=1`, emitFunction:

1. Synthesizes `emitParams = prependClosureParam userParams`
   so block0 declares `(__closure: Ptr, ...userParams)`.
2. Allocates a vid for `__closure` (rendered as `i64` in CLIF
   — Ptr lowers to i64).
3. Records `closureVid` and the per-defn `capturesTable`
   (= the DefnEntry's captures field) in `ctx`.
4. The body's TVar reads to captured names dispatch via
   `emitTVarValue` to closure-slot loads:
   `(loadI64 (iadd closureVid (slot+1)*8))`.

User-visible FnSigs in programFns stay unchanged — what the
user wrote, what typeCheck sees. The closure-pointer threading
is entirely an emit-side mechanic per audit-resolved (P2)
2026-05-21.

### Call-site bundling

Every `TCallIndirect` and `TTailCallIndirect` emit:

1. Emits the callee value → `vCallee` (the closure-record
   pointer under R1).
2. Loads slot 0 → `vFnPtr` (the actual function pointer).
3. Prepends `vCallee` to the user args via
   `prependVidToList`.
4. Emits `call_indirect sigN, vFnPtr(vCallee, user-args...)`.

The sigref shape at every TCallIndirect site is
`(Ptr, ...userParams) -> ret conv`. `cwWriteCallSigWithPtr`
handles the rendering for both `emitFnDecls` (for
TFnRef-reachable defns flagged via `defnTakesClosureByName`
per audit-resolved (a)) and `emitParamSigDecls` (FnType-typed
parameters always go through indirect calls under R1).

### `emitFnDecls` consults DefnEntry.takesClosure

When rendering `sigN = ... fnN = %name sigN`, the sigN shape
includes leading Ptr if the corresponding DefnEntry has
takesClosure=1 (per audit-resolved (a) 2026-05-21:
emitFnDecls walks programDefns by name to look up the flag).
Externs (which have no DefnEntry) keep their user-visible
signatures unchanged; they're never TFnRef-reachable per T13's
substrate.

### D2 dogfood: capturing lambda over a let-bound i64

Per PROPOSAL §8 D2: a synthetic structural site at main:

```
(let stride 0
  (applyI64Fn (fn ((t i64)) i64
                 (iadd (parseUnit t) stride))
              toks))
```

The lambda captures `stride` (a let-bound i64 in main's body).
At runtime captureRewriteDefns populates the captures field
with `[(stride, Long)]`; liftLambdas registers the lifted defn
with `takesClosure=1` and `captures=[(stride, Long)]`;
emitFunction synthesizes `__closure: Ptr` block0 param;
emitValue's TVar arm dispatches the `stride` reference to
`(loadI64 (iadd v0 8))` (slot 1 of the closure record).
emitClosurePtr allocates a 2-slot closure record (fn-ptr +
stride-vid).

End-to-end coverage at T13 freeze:
- `__lambda-5833-40` lifted defn declares `(i64, i64) -> i64
  tail` (closure pointer + user param `t`).
- block0 takes `v0: i64` (=__closure) and `v1: i64` (=t).
- `v3 = load.i64 v0+8` — slot 1 read for captured `stride`.
- `applyI64Fn`'s body emits closure-extract + closure-pointer-
  prepend at `(f x)`: load slot 0 of the closure to recover
  fn-ptr; pass closure pointer + user arg through call_indirect.
- bufGrowCap's signature extension is invisible at the source
  level — emit synthesizes the leading Ptr param, the call
  sites pass the closure pointer derived from emitFnRef's
  1-slot wrap.

The dogfood is **structural-existence-proof**, not ergonomic
improvement. T11/T12 had no naturally-arising capture sites;
the bulk dogfood (T14) earns the ergonomic payoff via the
elab\* family migration.

## Findings surfaced and resolved during implementation

Three substrate findings the audit-time framing didn't fully
anticipate:

**Finding 1 (mid-implementation 2026-05-21).** R1's first-pass
"selective FnSig extension" (only capturing lifted FnSigs
prepend `__closure`) doesn't preserve F1: at indirect call
sites, `applyI64Fn` doesn't statically know whether `f`'s
underlying defn captures, so the call shape must be uniform.
Resolution: **uniform** `__closure` across all TFnRef-
reachable callables (lifted lambdas + bufGrowCap).

**Finding 2 (mid-implementation 2026-05-21).** The first-pass
uniform shape implicitly committed to source-level threading —
bufGrowCap's user signature growing by a leading `__closure`
parameter, three call sites passing dummy `0`. Audit course-
correction: the threading is option-precluding (bakes a
T11-dogfood-specific concern into bufGrowCap's surface,
accumulates noise the surface-shift arc would have to clean
up later). **Resolution: (P2) emit-time synthesis.**
DefnEntry.takesClosure flags TFnRef-reachable defns;
emitFunction synthesizes `__closure` as a block0 parameter at
emit; emitFnDecls consults takesClosure to render the sigref
shape. User source stays clean across the closures arc.

**Finding 3 (mid-implementation 2026-05-21).** Both `emitFnRef`
and `emitLambdaValue` allocate closure records, calling malloc.
T12.A's `collectRefs` registered malloc only at TTuple sites;
T13's TFnRef and TLambda arms must also register malloc so
emitFnDecls produces the corresponding `fn1 = %malloc sig1`
preamble entry. Surfaced when T13.A's first attempt at
self-emit produced `call fn-1` (namerefFind-not-found) at
bufGrowCap's closure allocation. Resolution: TFnRef and
TLambda collectRefs arms `namerefAdd fns clMallocName 6`.

Audit acknowledgment: the audit-time framing's language
("bufGrowCap signature regrowth in T13.A's source") was sloppy
and pre-committed to source-level threading without the audit
intending to. Calibrating audit-time language for closures-arc
emit mechanics remains the consistent weak point through T11,
T12, and T13.

## What it does NOT change

- Bulk migration of recursive elab\* helpers to closures. T14.
- Recursive lambdas at the surface (L1 self-name binder).
  Future tier.
- Capture-by-reference / mutable cells. C1 is the audit-
  resolved choice.
- TTailCallIndirect for variable-bound callees. T12 carry-
  forward C2 stays deferred (T13's structural single-site
  dogfood doesn't surface deep variable-callee tail recursion).
- Allocation-strategy migration. M1 (malloc + leak) per
  ARC-PROPOSAL §3.
- Stack-allocated non-escaping closures (M3). Optimisation;
  future tier.
- Polymorphic / extern-conv / nested-lambda-returning surface
  extensions.

## Caller invariants

- The `typeToEmitTag` / `cwAnyTy` reroute invariant from T10b2a
  is preserved. Verified against T13.A's source: no new
  emit-time `primKind` sites introduced; closure-record values
  are heap pointers (Long-equivalent emit), same physical
  shape as Tuple / DataType.
- Body type-checking at lifted defns uses the user-visible
  FnSig + captures-seeded tEnv. No structural-bridge expansion.
- The `feenv` (function-type emit env) keying on (sigIdx,
  FnSig) from T12 carries through. Under R1 the FnSig in feenv
  is the user-visible shape (no `__closure` visible); the
  call-site emit prepends the closure pointer transparently.
  emit-time sigref shape is rendered via cwWriteCallSigWithPtr.

## Bootstrap

T13 is the **second bridge tier in nine** (T12 was the first;
T11 was bridge-free).

T12.A parses T13's source structurally — every new defn,
captures field, takesClosure field is parseable. But T12.A's
elaboration + lift don't populate captures, so a capturing
lambda elaborates with empty captures → `stride` resolves to a
non-existent name at type-check time. The bootstrap source
omits the D2 dogfood (`stride` capture) so T12.A elaborates
cleanly.

Build chain:

1. T12.A binary compiles `bootstrap/src/compiler.talma` →
   T13-bootstrap binary.
2. T13-bootstrap binary compiles `src/compiler.talma` (with
   the D2 dogfood) → T13.A binary.
3. T13.A binary self-emits `src/compiler.talma` byte-
   identically to step 2's output (strong fixed-point).

`tools/freeze-gate.sh 13` runs the verification using
`frozen.clif` as a single bootstrap point.

See `bootstrap/README.md` for the bootstrap source's specific
deviations from `src/compiler.talma`.

## Verification

`tools/freeze-gate.sh 13` passes all six checks:

1. Build T13.A from frozen.clif.
2. T13.A self-emit equals frozen.clif (byte-identical).
3. Build T13.B from T13.A's self-emit.
4. T13.B self-emit equals T13.A's self-emit (strong fixed-
   point).
5. factorial.talma → exit 120.
6. hello.talma → "hello, world\n", exit 0.

## Sizes

- `src/compiler.talma`: ~5830 lines (T12 was 4920; +910
  lines). Concentrated in: captureRewriteDefns + crwTerm
  walker + collectFreeVars + crwTerm helper arms (~280 LOC),
  liftLambdas Phase 2 + collectTFnRefs + markTFnRefReachable
  (~110 LOC), emitFunction extension (closureVid + emitParams
  synthesis + capturesTable threading) (~30 LOC),
  emitClosurePtr + emitClosureCaptureStores +
  emitCaptureValueList + prependVidToList (~70 LOC),
  cwWriteCallSigWithPtr + emitFnDecls/emitParamSigDecls
  dispatch + defnTakesClosureByName (~50 LOC), emitTVarValue
  + capturesTableSlot (~30 LOC), call-site closure-extract +
  closure-pointer-prepend in emitCallIndirectValue +
  emitTailTailcallIndirect (~40 LOC), file-header rewrite
  (~120 LOC), per-defn substrate / breadcrumb commentary
  throughout (~180 LOC).
- `frozen.clif`: 437126 bytes (T12 was 382809; +54317 bytes,
  +14.2%). Growth concentrates in (a) the bufGrowCap call
  sites' new closure-record allocation + slot-0 load +
  closure-pointer-prepend pattern, (b) every lifted lambda's
  block0 declaring the synthetic Ptr param, (c) the D2
  dogfood site's 2-slot closure record, (d) general source-
  size growth from the new infrastructure.

## Carry-forwards

After T13 freeze:

- T14's bulk dogfood — the elab\* family migration becomes
  natural with capture available.
- The C2 / TCO-through-variable-callees question — if T14's
  bulk dogfood surfaces deep recursive sites that stack-grow
  because of the C1 deferral, the case earns its own tier.
- L1 self-name binder for recursive lambdas — deferred to a
  future tier; substrate may surface during T14.
- Extern-conv FnType surface — still deferred; no interaction
  with capture.
- The takesClosure propagation discriminator — Phase 2 marks
  "appears in TFnRef" as a proxy for "called via
  TCallIndirect"; future tier surfacing the divergence either
  tightens the discriminator or accepts over-flagging.
- The pre-existing data-decl-without-malloc-extern crash.
  Latent across nine tiers (T10a, T10b1, T10b2a, T10b2b, T11,
  T12, T13). Disposition unchanged.
- Per-Term-position diagnostics. Same status.
