# Finding — the reuse-fork probe (frame-limited vs owned-default rc-1)

**Probe, not a tier.** No frozen.clif, no tag, no self-host gate. Source stays
byte-identical to T16l. Deliverable: this finding (fired numbers + fork
recommendation) and the fixtures under `talma_tier16l/probe_reuse/`.

**Compiler under test:** `tier16l-frozen` (377eabf), verified byte-identical to
the tag (`frozen.clif` 570822 B = `git show tier16l-frozen:…/frozen.clif`). Probe
binary built from it via the assembler+cc path. Carries the full RC arc through
consume-side closure: arg-inc (T16d), borrow-inference + through-call fixpoint
(T16f/h), param-drop (T16i), drop-completion (T16k), borrow-tightening (T16l).

**Instruments (all runtime-fired; no source hand-tests):**
- `heaptrack.so` — the LD_PRELOAD malloc/free interposer from the prior probe
  (calibration unchanged). Reports `mallocs/frees/bytes_req/live_final/peak`.
- `rccount` (new, `/tmp/rccount.c`) — a runtime inc/dec counter. The emitted
  CLIF prelude is patched (`patch_rccount.py`) to call `talmaCountInc()` at the
  top of `talmaIncRc` and `talmaCountDec()` at the top of `talmaDecRc`. These are
  **CLIF-level (compiler-injected) call sites**, so they bypass the source-level
  self-cancel the arc warns about. Reports `inc=.. dec=..`.
- The **inc-elision experiment** (`elide_consT.py`, and the nodeL/nodeR analog):
  rewrites a borrow-accessor body from `load v0+off ; return_call talmaIncRc(v1)`
  to `load v0+off ; return v1` — i.e. simulates extending T16l's M2 call-site
  elision into the accessor body, at the CLIF level. The point is to *measure*
  what the inc is buying (UAF protection vs leak), against the live poison
  (0xAAAA fill) + rc-guard (dec-below-zero → `exit 134`) instruments, which are
  both active in every binary.

Soundness direction carried throughout: reuse / inc-elision is the **UAF-risk**
side (the inverse of a missing drop, which merely leaks). Every claim below is
fired against a runtime instrument; the auditor should re-fire, not trust.

---

## Headline

**On the rumil-shaped reconstruct workload, the construct side leaks — and the
leak is a single, sharply-localized, *same-frame* condition: a borrow-accessor
body-inc on the consumed cell's spine, which the scope-end drop cannot balance to
zero.** The reuse-eligibility question the fork hinges on comes back
**overwhelmingly same-frame**: the cell that leaks dies in the *same frame* as the
same-shape construct that would reuse it (`mapInc`'s `block1`:
`talmaDropLst(v1)` and the output `cons(...)` are the same basic block). I could
**not** construct a rumil-shaped reconstruct whose leaking cell is handed across a
frame boundary before death — every cross-frame handoff control I built is already
**flat** at T16l. **The cross-frame fraction that only owned-default rc-1 could
catch measures at ~0 on this shape.** Frame-limited reuse is sufficient for the
rumil shape; no convention flip is indicated by this measurement.

---

## 1. Allocation profile under T16l (firm, fired — heaptrack + rccount)

Workload: build a 50-node `Cons` list, `mapInc` it to a fresh same-length list,
discard both, ×1000 iters (`probe_borrowtighten/mapinc_churn_FLAT.talma`); and the
build→map→fold→discard variant (`reconstruct_churn_partial.talma`).

| fixture                       | mallocs | frees  | live_final | peak     | inc    | dec    | verdict |
|-------------------------------|---------|--------|------------|----------|--------|--------|---------|
| `fold_churn_FLAT` (consume)   | 102000  | 102000 | **0**      | 1616     | 102000 | 204000 | **flat** — consume closed ✓ |
| `mapinc_churn_FLAT` (reconstruct) | 102000 | 52000  | 1584000    | 1585648  | 101000 | 104000 | leaks **½** — exactly one list/iter |
| `reconstruct_churn_partial`   | 102000  | 52000  | 1584000    | 1585648  | 152000 | 155000 | leaks ½ (fold of `ys` adds incs, same heap) |

The consume side is closed (`fold_churn_FLAT` → `live_final=0`, confirming T16k/l).
**The leak is entirely construct-side**, and it is exactly **one list per
iteration**: `frees = mallocs/2`, `live_final` = 50 nodes × 32 B × 1000 ≈ 1.58 MB.
Scales linearly and lock-step (N-sweep at iters=1000):

