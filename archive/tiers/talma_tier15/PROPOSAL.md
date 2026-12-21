# T15 proposal: plain RC with scope-end drop (runtime-semantics arc tier 1)

T15 is the introducer tier of the runtime-semantics arc, scoped
per the absorbed ARC-PROPOSAL (`ARC-PROPOSAL.md`) and its
audit-resolved framing decisions (2026-05-25). The arc-shape:

- T15 = plain RC. Header layout, scope-end drop, share-on-bind.
  The arc's introducer.
- T16 = Perceus reuse-on-refcount-one. The reuse-pair
  recognition pass on top of T15's RC substrate.

T15's one feature: **single-allocation refcounted heap shape
with compiler-injected scope-end lifecycle**. The destination
layout from §1.6 (`[refcount | tag | fields...]` for
`(data ...)` instances; `[refcount | fn_ptr | captured...]` for
closure records) lands at emit. Drop is compiler-injected at
let-scope ends and function-body ends. Inc is compiler-injected
at sharing sites (let-bind aliasing a heap-pointer-typed value,
arg-passing where caller still holds, return where caller
captures). RC primitives are synthesized defns in T15.A's source
per the audit-resolved R-p-synthdefn choice. Migration into the
seven... actually eleven `(data ...)` types happens
automatically from emit (per finding 2's dissolution of the
S-2-vs-S-4 source-level migration distinction).

> **Decisions against current state.** This tier is decided
> against T14b.A. The closures arc's gains (T11 indirect-call
> refinement, T12 lambda-as-introducer, T13 closure capture +
> R1 uniform closure record, T14a self-name binder, T14b TCO
> through variable callees) are now substrate. The basic-
> checking arc's gains (T9 type checker, T10b2a reroute
> invariant, narrowed structural bridge in tEq) are substrate.
> The destination commitments §1.6 carries (single-allocation
> closure layout; Perceus-shape RC as engine destination) are
> the anchor.
>
> **Bug vs limitation.** Scope-end drop may surface places in
> T14b.A's source where R-d-scope's reachability assumptions
> don't hold cleanly. Frame those as stage-of-development
> feature gaps the tier surfaces, not defects T14b shipped
> with.

## 1. Substrate audit (against T14b.A)

### 1.1 Migration set — finding 1 resolved

The ARC-PROPOSAL inherited "seven of eleven" as the Q3-(ii)
migration set count without verification. Substrate audit
against T14b.A's `expandVariant` (line 1536) and `synthCtorBody`
(line 1375) shows: **every variant of every `(data ...)`
declaration allocates through `emitTuple`.**

The mechanism: `expandVariant` unconditionally calls
`synthCtorDefn` (line 1562) for every variant, regardless of
field count. `synthCtorDefn` builds the body via
`synthCtorBody` which always emits `(tuple (tagV) f1 ... fN)`
— a 1-element `(tuple (tagV))` for nullary variants, an
(N+1)-element tuple for N-field variants. Nullary variants
allocate a 1-slot heap tuple containing only the tag.

Verified against runtime construction sites:
- `(prim (long))` at line 2864 — Type/Long allocates.
- `(prim (ptr))` at line 3029 — Type/Ptr allocates.
- `(ccTail)` at line 1928 — CallConv/CcTail allocates.
- `(byte)` / `(int)` / `(long)` / `(ptr)` / `(noreturn)` at
  lines 1745-1749 — CoreType/Byte/Int/Long/Ptr/Noreturn allocate.

The eleven `(data ...)` declarations at lines 457-670:

| Decl | Variants | Migration target |
|---|---|---|
| Token (line 457) | 8 (TLParen, TRParen, TLBracket, TRBracket, TInt, TString, TIdent, TEof) | All 8 allocate |
| Surface (line 467) | 5 (SInt, SIdent, SString, SByteList, SList) | All 5 allocate |
| Term (line 510) | 15 (TLitInt, TVar, TLet, TIf, TCall, TTailCall, TSwitch, TTuple, TGetField, TAddrOf, TBuiltin, TFnRef, TCallIndirect, TTailCallIndirect, TLambda) | All 15 allocate |
| FnSig (line 546) | 1 (FnSig) | Allocates |
| FnEntry (line 549) | 1 (FnEntry) | Allocates |
| DataEntry (line 552) | 1 (DataEntry) | Allocates |
| DefnEntry (line 597) | 1 (DefnEntry) | Allocates |
| Program (line 605) | 1 (Program) | Allocates |
| Type (line 635) | 3 (Prim, DataType, FnType) | All 3 allocate |
| CoreType (line 648) | 16 nullary (Byte, Short, Int, Long, UByte, UShort, UInt, ULong, Float, Double, Boolean, Char, String, Unit, Ptr, Noreturn) | All 16 allocate (1-slot tag-only tuples) |
| CallConv (line 670) | 2 nullary (CcTail, CcSysv) | Both allocate (1-slot tag-only tuples) |

**Total constructor sites: 8+5+15+1+1+1+1+1+3+16+2 = 54
variants across 11 types, all routing through `emitTuple`.**
The migration-set framing asymmetry — eleven types, not seven
— is the substrate-honest framing. (Audit-time recount
correction 2026-05-27: original PROPOSAL stated 56; substrate
recount yields 54.)

