# R2 freeze-readiness — packed ObjectHeader (rc/type_tag/size u32), ctor_id at slot 0 (A5)

**Tier:** R2 (value-representation arc tier 2), workspace `talma_tier20`.
**Baseline:** `tier19-frozen` (dade1de); R1 fixed point reconstructed to `talma_tier19/frozen.clif`.
**Layout:** A5 (audit-ratified relay 3, after A4 was built-and-superseded mid-build).
**Status:** built, self-hosts to a strong fixed point, full check-step green (gates 1–22b).
Routing back for the independent re-fire before tagging.

## What R2 does (A5)

Conforms Talma's heap-cell header to Fungal's `ObjectHeader`, uniformly across every headered cell
(ADT + closure):

```
 byte:  0       4            8         12          16        24
        [rc:u32][type_tag:u32][size:u32][reserved ][ctor_id:i64@slot0][field0:i64][field1]...
        |<-------- ObjectHeader (12B, byte-exact Fungal) ------>|<-- payload, p = base+16 -->
```

- **Header (rc/type_tag/size) is byte-exact Fungal** — the fields the recipe transfer and the
  polymorphism arc's existential-reuse fallback consume. rc is a u32 at p−16 (was i64 at p−8).
- **ctor_id stays at payload slot 0** (`getField v 0`), so all tag-reads — synthesized accessors AND
  the ~45 hand-written `(getField x 0)` reads on Term/Type — are unchanged. This is A5's defining
  property and the reason it beat A4 (see the finding below).
- **type_tag** = user types 100+ by first-occurrence order (`vtTypeTag`), threaded into emit via
  P-emit-vt (`ecVt`). **size** = payload bytes. Both present + correctly-valued, neither exercised
  (no runtime type dispatch; the §4.2 conformance-carried pattern — see §honest scoping).
- **Cons = 40B** (16 header + 8 tag@slot0 + 16 fields). Fungal's is 32B (ctor_id u32 in header); the
  +8B and the ctor_id byte-position are A5's single, consumer-free divergence.

Parts built: P-emit-vt threading (vt → emitProgram/emitDefns/emitFunction/emitCtx); packed header
emit (`emitTuple`/`emitHeaderStores`, uniform); rc-offset move (prelude p−16/u32 + `tokAt` inline);
closure widening (Resolution 1 — closures are ObjectHeader cells with a CLOSURE type_tag, payload
base+16, per Fungal `closure.rs`); `vtTypeTag` type→tag map. The R1 machinery (immediateTagExpr,
recognizers, the ~45 hand-reads, transmute) is UNTOUCHED under A5 — ctor_id didn't move.

## Mid-build findings (surfaced, routed, recorded — not smoothed)

**Finding 1 — closure coupling (`CLOSURE_COUPLING_FINDING.md`).** The rc-offset move is shared with
closures (FnType flows through the same `talmaIncRc`/`talmaDecRc`); the PROPOSAL's "ADT ObjectHeader"
scope undersold it. Fungal settles it: closures use the same RcPtr/ObjectHeader with a CLOSURE
type_tag (`closure.rs`). Resolution 1 (uniform header) ratified — Fungal-faithful, no primitive split.

**Finding 2 — the A4 tag-read scope miss (`TAG_READ_SCOPE_FINDING.md`). A shared audit+implementer
miss, the decisive one.** A4 was ratified on "the recursive-cell tag-read is confined to R1's
match-lowering machinery." Building it and firing the fixed point showed otherwise: ~45 hand-written
`(getField x 0)` tag-reads on the two self-recursive types (Term, Type) — in `tEq`, `tyIsDropTracked`,
every RC/rewrite walker — break when ctor_id moves to the header. R2.A survived (its cells were
R1-layout, built by the R1 parent); R2.B corrupted (A4-layout cells, getField-0 readers). The §4
scope counted only the synthesized-accessor + match-lowering view, missing the hand-written
Term/Type dispatch — same miss-class as R1's `paramEscapesFix` finding, one tier later and larger.
The fix was the layout reconsideration to A5 (= A2 re-derived), which the now-visible edit cost
(~45 type-checker-core edits vs +8B/cell) made the clear call. Recorded as a shared miss per the
strict-audit discipline.

