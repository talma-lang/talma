# T18 reuse — transmute scoping probe (the three owed items + the gate-substrate crux)

**Probe, fired, before scoping the PROPOSAL.** Confirms the four items owed after the
parent-interaction was settled. Headline: the recursive-result ordering and the
tree/multi-field shape are sound (SSA-guaranteed, fired); the same-shape constraint is
real and size-grounded; **and the gate-substrate crux resolves to "needs a new third
ownership class" — not exactly T17's existing machinery, but built ON it.** That sizes
the tier: not a small rider, a borrow-inference-sized ownership-class addition. Source
byte-identical to T17; no injection code; compiler under test `tier17-frozen` (9cb7c8b).

## 1. Recursive-result ordering — SSA-guaranteed, not luck (fired)

Transmuting `mapInc` Cons arm:
```
v6  = load v0+16        ; read tail POINTER into SSA value v6
v10 = call mapInc(v6)   ; recursion consumes the VALUE v6
store v10, v0+16        ; clobber the tail SLOT
```
Once `v6` holds the pointer, the slot `v0+16` can be clobbered freely — `v6` is an
SSA/register copy, independent of the memory slot. The read MATERIALIZES the pointer
before any store, so "borrow completes before slot-store" is structurally guaranteed by
SSA, not emit-order luck. No aliasing: in an acyclic list `v0` is unreachable from
`v6`. Fired: reconstruct churn flat (51000/51000, live_final=0), exit matches baseline.

## 2. Tree / multi-field shape — both children read out before either store (fired)

Node layout `[rc|tag|left@+8|right@+16]` (same 32-byte cell). Transmuting `mapT`:
```
v11 = load v0+8         ; left  pointer
v12 = load v0+16        ; right pointer
v14 = call mapT(v11)    ; recurse left
v15 = call mapT(v12)    ; recurse right
store v14, v0+8         ; clobber left slot
store v15, v0+16        ; clobber right slot
return v0
```
Both child pointers (v11, v12) are materialized into SSA before either recursion and
before either store — the multi-field ordering is the same SSA guarantee, generalized.
Fired: maptree churn `mallocs 254000 → 127000` (map allocates ZERO), flat
(live_final=0, peak 7104→3552), exit 145 matching baseline. The Leaf arm transmutes the
value slot in place; both arms `return v0`.

## 3. Same-shape constraint — real, size-grounded (fired)

Transmute repurposes the input cell AS the output cell, so input-variant and
output-variant must be the SAME SIZE CLASS. Fired sizes: `Leaf` = 24 bytes (1 field),
`Node` = 32 bytes (2 fields). A Leaf→Node transmute would write past the 24-byte cell
(overflow / heap corruption). The safe constraint is **same `(tNp,tNl)` / same size
class** — exactly what `minArityOf` already computes (the poison-size machinery). In
`mapInc`/`mapT` the constraint holds by construction (Cons→Cons, Node→Node, Leaf→Leaf —
structure-preserving maps). A shape-CHANGING map (filter to a different ctor, a
cons→leaf transform) must NOT transmute — gate it on same-size-class.

## 4. The gate-substrate crux — a NEW third ownership class (the design-sizing answer)

**Question:** is (input dead-into-map ∧ consumed-into-output) exactly T17's
borrowEnv/escape machinery, or new analysis? **Fired answer: the existing fixpoint has
exactly TWO param classes, and transmute is a THIRD it does not model.**

The existing two (fired against `idList`, a return-the-param function, and `mapInc`):

| class | call-site arg-inc | callee | caller's arg-drop | result |
|---|---|---|---|---|
| **borrow** (mapInc today) | none | borrows param, builds FRESH result | caller drops arg | fresh structure |
| **owned-escaping** (idList) | arg-inc (rc→2) | returns param ref | not separately dropped (inc balanced it) | a NEW owned ref to the param |

- mapInc is **borrow-classified** (fired: no arg-inc at the call site; `paramEscapesFix`
  returns 0 because `xs` is read via accessors and the result is built by `cons`, not
  `xs` itself). The caller drops BOTH `xs` and `ys` as two independent structures —
  which is exactly why transmute (making them the same cells) double-frees (fired:
  exit 135).
