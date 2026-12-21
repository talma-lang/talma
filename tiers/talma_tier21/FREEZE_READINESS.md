# R2′ (tier21) freeze-readiness — A4-done-right: byte-exact Fungal 32B, self-hosting, full suite green

**Tier:** R2′ (value-representation arc, A4-done-right — supersedes the A5 layout frozen as
`tier20-frozen`). **Goal:** Fungal-exact ObjectHeader with ctor_id in the header (32B Cons), the
8B/cell memory recovery A5 gave up. **Status:** built, self-hosts to a fixed point, full check-step
suite (gates 1–22b) green **end-to-end, seen complete, deterministic ×2**, peak measured.

## What R2′ does

Moves ctor_id from payload slot 0 (A5, 40B) into the header byte-12 (Fungal-exact, 32B):
`[rc:u32@0 | type_tag:u32@4 | size:u32@8 | ctor_id:u32@12][field0:i64@16 | ...]`, payload p=base+16.
The header (rc/type_tag/size) was already byte-exact from A5; A4 fills the reserved byte-12 with
ctor_id and drops the slot-0 tag, recovering 8B/cell.

## How it bootstrapped — the two-constant skew migration (the hard part)

A self-hosting compiler can't shift a synthesizer-controlled slot in one generation (a binary's
cells are its parent's layout; its reads are current-source — they desync in the transitional
binary). Resolved by a two-constant migration, `emitLayout` + `readLayout`, with **read lagging emit
by one generation**:
- **Stage 1** (emit=A5, read=A5): parameterize, no-op, self-hosts (cleared checkpoint).
- **Stage 2** (emit=A4, read=A5, the SKEW): writes A4 cells for children, reads its own A5 cells.
  Self-consistent; builds stage 3.
- **Stage 3** (emit=A4, read=A4): cells from stage 2 are A4, reads A4. Self-consistent A4. **s4==s5
  fixed point.** This is the final tree state.

The two field-base helpers (`readFieldBase`/`emitFieldBase`) are the load-bearing distinction:
hand-written reads of this binary's own cells use readLayout; code generated FOR THE CHILD
(synthesized accessors, drop walker, emitTuple, transmute stores) uses emitLayout. The emit/read
skew makes them differ for exactly one generation.

## The fix set (the producer-traced tag-read class, found by emit-dumps not reasoning)

Six "bugs" reduced to one root + supporting fixes, each surfaced by firing/dumping:
1. **`isTagGetField` learns the A4 shape** (the §3c′ re-walk): matches BOTH `(getField t 0)` [A5]
   and `(loadI32 (isub t 4))` [A4] **unconditionally, each exact**. Required-not-just-safe: the skew
   generation reads one shape and writes the other in the same pass, so both must be recognized.
   Exact-match is the no-UAF bar (a wider match → a retaining use classified borrow → double-free);
   sound because only elabMatch produces tSwitch scrutinees (rewrite passes copy them), so a
   field-read can't appear in scrutinee position. This re-enabled all three recognizers
   (immediateTagExpr / scrIsTagReadOnly / paramEscapesFix-TSwitch) → fixed 19a/20a/21a/21c/19d/20c.
2. **`accessorSlotOf` → emitFieldBase** (the M2-elision slot recovery): was A5 base-1, so the M2
   `consT→raw-getField` elision read the tail at +16 (A5 slot 2) instead of +8 (A4 slot 1) → UAF /
   drop-on-0 crash. The slot recovery must match where the accessor reads (emitFieldBase).
3. **`emitTagReadTerm` / `synthCtorIdReadP`** — match-lowering tag scrutinee + drop-walker tag-read,
   inlined `(loadI32 (isub p 4))` (the walker is injected into target programs → no `tagOf` ref).
4. **`loadI32` → `(tLong)` in tcBuiltin** — loadI32's emit always sextends to i64; typing it i32
   poisoned the tag-comparison universe with i8/i32 truncation cascades.
