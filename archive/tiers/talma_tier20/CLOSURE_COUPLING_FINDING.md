# R2 mid-build finding — the rc-offset move is shared with closures (scope expansion)

**Surfaced by source-tracing the rc-offset sites before building, 2026-06-08.** Routing to the
auditor before building because it expands R2's scope beyond the PROPOSAL's "ADT ObjectHeader"
wording, and the resolution is a Fungal-conformance interpretation call — though the substrate
points cleanly at one answer.

## The coupling the PROPOSAL undercounted

R2 §3 scoped the rc-offset move (p−8 → p−16, u32) as part of conforming the **ADT** header. But
`talmaIncRc`/`talmaDecRc`/`talmaRcGuard`/`talmaDropClosure` are **shared by ADT cells AND
closures** — `tyIsDropTracked` is `DataType ∨ FnType`, so closure (FnType) values flow through the
exact same RC primitives (`incIfBorrow` :5074 emits `talmaIncRc` for any tracked TVar; closures are
dropped by `talmaDropClosure`). I cannot move the rc offset for ADTs without moving it for closures
— the primitives don't know which kind they hold (they take a bare ptr).

Two more shared/inline rc sites the §3 touch-point list missed, both found by the trace:
- **`tokAt` (:1352)** hand-inlines an rc bump `(storeI64 (iadd (loadI64 (isub p 8)) 1) (isub p 8))`
  OUTSIDE the prelude — Token is a non-recursive ADT, so under A4 its rc still moves to p−16 and
  this inline site must move + become u32. (The §3 list only named the prelude + emit + walker.)
- **closure record (`emitClosurePtr` :7541)** today: `[rc:i64@base+0 | fn_ptr@base+8 |
  caps@base+16+]`, payload p=base+8, rc at p−8 — same offset the shared primitives assume.

## Why this isn't the two resolutions I first sketched — Fungal decides it

I first framed it as "widen closures uniformly" vs "split the primitives." The Fungal source settles
it cleanly (verified `runtime/closure.rs`):

- Closures use **`RcPtr::allocate(CLOSURE_TYPE_TAG, payload_size)`** (:261) — the **SAME RcPtr /
  ObjectHeader** as ADTs (:224 "follows the same pattern as ADT allocation"), with a dedicated
  `CLOSURE_TYPE_TAG` (:219) as the type_tag.
- The `ClosureHeader` (func_ptr@0, env_size:i32@8, padding@12, captures@16+) sits **inside the
  RcPtr payload** — it is NOT a competing header; it's the closure's *payload* shape under the same
  rc/type_tag/size ObjectHeader.

So in Fungal a closure **is** an ObjectHeader cell: `[rc:u32|type_tag=CLOSURE|size:u32][payload:
func_ptr, env_size, captures...]`. The refcount mechanism is uniform; the payload differs by kind.

## Recommendation: uniform header (Resolution 1), now the Fungal-faithful path — not a divergence

Widen the closure record the same way as recursive ADT cells:
`[rc:u32@base+0 | type_tag:u32@base+4 (= a CLOSURE type tag, mirroring Fungal's CLOSURE_TYPE_TAG) |
size:u32@base+8 | (pad@12)][func_ptr@base+16 | captures@base+24+]`, payload p = base+16, rc at p−16.

- **One rc convention** (p−16, u32) across ADTs, closures, and the `tokAt` inline — no primitive
  split, preserves the T15 single-gate symmetry (inc and drop gated by the same `tyIsDropTracked`,
  now over one uniform header).
- **Fungal-faithful**, not vestigial: closures get a real CLOSURE type_tag exactly as Fungal does.
  type_tag/size are as "conformance-carried, not exercised" for closures as for ADTs (§6).
- **Cost:** closure record grows 8B (the wider header); `emitClosurePtr`, `emitClosureCaptureStores`
  (:7579, fn_ptr→base+16, caps→base+24+), the closure-slot read `emitTVarValue` (:7031,
  `(slot+1)*8` → `(slot+2)*8` or rebased), and `talmaDropClosure`'s free-base move with the rest.

Resolution 2 (split the primitives so closures stay p−8) is rejected: it doubles the RC primitive
surface, needs a kind-discriminator the primitives don't have, reopens T15's single-gate symmetry,
AND diverges from Fungal (which uses one RcPtr for both). No upside.

## Scope consequence for R2 (what changes vs the staged PROPOSAL)

R2's "header widening" is **uniform across all headered cells** (ADT + closure), not ADT-only. The
ctor_id-placement fork (recursive vs non-recursive, A4) is unchanged and ADT-only; closures have no
ctor_id (their payload-slot-0 is func_ptr — and closures are never matched-on, so no tag-read, no §4
interaction). The freeze bar gains: the closure external gates (check-step 9b/12 — rc_closure,
closure sharing) must stay green at the new closure offsets, and a closure mixed with ADT churn
exercises the shared p−16 primitives on both kinds.

**This is a scope expansion, not a redesign** — it's the same rc-offset move the PROPOSAL already
scoped, correctly extended to the cells that share the primitives. I flag it because "ADT
ObjectHeader" undersold the blast radius, and because making closures ObjectHeader cells is a
representation commitment the auditor should ratify even though Fungal points straight at it.

**Question for the audit:** ratify uniform-header (Resolution 1) so I build the closure widening
alongside the ADT one? Or is there a reason to hold closures out of R2 (e.g. scope/budget) that
would prefer Resolution 2's split despite its cost? I recommend Resolution 1.