| N (list len) | mallocs | frees | live_final |
|--------------|---------|-------|------------|
| 10  | 22000  | 12000  | 304000   |
| 50  | 102000 | 52000  | 1584000  |
| 100 | 202000 | 102000 | 3184000  |

`live_final` ≈ one N-node list per iter at every rung — **the *consumed* list
(`xs`) leaks; the freshly-built `ys` is fully reclaimed.** Throughput is linear
(iters 1k→100k: 0.00→0.25 s, no superlinear term). The axis is memory.

## 2. Which list leaks, and exactly why (firm, fired against emitted CLIF)

In `mapInc`'s recursive arm (`block1`, read from the emitted CLIF, **not** source):

```
block1:
    v5 = call consH(v1)           ; head
    v6 = call consT(v1)           ; tail  ← consT BODY does talmaIncRc(tail)
    v7 = call talmaDropLst(v1)    ; drop the consumed cell  (construct-then-drop)
    v9 = iadd v5, 1
    v10 = call mapInc(v6)         ; recurse on tail
    return_call cons(v9, v10)     ; build the fresh same-shape cell
```

Both drops fire (`loop` `block2`: `v8=talmaDropLst(v6)` drops `xs`,
`v9=talmaDropLst(v7)` drops `ys`). Yet `xs` leaks and `ys` doesn't. The pivot is
`consT`:

```
function %consT(i64):           function %consH(i64):
    v1 = load.i64 v0+16             v1 = load.i64 v0+8
    return_call talmaIncRc(v1)      return v1            ← head: no inc
```

`consT` (the **recursive-tail** accessor) bumps the tail cell's rc 1→2 on every
step. `talmaDropLst(v1)` then decs the *parent* 1→0 and frees it — but the tail it
just handed to the recursion is pinned at rc 2; when *its* drop comes it lands at
1, not 0, and `talmaDropLst` returns early without freeing. So the entire consumed
spine survives at rc 1. `ys` is built fresh (rc 1, no accessor ever incs it) and
its drop reaches 0 → freed. Hence **exactly half**.

This is the **same Condition B** the T16i probe named ("arg-inc / accessor-inc
over-count pins the consumed structure at rc 1"), now isolated to a *single*
accessor body (`consT`) rather than a whole-program escape classification —
T16f/h/l tightened everything *around* it, leaving this one body-inc as the
residue. It is **not** Condition A (tail-suppression): the drops are present and
fire; the dec just doesn't reach zero.

## 3. Same-frame vs cross-frame classification — the fork-deciding number

**The reuse pair is same-frame.** In `mapInc` `block1` the death of the consumed
cell (`talmaDropLst(v1)`, the cell freed when rc reaches 0) and the same-shape
construct that would reuse it (`cons(v9, v10)`) are in the **same basic block of
the same frame**. Frame-limited (Morphic-branch) reuse — "reuse a cell within the
frame that owns its death" — is *exactly* shaped for this pair: detect owned-dead
(`v1` after its last read) + same-shape forward construct (`cons`), reorder, build
into the freed cell. The tree shape (`probe_reuse/maptree_reconstruct.talma`,
`mapT` `block2`) is identical: `nodeL`/`nodeR` accessor-inc → `talmaDropLst(v1)` →
`node(mapT l, mapT r)`, all same-frame.

**The cross-frame fraction measures ~0 — every cross-frame handoff I could build
is already flat.** `probe_reuse/crossframe_handoff.talma` deliberately kills the
consumed list *inside a callee's frames* (`sumList xs` fully folds `xs` to a
scalar; `xs` dies across the recursion's frame boundary) and then builds a fresh
same-shape list in the caller frame afterward:

```
crossframe_handoff: mallocs=102000 frees=102000 live_final=0 peak=1616   ← FLAT
```

It does not leak — so there is **nothing for owned-default rc-1 to catch here that
frame-limited reuse misses.** The reason is structural and general: a value handed
*across* a frame boundary and consumed there is either (a) fully folded to a
non-heap scalar (no reuse candidate survives — the `sumList` case, flat), or (b)
returned as a fresh structure (a *new* allocation owned by the receiving frame,
whose reuse pair is again same-frame in *that* frame). The rumil reconstruct shape
— `(cons (f h) (recur t))`, `(node (recur l) (recur r))` — builds the replacement
**in the same frame** as the consume, because that is what "reconstruct" *is*: the
construct and the deconstruct are the same expression. I could not exhibit a
reconstruct whose leaking cell's death is cross-frame.

**Per-site classification (fired against emitted CLIF, not reasoned from source):**

| site | death frame | reuse-construct frame | eligibility |
|------|-------------|----------------------|-------------|
| `mapInc` cons-tail (`consT` spine) | `mapInc` block1 (`talmaDropLst v1`) | `mapInc` block1 (`cons`) | **same-frame** |
| `mapT` node-children (`nodeL/R` spine) | `mapT` block2 (`talmaDropLst v1`) | `mapT` block2 (`node`) | **same-frame** |
| `crossframe_handoff` `xs`→`sumList` | callee frames | (folds to scalar; no construct) | n/a — **already flat** |

**Ratio: same-frame reuse pairs = all of them; cross-frame-only = 0/3.**

## 4. Genuine-ownership floor (firm, fired — elision + rccount + poison/guard)

The decisive experiment: extend M2-style elision into the `consT` accessor body
(CLIF-level rewrite, poison + rc-guard live), re-measure heap, correctness, and
remaining incs.

```
mapinc baseline (consT inc present):  frees=52000/102000  live_final=1584000  inc=101000 dec=104000  exit=247
mapinc consT-inc ELIDED:              frees=102000/102000 live_final=0  peak=3232  inc=51000 dec=153000  exit=247
```

**Eliding the single `consT` body-inc takes the reconstruct workload fully flat
(live_final=0, frees=mallocs, peak ≈ 2 transient lists) with correctness preserved
— exit 247 matches baseline, and neither poison nor the rc-guard fired.** The
remaining `inc=51000` is `mapInc`'s own entry-inc (`v1=talmaIncRc(v0)`, 51
calls/iter × 1000) — the borrow-producer-returns-owned contract entry, balanced by
its own drops. The tree case reproduces exactly: eliding `nodeL`+`nodeR` body-incs
→ `maptree_reconstruct` goes `frees=254000/254000 live_final=0`, exit 145 = baseline,
no trap.

