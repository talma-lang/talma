# T18 reuse-2a — condition-1 re-fire: the consumed cell is NOT rc-0 at the construct

**Probe, in response to the auditor's hold.** The auditor re-fired condition 1 and
found my PROPOSAL §2 claim wrong; I re-fired it three ways and confirm: **the
reconstruct does not deliver the consumed cell at rc 0 at the construct site.** This
re-scopes the tier. Source byte-identical to T17; no injection code. Compiler under
test: `tier17-frozen` (9cb7c8b), probe binary built from it.

## What I got wrong (and why)

PROPOSAL §2 condition 1 claimed, fired: "the mapInc churn drop takes the rc-0 free
path, the opportunity is real." That number came from the **aggregate**
`talmaDropLst` drop-site partition (102000 rc-0 / 51000 rc>0), which lumps the
consumed-cell drop (`v7` in `mapInc` block1) together with the bulk-free recursion
that runs later when the whole structure is released. Isolating the **consumed-cell
drop** flips the result.

## The re-fire — three ways, all agreeing

**(1) Peak scales 2×N (input held whole through the map).** mapInc over an N-list,
1 iter, peak in cells (`peak/32`):

| N | peak (bytes) | cells | 2N+1 |
|---|---|---|---|
| 25 | 1632 | 51 | 51 |
| 50 | 3232 | 101 | 101 |
| 100 | 6432 | 201 | 201 |
| 200 | 12832 | 401 | 401 |

Peak = **2N+1 cells** at every rung — input and output lists fully co-resident at the
deepest point. If the consumed cell were freed at each construct (incremental rc-0),
peak would be ~N+depth. It is not.

**(2) Every consumed-cell drop early-returns at rc>0.** Drop-site partition on the
mapInc-only workload (no other `talmaDropLst` caller): `alive(rc>0)=51000`,
`dead(rc==0)=102000` — and the 51000 alive are exactly the per-cell `v7` consumed-cell
drops (51 per list-walk × 1000). They dec to rc≥1, never free at the construct. The
102000 rc-0 frees are the **bulk release later**, not at the construct site.

**(3) Sole-owned variant holds the spine whole.** `f(n) = dropLen(mapInc(buildLA n))`
— input built inline (no caller binding), result consumed: N=100 → peak=6432 (201
cells = 2N+1), frees=0 during the map. Even with no external retention, the spine is
held whole through the map.

## The pinning reference (fired)

Two facts, emit-confirmed, explain the rc≥2 pin during the descent:

1. **The parent cell holds the tail pointer, and is dropped construct-then-drop.**
   During mapInc's descent, cell `C_i` is reachable as `C_{i-1}`'s tail field. mapInc
   reads that tail by a **borrowing** raw load (`v6 = load v1+16`, the T17-elided
   accessor — no inc), so `C_i` stays at the rc its parent's pointer gives it. `C_{i-1}`
   is not dropped until **after** its arm builds the new `cons` (`wrapScopeEndDrop` /
   the site-3 scrutinee drop is construct-then-drop). So at the instant
   `cons(v9, v10)` constructs, the old `C_i` is still pointed-to by the not-yet-dropped
   parent → not rc 0.
2. **mapInc's scrutinee inc/drop pair is rc-neutral, not the net pin.**
   `v1 = talmaIncRc(v0)` at entry bumps `C` R→R+1; `v7 = talmaDropLst(v1)` returns it
   to R. The pair lets the arm borrow `C`'s fields safely; it does not add net
   retention. The retention is the parent's tail pointer (fact 1).

**Surgical confirmation (and why the naive fix is a UAF).** Eliding mapInc's scrutinee
inc (CLIF-edit `v1 = talmaIncRc(v0)` → `v1 = v0`): the drop partition flips to
`alive(rc>0)=0` (every drop now reaches rc 0 — the cell DOES reach rc 0 at the
construct) — **but the program UAFs, exit 134 (rc-guard dec-below-zero) on iteration
1.** Because `talmaDropLst` is the recursive walker: at rc 0 it descends into the tail
field and frees the tail that `mapInc(v6)` still needs. So the cell can be made rc-0 at
the construct, but the naive elision strands the substructure — exactly the PROPOSAL's
**condition-3 hazard, now firing from the inc side.** This is the same
spurious-retention-pins-the-structure pattern as the borrow arc, one level up, and the
fix is genuinely subtle (not a blind inc-elision).

## Consequence for the tier (the re-scope)

- **Not a soundness bug in 2a-as-written:** condition 1 defers rc==0 to 2b's dynamic
  gate, so 2a would report a candidate and 2b would correctly decline (rc≠0 → malloc).
  No UAF.
- **But 2a-as-written is worthless:** it would find the headline mapInc/mapT pair, and
  2b would reuse **nothing** there (the cell isn't rc-0 at the construct). A correct
  analysis finding pairs 2b can't use.
- **The real unlock is upstream:** a borrow/ownership tier that makes the consumed cell
  **reach rc 0 at the construct** on the reconstruct shape. The fired evidence says the
  pin is the parent-holds-tail + construct-then-drop ordering, so the unlock is
  **either** the drop-then-construct reorder applied at the spine (free `C_i` before the
  child construct — which is tier 2b's reorder, suggesting 2a/2b may not cleanly
  separate after all), **or** an ownership change that proves the consumed spine
  uniquely-owned-and-dead-into-the-map so its per-cell drop reaches rc 0 — and that must
  carry condition-3's substructure guard (the surgical test shows the naive version
  UAFs).

## Recommendation

Re-scope before building 2a. The next tier is the one that makes the consumed cell
reach rc 0 at the construct (the pin-elimination / drop-reorder), with the
condition-3 recursive-walker guard built in from the start — **then** the pairing
analysis has live pairs to find. I did NOT proceed to injection code. Whether the
pin-elimination and the pairing/reuse can still split into report-only + reuse tiers,
or whether they co-require (the fired surgical UAF suggests the rc-0 unlock and the
substructure guard are entangled), is the scoping question to settle next.

Probes/fixtures: `talma_tier18/probe/` (the PAIR and NOPAIR shapes); the scaling,
drop-partition, and scrutinee-inc-elision measurements are reproducible from them with
the heaptrack + drop-site instruments. Source clean, no tier, no tag.