- owned-escaping arg-INCs (fired: `idList`'s caller emits `talmaIncRc(xs)` before the
  call). Transmute must NOT inc (it keeps rc=1 and reuses the cell); an arg-inc there
  would over-count.

**The working transmute (fired) is neither:** no arg-inc (rc stays 1), caller's
arg-drop SUPPRESSED, and the result IS the arg (same cells). That is a third
relationship — **consumed-in-place / ownership-transferred-to-result** — that the
current borrow/owned dichotomy does not express.

**What this means for tier size.** The SUBSTRATE is reused: `paramEscapesFix` /
`calleeParamEscapes` is the per-function ownership-summary fixpoint that already
classifies params and propagates to call sites; `minArityOf` gives the size class; T17's
F2 already suppresses a drop on ownership transfer (the same *shape* GATE-B needs at the
call site). But the tier must ADD:
- **GATE-A (callee):** detect "param consumed-and-rebuilt-same-shape as the result" — the
  transmute opportunity — and emit the in-place transmute (overwrite fields, return the
  cell) instead of build-fresh. This is a new analysis+rewrite, sibling to T17's
  reconstruct elision (it consumes the same borrow/last-use information).
- **A third param classification** threaded through the fixpoint: "consume-transfer"
  (distinct from borrow and owned-escaping), so call sites of a transmuting function
  (i) do NOT arg-inc and (ii) SUPPRESS the arg's drop (the result carries the cells) and
  (iii) require the arg dead-after-call (no read-after — fired danger: a read-after
  transmute corrupts / exit 135).

So: **not a small rider on T17, and not "free" from existing machinery — a
borrow-inference-sized tier that adds a third ownership class.** The fixpoint, drop-
suppression, and size-class substrate are all there; the new work is the consume-
transfer classification + the in-place transmute emit + its propagation to call sites.
That matches the T16J pre-flight's "borrow-inference-sized, not param-drop-sized"
estimate — but the mechanism is **static in-place transmute** (static uniqueness,
mutate unconditionally, no token, no dynamic rc-gate). [ATTRIBUTION CORRECTED post-probe,
see PROPOSAL §0: in-place reuse is **Perceus/Lorenzen**, NOT "Morphic" — Morphic is the
inc-elision half and did not implement reuse. The blueprint is Lorenzen & Leijen,
"Reference Counting with Frame Limited Reuse," ICFP 2022; ours is the static-gate,
borrow-default-adapted variant of his frame-limited reuse.]

## 5. Soundness boundaries fired (the gate must enforce)

- **Double-free** (drop-both): exit 135 — excluded by suppressing the caller's arg-drop.
- **Stale-read / shared-input**: a read-after-map (`sumList xs` after `mapInc xs`)
  wrongly transmuted → exit 135 / wrong answer — excluded by the dead-into-map
  requirement (GATE-B(iii)).
- **Size overflow**: Leaf→Node would overflow — excluded by same-size-class (§3).
- **Substructure strand**: dissolved by the mechanism — the cell never dies (no rc-0, no
  recursive free-walk), so the prior condition-3 hazard does not arise; the fields are
  read out (SSA) before being overwritten (§1, §2).

Conservative default: where consume-transfer is not proven (param borrowed-and-kept,
read-after, shape-change, indirect/unknown callee), emit the existing build-fresh path —
sound, = T17 behavior.

## Recommendation

Scope reuse as ONE tier: **intercept-and-transmute (static frame-limited reuse, the
Perceus/Lorenzen lineage — see PROPOSAL §0)**, adding a
**third "consume-transfer" param classification** to the fixpoint plus the in-place
transmute emit. The gate is (input dead-into-map ∧ consumed-into-output), which is NOT
exactly the existing borrow/owned machinery but is built on the same fixpoint +
drop-suppression + size-class substrate. Tier size: borrow-inference-sized (the new
classification and its call-site propagation are the bulk), NOT a small rider. All four
owed items fired clean; the design crux is settled. Ready to stage the PROPOSAL on this
basis. Held at the probe per instruction — no tier scoped yet, no injection code, no tag.

Fixtures/measurements reproducible from `talma_tier18/probe/` with the heaptrack
instrument; the transmute CLIF-builds (mapInc, mapT) and the idList / shared-input
danger fixtures are the fired evidence for §4-5.