This collapses §10.2.6 of the ARC-PROPOSAL ("migration ordering
within Q3-(ii)"). There's no internal split possible: all 54
constructor sites share the same emit-layer change at
`emitTuple`. One substrate change covers all of them.

### 1.2 Heap-pointer flow — finding 2's owed work

The auditor named three patterns to verify: Term escapes via
return values, FnEntry retention in Program tables, DefnEntry
capture by closures across phases. Verified against T14b.A's
top-level lifecycle at `main` (line 6038):

```
main →  readAll → tokenize → parseUnit → expandDataDecls →
        elaborate → captureRewriteDefns → liftLambdas →
        typeCheck → emitProgram
   ↓        ↓          ↓          ↓             ↓
  toks    forms       u0         uA            u
                      ↓          ↓             ↓
                   produces uA  produces u1   produces cwf
```

Every intermediate (toks, forms, u0, uA, u1, u, cwf) is bound
by a let in main. None drop until main returns. R-d-scope on
main's let-chain is "leak everything until process exit" — a
degenerate case that doesn't exercise refcount lifecycle at the
driver level.

The reachability is exercised inside the recursive walks:

- **Surface trees drop at end-of-elabDefnBody.** `elabExpr`
  (line 2037) walks Surface nodes producing Terms; the parsed
  Surface tree for a defn body is fully consumed by
  `elabDefnBody`'s recursive walk and the produced Term doesn't
  refer back to it. End-of-elabDefnBody is the drop site for
  the body's Surface tree.
- **Term subtrees drop at parent-elab return.** Each
  `elabExpr` recursive call returns a Term that becomes a slot
  of a parent Term construction (TIf branches, TLet val/body,
  TCall args). The parent's Term construction is itself
  returned to ITS parent, and so on up to elabDefnBody's
  returned body. Inside the elab walk, intermediate Term
  values that didn't escape stay reachable through the parent
  construction; they don't need their own drop point because
  scope-end drop on the construction recursively drops them.
- **Captured names inc when closure record allocates.**
  `emitClosurePtr` at line 5282 (T13 R1 substrate) iterates
  capture vids and stores them into closure-record slots. RC
  inc on each capture-as-it's-stored; the closure record
  dropping recursively decs each capture.
- **Shared substructure across program rewrites.**
  `captureRewriteDefns` (line 2948) and `liftLambdas` (line
  3266) build new Program structures that share fns/data with
  their input. Old Program (`u0`) and new (`uA`) both reference
  the same fns/data lists. Share-on-bind inc bumps refcount on
  the shared substructure when uA binds; u0 dropping at
  end-of-main only dec's the Program cell itself, not the
  shared substructure (still owned by uA / u1 / u).

R-d-scope's reachability assumption — that every binding's
last syntactic use is at scope end — holds against Talma's
let-immutable surface. Three concrete drop sites and one inc
site anchor the introducer-tier discipline:

| Site | Drop / Inc | Where |
|---|---|---|
| Surface body tree | drop | end-of-elabDefnBody |
| Closure capture's source binding | inc | when `emitClosurePtr` stores the capture vid |
| Let-bound heap value alias | inc | when `(let y x ...)` binds y to x and x is heap-typed |
| Function parameter (heap-typed) | drop | end-of-function-body |

Failure modes to surface:

- **Match-arm bindings (heap-typed fields).** `(match s ((SInt 
  _ _ value) <body>))` binds `value` from the field at slot N
  of `s`. The arm body's reachability of `value` is the same
  shape as a let-bound variable; R-d-scope drops it at arm
  end. Same analysis as let bindings.
- **Pattern destructuring let.** T3-introduced shape:
  `(let (a b) (tuple x y) ...)`. Binds a and b from
  destructured slots. Same shape as match-arm bindings.
  R-d-scope at body end drops both a and b.
- **TVar reads where the same name is read multiple times.**
  Each TVar read is a separate use; R-d-scope drops at
  scope-end regardless of how many reads. Each read's vid is
  the binding's vid; refcount stays at the binding's refcount;
  the drop at scope end dec's once. Sound.

R-d-scope's reachability assumptions hold cleanly against
T14b.A's heap-pointer flow. **No substrate forces a separate
last-use-analysis tier as a precondition for Perceus.** Per
finding 2's reframing, the question reduces to whether
Perceus's reuse-pair recognition itself is one-tier-or-two
substrate (an arc-internal question for T16's PROPOSAL).

### 1.3 What T14b.A provides for T15

- **`emitTuple` (line 5015)** — the one site where
  `(data ...)` constructor bodies allocate. Extending it with
  refcount-header allocation covers all 54 constructor sites.
- **`emitClosurePtr` (line 5282)** — the one site where
  closure records allocate. Extending it with
  refcount-header allocation covers TFnRef and TLambda
  value-position emit.
- **`emitGetField`'s slot offset arithmetic** — `getField v
  <slot>` lowers to `loadI64 (iadd v (imul slot 8))`. With the
  header at offset 0 and tag at offset 8, the existing slot
  arithmetic shifts by +8 bytes uniformly: `loadI64 (iadd v 
  (imul (iadd slot 1) 8))`. One arithmetic adjustment in
  emitGetField; mechanical.
- **`(extern "malloc" ...)` at line 164** — already declared.
  T15 adds `(extern "free" ...)` alongside.
- **The synthesizer pipeline (`expandVariant` → `synthCtorDefn`
  → `synthCtorBody` → `synthFieldAccessor`)** — already
  generates per-type constructor and accessor defns at expand
  time. T15 extends this pipeline to also generate per-type
  drop defns (`talmaDrop<TypeName>`) that walk slot types and
  recursively dec heap-pointer-typed slots.
- **Type information at every `(data ...)` instance.** Slot 0
  of the payload is the tag; slots 1..N
  are the variant's fields. The variant-table (vt) maps
  (np, nl) → variant entry holding the field-type list.
  Per-type drop defns read this at synthesis time, not at
  runtime.
- **typeCheck infrastructure for distinguishing heap-typed
  slots from primitive slots.** T9's tIsLong / tIsNoreturn
  helpers; tEq's structural rules. The drop-defn synthesizer
  uses Type values directly to decide which slots get
  recursive-dec.
- **Cranelift `iadd` / `loadI64` / `storeI64` builtins.** No
  new Cranelift integration needed; RC primitives lower
  through existing builtins.

### 1.4 What T15 needs to add

- **`(extern "free" ((p ptr)) ptr)`** at the top of T15.A's
  source. Used by `talmaDrop<TypeName>` defns when refcount
  reaches zero.
- **Negative-offset header allocation extension at
  `emitTuple` and `emitClosurePtr`** (per §4). emitTuple
  partitions on `(fnSigRet (ecSig ctx))` per §4.2 F-1:
  DataType return → constructor body → allocate `(1 + N) * 8`
  bytes, install `iconst.i64 1` (initial refcount) at base+0,
  fields at base+8+, **return base + 8** (payload pointer).
  Non-DataType return → raw tuple → T14b shape preserved
  (allocate `N * 8`, return base, no header). emitClosurePtr
  always installs the header (every closure record is
  RC-tracked per T13 R1): `(1 + nCaps + 1) * 8` bytes,
  refcount + fn_ptr + captures, return base + 8.
- **`emitGetField` unchanged.** All 93 hand-written getField
  sites and synthesized accessors read forward from the
  payload pointer at the same offsets they always have.
  The header is invisible to readers per the negative-offset
  shape.
- **RC primitives synth defns in T15.A's source.** Two
  defns:
  - `(defn talmaIncRc ((p ptr)) ptr ...)` — load+iadd+store.
  - `(defn talmaDecRc ((p ptr)) i64 ...)` — load+isub+store,
    return new refcount.
  The initial-rc store (iconst.i64 1 at base+0) is inlined in
  emitTuple / emitClosurePtr; no talmaInitRc defn.
- **Per-type drop defns synthesized by `expandVariant`.** For
  each `(data Foo (V1 ...) (V2 ...) ...)`, generate a
  `talmaDropFoo` defn that:
  1. Calls `talmaDecRc p` (reads refcount at p-8); if result
     > 0, return.
  2. Reads the tag at offset 0 of the payload (the `(getField
     p 0)` shape).
  3. Switch on the tag; per variant, walk slot types and for
     each heap-typed slot (DataType-named) direct-call
     `talmaDrop<SlotType>` on the slot's value by name.
  4. Call `free` on `p - 8` (allocation base).

  Synthesis at expandVariant time means the drop defns sit in
  programDefns alongside constructors and accessors;
  collectRefs picks them up; emit produces them naturally.
- **Compiler-injected drop calls at scope ends.** At emit time,
  every `(let name val body)` whose val type is heap-typed
  emits a `talmaDrop<TypeName> name` call after `body` evaluates
  but before the let returns. Function-body parameters whose
  types are heap-typed get a drop call before the function
  returns its result. Tail calls don't drop their parameters
  (they're transferred to the callee).
- **Compiler-injected inc calls at sharing sites.** At emit
  time, every `(let y x ...)` where x is a heap-typed TVar and
  y aliases it bumps x's refcount. Every TLambda capture-as-
  stored bumps the captured value's refcount.

### 1.5 What T15 does NOT introduce

- **Atomic RC ops.** Plain load+iadd+store; Talma is single-
  threaded. Concurrency support is a much later arc; non-atomic
  now doesn't impose threading cost across tiers per
  [[feedback-option-preservation-not-deferral]] — it's a single-
  tier substrate change at the RC primitive level when it
  arrives.
- **Reuse-on-refcount-one analysis.** T16's substrate.
- **Last-use analysis (R-d-last-use).** Per §1.2: R-d-scope's
  reachability assumptions hold against T14b.A; R-d-last-use
  isn't a precondition for Perceus.
- **New IR nodes.** No new Term variants. RC discipline lives
  entirely at emit + synth-defn synthesis.
- **New surface forms.** No new keyword. Source unchanged.
- **bufNew / listNew / lex-state tuple migration.** Per Q3
  settlement: untagged-tuple migration carries forward.

## 2. Framing-level discipline (per [[feedback-audit-framing-level]])

Per the auditor's owed work: name framing-levels per substrate
change.

| Substrate change | Source | IR | Emit | Synth |
|---|---|---|---|---|
| Negative-offset header allocation (refcount at base+0; payload at base+8; payload pointer returned) | — | — | **emitTuple** partitions on ecSig.ret (F-1): DataType → header + payload at base+8; non-DataType → no header, T14b shape. **emitClosurePtr** always installs header (every closure RC-tracked per T13 R1) | — |
| `emitGetField` unchanged | — | — | reads forward from payload pointer at offset 0+; header invisible to readers | — |
| Inc at sharing sites | — | — | **emit-time injected** at TLet binding heap-typed TVar; emit-time injected at TLambda capture-store; reads p-8 for refcount | — |
| Drop at scope-end | — | — | **emit-time injected** at end of TLet body, end of function body; emits a direct `(talmaDrop<TypeName> v)` name-call (the binding's static type names the walker). Lifecycle is type-driven: only fired for DataType / FnType bindings; raw tuples (Long-typed) skip it. | — |
| RC primitive defns (talmaIncRc / talmaDecRc) | T15.A's source | — | — | hand-written; operate on p-8 |
| Per-type drop synthdefns (talmaDropToken, talmaDropTerm, ...) | — | — | — | **expandVariant** generates one per `(data ...)` type; decs refcount; on zero, switches on tag at payload offset 0 and direct-calls talmaDrop<FieldType> on each heap-typed field; frees at p-8 |
| Per-defn drop synthdefns (per lifted lambda, per TFnRef target) | — | — | — | **liftLambdas** generates one per lifted defn; direct-calls talmaDrop<CaptureType> on each heap-typed capture (read from DefnEntry.captures); frees at p-8 |
| Drop dispatch | — | — | — | **synthesized direct name-calls.** No runtime drop dispatch, no drop_helper slot, no `call_indirect`: every drop target's static type is known at synthesis time, so each walker calls the next walker by name. Mutual recursion is by direct name. |
| Free extern | T15.A's source | — | — | — |
| Memory-behavior smoke test | — | — | — | (instrumentation in talmaIncRc / talmaDecRc) |

All substrate changes live at emit + synth-defn synthesis. No
source-level surface changes; no new IR nodes. Per finding 2:
because all substrate is emit + synth, the migration into all
54 constructor sites + 2 closure sites happens automatically
from self-compilation; no separable migration tier exists at
the source level.

## 3. The four-condition lifecycle, restated for emit

This section names *when* RC ops fire (the four emit-time
decisions). §4 names *how* drop runs once the scope-end
condition fires (a synthesized direct `talmaDrop<TypeName>`
name-call; no runtime dispatch).

T15's compiler-injected lifecycle has four emit-time decisions:

```
inc-required-at-binding-site =
   value type is heap-typed (DataType or FnType)
&& binding aliases (name binds to existing TVar / TFnRef
                      callee result that the caller still holds)

drop-required-at-scope-end =
   bound value type is heap-typed
&& binding's last syntactic use is within this scope
&& binding wasn't tail-transferred to a callee

inc-on-capture-store =
   captured value type is heap-typed
&& closure record allocation is fresh

inc-on-arg-passing-to-non-tail-call =
   arg type is heap-typed
&& callee captures (callee's parameter outlives this call)
```

The introducer-tier substrate audit narrowing: T15.A's surface
doesn't have value-level mutation; every binding is let-bound
and reads its source by name. Conservative inc-everywhere-
on-share + drop-everywhere-at-scope-end is sound. The
discipline:

- **Inc at every TLet binding heap-typed value where val is a
  TVar or TFnRef.** A fresh-construction val (TTuple, TLambda
  introducer with captures, TCall returning a heap value)
  doesn't need inc — its refcount starts at 1.
- **Drop at every TLet body's end where the bound type is
  heap-typed.** Conservative; even if the bound name was
  tail-transferred, the dec-then-inc cancels out at the
  lifetime boundary.
- **Inc at every TLambda capture store** (per-capture).
- **Drop at every function-body end for heap-typed parameters
  before returning the result** (unless the function tail-
  transfers — then the parameter's refcount transfers to the
  callee).

A future tier (R-d-last-use refinement, possibly required
before T16's Perceus or possibly absorbed into T16) tightens
this: dec at last-syntactic-use rather than scope-end. T15's
conservative discipline is correct (refcounts balance) at the
cost of holding values longer than necessary.

## 4. Drop discipline and heap-shape layout uniformity

The audit finding the smoke test (MT-2) verifies: instrumented
inc/dec counters read zero at compile end. The substrate
condition for this to hold:

- Every fresh allocation (emitTuple's malloc, emitClosurePtr's
  malloc) counts +1.
- Every inc counts +1.
- Every dec counts -1.
- Every free counts -1 (the dec that triggered it).

Sum-zero condition: every fresh allocation matches some final
free. The compiler-injected discipline ensures this if and
only if every heap-typed binding's drop-call fires. The
discipline above is exhaustive:

- TLet body end → drop the let-bound value.
- Function body end → drop heap-typed params.
- Closure record full-drop (when refcount drops to zero) →
  recursive-dec each captured slot.
- Tagged-tuple full-drop (when refcount drops to zero) →
  recursive-dec each heap-typed slot.

The recursive-drop walk is per-type. `talmaDrop<TypeName>`
generated by expandVariant reads the variant table at synth
time to know which slots are heap-typed. Walks them; calls
`talmaDrop<SlotType>` on each heap-typed slot's value by direct
name; finally calls `free`. No runtime drop dispatch: every
field's static type is known at synthesis (all heap-typed
fields are DataType-named — Term, Type, CallConv, CoreType,
FnSig — none is FnType-typed), so the next walker is named, not
loaded.

For closure records (synthesized by emit, not declared via
`(data ...)`): the captures' resolved types live in
`DefnEntry.captures` (populated at lift, line 3157). The
per-defn drop walker reads that list at synth time — same
static-type guarantee — so it too direct-calls
`talmaDrop<CaptureType>` by name. No metadata is encoded in
the closure record itself; none is needed.

### 4.1 The negative-offset header

Substrate finding (mid-implementation, 2026-05-29). The
positive-offset layout (header at slot 0, payload shifted to a
positive offset) doesn't survive read-side substrate audit:
T14b.A's compiler hand-writes `(getField <heap-value> <slot>)`
at 93 sites to read constructor-type tags and fields (sTag,
the tEq Type walk, typeToEmitTag, CallConv reads,
recoverIndirectCallSig's Term-tag read at slot 0, every match
arm's binding extraction). Shifting all read-side offsets
misses the hand-written sites — emit's flat `idx*8` arm can't
distinguish raw from tagged at the read side; the synthesized
accessors are not the only readers.

The fix: **negative-offset header.** Allocate
`(1 + payload_slots) * 8` bytes; store the refcount at the
malloc base; return `base + 8` (the **payload pointer** `p`).
The header is a single slot — `[refcount at p-8 | payload at
p+0...]`. `emitTuple` and `emitClosurePtr` return `p`, not the
allocation base. All `getField` reads forward from `p` and
never see the header — the 93 hand-written getField sites stay
unchanged. Closure record's `fn_ptr` stays at offset 0 of the
returned pointer (T13 R1 dispatch and T14b's
recoverIndirectCallSig unchanged). Raw tuples remain headerless
(allocation base IS the returned pointer). There is no
drop_helper slot: drop walkers are reached by synthesized
direct name-calls, not by a stored fn_ptr (see §4.4).

```
Tagged tuple allocation:
  base:  [refcount] [tag] [f_0] [f_1] ... [f_N]
                    ^
                    └── returned pointer p

  callers see: p[0] = tag, p[8] = f_0, ... (unchanged from T14b)
  inc/dec/drop: read p[-8] (refcount); free target is p-8

Closure record allocation:
  base:  [refcount] [fn_ptr] [cap_0] [cap_1] ... [cap_N]
                    ^
                    └── returned pointer p (closure handle)

  recoverIndirectCallSig: p[0] = fn_ptr (unchanged from T13 R1)
  emitTailCallIndirect:   loads p[0] for fn_ptr (unchanged)
  inc/dec/drop:           read p[-8] (refcount); free target is p-8

Raw tuple (bufNew, listNew, lex-state, parser pp):
  base:  [f_0] [f_1] ... [f_N]
         ^
         └── returned pointer p (allocation base; no header)

  callers see: p[0] = f_0, p[8] = f_1, ... (unchanged from T14b)
  no inc/dec/drop (Long-typed values; lifecycle skips them)
  leaks as today — out of scope
```

### 4.2 fnSigRet F-1: type-driven discrimination at allocation

Sub-decision settled (mid-implementation substrate audit,
2026-05-29). The discriminator at emitTuple is **the
enclosing defn's declared return type** — `(fnSigRet (ecSig
ctx))`. ecSig is already in ecCtx; no vt-threading needed; no
slot-0 inspection; no name-pattern recognition. emit is
ecSig-driven.

The partition (F-1):

- **`fnSigRet (ecSig ctx)` is a DataType:** TTuple is a
  constructor body. Allocate `(1 + N) * 8` bytes; install
  `iconst.i64 1` (initial refcount) at base+0; fields at
  base+8+; return base+8 (payload pointer).
- **`fnSigRet (ecSig ctx)` is anything else (Long, Ptr,
  noreturn, FnType, etc.):** TTuple is a raw scratch tuple
  (bufNew, listNew, lex-state, parser pp, etc.). Allocate
  `N * 8` bytes; T14b shape preserved; return base directly.
  No header; no refcount; no RC overhead.

### 4.3 Substrate verification of the F-1 partition

**Claim:** every TTuple in a DataType-returning defn body in
T14b.A is a constructor body; every TTuple in a non-DataType-
returning defn body is a raw scratch tuple. The F-1 partition
is exhaustive against T14b.A's substrate.

Verified mid-implementation (2026-05-29) via two passes:

(a) **Hand-written DataType-returning user defns.** Three
    exist in T14b.A:
    - `tokAt:1187` — body `(listGet toks i)`, no TTuple. Clean.
    - `fnSigToFnType:2870` — body chain ends at TCall to
      synthesized `fnType` constructor (which IS a constructor
      body — the TTuple lives inside `fnType`'s synthesized
      defn body, not inside `fnSigToFnType`'s body). The
      `(let buf (malloc ...))` allocation is direct malloc,
      not `(tuple ...)`. No raw scratch TTuple. Clean.
    - `fnTypeToParamFnSig:5708` — body chain ends at TCall to
      synthesized `fnSig` constructor. No internal TTuple.
      Clean.

(b) **Synthesized DataType-returning constructor defns.**
    All 54 are built at runtime by `synthCtorDefn`:1420 with
    body `(tuple (tagV) f1...fN)` — the canonical constructor
    body. By construction, every TTuple inside their bodies
    IS the constructor body. Clean.

(c) **Non-DataType-returning defns with internal TTuple.**
    78 i64-returning defns contain `(tuple ...)`: bufNew,
    bufGrow, listNew, listGrow, lex-state emitters, parser
    pp, accessor synthesizers, gensym helpers. None of them
    return DataType; under F-1 they emit raw scratch tuples.
    Clean.

(d) **Edge case: DataType value constructed and returned via
    Long bridge.** T10b2b's narrowed structural bridge
    (heterogeneous-array Long↔DataType at type-check time)
    means a value of DataType might flow through a Long-typed
    slot in some heterogeneous-array contexts. But these
    sites are *value passing*, not *value construction*: the
    construction TTuple is in the constructor body whose
    enclosing defn returns DataType. The bridge only affects
    type-checking of value flow, not where TTuples are
    structurally located. Clean.

The F-1 partition is exhaustive and correct against T14b.A.

> **Substrate finding (mid-implementation, 2026-05-29).**
> The previous I-0 sub-decision (uniform header on every
> tuple) was substrate-grounded but not substrate-optimal:
> raw tuples don't need headers because non-DataType-returning
> defns are exactly the raw-tuple-emitting set. fnSigRet F-1
> partitions cleanly without runtime cost. Per
> [[feedback-decisions-against-current-state]]: this is a
> new decision against new conditions (the substrate audit
> against T14b.A's three DataType-returning user defns) —
> not a reversal of I-0. I-0 was right against I-0's
> conditions ("emit type-blind, don't add discrimination
> machinery"); fnSigRet is right against the verified
> substrate ("the discriminator is already in ecSig, no
> machinery to add").

### 4.4 The cleanest emitTuple body under F-1

```
emitTuple(t):
  retTy ← fnSigRet(ecSig(ctx))
  if retTy is DataType:
    base   ← malloc((1 + N) * 8)
    store iconst.i64 1 at base+0  ; refcount slot
    for i in 0..N-1:
      store els[i] at base+8+i*8
    return base + 8               ; payload pointer
  else:
    ; raw tuple: T14b shape preserved
    base ← malloc(N * 8)
    for i in 0..N-1:
      store els[i] at base+i*8
    return base                   ; allocation base = payload pointer (no header)
```

No vt. No slot-0 inspection. No name-prefix pattern. No
drop_helper install — the per-type walker is reached by a
synthesized direct name-call, not a stored fn_ptr. The
discriminator is "does this defn return a DataType" — already
in ecSig, already at emit time. Constructor bodies have
DataType return types; raw-tuple-returning defns return Long
(or Ptr, or other non-DataType).

**This is the F-1 resolution path. Implementation proceeds on
F-1.**

### 4.4b Drop walker bodies

Per-type drop synthdefn (synthesized at `expandVariant`):

```
(defn talmaDrop<TypeName> ((p ptr)) ptr
  (let new (talmaDecRc p)
    (if (icmpGt new 0)
        p
        (let _ (dropFields p <typeMetadata>)
          (let _ (free (isub p 8))
            p)))))
```

Where `dropFields` walks variant-table type info (known at
synth time from vt) — switch on the tag (read at p+0);
per-variant, for each heap-typed field direct-call
`talmaDrop<FieldType>` on that field's value by name. Every
heap-typed field is DataType-named (Term, Type, CallConv,
CoreType, FnSig — verified exhaustively; none is FnType-typed),
so the callee name is known at synth time; no runtime dispatch.
The `(free (isub p 8))` frees the allocation base (payload
pointer minus the one-slot header).

Per-defn drop synthdefn (synthesized at `liftLambdas`): same
shape but the field walk reads capture-types from the lifted
`DefnEntry.captures` list (compile-time known — read the
lift-populated list, not the synthetic `__closure` param). For
a no-capture lifted defn (the trivial case): just talmaDecRc +
free.

Mutual recursion is by direct name-call; no indirection, no
builtin. This is what makes T15 bridge-free (§7): the walkers
are ordinary synthesized defns in pure T14b vocabulary.

### 4.5 Layout summary

```
                    base          payload
Tagged tuple:       [refcount]    [tag | f_0 | ... | f_N]
                    ↑             ↑
                    free target   returned pointer p
                    (p - 8)       (callers read forward)

Closure record:     [refcount]    [fn_ptr | cap_0 | ... | cap_N]
                    ↑             ↑
                    free target   returned pointer p
                    (p - 8)       (T13 R1 unchanged)

Raw tuple:          [f_0 | f_1 | ... | f_N]
                    ↑
                    returned pointer p (no header; no RC tracking)
```

Allocation sizes:
- Tagged tuple (N fields): `(1 + N) * 8` bytes; payload
  pointer at base + 8; first field at offset 0 of payload
  (offset 8 of base — but base never escapes).
- Closure record (nCaps captures): `(1 + nCaps + 1) * 8`
  bytes; payload pointer at base + 8; fn_ptr at offset 0 of
  payload.
- Raw tuple (N fields): `N * 8` bytes; no header.

emitGetField's slot arithmetic: **unchanged from T14b**.
`(getField v idx)` lowers to `loadI64 (iadd v (imul idx 8))`
at offset 0+. The header is invisible to readers.

emitTailCallIndirect / recoverIndirectCallSig: **unchanged
from T14b**. `cwiLoadOff cw vCallee 0` reads fn_ptr at offset
0 of the closure pointer.

What changes in emit:
- emitTuple: partition on ecSig.ret; for constructor body,
  allocate base + install refcount + return base + 8; for raw
  tuple, T14b shape.
- emitClosurePtr: always install refcount; return base + 8.
- Compiler-injected inc/dec at sharing/scope sites: read
  p - 8 for refcount; drop is a synthesized direct
  `talmaDrop<TypeName>` name-call; the walker frees (p - 8).

## 5. Memory-behavior smoke test — owed shape

Per §4.2 + §10.1's MT-1+MT-2 minimum. Two test programs ride
the freeze gate:

### MT-1: leak detector via valgrind

Standard freeze gate's factorial.talma compiled by T15.A's
binary, run under `valgrind --leak-check=full`. Pass criterion:
zero "definitely lost" or "indirectly lost" bytes.

T14b.A under valgrind: every malloc leaks. Resident set grows
through compilation; final report shows ~all of compiler's
heap usage as definitely-lost. Numerical evidence for the
compile-and-write-out cycle isn't critical at this tier — the
discriminator is "any leaks vs no leaks."

T15.A under valgrind: zero leaks if the discipline holds.
The discriminator for "discipline holds" is exactly this test.

### MT-2: refcount balance via instrumentation

`talmaIncRc` and `talmaDecRc` increment a global counter on
each call. At main exit (just before `(exit ...)`), assert the
counter equals zero. If not zero, print to stderr and exit
with non-zero status.

The instrumentation lives in T15.A's source as part of the
synth defns. The counter is global mutable state — but Talma's
only mutable state is libc-allocated buffers (`storeI64` into
malloc'd memory). The counter is itself a malloc'd 1-slot
buffer initialized at program start, dropped at exit (or
leaked alongside the exit syscall — either way doesn't affect
the assertion).

The smoke test passes if T15.A self-compiled produces a binary
that, when run on factorial.talma, shows the counter at zero
at exit. The test program is the standard freeze-gate factorial
input; the assertion is built into talmaIncRc/talmaDecRc.

### MT-3 (supplementary): bounded heap

`prlimit --as=<size>` runs T15.A's binary on factorial.talma.
The size is chosen so T14b.A would exceed it (compute via
T14b.A's peak resident set + margin). T15.A passes; T14b.A
fails. Discriminates "RC actually reclaims" from "RC mechanics
fire but no reclaim happens."

Not part of the freeze-gate minimum; supplementary evidence.

### Test infrastructure

The MT-1 test runs through a new `tools/freeze-gate-mem.sh
<tier>` script that invokes valgrind. The MT-2 assertion is
in-binary (no external instrumentation needed). The MT-3 test
runs under prlimit if available.

Freeze gate's full set:
1. Build T15.A from frozen.clif.
2. T15.A self-emit equals frozen.clif (byte-identical).
3. Build T15.B from T15.A's self-emit.
4. T15.B self-emit equals T15.A's self-emit (strong fixed-
   point).
5. factorial.talma → exit 120.
6. hello.talma → "hello, world\n", exit 0.
7. **NEW (MT-1):** factorial.talma under valgrind → zero
   leaks.
8. **NEW (MT-2):** built into factorial.talma run via
   instrumented talmaIncRc / talmaDecRc → counter zero at
   exit.

## 6. Diff budget

Audit-time estimate by site:

- `emitTuple` extension (F-1 partition on ecSig.ret;
  DataType return: install refcount at base+0, return
  base+8; non-DataType return: T14b shape preserved):
  ~25 LOC.
- `emitClosurePtr` extension (negative-offset header
  allocation; install refcount at base+0; return base+8):
  ~15 LOC.
- `emitGetField`: **0 LOC** (unchanged — header invisible
  to readers per the negative-offset shape).
- ecCtx changes: **0 LOC** (emit stays ecSig-driven;
  ecCtx unchanged from T14b.A).
- `emitTLet` and `emitFunction` drop-call injection: ~30 LOC
  spread across the two sites + new helper.
- `emitTLet` inc-call injection at TVar-aliased TLet bindings:
  ~10 LOC.
- `expandVariant` extension to also generate drop defn:
  ~25 LOC + ~30 LOC for the `synthDropDefn` helper.
- `liftLambdas` extension to also generate per-lifted-defn
  drop helper: ~25 LOC.
- RC primitive synth defns (talmaIncRc, talmaDecRc):
  ~15 LOC (already landed). Initial-rc store inlined in emit.
- Instrumentation for MT-2 (counter + assertion): ~25 LOC
  including the global-state buffer setup.
- `(extern "free" ...)` declaration: 1 LOC (already landed).
- Comment blocks documenting the lifecycle discipline + the
  framing-level rationale: ~50 LOC.

**Total estimate: ~255 LOC of net source change.** Within the
runtime-semantics arc's §4.2 2× budget allowance (~1000 LOC
soft cap). Well above a normal tier; runtime-semantics class.
Per the negative-offset reframe (2026-05-29), emitGetField
stays unchanged and the 93 hand-written getField sites in
T14b.A's source require no migration. Per the F-1 sub-
decision (fnSigRet-driven partition: DataType → header,
non-DataType → no header, T14b shape preserved), ecCtx stays
unchanged and raw tuples (78 i64-returning defns with
internal `(tuple ...)`) stay headerless — no per-raw-tuple
overhead.

## 7. Bridge-free (T11 / T14b precedent)

Per the audit reframe (2026-05-29) confirmed by both
falsifiers:

- **Falsifier 1 (RC primitives + extended emit functions
  typecheck under T14b.A):** confirmed. The synth defns
  (`talmaIncRc`, `talmaDecRc`) use only existing T14b.A
  vocabulary (`storeI64`, `iadd`, `isub`, `loadI64`, `let`,
  `_`, `ptr`); the extended `emitTuple` / `emitClosurePtr`
  bodies stay within T14b.A's surface (no new keyword, no
  new IR, no new builtin).
- **Falsifier 2 (drop walkers are bootstrappable as ordinary
  synthesized defns):** confirmed, and it is the load-bearing
  reason for the no-builtin decision. An earlier design routed
  drop through a `refDrop` builtin that the universal
  dispatcher (`talmaDrop`) called in its own body. But the
  two-build check compiles T15's source with the **parent**
  (T14b.A), which has no `refDrop` — and emit typechecks
  *every* defn in source, so the dispatcher body
  `(refDrop p)` fails `unknown function` under the parent. A
  new emit-only builtin that the compiler's own source must
  call is structurally un-bootstrappable. The settled design
  removes the builtin entirely: drop is a set of synthesized
  per-type/per-defn `talmaDrop<T>` walkers that direct-call
  each other and `free` by name — all in T14b.A vocabulary
  (`getField`, `switch`, `isub`, `free`, direct `(name args)`
  calls). Every drop target's type is statically known at
  synth time (all heap-typed fields are DataType-named;
  closure captures carry resolved types in `DefnEntry.captures`),
  so no runtime dispatch is needed. The walkers bootstrap like
  any other synthesized constructor/accessor defn.

T15 is bridge-free. The build path is the standard single-seed
bootstrap that freeze-gate.sh already runs:

```
frozen.clif (T15 seed)
    │ assembled by Rust assembler
    ▼
T15.A binary
    │ self-emits talma_tier15/src/compiler.talma
    │ (T15.A's emit produces RC-discipline output)
    ▼
T15.A's self-emit  ==  frozen.clif (byte-identical fixed-point)
    │ assembled by Rust assembler
    ▼
T15.B binary
    │ self-emits talma_tier15/src/compiler.talma
    ▼
T15.B's self-emit  ==  T15.A's self-emit (strong fixed-point)
```

The "previous-binary-can't-compile" case applies only to
new-surface introducer tiers (T12's `kwFn`, T13's capture
syntax that broke the parser, T14a's `kwFnRec`). T15 doesn't
introduce surface forms; T14b.A's parser/elab/typeCheck handle
T15.A's source unchanged.

The intermediate T14b.A → T15.A → frozen.clif step is
internally leaky (T14b.A doesn't RC its own allocations
during the build), harmless: the leaked memory is the build
process's resident set, reaped by the OS at exit. The MT-1 /
MT-2 smoke tests run on the **post-freeze T15.A binary**, not
on the intermediate binary that produced it. T15.A's emit
discipline is what gets verified.

This matches T11 and T14b precedent (both bridge-free; both
landed by extending emit semantics without surface change).
The closures-arc texture lessons (#1: pre-flight substrate
verification breaks the audit-time-framing-tends-to-
underspecify pattern) apply: the bridge-free finding came
from pre-flight verification of falsifiers 1 and 2 against
T14b.A source, not from mid-implementation discovery.

## 8. Dogfood — automatic from emit

Per finding 2's dissolution: T15's emit-injected RC discipline
applies to all 54 constructor sites + 2 closure sites in T15.A's
own source automatically. There is no separable "dogfood site"
to point at — the entire compiler is the dogfood.

The freeze observable for the dogfood is:
- frozen.clif at T15 contains the refcount-header allocations,
  initial-rc stores, drop calls, inc calls.
- MT-1 (valgrind) shows zero leaks running the freeze-gate
  factorial.
- MT-2 (in-binary instrumentation) shows zero refcount imbalance.

The arc's payoff at this tier: compiler.talma's previously-
leaking heap (every Term, every Surface, every (data ...)
instance under T14b.A) is now refcounted with all references
balanced.

## 9. Audit asks

Decisions to settle before T15 implementation begins:

1. **(§1.1) Migration set.** All 54 variants across 11 types.
   Audit's call: confirmation, or substrate-correction.

2. **(§1.2) Heap-pointer flow.** R-d-scope assumption holds
   against T14b.A; per-tier introducer-tier scope. R-d-last-use
   isn't a precondition for T16 Perceus. Audit's call:
   confirmation, or substrate-correction.

3. **(§1.4) RC primitive shape: R-p-synthdefn purely (3-line
   non-atomic synth defns in T15.A's source).** Per ARC-PROPOSAL
   §10.1's R-p-builtin-or-R-p-synthdefn settlement, T15
   recommends synthdefn over builtin because:
   - Talma is single-threaded; non-atomic load+iadd+store is
     correct.
   - Synthdefn dogfoods the introducer's own RC against itself
     (the RC primitives are RC-discipline-relevant).
   - No new Cranelift integration needed.
   - Atomic promotion when concurrency arrives is a single-
     tier substrate change at the synth level.
   Audit's call: confirmation, or substrate-correction.

4. **(§4) Heap-shape layout: negative-offset header with
   F-1 fnSigRet-driven partition.** Allocation under
   `[refcount at base+0 | payload at base+8...]` (single-slot
   header; no drop_helper slot); emitTuple partitions on
   `(fnSigRet (ecSig ctx))`: DataType return → constructor
   body → refcount + payload-at-base+8, return base+8;
   non-DataType return → raw tuple → T14b shape preserved
   (no header, return base). emitClosurePtr always installs
   the refcount header (every closure record is RC-tracked per
   T13 R1). getField sites and recoverIndirectCallSig stay
   unchanged (header invisible to readers; raw tuples have no
   header to be invisible). Drop is reached by synthesized
   direct name-call, not a stored fn_ptr. F-1 partition
   verified exhaustive against T14b.A substrate per §4.3
   (zero DataType-returning user defns contain raw scratch
   TTuples). Audit's call: ratification.

5. **(§5) Smoke test: MT-1 + MT-2 minimum, MT-3 supplementary.**
   Per ARC-PROPOSAL §10.1 settlement. Audit's call: ratification,
   or test-shape refinement.

6. **(§7) Bridge-free.** Both falsifiers confirmed (RC
   primitives + extended emit typecheck under T14b.A; drop
   walkers bootstrap as ordinary synthesized defns with no
   new builtin). The no-builtin decision is forced, not
   merely preferred: an emit-only `refDrop` builtin called
   from the compiler's own `talmaDrop` body fails to compile
   under the parent (verified — `unknown function` at the
   dispatcher body), because emit typechecks every defn in
   source. Build path is the standard single-seed bootstrap —
   T14b.A → T15.A → frozen.clif → T15.B → strong fixed-point.
   Precedent: T11 and T14b (both bridge-free; both extended
   emit semantics without surface change). MT-1 / MT-2 smoke
   tests run on post-freeze T15.A binary. Audit's call:
   ratification.

7. **(§3) Conservative inc/dec discipline at the introducer:
   inc-everywhere-on-share + drop-everywhere-at-scope-end.**
   Soundness argued from let-immutable surface; refinement to
   last-use is a future-tier concern. Audit's call.

8. **Tier scope: T15 is plain RC only; Perceus follows in
   T16.** Per ARC-PROPOSAL §10.1's S-2 collapse. Audit's call.

   No precondition forces a split. If implementation surfaces
   substrate the audit-time framing missed (the closures arc
   pattern: emit-side substrate detail audit-time framing
   tends to underspecify, per T11/T12/T13/T14a precedent —
   broken by T14b's pre-flight verification), resolve in-tier
   per [[feedback-stop-point-pushback]].

Plus the meta-questions:

9. **Findings status — through three audit passes
   (2026-05-25 / 2026-05-27 / 2026-05-29).**
   - **First-pass arc-shape audit finding 2** (S-2-vs-S-4
     reframing as reachability-refinement question):
     **resolved.** R-d-scope holds; no separable migration
     tier; S-2 and S-4 collapse to same tier-shape.
   - **First-pass arc-shape audit finding 3** (R-p-extern
     off the option-space): **ratified.** §1.4 R-p-synthdefn
     is the chosen path within the audit-resolved option-
     space.
   - **Second-pass per-tier audit finding 1** (variant
     count): §1.1 migration set count corrected from 56 to
     **54** (table reconciled against source per audit
     recount). Mechanism unchanged — all variants of all
     eleven `(data ...)` declarations route through
     `emitTuple`. Substrate-honest framing preserved.
   - **Second-pass per-tier audit finding 2** (layout
     uniformity): D-cl-uniform recommendation landed at the
     second audit pass after surfacing the +16-vs-+8
     asymmetry. Subsequently superseded — see third-pass
     finding below.
   - **Third-pass mid-implementation finding** (negative-
     offset reframe, 2026-05-29): the positive-offset
     D-cl-uniform shape doesn't survive read-side substrate
     audit. T14b.A's compiler hand-writes 93 getField sites
     reading constructor-type tags/fields (sTag, tEq Type
     walk, typeToEmitTag, CallConv reads, recoverIndirect-
     CallSig's slot-0 read, every match-arm binding
     extraction). Shifting all read offsets by +16 misses
     the hand-written sites; emit's flat `idx*8` arm can't
     distinguish raw from tagged at the read side. **Fix:
     negative-offset header.** Allocation produces
     `[drop_helper at base+0 | refcount at base+8 | payload
     at base+16...]`; allocators return the payload pointer.
     getField unchanged. Closure fn_ptr unchanged at offset
     0. The third-pass finding came from pre-flight
     verification of falsifiers 1 and 2 against T14b.A
     source per closures-arc texture lesson #1.
   - **Third-pass sub-decision** (I-0 uniform-header-no-
     discrimination, 2026-05-29): emitProgram receives the
     Program (line 5948), not vt — so vt-threading for I-1
     would touch every emit call site. I-0 ratified: uniform
     header on every tuple; raw tuples carry an inert header
     (refcount=1, drop_helper=0); lifecycle is type-driven.
     **Subsequently superseded by fourth-pass finding below.**
   - **Fourth-pass mid-implementation finding** (fnSigRet F-1
     partition, 2026-05-29): substrate audit against T14b.A
     verified that every TTuple in a DataType-returning defn
     body IS a constructor body, and every TTuple in a non-
     DataType-returning defn body is raw scratch.  Three
     hand-written DataType-returning user defns (tokAt:1187,
     fnSigToFnType:2870, fnTypeToParamFnSig:5708) — none
     contain `(tuple ...)`. 78 i64-returning defns contain
     `(tuple ...)` — all raw-tuple-emitting set. F-1
     partitions cleanly: emitTuple reads
     `(fnSigRet (ecSig ctx))`; DataType → install header,
     return base+16; non-DataType → T14b shape preserved.
     Raw tuples stay headerless. ecCtx unchanged; emit is
     ecSig-driven not type-blind; per-raw-tuple overhead
     dropped to 0 bytes. Per
     [[feedback-decisions-against-current-state]] this is a
     new decision against new conditions (verified substrate
     audit), not a reversal of I-0. §4.2 + §4.3 + §4.4
     fully rewritten; §1.4, §2 framing-level table, §6 diff
     budget, §9.4 all updated.
   - **Fifth-pass mid-implementation finding** (drop_helper
     slot + refDrop builtin removed, 2026-05-30). The
     third/fourth-pass design carried a two-slot header
     `[drop_helper at base+0 | refcount at base+8]` and a
     `refDrop` builtin: an emit-only operation that loaded the
     raw drop_helper fn_ptr at p-16 and `call_indirect`ed
     through it, called from the body of a universal
     `talmaDrop` dispatcher. Two facts collapsed this
     apparatus:
     (a) **All drop targets are statically typed.** No
     data-type field is FnType-typed — every heap-typed field
     is a named DataType (Term, Type, CallConv, CoreType,
     FnSig) — and closure captures carry resolved types in
     `DefnEntry.captures` (line 3157). So every drop callee's
     type is known at synth time; the drop walk is pure
     synthesized direct name-calls. Runtime drop dispatch was
     solving a problem that doesn't exist.
     (b) **The builtin was un-bootstrappable.** The two-build
     check compiles T15's source with the parent (T14b.A),
     and emit typechecks *every* defn in source; the
     dispatcher body `(refDrop p)` failed `unknown function`
     under the parent (754:4). A new emit-only builtin that
     the compiler's own source must call cannot bootstrap.
     **Removed:** the drop_helper slot (header is now a single
     refcount slot; free target p-8, payload at p+0), the
     `refDrop` builtin (biRefDrop, its tc/isBuiltin/collectRefs/
     emit arms, emitBuiltinRefDrop, clTalmaDropName), and the
     universal `talmaDrop` dispatcher defn. Per
     [[feedback-retroactive-coherence]]: the drop_helper /
     refDrop apparatus was a real design state, raised and
     carried for two passes; it is recorded here as removed,
     not retconned as never-considered. §4.1, §4.2, §4.4,
     §4.5, §1.3, §1.4, §2, §6, §7, §9.4, §9.6 reconciled to
     the single-slot, builtin-free, direct-name-call shape.

## 10. Out of scope (deferred to future arcs / tiers)

Per [[feedback-option-preservation]] and ARC-PROPOSAL §9:

- **Perceus reuse-on-refcount-one analysis.** T16's substrate.
- **Last-use analysis (R-d-last-use).** Future-tier refinement
  of T15's R-d-scope. Not a precondition for T16.
- **Atomic RC primitives.** Future-tier substrate change when
  concurrency arrives.
- **Untagged-tuple migration (bufNew, listNew, lex-state).**
  Per Q3 settlement; carry-forward.
- **Real strings.** Per Q2 settlement; own arc.
- **Surface-shift, polymorphism/typeclass, effect rows, module
  system.** Future arcs.
- **Borrow / linearity / affine typing.** Future-tier type-
  system features; T15 commits to refcount semantics, not
  ownership-typing.
- **Pre-existing data-decl-without-malloc-extern crash.**
  Latent; T15 adds free as another extern; the crash narrows
  but the structural fix belongs alongside extern-validation
  work in a future tier.
- **Polymorphic array typing.** Project-level carry-forward.
- **Per-Term-position diagnostics.** Project-level carry-
  forward.
- **takesClosure discriminator imprecision.** Closures-arc
  carry-forward; T15 doesn't change behavior.
- **Extern-conv FnType surface.** Closures-arc carry-forward.

## 11. Carry-forwards after T15 freeze

After T15 freeze (introducer of runtime-semantics arc):

**Runtime-semantics-arc-internal carry-forwards:**
- **Perceus reuse-on-refcount-one analysis.** T16.
- **Last-use analysis refinement.** Future-tier when substrate
  forces it.

**Project-level carry-forwards (independent of arc):**
- **F-1 partition invariant: "no DataType-returning defn
  builds a raw internal `(tuple ...)`."** F-1's soundness
  depends on this; T14b.A satisfies it (verified per §4.3),
  but the invariant isn't enforced. A future tier adding a
  DataType-returning defn that constructs a raw internal
  scratch tuple would mis-header that scratch under F-1
  (treat it as a constructor body). Future-tier diagnostic
  options: (a) enforce structurally at typeCheck (reject
  DataType-returning defns whose body has TTuples not
  matching the canonical constructor-body shape); (b)
  promote raw-tuple sites in DataType-returning defns to
  use a synthesized non-DataType-returning helper; (c)
  rework the discrimination away from ecSig.ret if the
  invariant becomes load-bearing inconvenient. Known
  invariant; not a silent assumption.
- Bulk-dogfood / value-level-migration question. Closures-arc
  carry-forward.
- takesClosure discriminator imprecision. Closures-arc
  carry-forward.
- Extern-conv FnType surface. Closures-arc carry-forward.
- Polymorphic array typing. Basic-checking-arc carry-forward.
- Per-Term-position diagnostics.
- Pre-existing data-decl-without-malloc-extern crash. The
  T15 substrate adds free as another extern; the crash
  narrows further (data-decl in a program without malloc OR
  free) but the structural fix is future-tier.

**Substrate added by T15 that future tiers inherit:**
- **The single-allocation discipline applied at emit.**
  Generalizes uniformly to length-prefixed strings (real-
  strings arc), to any future type-tagged heap shape.
- **`talmaIncRc` / `talmaDecRc` primitive defns.** Available
  in T15.A's source for future tiers to extend (e.g. weak
  references via a per-allocation weak-counter slot).
- **Per-type drop synth-defn pattern.** Reusable for any
  future heap shape introduction.
- **Memory-behavior smoke test infrastructure (MT-1, MT-2).**
  Reusable for the strings arc and any future runtime-
  semantics tier per §4.2.
