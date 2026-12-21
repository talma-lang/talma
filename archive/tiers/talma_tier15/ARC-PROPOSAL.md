# T15+ proposal: arc-shape for runtime-semantics

This is an **arc-shape** PROPOSAL for the runtime-semantics arc
named in DESIGN.md §13 and invoked by §1.6's engine-level
commitments. It frames the work that lies between T14b's freeze
and the eventual landing of refcounted heap allocation with
reuse-on-refcount-one analysis. It does NOT commit to a per-tier
sequence; the introducer tier's per-tier PROPOSAL stages after
this arc-shape discussion resolves.

DESIGN.md §13 names the arc:

> **The runtime-semantics arcs.** Two distinct arcs, both per
> §4.2 (require memory-behavior smoke tests beyond fixed-point):
> ...
> - Memory model: a path from the current deliberate-leak
>   strategy to a refcounted runtime, with Perceus-style
>   reuse-on-refcount-one (per Koka and Lean 4's FBIP) on the
>   option-space rather than excluded. [...] Per §1.6 this is
>   one of the runtime-semantics arcs where Talma can lead
>   Fungal: Fungal has Perceus design-queued but unshipped, and
>   the experiment Talma runs feeds back to Fungal's eventual
>   decision.

DESIGN.md §1.6 names what the arc converges to at the engine
level. Two §1.6 commitments are load-bearing for this
ARC-PROPOSAL:

- **Single-allocation closure layout is decided.** §1.6 names
  closure layout as the worked example of the
  strip-implementation-accidents discipline. The destination
  shape is `[refcount | fn_ptr | captured_0 | captured_1 | ...]`
  in one allocation; the Rust-shaped `Box<RcPtr<T>>` composition
  is not on the option-space. The §1.6 anchor citation: Talma's
  typeCheck statically knows the FnSig at every TCallIndirect
  site (T11 substrate), so there is no `dyn Fn`, no
  object-safety, no need for the indirections Rust requires.
- **The arc converges to Perceus-shape RC.** §1.6's destination
  commitment names reuse-on-refcount-one analysis (per Koka and
  Lean 4 FBIP) as the engine model; the runtime-semantics arc
  is where the path lands. Anchor at this stage is the
  predecessor work directly (Koka, Lean 4) — Fungal sits at
  anchor level 5 (mycelium-design-intent-only at most; verified
  2026-05-25 against `fungal_core/`, `docs/`, `ARCHITECTURE.md`,
  `ROADMAP.md` — zero hits for "Perceus", "FBIP",
  "reuse-on-refcount-one", or "drop reuse"). Talma takes the
  Perceus path now; the experiment's outcome informs Fungal's
  eventual decision later.

Five questions the arc-shape proposal answers, the audit
resolves before per-tier scoping begins.

> **Decisions against current state.** This arc is decided
> against T14b.A. The closures arc's gains — uniform
> closure-record representation (T13 R1), self-name binder
> (T14a L1), TCO through variable callees (T14b C2), the
> indirect-call IR shape (T11), lambda-as-introducer (T12) —
> are now substrate, not commitments to revisit.
>
> **Bug vs limitation.** Refcounting may surface places in
> T14b.A where some shape doesn't compose with explicit
> ownership lifecycle. Frame those as stage-of-development
> feature gaps the arc surfaces, not defects T14b shipped with
> — same protocol shape that produced the basic-checking and
> closures arcs' splits.

## 1. Substrate audit (what T14b.A has and lacks)

### 1.1 What the substrate already has

- **Two type-tagged heap-allocation sites.** Per the audit-
  resolved migration scope (Q3 settled 2026-05-25):
  - **`emitTuple`** (compiler.talma:5015) — emits the
    `(tuple ...)` lowering for `(data ...)` constructor bodies.
    Allocation pattern: `iconst.i64 (n*8)` → coerce to `ptr` →
    `call malloc` → per-slot `store.i64` for each element.
    Used by every `(data ...)` constructor whose synthesized
    body has fields (the nullary-variant constructors don't
    route through `emitTuple` — see §8 for the migration-set
    audit owed by the per-tier PROPOSAL). Eleven `(data ...)`
    declarations at lines 457-670; the migration set is
    whichever subset has constructors that emit `(tuple ...)`
    bodies.
  - **`emitClosurePtr`** (compiler.talma:5282) — T13 R1's
    uniform closure-record allocation. Same shape as emitTuple:
    `iconst.i64 ((1+nCaps)*8)` → coerce → `call malloc` →
    `store.i64 vFnPtr at slot 0` → per-capture `store.i64` for
    slots 1..N. Both `emitFnRef` (TFnRef value-position) and
    `emitLambdaValue` (TLambda value-position) route through it.
- **`(extern "malloc" ((size i64)) ptr)`** at line 164. Already
  declared in T14b.A; the runtime-semantics arc adds a `free`
  extern (M2 below) but doesn't have to introduce malloc.
- **`emitTupleStores` / `emitClosureCaptureStores`** — per-slot
  store helpers. The RC discipline writes a refcount header
  before the payload writes; both helpers' store-offset shape
  (`(i + base) * 8`) shifts by 8 bytes for the header, but the
  helpers themselves stay structural.
- **`collectRefs`'s TTuple / TFnRef / TLambda arms** (lines
  4419, 4438, 4462) — already register `malloc` as a function
  reference at every closure-record / tagged-tuple construction
  site. The RC discipline registers `free` (or whatever drop
  hook the arc lands) at the matching consumption sites; same
  collectRefs shape extends.
