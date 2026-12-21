# R2 proposal — packed ObjectHeader (rc + type_tag + size), ctor_id at payload slot 0 (A5)

**Workspace:** `talma_tier20` (next free; numbering cosmetic per DESIGN §13). Tier 2 of the
value-representation arc, brief `docs/VALUE_REPRESENTATION_ARC_PLAN.md` §R2, conforming
Talma's heap-cell header to Fungal's settled `ObjectHeader` (`fungal/docs/adt_heap_layout.md`).

**Layout decision: A5 (audit-ratified, relay 3 — supersedes A4).** Widen the header to Fungal's
byte-exact `[rc:u32@0 | type_tag:u32@4 | size:u32@8]` (+ reserved@12) UNIFORMLY for every headered
cell (ADT + closure); **ctor_id stays at payload slot 0** (`getField v 0` unchanged). This keeps the
~45 hand-written `(getField x 0)` tag-reads on the self-recursive types Term/Type FROZEN — the
finding that sank A4 (`TAG_READ_SCOPE_FINDING.md`). The header — rc/type_tag/size, everything the
recipe and the polymorphism arc's existential-reuse fallback consume — is byte-exact; the sole
divergence from Fungal is ctor_id's byte position (cell byte 16 vs Fungal's byte 12), a consumer-free
deferral. Cons = 40B (16 header + 8 tag@slot0 + 16 fields). BUILT and self-hosting; freeze bar green.
A4 (recursive-cell ctor_id at p−4) is in the §2 history fold with the finding that superseded it.

**Class:** §4.2 runtime-semantics (fixed-point necessary but not sufficient; memory-behaviour
smoke test required; 2× budget). **PROPOSAL-first** — staged for substrate audit BEFORE any
emit change. Per `[[feedback-verify-inc-before-drop]]` every soundness claim is re-fired
against runtime instruments with mixed immediate/pointer values; source-level hand-tests are
invalid.

**Baseline:** `tier19-frozen` (dade1de), R1 fixed point reconstructed to
`talma_tier19/frozen.clif` (629581 bytes) as the R2 bootstrap seed; tier20 seed verified
byte-identical to it.

---

## 0. Substrate correction to the brief (verified against source — the auditor flagged this)

`VALUE_REPRESENTATION_ARC_PLAN.md` §R2 describes today's layout as `[rc:i64][tag:i64]`
two-word. **It is not.** Verified against `emitHeaderStores` (:7304), `emitHeaderFieldStores`
(:7297), `emitTuple` (:7244), and `rcPrelude` (:822):

