# T17 freeze-readiness — reconstruct inc-elision (non-tail reconstruct goes memory-flat)

**Built, fired, self-hosts. Routing freeze-readiness back per the cleared PROPOSAL.**
The C1→C1′ widening (`borrowConsumedOnly`) plus the F2 elided-drop-suppression is
implemented and validated. The airtight-gate signal (self-host strong fixed point)
holds, the self-emit clif SHRANK (the elision fires on the compiler's own non-tail
accessor uses), and both Arm-A (flat) and Arm-B (UAF-instrument-on-the-elision) fire.

## What landed

`+61 / −12` on `talma_tier16l/src/compiler.talma` (small — the gate reuses the
existing M2 machinery; the change is one predicate swap + one suppression conjunct).
`tools/check.py: balanced`. All injection in crwTerm; emit stays type-free.

- **C1′ — `borrowConsumedOnly`** (replaces `tailPassedToBorrowOnly` in `m2Decide`'s
  (rec)/elision branch): `paramEscapesFix(body, t, borrows) == 0` — the tier's own
  audited escape oracle. `t` is eligible iff it NEVER escapes (every use a non-
  retaining borrow), making no tail/non-tail distinction — that is the whole
  widening. C2 (`aliasSafe(g)`, the `borrowEnv` gate) is unchanged.