- **Type-tag system at slot 0 of every (data ...) instance.**
  Synthesized constructors put `(tagV)` (a tag-discriminant
  i64) at slot 0; field accessors read 1-indexed slots
  (synthCtorBody at line 1372; synthFieldAccessor at
  compiler.talma:1438). Every `(data ...)` instance in T14b.A
  has the shape `[tag | field_0 | field_1 | ...]`.

### 1.2 What it lacks

- **A refcount header in the heap shape.** Today's `(tuple ...)`
  lowering and T13 R1 closure record both go straight from
  `malloc` to slot-0-payload (tag for `(data ...)`, fn-ptr for
  closures). No refcount slot.
- **Inc / dec mechanisms.** No emit-time `inc_refcount(ptr)` or
  `dec_refcount(ptr)` shape. The T14b allocator returns a fresh
  pointer with refcount-implicit-1 (the memory is fresh malloc
  with no header to read); no consumer site emits drop.
- **Reachability analysis for drop placement.** The leak-
  everything strategy doesn't need it; refcounting needs to
  know where ownership ends. Static analysis of when a value
  is last used (or compiler-injected drops at scope ends) is
  the substrate the arc adds.
- **Reuse-on-refcount-one mechanism.** The Perceus extension
  reads the refcount before drop; if 1 (uniquely owned), reuses
  the allocation in place rather than freeing it. Requires the
  RC primitives plus a static analysis of which constructions
  can target a reusable predecessor.
- **`free` (or equivalent) as a libc extern.** T14b.A doesn't
  link `free`; the leak strategy doesn't call it. The
  runtime-semantics arc adds the extern declaration.
- **A memory-behavior smoke test rig.** Per §4.2, fixed-point
  is necessary but not sufficient for runtime-semantics tiers.
  T14b.A has no leak-detection or refcount-balance test
  infrastructure.

## 2. Tier breakdown — candidates, not commitments

The runtime-semantics arc is §4.2-class: 2× a normal tier's
budget per individual tier; memory-behavior smoke test required
as part of freeze gate; correctness verified beyond fixed-point.
The arc may split across multiple tiers. Plausible tier
candidates, framed by what each delivers and what it
preconditions:

### Candidate A: refcount-header layout (no inc/dec)

Extend `emitTuple` and `emitClosurePtr` to allocate
`(1 + payload-slots) * 8` bytes and write an `i32 1` (or
`i64 1`) at slot 0 (the refcount header), shifting the existing
payload writes by 8 bytes. Slot 0 of the visible payload is now
at offset 8; slot N is at offset (N+1)*8. `emitGetField` and
the synthesized field-accessors' `(getField v <slot>)` lowering
shifts by the header offset.

No drop. No inc. The heap shape now has a refcount slot but the
lifecycle is still leak-everything; refcount stays at 1 forever.

**What this delivers.** The layout shape every later RC tier
builds on. The substrate's allocation-discipline audit is
isolated from the lifecycle audit.

**What this preconditions.** None of the RC arc's later
candidates; it is itself the precondition.

**What it precludes.** Nothing the chain hasn't earned. Choosing
refcount-as-i32-vs-i64 or saturating-vs-trapping at this tier
is a sub-decision the introducer-tier PROPOSAL settles.

### Candidate B: explicit dec at consumer sites

