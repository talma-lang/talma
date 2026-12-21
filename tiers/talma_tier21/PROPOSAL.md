# R2′ proposal (tier21) — A4-done-right: 32B byte-exact ObjectHeader, ctor_id in header, via staged `tagOf`

**Workspace:** `talma_tier21` (new tier; numbering cosmetic per DESIGN §13). **Supersedes the A5
layout** frozen as `tier20-frozen` (5809f50). Re-opens R2 to land the layout the value-representation
arc actually wanted: ctor_id packed as u32 in the header (Fungal byte-exact, 32B Cons, peak back to
C-parity). A new tier, not a re-tag — `tier20-frozen` is immutable per the snapshot policy; tier21
replaces the A5 layout going forward.

**Class:** §4.2 runtime-semantics (fixed-point necessary but not sufficient; memory-behaviour smoke
test required; 2× budget). **PROPOSAL-first** — staged for substrate audit BEFORE any emit change.
This edits the frozen R1/R2 tag-read surface and re-attempts the layout that failed once (A4), so the
auditor re-fires the full getField-0 enumeration (type-classified tag-vs-raw) and the step-1 no-op
fixed point before clearing anything.

**Baseline:** `tier20-frozen` (A5); seed reconstructed to `talma_tier20/frozen.clif` (644476 b), the
tier21 bootstrap parent.

## 0. Why re-open (the memory regression A5 froze)

R1 held the canonical churn fixture's peak at **C-parity (3,200 B)** — immediates killed the Nil cell.
A5 gave it back: **4,000 B** (the 40B cell). A5 pays Fungal's full 16B header AND keeps a separate 8B
tag at payload slot 0, with the header's ctor_id slot left *reserved* — heavier than both Fungal's
design (32B, tag-in-header) and Talma's own pre-arc 32B, to carry `type_tag` (a field nothing reads
yet). That trades the arc's memory goal for vacuous conformance. A4-done-right (ctor_id u32 in the
header) is the only layout that gets BOTH the memory goal (32B, C-parity peak) and recipe-1:1
conformance. The header work (rc/type_tag/size u32 at p−16) from A5 is correct and stays; what changes
is ctor_id moves from payload-slot-0 into the reserved header slot, and fields shift down one slot.

## 1. Why A4 failed the first time, and what "done right" means

A4 v1 moved the tag off payload-slot-0 and **textually** broke ~45 hand-written `(getField x 0)`
tag-reads (tEq, tyIsDropTracked, the RC walkers) — silent mis-dispatch, found only at the self-host
fixed point (R2.B corrupted). Two lessons drive the staged plan:

- **Don't rewrite ~45 scattered sites blind.** Introduce ONE `tagOf` accessor; route tag-reads
  through it; the move then changes one definition, not 45 sites.
- **Not every `(getField x 0)` is a tag-read** (the verified hazard). `bufCap` (:829) reads
  `(getField b 0)` on a raw headerless tuple (`bufNew` :825 = `(tuple cap 0 (malloc cap))`, returns
  i64) — a genuine field-0 (capacity) that must NOT redirect to the header. A textual `getField 0 →
  tagOf` replace would corrupt every raw struct accessor. The rewrite must be **disambiguated**.

## 2. The disambiguator — verified against source (the load-bearing audit item)

The naive rule in the relay ("DataType-typed value → tagOf; i64 → raw") is **incomplete** — I traced
all ~80 `(getField x 0)` sites and the operand type alone doesn't classify them, because the RC
walkers tag-read through the i64 bridge. The actual disambiguator is a **union of two signals**, and
one edge case needs both:

**A site is a TAG-READ (→ `tagOf`) iff EITHER:**
- (S1) the operand is declared a header-carrying type — `Type` / `CallConv` / a `(data…)` type
  (e.g. `tEq (a Type)` :3449, `tyIsDropTracked (ty Type)` :4565, `buildDropCall (ty Type)` :4580,
  `cwConvName (cv CallConv)` :6427), OR
