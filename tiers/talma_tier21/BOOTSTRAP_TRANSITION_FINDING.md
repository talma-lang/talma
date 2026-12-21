# R2′ (tier21) mid-build finding — A4-done-right is NOT one-step-bootstrappable; the synthesized accessors lag a generation

**Surfaced building step 3, 2026-06-09.** Step 1 (tagOf no-op) cleared cleanly (fixed point
held, diff vs A5 = only the tagOf defn + 36 call sites). Step 3 (move ctor_id to header byte-12,
shift fields) **fails to bootstrap**: the step-3 binary A (built by the A5 parent P) HANGS (exit
137, SIGKILL) even on `(defn main () i32 42)`. Root-caused below — it's a bootstrap-architecture
obstacle, not a code bug, and it's the auditor's call how to proceed.

## Root cause — CORRECTED by empirical trace (my first diagnosis had the lag backwards)

I re-inspected binary A's actual emit (clifA = P compiling step3-attempt) rather than trusting the
reasoning, and the lagging population is the **opposite** of what I first wrote. The corrected,
verified diagnosis:

**A binary's own data cells are laid out by its PARENT's emitTuple, not its own.** When P compiles
step3-attempt, P runs P's OWN compiled code to do the emitting — so the synthesized ctor `%tLet` in
clifA is laid out by **P's emitTuple (A5)**: confirmed in the dump — `tLet` allocates 56B, stores
the tag at `base+16` (payload slot 0, A5), fields at +24/+32. The synthesized **accessors** are
also P's (A5) and **match the cells** (both slot-0-tag). What does NOT match is the hand-written
**`tagOf`**, which is tier21 SOURCE compiled verbatim → A4 (`loadI32 (isub p 4)` = reads `base+12`
= the *size* field = garbage). Confirmed: clifA's `tagOf` reads p−4 while `tLet` writes tag@slot0.

