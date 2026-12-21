# Probe finding — does borrow-default RC keep immutable-node churn flat-and-fast?

**Probe, not a tier.** No frozen.clif, no tag, no self-hosting gate. The
deliverable is this finding (numbers + local-reasonability characterization +
recommendation) and the fixtures under `talma_probe_churn/`.

**Compiler under test:** `tier16i-frozen` (96a07b5), the latest frozen tier —
verified byte-identical to the tag (`frozen.clif` = 544747 bytes,
`git show tier16i-frozen:talma_tier16i/frozen.clif | cmp` matches). The probe
binary was built from it via the assembler+cc path. Carries the full RC arc:
arg-inc (T16d), borrow-inference (T16f), the borrow-through-a-call fixpoint
(T16h), and param-drop (T16i).

**Instrument:** an `LD_PRELOAD` malloc/free interposer
(`instrument/heaptrack.c`). Talma's RC runtime allocates every `data` node via
libc `malloc` (`emitTuple`) and frees via `talmaFree → free`, so interposing
those two calls gives an exact, compiler-untouched view of live heap. It reports
`mallocs / frees / bytes_req / live_final / peak`. Calibrated against a known
drop-firing program (`pd_fires2` → 1 malloc, 1 free, live_final=0) so a `frees=0`
result is real, not a blind spot. The shim adds no heap of its own (dlsym
bootstrap uses a static arena; its 16-byte size header is excluded from counts).

---

## Headline finding

**On the realistic immutable-list churn workload, borrow-default RC at T16i does
NOT keep memory flat — it leaks every node, and live heap grows linearly and
unboundedly with iteration count.** At the same time, **a single-allocation node
with no heap fields, bound in a non-tail position and read only through borrowing
accessors, reclaims promptly and stays perfectly flat** across a 1000× scale
range. So the answer is *conditional*, and the conditions are structural and
legible — not "borrow-default is fundamentally leaky" and not "borrow-default is
systems-grade for churn." Both over-claims are wrong; the measured truth is in
between and the boundary is sharp.

---

## 1. Throughput — linear, no superlinearity (firm, measured)

`bench/churn_list.talma`: each iteration builds an N-node `Cons` list, `mapInc`s
it to a fresh same-length list (the old becomes dead), `sumList`-folds the result
to a scalar, accumulates. N=100, ITERS swept:

| ITERS   | N   | wall (s) | live_final (B) | peak (B)   | maxRSS (KB) |
|---------|-----|----------|----------------|------------|-------------|
| 1 000   | 100 | 0.0063   | 6 432 000      | 6 432 000  | 10 860      |
| 10 000  | 100 | 0.0568   | 64 320 000     | 64 320 000 | 95 080      |
| 100 000 | 100 | 0.567    | 643 200 000    | 643 200 000| 943 720     |
| 1 000 000 | 100 | 5.72   | (≈6.4 GB)      | (≈6.4 GB)  | 9 438 056   |

Wall time is **linear in work** (10× iterations → ≈10× time; no superlinear
term). Throughput per se is fine. The problem is entirely on the memory axis.

## 2. Memory — the load-bearing axis: linear unbounded growth (firm, measured)

`live_final == peak == bytes_req` and `frees = 0` at every rung: **nothing is
ever reclaimed during the run.** Live heap grows in lock-step with iteration
count (≈6.43 KB per iteration at N=100 — exactly the two N-node lists each
iteration allocates). 1M iterations reaches ≈9.4 GB RSS. This is bloat, not flat.
There is no steady state; the only bound is physical memory.

This is the GC-free-systems-grade question answered concretely for this shape:
**on the map/fold-over-immutable-list pattern, T16i borrow-default RC is not
memory-bounded.**

## 3. But flat-and-fast IS achievable on this scheme (firm, measured — the control)

`bench/box_flat_control.talma`: a churn loop allocating one `Box` (a
single-allocation node, no heap fields) per iteration, reading it through the
borrowing accessor `mkX`, bound so the binding sits in a **non-tail (inTail=0)**
position. Swept 10K→10M iterations:

| ITERS      | wall (s) | live_final (B) | peak (B) |
|------------|----------|----------------|----------|
| 10 000     | 0.0009   | 0              | 24       |
| 100 000    | 0.0026   | 0              | 24       |
| 1 000 000  | 0.0177   | 0              | 24       |
| 10 000 000 | 0.171    | 0              | 24       |