## Freeze bar — status (all green, `check-step.sh` gates 1–22b)

- ✅ **Self-host strong fixed point** (gate 8, clif_B == clif_C, 644476 bytes) — the gate that was
  RED under A4; closes under A5.
- ✅ **Mixed immediate/pointer RC instruments at the new p−16 offsets** (21a/21c): list_consume and
  churn_consume flat (Cons pointers + Nil immediate through the relocated rc:u32@p−16).
- ✅ **R1 leak/UAF backstops reproduced at the new offsets** — 21d (UAF: revert §4 LSB skip →
  churn crashes at **0xfffffffffffffff1** = immediate 1 − 16, the A5 fault address, asserted
  exactly), 21e/21f (leak: revert each §3c′ recognizer → churn leaks). All three live.
- ✅ **A5 header verified** (22a: Cons = 40B; 22b: rc:u32@0=1, type_tag:u32@4=100 [Lst, first user
  type], size:u32@8=24, ctor_id i64@slot0/base+16). type_tag + size present + correctly-valued.
- ✅ **T18 transmute intact** (20a–c: fires, in-place stores at the unchanged field offsets, GATE-B
  backstop live) — A5 didn't move fields, so transmute is untouched.
- ✅ **All standing gates** (9–20c: T15 sharing/MT-2, T16 dead-path/borrow/param-drop, T17 elision+F2
  backstop). MT-2 fixtures updated for the p−16/u32 rc (the only fixture edit R2 needed — they read
  the rc slot directly, which moved; `talma_tier20/test/mt2/`).
- ✅ **Closure gates** (9b external closure, 12 closure sharing) green at the widened closure header.

## Honest scoping — type_tag/size conformance-carried, not tested

Per R1's meta-finding, sharpened: Talma has no runtime type dispatch (drop walkers resolve
statically), so **nothing reads type_tag or size at runtime**. The freeze bar asserts they are
present + correctly-valued (22b, by inspecting the emitted header stores) but cannot exercise them.
They are carried for conformance (recipe 1:1 on the header; size is the polymorphism arc's
existential-reuse-fallback enabler). The byte-12 reserved slot is left unused (no duplicate ctor_id —
the vacuous-field instinct declined; a future reader that wants byte-12 populates it then). The
CoreType/CallConv/Term/Type ctor-id-byte-position divergence from Fungal is the conscious,
consumer-free deferral (the §6 destination note); CoreType/CallConv also remain headered (their
Fungal destination is immediates — R1's deferral, carried).

## For the re-fire

- **The decisive divergence-from-PROPOSAL:** A5 ≠ the ratified A4. It was reconsidered mid-build on
  the Finding-2 cost data and re-ratified (relay 3). The as-built is A5; the PROPOSAL §2 carries A4
  as superseded history.
- **Re-fire targets (auditor said it would enumerate the readers this time):** confirm the ~45
  Term/Type hand-read `(getField x 0)` sites are genuinely unchanged under A5 (they should be —
  ctor_id stayed at slot 0); re-fire the mixed-value instruments + the three R1 backstops at the
  p−16 offsets; confirm 22a/22b (40B, header values) independently; confirm the closure gates at the
  widened closure header; confirm type_tag/size are present-not-exercised as claimed.
- Not changed: the R1 immediate machinery (ctor_id didn't move), the static-gate/runtime-skip split,
  the §3c′ recognizers.
- Deferred (unchanged): R3 (stack rep for non-recursive ADTs); CoreType/CallConv → immediates;
  byte-exact ctor_id position (A4's goal, declined for the ~45-edit risk); the polymorphism re-probe.