So the **genuine-ownership floor on this workload is essentially zero residual that
matters at runtime is removable-by-frame-analysis**: the entire runtime leak is one
class of conservative inc (the recursive-tail accessor body-inc), and it is
removable *on the reconstruct path* without any UAF. The inc is **not** inherent
construction/donation — `cons`/`node` already set rc=1 on the fresh cell; the
leaking inc is pure conservatism about the *consumed* cell.

## 5. The inc is load-bearing in general — so the fix is call-site-specific, not a body elision (firm, fired — the soundness counter-probe)

Critical guard against over-reading §4: `consT`'s inc is **not dead weight**. When
the tail is genuinely aliased — bound and used *alongside* a still-live parent —
the inc is what keeps the shared spine alive. `probe_reuse/` alias control
(`/tmp/alias_consT.talma`: `t = tl xs`, then `sumList xs` **and** `sumList t`,
sharing spine):

```
alias, consT inc PRESENT:  frees=51000/51000 live_final=0  exit=40   ← correct, flat
alias, consT inc ELIDED:   exit=134 (rc-guard: dec-below-zero), crashed iteration 1
```

**Eliding the inc universally is a use-after-free** (the rc-guard caught the
dec-below-zero, exit 134, on the very first iteration). This proves the inc is
load-bearing on the alias path and **must not** be removed from the accessor body.
The frame-limited-reuse fix is therefore necessarily **call-site / data-flow
specific**: elide (or fuse-into-reuse) the inc only where the consumed cell is
provably dead-after-this-read on the forward path (the reconstruct pattern), and
keep it where the value is retained (the alias pattern). This is precisely the
shape of T16l's M2 (call-site elision keyed on borrow-fixpoint state), extended one
notch to cover the recursive-tail-into-same-shape-construct case — and precisely
what frame-limited reuse already needs to detect (owned-dead + same-shape forward
construct). It is **not** a convention question.

## 6. Re-verification of the prior structural claims (owed by the prompt)

- **construct-then-drop confirmed against frozen T16l source.** `wrapScopeEndDrop`
  (compiler.talma:4328) is `(tLet __t body (tLet _ dropCall __t))` — body (which
  contains the construct) is bound *first*, the drop runs *after*. So reuse remains
  a **fusion** (detect owned-dead + same-shape construct on a forward path,
  reorder, build into the freed cell), not an rc-1 check at the construction site.
  The T16J pre-flight finding holds; not re-derived, re-verified.
