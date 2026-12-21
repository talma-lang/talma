# T18 proposal — reuse: intercept-and-transmute (static frame-limited reuse)

**Workspace number:** `talma_tier18` (next free; numbering cosmetic per DESIGN §13).
T16M stays reserved for the deferred site-1 over-inc. This is the **reuse** tier — ONE
tier (the 2a/2b split collapsed; see §1), the "fast immutable construction" pillar of
the rumil destination test (DESIGN.md §1.6).

**Class:** §4.2 runtime-semantics (fixed-point necessary but not sufficient;
memory-behaviour smoke test required; 2× budget). **PROPOSAL-first** — staged for the
substrate audit BEFORE any injection code. The auditor re-fires every soundness claim
against runtime instruments; source-level hand-tests are invalid (drop/inc self-cancels
via arg-inc), per `[[feedback-verify-inc-before-drop]]`.

**Compiler under test / baseline:** `tier17-frozen` (9cb7c8b), verified byte-identical
to the tag. All claims below fired against a probe binary built from it (heaptrack
interposer + hand-built transmute CLIF-edits; the auditor re-fires).

---

## 0. Lineage and the novel claim (attribution, fired against the literature)

Per `[[reference-rc-reuse-lineage]]`, corrected against the primary papers:

- **In-place reuse is Perceus / Ullrich–de Moura / Lorenzen — NOT Morphic.** Morphic
  (Brandon et al., OOPSLA 2026) is the inc/dec-ELISION half and *explicitly did not
  implement reuse* (its baseline is "Perceus minus reuse"). Talma's T16f–T17 borrow
  inference is the Morphic-shaped elision half; **this tier is the Perceus/Lorenzen
  reuse half.** "Morphic" is kept for the elision lineage only.
- **Blueprint: Lorenzen & Leijen, "Reference Counting with Frame Limited Reuse," ICFP
  2022.** Their `map` rewrite is
  `Cons(x,xx) → dup(x); dup(xx); r = dropru(xs); Cons@r(f(x), map(xx,f))`:
  (a) **dup the fields out before the drop** (their substructure-safety); (b) `dropru`
  is a **dynamic** runtime unique-check returning the address iff rc==1 (else NULL →
  malloc); (c) drop-specialization inlines `dropru` away when uniqueness is statically
  known; (d) **"frame-limited" = peak ≤ constant × stack-frame-depth**, the published
  safety guarantee. Red-black `Node@r` (19% faster than hand-optimized mutation) is the
  multi-field precedent for our `mapT`.
- **Talma's variant, and the novel bit:** we do the **static-unconditional** case
  directly — reuse gated on a *compile-time* dead-into-map proof, no `dropru`, no
  runtime rc==1 check, no token (Lorenzen's specialized fast path, reached by static
  proof rather than by specializing-away a dynamic check). And we do it on a
  **borrow-default** substrate (Lorenzen is owned-default). **Static reuse on
  borrow-default = the genuinely novel combination** (the trifecta: borrow-default +
  annotation-free elision + static reuse). We frame this tier as **the
  borrow-default-adapted, static variant of Lorenzen's frame-limited reuse**, and cite
  frame-limited (peak ≤ const × depth) as the soundness frame.

---

## 1. Why ONE tier (the 2a/2b split collapsed — fired)

The pre-flight split (2a pairing report-only, 2b reorder+token) collapsed under fire
(`PINNING_PROBE_FINDING.md`, `TRANSMUTE_PARENT_PROBE.md`): on the reconstruct shape the
consumed cell does **not** reach rc 0 at the construct (peak = 2N+1 cells, all
consumed-cell drops early-return at rc>0 — the input is held whole through the map). To
make it rc-0 you must unpin it, but the instant it hits rc 0 the recursive `talmaDropLst`
frees the tail the recursion still needs (fired: exit 134/135). The only coherent
resolution is the reuse itself — **intercept-and-transmute**: don't free the cell,
**repurpose it in place**. "Make it rc-0" and "guard the substructure" become the same
action, so a report-only analysis that unlocks rc-0 would already be the reuse. They
co-require → one tier.

**The mechanism is also simpler than the pre-flight assumed:** no `dropru` token, no
dynamic rc-gate, no `return_call`-crossing reorder. The cell never dies; we overwrite
its fields and return it.

---

## 2. The mechanism — intercept-and-transmute (fired, hand-built)

Cell layout (payload pointer `p`): `p-8`=rc, `p+0`=tag, `p+8`/`p+16`/… = fields.
Transmuting `mapInc`'s Cons arm (fired CLIF, the build-fresh `cons` replaced):

```
v5  = load v0+8         ; head — borrow out (SSA-materialize)
v6  = load v0+16        ; tail — borrow out (SSA-materialize)
v9  = iadd v5, 1        ; new head value
v10 = call mapInc(v6)   ; recurse on the tail VALUE v6
store v9,  v0+8         ; overwrite head IN PLACE
store v10, v0+16        ; overwrite tail-slot IN PLACE
return v0               ; SAME cell, repurposed; rc untouched (stays 1)
```

