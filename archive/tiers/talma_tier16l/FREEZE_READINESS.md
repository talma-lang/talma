# T16L freeze-readiness — M1 alias-rebind + M2 borrowed-accessor-inc elision (consume-side churn flat)

**Built, fired, self-hosts. Routing freeze-readiness back per the cleared PROPOSAL.**
The derived two-conjunct gate (C1 borrow-tail-passed-only + C2 `aliasSafe(g)` with
the own-inc-elided (rec) case) is implemented and validated; the airtight-gate
signal (self-host strong fixed point) holds, and the audit's load-bearing soundness
re-test (UAF instrument on the elision) is green.

## What landed

`+263 / −40` (the `borrowEnv`/`vt` threading through crwTerm dominates the size;
borrow-inference-sized as anticipated). `tools/check.py`: balanced. All injection in
crwTerm; emit stays type-free.

- **M1 — `paramEscapesFix` alias-rebind:** a pure rebind `(tLet g (tVar np nl) ..)`
  transfers the escape question to the alias `(bnp,bnl)` instead of counting the
  bare TVar as escape. Makes match-consumers (`sumList`/`mapInc`) classify borrow.
- **M2 — borrowed-accessor-inc elision** via a threaded `borrowEnv` (alias-safe
  names) + `aliasSafe` fixpoint:
  - `seedBorrowEnv`: base-1, the defn's borrow params — **gated on
    `tyIsDropTracked(pTy)`** so only genuinely RC-tracked DataType params enter
    (the i64-bridged Term/Type walkers are excluded — the soundness fix below).
  - TLet arm `m2Decide`: base-2 (pure rebind of an in-env name) and (rec) (a heap
    accessor call on `g ∈ borrowEnv` whose binder is `tailPassedToBorrowOnly`) —
    the latter rewrites the accessor call to a raw `(tGetField (tVar g) slot)` (no
    inc) and marks the binding alias-safe (its own inc elided = the (rec) base).
  - `accessorSlotOf`/`accessorSlotInVariant`: recover the heap-field slot from `vt`
    (threaded into `captureRewriteDefns`→`crwDefns`→`crwTerm`).

## The soundness fix the airtight-gate caught (recorded honestly)

The first M2 build **broke self-host (exit 134, a UAF during self-compile)** — the
airtight-gate signal firing exactly as the audit predicted. Root cause: M2 elided
the accessor-inc inside the compiler's own i64-bridged Term-walkers
(`valueEmittable((t i64))`, `usedBelow`, …), where the RC discipline is in the
donation/bridge regime, not DataType-tracked. **Fix (matching the T15 standing
invariant that inc/drop are DataType-gated):** `seedBorrowEnv` admits a borrow param
to `borrowEnv` only if `tyIsDropTracked(pTy)` — so alias-safety is restricted to
genuinely RC-tracked values (the churn/rumil `Lst` shape), never the i64 bridge.
After the fix: strong fixed point restored, all gates green. (Note: M1's
reclassification independently removes some incs in those walkers — that is sound,
verified by M1-only self-host + gates; the UAF was M2-specific and is closed.)

## Freeze gate — measured, two-arm, UAF-instrument fired

**Arm A — consume-side churn reclaims (the destination-shape headline):**
| shape | T16k | T16l |
|---|---|---|
| **fold/traverse churn** (tail-recursive consume — `sumList`, the destination shape) | leak (frees=0) | **FULLY FLAT** — 102K/102K frees, live_final=0, peak = one list |
| `base2_sumlist_churn` (M2-elided alias source = match scrutinee, site-3 active) | leak | **FLAT** — 51K/51K, live_final=0 |

The tail-recursive consume shape (parser run/eval/fold — the rumil consume pattern)
is **fully flat**. **Honest residual:** the `mapInc`-style *reconstruct* (build a new
list while consuming, `(cons (h+1) (mapInc t))`) is **not** closed — its recursion is
non-tail (nested in `cons`), so C1 (borrow-tail-passed-only) correctly does not fire.
That is the FBIP/Perceus *reuse* shape (constructing a fresh structure), genuinely
T16J/Perceus territory, **not** consume-side borrow-tightening. So `churn_list.talma`
(which chains a `mapInc` reconstruct) shows a partial delta (52K/102K), exactly the
fold-half closing; the construction-half is site-1 (T16M) + reconstruct (Perceus).
This matches the cleared scope: T16L = consume-side flat, not the `churn_list`
fixture literal.

**Arm B — the elision is sound (UAF instrument fired on the elision itself):**
- **Self-host strong fixed point** — the primary airtight-gate signal; the
  pre-fix build broke it (134), the DataType-gated build restores it.
- **Both C2 counterexamples produce IDENTICAL exit codes to T16k** (cex_owned_g: 4;
  cex_chain_g: 3) under poison/dec-below-zero — M2 **keeps the inc** there
  (`¬aliasSafe(g)`), no UAF, no behavior change. The derived gate is exactly the
  line between the flat base-2 case and the two UAF cases.
- **All standing gates green** (check-step.sh, repointed to T16l src + T16k seed):
  hard fixed-point (8); sharing balanced=0/fault=135; MT-2 balanced=0/fault≠0;
  closure-share 0/135; dead-path 13a/b/c; arg-inc 14a/b/c; borrow 15a/b/c; fixpoint
  16a/b; param-drop inherited 17a/b; T16k transfer-guard 18a/b/c. factorial 120,
  hello 0.
- Compiler self-emit inc sites: 59 → 45 (−24%).

## Soundness bar (§4.2)

- **Enumeration extension owed: `RC_INJECTION_ENUMERATION.md` §8** — M1 alias-rebind,
  M2 the `aliasSafe` fixpoint (base-1 DataType-borrow-param / base-2 rebind / rec
  own-inc-elided), the two-conjunct elision gate, and the DataType-gate soundness
  fix. (To write before staging for freeze review — flagging it as owed.)
- Self-host strong fixed point: holds.
- Two-arm fired: Arm A (fold-churn flat, measured), Arm B (counterexamples
  inc-kept = T16k-identical, UAF instrument silent — the audit's requested test).
- All standing gates + T16k 18a/b/c green.

## Firm vs extrapolated

- **Firm (fired):** fold/traverse consume-churn FULLY FLAT (102K/0); base-2 sumList
  FLAT; self-host strong fixed point; both counterexamples inc-kept and
  T16k-identical (no UAF); all standing gates green; the DataType-gate soundness fix
  (pre-fix 134 → post-fix clean).
- **Honest residual (NOT this tier):** `mapInc`-reconstruct (non-tail, builds a new
  structure) — FBIP/Perceus reuse territory (T16J); site-1 construction over-inc
  (T16M). `churn_list.talma` literal is partial (fold-half closed) — the fixture
  carries those residuals, as the cleared scope states.
- **Deferred:** polymorphic/full-rumil churn (awaits generics/GADTs).

## Pending the user's freeze step

`frozen.clif` is still T16k's; no `tier16l-frozen` tag. The `RC_INJECTION_ENUMERATION
§8` write-up is owed before freeze review. Probes in
`talma_tier16l/probe_borrowtighten/` (cmp, matchHead, sumIf, base2, fold_churn_FLAT,
the two counterexamples, throwaways).