- **static ≠ runtime confirmed.** The static accessor-body incs (the prompt's
  ~18 `tLetVal`/`fnSigRet` bodies) persist regardless of call-site elision (no
  DCE), but on the reconstruct path the runtime inc traffic that *leaks* is the
  single `consT`/`nodeL`/`nodeR` spine-inc class. The static count is moot; the
  runtime floor is what §4 measured.

## 7. Recommendation on the fork

The fork (DESIGN.md §1.6): on a rumil-shaped construction workload, is the reusable
churn **same-frame build-then-discard** (frame-limited reuse suffices, no
convention change) or **cross-frame ownership handoff** (owned-default rc-1
needed)?

**The measurement lands decisively on same-frame.** Fired:
1. The reconstruct leak is one localized same-frame condition (a recursive-tail
   accessor body-inc), §2–3.
2. Eliding it on the reconstruct path takes the workload fully flat with
   correctness preserved (no UAF), §4 — so the construct half is reachable *within
   the built borrow-default convention*.
3. Every cross-frame handoff control is already flat; the cross-frame-only
   fraction is ~0, §3 — owned-default rc-1 would catch nothing here that
   frame-limited reuse misses.
4. The inc is load-bearing on the alias path (§5), so the fix is a call-site /
   data-flow-keyed fusion (the natural T16L-M2 lineage), **not** a convention flip.

**Recommendation: frame-limited (Morphic-branch) reuse is sufficient for the rumil
shape, and the next real tier is a same-frame drop-then-construct *fusion* keyed on
the borrow-fixpoint's owned-dead state — the cool, semi-novel place (borrow-default
+ annotation-free inference + frame-limited reuse).** This probe surfaces **no**
evidence that owned-default has to be weighed for the rumil shape; the convention's
central decision is again vindicated, not pressured. The §1.6 destination call
remains the user's; I recommend it be made on this evidence.

---

## 8. Firm vs extrapolated

- **Firm (fired, multi-rung, instrumented):** consume side closed at T16l
  (`fold_churn_FLAT` live_final=0). Reconstruct leaks exactly one structure per
  iter, linearly, on both list and tree shapes. The leak is the recursive-tail
  accessor body-inc (`consT`/`nodeL`/`nodeR`), isolated in emitted CLIF. Eliding it
  on the reconstruct path → fully flat + correct (no poison/guard trap). Eliding it
  universally → UAF (rc-guard exit 134 on the alias control). The reuse pair is
  same-frame in every reconstruct shape built; every cross-frame handoff control is
  already flat.
- **Strong but not proof:** "every rumil-shaped reconstruct reuse pair is
  same-frame." The argument is structural (reconstruct = construct-where-you-
  deconstruct, same expression → same frame) and I could not build a counterexample
  whose leaking cell dies cross-frame — but I did not *prove* none exists. The
  burden is on exhibiting a cross-frame reconstruct that leaks. A genuinely
  combinator-heavy parser-node build (closures/GADTs) is beyond the current tier
  surface and is the honest place such a counterexample could still hide.
- **Explicitly deferred / out of scope:** monomorphic, bounded depth (depth-6 tree
  / 50-node list). The polymorphic-scaling question (real `Parser[E,A]` over
  generics/GADTs) is **not** answered here — it awaits those tiers. The
  fusion-tier *design* (how to detect owned-dead + same-shape forward construct in
  crwTerm, how to reorder past construct-then-drop) is not attempted; this probe
  measures the fork number, it does not scope the tier.

## Fixtures (compile clean through tier16l-frozen; source byte-identical to T16l)

- `probe_borrowtighten/mapinc_churn_FLAT.talma` — list reconstruct; leaks ½ (the
  headline). `reconstruct_churn_partial.talma` — build→map→fold→discard.
  `fold_churn_FLAT.talma` — pure consume, flat (consume-closed control).
- `probe_reuse/maptree_reconstruct.talma` — two-child (tree) reconstruct; same
  mechanism, leaks. `foldtree_FLAT.talma` — tree pure-fold (accessor-inc shows up
  even on consume for the un-elided tree tail). `crossframe_handoff.talma` —
  cross-frame consume control; **flat** (the fork's null result).
- Instruments (not committed to source tree; reproducible): `/tmp/rccount.c`
  (inc/dec counter), `/tmp/patch_rccount.py` (prelude patcher), `/tmp/elide_consT.py`
  (accessor-inc elision), `talma_probe_churn/instrument/heaptrack.c`.

No frozen tier, tag, or design doc was modified. Route to the auditor; the auditor
frames the §1.6 fork decision for the user.
