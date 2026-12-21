# T16K freeze-readiness — inc-bypassing frame-end + per-arm scrutinee drop (sites 2 + 3)

**Built, fired, ready for freeze review.** The implementation matches the audited
PROPOSAL; the §3 transfer-guard stop-at-first-transfer is fired-confirmed (the pin
the auditor set). Routing freeze-readiness back per the ruling.

## What landed

A `+87 / −1` line diff (one fold + the crwTerm TLet-path call-site change),
comparable to borrow-inference, well under the LOC soft bound. `tools/check.py`:
balanced. All injection in crwTerm; emit stays type-free.

- **`placeDeadDropPT`** — the pre-tail variant of C's `placeDeadDrop`, used ONLY by
  the crwTerm TLet scope-end path (param-drop's `placeDeadDrop` untouched). Descends
  the continuation and injects `(let _ (buildDropCall ty (tVar x)) below)` — a
  pre-drop, off the arg-inc path (finding-1).
- **`scrIsTagReadOnly`** — recognizes the match-lowering scrutinee `(getField t 0)`
  as a pure tag-read borrow, so site 3 (scrutinee drop) is the TSwitch arm of the
  same descent.
- **The §3 transfer guard** — at every intervening let-val the descent checks
  `paramEscapesFix(val, x, sigs)`; escape (transfer) → STOP, no drop; 0 (borrow) →
  descend. Stop is at the first transfer, total over the descent.

## Freeze gate — measured, two-arm, fired

**Arm A — leak shapes reclaim (the win), measured T16i → T16k:**
| shape | T16i | T16k |
|---|---|---|
| `box_tail_leak` (single-alloc tail churn) | 480 KB leak, frees=0 | **flat, peak 24 B, 20K frees** |
| `box_borrow_tail` | leak | **flat, peak 24 B, 10K frees** |
| `list_unconsumed` | 1.6 MB leak | **flat, live_final=0, 51K frees** |
| `list_direct_borrow` (borrow-consumed) | 1.6 MB leak | **flat, live_final=0, 51K frees** |

**Arm B — sound baselines stay sound (no double-free / no UAF):**
- **Transfer guard, CLIF-verified no-drop** (the load-bearing re-test, independent
  of the arg-inc): `transfer_store`, `sole` — `f` emits **no** `talmaDropBox` of the
  transferred value (matches clean T16i emit; the throwaway's arg-inc masking is
  gone). `passer`→`sink` tail-transfer: no drop.
- **Stop-at-first-transfer (the pin), CLIF-verified**: `pin_borrow_then_transfer` —
  `f` borrows (`rd b`) then transfers (`mkP b`); the descent walks past the borrow
  and **stops at the transfer**, no `talmaDropBox`. The contrast
  (`pin_borrow_then_borrow`: two borrows, no transfer) **does** drop at the death
  point → flat. The guard discriminates precisely.
- **Self-host strong fixed point**: T16k.A self-emit == T16k.B self-emit
  (byte-identical) — compiles the whole compiler stably.
- **All standing gates green** (check-step.sh, bootstrapped from T16i seed): hard
  fixed-point (8); rc_extern_box=5, rc_closure=9; sharing balanced=0/fault=135;
  MT-2 balanced=0/fault≠0; closure-share 0/135; dead-path 13a/b/c; arg-inc 14a/b/c;
  borrow 15a/b/c; fixpoint 16a/b; param-drop INHERITED 17a/b; **T16k feature
  18a/b/c** (pre-tail fires / transfer-guard no-drop / stop-at-first-transfer).
  factorial 120, hello 0, deep_tail 64.

**The honest residual (the gate, stated not asserted):** `churn_list.talma`
(recursive `mapInc`/`sumList`) is **unchanged** (still leaks) — the consumers are
escape-classified (they recurse on the destructured sub-value `(getField xs 1)`),
so a spurious arg-inc pins the structure at rc≥1 and the frame-end drop reaches 1
not 0. This is a borrow-**classification** gap (T16L: tighten the fixpoint to prove
borrow-through-a-recursive-destructure), **not a missing drop** — fired-proven by
the `list_direct_borrow` row (when borrow IS proven, this same drop takes the list
to 0, flat). T16k's gate is "the drops are correct and sufficient where the inc is
right" — borrow-consumed and unconsumed flat, measured; recursive-consumer
correctly deferred.

## Soundness bar (§4.2) — discharged

- **Enumeration extension** (recipe-quality): `RC_INJECTION_ENUMERATION.md` §7 —
  the pre-tail mechanism, the finding-1 injection requirement, and the transfer
  guard (stop-at-first-transfer, the no-double-free core).
- **Standing gates**: all green (above).
- **Two-arm fired**: arm A reclaims (measured), arm B sound (CLIF-verified no-drop
  on transfer, the pin confirmed).
- **Self-host strong fixed point**: holds.
- **The §3 transfer guard** is the load-bearing review item, and the
  stop-at-first-transfer pin is fired-confirmed (gate 18c + the
  `pin_borrow_then_transfer` CLIF).

## Firm vs extrapolated

- **Firm (fired):** all of Arm A/B above; the diff self-hosts at strong fixed point;
  the transfer guard stops at the transfer step (CLIF-verified, gate 18c).
- **Honest residual (not this tier):** `churn_list.talma` recursive case — the
  T16L borrow-fixpoint tightening; fired-proven separable and reachable.
- **Deferred (out of scope):** site 1 (param-into-non-tail-cons), the
  polymorphic/full-rumil churn (awaits generics/GADTs).

## Pending the user's freeze step (not the implementer's)

`frozen.clif` is still T16i's; no `tier16k-frozen` tag. Freeze sets
`frozen.clif := clif_B` and tags, once this readiness holds — the user's step.

Probes: `talma_probe_churn/` (the churn benchmark + heaptrack); the pre-flight and
guard probes in `talma_tier16k/probe_dropcompletion/`; the feature fixtures in
`talma_tier16k/test/pretaildrop/` (gates 18a/b/c).