- **F2 — elided-drop-suppression** (crwTerm TLet arm): `elided ≜ isSafe ∧ (newVal2 ≠
  newVal)` (the (rec) case rewrote `val` to a raw getField). When `elided`, BOTH drop
  paths (T15 scope-end, T16C/T16k dead-path) are suppressed — an elided binding owns
  nothing, so any drop on it spuriously decs `g`'s spine. base-2 (M1 rebind, `newVal2
  == newVal`) is unaffected (it was never dropped anyway — the guard is a no-op there).

## The soundness subtlety found and closed (recorded honestly)

The PROPOSAL §2 flagged "appears nowhere else" as the soundness load-bearer and asked
me to surface any genuine analysis/emit split. What I found, fired against CLIF, was
different and sharper:

- "Nowhere else" needs **no forward-dataflow pass** — Talma's Term is a pure
  expression tree (no gotos, no mutable aliasing, no backward edges), so `paramEscapesFix`'s
  structural walk already visits every occurrence. The flagged split did NOT materialize.
- The real boundary is **F2, not F1**. F1 (`paramEscapesFix==0`, "every use is a
  borrow") holds for the `worker` UAF shape too (`(let s (sumList t 0) (iadd h s))` —
  `t` borrow-consumed, but it DIES mid-frame and T16k pre-tail-drops it). A first build
  with C1′ widened but no F2 suppression **reproduced the probe's exact UAF: exit 134
  (rc-guard dec-below-zero) on the worker shape**, because the elided `t`'s drop dec'd
  `g`'s spine. Adding F2 (suppress the elided binding's drop) closed it. This is the
  inverse-soundness failure the arc warned of, fired and fixed — the airtight gate is
  C2 ∧ F1 ∧ F2.

## Freeze gate — measured, two-arm, UAF-instrument fired

**Arm A — reconstruct reclaims (the destination-shape headline), built not simulated:**
| shape | T16l | T17 |
|---|---|---|
| `mapinc` reconstruct (`(cons (h+1) (mapInc t))`) | leak-½ (52K/102K, live 1.58MB) | **FULLY FLAT** — 102K/102K, live_final=0, peak ≈ 2 transient lists |
| `maptree` reconstruct (two-child `node(mapT l, mapT r)`) | leak-most (2K/254K) | **FULLY FLAT** — 254K/254K, live_final=0 |
| `sumNT` construction-free non-tail fold (the isolation control) | leak-½ (1K/51K) | **FLAT** — 51K/51K, live_final=0 |
| `worker` (non-tail-consumed then dead — the F2 case) | leak | **FLAT** + sound — exit 243 (was exit-134 UAF pre-F2) |

The non-tail reconstruct/fold shape is now memory-flat — the leak-½ the probe proved
*achievable* by CLIF-edit is now *built*. Consume side (`sumList` tail fold) unchanged
(102K/102K).

**Arm B — the elision is sound (UAF instrument fired on the elision itself):**
- **Self-host strong fixed point** — the primary airtight-gate signal; holds. The
  self-emit clif SHRANK 570822 → 567108 bytes (94 fewer `call` instructions,
  3492 → 3398), the elision firing on the compiler's OWN non-tail accessor uses. A
  wrong C1′/F2 eliding a needed inc in the i64-bridge walkers would break self-compile
  (as it caught T16l's bridge UAF) — it holds because the `borrowEnv` DataType gate
  (inherited from M2) keeps i64-bridged params out of the elision.
- **C2 keeps the inc on owned `g`** (`cex_owned`): `f()` still `call consT` (inc KEPT),
  clean exit 4 — the elision does NOT fire where `g` is a frame-owned value whose drop
  cascades. `cex_chain` exit 3, `alias_consT` exit 40 — all T16l-identical, no UAF.
- **Fire-on-fault backstops** (proving the guards are live boundaries, not decoration):
  - F2-dropped build (`elided` forced 0) → `worker` UAFs, **exit 134** (gate 19d).
  - C2-dropped build (`borrowEnvHas` conjunct forced 1) → `cex_owned` UAFs, **exit 134**.
- **All standing gates green** (check-step.sh, repointed to T17 src + T16l seed): hard
  fixed-point (8); external box/closure (9/9b); sharing 0/135; MT-2 0/≠0; closure-share
  0/135; dead-path 13a/b/c; arg-inc 14a/b/c; borrow 15a/b/c; fixpoint 16a/b; param-drop
  17a/b; T16k transfer-guard 18a/b/c; **T17 reconstruct 19a/b/c/d**.

## Soundness bar (§4.2)

- **Enumeration extension: `RC_INJECTION_ENUMERATION.md` §9** — written: C1′ =
  `borrowConsumedOnly` (= `paramEscapesFix==0`), the F1-is-not-the-boundary / F2-is
  finding, the elided-drop-suppression, the three conjoined guards (C2 ∧ F1 ∧ F2), the
  fired reclaim numbers, and the self-emit-shrink airtight-gate signal.
- Self-host strong fixed point: holds.
- Two-arm fired: Arm A (reconstruct flat, built — measured via heaptrack), Arm B
  (alias controls inc-kept = T16l-identical, UAF instrument silent; both fire-on-fault
  backstops fire exit 134).
- All standing gates + T17 19a/b/c/d green.

## Firm vs extrapolated

- **Firm (fired):** mapinc/maptree/sumNT/worker reconstruct shapes FULLY FLAT
  (heaptrack frees==mallocs, live_final=0); self-host strong fixed point + self-emit
  shrink; C2 keeps inc on owned-g (cex_owned exit 4 = T16l); both UAF backstops fire
  exit 134; all standing gates green; tools/check.py balanced.
- **Honest residual (NOT this tier):** the reuse/reorder/token (tier 2 —
  reconstruct-FAST; the cell now reaches rc 0, which is what gives tier 2 something to
  fire on). Allocation count is unchanged this tier (reuse is tier 2); T17 is the
  MEMORY win (flat), not the allocation win.
- **Deferred:** site-1 construction over-inc (T16M); polymorphic/GADT rumil re-probe
  (awaits generics — this tier is monomorphic/bounded, as the probe was).

## Pending the user's freeze step

`frozen.clif` is not yet written (no `tier17-frozen` tag) — pending the user's freeze
step and the auditor's re-fire. Probes/fixtures in `talma_tier17/probe/` (the leak/flat
shapes, the alias controls) and `talma_tier17/test/reconstruct/` (the gate fixtures).
Source delta is `talma_tier17/src/compiler.talma` vs `talma_tier16l/src/compiler.talma`.