The Nil arm returns the input nil cell in place. **The cell never reaches rc 0** — no
recursive free-walk, no malloc. This is Lorenzen's `Cons@r` with `r` proven statically
(no `dropru`).

**Fired (the win):**
- `mapInc` reconstruct churn: mallocs **102000 → 51000** (the map allocates ZERO; only
  `buildLA` allocates), flat (live_final=0, peak = one list), exit matches baseline.
- `mapT` tree (two child slots): mallocs **254000 → 127000**, flat, exit matches.

**Substructure safety — the SSA-materialize route (our static analogue of Lorenzen's
dup-before-drop):** the fields are read into SSA values (`v5`,`v6` / `v11`,`v12`) BEFORE
any slot is overwritten. Once `v6` holds the tail pointer it is independent of the slot
`v0+16`, so the recursion `mapInc(v6)` is unaffected by the later `store …, v0+16`. This
is **structurally guaranteed by SSA, not emit-order luck** (fired §1 of the scoping
probe). Multi-field generalizes: both children materialized before either store
(fired, mapT). Where Lorenzen `dup`s the fields (a dynamic inc) to keep them alive past
`dropru`, we borrow-extract them (no inc) and never drop the cell — the cell's identity
becomes the result, so its fields are simply rewritten.

---

## 3. The gate — a NEW third ownership class (the design crux, fired)

The existing fixpoint (`borrowSigFind`/`bsMask`/`calleeParamEscapes`) has exactly TWO
param classes, neither of which models transmute (fired against `idList` and `mapInc`):

| class | call-site arg-inc | caller's arg-drop | result is |
|---|---|---|---|
| **borrow** (`mapInc` today) | none | caller drops arg | a FRESH structure |
| **owned-escaping** (`idList`) | arg-inc (rc→2) | not separately dropped | a NEW owned ref to the arg |
| **consume-transfer** (NEW — transmute) | none | **SUPPRESSED** | the arg ITSELF (same cells, rc=1) |

`mapInc` is borrow-classified (fired: no arg-inc; the caller drops BOTH `xs` and `ys` as
two structures — which is *why* transmute double-frees without the new class: exit 135).
Owned-escaping arg-incs (fired: `idList`'s caller emits `talmaIncRc`) — transmute must
NOT inc (it keeps rc=1). The working transmute (fired) is **neither**: no arg-inc,
caller's arg-drop suppressed, result IS the arg. That is the third class.

**The two-part gate (both fired as load-bearing boundaries):**

- **GATE-A (callee-internal): the param is consumed-and-rebuilt-same-shape.** The
  function's result is a same-`(tNp,tNl)` / same-size-class construct whose fields are
  the (borrow-extracted, then transformed) fields of the param, and the param is not
  otherwise retained. This is the transmute opportunity — sibling to T17's reconstruct
  elision, consuming the same borrow/last-use information. Where it holds, emit the
  in-place transmute (overwrite fields, return the cell) instead of build-fresh, and
  classify the param **consume-transfer**.
  - **Same-shape/size-class is mandatory** (fired): `Leaf`=24 B (1 field), `Node`=32 B
    (2 fields); a Leaf→Node transmute overflows the cell. Gate on same size class —
    `minArityOf` already computes it. Structure-preserving maps satisfy it by
    construction; shape-changing maps must build fresh.
- **GATE-B (call-site propagation): the consume-transfer class drives the caller.** At a
  call to a consume-transfer function, the fixpoint/crwTerm must (i) NOT arg-inc the
  argument; (ii) **SUPPRESS the caller's drop of the argument** (its ownership transfers
  into the result — the result's own drop reclaims the cells; this is the T17-F2
  drop-suppression shape, one level out at the call site); (iii) require the argument
  **dead after the call** (no read-after).
  - **Dead-after-call is mandatory** (fired): a read-after (`(let ys (mapInc xs) … (sumList
    xs) …)`) wrongly transmuted corrupts (the cells were mutated) → exit 135 / wrong
    answer. Where the argument is read after the call, do NOT transmute (build fresh).

**Substrate reused vs new (the tier-size answer):** REUSED — `paramEscapesFix` /
`calleeParamEscapes` (the per-function ownership-summary fixpoint and its call-site
propagation), `minArityOf` (size class), T17's F2 drop-suppression (the GATE-B(ii)
shape). NEW — the consume-transfer classification itself (a third state in the signature
summary, distinct from the borrow/escape bit), GATE-A's detection + the in-place
transmute emit, and GATE-B's call-site consequences (no-inc + drop-suppress + dead-after
requirement). **Tier size: borrow-inference-sized** (the new classification and its
propagation are the bulk), matching the T16J pre-flight estimate — NOT a small rider on
T17.

---

## 4. Soundness — the frame-limited guarantee and the fired boundaries