- (S2) the `(getField x 0)` result is compared against a `tag*` constant — `(icmpEq (getField t 0)
  (tagTVar))`, `(tagPrim)`, etc. This catches the **bridge-regime walkers** whose param is declared
  `i64` but morally holds a Term: `paramEscapesFix (t i64)` (:3676), `crwTerm`, `ctBodyShape`,
  `transmuteBody`, `placeDeadDropPT`, the recognizers — the BULK of the ~45.

**Everything else is a RAW field-0 read (→ stays `getField x 0`):** `bufCap`/`bufLen`-family,
`listLen`, `lsSrc`, `pNp`/`ppNext`, `caseTag`/`caseCell`, `bsNp`, `cwNv`, `ecSig`, `nrNp`,
`tEnvFind`/`eenvLookup`/`feenvLookup`/`borrowEnvHas` env-list heads — all on **headerless** tuples.

**Why "headerless" is the ground truth (the clean architectural fact):** the raw-read targets are all
built by `(tuple …)` in functions that **return `i64`**, so `emitTuple`'s `hdr` gate (header iff
DataType-return) gives them **no header** — their field 0 is real data at base+0, and `getField x 0`
(= load base+0) is correct. The tag-reads are on **DataType-returning ctor** values, which DO carry
the header. So tag-vs-raw ≡ headered-vs-headerless, and S1∨S2 is the source-visible proxy for it.

**The one edge case S2 alone misses — `tEq` :3449:** `(icmpNe (getField a 0) (getField b 0))`
compares two tag-reads *to each other*, not to a `tag*` constant. S2 doesn't fire; S1 does (`a`/`b`
are `Type`). So the union is necessary — neither signal alone is complete. **This is exactly the
site-class A4 v1 mis-handled; the PROPOSAL enumerates it explicitly, the audit re-fires the
enumeration.** The full type-classified table of all ~80 sites is the build's first artifact —
**`GETFIELD0_CLASSIFICATION.md`, already staged and ground-truth-classified** (classify by
headered-producer = synthesized ctor; S1∨S2 as cross-check; disagreement set empty), re-fired
before any move.

**Surface finding (traced during classification, expands step 3 — see §3):** `Surface` is a
`(data…)` with SYNTHESIZED (headered) ctors but HAND-WRITTEN accessors. `sTag` (:1316) is a tag-read
(→ tagOf). But `sLine`/`sCol` (:1317/:1318) + the inline `(getField s 1/2)` at :2435 are
hand-written *non-zero-slot field accessors on a headered value* — neither tag-read nor
headerless-raw. They **field-shift** under the move (line slot1→slot0, col slot2→slot1), by hand,
alongside the synthesized-accessor shift. Swept: these three are the entire hand-written-field-shift
set (Token has none; all other headered types use synthesized accessors that step 3 shifts).

## 3. The staged plan (each step self-hosts; the fixed point is the backstop)

**Step 1 — introduce `tagOf` as a provable no-op.** Define `tagOf` such that, under the CURRENT
(A5) layout, `tagOf x ≡ (getField x 0)` — same emit. Route every TAG-READ site (the S1∨S2 set) through
`tagOf`; leave raw reads as `getField`. **Freeze gate: self-host strong fixed point must hold** — this
proves the refactor is behaviour-preserving before any layout change. Converts "45 scattered reads"
into "one accessor definition." (This is A3's `talmaTagOf`, done as a correctness-preserving refactor,
not bundled with the move.)
- **Bridge-door check (the R1 lesson):** `tagOf` is self-applied (the compiler reads its own Terms'
  tags), so it must be a **synthesized/source-expressible defn**, never a new self-called builtin —
  or it fails the two-build check. Under A5 `tagOf x = (getField x 0)` is trivially source-expressible.
- **`tagOf` is type-agnostic at the value level** (operand is i64 under the bridge) — it's a pure
  `(getField x 0)` now, `(loadI32 (isub x 4))` after the move. The S1∨S2 classification decides
  WHICH sites call it; `tagOf` itself doesn't branch.

