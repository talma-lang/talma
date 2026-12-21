# P1+ proposal: arc-shape for the polymorphism / "last-proof" arc

This is an **arc-shape** PROPOSAL for the polymorphism arc briefed in
`docs/POLYMORPHISM_ARC_PLAN.md`. It frames the work between T23's freeze
(`tier23-frozen` @ f088713) and the existential-reuse proof the arc exists
for, but it does NOT commit to a per-tier sequence. The introducer tier's
per-tier PROPOSAL stages after this arc-shape discussion resolves.

Tier labels: this arc takes **P1, P2, …**. T24 stays reserved for the
banked unroll-depth tier (`docs/T24_UNROLL_DEPTH_SCOPE.md`, spike-proven,
deliberately sequenced after this arc).

> **Decisions against current state.** This arc is decided against T23.A
> (`talma_tier23/src/compiler.talma`, 9031 lines). The RC-completion arc,
> the value-representation arc (R1 immediates, R2/A4 packed Fungal header),
> and the two perf tiers (T22/T23) are substrate, not commitments to
> revisit. All line numbers below cite T23.A.
>
> **Bug vs limitation.** This arc will surface places where T23.A's shape
> doesn't compose with type parameters (the tEq Long bridge, the
> annotation-only signature machinery). Those are stage-of-development
> feature gaps the arc surfaces, not defects T9–T23 shipped with.
>
> **Conformance direction (DESIGN.md §1.6).** Type-system semantics is the
> ONE layer where the audit question flips to "does this match how Fungal
> does it" — verified against `fungal_core` + mycelium, with anchor levels
> named. Runtime/RC stays Talma-leads. Per the user's cross-project
> discipline (2026-06-10): Fungal's existential ABI is a point-in-time doc
> in a project the user is actively learning in; findings ripple BOTH ways.
> §1 and §2 below therefore RE-DERIVE the arc brief's "everything lowers to
> a boxed i64, so the question is blinded-static-proof vs Size-field
> fallback" framing rather than building on it — and the brief's framing
> does NOT survive the re-derivation (§1.2).
>
> **Audit status (2026-06-11): arc-shape CLEARED.** The audit independently
> verified the load-bearing claims in both compilers (the seven-site
> enumeration, GATE-A's no-size claim at :4072/:3939/:7687, type_tag's
> zero readers, the Fungal-side reads including both Phase-4 FIXMEs). The
> size→type_tag blindness relocation is ratified; the Grade-1/Grade-2
> spine supersedes the brief's framing. Three audit corrections are folded
> in below (§1.1 site 10, §1.6, the §1.5/§4-P4 claim boundary), and the §8
> open questions carry their resolutions inline. Probe-0's finding doc
> returns through the user before the P1 PROPOSAL stages.

## 0. What the arc is for (one paragraph, from the brief)

