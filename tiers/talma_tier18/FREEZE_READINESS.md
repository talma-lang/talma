# T18 freeze-readiness — reuse / intercept-and-transmute (reconstruct allocates zero)

**Built, fired, self-hosts. Routing freeze-readiness back per the cleared PROPOSAL.**
The consume-transfer classification (GATE-A) + the in-place transmute body rewrite +
the call-site propagation (GATE-B) are implemented and validated. Self-host strong
fixed point holds; both freeze arms fire; the GATE-B fire-on-fault backstop confirms
the live boundary.

## What landed

`+526 / −46` on `talma_tier17/src/compiler.talma` (borrow-inference-sized, matching the
T16J pre-flight estimate). `tools/check.py: balanced`. All analysis + rewrite in the
crwTerm/crwDefns pipeline; emit is unchanged (the transmute synthesizes existing
`storeI64`/`iadd` builtin Terms — no new emit path).

- **GATE-A — `defnConsumeTransfers`** (per-defn structural): one drop-tracked
  borrow-classified param, body `TLet g (TVar param) (TSwitch (TGetField g 0) …)`,
  every matched arm same-variant-reconstructs (a tail-call to `synthCtorName`), default
  arm a same-type ctor / non-heap leaf.
- **The body rewrite — `transmuteBody`/`transmuteArm`/`buildTransmuteStores`**: each
  matched arm's reconstruct becomes in-place `storeI64`s into `g`'s slots + `return g`;
  the nullary-variant default arm returns `g` (reuse the terminator cell, else it leaks
  — fired). SSA-materialize substructure-safety (fields read out before the stores).
- **GATE-B — `gateBHolds`** (whole-program call-site precondition): every call to the
  candidate passes its arg as a non-TVar (owned) or a bare TVar occurring exactly once
  in its enclosing body (= dead-after + not-aliased). One bad site disqualifies the defn.
- **`consumedByTransmute`** (crwTerm TLet drop gate, case E): suppress the caller's
  drop of a binding consumed by a consume-transfer call (consumed-into-output).

## The two course-corrections found in build (recorded honestly)

1. **The arm reconstruct is a TTailCall, not a TCall.** GATE-A's first build rejected
   `mapInc` (GATE-A=0) because the arm result `(cons …)` sits in tail position and elab
   emits it as a TTailCall. Fixed `resultIsCtorOf`/`transmuteArm`/`defArmOk` to accept
   both (they share the (np,nl,args,n) layout). Found by a fired DBG dump
   (result-tag=5=TTailCall), not by guessing.
2. **The Nil terminator leaked (1 cell/iter).** With Cons arms transmuting and the
   caller's spine-drop suppressed, the input's Nil cell was abandoned (the default arm
   built a fresh `nil()`). Fixed `transmuteDefault` to return `g` for a nullary same-
   type default — reuse the terminator in place. After: fully flat (live_final=0).

## Freeze gate — measured, two-arm, UAF-instrument fired

**Arm A — the win (allocation → zero on the map, measured, built not hand-CLIF):**
| shape | T17 mallocs | T18 mallocs | T18 heap |
|---|---|---|---|
| `mapInc` reconstruct | 102000 | **51000** | flat, live_final=0, peak = one list |
| `mapT` tree (two-field) | 254000 | **127000** | flat, live_final=0, peak halved |
| `reconstruct_churn_partial` (build→map→fold) | 102000 | **51000** | flat |

The map allocates ZERO cells (only `buildLA`/`buildT` allocate). Consume-side
(`sumList` tail fold) unchanged (102000/102000, flat) — no regression.

**Arm B — sound (UAF instrument fired on the reuse):**
- Alias / shared-spine controls (`alias_consT` exit 40, `cex_owned` 4, `cex_chain` 3):
  NOT transmuted (GATE-B rejects), T17-identical, no UAF.
- Shared/read-after (`reuse_shared_nofire`, `xs` read after the map): NOT transmuted
  (mapInc has 0 in-place stores), correct (exit 5 = sum(ys)−sum(xs)).
- **Fire-on-fault backstop** (gate 20c): GATE-B-dropped build (force `gateBHolds→1`) →
  the shared case wrongly transmutes → **exit 134** (rc-guard), proving GATE-B is the
  live boundary.

**Self-host strong fixed point** — holds (check-step gate 8). The compiler's own
rewrites are borrow-and-keep (not consume-transfer), so transmute fires on NONE of the
self-compile (signal 5 = "same"; vacuous-on-self, as reuse always is — the win is the
constructed rumil program). A wrong GATE-A/B that transmuted a borrowed-and-kept param
would break self-compile (the airtight-gate signal).

**All standing gates green** (check-step.sh, repointed to T18 src + T17 seed): hard
fixed-point (8); external box/closure (9/9b); sharing 0/135; MT-2 0/≠0; closure-share
0/135; dead-path 13a/b/c; arg-inc 14a/b/c; borrow 15a/b/c; fixpoint 16a/b; param-drop
17a/b; T16k 18a/b/c; T17 reconstruct 19a/b/c/d; **T18 reuse 20a/b/c**.

## Soundness bar (§4.2)

- **`RC_INJECTION_ENUMERATION.md` §10** — written: the Lorenzen lineage + static-on-
  borrow-default novelty, the consume-transfer third class, GATE-A/GATE-B, the SSA-
  materialize substructure-safety, the same-size-class rule, the frame-limited frame,
  the fired boundaries, and the conservative default.
- Self-host strong fixed point: holds.
- Two-arm fired: Arm A (reconstruct allocates zero, measured via heaptrack), Arm B
  (alias/read-after controls correct + not-transmuted; backstop fires exit 134).
- All standing gates + T18 20a/b/c green.

## Firm vs extrapolated

- **Firm (fired, compiler-generated — not hand-CLIF):** mapInc 102000→51000, mapT
  254000→127000, reconstruct_partial 102000→51000, all flat; consume-side unchanged;
  alias/shared controls not-transmuted and T17-identical; GATE-B backstop fires
  exit 134; self-host strong fixed point; all standing gates; tools/check.py balanced.
- **Strong but worth the auditor's re-fire:** that GATE-A/GATE-B admit exactly the
  sound cases with no missed boundary (the recursive composition — mapInc calling
  itself as a consume-transfer call — composes; fired flat+correct); the SSA-ordering
  is structural (the recursion reads the field before the slot store).
- **Deferred:** the dynamic-`dropru` fallback (not-statically-unique reuse); site-1
  over-inc (T16M); cross-size-class reuse; the polymorphic/GADT re-probe (after
  generics — this tier is monomorphic/bounded, as the probes were).

## Pending the user's freeze step

`frozen.clif` is not yet written (no `tier18-frozen` tag) — pending the user's freeze
step and the auditor's re-fire. Fixtures in `talma_tier18/probe/` (the PAIR/NOPAIR
shapes) and `talma_tier18/test/reuse/` (the gate fixtures). Source delta is
`talma_tier18/src/compiler.talma` vs `talma_tier17/src/compiler.talma`.