- **Today (tier19):** a SINGLE `[refcount:i64]` at base+0. Payload pointer `p = base+8`.
  ctor_id (the tag) lives in **payload slot 0** (`getField v 0`); field j at **slot j+1**
  (`getField v (j+1)`). `emitHeaderStores` stores rc=1 at base+0, then `emitHeaderFieldStores`
  stores `vids[i]` at base+(i+1)*8 (vids[0] is the tag), and returns base+8. allocSlots =
  (1 + n)*8 where n = 1 (tag) + fields. RC ops read rc at `p-8`. Cons = (1 rc + 1 tag + 2
  fields) * 8 = **32 bytes today** (coincidentally already Fungal's 32 — see §5).

So R2 **adds** type_tag + size and **relocates** ctor_id out of the payload; it does not
replace a phantom second header word. This reframes the whole tier and is the substrate the
rest of this PROPOSAL is written against.

## 1. The conformance target (Fungal, exact — verified against the doc)

`ObjectHeader` (12B) + ctor_id (4B) + fields (8B each), payload pointer at byte 16:

```
 byte:  0       4         8      12          16        24
        [rc:u32][type_tag:u32][size:u32][ctor_id:u32][field0:i64][field1:i64]...
        |<------------ ObjectHeader (12B) ----------->|<-- ctorid -->|<-- payload (p) -->
```

- `rc:u32` at byte 0, `type_tag:u32` at byte 4, `size:u32` at byte 8 (size = payload bytes).
- `ctor_id:u32` at byte 12.
- fields at byte 16+, 8 bytes each (all i64, per the doc's "all field values stored as i64").
- **Cons(1,rest):** 12 (header) + 4 (ctor_id) + 16 (2 i64) = **32 bytes** — same total as today,
  but repartitioned. Type tags: builtins 1-99, user 100+.

**The one structural fact that drives everything below:** Fungal reads ctor_id and fields
through runtime helpers (`hypha_adt_get_constructor_id`, `hypha_adt_get_field`) — an
indirection layer that hides the u32-at-byte-12 / i64-at-byte-16 packing. **Talma has no such
layer:** `getField v slot` inlines as a single `load.i64 (p + slot*8)` (emit at :7062),
used IDENTICALLY by field accessors, the drop walker's field-drop chain, match lowering, and
R1's pointer-branch tag-read. Talma's entire notion of "slot" is `p + slot*8`, i64-strided.

## 2. The layout decision — A5 (built); A4 superseded mid-build

**FINAL: A5** (relay 3). The A4 analysis below is preserved as history — it was ratified, built,
and **failed the self-host fixed point**: A4 relocates ctor_id to the header for the two
self-recursive types (Term, Type), but ~45 hand-written `(getField x 0)` tag-reads on those types
(in `tEq`, `tyIsDropTracked`, every RC/rewrite walker) then read the wrong slot — the finding in
`TAG_READ_SCOPE_FINDING.md`. A5 keeps ctor_id at payload slot 0 for ALL headered types (those ~45
sites frozen), widening only the header (rc/type_tag/size u32, uniform). Built, self-hosts, freeze
bar green; Cons = 40B. The A4 detail in §2–§8 below reads as the superseded plan; the as-built
spec is the A5 summary at the top of this file + `FREEZE_READINESS.md`.

### 2-A4 (superseded). The recursive/non-recursive ctor_id fork

**Ratified to A4** (auditor relay 2). A4 forks ctor_id placement on the recursive/non-recursive
partition R1 already built (`dataDeclIsRecursive` :1580, `typeHasImmediateVariant` :3862):

- **Recursive-with-fields types** (Term, Type, FnSig, …, and user lists): byte-exact Fungal layout
  — `[rc:u32|type_tag:u32|size:u32]` (12B) `[ctor_id:u32]` (4B, at p−4) `[fields:i64...]`, payload
  p = base+16. **32B Cons, 1:1 recipe transfer** on exactly the cells the polymorphism arc consumes.
- **CoreType / CallConv** (the only non-recursive headered types — verified against the data-decl
  enumeration): ctor_id **stays at payload slot 0**, `getField v 0` unchanged. The header widening
  (rc:u32/type_tag/size) still applies uniformly through `emitHeaderStores`; only ctor_id *placement*
  forks on recursive-ness.

**Why A4 is the faithful "full conformance" reading, not a compromise (auditor-verified against
Fungal `expr.rs`):** Fungal's heap `ObjectHeader` exists ONLY for recursive-with-fields cells.
No-field constructors are tagged immediates (`expr.rs:76,:723`, returned pre-allocation);
non-recursive-with-fields go to a stack slot (`:765`), never the header. So Fungal never puts a
CoreType/CallConv-shaped (no-field) type in the ObjectHeader at all — A3 would have byte-matched a
shape that doesn't exist on the other side AND pushed those types the wrong way on the boxing axis
(their Fungal destination is immediates = zero boxing). A4 puts the header exactly where Fungal puts
it (recursive cells) and leaves the non-recursive types where R1 left them.

**A4 dominates my earlier options:** vs A3 — same recursive-cell byte-exactness, smaller frozen-code
movement (§4 re-walk scoped to R1's machinery only, NOT +13 hand-read sites), no bridge-door
question; vs A2 — no +8B-forever. **I missed it because I bundled "ctor_id moves" with "byte-exact"
— a false dichotomy R1's own recursive/non-recursive partition already refutes.** (My A1→A2→A3 path
is retained below as honest history; A4 supersedes all three.)

### 2.1 The scoping fact A4 needs resolved (traced — slightly different from the relay's framing)

A4 forks ctor_id placement at `emitTuple` time, keyed on whether the constructor's parent type
(`fnSigRet (ecSig ctx)`, a DataType carrying the type name) is recursive. **R1's `typeRec` is
computed at expand time (:1880) and not persisted; the recursive-ness is not available at emit.**

The relay suggested threading the bit into `DataEntry`. **Traced finding: DataEntry is the wrong
table.** `DataEntry` (:589) + `ecData` (:6738) is the **data-SYMBOL table** (`(bytes …)`/extern-data
globals, consumed by `emitAddrof` :7314), not the type/variant table. The type info lives in `vt`,
which — traced through the pipeline — is **alive in `main` right up to the `emitProgram` call
(:8368)** (passed to `elaborate`/`captureRewriteDefns`/`typeCheck`) but **not threaded into emit**.

Two clean paths (I recommend the first):

- **(P-emit-vt) — thread `vt` (or a recursive-type-name set derived from it once) into emit.**
  `emitProgram`/`emitDefns`/`emitFunction` already carry `unit`; add `vt` alongside it (one arg
  through 3 fns + into `emitCtx`), and `emitTuple` computes recursive-ness from `fnSigRet`'s type
  name via the existing `vtTypeIsRecursive` predicate (R1 already wrote it, :3862's helper). Smallest
  surface; `vt` is already in `main`. **Recommended.**
- **(P-synth-flag) — widen `DefnEntry`/Term with a recursive bit at synth time.** Larger: needs a
  field-add threaded through elaborate/typecheck, and the placement still can't be a pure tuple-slot
  decision (the header is below the payload pointer, not expressible as a tuple element — confirmed:
  emit MUST treat the tag specially regardless, so it needs the bit at emit anyway). No advantage
  over P-emit-vt.

**A purely-synth fork is impossible** (worth stating since it's the intuitive first guess):
`synthCtorBody` builds `(tuple (tagV) f…)` and emit stores elements positionally, but ctor_id at p−4
is *behind* the payload pointer — not any tuple slot — so emit must place it specially and therefore
must know recursive-ness at emit. P-emit-vt provides that. **I'll build P-emit-vt unless the audit
prefers otherwise.**

<details><summary>Retained history: the A1/A2/A3 path that A4 supersedes (honest record, not active)</summary>

I reached A4 via three wrong intermediate positions, recorded per retroactive-coherence:
- **A1** (byte-exact, ctor_id u32 at p−4, inlined `loadI32(p−4)`): 32B, 1:1, but moves R1's
  machinery AND — via the §7 finding — the 13 hand-read CoreType/CallConv sites (~16 frozen sites).
- **A2** (ctor_id stays i64 at slot 0, padded 16B header): R1 frozen, but **40B** (alignment-corrected
  from my erroneous 36B), +8B/cell forever, and STILL not ctor_id-conformant to Fungal.
- **A3** (A1 layout + a centralized `talmaTagOf` helper mirroring Fungal's indirection): byte-exact,
  cleaner recognizer shape, but the helper is a compiler-self-called fn → bridge-door hazard (must be
  a synthesized prelude defn via `injectRcPrelude` :2157, never an emitted self-called builtin, or it
  fails the two-build check). Moot under A4 (no helper; recursive-cell tag-read inlined,
  non-recursive unchanged) but **recorded so it's not lost if A4 ever falls back to a helper design.**

All three shared the false premise that byte-exactness forces the 13 non-recursive sites to move. A4
breaks it by forking on the partition R1 built for exactly this.
</details>

## 3. The mechanical half (header widening + slot shift) — A4

**Two layouts under A4, forked on recursive-ness:**
- **Recursive cells:** rc:u32 at p−16, type_tag:u32 at p−12, size:u32 at p−8, ctor_id:u32 at p−4,
  field j at p+j*8 (p = base+16). The tag leaves the payload; field accessors/walker slots shift
  down by 1; the tag-read moves (§4).
- **Non-recursive headered cells (CoreType/CallConv):** rc:u32 at p−16, type_tag:u32 at p−12,
  size:u32 at p−8, **pad/unused at p−4**, ctor_id:**i64 at payload slot 0** (p+0), field j at slot
  j+1 — i.e. today's payload shape behind the widened header. `getField v 0` still reads the tag;
  the 13 hand-read sites and the accessor/walker slots are UNCHANGED for these types.

The header widening (rc→u32 at the new offset, +type_tag +size) is **uniform** through
`emitHeaderStores`; only ctor_id placement + the consequent field-slot base forks on recursive-ness.

Touch-points (traced):
- **`rcPrelude` (:822)** — `talmaIncRc`/`talmaDecRc`/`talmaRcGuard` read rc at `p−8` → move to
  `p−16`, and read/write it as **u32** (`loadI32`/`storeI32`, masked) not i64. `talmaDropClosure`
  frees `p−8` size 16 → frees `p−16`. The R1 immediate-skip `(iand p 1)` is UNCHANGED (immediates
  never dereferenced — the LSB dispatch is offset-invariant; confirmed §4).
- **`emitTuple`/`emitHeaderStores` (:7244/:7304)** — store rc=1:u32 at base+0, type_tag:u32 at
  base+4, size:u32 at base+8; return base+16. Then FORK on recursive-ness (the §2.1 `vt`-derived
  bit, read from `fnSigRet (ecSig ctx)`'s type name): recursive → ctor_id:u32 at base+12, fields at
  base+16+i*8 (allocSlots = 16 + n_fields*8); non-recursive → ctor_id:i64 at base+16, fields at
  base+16+(i+1)*8 (allocSlots = 16 + (1+n_fields)*8). type_tag + size are NEW stores both ways (§3a/§3b).
- **`emitHeaderFieldStores` (:7297)** — recursive: fields at base+16+i*8, the tag is now the header
  ctor_id store (not a field). non-recursive: unchanged shape (tag at slot 0, fields at slot 1+),
  just behind the wider header.
- **Field accessors (`synthFieldAccessor` :1698)** — recursive types: field j reads `getField v j`
  (slot starts at 0 not 1). Non-recursive: unchanged (`getField v (j+1)`). The slot base is forked
  at `expandVariantFields` via `typeRec` (already computed at expand time — §2.1 note: synth HAS
  `typeRec`, so the accessor-slot fork is free here; only emit needs the threaded bit).
- **Drop walker (`synthVariantDropChain` :1983, `synthDropSwitch` :2020, `synthDropBody` :2051)**
  — recursive: field-drop slots shift down by 1, the tag-switch scrutinee becomes the new ctor_id
  read (§4); `talmaFree (isub p 8)` → `(isub p 16)`; `minAlloc` recomputed. (The drop walker only
  runs for DataTypes with heap fields; CoreType/CallConv have no heap fields so their walker bodies
  are trivial — the slot fork barely touches them, but the `p−16` free-base + u32 rc are uniform.)
- **`tGetFieldAddr` (:4400)** / `buildTransmuteStores` (:4382, T18) — recursive-cell in-place field
  stores shift to base+16+i*8 (§5 confirms transmute survives). Transmute only fires on recursive
  reconstruct shapes, so this is recursive-only by construction.

## 3a/3b. type_tag and size — the new header fields

- **`size:u32`** = payload bytes (per the Fungal doc). Recursive cells: ctor_id(4) + fields(n*8).
  Computed at construction in `emitHeaderStores`, stored as u32 at base+8. **This is the
  load-bearing field** — the existential-reuse-fallback enabler the polymorphism arc consumes
  (`POLYMORPHISM_ARC_PLAN.md` :50/:57). R2 stores it correctly; nothing in R2 reads it (see §6).
- **`type_tag:u32`** = the type's runtime tag (user types 100+, assigned incrementally during
  compilation). Needs a type→tag assignment pass over the vt (deterministic, declaration-order
  + 100 offset, mirroring Fungal's scheme). Stored at base+4. The vt is the same one §2.1 threads
  into emit, so the type→tag map can ride along with the recursive-bit lookup (one emit-ctx
  addition serves both).

## 4. The soundness crux — the §3c′-analogue (recursive-cell ctor_id relocation re-touches frozen R1)

**This is where the auditor will re-fire.** Under A4, for RECURSIVE types the tag-read moves from
`(getField t 0)` to ctor_id at p−4. R1's match-lowering only ever produces the immediate-aware
tag-expr for **immediate-carrying = recursive** types (R1's B-i gate), so the R1 machinery that
moves is exactly the recursive-cell pointer-branch read — and the 13 hand-read CoreType/CallConv
sites do NOT move (they're non-recursive; A4 leaves their `getField v 0` tag-read intact). The
moving set:

1. **`immediateTagExpr` (:3900)** — its pointer branch is `(getField t 0)`. Becomes the new
   recursive-cell ctor_id read (the §2 shape: `(loadI32 (isub t 4))` under A4's inlined recursive
   tag-read). The immediate branch `(ishr t 1)` and the LSB test `(iand t 1)` are **UNCHANGED** —
   immediates are never dereferenced; the ripple is confined to the pointer branch.
2. **`isTagGetField` (:4817)** — the exact-shape recognizer for the pointer-branch tag-read. Must
   recognize the new recursive-cell shape instead of `(TGetField (TVar t) 0)`.
3. **`isImmediateTagExpr` (:4844)** — composes `isTagGetField` for its else-branch; moves with it.
4. **Consumers `scrIsTagReadOnly` (:4863) and `paramEscapesFix`'s TSwitch arm (:3665)** — the two
   borrow-classification predicates R1's sweep proved load-bearing. They call `isImmediateTagExpr`,
   so they move automatically IF (2)/(3) are updated correctly — but the **exact-shape match must
   stay exact** for the new shape, or the R1 leak/double-free interaction reopens (LIVE=50000 was
   the R1 fired signature; a double-free the dangerous direction).

**The obligation: re-walk R1's full sweep under the new recursive-cell tag-read shape.** R1's
`PARAMESCAPESFIX_FINDING.md` enumerated 12 TSwitch-scrutinee walkers + the recognizers and proved
exactly two flip. R2 changes the scrutinee Term shape those 12 see (the match-lowering scrutinee
for a recursive type is now `(loadI32 (isub t 4))` wrapped by the immediate-aware tag-expr). The
completeness claim must hold AGAIN: re-verify that the same two (and only those two) need the
recognizer, and that `countVarUses`/`usedBelow`/the transmute matchers stay inert under the new
shape. The R1 sweep table is the template; R2 re-runs it. **Scope: R1's machinery only — A4 keeps
the 13 hand-read non-recursive sites out of this set entirely (that is A4's whole point over A1/A3).**

**The static-gate/runtime-primitive split (R1 §4) is preserved unchanged:** `tyIsDropTracked`
stays the static raw-i64 exclusion; the runtime LSB skip stays in the primitives. R2 only moves
*where the recursive-cell pointer-branch reads the tag*, not *whether* a value is RC-tracked.

## 5. Freeze bar (same shape as R1 — representation change is invisible to the fixed point)

Per R1's meta-finding, a representation change with no self-compile consumer is invisible to
every self-compile gate, so external mixed-value fixtures carry the verification:
- **RC instruments green with MIXED immediate/pointer values through the NEW header offsets** —
  the `churn_consume`/`list_consume` fixtures (Cons pointers + Nil immediate) flow through the
  relocated rc:u32-at-p−16 reads; dec-below-zero / poison / rc-guard stay green.
- **R1 leak/UAF backstops reproduced under the relocated tag-read** (the §4 §3c′-analogue must
  stay live): the two leak backstops (revert each recognizer → churn leaks) and the UAF backstop
  (revert the LSB skip → immediate deref crashes) must still fire — at the new fault address
  (p−16 not p−8 for the rc read; the immediate-deref address recomputed).
- **Cell-size + alloc-count measured** — recursive Cons lands at **32B** (Fungal-exact byte-for-byte;
  today is also 32B, so it repartitions without growth), measured via the malloc-size interposer.
  Non-recursive CoreType/CallConv cells: their header widens (rc→u32 + type_tag + size + pad = 16B)
  while the payload is unchanged — a size change for those cells, but they are tiny, non-churned,
  and never the per-iteration allocation (the alloc-count win is on the recursive cells). The
  size:u32 field present and correctly valued for recursive cells.
- **T18 transmute still fires** — `reuse_mapinc` must still do in-place field stores at the NEW
  field offsets (confirm `buildTransmuteStores` shifted correctly; transmute count unchanged).
- **type_tag present + correctly valued** but NOT exercised (§6).
- **Self-host strong fixed point** (clif_B == clif_C) + **all standing gates + R1 21a–f green**
  under the new layout.

## 6. Honest scoping — type_tag is conformance-carried, not tested

**Stated plainly per R1's meta-finding:** Talma synthesizes per-type drop walkers **statically**
(the walker name is resolved at compile time from the field's declared type) and has **no runtime
type dispatch** — nothing in Talma reads `type_tag` at runtime. So type_tag is **vacuous on
self-compile and on every fixture**: the freeze bar can assert it is *present and correctly
valued* (the right type's tag in the header, verifiable by inspecting the emitted store), but
**cannot exercise it**. It is carried for conformance (the recipe-transfer 1:1 win and the
polymorphism arc's eventual runtime type-check consumer), not because R2 uses it. This is not a
gap — it is the §4.2 representation-tier pattern: the field earns a consumer at the polymorphism
arc (`POLYMORPHISM_ARC_PLAN.md`). I flag it so the freeze reads as conformance-carried, not tested.

`size` is the same in kind (no R2 consumer) but it is the deliberately-planted enabler, so it
gets the same "present + correctly valued" assertion with the explicit note that its consumer is
the existential-reuse fallback.

**Destination note (per auditor relay 2) — CoreType/CallConv are a headered way-station, not their
Fungal destination.** A4 leaves these two no-field types headered (with the widened header). Their
actual Fungal destination is **immediates** (they are no-field types → tagged integers, zero
boxing — `expr.rs:76,:723`). A4 does not move them there; it keeps R1's deferral. This is a
**conscious deferral, not an oversight**: it is recipe-irrelevant (these types are never reused,
reconstructed, or made existential — they carry no RC interaction the recipe transfers), and it is
option-preserving toward eventual immediates (the same B-i partition that gates A4's ctor_id fork is
exactly the gate a later tier flips to make them immediate). R1 kept them headered to hold the UAF
surface to one mechanism; A4 inherits that, and the move-to-immediates is a clean future step on the
partition R1/A4 maintain. Stated so it reads as deliberate, not missed.

## 7. Scope boundaries

- **One tier = the packed 12B header (rc/type_tag/size u32) applied uniformly + the recursive-cell
  ctor_id relocation to the header (4B) with the consequent field-slot shift + the R1 recursive-cell
  tag-read move (§4) + the §2.1 `vt`-into-emit threading.** NOT the stack-allocation rep for
  non-recursive ADTs (R3). NOT a runtime type-dispatch consumer of type_tag (polymorphism arc).
  NOT moving CoreType/CallConv to immediates (deferred, §6 destination note). NOT the
  `hypha_adt_*`-style helper indirection (A4 inlines the recursive-cell tag-read; the A3 helper is
  off the table).
- **The 13 hand-read CoreType/CallConv sites stay FROZEN under A4** — they are non-recursive, so
  their `getField v 0` tag-read is unchanged (ctor_id stays at payload slot 0 for those types). This
  is A4's defining property: it keeps the §4 re-walk scoped to R1's machinery and does NOT pull the
  13 frozen sites into the lockstep set. (This is what A1/A3 would have done and A4 avoids — see the
  retained-history fold in §2.)

## 8. Firm vs extrapolated

- **Firm (traced against tier19-frozen):** today's single-rc-word layout (the brief correction,
  verified); the uniform `getField = p+slot*8` model and its four users; Fungal's exact
  12B-header + 4B-ctor_id + 32B-Cons target, recursive-cells-only (verified against `expr.rs` via
  the relay); that `loadI32`/`storeI32` builtins exist (u32 packing feasible); the recursive/
  non-recursive partition R1 built (`dataDeclIsRecursive`/`typeHasImmediateVariant`) that A4 forks
  on; the §2.1 finding that `vt` is alive in `main` to `emitProgram` but not threaded into emit,
  and that DataEntry is the data-SYMBOL table (the relay's suggested carrier is the wrong table).
- **Ratified (auditor relay 2): A4.** Recursive cells byte-exact (32B, ctor_id u32 at p−4),
  CoreType/CallConv keep ctor_id at slot 0 (the 13 sites frozen). The §4 re-walk is scoped to R1's
  machinery only. A1/A2/A3 are superseded (history folded in §2).
- **The one open implementer choice (§2.1):** the recursive-bit threading path — **P-emit-vt**
  (thread `vt`/a recursive-name-set + type→tag map into emit; recommended, smallest surface) vs
  P-synth-flag (DefnEntry/Term widening; larger, no advantage). I'll build P-emit-vt; flagging for
  the audit to confirm the path before I thread it.
- **Owed at freeze (built, measured):** the mixed-value instruments green at the relocated p−16
  rc-offset; the R1 backstops reproduced (leak backstops + UAF backstop) at the new offsets/fault
  address; recursive Cons at 32B; transmute intact at the shifted field offsets; type_tag/size
  present+correctly-valued on recursive cells; the R1 sweep re-walked complete under the new
  recursive-cell tag-read shape (R1's machinery only — the 13 sites confirmed still frozen).

Route back for substrate audit before any emit change. With A4 ratified, the decisions to get
right are now: the **§2.1 threading-path confirmation** (P-emit-vt — thread `vt` into emit for the
recursive-bit + type→tag lookup), the **§4 R1-sweep re-walk** scoped to R1's recursive-cell
machinery under the new tag-read shape (the §3c′-analogue, where the leak/UAF interaction reopens if
the recognizers don't move in lockstep — the 13 non-recursive sites stay frozen by A4's design), and
confirming the **§6 destination deferral** (CoreType/CallConv stay headered, move-to-immediates is a
future step) reads as deliberate. The auditor re-fires the R1 sweep re-walk + the mixed-value
backstops at the new offsets before clearing to build.