So: **A's cells are A5 (parent-emitted), A's accessors are A5 (match), A's hand-tagOf is A4
(mismatch) → tag-read returns garbage → parser mis-dispatches → SIGKILL.** The lag is *cells+
accessors lagging toward the parent (A5)* vs *hand-written source reads being current (A4)* — the
reverse of "accessors lag." (My first writeup said the accessors lag the cells; the trace shows
accessors and cells AGREE — both from the parent — and the hand-source reads are what's ahead.)

**The general invariant this establishes:** a binary B_n's cells are written by B_{n-1}'s emitTuple,
and read by B_n's own tagOf/accessors. **Self-consistency requires B_n's READ-layout == B_{n-1}'s
EMIT-layout** — i.e. *the read layout must lag the emit layout by exactly one generation.* A5 was
stable because read==emit==A5 every generation (constant, no skew). Migrating requires a generation
where read and emit DIFFER (emit the new layout, but still read the old one your parent wrote).

## Why A5 bootstrapped one-step and A4-done-right cannot

The discriminator: **does any layout change straddle the generation boundary — i.e. is an offset
both synthesizer-controlled AND read by code that moves with the source?**

- **A5 (worked):** kept the tag at payload slot 0; the header widened but NO field offset that
  hand-code reads changed (hand tag-reads stayed `getField 0`). The synthesized accessors' slots
  were unchanged (tag@0, fields@1+). So P's A5-synthesizer and tier20's hand-code agreed on every
  offset — one-step clean.
- **A4-done-right (breaks):** moves the tag off slot 0 → every field shifts down one slot. The
  field offsets are **synthesizer-controlled** (accessors) AND the cell layout is set by emitTuple
  (source). The transitional binary gets accessors from the parent generation (A5 slots) but cells
  from its own generation (A4 slots) → mismatch. This is the first arc change where the moved
  offset is read by synthesized code that lags a generation.

## The migration — and why the auditor's single-constant is INSUFFICIENT (corrected)

The auditor ratified a single shared layout-constant driving both emitTuple and the reads, with a
stage-2 flip. **Working it against the corrected invariant (read must lag emit by one generation),
a single constant cannot express the skew generation** where read≠emit. The migration needs the
read-layout and emit-layout as **two independent constants, flipped one generation apart:**

```
 gen:        P0(A5)    S1         S2(skew)    S3         S4...
 EMIT_LAYOUT: A5       A5         A4          A4         A4
 READ_LAYOUT: A5       A5         A5          A4         A4
 cells made:  P0→S1    S1→S2      S2→S3       S3→S4
              =A5      =A5        =A4         =A4
 S_n reads:   A5✓      A5✓        A5✓ (its    A4✓ (its   A4✓ stable
                                  cells, made cells, made
                                  by S1, A5)  by S2, A4)
```

- **Stage 1 — parameterize, no-op (READ=A5, EMIT=A5).** Both emitTuple's payload arithmetic and
  every read (tagOf + the synthesized accessors' slot base + the hand field-shifts) derive from the
  two constants, set to A5. Behaviourally identical to current step-1 — **must self-host
  byte-equivalent (fixed point), proving the parameterization is a pure no-op.** The clean
  checkpoint the auditor can clear independently.
- **Stage 2 — the SKEW generation (EMIT=A4, READ=A5).** Flip EMIT_LAYOUT only. S2 *emits* A4 cells,
  but still *reads* A5 — which is correct, because **S2's own cells were made by S1 (A5).** S2 must
  self-host: S1 compiles S2-source; S2 binary writes A4 (for its children) while reading its own A5
  cells. This is the generation that does the actual layout work and the one whose correctness is
  subtlest (emit and read deliberately disagree).
- **Stage 3 — finish the read flip (EMIT=A4, READ=A4).** Flip READ_LAYOUT. S3's cells were made by
  S2 (A4), so S3 reading A4 is correct. S3 is self-consistent A4 and a stable fixed point (S3 emits
  A4, S4 reads A4, …). 32B Cons achieved here.
- **Stage 4 — cleanup.** Retire the A5 branch of both constants (the layout is now unconditionally
  A4); the constants collapse to A4-only. Vacuous if stages were clean parameterization.

**Two constants (EMIT_LAYOUT, READ_LAYOUT), not one** — the read must lag the emit by exactly one
generation, so they hold different values during the skew generation (S2). The §3c′ recognizer
re-walk and the producer-complete field-shift table both land at the READ flip (stage 3, where the
read layout actually changes). The classification table is unchanged — it's the stage-3 read-shift set.

**EMPIRICALLY VALIDATED against the A5 freeze chain** (the model rests on this, so I verified it
rather than reasoned it): A5 itself was a two-generation migration. Dumping the R1→A5 chain:
- gen1 (R1 compiles A5-source → clifA5): `talmaIncRc` reads **p−8**, `ccTail` allocs **16B** — the
  R1 (parent) layout, LAGGED. A5-source says p−16/24B, but gen1 emits R1-layout because the prelude
  is injected from the *compiler's* baked string (R1's, per "self-application closes the bridge
  door") and ctors are laid out by R1's emitTuple.
- gen2 (A5-binary compiles A5-source → clifB5): `talmaIncRc` reads **p−16**, `ccTail` allocs **24B**
  — A5 layout now in effect.

So **the prelude and cells lag together (both the parent's), and they were mutually consistent at
gen1** (lagged-prelude p−8 matched lagged-cells rc@p−8). A5 never broke because its reads are
payload-relative / header-invariant — the lagged prelude and lagged cells agreed at every gen. **A4
breaks precisely because `tagOf`/field-accessors are hand-written-CURRENT (A4) while cells lag to
the parent (A5) — they disagree in the skew binary.** The fix (READ_LAYOUT lagging EMIT_LAYOUT) makes
the hand-written reads ALSO lag during the skew generation, restoring the "everything lags together"
property that made A5 safe. The two-constant model is the minimal expression of that.

**Cost re-assessment (the decision, now with the true mechanism):** A4-done-right is a **3-stage
migration** (parameterize → skew-emit → flip-read), each self-hosting, ~2 extra transitional
freezes beyond a normal tier. Worth it for 40B→32B C-parity per the ratification. The two-constant
+ skew-generation structure is the load-bearing correction to the single-constant plan; flagged
because it changes stage 2 from "flip the constant" to "flip EMIT only, hold READ — the generation
where they deliberately differ."

## State of the tree

**The working `src/compiler.talma` is REVERTED to the sound step-1 state** (tagOf no-op routing,
A5 layout) — it self-hosts (fixed point holds) and is a safe resting point pending the decision.
(It's +28 inert bytes vs the original step-1 clif: one unused `synthTagOf` data constant left from
the step-3 attempt; harmless, removable.) The **full step-3 attempt is preserved at
`src/compiler.step3-attempt.talma`** — emitHeaderStores ctor_id@12, the field-shifts, tagOf→p−4,
synth-accessor-slot-base 0, the 7 hand-field-shifts, drop-walker tagOf scrutinee, transmute i*8.
Those edits are individually correct for a *fully-A4* binary; they just can't bootstrap from an A5
parent in one step (the synthesized-field-accessor lag). So whichever way the decision goes, the
step-3 transform is on record and re-applicable.

## The honest framing

This is the third layout-arc finding where the bootstrap/generation boundary bit (R1's bridge-door,
A4-v1's hand-read scope, now A4-done-right's field-slot-shift lag) — and it's the deepest: it's not
about enumerating sites, it's that **a self-hosting compiler can't shift a synthesizer-controlled
field-slot number in one generation**, because the synthesized field accessors lag the emitTuple
change by exactly one generation and the transitional binary mixes the two. A5 escaped this only
because header-widening is payload-pointer-relative (invisible to accessors); A4-done-right's
field-slot shift is not. The classification work (both columns, producer-complete) was correct and
necessary for the HAND-written reads — but the field-slot shift's blocker is the SYNTHESIZED
accessors, a population the classification correctly left to "step 3's synthesizer change," which
turns out to be the one-generation-lagging part. The honest correction to my own first instinct:
making tagOf synthesized (R-synth-tagOf) does NOT fix it — the field accessors still lag. The fix is
a deliberate two-stage (read-both → flip-write → drop-old) migration, which is a real cost
re-assessment vs the one-step staged plan. Routing back for the build-vs-keep-A5 call.