5. **drop-walker `minAlloc` → emit-side** — was `16+(1+minArity)*8` (A5); A4 payload is fields-only
   → `16+(emitFieldBase+minArity)*8`. The A5 formula over-freed 8B on a Box → heap corruption.
6. **7 producer-traced tag-reads → `tagOf`** — `(getField (primKind|fnSigConv|fnTypeConv …) 0)`:
   getField-0 on a call result whose headered-ness comes from the call's RETURN type, invisible to
   the declared-type sweep.

**The durable lesson (bit ~5 times this arc): operand headered-ness from a PRODUCER (call return /
let-bound / the cell a walker frees), not a declaration — the declared-type sweep is structurally
blind; the producer-trace is the only complete classifier.** Owed: a producer-traced column in
`GETFIELD0_CLASSIFICATION.md`.

## Freeze bar — all met, seen complete

- ✅ **Full suite 1–22b green end-to-end** (deterministic, clif 681011 ×2). Not "green through N" —
  run to completion (the process rule this episode established).
- ✅ **32B byte-exact Fungal** (22a: cons allocs 32B; 22b: rc:u32@0, type_tag:u32@4=100, size:u32@8=16,
  ctor_id:u32@12, fields@16+).
- ✅ **§3c′ recognizers + R1 backstops fire under A4**: 21a/21c leak arms flat (LIVE=0); 21d (revert
  LSB skip → immediate-deref crash), 21e/21f (revert each recognizer → churn leaks), 19d/20c
  (F2/GATE-B → UAF 134). All backstops live, both directions.
- ✅ **Transmute fires** (20a, in-place stores), **reconstruct elision fires** (19a), GATE-B holds
  (20b/20c).
- ✅ **Peak measured (the payoff): A4 = 1600 B vs A5 = 2000 B** on list_consume (50 cells × 32B vs
  40B — the 8B/cell recovery, exactly the predicted ratio; machine-quiet-checked). The cell is back
  to Talma's pre-arc 32B and matches Fungal byte-for-byte.
- ✅ **Self-host strong fixed point** (s4==s5).

## User-contract finding (the 15a disposition, recorded as agreed)

Raw user-level `(getField v N)` on an ADT is **layout-dependent**: under A4 `getField b 0` reads
field 0; under A5 it read the tag. The `be_elided` fixture encoded A5 semantics (`getField b 0` =
tag = 0); under A4 it correctly reads field x = 7. The fixture/gate expected-value was updated 0→7;
its structural point (inc-count = 0, borrow elision holds) is unchanged and passes. **This is the
only fixture-fix; the six recognizer gates were real bugs.** The finding: raw `getField N` on an ADT
reaches under the accessor/match abstraction (the supported, layout-correct interfaces — accessors
shift with the layout, match lowers through the layout-aware tag-read), so any user program doing it
shifts with the layout. Surface-shift-arc note: the eventual surface should not expose raw indexed
field access on ADTs.

## Process correction banked (load-bearing for this lane)

**No gate-status claim without a full end-to-end suite run.** The suite halts on first failure;
"green through N, rest are fixtures" is unknowable past the first red gate — 15a halted it and six
real regressions hid behind it. The probe-with-warn-continue (run to completion, characterize all)
is the standing tool, used to find the full failure set at each step. I violated this once this
episode (claimed completion on an unseen suite); the correction is this rule, no exceptions.

## For the freeze re-fire

The auditor clears the freeze only against a suite run seen complete — this doc reports one, but the
re-fire is yours to run. Targets: the full suite end-to-end (1–22b); the three R1 backstops both
directions (21d/21e/21f) + 19d/20c; the 32B measurement (22a/b + the A4-vs-A5 1600-vs-2000 peak);
and confirm the 15a getField-on-ADT disposition. Tree: `src/compiler.talma` = final A4 (emit=A4,
read=A4); `frozen.clif` = the A4 fixed point (681011 → wait, check-step clif is 681011; frozen.clif
is the bootstrap seed). Stage-1/skew reconstructable by flipping the two constants.