Drop becomes emit-time-injected at sites where ownership ends:
the end of a `(let)` body for non-escaping values, the end of a
function body for parameters, the discarded arm of an `(if)` /
`(switch)` whose result isn't used. The dec primitive (a `(call
talma_drop ptr)` extern, or a synthesized-defn equivalent) reads
the refcount, decrements, and if the result is 0 calls `free` and
walks the slot-types to recursively drop fields that are
themselves heap-pointer-shaped.

**What this delivers.** Memory is actually reclaimed. The
compiler's own allocation rate (substantial — every elab pass
allocates Term / Surface / Param tuples) stops accumulating.

**What this preconditions.** Reachability analysis: which let-
bindings can be dropped at scope end. Type-driven: which slots
hold heap pointers that need recursive drop. The `(data ...)`
type-tag at slot 0 (now slot 1 after Candidate A's header
shift) is the discriminant for variant-aware drop.

**What it precludes.** Nothing. The reuse-on-refcount-one
extension (Candidate D) reads the refcount before dec; same
substrate.

### Candidate C: explicit inc at sharing sites

Whenever a heap pointer is bound to a new name and the original
binding is still reachable (escaping let, captured-by-closure,
returned-from-function while caller still holds it, stored-in-
tuple), the inc primitive bumps the refcount. The static
analysis is: every assignment to an FnType-or-DataType-typed
binding either consumes (last use) or shares (live elsewhere);
share-cases inc.

**What this delivers.** Refcount-correct behavior. Without inc,
shared values get freed prematurely.

**What this preconditions.** The same reachability analysis as
Candidate B, in the opposite direction.

**What it precludes.** Nothing.

### Candidate D: reuse-on-refcount-one (Perceus extension)

When a constructor is about to allocate AND there's a
predecessor value of the same heap shape being dropped at the
same site AND that predecessor's refcount is 1, reuse the
predecessor's allocation in place rather than `free`+`malloc`.
The static-analysis pass identifies eligible reuse pairs at
elaboration / typeCheck time; the emit pattern becomes "if RC=1
write fields in place, else dec predecessor and malloc fresh."

**What this delivers.** The Perceus shape. Allocation rate
drops dramatically for common patterns (immutable-update style,
recursive map/fold patterns where the new structure has the
same shape as the old). This is the trilemma-refusal payoff
§1.6 names.

**What this preconditions.** Candidates A+B+C. The static
analysis is the substantive new substrate; the emit shape is a
small extension of the in-place-write path (which already
exists in `emitTupleStores` and `emitClosureCaptureStores`).

**What it precludes.** Nothing the chain hasn't earned.

### Candidate E: tagged-tuple migration to RC (the seven (data ...) types)

`compiler.talma`'s seven T6-dogfooded `(data ...)` constructor-
allocation sites get the RC discipline. Every Token / Surface /
Term / FnSig / FnEntry / DataEntry / DefnEntry / Program / Type
/ CoreType / CallConv instance allocated through the synthesized
constructor goes through the new layout (header) and lifecycle
(inc/dec at the right sites).

**What this delivers.** The arc's dogfood. The compiler's heap
behavior shifts from leak-everything to refcounted across its
own allocations.

**What this preconditions.** Candidates A+B+C minimum; D
optional but desirable to demonstrate the Perceus shape against
a real workload (the elab walks are exactly the
recursive-construction pattern Perceus targets).

**What it precludes.** Nothing.

### Candidate sequencing — open

The arc-shape PROPOSAL frames sequencing as substrate-decided
when the introducer-tier PROPOSAL stages, not pre-committed
here. The closures-arc precedent (4-tier ARC-PROPOSAL → 7-tier
mid-arc reframe → 5-tier closure) shows tier shape gets
discovered through substrate audit. Plausible shapes:

- **Sequence S-1 (header → drop → share → reuse → migration):**
  T15 = A (header-only, lifecycle still leak); T16 = B+C
  (drop+share); T17 = D (Perceus reuse-analysis); T18 = E
  (tagged-tuple migration). Most candidate-isolated; longest
  arc.
- **Sequence S-2 (header+lifecycle bundled):** T15 = A+B+C
  (full plain RC, no Perceus); T16 = D (Perceus); T17 = E
  (migration). RC mechanics land together; reuse-analysis is
  the second tier; migration is the third.
- **Sequence S-3 (RC + Perceus together):** T15 = A+B+C+D
  (full Perceus-shape RC); T16 = E (migration). Narrower arc;
  the Perceus reuse-analysis substantively widens T15's
  substrate audit.
- **Sequence S-4 (RC + migration bundled, Perceus follow-up):**
  T15 = A+B+C+E (full plain RC against the seven types); T16 =
  D (Perceus extension on already-RC'd substrate). Migration
  inside the introducer tier; Perceus earns its own tier on
  top.

The choice has tradeoffs:

- **S-1** isolates each candidate's substrate audit. Cleanest
  protocol shape; longest arc. The header-only T15 with
  lifecycle still leak is awkward (the freeze observable is
  "header bytes appear in frozen.clif but no behavior change");
  the memory-behavior smoke test §4.2 requires has nothing to
  test at T15.
- **S-2** lets T15 land plain RC (header + drop + share)
  together; the smoke test then verifies "no leaks under
  refcount=0 → free path." Perceus is its own tier with
  reuse-analysis as the substrate. Migration follows. Three
  tiers.
- **S-3** lands the engine destination shape immediately. The
  T15 substrate audit is large (header + drop + share +
  reuse-analysis); the dogfood verifies all four behaviors at
  the migration set. Closes the arc fastest but carries the
  most risk of a substrate finding mid-tier (per the
  closures-arc texture lessons, audit-time framing tends to
  underspecify emit-side substrate).
- **S-4** lands plain RC across the migration target in T15;
  Perceus is a refinement on already-RC'd substrate. The
  benefit of S-4 over S-2: the migration lands in the
  introducer tier, exercising the RC mechanics against the
  full compiler workload before Perceus widens scope. The cost:
  T15 is large.

> **Audit-resolved framing (finding 2, 2026-05-25).** Under
> R-d-scope (compiler-injected drop at scope-end, recommended
> §6.3), once T15.A's emit lands header + drop + share, every
> `(data ...)` construction in compiler.talma automatically
> participates from self-compilation. There is no separable
> "migration tier" in the source-level sense — tagged tuples
> migrate through emit, not through source rewriting. So the
> S-2-vs-S-4 distinction's substantive question is **not**
> "where does migration land" but rather "do the introducer
> tier's reachability assumptions hold against compiler.talma's
> actual heap-pointer flow, or does refinement earn a follow-up
> tier?" Substrate-decided. Patterns that may stress the
> introducer's compiler-injected drop placement: Term
> constructions that escape via return values, FnEntry
> instances retained in Program tables, DefnEntry instances
> captured by closures across phases. The per-tier PROPOSAL's
> substrate audit reads compiler.talma's actual flow against
> the chosen reachability discipline; whether refinement earns
> its own tier is what that audit discovers. Per
> [[feedback-audit-framing-level]] the framing-level for this
> question is emit (drop placement) and analysis (reachability
> over compiler.talma's heap-pointer flow), not source.

**Recommendation.** Defer to the introducer-tier PROPOSAL's
substrate audit. S-2 and S-4 are the most plausible against
T14b.A; S-3 and S-1 are corner candidates. Per §4.2's 2×-budget
allowance the introducer tier can be substantive; per
[[feedback-tier-philosophy]] one feature per tier still applies
— "the RC discipline" reasonably counts as one feature even if
it spans header + drop + share, but Perceus reuse-analysis is
plausibly a second feature.

## 3. Closure layout — already decided per §1.6

Per the auditor's framing settlement (2026-05-25, against
DESIGN.md §1.6 refresh 2026-05-26): closure layout is decided
at the destination level. The shape is single-allocation
`[refcount | fn_ptr | captured_0 | captured_1 | ...]`. The
Rust-shaped `Box<RcPtr<T>>` composition is not on the option-
space; the strip-implementation-accidents discipline applied
because Talma's substrate (statically-known FnSig at every
TCallIndirect site per T11; direct Cranelift emit; no dyn Fn,
no object-safety) doesn't carry the constraints that force
Rust's three-deep composition.

Verified against Fungal's substrate (2026-05-25):
- `runtime/closure.rs:246-286` returns `Box::into_raw(Box::new(rc))`
  where `rc: RcPtr` wraps `NonNull<HeapObject>`; HeapObject is
  the actual payload allocation `[ObjectHeader | payload]`.
  Three pointer hops to reach `func_ptr`.
- Anchor level: 3 (Rust-shipped, mycelium-uncommitted) for the
  layout — no mycelium directory exists at `examples/fungal/`
  (verified by `find . -type d -name mycelium`); every Fungal
  substrate claim defaults to anchor level 3 unless the design
  docs commit at level 2.

The closure layout's destination decision lives in §1.6, not in
this ARC-PROPOSAL. What this arc commits to is the RC discipline
and lifecycle that operate on the layout — Candidate A's
refcount-header construction emits the layout §1.6 names.

## 4. Tagged-tuple layout extension

The single-allocation discipline §1.6 names for closures
generalizes uniformly to other type-tagged heap shapes. Talma's
`(data ...)` instances become:

```
[refcount | tag | field_0 | field_1 | ...]
```

The tag stays at slot 0 of the visible payload; the refcount
header sits at offset 0 with the tag at offset 8 (assuming i64
alignment for the header; the introducer-tier PROPOSAL settles
header width).

Eventual length-prefixed strings (when the strings arc lands)
become:

```
[refcount | length | bytes...]
```

Same shape. The discipline generalizes; the substrate is
uniform; the emit pattern is one helper that both `emitTuple`
and `emitClosurePtr` route through.

The migration scope this arc takes is the seven T6-dogfooded
`(data ...)` types per Q3-(ii) settlement. Untagged
compositions (bufNew, listNew, lex-state tuples — buffer/list
records that compose primitive fields without a type tag) are
NOT in scope; they're untyped tuples per T9's path-(a) typing
and don't carry the type-tagged-heap-shape that the arc's
discipline applies to. They stay as carry-forwards; a future
arc may surface a uniform allocation-discipline story that
covers them.

## 5. Memory-behavior smoke test (§4.2)

§4.2 requires a memory-behavior smoke test as part of the
freeze gate for runtime-semantics tiers. The test shape needs to
be substrate-honest enough to discriminate "RC works" from
"compiler runs to completion regardless." Three plausible test
shapes, the introducer-tier PROPOSAL settles:

### Test shape MT-1: leak-detector (Valgrind / heaptrack)

Run the compiler under valgrind / heaptrack against a non-
trivial input (e.g. compile factorial.talma); verify the leak
report shows zero unfreed allocations. Discriminates "all
malloc'd memory was freed" but not "refcounts were correctly
balanced" — a saturating-everything-at-1-then-mass-free-at-exit
implementation would pass.

### Test shape MT-2: refcount-balance assertion

Instrument the inc/dec primitives with a counter; at compile
end, assert counter == 0. Plus an internal-allocation counter
(matched by free counter). Discriminates "refcounts balanced
through the run." Doesn't catch over-incrementing pairs that
cancel.

### Test shape MT-3: stress test against bounded heap

Run the compiler with a bounded heap (e.g. via prlimit
RLIMIT_AS) at a size large enough to compile factorial under
RC but too small under leak. Discriminates "RC actually
reclaims" by failing-under-leak / passing-under-RC. Robust;
hardest to instrument cleanly.

**Recommendation.** Defer to the introducer-tier PROPOSAL.
MT-1+MT-2 in combination is the cleanest discriminator: MT-1
catches "free was called somewhere"; MT-2 catches
"inc/dec are balanced." MT-3 is supplementary — useful evidence
but not the primary discriminator.

## 6. Refcount discipline at the introducer

The introducer tier's surface choices commit shape. Per
[[feedback-option-preservation-is-goal-directed]] the question
is: what does this preclude or make harder along the path to
§1.5's destination featureset and §1.6's engine destination?

### 6.1 Refcount header width

- **(R-w-32) `i32` refcount header at offset 0, payload starts
  at offset 4.** Most space-efficient. 4 billion refs is enough
  for any plausible shared structure.
- **(R-w-64) `i64` refcount header at offset 0, payload starts
  at offset 8.** Aligns naturally with the i64 payload slots
  T14b.A already emits; no padding required. Wastes 4 bytes
  per allocation but the arithmetic is uniform.

Recommendation: **R-w-64**. The natural-shape question per
§1.6's discipline: what does the destination want when neither
Rust's type system nor the host language constrains it? A
single-i64 header that aligns with the payload is the simpler
shape. Space efficiency at this scale is not the substrate's
concern; uniformity of slot arithmetic is.

### 6.2 Inc / dec primitive shape

- **(R-p-builtin) New Cranelift-mapped builtins
  `(refIncr ptr)`, `(refDecr ptr)`.** Lowers directly to atomic
  inc/dec ops on the header; no extern dependency. Single
  instruction per primitive.
- **(R-p-synthdefn) Synthesized defns
  `(defn talma_inc ((p ptr)) ptr ...)` in T15.A's source.**
  Self-hosted RC primitives written in Talma; no extern; no
  builtin.

> **Audit-resolved framing (finding 3, 2026-05-25).**
> R-p-extern (host-runtime ship-along, either Rust-crate or
> custom-C variant) is off the option-space. Per refreshed §2
> invariant 5 (DESIGN.md 2026-05-26): "Output is self-
> contained Cranelift-emitted machine code. The compiled
> program does not depend on Rust runtime crutches — no Rust
> trampolines, no host-language Box<dyn Fn> machinery threaded
> into emit." The Rust-crate variant is precluded directly.
> The custom-.c variant is materially different from the
> libc-extension precedent (§7.6): libc is a system library;
> a Talma-shipped runtime is a host runtime the chain itself
> maintains. Trilemma-refusal (§1.6 "no performance
> tradeoffs") plus option-preservation (no growing maintenance
> surface decoupled from tier discipline) both point away.

Recommendation: defer between R-p-builtin and R-p-synthdefn at
the introducer-tier PROPOSAL. R-p-builtin is fastest (single
Cranelift atomic fetch-add; no function-call overhead);
R-p-synthdefn is most-inspectable (the runtime is itself in
T15.A's source, walks under self-host, exercises the tier's
own substrate). Both stay self-contained per §2 invariant 5.

### 6.3 Drop placement

Where does the compiler-injected `dec` go?

- **(R-d-scope) Scope-end injection.** At the end of every
  `(let name val body)`, dec `name` after `body` evaluates if
  `name` doesn't escape. Function parameters dec at function
  end. Match-arm bindings dec at arm end.
- **(R-d-last-use) Last-use analysis.** Dec at the last
  syntactic use, even if that's mid-function. Tighter; needs
  control-flow analysis.
- **(R-d-borrow-aware) Borrow analysis.** Distinguish "passed
  along" from "consumed." Not landing in this arc; future-tier
  affine-typing concern.

Recommendation: **R-d-scope** for the introducer tier;
last-use analysis (R-d-last-use) is plausibly the per-tier
extension that earns Perceus. Per [[project-strong-typing-
commitment]] effect-rows / linearity comes much later in the
ladder; the runtime-semantics arc is not the place to commit to
linear or affine semantics.

### 6.4 Reuse-analysis scope (Perceus extension)

If Candidate D lands in this arc, the reuse-analysis scope
question is:

- **(R-r-narrow) Same-shape reuse only.** Reuse predecessor
  allocation when the new constructor produces a value of the
  same `(data ...)` type AND the predecessor is a uniquely-
  owned value of that type being dropped at the same syntactic
  site.
- **(R-r-wide) Cross-shape reuse with size-class buckets.**
  Reuse any predecessor whose payload size matches the new
  allocation's size, even across different `(data ...)` types.

Recommendation: defer to the per-tier PROPOSAL. R-r-narrow is
the Perceus shape Koka and Lean 4 ship; R-r-wide is the
slab-allocator extension that historically lives in different
substrate. The arc converges to R-r-narrow per §1.6's anchor
citation.

## 7. The closures arc may surface places in T14b.A's source

Per [[feedback-bug-vs-limitation]], any place where T14b.A's
shape doesn't compose with refcounted heap behavior is a
**stage-of-development feature gap**, not a defect T14b shipped
with. The same protocol shape that produced the basic-checking
and closures arcs' splits applies:

- The synthesized constructor body `(tuple ...)` lowers to
  `emitTuple`. Its allocation arithmetic shifts by header width;
  the `(getField v <slot>)` accessors' offsets shift by header
  width; both are mechanical extensions, not substrate
  resistance.
- The `recoverIndirectCallSig` path (T11/T12 substrate) reads
  slot 0 of the closure record to recover the function pointer.
  Under the layout `[refcount | fn_ptr | captured...]` the
  function pointer is at offset 8; every `cwiLoadOff` of slot 0
  becomes `cwiLoadOff` of offset 8. Mechanical.
- The `tEq` heterogeneous-array bridge from T10b2b mediates
  Long-against-DataType at type-check time. Refcounted DataType
  values are still i64-shaped at the typeToEmitTag layer
  (heap pointers); the bridge is unchanged.
- The synthesized field-accessors (synthFieldAccessor) offset
  by `(slot)` * 8; the header shift moves this to
  `((slot) + 1) * 8` (i32 header) or stays `(slot) * 8 + 8`
  (i64 header). Either way mechanical.

The arc-shape PROPOSAL doesn't pre-empt these findings; it
acknowledges that the runtime-semantics arc, like the
basic-checking and closures arcs, will encounter substrate
that doesn't yet compose with the new shape, and the protocol
response is to surface and split.

## 8. Dogfood site shape — the type-tagged-heap migration set

The arc's dogfood is the migration of the type-tagged-heap
constructor sites in `compiler.talma` to the RC discipline. Per
Q3-(ii) settlement: closure records (`emitClosurePtr`) plus the
type-tagged-heap shapes from `(data ...)` declarations are the
migration set; bufNew / listNew / lex-state tuples carry forward.

The eleven `(data ...)` declarations in T14b.A:
- Token (line 457) — lexer's per-token cells.
- Surface (line 467) — parser's surface-AST nodes.
- Term (line 510) — elaborator's term-AST nodes.
- FnSig / FnEntry / DataEntry / DefnEntry / Program (lines
  546-605) — header collection's function-table and
  data-table cells.
- Type (line 635) — type-checker's type representation.
- CoreType (line 648).
- CallConv (line 670) — `(CcTail) (CcSysv)` — both variants
  nullary; plausibly never reaches `emitTuple` because the
  synthesized constructor body for a nullary variant emits
  only the tag-iconst (no `(tuple ...)` form). Audit-time
  framing inherited "seven" as the migration set count from
  the audit's resolution; the substrate-honest count requires
  per-variant constructor inspection.

**Migration-set substrate question (audit finding 1, per-tier
PROPOSAL owes).** Which of the eleven declarations have
synthesized constructors that actually call `emitTuple`?
Nullary variants don't (their bodies are tag-iconst-only); the
others do. The migration set is whichever subset has
constructor bodies that route through `emitTuple`. The per-tier
PROPOSAL's substrate audit owes the verification: enumerate all
eleven, list each variant's constructor body shape, name the
migration set explicitly. Per [[feedback-audit-framing-level]]
this is an emit-level substrate question, not a source-level
one — the surface declares variants but emit determines which
ones allocate.

Allocation rate is high regardless of the exact set. Term
especially: every elaborated expression, every recursive elab
walk, every typeCheck pass allocates Term nodes. Under leak,
the compiler's resident set grows monotonically through
compilation; under RC with the migration, intermediate values
get reclaimed.

The dogfood verification at freeze gate (audit-resolved
2026-05-25):
- **MT-1 (leak detector):** running the compiler against
  factorial.talma under valgrind shows zero leaked allocations
  at exit. **Owed.**
- **MT-2 (refcount balance):** instrumented inc/dec counter
  reads zero at exit. **Owed.**
- **MT-3 (bounded heap):** the compiler completes
  factorial.talma compilation under a tight RLIMIT_AS that
  T14b.A would exceed. Supplementary; not part of the
  freeze-gate minimum.

Per §4.2 fixed-point alone is insufficient for runtime-
semantics tiers; MT-1+MT-2 is the freeze-gate's owed
discriminator. The exact instrumentation shape settles per the
introducer-tier PROPOSAL.

## 9. Out of scope for the runtime-semantics arc

Per [[feedback-option-preservation]]:

- **Real strings.** Per Q2 settlement (2026-05-25): real-
  strings is deferred to its own arc. The single-allocation
  discipline §1.6 names extends uniformly to length-prefixed
  strings (`[refcount | length | bytes...]`); deferring strings
  doesn't impose threading cost across tiers. Strings carry
  design questions orthogonal to RC mechanics (length-prefix
  layout vs alternatives, escape sequences, surface forms for
  literals, byte-buffer plumbing erasure scope) that earn
  their own arc.
- **Surface-shift.** S-expression-to-brace migration is the
  surface-shift arc, decided in DESIGN.md §15. Independent.
- **Polymorphism / typeclass.** DESIGN.md §13's polymorphism
  arc requires basic-checking (landed) plus first-class
  functions (landed across the closures arc). The
  runtime-semantics arc is a precondition for some shapes
  (e.g. RC-aware typeclass dispatch) but doesn't itself land
  polymorphism.
- **Effect rows.** §13's effect-rows arc requires polymorphism
  + closures + a CPS lowering pass. Closures landed; this arc
  doesn't add polymorphism or CPS.
- **Untagged-tuple migration (bufNew, listNew, lex-state).**
  Per Q3 settlement: out of scope; carry-forward.
- **Borrow / linearity / affine typing.** Future-tier
  type-system features. The runtime-semantics arc commits to
  refcount semantics, not to ownership-typing.
- **Stack-allocated non-escaping closures (M3 from T11 ARC-
  PROPOSAL).** Optional refinement; future tier.
- **Pretty error messages, REPL.** DESIGN.md §16 names these
  as blocked on closures + GADT support. Closures alone
  doesn't unblock; runtime-semantics doesn't either.
- **Polymorphic array typing** (basic-checking-arc carry-
  forward). Future arc.
- **Per-Term-position diagnostics.** Project-level carry-
  forward.
- **Extern-conv FnType surface** (T12 carry-forward). Future
  tier.
- **Pre-existing data-decl-without-malloc-extern crash.**
  Latent across twelve tiers (T10a → T14b). The
  runtime-semantics arc adds `free` as a libc extern; the
  crash narrows further (data-decl in a program without extern
  malloc OR free), but the structural fix belongs alongside
  extern-validation work in a future tier.

## 10. Audit-resolved positions and open questions

### 10.1 Audit-resolved (2026-05-25, firm)

These have substrate-grounded positions the arc-shape audit
settled. The per-tier PROPOSAL stages against them.

- **Refcount header width: R-w-64.** Slot-arithmetic
  uniformity argument carries; space efficiency at this scale
  is not the substrate's concern. Per §6.1.
- **Inc/dec primitive shape: R-p-builtin or R-p-synthdefn.**
  R-p-extern (both Rust-crate and custom-C variants) off the
  option-space per refreshed §2 invariant 5 + finding 3
  framing. Per §6.2.
- **Drop placement: R-d-scope at the introducer tier.**
  R-d-last-use as the per-tier extension Perceus reuse-
  analysis sits on top of (Perceus's analysis is itself
  flow-aware; R-d-last-use is an ergonomic precondition, not
  a parallel feature). Per §6.3.
- **Memory-behavior smoke test: MT-1 + MT-2 minimum.** §4.2
  fixed-point alone is insufficient; MT-1 catches "free was
  called somewhere"; MT-2 catches inc/dec balance. MT-3
  supplementary. Per §5 + §8.

### 10.2 Open for per-tier PROPOSAL substrate audit

These are substrate-decided when the introducer-tier PROPOSAL
stages.

1. **Tier breakdown commitment.** §2's four candidate
   sequences. S-2 and S-4 are most plausible against T14b.A;
   S-1 corner (header-only-T15 freeze observable problem the
   PROPOSAL itself names is real); S-3 corner (audit-time-
   framing-tends-to-underspecify is precisely what S-3
   invites). Per finding 2, the S-2-vs-S-4 distinction's
   substantive question is reachability-analysis-refinement-
   earns-a-tier-or-not. The per-tier PROPOSAL's substrate
   audit settles by reading compiler.talma's actual heap-
   pointer flow against the chosen reachability discipline.

2. **Migration set enumeration (finding 1).** Which of the
   eleven `(data ...)` declarations have synthesized
   constructors that route through `emitTuple`? Audit-time
   framing inherited "seven" from Q3's resolution; the
   substrate-honest count requires per-variant constructor
   inspection. Per [[feedback-audit-framing-level]] this is
   an emit-level substrate question — surface declares
   variants but emit determines which ones allocate. Per §8.

3. **Inc/dec choice between R-p-builtin and R-p-synthdefn.**
   R-p-builtin fastest (single Cranelift atomic op);
   R-p-synthdefn most-inspectable (runtime in T15.A's source).
   Both stay on the option-space per §10.1. Per-tier substrate
   audit settles. Per §6.2.

4. **Reuse-analysis scope if Candidate D lands in this arc.**
   §6.4: R-r-narrow (same-shape reuse only, the Perceus shape
   Koka and Lean 4 ship) vs R-r-wide (cross-shape size-class
   buckets). Arc converges to R-r-narrow per §1.6 anchor;
   exact analysis scope per the Perceus-tier PROPOSAL.

5. **Anything else the substrate audit surfaces.** Per the
   closures-arc texture lessons, emit-side substrate detail is
   where audit-time framing has historically underspecified —
   the inc/dec emit shape, the drop placement reachability
   analysis, the reuse-analysis static pass are all candidates
   for substrate findings the per-tier PROPOSAL surfaces.
   Reading the parent tier's source against the proposed
   change pre-flight is the bar T14b broke through to.

### 10.3 Meta-questions

6. **Arc closure ceremony precondition.** The closures arc
   closed at T14b after 5 tiers (3 reframes from the original
   4-tier plan). The runtime-semantics arc's closure ceremony
   shape gets defined when the arc opens substantively; the
   arc-shape PROPOSAL doesn't pre-commit it.

7. **Engine-level commitment audit.** §1.6's
   strip-implementation-accidents discipline is the load-
   bearing anchor for closure-layout (already settled). The
   arc's other engine-level claims (Perceus-shape RC as
   destination per §1.6; anchor citation Koka + Lean 4 FBIP)
   are audit-named at the framing level — source vs IR vs
   emit per [[feedback-audit-framing-level]]:
   - **Source level:** no changes (closures and `(data ...)`
     keep their existing surface).
   - **IR level:** open per §10.2.3 (no new Term variants if
     R-d-scope's drop is compiler-injected at emit; explicit
     RC-op IR nodes if a future shape demands them).
   - **Emit level:** the RC header allocation discipline (§4
     layout extension), the drop-injection points (§6.3),
     the reuse-pair recognition (§6.4) all live here.

## 11. Carry-forwards out of the closures arc

These are project-level carry-forwards entering this arc:

- **Bulk-dogfood / value-level-migration question.** Originally
  T14, then T14d under the 7-tier framing. Deferred per
  [[feedback-no-skipping-ahead]]. The runtime-semantics arc
  doesn't subsume it; the value-level migration is an
  ergonomics-of-source question orthogonal to RC mechanics.
- **takesClosure discriminator imprecision** (T13 carry-
  forward). T13's "appears as TFnRef" proxy may diverge from
  "called via TCallIndirect" if a future tier introduces
  TFnRef-reaching sites that don't lead to TCallIndirect. The
  runtime-semantics arc doesn't change behavior here; tighten
  when a future tier surfaces the divergence.
- **Extern-conv FnType surface** (T12 carry-forward).
  parseFnTypeForm hardcodes `ccTail`. Soft exclusion via
  not-building-the-prerequisite. The runtime-semantics arc
  doesn't surface ccSysv FnType callees.
- **Polymorphic array typing** (basic-checking-arc carry-
  forward). Future polymorphism-arc concern.
- **Data-decl-without-malloc-extern crash** inherited from
  T10a. The runtime-semantics arc adds `free` as an extern;
  the latent crash narrows but the fix belongs in
  extern-validation work.
- **Per-Term-position diagnostics.** Future polish-tier or
  surface-shift arc concern.

The runtime-semantics arc adds:

- **Refcount-balance verification.** Per §5, MT-2 is candidate
  test infrastructure that future arcs may inherit.
- **`free` extern.** Once landed, future arcs that touch
  allocation paths can use the canonical free.
- **The single-allocation discipline applied to `(data ...)`
  shapes.** Generalizes to length-prefixed strings (when the
  strings arc lands) and any future type-tagged heap shape.