**Peak stays at 24 bytes — one node — across a 1000× range. live_final=0. Time
linear.** This is flat-and-fast, GC-free, bounded. So borrow-default RC *reaches*
systems-grade for churn; the list workload's leak is a specific structural
failure, not a property of the convention. This control is what keeps the
headline finding from being mis-read as "borrow-default is leaky, full stop."

## 4. Why the list leaks and the box doesn't — two structural conditions

Both conditions are visible directly in the emitted CLIF (the probe read it; no
inference from compiler source needed).

**Condition A — tail-position drop suppression.** Talma's scope-end drop fires
only when the binding's body is `inTail==0` (crwTerm TLet arm, verified). In a
tail-recursive loop (the natural way to write churn under Talma's Day-1 TCO), the
per-iteration structure is alive up to the tail call, so its binding is in tail
position and **no drop is emitted at all**. `placeDeadDrop` (T16c) only injects a
drop where the name is *totally absent* on a *value-emittable* sub-path — a
tail-call leaf is neither, so it doesn't rescue the loop case. Measured:
`box_tail_leak.talma` (a tail loop over single Boxes) → frees=0, leaks; the *same*
Box churn with the binding forced to inTail=0 (`box_flat_control`) → flat. The
pivot is purely the tail/non-tail position of the binding.

**Condition B — arg-inc over-counting via escape-classification (this is the
deeper one, and it defeats lists even in non-tail position).** When a list is
passed to a consumer like `sumList`/`mapInc`/even a head-only reader, that
consumer's parameter is **escape-classified** by the fixpoint: its body does
`(consT xs)` and forwards the tail to a recursive call — a structural escape — so
the whole parameter is classified escaping. arg-inc therefore incs the list at
the call site (rc 1→2). The caller's scope-end drop then decs (rc 2→1) — **never
reaching 0**, so `talmaDropLst` returns early and never recurses into the tail.
The entire list leaks. Measured in `churn_list_nontail.talma` (a *non-tail* churn
loop): the drop call `talmaDropLst(v7)` IS emitted, but it is preceded by
`talmaIncRc(v7)`, so the dec lands at 1, not 0 — frees=0, leaks. Confirmed in the
emitted CLIF: `v8 = talmaIncRc(v7); … v11 = talmaDropLst(v7)`.

The Box control escapes both conditions: it is non-tail (A satisfied) AND it is
read only through `mkX`, a *borrowing* accessor whose param the fixpoint proves
borrow (mask=0, no arg-inc) — so its rc stays 1 and the scope-end dec frees it
(B satisfied). A list cannot satisfy B as written, because consuming a recursive
structure inherently forwards a sub-part, which the escape analysis (correctly,
for its purpose) classifies as escaping.

## 5. Local-reasonability (characterization, not a number)

For the **Box that reclaims**: the reclamation is **locally legible**. Reading
`box_flat_control.talma` alone: `b` is bound, read once via an accessor, not
returned, not stored, dead at scope end → dropped at scope end. The "this binding
is owned, dropped at scope-end" story holds from local reading.

For the **list that leaks**: the leak is **NOT locally legible** — explaining it
requires the *global* borrow-inference fixpoint. Nothing in `sumList`'s source
says "your argument will be inc'd at the call site"; that follows only from the
whole-program fixpoint classifying `sumList`'s parameter as escaping (because its
*body* forwards the tail), which in turn makes the *caller's* arg-inc fire, which
in turn makes the caller's drop a no-op. A reader of the churn loop cannot see
why the list isn't freed without tracing the callee's escape classification and
the caller-side inc/dec balance across two functions. **The memory behavior of
the load-bearing case is opaque from local reading** — this is the concrete
sense in which borrow-default is brittle here: the thing that determines whether
your structure leaks is a non-local property of the functions you pass it to.

## 6. Honest firm-vs-extrapolated

- **Firm (fired instrument, multiple rungs):** the map/fold-over-immutable-list
  workload leaks every node and grows linearly unbounded at T16i; throughput is
  linear; a single-allocation no-heap-field node in non-tail borrow-read position
  is flat-and-fast across 10K–10M iterations. The two leak conditions (A
  tail-suppression, B arg-inc over-count via escape-classification) are each
  isolated by a control and confirmed in emitted CLIF.
- **Strong but not proof:** "any recursive immutable structure consumed by a
  recursive function will leak under T16i." The two blockers are general (they're
  about how all drops are placed and how all escape classification works), and I
  could not construct a list-churn shape that goes flat — but I did not *prove*
  no such shape exists. The burden is now on exhibiting a counterexample.