**Step 2 — the type-classified enumeration IS step 1's content** (folded in): step 1 only routes the
S1∨S2 tag-read sites through `tagOf`; raw reads stay. So the disambiguation lands as part of the no-op
refactor and is verified by step 1's fixed point (a mis-classified raw read routed through `tagOf`
would still be a no-op under A5 — so the fixed point does NOT catch a mis-classification at step 1;
the catch is the **step-3** fixed point, where a raw read wrongly routed to `tagOf` would read the
header and break). **Therefore the enumeration must be audit-verified at step 1, not relied on to
fall out of step 1's fixed point.** This is the sharp risk and where the re-fire matters most.

**Step 3 — move the tag into the header.** ctor_id u32 at the byte-12 slot A5 reserved; payload
pointer stays base+16; `emitHeaderStores` writes ctor_id from `vids[0]` at base+12 (u32) instead of
slot 0; fields shift DOWN one slot (field j: payload slot j, byte base+16+j*8 — the inverse of A5's
"+1" field arithmetic). `tagOf` becomes `(loadI32 (isub p 4))`. The ~45 readers change in ONE place
(tagOf's body). Re-walk: the field-accessor offsets (`synthFieldAccessor`/`expandVariantFields` slot
base 1→0), the drop-walker field chain (`synthVariantDropChain` start slot 1→0; `synthDropSwitch` tag
read → tagOf-shape), the transmute in-place stores (`buildTransmuteStores` off `(i+1)*8`→`i*8`), **and
the complete hand-written N≥1 field-read set on headered values, shifted by hand (slot N→N−1):
`sLine`:1317, `sCol`:1318 (Surface), `parseByteListGo`:1434 (Token line/col), `tEq`:3455/:3456 (Type
np/nl — tEq is in BOTH columns: slot-0→tagOf, slots 1/2→shift), `buildDropCall`:4582 (Type np/nl),
`emitTuple`:7309 (let-bound retTy, Type np/nl for vtTypeTag)** — the producer-complete set from
`GETFIELD0_CLASSIFICATION.md` (synthesized accessors + primKind shift automatically via the
synthFieldAccessor change; headerless aux-tuple reads do NOT shift). **Freeze gate: self-host fixed
point** — proves the move is correct. Cons → 32B.