Every piece of the trifecta is proven in isolation; the unproven thing is
the COMPOSITION — that borrow-default RC + static frame-limited reuse
survives the cell shapes a polymorphic type system produces.
Monomorphization dissolves most of polymorphism back to concrete cells the
T18 machinery already handles; the one shape it cannot flatten is the
**existential GADT cell** (rumil's `Bind` hides a type). The arc builds
just enough type system to produce that cell, then re-fires the reuse
machinery on it. The proof is the deliverable; generics and the GADT slice
are its substrate.

## 1. The static-facts enumeration (the substrate audit's core)

What follows enumerates every static fact the RC and reuse machinery
consumes, against T23.A source, and answers per fact: **does type-opacity
actually blind it?** "Type-opacity" here means: a value whose static type
is a hidden/existential type (a skolem), or a type mentioning one.

### 1.1 The single RC gate: `tyIsDropTracked` — all consumers enumerated

`tyIsDropTracked` (:4878) is the standing single-gate invariant from T15:
`DataType ∨ FnType → tracked`. It is consumed at **seven** sites (this is
the closed enumeration; the T23/E4 lesson — "enumerate every injector,
don't sample" — applied):

| # | Site | Line | What it gates | Type source |
|---|------|------|---------------|-------------|
| 1 | `incIfBorrow` | :5468 | consume-inc (TLet val) AND arg-inc (via `crwTermArgsGo` :5720) | crwTerm's threaded `vty` (declared param types via `tEnvFromParams`, declared returns via `fnSigRet`) |
| 2 | crwTerm TLet arm, scope-end drop gate | :5549 | T15 scope-end drop | same `vty` |
| 3 | crwTerm TLet arm, dead-path gate | :5566 | T16c/T16k `placeDeadDropPT` | same `vty` |
| 4 | `paramDropOwned` | :4851 | T16i owned-param drop | `pTy` (declared) |
| 5 | `seedBorrowEnv` | :4824 | T16L M2 borrowEnv seeding (alias-safety base) | `pTy` |
| 6 | `defnConsumeTransfers` (GATE-A) | :4113 | T18 transmute eligibility, conjunct (1) | `pTy` |
| 7 | `paramsNoDropTracked` (E4) | :4475 | T23 unroll eligibility | `pTy` |

Three more **name-keyed** heap classifications sit beside the gate, same
fact at the forms/vt level (`isHeapTypeName`, :1530):

| # | Site | Line | What it gates |
|---|------|------|---------------|
| 8 | accessor synth | :1743 | whether a synthesized field accessor body carries the inc |
| 9 | `synthVariantDropChain` | :2005 | whether a field joins its type's drop-walker chain |
| 10 | `accessorSlotInVariant` (via `accessorSlotOf`, the T16L M2 elision recognizer) | :4967 | whether a TLet val is recognized as a heap-field accessor — the elision-candidate fact |

**Sites 8/9/10 are a COHERENCE SET** (audit correction, 2026-06-11): site
10 RE-DERIVES the synth-side heap-field fact of site 8 through different
function names, to recognize what site 8 synthesized (it already carries a
fired R2′ UAF lesson in its comments). Whatever P2/P3 does with
hidden-typed field accessors, all three move together — a change that
touches one and not the others either mis-elides (UAF) or mis-keeps
(missed elision) on the new shapes.

**The meta-pattern, third arc running:** enumerations keep missing the
RECOGNIZER that mirrors a synthesizer decision (R1's `scrIsTagReadOnly` /
`paramEscapesFix` TSwitch arm; A4's `isTagGetField`; now
`accessorSlotInVariant`). Standing rule for every enumeration in this arc:
after listing a fact's direct sites, hunt the downstream site that
re-derives the same fact through different function names.

**Blindness verdict per site.** Every site reads a DECLARED static type
(param annotation, return annotation, or field type-name in the vt). Under
monomorphization all of these are concrete — unblinded, machinery
byte-unchanged. For values whose static type IS a hidden type, the verdict
splits by what the conservative answer costs:

- Sites 2, 3, 4 (drops): conservative answer is "not tracked → no drop" =
  leak, sound. Fail-safe.
- Sites 6, 7 (gates): conservative answer is "gate doesn't fire" = lost
  optimization, sound. Fail-safe.
- Sites 1, 5, 8, 10 (incs / inc-elisions): **NOT fail-safe in either
  direction.** Inc-ing a value that is actually a raw prim derefs a
  non-pointer (crash); not inc-ing a value that is actually heap
  undercounts (UAF/double-free downstream) — and site 10's elision
  recognizer mis-firing is the same UAF class from the other side. The
  inc decision REQUIRES knowing heap-ness. This — not size — is the
  load-bearing blindness.
- Site 9: the walker must decide per-field; a hidden-typed field can
  neither be skipped (leak is sound but see site-1 coupling: skip must be
  symmetric on the inc side per the T15 single-gate invariant) nor walked
  (which walker? see §1.3).

### 1.2 Cell size at the T18 transmute gate — NOT a numeric fact, and NOT blinded

Re-derivation of the brief's "the static proof is blinded by size." The
T18 gate never computes a size. The same-size-class guarantee is carried
entirely by **variant identity**:

- GATE-A (:4096–4138) admits a defn iff every matched arm reconstructs the
  SAME VARIANT it matched (`armsTransmute` → `resultIsCtorOf`, :4072 —
  name-equality against `synthCtorName` of the matched variant entry).
  The comment at :3939 states the invariant: "Same (tNp,tNl) ⇒ same size
  class — guaranteed by same-variant."
- The transmute rewrite (`buildTransmuteStores`, :4735) writes field i at
  byte offset `8*(emitFieldBase+i)` — slot-indexed by ARG POSITION, size
  never consulted.
- The emit side agrees: `emitTuple` (:7676) computes `allocBytes = 16 +
  (n−1)*8` and the header Size field `= (n−1)*8` from constructor ARITY
  alone. Every field is one 8-byte slot regardless of its type.

So: **under the shipped uniform 8-byte-slot field lowering, an existential
cell's own size is variant-determined even with a hidden type inside.**
A `Bind` cell is `16 + arity*8` bytes whatever type it hides. The
same-variant static gate discharges the size-class proof for existential
cells exactly as for concrete ones. Verified in both directions:

- **Talma:** emitTuple arity-only sizing (:7687–7690); transmute
  slot-writes (:4741); GATE-A variant-identity (:4072).
- **Fungal (anchor named per DESIGN.md §1.6):** `fungal_type_to_cranelift`
  (`fungal_core/src/codegen/context.rs:733–754`) lowers every
  non-primitive — ADT, Custom, Variable, **Skolem** — to `types::I64` via
  a single catch-all arm (verified by direct read, not the arc plan's
  summary). The live heap constructor path calls
  `fungal_adt_alloc(type_tag, ctor_id, num_fields)`
  (`codegen/expr.rs:1758–1778`) — allocation sized by FIELD COUNT — and
  stores every field as one i64 slot, sign-extending narrow prims
  (`expr.rs:1793–1800`). Doc commitment: `docs/adt_heap_layout.md:57` —
  "All field values are stored as i64 (8 bytes each) in the payload,
  regardless of the original type."

**Consequence (the brief's framing corrected):** the blindness does NOT
land on the Size consumer. The reuse gate survives type-opacity as-is. The
blindness lands on **drop-dispatch** (which walker reclaims a hidden-typed
field — the type_tag consumer) and on **heap-ness of bare hidden values**
(the inc-safety question, §1.1 sites 1/5/8). The Size field, as of this
audit, has **no projected consumer in the static-reuse path at all** — its
candidate consumers are (a) a Lorenzen-style dynamic `dropru` fallback
that re-checks size at runtime, needed only if the re-probe falsifies the
static gate on existential shapes, and (b) any future layout that stores
multi-word inline payloads (§2.3). Recording this honestly: R2 carried
Size as "conformance + future consumer"; the future consumer may be
narrower than the arc plan implied.

### 1.3 Drop-walker selection — statically resolved today, and THE genuinely blinded fact

The per-type walker `talmaDrop<T>` is synthesized from the vt
(`synthDropWalker`, :2137). Its variant dispatch is RUNTIME (a switch on
the cell's ctor_id), but its **field dispatch is STATIC**:
`synthVariantDropChain` (:1998) selects `talmaDrop<FieldType>` by the
field's **declared type name** (:2009), and `buildDropCall` (:4894)
selects the walker for an injected drop by the **Type value's name
fields** (FnType → the generic `talmaDropClosure`). A hidden-typed field
has no statically resolvable walker name. **This is where type-opacity
actually bites.**

The runtime fact that can replace the static name is the cell's own
header: every headered cell carries `type_tag:u32` at p−12 (written at
:7752 via `vtTypeTag`, :3995 — one tag per distinct vt type name).
A `talmaDropAny(v)` — LSB test (immediates skip, the R1 machinery), then
dispatch on the pointee's type_tag to the per-type walker — is the
mechanical fallback shape. Note: **type_tag currently has ZERO runtime
readers in the entire compiler** (verified: the only occurrence outside
synthesis is the write at :7752). It is exactly "conformance-carried-
not-tested" — which is what §5's Probe-0 is for.

### 1.4 The dead-into-consumer dataflow proof — type-free, NOT blinded

The proofs that gate reuse and borrow classification are **name-keyed
structural dataflow, consuming no types at all**:

- `paramEscapesFix` (:3741) — escape classification by Term shape and
  name equality; conservative-to-escape on TTuple/TBuiltin-store/unknown
  callee/lambda capture. No type reads.
- `buildBorrowSigsFix` (invoked :4602) — the T16h call-graph fixpoint
  over it.
- `consumedByTransmute` (:4295, GATE-B), `tailEscapes` (:4912),
  `usedBelow`, `placeDeadDrop`/`placeDeadDropPT` — all name-keyed walks.

Type-opacity does not degrade any of them: an existential cell flowing
dead-into-consumer is proven dead-into-consumer by the same walk. The
borrow-default convention's machinery survives opacity untouched. (The
only type-coupling is the SEEDING gates already counted in §1.1: sites 5
and 6 read `pTy` before the type-free machinery takes over.)

### 1.5 The two grades of existential — the decomposition that scopes the arc

The blindness in §1.1/§1.3 splits by where the hidden type appears in a
field's declared type:

- **Grade 1 — hidden type under a constructed heap type.** Field type is
  `Parser[E,X]` or `X -> Parser[E,B]` with X hidden. The FIELD's
  heap-ness is determined by the OUTER constructor (a data cell / a
  closure record — always a headered pointer), so `tyIsDropTracked` is
  STATIC and the inc sites (§1.1, 1/5/8) are unblinded. Only walker
  SELECTION is dynamic — resolved by the field cell's own type_tag
  (§1.3). **rumil's `Bind` is entirely Grade 1**: its hidden X appears
  only under `Parser[E,X]` and under the continuation's FnType (closures
  already drop via the type-agnostic `talmaDropClosure`). Fungal's shipped
  existential example is the same shape (`ZipP(left: Parser[A], right:
  Parser[B])`, type_table.rs:381–402).
- **Grade 2 — bare hidden field.** Field type is X itself. Heap-ness is
  instantiation-dependent (X=Long → raw prim; X=Lst → pointer): the inc
  decision is statically unanswerable, and no conservative answer is
  sound (§1.1). Grade 2 requires a REPRESENTATION decision: hidden values
  must be **RC-uniform** — every bare-hidden value is either a headered
  pointer or an LSB-tagged immediate, so `talmaIncRc`/`talmaDecRc`
  (already LSB-guarded since R1, :823) are unconditionally safe on them.
  That means boxing hidden prims, or tagging them `(v<<1)|1` (the OCaml
  move — R1 already built the discrimination machinery; the cost is one
  bit of range at existential boundaries only, since mono keeps everything
  else full-width).

**Scoping consequence:** the arc takes **Grade 1** (sufficient for the
`Bind`-shaped destination test) and defers Grade 2 **with the prerequisite
named**: an RC-uniform representation for bare-hidden values (tagged-prim
or boxed). Deferral is sound-by-construction only if the GADT slice's
surface REJECTS bare-hidden fields (a compile error naming the
limitation), not silently mis-handles them — same protocol as every
sound-by-omission deferral since T15.

**The claim boundary (audit correction, 2026-06-11).** Grade 1 plus
reconstruct-only proves the existential **CELL story** — construct,
reconstruct (reuse), drop. It does NOT cover existential **ELIMINATION**:
applying the hidden continuation (calling `Bind`'s `X -> Parser[E,B]`
field on the inner parser's result) materializes **bare-skolem locals** —
which is exactly the Grade-2 inc-safety question arriving through the
value flow instead of through a field declaration. Within the arc's slice
this is sound by UNREACHABILITY (skolem rigidity blocks constructing a
bare-skolem-typed value the surface restriction didn't already reject),
but the boundary must be carried in the claims: P4's deliverable and the
Fungal relay note are worded to the cell story, with elimination named as
deferred behind the same RC-uniform-word prerequisite as Grade 2 (§2.3).

**Ripple-back finding (Talma→Fungal, per the bidirectional discipline):**
Fungal's shipped existential ABI stores a bare-hidden prim as a RAW
sign-extended i64 in the slot (`expr.rs:1793–1800`) — safe today only
because Fungal's RC codegen is unwired (verified: zero retain/release
emitted, `codegen_rc_wiring.md`). The moment Fungal wires RC, raw hidden
prims are exactly the inc-on-a-non-pointer hazard above. Talma's
Grade-1/Grade-2 decomposition and the RC-uniform requirement for Grade 2
are findings Fungal's `ir_rc_injection` charter will need — this arc
should produce them as a relay note, not assume Fungal's current doc as
settled truth.

### 1.6 The third type-keyed fact family: recursive-ness / immediate-eligibility (audit correction)

§1.1's enumeration covered drop-tracking and heap-ness; the audit surfaced
a third family of type-keyed static facts the original enumeration
omitted. **Recursive-ness / immediate-eligibility is computed TWICE, in
parallel, at different levels:**

- `dataDeclIsRecursive` (def :1589, threaded :1895, FORMS level) —
  computed once per data decl and threaded into constructor synthesis
  (whether a nullary ctor becomes the R1 immediate `(id<<1)|1`).
- `typeHasImmediateVariant` (:3958, VT level) — the same predicate
  re-expressed over the completed vt, consulted by elabMatch's B-i
  lowering (whether the match scrutinee gets the immediate-aware tag-expr
  `(if (iand t 1) …)`).

Downstream sit the exact-shape recognizers `isImmediateTagExpr` /
`scrIsTagReadOnly` (the R1 §3c′ set) — the same synthesizer-decision-
mirroring pattern as §1.1's coherence set.

**Mono's obligation: keep both computations coherent under mangled
names.** `Cons$Long`'s tail field must read `Lst$Long` — at the forms
level (so `dataDeclIsRecursive` sees the instantiated type as
self-recursive) AND in the vt (so `typeHasImmediateVariant` agrees). The
failure modes are asymmetric and both real:

- **Divergence** (one level says recursive, the other doesn't): ctor
  synthesis and match lowering disagree about whether `Nil$Long` is an
  immediate or a headered cell → the R1 UAF signature (immediate-deref at
  `0x…fff9`), now on instantiated types.
- **Agreement-but-flipped** (both levels coherently fail to see the
  instantiated recursion): no crash — `Nil$Long` silently becomes a
  headered allocation per instantiation, regressing R1's zero-alloc
  NPE-safe Nil exactly where the combinator workload multiplies Nils.

**Consequences:** P1's freeze bar gains the
**`Nil$Long`-is-still-an-immediate fixture** (fired: zero-alloc under
heaptrack + the 21d-style UAF address assert as the divergence backstop).
P2 owes these predicates an explicit answer for skolem-carrying type
names (a skolem-named field neither matches the parent type's name nor
should accidentally match anything else — the rigidity property restated
at the forms/vt level).

## 2. The boxed/unboxed question, decomposed

The brief's "must existentials be boxed?" conflates three separable
claims. Decomposed, with the Fungal anchor level named per DESIGN.md §1.6 for each:

### 2.1 "The existential cell is heap-headered" — yes, and uncontroversial

An existential-carrying constructor cell is an ordinary data cell:
`[rc|type_tag|size|ctor_id][fields]`, allocated by arity, transmutable by
same-variant. Nothing existential about the cell itself. Anchor: Talma
shipped (R2/A4, byte-exact Fungal header); Fungal Rust-shipped +
doc-committed (`adt_heap_layout.md:62–77`); mycelium-uncommitted (no ADT
codegen exists in mycelium yet — verified, its codegen layer is skeleton).

### 2.2 "The hidden-typed FIELD is one slot" — what Fungal actually does, anchor named

Fungal stores every field — concrete, generic, or skolem-typed — as one
8-byte slot; narrow prims are sign-extended raw, pointers are pointers.
There is no inline multi-word storage and no witness/descriptor passed
alongside (verified: codegen has zero `Skolem` special-casing; the WALL-2
M2 design's commitment is "witness stays I64 end-to-end").

**Anchor level: Rust-shipped + layout-doc-committed, mycelium-UNCOMMITTED
— and the bootstrap itself carries an explicit FIXME** ("Phase 4: Need
TypeTable-based type_size_bytes()", `expr.rs:757, :800`) anticipating
per-type field sizes. So "all fields are uniform 8-byte slots" is NOT
settled destination truth on Fungal's side; it is the shipped bootstrap
shape with a recorded intention to revisit. Per the cross-project
discipline this is exactly the level where Talma may lead: Talma's own
uniform-slot layout is shipped and RC-fired; the arc's findings (§1.5)
become input to Fungal's open decision rather than the reverse.

### 2.3 The genuinely open RC question — the WORD, not the slot

Given one-slot fields, "boxed vs unboxed" reduces to: **what does the
word in a bare-hidden slot contain?**

- (W1) **Raw value** (Fungal today): prim stays raw. RC-blind — unsound
  under any RC that touches the slot (§1.5). Off the table for Talma.
- (W2) **RC-uniform, tagged**: hidden prims carry `(v<<1)|1`; pointers
  stay even. inc/dec/drop-dispatch unconditionally safe (R1's LSB
  machinery, already shipped and fired). Cost: 1 bit of range at
  existential boundaries only.
- (W3) **RC-uniform, boxed**: hidden prims box into a headered cell.
  Full range; allocation cost per boundary crossing.

This decision is **deferred with the arc** (it is Grade 2's prerequisite,
§1.5); the arc takes Grade 1, where the word is always a pointer to a
self-describing cell and the question doesn't arise. Recording W1's
unsoundness and the W2/W3 fork now is the option-preservation move: the
GADT slice's surface restriction (no bare-hidden fields) keeps both open.

## 3. The monomorphization decision, anchored

### 3.1 The decision: mono, conformant

Talma monomorphizes. Anchor: Fungal's cross-module mono at AOT codegen is
**Rust-shipped and exec-tested** (M24-E foundation,
`fungal_core/src/codegen/compiler.rs:376–426`; per-concrete-tuple
specialization named via `mangle.rs:92–140`, `map[Int,Bool] →
map_Int_Bool`; acceptance includes `test_cross_module_generic_exec`),
chartered in docs, mycelium-uncommitted (no mono in self-hosted yet).
Per DESIGN.md §1.6's conformance direction this is the type-system layer: Talma
conforms to mono. Independently of conformance, mono is what makes the RC
recipe transfer: every non-existential cell returns to concrete-typed,
and §1.1's seven gates work byte-unchanged. Skolem-carrying call edges
follow Fungal's WALL-2 M2 shape: the skolem type-arg routes to a
uniform-i64 specialization rather than collapsing (the one place
specialization can't see through).

### 3.2 Where the mono pass slots (against the T23.A pipeline)

The T23.A pipeline (main, :9018–9028):

```
expandDataDecls (vt) → injectRcPrelude → appendDropWalkers
→ elaborate → unrollDefns (:9022, T23) → captureRewriteDefns
   (= buildBorrowSigsFix → buildTransmuteSet → crwDefns/crwTerm/
      paramDropOwned/transmuteBody — ALL RC injection)
→ liftLambdas → typeCheck → emitProgram
```

Constraints, from §1's enumeration:

1. **Mono must complete BEFORE `captureRewriteDefns`** — every RC gate
   consumes declared types (§1.1); the RC pass must only ever see
   concrete (post-mono) signatures. This holds the T15 architecture
   ([[project-t15-rc-injection-architecture]]): RC stays a typed-AST
   rewrite, emit stays type-free.
2. **Mono should complete BEFORE `unrollDefns`** — E4 (:4475) reads
   `pTy`; a generic template's type-var param is unanswerable
   (conservative no-unroll is sound but needlessly excludes specialized
   instances that qualify). Specialize first, then unroll the concrete
   results.
3. **Data-decl mono interacts with the PRE-elab passes.** `vt` is built
   by `expandDataDecls` and consumed by `appendDropWalkers` (walker
   synthesis) and `elaborate` — all before any Term exists. Generic data
   instantiations must therefore be discovered and specialized either (a)
   at the FORMS level (a pre-elab scan: Talma's surface is fully
   annotated, so every instantiation of a data type is written in some
   annotation), or (b) by moving walker synthesis after a Term-level mono
   pass. (a) keeps the pipeline order intact and is the candidate the
   introducer PROPOSAL should cost first; (b) is the fallback if function
   instantiation discovery turns out to need typed call-site walking that
   forms can't provide (§3.4). **Audit-resolved (2026-06-11): (a) accepted
   candidate-first, with an obligation** — the P1 PROPOSAL must show the
   forms scan sees the instantiations MONO ITSELF MINTS, not only the
   ones user source spells: specializing a generic defn at `A=Lst$Long`
   can mint mentions of instantiations (`Pair$Lst$Long$Long`-shaped)
   written nowhere in user source, so the scan is a fixpoint over minted
   forms, not a single pass.
4. **typeCheck stays where it is** (post-RC, :9025). Post-mono the
   program is all-concrete except skolems; generic TEMPLATES are
   specialized away and never reach typeCheck or emit (Fungal-conformant:
   templates aren't codegen'd). The checker's extension is the GADT
   slice's skolem rigidity, not a polymorphic checking regime.

So the slot is: `elaborate → [P-mono] → unrollDefns → RC → …`, with the
data-decl half of mono at the forms level if (a) survives the introducer
audit.

### 3.3 Mono does NOT trip the no-fresh-name-counter hazard

The constraint that shaped T23 ([[reference-name-minting-no-counter]]:
names mint from (line,col); every RC pass is name-keyed; binder-duplicating
transforms conflate) does **not** apply to mono: mono duplicates WHOLE
defns (closed scopes — binders stay unique within each copy, and the
name-keyed RC passes operate per-defn), and the fresh names it needs are
DEFN names, deterministically minted from `name + type-arg mangle`
(Fungal's `mangle.rs` precedent — `map_Int_Bool`). No alpha-renaming, no
counter. This is a substrate argument FOR whole-defn specialization and
AGAINST any inline-style specialization shape.

### 3.4 The instantiation-discovery question (surfaced, not pre-decided)

Mono needs, per generic defn, the set of concrete type-arg tuples it is
called at. Two surface shapes can provide it:

- **(I1) Explicit type application** at call sites of generic defns
  (`(mapInc (Lst Long) xs)`-shaped). Instantiations are syntactically
  present; discovery is a forms-level scan; no inference machinery.
- **(I2) Inferred from argument types** (Fungal's shape: instantiations
  collected during type checking at saturated call sites,
  `infer.rs:6001`). Needs a typed call-site walk BEFORE mono — i.e.
  type-aware analysis earlier in the pipeline than typeCheck sits today.

I1 is the smaller introducer and is option-preserving (I2 can subsume I1
later; explicit type-app remains valid surface under inference — Fungal
itself accepts explicit args). I2 is the conformance endpoint.
**Audit-resolved (2026-06-11): I1 ratified as the introducer** —
conformance is about mechanism semantics (mono at AOT codegen,
per-concrete-tuple specialization), not inference staging; I2 is
deferred-not-precluded. The P1 PROPOSAL owes the I1 surface shape and the
I2 migration story.

### 3.5 Type representation under mono (the R2/A4 lesson applied)

`(data Type)` is `Prim | DataType(np,nl) | FnType(...)` (:672) —
DataType is name-only nominal. The blast-radius lesson from R2/A4
("a representation change's blast radius is every reader — enumerate them
or find the invariant that makes the change invisible") argues for the
representation that adds NO readers: **instantiated types are plain
nominal `DataType`s with mangled names** (`Lst$Long`), minted at mono
time. Then tEq, tyIsDropTracked, buildDropCall, vtTypeTag, the walkers,
the emit path — every existing reader — work byte-unchanged; type ARGS
exist only transiently inside the mono pass. Skolems can ride the same
shape (a fresh nominal name per skolem scope — name-equality IS skolem
rigidity in a nominal tEq), with the alternative (a new Type variant)
costed in the GADT slice's PROPOSAL.

**Audit-resolved (2026-06-11): mangled-nominal RATIFIED, two conditions.**
(1) The mangle separator must be un-mintable from user source by the
lexer — **discharged**: the identifier class is
`[a-zA-Z_][a-zA-Z0-9_-]*` (`isIdentStart` :1076, `isIdentChar` :1081), so
`$` (byte 36) cannot appear in any user-lexed name; `Lst$Long` is
collision-free against all user source by construction. (Note this is
STRONGER than the existing synth-name discipline — `talmaDrop<T>` /
`synthCtorName` concatenate lexable characters; the `$` separator should
be the pattern for all P-arc minting.) (2) The `vtTypeTag`
ordinal-stability check is a P1 freeze-bar GATE, not an assumption: tags
are assigned by first-occurrence order over the vt (:3995), and mono
minting vt entries must leave tag assignment deterministic across the
fixed-point self-emit — gate it, don't argue it.

## 4. Tier candidates — candidates, not commitments

Per the closures-arc precedent (§2 of `talma_tier11/ARC-PROPOSAL.md`):
candidates with sequencing rationale; substrate decides the splits.
Generics is the project's biggest type-system jump and is EXPECTED to
split (the brief says as much).

### Probe-0 (pre-P1, no tier number): the header-consumer probe

§5. Runs before any type-system work; produces a finding doc, not a tier.

### Candidate P1: generics introducer (likely splits)

Type parameters on `data` and `defn` (`data (Lst A) …`), the I1 explicit
type-application surface (§3.4), forms-level instantiation discovery,
whole-defn/whole-data specialization with mangled-nominal naming (§3.5),
generic templates excluded from elab/RC/typeCheck/emit. Freeze bar: the
specialized program is byte-equivalent to what the hand-monomorphized
program produces today; the full RC fixture suite green; parent-baseline
bootstrap (never a cached seed); **plus two audit-added gates
(2026-06-11)** — the `Nil$Long`-is-still-an-immediate fixture (§1.6:
zero-alloc under heaptrack + the UAF address-assert divergence backstop)
and the `vtTypeTag` ordinal-stability gate (§3.5 condition 2).

Natural split lines (the introducer PROPOSAL's
call): (P1a) generic `data` + instantiation-at-annotation only — exercises
vt/walker/ctor synthesis under mangled names with zero call-site
machinery; (P1b) generic `defn` + call-site type application + defn
specialization. **Audit-resolved (2026-06-11): the P1a/P1b split ratified
as drawn.** The polymorphic-array-typing carry-forward (the tEq Long
bridge, :3531) is NOT taken by default — it is a compiler-source dogfood
question, and the arc's mission is the existential proof; it stays on the
candidate space for a later tier (or this arc's bulk-dogfood tail) per
[[feedback-no-skipping-ahead]].

### Candidate P2: the GADT-existential slice

Only as much GADT as produces an existential cell: per-variant
result-type annotation (the §1.5 surface mechanism), variant fields
allowed to mention type params NOT bound by the result (the existential),
skolem introduction at match arms, skolem rigidity in tEq. **Surface
restriction: bare-hidden fields rejected** (Grade 2 deferral, §1.5) —
hidden types may appear only under constructed heap types (Grade 1, the
`Bind` shape). NOT full GADT refinement (no type-parameter refinement at
match sites beyond what skolem binding needs); NOT typeclasses.
Conformance anchor: Fungal's shape-C skolem machinery
(`type_table.rs:381–402`, WALL-2 M2) — Rust-shipped 2026-06-09,
mycelium-uncommitted.

### Candidate P3: existential RC closure

The one genuinely new RC mechanism: `talmaDropAny` — LSB test, then
type_tag-dispatched walker selection (§1.3) — injected where a
hidden-typed field needs dropping; plus the audit that the seven §1.1
gates behave correctly on skolem-typed values (drops conservative-leak is
NOT acceptable here — Grade 1 makes them statically answerable; P3 proves
it with fired instruments). The T15 single-gate invariant carries: if
skolem-typed values join the tracked set, inc and drop join atomically.

### Candidate P4: the re-probe (the tier the arc exists for)

Re-run the reuse-fork measurement on an existential-cell reconstruct
workload (a `Bind`-shaped fold/rebuild). The question, sharpened by §1.2:
**does GATE-A fire on the existential reconstruct** (same-variant identity
is type-opacity-proof, so it should — that's the hypothesis to falsify),
and is the reclaim flat under heaptrack with the poison/dec-below-zero
backstops live? **The fixture must fit GATE-A's shape** (audit, 2026-06-11):
a single drop-tracked BORROW-classified param and the canonical
match-on-param body (:4100–4138) — a fixture outside that shape measures
the gate not firing, not the existential question. Outcomes: static holds
→ strongest recipe, dynamic fallback never built (per the brief: don't
pre-build dropru); static fails → the failure shape names the dynamic
fallback tier (and gives Size its consumer). Either outcome is the
deliverable; the finding doc + relay note to Fungal closes the arc —
**both worded to the CELL story per §1.5's claim boundary** (construct /
reconstruct / drop; existential ELIMINATION deferred behind the
RC-uniform-word prerequisite).

### Sequencing rationale

Probe-0 → P1 → P2 → P3 → P4. P2 needs P1's type parameters; P3 needs
P2's cells to exist; P4 needs P3's soundness (a reuse measurement on
unsound RC measures nothing). The unroll-depth tier (T24) stays banked
behind the whole arc per the standing decision; its gate gets re-walked
against the post-mono compiler anyway (mono changes which defns are
self-recursive concrete instances — the E1/E4 census shifts).

## 5. Probe-0: the case for running it first (recommended: run it)

A hand-built blinded-cell experiment under the CURRENT monomorphic
compiler, firing the header consumers mechanically before the type system
exists — the reuse-fork-probe lineage (source byte-identical, finding doc,
no tier/tag).

**What it is.** A fixture (plus, if needed, a CLIF-edit in the
`elide_consT.py` tradition) that: builds cells of two or three data types
plus R1 immediates; ERASES their static types through the one
type-erasure shape the language already has (`loadI64` from an array —
the tEq Long bridge, :3531 — is exactly "a value whose static type tells
the RC machinery nothing"); then reclaims them through a HAND-WRITTEN
`talmaDropAny` defn in fixture source — LSB test, `(loadI32 (isub p 12))`
type_tag read, switch dispatching to the synthesized `talmaDrop<T>`
walkers by name (they are injected forms, callable from source). Fired
under the standing instruments: heaptrack flat, dec-below-zero, poison
backstop, caged runs.

**Audit-resolved (2026-06-11): APPROVED, runs before P1, two observables
added.** (1) A `vtTypeTag` VALUE sanity check — assert the runtime-read
tags match the first-occurrence ordinal scheme (:3995, 100+), not merely
that dispatch lands somewhere; this is the field's first-ever value
verification. (2) An R1 immediate pushed through the SAME erasure into
`talmaDropAny`, so the LSB-skip leg fires too — not only headered
dispatch. The auditor re-fires the probe; the finding doc returns through
the user before the P1 PROPOSAL stages.

**The case FOR, argued from substrate:**

1. **type_tag has never had a fired consumer** (§1.3: zero runtime
   readers; the only occurrence is the write at :7752). The R2 lesson is
   that conformance-carried-untested is exactly where wrongness hides —
   and §1.3 puts this field at the CENTER of the arc's hard case
   (drop-dispatch). Firing it costs a fixture; finding a wrong tag value
   in P3, mid-arc, costs a tier.
2. It de-risks the arc's TERMINAL mechanism (P3's `talmaDropAny` shape:
   LSB-vs-header interplay, dispatch-then-recursive-walk soundness,
   immediate-skip) for zero type-system prerequisites.
3. It is cheap and self-contained: the erasure shape, the walkers, the
   instruments, and the caged-run discipline all already exist.
4. Precedent fit: the reuse-fork probe decided that fork's direction
   before its tier was built; this probes the option space the same way
   (if type_tag dispatch is somehow unworkable, the arc learns it before
   P1, while re-scoping is free).

**The case AGAINST, stated honestly:** the probe's cells are
hand-simulated — it validates the MECHANISM, not the generics-produced
shapes, the static gates, or anything about skolems; a green Probe-0 must
not be reported as "existential RC proven" (the achieved-vs-simulated
line the auditor has flagged before). And if the audit prefers all
evidence to come from compiler-produced shapes, the probe is skippable:
P3 would fire the same consumers later, just with the arc's bulk already
sunk.

On balance: run it. The asymmetry is a cheap early falsifier against an
untested header field the whole arc leans on.

## 6. Option-preservation notes

- **Mangled-nominal types (§3.5)** preserve every current reader; a later
  arc can still introduce a structured generic Type representation (HKTs,
  typeclasses-era needs) — mangling is an encoding, not a ceiling.
- **Grade-2 deferral (§1.5/§2.3)** is soft exclusion via surface
  restriction with the prerequisite named (RC-uniform word: W2 tagged vs
  W3 boxed both open). Hard-excluding bare-hidden fields permanently
  would be the failure mode; the GADT slice's error message should name
  the deferral.
- **Dynamic dropru** stays unbuilt unless P4 demands it (the brief's
  standing instruction) — and §1.2's finding says if it is ever built,
  its consumer is type_tag-plus-Size, not Size alone.
- **I1 explicit type-app** does not preclude I2 inference (Fungal accepts
  explicit args under inference); I2-first WOULD preclude the small
  introducer.
- **Typeclasses, HKTs, variance** — off the arc (DESIGN.md §1.6: the
  reified-Bind reading keeps HKTs off the rumil-critical-path; the
  open user question about typeclass demotion stays open, untouched by
  this arc).

## 7. What this arc may surface in T23.A

Per [[feedback-bug-vs-limitation]], expected resistance, framed in
advance: the tEq Long bridge (:3531) meeting generic element types; the
annotation-only `parseType` (:2351) meeting type-parameter mentions;
`vtTypeTag`'s first-occurrence ordinal meeting synthesized instantiation
entries (tag stability across the fixed point must be re-verified when vt
grows mono-minted entries — a freeze-bar item for P1); typeCheck's
accommodations for RC-injected shapes meeting specialized defns. All
stage-of-development gaps the introducer surfaces, not defects.

## 8. Open questions for the audit — resolved 2026-06-11

All resolved 2026-06-11; resolutions recorded inline at the cited
sections, summarized here:

1. **The Grade-1/Grade-2 decomposition (§1.5)** — ACCEPTED as the arc's
   scoping spine, superseding the brief's "blinded size → Size-field
   fallback" framing, with the claim boundary added (§1.5: cell story vs
   elimination).
2. **Probe-0 (§5)** — APPROVED, runs before P1, two observables added
   (vtTypeTag value sanity; R1 immediate through the LSB-skip leg).
   Auditor re-fires; finding doc returns through the user before P1.
3. **P1 split / I1** — P1a/P1b RATIFIED as drawn; I1 RATIFIED as the
   introducer (conformance is mechanism semantics, not inference
   staging; I2 deferred-not-precluded).
4. **Mangled-nominal (§3.5)** — RATIFIED with two conditions: separator
   un-mintable by the lexer (discharged, `$` outside the ident class,
   :1076/:1081) and the vtTypeTag ordinal-stability check as a P1
   freeze-bar gate.
5. **Forms-level data-mono (§3.2 point 3)** — ACCEPTED candidate-first,
   with the obligation that the P1 PROPOSAL show the forms scan reaches
   the instantiations mono itself mints (fixpoint, not single pass).
6. **What the framing missed** — three audit corrections folded in:
   site 10 / the §1.1 coherence set, the §1.6 recursive-ness/
   immediate-eligibility fact family, and the §1.5 claim boundary.

## 9. Out of scope for this arc

- Typeclasses, HKTs, variance, associated types (later arcs; DESIGN.md §1.6 keeps
  them off the rumil-critical-path under the reified-Bind reading).
- Full GADT refinement beyond skolem-producing existential cells.
- Grade-2 / bare-hidden fields (deferred, prerequisite named: §2.3).
- Dynamic dropru fallback (built only if P4 demands).
- Surface-shift, currying (still malformed pre-§1.5-surface), hosting
  rumil itself.
- T24 unroll depth (banked, label reserved, sequenced after the arc).
- The call-bound inliner / upstream Cranelift namespace fix.
- Polymorphic-array-typing bulk dogfood of compiler.talma (candidate
  space only, §4-P1).

## Discipline (carried unchanged, restated as the arc's standing bar)

Fired instruments for every RC claim (poison / dec-below-zero /
heaptrack, caged runs); source-level hand-tests invalid; enumerate
readers before any representation claim; every tier's freeze includes the
parent-baseline bootstrap, never a cached seed; suites watched to
completion before any gate-status claim.
