# R2′ (tier21) — A4-done-right CONVERGES: 32B byte-exact Fungal, self-hosting

## The milestone: the skew migration completed, A4 self-hosts at 32B

The full three-stage two-constant migration is done and converges:

- **Ps1 (A5/A5) → S2 (skew: emit A4 / read A5) → S3 (A4/A4) → S4 → S5**, and **s4 == s5** (fixed
  point, 673720 bytes). A4-done-right self-hosts.
- **Cons = 32B, byte-exact Fungal** (measured: `list_consume` MAXSZ=32). The `cons` emit: rc:u32@0,
  type_tag:u32@4 (=100, first user type), size:u32@8 (=16, fields only), ctor_id:u32@12, fields
  h@16/t@24, payload base+16. The 8B/cell recovery from A5's 40B — the arc's memory goal, achieved.
- Current tree (`src/compiler.talma`) = the final A4 state (emit=A4, read=A4); it is its own fixed
  point (frozen.clif = 673720). Stage-1 (A5/A5) and the skew stages remain reconstructable by
  flipping the two layout constants.

## The fix set that got here (all the producer-traced tag-read class, per the auditor's fires)

1. **`emitTagReadTerm` + `synthCtorIdReadP`** — match-lowering tag scrutinee + drop-walker tag-read,
   gated emit-side, inlined `(loadI32 (isub p 4))` (the drop walker is injected into target programs
   → must not reference compiler-internal `tagOf`; the bridge-door lesson).
2. **`loadI32` → `(tLong)` in `tcBuiltin`** (the auditor's diagnosis) — loadI32's emit always
   sextends to i64, so typing it i32 poisoned the tag-comparison universe with i32→i8 truncation
   cascades. Necessary, but not sufficient alone.
3. **Seven producer-traced tag-reads routed through `tagOf`** (the auditor's complete set):
   `(getField (primKind ty) 0)` ×2, `(getField (fnSigConv sig|csig) 0)` ×3, `(getField (fnTypeConv
   a|b) 0)` ×2. All are `getField-0` on a **function-call result** whose headered-ness comes from the
   call's return type (CoreType/CallConv), invisible to the declared-type sweep — the class that also
   caught emitTuple :7309. **Producer-traced sweep run exhaustively: these 7 are the complete live
   set** (all other `getField-(<call>)-0` are headerless `listGet`/`loadI64` or comments).
4. **Drop-walker `minAlloc` → emit-side** — was `16 + (1+minArity)*8` (A5, counts a tag slot);
   under A4 the payload is fields-only, so `16 + (emitFieldBase + minArity)*8`. On a Box(1 field)
   the A5 formula over-freed 8B → "corrupted top size" heap corruption (fired gate 13a).

The durable lesson, now bitten ~4 times: **operand headered-ness from a PRODUCER (call return /
let-bound / the cell a synthesized walker frees), not a declaration — the declared-type sweep is
structurally blind to it; the producer-trace is the only complete classifier.** Worth a permanent
producer-traced column in GETFIELD0_CLASSIFICATION.md (owed).

## Gate suite status: green through 14c; 15a+ failures are A5-LAYOUT-ENCODING FIXTURES, not bugs

`check-step.sh` against the A4 frozen seed:
- **Gates 1–14c GREEN**: fixed point (8), external-program (9/9b), sharing (10), MT-2 (11, on the
  A4-updated p−16 fixtures), closure sharing (12), dead-path placement (13a–c, after the minAlloc
  fix), retain/ctor-retain/aliased-param (14a–c).
- **Gate 15a "fails" — but it's correct A4 behavior.** `be_elided` does `(getField b 0)` on a
  `Box (Mk (x i64))`; the gate expects exit 0 because **under A5 `getField b 0` read the tag (=0)**.
  Under A4 the tag moved to the header, so `getField b 0` reads field x (=7) — exit 7. **The
  structural point of 15a (inc-count = 0, borrow elision holds) STILL PASSES under A4** (verified:
  g() has 0 talmaIncRc). The fixture's expected-0 encodes the A5 slot-0-is-tag layout; exit 7 is
  A4-correct. This is a fixture-layout-assumption, the same class as the MT-2 fixtures I already
  updated — NOT a compiler bug.

**Finding worth flagging:** raw user-level `(getField v N)` on an ADT is **layout-dependent** —
under A4 `getField v 0` is field 0; under A5 it was the tag. Only 3 tier16 fixtures use raw getField
on an ADT (be_elided + 2); the rest use synthesized accessors (mkX) which are layout-correct. The 3
need A4 expected-value updates (mechanical, like MT-2). This also means: any *user program* using raw
getField-on-ADT shifts under A4 — but that's the user reaching under the accessor abstraction, and
the accessors (the supported interface) are correct.

## Remaining to freeze (well-characterized, bounded)

1. **Update the 3 raw-getField fixtures** (be_elided + 2) to A4 expected values, OR point those gates
   at A4 copies (the MT-2 precedent). Mechanical.
2. **Run the §3c′ recognizer re-walk + R1 backstops under A4** (gates beyond 15a — the immediate
   21a–f and the leak/UAF backstops) — the tag-read shape changed, so re-confirm the recognizers
   match and the backstops fire at the A4 fault offsets.
3. **Peak-memory measurement** on the canonical churn fixture (target ~3,200 B / C-parity, the
   recovered goal) — on a quiet machine.
4. The producer-traced column in GETFIELD0_CLASSIFICATION.md.

## Status

**A4-done-right is self-hosting at 32B byte-exact Fungal — the hard migration is complete.** The
skew bootstrap worked, the goal is measured, and the gate failures past 14c are A5-layout-encoding
fixtures (correct-A4-behavior), not compiler defects. Routing this convergence back: the milestone
is real, and the remaining work (3 fixture updates + the §3c′/peak freeze-bar) is bounded and
mechanical. Recommend the auditor confirm the be_elided=exit-7-is-correct reading before I update the
fixtures, since it's a user-visible getField-on-ADT semantics call (the accessors abstract it, but
the fixtures reached under it).