**Step 4 — the R1 immediate machinery + §3c′ recognizers re-walked under the new tag-read shape.**
`immediateTagExpr`'s pointer branch becomes `tagOf` (= `(loadI32 (isub t 4))`); the recognizers
`isTagGetField`/`isImmediateTagExpr` must match the `tagOf`-shape (or, better, match a `tagOf` CALL if
tagOf is a real call — decide at build whether tagOf inlines or is a defn the recognizers see). The
R1 sweep re-walks: the §3c′ borrow recognizers (`scrIsTagReadOnly`, `paramEscapesFix` TSwitch) must
recognize the new scrutinee tag-read shape, exactly as R1's exact-match discipline requires — else the
leak/double-free interaction reopens (the R1 LIVE=50000 signature). This is the step the A5 build
avoided (ctor_id didn't move); A4-done-right re-incurs it, scoped to R1's machinery (NOT the 13
non-recursive sites — those stay headered with tag-in-header too, but they're CoreType/CallConv whose
tag-reads ALSO route through tagOf at step 1, so they move with everything else uniformly).

**Why staging is "done right":** A4 v1 did steps 2+3 in one leap with no no-op checkpoint. Step 1 as a
verifiable no-op isolates the refactor from the move; step 3's fixed point then tests ONLY the move.

## 4. Uniformity note — A4-done-right is uniform, no recursive fork

A4 v1 forked ctor_id placement on recursive-ness (Term/Type in header, CoreType/CallConv at slot 0) —
that asymmetry is what made the §4 re-walk confusing. **A4-done-right is UNIFORM: ctor_id in the
header for EVERY headered type** (the A5 header is already uniform; we just fill its reserved slot and
drop the slot-0 tag everywhere). So all tag-reads — recursive Term/Type AND non-recursive
CoreType/CallConv, the 13 hand-read sites included — route through `tagOf` and move together. No fork,
one rule. (This is simpler than both A4 v1 and A5, and it's why the staged `tagOf` works: one accessor
serves all headered types.) The R1 immediate representation (nullary recursive ctors → `(id<<1)|1`)
is unchanged — immediates are never headered, never tag-read via tagOf (the LSB test precedes it).

## 5. Freeze bar

- **Peak back to C-parity (~3,200 B)** on the canonical churn fixture (`talma_probe_churn/bench/run.sh`,
  the standard ladder) — the recovered memory goal, measured. (Verify the machine is quiet first per
  the benchmark-hygiene lesson.)
- **Cons = 32B byte-exact Fungal** (16 header + 16 fields; ctor_id u32 in header, no slot-0 tag).
- **Step-1 no-op fixed point** (tagOf-refactor self-hosts, byte-identical emit to A5) AND **step-3
  fixed point** (the move self-hosts) — independently, the two staged backstops.
- **R1 immediate machinery + §3c′ recognizers re-walked** under the tagOf tag-read shape: the R1
  leak/UAF backstops (21d–f) reproduced at the new shape; the recognizers match tagOf, not getField-0.
- **type_tag + size still present + correctly-valued** (unchanged from A5; now ctor_id joins them in
  the header — byte-exact, so the recipe is 1:1 including ctor_id, A5's one divergence closed).
- **All standing + R1 + R2 closure gates green**; closures keep tag-in-header uniformly (their
  CLOSURE type_tag already in the header from A5; ctor_id slot for closures = the existing one).
- **Self-host strong fixed point** overall.

## 6. Scope boundaries

- **One tier = the tagOf refactor (step 1) + the tag-into-header move (step 3) + the R1 re-walk
  (step 4).** NOT R3 (stack rep for non-recursive ADTs). NOT a runtime type_tag consumer (polymorphism
  arc). The header shape (rc/type_tag/size u32) is unchanged from A5 — only ctor_id's slot moves and
  fields shift.
- Conservative: raw field-0 reads (headerless tuples) stay `getField` — enumerated, not textually
  swept.

## 7. Firm vs extrapolated

- **Firm (traced against tier20/A5 source):** the A5 memory regression (40B/4000B vs R1's 3200B); the
  bufCap raw-read hazard (:829, headerless i64-return tuple); that tag-vs-raw ≡ headered-vs-headerless
  ≡ the emitTuple hdr gate; the S1∨S2 union disambiguator and the `tEq` :3449 tag-to-tag edge case
  that needs S1; that the header (rc/type_tag/size) is already uniform from A5 so A4-done-right is a
  uniform tag-into-header move with no recursive fork.
- **The audit's load-bearing re-fire:** the full type-classified enumeration of all ~80 getField-0
  sites (tag-via-S1 / tag-via-S2 / raw), verified before step 1 — because step 1's fixed point does
  NOT catch a mis-classification (a raw read wrongly routed to tagOf is still a no-op under A5; it only
  breaks at step 3). The enumeration is the safety; the fixed point is downstream of it.
- **Owed at freeze (built, measured):** step-1 and step-3 fixed points; 32B Cons; ~3,200 B peak; the
  R1 backstops at the tagOf shape; closure/standing gates.
- **Deferred:** R3; CoreType/CallConv → immediates; polymorphism re-probe.

Route back for substrate audit before any emit change. The decisions to get right: the **S1∨S2
enumeration** (§2 — the complete type-classified getField-0 table, the thing A4 v1 got wrong), the
**step-1-no-op checkpoint** (§3 — the discipline that makes the retry safe), and the **R1 §3c′ re-walk
under the tagOf shape** (§4 — where the leak/double-free interaction reopens).