Cite **frame-limited reuse** (Lorenzen, peak ≤ constant × stack-frame-depth) as the
soundness frame: the transmute reuses exactly one cell per consumed cell at the same
stack depth, so peak memory is bounded by the structure's own size — fired (peak = one
list / one tree, flat). Our static gate must establish what Lorenzen's runtime `dropru`
establishes dynamically: that the cell is uniquely owned at the reuse point.

Every soundness boundary fired (the gate must enforce each; gate-dropped → the
instrument fires):
- **Double-free** (caller drops both arg and result): exit 135 — excluded by GATE-B(ii)
  (suppress the arg's drop).
- **Stale-read / shared input** (arg read after the map): exit 135 / wrong answer —
  excluded by GATE-B(iii) (dead-after-call).
- **Size overflow** (Leaf→Node): heap corruption — excluded by GATE-A same-size-class.
- **Substructure strand** (the prior condition-3 hazard): DISSOLVED by the mechanism —
  the cell never dies, so no recursive free-walk; fields are SSA-materialized before
  being overwritten (§2).

Conservative default: where consume-transfer is not proven (param borrowed-and-kept,
read-after, shape-change, indirect/unknown callee, aliased), emit the existing
build-fresh path — sound, byte-identical to T17 behaviour. Conservative-to-no-transmute
throughout.

---

## 5. Freeze bar (§4.2 — measured, two-arm, UAF-instrument on the reuse)

- **Arm A (the win, measured):** the reconstruct shapes go to **zero map-allocations** —
  `mapInc` 102000→51000 mallocs, `mapT` 254000→127000, both flat (live_final=0, peak =
  one structure). Report mallocs before/after (the "fast" evidence). This is the
  allocation win on top of T17's memory-flat.
- **Arm B (sound, UAF-instrument fired on the reuse itself):**
  - The shared-input / read-after control (`sumList xs` after `mapInc xs`) must stay
    correct — transmute must NOT fire there (GATE-B(iii)); fired gate-dropped → exit 135.
  - The double-drop control: caller must drop the result ONCE (GATE-B(ii)); fired
    gate-dropped → exit 135.
  - A shape-change control (map to a different ctor/size) must build fresh (GATE-A).
- **Self-host strong fixed point** — the airtight-gate signal. The compiler's own
  rewrites are borrow-and-keep (not consume-transfer), so transmute should fire on
  little/none of the self-compile (vacuous-on-self like reuse always is — the win is on
  the constructed rumil program). A wrong consume-transfer classification that
  transmuted a borrowed-and-kept param would break self-compile (the live boundary).
- **All standing gates green** (check-step.sh: sharing, MT-2, dead-path, arg-inc, borrow,
  fixpoint, param-drop, T16k 18a/b/c, T17 19a/b/c/d).
- **`RC_INJECTION_ENUMERATION.md` §10** — the consume-transfer class, GATE-A/GATE-B, the
  same-size-class rule, the SSA-materialize substructure-safety (our static analogue of
  Lorenzen's dup-before-drop), the frame-limited frame, and the conservative default.

## 6. Scope boundaries

- **One tier = intercept-and-transmute** (consume-transfer classification + in-place
  transmute emit + call-site propagation). NOT site-1 over-inc (T16M). NOT
  cross-size-class reuse (R-r-wide / slab). NOT a dynamic `dropru` path (we do the static
  case; a dynamic fallback for not-statically-unique cases is a possible *later* tier,
  explicitly out of scope here). NOT the polymorphic/GADT re-probe (after generics — this
  tier is monomorphic/bounded, as the probes were).
- Conservative-to-no-transmute: an unproven consume-transfer, a read-after, a
  shape-change, an indirect callee → build fresh (sound, self-hosts, = T17).

## 7. Firm vs extrapolated

- **Firm (fired):** the transmute mechanism on `mapInc` (102000→51000) and `mapT`
  (254000→127000), flat and exit-matching; the SSA-materialize ordering (structural);
  the same-size-class necessity (Leaf 24 vs Node 32); the three-class analysis (borrow /
  owned-escaping / consume-transfer, the first two fired against mapInc/idList); all
  soundness boundaries (double-free, stale-read, overflow → exit 135 / corruption when
  the gate is dropped). All via hand-built CLIF transmutes.
- **Strong but owed at freeze (built, not hand-CLIF):** that the compiler-generated
  consume-transfer classification + transmute emit reproduces these numbers and
  self-hosts; that GATE-A/B are exactly the predicates above with no missed boundary.
- **Deferred:** the dynamic-`dropru` fallback (not-statically-unique reuse); site-1;
  cross-size-class; polymorphic re-probe.

Route back for the substrate audit before injection code. The thing to get right is the
**consume-transfer classification and its two-part gate (GATE-A callee-detection,
GATE-B call-site no-inc + drop-suppress + dead-after)** — the third ownership class is
the design crux, and the fired boundaries (double-free, stale-read, overflow) are the
lines it must hold.