- **Explicitly deferred (out of probe scope):** this is monomorphic and at
  bounded depth. The polymorphic-scaling question (real `Parser[E,A]` over
  generics/GADTs) is *not* answered here — it awaits those tiers. Do not read
  this as "borrow-default is/ isn't systems-grade, proven" in general; read it as
  "on the monomorphic immutable-list churn shape at these depths, T16i leaks; on
  the single-node shape, it's flat."

---

## 7. Recommendation (the implementer recommends; does not pre-decide)

The probe was framed as a fork: **flat-and-fast → Perceus deferrable; bloats →
reuse genuinely needed.** The measurement lands on **bloats — for the realistic
immutable-structure churn shape.** But the *reason* refines what "reuse" would
have to fix, and interacts directly with the two prior T16J pre-flight findings:

1. **The dominant leak (Condition B) is NOT what Perceus reuse-on-rc-1
   addresses.** Perceus reuse recycles a *dropped* cell into a same-shape
   construct. Here the cells are *never dropped to rc 0* — they're pinned at rc 1
   by an arg-inc the scope-end dec can't balance. Reuse-on-rc-1 fires on rc==1
   *at a drop site*; these values never reach a drop-to-zero, so reuse would have
   nothing to fire on (consistent with `PREFLIGHT_FINDING_2.md`'s "the pairs are
   empty"). **The first-order win here is not reuse — it is making the
   construct-discard cycle actually reclaim (drop to zero) at all.**

2. **Condition B is the borrow-default/owned-default tension stated as a memory
   number.** The arg-inc that pins the list at rc 1 is the named "+1 over-inc on
   the borrow case" / caller-complete-ownership scheme. The caller incs-and-drops;
   but when the value flows through an escape-classified callee *and* the caller's
   own drop is the only dec, the rc cycle balances to 1, not 0 — a reference is
   effectively donated and never collected on this path. This is the same
   borrow-default-vs-FBIP inversion `PREFLIGHT_FINDING_2.md` identified, now
   showing up as unbounded live heap rather than as "no reuse pairs."

3. **Condition A (tail-suppression) is independent and also unaddressed by
   Perceus.** Churn written tail-recursively (the idiomatic stack-safe form under
   Talma's TCO) suppresses the drop entirely. This is a drop-*placement* gap (a
   last-use / pre-tail-call drop), orthogonal to reuse.

**So my recommendation to the fork:** the result does **not** support "Perceus
deferrable because borrow-default is already flat-and-fast" — the realistic shape
bloats. But it *also* does **not** make Perceus reuse-on-rc-1 the right next move,
because reuse presupposes drop-to-zero that isn't happening. The measured gap is
**upstream of reuse**: under T16i, immutable structures passed to recursive
consumers neither drop-in-tail-position (A) nor drop-to-zero-when-consumed (B).

The live design question this surfaces — **which is above the implementer lane,
per the prompt** — is whether the next move is:
- a **drop-completion** step (a last-use / pre-tail-call drop for A, and a look at
  whether the arg-inc/dec balance can be made to reach zero on consume-and-discard
  paths for B) that would make borrow-default actually reclaim under churn — at
  which point reuse becomes a *throughput* optimization on top of a
  *correct-and-bounded* baseline; or
- the **owned-default / FBIP-convention** reconsideration the two pre-flights
  already raised, which would change B at the root (and is the arc-foundational
  question).

I recommend the fork be decided on this evidence: **the immutable-churn memory
gap is real and load-bearing, it is upstream of Perceus reuse, and it is
dominated by the arg-inc-pins-at-rc-1 condition (B) that is exactly the
borrow-default convention question the pre-flights flagged.** The thesis-level
choice between drop-completion and owned-default is not mine to rule.

---

## Fixtures (all compile clean through tier16i-frozen and run)

- `bench/churn_list.talma` — the headline benchmark (tail-recursive map/fold
  churn). Leaks linearly. Sweep with `bench/run.sh`.
- `bench/churn_list_nontail.talma` — non-tail variant; isolates Condition B
  (drop emitted, but arg-inc pins rc at 1 → still leaks).
- `bench/box_flat_control.talma` — single-node non-tail borrow-read churn; **flat
  across 10K–10M iters** (the flat-and-fast existence proof).
- `bench/box_tail_leak.talma` — single-node *tail* loop; isolates Condition A
  (tail-suppression leaks even single nodes).
- `bench/box_single_freed.talma` — one Box, value-position, accessor-read; the
  minimal "drop fires, live_final=0" calibration.
- `bench/run.sh` — ladder runner (wall time + heaptrack + maxRSS).
- `instrument/heaptrack.c` (+ build line at top) — the malloc/free interposer.

No frozen tier, design doc, or anything outside this workspace was modified.
