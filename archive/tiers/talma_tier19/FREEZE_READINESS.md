# R1 freeze-readiness — tagged immediates for no-field constructors

**Tier:** R1 (value-representation arc tier 1), workspace `talma_tier19`.
**Baseline:** `tier18-frozen` (06d634a). **Built as:** Option B / B-i (audit-ratified).
**Status:** built, self-hosts to a strong fixed point, all standing gates + R1's five
feature gates green. Routing back for independent freeze audit before tagging.

## What R1 does

A no-field constructor of a **directly-recursive** DataType emits the tagged immediate
`(id << 1) | 1` instead of `malloc`+header+store. Nil becomes `1` (id 0), a distinguished
non-null immediate (NPE-safe), zero allocation. Four code parts (all in
`src/compiler.talma`):

1. **B-i discriminator** (`dataDeclIsRecursive` form-based at expand time;
   `typeHasImmediateVariant` vt-based at elab time): immediate-eligible ⟺ directly
   recursive ∧ has a nullary variant. Direct-recursion is the sound-conservative choice
   (under-detection = missed optimization; over-detection impossible for the non-recursive
   nullary types CoreType/CallConv).
2. **§3a immediate emit** (`synthCtorBody` + `synthImmediateBody`): the eligible nullary
   ctor body is `(ior (ishl (tagV) 1) 1)` — pure arithmetic over existing builtins, no new
   self-called builtin (bridge-door stays shut). immediate-id == stored-tag by construction.
3. **§3b immediate-aware match lowering** (`elabMatch` + `immediateTagExpr`): for an
   immediate-carrying matched type the scrutinee tag-read becomes
   `(if (iand t 1) (ishr t 1) (getField t 0))`; otherwise the bare `(getField t 0)` (gated
   by `matchScrutineeMaybeImmediate`, so self-compile lowering is byte-unchanged).
4. **§3c′ borrow-recognizers** (`scrIsTagReadOnly` AND `paramEscapesFix` TSwitch arm, both
   via the exact-shape `isImmediateTagExpr`): recognize the new tag-expr as a pure tag-read
   borrow, so the T16k site-3 scrutinee-drop keeps firing and the consumer's param stays
   borrow-classified. **This expanded from one site to two mid-implementation — see below.**
5. **§4 runtime LSB skip** (`talmaIncRc`/`talmaDecRc` in `rcPrelude`): `(p & 1) == 1` →
   skip (inc returns p; dec returns 1 so the walker's and closure-drop's `>0` gate
   short-circuits before any deref — both heap-only paths inherit the skip). Sound because
   the static `tyIsDropTracked` gate upstream guarantees every value reaching these is
   ADT-typed (the Job 1 / Job 2 split, as audited).

## Mid-implementation findings (surfaced honestly, both recorded in full)

**Finding 1 — the immediate-eligibility census (`IMMEDIATE_CENSUS_FINDING.md`).** No
compiler type is immediate-eligible: the only nullary types (CoreType, CallConv) are
non-recursive; the recursive types have no nullary variant. So the immediate path is
**vacuous on self-compile** — the fixed-point gate (8) is BLIND to R1's feature, and 100%
of verification rests on the external fixtures. Self-compile is a pure regression guard.
(This also confirmed §3b should be gated, keeping self-compile match-lowering byte-identical
to tier18 — recorded as Finding 2 there.)

**Finding 2 — `paramEscapesFix` is a THIRD scrutinee-shape dependency
(`PARAMESCAPESFIX_FINDING.md`). A genuine audit-time + implementer miss, caught by firing
the instrument.** The audit re-trace relocated the §3b ripple from `ctBodyShape` (cleared)
to `scrIsTagReadOnly` (the §3c′ obligation) — and scoped that as the single site. It is
two: `paramEscapesFix`'s TSwitch arm has the identical `(getField t 0)` dependency, in
borrow *classification* rather than drop *placement*. Under R1 the tag-expr's bare-`(TVar t)`
sub-terms scored ESCAPE, flipping `sumList`'s param borrow→owned → a spurious arg-inc →
**churn leaked catastrophically (FREE=0, LIVE=50000)**. Fixed by the same exact-shape
recognizer. **Then I swept every TSwitch/`(getField t 0)` walker** (table in the finding):
exactly two predicates flip (the borrow/escape-classification pair), both fixed; the other
~10 are structurally inert, confirmed by build+run. No third flip.

The discipline worked: a source-level hand-test would not have caught Finding 2 (it shows
only under compiler-injected RC at runtime); the malloc/free interposer did.

## Evidence (measured, not asserted) — `check-step.sh` gates 21a–e

| gate | what | result |
|---|---|---|
| 21a | `list_consume` correctness + flat | exit 0, LIVE 0 |
| 21b | alloc-count win | MALLOC 50 (tier18: 51 — the Nil cell killed) |
| 21c | leak arm (T16k site-3 under R1) | `churn_consume` exit 0, LIVE 0, MALLOC 50000 (tier18: 51000 — 1000 Nils killed) |
| 21d | UAF backstop: revert §4 LSB skip | `churn` **SIGSEGV at si_addr=0xfffffffffffffff9** (= Nil immediate 1, minus 8) — asserts the exact immediate-deref signature, not just any crash; pins the skip live |
| 21e | leak backstop A: revert `paramEscapesFix` skip **alone** | `churn` **LIVE=50000** — pins the borrow-classification recognizer live |
| 21f | leak backstop B: revert `scrIsTagReadOnly` **alone** | `churn` **LIVE=50000** — pins the drop-placement recognizer live |

(21e/21f are split per the audit re-fire: each §3c′ recognizer reverted alone leaks
independently, so neither can be silently inert. Both verified live — the 21d address
assertion was also confirmed to discriminate, FAILing if the captured fault address differs.)

Plus `reuse_mapinc` (T18 transmute × R1): transmute still fires (in-place stores, mapInc
allocates zero), flat, 50 mallocs — the reuse win is preserved on top of the Nil-cell kill.

## Freeze bar (from the PROPOSAL) — status

- ✅ RC instruments green under MIXED immediate/pointer values (21a/21c, the churn fixture
  flows Cons pointers and the Nil immediate through the same RC ops).
- ✅ Two fire-on-fault backstops live (21d UAF, 21e leak).
- ✅ Allocation-count drop measured (21b: per-list Nil killed; 21c: 1000 Nils over the churn).
- ✅ Self-host strong fixed point (gate 8, clif_B == clif_C; clif 629581 bytes).
- ✅ All standing gates green (9–20c: T15 sharing/MT-2, T16 dead-path/borrow/param-drop,
  T17 reconstruct-elision + F2 backstop, T18 transmute + GATE-B backstop).

## For the audit

- The PROPOSAL's §3c′ as cleared named ONE recognizer; the implementation has TWO
  (`scrIsTagReadOnly` + `paramEscapesFix` TSwitch). The finding doc explains why and the
  sweep that proves two is the complete set. **This is the one place the build diverged from
  the cleared PROPOSAL** — flagged for the re-fire.
- Re-fire targets: build the three compilers (main + the two backstop reverts, both
  reproduced inline in gates 21d/21e), confirm 21a–e independently, and (per the discipline)
  re-walk the Finding-2 sweep table against source rather than trusting it.
- Not changed: the static gate / runtime split (§4), B-i, the conservative-default posture.
- Deferred (unchanged from PROPOSAL §6): R2 packed header + Size field; R3 stack rep +
  CoreType/CallConv conformance; the polymorphic/GADT re-probe.
